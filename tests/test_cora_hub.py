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
