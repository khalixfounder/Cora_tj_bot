"""BITO CRM integratsiyasi: lidlar BITO akkauntiga tushadi (mijoz + buyurtma "Yangi" + vazifalar).

Format haqiqiy BITO akkauntida tekshirilgan (2026-11-20):
  * bito_customer_get_by_phone_number {phone_number: "992900000000"}  (boshida "+" yo'q; topilmasa data=null)
  * bito_customer_create {name, organization_ids:[org], phone_number, type:"natural", address}   ("natural", "NATURAL" emas!)
  * bito_sale_order_create {state:"new", products:[], organization_id, customer_id, date(ISO), discounts:[], responsible_id, note}
  * bito_task_create {type_id, date:"YYYY-MM-DD", responsible_id, organization_id, description, customer_ids, order_ids}
    (time_type YUBORILMAYDI — BITO o'zi "full_day" qo'yadi; "all_day"/"interval" rad etiladi)

XAVFSIZLIK:
  * ENG KAM HUQUQ: faqat 4 ta vositaga oq ro'yxat; o'chirish/tahrirlash kodda ham mumkin emas (ALLOWED_TOOLS).
  * LLM BITO'ga HECH QACHON to'g'ridan-to'g'ri murojaat qilmaydi — faqat deterministik kod, tozalangan ma'lumot bilan.
  * Faqat HTTPS (localhost bundan mustasno), TLS tekshiruvi yoqilgan, javob hajmi cheklangan, timeout bor.
  * Token faqat sarlavhada (URL/logga chiqmaydi); xato matnlari redact() dan o'tadi.
  * Takroriy yozuv yo'q: holat (customer_id/order_id) bazada; qayta urinishlar to'xtagan joyidan davom etadi.
  * Zanjirli xatoda "uzilish" himoyasi (circuit breaker): BITO ishlamasa, uni urib o'tirmaydi.
"""
from __future__ import annotations

import asyncio
import datetime as dt
import hashlib
import json
import logging
import re
import time
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import httpx

from . import money
from .secure import clean_field, clean_text, normalize_phone, redact

log = logging.getLogger("cora.bito")

ALLOWED_TOOLS = frozenset({
    "bito_customer_get_by_phone_number",
    "bito_customer_create",
    "bito_sale_order_create",
    "bito_task_create",
})
OBJECT_ID = re.compile(r"^[0-9a-f]{24}$")
MAX_RESPONSE = 1_000_000
PROTOCOL = "2025-03-26"


class BitoError(Exception):
    def __init__(self, msg: str, retryable: bool = True, soft: bool = False):
        super().__init__(redact(msg))
        self.retryable, self.soft = retryable, soft     # soft: urinish hisoblanmaydi (circuit breaker)


class BitoSecurityError(BitoError):
    def __init__(self, msg: str):
        super().__init__(msg, retryable=False)


def _https_ok(url: str) -> bool:
    u = urlparse(url)
    return u.scheme == "https" or (u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1", "::1"))


# --------------------------------------------------------------------------- #
# Transport: MCP (JSON-RPC 2.0) over HTTP(S) — "streamable HTTP", JSON yoki SSE javobi
# --------------------------------------------------------------------------- #
class McpHttpTransport:
    def __init__(self, url: str, token: str, header: str = "Authorization", scheme: str = "Bearer",
                 client: Optional[httpx.AsyncClient] = None, timeout: float = 25.0):
        if not _https_ok(url):
            raise BitoSecurityError("BITO_MCP_URL faqat https:// bo'lishi shart")
        if not token:
            raise BitoSecurityError("BITO_API_TOKEN berilmagan")
        self.url, self.token, self.header, self.scheme = url, token, header, scheme
        self.client = client or httpx.AsyncClient(timeout=timeout, follow_redirects=False, verify=True)
        self.session: Optional[str] = None
        self.protocol = PROTOCOL
        self._id = 0
        self._lock = asyncio.Lock()
        self._ready = False

    def _headers(self) -> Dict[str, str]:
        h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
             "User-Agent": "cora-ai/1.0"}
        h[self.header] = f"{self.scheme} {self.token}".strip() if self.scheme else self.token
        if self.session:
            h["Mcp-Session-Id"] = self.session
        if self._ready:
            h["MCP-Protocol-Version"] = self.protocol
        return h

    async def _post(self, body: Dict[str, Any]) -> httpx.Response:
        try:
            async with self.client.stream("POST", self.url, content=json.dumps(body).encode(), headers=self._headers()) as r:
                chunks, size = [], 0
                async for part in r.aiter_bytes():
                    size += len(part)
                    if size > MAX_RESPONSE:
                        raise BitoError("javob juda katta (>1MB)", retryable=False)
                    chunks.append(part)
                resp = httpx.Response(r.status_code, headers=r.headers, content=b"".join(chunks))
        except httpx.TimeoutException as e:
            raise BitoError(f"timeout: {type(e).__name__}") from e
        except httpx.HTTPError as e:
            raise BitoError(f"tarmoq xatosi: {type(e).__name__}") from e
        if resp.status_code in (401, 403):
            raise BitoError(f"BITO autentifikatsiya rad etdi (HTTP {resp.status_code}) — token/ruxsatni tekshiring", retryable=False)
        if resp.status_code == 429 or resp.status_code >= 500:
            raise BitoError(f"BITO vaqtincha ishlamayapti (HTTP {resp.status_code})")
        if resp.status_code >= 400 and resp.status_code != 404:
            raise BitoError(f"BITO HTTP {resp.status_code}", retryable=False)
        return resp

    @staticmethod
    def _parse(resp: httpx.Response, want_id: int) -> Dict[str, Any]:
        ctype = resp.headers.get("content-type", "")
        text = resp.text
        msgs: List[Any] = []
        if "text/event-stream" in ctype:
            for block in re.split(r"\r?\n\r?\n", text):
                data = "\n".join(line[5:].lstrip() for line in block.splitlines() if line.startswith("data:"))
                if data.strip():
                    try:
                        msgs.append(json.loads(data))
                    except ValueError:
                        continue
        else:
            try:
                parsed = json.loads(text)
            except ValueError as e:
                raise BitoError("BITO noto'g'ri JSON qaytardi", retryable=False) from e
            msgs = parsed if isinstance(parsed, list) else [parsed]
        for m in msgs:
            if isinstance(m, dict) and m.get("id") == want_id and ("result" in m or "error" in m):
                return m
        raise BitoError("BITO javobida kutilgan xabar yo'q", retryable=False)

    async def _rpc(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        self._id += 1
        rid = self._id
        resp = await self._post({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        if resp.status_code == 404 and self.session:     # sessiya eskirgan — qayta ulanamiz
            self.session, self._ready = None, False
            raise BitoError("MCP sessiyasi eskirgan", retryable=True)
        if method == "initialize" and "mcp-session-id" in resp.headers:
            self.session = resp.headers["mcp-session-id"]
        msg = self._parse(resp, rid)
        if "error" in msg:
            err = msg["error"] or {}
            raise BitoError(f"MCP xatosi {err.get('code')}: {str(err.get('message'))[:200]}", retryable=False)
        return msg["result"] or {}

    async def _ensure(self) -> None:
        if self._ready:
            return
        res = await self._rpc("initialize", {"protocolVersion": PROTOCOL, "capabilities": {},
                                              "clientInfo": {"name": "cora-ai", "version": "1.0"}})
        self.protocol = str(res.get("protocolVersion") or PROTOCOL)
        self._ready = True
        try:   # xabarnoma — javob kutilmaydi (202)
            await self._post({"jsonrpc": "2.0", "method": "notifications/initialized"})
        except BitoError:
            pass

    async def call(self, tool: str, args: Dict[str, Any]) -> Any:
        if tool not in ALLOWED_TOOLS:                      # ikkinchi himoya qatlami (Sink ham tekshiradi)
            raise BitoSecurityError(f"ruxsat etilmagan BITO vositasi: {tool}")
        async with self._lock:
            await self._ensure()
            result = await self._rpc("tools/call", {"name": tool, "arguments": args})
        return parse_tool_result(result)


def parse_tool_result(result: Dict[str, Any]) -> Any:
    texts = [c.get("text", "") for c in result.get("content", []) if isinstance(c, dict) and c.get("type") == "text"]
    if result.get("isError"):
        joined = " ".join(texts)
        m = re.search(r'"data"\s*:\s*"([^"]{1,60})"', joined)
        raise BitoError("BITO tekshiruv xatosi" + (f" (maydon: {m.group(1)})" if m else f": {joined[:160]}"), retryable=False)
    for t in texts:           # birinchi JSON bo'lgan blok (qolganlari "Returned object ..." xulosa)
        t = t.strip()
        if t[:1] in "{[":
            try:
                return json.loads(t)
            except ValueError:
                continue
    return {"_text": " ".join(texts)[:500]}


class DryRunTransport:
    """BITO_DRY_RUN=1: BITO'ga hech narsa yuborilmaydi, chaqiruvlar yig'iladi (sinov/ko'rik uchun)."""

    def __init__(self):
        self.calls: List[Dict[str, Any]] = []

    async def call(self, tool: str, args: Dict[str, Any]) -> Any:
        if tool not in ALLOWED_TOOLS:
            raise BitoSecurityError(f"ruxsat etilmagan BITO vositasi: {tool}")
        self.calls.append({"tool": tool, "args": args})
        if tool == "bito_customer_get_by_phone_number":
            return {"code": 0, "data": None}
        return {"_id": hashlib.sha256(json.dumps([tool, args], sort_keys=True, default=str).encode()).hexdigest()[:24]}


# --------------------------------------------------------------------------- #
# Sink: lidni BITO yozuvlariga aylantiradi
# --------------------------------------------------------------------------- #
BITO_EVENTS = ("lead.reported", "lead.handoff")
TIER_DUE = {"A": "15 daqiqa ichida qo'ng'iroq qiling", "B": "24 soat ichida qo'ng'iroq qiling", "C": "30 kundan keyin qayta aloqa"}


class BitoSink:
    def __init__(self, settings, store, transport: Any = None):
        self.s, self.store = settings, store
        self.tz = ZoneInfo(settings.tz)
        self.transport = transport
        self.errors: List[str] = []
        self._fails, self._open_until = 0, 0.0
        if transport is None and settings.bito_dry_run:
            self.transport = DryRunTransport()
        elif transport is None and settings.bito_mcp_url and settings.bito_api_token:
            try:
                self.transport = McpHttpTransport(settings.bito_mcp_url, settings.bito_api_token,
                                                  settings.bito_auth_header, settings.bito_auth_scheme)
            except BitoSecurityError as e:
                self.errors.append(str(e))
        for label, val in (("BITO_ORGANIZATION_ID", settings.bito_org_id), ("BITO_TASK_FOLLOWUP_TYPE_ID", settings.bito_task_followup_type)):
            if val and not OBJECT_ID.match(val):
                self.errors.append(f"{label} noto'g'ri format (24 ta hex belgi bo'lishi kerak)")
        for r in settings.bito_responsible_ids:
            if not OBJECT_ID.match(r):
                self.errors.append("BITO_RESPONSIBLE_IDS ichida noto'g'ri ID bor")
        if settings.bito_task_meeting_type and not OBJECT_ID.match(settings.bito_task_meeting_type):
            self.errors.append("BITO_TASK_MEETING_TYPE_ID noto'g'ri format")

    @property
    def enabled(self) -> bool:
        return bool(self.transport and self.s.bito_org_id and self.s.bito_responsible_ids
                    and self.s.bito_task_followup_type and not self.errors)

    # -- yordamchilar -------------------------------------------------------
    def _responsible(self, conv_id: int) -> str:
        key = f"bito_resp:{conv_id}"
        got = self.store.kv_get(key)
        if got and got in self.s.bito_responsible_ids:
            return got
        ids = self.s.bito_responsible_ids
        n = int(self.store.kv_get("bito_rr", "0") or 0)
        self.store.kv_set("bito_rr", str(n + 1))
        chosen = ids[n % len(ids)]
        self.store.kv_set(key, chosen)
        return chosen

    def build_note(self, p: Dict[str, Any], existing: bool) -> str:
        c, o, a = p.get("customer") or {}, p.get("order") or {}, p.get("audit") or {}
        L: List[str] = []
        flag = "OPERATORGA O'TISH · " if p.get("event") == "lead.handoff" else ""
        L.append(f"CORA AI lid #{p.get('conversation_id')} · {flag}{o.get('tier') or '?'}-lid {o.get('score') if o.get('score') is not None else '—'}/100 · {c.get('channel')} · til: {c.get('language')}")
        if existing:
            L.append("BITO'da mavjud mijoz (oldingi lid yoki mijoz) — takroriy yaratilmadi")
        bits = [x for x in (c.get("business_name"), c.get("city")) if x]
        if a.get("branches") is not None:
            bits.append(f"filial {a['branches']}")
        if a.get("employees") is not None:
            bits.append(f"xodim {a['employees']}")
        L.append("Biznes: " + (", ".join(bits) if bits else "aniqlanmagan"))
        if a.get("current_system"):
            L.append(f"Hozirgi tizim: {a['current_system']}")
        if a.get("pains"):
            L.append("Muammolar: " + ", ".join(a["pains"]))
        if a.get("goal"):
            L.append(f"Maqsad: {a['goal']}" + (" (tasdiqlagan)" if a.get("goal_confirmed") else ""))
        L.append(f"Byudjet: {money.budget_label(o.get('budget_range_usd')) if o.get('budget_range_usd') else '?'} → {o.get('package') or '?'} · boshlash: {a.get('urgency') or '?'} · qaror: {a.get('decision_maker') or '?'}")
        if a.get("annual_loss_somoni_display"):
            L.append(f"Yillik yo'qotish {money.somoni_display('~' + str(a['annual_loss_somoni_display']), 'uz')} (mijoz raqamlari bo'yicha)")
        if o.get("recommended_modules_names"):
            L.append("Tavsiya: " + ", ".join(o["recommended_modules_names"]))
        cal = p.get("calendar") or {}
        if cal.get("demo_text"):
            L.append(f"Demo: {cal['demo_text']}")
        if a.get("clarify_at_demo"):
            L.append("Demo'da aniqlang: " + "; ".join(a["clarify_at_demo"]))
        if a.get("quotes"):
            L.append(f"Mijoz iqtiboslari: «{a['quotes'][-1]}»")
        if o.get("tags"):
            L.append("Belgilar: " + ", ".join(o["tags"]))
        if p.get("conversation_url"):
            L.append(f"Suhbat: {p['conversation_url']}")
        return clean_text("\n".join(L), 1900)

    def _task_date(self, tier: str) -> str:
        today = dt.datetime.now(self.tz).date()
        return (today + dt.timedelta(days=1 if tier == "B" else 0)).isoformat()

    # -- asosiy oqim ----------------------------------------------------------
    async def push(self, p: Dict[str, Any]) -> Dict[str, Any]:
        if not self.enabled:
            raise BitoError("BITO sozlanmagan", retryable=False)
        now = time.time()
        if now < self._open_until:
            raise BitoError("BITO vaqtincha o'chirilgan (ketma-ket xatolar)", soft=True)
        try:
            out = await self._push(p)
        except BitoError as e:
            if e.retryable:
                self._fails += 1
                if self._fails >= 5:
                    self._open_until, self._fails = now + 60, 0
            raise
        self._fails = 0
        return out

    async def _call(self, tool: str, args: Dict[str, Any]) -> Any:
        if tool not in ALLOWED_TOOLS:
            raise BitoSecurityError(f"ruxsat etilmagan BITO vositasi: {tool}")
        return await self.transport.call(tool, args)

    @staticmethod
    def _id_of(res: Any) -> Optional[str]:
        if isinstance(res, dict):
            for k in ("_id", "id"):
                v = res.get(k)
                if isinstance(v, str) and OBJECT_ID.match(v):
                    return v
        return None

    async def _push(self, p: Dict[str, Any]) -> Dict[str, Any]:
        conv_id = int(p["conversation_id"])
        event = p.get("event", "lead.reported")
        c, o, cal = p.get("customer") or {}, p.get("order") or {}, p.get("calendar") or {}
        tier = o.get("tier") or "B"
        st = self.store.bito_get(conv_id)
        org = self.s.bito_org_id
        result: Dict[str, Any] = {"conv_id": conv_id, "order_created": False, "tasks": 0}

        # 1) mijoz: telefon bo'yicha qidirish → bo'lsa ishlatamiz (takror yo'q), bo'lmasa yaratamiz
        cid = st["customer_id"]
        if not cid:
            phone = normalize_phone(c.get("phone"))
            existing = None
            if phone:
                found = await self._call("bito_customer_get_by_phone_number", {"phone_number": phone})
                existing = self._id_of(found)
            if existing:
                cid = existing
                self.store.bito_set(conv_id, customer_id=cid, existing=1)
                st["existing"] = 1
            else:
                args: Dict[str, Any] = {"name": clean_field(c.get("name"), 80) or f"CORA lid #{conv_id}",
                                        "organization_ids": [org], "type": "natural"}
                if phone:
                    args["phone_number"] = phone
                if c.get("city"):
                    args["address"] = clean_field(c["city"], 120)
                cid = self._id_of(await self._call("bito_customer_create", args))
                if not cid:
                    raise BitoError("BITO mijoz ID'sini qaytarmadi", retryable=False)
                self.store.bito_set(conv_id, customer_id=cid, existing=0)
            result["customer_id"] = cid

        resp_id = self._responsible(conv_id)
        # 2) buyurtma ("Yangi") — faqat bir marta; keyingi hodisalar vazifa sifatida qo'shiladi (tahrirlash huquqi yo'q)
        oid = st["order_id"]
        if not oid:
            note = self.build_note(p, bool(st.get("existing")))
            oid = self._id_of(await self._call("bito_sale_order_create", {
                "state": self.s.bito_state, "products": [], "organization_id": org, "customer_id": cid,
                "date": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                "discounts": [], "responsible_id": resp_id, "note": note}))
            if not oid:
                raise BitoError("BITO buyurtma ID'sini qaytarmadi", retryable=False)
            self.store.bito_set(conv_id, order_id=oid)
            result["order_created"] = True

        # 3) vazifalar (har biri bir marta)
        who = clean_field(c.get("name"), 60) or f"lid #{conv_id}"
        tel = f" · {c['phone']}" if c.get("phone") else ""
        base = {"responsible_id": resp_id, "organization_id": org, "customer_ids": [cid], "order_ids": [oid]}
        key = f"followup:{event}"
        if key not in self.store.bito_get(conv_id)["done"]:
            head = "OPERATORGA O'TISH — " if event == "lead.handoff" else ""
            await self._call("bito_task_create", dict(base, type_id=self.s.bito_task_followup_type, date=self._task_date(tier),
                             description=clean_text(f"CORA lid #{conv_id} ({tier}): {head}{TIER_DUE.get(tier, '')} — {who}{tel}", 480)))
            self.store.bito_mark(conv_id, key)
            result["tasks"] += 1
        demo_iso = (cal.get("demo_iso") or "")[:10]
        if cal.get("demo_text") and re.match(r"^\d{4}-\d{2}-\d{2}$", demo_iso) and self.s.bito_task_meeting_type:
            dkey = f"demo:{demo_iso}:{cal['demo_text']}"
            if dkey not in self.store.bito_get(conv_id)["done"]:
                await self._call("bito_task_create", dict(base, type_id=self.s.bito_task_meeting_type, date=demo_iso,
                                 description=clean_text(f"BITO demo uchrashuvi — {cal['demo_text']} — {who}{tel}", 480)))
                self.store.bito_mark(conv_id, dkey)
                result["tasks"] += 1
        return result
