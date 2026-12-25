#!/usr/bin/env python3
"""📊 Урок по размеру ученика (25.12.2026, решение преподавателя): каждый урок — своя тема, упражнения из урока в урок НЕ переносятся.
Сделанное считается только по ответам ученика, а не по минутам; следующий урок получает столько упражнений, сколько этот ученик успевает.

  python3 tools/student_load.py done --kern ~/mnt/kern [--course de] [--slug de84_U8] [--day 2026-12-25] [--json load.json]
     по каждому уроку журнала: сделано / начато / не сделано — по частям. Все сеансы урока (обрыв связи, продолжение в другой день) склеены.
  python3 tools/student_load.py size --kern ~/mnt/kern --slug de84_U8_A2_2026-12-25 [--chain "<адрес>;<адрес>;…"]
     строки «✅ Сделано» и «📊 Объём» для документа «Следующий урок»: сколько упражнений дать в следующем уроке и какие.
     Прошлые уроки ученика скрипт ищет сам (номер и тема раньше, уровень тот же) и печатает: сверить с разделом ученика; неверно — --chain (от старого к новому).

Сколько: столько упражнений, сколько ученик обычно делает (середина последних трёх уроков); прошлый урок сделан целиком — на одно больше;
до говорения не дошли (меньше 3 упражнений) — меньшее из трёх чисел. От 9 до 18. Три части поровну, лишнее — говорению, потом грамматике.
Какие: в каждой группе — вид, которого у этого ученика не было дольше всего. Папка журналов только читается."""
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


FIX = {1: ["1.1", "1.3"], 2: [], 3: []}                                     # без них урок не складывается: слова темы и Текст; 📌 правило — всегда, не считается
GRP = {1: [["1.5", "1.6", "1.10"], ["1.2", "1.9"], ["1.11", "1.7", "П"]],
       2: [["2.1", "2.0"], ["2.5", "2.3", "2.4"], ["2.8", "2.6"], ["2.13", "2.12"]],
       3: [["3.1", "3.2"], ["3.6", "3.7", "3.9", "3.10", "3.8", "3.11"], ["3.3", "3.4", "3.15"], ["3.5"]]}
# Starter: Текста 1.3 нет, поэтому нет и 1.2, 1.6, 1.11, 3.8 (навыки Starter, правка 19.12); 1.8 с 26.12 нет ни в одном курсе
FIX_S = {1: ["1.1"], 2: [], 3: []}
GRP_S = {1: [["1.5", "1.10"], ["1.9"], ["1.7", "П"]], 2: [["2.1", "2.0"], ["2.5", "2.4"], ["2.8", "2.6"], ["2.13", "2.12"]],
         3: [["3.1", "3.2"], ["3.6", "3.7", "3.9", "3.10", "3.11"], ["3.3", "3.4", "3.15"], ["3.5"]]}
TIT = {1: "Лексика", 2: "Грамматика", 3: "Говорение"}
SLUG = re.compile(r"([a-z]+)(\d+)_U(\d+)_(A1|A2|B1|B2|C1|Starter)_(\d{4}-\d\d-\d\d)")
ORD = lambda n: [0, 0] if n == "П" else [int(z) for z in n.split(".")]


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


def plan(L, C):
    H = [nums(L[s]) for s in C[-3:]]; T = [len(h["done"]) for h in H]; last = H[-1]; n3 = sum(n[0] == "3" for n in last["done"]); S = sorted(T)
    md = S[len(S) // 2] if len(S) % 2 else (S[len(S) // 2 - 1] + S[len(S) // 2]) // 2
    full = n3 and not last["part"] and not last["no"]
    N = max(9, min(18, md + 1 if full else S[0] if n3 < 3 else md))
    K = {1: N // 3, 2: N // 3 + (N % 3 == 2), 3: N // 3 + (N % 3 > 0)}; ago = lambda n: next((i for i, h in enumerate(reversed(H)) if n in h["done"]), 9); P = {}
    F, G = (FIX_S, GRP_S) if "_Starter_" in C[-1] else (FIX, GRP)
    for p in (1, 2, 3):
        t = list(F[p])
        while len(t) < K[p]:
            f = False
            for g in G[p]:
                c = [n for n in g if n not in t]
                if c and len(t) < K[p]: t.append(max(c, key=lambda n: (ago(n), -g.index(n)))); f = True
            if not f: break
        P[p] = sorted(t, key=ORD)
    return N, K, P


def usual(s):
    """обычные три части с номерами 1.1…3.15; у DTZ, Goethe, ЕПД, MSA, RSA, Interview номера свои — им только количество"""
    m = SLUG.match(s); return bool(m and m[1] in ("de", "en", "be") and int(m[2]) < 900)


def lines(L, C):
    N, K, P = plan(L, C); u = lambda s: SLUG.match(s)[3] if SLUG.match(s) else s; D = [nums(L[s])["done"] for s in C[-3:]]
    a = "; ".join(f"у{u(s)} — {len(d)}: " + " ".join(d) + ("" if L[s]["speech"] else " (речь не записана)") for s, d in zip(C[-3:], D))
    return f"- **✅ Сделано (по ответам):** {a}", f"- **📊 Объём:** {N} упражнений и 📌 правило · " + " · ".join(f"{TIT[p]} {K[p]}" + (": " + " ".join(P[p]) if usual(C[-1]) else "") for p in (1, 2, 3))


def size(x):
    L = read(x.kern); sl = next((s for s in sorted(L) if s.startswith(x.slug)), None) if x.slug else None
    C = [s for s in x.chain.split(";") if s in L] if x.chain else chain(L, sl) if sl else []
    if not C: sys.exit("в журнале такого урока нет: 12 упражнений, по 4 в части")
    print("по урокам: " + "; ".join(C[-3:])); [print(z) for z in lines(L, C)]


if __name__ == "__main__":
    a = argparse.ArgumentParser(); s = a.add_subparsers(dest="c", required=True)
    q = s.add_parser("done"); [q.add_argument(k, default="") for k in ("--course", "--slug", "--day", "--json")]; q.add_argument("--kern", required=True)
    q = s.add_parser("size"); q.add_argument("--kern", required=True); q.add_argument("--slug", default=""); q.add_argument("--chain", default="")
    x = a.parse_args(); globals()[x.c](x)
