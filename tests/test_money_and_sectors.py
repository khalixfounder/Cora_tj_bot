"""Valyuta har doim summa OLDIDA ($ dollar, "Somoni" somoni) — hamma ko'rsatish joyida; BITO dorixona/aptekalar bilan ishlamaydi — hamma joydan olib tashlangan."""
import re
import time
from types import SimpleNamespace as NS

import pytest

from cora import analytics, crm, money, report
from cora.bito import BitoSink
from cora.brain import TOOLS, money_in, unbacked_amounts
from cora.knowledge import MODULES, SECTOR_EXTRA_MODULES, SECTORS
from cora.store import Store
from cora.template_brain import OPT, SECTOR_WORDS
from tests.test_integrations import R, make_lead, run, settings
from tests.test_telegram import make, tg_update
from tests.test_template_mode import mk, opt, say


# ======================================================================= money.py
def test_money_helpers_put_the_currency_in_front():
    assert money.usd(2500) == "$2 500" and money.usd(2500.0) == "$2 500" and money.usd_range(1500, 3000) == "$1 500–3 000"
    assert money.somoni(15000, "uz") == "Somoni 15 000" and money.somoni(15000, "ru") == "Сомони 15 000"
    assert money.somoni(15000, "tj") == "Сомонӣ 15 000" and money.somoni(1, "xx") == "Somoni 1" and money.somoni(1, None) == "Somoni 1"
    assert money.somoni_range(500, 2000, "en") == "Somoni 500–2 000"
    assert money.somoni_display("~45 600", "ru") == "~Сомони 45 600" and money.somoni_display("45 600", "uz") == "Somoni 45 600"
    assert [money.budget_label(k) for k in ("below_500", "500_1500", "1500_3000", "3000_7000", "7000_15000")] == \
        ["<$500", "$500–1 500", "$1 500–3 000", "$3 000–7 000", "$7 000–15 000"]
    assert money.budget_label("2000_4000") == "$2 000–4 000"
    assert money.price_text(1200, None) == "$1 200" and money.price_text(None, 12000, "tj") == "Сомонӣ 12 000" and money.price_text(None, None) is None
    assert money.group("abc") == "abc" and money.group(float("nan")) == "nan" and money.group(True) == "True"


@pytest.mark.parametrize("src,lang,want", [
    ("Budget 500–1 500$ → Start", "uz", "Budget $500–1 500 → Start"),
    ("Siz yiliga 45 600 somoni yo'qotasiz", "uz", "Siz yiliga Somoni 45 600 yo'qotasiz"),
    ("~45 600 сомони в год", "ru", "~Сомони 45 600 в год"),
    ("12 000 сомонӣ", "tj", "Сомонӣ 12 000"),
    ("BITO narxi 1 200$ turadi", "uz", "BITO narxi $1 200 turadi"),
    ("1 500–3 000 $", "uz", "$1 500–3 000"),
    ("500 usd va 700 доллар", "uz", "$500 va $700"),
    ("<b>42 000 somoni</b>", "uz", "<b>Somoni 42 000</b>"),
    ("oyiga 3 500 somoni/oy", "uz", "oyiga Somoni 3 500/oy"),
    ("tel +992 900 123 456, 2 ta filial, 21.11, 11:00", "uz", "tel +992 900 123 456, 2 ta filial, 21.11, 11:00"),       # valyutasiz raqamlarga tegilmaydi
    ("$500–1 500 allaqachon to'g'ri", "uz", "$500–1 500 allaqachon to'g'ri"),
    ("Somoni 2 000 ham to'g'ri", "uz", "Somoni 2 000 ham to'g'ri"),
    ("3 000 somoniga", "uz", "3 000 somoniga"),                                                                         # qo'shimchali so'z — valyuta emas
    ("", "uz", ""),
])
def test_normalize_moves_every_currency_in_front_and_is_idempotent(src, lang, want):
    got = money.normalize(src, lang)
    assert got == want and money.normalize(got, lang) == got


def test_money_guard_checks_prefix_amounts_and_both_range_ends():
    allowed = {45600}
    assert unbacked_amounts("Yiliga Somoni 45 600", allowed) == [] and unbacked_amounts("Yiliga 45 600 somoni", allowed) == []
    assert unbacked_amounts("BITO narxi $1 200", allowed) == [1200] and unbacked_amounts("BITO narxi 1 200$", allowed) == [1200]
    assert unbacked_amounts("$500–9 999", allowed) == [9999]                      # diapazonning IKKINCHI chegarasi ham tekshiriladi
    assert unbacked_amounts("500–9 999$", allowed) == [9999]
    assert unbacked_amounts("Somoni 500–2 000", allowed) == [2000] and unbacked_amounts("Somoni 500–2 000", allowed | {2000}) == []
    assert money_in("$500–$1 500") == {500, 1500} and money_in("Yiliga 45 600 somoni, $1 200 va 3 000$") == {45600, 1200, 3000}


def test_new_money_patterns_are_not_redos_prone():
    for evil in ("$1–" * 6000, "1 - " * 6000 + "$", "$" + "1–" * 6000, "1–1" * 6000 + "$", "$ " + "9" * 20000, "1 " * 8000 + "–$", "9 " * 9000 + "somoni"):
        t0 = time.perf_counter()
        money_in(evil)
        money.normalize(evil, "uz")
        assert time.perf_counter() - t0 < 2.0


# ======================================================================= shablon oqimi: tugmalar va xabarlar
@pytest.mark.parametrize("lang", ["uz", "ru", "tj", "en"])
def test_loss_and_budget_buttons_have_the_currency_in_front(lang):
    word = money.somoni_word(lang)
    assert [lab[lang] for k, lab in OPT["loss"] if k != "unknown"] == [f"{word} < 500", f"{word} 500–2 000", f"{word} 2 000–5 000", f"{word} 5 000+"]
    assert [lab[lang] for k, lab in OPT["budget"] if k != "exact"] == ["<$500", "$500–1 500", "$1 500–3 000", "$3 000–7 000", "$7 000–15 000"]
    assert not any(lab[lang].rstrip().endswith(("$", "somoni", "сомони")) for step in ("loss", "budget") for _, lab in OPT[step])


def test_typed_amounts_with_currency_signs_are_understood_and_insight_has_currency_in_front(tmp_path):
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", "M", "ru")
    cid = d["conv"]["id"]
    for t in ("привет", "Али", opt("sector", "grocery", "ru"), "Душанбе", opt("size", "small", "ru"), opt("system", "excel", "ru"), opt("pains", "credit", "ru")):
        say(tb, cid, t, t != "привет" and t != "Али" and t != "Душанбе")
    r = say(tb, cid, "Сомони 1500")                                                 # valyuta belgisi bilan yozilgan summa
    assert "<b>Сомони 15 000</b>" in r.text and "сомони в год" not in r.text      # 1 250 × 12; valyuta oldida
    assert (st.conv(cid)["slots"]["loss_month_low"], st.conv(cid)["slots"]["loss_month_high"]) == (500, 2000)
    for t in (opt("goal", "theft", "ru"), opt("goal_confirm", "yes", "ru"), opt("urgency", "this_month", "ru"), opt("budget", "exact", "ru")):
        r = say(tb, cid, t, True)
    assert "$500–15 000" in r.text and "$2500" in r.text                            # aniq summa so'ralganda ham belgi oldida
    say(tb, cid, "$2 500")
    sl = st.conv(cid)["slots"]
    assert sl["budget_range"] == "1500_3000" and sl["budget_exact_usd"] == 2500


# ======================================================================= menejer kartasi, PDF, KP, BITO, analitika
def test_manager_card_shows_currency_in_front_of_every_amount():
    st = Store(":memory:")
    cid = make_lead(st)
    st.merge_slots(cid, {"loss_month_low": 500, "loss_month_high": 2000, "turnover_low": 100000, "turnover_high": 500000, "budget_exact_usd": 2500,
                         "calc": {"annual_loss_display": "15 000", "base_gain_display": "8 000", "sources": {"loss": "client"}}})
    cv, ct = st.conv(cid), st.contact_by_conv(cid)
    t = report.build_report(cv, ct, "uz", None, "telegram")
    for needle in ("Somoni 500–2 000 / oy", "~Somoni 15 000", "~Somoni 8 000", "Somoni 100 000–500 000", "$3 000–7 000", "(≈$2 500)"):
        assert needle in t, needle
    assert not re.search(r"\d\s?(?:somoni|\$)", t, re.I)                            # birorta summa ORQASIDA valyuta yo'q
    ru = report.build_report(cv, ct, "ru", None, "telegram")
    assert "Сомони 500–2 000 / мес" in ru and "~Сомони 15 000" in ru and "$3 000–7 000" in ru


def _story_text(story):
    out = []
    for f in story:
        if hasattr(f, "text"):
            out.append(re.sub(r"<[^>]+>", "", f.text))
        for row in getattr(f, "_cellvalues", []) or []:
            for cell in row:
                out.append(re.sub(r"<[^>]+>", "", getattr(cell, "text", str(cell))))
    return " | ".join(out)


def test_pdf_audit_and_commercial_proposal_use_currency_in_front(tmp_path, monkeypatch):
    import reportlab.platypus as rp
    captured = {}

    class Doc:
        def __init__(self, path, **kw):
            captured["path"] = path

        def build(self, story):
            captured["story"] = story
    monkeypatch.setattr(rp, "SimpleDocTemplate", Doc)
    st = Store(":memory:")
    cid = make_lead(st)
    st.merge_slots(cid, {"calc": {"annual_loss_display": "45 600", "scenarios": {"pessimistic": {"gain": "12 000", "roi": 50, "payback": 9},
                                                                               "base": {"gain": "29 600", "roi": 120, "payback": 5}}}})
    cv, ct = st.conv(cid), st.contact_by_conv(cid)
    assert report.build_pdf(str(tmp_path / "a.pdf"), cv, ct, "uz", "", "@bito")
    audit = _story_text(captured["story"])
    assert "~Somoni 45 600 / yil" in audit and not re.search(r"\d\s?somoni", audit, re.I)
    kb = {"packages": {"pro": {"direction": "x", "budget_usd": [3000, 7000], "price_usd": 4200, "price_somoni": None}}}
    assert report.build_kp(str(tmp_path / "k.pdf"), cv, ct, "uz", kb)
    kp = _story_text(captured["story"])
    assert "Somoni 12 000" in kp and "Somoni 29 600" in kp and "$4 200" in kp and not re.search(r"\d\s?somoni", kp, re.I)
    kb["packages"]["pro"].update(price_usd=None, price_somoni=38000)
    assert report.build_kp(str(tmp_path / "k2.pdf"), cv, ct, "ru", kb)
    assert "Сомони 38 000" in _story_text(captured["story"])


def test_bito_note_and_analytics_budget_labels_have_currency_in_front(tmp_path):
    st = Store(":memory:")
    cid = make_lead(st)
    p = crm.build_payload("lead.reported", st.conv(cid), st.contact_by_conv(cid), "")
    note = BitoSink(settings(tmp_path), st).build_note(p, False)
    assert "Byudjet: $3 000–7 000 → pro" in note and "Yillik yo'qotish ~Somoni 45 600" in note and "000$" not in note
    st.update_conv(cid, reported_ts=time.time())
    text = analytics.format_text(analytics.compute(st, 0), "all", "uz")
    assert "$3 000–7 000" in text and "7000$" not in text


def test_llm_reply_and_buttons_are_normalized_even_if_the_model_breaks_the_rule(tmp_path):
    """Claude "500$ / 45 600 somoni" yozsa ham mijozga "$500 / Somoni 45 600" boradi (tugmalar ham)."""
    cora, st, ctx = make(tmp_path, [R([NS(type="text", text="💰 Yiliga ~45 600 somoni yo'qotasiz.\n🎯 Byudjet?\n[[btn: 500–1 500$ | 1 500–3 000$]]")], "end_turn")])
    run(cora.on_text(tg_update(text="Yiliga 45 600 somoni yo'qotaman"), ctx))
    chat, text, kw = cora.bot.sent[-1]
    assert "~Somoni 45 600" in text and "somoni yo'qotasiz" not in text
    assert [b.text for row in kw["reply_markup"].inline_keyboard for b in row] == ["$500–1 500", "$1 500–3 000"]
    assert ctx.user_data["opts"] == ["$500–1 500", "$1 500–3 000"]                 # bosilganda javob sifatida ham shu yoziladi


# ======================================================================= BITO dorixona/aptekalar bilan ishlamaydi — hamma joydan olib tashlangan
def test_pharmacy_is_removed_everywhere():
    assert "pharmacy" not in [k for k, _ in OPT["sector"]] and "pharmacy" not in SECTOR_WORDS
    assert "pharmacy" not in SECTORS and "pharmacy" not in SECTOR_EXTRA_MODULES and "pharmacy" not in analytics.SECTOR_LABEL
    labels = " ".join(lab[lg] for _, lab in OPT["sector"] for lg in ("uz", "ru", "tj", "en")).lower()
    assert not any(w in labels for w in ("apteka", "аптека", "дорухона", "pharmacy"))
    assert "apteka" not in MODULES["pos"]["fit"].lower()
    save = next(t for t in TOOLS if t["name"] == "save_profile")
    assert "pharmacy" not in save["input_schema"]["properties"]["sector"]["enum"]
    assert len(OPT["sector"]) == 8 and OPT["sector"][-1][0] == "other"
    from cora.bito_kb import ENTRIES
    assert "sector_pharmacy" not in {e.id for e in ENTRIES}
    for e in ENTRIES:                                                                  # faqat "BITO dorixonalar bilan ishlamaydi" javobi
        if e.id != "no_pharmacy":
            blob = " ".join(e.text.values()).lower()
            assert not any(w in blob for w in ("dorixona", "аптек", "дорухона", "pharmac")), e.id


def test_pharmacy_question_gets_an_honest_no(tmp_path):
    from cora.knowledge import AdminKB
    from cora.qa import QA
    engine = QA(AdminKB(settings(tmp_path).kb_path))
    for q, lang in (("dorixona uchun mosmi?", "uz"), ("для аптеки подходит?", "ru"), ("барои дорухона ҳаст?", "tj")):
        a = engine.ask(q, lang)
        assert a.kind == "answer" and a.entry_id == "no_pharmacy" and "BITO" in a.text, q


def test_a_client_typing_pharmacy_is_not_put_into_a_pharmacy_sector(tmp_path):
    tb, st, s = mk(tmp_path)
    d = st.get_or_create("telegram", "1", "M", "uz")
    cid = d["conv"]["id"]
    say(tb, cid, "salom")
    say(tb, cid, "Aziza")
    say(tb, cid, "dorixona")
    assert st.conv(cid)["slots"].get("sector") != "pharmacy"


def test_building_materials_and_finance_words_are_not_insults():
    """«qurilish mollari» (mol = haqorat so'zi bilan bir xil bo'lak), «молия», «mollar» — mijoz jarimaga tushmasin."""
    from cora.filters import is_abusive
    for ok in ("qurilish mollari", "Qurilish mollari do'koni", "молия", "mollar keldi", "Somoni 500"):
        assert not is_abusive(ok), ok
    for bad in ("sen mol", "ahmoqsan", "idiot", "сука"):
        assert is_abusive(bad), bad
