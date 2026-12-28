# Sprich-Stimme, живость (28.12, запуск 19:20): главное слово — критерий 5 карты «живого голоса».
# Проба: ответ озвучен ОТДЕЛЬНО (как сейчас на сайте) против ответа, озвученного ВМЕСТЕ с вопросом (вопрос потом отрезается).
#   python3 tools/voice/g3_qa.py ALONE_DIR JOINT_DIR META.json OUT.json [--cut CUTDIR]
#   ALONE_DIR / JOINT_DIR — артефакты g3-qa_alone_* / g3-qa_joint_* (выбранный дубль + qwen_cl_all/<id>__<n>.wav);
#   META — g3_lists/qa_focus_281226.json {id: {q, a, foc, tl}}.
# Слова и время — Whisper large-v3-turbo (word_timestamps). У каждого слова ответа: пик высоты, громкость, длина на букву
# (как g3_focus.py); выделенность z = сумма трёх z среди слов ответа. Итог: главное слово — самое выделенное (доля дублей),
# средний z главного слова, длина главного слова к медиане остальных, узнано точно.
import sys, json, glob, os, re, difflib
import numpy as np, soundfile as sf, parselmouth
from scipy.signal import resample_poly
from faster_whisper import WhisperModel

NUM = {"de": {"9": "neun", "2": "zwei"}, "en": {"9": "nine", "2": "two"}}
def nrm(w, tl): w = re.sub(r"[^\w']", "", w.lower().replace("’", "'")); return NUM[tl].get(w, w)
def toks(t, tl): return [x for x in (nrm(w, tl) for w in t.split()) if x]

def feats(a, sr, words, tl):
    snd = parselmouth.Sound(np.asarray(a, np.float64), sampling_frequency=sr)
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=450); f0 = p.selected_array["frequency"]; tt = p.xs()
    v = f0[f0 > 0]; med = np.median(v) if len(v) else 100.0
    out = []
    for w in words:
        m = (tt >= w["s"]) & (tt <= w["e"]); fw = f0[m]; fw = fw[fw > 0]
        seg = a[int(w["s"] * sr):max(int(w["e"] * sr), int(w["s"] * sr) + 1)]
        out.append({"w": w["w"], "pk": float(12 * np.log2(np.max(fw) / med)) if len(fw) else None,
                    "db": float(20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-6)), "d": w["e"] - w["s"],
                    "dl": (w["e"] - w["s"]) / max(1, len(nrm(w["w"], tl)))})
    return out

def z(vals):
    x = np.array([np.nan if v is None else v for v in vals], float); s = np.nanstd(x)
    return np.nan_to_num((x - np.nanmean(x)) / s if s > 0 else x * 0)

def prom(fs):
    if len(fs) < 2: return [0.0] * len(fs)
    dbm = np.median([f["db"] for f in fs])
    return list(z([f["pk"] for f in fs]) + z([f["db"] - dbm for f in fs]) + z([f["dl"] for f in fs]))

def tr(M, a, sr, tl):
    a16 = resample_poly(a, 16000, sr).astype(np.float32) if sr != 16000 else a
    seg, _ = M.transcribe(a16, language=tl, beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    return [{"w": w.word.strip(), "s": w.start, "e": w.end} for s in seg for w in s.words]

def cut_answer(M, a, sr, q, tl):
    """Отрезать вопрос: граница — тишина между последним словом вопроса и первым словом ответа (по Whisper + минимум громкости)."""
    ws = tr(M, a, sr, tl); got = [nrm(w["w"], tl) for w in ws]; nq = len(toks(q, tl))
    sm = difflib.SequenceMatcher(None, toks(q, tl) + ["\x00"], got, autojunk=False)
    j = None
    for blk in sm.get_matching_blocks():      # последнее слово вопроса → его место у Whisper
        if blk.a <= nq - 1 < blk.a + blk.size: j = blk.b + (nq - 1 - blk.a)
    if j is None or j + 1 >= len(ws): return None, ws
    lo, hi = ws[j]["e"], max(ws[j + 1]["s"], ws[j]["e"] + 0.02)
    lo, hi = max(0, lo - 0.05), hi + 0.05
    fr = int(0.01 * sr); i0, i1 = int(lo * sr), int(hi * sr)
    en = [np.sqrt(np.mean(a[k:k + fr] ** 2)) for k in range(i0, max(i0 + fr, i1 - fr), fr)]
    c = i0 + int(np.argmin(en)) * fr + fr // 2
    b = a[c:].copy(); n = min(len(b), int(0.01 * sr)); b[:n] *= np.linspace(0, 1, n)      # 10 мс нарастания
    return b, ws

def analyse(M, a, sr, it):
    tl = it["tl"]; ws = tr(M, a, sr, tl); got = [nrm(w["w"], tl) for w in ws]
    ok = got == toks(it["a"], tl)
    fs = feats(a, sr, ws, tl); pr = prom(fs); f = nrm(it["foc"], tl)
    fi = [k for k, g in enumerate(got) if g == f]
    if not fi or len(fs) < 2: return {"ok": ok, "said": " ".join(w["w"] for w in ws), "foc_found": False}
    k = fi[0]; oth = [x["d"] for i, x in enumerate(fs) if i != k]
    return {"ok": ok, "said": " ".join(w["w"] for w in ws), "foc_found": True, "z": round(float(pr[k]), 3),
            "top": int(np.argmax(pr)) == k, "first_top": int(np.argmax(pr)) == 0,
            "dur": round(fs[k]["d"], 3), "dur_rel": round(fs[k]["d"] / np.median(oth), 3),
            "pk": None if fs[k]["pk"] is None else round(fs[k]["pk"], 2), "len_s": round(len(a) / sr, 2)}

def takes(d, iid):
    tk = sorted(glob.glob(f"{d}/**/*_all/{iid}__*.wav", recursive=True))
    return tk or [f for f in glob.glob(f"{d}/**/{iid}.wav", recursive=True) if "_all" not in f][:1]

def load(f):
    a, sr = sf.read(f, dtype="float32")
    return (a.mean(1) if a.ndim > 1 else a), sr

if __name__ == "__main__":
    da, dj, meta, out = sys.argv[1:5]; cd = sys.argv[sys.argv.index("--cut") + 1] if "--cut" in sys.argv else None
    M = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "2")))
    meta = json.load(open(meta)); R = json.load(open(out)) if os.path.exists(out) else {}
    for iid, it in meta.items():
        if iid in R: continue
        row = {"alone": [], "joint": []}
        for f in takes(da, iid):
            a, sr = load(f); row["alone"].append(dict(analyse(M, a, sr, it), f=os.path.basename(f)))
        for f in takes(dj, iid):
            a, sr = load(f); b, _ = cut_answer(M, a, sr, it["q"], it["tl"])
            if b is None: row["joint"].append({"f": os.path.basename(f), "cut_fail": True}); continue
            if cd: os.makedirs(cd, exist_ok=True); sf.write(os.path.join(cd, os.path.basename(f)), b, sr)
            row["joint"].append(dict(analyse(M, b, sr, it), f=os.path.basename(f)))
        R[iid] = row; json.dump(R, open(out, "w"), ensure_ascii=False, indent=1); print(iid, it["foc"],
            [(x.get("z"), x.get("top")) for x in row["alone"]], [(x.get("z"), x.get("top")) for x in row["joint"]], flush=True)
    # итог
    from scipy.stats import wilcoxon
    for tl in ("de", "en"):
        for v in ("f", "m", ""):
            ids = [i for i in R if meta[i]["tl"] == tl and (not v or i.endswith(v))]
            line = [f"{tl} {v or 'все'}"]
            per = {}
            for c in ("alone", "joint"):
                xs = [x for i in ids for x in R[i][c] if x.get("foc_found") and x.get("ok")]
                allx = [x for i in ids for x in R[i][c]]
                per[c] = {i: np.mean([x["z"] for x in R[i][c] if x.get("foc_found") and x.get("ok")] or [np.nan]) for i in ids}
                line.append(f"{c}: верно {sum(1 for x in allx if x.get('ok'))}/{len(allx)}, главное — самое выделенное {sum(x['top'] for x in xs)}/{len(xs)}, "
                            f"первое — самое выделенное {sum(x['first_top'] for x in xs)}/{len(xs)}, z {np.mean([x['z'] for x in xs]):.2f}, "
                            f"длина гл. слова к остальным {np.median([x['dur_rel'] for x in xs]):.2f}")
            pa = [(per['alone'][i], per['joint'][i]) for i in ids if not np.isnan(per['alone'][i]) and not np.isnan(per['joint'][i])]
            if len(pa) >= 6:
                d = [b - a for a, b in pa]; line.append(f"пар {len(pa)}, z лучше у вместе {sum(x > 0 for x in d)}, p {wilcoxon(d).pvalue:.3f}")
            print(" | ".join(line))
