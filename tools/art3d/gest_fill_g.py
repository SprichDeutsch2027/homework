# Дорисовать жесты без табличек (words/img/fam/g/<жест>.webp) для всех жестов из data/gesture.json и data_en/gesture.json,
# у которых файла ещё нет (их показывает карточка упражнения и подсказка). Знает жесты тем 1–4 (gestures → gest3 → gest4).
#   cd tools/art3d && python3 gest_fill_g.py ../../words/img/fam/g [часть/из]
import json, os, sys
import toys; toys.PLATES = False
import gest4, gestures as g
out = sys.argv[1]; part, parts = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1/1").split("/"))
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "words")
names = sorted({v for d in ("data", "data_en") for v in json.load(open(os.path.join(R, d, "gesture.json")))["map"].values()})
miss = [n for n in names if not os.path.exists(os.path.join(out, f"{n}.webp"))]
print("нет:", len(miss), miss, flush=True)
for k, n in enumerate(miss):
    if k % parts == part - 1: g.clip(n, "ru", os.path.join(out, f"{n}.webp")); print("g", n, flush=True)
print("ok")
