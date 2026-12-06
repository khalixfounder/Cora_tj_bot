"""Bitta-karta + holat (kutilmoqda/bajarildi), analitika, bildirishnoma rejimi, "qotib qolish" xatolarining oldini olish,
tojik+rus boshlanish, @username va WhatsApp havolasi. Hammasi foydalanuvchi skrinshotlaridagi holatlar asosida."""
import asyncio
import dataclasses
import datetime as dt
import time
from types import SimpleNamespace as NS

import pytest
from telegram import Bot, Update
from telegram.error import BadRequest

from cora import analytics, crm, report
from cora.bot import CoraBot, parse_mg
from cora.filters import RateLimiter
from cora.knowledge import AdminKB
from cora.profile import DESC, MANAGER_CMDS, setup_manager_menu
from cora.store import Store
from cora.template_brain import OPT, TemplateBrain, is_start_label
from tests.test_e2e import FakeRequest, kb_of as kb_of_text
from tests.test_integrations import make_gateway, make_lead, run, settings
from tests.test_security_app import tg_user_cb
from tests.test_telegram import cb_update, make, tg_update


def tbot(tmp_path, manager=-100, crm_url="", **skw):
    """Shablon rejimidagi bot. manager=0 — menejer hali ulanmagan."""
    cora, st, ctx = make(tmp_path, [], crm_url=crm_url)
    extra = {"manager_chat_id": manager, "manager_user_ids": (900,) if manager else (), **skw}
    cora.s = dataclasses.replace(cora.s, **extra)
    cora.brain = TemplateBrain(cora.s, st, cora.kb)
    cora.mode = "template"
    cora.limiter = RateLimiter(per_minute=10_000, min_gap=0)          # testlar ketma-ket yozadi: flood himoyasi aralashmasin
    return cora, st, ctx


def give_phone(st, uid="5", lang="uz", phone="+992900000000"):
    """Telefon MAJBURIY: operator so'rovi/hisobot faqat raqami bor mijozdan o'tadi — bu testlar uchun raqam avvaldan berilgan."""
    d = st.get_or_create("telegram", uid, "Mijoz", lang)
    st.update_contact(d["contact"]["id"], phone=phone)
    return d


def say(cora, ctx, text, uid=5, lang="uz"):
    u = tg_update(uid=uid, text=text)
    u.effective_user.language_code = lang
    run(cora.on_text(u, ctx))
    return cora.bot.sent[-1][1]


def opt(step, key, lang):
    return dict(OPT[step])[key][lang]


def cards(cora, chat=-100):
    return [x for x in cora.bot.sent if x[0] == chat and "LID" in x[1]]


# ======================================================================= "qotib qolish": menejer yo'q
def test_operator_without_manager_never_freezes_the_client(tmp_path):
    """Skrinshot: «Operator» bosilgan, menejer ulanmagan → keyin ism yozilganda bot indamay qolardi. Endi: halol izoh + audit davom etadi."""
    cora, st, ctx = tbot(tmp_path, manager=0, crm_url="https://crm.example/h")
    say(cora, ctx, "salom")
    ask = say(cora, ctx, "Operator")
    assert "telefon raqamingiz kerak" in ask                              # TELEFONSIZ operator ulanmaydi: avval raqam so'raladi
    assert st._q("SELECT count(*) c FROM outbox WHERE event NOT IN ('bot.notice','lead.message')")[0]["c"] == 0           # raqamsiz hech narsa CRM'ga ketmaydi
    reply = say(cora, ctx, "+992 90 123 45 67")                          # raqam yozildi → kutib turgan so'rov ENDI bajariladi
    cv = st.get_or_create("telegram", "5")["conv"]
    assert cv["human_mode"] == 0 and cv["status"] == "active" and cv["slots"]["_asked_operator"] is True
    assert "band" in reply and "Ismingiz" in reply                       # izoh + auditning keyingi savoli BITTA xabarda
    assert "ulanadi" not in reply and "Darhol" not in reply              # yolg'on va'da YO'Q
    assert say(cora, ctx, "Rustam").count("Qaysi sohada") == 1           # ism ENDI qabul qilinadi (avval jimgina "uzatilardi")
    assert st.conv(cv["id"])["slots"]["name"] == "Rustam"
    assert st.db.execute("SELECT event FROM outbox WHERE event NOT IN ('bot.notice','lead.message')").fetchone()["event"] == "lead.handoff"      # CRM/BITO'ga baribir yoziladi


def test_operator_command_and_button_without_manager_also_continue(tmp_path):
    cora, st, ctx = tbot(tmp_path, manager=0)
    give_phone(st)
    say(cora, ctx, "salom")
    run(cora.cmd_operator(tg_update(text="/operator"), ctx))
    assert "band" in cora.bot.sent[-1][1] and st.get_or_create("telegram", "5")["conv"]["human_mode"] == 0
    run(cora.on_callback(tg_user_cb("op"), ctx))
    assert st.get_or_create("telegram", "5")["conv"]["human_mode"] == 0


def test_two_unclear_answers_without_manager_skip_the_question_instead_of_freezing(tmp_path):
    cora, st, ctx = tbot(tmp_path, manager=0)
    give_phone(st, lang="ru")
    for t in ("привет", "Али", opt("sector", "grocery", "ru"), "Душанбе"):
        say(cora, ctx, t, lang="ru")
    say(cora, ctx, "ыыыыыы ???", lang="ru")                              # 1-noaniq javob (hajm so'ralgan)
    reply = say(cora, ctx, "???", lang="ru")                             # 2-noaniq: odatda operatorga o'tardi
    cv = st.get_or_create("telegram", "5")["conv"]
    assert cv["human_mode"] == 0 and cv["status"] == "active" and cv["slots"]["_skipped"] == ["size"]
    assert "заняты" in reply and "ведёте учёт" in reply                  # halol izoh + KEYINGI savol (hajm qayta so'ralmadi)
    assert "Не удалось" not in reply


def test_two_unclear_answers_with_manager_still_hand_off_and_send_one_card(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    give_phone(st, lang="ru")
    for t in ("привет", "Али", opt("sector", "grocery", "ru"), "Душанбе", "ыыыыыы ???", "???"):
        say(cora, ctx, t, lang="ru")
    cv = st.get_or_create("telegram", "5")["conv"]
    assert cv["human_mode"] == 1 and cv["status"] == "handed_off" and "специалиста" in cora.bot.sent[-3][1] + cora.bot.sent[-2][1] + cora.bot.sent[-1][1]
    assert len(cards(cora)) == 1 and "OPERATORGA" in cards(cora)[0][1]


def test_handoff_not_answered_resumes_the_audit_after_the_timeout(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    give_phone(st)
    say(cora, ctx, "salom")
    say(cora, ctx, "Rustam")
    say(cora, ctx, "Operator")                                           # menejer bor → inson rejimi
    cid = st.get_or_create("telegram", "5")["conv"]["id"]
    assert st.conv(cid)["human_mode"] == 1
    say(cora, ctx, "Hoy, bormisizlar?")                                  # mijoz yana yozdi (menejerga ketdi)
    st.update_conv(cid, last_user_ts=time.time() - 20 * 60, last_bot_ts=time.time() - 30 * 60)
    n = len(cora.bot.sent)
    run(cora.job_handoff_timeout(ctx))
    cv = st.conv(cid)
    assert cv["human_mode"] == 0 and cv["status"] == "active"
    msg = [t for c, t, _ in cora.bot.sent[n:] if c == 5]
    assert msg and "band" in msg[0] and "Qaysi sohada" in msg[0]
    n2 = len(cora.bot.sent)
    run(cora.job_handoff_timeout(ctx))                                   # ikkinchi marta: hech narsa qilmaydi
    assert len(cora.bot.sent) == n2


def test_handoff_timeout_ignores_claimed_recent_and_unanswered_by_client(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    ids = []
    for uid in (11, 12, 13):
        d = st.get_or_create("telegram", str(uid), f"M{uid}", "uz")
        st.update_conv(d["conv"]["id"], status="handed_off", human_mode=1, last_bot_ts=time.time() - 3000, last_user_ts=time.time() - 1200)
        ids.append(d["conv"]["id"])
    st.update_conv(ids[0], manager_id=900)                               # menejer olgan — uning javobgarligi
    st.update_conv(ids[1], last_user_ts=time.time() - 60)                # hali 15 daqiqa o'tmagan
    st.update_conv(ids[2], last_bot_ts=time.time() - 10)                 # mijoz operatordan KEYIN yozmagan
    run(cora.job_handoff_timeout(ctx))
    assert all(st.conv(i)["human_mode"] == 1 for i in ids) and cora.bot.sent == []


# ======================================================================= tugmalar
def test_start_button_label_is_never_taken_as_name_or_city(tmp_path):
    """Skrinshot: kartada ism «🚀 Boshlaymiz, o'zi», shahar «🚀 Boshlaymiz» edi."""
    cora, st, ctx = tbot(tmp_path)
    say(cora, ctx, "salom")                                              # ism so'raldi
    reply = say(cora, ctx, "🚀 Boshlaymiz")                              # eski «Boshlaymiz» tugmasi qayta bosildi
    cid = st.get_or_create("telegram", "5")["conv"]["id"]
    assert "Ismingiz" in reply and not st.conv(cid)["slots"].get("name")
    say(cora, ctx, "Rustam")
    say(cora, ctx, opt("sector", "grocery", "uz"))
    reply = say(cora, ctx, "🚀 Boshlaymiz")                              # shahar so'ralganda ham
    assert "Qaysi shaharda" in reply and not st.conv(cid)["slots"].get("city")
    assert is_start_label("🚀 Let's start") and is_start_label("Начнём") and not is_start_label("Boshqa")


def test_old_bad_slots_from_the_label_bug_are_asked_again(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    d = st.get_or_create("telegram", "5", "Rustam", "uz")
    st.merge_slots(d["conv"]["id"], {"name": "🚀 Boshlaymiz", "city": "🚀 Boshlaymiz"})
    assert "Ismingiz" in say(cora, ctx, "davom etamiz")


def test_stale_inline_button_after_a_restart_repeats_the_question(tmp_path):
    """Bot qayta ishga tushgach xotira (opts) tozalanadi: eski tugma bosilsa oldin JIM qolardi."""
    cora, st, ctx = tbot(tmp_path)
    say(cora, ctx, "salom")
    say(cora, ctx, "Rustam")                                             # sohalar tugmalari bilan so'raldi
    ctx.user_data.clear()                                                # qayta ishga tushish
    n = len(cora.bot.sent)
    run(cora.on_callback(tg_user_cb("b:2"), ctx))
    assert len(cora.bot.sent) == n + 1 and "eskirgan" in cora.bot.sent[-1][1] and "Qaysi sohada" in cora.bot.sent[-1][1]
    assert ctx.user_data["opts"]                                         # yangi tugmalar ro'yxatdan o'tdi
    assert not st.get_or_create("telegram", "5")["conv"]["slots"].get("sector")      # eski tugma tanlov SIFATIDA hisoblanmadi


def test_expired_callback_query_does_not_block_the_button_action(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    say(cora, ctx, "salom")
    say(cora, ctx, "Rustam")
    u = tg_user_cb("b:1")

    async def too_old(*a, **k):
        raise BadRequest("Query is too old and response timeout expired or query ID is invalid")
    u.callback_query.answer = too_old
    run(cora.on_callback(u, ctx))
    assert st.get_or_create("telegram", "5")["conv"]["slots"]["sector"] == "construction"


def test_button_presses_while_a_manager_is_in_the_chat_go_to_the_manager(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    say(cora, ctx, "salom")
    say(cora, ctx, "Rustam")
    cid = st.get_or_create("telegram", "5")["conv"]["id"]
    st.update_conv(cid, human_mode=1, status="handed_off", manager_id=900)
    cora._touch_staff(cid)                                                # xodim hozir suhbatda
    run(cora.on_callback(tg_user_cb("b:1"), ctx))
    assert not st.conv(cid)["slots"].get("sector")                       # bot tugmani "javob" deb olmadi
    assert any(c == -100 and "Qurilish" in t for c, t, _ in cora.bot.sent)
    n = len(cora.bot.sent)
    run(cora.on_callback(tg_user_cb("go"), ctx))                         # eski "Boshlaymiz": jim emas — xodim suhbatda ekanini aytadi, audit boshlanmaydi
    assert len(cora.bot.sent) == n + 1 and "Mutaxassis hozir siz bilan aloqada" in cora.bot.sent[-1][1]
    assert not st.get_or_create("telegram", "5")["conv"]["slots"].get("sector")


# ======================================================================= bitta karta + holat
def test_lead_card_is_one_message_edited_in_place_with_status_buttons(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid, final=True))
    assert len(cards(cora)) == 1 and "KUTILMOQDA" in cards(cora)[0][1] and "15 daqiqa" in cards(cora)[0][1]       # holat + A-lid ogohlantirishi kartaning o'zida
    mid = st.conv(cid)["report_msg_id"]
    assert cora.fwd_map[mid] == cid and st.conv(cid)["card_stage"] == "final" and st.conv(cid)["reported_ts"]
    sent_before = len(cora.bot.sent)

    run(cora.on_callback(cb_update(f"mg:claim:{cid}", msg_id=mid), ctx))                 # ✋ Olaman
    assert len(cora.bot.sent) == sent_before                                             # yangi xabar YO'Q — karta joyida yangilandi
    chat, edited_id, text, kw = cora.bot.edits[-1]
    assert (chat, edited_id) == (-100, mid) and "Olgan: Manager Ali" in text and "KUTILMOQDA" in text
    assert [b.callback_data for b in kw["reply_markup"].inline_keyboard[0]] == [f"mg:done:{cid}"]       # olingach: [✅ Bajarildi] birinchi
    assert st.conv(cid)["claimed_ts"]

    run(cora.on_callback(cb_update(f"mg:done:{cid}", msg_id=mid), ctx))                  # ✅ Bajarildi
    text, kw = cora.bot.edits[-1][2], cora.bot.edits[-1][3]
    assert "BAJARILDI" in text and "KUTILMOQDA" not in text and st.conv(cid)["lead_status"] == "done" and st.conv(cid)["done_ts"]
    assert [b.callback_data for row in kw["reply_markup"].inline_keyboard for b in row] == [f"mg:pend:{cid}"]

    run(cora.on_callback(cb_update(f"mg:pend:{cid}", msg_id=mid), ctx))                  # ↩️ Kutilmoqdaga qaytarish
    assert st.conv(cid)["lead_status"] == "pending" and st.conv(cid)["done_ts"] is None and "KUTILMOQDA" in cora.bot.edits[-1][2]
    assert len(cora.bot.sent) == sent_before and cora.bot.deleted == []


def test_done_without_claim_claims_automatically_and_reject_shows_reasons_in_the_card(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid))
    mid = st.conv(cid)["report_msg_id"]
    run(cora.on_callback(cb_update(f"mg:done:{cid}", msg_id=mid), ctx))
    c = st.conv(cid)
    assert c["manager_name"] == "Manager Ali" and c["claimed_ts"] and c["lead_status"] == "done"
    run(cora.on_callback(cb_update(f"mg:pend:{cid}", msg_id=mid), ctx))
    n_sent = len(cora.bot.sent)
    run(cora.on_callback(cb_update(f"mg:rej:{cid}", msg_id=mid), ctx))                   # sabab tugmalari shu kartaning o'zida
    markup = cb_update.edits[-1][0][0]
    assert [b.callback_data for row in markup.inline_keyboard for b in row][:4] == [f"mg:rr:{cid}:{r}" for r in ("price", "unfit", "spam", "other")]
    assert len(cora.bot.sent) == n_sent
    run(cora.on_callback(cb_update(f"mg:rr:{cid}:price", msg_id=mid), ctx))
    assert st.conv(cid)["lead_status"] == "rejected" and st.conv(cid)["status"] == "rejected"
    assert "RAD ETILGAN" in cora.bot.edits[-1][2] and "Narx" in cora.bot.edits[-1][2]
    assert st.db.execute("SELECT reason FROM outcomes").fetchone()["reason"] == "price"
    run(cora.on_callback(cb_update(f"mg:pend:{cid}", msg_id=mid), ctx))                  # rad etilgan lid ham qaytariladi
    assert st.conv(cid)["lead_status"] == "pending" and st.conv(cid)["status"] == "reported"


def test_old_card_button_never_touches_a_new_conversation_with_the_same_number(tmp_path):
    """Baza tozalangach (yoki suhbat o'chirilgach) raqamlar #1 dan qayta boshlanadi: eski kartaning tugmasi yangi mijozga tegmasin."""
    cora, st, ctx = tbot(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid))
    mid, created = st.conv(cid)["report_msg_id"], st.conv(cid)["created"]
    old = cb_update(f"mg:done:{cid}", msg_id=mid)
    old.callback_query.message.date = dt.datetime.fromtimestamp(created - 86400, dt.timezone.utc)     # karta suhbatdan 1 kun OLDIN
    run(cora.on_callback(old, ctx))
    assert st.conv(cid)["lead_status"] == "pending" and not st.conv(cid)["manager_id"]
    assert "eskirgan" in cb_update.answers[-1][0][0]
    fresh = cb_update(f"mg:done:{cid}", msg_id=mid)
    fresh.callback_query.message.date = dt.datetime.fromtimestamp(created + 5, dt.timezone.utc)       # o'z kartasi: odatdagidek ishlaydi
    run(cora.on_callback(fresh, ctx))
    assert st.conv(cid)["lead_status"] == "done"


def test_partial_card_is_replaced_by_the_final_one_so_one_card_remains(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    cid = make_lead(st)
    st.update_conv(cid, tier="B", status="active")
    run(cora.do_report(cid, handoff_reason="client_requested_operator", final=False))
    first = st.conv(cid)["report_msg_id"]
    assert st.conv(cid)["card_stage"] == "partial" and len(cards(cora)) == 1
    run(cora.do_report(cid, final=True))                                                 # audit tugadi
    second = st.conv(cid)["report_msg_id"]
    assert cora.bot.deleted == [(-100, first)] and second != first and st.conv(cid)["card_stage"] == "final"
    assert len(cards(cora)) == 2 and st.conv(cid)["reported_ts"]                         # (birinchisi o'chirilgan: chatda bittasi qoladi)


def test_operator_request_on_an_existing_card_edits_it_and_adds_one_short_alert(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid))
    run(cora.on_callback(cb_update(f"mg:done:{cid}", msg_id=st.conv(cid)["report_msg_id"]), ctx))
    cora.bot.sent.clear()
    run(cora.do_report(cid, handoff_reason="client_requested_operator"))
    assert len(cora.bot.sent) == 1 and "operator so'radi" in cora.bot.sent[0][1] and "LID" not in cora.bot.sent[0][1]     # qisqa ogohlantirish
    assert "OPERATORGA" in cora.bot.edits[-1][2] and "KUTILMOQDA" in cora.bot.edits[-1][2] and st.conv(cid)["lead_status"] == "pending"   # qayta ochildi


def test_deleted_card_is_sent_again_instead_of_failing(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid))

    async def gone(*a, **k):
        raise BadRequest("Message to edit not found")
    cora.bot.edit_message_text = gone
    run(cora.on_callback(cb_update(f"mg:claim:{cid}", msg_id=st.conv(cid)["report_msg_id"]), ctx))
    assert len(cards(cora)) == 2 and "Olgan" in cards(cora)[-1][1]                     # menejer kartani o'chirgan edi — yangisi yuborildi


def test_show_button_jumps_to_the_existing_card(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid))
    mid = st.conv(cid)["report_msg_id"]
    run(cora.on_callback(cb_update(f"mg:show:{cid}"), ctx))
    chat, text, kw = cora.bot.sent[-1]
    assert chat == -100 and text.startswith("👆") and kw["reply_to_message_id"] == mid and len(cards(cora)) == 1


@pytest.mark.parametrize("data,ok", [("mg:done:5", True), ("mg:pend:5", True), ("mg:back:5", True), ("mg:show:5", True), ("mg:rr:5:price", True),
                                     ("mg:done:5:x", False), ("mg:rr:5", False), ("mg:rr:5:hack", False), ("mg:show:0", False),
                                     ("mg:done:abc", False), ("mg:del:5", False), ("mg:show:99999999999", False)])
def test_manager_callback_parser_is_strict_for_new_actions(data, ok):
    assert (parse_mg(data) is not None) == ok


# ======================================================================= menejerning javobi / mijoz xabarlari
def test_manager_reply_on_the_card_takes_over_the_conversation(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid))
    mid = st.conv(cid)["report_msg_id"]
    msg = NS(text="Salom, men Ali", reply_to_message=NS(message_id=mid), from_user=NS(id=900, full_name="Ali"), reply_text=lambda *a, **k: asyncio.sleep(0))
    run(cora._manager_message(NS(message=msg, effective_chat=NS(id=-100, type="supergroup")), ctx))
    cv = st.conv(cid)
    assert cv["human_mode"] == 1 and cv["manager_id"] == 900 and cv["manager_name"] == "Ali" and cv["claimed_ts"]
    to_client = [t for c, t, _ in cora.bot.sent if c == 77]
    assert to_client[-2].startswith("👨‍💼") and to_client[-1] == "Salom, men Ali"          # avval "mutaxassis qo'shildi", keyin xabar
    assert "suhbatda" in cora.bot.edits[-1][2] and "reply" in cora.bot.edits[-1][2]      # kartada holat + qanday yozish ko'rsatmasi


def test_client_messages_arrive_as_one_message_and_get_one_delivery_ack(tmp_path):
    cora, st, ctx = tbot(tmp_path, relay_debounce=0.05)
    cid = make_lead(st)
    run(cora.do_report(cid))
    st.update_conv(cid, human_mode=1, status="handed_off", last_bot_ts=time.time() - 1000)

    async def burst():
        ct = st.contact_by_conv(cid)
        for word in ("birinchi", "ikkinchi", "uchinchi"):
            await cora.relay_to_managers(st.conv(cid), ct, word)
        await asyncio.sleep(0.25)
    run(burst())
    relays = [t for c, t, _ in cora.bot.sent if c == -100 and t.startswith("💬")]
    assert len(relays) == 1 and "• birinchi" in relays[0] and "• uchinchi" in relays[0]
    assert len([t for c, t, _ in cora.bot.sent if c == 77 and "yetkazildi" in t]) == 1           # "yetkazildi" belgisi bir marta
    assert st.conv(cid)["last_user_ts"] > time.time() - 5                                       # faollik hisobga olindi


def test_a_claimed_conversation_relays_instantly_without_batching(tmp_path):
    cora, st, ctx = tbot(tmp_path, relay_debounce=30)
    cid = make_lead(st)
    run(cora.do_report(cid))
    st.update_conv(cid, human_mode=1, status="handed_off", manager_id=900, last_bot_ts=time.time())
    run(cora.relay_to_managers(st.conv(cid), st.contact_by_conv(cid), "salom"))
    assert any(c == -100 and "salom" in t and t.startswith("💬") for c, t, _ in cora.bot.sent)
    assert not [t for c, t, _ in cora.bot.sent if c == 77]                                       # menejer yaqinda yozgan — ack kerak emas


# ======================================================================= analitika + bildirishnoma
def test_analytics_and_pending_are_manager_only_and_buttons_switch_period(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid))
    run(cora.cmd_analytics(tg_update(uid=900, chat=-100, ctype="supergroup", text="/analytics"), ctx))
    chat, text, kw = cora.bot.sent[-1]
    assert chat == -100 and "CORA analitika" in text and "Bugun" in text and "Kutilmoqda: <b>1</b>" in text
    assert [b.callback_data for b in kw["reply_markup"].inline_keyboard[0]] == ["an:today", "an:7", "an:30", "an:all"]
    n = len(cora.bot.sent)
    run(cora.cmd_analytics(tg_update(uid=5, chat=5, text="/analytics"), ctx))                    # begona foydalanuvchi
    run(cora.cmd_pending(tg_update(uid=5, chat=5, text="/pending"), ctx))
    assert len(cora.bot.sent) == n
    run(cora.on_callback(cb_update("an:7"), ctx))
    assert "7 kun" in cb_update.edits[-1][0][0]
    run(cora.on_callback(cb_update("an:pending"), ctx))
    assert "Kutilayotgan lidlar" in cb_update.edits[-1][0][0] and f"mg:show:{cid}" in str(cb_update.edits[-1][1]["reply_markup"])
    k = len(cb_update.edits)
    run(cora.on_callback(cb_update("an:7", uid=555), ctx))                                       # begona tugma bosdi
    run(cora.on_callback(cb_update("an:hack"), ctx))
    assert len(cb_update.edits) == k


def test_analytics_numbers_follow_card_status_changes(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid))
    mid = st.conv(cid)["report_msg_id"]
    d = analytics.compute(st, 0)
    assert d["leads"] == 1 and d["status"] == {"pending": 1, "done": 0, "rejected": 0} and d["a_total"] == 1
    run(cora.on_callback(cb_update(f"mg:done:{cid}", msg_id=mid), ctx))
    d = analytics.compute(st, 0)
    assert d["status"]["done"] == 1 and d["done_pct"] == 100 and d["avg_done_min"] is not None and d["a_claimed_15"] == 1
    assert "Menejerlar" in analytics.format_text(d, "all", "uz") and "Manager Ali" in analytics.format_text(d, "all", "uz")


def test_daily_digest_is_one_message_with_analytics_and_pending_leads(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid))
    cora.bot.sent.clear()
    run(cora.job_digest(ctx))
    assert len(cora.bot.sent) == 1
    chat, text, kw = cora.bot.sent[0]
    assert chat == -100 and "CORA analitika" in text and "Kutilayotgan lidlar" in text and f"#{cid}" in text
    assert f"mg:show:{cid}" in [b.callback_data for row in kw["reply_markup"].inline_keyboard for b in row]


def test_notify_modes_silence_cards_except_a_leads_and_operator_requests(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    run(cora.cmd_settings(tg_update(uid=900, chat=-100, ctype="supergroup", text="/settings"), ctx))
    assert "Har bir lid ovoz bilan" in cora.bot.sent[-1][1]
    run(cora.on_callback(cb_update("ns:a"), ctx))                                                # 🟢 faqat A-lid ovozli
    assert st.kv_get("notify_mode") == "a" and "Faqat A-lid" in cb_update.edits[-1][0][0]
    b = make_lead(st)
    st.update_conv(b, tier="B")
    run(cora.do_report(b))
    assert cora.bot.sent[-1][2]["disable_notification"] is True                                  # B-lid: ovozsiz (karta chatda turadi)
    a = give_phone(st, "78", phone="+992900000078")["conv"]["id"]
    st.merge_slots(a, {"name": "Ali", "sector": "grocery"})
    st.update_conv(a, tier="A", score=80)
    run(cora.do_report(a))
    assert cora.bot.sent[-1][2]["disable_notification"] is False                                 # A-lid: ovozli
    c = give_phone(st, "79", phone="+992900000079")["conv"]["id"]
    st.merge_slots(c, {"name": "Vali", "sector": "grocery"})
    st.update_conv(c, tier="C", score=20)
    run(cora.do_report(c, handoff_reason="client_requested_operator"))
    assert cora.bot.sent[-1][2]["disable_notification"] is False                                 # operator kutayotgan mijoz: har doim ovozli
    run(cora.on_callback(cb_update("ns:q", uid=555), ctx))                                       # begona o'zgartira olmaydi
    assert st.kv_get("notify_mode") == "a"
    run(cora.on_callback(cb_update("ns:q"), ctx))
    assert st.kv_get("notify_mode") == "q"


# ======================================================================= tojik + rus boshlanish
def test_start_screen_is_tajik_plus_russian_even_for_english_telegram(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    u = tg_update(uid=5, text="/start")
    u.effective_user.language_code = "en"
    run(cora.cmd_start(u, ctx))
    chat, text, kw = cora.bot.sent[-1]
    assert "Салом" in text and ("Привет" in text or "Здравствуйте" in text) and "Hi!" not in text and "Salom" not in text
    cbs = [(b.text, b.callback_data) for row in kw["reply_markup"].inline_keyboard for b in row]
    assert [d for _, d in cbs] == ["go:tj", "go:ru", "lang:uz", "lang:ru", "op", "pr"] and "Шурӯъ" in cbs[0][0] and "Начнём" in cbs[1][0]
    assert "🇷🇺 Русский" in cbs[3][0] and not any("English" in t for t, _ in cbs)               # «English» o'rniga «Русский» (bozor: TJ + RU)
    run(cora.on_callback(tg_user_cb("go:ru"), ctx))                                              # 🚀 Начнём → ruscha savollar
    assert st.get_or_create("telegram", "5")["contact"]["lang"] == "ru" and "Как вас зовут" in cora.bot.sent[-1][1]
    u6 = tg_update(uid=6, text="/start")
    u6.effective_user.language_code = "uz"
    run(cora.cmd_start(u6, ctx))
    run(cora.on_callback(tg_user_cb("go:tj", uid=6, chat=6), ctx))                               # 🚀 Шурӯъ → tojikcha savollar
    assert st.get_or_create("telegram", "6")["contact"]["lang"] == "tj" and "Номатонро" in cora.bot.sent[-1][1]
    run(cora.on_callback(tg_user_cb("go:xx", uid=6, chat=6), ctx))                               # soxta til kodi e'tiborsiz
    assert st.get_or_create("telegram", "6")["contact"]["lang"] == "tj"


def test_bot_description_shown_before_start_is_tajik_plus_russian_for_every_interface_language():
    for lang in (None, "uz", "en"):
        full, short = DESC[lang]
        assert "ёрдамчии рақамии" in full and "цифровой консультант" in full and "CORA is" not in full       # screenshot: avval inglizcha edi
        assert len(full) <= 512 and len(short) <= 120 and "Салом" not in short
    assert "цифровой консультант" in DESC["ru"][0] and "ёрдамчии" not in DESC["ru"][0]
    assert "ёрдамчии" in DESC["tg"][0] and "цифровой" not in DESC["tg"][0]


def test_manager_menu_is_set_for_the_manager_chat_only():
    class MBot:
        def __init__(self):
            self.calls = []

        async def set_my_commands(self, commands, scope=None, **kw):
            self.calls.append(([c.command for c in commands], scope.chat_id))
    b = MBot()
    assert run(setup_manager_menu(b, 900)) is True
    assert b.calls == [([c for c, _ in MANAGER_CMDS], 900)] and {"analytics", "pending", "settings"} <= set(b.calls[0][0])
    assert all(len(c) <= 32 and len(d) <= 256 for c, d in MANAGER_CMDS)


# ======================================================================= karta mazmuni: @username, WhatsApp, eski xatolar
def test_card_shows_telegram_username_and_whatsapp_link_and_stores_username_safely(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    u = tg_update(uid=77, text="salom")
    u.effective_user.username = "rustam_k"
    run(cora.on_text(u, ctx))
    assert st.get_or_create("telegram", "77")["contact"]["username"] == "rustam_k"
    cid = make_lead(st)
    run(cora.do_report(cid))
    card = cards(cora)[0][1]
    assert '<a href="https://t.me/rustam_k">@rustam_k</a>' in card and '<a href="https://wa.me/992900000000">' in card
    evil = tg_update(uid=78, text="salom")
    evil.effective_user.username = 'x"><script>'                                                 # Telegram bunday bermaydi, lekin ishonmaymiz
    run(cora.on_text(evil, ctx))
    assert st.get_or_create("telegram", "78")["contact"]["username"] is None


def test_card_without_username_or_phone_degrades_gracefully():
    st = Store(":memory:")
    d = st.get_or_create("telegram", "321", "Mijoz", "uz")
    st.merge_slots(d["conv"]["id"], {"name": "Mijoz", "sector": "grocery"})
    cv, ct = st.conv(d["conv"]["id"]), st.contact_by_conv(d["conv"]["id"])
    text = report.build_report(cv, ct, "uz", None, "telegram")
    assert 'tg://user?id=321' in text and "wa.me" not in text                                    # username/telefon yo'q — Telegram profili havolasi
    ig = report.build_report(cv, dict(ct, channel="instagram"), "uz", None, "instagram")
    assert "tg://" not in ig and "t.me" not in ig


def test_card_hides_old_button_label_name_and_raw_source_tag():
    st = Store(":memory:")
    cid = make_lead(st)
    st.merge_slots(cid, {"name": "🚀 Boshlaymiz", "city": "🚀 Boshlaymiz", "calc": {"annual_loss_display": "15 000", "sources": {"loss": "client"}}})
    text = report.build_report(st.conv(cid), st.contact_by_conv(cid), "uz", None, "telegram")
    assert "Boshlaymiz" not in text and "loss:client" not in text and "mijoz aytgan raqam asosida" in text


# ======================================================================= Meta va haqiqiy PTB
def test_meta_operator_without_manager_keeps_the_dialog_going(tmp_path):
    calls = []
    gw, cora, st = make_gateway(tmp_path, [], calls)
    cora.s = dataclasses.replace(cora.s, manager_chat_id=0, manager_user_ids=())
    cora.brain = TemplateBrain(cora.s, st, cora.kb)
    cora.limiter = RateLimiter(per_minute=10_000, min_gap=0)
    for mid, text in (("m1", "Salom"), ("m2", "operator")):
        run(gw.on_message({"kind": "message", "channel": "instagram", "sender": "U1", "text": text, "attachments": [], "mid": mid}))
    texts = [c[1]["message"]["text"] for c in calls]
    assert any("рақами телефони шумо лозим аст" in t for t in texts)                             # TELEFONSIZ: avval raqam so'raladi (tojikcha: til aniqlanmagan)
    run(gw.on_message({"kind": "message", "channel": "instagram", "sender": "U1", "text": "+992 90 123 45 67", "attachments": [], "mid": "m3"}))
    texts = [c[1]["message"]["text"] for c in calls]
    assert any("банд" in t and "Номатонро" in t for t in texts)                                  # raqamdan keyin: izoh + keyingi savol
    assert st.get_or_create("instagram", "U1")["conv"]["human_mode"] == 0


def test_real_ptb_operator_without_manager_then_pairing_and_in_place_status_edit(tmp_path):
    """Haqiqiy PTB marshrutlash: menejer ulanmagan → «Operator» → ism baribir qabul qilinadi; so'ng @khalix_cvo ulanadi va karta joyida yangilanadi."""
    s = settings(tmp_path, anthropic_key="", mode="template", manager_chat_id=0, manager_user_ids=(), manager_usernames=("khalix_cvo",))
    st, kb = Store(":memory:"), AdminKB(s.kb_path)
    cora = CoraBot(s, st, kb, TemplateBrain(s, st, kb), crm=crm.Crm(st, ""))
    fr = FakeRequest()
    app = cora.build(bot=Bot("123456:ABC-DEF", request=fr))
    cora.limiter = RateLimiter(per_minute=10_000, min_gap=0)
    n = {"i": 0}

    def uid_msg(text, uid, username):
        n["i"] += 1
        m = {"message_id": n["i"], "date": int(time.time()), "chat": {"id": uid, "type": "private"},
             "from": {"id": uid, "is_bot": False, "first_name": "X", "username": username, "language_code": "uz"}, "text": text}
        if text.startswith("/"):
            m["entities"] = [{"type": "bot_command", "offset": 0, "length": len(text.split()[0])}]
        return {"update_id": n["i"], "message": m}

    def cb(data, uid, username, msg_id=1):
        n["i"] += 1
        return {"update_id": n["i"], "callback_query": {"id": str(n["i"]), "chat_instance": "c", "data": data,
                "from": {"id": uid, "is_bot": False, "first_name": "X", "username": username, "language_code": "uz"},
                "message": {"message_id": msg_id, "date": int(time.time()), "chat": {"id": uid, "type": "private"}, "text": "x"}}}

    async def feed(*updates):
        for u in updates:
            await app.process_update(Update.de_json(u, app.bot))

    async def go():
        await app.initialize()
        await feed(uid_msg("/start", 777, "client1"))
        assert "Салом" in fr.sent()[-1]["text"] and "Привет" in fr.sent()[-1]["text"]                  # (test KB'da A/B variant: "Привет A/B")
        await feed(cb("op", 777, "client1"))                                                     # 🙋 Operator — menejer hali ulanmagan, telefon ham yo'q
        assert "telefon raqamingiz kerak" in fr.sent()[-1]["text"]                               # avval RAQAM so'raladi
        assert kb_of_text(fr.sent()[-1])["keyboard"][0][0]["request_contact"] is True            # Telegram kontakt tugmasi bilan
        await feed({"update_id": 9100, "message": {"message_id": 910, "date": int(time.time()), "chat": {"id": 777, "type": "private"},
                    "from": {"id": 777, "is_bot": False, "first_name": "X", "username": "client1", "language_code": "uz"},
                    "contact": {"phone_number": "+992 90 123 45 67", "first_name": "X", "user_id": 777}}})
        assert "band" in fr.sent()[-1]["text"] and "Ismingiz" in fr.sent()[-1]["text"]           # raqamdan keyin: izoh + audit davomi
        await feed(uid_msg("Rustam", 777, "client1"))                                            # ISM QABUL QILINDI (avval bot indamay qolardi)
        assert "Qaysi sohada" in fr.sent()[-1]["text"]
        await feed(uid_msg("/start", 900, "khalix_cvo"))                                         # menejer ulandi
        assert cora.s.manager_chat_id == 900 and any(n_ == "setMyCommands" for n_, _ in fr.calls)
        cid = make_lead(st)
        await cora.do_report(cid)
        card_id = st.conv(cid)["report_msg_id"]
        before = len(fr.sent())
        await feed(cb(f"mg:claim:{cid}", 900, "khalix_cvo", msg_id=card_id))
        assert len(fr.sent()) == before and fr.sent("editMessageText")                           # joyida tahrirlandi, yangi xabar yo'q
        assert "Olgan" in fr.sent("editMessageText")[-1]["text"]
        await feed(uid_msg("/analytics", 900, "khalix_cvo"))
        assert "CORA analitika" in fr.sent()[-1]["text"]
        await app.shutdown()
    run(go())
