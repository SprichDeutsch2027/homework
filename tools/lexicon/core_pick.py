#!/usr/bin/env python3
"""Слова ядра учебников и блок темы для урока (22.12, правка №13 навыков уроков).
  python3 core_pick.py --topic 88 --level A2      → слова ядра учебников этой темы (уровня ученика и ниже) и блок темы
Файлы рядом: core_textbook_de.txt (ядро Menschen / Spektrum / Akademie, которого нет в пулах файла тем), blocks_de.txt (маршрут блоками по три)."""
import argparse, os, re
H = os.path.dirname(os.path.abspath(__file__)); ORD = {"Starter": 0, "A1": 0, "A2": 1, "B1": 2, "B2": 3, "C1": 3}
a = argparse.ArgumentParser(); a.add_argument("--topic", type=int, required=True); a.add_argument("--level", default="B1"); x = a.parse_args()
for l in open(os.path.join(H, "core_textbook_de.txt"), encoding="utf-8"):
    if l.startswith(f"T{x.topic} |"):
        _, name, ws = [s.strip() for s in l.split("|", 2)]
        ok = [w for w in ws.split("; ") if ORD.get(re.search(r"\((\w+)\)$", w).group(1), 9) <= ORD.get(x.level, 2)]
        print(f"Ядро учебников · {name}: " + ("; ".join(ok) if ok else "нет слов этого уровня"))
        break
else: print("Ядро учебников: для этой темы слов нет (всё ядро уже в пулах)")
for l in open(os.path.join(H, "blocks_de.txt"), encoding="utf-8"):
    if l.startswith("#"): continue
    lv, d, ids = [s.strip() for s in l.split("|")]; ids = [int(i) for i in ids.split("-")]
    if x.topic in ids:
        i = ids.index(x.topic); nxt = ids[i + 1] if i + 1 < len(ids) else None
        print(f"Блок: {'-'.join(map(str, ids))} ({d}) · тема {i + 1} из {len(ids)}" + (f" · следующая тема блока: {nxt}" if nxt else " · блок закрыт: следующий урок — повторение блока, потом блок другой сферы"))
        break
