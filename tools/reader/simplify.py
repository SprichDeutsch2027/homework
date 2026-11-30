"""Таблицы упрощения для «Чтива»: words/data/read/simp_{de,en}.json
Форма трудного слова → по части речи (UPOS из разборщика) → группы значений → варианты замены (уже в той же грамматической форме).
    { "форма": { "VERB": [ [ ["замена", "лемма", "B1"], … , {"sig": "слова значения"} ], … ] }, …,
      "+": { "fing|an": … }   — отделяемые глаголы (de): форма|приставка → замена одним словом (приставку убираем) }
У немецких существительных к замене добавлен род (4-й элемент M/F/N): если род другой, edit.js согласует артикль и прилагательные.
Правила (не ломать грамматику):
- en: значения — первые 3 синсета WordNet; замена — из CEFR-J A1–B1 той же части речи; для синонима это значение тоже
  одно из трёх главных; форма — lemminflect по тому же тегу; фраза «глагол + наречие» (run away) — с тем же спряжением глагола;
- de: синонимы — OpenThesaurus (без помет), той же части речи, слово курса A1–B1; форма — по той же клетке таблицы Викисловаря;
  глаголы — тот же вспомогательный (haben/sein), у замены без отделяемой приставки.
Источники: WordNet 3.0 (Princeton), lemminflect (MIT), OpenThesaurus (LGPL 2.1), de.wiktionary via kaikki.org (CC BY-SA), CEFR-J 1.5.
Запуск: python3 tools/reader/simplify.py"""
import csv, glob, gzip, json, os, re
from collections import defaultdict

LV = ["A1", "A2", "B1", "B2", "C1", "C2"]


def same(xe, ce):
    """то же значение: переводы (ru/uk) выражения и слова пересекаются по основе, или слово есть в толковании выражения"""
    ws = lambda t: {w[:5] for w in re.split(r"[,;/()\s]+", (t or "").lower()) if len(w) > 2}
    a, b = ws(xe[1]) | ws(xe[2]), ws(ce[2]) | ws(ce[3])
    if a & b: return True
    return bool(re.search(r"\b" + re.escape(ce[0].lower()) + r"(e|s|en|ed|t)?\b", (xe[4] or "").lower()))
HARD, EASY = {"A2", "B1", "B2", "C1", "C2"}, {"A1", "A2", "B1", "B2", "C1"}   # любое слово от A2 → на любой уровень ниже
lvi = LV.index
STOP = set("a an the of to in on at for with by from and or but is are be been was were it its this that as into than then which who what not no "
           "something someone somebody anything thing things way used make made".split())


def levels(tl):
    d = json.load(open(f"words/data/read/{tl}.json")); lv = {}
    for i, r in enumerate(d["L"]): lv.setdefault(r[0], (r[1], i))
    return d, lv


def save(tl, m, n_lem):
    p = f"words/data/read/simp_{tl}.json"; json.dump(m, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
    print(tl, "лемм с заменой", n_lem, "форм", len(m), "байт", os.path.getsize(p))


# ---------------- English ----------------
def en():
    from nltk.corpus import wordnet as wn
    from lemminflect import getAllInflections, getInflection, getAllLemmas
    d, lv = levels("en")
    CP = {"noun": "NOUN", "verb": "VERB", "adjective": "ADJ", "adverb": "ADV"}; cefr = {}
    for row in csv.DictReader(open("tools/reader/lists/cefrj-vocabulary-profile-1.5.csv", encoding="utf-8-sig")):
        if row["CEFR"][:2] in EASY and row["pos"] in CP:
            for h in row["headword"].split("/"): cefr.setdefault((h.strip(), CP[row["pos"]]), row["CEFR"][:2])
    for row in csv.DictReader(open("tools/reader/lists/octanove-vocabulary-profile-c1c2-1.0.csv", encoding="utf-8-sig")):
        if row["CEFR"][:2] == "C1" and row["pos"] in CP:
            for h in row["headword"].split("/"): cefr.setdefault((h.strip(), CP[row["pos"]]), "C1")
    WNP = {"NOUN": wn.NOUN, "VERB": wn.VERB, "ADJ": wn.ADJ, "ADV": wn.ADV}
    TAGS = {"NOUN": ["NN", "NNS"], "VERB": ["VB", "VBD", "VBG", "VBN", "VBP", "VBZ"], "ADJ": ["JJ"], "ADV": ["RB"]}
    PART = {"away", "up", "out", "back", "off", "down"}                     # только прозрачные фразы: run away, give up, find out
    HEADS = {"run", "go", "come", "get", "give", "take", "look", "find"}

    def sig(s):
        ws = re.findall(r"[a-z]+", (s.definition() + " " + " ".join(s.examples())).lower())
        return " ".join(dict.fromkeys(w for w in ws if w not in STOP and len(w) > 2))[:120]

    def cand(c, upos, s, l0):
        r = _cand(c, upos, s)
        return r if r and lvi(r[1]) < lvi(l0) else None             # только уровнем ниже исходного

    def _cand(c, upos, s):
        if c[0].isupper(): return None
        if "_" not in c and "-" not in c:
            if (c, upos) in cefr and s in wn.synsets(c, WNP[upos])[:3]: return (c, cefr[(c, upos)])
            return None
        p = c.split("_")
        if upos == "VERB" and len(p) == 2 and p[0] in HEADS and p[1] in PART and (p[0], "VERB") in cefr: return (c.replace("_", " "), cefr[(p[0], "VERB")])
        return None

    m, lem = {}, set()
    for lemma, (l0, _) in lv.items():
        if l0 not in HARD or not re.fullmatch(r"[a-z]+", lemma): continue
        for upos in WNP:
            groups = []
            for s in wn.synsets(lemma, WNP[upos])[:3]:
                cs = []
                for l in s.lemmas():
                    if l.name() == lemma: continue
                    c = cand(l.name(), upos, s, l0)
                    if c and c[0] not in [x[0] for x in cs]: cs.append(c)
                if not cs and upos == "ADV":
                    for l in s.lemmas():
                        for p in l.pertainyms():
                            for s2 in wn.synsets(p.name(), wn.ADJ)[:1]:
                                for l2 in s2.lemmas():
                                    a = l2.name() + "ly"
                                    if (a, "ADV") in cefr and lvi(cefr[(a, "ADV")]) < lvi(l0) and a not in [x[0] for x in cs]: cs.append((a, cefr[(a, "ADV")]))
                if cs: groups.append((sorted(cs, key=lambda x: lvi(x[1]))[:4], sig(s)))
            if not groups: continue
            infl = getAllInflections(lemma, upos)
            for tag in TAGS[upos]:
                for form in infl.get(tag, ()):
                    out = []
                    for cs, sg in groups:
                        row = []
                        for c, lvl in cs:
                            head, *rest = c.split(" ")
                            r = getInflection(head, tag) if upos in ("NOUN", "VERB") else (head,)
                            if r: row.append([" ".join([r[0]] + rest), c, lvl])
                        if row: out.append(row + [{"sig": sg}])
                    if form in d["F"] and d["L"][d["F"][form]][0] != lemma: continue      # форма другого слова словаря (mechanics ← mechanic)
                    if any(l != lemma for ls in getAllLemmas(form).values() for l in ls): continue
                    if out and upos not in m.get(form, {}):
                        m.setdefault(form, {})[upos] = out; lem.add(lemma)
                        m[form][upos + "#"] = len(wn.synsets(lemma, WNP[upos]))         # многозначность   # первая клетка (NN, VB) главнее
    for r in d["L"]:
        w, sp = r[0], r[5]
        if r[1] in HARD and sp and re.fullmatch(r"[a-z]+ly", w) and (sp, "ADV") in cefr and lvi(cefr[(sp, "ADV")]) < lvi(r[1]) and "ADV" not in m.get(w, {}):
            m.setdefault(w, {})["ADV"] = [[[sp, sp, cefr[(sp, "ADV")]], {"sig": ""}]]; lem.add(w)
    lexf = {x[0]: x for x in json.load(open("words/data/read/lex_en.json"))["X"]}; base = {r[0]: r for r in d["L"]}
    lex = {k: v[3] for k, v in lexf.items()}
    X = {}
    for e, l0 in lex.items():
        ws = e.split()
        if len(ws) < 2 or len(ws) > 4 or not wn.synsets(ws[0], wn.VERB): continue
        key = "_".join(ws).replace("one's", "one's")
        out = []
        for s_ in wn.synsets(key, wn.VERB)[:2]:
            for l in s_.lemmas():
                c = l.name()
                if "_" in c or c == ws[0] or (c, "VERB") not in cefr or c in [x[0] for x in out]: continue
                if c not in base or not same(lexf[e], base[c]): continue
                out.append([c, cefr[(c, "VERB")]])
        if out: X[e] = out[:5]
    m["X"] = X; print("en: выражений с заменой одним словом", len(X))
    save("en", m, len(lem))


# ---------------- Deutsch ----------------
BAD = re.compile(r"\((ugs|geh|derb|vulg|veraltet|fachspr|Jargon|regional|schweiz|österr|landschaftlich|scherzh|abwertend|bildungssprachlich|Amtsdeutsch|selten|norddeutsch|süddeutsch|Slang|fig)", re.I)
UP = {"noun": "NOUN", "verb": "VERB", "adj": "ADJ"}


def de():
    d, lv = levels("de")
    course = set()
    for f in glob.glob("words/data/topics/T*.json"):
        for x in json.load(open(f))["words"]:
            if x.get("lvl") in EASY: course.add(re.sub(r"^(der|die|das|sich) ", "", x["w"].strip()))
    syn = defaultdict(list)
    for line in open("/tmp/thes/openthesaurus.txt", encoding="utf-8"):
        if line.startswith("#"): continue
        ws = [w.strip() for w in line.strip().split(";")]
        clean = [re.sub(r"\s*\(.*?\)", "", w).strip() for w in ws if not BAD.search(w)]
        clean = [w for w in clean if re.fullmatch(r"[A-Za-zÄÖÜäöüß]+", w)]
        for w in clean: syn[w].append(clean)
    need = {w for w in syn if w in lv}
    MORPH = {}
    with gzip.open("/tmp/dict/de.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            i = line.find('"word": "'); w = line[i + 9:line.find('"', i + 9)]
            if w not in need: continue
            o = json.loads(line)
            if o.get("lang_code") != "de" or o.get("pos") not in UP: continue
            MORPH.setdefault((w, o["pos"]), o)

    def cells(o, sep_ok=False):
        pos, fs, out = o["pos"], o.get("forms") or [], {}
        if pos == "noun":
            for x in fs:
                t = tuple(sorted(set(x.get("tags") or []) & {"nominative", "genitive", "dative", "accusative", "singular", "plural"}))
                if len(t) == 2 and " " not in x["form"]: out.setdefault(t, x["form"])
        elif pos == "adj":
            for x in fs:
                t = tuple(sorted(x.get("tags") or []))
                if t and " " not in x["form"]: out.setdefault(t, x["form"])
        else:
            pres = [x["form"] for x in fs if (x.get("tags") or []) == ["present"]]
            past = [x["form"] for x in fs if (x.get("tags") or []) == ["past"]]
            p2 = [x["form"] for x in fs if "participle-2" in (x.get("tags") or [])]
            aux = sorted(x["form"] for x in fs if "auxiliary" in (x.get("tags") or []))
            imp = [x["form"].rstrip("!") for x in fs if "imperative" in (x.get("tags") or []) and "plural" in (x.get("tags") or [])]
            sep = any(" " in f for f in pres + past)
            if (sep and not sep_ok) or len(pres) != 3 or len(past) != 1 or not p2: return None
            inf = o["word"]; pt = past[0]
            out = {("p1s",): pres[0], ("p2s",): pres[1], ("p3s",): pres[2], ("pt1s",): pt, ("pt3s",): pt, ("aux",): "|".join(aux)}
            if sep:                                           # abwarten: «warten … ab», «warteten … ab»
                pref = pres[0].split(" ")[-1]; base = inf[len(pref):] if inf.startswith(pref) else None; pp0 = pt.split(" ")[0]
                if base:
                    out.update({("p1p",): base + " " + pref, ("p3p",): base + " " + pref,
                                ("pt1p",): pp0 + ("n" if pp0.endswith("e") else "en") + " " + pref, ("pt3p",): pp0 + ("n" if pp0.endswith("e") else "en") + " " + pref})
            if not sep:
                out.update({("p1p",): inf, ("p3p",): inf, ("inf",): inf, ("pt2s",): pt + ("st" if not pt.endswith("t") else "est"),
                            ("pt1p",): pt + ("n" if pt.endswith("e") else "en"), ("pt3p",): pt + ("n" if pt.endswith("e") else "en"), ("pp",): p2[0]})
                if imp: out[("p2p",)] = imp[0]
        return out

    def val(o):
        return {t for s in o.get("senses", []) for t in (s.get("tags") or []) if t in ("transitive", "intransitive", "reflexive")}
    def val_ok(a, b):                     # управление глагола
        va, vb = val(a), val(b)                # замена умеет всё, что исходный глагол (возвратность, переходность)
        return va == vb or (bool(va) and va <= vb)

    def gender(o):
        g = {"masculine", "feminine", "neuter"} & set(o.get("tags") or [])
        return {"masculine": "M", "feminine": "F", "neuter": "N"}[g.pop()] if len(g) == 1 else None

    m, sepm, lem = {}, {}, set()
    for w in need:
        if lv[w][0] not in HARD: continue
        sets = syn[w]
        if len(sets) > 5: continue
        for pos in ("noun", "verb", "adj"):
            o = MORPH.get((w, pos))
            if not o: continue
            co = cells(o, sep_ok=True)
            if not co: continue
            groups = []
            for s in sets:
                cs = []
                for c in s:
                    if c == w or c not in course or c not in lv or lvi(lv[c][0]) >= lvi(lv[w][0]): continue
                    oc = MORPH.get((c, pos))
                    if not oc: continue
                    cc = cells(oc)
                    if not cc: continue
                    if pos == "noun" and (not gender(o) or not gender(oc)): continue
                    if pos == "verb" and cc.get(("aux",)) != co.get(("aux",)): continue
                    if pos == "verb" and not val_ok(o, oc): continue
                    cs.append((c, cc, gender(oc)))
                if cs: groups.append((cs[:4], " ".join(x.lower() for x in s if x != w)[:60]))
            if not groups: continue
            byform = defaultdict(set)
            for t, f in co.items():
                if t != ("aux",): byform[f].add(t)
            for f, ts in byform.items():
                if f.lower() in d["F"] and d["L"][d["F"][f.lower()]][0] != w: continue
                out = []
                for cs, sg in groups:
                    row = []
                    for c, cc, g in cs:
                        reps = {cc.get(t) for t in ts}
                        if None in reps: continue
                        if len(reps) != 1:
                            if pos != "noun": continue
                            # существительное: форма зависит от падежа/числа — edit.js выберет по артиклю
                            K = {"nominative": "Nom", "genitive": "Gen", "dative": "Dat", "accusative": "Akk", "singular": "Sg", "plural": "Pl"}
                            cm = {".".join(sorted((K[x] for x in t), key=lambda z: z in ("Sg", "Pl"))): cc[t] for t in ts}
                            row.append(["*", c, lv[c][0], g, cm]); continue
                        e = [reps.pop(), c, lv[c][0]]
                        if pos == "noun": e.append(g)
                        row.append(e)
                    if row: out.append(row + [{"sig": sg}])
                if not out: continue
                if " " in f: sepm.setdefault(f.lower().replace(" ", "|"), {}).update({"VERB": out, "VERB#": len(sets)})
                else: m.setdefault(f.lower(), {}).update({UP[pos]: out, UP[pos] + "#": len(sets)})
                lem.add(w)
    m["+"] = sepm
    lexx = {x[0]: x for x in json.load(open("words/data/read/lex_de.json"))["X"]}; base = {r[0]: r for r in d["L"]}
    X = {}
    for line in open("/tmp/thes/openthesaurus.txt", encoding="utf-8"):
        if line.startswith("#"): continue
        ws = [re.sub(r"\s*\(.*?\)", "", w).strip() for w in line.strip().split(";") if not BAD.search(w)]
        multi = [w for w in ws if " " in w and len(w.split()) <= 5]
        single = [w for w in ws if re.fullmatch(r"[a-zäöüß]+", w) and w in lv and w in course]
        for e in multi:
            if re.search(r"\bjemandem\b|\bjemandes\b", e): continue              # дательный/родительный — у замены управление другое
            xe = lexx.get(e) or lexx.get("etwas " + e) or lexx.get("jemanden " + e)
            if not xe: continue                                                    # только выражения, которые знает словарь (есть значение)
            v = e.split()[-1]
            if not re.fullmatch(r"[a-zäöüß]+(en|ern|eln|n)", v): continue
            ov = MORPH.get((v, "verb"))
            out = []
            for c in single:
                oc = MORPH.get((c, "verb"))
                if not oc or (ov and oc and sorted(x["form"] for x in (oc.get("forms") or []) if "auxiliary" in (x.get("tags") or [])) != sorted(x["form"] for x in (ov.get("forms") or []) if "auxiliary" in (x.get("tags") or []))): continue
                if cells(oc) is None or not same(xe, base[c]): continue
                if c not in [x[0] for x in out]: out.append([c, lv[c][0]])
            if out: X.setdefault(e, []).extend(x for x in out if x not in X.get(e, []))
    m["X"] = {k: v[:5] for k, v in X.items()}; print("de: выражений с заменой одним глаголом", len(m["X"]))
    save("de", m, len(lem))


if __name__ == "__main__":
    en(); de()
