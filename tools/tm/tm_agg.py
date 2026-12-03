#!/usr/bin/env python3
"""Шаг 6: сводит pairs.tsv (tm_collect.py) в пулы: для каждого исходного предложения — лучший перевод.

LC_ALL=C sort -t$'\\t' -k1,3 -S 3G /tmp/tm/pairs.tsv | python3 tools/tm/tm_agg.py
→ /tmp/tm/pool_<sl>_<tl>.tsv: ключ, исходное, перевод, вес (сколько раз встретилось, Tatoeba ×6), доля голосов за этот перевод, всего вариантов.
"""
import sys, os, re, collections, unicodedata
OUT = os.environ.get("TMDIR", "/tmp/tm")
def tnorm(s):
    s = unicodedata.normalize("NFC", s).lower().replace("ё", "е")
    return " ".join(re.sub(r"[^\w\s]", " ", s).split())
files = {}
def flush(sl, tl, key, rows):
    if not rows: return
    srcs = collections.Counter(); tg = collections.defaultdict(float); disp = {}
    tot = 0.0
    for s, t, w in rows:
        srcs[s] += w; k = tnorm(t); tg[k] += w; tot += w
        d = disp.setdefault(k, collections.Counter()); d[t] += w
    best = max(tg.items(), key=lambda kv: (kv[1], -len(kv[0])))
    t = disp[best[0]].most_common(1)[0][0]
    # исходное: самое частое написание; предпочесть с заглавной и с тем же знаком в конце, что у перевода
    s = max(srcs.items(), key=lambda kv: (kv[1], kv[0][-1:] == t[-1:]))[0]
    f = files.get((sl, tl))
    if f is None: f = files[(sl, tl)] = open(os.path.join(OUT, f"pool_{sl}_{tl}.tsv"), "w", encoding="utf8")
    f.write(f"{key}\t{s}\t{t}\t{tot:g}\t{best[1] / tot:.2f}\t{len(tg)}\n")
cur = None; rows = []
for line in sys.stdin:
    p = line.rstrip("\n").split("\t")
    if len(p) != 6: continue
    k = (p[0], p[1], p[2])
    if k != cur:
        if cur: flush(*cur, rows)
        cur = k; rows = []
    if len(rows) < 400: rows.append((p[3], p[4], float(p[5])))
if cur: flush(*cur, rows)
for f in files.values(): f.close()
