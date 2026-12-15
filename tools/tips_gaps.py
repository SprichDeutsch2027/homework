#!/usr/bin/env python3
"""📋 Пробелы таблиц-подсказок (15.12): запросы, которые Sprich-Kern (kernhint.js) сам отправил с сайта, когда под ошибку ученика
не нашлось таблички на среднем ободке. Читает «пометки» языкового сервера (tools/api/worker.js, GET ?flags=<FLAG_KEY>), берёт part == "tips",
группирует по теме и печатает примеры — по ним достраиваются таблицы в tools/tips_build.py.

  FLAG_KEY=… python3 tools/tips_gaps.py [--api https://sprich-api.crwtg8whw4.workers.dev/] [--json пробелы.json] [--since 2026-12-15]

Поля запроса: s — предложение с ответом ключа; note — JSON {w: no-table | no-topic, g: [темы], u: ответ ученика, k: ответ ключа,
ex: номер упражнения, i: пункт, les: урок, d: [[было, надо]…]}; tl — язык; src — страница.
  no-table — тема найдена, но таблички под неё нет (чаще всего B1+: gerund, verb_praep, relativ…) → новая табличка;
  no-topic — ошибка грамматическая (форма слова, служебное слово, порядок), но правило не распознано → новая табличка или правило в kernhint.js."""
import argparse, json, os, sys, urllib.request
from collections import defaultdict

a = argparse.ArgumentParser()
a.add_argument("--api", default="https://sprich-api.crwtg8whw4.workers.dev/")
a.add_argument("--json", help="сохранить сгруппированные пробелы в файл")
a.add_argument("--since", default="", help="только запросы не раньше этой даты (ГГГГ-ММ-ДД)")
x = a.parse_args()
key = os.environ.get("FLAG_KEY")
if not key: sys.exit("Нужен FLAG_KEY (ключ пометок языкового сервера — у владельца сайта): FLAG_KEY=… python3 tools/tips_gaps.py")
raw = json.load(urllib.request.urlopen(x.api.rstrip("/") + "/?flags=" + key, timeout=30))
G = defaultdict(list)
for r in raw:
    if r.get("part") != "tips" or (x.since and r.get("at", "") < x.since): continue
    try: n = json.loads(r.get("note") or "{}")
    except Exception: n = {}
    tl = r.get("tl", "de")
    for g in (n.get("g") or ["?"]): G[(tl, n.get("w", "?"), g)].append({"at": r.get("at", "")[:16], "s": r.get("s", ""), "u": n.get("u", ""), "k": n.get("k", ""),
                                                                      "d": n.get("d", []), "ex": n.get("ex", ""), "les": n.get("les", "")})
if not G: print("Запросов нет."); sys.exit()
for (tl, w, g), L in sorted(G.items(), key=lambda kv: -len(kv[1])):
    print(f"\n{tl.upper()} · {g} · {w} · {len(L)} шт.")
    for e in L[:8]:
        d = "; ".join(f"{p[0] or '∅'} → {p[1] or '∅'}" for p in e["d"])
        print(f"  {e['at']}  {e['les']} {e['ex']}  «{e['u']}» вместо «{e['k']}»  [{d}]\n      {e['s']}")
if x.json:
    json.dump([{"tl": tl, "why": w, "g": g, "n": len(L), "ex": L} for (tl, w, g), L in G.items()], open(x.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\nСохранено:", x.json)
