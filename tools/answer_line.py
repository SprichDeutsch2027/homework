#!/usr/bin/env python3
"""Строка ответа — внутри своего пункта (22.12, скриншоты преподавателя: de96_U14, 1.6).

Было:  <p><span class="n">2.</span>Ich kaufe …</p>
       <p><span class="gap l"></span></p>
В круге каждый <p> — отдельная точка: точка с предложением без поля, затем точка с пустым полем без текста.
Стало: <p><span class="n">2.</span>Ich kaufe …<br><span class="gap l"></span></p>

lesson_publish.py (prep_page) вызывает join_answer_lines() для каждой выкладываемой части — у всех навыков уроков.
Не трогает строки для письма под общим текстом (перевод абзаца, div.reading): перед ними нет пункта с номером.
Проверить страницу, ничего не меняя: python3 tools/answer_line.py страница.html …
"""
import re, sys

P = re.compile(r"<p\b[^>]*>((?:(?!</p>).)*)</p>", re.S)
NUM = re.compile(r"""<span\b[^>]*class=["']n["']""")
GAP = r"""<span\b[^>]*class=["']gap(?:\s[^"']*)?["'][^>]*>\s*</span>"""
LINE = re.compile(r"(?:\s|&nbsp;|<br\s*/?>|[—–→.?!-]|" + GAP + r")*", re.S)      # абзац, где есть только поле
FIELD = re.compile(GAP + r"|\[[^\]<]+/[^\]<]+\]", re.S)                           # поле или выбор [A / B]


def join_answer_lines(page):
    """→ (страница, сколько пунктов склеено, сколько мест неясны и оставлены как есть)"""
    end = page.find("<!--ia-layer-->"); end = len(page) if end < 0 else end
    ps = [m for m in P.finditer(page, 0, end)]
    line = [bool(re.search(GAP, m[1]) and LINE.fullmatch(m[1])) for m in ps]
    near = lambda i: i > 0 and not page[ps[i - 1].end():ps[i].start()].strip()    # сосед — сразу перед этим абзацем
    out, pos, done, odd, i = [], 0, 0, 0, 0
    while i < len(ps):
        j = i + 1
        while j < len(ps) and line[j] and near(j): j += 1
        if j > i + 1 and not line[i] and NUM.search(ps[i][1]):
            # несколько пунктов подряд без полей, а поля — столбиком после последнего: чьё какое, не угадываем
            if j - i > 2 and near(i) and NUM.search(ps[i - 1][1]) and not FIELD.search(ps[i - 1][1]): odd += 1
            else:
                own = "".join("<br>" + re.sub(r"^(?:\s|<br\s*/?>)+", "", ps[k][1]).rstrip() for k in range(i + 1, j))
                out += [page[pos:ps[i].end() - 4], own, "</p>"]; pos = ps[j - 1].end(); done += 1
        i = j
    return "".join(out) + page[pos:], done, odd


if __name__ == "__main__":
    for f in sys.argv[1:]:
        _, n, odd = join_answer_lines(open(f, encoding="utf-8").read())
        if n or odd: print(f"{f}: поле отдельно от пункта — {n}" + (f", неясных мест — {odd}" if odd else ""))
