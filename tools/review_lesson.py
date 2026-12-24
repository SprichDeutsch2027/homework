#!/usr/bin/env python3
"""🔁 Урок-повторение (11.12, просьба преподавателя): не новый урок, а склейка НЕпройденных упражнений прошлых уроков — без генерации.

  python3 tools/review_lesson.py --src "de8_U5_A1_2026-12-11:1.5,2.4,3.6;de8_U6_A1_2026-12-13:2.1,3.2" --for "Feodor" [--title "…"] [--push]

Строку --src даёт воскресное письмо Code.gs v22 (файл «Повторение_<дата>.md»): по каждому ученику — уроки, по которым он сдал домашку,
и упражнения, которые на уроке не отмечены «пройдено». Скрипт:
  1) берёт эти упражнения со страниц уроков (как есть) и раскладывает: слова → Часть 1, грамматика → Часть 2, говорение и перевод → Часть 3,
     с новыми номерами по порядку; ставит интерактивный слой (tools/interact.py);
  2) ответы — из check.json уроков-источников (перешифровываются на адрес нового урока: онлайн-проверка и «🔑 Ключ» работают как в уроке);
  3) выкладывает урок lesson_publish.py (назначен ученику --for: он встаёт у него в «Мои уроки») и пишет keys_review.md —
     ключи всех упражнений для домашнего теста (навык homework-test-builder строит тест по ним).
🧱 ПОВТОРЕНИЕ БЛОКА (23.12, решение преподавателя; по модулям учебников — после каждых трёх уроков):
  python3 tools/review_lesson.py --block "de57_U9_A2_…,de58_U10_A2_…,de88_U11_A2_…" [--src "непройденное"] [--add block.json] --for "Feodor" --push
Сначала — упражнения из слов и пунктов трёх уроков вперемешку, без генерации:
  1.1 🗂️ к какой теме слово (9) · 1.2 🧠 вспомни слово по переводу и примеру (6) · 1.3 🎯 слово из рамки (6 + 2 лишних);
  2.1 🔀 одно из двух — по 2 пункта из каждого урока (6) · 2.2 🧩 собери предложение — по 1 (3) · 2.3 🪤 перевод — по 1 (3).
Потом --add: упражнения, которые пишет навык (диалог на три темы грамматики, ролевая сцена на фразах 3.0 трёх уроков): [{"part": 2, "ico": "💬", "t": "…", "task": "…", "p": ["<p>…</p>", …], "a": ["ответ", …], "open": false}].
В конце — непройденные упражнения из --src, как в обычном повторении. Баллы — в домашнем тесте по keys_review.md (счёт по разделам: слова, грамматика, слух; шкала 80 / 60 %).
В архив упражнений урок-повторение не попадает (meta.review), в тренажёр — тоже (слов нового урока нет)."""
import argparse, datetime, html, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import lesson_check as LC
from archive_build import exercises, topic

ART = r"(?:der|die|das|ein|eine|the|a|an|to|sich)\s+"
TT = {"uk": {"sort": ("До якої теми це слово?", "Натисни тему слова. Потім скажи з ним одне речення."), "rec": ("Згадай слово", "Подивись на переклад і впиши слово в речення."),
             "bank": ("Слово в реченні", "Встав слово з рамки. Два слова зайві."), "two": ("Одне з двох: три теми разом", "Обери правильний варіант і прочитай речення вголос."),
             "asm": ("Збери речення", "Склади речення з частин."), "tr": ("Переклад-пастка", "Переклади. Одне речення — один урок.")},
      "ru": {"sort": ("К какой теме это слово?", "Нажми тему слова. Потом скажи с ним одно предложение."), "rec": ("Вспомни слово", "Посмотри на перевод и впиши слово в предложение."),
             "bank": ("Слово в предложении", "Вставь слово из рамки. Два слова лишние."), "two": ("Одно из двух: три темы вместе", "Выбери правильный вариант и прочитай предложение вслух."),
             "asm": ("Собери предложение", "Составь предложение из частей."), "tr": ("Перевод-ловушка", "Переведи. Одно предложение — один урок.")}}


def ex_html(num, stars, ico, title, task, ps, side="", late=False):      # late (24.12): темы вперемешку — цвет ответов только после последнего пункта (site.js, mind.js)
    return (f'<div class="ex"{" data-late" if late else ""}><h2><span class="stars">{stars}</span><span class="num">{num}</span><span>{ico}</span>{html.escape(title)}</h2><div><p class="task">{html.escape(task)}</p>\n<div class="it">\n'
            + "\n".join(ps) + f'\n</div>\n</div><div class="side">{side}</div></div>')


def block_ex(slugs, metas, pages, checks, lang, rnd):
    """упражнения повторения блока из слов и пунктов трёх уроков: (часть, значок, звёзды, название, задание, пункты, рамка, ключ)"""
    T = TT.get(lang, TT["ru"]); out = []; W = {}; n_ = lambda i: f'<span class="n">{i}.</span>'
    for s in slugs:
        L = []
        for w in metas[s].get("words", []):
            v = re.sub(r"\s*(/[^/]*/|\([^)]*\))", "", w.get("w", "")).strip(); core = re.sub("^" + ART, "", v, flags=re.I)
            m = re.search(r"(?<!\w)" + re.escape(core) + r"(?!\w)", w.get("ex", ""), re.I) if core else None
            if v and " " not in core: L.append({"w": v, "tr": w.get("tr", ""), "ex": w.get("ex", ""), "m": m, "c": w.get("k") == "c"})
        rnd.shuffle(L); L.sort(key=lambda x: not x["c"]); W[s] = L
    allw = [x["w"].lower() for s in slugs for x in W[s]]; themes = {s: topic(metas[s].get("title")) for s in slugs}
    short = {s: re.split(r"[:–]", themes[s])[0].strip() for s in slugs}; short = {s: v if len(v) <= 26 else v.split(" & ")[0] for s, v in short.items()}
    it = [(x, s) for s in slugs for x in [y for y in W[s] if allw.count(y["w"].lower()) == 1][:3]]; rnd.shuffle(it)
    opts = " / ".join(short[s] for s in slugs)
    if len(set(short.values())) == len(slugs) and it:
        out.append((1, "🗂️", "★", *T["sort"], [f'<p>{n_(i)}<b>{html.escape(x["w"])}</b> [{html.escape(opts)}]</p>' for i, (x, _) in enumerate(it, 1)], "", {"m": "items", "a": [{"a": short[s]} for _, s in it]}))
    used = {x["w"] for x, _ in it}

    def take(k):
        r = []
        for s in slugs:
            c = [y for y in W[s] if y["m"] and y["w"] not in used][:k]; used.update(y["w"] for y in c); r += c
        rnd.shuffle(r); return r
    cut = lambda y: html.escape(y["ex"][:y["m"].start()]) + '<span class="gap"></span>' + html.escape(y["ex"][y["m"].end():])
    r = take(2)
    if r: out.append((1, "🧠", "★★", *T["rec"], [f'<p>{n_(i)}<span class="fx-tr">{html.escape(y["tr"])}</span>{cut(y)}</p>' for i, y in enumerate(r, 1)], "", {"m": "items", "a": [{"a": y["m"].group(0)} for y in r]}))
    r = take(3)
    if len(r) > 5:
        b = r[:6]; box = sorted((y["m"].group(0) for y in r[:8]), key=str.lower)
        out.append((1, "🎯", "★★", *T["bank"], [f'<p>{n_(i)}{cut(y)}</p>' for i, y in enumerate(b, 1)], f'<div class="box bank"><p>{" · ".join(html.escape(z) for z in box)}</p></div>', {"m": "items", "a": [{"a": y["m"].group(0)} for y in b]}))

    def items_of(num, k, ok):
        got = []
        for s in slugs:
            h = (pages[s].get("ex") or {}).get(num, ""); E = ((checks[s] or {}).get("ex") or {}).get(num) or {}; A = E.get("a", [])
            P = [(m.group(1), m.group(2)) for m in re.finditer(r"<p\b([^>]*)>(.*?)</p>", h, re.S) if 'class="n"' in m.group(2)]
            c = [(b, A[i]) for i, (at, b) in enumerate(P) if i < len(A) and len(P) == len(A) and 'class="au' not in b and ok(b)]
            rnd.shuffle(c); got.append(c[:k])
        L = [c[j] for j in range(k) for c in got if j < len(c)]
        return [f'<p>{n_(i)}' + re.sub(r'<span class="n">.*?</span>', "", b, count=1, flags=re.S) + "</p>" for i, (b, _) in enumerate(L, 1)], {"m": "items", "a": [a for _, a in L]}
    for num, k, ico, st, key, ok in (("2.1", 2, "🔀", "★", "two", lambda b: "[" in b), ("2.5", 1, "🧩", "★★", "asm", lambda b: " / " in b), ("2.8", 1, "🪤", "★★★", "tr", lambda b: True)):
        ps, E = items_of(num, k, ok)
        if ps: out.append((2, ico, st, *T[key], ps, "", E))
    return out


PART_OF = lambda n: 1 if n.startswith("1.") else 2 if n.startswith(("2.", "5.")) else 3
NAME = {"ru": {1: "Лексика", 2: "Грамматика", 3: "Говорение", "t": "Повторение", "p": "Часть {i} из 3"},
        "uk": {1: "Лексика", 2: "Граматика", 3: "Говоріння", "t": "Повторення", "p": "Частина {i} з 3"}}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--src", default=""); a.add_argument("--block", default=""); a.add_argument("--add", default=""); a.add_argument("--for", dest="for_nicks", default=""); a.add_argument("--title", default="")
    a.add_argument("--repo", default=ROOT); a.add_argument("--push", action="store_true"); a.add_argument("--out", default=".")
    x = a.parse_args()
    src = []
    for chunk in filter(None, [c.strip() for c in x.src.strip().strip('"').split(";")]):
        slug, _, nums = chunk.partition(":")
        src.append((slug.strip(), [n.strip() for n in nums.split(",") if n.strip()]))
    blk = [z.strip() for z in x.block.split(",") if z.strip()]
    if not src and not blk: sys.exit("пустой --src")
    todo = src; src = src + [(z, []) for z in blk if z not in [s for s, _ in src]]
    metas, pages, checks = {}, {}, {}
    for slug, _ in src:
        d = os.path.join(x.repo, "lessons", slug)
        if not os.path.isdir(d): sys.exit(f"нет урока lessons/{slug}")
        metas[slug] = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
        pages[slug] = {}
        for i in (1, 2, 3, 4):
            f = os.path.join(d, f"part{i}.html")
            if os.path.exists(f): pages[slug][i] = open(f, encoding="utf-8").read(); pages[slug].setdefault("ex", {}).update(exercises(f))
        try: checks[slug] = LC.decode(json.load(open(os.path.join(d, "check.json"), encoding="utf-8")), slug)
        except Exception: checks[slug] = None
    m0 = metas[blk[-1] if blk else src[0][0]]; lang = m0.get("lang") or "ru"; N = NAME.get(lang, NAME["ru"])
    themes = list(dict.fromkeys(topic(metas[s].get("title")) for s, _ in src))
    title = x.title or (f"🧱 {N['t']} · " + " · ".join(re.split(r"[:&–]", topic(metas[s].get("title")))[0].strip() for s in blk) if blk else f"🔁 {N['t']} · " + " · ".join(themes[:2]))
    parts = {1: [], 2: [], 3: []}; C = {"v": 1, "tl": None, "kg": [], "ex": {}, "G": {}}; keys = []
    if blk:
        import random
        for s in blk: C["tl"] = C["tl"] or (checks[s] or {}).get("tl")
        G = [g for g in block_ex(blk, metas, pages, checks, lang, random.Random("·".join(blk)))]
        if x.add:
            for d in json.load(open(x.add, encoding="utf-8")):
                ps = [z if 'class="n"' in z else re.sub(r"<p\b([^>]*)>", rf'<p\1><span class="n">{i}.</span>', z, count=1) for i, z in enumerate(d["p"], 1)]
                if len(ps) != len(d.get("a", [])): sys.exit(f"--add «{d.get('t')}»: пунктов {len(ps)}, ответов {len(d.get('a', []))}")
                G.append((int(d["part"]), d.get("ico", "💬"), d.get("stars", "★★"), d["t"], d.get("task", ""), ps, d.get("side", ""), {"m": "open" if d.get("open") else "items", "a": [{"a": z} for z in d["a"]]}))
        for p, ico, st, t, task, ps, side, E in G:
            new = f"{p}.{len(parts[p]) + 1}"; parts[p].append((new, ex_html(new, st, ico, t, task, ps, side, late=len(ps) > 2 and all(re.search(r"\[[^\]]+ / ", z) for z in ps)), blk[0], "блок")); E = dict(E, t=t); C["ex"][new] = E; keys.append((new, "блок", "—", E))
    for slug, nums in src:
        exs = pages[slug].get("ex", {}); ck = checks[slug] or {}
        C["tl"] = C["tl"] or ck.get("tl"); C["G"].update(ck.get("G") or {})
        for n in nums:
            h = exs.get(n)
            if not h: print(f"  ⚠ {slug}: упражнения {n} нет на страницах — пропущено"); continue
            p = PART_OF(n); new = f"{p}.{len(parts[p]) + 1}"
            h = re.sub(r'(<span class="num">)\s*' + re.escape(n) + r'\s*(</span>)', r"\g<1>" + new + r"\g<2>", h, count=1)
            parts[p].append((new, h, slug, n))
            E = (ck.get("ex") or {}).get(n)
            if E: C["ex"][new] = E; keys.append((new, slug, n, E))
    if not any(parts.values()): sys.exit("ни одного упражнения не найдено")
    # страницы: «голова» и шапка — со страницы урока-источника той же части (стили шаблона), упражнения — из всех источников
    files = {}
    for p, items in parts.items():
        if not items: continue
        tpl = next((pages[s][p] for s, _ in src if p in pages[s]), None) or next(pages[s][k] for s, _ in src for k in pages[s] if isinstance(k, int))
        head = tpl[:tpl.find("<body")]; head = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)} · {N['p'].format(i=p)}</title>", head, flags=re.S)
        chap = f'<div class="chap"><h1>{html.escape(title)}</h1><div class="bubble">{p}</div></div>'
        body = "\n".join(h for _, h, _, _ in items)
        foot = f'<div class="foot"><span>{html.escape(title)} · {N["p"].format(i=p)} · {N[p]}</span><b>{html.escape(m0.get("level", ""))}</b></div>'
        page = f'{head}<body>\n<div class="page">{chap}\n{body}\n{foot}\n</div>\n</body></html>\n'
        fn = os.path.join(x.out, f"review_part{p}.html"); open(fn, "w", encoding="utf-8").write(page); files[p] = fn
        subprocess.run([sys.executable, os.path.join(x.repo, "tools", "interact.py"), fn], check=False, capture_output=True)
        if "fx-" in page: subprocess.run([sys.executable, os.path.join(x.repo, "tools", "fx_layer.py"), fn], check=False, capture_output=True)
    # ключи для домашнего теста
    with open(os.path.join(x.out, "keys_review.md"), "w", encoding="utf-8") as k:
        k.write(f"# Ключи урока-повторения · {title}\n\nОтветы — из уроков-источников (номера — новые).\n")
        for new, slug, n, E in keys:
            k.write(f"\n▶ **{new} {E.get('t', '')} — ключ**" + (" (из трёх уроков)" if n == "—" else f" (из {slug}, {n})") + "\n")
            for i, it in enumerate(E.get("a", []), 1):
                alt = f" (также: {' / '.join(it['alt'])})" if it.get("alt") else ""
                k.write(f"{i}. {it.get('a', '')}{alt}" + (f" — {it['n']}" if it.get("n") else "") + "\n")
    # выкладка
    rid = re.sub(r"_U\d+.*$", "", src[0][0]).split("_")[0] + ("_B" if blk else "_R") + datetime.date.today().strftime("%m%d")
    cmd = [sys.executable, os.path.join(x.repo, "tools", "lesson_publish.py"), "--repo", x.repo, "--id", rid, "--title", title,
           "--level", m0.get("level", ""), "--stufe", m0.get("stufe", "") or m0.get("level", ""), "--lang", lang, "--state", os.path.join(x.out, "site_review.json")]
    for p, fn in files.items(): cmd += [f"--part{p}", fn]
    if x.for_nicks: cmd += ["--for", x.for_nicks]
    r = subprocess.run(cmd, capture_output=True, text=True)
    # предупреждения о ключах (ответы ставим ниже сами) и пакет разбора предложений (они уже разобраны в уроках-источниках) — не нужны
    print("\n".join(l for l in r.stdout.splitlines() if "НЕТ КЛЮЧЕЙ" not in l and not l.startswith("Разбор предложений")))
    for f in __import__("glob").glob(os.path.join(x.repo, "tools", "sx", "in", rid + "_*.json")): os.remove(f)
    if r.returncode: sys.exit(r.stderr[-600:])
    slug = re.search(r"--slug (\S+)", r.stdout).group(1); d = os.path.join(x.repo, "lessons", slug)
    if C["ex"]:
        json.dump(LC.encode(C, slug), open(os.path.join(d, "check.json"), "w", encoding="utf-8"))
    M = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8")); M["check"] = bool(C["ex"]); M["review"] = [s for s, _ in src]
    json.dump(M, open(os.path.join(d, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Урок-повторение: {sum(len(v) for v in parts.values())} упр. (слова {len(parts[1])}, грамматика {len(parts[2])}, говорение {len(parts[3])}); ключи — keys_review.md")
    if x.push:
        g = lambda *a: subprocess.run(["git", "-C", x.repo, *a], capture_output=True, text=True)
        g("add", "lessons", "lessons.json")
        g("-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-qm", f"Урок-повторение: {title}")
        g("fetch", "--depth=50", "origin", "main"); rr = g("rebase", "origin/main")
        if rr.returncode: g("rebase", "--abort"); sys.exit("rebase не удался")
        rr = g("push", "origin", "HEAD:main"); print("Выложено" if not rr.returncode else "push не удался: " + rr.stderr[-300:])


if __name__ == "__main__":
    main()
