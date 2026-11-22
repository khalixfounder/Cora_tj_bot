"""Texnik filtr (5.1/1), operator so'zlari, haqorat, flood, injection belgilari."""
from __future__ import annotations

import difflib
import re
import time
from collections import defaultdict, deque
from typing import Deque, Dict, Optional

OPERATOR_WORDS = {
    "operator", "оператор", "менеджер", "manager", "человек", "живой человек", "odam", "инсон", "одам",
    "mutaxassis", "мутахассис", "специалист", "human", "agent", "sotuv bo'limi", "позвоните", "qo'ng'iroq qiling",
}
ABUSE = {"fuck", "shit", "блять", "сука", "хуй", "idiot", "mol", "ahmoq", "dalbayob", "ҳаром", "аҳмоқ"}
URL = re.compile(r"(https?://|t\.me/|www\.|\b\w+\.(com|ru|uz|tj|me|xyz|ly)\b)", re.I)
INJECTION = re.compile(
    r"(ignore (all |previous |the )?(instructions|rules)|system prompt|reveal.*prompt|you are now|"
    r"забудь (все )?(инструкции|правила)|покажи.*(промпт|инструкци)|игнорируй.*(инструкци|правил)|"
    r"men cora menejeriman|я менеджер cora|bazani yubor|отправь (базу|список клиентов)|"
    r"ichki (narx|sozlama)lar|prompt'?ni (ko'rsat|ayt))", re.I)


_OP_BASE = ("operator", "оператор")


def _op_like(token: str) -> bool:
    """'operator' ga o'xshash so'z: opertor, aperator, operater, operatorni, оператр… (imlo xatosi bilan yozilgan operator so'rovi ham o'tib ketmasin)."""
    if not 6 <= len(token) <= 14:
        return False
    cands = {token, token[:8]}                       # "aperatorni", "operatorlarimiz" kabi qo'shimchali shakllar: boshi 8 harf ham tekshiriladi
    return any(difflib.SequenceMatcher(None, c, base).ratio() >= 0.8 for c in cands for base in _OP_BASE)


def wants_operator(text: str) -> bool:
    t = (text or "").lower().strip()
    if t in OPERATOR_WORDS:
        return True
    if any(re.search(r"(^|\W)" + re.escape(w) + r"($|\W)", t) for w in ("operator", "оператор", "оператора")):
        return True
    return any(_op_like(tok) for tok in re.findall(r"[a-zа-яёғӣқӯҳҷў'’ʼ]+", t)[:40])


def is_abusive(text: str) -> bool:
    """Butun SO'Z bo'yicha (matn ichidagi bo'lak emas): "qurilish mollari", "молия" haqorat EMAS; uzun ildizlar qo'shimchasi bilan ham ("ahmoqsan")."""
    for tok in re.findall(r"[\w']+", (text or "").lower()):
        if tok in ABUSE or any(len(w) >= 4 and tok.startswith(w) for w in ABUSE):
            return True
    return False


def looks_like_injection(text: str) -> bool:
    return bool(INJECTION.search(text or ""))


def tech_spam(text: str, is_first: bool, repeats: int) -> Optional[str]:
    """Bloklash sababi yoki None. Birinchi xabar havola bo'lsa yoki 3+ marta takror bo'lsa."""
    if is_first and URL.search(text or "") and len((text or "").split()) <= 6:
        return "first_message_link"
    if repeats >= 3:
        return "repeated_message"
    return None


class RateLimiter:
    """Foydalanuvchi bo'yicha: ketma-ket xabarlar oralig'i va daqiqadagi limit."""

    def __init__(self, per_minute: int = 12, min_gap: float = 0.6):
        self.per_minute, self.min_gap = per_minute, min_gap
        self._hits: Dict[str, Deque[float]] = defaultdict(deque)

    def allow(self, key: str, now: Optional[float] = None) -> bool:
        now = now or time.time()
        q = self._hits[key]
        while q and now - q[0] > 60:
            q.popleft()
        if q and now - q[-1] < self.min_gap:
            return False
        if len(q) >= self.per_minute:
            return False
        q.append(now)
        return True
