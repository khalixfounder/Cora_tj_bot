"""Deterministik moliyaviy kalkulyator (TZ 13-bo'lim).

LLM hech qachon hisob-kitob qilmaydi — faqat shu modul natijasini tushuntiradi.

L = 12 * ( T*m*s_loss + T*d_bad + H*w*h_manual + T*o_stock*m )     (yillik yashirin yo'qotish)
G = L * k                                                          (BITO bergan yillik foyda)
ROI = (G - C) / C * 100,  C = C_lic + C_impl + C_hw
Payback(oy) = (C_impl + C_hw) / (G/12 - C_lic/12)

Har koeffitsient manbasi ('client' | 'benchmark' | 'admin' | 'dev_demo') natijada ko'rsatiladi.
Tasdiqlanmagan koeffitsient ishlatilmaydi (dev_coeffs rejimidan tashqari).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

DEV_K = {"pessimistic": 0.60, "base": 0.65, "optimistic": 0.70}  # TZ: "reviziya + rollar 60–70%" (faqat DEMO)


def fmt_money(x: Optional[float]) -> Optional[str]:
    """46012.3 -> '46 000' (yuzlarga yaxlitlab, probel bilan). Bot shu qatorni so'zma-so'z aytadi."""
    if x is None:
        return None
    r = int(round(x / 100.0) * 100) if abs(x) >= 1000 else int(round(x))
    return f"{r:,}".replace(",", " ")


@dataclass
class CalcInput:
    turnover_month: Optional[float] = None          # T, somoniy/oy
    margin: Optional[float] = None                  # m, 0..1
    loss_share: Optional[float] = None              # s_loss, 0..1
    bad_debt_share: Optional[float] = None          # d_bad, 0..1 (tushumga nisbatan)
    manual_staff: Optional[float] = None            # H
    hourly_rate: Optional[float] = None             # w, somoniy/soat
    manual_hours_month: Optional[float] = None      # h_manual
    stockout_share: Optional[float] = None          # o_stock
    loss_month_direct: Optional[float] = None       # mijoz o'zi aytgan oylik yo'qotish (somoniy)
    license_year: Optional[float] = None
    implementation: Optional[float] = None
    hardware: Optional[float] = None
    k: Dict[str, Optional[float]] = field(default_factory=dict)
    sources: Dict[str, str] = field(default_factory=dict)


def annual_loss(i: CalcInput) -> Dict[str, Any]:
    parts: Dict[str, float] = {}
    missing: List[str] = []
    T = i.turnover_month

    if i.loss_month_direct is not None:
        # mijozning o'z raqami — eng ishonchli manba, formulani o'rniga qo'yadi
        return {"L": 12 * i.loss_month_direct, "parts": {"client_stated": 12 * i.loss_month_direct},
                "missing": [], "mode": "client_stated"}

    if T is not None and i.margin is not None and i.loss_share is not None:
        parts["goods_loss"] = T * i.margin * i.loss_share
    else:
        missing.append("goods_loss(T,m,s_loss)")
    if T is not None and i.bad_debt_share is not None:
        parts["bad_debt"] = T * i.bad_debt_share
    if i.manual_staff is not None and i.hourly_rate is not None and i.manual_hours_month is not None:
        parts["manual_work"] = i.manual_staff * i.hourly_rate * i.manual_hours_month
    if T is not None and i.stockout_share is not None and i.margin is not None:
        parts["stockouts"] = T * i.stockout_share * i.margin
    if not parts:
        return {"L": None, "parts": {}, "missing": missing or ["no_inputs"], "mode": "formula"}
    return {"L": 12 * sum(parts.values()), "parts": {k: 12 * v for k, v in parts.items()},
            "missing": missing, "mode": "formula"}


def compute(i: CalcInput) -> Dict[str, Any]:
    al = annual_loss(i)
    L = al["L"]
    out: Dict[str, Any] = {
        "currency": "somoni",
        "mode": al["mode"],
        "annual_loss": L,
        "annual_loss_display": fmt_money(L),
        "monthly_loss_display": fmt_money(L / 12) if L is not None else None,
        "missing_inputs": al["missing"],
        "sources": i.sources,
        "scenarios": {},
        "note": "",
    }
    if L is None:
        out["note"] = "Yetarli raqam yo'q: mijozdan oylik yo'qotish yoki tushum+yo'qotish % so'rang, yoki 'demo'da aniqlaymiz' deng."
        return out

    ks = {n: v for n, v in (i.k or {}).items() if v is not None}
    if not ks:
        out["note"] = ("Yo'qotishni kamaytirish koeffitsienti (k) admin tomonidan tasdiqlanmagan: "
                       "faqat yo'qotishni ayt, BITO foydasi/ROI/qoplanish muddatini AYTMA.")
        return out

    cost_fixed = (i.implementation or 0) + (i.hardware or 0)
    cost_total = cost_fixed + (i.license_year or 0)
    have_costs = all(v is not None for v in (i.license_year, i.implementation, i.hardware))
    for name in ("pessimistic", "base", "optimistic"):
        if name not in ks:
            continue
        G = L * ks[name]
        sc: Dict[str, Any] = {"k": ks[name], "annual_gain": G, "annual_gain_display": fmt_money(G)}
        if have_costs and cost_total > 0:
            sc["roi_percent"] = round((G - cost_total) / cost_total * 100, 0)
            den = G / 12 - (i.license_year or 0) / 12
            sc["payback_months"] = round(cost_fixed / den, 1) if den > 0 else None
        else:
            sc["roi_percent"] = None
            sc["payback_months"] = None
        out["scenarios"][name] = sc
    if not have_costs:
        out["note"] = ("BITO narxlari (litsenziya/joriy etish/uskuna) kiritilmagan: ROI va qoplanish muddatini AYTMA, "
                       "faqat yillik foyda/yo'qotishni ayt va aniq narx demo'da ekanini ayt.")
    else:
        out["note"] = "Bazaviy ssenariyni asosiy deb ayt; pessimistik va optimistikni ham ko'rsat."
    return out
