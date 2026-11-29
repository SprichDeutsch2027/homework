# Тема 2 · Ich heiße … — имя, откуда, языки. Класс господина Йылмаза: Лея, Финн («Лис»), Амира, новенький Ян.
# Букв в рисунках нет: имена — «табличками» с каракулями, языки — флажками в пузырях.
from kid import *
from t001 import board, chalkman, sky, pretzel, fence, sc as _sc_unused, house as _h

SC = {}
def sc(k, paper):
    def d(f): SC[k] = (paper, f); return f
    return d

G = 186; S = 1.25
def yilmaz(x, y=G, s=S, **kw):
    a = dict(body="shirt", c=C["navy"], c2=C["dgrey"], hair=("short", C["black"]), beard=C["black"], tie=C["red"], skin=C["skin2"]); a.update(kw); return person(x, y, s, **a)
def lea(x, y=G, s=1.05, **kw):
    a = dict(body="dress", c=C["teal"], hair=("long", C["hbrown"])); a.update(kw); return person(x, y, s, **a)
def finn(x, y=G, s=1.05, **kw):
    a = dict(body="shirt", c=C["green"], c2=C["navy"], hair=("spiky", C["copper"])); a.update(kw); return person(x, y, s, **a)
def amira(x, y=G, s=1.05, **kw):
    a = dict(body="dress", c=C["violet"], hair=("curly", C["black"]), skin=C["skin3"]); a.update(kw); return person(x, y, s, **a)
def jan(x, y=G, s=1.05, **kw):
    a = dict(body="shirt", c=C["red"], c2=C["dgrey"], hair=("short", C["amber"])); a.update(kw); return person(x, y, s, **a)
def oma(x, y=G, s=1.1, **kw):
    a = dict(body="dress", c=C["plum"], hair=("bun", C["lgrey"]), glasses=True, shawl=[C["red"], C["lemon"]]); a.update(kw); return person(x, y, s, **a)
def mama(x, y=G, s=1.2, **kw):
    a = dict(body="dress", c=C["coral"], hair=("long", C["amber"])); a.update(kw); return person(x, y, s, **a)

# ---------- предметы темы ----------
FLAGS = {"de": ((C["black"], C["red"], C["yellow"]), "h"), "pl": ((WHITE, C["red"]), "h"), "ua": ((C["blue"], C["yellow"]), "h"),
         "it": ((C["green"], WHITE, C["red"]), "v"), "fr": ((C["navy"], WHITE, C["red"]), "v"), "ru": ((WHITE, C["blue"], C["red"]), "h"),
         "sy": ((C["red"], WHITE, C["black"]), "h"), "es": ((C["red"], C["yellow"], C["red"]), "h")}
def flag(x, y, w=30, h=20, k="de", pole=False):
    o = ""
    if pole: o += P(f"M{x} {y+h+22} V{y-2}", C["wood"], 3)
    if k == "tr":
        o += fillrect(x, y, w, h, C["red"], ow=2.2) + circ(x+w*.42, y+h/2, h*.28, WHITE, 2.4) + dot(x+w*.5, y+h/2, h*.24, C["red"]) + dot(x+w*.68, y+h/2, 1.8, WHITE)
        return o
    if k == "gb":
        o += fillrect(x, y, w, h, C["navy"], ow=2.2) + P(f"M{x} {y} L{x+w} {y+h} M{x+w} {y} L{x} {y+h}", WHITE, 3) + P(f"M{x+w/2} {y} V{y+h} M{x} {y+h/2} H{x+w}", WHITE, 5) + P(f"M{x+w/2} {y} V{y+h} M{x} {y+h/2} H{x+w}", C["red"], 2.6)
        return o
    if k == "ca":
        o += fillrect(x, y, w, h, WHITE, ow=2.2) + fillrect(x, y, w*.26, h, C["red"], outline=False) + fillrect(x+w*.74, y, w*.26, h, C["red"], outline=False) + solid(f"M{x+w/2} {y+h*.2} l4 6 l-3 1 l3 5 l-4 -1 l0 4 l-1 0 l0 -4 l-4 1 l3 -5 l-3 -1 Z", C["red"])
        return o + P(f"M{x} {y} h{w} v{h} h{-w} Z", INK, 2.2)
    cols, d = FLAGS[k]; n = len(cols)
    for i, c in enumerate(cols):
        if d == "h": o += fillrect(x, y + h*i/n, w, h/n, c, outline=False, vertical=False)
        else: o += fillrect(x + w*i/n, y, w/n, h, c, outline=False)
    return o + P(f"M{x} {y} h{w} v{h} h{-w} Z", INK, 2.2)
def fbubble(x, y, tx, ty, k="de", w=44, h=32, extra=""):
    return bubble(x, y, w, h, tx, ty, flag(x + w/2 - 13, y + h/2 - 8, 26, 16, k) + extra)
def tag(x, y, w=46, h=22, c=WHITE, band=C["red"], lines=1, hl=None):
    o = fillrect(x, y, w, h, c, ow=2.4) + fillrect(x, y, w, 6, band, outline=False, vertical=False)
    for i in range(lines):
        yy = y + 12 + i*6; col = C["blue"] if hl is None or hl == i else C["lgrey"]
        o += P(f"M{x+6} {yy} q4 -4 8 0 t8 0 t8 0" + (" t8 0" if w > 44 else ""), col, 2.2 if hl == i else 1.8)
    return o
def doc(x, y, w=60, h=76, photo=True, rows=4, hl=None, hc=C["amber"], icon=""):
    o = fillrect(x, y, w, h, WHITE, ow=2.6)
    if photo: o += fillrect(x+6, y+6, 16, 20, C["ice"], ow=1.8) + dot(x+14, y+13, 3, C["skin2"])
    for i in range(rows):
        yy = y + (32 if photo else 12) + i*10
        if hl == i: o += fillrect(x+4, yy-5, w-8, 9, hc, outline=False, vertical=False)
        o += P(f"M{x+8} {yy} h{w-16}", C["grey"], 1.8)
    return o + icon
def globe(x, y, r=30):
    o = fillc(x, y, r, C["sky"], ow=3)
    o += solid(f"M{x-r*.6} {y-r*.3} q{r*.3} {-r*.4} {r*.6} {-r*.2} q{r*.2} {r*.4} {-r*.1} {r*.6} q{-r*.4} {r*.1} {-r*.5} {-r*.4} Z", C["green"])
    o += solid(f"M{x+r*.2} {y+r*.1} q{r*.4} {-r*.2} {r*.5} {r*.2} q{-r*.1} {r*.4} {-r*.4} {r*.4} Z", C["lgreen"])
    return o + P(f"M{x} {y+r} v10 M{x-12} {y+r+10} h24", C["wood"], 3)
def pin(x, y, c=C["red"]):
    return solid(f"M{x} {y} l-6 -10 a7 7 0 1 1 12 0 Z", c) + dot(x, y-13, 2.6, WHITE)
def mapcard(x, y, w=100, h=70, hl=None):
    o = fillrect(x, y, w, h, C["ice"], ow=2.6, vertical=False)
    shapes = [f"M{x+8} {y+12} q14 -6 26 4 q4 14 -6 22 q-14 2 -20 -8 Z", f"M{x+40} {y+10} q18 -4 24 8 q2 12 -10 18 q-12 0 -14 -12 Z",
              f"M{x+70} {y+16} q16 0 20 12 q-2 16 -16 16 q-10 -6 -4 -28 Z", f"M{x+30} {y+40} q16 -4 26 6 q0 14 -14 16 q-14 -2 -12 -22 Z"]
    for i, d in enumerate(shapes):
        o += solid(d, C["orange"] if hl == i else C["lgreen"]) + P(d, C["dgreen"], 1.4)
    return o
def city(x, y, w=110):
    o = ""; cols = [C["ochre"], C["coral"], C["sky"], C["tan"], C["lavender"]]
    for i, (dx, bw, bh) in enumerate(((0, 22, 46), (20, 26, 66), (44, 20, 38), (62, 28, 74), (88, 22, 50))):
        if dx + bw > w: break
        o += fillrect(x+dx, y-bh, bw, bh, cols[i % 5], ow=2.4)
        for wy in range(int(y-bh+8), int(y-8), 12): o += fillrect(x+dx+5, wy, 5, 5, C["yellow"], outline=False) + fillrect(x+dx+bw-10, wy, 5, 5, C["yellow"], outline=False)
    return o
def book(x, y, c=C["blue"], w=30, h=22):
    return fillrect(x, y, w, h, c, ow=2.4) + P(f"M{x+w/2} {y} v{h}", INK, 2) + P(f"M{x+4} {y+6} h8 M{x+w/2+4} {y+6} h8", WHITE, 1.6)
def desk(x, y, w=56):
    return fillrect(x, y, w, 8, C["wood"], ow=2.4) + P(f"M{x+6} {y+8} v22 M{x+w-6} {y+8} v22", C["wood"], 3.4)
def bulb(x, y):
    return fillc(x, y, 10, C["yellow"], ow=2.4) + P(f"M{x-4} {y+10} h8 M{x-3} {y+14} h6", INK, 2.2) + P(f"M{x-16} {y-8} l-5 -3 M{x+16} {y-8} l5 -3 M{x} {y-16} v-6", C["amber"], 2.2)
def seal(x, y, c=C["red"]):
    return fillc(x, y, 9, c, ow=2.2) + P(f"M{x-4} {y+8} l-3 10 l4 -3 l2 4 l2 -11 M{x+4} {y+8} l3 10 l-4 -3 l-2 4", c, 2.4) + sparkle(x, y, C["yellow"], 3)
def baby(x, y, c=C["ice"]):
    return fillc(x, y, 12, c, ow=2.4) + circ(x, y-14, 8, INK, 2.4, SKIN) + dot(x-3, y-15, 1.2) + dot(x+3, y-15, 1.2) + P(f"M{x-2} {y-11} q2 2 4 0", INK, 1.4)
def wave_mark(x, y, c=C["violet"]):
    return P(f"M{x} {y} q4 -5 8 0 t8 0 t8 0", c, 2.6)
def fox(x, y):
    return (solid(f"M{x-12} {y-8} L{x-6} {y-20} L{x-2} {y-9} Z", C["orange"]) + solid(f"M{x+12} {y-8} L{x+6} {y-20} L{x+2} {y-9} Z", C["orange"])
            + solid(f"M{x-13} {y-9} Q{x} {y-14} {x+13} {y-9} L{x} {y+10} Z", C["orange"]) + solid(f"M{x-6} {y+1} L{x} {y+10} L{x+6} {y+1} Q{x} {y+4} {x-6} {y+1} Z", WHITE)
            + dot(x-5, y-4, 1.6) + dot(x+5, y-4, 1.6) + dot(x, y+9, 1.8))
def heart_(x, y, s=.7, c=C["red"]): return heart(x, y, s, c)
def floor_(): return grass(G+2, C["green"])
def classroom():
    return board(14, 10, 172, 66) + P("M0 186 H200", C["wood"], 3)

# ---------- сцены ----------
@sc("heissen", "cream")
def _(): return floor_() + lea(70, arms=("down", "chest"), face="big") + bubble(96, 30, 64, 38, 80, 86, tag(105, 38, 46, 22))

@sc("name", "mint")
def _(): return floor_() + finn(64, arms=("down", "hi")) + tag(100, 70, 76, 40, band=C["blue"]) + P("M104 94 h20 M130 94 h40", C["blue"], 3) + sparkle(178, 58, C["amber"])

@sc("vorname", "yellow")
def _(): return floor_() + finn(52, arms=("down", "point")) + tag(92, 66, 92, 40, band=C["green"]) + fillrect(98, 86, 34, 10, C["amber"], outline=False) + P("M100 91 q5 -5 10 0 t10 0 M140 91 h36", INK, 2.4)

@sc("kommen-aus", "blue")
def _(): return (floor_() + flag(14, 40, 40, 26, "pl", pole=True) + P("M62 120 Q100 90 130 120", C["grey"], 2.4, extra='stroke-dasharray="5 5"')
                 + arrow(118, 112, 134, 124, C["grey"]) + jan(156, arms=("wave", "down")))

@sc("wohnen-in", "peach")
def _(): return city(10, G, 110) + _h(124, G, 62, 46, C["ochre"], C["red"], lit=True) + lea(140, G, s=.7, arms=("hi", "down")) + floor_() + heart_(150, 110)

@sc("sprechen", "cream")
def _(): return floor_() + finn(60, arms=("down", "fwd"), face="big") + waves(84, 92, C["blue"], 1, 3) + bubble(100, 26, 70, 40, 84, 82, dot(118, 46, 3) + dot(134, 46, 3) + dot(150, 46, 3))

@sc("sprache", "pink")
def _(): return (floor_() + amira(100, arms=("down", "down"), face="big") + fbubble(14, 16, 84, 84, "de") + fbubble(76, 6, 100, 74, "gb") + fbubble(138, 18, 116, 84, "sy"))

@sc("deutsch", "yellow")
def _(): return floor_() + classroom() + flag(70, 22, 60, 38, "de") + lea(50, arms=("down", "hi"), s=.9) + finn(150, arms=("hi", "down"), s=.9)

@sc("englisch", "blue")
def _(): return floor_() + lea(64, arms=("down", "fwd"), face="big") + fbubble(96, 24, 80, 82, "gb", 70, 44) + sparkle(178, 40, C["amber"])

@sc("ein-bisschen", "mint")
def _(): return (floor_() + amira(64, arms=("down", (26, -12)), face="meh") + P("M98 66 q4 -4 8 0 M98 76 q4 4 8 0", INK, 2.6)
                 + fbubble(118, 20, 96, 70, "de", 40, 30) + P("M120 66 h36", C["grey"], 2, extra='stroke-dasharray="2 3"'))

@sc("land", "blue")
def _(): return mapcard(20, 30, 160, 110, hl=1) + pin(110, 58) + flag(150, 150, 30, 20, "pl", pole=False) + floor_()

@sc("stadt", "dusk")
def _(): return sky(C["lavender"], 60) + city(30, G, 140) + star(30, 20, 4, C["yellow"]) + floor_()

@sc("sich-vorstellen", "cream")
def _(): return (classroom() + finn(100, arms=("chest", "hi"), face="big") + person(30, G, .7, c=C["rasp"], hair=("pigtails", C["black"]))
                 + person(170, G, .7, c=C["blue"], hair=("short", C["amber"])) + bubble(118, 84, 52, 30, 112, 110, tag(122, 89, 42, 20)))

@sc("lernen", "peach")
def _(): return classroom() + desk(20, 150) + desk(120, 150) + lea(48, 150, .8, arms=("fwd", "down")) + finn(148, 150, .8, arms=("down", "fwd")) + book(32, 136, C["blue"]) + book(132, 136, C["red"]) + chalkman(100, 60)

@sc("verstehen", "yellow")
def _(): return floor_() + lea(100, arms=("down", "up"), face="big", eyes="happy") + bulb(100, 40) + sparkle(60, 60) + sparkle(150, 70, C["blue"])

@sc("leben", "mint")
def _(): return _h(16, G, 80, 60, C["ochre"], C["red"]) + flag(104, 40, 36, 24, "pl", pole=True) + oma(160, arms=("down", "wave")) + floor_() + flower(118, 186, C["red"])

@sc("herkunft", "blue")
def _(): return globe(100, 70, 40) + pin(116, 62) + P("M116 50 Q160 30 170 100", C["red"], 2.4, extra='stroke-dasharray="4 4"') + yilmaz(166, G, .9, arms=("hi", "down")) + floor_()

@sc("heimat", "peach")
def _(): return _h(40, G, 90, 66, C["ochre"], C["red"], lit=True) + heart(150, 60, 1.2, C["red"]) + flag(140, 120, 30, 20, "pl", pole=True) + floor_() + tree(26, G, C["green"])

@sc("nationalitaet", "lav")
def _(): return doc(40, 30, 76, 104, rows=4, hl=2) + flag(126, 60, 46, 30, "de") + P("M118 75 h6", INK, 2) + floor_()

@sc("geboren-sein", "pink")
def _(): return bed(40, 170, 120, C["lilac"]) + baby(100, 142) + star(60, 40, 6, C["yellow"]) + star(150, 30, 5, C["yellow"]) + heart(100, 60, .9) + sparkle(30, 90, C["amber"])

@sc("geburtsort", "blue")
def _(): return mapcard(20, 26, 160, 110) + pin(70, 70) + baby(70, 116, C["lilac"]) + floor_()

@sc("kennenlernen", "mint")
def _(): return floor_() + lea(64, arms=("down", (30, 14))) + amira(140, arms=((30, 14), "down")) + heart(102, 70, .7) + sparkle(80, 50) + sparkle(124, 46, C["blue"])

@sc("neu-hier-sein", "cream")
def _(): return (classroom() + doorway(150, G, 40, 96) + jan(160, G, .95, arms=("down", "hi"), bag=C["orange"], face="o")
                 + lea(40, G, .8, eyes="side") + finn(84, G, .8, eyes="side") + sparkle(184, 80, C["amber"], 6))

@sc("kommen", "peach")
def _(): return doorway(14, G, 44, 100) + yilmaz(84, arms=("down", "hi"), bag=C["brown"]) + motion(60, 120, C["grey"], -1) + clock(160, 40, 18, 8, 0) + floor_()

@sc("wohnen", "yellow")
def _(): return _h(40, G, 120, 90, C["coral"], C["navy"], lit=True) + finn(100, 160, .55, arms=("hi", "down")) + tree(176, G) + floor_()

@sc("freut-mich", "pink")
def _(): return floor_() + lea(60, arms=("down", (32, 14)), face="big") + amira(146, arms=((32, 14), "down"), face="big") + smiley(80, 40, 10) + smiley(126, 40, 10) + heart(103, 30, .6)

@sc("wohnort", "mint")
def _(): return doc(50, 24, 100, 140, rows=5, hl=3, icon=_h(118, 150, 20, 16, C["ochre"], C["red"])) + pin(120, 120)

@sc("heimatland", "blue")
def _(): return mapcard(60, 20, 130, 100, hl=2) + amira(36, G, arms=("down", "point")) + heart(158, 40, .6) + floor_()

@sc("hauptstadt", "yellow")
def _(): return mapcard(20, 20, 160, 110) + star(96, 64, 10, C["red"]) + city(60, 186, 80) + floor_()

@sc("uebersetzen", "cream")
def _(): return (floor_() + jan(36, arms=("down", "hi"), s=.9) + finn(100, arms=("hi", "hi")) + amira(166, arms=("hi", "down"), s=.9)
                 + fbubble(10, 20, 40, 92, "pl", 40, 30) + fbubble(146, 20, 160, 92, "de", 40, 30) + arrow(56, 40, 140, 40, C["red"], 3))

@sc("uebersetzung", "cream")
def _(): return (board(14, 14, 172, 110) + flag(30, 30, 30, 20, "de") + flag(30, 70, 30, 20, "de") + flag(140, 30, 30, 20, "gb") + flag(140, 70, 30, 20, "gb")
                 + arrow(70, 40, 130, 40, WHITE) + arrow(70, 80, 130, 80, WHITE) + yilmaz(100, G, .8, arms=("down", "point")))

@sc("wortschatz", "yellow")
def _(): return (fillrect(50, 110, 100, 56, C["wood"], ow=3) + solid("M46 110 Q100 70 154 110 Z", C["dorange"]) + P("M46 110 Q100 70 154 110 Z", INK, 3)
                 + bubble(30, 30, 34, 24, 70, 100, dot(47, 42, 3, C["blue"])) + bubble(84, 16, 34, 24, 100, 90, dot(101, 28, 3, C["red"])) + bubble(136, 30, 34, 24, 130, 100, dot(153, 42, 3, C["green"]))
                 + sparkle(100, 130, C["yellow"], 7) + sparkle(70, 140, C["amber"]) + sparkle(130, 142, C["amber"]))

@sc("zertifikat", "lav")
def _(): return doc(40, 30, 120, 90, photo=False, rows=4) + seal(136, 100) + flag(54, 40, 24, 16, "gb") + yilmaz(100, G, .75, arms=("up", "up"), face="big")

@sc("ueben", "mint")
def _(): return (floor_() + lea(60, arms=("down", "hi"), face="o") + finn(140, arms=("hi", "down"), face="o")
                 + P("M86 50 a14 14 0 1 1 28 0", C["blue"], 2.6) + arrow(112, 50, 114, 58, C["blue"]) + book(84, 120, C["red"]) + P("M88 70 h24 M90 80 h20", C["grey"], 2))

@sc("verbessern", "yellow")
def _(): return (fillrect(30, 140, 22, 30, C["lgreen"], ow=2.4) + fillrect(64, 116, 22, 54, C["green"], ow=2.4) + fillrect(98, 90, 22, 80, C["emerald"], ow=2.4)
                 + arrow(30, 130, 130, 60, C["red"], 3) + lea(160, arms=("down", "up"), face="big") + floor_() + star(130, 50, 6, C["yellow"]))

@sc("typisch", "cream")
def _(): return floor_() + finn(60, arms=("down", "hi")) + flag(100, 30, 50, 32, "de") + pretzel(150, 120) + tag(96, 90, 46, 22)

@sc("zweisprachig", "pink")
def _(): return floor_() + amira(100, arms=("hi", "hi"), face="big") + fbubble(16, 30, 84, 80, "de") + fbubble(140, 30, 116, 80, "gb")

@sc("nachname", "yellow")
def _(): return board(14, 12, 172, 100) + tag(30, 30, 60, 24, band=C["blue"], lines=2, hl=1) + tag(110, 30, 60, 24, band=C["red"], lines=2, hl=1) + tag(70, 70, 60, 24, band=C["green"], lines=2, hl=1) + yilmaz(100, G, .8, arms=("down", "up"))

@sc("muttersprache", "peach")
def _(): return floor_() + mama(60, arms=("down", "low")) + amira(126, G, .8, arms=("hi", "down")) + bubble(70, 14, 64, 38, 74, 70, heart(86, 32, .5) + flag(96, 25, 26, 16, "sy"))

@sc("fremdsprache", "blue")
def _(): return floor_() + finn(60, arms=("down", "hi"), face="o") + fbubble(96, 28, 80, 80, "fr", 70, 44) + qmark(176, 36, C["red"])

@sc("fliessend", "mint")
def _(): return (floor_() + lea(56, arms=("down", "out"), face="big") + fbubble(90, 20, 76, 82, "gb", 56, 36)
                 + P("M86 110 q20 -12 40 0 t40 0 M86 124 q20 -12 40 0 t40 0", C["blue"], 2.6))

@sc("stammen-aus", "peach")
def _(): return (tree(100, 140, C["green"], s=1.6) + flag(30, 30, 36, 24, "tr", pole=True) + yilmaz(150, G, .9, arms=("hi", "down"))
                 + P("M100 140 l-10 12 M100 140 l8 14 M100 140 l0 16", C["wood"], 2.6) + floor_())

@sc("urspruenglich", "dusk")
def _(): return (fillrect(14, 40, 70, 56, "#e8d3a7", ow=3) + _h(28, 90, 40, 30, C["tan"], C["dorange"]) + arrow(92, 70, 112, 70, C["red"], 3)
                 + _h(120, G, 66, 54, C["ochre"], C["red"], lit=True) + mama(150, G, .6) + floor_())

@sc("dialekt", "mint")
def _(): return (floor_() + P("M0 120 L40 70 L70 110 L100 60 L140 120", C["grey"], 3) + jan(140, arms=("down", "fwd"), face="big")
                 + bubble(20, 130, 80, 30, 120, 120, wave_mark(30, 146) + wave_mark(58, 146, C["green"])))

@sc("sprachkenntnisse", "cream")
def _():
    o = doc(30, 20, 140, 150, photo=False, rows=0)
    for i, k in enumerate(("de", "gb", "fr", "pl")):
        o += flag(46, 34 + i*32, 30, 20, k) + (P(f"M90 {46+i*32} l8 8 l14 -16", C["green"], 3) if i < 3 else P(f"M92 {44+i*32} l12 12 M104 {44+i*32} l-12 12", C["red"], 3))
    return o

@sc("spitzname", "peach")
def _(): return floor_() + finn(70, arms=("down", "chest"), face="big") + bubble(104, 24, 56, 46, 88, 86, fox(132, 48)) + lea(170, G, .8, arms=("hi", "down"), face="big")

@sc("zweitsprache", "blue")
def _(): return floor_() + amira(60, arms=("down", "hi")) + fbubble(94, 12, 80, 74, "sy", 50, 34) + fbubble(110, 54, 82, 86, "de", 54, 36)

@sc("herkunft-erklaeren", "lav")
def _(): return board(14, 10, 172, 96) + mapcard(30, 20, 100, 72, hl=3) + amira(150, G, .95, arms=((-30, -30), "down"), face="big") + flag(140, 30, 30, 20, "sy") + P("M0 186 H200", C["wood"], 3)

@sc("staatsangehoerigkeit", "cream")
def _(): return doc(36, 20, 90, 130, rows=5, hl=2, hc=C["lemon"]) + flag(130, 70, 40, 26, "de") + seal(100, 140, C["blue"])

@sc("aufwachsen", "mint")
def _(): return (floor_() + lea(40, G, .55) + lea(90, G, .8) + lea(150, G, 1.1, face="big") + arrow(50, 120, 140, 70, C["amber"], 2.6, -10) + sun(30, 30, 12))

@sc("gebuertig", "yellow")
def _(): return city(20, G, 110) + baby(150, 150, C["ice"]) + heart(150, 100, .7) + floor_() + star(160, 30, 5, C["amber"])

@sc("akzent", "pink")
def _(): return floor_() + jan(64, arms=("down", "fwd")) + fbubble(96, 20, 80, 82, "de", 66, 40, wave_mark(110, 58, C["red"]) + wave_mark(136, 58, C["red"]))

@sc("sich-verstaendigen", "blue")
def _(): return (floor_() + jan(56, arms=("hi", "up"), face="big") + amira(146, arms=("up", "hi"), face="big")
                 + bubble(20, 20, 46, 32, 50, 76, cup(42, 44, C["red"], False, .7)) + bubble(130, 20, 46, 32, 146, 76, P("M140 36 l8 8 l14 -14", C["green"], 3)) + motion(100, 70, C["orange"]))

@sc("wurzeln", "peach")
def _(): return (tree(100, 120, C["green"], s=1.8) + ground(130, C["sand"]) + P("M100 130 q-20 20 -40 26 M100 130 q0 26 -6 44 M100 130 q22 18 44 22", C["wood"], 4)
                 + flag(30, 150, 26, 16, "tr") + flag(146, 156, 26, 16, "de"))

@sc("doppelname", "lav")
def _(): return board(14, 30, 172, 80) + tag(28, 52, 64, 28, band=C["blue"]) + P("M96 66 h10", WHITE, 4) + tag(110, 52, 64, 28, band=C["rasp"]) + mama(100, G, .8, arms=("down", "up"))

@sc("geburtsname", "pink")
def _(): return baby(60, 120, C["pink"]) + tag(90, 90, 60, 26, band=C["rasp"]) + star(40, 40, 5, C["yellow"]) + heart(150, 50, .7) + bed(20, 186, 160, C["lilac"])

@sc("maedchenname", "peach")
def _(): return (floor_() + mama(60, arms=("down", "hi"), face="big") + think(90, 16, 90, 60, 74, 84, person(124, 66, .5, body="dress", c=C["pink"], hair=("pigtails", C["amber"])) + tag(140, 34, 30, 16, band=C["rasp"])))

@sc("akzentfrei", "mint")
def _(): return floor_() + person(64, G, 1.05, c=C["red"], hair=("short", C["hbrown"]), arms=("down", "fwd"), face="big") + flag(14, 20, 30, 20, "ca") + fbubble(96, 30, 80, 82, "de", 66, 40, P("M146 62 l6 6 l12 -12", C["green"], 3))

@sc("eingebuergert", "cream")
def _(): return doc(30, 20, 90, 120, rows=4) + seal(100, 120, C["red"]) + flag(130, 40, 44, 28, "de", pole=True) + mama(160, G, .7, arms=("up", "down"), face="big") + floor_()

@sc("urspruenglich-aus", "blue")
def _(): return mapcard(10, 20, 180, 120) + flag(20, 120, 26, 16, "sy") + P("M40 110 Q100 40 150 70", C["red"], 2.6, extra='stroke-dasharray="5 5"') + _h(140, 96, 26, 22, C["ochre"], C["red"]) + floor_()

@sc("zweisprachig-aufwachsen", "yellow")
def _(): return floor_() + lea(50, G, .6) + lea(130, G, 1.05, face="big") + arrow(60, 130, 110, 90, C["amber"]) + fbubble(150, 20, 140, 84, "de", 40, 30) + fbubble(96, 14, 124, 80, "gb", 40, 30)

@sc("sich-heimisch-fuehlen", "peach")
def _(): return sofa(40, G, 120, C["coral"]) + jan(100, 176, .8, arms=("down", "up"), face="big", eyes="happy") + heart(150, 50, 1) + cup(60, 140, C["blue"]) + window(150, 80, 40, 40)

@sc("gebrochen-deutsch-sprechen", "grey")
def _(): return floor_() + jan(64, arms=("down", "fwd"), face="meh") + fbubble(96, 30, 80, 82, "de", 66, 40, P("M126 32 l6 12 l-8 6 l8 14 l-4 10", INK, 2.4))

@sc("mehrsprachig", "lav")
def _():
    o = classroom()
    for i, (x, k) in enumerate(((30, "de"), (66, "pl"), (102, "tr"), (138, "sy"), (172, "gb"))): o += flag(x-14, 28 + (i % 2)*20, 28, 18, k)
    return o + lea(40, G, .75) + finn(80, G, .75) + amira(120, G, .75) + jan(160, G, .75)

@sc("zungenbrecher", "pink")
def _(): return floor_() + finn(60, arms=("down", "up"), face="o") + bubble(90, 24, 96, 56, 84, 86, P("M100 52 q6 -16 12 0 t12 0 q-4 14 -12 4 q8 -18 18 -6 t14 6 t12 -4", C["rasp"], 2.4)) + P("M60 98 q4 6 8 0", C["red"], 3)

@sc("migrationshintergrund", "blue")
def _(): return suitcase(30, 160, C["orange"]) + arrow(66, 150, 110, 150, C["grey"], 3) + _h(120, G, 66, 52, C["ochre"], C["red"], lit=True) + flag(20, 30, 30, 20, "tr") + flag(60, 40, 30, 20, "pl") + flag(100, 30, 30, 20, "sy") + floor_()

@sc("wie-heisst-du", "mint")
def _(): return floor_() + lea(60, arms=("down", (24, 2))) + jan(150, arms=("down", "down")) + bubble(40, 16, 78, 40, 70, 74, tag(48, 26, 40, 20) + qmark(102, 36, C["blue"]))

@sc("woher-kommst-du", "blue")
def _(): return floor_() + finn(60, arms=("down", (24, 2))) + amira(150, arms=("down", "down")) + bubble(40, 12, 84, 46, 70, 74, globe(66, 30, 12)[:0] + fillc(66, 34, 12, C["sky"], ow=2.4) + qmark(104, 38, C["blue"]))

KEYS = {
 "heißen": "heissen", "der Name": "name", "der Vorname": "vorname", "kommen aus": "kommen-aus", "wohnen in": "wohnen-in", "sprechen": "sprechen",
 "die Sprache": "sprache", "Deutsch": "deutsch", "Englisch": "englisch", "ein bisschen": "ein-bisschen", "das Land": "land", "die Stadt": "stadt",
 "sich vorstellen": "sich-vorstellen", "lernen": "lernen", "verstehen": "verstehen", "leben": "leben", "die Herkunft": "herkunft", "die Heimat": "heimat",
 "die Nationalität": "nationalitaet", "geboren sein": "geboren-sein", "der Geburtsort": "geburtsort", "kennenlernen": "kennenlernen",
 "neu hier sein": "neu-hier-sein", "kommen": "kommen", "wohnen": "wohnen", "Freut mich": "freut-mich", "der Wohnort": "wohnort",
 "das Heimatland": "heimatland", "die Hauptstadt": "hauptstadt", "übersetzen": "uebersetzen", "die Übersetzung": "uebersetzung",
 "der Wortschatz": "wortschatz", "das Zertifikat": "zertifikat", "üben": "ueben", "verbessern": "verbessern", "typisch": "typisch",
 "zweisprachig": "zweisprachig", "der Nachname": "nachname", "die Muttersprache": "muttersprache", "die Fremdsprache": "fremdsprache",
 "fließend": "fliessend", "stammen aus": "stammen-aus", "ursprünglich": "urspruenglich", "der Dialekt": "dialekt",
 "die Sprachkenntnisse": "sprachkenntnisse", "der Spitzname": "spitzname", "die Zweitsprache": "zweitsprache",
 "die Herkunft erklären": "herkunft-erklaeren", "die Staatsangehörigkeit": "staatsangehoerigkeit", "aufwachsen": "aufwachsen",
 "gebürtig": "gebuertig", "der Akzent": "akzent", "sich verständigen": "sich-verstaendigen", "die Wurzeln": "wurzeln",
 "der Doppelname": "doppelname", "der Geburtsname": "geburtsname", "der Mädchenname": "maedchenname", "akzentfrei": "akzentfrei",
 "eingebürgert": "eingebuergert", "ursprünglich aus": "urspruenglich-aus", "zweisprachig aufwachsen": "zweisprachig-aufwachsen",
 "sich heimisch fühlen": "sich-heimisch-fuehlen", "gebrochen Deutsch sprechen": "gebrochen-deutsch-sprechen", "mehrsprachig": "mehrsprachig",
 "der Zungenbrecher": "zungenbrecher", "der Migrationshintergrund": "migrationshintergrund", "Wie heißt du?": "wie-heisst-du",
 "Woher kommst du?": "woher-kommst-du",
}
