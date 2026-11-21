"""Instagram Direct + Facebook Messenger shlyuzi (TZ 7: Meta Graph API webhooks).

Talablar (Cora/Meta tomonida): Instagram Professional akkaunt Facebook sahifaga ulangan; Meta App Review
(instagram_manage_messages, pages_messaging, pages_manage_metadata); Meta Business verifikatsiyasi.
App Review o'tmaguncha shlyuz faqat app'ga qo'shilgan test foydalanuvchilar bilan ishlaydi.

24 soatlik oyna: mijozning oxirgi xabaridan 24 soat o'tgach erkin yozish mumkin emas — send_text() False qaytaradi.
Bu kod Meta serveriga haqiqiy so'rov bilan SINALMAGAN (testlar soxta HTTP bilan) — App Review'dan keyin test qiling.
"""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import logging
import re
import time
from typing import Any, Dict, List, Optional

import httpx

from .brain import Reply
from .i18n import detect, tr
from .secure import clean_text

log = logging.getLogger("cora.meta")
GRAPH = "https://graph.facebook.com/v21.0"
WINDOW = 24 * 3600
COMMENT_TRIGGER = re.compile(r"(direct|директ|\bdm\b|\bлс\b|личк|narx|нарх|цена|price|qancha|қанча|сколько|скок|как купить|хочу|керак|мехоҳам)", re.I)


def verify_signature(app_secret: str, raw: bytes, header: str) -> bool:
    if not app_secret or not header or not header.startswith("sha256="):
        return False
    good = hmac.new(app_secret.encode(), raw, hashlib.sha256).hexdigest()
    return hmac.compare_digest(good, header[7:])


def parse_events(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Meta webhook JSON → tekis hodisalar ro'yxati: {kind: message|comment, channel, sender, text, ...}."""
    obj = payload.get("object")
    channel = {"instagram": "instagram", "page": "messenger"}.get(obj)
    if not channel:
        return []
    out: List[Dict[str, Any]] = []
    for entry in payload.get("entry", []):
        for ev in entry.get("messaging", []) or []:
            msg = ev.get("message") or {}
            if msg.get("is_echo"):
                continue
            sender = (ev.get("sender") or {}).get("id")
            if not sender or str(sender) == str(entry.get("id")) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", str(sender)):
                continue
            text = (msg.get("quick_reply") or {}).get("payload") or msg.get("text")
            if msg.get("mid") is None and ev.get("postback"):
                text = ev["postback"].get("payload") or ev["postback"].get("title")
            attachments = [a.get("type") for a in msg.get("attachments", []) or []]
            if text or attachments:
                out.append({"kind": "message", "channel": channel, "sender": str(sender), "text": text,
                            "attachments": attachments, "mid": msg.get("mid")})
        for ch in entry.get("changes", []) or []:
            if ch.get("field") in ("comments", "feed"):
                v = ch.get("value") or {}
                if channel == "messenger" and not (v.get("item") == "comment" and v.get("verb") == "add"):
                    continue
                cid = v.get("id") or v.get("comment_id")
                text = v.get("text") or v.get("message")
                frm = str((v.get("from") or {}).get("id") or "")
                if cid and text and frm and frm != str(entry.get("id")):
                    out.append({"kind": "comment", "channel": channel, "sender": frm, "text": text, "comment_id": cid})
    return out


class MetaGateway:
    def __init__(self, settings, store, cora_bot, client: Optional[httpx.AsyncClient] = None):
        self.s, self.store, self.cb = settings, store, cora_bot
        self.client = client or httpx.AsyncClient(timeout=15)
        self._seen: Dict[str, float] = {}

    @property
    def enabled(self) -> bool:
        return bool(self.s.meta_page_token and self.s.meta_app_secret and self.s.meta_verify_token)

    # -- yuborish ---------------------------------------------------------
    async def _post(self, path: str, body: Dict[str, Any]) -> bool:
        try:
            # token sarlavhada (URL/query'da EMAS): log, proksi va xato xabarlariga tushmaydi
            r = await self.client.post(f"{GRAPH}/{path}", headers={"Authorization": f"Bearer {self.s.meta_page_token}"}, json=body)
        except httpx.HTTPError as e:
            log.error("meta send failed: %s", type(e).__name__)
            return False
        if r.status_code != 200:
            log.warning("meta send HTTP %s", r.status_code)
        return r.status_code == 200

    def in_window(self, conv: Dict[str, Any]) -> bool:
        return (time.time() - (conv.get("last_user_ts") or 0)) < WINDOW

    async def send_text(self, recipient: str, text: str, quick: Optional[List[str]] = None) -> bool:
        text = re.sub(r"<[^>]+>", "", text)[:1900]       # Meta HTML tushunmaydi
        msg: Dict[str, Any] = {"text": text}
        if quick:
            msg["quick_replies"] = [{"content_type": "text", "title": q[:20], "payload": q[:1000]} for q in quick[:13]]
        return await self._post("me/messages", {"recipient": {"id": recipient}, "messaging_type": "RESPONSE", "message": msg})

    async def deliver(self, reply: Reply, ct: Dict[str, Any]) -> bool:
        if reply.silent or not (reply.text or "").strip():
            return True
        text, quick = reply.text, None
        if reply.buttons and not reply.multi:
            quick = reply.buttons
        elif reply.buttons and reply.multi:   # ko'p tanlov: ro'yxat + "vergul bilan yozing"
            text += "\n" + "\n".join(f"▫️ {b}" for b in reply.buttons)
        return await self.send_text(ct["ext_id"], text, quick)

    # -- kiruvchi ---------------------------------------------------------
    async def handle_webhook(self, raw: bytes, signature: str) -> int:
        if not verify_signature(self.s.meta_app_secret, raw, signature):
            return 403
        try:
            payload = json.loads(raw)
        except ValueError:
            return 400
        for ev in parse_events(payload):
            key = ev.get("mid") or ev.get("comment_id")
            if key:
                if key in self._seen:
                    continue
                self._seen[key] = time.time()
                if len(self._seen) > 5000:
                    self._seen = {k: t for k, t in self._seen.items() if time.time() - t < 3600}
            asyncio.create_task(self._safe(ev))      # Meta 20 soniyada 200 kutadi — fonda ishlaymiz
        return 200

    async def _safe(self, ev: Dict[str, Any]) -> None:
        try:
            if ev["kind"] == "comment":
                await self.on_comment(ev)
            else:
                await self.on_message(ev)
        except Exception:  # noqa: BLE001
            log.exception("meta event failed")

    async def on_message(self, ev: Dict[str, Any]) -> None:
        cb, channel, sender = self.cb, ev["channel"], ev["sender"]
        d = self.store.get_or_create(channel, sender, None, None)
        ct, cv = d["contact"], d["conv"]
        if self.store.is_blocked(ct["id"]):        # bloklangan mijozga javob yo'q
            return
        text = clean_text(ev.get("text") or "", 2000)
        if not text:   # rasm/ovoz/fayl: hozircha Telegram'dagi kabi to'liq emas
            await self.send_text(sender, tr("voice", ct.get("lang")) if "audio" in ev["attachments"] else tr("file_err", ct.get("lang")))
            return
        if not cb.limiter.allow(f"{channel}:{sender}"):
            return
        action = cb.triage(cv, ct, text)
        if action == "silent":
            return
        if action == "relay":
            return await cb.relay_to_managers(cv, ct, text)
        if action == "polite":
            self.store.add_message(cv["id"], "user", text)
            await self.send_text(sender, tr("polite", ct.get("lang")))
            return
        if action == "operator":
            self.store.add_message(cv["id"], "user", text)
            async with cb.locks[f"{channel}:{sender}"]:
                if not ct.get("phone"):                                                  # telefonsiz operator ulanmaydi: avval raqam (yozib)
                    await self.deliver(await cb.start_phone_gate(ct, cv, "client_requested_operator"), ct)
                    return
                if await cb.handoff_now(ct, cv, "client_requested_operator"):
                    return
                reply = await cb.resume_reply(cv["id"], "client_requested_operator")     # menejer yo'q: halol izoh + audit davom etadi (qotib qolmaydi)
                await self.deliver(reply, ct)
            return
        if cb.pending_handoff(cv):                                                       # operator so'rovi raqam kutmoqda
            async with cb.locks[f"{channel}:{sender}"]:
                if cb.accept_phone(ct, cv, text):
                    reply = await cb.finish_pending_handoff(cv["id"])
                    if reply:
                        await self.deliver(reply, ct)
                else:
                    await self.deliver(cb.phone_nag(ct), ct)
            return
        async with cb.locks[f"{channel}:{sender}"]:
            reply = await cb.brain.handle(cv["id"], [{"type": "text", "text": text}], text)
            if reply.handoff and not ct.get("phone"):
                reply = await cb.start_phone_gate(ct, cv, reply.handoff)
            if reply.handoff and not cb.s.manager_chat_id:
                await cb.do_report(cv["id"], handoff_reason=reply.handoff)               # faqat CRM/BITO'ga
                reply = await cb.resume_reply(cv["id"], reply.handoff)
            await self.deliver(reply, ct)
            if reply.handoff:
                await cb.do_report(cv["id"], handoff_reason=reply.handoff)
            elif reply.finish:
                await cb.do_report(cv["id"], final=True)
                await self.send_text(sender, tr("rate", reply.lang))

    async def on_comment(self, ev: Dict[str, Any]) -> None:
        """Post/reels izohi 'narx/Direct' → ochiq javob + Direct'ga xabar (TZ 1)."""
        if not COMMENT_TRIGGER.search(ev["text"]):
            return
        lang, _ = detect(ev["text"], "tj")
        cid = ev["comment_id"]
        self.store.log("meta", "comment_trigger", cid, ev["text"][:120])
        await self._post(f"{cid}/replies", {"message": tr("comment_public", lang)})
        d = self.store.get_or_create(ev["channel"], ev["sender"], None, lang)
        await self._post("me/messages", {"recipient": {"comment_id": cid}, "message": {"text": tr("comment_dm", lang)}})
        self.store.add_message(d["conv"]["id"], "assistant", tr("comment_dm", lang))
        self.store.update_conv(d["conv"]["id"], last_bot_ts=time.time())
