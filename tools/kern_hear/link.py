#!/usr/bin/env python3
"""Sprich-Kern · что осталось в памяти (24.12.2026, цели преподавателя: «насколько полезно ученику это упражнение» и «какие игры работают лучше»).

1) Урок → домашка. Для каждого слова домашнего теста смотрит, в каких упражнениях этого урока оно было и дошли ли до них, и считает по номерам
   упражнений: из скольких слов сколько ученик потом вспомнил. Сравнение — «база»: слова того же урока, до упражнений с которыми не дошли.
   Раздел 1.2 теста — слова, которых в уроке нет: в базу не идут, своя строка (25.12: первый прогон считал базой именно их). Вписано, но не нажато
   «Проверить» («не проверено») — сверяется с ключом теста; раздел без единого ответа не считается.
   Грамматика — вся Часть 2 вместе: пункты теста на ключевую тему (2.1) и на сопутствующую (2.2).
2) Игры тренажёра. По журналу игр (glog.js): какие игры были у слова в одном занятии и вспомнил ли ученик слово при следующей встрече через день и позже;
   где выходят, что выбирают сами, что пропускают, сколько секунд.

  python3 tools/link.py <папка kern> --site <копия сайта: lessons.json, lessons/, страницы тестов>
Вход: reports/<день>/lessons.json (tools/lessons.py) · cloud/results.jsonl и cloud/acc/*.json (их раз в ночь приносит hear.py из Code.gs v26).
Пишет: kb/link.json, kb/games.json и kb/ПАМЯТЬ.md. Только стандартная библиотека; ничего не отправляет.
Осторожно с выводами: MIN — меньше стольких слов строка идёт с пометкой «мало данных». Связь — не доказательство: лёгкие слова чаще стоят в лёгких упражнениях.
"""
import base64, collections, glob, html, json, os, re, sys
MIN = 30
STOP = {"der", "die", "das", "den", "dem", "des", "ein", "eine", "einen", "einem", "einer", "sich", "to", "the", "a", "an", "etwas", "jemanden", "jemandem", "someone", "something", "be"}

def jl(p):
    out = []
    try:
        for ln in open(p, encoding="utf-8"):
            try: out.append(json.loads(ln))
            except ValueError: pass
    except OSError: pass
    return out
def jload(p, d=None):
    try: return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError): return d

# ---------- тексты ----------
def words(s): return re.findall(r"[a-zäöüß]+", str(s).lower())
def core(tag):
    """значимые слова: «der Weihnachtsstress» → [weihnachtsstress]; «ins neue Jahr rutschen» → [neue, jahr, rutschen]"""
    return [w for w in words(tag) if w not in STOP and len(w) > 2] or words(tag)
def stem(w):
    if len(w) > 5: w = re.sub(r"(en|er|es|em|e|n|s|t|st|te|ten)$", "", w)
    return w[:max(4, len(w))]
def has(text_words, tag):
    """есть ли слово или выражение в тексте упражнения — по началу слова (формы: rutschen → rutscht); выражение — ≥ 2/3 его слов"""
    c = core(tag)
    if not c: return False
    n = sum(any(t.startswith(stem(w)) or (len(w) > 6 and re.sub(r"^ge", "", t).startswith(stem(w))) for t in text_words) for w in c)
    return n == len(c) if len(c) < 3 else n / len(c) >= .66

def lesson_text(site, slug):
    """упражнение → слова его текста (Части 1–3)"""
    out = {}
    for p in sorted(glob.glob(os.path.join(site, "lessons", slug, "part*.html"))):
        t = open(p, encoding="utf-8", errors="ignore").read()
        t = re.sub(r"data:[a-z]+/[^\"')\s]{40,}", "", t); t = re.sub(r"<(script|style)\b.*?</\1>", " ", t, flags=re.S)
        heads = list(re.finditer(r'<span class="num">\s*([^<]{1,6}?)\s*</span>', t))
        for i, m in enumerate(heads):
            seg = t[m.end():heads[i + 1].start() if i + 1 < len(heads) else len(t)]
            seg = re.sub(r'\bdata-(?!steps|w|say|a)[\w-]+="[^"]*"', " ", seg)
            out.setdefault(m.group(1), set()).update(words(html.unescape(re.sub(r"<[^>]+>", " ", seg.replace("data-steps=\"", ">").replace("alt=\"", ">")))))
    return out

# ---------- тест домашнего ----------
_T = {}
def key(x, k):
    """ключ пункта «впиши слово» — список верных ответов; у выбора из вариантов — []"""
    try:
        b, k = base64.b64decode(x.get("a", "")), k.encode(); v = json.loads(bytes(c ^ k[i % len(k)] for i, c in enumerate(b)).decode()); return [norm(z) for z in v] if isinstance(v, list) else []
    except (ValueError, TypeError, ZeroDivisionError, AttributeError): return []
def norm(s): return re.sub(r"[.!?]$", "", re.sub(r"\s+", " ", str(s).strip())).lower()
def test_page(site, fn):
    """страница теста std → {id, head, sec: {название раздела: (ключ, [метка пункта, …])}}; другие семейства — только id"""
    if fn in _T: return _T[fn]
    r = None
    try:
        t = open(os.path.join(site, fn), encoding="utf-8", errors="ignore").read(); i = t.rfind("const C={"); d = json.JSONDecoder()
        if i >= 0:
            C, n = d.raw_decode(t[i + 8:]); r = {"id": C.get("id", ""), "head": C.get("head", ""), "sec": {}}
            m = re.match(r"\s*,\s*D\s*=\s*", t[i + 8 + n:])
            if m:
                D, _ = d.raw_decode(t[i + 8 + n + m.end():])
                for k in ("v1", "v2", "g1", "g2", "au"):
                    if k in D and k in C.get("titles", {}): r["sec"][C["titles"][k]] = (k, [str(x.get("tag", "")) for x in D[k]], [key(x, C.get("k", "")) for x in D[k]])
    except (OSError, ValueError): pass
    _T[fn] = r; return r
def parse_report(rows, T):
    """строки отчёта → [(раздел, метка, верно)]; пропущенный пункт — неверно, раздел без единого ответа не берём;
    «не проверено» (не нажал «Проверить») — сверяем вписанное с ключом теста"""
    S, sec, on = {}, None, True
    for s in rows:
        m = re.match(r"^\[([^\]]+)\]\s*(.*)", s)
        if m: sec = T["sec"].get(m.group(1)) or next((v for k, v in T["sec"].items() if k.split(" ")[0] == m.group(1).split(" ")[0] and k.startswith(m.group(1).split(":")[0])), None); on = bool(re.match(r"\d+/\d+", m.group(2))); continue
        m = re.match(r"^(\d+)\.\s*([✓✗—])\s*(?:«(.*?)»)?", s)
        if not (m and sec and 0 < int(m.group(1)) <= len(sec[1])): continue
        i, mark, txt = int(m.group(1)) - 1, m.group(2), (m.group(3) or "").strip()
        if on: ok, ans = mark == "✓", mark != "—" or bool(txt)
        elif sec[2][i]: ok, ans = norm(txt) in sec[2][i], bool(txt)
        else: continue
        S.setdefault(sec[0], []).append((sec[1][i], ok, ans))
    return [(k, t, ok) for k, L in S.items() if any(x[2] for x in L) for t, ok, _ in L]

# ---------- 1. урок → домашка ----------
def fam(slug):
    a = re.match(r"[a-z]+", slug or ""); lv = re.search(r"_(Starter|[ABC][12]|MSA)_", slug or ""); return f"{a.group(0) if a else '?'}·{lv.group(1) if lv else '?'}"
def results(K):
    """отчёты домашних: из таблицы (results.jsonl: at, name, acc, lesson, rep, sid) и облака учеников (acc/*__hwr.json); один тест одного ученика — первая попытка"""
    R = {}
    for r in jl(os.path.join(K, "cloud", "results.jsonl")):
        rows = str(r.get("rep", "")).split("\n"); m = re.search(r"\nID: (\S+)", r.get("rep", "")); h = re.search(r"=== (.+?) ===", r.get("rep", ""))
        who = (r.get("acc") or r.get("name") or "").strip().lower(); k = (who, m.group(1) if m else (h.group(1) if h else r.get("lesson", "")))
        if k not in R or r.get("at", 0) < R[k]["at"]: R[k] = {"at": r.get("at", 0), "who": who, "id": m.group(1) if m else "", "head": h.group(1) if h else "", "rows": rows}
    for p in glob.glob(os.path.join(K, "cloud", "acc", "*__hwr.json")):
        o = jload(p, {}) or {}; who = str(o.get("nick", "")).lower()
        for i, L in (o.get("data") or {}).items():
            if i == "_n" or not L: continue
            k = (who, i)
            if k not in R: R[k] = {"at": L[0].get("at", 0), "who": who, "id": i, "head": "", "rows": L[0].get("r", [])}
    return list(R.values())
def link(K, site):
    LS = jload(os.path.join(site, "lessons.json"), []) or []; page = {l["slug"]: os.path.basename(l.get("hw") or "") for l in LS if l.get("slug") and l.get("hw")}
    seen = collections.defaultdict(dict); stu = collections.defaultdict(set)      # урок → упражнение → лучший статус; ученики урока
    rank = {"not_reached": 0, "skipped": 1, "partial": 2, "done": 3}
    for p in sorted(glob.glob(os.path.join(K, "reports", "*", "lessons.json"))):
        for s in jload(p, []) or []:
            stu[s["les"]].add(str(s.get("stu", "")).lower())
            for x in s.get("ex", []):
                e = seen[s["les"]].setdefault(x["ex"], ["not_reached", 0.0]); e[1] += x.get("min") or 0
                if rank.get(x["status"], 0) > rank[e[0]]: e[0] = x["status"]
    RS = results(K); by = collections.defaultdict(list)
    for r in RS: by[r["id"] or r["head"]].append(r)
    A = collections.defaultdict(lambda: [0, 0, 0.0]); B = collections.defaultdict(lambda: [0, 0]); G = collections.defaultdict(lambda: [0, 0]); LK = []; OUT = [0, 0]; DID = [0, 0]
    for les, ex in seen.items():
        T = test_page(site, page[les]) if page.get(les) else None
        if not T or not T["sec"]: continue
        c = by.get(T["id"], []) + by.get(T["head"], []); me = [r for r in c if r["who"] and any(r["who"] in s or s in r["who"] for s in stu[les] if s)] or (c if len({r["who"] for r in c}) == 1 else [])
        if not me: continue
        it = parse_report(min(me, key=lambda r: r["at"])["rows"], T); X = lesson_text(site, les); f = fam(les); nw = ok = 0
        for sec, tag, good in it:
            if sec in ("g1", "g2"):
                p2 = [v[0] for k, v in ex.items() if k.startswith("2.")]; d = sum(s in ("done", "partial") for s in p2)
                g = G[(f, sec, "Часть 2 пройдена" if p2 and d / len(p2) >= .5 else "Часть 2 меньше половины")]; g[0] += 1; g[1] += good; continue
            if sec not in ("v1", "v2", "au") or not tag: continue
            nw += 1; ok += good; inn = [k for k in X if has(X[k], tag)]; did = [k for k in inn if ex.get(k, ["not_reached"])[0] in ("done", "partial")]
            for k in did: a = A[(f, k)]; a[0] += 1; a[1] += good
            if not inn: OUT[0] += 1; OUT[1] += good
            elif not did: b = B[f]; b[0] += 1; b[1] += good
            else: DID[0] += 1; DID[1] += good
        LK.append({"les": les, "words": nw, "ok": ok, "items": len(it)})
    pc = lambda a: round(100 * a[1] / a[0]) if a[0] else None
    ex = [{"fam": f, "ex": k, "n": a[0], "ok": pc(a), "base": pc(B[f]), "base_n": B[f][0], "few": a[0] < MIN} for (f, k), a in A.items()]
    al = collections.defaultdict(lambda: [0, 0])
    for (f, k), a in A.items(): al[k][0] += a[0]; al[k][1] += a[1]
    ba = [sum(b[0] for b in B.values()), sum(b[1] for b in B.values())]
    return {"lessons": LK, "ex": sorted(ex, key=lambda x: (x["fam"], x["ex"])), "all": sorted(({"ex": k, "n": a[0], "ok": pc(a), "few": a[0] < MIN} for k, a in al.items()), key=lambda x: -(x["ok"] or 0)),
            "base": {"n": ba[0], "ok": pc(ba)}, "did": {"n": DID[0], "ok": pc(DID)}, "out": {"n": OUT[0], "ok": pc(OUT)}, "gram": [{"fam": f, "sec": s, "part2": p, "n": g[0], "ok": pc(g)} for (f, s, p), g in sorted(G.items())], "tests": len(RS)}

# ---------- 2. игры ----------
INTRO = {"ice", "guess"}                     # знакомство: ответ до урока, не проверка памяти
CHECK = {"gr", "revise", "rev", "run", "passive", "st", "exam", "blitz", "gz", "th", "xm"}
def games(K):
    P = collections.defaultdict(lambda: {"n": 0, "ok": 0, "sec": 0.0, "skip": 0, "self": 0, "quit": 0, "stu": set(), "next_n": 0, "next_ok": 0, "solo_n": 0, "solo_ok": 0}); M = collections.defaultdict(lambda: {"go": 0, "done": 0, "min": 0.0, "stu": set()}); al = [0, 0]; nev = 0; st = 0
    for p in glob.glob(os.path.join(K, "cloud", "acc", "*__gl.json")):
        o = jload(p, {}) or {}; who = o.get("nick", p); L = [x for x in (o.get("data") or {}).get("L", []) if isinstance(x, list) and len(x) > 8]; st += bool(L); nev += len(L)
        W = collections.defaultdict(lambda: collections.defaultdict(list))                      # (язык, слово) → день → [(минута, игра, верно, повтор)]
        for t, tl, mode, g, k, ok, ds, e, x in (r[:9] for r in sorted(L, key=lambda r: r[0])):
            key = f"{'th' if mode == 'xm' else mode}:{g}"
            if g.startswith("#"):
                m = M[mode]; m["stu"].add(who)
                if g == "#go": m["go"] += 1
                else:
                    m["min"] += ds / 600
                    if g == "#done": m["done"] += 1
                    elif k: P[f"{'th' if mode == 'xm' else mode}:{k}"]["quit"] += 1
                continue
            q = P[key]; q["stu"].add(who)
            if "s" in x: q["skip"] += 1; continue
            if "r" not in x: q["n"] += 1; q["ok"] += ok; q["sec"] += min(ds, 1200) / 10
            if "c" in x: q["self"] += 1
            if k: W[(tl, k)][(t + 120) // 1440].append((t, key, ok, "r" in x))                    # день — по Киеву (UTC+2)
        for days in W.values():
            D = sorted(days)
            for a, b in zip(D, D[1:]):
                first = next((z for z in days[b] if not z[3] and z[1].split(":")[1] not in INTRO), None)
                if not first: continue
                gs = {z[1] for z in days[a] if z[1].split(":")[1] not in INTRO}; al[0] += 1; al[1] += first[2]
                for g in gs: P[g]["next_n"] += 1; P[g]["next_ok"] += first[2]
                if len(gs) == 1: g = next(iter(gs)); P[g]["solo_n"] += 1; P[g]["solo_ok"] += first[2]
    r = lambda a, b: round(100 * a / b) if b else None
    G = [{"game": g, "n": q["n"], "stu": len(q["stu"]), "first_ok": r(q["ok"], q["n"]), "sec": round(q["sec"] / q["n"], 1) if q["n"] else None, "later_n": q["next_n"], "later_ok": r(q["next_ok"], q["next_n"]),
          "solo_n": q["solo_n"], "solo_ok": r(q["solo_ok"], q["solo_n"]), "skip": q["skip"], "quit": q["quit"], "self": q["self"], "few": q["next_n"] < MIN or len(q["stu"]) < 3} for g, q in P.items()]
    return {"students": st, "events": nev, "later": {"n": al[0], "ok": r(al[1], al[0])}, "games": sorted(G, key=lambda x: (x["few"], -(x["later_ok"] or 0))),
            "modes": [{"mode": m, "go": v["go"], "done": v["done"], "min": round(v["min"], 1), "stu": len(v["stu"])} for m, v in sorted(M.items(), key=lambda z: -z[1]["go"])]}

def md(L, G):
    o = ["# Что осталось в памяти: упражнения и игры", "", f"Уроков, связанных с домашкой: {len(L['lessons'])} (отчётов домашних всего {L['tests']}). «Потом вспомнил» — слово верно в домашнем тесте с первой попытки.",
         f"База — слова тех же уроков, до упражнений с которыми не дошли: {L['base']['ok']} % из {L['base']['n']}. Слова, с которыми упражнения сделали: {L['did']['ok']} % из {L['did']['n']}. Слова теста, которых в уроке не было: {L['out']['ok']} % из {L['out']['n']}.", "", "| упражнение | слов | потом вспомнил | |", "|---|---|---|---|"]
    o += [f"| {x['ex']} | {x['n']} | {x['ok']} % | {'мало данных' if x['few'] else ''} |" for x in L["all"]] + ["", "Грамматика (пункты домашнего):", ""]
    o += [f"- {g['fam']} · {'ключевая тема' if g['sec'] == 'g1' else 'сопутствующая и повторение'} · {g['part2']}: {g['ok']} % из {g['n']}" for g in L["gram"]]
    o += ["", "## Игры тренажёра", "", f"Учеников с журналом: {G['students']}, событий {G['events']}. При следующей встрече через день и позже слово вспоминают в {G['later']['ok']} % случаев ({G['later']['n']}).", "",
          "| игра | заходов | учеников | с 1-го раза | секунд | вспомнил потом | выходов | пропусков | выбрал сам | |", "|---|---|---|---|---|---|---|---|---|---|"]
    o += [f"| {x['game']} | {x['n']} | {x['stu']} | {x['first_ok']} % | {x['sec']} | {x['later_ok']} % из {x['later_n']} | {x['quit']} | {x['skip']} | {x['self']} | {'мало данных' if x['few'] else ''} |" for x in G["games"]]
    o += ["", "| режим | начали | прошли до конца | минут | учеников |", "|---|---|---|---|---|"] + [f"| {m['mode']} | {m['go']} | {m['done']} | {m['min']} | {m['stu']} |" for m in G["modes"]]
    return "\n".join(o).replace("None %", "—").replace("| None |", "| — |") + "\n"

if __name__ == "__main__":
    K = os.path.abspath(sys.argv[1]); site = sys.argv[sys.argv.index("--site") + 1] if "--site" in sys.argv else os.path.expanduser("~/hw")
    L, G = link(K, site), games(K); os.makedirs(os.path.join(K, "kb"), exist_ok=True)
    for n, o in (("link.json", L), ("games.json", G)): json.dump(o, open(os.path.join(K, "kb", n), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(K, "kb", "ПАМЯТЬ.md"), "w", encoding="utf-8").write(md(L, G))
    print(f"уроков с домашкой {len(L['lessons'])}, слов {sum(x['words'] for x in L['lessons'])}, учеников с журналом игр {G['students']}, событий {G['events']}")
