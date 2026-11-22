"""BITO bilim bazasi (CORA "kim nima so'rasa — javob beradi" uchun).

Tarkibi: about (umumiy, narx/muddat/soliq — admin bazasidan, e'tirozlar) · modules (modullar, hisobotlar, nasiya, valyuta) ·
problems (muammo → yechim, "qanday qilinadi") · sectors (soha bo'yicha tavsiya).
Yangi yozuv qo'shish: tegishli faylga E(...) qatorini qo'shing — testlar (tests/test_qa.py) har bir yozuvning 4 tilda to'liqligini,
HTML xavfsizligini va "yana" havolalarining to'g'riligini tekshiradi.
"""
from __future__ import annotations

from typing import List

from .about import ENTRIES as _ABOUT
from .core import Entry
from .modules import ENTRIES as _MODULES
from .problems import ENTRIES as _PROBLEMS
from .sectors import ENTRIES as _SECTORS

ENTRIES: List[Entry] = [*_ABOUT, *_MODULES, *_PROBLEMS, *_SECTORS]

_ids = [e.id for e in ENTRIES]
if len(_ids) != len(set(_ids)):                                     # takroriy id — dasturchi xatosi, darhol ko'rinsin
    raise ValueError("bito_kb: takroriy yozuv id: " + ", ".join(sorted({i for i in _ids if _ids.count(i) > 1})))
