# Тема 1: соседский центр «Treffpunkt Nord». Вокруг Малыша трое: Роза, Амир и щенок. Каждое движение — по поводу.
#   cd tools/art3d && python3 loc1.py ../../words/img/loc/T001 [состояние…]  → <состояние>.webp + ../../words/data/loc/T001.json
# Состояния: hello (Амир входит, Роза машет, щенок бежит встречать) · draw (Малыш рисует лист к себе; Роза несёт чай; Амир чешет затылок;
#   щенок дремлет и поднимает голову на скрип мелка) · done (Малыш поворачивает рисунок к нам; Роза хлопает, Амир — палец вверх, щенок прыгает)
#   · idle (Роза пьёт чай, Амир думает, щенок чешется) · talk_rosa / talk_amir / talk_dog · cheer · oops_rosa / oops_amir / oops_dog
import json, math, os, random, sys
import numpy as np
from PIL import Image
from ray import Scene, draw
import toys
from toys import Toy, body, HC, HR, lerp, hair_cap, zf
import evening as EV

toys.PLATES = False
W, H = 600, 525
CAM = dict(center=(0, 1.12, -0.55), half=1.75, yaw=0.0, pitch=0.48)
SKIN2 = (226, 178, 140)
SPOT = {"rosa": (-1.2, -0.55, 0.55), "amir": (1.2, -0.5, -0.55)}
DOG = (0.95, 0.6, -0.7)
KIDP = (0.0, -0.75)
TABLE = (0.0, -0.05)
SHEET_T = dict(x=(-0.24, 0.24), z=(-0.3, 0.06), y=0.535)          # лист на детском столике
SHEET_H = dict(c=(0.0, 0.7, -0.42), hw=0.24, hh=0.17)              # лист в руках у Малыша (лицом к нам)

# ---------- Роза и Амир в стиле семьи ----------
def rosa(T, pose=("down", "down"), face="smile", eyes="open", cup=False, prop=False):
    hands = body(T, "r", (66, 133, 214), (45, 40, 60), (60, 50, 45), pose, face, eyes, top=False)
    T.box(T.m("rcard", (66, 133, 214)), (0, 0.93, 0), (0.24, 0.21, 0.16), 0.08)
    T.box(T.m("rskirt", (45, 40, 60)), (0, 0.6, 0), (0.28, 0.15, 0.19), 0.08)
    T.inhead = True
    red, red2 = T.m("rhair", (214, 84, 40)), T.m("rhair2", (236, 110, 56))
    for k in range(15):                                                    # рыжие кудри
        a = math.pi*(-0.05 + 1.1*k/14)
        T.sphere(red if k % 2 else red2, (-math.cos(a)*0.32, HC + 0.05 + math.sin(a)*0.3, -0.05), 0.12)
    for x in (-0.15, 0.0, 0.15): T.sphere(red2, (x, 1.74, 0.08), 0.1)
    for sx in (-1, 1): T.sphere(red, (sx*0.33, 1.25, -0.02), 0.1)
    ink = T.m("dark", (58, 42, 32))
    for sx in (-1, 1): T.torz(ink, (sx*0.12, 1.465, zf(sx*0.12, 1.465, 0.01)), 0.07, 0.013)   # круглые очки
    T.cap(ink, (-0.05, 1.47, zf(-.05, 1.47, 0.01)), (0.05, 1.47, zf(.05, 1.47, 0.01)), 0.01)
    T.inhead = False
    sc = T.m("rscarf", (229, 57, 53), tex=4, tp=(T.ox, T.oz, 7, 0, 0, 0), col2=(253, 216, 53))  # полосатый платок
    T.tory(sc, (0, 1.11, 0), 0.2, 0.06)
    if cup:
        h = hands[1]; T.cyl(T.m("cup", (250, 247, 240), spec=1.0), (h[0], h[1] + 0.06, h[2] + 0.03), 0.06, 0.06, 0.01)
        T.cyl(T.m("tea", (150, 90, 40)), (h[0], h[1] + 0.12, h[2] + 0.03), 0.05, 0.004, 0.002)
    return hands

def amir(T, pose=("down", "down"), face="smile", eyes="open", prop=False):
    hands = body(T, "a", (67, 160, 71), (52, 84, 150), (60, 50, 45), pose, face, eyes)
    T.inhead = True
    bk = T.m("ahair", (28, 26, 24)); bk2 = T.m("ahair2", (45, 40, 36))
    for k in range(13):                                                    # чёрные кудри
        a = math.pi*(0.05 + 0.9*k/12)
        T.sphere(bk if k % 2 else bk2, (-math.cos(a)*0.3, HC + 0.1 + math.sin(a)*0.26, -0.02), 0.11)
    for x in (-0.12, 0.0, 0.12): T.sphere(bk2, (x, 1.75, 0.1), 0.09)
    T.ell(bk, (0, 1.42, -0.12), (0.33, 0.3, 0.25))
    T.inhead = False
    T.box(T.m("acollar", (50, 130, 55)), (0, 1.12, 0.12), (0.1, 0.03, 0.06), 0.02)
    return hands

def person(sc, who, pos, kw, look_x=None, oy=0.0):
    x, z, yaw = pos; kw = dict(kw)
    if look_x is not None and "eyes" not in kw:
        e, hx = EV.look_eyes(x, look_x); kw["eyes"] = e; kw.setdefault("head", (hx, 0))
    T = Toy(sc, x, z, 1.0, oy=oy, head=kw.pop("head", (0, 0)), yaw=yaw)
    (rosa if who == "rosa" else amir)(T, **kw)

# ---------- малыш ----------
def kid(sc, mode, t, look=0.0):
    s = 0.72; T = Toy(sc, KIDP[0], KIDP[1], s, oy=(0.08*abs(math.sin(math.pi*t*2)) if mode == "cheer" else 0))
    w = math.sin(2*math.pi*t*2); w2 = math.sin(2*math.pi*t*3)
    if mode == "draw": pose = ((0.34, 0.9, 0.3), (0.15 + 0.16*w, 0.95 + 0.02*w2, 0.82 + 0.08*w2)); face, eyes = "smile", "side"; T.hx, T.hy = 0.01*w*s, -0.03*s
    elif mode == "turn":   # поворачивает лист к нам: руки поднимаются вперёд
        f = min(1.0, t*1.6); pose = (lerp((0.3, 0.9, 0.5), (0.34, 1.12, 0.52), f),)*2; face, eyes = ("big" if f > 0.7 else "smile"), "happy"
    elif mode in ("hold", "cheer"): pose = ((0.34, 1.12 + (0.03*w if mode == "cheer" else 0), 0.52),)*2; face, eyes = ("big" if mode == "cheer" else "smile"), ("happy" if mode == "cheer" else ("side" if look > 0.2 else "sideL" if look < -0.2 else "open"))
    hands = body(T, "m", (253, 216, 53), (108, 180, 224), (229, 57, 53), pose, face, eyes)
    T.inhead = True; hair = T.m("mhair", (196, 110, 52))
    T.sphere(hair, (0, HC + 0.03, -0.02), HR + 0.012); T.above(1.62)
    T.cap(hair, (0, 1.76, 0.05), (0.06, 1.86, 0.08), 0.045); T.cap(hair, (0.06, 1.86, 0.08), (0.0, 1.9, 0.12), 0.035); T.inhead = False
    if mode == "draw":
        h = hands[1]; T.cap(T.m("cr0", (229, 57, 53)), (h[0], h[1] - 0.02, h[2] + 0.02), (h[0] + 0.03, h[1] - 0.12, h[2] + 0.1), 0.026)
    return hands

def held_sheet(sc, f=1.0):
    """Лист в руках: f=0 — лежит на столе, f=1 — поднят к нам."""
    c0 = (0.0, SHEET_T["y"], sum(SHEET_T["z"])/2); c1 = SHEET_H["c"]; c = lerp(c0, c1, f)
    sc.rbox(sc.mat("sheet", (251, 248, 242)), c, (SHEET_H["hw"], 0.004 + (SHEET_H["hh"] - 0.004)*f, 0.18*(1 - f) + 0.004), 0.003)
    if f >= 0.99:
        rnd = random.Random(3)
        for k in range(18):
            x0 = rnd.uniform(-0.2, 0.2); y0 = rnd.uniform(-0.15, 0.15); a = rnd.uniform(0, math.pi); L = rnd.uniform(0.05, 0.12)
            col = rnd.choice([(229, 57, 53), (30, 136, 229), (67, 160, 71), (253, 216, 53), (226, 102, 154)])
            sc.capsule(sc.mat(f"paint{k%5}", col), (c[0] + x0, c[1] + y0, c[2] + 0.008), (c[0] + x0 + math.cos(a)*L, c[1] + y0 + math.sin(a)*L, c[2] + 0.008), 0.012)

def paint_table(sc, p):
    rnd = random.Random(7); y = SHEET_T["y"] + 0.006
    for k in range(int(round(p*22))):
        x0 = rnd.uniform(-0.2, 0.2); z0 = rnd.uniform(-0.26, 0.02); a = rnd.uniform(0, math.pi); L = rnd.uniform(0.05, 0.12)
        col = rnd.choice([(229, 57, 53), (30, 136, 229), (67, 160, 71), (253, 216, 53), (226, 102, 154)])
        sc.capsule(sc.mat(f"paint{k%5}", col), (x0, y, z0), (x0 + math.cos(a)*L, y, z0 + math.sin(a)*L*0.6), 0.013)

# ---------- центр ----------
def hall(sc, door_open=0.0):
    m = sc.mat
    sc.rbox(m("hfloor", (214, 190, 150)), (0, -0.05, -0.6), (4.2, 0.05, 3.2), 0.02)
    sc.rbox(m("hwall", (214, 232, 222)), (0, 2.0, -2.6), (4.2, 2.0, 0.06), 0.02)
    # окно
    sc.rbox(m("wframe", (250, 247, 240)), (1.3, 2.05, -2.53), (0.95, 0.7, 0.03), 0.02)
    for dx in (-0.47, 0.47):
        for dy in (-0.33, 0.33): sc.rbox(m("glass", (176, 214, 236), spec=1.0), (1.3 + dx, 2.05 + dy, -2.5), (0.42, 0.3, 0.01), 0.01)
    # дверь (открывается, когда входит Амир) и вешалка
    sc.rbox(m("dframe", (138, 90, 43)), (-1.9, 1.15, -2.53), (0.5, 1.15, 0.03), 0.02)
    sc.rbox(m("door", (196, 140, 80)), (-1.9 - 0.42*door_open, 1.12, -2.48 + 0.35*door_open), (0.44*(1 - 0.85*door_open) + 0.02, 1.08, 0.03), 0.02)
    sc.sphere(m("knob", (245, 166, 35), spec=1.0), (-1.55 - 0.7*door_open, 1.1, -2.42 + 0.3*door_open), 0.04)
    sc.capsule(m("rack", (110, 75, 45)), (-2.85, 0.0, -2.2), (-2.85, 1.9, -2.2), 0.035)
    sc.ell(m("coat", (183, 28, 28)), (-2.75, 1.45, -2.15), (0.16, 0.32, 0.08))
    sc.sphere(m("hat", (253, 216, 53)), (-2.95, 1.85, -2.15), 0.12)
    # доска объявлений с цветными листочками
    sc.rbox(m("cork", (196, 150, 100)), (-0.2, 2.15, -2.53), (0.55, 0.38, 0.03), 0.02)
    for k, (dx, dy, col) in enumerate(((-0.3, 0.15, (253, 216, 53)), (0.05, 0.18, (108, 180, 224)), (0.32, 0.05, (226, 102, 154)), (-0.15, -0.15, (165, 214, 167)), (0.22, -0.18, (255, 255, 255)))):
        sc.rbox(m(f"note{k}", col), (-0.2 + dx, 2.15 + dy, -2.49), (0.12, 0.1, 0.005), 0.005)
    # длинный стол с чаем и печеньем
    sc.rbox(m("ltable", (150, 100, 58)), (0.3, 0.75, -2.15), (1.3, 0.04, 0.3), 0.02)
    for sx in (-1, 1): sc.rbox(m("ltable", (150, 100, 58)), (0.3 + sx*1.2, 0.37, -2.15), (0.04, 0.37, 0.25), 0.01)
    sc.cyly(m("urn", (200, 200, 205), spec=1.0), (-0.6, 0.98, -2.15), 0.14, 0.2, 0.04)
    for k in range(4): sc.cyly(m("cup", (250, 247, 240), spec=1.0), (-0.2 + k*0.22, 0.83, -2.05), 0.05, 0.05, 0.01)
    sc.cyly(m("plate", (250, 247, 240), spec=1.0), (0.95, 0.8, -2.1), 0.18, 0.012, 0.006)
    for dx in (-0.07, 0.05): sc.cyly(m("cookie", (224, 168, 58)), (0.95 + dx, 0.82, -2.1), 0.05, 0.012, 0.006)
    # растение
    sc.cyly(m("pot", (200, 100, 60)), (2.6, 0.22, -1.9), 0.2, 0.22, 0.03)
    for k in range(7):
        a = k*0.9; sc.ell(m("leaf", (67, 160, 71)), (2.6 + 0.18*math.cos(a), 0.65 + 0.08*k, -1.9 + 0.18*math.sin(a)), (0.08, 0.16, 0.05))
    # детский столик (без него — для слоя «рисующий за столиком»)
    if not getattr(__import__('loc1'), 'NO_KTABLE', False):
        sc.cyly(m("ktable", (240, 190, 90)), (TABLE[0], 0.5, TABLE[1]), 0.55, 0.03, 0.02)
        for sx in (-1, 1):
            for sz in (-1, 1): sc.capsule(m("kleg", (220, 160, 70)), (sx*0.32, 0.0, TABLE[1] + sz*0.32), (sx*0.32, 0.48, TABLE[1] + sz*0.32), 0.035)
        for k, col in enumerate(((229, 57, 53), (30, 136, 229), (67, 160, 71), (253, 216, 53))):
            sc.capsule(m(f"cr{k}", col), (0.3 + k*0.05, 0.555, -0.2), (0.33 + k*0.05, 0.555, -0.02), 0.02)

def render(sc):
    img = draw(sc, W, H, CAM["center"], CAM["half"], yaw=CAM["yaw"], pitch=CAM["pitch"], bg=((80, 70, 60), (60, 50, 40)), light=(-0.3, 0.85, 0.55))
    return Image.fromarray((img*255).clip(0, 255).astype(np.uint8))

AMIR_PATH = [(-1.9, -2.15), (0.5, -1.7), (SPOT["amir"][0], SPOT["amir"][1])]
def amir_walk(f):
    seg = [math.dist(AMIR_PATH[k], AMIR_PATH[k + 1]) for k in range(len(AMIR_PATH) - 1)]; d = f*sum(seg); k = 0
    while k < len(seg) - 1 and d > seg[k]: d -= seg[k]; k += 1
    g = min(1.0, d/seg[k]); (x0, z0), (x1, z1) = AMIR_PATH[k], AMIR_PATH[k + 1]
    yaw = 0.2 + (SPOT["amir"][2] - 0.2)*f
    return (x0 + (x1 - x0)*g, z0 + (z1 - z0)*g, yaw)

DOG_PATH = [(DOG[0], DOG[1]), (0.95, -0.35), (0.62, -1.08)]     # все точки дальше 0,8 от центра столика
def dog_run(dp):
    """Путь туда и обратно по ломаной; морда — по направлению бега."""
    if dp <= 0 or dp >= 1: return DOG
    out = dp < 0.5; u = dp*2 if out else (1 - dp)*2; u = u*u*(3 - 2*u)
    seg = min(len(DOG_PATH) - 2, int(u*(len(DOG_PATH) - 1))); f = u*(len(DOG_PATH) - 1) - seg
    (x0, z0), (x1, z1) = DOG_PATH[seg], DOG_PATH[seg + 1]
    x, z = x0 + (x1 - x0)*f, z0 + (z1 - z0)*f
    dx, dz = (x1 - x0, z1 - z0) if out else (x0 - x1, z0 - z1)
    return x, z, math.atan2(dx, dz)

# ---------- состояния ----------
def frame(state, i, n):
    t = i/n; sc = Scene(); kind, _, who = state.partition("_")
    w = math.sin(2*math.pi*t); w2 = 0.5 - 0.5*math.cos(2*math.pi*t)
    if kind == "hello":
        f = min(1.0, i/(n - 3)); door = min(1.0, i/3) if i < n - 2 else 0.6
        hall(sc, door)
        ap = amir_walk(f)          # от двери за спиной Малыша — не сквозь него
        person(sc, "amir", ap, dict(pose=("down", (0.55 + 0.1*w, 1.62, 0.12)), eyes="happy"), oy=0.03*abs(math.sin(math.pi*f*5)) if f < 1 else 0)
        person(sc, "rosa", SPOT["rosa"], dict(pose=("down", (0.55 - 0.1*w, 1.62, 0.12)), face="big"), look_x=ap[0])
        # щенок бежит встречать Амира: обегает столик справа (не сквозь него) и возвращается на место
        dp = min(1.0, i/(n - 4)); x, z, yaw = dog_run(dp)
        EV.puppy(sc, x, z, yaw, "jump" if 0 < dp < 1 else "sit", t)
        kid(sc, "hold", t, look=ap[0]); held_sheet(sc, 0.0)
        return render(sc)
    hall(sc, 0.0)
    if kind == "draw":
        p = i/(n - 1); kid(sc, "draw", t); held_sheet(sc, 0.0); paint_table(sc, p)
        # Роза несёт чай к столику (кадры 0–7), потом смотрит на рисунок
        f = min(1.0, i/7); r0 = (-1.9, -1.9, 0.3); rp = (r0[0] + (SPOT["rosa"][0] - r0[0])*f, r0[1] + (SPOT["rosa"][1] - r0[1])*f, SPOT["rosa"][2])
        person(sc, "rosa", rp, dict(pose=("down", (0.4, 0.98, 0.32)), cup=True, eyes="side" if f >= 1 else "open"), oy=0.03*abs(math.sin(math.pi*f*4)) if f < 1 else 0)
        # Амир думает (чешет затылок), потом наклоняется посмотреть
        if i < 8: person(sc, "amir", SPOT["amir"], dict(pose=("down", (0.12, 1.75, -0.05)), face="meh", eyes="sideL"))
        else: person(sc, "amir", SPOT["amir"], dict(pose=("down", "down"), face="o" if i < 11 else "smile"), look_x=0.0, oy=-0.03)
        # щенок дремлет, на скрип мелка поднимает голову
        EV.puppy(sc, *DOG, "lie" if i < 6 else "sit", t)
    elif kind == "done":
        f = min(1.0, i/5); kid(sc, "turn", t); held_sheet(sc, f)
        person(sc, "rosa", SPOT["rosa"], dict(pose=((0.1, 1.05 + 0.05*abs(w), 0.36), (0.1, 1.05 + 0.05*abs(w), 0.36)), face="big", eyes="happy"))
        person(sc, "amir", SPOT["amir"], dict(pose=("down", (0.45, 1.1, 0.35)), face="big", eyes="happy"))
        sc_t = Toy(sc, SPOT["amir"][0], SPOT["amir"][1], 1.0, yaw=SPOT["amir"][2])
        EV.puppy(sc, *DOG, "jump" if 0 < i < 6 else "beg", t)
    else:
        talker = who if kind in ("talk", "oops") else None
        lx = {"rosa": SPOT["rosa"][0], "amir": SPOT["amir"][0], "dog": DOG[0]}.get(talker, 0.0)
        kid(sc, "cheer" if kind == "cheer" else "hold", t, look=lx/1.2); held_sheet(sc, 1.0)
        for p_ in ("rosa", "amir"):
            if kind == "cheer": kw = dict(pose=("up", "up"), face="big", eyes="happy"); person(sc, p_, SPOT[p_], kw, oy=0.06*abs(math.sin(math.pi*t*2))); continue
            if talker == p_ and kind == "talk": kw = dict(pose=("down", (0.45, 1.3 + 0.08*w2, 0.35)), face="big" if i % 2 == 0 else "smile"); person(sc, p_, SPOT[p_], kw); continue
            if talker == p_ and kind == "oops": kw = dict(pose=("down", (0.04, 1.42, 0.42)), face="line", eyes="closed", head=(0.02*w, 0)); person(sc, p_, SPOT[p_], kw); continue
            if kind == "idle":
                kw = dict(pose=("down", lerp((0.4, 0.98, 0.32), (0.15, 1.3, 0.38), w2)), cup=True) if p_ == "rosa" else dict(pose=("down", (0.15, 1.33, 0.36)), face="meh", eyes="side" if w > 0 else "sideL")
                person(sc, p_, SPOT[p_], kw); continue
            kw = dict(pose=("down", "down"), face="big" if kind == "oops" else "smile")
            person(sc, p_, SPOT[p_], kw, look_x=lx)
        dmode = {"cheer": "jump", "idle": "sit", "talk": "bark" if talker == "dog" else "beg", "oops": "tilt"}[kind]
        if kind == "oops" and talker == "dog": dmode = "lie"
        EV.puppy(sc, *DOG, dmode, t)
    return render(sc)

STATES = {"hello": (12, 220, 1), "draw": (14, 230, 1), "done": (8, 200, 1), "idle": (6, 330, 0), "cheer": (6, 160, 0)}
for w_ in ("rosa", "amir", "dog"): STATES[f"talk_{w_}"] = (4, 260, 0); STATES[f"oops_{w_}"] = (3, 380, 0)

def project(p):
    R = EV.R0; W0, H0, C0 = R.W, R.H, R.CAM
    R.W, R.H, R.CAM = W, H, CAM; q = R.project(p, W, H); R.W, R.H, R.CAM = W0, H0, C0
    return q

def meta(path):
    heads = {"rosa": project((SPOT["rosa"][0], HC + 0.2, SPOT["rosa"][1])), "amir": project((SPOT["amir"][0], HC + 0.2, SPOT["amir"][1])),
             "dog": project((DOG[0], 0.62, DOG[1])), "malysh": project((KIDP[0], HC*0.72 + 0.12, KIDP[1]))}
    y = SHEET_T["y"]; x0, x1 = SHEET_T["x"]; z0, z1 = SHEET_T["z"]
    table = [project((x0, y, z0)), project((x1, y, z0)), project((x1, y, z1)), project((x0, y, z1))]
    c = SHEET_H["c"]; hw, hh = SHEET_H["hw"], SHEET_H["hh"]
    held = [project((c[0] - hw, c[1] + hh, c[2])), project((c[0] + hw, c[1] - hh, c[2]))]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump({"w": W, "h": H, "heads": heads, "table": table, "held": held, "who": ["rosa", "amir", "dog"],
               "states": {k: v[0]*v[1] for k, v in STATES.items()}}, open(path, "w"))

def clip(state, path):
    n, dur, once = STATES[state]
    fr = [frame(state, i, n) for i in range(n)]
    fr[0].save(path, save_all=True, append_images=fr[1:], duration=[dur]*n, loop=1 if once else 0, quality=74, method=4)
    if state == "hello": fr[-1].save(path.replace("hello.webp", "still.webp"), quality=80)

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    meta(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "words", "data", "loc", "T001.json"))
    for st in (sys.argv[2:] or list(STATES)):
        clip(st, os.path.join(out, f"{st}.webp")); print(st, flush=True)
    print("ok")
