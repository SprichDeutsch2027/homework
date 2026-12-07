#!/usr/bin/env python3
"""Серии сериала-RPG (формат — tools/story/FORMAT.md):
    words/src/story/<de|en>/T###.txt  →  words/data/story/<de|en>/T###.json + index.json
    python3 tools/story_build.py de            — все серии
    python3 tools/story_build.py de 1 2 7      — выбранные
    python3 tools/story_build.py de --check 7  — только проверить
Проверки: три части у каждой строки, буквы языков, переходы, концовки, покрытие слов ядра на каждом пути, слова сундука."""
import glob, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FAMILY = {"igor", "irina", "danja", "nika", "oma", "opa", "persik", "snickers"}
UKX, RUX = re.compile(r"[ыэёъЫЭЁЪ]"), re.compile(r"[іїєґІЇЄҐ]")
CYR = re.compile(r"[А-Яа-яЁёІіЇїЄєҐґ]")
ENDS = {"good", "bad", "funny", "mystery"}


def norm(w):
    w = w.strip().lower().replace("(pl.)", "").strip()
    w = re.sub(r"^(der|die|das|sich)\s+", "", w)
    return w


class Err(Exception):
    pass


def tri(s, where, errs, lang):
    """'de || uk || ru' → dict; проверяет буквы"""
    p = [x.strip() for x in s.split(" || ")]
    if len(p) != 3 or not all(p):
        errs.append(f"{where}: нужно «{lang} || uk || ru»: {s[:80]}"); p = (p + ["", "", ""])[:3]
    de, uk, ru = p
    if CYR.search(re.sub(r"\{[^}]*\}", "", de)): errs.append(f"{where}: кириллица в {lang}: {de[:60]}")
    if UKX.search(uk): errs.append(f"{where}: русские буквы в uk: {uk[:60]}")
    if RUX.search(ru): errs.append(f"{where}: украинские буквы в ru: {ru[:60]}")
    return {"de": de, "uk": uk, "ru": ru}


def marks(de, keys, where, errs, task):
    """[форма] / [форма=слово] → чистый текст + метки [нач, кон, ключ]"""
    out, w, pos = "", [], 0
    for m in re.finditer(r"\[([^\]=]+)(?:=([^\]]+))?\]", de):
        out += de[pos:m.start()]
        form, lemma = m.group(1).strip(), (m.group(2) or m.group(1)).strip()
        k = norm(lemma)
        if k not in keys: errs.append(f"{where}: слова «{lemma}» нет в теме и в прежних темах")
        w.append([len(out), len(out) + len(form), k])
        out += form; pos = m.end()
    out += de[pos:]
    if "[" in out or "]" in out: errs.append(f"{where}: незакрытая [ ]")
    if task and not w: errs.append(f"{where}: в задании нет [слова]")
    return out, w


def parse(path, lang, topic, keys):
    errs, sc, order = [], {}, []
    head = {"hero": [], "cast": [], "recap": None}
    cur = None
    lines = open(path, encoding="utf-8").read().split("\n")
    i = 0
    while i < len(lines):
        raw = lines[i]; no = i + 1; i += 1
        ln = re.sub(r"\s+#\s.*$", "", raw.rstrip()) if not raw.lstrip().startswith("#") else ""
        if not ln.strip(): continue
        where = f"{os.path.basename(path)}:{no}"
        s = ln.strip()
        if s.startswith("@ ") and cur is None and "id" not in head:
            m = re.match(r"@ (\d+)\s*\|\s*(.+)", s)
            if not m: errs.append(f"{where}: шапка «@ N | название»"); continue
            head["id"], head["name"] = int(m.group(1)), m.group(2).strip(); continue
        if s.startswith("HERO:"): head["hero"] = s[5:].split(); continue
        if s.startswith("CAST:"): head["cast"] = s[5:].split(); continue
        if s.startswith("RECAP:"): head["recap"] = tri(s[6:].strip(), where, errs, lang); continue
        if s.startswith("= "):
            cur = s[2:].strip()
            if cur in sc: errs.append(f"{where}: сцена «{cur}» уже есть")
            sc[cur] = []; order.append(cur); continue
        if cur is None: errs.append(f"{where}: строка до первой сцены: {s[:50]}"); continue
        node = None
        cond = None
        m = re.match(r"\[(!?[a-z0-9_]+)\]\s+(.*)", s)
        if m: cond, s = m.group(1), m.group(2)
        if s.startswith("-> "):
            parts = s[3:].split()
            node = {"t": "go", "to": parts[0]}
            fl = parts[1:]
            if any(f[0] not in "+-" for f in fl): errs.append(f"{where}: «-> сцена +флаг -флаг»")
            if [f for f in fl if f[0] == "+"]: node["set"] = [f[1:] for f in fl if f[0] == "+"]
            if [f for f in fl if f[0] == "-"]: node["unset"] = [f[1:] for f in fl if f[0] == "-"]
        elif s.startswith("@pic "):
            node = {"t": "pic", "src": s[5:].strip()}
        elif s.startswith("@review "):
            m = re.match(r"@review (\d+) (\d+)\s*\|\|\s*(.+?)\s*\|\|\s*(.+)$", s)
            if not m: errs.append(f"{where}: @review N K || uk || ru"); continue
            node = {"t": "rev", "topic": int(m.group(1)), "n": int(m.group(2)), "uk": m.group(3), "ru": m.group(4)}
            if node["topic"] >= topic: errs.append(f"{where}: @review — только прежние темы")
        elif s.startswith("@end "):
            m = re.match(r"@end (\w+)\s*\|\|\s*(.+?)\s*\|\|\s*(.+)$", s)
            if not m or m.group(1) not in ENDS: errs.append(f"{where}: @end good|bad|funny|mystery || uk || ru"); continue
            node = {"t": "end", "kind": m.group(1), "uk": m.group(2), "ru": m.group(3), "next": []}
            while i < len(lines) and lines[i].strip().startswith("@next "):
                m2 = re.match(r"@next (\d+)\s*\|\|\s*(.+?)\s*\|\|\s*(.+)$", lines[i].strip())
                if m2: node["next"].append({"id": int(m2.group(1)), "uk": m2.group(2), "ru": m2.group(3)})
                else: errs.append(f"{os.path.basename(path)}:{i+1}: @next M || uk || ru")
                i += 1
        elif s.startswith("? "):
            q = tri(s[2:], where, errs, lang); opts = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                o = lines[i].strip()[2:]; w2 = f"{os.path.basename(path)}:{i+1}"; i += 1
                oc = None
                m2 = re.match(r"\[(!?[a-z0-9_]+)\]\s*(.*)", o)
                if m2: oc, o = m2.group(1), m2.group(2)
                m2 = re.match(r"(.+?)\s*->\s*([A-Za-z0-9_]+)((?:\s+[+-][a-z0-9_]+)*)\s*$", o)
                if not m2: errs.append(f"{w2}: вариант «текст || uk || ru -> сцена [+флаг]»"); continue
                t3 = tri(m2.group(1), w2, errs, lang)
                fl = m2.group(3).split()
                opt = dict(t3, go=m2.group(2), set=[f[1:] for f in fl if f[0] == "+"], unset=[f[1:] for f in fl if f[0] == "-"])
                if oc: opt["if"] = oc
                opts.append(opt)
            if not 2 <= len(opts) <= 4: errs.append(f"{where}: у выбора 2–4 варианта")
            node = {"t": "c", "q": q, "opts": opts}
        else:
            task = s.startswith("* ")
            if task: s = s[2:].strip()
            alt = []
            if " ## " in s: s, a = s.split(" ## ", 1); alt = [x.strip() for x in a.split(",") if x.strip()]
            who = None
            if s.startswith("> "): s = s[2:]
            else:
                m = re.match(r"([a-z]+):\s*(.+)", s)
                if not m: errs.append(f"{where}: непонятная строка: {s[:60]}"); continue
                who, s = m.group(1), m.group(2)
                if who not in FAMILY and who != "ich" and who not in head["cast"]:
                    errs.append(f"{where}: «{who}» нет в CAST")
            t3 = tri(s, where, errs, lang)
            de, w = marks(t3["de"], keys, where, errs, task)
            node = {"t": "n", "de": de, "uk": t3["uk"], "ru": t3["ru"]}
            if who: node["who"] = who
            if w: node["w"] = w
            if task: node["task"] = 1
            if alt: node["alt"] = alt
        if cond: node["if"] = cond
        sc[cur].append(node)
    return head, sc, order, errs


def walk(sc, order, errs, fname):
    """Проверка переходов и путей: возвращает список множеств слов-заданий по путям (без условных строк)."""
    for name in order:
        for n in sc[name]:
            tos = [n["to"]] if n["t"] == "go" else [o["go"] for o in n.get("opts", [])] if n["t"] == "c" else []
            for to in tos:
                if to not in sc: errs.append(f"{fname}: переход в несуществующую сцену «{to}» (из «{name}»)")
    paths, seen_sc = [], set()

    def run(name, got, depth, stack):
        if len(paths) > 3000 or depth > 60: return
        if name in stack: return
        seen_sc.add(name); got = set(got)
        for n in sc.get(name, []):
            if n["t"] == "n" and n.get("task") and not n.get("if") and n.get("w"):
                got.add(n["w"][0][2])                     # движок спрашивает первое [слово] строки
            if n["t"] == "end": paths.append(got); return
            if n["t"] == "go": return run(n["to"], got, depth + 1, stack | {name})
            if n["t"] == "c":
                for o in n["opts"]: run(o["go"], got, depth + 1, stack | {name})
                return
        # сцена кончилась без перехода — дальше по порядку файла
        idx = order.index(name)
        if idx + 1 < len(order): return run(order[idx + 1], got, depth + 1, stack | {name})
        errs.append(f"{fname}: сцена «{name}» обрывается без @end")
    if order: run(order[0], set(), 0, frozenset())
    for name in order:
        if name not in seen_sc: errs.append(f"{fname}: сцена «{name}» недостижима")
    return paths


def main():
    args = [a for a in sys.argv[1:]]
    lang = args.pop(0) if args and args[0] in ("de", "en") else "de"
    check = "--check" in args; args = [a for a in args if a != "--check"]
    want = {int(a) for a in args}
    data = os.path.join(ROOT, "words", "data" if lang == "de" else "data_en")
    src = os.path.join(ROOT, "words", "src", "story", lang)
    out = os.path.join(ROOT, "words", "data", "story", lang)
    os.makedirs(out, exist_ok=True)
    gidx = json.load(open(os.path.join(data, "index.json"), encoding="utf-8"))
    gidx = gidx.get("words", gidx) if isinstance(gidx, dict) else {}
    total_err = 0; built = []
    for path in sorted(glob.glob(os.path.join(src, "T*.txt"))):
        tid = int(re.search(r"T(\d+)", path).group(1))
        if want and tid not in want: continue
        tp = os.path.join(data, "topics", f"T{tid:03d}.json")
        t = json.load(open(tp, encoding="utf-8"))
        own = {w["k"] for w in t["words"]}
        keys = own | {k for k, v in gidx.items() if isinstance(v, int) and v <= tid}
        head, sc, order, errs = parse(path, lang, tid, keys)
        fn = os.path.basename(path)
        if head.get("id") != tid: errs.append(f"{fn}: номер в шапке ≠ номеру файла")
        if not head["hero"] or any(h not in FAMILY for h in head["hero"]): errs.append(f"{fn}: HERO — ключи семьи: {' '.join(sorted(FAMILY))}")
        if not head["recap"] and tid > 1: errs.append(f"{fn}: нет RECAP")
        paths = walk(sc, order, errs, fn)
        core = [t["words"][i]["k"] for i in t["sets"]["course"]["core"]]
        chest = [t["words"][i]["k"] for i in t["sets"]["course"]["chest"]]
        if not paths: errs.append(f"{fn}: нет ни одного пути до @end")
        for p in paths:
            miss = [k for k in core if k not in p]
            if miss: errs.append(f"{fn}: на одном из путей нет заданий на слова ядра: {', '.join(miss)}"); break
        allw = {w[2] for name in order for n in sc[name] for w in n.get("w", [])}
        miss = [k for k in chest if k not in allw]
        warn = [f"{fn}: слова сундука не встретились: {', '.join(miss)}"] if miss else []
        for e in errs: print("ОШИБКА:", e)
        for e in warn: print("внимание:", e)
        total_err += len(errs)
        tasks = sum(1 for name in order for n in sc[name] if n.get("task"))
        print(f"T{tid:03d}: сцен {len(order)}, путей {len(paths)}, заданий {tasks}, ошибок {len(errs)}")
        if errs or check: continue
        J = {"id": tid, "name": head["name"], "niveau": t["niveau"], "stufe": t["stufe"], "hero": head["hero"], "cast": head["cast"],
             "recap": head["recap"], "start": order[0], "sc": sc, "core": core}
        json.dump(J, open(os.path.join(out, f"T{tid:03d}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        built.append(tid)
    if not check:
        ids = sorted(int(re.search(r"T(\d+)", f).group(1)) for f in glob.glob(os.path.join(out, "T*.json")))
        json.dump({"ids": ids}, open(os.path.join(out, "index.json"), "w"), separators=(",", ":"))
    print(f"собрано: {len(built)} · ошибок: {total_err}")
    sys.exit(1 if total_err else 0)


if __name__ == "__main__":
    main()
