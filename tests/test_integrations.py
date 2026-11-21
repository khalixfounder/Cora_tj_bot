import asyncio
import hashlib
import hmac
import json
import time
from types import SimpleNamespace as NS

import httpx
import pytest

from cora import crm, ics, kpi, meta, report
from cora.bot import CoraBot
from cora.brain import Brain, Reply
from cora.config import Settings
from cora.knowledge import AdminKB
from cora.server import build_app
from cora.store import Store
from cora.stt import Stt, SttError

ADMIN = "T3st-admin-token-" + "x" * 30
KB = {"packages": {"pro": {"direction": "x", "budget_usd": [3000, 7000], "price_usd": None, "price_somoni": None}},
      "reduction_k": {"approved": False}, "costs": {}, "labor": {}, "benchmarks": {},
      "ab_tests": {"greeting": {"enabled": True, "variants": {"A": {"uz": "Salom A", "tj": "Салом A", "ru": "Привет A"}, "B": {"uz": "Salom B", "tj": "Салом B", "ru": "Привет B"}}}}}


def run(coro):
    return asyncio.new_event_loop().run_until_complete(coro)


def settings(tmp_path, **kw):
    p = tmp_path / "kb.json"
    p.write_text(json.dumps(KB), encoding="utf-8")
    base = dict(telegram_token="t", anthropic_key="k", manager_chat_id=-100, model="m", effort="low", fallbacks=False,
                report_lang="uz", db_path=":memory:", enc_key="", dev_coeffs=False, pdf_font="", kb_path=str(p),
                meta_verify_token="vt", meta_app_secret="sec", meta_page_token="pt", admin_token=ADMIN,
                crm_webhook_url="https://crm.example/hook", crm_webhook_secret="s3", manager_user_ids=(900,))
    base.update(kw)
    return Settings(**base)


def make_lead(store):
    d = store.get_or_create("telegram", "77", "Rustam", "uz")
    cid = d["conv"]["id"]
    store.update_contact(d["contact"]["id"], phone="+992900000000")
    store.merge_slots(cid, {"name": "Rustam", "sector": "construction", "city": "Dushanbe", "branches": 2, "employees": 9,
                            "pains": ["stock_theft", "credit"], "urgency": "this_month", "decision_maker": "self",
                            "budget_range": "3000_7000", "demo_iso": "2026-11-21T11:00:00",
                            "calc": {"annual_loss_display": "45 600", "scenarios": {"base": {"gain": "29 600", "roi": 120, "payback": 5}}}})
    store.update_conv(cid, tier="A", score=82, demo_time="21.11 11:00")
    return cid


# ------------------------------------------------------------------ CRM webhook
def test_crm_payload_and_signature(tmp_path):
    st = Store(":memory:")
    cid = make_lead(st)
    seen = []

    def handler(req: httpx.Request):
        seen.append(req)
        return httpx.Response(200)
    c = crm.Crm(st, "https://crm.example/hook", "s3", httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    cv, ct = st.conv(cid), st.contact_by_conv(cid)
    c.emit("lead.reported", cv, ct, "https://cora.example")
    assert run(c.flush()) == 1
    body = seen[0].content
    assert seen[0].headers["X-Cora-Signature"] == crm.sign("s3", body) and seen[0].headers["X-Cora-Event"] == "lead.reported"
    p = json.loads(body)
    assert p["customer"]["phone"] == "+992900000000" and p["order"]["status"] == "new_lead" and p["order"]["tier"] == "A"
    assert p["order"]["package"] == "pro" and p["task"]["due_in_minutes"] == 15 and p["calendar"]["demo_iso"].startswith("2026-11-21")
    assert p["idempotency_key"] == f"cora-conv-{cid}-lead.reported" and p["conversation_url"].endswith(f"/admin/conv/{cid}")
    assert run(c.flush()) == 0   # qayta yuborilmaydi


def test_crm_retry_then_dead(tmp_path):
    st = Store(":memory:")
    cid = make_lead(st)
    c = crm.Crm(st, "https://crm.example/hook", "", httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(500))))
    c.emit("lead.reported", st.conv(cid), st.contact_by_conv(cid))
    assert run(c.flush()) == 0
    row = st.db.execute("SELECT attempts, done, last_error FROM outbox").fetchone()
    assert row["attempts"] == 1 and row["done"] == 0 and "500" in row["last_error"]
    assert run(c.flush()) == 0      # kechikish tufayli hozir qayta urinilmaydi
    st.db.execute("UPDATE outbox SET attempts=7, next_try=0"); st.db.commit()
    run(c.flush())
    assert st.db.execute("SELECT done FROM outbox").fetchone()["done"] == 2   # 8 urinishdan keyin 'o'lik'


def test_crm_disabled_does_nothing():
    st = Store(":memory:")
    assert crm.Crm(st, "").emit("x", {"slots": {}, "id": 1}, {}) is None


# ------------------------------------------------------------------ ICS / STT
def test_ics():
    t = ics.build_ics("a1", "BITO demo; Rustam", "2026-11-21T11:00:00", 30, "tel")
    assert "DTSTART;TZID=Asia/Dushanbe:20261121T110000" in t and "DTEND;TZID=Asia/Dushanbe:20261121T113000" in t
    assert "BITO demo\\; Rustam" in t and ics.build_ics("a", "s", "garbage") is None


def test_stt_whisper_language_and_errors():
    got = {}

    def h(req: httpx.Request):
        got["auth"], got["body"] = req.headers["authorization"], req.content
        return httpx.Response(200, json={"text": " Салом "})
    s = Stt("key", httpx.AsyncClient(transport=httpx.MockTransport(h)))
    assert run(s.transcribe(b"ogg", "tj")) == "Салом" and got["auth"] == "Bearer key" and b'name="language"' in got["body"] and b"tg" in got["body"]
    with pytest.raises(SttError):
        run(Stt("").transcribe(b"x"))
    bad = Stt("k", httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(429, text="slow"))))
    with pytest.raises(SttError):
        run(bad.transcribe(b"x"))


# ------------------------------------------------------------------ KP
def test_kp_pdf_all_languages(tmp_path):
    st = Store(":memory:")
    cid = make_lead(st)
    cv, ct = st.conv(cid), st.contact_by_conv(cid)
    for lang in ("tj", "ru", "uz", "en"):
        out = tmp_path / f"kp_{lang}.pdf"
        assert report.build_kp(str(out), cv, ct, lang, KB) and out.stat().st_size > 1500
    kb_keys = report.manager_keyboard(1, "uz", kp=True)
    assert kb_keys[-1][0]["d"] == "mg:kp:1"


# ------------------------------------------------------------------ KPI
def test_kpi(tmp_path):
    st = Store(":memory:")
    cid = make_lead(st)
    st.update_conv(cid, reported_ts=time.time(), rating=5, ab_variant="A")
    st._q("INSERT INTO outcomes(conv_id,result,ts) VALUES(?,?,?)", (cid, "won", time.time()))
    k = kpi.compute(st)
    assert k["a_lead_share_pct"] == 100 and k["lead_to_demo_pct"] == 100 and k["demo_to_contract_pct"] == 100
    assert k["avg_rating"] == 5 and k["ab"]["A"]["demo"] == 1 and k["by_channel"] == {"telegram": 1}
    assert kpi.status("handoff_pct", 10) == "✅" and kpi.status("handoff_pct", 20) == "⚠️"


# ------------------------------------------------------------------ Meta
def sign(secret, raw):
    return "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()


def msg_payload(sender="U1", text="Salom, do'konim bor", obj="instagram", **extra):
    m = {"mid": "m1", "text": text}
    m.update(extra)
    return {"object": obj, "entry": [{"id": "PAGE", "messaging": [{"sender": {"id": sender}, "message": m}]}]}


def test_meta_signature_and_parsing():
    assert meta.verify_signature("sec", b"{}", sign("sec", b"{}")) and not meta.verify_signature("sec", b"{}", sign("x", b"{}"))
    assert not meta.verify_signature("sec", b"{}", "") and not meta.verify_signature("", b"{}", sign("", b"{}"))
    ev = meta.parse_events(msg_payload(quick_reply={"payload": "Excel"}))
    assert ev[0]["channel"] == "instagram" and ev[0]["text"] == "Excel"
    assert meta.parse_events(msg_payload(is_echo=True)) == []
    assert meta.parse_events(msg_payload(sender="PAGE")) == []                   # o'z xabarimiz
    assert meta.parse_events(msg_payload(obj="page"))[0]["channel"] == "messenger"
    c = meta.parse_events({"object": "instagram", "entry": [{"id": "P", "changes": [
        {"field": "comments", "value": {"id": "c1", "text": "narxi qancha?", "from": {"id": "U9"}}}]}]})
    assert c[0]["kind"] == "comment" and c[0]["comment_id"] == "c1"
    assert meta.parse_events({"object": "x"}) == []


def make_gateway(tmp_path, script, graph_calls):
    s = settings(tmp_path)
    st, kb = Store(":memory:"), AdminKB(s.kb_path)

    class FM:
        async def create(self, **kw):
            return script.pop(0)
    brain = Brain(s, st, kb, client=NS(messages=FM(), beta=NS(messages=FM())))
    cora = CoraBot(s, st, kb, brain, crm=crm.Crm(st, ""))
    cora.bot = NS(sent=[])

    async def send_message(chat_id, text, **kw):
        cora.bot.sent.append((chat_id, text))
        return NS(message_id=500 + len(cora.bot.sent))
    cora.bot.send_message = send_message

    def graph(req: httpx.Request):
        graph_calls.append((str(req.url), json.loads(req.content)))
        return httpx.Response(200, json={})
    gw = meta.MetaGateway(s, st, cora, httpx.AsyncClient(transport=httpx.MockTransport(graph)))
    cora.meta = gw
    return gw, cora, st


def R(content, stop):
    return NS(content=content, stop_reason=stop)


def test_meta_end_to_end_message_and_quick_replies(tmp_path):
    calls = []
    gw, cora, st = make_gateway(tmp_path, [R([NS(type="text", text="🏪 Qaysi shahar?\n[[btn: Dushanbe | Xo'jand]]")], "end_turn")], calls)
    raw = json.dumps(msg_payload()).encode()

    async def go():
        assert await gw.handle_webhook(raw, "bad") == 403
        assert await gw.handle_webhook(raw, sign("sec", raw)) == 200
        await asyncio.sleep(0.3)
    run(go())
    url, body = calls[-1]
    assert url.startswith("https://graph.facebook.com/") and url.endswith("/me/messages?access_token=pt") or "me/messages" in url
    assert body["recipient"]["id"] == "U1" and [q["title"] for q in body["message"]["quick_replies"]] == ["Dushanbe", "Xo'jand"]
    assert st.get_or_create("instagram", "U1")["conv"]["questions"] == 1


def test_meta_duplicate_mid_ignored_and_operator_handoff(tmp_path):
    calls = []
    gw, cora, st = make_gateway(tmp_path, [], calls)
    st.update_contact(st.get_or_create("instagram", "U1")["contact"]["id"], phone="+992900000000")      # telefon MAJBURIY: raqami bor mijoz
    raw = json.dumps(msg_payload(text="operator", mid="m2")).encode()

    async def go():
        await gw.handle_webhook(raw, sign("sec", raw))
        await gw.handle_webhook(raw, sign("sec", raw))     # takror (Meta qayta yuboradi)
        await asyncio.sleep(0.3)
    run(go())
    handoffs = [c for c in calls if "message" in c[1]]
    assert len(handoffs) == 1                               # faqat bir marta javob
    assert any("LID" in t or "OPERATOR" in t for _, t in cora.bot.sent)   # menejer guruhiga hisobot
    assert st.get_or_create("instagram", "U1")["conv"]["human_mode"] == 1


def test_meta_24h_window_blocks_send(tmp_path):
    calls = []
    gw, cora, st = make_gateway(tmp_path, [], calls)
    d = st.get_or_create("instagram", "U5")
    st.update_conv(d["conv"]["id"], last_user_ts=time.time() - 25 * 3600)
    assert run(cora.send_to_client(d["contact"], "salom")) is False and calls == []
    st.update_conv(d["conv"]["id"], last_user_ts=time.time())
    assert run(cora.send_to_client(d["contact"], "salom")) is True and len(calls) == 1


def test_meta_comment_triggers_dm(tmp_path):
    calls = []
    gw, cora, st = make_gateway(tmp_path, [], calls)
    payload = {"object": "instagram", "entry": [{"id": "P", "changes": [
        {"field": "comments", "value": {"id": "c1", "text": "narxi qancha?", "from": {"id": "U9"}}},
        {"field": "comments", "value": {"id": "c2", "text": "ajoyib 👍", "from": {"id": "U8"}}}]}]}
    raw = json.dumps(payload).encode()
    run(gw.handle_webhook(raw, sign("sec", raw)))
    run(asyncio.sleep(0.3))
    urls = [u for u, _ in calls]
    assert any("c1/replies" in u for u in urls) and any(b.get("recipient", {}).get("comment_id") == "c1" for _, b in calls)
    assert not any("c2" in u for u in urls) and not any(b.get("recipient", {}).get("comment_id") == "c2" for _, b in calls)


# ------------------------------------------------------------------ Admin panel
def admin_client(tmp_path):
    from aiohttp.test_utils import TestClient, TestServer
    s = settings(tmp_path)
    st, kb = Store(":memory:"), AdminKB(s.kb_path)
    cora = CoraBot(s, st, kb, Brain(s, st, kb, client=NS()), crm=crm.Crm(st, ""))
    cora.bot = NS()
    gw = meta.MetaGateway(s, st, cora)
    return build_app(s, st, kb, cora, gw), st, s


def _origin(client):
    return {"Origin": f"http://127.0.0.1:{client.port}"}


async def _login(client, token=ADMIN):
    return await client.post("/admin/login", data={"token": token}, headers=_origin(client), allow_redirects=False)


async def _csrf(client, path="/admin/leads"):
    import re as _re
    html = await (await client.get(path)).text()
    return _re.search(r"name=csrf value=[\"']([^\"']+)[\"']", html).group(1)


def test_admin_login_session_csrf_and_kb(tmp_path):
    app, st, s = admin_client(tmp_path)
    cid = make_lead(st)
    st.add_message(cid, "user", "Salom <script>alert(1)</script>")

    async def go():
        from aiohttp.test_utils import TestClient, TestServer
        client = TestClient(TestServer(app))
        await client.start_server()
        try:
            # kirishsiz — hech narsa ko'rinmaydi
            r = await client.get("/admin", allow_redirects=False)
            assert r.status == 302 and r.headers["Location"] == "/admin/login"
            assert (await client.get("/admin?token=" + ADMIN, allow_redirects=False)).status == 302      # token URL'da ishlamaydi
            assert (await client.post("/admin/conv/1/bot", data={})).status == 401
            # noto'g'ri token → 200 (forma qayta) + audit-log; to'g'ri → cookie (sessiya ID, token EMAS)
            assert "Noto&#x27;g&#x27;ri" in await (await _login(client, "x" * 40)).text()
            r = await _login(client)
            assert r.status == 302
            cookie = r.cookies["cora_sid"]
            assert cookie.value != ADMIN and "httponly" in str(cookie).lower() and "samesite=strict" in str(cookie).lower()
            for h in ("Content-Security-Policy", "X-Frame-Options", "X-Content-Type-Options", "Referrer-Policy", "Cache-Control"):
                assert h in (await client.get("/admin")).headers, h
            assert "default-src 'none'" in (await client.get("/admin")).headers["Content-Security-Policy"]
            body = await (await client.get("/admin")).text()
            assert "KPI" in body
            t = await (await client.get(f"/admin/conv/{cid}")).text()
            assert "&lt;script&gt;" in t and "<script>" not in t                                          # XSS himoyasi
            csrf = await _csrf(client)

            # CSRF: tokensiz / noto'g'ri token / begona Origin — rad
            assert (await client.post(f"/admin/conv/{cid}/bot", data={}, headers=_origin(client))).status == 403
            assert (await client.post(f"/admin/conv/{cid}/bot", data={"csrf": "x"}, headers=_origin(client))).status == 403
            assert (await client.post(f"/admin/conv/{cid}/bot", data={"csrf": csrf}, headers={"Origin": "https://evil.example"})).status == 403
            assert (await client.post(f"/admin/conv/{cid}/bot", data={"csrf": csrf})).status == 403         # Origin yo'q
            r = await client.post(f"/admin/conv/{cid}/outcome", data={"csrf": csrf, "result": "won", "amount": "5000", "reason": ""},
                                  headers=_origin(client), allow_redirects=False)
            assert r.status == 302 and st.db.execute("SELECT result FROM outcomes").fetchone()["result"] == "won"

            # KB: yaroqsiz JSON va sxema rad etiladi, yaroqlisi saqlanadi (+ .bak)
            for bad in ("{bad", json.dumps({"evil": 1}), json.dumps({"packages": {"x": {"price_usd": -1}}})):
                r = await client.post("/admin/kb", data={"csrf": csrf, "json": bad}, headers=_origin(client), allow_redirects=False)
                assert r.status == 302 and "%E2%9D%8C" in r.headers["Location"]
            assert "implementation_time" not in open(s.kb_path).read()
            new = json.dumps({**KB, "implementation_time": "2 hafta"})
            await client.post("/admin/kb", data={"csrf": csrf, "json": new}, headers=_origin(client))
            assert json.loads(open(s.kb_path).read())["implementation_time"] == "2 hafta"
            assert AdminKB(s.kb_path).lookup("implementation_time")["available"]

            # xavfsizlik sahifasi + chiqish
            sec = await (await client.get("/admin/security")).text()
            assert "Audit-log yaxlitligi" in sec and "✅ OK" in sec
            assert (await client.post("/admin/logout", data={"csrf": csrf}, headers=_origin(client), allow_redirects=False)).status == 302
            assert (await client.get("/admin", allow_redirects=False)).status == 302                      # sessiya yopildi
            # umumiy
            assert (await client.get("/health")).status == 200
            r = await client.get("/webhook/meta?hub.mode=subscribe&hub.verify_token=vt&hub.challenge=123")
            assert await r.text() == "123"
            assert (await client.get("/webhook/meta?hub.mode=subscribe&hub.verify_token=x&hub.challenge=1")).status == 403
        finally:
            await client.close()
    run(go())


def test_admin_disabled_without_token(tmp_path):
    from aiohttp.test_utils import TestClient, TestServer
    s = settings(tmp_path, admin_token="")
    st, kb = Store(":memory:"), AdminKB(s.kb_path)
    cora = CoraBot(s, st, kb, Brain(s, st, kb, client=NS()), crm=crm.Crm(st, ""))

    async def go():
        from aiohttp.test_utils import TestClient, TestServer
        c = TestClient(TestServer(build_app(s, st, kb, cora, None)))
        await c.start_server()
        try:
            assert (await c.get("/admin")).status == 404
        finally:
            await c.close()
    run(go())
