#!/usr/bin/env python3
"""Пакеты словарей для переводчика сайта (23.12.2026): вместо сотен мелких файлов — один на язык.
   python3 tools/pack_build.py           — собрать words/data/pack/*.json и вписать версии в site.js (строка «const PKV»)
   python3 tools/pack_build.py --check   — только проверить, что пакеты совпадают с мелкими файлами (код возврата 1 — нет)
Запускать после ЛЮБОЙ правки words/data/mo, words/data/ruuk, words/data/kerntr. Мелкие файлы остаются: ими пользуются подсказки к одному слову и запасной путь.
Пакет: {"группа": {ключ: значение…}}. Группа — первая буква имени файла (s000…s1ff → "s"): ключи в файлах одной группы не повторяются, поэтому номер файла не нужен;
файлы без номера (meta, guess, model) — под своим именем. Ключи по алфавиту — так gzip GitHub Pages сжимает лучше."""
import glob, hashlib, json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); D = os.path.join(R, "words/data"); check = "--check" in sys.argv
SRC = {"mo-de": "mo/de", "mo-en": "mo/en", "mo-ru": "mo/ru", "mo-uk": "mo/uk", "ruuk": "ruuk", "kt-de": "kerntr/de", "kt-en": "kerntr/en"}
V, bad = {}, []
os.makedirs(os.path.join(D, "pack"), exist_ok=True)
for name, d in SRC.items():
    G = {}
    for f in sorted(glob.glob(os.path.join(D, d, "*.json"))):
        k = os.path.basename(f)[:-5]; o = json.load(open(f, encoding="utf8"))
        if not re.fullmatch(r"[a-z][0-9a-f]{2,3}", k): G[k] = o; continue
        g = G.setdefault(k[0], {}); dup = g.keys() & o.keys(); assert not dup, (name, k, list(dup)[:3]); g.update(o)
    G = {g: dict(sorted(o.items())) if len(g) == 1 else o for g, o in G.items()}
    s = json.dumps(G, ensure_ascii=False, separators=(",", ":")).encode(); V[name] = hashlib.sha1(s).hexdigest()[:8]
    p = os.path.join(D, "pack", name + ".json"); old = open(p, "rb").read() if os.path.exists(p) else b""
    if old != s:
        bad.append(name)
        if not check: open(p, "wb").write(s)
    print(name, V[name], f"{len(s) // 1024} КБ", "изменён" if old != s else "=")
line = "const PKV = " + json.dumps(V, separators=(",", ":")) + ";"
sj = os.path.join(R, "site.js"); t = open(sj, encoding="utf8").read(); m = re.search(r"const PKV = \{.*?\};", t); assert m, "в site.js нет строки const PKV"
if m.group(0) != line:
    bad.append("site.js")
    if not check: open(sj, "w", encoding="utf8").write(t.replace(m.group(0), line))
if check: print("ПАКЕТЫ УСТАРЕЛИ: " + ", ".join(bad) + " → python3 tools/pack_build.py" if bad else "пакеты совпадают"); sys.exit(1 if bad else 0)
