"""BITO bo'yicha savol-javob (deterministik, LLM'siz): kim nima so'rasa — bilim bazasidan javob.

Tamoyillar (tizimning mavjud qoidalariga mos):
  * Javob FAQAT bilim bazasidan (cora/bito_kb — rasmiy bito.uz + TZ modullari + BITO API imkoniyatlari) yoki admin bazasidan
    (muddat, soliq, keys, aksiya, aloqa, texnik FAQ — data/admin_kb.json). Baza bilmasa — hech narsa o'ylab TOPILMAYDI.
  * NARX AYTILMAYDI: narx har bir biznesga alohida — to'liq auditdan keyin mutaxassis aytadi.
  * Qidiruv tilga bog'liq emas: hamma matn bitta soddalashtirilgan lotin "skelet"iga keltiriladi — kirill/lotin, o'zbekcha kirillda,
    tojikcha lotinda yozilgan matn ham topiladi; qo'shimchalar (складе, omborlar) va 1 harflik imlo xatolari ham.
  * "O'rganish": javob topilmagan savollar (telefon/token yashirilgan, shaxssiz) kb_gaps jadvaliga yig'iladi; menejer /teach bilan
    javob o'rgatadi — o'rgatilgan yozuvlar (kb_learned) darhol bazaga qo'shiladi.
"""
from __future__ import annotations

import html
import math
import re
import unicodedata
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from . import money
from .bito_kb import ENTRIES
from .bito_kb.core import Entry, LANG_ORDER
from .knowledge import AdminKB

LANGS = ("tj", "ru", "uz", "en")

# ----------------------------------------------------------------------------------------------------------- matn → skelet
_APOS = {ord(c): "'" for c in "’ʻʼ‘`´ʹʽ"}
_CYR = {
    "а": "a", "б": "b", "в": "v", "г": "g", "ғ": "g", "д": "d", "е": "e", "ё": "e", "ж": "j", "ҷ": "j", "з": "z", "и": "i", "ӣ": "i",
    "й": "i", "к": "k", "қ": "k", "л": "l", "м": "m", "н": "n", "о": "o", "ў": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ӯ": "u", "ф": "f", "х": "h", "ҳ": "h", "ц": "ts", "ч": "ch", "ш": "sh", "щ": "sh", "ъ": "", "ь": "", "ы": "i", "э": "e", "ю": "iu", "я": "ia",
}
_LAT = str.maketrans({"x": "h", "q": "k", "w": "v", "y": "i"})


def skeleton(text: object) -> str:
    """Matnni qidiruv uchun soddalashtirilgan lotinga keltiradi: 'Склад'→'sklad', 'омбор'/'ombor'→'ombor', 'қарз'/'qarz'→'karz', 'касса'/'kassa'→'kasa'."""
    t = unicodedata.normalize("NFKC", "" if text is None else str(text)).lower().translate(_APOS)
    t = re.sub(r"([og])'", r"\1", t)                      # o' g' (o'zbek lotin) → o g
    t = "".join(_CYR.get(ch, ch) for ch in t)
    t = t.replace("zh", "j").replace("kh", "h").replace("gh", "g")
    t = re.sub(r"c(?!h)", "s", t)                         # ch qoladi; boshqa c → s (1C = 1С)
    t = t.translate(_LAT)
    t = re.sub(r"[^a-z0-9]+", " ", t)
    t = re.sub(r"([a-z])\1+", r"\1", t)                   # ikkilangan harf (kassa/kasa, imlo xatosi) bitta
    return t.strip()


def tokens(text: object, limit: int = 40) -> List[str]:
    return skeleton(text).split()[:limit]


def _ed1(a: str, b: str) -> bool:
    """Damerau–Levenshtein masofasi ≤ 1 (almashtirish, qo'shish, tushirish, qo'shni harflar o'rni)."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la == lb:
        d = [i for i in range(la) if a[i] != b[i]]
        if len(d) == 1:
            return True
        return len(d) == 2 and d[1] == d[0] + 1 and a[d[0]] == b[d[1]] and a[d[1]] == b[d[0]]
    if la > lb:
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


def _lcp(a: str, b: str) -> int:
    n = min(len(a), len(b))
    i = 0
    while i < n and a[i] == b[i]:
        i += 1
    return i


_TAILS = ("dan", "ga", "da", "ni", "ning", "dagi", "dek", "niki", "lar", "larda", "lardan", "larga", "larni")


def match(q: str, s: str, tails: bool = False) -> float:
    """So'rov so'zi q kalit ildizi s ga qanchalik mos: 1.0 aynan · 0.9 qo'shimchali shakl · 0.8 qisqartirilgan · 0.75 umumiy o'zak
    (yo'qoladi/yo'qolyapti, складе/складов) · 0.7 imlo xatosi · 0 mos emas.
    tails=True — dastur nomlari: qisqa nomga yopishgan o'zbekcha qo'shimcha ham mos («Odoodan», «SAPda», «iikoga», «1Cni»)."""
    if q == s:
        return 1.0
    lq, ls = len(q), len(s)
    if ls >= 4 and lq > ls and q.startswith(s) and (ls >= 5 or lq - ls <= 4):     # 4 harfli o'zak uzun begona so'zga yopishmasin (plan ≠ planshet)
        return 0.9
    if tails and (ls == 3 or (ls == 2 and any(c.isdigit() for c in s))) and q.startswith(s) and q[ls:] in _TAILS:
        return 0.9
    if lq >= 5 and ls > lq and s.startswith(q):
        return 0.8
    p = _lcp(q, s)
    if p >= 6 and p >= 0.65 * min(lq, ls):                                        # inter ≠ internet ≠ intermediary
        return 0.75
    if lq >= 5 and ls >= 5 and abs(lq - ls) <= 1 and _ed1(q, s):
        return 0.7
    return 0.0


# Hamma joyda uchraydigan xizmat so'zlari: indeksga kirmaydi (ular hech narsani ajratmaydi)
_STOP_RAW = ("va bilan uchun bu shu ham yoki emas men siz biz sizda menga sizga mi da ni ning dan ga ka ham bir "
             "и в на с по для это что как не у я мы вы а но или к о от из за же бы ли "
             "ва дар бо барои аст ин ки ман шумо мо то аз ба ҳам ё "
             "the a an of to is are in for and or do i you it my we on at be "
             "salom assalomu alaykum assalom rahmat raxmat привет здравствуйте добрый день спасибо салом ассалому алайкум ташаккур раҳмат hello hi hey thanks thank "
             "t s d ll re ve don won didn doesn isn aren wasn menga meni mening меня мне мой моя мои манро маро")
STOP = {w for w in skeleton(_STOP_RAW).split()}
BRAND = {w for w in skeleton("bito бито cora кора bot бот").split()}          # brend so'zi deyarli har so'rovda bor — kam vazn
# Umumiy savol so'zlari va fe'llar ("ishlaydimi", "работает", "кор мекунад", "how"): mavzuni ajratmaydi — past vazn va FAQAT aynan moslik
# (aks holda "ishlaydimi" → "ishlab chiqarish", "foydalanadi" → "foyda" kabi soxta o'xshashlik chiqadi)
_WEAK_RAW = ("nima nimaga nega qanday qanaqa qancha necha qaysi bormi bor mumkinmi mumkin ishlaydimi ishlaydi ishlay ishlash ishlatsa ishlatish kerak kerakmi "
             "boladimi bo'ladimi bo'ladi bo'lsa qilish qilaman qilay qilinadi qilsa qilsam qilamiz haqida ma'lumot ayting aytib bering ber beradi beriladi "
             "nimalar foydalanadi foydalanish foydalansa foydalanuvchi ishlatadi uchunmi qanaqasiga "
             "to'liq toliq batafsil umumiy hammasi barchasi полностью полную подробно подробнее всё общая пурра муфассал ҳама full fully complete detailed general everything "
             "kim mos mosmi keladimi to'g'ri vaqt vaqtda vaqti qayerda qaerda qachon kimga где когда куда куҷо кучо кай where when ketdi ketyapti ketadi ketmoqda bo'ldi bo'lyapti ko'payib ko'paydi "
             "что как какой какая какие какое сколько есть можно работает работать работают нужно надо делать сделать хочу расскажите про подходит подойдёт "
             "кто время времени ты вы "
             "чӣ чи чанд кадом ҳаст мумкин кор мекунад мекунанд кардан лозим маълумот бораи гуед мувофиқ вақт ту "
             "what how which there have has does can could work works need tell about me please much many use uses who suitable fit time "
             "об без под так уже две три ду се get if one our out up vs will "                 # qisqa yordamchi so'zlar: "об" ≈ "ob(-havo)" kabi soxta moslik bermasin
             "bo'yicha рӯи оид")                                                               # «agentlar bo'yicha hisobot» — mavzu «agent», «bo'yicha» emas
# Taqqoslash va «ishlatamiz» kabi so'zlar ham mavzuni ajratmaydi: «ERPNextni ishlatamiz» — ERPNext haqida (1C emas),
# «Zoho'dan nimasi yaxshi?» — Zoho haqida. Dastur nomi hal qiladi, umumiy so'z emas.
_CMP_RAW = ("farqi farq farqli farqlari farqlanadi nimasi yaxshi yaxshiroq yaxshimi afzalligi afzalliklari ustunligi o'xshaydimi o'xshash "
            "отличие отличия отличаетесь отличается разница лучше хуже похож похожа фарқ фарқият беҳтар better difference differ compare")
_USE_RAW = ("ishlataman ishlatamiz ishlatyapman ishlatyapmiz ishlatardik ishlayman ishlaymiz ishlayapmiz foydalanaman foydalanamiz "
            "foydalanyapmiz yuritaman yuritamiz используем использую используете пользуемся пользуюсь работаем работаю мебарам мебарем")
CMP = {w for w in skeleton(_CMP_RAW).split()} - STOP
WEAK = {w for w in skeleton(" ".join((_WEAK_RAW, _CMP_RAW, _USE_RAW))).split()} - STOP
_BRAND_PREFIX = ("sistem", "tizim", "dastur", "program", "barnom")      # "tizim/система/программа/барнома" = mahsulotning o'zi
_HOW = {w for w in skeleton("qanday qanaqa как how тавр чигуна").split()}   # "qanday qilinadi?" — yo'riqnoma (howto) so'ralmoqda


def _is_brand(t: str) -> bool:
    return t in BRAND or t.startswith(_BRAND_PREFIX)


_PRODUCT = {w for w in skeleton("bito бито").split()}


def _is_product(t: str) -> bool:
    """Mahsulotning o'zi (BITO / tizim / dastur) — "bot", "cora" emas ("ты бот?" — CORA haqida savol)."""
    return t in _PRODUCT or t.startswith(_BRAND_PREFIX)


# ----------------------------------------------------------------------------------------------------------- savol aniqlash
_Q_ANY = set(skeleton(
    "nima nimaga nimani nimalar nega nechun qanday qanaqa qancha necha qaysi qayerda qaerda qayerga qachon kimga mumkinmi bormi kerakmi "
    "ishlaydimi boladimi yoqmi "
    "что чего как сколько где куда откуда почему зачем какой какая какие какое каком когда можно "
    "чӣ чи чанд кай чаро куҷо кучо кадом чигуна оё мумкин "
    "what how why when where which who whom").split())
_Q_FIRST = set(skeleton("can could does do is are will would should have has").split())
_Q_PARTICLE = {"mi", "li"}                              # "bor mi", "можно ли"
_Q_SUFFIX = ("dimi", "ormi", "akmi", "ekmi", "tmi")      # ishlaydimi, bormi, kerakmi...
_ASK_ANY = set(skeleton(
    "malumot haqida ayting aytib tushuntiring tushuntirib bilmoqchiman bilmoqchi qiziqaman "
    "расскажите расскажи объясните подскажите интересует узнать "
    "маълумот бораи гуед фахмонед донистан "
    "tell explain info information about").split())


def strong_question(text: str) -> bool:
    """Aniq savol: '?' belgisi yoki savol so'zi. Audit javobi ("Excelda yuritaman") savol hisoblanmaydi."""
    if "?" in (text or "") or "؟" in (text or ""):
        return True
    tk = tokens(text, 30)
    if not tk:
        return False
    if tk[0] in _Q_FIRST or any(t in _Q_ANY or t in _Q_PARTICLE for t in tk):
        return True
    return any(len(t) >= 6 and t.endswith(_Q_SUFFIX) for t in tk)


def info_request(text: str) -> bool:
    """Savol so'zi yo'q, lekin ma'lumot so'ralgan ("BITO haqida ma'lumot bering", "расскажите про склад")."""
    return any(t in _ASK_ANY for t in tokens(text, 30))


def is_question(text: str) -> bool:
    return strong_question(text) or info_request(text)


# ----------------------------------------------------------------------------------------------------------- matnlar (tizim)
SRC_LINE = {
    "uz": "ℹ️ <i>Manba: rasmiy sayt bito.uz. Tojikistondagi shartlarni mutaxassis aniqlaydi.</i>",
    "ru": "ℹ️ <i>Источник: официальный сайт bito.uz. Условия для Таджикистана уточнит специалист.</i>",
    "tj": "ℹ️ <i>Манбаъ: сайти расмии bito.uz. Шартҳо барои Тоҷикистонро мутахассис аниқ мекунад.</i>",
    "en": "ℹ️ <i>Source: the official site bito.uz. A specialist will confirm the terms for Tajikistan.</i>",
}
PRESS_LINE = {
    "uz": "ℹ️ <i>Manbalar: rasmiy sayt bito.uz, ICT Week va The Tech nashri (asoschi bilan intervyu, 2026).</i>",
    "ru": "ℹ️ <i>Источники: официальный сайт bito.uz, ICT Week и издание The Tech (интервью с основателем, 2026).</i>",
    "tj": "ℹ️ <i>Манбаъҳо: сайти расмии bito.uz, ICT Week ва нашрияи The Tech (мусоҳиба бо асосгузор, 2026).</i>",
    "en": "ℹ️ <i>Sources: the official site bito.uz, ICT Week and The Tech (interview with the founder, 2026).</i>",
}
CLARIFY = {"uz": "Qaysi mavzu haqida so'rayapsiz? 👇", "ru": "О какой теме вы спрашиваете? 👇",
           "tj": "Дар бораи кадом мавзӯъ мепурсед? 👇", "en": "Which topic do you mean? 👇"}
NO_ANSWER = {
    "uz": "🤔 Bu bo'yicha aniq ma'lumotim yo'q, shuning uchun o'ylab topmayman. Savolingiz mutaxassislarimiz uchun yozib qo'yildi.",
    "ru": "🤔 По этому вопросу у меня нет точных данных, поэтому ничего не выдумываю. Вопрос записан для наших специалистов.",
    "tj": "🤔 Дар ин бора маълумоти дақиқ надорам, барои ҳамин чизе аз худам наменависам. Саволи шумо барои мутахассисон сабт шуд.",
    "en": "🤔 I don't have exact information on this, so I won't guess. Your question has been noted for our specialists.",
}
NO_ANSWER_PRIVATE = {
    "uz": " Aniq javob uchun «operator» deb yozing.", "ru": " Для точного ответа напишите «оператор».",
    "tj": " Барои ҷавоби дақиқ «оператор» нависед.", "en": " For an exact answer type “operator”.",
}
NO_ANSWER_GROUP = {
    "uz": " Tezroq javob uchun {tg} ga yozing.", "ru": " Для быстрого ответа напишите {tg}.",
    "tj": " Барои ҷавоби зуд ба {tg} нависед.", "en": " For a faster answer message {tg}.",
}
ASK_USAGE = {
    "uz": "❓ Savolingizni yozing, masalan: <code>/ask narxi qancha?</code>, <code>/ask ombor nazorati</code>, <code>/ask oflayn ishlaydimi?</code>",
    "ru": "❓ Напишите вопрос, например: <code>/ask сколько стоит?</code>, <code>/ask контроль склада</code>, <code>/ask работает без интернета?</code>",
    "tj": "❓ Саволатонро нависед, масалан: <code>/ask нарх чанд аст?</code>, <code>/ask назорати анбор</code>, <code>/ask бе интернет кор мекунад?</code>",
    "en": "❓ Write your question, e.g. <code>/ask how much does it cost?</code>, <code>/ask stock control</code>, <code>/ask does it work offline?</code>",
}
ASK_BTN = {"uz": "❓ Savol bering", "ru": "❓ Задать вопрос", "tj": "❓ Савол диҳед", "en": "❓ Ask a question"}
OFF_TOPIC = {
    "uz": "🙂 Men BITO va biznesni avtomatlashtirish bo'yicha savollarga javob beraman. Masalan: «narxi qancha?», «oflayn ishlaydimi?», «ombor nazorati qanday?»",
    "ru": "🙂 Я отвечаю на вопросы о BITO и автоматизации бизнеса. Например: «сколько стоит?», «работает без интернета?», «как контролировать склад?»",
    "tj": "🙂 Ман ба саволҳо дар бораи BITO ва автоматикунонии тиҷорат ҷавоб медиҳам. Масалан: «нарх чанд аст?», «бе интернет кор мекунад?», «назорати анбор чӣ тавр?»",
    "en": "🙂 I answer questions about BITO and business automation. For example: “how much does it cost?”, “does it work offline?”, “how do I control stock?”",
}

_HEADS = {
    "timeline": {"uz": "⏱ <b>Joriy etish muddati</b>", "ru": "⏱ <b>Сроки внедрения</b>", "tj": "⏱ <b>Мӯҳлати ҷорӣ намудан</b>", "en": "⏱ <b>Implementation time</b>"},
    "fiscal": {"uz": "🧾 <b>Soliq va fiskal hisob (Tojikiston)</b>", "ru": "🧾 <b>Налоги и фискальный учёт (Таджикистан)</b>",
               "tj": "🧾 <b>Андоз ва ҳисоби фискалӣ (Тоҷикистон)</b>", "en": "🧾 <b>Tax and fiscal accounting (Tajikistan)</b>"},
    "cases": {"uz": "🏆 <b>Mijozlarimiz tajribasi</b>", "ru": "🏆 <b>Опыт наших клиентов</b>", "tj": "🏆 <b>Таҷрибаи муштариёни мо</b>", "en": "🏆 <b>Our clients' results</b>"},
    "contacts": {"uz": "📞 <b>Aloqa</b>", "ru": "📞 <b>Контакты</b>", "tj": "📞 <b>Тамос</b>", "en": "📞 <b>Contacts</b>"},
    "offline": {"uz": "📶 <b>Internet o'chsa-chi?</b>", "ru": "📶 <b>А если нет интернета?</b>", "tj": "📶 <b>Агар интернет набошад?</b>", "en": "📶 <b>What if the internet is down?</b>"},
}
_CONTACT_LABELS = {
    "telegram": "Telegram", "phone": {"uz": "Telefon", "ru": "Телефон", "tj": "Телефон", "en": "Phone"}, "whatsapp": "WhatsApp",
    "instagram": "Instagram", "site": {"uz": "Sayt", "ru": "Сайт", "tj": "Сайт", "en": "Website"}, "email": "Email",
    "address": {"uz": "Manzil", "ru": "Адрес", "tj": "Суроға", "en": "Address"},
}
_DAYS = {"uz": ["Du", "Se", "Chor", "Pay", "Ju", "Sha", "Yak"], "ru": ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"],
         "tj": ["Дш", "Сш", "Чш", "Пш", "Ҷм", "Шн", "Яш"], "en": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]}
_HOURS_WORD = {"uz": "Ish vaqti", "ru": "Время работы", "tj": "Вақти кор", "en": "Working hours"}


def _esc(v: Any) -> str:
    return html.escape(str(v), quote=False)


def _val(v: Any, lang: str) -> str:
    """Admin qiymati: matn yoki {til: matn} yoki ro'yxat/obyekt — HTML-xavfsiz ko'rinishga."""
    if v is None:
        return ""
    if isinstance(v, dict):
        if any(k in v for k in LANGS):
            return _val(v.get(lang) or v.get("uz") or next((x for x in v.values() if isinstance(x, str) and x), ""), lang)
        return "\n".join(f"{_esc(k)}: {_val(x, lang)}" for k, x in v.items() if _val(x, lang))
    if isinstance(v, (list, tuple)):
        return "\n".join("• " + _val(x, lang) for x in v if _val(x, lang))
    return _esc(v).strip()


def _admin_value(kb: AdminKB, topic: str, lang: str) -> str:
    r = kb.lookup(topic, lang)
    return _val(r.get("value"), lang) if r.get("available") else ""


def _b_timeline(kb: AdminKB, lang: str) -> Optional[str]:
    v = _admin_value(kb, "implementation_time", lang)
    return f"{_HEADS['timeline'][lang]}\n{v}" if v else None


def _b_fiscal(kb: AdminKB, lang: str) -> Optional[str]:
    v = _admin_value(kb, "fiscal", lang)
    return f"{_HEADS['fiscal'][lang]}\n{v}" if v else None


def _b_offline(kb: AdminKB, lang: str) -> Optional[str]:
    v = _admin_value(kb, "offline_mode", lang)
    return f"{_HEADS['offline'][lang]}\n{v}" if v else None


def _b_cases(kb: AdminKB, lang: str) -> Optional[str]:
    r = kb.lookup("cases", lang)
    items = [_val(c, lang) for c in (r.get("cases") or [])[:3]] if r.get("available") else []
    items = [i for i in items if i]
    return f"{_HEADS['cases'][lang]}\n" + "\n\n".join(items) if items else None


def _b_promo(kb: AdminKB, lang: str) -> Optional[str]:
    r = kb.lookup("promo", lang)
    return "🎁 " + _esc(r["text"]) if r.get("available") and r.get("text") else None


def _fmt_days(days: Sequence[int], lang: str) -> str:
    ds = sorted({d for d in days if isinstance(d, int) and 1 <= d <= 7})
    names, out, i = _DAYS[lang], [], 0
    while i < len(ds):
        j = i
        while j + 1 < len(ds) and ds[j + 1] == ds[j] + 1:
            j += 1
        out.append(names[ds[i] - 1] if i == j else f"{names[ds[i] - 1]}–{names[ds[j] - 1]}")
        i = j + 1
    return ", ".join(out)


def _b_contacts(kb: AdminKB, lang: str) -> Optional[str]:
    c = (kb.lookup("contacts", lang) or {}).get("value") or {}
    lines = []
    if isinstance(c, dict):
        for k, v in c.items():
            if not _val(v, lang):
                continue
            lb = _CONTACT_LABELS.get(str(k).lower(), _esc(k))
            lines.append(f"• {lb[lang] if isinstance(lb, dict) else lb}: {_val(v, lang)}")
    wh = (kb.lookup("working_hours", lang) or {}).get("value") or {}
    if isinstance(wh, dict) and wh.get("start") and wh.get("end"):
        days = _fmt_days(wh.get("days") or [], lang)
        lines.append(f"• {_HOURS_WORD[lang]}: {_esc(wh['start'])}–{_esc(wh['end'])}" + (f" ({days})" if days else ""))
    return f"{_HEADS['contacts'][lang]}\n" + "\n".join(lines) if lines else None


DYNAMIC: Dict[str, Callable[[AdminKB, str], Optional[str]]] = {
    "timeline": _b_timeline, "fiscal": _b_fiscal, "offline": _b_offline, "cases": _b_cases,
    "promo": _b_promo, "contacts": _b_contacts,
}


def contact_handle(kb: AdminKB) -> str:
    """Admin bazasidagi Telegram aloqasi ('@bito_tajikistan') yoki ''."""
    try:
        v = str(((kb.lookup("contacts") or {}).get("value") or {}).get("telegram") or "").strip()
    except Exception:  # noqa: BLE001
        return ""
    v = v if v.startswith("@") else "@" + v
    return v if re.fullmatch(r"@[A-Za-z0-9_]{4,32}", v) else ""


GROUP_INTRO = {
    "uz": ("👋 Men <b>CORA</b> — BITO bo'yicha yordamchiman. Savolingizni yozing: {mention} ni belgilang, mening xabarimga javob (reply) qiling "
           "yoki <code>/ask</code> buyrug'idan foydalaning.\nMasalan: «narxi qancha?», «oflayn ishlaydimi?», «qoldiq mos kelmayapti, nima qilish kerak?»"),
    "ru": ("👋 Я <b>CORA</b> — помощник по BITO. Задайте вопрос: отметьте {mention}, ответьте (reply) на моё сообщение "
           "или используйте <code>/ask</code>.\nНапример: «сколько стоит?», «работает без интернета?», «не сходятся остатки, что делать?»"),
    "tj": ("👋 Ман <b>CORA</b> — ёрдамчӣ оид ба BITO. Саволатонро нависед: {mention}-ро қайд кунед, ба паёми ман ҷавоб (reply) диҳед "
           "ё <code>/ask</code>-ро истифода баред.\nМасалан: «нарх чанд аст?», «бе интернет кор мекунад?», «бақия мувофиқ намеояд, чӣ кор кунам?»"),
    "en": ("👋 I'm <b>CORA</b>, the BITO assistant. Ask me: mention {mention}, reply to my message or use <code>/ask</code>.\n"
           "For example: “how much does it cost?”, “does it work offline?”, “my stock doesn't match, what can I do?”"),
}
TEACH_HINT = {
    "uz": "O'rgatish: <code>/teach {id} javob matni</code> · E'tiborsiz: <code>/skip {id}</code>",
    "ru": "Обучить: <code>/teach {id} текст ответа</code> · Пропустить: <code>/skip {id}</code>",
    "en": "Teach: <code>/teach {id} answer text</code> · Skip: <code>/skip {id}</code>",
}


def gap_key(text: str) -> str:
    """Javobsiz savolning kaliti: bir xil ma'nodagi takrorlar (tartib/tinish belgisi/registr farqi) bitta yozuvga yig'iladi."""
    import hashlib
    words = sorted({t for t in tokens(text, 60) if t not in STOP and not any(c.isdigit() for c in t)})   # raqamlar (telefon) kalitga kirmaydi
    return hashlib.sha256(" ".join(words).encode()).hexdigest()[:40]


def plain(html_text: str) -> str:
    """Tarixga (suhbat yozuviga) teglarsiz matn."""
    return html.unescape(re.sub(r"<[^>]+>", "", html_text or ""))


# ----------------------------------------------------------------------------------------------------------- dvigatel
ANSWER_MIN = 2.2          # shundan past ball — javob emas
CLARIFY_MIN = 1.3         # shu oraliqda — "qaysi mavzu?" tugmalari
MARGIN = 1.25             # birinchi natija ikkinchisidan kamida shuncha marta kuchli bo'lsa — aniq javob
AUTO_MIN = 3.4            # mention'siz (guruhda o'zi aralashganda) — faqat juda ishonchli moslik
# javobi «qaysi dastur bilan solishtiraylik?» bilan tugaydigan yozuvlar: mijozning keyingi qisqa xabari (dastur nomi) shu savolga javob
ASK_WHICH = frozenset({"comp_which", "comp_catalog", "comp_overview", "comp_russia", "comp_world", "comp_tj_market", "comp_uz_other",
                       "comp_restaurant_pos", "crm_systems"})
COMPARE_IDS = frozenset({"o_1c", "excel_switch", "o_competitor"})      # «competitor» guruhidan tashqari taqqoslash javoblari
EXACT_ONLY = frozenset({"comp_which"})       # faqat so'rov kalit iboraning AYNAN o'zi bo'lsa (dastur nomi qo'shilgan savolni o'g'irlamasin)


def _names_entry(e: Entry) -> bool:
    """Dastur bilan taqqoslash yozuvi — kalitlari asosan dastur nomlari (1C, Odoo, Tillypad...)."""
    return e.group == "competitor" or e.id in COMPARE_IDS


@dataclass
class Answer:
    kind: str                                       # "answer" | "clarify" | "none"
    entry_id: str = ""
    text: str = ""                                  # HTML-xavfsiz tayyor matn ("answer"da javob, "clarify"da sarlavha)
    options: Tuple[Tuple[str, str], ...] = ()       # (entry_id, yorliq): "answer"da "Yana" tugmalari, "clarify"da variantlar
    score: float = 0.0


class _Ix:
    __slots__ = ("entry", "stems", "phrases", "tstems", "keyset")

    def __init__(self, entry: Entry):
        self.entry = entry
        self.stems: Dict[str, float] = {}
        self.phrases: List[Tuple[str, ...]] = []
        self.tstems: set = set()                 # sarlavha (tugma yorlig'i) so'zlari: "kassa" so'roviga "Kassa (POS)" yozuvi ustun
        self.keyset: set = set()                 # kalit iboralar (so'zlar ketma-ketligi): so'rov aynan shunday bo'lsa — kuchli moslik


def _faq_id(key: str) -> str:
    return "faq_" + re.sub(r"[^a-z0-9]+", "_", str(key).lower()).strip("_")[:24]


class QA:
    def __init__(self, kb: AdminKB, entries: Optional[Iterable[Entry]] = None):
        self.kb = kb
        self._base: List[Entry] = list(entries if entries is not None else ENTRIES)
        self._learned: List[Entry] = []
        self._faq_src: object = None
        self._faq: List[Entry] = []
        self._ix: List[_Ix] = []
        self._by_id: Dict[str, Entry] = {}
        self._names: set = set()
        self._dirty = True

    # -- indeks --------------------------------------------------------------------------------------
    def set_learned(self, items: Iterable[Dict[str, Any]]) -> None:
        """items: [{id, q, a, lang}] — menejer o'rgatgan savol-javoblar (DB'dan)."""
        out: List[Entry] = []
        for it in items:
            q, a = str(it.get("q") or "").strip(), str(it.get("a") or "").strip()
            if not q or not a:
                continue
            lab = _esc(q[:36])
            out.append(Entry(id=f"L{int(it['id'])}", group="learned", keys=(q,), title={l: lab for l in LANG_ORDER}, text={l: _esc(a) for l in LANG_ORDER}))
        self._learned, self._dirty = out, True

    def _refresh_faq(self) -> None:
        """Admin bazasidagi technical_faq → o'zi bilim yozuvlari ('o'zgarish darhol botga o'tadi'); 'offline_mode' alohida (dinamik)."""
        src = (self.kb.data or {}).get("technical_faq")
        if src is self._faq_src:
            return
        self._faq_src, faq = src, []
        for key, val in (src or {}).items() if isinstance(src, dict) else []:
            if key == "offline_mode" or val in (None, "", {}, []):
                continue
            words = str(key).replace("_", " ")
            kws = [words]
            if isinstance(val, dict) and isinstance(val.get("keywords"), (list, tuple)):
                kws += [str(x) for x in val["keywords"][:20]]
            body = {l: _val(val.get("text") if isinstance(val, dict) and "text" in val else val, l) for l in LANG_ORDER}
            if any(body.values()):
                fb = next(v for v in body.values() if v)
                faq.append(Entry(id=_faq_id(key), group="admin", keys=tuple(kws), title={l: _esc(words[:36]) for l in LANG_ORDER},
                                 text={l: body[l] or fb for l in LANG_ORDER}))
        self._faq, self._dirty = faq, True

    def _rebuild(self) -> None:
        self._refresh_faq()
        if not self._dirty:
            return
        entries = self._base + self._faq + self._learned
        ixs: List[_Ix] = []
        df: Dict[str, int] = {}
        for e in entries:
            ix = _Ix(e)
            for phrase in e.keys:
                tk = tuple(t for t in tokens(phrase) if t not in STOP)
                for t in tk:
                    ix.stems.setdefault(t, 0.0)
                if len(tk) >= 2:
                    ix.phrases.append(tk)
                if tk:
                    ix.keyset.add(tk)
            ix.tstems = {t for title in e.title.values() for t in tokens(title)
                         if t in ix.stems and t not in STOP and t not in WEAK and not _is_brand(t)}
            for s in ix.stems:
                df[s] = df.get(s, 0) + 1
            ixs.append(ix)
        n = max(1, len(entries))
        for ix in ixs:
            for s in ix.stems:
                ix.stems[s] = 0.4 if _is_brand(s) else 0.35 if s in WEAK else 1.0 + math.log(n / df[s])
        own = {s for ix in ixs if not _names_entry(ix.entry) for s in ix.stems}
        self._names = {s for ix in ixs if _names_entry(ix.entry) for s in ix.stems             # faqat dastur yozuvlarida uchraydigan so'zlar:
                       if s not in own and s not in WEAK and not _is_brand(s)}                 # Tillypad, Clover, QuickBooks...
        self._ix, self._by_id, self._dirty = ixs, {e.id: e for e in entries}, False

    def entry(self, entry_id: str) -> Optional[Entry]:
        self._rebuild()
        return self._by_id.get(entry_id)

    def ids(self) -> List[str]:
        self._rebuild()
        return list(self._by_id)

    # -- qidiruv -------------------------------------------------------------------------------------
    @staticmethod
    def _qtokens(text: str) -> List[str]:
        return [t for t in dict.fromkeys(tokens(text)) if t not in STOP][:30]

    def compare_reply(self, text: str, lang: str) -> Optional[Answer]:
        """«Qaysi dastur bilan?» savoliga mijoz javobi («1C», «iiko», «Excel»): taqqoslash yozuvi topilsa — o'sha javob, aks holda None."""
        ans = self.ask(text, lang)
        e = self._by_id.get(ans.entry_id or "") if ans.kind == "answer" else None
        return ans if e is not None and (e.group == "competitor" or e.id in COMPARE_IDS) else None

    def _exact_elsewhere(self, qt: List[str]) -> bool:
        """So'rov «about»dan boshqa yozuvning kalit iborasi bilan AYNAN bir xil ("menga qaysi tizim kerak") — umumiy tanishtiruv yorlig'i ishlamaydi."""
        self._rebuild()
        q = tuple(qt)
        return any(q in ix.keyset for ix in self._ix if ix.entry.id != "about")

    def _search(self, text: str) -> List[Tuple[float, Entry, int]]:
        """[(ball, yozuv, mazmunli mos so'zlar soni)] — kamayish tartibida."""
        self._rebuild()
        qt = self._qtokens(text)
        if not qt:
            return []
        qtuple = tuple(qt)
        content = [t for t in qt if t not in WEAK and not _is_brand(t)]
        how = any(t in _HOW for t in tokens(text, 30))                  # "как" to'xtash so'zi — shuning uchun to'liq matndan
        name_q: Dict[str, int] = {}                                      # so'rovdagi dastur nomi → eng uzun mos nom uzunligi
        for q in content:
            hit = [len(s) for s in self._names if match(q, s, True) >= 0.9]
            if hit:
                name_q[q] = max(hit)
        out: List[Tuple[float, Entry, int]] = []
        for ix in self._ix:
            if ix.entry.id in EXACT_ONLY and qtuple not in ix.keyset:
                continue                                                 # «farqi nima?» faqat O'ZI so'ralsa; «бо Billz фарқ чист?» — Billz javobi
            names = _names_entry(ix.entry)                               # dastur nomi: «Odoodan», «SAPda» ham tanilsin
            matched: Dict[str, float] = {}
            n_content = 0
            for q in qt:
                w = ix.stems.get(q)
                best, bs = (w, q) if w is not None else (0.0, "")
                if w is None and q not in WEAK and not _is_brand(q) and (names or q not in name_q):
                    # umumiy so'z faqat aynan mos kelsa hisoblanadi; dastur nomi («Tillypad», «Cloverga») oddiy so'zga
                    # («tili», «slow») taxminan yopishtirilmaydi
                    for s, ws in ix.stems.items():
                        if s in WEAK or _is_brand(s):
                            continue
                        m = match(q, s, names)
                        if m >= 0.9 and len(s) < name_q.get(q, 0):
                            continue                                     # «QuickBooks» ≠ «Quick Resto»: eng uzun mos nom yutadi
                        if m and m * ws > best:
                            best, bs = m * ws, s
                if bs and bs not in matched:
                    matched[bs] = best
                    if q not in WEAK and not _is_brand(q):
                        n_content += 1
            if not matched:
                continue
            total = sum(matched.values())
            for ph in ix.phrases:
                if all(p in matched for p in ph):
                    total += 0.6 * sum(ix.stems[p] for p in ph)
            for t in ix.tstems:                                          # sarlavha so'zi so'rovda bor (aynan yoki qo'shimchali shaklda)
                if any(q == t or (len(t) >= 4 and q.startswith(t)) for q in content):
                    total += 0.5 * ix.stems[t]
            if qtuple in ix.keyset:                                      # so'rov aynan kalit ibora ("BITO nima", "кто ты")
                total += 3.0
            g = ix.entry.group
            if how and g == "howto" and n_content:
                total += 1.2                                             # "qanday qilinadi?" — yo'riqnoma
            elif len(content) == 1 and (g == "problem" or (g == "howto" and not how)):
                total -= 1.5                                             # bitta so'z ("kassa", "склад") — muammo/yo'riqnoma emas, umumiy tavsif so'ralgan
            out.append((total, ix.entry, n_content))
        out.sort(key=lambda x: -x[0])
        return out

    def search(self, text: str) -> List[Tuple[float, Entry]]:
        return [(s, e) for s, e, _ in self._search(text)]

    # -- javob ---------------------------------------------------------------------------------------
    def render(self, entry_id: str, lang: str, score: float = 0.0) -> Optional[Answer]:
        e = self.entry(entry_id)
        if e is None:
            return None
        lang = lang if lang in LANGS else "uz"
        body = None
        if e.dyn and e.dyn in DYNAMIC:
            try:
                body = DYNAMIC[e.dyn](self.kb, lang)
            except Exception:  # noqa: BLE001 — admin bazasidagi g'alati qiymat javobni buzmasin
                body = None
        text = body or e.text.get(lang) or e.text["uz"]
        if e.src == "site" and not body:
            text += "\n\n" + SRC_LINE[lang]
        elif e.src == "press":
            text += "\n\n" + PRESS_LINE[lang]
        more = tuple((m, self._by_id[m].title.get(lang) or self._by_id[m].title["uz"]) for m in e.more if m in self._by_id)[:8]
        return Answer("answer", e.id, text, more, score)

    def ask(self, text: str, lang: str, min_score: float = 0.0) -> Answer:
        """So'rovga eng mos javob; ishonch past bo'lsa — aniqlashtiruvchi variantlar; topilmasa — 'none'.
        min_score > 0 — mention'siz (guruhda bot o'zi aralashadigan) rejim: faqat juda ishonchli javob, aks holda jim."""
        lang = lang if lang in LANGS else "uz"
        qt = self._qtokens(text)
        brand = any(_is_brand(t) for t in qt)
        if qt and any(_is_product(t) for t in qt) and all(t in WEAK or _is_brand(t) for t in qt) and self.entry("about") \
                and not any(t in CMP for t in qt) and not self._exact_elsewhere(qt):     # «Bito farqi nima?» — tanishtiruv emas, taqqoslash
            return self.render("about", lang, ANSWER_MIN)      # "BITO nima?", "расскажите о системе", "what is bito" — umumiy tanishtiruv
        res = self._search(text)
        if not res:
            return Answer("none")
        best, e, n_content = res[0]
        none = Answer("none", score=best)                       # ball saqlanadi: "mavzuga aloqador, lekin bazada yo'q" ↔ "umuman aloqasiz" ajratiladi
        second = res[1][0] if len(res) > 1 else 0.0
        if min_score:                                           # mention'siz rejim: shubhali bo'lsa — jim (odamlar suhbatiga aralashmaymiz)
            sure = best >= max(ANSWER_MIN, min_score) and best >= MARGIN * second and (n_content >= 2 or (n_content >= 1 and brand))
            return (self.render(e.id, lang, best) or none) if sure else none
        if best >= ANSWER_MIN and best >= MARGIN * second:
            return self.render(e.id, lang, best) or none
        if best >= CLARIFY_MIN:
            cands = [(sc, en) for sc, en, _ in res[:4] if sc >= 0.6 * best][:3]
            if len(cands) >= 2:
                return Answer("clarify", "", CLARIFY[lang], tuple((en.id, en.title.get(lang) or en.title["uz"]) for _, en in cands), best)
            if best >= ANSWER_MIN * 0.8:
                return self.render(e.id, lang, best) or none
        return none

    @staticmethod
    def relevant(text: str, ans: "Answer") -> bool:
        """Javob topilmagan savol BITO/biznesga aloqadormi (o'rganish ro'yxatiga arziydimi)? Mahsulot nomi bor yoki bazaga qisman mos keldi.
        "ob-havo qanday?" — aloqasiz: mutaxassisga yozilmaydi, ro'yxat ifloslanmaydi."""
        return ans.score >= CLARIFY_MIN or any(_is_product(t) for t in tokens(text, 40))

    def titles(self, lang: str) -> List[Tuple[str, str]]:
        self._rebuild()
        return [(e.id, e.title.get(lang) or e.title["uz"]) for e in self._base]
