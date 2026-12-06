"""Xavfsizlik asoslari: maxfiy ma'lumotlarni yashirish (log/xato), kirishni tozalash, shifrlash, parol/token generatsiyasi.

Prinsiplar:
  * Maxfiy kalitlar HECH QACHON log, xato xabari, audit-log yoki chatga tushmaydi (redact()).
  * Mijoz matni — ishonchsiz ma'lumot: ko'rinmas/boshqaruv belgilari (zero-width, bidi, Unicode "tag" belgilari) olib tashlanadi.
  * Shaxsiy ma'lumot diskda shifrlangan (Fernet/MultiFernet — kalit aylantirish mumkin).
"""
from __future__ import annotations

import logging
import os
import re
import secrets
import stat
import unicodedata
from typing import Iterable, List, Optional

# --------------------------------------------------------------------------- #
# Maxfiy ma'lumotlarni yashirish
# --------------------------------------------------------------------------- #
_SECRET_PATTERNS = [
    (re.compile(r"(?<![0-9])\d{6,12}:[A-Za-z0-9_-]{30,}"), "[telegram-token]"),     # "/bot<TOKEN>/" da ham (so'z chegarasi yo'q)
    (re.compile(r"sk-ant-[A-Za-z0-9_\-]{8,}"), "[anthropic-key]"),
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"), "[api-key]"),
    (re.compile(r"(?i)\b(bearer\s+)[A-Za-z0-9._~+/=\-]{12,}"), r"\1[redacted]"),
    (re.compile(r"(?i)\b((?:access_token|api[_-]?key|secret|password|authorization|x-api-key)\s*[=:]\s*)[^&\s\"',;]+"), r"\1[redacted]"),
    (re.compile(r"gAAAA[A-Za-z0-9_\-=]{20,}"), "[ciphertext]"),
    (re.compile(r"(?i)sha256=[0-9a-f]{64}"), "sha256=[redacted]"),
]
_PHONE = re.compile(r"(?<![\w.])\+?\d(?:[\s().-]?\d){8,14}(?![\w])")


def redact(text: object) -> str:
    """Log/xatoga chiqishidan oldin barcha ma'lum maxfiy shakllarni yashiradi."""
    s = str(text)
    for pat, rep in _SECRET_PATTERNS:
        s = pat.sub(rep, s)
    return s


def redact_pii(text: object) -> str:
    """redact() + telefon raqamlar (audit-log kabi joylarga shaxsiy ma'lumot tushmasin)."""
    return _PHONE.sub("[phone]", redact(text))


class RedactingFormatter(logging.Formatter):
    """Traceback va argumentlar ham yashiriladi (httpx URL'dagi token kabi)."""

    def format(self, record: logging.LogRecord) -> str:
        return redact(super().format(record))


def install_logging(level: int = logging.INFO) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(RedactingFormatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    root = logging.getLogger()
    for h in list(root.handlers):
        root.removeHandler(h)
    root.addHandler(handler)
    root.setLevel(level)
    # Bu kutubxonalar INFO'da to'liq URL (ichida bot tokeni) yozadi — o'chiramiz.
    for name in ("httpx", "httpcore", "telegram", "telegram.ext", "hpack", "aiohttp.access"):
        logging.getLogger(name).setLevel(logging.WARNING)
    # Cora Hub ishlari har 2 soniyada: "Running job ... executed successfully" log'ni to'ldirmasin,
    # oldingisi tugamay qolgan navbat o'tkazib yuborilishi esa odatiy hol.
    logging.getLogger("apscheduler.executors.default").setLevel(logging.WARNING)
    logging.getLogger("apscheduler.scheduler").setLevel(logging.ERROR)


# --------------------------------------------------------------------------- #
# Kirishni tozalash (prompt-injection yashirish usullari, UI buzish)
# --------------------------------------------------------------------------- #
def clean_text(s: object, max_len: int = 2000, multiline: bool = True) -> str:
    """Ko'rinmas/boshqaruv belgilarini (zero-width, bidi override, Unicode tag, variation selectors) olib tashlaydi."""
    s = unicodedata.normalize("NFC", "" if s is None else str(s))
    out: List[str] = []
    for ch in s:
        o = ord(ch)
        if ch in "\n\t":
            out.append(ch if multiline else " ")
            continue
        cat = unicodedata.category(ch)
        if cat in ("Cc", "Cf", "Co", "Cs", "Cn"):
            continue
        if 0xFE00 <= o <= 0xFE0E or 0xE0100 <= o <= 0xE01EF or 0x2028 <= o <= 0x2029:
            continue
        out.append(ch)
    s = "".join(out)
    s = re.sub(r"[ \t]{3,}", "  ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()[:max_len]


def clean_field(s: object, max_len: int = 120) -> str:
    """Bir qatorli maydon (ism, shahar, ...) — CRM/hisobotga yoziladigan qiymatlar uchun."""
    t = clean_text(s, max_len * 2, multiline=False)
    t = re.sub(r"[<>`]", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t[:max_len]


def safe_filename(name: object, max_len: int = 60) -> str:
    base = os.path.basename(str(name or "file"))
    return re.sub(r"[^A-Za-z0-9._-]", "_", base)[:max_len] or "file"


def normalize_phone(raw: object) -> Optional[str]:
    """Faqat raqamlar, xalqaro format (11–15 raqam) → '992900000000'. Aks holda None."""
    digits = re.sub(r"\D", "", str(raw or ""))
    return digits if 11 <= len(digits) <= 15 else None


# --------------------------------------------------------------------------- #
# Shifrlash
# --------------------------------------------------------------------------- #
PREFIX = "enc1:"


class Crypto:
    """MultiFernet: CORA_ENC_KEY="yangi,eski" — birinchisi shifrlaydi, hammasi ochadi (kalit aylantirish)."""

    def __init__(self, keys: str = ""):
        self.primary: Optional[bytes] = None
        self.f = None
        parts = [k.strip() for k in (keys or "").split(",") if k.strip()]
        if parts:
            from cryptography.fernet import Fernet, MultiFernet
            fs = [Fernet(k.encode()) for k in parts]     # noto'g'ri kalit — darhol ValueError
            self.f = MultiFernet(fs) if len(fs) > 1 else fs[0]
            self.primary = parts[0].encode()

    @property
    def enabled(self) -> bool:
        return self.f is not None

    def enc(self, s: Optional[str]) -> Optional[str]:
        if s is None or s == "":
            return s
        if s.startswith(PREFIX):
            return s
        return PREFIX + self.f.encrypt(s.encode()).decode() if self.f else s

    def dec(self, s: Optional[str]) -> Optional[str]:
        """Prefikssiz qiymat = eski ochiq matn (migratsiya uchun). Ochib bo'lmasa None (kalit noto'g'ri)."""
        if s is None or s == "":
            return s
        if not s.startswith(PREFIX):
            return s
        if not self.f:
            return None
        try:
            return self.f.decrypt(s[len(PREFIX):].encode()).decode()
        except Exception:  # noqa: BLE001 — InvalidToken
            return None


def generate_fernet_key() -> str:
    from cryptography.fernet import Fernet
    return Fernet.generate_key().decode()


def generate_admin_token() -> str:
    return secrets.token_urlsafe(32)


# --------------------------------------------------------------------------- #
# .env boshqaruvi
# --------------------------------------------------------------------------- #
def env_file_mode_ok(path: str) -> bool:
    try:
        return not (os.stat(path).st_mode & (stat.S_IRWXG | stat.S_IRWXO))
    except OSError:
        return True


def ensure_env_secrets(path: str, keys: Iterable[str] = ("CORA_ENC_KEY", "ADMIN_TOKEN")) -> List[str]:
    """.env da bo'sh (yoki faqat izohdan iborat) CORA_ENC_KEY/ADMIN_TOKEN ni kuchli tasodifiy qiymat bilan to'ldiradi."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    filled: List[str] = []
    gens = {"CORA_ENC_KEY": generate_fernet_key, "ADMIN_TOKEN": generate_admin_token}
    for i, line in enumerate(lines):
        m = re.match(r"^([A-Z_]+)=(.*)$", line)
        if not m or m.group(1) not in keys or m.group(1) not in gens:
            continue
        val = m.group(2).strip()
        if val == "" or val.startswith("#"):          # bo'sh yoki izoh
            if os.environ.get(m.group(1), "") not in ("",) and not os.environ[m.group(1)].startswith("#"):
                continue                               # haqiqiy muhitda berilgan
            lines[i] = f"{m.group(1)}={gens[m.group(1)]()}"
            filled.append(m.group(1))
    if filled:
        tmp = path + ".tmp"
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        os.replace(tmp, path)
        os.chmod(path, 0o600)
    return filled


def find_inline_comment_values(path: str) -> List[str]:
    """`KEY=   # izoh` qatorlari — python-dotenv bularni izoh matni QIYMAT deb o'qiydi (xavfli). Faqat kalit nomlari qaytadi."""
    out: List[str] = []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                m = re.match(r"^([A-Z_]+)=\s+#", line)
                if m:
                    out.append(m.group(1))
    except OSError:
        pass
    return out
