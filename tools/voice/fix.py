# Доводка озвучки: перезаписать неудачные фразы.
#   THREADS=2 python3 tools/voice/fix.py de f          (ONLY=new.json — только перечисленные фразы)
# Что перезаписывается: (1) фразы с многоточием, кавычками, тире или буквой ı (на них модель обрывалась) — текст для синтеза
# чистится через build.tts_text(); (2) короткие (до 3 слов) и подозрительные по длительности — их слушает Whisper,
# и если распознано непохоже, фраза пишется заново до 4 раз; остаётся лучшая попытка.
import difflib, json, os, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
tl, sx = sys.argv[1], sys.argv[2]
T = json.load(open(os.path.join(build.HERE, f"texts_{tl}.json")))
if os.environ.get("ONLY"):                      # проверить только новые фразы: ONLY=файл со списком ключей (json)
    keep = set(json.load(open(os.environ["ONLY"]))); T = {k: v for k, v in T.items() if k in keep}
kind, voice, lang = build.VOICES[tl][sx]; gen = build.engine(kind, voice, lang)
wm = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "2")))
norm = lambda s: re.sub(r"\s+", " ", re.sub(r"[^\wäöüß ]", " ", s.lower().replace("ı", "i"))).strip()
def heard(a16): return " ".join(s.text for s in wm.transcribe(a16, language=tl, beam_size=5, condition_on_previous_text=False)[0])
def score(a16, text): return difflib.SequenceMatcher(None, norm(heard(a16)), norm(text)).ratio()
def load(p):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)
def encode(a, sr, p):
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        sf.write(tmp.name, a, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp.name, "-af", build.FILTER, "-ac", "1", "-ar", "24000", "-c:a", "libmp3lame", "-b:a", "128k", p], check=True)
if __name__ == "__main__":
    fixed = checked = 0; still = []
    for k, text in T.items():
        p = os.path.join(build.W, "audio", tl, sx, build.vid(k) + ".mp3")
        if not os.path.exists(p): continue
        tt = build.tts_text(text); a16 = load(p); dur = len(a16)/16000; cps = len(text)/max(dur, .05)
        short = len(text.split()) <= 3
        if tt == text and not short and 4 <= cps <= 24: continue
        best = score(a16, text) if tt == text else -1; checked += 1
        tries = 0
        while best < 0.86 and tries < 4:
            tries += 1; a, sr = gen(tt)
            with tempfile.TemporaryDirectory() as d:
                q = os.path.join(d, "x.mp3"); encode(a, sr, q); b16 = load(q); s = score(b16, text)
                if s > best: best = s; os.replace(q, p) if os.path.dirname(q) == os.path.dirname(p) else subprocess.run(["cp", q, p], check=True)
        if tries: fixed += 1
        if best < 0.86: still.append((text, round(best, 2)))
    print(tl, sx, "проверено", checked, "перезаписано", fixed, "всё ещё сомнительных", len(still))
    for x in still: print("  ?", x)
