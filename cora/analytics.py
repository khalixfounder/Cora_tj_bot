"""Menejer akkauntidan ko'riladigan analitika: /analytics (Bugun · 7 kun · 30 kun · Hammasi) va /pending.

Hamma raqam bazadan hisoblanadi (LLM emas). Mijoz matnlari/slotlar shifrlangan ustunlardan deshifrlanib o'qiladi.
"""
from __future__ import annotations

import datetime as dt
import json
import time
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple

from . import money
from .knowledge import PAINS
from .store import Store

PERIODS = ("today", "7", "30", "all")

T: Dict[str, Dict[str, str]] = {
    "uz": {"title": "📊 CORA analitika", "today": "Bugun", "7": "7 kun", "30": "30 kun", "all": "Hammasi", "convs": "Suhbatlar", "audit_done": "Audit tugatgan",
           "leads": "Lidlar (menejerga yuborilgan)", "status": "Holat", "pending": "⏳ Kutilmoqda", "done": "✅ Bajarildi", "rejected": "❌ Rad etilgan",
           "done_pct": "bajarilgan", "speed": "⏱ O'rtacha: olish {c} · bajarish {d}", "sla": "🔔 A-lid 15 daq ichida olingan", "overdue": "🚨 15 daqiqadan beri hech kim olmagan",
           "sectors": "🏪 Sohalar", "cities": "📍 Shaharlar", "pains": "⚠️ Top muammolar", "budget": "💵 Byudjet", "urgency": "⏱ Muddat", "channels": "📡 Kanal",
           "langs": "🌐 Til", "rating": "⭐ Baho", "managers": "🧑‍💼 Menejerlar", "score": "🎯 O'rtacha ball", "operator": "🙋 Operator so'raganlar", "none": "ma'lumot yo'q",
           "svc_head": "🆘 Operator xizmati", "svc_contacted": "Bog'lanilgan", "svc_avg_contact": "o'rtacha bog'lanish", "svc_rating": "Xizmat bahosi",
           "svc_rated": "ta baho", "svc_low": "past baho (1–2)", "svc_staff": "Xodimlar",
           "min": "daq", "h": "s", "pending_btn": "⏳ Kutilayotganlar", "pending_title": "⏳ Kutilayotgan lidlar", "empty_pending": "🎉 Kutilayotgan lid yo'q — hammasi bajarilgan!",
           "ago": "oldin", "show": "Ko'rsat", "of": "dan", "systems": "💾 Hozirgi tizim", "demo": "📅 Demo"},
    "ru": {"title": "📊 Аналитика CORA", "today": "Сегодня", "7": "7 дней", "30": "30 дней", "all": "Всё время", "convs": "Диалоги", "audit_done": "Завершили аудит",
           "leads": "Лиды (отправлены менеджеру)", "status": "Статус", "pending": "⏳ Ожидает", "done": "✅ Выполнено", "rejected": "❌ Отклонён",
           "done_pct": "выполнено", "speed": "⏱ В среднем: взять {c} · выполнить {d}", "sla": "🔔 A-лиды, взятые за 15 мин", "overdue": "🚨 Никто не взял больше 15 минут",
           "sectors": "🏪 Отрасли", "cities": "📍 Города", "pains": "⚠️ Топ проблем", "budget": "💵 Бюджет", "urgency": "⏱ Срок", "channels": "📡 Канал",
           "langs": "🌐 Язык", "rating": "⭐ Оценка", "managers": "🧑‍💼 Менеджеры", "score": "🎯 Средний балл", "operator": "🙋 Просили оператора", "none": "нет данных",
           "svc_head": "🆘 Сервис оператора", "svc_contacted": "Связались", "svc_avg_contact": "среднее время контакта", "svc_rating": "Оценка сервиса",
           "svc_rated": "оценок", "svc_low": "низких оценок (1–2)", "svc_staff": "Сотрудники",
           "min": "мин", "h": "ч", "pending_btn": "⏳ Ожидающие", "pending_title": "⏳ Ожидающие лиды", "empty_pending": "🎉 Ожидающих лидов нет — всё выполнено!",
           "ago": "назад", "show": "Показать", "of": "из", "systems": "💾 Текущая система", "demo": "📅 Демо"},
    "en": {"title": "📊 CORA analytics", "today": "Today", "7": "7 days", "30": "30 days", "all": "All time", "convs": "Conversations", "audit_done": "Finished the audit",
           "leads": "Leads (sent to manager)", "status": "Status", "pending": "⏳ Pending", "done": "✅ Done", "rejected": "❌ Rejected",
           "done_pct": "done", "speed": "⏱ Average: pick up {c} · finish {d}", "sla": "🔔 A-leads picked up within 15 min", "overdue": "🚨 Nobody picked up for 15+ minutes",
           "sectors": "🏪 Industries", "cities": "📍 Cities", "pains": "⚠️ Top problems", "budget": "💵 Budget", "urgency": "⏱ Timeline", "channels": "📡 Channel",
           "langs": "🌐 Language", "rating": "⭐ Rating", "managers": "🧑‍💼 Managers", "score": "🎯 Average score", "operator": "🙋 Asked for an operator", "none": "no data",
           "svc_head": "🆘 Operator service", "svc_contacted": "Contacted", "svc_avg_contact": "avg time to contact", "svc_rating": "Service rating",
           "svc_rated": "ratings", "svc_low": "low ratings (1–2)", "svc_staff": "Staff",
           "min": "min", "h": "h", "pending_btn": "⏳ Pending", "pending_title": "⏳ Pending leads", "empty_pending": "🎉 No pending leads — everything is done!",
           "ago": "ago", "show": "Show", "of": "of", "systems": "💾 Current system", "demo": "📅 Demo"},
}
SECTOR_LABEL: Dict[str, Dict[str, str]] = {
    "grocery": {"uz": "Oziq-ovqat/market", "ru": "Продукты/магазин", "en": "Grocery/shop"}, "construction": {"uz": "Qurilish mollari", "ru": "Стройматериалы", "en": "Building materials"},
    "pharmacy": {"uz": "Apteka", "ru": "Аптека", "en": "Pharmacy"},
    "clothing": {"uz": "Kiyim-poyabzal", "ru": "Одежда/обувь", "en": "Clothing/shoes"},
    "distributor": {"uz": "Ulgurji/distribyutor", "ru": "Опт/дистрибуция", "en": "Wholesale"}, "production": {"uz": "Ishlab chiqarish", "ru": "Производство", "en": "Production"},
    "horeca": {"uz": "Kafe/restoran", "ru": "Кафе/ресторан", "en": "Cafe/restaurant"}, "service": {"uz": "Xizmat", "ru": "Услуги", "en": "Services"},
    "other": {"uz": "Boshqa", "ru": "Другое", "en": "Other"},
}
SYS_LABEL = {"notebook": {"uz": "Daftar", "ru": "Тетрадь", "en": "Notebook"}, "excel": {"uz": "Excel", "ru": "Excel", "en": "Excel"},
             "1c": {"uz": "1C", "ru": "1С", "en": "1C"}, "other_software": {"uz": "Boshqa dastur", "ru": "Другая программа", "en": "Other software"},
             "nothing": {"uz": "Hech narsa", "ru": "Ничего", "en": "Nothing"}}
URG_LABEL = {"this_month": {"uz": "Shu oy", "ru": "В этом месяце", "en": "This month"}, "1_3_months": {"uz": "1–3 oy", "ru": "1–3 мес.", "en": "1–3 mo"},
             "3_6_months": {"uz": "3–6 oy", "ru": "3–6 мес.", "en": "3–6 mo"}, "just_curious": {"uz": "Qiziqish", "ru": "Интерес", "en": "Curious"}}


def period_start(key: str, now: Optional[float] = None, tz=None) -> float:
    now = now or time.time()
    if key == "today":
        d = dt.datetime.fromtimestamp(now, tz) if tz else dt.datetime.fromtimestamp(now)
        return d.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    if key == "7":
        return now - 7 * 86400
    if key == "30":
        return now - 30 * 86400
    return 0.0


def _service_stats(store: Store, since: float) -> Dict[str, Any]:
    rows = store.services_since(since)
    rated = [int(r["rating"]) for r in rows if r.get("rating")]
    contact = [(r["contacted_ts"] - r["asked_ts"]) / 60 for r in rows if r.get("asked_ts") and r.get("contacted_ts")]
    staff = Counter(r["staff_name"] for r in rows if r.get("staff_name"))
    return {"total": len(rows), "rated": len(rated), "avg": round(sum(rated) / len(rated), 2) if rated else None,
            "low": sum(1 for x in rated if x <= 2), "avg_contact_min": _avg(contact), "staff": staff.most_common(5)}


def _avg(xs: List[float]) -> Optional[float]:
    return sum(xs) / len(xs) if xs else None


def compute(store: Store, since: float, now: Optional[float] = None) -> Dict[str, Any]:
    now = now or time.time()
    q = store._q
    convs = q("SELECT count(*) n FROM conv WHERE created >= ?", (since,))[0]["n"]
    finished = q("SELECT count(*) n FROM conv WHERE created >= ? AND tier IS NOT NULL AND route != 'other'", (since,))[0]["n"]
    rows = q("SELECT v.id, v.tier, v.score, v.lead_status, v.claimed_ts, v.done_ts, v.reported_ts, v.rating, v.manager_name, v.status, v.slots, "
             "c.channel, c.lang FROM conv v JOIN contacts c ON c.id=v.contact_id "
             "WHERE v.reported_ts IS NOT NULL AND v.reported_ts >= ? AND v.route != 'other'", (since,))
    tiers, status, ch, lg = Counter(), Counter(), Counter(), Counter()
    sectors, cities, pains, budgets, urg, systems, demos, mgrs = (Counter() for _ in range(8))
    claim_m: List[float] = []
    done_m: List[float] = []
    scores: List[float] = []
    ratings: List[float] = []
    a_total = a_ok = overdue = operator = 0
    for r in rows:
        tiers[r["tier"] or "?"] += 1
        st = r["lead_status"] or "pending"
        status[st] += 1
        ch[r["channel"]] += 1
        lg[r["lang"] or "?"] += 1
        if r["score"] is not None:
            scores.append(r["score"])
        if r["rating"]:
            ratings.append(r["rating"])
        rep, cl, dn = r["reported_ts"], r["claimed_ts"], r["done_ts"]
        if cl and rep:
            claim_m.append(max(0.0, (cl - rep) / 60))
        if dn and rep:
            done_m.append(max(0.0, (dn - rep) / 60))
        if r["tier"] == "A":
            a_total += 1
            if cl and rep and cl - rep <= 900:
                a_ok += 1
        if st == "pending" and not cl and rep and now - rep > 900:
            overdue += 1
        if r["manager_name"] and st in ("pending", "done"):
            mgrs[r["manager_name"]] += 1
        try:
            sl = json.loads(store.crypto.dec(r["slots"] or "{}") or "{}")
        except ValueError:
            sl = {}
        if sl.get("sector"):
            sectors[sl["sector"]] += 1
        if sl.get("city"):
            cities[str(sl["city"]).strip().title()] += 1
        for p in sl.get("pains") or []:
            pains[p] += 1
        if sl.get("budget_range"):
            budgets[sl["budget_range"]] += 1
        if sl.get("urgency"):
            urg[sl["urgency"]] += 1
        if sl.get("current_system"):
            systems[sl["current_system"]] += 1
        if sl.get("demo_time"):
            demos[str(sl["demo_time"])[:30]] += 1
        if sl.get("_asked_operator") or r["status"] == "handed_off":
            operator += 1
    n = len(rows)
    return {
        "since": since, "conversations": convs, "finished": finished, "finished_pct": round(finished / convs * 100) if convs else None,
        "leads": n, "tiers": dict(tiers), "status": {k: status.get(k, 0) for k in ("pending", "done", "rejected")},
        "done_pct": round(status.get("done", 0) / n * 100) if n else None,
        "avg_claim_min": _avg(claim_m), "avg_done_min": _avg(done_m), "a_total": a_total, "a_claimed_15": a_ok, "overdue": overdue,
        "sectors": sectors.most_common(5), "cities": cities.most_common(5), "pains": pains.most_common(5), "budgets": budgets.most_common(5),
        "urgency": urg.most_common(4), "systems": systems.most_common(5), "demos": demos.most_common(3), "channels": ch.most_common(4),
        "langs": lg.most_common(4), "avg_score": round(_avg(scores), 1) if scores else None,
        "avg_rating": round(_avg(ratings), 2) if ratings else None, "ratings": len(ratings), "managers": mgrs.most_common(5), "operator": operator,
        "svc": _service_stats(store, since),
    }


def bar(n: int, total: int, width: int = 10) -> str:
    if not total:
        return "░" * width
    k = max(0, min(width, round(width * n / total)))
    return "▓" * k + "░" * (width - k)


def fmt_min(m: Optional[float], lb: Dict[str, str]) -> str:
    if m is None:
        return "—"
    m = int(round(m))
    return f"{m // 60} {lb['h']} {m % 60} {lb['min']}" if m >= 60 else f"{m} {lb['min']}"


def _top(items: List[Tuple[str, int]], label=lambda k: k) -> str:
    return " · ".join(f"{label(k)} {n}" for k, n in items) or "—"


def format_text(d: Dict[str, Any], period: str, lang: str = "uz") -> str:
    lb = T.get(lang, T["uz"])
    lk = lang if lang in T else "uz"
    st = d["status"]
    n = d["leads"]
    tiers = d["tiers"]
    lines = [f"<b>{lb['title']}</b> · {lb[period]}", "━━━━━━━━━━━━━━━━━━",
             f"👥 {lb['convs']}: <b>{d['conversations']}</b> · 📝 {lb['audit_done']}: <b>{d['finished']}</b>" + (f" ({d['finished_pct']}%)" if d["finished_pct"] is not None else ""),
             f"📥 {lb['leads']}: <b>{n}</b>   🟢A {tiers.get('A', 0)} · 🟡B {tiers.get('B', 0)} · ⚪C {tiers.get('C', 0)}"]
    if n:
        lines += ["", f"<b>{lb['status']}</b>", f"{lb['pending']}: <b>{st['pending']}</b>   {lb['done']}: <b>{st['done']}</b>   {lb['rejected']}: <b>{st['rejected']}</b>",
                  f"{bar(st['done'], n)} {d['done_pct']}% {lb['done_pct']}",
                  lb["speed"].format(c=fmt_min(d["avg_claim_min"], lb), d=fmt_min(d["avg_done_min"], lb))]
        if d["a_total"]:
            lines.append(f"{lb['sla']}: {d['a_claimed_15']}/{d['a_total']} ({round(d['a_claimed_15'] / d['a_total'] * 100)}%)")
        if d["overdue"]:
            lines.append(f"{lb['overdue']}: <b>{d['overdue']}</b>")
        lines += ["",
                  f"{lb['sectors']}: {_top(d['sectors'], lambda k: SECTOR_LABEL.get(k, {}).get(lk, k))}",
                  f"{lb['cities']}: {_top(d['cities'])}",
                  f"{lb['pains']}: {_top(d['pains'], lambda k: PAINS.get(k, PAINS['other'])[lk])}",
                  f"{lb['systems']}: {_top(d['systems'], lambda k: SYS_LABEL.get(k, {}).get(lk, k))}",
                  f"{lb['budget']}: {_top(d['budgets'], money.budget_label)}",
                  f"{lb['urgency']}: {_top(d['urgency'], lambda k: URG_LABEL.get(k, {}).get(lk, k))}",
                  f"{lb['demo']}: {_top(d['demos'])}",
                  f"{lb['channels']}: {_top(d['channels'])}  ·  {lb['langs']}: {_top(d['langs'])}"]
        extra = []
        if d["avg_score"] is not None:
            extra.append(f"{lb['score']}: {d['avg_score']}")
        if d["avg_rating"] is not None:
            extra.append(f"{lb['rating']}: {d['avg_rating']} ({d['ratings']})")
        if d["operator"]:
            extra.append(f"{lb['operator']}: {d['operator']}")
        if extra:
            lines.append("  ·  ".join(extra))
        if d["managers"]:
            lines.append(f"{lb['managers']}: {_top(d['managers'])}")
    sv = d.get("svc") or {}
    if sv.get("total"):                                   # operator xizmati: bog'lanish tezligi va mijoz bahosi (davrda lid bo'lmasa ham ko'rsatiladi)
        lines += ["", f"<b>{lb['svc_head']}</b>",
                  f"📞 {lb['svc_contacted']}: <b>{sv['total']}</b> · ⏱ {lb['svc_avg_contact']}: {fmt_min(sv['avg_contact_min'], lb)}"]
        if sv["rated"]:
            lines.append(f"⭐ {lb['svc_rating']}: <b>{sv['avg']}</b> ({sv['rated']} {lb['svc_rated']})"
                         + (f" · ⚠️ {lb['svc_low']}: <b>{sv['low']}</b>" if sv["low"] else ""))
        if sv["staff"]:
            lines.append(f"🧑‍💼 {lb['svc_staff']}: {_top(sv['staff'])}")
    return "\n".join(lines)


def keyboard(active: str, lang: str = "uz") -> List[List[Dict[str, str]]]:
    lb = T.get(lang, T["uz"])
    row = [{"t": ("• " if p == active else "") + lb[p], "d": f"an:{p}"} for p in PERIODS]
    return [row, [{"t": lb["pending_btn"], "d": "an:pending"}]]


def format_pending(leads: List[Dict[str, Any]], lang: str = "uz", now: Optional[float] = None) -> Tuple[str, List[List[Dict[str, str]]]]:
    lb = T.get(lang, T["uz"])
    now = now or time.time()
    if not leads:
        return lb["empty_pending"], []
    icon = {"A": "🟢", "B": "🟡", "C": "⚪"}
    lines = [f"<b>{lb['pending_title']}</b> ({len(leads)})", ""]
    buttons: List[Dict[str, str]] = []
    for cv in leads:
        sl = cv["slots"]
        name = (sl.get("name") or "—")[:24]
        age = fmt_min((now - (cv.get("reported_ts") or now)) / 60, lb)
        who = f" · 👤 {cv['manager_name']}" if cv.get("manager_name") else ""
        lines.append(f"• #{cv['id']} {icon.get(cv.get('tier'), '⚪')}{cv.get('tier') or '?'} {name} · {sl.get('city') or '—'} · {age} {lb['ago']}{who}")
        buttons.append({"t": f"#{cv['id']}", "d": f"mg:show:{cv['id']}"})
    rows = [buttons[i:i + 4] for i in range(0, min(len(buttons), 12), 4)]
    return "\n".join(lines), rows
