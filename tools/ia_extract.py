#!/usr/bin/env python3
"""Интерактивный слой уроков (interact.py + правки ia_soft.py) — отдельными файлами ia-layer.css / ia-layer.js для страниц сайта,
которые собирают упражнения сами (📦 Архив · подборка в круге). Берётся слой из самой свежей части урока (он одинаков у всех уроков).
Запуск: python3 tools/ia_extract.py [репо]  — после изменения слоя в уроках."""
import re, glob, os, sys
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
best = None
for f in sorted(glob.glob(os.path.join(R, "lessons", "*", "part*.html"))):
    m = re.search(r"<!--ia-layer-->(.*?)<!--/ia-layer-->", open(f, encoding="utf-8").read(), re.S)
    if not m: continue
    L = m.group(1); k = ("pristine" in L, "soft(" in L, os.path.basename(os.path.dirname(f))[-10:])
    if not best or k > best[0]: best = (k, f, L)
L = best[2]
css = "\n".join(re.findall(r"<style>(.*?)</style>", L, re.S)); js = "\n".join(re.findall(r"<script>(.*?)</script>", L, re.S))
open(os.path.join(R, "ia-layer.css"), "w", encoding="utf-8").write("/* из " + os.path.relpath(best[1], R) + " — tools/ia_extract.py */\n" + css)
open(os.path.join(R, "ia-layer.js"), "w", encoding="utf-8").write("/* из " + os.path.relpath(best[1], R) + " — tools/ia_extract.py */\n" + js)
print(best[1], len(css), len(js))
