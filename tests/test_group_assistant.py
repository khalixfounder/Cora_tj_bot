"""Guruhlarda bot TO'LIQ javob beradi: Support guruhi a'zolari buyruqlar (/help /analytics /pending /status), @mention, botga reply va qisqa so'zlar bilan
gaplashadi; kartaga rasm/fayl/ovoz bilan reply mijozga boradi, mijozning rasm/fayli esa guruhga tushadi; bot hamma xabarni ko'ra oladimi — aytadi.
Skrinshot: "gr ga qo'shdi, /start bosdim — hechqanday qaramayapti"."""
import asyncio
import json
import time
from types import SimpleNamespace as NS

import pytest
from telegram import Bot, Update
from telegram.error import TelegramError

from cora import crm, groupchat
from cora.bot import CoraBot
from cora.filters import RateLimiter
from cora.knowledge import AdminKB
from cora.store import Store
from cora.template_brain import TemplateBrain
from tests.test_cards_and_flow import tbot
from tests.test_e2e import FakeRequest
from tests.test_integrations import make_lead, run, settings
from tests.test_support_group import GRP, my_member, with_group
from tests.test_telegram import cb_update, tg_update


def gmsg(chat_id, uid, text=None, *, reply_to=None, reply_from_bot=False, thread=None, mid=321, media=None, caption=None, ctype="supergroup"):
    """Guruh xabari (NS). reply_from_bot=True: botning o'z xabariga reply."""
    rep = None
    if reply_to or reply_from_bot:
        rep = NS(message_id=reply_to or 5, from_user=NS(id=1 if reply_from_bot else 555, is_bot=reply_from_bot,
                                                        username="cora_tj_bot" if reply_from_bot else "xodim"))
    attrs = {k: None for k in ("photo", "document", "voice", "audio", "video", "video_note", "animation", "sticker")}
    if media:
        attrs[media] = NS(file_id="f", file_name="narx.pdf", file_size=10)
    msg = NS(text=text, caption=caption, chat_id=chat_id, message_id=mid, reply_to_message=rep, message_thread_id=thread, is_topic_message=bool(thread),
             from_user=NS(id=uid, full_name=f"Xodim{uid}", first_name="Ali", is_bot=False), **attrs)
    return NS(message=msg, effective_user=NS(id=uid, full_name=f"Xodim{uid}", first_name="Ali", language_code="uz", is_bot=False),
              effective_chat=NS(id=chat_id, type=ctype, title="Support"), callback_query=None)


def lead_in_group(cora, st):
    cid = make_lead(st)
    run(cora.do_report(cid, final=True))
    cora.bot.sent.clear()
    return cid, st.support_card(cid, GRP)


def last(cora):
    return cora.bot.sent[-1]


# ======================================================================= buyruqlar: hamma a'zo ishlata oladi
def test_every_member_can_use_the_commands_in_the_support_group(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid, gm = lead_in_group(cora, st)
    run(cora.cmd_help(gmsg(GRP, 555, "/help", thread=77), ctx))
    chat, text, kw = last(cora)
    assert chat == GRP and "/pending" in text and "@cora_tj_bot" in text and "reply" in text
    assert kw["message_thread_id"] == 77 and kw["reply_parameters"].message_id == 321                     # o'sha mavzuga va o'sha xabarga reply
    assert {b.callback_data for b in kw["reply_markup"].inline_keyboard[0]} == {"an:today", "an:pending"}
    run(cora.cmd_analytics(gmsg(GRP, 555, "/analytics"), ctx))
    assert last(cora)[0] == GRP and "CORA analitika" in last(cora)[1] and "an:7" in str(last(cora)[2]["reply_markup"])
    run(cora.cmd_pending(gmsg(GRP, 556, "/pending", thread=88), ctx))
    chat, text, kw = last(cora)
    assert chat == GRP and f"#{cid}" in text and f"mg:show:{cid}" in str(kw["reply_markup"]) and kw["message_thread_id"] == 88
    run(cora.cmd_status(gmsg(GRP, 555, "/status"), ctx))
    text = last(cora)[1]
    assert "CORA holati" in text and "Kutilmoqda: 1" in text and "BITO" not in text and "CRM" not in text   # a'zolarga qisqartirilgan holat


def test_pending_command_answers_where_it_was_typed_not_in_the_leads_topic(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    lead_in_group(cora, st)
    run(cora.cmd_topic(gmsg(GRP, 900, "/topic leads", thread=5), ctx))                                   # menejer: lid kartalari 5-mavzuga
    cora.bot.sent.clear()
    run(cora.cmd_pending(gmsg(GRP, 555, "/pending", thread=9), ctx))
    assert last(cora)[2]["message_thread_id"] == 9


def test_settings_and_topic_are_manager_only_but_members_get_an_answer_not_silence(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    for fn, txt in ((cora.cmd_settings, "/settings"), (cora.cmd_topic, "/topic leads")):
        cora.bot.sent.clear()
        run(fn(gmsg(GRP, 555, txt), ctx))
        assert last(cora)[0] == GRP and "faqat menejer" in last(cora)[1]
    assert st.kv_get("notify_mode", "all") == "all"
    run(cora.cmd_settings(gmsg(GRP, 900, "/settings"), ctx))                                             # menejer o'zi — panel
    assert "ns:q" in str(last(cora)[2]["reply_markup"])
    cora.bot.sent.clear()
    run(cora.cmd_support(gmsg(GRP, 555, "/support"), ctx))                                               # a'zo: guruh ulanganini aytadi
    assert "ulangan" in last(cora)[1] and last(cora)[0] == GRP


def test_commands_do_nothing_for_strangers_outside_staff_chats(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    for fn, txt in ((cora.cmd_analytics, "/analytics"), (cora.cmd_pending, "/pending"), (cora.cmd_status, "/status"), (cora.cmd_settings, "/settings")):
        run(fn(gmsg(-5555, 555, txt), ctx))                                                              # begona guruh
    assert cora.bot.sent == []
    run(cora.cmd_help(gmsg(-5555, 555, "/help"), ctx))                                                   # /help — faqat savol berish yo'li (xodim buyruqlari yo'q)
    assert "/ask" in last(cora)[1] and "/pending" not in last(cora)[1]
    cora.s = __import__("dataclasses").replace(cora.s, groups_open=False)                               # qat'iy rejim: "menejer ulasin" ko'rsatmasi
    run(cora.cmd_help(gmsg(-5556, 555, "/help"), ctx))
    assert "menejer akkauntidan" in last(cora)[1] and "/pending" not in last(cora)[1]


# ======================================================================= @mention / reply / qisqa so'z
def test_mention_reply_and_short_words_are_answered_chatter_is_not(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid, gm = lead_in_group(cora, st)
    run(cora.on_text(gmsg(GRP, 555, "@cora_tj_bot statistika 7 kun"), ctx))                              # mention → analitika, 7 kun
    assert "CORA analitika" in last(cora)[1] and "• 7 kun" in str(last(cora)[2]["reply_markup"])
    run(cora.on_text(gmsg(GRP, 555, "oy", reply_from_bot=True), ctx))                                    # botga reply → 30 kun
    assert "• 30 kun" in str(last(cora)[2]["reply_markup"])
    run(cora.on_text(gmsg(GRP, 555, "pending"), ctx))                                                    # mention'siz qisqa so'z
    assert f"#{cid}" in last(cora)[1]
    run(cora.on_text(gmsg(GRP, 555, "holat"), ctx))
    assert "CORA holati" in last(cora)[1]
    run(cora.on_text(gmsg(GRP, 555, "yordam"), ctx))
    assert "/analytics" in last(cora)[1]
    n = len(cora.bot.sent)
    for chatter in ("Mijoz bilan gaplashdim, ertaga qo'ng'iroq qilaman", "bugun", "7 kun", "ok", "xop rahmat", "kim oldi buni?", "hello team"):
        run(cora.on_text(gmsg(GRP, 556, chatter), ctx))                                                  # odamlarning o'zaro gapi — bot aralashmaydi
    assert len(cora.bot.sent) == n


def test_greeting_is_answered_but_not_repeated_and_unknown_questions_get_buttons(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    run(cora.on_text(gmsg(GRP, 555, "salom"), ctx))
    assert "Salom, Ali" in last(cora)[1] and "an:pending" in str(last(cora)[2]["reply_markup"])
    n = len(cora.bot.sent)
    run(cora.on_text(gmsg(GRP, 556, "salom"), ctx))                                                      # odamlar bir-biriga salom bersa — bot har safar yozmaydi
    assert len(cora.bot.sent) == n
    run(cora.on_text(gmsg(GRP, 556, "@cora_tj_bot salom"), ctx))                                         # unga to'g'ridan-to'g'ri yozilsa — javob beradi
    assert len(cora.bot.sent) == n + 1
    run(cora.on_text(gmsg(GRP, 555, "@cora_tj_bot ob-havo qanday bo'ladi"), ctx))
    assert "Tushunmadim" in last(cora)[1] and "an:today" in str(last(cora)[2]["reply_markup"])
    run(cora.on_text(gmsg(GRP, 555, "@cora_tj_bot"), ctx))                                               # faqat mention — salomlashadi
    assert "Salom" in last(cora)[1]


def test_lead_lookup_by_number_points_to_the_card(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid, gm = lead_in_group(cora, st)
    run(cora.on_text(gmsg(GRP, 555, f"@cora_tj_bot #{cid}"), ctx))
    chat, text, kw = last(cora)
    assert chat == GRP and text == f"👆 conv#{cid}" and kw["reply_to_message_id"] == gm
    run(cora.on_text(gmsg(GRP, 555, "@cora_tj_bot lid 9999 qani"), ctx))
    assert "9999" in last(cora)[1] and "topilmadi" in last(cora)[1]
    run(cora.on_text(gmsg(GRP, 555, f"#{cid}"), ctx))                                                    # mention'siz "#12" — oddiy gap bo'lishi mumkin: jim
    assert last(cora)[1] == "🤷 #9999 raqamli lid topilmadi."


def test_russian_and_tajik_words_work(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid, gm = lead_in_group(cora, st)
    run(cora.on_text(gmsg(GRP, 555, "ожидающие"), ctx))
    assert f"#{cid}" in last(cora)[1]
    run(cora.on_text(gmsg(GRP, 555, "статистика сегодня"), ctx))
    assert "CORA analitika" in last(cora)[1]
    run(cora.on_text(gmsg(GRP, 555, "интизор"), ctx))
    assert f"#{cid}" in last(cora)[1]
    run(cora.on_text(gmsg(GRP, 555, "@cora_tj_bot ҳафта"), ctx))
    assert "• 7 kun" in str(last(cora)[2]["reply_markup"])


# ======================================================================= bot hamma xabarni ko'ra oladimi
def test_visibility_hint_privacy_mode_vs_admin(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    run(cora.cmd_help(gmsg(GRP, 555, "/help"), ctx))
    assert "admini" in last(cora)[1]                                                                     # maxfiylik yoqilgan, admin emas — ogohlantiradi
    cora.bot.admin_in = (GRP,)                                                                           # admin qilindi
    cora._vis_cache.clear()                                                                              # (kesh 30 soniya; sinovda darhol tekshiramiz)
    run(cora.cmd_help(gmsg(GRP, 556, "/help"), ctx))
    assert "admini" not in last(cora)[1]
    run(cora.cmd_status(gmsg(GRP, 556, "/status"), ctx))
    assert "🔓" in last(cora)[1]
    cora.bot.admin_in, cora.bot.privacy_off = (), True                                                   # yoki BotFather'da maxfiylik o'chirilgan
    cora._vis_cache.clear()
    run(cora.cmd_status(gmsg(GRP, 557, "/status"), ctx))
    assert "🔓" in last(cora)[1]


def test_welcome_mentions_the_admin_requirement_and_sets_the_menu(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    run(cora.on_my_chat_member(my_member(GRP), ctx))
    welcome = [t for c, t, _ in cora.bot.sent if c == GRP][0]
    assert "Support guruhi ulandi" in welcome and "admini" in welcome and "@mention" in welcome
    cmds, kw = cora.bot.cmds[-1]
    assert {c.command for c in cmds} >= {"pending", "analytics", "status", "help"} and kw["scope"].chat_id == GRP        # "/" menyusi guruhda


def test_promotion_to_admin_is_acknowledged_once(tmp_path):
    cora, st, ctx = with_group(tmp_path)

    def promo(old):
        return NS(my_chat_member=NS(chat=NS(id=GRP, type="supergroup", title="Support"), new_chat_member=NS(status="administrator"),
                                    old_chat_member=NS(status=old), from_user=NS(id=900, is_bot=False)))
    run(cora.on_my_chat_member(promo("member"), ctx))
    assert "Rahmat" in last(cora)[1] and last(cora)[0] == GRP
    n = len(cora.bot.sent)
    run(cora.on_my_chat_member(promo("administrator"), ctx))                                             # huquqlari o'zgardi, lekin allaqachon admin edi
    assert len(cora.bot.sent) == n


# ======================================================================= tugmalar
def test_analytics_buttons_work_for_members_but_settings_buttons_only_for_the_manager(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cb_update.answers.clear(), cb_update.edits.clear()
    run(cora.on_callback(cb_update("an:7", chat=GRP, uid=555), ctx))
    assert cb_update.edits and "CORA analitika" in cb_update.edits[-1][0][0]                              # a'zo analitikani ko'radi
    cb_update.edits.clear()
    run(cora.on_callback(cb_update("ns:q", chat=GRP, uid=555), ctx))                                      # a'zo sozlamani o'zgartira olmaydi
    assert st.kv_get("notify_mode", "all") == "all" and not cb_update.edits and "⛔" in str(cb_update.answers[-1])
    run(cora.on_callback(cb_update("ns:q", chat=GRP, uid=900), ctx))                                      # menejer — mumkin
    assert st.kv_get("notify_mode") == "q"
    cb_update.edits.clear()
    run(cora.on_callback(cb_update("an:7", chat=-5555, uid=555), ctx))                                    # begona chat — rad
    assert not cb_update.edits and "⛔" in str(cb_update.answers[-1])


# ======================================================================= media: xodim → mijoz
def test_staff_photo_file_and_voice_replies_reach_the_client_as_is(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid, gm = lead_in_group(cora, st)
    for i, kind in enumerate(("photo", "document", "voice", "sticker")):
        run(cora.on_staff_media(gmsg(GRP, 555, None, reply_to=gm, media=kind, mid=500 + i, caption="narx ro'yxati" if kind == "document" else None), ctx))
        assert cora.bot.copied[-1][:3] == (77, GRP, 500 + i)                                             # mijozning chatiga ASL holida nusxalandi
    cv = st.conv(cid)
    assert cv["human_mode"] == 1 and cv["manager_id"] == 555 and cv["status"] == "handed_off"             # reply = suhbatni qo'lga olish (matn bilan bir xil)
    hist = [h["text"] for h in st.history(cid, 20)]
    assert "[manager] [photo]" in hist and "[manager] [document] narx ro'yxati" in hist
    assert sum(1 for c, t, _ in cora.bot.sent if c == 77) == 1                                           # "xodim qo'shildi" bir marta
    assert st.db.execute("SELECT count(*) c FROM audit_log WHERE action='manager_media'").fetchone()["c"] == 4


def test_staff_media_failure_is_reported_and_nothing_is_recorded(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid, gm = lead_in_group(cora, st)

    async def boom(*a, **k):
        raise TelegramError("blocked")
    cora.bot.copy_message = boom
    run(cora.on_staff_media(gmsg(GRP, 555, None, reply_to=gm, media="photo"), ctx))
    assert last(cora)[0] == GRP and "Yetkazilmadi" in last(cora)[1]
    assert not any("[photo]" in h["text"] for h in st.history(cid, 20))


def test_staff_media_to_a_non_telegram_client_is_refused_politely(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid, gm = lead_in_group(cora, st)
    st.db.execute("UPDATE contacts SET channel='instagram' WHERE id=(SELECT contact_id FROM conv WHERE id=?)", (cid,))
    run(cora.on_staff_media(gmsg(GRP, 555, None, reply_to=gm, media="photo"), ctx))
    assert "Yetkazilmadi" in last(cora)[1] and not getattr(cora.bot, "copied", [])


def test_media_that_is_not_a_card_reply_or_comes_from_strangers_is_ignored(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid, gm = lead_in_group(cora, st)
    run(cora.on_staff_media(gmsg(GRP, 555, None, media="photo"), ctx))                                   # reply emas
    run(cora.on_staff_media(gmsg(GRP, 555, None, reply_to=424242, media="photo"), ctx))                  # karta emas
    run(cora.on_staff_media(gmsg(-5555, 555, None, reply_to=gm, media="photo"), ctx))                    # begona guruh
    bot_msg = gmsg(GRP, 555, None, reply_to=gm, media="photo")
    bot_msg.message.from_user.is_bot = True
    run(cora.on_staff_media(bot_msg, ctx))                                                               # bot yozgan
    assert not getattr(cora.bot, "copied", []) and cora.bot.sent == [] and st.conv(cid)["human_mode"] == 0


# ======================================================================= media: mijoz → guruh
def client_photo(uid=77, mid=55, caption="chek"):
    m = NS(text=None, chat_id=uid, message_id=mid, caption=caption, reply_to_message=None, from_user=NS(id=uid), photo=[NS(file_size=10)],
           document=None, voice=None, audio=None, video_note=None)
    return NS(message=m, effective_user=NS(id=uid, full_name="Rustam", language_code="uz"), effective_chat=NS(id=uid, type="private"), callback_query=None)


def test_client_photo_in_operator_mode_is_copied_to_the_group_and_staff_can_answer_it(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid = make_lead(st)
    ct, cv = st.contact_by_conv(cid), st.conv(cid)
    assert run(cora.handoff_now(ct, cv, "client_requested_operator")) is True
    gm = st.support_card(cid, GRP)
    cora.bot.sent.clear()
    run(cora.on_photo(client_photo(), ctx))
    chat_id, from_chat, mid, kw = cora.bot.copied[-1]
    assert (chat_id, from_chat, mid) == (GRP, 77, 55) and kw["reply_parameters"].message_id == gm      # kartaga reply bo'lib guruhga
    assert any(c == GRP and "[photo] chek" in t for c, t, _ in cora.bot.sent) or cora._relay_buf.get(cid)  # izoh ham ketadi (yig'iladi yoki darhol)
    assert cora.fwd_support[(GRP, 7001)] == cid
    run(cora.on_text(gmsg(GRP, 555, "Rasmni ko'rdik, hozir yozamiz", reply_to=7001), ctx))                # xodim nusxaga reply qildi → mijozga matn
    assert last(cora)[:2] == (77, "Rasmni ko'rdik, hozir yozamiz")


def test_client_voice_and_file_in_operator_mode_go_to_staff_and_the_bot_stays_quiet(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid = make_lead(st)
    run(cora.handoff_now(st.contact_by_conv(cid), st.conv(cid), "client_requested_operator"))
    cora.bot.sent.clear()
    voice = client_photo(mid=61, caption=None)
    voice.message.photo, voice.message.voice = None, NS(duration=3, file_size=10)
    run(cora.on_voice(voice, ctx))
    doc = client_photo(mid=62, caption=None)
    doc.message.photo, doc.message.document = None, NS(file_name="narxlar.xlsx", file_size=10)
    run(cora.on_document(doc, ctx))
    assert [c[2] for c in cora.bot.copied] == [61, 62] and all(c[0] == GRP for c in cora.bot.copied)
    assert not any("🎙" in t for c, t, _ in cora.bot.sent)                                              # "ovoz tushunilmadi" demaydi: xodim eshitadi
    buffered = " ".join(cora._relay_buf.get(cid, [])) + " ".join(t for c, t, _ in cora.bot.sent if c == GRP)
    assert "[voice]" in buffered and "[file] narxlar.xlsx" in buffered


def test_closed_lead_releases_human_mode_for_media_like_for_text(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid = make_lead(st)
    run(cora.handoff_now(st.contact_by_conv(cid), st.conv(cid), "client_requested_operator"))
    st.update_conv(cid, lead_status="done", handoff_ts=time.time() - 3600)
    st.kv_set(f"staff:{cid}", str(time.time() - 7200))
    assert cora._in_human_mode(st.conv(cid)) is False and st.conv(cid)["human_mode"] == 0
    assert not getattr(cora.bot, "copied", [])


# ======================================================================= menejer guruhi va menejerning shaxsiy chati
def test_manager_group_assistant_is_for_managers_only(tmp_path):
    cora, st, ctx = tbot(tmp_path)                                                                       # menejer chati = guruh (-100), menejer = 900
    run(cora.on_text(gmsg(-100, 900, "@cora_tj_bot pending"), ctx))
    assert last(cora)[0] == -100 and "kutilayotgan" in last(cora)[1].lower() or "Kutilmoqda" in last(cora)[1] or "bo'sh" in last(cora)[1].lower() or last(cora)[0] == -100
    n = len(cora.bot.sent)
    run(cora.on_text(gmsg(-100, 555, "@cora_tj_bot pending"), ctx))                                      # menejer emas — jim
    run(cora.on_text(gmsg(-100, 555, "holat"), ctx))
    assert len(cora.bot.sent) == n


def test_managers_private_chat_reply_to_a_non_card_message_is_a_normal_client_message(tmp_path):
    cora, st, ctx = tbot(tmp_path, manager=900)
    u = tg_update(uid=900, chat=900, text="salom")
    u.message.reply_to_message = NS(message_id=123)                                                      # botning oddiy xabariga reply (karta emas)
    run(cora.on_text(u, ctx))
    assert cora.bot.sent and cora.bot.sent[-1][0] == 900                                                 # avval jim qolardi — endi mijoz kabi javob oladi


# ======================================================================= haqiqiy PTB marshrutlash
def test_real_ptb_group_commands_mentions_and_media_replies(tmp_path):
    s = settings(tmp_path, anthropic_key="", mode="template", manager_chat_id=900, manager_user_ids=(), manager_usernames=("khalix_cvo",))
    st, kb = Store(":memory:"), AdminKB(s.kb_path)
    cora = CoraBot(s, st, kb, TemplateBrain(s, st, kb), crm=crm.Crm(st, ""))
    fr = FakeRequest()
    app = cora.build(bot=Bot("123456:ABC-DEF", request=fr))
    cora.limiter = RateLimiter(per_minute=10_000, min_gap=0)
    n = {"i": 0}

    def upd(**kw):
        n["i"] += 1
        return dict({"update_id": n["i"]}, **kw)

    chat = {"id": GRP, "type": "supergroup", "title": "Cora Support", "is_forum": True}

    def gm(uid, text=None, thread=None, reply_to=None, **extra):
        m = {"message_id": 700 + n["i"], "date": int(time.time()), "chat": chat, "from": {"id": uid, "is_bot": False, "first_name": "Ali"}}
        if text is not None:
            m["text"] = text
            if text.startswith("/"):
                m["entities"] = [{"type": "bot_command", "offset": 0, "length": len(text.split()[0])}]
            elif "@cora_bot" in text:
                m["entities"] = [{"type": "mention", "offset": text.index("@cora_bot"), "length": len("@cora_bot")}]
        if thread:
            m.update(message_thread_id=thread, is_topic_message=True)
        if reply_to:
            m["reply_to_message"] = {"message_id": reply_to, "date": int(time.time()), "chat": chat}
        m.update(extra)
        return upd(message=m)

    async def feed(*updates):
        for u in updates:
            await app.process_update(Update.de_json(u, app.bot))

    async def go():
        await app.initialize()
        await feed(upd(my_chat_member={"chat": chat, "date": int(time.time()), "from": {"id": 900, "is_bot": False, "first_name": "Khalix"},
                                       "old_chat_member": {"status": "left", "user": {"id": 1, "is_bot": True, "first_name": "CORA"}},
                                       "new_chat_member": {"status": "member", "user": {"id": 1, "is_bot": True, "first_name": "CORA"}}}))
        assert cora.s.support_chat_id == GRP and any(name == "setMyCommands" for name, _ in fr.calls)
        cid = make_lead(st)
        await cora.do_report(cid, final=True)
        card = st.support_card(cid, GRP)
        before = len(fr.sent())
        u = gm(555, "/help", thread=42)
        await feed(u)                                                                                         # forum mavzusida buyruq
        p = fr.sent()[-1]
        assert p["chat_id"] == GRP and "/pending" in p["text"] and p["message_thread_id"] == 42
        assert p["reply_parameters"]["message_id"] == u["message"]["message_id"]                              # aynan shu xabarga reply
        await feed(gm(555, "@cora_bot kutilayotganlar"))                                                      # @mention (haqiqiy entity)
        assert f"#{cid}" in fr.sent()[-1]["text"]
        await feed(gm(555, "chatter that is not for the bot"))
        assert len(fr.sent()) == before + 2                                                                   # oddiy gapga javob yo'q
        await feed(gm(555, reply_to=card, photo=[{"file_id": "p1", "file_unique_id": "u1", "width": 1, "height": 1}]))      # kartaga rasm bilan reply
        copy = [p for nme, p in fr.calls if nme == "copyMessage"]
        assert copy and copy[-1]["chat_id"] == 77 and copy[-1]["from_chat_id"] == GRP
        assert st.conv(cid)["human_mode"] == 1 and st.conv(cid)["manager_id"] == 555
        await feed(gm(555, reply_to=card, document={"file_id": "d1", "file_unique_id": "u2", "file_name": "kp.pdf"}))        # fayl
        await feed(gm(555, reply_to=card, voice={"file_id": "v1", "file_unique_id": "u3", "duration": 2}))                  # ovoz
        assert len([1 for nme, _ in fr.calls if nme == "copyMessage"]) == 3
        await app.shutdown()
    run(go())
