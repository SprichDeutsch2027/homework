# «Труппа» для живой сцены: фон (комната + Малыш) отдельно, каждый персонаж — отдельный спрайт с прозрачным фоном,
# снятый той же ортокамерой и в том же масштабе, что и комната. В браузере их можно расставлять, водить, менять.
#   cd tools/art3d && python3 cast3d.py sprites ../../words/img/loc/sp     → <кто>_<движение>.webp + ../../words/data/loc/sprites.json
#   cd tools/art3d && python3 cast3d.py bg ../../words/img/loc/T001       → k_<состояние>.webp, door_<k>.png + дополнение в data/loc/T001.json
import json, math, os, sys
import numpy as np
from PIL import Image
from ray import Scene, draw
import toys; toys.PLATES = False
from toys import Toy, WHO, SCALE, NICK, HC
import loc1
from loc1 import CAM, W, H, rosa, amir, kid, hall, held_sheet, paint_table, KIDP, TABLE
from evening import puppy
from cat3d import kitten

KEY = (255, 0, 255); SS = 1.5; LIGHT = (-0.3, 0.85, 0.55)
PXU = (H/2)/CAM["half"]                                   # пикселей фона на единицу мира
cp, sp = math.cos(CAM["pitch"]), math.sin(CAM["pitch"])
D = (0.0, -sp, -cp); R = (1.0, 0.0, 0.0); U = (R[1]*D[2] - R[2]*D[1], R[2]*D[0] - R[0]*D[2], R[0]*D[1] - R[1]*D[0])

def rgba(sc, w, h, center, half):
    img = draw(sc, int(w*SS), int(h*SS), center, half, yaw=CAM["yaw"], pitch=CAM["pitch"], bg=(KEY, KEY), light=LIGHT)
    a = ~((img[..., 0] > 0.999) & (img[..., 1] < 0.001) & (img[..., 2] > 0.999))
    rgb = (img*255).clip(0, 255).astype(np.uint8); rgb[~a] = 0
    im = Image.fromarray(np.dstack([rgb, (a*255).astype(np.uint8)]), "RGBA")
    return im.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA")

def shot(build, w, h, foot=24):
    """Персонаж стоит в (0,0,0); ноги попадают в пиксель (w/2, h - foot)."""
    sc = Scene(); build(sc); k = (h/2 - foot)/PXU
    c = tuple(U[i]*k for i in range(3))
    return rgba(sc, w, h, c, (h/2)/PXU)

def px(p, w, h, foot=24):
    k = (h/2 - foot)/PXU; c = [U[i]*k for i in range(3)]
    q = [p[i] - c[i] for i in range(3)]; uu = sum(q[i]*R[i] for i in range(3)); vv = sum(q[i]*U[i] for i in range(3))
    return (round(w/2 + uu*PXU, 1), round(h/2 - vv*PXU, 1))

HUM = ["danya", "nika", "irina", "igor", "lyuda", "vitya", "rosa", "amir"]
GEN = dict(danya="m", nika="f", irina="f", igor="m", lyuda="f", vitya="m", rosa="f", amir="m")
SC = dict(SCALE, rosa=1.0, amir=1.0)
FACE_YAW = 0.55                                            # стоит слева и смотрит на Малыша

def human(sc, who, yaw, pose, face="smile", eyes="open", oy=0.0, head=(0, 0), walk=0.0, phone=False):
    T = Toy(sc, 0, 0, SC[who], oy=oy, head=head, yaw=yaw); T.walk = walk
    kw = dict(pose=pose, face=face, eyes=eyes)
    if who == "rosa": hands = rosa(T, **kw)
    elif who == "amir": hands = amir(T, **kw)
    else: hands = WHO[who](T, NICK["ru"][who], prop=False, **kw)
    if phone:
        h = hands[-1]; T.box(T.m("phone", (38, 55, 90)), (h[0] - 0.02, h[1] + 0.02, h[2] + 0.02), (0.035, 0.1, 0.02), 0.012)
    return hands

def hpose(who, anim, t):
    w = math.sin(2*math.pi*t); w2 = math.sin(4*math.pi*t)
    if anim == "idle":
        rest = {"irina": ((0.36, 0.8, 0.2), "down"), "lyuda": ((0.2, 0.95, 0.33), (0.2, 0.95, 0.33)), "igor": ("down", (0.3, 0.98, 0.3)),
                "vitya": ((0.2, 0.8, -0.2), (0.2, 0.8, -0.2)), "rosa": ("down", (0.35, 0.95, 0.3))}.get(who, ("down", "down"))
        return dict(pose=rest, eyes="closed" if 0.42 < t < 0.5 else "open", head=(0.02*w, 0.01*w2), oy=0.006*w2)
    if anim == "talk":
        return dict(pose=("down", (0.48 + 0.07*w, 1.02 + 0.07*w2, 0.34)), face="big" if int(t*8) % 2 else "smile", head=(0.02*w, 0))
    if anim == "cheer":
        return dict(pose=((0.5 + 0.06*w, 1.84, 0.08), (0.5 - 0.06*w, 1.84, 0.08)), face="big", eyes="happy", oy=0.12*abs(math.sin(math.pi*t*2)))
    if anim == "oops":
        return dict(pose=("down", (0.2, 1.62, 0.12)), face="o" if t < 0.5 else "meh", eyes="closed" if t > 0.6 else "open", head=(0.03*w, -0.02))
    if anim == "phone":
        return dict(pose=("down", (0.36, 1.4, 0.3)), face="big" if int(t*8) % 2 else "smile", eyes="side", phone=True)
    if anim in ("wdown", "wup"):
        return dict(pose=((0.32, 0.86, 0.12*w), (0.32, 0.86, -0.12*w)), walk=w, oy=0.03*abs(w), eyes="happy" if anim == "wdown" else "open")
    raise KeyError(anim)

HANIM = {"idle": (6, 320, FACE_YAW), "talk": (4, 210, FACE_YAW), "cheer": (4, 170, FACE_YAW), "oops": (3, 330, FACE_YAW),
         "phone": (4, 250, FACE_YAW), "wdown": (6, 115, 0.41), "wup": (6, 115, math.pi + 0.41)}
HW, HH = 270, 390                                          # размер кадра человечка (px фона)

def toy_in_mouth(sc, yaw, hy, hz):
    T = Toy(sc, 0, 0, 1.0, yaw=yaw); r = T.m("toyred", (229, 57, 53)); 
    T.cap(r, (-0.09, hy - 0.1, hz + 0.19), (0.09, hy - 0.1, hz + 0.19), 0.022)
    for sx in (-1, 1): T.sphere(r, (sx*0.1, hy - 0.1, hz + 0.19), 0.035)

PANIM = {  # кто, движение → (кадров, мс, функция кадра)
 ("dog", "sit"): (4, 260, lambda sc, t: puppy(sc, 0, 0, FACE_YAW, "sit", t)),
 ("dog", "bark"): (4, 200, lambda sc, t: puppy(sc, 0, 0, FACE_YAW, "bark" if int(t*4) % 2 else "beg", t)),
 ("dog", "cheer"): (4, 160, lambda sc, t: puppy(sc, 0, 0, FACE_YAW, "jump", t)),
 ("dog", "sleep"): (4, 420, lambda sc, t: puppy(sc, 0, 0, FACE_YAW, "lie", t)),
 ("dog", "oops"): (3, 330, lambda sc, t: puppy(sc, 0, 0, FACE_YAW, "tilt", t)),
 ("dog", "run"): (6, 100, lambda sc, t: puppy(sc, 0, 0, 0.41, "jump", t)),
 ("dog", "runup"): (6, 100, lambda sc, t: puppy(sc, 0, 0, math.pi + 0.41, "jump", t)),
 ("dog", "toy"): (6, 100, lambda sc, t: (puppy(sc, 0, 0, 0.41, "jump", t), toy_in_mouth(sc, 0.41, 0.45 + 0.12*abs(math.sin(math.pi*t*2)), 0.2))),
 ("cat", "sit"): (4, 300, lambda sc, t: kitten(sc, 0, 0, FACE_YAW, "sit", t)),
 ("cat", "bark"): (4, 220, lambda sc, t: kitten(sc, 0, 0, FACE_YAW, "paw" if int(t*4) % 2 else "sit", t)),
 ("cat", "cheer"): (4, 170, lambda sc, t: kitten(sc, 0, 0, FACE_YAW, "jump", t)),
 ("cat", "sleep"): (4, 450, lambda sc, t: kitten(sc, 0, 0, FACE_YAW, "sleep", t)),
 ("cat", "oops"): (3, 330, lambda sc, t: kitten(sc, 0, 0, FACE_YAW + 0.4, "sit", t)),
 ("cat", "run"): (6, 100, lambda sc, t: kitten(sc, 0, 0, 0.41, "jump", t)),
 ("cat", "runup"): (6, 100, lambda sc, t: kitten(sc, 0, 0, math.pi + 0.41, "jump", t)),
}
PW, PH = 170, 150

def save(frames, dur, path):
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=[dur]*len(frames), loop=0, quality=80, method=4)

def sprites(out, only=None):
    os.makedirs(out, exist_ok=True); meta = {}
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "words", "data", "loc", "sprites.json")
    if os.path.exists(root): meta = json.load(open(root))
    for who in HUM:
        if only and who not in only: continue
        s = SC[who]
        for anim, (n, dur, yaw) in HANIM.items():
            fr = []
            for i in range(n):
                kw = hpose(who, anim, i/n); oy = kw.pop("oy", 0.0); head = kw.pop("head", (0, 0)); walk = kw.pop("walk", 0.0); ph = kw.pop("phone", False)
                fr.append(shot(lambda sc: human(sc, who, yaw, oy=oy, head=head, walk=walk, phone=ph, **kw), HW, HH))
            save(fr, dur, os.path.join(out, f"{who}_{anim}.webp")); print(who, anim, flush=True)
        meta[who] = {"w": HW, "h": HH, "foot": px((0, 0, 0), HW, HH), "head": px((0, (HC + 0.22)*s, 0), HW, HH), "g": GEN[who],
                     "anim": {a: [v[0], v[1]] for a, v in HANIM.items()}}
    for (who, anim), (n, dur, fn) in PANIM.items():
        if only and who not in only: continue
        fr = [shot(lambda sc: fn(sc, i/n), PW, PH, foot=16) for i in range(n)]
        save(fr, dur, os.path.join(out, f"{who}_{anim}.webp")); print(who, anim, flush=True)
        m = meta.setdefault(who, {"w": PW, "h": PH, "foot": px((0, 0, 0), PW, PH, 16), "head": px((0, 0.62 if who == "dog" else 0.48, 0), PW, PH, 16), "anim": {}})
        m["anim"][anim] = [n, dur]
    json.dump(meta, open(root, "w"))

# ---------- фон: комната и Малыш, без взрослых и зверей ----------
BG = {"k_draw": (14, 230), "k_done": (8, 200), "k_hold": (6, 360), "k_cheer": (6, 170)}
HALL = [hall]
def bg_frame(state, i, n, door=0.0):
    t = i/n; sc = Scene(); HALL[0](sc, door)
    if state == "k_draw": kid(sc, "draw", t); held_sheet(sc, 0.0); paint_table(sc, i/(n - 1))
    elif state == "k_done": kid(sc, "turn", t); held_sheet(sc, min(1.0, i/5))
    elif state == "k_hold": kid(sc, "hold", t, look=0.7*math.sin(2*math.pi*t)); held_sheet(sc, 1.0)
    elif state == "k_cheer": kid(sc, "cheer", t); held_sheet(sc, 1.0)
    return loc1.render(sc)

def project(p): return loc1.project(p)

def background(out, tid=1):
    os.makedirs(out, exist_ok=True)
    for st, (n, dur) in BG.items():
        fr = [bg_frame(st, i, n) for i in range(n)]
        fr[0].save(os.path.join(out, f"{st}.webp"), save_all=True, append_images=fr[1:], duration=[dur]*n, loop=1 if st in ("k_draw", "k_done") else 0, quality=80, method=4)
        print(st, flush=True)
    # дверь: 4 кадра (закрыта → открыта), вырезаем только проём
    pts = [project((x, y, z)) for x in (-2.5, -1.3) for y in (0.0, 2.45) for z in (-2.6, -2.05)]
    x0, y0 = max(0, int(min(p[0] for p in pts)) - 2), max(0, int(min(p[1] for p in pts)) - 2)
    x1, y1 = min(W, int(max(p[0] for p in pts)) + 2), min(H, int(max(p[1] for p in pts)) + 2)
    for k, f in enumerate((0.0, 0.35, 0.7, 1.0)):
        sc = Scene(); HALL[0](sc, f); im = loc1.render(sc)
        im.crop((x0, y0, x1, y1)).save(os.path.join(out, f"door_{k}.webp"), quality=85); print("door", k, flush=True)
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "words", "data", "loc")
    path = os.path.join(base, f"T{tid:03d}.json"); m = json.load(open(path if os.path.exists(path) else os.path.join(base, "T001.json")))
    m.update({"cam": dict(CAM, W=W, H=H), "door": {"box": [x0, y0, x1, y1], "n": 4, "at": [-1.9, -2.2]},
              "slots": {"L": [-1.2, -0.55], "R": [1.2, -0.5], "P": [0.95, 0.6], "PL": [-0.95, 0.7]},
              "via": {"R": [[-1.2, 0.85], [1.05, 0.85]], "P": [[-1.2, 0.85]], "PL": []},
              "bg": {k: v[0]*v[1] for k, v in BG.items()}})
    json.dump(m, open(path, "w"))

if __name__ == "__main__":
    what, out = sys.argv[1], sys.argv[2]
    if what == "sprites": sprites(out, sys.argv[3:] or None)
    else: background(out)
    print("ok")
