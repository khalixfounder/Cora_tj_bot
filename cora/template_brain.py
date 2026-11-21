"""Shablon rejimi (Claude'siz): tugmali, 4 tilli, deterministik audit-suhbat.

Qachon ishlaydi:
  * ANTHROPIC_API_KEY berilmagan (CORA_MODE=auto) yoki CORA_MODE=template;
  * Claude vaqtincha ishlamasa / token byudjeti tugasa — Brain shu sinfga o'tadi (TZ: "LLM ishlamasa — shablon-javob"),
    suhbat to'xtamaydi va allaqachon yig'ilgan javoblar qayta so'ralmaydi.
Hisob-kitob (yo'qotish) mijozning o'z raqamidan, faqat kalkulyator orqali. Narx/ROI/va'da YO'Q (admin tasdiqlamagan).
Tojik matnlarini ona tili muharriri tekshirishi kerak (README).
"""
from __future__ import annotations

import re
import time
import unicodedata
from typing import Any, Dict, List, Optional, Tuple

from . import calculator, money, scoring
from .brain import Reply, derive_state
from .config import Settings
from .i18n import LANGS, T as _I18N, detect, tr
from .knowledge import BUDGET_QUESTION, PAINS, AdminKB
from .secure import clean_field, clean_text, normalize_phone
from .store import Store


def L(uz: str, ru: str, tj: str, en: str) -> Dict[str, str]:
    return {"uz": uz, "ru": ru, "tj": tj, "en": en}


def SOM(amount: str) -> Dict[str, str]:
    """Somoni summasi: valyuta so'zi OLDIDA (tilga qarab): 'Somoni 500–2 000' / 'Сомони …' / 'Сомонӣ …'."""
    return {lg: f"{money.somoni_word(lg)} {amount}" for lg in ("uz", "ru", "tj", "en")}


def USD(label: str) -> Dict[str, str]:
    """Dollar summasi (belgi allaqachon oldida: '$500–1 500') — hamma tilda bir xil."""
    return {lg: label for lg in ("uz", "ru", "tj", "en")}


FLOW = ["name", "sector", "city", "size", "system", "pains", "loss", "goal", "goal_confirm",
        "urgency", "budget", "decision", "phone", "demo"]
MULTI = {"pains", "goal"}

# --------------------------------------------------------------------------- #
# Savollar matni
# --------------------------------------------------------------------------- #
ASK: Dict[str, Dict[str, str]] = {
    "name": L("👋 Boshladik! Ismingizni bilsam bo'ladimi? (Siz bilan shaxsiy muloqot qilaman)",
              "👋 Начнём! Как вас зовут? (Буду обращаться к вам по имени)",
              "👋 Оғоз мекунем! Номатонро гӯед? (Ман бо шумо шахсан муроҷиат мекунам)",
              "👋 Let's begin! What's your name? (I'll address you personally)"),
    "sector": L("👋 Salom, {name}! 🏪 Qaysi sohada ishlaysiz?", "👋 Здравствуйте, {name}! 🏪 В какой сфере вы работаете?",
                "👋 Салом, {name}! 🏪 Дар кадом соҳа кор мекунед?", "👋 Hello, {name}! 🏪 Which industry are you in?"),     # ism olingach — ism bilan salomlashuv
    "city": L("📍 Qaysi shaharda?", "📍 В каком городе?", "📍 Дар кадом шаҳр?", "📍 Which city?"),
    "size": L("🏬 Biznesingiz hajmi qanday? (filial va xodimlar soni)", "🏬 Каков размер вашего бизнеса? (филиалы и сотрудники)",
              "🏬 Ҳаҷми тиҷорати шумо чӣ гуна аст? (шумораи филиал ва кормандон)", "🏬 How big is your business? (branches and staff)"),
    "system": L("💾 Hozir hisob-kitobni nimada yuritasiz?", "💾 В чём вы сейчас ведёте учёт?",
                "💾 Ҳоло ҳисобу китобро дар чӣ мебаред?", "💾 What do you keep your accounts in now?"),
    "pains": L("⚠️ Eng katta bosh og'riq nima? Bir nechtasini tanlang va «Tayyor» ni bosing 👇",
               "⚠️ Что болит больше всего? Выберите несколько и нажмите «Готово» 👇",
               "⚠️ Мушкили асосии шумо чист? Якчандтоашро интихоб кунед ва «Тайёр»-ро пахш намоед 👇",
               "⚠️ What hurts most? Pick several and press “Done” 👇"),
    "loss": L("💰 Shu muammolar oyiga taxminan qancha zarar keltiradi? (Somoni)",
              "💰 Сколько, примерно, эти проблемы стоят вам в месяц? (Сомони)",
              "💰 Ин мушкилот дар як моҳ тақрибан чӣ қадар зиён меоранд? (Сомонӣ)",
              "💰 Roughly how much do these problems cost you per month? (Somoni)"),
    "goal": L("🎯 6 oydan keyin biznesingizda nima o'zgargan bo'lishini istaysiz? Bir nechtasini tanlang 👇",
              "🎯 Что должно измениться в вашем бизнесе через 6 месяцев? Выберите несколько 👇",
              "🎯 Баъд аз 6 моҳ дар тиҷорати шумо чӣ бояд тағйир ёбад? Якчандто интихоб кунед 👇",
              "🎯 What should be different in your business in 6 months? Pick several 👇"),
    "goal_confirm": L("✅ Demak, siz: {goals} — to'g'rimi?", "✅ Итак, вы хотите: {goals} — верно?",
                      "✅ Пас, шумо мехоҳед: {goals} — дуруст аст?", "✅ So you want: {goals} — is that right?"),
    "urgency": L("⏱ Bu natija qachongacha kerak?", "⏱ К какому сроку нужен результат?",
                 "⏱ Ин натиҷа то кай лозим аст?", "⏱ When do you need this result by?"),
    "decision": L("🤝 Qarorni kim qabul qiladi?", "🤝 Кто принимает решение?", "🤝 Қарорро кӣ қабул мекунад?", "🤝 Who makes the decision?"),
    "phone": L("📱 Mutaxassis demo uchun bog'lanishi uchun raqamingizni yuboring 👇",
               "📱 Отправьте номер, чтобы специалист связался с вами по демо 👇",
               "📱 Рақаматонро фиристед, то мутахассис барои намоиш бо шумо тамос гирад 👇",
               "📱 Share your number so a specialist can arrange the demo 👇"),
    "demo": L("📅 Demo uchrashuv uchun qaysi vaqt qulay?", "📅 Когда вам удобно провести демо-встречу?",
              "📅 Барои вохӯрии намоишӣ кадом вақт қулай аст?", "📅 When is a good time for the demo meeting?"),
}
MSG: Dict[str, Dict[str, str]] = {
    "insight": L("💡 Hisoblab chiqdim: bu yiliga taxminan <b>Somoni {annual}</b>. Aynan shu yerda BITO nazorat va hisobni tartibga soladi.",
                 "💡 Посчитал: это примерно <b>Сомони {annual}</b> в год. Именно здесь BITO наводит порядок в учёте и контроле.",
                 "💡 Ҳисоб кардам: ин тақрибан <b>Сомонӣ {annual}</b> дар як сол аст. Маҳз дар ҳамин ҷо BITO назорат ва ҳисобро ба низом меорад.",
                 "💡 I did the math: that's roughly <b>Somoni {annual}</b> a year. This is exactly where BITO brings order to control and accounting."),
    "audit_head": L("📊 Mini-audit natijasi:", "📊 Результат мини-аудита:", "📊 Натиҷаи мини-аудит:", "📊 Mini-audit result:"),
    "exact_budget": L("✍️ Summani dollarda yozing ($500–15 000 oralig'ida), masalan: $2500",
                      "✍️ Напишите сумму в долларах ($500–15 000), например: $2500",
                      "✍️ Маблағро бо доллар нависед ($500–15 000), масалан: $2500",
                      "✍️ Type the amount in USD ($500–15 000), e.g. $2500"),
    "phone_retry": L("🙏 Telefon raqami majburiy — mutaxassis siz bilan shu raqam orqali bog'lanadi. Pastdagi tugma orqali yuboring yoki +992… ko'rinishida yozing.",
                     "🙏 Номер телефона обязателен — специалист свяжется с вами по нему. Отправьте номер кнопкой ниже или напишите в формате +992….",
                     "🙏 Рақами телефон ҳатмист — мутахассис бо шумо тавассути ҳамин рақам тамос мегирад. Онро бо тугмаи поён фиристед ё ба шакли +992… нависед.",
                     "🙏 A phone number is required — the specialist will contact you on it. Share it with the button below or type it as +992…."),
    "unclear": L("🙏 Kechirasiz, tushunmadim. Iltimos, tugmalardan birini tanlang.", "🙏 Простите, не понял. Пожалуйста, выберите одну из кнопок.",
                 "🙏 Бубахшед, нафаҳмидам. Лутфан, яке аз тугмаҳоро интихоб кунед.", "🙏 Sorry, I didn't catch that. Please pick one of the buttons."),
    "done": L("✅ Rahmat, {name}! Auditni yakunladim. Mutaxassisimiz tez orada siz bilan bog'lanadi 🤝\n📎 Bepul PDF-auditni hozir yuboraman.",
              "✅ Спасибо, {name}! Аудит завершён. Наш специалист скоро свяжется с вами 🤝\n📎 Сейчас пришлю бесплатный PDF-аудит.",
              "✅ Ташаккур, {name}! Аудит анҷом ёфт. Мутахассисамон ба зудӣ бо шумо тамос мегирад 🤝\n📎 ПДФ-аудити ройгонро ҳоло мефиристам.",
              "✅ Thank you, {name}! The audit is complete. Our specialist will contact you shortly 🤝\n📎 Sending your free PDF audit now."),
    "again": L("✅ Auditingiz yakunlangan. Mutaxassisimiz tez orada bog'lanadi. Savol bo'lsa «operator» deb yozing 🙂",
               "✅ Ваш аудит завершён. Специалист скоро свяжется. Если есть вопросы — напишите «оператор» 🙂",
               "✅ Аудити шумо анҷом ёфтааст. Мутахассис ба зудӣ тамос мегирад. Агар савол бошад — «оператор» нависед 🙂",
               "✅ Your audit is complete. A specialist will be in touch. Type “operator” if you have questions 🙂"),
}

# --------------------------------------------------------------------------- #
# Tugmalar: (kalit, {til: matn})
# --------------------------------------------------------------------------- #
OPT: Dict[str, List[Tuple[str, Dict[str, str]]]] = {
    "sector": [
        ("grocery", L("🛒 Oziq-ovqat / market", "🛒 Продукты / магазин", "🛒 Хӯрокворӣ / мағоза", "🛒 Grocery / shop")),
        ("construction", L("🧱 Qurilish mollari", "🧱 Стройматериалы", "🧱 Маводи сохтмон", "🧱 Building materials")),
        ("pharmacy", L("💊 Apteka", "💊 Аптека", "💊 Дорухона", "💊 Pharmacy")),
        ("clothing", L("👗 Kiyim-poyabzal", "👗 Одежда / обувь", "👗 Либос / пойафзол", "👗 Clothing / shoes")),
        ("distributor", L("🚚 Ulgurji / distribyutor", "🚚 Опт / дистрибуция", "🚚 Яклухт / дистрибютор", "🚚 Wholesale / distribution")),
        ("production", L("🏭 Ishlab chiqarish", "🏭 Производство", "🏭 Истеҳсолот", "🏭 Production")),
        ("horeca", L("🍽 Kafe / restoran", "🍽 Кафе / ресторан", "🍽 Қаҳвахона / тарабхона", "🍽 Cafe / restaurant")),
        ("service", L("🔧 Xizmat ko'rsatish", "🔧 Услуги", "🔧 Хизматрасонӣ", "🔧 Services")),
        ("other", L("➕ Boshqa", "➕ Другое", "➕ Дигар", "➕ Other")),
    ],
    "size": [
        ("small", L("🏪 1 filial · 1–3 xodim", "🏪 1 филиал · 1–3 сотр.", "🏪 1 филиал · 1–3 корманд", "🏪 1 branch · 1–3 staff")),
        ("medium", L("🏬 2–3 filial · 4–10 xodim", "🏬 2–3 филиала · 4–10 сотр.", "🏬 2–3 филиал · 4–10 корманд", "🏬 2–3 branches · 4–10 staff")),
        ("large", L("🏢 4+ filial · 11–30 xodim", "🏢 4+ филиалов · 11–30 сотр.", "🏢 4+ филиал · 11–30 корманд", "🏢 4+ branches · 11–30 staff")),
        ("xl", L("🏭 5+ filial · 31+ xodim", "🏭 5+ филиалов · 31+ сотр.", "🏭 5+ филиал · 31+ корманд", "🏭 5+ branches · 31+ staff")),
    ],
    "system": [
        ("notebook", L("📒 Daftar", "📒 Тетрадь", "📒 Дафтар", "📒 Notebook")),
        ("excel", L("📗 Excel", "📗 Excel", "📗 Excel", "📗 Excel")),
        ("1c", L("🧮 1C", "🧮 1С", "🧮 1C", "🧮 1C")),
        ("other_software", L("💻 Boshqa dastur", "💻 Другая программа", "💻 Барномаи дигар", "💻 Other software")),
        ("nothing", L("❌ Hech narsa", "❌ Ничего", "❌ Ҳеҷ чиз", "❌ Nothing")),
    ],
    "loss": [
        ("lt500", SOM("< 500")),
        ("500_2000", SOM("500–2 000")),
        ("2000_5000", SOM("2 000–5 000")),
        ("5000p", SOM("5 000+")),
        ("unknown", L("🤷 Bilmayman", "🤷 Не знаю", "🤷 Намедонам", "🤷 Not sure")),
    ],
    "goal": [
        ("phone", L("📱 Biznesni telefondan nazorat qilish", "📱 Контроль бизнеса с телефона", "📱 Назорати тиҷорат аз телефон", "📱 Run the business from my phone")),
        ("theft", L("🛡 O'g'irlikni to'xtatish", "🛡 Остановить воровство", "🛡 Бозмондани дуздӣ", "🛡 Stop theft")),
        ("profit", L("💰 Real foydani bilish", "💰 Знать реальную прибыль", "💰 Донистани фоидаи воқеӣ", "💰 Know my real profit")),
        ("branch", L("🏬 Yangi filial ochish", "🏬 Открыть новый филиал", "🏬 Кушодани филиали нав", "🏬 Open a new branch")),
        ("kpi", L("📈 Xodimlarni KPI bilan boshqarish", "📈 Управлять сотрудниками по KPI", "📈 Идора кардани кормандон бо KPI", "📈 Manage staff by KPI")),
        ("online", L("🛒 Onlayn savdo", "🛒 Онлайн-продажи", "🛒 Фурӯши онлайн", "🛒 Online sales")),
        ("production", L("🏭 Ishlab chiqarishni tartibga solish", "🏭 Навести порядок в производстве", "🏭 Ба низом овардани истеҳсолот", "🏭 Organise production")),
        ("time", L("⏳ O'z vaqtimni bo'shatish", "⏳ Освободить своё время", "⏳ Озод кардани вақти худам", "⏳ Free up my own time")),
    ],
    "goal_confirm": [
        ("yes", L("✅ Ha, to'g'ri", "✅ Да, верно", "✅ Бале, дуруст", "✅ Yes, correct")),
        ("no", L("✏️ Yo'q, qayta tanlayman", "✏️ Нет, выберу заново", "✏️ Не, дубора интихоб мекунам", "✏️ No, I'll pick again")),
    ],
    "urgency": [
        ("this_month", L("🔥 Shu oy", "🔥 В этом месяце", "🔥 Ҳамин моҳ", "🔥 This month")),
        ("1_3_months", L("1–3 oy", "1–3 месяца", "1–3 моҳ", "1–3 months")),
        ("3_6_months", L("3–6 oy", "3–6 месяцев", "3–6 моҳ", "3–6 months")),
        ("just_curious", L("👀 Shunchaki qiziqaman", "👀 Просто интересуюсь", "👀 Танҳо шавқмандам", "👀 Just curious")),
    ],
    "budget": [
        ("500_1500", USD(money.budget_label("500_1500"))),
        ("1500_3000", USD(money.budget_label("1500_3000"))),
        ("3000_7000", USD(money.budget_label("3000_7000"))),
        ("7000_15000", USD(money.budget_label("7000_15000"))),
        ("exact", L("✍️ Aniq summani yozaman", "✍️ Напишу точную сумму", "✍️ Маблағи дақиқро менависам", "✍️ I'll type an exact amount")),
    ],
    "decision": [
        ("self", L("👤 O'zim", "👤 Я сам(а)", "👤 Худам", "👤 Me")),
        ("with_partner", L("👥 Sherigim bilan", "👥 С партнёром", "👥 Бо шарикам", "👥 With a partner")),
        ("management", L("🏢 Rahbariyat", "🏢 Руководство", "🏢 Роҳбарият", "🏢 Management")),
    ],
    "demo": [
        ("today", L("📅 Bugun", "📅 Сегодня", "📅 Имрӯз", "📅 Today")),
        ("tomorrow", L("📅 Ertaga", "📅 Завтра", "📅 Фардо", "📅 Tomorrow")),
        ("this_week", L("🗓 Shu hafta", "🗓 На этой неделе", "🗓 Ҳамин ҳафта", "🗓 This week")),
        ("callme", L("📞 Menejer o'zi qo'ng'iroq qilsin", "📞 Пусть менеджер позвонит сам", "📞 Мутахассис худаш занг занад", "📞 Let the manager call me")),
    ],
}
PAIN_ICON = {"stock_theft": "📦", "cash_control": "💵", "credit": "📒", "profit_unknown": "📊", "staff_control": "👥",
             "raw_material": "🏭", "branch_control": "🏬", "other": "➕"}
OPT["pains"] = [(k, {l: f"{PAIN_ICON[k]} {PAINS[k][l]}" for l in LANGS}) for k in PAINS]

SECTOR_WORDS = {
    "pharmacy": ("dorixona", "apteka", "аптек", "дорухона", "дорихона", "pharm"),
    "grocery": ("market", "do'kon", "dokon", "oziq", "бақол", "магазин", "продукт", "мағоза", "хӯрок", "grocery", "shop", "minimarket"),
    "construction": ("qurilish", "стройматериал", "сохтмон", "building", "construction", "стройка"),
    "clothing": ("kiyim", "poyabzal", "одежд", "обув", "либос", "пойафзол", "clothing", "shoes", "fashion"),
    "distributor": ("ulgurji", "дистриб", "яклухт", "distrib", "wholesale", "опт"),
    "production": ("ishlab", "производ", "истеҳсол", "production", "zavod", "завод", "цех", "mebel", "мебел", "non zavod", "tikuv"),
    "horeca": ("kafe", "restoran", "кафе", "ресторан", "қаҳва", "тарабхона", "cafe", "restaurant", "oshxona", "fastfud"),
    "service": ("xizmat", "услуг", "хизмат", "service", "avtoservis", "salon", "сервис"),
}
SIZE_VALUES = {"small": (1, 2), "medium": (2, 7), "large": (4, 20), "xl": (6, 40)}
LOSS_MID = {"lt500": (0, 500), "500_2000": (500, 2000), "2000_5000": (2000, 5000), "5000p": (5000, 10000)}
NUM_ICON = ["1️⃣", "2️⃣", "3️⃣"]


# --------------------------------------------------------------------------- #
# Tahlil yordamchilari
# --------------------------------------------------------------------------- #
def norm(s: Any) -> str:
    s = unicodedata.normalize("NFKC", str(s or "")).casefold()
    s = re.sub(r"[^\w\s$+]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def strip_icon(label: str) -> str:
    return re.sub(r"^[^\w$<+(]+", "", label).strip()


START_LABELS = {norm(v) for v in _I18N["btn_start"].values()}


def is_start_label(text: Any) -> bool:
    """«🚀 Boshlaymiz / Шурӯъ / Начнём / Let's start» tugmasi matni — bu suhbat javobi EMAS (ism/shahar bo'lib qolmasin)."""
    return norm(text) in START_LABELS


def match_option(text: str, options: List[Tuple[str, Dict[str, str]]], lang: str, allow_index: bool = False) -> Optional[str]:
    t = norm(text)
    if not t:
        return None
    if allow_index and t.isdigit() and 1 <= int(t) <= len(options):      # "2" = 2-tugma (summa so'raladigan joylarda o'chiq)
        return options[int(t) - 1][0]
    raw = re.sub(r"\s+", " ", str(text or "")).strip().casefold()
    for key, lab in options:                                   # raqamli yorliqlar: belgilari bilan AYNAN teng ("< 500" ≠ "500")
        if re.search(r"\d", lab[lang]) and any(raw == lab[l].casefold() for l in LANGS):
            return key
    for key, lab in options:                                   # aniq moslik (joriy til)
        if not re.search(r"\d", lab[lang]) and norm(lab[lang]) == t:
            return key
    for key, lab in options:                                   # mijoz tilni almashtirgan bo'lishi mumkin
        if not re.search(r"\d", lab[lang]) and any(norm(lab[l]) == t for l in LANGS):
            return key
    for key, lab in options:                                   # qisman moslik (raqamli yorliqlarda YO'Q: "1500" ≠ "500")
        n = norm(strip_icon(lab[lang]))
        if re.search(r"\d", n):
            continue
        if len(t) >= 3 and len(n) >= 3 and (t in n or n in t):
            return key
    return None


_NUM = re.compile(r"(\d{1,3}(?:[ \u00a0]\d{3})+|\d+)(?:[.,](\d+))?\s*(k|тыс|ming|ҳазор|хазор)?", re.I)


def parse_amount(text: str) -> Optional[float]:
    """Matndagi BIRINCHI son ("2000-5000" → 2000; "12 000 somoni" → 12000; "3k" → 3000; "1.500" → 1500)."""
    t = unicodedata.normalize("NFKC", str(text or "")).casefold()
    m = _NUM.search(t)
    if not m:
        return None
    whole, frac = re.sub(r"[ \u00a0]", "", m.group(1)), m.group(2)
    try:
        v = float(whole + frac) if frac and len(frac) == 3 else float(whole + ("." + frac if frac else ""))
    except ValueError:
        return None
    return v * 1000 if m.group(3) and v < 1000 else v


def budget_range_for(usd: float) -> str:
    return ("below_500" if usd < 500 else "500_1500" if usd < 1500 else "1500_3000" if usd < 3000
            else "3000_7000" if usd < 7000 else "7000_15000")


def split_multi(text: str) -> List[str]:
    return [p.strip() for p in re.split(r"[,;\n]+", text or "") if p.strip()]


class TemplateBrain:
    mode = "template"

    def __init__(self, settings: Settings, store: Store, kb: AdminKB):
        self.s, self.store, self.kb = settings, store, kb

    # -- holat tekshiruvlari -------------------------------------------------
    @staticmethod
    def _filled(step: str, slots: Dict[str, Any], ct: Dict[str, Any]) -> bool:
        if step in (slots.get("_skipped") or ()):                 # mijoz javob bera olmadi — qayta so'ralmaydi
            return True
        if step == "name":
            return bool(slots.get("name")) and not is_start_label(slots.get("name"))
        if step == "sector":
            return bool(slots.get("sector"))
        if step == "city":
            return bool(slots.get("city")) and not is_start_label(slots.get("city"))
        if step == "size":
            return slots.get("branches") is not None and slots.get("employees") is not None
        if step == "system":
            return bool(slots.get("current_system"))
        if step == "pains":
            return bool(slots.get("pains"))
        if step == "loss":
            return bool(slots.get("loss_month_high") or slots.get("loss_month_low") or slots.get("loss_pct") or slots.get("_loss_unknown"))
        if step == "goal":
            return bool(slots.get("goal_text"))
        if step == "goal_confirm":
            return slots.get("goal_confirmed") is True or not slots.get("goal_text")
        if step == "urgency":
            return bool(slots.get("urgency"))
        if step == "budget":
            return bool(slots.get("budget_range"))
        if step == "decision":
            return bool(slots.get("decision_maker"))
        if step == "phone":
            return bool(ct.get("phone"))                      # telefon MAJBURIY: raqamsiz audit tugamaydi
        if step == "demo":
            return bool(slots.get("demo_time"))
        return True

    def _next(self, slots: Dict[str, Any], ct: Dict[str, Any], after: Optional[str] = None) -> Optional[str]:
        start = FLOW.index(after) + 1 if after in FLOW else 0
        for st in FLOW[start:]:
            if not self._filled(st, slots, ct):
                return st
        return None

    # -- savol (Reply) yasash ----------------------------------------------
    def _prompt(self, step: str, lang: str, slots: Dict[str, Any], ct: Dict[str, Any], prefix: str = "") -> Reply:
        name = slots.get("name") or ct.get("name") or ""
        lines: List[str] = []
        if prefix:
            lines.append(prefix)
        buttons: List[str] = []
        multi = contact = False
        if step == "budget":
            lines.append("💵 " + BUDGET_QUESTION[lang])
        elif step == "goal_confirm":
            lines.append(ASK["goal_confirm"][lang].format(goals=slots.get("goal_text", "")))
        elif step == "phone":
            lines.append(MSG["audit_head"][lang])
            for i, p in enumerate((slots.get("pains") or ["other"])[:3]):
                info = PAINS.get(p, PAINS["other"])
                lines.append(f"{NUM_ICON[i]} {info[lang]} → {info['fix'][lang]}")
            lines.append(ASK["phone"][lang])
            contact = True
        else:
            txt = ASK[step][lang].format(name=name)
            lines.append(txt if name else txt.replace(", !", "!"))                     # ism yo'q bo'lsa "Salom, !" chiqmaydi
        if step in OPT:
            buttons = [lab[lang] for _, lab in OPT[step]]
            multi = step in MULTI
        return Reply(text="\n".join(lines), buttons=buttons, multi=multi, contact=contact, lang=lang)

    # -- javobni tahlil qilish ---------------------------------------------
    def _parse(self, step: str, text: str, lang: str, tpl: Dict[str, Any], ct: Dict[str, Any]) -> Tuple[bool, Dict[str, Any], Dict[str, Any]]:
        """(ok, slot_patch, tpl_patch)"""
        t = clean_text(text, 300)
        if step == "name":
            n = clean_field(t, 60)
            return (len(n) >= 2 and not n.startswith("/") and not is_start_label(n)), {"name": n}, {}
        if step == "city":
            c = clean_field(t, 60)
            return (len(c) >= 2 and not c.isdigit() and not is_start_label(c), {"city": c}, {})
        if step == "sector":
            k = match_option(t, OPT["sector"], lang)
            if not k:
                nt = norm(t)
                k = next((sk for sk, words in SECTOR_WORDS.items() if any(w in nt for w in words)), None)
            if k:
                return True, {"sector": k}, {}
            return (len(clean_field(t, 80)) >= 3), {"sector": "other", "business_name": clean_field(t, 80)}, {}
        if step == "size":
            k = match_option(t, OPT["size"], lang)
            if k is None:
                mnum = re.search(r"\d{1,3}", norm(t))
                if mnum:                                           # "3", "2 filial", "1 ta do'kon" = filial soni
                    n = int(mnum.group(0))
                    k = "small" if n <= 1 else "medium" if n <= 3 else "large" if n <= 5 else "xl"
            return (k is not None), ({"branches": SIZE_VALUES[k][0], "employees": SIZE_VALUES[k][1]} if k else {}), {}
        if step == "system":
            k = match_option(t, OPT["system"], lang)
            return (k is not None), ({"current_system": k} if k else {}), {}
        if step in ("pains", "goal"):
            parts = split_multi(t)
            keys: List[str] = []
            for p in parts:
                k = match_option(p, OPT[step], lang)
                if k and k not in keys:
                    keys.append(k)
            if step == "pains":
                if keys:
                    return True, {"pains": keys}, {}
                return (len(t) >= 3), {"pains": ["other"], "quotes": [clean_text(t, 200)]}, {}
            labels = [strip_icon(dict(OPT["goal"])[k][lang]) for k in keys]
            if labels:
                return True, {"goal_text": ", ".join(labels)}, {}
            return (len(t) >= 3), {"goal_text": clean_text(t, 200)}, {}
        if step == "goal_confirm":
            k = match_option(t, OPT["goal_confirm"], lang)
            return (k is not None), ({"goal_confirmed": k == "yes"} if k else {}), ({"redo_goal": True} if k == "no" else {})
        if step == "loss":
            k = match_option(t, OPT["loss"], lang)
            if k is None:
                v = parse_amount(t)
                if v is not None:
                    k = "lt500" if v < 500 else "500_2000" if v < 2000 else "2000_5000" if v < 5000 else "5000p"
            if k is None:
                return False, {}, {}
            if k == "unknown":
                return True, {"_loss_unknown": True}, {}
            lo, hi = LOSS_MID[k]
            return True, {"loss_month_low": lo, "loss_month_high": hi}, {"loss_mid": (lo + hi) / 2}
        if step == "urgency":
            k = match_option(t, OPT["urgency"], lang)
            return (k is not None), ({"urgency": k} if k else {}), {}
        if step == "budget":
            if tpl.get("exact"):
                v = parse_amount(t)
                if v is None or v <= 0:
                    return False, {}, {}
                return True, {"budget_range": budget_range_for(min(v, 1e7)), "budget_exact_usd": v}, {"exact": False}
            k = match_option(t, OPT["budget"], lang)
            if k == "exact":
                return True, {}, {"exact": True, "stay": True}
            if k:
                return True, {"budget_range": k}, {}
            v = parse_amount(t)
            return (v is not None and v > 0), ({"budget_range": budget_range_for(v), "budget_exact_usd": v} if v else {}), {}
        if step == "decision":
            k = match_option(t, OPT["decision"], lang)
            return (k is not None), ({"decision_maker": k} if k else {}), {}
        if step == "phone":
            if t == "[phone shared]":
                return bool(ct.get("phone")), {}, {"phone_retry": True}
            p = normalize_phone(t)
            if p:
                return True, {"phone_given": True}, {"phone": "+" + p}
            return False, {}, {"phone_retry": True}
        if step == "demo":
            k = match_option(t, OPT["demo"], lang)
            if k:
                return True, {"demo_time": strip_icon(dict(OPT["demo"])[k][lang]), "demo_choice": k}, {}
            return (len(clean_field(t, 60)) >= 3), {"demo_time": clean_field(t, 60)}, {}
        return False, {}, {}

    # -- kirish nuqtasi (Brain.handle bilan bir xil imzo) --------------------
    async def handle(self, conv_id: int, blocks: List[Dict[str, Any]], history_text: str, is_button: bool = False,
                     extra: Optional[Dict[str, Any]] = None, store_user: bool = True) -> Reply:
        cv, ct = self.store.conv(conv_id), self.store.contact_by_conv(conv_id)
        if self.store.is_blocked(ct["id"]):
            return Reply(text="", silent=True, lang=ct.get("lang"))
        extra = extra or {}
        resume = bool(extra.get("resume") or extra.get("manager_request"))   # mijoz yozmagan: joriy savol qayta so'raladi (matn javob deb O'QILMAYDI)
        text = clean_text(history_text, self.s.max_user_text)
        if text and not is_button and not resume and len(text) > 6:
            lang_guess, script = detect(text, ct.get("lang"))
            if lang_guess and lang_guess != ct.get("lang"):
                self.store.update_contact(ct["id"], lang=lang_guess, script=script)
                ct = self.store.contact_by_conv(conv_id)
        lang = ct.get("lang") if ct.get("lang") in LANGS else "tj"
        if store_user and self.store.user_messages_today(ct["id"]) >= self.s.llm_daily_per_user * 2:
            self.store.log("guard", "daily_limit", f"contact:{ct['id']}")
            return Reply(text=tr("daily_limit", lang), lang=lang)
        if store_user:
            self.store.add_message(conv_id, "user", text)
        if not resume:                                               # mijoz xabari emas — "oxirgi faollik" (va Meta 24 soat oynasi) o'zgarmaydi
            self.store.update_conv(conv_id, last_user_ts=time.time())

        slots = cv["slots"]
        tpl = dict(slots.get("_tpl") or {})
        step = tpl.get("step")
        reply: Reply

        if resume and tpl.get("done"):
            return Reply(text="", silent=True, lang=lang)            # audit allaqachon yakunlangan — davom ettiradigan narsa yo'q
        if tpl.get("done"):
            reply = Reply(text=MSG["again"][lang], lang=lang)
        elif resume:
            if extra.get("skip_current") and step in FLOW:           # mijoz shu savolga 2 marta javob bera olmadi — o'tkazib yuboramiz
                slots = self.store.merge_slots(conv_id, {"_skipped": sorted(set(slots.get("_skipped") or []) | {step})})
            self.store.update_conv(conv_id, unclear=0)
            nxt = self._next(slots, ct)
            tpl["retry"] = 0
            if nxt:
                tpl["step"] = nxt
                reply = self._prompt(nxt, lang, slots, ct)
            else:
                reply = self._finish(conv_id, lang)
                tpl["done"] = True
        elif step is None or step not in FLOW:
            nxt = self._next(slots, ct)
            tpl = {"step": nxt, "retry": 0}
            reply = self._prompt(nxt, lang, slots, ct) if nxt else self._finish(conv_id, lang)
        elif is_start_label(text):                                   # eski «Boshlaymiz» tugmasi qayta bosildi: bu javob EMAS — joriy savolni qayta so'raymiz
            reply = self._prompt(step, lang, slots, ct)
        else:
            ok, patch, tpatch = self._parse(step, text, lang, tpl, ct)
            if not ok:
                reply = self._retry(conv_id, step, lang, slots, ct, tpl, tpatch)
            else:
                tpl["retry"] = 0
                self.store.update_conv(conv_id, unclear=0)
                phone = tpatch.pop("phone", None)
                if phone:
                    self.store.update_contact(ct["id"], phone=phone)
                    ct = self.store.contact_by_conv(conv_id)
                redo_goal = bool(tpatch.pop("redo_goal", False))
                if redo_goal:
                    self._clear(conv_id, "goal_text", "goal_confirmed")
                if patch:
                    slots = self.store.merge_slots(conv_id, patch)
                else:
                    slots = self.store.conv(conv_id)["slots"]
                if step == "name" and slots.get("name"):
                    self.store.update_contact(ct["id"], name=slots["name"])
                tpl.update({k: v for k, v in tpatch.items() if k in ("exact",)})
                prefix = ""
                if step == "loss" and tpatch.get("loss_mid") is not None:
                    prefix = self._insight(conv_id, tpatch["loss_mid"], lang)
                if tpatch.get("stay"):                              # "aniq summa" — shu qadamda qolamiz
                    reply = Reply(text=MSG["exact_budget"][lang], lang=lang)
                else:
                    nxt = self._next(self.store.conv(conv_id)["slots"], ct, after=step)
                    if step == "goal_confirm" and redo_goal:
                        nxt = "goal"
                    if nxt:
                        tpl["step"] = nxt
                        reply = self._prompt(nxt, lang, self.store.conv(conv_id)["slots"], ct, prefix=prefix)
                    else:
                        reply = self._finish(conv_id, lang)
                        tpl["done"] = True

        # holatni saqlash
        if not reply.handoff and not reply.silent:
            self.store.merge_slots(conv_id, {"_tpl": tpl})
            if reply.finish:
                tpl["done"] = True
                self.store.merge_slots(conv_id, {"_tpl": tpl})
        cv2 = self.store.conv(conv_id)
        pct = int(100 * sum(self._filled(s_, cv2["slots"], ct) for s_ in FLOW) / len(FLOW))
        asked = bool(reply.buttons or reply.contact or "?" in reply.text) and not reply.finish and not reply.handoff
        bucket = pct // 25                                           # har 25% chegarasida bir marta (25/50/75)
        if asked and 0 < pct < 100 and bucket > (cv2.get("progress_bucket") or 0):
            reply = Reply(text=reply.text + "\n" + tr("progress", lang, pct=pct), buttons=reply.buttons, multi=reply.multi,
                          contact=reply.contact, lang=lang)
            self.store.update_conv(conv_id, progress_bucket=bucket)
        reply.state = derive_state(dict(cv2, questions=cv2["questions"]))
        reply.lang = lang
        self.store.update_conv(conv_id, last_bot_ts=time.time(), state=reply.state,
                               questions=cv2["questions"] + (1 if asked else 0))
        if reply.text:
            self.store.add_message(conv_id, "assistant", re.sub(r"<[^>]+>", "", reply.text))
        return reply

    # -- yordamchi qadamlar -------------------------------------------------
    def _clear(self, conv_id: int, *keys: str) -> None:
        cv = self.store.conv(conv_id)
        for k in keys:
            cv["slots"].pop(k, None)
        self.store.update_conv(conv_id, slots=cv["slots"])

    def _retry(self, conv_id: int, step: str, lang: str, slots: Dict[str, Any], ct: Dict[str, Any], tpl: Dict[str, Any],
               tpatch: Dict[str, Any]) -> Reply:
        cv = self.store.conv(conv_id)
        if step == "phone":                                          # telefon MAJBURIY: o'tkazib yuborilmaydi — raqam kelguncha qayta so'raladi
            return Reply(text=MSG["phone_retry"][lang], contact=True, lang=lang)
        unclear = cv["unclear"] + 1
        self.store.update_conv(conv_id, unclear=unclear)
        if unclear >= 2:                                              # TZ: 2 marta noaniq javob → jonli menejer
            self.store.update_conv(conv_id, status="handed_off", human_mode=1)
            self.store.log("bot", "handoff", str(conv_id), {"reason": "unclear_answers_x2", "mode": "template"})
            return Reply(text=tr("handoff", lang), handoff="unclear_answers_x2", lang=lang)
        base = self._prompt(step, lang, slots, ct)
        return Reply(text=MSG["unclear"][lang] + "\n" + base.text, buttons=base.buttons, multi=base.multi, contact=base.contact, lang=lang)

    def _insight(self, conv_id: int, monthly: float, lang: str) -> str:
        res = calculator.compute(calculator.CalcInput(loss_month_direct=monthly, sources={"loss": "client"}))
        if res.get("annual_loss") is None:
            return ""
        self.store.merge_slots(conv_id, {"calc": {"annual_loss_display": res["annual_loss_display"], "monthly_loss_display": res["monthly_loss_display"],
                                                  "sources": res["sources"]}})
        self.store.update_conv(conv_id, insight_given=1)
        return MSG["insight"][lang].format(annual=res["annual_loss_display"])

    def _finish(self, conv_id: int, lang: str) -> Reply:
        cv, ct = self.store.conv(conv_id), self.store.contact_by_conv(conv_id)
        sc = scoring.score_lead(cv["slots"], phone_given=bool(ct.get("phone")))
        self.store.update_conv(conv_id, score=sc["score"], tier=sc["tier"], tags=sc["tags"], status="ready")
        name = cv["slots"].get("name") or ct.get("name") or ""
        return Reply(text=MSG["done"][lang].format(name=name), finish=True, lang=lang)
