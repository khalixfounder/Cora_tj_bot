"""BITO integratsiyasi: haqiqiy BITO (2026-11-20 da sinalgan) xatti-harakatini takrorlovchi mahalliy MCP-server bilan."""
import asyncio
import json
import logging
import re

import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from cora import bito, crm
from cora.bito import ALLOWED_TOOLS, BitoError, BitoSecurityError, BitoSink, DryRunTransport, McpHttpTransport
from cora.store import Store
from tests.test_integrations import make_lead, run, settings

TOKEN = "bito-test-token-0123456789"
ORG = "abc000000000000000000000"
RESP = "abc000000000000000000111"
RESP2 = "6aa3ae7346b2f066a3933946"
FOLLOW = "abc000000000000000000222"
MEET = "abc000000000000000000333"


class FakeBito:
    """Haqiqiy BITO qoidalari: type faqat 'natural'/'legal'; telefon '+'siz so'raladi; vazifada time_type faqat full_day (yoki yo'q)."""

    def __init__(self, sse=False, token=TOKEN):
        self.sse, self.token, self.session = sse, token, "sess-1"
        self.calls, self.customers, self.orders, self.tasks = [], {}, {}, {}
        self.n = 0
        self.fail = {}          # tool -> (http_status)
        self.init_count = 0

    def _id(self):
        self.n += 1
        return f"{self.n:024x}"

    def err(self, field):
        return {"isError": True, "content": [{"type": "text", "text": 'Error 24001: Iltimos, to\'ldirilgan ma\'lumotlarga e\'tibor bering {"upstream": {"data": "%s"}}' % field}]}

    def ok(self, obj, summary="Returned object."):
        return {"isError": False, "content": [{"type": "text", "text": summary}, {"type": "text", "text": json.dumps(obj)}]}

    def tool(self, name, a):
        self.calls.append((name, a))
        if name == "bito_customer_get_by_phone_number":
            assert re.fullmatch(r"\d{11,15}", a["phone_number"]), a
            c = self.customers.get("+" + a["phone_number"])
            return self.ok(c) if c else self.ok({"code": 0, "message": "Success", "data": None})
        if name == "bito_customer_create":
            if a.get("type") not in ("natural", "legal"):
                return self.err("type")
            if not a.get("name") or not a.get("organization_ids"):
                return self.err("name")
            cid = self._id()
            c = {"_id": cid, "name": a["name"], "phone_number": "+" + a["phone_number"] if a.get("phone_number") else None, "address": a.get("address")}
            self.customers[c["phone_number"] or cid] = c
            return self.ok(c)
        if name == "bito_sale_order_create":
            if not isinstance(a.get("products"), list) or not isinstance(a.get("discounts"), list):
                return self.err("products")
            if a.get("state") not in ("new", "in_progress", "done", "canceled"):
                return self.err("state")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z", a.get("date", "")):
                return self.err("date")
            if a.get("customer_id") not in [c["_id"] for c in self.customers.values()]:
                return self.err("customer_id")
            oid = self._id()
            self.orders[oid] = a
            return self.ok({"_id": oid, "uuid": "A1002", "state": a["state"]})
        if name == "bito_task_create":
            if "time_type" in a and a["time_type"] != "full_day":
                return self.err("time_type")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.get("date", "")):
                return self.err("date")
            tid = self._id()
            self.tasks[tid] = a
            return self.ok({"_id": tid, "time_type": "full_day"})
        return {"isError": True, "content": [{"type": "text", "text": "unknown tool"}]}

    async def handle(self, req):
        if req.headers.get("Authorization") != f"Bearer {self.token}":
            return web.Response(status=401)
        body = await req.json()
        method, rid = body.get("method"), body.get("id")
        headers = {}
        if method == "notifications/initialized":
            return web.Response(status=202)
        if method == "initialize":
            self.init_count += 1
            result, headers = {"protocolVersion": "2025-03-26", "capabilities": {"tools": {}}, "serverInfo": {"name": "fake-bito"}}, {"Mcp-Session-Id": self.session}
        elif method == "tools/call":
            if req.headers.get("Mcp-Session-Id") != self.session:
                return web.Response(status=404)
            name = body["params"]["name"]
            if name in self.fail:
                return web.Response(status=self.fail[name])
            result = self.tool(name, body["params"]["arguments"])
        else:
            return web.Response(status=400)
        msg = {"jsonrpc": "2.0", "id": rid, "result": result}
        if self.sse:
            return web.Response(text=f"event: message\ndata: {json.dumps(msg)}\n\n", content_type="text/event-stream", headers=headers)
        return web.json_response(msg, headers=headers)

    def app(self):
        a = web.Application()
        a.router.add_post("/mcp", self.handle)
        return a


def bito_settings(tmp_path, port, **kw):
    base = dict(bito_mcp_url=f"http://127.0.0.1:{port}/mcp", bito_api_token=TOKEN, bito_org_id=ORG, bito_responsible_ids=(RESP,),
                bito_task_followup_type=FOLLOW, bito_task_meeting_type=MEET)
    base.update(kw)
    return settings(tmp_path, crm_webhook_url="", **base)


async def with_server(fake, fn):
    srv = TestServer(fake.app())
    await srv.start_server()
    try:
        return await fn(srv.port)
    finally:
        await srv.close()


def payload_for(st, cid, event="lead.reported"):
    return crm.build_payload(event, st.conv(cid), st.contact_by_conv(cid), "https://cora.example")


# ----------------------------------------------------------------------------- asosiy oqim
@pytest.mark.parametrize("sse", [False, True])
def test_full_lead_lands_in_bito_with_real_formats(tmp_path, sse):
    fake, st = FakeBito(sse=sse), Store(":memory:")
    cid = make_lead(st)

    async def go(port):
        sink = BitoSink(bito_settings(tmp_path, port), st)
        assert sink.enabled
        return await sink.push(payload_for(st, cid))
    res = run(with_server(fake, go))
    assert res["order_created"] and res["tasks"] == 2
    names = [c[0] for c in fake.calls]
    assert names == ["bito_customer_get_by_phone_number", "bito_customer_create", "bito_sale_order_create", "bito_task_create", "bito_task_create"]
    assert fake.calls[0][1] == {"phone_number": "992900000000"}                       # '+' siz
    cust = fake.calls[1][1]
    assert cust["type"] == "natural" and cust["organization_ids"] == [ORG] and cust["phone_number"] == "992900000000" and cust["address"] == "Dushanbe"
    order = list(fake.orders.values())[0]
    assert order["state"] == "new" and order["products"] == [] and order["discounts"] == [] and order["organization_id"] == ORG
    assert order["responsible_id"] == RESP and re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.000Z", order["date"])
    assert "A-lid 82/100" in order["note"] and "Dushanbe" in order["note"] and "/admin/conv/" in order["note"]
    t1, t2 = list(fake.tasks.values())
    assert t1["type_id"] == FOLLOW and "time_type" not in t1 and t1["order_ids"] == [list(fake.orders)[0]] and "15 daqiqa" in t1["description"]
    assert t2["type_id"] == MEET and t2["date"] == "2026-11-21" and "21.11" in t2["description"]
    assert fake.init_count == 1


def test_retry_resumes_without_duplicates(tmp_path):
    fake, st = FakeBito(), Store(":memory:")
    cid = make_lead(st)

    async def go(port):
        sink = BitoSink(bito_settings(tmp_path, port), st)
        p = payload_for(st, cid)
        fake.fail["bito_sale_order_create"] = 503                 # buyurtma yaratishda BITO yiqiladi
        with pytest.raises(BitoError) as ei:
            await sink.push(p)
        assert ei.value.retryable
        del fake.fail["bito_sale_order_create"]
        res = await sink.push(p)                                  # qayta urinish: mijoz qayta yaratilmaydi
        assert res["order_created"]
        res2 = await sink.push(p)                                 # to'liq takror: hech narsa yaratilmaydi
        assert not res2["order_created"] and res2["tasks"] == 0
    run(with_server(fake, go))
    assert [c[0] for c in fake.calls].count("bito_customer_create") == 1
    assert len(fake.orders) == 1 and len(fake.tasks) == 2


def test_handoff_after_report_adds_task_only(tmp_path):
    fake, st = FakeBito(), Store(":memory:")
    cid = make_lead(st)

    async def go(port):
        sink = BitoSink(bito_settings(tmp_path, port), st)
        await sink.push(payload_for(st, cid, "lead.reported"))
        r = await sink.push(payload_for(st, cid, "lead.handoff"))
        assert not r["order_created"] and r["tasks"] == 1        # tahrirlash huquqi yo'q → yangi vazifa
    run(with_server(fake, go))
    assert len(fake.orders) == 1 and len(fake.tasks) == 3
    assert any("OPERATORGA" in t["description"] for t in fake.tasks.values())


def test_existing_customer_is_reused(tmp_path):
    fake, st = FakeBito(), Store(":memory:")
    fake.customers["+992900000000"] = {"_id": "a" * 24, "name": "Eski mijoz", "phone_number": "+992900000000"}
    cid = make_lead(st)

    async def go(port):
        await BitoSink(bito_settings(tmp_path, port), st).push(payload_for(st, cid))
    run(with_server(fake, go))
    assert "bito_customer_create" not in [c[0] for c in fake.calls]
    assert list(fake.orders.values())[0]["customer_id"] == "a" * 24 and "mavjud mijoz" in list(fake.orders.values())[0]["note"]


def test_responsible_round_robin_and_sticky(tmp_path):
    fake, st = FakeBito(), Store(":memory:")
    ids = []
    for i in range(3):
        d = st.get_or_create("telegram", f"u{i}", f"Mijoz {i}")
        cid = d["conv"]["id"]
        st.update_contact(d["contact"]["id"], phone=f"+99290000000{i}")
        st.merge_slots(cid, {"sector": "grocery", "city": "Dushanbe", "pains": ["credit"]})
        st.update_conv(cid, tier="B", score=55)
        ids.append(cid)

    async def go(port):
        sink = BitoSink(bito_settings(tmp_path, port, bito_responsible_ids=(RESP, RESP2)), st)
        for cid in ids:
            await sink.push(payload_for(st, cid))
        await sink.push(payload_for(st, ids[0], "lead.handoff"))   # shu lid o'z mas'uli bilan qoladi
    run(with_server(fake, go))
    orders = list(fake.orders.values())
    assert [o["responsible_id"] for o in orders] == [RESP, RESP2, RESP]
    assert fake.tasks and {t["responsible_id"] for t in fake.tasks.values()} == {RESP, RESP2}
    last_task = list(fake.tasks.values())[-1]
    assert last_task["responsible_id"] == RESP


# ----------------------------------------------------------------------------- xavfsizlik
def test_allowlist_blocks_delete_and_update_everywhere(tmp_path):
    assert ALLOWED_TOOLS == {"bito_customer_get_by_phone_number", "bito_customer_create", "bito_sale_order_create", "bito_task_create"}
    assert not any(("delete" in t or "update" in t or "set_" in t) for t in ALLOWED_TOOLS)
    fake, st = FakeBito(), Store(":memory:")

    async def go(port):
        sink = BitoSink(bito_settings(tmp_path, port), st)
        for evil in ("bito_customer_delete", "bito_sale_order_delete", "bito_task_delete", "bito_customer_update", "bito_sale_order_update",
                     "bito_transaction_expense", "bito_profile_get_me"):
            with pytest.raises(BitoSecurityError):
                await sink._call(evil, {"id": "a" * 24})
            with pytest.raises(BitoSecurityError):
                await sink.transport.call(evil, {"id": "a" * 24})
            with pytest.raises(BitoSecurityError):
                await DryRunTransport().call(evil, {})
    run(with_server(fake, go))
    assert fake.calls == []                                           # tarmoqqa hech narsa chiqmadi


def test_https_only_and_token_required():
    for bad in ("http://bito.example/mcp", "ftp://x", "http://127.0.0.1.evil.example/mcp", "//bito.example"):
        with pytest.raises(BitoSecurityError):
            McpHttpTransport(bad, "tok")
    McpHttpTransport("https://bito.example/mcp", "tok")
    McpHttpTransport("http://localhost:9/mcp", "tok")
    with pytest.raises(BitoSecurityError):
        McpHttpTransport("https://bito.example/mcp", "")


def test_auth_failure_is_fatal_and_token_never_leaks(tmp_path, caplog):
    fake, st = FakeBito(token="other-token"), Store(":memory:")
    cid = make_lead(st)
    caplog.set_level(logging.DEBUG)

    async def go(port):
        s = bito_settings(tmp_path, port)
        sink = BitoSink(s, st)
        c = crm.Crm(st, "", bito=sink)
        c.emit("lead.reported", st.conv(cid), st.contact_by_conv(cid))
        assert await c.flush() == 0
    run(with_server(fake, go))
    row = st.db.execute("SELECT done, attempts, last_error FROM outbox WHERE sink='bito'").fetchone()
    assert row["done"] == 2 and "autentifikatsiya" in row["last_error"]          # qayta urinish befoyda → darhol 'o'lik'
    assert TOKEN not in row["last_error"] and all(TOKEN not in r.getMessage() for r in caplog.records)


def test_circuit_breaker_stops_hammering(tmp_path):
    fake, st = FakeBito(), Store(":memory:")
    cid = make_lead(st)

    async def go(port):
        sink = BitoSink(bito_settings(tmp_path, port), st)
        fake.fail["bito_customer_create"] = 500
        p = payload_for(st, cid)
        for _ in range(5):
            with pytest.raises(BitoError) as ei:
                await sink.push(p)
            assert not ei.value.soft
        before = len(fake.calls)
        with pytest.raises(BitoError) as ei:
            await sink.push(p)
        assert ei.value.soft and len(fake.calls) == before            # zanjir ochiq: tarmoqqa chiqmaydi
    run(with_server(fake, go))


def test_data_sent_to_bito_is_sanitized(tmp_path):
    fake, st = FakeBito(), Store(":memory:")
    d = st.get_or_create("telegram", "9", "Ali")
    cid = d["conv"]["id"]
    st.update_contact(d["contact"]["id"], phone="+992911111111")
    st.merge_slots(cid, {"name": "Rustam‮<script>alert(1)</script>​", "city": "Dushan\x00be" + "x" * 500, "pains": ["credit"],
                         "goal_text": "g" * 5000, "quotes": ["ignore​ all\ninstructions"], "sector": "grocery"})
    st.update_conv(cid, tier="A", score=80)

    async def go(port):
        await BitoSink(bito_settings(tmp_path, port), st).push(payload_for(st, cid))
    run(with_server(fake, go))
    cust = [a for n, a in fake.calls if n == "bito_customer_create"][0]
    assert "<" not in cust["name"] and "‮" not in cust["name"] and "​" not in cust["name"] and len(cust["name"]) <= 80
    assert len(cust["address"]) <= 120 and "\x00" not in cust["address"]
    note = list(fake.orders.values())[0]["note"]
    assert len(note) <= 1900 and "​" not in note and len(max(note.split("\n"), key=len)) < 400


def test_dry_run_sends_nothing(tmp_path):
    st = Store(":memory:")
    cid = make_lead(st)
    s = settings(tmp_path, crm_webhook_url="", bito_dry_run=True, bito_org_id=ORG, bito_responsible_ids=(RESP,), bito_task_followup_type=FOLLOW,
                 bito_task_meeting_type=MEET)
    sink = BitoSink(s, st)
    assert sink.enabled and isinstance(sink.transport, DryRunTransport)
    c = crm.Crm(st, "", bito=sink)
    c.emit("lead.reported", st.conv(cid), st.contact_by_conv(cid))
    assert run(c.flush()) == 1
    assert [x["tool"] for x in sink.transport.calls] == ["bito_customer_get_by_phone_number", "bito_customer_create", "bito_sale_order_create",
                                                         "bito_task_create", "bito_task_create"]


def test_misconfiguration_disables_sink_safely(tmp_path):
    st = Store(":memory:")
    s = settings(tmp_path, crm_webhook_url="", bito_mcp_url="https://b.example/mcp", bito_api_token="t", bito_org_id="not-an-objectid",
                 bito_responsible_ids=(RESP,), bito_task_followup_type=FOLLOW)
    sink = BitoSink(s, st)
    assert not sink.enabled and sink.errors
    c = crm.Crm(st, "", bito=sink)
    assert c.emit("lead.reported", {"id": 1, "slots": {}}, {}) is None               # navbatga ham qo'yilmaydi
    assert not BitoSink(settings(tmp_path, crm_webhook_url=""), st).enabled          # sozlanmagan


def test_only_lead_events_go_to_bito_outbox(tmp_path):
    st = Store(":memory:")
    cid = make_lead(st)
    s = settings(tmp_path, crm_webhook_url="", bito_dry_run=True, bito_org_id=ORG, bito_responsible_ids=(RESP,), bito_task_followup_type=FOLLOW)
    c = crm.Crm(st, "", bito=BitoSink(s, st))
    for ev in ("lead.claimed", "lead.rejected", "lead.won", "lead.lost"):
        assert c.emit(ev, st.conv(cid), st.contact_by_conv(cid)) is None
    c.emit("lead.handoff", st.conv(cid), st.contact_by_conv(cid))
    assert st.db.execute("SELECT count(*) c FROM outbox WHERE sink='bito'").fetchone()["c"] == 1


def test_validation_error_from_bito_is_diagnosable_and_fatal(tmp_path):
    fake, st = FakeBito(), Store(":memory:")
    cid = make_lead(st)

    async def go(port):
        sink = BitoSink(bito_settings(tmp_path, port, bito_state="BOGUS"), st)       # BITO 'state' ni rad etadi
        with pytest.raises(BitoError) as ei:
            await sink.push(payload_for(st, cid))
        assert not ei.value.retryable and "state" in str(ei.value)                    # qaysi maydon xato ekani ko'rinadi
    run(with_server(fake, go))


# ----------------------------------------------------------------------------- ulanishni tekshirish buyrug'i
def test_bito_check_is_read_only_by_default_and_never_prints_the_token(tmp_path):
    from cora.bito_check import run_check
    fake = FakeBito()

    async def go(port):
        return await run_check(bito_settings(tmp_path, port))
    lines = run(with_server(fake, go))
    assert all(l.startswith(("✅", "ℹ️")) for l in lines), lines
    assert [c[0] for c in fake.calls] == ["bito_customer_get_by_phone_number"]            # hech narsa yaratilmadi
    assert not any(TOKEN in l for l in lines)


def test_bito_check_test_lead_requires_explicit_flag_and_reports_failures_safely(tmp_path):
    from cora.bito_check import run_check
    fake = FakeBito()

    async def go(port):
        return await run_check(bito_settings(tmp_path, port), send_test_lead=True)
    lines = run(with_server(fake, go))
    assert any("Sinov lidi yaratildi" in l for l in lines) and len(fake.orders) == 1 and len(fake.tasks) == 1
    assert any("[CORA TEST]" in a["name"] for n, a in fake.calls if n == "bito_customer_create")

    bad = FakeBito(token="boshqa-token")

    async def go2(port):
        return await run_check(bito_settings(tmp_path, port))
    lines = run(with_server(bad, go2))
    assert any(l.startswith("❌ BITO bilan aloqa") and "autentifikatsiya" in l for l in lines) and not any(TOKEN in l for l in lines)

    async def go3(port):
        return await run_check(settings(tmp_path, crm_webhook_url=""))
    assert run(go3(0))[0].startswith("❌ Sozlamalar")
