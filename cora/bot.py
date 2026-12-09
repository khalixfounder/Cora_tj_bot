"""Telegram shlyuzi + kanalga bog'liq bo'lmagan oqim (triage, hisobot, handoff, menejer amallari).

Instagram/Messenger (meta.py) ham shu sinfning triage / relay_to_managers / handoff_now / do_report metodlaridan foydalanadi.

XAVFSIZLIK (qisqacha):
  * menejer amallari faqat menejer guruhida VA faqat ruxsat etilgan foydalanuvchilarga (MANAGER_USER_IDS yoki guruh adminlari);
  * callback ma'lumotlari ishonchsiz deb hisoblanadi (tur/oraliq/oq ro'yxat tekshiruvi);
  * bot begona guruhga qo'shilsa — avtomatik chiqib ketadi; botlardan kelgan xabarlar e'tiborsiz;
  * spam/haqorat/injection/flood — "strike" va avtomatik bloklash; kunlik rasm/fayl/ovoz kvotalari;
  * kirish matni tozalanadi (ko'rinmas belgilar), menejerga HTML-xavfsiz (qo'sh escape yo'q) yetkaziladi.
"""
from __future__ import annotations

import asyncio
import base64
import dataclasses
import datetime as dt
import functools
import hashlib
import html
import logging
import os
import re
import tempfile
import time
import uuid
from collections import defaultdict
from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

from telegram import (InlineKeyboardButton, InputFile, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup,
                      ReplyKeyboardRemove, ReplyParameters, Update)
from telegram.constants import ChatAction, ParseMode
from telegram.error import BadRequest, Forbidden, NetworkError, TelegramError
from telegram.ext import (Application, ApplicationHandlerStop, CallbackQueryHandler, ChatMemberHandler, CommandHandler, ContextTypes,
                          MessageHandler, TypeHandler, filters as F)
from telegram.request import HTTPXRequest

from . import admin_report, analytics, docs, filters, groupchat, ics, report, scoring
from . import qa as qa_mod
from .bito import BitoSink
from .brain import Brain, Reply, to_telegram_html
from .config import Settings
from .crm import Crm
from .i18n import LANG_BUTTONS, LANGS, MY, greet_start, lang_from_telegram, tr
from .i18n import detect as detect_lang
from .knowledge import AdminKB
from .profile import setup_manager_menu, setup_support_menu
from .secure import clean_field, clean_text, normalize_phone
from .store import Store
from .stt import Stt, SttError

log = logging.getLogger("cora.bot")
CHANNEL = "telegram"
MAX_FILE = 8 * 1024 * 1024
MAX_PHOTO = 5 * 1024 * 1024
DOC_EXT = (".xlsx", ".xlsm", ".csv", ".txt")
MG_ACTIONS = {"claim", "join", "ask", "rej", "rr", "kp", "kps", "done", "pend", "back", "show", "cont", "later"}
STALE_CARD_SKEW = 600       # s: karta suhbatdan shuncha OLDIN yuborilgan bo'lsa — eski karta (Mac/Telegram soat farqiga zaxira bilan)
REJECT_REASONS = {"price", "unfit", "spam", "other"}
AN_PERIODS = ("today", "7", "30", "all", "pending")
NOTIFY_MODES = ("all", "a", "q")                  # 🔔 hammasi ovozli · 🟢 faqat A-lid/operator ovozli · 🌙 hammasi ovozsiz
USERNAME_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]{3,31}")
MANAGER_ONLY = {"kp", "kps", "rej", "rr", "ask"}          # Support guruhida faqat menejerning o'zi bosadigan amallar (mijozga KP, rad etish, botni qayta yozdirish)
SUPPORT_KINDS = ("leads", "operator", "ratings")        # guruh mavzulari (topic) turlari: /topic <tur>
SUPPORT_WELCOME = ("✅ <b>Support guruhi ulandi!</b>\n"
                   "Endi hamma narsa shu yerga tushadi: mijoz «operator» desa — so'rov, har bir yangi lid kartasi va mijoz yozgan xabarlar.\n\n"
                   "🙋 <b>Men olaman</b> — so'rovni o'zingizga oling\n"
                   "💬 <b>Suhbatga kirish</b> — bot to'xtaydi; mijozga yozish uchun kartaga (yoki mijoz xabariga) <b>reply</b> qiling\n"
                   "📞 <b>Bog'lanildi</b> — mijoz bilan bog'langaningizdan keyin bosing: mijozdan <b>1–5 baho</b> so'raladi, natija shu yerga yoziladi "
                   "(1–2 baho bo'lsa mijoz sababini yozadi)\n"
                   "✅ <b>Bajarildi</b> — oddiy lid ishi tugadi\n"
                   "🔒 KP yuborish, rad etish va «Qayta yozish» faqat menejerga.\n\n"
                   "💬 Kartaga <b>reply</b> qilib matn, rasm, fayl yoki ovozli xabar yuborsangiz — mijozga boradi; mijoz yuborgan rasm/fayl ham shu yerga tushadi.\n"
                   "🤖 Menga yozing: <b>@mention</b> yoki mening xabarimga reply — «kutilayotganlar», «statistika bugun», «#12», «holat», «yordam».\n"
                   "❓ BITO bo'yicha savollarga ham javob beraman: <b>/ask narxi qancha?</b> yoki @mention bilan savol.\n"
                   "📊 /analytics · ⏳ /pending · 🤖 /status · ℹ️ /help — hamma a'zo ishlata oladi.\n\n"
                   "⚙️ Guruhda mavzular (topic) bo'lsa: kerakli mavzuda <code>/topic leads</code> · <code>/topic operator</code> · <code>/topic ratings</code> "
                   "deb yozing (faqat menejer) — shu turdagi xabarlar o'sha mavzuga tushadi. Hozircha hammasi «General»ga keladi.")
QUOTAS = {"img": 10, "doc": 10, "voice": 25}      # kuniga, bir mijozga
HUMAN_IDLE = 30 * 60        # xodim shuncha vaqt jim bo'lsa — operator rejimi "faol emas" deb hisoblanadi (mijoz /start bilan qayta boshlay oladi)
HANDOFF_GRACE = 10 * 60     # operator so'ralgandan keyin shuncha vaqt hali "kutilmoqda" (qayta so'rov takror ogohlantirmaydi)
RESUME_PLACEHOLDER = "(the audit continues — see <state>.resume)"
RESUME_NOTE_STALE = ("The client pressed an expired button (the bot was restarted). Briefly repeat your LAST question (same meaning, short) so they can answer it again. "
                     "Do not move on to a new topic.")
RESUME_NOTE = ("The conversation was paused because a human handoff was requested but nobody could take it yet; the client was already told that a "
               "specialist will reach out later. Continue the audit with ONE short, warm question about the most valuable missing slot. "
               "Do not promise that a human is joining now and do not request a handoff again.")
RESUME_NOTE_ASIDE = ("The client asked a side question about BITO and the system has ALREADY answered it from the verified knowledge base "
                     "(see the last assistant message). Do not repeat or contradict that answer. Continue the audit: briefly repeat your last "
                     "question if it is still unanswered, otherwise ask ONE short question about the most valuable missing slot.")
QA_MAX_TEXT = 600            # bundan uzun xabar — savol-javob emas (audit/LLM oqimi)
QA_AUTO_GAP = 45             # guruhda bot mention'siz javob berganda: shu soniyada ko'pi bilan bitta
TICKET_FOLLOWUP = 30 * 60   # «🆘 Muammo» olingan, lekin «Tugatildi» bosilmagan: shuncha vaqtda bir guruhdan so'raladi
TICKET_ASK = {"uz": "⏰ <b>{name}</b>, mijoz muammosi hal bo'ldimi? (conv#{id})", "ru": "⏰ <b>{name}</b>, проблема клиента решена? (conv#{id})",
              "en": "⏰ <b>{name}</b>, is the client's problem solved? (conv#{id})"}
STAFF_LEFT = {"uz": "↩️ Mijoz /start bosib suhbatdan chiqdi — endi bot javob beradi (conv#{id}).",
              "ru": "↩️ Клиент нажал /start и вышел из диалога — теперь отвечает бот (conv#{id}).",
              "en": "↩️ The client pressed /start and left the chat — the bot answers again (conv#{id})."}
BCAST_HELP = ("📢 <b>Hamma mijozlarga e'lon</b>\nE'lonni hozir shu yerga yuboring 👇 — matn, rasm, video yoki fayl.\n"
              "Keyin bot nechta mijozga borishini ko'rsatadi; faqat «✅ Yuborish» bosilganda jo'natiladi.\nBekor qilish: «bekor» deb yozing.")
TICKET_NOBODY = {"uz": "hech kim olmadi", "ru": "никто не взял", "en": "nobody took it"}
TICKET_BTN = {"uz": ("✅ Tugatildi", "⏳ Hali yo'q"), "ru": ("✅ Решено", "⏳ Ещё нет"), "en": ("✅ Resolved", "⏳ Not yet")}
TICKET_LATER = {"uz": "⏳ 30 daqiqadan keyin yana so'rayman", "ru": "⏳ Спрошу снова через 30 минут", "en": "⏳ I'll ask again in 30 minutes"}
QA_SAME_GAP = 600            # bir guruhda bir xil javob mention'siz takrorlanmasin (10 daqiqa)
NOTIFY_LABELS: Dict[str, Dict[str, str]] = {
    "uz": {"title": "🔔 Bildirishnomalar", "now": "Hozir", "all": "🔔 Har bir lid ovoz bilan", "a": "🟢 Faqat A-lid va operator so'rovi ovoz bilan",
           "q": "🌙 Hammasi ovozsiz (kunlik xulosa 19:00)",
           "hint": "Kartalar baribir shu chatda turadi — ovozsiz rejimda faqat telefon jiringlamaydi. Operator kutayotgan mijoz har doim ovoz bilan keladi."},
    "ru": {"title": "🔔 Уведомления", "now": "Сейчас", "all": "🔔 Каждый лид со звуком", "a": "🟢 Со звуком только A-лиды и запросы оператора",
           "q": "🌙 Всё без звука (сводка дня в 19:00)",
           "hint": "Карточки всё равно остаются в этом чате — в тихом режиме просто не звонит телефон. Клиент, ожидающий оператора, приходит всегда со звуком."},
    "en": {"title": "🔔 Notifications", "now": "Now", "all": "🔔 Every lead with sound", "a": "🟢 Sound only for A-leads and operator requests",
           "q": "🌙 Everything silent (daily summary at 19:00)",
           "hint": "Cards still stay in this chat — silent mode only stops the phone from ringing. A client waiting for an operator always comes with sound."},
}


def _esc(s: str) -> str:
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class _Ignore(Exception):
    """Bloklangan/bot foydalanuvchi — hech narsa qilmaymiz."""


def guarded(fn):
    @functools.wraps(fn)
    async def wrapper(self, update, context):
        try:
            return await fn(self, update, context)
        except _Ignore:
            return None
    return wrapper


def parse_mg(data: str) -> Optional[Tuple[str, int, List[str]]]:
    """'mg:<amal>:<conv_id>[:...]' — oq ro'yxat va tur tekshiruvi. Yaroqsiz bo'lsa None."""
    parts = (data or "").split(":")
    if len(parts) < 3 or parts[0] != "mg" or parts[1] not in MG_ACTIONS or not parts[2].isdigit():
        return None
    if len(parts) != (4 if parts[1] == "rr" else 3):          # qat'iy uzunlik: ortiqcha segmentlar rad etiladi
        return None
    cid = int(parts[2])
    if not (0 < cid < 2 ** 31):
        return None
    if parts[1] == "rr" and parts[3] not in REJECT_REASONS:
        return None
    return parts[1], cid, parts[3:]


class CoraBot:
    def __init__(self, settings: Settings, store: Store, kb: AdminKB, brain: Brain,
                 crm: Optional[Crm] = None, stt: Optional[Stt] = None):
        self.s, self.store, self.kb, self.brain = settings, store, kb, brain
        self.crm = crm or Crm(store, settings.crm_webhook_url, settings.crm_webhook_secret, bito=BitoSink(settings, store))
        store.on_message = self._hub_message
        self.stt = stt or Stt(settings.openai_key)
        self.limiter = filters.RateLimiter()
        self.locks: Dict[Any, asyncio.Lock] = defaultdict(asyncio.Lock)
        self.fwd_map: Dict[int, int] = {}      # menejer guruhidagi xabar id -> conv_id
        self.tz = ZoneInfo(settings.tz)
        self.bot = None                        # build() da to'ladi
        self.meta = None                       # MetaGateway (server.py ulaydi)
        self._flood: Dict[str, int] = defaultdict(int)
        self._admins: set = set()
        self._admins_ts = 0.0
        self._relay_buf: Dict[int, List[str]] = defaultdict(list)     # menejerga yetkazilmagan mijoz xabarlari (bitta xabarga yig'iladi)
        self._relay_tasks: Dict[int, "asyncio.Future"] = {}
        self._bg: set = set()                                         # fon vazifalari (typing, tugma "soati") — GC'dan saqlanadi
        self.fwd_support: Dict[Tuple[int, int], int] = {}             # (Support guruhi, xabar id) -> conv_id
        self._grp_last: Dict[Tuple[int, str], float] = {}             # guruhda bir xil javob takrorlanmasin (spam/loop himoyasi)
        self._vis_cache: Dict[int, Tuple[float, Optional[bool]]] = {}
        self._bcast: Dict[int, Dict[str, Any]] = {}                   # admin tasdiqlashini kutayotgan ommaviy xabar
        self._staff_known: Dict[int, Tuple[bool, float]] = {}            # tg_id -> (Cora Hub xodimimi, qachongacha)
        self._bcast_wait: Dict[int, float] = {}                       # /xabar bosildi: adminning KEYINGI xabari e'lon bo'ladi
        self._seen_chats: set = set()                                  # shu ishga tushishda ro'yxatga olingan guruhlar (bazaga bir marta yoziladi)  # guruhda bot hamma xabarni ko'radimi (30 soniya keshlanadi)
        self.mode = getattr(brain, "mode", "llm")
        self.qa = qa_mod.QA(kb)                                       # BITO bilim bazasi: kim nima so'rasa — tasdiqlangan javob
        self.qa.set_learned(store.learned_all())                      # menejer o'rgatgan javoblar (/teach) — qayta ishga tushganda ham
        # avval ulangan (juftlangan) menejer chati — qayta ishga tushganda ham saqlanadi
        paired = int(store.kv_get("manager_chat_id", "0") or 0)
        if not self.s.manager_chat_id and paired:
            self.s = dataclasses.replace(self.s, manager_chat_id=paired)
        sup = int(store.kv_get("support_chat_id", "0") or 0)           # ulangan Support guruhi qayta ishga tushganda ham saqlanadi
        if not self.s.support_chat_id and sup:
            self.s = dataclasses.replace(self.s, support_chat_id=sup)

    # ------------------------------------------------------------------ app
    def build(self, bot=None) -> Application:
        builder = Application.builder().concurrent_updates(True)
        if bot is not None:
            app = builder.bot(bot).build()
        else:   # sekin tarmoqlar uchun kengaytirilgan vaqt chegaralari (standart 5 s yetmaydi)
            app = (builder.token(self.s.telegram_token)
                   .request(HTTPXRequest(connection_pool_size=32, connect_timeout=20, read_timeout=30, write_timeout=30, pool_timeout=15))
                   .get_updates_request(HTTPXRequest(connect_timeout=20, read_timeout=40, write_timeout=30, pool_timeout=15)).build())
        self.bot = app.bot
        app.add_handler(MessageHandler(F.ChatType.PRIVATE & ~F.COMMAND, self.on_bcast_capture), group=-2)
        app.add_handler(MessageHandler(F.ChatType.PRIVATE & ~F.COMMAND & (F.TEXT | F.PHOTO | F.Document.ALL),
                                       self.on_staff_payment), group=-3)                    # xodim: chek + «Tanga Market 3 oy» → Cora Hub'ga to'lov   # /xabar dan keyingi xabar = e'lon
        app.add_handler(TypeHandler(Update, self._log_update), group=-1)      # kuzatuv: nima kelganini logda ko'rish (matn/ID yozilmaydi)
        app.add_handler(ChatMemberHandler(self.on_my_chat_member, ChatMemberHandler.MY_CHAT_MEMBER))
        app.add_handler(MessageHandler(F.StatusUpdate.MIGRATE, self.on_migrate))
        app.add_handler(CommandHandler("support", self.cmd_support))
        app.add_handler(CommandHandler("topic", self.cmd_topic))
        app.add_handler(CommandHandler("start", self.cmd_start))
        for code in ("tj", "ru", "uz", "en"):
            app.add_handler(CommandHandler(code, self.cmd_lang))
        app.add_handler(CommandHandler("operator", self.cmd_operator))
        app.add_handler(CommandHandler("delete", self.cmd_delete))
        app.add_handler(CommandHandler("help", self.cmd_help))
        app.add_handler(CommandHandler(["analytics", "stats"], self.cmd_analytics))
        app.add_handler(CommandHandler("pending", self.cmd_pending))
        app.add_handler(CommandHandler("settings", self.cmd_settings))
        app.add_handler(CommandHandler("status", self.cmd_status))
        app.add_handler(CommandHandler(["muammo", "problem"], self.cmd_problem))     # «🆘 Muammo»: mijoz muammosini yozadi → guruh + menejer
        app.add_handler(CommandHandler(["xabar", "broadcast"], self.cmd_broadcast))    # admin: hamma mijozlarga bitta xabar (tasdiq bilan)
        app.add_handler(CommandHandler("ask", self.cmd_ask))                           # BITO bo'yicha savol (hamma joyda, hamma uchun)
        app.add_handler(CommandHandler("gaps", self.cmd_gaps))                         # menejer: javobsiz savollar
        app.add_handler(CommandHandler("teach", self.cmd_teach))                       # menejer: javob o'rgatish
        app.add_handler(CommandHandler("skip", self.cmd_skip))
        app.add_handler(CommandHandler("learned", self.cmd_learned))
        app.add_handler(CommandHandler("forget", self.cmd_forget))
        app.add_handler(CallbackQueryHandler(self.on_callback))
        app.add_handler(MessageHandler(F.CONTACT, self.on_contact))
        app.add_handler(MessageHandler(F.ChatType.GROUPS & F.REPLY & (F.PHOTO | F.Document.ALL | F.VOICE | F.AUDIO | F.VIDEO | F.VIDEO_NOTE | F.ANIMATION
                                                                     | F.Sticker.ALL), self.on_staff_media))      # guruhda kartaga rasm/fayl/ovoz bilan reply
        app.add_handler(MessageHandler(F.PHOTO, self.on_photo))
        app.add_handler(MessageHandler(F.Document.ALL, self.on_document))
        app.add_handler(MessageHandler(F.VOICE | F.AUDIO | F.VIDEO_NOTE, self.on_voice))
        app.add_handler(MessageHandler(F.ChatType.PRIVATE & (F.VIDEO | F.ANIMATION), self.on_video))
        app.add_handler(MessageHandler(F.ChatType.PRIVATE & F.LOCATION, self.on_location))
        app.add_handler(MessageHandler(F.TEXT & ~F.COMMAND, self.on_text))
        app.add_error_handler(self.on_error)
        jq = app.job_queue
        if jq:
            jq.run_repeating(self.job_silence, interval=300, first=60)
            jq.run_repeating(self.job_reminders, interval=600, first=120)
            jq.run_repeating(self.job_crm, interval=60, first=20)
            jq.run_repeating(self.job_hub, interval=2, first=15)           # Cora Hub'dagi ishlar (mijozga xabar, holat) — tez, chat kabi
            jq.run_repeating(self.job_live, interval=2, first=10)          # suhbat xabarlari Cora Hub'ga darhol
            jq.run_repeating(self.job_handoff_timeout, interval=120, first=90)
            jq.run_repeating(self.job_ticket_followup, interval=300, first=150)
            jq.run_daily(self.job_digest, time=dt.time(19, 0, tzinfo=self.tz))
            jq.run_daily(self.job_maintenance, time=dt.time(3, 0, tzinfo=self.tz))
        return app

    async def _log_update(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Har bir kelgan yangilanish: faqat TURI (callback nomi, buyruq) — mijoz matni va ID'lari logga yozilmaydi. "Tugma ishlamayapti" tekshiruvi uchun."""
        try:
            ch = getattr(update, "effective_chat", None)
            if ch is not None and getattr(ch, "type", "") in ("group", "supergroup") and ch.id not in self._seen_chats \
                    and not getattr(update, "my_chat_member", None):
                self._seen_chats.add(ch.id)
                self.store.chat_seen(ch.id, ch.type, clean_field(getattr(ch, "title", "") or "", 80))
            if update.callback_query:
                kind = "callback:" + re.sub(r"[^a-z]", "", (update.callback_query.data or "").split(":")[0][:6])
            elif update.my_chat_member:
                kind = "my_chat_member"
            elif update.message:
                m = update.message
                kind = ("command:" + re.sub(r"[^a-z]", "", ((m.text or "").split()[0][1:].split("@")[0].lower())[:10])) if (m.text or "").startswith("/") \
                    else "contact" if getattr(m, "contact", None) else "text" if m.text else "media"
            else:
                kind = "other"
            log.info("update %s", kind)
        except Exception:  # noqa: BLE001 — kuzatuv hech qachon oqimni buzmasin
            pass

    async def on_error(self, update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
        log.error("update failed: %s", type(context.error).__name__, exc_info=context.error)

    # ------------------------------------------------------------- helpers
    def _ctx(self, update: Update):
        u = update.effective_user
        if u is None or getattr(u, "is_bot", False):
            raise _Ignore()
        name = clean_field(getattr(u, "full_name", ""), 80)
        data = self.store.get_or_create(CHANNEL, str(u.id), name, lang_from_telegram(getattr(u, "language_code", None)))
        ct, cv = data["contact"], data["conv"]
        if self.store.is_blocked(ct["id"]):
            raise _Ignore()
        un = getattr(u, "username", None)
        if un and USERNAME_RE.fullmatch(un) and un != ct.get("username"):      # menejer kartasida @username ko'rinsin (faqat qat'iy tekshirilgan)
            self.store.update_contact(ct["id"], username=un)
            ct = dict(ct, username=un)
        return ct, cv

    def _is_manager_chat(self, update: Update) -> bool:
        c = update.effective_chat
        return bool(c and self.s.manager_chat_id and c.id == self.s.manager_chat_id)

    def _group_manager_chat(self, update: Update) -> bool:
        """Menejer GURUHI (manfiy ID): mijoz buyruqlari u yerda e'tiborsiz. Shaxsiy menejer chatida esa egasi botni mijoz sifatida sinab ko'ra oladi."""
        return self._is_manager_chat(update) and self.s.manager_chat_id < 0

    def _try_pair(self, update: Update) -> bool:
        """MANAGER_USERNAMES dagi foydalanuvchi shaxsiy chatda /start bossa — menejer sifatida ulanadi (faqat bir marta).
        Ulangandan keyin faqat RAQAMLI ID bo'yicha tanib olinadi: username'ni keyin boshqa odam egallasa ham huquq olmaydi."""
        u, chat = update.effective_user, update.effective_chat
        if self.s.manager_chat_id or not u or getattr(u, "is_bot", False) or chat.type != "private":
            return False
        uname = (getattr(u, "username", None) or "").lower()
        if not uname or uname not in self.s.manager_usernames:
            return False
        self.store.kv_set("manager_chat_id", str(chat.id))
        self.s = dataclasses.replace(self.s, manager_chat_id=chat.id)
        self.store.log("security", "manager_paired", f"user:{u.id}", {"username": uname})
        return True

    async def _manager_ok(self, user_id: int) -> bool:
        """Menejer amali: MANAGER_USER_IDS berilgan bo'lsa — faqat shular; aks holda guruh ADMINLARI. Xato bo'lsa — rad (fail-closed)."""
        if self.s.manager_chat_id > 0:                      # shaxsiy chat: menejer = shu chat egasi (raqamli ID)
            return user_id == self.s.manager_chat_id
        if self.s.manager_user_ids:
            return user_id in self.s.manager_user_ids
        now = time.time()
        if now - self._admins_ts > 300:
            try:
                admins = await self.bot.get_chat_administrators(self.s.manager_chat_id)
                self._admins = {a.user.id for a in admins}
                self._admins_ts = now
            except Exception as e:  # noqa: BLE001
                log.warning("guruh adminlarini olib bo'lmadi: %s", type(e).__name__)
                self._admins, self._admins_ts = set(), now - 240      # 60 soniyadan keyin qayta uriniladi
        return user_id in self._admins

    def _quota(self, ct: Dict[str, Any], key: str) -> bool:
        day = dt.date.today().isoformat()
        k = f"q:{key}:{ct['id']}:{day}"
        n = int(self.store.kv_get(k, "0") or 0)
        if n >= QUOTAS[key]:
            return False
        self.store.kv_set(k, str(n + 1))
        return True

    def _hub_message(self, conv_id: int, role: str, text: str, ts: float, file: Optional[str] = None,
                     author: Optional[str] = None) -> None:
        """Cora Hub: telefoni bor (ya'ni lidi yuborilgan) suhbatdagi har yangi xabar."""
        if not self.crm.url:
            return
        ct = self.store.contact_by_conv(conv_id)
        if not ct or not ct.get("phone") or (self.store.conv(conv_id) or {}).get("route") == "other":
            return
        self.crm.message(conv_id, role, text, ts, file, author)

    async def _send(self, bot, chat_id: int, text: str, safe_html: bool = False, plain: bool = False, **kw):
        """Odatda model matni (to_telegram_html bilan tozalanadi). safe_html=True: allaqachon xavfsiz HTML (hisobot).
        plain=True: formatsiz (menejer/mijozning erkin matni)."""
        hub = kw.pop("_hub", True)
        if hub and chat_id and chat_id in (self.s.manager_chat_id, self.s.support_chat_id):
            try:
                self.crm.notice(text)                   # Cora Hub bildirishnomasi (lid kartasi va mijoz xabarlari bundan mustasno)
            except Exception:  # noqa: BLE001
                log.warning("Cora Hub'ga ogohlantirish navbatga qo'yilmadi")
        for attempt in range(3):                       # internet uzilsa (TimedOut, ReadError) — 2 marta qayta urinadi, xabar yo'qolmasin
            try:
                if plain:
                    return await bot.send_message(chat_id, text, **kw)
                body = text if safe_html else to_telegram_html(text)
                try:
                    return await bot.send_message(chat_id, body, parse_mode=ParseMode.HTML, **kw)
                except BadRequest:
                    return await bot.send_message(chat_id, re.sub(r"<[^>]+>", "", body), **kw)
            except NetworkError as e:
                if isinstance(e, BadRequest) or attempt == 2:
                    raise
                log.warning("yuborishda tarmoq xatosi (%s) — qayta urinish %d", type(e).__name__, attempt + 1)
                await asyncio.sleep(2 * (attempt + 1))

    async def _alert_once(self, key: str, text: str, hours: float = 6) -> None:
        if not self.s.manager_chat_id:
            return
        k = f"alert:{key}"
        last = float(self.store.kv_get(k, "0") or 0)
        if time.time() - last < hours * 3600:
            return
        self.store.kv_set(k, str(time.time()))
        try:
            await self._send(self.bot, self.s.manager_chat_id, text, plain=True)
        except TelegramError as e:
            log.warning("alert yuborilmadi: %s", type(e).__name__)

    async def send_to_client(self, ct: Dict[str, Any], text: str, remove_kb: bool = False, plain: bool = False) -> bool:
        """Kanalga qarab mijozga yuboradi. Meta 24 soatlik oynasi yopiq bo'lsa False."""
        try:
            if ct["channel"] == "telegram":
                kw = {"reply_markup": ReplyKeyboardRemove()} if remove_kb else {}
                await self._send(self.bot, int(ct["ext_id"]), text, plain=plain, **kw)
                return True
            if self.meta:
                cv = self.store.latest_conv(ct["id"])
                if cv and not self.meta.in_window(cv):
                    return False
                return await self.meta.send_text(ct["ext_id"], text)
        except TelegramError as e:
            log.warning("send_to_client failed: %s", type(e).__name__)
        return False

    # ------------------------------------------------------------- umumiy yordamchilar
    def _lock_key(self, ct: Dict[str, Any]):
        return int(ct["ext_id"]) if ct["channel"] == "telegram" else f"{ct['channel']}:{ct['ext_id']}"

    @staticmethod
    async def _quiet(coro) -> None:
        try:
            await coro
        except TelegramError as e:
            log.debug("fon chaqiruvi: %s", type(e).__name__)
        except Exception:  # noqa: BLE001
            log.exception("fon vazifasi xatosi")

    async def _fire(self, coro) -> None:
        """Fon vazifasi (typing, tugma 'soati', markup tahriri): javobni KUTDIRMAYDI — tarmoq chaqiruvlari parallel ketadi."""
        t = asyncio.ensure_future(self._quiet(coro))
        self._bg.add(t)
        t.add_done_callback(self._bg.discard)
        await asyncio.sleep(0)

    async def _send_threaded(self, chat_id: int, text: str, reply_to: Optional[int] = None, **kw):
        """Menejer chatiga HTML-xavfsiz xabar, kartaga 'reply' qilib. Karta o'chirilgan bo'lsa — reply'siz yuboradi."""
        if reply_to:
            try:
                return await self._send(self.bot, chat_id, text, safe_html=True, reply_to_message_id=reply_to, **kw)
            except BadRequest:
                kw["_hub"] = False                      # birinchi urinishda Cora Hub'ga allaqachon yuborilgan
        return await self._send(self.bot, chat_id, text, safe_html=True, **kw)

    def _touch_staff(self, conv_id: int) -> None:
        """Xodim shu suhbatda amal qildi (reply, 'Suhbatga kirish', 'Olaman', 'Bog'lanildi') — operator rejimi faol hisoblanadi."""
        self.store.kv_set(f"staff:{conv_id}", str(time.time()))

    def human_hold(self, cv: Dict[str, Any]) -> bool:
        """Operator rejimi HOZIR faolmi: xodim yaqinda (30 daq) amal qilgan yoki operator so'rovi yangi (10 daq) — shunda bot aralashmaydi.
        Aks holda operator rejimi 'qotib qolgan' hisoblanadi: mijoz /start yoki «Boshlaymiz» bilan qayta boshlay oladi."""
        if not cv.get("human_mode") or cv.get("lead_status") in ("done", "rejected"):      # ish yopilgan (Bajarildi/Bog'lanildi/Rad) — operator rejimi tugagan
            return False
        now = time.time()
        staff = float(self.store.kv_get(f"staff:{cv['id']}", "0") or 0)
        return now - staff < HUMAN_IDLE or now - (cv.get("handoff_ts") or 0) < HANDOFF_GRACE

    def _in_human_mode(self, cv: Dict[str, Any]) -> bool:
        """Mijoz xodim bilan suhbatda (bot jim, xabarlar xodimga) — triage bilan bir xil qoida: ish yopilgan va xodim faol bo'lmasa, operator rejimi tugaydi."""
        if not cv.get("human_mode"):
            return False
        if cv.get("lead_status") in ("done", "rejected") and not self.human_hold(cv):
            self._release_human(cv["id"])
            return False
        return True

    def _release_human(self, conv_id: int) -> None:
        cv = self.store.conv(conv_id)
        upd: Dict[str, Any] = {"human_mode": 0}
        if cv and cv["status"] == "handed_off":
            upd["status"] = "reported" if cv.get("reported_ts") else "active"
        self.store.update_conv(conv_id, **upd)

    def _clear_handoff(self, conv_id: int) -> None:
        """Inson rejimini o'chiradi (suhbat qotib qolmasin). Yakunlangan/hisobot qilingan lid holati ('ready'/'reported') buzilmaydi."""
        cv = self.store.conv(conv_id)
        upd: Dict[str, Any] = {"human_mode": 0, "unclear": 0}
        if cv and cv["status"] == "handed_off":
            upd["status"] = "active"
        self.store.update_conv(conv_id, **upd)

    @staticmethod
    def _resume_extra(reason: Optional[str]) -> Dict[str, Any]:
        return {"resume": True, "skip_current": reason == "unclear_answers_x2", "resume_note": RESUME_NOTE}

    # ------------------------------------------------------------- TELEFON MAJBURIY: raqamsiz lid/operator so'rovi menejerga TUSHMAYDI
    def pending_handoff(self, cv: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        p = (cv.get("slots") or {}).get("_handoff_pending")
        return p if isinstance(p, dict) else None

    async def start_phone_gate(self, ct: Dict[str, Any], cv: Dict[str, Any], reason: Optional[str]) -> Reply:
        """Operator kerak, lekin telefon yo'q: operator ULANMAYDI, hisobot ketmaydi — avval raqam so'raladi (kontakt tugmasi yoki yozib).
        Raqam kelishi bilan kutib turgan so'rov bajariladi (finish_pending_handoff)."""
        conv_id = cv["id"]
        self._clear_handoff(conv_id)                                   # Claude/shablon inson rejimini yoqib qo'ygan bo'lishi mumkin — qaytaramiz
        self.store.merge_slots(conv_id, {"_handoff_pending": {"reason": reason or "client_requested_operator", "ts": time.time()}})
        self.store.log("bot", "handoff_waiting_phone", str(conv_id), reason or "")
        lang = ct.get("lang") if ct.get("lang") in LANGS else "tj"
        text = tr("phone_for_operator", lang)
        self.store.add_message(conv_id, "assistant", text)
        return Reply(text=text, contact=True, lang=lang)

    def phone_nag(self, ct: Dict[str, Any]) -> Reply:
        lang = ct.get("lang") if ct.get("lang") in LANGS else "tj"
        return Reply(text=tr("phone_nag", lang), contact=True, lang=lang)

    def accept_phone(self, ct: Dict[str, Any], cv: Dict[str, Any], raw: str) -> bool:
        """Mijoz yozgan matn telefon raqami bo'lsa saqlaydi (xalqaro format, 11–15 raqam)."""
        p = normalize_phone(raw)
        if not p:
            return False
        self.store.update_contact(ct["id"], phone="+" + p)
        self.store.merge_slots(cv["id"], {"phone_given": True})
        self.store.log("client", "phone_shared", str(cv["id"]))
        return True

    async def finish_pending_handoff(self, conv_id: int) -> Optional[Reply]:
        """Raqam keldi: kutib turgan operator so'rovi ENDI bajariladi. Menejer ulanmagan bo'lsa — audit davom etadigan Reply qaytadi."""
        cv = self.store.conv(conv_id)
        pend = self.pending_handoff(cv)
        if not pend:
            return None
        slots = cv["slots"]
        slots.pop("_handoff_pending", None)
        self.store.update_conv(conv_id, slots=slots)
        ct = self.store.contact_by_conv(conv_id)
        reason = pend.get("reason") or "client_requested_operator"
        if await self.handoff_now(ct, self.store.conv(conv_id), reason):
            return None
        return await self.resume_reply(conv_id, reason)

    async def _phone_reply(self, update: Update, context, ct: Dict[str, Any], cv: Dict[str, Any], text: str) -> None:
        async with self.locks[update.effective_chat.id]:
            if self.accept_phone(ct, cv, text):
                await context.bot.send_message(update.effective_chat.id, "✅", reply_markup=ReplyKeyboardRemove())
                reply = await self.finish_pending_handoff(cv["id"])
                if reply:
                    await self._deliver(update, context, reply, cv["id"], _resumed=True)
                return
            self.store.add_message(cv["id"], "user", clean_text(text, 300))
            await self._deliver(update, context, self.phone_nag(ct), cv["id"], _resumed=True)

    async def resume_reply(self, conv_id: int, reason: Optional[str], note_key: str = "handoff_no_manager") -> Reply:
        """Operator kerak, lekin hech kim ololmadi (menejer ulanmagan / javob bermadi): suhbatni TO'XTATMAYMIZ.
        Halol izoh (va'dasiz) + auditning keyingi savoli — BITTA xabarda. Inson rejimi o'chiriladi (mijoz qotib qolmaydi)."""
        ct = self.store.contact_by_conv(conv_id)
        lang = ct.get("lang") if ct.get("lang") in LANGS else "tj"
        if self.store.is_blocked(ct["id"]):
            return Reply(text="", silent=True, lang=lang)
        self._clear_handoff(conv_id)
        self.store.merge_slots(conv_id, {"_asked_operator": True})        # menejer kartasida "operator so'ragan" belgisi
        self.store.log("bot", note_key, str(conv_id), reason or "")
        note = tr(note_key, lang)
        self.store.add_message(conv_id, "assistant", note)
        rep = await self.brain.handle(conv_id, [{"type": "text", "text": RESUME_PLACEHOLDER}], "", is_button=True,
                                      extra=self._resume_extra(reason), store_user=False)
        if rep.handoff:                                                   # model yana operator so'rasa ham — qotib qolmaslik uchun qaytaramiz
            self._clear_handoff(conv_id)
        only_note = bool(rep.silent or rep.handoff or not (rep.text or "").strip())
        if only_note:
            return dataclasses.replace(rep, text=note, buttons=[], multi=False, contact=False, handoff=None, finish=False, silent=False, lang=lang)
        return dataclasses.replace(rep, text=f"{note}\n\n{rep.text}", handoff=None, lang=lang)

    async def push_reply(self, context, ct: Dict[str, Any], reply: Reply, conv_id: int) -> None:
        """Botning savolini mijozga (har qanday kanalda) yuboradi — mijoz xabaridan TASHQARI paytda (menejer 'Qayta yozish', timeout)."""
        if reply.silent or not (reply.text or "").strip():
            return
        if reply.handoff and not ct.get("phone"):                    # telefonsiz handoff — avval raqam
            reply = await self.start_phone_gate(ct, self.store.conv(conv_id), reply.handoff)
        if ct["channel"] == "telegram":
            uid = int(ct["ext_id"])
            uctx = SimpleNamespace(user_data=context.application.user_data[uid])
            await self._send(context.bot, uid, reply.text, reply_markup=self._markup(reply, uctx, reply.lang))
            if reply.handoff:
                await self.do_report(conv_id, handoff_reason=reply.handoff)
            elif reply.finish:
                await self.do_finish(context, conv_id, uid)
        elif self.meta:
            await self.meta.deliver(reply, ct)
            if reply.handoff:
                await self.do_report(conv_id, handoff_reason=reply.handoff)
            elif reply.finish:
                await self.do_report(conv_id, final=True)
                await self.meta.send_text(ct["ext_id"], tr("rate", reply.lang))

    def _markup(self, reply: Reply, context, lang: Optional[str]):
        ud = context.user_data
        if reply.contact:
            return ReplyKeyboardMarkup([[KeyboardButton(tr("btn_phone", lang), request_contact=True)]],
                                       resize_keyboard=True, one_time_keyboard=True)
        if reply.buttons and reply.multi:
            ud["opts"], ud["sel"], ud["multi"] = reply.buttons, set(), True
            return self._multi_markup(reply.buttons, set(), lang)
        if reply.buttons:
            ud["opts"], ud["multi"] = reply.buttons, False
            out, cur = [], []
            for i, b in enumerate(reply.buttons):   # qisqa tugmalar yonma-yon, uzunlari alohida qatorda
                btn = InlineKeyboardButton(b, callback_data=f"b:{i}")
                if len(b) > 14:
                    if cur:
                        out.append(cur)
                        cur = []
                    out.append([btn])
                else:
                    cur.append(btn)
                    if len(cur) == 2:
                        out.append(cur)
                        cur = []
            if cur:
                out.append(cur)
            return InlineKeyboardMarkup(out)
        return None

    def _multi_markup(self, opts: List[str], sel: set, lang: Optional[str]) -> InlineKeyboardMarkup:
        rows = [[InlineKeyboardButton(("✅ " if i in sel else "▫️ ") + o, callback_data=f"m:{i}")] for i, o in enumerate(opts)]
        rows.append([InlineKeyboardButton(tr("btn_done", lang), callback_data="m:done")])
        return InlineKeyboardMarkup(rows)

    async def _deliver(self, update: Update, context, reply: Reply, conv_id: int, _resumed: bool = False) -> None:
        chat_id = update.effective_chat.id
        if reply.silent or not (reply.text or "").strip():
            return
        if reply.handoff and not _resumed:
            ct0 = self.store.contact_by_conv(conv_id)
            if ct0 and not ct0.get("phone"):                         # TELEFONSIZ lid/operator so'rovi menejerga TUSHMAYDI: avval raqam so'raladi
                reply = await self.start_phone_gate(ct0, self.store.conv(conv_id), reply.handoff)
                _resumed = True
        if reply.handoff and not self.s.manager_chat_id and not _resumed:
            # Menejer ulanmagan: "mutaxassis hozir ulanadi" va'dasi yolg'on bo'lardi va suhbat qotib qolardi (mijoz yozgani jimgina "uzatilardi").
            # Shuning uchun: lid CRM'ga yoziladi, mijozga halol izoh + auditning keyingi savoli (bitta xabarda) beriladi.
            await self.do_report(conv_id, handoff_reason=reply.handoff)
            reply = await self.resume_reply(conv_id, reply.handoff)
            if reply.silent or not (reply.text or "").strip():
                return
        markup = self._markup(reply, context, reply.lang)
        await self._send(context.bot, chat_id, reply.text, reply_markup=markup)
        if reply.handoff:
            await self.do_report(conv_id, handoff_reason=reply.handoff)
        elif reply.finish:
            await self.do_finish(context, conv_id, chat_id)

    async def _typing(self, context, chat_id: int):
        try:
            await context.bot.send_chat_action(chat_id, ChatAction.TYPING)
        except TelegramError:
            pass

    async def _run_brain(self, update: Update, context, conv_id: int, blocks: List[Dict[str, Any]], history_text: str,
                         is_button: bool = False, extra: Optional[Dict[str, Any]] = None, store_user: bool = True) -> None:
        chat_id = update.effective_chat.id
        async with self.locks[chat_id]:
            await self._fire(self._typing(context, chat_id))          # "yozmoqda…" javobni kutdirmaydi (parallel)
            reply = await self.brain.handle(conv_id, blocks, history_text, is_button, extra, store_user)
            await self._deliver(update, context, reply, conv_id)

    # ----------------------------------------------- kanalga bog'liq bo'lmagan
    def triage(self, cv: Dict[str, Any], ct: Dict[str, Any], text: str) -> Optional[str]:
        """'silent' | 'relay' | 'polite' | 'operator' | None (→ Brain). Tashqi ta'sir: spam belgilash, strike, hash, log."""
        h = hashlib.md5(text.lower().encode(), usedforsecurity=False).hexdigest()
        repeats = cv["repeats"] + 1 if h == cv.get("last_hash") else 0
        self.store.update_conv(cv["id"], last_hash=h, repeats=repeats, reminder_stage=0)
        if cv.get("human_mode"):
            if cv.get("lead_status") in ("done", "rejected") and not self.human_hold(cv):
                self._release_human(cv["id"])                      # ish yopilgan, xodim faol emas: bot yana javob beradi (jim "uzatish" yo'q)
            else:
                return "relay"
        if cv.get("status") == "other" and cv.get("route") == "other" and repeats >= 3:
            return "silent"
        reason = filters.tech_spam(text, is_first=not self.store.history(cv["id"], 1), repeats=repeats)
        if reason:
            self.store.update_conv(cv["id"], status="other", route="other")
            self.store.log("filter", "tech_spam", str(cv["id"]), reason)
            self.store.add_strike(ct["id"], 2)
            return "silent"   # spam Claude'ga yuborilmaydi (pul va menejer vaqti tejaladi); haqiqiy mijoz yana yozsa oqim davom etadi
        if filters.is_abusive(text):
            self.store.log("filter", "abuse", str(cv["id"]))
            self.store.add_strike(ct["id"], 1)
            return "polite"
        if filters.wants_operator(text):
            return "operator"
        return None

    async def handoff_now(self, ct: Dict[str, Any], cv: Dict[str, Any], reason: str) -> bool:
        """Mijoz operator so'radi. True — menejerga topshirildi (bot to'xtadi, karta menejerga ketdi).
        False — menejer ulanmagan: holat O'ZGARMAYDI (faqat CRM'ga yoziladi), chaqiruvchi resume_reply() bilan suhbatni davom ettiradi —
        aks holda mijoz "operator kutyapman" holatida qotib qolardi (yozganlari hech kimga yetmasdi)."""
        if not self.s.manager_chat_id:
            await self.do_report(cv["id"], handoff_reason=reason)
            return False
        self.store.update_conv(cv["id"], status="handed_off", human_mode=1, state="HANDED_OFF", last_bot_ts=time.time())
        text = tr("handoff", ct.get("lang"))
        self.store.add_message(cv["id"], "assistant", text)
        await self.send_to_client(ct, text, remove_kb=True)
        await self.do_report(cv["id"], handoff_reason=reason)
        self.store.kv_set(f"op_alert:{cv['id']}", str(time.time()))
        return True

    async def _operator_request(self, update: Update, context, ct: Dict[str, Any], cv: Dict[str, Any],
                                reason: str = "client_requested_operator") -> None:
        """Telegram: operator so'rovi. Menejer yo'q bo'lsa — halol izoh + audit davom etadi (qotib qolmaydi)."""
        async with self.locks[update.effective_chat.id]:
            if not ct.get("phone"):                                  # TELEFONSIZ operator ulanmaydi: avval raqam so'raladi
                return await self._deliver(update, context, await self.start_phone_gate(ct, cv, reason), cv["id"], _resumed=True)
            if cv.get("human_mode") and time.time() - float(self.store.kv_get(f"op_alert:{cv['id']}", "0") or 0) < HANDOFF_GRACE:
                return await self._send(context.bot, update.effective_chat.id, tr("handoff_again", ct.get("lang")))     # allaqachon yuborilgan — jim emas, takror ogohlantirmaymiz
            if await self.handoff_now(ct, cv, reason):
                return
            reply = await self.resume_reply(cv["id"], reason)
            await self._deliver(update, context, reply, cv["id"], _resumed=True)

    # -- inson rejimida mijoz xabarlari menejerga: bir necha xabar BITTA xabarga yig'iladi, mijozga "yetkazildi" belgisi beriladi
    async def relay_to_managers(self, cv: Dict[str, Any], ct: Dict[str, Any], text: str, file: Optional[str] = None) -> None:
        self.store.add_message(cv["id"], "user", text, file=file)
        self.store.update_conv(cv["id"], last_user_ts=time.time())      # faollik (va Meta 24 soat oynasi) hisobga olinadi
        if not (self.s.manager_chat_id or self.s.support_chat_id):
            return
        self._relay_buf[cv["id"]].append(clean_text(text, 1500))
        if self.s.relay_debounce > 0 and not cv.get("manager_id"):      # hech kim olmagan: ketma-ket xabarlarni bitta qilib yig'amiz
            if cv["id"] not in self._relay_tasks:
                self._relay_tasks[cv["id"]] = asyncio.ensure_future(self._relay_later(cv["id"]))
        else:                                                           # menejer suhbatda: jonli, kechiktirmaymiz
            await self._flush_relay(cv["id"])
        await self._relay_ack(ct, cv)

    async def _relay_media(self, cv: Dict[str, Any], m) -> None:
        """Mijoz (operator rejimida) rasm/fayl/ovoz yubordi: aslini ham xodimlarga ko'rsatamiz (kartaga reply qilib; xodim shunga reply qilsa — mijozga)."""
        if self.s.support_chat_id:
            chat, reply_to, thread = self.s.support_chat_id, self.store.support_card(cv["id"], self.s.support_chat_id), self._support_thread("operator")
        elif self.s.manager_chat_id:
            chat, reply_to, thread = self.s.manager_chat_id, cv.get("report_msg_id"), None
        else:
            return
        kw: Dict[str, Any] = {}
        if reply_to:
            kw["reply_parameters"] = ReplyParameters(message_id=reply_to, allow_sending_without_reply=True)
        if thread:
            kw["message_thread_id"] = thread
        try:
            sent = await self.bot.copy_message(chat_id=chat, from_chat_id=m.chat_id, message_id=m.message_id, **kw)
        except TelegramError as e:
            log.warning("mijoz media'si xodimga yetkazilmadi: %s", type(e).__name__)
            return
        mid = getattr(sent, "message_id", None)
        if mid:
            if chat == self.s.support_chat_id:
                self.fwd_support[(chat, mid)] = cv["id"]
            else:
                self.fwd_map[mid] = cv["id"]

    def _hub_media(self, cv: Dict[str, Any], m) -> Optional[str]:
        """Mijozning rasm/ovoz/video/fayli Cora Hub suhbatida ham ko'rinsin: kalit darhol (xabar shu bilan yoziladi), yuklash fonda."""
        if not self.crm.hub_base:
            return None
        ct = self.store.contact_by_conv(cv["id"])
        if not ct or not ct.get("phone"):
            return None
        kind = self._media_kind(m)
        media = (m.photo[-1] if kind == "photo" else getattr(m, kind, None)) if kind else None
        if not media or kind == "sticker" or (getattr(media, "file_size", 0) or 0) > 20 * 1024 * 1024:
            return None
        key = uuid.uuid4().hex
        mime = getattr(media, "mime_type", None) or {"photo": "image/jpeg", "voice": "audio/ogg", "video_note": "video/mp4"}.get(kind, "")
        name = getattr(media, "file_name", None) or ""

        async def upload() -> None:
            f = await media.get_file()
            data = bytes(await f.download_as_bytearray())
            await self.crm.push_file(key, cv["id"], kind, data, mime, name)

        asyncio.ensure_future(self._quiet(upload()))
        return key

    async def _relay_later(self, conv_id: int) -> None:
        try:
            await asyncio.sleep(self.s.relay_debounce)
            await self._flush_relay(conv_id)
        except Exception:  # noqa: BLE001
            log.exception("relay yetkazilmadi (conv %s)", conv_id)
        finally:
            self._relay_tasks.pop(conv_id, None)

    async def _flush_relay(self, conv_id: int) -> None:
        msgs = self._relay_buf.pop(conv_id, [])
        if not msgs or not (self.s.support_chat_id or self.s.manager_chat_id):
            return
        cv, ct = self.store.conv(conv_id), self.store.contact_by_conv(conv_id)
        if not cv or not ct:
            return
        who = f"<b>{_esc(ct.get('name') or 'mijoz')}</b> [{_esc(ct['channel'])}] · conv#{conv_id}"
        body = _esc(msgs[0]) if len(msgs) == 1 else "\n".join("• " + _esc(m) for m in msgs)
        text = f"💬 {who}\n{body}"
        if self.s.support_chat_id:                                   # Support guruhi ulangan: mijoz xabarlari shu yerga (kartaga reply qilib)
            try:
                chat = self.s.support_chat_id
                m = await self._support_send(text, kind="operator", reply_to=self.store.support_card(conv_id, chat), _hub=False)
                self.fwd_support[(chat, m.message_id)] = conv_id
                return
            except TelegramError as e:                               # guruh ishlamasa — menejer chatiga (xabar yo'qolmasin)
                log.warning("support guruhiga relay yuborilmadi: %s", type(e).__name__)
        if self.s.manager_chat_id:
            m = await self._send_threaded(self.s.manager_chat_id, text, cv.get("report_msg_id"), _hub=False)
            self.fwd_map[m.message_id] = conv_id

    async def _relay_ack(self, ct: Dict[str, Any], cv: Dict[str, Any]) -> None:
        """Mijoz xabari menejerga ketganini bildiradi (ko'pi bilan 2 daqiqada bir marta; menejer yaqinda yozgan bo'lsa — kerak emas)."""
        now = time.time()
        if now - (cv.get("last_bot_ts") or 0) < 300:
            return
        key = f"ack:{cv['id']}"
        if now - float(self.store.kv_get(key, "0") or 0) < 120:
            return
        self.store.kv_set(key, str(now))
        await self.send_to_client(ct, tr("relay_ack", ct.get("lang")))

    def _finalize_score(self, cv_id: int) -> Dict[str, Any]:
        cv = self.store.conv(cv_id)
        ct = self.store.contact_by_conv(cv_id)
        sc = scoring.score_lead(cv["slots"], bool(ct.get("phone")))
        self.store.update_conv(cv_id, score=sc["score"], tier=sc["tier"], tags=sc["tags"])
        return sc

    async def flush_backlog(self) -> int:
        """Menejer ulanmagan paytda yig'ilgan (yakunlangan / operatorga o'tgan) lidlar hisobotini yuboradi — lidlar yo'qolmasin."""
        if not self.s.manager_chat_id:
            return 0
        sent = 0
        for cv in self.store.unreported_closed():
            try:
                reason = "mijoz operator so'ragan (menejer ulanmasdan oldin)" if cv["status"] == "handed_off" else None
                await self.do_report(cv["id"], handoff_reason=reason, emit_crm=False)     # CRM'ga avval yuborilgan — takror yo'q
                sent += 1
            except Exception:  # noqa: BLE001
                log.exception("backlog hisobot yuborilmadi (conv %s)", cv["id"])
        if sent:
            self.store.log("bot", "backlog_reports_sent", "", {"count": sent})
        return sent

    async def do_report(self, conv_id: int, handoff_reason: Optional[str] = None, emit_crm: bool = True,
                        final: Optional[bool] = None) -> None:
        cv = self.store.conv(conv_id)
        ct = self.store.contact_by_conv(conv_id)
        if not ct or cv.get("route") == "other":
            return  # "Boshqa" papka — menejerga yuborilmaydi (TZ 5)
        if not ct.get("phone"):                                      # TELEFONSIZ lid menejerga/guruhga/CRM'ga MUTLAQO tushmaydi
            self.store.log("bot", "report_blocked_no_phone", str(conv_id))
            log.info("telefonsiz lid yuborilmadi (conv %s)", conv_id)
            return
        if cv.get("tier") is None and cv["slots"]:
            self._finalize_score(conv_id)
            cv = self.store.conv(conv_id)
        # buyurtma/lidni BITO'ga va boshqa dasturga (webhook) — Telegram sozlanmagan bo'lsa ham navbatga qo'yiladi
        if emit_crm:
            self.crm.emit("lead.handoff" if handoff_reason else "lead.reported", cv, ct, self.s.public_base_url)
        if not self.s.manager_chat_id:
            log.info("menejer ulanmagan — Telegram kartasi yuborilmadi (conv %s); menejer /start bosganda yetkaziladi", conv_id)
            return
        await self.publish_card(conv_id, handoff_reason, final)

    # ------------------------------------------------------------- lid kartasi: har mijoz = BITTA xabar (joyida yangilanadi)
    def _card_markup(self, cv: Dict[str, Any], reasons: bool = False) -> InlineKeyboardMarkup:
        kb = report.manager_keyboard(cv["id"], self.s.report_lang, kp=cv.get("tier") == "A", status=cv.get("lead_status") or "pending",
                                     claimed=bool(cv.get("claimed_ts")), reasons=reasons, operator=self._has_operator_request(cv),
                                     problem=bool((cv.get("slots") or {}).get("problem")))
        return InlineKeyboardMarkup([[InlineKeyboardButton(b["t"], callback_data=b["d"]) for b in row] for row in kb])

    def _card_text(self, cv: Dict[str, Any], ct: Dict[str, Any]) -> str:
        return report.build_report(cv, ct, self.s.report_lang, (cv.get("slots") or {}).get("_handoff_reason"), ct["channel"])

    def _ping(self, cv: Dict[str, Any], urgent: bool = False) -> bool:
        """Karta ovoz bilan kelsinmi? Menejer /settings da tanlaydi. Operator kutayotgan mijoz har doim ovozli."""
        mode = self.store.kv_get("notify_mode", "all")
        if mode not in NOTIFY_MODES or mode == "all" or urgent or cv.get("human_mode"):
            return True
        return mode == "a" and cv.get("tier") == "A"

    async def _edit_card(self, message_id: int, text: str, markup, chat_id: Optional[int] = None) -> bool:
        """Mavjud kartani joyida yangilaydi. False — karta topilmadi (o'chirilgan): chaqiruvchi yangisini yuboradi."""
        chat = chat_id or self.s.manager_chat_id
        for body, mode in ((text, ParseMode.HTML), (re.sub(r"<[^>]+>", "", text), None)):
            try:
                await self.bot.edit_message_text(body, chat_id=chat, message_id=message_id, parse_mode=mode, reply_markup=markup)
                return True
            except BadRequest as e:
                m = str(e).lower()
                if "not modified" in m:
                    return True
                if "parse" in m or "entit" in m:       # HTML xatosi: formatsiz qayta uriniladi
                    continue
                log.info("karta tahrirlanmadi (%s) — yangisi yuboriladi", m[:60])
                return False
            except TelegramError as e:                 # tarmoq xatosi: dublikat karta yaratmaymiz
                log.warning("karta yangilanmadi (tarmoq): %s", type(e).__name__)
                return True
        return False

    async def _delete_quiet(self, message_id: int, chat_id: Optional[int] = None) -> None:
        try:
            await self.bot.delete_message(chat_id or self.s.manager_chat_id, message_id)
        except TelegramError:
            pass

    async def publish_card(self, conv_id: int, handoff_reason: Optional[str] = None, final: Optional[bool] = None) -> None:
        """Lid kartasini yuboradi yoki yangilaydi. Birinchi marta — yangi xabar; keyin shu xabar joyida tahrirlanadi (holat, yangi ma'lumot).
        Qisman karta (operatorga o'tdi) keyin to'liq auditga aylansa: eskisi o'chirilib yangisi yuboriladi (bitta karta + yangi bildirishnoma)."""
        chat = self.s.manager_chat_id
        if handoff_reason:
            self.store.merge_slots(conv_id, {"_handoff_reason": handoff_reason})
        cv, ct = self.store.conv(conv_id), self.store.contact_by_conv(conv_id)
        now = time.time()
        old_stage, mid = cv.get("card_stage"), cv.get("report_msg_id")
        stage = "final" if (final or cv["status"] == "ready" or old_stage == "final") else "partial"
        upd: Dict[str, Any] = {"card_stage": stage}
        if not cv.get("reported_ts"):
            upd["reported_ts"] = now                    # birinchi hisobot vaqti (A-lid 15 daqiqa SLA shundan hisoblanadi)
        if cv["status"] not in ("handed_off", "rejected"):
            upd["status"] = "reported"
        reopened = bool(handoff_reason and mid and cv.get("lead_status") in ("done", "rejected"))
        if reopened:                                    # bajarilgan lid ustiga mijoz yana operator so'radi — qayta ochiladi
            upd.update(lead_status="pending", done_ts=None)
        if handoff_reason and (not cv.get("handoff_ts") or cv.get("contacted_ts")):      # yangi operator so'rovi: bog'lanish tezligi shundan hisoblanadi
            upd.update(handoff_ts=now, contacted_ts=None, contacted_by=None, svc_rating=None)
        self.store.update_conv(conv_id, **upd)
        cv = self.store.conv(conv_id)
        text, markup = self._card_text(cv, ct), self._card_markup(cv)
        if mid and old_stage == "partial" and stage == "final":
            await self._delete_quiet(mid)
            mid = None
        edited = bool(mid) and await self._edit_card(mid, text, markup)
        if edited:
            if handoff_reason or reopened:              # tahrir telefonni jiringlatmaydi — qisqa ogohlantirish yuboriladi
                lb = report.L.get(self.s.report_lang, report.L["uz"])
                await self._send_threaded(chat, f"{lb['alert_op']} · conv#{conv_id}", mid)
        else:
            m = await self._send(self.bot, chat, text, safe_html=True, reply_markup=markup, _hub=False,
                                 disable_notification=not self._ping(cv, urgent=bool(handoff_reason)))
            mid = m.message_id
            self.store.update_conv(conv_id, report_msg_id=mid)
            self.fwd_map[mid] = conv_id
        self.store.log("bot", "card_updated" if edited else "report_sent", str(conv_id),
                       {"tier": cv.get("tier"), "handoff": handoff_reason, "stage": stage})
        iso = cv["slots"].get("demo_iso")
        if iso and cv["slots"].get("_ics_sent") != iso:  # kalendarga qo'shish uchun .ics (bir marta)
            name = clean_field(cv["slots"].get("name") or ct.get("name") or "mijoz", 60)
            data = ics.build_ics(f"cora-{conv_id}", f"BITO demo — {name}", iso, 30,
                                 f"CORA lead #{conv_id}; tel: {ct.get('phone') or '—'}")
            if data:
                await self.bot.send_document(chat, data.encode("utf-8"), filename=f"demo_{conv_id}.ics",
                                             caption=f"📅 Demo: {clean_field(cv.get('demo_time'), 60)} — kalendarga qo'shing",
                                             reply_to_message_id=mid)
                self.store.merge_slots(conv_id, {"_ics_sent": iso})
        try:                                              # hamma narsa Support guruhiga ham tushadi (menejer kartasi bilan bir xil)
            await self._mirror_to_support(conv_id, upgraded=(old_stage == "partial" and stage == "final"), alert=bool(handoff_reason or reopened))
        except Exception:  # noqa: BLE001 — guruh xatosi asosiy oqimni buzmasin
            log.exception("support guruhiga karta yuborilmadi (conv %s)", conv_id)

    def _has_operator_request(self, cv: Dict[str, Any]) -> bool:
        s = cv.get("slots") or {}
        return bool(s.get("_handoff_reason") or s.get("_asked_operator"))

    async def _mirror_to_support(self, conv_id: int, upgraded: bool = False, alert: bool = False) -> None:
        """Karta Support guruhiga ham tushadi: har suhbat uchun guruhda BITTA karta (menejer kartasi bilan bir xil, joyida yangilanadi)."""
        chat = self.s.support_chat_id
        if not chat:
            return
        cv, ct = self.store.conv(conv_id), self.store.contact_by_conv(conv_id)
        if not cv or not ct:
            return
        text, markup = self._card_text(cv, ct), self._card_markup(cv)
        mid = self.store.support_card(conv_id, chat)
        if mid and upgraded:                                         # qisman karta to'liqqa aylandi: eskisi o'chadi, yangisi keladi
            await self._delete_quiet(mid, chat)
            mid = None
        if mid and await self._edit_card(mid, text, markup, chat):
            if alert:                                                # tahrir telefonni jiringlatmaydi — qisqa ogohlantirish
                lb = report.L.get(self.s.report_lang, report.L["uz"])
                await self._support_send(f"{lb['alert_op']} · conv#{conv_id}", kind="operator", reply_to=mid)
            return
        op = self._has_operator_request(cv)
        m = await self._support_send(text, kind="operator" if op else "leads", reply_markup=markup, silent=not self._ping(cv, urgent=op), _hub=False)
        self.store.set_support_card(conv_id, chat, m.message_id)
        self.fwd_support[(chat, m.message_id)] = conv_id

    async def refresh_card(self, conv_id: int, reasons: bool = False) -> bool:
        """Karta(lar) MAVJUD bo'lsa joyida yangilaydi (holat, tugmalar): menejer chatida ham, Support guruhida ham. O'chirilgan bo'lsa — qayta yuboradi."""
        cv, ct = self.store.conv(conv_id), self.store.contact_by_conv(conv_id)
        if not cv or not ct:
            return False
        done = False
        if cv.get("report_msg_id") and self.s.manager_chat_id:
            if not await self._edit_card(cv["report_msg_id"], self._card_text(cv, ct), self._card_markup(cv, reasons=reasons)):
                await self.publish_card(conv_id)
            done = True
        chat = self.s.support_chat_id
        mid = self.store.support_card(conv_id, chat) if chat else None
        if mid:
            try:
                if not await self._edit_card(mid, self._card_text(cv, ct), self._card_markup(cv), chat):
                    await self._mirror_to_support(conv_id)
            except TelegramError as e:
                log.warning("support kartasi yangilanmadi: %s", type(e).__name__)
            done = True
        return done

    async def do_finish(self, context, conv_id: int, chat_id: int) -> None:
        cv = self.store.conv(conv_id)
        ct = self.store.contact_by_conv(conv_id)
        lang = ct.get("lang") or "uz"
        await self.do_report(conv_id, final=True)             # audit tugadi: to'liq karta (qisman karta bo'lsa — almashtiriladi)
        cv = self.store.conv(conv_id)
        if (ct.get("phone") or cv.get("demo_time")) and not cv.get("pdf_sent"):
            try:
                with tempfile.TemporaryDirectory() as td:
                    path = os.path.join(td, "CORA_audit.pdf")
                    if report.build_pdf(path, cv, ct, lang, self.s.pdf_font, self.kb.data.get("contacts", {}).get("telegram", "@bito_tajikistan")):
                        with open(path, "rb") as fh:
                            await context.bot.send_document(chat_id, fh, filename="CORA_audit.pdf", caption=tr("pdf_caption", lang))
                        self.store.update_conv(conv_id, pdf_sent=1)
            except Exception:  # noqa: BLE001 — PDF xatosi suhbatni buzmasin
                log.exception("pdf failed")
        rows = [[InlineKeyboardButton(f"{n}⭐", callback_data=f"rate:{n}") for n in range(1, 6)]]
        await self._send(context.bot, chat_id, tr("rate", lang), reply_markup=InlineKeyboardMarkup(rows))

    # ------------------------------------------------------------- guruhga qo'shilish
    # ------------------------------------------------------------- Support guruhi (operatorlar)
    def _is_manager_id(self, user_id: int) -> bool:
        """Menejerning RAQAMLI ID'si (username emas)."""
        if self.s.manager_chat_id > 0:
            return user_id == self.s.manager_chat_id
        return bool(self.s.manager_chat_id) and user_id in self.s.manager_user_ids

    def _is_support_chat(self, update: Update) -> bool:
        c = update.effective_chat
        return bool(c and self.s.support_chat_id and c.id == self.s.support_chat_id)

    # ------------------------------------------------------------- guruh yordamchisi: Support / menejer guruhida to'liq muloqot
    def _staff_group(self, update: Update) -> bool:
        """Xodimlar guruhi: ulangan Support guruhi yoki (manfiy ID bo'lsa) menejer guruhi."""
        return self._is_support_chat(update) or self._group_manager_chat(update)

    def _bot_ident(self) -> Tuple[str, int]:
        """(username, id) — Telegram'dan (initialize'dan keyin); aniqlab bo'lmasa ('', 0)."""
        try:
            return (self.bot.username or "").lower(), int(self.bot.id)
        except Exception:  # noqa: BLE001 — bot hali initialize qilinmagan
            return "", 0

    def _addressed(self, m) -> bool:
        """Xabar botga qaratilganmi: @mention yoki botning o'z xabariga reply."""
        uname, bid = self._bot_ident()
        text = getattr(m, "text", None) or getattr(m, "caption", None) or ""
        if uname and re.search(rf"(?<![\w@])@{re.escape(uname)}(?!\w)", text, re.I):
            return True
        rfu = getattr(getattr(m, "reply_to_message", None), "from_user", None)
        return bool(rfu and ((bid and getattr(rfu, "id", None) == bid) or (uname and (getattr(rfu, "username", "") or "").lower() == uname)))

    async def _reply_here(self, update: Update, context, text: str, *, safe_html: bool = True, **kw):
        """Buyruq/savol yozilgan joyga javob: guruhda — o'sha mavzuga (topic) va o'sha xabarga reply bo'lib."""
        chat, m = update.effective_chat, update.message
        if chat.type != "private":
            th = getattr(m, "message_thread_id", None)
            if th and getattr(m, "is_topic_message", False):
                kw.setdefault("message_thread_id", th)
            mid = getattr(m, "message_id", None)
            if mid:
                kw.setdefault("reply_parameters", ReplyParameters(message_id=mid, allow_sending_without_reply=True))
        return await self._send(context.bot, chat.id, text, safe_html=safe_html, **kw)

    def _grp_gate(self, chat_id: int, kind: str, gap: float) -> bool:
        """Guruhda bir xil javob qayta-qayta chiqmasin: 'kind' bo'yicha 'gap' soniyada ko'pi bilan bir marta."""
        now, key = time.time(), (chat_id, kind)
        if now - self._grp_last.get(key, 0.0) < gap:
            return False
        self._grp_last[key] = now
        return True

    async def _group_visibility(self, chat_id: int) -> Optional[bool]:
        """True: bot guruhdagi HAMMA xabarni ko'radi (admin yoki maxfiylik o'chiq); False: faqat /buyruq, mention, reply; None: aniqlab bo'lmadi."""
        hit = self._vis_cache.get(chat_id)
        if hit and time.time() - hit[0] < 30:
            return hit[1]
        val: Optional[bool]
        try:
            me = await self.bot.get_me()
            if getattr(me, "can_read_all_group_messages", None):
                val = True
            else:
                mem = await self.bot.get_chat_member(chat_id, me.id)
                val = getattr(mem, "status", "") in ("administrator", "creator")
        except Exception:  # noqa: BLE001 — aniqlab bo'lmasa, ogohlantirish chiqmaydi
            val = None
        self._vis_cache[chat_id] = (time.time(), val)
        return val

    def _quick_buttons(self) -> InlineKeyboardMarkup:
        b = groupchat.BTN.get(self.s.report_lang, groupchat.BTN["uz"])
        return InlineKeyboardMarkup([[InlineKeyboardButton(b["today"], callback_data="an:today"), InlineKeyboardButton(b["pending"], callback_data="an:pending")]])

    async def _group_help(self, update: Update, context) -> None:
        u = update.effective_user
        if not u or getattr(u, "is_bot", False):
            return
        if not self._staff_group(update):
            return await self._not_connected_hint(update, context)
        if self._group_manager_chat(update) and not await self._manager_ok(u.id):
            return
        if not self.limiter.allow(f"g:{u.id}"):
            return
        text = groupchat.help_text(self.s.report_lang, self._bot_ident()[0])
        if await self._group_visibility(update.effective_chat.id) is False:
            text += "\n\n" + groupchat.pick(groupchat.VIS_LIMITED, self.s.report_lang)
        await self._reply_here(update, context, text, reply_markup=self._quick_buttons())

    async def _not_connected_hint(self, update: Update, context, manager_hint: bool = False) -> None:
        """Xodimlar guruhi bo'lmagan guruhda /start, /help: jim turmaymiz (kam: 1 daqiqada bir marta).
        Ochiq rejim (GROUPS_OPEN=1) — BITO savol-javobi qanday ishlashi; qat'iy rejim — guruhni menejer /start bilan ulashi kerakligi."""
        chat = update.effective_chat
        if chat.type not in ("group", "supergroup") or not self._grp_gate(chat.id, "nc", 60):
            return
        if not self.s.groups_open:
            if self.s.manager_chat_id:
                await self._reply_here(update, context, groupchat.pick(groupchat.NOT_CONNECTED, self.s.report_lang))
            return
        text = self._intro_text(update.effective_user)
        if manager_hint:
            text += "\n\n" + groupchat.pick(groupchat.QA_GROUP_MANAGER_HINT, self.s.report_lang)
        await self._reply_here(update, context, text)

    # ------------------------------------------------------------- BITO savol-javobi (bilim bazasi): shaxsiy chat va istalgan guruh
    @staticmethod
    def _user_lang(u) -> str:
        """Guruhda javob tili uchun boshlang'ich taxmin: Telegram interfeys tili (tojik UI yo'q — odatda rus)."""
        return lang_from_telegram(getattr(u, "language_code", None)) or "ru"

    def _intro_text(self, u) -> str:
        """Guruh tanishtiruvi: o'zbek/rus interfeysi bo'lsa — o'sha tilda, aks holda (ingliz interfeysi ham) TOJIK + RUS (Tojikiston bozori)."""
        ui = lang_from_telegram(getattr(u, "language_code", None))
        m = groupchat.mention(self._bot_ident()[0])
        if ui in ("uz", "ru"):
            return qa_mod.GROUP_INTRO[ui].replace("{mention}", m)
        return qa_mod.GROUP_INTRO["tj"].replace("{mention}", m) + "\n\n" + qa_mod.GROUP_INTRO["ru"].replace("{mention}", m)

    def _group_lang(self, text: str, u, staff: bool) -> Optional[str]:
        """Guruhda javob tili: savol qaysi tilda yozilgan bo'lsa — o'sha. Aniqlanmasa: xodimlar guruhida menejer tili; mijozlar guruhida
        o'zbek/rus interfeysi tili, aks holda None — javob TOJIK + RUS (ingliz interfeysi = inglizcha javob EMAS)."""
        lang, _ = detect_lang(text or "", None)
        if lang in LANGS:
            return lang
        if staff:
            return self.s.report_lang if self.s.report_lang in LANGS else "uz"
        ui = lang_from_telegram(getattr(u, "language_code", None))
        return ui if ui in ("uz", "ru") else None

    @staticmethod
    def _qa_lang(text: str, fallback: str) -> str:
        lang, _ = detect_lang(text or "", fallback)
        return lang if lang in LANGS else (fallback if fallback in LANGS else "ru")

    @staticmethod
    def _two(table: Dict[str, str], lang: Optional[str]) -> str:
        return table[lang] if lang else table["tj"] + "\n\n" + table["ru"]

    def _qa_markup(self, ans: "qa_mod.Answer", lang: str) -> Optional[InlineKeyboardMarkup]:
        """'Yana' (javobdan keyin) yoki 'qaysi mavzu?' (aniqlashtirish) tugmalari. Callback: qa:<til>:<yozuv id> (oq ro'yxat bilan tekshiriladi)."""
        if not ans.options:
            return None
        pre = "➕ " if ans.kind == "answer" else ""
        btns = [InlineKeyboardButton((pre + html.unescape(lbl))[:60], callback_data=f"qa:{lang}:{eid}") for eid, lbl in ans.options[:8]]
        rows = [btns[i:i + 2] for i in range(0, len(btns), 2)] if len(btns) > 3 else [[b] for b in btns]    # 4–8 tugma («qaysi dastur bilan?») — 2 tadan
        return InlineKeyboardMarkup(rows)

    def _log_gap(self, text: str, lang: str, src: str) -> None:
        """Javob topilmagan savol — o'rganish ro'yxatiga (shaxssiz, telefon/token yashirilgan, shifrlangan). Menejer: /gaps → /teach."""
        try:
            self.store.gap_add(clean_text(text, 300), qa_mod.gap_key(text), lang, src)
        except Exception:  # noqa: BLE001 — o'rganish ro'yxati asosiy oqimni buzmasin
            log.exception("kb gap yozilmadi")

    @staticmethod
    def _replies_to_someone(m) -> bool:
        """Xabar boshqa odamning xabariga javobmi (odamlar o'zaro gaplashyapti)? Forum mavzusidagi 'mavzu boshi' — javob emas."""
        rt = getattr(m, "reply_to_message", None)
        if rt is None:
            return False
        if getattr(m, "is_topic_message", False) and getattr(rt, "message_id", None) == getattr(m, "message_thread_id", None):
            return False
        return True

    async def _group_kb(self, update: Update, context, addressed: bool, staff: bool, text: Optional[str] = None) -> bool:
        """Guruhda BITO savoli → bilim bazasidan javob (o'sha mavzuda, o'sha xabarga reply). True — javob berildi (yoki ataylab jim qolindi).
        Mention'siz (bot guruhni ko'rsa): faqat ANIQ savol, juda ishonchli moslik, boshqa odamga javob bo'lmagan xabar va kam-kam (spam yo'q)."""
        m, u, chat = update.message, update.effective_user, update.effective_chat
        if not m or not u or getattr(u, "is_bot", False):
            return False
        raw = text if text is not None else (m.text or "")
        if len(raw) > QA_MAX_TEXT * 2:
            return False
        q = clean_text(groupchat.strip_mentions(raw), QA_MAX_TEXT).strip()
        if not q:
            return False
        if not addressed:
            if not self.s.group_auto_answer or len(q) > 300 or not qa_mod.strong_question(q) or self._replies_to_someone(m):
                return False
        glang = self._group_lang(q, u, staff)
        lang = glang or "ru"                                         # None — tojik + rus (tugmalar ruscha)
        ans = self.qa.ask(q, lang, min_score=0.0 if addressed else qa_mod.AUTO_MIN)
        if not addressed:
            if ans.kind != "answer":
                return False
            if not self._grp_gate(chat.id, f"qa:{ans.entry_id}", QA_SAME_GAP) or not self._grp_gate(chat.id, "qa_auto", QA_AUTO_GAP):
                return False
        if ans.kind == "none" and not (qa_mod.is_question(q) and self.qa.relevant(q, ans)):
            if staff:
                return False                                        # savol emas / mavzudan tashqari — chaqiruvchi "tushunmadim" menyusini ko'rsatadi
            if not self.limiter.allow(f"qa:{u.id}") or not self._grp_gate(chat.id, "nc", 60):
                return True
            body = (self._two(qa_mod.OFF_TOPIC, glang) if qa_mod.is_question(q) else
                    (qa_mod.GROUP_INTRO[glang].replace("{mention}", groupchat.mention(self._bot_ident()[0])) if glang else self._intro_text(u)))
            await self._reply_here(update, context, body)
            return True
        if not self.limiter.allow(f"qa:{u.id}"):
            return True
        if ans.kind == "none":
            tg = qa_mod.contact_handle(self.kb)
            body = "\n\n".join(qa_mod.NO_ANSWER[x] + (qa_mod.NO_ANSWER_GROUP[x].replace("{tg}", tg) if tg else "") for x in ([glang] if glang else ["tj", "ru"]))
            self._log_gap(q, lang, "staff" if staff else "group")
        elif ans.kind == "answer" and not glang:                       # tojik + rus
            body = "\n\n".join(a.text for a in (self.qa.render(ans.entry_id, "tj"), ans) if a)
        elif ans.kind == "clarify" and not glang:
            body = qa_mod.CLARIFY["tj"] + "\n" + qa_mod.CLARIFY["ru"]
        else:
            body = ans.text
        await self._reply_here(update, context, body, reply_markup=self._qa_markup(ans, lang))
        self.store.log("bot", "qa_group", f"chat:{chat.id}", {"kind": ans.kind, "entry": ans.entry_id, "auto": not addressed})
        return True

    async def _group_qa(self, update: Update, context) -> None:
        """Xodimlar guruhi bo'lmagan istalgan guruh (GROUPS_OPEN=1): bot BITO savollariga javob beradi. Lid, karta, analitika bu yerda YO'Q,
        guruh a'zolari kontakt sifatida saqlanmaydi."""
        chat, m = update.effective_chat, update.message
        if chat.type not in ("group", "supergroup") or not self.s.groups_open or not m:
            return
        if getattr(m, "sender_chat", None) is not None or getattr(m, "is_automatic_forward", False):
            return                                                  # kanal / anonim admin nomidan — shaxs emas
        await self._group_kb(update, context, addressed=self._addressed(m), staff=False)

    # ------------------------------------------------------------- «🆘 Muammo» (mijoz muammosi → guruh + menejer → xodim → baho + izoh)
    @staticmethod
    def _first_name(u) -> str:
        n = clean_field(getattr(u, "first_name", None) or getattr(u, "full_name", None) or "", 40)
        return n.split(" ")[0] if n else "—"

    async def _staff_notice(self, cv: Dict[str, Any]) -> None:
        """Mijoz /start bilan operator suhbatidan chiqdi — xodimlarga (kartaga reply qilib) aytiladi."""
        text = STAFF_LEFT.get(self.s.report_lang, STAFF_LEFT["uz"]).format(id=cv["id"])
        try:
            if self.s.support_chat_id:
                await self._support_send(text, kind="operator", reply_to=self.store.support_card(cv["id"], self.s.support_chat_id), silent=True)
            elif self.s.manager_chat_id:
                await self._send_threaded(self.s.manager_chat_id, text, cv.get("report_msg_id"))
        except TelegramError as e:
            log.warning("xodimga xabar yuborilmadi: %s", type(e).__name__)

    async def _qa_side_answer(self, update: Update, context, ct: Dict[str, Any], cv: Dict[str, Any], text: str) -> None:
        """Operator rejimida ham aniq BITO savoliga bilim bazasidan javob (faqat ishonchli javob; noaniq bo'lsa — xodim javob beradi)."""
        lang0 = ct.get("lang") if ct.get("lang") in LANGS else "tj"
        lang = self._qa_lang(text, lang0) if len(text) > 6 else lang0
        ans = self.qa.ask(text, lang)
        if ans.kind != "answer":
            return
        await self._send(context.bot, update.effective_chat.id, ans.text, safe_html=True, reply_markup=self._qa_markup(ans, lang))
        self.store.add_message(cv["id"], "assistant", qa_mod.plain(ans.text))

    def _returning(self, ct: Dict[str, Any], cv: Dict[str, Any]) -> bool:
        """Mijoz oldin bot bilan ishlaganmi: telefoni bor, oldingi suhbatdan profil ko'chgan yoki avval lid/hisobot bo'lgan."""
        if ct.get("phone") or (cv.get("slots") or {}).get("_prev_conv"):
            return True
        return any(c["id"] != cv["id"] and (c.get("reported_ts") or (c.get("slots") or {}).get("name")) for c in self.store.recent_convs(ct["id"], 3))

    @staticmethod
    def _awaiting_problem(cv: Dict[str, Any]) -> bool:
        ts = (cv.get("slots") or {}).get("_await_problem")
        return bool(ts) and time.time() - float(ts) < 86400

    @guarded
    async def cmd_problem(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if update.effective_chat.type != "private" or self._group_manager_chat(update):
            return
        ct, cv = self._ctx(update)
        await self._problem_start(update, context, ct, cv)

    async def _problem_start(self, update: Update, context, ct: Dict[str, Any], cv: Dict[str, Any]) -> None:
        if (cv.get("reported_ts") or cv.get("human_mode") or cv.get("status") in ("ready", "reported", "rejected", "handed_off")
                or (cv.get("slots") or {}).get("problem")):
            cv = self.store.new_conv(ct["id"])                       # har bir muammo — alohida karta (operator bilan suhbat davom etayotgan bo'lsa ham)
        self.store.merge_slots(cv["id"], {"_await_problem": time.time()})
        lang = ct.get("lang") if ct.get("lang") in LANGS else "tj"
        await self._send(context.bot, update.effective_chat.id, tr("problem_ask", lang))

    async def _take_problem(self, update: Update, context, ct: Dict[str, Any], cv: Dict[str, Any], text: str) -> None:
        problem = clean_text(text, 1500)
        if len(problem) < 2:
            return
        slots = dict(cv.get("slots") or {})
        slots.pop("_await_problem", None)
        slots.update(problem=problem, ticket_ts=time.time())
        self.store.update_conv(cv["id"], slots=slots, last_user_ts=time.time())
        self.store.add_message(cv["id"], "user", f"[muammo] {problem}")
        self.store.log("client", "problem_reported", str(cv["id"]))
        await self._operator_request(update, context, ct, self.store.conv(cv["id"]), reason="problem")     # telefon majburiy → karta guruhga va menejerga

    def _home_menu(self, ct: Dict[str, Any], cv: Dict[str, Any]):
        """Qaytgan mijozning /start menyusi: so'rovlarim · savol · muammo · operator · (audit tugamagan bo'lsa) davom · til."""
        lang = ct.get("lang") if ct.get("lang") in LANGS else "tj"
        name = clean_field((cv.get("slots") or {}).get("name") or "", 40)
        text = to_telegram_html(tr("welcome_back", lang, name=f", {name}" if name else ""))
        done = bool(((cv.get("slots") or {}).get("_tpl") or {}).get("done")) or cv.get("status") in ("ready", "reported", "rejected")
        rows = [[InlineKeyboardButton(tr("btn_my", lang), callback_data="my"), InlineKeyboardButton(tr("btn_ask", lang), callback_data="qq")],
                [InlineKeyboardButton(tr("btn_problem", lang), callback_data="pr"), InlineKeyboardButton(tr("btn_operator", lang), callback_data="op")]]
        if not done:
            rows.append([InlineKeyboardButton(tr("btn_continue", lang), callback_data="go")])
        rows.append([InlineKeyboardButton(flag.split(" ")[0], callback_data=f"lang:{code}") for code, flag in LANG_BUTTONS])
        return text, InlineKeyboardMarkup(rows)

    def _my_status(self, ct: Dict[str, Any]) -> str:
        """«📋 Mening so'rovlarim»: audit, mutaxassis va muammolar holati (faqat shu mijozniki)."""
        lang = ct.get("lang") if ct.get("lang") in LANGS else "tj"
        lb = MY[lang]
        lines = [lb["title"]]
        for cv in self.store.recent_convs(ct["id"], 8):
            s = cv.get("slots") or {}
            if cv.get("lead_status") in ("done", "rejected"):
                st = lb["done"]
            elif cv.get("manager_name"):
                st = lb["staff"].format(name=_esc(clean_field(cv["manager_name"], 40).split(" ")[0]))
            else:
                st = lb["wait"]
            if s.get("problem"):
                rate = f" · {'⭐' * int(cv['svc_rating'])}" if cv.get("svc_rating") else ""
                lines.append(f"{lb['ticket'].format(p=_esc(str(s['problem'])[:50]))} — {st}{rate}")
            else:
                done = bool((s.get("_tpl") or {}).get("done")) or cv.get("status") in ("ready", "reported", "rejected")
                lines.append(lb["audit_done"] if done else lb["audit_on"])
                if cv.get("reported_ts"):
                    lines.append(f"{lb['lead']}: {st}")
                if s.get("demo_time"):
                    lines.append(lb["demo"].format(t=_esc(str(s["demo_time"])[:40])))
        return "\n".join(lines) if len(lines) > 1 else lb["title"] + "\n" + lb["none"]

    async def _try_qa(self, update: Update, context, ct: Dict[str, Any], cv: Dict[str, Any], text: str, forced: bool = False,
                      resume: bool = True) -> bool:
        """Shaxsiy chat: mijoz BITO haqida SAVOL bersa — bilim bazasidan tasdiqlangan javob, keyin audit to'xtamasdan davom etadi.
        Audit javoblari ("Excelda yuritaman", "qurilish mollari", "Rustam") savol emas — o'tkazib yuboriladi; savol esa audit javobi sifatida YOZILMAYDI.
        forced=True — /ask buyrug'i. True — xabar shu yerda hal qilindi."""
        if len(text) > QA_MAX_TEXT:
            return False
        tpl = (cv.get("slots") or {}).get("_tpl") or {}
        done = bool(tpl.get("done")) or cv.get("status") in ("ready", "reported", "rejected")
        strong = forced or qa_mod.strong_question(text)
        if not (strong or done):
            return False
        if self.store.user_messages_today(ct["id"]) >= self.s.llm_daily_per_user * 2:
            return False                                            # kunlik limit — Brain halol javob beradi
        lang0 = ct.get("lang") if ct.get("lang") in LANGS else "tj"
        lang = self._qa_lang(text, lang0) if len(text) > 6 else lang0
        ans = self.qa.ask(text, lang)
        if not strong and (ans.kind != "answer" or ans.score < qa_mod.ANSWER_MIN * 1.6):
            return False                                            # audit tugagan, lekin savol emas: faqat juda aniq mavzu bo'lsa javob
        if ans.kind == "none" and not forced and (len(qa_mod.tokens(text)) < 3 or self.mode == "llm" or not self.qa.relevant(text, ans)):
            return False                                            # qisqa/aloqasiz — audit oqimi; Claude rejimida noma'lum savolni Claude hal qiladi
        if ans.kind == "clarify" and self.mode == "llm" and not forced:
            return False
        chat_id = update.effective_chat.id
        async with self.locks[chat_id]:
            self.store.add_message(cv["id"], "user", text)
            if lang != lang0:
                self.store.update_contact(ct["id"], lang=lang)       # mijoz boshqa tilda yozdi — audit ham shu tilda davom etadi
            if ans.kind != "none":
                body = ans.text
            elif self.qa.relevant(text, ans):
                body = qa_mod.NO_ANSWER[lang] + qa_mod.NO_ANSWER_PRIVATE[lang]
            else:
                body = qa_mod.OFF_TOPIC[lang]                            # /ask bilan mavzudan tashqari savol
            await self._send(context.bot, chat_id, body, safe_html=True, reply_markup=self._qa_markup(ans, lang))
            now = time.time()
            self.store.add_message(cv["id"], "assistant", qa_mod.plain(body))
            self.store.update_conv(cv["id"], last_user_ts=now, last_bot_ts=now)
        self.store.log("bot", f"qa_{ans.kind}", str(cv["id"]), {"entry": ans.entry_id})
        if ans.kind == "none" and self.qa.relevant(text, ans):
            self._log_gap(text, lang, "private")
        ask_back = ans.kind == "answer" and ans.entry_id in qa_mod.ASK_WHICH
        if ask_back:                                                # bot «qaysi dastur bilan?» deb so'radi — audit savoli bilan aralashtirmaymiz, javobni kutamiz
            self._await_compare(cv["id"])
        cv2 = self.store.conv(cv["id"]) or cv
        if resume and not ask_back and not done and not cv2.get("human_mode") and not self.pending_handoff(cv2):
            await self._continue_after_qa(update, context, cv["id"])
        return True

    def _await_compare(self, conv_id: int) -> None:
        """Keyingi qisqa xabar (masalan, «1C», «iiko») — «qaysi dastur bilan solishtiryapsiz?» savoliga javob (1 soat)."""
        cvx = self.store.conv(conv_id) or {}
        self.store.update_conv(conv_id, slots={**(cvx.get("slots") or {}), "_await_compare": time.time()})

    async def _continue_after_qa(self, update: Update, context, conv_id: int) -> None:
        """Yon savolga javobdan keyin audit qotib qolmasin: joriy (yoki keyingi) savol tugmalari bilan qayta beriladi."""
        async with self.locks[update.effective_chat.id]:
            rep = await self.brain.handle(conv_id, [{"type": "text", "text": RESUME_PLACEHOLDER}], "", is_button=True,
                                          extra={"resume": True, "resume_note": RESUME_NOTE_ASIDE}, store_user=False)
            if rep.silent or not (rep.text or "").strip():
                return
            await self._deliver(update, context, rep, conv_id)

    async def _qa_callback(self, update: Update, context) -> None:
        """'qa:<til>:<id>' tugmasi: o'sha mavzu javobi (shaxsiy chatda ham, guruhda ham — hamma uchun ochiq ma'lumot)."""
        q = update.callback_query
        await self._fire(q.answer())
        parts = (q.data or "")[:64].split(":")
        if len(parts) != 3 or parts[1] not in LANGS or not re.fullmatch(r"[A-Za-z0-9_]{1,40}", parts[2]):
            self.store.log("security", "bad_callback", f"user:{q.from_user.id}")
            return
        lang, eid = parts[1], parts[2]
        u, chat, msg = q.from_user, update.effective_chat, q.message
        if getattr(u, "is_bot", False) or not self.limiter.allow(f"qa:{u.id}"):
            return
        ans = self.qa.render(eid, lang)
        if ans is None:
            return
        kw: Dict[str, Any] = {}
        if chat.type != "private" and msg is not None:
            th = getattr(msg, "message_thread_id", None)
            if th and getattr(msg, "is_topic_message", False):
                kw["message_thread_id"] = th
            kw["reply_parameters"] = ReplyParameters(message_id=msg.message_id, allow_sending_without_reply=True)
        await self._send(context.bot, chat.id, ans.text, safe_html=True, reply_markup=self._qa_markup(ans, lang), **kw)
        if chat.type == "private":
            try:
                _, cv = self._ctx(update)
                self.store.add_message(cv["id"], "assistant", qa_mod.plain(ans.text))
                if eid in qa_mod.ASK_WHICH:                      # «qaysi dastur bilan?» — keyingi xabar dastur nomi bo'lishi mumkin
                    self._await_compare(cv["id"])
            except _Ignore:
                pass

    async def _group_status(self, update: Update, context) -> None:
        start = dt.datetime.combine(dt.date.today(), dt.time.min).timestamp()
        today = self.store.digest(start)
        tiers = {t: sum(1 for r in today if r.get("tier") == t) for t in ("A", "B", "C")}
        vis = await self._group_visibility(update.effective_chat.id)
        await self._reply_here(update, context, groupchat.status_text(self.s.report_lang, self.mode == "llm", len(today), tiers,
                                                                        len(self.store.pending_leads(limit=1000)), vis))

    async def _point_to_card(self, conv_id: int, chat_id: int) -> None:
        """Shu chatdagi lid kartasiga 'reply' qilib ko'rsatadi; kartasi yo'q bo'lsa — yaratadi."""
        sup_here = bool(self.s.support_chat_id) and chat_id == self.s.support_chat_id
        here = self.store.support_card(conv_id, chat_id) if sup_here else (self.store.conv(conv_id) or {}).get("report_msg_id")
        if here:
            await self._send_threaded(chat_id, f"👆 conv#{conv_id}", here, _hub=False)
        elif sup_here:
            await self._mirror_to_support(conv_id)               # guruhda hali kartasi yo'q — yaratamiz
        else:
            await self.publish_card(conv_id)

    async def _group_assistant(self, update: Update, context) -> None:
        """Xodimlar guruhida botga @mention / reply bilan (yoki «pending», «statistika», «holat», «yordam», «salom» kabi qisqa so'z bilan) murojaat."""
        m, u = update.message, update.effective_user
        if not m or not u or getattr(u, "is_bot", False) or not (m.text or "").strip():
            return
        addressed = self._addressed(m)
        text = clean_text(m.text, 300)
        intent = groupchat.detect(text, addressed)
        kb_first = intent is None or intent.kind == groupchat.UNKNOWN or (
            intent.kind == groupchat.ANALYTICS and not groupchat.explicit_stats(text) and qa_mod.strong_question(text))   # "oylik narxi qancha?"
        if kb_first:                                                 # BITO savoli bo'lsa — bilim bazasidan javob
            if self._group_manager_chat(update) and not await self._manager_ok(u.id):
                return
            if await self._group_kb(update, context, addressed=addressed, staff=True):
                return
            if intent is None:
                return
        if self._group_manager_chat(update) and not await self._manager_ok(u.id):
            return
        chat_id, lang = update.effective_chat.id, self.s.report_lang
        if intent.kind == groupchat.GREET and not addressed and not self._grp_gate(chat_id, "greet", 300):
            return                                           # odamlar bir-biriga salom bersa, bot har safar javob yozmasin
        if not self.limiter.allow(f"g:{u.id}"):
            return
        if intent.kind in (groupchat.PENDING, groupchat.ANALYTICS):
            text, markup = self._analytics_view("pending" if intent.kind == groupchat.PENDING else intent.period)
            return await self._reply_here(update, context, text, reply_markup=markup)
        if intent.kind == groupchat.STATUS:
            return await self._group_status(update, context)
        if intent.kind == groupchat.HELP:
            return await self._group_help(update, context)
        if intent.kind == groupchat.LEAD:
            cv = self.store.conv(intent.conv_id)
            if not cv or not cv.get("reported_ts") or cv.get("route") == "other":
                return await self._reply_here(update, context, groupchat.pick(groupchat.LEAD_NOT_FOUND, lang).replace("{n}", str(intent.conv_id)))
            return await self._point_to_card(intent.conv_id, update.effective_chat.id)
        name = clean_field(getattr(u, "first_name", "") or getattr(u, "full_name", "") or "", 30).split(" ")[0]
        head = groupchat.pick(groupchat.GREET_TEXT if intent.kind == groupchat.GREET else groupchat.UNKNOWN_TEXT, lang)
        await self._reply_here(update, context, head.replace("{name}", f", {_esc(name)}" if name else ""), reply_markup=self._quick_buttons())

    def _register_support(self, chat_id: int, by_user: int, title: str = "") -> None:
        self.store.kv_set("support_chat_id", str(chat_id))
        self.s = dataclasses.replace(self.s, support_chat_id=chat_id)
        self.store.log(f"manager:{by_user}", "support_group_registered", f"chat:{chat_id}", {"title": clean_field(title, 80)})

    def _support_thread(self, kind: str) -> Optional[int]:
        """Guruh mavzusi (topic): /topic bilan tanlanmagan bo'lsa None = 'General'."""
        v = self.store.kv_get(f"support_thread:{kind}", "")
        return int(v) if v and v.isdigit() else None

    async def _support_send(self, text: str, kind: str = "leads", reply_to: Optional[int] = None, silent: bool = False, **kw):
        """Support guruhiga (General yoki /topic bilan tanlangan mavzuga) HTML-xavfsiz xabar."""
        thread = self._support_thread(kind)
        if thread:
            kw["message_thread_id"] = thread
        if silent:
            kw["disable_notification"] = True
        return await self._send_threaded(self.s.support_chat_id, text, reply_to, **kw)

    async def _notify_manager(self, text: str) -> None:
        if not self.s.manager_chat_id:
            return
        try:
            await self._send(self.bot, self.s.manager_chat_id, text, safe_html=True)
        except TelegramError as e:
            log.warning("menejerga xabar yuborilmadi: %s", type(e).__name__)

    async def _support_welcome(self, chat_id: int) -> str:
        text = SUPPORT_WELCOME
        if await self._group_visibility(chat_id) is False:         # maxfiylik rejimi yoqilgan: hamma xabarni ko'rish uchun admin kerakligini aytamiz
            text += "\n\n" + groupchat.pick(groupchat.VIS_LIMITED, self.s.report_lang)
        return text

    async def _connect_support(self, context, chat_id: int, by_user: int, title: str) -> None:
        self._register_support(chat_id, by_user, title)
        try:
            await self._send(context.bot, chat_id, await self._support_welcome(chat_id), safe_html=True)
        except TelegramError as e:
            log.warning("support guruhiga salomlashuv yuborilmadi: %s", type(e).__name__)
        await setup_support_menu(context.bot, chat_id)              # guruhda "/" bosilganda buyruqlar ro'yxati ko'rinadi
        await self._notify_manager(f"✅ Support guruhi ulandi: <b>{_esc(clean_field(title, 80) or str(chat_id))}</b>\nOperator so'rovlari, lid kartalari va mijoz xabarlari endi shu guruhga ham tushadi.")

    async def on_my_chat_member(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Bot guruhga qo'shilsa: MENEJER qo'shgan bo'lsa — Support guruhi sifatida ulanadi. Boshqa odam qo'shsa — 15 daqiqa kutiladi
        (menejer guruhda /start yozsa ulanadi), bo'lmasa chiqib ketadi. Kanal/boshqa tur — darhol chiqadi. Ulanmagan guruhda bot hech narsa bermaydi."""
        cm = update.my_chat_member
        if not cm or cm.chat.type == "private":
            return
        if not self.s.manager_chat_id:     # sozlash rejimi: MANAGER_CHAT_ID hali yo'q — guruh ID sini topish uchun qoladi
            log.warning("MANAGER_CHAT_ID yo'q: guruh qo'shildi (id=%s) — .env ga yozing", cm.chat.id)
            return
        cid, status = cm.chat.id, cm.new_chat_member.status
        if status in ("left", "kicked"):
            self.store.chat_gone(cid)
        elif cm.chat.type in ("group", "supergroup"):
            self.store.chat_seen(cid, cm.chat.type, clean_field(getattr(cm.chat, "title", "") or "", 80))
        if cid in (self.s.manager_chat_id, self.s.support_chat_id):
            if status in ("left", "kicked") and cid == self.s.support_chat_id:
                self.store.log("bot", "support_group_lost", f"chat:{cid}", status)
            self._vis_cache.pop(cid, None)                            # maqomi o'zgardi: keyingi so'rovda qayta tekshiriladi
            if status == "administrator" and cid == self.s.support_chat_id and \
                    getattr(getattr(cm, "old_chat_member", None), "status", None) not in ("administrator", "creator"):
                try:                                                  # admin qilindi: endi guruhdagi hamma xabarni ko'radi
                    await self._send(context.bot, cid, groupchat.pick(groupchat.ADMIN_THANKS, self.s.report_lang), safe_html=True)
                except TelegramError:
                    pass
            return
        if status not in ("member", "administrator"):
            return
        title = getattr(cm.chat, "title", "") or ""
        adder = getattr(cm, "from_user", None)
        if cm.chat.type in ("group", "supergroup"):
            manager_added = bool(adder and not getattr(adder, "is_bot", False) and self._is_manager_id(adder.id))
            if manager_added and (not self.s.support_chat_id or not self.s.groups_open):
                return await self._connect_support(context, cid, adder.id, title)     # birinchi guruh (yoki qat'iy rejim) — Support guruhi
            if self.s.groups_open:
                # Ochiq rejim: savol-javob guruhi. Support guruhi O'ZGARMAYDI — mijozlar guruhiga lid kartalari (telefon raqamlari) tushib qolmasin.
                self.store.log("bot", "qa_group_joined", f"chat:{cid}", {"title": clean_field(title, 80), "by_manager": manager_added})
                intro = self._intro_text(adder)
                try:
                    await self._send(context.bot, cid, intro, safe_html=True)
                except TelegramError:
                    pass
                if manager_added:
                    await self._notify_manager(groupchat.pick(groupchat.QA_GROUP_JOINED, self.s.report_lang)
                                               .replace("{title}", _esc(clean_field(title, 80) or str(cid))))
                return
            try:
                await self._send(context.bot, cid, "👋 Men CORA. Bu guruhni <b>Support guruhi</b> qilish uchun menejer shu yerda <b>/start</b> yozsin. "
                                                    "15 daqiqa ichida ulanmasa guruhdan chiqaman.", safe_html=True)
            except TelegramError:
                pass
            jq = getattr(context, "job_queue", None)
            if jq:
                jq.run_once(self.job_leave_group, when=15 * 60, data=cid, name=f"leave:{cid}")
            return
        if cm.chat.type == "channel" and adder and not getattr(adder, "is_bot", False) and self._is_manager_id(adder.id):
            self.store.chat_seen(cid, "channel", clean_field(title, 80))          # admin qo'shgan kanal: /xabar e'lonlari unga ham boradi
            self.store.log(f"manager:{adder.id}", "channel_added", f"chat:{cid}")
            await self._notify_manager(f"📣 Kanal ulandi: <b>{_esc(clean_field(title, 80) or str(cid))}</b> — /xabar e'lonlari unga ham boradi.")
            return
        try:
            await context.bot.leave_chat(cid)
        except TelegramError:
            pass
        self.store.log("bot", "left_unknown_chat", f"chat:{cid}")

    async def job_leave_group(self, context: ContextTypes.DEFAULT_TYPE) -> None:
        cid = context.job.data
        if cid in (self.s.manager_chat_id, self.s.support_chat_id) or self.s.groups_open:
            return
        try:
            await context.bot.leave_chat(cid)
        except TelegramError:
            pass
        self.store.log("bot", "left_unknown_chat", f"chat:{cid}")

    async def _group_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Guruhda /start: menejer yozsa — shu guruh Support guruhi bo'ladi; ulangan guruhda — yordam matni; ulanmagan guruhda — nima qilish kerakligi."""
        chat, u = update.effective_chat, update.effective_user
        if not u or getattr(u, "is_bot", False):
            return
        if self._is_manager_chat(update):                            # menejer GURUHI: faqat menejerlarga yordam matni
            if await self._manager_ok(u.id):
                await self._group_help(update, context)
            return
        if self._is_support_chat(update):
            if self.limiter.allow(f"g:{u.id}"):
                await self._reply_here(update, context, await self._support_welcome(chat.id))
            return
        if chat.type in ("group", "supergroup") and self.s.manager_chat_id and self._is_manager_id(u.id):
            if not self.s.support_chat_id or not self.s.groups_open:
                await self._connect_support(context, chat.id, u.id, getattr(chat, "title", "") or "")
                return
            # Support guruhi allaqachon bor: /start uni JIMGINA almashtirmaydi (mijozlar guruhiga lid kartalari tushmasin). Almashtirish — /support.
            return await self._not_connected_hint(update, context, manager_hint=True)
        await self._not_connected_hint(update, context)

    @guarded
    async def cmd_support(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """/support — guruhda (faqat menejer): shu guruhni Support guruhi qiladi. Menejer shaxsiy chatida: holatni ko'rsatadi."""
        chat, u = update.effective_chat, update.effective_user
        if u and not getattr(u, "is_bot", False) and chat.type != "private" and self._is_support_chat(update) and not self._is_manager_id(u.id):
            if self.limiter.allow(f"g:{u.id}"):                       # Support guruhida oddiy a'zo: ulanganini aytamiz (jim turmaymiz)
                await self._reply_here(update, context, "✅ " + groupchat.pick(groupchat.CONNECTED, self.s.report_lang))
            return
        if not u or getattr(u, "is_bot", False) or not self.s.manager_chat_id or not self._is_manager_id(u.id):
            return
        if chat.type == "private":
            if self._is_manager_chat(update):
                state = ("✅ ulangan" if self.s.support_chat_id else "❌ ulanmagan")
                await self._send(context.bot, chat.id, f"👥 Support guruhi: <b>{state}</b>\nUlash: guruh yarating → botni qo'shing → guruhda <b>/start</b> yozing "
                                                       f"(yoki /support). Bot menejer qo'shsa avtomatik ulanadi.", safe_html=True)
            return
        if self._is_manager_chat(update):
            return
        await self._connect_support(context, chat.id, u.id, getattr(chat, "title", "") or "")

    @guarded
    async def cmd_topic(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """/topic leads|operator|ratings|off — Support guruhida (faqat menejer): shu mavzuga (topic) tegishli turdagi xabarlar tushadi. 'General'da yozilsa — General."""
        u = update.effective_user
        if not self._is_support_chat(update) or not u or getattr(u, "is_bot", False):
            return
        if not self._is_manager_id(u.id):
            if self.limiter.allow(f"g:{u.id}"):
                await self._reply_here(update, context, groupchat.pick(groupchat.MANAGER_ONLY, self.s.report_lang))
            return
        arg = ((getattr(context, "args", None) or [""])[0] or "").lower()
        msg = update.message
        thread = getattr(msg, "message_thread_id", None) if getattr(msg, "is_topic_message", False) else None
        if arg == "off":
            for k in SUPPORT_KINDS:
                self.store.kv_set(f"support_thread:{k}", "")
        elif arg in SUPPORT_KINDS:
            self.store.kv_set(f"support_thread:{arg}", str(thread) if thread else "")
        names = {"leads": "yangi lid kartalari", "operator": "operator so'rovlari va mijoz xabarlari", "ratings": "baholar"}
        lines = [f"• <code>{k}</code> ({names[k]}): " + (f"mavzu #{self._support_thread(k)}" if self._support_thread(k) else "General") for k in SUPPORT_KINDS]
        kw = {"message_thread_id": thread} if thread else {}
        await self._send(context.bot, update.effective_chat.id, "⚙️ <b>Mavzular</b>\n" + "\n".join(lines) +
                         "\n\nO'zgartirish: kerakli mavzuda <code>/topic leads</code>, <code>/topic operator</code> yoki <code>/topic ratings</code>; hammasini Generalga qaytarish: <code>/topic off</code>.",
                         safe_html=True, **kw)

    async def on_migrate(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Guruh supergroup'ga aylansa Telegram chat ID'ni o'zgartiradi — Support guruhi ulanishi yo'qolmasin."""
        m = update.message
        new = getattr(m, "migrate_to_chat_id", None) if m else None
        if new and m.chat_id == self.s.support_chat_id:
            self.store.kv_set("support_chat_id", str(new))
            self.store.move_support_cards(m.chat_id, new)
            self.s = dataclasses.replace(self.s, support_chat_id=new)
            self.store.log("bot", "support_group_migrated", f"chat:{new}")

    STAFF_LINK_TEXTS = {
        "expired": {"uz": "⌛ Havola eskirgan yoki ishlatilgan. Cora'da «Telegramni ulash»ni qayta bosing.",
                    "tg": "⌛ Пайванд кӯҳна шуд ё истифода шудааст. Дар Cora «Пайваст кардани Telegram»-ро дубора пахш кунед.",
                    "ru": "⌛ Ссылка устарела или уже использована. Нажмите «Привязать Telegram» в Cora ещё раз.",
                    "en": "⌛ The link has expired or was already used. Press “Link Telegram” in Cora again."},
        "taken": {"uz": "⚠️ Bu Telegram boshqa xodimning hisobiga ulangan. Admin bilan bog'laning.",
                  "tg": "⚠️ Ин Telegram ба ҳисоби корманди дигар пайваст аст. Ба админ муроҷиат кунед.",
                  "ru": "⚠️ Этот Telegram уже привязан к другому сотруднику. Обратитесь к админу.",
                  "en": "⚠️ This Telegram is linked to another employee. Contact an admin."},
        "already": {"uz": "⚠️ Hisobingizga boshqa Telegram ulangan. Uni faqat admin o'zgartira oladi.",
                    "tg": "⚠️ Ба ҳисоби шумо Telegram-и дигар пайваст аст. Онро танҳо админ иваз карда метавонад.",
                    "ru": "⚠️ К вашему аккаунту привязан другой Telegram. Изменить его может только админ.",
                    "en": "⚠️ Another Telegram is linked to your account. Only an admin can change it."},
        "offline": {"uz": "⚠️ Cora bilan aloqa yo'q. Birozdan keyin havolani qayta oching.",
                    "tg": "⚠️ Пайвастшавӣ бо Cora нест. Баъдтар пайвандро дубора кушоед.",
                    "ru": "⚠️ Нет связи с Cora. Откройте ссылку ещё раз чуть позже.",
                    "en": "⚠️ Cora can't be reached. Open the link again a bit later."},
    }

    async def _staff_link(self, update: Update, context: ContextTypes.DEFAULT_TYPE, token: str) -> None:
        """t.me/<bot>?start=link_<token>: Cora Hub'dagi xodim hisobiga shu Telegram ulanadi (kirish kodi shu yerga keladi).
        Token bir martalik va qisqa muddatli; tekshiruvni Hub qiladi (imzolangan so'rov). Mijoz suhbati OCHILMAYDI."""
        u, chat = update.effective_user, update.effective_chat
        lang = (getattr(u, "language_code", None) or "ru")[:2]
        token = "".join(ch for ch in token if ch.isalnum() or ch in "-_")[:64]
        r = await self.crm._hub_post("/staff-link", {"token": token, "tg_id": u.id,
                                                     "username": getattr(u, "username", None) or ""}) \
            if self.crm.hub_base and token else None
        self.store.log("security", "staff_link", f"user:{u.id}", {"ok": bool(r and r.get("ok"))})
        self._staff_known.pop(u.id, None)                                  # endi xodim — to'lovlarni botga yoza oladi
        if r and r.get("ok"):
            text = r.get("text") or "✅"
        else:
            key = (r or {}).get("error") if r else "offline"
            texts = self.STAFF_LINK_TEXTS.get(key) or self.STAFF_LINK_TEXTS["expired"]
            lang = (r or {}).get("lang") or lang
            text = texts.get(lang) or texts["ru"]
        await self._send(context.bot, chat.id, text, plain=True)

    # ------------------------------------------------------------- commands
    @guarded
    async def cmd_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if update.effective_chat.type != "private":
            return await self._group_start(update, context)
        args = list(getattr(context, "args", None) or [])
        if args and str(args[0]).startswith("link_"):        # Cora Hub xodimi Telegramini ulayapti (kirish kodi uchun)
            return await self._staff_link(update, context, str(args[0])[5:])
        if self._group_manager_chat(update):
            return
        if self._try_pair(update):
            await self._send(context.bot, update.effective_chat.id,
                             "✅ <b>Ulandi!</b> Siz menejer sifatida ulandingiz.\n"
                             "📥 Har bir mijoz = <b>bitta karta</b> (holati: ⏳ Kutilmoqda → ✅ Bajarildi). Mijozga yozish: kartaga <b>reply</b> qiling.\n"
                             "📊 /analytics — statistika · ⏳ /pending — kutilayotganlar · 🔔 /settings — bildirishnomalar · 🤖 /status\n"
                             "🧪 Botni mijoz sifatida sinash uchun menga oddiy xabar yozing (yoki /start).", safe_html=True)
            await setup_manager_menu(self.bot, update.effective_chat.id)
            n = await self.flush_backlog()
            if n:
                await self._send(context.bot, update.effective_chat.id, f"📥 Ulanishdan oldin yig'ilgan {n} ta lid hisoboti yuqorida/pastda yuborildi.", plain=True)
            return
        uname = (getattr(update.effective_user, "username", None) or "").lower()
        if uname in self.s.manager_usernames and self.s.manager_chat_id and update.effective_user.id != self.s.manager_chat_id:
            self.store.log("security", "manager_username_reuse", f"user:{update.effective_user.id}")   # username boshqa odamda — huquq berilmaydi
        ct, cv = self._ctx(update)
        if cv.get("human_mode") or cv.get("status") == "handed_off":  # /start — operator suhbatidan CHIQISH: bot yana o'zi javob beradi, xodimlarga aytiladi
            if cv.get("human_mode"):
                await self._staff_notice(cv)
            self._release_human(cv["id"])
            cv = self.store.conv(cv["id"])
        # BITTA MIJOZ = BITTA SUHBAT = BITTA KARTA: /start yangi suhbat (va guruhda yangi "lid") OCHMAYDI — mavjudi davom etadi
        if self._returning(ct, cv):                    # QAYTGAN mijoz: shaxsiy menyu (yangi so'rov avtomatik OCHILMAYDI)
            text, mk = self._home_menu(ct, cv)
            self.store.update_conv(cv["id"], last_bot_ts=time.time())
            self.store.add_message(cv["id"], "assistant", text)
            return await self._send(context.bot, update.effective_chat.id, text, safe_html=True, reply_markup=mk)
        text = greet_start()                           # BOSHLANISH HAR DOIM tojik + rus (boshqa tilni mijoz tugma bilan tanlaydi)
        ab = (self.kb.data.get("ab_tests") or {}).get("greeting") or {}
        if ab.get("enabled") and ab.get("variants"):      # A/B: salomlashuv matni (TZ 17)
            names = sorted(ab["variants"])
            variant = cv.get("ab_variant") or names[cv["id"] % len(names)]
            self.store.update_conv(cv["id"], ab_variant=variant)
            text = "\n\n".join(ab["variants"][variant].get(code) or tr("greet", code) for code in ("tj", "ru"))
        self.store.update_conv(cv["id"], state="GREETED", last_bot_ts=time.time())
        self.store.add_message(cv["id"], "assistant", text)
        rows = [[InlineKeyboardButton(tr("btn_start", "tj"), callback_data="go:tj"),         # 🚀 Шурӯъ (тоҷикӣ) | 🚀 Начнём (русский)
                 InlineKeyboardButton(tr("btn_start", "ru"), callback_data="go:ru")],
                [InlineKeyboardButton(dict(LANG_BUTTONS)[code], callback_data=f"lang:{code}") for code in ("uz", "ru")],   # O'zbekcha | Русский (English: /en yoki inglizcha yozsa)
                [InlineKeyboardButton(tr("btn_operator", "ru"), callback_data="op"),
                 InlineKeyboardButton("🆘 Мушкилот · Проблема", callback_data="pr")]]
        await self._send(context.bot, update.effective_chat.id, text, reply_markup=InlineKeyboardMarkup(rows))

    @guarded
    async def cmd_lang(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if self._group_manager_chat(update) or update.effective_chat.type != "private":
            return
        code = update.message.text.lstrip("/").split("@")[0].lower()
        if code not in LANGS:
            return
        ct, cv = self._ctx(update)
        self.store.update_contact(ct["id"], lang=code)
        await self._send(context.bot, update.effective_chat.id, tr("greet", code))

    @guarded
    async def cmd_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if update.effective_chat.type != "private":
            return await self._group_help(update, context)
        ct, _ = self._ctx(update)
        await self._send(context.bot, update.effective_chat.id, tr("help", ct.get("lang")))

    @guarded
    async def cmd_operator(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if self._group_manager_chat(update) or update.effective_chat.type != "private":
            return
        ct, cv = self._ctx(update)
        await self._operator_request(update, context, ct, cv)

    @guarded
    async def cmd_delete(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Mijoz ma'lumotlarini o'chirish (TZ 8). BITO'dagi yozuvlarni bot o'chira OLMAYDI (huquqi yo'q) — menejerga xabar beriladi."""
        if self._group_manager_chat(update) or update.effective_chat.type != "private":
            return
        ct, cv = self._ctx(update)
        lang = ct.get("lang")
        sync = self.store.bito_get(cv["id"])
        self.store.erase_contact(CHANNEL, str(update.effective_user.id))
        await self._send(context.bot, update.effective_chat.id, tr("deleted", lang), reply_markup=ReplyKeyboardRemove())
        if sync.get("customer_id") or sync.get("order_id"):
            await self._alert_once(f"erase:{sync.get('customer_id')}",
                                   "🗑 Mijoz ma'lumotlarini o'chirishni so'radi. Bot BITO'dan o'chira olmaydi — qo'lda o'chiring: "
                                   f"mijoz {sync.get('customer_id')}, buyurtma {sync.get('order_id')}", hours=0)

    # ------------------------------------------------------------- /ask va o'rganish (menejer o'rgatadi)
    @guarded
    async def cmd_ask(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """/ask <savol> — BITO bo'yicha savol: shaxsiy chatda ham, istalgan guruhda ham (guruh maxfiylik rejimida ham ishlaydi)."""
        m, u, chat = update.message, update.effective_user, update.effective_chat
        if not m or not u or getattr(u, "is_bot", False):
            return
        q = clean_text(" ".join(getattr(context, "args", None) or []), QA_MAX_TEXT)
        if chat.type == "private":
            ct, cv = self._ctx(update)
            lang = ct.get("lang") if ct.get("lang") in LANGS else "tj"
            if not q:
                return await self._send(context.bot, chat.id, qa_mod.ASK_USAGE[lang], safe_html=True)
            if self.limiter.allow(str(u.id)):
                await self._try_qa(update, context, ct, cv, q, forced=True)
            return
        if self._group_manager_chat(update) and not await self._manager_ok(u.id):
            return
        if chat.type not in ("group", "supergroup") or (not self.s.groups_open and not self._staff_group(update)):
            return
        if not q:
            if self.limiter.allow(f"qa:{u.id}"):
                await self._reply_here(update, context, self._two(qa_mod.ASK_USAGE, self._group_lang("", u, self._staff_group(update))))
            return
        await self._group_kb(update, context, addressed=True, staff=self._staff_group(update), text=q)

    # ------------------------------------------------------------- 📢 ommaviy xabar (faqat admin, tasdiq bilan)
    @guarded
    async def cmd_broadcast(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Admin: xabar yozing → unga REPLY qilib /xabar (rasm, video, fayl ham bo'ladi) yoki '/xabar matn'. Avval ko'rinish va
        "nechta mijozga" chiqadi; faqat «✅ Yuborish» bosilganda jo'natiladi."""
        if not await self._manager_gate(update):
            return
        m, uid = update.message, update.effective_user.id
        src = getattr(m, "reply_to_message", None)
        text = self._cmd_arg(update)
        if not src and not text:                                      # oddiy yo'l: /xabar → keyingi xabaringiz e'lon bo'ladi
            self._bcast_wait[uid] = time.time()
            return await self._reply_here(update, context, BCAST_HELP, safe_html=True)
        await self._bcast_preview(update, context, getattr(src, "message_id", None), text)

    # ------------------------------------------------------------- xodim: to'lovni botga yozadi
    STAFF_TTL = 600

    async def _is_staff(self, tg_id: int) -> bool:
        """Cora Hub'da shu Telegram ulangan xodimmi (10 daqiqa eslab qolinadi)."""
        hit = self._staff_known.get(tg_id)
        if hit and hit[1] > time.time():
            return hit[0]
        r = await self.crm.staff_payment({"tg_id": tg_id, "probe": True})
        if r is None:
            return False                                                    # Hub javob bermasa — oddiy oqim, eslab qolinmaydi
        known = bool(r.get("staff"))
        self._staff_known[tg_id] = (known, time.time() + self.STAFF_TTL)
        return known

    @staticmethod
    def _staff_kb(buttons) -> Optional[InlineKeyboardMarkup]:
        rows = [[InlineKeyboardButton(str(b.get("text") or "")[:60], callback_data=("sp:" + str(b.get("data") or ""))[:64])
                 for b in (row or []) if b.get("data")] for row in (buttons or [])]
        rows = [r for r in rows if r]
        return InlineKeyboardMarkup(rows) if rows else None

    async def on_staff_payment(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Xodim chek rasmini va «Tanga Market 3 oy» / «ustanovka 500» deb yozsa — Cora Hub to'lovni darhol qo'shadi.
        Mijozlar uchun hech narsa o'zgarmaydi (Hub «xodim emas» desa, oddiy oqim davom etadi)."""
        u, chat, m = update.effective_user, update.effective_chat, update.message
        if not m or not u or not self.crm.hub_base or u.id in self._bcast_wait:
            return
        if not await self._is_staff(u.id):
            return
        payload: Dict[str, Any] = {"tg_id": u.id, "text": (m.text or m.caption or "")[:1000]}
        photos, doc = getattr(m, "photo", None), getattr(m, "document", None)
        media = photos[-1] if photos else doc
        if media is not None:
            mime = "image/jpeg" if photos else (getattr(media, "mime_type", None) or "")
            if not (mime.startswith("image/") or mime == "application/pdf"):
                return                                                      # chek emas — oddiy oqim
            if (getattr(media, "file_size", 0) or 0) > 10 * 1024 * 1024:
                await self._send(context.bot, chat.id, "⚠️ Fayl 10 MB dan katta.", plain=True, _hub=False)
                raise ApplicationHandlerStop
            f = await media.get_file()
            data = bytes(await f.download_as_bytearray())
            payload["file"] = {"data": base64.b64encode(data).decode(), "mime": mime,
                               "name": getattr(media, "file_name", None) or "chek.jpg"}
        r = await self.crm.staff_payment(payload)
        if not r or not r.get("handled"):
            return
        self.store.log("hub", "staff_payment", str(u.id))
        await self._send(context.bot, chat.id, r.get("text") or "✅", safe_html=True, _hub=False,
                         reply_markup=self._staff_kb(r.get("buttons")), reply_to_message_id=m.message_id)
        raise ApplicationHandlerStop

    async def _staff_payment_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        q = update.callback_query
        await self._fire(q.answer())
        r = await self.crm.staff_payment({"tg_id": q.from_user.id, "button": (q.data or "")[3:64]})
        if not r or not r.get("handled"):
            return
        text, kb = r.get("text") or "✅", self._staff_kb(r.get("buttons"))
        try:
            await q.edit_message_text(text, parse_mode=ParseMode.HTML, reply_markup=kb)
        except BadRequest:
            await self._send(context.bot, q.message.chat_id, text, safe_html=True, _hub=False, reply_markup=kb)

    async def on_bcast_capture(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if await self._bcast_capture(update, context):
            raise ApplicationHandlerStop                               # bu xabar e'lon — mijoz oqimiga o'tmaydi

    async def _bcast_capture(self, update: Update, context) -> bool:
        """/xabar dan keyin adminning shu chatdagi keyingi xabari (matn, rasm, video, fayl) — e'lon. «bekor» — bekor qilish."""
        u, chat, m = update.effective_user, update.effective_chat, update.message
        if not m or not u or getattr(chat, "type", "") != "private":
            return False
        ts = self._bcast_wait.get(u.id)
        if not ts:
            return False
        self._bcast_wait.pop(u.id, None)
        if time.time() - ts > 600:
            return False
        if (getattr(m, "text", None) or "").strip().lower() in ("bekor", "отмена", "cancel", "бекор"):
            await self._send(context.bot, chat.id, "❌ Bekor qilindi", plain=True)
            return True
        await self._bcast_preview(update, context, m.message_id, "")
        return True

    def _bcast_audience(self, uid: int) -> Tuple[List[int], List[Tuple[int, str]]]:
        """(mijozlar, [(guruh/kanal, tur)]): botga yozgan mijozlar + bot a'zo bo'lgan guruhlar (Support ham) + admin qo'shgan kanallar."""
        clients = [int(t) for t in self.store.broadcast_targets() if int(t) != uid and int(t) not in self.s.manager_user_ids]
        chats = [(c, t) for c, t in self.store.chat_targets() if c != self.s.manager_chat_id]
        if self.s.support_chat_id and self.s.support_chat_id not in {c for c, _ in chats}:
            chats.append((self.s.support_chat_id, "supergroup"))
        return clients, chats

    async def _bcast_preview(self, update: Update, context, mid: Optional[int], text: str) -> None:
        uid = update.effective_user.id
        clients, chats = self._bcast_audience(uid)
        n_ch = sum(1 for _, t in chats if t == "channel")
        targets = clients + [c for c, _ in chats]
        self._bcast[uid] = {"chat": update.effective_chat.id, "mid": mid, "text": clean_text(text, 3500), "ts": time.time()}
        src = mid
        mk = InlineKeyboardMarkup([[InlineKeyboardButton(f"✅ Hammasiga yuborish ({len(targets)})", callback_data="bc:go")],
                                   [InlineKeyboardButton(f"👤 Faqat mijozlarga ({len(clients)})", callback_data="bc:dm"),
                                    InlineKeyboardButton("❌ Bekor qilish", callback_data="bc:no")]])
        what = "👆 yuqoridagi xabaringiz" if src else f"«{_esc(text[:300])}»"
        await self._reply_here(update, context, f"📢 <b>Ommaviy e'lon</b>\n{what}\n\n👥 Qabul qiluvchilar: <b>{len(targets)}</b> — "
                                                  f"mijozlar {len(clients)} · guruhlar {len(chats) - n_ch} · kanallar {n_ch}\n"
                                                  "Tasdiqlaysizmi? (10 daqiqa ichida)", safe_html=True, reply_markup=mk)

    async def _broadcast_callback(self, update: Update, context) -> None:
        q = update.callback_query
        uid = q.from_user.id
        if not (self._is_manager_chat(update) and await self._manager_ok(uid)):
            self.store.log("security", "broadcast_denied", f"user:{uid}")
            return await q.answer("⛔", show_alert=True)
        job = self._bcast.pop(uid, None)
        await self._fire(q.edit_message_reply_markup(None))
        if q.data == "bc:no" or not job or time.time() - job["ts"] > 600:
            return await q.answer("❌ Bekor qilindi" if q.data == "bc:no" else "⏱ Muddati o'tdi — /xabar ni qayta yuboring", show_alert=q.data != "bc:no")
        await q.answer("📤 Yuborilmoqda…")
        clients, chats = self._bcast_audience(uid)
        if q.data == "bc:dm":
            chats = []
        ok = fail = gok = gfail = 0
        for t in [c for c in clients] + [c for c, _ in chats]:
            is_chat = t < 0
            try:
                if job["mid"]:
                    await self.bot.copy_message(chat_id=t, from_chat_id=job["chat"], message_id=job["mid"])
                else:
                    await self.bot.send_message(t, job["text"])
                gok, ok = (gok + 1, ok) if is_chat else (gok, ok + 1)
            except TelegramError as e:
                gfail, fail = (gfail + 1, fail) if is_chat else (gfail, fail + 1)       # bloklagan / guruhdan chiqarilgan / yozish huquqi yo'q
                if is_chat and (isinstance(e, Forbidden) or "not found" in str(e).lower()):
                    self.store.chat_gone(t)                                           # bot u yerda yo'q — keyingi safar ro'yxatda bo'lmaydi
            await asyncio.sleep(0.05)                              # Telegram cheklovi: sekundiga ~20 ta
        self.store.log(f"manager:{uid}", "broadcast", "", {"clients": ok, "chats": gok, "failed": fail + gfail})
        msg = f"📢 E'lon yakunlandi: ✅ {ok} ta mijozga" + (f" va {gok} ta guruh/kanalga" if chats else "") + " yetkazildi"
        if fail or gfail:
            msg += f" · ❌ {fail + gfail} ta yetmadi (botni bloklagan yoki guruhda yozish huquqi yo'q)"
        await self._send(context.bot, job["chat"], msg, plain=True)

    def _cmd_arg(self, update: Update) -> str:
        parts = (getattr(update.message, "text", None) or "").split(maxsplit=1)
        return parts[1].strip() if len(parts) > 1 else ""

    @guarded
    async def cmd_gaps(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Menejer: bot javob topa olmagan savollar (ko'p so'ralgani yuqorida). Javob o'rgatish — /teach."""
        if not await self._manager_gate(update):
            return
        lang, rows = self.s.report_lang, self.store.gaps_open(10)
        if not rows:
            return await self._reply_here(update, context, groupchat.pick(groupchat.GAPS_EMPTY, lang))
        src = groupchat.GAP_SRC.get(lang, groupchat.GAP_SRC["uz"])
        lines = [groupchat.pick(groupchat.GAPS_TITLE, lang).replace("{n}", str(self.store.gaps_open_count()))]
        for g in rows:
            lines.append(f"<b>#{g['id']}</b> ×{g['n']} · {_esc(g['lang'] or '?')} · {src.get(g['src'], _esc(g['src'] or ''))} — «{_esc(g['q'][:160])}»")
        lines.append("\n" + qa_mod.TEACH_HINT.get(lang, qa_mod.TEACH_HINT["uz"]).replace("{id}", str(rows[0]["id"])))
        await self._reply_here(update, context, "\n".join(lines))

    @guarded
    async def cmd_teach(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Menejer: '/teach 12 javob' (12 — /gaps raqami) yoki '/teach savol => javob'. O'rgatilgan javob darhol ishlaydi, hamma joyda."""
        if not await self._manager_gate(update):
            return
        lang, body = self.s.report_lang, self._cmd_arg(update)
        gid: Optional[int] = None
        q = a = ""
        glang = ""
        mm = re.match(r"#?(\d{1,9})\s+(.+)$", body, re.S)
        if mm:
            g = self.store.gap(int(mm.group(1)))
            if not g:
                return await self._reply_here(update, context, groupchat.pick(groupchat.NOT_FOUND, lang).replace("{id}", mm.group(1)))
            gid, q, a, glang = g["id"], g["q"], mm.group(2), g["lang"] or ""
        elif "=>" in body:
            q, a = (x.strip() for x in body.split("=>", 1))
        q, a = clean_text(q, 300), clean_text(a, 1500)
        if len(q) < 3 or len(a) < 3:
            return await self._reply_here(update, context, groupchat.pick(groupchat.TEACH_BAD, lang))
        lid = self.store.learned_add(q, a, glang or self._qa_lang(q, lang), f"manager:{update.effective_user.id}", gid)
        if gid:
            self.store.gap_set_status(gid, "answered")
        self.qa.set_learned(self.store.learned_all())
        self.store.log(f"manager:{update.effective_user.id}", "kb_teach", f"learned:{lid}", {"gap": gid})
        await self._reply_here(update, context, groupchat.pick(groupchat.TEACH_OK, lang).replace("{id}", str(lid)).replace("{q}", _esc(q[:120])))

    @guarded
    async def cmd_skip(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not await self._manager_gate(update):
            return
        lang, arg = self.s.report_lang, self._cmd_arg(update).lstrip("#")
        if not arg.isdigit() or not self.store.gap(int(arg)):
            return await self._reply_here(update, context, groupchat.pick(groupchat.NOT_FOUND, lang).replace("{id}", _esc(arg[:12])))
        self.store.gap_set_status(int(arg), "ignored")
        await self._reply_here(update, context, groupchat.pick(groupchat.SKIP_OK, lang).replace("{id}", arg))

    @guarded
    async def cmd_learned(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not await self._manager_gate(update):
            return
        lang, rows = self.s.report_lang, self.store.learned_all()
        if not rows:
            return await self._reply_here(update, context, groupchat.pick(groupchat.LEARNED_EMPTY, lang))
        lines = [groupchat.pick(groupchat.LEARNED_TITLE, lang).replace("{n}", str(len(rows)))]
        for r in rows[-15:]:
            lines.append(f"<b>L{r['id']}</b> «{_esc(r['q'][:80])}» → {_esc(r['a'][:120])}")
        await self._reply_here(update, context, "\n".join(lines))

    @guarded
    async def cmd_forget(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not await self._manager_gate(update):
            return
        lang, arg = self.s.report_lang, self._cmd_arg(update).lstrip("#Ll")
        if not arg.isdigit() or not self.store.learned_del(int(arg)):
            return await self._reply_here(update, context, groupchat.pick(groupchat.NOT_FOUND, lang).replace("{id}", _esc(arg[:12])))
        self.qa.set_learned(self.store.learned_all())
        self.store.log(f"manager:{update.effective_user.id}", "kb_forget", f"learned:{arg}")
        await self._reply_here(update, context, groupchat.pick(groupchat.FORGET_OK, lang).replace("{id}", arg))

    @guarded
    async def cmd_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Menejer uchun: bot qaysi rejimda, bugun nechta lid, navbatda nima bor. Support guruhida — a'zolarga qisqartirilgan holat."""
        u = update.effective_user
        if self._is_support_chat(update) and u and not getattr(u, "is_bot", False):
            if self.limiter.allow(f"g:{u.id}"):
                if self._is_manager_id(u.id):                           # admin guruhda ham to'liq holatni ko'radi
                    await self._admin_status(update, context)
                else:
                    await self._group_status(update, context)
            return
        if not self._is_manager_chat(update) or not await self._manager_ok(update.effective_user.id):
            return
        await self._admin_status(update, context)

    async def _admin_status(self, update: Update, context) -> None:
        """Admin uchun to'liq holat: bot, mijozlar, muammolar, xodimlar reytingi, javobsiz savollar, mijozlar bahosi (admin_report)."""
        text = admin_report.build(self.store, self.qa, self.s, llm=self.mode == "llm", bito=self.crm.bito_enabled)
        await self._reply_here(update, context, text, reply_markup=self._quick_buttons())

    # -- menejer paneli: analitika, kutilayotganlar, bildirishnoma sozlamasi (faqat menejerga)
    async def _manager_gate(self, update: Update, members_ok: bool = False) -> bool:
        """Menejer chati + ruxsat etilgan menejer. members_ok=True: Support guruhining har bir a'zosi ham (faqat o'qish: analitika, kutilayotganlar)."""
        u = update.effective_user
        if members_ok and self._is_support_chat(update):
            return bool(u) and not getattr(u, "is_bot", False) and self.limiter.allow(f"g:{u.id}")
        return self._is_manager_chat(update) and bool(u) and await self._manager_ok(u.id)

    def _analytics_view(self, period: str):
        """(matn, tugmalar): analitika (Bugun/7 kun/30 kun/Hammasi) yoki kutilayotgan lidlar ro'yxati. Hamma raqam bazadan — LLM emas."""
        lang = self.s.report_lang
        if period == "pending":
            text, rows = analytics.format_pending(self.store.pending_leads(), lang)
            rows = rows + [[{"t": "📊 " + analytics.T.get(lang, analytics.T["uz"])["today"], "d": "an:today"}]]
        else:
            data = analytics.compute(self.store, analytics.period_start(period, tz=self.tz))
            text, rows = analytics.format_text(data, period, lang), analytics.keyboard(period, lang)
        return text, InlineKeyboardMarkup([[InlineKeyboardButton(b["t"], callback_data=b["d"]) for b in row] for row in rows])

    @guarded
    async def cmd_analytics(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not await self._manager_gate(update, members_ok=True):
            return
        text, markup = self._analytics_view("today")
        await self._reply_here(update, context, text, reply_markup=markup)

    @guarded
    async def cmd_pending(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if not await self._manager_gate(update, members_ok=True):       # Support guruhida har bir a'zo; tugmalar kartaga o'tkazadi
            return
        text, markup = self._analytics_view("pending")
        await self._reply_here(update, context, text, reply_markup=markup)

    def _settings_view(self):
        lb = NOTIFY_LABELS.get(self.s.report_lang, NOTIFY_LABELS["uz"])
        mode = self.store.kv_get("notify_mode", "all")
        mode = mode if mode in NOTIFY_MODES else "all"
        text = f"<b>{lb['title']}</b>\n{lb['now']}: <b>{lb[mode]}</b>\n\n{lb['hint']}"
        rows = [[InlineKeyboardButton(("• " if m == mode else "") + lb[m], callback_data=f"ns:{m}")] for m in NOTIFY_MODES]
        return text, InlineKeyboardMarkup(rows)

    @guarded
    async def cmd_settings(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        u = update.effective_user
        if self._is_support_chat(update) and u and not getattr(u, "is_bot", False):     # Support guruhi: sozlamani faqat menejer o'zgartiradi
            if not self.limiter.allow(f"g:{u.id}"):
                return
            if not self._is_manager_id(u.id):
                return await self._reply_here(update, context, groupchat.pick(groupchat.MANAGER_ONLY, self.s.report_lang))
        elif not await self._manager_gate(update):
            return
        text, markup = self._settings_view()
        await self._reply_here(update, context, text, reply_markup=markup)

    async def _manager_panel_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """'an:<davr>' (analitika) va 'ns:<rejim>' (bildirishnoma) tugmalari; xabar joyida yangilanadi. Analitika — menejer va Support guruhi a'zolariga,
        bildirishnoma sozlamasi — faqat menejerga."""
        q = update.callback_query
        kind0 = (q.data or "")[:2]
        in_sup = self._is_support_chat(update)
        if in_sup:
            allowed = kind0 == "an" or (kind0 == "ns" and self._is_manager_id(q.from_user.id))
        else:
            allowed = self._is_manager_chat(update) and await self._manager_ok(q.from_user.id)
        if not allowed:
            self.store.log("security", "manager_denied", f"user:{q.from_user.id}")
            return await q.answer("⛔", show_alert=True)
        kind, _, val = (q.data or "")[:16].partition(":")
        if kind == "an" and val in AN_PERIODS:
            text, markup = self._analytics_view(val)
        elif kind == "ns" and val in NOTIFY_MODES:
            self.store.kv_set("notify_mode", val)
            self.store.log(f"manager:{q.from_user.id}", "notify_mode", val)
            text, markup = self._settings_view()
        else:
            self.store.log("security", "bad_callback", f"user:{q.from_user.id}")
            return await q.answer("⛔", show_alert=True)
        await q.answer("✅" if kind == "ns" else None)
        try:
            await q.edit_message_text(text, parse_mode=ParseMode.HTML, reply_markup=markup)
        except BadRequest as e:
            if "not modified" not in str(e).lower():
                raise

    # ------------------------------------------------------------- messages
    @guarded
    async def on_text(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if self._is_support_chat(update) or (self._is_manager_chat(update) and (self.s.manager_chat_id < 0 or update.message.reply_to_message)):
            if await self._staff_reply(update, context):                 # kartaga / mijoz xabariga reply = operator (menejer) amali
                return
            if update.effective_chat.type != "private":
                return await self._group_assistant(update, context)      # xodimlar guruhi: botga @mention / reply / qisqa so'z — javob beradi
        if update.effective_chat.type != "private":
            return await self._group_qa(update, context)                # boshqa guruhlar: BITO savollariga javob (lid/karta yo'q)
        await self._process_text(update, context, (update.message.text or "").strip())

    async def _process_text(self, update: Update, context, text: str, history_prefix: str = "") -> None:
        ct, cv = self._ctx(update)
        text = clean_text(text, 4096)           # ko'rinmas belgilar (operator/injection so'zlarini yashirish) olib tashlanadi
        if not text:
            return
        chat_id = update.effective_chat.id
        key = str(update.effective_user.id)
        if not self.limiter.allow(key):
            self._flood[key] += 1
            if self._flood[key] >= 5:           # davomli flood — strike
                self._flood[key] = 0
                self.store.add_strike(ct["id"], 1)
            await self._send(context.bot, chat_id, tr("flood", ct.get("lang")))
            return
        self._flood[key] = 0
        pend = self._pending_reason(ct)
        if pend and not (filters.wants_operator(text) and len(text.split()) <= 2):    # past baho bergan mijozning keyingi xabari = sabab ("Operator kech javob berdi" ham sabab; yalang'och "operator" — yangi so'rov)
            return await self._take_service_reason(context, update.effective_chat.id, ct, pend, text)
        if self._awaiting_problem(cv):                              # «🆘 Muammo» bosilgan: shu xabar — muammo matni
            return await self._take_problem(update, context, ct, cv, text)
        qts = (cv.get("slots") or {}).get("_await_question")
        if qts:                                                      # «❓ Savol berish» bosilgan: shu xabar — savol (audit javobi emas)
            slots = dict(cv["slots"])
            slots.pop("_await_question", None)
            self.store.update_conv(cv["id"], slots=slots)
            if time.time() - float(qts) < 3600 and await self._try_qa(update, context, ct, self.store.conv(cv["id"]), text, forced=True, resume=False):
                return
        cts = (cv.get("slots") or {}).get("_await_compare")
        if cts:                                                      # bot «qaysi dastur bilan solishtiryapsiz?» deb so'ragan: javob — dastur nomi («1C», «iiko»)
            slots = dict((self.store.conv(cv["id"]) or cv).get("slots") or {})
            slots.pop("_await_compare", None)
            self.store.update_conv(cv["id"], slots=slots)
            cv = self.store.conv(cv["id"]) or cv
            lang0 = ct.get("lang") if ct.get("lang") in LANGS else "tj"
            if time.time() - float(cts) < 3600 and len(text) <= 80 \
                    and self.qa.compare_reply(text, self._qa_lang(text, lang0) if len(text) > 6 else lang0) is not None \
                    and await self._try_qa(update, context, ct, cv, text, forced=True):
                return                                               # dastur nomi emas (masalan, audit javobi) — odatdagi oqim
        action = self.triage(cv, ct, text)
        if action == "silent":
            return
        if action == "relay":
            await self.relay_to_managers(cv, ct, history_prefix + text)        # xodim ko'radi
            if qa_mod.strong_question(text):                                   # aniq savolga bot ham bilim bazasidan javob beradi ("Pos nima?")
                await self._qa_side_answer(update, context, ct, cv, text)
            return
        if action == "polite":
            self.store.add_message(cv["id"], "user", text)
            return await self._send(context.bot, chat_id, tr("polite", ct.get("lang")))
        if action == "operator":
            self.store.add_message(cv["id"], "user", text)
            return await self._operator_request(update, context, ct, cv)
        if self.pending_handoff(cv):                                 # operator so'rovi telefon kutmoqda: matn raqam bo'lsa — saqlanadi, bo'lmasa qayta so'raladi
            return await self._phone_reply(update, context, ct, cv, text)
        if await self._try_qa(update, context, ct, cv, text):
            return                                                   # BITO haqida savol: bilim bazasidan javob, audit davom etadi
        await self._run_brain(update, context, cv["id"], [{"type": "text", "text": text}], history_prefix + text)

    @guarded
    async def on_contact(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if update.effective_chat.type != "private":
            return
        ct, cv = self._ctx(update)
        c = update.message.contact
        if c.user_id and c.user_id != update.effective_user.id:
            return  # begona kontakt qabul qilinmaydi
        phone = "+" + re.sub(r"\D", "", c.phone_number)
        if not (11 <= len(phone) <= 16):
            return
        self.store.update_contact(ct["id"], phone=phone)
        self.store.merge_slots(cv["id"], {"phone_given": True})
        self.store.log("client", "phone_shared", str(cv["id"]))
        await context.bot.send_message(update.effective_chat.id, "✅", reply_markup=ReplyKeyboardRemove())
        if self.pending_handoff(cv):                                 # operator so'rovi raqam kutayotgan edi — ENDI ulanadi
            reply = await self.finish_pending_handoff(cv["id"])
            if reply:
                await self._deliver(update, context, reply, cv["id"], _resumed=True)
            return
        await self._run_brain(update, context, cv["id"], [{"type": "text", "text": "[the client shared their phone number with the contact button]"}],
                              "[phone shared]", is_button=True)

    @guarded
    async def on_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if await self._staff_media(update, context):                 # menejerning shaxsiy chatida kartaga rasm bilan reply = mijozga
            return
        if update.effective_chat.type != "private":
            return
        ct, cv = self._ctx(update)
        caption = clean_text(update.message.caption or "", 500)
        if self._in_human_mode(cv):
            await self._relay_media(cv, update.message)              # xodim rasmning o'zini ham ko'radi (chek, narx ro'yxati...)
            return await self.relay_to_managers(cv, ct, "[photo]" + (f" {caption}" if caption else ""), self._hub_media(cv, update.message))
        ph = update.message.photo[-1]
        if (ph.file_size and ph.file_size > MAX_PHOTO) or not self._quota(ct, "img"):
            return await self._send(context.bot, update.effective_chat.id, tr("daily_limit" if ph.file_size and ph.file_size <= MAX_PHOTO else "file_err", ct.get("lang")))
        f = await ph.get_file()
        data = bytes(await f.download_as_bytearray())
        if len(data) > MAX_PHOTO:
            return await self._send(context.bot, update.effective_chat.id, tr("file_err", ct.get("lang")))
        blocks: List[Dict[str, Any]] = [
            {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                         "data": base64.standard_b64encode(data).decode()}},
            {"type": "text", "text": caption or "[the client sent a photo (receipt / price list / stock table?) — read it and use the facts you can actually see]"}]
        await self._run_brain(update, context, cv["id"], blocks, "[photo] " + caption)

    @guarded
    async def on_document(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        if await self._staff_media(update, context):
            return
        if update.effective_chat.type != "private":
            return
        ct, cv = self._ctx(update)
        d = update.message.document
        lang = ct.get("lang")
        name = d.file_name or ""
        if self._in_human_mode(cv):                                   # operator rejimi: fayl xodimga boradi (bot tahlil qilmaydi)
            await self._relay_media(cv, update.message)
            return await self.relay_to_managers(cv, ct, f"[file] {clean_field(name, 80)}", self._hub_media(cv, update.message))
        if (d.file_size and d.file_size > MAX_FILE) or not name.lower().endswith(DOC_EXT) or not self._quota(ct, "doc"):
            await self._send(context.bot, update.effective_chat.id, tr("file_err", lang))
            return
        await self._typing(context, update.effective_chat.id)
        f = await d.get_file()
        data = bytes(await f.download_as_bytearray())
        if len(data) > MAX_FILE:
            await self._send(context.bot, update.effective_chat.id, tr("file_err", lang))
            return
        try:
            res = docs.analyze_table(data, name)
        except Exception as e:  # noqa: BLE001
            log.info("file analysis failed: %s", type(e).__name__)
            await self._send(context.bot, update.effective_chat.id, tr("file_err", lang))
            return
        facts = docs.describe(res)
        self.store.log("client", "file_analyzed", str(cv["id"]), {"positions": res["positions"]})
        await self._run_brain(update, context, cv["id"], [{"type": "text", "text": facts}], f"[file] {facts}")

    @guarded
    async def on_voice(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Ovoz → STT (Whisper) → odatiy matn oqimi. STT o'chiq/xato bo'lsa — halol javob."""
        if await self._staff_media(update, context):
            return
        if update.effective_chat.type != "private":
            return
        ct, cv = self._ctx(update)
        m = update.message
        if self._in_human_mode(cv):                                   # operator rejimi: xodim ovozning o'zini eshitadi (bot "ovoz tushunilmadi" demaydi)
            await self._relay_media(cv, m)
            kind = "video_note" if m.video_note else "audio" if m.audio else "voice"
            return await self.relay_to_managers(cv, ct, f"[{kind}]", self._hub_media(cv, m))
        media = m.voice or m.audio or m.video_note
        if (not self.stt.enabled or not media or (getattr(media, "duration", 0) or 0) > 180
                or (getattr(media, "file_size", 0) or 0) > MAX_FILE or not self._quota(ct, "voice")):
            return await self._send(context.bot, update.effective_chat.id, tr("voice", ct.get("lang")))
        await self._typing(context, update.effective_chat.id)
        try:
            f = await media.get_file()
            text = await self.stt.transcribe(bytes(await f.download_as_bytearray()), ct.get("lang"))
        except (SttError, TelegramError) as e:
            log.warning("stt failed: %s", type(e).__name__)
            text = ""
        if not text:
            return await self._send(context.bot, update.effective_chat.id, tr("voice", ct.get("lang")))
        await self._process_text(update, context, text, history_prefix="[voice] ")

    @guarded
    async def on_video(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Video/GIF: operator rejimida xodimga (va Cora Hub'ga); aks holda bot buni ko'ra olmasligini halol aytadi."""
        ct, cv = self._ctx(update)
        m = update.message
        caption = clean_text(m.caption or "", 500)
        if self._in_human_mode(cv):
            await self._relay_media(cv, m)
            kind = "video" if m.video else "animation"
            return await self.relay_to_managers(cv, ct, f"[{kind}]" + (f" {caption}" if caption else ""), self._hub_media(cv, m))
        if caption:
            return await self._process_text(update, context, caption, history_prefix="[video] ")
        await self._send(context.bot, update.effective_chat.id, tr("file_err", ct.get("lang")))

    @guarded
    async def on_location(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Joylashuv: operator rejimida xodimga (xaritada ochiladi); aks holda bot manzil sifatida qabul qiladi."""
        ct, cv = self._ctx(update)
        loc = update.message.location
        coords = f"{loc.latitude:.6f},{loc.longitude:.6f}"
        if self._in_human_mode(cv):
            await self._relay_media(cv, update.message)
            return await self.relay_to_managers(cv, ct, f"[location] {coords}")
        await self._process_text(update, context, f"📍 https://maps.google.com/?q={coords}", history_prefix="[location] ")

    # ------------------------------------------------------------- callbacks
    @guarded
    async def on_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        q = update.callback_query
        data = (q.data or "")[:64]
        if data.startswith("sp:"):
            return await self._staff_payment_callback(update, context)
        if data.startswith("mg:"):
            return await self._manager_callback(update, context)
        if data.startswith(("an:", "ns:")):
            return await self._manager_panel_callback(update, context)
        if data.startswith("qa:"):
            return await self._qa_callback(update, context)
        if data in ("bc:go", "bc:dm", "bc:no"):
            return await self._broadcast_callback(update, context)               # bilim bazasi tugmalari: shaxsiy chatda ham, guruhda ham
        # tugma "soati"ni darhol o'chiramiz va xatosini yutamiz: eski/muddati o'tgan tugma ("query is too old") endi qayta ishlashni TO'XTATMAYDI
        await self._fire(q.answer())
        if update.effective_chat.type != "private":
            return
        ct, cv = self._ctx(update)
        lang = ct.get("lang")
        ud = context.user_data
        busy = bool(cv.get("human_mode"))               # suhbat menejerda: tugma bosishlari botga emas, menejerga boradi

        if data == "go" or data.startswith("go:"):
            if busy:
                if self.human_hold(cv):                               # xodim faol: tushuntiramiz (avval jimgina e'tiborsiz qoldirilardi)
                    return await self._send(context.bot, update.effective_chat.id, tr("human_hold", lang))
                self._release_human(cv["id"])                         # qotib qolgan operator rejimi: o'sha suhbat davom etadi (yangi "mijoz" emas)
                cv = self.store.conv(cv["id"])
            if ":" in data:                              # "go:tj" / "go:ru" — boshlash VA tilni belgilash
                code = data.split(":", 1)[1]
                if code not in LANGS:
                    return
                self.store.update_contact(ct["id"], lang=code)
                lang = code
            await self._fire(q.edit_message_reply_markup(None))
            return await self._run_brain(update, context, cv["id"], [{"type": "text", "text": tr("btn_start", lang)}],
                                         tr("btn_start", lang), is_button=True)
        if data == "op":
            await self._fire(q.edit_message_reply_markup(None))
            return await self._operator_request(update, context, ct, cv)
        if data == "pr":
            await self._fire(q.edit_message_reply_markup(None))
            return await self._problem_start(update, context, ct, cv)
        if data == "my":                                  # 📋 mening so'rovlarim — holat
            return await self._send(context.bot, update.effective_chat.id, self._my_status(ct), safe_html=True)
        if data == "qq":                                  # ❓ savol berish — keyingi xabar savol (audit javobi emas)
            self.store.merge_slots(cv["id"], {"_await_question": time.time()})
            return await self._send(context.bot, update.effective_chat.id, tr("ask_prompt", lang))
        if data.startswith("lang:"):
            code = data.split(":", 1)[1]
            if code not in LANGS:                       # callback ma'lumoti ishonchsiz: faqat oq ro'yxat
                return
            self.store.update_contact(ct["id"], lang=code)
            if self._returning(ct, cv):                  # qaytgan mijoz: menyu yangi tilda
                text, mk = self._home_menu(self.store.contact_by_conv(cv["id"]), cv)
                return await q.edit_message_text(text, parse_mode=ParseMode.HTML, reply_markup=mk)
            text = tr("greet", code)
            self.store.add_message(cv["id"], "assistant", text)
            rows = [[InlineKeyboardButton(tr("btn_start", code), callback_data="go"),
                     InlineKeyboardButton(tr("btn_operator", code), callback_data="op")],
                    [InlineKeyboardButton(tr("btn_problem", code), callback_data="pr")]]
            await q.edit_message_text(to_telegram_html(text), parse_mode=ParseMode.HTML, reply_markup=InlineKeyboardMarkup(rows))
            return
        if data.startswith("sr:"):
            return await self._on_service_rating(q, ct, lang, data)
        if data.startswith("rate:"):
            v = data.split(":", 1)[1]
            if not (v.isdigit() and 1 <= int(v) <= 5):  # reyting 1–5 dan boshqa bo'lsa KPI buziladi
                return
            self.store.update_conv(cv["id"], rating=int(v))
            await q.edit_message_text(tr("rate_thanks", lang))
            return
        if data.startswith(("b:", "m:")) and self.pending_handoff(cv):   # raqam kutilmoqda: eski tugmalar o'rniga raqam qayta so'raladi
            return await self._deliver(update, context, self.phone_nag(ct), cv["id"], _resumed=True)
        if data.startswith("b:"):
            opts = ud.get("opts") or []
            v = data.split(":", 1)[1]
            if not v.isdigit():
                return
            if not opts:                                 # bot qayta ishga tushgan (xotira tozalangan): eski tugma — savol qayta yuboriladi
                await self._fire(q.edit_message_reply_markup(None))
                return None if busy else await self._reprompt(update, context, ct, cv)
            if int(v) >= len(opts):
                return
            choice = opts[int(v)]
            await self._fire(q.edit_message_reply_markup(InlineKeyboardMarkup([[InlineKeyboardButton("✅ " + choice, callback_data="noop")]])))
            if busy:
                return await self.relay_to_managers(cv, ct, choice)
            return await self._run_brain(update, context, cv["id"], [{"type": "text", "text": choice}], choice, is_button=True)
        if data.startswith("m:"):
            opts, sel = ud.get("opts") or [], ud.setdefault("sel", set())
            if not opts and (data == "m:done" or data[2:].isdigit()):     # eski ko'p tanlovli tugma (qayta ishga tushgandan keyin)
                await self._fire(q.edit_message_reply_markup(None))
                return None if busy else await self._reprompt(update, context, ct, cv)
            if data == "m:done":
                if not sel:
                    return
                choice = ", ".join(opts[i] for i in sorted(sel) if i < len(opts))
                await self._fire(q.edit_message_reply_markup(InlineKeyboardMarkup([[InlineKeyboardButton("✅ " + choice[:60], callback_data="noop")]])))
                ud["sel"] = set()
                if busy:
                    return await self.relay_to_managers(cv, ct, choice)
                return await self._run_brain(update, context, cv["id"], [{"type": "text", "text": choice}], choice, is_button=True)
            v = data.split(":", 1)[1]
            if not v.isdigit() or int(v) >= len(opts):
                return
            sel.symmetric_difference_update({int(v)})
            try:
                await q.edit_message_reply_markup(self._multi_markup(opts, sel, lang))
            except BadRequest:
                pass

    async def _reprompt(self, update: Update, context, ct: Dict[str, Any], cv: Dict[str, Any]) -> None:
        """Eski (bot qayta ishga tushganidan oldingi) tugma bosildi: bot javobsiz QOLMAYDI — joriy savol yangi tugmalar bilan qayta yuboriladi."""
        async with self.locks[update.effective_chat.id]:
            rep = await self.brain.handle(cv["id"], [{"type": "text", "text": RESUME_PLACEHOLDER}], "", is_button=True,
                                          extra={"resume": True, "resume_note": RESUME_NOTE_STALE}, store_user=False)
            if rep.silent or not (rep.text or "").strip():
                return
            lang = ct.get("lang") if ct.get("lang") in LANGS else "tj"
            await self._deliver(update, context, dataclasses.replace(rep, text=f"{tr('stale_button', lang)}\n\n{rep.text}"), cv["id"])

    # ------------------------------------------------------------- operator xizmati: bog'lanish → mijoz bahosi (1–5) → past bo'lsa sabab → guruhga hisobot
    async def _ask_service_rating(self, ct: Dict[str, Any], sid: int, conv_id: int) -> None:
        """Operator «Bog'lanildi» bosgach mijozdan DARHOL xizmat bahosi so'raladi (faqat Telegram mijozlari)."""
        if ct["channel"] != "telegram" or self.store.is_blocked(ct["id"]):
            return
        lang = ct.get("lang") if ct.get("lang") in LANGS else "tj"
        svc = self.store.service(sid) or {}
        ticket = bool(((self.store.conv(conv_id) or {}).get("slots") or {}).get("problem"))
        name = (clean_field(svc.get("staff_name") or "", 40).split(" ") or [""])[0]
        text = tr("problem_rate", lang, name=name) if ticket and name else tr("svc_ask", lang)
        rows = [[InlineKeyboardButton(f"{n}⭐", callback_data=f"sr:{sid}:{n}") for n in range(1, 6)]]
        try:
            await self._send(self.bot, int(ct["ext_id"]), text, reply_markup=InlineKeyboardMarkup(rows))
            self.store.add_message(conv_id, "assistant", text)
        except TelegramError as e:
            log.warning("baho so'rovi yuborilmadi: %s", type(e).__name__)

    async def _on_service_rating(self, q, ct: Dict[str, Any], lang: Optional[str], data: str) -> None:
        parts = data.split(":")
        if len(parts) != 3 or not parts[1].isdigit() or parts[2] not in ("1", "2", "3", "4", "5"):
            return                                                     # soxta callback: qat'iy format
        svc = self.store.service(int(parts[1]))
        owner = self.store.contact_by_conv(svc["conv_id"]) if svc else None
        if not svc or not owner or owner["id"] != ct["id"]:            # faqat shu xizmat egasi baholay oladi
            self.store.log("security", "bad_service_rating", f"contact:{ct['id']}")
            return
        if svc.get("rating"):                                          # takror bosish: bitta baho
            return
        n, conv_id = int(parts[2]), svc["conv_id"]
        self.store.rate_service(svc["id"], n)
        self.store.update_conv(conv_id, svc_rating=n)
        low = n <= 2
        ticket = bool(((self.store.conv(conv_id) or {}).get("slots") or {}).get("problem"))
        if low or ticket:                                              # 1–2 yulduz (yoki muammo): keyingi xabari sabab/izoh sifatida olinadi (24 soat)
            self.store.merge_slots(conv_id, {"_await_svc_reason": {"sid": svc["id"], "ts": time.time()}})
        name = (clean_field(svc.get("staff_name") or "", 40).split(" ") or [""])[0]
        msg = tr("svc_reason_ask", lang) if low else tr("problem_comment_ask", lang, name=name or "—") if ticket else tr("svc_thanks", lang)
        try:
            await q.edit_message_text(msg)
        except BadRequest:
            pass
        self.store.log("client", "service_rated", str(conv_id), {"rating": n})
        self.crm.emit("lead.rated", self.store.conv(conv_id), ct, self.s.public_base_url, key=f"{svc['id']}")
        await self._report_service(svc["id"])
        await self.refresh_card(conv_id)                               # kartada ⭐ baho ko'rinadi

    async def _report_service(self, sid: int) -> None:
        """Baholangan zahoti: «shu xodim shu mijoz bilan bog'landi, mijoz bunday baholadi» — Support guruhiga va menejerga."""
        svc = self.store.service(sid)
        cv, ct = (self.store.conv(svc["conv_id"]), self.store.contact_by_conv(svc["conv_id"])) if svc else (None, None)
        if not svc or not cv or not ct:
            return
        text = report.build_service_report(cv, ct, svc, self.s.report_lang)
        sent: List[List[int]] = []
        if self.s.support_chat_id:
            try:
                m = await self._support_send(text, kind="ratings")
                sent.append([self.s.support_chat_id, m.message_id])
            except TelegramError as e:
                log.warning("baho hisoboti guruhga yuborilmadi: %s", type(e).__name__)
        if self.s.manager_chat_id:
            try:
                m = await self._send(self.bot, self.s.manager_chat_id, text, safe_html=True)
                sent.append([self.s.manager_chat_id, m.message_id])
            except TelegramError as e:
                log.warning("baho hisoboti menejerga yuborilmadi: %s", type(e).__name__)
        self.store.set_service_msgs(sid, sent)

    def _pending_reason(self, ct: Dict[str, Any]):
        """Past baho bergan va sababini hali yozmagan mijoz: (suhbat, belgi) yoki None."""
        for cv in self.store.recent_convs(ct["id"], 3):
            flag = (cv.get("slots") or {}).get("_await_svc_reason")
            if isinstance(flag, dict) and time.time() - float(flag.get("ts") or 0) < 86400:
                return cv, flag
        return None

    async def _take_service_reason(self, context, chat_id: int, ct: Dict[str, Any], pend, text: str) -> None:
        cv, flag = pend
        reason = clean_text(text, 500)
        if not reason:
            return
        sid = int(flag["sid"])
        self.store.set_service_reason(sid, reason)
        slots = cv["slots"]
        slots.pop("_await_svc_reason", None)
        self.store.update_conv(cv["id"], slots=slots)
        self.store.add_message(cv["id"], "user", f"[xizmat bahosi sababi] {reason}")
        lang = ct.get("lang") if ct.get("lang") in LANGS else "tj"
        await self._send(context.bot, chat_id, tr("svc_reason_thanks", lang))
        svc = self.store.service(sid)
        cvx = self.store.conv(cv["id"])
        msg = report.build_service_reason(cvx, reason, self.s.report_lang)
        for chat, mid in (svc or {}).get("report_msgs") or []:         # baho hisobotiga reply qilib: guruhga ham, menejerga ham
            try:
                if chat == self.s.support_chat_id:
                    await self._support_send(msg, kind="ratings", reply_to=mid)
                else:
                    await self._send_threaded(chat, msg, mid)
            except TelegramError as e:
                log.warning("sabab yuborilmadi: %s", type(e).__name__)
        self.store.log("client", "service_reason", str(cv["id"]))
        self.crm.emit("lead.rated", self.store.conv(cv["id"]), ct, self.s.public_base_url, key=f"{sid}-reason")

    # ------------------------------------------------------------- manager side
    async def _make_kp(self, conv_id: int) -> Optional[bytes]:
        cv, ct = self.store.conv(conv_id), self.store.contact_by_conv(conv_id)
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "kp.pdf")
            if not report.build_kp(path, cv, ct, ct.get("lang") or "uz", self.kb.data, self.s.pdf_font):
                return None
            with open(path, "rb") as fh:
                return fh.read()

    async def _manager_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        q = update.callback_query
        lang_m = self.s.report_lang
        in_sup = self._is_support_chat(update)                       # Support guruhi: a'zolar operativ amallarni bosa oladi
        if not (self._is_manager_chat(update) or in_sup):
            self.store.log("security", "manager_button_outside_group", f"user:{q.from_user.id}")
            return await q.answer("⛔", show_alert=True)
        if not in_sup and not await self._manager_ok(q.from_user.id):
            self.store.log("security", "manager_denied", f"user:{q.from_user.id}")
            return await q.answer(tr("denied", lang_m), show_alert=True)
        parsed = parse_mg(q.data or "")
        if not parsed:
            self.store.log("security", "bad_callback", f"user:{q.from_user.id}")
            return await q.answer("⛔", show_alert=True)
        if in_sup and parsed[0] in MANAGER_ONLY and not self._is_manager_id(q.from_user.id):
            self.store.log("security", "support_member_tried_manager_action", f"user:{q.from_user.id}", parsed[0])
            return await q.answer("🔒 Bu amal faqat menejer uchun", show_alert=True)
        action, conv_id, rest = parsed
        cv = self.store.conv(conv_id)
        ct = self.store.contact_by_conv(conv_id)
        who = clean_field(q.from_user.full_name, 60)
        if not cv or not ct:
            return await q.answer("conv topilmadi", show_alert=True)
        sent = getattr(q.message, "date", None)
        if isinstance(sent, dt.datetime) and sent.timestamp() < (cv.get("created") or 0) - STALE_CARD_SKEW:
            # karta bu suhbatdan OLDIN yuborilgan: raqam qayta ishlatilgan (baza tozalangan / suhbat o'chirilgan) — boshqa mijozga tegmasin
            self.store.log("security", "stale_card_button", f"user:{q.from_user.id}", {"conv": conv_id})
            await self._fire(q.edit_message_reply_markup(None))
            return await q.answer("⌛ Bu karta eskirgan — amal bajarilmadi", show_alert=True)
        mchat, mmsg = q.message.chat_id, q.message.message_id
        self.store.log(f"manager:{q.from_user.id}", f"mg_{action}", str(conv_id))

        uid, now = q.from_user.id, time.time()
        take = {"manager_id": uid, "manager_name": who, "claimed_ts": cv.get("claimed_ts") or now}      # lidni "olgan" menejer va vaqti

        if action == "claim":
            if cv.get("manager_id") and cv["manager_id"] != uid:
                return await q.answer(f"Allaqachon olingan: {cv.get('manager_name')}", show_alert=True)
            self.store.update_conv(conv_id, **take)
            if not cv.get("manager_id") and self._has_operator_request(cv):          # operator/muammo: mijozga kim bog'lanayotgani aytiladi
                await self.send_to_client(ct, tr("staff_contacting", ct.get("lang"), name=self._first_name(q.from_user)))
            self._touch_staff(conv_id)
            self.crm.emit("lead.claimed", self.store.conv(conv_id), ct, self.s.public_base_url)
            await q.answer("✅")
            await self.refresh_card(conv_id)                  # holat kartaning o'zida yangilanadi (alohida xabar yo'q)
        elif action == "done":
            upd: Dict[str, Any] = {"lead_status": "done", "done_ts": now}
            if not cv.get("manager_id"):
                upd.update(take)
            self.store.update_conv(conv_id, **upd)
            self.crm.emit("lead.done", self.store.conv(conv_id), ct, self.s.public_base_url)
            await q.answer("✅")
            await self.refresh_card(conv_id)
        elif action == "cont":                                # operator mijoz bilan bog'landi → mijozdan xizmat bahosi so'raladi
            first = not cv.get("contacted_ts")
            upd = {"lead_status": "done", "done_ts": now, "contacted_ts": cv.get("contacted_ts") or now, "contacted_by": cv.get("contacted_by") or who}
            if not cv.get("manager_id"):
                upd.update(take)
            self.store.update_conv(conv_id, **upd)
            self._touch_staff(conv_id)
            sid = self.store.add_service(conv_id, cv.get("handoff_ts") or cv.get("reported_ts"), uid, who) if first else None
            self.crm.emit("lead.contacted", self.store.conv(conv_id), ct, self.s.public_base_url)
            await q.answer("📞 Bog'lanildi — mijozdan baho so'raladi" if first else "📞")
            await self.refresh_card(conv_id)
            if mmsg not in (cv.get("report_msg_id"), self.store.support_card(conv_id, mchat)):
                await self._fire(q.edit_message_reply_markup(None))            # «hal bo'ldimi?» eslatmasidagi tugmalar olib tashlanadi
            if sid:
                await self._ask_service_rating(ct, sid, conv_id)
        elif action == "pend":
            upd = {"lead_status": "pending", "done_ts": None}
            if cv.get("status") == "rejected":
                upd["status"] = "handed_off" if cv.get("human_mode") else "reported"
            self.store.update_conv(conv_id, **upd)
            await q.answer("⏳")
            await self.refresh_card(conv_id)
        elif action == "join":
            self.store.update_conv(conv_id, manager_id=uid, manager_name=who, claimed_ts=cv.get("claimed_ts") or now,
                                   human_mode=1, status="handed_off", last_bot_ts=now)
            self._touch_staff(conv_id)
            await q.answer("💬 Bot to'xtadi — mijozga yozish uchun shu kartaga reply qiling")
            await self.send_to_client(ct, tr("staff_contacting", ct.get("lang"), name=self._first_name(q.from_user)))
            await self.refresh_card(conv_id)
        elif action == "later":                               # «⏳ Hali yo'q» — 30 daqiqadan keyin yana so'raladi
            self.store.kv_set(f"tfu:{conv_id}", str(now))
            await q.answer(TICKET_LATER.get(lang_m, TICKET_LATER["uz"]))
            await self._fire(q.edit_message_reply_markup(None))
        elif action == "ask":
            await q.answer("✍️")
            self.store.update_conv(conv_id, human_mode=0, status="active")
            async with self.locks[self._lock_key(ct)]:
                reply = await self.brain.handle(
                    conv_id, [{"type": "text", "text": "(the manager asks you to continue; see <state>.manager_request)"}], "",
                    is_button=True, store_user=False,
                    extra={"resume": True, "manager_request": "Ask the client ONE short clarifying question about the most valuable missing detail "
                                                              "(use missing_gold_questions). Do not repeat earlier questions."})
                await self.push_reply(context, ct, reply, conv_id)
            await self.refresh_card(conv_id)
        elif action == "rej":                                 # rad etish sabablari kartaning o'zida (alohida xabar yo'q)
            await q.answer()
            try:
                await q.edit_message_reply_markup(self._card_markup(cv, reasons=True))
            except BadRequest:
                pass
        elif action == "back":
            await q.answer()
            await self.refresh_card(conv_id)
        elif action == "rr":
            reason = rest[0]
            upd = {"status": "rejected", "lead_status": "rejected"}
            if not cv.get("manager_id"):
                upd.update(take)
            self.store.update_conv(conv_id, **upd)
            self.store.merge_slots(conv_id, {"_reject_reason": reason})
            self.store.log(f"manager:{uid}", "reject_reason", str(conv_id), reason)
            self.store._q("INSERT INTO outcomes(conv_id,result,reason,ts) VALUES(?,?,?,?)", (conv_id, "lost", reason, now))
            self.crm.emit("lead.rejected", self.store.conv(conv_id), ct, self.s.public_base_url)
            await q.answer("❌")
            await self.refresh_card(conv_id)
        elif action == "show":                                # /pending ro'yxatidan: shu mijozning kartasiga o'tkazadi
            await q.answer()
            sup_here = bool(self.s.support_chat_id) and mchat == self.s.support_chat_id
            here = self.store.support_card(conv_id, mchat) if sup_here else cv.get("report_msg_id")
            if here:
                await self._send_threaded(mchat, f"👆 conv#{conv_id}", here, _hub=False)
            elif sup_here:
                await self._mirror_to_support(conv_id)               # guruhda hali kartasi yo'q — yaratamiz
            else:
                await self.publish_card(conv_id)
        elif action == "kp":      # 1) KP tayyorlash → menejerga ko'rik uchun
            await q.answer("📄")
            data = await self._make_kp(conv_id)
            if not data:
                return await context.bot.send_message(mchat, "⚠️ KP yaratilmadi (PDF shrifti topilmadi: PDF_FONT_PATH).", reply_to_message_id=mmsg)
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("✅ Mijozga yuborish", callback_data=f"mg:kps:{conv_id}")]])
            await context.bot.send_document(mchat, data, filename=f"KP_{conv_id}.pdf", caption="📄 KP loyihasi — ko'rib chiqing. Tasdiqlasangiz mijozga yuboriladi.",
                                            reply_markup=kb, reply_to_message_id=mmsg)
        elif action == "kps":     # 2) menejer tasdig'i bilan mijozga
            if ct["channel"] != "telegram":
                return await q.answer("Instagram/Messenger'ga PDF yuborilmaydi — faylni qo'lda yuboring.", show_alert=True)
            data = await self._make_kp(conv_id)
            if not data:
                return await q.answer("KP yaratilmadi", show_alert=True)
            await context.bot.send_document(int(ct["ext_id"]), data, filename="Commercial_proposal.pdf", caption=tr("kp_caption", ct.get("lang")))
            self.store.log(f"manager:{q.from_user.id}", "kp_sent", str(conv_id))
            await q.answer("✅ Yuborildi", show_alert=True)

    @staticmethod
    def _media_kind(m) -> str:
        for k in ("photo", "document", "voice", "audio", "video", "video_note", "animation", "sticker"):
            if getattr(m, k, None):
                return k
        return ""

    async def _copy_to_client(self, ct: Dict[str, Any], m) -> bool:
        """Xodimning rasm/fayl/ovozi mijozga ASL holida (copy_message — 'forward' yozuvisiz). Faqat Telegram kanali."""
        if ct["channel"] != "telegram":
            return False
        try:
            await self.bot.copy_message(chat_id=int(ct["ext_id"]), from_chat_id=m.chat_id, message_id=m.message_id)
            return True
        except TelegramError as e:
            log.warning("media mijozga yetkazilmadi: %s", type(e).__name__)
            return False

    async def _manager_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
        return await self._staff_reply(update, context)

    async def _staff_reply(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
        """Menejer yoki Support a'zosi kartaga (yoki mijoz xabariga) reply qilsa — matn/rasm/fayl/ovoz mijozga yetkaziladi. Reply = suhbatni qo'lga olish:
        bot to'xtaydi (inson rejimi), lidni shu odam oladi. Menejer chatida faqat ruxsat etilgan menejerlar; Support guruhida — guruh a'zolari.
        True: xabar kartaga reply edi (qayta ishlandi yoki rad etildi); False: boshqa xabar (guruh yordamchisi/oddiy suhbat ko'radi)."""
        m = update.message
        if not m or not m.reply_to_message or getattr(m.from_user, "is_bot", False):
            return False
        kind = self._media_kind(m)
        if not m.text and not kind:
            return False
        in_sup = self._is_support_chat(update)
        rid = m.reply_to_message.message_id
        if in_sup:
            conv_id = self.fwd_support.get((update.effective_chat.id, rid)) or self.store.support_card_conv(update.effective_chat.id, rid)
            cv = self.store.conv(conv_id) if conv_id else None
        else:
            conv_id = self.fwd_map.get(rid)
            cv = self.store.conv(conv_id) if conv_id else None
            if not cv:
                cv = self.store.conv_by_report_msg(rid)
        if not cv:
            return False
        if not in_sup and not await self._manager_ok(m.from_user.id):
            self.store.log("security", "manager_denied", f"user:{m.from_user.id}")
            return True
        ct = self.store.contact_by_conv(cv["id"])
        text = clean_text(m.text or m.caption or "", 3500)
        now = time.time()
        joined = not cv.get("human_mode")
        claim: Dict[str, Any] = {}
        if not cv.get("manager_id"):         # javob bergan odam lidni oladi (aks holda hech kim olmagan deb 15 daqiqadan keyin bot o'zi davom etardi)
            claim = dict(manager_id=m.from_user.id, manager_name=clean_field(getattr(m.from_user, "full_name", "") or "", 60),
                         claimed_ts=cv.get("claimed_ts") or now)
        if joined:      # bot odam bilan bir vaqtda gapirmasin
            self.store.update_conv(cv["id"], human_mode=1, status="handed_off", last_bot_ts=now, **claim)
            await self.send_to_client(ct, tr("staff_contacting", ct.get("lang"), name=self._first_name(m.from_user)))
        elif claim:
            self.store.update_conv(cv["id"], **claim)
        ok = await self.send_to_client(ct, text, plain=True) if m.text else await self._copy_to_client(ct, m)      # formatsiz: qo'sh escape ham, HTML in'ektsiya ham yo'q
        if not ok:
            await self._reply_here(update, context, "⚠️ Yetkazilmadi: " + ("Meta 24 soatlik oynasi yopilgan yoki xatolik." if m.text else
                                                                           "bu mijozga faqat matn yuboriladi yoki fayl o'tmadi."), plain=True, safe_html=False)
            return True
        self.store.add_message(cv["id"], "assistant", f"[manager] {text}" if m.text else f"[manager] [{kind}] {text}".rstrip(),
                               author=clean_field(getattr(m.from_user, "full_name", "") or "", 120) or None)
        self.store.update_conv(cv["id"], last_bot_ts=time.time())
        self._touch_staff(cv["id"])
        self.store.log(f"manager:{m.from_user.id}", "manager_reply" if m.text else "manager_media", str(cv["id"]), kind or None)
        if joined or claim:
            await self.refresh_card(cv["id"])                    # kartada "suhbatda · xodim" holati
        return True

    async def _staff_media(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
        """Support/menejer chatida kartaga reply sifatida kelgan rasm/fayl/ovoz — mijozga. True: qayta ishlandi."""
        m = update.message
        if not m or not m.reply_to_message or getattr(m.from_user, "is_bot", False):
            return False
        if not (self._is_support_chat(update) or self._is_manager_chat(update)):
            return False
        return await self._staff_reply(update, context)

    @guarded
    async def on_staff_media(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        await self._staff_media(update, context)

    # ------------------------------------------------------------- jobs
    async def job_handoff_timeout(self, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Mijoz operatordan KEYIN yozdi, lekin hech kim (menejer ham) javob bermadi → suhbat qotib qolmasin: bot halol izoh bilan auditni davom ettiradi."""
        now = time.time()
        for cv in self.store.stale_handoffs(now - max(1, self.s.handoff_timeout_min) * 60, now - 86400):
            try:
                ct = self.store.contact_by_conv(cv["id"])
                if not ct or self.store.is_blocked(ct["id"]) or cv.get("route") == "other":
                    continue
                if (cv.get("slots") or {}).get("problem"):
                    continue                                          # muammo: audit savollari bilan aralashtirilmaydi — guruhga eslatma ketadi (job_ticket_followup)
                reason = (cv.get("slots") or {}).get("_handoff_reason")
                async with self.locks[self._lock_key(ct)]:
                    reply = await self.resume_reply(cv["id"], reason, note_key="handoff_timeout")
                    await self.push_reply(context, ct, reply, cv["id"])
                await self.refresh_card(cv["id"])
            except Exception:  # noqa: BLE001
                log.exception("handoff timeout job failed for %s", cv["id"])

    async def job_live(self, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Suhbat xabarlari Cora Hub'ga 60 s emas, 2 s ichida yetsin (Hub chati Telegram kabi jonli)."""
        try:
            await self.crm.flush_live()
        except Exception:  # noqa: BLE001
            log.exception("Cora Hub'ga tezkor yuborish bo'lmadi")

    async def job_hub(self, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Cora Hub'da odamlar qilgan ishni bajaradi: mijozga xabar, «Olaman», «Hal qilindi» (baho so'rovi bilan) va h.k."""
        try:
            commands = await self.crm.pull_commands()
        except Exception:  # noqa: BLE001
            log.exception("Cora Hub buyruqlari olinmadi")
            return
        results = []
        for c in commands:
            try:
                ok, err = await self.hub_command(c)
            except Exception:  # noqa: BLE001
                log.exception("Cora Hub buyrug'i bajarilmadi (%s)", c.get("id"))
                ok, err = False, "error"
            results.append({"id": c.get("id"), "ok": ok, "error": err})
        await self.crm.ack_commands(results)

    async def hub_command(self, c: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """Bitta buyruq — menejer tugmalari bilan AYNAN bir xil: matnlar mijozning o'z tilida (tr)."""
        if c.get("action") == "staff_dm":                       # Cora Hub: xodimning o'ziga (masalan, kirish kodi)
            p = c.get("payload") or {}
            try:
                tg = int(p.get("tg_id"))
            except (TypeError, ValueError):
                return False, "bad_recipient"
            text = clean_text(p.get("text") or "", 1000)
            if not text or tg <= 0:
                return False, "empty"
            kb = self._staff_kb(p.get("buttons"))                 # egaga ruxsat so'rovi: ✅ / ❌ (sp:ap:...)
            try:                                                  # to'g'ridan-to'g'ri: Hub'ga qayta yozilmaydi (kod sir)
                await self.bot.send_message(tg, text, protect_content=True, reply_markup=kb)
            except TelegramError:
                return False, "not_delivered"
            self.store.log("hub", "hub_staff_dm", str(tg))
            return True, None
        try:
            cid = int(c.get("conversation_id"))
        except (TypeError, ValueError):
            return False, "bad_conversation"
        cv, ct = self.store.conv(cid), self.store.contact_by_conv(cid)
        if not cv or not ct:
            return False, "conversation_not_found"
        p = c.get("payload") or {}
        mg = p.get("manager") or {}
        who = clean_field(mg.get("name") or "", 60) or "CORA"
        first = who.split(" ")[0]
        try:
            uid = int(mg["id"]) if mg.get("id") else 0
        except (TypeError, ValueError):
            uid = 0
        now, base = time.time(), self.s.public_base_url
        self.store.log("hub", f"hub_{c.get('action')}_{p.get('status') or ''}".rstrip("_"), str(cid))

        if c.get("action") == "send":
            text = clean_text(p.get("text") or "", 3000)
            media, loc = p.get("media") or None, p.get("location") or None
            if not text and not media and not loc:
                return False, "empty"
            if media or loc:
                ok, err = await self._hub_send_media(ct, cid, media, loc, text)
                if not ok:
                    return False, err
            elif not await self.send_to_client(ct, text, plain=True):
                return False, "not_delivered"
            upd: Dict[str, Any] = {"human_mode": 1, "status": "handed_off", "last_bot_ts": now}
            if not cv.get("manager_name"):
                upd.update(manager_name=who, claimed_ts=cv.get("claimed_ts") or now, **({"manager_id": uid} if uid else {}))
            self.store.update_conv(cid, **upd)
            self._touch_staff(cid)
            if media:
                line, key = f"[manager] [{media.get('kind') or 'document'}] {text}".rstrip(), media.get("key")
            elif loc:
                line, key = f"[manager] [location] {float(loc['lat']):.6f},{float(loc['lng']):.6f}" + (f"\n{text}" if text else ""), None
            else:
                line, key = f"[manager] {text}", None
            self.store.add_message(cid, "assistant", line, file=key, author=who if mg.get("name") else None)
            await self._hub_refresh(cid)
            return True, None

        take: Dict[str, Any] = {"manager_name": who, "claimed_ts": cv.get("claimed_ts") or now}
        if uid:
            take["manager_id"] = uid
        status = p.get("status")
        if status == "claim":
            self.store.update_conv(cid, **take)
            if p.get("notify"):
                await self.send_to_client(ct, tr("staff_contacting", ct.get("lang"), name=_esc(first)))
            self._touch_staff(cid)
            self.crm.emit("lead.claimed", self.store.conv(cid), ct, base)
        elif status == "cont":                                       # «Hal qilindi»: mijozdan darhol 1–5 ⭐ baho so'raladi
            first_contact = not cv.get("contacted_ts")
            upd = {"lead_status": "done", "done_ts": now, "contacted_ts": cv.get("contacted_ts") or now,
                   "contacted_by": cv.get("contacted_by") or who}
            if not cv.get("manager_name"):
                upd.update(take)
            self.store.update_conv(cid, **upd)
            self._touch_staff(cid)
            sid = self.store.add_service(cid, cv.get("handoff_ts") or cv.get("reported_ts"), uid, who) if first_contact else None
            self.crm.emit("lead.contacted", self.store.conv(cid), ct, base)
            if sid:
                await self._ask_service_rating(ct, sid, cid)
        elif status == "done":
            self.store.update_conv(cid, lead_status="done", done_ts=now)
            self.crm.emit("lead.done", self.store.conv(cid), ct, base)
        elif status == "pend":                                       # qayta ochildi: keyingi «Hal qilindi» yana baho so'raydi
            upd = {"lead_status": "pending", "done_ts": None, "contacted_ts": None}
            if cv.get("status") == "rejected":
                upd["status"] = "handed_off" if cv.get("human_mode") else "reported"
            self.store.update_conv(cid, **upd)
        elif status == "reject":
            self.store.update_conv(cid, lead_status="rejected", done_ts=now)
            self.crm.emit("lead.rejected", self.store.conv(cid), ct, base)
        text = clean_text(p.get("text") or "", 3000)
        if text and await self.send_to_client(ct, text, plain=True):
            self.store.add_message(cid, "assistant", f"[manager] {text}", author=who if mg.get("name") else None)
        await self._hub_refresh(cid)
        return True, None

    async def _hub_send_media(self, ct: Dict[str, Any], cid: int, media: Optional[Dict[str, Any]],
                              loc: Optional[Dict[str, Any]], caption: str) -> Tuple[bool, Optional[str]]:
        """Cora Hub'dan: rasm, video, ovozli xabar, musiqa, fayl yoki xaritadagi nuqta — Telegram'ning o'z ko'rinishida."""
        if loc:
            try:
                lat, lng = float(loc["lat"]), float(loc["lng"])
            except (KeyError, TypeError, ValueError):
                return False, "bad_location"
            if ct["channel"] != "telegram":                          # boshqa kanallarda — xarita havolasi
                ok = await self.send_to_client(ct, f"📍 https://maps.google.com/?q={lat},{lng}" + (f"\n{caption}" if caption else ""), plain=True)
                return (True, None) if ok else (False, "not_delivered")
            try:
                await self.bot.send_location(int(ct["ext_id"]), latitude=lat, longitude=lng)
            except TelegramError as e:
                log.warning("joylashuv yetkazilmadi: %s", type(e).__name__)
                return False, "not_delivered"
            if caption and not await self.send_to_client(ct, caption, plain=True):
                return False, "not_delivered"
            return True, None
        if ct["channel"] != "telegram":
            return False, "media_not_supported"
        data = await self.crm.pull_file(str(media.get("key") or ""))
        if not data:
            return False, "file_not_found"
        kind = media.get("kind") or "document"
        name = clean_field(media.get("name") or "", 120) or {"photo": "photo.jpg", "voice": "voice.ogg", "video": "video.mp4"}.get(kind, "file")
        cap = {"caption": caption[:1024]} if caption and kind != "video_note" else {}
        chat = int(ct["ext_id"])
        f = InputFile(data, filename=name)
        try:
            if kind == "photo":
                await self.bot.send_photo(chat, f, **cap)
            elif kind == "video":
                await self.bot.send_video(chat, f, **cap)
            elif kind == "animation":
                await self.bot.send_animation(chat, f, **cap)
            elif kind == "voice":
                await self.bot.send_voice(chat, f, **cap)
            elif kind == "audio":
                await self.bot.send_audio(chat, f, **cap)
            else:
                await self.bot.send_document(chat, f, **cap)
        except TelegramError as e:
            log.warning("Hub fayli mijozga yetkazilmadi: %s", type(e).__name__)
            return False, "not_delivered"
        return True, None

    async def _hub_refresh(self, conv_id: int) -> None:
        try:
            await self.refresh_card(conv_id)
        except TelegramError as e:
            log.warning("karta yangilanmadi: %s", type(e).__name__)

    async def job_ticket_followup(self, context: ContextTypes.DEFAULT_TYPE) -> None:
        """«🆘 Muammo»: «Tugatildi» bosilmaguncha har 30 daqiqada guruhdan (yoki menejerdan) so'raladi: hal bo'ldimi?"""
        now, lang = time.time(), self.s.report_lang
        for cv in self.store.pending_leads(limit=200):
            s = cv.get("slots") or {}
            if not s.get("problem"):
                continue
            last = float(self.store.kv_get(f"tfu:{cv['id']}", "0") or 0)
            if now - max(float(cv.get("claimed_ts") or s.get("ticket_ts") or now), last) < TICKET_FOLLOWUP:
                continue
            self.store.kv_set(f"tfu:{cv['id']}", str(now))
            who = _esc(cv.get("manager_name") or TICKET_NOBODY.get(lang, TICKET_NOBODY["uz"]))
            text = TICKET_ASK.get(lang, TICKET_ASK["uz"]).format(name=who, id=cv["id"])
            b = TICKET_BTN.get(lang, TICKET_BTN["uz"])
            mk = InlineKeyboardMarkup([[InlineKeyboardButton(b[0], callback_data=f"mg:cont:{cv['id']}"),
                                        InlineKeyboardButton(b[1], callback_data=f"mg:later:{cv['id']}")]])
            try:
                if self.s.support_chat_id:
                    await self._support_send(text, kind="operator", reply_to=self.store.support_card(cv["id"], self.s.support_chat_id), reply_markup=mk)
                elif self.s.manager_chat_id:
                    await self._send_threaded(self.s.manager_chat_id, text, cv.get("report_msg_id"), reply_markup=mk)
            except TelegramError as e:
                log.warning("muammo eslatmasi yuborilmadi: %s", type(e).__name__)

    async def job_silence(self, context: ContextTypes.DEFAULT_TYPE) -> None:
        """30 daqiqa jimlikdan keyin avtomatik hisobot (TZ 6) + menejersiz qolgan hisobotlarni yetkazish."""
        await self.flush_backlog()
        for cv in self.store.silent_unreported(1800):
            try:
                if cv.get("route") == "other":
                    continue
                self._finalize_score(cv["id"])
                await self.do_report(cv["id"])
            except Exception:  # noqa: BLE001
                log.exception("silence job failed for %s", cv["id"])

    @staticmethod
    def _audit_finished(cv: Dict[str, Any]) -> bool:
        s = cv.get("slots") or {}
        return bool((s.get("_tpl") or {}).get("done") or cv.get("card_stage") == "final" or cv.get("pdf_sent") or cv.get("status") == "ready")

    async def job_reminders(self, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Javobsiz mijozga 2 soatdan, keyin 24 soatdan keyin bitta eslatma — undan keyin to'xtaydi (TZ 5.2).
        Meta kanallarida 24 soatlik oyna yopilgan bo'lsa yuborilmaydi."""
        for stage, age, key in ((0, 2 * 3600, "nudge1"), (1, 24 * 3600, "nudge2")):
            for cv in self.store.needing_reminder(stage, age):
                if self._audit_finished(cv):                         # audit TUGAGAN mijozga "auditni davom ettiramizmi?" deyilmaydi
                    self.store.update_conv(cv["id"], reminder_stage=3)
                    continue
                ct = self.store.contact_by_conv(cv["id"])
                if not ct or cv.get("route") == "other" or self.store.is_blocked(ct["id"]):
                    continue
                ok = await self.send_to_client(ct, tr(key, ct.get("lang")))
                self.store.update_conv(cv["id"], reminder_stage=stage + 1 if ok else 3, **({"last_bot_ts": time.time()} if ok else {}))

    async def job_crm(self, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Navbatni BITO/webhook'ga yuboradi; muvaffaqiyat va muammolar haqida menejerlarga xabar beradi."""
        try:
            await self.crm.flush()
        except Exception:  # noqa: BLE001
            log.exception("crm flush failed")
            return
        for r in self.crm.last_results:
            if r.get("sink") == "bito" and r.get("order_created") and self.s.manager_chat_id:
                cv = self.store.conv(r.get("conv_id"))
                try:
                    await self._send(self.bot, self.s.manager_chat_id,
                                     f"📥 BITO CRM: lid #{r['conv_id']} → mijoz + buyurtma («Yangi») + vazifa yaratildi ✅",
                                     plain=True, reply_to_message_id=(cv or {}).get("report_msg_id"))
                except TelegramError:
                    pass
        dead = self.store._q("SELECT count(*) n FROM outbox WHERE sink='bito' AND done=2")[0]["n"]
        if dead:
            await self._alert_once("bito_dead", f"⚠️ BITO'ga yozilmagan lidlar: {dead} ta. BITO_MCP_URL/BITO_API_TOKEN/ruxsatni tekshiring "
                                                f"(admin panel → CRM navbati). Lidlar Telegram guruhda saqlangan.", hours=6)

    async def job_digest(self, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Kunlik xulosa (19:00): bugungi analitika + kutilayotgan lidlar — BITTA xabarda (tugmalar bilan)."""
        if not self.s.manager_chat_id:
            return
        lang = self.s.report_lang
        text = analytics.format_text(analytics.compute(self.store, analytics.period_start("today", tz=self.tz)), "today", lang)
        rows = analytics.keyboard("today", lang)
        pend = self.store.pending_leads()
        if pend:
            ptext, prows = analytics.format_pending(pend, lang)
            text, rows = text + "\n\n" + ptext, prows + rows
        markup = InlineKeyboardMarkup([[InlineKeyboardButton(b["t"], callback_data=b["d"]) for b in row] for row in rows])
        extra = admin_report.build(self.store, self.qa, self.s, sections=("staff", "kb", "ratings"))   # xodimlar, javobsiz savollar, baholar
        if len(text) + len(extra) < 4000:                            # odatda BITTA xabar; juda uzun bo'lsa (Telegram 4096 chegarasi) — ikkinchisi alohida
            text, extra = text + "\n\n" + extra, ""
        await self._send(context.bot, self.s.manager_chat_id, text, safe_html=True, reply_markup=markup)
        if extra:
            await self._send(context.bot, self.s.manager_chat_id, extra, safe_html=True)

    async def job_maintenance(self, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Kunlik: saqlash muddati (retention) tozalash, eski kvotalarni o'chirish, audit-log yaxlitligini tekshirish."""
        try:
            self.store.purge(self.s.retention_days)
            self.store._q("DELETE FROM kv WHERE k LIKE 'q:%' AND k NOT LIKE ?", (f"%:{dt.date.today().isoformat()}",))
            self.store._q("DELETE FROM kv WHERE k LIKE 'ack:%'")
            ok, bad = self.store.verify_audit()
            if not ok:
                await self._alert_once("audit_broken", f"🚨 XAVFSIZLIK: audit-log yaxlitligi buzilgan (qator #{bad}). "
                                                       f"Bazaga ruxsatsiz o'zgartirish bo'lgan bo'lishi mumkin.", hours=24)
        except Exception:  # noqa: BLE001
            log.exception("maintenance failed")
