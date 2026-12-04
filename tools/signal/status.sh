#!/bin/bash
# Sprich Signal — работает ли сервер и какой у него адрес. Запуск: bash ~/SprichSignal/status.sh
LABEL="com.sprichdeutsch.signal"
if launchctl print "gui/$(id -u)/$LABEL" >/dev/null 2>&1; then echo "автозапуск: включён"; else echo "автозапуск: ВЫКЛЮЧЕН (запустите install.sh)"; fi
J=$(curl -fsS http://127.0.0.1:9000/ 2>/dev/null) && echo "сервер: $J" || echo "сервер: не отвечает"
echo "--- последние строки журнала:"
tail -n 15 "$HOME/SprichSignal/logs/signal.log" 2>/dev/null
