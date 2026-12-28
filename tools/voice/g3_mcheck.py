# Sprich-Stimme (28.12, запуск 19:20): проверка самой меры «расстояние до человека» на слух.
# Один голос (m6, v6 без обучения), одни предложения, два верных дубля: «ближе к чтецам Tatoeba» (меньше расстояние)
# и «самый выразительный» (больше перепад громкости dyn + движение мелодики move). Если преподаватель выбирает
# выразительный — нормы Tatoeba (спокойное чтение) ведут не туда и выбор дубля HUMAN=1 надо менять.
#   python3 tools/voice/g3_mcheck.py OUT.json FEATS1.json [FEATS2.json …]      FEATS — hfeat-fw_base_* (run 52263944511)
import json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from g3_hsel import dist, NORMS
N = json.load(open(NORMS))["de"]
nrm = lambda t: re.sub(r"[^\w ]", "", t.lower()).split()
USED = {v["id"] for f in ("key_281226.json", "key2_281226.json") for v in json.load(open(os.path.join(HERE, "ft_page", f))).values()}
F = {}
for fn in sys.argv[2:]: F.update(json.load(open(fn)))
T = {}
for k, r in F.items():
    if "__" not in k: continue
    iid = k.split("/")[-1].split("__")[0]
    if r.get("heard") is None or nrm(r["heard"]) != nrm(r["text"]): continue
    T.setdefault(iid, []).append((k.split("/")[-1], r))
allv = [r["f"] for v in T.values() for _, r in v]
mu = {x: np.mean([f[x] for f in allv]) for x in ("dyn", "move")}; sd = {x: np.std([f[x] for f in allv]) for x in ("dyn", "move")}
ex = lambda f: (f["dyn"] - mu["dyn"]) / sd["dyn"] + (f["move"] - mu["move"]) / sd["move"]
rows = []
for iid, v in T.items():
    if len(v) < 2 or iid in USED: continue
    text = v[0][1]["text"]
    if len(text.split()) < 5: continue
    d = sorted(v, key=lambda t: dist(t[1]["f"], text, N))
    a = d[0]; b = max((t for t in v if t[0] != a[0]), key=lambda t: ex(t[1]["f"]))
    if ex(b[1]["f"]) <= ex(a[1]["f"]): continue
    rows.append({"id": iid, "text": text, "close": a[0], "expr": b[0],
                 "dist": [round(dist(a[1]["f"], text, N), 3), round(dist(b[1]["f"], text, N), 3)],
                 "ex": [round(ex(a[1]["f"]), 2), round(ex(b[1]["f"]), 2)],
                 "dyn": [round(a[1]["f"]["dyn"], 1), round(b[1]["f"]["dyn"], 1)], "move": [round(a[1]["f"]["move"], 1), round(b[1]["f"]["move"], 1)],
                 "rate": [a[1]["f"]["rate"], b[1]["f"]["rate"]]})
rows.sort(key=lambda r: -(r["ex"][1] - r["ex"][0]))
pick = [r for r in rows if r["dist"][1] - r["dist"][0] >= 0.15][:6]      # 6 самых сильных различий, расстояние различается заметно
json.dump({"pick": pick, "all": rows, "_note": "close — ближе к чтецам Tatoeba, expr — выразительнее (dyn + move); голос m6, run 52259633632"},
          open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
print(len(rows), "кандидатов")
for r in pick: print(r["id"], r["text"], r["dist"], r["ex"], r["dyn"], r["move"])
