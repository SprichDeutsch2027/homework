# Тема 5: кухня Беккеров — расписание на холодильнике, большие часы, календарь.
# Та же камера, дверь и детский столик, что в темах 1–4.
#   cd tools/art3d && python3 loc5.py ../../words/img/loc/T005        (still — один кадр в /tmp/loc5_still.png)
import json, math, os, shutil, sys
import loc1, cast3d
from loc1 import TABLE
from ray import Scene

def kitchen(sc, door_open=0.0):
    m = sc.mat
    sc.rbox(m("kfloor", (214, 200, 176)), (0, -0.05, -0.6), (4.2, 0.05, 3.2), 0.02)
    for k in range(-7, 8):
        sc.rbox(m("kline", (190, 176, 150)), (k*0.5, 0.003, -0.6), (0.008, 0.003, 3.2), 0.002)
    sc.rbox(m("kwall", (236, 240, 226)), (0, 2.0, -2.6), (4.2, 2.0, 0.06), 0.02)
    # дверь (та же, что в теме 1)
    sc.rbox(m("dframe", (138, 90, 43)), (-1.9, 1.15, -2.53), (0.5, 1.15, 0.03), 0.02)
    sc.rbox(m("door", (196, 140, 80)), (-1.9 - 0.42*door_open, 1.12, -2.48 + 0.35*door_open), (0.44*(1 - 0.85*door_open) + 0.02, 1.08, 0.03), 0.02)
    sc.sphere(m("knob", (245, 166, 35), spec=1.0), (-1.55 - 0.7*door_open, 1.1, -2.42 + 0.3*door_open), 0.04)
    # кухонная стойка: шкафчики, столешница, плита с кастрюлей, чайник
    sc.rbox(m("cab", (120, 170, 150)), (0.35, 0.42, -2.25), (1.2, 0.42, 0.3), 0.03)
    for k in range(4): sc.rbox(m("cabh", (230, 230, 230), spec=1.0), (-0.55 + k*0.6, 0.62, -1.93), (0.08, 0.012, 0.012), 0.01)
    sc.rbox(m("top", (238, 232, 218)), (0.35, 0.87, -2.25), (1.25, 0.03, 0.33), 0.01)
    sc.rbox(m("tiles", (250, 250, 246)), (0.35, 1.2, -2.52), (1.25, 0.3, 0.02), 0.01)
    for k in range(10): sc.rbox(m("tline", (200, 210, 220)), (-0.9 + k*0.25, 1.2, -2.5), (0.004, 0.3, 0.004), 0.002)
    sc.cyly(m("pot", (229, 57, 53)), (-0.3, 0.9, -2.2), 0.16, 0.18, 0.02)
    sc.cyly(m("lid", (200, 200, 205), spec=1.0), (-0.3, 1.08, -2.2), 0.17, 0.02, 0.01)
    sc.sphere(m("knob2", (60, 60, 60)), (-0.3, 1.12, -2.2), 0.03)
    sc.cyly(m("kettle", (250, 250, 245)), (0.4, 0.9, -2.2), 0.11, 0.2, 0.05)
    sc.capsule(m("khand", (60, 60, 60)), (0.32, 1.12, -2.2), (0.48, 1.12, -2.2), 0.02)
    for k, c in enumerate(((253, 216, 53), (30, 136, 229), (67, 160, 71))):
        sc.cyly(m(f"kmug{k}", c), (0.85 + k*0.18, 0.9, -2.1), 0.055, 0.09, 0.01)
    # большие настенные часы (половина четвёртого)
    CY = 1.82
    sc.ell(m("clkb", (40, 110, 180)), (0.35, CY, -2.53), (0.29, 0.29, 0.03))
    sc.ell(m("clkf", (252, 250, 244)), (0.35, CY, -2.49), (0.25, 0.25, 0.02))
    for k in range(12):
        a = k*math.pi/6
        sc.sphere(m("clkt", (50, 40, 30)), (0.35 + 0.21*math.sin(a), CY + 0.21*math.cos(a), -2.465), 0.014)
    sc.capsule(m("clkh", (50, 40, 30)), (0.35, CY, -2.455), (0.35 + 0.11*math.sin(3.5*math.pi/6), CY + 0.11*math.cos(3.5*math.pi/6), -2.455), 0.016)
    sc.capsule(m("clkh", (50, 40, 30)), (0.35, CY, -2.45), (0.35, CY - 0.18, -2.45), 0.011)
    sc.sphere(m("clkc", (229, 57, 53)), (0.35, CY, -2.44), 0.02)
    # холодильник справа с семейным расписанием
    sc.rbox(m("fridge", (240, 242, 245), spec=1.0), (1.9, 1.0, -2.2), (0.42, 1.0, 0.36), 0.05)
    sc.rbox(m("fline", (200, 205, 210)), (1.9, 1.38, -1.78), (0.42, 0.008, 0.01), 0.004)
    sc.rbox(m("fhand", (160, 165, 170), spec=1.0), (1.56, 1.05, -1.77), (0.015, 0.2, 0.02), 0.01)
    sc.rbox(m("sched", (252, 250, 244)), (1.95, 1.0, -1.785), (0.26, 0.34, 0.006), 0.004)
    cols = ((229, 57, 53), (30, 136, 229), (67, 160, 71), (253, 216, 53))
    for r in range(5):
        for k in range(4):
            if (r + k) % 3: sc.rbox(m(f"sc{(r*4+k)%4}", cols[(r*4 + k) % 4]), (1.8 + k*0.1, 1.24 - r*0.11, -1.775), (0.035, 0.035, 0.004), 0.003)
    sc.sphere(m("magnet", (229, 57, 53)), (1.95, 1.36, -1.77), 0.03)
    # календарь на стене слева
    sc.rbox(m("calw", (252, 250, 244)), (-1.1, 1.75, -2.53), (0.25, 0.3, 0.008), 0.006)
    sc.rbox(m("calh", (229, 57, 53)), (-1.1, 2.0, -2.52), (0.25, 0.06, 0.006), 0.004)
    for r in range(4):
        for k in range(5): sc.sphere(m("cald", (120, 120, 120)), (-1.28 + k*0.09, 1.86 - r*0.1, -2.52), 0.012)
    # детский столик (без него — для слоя «рисующий за столиком»)
    if not getattr(loc1, "NO_KTABLE", False):
        sc.cyly(m("ktable", (240, 190, 90)), (TABLE[0], 0.5, TABLE[1]), 0.55, 0.03, 0.02)
        for sx in (-1, 1):
            for sz in (-1, 1): sc.capsule(m("kleg", (220, 160, 70)), (sx*0.32, 0.0, TABLE[1] + sz*0.32), (sx*0.32, 0.48, TABLE[1] + sz*0.32), 0.035)
        for k, col in enumerate(((229, 57, 53), (30, 136, 229), (67, 160, 71), (253, 216, 53))):
            sc.capsule(m(f"cr{k}", col), (0.3 + k*0.05, 0.555, -0.2), (0.33 + k*0.05, 0.555, -0.02), 0.02)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "words")
    p = os.path.join(ROOT, "data", "loc", "T005.json")
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        sc = Scene(); kitchen(sc); loc1.kid(sc, "hold", 0.2); loc1.held_sheet(sc, 1.0); loc1.render(sc).save("/tmp/loc5_still.png"); sys.exit()
    if not os.path.exists(p): shutil.copy(os.path.join(ROOT, "data", "loc", "T002.json"), p)
    loc1.NO_KTABLE = True; sc = Scene(); kitchen(sc, 0.0); loc1.render(sc).save(os.path.join(out, "room.webp"), quality=82); loc1.NO_KTABLE = False; print("room", flush=True)
    cast3d.HALL[0] = kitchen
    cast3d.background(out, 5)
    for a, b in (("k_hold", "hello"), ("k_cheer", "cheer")): shutil.copy(os.path.join(out, a + ".webp"), os.path.join(out, b + ".webp"))
    m = json.load(open(p)); m["room"] = True; json.dump(m, open(p, "w"))
    print("ok")
