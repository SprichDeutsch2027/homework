# Повторная запись оставшихся сомнительных фраз (из вывода fix.py, строки «? ('текст', оценка)»).
#   THREADS=2 python3 tools/voice/retry.py de f /tmp/fix1.log
# Для каждой фразы до 8 попыток с вариантами пунктуации (короткие слова модель произносит устойчивее с точкой или «!»);
# остаётся лучшая по оценке Whisper. Числа Whisper пишет цифрами — такие фразы сверяются по цифрам тоже.
import ast, os, re, shutil, sys, tempfile
tl, sx, log = sys.argv[1:4]; sys.argv = sys.argv[:3]
import fix  # noqa: E402  (загружает модель и Whisper для tl, sx)
from fix import build, encode, load, score
items = []
for ln in open(log):
    m = re.match(r"\s*\? (\(.*\))\s*$", ln)
    if m:
        try: items.append(ast.literal_eval(m.group(1))[0])
        except Exception: pass
key_of = {v: k for k, v in fix.T.items()}
for text in items:
    k = key_of.get(text)
    if not k: continue
    p = os.path.join(build.W, "audio", tl, sx, build.vid(k) + ".mp3"); best = score(load(p), text)
    tt = build.tts_text(text); base = tt.rstrip(".!?")
    variants = [tt, base + ".", base + "!", base[:1].upper() + base[1:] + ".", tt, base + ".", base + "!", tt]
    for v in variants:
        if best >= 0.9: break
        a, sr = fix.gen(v)
        with tempfile.TemporaryDirectory() as d:
            q = os.path.join(d, "x.mp3"); encode(a, sr, q); s = score(load(q), text)
            if s > best: best = s; shutil.copy(q, p)
    print(f"{best:.2f}", text, flush=True)
