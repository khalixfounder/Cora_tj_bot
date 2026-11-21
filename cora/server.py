"""Veb-server (aiohttp): Meta webhook + admin panel (TZ 8).

XAVFSIZLIK:
  * standart 127.0.0.1 ga bog'lanadi (internetga TLS-proksi orqali chiqariladi); ADMIN_TOKEN >= 24 belgi bo'lmasa panel O'CHIQ;
  * kirish: forma (token URL'da EMAS) → tasodifiy sessiya ID (cookie'da token yo'q), HttpOnly, SameSite=Strict, Secure (https),
    8 soat umr / 30 daqiqa harakatsizlik; har POST uchun CSRF-token + Origin tekshiruvi;
  * kirish urinishlariga qulf (5 xato → 15 daqiqa), har xato audit-logga yoziladi; IP bo'yicha so'rov limiti;
  * har javobda: CSP, X-Frame-Options, nosniff, no-referrer, no-store, (https bo'lsa) HSTS; Host sarlavhasi tekshiriladi (DNS-rebinding);
  * so'rov hajmi cheklangan (1 MB); xato matnlarida ichki ma'lumot yo'q; barcha chiqish HTML-escape.
Sahifalar: /admin (KPI), /admin/leads, /admin/conv/<id>, /admin/kb (sxema tekshiruvi bilan), /admin/security.
"""
from __future__ import annotations

import asyncio
import html
import hmac
import json
import logging
import re
import secrets
import shutil
import time
from collections import defaultdict, deque
from pathlib import Path
from typing import Any, Deque, Dict, Optional
from urllib.parse import quote, urlparse

from aiohttp import web

from . import kpi
from .filters import RateLimiter
from .knowledge import validate_kb
from .meta import MetaGateway
from .secure import clean_text

log = logging.getLogger("cora.server")
E = html.escape

SESSION_TTL, IDLE_TTL = 8 * 3600, 30 * 60
LOCK_AFTER, LOCK_SECONDS = 5, 900
MIN_TOKEN = 24
TOKEN_RE = re.compile(r"[A-Za-z0-9._~\-]{%d,}" % MIN_TOKEN)

CSS = """body{font:14px/1.5 -apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#f5f7fb;color:#1a2233}
header{background:#0B3D91;color:#fff;padding:12px 20px;display:flex;gap:18px;align-items:center}
header a,header button{color:#cfe0ff;text-decoration:none;background:none;border:0;font:inherit;cursor:pointer;padding:0} header b{font-size:16px}
main{max-width:1100px;margin:20px auto;padding:0 16px}
.card{background:#fff;border-radius:10px;padding:16px;margin-bottom:16px;box-shadow:0 1px 3px #0001}
table{border-collapse:collapse;width:100%} th,td{padding:7px 9px;border-bottom:1px solid #e6eaf2;text-align:left;vertical-align:top}
th{background:#eef3fb} .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.k{font-size:26px;font-weight:700} .muted{color:#6b778c} .A{color:#188038} .B{color:#b06f00} .C{color:#777} .bad{color:#c5221f}
textarea{width:100%;min-height:420px;font:12px/1.4 ui-monospace,monospace} input,select,button{padding:6px 9px;font:inherit}
.btn{background:#0B3D91;color:#fff;border:0;border-radius:6px;cursor:pointer} .msg{padding:6px 10px;margin:4px 0;border-radius:8px;max-width:80%}
.user{background:#eef3fb} .assistant{background:#e8f5e9;margin-left:auto} pre{white-space:pre-wrap;font-size:12px}"""

CSP = "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"


class Sessions:
    def __init__(self):
        self._s: Dict[str, Dict[str, Any]] = {}

    def create(self, ip: str) -> Dict[str, Any]:
        now = time.time()
        self._s = {k: v for k, v in self._s.items() if v["exp"] > now}
        if len(self._s) >= 20:                       # eng eskisini chiqaramiz
            self._s.pop(min(self._s, key=lambda k: self._s[k]["last"]))
        sid = secrets.token_urlsafe(32)
        self._s[sid] = {"sid": sid, "csrf": secrets.token_urlsafe(24), "exp": now + SESSION_TTL, "last": now, "ip": ip}
        return self._s[sid]

    def get(self, sid: Optional[str]) -> Optional[Dict[str, Any]]:
        s = self._s.get(sid or "")
        if not s:
            return None
        now = time.time()
        if s["exp"] < now or now - s["last"] > IDLE_TTL:
            self._s.pop(s["sid"], None)
            return None
        s["last"] = now
        return s

    def destroy(self, sid: Optional[str]) -> None:
        self._s.pop(sid or "", None)


class LoginGuard:
    """IP bo'yicha ketma-ket xato kirishlar: LOCK_AFTER dan keyin LOCK_SECONDS qulf."""

    def __init__(self):
        self._f: Dict[str, Deque[float]] = defaultdict(deque)

    def locked(self, ip: str) -> bool:
        q, now = self._f[ip], time.time()
        while q and now - q[0] > LOCK_SECONDS:
            q.popleft()
        return len(q) >= LOCK_AFTER

    def fail(self, ip: str) -> None:
        self._f[ip].append(time.time())

    def ok(self, ip: str) -> None:
        self._f.pop(ip, None)


def page(title: str, body: str, csrf: str = "") -> web.Response:
    nav = ('<header><b>CORA AI</b><a href="/admin">Dashboard</a><a href="/admin/leads">Lidlar</a>'
           '<a href="/admin/security">Xavfsizlik</a><a href="/admin/kb">Bilim bazasi</a>'
           f'<form method=post action="/admin/logout" style="margin-left:auto"><input type=hidden name=csrf value="{E(csrf)}">'
           '<button>Chiqish</button></form></header>') if csrf else ""
    return web.Response(text=f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
                             f"<title>{E(title)}</title><style>{CSS}</style>{nav}<main>{body}</main>", content_type="text/html")


def build_app(settings, store, kb, cora_bot, meta: Optional[MetaGateway]) -> web.Application:
    sessions, guard = Sessions(), LoginGuard()
    ip_limit = RateLimiter(per_minute=240, min_gap=0)
    base_host = urlparse(settings.public_base_url).netloc.lower() if settings.public_base_url else ""
    https = settings.public_base_url.startswith("https://")
    # token: >=24 belgi VA faqat URL-xavfsiz belgilar (bo'sh joy/izoh matni kabi "token"lar rad etiladi)
    admin_on = bool(TOKEN_RE.fullmatch(settings.admin_token or ""))
    if settings.admin_token and not admin_on:
        log.warning("ADMIN_TOKEN yaroqsiz (>=%d belgi, faqat A-Z a-z 0-9 . _ ~ - bo'lishi kerak) — admin panel O'CHIRILDI", MIN_TOKEN)

    def client_ip(req: web.Request) -> str:
        peer = (req.transport.get_extra_info("peername") or ("?",))[0] if req.transport else "?"
        xff = req.headers.get("X-Forwarded-For", "")
        if settings.trust_proxy and xff and peer in ("127.0.0.1", "::1"):
            return xff.split(",")[-1].strip()[:45]          # proksi qo'shgan oxirgi manzil (soxtalashtirib bo'lmaydi)
        return str(peer)[:45]

    def host_ok(req: web.Request) -> bool:
        """DNS-rebinding himoyasi: faqat o'z domenimiz (PUBLIC_BASE_URL) yoki loopback."""
        h = (req.headers.get("Host") or "").lower()
        if base_host and h == base_host:
            return True
        return (urlparse("//" + h).hostname or "") in ("127.0.0.1", "localhost", "::1")

    def same_origin(req: web.Request) -> bool:
        o = req.headers.get("Origin") or req.headers.get("Referer") or ""
        return bool(o) and urlparse(o).netloc.lower() == (req.headers.get("Host") or "").lower()

    def hdr(resp: web.StreamResponse) -> None:
        resp.headers.update({"Content-Security-Policy": CSP, "X-Frame-Options": "DENY", "X-Content-Type-Options": "nosniff",
                             "Referrer-Policy": "no-referrer", "Cache-Control": "no-store", "Permissions-Policy": "geolocation=(), camera=(), microphone=()"})
        if https:
            resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

    @web.middleware
    async def security_mw(req: web.Request, handler):
        try:
            if not host_ok(req):
                raise web.HTTPBadRequest(text="bad host")
            if not ip_limit.allow(f"{client_ip(req)}:{'meta' if req.path.startswith('/webhook') else 'web'}"):
                raise web.HTTPTooManyRequests(text="slow down")
            resp = await handler(req)
        except web.HTTPException as ex:
            hdr(ex)
            raise
        hdr(resp)
        return resp

    app = web.Application(middlewares=[security_mw], client_max_size=1_000_000)

    # ------------------------------------------------------------- health + Meta
    async def health(_):
        return web.json_response({"ok": True})

    async def meta_verify(req: web.Request):
        q = req.query
        if q.get("hub.mode") == "subscribe" and settings.meta_verify_token and hmac.compare_digest(
                q.get("hub.verify_token", ""), settings.meta_verify_token):
            return web.Response(text=q.get("hub.challenge", "")[:200])
        return web.Response(status=403)

    async def meta_post(req: web.Request):
        if not meta or not meta.enabled:
            return web.Response(status=404)
        raw = await req.read()
        code = await meta.handle_webhook(raw, req.headers.get("X-Hub-Signature-256", ""))
        if code == 403:
            store.log("security", "meta_bad_signature", client_ip(req))
        return web.Response(status=code, text="ok" if code == 200 else "")

    app.router.add_get("/health", health)
    app.router.add_get("/webhook/meta", meta_verify)
    app.router.add_post("/webhook/meta", meta_post)

    # ------------------------------------------------------------- admin auth
    def login_form(msg: str = "") -> web.Response:
        return web.Response(text=(f"<!doctype html><meta charset=utf-8><title>CORA admin</title><style>{CSS}</style>"
                                  f"<main><div class=card style='max-width:380px;margin:80px auto'><h3>CORA AI — admin</h3>"
                                  f"<p class=bad>{E(msg)}</p><form method=post action='/admin/login'>"
                                  f"<input type=password name=token placeholder='ADMIN_TOKEN' autocomplete=current-password style='width:100%'>"
                                  f"<p><button class=btn>Kirish</button></p></form></div></main>"), content_type="text/html")

    async def login_get(req: web.Request):
        if not admin_on:
            return web.Response(status=404)
        return login_form()

    async def login_post(req: web.Request):
        if not admin_on:
            return web.Response(status=404)
        ip = client_ip(req)
        if not same_origin(req):
            raise web.HTTPForbidden(text="forbidden")
        if guard.locked(ip):
            store.log("security", "admin_login_locked", ip)
            raise web.HTTPTooManyRequests(text="vaqtincha bloklangan")
        tok = (await req.post()).get("token", "")
        if not hmac.compare_digest(str(tok).encode(), settings.admin_token.encode()):
            guard.fail(ip)
            store.log("security", "admin_login_failed", ip)
            await asyncio.sleep(1)                            # brute-force'ni sekinlashtirish
            return login_form("Noto'g'ri token")
        guard.ok(ip)
        s = sessions.create(ip)
        store.log("admin", "login", ip)
        resp = web.HTTPFound("/admin")
        resp.set_cookie("cora_sid", s["sid"], httponly=True, samesite="Strict", secure=https, path="/", max_age=SESSION_TTL)
        raise resp

    def admin(handler):
        async def wrapper(req: web.Request):
            if not admin_on:
                return web.Response(status=404, text="admin panel o'chiq")
            s = sessions.get(req.cookies.get("cora_sid"))
            if not s:
                if req.method == "GET":
                    raise web.HTTPFound("/admin/login")
                raise web.HTTPUnauthorized(text="login kerak")
            req["sess"] = s
            if req.method == "POST":
                if not same_origin(req):
                    store.log("security", "csrf_origin_mismatch", client_ip(req))
                    raise web.HTTPForbidden(text="forbidden")
                form = await req.post()
                if not hmac.compare_digest(str(form.get("csrf", "")).encode(), s["csrf"].encode()):
                    store.log("security", "csrf_token_mismatch", client_ip(req))
                    raise web.HTTPForbidden(text="forbidden")
                req["form"] = form
            return await handler(req)
        return wrapper

    async def logout(req: web.Request):
        sessions.destroy(req["sess"]["sid"])
        resp = web.HTTPFound("/admin/login")
        resp.del_cookie("cora_sid", path="/")
        raise resp

    def csrf_input(req: web.Request) -> str:
        return f"<input type=hidden name=csrf value='{E(req['sess']['csrf'])}'>"

    # ------------------------------------------------------------- dashboard
    async def dashboard(req: web.Request):
        try:
            days = max(1, min(365, int(req.query.get("days", "30") or 30)))
        except ValueError:
            days = 30
        k = kpi.compute(store, time.time() - days * 86400)
        rows = ""
        for label, key, suffix in (("Audit tugatganlar", "audit_completion_pct", "%"), ("Telefon bergan", "phone_share_pct", "%"),
                                   ("A-lid ulushi", "a_lead_share_pct", "%"), ("Lid → demo", "lead_to_demo_pct", "%"),
                                   ("Demo → shartnoma", "demo_to_contract_pct", "%"), ("Operatorga o'tkazish", "handoff_pct", "%"),
                                   ("Mijoz bahosi", "avg_rating", ""), ("Nazoratchi bloklagan (gallyutsinatsiya)", "guard_blocks", "")):
            v = k.get(key)
            tgt = kpi.TARGETS.get(key)
            rows += (f"<tr><td>{label}</td><td><b>{'—' if v is None else str(v) + suffix}</b></td>"
                     f"<td class=muted>{E(str(tgt[1]) if tgt else '')}</td><td>{kpi.status(key, v)}</td></tr>")
        ab = "".join(f"<tr><td>{E(str(n))}</td><td>{d['conversations']}</td><td>{d['demo']}</td><td>{d['lead_to_demo_pct']}%</td></tr>"
                     for n, d in k["ab"].items()) or "<tr><td colspan=4 class=muted>A/B yoqilmagan (admin_kb.json → ab_tests)</td></tr>"
        body = (f"<div class=grid><div class=card><div class=muted>Suhbatlar ({days} kun)</div><div class=k>{k['conversations']}</div></div>"
                f"<div class=card><div class=muted>Hisobot yuborilgan</div><div class=k>{k['reported']}</div></div>"
                f"<div class=card><div class=muted>Yutildi / yutqazildi</div><div class=k>{k['won']} / {k['lost']}</div></div>"
                f"<div class=card><div class=muted>CRM navbati (kutmoqda / o'lik)</div><div class=k>{k['outbox_pending']} / {k['outbox_dead']}</div></div></div>"
                f"<div class=card><h3>KPI (TZ 8)</h3><table><tr><th>Ko'rsatkich</th><th>Hozir</th><th>Maqsad</th><th></th></tr>{rows}</table></div>"
                f"<div class=card><h3>Kanal / til / toifa</h3><pre>{E(json.dumps({x: k[x] for x in ('by_channel', 'by_lang', 'by_tier')}, ensure_ascii=False))}</pre>"
                f"<b>Top-5 muammo:</b> {E(', '.join(f'{p} ({n})' for p, n in k['top_pains']) or '—')}<br>"
                f"<b>LLM xatolari:</b> {k['llm_errors']} · <b>Injection urinishlari:</b> {k['injection_attempts']}</div>"
                f"<div class=card><h3>A/B test (salomlashuv)</h3><table><tr><th>Variant</th><th>Suhbat</th><th>Demo</th><th>Lid→demo</th></tr>{ab}</table></div>")
        return page("Dashboard", body, req["sess"]["csrf"])

    # ------------------------------------------------------------- leads
    async def leads(req: web.Request):
        q = req.query
        rows = kpi.list_convs(store, q.get("tier", "")[:1], q.get("channel", "")[:20], q.get("lang", "")[:3],
                              q.get("status", "")[:20], q.get("q", "")[:60])

        def opt(name, vals):
            return f"<select name={name}><option value=''>{name}</option>" + "".join(
                f"<option {'selected' if q.get(name) == v else ''}>{E(v)}</option>" for v in vals) + "</select>"
        form = (f"<form class=card>{opt('tier', ['A', 'B', 'C'])} {opt('channel', ['telegram', 'instagram', 'messenger'])} "
                f"{opt('lang', ['tj', 'ru', 'uz', 'en'])} {opt('status', ['active', 'reported', 'handed_off', 'rejected', 'other'])} "
                f"<input name=q placeholder=qidiruv value='{E(q.get('q', '')[:60])}'> <button class=btn>Filtr</button></form>")
        trs = "".join(
            f"<tr><td><a href='/admin/conv/{int(r['id'])}'>#{int(r['id'])}</a></td><td class={E(r['tier'] or '')}>{E(r['tier'] or '—')} {r['score'] or ''}</td>"
            f"<td>{E(r['name'] or '')}</td><td>{E(r['channel'])}</td><td>{E(r['lang'] or '')}</td><td>{E(r['status'])}{' 🧑' if r['human_mode'] else ''}</td>"
            f"<td>{E(r['demo_time'] or '')}</td><td>{E(r['manager_name'] or '')}</td><td>{r['rating'] or ''}</td>"
            f"<td class=muted>{time.strftime('%d.%m %H:%M', time.localtime(r['last_user_ts'] or 0))}</td></tr>" for r in rows)
        return page("Lidlar", form + f"<div class=card><table><tr><th>#</th><th>Toifa</th><th>Ism</th><th>Kanal</th><th>Til</th><th>Holat</th>"
                                     f"<th>Demo</th><th>Menejer</th><th>⭐</th><th>Oxirgi xabar</th></tr>{trs}</table></div>", req["sess"]["csrf"])

    # ------------------------------------------------------------- conversation
    def conv_id(req: web.Request) -> int:
        try:
            cid = int(req.match_info["id"])
        except ValueError:
            raise web.HTTPNotFound()
        if not 0 < cid < 2 ** 31:
            raise web.HTTPNotFound()
        return cid

    async def conv_view(req: web.Request):
        cid = conv_id(req)
        cv = store.conv(cid)
        if not cv:
            return web.Response(status=404, text="topilmadi")
        ct = store.contact_by_conv(cid)
        msgs = "".join(f"<div class='msg {'user' if m['role'] == 'user' else 'assistant'}'>{E(m['text'])}</div>" for m in store.history(cid, 500))
        slots = {k: v for k, v in cv["slots"].items() if not k.startswith("_")}
        tier = E(cv.get("tier") or "")
        c = csrf_input(req)
        body = (f"<div class=card><h3>#{cid} · {E(ct.get('name') or '')} · {E(ct['channel'])} · {E(ct.get('lang') or '')}</h3>"
                f"Toifa: <b class={tier}>{tier or '—'}</b> {cv.get('score') or ''} · holat: {E(cv['status'])} · "
                f"human_mode: {cv['human_mode']} · telefon: {E(ct.get('phone') or '—')} · demo: {E(cv.get('demo_time') or '—')}</div>"
                f"<div class=card><h3>Suhbat</h3>{msgs}</div>"
                f"<div class=card><h3>Menejer sifatida yozish (bot to'xtaydi)</h3><form method=post action='/admin/conv/{cid}/send'>{c}"
                f"<textarea name=text style='min-height:70px' maxlength=3000></textarea><br><button class=btn>Yuborish</button></form>"
                f"<form method=post action='/admin/conv/{cid}/bot' style='margin-top:8px'>{c}<button class=btn>🤖 Botni qaytarish</button></form></div>"
                f"<div class=card><h3>Natija</h3><form method=post action='/admin/conv/{cid}/outcome'>{c}"
                f"<select name=result><option value=won>Yutildi (shartnoma)</option><option value=lost>Yutqazildi</option></select> "
                f"<input name=amount placeholder='summa'> <input name=reason placeholder='sabab' maxlength=100> <button class=btn>Saqlash</button></form></div>"
                f"<div class=card><h3>Slotlar</h3><pre>{E(json.dumps(slots, ensure_ascii=False, indent=1))}</pre></div>")
        return page(f"Suhbat #{cid}", body, req["sess"]["csrf"])

    async def conv_send(req: web.Request):
        cid = conv_id(req)
        text = clean_text(req["form"].get("text") or "", 3000)
        ct = store.contact_by_conv(cid)
        if text and ct:
            ok = await cora_bot.send_to_client(ct, text, plain=True)       # formatsiz yuboriladi
            if ok:
                store.update_conv(cid, human_mode=1, status="handed_off", last_bot_ts=time.time())
                store.add_message(cid, "assistant", f"[manager/web] {text}")
                store.log("admin", "web_reply", str(cid))
        raise web.HTTPFound(f"/admin/conv/{cid}")

    async def conv_bot(req: web.Request):
        cid = conv_id(req)
        store.update_conv(cid, human_mode=0, status="active")
        store.log("admin", "bot_resumed", str(cid))
        raise web.HTTPFound(f"/admin/conv/{cid}")

    async def conv_outcome(req: web.Request):
        cid = conv_id(req)
        f = req["form"]
        try:
            amount = max(0.0, min(1e12, float(f.get("amount") or 0)))
        except ValueError:
            amount = 0.0
        result = "won" if f.get("result") == "won" else "lost"
        store._q("INSERT INTO outcomes(conv_id,result,reason,amount,ts) VALUES(?,?,?,?,?)",
                 (cid, result, clean_text(f.get("reason", ""), 100), amount, time.time()))
        cv, ct = store.conv(cid), store.contact_by_conv(cid)
        if cv and ct:
            cora_bot.crm.emit("lead.won" if result == "won" else "lead.lost", cv, ct, settings.public_base_url)
        store.log("admin", "outcome", str(cid), {"result": result})
        raise web.HTTPFound(f"/admin/conv/{cid}")

    # ------------------------------------------------------------- KB editor
    async def kb_view(req: web.Request):
        msg = req.query.get("msg", "")[:300]
        text = Path(settings.kb_path).read_text(encoding="utf-8") if Path(settings.kb_path).exists() else "{}"
        return page("Bilim bazasi", f"<div class=card><h3>admin_kb.json</h3><p class=muted>{E(msg)} <br>"
                                    f"<b>null</b> = tasdiqlanmagan → bot bu ma'lumotni AYTMAYDI. Saqlashdan oldin sxema tekshiriladi, "
                                    f"zaxira nusxa (.bak) olinadi, o'zgarish darhol kuchga kiradi.</p>"
                                    f"<form method=post>{csrf_input(req)}<textarea name=json>{E(text)}</textarea><br><button class=btn>Saqlash</button></form></div>",
                    req["sess"]["csrf"])

    async def kb_save(req: web.Request):
        raw = str(req["form"].get("json", ""))
        try:
            data = json.loads(raw)
        except ValueError as e:
            raise web.HTTPFound("/admin/kb?msg=" + quote("❌ JSON xato: " + str(e)[:150]))
        errs = validate_kb(data)
        if errs:
            raise web.HTTPFound("/admin/kb?msg=" + quote("❌ " + "; ".join(errs)[:280]))
        p = Path(settings.kb_path)
        if p.exists():
            shutil.copy(p, str(p) + ".bak")
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(p)
        store.log("admin", "kb_saved", p.name, {"bytes": len(raw)})
        raise web.HTTPFound("/admin/kb?msg=" + quote("✅ Saqlandi"))

    # ------------------------------------------------------------- security page
    async def security_view(req: web.Request):
        ok, bad = store.verify_audit()
        use = store.usage_today()
        rows = store._q("SELECT ts,actor,action,obj,detail FROM audit_log WHERE actor IN ('security','guard','filter') "
                        "OR action IN ('contact_blocked','admin_login_failed','manager_denied') ORDER BY id DESC LIMIT 40")
        ev = "".join(f"<tr><td class=muted>{time.strftime('%d.%m %H:%M:%S', time.localtime(r['ts']))}</td><td>{E(r['actor'])}</td>"
                     f"<td>{E(r['action'])}</td><td>{E(r['obj'] or '')}</td><td class=muted>{E((r['detail'] or '')[:120])}</td></tr>" for r in rows)
        blocked = store._q("SELECT id,channel,blocked_until FROM contacts WHERE blocked_until > ? ORDER BY blocked_until DESC LIMIT 30", (time.time(),))
        bl = "".join(f"<tr><td>#{b['id']}</td><td>{E(b['channel'])}</td><td class=muted>{time.strftime('%d.%m %H:%M', time.localtime(b['blocked_until']))}gacha</td>"
                     f"<td><form method=post action='/admin/unblock/{b['id']}'>{csrf_input(req)}<button class=btn>Blokdan chiqarish</button></form></td></tr>"
                     for b in blocked) or "<tr><td colspan=4 class=muted>Bloklangan mijoz yo'q</td></tr>"
        outb = store._q("SELECT sink, done, count(*) n FROM outbox GROUP BY sink, done")
        done_names = ["kutmoqda", "yuborildi", "o'lik"]
        ob = ", ".join(f"{E(o['sink'])}:{done_names[o['done']]}={o['n']}" for o in outb) or "bo'sh"
        audit_txt = "✅ OK" if ok else "🚨 buzilgan #%s" % bad
        enc_txt = "✅ yoqilgan" if store.crypto.enabled else "⚠️ o'chiq"
        audit_cls, enc_cls = ("A" if ok else "bad"), ("A" if store.crypto.enabled else "bad")
        body = (f"<div class=grid><div class=card><div class=muted>Audit-log yaxlitligi</div><div class='k {audit_cls}'>{audit_txt}</div></div>"
                f"<div class=card><div class=muted>Shifrlash</div><div class='k {enc_cls}'>{enc_txt}</div></div>"
                f"<div class=card><div class=muted>Bugungi LLM tokenlar</div><div class=k>{use['tin'] + use['tout']:,}</div>"
                f"<div class=muted>limit {settings.daily_token_budget:,} · {use['calls']} chaqiruv</div></div>"
                f"<div class=card><div class=muted>CRM navbati</div><div>{ob}</div></div></div>"
                f"<div class=card><h3>Bloklangan mijozlar</h3><table>{bl}</table></div>"
                f"<div class=card><h3>So'nggi xavfsizlik hodisalari</h3><table><tr><th>Vaqt</th><th>Kim</th><th>Amal</th><th>Obyekt</th><th>Tafsilot</th></tr>{ev}</table></div>")
        return page("Xavfsizlik", body, req["sess"]["csrf"])

    async def unblock(req: web.Request):
        try:
            cid = int(req.match_info["id"])
        except ValueError:
            raise web.HTTPNotFound()
        store.unblock(cid)
        raise web.HTTPFound("/admin/security")

    app.router.add_get("/admin/login", login_get)
    app.router.add_post("/admin/login", login_post)
    app.router.add_post("/admin/logout", admin(logout))
    app.router.add_get("/admin", admin(dashboard))
    app.router.add_get("/admin/leads", admin(leads))
    app.router.add_get("/admin/security", admin(security_view))
    app.router.add_post("/admin/unblock/{id}", admin(unblock))
    app.router.add_get("/admin/conv/{id}", admin(conv_view))
    app.router.add_post("/admin/conv/{id}/send", admin(conv_send))
    app.router.add_post("/admin/conv/{id}/bot", admin(conv_bot))
    app.router.add_post("/admin/conv/{id}/outcome", admin(conv_outcome))
    app.router.add_get("/admin/kb", admin(kb_view))
    app.router.add_post("/admin/kb", admin(kb_save))
    return app


class WebServer:
    def __init__(self, settings, store, kb, cora_bot, meta):
        self.app = build_app(settings, store, kb, cora_bot, meta)
        self.host, self.port = settings.webhook_host, settings.webhook_port
        self.runner: Optional[web.AppRunner] = None

    async def start(self) -> None:
        self.runner = web.AppRunner(self.app, access_log=None)
        await self.runner.setup()
        await web.TCPSite(self.runner, self.host, self.port).start()
        log.info("Veb-server: %s:%s (Meta webhook: /webhook/meta, admin: /admin)", self.host, self.port)

    async def stop(self) -> None:
        if self.runner:
            await self.runner.cleanup()
