"""Skrinshot: «Boshlaymiz» va «Operator» tugmalari javob bermadi — hisobdagi suhbat operator rejimida qotib qolgan edi (bot jimgina e'tiborsiz qoldirardi).
Endi: xodim faol bo'lmasa /start va «Boshlaymiz» yangi auditni boshlaydi; xodim faol bo'lsa jim qolmay tushuntiriladi."""
import logging
import time

import pytest

from tests.test_cards_and_flow import cards, give_phone, say, tbot
from tests.test_integrations import make_lead, run
from tests.test_security_app import tg_user_cb
from tests.test_telegram import tg_update

HOLD = "Mutaxassis hozir siz bilan aloqada"
AGAIN = "allaqachon mutaxassisga yuborilgan"


def stuck_client(tmp_path, staff_ago=None, handoff_ago=3 * 3600, **kw):
    """Mijoz (Telegram id 5) operator so'ragan, menejer olgan, suhbat operator rejimida. staff_ago — xodim oxirgi amali (soniya oldin) yoki None."""
    cora, st, ctx = tbot(tmp_path, **kw)
    d = give_phone(st)
    cid = d["conv"]["id"]
    st.merge_slots(cid, {"name": "Rustam", "sector": "grocery", "_handoff_reason": "client_requested_operator"})
    st.update_conv(cid, status="handed_off", human_mode=1, manager_id=900, manager_name="Ali", handoff_ts=time.time() - handoff_ago,
                   last_bot_ts=time.time(), reported_ts=time.time() - handoff_ago, tier="B", score=50)
    if staff_ago is not None:
        st.kv_set(f"staff:{cid}", str(time.time() - staff_ago))
    return cora, st, ctx, cid


def convs(st):
    return st._q("SELECT id FROM conv WHERE contact_id=(SELECT id FROM contacts WHERE ext_id='5')")


# ======================================================================= qotib qolgan operator rejimi
def test_start_and_go_work_again_when_nobody_from_staff_is_active(tmp_path):
    cora, st, ctx, cid = stuck_client(tmp_path)                                   # xodim hech qachon amal qilmagan, so'rov 3 soat oldin
    assert not cora.human_hold(st.conv(cid))
    run(cora.cmd_start(tg_update(uid=5, text="/start"), ctx))
    assert len(convs(st)) == 1                                                    # bitta mijoz = bitta suhbat (yangi "lid" yo'q)
    chat, text, kw = cora.bot.sent[-1]
    assert "Rustam" in text and "eslayman" in text and kw["reply_markup"] is not None   # qaytgan mijoz: tanib, ismi bilan kutib oladi
    run(cora.on_callback(tg_user_cb("go:ru"), ctx))                               # «Начнём» — ENDI javob beradi
    assert "В каком городе" in cora.bot.sent[-1][1] and "Как вас зовут" not in cora.bot.sent[-1][1]   # ism va soha qayta so'ralmaydi


def test_old_greeting_button_after_a_stale_human_session_starts_a_fresh_audit_instead_of_staying_silent(tmp_path):
    cora, st, ctx, cid = stuck_client(tmp_path, staff_ago=2 * 3600)               # xodim 2 soat oldin yozgan
    n = len(cora.bot.sent)
    run(cora.on_callback(tg_user_cb("go"), ctx))                                  # skrinshot: «Boshlaymiz» — jim qolardi
    assert len(cora.bot.sent) == n + 1 and "Qaysi shaharda" in cora.bot.sent[-1][1]       # ism, soha ma'lum — keyingi savoldan
    assert st.conv(cid)["human_mode"] == 0 and st.conv(cid)["status"] == "reported" and len(convs(st)) == 1


def test_while_staff_is_active_go_explains_and_start_lets_the_client_leave(tmp_path):
    """Skrinshot: «suhbatni tugatib orqaga chiqmoqchiman, /start ishlamayapti» — /start har doim operator suhbatidan chiqaradi."""
    cora, st, ctx, cid = stuck_client(tmp_path, staff_ago=120)                    # xodim 2 daqiqa oldin yozgan
    assert cora.human_hold(st.conv(cid))
    run(cora.on_callback(tg_user_cb("go"), ctx))                                  # eski tugma — tushuntiradi
    assert HOLD in cora.bot.sent[-1][1] and st.conv(cid)["human_mode"] == 1
    say(cora, ctx, "Salom, kechirasiz")                                           # oddiy yozuv — xodimga ketadi
    assert any(c == -100 and "Salom, kechirasiz" in t for c, t, _ in cora.bot.sent)
    say(cora, ctx, "Pos nima")                                                    # aniq savol: xodimga ham ketadi, bot ham javob beradi
    assert any(c == -100 and "Pos nima" in t for c, t, _ in cora.bot.sent) and "POS" in cora.bot.sent[-1][1]
    run(cora.cmd_start(tg_update(uid=5, text="/start"), ctx))                     # chiqish
    assert st.conv(cid)["human_mode"] == 0 and len(convs(st)) == 1 and "Rustam" in cora.bot.sent[-1][1]
    assert any(c == -100 and "suhbatdan chiqdi" in t for c, t, _ in cora.bot.sent)


def test_a_fresh_operator_request_with_no_staff_yet_is_not_restarted_by_start(tmp_path):
    cora, st, ctx, cid = stuck_client(tmp_path, handoff_ago=120)                  # so'rov 2 daqiqa oldin, hali hech kim ko'rmagan
    run(cora.cmd_start(tg_update(uid=5, text="/start"), ctx))
    assert len(convs(st)) == 1 and st.conv(cid)["human_mode"] == 0                # /start — chiqish (o'sha suhbat, karta o'sha)


def test_done_or_rejected_leads_release_the_human_mode(tmp_path):
    cora, st, ctx, cid = stuck_client(tmp_path, staff_ago=60)                     # xodim hozir faol, lekin ish "Bajarildi"
    st.update_conv(cid, lead_status="done", done_ts=time.time())
    assert not cora.human_hold(st.conv(cid))
    st.merge_slots(cid, {"_tpl": {"done": True}})
    out = say(cora, ctx, "rahmat")                                                # endi xodimga "uzatilmaydi": bot javob beradi
    assert "Auditingiz yakunlangan" in out and st.conv(cid)["human_mode"] == 0
    assert not [x for x in cora.bot.sent if x[0] == -100 and x[1].startswith("💬")]


# ======================================================================= «Operator» tugmasi
def test_operator_pressed_twice_is_acknowledged_without_a_second_alert(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    give_phone(st)
    say(cora, ctx, "salom")
    run(cora.on_callback(tg_user_cb("op"), ctx))
    assert len(cards(cora)) == 1
    to_staff = len([x for x in cora.bot.sent if x[0] == -100])
    run(cora.on_callback(tg_user_cb("op"), ctx))                                  # darhol yana bosdi
    assert AGAIN in cora.bot.sent[-1][1] and len([x for x in cora.bot.sent if x[0] == -100]) == to_staff   # mijozga javob bor, xodimga takror ogohlantirish YO'Q
    cid = st.get_or_create("telegram", "5")["conv"]["id"]
    st.kv_set(f"op_alert:{cid}", str(time.time() - 3600))                         # 1 soat o'tdi: yana so'radi — xodim qayta ogohlantiriladi
    run(cora.on_callback(tg_user_cb("op"), ctx))
    assert "Darhol mutaxassisimizni ulayman" in cora.bot.sent[-1][1] or any("operator so'radi" in t for c, t, _ in cora.bot.sent if c == -100)


# ======================================================================= kuzatuv
def test_every_update_kind_is_logged_without_user_text_or_ids(tmp_path, caplog):
    cora, st, ctx = tbot(tmp_path)
    caplog.set_level(logging.INFO, logger="cora.bot")
    from types import SimpleNamespace as NS
    q = NS(data="go:ru", from_user=NS(id=5), message=NS(chat_id=5, message_id=1))
    upd = NS(callback_query=q, my_chat_member=None, message=None, effective_user=NS(id=5), effective_chat=NS(id=5, type="private"))
    run(cora._log_update(upd, ctx))
    m = NS(text="/start", contact=None)
    run(cora._log_update(NS(callback_query=None, my_chat_member=None, message=m), ctx))
    secret = NS(text="Mening telefonim +992900000000", contact=None)
    run(cora._log_update(NS(callback_query=None, my_chat_member=None, message=secret), ctx))
    lines = [r.getMessage() for r in caplog.records]
    assert lines == ["update callback:go", "update command:start", "update text"]
    assert "992" not in " ".join(lines) and "telefon" not in " ".join(lines)



def test_returning_client_is_recognised_not_treated_as_new(tmp_path):
    """«eski mijozni tanimayapti — 100 marta yangi mijoz sifatida qabul qilyapti»: /start ko'p marta bosilsa ham — bitta suhbat, bitta karta."""
    cora, st, ctx, cid = stuck_client(tmp_path)
    st.merge_slots(cid, {"city": "Xo'jand", "branches": 2, "employees": 7, "current_system": "excel", "pains": ["credit"]})
    for _ in range(5):
        run(cora.cmd_start(tg_update(uid=5, text="/start"), ctx))
    assert len(convs(st)) == 1 and st.conv(cid)["slots"]["city"] == "Xo'jand"       # yangi suhbat ham, yangi karta ham yo'q
    assert "Rustam" in cora.bot.sent[-1][1] and "eslayman" in cora.bot.sent[-1][1]
    run(cora.on_callback(tg_user_cb("pr"), ctx))                                    # alohida muammo — alohida karta, lekin tanilgan
    new = convs(st)[-1]["id"]
    s = st.conv(new)["slots"]
    assert new != cid and s["name"] == "Rustam" and s["city"] == "Xo'jand" and s["_prev_conv"] == cid and "pains" not in s
    assert not st.conv(new)["has_data"]
    from cora import report
    card = report.build_report(st.conv(new), st.contact_by_conv(new), "uz")
    assert f"conv#{cid}" in card and "Qaytgan mijoz" in card



def test_start_menu_for_a_returning_client_shows_requests_questions_and_languages(tmp_path):
    """«/start bosganda til tanlash, o'z jarayonlarini ko'rish, qo'shimcha savollarga javob — darrov yangi so'rov sifatida qabul qilmasin»."""
    from types import SimpleNamespace as NS
    cora, st, ctx, cid = stuck_client(tmp_path)
    st.update_conv(cid, human_mode=0, status="reported", manager_name="Ali Valiyev")
    t2 = st.new_conv(st.contact_by_conv(cid)["id"])["id"]
    st.merge_slots(t2, {"problem": "Kassada chek chiqmayapti"})
    st.update_conv(t2, reported_ts=time.time(), lead_status="done", svc_rating=5)
    n = len(convs(st))
    run(cora.cmd_start(tg_update(uid=5, text="/start"), ctx))
    text, mk = cora.bot.sent[-1][1], str(cora.bot.sent[-1][2]["reply_markup"])
    assert "Rustam" in text and all(d in mk for d in ("'my'", "'qq'", "'pr'", "'op'", "lang:ru", "lang:tj"))
    assert len(convs(st)) == n                                                       # hech qanday yangi so'rov ochilmadi
    run(cora.on_callback(tg_user_cb("my"), ctx))                                    # 📋 mening so'rovlarim
    t = cora.bot.sent[-1][1]
    assert "Kassada chek" in t and "⭐⭐⭐⭐⭐" in t and "Ali" in t
    run(cora.on_callback(tg_user_cb("qq"), ctx))                                    # ❓ savol berish → keyingi xabar savol
    m = len(cora.bot.sent)
    run(cora.on_text(tg_update(uid=5, text="ombor qoldig'i"), ctx))                  # savol belgisi yo'q — baribir savol deb olinadi
    assert len(cora.bot.sent) == m + 1 and "Ombor" in cora.bot.sent[-1][1]          # javob; audit savoli qo'shilmadi
