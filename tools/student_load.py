#!/usr/bin/env python3
"""✅ Что ученик сделал на уроках — по ответам, а не по минутам (25.12.2026, решение преподавателя).
Упражнения из урока в урок не переносятся. ЧИСЛО И СОСТАВ УПРАЖНЕНИЙ УРОКА ЭТОТ СКРИПТ НЕ МЕНЯЕТ: урок полный, по навыку урока;
лишнее преподаватель убирает сам по ходу (решение 25.12, 19:50; прежний расчёт объёма «📊» отменён).

  python3 tools/student_load.py done --kern ~/mnt/kern [--course de] [--slug de84_U8] [--day 2026-12-25] [--json load.json]
     по каждому уроку журнала: сделано / начато / не сделано — по частям. Все сеансы урока (обрыв связи, продолжение в другой день) склеены.
  python3 tools/student_load.py vary --kern ~/mnt/kern --slug de84_U8_A2_2026-12-25 [--chain "<адрес>;<адрес>;…"]
     строки «✅ Сделано» и «🔄 Для разнообразия» для документа «Следующий урок». 🔄 — иногда одна-две замены «одно на одно» в местах, где навык
     и так ставит одно упражнение из нескольких, если оно было два урока подряд. Прошлые уроки ученика скрипт ищет сам и печатает:
     сверить с разделом ученика; неверно — --chain (от старого к новому). Папка журналов только читается."""
import argparse, collections, glob, json, os, re, sys
ANS = {"ok", "bad", "fill", "part", "near", "seen"}


def jl(p):
    try:
        for l in open(p, encoding="utf-8"):
            try: yield json.loads(l)
            except Exception: pass
    except OSError: return


def read(kern):
    """урок → упражнение → пункты, ответы; журнал читается напрямую, без отчёта lessons.py: в нём ответы после переподключения терялись"""
    L = {}
    def les(pg):
        sl, _, fn = (pg or "").partition("/"); return (sl, int(fn[4])) if re.match(r"part\d\.html$", fn) and "_" in sl else (None, 0)
    def ex(sl, n): return L.setdefault(sl, {"days": set(), "ex": {}, "speech": False})["ex"].setdefault(str(n), {"n": 0, "scr": 0, "ck": -1, "A": set(), "name": "", "p": 0, "oral": False, "say": 0})
    for f in sorted(glob.glob(os.path.join(kern, "data", "*", "*.jrnl"))):
        day = f.split(os.sep)[-2]
        for e in jl(f):
            sl, p = les(e.get("page"))
            if not sl: continue
            if e.get("ev") == "outline":
                for q in e["ex"]:
                    if q.get("kind") == "memo": continue
                    x = ex(sl, q["num"]); x["n"] = max(x["n"], q.get("n") or 0); x["name"] = q.get("name") or x["name"]; x["p"] = p; x["oral"] = bool(q.get("oral"))
            elif e.get("ev") == "view" and e.get("kind") != "memo":
                x = ex(sl, e["ex"]); x["scr"] = max(x["scr"], e.get("n") or 0); x["ck"] = max(x["ck"], e.get("ck") or 0); x["name"] = x["name"] or e.get("name", ""); x["p"] = p; L[sl]["days"].add(day)
            elif e.get("ev") == "ans" and e.get("st") in ANS: ex(sl, e["ex"])["A"].add(e.get("i"))
    for f in glob.glob(os.path.join(kern, "data", "*", "*.pend")) + glob.glob(os.path.join(kern, "data", "*", "*.jsonl")):
        for r in jl(f):
            c = r.get("ctx") or {}; sl, p = les(c.get("page"))
            if sl in L and not r.get("rec") and float(r.get("dur") or 0) >= 1.5:
                L[sl]["speech"] = True; n = str(c.get("ex") or "")
                if n in L[sl]["ex"]: L[sl]["ex"][n]["say"] += 1
    return L


def state(x):
    """сделано — ответ в 60 % пунктов. Соединить пары и коллаж сайт в журнал ответов не пишет: сделано — дошли до последнего набора.
    Говорение — пункты, где ученик ответил, либо не меньше 4 его фраз (длиннее 1,5 с) в этом упражнении."""
    need = max(x["n"], x["scr"]) or 3; a = len(x["A"])
    if a >= .6 * need: return "done"
    if x["oral"]: return "done" if x["say"] >= 4 else "part" if a or x["say"] >= 2 else "no"
    if a: return "part"
    if x["n"] == 0 and x["scr"] >= 2 and x["ck"] >= x["scr"] - 1: return "done"
    return "part" if x["ck"] > 0 else "no"


def part(n, p): return int(n[0]) if n[:1] in ("1", "2", "3") else 1 if n == "П" else p


def nums(d): return {k: [n for n, e in d["ex"].items() if state(e) == k] for k in ("done", "part", "no")}


def done(x):
    L = read(x.kern); out = []
    for sl, d in sorted(L.items(), key=lambda q: (max(q[1]["days"] or {""}), q[0])):
        if x.course and re.match(r"[a-z]*", sl).group(0) not in x.course.split(","): continue
        if x.slug and x.slug not in sl or x.day and x.day not in d["days"]: continue
        R = {"done": [], "part": [], "no": []}
        for n, e in d["ex"].items(): R[state(e)].append([n, e["name"], part(n, e["p"])])
        if len(R["done"]) + len(R["part"]) < 3: continue                                   # проверочный заход
        c = collections.Counter(q[2] for q in R["done"]); al = collections.Counter(q[2] for v in R.values() for q in v)
        out.append({"slug": sl, "days": sorted(d["days"]), "speech": d["speech"], "by": [c[1], c[2], c[3]], "of": [al[1], al[2], al[3]], **R})
    if x.json: json.dump(out, open(x.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for o in out:
        l = lambda k: " ".join(q[0] for q in o[k])
        print(f"{o['days'][-1] if o['days'] else '?'} {o['slug']}: Л {o['by'][0]}/{o['of'][0]} · Г {o['by'][1]}/{o['of'][1]} · Р {o['by'][2]}/{o['of'][2]}" + ("" if o["speech"] else " · речь не записана") + f" · сделано: {l('done')}" + (f" · начато: {l('part')}" if o["part"] else ""))


# места урока, где навык и так ставит ОДНО упражнение из нескольких: только здесь возможна замена «одно на одно»
SLOT = [("диалог", ["3.1", "3.2"]), ("свободная речь", ["3.6", "3.7", "3.9", "3.10", "3.11", "3.8"]), ("порядок слов / ответ", ["2.3", "2.4"])]
SLUG = re.compile(r"([a-z]+)(\d+)_U(\d+)_(A1|A2|B1|B2|C1|Starter)_(\d{4}-\d\d-\d\d)")


def chain(L, sl):
    out = [sl]
    while len(out) < 3:
        m = SLUG.match(out[0]); c = []
        if not m: break
        for q in L:
            w = SLUG.match(q)
            if not w or w.group(1, 4) != m.group(1, 4) or w[5] >= m[5]: continue
            du, dt = int(m[3]) - int(w[3]), int(m[2]) - int(w[2])
            if 0 < du <= 2 and 0 < dt <= 5: c.append((du, dt != du, q))        # номер и тема идут в ногу — это он
        c.sort()
        if not c or len(c) > 1 and c[0][:2] == c[1][:2]: break
        out.insert(0, c[0][2])
    return out


def usual(s):
    """обычные три части с номерами 1.1…3.15; у DTZ, Goethe, ЕПД, MSA, RSA, Interview номера свои"""
    m = SLUG.match(s); return bool(m and m[1] in ("de", "en", "be") and int(m[2]) < 900)


def swaps(L, C):
    """замены «одно на одно»: упражнение этого места было и в прошлом, и в позапрошлом уроке → то, которого не было дольше всего; не больше двух"""
    if len(C) < 2 or not usual(C[-1]): return []
    G = [set(L[s]["ex"]) for s in C[-3:]][::-1]; st = "_Starter_" in C[-1]; out = []
    for name, V in SLOT:
        V = [n for n in V if not (st and n in ("3.8", "2.3"))]; two = [n for n in V if n in G[0] and n in G[1]]
        if len(V) < 2 or not two or all(n in G[0] for n in V): continue
        ago = lambda n: next((i for i, g in enumerate(G) if n in g), 9)
        out.append(f"{name}: {max(V, key=lambda n: (ago(n), -V.index(n)))} вместо {two[0]}")
    return out[:2]


def lines(L, C):
    u = lambda s: SLUG.match(s)[3] if SLUG.match(s) else s; W = swaps(L, C)
    a = "; ".join(f"у{u(s)} — {len(d)}: " + " ".join(d) + ("" if L[s]["speech"] else " (речь не записана)") for s, d in ((s, nums(L[s])["done"]) for s in C[-3:]))
    return f"- **✅ Сделано (по ответам):** {a}", "- **🔄 Для разнообразия:** " + ("; ".join(W) if W else "замен нет")


def vary(x):
    L = read(x.kern); sl = next((s for s in sorted(L) if s.startswith(x.slug)), None) if x.slug else None
    C = [s for s in x.chain.split(";") if s in L] if x.chain else chain(L, sl) if sl else []
    if not C: sys.exit("в журнале такого урока нет: ✅ журнала нет · 🔄 замен нет")
    print("по урокам: " + "; ".join(C[-3:])); [print(z) for z in lines(L, C)]


if __name__ == "__main__":
    a = argparse.ArgumentParser(); s = a.add_subparsers(dest="c", required=True)
    q = s.add_parser("done"); [q.add_argument(k, default="") for k in ("--course", "--slug", "--day", "--json")]; q.add_argument("--kern", required=True)
    q = s.add_parser("vary"); q.add_argument("--kern", required=True); q.add_argument("--slug", default=""); q.add_argument("--chain", default="")
    x = a.parse_args(); globals()[x.c](x)
