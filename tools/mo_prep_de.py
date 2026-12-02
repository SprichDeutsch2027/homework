# золото DE: для лемм словаря сайта — род и 8 форм сущ., основные формы и таблица глагола, степени и склонение прилагательного
import json, glob, re, collections
LEM = set()
for f in glob.glob("/home/claude/sprichdeutsch2027/homework/words/data/tr2/de/l*.json"):
    for v in json.load(open(f)).values(): LEM.add(v[0].lower())
print("лемм в словаре:", len(LEM))
CASES = ["nominative", "genitive", "dative", "accusative"]
out = {"noun": {}, "verb": {}, "adj": {}}; st = collections.Counter()
for line in open("de_forms.jsonl"):
    o = json.loads(line); w, p, F = o["w"], o["p"], o["F"]
    if w.lower() not in LEM or " " in w: continue
    if p == "noun":
        if not w[:1].isupper(): continue
        cells = collections.defaultdict(list); g = None
        for f in F:
            t = set(f.get("tags", []))
            cs = [c for c in CASES if c in t]; nm = "singular" if "singular" in t else "plural" if "plural" in t else None
            if len(cs) == 1 and nm and not (t & {"diminutive", "variant", "abbreviation"}):
                k = cs[0][:3] + ("S" if nm == "singular" else "P")
                if f["form"] not in cells[k]: cells[k].append(f["form"])
                if k == "nomS" and f.get("article") in ("der", "die", "das"): g = g or {"der": "m", "die": "f", "das": "n"}[f["article"]]
        if "nomS" in cells and g and w not in out["noun"]:
            out["noun"][w] = {"g": g, "c": cells}; st["noun"] += 1
    elif p == "verb":
        if not re.fullmatch(r"[a-zäöüß]+", w): continue
        parts = collections.defaultdict(list); table = {}
        for f in F:
            t = set(f.get("tags", [])); fm = f["form"]; pr = " ".join(f.get("pronouns", []))
            if f.get("source", "").startswith("Flexion:"):
                if "active" not in t: continue
                fm2 = re.sub(r"^(ich|du|er/sie/es|wir|ihr|sie) ", "", fm)
                per = next((x for x in ("first-person", "second-person", "third-person") if x in t), None); num = "singular" if "singular" in t else "plural" if "plural" in t else None
                tense = next((x for x in ("present", "past") if x in t), None); mood = next((x for x in ("indicative", "subjunctive-i", "subjunctive-ii") if x in t), None)
                if per and num and tense and mood and "main-clause" not in t and not (t & {"perfect", "pluperfect", "future-i", "future-ii"}):
                    if " " in fm2: continue
                    k = f"{tense[:4]}.{mood}.{per[0]}{num[0]}"; table.setdefault(k, []); fm2 not in table[k] and table[k].append(fm2)
                elif "imperative" in t and "present" in t and "honorific" not in t and num:
                    x = fm.rstrip("!").strip(); table.setdefault("imp." + num[0], []); x not in table["imp." + num[0]] and table["imp." + num[0]].append(x)
                elif "participle" in t and "present" in t: table.setdefault("pt1", []).append(fm)
                elif "participle" in t and "perfect" in t: table.setdefault("pt2", []).append(fm)
                elif "extended" in t and "infinitive" in t and " " not in fm: table.setdefault("zu", []).append(fm)
            else:
                k = None
                if "present" in t and pr == "ich": k = "p1"
                elif "present" in t and pr == "du": k = "p2"
                elif "present" in t and pr.startswith("er"): k = "p3"
                elif "past" in t and pr == "ich": k = "prt"
                elif "subjunctive-ii" in t and pr == "ich": k = "k2"
                elif "imperative" in t and "singular" in t: k = "imp"
                elif "participle-2" in t: k = "pp"
                elif "auxiliary" in t: k = "aux"
                if k and fm not in parts[k]: parts[k].append(fm.rstrip("!").strip())
        if parts.get("p3") and parts.get("prt") and parts.get("pp") and w not in out["verb"]:
            out["verb"][w] = {"parts": parts, "t": table}; st["verb"] += 1; st["verb_tab"] += bool(table)
    elif p == "adj":
        if not re.fullmatch(r"[a-zäöüß]+", w): continue
        deg = {}; table = {}
        for f in F:
            t = set(f.get("tags", []))
            if f.get("source", "").startswith("Flexion:"):
                d = next((x for x in ("positive", "comparative", "superlative") if x in t), None); dc = next((x for x in ("strong", "weak", "mixed") if x in t), None)
                c = next((x for x in CASES if x in t), None); gn = "pl" if "plural" in t else next((x[0] for x in ("masculine", "feminine", "neuter") if x in t), None)
                if d and dc and c and gn: table.setdefault(f"{d[:3]}.{dc}.{c[:3]}.{gn}", []).append(f["form"])
            else:
                for d in ("positive", "comparative", "superlative"):
                    if d in t and d not in deg: deg[d] = f["form"]
        if (deg.get("comparative") or table) and w not in out["adj"]:
            out["adj"][w] = {"deg": deg, "t": table}; st["adj"] += 1; st["adj_tab"] += bool(table)
print(st)
json.dump(out, open("gold_de.json", "w"), ensure_ascii=False)
