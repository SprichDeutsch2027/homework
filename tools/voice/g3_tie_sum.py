# Sprich-Stimme (27.12): проба TIE=1 (при равной разборчивости — дубль с размахом мелодики ближе к дикторам) против без него.
#   python3 tools/voice/g3_tie_sum.py LIST.json OUT.json метка=папка_wav … → по метке: узнано точно (Whisper turbo), размах мелодики (p90−p10, пт), голос дальше 3 пт (g3_guard.shift), конец утверждения падает
import sys, os, json, re
import numpy as np, soundfile as sf, parselmouth
from scipy.signal import resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from g3_guard import shift
from g3_synth import final_rise
from faster_whisper import WhisperModel
def n(s): return " ".join(re.sub(r"[^\w\s']", " ", s.lower().replace("’", "'").replace("ß", "ss")).split())
def rng(a, sr):
    p = parselmouth.Sound(np.asarray(a, np.float64), sampling_frequency=sr).to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=450).selected_array["frequency"]; v = p[p > 0]
    return float(12 * np.log2(np.percentile(v, 90) / np.percentile(v, 10))) if len(v) > 10 else None
L, out = json.load(open(sys.argv[1])), sys.argv[2]; tl = L[0][0][:2]; M = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=2); R = {}
for arg in sys.argv[3:]:
    lab, d = arg.split("=", 1); rows = []
    for iid, text, v, *_ in L:
        f = os.path.join(d, iid + ".wav")
        if not os.path.exists(f): continue
        a, sr = sf.read(f, dtype="float32"); a = a.mean(1) if a.ndim > 1 else a
        seg, _ = M.transcribe(resample_poly(a, 16000, sr).astype(np.float32), language=tl, beam_size=5, without_timestamps=True)
        h = " ".join(s.text for s in seg).strip(); s = shift(a, sr, tl, v)
        rows.append({"id": iid, "ok": n(h) == n(text), "heard": h, "rng": rng(a, sr), "shift": s, "end": final_rise(a, sr) if text.rstrip()[-1:] == "." else None})
    rr = [r["rng"] for r in rows if r["rng"]]; en = [r["end"] for r in rows if r["end"] is not None]
    R[lab] = {"n": len(rows), "ok": sum(r["ok"] for r in rows), "rng": round(float(np.mean(rr)), 2), "far3": sum(1 for r in rows if r["shift"] is not None and abs(r["shift"]) > 3),
              "end_fall": f"{sum(e <= -1 for e in en)} из {len(en)}", "rows": rows}
    print(lab, {k: v for k, v in R[lab].items() if k != "rows"}, flush=True)
json.dump(R, open(out, "w"), ensure_ascii=False, indent=0)
