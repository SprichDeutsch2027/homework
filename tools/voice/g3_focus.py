# Sprich-Stimme, живость (26.12, вечер): выделено ли главное слово реплики. python3 tools/voice/g3_focus.py DIR LIST.json OUT.json
#   LIST — [[id, текст, голос, уровень, главное слово], …] (g3_lists/en_foc_P.json / en_foc_E.json); DIR — артефакты g3-foc* (выбранный дубль + *_all).
#   Слова и их время — Whisper turbo (word_timestamps); у каждого слова: пик высоты (пт к медиане реплики), громкость (дБ к медиане слов), длина на букву.
#   Выделенность слова z = z(высота) + z(громкость) + z(длина) среди слов реплики; итог: «главное слово — самое выделенное» (доля) и средний z главного слова;
#   + узнано точно (turbo, без учёта регистра), чтобы ЗАГЛАВНЫЕ не читались по буквам.
import sys, json, glob, os, re, difflib
import numpy as np, soundfile as sf, parselmouth
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
NUM = {"1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine", "10": "ten", "12": "twelve", "20": "twenty"}
def n(w): w = re.sub(r"[^\w']", "", w.lower().replace("’", "'")); return NUM.get(w, w)

def feats(a, sr, words):
    snd = parselmouth.Sound(np.asarray(a, np.float64), sampling_frequency=sr)
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=450); f0 = p.selected_array["frequency"]; tt = p.xs()
    v = f0[f0 > 0]; med = np.median(v) if len(v) else 100.0
    out = []
    for w in words:
        m = (tt >= w["s"]) & (tt <= w["e"]); fw = f0[m]; fw = fw[fw > 0]
        seg = a[int(w["s"] * sr):max(int(w["e"] * sr), int(w["s"] * sr) + 1)]
        db = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-6)
        out.append({"w": w["w"], "pk": float(12 * np.log2(np.max(fw) / med)) if len(fw) else None, "db": float(db),
                    "dl": (w["e"] - w["s"]) / max(1, len(n(w["w"])))})
    return out

def z(vals):
    x = np.array([np.nan if v is None else v for v in vals], float); s = np.nanstd(x)
    return np.nan_to_num((x - np.nanmean(x)) / s if s > 0 else x * 0)

def prom(fs):
    if len(fs) < 2: return [0.0] * len(fs)
    dbm = np.median([f["db"] for f in fs])
    return list(z([f["pk"] for f in fs]) + z([f["db"] - dbm for f in fs]) + z([f["dl"] for f in fs]))

if __name__ == "__main__":
    d, lst, out = sys.argv[1:4]
    M = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=2)
    R = json.load(open(out)) if os.path.exists(out) else {}
    for iid, text, v, lv, foc in json.load(open(lst)):
        if iid in R: continue
        ch = [f for f in glob.glob(f"{d}/**/{iid}.wav", recursive=True) if "_all" not in f]
        tk = sorted(glob.glob(f"{d}/**/*_all/{iid}__*.wav", recursive=True))
        if not ch: print("нет", iid); continue
        row = {"text": text, "foc": foc, "takes": []}
        for f in ch[:1] + tk:
            a, sr = sf.read(f, dtype="float32")
            if a.ndim > 1: a = a.mean(1)
            a16 = resample_poly(a, 16000, sr).astype(np.float32) if sr != 16000 else a
            seg, _ = M.transcribe(a16, language="en", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
            ws = [{"w": w.word.strip(), "s": w.start, "e": w.end} for s in seg for w in s.words]
            heard = " ".join(w["w"] for w in ws)
            ok = [n(x) for x in heard.split()] == [n(x) for x in re.sub(r"[–—]", " ", text).split()]
            fs = feats(a, sr, ws); pr = prom(fs)
            hn = [n(w["w"]) for w in ws]
            k = hn.index(n(foc)) if n(foc) in hn else None
            if k is None:
                c = difflib.get_close_matches(n(foc), hn, 1, 0.6); k = hn.index(c[0]) if c else None
            r = {"f": os.path.relpath(f, d), "heard": heard, "ok": ok, "k": k,
                 "z_foc": None if k is None else round(float(pr[k]), 2),
                 "top": None if k is None else bool(int(np.argmax(pr)) == k),
                 "pk_foc": None if k is None else fs[k]["pk"]}
            if f == ch[0]: row["chosen"] = r
            else: row["takes"].append(r)
        R[iid] = row; json.dump(R, open(out, "w"), ensure_ascii=False, indent=0); print(iid, row["chosen"]["z_foc"], row["chosen"]["top"], flush=True)
    # итог
    def S(rs):
        zz = [r["z_foc"] for r in rs if r["z_foc"] is not None]
        return {"n": len(rs), "ok": sum(r["ok"] for r in rs), "top": sum(bool(r["top"]) for r in rs), "z_mean": round(float(np.mean(zz)), 2) if zz else None}
    print(json.dumps({"chosen": S([r["chosen"] for r in R.values()]), "all_takes": S([t for r in R.values() for t in r["takes"]])}, ensure_ascii=False))
