"""Cora Hub: support tickets, chat history and manager alerts reach the Hub through the same signed webhook queue."""
import json

from tests.test_cards_and_flow import give_phone, tbot
from tests.test_integrations import make_lead, run


def outbox(st, event):
    return [json.loads(r["payload"]) for r in st._q("SELECT payload FROM outbox WHERE event=? ORDER BY id", (event,))]


def test_lead_payload_carries_kind_problem_and_history(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    cid = make_lead(st)
    st.add_message(cid, "user", "Salom, kassa ishlamayapti")
    st.merge_slots(cid, {"problem": "Kassa ishlamayapti", "ticket_ts": 1.0})
    cora.crm.emit("lead.handoff", st.conv(cid), st.contact_by_conv(cid))
    p = outbox(st, "lead.handoff")[-1]
    assert p["kind"] == "support" and p["problem"]["text"] == "Kassa ishlamayapti"
    assert p["customer"]["sector"] == "construction"
    assert any(m["text"] == "Salom, kassa ishlamayapti" and m["role"] == "user" for m in p["transcript"])


def test_messages_go_live_only_for_contacts_with_a_phone(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    anon = st.get_or_create("telegram", "8", "Anon", "uz")["conv"]["id"]
    st.add_message(anon, "user", "raqamsiz")
    known = give_phone(st, uid="9")["conv"]["id"]
    st.add_message(known, "user", "raqamli")
    msgs = outbox(st, "lead.message")
    assert [m["message"]["text"] for m in msgs] == ["raqamli"] and msgs[0]["conversation_id"] == known


def test_staff_alerts_are_mirrored_but_cards_are_not(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    run(cora._send_threaded(-100, "⚠️ Mijoz operator so'radi · conv#12"))
    run(cora._send(cora.bot, -100, "LID kartasi", safe_html=True, _hub=False))
    run(cora._send(cora.bot, 5, "mijozga javob"))
    notes = outbox(st, "bot.notice")
    assert len(notes) == 1 and notes[0]["conversation_id"] == 12 and "operator" in notes[0]["notice"]["text"]


def test_nothing_is_queued_without_a_hub_url(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    cid = give_phone(st)["conv"]["id"]
    st.add_message(cid, "user", "salom")
    run(cora._send_threaded(-100, "⚠️ alert"))
    assert st._q("SELECT count(*) c FROM outbox")[0]["c"] == 0


# ------------------------------------------------------------------ Hub -> bot -> customer
def hub(cora, conv, action="status", **payload):
    return run(cora.hub_command({"id": 1, "conversation_id": conv, "action": action, "payload": payload}))


def to_client(cora, uid=5):
    return [(t, kw) for c, t, kw in cora.bot.sent if c == uid]


def test_take_it_in_the_hub_tells_the_customer_in_their_language(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    cid = give_phone(st, lang="ru")["conv"]["id"]
    cora.bot.sent.clear()
    assert hub(cora, cid, status="claim", notify=True, manager={"id": 0, "name": "Abdurahmon Xalilov"}) == (True, None)
    texts = [t for t, _ in to_client(cora)]
    assert any("С вами связывается наш сотрудник" in t and "Abdurahmon" in t for t in texts)
    assert st.conv(cid)["manager_name"] == "Abdurahmon Xalilov"
    assert outbox(st, "lead.claimed")


def test_resolved_in_the_hub_asks_for_a_five_star_rating(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    cid = give_phone(st, lang="uz")["conv"]["id"]
    st.merge_slots(cid, {"problem": "Printer"})
    cora.bot.sent.clear()
    assert hub(cora, cid, status="cont", manager={"name": "Ali"}) == (True, None)
    text, kw = to_client(cora)[-1]
    assert "hal qilindi" in text and "Ali" in text
    buttons = kw["reply_markup"].inline_keyboard[0]
    assert [b.text for b in buttons] == ["1⭐", "2⭐", "3⭐", "4⭐", "5⭐"]
    assert st.conv(cid)["lead_status"] == "done"
    # reopened, resolved again -> a new rating request
    hub(cora, cid, status="pend")
    cora.bot.sent.clear()
    hub(cora, cid, status="cont", manager={"name": "Ali"})
    assert any(b.text == "5⭐" for b in to_client(cora)[-1][1]["reply_markup"].inline_keyboard[0])


def test_message_from_the_hub_reaches_the_customer_and_the_history(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    cid = give_phone(st)["conv"]["id"]
    cora.bot.sent.clear()
    assert hub(cora, cid, action="send", text="Ertaga 10:00 da kelamiz", manager={"name": "Vali"}) == (True, None)
    assert to_client(cora)[-1][0] == "Ertaga 10:00 da kelamiz"
    assert st.history(cid)[-1]["text"] == "[manager] Ertaga 10:00 da kelamiz"
    assert st.conv(cid)["human_mode"] == 1
    assert hub(cora, 99999, action="send", text="x") == (False, "conversation_not_found")


def test_hub_base_only_for_a_cora_hub_url(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    assert cora.crm.hub_base == ""
    cora.crm.url, cora.crm.secret = "http://127.0.0.1:8000/api/v1/integrations/bot/webhook", "s"
    assert cora.crm.hub_base == "http://127.0.0.1:8000/api/v1/integrations/bot"
