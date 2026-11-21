"""KPI dashboard (TZ 8) — bazadan hisoblanadi."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from .store import Store


def _pct(a: int, b: int) -> Optional[float]:
    return round(a / b * 100, 1) if b else None


def compute(store: Store, since: Optional[float] = None) -> Dict[str, Any]:
    since = since if since is not None else 0.0
    q = store._q
    a = (since,)
    total = q("SELECT count(*) n FROM conv v WHERE v.created >= ?", a)[0]["n"]
    sales = q("SELECT count(*) n FROM conv v WHERE v.created >= ? AND v.route='sales'", a)[0]["n"]
    finished = q("SELECT count(*) n FROM conv v WHERE v.created >= ? AND v.route='sales' AND v.tier IS NOT NULL", a)[0]["n"]
    reported = q("SELECT count(*) n FROM conv v WHERE v.created >= ? AND v.reported_ts IS NOT NULL", a)[0]["n"]
    tierA = q("SELECT count(*) n FROM conv v WHERE v.created >= ? AND v.tier='A'", a)[0]["n"]
    demo = q("SELECT count(*) n FROM conv v WHERE v.created >= ? AND v.demo_time IS NOT NULL", a)[0]["n"]
    phone = q("SELECT count(*) n FROM conv v JOIN contacts c ON c.id=v.contact_id WHERE v.created >= ? AND c.phone_enc IS NOT NULL", a)[0]["n"]
    handoff = q("SELECT count(*) n FROM conv v WHERE v.created >= ? AND v.human_mode=1", a)[0]["n"]
    rating = q("SELECT avg(rating) r, count(rating) n FROM conv v WHERE v.created >= ? AND v.rating IS NOT NULL", a)[0]
    won = q("SELECT count(*) n FROM outcomes WHERE result='won'")[0]["n"]
    lost = q("SELECT count(*) n FROM outcomes WHERE result='lost'")[0]["n"]
    guard = q("SELECT count(*) n FROM audit_log WHERE action='blocked_reply' AND ts>=?", a)[0]["n"]
    llm_err = q("SELECT count(*) n FROM audit_log WHERE action='llm_error' AND ts>=?", a)[0]["n"]
    inj = q("SELECT count(*) n FROM audit_log WHERE action='injection_suspected' AND ts>=?", a)[0]["n"]
    by_channel = {r["channel"]: r["n"] for r in q(
        "SELECT c.channel, count(*) n FROM conv v JOIN contacts c ON c.id=v.contact_id WHERE v.created >= ? GROUP BY c.channel", a)}
    by_lang = {r["lang"] or "?": r["n"] for r in q(
        "SELECT c.lang, count(*) n FROM conv v JOIN contacts c ON c.id=v.contact_id WHERE v.created >= ? GROUP BY c.lang", a)}
    by_tier = {r["tier"] or "?": r["n"] for r in q("SELECT tier, count(*) n FROM conv v WHERE v.created >= ? GROUP BY tier", a)}
    ab = {}
    for r in q("SELECT ab_variant v, count(*) n, sum(demo_time IS NOT NULL) d FROM conv v WHERE v.created >= ? AND ab_variant IS NOT NULL GROUP BY ab_variant", a):
        ab[r["v"]] = {"conversations": r["n"], "demo": r["d"] or 0, "lead_to_demo_pct": _pct(r["d"] or 0, r["n"])}
    pains: Dict[str, int] = {}
    for sl in store.all_slots(since, reported_only=True):
        for p in sl.get("pains", []):
            pains[p] = pains.get(p, 0) + 1
    outbox_pending = q("SELECT count(*) n FROM outbox WHERE done=0")[0]["n"]
    outbox_dead = q("SELECT count(*) n FROM outbox WHERE done=2")[0]["n"]
    return {
        "conversations": total, "sales_leads": sales, "reported": reported,
        "audit_completion_pct": _pct(finished, sales), "phone_share_pct": _pct(phone, sales),
        "a_lead_share_pct": _pct(tierA, reported), "lead_to_demo_pct": _pct(demo, reported),
        "demo_to_contract_pct": _pct(won, demo), "handoff_pct": _pct(handoff, total),
        "avg_rating": round(rating["r"], 2) if rating["r"] else None, "ratings": rating["n"],
        "won": won, "lost": lost, "guard_blocks": guard, "llm_errors": llm_err, "injection_attempts": inj,
        "by_channel": by_channel, "by_lang": by_lang, "by_tier": by_tier, "ab": ab,
        "top_pains": sorted(pains.items(), key=lambda x: -x[1])[:5],
        "outbox_pending": outbox_pending, "outbox_dead": outbox_dead,
    }


TARGETS = {  # TZ 8 KPI maqsadlari
    "audit_completion_pct": (">=", 70), "phone_share_pct": (">=", 60), "a_lead_share_pct": ("range", (20, 30)),
    "lead_to_demo_pct": (">=", 35), "demo_to_contract_pct": (">=", 25), "handoff_pct": ("<=", 15),
    "avg_rating": (">=", 4.5), "guard_blocks": ("<=", 0),
}


def status(key: str, val: Optional[float]) -> str:
    if val is None or key not in TARGETS:
        return "—"
    op, t = TARGETS[key]
    ok = val >= t if op == ">=" else val <= t if op == "<=" else t[0] <= val <= t[1]
    return "✅" if ok else "⚠️"


def list_convs(store: Store, tier: str = "", channel: str = "", lang: str = "", status_: str = "", q: str = "",
               limit: int = 100) -> List[Dict[str, Any]]:
    """Ism va slotlar shifrlangan — qidiruv (q) deshifrlangandan keyin Python'da bajariladi."""
    sql = ("SELECT v.id, v.tier, v.score, v.status, v.human_mode, v.demo_time, v.last_user_ts, v.manager_name, v.rating, v.ab_variant,"
           " v.slots, c.channel, c.lang, c.name FROM conv v JOIN contacts c ON c.id=v.contact_id WHERE 1=1")
    args: list = []
    if tier:
        sql += " AND v.tier=?"
        args.append(tier)
    if channel:
        sql += " AND c.channel=?"
        args.append(channel)
    if lang:
        sql += " AND c.lang=?"
        args.append(lang)
    if status_:
        sql += " AND v.status=?"
        args.append(status_)
    sql += " ORDER BY v.last_user_ts DESC LIMIT ?"
    args.append(1000 if q else limit)
    out: List[Dict[str, Any]] = []
    ql = q.lower()
    for r in store._q(sql, tuple(args)):
        d = dict(r)
        slots_txt = store.crypto.dec(d.pop("slots", "") or "") or ""
        d["name"] = store.crypto.dec(d["name"]) if d.get("name") else d.get("name")
        if ql and ql not in (d["name"] or "").lower() and ql not in slots_txt.lower():
            continue
        out.append(d)
        if len(out) >= limit:
            break
    return out
