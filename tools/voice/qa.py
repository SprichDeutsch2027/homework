# Проверка записей озвучки: длительность против длины текста + распознавание Whisper.
#   python3 tools/voice/qa.py de f [all]   → печатает подозрительные записи; с --fix удаляет их, чтобы build.py перезаписал
# По умолчанию Whisper слушает только подозрительные по длительности и каждую 10-ю запись; all — все.
import hashlib, json, os, re, subprocess, sys, difflib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "..", "..", "words")
tl, sx = sys.argv[1], sys.argv[2]; ALL = "all" in sys.argv; FIX = "--fix" in sys.argv
T = json.load(open(os.path.join(HERE, f"texts_{tl}.json")))
vid = lambda k: hashlib.sha1(k.encode()).hexdigest()[:12]
def load(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)
norm = lambda s: re.sub(r"\s+", " ", re.sub(r"[^\wäöüß ]", " ", s.lower())).strip()
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "2")))
bad = []
for i, (k, text) in enumerate(T.items()):
    p = os.path.join(W, "audio", tl, sx, vid(k) + ".mp3")
    if not os.path.exists(p): continue
    a = load(p); dur = len(a)/16000; cps = len(text)/max(dur, .05)
    odd = cps < 4 or cps > 22 or dur > 2.5 + len(text)/6
    if not (ALL or odd or i % 10 == 0): continue
    hyp = " ".join(s.text for s in m.transcribe(a, language=tl, beam_size=5, condition_on_previous_text=False)[0])
    r = difflib.SequenceMatcher(None, norm(hyp), norm(text)).ratio()
    if odd or r < 0.75: bad.append((k, text, hyp.strip(), round(dur, 1), round(r, 2)))
for b in bad: print("ПЛОХО" if b[4] < .75 else "длит.", b)
print(tl, sx, "подозрительных:", len(bad))
if FIX:
    for k, *_ in bad:
        if _[3] < .75 or True: os.remove(os.path.join(W, "audio", tl, sx, vid(k) + ".mp3"))
    print("удалено", len(bad), "— перезапусти build.py", tl, sx)
