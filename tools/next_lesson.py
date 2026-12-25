#!/usr/bin/env python3
"""⛔ ОТМЕНЕНО 25.12.2026 (19:00, решение преподавателя): упражнения из урока в урок больше НЕ переносятся. Вместо этого — tools/student_load.py
(сделанное по ответам, объём следующего урока). plan и add ничего не делают; left остался для справки. Ниже — как было.

♻️ Перенос непройденного в следующий урок (25.12.2026, просьба преподавателя: «глупо терять неиспользованный материал: на каждое упражнение потрачены кредиты»).

  1) left — что на уроке осталось (на Mac, папка журналов только читается):
     python3 next_lesson.py left --kern ~/mnt/kern [--day 2026-12-25] [--course en,be] [--site КЛОН]  → JSON по урокам этого дня
     Склеивает все сеансы урока (перезвоны, продолжение в другой день, 14 дней). Сделано: статус done, либо ответов ≥ 60 %, либо упражнение было на экране ≥ 1,5 мин
     (выбор вариантов журнал ответами не считает). Не открытые части берёт из archive/lessons_ex.json.
  2) plan — что из этого перенести и куда (и что в новом уроке НЕ генерировать):
     python3 tools/next_lesson.py plan --left left.json --slug <урок>  → блок «♻️ Перенос» для запроса
  3) add — вставить упражнения в уже выложенный новый урок, с ключами, без генерации:
     python3 tools/next_lesson.py add --from "<урок>:1.10,2.6,2.8,3.2" --to <новый урок> [--twist twist.json] [--push]
     Номера — 1.21, 2.21, 3.21 … (не пересекаются с новыми). Место: слова — сразу после П, грамматика — перед 🎧 (в конце Части 2), говорение — перед последним упражнением Части 3.
     twist.json {"3.2": "…"} — одна строка к заданию, которая связывает старое упражнение с новой темой («Скажи в разговоре 3 слова сегодняшнего урока: …»).
     Повторный запуск ничего не удваивает; после новой выкладки части — запустить ещё раз.

Что переносится (методика): возврат через несколько дней — самое полезное место для прошлой темы, но урок не должен распухнуть. Поэтому не больше 1 упражнения слов, 2 грамматики, 2 говорения;
в новом уроке на их местах ничего не генерируется. Не переносятся: коллаж, пары к нему, текст и вопросы к тексту, правило, «Найди в тексте», П, цели (они без своего урока не работают).
Остаток ждёт следующего урока (meta.json → carry.wait), через 3 урока — в «Урок-повторение» (review_lesson.py)."""
import argparse, collections, datetime, html, json, os, re, subprocess, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
NO = {"П", "📌", "1.0", "1.1", "1.2", "1.3", "1.4", "1.9", "1.11", "1.12", "2.0", "3.0", "3.4", "3.14"}      # живут только в своём уроке (или личные: 1.9)
WANT = {1: ["1.10", "1.5", "1.6", "1.7", "1.8"], 2: ["2.8", "2.6", "2.5", "2.4", "2.3", "2.13", "2.12", "2.1"], 3: ["3.2", "3.1", "3.15", "3.6", "3.7", "3.9", "3.10", "3.11", "3.8", "3.13", "3.3", "3.5"]}
CAP = {1: 1, 2: 2, 3: 2}
SEC = {"ru": "♻️ Из прошлого урока", "uk": "♻️ З минулого уроку"}
rd = lambda p: json.load(open(p, encoding="utf-8"))


def left(x):
    src = open(os.path.join(x.kern, "tools", "lessons.py"), encoding="utf-8").read(); L = types.ModuleType("L"); L.__file__ = os.path.join(x.kern, "tools", "lessons.py"); av = sys.argv; sys.argv = ["l", x.kern]; exec(compile(src, "lessons.py", "exec"), L.__dict__); sys.argv = av
    day = datetime.date.fromisoformat(x.day) if x.day else datetime.datetime.now(L.TZK).date(); LE = {}
    if x.site:
        try: LE = rd(os.path.join(x.site, "archive", "lessons_ex.json"))
        except Exception: pass
    R = {}
    for i in range(14):
        d = (day - datetime.timedelta(days=i)).isoformat()
        for s, E in L.sessions(d).items():
            r = L.one(s, E)
            for e in r["ex"]:
                sl, _, fn = e["page"].partition("/")
                if not re.match(r"part\d\.html$", fn): continue
                if x.course and re.match(r"[a-z]+", sl).group(0) not in x.course.split(","): continue
                u = R.setdefault((sl, r["stu"]), {"slug": sl, "stu": r["stu"], "days": set(), "min": 0, "ex": collections.OrderedDict()}); u["days"].add(d)
                q = u["ex"].setdefault(e["ex"], {"n": e["ex"], "t": e.get("name", ""), "p": int(fn[4]), "min": 0, "st": [], "fr": 0}); q["min"] += e["min"]; q["st"].append(e["status"]); u["min"] += e["min"]
                if e.get("items"): q["fr"] = max(q["fr"], e["answered"] / e["items"])
    out = []
    byl = collections.defaultdict(list); [byl[u["slug"]].append(u) for u in R.values()]
    for sl, U in byl.items():
        U.sort(key=lambda u: -u["min"]); u = U[0]                     # проверочный заход (< 10 мин) не считается уроком
        if day.isoformat() not in u["days"] or u["min"] < 10: continue
        X = [dict(q, done="done" in q["st"] and q["min"] >= .3 or q["fr"] >= .6 or q["min"] >= 1.5) for q in u["ex"].values()]; have = {q["n"] for q in X}
        for e in LE.get(sl, []):
            if e[0] not in have: X.append({"n": e[0], "t": e[1], "p": e[2], "min": 0, "done": False})
        out.append({"slug": sl, "stu": u["stu"], "days": sorted(u["days"]), "min": round(u["min"]), "done": [q["n"] for q in X if q["done"]], "left": [[q["n"], q["t"], q["p"], round(q["min"], 1)] for q in X if not q["done"]]})
    print(json.dumps(out, ensure_ascii=False, indent=1))


def choose(L):
    """[(номер, название, часть)] → (перенести, подождать, не переносить); часть — по номеру: 1.10 стоит на странице Части 2, но это слова"""
    L = [[e[0], e[1], int(e[0][0]) if e[0][:1] in "123" else e[2], *e[3:]] for e in L]; ok = [e for e in L if e[0] not in NO]; take = []
    for p in (1, 2, 3):
        c = sorted([e for e in ok if e[2] == p], key=lambda e: WANT[p].index(e[0]) if e[0] in WANT[p] else 99); take += c[:CAP[p]]
    return take, [e for e in ok if e not in take], [e for e in L if e[0] in NO]


def plan(x):
    print("⛔ Перенос отменён 25.12.2026: переносить нечего, twist.json и add не нужны. Объём следующего урока: python3 tools/student_load.py size --kern … --slug " + (getattr(x, "slug", "") or "<урок>")); return
    D = rd(x.left); d = next((q for q in D if q["slug"] == x.slug), None) if isinstance(D, list) else D
    if not d: sys.exit(f"нет урока {x.slug} в {x.left}")
    M = rd(os.path.join(x.repo, "lessons", x.slug, "meta.json")); w = (M.get("carry") or {}).get("wait") or []
    take, wait, no = choose(d["left"]); T = ", ".join(e[0] for e in take)
    print(f"♻️ Перенос из {x.slug} (пройдено {len(d['done'])} из {len(d['done']) + len(d['left'])} упражнений за {d['min']} мин)")
    if not take: print("Переносить нечего."); return
    for e in take: print(f"- {e[0]} «{e[1]}» → Часть {e[2]}")
    print(f"--from \"{x.slug}:{T}\"" .replace(", ", ","))
    n = collections.Counter(e[2] for e in take)
    print(f"В новом уроке не генерировать столько же: Часть 1 — {n[1]} (1.8, иначе 1.6), Часть 2 — {n[2]} (2.6, потом 2.8), Часть 3 — {n[3]} (3.3 / 3.4, свободная речь остаётся новой).")
    if wait: print("Подождут: " + ", ".join(e[0] for e in wait) + f" (add --wait \"{','.join(e[0] for e in wait)}\")")
    if w: print("Ждут с прошлых уроков: " + "; ".join(w))
    if no: print("Не переносятся (живут только в своём уроке): " + ", ".join(e[0] for e in no))


def add(x):
    print("⛔ Перенос отменён 25.12.2026: переносить нечего, twist.json и add не нужны. Объём следующего урока: python3 tools/student_load.py size --kern … --slug " + (getattr(x, "slug", "") or "<урок>")); return
    sys.path.insert(0, HERE); import lesson_check as LC; from archive_build import exercises
    d = os.path.join(x.repo, "lessons", x.to); M = rd(os.path.join(d, "meta.json")); lang = M.get("lang") or "ru"; tw = rd(x.twist) if x.twist else {}
    cf = os.path.join(d, "check.json"); C = LC.decode(rd(cf), x.to) if os.path.exists(cf) else {"v": 1, "tl": None, "kg": [], "ex": {}, "G": {}}
    P = {i: open(os.path.join(d, f"part{i}.html"), encoding="utf-8", newline="").read() for i in (1, 2, 3) if os.path.exists(os.path.join(d, f"part{i}.html"))}
    AUD = re.compile(r'(<script type="application/json" id="au-data">)(.*?)(</script>)', re.S); AU = {1: {}, 2: {}, 3: {}}; LAY = {}
    A, B = "<!--carry-->", "<!--/carry-->"; new = {1: [], 2: [], 3: []}; keys = []; frm = []
    for i in P: P[i] = re.sub(re.escape(A) + ".*?" + re.escape(B), "", P[i], flags=re.S)
    for n in [k for k in C["ex"] if re.match(r"[123]\.2[1-9]$", k)]: del C["ex"][n]
    for chunk in filter(None, x.frm.split(";")):
        sl, _, nums = chunk.strip().partition(":"); s = os.path.join(x.repo, "lessons", sl); H = {}
        for i in (1, 2, 3):
            f = os.path.join(s, f"part{i}.html")
            if os.path.exists(f): H.update({k: (i, v) for k, v in exercises(f).items()})
        K = LC.decode(rd(os.path.join(s, "check.json")), sl) if os.path.exists(os.path.join(s, "check.json")) else {}; C["G"] = {**(K.get("G") or {}), **(C.get("G") or {})}; C["tl"] = C.get("tl") or K.get("tl")
        for n in filter(None, (z.strip() for z in nums.split(","))):
            if n not in H: print(f"  ⚠ {sl}: упражнения {n} нет — пропущено"); continue
            i0, h = H[n]; p = int(n[0]) if n[0] in "123" and int(n[0]) in P else i0
            if p not in P: print(f"  ⚠ в новом уроке нет Части {p} — {n} пропущено"); continue
            q = f"{p}.{21 + len(new[p])}"; h = re.sub(r'(<span class="num">)\s*' + re.escape(n) + r"\s*(</span>)", r"\g<1>" + q + r"\g<2>", h, count=1)
            if tw.get(n): h = re.sub(r'(<p class="task">.*?)(</p>)', lambda m: m.group(1) + " ♻️ " + html.escape(tw[n]) + m.group(2), h, count=1, flags=re.S)
            ids = set(re.findall(r'data-au="([\w-]+)"', h))
            if ids:                                              # записи 🎧 — вместе с упражнением: свои имена (c…), звук — в слой новой страницы
                src = open(os.path.join(s, f"part{i0}.html"), encoding="utf-8").read(); m = AUD.search(src); D = json.loads(m.group(2)) if m else {}
                pre = f"c{len(frm)}_"; h = re.sub(r'data-au="([\w-]+)"', lambda z: f'data-au="{pre}{z.group(1)}"', h)
                for k in ("a", "t", "q"):
                    for z in ids:
                        if z in (D.get(k) or {}): AU[p].setdefault(k, {})[pre + z] = D[k][z]
                if p not in LAY: L0 = re.search(r"<!--au-layer-->.*?<!--/au-layer-->", src, re.S); LAY[p] = L0.group(0) if L0 else ""
            new[p].append(h); E = (K.get("ex") or {}).get(n); frm.append(f"{sl}:{n}")
            if E: C["ex"][q] = E
            keys.append((q, sl, n, E))
    for p, L in new.items():
        if not L: continue
        s = P[p]; blk = f'{A}<div class="sec">{SEC.get(lang, SEC["ru"])}</div>\n' + "\n".join(L) + B + "\n"; ST = [(m.start(), m.group(1)) for m in re.finditer(r'<div class="ex(?:"| )[^>]*>\s*<h2>.*?<span class="num">\s*([^<]+?)\s*</span>', s)]
        secs = [m.start() for m in re.finditer(r'<div class="sec">', s)]
        sec_at = lambda pos: max([z for z in secs if z < pos and not any(z < e[0] < pos for e in ST)] or [pos])      # заголовок раздела — вместе со своим упражнением
        if p == 1: at = next((ST[i + 1][0] for i in range(len(ST) - 1) if ST[i][1] == "П"), None) or next((e[0] for e in ST if e[1] == "1.10"), None) or (ST[1][0] if len(ST) > 1 else None)
        elif p == 2: at = next((e[0] for e in ST if e[1] in ("2.12", "2.13")), None)
        else: L3 = [e for e in ST if e[1] != "3.14"]; at = L3[-1][0] if L3 else None
        if at is None: at = s.find('<div class="foot"'); at = at if at >= 0 else s.rfind("</div>")
        at = sec_at(at); P[p] = s[:at] + blk + s[at:]
    for i, s in P.items():
        m = AUD.search(s)
        if AU[i] and not m: s = s.replace("</body>", LAY[i] + "</body>", 1); m = AUD.search(s); D = json.loads(m.group(2)); D.update({"a": {}, "t": {}, "q": {}})
        elif m: D = json.loads(m.group(2))
        if m:
            for k in ("a", "t", "q"): D[k] = {**{z: v for z, v in (D.get(k) or {}).items() if not re.match(r"c\d+_x", z)}, **AU[i].get(k, {})}
            s = s[:m.start(2)] + json.dumps(D, ensure_ascii=False).replace("</", "<\\/") + s[m.end(2):]
        if ("fx-" in "".join(new[i])) and "<!--fx-layer-->" not in s:
            f = os.path.join(d, f"part{i}.html"); open(f, "w", encoding="utf-8", newline="").write(s); subprocess.run([sys.executable, os.path.join(HERE, "fx_layer.py"), f], check=False, capture_output=True); continue
        open(os.path.join(d, f"part{i}.html"), "w", encoding="utf-8", newline="").write(s)
    json.dump(LC.encode(C, x.to), open(cf, "w", encoding="utf-8")); M["check"] = True
    M["carry"] = {"from": frm, "wait": [z for z in x.wait.split(";") if z]}; json.dump(M, open(os.path.join(d, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(x.keys, "w", encoding="utf-8") as k:
        for q, sl, n, E in keys:
            k.write(f"\n▶ **{q} {(E or {}).get('t', '')} — ключ** (из прошлого урока, {n})\n")
            for i, it in enumerate((E or {}).get("a", []), 1): k.write(f"{i}. {it.get('a', '')}" + (f" (также: {' / '.join(it['alt'])})" if it.get("alt") else "") + (f" — {it['n']}" if it.get("n") else "") + "\n")
    print("Вставлено: " + ", ".join(f"{sl.split('_')[1] if '_' in sl else sl} {n} → {q}{'' if E else ' (без онлайн-ключа)'}" for q, sl, n, E in keys) + f"; ключи — {x.keys}")
    if x.push:
        g = lambda *a: subprocess.run(["git", "-C", x.repo, *a], capture_output=True, text=True)
        g("add", os.path.join("lessons", x.to)); g("-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-qm", f"♻️ Перенос непройденного в урок {x.to}\n\nCo-Authored-By: Claude <noreply@anthropic.com>"); r = g("pull", "--rebase", "-q", "origin", "main")
        if r.returncode: g("rebase", "--abort"); sys.exit("rebase не удался: " + r.stderr[-300:])
        r = g("push", "-q", "origin", "HEAD:main"); print("Выложено" if not r.returncode else "push не удался: " + r.stderr[-300:])


if __name__ == "__main__":
    a = argparse.ArgumentParser(); s = a.add_subparsers(dest="c", required=True)
    q = s.add_parser("left"); q.add_argument("--kern", required=True); q.add_argument("--day", default=""); q.add_argument("--course", default=""); q.add_argument("--site", default="")
    q = s.add_parser("plan"); q.add_argument("--left", required=True); q.add_argument("--slug", required=True); q.add_argument("--repo", default=ROOT)
    q = s.add_parser("add"); q.add_argument("--from", dest="frm", required=True); q.add_argument("--to", required=True); q.add_argument("--twist", default=""); q.add_argument("--wait", default=""); q.add_argument("--keys", default="keys_carry.md"); q.add_argument("--repo", default=ROOT); q.add_argument("--push", action="store_true")
    x = a.parse_args(); globals()[x.c](x)
