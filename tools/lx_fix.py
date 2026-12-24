#!/usr/bin/env python3
"""tools/ex/tr_lx.txt → words/data_lx*/topics/T*.json: исправленные переводы предложений (24.12.2026). Запускать после tools/lx_trainer_build.py; можно повторять."""
import glob, json, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
F = {}
for l in open("tools/ex/tr_lx.txt", encoding="utf8"):
    if l.strip() and l[0] != "#": s, uk, ru = [x.strip() for x in l.split(" | ")]; F[s] = (uk, ru)
cl = lambda s: re.sub(r"<.*?>", "", s or "").strip(); n = 0; used = set()
def walk(o):
    global n; ch = False
    if isinstance(o, dict):
        s = cl(o.get("de") or o.get("en")) if isinstance(o.get("de") or o.get("en"), str) else ""
        if s in F and "uk" in o:
            used.add(s)
            if (o.get("uk"), o.get("ru")) != F[s]: o["uk"], o["ru"] = F[s]; n += 1; ch = True
        for v in o.values(): ch |= walk(v)
    elif isinstance(o, list):
        for v in o: ch |= walk(v)
    return ch
for p in glob.glob("words/data_lx*/topics/T*.json"):
    raw = open(p, encoding="utf8").read(); d = json.loads(raw); sp = ", " if '", "' in raw[:300] else ","
    if walk(d): json.dump(d, open(p, "w", encoding="utf8"), ensure_ascii=False, separators=(sp, ": " if sp == ", " else ":"))
print("исправлено мест", n, "| не нашлось в темах:", [s for s in F if s not in used])
