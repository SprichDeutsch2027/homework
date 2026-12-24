#!/usr/bin/env python3
"""Ядро уровней B2 и C1 (24.12.2026, преподаватель: «двигайся в сторону активной-пассивной лексики уровней В2-С1»): самые нужные слова и выражения уровня — первыми, дальше остальное.
   pip install wordfreq --break-system-packages; python3 tools/core_build.py   — после path_build.py, ex_build.py и decent.py (можно повторять)
   Слова не убираются и не меняют уровень — меняется только порядок в words/data/sprint/<язык>_<B2|C1>.json и пишется "core": сколько строк в ядре.
   Внутри — порциями по 40 (станция), по темам курса; порции с более частыми словами раньше."""
import collections, json, os, re
from wordfreq import zipf_frequency as z
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
THR = {"de": {"B2": 3.45, "C1": 3.2}, "en": {"B2": 3.85, "C1": 3.55}}; ART = re.compile(r"^(der|die|das|to|the|an?)\s+", re.I); SIZE = 40
# имена, города, даты и слова-сборки не в ядре
NO = re.compile(r"^(E-|EU-|U-|Ex-|NS-|\d|.*-(Woche|Krankheit|App|weiß|Gold)$)|\d", re.I); PROPER = set("Bayern Österreich Sachsen Hessen Thüringen weniger found times known moving expected Stuttgart Freiburg Baden-Württemberg der Rhein der Michel der Tatort Berlin Hamburg München Wien Köln Leipzig Dresden Frankfurt Schweiz Deutschland Europa timothy yale khan shah jay roger cooper wright earl turner archer freeman negro rape sexy erotic jasper hazel gypsy wan stoke".split()) - {"der"}
def freq(w, tl):
    b = re.sub(r"^sich\s+", "", ART.sub("", w)); return z(b, tl) if " " not in b else min([z(x, tl) for x in re.findall(r"[A-Za-zÄÖÜäöüß'-]+", b)] or [0])      # выражение — по самому редкому слову
RD = {}
def easy(b, tl, lv):       # по словарю чтения (words/data/read) слово заметно ниже уровнем — в ядро верхнего уровня не идёт
    if tl not in RD: d = json.load(open(f"words/data/read/{tl}.json", encoding="utf8")); RD[tl] = {e[0].lower(): e[1] for e in reversed(d["L"])}
    return RD[tl].get(b.lower()) in (("A1", "A2") if lv == "B2" else ("A1", "A2", "B1"))
def in_core(r, tl, lv):
    w = r[0]; b = re.sub(r"^sich\s+", "", ART.sub("", w))
    if re.search(r"[/(…]", w) or NO.search(b) or b in PROPER or not (r[1] and r[2]): return False
    if " " in b:                                                   # выражение: все слова обычные, не «die globale Erwärmung»
        t = re.findall(r"[A-Za-zÄÖÜäöüß'-]+", b); return not re.match(r"(der|die|das)\s", w) and w[-1] not in "!?." and 2 <= len(t) <= 5 and (4.75 if lv == "C1" else 5.2) > min(z(x, tl) for x in t) >= (3.7 if lv == "B2" else 3.4)
    if b[-1] in "!?." or easy(b, tl, lv): return False
    return z(b, tl) >= THR[tl][lv]
def chunk(R, tl):
    G = collections.defaultdict(list); out = []
    for r in R: G[r[3] or "?"].append(r)
    rest = G.pop("?", [])
    for k in sorted(G):
        L = sorted(G[k], key=lambda r: (-freq(r[0], tl), r[0])); n = len(L) // SIZE
        for i in range(n): out.append(L[i * SIZE:(i + 1) * SIZE])
        rest += L[n * SIZE:]
    rest.sort(key=lambda r: (-freq(r[0], tl), r[0])); out += [rest[i:i + SIZE] for i in range(0, len(rest), SIZE)]
    tail = [c for c in out if len(c) < SIZE]; out = [c for c in out if len(c) == SIZE]
    out.sort(key=lambda c: (-sum(freq(r[0], tl) for r in c) / len(c), c[0][0])); return [r for c in out + tail for r in c]
if __name__ == "__main__":
    I = json.load(open("words/data/sprint/index.json"))
    for tl in ("de", "en"):
        for lv in ("B2", "C1"):
            p = f"words/data/sprint/{tl}_{lv}.json"; d = json.load(open(p, encoding="utf8")); C = [r for r in d["w"] if in_core(r, tl, lv)]; ids = {id(r) for r in C}; O = [r for r in d["w"] if id(r) not in ids]
            d["core"] = len(C); d["w"] = chunk(C, tl) + chunk(O, tl); json.dump(d, open(p, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":")); I[tl].setdefault("c", {})[lv] = len(C)
            print(tl, lv, "ядро", len(C), "из", len(d["w"]), "· выражений в ядре", sum(" " in re.sub(r"^sich\s+", "", ART.sub("", r[0])) for r in C))
    json.dump(I, open("words/data/sprint/index.json", "w", encoding="utf8"))
