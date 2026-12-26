#!/usr/bin/env python3
"""Лексика к уроку сверх пулов темы (22.12, правка №13; 23.12 — сочетания и слова-связки, правка №20; вечером — общие слова).
  python3 core_pick.py --topic 88 --level A2 --lesson 12      → ядро учебников темы, сочетания темы, связки урока, блок темы
  python3 core_pick.py --lang en --level A2 --lesson 12       → связки урока (у английских тем своих списков здесь нет)
Файлы рядом: core_textbook_de.txt (ядро Menschen / Spektrum / Akademie, которого нет в пулах файла тем), kollok_de.txt (сочетания по темам),
links_de.txt и links_en.txt (слова-связки), allgemein_de.txt (частые слова вне тем), blocks_de.txt (маршрут блоками по три)."""
import argparse, os, re
H = os.path.dirname(os.path.abspath(__file__)); ORD = {"Starter": 0, "A1": 0, "A2": 1, "B1": 2, "B2": 3, "C1": 3}
a = argparse.ArgumentParser(); a.add_argument("--topic", type=int, default=0); a.add_argument("--level", default="B1")
a.add_argument("--lesson", type=int, default=0); a.add_argument("--lang", default="de"); x = a.parse_args()
lv = ORD.get(x.level, 2)


def rows(f):
    for l in open(os.path.join(H, f), encoding="utf-8"):
        if l.strip() and l[0] != "#": yield [s.strip() for s in l.split("|")]


if x.lang == "de" and x.topic:
    for l in open(os.path.join(H, "core_textbook_de.txt"), encoding="utf-8"):
        if l.startswith(f"T{x.topic} |"):
            _, name, ws = [s.strip() for s in l.split("|", 2)]
            ok = [w for w in ws.split("; ") if ORD.get(re.search(r"\((\w+)\)$", w).group(1), 9) <= lv]
            print(f"Ядро учебников · {name}: " + ("; ".join(ok) if ok else "нет слов этого уровня")); break
    else: print("Ядро учебников: для этой темы слов нет (всё ядро уже в пулах)")
    for r in rows("kollok_de.txt"):   # у 16 тем, заменённых в файле 5.0, две строки: третья колонка — название темы, бери строку своей темы
        if r[0] == str(x.topic): print("Сочетания темы" + (f" «{r[2]}»" if len(r) > 2 else "") + " (для 1.2 и словаря): " + r[1])
G = [r for r in rows(f"links_{x.lang}.txt") if ORD.get(r[0], 9) == lv]
if G and x.level != "Starter":
    g = G[(max(x.lesson, 1) - 1) % len(G)]; old = G[(max(x.lesson, 1) - 2) % len(G)]
    print(f"Слова-связки урока: {g[1]} · {g[2]} ({g[3]})" + (f"; вернуть из прошлого урока: {old[1]} · {old[2]}" if x.lesson > 1 else ""))
A = [r for r in rows("allgemein_de.txt") if ORD.get(r[0], 9) == lv] if x.lang == "de" and x.level != "Starter" else []
if A:
    u = max(x.lesson, 1)
    def three(k): return [A[((k - 1) * 3 + i) % len(A)] for i in range(3)]
    print("Общие слова урока (сверх коллажа, без ввода и без картинки; каждое — 2 раза: раз в Тексте 1.3 или пунктах Части 2, раз в Части 3): "
          + "; ".join(f"{r[1]} — {r[2]} / {r[3]}" for r in three(u)))
    b = [r[1] for k in (u - 1, u - 3) if k > 0 for r in three(k)]
    if b: print("Вернуть общие слова прошлых уроков (по разу, носителями в Части 2 или 3): " + "; ".join(b))
if x.lang == "de" and x.topic:
    for l in rows("blocks_de.txt"):
        ids = [int(i) for i in l[2].split("-")]
        if x.topic in ids:
            i = ids.index(x.topic); nxt = ids[i + 1] if i + 1 < len(ids) else None
            print(f"Блок: {'-'.join(map(str, ids))} ({l[1]}) · тема {i + 1} из {len(ids)}" + (f" · следующая тема блока: {nxt}" if nxt else " · блок закрыт: следующий урок — «Повторение блока», потом блок другой сферы"))
            break
