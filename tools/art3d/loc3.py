# Тема 3: тот же класс господина Йылмаза, превращённый в секретариат записи на экскурсию:
# на учительском столе — монитор и телефон, на полочке доски — кубики-буквы, справа — шкаф с папками, на стене часы.
#   cd tools/art3d && python3 loc3.py ../../words/img/loc/T003
import json, math, os, shutil, sys
import loc1, loc2, cast3d
from ray import Scene

def office(sc, door_open=0.0):
    loc2.classroom(sc, door_open); m = sc.mat
    # монитор и клавиатура
    sc.rbox(m("mon", (40, 44, 52)), (1.3, 1.02, -2.12), (0.24, 0.16, 0.02), 0.015)
    sc.rbox(m("scr", (150, 200, 235), spec=1.0), (1.3, 1.03, -2.095), (0.21, 0.13, 0.005), 0.005)
    sc.rbox(m("mon", (40, 44, 52)), (1.3, 0.8, -2.12), (0.03, 0.06, 0.02), 0.01)
    sc.rbox(m("kbd", (220, 220, 215)), (1.3, 0.775, -1.92), (0.18, 0.012, 0.06), 0.008)
    # телефон
    sc.rbox(m("tel", (229, 57, 53)), (1.82, 0.8, -1.95), (0.1, 0.04, 0.08), 0.02)
    sc.capsule(m("tel", (229, 57, 53)), (1.74, 0.87, -1.95), (1.9, 0.87, -1.95), 0.03)
    # кубики-буквы на полочке доски
    for k, c in enumerate(((229, 57, 53), (30, 136, 229), (67, 160, 71), (253, 216, 53), (156, 39, 176))):
        sc.rbox(m(f"lb{k}", c), (-0.55 + k*0.16, 1.32, -2.44), (0.06, 0.06, 0.05), 0.012)
    # шкаф с папками
    sc.rbox(m("cab", (150, 100, 58)), (2.75, 0.62, -2.3), (0.38, 0.62, 0.22), 0.02)
    for r in range(2):
        for k, c in enumerate(((30, 136, 229), (229, 57, 53), (253, 216, 53), (67, 160, 71), (30, 136, 229))):
            sc.rbox(m(f"fo{r}{k}", c), (2.5 + k*0.12, 0.42 + r*0.5, -2.1), (0.045, 0.18, 0.12), 0.01)
    # часы
    sc.cyly(m("clk", (250, 250, 245)), (-1.0, 2.55, -2.52), 0.18, 0.02, 0.01)
    sc.capsule(m("hand", (50, 40, 30)), (-1.0, 2.55, -2.49), (-1.0, 2.66, -2.49), 0.012)
    sc.capsule(m("hand", (50, 40, 30)), (-1.0, 2.55, -2.49), (-0.92, 2.55, -2.49), 0.012)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "words")
    p = os.path.join(ROOT, "data", "loc", "T003.json")
    if not os.path.exists(p): shutil.copy(os.path.join(ROOT, "data", "loc", "T002.json"), p)
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        sc = Scene(); office(sc); loc1.kid(sc, "hold", 0.2); loc1.held_sheet(sc, 1.0); loc1.render(sc).save("/tmp/loc3_still.png"); sys.exit()
    loc1.NO_KTABLE = True; sc = Scene(); office(sc, 0.0); loc1.render(sc).save(os.path.join(out, "room.webp"), quality=82); loc1.NO_KTABLE = False; print("room", flush=True)
    cast3d.HALL[0] = office
    cast3d.background(out, 3)
    for a, b in (("k_hold", "hello"), ("k_cheer", "cheer")): shutil.copy(os.path.join(out, a + ".webp"), os.path.join(out, b + ".webp"))
    m = json.load(open(p)); m["room"] = True; json.dump(m, open(p, "w"))
    print("ok")
