"""Таблицы упрощения для «Чтива»: форма трудного слова → форма более простого синонима в той же грамматической форме.

Грамматику не ломаем — замена попадает в таблицу, только если:
- en: у формы одно прочтение (одна часть речи), синоним из самого частого значения WordNet (и сам считает это значение
  первым), однословный; форма синонима строится lemminflect по тому же тегу (VBD → VBD, NNS → NNS);
- de: синоним из OpenThesaurus (без помет ugs./geh./veraltet…), той же части речи; у существительных — тот же род,
  форма по той же клетке падеж+число; у глаголов — оба неотделяемые и с тем же вспомогательным (haben/sein),
  форма по той же клетке (лицо/время); у прилагательных — та же клетка склонения/степени. Если форма неоднозначна
  и разные прочтения дают разные замены — слово не трогаем.
Синоним должен быть заметно проще: исходное слово B2 и выше, замена — не выше B1.
Источники: WordNet 3.0 (Princeton, лицензия WordNet), lemminflect (MIT), OpenThesaurus (LGPL 2.1),
de.wiktionary через kaikki.org (CC BY-SA). Запуск из корня репозитория: python3 tools/reader/simplify.py"""
import gzip, json, re, os
from collections import defaultdict

LV = ["A1", "A2", "B1", "B2", "C1", "C2"]
HARD, EASY = {"B2", "C1", "C2"}, {"A1", "A2", "B1"}
lvi = LV.index


def levels(tl):
    d = json.load(open(f"words/data/read/{tl}.json")); lv = {}
    for i, r in enumerate(d["L"]):
        lv.setdefault(r[0], (r[1], i))
    return d, lv


def save(tl, m, n_lem):
    p = f"words/data/read/simp_{tl}.json"
    json.dump(m, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
    print(tl, "лемм с заменой", n_lem, "форм", len(m), "байт", os.path.getsize(p))


# ---------------- English ----------------
def en():
    from nltk.corpus import wordnet as wn
    from lemminflect import getAllLemmas, getAllInflections, getInflection
    d, lv = levels("en")
    import csv
    CP = {"noun": "NOUN", "verb": "VERB", "adjective": "ADJ", "adverb": "ADV"}; cefr = {}          # замена — только из CEFR-J A1–B1 той же части речи
    for row in csv.DictReader(open("tools/reader/lists/cefrj-vocabulary-profile-1.5.csv", encoding="utf-8-sig")):
        if row["CEFR"][:2] in EASY and row["pos"] in CP:
            for h in row["headword"].split("/"): cefr[(h.strip(), CP[row["pos"]])] = row["CEFR"][:2]
    WNP = {"NOUN": wn.NOUN, "VERB": wn.VERB, "ADJ": wn.ADJ, "ADV": wn.ADV}
    TAGS = {"NOUN": ["NN", "NNS"], "VERB": ["VB", "VBD", "VBG", "VBN", "VBP", "VBZ"], "ADJ": ["JJ", "JJR", "JJS"], "ADV": ["RB", "RBR", "RBS"]}

    def best(lemma, upos):
        ss = wn.synsets(lemma, WNP[upos])
        if not ss or upos not in WNP: return None
        s0 = ss[0]; cands = []
        for l in s0.lemmas():
            c = l.name()
            if c == lemma or "_" in c or "-" in c or c[0].isupper(): continue
            if (c, upos) not in cefr or c not in lv: continue
            first = wn.synsets(c, WNP[upos])
            if not first or first[0] != s0 and s0 not in first[:2]: continue        # для синонима это тоже основное значение
            cands.append((lvi(lv[c][0]), lv[c][1], c))
        if not cands and upos == "ADV":                                             # relentlessly → relentless → (проще) + ly
            for l in s0.lemmas():
                for p in l.pertainyms():
                    adj = best(p.name(), "ADJ")
                    if adj and (adj + "ly", "ADV") in cefr and adj + "ly" in lv: cands.append((lvi(lv[adj + "ly"][0]), lv[adj + "ly"][1], adj + "ly"))
        return min(cands)[2] if cands else None

    m, lem = {}, set()
    for lemma, (l0, _) in lv.items():
        if l0 not in HARD or not re.fullmatch(r"[a-z]+", lemma): continue
        for upos in WNP:
            rep = best(lemma, upos)
            if not rep: continue
            infl = getAllInflections(lemma, upos)
            for tag in TAGS[upos]:
                for form in infl.get(tag, ()):
                    if upos == "ADJ" and tag != "JJ" or upos == "ADV" and tag != "RB":
                        continue                                                    # сравнительные степени не трогаем
                    readings = getAllLemmas(form)
                    if len(readings) != 1: continue                                 # форма двузначна по части речи
                    r = getInflection(rep, tag) if upos in ("NOUN", "VERB") else (rep,)
                    if not r: continue
                    old = m.get(form)
                    if old and old[0] != r[0]: m[form] = None; continue
                    if old is None and form in m: continue
                    m[form] = [r[0], rep]; lem.add(lemma)
    for r in d["L"]:                                  # наречия не изменяются — берём «проще» из Викисловаря, если оно в CEFR-J A1–B1 (relentlessly → constantly)
        w, sp = r[0], r[5]
        if w in m or r[1] not in HARD or not sp or not re.fullmatch(r"[a-z]+ly", w) or (sp, "ADV") not in cefr: continue
        if set(getAllLemmas(w)) <= {"ADV"}: m[w] = [sp, sp]; lem.add(w)
    save("en", {k: v for k, v in m.items() if v and k != v[0]}, len(lem))


# ---------------- Deutsch ----------------
BAD = re.compile(r"\((ugs|geh|derb|vulg|veraltet|fachspr|Jargon|regional|schweiz|österr|landschaftlich|scherzh|abwertend|bildungssprachlich|Amtsdeutsch|selten|norddeutsch|süddeutsch|Slang|fig)", re.I)


def de():
    d, lv = levels("de")
    import glob
    course = set()                                                                 # замена — только слово курса A1–B1
    for f in glob.glob("words/data/topics/T*.json"):
        for x in json.load(open(f))["words"]:
            if x.get("lvl") in EASY: course.add(re.sub(r"^(der|die|das|sich) ", "", x["w"].strip()))
    syn = defaultdict(list)                                                        # слово → его синсеты
    for line in open("/tmp/thes/openthesaurus.txt", encoding="utf-8"):
        if line.startswith("#"): continue
        ws = [w.strip() for w in line.strip().split(";")]
        clean = [re.sub(r"\s*\(.*?\)", "", w).strip() for w in ws if not BAD.search(w)]
        clean = [w for w in clean if re.fullmatch(r"[A-Za-zÄÖÜäöüß]+", w)]
        for w in clean: syn[w].append(clean)
    need = {w for w in syn if w in lv}
    # морфология из Викисловаря: только нужные слова
    MORPH = {}
    with gzip.open("/tmp/dict/de.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            i = line.find('"word": "'); w = line[i + 9:line.find('"', i + 9)]
            if w not in need: continue
            o = json.loads(line)
            if o.get("lang_code") != "de" or o.get("pos") not in ("noun", "verb", "adj"): continue
            MORPH.setdefault((w, o["pos"]), o)
    print("de: морфология для", len(MORPH))

    def cells(o):                                                                  # клетка (кортеж тегов) → форма
        pos, fs, out = o["pos"], o.get("forms") or [], {}
        if pos == "noun":
            for x in fs:
                t = tuple(sorted(set(x.get("tags") or []) & {"nominative", "genitive", "dative", "accusative", "singular", "plural"}))
                if len(t) == 2: out.setdefault(t, x["form"])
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
            if any(" " in f for f in pres + past + p2) or len(pres) != 3 or len(past) != 1 or not p2: return None
            inf = o["word"]
            out = {("p1s",): pres[0], ("p2s",): pres[1], ("p3s",): pres[2], ("p1p",): inf, ("p3p",): inf, ("inf",): inf,
                   ("pt1s",): past[0], ("pt3s",): past[0], ("pt2s",): past[0] + ("st" if not past[0].endswith("t") else "est"),
                   ("pt1p",): past[0] + ("n" if past[0].endswith("e") else "en"), ("pt3p",): past[0] + ("n" if past[0].endswith("e") else "en"),
                   ("pp",): p2[0], ("aux",): "|".join(aux)}
            if imp: out[("p2p",)] = imp[0]
        return out

    def gender(o):
        g = {"masculine", "feminine", "neuter"} & set(o.get("tags") or [])
        return g.pop() if len(g) == 1 else None

    m, lem = {}, set()
    for w in need:
        if lv[w][0] not in HARD: continue
        sets = syn[w]
        if len(sets) > 4: continue                                                 # слишком многозначное
        cnt = defaultdict(int)
        for s in sets:
            for c in s:
                if c != w and c in lv and c in course: cnt[c] += 1
        if len(sets) > 1: cnt = {c: n for c, n in cnt.items() if n >= 2}          # многозначное: синоним должен совпасть в двух значениях
        if not cnt: continue
        for pos in ("noun", "verb", "adj"):
            o = MORPH.get((w, pos))
            if not o: continue
            co = cells(o)
            if not co: continue
            ranked = sorted(cnt, key=lambda c: (-cnt[c], lvi(lv[c][0]), lv[c][1]))
            for c in ranked:
                oc = MORPH.get((c, pos))
                if not oc: continue
                if pos == "noun" and gender(o) != gender(oc) or pos == "noun" and not gender(o): continue
                cc = cells(oc)
                if not cc: continue
                if pos == "verb" and cc.get(("aux",)) != co.get(("aux",)): continue
                byform = defaultdict(set)
                for t, f in co.items():
                    if t != ("aux",): byform[f].add(t)
                ok = 0
                for f, ts in byform.items():
                    reps = {cc.get(t) for t in ts}
                    if None in reps or len(reps) != 1: continue
                    r = reps.pop(); key = f.lower()
                    if key in m and m[key] and m[key][0] != r: m[key] = None; continue
                    if key in m and m[key] is None: continue
                    m[key] = [r, c]; ok += 1
                if ok: lem.add(w); break
    save("de", {k: v for k, v in m.items() if v and k != v[0].lower()}, len(lem))


if __name__ == "__main__":
    en(); de()
