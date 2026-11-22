"""Guruh yordamchisi (Support / menejer guruhi): xodimlar botga @mention, reply yoki qisqa so'z bilan murojaat qiladi — bot javob beradi.

Faqat QAT'IY qoidalar (LLM yo'q): hamma raqam bazadan olinadi, javobni kalit so'zlar boshqaradi. Mention/reply bo'lmasa — faqat BUTUN xabar
ma'lum so'zlardan iborat bo'lsa ("pending", "statistika bugun", "yordam", "salom") javob beriladi: xodimlarning o'zaro yozishmasiga aralashmaydi.
Tillar: o'zbek (lotin), rus, tojik (kirill), ingliz — xodim qaysi tilda yozsa, so'zlar tushuniladi; javob tili — MANAGER_REPORT_LANG.
"""
from __future__ import annotations

import re
from typing import Dict, NamedTuple, Optional

# ----------------------------------------------------------------------------------------------------------- niyatlar
PENDING, ANALYTICS, STATUS, HELP, GREET, LEAD, UNKNOWN = "pending", "analytics", "status", "help", "greet", "lead", "unknown"

_FOLD = str.maketrans({"ё": "е", "ӣ": "и", "ӯ": "у", "ў": "у", "қ": "к", "ғ": "г", "ҳ": "х", "ҷ": "ч",
                       "’": "'", "ʻ": "'", "ʼ": "'", "‘": "'", "`": "'", "´": "'"})
_WORD = re.compile(r"[a-zа-я0-9#']+")
_MENTION = re.compile(r"@[A-Za-z0-9_]{3,64}")

_PENDING = {"pending", "kutilayotgan", "kutilayotganlar", "kutilmoqda", "kutayotgan", "kutayotganlar", "navbat", "navbatda",
            "ожидают", "ожидающие", "ожидание", "очередь", "интизор", "интизори"}
_ANALYTICS = {"analytics", "analitika", "analitikani", "statistika", "statistikani", "stats", "stat", "statistics", "hisobot",
              "статистика", "аналитика", "отчет", "стат"}
_STATUS = {"status", "holat", "holati", "holatni", "статус", "состояние", "ping", "alive", "online", "ishlayapti", "ishlayaptimi",
           "ishlayapsanmi", "ishlaysanmi", "tirikmisan", "tirikmi", "работаешь", "жив", "онлайн"}
_HELP = {"help", "yordam", "yordamber", "menu", "menyu", "buyruqlar", "commands", "помощь", "помоги", "меню", "команды", "кумак"}
_HELP_PHRASES = ("nima qila olasan", "nima qilasan", "qanday ishlaysan", "что умеешь", "что ты умеешь", "yordam ber", "кумак кун")
_GREET = {"salom", "assalom", "assalomu", "alaykum", "hi", "hello", "hey", "привет", "здравствуйте", "добрый", "салом", "ассалому", "алайкум",
          "cora", "кора", "bot", "бот", "ey", "hoy", "salam", "салам"}
_PERIOD = {"bugun": "today", "today": "today", "сегодня": "today", "имруз": "today", "bugungi": "today",
           "hafta": "7", "haftalik": "7", "haftada": "7", "week": "7", "weekly": "7", "неделя": "7", "неделю": "7", "недельная": "7", "хафта": "7",
           "oy": "30", "oylik": "30", "month": "30", "monthly": "30", "месяц": "30", "мох": "30", "oyda": "30",
           "hammasi": "all", "barcha": "all", "all": "all", "все": "all", "хама": "all", "hamma": "all"}
_FILLER = {"kun", "kunlik", "kunga", "дней", "дня", "день", "дни", "days", "day", "d", "iltimos", "please", "пожалуйста", "bormi", "bor",
           "ber", "lead", "ko'rsat", "korsat", "ko'rsating", "korsating", "покажи", "дай", "show", "me", "the", "va", "и", "and", "lid", "lidlar", "leads",
           "лиды", "so'rovlar", "ro'yxat", "list", "список", "nechta", "сколько", "uchun", "for", "на"}
_LEAD = re.compile(r"(?:#|\b(?:lid|lead|conv|suhbat|лид|заявка)\s*#?)\s*(\d{1,9})\b", re.I)
_NAME = {"cora", "кора", "bot", "бот"}


class Intent(NamedTuple):
    kind: str
    period: str = "today"
    conv_id: int = 0


def strip_mentions(text: str) -> str:
    return _MENTION.sub(" ", text or "")


def tokens(text: str) -> list:
    t = strip_mentions(text).lower().translate(_FOLD)
    return _WORD.findall(t)


def detect(text: str, addressed: bool) -> Optional[Intent]:
    """Xabar nimani so'ramoqda? addressed=True (mention / botga reply): erkin; aks holda faqat BUTUN xabar ma'lum so'zlardan iborat bo'lsa.
    None — bot jim turadi (oddiy suhbat)."""
    if len(text or "") > 300:
        return None
    toks = tokens(text)
    if not toks:
        return Intent(GREET) if addressed else None            # faqat "@bot" deb yozildi
    words = set(toks)
    period = next((_PERIOD[t] for t in toks if t in _PERIOD), None) or ("7" if "7" in words else "30" if "30" in words else None)
    pend, stat, status = bool(words & _PENDING), bool(words & _ANALYTICS), bool(words & _STATUS)
    help_ = bool(words & _HELP)
    greet = bool(words & _GREET)
    if addressed:
        help_ = help_ or any(p in " ".join(toks) for p in _HELP_PHRASES)
        lead = _LEAD.search(strip_mentions(text).translate(_FOLD))
        if lead and int(lead.group(1)) > 0:
            return Intent(LEAD, conv_id=int(lead.group(1)))
    else:                                                      # mention yo'q: butun xabar faqat ma'lum so'zlardan iborat, qisqa bo'lishi shart
        known = _PENDING | _ANALYTICS | _STATUS | _HELP | _GREET | set(_PERIOD) | _FILLER | {"7", "30"}
        if len(toks) > 4 or (words - known):
            return None
        if not (pend or stat or status or help_ or greet):      # "bugun", "7 kun" kabi yolg'iz davr so'zi — oddiy suhbat bo'lishi mumkin
            return None
    if stat:
        return Intent(ANALYTICS, period or "today")
    if pend:
        return Intent(PENDING)
    if period and not (status or help_):
        return Intent(ANALYTICS, period)
    if status:
        return Intent(STATUS)
    if help_:
        return Intent(HELP)
    if greet:
        return Intent(GREET)
    return Intent(UNKNOWN) if addressed else None


def greeting_only(text: str) -> bool:
    toks = tokens(text)
    return bool(toks) and not (set(toks) - _GREET - _FILLER) and bool(set(toks) & _GREET)


def explicit_stats(text: str) -> bool:
    """Statistika ANIQ so'raldimi ("statistika", "аналитика", "pending")? "oylik narxi qancha?" dagi "oylik" — statistika emas, savol."""
    w = set(tokens(text))
    return bool(w & (_ANALYTICS | _PENDING))


# ----------------------------------------------------------------------------------------------------------- matnlar
def _l(lang: str) -> str:
    return lang if lang in ("uz", "ru", "en") else "uz"


HELP_TEXT: Dict[str, str] = {
    "uz": ("ℹ️ <b>CORA — guruh yordamchisi</b>\n\n"
           "<b>Buyruqlar</b>\n"
           "⏳ /pending — kutilayotgan lidlar (raqamni bossangiz karta ochiladi)\n"
           "📊 /analytics — statistika (bugun · 7 kun · 30 kun · hammasi)\n"
           "🤖 /status — bot holati\n"
           "🔔 /settings — bildirishnomalar (faqat menejer)\n"
           "🧵 /topic — mavzular (faqat menejer)\n\n"
           "<b>Gaplashish</b>\n"
           "Menga {mention} deb yozing yoki mening xabarimga <b>reply</b> qiling: «kutilayotganlar», «statistika bugun», «7 kun», «#12» (lid kartasi), "
           "«holat», «yordam».\n"
           "Qisqa so'zlar (<i>pending · statistika · holat · yordam · salom</i>) mention'siz ham ishlaydi — men guruhdagi xabarlarni ko'rsam.\n"
           "❓ <b>BITO bo'yicha savol</b>: <code>/ask narxi qancha?</code> yoki «{mention} oflayn ishlaydimi?» — tasdiqlangan bilim bazasidan javob beraman.\n\n"
           "<b>Mijoz bilan ishlash</b>\n"
           "Kartaga yoki mijoz xabariga <b>reply</b> qiling — matn, rasm, fayl, ovozli xabar mijozga boradi, bot to'xtaydi. "
           "📞 «Bog'lanildi» → mijozdan 1–5 baho so'raladi."),
    "ru": ("ℹ️ <b>CORA — помощник группы</b>\n\n"
           "<b>Команды</b>\n"
           "⏳ /pending — ожидающие лиды (нажмите номер — откроется карточка)\n"
           "📊 /analytics — статистика (сегодня · 7 дней · 30 дней · всё)\n"
           "🤖 /status — состояние бота\n"
           "🔔 /settings — уведомления (только менеджер)\n"
           "🧵 /topic — темы (только менеджер)\n\n"
           "<b>Общение</b>\n"
           "Напишите мне {mention} или ответьте (<b>reply</b>) на моё сообщение: «ожидающие», «статистика сегодня», «7 дней», «#12» (карточка лида), "
           "«статус», «помощь».\n"
           "Короткие слова (<i>pending · статистика · статус · помощь · привет</i>) работают и без упоминания — если я вижу сообщения группы.\n"
           "❓ <b>Вопрос по BITO</b>: <code>/ask сколько стоит?</code> или «{mention} работает без интернета?» — отвечу из проверенной базы знаний.\n\n"
           "<b>Работа с клиентом</b>\n"
           "Ответьте (<b>reply</b>) на карточку или сообщение клиента — текст, фото, файл, голосовое уйдут клиенту, бот замолчит. "
           "📞 «Связались» → клиента попросят оценить сервис 1–5."),
    "en": ("ℹ️ <b>CORA — group assistant</b>\n\n"
           "<b>Commands</b>\n"
           "⏳ /pending — pending leads (tap a number to jump to the card)\n"
           "📊 /analytics — statistics (today · 7 days · 30 days · all)\n"
           "🤖 /status — bot status\n"
           "🔔 /settings — notifications (manager only)\n"
           "🧵 /topic — topics (manager only)\n\n"
           "<b>Chatting</b>\n"
           "Write {mention} or <b>reply</b> to my message: “pending”, “stats today”, “7 days”, “#12” (lead card), “status”, “help”.\n"
           "Short words (<i>pending · stats · status · help · hi</i>) also work without a mention — when I can see the group's messages.\n"
           "❓ <b>BITO questions</b>: <code>/ask how much does it cost?</code> or “{mention} does it work offline?” — I answer from the verified knowledge base.\n\n"
           "<b>Working with a client</b>\n"
           "<b>Reply</b> to a card or a client message — text, photo, file or voice goes to the client and the bot steps aside. "
           "📞 “Contacted” → the client is asked to rate the service 1–5."),
}

GREET_TEXT: Dict[str, str] = {
    "uz": "Salom{name}! 👋 Men CORA — BITO Tajikistan sotuv yordamchisi. Nima kerak?",
    "ru": "Привет{name}! 👋 Я CORA — помощник по продажам BITO Tajikistan. Что нужно?",
    "en": "Hi{name}! 👋 I'm CORA, the BITO Tajikistan sales assistant. What do you need?",
}
UNKNOWN_TEXT: Dict[str, str] = {
    "uz": "🙈 Tushunmadim. Quyidagilardan birini tanlang yoki /help deb yozing:",
    "ru": "🙈 Не понял. Выберите ниже или напишите /help:",
    "en": "🙈 I didn't get that. Pick one below or send /help:",
}
LEAD_NOT_FOUND: Dict[str, str] = {
    "uz": "🤷 #{n} raqamli lid topilmadi.", "ru": "🤷 Лид #{n} не найден.", "en": "🤷 Lead #{n} not found.",
}
MANAGER_ONLY: Dict[str, str] = {
    "uz": "🔒 Bu amal faqat menejer uchun.", "ru": "🔒 Это действие только для менеджера.", "en": "🔒 This action is for the manager only.",
}
CONNECTED: Dict[str, str] = {
    "uz": "Bu guruh Support guruhi sifatida ulangan. /help — nimalar qila olishim.",
    "ru": "Эта группа подключена как Support-группа. /help — что я умею.",
    "en": "This group is connected as the Support group. /help — what I can do.",
}
NOT_CONNECTED: Dict[str, str] = {
    "uz": ("👋 Men CORA. Bu guruh hali <b>Support guruhi</b> sifatida ulanmagan.\n"
           "Ulash: <b>menejer akkauntidan</b> shu yerda <b>/start</b> yozing (yoki menejer meni guruhga qayta qo'shsin). "
           "Boshqa akkauntdan yozilgan /start ulamaydi — bu xavfsizlik uchun."),
    "ru": ("👋 Я CORA. Эта группа ещё не подключена как <b>Support-группа</b>.\n"
           "Подключить: напишите <b>/start</b> здесь с <b>аккаунта менеджера</b> (или пусть менеджер добавит меня в группу заново). "
           "/start с другого аккаунта не подключает — это защита."),
    "en": ("👋 I'm CORA. This group isn't connected as the <b>Support group</b> yet.\n"
           "To connect: send <b>/start</b> here from the <b>manager account</b> (or have the manager re-add me). "
           "/start from any other account does not connect it — that's a safeguard."),
}
VIS_LIMITED: Dict[str, str] = {
    "uz": ("🔒 Hozir men faqat /buyruqlar, mention va menga reply'larni ko'ra olaman. Guruhdagi hamma xabarni ko'rishim uchun meni guruh "
           "<b>admini</b> qiling (yoki @BotFather → /setprivacy → Disable, so'ng meni guruhga qayta qo'shing)."),
    "ru": ("🔒 Сейчас я вижу только /команды, упоминания и ответы на мои сообщения. Чтобы видеть все сообщения группы, сделайте меня "
           "<b>админом</b> (или @BotFather → /setprivacy → Disable и добавьте меня в группу заново)."),
    "en": ("🔒 Right now I only see /commands, mentions and replies to me. To see every message in the group make me a group "
           "<b>admin</b> (or @BotFather → /setprivacy → Disable, then re-add me)."),
}
VIS_FULL: Dict[str, str] = {
    "uz": "🔓 Guruhdagi hamma xabarni ko'ra olaman.", "ru": "🔓 Я вижу все сообщения группы.", "en": "🔓 I can see every message in the group.",
}
ADMIN_THANKS: Dict[str, str] = {
    "uz": "🔓 Rahmat! Endi guruhdagi xabarlarni ko'ra olaman — «pending», «statistika», «holat», «yordam» kabi so'zlarga mention'siz ham javob beraman.",
    "ru": "🔓 Спасибо! Теперь я вижу сообщения группы — на «pending», «статистика», «статус», «помощь» отвечаю и без упоминания.",
    "en": "🔓 Thanks! I can now see the group's messages — I answer “pending”, “stats”, “status”, “help” even without a mention.",
}
QA_GROUP_JOINED: Dict[str, str] = {
    "uz": "ℹ️ «{title}» guruhiga qo'shildim — u yerda BITO savollariga javob beraman. Support guruhi o'zgarmadi (lid kartalari u yerga tushmaydi). "
          "Shu guruhni Support guruhi qilish kerak bo'lsa — o'sha guruhda /support yozing.",
    "ru": "ℹ️ Меня добавили в группу «{title}» — там я отвечаю на вопросы о BITO. Support-группа не изменилась (карточки лидов туда не попадают). "
          "Чтобы сделать её Support-группой — напишите там /support.",
    "en": "ℹ️ I was added to “{title}” — I answer BITO questions there. The Support group is unchanged (lead cards don't go there). "
          "To make it the Support group, send /support in that group.",
}
QA_GROUP_MANAGER_HINT: Dict[str, str] = {
    "uz": "ℹ️ Bu guruh savol-javob rejimida (Support guruhi — boshqa). Shu guruhni Support guruhi qilish: /support",
    "ru": "ℹ️ Эта группа в режиме вопросов-ответов (Support-группа — другая). Сделать её Support-группой: /support",
    "en": "ℹ️ This group is in Q&amp;A mode (the Support group is another one). To make it the Support group: /support",
}
GAPS_TITLE: Dict[str, str] = {"uz": "❓ <b>Javobsiz savollar</b> ({n})", "ru": "❓ <b>Вопросы без ответа</b> ({n})", "en": "❓ <b>Unanswered questions</b> ({n})"}
GAPS_EMPTY: Dict[str, str] = {
    "uz": "✅ Javobsiz savol yo'q — hamma savolga bazadan javob topildi.", "ru": "✅ Вопросов без ответа нет.", "en": "✅ No unanswered questions.",
}
GAPS_DIGEST: Dict[str, str] = {
    "uz": "❓ Bot javob topa olmagan savollar: <b>{n}</b> — /gaps (javob o'rgatsangiz, keyingi safar o'zi javob beradi)",
    "ru": "❓ Вопросов, на которые бот не нашёл ответ: <b>{n}</b> — /gaps (научите — в следующий раз ответит сам)",
    "en": "❓ Questions the bot could not answer: <b>{n}</b> — /gaps (teach it and it will answer next time)",
}
GAP_SRC: Dict[str, Dict[str, str]] = {
    "uz": {"private": "shaxsiy", "group": "guruh", "staff": "xodimlar"}, "ru": {"private": "личка", "group": "группа", "staff": "сотрудники"},
    "en": {"private": "private", "group": "group", "staff": "staff"},
}
TEACH_OK: Dict[str, str] = {
    "uz": "✅ O'rgandim (L{id}): «{q}». Endi shunga o'xshash savollarga shu javobni beraman. O'chirish: <code>/forget {id}</code>",
    "ru": "✅ Запомнил (L{id}): «{q}». Теперь на похожие вопросы отвечу так. Удалить: <code>/forget {id}</code>",
    "en": "✅ Learned (L{id}): “{q}”. I'll give this answer to similar questions. Remove: <code>/forget {id}</code>",
}
TEACH_BAD: Dict[str, str] = {
    "uz": "✍️ Format: <code>/teach 12 javob matni</code> (12 — /gaps dagi raqam) yoki <code>/teach savol => javob</code>",
    "ru": "✍️ Формат: <code>/teach 12 текст ответа</code> (12 — номер из /gaps) или <code>/teach вопрос => ответ</code>",
    "en": "✍️ Format: <code>/teach 12 answer text</code> (12 — the number from /gaps) or <code>/teach question => answer</code>",
}
SKIP_OK: Dict[str, str] = {"uz": "👌 #{id} e'tiborsiz qoldirildi.", "ru": "👌 #{id} пропущен.", "en": "👌 #{id} skipped."}
NOT_FOUND: Dict[str, str] = {"uz": "🤷 #{id} topilmadi.", "ru": "🤷 #{id} не найден.", "en": "🤷 #{id} not found."}
LEARNED_TITLE: Dict[str, str] = {"uz": "📚 <b>O'rgatilgan javoblar</b> ({n})", "ru": "📚 <b>Обученные ответы</b> ({n})", "en": "📚 <b>Taught answers</b> ({n})"}
LEARNED_EMPTY: Dict[str, str] = {
    "uz": "📚 Hali o'rgatilgan javob yo'q. /gaps — javobsiz savollar.", "ru": "📚 Обученных ответов пока нет. /gaps — вопросы без ответа.",
    "en": "📚 No taught answers yet. /gaps — unanswered questions.",
}
FORGET_OK: Dict[str, str] = {"uz": "🗑 L{id} o'chirildi.", "ru": "🗑 L{id} удалён.", "en": "🗑 L{id} removed."}
BTN: Dict[str, Dict[str, str]] = {
    "uz": {"today": "📊 Bugun", "pending": "⏳ Kutilayotganlar"},
    "ru": {"today": "📊 Сегодня", "pending": "⏳ Ожидающие"},
    "en": {"today": "📊 Today", "pending": "⏳ Pending"},
}


def mention(username: str) -> str:
    return f"@{username}" if username else "@bot"


def help_text(lang: str, username: str = "") -> str:
    return HELP_TEXT[_l(lang)].replace("{mention}", mention(username))


def pick(table: Dict[str, str], lang: str) -> str:
    return table[_l(lang)]


STATUS_LABELS: Dict[str, Dict[str, str]] = {
    "uz": {"title": "🤖 <b>CORA holati</b>", "mode": "Rejim", "llm": "🧠 Jarvis (Claude) + shablon zaxira", "tpl": "🧩 Shablon rejimi (ANTHROPIC_API_KEY yo'q)",
           "today": "Bugungi hisobotlar", "pending": "⏳ Kutilmoqda"},
    "ru": {"title": "🤖 <b>Состояние CORA</b>", "mode": "Режим", "llm": "🧠 Jarvis (Claude) + шаблонный резерв", "tpl": "🧩 Шаблонный режим (нет ANTHROPIC_API_KEY)",
           "today": "Отчётов сегодня", "pending": "⏳ Ожидают"},
    "en": {"title": "🤖 <b>CORA status</b>", "mode": "Mode", "llm": "🧠 Jarvis (Claude) + template fallback", "tpl": "🧩 Template mode (no ANTHROPIC_API_KEY)",
           "today": "Reports today", "pending": "⏳ Pending"},
}


def status_text(lang: str, llm: bool, n_today: int, tiers: Dict[str, int], pending: int, visible: Optional[bool]) -> str:
    lb = STATUS_LABELS[_l(lang)]
    lines = [lb["title"], f"{lb['mode']}: {lb['llm'] if llm else lb['tpl']}",
             f"{lb['today']}: {n_today} (A:{tiers.get('A', 0)} B:{tiers.get('B', 0)} C:{tiers.get('C', 0)}) · {lb['pending']}: {pending}"]
    if visible is True:
        lines.append(pick(VIS_FULL, lang))
    elif visible is False:
        lines.append(pick(VIS_LIMITED, lang))
    return "\n".join(lines)
