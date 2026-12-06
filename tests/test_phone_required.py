"""TELEFON RAQAMI MAJBURIY: raqamsiz lid yoki operator so'rovi menejerga, Support guruhiga va CRM/BITO'ga MUTLAQO tushmaydi
(skrinshot: conv#8 raqamsiz «C-LID 0/100» bo'lib kelgan). Raqam kelguncha operator ulanmaydi; audit raqamsiz tugamaydi."""
import time
from types import SimpleNamespace as NS

import pytest
from telegram import ReplyKeyboardMarkup, ReplyKeyboardRemove

from cora.template_brain import OPT
from tests.test_cards_and_flow import cards, give_phone, opt, say, tbot
from tests.test_integrations import R, make_lead, run
from tests.test_security_app import tg_user_cb
from tests.test_support_group import GRP, my_member
from tests.test_telegram import make, tg_update
from tests.test_template_mode import mk
from tests.test_template_mode import say as tsay

PHONE_ASK = "telefon raqamingiz kerak"


def contact_update(phone="+992 90 123 45 67", uid=5):
    msg = NS(contact=NS(phone_number=phone, user_id=uid), text=None, caption=None, reply_to_message=None, from_user=NS(id=uid, full_name="Rustam", is_bot=False))
    return NS(message=msg, effective_user=NS(id=uid, full_name="Rustam", language_code="uz", is_bot=False), effective_chat=NS(id=uid, type="private"),
              callback_query=None)


def nothing_reached_staff(cora, st):
    """Menejerga/guruhga karta ham, CRM navbati ham, inson rejimi ham yo'q."""
    cv = st.get_or_create("telegram", "5")["conv"]
    assert cv["human_mode"] == 0 and cv["status"] != "handed_off" and cv["reported_ts"] is None
    assert not [x for x in cora.bot.sent if x[0] in (-100, GRP)] and st._q("SELECT count(*) c FROM outbox WHERE event NOT IN ('bot.notice','lead.message')")[0]["c"] == 0


# ======================================================================= operator so'rovi
@pytest.mark.parametrize("how", ["word", "typo", "command", "button"])
def test_operator_request_without_a_phone_asks_for_the_number_and_reaches_nobody(tmp_path, how):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    run(cora.on_my_chat_member(my_member(GRP), ctx))
    cora.bot.sent.clear()
    say(cora, ctx, "salom")
    if how == "word":
        say(cora, ctx, "Operator")
    elif how == "typo":
        say(cora, ctx, "opertor")                                                  # skrinshot: imlo xatosi ham operator so'rovi
    elif how == "command":
        run(cora.cmd_operator(tg_update(text="/operator"), ctx))
    else:
        run(cora.on_callback(tg_user_cb("op"), ctx))
    chat, text, kw = [x for x in cora.bot.sent if x[0] == 5][-1]
    assert PHONE_ASK in text and "Darhol" not in text                              # yolg'on «ulayman» yo'q
    assert isinstance(kw["reply_markup"], ReplyKeyboardMarkup) and kw["reply_markup"].keyboard[0][0].request_contact is True       # Telegram kontakt tugmasi
    nothing_reached_staff(cora, st)
    assert st.get_or_create("telegram", "5")["conv"]["slots"]["_handoff_pending"]["reason"] == "client_requested_operator"


def test_non_phone_texts_and_old_buttons_keep_asking_and_never_connect(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    say(cora, ctx, "salom")
    say(cora, ctx, "Rustam")                                                       # sohalar tugmalari bilan so'raldi
    say(cora, ctx, "operator")
    for junk in ("yo'q", "keyinroq", "123", "men bilan bog'lanmang", "-", "skip"):
        out = say(cora, ctx, junk)
        assert "Telefon raqamisiz mutaxassis siz bilan bog'lana olmaydi" in out
    run(cora.on_callback(tg_user_cb("b:1"), ctx))                                  # eski audit tugmasi ham raqamni qayta so'raydi (javob bo'lib ketmaydi)
    assert "Telefon raqamisiz" in cora.bot.sent[-1][1] and not st.get_or_create("telegram", "5")["conv"]["slots"].get("sector")
    nothing_reached_staff(cora, st)


@pytest.mark.parametrize("how", ["typed", "contact_button"])
def test_the_number_completes_the_pending_operator_request(tmp_path, how):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    run(cora.on_my_chat_member(my_member(GRP), ctx))
    cora.bot.sent.clear()
    say(cora, ctx, "salom")
    say(cora, ctx, "operator")
    if how == "typed":
        say(cora, ctx, "+992 90 123 45 67")
    else:
        run(cora.on_contact(contact_update(), ctx))
    cv = st.get_or_create("telegram", "5")["conv"]
    assert st.get_or_create("telegram", "5")["contact"]["phone"] == "+992901234567"
    assert cv["human_mode"] == 1 and cv["status"] == "handed_off" and "_handoff_pending" not in cv["slots"]
    assert any(c == 5 and "Darhol mutaxassisimizni ulayman" in t for c, t, _ in cora.bot.sent)                     # endi ulandi
    assert any(isinstance(kw.get("reply_markup"), ReplyKeyboardRemove) or t == "✅" for c, t, kw in cora.bot.sent if c == 5)     # kontakt tugmasi olib tashlandi
    mgr, grp = cards(cora, -100), cards(cora, GRP)
    assert len(mgr) == 1 and len(grp) == 1 and "+992901234567" in mgr[0][1] and "OPERATORGA" in grp[0][1]     # karta RAQAM bilan, ikkala joyga
    assert st._q("SELECT event FROM outbox WHERE event NOT IN ('bot.notice','lead.message')")[0]["event"] == "lead.handoff"
    n = len(cora.bot.sent)
    say(cora, ctx, "Hoy, bormisizlar?")                                            # endi inson rejimi: xabar guruhga ketadi
    assert any(c == GRP and t.startswith("💬") for c, t, _ in cora.bot.sent[n:])


def test_a_client_with_a_phone_is_connected_immediately(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    give_phone(st)
    say(cora, ctx, "salom")
    say(cora, ctx, "operator")
    to_client = " ".join(t for c, t, _ in cora.bot.sent if c == 5)
    assert "Darhol mutaxassisimizni ulayman" in to_client and PHONE_ASK not in to_client
    assert len(cards(cora)) == 1


def test_claude_or_template_handoffs_without_a_phone_also_ask_first_then_connect(tmp_path):
    """Ikki marta noaniq javob → odatda operatorga o'tadi; raqamsiz — avval raqam so'raladi."""
    cora, st, ctx = tbot(tmp_path)
    for t in ("привет", "Али", opt("sector", "grocery", "ru"), "Душанбе", "ыыыыыы ???", "???"):
        say(cora, ctx, t, lang="ru")
    cv = st.get_or_create("telegram", "5")["conv"]
    assert "номер телефона" in cora.bot.sent[-1][1] and cv["human_mode"] == 0 and cv["slots"]["_handoff_pending"]["reason"] == "unclear_answers_x2"
    assert not cards(cora)
    say(cora, ctx, "+992 90 123 45 67", lang="ru")
    cv = st.get_or_create("telegram", "5")["conv"]
    assert cv["human_mode"] == 1 and len(cards(cora)) == 1 and "OPERATORGA" in cards(cora)[0][1]


def test_without_a_manager_the_number_comes_first_then_the_honest_note_and_the_audit_continues(tmp_path):
    cora, st, ctx = tbot(tmp_path, manager=0)
    say(cora, ctx, "salom")
    assert PHONE_ASK in say(cora, ctx, "operator")
    out = say(cora, ctx, "+992 90 123 45 67")
    assert "band" in out and "Ismingiz" in out and st.get_or_create("telegram", "5")["conv"]["human_mode"] == 0


# ======================================================================= hisobot: raqamsiz hech qachon
def test_report_without_a_phone_is_blocked_everywhere(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    run(cora.on_my_chat_member(my_member(GRP), ctx))
    cora.bot.sent.clear()
    d = st.get_or_create("telegram", "321", "Raqamsiz", "uz")
    cid = d["conv"]["id"]
    st.merge_slots(cid, {"name": "Raqamsiz", "sector": "grocery", "city": "Dushanbe", "pains": ["credit"]})
    st.update_conv(cid, tier="A", score=90, status="ready")
    run(cora.do_report(cid, final=True))
    run(cora.do_report(cid, handoff_reason="client_requested_operator"))
    assert not cora.bot.sent and st._q("SELECT count(*) c FROM outbox WHERE event NOT IN ('bot.notice','lead.message')")[0]["c"] == 0 and st.conv(cid)["reported_ts"] is None
    assert st.db.execute("SELECT count(*) c FROM audit_log WHERE action='report_blocked_no_phone'").fetchone()["c"] == 2
    st.update_contact(d["contact"]["id"], phone="+992900000321")                                                  # raqam keldi → endi hisobot ketadi
    run(cora.do_report(cid, final=True))
    assert len(cards(cora, -100)) == 1 and "+992900000321" in cards(cora, -100)[0][1] and len(cards(cora, GRP)) == 1


def test_silence_job_and_backlog_never_pick_up_phoneless_conversations(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    old = time.time() - 40 * 60
    d = st.get_or_create("telegram", "322", "Yarim", "uz")
    st.merge_slots(d["conv"]["id"], {"name": "Yarim", "sector": "grocery", "city": "Xo'jand"})
    st.update_conv(d["conv"]["id"], status="active", last_user_ts=old)
    run(cora.job_silence(ctx))
    assert not cora.bot.sent and st.conv(d["conv"]["id"])["reported_ts"] is None                                  # 30 daqiqa jim turgan raqamsiz lid — yuborilmaydi
    assert st.silent_unreported(1800) == [] and st.unreported_closed() == []
    st.update_conv(d["conv"]["id"], status="ready")
    assert run(cora.flush_backlog()) == 0 and not cora.bot.sent
    st.update_contact(d["contact"]["id"], phone="+992900000322")                                                  # raqam keldi
    assert [c["id"] for c in st.unreported_closed()] == [d["conv"]["id"]]
    assert run(cora.flush_backlog()) == 1 and len(cards(cora)) == 1


# ======================================================================= audit raqamsiz tugamaydi
def test_template_audit_cannot_finish_without_a_phone_and_skip_words_do_not_work(tmp_path):
    from tests.test_template_mode import journey
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", "M", "uz")
    cid, ctid = d["conv"]["id"], d["contact"]["id"]
    for a, b in [("salom", False)] + journey("uz")[:12]:
        tsay(tb, cid, a, b)
    for skip in ("yo'q", "no", "нет", "skip", "-", "o'tkazib yubor", "bilmayman"):
        r = tsay(tb, cid, skip)
        assert r.contact and not r.finish and "majburiy" in r.text
    assert st.conv(cid)["status"] != "ready" and st.contact(ctid)["phone"] is None
    st.update_contact(ctid, phone="+992900000001")                                                                # kontakt tugmasi orqali
    r = tsay(tb, cid, "[phone shared]", True)
    assert "demo" in r.text.lower() or "uchrashuv" in r.text.lower()
    r = tsay(tb, cid, opt("demo", "tomorrow", "uz"), True)
    assert r.finish and st.conv(cid)["status"] == "ready"


def test_claude_cannot_finish_the_audit_without_a_phone(tmp_path):
    script = [R([NS(type="tool_use", name="finish_audit", input={}, id="t1")], "tool_use"),
              R([NS(type="text", text="📱 Raqamingizni yuboring, mutaxassis shu raqamga qo'ng'iroq qiladi.\n[[contact]]")], "end_turn")]
    cora, st, ctx = make(tmp_path, script)
    d = st.get_or_create("telegram", "5", "Rustam", "uz")
    st.merge_slots(d["conv"]["id"], {"name": "Rustam", "sector": "grocery", "city": "Dushanbe", "pains": ["credit"]})
    run(cora.on_text(tg_update(text="demo ertaga bo'lsin"), ctx))
    cv = st.get_or_create("telegram", "5")["conv"]
    assert cv["status"] != "ready" and cv["reported_ts"] is None
    assert not [x for x in cora.bot.sent if x[0] == -100]                                                          # menejerga hech narsa ketmadi
    chat, text, kw = cora.bot.sent[-1]
    assert chat == 5 and "Raqamingizni yuboring" in text and isinstance(kw["reply_markup"], ReplyKeyboardMarkup)   # mijozdan raqam so'raldi


def test_phone_formats_accepted_and_rejected(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    say(cora, ctx, "salom")
    say(cora, ctx, "operator")
    for bad in ("901234567", "90 123 45 67", "+99290", "telefon yo'q"):
        assert "Telefon raqamisiz" in say(cora, ctx, bad)
    assert st.get_or_create("telegram", "5")["contact"]["phone"] is None
    say(cora, ctx, "992 901 234 567")
    assert st.get_or_create("telegram", "5")["contact"]["phone"] == "+992901234567"
