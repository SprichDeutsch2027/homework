# Итог пробы «главное слово» (g3_qa.py): по каждой паре «вопрос — ответ» — среднее по верным дублям, затем разница «вместе − отдельно» по парам (Уилкоксон).
#   python3 tools/voice/g3_qa_sum.py RES.json META.json [OUT.json]
import json, sys
import numpy as np
from scipy.stats import wilcoxon
R = json.load(open(sys.argv[1])); meta = json.load(open(sys.argv[2])); out = {}
def mean(xs, k): v = [x[k] for x in xs if x.get("foc_found") and x.get("ok") and x.get(k) is not None]; return float(np.mean(v)) if v else np.nan
for tl in ("de", "en"):
    for v in ("f", "m", "fm"):
        ids = [i for i in R if meta[i]["tl"] == tl and i[-1] in v]
        if not ids: continue
        row = {}
        for c in ("alone", "joint"):
            allx = [x for i in ids for x in R[i][c]]; xs = [x for x in allx if x.get("foc_found") and x.get("ok")]
            row[c] = {"верно": f"{sum(1 for x in allx if x.get('ok'))}/{len(allx)}", "главное — самое выделенное": f"{sum(x['top'] for x in xs)}/{len(xs)}",
                      "первое слово — самое выделенное": f"{sum(x['first_top'] for x in xs)}/{len(xs)}",
                      "z": round(float(np.mean([x['z'] for x in xs])), 2), "длина к остальным": round(float(np.median([x['dur_rel'] for x in xs])), 2),
                      "пик высоты, пт": round(float(np.nanmedian([x['pk'] if x['pk'] is not None else np.nan for x in xs])), 2)}
        for k, nm in (("z", "z"), ("dur_rel", "длина"), ("pk", "пик")):
            pa = [(mean(R[i]["alone"], k), mean(R[i]["joint"], k)) for i in ids]; pa = [p for p in pa if not np.isnan(p[0]) and not np.isnan(p[1])]
            d = [b - a for a, b in pa]
            row[f"пары {nm}"] = {"пар": len(pa), "вместе больше": sum(x > 0 for x in d), "медиана разницы": round(float(np.median(d)), 3), "p": round(float(wilcoxon(d).pvalue), 3) if len(d) >= 6 else None}
        out[f"{tl} {v}"] = row; print(tl, v, json.dumps(row, ensure_ascii=False))
if len(sys.argv) > 3: json.dump(out, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
