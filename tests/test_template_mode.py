"""Shablon rejimi (Claude'siz), zaxira rejimi, menejerni ulash (@khalix_cvo), bot profili, rejim tanlash."""
import asyncio
import dataclasses
import json
import re
import time
from types import SimpleNamespace as NS

import anthropic
import httpx
import pytest
from telegram import Bot, Update

from cora import crm
from cora.bot import CoraBot
from cora.brain import Brain
from cora.factory import build_brain
from cora.knowledge import AdminKB
from cora.profile import CMDS, DESC, GROUP_CMDS, setup_bot_profile
from cora.store import Store
from cora.template_brain import FLOW, MSG, OPT, TemplateBrain, parse_amount
from tests.test_e2e import FakeRequest, kb_of
from tests.test_integrations import run, settings
from tests.test_telegram import FakeBot, cb_update, make, tg_update

LANGS = ("uz", "ru", "tj", "en")
CYR = re.compile(r"[А-Яа-яЁёҒғӢӣҚқӮӯҲҳҶҷ]")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2300-\u23FF\u2600-\u27BF\u2B00-\u2BFF]")
TJ_ONLY = re.compile(r"[ҒғӢӣҚқӮӯҲҳҶҷ]")


def mk(tmp_path, **kw):
    s = settings(tmp_path, anthropic_key="", mode="template", **kw)
    st, kb = Store(":memory:"), AdminKB(s.kb_path)
    return TemplateBrain(s, st, kb), st, s


def opt(step, key, lang):
    return dict(OPT[step])[key][lang]


def journey(lang):
    """Mijoz javoblari (matn, tugmami). Oxirgi telefon qadami alohida (kontakt tugmasi)."""
    return [("Rustam", False), (opt("sector", "construction", lang), True), ("Dushanbe", False), (opt("size", "medium", lang), True),
            (opt("system", "excel", lang), True), (", ".join(opt("pains", k, lang) for k in ("stock_theft", "credit")), True),
            (opt("loss", "2000_5000", lang), True), (", ".join(opt("goal", k, lang) for k in ("phone", "profit")), True),
            (opt("goal_confirm", "yes", lang), True), (opt("urgency", "this_month", lang), True), (opt("budget", "3000_7000", lang), True),
            (opt("decision", "self", lang), True), ("[phone shared]", True), (opt("demo", "tomorrow", lang), True)]


def say(tb, cid, text, btn=False):
    return run(tb.handle(cid, [{"type": "text", "text": text}], text, is_button=btn))


# ======================================================================= to'liq suhbat, 4 tilda
@pytest.mark.parametrize("lang", LANGS)
def test_full_template_audit_in_every_language(tmp_path, lang):
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", "Mijoz", lang)
    cid, ctid = d["conv"]["id"], d["contact"]["id"]
    texts = []
    r = say(tb, cid, "salom")                                          # birinchi xabar → ism so'raladi
    texts.append(r)
    assert not r.buttons and "?" in r.text
    for answer, btn in journey(lang):
        if answer == "[phone shared]":
            st.update_contact(ctid, phone="+992900000000")             # bot kontakt tugmasi orqali saqlagan
        r = say(tb, cid, answer, btn)
        texts.append(r)
        assert not r.handoff and not r.silent, (lang, answer, r)
    assert r.finish and "Rustam" in r.text
    cv = st.conv(cid)
    sl = cv["slots"]
    assert (sl["name"], sl["sector"], sl["city"], sl["branches"], sl["employees"], sl["current_system"]) == ("Rustam", "construction", "Dushanbe", 2, 7, "excel")
    assert sl["pains"] == ["stock_theft", "credit"] and (sl["loss_month_low"], sl["loss_month_high"]) == (2000, 5000)
    assert sl["goal_confirmed"] is True and sl["urgency"] == "this_month" and sl["budget_range"] == "3000_7000" and sl["decision_maker"] == "self"
    assert sl["demo_time"] and cv["tier"] == "A" and cv["score"] >= 70 and cv["status"] == "ready"
    assert sl["calc"]["annual_loss_display"] == "42 000"                # 3 500 × 12, faqat mijoz raqami
    blob = " ".join(t.text + " " + " ".join(t.buttons) for t in texts)
    if lang in ("uz", "en"):
        assert not CYR.search(blob), lang                              # lotin tillarida kirill yo'q
    if lang == "tj":
        assert TJ_ONLY.search(blob)                                    # tojikcha harflar
    if lang == "ru":
        assert CYR.search(blob) and not TJ_ONLY.search(blob)
    for t in texts:
        assert "[[" not in t.text and len(t.text.split("\n")) <= 6 and t.text.count("?") <= 2
        assert EMOJI.search(t.text), t.text                  # har xabarda emoji
        assert len(t.buttons) <= 9 and all(len(b) <= 64 for b in t.buttons)                          # Telegram chegaralari
    # keyingi xabar — "yakunlangan" javobi (qayta savol bermaydi)
    again = say(tb, cid, "salom")
    assert again.text == MSG["again"][lang] and not again.buttons


def test_no_unapproved_claims_in_template_replies(tmp_path):
    """Shablon rejimi narx/ROI/foiz/muddat va'da qilmaydi (admin tasdiqlamagan)."""
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", "M", "ru")
    cid, ctid = d["conv"]["id"], d["contact"]["id"]
    out = [say(tb, cid, "привет").text]
    for a, b in journey("ru"):
        if a == "[phone shared]":
            st.update_contact(ctid, phone="+992900000001")
        out.append(say(tb, cid, a, b).text)
    # progress satri ("audit 78% tayyor") — va'da emas; qolgan matnda foiz/ROI/narx/kafolat bo'lmasligi kerak
    blob = " ".join(ln for t in out for ln in t.split("\n") if not re.search(r"\d+\s*%", ln)).lower()
    for bad in ("roi", "окупаем", "payback", "qoplanish", "%", "скидк", "chegirma", "kafolat", "гарант", "narxi", "цена составит"):
        assert bad not in blob, bad


# ======================================================================= tolerantlik va chekka holatlar
def test_free_text_and_number_inputs_are_understood(tmp_path):
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", "M", "uz")
    cid = d["conv"]["id"]
    say(tb, cid, "hi")
    say(tb, cid, "  Aziza  ")
    say(tb, cid, "qurilish mollari")                                    # tugmasiz, so'z bilan
    say(tb, cid, "Xo'jand")
    say(tb, cid, "3 ta filial")                                         # filial soni
    say(tb, cid, "Excel")
    say(tb, cid, "qoldiq, nasiya")
    r = say(tb, cid, "1500")                                            # summa
    assert "15 000" in r.text                                           # 1 500 → "500–2 000" diapazon (o'rtasi 1 250) × 12
    sl = st.conv(cid)["slots"]
    assert (sl["name"], sl["sector"], sl["city"], sl["branches"]) == ("Aziza", "construction", "Xo'jand", 2)
    assert sl["pains"] == ["stock_theft", "credit"] and (sl["loss_month_low"], sl["loss_month_high"]) == (500, 2000)


def test_exact_budget_and_goal_correction_loop(tmp_path):
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", "M", "en")
    cid = d["conv"]["id"]
    for a, b in [("hello", False), ("Sam", False)] + journey("en")[1:9]:
        say(tb, cid, a, b)
    # "No" → maqsadni qayta tanlash
    cv = st.conv(cid)
    assert cv["slots"]["goal_text"] and cv["slots"].get("goal_confirmed") is True
    tb2, st2, _ = mk(tmp_path)
    d2 = st2.get_or_create("telegram", "2", "M", "en")
    c2 = d2["conv"]["id"]
    for a, b in [("hello", False), ("Sam", False)] + journey("en")[1:7]:
        say(tb2, c2, a, b)
    r = say(tb2, c2, opt("goal", "theft", "en"), True)
    assert "theft" in r.text.lower() and r.buttons == [opt("goal_confirm", "yes", "en"), opt("goal_confirm", "no", "en")]
    r = say(tb2, c2, opt("goal_confirm", "no", "en"), True)
    assert r.multi and opt("goal", "theft", "en") in r.buttons and "goal_text" not in st2.conv(c2)["slots"]       # qaytadan maqsad so'raldi
    say(tb2, c2, opt("goal", "kpi", "en"), True)
    say(tb2, c2, opt("goal_confirm", "yes", "en"), True)
    say(tb2, c2, opt("urgency", "1_3_months", "en"), True)
    r = say(tb2, c2, opt("budget", "exact", "en"), True)                # aniq summa
    assert "USD" in r.text
    r = say(tb2, c2, "oops", False)                                     # noto'g'ri
    assert "catch that" in r.text
    r = say(tb2, c2, "2 500$", False)
    sl = st2.conv(c2)["slots"]
    assert sl["budget_range"] == "1500_3000" and sl["budget_exact_usd"] == 2500 and r.buttons and "decision" in r.text.lower()


def test_two_unclear_answers_hand_over_to_a_human(tmp_path):
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", "M", "ru")
    cid = d["conv"]["id"]
    say(tb, cid, "привет")
    say(tb, cid, "Али")
    say(tb, cid, opt("sector", "grocery", "ru"), True)
    say(tb, cid, "Душанбе")
    r1 = say(tb, cid, "ыыыыыы ???")                                      # "размер бизнеса" qat'iy qadam
    assert not r1.handoff and r1.buttons and "не понял" in r1.text.lower()          # 1-urinish: qayta so'raydi
    r2 = say(tb, cid, "???")
    assert r2.handoff == "unclear_answers_x2" and st.conv(cid)["human_mode"] == 1


def test_phone_typed_invalid_then_skipped_and_demo_free_text(tmp_path):
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", "M", "uz")
    cid, ctid = d["conv"]["id"], d["contact"]["id"]
    for a, b in [("salom", False)] + journey("uz")[:12]:
        say(tb, cid, a, b)
    for junk in ("123", "bilmadim", "yo'q", "-", "skip", "keyinroq"):         # TELEFON MAJBURIY: o'tkazib yuborib BO'LMAYDI — qayta-qayta so'raladi
        r = say(tb, cid, junk, False)
        assert r.contact and not r.finish and not r.handoff and "majburiy" in r.text and "demo" not in r.text.lower()
    assert st.contact(ctid)["phone"] is None and "_phone_skipped" not in st.conv(cid)["slots"]
    r = say(tb, cid, "+992 90 123 45 67", False)                        # to'g'ri raqam — endi davom etadi
    assert "demo" in r.text.lower() or "uchrashuv" in r.text.lower() and st.contact(ctid)["phone"] == "+992901234567"
    r = say(tb, cid, "juma kuni 15:00", False)                          # demo vaqti erkin matn
    assert r.finish and st.conv(cid)["slots"]["demo_time"] == "juma kuni 15:00"
    d2 = st.get_or_create("telegram", "2", "M", "uz")
    for a, b in [("salom", False)] + journey("uz")[:12]:
        say(tb, d2["conv"]["id"], a, b)
    say(tb, d2["conv"]["id"], "+992 90 111 22 33", False)               # yozib yuborilgan raqam qabul qilinadi
    assert st.contact(d2["contact"]["id"])["phone"] == "+992901112233"


def test_resumes_from_already_collected_slots_and_skips_phone_when_known(tmp_path):
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", "M", "uz")
    cid = d["conv"]["id"]
    st.update_contact(d["contact"]["id"], phone="+992900000000")
    st.merge_slots(cid, {"name": "Ali", "sector": "grocery", "city": "Dushanbe", "branches": 1, "employees": 2, "current_system": "excel",
                         "pains": ["credit"], "loss_month_low": 500, "loss_month_high": 2000, "goal_text": "x", "goal_confirmed": True})
    r = say(tb, cid, "davom etamiz")
    assert r.buttons == [lab["uz"] for _, lab in OPT["urgency"]]          # faqat yetishmaydigan qismdan boshlaydi
    say(tb, cid, opt("urgency", "this_month", "uz"), True)
    say(tb, cid, opt("budget", "1500_3000", "uz"), True)
    r = say(tb, cid, opt("decision", "self", "uz"), True)
    assert "demo" in r.text.lower() or "uchrashuv" in r.text.lower()      # telefon qadami o'tkazib yuborildi


def test_blocked_user_and_daily_cap_and_hidden_characters(tmp_path):
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", "M", "uz")
    cid = d["conv"]["id"]
    st.add_strike(d["contact"]["id"], 5)
    assert say(tb, cid, "salom").silent
    st.unblock(d["contact"]["id"])
    say(tb, cid, "salom")
    r = say(tb, cid, "Ra​vshan‮")                               # ko'rinmas belgilar tozalanadi
    assert st.conv(cid)["slots"]["name"] == "Ravshan"
    tb.s = dataclasses.replace(tb.s, llm_daily_per_user=1)               # kunlik limit (shablon: 2×)
    assert "ertaga" in say(tb, cid, "yana").text.lower() or "bugun" in say(tb, cid, "yana").text.lower()


def test_template_messages_are_stored_and_history_is_clean(tmp_path):
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", "M", "uz")
    cid = d["conv"]["id"]
    for a, b in [("salom", False), ("Ali", False), (opt("sector", "grocery", "uz"), True), ("Dushanbe", False), (opt("size", "small", "uz"), True),
                 (opt("system", "excel", "uz"), True), (opt("pains", "credit", "uz"), True), (opt("loss", "500_2000", "uz"), True)]:
        say(tb, cid, a, b)
    hist = st.history(cid, 50)
    assert [m["role"] for m in hist][:4] == ["user", "assistant", "user", "assistant"]
    assert not any("<b>" in m["text"] for m in hist)                      # tarixga HTML teglar tushmaydi
    assert any("42 000" in m["text"] or "15 000" in m["text"] for m in hist)


# ======================================================================= Claude ishlamasa — zaxira
def failing_client(exc):
    class FM:
        calls = 0

        async def create(self, **kw):
            FM.calls += 1
            raise exc
    return NS(messages=FM(), beta=NS(messages=FM())), FM


@pytest.mark.parametrize("fallbacks", [True, False])
def test_llm_outage_continues_in_template_mode_without_duplicate_messages(tmp_path, fallbacks):
    exc = anthropic.APIConnectionError(request=httpx.Request("POST", "https://api.anthropic.com/v1/messages"))
    client, FM = failing_client(exc)
    s = settings(tmp_path, fallbacks=fallbacks, anthropic_key="sk-ant-api03-FAKEfakeFAKEfakeFAKEfake00", mode="auto")
    st, kb = Store(":memory:"), AdminKB(s.kb_path)
    brain = Brain(s, st, kb, client=client, fallback=TemplateBrain(s, st, kb))
    d = st.get_or_create("telegram", "1", "Mijoz", "uz")
    cid = d["conv"]["id"]
    st.merge_slots(cid, {"name": "Ali", "sector": "grocery"})                # LLM bilan yig'ilgan edi
    r = run(brain.handle(cid, [{"type": "text", "text": "Dushanbeda do'kon"}], "Dushanbeda do'kon"))
    assert r.handoff is None and "Qaysi shaharda" in r.text                  # name/sector qayta so'ralmadi → keyingisi
    users = [m for m in st.history(cid) if m["role"] == "user"]
    assert len(users) == 1                                                   # foydalanuvchi xabari ikki marta yozilmagan
    assert st.db.execute("SELECT count(*) c FROM audit_log WHERE action='llm_error'").fetchone()["c"] == 1
    assert FM.calls >= 1


def test_token_budget_exhaustion_also_falls_back(tmp_path):
    client, FM = failing_client(RuntimeError("must not be called"))
    s = settings(tmp_path, anthropic_key="sk-ant-api03-FAKEfakeFAKEfakeFAKEfake00", daily_token_budget=10, fallbacks=False)
    st, kb = Store(":memory:"), AdminKB(s.kb_path)
    st.add_usage(50, 50)
    brain = Brain(s, st, kb, client=client, fallback=TemplateBrain(s, st, kb))
    d = st.get_or_create("telegram", "1", "M", "ru")
    r = run(brain.handle(d["conv"]["id"], [{"type": "text", "text": "привет"}], "привет"))
    assert FM.calls == 0 and "Как вас зовут" in r.text and r.handoff is None


def test_mode_selection(tmp_path):
    st = Store(":memory:")
    s0 = settings(tmp_path)
    kb = AdminKB(s0.kb_path)
    assert isinstance(build_brain(dataclasses.replace(s0, anthropic_key="", mode="auto"), st, kb), TemplateBrain)
    assert isinstance(build_brain(dataclasses.replace(s0, anthropic_key="sk-ant-api03-FAKEfakeFAKEfakeFAKEfake00", mode="template"), st, kb), TemplateBrain)
    b = build_brain(dataclasses.replace(s0, anthropic_key="sk-ant-api03-FAKEfakeFAKEfakeFAKEfake00", mode="auto"), st, kb)
    assert isinstance(b, Brain) and isinstance(b.fallback, TemplateBrain) and b.mode == "llm"


# ======================================================================= menejerni ulash (@khalix_cvo)
def paired_bot(tmp_path, script=None):
    cora, st, ctx = make(tmp_path, script or [])
    cora.s = dataclasses.replace(cora.s, manager_chat_id=0, manager_user_ids=(), manager_usernames=("khalix_cvo",))
    cora.brain = TemplateBrain(cora.s, st, cora.kb)
    cora.mode = cora.brain.mode                                          # run.py dagi kabi
    return cora, st, ctx


def owner(uid=900, text="/start", username="Khalix_CVO", chat=None, reply_to=None):
    u = tg_update(text=text, uid=uid, chat=chat or uid)
    u.effective_user.username = username
    if reply_to:
        u.message.reply_to_message = NS(message_id=reply_to)
    return u


def test_owner_username_pairs_once_and_reports_go_to_their_private_chat(tmp_path):
    cora, st, ctx = paired_bot(tmp_path)
    run(cora.cmd_start(owner(), ctx))
    chat, text, kw = cora.bot.sent[-1]
    assert chat == 900 and "Ulandi" in text and cora.s.manager_chat_id == 900 and st.kv_get("manager_chat_id") == "900"
    assert st.db.execute("SELECT count(*) c FROM audit_log WHERE action='manager_paired'").fetchone()["c"] == 1
    # lid hisoboti endi shaxsiy chatga ketadi
    d = st.get_or_create("telegram", "777", "Mijoz", "uz")
    st.update_contact(d["contact"]["id"], phone="+992900000777")
    st.merge_slots(d["conv"]["id"], {"name": "Mijoz", "sector": "grocery", "city": "Dushanbe", "pains": ["credit"]})
    st.update_conv(d["conv"]["id"], tier="B", score=55)
    run(cora.do_report(d["conv"]["id"]))
    rep = [x for x in cora.bot.sent if x[0] == 900 and "LID" in x[1]]
    assert rep and any("claim" in b.callback_data for row in rep[0][2]["reply_markup"].inline_keyboard for b in row)


def test_pairing_is_case_insensitive_but_only_for_the_configured_username(tmp_path):
    cora, st, ctx = paired_bot(tmp_path)
    run(cora.cmd_start(owner(uid=111, username="somebody_else"), ctx))
    run(cora.cmd_start(owner(uid=112, username=None), ctx))
    assert cora.s.manager_chat_id == 0 and st.kv_get("manager_chat_id") is None            # begona — ulanmaydi
    run(cora.cmd_start(owner(uid=900, username="KHALIX_CVO"), ctx))
    assert cora.s.manager_chat_id == 900


def test_username_cannot_be_taken_over_after_pairing(tmp_path):
    """Egasi username'ini bo'shatsa va boshqa odam egallasa ham, huquq faqat RAQAMLI ID'da qoladi."""
    cora, st, ctx = paired_bot(tmp_path)
    run(cora.cmd_start(owner(uid=900), ctx))
    run(cora.cmd_start(owner(uid=666, username="khalix_cvo"), ctx))                          # xuddi shu username, boshqa odam
    assert cora.s.manager_chat_id == 900 and not run(cora._manager_ok(666)) and run(cora._manager_ok(900))
    assert st.db.execute("SELECT count(*) c FROM audit_log WHERE action='manager_username_reuse'").fetchone()["c"] == 1
    cid = st.get_or_create("telegram", "777", "Mijoz")["conv"]["id"]
    run(cora.on_callback(cb_update(f"mg:claim:{cid}", chat=900, uid=666), ctx))                # soxta menejer tugmasi
    assert st.conv(cid)["manager_id"] is None
    run(cora.on_callback(cb_update(f"mg:claim:{cid}", chat=666, uid=666), ctx))                # o'z chatidan ham
    assert st.conv(cid)["manager_id"] is None


def test_pairing_survives_restart(tmp_path):
    cora, st, ctx = paired_bot(tmp_path)
    run(cora.cmd_start(owner(), ctx))
    s2 = dataclasses.replace(cora.s, manager_chat_id=0)
    again = CoraBot(s2, st, cora.kb, TemplateBrain(s2, st, cora.kb), crm=crm.Crm(st, ""))
    assert again.s.manager_chat_id == 900 and again.mode == "template"


def test_group_manager_chat_setting_disables_pairing(tmp_path):
    cora, st, ctx = make(tmp_path, [])                                    # MANAGER_CHAT_ID=-100 (guruh) berilgan
    cora.s = dataclasses.replace(cora.s, manager_usernames=("khalix_cvo",))
    run(cora.cmd_start(owner(), ctx))
    assert cora.s.manager_chat_id == -100 and st.kv_get("manager_chat_id") is None


def test_owner_can_test_the_bot_as_a_client_in_the_same_chat_and_reply_relay_still_works(tmp_path):
    cora, st, ctx = paired_bot(tmp_path)
    run(cora.cmd_start(owner(), ctx))
    n = len(cora.bot.sent)
    run(cora.on_text(owner(text="salom"), ctx))                           # oddiy xabar = mijoz sifatida sinash
    assert len(cora.bot.sent) == n + 1 and cora.bot.sent[-1][0] == 900 and "Ismingiz" in cora.bot.sent[-1][1]
    assert st.get_or_create("telegram", "900")["conv"]["has_data"] in (0, 1)
    # hisobotga reply = menejer amali (mijozga yetkaziladi)
    cid = make_client_lead(st)
    st.update_conv(cid, human_mode=1, report_msg_id=42)
    cora.fwd_map[42] = cid
    before = len(cora.bot.sent)
    reply = owner(text="Salom, men menejerman")
    reply.message.reply_to_message = NS(message_id=42)
    reply.message.reply_text = lambda *a, **k: asyncio.sleep(0)
    run(cora.on_text(reply, ctx))
    assert cora.bot.sent[before][0] == 777 and cora.bot.sent[before][1] == "Salom, men menejerman"


def make_client_lead(st):
    d = st.get_or_create("telegram", "777", "Mijoz", "uz")
    st.merge_slots(d["conv"]["id"], {"name": "Mijoz", "sector": "grocery", "city": "Dushanbe", "pains": ["credit"]})
    return d["conv"]["id"]


def test_status_command_is_manager_only_and_shows_mode(tmp_path):
    cora, st, ctx = paired_bot(tmp_path)
    run(cora.cmd_start(owner(), ctx))
    run(cora.cmd_status(owner(text="/status"), ctx))
    chat, text, kw = cora.bot.sent[-1]
    assert chat == 900 and "Shablon rejimi" in text and "BITO: ulanmagan" in text and "Bugungi hisobotlar" in text
    n = len(cora.bot.sent)
    run(cora.cmd_status(owner(uid=555, chat=555, username="x", text="/status"), ctx))      # begona
    assert len(cora.bot.sent) == n


# ======================================================================= bot profili
def test_bot_profile_setup_covers_four_languages_and_survives_errors():
    from telegram.error import TelegramError

    class PBot:
        def __init__(self, fail=False):
            self.calls, self.fail = [], fail

        async def set_my_description(self, text, language_code=None):
            self._rec("desc", text, language_code)

        async def set_my_short_description(self, text, language_code=None):
            self._rec("short", text, language_code)

        async def set_my_commands(self, commands, language_code=None, scope=None):
            self._rec("gcmds" if scope is not None else "cmds", commands, language_code)

        def _rec(self, k, v, lang):
            if self.fail:
                raise TelegramError("down")
            self.calls.append((k, v, lang))
    b = PBot()
    assert run(setup_bot_profile(b)) == 20                                                      # 5 til × (tavsif, qisqa tavsif, buyruqlar, guruh menyusi)
    assert sum(1 for c in b.calls if c[0] == "gcmds") == 5 and all("ask" in [x.command for x in c[1]] for c in b.calls if c[0] in ("cmds", "gcmds"))
    langs = {c[2] for c in b.calls}
    assert langs == {None, "ru", "uz", "tg", "en"}
    assert all(len(v[0]) <= 512 and len(v[1]) <= 120 for v in DESC.values())                # Telegram chegaralari
    assert all(len(c) <= 32 and len(d) <= 256 for lst in CMDS.values() for c, d in lst)
    assert all(len(c) <= 32 and 3 <= len(d) <= 256 for lst in GROUP_CMDS.values() for c, d in lst)
    assert run(setup_bot_profile(PBot(fail=True))) == 0                                       # xato — bot to'xtamaydi


# ======================================================================= haqiqiy PTB: shablon rejimida to'liq yo'l
def test_real_ptb_client_journey_in_template_mode_reaches_the_owner(tmp_path):
    s = settings(tmp_path, anthropic_key="", mode="template", manager_chat_id=0, manager_user_ids=(), manager_usernames=("khalix_cvo",))
    st, kb = Store(":memory:"), AdminKB(s.kb_path)
    cora = CoraBot(s, st, kb, TemplateBrain(s, st, kb), crm=crm.Crm(st, ""))
    fr = FakeRequest()
    app = cora.build(bot=Bot("123456:ABC-DEF", request=fr))
    from cora.filters import RateLimiter
    cora.limiter = RateLimiter(per_minute=10_000, min_gap=0)
    n = {"i": 0}

    def uid_msg(text, uid, username, chat=None):
        n["i"] += 1
        m = {"message_id": n["i"], "date": int(time.time()), "chat": {"id": chat or uid, "type": "private"},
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

    async def press(label_key_step, key, uid=777):
        """Inline tugmani bosish: oxirgi klaviaturadagi mos tugmani topib callback yuboradi."""
        want = dict(OPT[label_key_step])[key]["uz"]
        kb_last = [p for p in fr.sent() if p.get("chat_id") == uid and p.get("reply_markup")][-1]
        rows = kb_of(kb_last)["inline_keyboard"]
        data = next(b["callback_data"] for r in rows for b in r if b["text"].lstrip("✅▫️ ") == want or b["text"] == want)
        await feed(cb(data, uid, "client1"))

    async def go():
        await app.initialize()
        # 1) @khalix_cvo ulanadi
        await feed(uid_msg("/start", 900, "khalix_cvo"))
        assert cora.s.manager_chat_id == 900 and "Ulandi" in fr.sent()[-1]["text"]
        # 2) mijoz audit o'tadi (haqiqiy tugma callback'lari bilan)
        await feed(uid_msg("/start", 777, "client1"))
        await feed(cb("go", 777, "client1"))
        assert "Ismingiz" in fr.sent()[-1]["text"]
        await feed(uid_msg("Rustam", 777, "client1"))
        await press("sector", "construction")
        await feed(uid_msg("Dushanbe", 777, "client1"))
        await press("size", "medium")
        await press("system", "excel")
        for k in ("stock_theft", "credit"):                                      # ko'p tanlov: belgilash
            kb_last = [p for p in fr.sent() if p.get("chat_id") == 777 and p.get("reply_markup")][-1]
            rows = kb_of(kb_last)["inline_keyboard"]
            want = dict(OPT["pains"])[k]["uz"]
            data = next(b["callback_data"] for r in rows for b in r if b["text"].endswith(want))
            await feed(cb(data, 777, "client1"))
        kb_last = [p for p in fr.sent() if p.get("chat_id") == 777 and p.get("reply_markup")][-1]
        done = next(b["callback_data"] for r in kb_of(kb_last)["inline_keyboard"] for b in r if b["callback_data"] == "m:done")
        await feed(cb(done, 777, "client1"))
        await press("loss", "2000_5000")
        assert "<b>Somoni 42 000</b>" in "".join(p["text"] for p in fr.sent() if p.get("chat_id") == 777)       # yo'qotish (HTML qalin)
        for k in ("phone", "profit"):
            kb_last = [p for p in fr.sent() if p.get("chat_id") == 777 and p.get("reply_markup")][-1]
            want = dict(OPT["goal"])[k]["uz"]
            data = next(b["callback_data"] for r in kb_of(kb_last)["inline_keyboard"] for b in r if b["text"].endswith(want))
            await feed(cb(data, 777, "client1"))
        kb_last = [p for p in fr.sent() if p.get("chat_id") == 777 and p.get("reply_markup")][-1]
        await feed(cb(next(b["callback_data"] for r in kb_of(kb_last)["inline_keyboard"] for b in r if b["callback_data"] == "m:done"), 777, "client1"))
        await press("goal_confirm", "yes")
        await press("urgency", "this_month")
        await press("budget", "3000_7000")
        await press("decision", "self")
        kb_last = [p for p in fr.sent() if p.get("chat_id") == 777][-1]
        assert kb_of(kb_last)["keyboard"][0][0]["request_contact"] is True       # telefon: Telegram kontakt tugmasi
        await feed({"update_id": 9000, "message": {"message_id": 900, "date": int(time.time()), "chat": {"id": 777, "type": "private"},
                    "from": {"id": 777, "is_bot": False, "first_name": "X", "username": "client1"},
                    "contact": {"phone_number": "+992 90 123 45 67", "first_name": "X", "user_id": 777}}})
        await press("demo", "tomorrow")
        # 3) natija: mijozga PDF + baho, @khalix_cvo ga hisobot
        assert any(n_ == "sendDocument" and p.get("chat_id") == 777 for n_, p in fr.calls)
        assert any("⭐" in b["text"] for p in fr.sent() if p.get("chat_id") == 777 for r in kb_of(p).get("inline_keyboard", []) for b in r)
        report = [p for p in fr.sent() if p.get("chat_id") == 900 and "LID" in p["text"]]
        assert report and "A-LID" in report[-1]["text"] and "+992901234567" in report[-1]["text"] and "Rustam" in report[-1]["text"]
        assert any("claim" in b["callback_data"] for r in kb_of(report[-1])["inline_keyboard"] for b in r)
        assert "15 daqiqa ichida" in report[-1]["text"]                                               # 15 daqiqalik ogohlantirish kartaning ichida
        assert len([p for p in fr.sent() if p.get("chat_id") == 900 and "LID" in p["text"]]) == 1     # mijoz = BITTA karta (alohida ping xabari yo'q)
        assert 'href="https://wa.me/992901234567"' in report[-1]["text"] and "https://t.me/client1" in report[-1]["text"]   # WhatsApp + Telegram @username
        # 4) menejer tugmalari faqat egasi uchun
        cid = st.get_or_create("telegram", "777")["conv"]["id"]
        await feed(cb(f"mg:claim:{cid}", 666, "hacker"))
        assert st.conv(cid)["manager_id"] is None
        await feed(cb(f"mg:claim:{cid}", 900, "khalix_cvo"))
        assert st.conv(cid)["manager_id"] == 900
        await app.shutdown()
    run(go())
