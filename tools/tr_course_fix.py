#!/usr/bin/env python3
"""22.12.2026: переводы словаря words/data/tr2/de сверяются с переводами курса (words/data/sprint/de_*.json — 750 тем).
Русский перевод совпал с курсом, а украинский нет → украинский из курса (Kaution «стан» → «застава»). Не совпал и русский — другое значение: курс ставится первым.
Заменённое пишется в words/data/tr2/de/old.json {слово: [старый uk, старый ru]} — site.js (bkRepair) правит такие переводы в уже сохранённых Корзинках.
Запуск после tools/tr_build.py и tools/tr_uk_fill.js: python3 tools/tr_course_fix.py [--write]"""
import json, glob, re, sys, collections
S = lambda s: {w[:4] for w in re.findall(r"[а-яіїєґё']{3,}", str(s).lower().replace("’", "'").replace("ё", "е"))}
C = {}; two = set()
for lv in ["0", "A1", "A2", "B1", "B2", "C1", "C2"]:
    for r in json.load(open(f"words/data/sprint/de_{lv}.json", encoding="utf8"))["w"]:
        m = re.match(r"^(?:(?:der|die|das)\s+)?([A-Za-zÄÖÜäöüß-]+)$", r[0])
        if m and r[1] and r[2]: C.setdefault(m[1], (r[1], r[2]))
files = {f: json.load(open(f, encoding="utf8")) for f in glob.glob("words/data/tr2/de/l*.json")}
cnt = collections.Counter(e[0] for d in files.values() for e in d.values()); old, a, b = {}, 0, 0
for d in files.values():
    for e in d.values():
        w = e[0]
        if w not in C or cnt[w] > 1: continue
        uk, ru = C[w]; o = [e[2], e[1]]
        if S(uk) & S(e[2]) or not S(uk): continue
        if S(ru) & S(e[1]): e[2] = uk; a += 1
        else: e[1] = ru + ("; " + e[1] if e[1] else ""); e[2] = uk + ("; " + e[2].replace("≈ ", "") if e[2] else ""); b += 1
        if o[0]: old[w] = o
print("украинский исправлен:", a, "· добавлено значение курса:", b, "· всего слов курса в словаре:", sum(1 for w in C if cnt[w] == 1))
if "--write" in sys.argv:
    for f, d in files.items(): json.dump(d, open(f, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    json.dump(old, open("words/data/tr2/de/old.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
