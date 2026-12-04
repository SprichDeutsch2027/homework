#!/bin/bash
# Sprich Signal — установка на Mac. Пароль администратора не нужен: всё ставится в папку ~/SprichSignal,
# сервер запускается сам при входе в систему и перезапускается после сбоя (launchd, только для этого пользователя).
# Запуск: открыть «Терминал» и вставить:  bash ~/Downloads/SprichSignal/install.sh   (путь — где лежит эта папка)
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
DST="$HOME/SprichSignal"
LABEL="com.sprichdeutsch.signal"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
if [ "$(uname -m)" = "arm64" ]; then NA=arm64; CA=arm64; else NA=x64; CA=amd64; fi

echo "Sprich Signal → $DST"
mkdir -p "$DST/bin" "$DST/logs" "$HOME/Library/LaunchAgents"
if [ "$SRC" != "$DST" ]; then
  for f in server.js config.json install.sh status.sh uninstall.sh README.md; do [ -f "$SRC/$f" ] && cp "$SRC/$f" "$DST/"; done
fi
chmod +x "$DST"/*.sh

if [ ! -x "$DST/node/bin/node" ]; then
  echo "1/3 Node.js…"
  BASE=https://nodejs.org/dist/latest-v22.x
  LINE=$(curl -fsSL "$BASE/SHASUMS256.txt" | grep -E "darwin-$NA\.tar\.gz$")
  SUM=${LINE%% *}; FILE=${LINE##* }
  curl -fL# -o "$DST/node.tgz" "$BASE/$FILE"
  GOT=$(shasum -a 256 "$DST/node.tgz" | cut -d' ' -f1)
  [ "$GOT" = "$SUM" ] || { echo "Node.js скачался с ошибкой ($FILE: $GOT ≠ $SUM) — запустите ещё раз"; ls -la "$DST"; rm -f "$DST/node.tgz"; exit 1; }
  rm -rf "$DST/node"; mkdir "$DST/node"; tar -xzf "$DST/node.tgz" -C "$DST/node" --strip-components 1; rm -f "$DST/node.tgz"
else echo "1/3 Node.js уже есть"; fi

if [ ! -x "$DST/bin/cloudflared" ]; then
  echo "2/3 cloudflared (туннель Cloudflare)…"
  curl -fL# -o "$DST/cf.tgz" "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-darwin-$CA.tgz"
  tar -xzf "$DST/cf.tgz" -C "$DST/bin"; rm -f "$DST/cf.tgz"; chmod +x "$DST/bin/cloudflared"
else echo "2/3 cloudflared уже есть"; fi

echo "3/3 автозапуск…"
cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>$DST/node/bin/node</string><string>$DST/server.js</string></array>
  <key>WorkingDirectory</key><string>$DST</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>10</integer>
  <key>StandardOutPath</key><string>$DST/logs/signal.log</string>
  <key>StandardErrorPath</key><string>$DST/logs/signal.log</string>
</dict></plist>
EOF
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
sleep 1
launchctl bootstrap "gui/$(id -u)" "$PLIST"

echo -n "Жду, пока сервер получит адрес в интернете"
for i in $(seq 1 40); do
  URL=$(curl -fsS http://127.0.0.1:9000/ 2>/dev/null | sed -n 's/.*"url":"\([^"]*\)".*/\1/p' || true)   # сервер ещё не поднялся — не выходим (set -e)
  [ -n "$URL" ] && break; echo -n "."; sleep 1
done
echo
if [ -n "${URL:-}" ]; then echo "✅ Готово. Сервер работает: $URL"; else echo "⚠️  Сервер запущен, но адреса ещё нет. Проверьте позже: bash ~/SprichSignal/status.sh"; fi
tail -n 5 "$DST/logs/signal.log" 2>/dev/null || true
