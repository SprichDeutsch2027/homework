#!/usr/bin/env python3
# Проверка выходного файла разбора: python3 validate.py out/<имя>.json  → OK или список ошибок
import json, re, sys, os
p = sys.argv[1]; name = os.path.basename(p)
inp = json.load(open(os.path.join(os.path.dirname(p), "..", "in", name)))
G = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gram_ids.json")))[inp["tl"]]
try: out = json.load(open(p))
except Exception as e: print("JSON не читается:", e); sys.exit(1)
E = []
ids = [x["id"] for x in inp["items"]]
if not isinstance(out, list): print("ожидается массив"); sys.exit(1)
got = [o.get("id") for o in out]
if got != ids: E.append(f"id не совпадают с входом (нет: {[i for i in ids if i not in got][:8]}, лишние: {[i for i in got if i not in ids][:8]}, или порядок)")
RU_BAD, UK_BAD = re.compile(r"[іїєґІЇЄҐ]"), re.compile(r"[ыэъёЫЭЪЁ]")
ROLES = set("KWSVEOTCMLNBXP")
def join(ch):
    s = ""
    for c in ch:
        t = c["t"]
        if not s: s = t
        elif c["r"] == "P" and re.match(r"^[.,!?;:…»“”\")]", t): s += t
        elif s.endswith(("„", "«", "(", "\"")) and s.count("\"") % 2 == 1: s += t
        else: s += " " + t
    return s
def nz(s): return re.sub(r"\s+", " ", s.replace(" ,", ",").replace(" .", ".").replace(" ?", "?").replace(" !", "!")).strip()
for o, src in zip(out, inp["items"]):
    i = o.get("id")
    if o.get("s") != src["s"]: E.append(f"{i}: s изменено"); continue
    if "skip" in o:
        if o["skip"] not in ("frag", "err"): E.append(f"{i}: skip — frag или err")
        continue
    for k in ("lv", "tr", "ch", "why", "var", "gr", "ex"):
        if k not in o: E.append(f"{i}: нет поля {k}")
    if any(k not in o for k in ("lv", "tr", "ch", "why", "var", "gr", "ex")): continue
    if o["lv"] not in ("A1", "A2", "B1", "B2", "C1"): E.append(f"{i}: lv")
    def lang(d, where):
        if not isinstance(d, dict) or not d.get("ru") or not d.get("uk"): E.append(f"{i}: {where}: нужны ru и uk"); return
        rr = d["ru"] if isinstance(d["ru"], str) else " ".join(d["ru"]); uu = d["uk"] if isinstance(d["uk"], str) else " ".join(d["uk"])
        if RU_BAD.search(rr): E.append(f"{i}: {where}: украинские буквы в ru")
        if UK_BAD.search(uu): E.append(f"{i}: {where}: русские буквы в uk")
    lang(o["tr"], "tr")
    ch = o["ch"]
    if not isinstance(ch, list) or not ch or any(not isinstance(c, dict) or "t" not in c or c.get("r") not in ROLES for c in ch): E.append(f"{i}: ch — блоки {{t, r}} с ролью из KWSVEOTCMLNBXP")
    else:
        if nz(join(ch)) != nz(src["s"]) and nz(" ".join(c["t"] for c in ch)) != nz(src["s"]): E.append(f"{i}: блоки ch не складываются в предложение: «{join(ch)}»")
        if sum(1 for c in ch if c["r"] != "P") > 12: E.append(f"{i}: слишком много блоков")
        if not any(c["r"] == "V" for c in ch) and not any(c["r"] == "E" for c in ch): E.append(f"{i}: нет глагола V")
    w = o["why"]
    if not isinstance(w, dict) or not isinstance(w.get("ru"), list) or not isinstance(w.get("uk"), list) or not 2 <= len(w["ru"]) <= 4 or len(w["ru"]) != len(w["uk"]): E.append(f"{i}: why — 2–4 пункта ru и столько же uk")
    else: lang(w, "why")
    v = o["var"]
    if not isinstance(v, list) or not 2 <= len(v) <= 3: E.append(f"{i}: var — 2–3 варианта")
    else:
        for x in v:
            if x.get("k") not in ("simple", "complex", "other") or not x.get("s"): E.append(f"{i}: var — k simple/complex/other и s")
            lang(x, "var")
    if not isinstance(o["gr"], list) or not 1 <= len(o["gr"]) <= 4 or any(g not in G for g in o["gr"]): E.append(f"{i}: gr — 1–4 id из списка ({[g for g in o['gr'] if g not in G]})")
    ex = o["ex"]
    if not isinstance(ex, list) or not 3 <= len(ex) <= 4: E.append(f"{i}: ex — 3–4 упражнения"); continue
    ts = [x.get("t") for x in ex]
    if "order" not in ts or not ({"gap", "pick"} & set(ts)): E.append(f"{i}: ex — нужен order и gap/pick")
    for x in ex:
        t = x.get("t")
        if t == "gap":
            if "___" not in x.get("q", "") or not x.get("a"): E.append(f"{i}: gap — q с ___ и a")
            if x.get("q", "").count("___") == 2 and "…" not in x.get("a", ""): E.append(f"{i}: gap — два пропуска → ответ «часть … часть»")
        elif t == "pick":
            if "___" not in x.get("q", "") or not isinstance(x.get("o"), list) or len(x["o"]) != 3 or x.get("a") not in (0, 1, 2) or len(set(x["o"])) != 3: E.append(f"{i}: pick — q с ___, 3 разных варианта o, a 0–2")
        elif t == "order":
            ws, a = x.get("w"), x.get("a", "")
            if not isinstance(ws, list) or not 3 <= len(ws) <= 8: E.append(f"{i}: order — 3–8 блоков w")
            else:
                if sorted(re.findall(r"[\wÄÖÜäöüß'’-]+", " ".join(ws).lower())) != sorted(re.findall(r"[\wÄÖÜäöüß'’-]+", a.lower())): E.append(f"{i}: order — блоки w не совпадают со словами a")
                if nz(" ".join(ws)).lower().rstrip(".!?") == nz(a).lower().rstrip(".!?"): E.append(f"{i}: order — w уже в правильном порядке, перемешай")
        else: E.append(f"{i}: ex.t — gap / pick / order")
        lang(x, f"ex[{t}]")
if E: print("\n".join(E[:60]) + (f"\n… ещё {len(E) - 60}" if len(E) > 60 else "")); sys.exit(1)
print("OK", len(out))
