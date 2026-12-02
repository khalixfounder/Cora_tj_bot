"""CORA AI ishga tushirish: .venv/bin/python run.py   (boshqarish: scripts/botctl.sh)"""
import logging
import sys

from cora.secure import ensure_env_secrets, install_logging


def main() -> None:
    install_logging()          # log'larda tokenlar yashirinadi; httpx/telegram URL loglari o'chiriladi
    from cora.config import ENV_PATH, get_settings
    filled = ensure_env_secrets(str(ENV_PATH))
    if filled:
        logging.warning("Yangi maxfiy qiymatlar .env ga yozildi: %s. .env NI ZAXIRALANG — CORA_ENC_KEY yo'qolsa "
                        "shifrlangan ma'lumotni qayta tiklab bo'lmaydi!", ", ".join(filled))
    s = get_settings()

    from cora import doctor
    from cora.bito import BitoSink
    from cora.bot import CoraBot
    from cora.crm import Crm
    from cora.factory import build_brain
    from cora.knowledge import AdminKB
    from cora.meta import MetaGateway
    from cora.profile import setup_bot_profile, setup_manager_menu, setup_support_menu
    from cora.server import WebServer
    from cora.store import Store
    from telegram.error import TelegramError

    try:
        store = Store(s.db_path, s.enc_key)
    except Exception as e:   # noqa: BLE001 — masalan, noto'g'ri shifrlash kaliti
        sys.exit(f"❌ Baza ochilmadi ({type(e).__name__}). CORA_ENC_KEY va DB_PATH ni tekshiring: python -m cora.doctor")
    checks = doctor.run_checks(s, store)
    print(doctor.format_report(checks))
    if any(c.level == "fail" for c in checks) and not s.allow_insecure:
        sys.exit("\n❌ Jiddiy xavfsizlik muammolari bor — avval tuzating (yoki faqat sinov uchun CORA_ALLOW_INSECURE=1).")
    if not s.telegram_token:
        sys.exit("❌ TELEGRAM_BOT_TOKEN berilmagan")

    migrated = store.encrypt_existing()
    if migrated:
        logging.info("%d ta eski yozuv shifrlandi", migrated)
    kb = AdminKB(s.kb_path)
    bito = BitoSink(s, store)
    for err in bito.errors:
        logging.error("BITO: %s", err)
    crm = Crm(store, s.crm_webhook_url, s.crm_webhook_secret, bito=bito)
    brain = build_brain(s, store, kb)
    cora = CoraBot(s, store, kb, brain, crm=crm)
    meta = MetaGateway(s, store, cora)
    cora.meta = meta if meta.enabled else None
    server = WebServer(s, store, kb, cora, meta)

    async def post_init(app):
        try:
            await server.start()
        except OSError as e:     # port band bo'lsa ham bot ishlayveradi (faqat admin panel/Meta webhook o'chadi)
            logging.error("Veb-server ishga tushmadi (%s) — Telegram boti ishlashda davom etadi", e.strerror or type(e).__name__)
        try:                              # profil/menyu — bezak: internet uzilsa bot shu sababli O'CHMASIN (keyingi ishga tushishda yangilanadi)
            n = await setup_bot_profile(app.bot)
            logging.info("Bot profili yangilandi (%d chaqiruv)", n)
            if cora.s.manager_chat_id:        # menejer chatida /analytics /pending /settings menyusi
                await setup_manager_menu(app.bot, cora.s.manager_chat_id)
            if cora.s.support_chat_id:        # Support guruhida ham buyruqlar menyusi
                await setup_support_menu(app.bot, cora.s.support_chat_id)
        except TelegramError as e:
            logging.warning("Bot profili/menyusi o'rnatilmadi (%s) — bot ishlashda davom etadi", type(e).__name__)

    async def post_shutdown(app):
        await server.stop()

    app = cora.build()
    app.post_init, app.post_shutdown = post_init, post_shutdown
    mgr = f"@{', @'.join(s.manager_usernames)} (/start bosganda ulanadi)" if (s.manager_usernames and not cora.s.manager_chat_id) \
        else (f"chat {cora.s.manager_chat_id}" if cora.s.manager_chat_id else "yo'q")
    logging.info("CORA AI ishga tushdi: rejim=%s, model=%s, menejer=%s, bito=%s%s, meta=%s, stt=%s, webhook=%s, admin=%s",
                 "JARVIS (Claude)" if brain.mode == "llm" else "SHABLON (kalit yo'q)", s.model, mgr, crm.bito_enabled,
                 "/dry-run" if s.bito_dry_run else "", bool(cora.meta), cora.stt.enabled, bool(s.crm_webhook_url), bool(s.admin_token))
    # faqat kerakli yangilanish turlari — hujum yuzasi kichik.
    # bootstrap_retries=-1: ishga tushishda internet/Telegram yo'q bo'lsa (Mac uyg'ongan zahoti, DNS xatosi) bot O'CHMAYDI — tarmoq qaytguncha kutadi
    # (PTB 22 da sukut 0 — bitta TimedOut butun botni o'chirib qo'yardi; noto'g'ri token kabi tarmoqdan boshqa xatoda baribir darhol to'xtaydi)
    app.run_polling(drop_pending_updates=True, allowed_updates=["message", "callback_query", "my_chat_member"], bootstrap_retries=-1)


if __name__ == "__main__":
    main()
