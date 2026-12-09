"""Lid/buyurtmalarni tashqi tizimlarga yuborish: BITO CRM (asosiy) + ixtiyoriy universal webhook. Ishonchli navbat (outbox).

Webhook qabul qiluvchi dastur JSON oladi:
  POST CRM_WEBHOOK_URL   Headers: X-Cora-Event, X-Cora-Signature: sha256=<HMAC(secret, body)>
Yuborish muvaffaqiyatsiz bo'lsa — outbox'da qoladi va eksponensial kechikish bilan qayta uriniladi (8 marta).
Tashqariga ketadigan BARCHA mijoz matnlari tozalanadi (boshqaruv/ko'rinmas belgilar, HTML, uzunlik).
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import hmac
import json
import logging
import re
import time
import uuid
from typing import Any, Dict, List, Optional

import httpx

from .bito import BITO_EVENTS, BitoError, BitoSink
from .knowledge import MODULES, digital_maturity, package_for_budget, recommend_modules
from .secure import clean_field, clean_text, normalize_phone, redact

log = logging.getLogger("cora.crm")


def sign(secret: str, body: bytes) -> str:
    return "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()


def _url(s: Any) -> Optional[str]:
    s = clean_field(s, 200)
    return s if s.startswith(("https://", "http://")) else None


def _message(m: Dict[str, Any]) -> Dict[str, Any]:
    return {"role": m.get("role"), "text": clean_text(m.get("text"), 2000), "ts": m.get("ts")}


def build_payload(event: str, cv: Dict[str, Any], ct: Dict[str, Any], base_url: str = "",
                  transcript: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    s = cv["slots"]
    tier = cv.get("tier") or "?"
    mods = recommend_modules(s)
    due = {"A": 15, "B": 24 * 60}.get(tier)
    calc = s.get("calc") or {}
    city, sector = clean_field(s.get("city"), 80), clean_field(s.get("sector"), 40)
    phone = normalize_phone(ct.get("phone"))
    problem = clean_text(s.get("problem"), 1000) or None
    return {
        "event": event,
        "kind": "support" if problem else "lead",
        "problem": {"text": problem, "ts": s.get("ticket_ts")} if problem else None,
        "lead_status": cv.get("lead_status"),
        "transcript": [_message(m) for m in (transcript or [])],
        "conversation_id": cv["id"],
        "idempotency_key": f"cora-conv-{cv['id']}-{event}",
        "customer": {
            "name": clean_field(s.get("name") or ct.get("name"), 80) or None,
            "phone": f"+{phone}" if phone else None, "language": ct.get("lang"),
            "channel": ct.get("channel"), "external_id": ct.get("ext_id"),
            "business_name": clean_field(s.get("business_name"), 100) or None,
            "instagram_url": _url(s.get("instagram_url")), "city": city or None, "sector": sector or None,
        },
        "order": {
            "status": "new_lead", "title": f"CORA lead #{cv['id']} — {sector or '?'}, {city or '?'}", "source": ct.get("channel"),
            "tier": tier, "score": cv.get("score"), "tags": [clean_field(t, 40) for t in (cv.get("tags") or [])],
            "package": package_for_budget(s.get("budget_range")), "budget_range_usd": s.get("budget_range"),
            "budget_exact_usd": s.get("budget_exact_usd"), "recommended_modules": mods,
            "recommended_modules_names": [MODULES[m]["en"] for m in mods],
        },
        "task": ({"title": f"Call CORA lead #{cv['id']}", "due_in_minutes": due, "priority": "high" if tier == "A" else "normal"}
                 if due else None),
        "audit": {
            "maturity_index": digital_maturity(s), "pains": [clean_field(p, 40) for p in (s.get("pains") or [])],
            "goal": clean_text(s.get("goal_text"), 300) or None, "goal_confirmed": s.get("goal_confirmed"),
            "urgency": s.get("urgency"), "decision_maker": s.get("decision_maker"),
            "branches": s.get("branches"), "employees": s.get("employees"), "warehouses": s.get("warehouses"),
            "sku_count": s.get("sku_count"), "current_system": s.get("current_system"),
            "annual_loss_somoni_display": calc.get("annual_loss_display"), "base_gain_somoni_display": calc.get("base_gain_display"),
            "quotes": [clean_text(q, 200) for q in (s.get("quotes") or [])],
            "clarify_at_demo": [clean_text(n, 200) for n in (s.get("manager_notes") or [])], "psycho": s.get("psycho"),
        },
        "calendar": ({"demo_text": clean_field(cv.get("demo_time"), 80), "demo_iso": clean_field(s.get("demo_iso"), 30) or None}
                     if cv.get("demo_time") else None),
        "conversation_url": f"{base_url}/admin/conv/{cv['id']}" if base_url else None,
        "manager": {"id": cv.get("manager_id"), "name": cv.get("manager_name")} if cv.get("manager_id") else None,
    }


class Crm:
    def __init__(self, store, url: str = "", secret: str = "",  # nosec B107
                 client: Optional[httpx.AsyncClient] = None,
                 bito: Optional[BitoSink] = None):
        self.store, self.url, self.secret, self.bito = store, url, secret, bito
        self.client = client or httpx.AsyncClient(timeout=15, follow_redirects=False)
        self.last_results: List[Dict[str, Any]] = []
        self._flush_lock = asyncio.Lock()  # tez (2 s) va oddiy (60 s) navbat bir vaqtda ikki marta yubormasin
        if url and not url.startswith("https://") and "localhost" not in url and "127.0.0.1" not in url:
            log.warning("CRM_WEBHOOK_URL https emas — mijoz telefon raqami ochiq uzatiladi!")

    @property
    def bito_enabled(self) -> bool:
        return bool(self.bito and self.bito.enabled)

    @property
    def enabled(self) -> bool:
        return bool(self.url) or self.bito_enabled

    def emit(self, event: str, cv: Dict[str, Any], ct: Dict[str, Any], base_url: str = "", key: str = "") -> Optional[int]:
        if not self.enabled:
            return None
        transcript = self.store.transcript(cv["id"]) if self.url else None
        payload = build_payload(event, cv, ct, base_url, transcript)
        svc = self.store.last_service(cv["id"]) if self.url else None
        if svc:
            payload["service"] = {"rating": svc.get("rating"), "reason": clean_text(svc.get("reason"), 500) or None,
                                  "staff_name": clean_field(svc.get("staff_name"), 80) or None}
        if key:
            payload["idempotency_key"] = f"cora-conv-{cv['id']}-{event}-{key}"
        first: Optional[int] = None
        if self.url:
            first = self.store.enqueue(event, payload, "webhook", cv["id"])
        if self.bito_enabled and event in BITO_EVENTS:
            i = self.store.enqueue(event, payload, "bito", cv["id"])
            first = first if first is not None else i
        return first

    @property
    def hub_base(self) -> str:
        """Cora Hub ishlarni shu yerdan oladi (faqat CRM_WEBHOOK_URL Cora Hub'niki bo'lsa)."""
        suffix = "/integrations/bot/webhook"
        return self.url[: -len("/webhook")] if self.url.endswith(suffix) and self.secret else ""

    async def _hub_post(self, path: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        body = json.dumps({**data, "ts": time.time()}, ensure_ascii=False).encode()
        try:
            r = await self.client.post(self.hub_base + path, content=body, headers={
                "Content-Type": "application/json", "X-Cora-Signature": sign(self.secret, body)})
        except httpx.HTTPError as e:
            log.info("Cora Hub'ga ulanib bo'lmadi: %s", type(e).__name__)
            return None
        if r.status_code != 200:
            log.warning("Cora Hub %s: HTTP %s", path, r.status_code)
            return None
        return r.json()

    async def staff_payment(self, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Xodim botga to'lov haqida yozdi (chek rasmi + «Tanga Market 3 oy»): Cora Hub o'zi qo'shadi va javob matnini beradi."""
        if not self.hub_base:
            return None
        body = json.dumps({**data, "ts": time.time()}, ensure_ascii=False).encode()
        try:
            r = await self.client.post(self.hub_base + "/staff/payment", content=body, timeout=60, headers={
                "Content-Type": "application/json", "X-Cora-Signature": sign(self.secret, body)})
        except httpx.HTTPError as e:
            log.info("Cora Hub'ga to'lov yuborilmadi: %s", type(e).__name__)
            return None
        if r.status_code != 200:
            log.warning("Cora Hub /staff/payment: HTTP %s", r.status_code)
            return None
        return r.json()

    async def pull_file(self, key: str) -> Optional[bytes]:
        """Xodim Cora Hub'da biriktirgan rasm/ovoz/fayl (mijozga yuborish uchun)."""
        if not self.hub_base:
            return None
        body = json.dumps({"key": key, "ts": time.time()}).encode()
        try:
            r = await self.client.post(self.hub_base + "/files/pull", content=body, timeout=60, headers={
                "Content-Type": "application/json", "X-Cora-Signature": sign(self.secret, body)})
        except httpx.HTTPError as e:
            log.info("Cora Hub fayli olinmadi: %s", type(e).__name__)
            return None
        return r.content if r.status_code == 200 else None

    async def push_file(self, key: str, conv_id: int, kind: str, data: bytes, mime: str = "", name: str = "") -> bool:
        """Mijoz botga yuborgan rasm/ovoz/fayl — Cora Hub suhbatida ko'rinsin."""
        if not self.hub_base or not data:
            return False
        body = json.dumps({"key": key, "conversation_id": conv_id, "kind": kind, "mime": mime, "name": name or None,
                           "data": base64.b64encode(data).decode(), "ts": time.time()}).encode()
        try:
            r = await self.client.post(self.hub_base + "/files", content=body, timeout=60, headers={
                "Content-Type": "application/json", "X-Cora-Signature": sign(self.secret, body)})
        except httpx.HTTPError as e:
            log.info("Cora Hub'ga fayl yuborilmadi: %s", type(e).__name__)
            return False
        if r.status_code != 200:
            log.warning("Cora Hub /files: HTTP %s", r.status_code)
        return r.status_code == 200

    async def pull_commands(self) -> List[Dict[str, Any]]:
        if not self.hub_base:
            return []
        res = await self._hub_post("/commands/pull", {})
        return list((res or {}).get("commands") or [])

    async def ack_commands(self, results: List[Dict[str, Any]]) -> None:
        if self.hub_base and results:
            await self._hub_post("/commands/ack", {"results": results})

    def message(self, conv_id: int, role: str, text: str, ts: float, file: Optional[str] = None,
                author: Optional[str] = None) -> None:
        """Lid allaqachon yuborilgan suhbatdagi har yangi xabar — Cora Hub'da suhbat jonli ko'rinadi."""
        if not self.url:
            return
        self.store.enqueue("lead.message", {
            "event": "lead.message", "conversation_id": conv_id,
            "idempotency_key": f"cora-msg-{conv_id}-{role}-{int(ts * 1000)}",
            "message": {**_message({"role": role, "text": text, "ts": ts}), **({"file": file} if file else {}),
                        **({"author": clean_field(author, 120)} if author else {})},
        }, "webhook", conv_id)

    def notice(self, text: str, conv_id: Optional[int] = None) -> None:
        """Menejer/Support guruhiga ketgan ogohlantirish — Cora Hub bildirishnomalariga ham."""
        if not self.url:
            return
        plain = clean_text(re.sub(r"<[^>]+>", "", text or ""), 1500)
        if not plain:
            return
        if conv_id is None:
            m = re.search(r"conv#(\d+)", plain)
            conv_id = int(m.group(1)) if m else None
        self.store.enqueue("bot.notice", {
            "event": "bot.notice", "conversation_id": conv_id,
            "idempotency_key": f"cora-notice-{uuid.uuid4().hex}",
            "notice": {"text": plain, "ts": time.time()},
        }, "webhook", conv_id)

    async def flush(self) -> int:
        """Navbatdagi yuborilmaganlarni jo'natadi. Qaytadi: muvaffaqiyatli soni (tafsilot: self.last_results)."""
        if not self.enabled:
            self.last_results = []
            return 0
        async with self._flush_lock:
            self.last_results = []
            return await self._flush(self.store.due_outbox(), self.last_results)

    async def flush_live(self) -> int:
        """Faqat Cora Hub webhook navbati — suhbat xabarlari Hub'da bir-ikki soniyada ko'rinsin."""
        if not self.url:
            return 0
        rows = self.store.due_outbox(sink="webhook")
        if not rows:
            return 0
        async with self._flush_lock:
            return await self._flush(self.store.due_outbox(sink="webhook"), [])

    async def _flush(self, rows: List[Dict[str, Any]], results: List[Dict[str, Any]]) -> int:
        ok_n = 0
        for row in rows:
            sink = row.get("sink") or "webhook"
            if sink == "bito":
                if not self.bito_enabled:
                    continue
                try:
                    res = await self.bito.push(row["payload"])
                except BitoError as e:
                    if e.soft:
                        continue            # circuit breaker: urinish hisoblanmaydi
                    log.warning("BITO yozish xatosi (lid #%s): %s", row.get("conv_id"), e)
                    self.store.outbox_result(row["id"], False, str(e), dead=not e.retryable)
                    continue
                self.store.outbox_result(row["id"], True)
                self.store.log("bito", "lead_synced", f"conv:{row.get('conv_id')}",
                               {"order_created": res.get("order_created"), "tasks": res.get("tasks")})
                results.append(dict(res, sink="bito"))
                ok_n += 1
                continue
            if not self.url:
                continue
            body = json.dumps(row["payload"], ensure_ascii=False, default=str).encode()
            headers = {"Content-Type": "application/json", "X-Cora-Event": row["event"]}
            if self.secret:
                headers["X-Cora-Signature"] = sign(self.secret, body)
            try:
                r = await self.client.post(self.url, content=body, headers=headers)
                good = 200 <= r.status_code < 300
                self.store.outbox_result(row["id"], good, "" if good else f"HTTP {r.status_code}")
                ok_n += good
            except httpx.HTTPError as e:
                self.store.outbox_result(row["id"], False, f"{type(e).__name__}: {redact(e)}")
        return ok_n
