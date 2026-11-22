from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Tuple

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT / ".env"
load_dotenv(ENV_PATH)


def _s(name: str, default: str = "") -> str:
    """Muhit qiymati. '#' bilan boshlangan qiymat = tasodifan izoh o'qilgan (python-dotenv `KEY=   # izoh` ni shunday o'qiydi) → BO'SH."""
    v = os.getenv(name, default).strip()
    return default if v.startswith("#") else v


def _flag(name: str, default: str = "0") -> bool:
    return _s(name, default).lower() in ("1", "true", "yes", "on")


def _int(name: str, default: int) -> int:
    try:
        return int(_s(name) or default)
    except ValueError:
        return default


def _float(name: str, default: float) -> float:
    try:
        return float(_s(name) or default)
    except ValueError:
        return default


def _ids(name: str) -> Tuple[str, ...]:
    return tuple(x.strip() for x in _s(name).split(",") if x.strip())


@dataclass(frozen=True)
class Settings:
    # Maxfiy maydonlar repr=False: tasodifan log/traceback'ga tushmaydi
    telegram_token: str = field(repr=False)
    anthropic_key: str = field(repr=False)
    manager_chat_id: int
    model: str
    effort: str
    fallbacks: bool
    report_lang: str
    db_path: str
    enc_key: str = field(repr=False)
    dev_coeffs: bool
    pdf_font: str
    kb_path: str
    tz: str = "Asia/Dushanbe"
    # Meta (Instagram Direct / Messenger)
    meta_verify_token: str = field(default="", repr=False)
    meta_app_secret: str = field(default="", repr=False)
    meta_page_token: str = field(default="", repr=False)
    # Veb-server (Meta webhook + admin panel)
    webhook_port: int = 8080
    admin_token: str = field(default="", repr=False)
    public_base_url: str = ""
    # Buyurtma/lidlarni boshqa dasturga yuborish (universal webhook)
    crm_webhook_url: str = ""
    crm_webhook_secret: str = field(default="", repr=False)
    # Ovozli xabar (STT) — Whisper (tojik: "tg")
    openai_key: str = field(default="", repr=False)
    # --- BITO CRM (lidlar BITO akkauntiga tushadi) ---
    bito_mcp_url: str = ""
    bito_api_token: str = field(default="", repr=False)
    bito_auth_header: str = "Authorization"
    bito_auth_scheme: str = "Bearer"
    bito_org_id: str = ""
    bito_responsible_ids: Tuple[str, ...] = ()
    bito_state: str = "new"
    bito_task_followup_type: str = ""
    bito_task_meeting_type: str = ""
    bito_dry_run: bool = False
    # --- Xavfsizlik ---
    env: str = "production"
    allow_insecure: bool = False
    webhook_host: str = "127.0.0.1"
    trust_proxy: bool = False
    manager_user_ids: Tuple[int, ...] = ()
    llm_daily_per_user: int = 150
    llm_concurrency: int = 12
    daily_token_budget: int = 6_000_000
    retention_days: int = 365
    max_user_text: int = 2000
    # --- Rejim va menejerni ulash ---
    mode: str = "auto"                      # auto: kalit bo'lsa Claude, aks holda shablon | llm | template
    manager_usernames: Tuple[str, ...] = ()   # shu Telegram username'li foydalanuvchi /start bossa menejer bo'lib ulanadi
    # --- Menejerga yetkazish ---
    relay_debounce: float = 0.0             # soniya: hech kim olmagan suhbatda mijozning ketma-ket xabarlari BITTA xabarga yig'iladi (0 = darhol)
    handoff_timeout_min: int = 15           # operator kutgan mijozga hech kim javob bermasa, shuncha daqiqadan keyin bot auditni davom ettiradi
    support_chat_id: int = 0                # Support guruhi: menejer botni guruhga qo'shsa yoki guruhda /start bossa avtomatik ulanadi (SUPPORT_CHAT_ID — qo'lda)
    # --- Guruhlarda BITO savol-javobi ---
    groups_open: bool = True                # GROUPS_OPEN=1: bot istalgan guruhda qoladi va BITO savollariga javob beradi (lid/karta/analitika — faqat xodimlar guruhida).
                                            # GROUPS_OPEN=0: eski qat'iy rejim — begona qo'shgan guruhdan 15 daqiqada chiqib ketadi
    group_auto_answer: bool = True          # GROUP_AUTO_ANSWER=1: bot guruhdagi xabarlarni ko'rsa (admin), mention'siz ANIQ savollarga ham javob beradi (juda ishonchli bo'lsa)


def get_settings(load_env: bool = True) -> Settings:
    if load_env:
        load_dotenv(ENV_PATH, override=True)
    mc = _s("MANAGER_CHAT_ID", "")
    return Settings(
        telegram_token=_s("TELEGRAM_BOT_TOKEN", ""),
        anthropic_key=_s("ANTHROPIC_API_KEY", ""),
        manager_chat_id=int(mc) if mc.lstrip("-").isdigit() else 0,
        model=_s("CORA_MODEL", "claude-opus-5-5"),
        effort=_s("CORA_EFFORT", "low"),
        fallbacks=_flag("CORA_FALLBACKS", "1"),
        report_lang=_s("MANAGER_REPORT_LANG", "uz"),
        db_path=_s("DB_PATH", str(ROOT / "data" / "cora.db")),
        enc_key=_s("CORA_ENC_KEY", ""),
        dev_coeffs=_flag("CORA_DEV_COEFFS", "0"),
        pdf_font=_s("PDF_FONT_PATH", ""),
        kb_path=_s("CORA_KB_PATH", str(ROOT / "data" / "admin_kb.json")),
        meta_verify_token=_s("META_VERIFY_TOKEN", ""),
        meta_app_secret=_s("META_APP_SECRET", ""),
        meta_page_token=_s("META_PAGE_TOKEN", ""),
        webhook_port=_int("WEBHOOK_PORT", 8080),
        admin_token=_s("ADMIN_TOKEN", ""),
        public_base_url=_s("PUBLIC_BASE_URL", "").rstrip("/"),
        crm_webhook_url=_s("CRM_WEBHOOK_URL", ""),
        crm_webhook_secret=_s("CRM_WEBHOOK_SECRET", ""),
        openai_key=_s("OPENAI_API_KEY", ""),
        bito_mcp_url=_s("BITO_MCP_URL", ""),
        bito_api_token=_s("BITO_API_TOKEN", ""),
        bito_auth_header=_s("BITO_AUTH_HEADER", "Authorization") or "Authorization",
        bito_auth_scheme=_s("BITO_AUTH_SCHEME", "Bearer"),
        bito_org_id=_s("BITO_ORGANIZATION_ID", ""),
        bito_responsible_ids=_ids("BITO_RESPONSIBLE_IDS"),
        bito_state=_s("BITO_SALE_ORDER_STATE", "new") or "new",
        bito_task_followup_type=_s("BITO_TASK_FOLLOWUP_TYPE_ID", ""),
        bito_task_meeting_type=_s("BITO_TASK_MEETING_TYPE_ID", ""),
        bito_dry_run=_flag("BITO_DRY_RUN", "0"),
        env=_s("CORA_ENV", "production").lower() or "production",
        allow_insecure=_flag("CORA_ALLOW_INSECURE", "0"),
        webhook_host=_s("WEBHOOK_HOST", "127.0.0.1") or "127.0.0.1",
        trust_proxy=_flag("TRUST_PROXY", "0"),
        manager_user_ids=tuple(int(x) for x in _ids("MANAGER_USER_IDS") if x.lstrip("-").isdigit()),
        llm_daily_per_user=_int("LLM_DAILY_PER_USER", 150),
        llm_concurrency=_int("LLM_CONCURRENCY", 12),
        daily_token_budget=_int("DAILY_TOKEN_BUDGET", 6_000_000),
        retention_days=_int("RETENTION_DAYS", 365),
        max_user_text=_int("MAX_USER_TEXT", 2000),
        mode=_s("CORA_MODE", "auto").lower(),
        manager_usernames=tuple(x.lstrip("@").lower() for x in _ids("MANAGER_USERNAMES")),
        relay_debounce=max(0.0, min(120.0, _float("RELAY_DEBOUNCE_SEC", 12.0))),
        handoff_timeout_min=max(1, _int("HANDOFF_TIMEOUT_MIN", 15)),
        support_chat_id=_int("SUPPORT_CHAT_ID", 0),
        groups_open=_flag("GROUPS_OPEN", "1"),
        group_auto_answer=_flag("GROUP_AUTO_ANSWER", "1"),
    )
