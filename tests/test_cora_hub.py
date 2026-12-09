"""Cora Hub: support tickets, chat history and manager alerts reach the Hub through the same signed webhook queue."""
import asyncio
import json
from types import SimpleNamespace as NS

from tests.test_cards_and_flow import give_phone, tbot
from tests.test_telegram import cb_update, tg_update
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
    assert outbox(st, "lead.message")[-1]["message"]["author"] == "Vali"     # the Hub shows who wrote it
    assert st.conv(cid)["human_mode"] == 1
    assert hub(cora, 99999, action="send", text="x") == (False, "conversation_not_found")


def test_hub_base_only_for_a_cora_hub_url(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    assert cora.crm.hub_base == ""
    cora.crm.url, cora.crm.secret = "http://127.0.0.1:8000/api/v1/integrations/bot/webhook", "s"
    assert cora.crm.hub_base == "http://127.0.0.1:8000/api/v1/integrations/bot"


# ------------------------------------------------------------------ photos, voice, files and locations
def media_bot(cora):
    calls = []

    def rec(name):
        async def f(chat_id, *a, **kw):
            calls.append((name, chat_id, a, kw))
            return NS(message_id=1)
        return f

    for name in ("send_photo", "send_video", "send_voice", "send_audio", "send_animation", "send_document", "send_location"):
        setattr(cora.bot, name, rec(name))
    return calls


def test_photo_from_the_hub_reaches_the_customer_with_its_caption(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    cid = give_phone(st)["conv"]["id"]
    calls = media_bot(cora)
    pulled = []

    async def pull_file(key):
        pulled.append(key)
        return b"\x89PNG..." if key == "a" * 32 else None

    cora.crm.pull_file = pull_file
    media = {"key": "a" * 32, "kind": "photo", "name": "chek.png", "mime": "image/png"}
    assert hub(cora, cid, action="send", text="Mana chek", media=media, manager={"name": "Vali"}) == (True, None)
    name, chat, args, kw = calls[-1]
    assert name == "send_photo" and chat == 5 and kw["caption"] == "Mana chek" and args[0].filename == "chek.png"
    assert st.history(cid)[-1]["text"] == "[manager] [photo] Mana chek"
    assert outbox(st, "lead.message")[-1]["message"]["file"] == "a" * 32     # the Hub shows the photo with the line

    voice = {"key": "b" * 32, "kind": "voice", "name": "voice.ogg", "mime": "audio/ogg"}
    assert hub(cora, cid, action="send", media=voice) == (False, "file_not_found")


def test_location_from_the_hub_is_a_map_pin(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    cid = give_phone(st)["conv"]["id"]
    calls = media_bot(cora)
    assert hub(cora, cid, action="send", text="Ofisimiz shu yerda", location={"lat": 38.5598, "lng": 68.787}) == (True, None)
    assert calls[-1][0] == "send_location" and calls[-1][3] == {"latitude": 38.5598, "longitude": 68.787}
    assert to_client(cora)[-1][0] == "Ofisimiz shu yerda"
    assert st.history(cid)[-1]["text"].startswith("[manager] [location] 38.559800,68.787000")


def test_customer_location_and_photo_reach_staff_and_the_hub(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    cid = give_phone(st)["conv"]["id"]
    st.update_conv(cid, human_mode=1, status="handed_off")
    cora.crm.url, cora.crm.secret = "http://127.0.0.1:8000/api/v1/integrations/bot/webhook", "s"
    pushed = []

    async def push_file(key, conv_id, kind, data, mime="", name=""):
        pushed.append((key, conv_id, kind, data, mime))
        return True

    cora.crm.push_file = push_file

    u = tg_update()
    u.message.message_id = 70
    u.message.location = NS(latitude=38.55, longitude=68.78)
    run(cora.on_location(u, ctx))
    assert st.history(cid)[-1]["text"] == "[location] 38.550000,68.780000"

    async def get_file():
        async def dl():
            return bytearray(b"jpegdata")
        return NS(download_as_bytearray=dl)

    u = tg_update()
    u.message.message_id = 71
    u.message.photo = [NS(file_size=10, get_file=get_file)]
    u.message.caption = "singan printer"
    for k in ("document", "video", "animation", "sticker"):
        setattr(u.message, k, None)
    run(cora.on_photo(u, ctx))
    run(asyncio.sleep(0.05))
    key = outbox(st, "lead.message")[-1]["message"]["file"]
    assert st.history(cid)[-1]["text"] == "[photo] singan printer"
    assert pushed == [(key, cid, "photo", b"jpegdata", "image/jpeg")]


def test_live_flush_sends_only_hub_messages_and_never_twice(tmp_path):
    import httpx
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    seen = []
    cora.crm.client = httpx.AsyncClient(transport=httpx.MockTransport(lambda r: seen.append(r.headers["X-Cora-Event"]) or httpx.Response(200)))
    cid = make_lead(st)
    st.enqueue("lead.message", {"event": "lead.message", "conversation_id": cid}, "webhook", cid)
    st.enqueue("lead.created", {"event": "lead.created"}, "bito", cid)

    async def both():
        return await asyncio.gather(cora.crm.flush_live(), cora.crm.flush_live())

    run(both())
    assert seen.count("lead.message") == 1                     # the lock: never sent twice
    assert st.due_outbox(sink="bito")                           # BITO waits for the regular minute job
    assert run(cora.crm.flush_live()) == 0


def test_hub_sends_a_login_code_to_a_staff_member(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/h")
    cora.bot.sent.clear()
    r = run(cora.hub_command({"id": 7, "conversation_id": "staff", "action": "staff_dm",
                              "payload": {"tg_id": 4242, "text": "Cora kirish kodi: 123456"}}))
    assert r == (True, None)
    assert [(c, t) for c, t, kw in cora.bot.sent] == [(4242, "Cora kirish kodi: 123456")]
    assert outbox(st, "bot.notice") == [] and outbox(st, "lead.message") == []
    assert run(cora.hub_command({"id": 8, "conversation_id": "staff", "action": "staff_dm",
                                 "payload": {"tg_id": "x", "text": "a"}})) == (False, "bad_recipient")


def test_staff_links_their_telegram_through_a_start_link(tmp_path):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/api/v1/integrations/bot/webhook")
    cora.crm.secret = cora.crm.secret or "s"
    calls = []

    async def hub_post(path, data):
        calls.append((path, data))
        return {"ok": True, "text": "✅ Telegram Cora hisobingizga ulandi (Ali)."} if data["token"] == "good" else \
            {"ok": False, "error": "expired", "lang": "uz"}

    cora.crm._hub_post = hub_post
    cora.bot.sent.clear()
    ctx.args = ["link_good"]
    run(cora.cmd_start(tg_update(uid=4242, text="/start link_good"), ctx))
    assert calls == [("/staff-link", {"token": "good", "tg_id": 4242, "username": ""})]
    assert cora.bot.sent[-1][1].startswith("✅")
    ctx.args = ["link_bad<script>"]
    run(cora.cmd_start(tg_update(uid=4242, text="/start link_bad"), ctx))
    assert calls[-1][1]["token"] == "badscript" and "eskirgan" in cora.bot.sent[-1][1]
    # a staff link never opens a customer conversation or a lead
    assert outbox(st, "lead.created") == [] and outbox(st, "lead.message") == []
    ctx.args = []


# ------------------------------------------------------------------ staff tell the bot about a payment
def staff_bot(tmp_path, answer):
    cora, st, ctx = tbot(tmp_path, crm_url="https://crm.example/api/v1/integrations/bot/webhook")
    cora.crm.secret = cora.crm.secret or "s"
    calls = []

    async def staff_payment(data):
        calls.append(data)
        if data.get("probe"):
            return {"staff": data["tg_id"] == 4242}
        return answer(data)

    cora.crm.staff_payment = staff_payment
    cora.bot.sent.clear()
    return cora, st, ctx, calls


def photo_update(uid=4242, caption=None, mime=None):
    async def get_file():
        return NS(download_as_bytearray=lambda: asyncio.sleep(0, result=bytearray(b"\x89PNG-receipt")))
    upd = tg_update(uid=uid)
    upd.message.caption, upd.message.message_id = caption, 77
    if mime:
        upd.message.photo, upd.message.document = [], NS(mime_type=mime, file_size=100, file_name="chek.pdf", get_file=get_file)
    else:
        upd.message.photo, upd.message.document = [NS(file_size=100, get_file=get_file)], None
    return upd


def test_staff_receipt_and_line_go_to_the_hub_and_stop_the_customer_flow(tmp_path):
    import pytest
    from telegram.ext import ApplicationHandlerStop

    cora, st, ctx, calls = staff_bot(tmp_path, lambda d: {
        "staff": True, "handled": True, "text": "✅ <b>To'lov qo'shildi</b>",
        "buttons": [[{"text": "↩️ Bekor qilish", "data": "x:5"}]]})
    with pytest.raises(ApplicationHandlerStop):
        run(cora.on_staff_payment(photo_update(caption="Tanga Market 3 oy"), ctx))
    sent = calls[-1]
    assert sent["tg_id"] == 4242 and sent["text"] == "Tanga Market 3 oy"
    assert sent["file"]["mime"] == "image/jpeg" and sent["file"]["data"]
    chat, text, kw = cora.bot.sent[-1]
    assert chat == 4242 and "To'lov qo'shildi" in text
    assert kw["reply_markup"].inline_keyboard[0][0].callback_data == "sp:x:5"
    # nothing reached the customer pipeline or the Hub chat
    assert outbox(st, "lead.message") == [] and outbox(st, "bot.notice") == []


def test_customers_and_unrelated_staff_text_are_left_alone(tmp_path):
    cora, st, ctx, calls = staff_bot(tmp_path, lambda d: {"staff": True, "handled": False})
    run(cora.on_staff_payment(photo_update(uid=5, caption="chek"), ctx))          # a customer: only probed, once
    run(cora.on_staff_payment(photo_update(uid=5, caption="chek"), ctx))
    assert [c for c in calls if c["tg_id"] == 5] == [{"tg_id": 5, "probe": True}]
    run(cora.on_staff_payment(tg_update(uid=4242, text="salom"), ctx))            # staff, but not a payment
    assert calls[-1] == {"tg_id": 4242, "text": "salom"} and cora.bot.sent == []
    run(cora.on_staff_payment(photo_update(mime="application/zip"), ctx))         # not a receipt: not sent
    assert "file" not in calls[-1]


def test_staff_payment_buttons_edit_the_message(tmp_path):
    cora, st, ctx, calls = staff_bot(tmp_path, lambda d: {
        "staff": True, "handled": True, "text": "↩️ To'lov bekor qilindi", "buttons": []})
    cb_update.edits.clear()
    upd = cb_update("sp:x:5", chat=4242, uid=4242)
    run(cora.on_callback(upd, ctx))
    assert calls[-1] == {"tg_id": 4242, "button": "x:5"}
    assert cb_update.edits[-1][0][0] == "↩️ To'lov bekor qilindi"
