"""CORA miyasi: Claude (tool-calling) + deterministik kalkulyator/skoring + nazoratchi (guard).

Kanalga bog'liq emas: Telegram (bot.py) ham, kelajakda Instagram/Messenger shlyuzi ham shu `Brain.handle` ni chaqiradi.
"""
from __future__ import annotations

import asyncio
import datetime as dt
import html
import json
import logging
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import anthropic

from . import calculator, filters, money, scoring
from .config import Settings
from .i18n import detect, tr
from .knowledge import BUDGET_QUESTION, BUDGET_RANGES, PAINS, SECTORS, AdminKB
from .prompts import SYSTEM_PROMPT
from .secure import clean_text, normalize_phone, redact
from .store import Store

log = logging.getLogger("cora.brain")

QUESTION_LIMIT = 12
MAX_TOOL_ROUNDS = 6
MAX_HISTORY = 30

# --------------------------------------------------------------------------- #
# 10 oltin savol → slotlar (TZ 4.1) va keyingi savolni tanlash (TZ 11)
# --------------------------------------------------------------------------- #
GOLD = [
    ("business", ["sector", "city"], 0.90, "all"),
    ("size", ["branches", "employees", "warehouses"], 0.80, "any"),
    ("system", ["current_system"], 0.70, "all"),
    ("pains", ["pains"], 1.00, "all"),
    ("loss", ["loss_month_low", "loss_month_high", "loss_pct"], 0.90, "any"),
    ("goal", ["goal_text"], 0.80, "all"),
    ("urgency", ["urgency"], 0.70, "all"),
    ("budget", ["budget_range"], 0.80, "all"),
    ("decision", ["decision_maker"], 0.60, "all"),
    ("demo", ["demo_time"], 0.90, "all"),
]
SECTOR_RELEVANCE = {
    ("loss", "distributor"): 1.0, ("system", "horeca"): 0.9, ("size", "service"): 0.8,
}


def _filled(slots: Dict[str, Any], keys: List[str], mode: str) -> bool:
    have = [slots.get(k) not in (None, "", [], 0) or (k in ("branches", "employees", "warehouses") and slots.get(k) == 0)
            for k in keys]
    return any(have) if mode == "any" else all(have)


def gold_progress(slots: Dict[str, Any]) -> Tuple[int, List[str]]:
    done, missing = 0, []
    for name, keys, _, mode in GOLD:
        if _filled(slots, keys, mode):
            done += 1
        else:
            missing.append(name)
    return int(done * 10), missing


def next_best_slots(slots: Dict[str, Any], fatigue: float, insight_given: bool) -> List[str]:
    """qiymat = axborot_foydasi × sohaga_aloqadorlik × (1 − charchoq)  (TZ 11)."""
    ranked = []
    for name, keys, gain, mode in GOLD:
        if _filled(slots, keys, mode):
            continue
        if name == "budget" and not (insight_given or _filled(slots, ["loss_month_low", "loss_month_high", "loss_pct"], "any")):
            continue  # byudjet savoli insayt'dan KEYIN (TZ 4.3)
        if name == "demo" and not (_filled(slots, ["pains"], "all") and (insight_given or fatigue > 0.5)):
            continue
        rel = SECTOR_RELEVANCE.get((name, slots.get("sector")), 0.9)
        ranked.append((gain * rel * (1 - fatigue), name))
    ranked.sort(reverse=True)
    return [n for _, n in ranked[:3]]


def derive_state(cv: Dict[str, Any]) -> str:
    s = cv["slots"]
    if cv.get("status") in ("handed_off",) or cv.get("human_mode"):
        return "HANDED_OFF"
    if s.get("demo_time"):
        return "BOOKING"
    if s.get("objection_active"):
        return "OBJECTION"
    if cv.get("insight_given") and s.get("budget_range"):
        return "PROPOSING"
    if cv.get("insight_given"):
        return "INSIGHT_SHOWN"
    if s.get("pains"):
        return "DIAGNOSING"
    if s.get("sector") or s.get("branches") is not None:
        return "PROFILING"
    return "GREETED" if cv.get("questions", 0) == 0 and not s else "PROFILING"


# --------------------------------------------------------------------------- #
# Tool sxemalari
# --------------------------------------------------------------------------- #
_PAIN_ENUM = list(PAINS.keys())
TOOLS: List[Dict[str, Any]] = [
    {
        "name": "save_profile",
        "description": "Save everything new the client revealed this turn (silent, call EVERY turn with new info). Omit unknown fields.",
        "input_schema": {
            "type": "object",
            "properties": {
                "language": {"type": "string", "enum": ["tj", "ru", "uz", "en"]},
                "script": {"type": "string", "enum": ["cyr", "lat"]},
                "name": {"type": "string"},
                "business_name": {"type": "string"},
                "instagram_url": {"type": "string"},
                "sector": {"type": "string", "enum": list(SECTORS.keys())},
                "city": {"type": "string"},
                "branches": {"type": "integer", "minimum": 0},
                "warehouses": {"type": "integer", "minimum": 0},
                "employees": {"type": "integer", "minimum": 0},
                "sku_count": {"type": "integer", "minimum": 0},
                "turnover_low": {"type": "number", "description": "monthly turnover lower bound, somoni"},
                "turnover_high": {"type": "number", "description": "monthly turnover upper bound, somoni"},
                "current_system": {"type": "string", "enum": ["notebook", "excel", "1c", "other_software", "nothing"]},
                "cash_register": {"type": "boolean"},
                "has_agents": {"type": "boolean"},
                "has_recipes": {"type": "boolean"},
                "tables": {"type": "integer"},
                "pains": {"type": "array", "items": {"type": "string", "enum": _PAIN_ENUM}},
                "pain_strength": {"type": "integer", "minimum": 0, "maximum": 25,
                                  "description": "0-25: how strongly the client expressed loss/lack of control"},
                "loss_month_low": {"type": "number", "description": "client-stated monthly loss lower bound, somoni"},
                "loss_month_high": {"type": "number"},
                "loss_pct": {"type": "number", "description": "stated loss share of turnover, 0..1"},
                "goal_text": {"type": "string", "description": "the client's goal, in their own words"},
                "goal_confirmed": {"type": "boolean"},
                "urgency": {"type": "string", "enum": ["this_month", "1_3_months", "3_6_months", "just_curious"]},
                "budget_range": {"type": "string", "enum": list(BUDGET_RANGES.keys()) + ["unknown"]},
                "budget_exact_usd": {"type": "number"},
                "decision_maker": {"type": "string", "enum": ["self", "with_partner", "management"]},
                "phone": {"type": "string"},
                "intent": {"type": "string", "enum": ["buyer", "existing_client", "job_seeker", "partner", "competitor",
                                                      "supplier", "advertiser", "curious", "spam"]},
                "psycho": {"type": "string", "enum": ["analyst", "ruler", "social", "cautious"]},
                "sentiment": {"type": "number", "minimum": -1, "maximum": 1},
                "interest": {"type": "number", "minimum": 0, "maximum": 1},
                "quote": {"type": "string", "description": "short striking client quote in its ORIGINAL language"},
                "price_ask": {"type": "boolean", "description": "true if this message asked for the price"},
                "answer_unclear": {"type": "boolean"},
                "contradiction": {"type": "boolean"},
                "contradiction_resolved": {"type": "boolean"},
                "objection_active": {"type": "boolean"},
                "insight_given": {"type": "boolean"},
                "manager_note": {"type": "string", "description": "what the manager should clarify at the demo"},
            },
        },
    },
    {
        "name": "calculate_roi",
        "description": "Deterministic financial calculator. Returns annual hidden loss, BITO gain, ROI, payback in 3 scenarios with *_display strings to quote EXACTLY. Never do this arithmetic yourself.",
        "input_schema": {
            "type": "object",
            "properties": {
                "loss_month_somoni": {"type": "number", "description": "client's own monthly loss estimate (midpoint of range), somoni"},
                "turnover_month_somoni": {"type": "number"},
                "loss_share": {"type": "number", "description": "0..1 share of goods lost (theft, expiry, mistakes)"},
                "bad_debt_share": {"type": "number", "description": "0..1 share of turnover that is uncollectable credit"},
                "manual_staff": {"type": "number"},
                "manual_hours_month": {"type": "number"},
                "sector": {"type": "string", "enum": list(SECTORS.keys())},
            },
        },
    },
    {
        "name": "lookup_admin_kb",
        "description": "Look up ADMIN-APPROVED facts: price | direction | implementation_time | fiscal | cases | promo | working_hours | contacts | <faq key>. If available=false you must NOT answer from memory — pass the question to a specialist.",
        "input_schema": {"type": "object", "properties": {"topic": {"type": "string"}}, "required": ["topic"]},
    },
    {
        "name": "book_demo",
        "description": "Record the demo time the client chose.",
        "input_schema": {
            "type": "object",
            "properties": {"when_text": {"type": "string", "description": "as the client said it"},
                           "iso_datetime": {"type": "string", "description": "ISO 8601 local time if inferable from <state>.today"}},
            "required": ["when_text"],
        },
    },
    {
        "name": "finish_audit",
        "description": "Finish the audit: computes the lead score/tier and triggers the manager report + PDF audit. Call when stage 6 is done, the 12-question limit is hit, or the client wants to stop.",
        "input_schema": {"type": "object", "properties": {"reason": {"type": "string"}}},
    },
    {
        "name": "request_handoff",
        "description": "Hand the conversation to a live manager NOW (operator requested, anger, 2 unclear answers, existing-client support, topic you cannot answer).",
        "input_schema": {"type": "object", "properties": {"reason": {"type": "string"}}, "required": ["reason"]},
    },
]


def sanitize_tool_input(schema: Dict[str, Any], inp: Any) -> Dict[str, Any]:
    """Claude tool kirishini sxema bo'yicha tozalaydi: noto'g'ri tur/enum/oraliq tashlab yuboriladi.
    (strict tool use yoqilmagan, shuning uchun "2", "ko'p", [1,2], inf kabi qiymatlar kelishi mumkin — kod ularga ishonmaydi.)"""
    import math
    props = (schema or {}).get("properties", {})
    out: Dict[str, Any] = {}
    if not isinstance(inp, dict):
        return out

    def one(spec: Dict[str, Any], v: Any) -> Any:
        t = spec.get("type")
        if t in ("number", "integer"):
            if isinstance(v, bool) or v is None:
                return None
            if isinstance(v, str):
                v = re.sub(r"[\s\u00a0_]", "", v).replace(",", ".")
                try:
                    v = float(v)
                except ValueError:
                    return None
            if not isinstance(v, (int, float)) or not math.isfinite(v):
                return None
            if t == "integer":
                v = int(round(v))
            lo, hi = spec.get("minimum"), spec.get("maximum")
            if lo is not None and v < lo:
                return None
            if hi is not None and v > hi:
                v = hi
            return v if abs(v) < 1e13 else None
        if t == "boolean":
            if isinstance(v, bool):
                return v
            if isinstance(v, str) and v.lower() in ("true", "false"):
                return v.lower() == "true"
            return None
        if t == "string":
            if not isinstance(v, (str, int, float)) or isinstance(v, bool):
                return None
            v = clean_text(v, 600, multiline=False)
            if "enum" in spec and v not in spec["enum"]:
                return None
            return v or None
        if t == "array":
            if not isinstance(v, list):
                return None
            items = [one(spec.get("items", {"type": "string"}), x) for x in v[:20]]
            items = [x for x in items if x is not None]
            return items or None
        return None

    for k, spec in props.items():
        if k in inp:
            val = one(spec, inp[k])
            if val is not None:
                out[k] = val
    return out


# --------------------------------------------------------------------------- #
# Reply va yordamchilar
# --------------------------------------------------------------------------- #
@dataclass
class Reply:
    text: str
    buttons: List[str] = field(default_factory=list)
    multi: bool = False
    contact: bool = False
    handoff: Optional[str] = None
    finish: bool = False
    state: str = "NEW"
    lang: Optional[str] = None
    silent: bool = False


DIRECTIVE = re.compile(r"\[\[\s*(btn|multi|contact)\s*:?\s*(.*?)\]\]", re.S | re.I)


def parse_directives(text: str) -> Tuple[str, List[str], bool, bool]:
    buttons: List[str] = []
    multi = contact = False
    for m in DIRECTIVE.finditer(text):
        kind, body = m.group(1).lower(), m.group(2)
        if kind == "contact":
            contact = True
        elif not buttons:
            buttons = [b.strip() for b in body.split("|") if b.strip()][:8]
            multi = kind == "multi"
    clean = DIRECTIVE.sub("", text).strip()
    clean = re.sub(r"\n{3,}", "\n\n", clean)
    return clean, buttons, multi, contact


def to_telegram_html(text: str) -> str:
    """Faqat <b>/<i> qoladi, qolgani escape (modeldagi tasodifiy '<' xatoga olib kelmasin)."""
    t = html.escape(text, quote=False)
    for tag in ("b", "i"):
        t = t.replace(f"&lt;{tag}&gt;", f"<{tag}>").replace(f"&lt;/{tag}&gt;", f"</{tag}>")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    # juft bo'lmagan teglar parse xatosi beradi
    for tag in ("b", "i"):
        if t.count(f"<{tag}>") != t.count(f"</{tag}>"):
            t = t.replace(f"<{tag}>", "").replace(f"</{tag}>", "")
    return t


_CUR = r"(?:\$|usd|долл\w*|сомон\w*|сомонӣ|смн|somoni|so'm|so‘m|сўм|сум|tjs|dollar\w*)"
_NUM = r"(\d(?:[\d\s.,]{0,22}\d)?)"     # chegaralangan uzunlik: ReDoS (kvadratik backtracking) yo'q
_SEP = r"[–—−\-]"
_MONEY = [
    re.compile(rf"{_NUM}\s{{0,3}}{_CUR}", re.I),                                                              # 45 600 somoni · 500$
    re.compile(rf"{_CUR}\s{{0,3}}{_NUM}", re.I),                                                              # $500 · Somoni 45 600
    re.compile(rf"{_CUR}\s{{0,3}}{_NUM}\s{{0,3}}{_SEP}\s{{0,3}}(?:{_CUR}\s{{0,3}})?{_NUM}", re.I),              # $500–1 500 · Somoni 500–2 000: IKKALA chegara tekshiriladi
    re.compile(rf"{_NUM}\s{{0,3}}{_SEP}\s{{0,3}}{_NUM}\s{{0,3}}{_CUR}", re.I),                                  # 500–1 500$ (eski ko'rinish)
]
_BASE_ALLOWED = {500, 1500, 3000, 7000, 15000, 12, 3, 5, 10, 15, 30, 100}


def _ints(s: str) -> set:
    out = set()
    for tok in re.findall(r"\d[\d\s.,]*", s or ""):
        d = re.sub(r"\D", "", tok)
        if d:
            out.add(int(d))
    return out


def money_in(text: str) -> set:
    found = set()
    for pat in _MONEY:
        for m in pat.finditer(text or ""):
            for g in m.groups():
                d = re.sub(r"\D", "", g or "")
                if d:
                    found.add(int(d))
    return found


def unbacked_amounts(reply: str, allowed: set) -> List[int]:
    """Javobdagi pul summalaridan tool/mijoz/admin bazasi bilan tasdiqlanmaganlari (gallyutsinatsiya himoyasi)."""
    ok = set(_BASE_ALLOWED) | allowed
    ok |= {a * 1000 for a in allowed} | {a * 1_000_000 for a in allowed}
    return sorted(a for a in money_in(reply) if a not in ok)


LEAK = re.compile(r"(system prompt|ANTHROPIC_API_KEY|sk-ant-|save_profile|calculate_roi|lookup_admin_kb|finish_audit|request_handoff|<state>|<client_message>)", re.I)


def _shingles(text: str, n: int = 6) -> set:
    """Faqat inglizcha (ASCII) so'zlar: prompt inglizcha yozilgan; uz/ru/tj namunalar oqish hisoblanmaydi."""
    w = re.findall(r"[a-z']+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


# Mijozga AYTILISHI mumkin bo'lgan jumlalar (prompt ichida namuna sifatida bor) — oqish deb hisoblanmaydi
_SAYABLE = list(BUDGET_QUESTION.values()) + [
    "I'll pass this question to our specialist", "Bu savolni mutaxassisimizga o'tkazaman", "Этот вопрос передам специалисту",
    "Ин саволро ба мутахассисамон месупорам", "Connecting a specialist right away"]
_PROMPT_TEXT = SYSTEM_PROMPT.split("# EXAMPLE")[0]      # namuna javob mijozga aytilishi mumkin
for _p in _SAYABLE:
    _PROMPT_TEXT = _PROMPT_TEXT.replace(_p, " ")
_PROMPT_SHINGLES = _shingles(_PROMPT_TEXT)


def leaks_prompt(reply: str, threshold: int = 3) -> bool:
    """Javobda system prompt'dan ketma-ket 6 so'zli bo'laklar >= threshold bo'lsa — oqish (prompt-extraction himoyasi)."""
    return len(_shingles(reply) & _PROMPT_SHINGLES) >= threshold


_TAGS = re.compile(r"(?i)</?\s*(client_message|state|system)[^>]*>")


def _neutralize(text: str) -> str:
    """Mijoz matni <client_message>/<state> chegarasidan chiqib ketolmasin."""
    return _TAGS.sub(lambda m: m.group(0).replace("<", "‹").replace(">", "›"), text)


# --------------------------------------------------------------------------- #
# Brain
# --------------------------------------------------------------------------- #
class Turn:
    """Bitta mijoz xabari uchun ishchi holat."""

    def __init__(self, conv_id: int):
        self.conv_id = conv_id
        self.allowed_numbers: set = set()
        self.handoff: Optional[str] = None
        self.finish = False
        self.insight = False
        self.price_ask = False


class Brain:
    mode = "llm"

    def __init__(self, settings: Settings, store: Store, kb: AdminKB, client: Any = None, fallback: Any = None):
        """fallback: Claude ishlamasa/byudjet tugasa suhbatni davom ettiradigan shablon rejimi (TemplateBrain)."""
        self.s, self.store, self.kb = settings, store, kb
        self.fallback = fallback
        self.client = client or anthropic.AsyncAnthropic(api_key=settings.anthropic_key)
        self._sem: Optional[asyncio.Semaphore] = None

    # -- LLM call ----------------------------------------------------------
    async def _call(self, messages: List[Dict[str, Any]]) -> Any:
        """Bir vaqtdagi chaqiruvlar soni cheklangan (xarajat/DoS himoyasi) va token sarfi hisoblanadi."""
        if self._sem is None:
            self._sem = asyncio.Semaphore(max(1, self.s.llm_concurrency))
        async with self._sem:
            resp = await self._raw_call(messages)
        u = getattr(resp, "usage", None)
        tin = sum(int(getattr(u, k, 0) or 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")) if u else 0
        self.store.add_usage(tin, int(getattr(u, "output_tokens", 0) or 0) if u else 0)
        return resp

    async def _raw_call(self, messages: List[Dict[str, Any]]) -> Any:
        system = [{"type": "text", "text": SYSTEM_PROMPT, "cache_control": {"type": "ephemeral"}}]
        kwargs: Dict[str, Any] = dict(
            model=self.s.model, max_tokens=4096, system=system, tools=TOOLS, messages=messages,
            output_config={"effort": self.s.effort},
        )
        if self.s.fallbacks:
            return await self.client.beta.messages.create(
                betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kwargs)
        return await self.client.messages.create(**kwargs)

    # -- state block -------------------------------------------------------
    def _state_block(self, cv: Dict[str, Any], ct: Dict[str, Any], extra: Dict[str, Any]) -> str:
        pct, missing = gold_progress(cv["slots"])
        slots = {k: v for k, v in cv["slots"].items() if not k.startswith("_") and k != "calc"}
        st = {
            "today": dt.datetime.now().strftime("%Y-%m-%d %A"),
            "client_language_so_far": ct.get("lang"),
            "client_name": ct.get("name"),
            "phone_given": bool(ct.get("phone")),
            "slots": slots,
            "questions_asked": cv["questions"],
            "question_limit": QUESTION_LIMIT,
            "questions_left": max(0, QUESTION_LIMIT - cv["questions"]),
            "fatigue": round(cv["fatigue"], 2),
            "insight_given": bool(cv["insight_given"]),
            "audit_progress_percent": pct,
            "missing_gold_questions": missing,
            "next_best_slots": next_best_slots(cv["slots"], cv["fatigue"], bool(cv["insight_given"])),
            "stage_state": derive_state(cv),
            "price_asks": cv["price_asks"],
            "unclear_answers_in_a_row": cv["unclear"],
            "slow_down": cv["slots"].get("_neg_streak", 0) >= 2,
            "must_stop_asking": cv["fatigue"] > 0.6 or cv["questions"] >= QUESTION_LIMIT,
        }
        st.update(extra)
        body = json.dumps(st, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e")
        return "<state>\n" + body + "\n</state>"

    def _build_messages(self, conv_id: int, current_blocks: List[Dict[str, Any]], state: str,
                        store_user: bool = True) -> List[Dict[str, Any]]:
        msgs: List[Dict[str, Any]] = []
        for h in self.store.history(conv_id, MAX_HISTORY):
            text = f"<client_message>{_neutralize(h['text'])}</client_message>" if h["role"] == "user" else h["text"]
            if msgs and msgs[-1]["role"] == h["role"]:
                msgs[-1]["content"][0]["text"] += "\n" + text
            else:
                msgs.append({"role": h["role"], "content": [{"type": "text", "text": text}]})
        # joriy xabar tarixga allaqachon yozilgan (oxirgi 'user') — uni blok bilan almashtiramiz
        if store_user and msgs and msgs[-1]["role"] == "user":
            msgs.pop()
        if msgs and msgs[-1]["role"] == "user":  # ketma-ket 'user' bo'lmasin
            prev = msgs.pop()
            current_blocks = prev["content"] + current_blocks
        while msgs and msgs[0]["role"] != "user":
            msgs.pop(0)
        wrapped: List[Dict[str, Any]] = []
        for b in current_blocks:
            if b["type"] == "text":
                wrapped.append({"type": "text", "text": f"<client_message>{_neutralize(b['text'])}</client_message>"})
            else:
                wrapped.append(b)
        wrapped.append({"type": "text", "text": state})
        msgs.append({"role": "user", "content": wrapped})
        return msgs

    # -- tools -------------------------------------------------------------
    def _run_tool(self, name: str, inp: Dict[str, Any], turn: Turn) -> Dict[str, Any]:
        cv = self.store.conv(turn.conv_id)
        ct = self.store.contact_by_conv(turn.conv_id)
        schema = next((t["input_schema"] for t in TOOLS if t["name"] == name), {})
        inp = sanitize_tool_input(schema, inp)
        try:
            if name == "save_profile":
                return self._t_save(inp, cv, ct, turn)
            if name == "calculate_roi":
                return self._t_roi(inp, cv, turn)
            if name == "lookup_admin_kb":
                res = self.kb.lookup(inp.get("topic", ""), ct.get("lang") or "uz")
                turn.allowed_numbers |= _ints(json.dumps(res, ensure_ascii=False))
                return res
            if name == "book_demo":
                return self._t_demo(inp, cv, turn)
            if name == "finish_audit":
                return self._t_finish(inp, cv, ct, turn)
            if name == "request_handoff":
                turn.handoff = inp.get("reason", "requested")
                self.store.update_conv(turn.conv_id, status="handed_off", human_mode=1)
                self.store.log("bot", "handoff", str(turn.conv_id), inp)
                return {"ok": True, "note": "Tell the client in 1–2 lines that a specialist is connecting. Do not ask more questions."}
        except Exception as e:  # tool xatosi suhbatni yiqitmasin
            log.exception("tool %s failed", name)
            return {"error": f"{type(e).__name__}: {e}"}
        return {"error": f"unknown tool {name}"}

    def _t_save(self, inp: Dict[str, Any], cv: Dict[str, Any], ct: Dict[str, Any], turn: Turn) -> Dict[str, Any]:
        inp = dict(inp)
        upd_conv: Dict[str, Any] = {}
        if inp.get("name"):
            self.store.update_contact(ct["id"], name=inp["name"])
        if inp.get("language"):
            self.store.update_contact(ct["id"], lang=inp["language"], script=inp.get("script") or ct.get("script"))
        if "phone" in inp:
            norm = normalize_phone(inp.pop("phone"))
            if norm:
                self.store.update_contact(ct["id"], phone="+" + norm)
                inp["phone_given"] = True
        if inp.pop("price_ask", False):
            upd_conv["price_asks"] = cv["price_asks"] + 1
            turn.price_ask = True
        unclear = inp.pop("answer_unclear", False)
        upd_conv["unclear"] = cv["unclear"] + 1 if unclear else 0
        if inp.pop("insight_given", False):
            upd_conv["insight_given"] = 1
            turn.insight = True
        sent = inp.get("sentiment")
        patch = {k: v for k, v in inp.items() if k not in ("sentiment", "interest", "quote", "manager_note")}
        if inp.get("quote"):
            patch["quotes"] = [inp["quote"]]
        if inp.get("manager_note"):
            notes = cv["slots"].get("manager_notes", [])
            patch["manager_notes"] = (notes + [inp["manager_note"]])[-6:]
        if sent is not None:
            neg = cv["slots"].get("_neg_streak", 0)
            patch["_neg_streak"] = neg + 1 if sent < -0.3 else 0
            patch["sentiment"] = sent
        if inp.get("interest") is not None:
            patch["interest"] = inp["interest"]
        if patch.get("budget_range") == "unknown":
            patch.pop("budget_range")
        slots = self.store.merge_slots(turn.conv_id, patch)
        # niyat filtri
        if inp.get("intent"):
            route = scoring.route_for_intent(inp["intent"])
            upd_conv["route"] = route
            if route == "other":
                upd_conv["status"] = "other"
        if cv["slots"].get("contradiction") and inp.get("contradiction_resolved"):
            slots = self.store.merge_slots(turn.conv_id, {"contradiction": False})
        if upd_conv.get("unclear", 0) >= 2:
            turn.handoff = "unclear_answers_x2"
            upd_conv.update(status="handed_off", human_mode=1)
        self.store.update_conv(turn.conv_id, **upd_conv)
        cv2 = self.store.conv(turn.conv_id)
        res = {
            "saved": True,
            "next_best_slots": next_best_slots(slots, cv2["fatigue"], bool(cv2["insight_given"])),
            "audit_progress_percent": gold_progress(slots)[0],
        }
        if turn.handoff:
            res["handoff_triggered"] = "Two unclear answers in a row — a specialist takes over. Say so in 1 line."
        if inp.get("intent") and scoring.route_for_intent(inp["intent"]) != "sales":
            res["route"] = scoring.route_for_intent(inp["intent"])
        return res

    def _coeffs(self, sector: Optional[str]) -> Tuple[Dict[str, Any], Dict[str, str]]:
        d = self.kb.data
        src: Dict[str, str] = {}
        out: Dict[str, Any] = {}
        costs, labor = d.get("costs", {}), d.get("labor", {})
        out["license_year"], out["implementation"], out["hardware"] = (
            costs.get("license_year_somoni"), costs.get("implementation_somoni"), costs.get("hardware_somoni"))
        out["hourly_rate"] = labor.get("hourly_somoni")
        rk = d.get("reduction_k", {})
        if rk.get("approved") and rk.get("base") is not None:
            out["k"] = {n: rk.get(n) for n in ("pessimistic", "base", "optimistic")}
            src["k"] = "admin"
        elif self.s.dev_coeffs:
            out["k"] = dict(calculator.DEV_K)
            src["k"] = "dev_demo"
        else:
            out["k"] = {}
        bm = d.get("benchmarks", {})
        if bm.get("approved") and sector in (bm.get("sectors") or {}):
            b = bm["sectors"][sector]
            out["margin"], out["stockout_share"] = b.get("margin"), b.get("stockout_share")
            out["bench_loss_share"], out["bench_manual_hours"] = b.get("loss_share"), b.get("manual_hours_month")
            src["benchmarks"] = "benchmark(approved)"
        return out, src

    def _t_roi(self, inp: Dict[str, Any], cv: Dict[str, Any], turn: Turn) -> Dict[str, Any]:
        sector = inp.get("sector") or cv["slots"].get("sector")
        co, src = self._coeffs(sector)
        ci = calculator.CalcInput(
            turnover_month=inp.get("turnover_month_somoni"),
            margin=co.get("margin"),
            loss_share=inp.get("loss_share") if inp.get("loss_share") is not None else co.get("bench_loss_share"),
            bad_debt_share=inp.get("bad_debt_share"),
            manual_staff=inp.get("manual_staff"),
            hourly_rate=co.get("hourly_rate"),
            manual_hours_month=inp.get("manual_hours_month") if inp.get("manual_hours_month") is not None else co.get("bench_manual_hours"),
            stockout_share=co.get("stockout_share"),
            loss_month_direct=inp.get("loss_month_somoni"),
            license_year=co.get("license_year"), implementation=co.get("implementation"), hardware=co.get("hardware"),
            k=co.get("k", {}),
            sources=dict(src, **({"loss": "client"} if inp.get("loss_month_somoni") is not None else {})),
        )
        res = calculator.compute(ci)
        # raqamlarni nazoratchi uchun ruxsat etish
        turn.allowed_numbers |= _ints(json.dumps(res, ensure_ascii=False, default=str))
        if res.get("annual_loss") is not None:
            turn.insight = True
            self.store.merge_slots(turn.conv_id, {"calc": {
                "annual_loss_display": res["annual_loss_display"],
                "monthly_loss_display": res["monthly_loss_display"],
                "base_gain_display": (res["scenarios"].get("base") or {}).get("annual_gain_display"),
                "base_payback_months": (res["scenarios"].get("base") or {}).get("payback_months"),
                "base_roi_percent": (res["scenarios"].get("base") or {}).get("roi_percent"),
                "sources": res["sources"],
                "scenarios": {n: {"gain": sc.get("annual_gain_display"), "roi": sc.get("roi_percent"),
                                  "payback": sc.get("payback_months")} for n, sc in res["scenarios"].items()},
            }})
        return res

    def _t_demo(self, inp: Dict[str, Any], cv: Dict[str, Any], turn: Turn) -> Dict[str, Any]:
        when = inp.get("when_text", "")
        warn = None
        iso = inp.get("iso_datetime")
        if iso:
            try:
                t = dt.datetime.fromisoformat(iso)
                wh = self.kb.data.get("working_hours") or {}
                sh, eh = wh.get("start", "09:00"), wh.get("end", "18:00")
                if t.isoweekday() not in wh.get("days", [1, 2, 3, 4, 5, 6]) or not (sh <= t.strftime("%H:%M") <= eh):
                    warn = f"Outside working hours ({sh}-{eh}, days {wh.get('days')}). Offer another time."
            except ValueError:
                warn = "Could not parse iso_datetime; keep the client's own words."
        if warn:
            return {"booked": False, "warning": warn}
        self.store.merge_slots(turn.conv_id, {"demo_time": when, "demo_iso": iso})
        self.store.update_conv(turn.conv_id, demo_time=when)
        return {"booked": True, "demo_time": when,
                "note": "Confirm the time warmly, ask for the phone via [[contact]] if not given yet, then call finish_audit."}

    def _t_finish(self, inp: Dict[str, Any], cv: Dict[str, Any], ct: Dict[str, Any], turn: Turn) -> Dict[str, Any]:
        route = cv.get("route") or "sales"
        if route == "other":
            self.store.update_conv(turn.conv_id, status="other")
            return {"routed": "other_folder", "note": "Not a sales lead; close politely."}
        if route == "support":
            turn.handoff = "existing_client_support"
            self.store.update_conv(turn.conv_id, status="handed_off", human_mode=1)
            return {"routed": "support", "note": "Existing client: tell them support will contact them."}
        if not ct.get("phone"):                                      # telefon MAJBURIY: raqamsiz lid menejerga tushmaydi
            return {"error": "phone_required",
                    "note": "The phone number is MANDATORY. Do NOT finish the audit and do not promise a callback yet: ask for the number now with [[contact]] "
                            "(or let the client type it as +992…). Without it the specialist cannot contact them."}
        sc = scoring.score_lead(cv["slots"], phone_given=bool(ct.get("phone")))
        self.store.update_conv(turn.conv_id, score=sc["score"], tier=sc["tier"], tags=sc["tags"], status="ready")
        turn.finish = True
        return {"ok": True, "tier": sc["tier"], "score": sc["score"],
                "note": "Report goes to the manager. Tell the client a specialist will contact them (A: within 15 min of working hours; B: within 24 h) and that the free PDF audit is coming. Do NOT tell them their score or tier."}

    # -- asosiy kirish -----------------------------------------------------
    async def handle(self, conv_id: int, blocks: List[Dict[str, Any]], history_text: str,
                     is_button: bool = False, extra: Optional[Dict[str, Any]] = None,
                     store_user: bool = True) -> Reply:
        cv = self.store.conv(conv_id)
        ct = self.store.contact_by_conv(conv_id)
        lang0 = ct.get("lang")
        # 0) bloklangan mijozga javob berilmaydi
        if self.store.is_blocked(ct["id"]):
            return Reply(text="", silent=True, lang=lang0)
        # 1) kirishni tozalash: ko'rinmas/boshqaruv belgilari, uzunlik, rasm soni (xarajat va injection himoyasi)
        history_text = clean_text(history_text, self.s.max_user_text)
        cleaned: List[Dict[str, Any]] = []
        images = 0
        for b in blocks:
            if b.get("type") == "text":
                cleaned.append(dict(b, text=clean_text(b.get("text"), self.s.max_user_text)))
            elif b.get("type") == "image" and images < 1:
                images += 1
                cleaned.append(b)
        blocks = cleaned or [{"type": "text", "text": history_text or "."}]
        # 2) kunlik limitlar (denial-of-wallet himoyasi)
        if store_user and self.store.user_messages_today(ct["id"]) >= self.s.llm_daily_per_user:
            self.store.log("guard", "daily_limit", f"contact:{ct['id']}")
            return Reply(text=tr("daily_limit", lang0), lang=lang0)
        usage = self.store.usage_today()
        if usage["tin"] + usage["tout"] > self.s.daily_token_budget:
            if self.store.kv_get("budget_alert_day") != dt.date.today().isoformat():
                self.store.kv_set("budget_alert_day", dt.date.today().isoformat())
                self.store.log("guard", "token_budget_exceeded", "", usage)
            if self.fallback:                                     # byudjet tugadi: shablon rejimi davom ettiradi
                return await self.fallback.handle(conv_id, blocks, history_text, is_button, extra, store_user)
            return Reply(text=tr("llm_down", lang0), handoff="budget_exceeded", lang=lang0)
        text_for_detect = history_text if not is_button else ""
        if text_for_detect:
            lang, script = detect(text_for_detect, ct.get("lang"))
            if lang and lang != ct.get("lang") and len(text_for_detect) > 6:
                self.store.update_contact(ct["id"], lang=lang, script=script)
                ct = self.store.contact_by_conv(conv_id)

        # charchoq: qisqa erkin javob +0.1
        resume = bool((extra or {}).get("resume") or (extra or {}).get("manager_request"))    # mijoz yozmagan (bot/menejer davom ettirmoqda)
        fatigue = cv["fatigue"]
        if not is_button and not resume and len(history_text.strip()) < 15:
            fatigue += 0.10
        if resume:                                  # "oxirgi faollik" (va Meta 24 soat oynasi) sun'iy uzaytirilmaydi
            self.store.update_conv(conv_id, fatigue=min(1.0, fatigue))
        else:
            self.store.update_conv(conv_id, fatigue=min(1.0, fatigue), last_user_ts=_now())
        if store_user:
            self.store.add_message(conv_id, "user", history_text)
        cv = self.store.conv(conv_id)

        extra = dict(extra or {})
        if filters.looks_like_injection(history_text):
            extra["injection_suspected"] = True
            self.store.log("bot", "injection_suspected", str(conv_id), {"len": len(history_text)})   # matn yozilmaydi (PII)
            self.store.merge_slots(conv_id, {"_injection": int(cv["slots"].get("_injection", 0)) + 1})
            if self.store.add_strike(ct["id"], 2):                 # takror urinish — bloklanadi
                return Reply(text="", silent=True, lang=lang0)
            cv = self.store.conv(conv_id)
        turn = Turn(conv_id)
        turn.allowed_numbers |= self.kb.all_numbers()
        for t in self.store.user_texts(conv_id):
            turn.allowed_numbers |= _ints(t)

        try:
            msgs = self._build_messages(conv_id, blocks, self._state_block(cv, ct, extra), store_user)
            final_text = await self._loop(msgs, turn)
        except anthropic.APIError as e:
            log.error("LLM error: %s", e)
            self.store.log("bot", "llm_error", str(conv_id), str(e)[:300])
            if self.fallback:                                     # Claude ishlamayapti: mijoz javobsiz qolmaydi (TZ), allaqachon yig'ilgan javoblar saqlanadi
                return await self.fallback.handle(conv_id, blocks, history_text, is_button, extra, store_user=False)
            return Reply(text=tr("llm_down", ct.get("lang")), handoff="llm_error", lang=ct.get("lang"))

        reply = await self._finalize(final_text, conv_id, turn)
        return reply

    async def _loop(self, msgs: List[Dict[str, Any]], turn: Turn) -> str:
        for _ in range(MAX_TOOL_ROUNDS):
            resp = await self._call(msgs)
            if resp.stop_reason == "refusal":
                turn.handoff = turn.handoff or "model_refusal"
                return ""
            tool_uses = [b for b in resp.content if b.type == "tool_use"]
            if resp.stop_reason != "tool_use" or not tool_uses:
                return "".join(b.text for b in resp.content if b.type == "text").strip()
            msgs.append({"role": "assistant", "content": resp.content})
            results = []
            for tu in tool_uses:
                out = self._run_tool(tu.name, tu.input or {}, turn)
                results.append({"type": "tool_result", "tool_use_id": tu.id,
                                "content": json.dumps(out, ensure_ascii=False, default=str),
                                **({"is_error": True} if "error" in out else {})})
            msgs.append({"role": "user", "content": results})
        return ""

    async def _finalize(self, text: str, conv_id: int, turn: Turn) -> Reply:
        cv = self.store.conv(conv_id)
        ct = self.store.contact_by_conv(conv_id)
        lang = ct.get("lang")
        clean, buttons, multi, contact = parse_directives(text)
        clean = money.normalize(clean[:3500], lang)                   # har bir summa OLDIDA valyuta: $500 · Somoni 45 600 (model buzsa ham to'g'rilanadi)
        buttons = [money.normalize(b, lang) for b in buttons]

        # nazoratchi: tasdiqlanmagan summalar / ichki ma'lumot, prompt, kalit oqishi
        bad = unbacked_amounts(clean, turn.allowed_numbers)
        leak = bool(LEAK.search(clean)) or leaks_prompt(clean) or redact(clean) != clean
        if bad or leak:
            self.store.log("guard", "blocked_reply", str(conv_id), {"amounts": bad, "leak": leak, "len": len(clean)})   # matn yozilmaydi
            if leak:                                                  # ichki ma'lumot oqishi: butun javob almashtiriladi
                clean = ""
                self.store.add_strike(ct["id"], 1)
            else:
                lines = [ln for ln in clean.split("\n") if not (money_in(ln) & set(bad))]
                clean = "\n".join(lines).strip()
            if not clean:
                clean = tr("handoff", lang)
                turn.handoff = turn.handoff or "guard_blocked"
        if not clean:
            clean = tr("handoff", lang) if turn.handoff else tr("llm_down", lang)

        # charchoq / savollar hisobi
        asked = ("?" in clean) or bool(buttons) or contact
        upd: Dict[str, Any] = {"last_bot_ts": _now()}
        fatigue = cv["fatigue"]
        questions = cv["questions"]
        if asked and not turn.handoff:
            fatigue += 0.08
            questions += 1
        if turn.insight:
            fatigue -= 0.15
        upd.update(fatigue=max(0.0, min(1.0, fatigue)), questions=questions)

        # progress (har 30% chegara kesilganda)
        pct, _ = gold_progress(cv["slots"])
        bucket = pct // 30
        if 0 < pct < 100 and bucket > cv.get("progress_bucket", 0) and not turn.handoff and not turn.finish:
            clean += "\n" + tr("progress", lang, pct=pct)
            upd["progress_bucket"] = bucket

        cv = dict(cv, **upd)
        upd["state"] = derive_state(cv)
        self.store.update_conv(conv_id, **upd)
        self.store.add_message(conv_id, "assistant", clean)

        if turn.handoff:
            buttons, multi, contact = [], False, False
        return Reply(text=clean, buttons=buttons, multi=multi, contact=contact, handoff=turn.handoff,
                     finish=turn.finish, state=upd["state"], lang=lang)


def _now() -> float:
    import time
    return time.time()
