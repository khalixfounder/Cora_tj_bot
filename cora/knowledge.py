"""Bilim bazasi: BITO modullari (TZ 2-bo'lim), og'riq→modul qoidalari (TZ 5-bo'lim),
4 tilli glossariy va admin tomonidan tasdiqlanadigan ma'lumotlar (narx, keys, koeffitsient).

MUHIM: narx/muddat/keys/koeffitsientlar bu faylda EMAS — ular data/admin_kb.json'da.
Tojik atamalari ona tili muharriri tomonidan tekshirilishi shart (TZ 3.1).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

LANGS = ("tj", "ru", "uz", "en")

# --------------------------------------------------------------------------- #
# BITO modullari (TZ 2-bo'lim)
# --------------------------------------------------------------------------- #
MODULES: Dict[str, Dict[str, Any]] = {
    "pos": {
        "uz": "POS / Kassa", "ru": "POS / Касса", "tj": "POS / Хазина", "en": "POS / Cashier",
        "does": "kassa smenalari, to'lov turlari, chek, qaytarish, nasiya (bo'lib to'lash), kassir reytingi",
        "closes": "kassada o'g'irlik, smena oxirida pul to'g'ri kelmasligi, nasiya daftarda",
        "fit": "do'kon, market, apteka, kafe",
    },
    "warehouse": {
        "uz": "Ombor", "ru": "Склад", "tj": "Анбор", "en": "Warehouse",
        "does": "ko'p ombor, qoldiq, inventarizatsiya (reviziya), sabab bilan hisobdan chiqarish, omborlararo va tashkilotlararo ko'chirish, partiya/markirovka",
        "closes": "qoldiq noma'lum, yo'qotish, 'Excelda yuritamiz'",
        "fit": "ulgurji, distribyutor, chakana tarmoq",
    },
    "purchasing": {
        "uz": "Xarid va yetkazib beruvchi", "ru": "Закупки и поставщики", "tj": "Харид ва таъминкунандагон", "en": "Purchasing & suppliers",
        "does": "buyurtma, xarid, qaytarish, yetkazib beruvchi qarzi, akt-sverka, qo'shimcha xarajatlar tannarxga",
        "closes": "tannarx noaniq, yetkazib beruvchi bilan qarz chalkash",
        "fit": "barcha savdo",
    },
    "crm": {
        "uz": "Savdo va CRM", "ru": "Продажи и CRM", "tj": "Фурӯш ва CRM", "en": "Sales & CRM",
        "does": "mijozlar bazasi, kategoriyalar, savdo buyurtmalari, holat-voronka, vazifalar, lid-formalar, teglar, manbalar",
        "closes": "mijoz yo'qolishi, menejer nazoratsiz, takroriy savdo yo'q",
        "fit": "B2B, ulgurji, xizmat",
    },
    "pricing": {
        "uz": "Narx va chegirma", "ru": "Цены и скидки", "tj": "Нарх ва тахфиф", "en": "Pricing & discounts",
        "does": "ko'p narx turi, chegirmalar, keshbek sozlamalari, narx og'ishi nazorati",
        "closes": "sotuvchi o'zboshimcha narx qo'yadi",
        "fit": "chakana, ulgurji",
    },
    "finance": {
        "uz": "Moliya", "ru": "Финансы", "tj": "Молия", "en": "Finance",
        "does": "kirim/chiqim, kassalar va hisoblar, valyuta ayirboshlash, Foyda-zarar (P&L), Cash-flow, balans, debitor/kreditor qarz",
        "closes": "egasi real foydani bilmaydi",
        "fit": "barcha",
    },
    "production": {
        "uz": "Ishlab chiqarish", "ru": "Производство", "tj": "Истеҳсолот", "en": "Production",
        "does": "texkarta (retsept), marshrut varaqasi, bosqich/operatsiya, buyurtma, yillik reja, vazifa, xomashyo sarfi tavsiyasi",
        "closes": "xomashyo sarfi va tannarx noma'lum",
        "fit": "sex, non, mebel, tikuv, oziq-ovqat",
    },
    "distribution": {
        "uz": "Distribyutsiya", "ru": "Дистрибуция", "tj": "Тақсимот (дистрибуция)", "en": "Distribution",
        "does": "agentlar bo'yicha savdo, kategoriya kesimida, KPI sozlamalari",
        "closes": "agent ishini o'lchab bo'lmaydi",
        "fit": "distribyutor, ulgurji",
    },
    "restaurant": {
        "uz": "Restoran", "ru": "Ресторан", "tj": "Тарабхона", "en": "Restaurant",
        "does": "stol bron qilish, ochiq cheklar, bo'limlar",
        "closes": "stol va buyurtma tartibsizligi",
        "fit": "kafe, restoran",
    },
    "staff": {
        "uz": "Xodimlar", "ru": "Сотрудники", "tj": "Кормандон", "en": "Staff",
        "does": "xodim, lavozim, rollar va huquqlar, xodim bo'yicha savdo",
        "closes": "kim nima qilgani noma'lum",
        "fit": "barcha",
    },
    "analytics": {
        "uz": "Tahlil", "ru": "Аналитика", "tj": "Таҳлил", "en": "Analytics",
        "does": "dashboard, ABC/XYZ tahlil (mahsulot va mijoz), mijoz 'sog'lik ballari', sotilmagan tovarlar, eng ko'p sotilganlar",
        "closes": "qaror sezgi bilan qabul qilinadi",
        "fit": "barcha",
    },
    "marketing": {
        "uz": "Marketing", "ru": "Маркетинг", "tj": "Маркетинг", "en": "Marketing",
        "does": "SMS shablonlar, eslatmalar, keshbek",
        "closes": "mijozni qaytarish yo'q",
        "fit": "chakana, xizmat",
    },
    "integration": {
        "uz": "Integratsiya", "ru": "Интеграции", "tj": "Интегратсия", "en": "Integrations",
        "does": "API, bot uchun savdo/buyurtma endpointlari, eksport (XLS shablon), fayl biriktirish",
        "closes": "boshqa tizimlar bilan bog'lanish",
        "fit": "o'rta va yirik",
    },
}

# --------------------------------------------------------------------------- #
# Og'riq turlari (4-savol tugmalari) → modullar (TZ 5-bo'lim qoidalari)
# --------------------------------------------------------------------------- #
PAINS: Dict[str, Dict[str, Any]] = {
    "stock_theft": {
        "uz": "Qoldiq va o'g'irlik", "ru": "Остатки и воровство", "tj": "Бақия ва дуздӣ", "en": "Stock & theft",
        "modules": ["warehouse", "pos", "staff"],
        "fix": {
            "uz": "Reviziya + hisobdan chiqarish sabablari + kassa smenalari + xodim huquqlari",
            "ru": "Ревизия + причины списания + кассовые смены + права сотрудников",
            "tj": "Баррасии бақия + сабабҳои хориҷкунӣ + мубодилаҳои хазина + ҳуқуқи кормандон",
            "en": "Stock counts + write-off reasons + cash shifts + staff permissions",
        },
    },
    "cash_control": {
        "uz": "Kassa nazorati", "ru": "Контроль кассы", "tj": "Назорати хазина", "en": "Cash control",
        "modules": ["pos", "staff"],
        "fix": {
            "uz": "Kassa smenalari, kassir reytingi, qaytarishlar nazorati",
            "ru": "Кассовые смены, рейтинг кассиров, контроль возвратов",
            "tj": "Мубодилаҳои хазина, рейтинги хазинадор, назорати баргардонӣ",
            "en": "Cash shifts, cashier rating, refund control",
        },
    },
    "credit": {
        "uz": "Nasiya", "ru": "Долги (в долг)", "tj": "Қарз (насия)", "en": "Credit / debts",
        "modules": ["finance", "pos", "marketing"],
        "fix": {
            "uz": "Debitor qarz hisoboti + bo'lib to'lash + SMS eslatma",
            "ru": "Отчёт по дебиторке + рассрочка + SMS-напоминания",
            "tj": "Ҳисоботи қарзи дебитор + пардохти қисмӣ + ёдраскунии SMS",
            "en": "Receivables report + instalments + SMS reminders",
        },
    },
    "profit_unknown": {
        "uz": "Foydani bilmayman", "ru": "Не знаю прибыль", "tj": "Фоидаро намедонам", "en": "Don't know my profit",
        "modules": ["finance", "analytics"],
        "fix": {
            "uz": "Foyda-zarar (P&L), Cash-flow, ABC tahlil",
            "ru": "Отчёт о прибылях и убытках, Cash-flow, ABC-анализ",
            "tj": "Фоида ва зиён (P&L), Cash-flow, таҳлили ABC",
            "en": "Profit & loss, cash-flow, ABC analysis",
        },
    },
    "staff_control": {
        "uz": "Xodimlar nazorati", "ru": "Контроль сотрудников", "tj": "Назорати кормандон", "en": "Staff control",
        "modules": ["staff", "distribution"],
        "fix": {
            "uz": "Rollar va huquqlar, xodim bo'yicha savdo, KPI",
            "ru": "Роли и права, продажи по сотрудникам, KPI",
            "tj": "Нақшҳо ва ҳуқуқҳо, фурӯш аз рӯи корманд, KPI",
            "en": "Roles & permissions, sales per employee, KPI",
        },
    },
    "raw_material": {
        "uz": "Xomashyo sarfi", "ru": "Расход сырья", "tj": "Масрафи ашёи хом", "en": "Raw-material usage",
        "modules": ["production", "warehouse", "finance"],
        "fix": {
            "uz": "Texkarta (retsept), xomashyo sarfi normasi va fakti, tannarx",
            "ru": "Техкарта (рецептура), норма и факт расхода сырья, себестоимость",
            "tj": "Харитаи техникӣ (рецепт), меъёр ва ҳақиқати масрафи ашё, арзиши аслӣ",
            "en": "Recipes (BOM), planned vs actual material usage, unit cost",
        },
    },
    "branch_control": {
        "uz": "Filiallar nazorati", "ru": "Контроль филиалов", "tj": "Назорати филиалҳо", "en": "Branch control",
        "modules": ["warehouse", "analytics"],
        "fix": {
            "uz": "Ko'p ombor + omborlararo ko'chirish + yagona dashboard",
            "ru": "Несколько складов + перемещения между складами + единый дашборд",
            "tj": "Якчанд анбор + интиқол байни анборҳо + дашборди ягона",
            "en": "Multi-warehouse + inter-warehouse transfers + one dashboard",
        },
    },
    "other": {
        "uz": "Boshqa", "ru": "Другое", "tj": "Дигар", "en": "Other",
        "modules": ["analytics"],
        "fix": {"uz": "Mutaxassis demo'da aniqlaydi", "ru": "Специалист уточнит на демо",
                "tj": "Мутахассис дар намоиш аниқ мекунад", "en": "A specialist will clarify at the demo"},
    },
}

SECTORS = {
    "grocery": "oziq-ovqat do'koni / minimarket",
    "construction": "qurilish mollari",
    "pharmacy": "apteka",
    "clothing": "kiyim-poyabzal",
    "distributor": "distribyutor / ulgurji",
    "production": "ishlab chiqarish (non, kolbasa, mebel, tikuv)",
    "horeca": "kafe / restoran",
    "service": "xizmat ko'rsatish (avtoservis, go'zallik saloni)",
    "other": "boshqa",
}

SECTOR_EXTRA_MODULES = {
    "production": ["production", "warehouse", "finance"],
    "distributor": ["distribution", "warehouse", "staff"],
    "horeca": ["restaurant", "pos", "warehouse"],
    "pharmacy": ["warehouse", "pos"],
    "grocery": ["pos", "warehouse"],
    "construction": ["warehouse", "pricing", "finance"],
    "clothing": ["warehouse", "pos", "pricing"],
    "service": ["crm", "marketing", "warehouse"],
}

# --------------------------------------------------------------------------- #
# 4 tilli asosiy glossariy (TZ: 300+ atama bo'lishi kerak — muharrirlar to'ldiradi)
# tuple: (uz, ru, tj, en)
# --------------------------------------------------------------------------- #
GLOSSARY: List[tuple] = [
    ("qoldiq", "остаток", "бақия", "stock"),
    ("nasiya", "долг", "қарз", "credit"),
    ("inventarizatsiya (reviziya)", "инвентаризация (ревизия)", "баррасӣ", "stock count"),
    ("ombor", "склад", "анбор", "warehouse"),
    ("kassa", "касса", "хазина", "cash register"),
    ("smena", "смена", "мубодила (навбат)", "shift"),
    ("chek", "чек", "чек", "receipt"),
    ("qaytarish", "возврат", "баргардонӣ", "return / refund"),
    ("tannarx", "себестоимость", "арзиши аслӣ", "cost price"),
    ("foyda", "прибыль", "фоида", "profit"),
    ("zarar", "убыток", "зиён", "loss"),
    ("aylanma", "оборот", "гардиш", "turnover"),
    ("tushum", "выручка", "даромад", "revenue"),
    ("yetkazib beruvchi", "поставщик", "таъминкунанда", "supplier"),
    ("mijoz", "клиент", "муштарӣ", "customer"),
    ("xodim", "сотрудник", "корманд", "employee"),
    ("filial", "филиал", "филиал", "branch"),
    ("hisobdan chiqarish", "списание", "хориҷ аз ҳисоб", "write-off"),
    ("tovar", "товар", "мол", "goods"),
    ("narx", "цена", "нарх", "price"),
    ("chegirma", "скидка", "тахфиф", "discount"),
    ("savdo", "продажи", "фурӯш", "sales"),
    ("xarid", "закупка", "харид", "purchase"),
    ("texkarta", "техкарта", "харитаи техникӣ", "recipe / BOM"),
    ("xomashyo", "сырьё", "ашёи хом", "raw material"),
    ("ishlab chiqarish", "производство", "истеҳсолот", "production"),
    ("debitor qarz", "дебиторская задолженность", "қарзи дебитор", "receivables"),
    ("kreditor qarz", "кредиторская задолженность", "қарзи кредитор", "payables"),
    ("tijoriy taklif", "коммерческое предложение", "пешниҳоди тиҷоратӣ", "commercial proposal"),
    ("demo uchrashuv", "демо-встреча", "вохӯрии намоишӣ", "demo meeting"),
    ("joriy etish", "внедрение", "ҷорӣ намудан", "implementation"),
]

FORMS_OF_ADDRESS = {
    "uz": "Siz; erkak — 'aka', ayol — 'opa' (ism bilan: 'Rustam aka')",
    "ru": "Вы; по имени-отчеству или 'уважаемый + имя'",
    "tj": "Шумо; 'ака', 'моҳтарам' (масалан 'Рустам ака', 'Моҳтарам Рустам')",
    "en": "Polite 'you'; first name",
}

# 4 tilda byudjet savoli (TZ 4.3 — so'zma-so'z)
BUDGET_QUESTION = {
    "uz": "Biznesingizni avtomatlashtirish va to'liq rivojlantirish uchun qancha mablag' sarflay olasiz?",
    "ru": "Какой бюджет вы готовы вложить в автоматизацию и полное развитие бизнеса?",
    "tj": "Барои автоматикунонӣ ва рушди пурраи тиҷорататон чӣ қадар маблағ сарф карда метавонед?",
    "en": "How much can you invest in automating and fully growing your business?",
}

BUDGET_RANGES = {
    "below_500": (0, 500),
    "500_1500": (500, 1500),
    "1500_3000": (1500, 3000),
    "3000_7000": (3000, 7000),
    "7000_15000": (7000, 15000),
}


def package_for_budget(rng: Optional[str]) -> Optional[str]:
    return {
        "below_500": "start", "500_1500": "start", "1500_3000": "biznes",
        "3000_7000": "pro", "7000_15000": "enterprise",
    }.get(rng or "")


def recommend_modules(slots: Dict[str, Any]) -> List[str]:
    """Deterministik modul tavsiyasi (TZ 5-bo'lim 'Modul tavsiya qoidalari')."""
    out: List[str] = []

    def add(*ms: str) -> None:
        for m in ms:
            if m not in out:
                out.append(m)

    sector = slots.get("sector")
    if sector == "production":
        add("production", "warehouse", "finance")
    for pain in slots.get("pains") or []:
        add(*PAINS.get(pain, PAINS["other"])["modules"])
    if (slots.get("branches") or 0) >= 2:
        add("warehouse", "analytics")
    if slots.get("has_agents"):
        add("distribution", "staff")
    if sector in SECTOR_EXTRA_MODULES and not out:
        add(*SECTOR_EXTRA_MODULES[sector])
    if not out:
        add("pos", "warehouse", "analytics")
    return out[:6]


def digital_maturity(slots: Dict[str, Any]) -> int:
    """'Raqamlashtirish darajasi' 0–100. EVRISTIKA — Cora tasdiqlashi kerak (TZ 5.2 formulani bermagan)."""
    base = {"nothing": 10, "notebook": 15, "excel": 35, "other_software": 55, "1c": 60}.get(
        slots.get("current_system") or "", 25)
    if slots.get("cash_register"):
        base += 10
    base -= min(15, 3 * len(slots.get("pains") or []))
    return max(0, min(100, base))


# --------------------------------------------------------------------------- #
# Admin bilim bazasi
# --------------------------------------------------------------------------- #
class AdminKB:
    """data/admin_kb.json — har o'qishda mtime bo'yicha yangilanadi ('o'zgarish darhol botga o'tadi')."""

    def __init__(self, path: str):
        self.path = Path(path)
        self._data: Dict[str, Any] = {}
        self._mtime = 0.0
        self._load()

    def _load(self) -> None:
        try:
            m = self.path.stat().st_mtime
            if m != self._mtime:
                self._data = json.loads(self.path.read_text(encoding="utf-8"))
                self._mtime = m
        except FileNotFoundError:
            self._data = {}

    @property
    def data(self) -> Dict[str, Any]:
        self._load()
        return self._data

    def lookup(self, topic: str, lang: str = "uz") -> Dict[str, Any]:
        """Bot uchun. Natija 'available': False bo'lsa bot hech narsa o'ylab topmaydi."""
        d = self.data
        t = topic.lower().strip()
        if t in ("price", "prices", "narx", "tarif", "tariff", "package", "packages"):
            pk = d.get("packages", {})
            out = {k: v for k, v in pk.items() if v.get("price_usd") or v.get("price_somoni")}
            if not out:
                return {"available": False, "topic": "price",
                        "note": "Narxlar admin tomonidan hali kiritilmagan. Faqat umumiy yo'nalish va byudjet diapazonini ayt; aniq narxni demo'da mutaxassis beradi."}
            return {"available": True, "topic": "price", "packages": out}
        if t in ("direction", "packages_direction"):
            return {"available": True, "packages": {k: {"direction": v["direction"], "budget_usd": v["budget_usd"]}
                                                   for k, v in d.get("packages", {}).items()}}
        if t in ("implementation_time", "timeline", "muddat"):
            v = d.get("implementation_time")
            return {"available": bool(v), "topic": t, "value": v}
        if t in ("fiscal", "tax", "soliq"):
            v = d.get("fiscal_tax_tj")
            return {"available": bool(v), "topic": t, "value": v}
        if t in ("cases", "case", "keys"):
            sector = None
            cs = d.get("cases", [])
            return {"available": bool(cs), "topic": "cases", "cases": cs[:3], "sector": sector}
        if t in ("promo", "aksiya"):
            p = d.get("promo", {})
            if p.get("enabled") and (p.get("text") or {}).get(lang):
                return {"available": True, "topic": "promo", "text": p["text"][lang]}
            return {"available": False, "topic": "promo"}
        if t in ("working_hours", "hours"):
            return {"available": True, "value": d.get("working_hours")}
        if t in ("contacts", "contact"):
            return {"available": True, "value": d.get("contacts")}
        faq = (d.get("technical_faq") or {}).get(t)
        return {"available": bool(faq), "topic": t, "value": faq}

    def all_numbers(self) -> set:
        """Bot javobida ruxsat etilgan raqamlar (nazoratchi uchun)."""
        import re
        nums: set = set()
        for tok in re.findall(r"\d[\d\s.,]*", json.dumps(self.data, ensure_ascii=False)):
            digits = re.sub(r"\D", "", tok)
            if digits:
                nums.add(int(digits))
        return nums


# --------------------------------------------------------------------------- #
# Admin bazasini saqlashdan oldin tekshirish (xato/zararli o'zgartirishdan himoya)
# --------------------------------------------------------------------------- #
KB_KEYS = {"_readme", "packages", "implementation_time", "fiscal_tax_tj", "technical_faq", "cases", "promo", "contacts",
           "working_hours", "costs", "labor", "reduction_k", "benchmarks", "ab_tests", "kp_valid_until"}


def validate_kb(data: Any) -> List[str]:
    """Xatolar ro'yxati (bo'sh = yaroqli). Noma'lum kalit, noto'g'ri tur, juda uzun matn, katta hajm rad etiladi."""
    errs: List[str] = []
    if not isinstance(data, dict):
        return ["ildiz obyekt bo'lishi kerak"]
    if len(json.dumps(data, ensure_ascii=False)) > 200_000:
        errs.append("hajm 200 KB dan oshmasligi kerak")
    for k in data:
        if k not in KB_KEYS:
            errs.append(f"noma'lum kalit: {str(k)[:40]}")

    def walk(v: Any, path: str, depth: int = 0) -> None:
        if depth > 7:
            errs.append(f"{path}: juda chuqur")
            return
        if isinstance(v, str) and len(v) > 2000:
            errs.append(f"{path}: matn 2000 belgidan uzun")
        elif isinstance(v, dict):
            for kk, vv in v.items():
                walk(vv, f"{path}.{str(kk)[:30]}", depth + 1)
        elif isinstance(v, list):
            if len(v) > 100:
                errs.append(f"{path}: ro'yxat 100 elementdan uzun")
            for i, vv in enumerate(v[:100]):
                walk(vv, f"{path}[{i}]", depth + 1)
        elif not (v is None or isinstance(v, (str, int, float, bool))):
            errs.append(f"{path}: noma'lum tur")
    walk(data, "kb")

    def num_or_none(v: Any) -> bool:
        return v is None or (isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0)

    for name, p in (data.get("packages") or {}).items():
        if not isinstance(p, dict):
            errs.append(f"packages.{name}: obyekt bo'lishi kerak")
            continue
        for f in ("price_usd", "price_somoni"):
            if not num_or_none(p.get(f)):
                errs.append(f"packages.{name}.{f}: manfiy bo'lmagan son yoki null")
        b = p.get("budget_usd")
        if b is not None and not (isinstance(b, list) and len(b) == 2 and all(num_or_none(x) for x in b)):
            errs.append(f"packages.{name}.budget_usd: [min, max] bo'lishi kerak")
    for grp in ("costs", "labor"):
        for f, v in (data.get(grp) or {}).items():
            if not num_or_none(v):
                errs.append(f"{grp}.{f}: manfiy bo'lmagan son yoki null")
    rk = data.get("reduction_k") or {}
    for f in ("pessimistic", "base", "optimistic"):
        v = rk.get(f)
        if v is not None and not (isinstance(v, (int, float)) and not isinstance(v, bool) and 0 <= v <= 1):
            errs.append(f"reduction_k.{f}: 0 dan 1 gacha son yoki null")
    if "approved" in rk and not isinstance(rk["approved"], bool):
        errs.append("reduction_k.approved: true/false")
    if not isinstance(data.get("cases", []), list):
        errs.append("cases: ro'yxat bo'lishi kerak")
    return errs[:15]
