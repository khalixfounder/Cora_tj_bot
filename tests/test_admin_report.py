"""Admin to'liq holati (/status, kunlik xulosa): xodimlar reytingi, javobsiz savollar, mijozlar bahosi — hammasi bazadan."""
import json
import time

from cora import admin_report
from tests.test_cards_and_flow import tbot
from tests.test_group_assistant import gmsg
from tests.test_integrations import run
from tests.test_support_group import GRP, with_group
from tests.test_telegram import tg_update


def seed(st):
    now = time.time()
    a = st.get_or_create("telegram", "11", "A")["conv"]["id"]
    b = st.get_or_create("telegram", "12", "B")["conv"]["id"]
    st.update_conv(a, reported_ts=now - 3600, handoff_ts=now - 3600, claimed_ts=now - 3300, manager_id=555, manager_name="Ali Valiyev",
                   lead_status="done", done_ts=now - 600, tier="A")
    st.update_conv(b, reported_ts=now - 7200, claimed_ts=now - 7000, manager_id=556, manager_name="Vali", lead_status="pending", tier="B")
    s1 = st.add_service(a, now - 3600, 555, "Ali Valiyev")
    st.rate_service(s1, 5)
    st.set_service_reason(s1, "Juda tez yordam berdi")
    s2 = st.add_service(b, now - 7200, 556, "Vali")
    st.rate_service(s2, 2)
    st.gap_add("BITO da Kaspi QR bormi?", "k1", "uz", "group")
    st.log("bot", "qa_answer", "1", {"entry": "price"})
    st.log("bot", "qa_group", "chat:1", {"kind": "answer", "entry": "price", "auto": False})
    st.log("bot", "qa_none", "2", {"entry": ""})


def test_full_status_ranks_staff_and_shows_gaps_and_ratings(tmp_path):
    cora, st, ctx = tbot(tmp_path, manager=900)
    seed(st)
    text = admin_report.build(st, cora.qa, cora.s)
    assert text.index("<b>Ali Valiyev</b>") < text.index("<b>Vali</b>")                          # yaxshi baho — tepada
    assert "🥇" in text and "⭐5.0 (1)" in text and "⚠️ 1 past baho" in text
    assert "Kaspi QR" in text and "/teach" in text                                 # qaysi savolga javob yo'q
    assert "javob berildi: 2" in text and "javobsiz: 1" in text and "(2)" in text  # bilim bazasi statistikasi + ko'p so'ralgan
    assert "Juda tez yordam berdi" in text and "Bugungi hisobotlar" in text and "Shablon rejimi" in text


def test_status_command_full_for_admin_short_for_staff(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    seed(st)
    run(cora.cmd_status(gmsg(GRP, 556, "/status"), ctx))                            # oddiy xodim — qisqa holat
    assert "Xodimlar reytingi" not in cora.bot.sent[-1][1]
    run(cora.cmd_status(gmsg(GRP, 900, "/status"), ctx))                            # admin guruhda ham to'liq ko'radi
    assert "Xodimlar reytingi" in cora.bot.sent[-1][1] and "an:today" in str(cora.bot.sent[-1][2]["reply_markup"])
    run(cora.job_digest(ctx))                                                        # kunlik xulosa ham to'liq
    assert any("Xodimlar reytingi" in t and "Kaspi" in t for c, t, _ in cora.bot.sent if c == -100)


def test_admin_broadcast_needs_confirmation_and_reaches_every_client(tmp_path):
    from types import SimpleNamespace as NS
    cora, st, ctx = tbot(tmp_path, manager=900)
    for uid in ("11", "12", "13"):
        st.get_or_create("telegram", uid, "M")
    bad = st.get_or_create("telegram", "14", "Spam")["contact"]["id"]
    st.update_contact(bad, blocked_until=time.time() + 3600)                         # bloklangan — olmaydi
    run(cora.cmd_broadcast(tg_update(uid=555, text="/xabar Salom hammaga"), ctx))    # begona — hech narsa
    assert cora.bot.sent == []
    run(cora.cmd_broadcast(tg_update(uid=900, chat=900, text="/xabar Yangi aksiya!"), ctx))
    assert "Qabul qiluvchilar: <b>3</b>" in cora.bot.sent[-1][1] and "bc:go" in str(cora.bot.sent[-1][2]["reply_markup"])
    assert not any(c in (11, 12, 13) for c, _, _ in cora.bot.sent)                  # tasdiqsiz hech kimga ketmadi

    def cb(data, uid=900):
        async def noop(*a, **k):
            return None
        q = NS(data=data, from_user=NS(id=uid, full_name="Admin"), message=NS(chat_id=900, message_id=5), answer=noop, edit_message_reply_markup=noop)
        return NS(callback_query=q, effective_chat=NS(id=900, type="private"), effective_user=q.from_user)
    run(cora.on_callback(cb("bc:go"), ctx))
    got = sorted(c for c, t, _ in cora.bot.sent if t == "Yangi aksiya!")
    assert got == [11, 12, 13] and "3 ta mijozga" in cora.bot.sent[-1][1]
    run(cora.on_callback(cb("bc:go"), ctx))                                          # ikkinchi bosish — qayta yubormaydi
    assert sorted(c for c, t, _ in cora.bot.sent if t == "Yangi aksiya!") == [11, 12, 13]



def test_broadcast_simple_flow_command_then_message_then_confirm(tmp_path):
    """Skrinshot: «/xabar» → yo'riqnoma → admin e'lonni yozdi, lekin u mijoz javobi bo'lib ketdi. Endi: /xabar → keyingi xabar = e'lon."""
    from types import SimpleNamespace as NS
    cora, st, ctx = tbot(tmp_path, manager=900)
    for uid in ("11", "12"):
        st.get_or_create("telegram", uid, "M")
    ctx.args = []
    run(cora.cmd_broadcast(tg_update(uid=900, chat=900, text="/xabar"), ctx))
    assert "E'lonni hozir shu yerga yuboring" in cora.bot.sent[-1][1]
    msg = tg_update(uid=900, chat=900, text="Assalomu aleykum, yangi aksiya!")
    msg.message.message_id = 77
    assert run(cora._bcast_capture(msg, ctx)) is True                                 # mijoz oqimiga o'tmadi — e'lon sifatida olindi
    assert "Qabul qiluvchilar: <b>2</b>" in cora.bot.sent[-1][1]
    assert not cora.store.history(st.get_or_create("telegram", "900")["conv"]["id"])   # admin sinov suhbatiga yozilmadi
    assert run(cora._bcast_capture(tg_update(uid=900, chat=900, text="keyingi oddiy xabar"), ctx)) is False   # faqat bitta xabar olinadi

    def cb(data):
        async def noop(*a, **k):
            return None
        q = NS(data=data, from_user=NS(id=900, full_name="Admin"), message=NS(chat_id=900, message_id=5), answer=noop, edit_message_reply_markup=noop)
        return NS(callback_query=q, effective_chat=NS(id=900, type="private"), effective_user=q.from_user)
    run(cora.on_callback(cb("bc:go"), ctx))
    copies = sorted(c for c, *_ in cora.bot.copied)
    assert copies == [11, 12] and all(fr == 900 and mid == 77 for _, fr, mid, _ in cora.bot.copied)
    run(cora.cmd_broadcast(tg_update(uid=900, chat=900, text="/xabar"), ctx))
    assert run(cora._bcast_capture(tg_update(uid=900, chat=900, text="bekor"), ctx)) is True
    assert "Bekor qilindi" in cora.bot.sent[-1][1]



def test_broadcast_reaches_clients_groups_and_admin_channels(tmp_path):
    """«hammaga — guruh, kanallar hammasiga bittada e'lon»: mijozlar + bot a'zo guruhlar + admin qo'shgan kanallar; «faqat mijozlarga» ham bor."""
    from types import SimpleNamespace as NS
    from tests.test_group_assistant import gmsg
    cora, st, ctx = tbot(tmp_path, manager=900)
    st.get_or_create("telegram", "11", "M")
    run(cora._log_update(gmsg(-7001, 555, "salom"), ctx))                            # bot oldindan a'zo bo'lgan guruh — yozuvdan taniladi
    def member(chat_id, ctype, by, status="administrator"):
        return NS(my_chat_member=NS(chat=NS(id=chat_id, type=ctype, title="Kanal"), new_chat_member=NS(status=status),
                                    from_user=NS(id=by, is_bot=False, language_code="ru")))
    run(cora.on_my_chat_member(member(-8001, "channel", 900), ctx))                  # admin qo'shgan kanal — qoladi
    run(cora.on_my_chat_member(member(-8002, "channel", 555), ctx))                  # begona kanal — chiqadi
    assert -8002 in cora.bot.left and -8001 not in cora.bot.left
    run(cora.on_my_chat_member(member(-7002, "supergroup", 555, "member"), ctx))     # yangi guruh
    run(cora.on_my_chat_member(member(-7002, "supergroup", 555, "kicked"), ctx))     # chiqarib yuborildi — ro'yxatdan tushadi
    ctx.args = []
    run(cora.cmd_broadcast(tg_update(uid=900, chat=900, text="/xabar"), ctx))
    m = tg_update(uid=900, chat=900, text="E'lon!")
    m.message.message_id = 55
    run(cora._bcast_capture(m, ctx))
    assert "mijozlar 1 · guruhlar 1 · kanallar 1" in cora.bot.sent[-1][1] and "bc:dm" in str(cora.bot.sent[-1][2]["reply_markup"])

    def cb(data):
        async def noop(*a, **k):
            return None
        q = NS(data=data, from_user=NS(id=900, full_name="Admin"), message=NS(chat_id=900, message_id=5), answer=noop, edit_message_reply_markup=noop)
        return NS(callback_query=q, effective_chat=NS(id=900, type="private"), effective_user=q.from_user)
    run(cora.on_callback(cb("bc:go"), ctx))
    assert sorted(c for c, *_ in cora.bot.copied) == [-8001, -7001, 11]
    assert "1 ta mijozga va 2 ta guruh/kanalga" in cora.bot.sent[-1][1]


def test_real_ptb_broadcast_flow_command_message_confirm(tmp_path):
    """Haqiqiy PTB yo'nalishi: /xabar → keyingi xabar (group -2 ushlagich) e'lon bo'ladi, mijoz oqimiga TUSHMAYDI → «Hammasiga» → nusxa."""
    from telegram import Bot, Update
    from cora import crm
    from cora.bot import CoraBot
    from cora.knowledge import AdminKB
    from cora.store import Store
    from cora.template_brain import TemplateBrain
    from tests.test_e2e import FakeRequest
    from tests.test_integrations import settings
    s = settings(tmp_path, anthropic_key="", mode="template", manager_chat_id=900, manager_user_ids=())
    st, kb = Store(":memory:"), AdminKB(s.kb_path)
    for uid in ("11", "12"):
        st.get_or_create("telegram", uid, "M")
    cora = CoraBot(s, st, kb, TemplateBrain(s, st, kb), crm=crm.Crm(st, ""))
    fr = FakeRequest()
    app = cora.build(bot=Bot("123456:ABC-DEF", request=fr))
    chat = {"id": 900, "type": "private", "first_name": "Admin"}
    n = {"i": 0}

    def msg(text):
        n["i"] += 1
        m = {"message_id": 100 + n["i"], "date": int(time.time()), "chat": chat, "from": {"id": 900, "is_bot": False, "first_name": "Admin"}, "text": text}
        if text.startswith("/"):
            m["entities"] = [{"type": "bot_command", "offset": 0, "length": len(text.split()[0])}]
        return {"update_id": n["i"], "message": m}

    async def go():
        await app.initialize()
        for u in (msg("/xabar"), msg("Hurmatli mijozlar, ertaga aksiya!")):
            await app.process_update(Update.de_json(u, app.bot))
        sent = fr.sent()
        assert "E'lonni hozir" in sent[-2]["text"] and "Qabul qiluvchilar" in sent[-1]["text"]
        assert "bc:go" in json.dumps(sent[-1]["reply_markup"]) if isinstance(sent[-1]["reply_markup"], dict) else "bc:go" in str(sent[-1]["reply_markup"])
        assert not st.history(st.get_or_create("telegram", "900")["conv"]["id"])         # e'lon admin sinov suhbatiga yozilmadi
        n["i"] += 1
        cbq = {"update_id": n["i"], "callback_query": {"id": "q1", "from": {"id": 900, "is_bot": False, "first_name": "Admin"}, "chat_instance": "x",
                                                       "data": "bc:go", "message": {"message_id": 999, "date": int(time.time()), "chat": chat, "text": "p"}}}
        await app.process_update(Update.de_json(cbq, app.bot))
        copies = [p for name, p in fr.calls if name == "copyMessage"]
        assert sorted(int(p["chat_id"]) for p in copies) == [11, 12] and all(int(p["message_id"]) == 102 for p in copies)
        assert "2 ta mijozga" in fr.sent()[-1]["text"]
        await app.shutdown()
    run(go())
