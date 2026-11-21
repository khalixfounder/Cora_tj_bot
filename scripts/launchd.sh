#!/usr/bin/env bash
# macOS: bot kompyuter yoqilganda/kirilganda AVTOMATIK ishga tushsin va yiqilsa qayta tiklansin.
#   scripts/launchd.sh install     scripts/launchd.sh uninstall     scripts/launchd.sh show (faqat faylni ko'rsatadi)
# Eslatma: noutbuk uxlasa yoki o'chsa, bot ham to'xtaydi. 24/7 uchun server (VPS) tavsiya etiladi.
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LABEL="com.cora.bot"; PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
gen() {
cat <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>/usr/bin/caffeinate</string><string>-is</string><string>$ROOT/.venv/bin/python</string><string>$ROOT/run.py</string></array>
  <key>WorkingDirectory</key><string>$ROOT</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>15</integer>
  <key>Umask</key><integer>63</integer>
  <key>StandardOutPath</key><string>$ROOT/data/bot.log</string>
  <key>StandardErrorPath</key><string>$ROOT/data/bot.log</string>
</dict></plist>
PL
}
case "${1:-show}" in
  show) gen ;;
  install)
    "$ROOT/scripts/botctl.sh" stop >/dev/null 2>&1 || true      # qo'lda ishga tushirilgani bilan to'qnashmasin
    mkdir -p "$HOME/Library/LaunchAgents" "$ROOT/data"; gen > "$PLIST"; chmod 600 "$PLIST"
    plutil -lint "$PLIST" >/dev/null
    launchctl unload "$PLIST" 2>/dev/null || true; launchctl load "$PLIST"
    echo "✅ O'rnatildi: $PLIST (loglar: data/bot.log)" ;;
  uninstall)
    launchctl unload "$PLIST" 2>/dev/null || true; rm -f "$PLIST"; echo "🗑 Olib tashlandi" ;;
  *) echo "Foydalanish: scripts/launchd.sh {install|uninstall|show}"; exit 2 ;;
esac
