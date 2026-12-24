#!/usr/bin/env python3
"""Путь A1–B1 (24.12.2026, преподаватель: «чтоб у каждого была возможность пройти уровни А1–В1 на английском и немецком + выражения этих уровней»).
   Правит списки пути по tools/ex/path_<de|en>.txt и равномерно вплетает выражения из tools/ex/ausdruck_<de|en>.txt (в строке 8-е поле = 1).
   python3 tools/path_build.py — применить к words/data/sprint/*.json (можно повторять); sprint_build.py вызывает patch() сам."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "..", "words", "data", "sprint"); LV = ("A1", "A2", "B1")
nk = lambda s: re.sub(r"[^a-zäöüß0-9 ]", "", re.sub(r"^(der|die|das|to|be|the|an?)\s+", "", s.lower().replace("’", "'"))).strip()
def ausdruck(tl):
    """→ {уровень: [[выражение, uk, ru, предложение, начало формы, длина, uk, ru]…]}; форма из двух кусков «[let] you [down]» — подчёркиваем от первой скобки до последней"""
    out, lv = {}, ""
    for i, l in enumerate(open(os.path.join(H, "ex", f"ausdruck_{tl}.txt"), encoding="utf8"), 1):
        l = l.strip()
        if not l or l[0] == "#": continue
        if l[0] == "!": lv = l[1:].strip(); out[lv] = []; continue
        p = [x.strip() for x in l.split(" | ")]; assert len(p) == 6 and all(p), (tl, i, l[:60])
        a = p[3].index("["); s = p[3].replace("[", "").replace("]", ""); z = p[3].rindex("]") - 2 * p[3].count("[") + 2 - 1
        out[lv].append([p[0], p[1], p[2], s, a, z - a, p[4], p[5]])
    return out
def patch(act, tl):
    kill, move, fix, put, ren, kill2 = set(), set(), {}, {}, {}, set()
    for i, l in enumerate(open(os.path.join(H, "ex", f"path_{tl}.txt"), encoding="utf8"), 1):
        l = l.strip()
        if not l or l[0] == "#": continue
        if l.startswith("---"): kill2 |= {x.strip() for x in l[3:].split(";")}
        elif l.startswith("--"): kill |= {x.strip() for x in l[2:].split(";")}
        elif l[0] == "-": move |= {x.strip() for x in l[1:].split(";")}
        elif l[0] == "+": lv, w, uk, ru = [x.strip() for x in l[1:].split(" | ")]; put[w] = (lv, uk, ru)
        elif l[0] == "~": a, b = l[1:].split(" = "); ren[a.strip()] = b.strip()
        else: a, b = l.split(" = ", 1); uk, ru = b.split(" | "); fix[a.strip()] = (uk.strip(), ru.strip())
    X = ausdruck(tl); late = []
    for lv in LV:
        R = []
        for r in act[lv]:
            w = r[0]
            if len(r) > 7: continue                     # вплетённое выражение прошлой сборки
            if w in ren: r = [ren[w]] + r[1:]
            if w in put:
                to, uk, ru = put[w]; r = [w, uk, ru] + r[3:]
                if to != lv: late.append((to, r)); continue
            elif w in kill: continue
            elif w in move: late.append(("B2", r)); continue
            elif w in fix: r = [w, *fix[w]] + r[3:]
            R.append(r)
        act[lv] = R
    have = {nk(r[0]) for r in act["B2"]}
    for to, r in late:
        if to != "B2" or nk(r[0]) not in have: act[to].append(r)
    inp = {r[0] for lv in LV for r in act[lv]}
    for w, (lv, uk, ru) in put.items():
        if w not in inp: act[lv].append([w, uk, ru, "", "", "", ""])
    seen = {nk(r[0]) for r in act["0"]}
    for lv in LV:                                        # одно и то же слово — один раз, на первом уровне; затем выражения через равные промежутки
        R = []
        for r in act[lv]:
            k = nk(r[0]) or r[0]
            if k in seen and (" " in k or tl == "en"): continue
            seen.add(k); R.append(r)
        E = [[x[0], x[1], x[2], "", x[3], x[6], x[7], 1] for x in X.get(lv, []) if nk(x[0]) not in seen]
        for x in E: seen.add(nk(x[0]))
        n, m, out = len(R), len(E), []
        for i, r in enumerate(R):
            out.append(r)
            while E and (m - len(E) + 1) * n <= (i + 1) * m: out.append(E.pop(0))
        act[lv] = out + E
    for lv in ("B2", "C1", "C2"):                       # 24.12: верхние уровни — «--- слово» убрать, «слово = uk | ru» исправить перевод
        if lv in act: act[lv] = [[r[0], *fix[r[0]]] + r[3:] if r[0] in fix else r for r in act[lv] if r[0] not in kill2]
    return act
if __name__ == "__main__":
    idx = json.load(open(os.path.join(D, "index.json")))
    for tl in ("de", "en"):
        act = {lv: json.load(open(os.path.join(D, f"{tl}_{lv}.json"), encoding="utf8"))["w"] for lv in ("0",) + LV + ("B2", "C1", "C2")}; old = {k: len(v) for k, v in act.items()}; patch(act, tl)
        for lv, rows in act.items():
            json.dump({"tl": tl, "lv": lv, "w": rows}, open(os.path.join(D, f"{tl}_{lv}.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":")); idx[tl]["a"][lv] = len(rows)
        print(tl, old, "→", idx[tl]["a"], "выражений добавлено", {lv: sum(len(r) > 7 for r in act[lv]) for lv in LV})
    json.dump(idx, open(os.path.join(D, "index.json"), "w", encoding="utf8"))
