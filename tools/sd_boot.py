"""Заслон от «вспышки старого дизайна» (14.12, по просьбе преподавателя; HANDOFF «14.12 (ночь) · без вспышки»).

Новый вид сайта (шапка, сцена, круг, урок мелками) собирают скрипты site.js / ring.js / play.js уже ПОСЛЕ того,
как браузер нарисовал страницу. Без заслона на долю секунды видно исходный лист (оформление навыка на уроках
и тестах ДЗ, обычную вёрстку на страницах сайта). Заслон — пара строк в <head>: страница прячется (видна только
голубая основа сцены #E4EEF6), пока site.js не скажет window.sdShow() — когда стили загружены и круг собран.
Если site.js не пришёл — страница всё равно показывается через 2,5 с. При печати заслона нет.

Тот же текст BOOT — в sw.js (service worker вставляет его в страницы без заслона, например в новые тесты ДЗ навыка).
Меняешь BOOT здесь — поменяй и в sw.js.

  python3 tools/sd_boot.py            — поставить заслон на все страницы с site.js и поднять site.js?v= до версии из index.html
  python3 tools/sd_boot.py --check    — только посчитать, где заслона нет
Из других скриптов: from sd_boot import add_boot; page = add_boot(page)
"""
import os, re, sys

BOOT = ('<!--sd-boot--><style>html.sd-wait body{opacity:0!important}html.sd-wait.sd-wbg{background:#E4EEF6!important}'
        '@media print{html.sd-wait body{opacity:1!important}}</style>'
        '<script>(function(R){R.classList.add("sd-wait");if(!/[?&]embed=1\\b/.test(location.search))R.classList.add("sd-wbg");'
        'var t=setTimeout(function(){R.classList.remove("sd-wait","sd-wbg")},2500);'
        'window.sdShow=function(){clearTimeout(t);R.classList.remove("sd-wait","sd-wbg")}})(document.documentElement)</script><!--/sd-boot-->')

SKIP = re.compile(r"(^|/)(meet\.html|offline\.html)$")


def add_boot(page):
    """Вставить заслон сразу после <meta charset> (или после <head>). Только на страницы с site.js; повторно не вставляет."""
    if "sd-boot" in page or "site.js" not in page:
        return page
    m = re.search(r"<meta\s+charset=[^>]*>", page[:2048], re.I) or re.search(r"<head(\s[^>]*)?>", page, re.I)
    if m:
        return page[:m.end()] + BOOT + page[m.end():]
    m = re.search(r"<html(\s[^>]*)?>", page, re.I)
    return page[:m.end()] + BOOT + page[m.end():] if m else BOOT + page


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    check = "--check" in sys.argv
    iv = open(os.path.join(root, "index.html"), encoding="utf-8").read()
    ver = re.search(r"site\.js\?v=(\w+)", iv).group(1)
    n = missing = 0
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in (".git", "tools", "node_modules")]
        for f in files:
            if not f.endswith(".html"):
                continue
            p = os.path.join(d, f); rel = os.path.relpath(p, root)
            if SKIP.search(rel):
                continue
            s = open(p, encoding="utf-8").read()
            if "site.js" not in s:
                continue
            if "sd-boot" not in s:
                missing += 1
            if check:
                continue
            t = re.sub(r"(site\.js)\?v=\w+", rf"\1?v={ver}", add_boot(s))
            if t != s:
                open(p, "w", encoding="utf-8").write(t); n += 1
    print(f"без заслона было: {missing}" + ("" if check else f"; изменено файлов: {n}; site.js?v={ver}"))


if __name__ == "__main__":
    main()
