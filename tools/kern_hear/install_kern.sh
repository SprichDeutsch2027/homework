#!/bin/bash
# Sprich-Kern · Слух — установка на Mac (Apple Silicon). Пароль администратора не нужен: всё ставится в эту папку (~/SprichSignal/kern),
# «слух» запускается сам при входе в систему (launchd, только для этого пользователя). Повторный запуск — обновление и проверка.
set -euo pipefail
# Надёжный (пере)запуск службы launchd: «Bootstrap failed: 5» бывает, когда старая служба ещё не успела выгрузиться —
# ждём выгрузки, пробуем несколько раз, в конце — kickstart / load (15.12).
lc_start() {
  local L="$1" P="$2" U; U="gui/$(id -u)"
  launchctl bootout "$U/$L" 2>/dev/null || true
  for i in $(seq 1 20); do launchctl print "$U/$L" >/dev/null 2>&1 || break; sleep 0.5; done
  for i in 1 2 3 4 5; do launchctl bootstrap "$U" "$P" 2>/dev/null && return 0; sleep 2; done
  launchctl kickstart -k "$U/$L" 2>/dev/null && return 0
  launchctl load -w "$P" 2>/dev/null && return 0
  echo "⚠️  Не удалось запустить службу $L — перезагрузите Mac (она запустится сама при входе)"; return 1
}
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
bin/uv pip install --python venv/bin/python -q -U mlx-whisper mlx-lm numpy
MODEL="mlx-community/whisper-large-v3-turbo"
[ -f kern.json ] && MODEL=$(venv/bin/python -c 'import json;print(json.load(open("kern.json")).get("model","mlx-community/whisper-large-v3-turbo"))')
echo "3/4 модель $MODEL (≈1,6 ГБ, один раз)…"
venv/bin/python -c "from huggingface_hub import snapshot_download as s; s('$MODEL')"
# 💭 наводящие слова: маленькая языковая модель (8 ГБ памяти — 1,5B, ≈ 0,9 ГБ; от 16 ГБ — 3B, ≈ 1,8 ГБ)
LLM="mlx-community/Qwen2.5-1.5B-Instruct-4bit"; [ "$MEM" -ge 16 ] && LLM="mlx-community/Qwen2.5-3B-Instruct-4bit"
venv/bin/python - "$LLM" <<'PY'
import json, os, sys
p = "kern.json"; c = json.load(open(p)) if os.path.exists(p) else {}
c.setdefault("llm", sys.argv[1]); json.dump(c, open(p, "w"), ensure_ascii=False, indent=1); print("   модель подсказок:", c["llm"])
PY
LLM=$(venv/bin/python -c 'import json;print(json.load(open("kern.json")).get("llm",""))')
[ -n "$LLM" ] && { echo "   скачиваю модель подсказок (один раз)…"; venv/bin/python -c "from huggingface_hub import snapshot_download as s; s('$LLM')"; }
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
lc_start "$LABEL" "$PLIST" || true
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
echo "Проверка наводящих слов (первый раз модель грузится ~10–20 с)…"
curl -fsS --max-time 90 -X POST http://127.0.0.1:9010/hint -H "Origin: http://127.0.0.1:9010" \
  -d '{"l":"de","lvl":"A1","task":"Erzähl über deine Wohnung.","item":"Wie ist dein Wohnzimmer?","said":"Mein Wohnzimmer ist groß und","words":["das Sofa","das Fenster","hell","gemütlich"]}' \
  | venv/bin/python -c 'import json,sys; r=json.load(sys.stdin); print(("✅ Подсказки: " + ", ".join(r["words"]) + " (%.1f с)" % (r.get("ms",0)/1000)) if r.get("ok") else "⚠️  Подсказки не работают: %s" % r)' || echo "⚠️  Подсказки не ответили"
SPL="$HOME/Library/LaunchAgents/com.sprichdeutsch.signal.plist"
if [ -f "$SPL" ] && ! curl -fsS http://127.0.0.1:9000/ >/dev/null 2>&1; then echo "Sprich Signal не отвечает — запускаю заново…"; lc_start com.sprichdeutsch.signal "$SPL" || true; sleep 3
  curl -fsS http://127.0.0.1:9000/ >/dev/null 2>&1 && echo "✅ Sprich Signal работает" || echo "⚠️  Sprich Signal ещё не ответил — проверьте позже: bash ~/SprichSignal/status.sh"; fi
echo; echo "✅ Готово. «Спорные моменты»: http://127.0.0.1:9010/kern"
echo "В видеоуроке: ⚙ → «🧠 Sprich-Kern слушает ученика» (для каждого ученика отдельно)."
