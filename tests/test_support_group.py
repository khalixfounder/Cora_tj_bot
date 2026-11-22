"""Support guruhi: menejer botni qo'shsa / guruhda /start bossa avtomatik ulanadi; hamma karta, operator so'rovi va mijoz xabari guruhga ham tushadi
(General yoki /topic bilan tanlangan mavzu); a'zolar operativ amallarni bosa oladi, KP/rad etish faqat menejerga. Skrinshot: bot guruhga qo'shilishi bilan chiqib ketardi."""
import asyncio
import dataclasses
import time
from types import SimpleNamespace as NS

import pytest
from telegram import Bot, Update
from telegram.error import Forbidden

from cora import crm
from cora.bot import CoraBot
from cora.filters import RateLimiter, wants_operator
from cora.knowledge import AdminKB
from cora.store import Store
from cora.template_brain import TemplateBrain
from tests.test_cards_and_flow import cards, say, tbot
from tests.test_e2e import FakeRequest
from tests.test_integrations import make_lead, run, settings
from tests.test_telegram import cb_update, tg_update

GRP = -1001


def my_member(chat_id, by=900, ctype="supergroup", status="member", title="Support"):
    return NS(my_chat_member=NS(chat=NS(id=chat_id, type=ctype, title=title), new_chat_member=NS(status=status), from_user=NS(id=by, is_bot=False)))


def group_msg(chat_id, uid, text, reply_to=None, thread=None):
    msg = NS(text=text, chat_id=chat_id, caption=None, reply_to_message=NS(message_id=reply_to) if reply_to else None,
             from_user=NS(id=uid, full_name=f"Xodim{uid}", is_bot=False), message_thread_id=thread, is_topic_message=bool(thread),
             reply_text=lambda *a, **k: asyncio.sleep(0))
    return NS(message=msg, effective_user=NS(id=uid, full_name=f"Xodim{uid}", language_code="uz", is_bot=False),
              effective_chat=NS(id=chat_id, type="supergroup", title="Support"), callback_query=None)


def with_group(tmp_path, **kw):
    cora, st, ctx = tbot(tmp_path, **kw)
    run(cora.on_my_chat_member(my_member(GRP), ctx))
    cora.bot.sent.clear()
    return cora, st, ctx


# ======================================================================= ulanish
def test_manager_adding_the_bot_registers_the_support_group_and_it_survives_restart(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    run(cora.on_my_chat_member(my_member(GRP, by=900), ctx))
    assert cora.s.support_chat_id == GRP and st.kv_get("support_chat_id") == str(GRP) and cora.bot.left == []
    assert any(c == GRP and "Support guruhi ulandi" in t for c, t, _ in cora.bot.sent)                       # guruhga salomlashuv
    assert any(c == -100 and "Support guruhi ulandi" in t for c, t, _ in cora.bot.sent)                      # menejerga xabar
    again = CoraBot(dataclasses.replace(cora.s, support_chat_id=0), st, cora.kb, cora.brain, crm=cora.crm)
    assert again.s.support_chat_id == GRP                                                                      # qayta ishga tushganda saqlanadi
    assert st.db.execute("SELECT count(*) c FROM audit_log WHERE action='support_group_registered'").fetchone()["c"] == 1


def test_stranger_adding_the_bot_gets_a_grace_period_and_manager_start_in_the_group_registers_it(tmp_path):
    """Qat'iy rejim (GROUPS_OPEN=0)."""
    cora, st, ctx = tbot(tmp_path, groups_open=False)
    jobs = []
    ctx.job_queue = NS(run_once=lambda cb, when, data=None, name=None: jobs.append((when, data)))
    run(cora.on_my_chat_member(my_member(-1002, by=555), ctx))
    assert cora.s.support_chat_id == 0 and jobs == [(900, -1002)] and cora.bot.left == []
    assert any(c == -1002 and "/start" in t for c, t, _ in cora.bot.sent)                                     # ko'rsatma: menejer /start yozsin
    run(cora.cmd_start(group_msg(-1002, 555, "/start"), ctx))                                                  # begona /start — ulanmaydi
    assert cora.s.support_chat_id == 0
    run(cora.cmd_start(group_msg(-1002, 900, "/start"), ctx))                                                  # menejer /start — ulanadi
    assert cora.s.support_chat_id == -1002
    run(cora.job_leave_group(NS(job=NS(data=-1002), bot=ctx.bot)))                                             # muddati o'tdi, lekin ulangan — chiqmaydi
    assert cora.bot.left == []


def test_group_start_help_and_support_command_rules(tmp_path):
    cora, st, ctx = tbot(tmp_path)
    run(cora.cmd_start(group_msg(-1003, 555, "/start"), ctx))                                                  # begona guruh, begona odam: ulanmaydi, lekin JIM ham emas
    assert cora.s.support_chat_id == 0 and len(cora.bot.sent) == 1 and cora.bot.sent[0][0] == -1003
    assert "/ask" in cora.bot.sent[0][1]                                                                       # ochiq rejim: savol berish yo'li aytiladi
    run(cora.cmd_start(group_msg(-1003, 555, "/start"), ctx))                                                  # darhol qayta — spam bo'lmasin
    run(cora.cmd_support(group_msg(-1003, 555, "/support"), ctx))
    assert cora.s.support_chat_id == 0 and len(cora.bot.sent) == 1
    cora.bot.sent.clear()
    run(cora.cmd_support(group_msg(-1003, 900, "/support"), ctx))                                              # menejer /support — ulaydi
    assert cora.s.support_chat_id == -1003
    cora.bot.sent.clear()
    run(cora.cmd_start(group_msg(-1003, 555, "/start"), ctx))                                                  # ulangan guruhda hamma yordam matnini oladi
    assert "Men olaman" in cora.bot.sent[-1][1] and cora.bot.sent[-1][0] == -1003
    cora.bot.sent.clear()
    run(cora.cmd_start(group_msg(-100, 900, "/start"), ctx))                                                   # menejer guruhida audit boshlanmaydi: menejerga xodim yordami
    assert len(cora.bot.sent) == 1 and cora.bot.sent[0][0] == -100 and "/pending" in cora.bot.sent[0][1] and "Salom" not in cora.bot.sent[0][1]
    cora.bot.sent.clear()
    run(cora.cmd_start(group_msg(-100, 555, "/start"), ctx))                                                   # menejer guruhidagi begona a'zoga — jim
    assert cora.bot.sent == []


def test_open_mode_manager_start_in_another_group_does_not_silently_move_the_support_group(tmp_path):
    """Support guruhi bor: menejer boshqa (mijozlar) guruhida /start yozsa yoki botni qo'shsa — Support JIMGINA ko'chmaydi
    (aks holda lid kartalari, telefon raqamlari mijozlar guruhiga tushib qolardi). Ko'chirish faqat aniq /support bilan."""
    cora, st, ctx = with_group(tmp_path)
    assert cora.s.support_chat_id == GRP
    run(cora.cmd_start(group_msg(-2001, 900, "/start"), ctx))
    assert cora.s.support_chat_id == GRP and "/support" in cora.bot.sent[-1][1] and cora.bot.sent[-1][0] == -2001
    run(cora.on_my_chat_member(my_member(-2002, by=900), ctx))
    assert cora.s.support_chat_id == GRP
    assert any(c == -100 and "/support" in t for c, t, _ in cora.bot.sent)                                    # menejerga: qanday ko'chirish mumkin
    run(cora.cmd_support(group_msg(-2001, 900, "/support"), ctx))                                              # aniq buyruq — ko'chadi
    assert cora.s.support_chat_id == -2001


def test_support_command_in_the_managers_private_chat_shows_the_state(tmp_path):
    cora, st, ctx = tbot(tmp_path, manager=900)
    u = tg_update(uid=900, chat=900, text="/support")
    run(cora.cmd_support(u, ctx))
    assert "ulanmagan" in cora.bot.sent[-1][1] and cora.bot.sent[-1][0] == 900
    run(cora.on_my_chat_member(my_member(GRP, by=900), ctx))                                                   # shaxsiy menejer chati: raqamli ID
    assert cora.s.support_chat_id == GRP
    run(cora.cmd_support(tg_update(uid=900, chat=900, text="/support"), ctx))
    assert "ulangan" in cora.bot.sent[-1][1]
    n = len(cora.bot.sent)
    run(cora.cmd_support(tg_update(uid=555, chat=555, text="/support"), ctx))                                  # begona
    assert len(cora.bot.sent) == n


def test_support_group_follows_supergroup_migration(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid, final=True))
    old_card = st.support_card(cid, GRP)
    run(cora.on_migrate(NS(message=NS(chat_id=GRP, migrate_to_chat_id=-100200)), ctx))
    assert cora.s.support_chat_id == -100200 and st.kv_get("support_chat_id") == "-100200" and st.support_card(cid, -100200) == old_card
    run(cora.on_migrate(NS(message=NS(chat_id=-555, migrate_to_chat_id=-1)), ctx))                              # begona guruh e'tiborsiz
    assert cora.s.support_chat_id == -100200


# ======================================================================= hamma narsa guruhga ham
def test_cards_go_to_the_manager_chat_and_the_support_group_and_stay_in_sync(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid, final=True))
    mgr, grp = cards(cora, -100), cards(cora, GRP)
    assert len(mgr) == 1 and len(grp) == 1 and mgr[0][1] == grp[0][1] and "message_thread_id" not in grp[0][2]      # General: mavzu ko'rsatilmaydi
    gm, mm = st.support_card(cid, GRP), st.conv(cid)["report_msg_id"]
    assert gm and mm and cora.fwd_support[(GRP, gm)] == cid
    # guruh a'zosi (menejer emas) «Olaman» bosdi → ikkala karta joyida yangilandi
    run(cora.on_callback(cb_update(f"mg:claim:{cid}", chat=GRP, uid=555, msg_id=gm), ctx))
    edited = {(c, m) for c, m, _, _ in cora.bot.edits}
    assert (-100, mm) in edited and (GRP, gm) in edited and st.conv(cid)["manager_id"] == 555
    assert len(cards(cora, GRP)) == 1 and len(cards(cora, -100)) == 1                                            # yangi karta yaratilmadi
    run(cora.on_callback(cb_update(f"mg:done:{cid}", chat=GRP, uid=555, msg_id=gm), ctx))
    assert st.conv(cid)["lead_status"] == "done" and "BAJARILDI" in [t for c, m, t, _ in cora.bot.edits if (c, m) == (GRP, gm)][-1]
    cora.bot.sent.clear()
    run(cora.on_callback(cb_update(f"mg:show:{cid}", chat=GRP, uid=555), ctx))                                   # /pending tugmasi: guruhdagi kartaga o'tkazadi
    assert cora.bot.sent[-1][0] == GRP and cora.bot.sent[-1][2]["reply_to_message_id"] == gm


def test_members_cannot_use_manager_only_actions_but_the_manager_can_inside_the_group(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid, final=True))
    gm = st.support_card(cid, GRP)
    for action in ("kp", "kps", "rej", "ask"):
        run(cora.on_callback(cb_update(f"mg:{action}:{cid}", chat=GRP, uid=555, msg_id=gm), ctx))
        assert "🔒" in str(cb_update.answers[-1])
    run(cora.on_callback(cb_update(f"mg:rr:{cid}:price", chat=GRP, uid=555, msg_id=gm), ctx))
    assert st.conv(cid)["lead_status"] == "pending" and not [d for d in cora.bot.docs if d[1][:4] == b"%PDF"]      # KP yuborilmadi (faqat kalendar .ics)
    assert st.db.execute("SELECT count(*) c FROM audit_log WHERE action='support_member_tried_manager_action'").fetchone()["c"] == 5
    run(cora.on_callback(cb_update(f"mg:kp:{cid}", chat=GRP, uid=900, msg_id=gm), ctx))                          # menejer o'zi — mumkin
    assert cora.bot.docs[-1][0] == GRP and cora.bot.docs[-1][1][:4] == b"%PDF"
    run(cora.on_callback(cb_update(f"mg:claim:{cid}", chat=-9999, uid=555, msg_id=gm), ctx))                     # boshqa guruh — hech narsa
    assert st.conv(cid)["manager_id"] is None


def test_operator_request_reaches_the_group_and_members_can_answer_the_client(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid = make_lead(st)
    ct, cv = st.contact_by_conv(cid), st.conv(cid)
    assert run(cora.handoff_now(ct, cv, "client_requested_operator")) is True
    grp = cards(cora, GRP)
    assert len(grp) == 1 and "OPERATORGA" in grp[0][1] and grp[0][2].get("disable_notification") is not True      # operator kutayotgan mijoz: ovozli
    gm = st.support_card(cid, GRP)
    # mijoz yozdi (inson rejimi) → guruhga, kartaga reply qilib
    run(cora.relay_to_managers(st.conv(cid), ct, "Hoy, bormisizlar?"))
    relay = [x for x in cora.bot.sent if x[0] == GRP and x[1].startswith("💬")]
    assert relay and "Hoy, bormisizlar?" in relay[-1][1] and relay[-1][2]["reply_to_message_id"] == gm
    assert not [x for x in cora.bot.sent if x[0] == -100 and x[1].startswith("💬")]                               # menejer chatiga takror emas
    rid = max(m for (c, m) in cora.fwd_support if c == GRP)
    # a'zo relay'ga reply qildi → mijozga yetadi va lid unga biriktiriladi (avto-davom etmasin)
    run(cora.on_text(group_msg(GRP, 555, "Salom, men xodimman", reply_to=rid), ctx))
    assert cora.bot.sent[-1][:2] == (77, "Salom, men xodimman")
    c2 = st.conv(cid)
    assert c2["manager_id"] == 555 and c2["manager_name"] == "Xodim555" and c2["human_mode"] == 1
    run(cora.on_text(group_msg(GRP, 556, "kartaga reply", reply_to=gm), ctx))                                    # kartaning o'ziga reply ham ishlaydi
    assert cora.bot.sent[-1][:2] == (77, "kartaga reply") and st.conv(cid)["manager_id"] == 555                   # birinchi olgan o'zgarmaydi
    n = len(cora.bot.sent)
    run(cora.on_text(group_msg(GRP, 555, "reply'siz oddiy gap"), ctx))                                           # reply bo'lmasa — jim
    run(cora.on_text(group_msg(GRP, 555, "boshqa xabarga", reply_to=424242), ctx))
    assert len(cora.bot.sent) == n


def test_second_operator_request_on_an_existing_card_adds_one_alert_in_the_group(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid = make_lead(st)
    run(cora.do_report(cid, final=True))
    run(cora.on_callback(cb_update(f"mg:done:{cid}", chat=GRP, uid=555, msg_id=st.support_card(cid, GRP)), ctx))
    cora.bot.sent.clear()
    run(cora.do_report(cid, handoff_reason="client_requested_operator"))
    assert [t for c, t, _ in cora.bot.sent if c == GRP] and all("LID" not in t for c, t, _ in cora.bot.sent if c == GRP)
    assert any("operator so'radi" in t for c, t, _ in cora.bot.sent if c == GRP)
    assert st.conv(cid)["lead_status"] == "pending"                                                                # qayta ochildi


def test_partial_card_upgrade_replaces_the_group_card_too(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    cid = make_lead(st)
    st.update_conv(cid, tier="B", status="active")
    run(cora.do_report(cid, final=False))
    first = st.support_card(cid, GRP)
    run(cora.do_report(cid, final=True))
    assert (GRP, first) in cora.bot.deleted and st.support_card(cid, GRP) != first


# ======================================================================= mavzular (topic)
def test_topic_command_routes_kinds_to_topics_and_off_resets_to_general(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    mk = lambda args: NS(bot=ctx.bot, user_data={}, application=ctx.application, args=args)           # noqa: E731
    run(cora.cmd_topic(group_msg(GRP, 555, "/topic operator", thread=77), mk(["operator"])))               # begona: e'tiborsiz
    assert st.kv_get("support_thread:operator") in (None, "")
    run(cora.cmd_topic(group_msg(GRP, 900, "/topic operator", thread=77), mk(["operator"])))
    run(cora.cmd_topic(group_msg(GRP, 900, "/topic leads", thread=88), mk(["leads"])))
    assert st.kv_get("support_thread:operator") == "77" and st.kv_get("support_thread:leads") == "88"
    assert "mavzu #77" in cora.bot.sent[-1][1] or "mavzu #88" in cora.bot.sent[-1][1]
    assert cora.bot.sent[-1][2]["message_thread_id"] == 88                                                     # javob o'sha mavzuda
    cora.bot.sent.clear()
    cid = make_lead(st)
    run(cora.do_report(cid, final=True))                                                                       # oddiy lid → leads mavzusi
    assert cards(cora, GRP)[-1][2]["message_thread_id"] == 88
    ct = st.contact_by_conv(cid)
    run(cora.handoff_now(ct, st.conv(cid), "client_requested_operator"))                                       # operator so'rovi → operator mavzusi
    assert [x for x in cora.bot.sent if x[0] == GRP and "operator so'radi" in x[1]][-1][2]["message_thread_id"] == 77
    run(cora.cmd_topic(group_msg(GRP, 900, "/topic off", thread=5), mk(["off"])))
    assert not any(st.kv_get(f"support_thread:{k}") for k in ("leads", "operator", "ratings"))
    run(cora.cmd_topic(group_msg(GRP, 900, "/topic ratings"), mk(["ratings"])))                                # General'da yozilsa — General
    assert st.kv_get("support_thread:ratings") == ""
    run(cora.cmd_topic(group_msg(-777, 900, "/topic leads", thread=9), mk(["leads"])))                         # ulanmagan guruh
    assert not st.kv_get("support_thread:leads")


def test_group_failure_never_breaks_the_flow_and_relays_fall_back_to_the_manager(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    orig = cora.bot.send_message

    async def flaky(chat_id, text, **kw):
        if chat_id == GRP:
            raise Forbidden("bot was kicked from the supergroup chat")
        return await orig(chat_id, text, **kw)
    cora.bot.send_message = flaky
    cid = make_lead(st)
    run(cora.do_report(cid, final=True))                                                                       # guruh ishlamasa ham menejer kartasi keladi
    assert len(cards(cora, -100)) == 1 and st.support_card(cid, GRP) is None
    run(cora.relay_to_managers(st.conv(cid), st.contact_by_conv(cid), "salom"))
    assert any(c == -100 and t.startswith("💬") and "salom" in t for c, t, _ in cora.bot.sent)                  # relay menejerga ketdi


# ======================================================================= skrinshotdagi boshqa xatolar
@pytest.mark.parametrize("word", ["opertor", "aperator", "Aperatorni", "aperatorni chaqiring", "operater", "operatorni chaqiring", "оператр", "аператор",
                                  "menga operatorga ulab bering", "operatorlar bormi"])
def test_misspelled_operator_requests_are_recognised(word):
    assert wants_operator(word)


@pytest.mark.parametrize("word", ["operatsiya", "operatsiyalar", "kooperativ", "separator", "generator", "операция", "кооператив", "Rustam", "xop", "Dushanbe"])
def test_similar_looking_words_are_not_operator_requests(word):
    assert not wants_operator(word)


def test_typo_operator_message_reaches_the_group_even_after_the_audit_is_finished(tmp_path):
    """Skrinshot: audit tugagach «opertor» yozilgan — bot «Auditingiz yakunlangan» deb javob bergan, operatorga o'tkazmagan."""
    cora, st, ctx = with_group(tmp_path)
    d = st.get_or_create("telegram", "5", "Rustam", "uz")
    st.update_contact(d["contact"]["id"], phone="+992900000005")                                              # telefon MAJBURIY
    st.merge_slots(d["conv"]["id"], {"name": "Rustam", "sector": "grocery", "_tpl": {"done": True}})
    st.update_conv(d["conv"]["id"], status="reported", tier="B", score=55, card_stage="final")
    say(cora, ctx, "opertor")
    cv = st.get_or_create("telegram", "5")["conv"]
    assert cv["human_mode"] == 1 and "Darhol" in [t for c, t, _ in cora.bot.sent if c == 5][-1]
    assert any(c == GRP and "OPERATORGA" in t for c, t, _ in cora.bot.sent)


def test_finished_audits_do_not_get_the_continue_the_audit_reminder(tmp_path):
    """Skrinshot: audit tugagan mijozga «Auditni davom ettiramizmi? Bir-ikki qisqa savol qoldi» eslatmasi yuborilgan."""
    cora, st, ctx = tbot(tmp_path)
    old = time.time() - 3 * 3600
    done = st.get_or_create("telegram", "31", "Tugatgan", "uz")["conv"]["id"]
    st.merge_slots(done, {"name": "Tugatgan", "_tpl": {"done": True}})
    st.update_conv(done, status="reported", card_stage="final", last_bot_ts=old, last_user_ts=old - 60)
    mid = st.get_or_create("telegram", "32", "Yarim", "uz")["conv"]["id"]
    st.merge_slots(mid, {"name": "Yarim", "_tpl": {"step": "city"}})
    st.update_conv(mid, status="active", last_bot_ts=old, last_user_ts=old - 60)
    st.add_message(done, "assistant", "x")
    st.add_message(mid, "assistant", "savol?")
    run(cora.job_reminders(ctx))
    to = [c for c, t, _ in cora.bot.sent]
    assert 32 in to and 31 not in to                                                                           # faqat yarim qolgan mijozga
    assert st.conv(done)["reminder_stage"] == 3                                                                # qayta tekshirilmaydi


# ======================================================================= haqiqiy PTB marshrutlash
def test_real_ptb_manager_adds_the_bot_start_in_group_and_cards_arrive_in_both_chats(tmp_path):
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

    def member_update(chat_id, by):
        return upd(my_chat_member={"chat": {"id": chat_id, "type": "supergroup", "title": "Cora Support"}, "date": int(time.time()),
                                   "from": {"id": by, "is_bot": False, "first_name": "Khalix"},
                                   "old_chat_member": {"status": "left", "user": {"id": 1, "is_bot": True, "first_name": "CORA"}},
                                   "new_chat_member": {"status": "member", "user": {"id": 1, "is_bot": True, "first_name": "CORA"}}})

    def group_text(chat_id, uid, text, thread=None):
        m = {"message_id": n["i"] + 100, "date": int(time.time()), "chat": {"id": chat_id, "type": "supergroup", "title": "Cora Support"},
             "from": {"id": uid, "is_bot": False, "first_name": "Khalix"}, "text": text}
        if text.startswith("/"):
            m["entities"] = [{"type": "bot_command", "offset": 0, "length": len(text.split()[0])}]
        return upd(message=m)

    async def feed(*updates):
        for u in updates:
            await app.process_update(Update.de_json(u, app.bot))

    async def go():
        await app.initialize()
        await feed(member_update(GRP, by=900))                                                                  # menejer botni guruhga qo'shdi
        assert cora.s.support_chat_id == GRP and any(p.get("chat_id") == GRP and "Support guruhi ulandi" in p.get("text", "") for p in fr.sent())
        assert not any(name == "leaveChat" for name, _ in fr.calls)                                             # CHIQIB KETMADI
        await feed(group_text(GRP, 900, "/start"))                                                              # «start berdim»
        assert "Men olaman" in fr.sent()[-1]["text"] and fr.sent()[-1]["chat_id"] == GRP
        cid = make_lead(st)
        await cora.do_report(cid, final=True)
        to = {p["chat_id"] for p in fr.sent() if "LID" in p.get("text", "")}
        assert to == {900, GRP}                                                                                 # karta ikkala joyga ham
        gm = st.support_card(cid, GRP)
        before = len(fr.sent())
        await feed(upd(callback_query={"id": "9", "chat_instance": "c", "data": f"mg:claim:{cid}", "from": {"id": 555, "is_bot": False, "first_name": "Operator"},
                                       "message": {"message_id": gm, "date": int(time.time()), "chat": {"id": GRP, "type": "supergroup"}, "text": "x"}}))
        assert len(fr.sent()) == before and {p["chat_id"] for p in fr.sent("editMessageText")} == {900, GRP}   # ikkala karta joyida yangilandi
        assert st.conv(cid)["manager_id"] == 555
        await feed(member_update(-5555, by=555))                                                                # begona odam boshqa guruhga qo'shdi
        assert not any(name == "leaveChat" for name, _ in fr.calls) and cora.s.support_chat_id == GRP          # 15 daqiqa kutiladi (job)
        await app.shutdown()
    run(go())
