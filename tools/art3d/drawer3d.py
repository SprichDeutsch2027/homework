# Рисующий за столиком меняется: Малыш, кто-то из семьи, Роза, Амир, щенок или котик.
# Комната без Малыша и без столика (room.webp), столик — отдельным прозрачным слоем поверх рисующего (sp/table.webp),
# рисующие — спрайты: <кто>_draw (рисует), <кто>_hold (держит лист к нам); Малыш — ещё idle и cheer.
#   cd tools/art3d && python3 drawer3d.py
import json, math, os, sys
import numpy as np
from ray import Scene
import loc1, loc2, cast3d
from cast3d import shot, px, human, HUM, HW, HH, PW, PH, save, rgba, SC
from toys import HC
from evening import puppy
from cat3d import kitten

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "words")
SP = os.path.join(ROOT, "img", "loc", "sp")

def crayon(sc, h, c=(229, 57, 53)):
    sc.capsule(sc.mat("crx", c), (h[0], h[1] - 0.02, h[2] + 0.02), (h[0] + 0.03, h[1] - 0.12, h[2] + 0.1), 0.026)

def kid_at(sc, mode, t):
    loc1.KIDP = (0.0, 0.0); hands = loc1.kid(sc, mode, t, look=0.6*math.sin(2*math.pi*t) if mode == "hold" else 0.0); return hands

def human_draw(sc, who, t):
    w = math.sin(2*math.pi*t*2); w2 = math.sin(2*math.pi*t*3)
    pose = ((0.3, 0.62, 0.5), (0.12 + 0.12*w, 0.64 + 0.02*w2, 0.66 + 0.06*w2))
    hands = human(sc, who, 0.0, pose, face="smile", eyes="side", head=(0.01*w, -0.05))
    from toys import Toy
    return hands
def human_hold(sc, who, t):
    w = math.sin(2*math.pi*t)
    return human(sc, who, 0.0, ((0.3, 1.08 + 0.01*w, 0.32), (0.3, 1.08 - 0.01*w, 0.32)), face="big", eyes="happy", head=(0.02*w, 0))

def render_sprites():
    meta = json.load(open(os.path.join(ROOT, "data", "loc", "sprites.json")))
    jobs = []
    # Малыш
    for anim, n, dur, mode in (("idle", 4, 340, "hold"), ("draw", 6, 160, "draw"), ("hold", 4, 340, "hold"), ("cheer", 4, 170, "cheer")):
        fr = [shot(lambda sc: kid_at(sc, mode, i/n), HW, HH) for i in range(n)]
        save(fr, dur, os.path.join(SP, f"malysh_{anim}.webp")); print("malysh", anim, flush=True)
        m = meta.setdefault("malysh", {"w": HW, "h": HH, "foot": px((0, 0, 0), HW, HH), "head": px((0, (HC*0.72 + 0.12), 0), HW, HH), "g": "m", "anim": {}}); m["anim"][anim] = [n, dur]
    for who in HUM:
        for anim, n, dur, fn in (("draw", 6, 170, human_draw), ("hold", 4, 340, human_hold)):
            fr = []
            for i in range(n):
                def b(sc, i=i):
                    hands = fn(sc, who, i/n)
                    if anim == "draw": crayon(sc, hands[1])
                fr.append(shot(b, HW, HH))
            save(fr, dur, os.path.join(SP, f"{who}_{anim}.webp")); meta[who]["anim"][anim] = [n, dur]; print(who, anim, flush=True)
    for pet in ("dog", "cat"):
        n, dur = 6, 150
        def b(sc, t, pet=pet):
            mode = "beg" if int(t*6) % 2 else ("tilt" if pet == "dog" else "paw")
            (puppy if pet == "dog" else kitten)(sc, 0, 0, math.pi + 0.15, mode if pet == "dog" else ("paw" if int(t*6) % 2 else "sit"), t)
        fr = [shot(lambda sc, i=i: b(sc, i/n), PW, PH, foot=16) for i in range(n)]
        save(fr, dur, os.path.join(SP, f"{pet}_draw.webp")); meta[pet]["anim"]["draw"] = [n, dur]; print(pet, "draw", flush=True)
    json.dump(meta, open(os.path.join(ROOT, "data", "loc", "sprites.json"), "w"))

def render_rooms():
    loc1.NO_KTABLE = True
    for tid, hall in ((1, loc1.hall), (2, loc2.classroom)):
        sc = Scene(); hall(sc, 0.0); loc1.render(sc).save(os.path.join(ROOT, "img", "loc", f"T{tid:03d}", "room.webp"), quality=82)
        p = os.path.join(ROOT, "data", "loc", f"T{tid:03d}.json"); m = json.load(open(p)); m["room"] = True; json.dump(m, open(p, "w")); print("room", tid, flush=True)
    loc1.NO_KTABLE = False
    # столик отдельным слоем (одинаковый во всех комнатах)
    sc = Scene(); m = sc.mat; T = loc1.TABLE
    sc.cyly(m("ktable", (240, 190, 90)), (T[0], 0.5, T[1]), 0.55, 0.03, 0.02)
    for sx in (-1, 1):
        for sz in (-1, 1): sc.capsule(m("kleg", (220, 160, 70)), (sx*0.32, 0.0, T[1] + sz*0.32), (sx*0.32, 0.48, T[1] + sz*0.32), 0.035)
    for k, col in enumerate(((229, 57, 53), (30, 136, 229), (67, 160, 71), (253, 216, 53))):
        sc.capsule(m(f"cr{k}", col), (0.3 + k*0.05, 0.555, -0.2), (0.33 + k*0.05, 0.555, -0.02), 0.02)
    im = rgba(sc, loc1.W, loc1.H, loc1.CAM["center"], loc1.CAM["half"]); im.save(os.path.join(SP, "table.webp"), quality=85); print("table", flush=True)

if __name__ == "__main__":
    render_rooms(); render_sprites(); print("ok")
