"""Вторая половина ex_portion.sh: сверяет сборку с последним коммитом и оставляет только пополнение."""
import json, subprocess, glob, re, collections, sys
old = lambda p: json.loads(subprocess.run(["git", "show", "HEAD:" + p], capture_output=True).stdout)
def put(p, d, raw): open(p, "w", encoding="utf8").write(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ("\n" if raw.endswith("\n") else ""))
mine, C = set(), collections.Counter()
for f in sys.argv[1:]:
    for l in open(f"tools/ex/{f}.txt", encoding="utf8"):
        if "|" in l and not l.startswith("#"): mine |= {x.strip() for x in re.split(r"(?<=[.!?…]) (?=\[?[A-ZÄÖÜ])", re.sub(r"[\[\]]", "", l.split("|")[1]).strip())} | {re.sub(r"[\[\]]", "", l.split("|")[1]).strip()}
for l in ("de", "en"):
    for lv in ("0", "A1", "A2", "B1"):
        p = f"words/data/sprint/{l}_{lv}.json"; raw = open(p, encoding="utf8").read(); n = json.loads(raw); O = {r[0]: r for r in old(p)["w"]}
        for r in n["w"]:
            o = O.get(r[0])
            if o and o[4]: r[4:7] = o[4:7]
        put(p, n, raw)
    for p in glob.glob(f"words/data/exs/{l}/*.json"):
        raw = open(p, encoding="utf8").read(); n = json.loads(raw); o = old(p); r = {}
        for k in sorted(set(o) | set(n)):
            a = o.get(k, []); have = {x[0] for x in a}; add = [x for x in n.get(k, []) if x[0] in mine and x[0] not in have]
            if a or add: r[k] = a + add; C[l + " предложений"] += len(add); C[l + " новых слов"] += not a
        put(p, r, raw)
    for lv in ("B2", "C1"):
        w = json.load(open(f"words/data/sprint/{l}_{lv}.json", encoding="utf8")); c = w.get("core") or len(w["w"])
        print(l, lv, "в ядре без примера:", sum(not r[4] for r in w["w"][:c]), "из", c)
print(dict(C))
