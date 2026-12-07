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


@sc("arrival", "cream")
def arrival():
    o = ground(186, C["lgrey"]) + facade() + sun(26, 24, 12, face=False)
    o += suitcase(118, 186, C["orange"]) + suitcase(132, 186, C["blue"]) + suitcase(104, 186, C["green"])
    o += opa(18, s=.82, face="smile") + oma(42, s=.78) + igor(68, s=.86) + irina(92, s=.8)
    o += danja(140, s=.8) + nika(162, s=.76, face="wow")
    o += persik(118, 160, .75, item=None)
    o += snickers(196, 186, .8, side=-1) + bubble(176, 108, 22, 14, 190, 134, P("M181 115 l3 6 l3 -6 l3 6", INK, 1.6))
    o += albrecht(232, s=.88, face="smile")
    return o


@sc("stairs", "peach")
def stairs():
    o = ""
    for i in range(7):                                                              # лестница
        o += fillrect(40 + i * 34, 186 - i * 20, 34, 20 + i * 20, C["wood"] if i % 2 else C["tan"], ow=2)
    o += P("M40 150 L278 30", C["dbrown"], 3) + "".join(P(f"M{60+i*34} {142-i*20+2} v30", C["dbrown"], 2) for i in range(7))
    o += rosa(110, 146, .78) + amir(160, 126, .74, arms=("up", "down"))
    o += suitcase(176, 126, C["blue"])
    o += danja(70, 166, .78, face="smile") + nika(30, 186, .74, face="smile")
    o += persik(258, 66, .62, side=-1) + motion(244, 52, INK, 1, .6)
    return o


@sc("evening", "night")
def evening():
    o = fillrect(0, 0, 320, 200, C["night"], ow=0, outline=False)
    o += window(222, 24, 70, 62, C["wood"], C["navy"]) + moon(262, 46, 10) + star(236, 36, 3) + star(280, 70, 3)
    o += ground(186, C["dbrown"])
    o += suitcase(30, 186, C["orange"]) + suitcase(46, 186, C["blue"]) + suitcase(14, 186, C["green"])
    o += igor(124, 176, .7, face="smile", eyes="closed") + irina(142, 176, .66, eyes="closed")
    o += danja(176, 176, .66, eyes="closed") + nika(200, 176, .62)
    o += sofa(160, 186, 150, C["coral"])
    o += zzz(146, 70, WHITE)
    o += persik(250, 186, .8, side=-1, mood="smug") + key12(232, 182, .8)
    o += fillrect(60, 180, 70, 8, C["ochre"], ow=2) + snickers(94, 184, .8, mood="sleep", side=-1) + zzz(70, 140, WHITE)
    return o
