"""Saqlash qatlami (SQLite). Xavfsizlik:
  * shaxsiy ma'lumot DISKDA SHIFRLANGAN: xabarlar, slotlar (biznes ma'lumoti), ism, telefon, navbat (outbox) — Fernet/MultiFernet;
  * fayl ruxsati 0600, papka 0700, secure_delete;
  * audit-log — HMAC zanjiri (o'zgartirish/o'chirish aniqlanadi), ichida telefon/token yo'q (redact_pii);
  * ustun nomlari oq ro'yxatda (SQL-injection himoyasi chuqurligi), barcha qiymatlar parametrli;
  * bloklash (strike), kunlik limit hisobi, BITO sinxronizatsiya holati (idempotentlik), saqlash muddati (retention).
Ishlab chiqarishda PostgreSQL ga almashtirilsa, shu interfeys saqlanadi.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import json
import os
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .secure import Crypto, redact_pii

SCHEMA = """
CREATE TABLE IF NOT EXISTS contacts(
  id INTEGER PRIMARY KEY, channel TEXT NOT NULL, ext_id TEXT NOT NULL, name TEXT, phone_enc TEXT,
  lang TEXT, script TEXT, consent REAL, created REAL, strikes INTEGER DEFAULT 0, strike_ts REAL, blocked_until REAL,
  UNIQUE(channel, ext_id));
CREATE TABLE IF NOT EXISTS conv(
  id INTEGER PRIMARY KEY, contact_id INTEGER NOT NULL, state TEXT DEFAULT 'NEW', slots TEXT DEFAULT '{}',
  fatigue REAL DEFAULT 0, questions INTEGER DEFAULT 0, unclear INTEGER DEFAULT 0, price_asks INTEGER DEFAULT 0,
  status TEXT DEFAULT 'active', route TEXT DEFAULT 'sales', human_mode INTEGER DEFAULT 0, score INTEGER, tier TEXT,
  tags TEXT DEFAULT '[]', manager_id INTEGER, manager_name TEXT, last_user_ts REAL, last_bot_ts REAL,
  reported_ts REAL, reminder_stage INTEGER DEFAULT 0, rating INTEGER, report_msg_id INTEGER,
  demo_time TEXT, insight_given INTEGER DEFAULT 0, progress_bucket INTEGER DEFAULT 0, last_hash TEXT,
  repeats INTEGER DEFAULT 0, pdf_sent INTEGER DEFAULT 0, created REAL, ab_variant TEXT, has_data INTEGER DEFAULT 0,
  lead_status TEXT DEFAULT 'pending', claimed_ts REAL, done_ts REAL, card_stage TEXT);
CREATE TABLE IF NOT EXISTS messages(
  id INTEGER PRIMARY KEY, conv_id INTEGER NOT NULL, role TEXT NOT NULL, text TEXT NOT NULL, ts REAL);
CREATE INDEX IF NOT EXISTS ix_msg_conv ON messages(conv_id, id);
CREATE TABLE IF NOT EXISTS outbox(
  id INTEGER PRIMARY KEY, ts REAL, event TEXT, payload TEXT, attempts INTEGER DEFAULT 0, next_try REAL,
  done INTEGER DEFAULT 0, last_error TEXT, sink TEXT DEFAULT 'webhook', conv_id INTEGER);
CREATE TABLE IF NOT EXISTS outcomes(
  id INTEGER PRIMARY KEY, conv_id INTEGER, result TEXT, reason TEXT, amount REAL, ts REAL);
CREATE TABLE IF NOT EXISTS audit_log(
  id INTEGER PRIMARY KEY, ts REAL, actor TEXT, action TEXT, obj TEXT, detail TEXT, h TEXT);
CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE IF NOT EXISTS usage(day TEXT PRIMARY KEY, tin INTEGER DEFAULT 0, tout INTEGER DEFAULT 0, calls INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS bito_sync(
  conv_id INTEGER PRIMARY KEY, customer_id TEXT, order_id TEXT, existing INTEGER DEFAULT 0, done TEXT DEFAULT '[]');
CREATE TABLE IF NOT EXISTS service(
  id INTEGER PRIMARY KEY, conv_id INTEGER NOT NULL, asked_ts REAL, contacted_ts REAL, staff_id INTEGER, staff_name TEXT,
  rating INTEGER, reason TEXT, rated_ts REAL, report_msgs TEXT DEFAULT '[]');
CREATE TABLE IF NOT EXISTS support_cards(
  conv_id INTEGER NOT NULL, chat_id INTEGER NOT NULL, message_id INTEGER NOT NULL, ts REAL, PRIMARY KEY(conv_id, chat_id));
CREATE TABLE IF NOT EXISTS kb_gaps(
  id INTEGER PRIMARY KEY, h TEXT UNIQUE NOT NULL, q_enc TEXT, lang TEXT, src TEXT, n INTEGER DEFAULT 1,
  first_ts REAL, last_ts REAL, status TEXT DEFAULT 'open');
CREATE TABLE IF NOT EXISTS chats(
  chat_id INTEGER PRIMARY KEY, type TEXT, title TEXT, active INTEGER DEFAULT 1, ts REAL);
CREATE TABLE IF NOT EXISTS kb_learned(
  id INTEGER PRIMARY KEY, q_enc TEXT, a_enc TEXT, lang TEXT, ts REAL, by_user TEXT, gap_id INTEGER);
"""

MIGRATIONS = {
    "contacts": [("strikes", "INTEGER DEFAULT 0"), ("strike_ts", "REAL"), ("blocked_until", "REAL"), ("username", "TEXT")],
    "conv": [("ab_variant", "TEXT"), ("has_data", "INTEGER DEFAULT 0"), ("lead_status", "TEXT DEFAULT 'pending'"),
             ("claimed_ts", "REAL"), ("done_ts", "REAL"), ("card_stage", "TEXT"),
             ("handoff_ts", "REAL"), ("contacted_ts", "REAL"), ("contacted_by", "TEXT"), ("svc_rating", "INTEGER")],
    "audit_log": [("h", "TEXT")],
    "outbox": [("sink", "TEXT DEFAULT 'webhook'"), ("conv_id", "INTEGER")],
}

CONV_COLS = {"state", "slots", "fatigue", "questions", "unclear", "price_asks", "status", "route", "human_mode", "score",
             "tier", "tags", "manager_id", "manager_name", "last_user_ts", "last_bot_ts", "reported_ts", "reminder_stage",
             "rating", "report_msg_id", "demo_time", "insight_given", "progress_bucket", "last_hash", "repeats",
             "pdf_sent", "ab_variant", "has_data", "lead_status", "claimed_ts", "done_ts", "card_stage",
             "handoff_ts", "contacted_ts", "contacted_by", "svc_rating"}
CONTACT_COLS = {"name", "phone", "lang", "script", "consent", "strikes", "strike_ts", "blocked_until", "username"}
LIST_SLOTS = {"pains", "quotes", "manager_notes"}
CARRY_SLOTS = ("name", "city", "sector", "business_name", "branches", "employees", "warehouses", "current_system", "cash_register", "products")
MAX_MSG = 8000

# UPDATE so'rovlari OLDINDAN qurilgan (ustun nomlari faqat shu ichki oq ro'yxatdan); noma'lum ustun = KeyError/ValueError.
# Ustun nomini SQL'da parametrlab bo'lmaydi, shuning uchun nomlar kodda qat'iy, qiymatlar esa har doim "?" orqali.
_UPD_CONV = {c: "UPDATE conv SET %s=? WHERE id=?" % c for c in sorted(CONV_COLS)}  # nosec B608
_UPD_CONTACT = {c: "UPDATE contacts SET %s=? WHERE id=?" % c  # nosec B608
                for c in ("name", "phone_enc", "lang", "script", "consent", "strikes", "strike_ts", "blocked_until", "username")}
_UPD_BITO = {c: "UPDATE bito_sync SET %s=? WHERE conv_id=?" % c for c in ("customer_id", "order_id", "existing")}  # nosec B608


class Store:
    def __init__(self, path: str, enc_key: str = ""):
        self.path = path
        if path != ":memory:":
            Path(path).parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            old = os.umask(0o077)                       # yangi fayllar faqat egasiga
            try:
                self.db = sqlite3.connect(path, check_same_thread=False)
            finally:
                os.umask(old)
            try:
                os.chmod(path, 0o600)
                os.chmod(str(Path(path).parent), 0o700)
            except OSError:
                pass
        else:
            self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.RLock()
        self.crypto = Crypto(enc_key)
        self.on_message = None          # Cora Hub: har yangi xabar haqida xabar beriladi (bot.py o'rnatadi)
        self._audit_key = hashlib.sha256(b"cora-audit-v1" + (self.crypto.primary or b"")).digest()
        with self.lock:
            self.db.execute("PRAGMA secure_delete=ON")
            self.db.executescript(SCHEMA)
            for table, cols in MIGRATIONS.items():     # eski bazalar uchun
                have = {r[1] for r in self.db.execute(f"PRAGMA table_info({table})")}
                for col, decl in cols:
                    if col not in have:
                        self.db.execute(f"ALTER TABLE {table} ADD COLUMN {col} {decl}")
            # eski lidlar (holat ustunlari paydo bo'lishidan oldin): olingan lid "olingan", rad etilgan lid "rad etilgan" deb belgilanadi (idempotent)
            self.db.execute("UPDATE conv SET claimed_ts=COALESCE(reported_ts, created) WHERE manager_id IS NOT NULL AND claimed_ts IS NULL")
            self.db.execute("UPDATE conv SET lead_status='rejected' WHERE status='rejected' AND COALESCE(lead_status,'pending')='pending'")
            self.db.commit()

    # -- util ---------------------------------------------------------------
    def _q(self, sql: str, args: tuple = ()) -> List[sqlite3.Row]:
        with self.lock:
            cur = self.db.execute(sql, args)
            self.db.commit()
            return cur.fetchall()

    def _dec(self, s: Optional[str]) -> str:
        v = self.crypto.dec(s)
        return "[o'qib bo'lmadi]" if v is None and s else (v or "")

    # -- audit-log (HMAC zanjiri) -----------------------------------------
    def _chain(self, prev: str, ts: float, actor: str, action: str, obj: str, detail: str) -> str:
        msg = "|".join([prev or "", f"{ts:.6f}", actor, action, obj, detail]).encode()
        return hmac.new(self._audit_key, msg, hashlib.sha256).hexdigest()

    def log(self, actor: str, action: str, obj: str = "", detail: Any = None) -> None:
        d = ""
        if detail is not None:
            d = redact_pii(json.dumps(detail, ensure_ascii=False, default=str))[:600]
        actor, action, obj = str(actor)[:80], str(action)[:80], redact_pii(obj)[:120]
        with self.lock:
            prev = self.db.execute("SELECT h FROM audit_log WHERE h IS NOT NULL ORDER BY id DESC LIMIT 1").fetchone()
            ts = time.time()
            h = self._chain(prev["h"] if prev else "", ts, actor, action, obj, d)
            self.db.execute("INSERT INTO audit_log(ts,actor,action,obj,detail,h) VALUES(?,?,?,?,?,?)", (ts, actor, action, obj, d, h))
            self.db.commit()

    def verify_audit(self) -> Tuple[bool, Optional[int]]:
        """(ok, birinchi buzilgan qator id). Qator o'zgartirilgan yoki o'chirilgan bo'lsa ok=False."""
        prev = ""
        with self.lock:
            rows = self.db.execute("SELECT id,ts,actor,action,obj,detail,h FROM audit_log WHERE h IS NOT NULL ORDER BY id").fetchall()
        for r in rows:
            if self._chain(prev, r["ts"], r["actor"], r["action"], r["obj"], r["detail"] or "") != r["h"]:
                return False, r["id"]
            prev = r["h"]
        return True, None

    # -- contacts / conv ----------------------------------------------------
    def get_or_create(self, channel: str, ext_id: str, name: Optional[str] = None,
                      lang: Optional[str] = None) -> Dict[str, Any]:
        rows = self._q("SELECT * FROM contacts WHERE channel=? AND ext_id=?", (channel, ext_id))
        if rows:
            c = dict(rows[0])
        else:
            self._q("INSERT INTO contacts(channel,ext_id,name,lang,consent,created) VALUES(?,?,?,?,?,?)",
                    (channel, ext_id, self.crypto.enc(name), lang, time.time(), time.time()))
            c = dict(self._q("SELECT * FROM contacts WHERE channel=? AND ext_id=?", (channel, ext_id))[0])
            self.log("system", "contact_created", f"{channel}")
        crow = self._q("SELECT * FROM conv WHERE contact_id=? ORDER BY id DESC LIMIT 1", (c["id"],))
        if crow:
            cv = dict(crow[0])
        else:
            self._q("INSERT INTO conv(contact_id,created,last_user_ts) VALUES(?,?,?)", (c["id"], time.time(), time.time()))
            cv = dict(self._q("SELECT * FROM conv WHERE contact_id=? ORDER BY id DESC LIMIT 1", (c["id"],))[0])
        return {"contact": self._hydrate_contact(c), "conv": self._hydrate_conv(cv)}

    def _hydrate_contact(self, c: Dict[str, Any]) -> Dict[str, Any]:
        c = dict(c)
        c["phone"] = self.crypto.dec(c.pop("phone_enc", None))
        c["name"] = self.crypto.dec(c.get("name")) if c.get("name") else c.get("name")
        c["username"] = self.crypto.dec(c.get("username")) if c.get("username") else None
        return c

    def _hydrate_conv(self, cv: Dict[str, Any]) -> Dict[str, Any]:
        cv = dict(cv)
        raw = self.crypto.dec(cv.get("slots") or "{}")
        try:
            cv["slots"] = json.loads(raw) if raw else {}
        except ValueError:
            cv["slots"] = {}
        cv["tags"] = json.loads(cv.get("tags") or "[]")
        return cv

    def conv(self, conv_id: Optional[int]) -> Optional[Dict[str, Any]]:
        if conv_id is None:
            return None
        r = self._q("SELECT * FROM conv WHERE id=?", (conv_id,))
        return self._hydrate_conv(dict(r[0])) if r else None

    def latest_conv(self, contact_id: int) -> Optional[Dict[str, Any]]:
        r = self._q("SELECT * FROM conv WHERE contact_id=? ORDER BY id DESC LIMIT 1", (contact_id,))
        return self._hydrate_conv(dict(r[0])) if r else None

    def new_conv(self, contact_id: int) -> Dict[str, Any]:
        """Yangi suhbat (mijoz /start bilan qayta boshlaganda). Kontakt ma'lumoti (ism, telefon) saqlanadi; QAYTGAN mijozning doimiy profili
        (ism, shahar, soha, hajm, hisob tizimi) yangi suhbatga ko'chadi — bot uni tanib, bu savollarni qayta bermaydi.
        has_data qo'yilmaydi: jimlik taymeri eski ma'lumot bilan "yangi lid" kartasini yubormasligi uchun."""
        prev = self.latest_conv(contact_id)
        self._q("INSERT INTO conv(contact_id,created,last_user_ts) VALUES(?,?,?)", (contact_id, time.time(), time.time()))
        cv = self.latest_conv(contact_id)
        if prev and cv:
            keep = {k: prev["slots"][k] for k in CARRY_SLOTS if prev["slots"].get(k) not in (None, "", [], {})}
            if keep or prev.get("reported_ts"):
                keep["_prev_conv"] = prev["id"]
                self.update_conv(cv["id"], slots=keep)
                cv = self.latest_conv(contact_id)
        return cv

    def unreported_closed(self) -> List[Dict[str, Any]]:
        """Yakunlangan yoki operatorga o'tgan, lekin menejerga HISOBOT YUBORILMAGAN suhbatlar (menejer ulanmagan paytda qolganlar)."""
        rows = self._q("SELECT v.* FROM conv v JOIN contacts c ON c.id=v.contact_id WHERE v.reported_ts IS NULL AND v.route != 'other' AND v.has_data=1 "
                       "AND v.status IN ('ready','handed_off') AND COALESCE(c.phone_enc,'') != '' ORDER BY v.id")
        return [self._hydrate_conv(dict(r)) for r in rows]

    def stale_handoffs(self, quiet_before: float, recent_after: float) -> List[Dict[str, Any]]:
        """Operatorga o'tgan suhbatlar, unda MIJOZ operatordan keyin yozgan (last_user_ts > last_bot_ts), lekin quiet_before dan beri
        HECH KIM javob bermagan (menejer 'Olaman'/'Suhbatga kirish'/reply qilmagan: manager_id yo'q). Eski (recent_after dan oldingi) suhbatlar kirmaydi."""
        rows = self._q("SELECT * FROM conv WHERE status='handed_off' AND human_mode=1 AND manager_id IS NULL "
                       "AND COALESCE(last_user_ts,0) > COALESCE(last_bot_ts,0) AND last_user_ts < ? AND last_user_ts > ?",
                       (quiet_before, recent_after))
        return [self._hydrate_conv(dict(r)) for r in rows]

    def pending_leads(self, limit: int = 15) -> List[Dict[str, Any]]:
        rows = self._q("SELECT * FROM conv WHERE reported_ts IS NOT NULL AND lead_status='pending' AND route != 'other' "
                       "ORDER BY reported_ts DESC LIMIT ?", (limit,))
        return [self._hydrate_conv(dict(r)) for r in rows]

    def contact(self, contact_id: int) -> Optional[Dict[str, Any]]:
        r = self._q("SELECT * FROM contacts WHERE id=?", (contact_id,))
        return self._hydrate_contact(dict(r[0])) if r else None

    def contact_by_conv(self, conv_id: int) -> Optional[Dict[str, Any]]:
        r = self._q("SELECT c.* FROM contacts c JOIN conv v ON v.contact_id=c.id WHERE v.id=?", (conv_id,))
        return self._hydrate_contact(dict(r[0])) if r else None

    def update_conv(self, conv_id: int, **fields: Any) -> None:
        if not fields:
            return
        bad = set(fields) - CONV_COLS
        if bad:
            raise ValueError(f"ruxsat etilmagan ustun: {sorted(bad)}")
        if "slots" in fields:
            s = fields["slots"] if isinstance(fields["slots"], str) else json.dumps(fields["slots"], ensure_ascii=False)
            fields["slots"] = self.crypto.enc(s)
        if "tags" in fields and not isinstance(fields["tags"], str):
            fields["tags"] = json.dumps(fields["tags"], ensure_ascii=False)
        with self.lock:
            for k, v in fields.items():
                self.db.execute(_UPD_CONV[k], (v, conv_id))
            self.db.commit()

    def update_contact(self, contact_id: int, **fields: Any) -> None:
        bad = set(fields) - CONTACT_COLS
        if bad:
            raise ValueError(f"ruxsat etilmagan ustun: {sorted(bad)}")
        if "phone" in fields:
            fields["phone_enc"] = self.crypto.enc(fields.pop("phone"))
        if "name" in fields:
            fields["name"] = self.crypto.enc(fields["name"])
        if "username" in fields:                     # Telegram @username ham shaxsiy ma'lumot: shifrlanadi
            fields["username"] = self.crypto.enc(fields["username"])
        if not fields:
            return
        with self.lock:
            for k, v in fields.items():
                self.db.execute(_UPD_CONTACT[k], (v, contact_id))
            self.db.commit()

    def merge_slots(self, conv_id: int, patch: Dict[str, Any]) -> Dict[str, Any]:
        cv = self.conv(conv_id)
        slots = cv["slots"]
        real = False
        for k, v in patch.items():
            if v is None or v == "" or v == []:
                continue
            if not str(k).startswith("_"):
                real = True
            if k in LIST_SLOTS:
                cur = slots.get(k, [])
                for item in (v if isinstance(v, list) else [v]):
                    if item not in cur:
                        cur.append(item)
                slots[k] = cur[-12:] if k in ("quotes", "manager_notes") else cur
            else:
                slots[k] = v
        self.update_conv(conv_id, slots=slots, **({"has_data": 1} if real else {}))
        return slots

    # -- messages -----------------------------------------------------------
    def add_message(self, conv_id: int, role: str, text: str, file: Optional[str] = None, author: Optional[str] = None) -> None:
        """file: Cora Hub'dagi rasm/ovoz/fayl kaliti (Hub suhbatda shu xabar bilan ko'rsatadi); author: xodim xabarini kim yozgani."""
        ts = time.time()
        self._q("INSERT INTO messages(conv_id,role,text,ts) VALUES(?,?,?,?)",
                (conv_id, role, self.crypto.enc((text or "")[:MAX_MSG]) or "", ts))
        if self.on_message:
            try:
                self.on_message(conv_id, role, (text or "")[:MAX_MSG], ts, file, author)
            except Exception:  # noqa: BLE001 — tashqi tizim xatosi suhbatni buzmasin
                pass

    def transcript(self, conv_id: int, limit: int = 80) -> List[Dict[str, Any]]:
        """Suhbat matni vaqti bilan (Cora Hub uchun)."""
        rows = self._q("SELECT role,text,ts FROM messages WHERE conv_id=? ORDER BY id DESC LIMIT ?", (conv_id, limit))
        return [{"role": r["role"], "text": self._dec(r["text"]), "ts": r["ts"]} for r in reversed(rows)]

    def history(self, conv_id: int, limit: int = 30) -> List[Dict[str, str]]:
        rows = self._q("SELECT role,text FROM messages WHERE conv_id=? ORDER BY id DESC LIMIT ?", (conv_id, limit))
        return [{"role": r["role"], "text": self._dec(r["text"])} for r in reversed(rows)]

    def user_texts(self, conv_id: int) -> List[str]:
        return [self._dec(r["text"]) for r in self._q("SELECT text FROM messages WHERE conv_id=? AND role='user'", (conv_id,))]

    def user_messages_today(self, contact_id: int) -> int:
        start = dt.datetime.combine(dt.date.today(), dt.time.min).timestamp()
        return self._q("SELECT count(*) n FROM messages m JOIN conv v ON v.id=m.conv_id "
                       "WHERE v.contact_id=? AND m.role='user' AND m.ts>=?", (contact_id, start))[0]["n"]

    # -- queries for jobs ---------------------------------------------------
    def silent_unreported(self, older_than: float) -> List[Dict[str, Any]]:
        rows = self._q("SELECT v.* FROM conv v JOIN contacts c ON c.id=v.contact_id WHERE v.status='active' AND v.reported_ts IS NULL AND v.human_mode=0 "
                       "AND v.last_user_ts < ? AND v.has_data=1 AND COALESCE(c.phone_enc,'') != ''", (time.time() - older_than,))
        return [self._hydrate_conv(dict(r)) for r in rows]

    def needing_reminder(self, stage: int, older_than: float) -> List[Dict[str, Any]]:
        rows = self._q("SELECT * FROM conv WHERE status IN ('active','reported') AND reminder_stage=? AND human_mode=0 "
                       "AND last_bot_ts IS NOT NULL AND last_user_ts < last_bot_ts AND last_bot_ts < ? "
                       "AND demo_time IS NULL", (stage, time.time() - older_than))
        return [self._hydrate_conv(dict(r)) for r in rows]

    def digest(self, since: float) -> List[Dict[str, Any]]:
        rows = self._q("SELECT v.*, c.channel, c.lang FROM conv v JOIN contacts c ON c.id=v.contact_id "
                       "WHERE v.reported_ts >= ?", (since,))
        return [dict(self._hydrate_conv(dict(r)), channel=r["channel"], lang=r["lang"]) for r in rows]

    def unclaimed_reported(self, since: float) -> List[Dict[str, Any]]:
        rows = self._q("SELECT * FROM conv WHERE reported_ts >= ? AND manager_id IS NULL AND status='reported'", (since,))
        return [self._hydrate_conv(dict(r)) for r in rows]

    # -- Support guruhidagi kartalar: har suhbat uchun guruhda ham BITTA karta (joyida yangilanadi)
    def support_card(self, conv_id: int, chat_id: int) -> Optional[int]:
        r = self._q("SELECT message_id FROM support_cards WHERE conv_id=? AND chat_id=?", (conv_id, chat_id))
        return int(r[0]["message_id"]) if r else None

    def set_support_card(self, conv_id: int, chat_id: int, message_id: int) -> None:
        self._q("INSERT OR REPLACE INTO support_cards(conv_id,chat_id,message_id,ts) VALUES(?,?,?,?)", (conv_id, chat_id, message_id, time.time()))

    def support_card_conv(self, chat_id: int, message_id: int) -> Optional[int]:
        r = self._q("SELECT conv_id FROM support_cards WHERE chat_id=? AND message_id=?", (chat_id, message_id))
        return int(r[0]["conv_id"]) if r else None

    # -- Operator xizmati: bog'lanish + mijoz bahosi (+ sabab, shifrlangan)
    def add_service(self, conv_id: int, asked_ts: Optional[float], staff_id: int, staff_name: str) -> int:
        with self.lock:
            cur = self.db.execute("INSERT INTO service(conv_id,asked_ts,contacted_ts,staff_id,staff_name) VALUES(?,?,?,?,?)",
                                  (conv_id, asked_ts, time.time(), staff_id, staff_name))
            self.db.commit()
            return int(cur.lastrowid)

    def service(self, sid: int) -> Optional[Dict[str, Any]]:
        r = self._q("SELECT * FROM service WHERE id=?", (sid,))
        if not r:
            return None
        d = dict(r[0])
        d["reason"] = self.crypto.dec(d.get("reason")) if d.get("reason") else None
        try:
            d["report_msgs"] = json.loads(d.get("report_msgs") or "[]")
        except ValueError:
            d["report_msgs"] = []
        return d

    def rate_service(self, sid: int, rating: int) -> None:
        self._q("UPDATE service SET rating=?, rated_ts=? WHERE id=?", (int(rating), time.time(), sid))

    def set_service_reason(self, sid: int, reason: str) -> None:
        self._q("UPDATE service SET reason=? WHERE id=?", (self.crypto.enc(reason), sid))

    def set_service_msgs(self, sid: int, msgs: List[List[int]]) -> None:
        self._q("UPDATE service SET report_msgs=? WHERE id=?", (json.dumps(msgs), sid))

    def services_since(self, since: float) -> List[Dict[str, Any]]:
        return [dict(r) for r in self._q("SELECT id, conv_id, asked_ts, contacted_ts, staff_id, staff_name, rating FROM service WHERE contacted_ts >= ?", (since,))]

    def last_service(self, conv_id: int) -> Optional[Dict[str, Any]]:
        r = self._q("SELECT * FROM service WHERE conv_id=? ORDER BY id DESC LIMIT 1", (conv_id,))
        return dict(r[0]) if r else None

    def recent_convs(self, contact_id: int, limit: int = 3) -> List[Dict[str, Any]]:
        return [self._hydrate_conv(dict(r)) for r in self._q("SELECT * FROM conv WHERE contact_id=? ORDER BY id DESC LIMIT ?", (contact_id, limit))]

    def move_support_cards(self, old_chat: int, new_chat: int) -> None:
        self._q("UPDATE support_cards SET chat_id=? WHERE chat_id=?", (new_chat, old_chat))

    def conv_by_report_msg(self, msg_id: int) -> Optional[Dict[str, Any]]:
        r = self._q("SELECT * FROM conv WHERE report_msg_id=?", (msg_id,))
        return self._hydrate_conv(dict(r[0])) if r else None

    def all_slots(self, since: float = 0.0, reported_only: bool = False) -> List[Dict[str, Any]]:
        sql = ("SELECT slots FROM conv WHERE created >= ? AND reported_ts IS NOT NULL" if reported_only
               else "SELECT slots FROM conv WHERE created >= ?")
        out = []
        for r in self._q(sql, (since,)):
            try:
                out.append(json.loads(self.crypto.dec(r["slots"] or "{}") or "{}"))
            except ValueError:
                pass
        return out

    # -- bloklash (suiiste'mol) ---------------------------------------------
    def add_strike(self, contact_id: int, n: int = 1, limit: int = 5, block_hours: int = 24) -> bool:
        """Qoidabuzarlik hisobi. limit ga yetsa block_hours soatga bloklaydi. True = endi bloklangan."""
        with self.lock:
            r = self.db.execute("SELECT strikes, strike_ts FROM contacts WHERE id=?", (contact_id,)).fetchone()
            if not r:
                return False
            now = time.time()
            strikes = 0 if (r["strike_ts"] and now - r["strike_ts"] > 3600) else (r["strikes"] or 0)
            strikes += n
            blocked_until = None
            if strikes >= limit:
                blocked_until, strikes = now + block_hours * 3600, 0
            self.db.execute("UPDATE contacts SET strikes=?, strike_ts=?, blocked_until=COALESCE(?, blocked_until) WHERE id=?",
                            (strikes, now, blocked_until, contact_id))
            self.db.commit()
        if blocked_until:
            self.log("system", "contact_blocked", f"contact:{contact_id}", {"hours": block_hours})
        return blocked_until is not None

    # -- bot a'zo bo'lgan guruh va kanallar (ommaviy e'lon uchun) ----------------------------------------------
    def chat_seen(self, chat_id: int, ctype: str, title: str = "") -> None:
        self._q("INSERT INTO chats(chat_id,type,title,active,ts) VALUES(?,?,?,1,?) ON CONFLICT(chat_id) DO UPDATE SET "
                "type=excluded.type, title=excluded.title, active=1, ts=excluded.ts", (chat_id, (ctype or "")[:12], (title or "")[:80], time.time()))

    def chat_gone(self, chat_id: int) -> None:
        self._q("UPDATE chats SET active=0 WHERE chat_id=?", (chat_id,))

    def chat_targets(self) -> List[Tuple[int, str]]:
        return [(int(r["chat_id"]), r["type"]) for r in self._q("SELECT chat_id, type FROM chats WHERE active=1")]

    def broadcast_targets(self) -> List[str]:
        """Ommaviy xabar uchun: Telegram mijozlari (botga o'zi yozgan), bloklanmagan; /delete qilganlar bazada yo'q."""
        rows = self._q("SELECT ext_id FROM contacts WHERE channel='telegram' AND (blocked_until IS NULL OR blocked_until < ?)", (time.time(),))
        return [r["ext_id"] for r in rows if str(r["ext_id"]).lstrip("-").isdigit()]

    def is_blocked(self, contact_id: int) -> bool:
        r = self._q("SELECT blocked_until FROM contacts WHERE id=?", (contact_id,))
        return bool(r and r[0]["blocked_until"] and r[0]["blocked_until"] > time.time())

    def unblock(self, contact_id: int) -> None:
        self._q("UPDATE contacts SET strikes=0, blocked_until=NULL WHERE id=?", (contact_id,))
        self.log("admin", "contact_unblocked", f"contact:{contact_id}")

    # -- sarf hisobi / kv ---------------------------------------------------
    def add_usage(self, tin: int, tout: int) -> None:
        day = dt.date.today().isoformat()
        self._q("INSERT INTO usage(day,tin,tout,calls) VALUES(?,?,?,1) ON CONFLICT(day) DO UPDATE SET "
                "tin=tin+excluded.tin, tout=tout+excluded.tout, calls=calls+1", (day, int(tin or 0), int(tout or 0)))

    def usage_today(self) -> Dict[str, int]:
        r = self._q("SELECT tin,tout,calls FROM usage WHERE day=?", (dt.date.today().isoformat(),))
        return dict(r[0]) if r else {"tin": 0, "tout": 0, "calls": 0}

    def kv_get(self, k: str, default: Optional[str] = None) -> Optional[str]:
        r = self._q("SELECT v FROM kv WHERE k=?", (k,))
        return r[0]["v"] if r else default

    def kv_set(self, k: str, v: str) -> None:
        self._q("INSERT INTO kv(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, v))

    # -- bilim bazasi: javobsiz savollar (o'rganish ro'yxati) va menejer o'rgatgan javoblar -----------------------
    # Savol matni shaxssiz: telefon/token yashirilgan (redact_pii), diskda shifrlangan; kimdan kelgani saqlanmaydi.
    def gap_add(self, text: str, key: str, lang: str, src: str) -> int:
        now = time.time()
        q = redact_pii(text or "")[:300]
        with self.lock:
            r = self.db.execute("SELECT id FROM kb_gaps WHERE h=?", (key,)).fetchone()
            if r:
                self.db.execute("UPDATE kb_gaps SET n=n+1, last_ts=? WHERE id=?", (now, r["id"]))
                self.db.commit()
                return int(r["id"])
            cur = self.db.execute("INSERT INTO kb_gaps(h,q_enc,lang,src,n,first_ts,last_ts,status) VALUES(?,?,?,?,1,?,?,'open')",
                                  (key, self.crypto.enc(q) or "", (lang or "")[:4], (src or "")[:12], now, now))
            self.db.commit()
            return int(cur.lastrowid)

    def _gap_row(self, r: sqlite3.Row) -> Dict[str, Any]:
        return {"id": r["id"], "q": self._dec(r["q_enc"]), "lang": r["lang"], "src": r["src"], "n": r["n"],
                "first_ts": r["first_ts"], "last_ts": r["last_ts"], "status": r["status"]}

    def gaps_open(self, limit: int = 10) -> List[Dict[str, Any]]:
        return [self._gap_row(r) for r in self._q("SELECT * FROM kb_gaps WHERE status='open' ORDER BY n DESC, last_ts DESC LIMIT ?", (limit,))]

    def gaps_open_count(self) -> int:
        return int(self._q("SELECT count(*) n FROM kb_gaps WHERE status='open'")[0]["n"])

    def gap(self, gid: int) -> Optional[Dict[str, Any]]:
        r = self._q("SELECT * FROM kb_gaps WHERE id=?", (gid,))
        return self._gap_row(r[0]) if r else None

    def gap_set_status(self, gid: int, status: str) -> None:
        if status not in ("open", "answered", "ignored"):
            raise ValueError("gap status")
        self._q("UPDATE kb_gaps SET status=? WHERE id=?", (status, gid))

    def learned_add(self, q: str, a: str, lang: str, by_user: str, gap_id: Optional[int] = None) -> int:
        with self.lock:
            cur = self.db.execute("INSERT INTO kb_learned(q_enc,a_enc,lang,ts,by_user,gap_id) VALUES(?,?,?,?,?,?)",
                                  (self.crypto.enc((q or "")[:300]) or "", self.crypto.enc((a or "")[:1500]) or "", (lang or "")[:4],
                                   time.time(), str(by_user)[:40], gap_id))
            self.db.commit()
            return int(cur.lastrowid)

    def learned_all(self) -> List[Dict[str, Any]]:
        return [{"id": r["id"], "q": self._dec(r["q_enc"]), "a": self._dec(r["a_enc"]), "lang": r["lang"], "ts": r["ts"]}
                for r in self._q("SELECT * FROM kb_learned ORDER BY id")]

    def learned_del(self, lid: int) -> bool:
        with self.lock:
            cur = self.db.execute("DELETE FROM kb_learned WHERE id=?", (lid,))
            self.db.commit()
            return cur.rowcount > 0

    # -- outbox (CRM/BITO/webhook yuborish navbati; yo'qolmaydi, shifrlangan) --
    def enqueue(self, event: str, payload: Dict[str, Any], sink: str = "webhook", conv_id: Optional[int] = None) -> int:
        body = self.crypto.enc(json.dumps(payload, ensure_ascii=False, default=str))
        with self.lock:
            cur = self.db.execute("INSERT INTO outbox(ts,event,payload,next_try,sink,conv_id) VALUES(?,?,?,?,?,?)",
                                  (time.time(), event, body, time.time(), sink, conv_id))
            self.db.commit()
            return cur.lastrowid

    def due_outbox(self, limit: int = 20, sink: Optional[str] = None) -> List[Dict[str, Any]]:
        if sink:
            rows = self._q("SELECT * FROM outbox WHERE done=0 AND next_try<=? AND sink=? ORDER BY id LIMIT ?", (time.time(), sink, limit))
        else:
            rows = self._q("SELECT * FROM outbox WHERE done=0 AND next_try<=? ORDER BY id LIMIT ?", (time.time(), limit))
        out = []
        for r in rows:
            try:
                payload = json.loads(self.crypto.dec(r["payload"]) or "{}")
            except ValueError:
                payload = {}
            out.append(dict(r, payload=payload))
        return out

    def outbox_result(self, oid: int, ok: bool, error: str = "", dead: bool = False) -> None:
        """ok=True — yuborildi. dead=True — qayta urinish befoyda (masalan, autentifikatsiya/validatsiya xatosi)."""
        if ok:
            self._q("UPDATE outbox SET done=1, last_error=NULL WHERE id=?", (oid,))
            return
        row = self._q("SELECT attempts FROM outbox WHERE id=?", (oid,))[0]
        n = row["attempts"] + 1
        delay = min(3600, 30 * 2 ** n)
        self._q("UPDATE outbox SET attempts=?, next_try=?, last_error=?, done=? WHERE id=?",
                (n, time.time() + delay, redact_pii(error)[:300], 2 if (n >= 8 or dead) else 0, oid))

    # -- BITO sinxronizatsiya holati (takroriy yozuv bo'lmasligi uchun) ----------
    def bito_get(self, conv_id: int) -> Dict[str, Any]:
        r = self._q("SELECT * FROM bito_sync WHERE conv_id=?", (conv_id,))
        if not r:
            return {"conv_id": conv_id, "customer_id": None, "order_id": None, "existing": 0, "done": []}
        d = dict(r[0])
        d["done"] = json.loads(d.get("done") or "[]")
        return d

    def bito_set(self, conv_id: int, **fields: Any) -> None:
        allowed = {"customer_id", "order_id", "existing"}
        if set(fields) - allowed:
            raise ValueError("ruxsat etilmagan ustun")
        self._q("INSERT OR IGNORE INTO bito_sync(conv_id) VALUES(?)", (conv_id,))
        for k, v in fields.items():
            self._q(_UPD_BITO[k], (v, conv_id))

    def bito_mark(self, conv_id: int, key: str) -> None:
        d = self.bito_get(conv_id)
        self._q("INSERT OR IGNORE INTO bito_sync(conv_id) VALUES(?)", (conv_id,))
        if key not in d["done"]:
            self._q("UPDATE bito_sync SET done=? WHERE conv_id=?", (json.dumps(d["done"] + [key]), conv_id))

    # -- migratsiya / saqlash muddati / o'chirish ---------------------------
    def encrypt_existing(self) -> int:
        """Kalit qo'shilgandan keyin eski ochiq matnli yozuvlarni shifrlaydi (idempotent)."""
        if not self.crypto.enabled:
            return 0
        n = 0
        pairs = (
            ("SELECT id, text v FROM messages WHERE text IS NOT NULL AND text != '' AND text NOT LIKE 'enc1:%'", "UPDATE messages SET text=? WHERE id=?"),
            ("SELECT id, slots v FROM conv WHERE slots IS NOT NULL AND slots != '' AND slots NOT LIKE 'enc1:%'", "UPDATE conv SET slots=? WHERE id=?"),
            ("SELECT id, name v FROM contacts WHERE name IS NOT NULL AND name != '' AND name NOT LIKE 'enc1:%'", "UPDATE contacts SET name=? WHERE id=?"),
            ("SELECT id, payload v FROM outbox WHERE payload IS NOT NULL AND payload != '' AND payload NOT LIKE 'enc1:%'", "UPDATE outbox SET payload=? WHERE id=?"),
        )
        for select_sql, update_sql in pairs:
            for r in self._q(select_sql):
                self._q(update_sql, (self.crypto.enc(r["v"]), r["id"]))
                n += 1
        if n:
            self.log("system", "encrypted_existing_rows", "", {"rows": n})
        return n

    def purge(self, retention_days: int) -> int:
        """Faolsizligi retention_days dan oshgan suhbatlarni (xabarlari bilan) va eski outbox yozuvlarini o'chiradi."""
        cutoff = time.time() - retention_days * 86400
        ids = [r["id"] for r in self._q("SELECT id FROM conv WHERE COALESCE(last_user_ts, created, 0) < ?", (cutoff,))]
        for cid in ids:
            self._erase_conv(cid)
        self._q("DELETE FROM contacts WHERE id NOT IN (SELECT contact_id FROM conv)")
        self._q("DELETE FROM outbox WHERE done=1 AND ts < ?", (time.time() - 7 * 86400,))
        self._q("DELETE FROM kb_gaps WHERE last_ts < ?", (cutoff,))                 # javobsiz savollar ham muddat o'tgach o'chadi
        if ids:
            self.log("system", "retention_purge", "", {"conversations": len(ids), "days": retention_days})
        return len(ids)

    def _erase_conv(self, cid: int) -> None:
        self._q("DELETE FROM messages WHERE conv_id=?", (cid,))
        self._q("DELETE FROM bito_sync WHERE conv_id=?", (cid,))
        self._q("DELETE FROM outbox WHERE conv_id=?", (cid,))
        self._q("DELETE FROM outcomes WHERE conv_id=?", (cid,))
        self._q("DELETE FROM support_cards WHERE conv_id=?", (cid,))
        self._q("DELETE FROM service WHERE conv_id=?", (cid,))
        self._q("DELETE FROM conv WHERE id=?", (cid,))

    def erase_contact(self, channel: str, ext_id: str) -> None:
        """Mijoz 'ma'lumotlarimni o'chiring' desa (TZ 8): suhbat, xabar, navbat, BITO holati — hammasi."""
        r = self._q("SELECT id FROM contacts WHERE channel=? AND ext_id=?", (channel, ext_id))
        if not r:
            return
        cid = r[0]["id"]
        for v in [x["id"] for x in self._q("SELECT id FROM conv WHERE contact_id=?", (cid,))]:
            self._erase_conv(v)
        self._q("DELETE FROM contacts WHERE id=?", (cid,))
        self.log("client", "erased", channel)
