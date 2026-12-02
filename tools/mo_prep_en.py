import json, glob, re, collections
LEM = set()
for f in glob.glob("/home/claude/sprichdeutsch2027/homework/words/data/tr2/en/l*.json"):
    for v in json.load(open(f)).values(): LEM.add(v[0].lower())
print("лемм:", len(LEM))
out = {"noun": {}, "verb": {}, "adj": {}}; st = collections.Counter()
for line in open("en_forms.jsonl"):
    o = json.loads(line); w, p, F = o["w"], o["p"], o["F"]
    if w.lower() not in LEM or not re.fullmatch(r"[a-z][a-z'-]*", w): continue
    d = collections.defaultdict(list)
    for f in F:
        t = set(f["tags"]); fm = f["form"]
        if t & {"obsolete", "archaic", "dialectal", "nonstandard", "rare", "misspelling", "alternative"}: continue
        if p == "noun" and "plural" in t: d["pl"].append(fm)
        if p == "noun" and "uncountable" in t: d["unc"].append(1)
        if p == "verb":
            if "third-person" in t and "present" in t: d["s"].append(fm)
            elif "participle" in t and "present" in t: d["ing"].append(fm)
            elif "participle" in t and "past" in t: d["pp"].append(fm)
            elif "past" in t: d["past"].append(fm)
        if p in ("adj", "adv"):
            if "comparative" in t: d["cmp"].append(fm)
            elif "superlative" in t: d["sup"].append(fm)
    key = "adj" if p in ("adj", "adv") else p
    if d and w not in out[key]:
        if key == "verb" and not (d["s"] and d["past"]): continue
        out[key][w] = dict(d); st[key] += 1
print(st); json.dump(out, open("gold_en.json", "w"), ensure_ascii=False)
