"""Pul ko'rsatish qoidasi (foydalanuvchi talabi): HAR BIR summa OLDIDA valyuta belgisi.

  dollar  → "$" belgisi:        $500 · $1 500–3 000 · ≈$2 500
  somoni  → so'z (tilga qarab):  Somoni 2 000 · Сомони 2 000 (ru) · Сомонӣ 2 000 (tj)

Diapazon uchun belgi bir marta, boshida: "$1 500–3 000", "Somoni 500–2 000". Raqam guruhlari orasida oddiy probel.
Hamma ko'rsatish joylari (tugmalar, xabarlar, menejer kartasi, PDF/KP, analitika, BITO izohi) shu moduldan foydalanadi;
Claude rejimida model javobi `normalize()` orqali deterministik tarzda shu qoidaga keltiriladi (model qoidani buzsa ham).
"""
from __future__ import annotations

import re
from typing import Any, Optional

SOMONI = {"uz": "Somoni", "ru": "Сомони", "tj": "Сомонӣ", "en": "Somoni"}

# TZ byudjet diapazonlari (kalit → (min, max)); below_500 faqat yuqori chegara
_BUDGETS = {"below_500": (None, 500), "500_1500": (500, 1500), "1500_3000": (1500, 3000),
            "3000_7000": (3000, 7000), "7000_15000": (7000, 15000)}


def group(n: Any) -> str:
    """1500 → '1 500'; 2500.0 → '2 500'; 12.5 → '12.50'. Son bo'lmasa — o'zgarishsiz matn."""
    if isinstance(n, bool):
        return str(n)
    try:
        v = float(n)
    except (TypeError, ValueError):
        return str(n)
    if v != v or v in (float("inf"), float("-inf")):
        return str(n)
    if v == int(v):
        return f"{int(v):,}".replace(",", " ")
    return f"{v:,.2f}".replace(",", " ")


def somoni_word(lang: Optional[str] = "uz") -> str:
    return SOMONI.get(lang or "", SOMONI["uz"])


def usd(x: Any) -> str:
    """$2 500"""
    return f"${group(x)}"


def usd_range(lo: Any, hi: Any) -> str:
    """$1 500–3 000"""
    return f"${group(lo)}–{group(hi)}"


def somoni(x: Any, lang: Optional[str] = "uz") -> str:
    """Somoni 15 000"""
    return f"{somoni_word(lang)} {group(x)}"


def somoni_range(lo: Any, hi: Any, lang: Optional[str] = "uz") -> str:
    """Somoni 500–2 000"""
    return f"{somoni_word(lang)} {group(lo)}–{group(hi)}"


def somoni_display(display: Any, lang: Optional[str] = "uz") -> str:
    """Kalkulyatorning tayyor matni ('45 600', '~45 600', '500–2 000') oldiga valyuta qo'yadi: '~Somoni 45 600'."""
    s = str(display if display is not None else "").strip()
    approx = s[:1] in ("~", "≈")
    core = s.lstrip("~≈ ").strip()
    return ("~" if approx else "") + f"{somoni_word(lang)} {core}"


def budget_label(key: Optional[str]) -> str:
    """'3000_7000' → '$3 000–7 000'; 'below_500' → '<$500'; noma'lum kalit o'qiladigan holda qaytadi."""
    b = _BUDGETS.get(key or "")
    if b:
        lo, hi = b
        return f"<${group(hi)}" if lo is None else usd_range(lo, hi)
    m = re.fullmatch(r"(\d+)_(\d+)", str(key or ""))
    if m:
        return usd_range(int(m.group(1)), int(m.group(2)))
    return str(key or "").replace("_", "–")


def price_text(price_usd: Any, price_somoni: Any, lang: Optional[str] = "uz") -> Optional[str]:
    """Paket narxi: dollar bo'lsa '$1 200', aks holda 'Somoni 12 000'. Narx yo'q bo'lsa None."""
    if price_usd:
        return usd(price_usd)
    if price_somoni:
        return somoni(price_somoni, lang)
    return None


# --------------------------------------------------------------------------- #
# Matnni qoidaga keltirish (LLM javobi uchun): "500$" → "$500", "45 600 somoni" → "Somoni 45 600"
# --------------------------------------------------------------------------- #
_N = r"(?:\d{1,3}(?:[  ]\d{3})+|\d+)(?:[.,]\d{1,2})?"
_RNG = rf"(?P<a>{_N})(?:\s{{0,2}}(?P<sep>[–—−\-])\s{{0,2}}(?P<b>{_N}))?"
_USD_W = r"(?:\$|usd|dollar[a-z]*|долл\w*)"
_SOM_W = r"(?:somoniy|somoni|сомонӣ|сомони|сомон|смн|tjs)"
_TAIL = r"(?!\w)"                                   # valyuta so'zi tugagan joyda (somoniga/доллары kabi qo'shimchalar o'zgartirilmaydi)
_SUFFIX_USD = re.compile(rf"(?<![\w$.,]){_RNG}\s{{0,2}}{_USD_W}{_TAIL}", re.I)
_SUFFIX_SOM = re.compile(rf"(?<![\w$.,]){_RNG}\s{{0,2}}{_SOM_W}{_TAIL}", re.I)


def _amount(m: "re.Match") -> str:
    a = m.group("a").replace(" ", " ")
    if m.group("sep"):
        return f"{a}–{m.group('b').replace(chr(0xa0), ' ')}"
    return a


def normalize(text: str, lang: Optional[str] = "uz") -> str:
    """Matndagi har bir 'raqam + valyuta' ni 'valyuta + raqam' ko'rinishiga o'tkazadi. Allaqachon to'g'ri yozilganini o'zgartirmaydi (idempotent)."""
    if not text:
        return text
    word = somoni_word(lang)
    text = _SUFFIX_USD.sub(lambda m: "$" + _amount(m), text)
    text = _SUFFIX_SOM.sub(lambda m: f"{word} {_amount(m)}", text)
    return text
