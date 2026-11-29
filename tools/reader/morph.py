"""Грамматика форм для «Чтива» (разбор по тапу и согласование при заменах): words/data/read/morph_{de,en}.json
de — из de.wiktionary (kaikki.org, CC BY-SA): форма → [[лемма, часть речи, клетки]], у существительных род и мн. ч.,
     у глаголов вспомогательный (haben/sein), отделяемость, переходность.
en — lemminflect (MIT): форма → [[лемма, часть речи, теги Penn]].
Запуск из корня репозитория: python3 tools/reader/morph.py"""
import gzip, json, os, re
from collections import defaultdict

CASE = {"nominative": "Nom", "genitive": "Gen", "dative": "Dat", "accusative": "Akk"}
NUM = {"singular": "Sg", "plural": "Pl"}
GEN = {"masculine": "M", "feminine": "F", "neuter": "N"}


def de():
    d = json.load(open("words/data/read/de.json")); lem = {r[0] for r in d["L"]}
    forms = defaultdict(list); nouns, verbs, sepf = {}, {}, {}
    with gzip.open("/tmp/dict/de.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            i = line.find('"word": "'); w = line[i + 9:line.find('"', i + 9)]
            if w not in lem: continue
            o = json.loads(line)
            if o.get("lang_code") != "de": continue
            pos = o.get("pos"); fs = o.get("forms") or []
            if pos == "noun":
                g = [GEN[t] for t in (o.get("tags") or []) if t in GEN]
                cells = defaultdict(set)
                for x in fs:
                    t = set(x.get("tags") or []); c = [CASE[k] for k in t if k in CASE]; n = [NUM[k] for k in t if k in NUM]
                    if c and n and " " not in x["form"]: cells[x["form"]].add(c[0] + "." + n[0])
                if w not in nouns:
                    pl = next((x["form"] for x in fs if set(x.get("tags") or []) >= {"nominative", "plural"}), "")
                    nouns[w] = ["/".join(g), pl]
                for fm, cs in cells.items(): forms[fm.lower()].append([w, "N", "|".join(sorted(cs))])
            elif pos == "verb":
                pres = [x["form"] for x in fs if (x.get("tags") or []) == ["present"]]
                past = [x["form"] for x in fs if (x.get("tags") or []) == ["past"]]
                p2 = [x["form"] for x in fs if "participle-2" in (x.get("tags") or [])]
                k2 = [x["form"] for x in fs if (x.get("tags") or []) == ["subjunctive-ii"]]
                aux = sorted({x["form"] for x in fs if "auxiliary" in (x.get("tags") or [])})
                sep = any(" " in x for x in pres + past)
                tr = sorted({t for s in o.get("senses", []) for t in (s.get("tags") or []) if t in ("transitive", "intransitive", "reflexive")})
                if w not in verbs: verbs[w] = ["/".join(aux), 1 if sep else 0, "/".join(tr)]
                cell = defaultdict(set)
                if sep:                                                   # fängt … an: ключ «fängt|an», чтобы не засорять «fängt»
                    for fm, c in zip(pres, ("Präs.1Sg", "Präs.2Sg", "Präs.3Sg")):
                        if " " in fm: sepf.setdefault(fm.lower().replace(" ", "|"), [w, c])
                    for fm in past[:1]:
                        if " " in fm: sepf.setdefault(fm.lower().replace(" ", "|"), [w, "Prät.1/3Sg"])
                    for fm in p2[:1]: forms[fm.lower()].append([w, "V", "Part2"])
                    forms[w.lower()].append([w, "V", "Inf"]); continue
                if len(pres) == 3:
                    for fm, c in zip(pres, ("Präs.1Sg", "Präs.2Sg", "Präs.3Sg")): cell[fm.split(" ")[0]].add(c)
                for fm in past[:1]: cell[fm.split(" ")[0]].add("Prät.1/3Sg")
                for fm in k2[:1]: cell[fm.split(" ")[0]].add("Konj2.1/3Sg")
                for fm in p2[:1]: cell[fm].add("Part2")
                cell[w].add("Inf")
                for fm, cs in cell.items(): forms[fm.lower()].append([w, "V", "|".join(sorted(cs))])
            elif pos == "adj":
                cell = defaultdict(set)
                for x in fs:
                    t = x.get("tags") or []; fm = x["form"]
                    if " " in fm: fm = fm.split(" ")[-1]
                    deg = "Komp" if "comparative" in t else "Sup" if "superlative" in t else "Pos"
                    c = [CASE[k] for k in t if k in CASE]; n = [NUM[k] for k in t if k in NUM]; g = [GEN[k] for k in t if k in GEN]
                    cell[fm].add(deg + ("." + c[0] + "." + n[0] + ("." + g[0] if g else "") if c and n else ""))
                for fm, cs in cell.items():
                    degs = sorted({c.split(".")[0] for c in cs}); dec = sorted({".".join(c.split(".")[1:]) for c in cs if "." in c})
                    forms[fm.lower()].append([w, "A", "/".join(degs) + (":" + "|".join(dec[:8]) if dec else "")])
    # компактно: лемма — индексом в de.json L; клетки существительного — битовой маской (Nom,Gen,Dat,Akk × Sg,Pl), прилагательное — только степень
    li = {}
    for i, r in enumerate(d["L"]): li.setdefault(r[0], i)
    CELLS = [c + "." + n for n in ("Sg", "Pl") for c in ("Nom", "Gen", "Dat", "Akk")]
    def pack(r):
        w, pos, code = r
        if pos == "N": code = sum(1 << CELLS.index(c) for c in code.split("|") if c in CELLS)
        if pos == "A": code = code.split(":")[0]
        return [li[w], pos, code]
    forms = {k: [pack(r) for r in v] for k, v in forms.items()}
    sepf = {k: [li[v[0]], v[1]] for k, v in sepf.items()}
    out = {"f": forms, "s": sepf, "cells": CELLS, "n": nouns, "v": verbs, "src": "de.wiktionary.org (CC BY-SA) via kaikki.org"}
    p = "words/data/read/morph_de.json"; json.dump(out, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
    print("de форм", len(forms), "сущ", len(nouns), "глаг", len(verbs), "байт", os.path.getsize(p))


def en():
    from lemminflect import getAllLemmas, getAllInflections
    d = json.load(open("words/data/read/en.json")); forms = {}
    from lemminflect import getAllInflections as gai
    allf = set(d["F"]); n_add = 0
    for i, r in enumerate(d["L"]):                                  # формы лемм словаря (swept → sweep), которых в словаре не было
        if not re.fullmatch(r"[a-z]+", r[0]): continue
        for upos in ("NOUN", "VERB", "ADJ", "ADV"):
            for t, vs in gai(r[0], upos).items():
                for v in vs:
                    if v not in d["F"]: d["F"][v] = d["F"].get(r[0], i); n_add += 1
                    allf.add(v)
    json.dump(d, open("words/data/read/en.json", "w"), ensure_ascii=False, separators=(",", ":")); print("en: форм добавлено в словарь", n_add)
    for fm in allf:
        if not re.fullmatch(r"[a-z]+", fm): continue
        rs = []
        for upos, ls in getAllLemmas(fm).items():
            for l in ls[:1]:
                infl = getAllInflections(l, upos)
                tags = sorted(t for t, v in infl.items() if fm in v)
                if tags: rs.append([l, upos[0] if upos != "AUX" else "X", "|".join(tags)])
        if rs: forms[fm] = rs
    p = "words/data/read/morph_en.json"; json.dump({"f": forms, "src": "lemminflect (MIT)"}, open(p, "w"), separators=(",", ":"))
    print("en форм", len(forms), "байт", os.path.getsize(p))


if __name__ == "__main__":
    en(); de()
