"""Lid skoringi 0–100 (TZ 5-bo'lim) + BANT darvozasi + sifat filtri."""
from __future__ import annotations

from typing import Any, Dict, List

NON_BUYER = {"existing_client": "support", "job_seeker": "other", "partner": "other", "competitor": "other",
             "spam": "other", "supplier": "other", "advertiser": "other"}


def _size_points(s: Dict[str, Any]) -> int:
    pts = 0
    b = s.get("branches") or 0
    pts += 8 if b >= 4 else 5 if b >= 2 else 2 if b == 1 else 0
    e = s.get("employees") or 0
    pts += 8 if e >= 31 else 6 if e >= 11 else 4 if e >= 4 else 1 if e >= 1 else 0
    sku = s.get("sku_count") or 0
    pts += 4 if sku >= 1000 else 2 if sku >= 200 else 0
    return min(20, pts)


def _pain_points(s: Dict[str, Any]) -> int:
    ps = s.get("pain_strength")
    if isinstance(ps, (int, float)):
        return int(max(0, min(25, ps)))
    pts = min(15, 5 * len(s.get("pains") or []))
    if s.get("loss_month_high") or s.get("loss_month_low"):
        pts += 10
    return min(25, pts)


def score_lead(s: Dict[str, Any], phone_given: bool) -> Dict[str, Any]:
    br: Dict[str, int] = {}
    br["size"] = _size_points(s)
    br["pain"] = _pain_points(s)
    br["timeline"] = {"this_month": 20, "1_3_months": 10}.get(s.get("urgency") or "", 0)
    br["decision_maker"] = {"self": 15, "with_partner": 10, "management": 5}.get(s.get("decision_maker") or "", 0)
    br["budget"] = {"7000_15000": 10, "3000_7000": 8, "1500_3000": 6, "500_1500": 4}.get(s.get("budget_range") or "", 0)
    if s.get("budget_range") == "below_500":
        br["budget"] = 2
    br["contact"] = 10 if phone_given else 0

    total = sum(br.values())
    penalties: List[str] = []
    if s.get("contradiction") and not s.get("contradiction_resolved"):
        total -= 15
        penalties.append("contradiction_unresolved:-15")

    # BANT: qaror qiluvchi + muddat + byudjet — kamida 2 tasi bo'lmasa A berilmaydi
    bant = {
        "decision_maker": s.get("decision_maker") in ("self", "with_partner"),
        "timeline": s.get("urgency") in ("this_month", "1_3_months"),
        "budget": s.get("budget_range") in ("500_1500", "1500_3000", "3000_7000", "7000_15000"),
    }
    bant_met = sum(bant.values())
    capped = False
    if bant_met < 2 and total >= 70:
        total, capped = 69, True
        penalties.append("bant_gate:A->B")

    injected = int(s.get("_injection") or 0) > 0
    if injected and total > 69:        # prompt-injection urinishi bo'lgan lid avtomatik "A" bo'lmaydi (qo'lda ko'riladi)
        total = 69
        penalties.append("injection_cap:A->B")
    total = max(0, min(100, total))
    tier = "A" if total >= 70 else "B" if total >= 40 else "C"

    tags: List[str] = []
    if (s.get("price_asks") or 0) >= 3 and not (s.get("sector") and s.get("branches")):
        tags.append("Narx-ovchi")
    want_usd = s.get("budget_exact_usd")
    big_wish = (s.get("branches") or 0) >= 4 or "production" == s.get("sector") and (s.get("employees") or 0) >= 30
    if s.get("budget_range") in ("below_500", "500_1500") and big_wish:
        tags.append("byudjet/istak nomuvofiqligi")
    if s.get("intent") == "competitor":
        tags.append("Raqobatchi ehtimoli yuqori")
    if injected:
        tags.append("⚠️ injection urinishi")

    return {"score": total, "tier": tier, "breakdown": br, "penalties": penalties, "tags": tags,
            "bant": bant, "bant_met": bant_met, "bant_capped": capped, "budget_exact_usd": want_usd}


def route_for_intent(intent: str) -> str:
    """'sales' | 'support' | 'other' — niyat filtri (5.1/2): faqat 'buyer' savdo oqimiga."""
    if not intent or intent in ("buyer", "curious", "unknown"):
        return "sales"
    return NON_BUYER.get(intent, "other")
