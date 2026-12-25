#!/usr/bin/env python3
"""Sprich-Kern · сколько обычно идёт каждое упражнение (25.12.2026, цель преподавателя «урок ровно на час»): подсказка времени ⏱ на ободке (pace.js).
  python3 tools/pace.py <папка kern>      → kb/pace.json; потом положить его в корень сайта (pace.json) и выложить.
Вход: reports/<день>/lessons.json (tools/lessons.py). Имён, ответов и уроков в файле нет — только номер упражнения и среднее время.
Куски одного урока (обрывы, продолжение в другой день) складываются. Урок короче 40 минут не считается, упражнение короче 0,5 мин — «пролистали»; больше 12 мин считаем как 12.
Время курса сдвинуто к общему, пока уроков мало (вес общего — 3 урока)."""
import collections, glob, json, os, re, sys, time
RANK = {"not_reached": 0, "skipped": 1, "partial": 2, "done": 3}; W = 3
def fam(les):
    a = re.match(r"[a-z]+", les or ""); a = a.group(0) if a else "?"; return a + ("S" if "_Starter_" in (les or "") else "")
def build(K):
    G, T = collections.defaultdict(dict), collections.Counter()
    for p in sorted(glob.glob(os.path.join(K, "reports", "2*", "lessons.json"))):
        try: L = json.load(open(p, encoding="utf-8")) or []
        except (OSError, ValueError): continue
        for s in L:
            k = (s.get("les", ""), str(s.get("stu", "")).lower()); T[k] += s.get("min") or 0
            for x in s.get("ex", []):
                if not re.fullmatch(r"П|📌|\d\.\d{1,2}", x.get("ex") or ""): continue
                e = G[k].setdefault(x["ex"], [0, 0.0]); e[0] = max(e[0], RANK.get(x.get("status"), 0)); e[1] += x.get("min") or 0
    A, F, N = collections.defaultdict(list), collections.defaultdict(lambda: collections.defaultdict(list)), collections.Counter()
    for k, ex in G.items():
        if T[k] < 40: continue
        N[fam(k[0])] += 1
        for x, (st, m) in ex.items():
            if st >= 2 and m >= .5: A[x].append(min(m, 12)); F[fam(k[0])][x].append(min(m, 12))
    al = {x: sum(v) / len(v) for x, v in A.items()}
    return {"at": time.strftime("%Y-%m-%d"), "n": dict(N), "all": {x: round(m, 1) for x, m in sorted(al.items())},
            "fam": {f: {x: round((sum(v) + W * al[x]) / (len(v) + W), 1) for x, v in sorted(d.items())} for f, d in sorted(F.items())}}
if __name__ == "__main__":
    K = os.path.abspath(sys.argv[1]); o = build(K); os.makedirs(os.path.join(K, "kb"), exist_ok=True)
    json.dump(o, open(os.path.join(K, "kb", "pace.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); print("уроков", sum(o["n"].values()), o["n"], "упражнений", len(o["all"]))
