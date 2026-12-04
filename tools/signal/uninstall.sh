#!/bin/bash
# Sprich Signal — выключить и убрать автозапуск. Сайт продолжит работать через общий сервер 0.peerjs.com.
LABEL="com.sprichdeutsch.signal"
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null && echo "сервер остановлен" || echo "сервер не был запущен"
rm -f "$HOME/Library/LaunchAgents/$LABEL.plist" && echo "автозапуск убран"
echo "Папку ~/SprichSignal можно удалить вручную (в Корзину)."
