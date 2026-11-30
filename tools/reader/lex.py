"""Лексикон «Чтива» по частям речи: words/data/read/lex_{de,en}.json
  "P": { "лемма": { "NOUN": [ru, uk, уровень], "VERB": [...] } }  — переводы для каждой части речи отдельно
        (work: сущ. «работа» / глагол «работать»; Essen / essen; fly: «муха» / «летать»). Только у слов, где частей речи ≥ 2.
  "X": [ [ "выражение", ru, uk, уровень, значение-en ], … ]       — устойчивые выражения и фразовые глаголы, в т. ч. с разрывом
        (turn … off, make up one's mind, take sth into account; Angst haben vor, jemandem Bescheid geben, sich freuen auf)
  "S": { "лемма|UPOS": [ ["синоним", уровень], … ] }              — синонимы любого уровня (выше и ниже) для списка «слова по уровням»
Источники: Викисловарь (kaikki.org, CC BY-SA), WordNet 3.0, OpenThesaurus (LGPL), wordfreq, CEFR-J; уровни — как в {de,en}.json.
Запуск: python3 tools/reader/lex.py en|de"""
import gzip, json, os, re, sys
from collections import defaultdict
from wordfreq import zipf_frequency

POS = {"noun": "NOUN", "verb": "VERB", "adj": "ADJ", "adv": "ADV", "prep": "ADP", "pron": "PRON", "conj": "CCONJ", "num": "NUM", "intj": "INTJ", "det": "DET", "article": "DET", "particle": "PART"}
XPOS = {"phrase", "verb", "prep_phrase", "adv", "noun", "intj", "proverb", "adj"}
LV = ["A1", "A2", "B1", "B2", "C1", "C2"]


def lvl(z):
    return "A1" if z >= 5.0 else "A2" if z >= 4.4 else "B1" if z >= 3.9 else "B2" if z >= 3.4 else "C1" if z >= 2.8 else "C2"


def clean(w): return re.sub(r"\s*\(.*?\)|\[.*?\]", "", w).replace("́", "").strip()


def trs_of(o):
    return (o.get("translations") or []) + [t for s in (o.get("senses") or []) for t in (s.get("translations") or [])]


def first(trs, code, n=2):
    out = []
    for t in trs:
        if (t.get("lang_code") or t.get("code")) == code and t.get("word"):
            w = clean(t["word"])
            if w and w not in out: out.append(w)
        if len(out) >= n: break
    return ", ".join(out)


def build(tl):
    d = json.load(open(f"words/data/read/{tl}.json")); base = {}
    for r in d["L"]: base.setdefault(r[0], r)
    piv = json.load(open("/tmp/dict/en_pivot.json"))
    per = defaultdict(dict); X = {}; syn = defaultdict(list); XN = set()
    src = gzip.open("/tmp/dict/de.jsonl.gz", "rt", encoding="utf-8") if tl == "de" else open("/tmp/dict/en.jsonl", encoding="utf-8")
    for line in src:
        if f'"lang_code": "{tl}"' not in line: continue
        try: o = json.loads(line)
        except Exception: continue
        w, pos = o.get("word", ""), o.get("pos")
        if not w or o.get("lang_code") != tl: continue
        trs = trs_of(o); ru, uk = first(trs, "ru"), first(trs, "uk")
        if tl == "de" and not (ru or uk):
            en = first(trs, "en", 1)
            if en and en.lower() in piv: ru, uk = piv[en.lower()]
        gl = next((g for s in (o.get("senses") or []) for g in (s.get("glosses") or []) if g), "")[:80]
        if " " in w:                                                        # выражение
            if pos not in XPOS or len(w.split()) > 6 or len(w) > 48: continue
            if not (ru or uk or gl): continue
            if re.match(r"(\d\. Person|Nominativ|Genitiv|Dativ|Akkusativ|Partizip|Variante|Plural|Singular|alternative|plural of|past tense|present participle|misspelling|obsolete|archaic)", gl, re.I) and not (ru or uk): continue
            if pos == "noun" and not (ru or uk): continue
            z = zipf_frequency(w, tl)
            if tl == "en" and not ((ru or uk) and z >= 2.8 or z >= 4.0): continue      # английских выражений сотни тысяч — берём частые
            if tl == "de" and z < 1.5 and not (ru or uk): continue
            if w not in X: X[w] = [w, ru, uk, lvl(z), gl]                    # de: значение по-немецки, если нет перевода
            continue
        if tl == "de":                                                   # «Redewendungen» внутри статьи: jemandem Bescheid geben
            for x in (o.get("expressions") or []):
                xw = clean(x.get("word", ""))
                if " " in xw and len(xw.split()) <= 6: XN.add(xw)
        up = POS.get(pos)
        if not up or w not in base: continue
        if (ru or uk) and up not in per[w]: per[w][up] = [ru, uk]
        for s in (o.get("synonyms") or []) + [y for s_ in (o.get("senses") or []) for y in (s_.get("synonyms") or [])]:
            sw = s.get("word", "")
            if sw and " " not in sw and sw in base and sw != w and sw not in syn[w + "|" + up]: syn[w + "|" + up].append(sw)
    if tl == "de":                                                       # немецкие выражения без перевода — значение из английского Викисловаря
        need = {x for x in XN if x not in X}; gl_en = {}
        for line in open("/tmp/dict/en.jsonl", encoding="utf-8"):
            if '"lang_code": "de"' not in line or '"word": "' not in line: continue
            i = line.find('"word": "'); w = line[i + 9:line.find('"', i + 9)]
            if " " not in w or (w not in need and w not in X): continue
            o = json.loads(line)
            if o.get("lang_code") != "de": continue
            g = next((g for s_ in (o.get("senses") or []) for g in (s_.get("glosses") or []) if g), "")
            if g: gl_en.setdefault(w, g[:80])
        for w in need | set(X):
            g = gl_en.get(w, "")
            if w in X:
                if not X[w][4]: X[w][4] = g
                continue
            k = re.sub(r"^to ", "", g.lower()).split(";")[0].split(",")[0].strip(); pv = piv.get(k) or piv.get(" ".join(k.split()[:2])) or piv.get(k.split(" ")[0] if len(k.split()) <= 2 else "")
            if pv or g: X[w] = [w, (pv or ["", ""])[0], (pv or ["", ""])[1], lvl(zipf_frequency(w, "de")), g]
    # уровни частей речи: уровень леммы (у en — по CEFR-J, если есть своя часть речи)
    cefr = {}
    if tl == "en":
        import csv
        CP = {"noun": "NOUN", "verb": "VERB", "adjective": "ADJ", "adverb": "ADV", "preposition": "ADP", "pronoun": "PRON", "conjunction": "CCONJ", "determiner": "DET"}
        for f in ("cefrj-vocabulary-profile-1.5.csv", "octanove-vocabulary-profile-c1c2-1.0.csv"):
            for row in csv.DictReader(open(f"tools/reader/lists/{f}", encoding="utf-8-sig")):
                if row["pos"] in CP and row["CEFR"][:2] in LV:
                    for h in row["headword"].split("/"): cefr.setdefault((h.strip(), CP[row["pos"]]), row["CEFR"][:2])
    P = {}
    for w, ps in per.items():
        if len(ps) < 2: continue
        P[w] = {up: [ru, uk, cefr.get((w, up), base[w][1])] for up, (ru, uk) in ps.items()}
    # синонимы любого уровня: WordNet / OpenThesaurus + Викисловарь
    if tl == "en":
        from nltk.corpus import wordnet as wn
        WNP = {"NOUN": wn.NOUN, "VERB": wn.VERB, "ADJ": wn.ADJ, "ADV": wn.ADV}
        for w in base:
            if not re.fullmatch(r"[a-z]+", w): continue
            for up, p in WNP.items():
                ss = wn.synsets(w, p)[:2]
                for n_, s in enumerate(ss):
                    for l in s.lemmas() + [l2 for s2 in (s.similar_tos() if p == wn.ADJ and n_ == 0 else []) for l2 in s2.lemmas()]:
                        c = l.name()
                        if c != w and "_" not in c and c in base and c not in syn[w + "|" + up]: syn[w + "|" + up].append(c)
    else:
        BAD = re.compile(r"\((ugs|derb|vulg|veraltet|abwertend|Jargon)", re.I)
        sets = defaultdict(list)
        for line in open("/tmp/thes/openthesaurus.txt", encoding="utf-8"):
            if line.startswith("#"): continue
            ws = [clean(x) for x in line.strip().split(";") if not BAD.search(x)]
            ws = [x for x in ws if x in base]
            for x in ws: sets[x].append(ws)
        for w, ss in sets.items():
            up = "NOUN" if w[0].isupper() else "VERB" if re.search(r"(en|ern|eln)$", w) else "ADJ"
            from collections import Counter
            cnt = Counter(c for s in ss for c in s if c != w and c[0].isupper() == w[0].isupper())
            fs0 = set(ss[0]) if len(ss) <= 3 else set()          # у многозначных слов — только то, что встречается в 2+ значениях
            keep = sorted((c for c in cnt if cnt[c] >= 2 or c in fs0), key=lambda c: -cnt[c])
            for c in keep:
                if c not in syn[w + "|" + up]: syn[w + "|" + up].append(c)
    S = {k: [[c, base[c][1]] for c in v[:12]] for k, v in syn.items() if v}
    Xs = sorted(X.values(), key=lambda x: (x[3], x[0]))
    out = {"P": P, "X": Xs, "S": S, "src": "Wiktionary (CC BY-SA) via kaikki.org; WordNet 3.0; OpenThesaurus (LGPL); wordfreq; CEFR-J"}
    p = f"words/data/read/lex_{tl}.json"; json.dump(out, open(p, "w"), ensure_ascii=False, separators=(",", ":"))
    print(tl, "лемм с частями речи", len(P), "выражений", len(Xs), "синонимов у", len(S), "байт", os.path.getsize(p))


if __name__ == "__main__":
    build(sys.argv[1])
