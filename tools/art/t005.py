# Тема 5 · Wochentage & Uhrzeit — семья Беккеров и расписание на холодильнике: Яна (рыжее каре, зелёный кардиган),
# Том (короткая борода, круглые очки, тёмно-синее худи), Бен (14, тёмные кудри, оранжевое худи) — вечно опаздывает к ужину,
# Лилли (9, светлые косички, жёлтый дождевик) — плавание по вторникам.
# Дни недели — полоска из 7 клеток (выходные — красные), нужный день закрашен; время — стрелки и закрашенные сектора циферблата.
# Цифры на часах и в календаре можно (это смысл темы); немецкое слово-ответ и сокращения дней не пишем.
# «morgen» в теме 5 — повтор слова темы 1 (der Morgen), отдельного рисунка нет.
from kid import *
from t002 import floor_
from t004 import tile, check, cross, pie

SC = {}
def sc(k, paper):
    def d(f): SC[k] = (paper, f); return f
    return d

G = 186
def jana(x, y=G, s=1.1, **kw):
    a = dict(body="shirt", c=C["green"], c2=C["navy"], hair=("long", C["dorange"])); a.update(kw); return person(x, y, s, **a)
def tom(x, y=G, s=1.15, **kw):
    a = dict(body="shirt", c=C["navy"], c2=C["dgrey"], hair=("short", C["hbrown"]), beard=C["hbrown"], glasses=True); a.update(kw); return person(x, y, s, **a)
def ben(x, y=G, s=1.0, **kw):
    a = dict(body="shirt", c=C["orange"], c2=C["night"], hair=("curly", C["black"])); a.update(kw); return person(x, y, s, **a)
def lilli(x, y=G, s=.8, **kw):
    a = dict(body="dress", c=C["yellow"], hair=("pigtails", C["amber"])); a.update(kw); return person(x, y, s, **a)

# ---------- время и календарь ----------
def week(x, y, on=(), c=C["amber"], w=24, h=22, gap=2, mark=None):
    """полоска недели: 7 клеток, клетки из on закрашены, суббота и воскресенье — с красной рамкой"""
    o = ""
    for k in range(7):
        cx = x + k*(w + gap); fill = c if k in on else WHITE; oc = C["red"] if k >= 5 else INK
        o += f'<rect x="{cx}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{oc}" stroke-width="2.4"/>'
        if mark is not None and k == mark: o += P(f"M{cx+w/2} {y-4} v-8", C["red"], 3) + solid(f"M{cx+w/2-5} {y-10} l5 7 l5 -7 Z", C["red"])
    return o
def sector(x, y, r, m0, m1, c):                  # сектор циферблата от m0 до m1 минут
    if m1 - m0 >= 60: return scribble(f"M{x-r} {y} a{r} {r} 0 1 0 {2*r} 0 a{r} {r} 0 1 0 {-2*r} 0 Z", (x - r, y - r, x + r, y + r), c, outline=False)
    a0, a1 = math.radians(m0*6 - 90), math.radians(m1*6 - 90); big = 1 if (m1 - m0) % 60 > 30 else 0
    d = f"M{x} {y} L{x+r*math.cos(a0):.1f} {y+r*math.sin(a0):.1f} A{r} {r} 0 {big} 1 {x+r*math.cos(a1):.1f} {y+r*math.sin(a1):.1f} Z"
    return scribble(d, (x - r, y - r, x + r, y + r), c, outline=False)
def bclock(x, y, r, h, m, c=C["blue"], shade=None, sc_=C["lemon"]):
    o = circ(x, y, r, c, 4, WHITE)
    if shade: o += sector(x, y, r - 3, shade[0], shade[1], shade[2] if len(shade) > 2 else sc_)
    for k in range(12):
        a = math.radians(k*30); o += P(f"M{x+math.cos(a)*(r-4):.1f} {y+math.sin(a)*(r-4):.1f} L{x+math.cos(a)*(r-9 if k % 3 == 0 else r-6):.1f} {y+math.sin(a)*(r-9 if k % 3 == 0 else r-6):.1f}", INK, 2.4 if k % 3 == 0 else 1.6)
    ah = math.radians((h % 12)*30 + m*0.5 - 90); am = math.radians(m*6 - 90)
    o += P(f"M{x} {y} l{math.cos(ah)*r*.5:.1f} {math.sin(ah)*r*.5:.1f}", INK, 4.4) + P(f"M{x} {y} l{math.cos(am)*r*.78:.1f} {math.sin(am)*r*.78:.1f}", INK, 3)
    return o + dot(x, y, 3.4, C["red"])
def digital(x, y, t, w=84, h=38, c=C["night"], tc=C["lgreen"]):
    return fillrect(x, y, w, h, c, ow=2.6) + txt(x + w/2, y + h*.74, t, int(h*.62), tc)
def calgrid(x, y, cw=22, ch=18, rows=3, marks=None, head=C["red"], today=None):
    """лист календаря: шапка + rows недель по 7 дней; marks = {номер клетки: цвет}"""
    w = cw*7 + 8; hgt = 14 + ch*rows + 6
    o = f'<rect x="{x}" y="{y}" width="{w}" height="{hgt}" rx="4" fill="{WHITE}" stroke="{INK}" stroke-width="2.6"/>' + fillrect(x, y, w, 12, head, ow=2.4)
    o += P(f"M{x+12} {y-4} v8 M{x+w-12} {y-4} v8", INK, 3)
    for i in range(7*rows):
        cx = x + 4 + cw*(i % 7) + cw/2; cy = y + 14 + ch*(i // 7) + ch/2
        if marks and i in marks: o += fillc(cx, cy, min(cw, ch)*.42, marks[i], ow=2)
        else: o += dot(cx, cy, 1.8, C["red"] if i % 7 >= 5 else C["grey"])
        if today == i: o += circ(cx, cy, min(cw, ch)*.55, C["red"], 2.6)
    return o
def cellc(x, i, cw=22, ch=18, y=0): return (x + 4 + cw*(i % 7) + cw/2, y + 14 + ch*(i // 7) + ch/2)
def tcard(x, y, c=C["lemon"]):                    # карточка «встреча» с часиками
    return fillrect(x, y, 34, 26, c, ow=2.4) + clock(x + 17, y + 13, 8, 3, 30, C["dgrey"])
def line_(x0, x1, y, n=8):
    o = P(f"M{x0} {y} H{x1}", INK, 3)
    for k in range(n + 1): o += P(f"M{x0+(x1-x0)*k/n:.1f} {y-6} v12", INK, 1.8)
    return o
def hourglass(x, y, s=1, c=C["amber"]):
    return (P(f"M{x-16*s} {y-30*s} h{32*s} M{x-16*s} {y+30*s} h{32*s}", C["wood"], 5*s) + P(f"M{x-12*s} {y-28*s} L{x+12*s} {y+28*s} M{x+12*s} {y-28*s} L{x-12*s} {y+28*s}", INK, 2.6*s)
            + solid(f"M{x-7*s} {y+26*s} h{14*s} l{-7*s} {-12*s} Z", c) + solid(f"M{x-6*s} {y-22*s} h{12*s} l{-6*s} {9*s} Z", c) + P(f"M{x} {y-12*s} v{24*s}", c, 1.6))
def stopwatch(x, y, r=40, m=10):
    return fillrect(x - 8, y - r - 14, 16, 10, C["dgrey"], ow=2.2) + bclock(x, y, r, 0, m, C["dgrey"], (0, m, C["coral"])) + P(f"M{x+r*.7:.1f} {y-r*.8:.1f} l8 -8", INK, 4)
def plate(x, y, r=20): return f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.4:.1f}" fill="{WHITE}" stroke="{INK}" stroke-width="2.4"/>'
def tablep(x, y, w=110): return fillrect(x, y, w, 8, C["wood"], ow=2.4) + P(f"M{x+10} {y+8} V{G} M{x+w-10} {y+8} V{G}", C["wood"], 5)
def chairp(x, c=C["wood"]): return P(f"M{x} {G} v-34 h22 v34 M{x} {G-34} v-30", c, 4)
def sky_arc(sx, sy, c=C["grey"]): return P("M14 150 Q100 -10 186 150", c, 2, extra='stroke-dasharray="5 6"') + sun(sx, sy, 15, face=False)
def jump(x0, x1, y, c=C["red"], up=True):        # дуга-прыжок над клетками
    return arrow(x0, y, x1, y, c, 3, curve=-18 if up else 18)
def snow(x, y, r=10, c=C["sky"]):
    return "".join(P(f"M{x-r*math.cos(math.radians(a)):.1f} {y-r*math.sin(math.radians(a)):.1f} L{x+r*math.cos(math.radians(a)):.1f} {y+r*math.sin(math.radians(a)):.1f}", c, 3) for a in (0, 60, 120))
def globe(x, y, r=34):
    return fillc(x, y, r, C["sky"], ow=2.8) + solid(f"M{x-20} {y-14} q10 -10 18 0 q4 12 -8 18 q-14 2 -10 -18 Z", C["green"]) + solid(f"M{x+6} {y+4} q12 -6 16 6 q-4 14 -14 10 Z", C["green"]) + P(f"M{x-r} {y} H{x+r}", INK, 1.4)
def door(x, y, w=54, h=96, c=C["wood"]): return fillrect(x, y - h, w, h, c, ow=2.8) + dot(x + w - 10, y - h/2, 3.4, C["amber"])
def pool(y=150): return fillrect(0, y, 200, 200 - y, C["sky"], ow=0, outline=False) + P(f"M0 {y} q12 -6 25 0 t25 0 t25 0 t25 0 t25 0 t25 0 t25 0 t25 0", C["blue"], 3)

# ---------- дни недели ----------
WY = 16
@sc("montag", "grey")
def _(): return week(9, WY, on=(0,)) + floor_() + tom(70, arms=("down", (24, -10)), face="meh", eyes="half") + suitcase(108, 176, C["dbrown"], .8) + cup(150, 120, C["red"])

@sc("dienstag", "blue")
def _(): return week(9, WY, on=(1,)) + pool(130) + circ(96, 128, 14, INK, 2.6, SKIN) + dot(91, 127, 1.8) + dot(101, 127, 1.8) + P("M83 124 q13 -18 26 0", C["red"], 7) + P("M70 134 l-16 -14 M122 134 l16 -14", SKIN, 6) + P("M60 150 q10 -6 20 0 M120 160 q10 -6 20 0", WHITE, 2.4)

@sc("mittwoch", "cream")
def _():
    o = week(9, WY, on=(2,)) + floor_()
    for r_ in range(4):
        for k in range(4): o += f'<rect x="{60+k*20}" y="{96+r_*20}" width="20" height="20" fill="{C["dbrown"] if (r_+k) % 2 else C["tan"]}" stroke="{INK}" stroke-width="1.2"/>'
    o += P("M60 96 h80 v80 h-80 Z", INK, 3)
    return o + fillc(80, 112, 7, WHITE, ow=2) + P("M80 104 v-6", INK, 2) + fillc(120, 152, 7, C["night"], ow=2) + P("M120 144 v-6", INK, 2)

@sc("donnerstag", "lav")
def _(): return week(9, WY, on=(3,)) + floor_() + ben(56, arms=("down", (26, -6)), face="line") + fillrect(96, 100, 64, 44, WHITE, ow=2.4) + txt(128, 130, "2+3", 18, C["blue"]) + P("M128 100 v44", INK, 2)

@sc("freitag", "dusk")
def _(): return week(9, WY, on=(4,)) + floor_() + fillc(100, 126, 46, C["amber"], ow=3) + fillc(100, 126, 38, C["red"], ow=0) + "".join(dot(100 + dx, 126 + dy, 5, C["lemon"]) for dx, dy in ((-16, -10), (12, -16), (18, 10), (-8, 16), (0, 0))) + P("M100 80 V172 M54 126 H146", C["amber"], 2) + moon(174, 64, 12)

@sc("samstag", "mint")
def _(): return week(9, WY, on=(5,), c=C["coral"]) + floor_() + bike(96, 176, C["red"]) + ben(150, s=.8, arms=("up", "down"), face="big", eyes="happy") + sun(30, 64, 12)

@sc("sonntag", "yellow")
def _(): return week(9, WY, on=(6,), c=C["coral"]) + bed(46, 176, 120, C["green"]) + circ(66, 142, 13, INK, 2.6, SKIN) + P("M60 142 h4 M70 142 h4", INK, 2) + P("M54 138 q12 -18 26 -4", C["dorange"], 7) + zzz(110, 112, C["blue"]) + sun(168, 60, 14)

@sc("woche", "cream")
def _(): return week(9, 60, on=range(7), c=C["lemon"]) + P("M12 96 v10 H186 v-10", C["red"], 3) + txt(100, 136, "7", 34, C["red"]) + floor_()

@sc("wochenende", "pink")
def _(): return week(9, WY, on=(5, 6), c=C["coral"]) + P("M139 46 v8 H186 v-8", C["red"], 3) + floor_() + sofa(30, 176, c=C["teal"]) + tom(70, G - 6, .85, arms=("down", "hi"), face="big", eyes="happy") + lilli(126, G - 6, .7, arms=("up", "down"), face="big")

# ---------- часы и время ----------
@sc("uhr", "blue")
def _(): return bclock(100, 96, 70, 10, 10) + floor_()

@sc("uhrzeit", "cream")
def _(): return bclock(60, 96, 44, 7, 30) + txt(122, 104, "=", 26) + digital(136, 78, "7:30", 58, 34) + floor_()

@sc("stunde", "mint")
def _(): return bclock(100, 96, 66, 3, 0, shade=(0, 60, C["lgreen"])) + arrow(150, 22, 176, 50, C["green"], 3, curve=-8) + floor_()

@sc("minute", "yellow")
def _(): return bclock(100, 96, 66, 3, 1, shade=(0, 1, C["coral"])) + circ(103, 34, 14, C["red"], 2.4) + floor_()

@sc("halb", "peach")
def _(): return bclock(100, 96, 66, 3, 30, shade=(0, 30, C["lemon"])) + floor_()

@sc("viertel-vor", "lav")
def _(): return bclock(100, 96, 66, 3, 45, shade=(45, 60, C["coral"])) + floor_()

@sc("viertel-nach", "mint")
def _(): return bclock(100, 96, 66, 3, 15, shade=(0, 15, C["lgreen"])) + floor_()

@sc("kurz-vor", "pink")
def _(): return bclock(100, 96, 66, 6, 57, shade=(57, 60, C["coral"])) + excl(178, 40) + floor_()

@sc("heute", "yellow")
def _(): return calgrid(20, 50, 22, 22, 3, today=9, marks={9: C["lemon"]}) + sun(172, 30, 13) + P("M86 18 v14", C["red"], 3) + solid("M80 30 l6 9 l6 -9 Z", C["red"]) + floor_()

@sc("gestern", "grey")
def _(): x, y = cellc(20, 9, 22, 22, 50); x2, _ = cellc(20, 8, 22, 22, 50); return calgrid(20, 50, 22, 22, 3, today=9, marks={8: C["sky"]}) + arrow(x - 2, y - 18, x2 + 2, y - 18, C["blue"], 3, curve=-10) + floor_()

@sc("vormittag", "yellow")
def _(): return sky_arc(46, 62) + bclock(150, 118, 30, 10, 0) + floor_() + jana(60, s=.9, arms=("down", (26, -6)), face="smile") + suitcase(92, 180, C["dbrown"], .6)

@sc("mittag", "peach")
def _(): return sky_arc(100, 30) + bclock(160, 78, 24, 12, 0) + tablep(40, 150, 120) + plate(80, 148) + plate(124, 148) + P("M72 140 q8 -10 16 0 M116 140 q8 -10 16 0", C["orange"], 4) + floor_()

@sc("nachmittag", "dusk")
def _(): return sky_arc(156, 64) + bclock(44, 70, 24, 15, 0) + floor_() + lilli(100, arms=("down", "hi"), face="big") + fillrect(110, 128, 20, 24, C["red"], ow=2)

@sc("termin", "lav")
def _(): x, y = cellc(14, 10, 22, 20, 30); return calgrid(14, 30, 22, 20, 3, marks={10: C["lemon"]}) + tcard(x - 6, y + 40) + arrow(x + 10, y + 38, x + 4, y + 10, C["red"], 2.6) + floor_() + jana(160, s=.85, arms=("down", (-20, -10)), face="smile")

@sc("puenktlich", "mint")
def _(): return floor_() + door(130, G, 52, 100) + person(96, G, 1.0, c=C["teal"], c2=C["navy"], hair=("short", C["black"]), arms=("down", (26, -20))) + bclock(40, 60, 26, 9, 0) + check(40, 112, 1.2)

@sc("zu-spaet", "pink")
def _(): return floor_() + tablep(10, 150, 110) + plate(40, 148) + plate(86, 148) + chairp(134) + bclock(160, 50, 28, 7, 40, shade=(0, 40, C["coral"])) + jana(40, G, .8, arms=("hip", "hip"), face="frown") + qmark(150, 118, C["red"])

@sc("dauern", "cream")
def _(): return hourglass(62, 100, 1.6) + bclock(150, 100, 34, 2, 0, shade=(0, 40, C["lemon"])) + arrow(110, 56, 186, 56, C["grey"], 2.6, curve=-6) + floor_()

@sc("zeit-haben", "mint")
def _(): return floor_() + sofa(20, 176, c=C["teal"]) + tom(66, G - 6, .9, arms=("down", (24, -14)), face="smile", eyes="happy") + cup(100, 116, C["red"]) + calgrid(118, 30, 10, 10, 3, head=C["green"]) + sun(180, 116, 10)

@sc("sekunde", "grey")
def _(): return stopwatch(100, 108, 54, 1) + floor_()

@sc("viertel", "peach")
def _(): return pie(100, 96, 62, 4, 1, C["orange"]) + floor_()

@sc("punkt-acht", "yellow")
def _(): return bclock(100, 100, 62, 8, 0) + P("M30 40 l14 14 M170 40 l-14 14 M100 22 v12", C["red"], 4) + floor_()

@sc("uebermorgen", "mint")
def _(): x, y = cellc(20, 9, 22, 22, 50); x2, _ = cellc(20, 11, 22, 22, 50); return calgrid(20, 50, 22, 22, 3, today=9, marks={11: C["lgreen"]}) + arrow(x + 2, y - 18, x2 - 2, y - 18, C["green"], 3, curve=-14) + floor_()

@sc("abends", "night")
def _(): return moon(166, 36, 15) + star(130, 26, 4, C["lemon"]) + star(40, 40, 4, C["lemon"]) + tablep(40, 140, 120) + bulb(100, 44) + plate(76, 138) + plate(124, 138) + jana(46, G, .85, arms=("down", "fwd")) + ben(154, G, .85, arms=("fwd", "down"), face="big")

@sc("verschieben", "lav")
def _(): x0, y0 = cellc(14, 7, 24, 26, 40); x1, _ = cellc(14, 9, 24, 26, 40); return calgrid(14, 40, 24, 26, 3, marks={7: C["lgrey"]}) + tcard(x1 - 17, y0 - 13) + P(f"M{x0-8} {y0-8} l16 16 M{x0+8} {y0-8} l-16 16", C["red"], 2.6) + arrow(x0, y0 - 22, x1, y0 - 22, C["blue"], 3, curve=-14) + floor_()

@sc("werktag", "grey")
def _(): return week(9, WY, on=range(5), c=C["sky"]) + floor_() + tom(80, arms=("down", (26, -2)), face="smile") + suitcase(118, 176, C["dbrown"], .9) + bclock(170, 76, 18, 8, 0)

@sc("mitternacht", "night")
def _(): return bclock(100, 100, 62, 12, 0, C["navy"]) + moon(170, 36, 13) + star(26, 30, 5, C["lemon"]) + star(36, 160, 4, C["lemon"]) + star(176, 150, 4, C["lemon"])

@sc("stattfinden", "peach")
def _(): return floor_() + calgrid(126, 24, 9, 9, 3, marks={12: C["red"]}) + P("M20 70 Q100 100 180 70", INK, 1.6) + "".join(solid(f"M{x} {70 + 30*math.sin(math.pi*(x-20)/160):.1f} l8 0 l-4 12 Z", c) for x, c in ((34, C["red"]), (60, C["yellow"]), (86, C["blue"]), (112, C["green"]), (138, C["rasp"]), (164, C["amber"]))) + person(56, G, .8, c=C["red"], arms=("up", "up"), face="big") + lilli(100, arms=("up", "down"), face="big") + ben(146, s=.85, arms=("down", "up"), face="big", eyes="happy")

@sc("kalender", "cream")
def _(): return fillrect(50, 20, 100, 156, C["lgrey"], ow=2.8) + calgrid(60, 40, 11, 26, 4, head=C["blue"], marks={1: C["sky"], 8: C["sky"], 11: C["lemon"], 19: C["coral"]}) + dot(100, 30, 5, C["red"]) + floor_()

@sc("taeglich", "yellow")
def _(): return week(9, 70, on=()) + "".join(sun(9 + 12 + k*26, 81, 6, face=False) for k in range(7)) + "".join(arrow(9 + 18 + k*26, 104, 9 + 34 + k*26, 104, C["grey"], 2, curve=-6) for k in range(6)) + floor_()

@sc("vorgestern", "grey")
def _(): x, y = cellc(20, 9, 22, 22, 50); x2, _ = cellc(20, 7, 22, 22, 50); return calgrid(20, 50, 22, 22, 3, today=9, marks={7: C["sky"]}) + arrow(x - 2, y - 18, x2 + 2, y - 18, C["blue"], 3, curve=-14) + floor_()

@sc("tagsueber", "yellow")
def _(): return P("M14 150 Q100 -10 186 150", C["amber"], 6) + sun(100, 70, 15, face=False) + moon(18, 170, 9, C["lgrey"]) + moon(182, 170, 9, C["lgrey"]) + floor_()

@sc("auf-die-minute", "mint")
def _(): return bclock(82, 100, 60, 9, 0) + circ(82, 46, 18, C["red"], 3) + P("M95 59 l26 26", C["dbrown"], 7) + check(160, 60, 1.2) + floor_()

@sc("unter-der-woche", "blue")
def _(): return week(9, WY, on=range(5), c=C["lemon"]) + floor_() + fillrect(84, 118, 26, 34, C["blue"], ow=2.4) + ben(66, arms=("down", "down"), face="meh") + bclock(150, 110, 28, 7, 0) + P("M128 84 l-8 -8 M172 84 l8 -8", C["red"], 3.4)

@sc("sommerzeit", "yellow")
def _(): return sun(40, 44, 16) + bclock(110, 110, 56, 3, 0) + arrow(160, 70, 176, 112, C["green"], 3.4, curve=-10) + txt(176, 56, "+1", 22, C["green"]) + floor_()

@sc("verabreden", "peach")
def _(): return floor_() + person(40, G, 1.0, body="dress", c=C["rasp"], hair=("long", C["black"]), arms=("down", (24, -36)), skin=C["skin2"]) + person(160, G, 1.0, c=C["teal"], hair=("bun", C["amber"]), arms=((-24, -36), "down")) + mobile(64, 76, C["night"], .9) + mobile(130, 76, C["night"], .9) + bubble(70, 14, 60, 40, 100, 70, cup(100, 44, C["red"], False, .8) + "") + calgrid(84, 104, 5, 5, 2, head=C["green"], marks={3: C["green"]})

@sc("zeitzone", "blue")
def _(): return globe(100, 116, 46) + bclock(36, 50, 24, 9, 0) + bclock(164, 50, 24, 3, 0, C["red"]) + P("M100 70 v92", C["red"], 2, extra='stroke-dasharray="5 5"') + floor_()

@sc("winterzeit", "blue")
def _(): return snow(40, 44, 14) + bclock(110, 110, 56, 3, 0) + arrow(176, 112, 160, 70, C["red"], 3.4, curve=10) + txt(176, 56, "-1", 22, C["red"]) + floor_()

@sc("woechentlich", "mint")
def _(): return "".join(week(9, 34 + r_*40, on=(1,), c=C["lgreen"]) for r_ in range(3)) + P("M45 160 v-104", C["green"], 2, extra='stroke-dasharray="4 5"') + floor_()

@sc("rechtzeitig", "mint")
def _(): return pool(150) + floor_() + lilli(60, G - 30, .8, arms=("up", "up"), face="big", eyes="happy") + bclock(150, 70, 30, 4, 25, shade=(25, 30, C["lgreen"])) + check(150, 124, 1)

@sc("zeitpunkt", "cream")
def _(): return line_(20, 180, 110, 8) + fillc(120, 110, 9, C["red"], ow=2.6) + P("M120 90 v-30", C["red"], 3) + solid("M112 88 l8 12 l8 -12 Z", C["red"]) + bclock(120, 40, 18, 4, 0) + floor_()

@sc("stuendlich", "blue")
def _(): return bclock(36, 96, 28, 1, 0) + bclock(100, 96, 28, 2, 0) + bclock(164, 96, 28, 3, 0) + arrow(62, 60, 76, 60, C["grey"], 2.4, curve=-8) + arrow(126, 60, 140, 60, C["grey"], 2.4, curve=-8) + floor_()

@sc("verabredung", "dusk")
def _(): return floor_() + tablep(66, 136, 68) + cup(86, 132, C["red"]) + cup(116, 132, C["blue"]) + jana(40, arms=("down", (24, -10)), face="big") + person(162, G, 1.05, c=C["teal"], hair=("short", C["black"]), skin=C["skin3"], arms=((-24, -10), "down"), face="big") + bclock(100, 40, 20, 6, 0) + heart(130, 72, .4)

@sc("werktags", "cream")
def _(): return week(9, WY, on=range(5), c=C["sky"]) + floor_() + "".join(book(30 + k*24, 176, (C["red"], C["blue"], C["green"], C["amber"])[k]) for k in range(4)) + person(150, G, 1.0, c=C["coral"], hair=("short", C["black"]), skin=C["skin3"], arms=("down", "hi"))

@sc("viertelstunde", "lav")
def _(): return bclock(100, 96, 66, 4, 35, shade=(20, 35, C["coral"])) + floor_()

@sc("spaetestens", "pink")
def _(): return line_(14, 186, 120, 8) + P("M142 70 v80", C["red"], 6) + bclock(142, 46, 20, 7, 0, C["red"]) + arrow(40, 100, 128, 100, C["green"], 3.4) + floor_()

@sc("regelmaessig", "mint")
def _(): return calgrid(14, 26, 24, 20, 3, marks={0: C["lgreen"], 2: C["lgreen"], 4: C["lgreen"], 7: C["lgreen"], 9: C["lgreen"], 11: C["lgreen"], 14: C["lgreen"], 16: C["lgreen"], 18: C["lgreen"]}) + floor_() + person(100, G, .8, c=C["red"], c2=C["night"], hair=("short", C["amber"]), arms=((-20, -20), (20, -30)), face="big") + motion(70, 150)

@sc("verspaeten", "grey")
def _(): return floor_() + ben(90, arms=((-24, -30), (26, -30)), face="o") + motion(56, 130) + bclock(160, 54, 26, 7, 20, shade=(0, 20, C["coral"])) + excl(186, 100) + P("M110 92 q4 6 0 10", C["sky"], 2.4)

@sc("einplanen", "lav")
def _(): x, y = cellc(14, 9, 24, 24, 30); return calgrid(14, 30, 24, 24, 3, marks={9: C["lemon"]}) + P(f"M{x+6} {y+6} l30 30", C["dbrown"], 6) + solid(f"M{x+2} {y+2} l7 3 l-3 4 Z", INK) + floor_() + jana(160, s=.85, arms=("down", (-24, -14)), face="line")

@sc("oeffnungszeiten", "cream")
def _(): return floor_() + door(70, G, 60, 110) + fillrect(126, 70, 60, 50, WHITE, ow=2.4) + txt(156, 92, "9-18", 16, C["blue"]) + clock(156, 108, 8, 9, 0, C["green"]) + fillrect(78, 100, 44, 18, C["lgreen"], ow=2) + window(14, 70, 44, 50)

@sc("zeitumstellung", "peach")
def _(): return bclock(100, 100, 56, 3, 0) + arrow(150, 50, 166, 94, C["green"], 3.4, curve=-10) + arrow(50, 150, 34, 106, C["red"], 3.4, curve=-10) + txt(176, 36, "+1", 18, C["green"]) + txt(24, 176, "-1", 18, C["red"]) + sun(30, 40, 10, face=False) + snow(176, 164, 9)

@sc("zeitunterschied", "blue")
def _(): return bclock(46, 92, 34, 9, 0) + bclock(154, 92, 34, 3, 0, C["red"]) + P("M46 142 v10 H154 v-10", C["orange"], 3) + txt(100, 176, "6", 22, C["orange"]) + floor_()

@sc("tageszeit", "cream")
def _():
    o = ""
    for k, (c, a) in enumerate(((C["lemon"], -90), (C["sky"], 0), (C["dusk"] if "dusk" in C else C["coral"], 90), (C["navy"], 180))):
        o += sector(100, 96, 66, (a + 90)/6 - 7.5, (a + 90)/6 + 7.5, c)
    return o + circ(100, 96, 66, INK, 3) + sun(100, 54, 11, face=False) + sun(144, 96, 9, face=False, c=C["amber"]) + moon(58, 96, 10) + star(100, 140, 5, C["lemon"]) + floor_()

@sc("kalenderwoche", "lav")
def _(): return calgrid(20, 40, 22, 24, 4, head=C["blue"], marks={i: C["lemon"] for i in range(7, 14)}) + txt(184, 104, "48", 20, C["blue"]) + floor_()

@sc("halbstuendlich", "mint")
def _(): return bclock(100, 96, 66, 3, 0, shade=(0, 30, C["lgreen"])) + fillc(100, 34, 8, C["green"], ow=2) + fillc(100, 158, 8, C["green"], ow=2) + arrow(160, 60, 166, 130, C["green"], 2.6, curve=-14) + floor_()

@sc("fruehestens", "mint")
def _(): return line_(14, 186, 120, 8) + P("M58 70 v80", C["green"], 6) + bclock(58, 46, 20, 8, 0, C["green"]) + arrow(70, 100, 160, 100, C["blue"], 3.4) + P("M30 94 l16 12 M46 94 l-16 12", C["red"], 3) + floor_()

@sc("termin-verlegen", "peach")
def _(): return calgrid(10, 50, 11, 14, 3, head=C["red"], marks={3: C["lgrey"]}) + calgrid(112, 50, 11, 14, 3, head=C["blue"], marks={10: C["lemon"]}) + tcard(124, 120) + arrow(56, 116, 116, 132, C["blue"], 3, curve=10) + floor_()

@sc("gegen-abend", "dusk")
def _(): return fillrect(0, 120, 200, 80, C["coral"], ow=0, outline=False) + sun(100, 126, 22, face=False, c=C["orange"], c2=C["amber"]) + fillrect(0, 132, 200, 68, C["olive"], ow=0, outline=False) + P("M0 132 H200", INK, 2.6) + bclock(160, 50, 24, 6, 0) + house(20, 132, 50, 36, lit=True)

@sc("uhr-umstellen", "yellow")
def _(): return fillrect(88, 34, 16, 14, C["dgrey"], ow=2.4) + bclock(96, 108, 58, 2, 0) + arrow(140, 40, 170, 120, C["red"], 3.6, curve=-24) + arrow(52, 176, 22, 96, C["red"], 3.6, curve=-24) + floor_()

@sc("vorverlegen", "mint")
def _(): x0, y0 = cellc(14, 10, 24, 26, 40); x1, _ = cellc(14, 8, 24, 26, 40); return calgrid(14, 40, 24, 26, 3, marks={10: C["lgrey"]}) + tcard(x1 - 17, y0 - 13, C["lgreen"]) + P(f"M{x0-8} {y0-8} l16 16 M{x0+8} {y0-8} l-16 16", C["red"], 2.6) + arrow(x0, y0 - 22, x1, y0 - 22, C["green"], 3, curve=-14) + floor_()

@sc("zeitverschiebung", "cream")
def _(): return (fillrect(0, 0, 100, 200, PAPER["night"], ow=0, outline=False) + moon(30, 30, 12) + bclock(50, 76, 22, 2, 0, C["navy"])
                 + person(50, G, .9, body="dress", c=C["red"], hair=("long", C["hbrown"]), eyes="half", face="meh", arms=("down", (20, -34))) + mobile(68, 98, C["night"], .8)
                 + sun(170, 30, 13, face=False) + bclock(150, 76, 22, 8, 0) + tom(150, G, .9, arms=((-20, -34), "down"), face="big") + mobile(130, 98, C["night"], .8) + P("M100 0 V200", INK, 2.4))

@sc("viertelstundentakt", "blue")
def _(): return bclock(100, 100, 62, 3, 0) + "".join(fillc(100 + 74*math.cos(math.radians(a)), 100 + 74*math.sin(math.radians(a)), 9, C["green"], ow=2.2) for a in (-90, 0, 90, 180)) + "".join(arrow(100 + 74*math.cos(math.radians(a + 18)), 100 + 74*math.sin(math.radians(a + 18)), 100 + 74*math.cos(math.radians(a + 72)), 100 + 74*math.sin(math.radians(a + 72)), C["grey"], 2.2, curve=-8) for a in (-90, 0, 90, 180))

@sc("wie-spaet", "yellow")
def _(): return floor_() + lilli(48, arms=("down", "up"), face="o") + tom(146, arms=((-22, -16), "down"), face="smile") + bubble(64, 12, 70, 50, 56, 86, clock(99, 37, 16, 0, 0, C["grey"]) + txt(126, 46, "?", 20, C["red"]))

@sc("um-wie-viel-uhr", "peach")
def _(): return floor_() + jana(60, arms=("down", (22, -40)), face="o") + mobile(82, 66, C["night"], .9) + bubble(104, 14, 84, 56, 92, 70, clock(132, 42, 18, 0, 0, C["grey"]) + txt(168, 52, "?", 24, C["red"])) + calgrid(116, 110, 9, 9, 2, head=C["red"])

@sc("passt-dir-das", "mint")
def _(): return floor_() + jana(50, arms=("down", (26, -26)), face="big") + calgrid(70, 52, 9, 10, 3, marks={8: C["lemon"]}) + tom(156, arms=("down", "hi"), hands=(None, "spikes"), face="big") + bubble(86, 0, 40, 34, 70, 48, txt(106, 26, "?", 22, C["red"]))

def book(x, y, c=C["blue"], w=20, h=34): return fillrect(x, y - h, w, h, c, ow=2.4) + P(f"M{x+4} {y-h+6} h{w-8}", WHITE, 2)
def suitcase(x, y, c=C["dbrown"], s=1):
    return fillrect(x, y - 36*s, 46*s, 36*s, c, ow=2.6) + P(f"M{x+15*s} {y-36*s} v-7 h{16*s} v7", INK, 2.6)
from t002 import bulb

KEYS = {
 "der Montag": "montag", "der Dienstag": "dienstag", "der Mittwoch": "mittwoch", "der Donnerstag": "donnerstag", "der Freitag": "freitag",
 "der Samstag": "samstag", "der Sonntag": "sonntag", "die Woche": "woche", "das Wochenende": "wochenende", "die Uhr": "uhr", "die Uhrzeit": "uhrzeit",
 "die Stunde": "stunde", "die Minute": "minute", "halb": "halb", "Viertel vor": "viertel-vor", "Viertel nach": "viertel-nach", "kurz vor": "kurz-vor",
 "heute": "heute", "gestern": "gestern", "der Vormittag": "vormittag", "der Mittag": "mittag", "der Nachmittag": "nachmittag", "der Termin": "termin",
 "pünktlich": "puenktlich", "zu spät": "zu-spaet", "dauern": "dauern", "Zeit haben": "zeit-haben", "die Sekunde": "sekunde", "das Viertel": "viertel",
 "Punkt acht": "punkt-acht", "übermorgen": "uebermorgen", "abends": "abends", "verschieben": "verschieben", "der Werktag": "werktag",
 "die Mitternacht": "mitternacht", "stattfinden": "stattfinden", "der Kalender": "kalender", "täglich": "taeglich", "vorgestern": "vorgestern",
 "tagsüber": "tagsueber", "auf die Minute": "auf-die-minute", "unter der Woche": "unter-der-woche", "die Sommerzeit": "sommerzeit",
 "sich verabreden": "verabreden", "die Zeitzone": "zeitzone", "die Winterzeit": "winterzeit", "wöchentlich": "woechentlich", "rechtzeitig": "rechtzeitig",
 "der Zeitpunkt": "zeitpunkt", "stündlich": "stuendlich", "die Verabredung": "verabredung", "werktags": "werktags", "die Viertelstunde": "viertelstunde",
 "spätestens": "spaetestens", "regelmäßig": "regelmaessig", "sich verspäten": "verspaeten", "einplanen": "einplanen", "die Öffnungszeiten": "oeffnungszeiten",
 "die Zeitumstellung": "zeitumstellung", "der Zeitunterschied": "zeitunterschied", "die Tageszeit": "tageszeit", "die Kalenderwoche": "kalenderwoche",
 "halbstündlich": "halbstuendlich", "frühestens": "fruehestens", "den Termin verlegen": "termin-verlegen", "gegen Abend": "gegen-abend",
 "die Uhr umstellen": "uhr-umstellen", "vorverlegen": "vorverlegen", "die Zeitverschiebung": "zeitverschiebung", "im Viertelstundentakt": "viertelstundentakt",
 "Wie spät ist es?": "wie-spaet", "Um wie viel Uhr?": "um-wie-viel-uhr", "Passt dir das?": "passt-dir-das",
}
