"""«🆘 Muammo»: mijoz muammo yozadi → guruh + menejerga karta → xodim olsa mijozga «siz bilan X bog'lanmoqda» →
30 daqiqada guruhdan «hal bo'ldimi?» → «Tugatildi» → mijozdan xodim ismi bilan baho va izoh → izoh guruhga."""
import time
from types import SimpleNamespace as NS

from tests.test_cards_and_flow import give_phone
from tests.test_integrations import run
from tests.test_support_group import GRP, with_group
from tests.test_telegram import cb_update, tg_update


def pcb(data, uid=5):
    async def noop(*a, **k):
        return None
    q = NS(data=data, from_user=NS(id=uid, full_name="Rustam"), message=NS(chat_id=uid, message_id=11),
           answer=noop, edit_message_reply_markup=noop, edit_message_text=noop)
    return NS(callback_query=q, effective_chat=NS(id=uid, type="private"), effective_user=NS(id=uid, full_name="Rustam", language_code="uz"))


def to_client(cora):
    return [t for c, t, _ in cora.bot.sent if c == 5]


def test_problem_ticket_full_cycle(tmp_path):
    cora, st, ctx = with_group(tmp_path)
    give_phone(st)
    run(cora.on_callback(pcb("pr"), ctx))
    assert "Muammoingizni batafsil yozing" in to_client(cora)[-1]
    run(cora.on_text(tg_update(text="Kassada chek chiqmayapti, printer ulangan"), ctx))
    cid = st.get_or_create("telegram", "5")["conv"]["id"]
    assert st.conv(cid)["slots"]["problem"].startswith("Kassada chek")
    for chat in (GRP, -100):                                                         # Support guruhi ham, menejer ham
        assert any(c == chat and "MUAMMO" in t and "printer" in t for c, t, _ in cora.bot.sent), chat
    run(cora.on_callback(cb_update(f"mg:claim:{cid}", chat=GRP, uid=555), ctx))     # xodim oldi → mijozga ismi bilan
    assert "bog'lanmoqda" in to_client(cora)[-1] and "Manager" in to_client(cora)[-1]
    st.update_conv(cid, claimed_ts=time.time() - 31 * 60)
    run(cora.job_ticket_followup(ctx))                                               # 30 daqiqa o'tdi → guruhdan so'raladi
    c, t, kw = cora.bot.sent[-1]
    assert c == GRP and "hal bo'ldimi" in t and f"mg:later:{cid}" in str(kw["reply_markup"]) and f"mg:cont:{cid}" in str(kw["reply_markup"])
    n = len(cora.bot.sent)
    run(cora.on_callback(cb_update(f"mg:later:{cid}", chat=GRP, uid=555), ctx))     # «Hali yo'q» — 30 daqiqaga qoldiriladi
    run(cora.job_ticket_followup(ctx))
    assert len(cora.bot.sent) == n
    run(cora.on_callback(cb_update(f"mg:cont:{cid}", chat=GRP, uid=555), ctx))      # «Tugatildi» → mijozdan baho
    assert "Manager" in to_client(cora)[-1] and "Baholang" in to_client(cora)[-1]
    sid = st.last_service(cid)["id"]
    run(cora.on_callback(pcb(f"sr:{sid}:5"), ctx))                                   # yuqori baho ham — izoh so'raladi
    run(cora.on_text(tg_update(text="Juda tez hal qilib berdi, rahmat"), ctx))
    assert st.service(sid)["rating"] == 5 and st.service(sid)["reason"] == "Juda tez hal qilib berdi, rahmat"
    assert any(c == GRP and "Juda tez" in t for c, t, _ in cora.bot.sent)            # izoh guruhga ham boradi
    assert st.conv(cid)["lead_status"] == "done"
    run(cora.job_ticket_followup(ctx))                                               # hal qilingan — boshqa so'ralmaydi
    assert not any("hal bo'ldimi" in t for _, t, _ in cora.bot.sent[-2:])


def test_problem_button_opens_a_new_ticket_even_during_an_operator_chat(tmp_path):
    """Skrinshot: «muammoni bosganda hech qayerga kelmayapti» — mijoz (yoki sinayotgan menejer) operator bilan suhbatda edi."""
    cora, st, ctx = with_group(tmp_path)
    give_phone(st)
    old = st.get_or_create("telegram", "5")["conv"]["id"]
    st.update_conv(old, human_mode=1, status="handed_off", manager_id=555, reported_ts=time.time())
    cora._touch_staff(old)                                                            # xodim hozir faol
    run(cora.on_callback(pcb("pr"), ctx))
    assert "Muammoingizni batafsil yozing" in to_client(cora)[-1]
    run(cora.on_text(tg_update(text="Ombor qoldig'i noto'g'ri ko'rsatyapti"), ctx))
    new = st.get_or_create("telegram", "5")["conv"]["id"]
    assert new != old and st.conv(new)["slots"]["problem"].startswith("Ombor")
    assert any(c == GRP and "MUAMMO" in t and "Ombor" in t for c, t, _ in cora.bot.sent)
