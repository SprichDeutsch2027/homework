"""Картинки серий сериала-RPG (07.12): широкие сцены 320×200 мелками, семья Коваленко, Персик и Сникерс.
    cd tools/art
    python3 story_art.py s001 out_s1            → out_s1/*.png + out_s1/sheet.png (смотреть!)
    python3 story_art.py s001 out_s1 --export   → ещё и ../../words/img/story/T001/<сцена>.webp (640 px)
Сцены серии — модуль sNNN.py: SC = {"slug": (бумага, функция)} как в tNNN.py; slug = имя в @pic серии.
Ники на одежде семьи (как на «диване») здесь не рисуются: в картинках нет букв."""
import importlib, os, subprocess, sys, zlib
import kid
from kid import *
import family as fam

# семья без ников на одежде
fam.patch = lambda *a, **k: ""
fam.NICK = {k: " " for k in fam.NICK}
_panel = fam.panel
fam.panel = lambda x, yb, s, w, c, text, size, tc=INK, top=4, h=16: f'<rect x="{x-w/2*s:.1f}" y="{yb+top*s:.1f}" width="{w*s:.1f}" height="{h*s:.1f}" fill="{c}" stroke="none"/>'

W, H = 320, 200
GY = 186                                   # линия пола сцены


def svgw(inner, paper_c, w=W, h=H):
    s = kid.svg(inner, paper_c)
    s = s.replace('viewBox="0 0 200 200" width="520" height="520"', f'viewBox="0 0 {w} {h}" width="{w*2}" height="{h*2}"')
    return s.replace('width="200" height="200"', f'width="{w}" height="{h}"')


# ---------- семья (масштаб сцены) ----------
def igor(x, y=GY, s=1.0, **kw): kw.setdefault("tape", False); return fam.igor(x, y, s, **kw)
def irina(x, y=GY, s=.93, **kw): kw.setdefault("marker", False); return fam.irina(x, y, s, **kw)
def danja(x, y=GY, s=.95, **kw): kw.setdefault("chips", False); return fam.danya(x, y, s, **kw)
def nika(x, y=GY, s=.9, **kw): kw.setdefault("phone", False); return fam.nika(x, y, s, **kw)
def oma(x, y=GY, s=.9, **kw): kw.setdefault("plate", False); return fam.lyuda(x, y, s, **kw)
def opa(x, y=GY, s=.95, **kw): kw.setdefault("book", False); return fam.vitya(x, y, s, **kw)


# ---------- Персик: рыжий полосатый кот ----------
def persik(x, y=GY, s=1.0, side=1, mood="smug", item=None):
    o = C["orange"]; d = C["dorange"]
    sx = lambda v: x + side * v * s
    g = []
    g.append(fillc(x, y - 11 * s, 11 * s, o, ow=2.4))                                   # тело
    g.append(fillc(sx(9), y - 27 * s, 8.5 * s, o, ow=2.4))                              # голова
    g.append(solid(f"M{sx(3):.1f} {y-32*s:.1f} l{side*1*s:.1f} {-9*s:.1f} l{side*6*s:.1f} {6*s:.1f} Z", o))
    g.append(solid(f"M{sx(11):.1f} {y-34*s:.1f} l{side*5*s:.1f} {-7*s:.1f} l{side*2*s:.1f} {8*s:.1f} Z", o))
    g.append(P(f"M{sx(-9):.1f} {y-8*s:.1f} q{side*-14*s:.1f} {-2*s:.1f} {side*-10*s:.1f} {-18*s:.1f}", o, 4.2 * s))   # хвост
    for k in (-4, 0, 4):                                                                  # полоски
        g.append(P(f"M{x+k*s-3*s:.1f} {y-19*s:.1f} q{2*s:.1f} {4*s:.1f} 0 {8*s:.1f}", d, 1.6))
    g.append(P(f"M{sx(5):.1f} {y-31*s:.1f} l{side*2*s:.1f} {3*s:.1f} M{sx(12):.1f} {y-32*s:.1f} l{side*-1*s:.1f} {3*s:.1f}", d, 1.4))
    if mood == "smug":
        g.append(P(f"M{sx(5):.1f} {y-28*s:.1f} h{side*3*s:.1f} M{sx(11):.1f} {y-28*s:.1f} h{side*3*s:.1f}", INK, 1.6))
    else:
        g.append(dot(sx(6.5), y - 28 * s, 1.5 * s) + dot(sx(12.5), y - 28 * s, 1.5 * s))
    g.append(dot(sx(9.5), y - 24.5 * s, 1.2 * s, C["pink"]))
    g.append(P(f"M{sx(13):.1f} {y-24*s:.1f} h{side*6*s:.1f} M{sx(13):.1f} {y-22.5*s:.1f} l{side*6*s:.1f} {1.5*s:.1f}", INK, .9))
    if item == "key":
        g.append(key12(sx(16), y - 20 * s, s * .8))
    return "".join(g)


def key12(x, y, s=1.0):
    c = C["amber"]
    return (circ(x, y, 3.4 * s, c, 2.4) + P(f"M{x+3.4*s:.1f} {y:.1f} h{9*s:.1f} M{x+10*s:.1f} {y:.1f} v{3*s:.1f} M{x+12.4*s:.1f} {y:.1f} v{2.4*s:.1f}", c, 2.2))


# ---------- Сникерс: шоколадный пёс, белое пятно, одно ухо торчит ----------
def snickers(x, y=GY, s=1.0, side=1, mood="happy", run=False):
    b = C["brown"]; sx = lambda v: x + side * v * s
    g = []
    lift = 3 * s if run else 0
    for lx, ph in ((-8, -1), (-3, 1), (5, -1), (10, 1)):                                    # лапы
        dx = ph * 3 * s if run else 0
        g.append(P(f"M{sx(lx):.1f} {y-9*s:.1f} l{dx:.1f} {9*s-lift:.1f}", b, 3.6 * s))
    g.append(fillrect(x - 14 * s, y - 20 * s - lift, 28 * s, 13 * s, b, ow=2.4))           # тело
    g.append(fillc(sx(4), y - 13 * s - lift, 4 * s, WHITE, ow=0, outline=False))          # белое пятно
    g.append(fillc(sx(17), y - 26 * s - lift, 9.5 * s, b, ow=2.4))                        # голова
    g.append(solid(f"M{sx(13):.1f} {y-31*s-lift:.1f} l{side*-3*s:.1f} {-9*s:.1f} l{side*6*s:.1f} {4*s:.1f} Z", C["dbrown"]))   # торчащее ухо
    g.append(solid(f"M{sx(21):.1f} {y-31*s-lift:.1f} q{side*7*s:.1f} {2*s:.1f} {side*5*s:.1f} {10*s:.1f} q{side*-3*s:.1f} {-3*s:.1f} {side*-5*s:.1f} {-8*s:.1f} Z", C["dbrown"]))  # висячее
    g.append(fillc(sx(24), y - 22 * s - lift, 3.6 * s, C["tan"], ow=1.8))                  # морда
    g.append(dot(sx(26.5), y - 23.5 * s - lift, 1.6 * s))                                   # нос
    g.append(dot(sx(17), y - 27 * s - lift, 1.4 * s))
    if mood == "happy":
        g.append(P(f"M{sx(22):.1f} {y-19.5*s-lift:.1f} q{side*2*s:.1f} {3*s:.1f} {side*4*s:.1f} 0", INK, 1.4) + solid(f"M{sx(23.5):.1f} {y-18.5*s-lift:.1f} q{side*1*s:.1f} {4*s:.1f} {side*2*s:.1f} 0 Z", C["red"]))
    g.append(P(f"M{sx(-14):.1f} {y-18*s-lift:.1f} q{side*-6*s:.1f} {-6*s:.1f} {side*-3*s:.1f} {-12*s:.1f}", b, 3 * s))   # хвост
    if mood == "happy": g.append(motion(sx(-19), y - 30 * s - lift, INK, -side, .6))
    return "".join(g)


# ---------- рендер ----------
def main():
    mod = importlib.import_module(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    only = [a for a in sys.argv[3:] if not a.startswith("--")]
    done = []
    for k, (paper, f) in mod.SC.items():
        if only and k not in only: continue
        kid.seed(zlib.crc32(k.encode())); kid._id[0] = 0
        open(f"{out}/{k}.svg", "w").write(svgw(f(), kid.PAPER[paper]))
        subprocess.run(["rsvg-convert", f"{out}/{k}.svg", "-o", f"{out}/{k}.png"], check=True)
        done.append(k)
    from PIL import Image, ImageDraw
    ims = [Image.open(f"{out}/{k}.png").convert("RGB") for k in done]
    if ims:
        sheet = Image.new("RGB", (2 * 650, ((len(ims) + 1) // 2) * 425), "white"); d = ImageDraw.Draw(sheet)
        for n, (k, im) in enumerate(zip(done, ims)):
            x, y = (n % 2) * 650, (n // 2) * 425; sheet.paste(im, (x + 5, y + 5)); d.text((x + 8, y + 408), k, fill="black")
        sheet.save(f"{out}/sheet.png")
    if "--export" in sys.argv:
        tid = int(sys.argv[1][1:]); dst = os.path.join(os.path.dirname(__file__), "..", "..", "words", "img", "story", f"T{tid:03d}")
        os.makedirs(dst, exist_ok=True)
        for k in done:
            Image.open(f"{out}/{k}.png").convert("RGB").save(f"{dst}/{k}.webp", "WEBP", quality=82)
    print(len(done), "сцен")


if __name__ == "__main__":
    main()
