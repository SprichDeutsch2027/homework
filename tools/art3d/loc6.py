# Тема 6: гостиная Беккеров — стена с семейными фото, плакат Лилли «Моя семья», диван, торшер, комод с фото в рамках.
# Та же камера, дверь и детский столик, что в темах 1–5.
#   cd tools/art3d && python3 loc6.py ../../words/img/loc/T006        (still — один кадр в /tmp/loc6_still.png)
import json, math, os, shutil, sys
import loc1, cast3d
from loc1 import TABLE
from ray import Scene

PH = ((229, 57, 53), (30, 136, 229), (67, 160, 71), (253, 216, 53), (155, 107, 208), (251, 140, 0))

def frame(sc, m, x, y, w, h, k, z=-2.53):
    sc.rbox(m("pframe", (138, 90, 43)), (x, y, z), (w, h, 0.012), 0.008)
    sc.rbox(m(f"pbg{k % 6}", tuple(min(255, int(c*0.35 + 170)) for c in PH[k % 6])), (x, y, z + 0.014), (w - 0.025, h - 0.025, 0.004), 0.002)
    sc.sphere(m("pface", (251, 233, 215)), (x, y + h*0.1, z + 0.03), min(w, h)*0.38)
    sc.rbox(m(f"pbody{k % 6}", PH[k % 6]), (x, y - h*0.62, z + 0.02), (w*0.6, h*0.22, 0.006), 0.004)

def living(sc, door_open=0.0):
    m = sc.mat
    sc.rbox(m("lfloor", (196, 160, 120)), (0, -0.05, -0.6), (4.2, 0.05, 3.2), 0.02)
    for k in range(-7, 8): sc.rbox(m("lline", (176, 140, 102)), (k*0.5, 0.003, -0.6), (0.008, 0.003, 3.2), 0.002)
    sc.rbox(m("lwall", (246, 232, 214)), (0, 2.0, -2.6), (4.2, 2.0, 0.06), 0.02)
    sc.rbox(m("lboard", (220, 200, 176)), (0, 0.08, -2.53), (4.2, 0.08, 0.02), 0.01)
    # дверь (та же, что в теме 1)
    sc.rbox(m("dframe", (138, 90, 43)), (-1.9, 1.15, -2.53), (0.5, 1.15, 0.03), 0.02)
    sc.rbox(m("door", (196, 140, 80)), (-1.9 - 0.42*door_open, 1.12, -2.48 + 0.35*door_open), (0.44*(1 - 0.85*door_open) + 0.02, 1.08, 0.03), 0.02)
    sc.sphere(m("knob", (245, 166, 35), spec=1.0), (-1.55 - 0.7*door_open, 1.1, -2.42 + 0.3*door_open), 0.04)
    # диван у стены
    sc.rbox(m("sofa", (47, 143, 138)), (0.35, 0.3, -2.15), (1.0, 0.18, 0.32), 0.08)
    sc.rbox(m("sofa", (47, 143, 138)), (0.35, 0.72, -2.42), (1.0, 0.3, 0.1), 0.08)
    for sx in (-1, 1): sc.rbox(m("sofa", (47, 143, 138)), (0.35 + sx*1.02, 0.5, -2.15), (0.1, 0.22, 0.34), 0.06)
    for k, c in enumerate(((253, 216, 53), (229, 57, 53))): sc.rbox(m(f"pil{k}", c), (-0.25 + k*1.2, 0.62, -2.2), (0.16, 0.15, 0.06), 0.06)
    # стена семейных фото над диваном
    for k, (x, y, w, h) in enumerate(((-0.35, 1.55, 0.16, 0.2), (0.02, 1.68, 0.14, 0.17), (0.35, 1.52, 0.2, 0.24), (0.7, 1.7, 0.14, 0.16), (1.02, 1.54, 0.16, 0.2), (0.18, 2.02, 0.13, 0.15), (0.6, 2.04, 0.15, 0.13))):
        frame(sc, m, x, y, w, h, k)
    # плакат Лилли «Моя семья» слева: жёлтый лист, домик-крыша и кружки-фото
    sc.rbox(m("poster", (255, 241, 140)), (-1.05, 1.62, -2.53), (0.32, 0.4, 0.006), 0.004)
    sc.capsule(m("proof", (229, 57, 53)), (-1.3, 1.78, -2.51), (-1.05, 1.98, -2.51), 0.022)
    sc.capsule(m("proof", (229, 57, 53)), (-1.05, 1.98, -2.51), (-0.8, 1.78, -2.51), 0.022)
    for k, (x, y) in enumerate(((-1.2, 1.66), (-1.05, 1.7), (-0.9, 1.66), (-1.13, 1.42), (-0.97, 1.42))):
        sc.ell(m(f"pc{k}", PH[k]), (x, y, -2.515), (0.06, 0.06, 0.008))
    # торшер справа
    sc.cyly(m("lampb", (90, 90, 95)), (1.75, 0.02, -2.2), 0.16, 0.02, 0.01)
    sc.capsule(m("lamps", (90, 90, 95)), (1.75, 0.02, -2.2), (1.75, 1.5, -2.2), 0.02)
    sc.cyly(m("lampsh", (253, 230, 160)), (1.75, 1.5, -2.2), 0.22, 0.24, 0.03)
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
    p = os.path.join(ROOT, "data", "loc", "T006.json")
    if len(sys.argv) > 2 and sys.argv[2] == "still":
        sc = Scene(); living(sc); loc1.kid(sc, "hold", 0.2); loc1.held_sheet(sc, 1.0); loc1.render(sc).save("/tmp/loc6_still.png"); sys.exit()
    if not os.path.exists(p): shutil.copy(os.path.join(ROOT, "data", "loc", "T002.json"), p)
    loc1.NO_KTABLE = True; sc = Scene(); living(sc, 0.0); loc1.render(sc).save(os.path.join(out, "room.webp"), quality=82); loc1.NO_KTABLE = False; print("room", flush=True)
    cast3d.HALL[0] = living
    cast3d.background(out, 6)
    for a, b in (("k_hold", "hello"), ("k_cheer", "cheer")): shutil.copy(os.path.join(out, a + ".webp"), os.path.join(out, b + ".webp"))
    m = json.load(open(p)); m["room"] = True; json.dump(m, open(p, "w"))
    print("ok")
