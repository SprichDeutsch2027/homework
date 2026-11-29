# Жесты без табличек (одни на оба языка): cd tools/art3d && python3 gest_noplates.py ../../words/img/fam/g
import os, sys
import toys; toys.PLATES = False
import gestures
for g in gestures.GEST:
    gestures.clip(g, "ru", os.path.join(sys.argv[1], f"{g}.webp")); print(g, flush=True)
print("ok")
