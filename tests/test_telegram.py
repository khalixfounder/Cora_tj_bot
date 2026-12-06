import asyncio
import json
from collections import defaultdict
from types import SimpleNamespace as NS

import httpx

from cora import crm
from cora.bot import CoraBot
from cora.brain import Brain
from cora.config import Settings
from cora.knowledge import AdminKB
from cora.store import Store
from cora.stt import Stt

from tests.test_integrations import KB, R, make_lead, run, settings


class FakeBot:
    def __init__(self):
        self.sent, self.docs, self.edits, self.deleted, self.cmds, self.left = [], [], [], [], [], []

    async def send_message(self, chat_id, text, **kw):
        self.sent.append((chat_id, text, kw))
        return NS(message_id=900 + len(self.sent))

    async def send_chat_action(self, *a, **k):
        pass

    async def send_document(self, chat_id, doc, **kw):
        self.docs.append((chat_id, doc, kw))

    async def edit_message_text(self, text, chat_id=None, message_id=None, **kw):       # karta joyida yangilanadi
        self.edits.append((chat_id, message_id, text, kw))
        return NS(message_id=message_id)

    async def edit_message_reply_markup(self, chat_id=None, message_id=None, reply_markup=None, **kw):
        self.edits.append((chat_id, message_id, None, dict(kw, reply_markup=reply_markup)))

    async def delete_message(self, chat_id, message_id, **kw):
        self.deleted.append((chat_id, message_id))
        return True

    async def set_my_commands(self, commands, **kw):
        self.cmds.append((commands, kw))

    async def leave_chat(self, chat_id):
        self.left.append(chat_id)

    # --- guruh yordamchisi uchun: bot shaxsi, guruhdagi maqomi, xabarni nusxalash
    username, id, privacy_off, admin_in = "cora_tj_bot", 1, False, ()

    async def get_me(self):
        return NS(id=self.id, username=self.username, can_read_all_group_messages=self.privacy_off)

    async def get_chat_member(self, chat_id, user_id):
        return NS(status="administrator" if chat_id in self.admin_in else "member")

    async def copy_message(self, chat_id, from_chat_id, message_id, **kw):
        self.__dict__.setdefault("copied", []).append((chat_id, from_chat_id, message_id, kw))
        return NS(message_id=7000 + len(self.copied))


def make(tmp_path, script, stt=None, crm_url=""):
    s = settings(tmp_path, crm_webhook_url=crm_url)
    st, kb = Store(":memory:"), AdminKB(s.kb_path)

    class FM:
        async def create(self, **kw):
            return script.pop(0)
    brain = Brain(s, st, kb, client=NS(messages=FM(), beta=NS(messages=FM())))
    cora = CoraBot(s, st, kb, brain, crm=crm.Crm(st, crm_url, "", httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200)))),
                   stt=stt)
    cora.bot = FakeBot()
    ctx = NS(bot=cora.bot, user_data={}, application=NS(user_data=defaultdict(dict)))
    return cora, st, ctx


def tg_update(uid=5, text=None, voice=None, ctype="private", chat=None):
    msg = NS(text=text, chat_id=chat or uid, voice=voice, audio=None, video_note=None, caption=None, reply_to_message=None,
             from_user=NS(id=uid))
    return NS(message=msg, effective_user=NS(id=uid, full_name="Rustam", language_code="uz"),
              effective_chat=NS(id=chat or uid, type=ctype), callback_query=None)


def cb_update(data, chat=-100, uid=900, msg_id=42):
    async def answer(*a, **k):
        cb_update.answers.append((a, k))
    async def edit(*a, **k):
        cb_update.edits.append((a, k))
    q = NS(data=data, from_user=NS(id=uid, full_name="Manager Ali"), message=NS(chat_id=chat, message_id=msg_id),
           answer=answer, edit_message_text=edit, edit_message_reply_markup=edit)
    return NS(callback_query=q, effective_chat=NS(id=chat, type="supergroup"), effective_user=NS(id=uid, full_name="Manager Ali"))


cb_update.answers, cb_update.edits = [], []


def test_voice_is_transcribed_and_answered(tmp_path):
    stt = Stt("k", httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200, json={"text": "Мол гум мешавад"}))))
    cora, st, ctx = make(tmp_path, [R([NS(type="text", text="🏪 Фаҳмидам.\n❓ Чанд филиал доред?")], "end_turn")], stt=stt)

    async def get_file():
        return NS(download_as_bytearray=lambda: asyncio.sleep(0, result=bytearray(b"ogg")))
    voice = NS(get_file=get_file)
    run(cora.on_voice(tg_update(text=None, voice=voice), ctx))
    hist = st.history(st.get_or_create("telegram", "5")["conv"]["id"])
    assert hist[0]["text"] == "[voice] Мол гум мешавад" and "филиал" in hist[1]["text"]
    assert any("филиал" in t for _, t, _ in cora.bot.sent)


def test_voice_without_stt_is_honest(tmp_path):
    cora, st, ctx = make(tmp_path, [])
    run(cora.on_voice(tg_update(voice=NS()), ctx))
    assert "🎙" in cora.bot.sent[0][1]


def test_operator_word_hands_off_and_reports(tmp_path):
    cora, st, ctx = make(tmp_path, [], crm_url="https://crm.example/h")
    st.update_contact(st.get_or_create("telegram", "5", "Rustam", "uz")["contact"]["id"], phone="+992900000000")     # telefon MAJBURIY
    run(cora.on_text(tg_update(text="Оператор"), ctx))
    texts = [t for _, t, _ in cora.bot.sent]
    assert any("специалист" in t.lower() for t in texts) or any("mutaxassis" in t.lower() for t in texts)
    assert any(chat == -100 for chat, _, _ in cora.bot.sent)                 # menejer guruhiga hisobot
    assert st.db.execute("SELECT event FROM outbox WHERE event NOT IN ('bot.notice','lead.message')").fetchone()["event"] == "lead.handoff"   # boshqa dasturga ham


def test_flood_limit_and_spam_silence(tmp_path):
    cora, st, ctx = make(tmp_path, [])
    run(cora.on_text(tg_update(text="http://spam.xyz"), ctx))          # havola bilan birinchi xabar: jim, Claude chaqirilmaydi
    assert cora.bot.sent == []
    conv = st.get_or_create("telegram", "5")["conv"]
    assert conv["status"] == "other" and conv["route"] == "other"


def test_manager_claim_reject_kp_and_relay(tmp_path):
    cora, st, ctx = make(tmp_path, [], crm_url="https://crm.example/h")
    cid = make_lead(st)
    st.update_conv(cid, report_msg_id=42)
    cora.fwd_map[42] = cid

    run(cora.on_callback(cb_update(f"mg:claim:{cid}"), ctx))
    assert st.conv(cid)["manager_name"] == "Manager Ali"
    assert st.db.execute("SELECT count(*) c FROM outbox WHERE event='lead.claimed'").fetchone()["c"] == 1

    # KP: avval menejerga ko'rik uchun, tasdiqdan keyin mijozga
    run(cora.on_callback(cb_update(f"mg:kp:{cid}"), ctx))
    chat, doc, kw = cora.bot.docs[-1]
    assert chat == -100 and doc[:4] == b"%PDF" and kw["reply_markup"] is not None
    run(cora.on_callback(cb_update(f"mg:kps:{cid}"), ctx))
    chat, doc, kw = cora.bot.docs[-1]
    assert chat == 77 and doc[:4] == b"%PDF"                                  # mijoz telegram id=77

    # rad etish: sabab → outcomes + lead.rejected
    run(cora.on_callback(cb_update(f"mg:rr:{cid}:price"), ctx))
    assert st.conv(cid)["status"] == "rejected"
    assert st.db.execute("SELECT result, reason FROM outcomes").fetchone()["reason"] == "price"

    # join → bot to'xtaydi, menejer reply qilsa mijozga boradi
    run(cora.on_callback(cb_update(f"mg:join:{cid}"), ctx))
    assert st.conv(cid)["human_mode"] == 1
    reply_msg = NS(text="Salom, men Ali", reply_to_message=NS(message_id=42), from_user=NS(id=900),
                   reply_text=lambda *a, **k: asyncio.sleep(0))
    upd = NS(message=reply_msg, effective_chat=NS(id=-100, type="supergroup"))
    run(cora._manager_message(upd, ctx))
    assert (77, "Salom, men Ali") == cora.bot.sent[-1][:2]


def test_non_manager_cannot_use_manager_buttons(tmp_path):
    cora, st, ctx = make(tmp_path, [])
    cid = make_lead(st)
    run(cora.on_callback(cb_update(f"mg:claim:{cid}", chat=12345), ctx))
    assert st.conv(cid)["manager_id"] is None


def test_manager_ask_sends_clarifying_question_to_client(tmp_path):
    cora, st, ctx = make(tmp_path, [R([NS(type="text", text="❓ Qancha xodim ishlaydi?\n[[btn: 1-3 | 4-10 | 10+]]")], "end_turn")])
    cid = make_lead(st)
    run(cora.on_callback(cb_update(f"mg:ask:{cid}"), ctx))
    chat, text, kw = cora.bot.sent[-1]
    assert chat == 77 and "xodim" in text and kw["reply_markup"] is not None
    assert ctx.application.user_data[77]["opts"] == ["1-3", "4-10", "10+"]       # tugma bosilganda ishlashi uchun


def test_ab_greeting_variant_assigned(tmp_path):
    cora, st, ctx = make(tmp_path, [])
    run(cora.cmd_start(tg_update(), ctx))
    conv = st.get_or_create("telegram", "5")["conv"]
    assert conv["ab_variant"] in ("A", "B")
    assert any(t in ("Салом A\n\nПривет A", "Салом B\n\nПривет B") for _, t, _ in cora.bot.sent)       # A/B ham tojik+rus boshlanishda


def test_reminders_stop_after_two(tmp_path):
    import time
    cora, st, ctx = make(tmp_path, [])
    d = st.get_or_create("telegram", "5", "R", "uz")
    cid = d["conv"]["id"]
    st.add_message(cid, "assistant", "savol?")
    st.update_conv(cid, last_user_ts=time.time() - 3 * 3600 - 10, last_bot_ts=time.time() - 3 * 3600)
    run(cora.job_reminders(ctx))
    assert st.conv(cid)["reminder_stage"] == 1 and len(cora.bot.sent) == 1
    run(cora.job_reminders(ctx))                       # 24 soat o'tmagan — qayta yubormaydi
    assert len(cora.bot.sent) == 1


def test_silence_job_reports_after_30_min(tmp_path):
    import time
    cora, st, ctx = make(tmp_path, [])
    cid = make_lead(st)
    st.update_conv(cid, tier=None, last_user_ts=time.time() - 31 * 60)
    run(cora.job_silence(ctx))
    assert st.conv(cid)["status"] == "reported" and any(chat == -100 for chat, _, _ in cora.bot.sent)
