# Sprich-Stimme (30.12): оценка голосов VoxCPM2 по описанию (g3_vox.py design) — слова (Whisper turbo), высота, размах, темп, согласные (фронт, грязь), мелкие признаки А1–А5 (g3_micro.py).
#   python3 g3_vox_design_eval.py OUT.json ПАПКА…      в папке — design_<КЛЮЧ>.json и <КЛЮЧ><описание>_<дубль>.wav; язык — en, если ключ начинается с «e», иначе de
import glob, json, os, re, sys
import numpy as np, parselmouth
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from g3_cons import load, cons
from g3_micro import feats
from g3_whisper_check import norm, wer
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
W = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=2)
O = sys.argv[1]; R = json.load(open(O)) if os.path.exists(O) else {}
syl = lambda s: len(re.findall(r"[aeiouäöüy]+", s.lower()))
for d in sys.argv[2:]:
    for dj in glob.glob(d + "/design_*.json"):
        key = os.path.basename(dj)[7:-5]; D = json.load(open(dj)); T = D["text"]; tl = "en" if key.startswith("e") else "de"
        for f in sorted(glob.glob(f"{d}/{key}[0-9]_*.wav")):
            n = os.path.basename(f)[:-4]
            if n in R: continue
            x = load(f); h = " ".join(s.text for s in W.transcribe(resample_poly(x, 2, 3).astype("float32"), language=tl, beam_size=5, without_timestamps=True)[0]).strip()
            s = parselmouth.Sound(x, 24000); p = s.to_pitch(time_step=.01, pitch_floor=65, pitch_ceiling=500).selected_array["frequency"]; p = p[p > 0]
            st = 12 * np.log2(p / np.median(p)); I = s.to_intensity(time_step=.01).values[0]; c = cons(x)
            try: m = feats(x, T)
            except Exception: m = {}
            R[n] = dict(key=key, desc=D["voices"][int(n[len(key)])], f=os.path.abspath(f), heard=h, wer=wer(norm(T), norm(h)), dur=len(x) / 24000, f0=float(np.median(p)),
                        rng=float(np.percentile(st, 95) - np.percentile(st, 5)), tempo=syl(T) / max(.3, (I > I.max() - 25).sum() * .01), front=float(c[0]), hiss=float(c[1]),
                        **{k: m.get(k) for k in ("effort", "lift", "glide", "jit", "creak", "shim")})
            json.dump(R, open(O, "w"), ensure_ascii=False, indent=0); print(n, round(R[n]["wer"], 3), round(R[n]["f0"]), flush=True)
