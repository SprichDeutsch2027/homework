# Sprich-Stimme, живость (26.12): все дубли (ALLTAKES) → Whisper small + turbo, размах мелодики (p90−p10, пт), сдвиг голоса (g3_guard.shift). python3 tools/voice/g3_mel.py DIR LIST.json OUT.json
import sys, json, glob, os, re
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from g3_guard import shift
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
import parselmouth
d, lst, out = sys.argv[1:4]
L = {x[0]: x for x in json.load(open(lst))}
def n(s): return re.sub(r"[^\w]", "", s.lower())
def load(f):
    a, sr = sf.read(f, dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    return a, sr
def rng(a, sr):
    p = parselmouth.Sound(np.asarray(a, np.float64), sampling_frequency=sr).to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=450).selected_array["frequency"]
    p = p[p > 0]
    if len(p) < 12: return None
    s = 12 * np.log2(p / 100); return float(np.percentile(s, 90) - np.percentile(s, 10))
M = {k: WhisperModel(k, device="cpu", compute_type="int8", cpu_threads=2) for k in ("small", "large-v3-turbo")}
def hear(a, sr, m):
    a16 = resample_poly(a, 16000, sr).astype(np.float32) if sr != 16000 else a
    seg, _ = M[m].transcribe(a16, language="en", beam_size=5, condition_on_previous_text=False)
    return " ".join(s.text.strip() for s in seg)
R = json.load(open(out)) if os.path.exists(out) else {}
for iid, x in L.items():
    if iid in R: continue
    text, v = x[1], x[2]
    ch = [f for f in glob.glob(f"{d}/**/{iid}.*", recursive=True) if f.endswith((".wav", ".mp3")) and "_all" not in f]
    tk = sorted(glob.glob(f"{d}/**/*_all/{iid}__*.wav", recursive=True))
    if not ch or not tk: print("нет", iid, len(ch), len(tk)); continue
    row = {"text": text, "v": v, "takes": []}
    for f in [ch[0]] + tk:
        a, sr = load(f); hs, ht = hear(a, sr, "small"), hear(a, sr, "large-v3-turbo"); s = shift(a, sr, "en", v)
        r = {"f": os.path.relpath(f, d), "small": hs, "turbo": ht, "ok_s": n(hs) == n(text), "ok_t": n(ht) == n(text), "rng": rng(a, sr), "shift": None if s is None else round(float(s), 2), "dur": round(len(a) / sr, 2)}
        if f == ch[0]: row["chosen"] = r
        else: row["takes"].append(r)
    R[iid] = row; json.dump(R, open(out, "w"), ensure_ascii=False, indent=0); print(iid, len(tk), flush=True)
