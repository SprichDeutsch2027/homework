#!/bin/bash
# Sprich-Kern · Слух — установка на Mac (Apple Silicon). Пароль администратора не нужен: всё ставится в эту папку (~/SprichSignal/kern),
# «слух» запускается сам при входе в систему (launchd, только для этого пользователя). Повторный запуск — обновление и проверка.
set -euo pipefail
K="$(cd "$(dirname "$0")" && pwd)"; LABEL="com.sprichdeutsch.kern"; PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
cd "$K"; mkdir -p bin logs data clips reports model "$HOME/Library/LaunchAgents"
echo "🧠 Sprich-Kern · Слух → $K"
if [ "$(uname -m)" != "arm64" ]; then echo "⚠️  Нужен Mac на Apple Silicon (M1–M4). Этот Mac — Intel: «слух» на нём будет слишком медленным."; exit 1; fi
MEM=$(( $(sysctl -n hw.memsize) / 1073741824 ))
echo "Mac: $(sysctl -n machdep.cpu.brand_string 2>/dev/null || echo Apple), память ${MEM} ГБ, macOS $(sw_vers -productVersion), свободно на диске: $(df -h "$K" | awk 'NR==2{print $4}')"
export UV_PYTHON_INSTALL_DIR="$K/py" UV_CACHE_DIR="$K/.uvcache" HF_HOME="$K/hf" HF_HUB_DISABLE_TELEMETRY=1
if [ ! -x bin/uv ]; then
  echo "1/4 uv (установщик Python)…"
  curl -fL# https://github.com/astral-sh/uv/releases/latest/download/uv-aarch64-apple-darwin.tar.gz -o uv.tgz
  tar -xzf uv.tgz -C bin --strip-components 1; rm -f uv.tgz; chmod +x bin/uv
else echo "1/4 uv уже есть"; fi
echo "2/4 Python и Whisper для Apple (mlx-whisper)…"
[ -x venv/bin/python ] || bin/uv venv --python 3.12 venv
bin/uv pip install --python venv/bin/python -q -U mlx-whisper numpy
MODEL="mlx-community/whisper-large-v3-turbo"
[ -f kern.json ] && MODEL=$(venv/bin/python -c 'import json;print(json.load(open("kern.json")).get("model","mlx-community/whisper-large-v3-turbo"))')
echo "3/4 модель $MODEL (≈1,6 ГБ, один раз)…"
venv/bin/python -c "from huggingface_hub import snapshot_download as s; s('$MODEL')"
echo "4/4 автозапуск…"
cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>$K/venv/bin/python</string><string>$K/hear.py</string></array>
  <key>WorkingDirectory</key><string>$K</string>
  <key>EnvironmentVariables</key><dict><key>HF_HOME</key><string>$K/hf</string><key>HF_HUB_OFFLINE</key><string>1</string><key>PYTHONUNBUFFERED</key><string>1</string></dict>
  <key>RunAtLoad</key><true/><key>KeepAlive</key><true/><key>ThrottleInterval</key><integer>15</integer>
  <key>ProcessType</key><string>Interactive</string>
  <key>StandardOutPath</key><string>$K/logs/kern.log</string><key>StandardErrorPath</key><string>$K/logs/kern.log</string>
</dict></plist>
EOF
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true; sleep 1; launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo -n "Жду, пока «слух» загрузит модель"
for i in $(seq 1 90); do R=$(curl -fsS http://127.0.0.1:9010/health 2>/dev/null || true); case "$R" in *'"ready": true'*) break;; esac; echo -n "."; sleep 2; done; echo
case "${R:-}" in *'"ready": true'*) ;; *) echo "⚠️  «слух» не ответил. Журнал:"; tail -n 20 logs/kern.log; exit 1;; esac
echo "Проверка: Mac говорит фразу голосом Anna, «слух» её распознаёт…"
say -v Anna "Ich wohne seit drei Jahren in Berlin und arbeite im Büro." -o /tmp/kern_test.wav --data-format=LEI16@16000 2>/dev/null || say "Ich wohne seit drei Jahren in Berlin." -o /tmp/kern_test.wav --data-format=LEI16@16000
venv/bin/python - <<'PY'
import json, urllib.request, wave, base64
w = wave.open("/tmp/kern_test.wav"); pcm = w.readframes(w.getnframes())
ctx = base64.b64encode(json.dumps({"stu": "_проверка", "l": "de"}).encode()).decode()
r = json.loads(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:9010/hear", data=pcm, headers={"X-Kern": ctx, "Origin": "http://127.0.0.1:9010"}), timeout=120).read())
print(("✅ Распознано за %.1f с: «%s»" % (r.get("ms", 0) / 1000, r.get("text", ""))) if r.get("ok") and r.get("text") else "⚠️  Не распознано: %s" % r)
PY
rm -f /tmp/kern_test.wav; rm -rf "$K/data/"*/_проверка.jsonl 2>/dev/null || true
echo; echo "✅ Готово. «Спорные моменты»: http://127.0.0.1:9010/kern"
echo "В видеоуроке: ⚙ → «🧠 Sprich-Kern слушает ученика» (для каждого ученика отдельно)."
