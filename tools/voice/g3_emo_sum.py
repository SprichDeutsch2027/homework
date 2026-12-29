import json, sys, numpy as np
from scipy.stats import wilcoxon
R = {}
for f in sys.argv[1:]: R.update(json.load(open(f)))
out = {}
for mood, ab in (("sym", "lb"), ("joy", "la")):
    for g in "fm":
        A = {k.split("|")[1]: v for k, v in R.items() if k.startswith(f"emo2_v5_{g}|de_{ab}")}
        B = {k.split("|")[1]: v for k, v in R.items() if k.startswith(f"emo2_{mood}_{g}|de_{ab}")}
        ks = sorted(set(A) & set(B)); row = {"n": len(ks)}
        for q in ("tempo", "f0", "rng", "end", "spk"):
            a = np.array([A[k][q] for k in ks]); b = np.array([B[k][q] for k in ks])
            try: p = wilcoxon(a, b).pvalue
            except Exception: p = 1
            row[q] = [round(float(np.median(a)), 2), round(float(np.median(b)), 2), round(float(p), 3)]
        row["ok"] = [sum(A[k]["ok"] for k in ks), sum(B[k]["ok"] for k in ks)]
        row["bad"] = [(k, B[k]["heard"]) for k in ks if not B[k]["ok"]] + [("v5:" + k, A[k]["heard"]) for k in ks if not A[k]["ok"]]
        out[f"{mood}_{g}"] = row; print(mood, g, json.dumps(row, ensure_ascii=False))
json.dump(out, open(__import__("os").environ.get("OUT", "g3_emo_291226.json"), "w"), ensure_ascii=False, indent=1)
