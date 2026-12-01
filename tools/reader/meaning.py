"""Проверка смысла для замен из lsbert.py: замена годится, если по WordNet это синоним, близкое прилагательное
или более общее слово (гипероним, до 3 шагов вверх: Talfahrt → Fahrt — нет, Höchststand → Stand — да, Risiko → Gefahr — да).
Соседи по классу (niederländisch → deutsch, Montag → Dienstag) и антонимы отбрасываются.
Немецкий — OdeNet (открытый немецкий WordNet, CC BY-SA) + связи с английским WordNet через ILI; английский — Princeton WordNet (nltk).
  python3 tools/reader/meaning.py de|en  → tools/reader/auto_<язык>_ok.tsv (принятые пары) и печать отвергнутых для просмотра
Нужно: /tmp/odenet (git clone https://github.com/hdaSprachtechnologie/odenet), /tmp/ili-map-pwn30.tab (globalwordnet/cili),
WordNet nltk в ~/nltk_data/corpora/wordnet."""
import collections, csv, os, re, sys, xml.etree.ElementTree as ET
from nltk.corpus import wordnet as wn

TL = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
PW = {"NOUN": "n", "VERB": "v", "ADJ": "a", "ADV": "r"}
GENERAL = {"entity.n.01", "physical_entity.n.01", "abstraction.n.06", "object.n.01", "whole.n.02", "thing.n.12", "act.n.02", "event.n.01",
           "psychological_feature.n.01", "attribute.n.02", "relation.n.01", "group.n.01", "measure.n.02", "matter.n.03", "causal_agent.n.01",
           "person.n.01", "organism.n.01", "living_thing.n.01", "artifact.n.01", "instrumentality.n.03", "communication.n.02", "state.n.02",
           "be.v.01", "change.v.01", "change.v.02", "make.v.03", "act.v.01", "move.v.02", "get.v.01", "have.v.01", "do.v.01", "cause.v.01"}

def pwn_rel(S_h, S_c):
    """S_h, S_c — множества синсетов Princeton WordNet"""
    if S_h & S_c: return "syn"
    for s in S_h:
        sims = set(s.similar_tos()) | {x for a in s.also_sees() for x in [a]}
        if sims & S_c: return "sim"
    for s in S_h:
        if {a.synset() for l in s.lemmas() for a in l.antonyms()} & S_c: return "ant"
    for s in S_h:
        lvl = {s}
        for depth in range(2):
            lvl = {h for x in lvl for h in x.hypernyms() + x.instance_hypernyms()}
            hit = {x for x in lvl if x.name() not in GENERAL and x.min_depth() >= 3} & S_c
            if hit: return f"hyper{depth + 1}"
    return ""

if TL == "en":
    def rel(h, c, pos):
        p = PW[pos]; S_h = set(wn.synsets(h, p)); S_c = set(wn.synsets(c.replace(" ", "_"), p))
        if pos == "ADV" and not (S_h and S_c):
            return ""
        return pwn_rel(S_h, S_c) if S_h and S_c else "?"
else:
    ili = dict(l.rstrip("\n").split("\t") for l in open("/tmp/ili-map-pwn30.tab"))
    root = ET.parse("/tmp/odenet/odenet/wordnet/deWordNet.xml").getroot()
    lex = collections.defaultdict(set); hyp = collections.defaultdict(set); ant = collections.defaultdict(set); toP = {}
    sense2syn = {}
    for le in root.iter("LexicalEntry"):
        lm = le.find("Lemma"); w, p = lm.get("writtenForm").lower(), lm.get("partOfSpeech")
        for se in le.findall("Sense"):
            lex[(w, p)].add(se.get("synset")); sense2syn[se.get("id")] = se.get("synset")
    for le in root.iter("LexicalEntry"):
        for se in le.findall("Sense"):
            for r in se.findall("SenseRelation"):
                if r.get("relType") == "antonym" and r.get("target") in sense2syn: ant[se.get("synset")].add(sense2syn[r.get("target")])
    for sy in root.iter("Synset"):
        i = sy.get("ili")
        if i and i in ili:
            off, p = ili[i].split("-")
            try: toP[sy.get("id")] = wn.synset_from_pos_and_offset(p if p != "s" else "a", int(off))
            except Exception: pass
        for r in sy.findall("SynsetRelation"):
            if r.get("relType") == "hypernym": hyp[sy.get("id")].add(r.get("target"))
            if r.get("relType") == "antonym": ant[sy.get("id")].add(r.get("target"))
    def syns(w, pos):
        p = {"NOUN": "n", "VERB": "v", "ADJ": "a", "ADV": "r"}[pos]
        return lex.get((w.lower(), p), set()) | (lex.get((w.lower(), "a"), set()) if pos == "ADV" else set())
    def rel(h, c, pos):
        A, B = syns(h, pos), syns(c, pos)
        if not A or not B: return "?"
        if A & B: return "syn"
        if any(ant[a] & B for a in A): return "ant"
        lvl = set(A)
        for depth in range(2):
            lvl = {x for a in lvl for x in hyp[a]}
            if lvl & B: return f"hyper{depth + 1}"
        r = pwn_rel({toP[a] for a in A if a in toP}, {toP[b] for b in B if b in toP})
        return r if r else ""

src = os.path.join(HERE, f"auto_{TL}.tsv")
if not os.path.exists(src):                          # прогон ещё идёт — берём готовую часть
    F = ["lemma", "pos", "lv", "cand", "clv", "votes", "seen", "ctx", "form"]
    rows = [dict(zip(F, l.rstrip("\n").split("\t"))) for l in open(os.path.join(HERE, f"auto_{TL}.part.tsv"))]
    rows = [r for r in rows if r.get("cand")]
else: rows = list(csv.DictReader(open(src), delimiter="\t"))
by = collections.defaultdict(list)
for r in rows: by[(r["lemma"], r["pos"])].append(r)
ok, rej = [], collections.Counter()
for (lem, pos), rs in by.items():
    if TL == "en" and lem[:1].isupper(): continue          # Democratic, Eastern — имена собственные
    for r in rs:                                    # по убыванию голосов модели: первая замена, которую подтверждает WordNet
        k = rel(lem, r["cand"], pos); r["rel"] = k
        if k in ("syn", "sim") or k.startswith("hyper"):
            ok.append(r); break
        rej[k or "none"] += 1
with open(os.path.join(HERE, f"auto_{TL}_ok.tsv"), "w") as f:
    f.write("lemma\tpos\tlv\tcand\tclv\tvotes\tseen\tctx\trel\n")
    for r in ok: f.write("\t".join(r[k] for k in ["lemma", "pos", "lv", "cand", "clv", "votes", "seen", "ctx", "rel"]) + "\n")
print(f"{TL}: слов {len(by)}, принято замен {len(ok)}, отвергнуто вариантов: {dict(rej)}")
print(collections.Counter(r["rel"] for r in ok))
