"""Botning Telegram profili: tavsif, qisqa tavsif va buyruqlar menyusi. Har ishga tushganda yangilanadi (idempotent).

BOSHLANISH TILI: Tojikiston bozori uchun tavsif (bot ochilganda "Start" dan oldin ko'rinadigan matn) HAR DOIM tojik + rus tilida.
Mijozning Telegram interfeysi inglizcha/o'zbekcha bo'lsa ham shu matn chiqadi (inglizcha/o'zbekcha matn faqat /start dagi til tugmasi bilan tanlanadi).
Faqat ruscha interfeysda — ruscha, tojikcha interfeysda ("tg") — tojikcha.
"""
from __future__ import annotations

import logging
from typing import Dict, List, Optional, Tuple

from telegram import BotCommand, BotCommandScopeAllGroupChats, BotCommandScopeChat
from telegram.error import TelegramError

log = logging.getLogger("cora.profile")

_TJ = ("CORA — ёрдамчии рақамии BITO дар Тоҷикистон. Дар 3 дақиқа тиҷорати шуморо таҳлил мекунам ва мегӯям, ки дар куҷо пул гум мешавад 💸 «Start»-ро пахш кунед.")
_RU = ("CORA — цифровой консультант BITO в Таджикистане. За 3 минуты проанализирую ваш бизнес и покажу, где вы теряете деньги 💸 Нажмите «Старт».")
_BI = _TJ + "\n\n" + _RU                                                    # тоҷикӣ + русский
_SHORT_TJ = "Аудити AI-и тиҷорати шумо аз BITO — дар 3 дақиқа"
_SHORT_RU = "AI-аудит вашего бизнеса от BITO — за 3 минуты"
_SHORT_BI = "AI-аудит · Аудити AI — BITO · 3 дақиқа / минуты"               # Telegram: ko'pi bilan 120 belgi

DESC: Dict[Optional[str], Tuple[str, str]] = {
    None: (_BI, _SHORT_BI),
    "ru": (_RU, _SHORT_RU),
    "tg": (_TJ, _SHORT_TJ),
    "uz": (_BI, _SHORT_BI),        # o'zbek/ingliz interfeysi ham tojik+rus ko'radi (til tugmasi bilan o'zgartiriladi)
    "en": (_BI, _SHORT_BI),
}

_CM_TJ = [("start", "Оғози аудит"), ("ask", "Савол дар бораи BITO"), ("muammo", "Мушкилот фиристодан"), ("operator", "Даъвати оператор"), ("help", "Кӯмак"), ("delete", "Нест кардани маълумотам")]
_CM_RU = [("start", "Начать аудит"), ("ask", "Вопрос о BITO"), ("muammo", "Сообщить о проблеме"), ("operator", "Позвать оператора"), ("help", "Помощь"), ("delete", "Удалить мои данные")]
_CM_BI = [("start", "Оғоз · Начать"), ("ask", "Савол · Вопрос о BITO"), ("muammo", "Мушкилот · Проблема"), ("operator", "Оператор"), ("help", "Кӯмак · Помощь"),
          ("delete", "Нест кардан · Удалить данные")]
CMDS: Dict[Optional[str], List[Tuple[str, str]]] = {None: _CM_BI, "ru": _CM_RU, "tg": _CM_TJ, "uz": _CM_BI, "en": _CM_BI}

# Har qanday guruhda "/" bosilganda (xodimlar guruhlarida o'z menyusi ustun turadi): savol berish va yordam
_GR_TJ = [("ask", "Савол дар бораи BITO"), ("help", "Чӣ тавр савол диҳам")]
_GR_RU = [("ask", "Вопрос о BITO"), ("help", "Как задать вопрос")]
_GR_BI = [("ask", "Савол · Вопрос о BITO"), ("help", "Кӯмак · Помощь")]
GROUP_CMDS: Dict[Optional[str], List[Tuple[str, str]]] = {None: _GR_BI, "ru": _GR_RU, "tg": _GR_TJ, "uz": _GR_BI, "en": _GR_BI}

# Menejer chatida (faqat o'sha chat uchun) ko'rinadigan buyruqlar — menejer tili: o'zbekcha
MANAGER_CMDS: List[Tuple[str, str]] = [
    ("analytics", "📊 Analitika (bugun · 7 kun · 30 kun · hammasi)"), ("pending", "⏳ Kutilayotgan lidlar"),
    ("settings", "🔔 Bildirishnomalar (qaysi lid ovoz bilan kelsin)"), ("status", "🤖 To'liq holat: xodimlar, savollar, baholar"), ("start", "🧪 Botni mijoz sifatida sinash"),
    ("xabar", "📢 Hamma mijozlarga xabar yuborish"), ("gaps", "❓ Bot javob topa olmagan savollar (o'rgatish: /teach)"), ("learned", "📚 O'rgatilgan javoblar"),
]


# Support guruhida (faqat o'sha guruh uchun) ko'rinadigan buyruqlar
SUPPORT_CMDS: List[Tuple[str, str]] = [
    ("pending", "⏳ Kutilayotgan lidlar"), ("analytics", "📊 Analitika (bugun · 7 kun · 30 kun · hammasi)"), ("status", "🤖 Bot holati"),
    ("ask", "❓ BITO bo'yicha savol"), ("help", "ℹ️ Yordam: nimalar qila olaman"), ("settings", "🔔 Bildirishnomalar (faqat menejer)"),
    ("topic", "🧵 Mavzular (faqat menejer)"),
]


async def setup_bot_profile(bot) -> int:
    """Muvaffaqiyatli chaqiruvlar soni. Xato bo'lsa ham bot ishlashda davom etadi."""
    ok = 0
    for lang in DESC:
        kw = {"language_code": lang} if lang else {}
        for call, args in ((bot.set_my_description, (DESC[lang][0],)), (bot.set_my_short_description, (DESC[lang][1],)),
                           (bot.set_my_commands, ([BotCommand(c, d) for c, d in CMDS[lang]],))):
            try:
                await call(*args, **kw)
                ok += 1
            except TelegramError as e:
                log.warning("bot profili (%s) yangilanmadi: %s", lang or "default", type(e).__name__)
        try:                                                   # guruhlar uchun alohida menyu: /ask, /help
            await bot.set_my_commands([BotCommand(c, d) for c, d in GROUP_CMDS[lang]], scope=BotCommandScopeAllGroupChats(), **kw)
            ok += 1
        except TelegramError as e:
            log.warning("guruh menyusi (%s) yangilanmadi: %s", lang or "default", type(e).__name__)
    return ok


async def setup_manager_menu(bot, chat_id: int) -> bool:
    """Menejer chati uchun alohida buyruqlar menyusi (analytics/pending/settings...). Xato bo'lsa — jim."""
    try:
        await bot.set_my_commands([BotCommand(c, d) for c, d in MANAGER_CMDS], scope=BotCommandScopeChat(chat_id))
        return True
    except TelegramError as e:
        log.warning("menejer menyusi o'rnatilmadi: %s", type(e).__name__)
        return False


async def setup_support_menu(bot, chat_id: int) -> bool:
    """Support guruhi uchun alohida buyruqlar menyusi ('/' bosilganda ko'rinadi). Xato bo'lsa — jim."""
    try:
        await bot.set_my_commands([BotCommand(c, d) for c, d in SUPPORT_CMDS], scope=BotCommandScopeChat(chat_id))
        return True
    except TelegramError as e:
        log.warning("support guruhi menyusi o'rnatilmadi: %s", type(e).__name__)
        return False
