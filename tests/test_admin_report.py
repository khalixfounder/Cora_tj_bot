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
