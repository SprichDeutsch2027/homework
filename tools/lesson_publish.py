#!/usr/bin/env python3
"""Выкладывает урок на сайт (GitHub Pages): две части урока + ссылка на домашний тест. Ключи на сайт не идут.

Урок лежит в  lessons/<адрес>/ :  index.html (страница урока: части урока, Домашнее + «копировать ссылку»),
part1.html, part2.html (part3.html — у уроков из трёх частей; ещё одна часть — страница «Тренировка правил», флаг --drill), meta.json. Подходит для любых уроков немецкого и английского. Список уроков для главной — lessons.json в корне (новые сверху).
Адрес урока — только номер темы, уровень и дата (имя ученика не пишется никогда): de90_A2_2026-11-30.

1) Новая папка урока (обычно вместе с Частью 1) — скрипт сам выберет свободный адрес и напечатает ссылки:
   python3 tools/lesson_publish.py --repo homework_site --id de90 --level A2 --title "Fernsehen & Streaming · урок 8" \
       --stufe "Stufe 4 · A2.1" --lang uk --part1 part1.html --push
2) Дальше — в ту же папку. Адрес урока скрипт запоминает в site_lesson.json в текущей папке (вместе с --id),
   поэтому достаточно того же --id (или --slug из вывода шага 1):
   python3 tools/lesson_publish.py --repo homework_site --id de90 --part2 part2.html --push
   python3 tools/lesson_publish.py --repo homework_site --id de90 --hw-url <адрес теста от site_publish.py> --push
Домашний тест выкладывает навык ДЗ (site_publish.py) — отдельной страницей со своей ссылкой; здесь он только привязывается к уроку.
Повторная выкладка той же части заменяет её. Скрипт можно запускать из любой папки: --repo — клон хранилища сайта.
Внизу частей всех уроков — кнопки «← Часть N · Страница урока · Дальше: Часть N+1 / домашнее задание →»; они обновляются
при каждом запуске (появилось домашнее — кнопка появится); убрать — --nav off. У страниц DTZ своя кнопка «Дальше» — вторую не ставим.
Уроки DTZ (id на dtz) попадают и в раздел «Goethe» сайта (words/#/goethe, поле sec в lessons.json); другой урок туда — --sec goethe.
Только обновить кнопки готового урока: python3 tools/lesson_publish.py --repo homework_site --slug <адрес> --push
Онлайн-проверка (3.12): keys1.md / keys2.md (рядом с частями или в текущей папке) → check.json (tools/lesson_check.py) и meta.check — вошедший ученик
выполняет упражнения прямо на странице (панель «Грамматика задания» убрана 03.12; --grammar ни на что не влияет).
Ключевые слова урока (3.12): из keys1.md («Словарь коллажа» и «второго яруса») — в meta.json, поле words; по ним герой-подсказчик
на частях урока раз в 3 минуты показывает слово (site.js). keys1.md ищется рядом с --part1 и в текущей папке; другой файл — --keys1.
Прогон урока (18.12): после выкладки части скрипт сам открывает её в оболочке сайта (tools/test/lesson_run.py) и решает упражнения ответами ключа;
✗ (верный ответ не засчитается / в рамке нет нужного слова / из кирпичиков не собрать ключ) — СТОП до исправления, --allow-run — выложить как есть, --no-run — без прогона.
Пол ученика не указан (нет --sex f|m) — «ты забронировала» в заданиях само становится «забронировал(а)».
Тренировка правил (05.12): страница «одно упражнение — одно правило» идёт после последней части урока перед домашним — --part3 drill.html --drill
(у уроков из трёх частей — --part4 drill.html --drill); её ключи — keys3.md (keys4.md) или --keys3/--keys4. На странице урока у этой части подпись
«🎯 Тренировка правил». Доп. упражнения (интерактив, после сданной домашки) — --extra extra.html --extra-title "…" (страницу собирает tools/extra_build.py)."""
import hashlib, argparse, datetime, html, json, os, re, subprocess, sys

SITE = "https://sprichdeutsch2027.github.io/homework/"
L = {"uk": {"back": "Уроки", "part": "Частина", "parts": "Сторінка уроку",
            "hw": "Домашнє завдання", "hws": "Тест — результат одразу йде викладачеві", "soon": "скоро", "copy": "🔗 Копіювати", "copied": "Скопійовано ✓",
            "open": "Відкрити", "page": "Сторінка уроку", "next": "Далі", "hw_next": "Далі: домашнє завдання →", "extra": "Додатково", "read": "Читай далі: текст і слова до теми, 7–10 хвилин", "talk": "Розмова голосом з героєм уроку, 5 хвилин", "drill": "🎯 Тренування правил"},
     "ru": {"back": "Уроки", "part": "Часть", "parts": "Страница урока",
            "hw": "Домашнее задание", "hws": "Тест — результат сразу уходит преподавателю", "soon": "скоро", "copy": "🔗 Копировать", "copied": "Скопировано ✓",
            "open": "Открыть", "page": "Страница урока", "next": "Дальше", "hw_next": "Дальше: домашнее задание →", "extra": "Дополнительно", "read": "Читай дальше: текст и слова к теме, 7–10 минут", "talk": "Разговор голосом с героем урока, 5 минут", "drill": "🎯 Тренировка правил"}}


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)


def site_js_tag(repo, up):
    iv = os.path.join(repo, "index.html")
    m = re.search(r"site\.js\?v=(\w+)", open(iv, encoding="utf-8").read()) if os.path.exists(iv) else None
    return f'<script src="{up}site.js' + (f"?v={m.group(1)}" if m else "") + '" defer></script>'


def prep_page(src, repo):
    """Страница урока для учеников: без плана в комментарии, без поисковиков, с общей шапкой сайта."""
    page = open(src, encoding="utf-8").read()
    page = re.sub(r"<!--(?:(?!-->).)*?(ПЛАН|PLAN|plan\.md|thought_process)(?:(?!-->).)*?-->", "", page, flags=re.S)
    if re.search(r"<!--(?:(?!-->).)*(Ключ|KEYS|keys\d?\.md)", page, re.S):
        sys.exit(f"{src}: в странице есть комментарий с ключами — ключи на сайт не кладём; убери его")
    if 'name="robots"' not in page:
        page = re.sub(r"<head([^>]*)>", r'<head\1><meta name="robots" content="noindex, nofollow">', page, count=1)
    # 27.12 (преподаватель: «Добавить»): без viewport телефон считает экран 980 px — урок мелкий и обрезан по бокам
    if not re.search(r'name=["\']viewport', page):
        page = re.sub(r"(<meta charset=[^>]*>)", r'\1<meta name="viewport" content="width=device-width, initial-scale=1">', page, count=1, flags=re.I) if re.search(r"<meta charset=", page, re.I) \
            else re.sub(r"<head([^>]*)>", r'<head\1><meta name="viewport" content="width=device-width, initial-scale=1">', page, count=1)
    # 21.12 (преподаватель: «почему 1.1 не в круге», en29_U14): у коллажа не было ширины — шаблон English US 3.0 стилизует только .pic img,
    # картинка вставала в натуральную ширину 1344 px, ringFit считал блок «широким» и показывал 1.1 листом. Нет правила .collage — добавляем.
    if 'class="collage"' in page and not re.search(r"\.collage\s*\{", page):
        page = page.replace("</style>", "img.collage{display:block;width:100%;height:auto}</style>", 1)
    # 22.12 (скриншоты преподавателя, de96_U14 1.6): поле ответа отдельным абзацем — в круге пустая точка; ставим его в свой пункт
    from answer_line import join_answer_lines
    page, n_, odd_ = join_answer_lines(page)
    if n_: print(f"Поле ответа перенесено в свой пункт: {n_} ({os.path.basename(src)})")
    if odd_: print(f"⚠ {os.path.basename(src)}: поля ответа стоят столбиком после пунктов — поставь каждое в <p> своего пункта: {odd_}")
    # 22.12 (решение преподавателя): «Расскажи по картинке» в Части 3 — вопросы и варианты на изучаемом языке, на L1 только задание
    for m_ in re.finditer(r'<span class="num">(3\.\d+)</span>(.*?)(?=<span class="num">|$)', re.sub(r"data:[^\"']{40,}", "", page), re.S):
        if not re.search(r"картин|picture|Bild", m_.group(2)[:200], re.I): continue
        cyr_ = [t_ for t_ in (re.sub(r"<[^>]+>", " ", x_).strip() for x_ in re.findall(r'<p[^>]*>\s*<span class="n">.*?</p>', m_.group(2), re.S)) if re.search(r"[а-яёіїєґ]", t_, re.I)]
        if cyr_: print(f"⚠⚠ {os.path.basename(src)} {m_.group(1)}: вопросы к картинке не на изучаемом языке — переведи и выложи снова: " + " | ".join(re.sub(r"\s+", " ", t_)[:70] for t_ in cyr_))
    try:                                    # 12.12: слой interact.py — изменения собеседника на месте, без «мигания» (tools/ia_soft.py)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from ia_soft import soft_fix; page = soft_fix(page)
    except Exception as e: print("ia_soft:", e)
    if "site.js" not in page:
        tag = site_js_tag(repo, "../../"); i = page.rfind("</body>")
        page = page[:i] + tag + page[i:] if i >= 0 else page + tag
    from sd_boot import add_boot            # 14.12: заслон от вспышки старого дизайна (tools/sd_boot.py)
    return add_boot(page)


NAV_CSS = (".lnav{display:flex;flex-wrap:wrap;gap:10px;justify-content:center;margin:28px 0 6px}"
           ".lnav a{display:inline-block;padding:11px 20px;border-radius:22px;font:600 16px 'Golos Text',system-ui,sans-serif;"
           "text-decoration:none;border:2px solid var(--acc,#7357F6);color:var(--acc,#7357F6);background:#fff}"
           ".lnav a.next{background:var(--acc,#7357F6);color:#fff}.lnav a:hover{filter:brightness(.95)}@media print{.lnav{display:none}}")


def nav_on(meta):
    """Кнопки перехода между страницами урока — у всех уроков немецкого и английского (просьба преподавателя); убрать — --nav off."""
    return bool(meta.get("nav", True))


def is_goethe(meta):
    """Уроки курса DTZ (и другие экзаменационные) живут в разделе «Goethe» сайта: id или адрес на dtz, либо --sec goethe."""
    if meta.get("sec"): return meta["sec"] == "goethe"
    return str(meta.get("id") or meta.get("slug", "")).lower().startswith("dtz")


def nav_block(meta, n):
    """Кнопки внизу части n: ← предыдущая часть · страница урока · дальше (следующая часть или домашнее задание)."""
    t = L[meta.get("lang", "uk")]; e = html.escape
    parts = [k for k in (1, 2, 3, 4) if meta.get(f"part{k}")]
    prev = [k for k in parts if k < n]; nxt = [k for k in parts if k > n]
    a = []
    if prev: a.append(f'<a href="part{prev[-1]}.html">← {t["part"]} {prev[-1]}</a>')
    a.append(f'<a href="./">{t["page"]}</a>')
    if nxt: a.append(f'<a class="next" href="part{nxt[0]}.html">{t["next"]}: {t["part"]} {nxt[0]} →</a>')
    elif meta.get("hw"): a.append(f'<a class="next" href="{e(meta["hw"])}">{t["hw_next"]}</a>')
    return f'<!--lnav--><style>{NAV_CSS}</style><nav class="lnav">{"".join(a)}</nav><!--/lnav-->'


def apply_nav(d, meta):
    """Ставит (или обновляет) кнопки во всех выложенных частях урока: домашнее и новые части появляются в кнопках сами."""
    done = []
    for k in (1, 2, 3, 4):
        fp = os.path.join(d, f"part{k}.html")
        if not os.path.exists(fp): continue
        page = open(fp, encoding="utf-8").read()
        page = re.sub(r"<!--lnav-->.*?<!--/lnav-->", "", page, flags=re.S)
        if nav_on(meta) and 'class="ex nav"' not in page:   # у страниц DTZ своя кнопка «Дальше» (render_dtz.py --next-url)
            blk = nav_block(meta, k)
            i = page.rfind('<div class="foot"')
            if i < 0: i = page.rfind("</body>")
            page = page[:i] + blk + page[i:] if i >= 0 else page + blk
            done.append(k)
        open(fp, "w", encoding="utf-8").write(page)
    for x in meta.get("extra", []):   # дополнительные страницы: одна кнопка «Страница урока»
        fp = os.path.join(d, x["file"])
        if not os.path.exists(fp): continue
        page = re.sub(r"<!--lnav-->.*?<!--/lnav-->", "", open(fp, encoding="utf-8").read(), flags=re.S)
        if nav_on(meta):
            t = L[meta.get("lang", "uk")]
            blk = f'<!--lnav--><style>{NAV_CSS}</style><nav class="lnav"><a href="./">{t["page"]}</a></nav><!--/lnav-->'
            i = page.rfind('<div class="foot"')
            if i < 0: i = page.rfind("</body>")
            page = page[:i] + blk + page[i:] if i >= 0 else page + blk
        open(fp, "w", encoding="utf-8").write(page)
    return done


def lesson_index(meta, repo):
    t = L[meta.get("lang", "uk")]; e = html.escape
    def card(n, key, title, sub, href, cls=""):
        if not href:
            return f'<div class="part off {cls}"><span class="n">{n}</span><span class="tx"><b>{title}</b>{f"<small>{sub}</small>" if sub else ""}</span><em>{t["soon"]}</em></div>'
        return (f'<div class="part {cls}"><a class="go" href="{e(href)}"><span class="n">{n}</span><span class="tx"><b>{title}</b>{f"<small>{sub}</small>" if sub else ""}</span></a>'
                f'<button type="button" class="cp" data-href="{e(href)}">{t["copy"]}</button></div>')
    sub = " · ".join(x for x in (meta.get("stufe"), meta.get("date_h")) if x)
    return f"""<!DOCTYPE html>
<html lang="{meta.get('lang', 'uk')}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>{e(meta['title'])}</title>
<link rel="stylesheet" href="../../fonts/fonts.css?v=1">
<style>
:root{{--ink:#1C2238;--mute:#636A82;--paper:#F4F5F9;--line:#E2E5EE;--hw:#7357F6}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16.5px/1.5 'Onest',system-ui,-apple-system,"Segoe UI",sans-serif;-webkit-font-smoothing:antialiased}}
main{{max-width:720px;margin:0 auto;padding:18px 18px 110px}}
.crumb a{{color:var(--hw);text-decoration:none;font-weight:600}}.crumb a:hover{{text-decoration:underline}}
h1{{font:700 clamp(28px,5.6vw,44px)/1.08 'Unbounded','Onest',sans-serif;letter-spacing:-.03em;margin:14px 0 6px;text-wrap:balance}}
.meta{{color:var(--mute);margin:0 0 26px}}
.part{{display:flex;align-items:center;gap:10px;background:#fff;border:1px solid var(--line);border-radius:22px;padding:8px 10px 8px 8px;margin:0 0 12px}}
.go{{flex:1;display:flex;align-items:center;gap:14px;text-decoration:none;color:inherit;padding:8px;border-radius:16px;min-width:0}}
.go:hover{{background:#F5F3FF}}.go:focus-visible,.cp:focus-visible{{outline:3px solid var(--hw);outline-offset:2px}}
.n{{flex:none;width:46px;height:46px;border-radius:14px;display:grid;place-items:center;background:#EEEAFE;color:var(--hw);font:700 19px 'Unbounded',sans-serif}}
.hw .n{{background:var(--hw);color:#fff}}
.tx b{{display:block;font-size:18px;line-height:1.25}}.tx small{{display:block;color:var(--mute);font-size:14px}}
.cp{{flex:none;border:1px solid var(--line);background:#fff;border-radius:12px;padding:9px 12px;font:600 13.5px 'Onest',sans-serif;color:var(--ink);cursor:pointer}}
.cp:hover{{border-color:var(--hw);color:var(--hw)}}.cp.ok{{background:#EAF8F2;border-color:#0E9F78;color:#0E7A5C}}
.off{{opacity:.55}}.off em{{font-style:normal;color:var(--mute);font-size:14px;margin-right:8px}}.off .n{{background:#EEF0F5;color:var(--mute)}}
@media(max-width:520px){{.part{{flex-wrap:wrap}}.cp{{margin:0 8px 6px auto}}}}
</style></head>
<body><main>
<p class="crumb"><a href="{'../../words/#/goethe' if is_goethe(meta) else '../../index.html#hw'}">← {'Goethe' if is_goethe(meta) else t['back']}</a></p>
<h1>{e(meta['title'])}</h1><p class="meta">{e(sub)}</p>
{"".join(card(i, f"p{i}", f"{t['part']} {i}", t["drill"] if meta.get("drill") == i else "", meta.get(f'part{i}') and f'part{i}.html') for i in range(1, meta.get('nparts', 2) + 1))}
{"".join(card("+", "x", e(x["title"]), t["extra"], x["file"]) for x in meta.get("extra", []))}
{card("📚", "r", e(meta["read"]["t"]), t["read"], "../../lesen.html?l=" + meta["slug"]) if meta.get("read") else ""}
{card("💬", "t", e(meta["talk"]["t"]), t["talk"], "../../talk.html?l=" + meta["slug"]) if meta.get("talk") else ""}
{card('✓', "hw", t['hw'], t['hws'], meta.get('hw'), 'hw')}
</main>
<script>document.querySelectorAll(".cp").forEach(b=>b.onclick=async()=>{{const u=new URL(b.dataset.href,location.href).href,t=b.textContent;
try{{await navigator.clipboard.writeText(u)}}catch(e){{const i=document.createElement("input");i.value=u;document.body.appendChild(i);i.select();document.execCommand("copy");i.remove()}}
b.textContent={json.dumps(t['copied'])};b.classList.add("ok");setTimeout(()=>{{b.textContent=t;b.classList.remove("ok")}},1800)}})</script>
{site_js_tag(repo, "../../")}</body></html>
"""


def keys_words(path):
    """Ключевые слова урока для героя-подсказчика на сайте (site.js, 3.12): «Словарь коллажа» и «Словарь второго яруса» из «Ключей 1».
    В meta.json идут только слово, справка, перевод и пример — ответы упражнений (остальные ключи) на сайт не попадают."""
    t = open(path, encoding="utf-8").read(); out = []
    for kind, rx in (("c", r"Слов(?:арь|ник)\s+кол+аж"), ("s", r"Слов(?:арь|ник)\s+(?:второго\s+яруса|другого\s+ярусу)")):
        # 16.12 (урок «Am Flughafen · 13»): между заголовком и таблицей бывает строка-пояснение — пропускаем до 3 таких строк (но не чужой «Словарь …»)
        m = re.search(r"^[^\n|]*" + rx + r"[^\n]*\n+(?:(?!\||[^\n]*Слов(?:арь|ник))[^\n]*\n+){0,3}((?:\|.*(?:\n|$))+)", t, re.M | re.I)
        if not m: continue
        rows = [[re.sub(r"[*`]", "", c).strip() for c in r.strip().strip("|").split("|")] for r in m.group(1).strip().splitlines()]
        head = [h.lower() for h in rows[0]]
        def col(test):
            return next((i for i, h in enumerate(head) if test(h)), None)
        i_tr = col(lambda h: re.match(r"перев|перекл", h) and not re.search(r"пример|приклад", h))
        i_ex = col(lambda h: re.match(r"пример|приклад", h))
        i_ext = col(lambda h: re.search(r"(перевод|переклад)\s+(пример|приклад)", h))
        for r in rows[1:]:
            if not r or set("".join(r)) <= set("-: "): continue
            w, _, f = r[0].partition(", ")
            g = lambda i: r[i] if i is not None and i < len(r) else ""
            if w and g(i_tr): out.append({k: v for k, v in (("w", w.strip()), ("f", f.strip()), ("tr", g(i_tr)), ("ex", g(i_ex)), ("ext", g(i_ext)), ("k", kind)) if v})
    return out


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # lesson_check.py рядом


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--repo", required=True); a.add_argument("--site", default=SITE)
    a.add_argument("--slug"); a.add_argument("--id"); a.add_argument("--level", default=""); a.add_argument("--title", default="")
    a.add_argument("--stufe", default=""); a.add_argument("--lang", choices=["uk", "ru"])
    a.add_argument("--part1"); a.add_argument("--part2"); a.add_argument("--part3"); a.add_argument("--part4"); a.add_argument("--hw-url")
    a.add_argument("--drill", action="store_true", help="выкладываемая часть (--part3 или --part4) — страница «Тренировка правил»: подпись на странице урока")
    a.add_argument("--extra", help="дополнительная страница к уроку (доп. упражнения): на странице урока — карточка «+» после частей")
    a.add_argument("--extra-title", default="", help="название дополнительной страницы на карточке; та же — заменяет прежнюю")
    a.add_argument("--talk", help="💬 «Розмова»: talk.json (tools/talk_build.py); mp3 — из папки talk_audio рядом с ним")
    a.add_argument("--again", help="🏺 новые предложения к пунктам 2.1–2.2 домашнего теста: again.json (tools/again_build.py)")
    a.add_argument("--read", help="📚 «Читай далі»: read.json (tools/read_build.py); mp3 — из папки read_audio рядом с ним")
    a.add_argument("--extra-open", action="store_true", help="дополнительная страница открыта всем, без замка «после домашки» (meta.extra[].open)")
    a.add_argument("--state", default="site_lesson.json", help="где запомнить адрес урока между частями (в текущей папке)")
    a.add_argument("--nav", choices=["on", "off"], help="кнопки перехода между частями и к домашнему (по умолчанию on у всех уроков)")
    a.add_argument("--sec", choices=["lessons", "goethe"], help="раздел сайта: уроки DTZ (id на dtz) — сами в «Goethe»")
    a.add_argument("--keys1", help="«Ключи 1» урока (keys1.md): ключевые слова (Словарь коллажа и второго яруса) → meta.json для героя-подсказчика; без флага ищем keys1.md рядом с --part1 и в текущей папке")
    a.add_argument("--allow-bank", dest="allow_bank", action="store_true", help="выложить, даже если ответ пропуска не из рамки слов (18.12: ⚠⚠ РАМКА)")
    a.add_argument("--allow-bad-pairs", dest="allow_bad_pairs", action="store_true", help="выложить, даже если у сопоставления нет пар «номер — буква» (в видеоуроке пары не будут листаться)")
    a.add_argument("--keys2", help="«Ключи 2» (keys2.md): ответы упражнений части 2 → check.json для онлайн-проверки; без флага ищем рядом с частью и в текущей папке")
    a.add_argument("--keys3", help="ключи части 3 (keys3.md): у урока из двух частей — «Тренировка правил»"); a.add_argument("--keys4", help="ключи части 4 (keys4.md)")
    a.add_argument("--grammar", default="", help="ключевая грамматика урока для панели «Грамматика задания», если нет plan.md: «G09»")
    a.add_argument("--for", dest="for_nicks", default="", help="ники учеников через запятую: урок встаёт у них в «Мои уроки» с пометкой «назначено» (в lessons.json — только хеши ников); добавляется к прежним")
    a.add_argument("--for-clear", action="store_true", help="снять все назначения урока (можно вместе с --for: заменить список)")
    a.add_argument("--words2", help="слова урока для тренажёра: строки «слово | перевод на украинский | перевод на русский» (сокращённый сценарий 11.12) → meta.words2")
    a.add_argument("--sex", choices=["f", "m"], help="пол ученика (если известен): тогда «ты забронировала» в заданиях не исправляется на «забронировал(а)»")
    a.add_argument("--allow-run", dest="allow_run", action="store_true", help="выложить, даже если прогон урока в оболочке нашёл ✗ (18.12, tools/test/lesson_run.py)")
    a.add_argument("--no-run", dest="no_run", action="store_true", help="не запускать прогон урока в оболочке")
    a.add_argument("--push", action="store_true")
    x = a.parse_args()
    site = x.site.rstrip("/") + "/"
    if not os.path.isdir(os.path.join(x.repo, ".git")): sys.exit(f"{x.repo}: это не клон хранилища сайта")
    if x.push: git(x.repo, "pull", "--rebase", "-q")
    base = os.path.join(x.repo, "lessons"); os.makedirs(base, exist_ok=True)
    today = datetime.date.today()
    st = json.load(open(x.state, encoding="utf-8")) if os.path.exists(x.state) else {}
    if not x.slug and x.id and st.get("id") == x.id and os.path.isdir(os.path.join(base, st.get("slug", "-"))): x.slug = st["slug"]
    if x.slug:
        slug = x.slug
        if not os.path.isdir(os.path.join(base, slug)): sys.exit(f"нет урока lessons/{slug} — для нового урока не пиши --slug")
    else:
        if not (x.id and x.title): sys.exit("для нового урока нужны --id и --title")
        stem = re.sub(r"[^A-Za-z0-9_-]+", "-", f"{x.id}_{x.level}_{today.isoformat()}".replace("__", "_")).strip("-_")
        slug, n = stem, 2
        while os.path.exists(os.path.join(base, slug)): slug = f"{stem}_{n}"; n += 1
        os.makedirs(os.path.join(base, slug))
    d = os.path.join(base, slug); mp = os.path.join(d, "meta.json")
    meta = json.load(open(mp, encoding="utf-8")) if os.path.exists(mp) else {"slug": slug, "date": today.isoformat(), "date_h": today.strftime("%d.%m.%Y")}
    for k in ("id", "level", "title", "stufe", "lang"):
        if getattr(x, k): meta[k] = getattr(x, k)
    meta.setdefault("lang", "uk")
    if x.sex: meta["sex"] = x.sex
    for part in ("part1", "part2", "part3", "part4"):
        src = getattr(x, part)
        if src:
            pg_ = prep_page(src, x.repo)
            if not meta.get("sex"):         # 18.12 (скриншот преподавателя): пол ученика не указан — «ты забронировала» → «ты забронировал(а)»
                try:
                    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "test")); from lesson_run import fix_gender
                    pg_, fx_ = fix_gender(pg_, meta.get("lang", "uk"))
                    if fx_: print(f"Род в заданиях ({part}, пол ученика не указан): " + "; ".join(fx_))
                except Exception as e: print("род:", e)
            open(os.path.join(d, part + ".html"), "w", encoding="utf-8").write(pg_); meta[part] = True
            if x.drill and part in ("part3", "part4"): meta["drill"] = int(part[-1])
    # 23.12 (решение преподавателя «улучшай везде»): упражнения Частей 1–2 — по правилам учебников (tools/uebungen/REGELN.md); только подсказка, выкладку не останавливает
    if (x.part1 or x.part2) and meta.get("date", "") >= "2026-12-24" and not re.match(r"(gb|msa|rsa)", str(meta.get("id", ""))):
        ps_ = [os.path.join(d, q + ".html") for q in ("part1", "part2", "part3") if os.path.exists(os.path.join(d, q + ".html"))]
        lv_ = "Starter" if "starter" in (str(meta.get("level", "")) + str(meta.get("stufe", ""))).lower() else str(meta.get("level") or "A2")
        r_ = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "uebungen", "ex_lint.py"), *ps_, "--level", lv_]
                            + (["--exam"] if re.match(r"(dtz|epd|a2_|bd)", str(meta.get("id", ""))) else []), capture_output=True, text=True)
        if "✗" in r_.stdout and not r_.stdout.rstrip().endswith("✗ 0 · ⚠ 0"):
            print("Упражнения по правилам учебников (tools/uebungen/REGELN.md) — «✗» исправь на странице и в ключах и выложи снова той же командой:\n" + r_.stdout.rstrip())
    if x.read:      # 23.12: текст после урока — страница lesen.html?l=<slug>
        import read_build, glob as g_, shutil
        rd = json.load(open(x.read, encoding="utf-8")); E_, W_ = read_build.lint(rd, [w["w"] for w in meta.get("words") or []])
        for m_ in E_ + W_: print("  ⚠ Читай далі:", m_)
        if E_: sys.exit("Читай далі: исправь ошибки в " + x.read)
        json.dump(rd, open(os.path.join(d, "read.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        for f_ in g_.glob(os.path.join(d, "read_*.mp3")): os.remove(f_)
        A_ = [os.path.join(os.path.dirname(os.path.abspath(x.read)), "read_audio", f"read_{i}.mp3") for i in range(1, len(rd["p"]) + 1)]; n_ = 0
        for f_ in A_:
            if not os.path.exists(f_): break
            shutil.copy(f_, d); n_ += 1
        if n_ < len(A_): print(f"  Читай далі: озвучит GitHub новым голосом после публикации (≈15 минут), пока — голос браузера")
        meta["read"] = {"t": rd["title"], "a": n_, "v": (meta.get("read") or {}).get("v", 0) + 1}
    if x.talk:      # 24.12: разговор с героем урока — страница talk.html?l=<slug>
        import talk_build, glob as g_, shutil
        td = json.load(open(x.talk, encoding="utf-8")); E_, W_ = talk_build.lint(td, [w["w"] for w in meta.get("words") or []])
        for m_ in E_ + W_: print("  ⚠ Розмова:", m_)
        if E_: sys.exit("Розмова: исправь ошибки в " + x.talk)
        json.dump(td, open(os.path.join(d, "talk.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        for f_ in g_.glob(os.path.join(d, "talk_*.mp3")): os.remove(f_)
        A_ = [os.path.join(os.path.dirname(os.path.abspath(x.talk)), "talk_audio", i_["id"] + ".mp3") for i_ in talk_build.audio(td)["items"]]; ok_ = all(map(os.path.exists, A_))
        if ok_: [shutil.copy(f_, d) for f_ in A_]
        else: print(f"  Розмова: озвучит GitHub новым голосом после публикации, пока — голос браузера")
        meta["talk"] = {"t": td["title"], "a": len(A_) if ok_ else 0, "v": (meta.get("talk") or {}).get("v", 0) + 1}
    if x.again:     # 24.12: новые предложения на то же правило — «Золоті шви» (naht.html, mind.js)
        import again_build
        ad = json.load(open(x.again, encoding="utf-8")); E_, W_ = again_build.lint(ad)
        for m_ in E_ + W_: print("  ⚠ again.json:", m_)
        if E_: sys.exit("again.json: исправь ошибки")
        json.dump(ad, open(os.path.join(d, "again.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    if x.extra:
        ex = meta.setdefault("extra", [])
        title = x.extra_title or os.path.splitext(os.path.basename(x.extra))[0]
        old = next((y for y in ex if y["title"] == title), None)
        if not old: old = {"file": f"extra{len(ex) + 1}.html", "title": title}; ex.append(old)
        if x.extra_open: old["open"] = True
        open(os.path.join(d, old["file"]), "w", encoding="utf-8").write(prep_page(x.extra, x.repo))
    kp = x.keys1 or next((c for c in ([os.path.join(os.path.dirname(os.path.abspath(x.part1)), "keys1.md")] if x.part1 else []) + ["keys1.md"] if os.path.exists(c)), None)
    if kp:
        kw = keys_words(kp)
        if kw: meta["words"] = kw; print(f"Слова урока для подсказок: {len(kw)} (из {kp})")
        elif x.keys1: print(f"{kp}: не нашёл «Словарь коллажа» — слова для подсказок не записаны")
        if kw and not any(w.get("k") == "c" for w in kw):      # 16.12: раньше молчал — на сайте коллаж не резался на карточки
            print(f"⚠️ {kp}: таблица «Словарь коллажа» не найдена — коллаж на сайте возьмёт слова из списка «На сайт» (words2), без примеров. Проверьте, что таблица стоит прямо под заголовком.")
    # ✏️ онлайн-проверка упражнений (3.12): ответы из keys1.md / keys2.md → lessons/<адрес>/check.json (зашифрован). Грамматика заданий — всем;
    # правильные ответы, пояснения и образцы site.js показывает вошедшему ученику только после сданной домашки урока (все разделы)
    dirs = [os.path.dirname(os.path.abspath(getattr(x, p))) for p in ("part1", "part2", "part3", "part4") if getattr(x, p)] + ["."]
    look = lambda name, given: given or next((os.path.join(q, name) for q in dirs if os.path.exists(os.path.join(q, name))), None)
    ks = [k for k in (look("keys1.md", x.keys1), look("keys2.md", x.keys2), look("keys3.md", x.keys3), look("keys4.md", x.keys4)) if k]
    # правило преподавателя (3.12): каждый выложенный урок — с ключами (онлайн-проверка, ключи после домашки); нет файла ключей — громко
    for part, kn in (("part1", "keys1.md"), ("part2", "keys2.md"), ("part3", "keys3.md"), ("part4", "keys4.md")):
        if getattr(x, part) and not look(kn, getattr(x, "keys" + part[-1])):
            print(f"⚠⚠ НЕТ КЛЮЧЕЙ: {kn} не найден — у {part} на сайте не будет онлайн-проверки, ключей и грамматики заданий. "
                  f"Сохрани «Ключи» этой части в {kn} рядом с {part}.html и повтори команду (или: --id <id> --keys1 keys1.md --keys2 keys2.md --push).")
    if ks:
        import lesson_check as LC
        cp = os.path.join(d, "check.json"); old = {}
        plan = "".join(open(q, encoding="utf-8").read() for q in [look("plan.md", None)] if q) + ("\nkey_grammar " + x.grammar if x.grammar else "")
        try:
            if os.path.exists(cp): old = LC.decode(json.load(open(cp, encoding="utf-8")), slug)
        except Exception: old = {}
        pages = [open(os.path.join(d, f"part{i}.html"), encoding="utf-8").read() for i in (1, 2, 3, 4) if os.path.exists(os.path.join(d, f"part{i}.html"))]
        obj, warn = LC.build([open(k, encoding="utf-8").read() for k in ks], "en" if re.match(r"(en|be)\d", slug) else "de", plan, pages)
        if old.get("ex"): obj["ex"] = dict(old["ex"], **obj["ex"]); obj["G"] = dict(old.get("G", {}), **obj["G"]); obj["kg"] = obj["kg"] or old.get("kg", [])
        if old.get("col") and not obj.get("col"): obj["col"] = old["col"]
        json.dump(LC.encode(obj, slug), open(cp, "w", encoding="utf-8")); meta["check"] = True
        print(f"Онлайн-проверка: {len(obj['ex'])} упражнений (check.json); грамматика урока: {', '.join(obj['kg']) or '—'}")
        for w in warn: print("  ⚠", w)
        # 16.12 (просьба преподавателя): сопоставление без пар «номер → буква» в видеоуроке не делится на страницы и не листается дальше — не выкладываем
        badp = [w for w in warn if w.startswith("⚠⚠ ПАРЫ")]
        if badp and not getattr(x, "allow_bad_pairs", False):
            sys.exit("СТОП: ключ сопоставления без пар «номер — буква» (" + "; ".join(w.split(":")[0].replace("⚠⚠ ПАРЫ ", "") for w in badp) + ").\n"
                     "Допиши в keysN.md у этого упражнения первой строкой «1d, 2a, 3h, …» (и «Лишние: …») и повтори команду. "
                     "Выложить как есть: --allow-bad-pairs.")
        # 18.12 (скриншот преподавателя, de10_U7 1.5): ответ пропуска не из рамки — ученик не может ответить, в видеоуроке «съедаются» нужные слова рамки
        badb = [w for w in warn if w.startswith("⚠⚠ РАМКА")]
        if badb and not getattr(x, "allow_bank", False):
            sys.exit("СТОП: ответ не из рамки слов (" + "; ".join(w.split(":")[0].replace("⚠⚠ РАМКА ", "") for w in badb) + ").\n"
                     "Поправь страницу (в рамке — слово, форма которого стоит в ответе) или пункт и ключ, и повтори команду. "
                     "Выложить как есть: --allow-bank.")
    meta["nparts"] = max([2] + [int(k[-1]) for k in ("part1", "part2", "part3", "part4") if meta.get(k)])
    if x.hw_url:
        if not x.hw_url.startswith(site): sys.exit(f"адрес теста {x.hw_url} не на сайте {site}")
        meta["hw"] = x.hw_url
    if x.nav: meta["nav"] = x.nav == "on"
    if x.sec: meta["sec"] = x.sec
    elif is_goethe(meta): meta["sec"] = "goethe"
    if x.for_clear: meta.pop("for", None)
    if x.for_nicks.strip():   # назначение по нику: хеш, как myHash() в index.html, — ники учеников в открытый lessons.json не пишутся
        hs = [hashlib.sha256(("sd-for|" + n.strip().lower()).encode("utf-8")).hexdigest()[:12] for n in x.for_nicks.split(",") if n.strip()]
        meta["for"] = sorted(set(meta.get("for", [])) | set(hs))
        print("Назначено:", ", ".join(n.strip() for n in x.for_nicks.split(",") if n.strip()), f"(всего назначений у урока: {len(meta['for'])})")
    if x.words2 and os.path.exists(x.words2):   # 11.12: перевод слов урока на оба языка — для тренажёра (tools/lx_trainer_build.py)
        w2 = []
        for ln in open(x.words2, encoding="utf-8"):
            p = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(p) >= 3 and p[0] and not p[0].startswith("#"): w2.append({"w": p[0], "uk": p[1], "ru": p[2]})
        if w2: meta["words2"] = w2; print(f"Слова для тренажёра (uk + ru): {len(w2)}")
    nav = apply_nav(d, meta)
    json.dump(meta, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from sd_boot import add_boot
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(add_boot(lesson_index(meta, x.repo)))
    # список уроков для главной
    lp = os.path.join(x.repo, "lessons.json")
    ls = json.load(open(lp, encoding="utf-8")) if os.path.exists(lp) else []
    ls = [l for l in ls if l.get("slug") != slug]
    ls.insert(0, {k: meta.get(k) for k in ("slug", "title", "stufe", "level", "date", "date_h", "lang", "part1", "part2", "part3", "part4", "hw", "sec", "for", "read", "talk") if meta.get(k) is not None})
    ls.sort(key=lambda l: l.get("date", ""), reverse=True)
    json.dump(ls, open(lp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    if meta.get("id"): json.dump({"id": meta["id"], "slug": slug}, open(x.state, "w", encoding="utf-8"))
    url = f"{site}lessons/{slug}/"
    # новые предложения частей урока → пакет для разбора «Структура · Варианты · Тренировка» (tools/sx_new.py; разбирает сессия урока)
    parts = [os.path.join(d, p + ".html") for p in ("part1", "part2", "part3", "part4") if getattr(x, p)]
    if parts and os.path.exists(os.path.join(x.repo, "tools", "sx_new.py")):
        subprocess.run([sys.executable, os.path.join(x.repo, "tools", "sx_new.py"), "--name", re.sub(r"[^\w-]+", "_", meta.get("id") or slug) + "_" + "_".join(os.path.basename(p)[:5] for p in parts), *parts])
    # 23.12: сколько раз ученик встречает слова урока и сколько слов прошлого урока вернулось — подсказка для следующей части (tools/lexicon/word_count.py)
    if parts and meta.get("words"):
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lexicon")); import word_count
            r_ = word_count.report(d)
            if r_: print("Встречи со словами (подсказка, в чат не выводить):\n  " + "\n  ".join(r_))
        except Exception as e: print("встречи со словами:", e)
    if x.part3 and not meta.get("read") and meta.get("date", "") >= "2026-12-24" and meta.get("sec") != "goethe" and not re.match(r"(gb|msa|rsa)", str(meta.get("id", ""))):
        print("📚 Ещё нет «Читай далі»: tools/uebungen/REGELN.md, раздел 5, «Словарный запас» — read.json, проверка, озвучка, --read read.json")
    if x.part3 and not meta.get("talk") and meta.get("date", "") >= "2026-12-26" and meta.get("sec") != "goethe" and not re.match(r"(gb|msa|rsa)", str(meta.get("id", ""))):
        print("💬 Ещё нет «Розмови»: tools/uebungen/REGELN.md, раздел 7 — talk.json, talk_build.py --lint, --tts, --talk talk.json")
    print(f"Урок: {url}")
    if meta.get("part1"): print(f"  Часть 1: {url}part1.html")
    if meta.get("part2"): print(f"  Часть 2: {url}part2.html")
    for i in (3, 4):
        if meta.get(f"part{i}"): print(f"  Часть {i}: {url}part{i}.html" + (" · Тренировка правил" if meta.get("drill") == i else ""))
    for y in meta.get("extra", []): print(f"  Дополнительно: {url}{y['file']} · {y['title']}")
    if meta.get("read"): print(f"  Читай далі: {site}lesen.html?l={slug}")
    if meta.get("talk"): print(f"  Розмова: {site}talk.html?l={slug}")
    if meta.get("hw"): print(f"  Домашнее: {meta['hw']}")
    if nav: print("  Кнопки перехода: части " + ", ".join(map(str, nav)))
    print(f"--slug {slug}")
    # 27.12 (преподаватель): предложения и сочетания урока — к словам тренажёра (lessons/<адрес>/ws.json)
    try:
        r_ = subprocess.run([sys.executable, os.path.join(x.repo, "tools", "lsn_ex.py"), "--need", "/tmp/lsn_need.txt", slug], capture_output=True, text=True); print(r_.stdout.strip() or r_.stderr.strip()[-300:])
    except Exception as e: print("предложения урока для тренажёра:", e)
    # 11.12: Архив упражнений и тренажёр из уроков пополняются сами (без кредитов: только скрипты)
    try:
        subprocess.run([sys.executable, os.path.join(x.repo, "tools", "archive_build.py"), "--only", slug], check=False, timeout=300)
        if meta.get("hw"): subprocess.run([sys.executable, os.path.join(x.repo, "tools", "lx_trainer_build.py")], check=False, timeout=900)
    except Exception as ex: print("⚠ архив / тренажёр не обновлены:", ex)
    # 🧪 18.12 (просьба преподавателя): прогон выложенных частей в настоящей оболочке сайта — ответы ключа должны засчитываться
    # (рамка → пропуск, кирпичики, варианты), язык и род в заданиях, раскладка круга. ✗ — СТОП до исправления (выложить как есть: --allow-run)
    run_parts = [p for p in ("part1", "part2", "part3", "part4") if getattr(x, p)]
    if run_parts and not x.no_run:
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "test")); import lesson_run
            res = lesson_run.run(slug, run_parts, quiet=True, repo=os.path.abspath(x.repo))
            errs = [o for o in res if o[1] == "err"]
            if errs and not x.allow_run:
                sys.exit("СТОП: прогон урока в оболочке — ученик ответит верно, а сайт не засчитает (✗ выше).\n"
                         "Поправь страницу части или ключ (keysN.md) и повтори команду. Выложить как есть: --allow-run.")
        except SystemExit: raise
        except ImportError as e: print(f"🧪 прогон урока пропущен (нет playwright: {e})")
        except Exception as e: print(f"🧪 прогон урока не удался: {e}")
    if x.push:
        git(x.repo, "add", "lessons", "lessons.json", "archive", "words/data_lx", "words/data_lx_en", "words/img/lx", "words/data/bank.json")
        if os.path.isdir(os.path.join(x.repo, "audio", "a2")): git(x.repo, "add", "audio/a2")   # 17.12: mp3 «Скачать запись» плеера Goethe A2 (tools/a2_player.py)
        r = git(x.repo, "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-qm", f"Урок: {meta.get('title', slug)}")
        if r.returncode and "nothing to commit" not in r.stdout + r.stderr: sys.exit(r.stderr)
        br = git(x.repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip() or "main"
        git(x.repo, "fetch", "--depth=50", "origin", br)
        r = git(x.repo, "rebase", "origin/" + br)
        if r.returncode: git(x.repo, "rebase", "--abort"); sys.exit("rebase не удался: " + r.stderr[-400:])
        r = git(x.repo, "push", "origin", "HEAD")
        if r.returncode: sys.exit("push не удался: " + r.stderr[-400:])
        print("Выложено (сайт обновится через 1–2 минуты)")
    # 30.12 (преподаватель): вечерней задачи «Следующий урок» больше нет — текст для нового чата пишет чат урока
    print("📋 Последним сообщением урока — полный текст для нового чата (урок U+1): tools/next_lesson_text.md, разделы 3–5; перед ним ещё раз проверь почту")


if __name__ == "__main__":
    main()
