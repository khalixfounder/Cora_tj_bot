"""Bilim bazasi yozuvi (Entry) va uni qisqa yozish uchun E() yordamchisi.

Har bir yozuv: tetik iboralar (hamma tillar aralash — qidiruv tilga bog'liq emas), tugma yorlig'i va 4 tilli javob matni.
Javob matni HTML-xavfsiz bo'lishi shart: faqat <b>…</b> va <i>…</i> teglari; '<', '>' va '&' belgilari yozilmaydi.
FAKT QOIDASI: yozuvga faqat tasdiqlangan ma'lumot kiradi (rasmiy bito.uz, TZ modullari, BITO API imkoniyatlari). Narx, muddat, soliq, keys —
faqat admin bazasidan (dyn). Ma'lum bo'lmagan narsa uchun javob "mutaxassis aniqlaydi" deydi — hech narsa o'ylab topilmaydi.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

LANG_ORDER = ("uz", "ru", "tj", "en")          # E() ning pozitsion tartibi (GLOSSARY bilan bir xil)


@dataclass(frozen=True)
class Entry:
    id: str
    group: str                                 # about | module | problem | howto | objection | sector | admin
    keys: Tuple[str, ...]                      # tetik iboralar
    title: Dict[str, str]                      # tugma yorlig'i (qisqa)
    text: Dict[str, str]                       # javob matni (HTML-xavfsiz)
    more: Tuple[str, ...] = ()                 # javobdan keyingi "Yana" tugmalari (boshqa yozuv id'lari)
    dyn: str = ""                              # admin bazasidan quriladigan javob (qa.DYNAMIC kaliti); None qaytsa — `text` ishlatiladi
    src: str = ""                              # "site" — rasmiy bito.uz'dan: javob oxiriga manba qatori qo'shiladi


def E(id: str, group: str, k: str, t: Tuple[str, str, str, str], uz: str, ru: str, tj: str, en: str,
      more: Tuple[str, ...] = (), dyn: str = "", src: str = "") -> Entry:
    """k — vergul bilan ajratilgan tetik iboralar (uz, ru, tj, en aralash). t, uz/ru/tj/en — (uz, ru, tj, en) tartibida."""
    keys = tuple(p.strip() for p in k.replace("\n", " ").split(",") if p.strip())
    return Entry(id=id, group=group, keys=keys, title=dict(zip(LANG_ORDER, t)),
                 text={"uz": uz.strip(), "ru": ru.strip(), "tj": tj.strip(), "en": en.strip()}, more=tuple(more), dyn=dyn, src=src)
