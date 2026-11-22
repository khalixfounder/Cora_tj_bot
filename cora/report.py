"""Menejer hisoboti (TZ 6) — kod orqali deterministik quriladi (LLM emas), PDF-audit (TZ 5.2), kunlik dayjest."""
from __future__ import annotations

import html
import json
import os
import re
from collections import Counter
from typing import Any, Dict, List, Optional

from . import money, scoring
from .knowledge import MODULES, PAINS, SECTORS, digital_maturity, package_for_budget, recommend_modules

L: Dict[str, Dict[str, str]] = {
    "uz": {
        "lead": "LID", "lang": "Til", "business": "Biznes", "branches": "filial", "warehouses": "ombor", "staff": "xodim",
        "turnover": "aylanma", "now": "Hozir", "cash": "kassa apparati bor", "problems": "Asosiy muammolar",
        "rec": "Tavsiya", "gain": "Taxminiy foyda", "goal": "Xohlaydi", "confirmed": "tasdiqlagan", "budget": "Byudjet",
        "start": "Boshlash", "decision": "Qaror", "quote": "Iqtibos", "demo": "Demo", "booked": "band qilindi",
        "full": "To'liq suhbat", "clarify": "Demo'da aniqlang", "tags": "Belgilar", "bant": "BANT",
        "handoff": "🔴 OPERATORGA O'TISH", "reason": "Sabab", "unknown": "noma'lum", "psycho": "Mijoz turi",
        "ai_note": "AI taklifi — tekshiring", "layers": "Filtr qatlamlari", "ok": "o'tdi",
        "yes": "ha", "no": "yo'q", "loss_year": "yillik yo'qotish", "claim": "✋ Olaman", "rewrite": "✍️ Qayta yozish",
        "reject": "❌ Rad etish", "join": "💬 Suhbatga kirish",
        "st_pending": "⏳ KUTILMOQDA", "st_done": "✅ BAJARILDI", "st_rejected": "❌ RAD ETILGAN", "taken": "Olgan", "in_chat": "suhbatda",
        "btn_done": "✅ Bajarildi", "btn_pend": "↩️ Kutilmoqdaga qaytarish", "btn_kp": "📄 Tijoriy taklif (KP)", "back": "⬅️ Orqaga",
        "r_price": "💸 Narx", "r_unfit": "🚫 Mos emas", "r_spam": "🕵️ Raqobatchi/spam", "r_other": "❓ Boshqa", "call15": "15 daqiqa ichida qo'ng'iroq qiling",
        "loss": "Yo'qotish", "per_month": "/ oy", "asked_op": "operator so'ragan", "demo_pref": "Demo", "took_min": "daq",
        "alert_op": "🙋 Mijoz operator so'radi", "reply_hint": "mijozga yozish: shu xabarga reply qiling", "src_client": "mijoz aytgan raqam asosida",
        "wa": "WhatsApp'da yozish", "tg_profile": "Telegram profili", "reason_lb": "sabab",
        "btn_cont": "📞 Bog'lanildi", "st_contacted": "✅ BOG'LANILDI", "svc_title": "Mijoz bahosi", "svc_staff": "Xodim", "svc_client": "Mijoz",
        "svc_time": "So'rovdan bog'lanishgacha", "svc_low": "Past baho — mijozdan sabab so'ralmoqda", "svc_reason": "Sabab", "svc_unrated": "baholanmagan",
        "urg": {"this_month": "shu oy", "1_3_months": "1–3 oy", "3_6_months": "3–6 oy", "just_curious": "qiziqish"},
        "dm": {"self": "o'zi", "with_partner": "sherigi bilan", "management": "rahbariyat"},
        "sys": {"notebook": "daftar", "excel": "Excel", "1c": "1C", "other_software": "boshqa dastur", "nothing": "hech narsa"},
    },
    "ru": {
        "lead": "ЛИД", "lang": "Язык", "business": "Бизнес", "branches": "филиал.", "warehouses": "склад.", "staff": "сотр.",
        "turnover": "оборот", "now": "Сейчас", "cash": "есть кассовый аппарат", "problems": "Основные проблемы",
        "rec": "Рекомендация", "gain": "Ожидаемая выгода", "goal": "Хочет", "confirmed": "подтвердил", "budget": "Бюджет",
        "start": "Старт", "decision": "Решает", "quote": "Цитата", "demo": "Демо", "booked": "забронировано",
        "full": "Полный диалог", "clarify": "Уточнить на демо", "tags": "Метки", "bant": "BANT",
        "handoff": "🔴 ПЕРЕДАЧА ОПЕРАТОРУ", "reason": "Причина", "unknown": "неизвестно", "psycho": "Тип клиента",
        "ai_note": "Предложение ИИ — проверьте", "layers": "Фильтры", "ok": "пройден",
        "yes": "да", "no": "нет", "loss_year": "потери в год", "claim": "✋ Беру", "rewrite": "✍️ Дописать",
        "reject": "❌ Отклонить", "join": "💬 Войти в диалог",
        "st_pending": "⏳ ОЖИДАЕТ", "st_done": "✅ ВЫПОЛНЕНО", "st_rejected": "❌ ОТКЛОНЁН", "taken": "Взял", "in_chat": "в диалоге",
        "btn_done": "✅ Выполнено", "btn_pend": "↩️ Вернуть в ожидание", "btn_kp": "📄 Коммерческое предложение", "back": "⬅️ Назад",
        "r_price": "💸 Цена", "r_unfit": "🚫 Не подходит", "r_spam": "🕵️ Конкурент/спам", "r_other": "❓ Другое", "call15": "позвоните в течение 15 минут",
        "loss": "Потери", "per_month": "/ мес", "asked_op": "просил оператора", "demo_pref": "Демо", "took_min": "мин",
        "alert_op": "🙋 Клиент просит оператора", "reply_hint": "чтобы написать клиенту — ответьте (reply) на это сообщение", "src_client": "по данным клиента",
        "wa": "Написать в WhatsApp", "tg_profile": "Профиль Telegram", "reason_lb": "причина",
        "btn_cont": "📞 Связались", "st_contacted": "✅ СВЯЗАЛИСЬ", "svc_title": "Оценка клиента", "svc_staff": "Сотрудник", "svc_client": "Клиент",
        "svc_time": "От запроса до контакта", "svc_low": "Низкая оценка — у клиента запрошена причина", "svc_reason": "Причина", "svc_unrated": "без оценки",
        "urg": {"this_month": "в этом месяце", "1_3_months": "1–3 мес.", "3_6_months": "3–6 мес.", "just_curious": "интерес"},
        "dm": {"self": "сам", "with_partner": "с партнёром", "management": "руководство"},
        "sys": {"notebook": "тетрадь", "excel": "Excel", "1c": "1С", "other_software": "другая программа", "nothing": "ничего"},
    },
    "en": {
        "lead": "LEAD", "lang": "Language", "business": "Business", "branches": "branch(es)", "warehouses": "warehouse(s)", "staff": "staff",
        "turnover": "turnover", "now": "Currently", "cash": "has cash register", "problems": "Main problems",
        "rec": "Recommendation", "gain": "Expected gain", "goal": "Wants", "confirmed": "confirmed", "budget": "Budget",
        "start": "Start", "decision": "Decision", "quote": "Quote", "demo": "Demo", "booked": "booked",
        "full": "Full chat", "clarify": "Clarify at demo", "tags": "Tags", "bant": "BANT",
        "handoff": "🔴 HANDOFF TO HUMAN", "reason": "Reason", "unknown": "unknown", "psycho": "Client type",
        "ai_note": "AI suggestion — please verify", "layers": "Filter layers", "ok": "passed",
        "yes": "yes", "no": "no", "loss_year": "annual loss", "claim": "✋ Take it", "rewrite": "✍️ Ask more",
        "reject": "❌ Reject", "join": "💬 Join chat",
        "st_pending": "⏳ PENDING", "st_done": "✅ DONE", "st_rejected": "❌ REJECTED", "taken": "Taken by", "in_chat": "in chat",
        "btn_done": "✅ Done", "btn_pend": "↩️ Back to pending", "btn_kp": "📄 Commercial proposal", "back": "⬅️ Back",
        "r_price": "💸 Price", "r_unfit": "🚫 Not a fit", "r_spam": "🕵️ Competitor/spam", "r_other": "❓ Other", "call15": "call within 15 minutes",
        "loss": "Loss", "per_month": "/ mo", "asked_op": "asked for an operator", "demo_pref": "Demo", "took_min": "min",
        "alert_op": "🙋 The client asks for an operator", "reply_hint": "to write to the client, reply to this message", "src_client": "based on the client's figure",
        "wa": "Message on WhatsApp", "tg_profile": "Telegram profile", "reason_lb": "reason",
        "btn_cont": "📞 Contacted", "st_contacted": "✅ CONTACTED", "svc_title": "Client rating", "svc_staff": "Staff", "svc_client": "Client",
        "svc_time": "From request to contact", "svc_low": "Low rating — asking the client for a reason", "svc_reason": "Reason", "svc_unrated": "not rated",
        "urg": {"this_month": "this month", "1_3_months": "1–3 months", "3_6_months": "3–6 months", "just_curious": "just curious"},
        "dm": {"self": "self", "with_partner": "with partner", "management": "management"},
        "sys": {"notebook": "notebook", "excel": "Excel", "1c": "1C", "other_software": "other software", "nothing": "nothing"},
    },
}
CHANNEL = {"telegram": "Telegram", "instagram": "Instagram", "messenger": "Messenger", "whatsapp": "WhatsApp"}
TIER_ICON = {"A": "🟢", "B": "🟡", "C": "⚪"}


def _e(x: Any) -> str:
    return html.escape(str(x), quote=False)


def _mask_phone(p: Optional[str]) -> str:
    return p or "—"


_START_LABELS = {"🚀 boshlaymiz", "🚀 начнём", "🚀 шурӯъ", "🚀 let's start", "boshlaymiz", "начнём", "шурӯъ"}


_USERNAME = re.compile(r"[A-Za-z][A-Za-z0-9_]{3,31}")


def _reach_line(ct: Dict[str, Any], lb: Dict[str, Any], channel: str) -> str:
    """Mijoz bilan bog'lanish yo'llari: Telegram @username (t.me havolasi) va WhatsApp (wa.me — Tojikistonda eng keng tarqalgan).
    Qiymatlar qat'iy tekshiriladi (faqat harf/raqam/_ va raqamlar) — havolaga begona belgi tushmaydi."""
    parts: List[str] = []
    un = str(ct.get("username") or "")
    if channel == "telegram":
        if _USERNAME.fullmatch(un):
            parts.append(f'✈️ <a href="https://t.me/{un}">@{un}</a>')
        elif str(ct.get("ext_id") or "").isdigit():
            parts.append(f'✈️ <a href="tg://user?id={ct["ext_id"]}">{_e(lb["tg_profile"])}</a>')
    digits = re.sub(r"\D", "", str(ct.get("phone") or ""))
    if 9 <= len(digits) <= 15:
        parts.append(f'📲 <a href="https://wa.me/{digits}">{_e(lb["wa"])}</a>')
    return " · ".join(parts)


def _clean_name(n: Any) -> str:
    """Tugma matni ("🚀 Boshlaymiz") ism bo'lib qolgan eski xatoni ko'rsatmaydi."""
    n = str(n or "").strip()
    return "" if n.casefold() in _START_LABELS else n


def _status_line(cv: Dict[str, Any], lb: Dict[str, Any]) -> str:
    st = cv.get("lead_status") or "pending"
    head = {"pending": lb["st_pending"], "done": lb["st_done"], "rejected": lb["st_rejected"]}.get(st, lb["st_pending"])
    if st == "done" and cv.get("contacted_ts"):
        head = lb["st_contacted"]
    bits = [f"<b>{head}</b>"]
    who = cv.get("manager_name")
    if who:
        bits.append(f"👤 {lb['taken']}: {_e(who)}")
    if cv.get("human_mode") and st == "pending":
        bits.append(f"💬 {lb['in_chat']}")
    if st == "rejected":
        why = (cv.get("slots") or {}).get("_reject_reason")
        if why and lb.get(f"r_{why}"):
            bits.append(f"{lb['reason_lb']}: {lb[f'r_{why}']}")
    if cv.get("svc_rating"):
        bits.append(f"{'⭐' * int(cv['svc_rating'])} {int(cv['svc_rating'])}/5")
    if st == "done" and cv.get("done_ts") and (cv.get("handoff_ts") or cv.get("reported_ts")):
        mins = max(0, int((cv["done_ts"] - (cv.get("handoff_ts") or cv["reported_ts"])) / 60))
        bits.append(f"⏱ {mins // 60} s {mins % 60} {lb['took_min']}" if mins >= 60 else f"⏱ {mins} {lb['took_min']}")
    return " · ".join(bits)


PROBLEM_LBL = {"uz": "MUAMMO", "ru": "ПРОБЛЕМА", "en": "PROBLEM"}
RETURNING = {"uz": "Qaytgan mijoz (oldingi murojaat: conv#{id})", "ru": "Повторное обращение (прежнее: conv#{id})", "en": "Returning client (previous: conv#{id})"}
PROBLEM_DONE = {"uz": "✅ Tugatildi (hal qilindi)", "ru": "✅ Решено", "en": "✅ Resolved"}


def build_report(cv: Dict[str, Any], ct: Dict[str, Any], lang: str = "uz", handoff_reason: Optional[str] = None,
                 channel: str = "telegram") -> str:
    lb = L.get(lang, L["uz"])
    s = cv["slots"]
    tier, score = cv.get("tier") or "?", cv.get("score")
    lines: List[str] = []
    lines.append(_status_line(cv, lb))
    if tier == "A" and cv.get("lead_status", "pending") == "pending":
        lines.append(f"🔔 <b>{lb['call15']}</b>")
    if s.get("_prev_conv"):                                                 # qaytgan mijoz — yangi mijoz emas
        lines.append(f"🔁 <i>{RETURNING.get(lang, RETURNING['uz']).format(id=s['_prev_conv'])}</i>")
    if s.get("problem"):                                                    # «🆘 Muammo» — mijozning o'z so'zlari bilan, kartaning tepasida
        lines.append(f"🆘 <b>{PROBLEM_LBL.get(lang, PROBLEM_LBL['uz'])}:</b> {_e(str(s['problem'])[:900])}")
    elif handoff_reason:
        lines.append(f"{lb['handoff']} · {lb['reason']}: {_e(handoff_reason)}")
    lines.append(f"{TIER_ICON.get(tier, '⚪')} <b>{tier}-{lb['lead']}</b> · {score if score is not None else '—'}/100 · "
                 f"{CHANNEL.get(channel, channel)} · {lb['lang']}: {_e(ct.get('lang') or '?')}")
    name = _clean_name(s.get("name")) or _clean_name(ct.get("name")) or lb["unknown"]
    role = lb["dm"].get(s.get("decision_maker") or "", "")
    lines.append(f"👤 {_e(name)}{', ' + role if role else ''} · {_e(_mask_phone(ct.get('phone')))}")
    reach = _reach_line(ct, lb, channel)
    if reach:
        lines.append(reach)
    if cv.get("human_mode") and (cv.get("lead_status") or "pending") == "pending":
        lines.append(f"↩️ <i>{lb['reply_hint']}</i>")
    sector = SECTORS.get(s.get("sector") or "", s.get("sector") or lb["unknown"])
    size = []
    if s.get("branches") is not None:
        size.append(f"{s['branches']} {lb['branches']}")
    if s.get("warehouses") is not None:
        size.append(f"{s['warehouses']} {lb['warehouses']}")
    if s.get("employees") is not None:
        size.append(f"{s['employees']} {lb['staff']}")
    lines.append(f"🏪 {_e(sector)} · {_e(_clean_name(s.get('city')) or '—')}" + (" · " + ", ".join(size) if size else ""))
    extra = []
    if s.get("sku_count"):
        extra.append(f"SKU ~{s['sku_count']}")
    if s.get("turnover_low") or s.get("turnover_high"):
        extra.append(f"{lb['turnover']}: {money.somoni_range(int(s.get('turnover_low') or 0), int(s.get('turnover_high') or 0), lang)}")
    if extra:
        lines.append("📊 " + " · ".join(extra))
    sysname = lb["sys"].get(s.get("current_system") or "", s.get("current_system") or lb["unknown"])
    lines.append(f"💾 {lb['now']}: {_e(sysname)}" + (f", {lb['cash']}" if s.get("cash_register") else ""))

    pains = s.get("pains") or []
    if pains:
        lines.append(f"\n⚠️ <b>{lb['problems']}:</b>")
        for i, p in enumerate(pains[:3], 1):
            lines.append(f"{i}. {_e(PAINS.get(p, PAINS['other']).get(lang if lang in ('uz','ru','en') else 'uz'))}")

    mods = recommend_modules(s)
    lines.append(f"✅ {lb['rec']}: " + " + ".join(_e(MODULES[m].get(lang if lang in ('uz', 'ru', 'en') else 'uz', m)) for m in mods))
    if s.get("loss_month_low") is not None and s.get("loss_month_high"):
        lines.append(f"📉 {lb['loss']}: {money.somoni_range(int(s['loss_month_low']), int(s['loss_month_high']), lang)} {lb['per_month']}")
    calc = s.get("calc")
    if calc:
        src = lb["src_client"] if "client" in (calc.get("sources") or {}).values() else ""      # xom "loss:client" belgisi o'rniga tushunarli izoh
        lines.append(f"💰 {lb['loss_year']}: {_e(money.somoni_display('~' + str(calc['annual_loss_display']), lang))}"
                     + (f" · {lb['gain']}: {_e(money.somoni_display('~' + str(calc['base_gain_display']), lang))}" if calc.get("base_gain_display") else "")
                     + (f" · payback ~{calc['base_payback_months']} mo" if calc.get("base_payback_months") else "")
                     + (f" <i>({_e(src)})</i>" if src else ""))
    if s.get("goal_text"):
        lines.append(f"🎯 {lb['goal']}: {_e(s['goal_text'])}" + (f" ({lb['confirmed']})" if s.get("goal_confirmed") else ""))
    pk = package_for_budget(s.get("budget_range"))
    if s.get("budget_range"):
        lines.append(f"💵 {lb['budget']}: {_e(money.budget_label(s['budget_range']))}" + (f" → {pk.title()}" if pk else "")
                     + (f" (≈{_e(money.usd(s['budget_exact_usd']))})" if s.get("budget_exact_usd") else ""))
    lines.append(f"⏱ {lb['start']}: {_e(lb['urg'].get(s.get('urgency') or '', lb['unknown']))} · {lb['decision']}: {_e(role or lb['unknown'])}")
    if s.get("quotes"):
        lines.append(f"💬 {lb['quote']}: «{_e(s['quotes'][-1])}»")
    if s.get("psycho"):
        lines.append(f"🧠 {lb['psycho']}: {_e(s['psycho'])}")
    if cv.get("demo_time"):
        lines.append(f"📅 {lb['demo']}: {_e(cv['demo_time'])} ({lb['booked']})")
    if s.get("manager_notes"):
        lines.append(f"🔎 {lb['clarify']}: " + "; ".join(_e(n) for n in s["manager_notes"][:4]))
    sc = scoring.score_lead(s, bool(ct.get("phone")))
    tags = list(dict.fromkeys((cv.get("tags") or []) + sc["tags"]))
    if s.get("_asked_operator"):
        tags.append("🙋 " + lb["asked_op"])
    if tags:
        lines.append(f"🏷 {lb['tags']}: " + ", ".join(_e(t) for t in tags))
    br = sc["breakdown"]
    lines.append(f"🧮 {' · '.join(f'{k}:{v}' for k, v in br.items())} · {lb['bant']} {sc['bant_met']}/3"
                 + (f" · {', '.join(sc['penalties'])}" if sc["penalties"] else ""))
    if any(m not in [x for p in pains for x in PAINS.get(p, PAINS['other'])['modules']] for m in mods):
        lines.append(f"ℹ️ {lb['ai_note']}")
    lines.append(f"🔗 {lb['full']} · conv#{cv['id']}")
    return "\n".join(lines)


def manager_keyboard(conv_id: int, lang: str = "uz", kp: bool = False, status: str = "pending", claimed: bool = False,
                     reasons: bool = False, operator: bool = False, problem: bool = False) -> List[List[Dict[str, str]]]:
    """Karta tugmalari holatga qarab: Kutilmoqda → [Olaman][Bajarildi]…; Bajarildi/Rad → [Kutilmoqdaga qaytarish]."""
    lb = L.get(lang, L["uz"])
    if reasons:                                           # "Rad etish" bosilganda: sabab tugmalari (shu kartaning o'zida)
        return [[{"t": lb[k], "d": f"mg:rr:{conv_id}:{c}"}] for k, c in (("r_price", "price"), ("r_unfit", "unfit"), ("r_spam", "spam"), ("r_other", "other"))] \
            + [[{"t": lb["back"], "d": f"mg:back:{conv_id}"}]]
    if status in ("done", "rejected"):
        return [[{"t": lb["btn_pend"], "d": f"mg:pend:{conv_id}"}]]
    fin = {"t": PROBLEM_DONE.get(lang, PROBLEM_DONE["uz"]) if problem else lb["btn_cont"], "d": f"mg:cont:{conv_id}"} if operator else {"t": lb["btn_done"], "d": f"mg:done:{conv_id}"}   # operator so'rovi: «Bog'lanildi» (mijozdan baho so'raladi)
    first = [fin] if claimed else [{"t": lb["claim"], "d": f"mg:claim:{conv_id}"}, fin]
    rows = [first, [{"t": lb["join"], "d": f"mg:join:{conv_id}"}, {"t": lb["rewrite"], "d": f"mg:ask:{conv_id}"}]]
    last = [{"t": lb["reject"], "d": f"mg:rej:{conv_id}"}]
    if kp:
        last.insert(0, {"t": lb["btn_kp"], "d": f"mg:kp:{conv_id}"})
    rows.append(last)
    return rows


def build_digest(rows: List[Dict[str, Any]], unclaimed: List[Dict[str, Any]], lang: str = "uz") -> str:
    """Kunlik dayjest (19:00): lidlar soni kanal va toifa bo'yicha, top-5 muammo, javobsiz lidlar (TZ 6)."""
    if not rows:
        return {"uz": "📭 Bugun yangi lid yo'q.", "ru": "📭 Сегодня новых лидов нет.", "en": "📭 No new leads today."}.get(lang, "📭")
    by_tier = Counter(r.get("tier") or "?" for r in rows)
    by_ch = Counter(r.get("channel") for r in rows)
    pains = Counter(p for r in rows for p in (r["slots"].get("pains") or []))
    key = lang if lang in ("uz", "ru", "en") else "uz"
    head = {"uz": "📅 Kunlik dayjest", "ru": "📅 Дайджест за день", "en": "📅 Daily digest"}[key]
    out = [f"<b>{head}</b>", f"👥 {len(rows)} · " + " ".join(f"{TIER_ICON.get(t, '⚪')}{t}:{n}" for t, n in sorted(by_tier.items())),
           "📡 " + ", ".join(f"{CHANNEL.get(c, c)}: {n}" for c, n in by_ch.items())]
    if pains:
        out.append("🔥 Top-5: " + ", ".join(f"{PAINS.get(p, PAINS['other'])[key]} ({n})" for p, n in pains.most_common(5)))
    if unclaimed:
        out.append({"uz": "⏳ Javobsiz lidlar: ", "ru": "⏳ Без ответа: ", "en": "⏳ Unclaimed: "}[key]
                   + ", ".join(f"#{c['id']}({c.get('tier') or '?'})" for c in unclaimed[:15]))
    return "\n".join(out)


# --------------------------------------------------------------------------- #
# PDF-audit (mijoz tilida; TZ 5.2 "sovg'a natija": 3 muammo, 3 yechim, ball 0–100)
# --------------------------------------------------------------------------- #
PDF_T = {
    "uz": {"title": "Biznesingiz auditi", "by": "CORA AI · BITO rasmiy hamkori (Tojikiston)", "score": "Raqamlashtirish darajasi",
           "goal": "Maqsadingiz", "problems": "Topilgan muammolar", "solutions": "Tavsiya etilgan yechimlar",
           "loss": "Taxminiy yillik yo'qotish", "src": "Manba: mijoz aytgan raqam", "next": "Keyingi qadam",
           "cta": "Mutaxassisimiz siz bilan demo uchrashuv uchun bog'lanadi. Savollar: {tg}",
           "disc": "Hisobot suhbat javoblariga asoslangan taxminiy tahlil; aniq natija demo'da aniqlanadi."},
    "ru": {"title": "Аудит вашего бизнеса", "by": "CORA AI · Официальный партнёр BITO (Таджикистан)", "score": "Уровень цифровизации",
           "goal": "Ваша цель", "problems": "Найденные проблемы", "solutions": "Рекомендованные решения",
           "loss": "Оценка годовых потерь", "src": "Источник: цифра клиента", "next": "Следующий шаг",
           "cta": "Наш специалист свяжется с вами для демо-встречи. Вопросы: {tg}",
           "disc": "Отчёт — оценочный анализ по ответам в диалоге; точный результат уточняется на демо."},
    "tj": {"title": "Аудити тиҷорати шумо", "by": "CORA AI · Ҳамкори расмии BITO (Тоҷикистон)", "score": "Сатҳи рақамикунонӣ",
           "goal": "Ҳадафи шумо", "problems": "Мушкилоти ёфтшуда", "solutions": "Ҳалли пешниҳодшуда",
           "loss": "Зиёни тахминии солона", "src": "Манбаъ: рақами худи муштарӣ", "next": "Қадами навбатӣ",
           "cta": "Мутахассисамон барои вохӯрии намоишӣ бо шумо тамос мегирад. Саволҳо: {tg}",
           "disc": "Ҳисобот — таҳлили тахминӣ аз рӯи ҷавобҳо; натиҷаи дақиқ дар намоиш муайян мешавад."},
    "en": {"title": "Your Business Audit", "by": "CORA AI · Official BITO partner (Tajikistan)", "score": "Digitalisation level",
           "goal": "Your goal", "problems": "Problems found", "solutions": "Recommended solutions",
           "loss": "Estimated annual loss", "src": "Source: client's own figure", "next": "Next step",
           "cta": "Our specialist will contact you to schedule a demo. Questions: {tg}",
           "disc": "This report is an estimate based on your answers; exact results are confirmed at the demo."},
}


def _find_font(custom: str) -> Optional[str]:
    cands = [custom, "/System/Library/Fonts/Supplemental/Arial Unicode.ttf", "/Library/Fonts/Arial Unicode.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf",
             "C:/Windows/Fonts/arial.ttf"]
    for c in cands:
        if c and os.path.exists(c):
            return c
    return None


def build_pdf(path: str, cv: Dict[str, Any], ct: Dict[str, Any], lang: str, font_path: str = "",
              tg: str = "@bito_tajikistan") -> bool:
    """True — yaratildi. Shrift topilmasa False (PDF o'tkazib yuboriladi, suhbat to'xtamaydi)."""
    font = _find_font(font_path)
    if not font:
        return False
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    pdfmetrics.registerFont(TTFont("CoraFont", font))
    t = PDF_T.get(lang, PDF_T["uz"])
    k = lang if lang in ("uz", "ru", "tj", "en") else "uz"
    s = cv["slots"]
    base = ParagraphStyle("b", fontName="CoraFont", fontSize=10.5, leading=15)
    h1 = ParagraphStyle("h1", parent=base, fontSize=22, leading=26, textColor=colors.HexColor("#0B3D91"))
    h2 = ParagraphStyle("h2", parent=base, fontSize=13, leading=17, textColor=colors.HexColor("#0B3D91"), spaceBefore=10, spaceAfter=4)
    small = ParagraphStyle("s", parent=base, fontSize=8.5, leading=11, textColor=colors.grey)
    big = ParagraphStyle("big", parent=base, fontSize=30, leading=34, alignment=1, textColor=colors.HexColor("#0B3D91"))

    story: List[Any] = [Paragraph(_e(t["title"]), h1), Paragraph(_e(t["by"]), small), Spacer(1, 8)]
    name = s.get("name") or ct.get("name")
    if name:
        story.append(Paragraph(f"<b>{_e(name)}</b>" + (f" · {_e(s.get('city'))}" if s.get("city") else ""), base))
    score = digital_maturity(s)
    story += [Paragraph(_e(t["score"]), h2), Paragraph(f"{score} / 100", big)]
    if s.get("goal_text"):
        story += [Paragraph(_e(t["goal"]), h2), Paragraph("• " + _e(s["goal_text"]), base)]
    pains = (s.get("pains") or [])[:3]
    if pains:
        story.append(Paragraph(_e(t["problems"]), h2))
        for p in pains:
            story.append(Paragraph("• " + _e(PAINS.get(p, PAINS["other"])[k]), base))
        story.append(Paragraph(_e(t["solutions"]), h2))
        rows = [[Paragraph(_e(PAINS.get(p, PAINS["other"])[k]), base), Paragraph(_e(PAINS.get(p, PAINS["other"])["fix"][k]), base)] for p in pains]
        tbl = Table(rows, colWidths=[55 * mm, 115 * mm])
        tbl.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                 ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEF3FB"))]))
        story.append(tbl)
    calc = s.get("calc")
    if calc and calc.get("annual_loss_display"):
        story += [Paragraph(_e(t["loss"]), h2),
                  Paragraph(f"<b>{_e(money.somoni_display('~' + str(calc['annual_loss_display']), k))} / {'yil' if k=='uz' else 'год' if k in ('ru','tj') else 'year'}</b>", base),
                  Paragraph(_e(t["src"]), small)]
    story += [Paragraph(_e(t["next"]), h2), Paragraph(_e(t["cta"].format(tg=tg)), base), Spacer(1, 14), Paragraph(_e(t["disc"]), small)]
    SimpleDocTemplate(path, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
                      title=t["title"], author="CORA AI").build(story)
    return True


# --------------------------------------------------------------------------- #
# Tijoriy taklif (KP) — TZ 16. Narx/muddat/keys FAQAT admin bazasidan; yo'q bo'lsa "demo'da" deyiladi.
# Mijozga faqat menejer tasdig'idan keyin yuboriladi.
# --------------------------------------------------------------------------- #
KP_T = {
    "uz": {"title": "Tijoriy taklif", "diag": "Biznesingiz diagnozi", "problems": "Topilgan muammolar (sizning so'zlaringiz bilan)",
           "pkg": "Tavsiya etilgan paket va modullar", "why": "Nima uchun aynan shular", "roi": "Samara (3 ssenariy)",
           "plan": "Joriy etish rejasi", "case": "Shu sohadagi keys", "price": "Narx", "valid": "Amal qilish muddati",
           "ask_demo": "Demo'da aniqlanadi", "pess": "Pessimistik", "base": "Bazaviy (asosiy)", "opt": "Optimistik",
           "gain": "Yillik foyda", "roi_l": "ROI", "pay": "Qoplanish (oy)", "no_roi": "Aniq hisob-kitob demo uchrashuvda taqdim etiladi.",
           "goal": "Maqsadingiz"},
    "ru": {"title": "Коммерческое предложение", "diag": "Диагностика бизнеса", "problems": "Найденные проблемы (вашими словами)",
           "pkg": "Рекомендованный пакет и модули", "why": "Почему именно они", "roi": "Эффект (3 сценария)",
           "plan": "План внедрения", "case": "Кейс в вашей отрасли", "price": "Цена", "valid": "Срок действия",
           "ask_demo": "Уточняется на демо", "pess": "Пессимистичный", "base": "Базовый (основной)", "opt": "Оптимистичный",
           "gain": "Годовая выгода", "roi_l": "ROI", "pay": "Окупаемость (мес.)", "no_roi": "Точный расчёт предоставим на демо-встрече.",
           "goal": "Ваша цель"},
    "tj": {"title": "Пешниҳоди тиҷоратӣ", "diag": "Ташхиси тиҷорат", "problems": "Мушкилоти ёфтшуда (бо суханони шумо)",
           "pkg": "Бастаи тавсияшуда ва модулҳо", "why": "Чаро маҳз ин", "roi": "Самара (3 сенарий)",
           "plan": "Нақшаи ҷорӣкунӣ", "case": "Кейс дар соҳаи шумо", "price": "Нарх", "valid": "Мӯҳлати амал",
           "ask_demo": "Дар намоиш муайян мешавад", "pess": "Бадбинона", "base": "Асосӣ", "opt": "Хушбинона",
           "gain": "Фоидаи солона", "roi_l": "ROI", "pay": "Баргардонӣ (моҳ)", "no_roi": "Ҳисоби дақиқ дар вохӯрии намоишӣ пешкаш мешавад.",
           "goal": "Ҳадафи шумо"},
    "en": {"title": "Commercial Proposal", "diag": "Business diagnosis", "problems": "Problems found (in your own words)",
           "pkg": "Recommended package and modules", "why": "Why these", "roi": "Impact (3 scenarios)",
           "plan": "Implementation plan", "case": "Case in your industry", "price": "Price", "valid": "Valid until",
           "ask_demo": "Confirmed at the demo", "pess": "Pessimistic", "base": "Base (main)", "opt": "Optimistic",
           "gain": "Annual gain", "roi_l": "ROI", "pay": "Payback (months)", "no_roi": "An exact calculation is presented at the demo meeting.",
           "goal": "Your goal"},
}


def build_kp(path: str, cv: Dict[str, Any], ct: Dict[str, Any], lang: str, kb: Dict[str, Any], font_path: str = "") -> bool:
    font = _find_font(font_path)
    if not font:
        return False
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    pdfmetrics.registerFont(TTFont("CoraFont", font))
    k = lang if lang in KP_T else "uz"
    t = KP_T[k]
    s = cv["slots"]
    base = ParagraphStyle("b", fontName="CoraFont", fontSize=10.5, leading=15)
    h1 = ParagraphStyle("h1", parent=base, fontSize=22, leading=26, textColor=colors.HexColor("#0B3D91"))
    h2 = ParagraphStyle("h2", parent=base, fontSize=13, leading=17, textColor=colors.HexColor("#0B3D91"), spaceBefore=10, spaceAfter=4)
    small = ParagraphStyle("s", parent=base, fontSize=8.5, leading=11, textColor=colors.grey)
    name = s.get("name") or ct.get("name") or ""
    story: List[Any] = [Paragraph(_e(t["title"]) + (f" — {_e(name)}" if name else ""), h1),
                        Paragraph("CORA AI · BITO (Tajikistan)", small), Spacer(1, 6)]
    if s.get("goal_text"):          # tasdiqlangan maqsad — taklif sarlavhasida (TZ 4.2)
        story += [Paragraph(_e(t["goal"]), h2), Paragraph("• " + _e(s["goal_text"]), base)]
    story += [Paragraph(_e(t["diag"]), h2), Paragraph(f"{digital_maturity(s)} / 100", base)]
    pains = (s.get("pains") or [])[:5]
    if pains:
        story.append(Paragraph(_e(t["problems"]), h2))
        for p in pains:
            story.append(Paragraph("• " + _e(PAINS.get(p, PAINS["other"])[k]), base))
        for q in (s.get("quotes") or [])[-3:]:
            story.append(Paragraph("«" + _e(q) + "»", small))
    mods = recommend_modules(s)
    pk = package_for_budget(s.get("budget_range"))
    pkg = (kb.get("packages") or {}).get(pk or "", {})
    story.append(Paragraph(_e(t["pkg"]), h2))
    story.append(Paragraph(f"<b>{_e((pk or '').title() or '—')}</b>: " + ", ".join(_e(MODULES[m][k]) for m in mods), base))
    story.append(Paragraph(_e(t["why"]), h2))
    for p in pains:
        info = PAINS.get(p, PAINS["other"])
        story.append(Paragraph("• " + _e(info[k]) + " → " + _e(info["fix"][k]), base))
    calc = s.get("calc") or {}
    story.append(Paragraph(_e(t["roi"]), h2))
    scen = calc.get("scenarios") or {}
    if scen and any(v.get("gain") for v in scen.values()):
        rows = [[t["gain"], t["roi_l"], t["pay"]]]
        label = {"pessimistic": t["pess"], "base": t["base"], "optimistic": t["opt"]}
        for n in ("pessimistic", "base", "optimistic"):
            if n in scen:
                v = scen[n]
                rows.append([f"{label[n]}: {money.somoni_display(v['gain'], k) if v.get('gain') else '—'}", f"{v['roi']:.0f}%" if v.get("roi") is not None else "—",
                             f"{v['payback']}" if v.get("payback") is not None else "—"])
        tbl = Table(rows)
        tbl.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "CoraFont"), ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                                 ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EEF3FB"))]))
        story.append(tbl)
    elif calc.get("annual_loss_display"):
        story.append(Paragraph(f"{_e(t['gain'])}: {_e(money.somoni_display('~' + str(calc['annual_loss_display']), k))} ({_e(t.get('no_roi',''))})", base))
    else:
        story.append(Paragraph(_e(t["no_roi"]), base))
    story.append(Paragraph(_e(t["plan"]), h2))
    story.append(Paragraph(_e(str(kb.get("implementation_time") or t["ask_demo"])), base))
    cases = kb.get("cases") or []
    if cases:
        story.append(Paragraph(_e(t["case"]), h2))
        story.append(Paragraph(_e(json.dumps(cases[0], ensure_ascii=False)) if not isinstance(cases[0], str) else _e(cases[0]), base))
    story.append(Paragraph(_e(t["price"]), h2))
    price = money.price_text(pkg.get("price_usd"), pkg.get("price_somoni"), k)
    story.append(Paragraph(_e(price) if price else _e(t["ask_demo"]), base))
    valid = kb.get("kp_valid_until")
    if valid:
        story += [Paragraph(_e(t["valid"]), h2), Paragraph(_e(str(valid)), base)]
    SimpleDocTemplate(path, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
                      title=t["title"], author="CORA AI").build(story)
    return True


def build_service_report(cv: Dict[str, Any], ct: Dict[str, Any], svc: Dict[str, Any], lang: str = "uz") -> str:
    """Mijoz operator xizmatini baholagach — guruhga/menejerga: kim kim bilan bog'landi va qanday baholandi."""
    lb = L.get(lang, L["uz"])
    n = int(svc.get("rating") or 0)
    name = _clean_name((cv.get("slots") or {}).get("name")) or _clean_name(ct.get("name")) or lb["unknown"]
    un = str(ct.get("username") or "")
    who = f"<b>{_e(name)}</b>" + (f" (@{un})" if _USERNAME.fullmatch(un) else "")
    lines = [f"{'⭐' * n}{'☆' * (5 - n)} <b>{lb['svc_title']}: {n}/5</b>",
             f"👤 {lb['svc_staff']}: <b>{_e(svc.get('staff_name') or '—')}</b>",
             f"🧑 {lb['svc_client']}: {who} · conv#{cv['id']}"]
    if svc.get("asked_ts") and svc.get("contacted_ts"):
        mins = max(0, int((svc["contacted_ts"] - svc["asked_ts"]) / 60))
        lines.append(f"⏱ {lb['svc_time']}: {mins // 60} {'s' if lang == 'uz' else 'ч' if lang == 'ru' else 'h'} {mins % 60} {lb['took_min']}" if mins >= 60
                     else f"⏱ {lb['svc_time']}: {mins} {lb['took_min']}")
    if n <= 2:
        lines.append(f"⚠️ {lb['svc_low']}")
    return "\n".join(lines)


def build_service_reason(cv: Dict[str, Any], reason: str, lang: str = "uz") -> str:
    lb = L.get(lang, L["uz"])
    return f"📝 <b>{lb['svc_reason']}</b> · conv#{cv['id']}:\n«{_e(reason)}»"
