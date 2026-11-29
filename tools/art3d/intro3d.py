# Знакомство со словом: фигурки с прозрачным фоном.
#   1) показывающий стоит перед рисунком спиной к нам, смотрит на него, поворачивается и показывает слово жестом;
#   2) подсказчик (кто-то из семьи, щенок или котёнок) объясняет руками/лапами, где нужно это слово.
#   cd tools/art3d && python3 intro3d.py ../../words/img/fam/i [gest|help|all] [часть/из, напр. 1/2]
#   → <жест>_t.webp (поворот + один показ, один раз), <жест>.webp (показ по кругу), h_<кто>.webp (подсказчик по кругу)
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from ray import Scene, draw
import toys; toys.PLATES = False
from toys import Toy, WHO, SCALE, NICK
import gestures
from gestures import G, GEST, icon, NF, finger_fwd
from evening import kitten, puppy

KEY = (255, 0, 255)
SIZE = 300          # итоговый размер кадра
SS = 1.5            # суперсэмплинг

def rgba(sc, size, center, half, yaw, pitch):
    big = int(size*SS)
    img = draw(sc, big, big, center, half, yaw=yaw, pitch=pitch, bg=(KEY, KEY))
    a = ~((img[..., 0] > 0.999) & (img[..., 1] < 0.001) & (img[..., 2] > 0.999))
    rgb = (img*255).clip(0, 255).astype(np.uint8); rgb[~a] = 0
    im = Image.fromarray(np.dstack([rgb, (a*255).astype(np.uint8)]), "RGBA")
    return im.convert("RGBa").resize((size, size), Image.LANCZOS).convert("RGBA")

def people(sc, specs, yaw=0.0, back=False):
    for sp in specs:
        kw = dict(sp["kw"]); s = SCALE[sp["who"]]
        if back: kw.update(pose=("down", "down"), face="smile", eyes="open")
        hd = kw.pop("head", (0, 0)); oy = kw.pop("oy", 0.0)
        if back: hd = (0.0, 0.035); oy = 0.0
        T = Toy(sc, sp.get("ox", 0.0), 0, s, oy=oy, head=hd, yaw=yaw)
        hands = WHO[sp["who"]](T, NICK["ru"][sp["who"]], prop=False, **kw)
        if not back:
            for side, fn in sp.get("extra", []): fn(T, hands[1 if side == "r" else -1])

def gframe(name, t, yaw=0.0, back=False, icons=True):
    specs, ics = G(name, t); sc = Scene(); two = len(specs) > 1
    people(sc, specs, yaw, back)
    im = rgba(sc, SIZE, (0, 0.98, 0), 1.45 if two else 1.26, 0.22 if two else 0.32, 0.2)
    if icons and not back:
        d = ImageDraw.Draw(im)
        for ic in ics: icon(d, ic, SIZE/360, t)
    return im

# поворот: смотрит на рисунок (спиной к нам, чуть вправо-вверх), потом поворачивается к нам
BACKYAW = math.pi + 0.55
TURN = [BACKYAW, BACKYAW, BACKYAW, 2.6, 1.7, 0.85, 0.25]
TDUR = [260, 260, 260, 90, 90, 90, 90]

def gest_clips(name, out):
    loop = [gframe(name, i/NF) for i in range(NF)]
    turn = []
    for k, y in enumerate(TURN):
        back = k < 3
        turn.append(gframe(name, 0.0, yaw=y, back=back, icons=False) if back or k < len(TURN) - 1 else gframe(name, 0.0, yaw=y, icons=False))
    fr = turn + loop
    fr[0].save(os.path.join(out, f"{name}_t.webp"), save_all=True, append_images=fr[1:], duration=TDUR + [120]*NF, loop=1, quality=80, method=4, lossless=False)
    loop[0].save(os.path.join(out, f"{name}.webp"), save_all=True, append_images=loop[1:], duration=[120]*NF, loop=0, quality=80, method=4)

# ---------- подсказчики: объясняют, где нужно слово ----------
HELP = ["danya", "nika", "irina", "igor", "lyuda", "vitya", "dog", "cat"]
def hframe(who, t):
    w = math.sin(2*math.pi*t); w2 = math.sin(4*math.pi*t); talk = "big" if int(t*8) % 2 else "smile"
    sc = Scene()
    if who == "dog":
        puppy(sc, 0, 0, 0.35, mode="beg" if int(t*4) % 2 else "tilt", t=t)
        return rgba(sc, SIZE, (0, 0.33, 0.05), 0.48, 0.32, 0.22)
    if who == "cat":
        kitten(sc, 0, 0, 0.35, mode="paw" if int(t*4) % 2 else "sit", t=t)
        return rgba(sc, SIZE, (0, 0.24, 0.05), 0.36, 0.32, 0.22)
    P = {
        "danya": dict(pose=((0.42, 0.92 + 0.05*w, 0.3), (0.52 + 0.08*w2, 1.18 + 0.08*w, 0.3)), eyes="happy"),
        "nika": dict(pose=((0.5 + 0.06*w2, 1.0 + 0.05*w, 0.3), (0.5 - 0.06*w2, 1.0 - 0.05*w, 0.3)), eyes="happy"),
        "irina": dict(pose=((0.36, 0.8, 0.2), (0.3, 1.3 + 0.05*w, 0.32)), eyes="open"),
        "igor": dict(pose=("down", (0.48 + 0.06*w2, 1.02 + 0.06*w, 0.34)), eyes="open"),
        "lyuda": dict(pose=((0.14, 1.0, 0.33), (0.45 + 0.06*w2, 1.05 + 0.05*w, 0.34)), eyes="happy"),
        "vitya": dict(pose=("down", (0.3, 1.3 + 0.04*w, 0.32)), eyes="open"),
    }[who]
    T = Toy(sc, 0, 0, SCALE[who], head=(0.025*w, 0.012*w2))
    hands = WHO[who](T, NICK["ru"][who], prop=False, face=talk, **P)
    if who in ("irina", "vitya"): finger_fwd(T, hands[-1])
    return rgba(sc, SIZE, (0, 0.98, 0), 1.26, 0.32, 0.2)

def help_clip(who, out):
    fr = [hframe(who, i/NF) for i in range(NF)]
    fr[0].save(os.path.join(out, f"h_{who}.webp"), save_all=True, append_images=fr[1:], duration=[130]*NF, loop=0, quality=80, method=4)

if __name__ == "__main__":
    out = sys.argv[1]; what = sys.argv[2] if len(sys.argv) > 2 else "all"; os.makedirs(out, exist_ok=True)
    part, parts = (int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "1/1").split("/"))
    jobs = ([("h", w) for w in HELP] if what in ("help", "all") else []) + ([("g", g) for g in GEST] if what in ("gest", "all") else [])
    for k, (kind, name) in enumerate(jobs):
        if k % parts != part - 1: continue
        (help_clip if kind == "h" else gest_clips)(name, out); print(kind, name, flush=True)
    print("ok")
