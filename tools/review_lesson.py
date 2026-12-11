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
В архив упражнений урок-повторение не попадает (meta.review), в тренажёр — тоже (слов нового урока нет)."""
import argparse, datetime, html, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import lesson_check as LC
from archive_build import exercises, topic

PART_OF = lambda n: 1 if n.startswith("1.") else 2 if n.startswith(("2.", "5.")) else 3
NAME = {"ru": {1: "Лексика", 2: "Грамматика", 3: "Говорение", "t": "Повторение", "p": "Часть {i} из 3"},
        "uk": {1: "Лексика", 2: "Граматика", 3: "Говоріння", "t": "Повторення", "p": "Частина {i} з 3"}}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--src", required=True); a.add_argument("--for", dest="for_nicks", default=""); a.add_argument("--title", default="")
    a.add_argument("--repo", default=ROOT); a.add_argument("--push", action="store_true"); a.add_argument("--out", default=".")
    x = a.parse_args()
    src = []
    for chunk in filter(None, [c.strip() for c in x.src.strip().strip('"').split(";")]):
        slug, _, nums = chunk.partition(":")
        src.append((slug.strip(), [n.strip() for n in nums.split(",") if n.strip()]))
    if not src: sys.exit("пустой --src")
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
    m0 = metas[src[0][0]]; lang = m0.get("lang") or "ru"; N = NAME.get(lang, NAME["ru"])
    themes = list(dict.fromkeys(topic(metas[s].get("title")) for s, _ in src))
    title = x.title or f"🔁 {N['t']} · " + " · ".join(themes[:2])
    parts = {1: [], 2: [], 3: []}; C = {"v": 1, "tl": None, "kg": [], "ex": {}, "G": {}}; keys = []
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
    # ключи для домашнего теста
    with open(os.path.join(x.out, "keys_review.md"), "w", encoding="utf-8") as k:
        k.write(f"# Ключи урока-повторения · {title}\n\nОтветы — из уроков-источников (номера — новые).\n")
        for new, slug, n, E in keys:
            k.write(f"\n▶ **{new} {E.get('t', '')}** (из {slug}, {n})\n")
            for i, it in enumerate(E.get("a", []), 1):
                alt = f" (также: {' / '.join(it['alt'])})" if it.get("alt") else ""
                k.write(f"{i}. {it.get('a', '')}{alt}" + (f" — {it['n']}" if it.get("n") else "") + "\n")
    # выкладка
    rid = re.sub(r"_U\d+.*$", "", src[0][0]).split("_")[0] + "_R" + datetime.date.today().strftime("%m%d")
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
