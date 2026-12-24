#!/usr/bin/env python3
"""🌳 Сад слов: tools/ex/garten_{de,en}.txt → words/data/garten/{de,en}.json (garden.js). python3 tools/garden_build.py
Дерево: {k: слово, uk, ru, lv, f: [{c: n|v|a|p, w, uk, ru, p, g, q}], x: [{a, b, c — «до [партнёр] после», uk, ru, s: предложение с {…}, w: неверные партнёры}]}.
Проверяет: разметку, буквы украинского и русского, партнёра в предложении, повторы, неизвестные слова (по words/data/read)."""
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); bad = 0
def err(*a):
    global bad; bad += 1; print("✗", *a)
def build(tl):
    T, lv, cur = [], "A1", None; L = json.load(open(f"{R}/words/data/read/{tl}.json"))["L"]; kn = {e[0].lower() for e in L}; seen = set()
    for i, l in enumerate(open(f"{R}/tools/ex/garten_{tl}.txt", encoding="utf8").read().split("\n"), 1):
        if not l.strip() or l[0] == "#": continue
        if l[0] == "!": lv = l[1:].strip(); continue
        p = [x.strip() for x in l.split(" | ")]
        if len(p) < 3 or not all(p): err(tl, i, "пустые поля", l); continue
        if re.search("[ыэъё]", p[1].lower()) or re.search("[іїєґ]", p[2].lower()): err(tl, i, "буквы перевода", p[1], "|", p[2])
        if len(p) == 3: cur = {"k": p[0], "uk": p[1], "ru": p[2], "lv": lv, "f": [], "x": []}; T.append(cur); continue
        if len(p) == 4:
            m = re.match(r"([nvap]) (.+)", p[0])
            if not m or "{" not in p[3]: err(tl, i, "строка семьи", l); continue
            if cur["k"].split()[-1].lower() != m[2].lower() and m[2] not in cur["k"] and re.sub(r"^(sich|der|die|das) ", "", m[2]).lower() not in kn: print("  ? нет в словаре:", tl, m[2])
            cur["f"].append({"c": m[1], "w": m[2], "uk": p[1], "ru": p[2], "s": p[3]}); continue
        m = re.match(r"(.*?)\[(.+?)\](.*)$", p[0]); w = [x.strip() for x in p[4].split(",")]
        if not m or len(p) != 5 or len(w) != 3 or "{" not in p[3]: err(tl, i, "сочетание", l); continue
        full = (m[1] + m[2] + m[3]).strip()
        if m[2] in w or len(set(w)) < 3: err(tl, i, "ловушки", w)
        if full.lower() in seen: err(tl, i, "повтор", full)
        seen.add(full.lower()); g = " ".join(re.findall(r"\{(.+?)\}", p[3])).lower(); a = m[2].lower().split()[-1]
        if g[:2] != a[:2] and a[:3] not in g and g[-3:] != a[-3:]: print("  ? партнёр и предложение:", tl, i, full, "|", g)
        cur["x"].append({"a": m[1].strip(), "b": m[2], "c": m[3].strip(), "uk": p[1], "ru": p[2], "s": p[3], "w": w})
    for t in T:
        if not t["x"]: err(tl, "дерево без сочетаний", t["k"])
    os.makedirs(f"{R}/words/data/garten", exist_ok=True); json.dump(T, open(f"{R}/words/data/garten/{tl}.json", "w"), ensure_ascii=False, separators=(",", ":"))
    from collections import Counter
    print(tl, "деревьев", len(T), dict(Counter(t["lv"] for t in T)), "слов семьи", sum(len(t["f"]) for t in T), "сочетаний", sum(len(t["x"]) for t in T))
[build(t) for t in ("de", "en")]; sys.exit(bool(bad))
