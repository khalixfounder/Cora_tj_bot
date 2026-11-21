"""Xavfsizlik tekshiruvi: `python -m cora.doctor`  (run.py ham ishga tushirishda chaqiradi; FAIL bo'lsa bot ishga tushmaydi).

Darajalar: ok ✅ · warn ⚠️ (tavsiya) · fail ❌ (jiddiy — tuzatilmaguncha ishlatmang).
CORA_ALLOW_INSECURE=1 — FAIL'larni vaqtincha e'tiborsiz qoldiradi (faqat mahalliy sinov uchun!).
"""
from __future__ import annotations

import re
import stat
import shutil
import subprocess  # nosec B404
import sys
from pathlib import Path
from typing import List, NamedTuple, Optional

from .bito import OBJECT_ID, _https_ok
from .config import ENV_PATH, ROOT, Settings, get_settings
from .secure import Crypto, env_file_mode_ok, find_inline_comment_values

ICON = {"ok": "✅", "warn": "⚠️ ", "fail": "❌"}
TG_TOKEN = re.compile(r"(?<![0-9])\d{6,12}:[A-Za-z0-9_-]{30,}")
SECRET_SCAN = [("Telegram bot tokeni", TG_TOKEN), ("Anthropic kaliti", re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}")),
               ("Fernet kaliti", re.compile(r"\b[A-Za-z0-9_-]{43}=\b"))]
SCAN_DIRS = ("cora", "tests", "data", "README.md", "SECURITY.md", ".env.example", "run.py", "requirements.txt")


class Check(NamedTuple):
    level: str
    name: str
    detail: str


def _mode_bad(path: Path, mask: int = stat.S_IRWXG | stat.S_IRWXO) -> bool:
    try:
        return bool(path.stat().st_mode & mask)
    except OSError:
        return False


def scan_for_secrets(root: Path = ROOT) -> List[str]:
    """Kodda/hujjatda tasodifan qolgan haqiqiy kalit-token (.env va .venv tashqari)."""
    hits: List[str] = []
    for entry in SCAN_DIRS:
        p = root / entry
        files = [p] if p.is_file() else [f for f in p.rglob("*") if f.is_file() and "__pycache__" not in f.parts] if p.exists() else []
        for f in files:
            if f.suffix in (".pyc", ".db", ".pdf", ".bak"):
                continue
            try:
                text = f.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for label, pat in SECRET_SCAN:
                # "fake" so'zi bor qiymatlar — ataylab yozilgan soxta namunalar (testlar); haqiqiy kalitlarda bunday so'z bo'lmaydi
                if any("fake" not in m.group(0).lower() for m in pat.finditer(text)):
                    hits.append(f"{label} → {f.relative_to(root)}")
    return hits


def run_checks(s: Settings, store=None, env_path: Optional[Path] = None) -> List[Check]:
    env_path = env_path or ENV_PATH
    out: List[Check] = []
    add = lambda lvl, name, detail="": out.append(Check(lvl, name, detail))   # noqa: E731
    prod = s.env == "production"

    # --- muhit
    if sys.version_info < (3, 10):
        add("warn", "Python versiyasi", f"{sys.version.split()[0]} — umri tugagan (EOL), xavfsizlik yangilanishlari yo'q. Python 3.11+ ga o'ting.")
    else:
        add("ok", "Python versiyasi", sys.version.split()[0])

    # --- sirlar
    if env_path.exists():
        if env_file_mode_ok(str(env_path)):
            add("ok", ".env ruxsati", "faqat egasiga (600)")
        else:
            add("fail", ".env ruxsati", f"boshqalar o'qiy oladi → chmod 600 {env_path.name}")
        bad_lines = find_inline_comment_values(str(env_path))
        if bad_lines:
            add("fail", ".env izohli qiymatlar", f"{', '.join(bad_lines)}: `KEY=   # izoh` izoh matni QIYMAT bo'lib qoladi — izohni alohida qatorga ko'chiring")
    if not s.telegram_token:
        add("fail", "TELEGRAM_BOT_TOKEN", "berilmagan")
    elif not TG_TOKEN.fullmatch(s.telegram_token):
        add("fail", "TELEGRAM_BOT_TOKEN", "format noto'g'ri")
    else:
        add("ok", "TELEGRAM_BOT_TOKEN", "format to'g'ri")
    if not s.anthropic_key:
        if s.mode == "llm":
            add("fail", "ANTHROPIC_API_KEY", "berilmagan (CORA_MODE=llm talab qiladi)")
        else:
            add("warn", "ANTHROPIC_API_KEY", "berilmagan — bot SHABLON rejimida ishlaydi (tugmali audit). Kalit qo'shilsa avtomatik Jarvis (Claude) rejimiga o'tadi")
    else:
        add("ok", "ANTHROPIC_API_KEY", "berilgan — Jarvis (Claude) rejimi" + ("; shablon rejimi majburiy" if s.mode == "template" else ""))

    # --- shifrlash
    if not s.enc_key:
        add("fail" if prod else "warn", "CORA_ENC_KEY", "yo'q — mijoz ma'lumotlari diskda OCHIQ saqlanadi")
    else:
        try:
            Crypto(s.enc_key)
            add("ok", "CORA_ENC_KEY", "to'g'ri; xabarlar, slotlar, ism, telefon, navbat shifrlangan")
        except Exception:  # noqa: BLE001
            add("fail", "CORA_ENC_KEY", "yaroqsiz Fernet kaliti")

    # --- baza fayli
    db = Path(s.db_path)
    if db.exists():
        add("fail" if _mode_bad(db) else "ok", "Baza fayli ruxsati", "faqat egasiga (600)" if not _mode_bad(db) else "chmod 600 kerak")
        add("fail" if _mode_bad(db.parent, stat.S_IRWXG | stat.S_IRWXO) else "ok", "Baza papkasi ruxsati",
            "700" if not _mode_bad(db.parent) else "chmod 700 kerak")

    # --- tarmoq
    if s.public_base_url and not s.public_base_url.startswith("https://"):
        add("fail", "PUBLIC_BASE_URL", "https bo'lishi shart (Meta va admin uchun)")
    if s.crm_webhook_url and not _https_ok(s.crm_webhook_url):
        add("fail", "CRM_WEBHOOK_URL", "https bo'lishi shart — mijoz telefoni ochiq uzatilmasin")
    if s.webhook_host in ("0.0.0.0", "::"):   # nosec B104
        add("warn", "WEBHOOK_HOST", "barcha interfeyslarga ochiq — TLS-proksi (Caddy/nginx) orqasida va xavfsizlik devori bilan ishlating")
    else:
        add("ok", "WEBHOOK_HOST", f"{s.webhook_host} (tashqaridan to'g'ridan-to'g'ri kirib bo'lmaydi)")

    # --- admin panel
    if not s.admin_token:
        add("ok", "ADMIN_TOKEN", "berilmagan — admin panel o'chiq")
    elif not re.fullmatch(r"[A-Za-z0-9._~\-]{24,}", s.admin_token):
        add("fail", "ADMIN_TOKEN", "yaroqsiz (>=24 belgi, faqat A-Z a-z 0-9 . _ ~ -) — admin panel ishlamaydi")
    else:
        add("ok", "ADMIN_TOKEN", "kuchli (>=24 belgi)")

    # --- menejer
    paired = s.manager_chat_id or (int(store.kv_get("manager_chat_id", "0") or 0) if store is not None else 0)
    if not paired and s.manager_usernames:
        add("ok", "Menejer", "@" + ", @".join(s.manager_usernames) + " botga /start yuborganda avtomatik ulanadi (shaxsiy chatga hisobotlar keladi)")
    elif not paired:
        add("warn", "MANAGER_CHAT_ID", "yo'q — Telegram hisobotlari ketmaydi (MANAGER_CHAT_ID yoki MANAGER_USERNAMES bering)")
    elif paired > 0 and not s.manager_chat_id:
        add("ok", "Menejer", "ulangan (shaxsiy chat); hisobotlar shu yerga keladi")
    elif not s.manager_user_ids:
        add("ok", "Menejer huquqlari", "MANAGER_USER_IDS berilmagan → faqat menejer guruhi ADMINLARI amal bajara oladi")
    else:
        add("ok", "Menejer huquqlari", f"{len(s.manager_user_ids)} ta ruxsat etilgan foydalanuvchi")

    # --- Meta
    meta_vals = [s.meta_verify_token, s.meta_app_secret, s.meta_page_token]
    if any(meta_vals) and not all(meta_vals):
        add("warn", "Meta sozlamalari", "to'liq emas (META_VERIFY_TOKEN, META_APP_SECRET, META_PAGE_TOKEN) — webhook ishlamaydi")
    elif all(meta_vals):
        add("fail" if len(s.meta_app_secret) < 16 else "ok", "Meta sozlamalari", "to'liq" if len(s.meta_app_secret) >= 16 else "META_APP_SECRET juda qisqa")

    # --- BITO
    if s.bito_mcp_url or s.bito_api_token or s.bito_dry_run:
        miss = [n for n, v in (("BITO_MCP_URL", s.bito_mcp_url), ("BITO_API_TOKEN", s.bito_api_token)) if not v and not s.bito_dry_run]
        miss += [n for n, v in (("BITO_ORGANIZATION_ID", s.bito_org_id), ("BITO_RESPONSIBLE_IDS", s.bito_responsible_ids),
                                ("BITO_TASK_FOLLOWUP_TYPE_ID", s.bito_task_followup_type)) if not v]
        bad_ids = [x for x in (s.bito_org_id, s.bito_task_followup_type, *s.bito_responsible_ids) if x and not OBJECT_ID.match(x)]
        if s.bito_mcp_url and not _https_ok(s.bito_mcp_url):
            add("fail", "BITO_MCP_URL", "https bo'lishi shart")
        elif miss:
            add("warn", "BITO sozlamalari", "yetishmaydi: " + ", ".join(miss))
        elif bad_ids:
            add("fail", "BITO sozlamalari", "ID formati noto'g'ri (24 ta hex)")
        else:
            add("ok", "BITO sozlamalari", "DRY-RUN (BITO'ga yozilmaydi)" if s.bito_dry_run else "to'liq; faqat yaratish/o'qish ruxsati (o'chirish kodda yo'q)")
    else:
        add("ok", "BITO", "ulanmagan (ixtiyoriy) — lidlar Telegram'dagi menejerga keladi")

    # --- repo gigiyenasi
    gi = ROOT / ".gitignore"
    if gi.exists() and ".env" in gi.read_text(encoding="utf-8", errors="ignore").split():
        add("ok", ".gitignore", ".env istisno qilingan")
    else:
        add("warn", ".gitignore", ".env ni qo'shing — sirlar GitHub'ga chiqib ketmasin")
    try:
        git = shutil.which("git")
        tracked = (subprocess.run([git, "-C", str(ROOT), "ls-files", "--error-unmatch", ".env"],  # nosec B603
                                  capture_output=True, timeout=5) if git else None)
        if tracked is not None and tracked.returncode == 0:
            add("fail", "Git", ".env git'da kuzatilmoqda! `git rm --cached .env` va barcha kalitlarni almashtiring")
    except (OSError, subprocess.SubprocessError):
        pass
    hits = scan_for_secrets()
    add("fail" if hits else "ok", "Kodda sir qoldiqlari", "; ".join(hits[:3]) if hits else "topilmadi")

    # --- audit zanjiri
    if store is not None:
        ok, bad = store.verify_audit()
        add("ok" if ok else "fail", "Audit-log yaxlitligi", "zanjir butun" if ok else f"qator #{bad} o'zgartirilgan/o'chirilgan!")
    add("ok", "Ma'lumot saqlash muddati", f"{s.retention_days} kun (keyin avtomatik o'chiriladi)")
    return out


def format_report(checks: List[Check]) -> str:
    w = max(len(c.name) for c in checks)
    lines = [f"{ICON[c.level]} {c.name.ljust(w)}  {c.detail}" for c in checks]
    nf = sum(c.level == "fail" for c in checks)
    nw = sum(c.level == "warn" for c in checks)
    lines.append(f"\nNatija: {len(checks) - nf - nw} ok · {nw} ogohlantirish · {nf} jiddiy")
    return "\n".join(lines)


def main() -> int:
    s = get_settings()
    store = None
    if Path(s.db_path).exists():
        from .store import Store
        try:
            store = Store(s.db_path, s.enc_key)
        except Exception:  # noqa: BLE001
            store = None
    checks = run_checks(s, store)
    print(format_report(checks))
    return 1 if any(c.level == "fail" for c in checks) else 0


if __name__ == "__main__":
    sys.exit(main())
