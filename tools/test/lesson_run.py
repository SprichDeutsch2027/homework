#!/usr/bin/env python3
"""🧪 Прогон урока перед занятием (18.12, просьба преподавателя: «урок генерируется правильно, а на сайте что-то ломается»).

  python3 tools/test/lesson_run.py <адрес урока> [part1 part2 …] [--size 1440x900] [--json отчёт.json] [--quiet]

Открывает части урока в настоящей оболочке сайта (круг, play.js, site.js; Chrome через Playwright, файлы — с диска, сеть и облако не трогаются)
и делает то, что сделал бы ученик, — только ответами из ключа (check.json):
  • слово из рамки → в пропуск: есть ли в рамке слово для ответа, становится ли оно нужной формой, засчитывается ли;
  • ответ (и каждый вариант «также: …») → в пропуск: засчитывается ли;
  • кирпичики «собери предложение»: складывается ли из них ответ ключа (нет ли лишнего / недостающего), засчитывает ли оболочка;
  • выбор варианта: есть ли среди вариантов ответ ключа;
  • рамка: сколько слов осталось после верных ответов — совпадает ли с «два слова лишние» в задании;
  • текст: язык ученика (русский / украинский без букв другого), род в заданиях («ты забронировала», когда пол ученика не указан);
  • раскладка: ничего не вылезает за круг, нет пустых и слишком мелких кусков, нет ошибок JS.
Итог: ✗ — ученик ответит верно, а сайт не засчитает (или ответить нельзя) — чинить до урока; ⚠ — проверить глазами.
Выход 1, если есть ✗. tools/lesson_publish.py запускает прогон сам после выкладки части (СТОП при ✗; выложить как есть — --allow-run).
Нужны: playwright (python), /usr/bin/google-chrome. Ответы в отчёт не пишутся целиком только там, где без них не понять ошибку."""
import argparse, base64, functools, glob, json, mimetypes, os, re, sys
print = functools.partial(print, flush=True)
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
BASE = "http://site.test/homework/"
CYR_UK, CYR_RU = re.compile(r"[іїєґІЇЄҐ]"), re.compile(r"[ыэёъЫЭЁЪ]")
# род: глагол прошедшего времени женского рода, обращённый к ученику («ты забронировала», «Скажи, что опоздала», «как бы ты поступила»)
FEM_NOT = set("была дела сначала правила шкала начала зала мала сила пила игла стрела школа скала пчела стола села была тела земля метла".split())
RU_FEM = re.compile(r"\b([а-яё]{3,}(?:ла|лась))\b", re.I)
UK_FEM = re.compile(r"\b([а-яіїєґ']{3,}(?:ла|лася))\b", re.I)
PREP = set("у до от из без для около возле с со после против вместо кроме среди из-за біля від після проти замість крім серед".split())
YOU = re.compile(r"\b(ты|ти|тебе|тобі|себе|себя)\b", re.I)
IMPER = re.compile(r"^\s*[«(]?\s*[А-ЯЁІЇЄҐ][а-яёіїєґ']+(?:и|ій|ай|йте|ите|іть|ть)\b", re.I)


def dec(d, slug):
    x = 2166136261
    for c in ("sprich|" + slug).encode(): x = ((x ^ c) * 16777619) & 0xffffffff
    b = bytearray(base64.b64decode(d))
    for i in range(len(b)):
        x ^= (x << 13) & 0xffffffff; x ^= x >> 17; x ^= (x << 5) & 0xffffffff; b[i] ^= x & 255
    return json.loads(b.decode())


def page_text(html):
    h = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.S | re.I)
    h = re.sub(r"<!--.*?-->", " ", h, flags=re.S)
    h = re.sub(r"<(br|p|div|li|h\d)[^>]*>", "\n", h, flags=re.I)
    return re.sub(r"[ \t]+", " ", re.sub(r"<[^>]+>", " ", h))


def gender_hits(text, lang):
    """фразы, где ученику приписан женский род (пол не указан) — для автоисправления и отчёта"""
    rx = UK_FEM if lang == "uk" else RU_FEM; hits = []
    for sent in re.split(r"(?<=[.!?\n])\s+", text):
        if not re.search(r"[а-яёіїєґ]", sent, re.I): continue
        for m in rx.finditer(sent):
            w = m.group(1); wl = w.lower()
            if wl in FEM_NOT or len(wl) < 5 and wl != "була" or sent[m.end():m.end() + 3].startswith("(") : continue
            before = sent[:m.start()].split()[-5:]
            prev = before[-1].lower().strip(",") if before else ""
            if prev in PREP: continue                                    # «у вокзала», «до начала» — существительное, не глагол
            if any(YOU.fullmatch(b.strip(",.:;").lower()) for b in before) or (prev in ("что", "що", "как", "як") and IMPER.search(sent)):
                hits.append((w, sent.strip()[:120]))
    return hits


def fem_fix(w, lang):
    """забронировала → забронировал(а); записалась → записался(-ась); укр.: забронювала → забронював(-ла), записалася → записався(-лася)"""
    wl = w
    if lang == "uk":
        if wl.endswith("лася"): return wl[:-4] + "вся(-лася)" if wl[-5] in "аеиіоуя" else wl
        return wl[:-2] + "в(-ла)" if wl[-3] in "аеиіоуя" else wl[:-2] + "(-ла)"
    if wl.endswith("лась"): return wl[:-4] + "лся(-ась)"
    return wl[:-2] + "л(а)"


def fix_gender(html, lang):
    """автоисправление (lesson_publish.py): «ты забронировала» → «ты забронировал(а)», если пол ученика не указан.
    Слово меняется, только если все его появления на странице — обращения к ученику (иначе — только предупреждение)."""
    t = page_text(html); hits = gender_hits(t, lang); done = []
    for w in sorted(set(h[0] for h in hits)):
        n_all = len(re.findall(r"(?<![а-яёіїєґ'])" + re.escape(w) + r"(?![а-яёіїєґ'(])", t, re.I)); n_you = sum(1 for h in hits if h[0] == w)
        if n_all != n_you: continue
        fx = fem_fix(w, lang)
        if fx == w: continue
        html, k = re.subn(r"(?<![а-яёіїєґА-ЯЁІЇЄҐ'])" + re.escape(w) + r"(?![а-яёіїєґ'(])", fx, html)
        if k: done.append(f"{w} → {fx}")
    return html, done


def static_checks(slug, files, lang, sex):
    res = []
    for f in files:
        t = page_text(open(f, encoding="utf-8").read()); part = os.path.basename(f)[:-5]
        cyr = " ".join(x for x in re.findall(r"[^\n]*[а-яёіїєґ][^\n]*", t, re.I))
        if lang == "ru":
            bad = sorted(set(w for w in re.findall(r"\b\w*[іїєґ]\w*\b", cyr, re.I) if re.search(r"[а-яё]", w, re.I)))
            if bad: res.append((part, "warn", "текст", f"урок на русском, а в тексте украинские буквы: {', '.join(bad[:8])}"))
        elif lang == "uk":
            bad = sorted(set(w for w in re.findall(r"\b\w*[ыэёъ]\w*\b", cyr, re.I)))
            if bad: res.append((part, "warn", "текст", f"урок на украинском, а в тексте русские буквы: {', '.join(bad[:8])}"))
        if not sex:
            for w, s in gender_hits(t, lang):
                res.append((part, "warn", "род", f"пол ученика не указан, а в задании «{w}» (женский род): «{s}» → «{fem_fix(w, lang)}»"))
    return res


def run(slug, parts=None, size=(1440, 900), quiet=False, repo=None):
    from playwright.sync_api import sync_playwright
    REPO_ = repo or REPO
    d = os.path.join(REPO_, "lessons", slug)
    if not os.path.isdir(d): sys.exit(f"нет урока lessons/{slug}")
    meta = json.load(open(os.path.join(d, "meta.json"), encoding="utf-8"))
    files = [os.path.join(d, p + ".html") for p in (parts or ["part1", "part2", "part3", "part4"]) if os.path.exists(os.path.join(d, p + ".html"))]
    lang = meta.get("lang", "uk"); out = []
    out += static_checks(slug, files, lang, meta.get("sex"))
    has_key = os.path.exists(os.path.join(d, "check.json"))
    if not has_key: out.append(("урок", "warn", "", "нет check.json — онлайн-проверки нет, решать упражнения нечем (прогон — только раскладка)"))
    js = open(os.path.join(HERE, "lesson_run.js"), encoding="utf-8").read()
    lay = open(os.path.join(HERE, "ring_audit.py"), encoding="utf-8").read()
    LAY = re.search(r'JS = r"""(.*?)"""', lay, re.S).group(1); WAIT = re.search(r'WAIT = """(.*?)"""', lay, re.S).group(1)

    def route(r):
        u = r.request.url
        if u.startswith(BASE):
            p = u[len(BASE):].split("?")[0].split("#")[0]
            if p == "" or p.endswith("/"): p += "index.html"
            f = os.path.join(REPO_, p)
            if os.path.isfile(f): return r.fulfill(path=f, headers={"content-type": mimetypes.guess_type(f)[0] or "application/octet-stream"})
            return r.fulfill(status=404, body="nf")
        if "script.google.com" in u: return r.fulfill(status=200, body="{}", headers={"content-type": "application/json"})
        return r.abort()
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream"])
        for f in files:
            part = os.path.basename(f)[:-5]
            c = b.new_context(viewport={"width": size[0], "height": size[1]}); c.route("**/*", route)
            c.add_init_script(f"try{{localStorage.setItem('wr_ui_l','{lang}');localStorage.removeItem('sd_fx')}}catch(e){{}}")
            pg = c.new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
            try:
                pg.goto(BASE + f"lessons/{slug}/{part}.html?play=1"); pg.wait_for_timeout(2200)
                n = pg.evaluate("()=>window.__gm&&window.__gm.groups?window.__gm.groups.length:0")
            except Exception as e:
                out.append((part, "err", "", f"страница не открылась: {e}")); c.close(); continue
            if not n: out.append((part, "warn", "", "нет игрового режима (круга) — проверена только как страница")); c.close(); continue
            for i in range(n):
                try:
                    if not quiet: print(f"  … {part} упражнение {i + 1}/{n}", end="\r")
                    r = pg.evaluate(js + f"\n;Promise.race([lrGroup({i}), new Promise(r=>setTimeout(()=>r({{num:String(window.__gm.groups[{i}].num), res:[{{lv:'warn', it:'', msg:'прогон не уложился в 60 с — проверьте упражнение руками'}}]}}),60000))])")
                except Exception as e:
                    out.append((part, "warn", str(i), f"прогон упражнения сорвался: {str(e)[:160]}")); continue
                for x in r.get("res", []):
                    if not has_key and x["msg"].startswith("в ключе урока нет"): continue
                    out.append((part, x["lv"], f"{r['num']} {x['it']}".strip(), x["msg"]))
                # раскладка — на первом куске упражнения
                try:
                    pg.evaluate(f"()=>{{window.__gm.go({i}); if(window.__gm.groups[{i}].cks) window.__gm.ck(0)}}"); pg.wait_for_timeout(500); pg.evaluate(WAIT)
                    L = pg.evaluate(LAY)
                    if not L.get("skip"):
                        iss = []
                        if L["empty"] and not pg.evaluate("()=>[...document.querySelectorAll('.mi-b')].some(e=>e.getClientRects().length&&e.innerText.trim())"): iss.append("пусто")      # 24.12: «Три дубля» и «Угадай» (mind.js) лежат поверх карточки
                        badL = [b_ for b_ in L["bad"] if not b_.startswith("IMG@")]      # углы картинки «Расскажи по картинке» за овалом — так задумано
                        if badL: iss.append(f"за кругом: {', '.join(badL[:2])}")
                        if L["z"] <= .74: iss.append(f"мелко (z={L['z']})")
                        if iss: out.append((part, "warn", r["num"], "раскладка: " + " · ".join(iss)))
                except Exception: pass
            if errs: out.append((part, "err", "", "ошибки JS: " + " | ".join(sorted(set(errs))[:3])))
            c.close()
        b.close()
    ne = sum(1 for o in out if o[1] == "err"); nw = sum(1 for o in out if o[1] == "warn")
    print(f"🧪 Прогон урока {slug} ({', '.join(os.path.basename(f)[:-5] for f in files)}): ✗ {ne} · ⚠ {nw}")
    for part, lv, it, msg in out:
        if lv == "info" and quiet: continue
        print(f"  {'✗' if lv == 'err' else '⚠' if lv == 'warn' else '·'} {part} {it}: {msg}")
    if not ne and not nw: print("  всё засчитывается, раскладка в порядке")
    return out


def main():
    a = argparse.ArgumentParser(); a.add_argument("slug"); a.add_argument("parts", nargs="*")
    a.add_argument("--size", default="1440x900"); a.add_argument("--json"); a.add_argument("--quiet", action="store_true")
    x = a.parse_args()
    out = run(x.slug, x.parts or None, tuple(map(int, x.size.split("x"))), x.quiet)
    if x.json: json.dump([dict(part=o[0], lv=o[1], it=o[2], msg=o[3]) for o in out], open(x.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(1 if any(o[1] == "err" for o in out) else 0)


if __name__ == "__main__":
    main()
