# Образцы настроения того же голоса из дублей v5: python3 emo_pick.py DIR mood(sym|joy) g OUTREFDIR
import json, os, re, sys, glob
import numpy as np, soundfile as sf, parselmouth
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
d, mood, g, outd = sys.argv[1:5]
norm = lambda s: re.sub(r"[^\wäöüß ]", " ", s.lower()).split()
syl = lambda s: len(re.findall(r"[aeiouäöüy]+", s.lower()))
meta = json.load(open(f"{d}/qwen_cl/meta_de.json"))
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=2)
def feat(f, text):
    a, sr = sf.read(f, dtype="float32"); snd = parselmouth.Sound(a.astype(np.float64), sr)
    p = snd.to_pitch(time_step=.01, pitch_floor=70, pitch_ceiling=450).selected_array["frequency"]; v = np.flatnonzero(p > 0); pv = p[v]
    ii = snd.to_intensity(time_step=.01).values[0]; sp = np.flatnonzero(ii > ii.max() - 30); span = (sp[-1] - sp[0]) * .01 if len(sp) else len(a) / sr
    st = 12 * np.log2(pv / np.median(pv)); end = float(np.median(st[-12:]) - np.median(st)) if len(st) > 20 else 0
    return dict(tempo=syl(text) / max(span, .3), f0=float(np.median(pv)), rng=float(np.percentile(st, 95) - np.percentile(st, 5)), end=end, dur=len(a) / sr)
rows = []
for k, v in meta.items():
    if k.startswith("_"): continue
    for f in sorted(glob.glob(f"{d}/qwen_cl_all/{k}__*.wav")):
        r = feat(f, v["text"]); r.update(k=k, f=f, text=v["text"]); rows.append(r)
F0 = np.median([r["f0"] for r in rows]); T = np.median([r["tempo"] for r in rows]); RG = np.median([r["rng"] for r in rows])
for r in rows:
    r["f0st"] = 12 * np.log2(r["f0"] / F0)
    s = (r["tempo"] / T - 1) * 5 + r["f0st"] / 2 + (r["rng"] - RG) / 3      # больше — бодрее
    r["score"] = -s if mood == "sym" else s
rows.sort(key=lambda r: -r["score"]); chosen, used = [], set()
for r in rows:
    if r["k"] in used or len(chosen) >= 3: continue
    if not (float(__import__("os").environ.get("F0MIN", -4)) <= r["f0st"] <= 3.5 and r["rng"] <= 18 and abs(r["end"]) <= 9): continue      # без сбоев высоты и «другого человека» (25.12: голос выше — почти другой)
    a, sr = sf.read(r["f"], dtype="float32")
    segs, _ = m.transcribe(resample_poly(a, 16000, sr).astype(np.float32), language="de", beam_size=5, without_timestamps=True)
    h = " ".join(s.text for s in segs)
    if norm(h) != norm(r["text"]): print("skip", r["k"], h); continue
    chosen.append(r); used.add(r["k"])
os.makedirs(outd, exist_ok=True); sr = 24000
z = np.concatenate([np.concatenate([sf.read(r["f"], dtype="float32")[0], np.zeros(int(.45 * sr), np.float32)]) for r in chosen])
sf.write(f"{outd}/ref_de_{g}.wav", z, sr); open(f"{outd}/ref_de_{g}.txt", "w").write(" ".join(r["text"] for r in chosen))
allm = {q: round(float(np.median([r[q] for r in rows])), 2) for q in ("tempo", "f0", "rng", "end")}
pick = [{q: (round(r[q], 2) if isinstance(r[q], float) else r[q]) for q in ("k", "text", "tempo", "f0", "rng", "end", "score")} for r in chosen]
print(json.dumps(dict(all=allm, pick=pick), ensure_ascii=False))
json.dump(dict(all=allm, pick=pick), open(f"{outd}/pick_{g}.json", "w"), ensure_ascii=False, indent=1)
