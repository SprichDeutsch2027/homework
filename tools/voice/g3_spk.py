# Sprich-Stimme, Г3+ (24.12): одинаков ли голос во всех записях — «тот же человек» по модели голоса ECAPA (speechbrain/spkrec-ecapa-voxceleb, Apache 2.0, карточка сверена 24.12).
#   python3 tools/voice/g3_spk.py OUT [модели через запятую] [--refs DIR]  → OUT/g3_spk.json + таблица
#   У каждой записи — сходство (косинус) с «середины» голоса той же модели (f / m отдельно) и, с --refs, с образцом клона ref_<язык>_<f|m>.wav.
#   «Чужие» — записи, где сходство с серединой < медиана − 0,15 (на слух — другой тембр, «другой человек»). Записи короче 1,5 с (отдельные слова) — отдельно: у коротких мера шумная.
#   24.12, тема 1 DE (174 записи): фразы — сходство с серединой у v2 0,80–0,83 (мин 0,61), у сайта 0,67–0,76 (мин 0,47): «другого человека» среди фраз нет ни у кого, v2 ровнее.
import glob, json, os, sys
import numpy as np, soundfile as sf, torch

def load_model():
    from speechbrain.inference.speaker import EncoderClassifier
    return EncoderClassifier.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb", savedir=os.path.expanduser("~/.cache/sb_ecapa"), run_opts={"device": "cpu"})

def emb(m, path):
    a, sr = sf.read(path, dtype="float32"); a = a if a.ndim == 1 else a.mean(1)
    if sr != 16000:
        from scipy.signal import resample_poly
        a = resample_poly(a, 16000, sr).astype(np.float32)
    with torch.no_grad(): e = m.encode_batch(torch.from_numpy(a)[None])[0, 0].numpy()
    return e / (np.linalg.norm(e) + 1e-9), len(a) / 16000

def main():
    a = sys.argv[1:]; out = a[0]; refs = a[a.index("--refs") + 1] if "--refs" in a else None
    pos = [x for x in a[1:] if not x.startswith("--") and x != refs]
    models = pos[0].split(",") if pos else sorted(d for d in os.listdir(out) if os.path.isdir(os.path.join(out, d)))
    torch.set_num_threads(int(os.environ.get("THREADS", "2"))); M = load_model(); res = {}
    R = {}
    if refs:
        for p in glob.glob(os.path.join(refs, "ref_*_*.wav")):
            k = os.path.basename(p)[4:-4]; R[k] = emb(M, p)[0]
    print("| голос | язык | f/m | записей | сходство с серединой: медиана | мин | «чужие» (фразы) | «чужие» (короткие слова) | сходство с образцом |\n|---|---|---|---|---|---|---|---|---|")
    for m in models:
        for mp in glob.glob(os.path.join(out, m, "meta_*.json")):
            tl = mp[-7:-5]; meta = json.load(open(mp)); E = {}
            for iid, it in meta.items():
                if iid.startswith("_") or not isinstance(it, dict): continue
                f = os.path.join(out, m, iid + ".wav")
                if os.path.exists(f): E[iid] = (it.get("voice", "f"), *emb(M, f), it.get("text", ""))
            for v in ("f", "m"):
                ids = [i for i in E if E[i][0] == v]
                if not ids: continue
                X = np.stack([E[i][1] for i in ids]); c = X.mean(0); c /= np.linalg.norm(c); s = X @ c; med = float(np.median(s))
                rs = X @ R[f"{tl}_{v}"] if f"{tl}_{v}" in R else None
                rows = []
                for j, i in enumerate(ids):
                    short = E[i][2] < 1.5
                    rows.append({"id": i, "text": E[i][3], "dur": round(E[i][2], 2), "sim": round(float(s[j]), 3), "ref": round(float(rs[j]), 3) if rs is not None else None,
                                 "odd": bool(s[j] < med - 0.15), "short": short})
                res[f"{m}/{tl}/{v}"] = rows
                op = [r for r in rows if r["odd"] and not r["short"]]; os_ = [r for r in rows if r["odd"] and r["short"]]
                print(f"| {m} | {tl} | {v} | {len(ids)} | {med:.3f} | {float(s.min()):.3f} | {len(op)} | {len(os_)} | {('%.3f' % float(np.median(rs))) if rs is not None else '—'} |")
    json.dump(res, open(os.path.join(out, "g3_spk.json"), "w"), ensure_ascii=False, indent=0)
    for k, rows in res.items():
        odd = [r for r in rows if r["odd"]]
        if odd: print(k, "«чужие»:", "; ".join(f"{r['text'][:40]} ({r['sim']})" for r in sorted(odd, key=lambda r: r["sim"])[:8]))

if __name__ == "__main__":
    main()
