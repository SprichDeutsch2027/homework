"""Разбор частей речи для «Чтива» — усреднённый перцептрон (как в spaCy 1 / NLTK), обучается на корпусах Universal Dependencies,
модель (веса признаков) — JSON для браузера: words/data/read/tag_{de,en}.json. Тот же код признаков — в words/edit.js (edTag).
Теги: UPOS + VPART — отделяемая приставка (de: XPOS PTKVZ) / частица фразового глагола (en: deprel compound:prt).
Корпуса (CC BY-SA 4.0): UD_English-EWT; UD_German-GSD + часть UD_German-HDT.
    git clone --depth 1 https://github.com/UniversalDependencies/UD_English-EWT /tmp/ud/…   (и UD_German-GSD, UD_German-HDT)
    python3 tools/reader/tagger.py en|de"""
import json, random, re, sys, os
from collections import defaultdict


def sents(paths, tl, limit=None):
    out, cur, n = [], [], 0
    for p in paths:
        for line in open(p, encoding="utf-8"):
            line = line.rstrip("\n")
            if not line:
                if cur: out.append(cur); n += len(cur); cur = []
                if limit and n > limit: return out
                continue
            if line.startswith("#"): continue
            c = line.split("\t")
            if "-" in c[0] or "." in c[0]: continue
            tag = c[3]
            if (tl == "de" and c[4] == "PTKVZ") or (tl == "en" and c[7] == "compound:prt"): tag = "VPART"
            cur.append((c[1], tag))
    return out


def shape(w):
    s = re.sub(r"[A-ZÄÖÜ]", "X", w); s = re.sub(r"[a-zäöüß]", "x", s); s = re.sub(r"\d", "d", s)
    return re.sub(r"(.)\1{2,}", r"\1\1", s)


def feats(ws, i, p1, p2):           # тот же набор — в edit.js
    w = ws[i]; lw = w.lower(); n1 = ws[i + 1].lower() if i + 1 < len(ws) else "</s>"; m1 = ws[i - 1].lower() if i else "<s>"
    n2 = ws[i + 2].lower() if i + 2 < len(ws) else "</s>"
    return ["b", "w" + lw, "s3" + lw[-3:], "s2" + lw[-2:], "s4" + lw[-4:], "p1" + lw[:1], "sh" + shape(w)[:6], "c" + ("1" if w[:1].isupper() else "0") + ("1" if i == 0 else "0"),
            "t" + p1, "tt" + p2 + "|" + p1, "m" + m1, "ms" + m1[-3:], "n" + n1, "ns" + n1[-3:], "n2" + n2[-3:]]


def train(data, iters=6):
    W = defaultdict(lambda: defaultdict(float)); tot = defaultdict(lambda: defaultdict(float)); ts = defaultdict(lambda: defaultdict(int)); c = [0]
    tags = sorted({t for s in data for _, t in s})
    def upd(f, tag, v):
        for x in f:
            p = W[x]; tot[x][tag] += (c[0] - ts[x][tag])*p[tag]; ts[x][tag] = c[0]; p[tag] += v
    for it in range(iters):
        random.seed(it); random.shuffle(data); ok = n = 0
        for s in data:
            ws = [w for w, _ in s]; p1 = p2 = "<s>"
            for i, (_, gold) in enumerate(s):
                f = feats(ws, i, p1, p2); sc = defaultdict(float)
                for x in f:
                    if x in W:
                        for t, v in W[x].items(): sc[t] += v
                guess = max(tags, key=lambda t: (sc[t], t)); c[0] += 1
                if guess != gold: upd(f, gold, 1.0); upd(f, guess, -1.0)
                ok += guess == gold; n += 1; p2, p1 = p1, gold
        print("iter", it, round(ok/n, 4), flush=True)
    cnt = defaultdict(int)                                  # редкие признаки (встретились < 3 раз) в модель не берём
    for s in data:
        ws = [w for w, _ in s]; p1 = p2 = "<s>"
        for i, (_, gold) in enumerate(s):
            for x in feats(ws, i, p1, p2): cnt[x] += 1
            p2, p1 = p1, gold
    avg = {}
    for x, p in W.items():
        if cnt[x] < 3: continue
        q = {}
        for t, v in p.items():
            a = (tot[x][t] + (c[0] - ts[x][t])*v)/c[0]
            if abs(a) >= 0.15: q[t] = round(a, 1)
        if q: avg[x] = q
    return avg, tags


def evaluate(W, tags, data):
    ok = n = 0
    for s in data:
        ws = [w for w, _ in s]; p1 = p2 = "<s>"
        for i, (_, gold) in enumerate(s):
            sc = defaultdict(float)
            for x in feats(ws, i, p1, p2):
                for t, v in W.get(x, {}).items(): sc[t] += v
            g = max(tags, key=lambda t: (sc[t], t)); ok += g == gold; n += 1; p2, p1 = p1, g
    return ok/n


if __name__ == "__main__":
    tl = sys.argv[1]; U = "/tmp/ud"
    if tl == "en":
        tr = sents([f"{U}/UD_English-EWT/en_ewt-ud-train.conllu"], tl); te = sents([f"{U}/UD_English-EWT/en_ewt-ud-test.conllu"], tl)
    else:
        tr = sents([f"{U}/UD_German-GSD/de_gsd-ud-train.conllu"], tl) + sents([f"{U}/UD_German-HDT/de_hdt-ud-train-a-1.conllu"], tl, 300000)
        te = sents([f"{U}/UD_German-GSD/de_gsd-ud-test.conllu"], tl)
    print(tl, "предложений", len(tr), flush=True)
    W, tags = train(tr)
    print("точность на тесте", round(evaluate(W, tags, te), 4))
    # компактно: признак → "ТЕГ:вес ТЕГ:вес"; теги — индексами
    ti = {t: i for i, t in enumerate(tags)}
    m = {"tags": tags, "w": {x: " ".join(f"{ti[t]}:{v:g}" for t, v in p.items()) for x, p in W.items()},
         "src": "Universal Dependencies " + ("English-EWT" if tl == "en" else "German-GSD + German-HDT") + " (CC BY-SA 4.0)"}
    p = f"words/data/read/tag_{tl}.json"; json.dump(m, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
    print("признаков", len(W), "байт", os.path.getsize(p))
