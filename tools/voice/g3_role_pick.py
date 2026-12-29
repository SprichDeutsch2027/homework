# Выбор дубля роли: сначала выбранный судьёй (qwen_cl), turbo; не точно — остальные дубли по PER. python3 pick_takes.py DIR tl OUT.json [PFX]
import json, os, re, sys, glob
import numpy as np, soundfile as sf, parselmouth
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
norm = lambda s: re.sub(r"[^\wäöüß' ]", " ", s.lower().replace("’", "'").replace("ok", "okay")).split()
NUM = {"20": "twenty", "15": "fifteen", "12": "twelve", "50": "fifty"} if sys.argv[2] == "en" else {"20": "zwanzig", "15": "fünfzehn", "12": "zwölf", "50": "fünfzig"}
def wer(r, h):
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        p, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (r[i - 1] != h[j - 1]))
    return d[len(h)] / max(1, len(r))
d, tl, out = sys.argv[1:4]; pfx = sys.argv[4] if len(sys.argv) > 4 else ""
meta = json.load(open(os.path.join(d, "qwen_cl", f"meta_{tl}.json")))
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=2)
def info(f, text):
    a, sr = sf.read(f, dtype="float32"); a = a.mean(1) if a.ndim > 1 else a
    p = parselmouth.Sound(a.astype(np.float64), sr).to_pitch(time_step=.01, pitch_floor=70, pitch_ceiling=550).selected_array["frequency"]; p = p[p > 0]
    st = 12 * np.log2(p / np.median(p)) if len(p) else np.zeros(1)
    segs, _ = m.transcribe(resample_poly(a, 16000, sr).astype(np.float32), language=tl, beam_size=5, without_timestamps=True)
    h = " ".join(s.text for s in segs).strip(); hn = [NUM.get(x, x) for x in norm(h)]
    return dict(f=f, heard=h, wer=round(wer(norm(text), hn), 3), f0=round(float(np.median(p))) if len(p) else 0, rng=round(float(np.percentile(st, 95) - np.percentile(st, 5)), 1), dur=round(len(a) / sr, 2))
R = {}
for k, v in meta.items():
    if k.startswith("_") or not k.startswith(pfx): continue
    tried = [info(os.path.join(d, "qwen_cl", k + ".wav"), v["text"])]
    if tried[0]["wer"] > 0:
        order = np.argsort(v.get("takes") or [])
        for i in order:
            f = os.path.join(d, "qwen_cl_all", f"{k}__{i}.wav")
            if os.path.exists(f):
                tried.append(info(f, v["text"]))
                if tried[-1]["wer"] == 0: break
    best = min(tried, key=lambda r: r["wer"])
    R[k] = dict(text=v["text"], pick=best, n_tried=len(tried), first_ok=tried[0]["wer"] == 0, tried=tried)
    print(k, v["text"], "|", best["heard"], best["wer"], best["f0"], best["rng"], len(tried), flush=True)
json.dump(R, open(out, "w"), ensure_ascii=False, indent=1)
