#!/usr/bin/env bash
# CORA AI boshqaruvi:  scripts/botctl.sh {start|stop|restart|status|logs|follow|check}
set -u
cd "$(dirname "$0")/.." || exit 1
PY=".venv/bin/python"; PID="data/bot.pid"; LOG="data/bot.log"
mkdir -p data && chmod 700 data
umask 077                                   # log va pid fayllari faqat egasiga

running() { [ -f "$PID" ] && kill -0 "$(cat "$PID" 2>/dev/null)" 2>/dev/null; }

case "${1:-}" in
  start)
    if running; then echo "✅ Bot allaqachon ishlayapti (PID $(cat "$PID"))"; exit 0; fi
    [ -f .env ] || { echo "❌ .env yo'q (cp .env.example .env)"; exit 1; }
    [ -x "$PY" ] || { echo "❌ .venv yo'q (python3 -m venv .venv && .venv/bin/pip install -r requirements.txt)"; exit 1; }
    if [ -f "$LOG" ] && [ "$(wc -c < "$LOG")" -gt 5000000 ]; then mv "$LOG" "$LOG.1"; fi
    nohup "$PY" run.py >> "$LOG" 2>&1 &
    echo $! > "$PID"
    # macOS: bot ishlayotganda Mac "bo'sh turib" uxlab qolmasin (caffeinate bot tugashi bilan o'zi to'xtaydi). Qopqoq yopilsa — baribir uxlaydi.
    if command -v caffeinate >/dev/null 2>&1; then nohup caffeinate -is -w "$(cat "$PID")" >/dev/null 2>&1 & fi
    sleep 5
    if running; then echo "✅ Bot ishga tushdi (PID $(cat "$PID")). Loglar: scripts/botctl.sh logs"
    else echo "❌ Bot ishga tushmadi. Oxirgi loglar:"; tail -25 "$LOG"; rm -f "$PID"; exit 1; fi ;;
  stop)
    if ! running; then echo "⏹ Bot allaqachon to'xtagan"; rm -f "$PID"; exit 0; fi
    kill "$(cat "$PID")"
    for _ in 1 2 3 4 5 6 7 8 9 10; do running || break; sleep 1; done
    running && kill -9 "$(cat "$PID")"
    rm -f "$PID"; echo "⏹ Bot to'xtatildi" ;;
  restart) "$0" stop; "$0" start ;;
  status)
    if running; then
      echo "✅ Ishlayapti (PID $(cat "$PID"))"
      curl -s -m 3 http://127.0.0.1:8080/health >/dev/null && echo "   veb-server: ✅ (127.0.0.1:8080)" || echo "   veb-server: ⚠️ javob bermayapti"
    else echo "⏹ To'xtagan"; fi ;;
  logs)   tail -n 60 "$LOG" ;;
  follow) tail -n 20 -f "$LOG" ;;
  check)  "$PY" -m cora.doctor ;;
  *) echo "Foydalanish: scripts/botctl.sh {start|stop|restart|status|logs|follow|check}"; exit 2 ;;
esac
