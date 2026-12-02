#!/usr/bin/env python3
"""Sprich-Kern, шаг 4: отбор тем Грамматики — какие из найденных правилами тем показать и какая главная.

Кандидаты (tools/kern/gr_cands.js) → две маленькие логистические модели, обученные ТОЛЬКО на половине dev эталонов:
  1) «покажем ли тему»: вес темы по силе находки (4 ступени) + подавление другой сильной темой (пары, встречающиеся ≥ 4 раз) + число сильных тем;
  2) «главная ли тема»: вес темы по силе находки.
Порог и наибольшее число тем подбираются перекрёстной проверкой на dev. Итог — таблица TUNE в kerngr.js (между /*TUNE{*/ и /*}TUNE*/).

  node tools/kern/gr_cands.js /tmp/kern/gr_cands.json
  python3 tools/kern/gr_tune.py /tmp/kern/gr_cands.json [--write]      (--write — записать таблицу в kerngr.js)
"""
import sys, json, math, collections, re, os
import numpy as np
from sklearn.linear_model import LogisticRegression

SRC = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "/tmp/kern/gr_cands.json"
WRITE = "--write" in sys.argv
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
D = json.load(open(SRC))


def bucket(w):
    return 0 if w < 1 else 1 if w < 2 else 2 if w < 2.75 else 3


def cands(x):
    c = {k: v for k, v in x["c"].items() if not k.startswith("_")}
    if "adj_none" in c:                        # как в kerngr.js: прилагательное без артикля — тема adj_der
        if "adj_ein" not in c and "adj_der" not in c: c["adj_der"] = c["adj_none"]
        del c["adj_none"]
    return c


def feats(c, t, pairs):
    f = {f"b:{t}:{bucket(c[t])}": 1.0}
    strong = [o for o, w in c.items() if o != t and w >= 2]
    for o in strong:
        if (t, o) in pairs: f[f"s:{t}:{o}"] = 1.0
    f["k"] = len(strong) / 4
    return f


TOPICS = {tl: [t["id"] for t in json.load(open(os.path.join(ROOT, f"words/data/gram/{tl}.json"), encoding="utf-8"))] for tl in ("de", "en")}
PRIOR = {3: (1.0, 0.5), 2: (1.0, 1.0)}
# «ядерные» темы: время, залог, наклонение, строй предложения — при уверенной находке (сила ≥ 2,75) показываем всегда;
# в эталонах A1–A2 они редки, и модель отбора их недооценивает, а ученику в тексте B1 они важнее артиклей. То же — CORE в kerngr.js.
CORE = {"de": set("perfekt praeteritum plusquam passiv passiv2 futur konj1 konj2 konj2_verg zu_inf relativ indirekt wenn_als n_dekl genitiv zweiteilig partizip verb_praep war_hatte lassen damit_um indem gegensatz folge passiversatz modal_subj nvv".split()),
        "en": set("past pastirr presperf pastcont continuous future passive relative cond1 cond2 cond3 mixed reported ppc used_to wish causative inversion tags deduction future_perf participle cleft so_neither contrast permission purpose too_enough so_such".split())}      # априорные примеры для каждой темы: сила находки → (вес «показать», вес «не показывать»)


def fit(X, y, C, sw=None):
    keys = sorted({k for f in X for k in f}); ki = {k: i for i, k in enumerate(keys)}
    A = np.zeros((len(X), len(keys)))
    for r, f in enumerate(X):
        for k, v in f.items(): A[r, ki[k]] = v
    m = LogisticRegression(C=C, max_iter=2000).fit(A, y, sample_weight=sw)
    return {k: float(m.coef_[0][i]) for k, i in ki.items()}, float(m.intercept_[0])


def prob(W, b, f):
    z = b + sum(W.get(k, 0) * v for k, v in f.items())
    return 1 / (1 + math.exp(-z))


def train(S, C=1.0, tl="de"):
    co = collections.Counter()
    for x in S:
        c = cands(x)
        for t in c:
            for o, w in c.items():
                if o != t and w >= 2: co[(t, o)] += 1
    pairs = {p for p, n in co.items() if n >= 4}
    X, y, Xf, yf = [], [], [], []
    for x in S:
        c = cands(x)
        for t in c:
            X.append(feats(c, t, pairs)); y.append(int(t in x["gr"]))
            if t in x["gr"]: Xf.append({f"f:{t}:{bucket(c[t])}": 1.0}); yf.append(int(t == x["gr"][0]))
    sw = [1.0] * len(X); swf = [1.0] * len(Xf)
    for t in TOPICS[tl]:                       # редкие в эталонах темы (Präteritum, Passiv…) не должны «утонуть»: сильная находка — скорее показать
        for bk, (wp, wn) in PRIOR.items():
            for lab, wt in ((1, wp), (0, wn)): X.append({f"b:{t}:{bk}": 1.0, "k": 0.5}); y.append(lab); sw.append(wt)
        for lab in (1, 0): Xf.append({f"f:{t}:3": 1.0}); yf.append(lab); swf.append(0.5)
    W, b = fit(X, y, C, sw)
    Wf, bf = fit(Xf, yf, C, swf) if len(set(yf)) > 1 else ({}, 0.0)
    return {"W": W, "b": b, "Wf": Wf, "bf": bf, "pairs": sorted(f"{t}|{o}" for t, o in pairs)}


def predict(M, x, th, mx, al):
    c = cands(x)
    if not c: return []
    core = [t for t in c if t in CORE[x["tl"]] and c[t] >= 2.75]
    pairs = {tuple(p.split("|")) for p in M["pairs"]}
    P = {t: prob(M["W"], M["b"], feats(c, t, pairs)) for t in c}
    keep = sorted(P, key=lambda t: -P[t])
    keep = [t for i, t in enumerate(keep) if P[t] >= th or i == 0][:mx]
    core = sorted(core, key=lambda t: -P[t])[:mx]
    for t in core:
        if t not in keep:
            keep = keep[:mx - 1] if len(keep) >= mx else keep
            rest = [k for k in keep if k not in core]
            if len(keep) >= mx and rest: keep.remove(min(rest, key=lambda k: P[k]))
            keep.append(t)
    pf = lambda t: prob(M["Wf"], M["bf"], {f"f:{t}:{bucket(c[t])}": 1.0}) if M["Wf"] else 0.5
    return sorted(keep, key=lambda t: -(P[t] * (1 - al) + pf(t) * al))


def score(M, S, th, mx, al):
    m = g = p = f1st = 0
    for x in S:
        pr = predict(M, x, th, mx, al)
        G = set(x["gr"]); m += len(G & set(pr)); g += len(G); p += len(pr); f1st += bool(pr) and pr[0] == x["gr"][0]
    return 200 * m / (g + p), 100 * f1st / len(S), 100 * m / max(1, p), 100 * m / g


def main():
    tune = {}
    for tl in ("de", "en"):
        dev = [x for x in D if x["tl"] == tl and x["part"] == "dev"]
        # перекрёстная проверка на dev (5 частей): C, порог, максимум, вес «главной»
        folds = [dev[i::5] for i in range(5)]
        best = None
        for C in (0.3, 1.0, 3.0):
            Ms = [train([x for j, f in enumerate(folds) if j != i for x in f], C, tl) for i in range(5)]
            for th in (0.3, 0.35, 0.4, 0.45, 0.5, 0.55):
                for mx in (2, 3, 4):
                    for al in (0.0, 0.3, 0.6, 0.9):
                        r = [score(Ms[i], folds[i], th, mx, al) for i in range(5)]
                        f1 = sum(a[0] for a in r) / 5; fs = sum(a[1] for a in r) / 5
                        key = f1 + 0.25 * fs
                        if not best or key > best[0]: best = (key, C, th, mx, al, f1, fs)
        _, C, th, mx, al, f1, fs = best
        M = train(dev, C, tl)
        a = score(M, dev, th, mx, al)
        print(f"{tl}: C={C} порог {th} до {mx} тем, вес главной {al}; перекрёстная проверка на dev: F1 {f1:.1f} %, главная {fs:.1f} %;"
              f" на всём dev (подгонка): F1 {a[0]:.1f} % (точн. {a[2]:.1f} / полн. {a[3]:.1f}), главная {a[1]:.1f} %")
        r4 = lambda v: round(v, 3)
        tune[tl] = {"b": r4(M["b"]), "W": {k: r4(v) for k, v in M["W"].items() if abs(v) >= 0.01}, "bf": r4(M["bf"]),
                    "Wf": {k: r4(v) for k, v in M["Wf"].items() if abs(v) >= 0.01}, "pairs": M["pairs"], "th": th, "max": mx, "al": al}
    if WRITE:
        p = os.path.join(ROOT, "kerngr.js"); s = open(p, encoding="utf-8").read()
        js = "/*TUNE{*/" + json.dumps(tune, ensure_ascii=False, separators=(",", ":")) + "/*}TUNE*/"
        s2 = re.sub(r"/\*TUNE\{\*/.*?/\*\}TUNE\*/", lambda m: js, s, flags=re.S)
        assert s2 != s or js in s, "нет места /*TUNE{*/…/*}TUNE*/ в kerngr.js"
        open(p, "w", encoding="utf-8").write(s2); print("записано в kerngr.js:", len(js) // 1024, "КБ")


if __name__ == "__main__":
    main()
