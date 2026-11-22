"""Admin (menejer) uchun TO'LIQ holat — /status va kunlik xulosa: bot, mijozlar va muammolar, xodimlar reytingi
(kim olgan, hal qilgan, qancha tez, mijoz bahosi), bilim bazasi (qaysi savolga javob topilmadi), mijozlar izohlari.
Hamma raqam bazadan (LLM yo'q); matn HTML-xavfsiz.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import time
from collections import Counter
from typing import Any, Dict, List, Optional, Sequence

L: Dict[str, Dict[str, str]] = {
    "uz": {"title": "🤖 <b>CORA — to'liq holat</b>", "bot": "⚙️ <b>Bot</b>", "llm": "🧠 Jarvis (Claude AI) + bilim bazasi",
           "tpl": "🧩 Shablon rejimi + BITO bilim bazasi (AI kaliti yo'q)", "support": "Support guruhi", "on": "ulangan", "off": "ulanmagan",
           "groups": "savol-javob guruhlari", "crm": "CRM navbati", "bito": "BITO", "bito_on": "ulangan", "bito_off": "ulanmagan",
           "leads": "📥 <b>Mijozlar</b>", "today": "Bugungi hisobotlar", "week": "7 kun", "new": "yangi suhbat", "lead": "lid",
           "pending": "⏳ kutilmoqda", "done": "✅ bajarildi", "rej": "❌ rad", "tickets": "🆘 <b>Muammolar</b>", "t_new": "yangi (7 kun)",
           "t_open": "ochiq", "t_closed": "hal qilingan (7 kun)", "staff": "👥 <b>Xodimlar reytingi</b> (30 kun)", "taken": "oldi",
           "solved": "hal qildi", "speed": "o'rtacha olish", "min": "daq", "low": "past baho", "nostaff": "hali ma'lumot yo'q",
           "kb": "📚 <b>Bilim bazasi</b> (7 kun)", "answered": "javob berildi", "clarify": "aniqlashtirildi", "unans": "javobsiz",
           "top": "Ko'p so'ralgan", "gaps": "❓ <b>Javob topilmagan savollar</b> — ro'yxat: /gaps · o'rgatish: /teach", "nogaps": "✅ hammasiga javob topildi",
           "rating": "⭐ <b>Mijozlar bahosi</b> (30 kun)", "norating": "hali baho yo'q", "avg": "o'rtacha", "comments": "So'nggi izohlar"},
    "ru": {"title": "🤖 <b>CORA — полное состояние</b>", "bot": "⚙️ <b>Бот</b>", "llm": "🧠 Jarvis (Claude AI) + база знаний",
           "tpl": "🧩 Шаблонный режим + база знаний BITO (нет ключа AI)", "support": "Support-группа", "on": "подключена", "off": "не подключена",
           "groups": "групп вопросов-ответов", "crm": "очередь CRM", "bito": "BITO", "bito_on": "подключён", "bito_off": "не подключён",
           "leads": "📥 <b>Клиенты</b>", "today": "Отчётов сегодня", "week": "7 дней", "new": "новых диалогов", "lead": "лидов",
           "pending": "⏳ ожидают", "done": "✅ выполнено", "rej": "❌ отказ", "tickets": "🆘 <b>Проблемы</b>", "t_new": "новых (7 дней)",
           "t_open": "открыто", "t_closed": "решено (7 дней)", "staff": "👥 <b>Рейтинг сотрудников</b> (30 дней)", "taken": "взял",
           "solved": "решил", "speed": "в среднем взял за", "min": "мин", "low": "низких оценок", "nostaff": "данных пока нет",
           "kb": "📚 <b>База знаний</b> (7 дней)", "answered": "отвечено", "clarify": "уточнено", "unans": "без ответа",
           "top": "Чаще всего спрашивают", "gaps": "❓ <b>Вопросы без ответа</b> — список: /gaps · обучить: /teach", "nogaps": "✅ на всё найден ответ",
           "rating": "⭐ <b>Оценки клиентов</b> (30 дней)", "norating": "оценок пока нет", "avg": "средняя", "comments": "Последние комментарии"},
}
MEDALS = ("🥇", "🥈", "🥉")


def _e(v: Any) -> str:
    return html.escape(str(v if v is not None else ""), quote=False)


def _n(store, sql: str, args: Sequence[Any] = ()) -> int:
    r = store._q(sql, tuple(args))
    return int((r[0][0] if r else 0) or 0)


def _day_start() -> float:
    return dt.datetime.combine(dt.date.today(), dt.time.min).timestamp()


def _bot(store, s, lb, llm: bool, bito: bool) -> List[str]:
    groups = _n(store, "SELECT count(DISTINCT obj) FROM audit_log WHERE action='qa_group_joined'")
    queue = _n(store, "SELECT count(*) FROM outbox WHERE done=0")
    return [lb["bot"], f"• {lb['llm'] if llm else lb['tpl']}",
            f"• {lb['support']}: {lb['on'] if s.support_chat_id else lb['off']} · {lb['groups']}: {groups}",
            f"• {lb['crm']}: {queue} · {lb['bito']}: {lb['bito_on'] if bito else lb['bito_off']}"]


def _leads(store, lb, now: float) -> List[str]:
    d1, d7 = _day_start(), now - 7 * 86400
    rep1 = _n(store, "SELECT count(*) FROM conv WHERE reported_ts>=?", (d1,))
    tiers = {r[0]: r[1] for r in store._q("SELECT tier, count(*) FROM conv WHERE reported_ts>=? GROUP BY tier", (d1,))}
    out = [lb["leads"],
           f"• {lb['today']}: {rep1} (A:{tiers.get('A', 0)} B:{tiers.get('B', 0)} C:{tiers.get('C', 0)}) · "
           f"{lb['new']}: {_n(store, 'SELECT count(*) FROM conv WHERE created>=?', (d1,))}",
           f"• {lb['week']}: {lb['new']} {_n(store, 'SELECT count(*) FROM conv WHERE created>=?', (d7,))} · "
           f"{lb['lead']} {_n(store, 'SELECT count(*) FROM conv WHERE reported_ts>=?', (d7,))} · "
           f"{lb['done']} {_n(store, 'SELECT count(*) FROM conv WHERE done_ts>=? AND lead_status=?', (d7, 'done'))} · "
           f"{lb['rej']} {_n(store, 'SELECT count(*) FROM conv WHERE reported_ts>=? AND lead_status=?', (d7, 'rejected'))}",
           f"• {lb['pending']}: {_n(store, 'SELECT count(*) FROM conv WHERE reported_ts IS NOT NULL AND lead_status=? AND route!=?', ('pending', 'other'))}"]
    return out


def _tickets(store, lb, now: float) -> List[str]:
    d7 = now - 7 * 86400
    new7 = _n(store, "SELECT count(*) FROM audit_log WHERE action='problem_reported' AND ts>=?", (d7,))
    open_ = sum(1 for cv in store.pending_leads(limit=500) if (cv.get("slots") or {}).get("problem"))
    closed = 0
    for r in store._q("SELECT id FROM conv WHERE done_ts>=? AND lead_status='done'", (d7,)):
        cv = store.conv(r[0]) or {}
        closed += bool((cv.get("slots") or {}).get("problem"))
    return [lb["tickets"], f"• {lb['t_new']}: {new7} · {lb['t_open']}: {open_} · {lb['t_closed']}: {closed}"]


def staff_rows(store, now: Optional[float] = None, days: int = 30) -> List[Dict[str, Any]]:
    """Xodimlar: olgan / hal qilgan lid va muammolar, o'rtacha olish tezligi, mijoz bahosi. Eng yaxshisi tepada."""
    now = now or time.time()
    since = now - days * 86400
    st: Dict[int, Dict[str, Any]] = {}
    for mid, name, taken, done, avg_claim in store._q(
            "SELECT manager_id, max(manager_name), count(*), sum(CASE WHEN lead_status='done' THEN 1 ELSE 0 END), "
            "avg(CASE WHEN claimed_ts > COALESCE(handoff_ts, reported_ts) THEN claimed_ts - COALESCE(handoff_ts, reported_ts) END) "
            "FROM conv WHERE manager_id IS NOT NULL AND COALESCE(claimed_ts, reported_ts, created) >= ? GROUP BY manager_id", (since,)):
        st[mid] = {"id": mid, "name": name or str(mid), "taken": taken or 0, "done": done or 0, "speed": avg_claim, "n": 0, "avg": None, "low": 0}
    for sid, name, n, avg, low in store._q(
            "SELECT staff_id, max(staff_name), count(rating), avg(rating), sum(CASE WHEN rating<=2 THEN 1 ELSE 0 END) "
            "FROM service WHERE COALESCE(contacted_ts, asked_ts) >= ? GROUP BY staff_id", (since,)):
        row = st.setdefault(sid, {"id": sid, "name": name or str(sid), "taken": 0, "done": 0, "speed": None, "n": 0, "avg": None, "low": 0})
        row.update(n=n or 0, avg=avg, low=low or 0)
    return sorted(st.values(), key=lambda r: (-(r["avg"] or 0), -r["done"], -r["taken"]))


def _staff(store, lb, now: float) -> List[str]:
    rows = staff_rows(store, now)
    out = [lb["staff"]]
    if not rows:
        return out + [f"• {lb['nostaff']}"]
    for i, r in enumerate(rows[:8]):
        bits = [f"{lb['taken']} {r['taken']}", f"{lb['solved']} {r['done']}"]
        if r["avg"] is not None and r["n"]:
            bits.append(f"⭐{r['avg']:.1f} ({r['n']})")
        if r["speed"]:
            bits.append(f"{lb['speed']} {max(1, round(r['speed'] / 60))} {lb['min']}")
        if r["low"]:
            bits.append(f"⚠️ {r['low']} {lb['low']}")
        out.append(f"{MEDALS[i] if i < 3 else '•'} <b>{_e(str(r['name'])[:40])}</b> — " + " · ".join(bits))
    return out


def _kb(store, qa, lb, lang: str, now: float) -> List[str]:
    d7 = now - 7 * 86400
    ans = clar = none = 0
    top: Counter = Counter()
    for action, detail in store._q("SELECT action, detail FROM audit_log WHERE action IN ('qa_answer','qa_clarify','qa_none','qa_group') AND ts>=?", (d7,)):
        try:
            d = json.loads(detail or "{}")
        except ValueError:
            d = {}
        kind = d.get("kind") if action == "qa_group" else action[3:]
        if kind == "answer":
            ans += 1
            if d.get("entry"):
                top[d["entry"]] += 1
        elif kind == "clarify":
            clar += 1
        elif kind == "none":
            none += 1
    out = [lb["kb"], f"• {lb['answered']}: {ans} · {lb['clarify']}: {clar} · {lb['unans']}: {none}"]
    if top and qa is not None:
        names = []
        for eid, n in top.most_common(5):
            e = qa.entry(eid)
            names.append(f"{_e((e.title.get(lang) or e.title['uz']) if e else eid)} ({n})")
        out.append(f"• {lb['top']}: " + ", ".join(names))
    gaps = store.gaps_open(5)
    out.append(lb["gaps"] + (f" ({store.gaps_open_count()})" if gaps else ""))
    out += [f"• #{g['id']} ×{g['n']} — «{_e(g['q'][:90])}»" for g in gaps] or [f"• {lb['nogaps']}"]
    return out


def _ratings(store, lb, now: float) -> List[str]:
    since = now - 30 * 86400
    r = store._q("SELECT count(rating), avg(rating), sum(CASE WHEN rating<=2 THEN 1 ELSE 0 END) FROM service WHERE rated_ts>=?", (since,))
    n, avg, low = (r[0][0] or 0, r[0][1], r[0][2] or 0) if r else (0, None, 0)
    out = [lb["rating"]]
    if not n:
        return out + [f"• {lb['norating']}"]
    out.append(f"• {lb['avg']}: ⭐{avg:.1f} ({n}) · ⚠️ {lb['low']}: {low}")
    com = store._q("SELECT staff_name, rating, reason FROM service WHERE reason IS NOT NULL AND reason!='' AND rated_ts>=? "
                   "ORDER BY rated_ts DESC LIMIT 3", (since,))
    if com:
        out.append(f"• {lb['comments']}:")
        out += [f"  {'⭐' * int(c[1] or 0)} {_e(c[0] or '—')}: «{_e(str(c[2])[:90])}»" for c in com]
    return out


def build(store, qa, s, llm: bool = False, bito: bool = False, sections: Sequence[str] = ("bot", "leads", "tickets", "staff", "kb", "ratings"),
          now: Optional[float] = None) -> str:
    now = now or time.time()
    lang = s.report_lang if s.report_lang in L else "uz"
    lb = L[lang]
    parts: List[List[str]] = [[lb["title"]]] if "bot" in sections else []
    if "bot" in sections:
        parts.append(_bot(store, s, lb, llm, bito))
    if "leads" in sections:
        parts.append(_leads(store, lb, now))
    if "tickets" in sections:
        parts.append(_tickets(store, lb, now))
    if "staff" in sections:
        parts.append(_staff(store, lb, now))
    if "kb" in sections:
        parts.append(_kb(store, qa, lb, lang, now))
    if "ratings" in sections:
        parts.append(_ratings(store, lb, now))
    return "\n\n".join("\n".join(p) for p in parts)[:4000]
