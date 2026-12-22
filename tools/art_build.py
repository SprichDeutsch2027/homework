#!/usr/bin/env python3
"""22.12.2026: артикли существительных для «＋ Своє слово» в Кошику (bkx.js) — words/data/art_de.json {m: "Vertrag|…", f: …, n: …, p: … (только мн. ч.)}.
Источник — слова 750 тем курса (words/data/sprint/de_*.json) и слова уроков (lessons/*/meta.json); слово с двумя разными артиклями не берётся.
Род из морфологии (words/data/mo) сюда НЕ берём: там бывает неверный (Kaution — m). Запуск: python3 tools/art_build.py"""
import json, glob, re, collections
A = collections.defaultdict(collections.Counter)
def add(w, k):
    m = re.match(r"^(der|die|das)\s+([A-ZÄÖÜ][A-Za-zÄÖÜäöüß-]+)(.*)$", w.strip())
    if not m: return
    a, n, rest = m.groups(); 
    if re.match(r"\s+[A-Za-zÄÖÜäöü]", rest) or n.endswith("-"): return
    pl = bool(re.search(r"\b(Pl|Plural|мн|множ)", rest))
    A[n]["p" if pl else {"der": "m", "die": "f", "das": "n"}[a]] += k
for f in glob.glob("words/data/sprint/de_*.json"):
    for r in json.load(open(f, encoding="utf8"))["w"]: add(r[0], 1)
for f in glob.glob("lessons/*/meta.json"):
    M = json.load(open(f, encoding="utf8"))
    for x in (M.get("words") or []) + (M.get("words2") or []): add(x["w"], 1)
out = {"m": [], "f": [], "n": [], "p": []}; two = []
for n, c in A.items():
    if len(c) > 1 and set(c) != {"p", "f"}: two.append((n, dict(c))); continue
    out["p" if "p" in c else next(iter(c))].append(n)
json.dump({k: "|".join(sorted(v)) for k, v in out.items()}, open("words/data/art_de.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
print({k: len(v) for k, v in out.items()}, "с двумя артиклями:", len(two), two[:12])
