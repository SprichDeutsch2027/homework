#!/usr/bin/env python3
"""Проверка страницы «Тренировка правил» (05.12): одно упражнение = одно правило, форматы — только интерактивные, порядок условий.
python3 homework_site/tools/check_drill.py drill.html [--keys keys3.md] [--rules G09.0,G09.1,...] [--starter]
  --rules   коды правил из плана (пункт 5а): каждое должно стоять в data-rule ровно одного упражнения (покрытие 100 %)
  --keys    ключи тренировки: место верного варианта в выборе и порядок кирпичиков (не в порядке ответа)
Форматы пункта: выбор «[a / b]», «Собери» (части через « / » + gap l), «Соедини» (div.match), пропуск со стрелкой «форма → … gap …»."""
import argparse, re, sys
from html import unescape

ap = argparse.ArgumentParser(); ap.add_argument("page"); ap.add_argument("--keys"); ap.add_argument("--rules", default=""); ap.add_argument("--starter", action="store_true")
a = ap.parse_args()
H = open(a.page, encoding="utf-8").read()
txt = lambda h: re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", h))).strip()
bad, warn, rules = [], [], []
exs = list(re.finditer(r'<div class="ex[^"]*"([^>]*)>(.*?)(?=<div class="ex[ "]|<div class="lvl"|<div class="sec"|<div class="foot"|$)', H, re.S))
if not exs: sys.exit("нет упражнений (div.ex)")
need = (4, 4) if a.starter else (4, 8)
K = {}
if a.keys:
    cur = None
    for line in open(a.keys, encoding="utf-8"):
        s = line.strip(); m = re.match(r"▶\s*\*\*\s*(\d+\.\d+)", s)
        if m: cur = K.setdefault(m.group(1), {}); continue
        mi = re.match(r"(\d+)[.)]\s+(.+)", s)
        if cur is not None and mi: cur[int(mi.group(1))] = re.split(r"\s+(?:—|\(|искл\.|ДЗ|ловушка)", mi.group(2))[0].strip()
for m in exs:
    attrs, body = m.group(1), m.group(2)
    num = (re.search(r'<span class="num">([^<]+)</span>', body) or [None, "?"])[1]
    title = txt((re.search(r"<h2>(.*?)</h2>", body, re.S) or [None, ""])[1])
    r = re.search(r'data-rule="([^"]+)"', attrs)
    if not r: bad.append(f"{num}: нет data-rule (код правила из плана)")
    else: rules.append((num, r.group(1)))
    if not num.startswith("5."): warn.append(f"{num}: номер упражнения тренировки — 5.k")
    if '<div class="box">' not in body or not re.search(r"Правило|Правило:|Rule", body): bad.append(f"{num}: нет рамки правила в div.side (<div class=\"box\"><p><b>Правило:</b> …)")
    if '<p class="task">' not in body: bad.append(f"{num}: нет инструкции")
    if re.search(r'<span class="n">0\.</span>', body): bad.append(f"{num}: образец «0.» не нужен")
    if '<div class="match">' in body:
        n = body.count('class="cb"'); fm = {"match"}
        if not need[0] <= n <= 8: bad.append(f"{num}: в «Соедини» строк {n}")
        print(f"  {num} · {title[:60]} · соедини · строк {n}")
        continue
    items = re.findall(r'<p><span class="n">(\d+)\.</span>(.*?)</p>', body, re.S)
    if not need[0] <= len(items) <= need[1] + (2 if not a.starter else 0): bad.append(f"{num}: пунктов {len(items)} — нужно {need[0]}–{need[1] + (0 if a.starter else 2)}")
    fm, places = set(), []
    for k, it in items:
        t = txt(it)
        if re.search(r"\[[^\]]*/[^\]]*\]", t):
            fm.add("выбор"); opts = [o.strip() for o in re.search(r"\[([^\]]*)\]", t).group(1).split("/")]
            if K.get(num, {}).get(int(k)):
                ans = K[num][int(k)]; idx = next((i for i, o in enumerate(opts) if o.lower() == ans.lower() or ans.lower().startswith(o.lower())), None)
                if idx is None: warn.append(f"{num}.{k}: ответа «{ans}» нет среди вариантов {opts}")
                else: places.append(idx)
        elif "→" in t and "gap" in it: fm.add("стрелка")
        elif t.count(" / ") >= 2:
            fm.add("собери"); parts = [p.strip() for p in t.split(" / ")]
            if len(parts) < (3 if a.starter else 4): bad.append(f"{num}.{k}: частей {len(parts)} — мало")
            ans = K.get(num, {}).get(int(k))
            if ans and ans.lower().startswith(parts[0].lower().split(" ")[0] + " ") and len(parts) > 2: warn.append(f"{num}.{k}: первая часть условия — начало ответа")
        elif "gap" in it: fm.add("пропуск без опоры")
        else: fm.add("без формата")
    if len(fm) > 1: bad.append(f"{num}: форматов в упражнении {len(fm)} ({', '.join(sorted(fm))}) — нужен один")
    if fm & {"без формата", "пропуск без опоры"}: bad.append(f"{num}: пункт без интерактивного формата (выбор / собери / соедини / стрелка)")
    if places:
        run = max(len(list(g)) for _, g in __import__("itertools").groupby(places))
        if run > 2: bad.append(f"{num}: верный вариант {run} раза подряд на одном месте")
        if len(places) >= 4 and len(set(places)) < 2: bad.append(f"{num}: верный вариант всегда на одном месте")
        if len(places) >= 4 and all(x != y for x, y in zip(places, places[1:])) and len(set(places)) == 2: warn.append(f"{num}: верный вариант строго через один (1-2-1-2) — переставь")
    print(f"  {num} · {title[:60]} · {', '.join(sorted(fm)) or '—'} · пунктов {len(items)}" + (f" · места ответа {''.join(str(p + 1) for p in places)}" if places else ""))
codes = [c for _, c in rules]
for c in sorted(set(codes)):
    if codes.count(c) > 1: bad.append(f"правило {c} — в {codes.count(c)} упражнениях (одно правило — одно упражнение)")
if a.rules:
    want = [x.strip() for x in a.rules.split(",") if x.strip()]
    miss = [w for w in want if w not in codes]
    if miss: bad.append(f"не покрыты правила плана: {', '.join(miss)}")
    print(f"Покрытие правил плана: {len(want) - len(miss)} из {len(want)}")
if not re.search(r'class="foot"[^>]*>.*?Тренировка правил|Тренування правил', H, re.S): warn.append("колонтитул — «Тренировка правил · уровень»")
for w in warn: print("  ⚠", w)
for b in bad: print("  ✗", b)
print("OK" if not bad else f"Исправь: {len(bad)}")
sys.exit(1 if bad else 0)
