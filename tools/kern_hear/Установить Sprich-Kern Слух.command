#!/bin/bash
# Двойной щелчок — установить или обновить «Sprich-Kern · Слух» (Whisper на этом Mac для видеоуроков).
cd "$(dirname "$0")" && bash ./install_kern.sh
echo
read -n 1 -s -r -p "Нажмите любую клавишу, чтобы закрыть окно…"
