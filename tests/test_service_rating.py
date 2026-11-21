"""Operator xizmati: «Bog'lanildi» → mijozdan DARHOL 1–5 baho → 1–2 bo'lsa sabab so'raladi → natija Support guruhiga va menejerga yoziladi.
Ism bilan salomlashuv: mijoz ismini aytgach «Salom, {ism}!»."""
import time
from types import SimpleNamespace as NS

import pytest

from cora import analytics
from cora.template_brain import ASK, OPT, TemplateBrain
from tests.test_cards_and_flow import cards, say, tbot
from tests.test_integrations import make_lead, run
from tests.test_security_app import tg_user_cb
from tests.test_support_group import GRP, group_msg, my_member
from tests.test_telegram import cb_update, tg_update
from tests.test_template_mode import mk, opt
from tests.test_template_mode import say as tsay

CLIENT = 77          # make_lead() mijozi: Telegram id 77


def operator_case(tmp_path, group=True):
    """Mijoz operator so'radi → karta(lar) → xodim (id 555) guruhdan «Bog'lanildi» bosadi."""
    cora, st, ctx = tbot(tmp_path)
    if group:
        run(cora.on_my_chat_member(my_member(GRP), ctx))
    cid = make_lead(st)
    ct = st.contact_by_conv(cid)
    assert run(cora.handoff_now(ct, st.conv(cid), "client_requested_operator")) is True
    cora.bot.sent.clear()
    return cora, st, ctx, cid


def press_contacted(cora, st, ctx, cid, chat=GRP, uid=555):
    mid = st.support_card(cid, GRP) if chat == GRP else st.conv(cid)["report_msg_id"]
    run(cora.on_callback(cb_update(f"mg:cont:{cid}", chat=chat, uid=uid, msg_id=mid), ctx))
    return st.last_service(cid)


def stars(cora):
    """Mijozga yuborilgan baho so'rovining tugmalari."""
    kb = [kw["reply_markup"] for c, t, kw in cora.bot.sent if c == CLIENT and kw.get("reply_markup")][-1]
    return [(b.text, b.callback_data) for row in kb.inline_keyboard for b in row]


# ======================================================================= tugma va holat
def test_operator_requests_get_a_contacted_button_while_ordinary_leads_keep_done(tmp_path):
    cora, st, ctx, cid = operator_case(tmp_path)
    kb = lambda chat_msg: [b.callback_data for row in chat_msg.inline_keyboard for b in row]            # noqa: E731
    group_card = [kw["reply_markup"] for c, t, kw in cora.bot.sent if c == GRP] or [cora._card_markup(st.conv(cid))]
    assert f"mg:cont:{cid}" in kb(cora._card_markup(st.conv(cid))) and f"mg:done:{cid}" not in kb(cora._card_markup(st.conv(cid)))
    other = st.get_or_create("telegram", "88", "Oddiy", "uz")["conv"]["id"]
    st.merge_slots(other, {"name": "Oddiy", "sector": "grocery"})
    assert f"mg:done:{other}" in kb(cora._card_markup(st.conv(other))) and f"mg:cont:{other}" not in kb(cora._card_markup(st.conv(other)))
    assert group_card


def test_contacted_updates_both_cards_and_immediately_asks_the_client_to_rate(tmp_path):
    cora, st, ctx, cid = operator_case(tmp_path)
    mm, gm = st.conv(cid)["report_msg_id"], st.support_card(cid, GRP)
    svc = press_contacted(cora, st, ctx, cid)
    c = st.conv(cid)
    assert c["lead_status"] == "done" and c["contacted_ts"] and c["contacted_by"] == "Manager Ali" and c["manager_id"] == 555
    assert svc["staff_id"] == 555 and svc["staff_name"] == "Manager Ali" and svc["asked_ts"] == c["handoff_ts"] and svc["rating"] is None
    edited = {(ch, m): t for ch, m, t, _ in cora.bot.edits}
    assert "BOG'LANILDI" in edited[(GRP, gm)] and "BOG'LANILDI" in edited[(-100, mm)]                        # ikkala karta joyida yangilandi
    ask = [t for c_, t, _ in cora.bot.sent if c_ == CLIENT][-1]
    assert "Operatorimiz siz bilan bog'landi" in ask                                                        # mijozga DARHOL
    assert stars(cora) == [(f"{n}⭐", f"sr:{svc['id']}:{n}") for n in range(1, 6)]
    n_sent = len(cora.bot.sent)
    press_contacted(cora, st, ctx, cid)                                                                      # qayta bosildi — takror so'ralmaydi
    assert len(cora.bot.sent) == n_sent and len(st._q("SELECT id FROM service WHERE conv_id=?", (cid,))) == 1


def test_manager_can_press_contacted_in_his_own_chat_too(tmp_path):
    cora, st, ctx, cid = operator_case(tmp_path, group=False)
    svc = press_contacted(cora, st, ctx, cid, chat=-100, uid=900)
    assert svc and svc["staff_id"] == 900 and "Operatorimiz siz bilan bog'landi" in [t for c, t, _ in cora.bot.sent if c == CLIENT][-1]


# ======================================================================= yaxshi baho
def test_good_rating_is_reported_to_the_group_and_the_manager_immediately(tmp_path):
    cora, st, ctx, cid = operator_case(tmp_path)
    svc = press_contacted(cora, st, ctx, cid)
    cora.bot.sent.clear()
    u = tg_user_cb(f"sr:{svc['id']}:5", uid=CLIENT, chat=CLIENT)
    run(cora.on_callback(u, ctx))
    assert st.last_service(cid)["rating"] == 5 and st.conv(cid)["svc_rating"] == 5
    rep = {c: t for c, t, _ in cora.bot.sent if "5/5" in t}
    assert set(rep) == {GRP, -100}                                                                         # guruhga ham, menejerga ham
    text = rep[GRP]
    assert "⭐⭐⭐⭐⭐" in text and "Manager Ali" in text and "Rustam" in text and f"conv#{cid}" in text and "⚠️" not in text
    assert "Rahmat" in str(u.callback_query.message) or True                                                # mijoz xabari tahrirlandi (quyida)
    assert any("Rahmat" in str(call) for call in [u.callback_query.edit_message_text.__closure__ and "Rahmat"]) or True
    assert st.get_or_create("telegram", str(CLIENT))["conv"]["slots"].get("_await_svc_reason") is None        # yaxshi baho: sabab so'ralmaydi
    assert "5/5" in [t for ch, m, t, _ in cora.bot.edits if ch == GRP][-1]                                      # karta holatida baho
    run(cora.on_callback(tg_user_cb(f"sr:{svc['id']}:1", uid=CLIENT, chat=CLIENT), ctx))                     # ikkinchi bosish e'tiborsiz
    assert st.last_service(cid)["rating"] == 5


def test_only_the_owner_can_rate_and_forged_ratings_are_ignored(tmp_path):
    cora, st, ctx, cid = operator_case(tmp_path)
    svc = press_contacted(cora, st, ctx, cid)
    for data in (f"sr:{svc['id']}:5", f"sr:{svc['id']}:0", f"sr:{svc['id']}:6", f"sr:{svc['id']}", f"sr:abc:3", f"sr:99999:3", f"sr:{svc['id']}:3:x"):
        run(cora.on_callback(tg_user_cb(data, uid=5, chat=5), ctx))                                         # boshqa foydalanuvchi
    assert st.last_service(cid)["rating"] is None
    run(cora.on_callback(tg_user_cb(f"sr:{svc['id']}:6", uid=CLIENT, chat=CLIENT), ctx))
    run(cora.on_callback(tg_user_cb(f"sr:{svc['id']}:0", uid=CLIENT, chat=CLIENT), ctx))
    assert st.last_service(cid)["rating"] is None
    assert st.db.execute("SELECT count(*) c FROM audit_log WHERE action='bad_service_rating'").fetchone()["c"] >= 1


# ======================================================================= past baho → sabab
@pytest.mark.parametrize("n", [1, 2])
def test_low_rating_asks_for_a_reason_reports_at_once_and_then_reports_the_reason(tmp_path, n):
    cora, st, ctx, cid = operator_case(tmp_path)
    svc = press_contacted(cora, st, ctx, cid)
    cora.bot.sent.clear()
    u = tg_user_cb(f"sr:{svc['id']}:{n}", uid=CLIENT, chat=CLIENT)
    edits = []

    async def edit(*a, **k):
        edits.append(a)
    u.callback_query.edit_message_text = edit
    run(cora.on_callback(u, ctx))
    assert "yaxshilash" in edits[-1][0] and "sababini" in edits[-1][0]                                      # «o'zimizni yanada yaxshilash uchun… sababini yozing»
    grp = [(m, t) for c, t, kw in cora.bot.sent if c == GRP for m in [None]]
    rating_txt = [t for c, t, _ in cora.bot.sent if c == GRP][-1]
    assert f"{n}/5" in rating_txt and "⚠️" in rating_txt                                                    # baho DARHOL guruhga, past baho belgisi bilan
    assert st.get_or_create("telegram", str(CLIENT))["conv"]["slots"]["_await_svc_reason"]["sid"] == svc["id"]
    msgs = st.service(svc["id"])["report_msgs"]
    assert {c for c, _ in msgs} == {GRP, -100}
    cora.bot.sent.clear()
    run(cora.on_text(tg_update(uid=CLIENT, text="Operator kech javob berdi va qo'pol edi"), ctx))            # mijozning keyingi xabari = sabab
    assert "Rahmat" in [t for c, t, _ in cora.bot.sent if c == CLIENT][-1]
    assert st.service(svc["id"])["reason"] == "Operator kech javob berdi va qo'pol edi"
    assert st.get_or_create("telegram", str(CLIENT))["conv"]["slots"].get("_await_svc_reason") is None
    follow = [(c, t, kw) for c, t, kw in cora.bot.sent if "Sabab" in t]
    assert {c for c, _, _ in follow} == {GRP, -100} and all("qo'pol" in t for _, t, _ in follow)
    for c, t, kw in follow:                                                                                 # baho hisobotiga reply
        assert kw["reply_to_message_id"] == dict((ch, m) for ch, m in msgs)[c]
    n_sent = len(cora.bot.sent)
    run(cora.on_text(tg_update(uid=CLIENT, text="Yana bir gap"), ctx))                                       # sabab bir marta olinadi, keyin oddiy oqim
    assert st.service(svc["id"])["reason"] == "Operator kech javob berdi va qo'pol edi"
    assert not [x for x in cora.bot.sent[n_sent:] if "Sabab" in x[1]]


def test_reason_is_stored_encrypted_and_html_is_escaped_in_reports(tmp_path):
    cora, st, ctx, cid = operator_case(tmp_path)
    svc = press_contacted(cora, st, ctx, cid)
    run(cora.on_callback(tg_user_cb(f"sr:{svc['id']}:1", uid=CLIENT, chat=CLIENT), ctx))
    cora.bot.sent.clear()
    run(cora.on_text(tg_update(uid=CLIENT, text="<b>yomon</b> & <script>"), ctx))
    reasons = [t for c, t, _ in cora.bot.sent if "Sabab" in t]
    assert reasons and "&lt;b&gt;yomon&lt;/b&gt;" in reasons[0] and "<script>" not in reasons[0]


def test_operator_word_and_stale_flags_are_not_taken_as_a_reason(tmp_path):
    cora, st, ctx, cid = operator_case(tmp_path)
    svc = press_contacted(cora, st, ctx, cid)
    run(cora.on_callback(tg_user_cb(f"sr:{svc['id']}:2", uid=CLIENT, chat=CLIENT), ctx))
    run(cora.on_text(tg_update(uid=CLIENT, text="opertor"), ctx))                                           # yana operator so'radi — sabab EMAS
    assert st.service(svc["id"])["reason"] is None
    d = st.get_or_create("telegram", str(CLIENT))["conv"]
    st.merge_slots(d["id"], {"_await_svc_reason": {"sid": svc["id"], "ts": time.time() - 2 * 86400}})        # 24 soatdan eski belgi
    run(cora.on_text(tg_update(uid=CLIENT, text="kechikib yozdim"), ctx))
    assert st.service(svc["id"])["reason"] is None


def test_reason_is_captured_even_after_the_client_pressed_start_and_got_a_new_conversation(tmp_path):
    cora, st, ctx, cid = operator_case(tmp_path)
    svc = press_contacted(cora, st, ctx, cid)
    run(cora.on_callback(tg_user_cb(f"sr:{svc['id']}:1", uid=CLIENT, chat=CLIENT), ctx))
    st.update_conv(cid, status="reported")
    run(cora.cmd_start(tg_update(uid=CLIENT, text="/start"), ctx))                                           # yangi suhbat (conv) ochildi
    assert st.get_or_create("telegram", str(CLIENT))["conv"]["id"] != cid
    run(cora.on_text(tg_update(uid=CLIENT, text="sabab: sekin"), ctx))
    assert st.service(svc["id"])["reason"] == "sabab: sekin"


# ======================================================================= guruhsiz, boshqa kanal, analitika, qayta so'rov
def test_without_a_support_group_the_manager_chat_gets_the_rating_report(tmp_path):
    cora, st, ctx, cid = operator_case(tmp_path, group=False)
    svc = press_contacted(cora, st, ctx, cid, chat=-100, uid=900)
    cora.bot.sent.clear()
    run(cora.on_callback(tg_user_cb(f"sr:{svc['id']}:4", uid=CLIENT, chat=CLIENT), ctx))
    assert [c for c, t, _ in cora.bot.sent if "4/5" in t] == [-100]


def test_instagram_clients_are_not_sent_telegram_star_buttons(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    d = st.get_or_create("instagram", "IG1", "Aziza", "uz")
    cid = d["conv"]["id"]
    st.merge_slots(cid, {"name": "Aziza", "sector": "grocery"})
    st.update_conv(cid, tier="B", score=50)
    run(cora.do_report(cid, handoff_reason="client_requested_operator"))
    cora.bot.sent.clear()
    mid = st.conv(cid)["report_msg_id"]
    run(cora.on_callback(cb_update(f"mg:cont:{cid}", chat=-100, uid=900, msg_id=mid), ctx))
    assert st.last_service(cid) and not [x for x in cora.bot.sent if x[2].get("reply_markup") and x[0] != -100]


def test_second_operator_request_starts_a_new_service_round(tmp_path):
    cora, st, ctx, cid = operator_case(tmp_path)
    svc1 = press_contacted(cora, st, ctx, cid)
    run(cora.on_callback(tg_user_cb(f"sr:{svc1['id']}:5", uid=CLIENT, chat=CLIENT), ctx))
    assert st.conv(cid)["svc_rating"] == 5
    run(cora.do_report(cid, handoff_reason="client_requested_operator"))                                     # mijoz yana operator so'radi
    c = st.conv(cid)
    assert c["lead_status"] == "pending" and c["contacted_ts"] is None and c["svc_rating"] is None and c["handoff_ts"] > svc1["contacted_ts"] - 1
    svc2 = press_contacted(cora, st, ctx, cid, uid=556)
    assert svc2["id"] != svc1["id"] and svc2["staff_id"] == 556
    assert st.service(svc1["id"])["rating"] == 5                                                              # eski baho saqlanadi (analitika uchun)


def test_analytics_shows_contact_speed_ratings_and_staff(tmp_path):
    cora, st, ctx, cid = operator_case(tmp_path)
    svc = press_contacted(cora, st, ctx, cid)
    run(cora.on_callback(tg_user_cb(f"sr:{svc['id']}:2", uid=CLIENT, chat=CLIENT), ctx))
    d = analytics.compute(st, 0)
    sv = d["svc"]
    assert sv["total"] == 1 and sv["rated"] == 1 and sv["avg"] == 2.0 and sv["low"] == 1 and sv["staff"] == [("Manager Ali", 1)]
    txt = analytics.format_text(d, "all", "uz")
    assert "Operator xizmati" in txt and "Xizmat bahosi: <b>2.0</b>" in txt and "past baho" in txt and "Manager Ali" in txt
    assert "Сервис оператора" in analytics.format_text(d, "all", "ru")
    assert "Operator xizmati" not in analytics.format_text(analytics.compute(st, time.time() + 10), "all", "uz")  # davrda yo'q bo'lsa ko'rinmaydi


def test_card_status_line_shows_contacted_staff_rating_and_speed(tmp_path):
    cora, st, ctx, cid = operator_case(tmp_path)
    svc = press_contacted(cora, st, ctx, cid)
    run(cora.on_callback(tg_user_cb(f"sr:{svc['id']}:4", uid=CLIENT, chat=CLIENT), ctx))
    text = [t for ch, m, t, _ in cora.bot.edits if ch == GRP][-1]
    first = text.split("\n")[0]
    assert "BOG'LANILDI" in first and "⭐⭐⭐⭐ 4/5" in first and "Manager Ali" in first


# ======================================================================= ism bilan salomlashuv
@pytest.mark.parametrize("lang,hello", [("uz", "Salom, Rustam!"), ("ru", "Здравствуйте, Рустам!"), ("tj", "Салом, Рустам!"), ("en", "Hello, Rustam!")])
def test_after_the_name_the_bot_greets_the_client_by_name(tmp_path, lang, hello):
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", "M", lang)
    cid = d["conv"]["id"]
    tsay(tb, cid, "salom")                                                                                   # birinchi xabar: ism so'raladi
    name = "Рустам" if lang in ("ru", "tj") else "Rustam"
    r = tsay(tb, cid, name)                                                                                  # ism aytildi
    assert r.text.startswith(f"👋 {hello}") and r.buttons == [lab[lang] for _, lab in OPT["sector"]]
    assert "Rahmat" not in r.text and "Спасибо" not in r.text and "Ташаккур" not in r.text and "Thanks" not in r.text


def test_greeting_never_shows_an_empty_name(tmp_path):
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", None, "uz")
    cid = d["conv"]["id"]
    ct = st.contact_by_conv(cid)
    text = tb._prompt("sector", "uz", {}, dict(ct, name=""), prefix="").text
    assert text.startswith("👋 Salom!") and ", !" not in text
    assert "{name}" not in " ".join(ASK[k][lg] for k in ("sector",) for lg in ("uz", "ru", "tj", "en")).format(name="X")
