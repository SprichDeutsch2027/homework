# Серия 1 · Hallo & Tschüss — приезд Коваленко на Lindenstraße 12, соседи Роза и Амир, ключ № 12.
from story_art import *

SC = {}
def sc(k, paper):
    def d(f): SC[k] = (paper, f); return f
    return d


def albrecht(x, y=GY, s=1.0, **kw):
    a = dict(body="shirt", c=C["brown"], c2=C["dgrey"], hair=("short", C["lgrey"]), arms=("down", "fwd")); a.update(kw)
    hy = y - 30*s - 36*s - 13*s + 2*s
    keys = circ(x + 22*s, y - 52*s, 4*s, C["grey"], 2) + key12(x + 22*s, y - 46*s, .6*s)
    return person(x, y, s, **a) + P(f"M{x-6*s:.1f} {hy+5*s:.1f} q{6*s:.1f} {-3*s:.1f} {12*s:.1f} 0", C["lgrey"], 3*s) + keys


def facade():
    o = fillrect(150, 18, 158, 168, C["sand"], ow=2.6)                            # дом
    o += P("M146 20 L229 0 L312 20", C["red"], 5)
    for r in range(2):
        for cx in (170, 212, 254, 290):
            o += window(cx - 12, 32 + r * 44, 24, 28, C["wood"], C["ice"] if r else C["lemon"])
    o += doorway(212, 186, 30, 52, C["wood"], C["yellow"])
    o += fillrect(244, 130, 58, 34, C["pink"], ow=2.2)                             # витрина парикмахерской (без надписи)
    o += P("M258 140 l8 10 M266 140 l-8 10", INK, 2) + circ(257, 139, 2.6, INK, 1.6) + circ(267, 139, 2.6, INK, 1.6)
    return o


def sign(x, y, w=64, h=22):
    return fillrect(x, y, w, h, WHITE, ow=2.2) + heart(x + w/2, y + h/2 + 2, .7) + P(f"M{x+8} {y+h} v26 M{x+w-8} {y+h} v26", C["wood"], 3)


@sc("platform", "dusk")
def platform():
    o = fillrect(0, 150, 320, 36, C["grey"], ow=2.2) + ground(186, C["dgrey"])
    o += fillrect(-4, 60, 120, 70, C["red"], ow=2.6) + "".join(window(6 + i * 36, 72, 26, 24, C["dgrey"], C["lemon"]) for i in range(3))   # вагон
    o += P("M0 136 h120", INK, 3) + circ(24, 138, 7, INK, 2.4, C["dgrey"]) + circ(92, 138, 7, INK, 2.4, C["dgrey"])
    o += moon(292, 24, 9) + star(250, 18, 2.5) + star(220, 34, 2)
    o += suitcase(64, 186, C["orange"]) + suitcase(78, 186, C["blue"]) + suitcase(50, 186, C["green"])
    o += opa(26, s=.8, arms=("up", "down")) + oma(110, s=.74) + igor(132, s=.82) + irina(154, s=.78)
    o += danja(176, s=.76) + nika(196, s=.72, face="wow")
    o += fillrect(88, 160, 20, 14, C["lgrey"], ow=2) + persik(98, 172, .45, mood="smug")                      # переноска
    o += snickers(222, 186, .7, side=-1)
    o += rosa(256, 186, .78, arms=("up", "up")) + amir(294, 186, .76, arms=("up", "up")) + sign(244, 74, 64, 22)
    return o


@sc("tram", "cream")
def tram():
    o = fillrect(6, 20, 308, 150, C["yellow"], ow=2.6)
    o += "".join(window(18 + i * 74, 34, 56, 46, C["dgrey"], C["navy"]) for i in range(4)) + star(60, 46, 2) + moon(280, 52, 7)
    o += P("M10 172 h300", INK, 3) + ground(186, C["lgrey"])
    o += P("M30 18 v-12 M290 18 v-12 M20 6 h280", INK, 2.2)
    o += oma(36, 170, .7, arms=("fwd", "fwd"), plate=True) + opa(64, 170, .74)
    o += irina(96, 170, .72) + igor(122, 170, .76)
    o += danja(158, 170, .74, arms=("down", "up"), hands=(None, None)) + mobile(178, 98, C["night"], 1.1)
    o += nika(196, 170, .7) + suitcase(222, 170, C["blue"]) + suitcase(236, 170, C["orange"])
    o += rosa(258, 170, .72) + amir(290, 170, .7)
    o += snickers(140, 186, .55)
    return o


@sc("house", "night")
def house_():
    o = fillrect(0, 0, 320, 200, C["night"], ow=0, outline=False) + moon(40, 30, 11) + star(80, 20, 2.5) + star(120, 44, 2)
    o += facade() + ground(186, C["dgrey"])
    o += albrecht(196, s=.84, face="smile")
    o += opa(96, s=.78, arms=("fwd", "down")) + suitcase(122, 186, C["orange"]) + nika(140, s=.68) + danja(70, s=.72)
    o += snickers(40, 186, .6)
    return o


@sc("key", "dusk")
def key_():
    o = ""
    for i in range(6):
        o += fillrect(30 + i * 44, 186 - i * 24, 44, 24 + i * 24, C["dbrown"] if i % 2 else C["wood"], ow=2)
    o += doorway(276, 66, 34, 54, C["dbrown"], C["dgrey"], open_=False)
    o += persik(232, 90, 1.25, side=-1, mood="smug") + key12(196, 66, 1.6)
    o += sparkle(186, 48) + sparkle(222, 52, C["lemon"], 4)
    o += nika(96, 162, .68, face="wow")
    return o
