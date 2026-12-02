"""BITO bilim bazasi (CORA "kim nima so'rasa — javob beradi" uchun).

Tarkibi: about (umumiy, narx/muddat/soliq — admin bazasidan, e'tirozlar) · modules (modullar, hisobotlar, nasiya, valyuta) ·
problems (muammo → yechim, "qanday qilinadi") · sectors (soha bo'yicha tavsiya).
Yangi yozuv qo'shish: tegishli faylga E(...) qatorini qo'shing — testlar (tests/test_qa.py) har bir yozuvning 4 tilda to'liqligini,
HTML xavfsizligini va "yana" havolalarining to'g'riligini tekshiradi.
"""
from __future__ import annotations

from typing import List

from .about import ENTRIES as _ABOUT
from .competitors import ENTRIES as _COMPETITORS
from .core import Entry
from .deep import ENTRIES as _DEEP
from .features import ENTRIES as _FEATURES
from .market import ENTRIES as _MARKET
from .modules import ENTRIES as _MODULES
from .problems import ENTRIES as _PROBLEMS
from .products import ENTRIES as _PRODUCTS
from .sectors import ENTRIES as _SECTORS

# products/competitors/features — «Bito analizi» hujjatidan (POS/ERP/BiOne, raqobatchilar, funksiyalar tafsiloti, e'tirozlar, lug'at)
# market — Rossiya/MDH/dunyo POS-ERP-CRM tizimlari, «qaysi tizim kerak», tanlash mezonlari, tizim turlari
# deep — BITO «ichidan»: pul harakatlari, fayl biriktirish, sozlamalar, bildirishnomalar (BITO API tavsiflari asosida)
ENTRIES: List[Entry] = [*_ABOUT, *_PRODUCTS, *_COMPETITORS, *_MARKET, *_MODULES, *_FEATURES, *_PROBLEMS, *_DEEP, *_SECTORS]

_ids = [e.id for e in ENTRIES]
if len(_ids) != len(set(_ids)):                                     # takroriy id — dasturchi xatosi, darhol ko'rinsin
    raise ValueError("bito_kb: takroriy yozuv id: " + ", ".join(sorted({i for i in _ids if _ids.count(i) > 1})))
