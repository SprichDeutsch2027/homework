# Тема 6 · Meine Familie — Лилли делает плакат «Моя семья» и с бабушкой Гизелой раскладывает фото.
# Беккеры как в теме 5: Яна (рыжие длинные волосы, зелёный кардиган), Том (борода, круглые очки, тёмно-синее худи),
# Бен (14, тёмные кудри, оранжевое худи), Лилли (9, светлые косички, жёлтое платье).
# Новые: бабушка Гизела (седой пучок, очки, сиреневое платье, шаль), тётя Лиза (сестра Яны, из темы 4: бордовый пиджак, хвост),
# Штефан (спутник жизни Лизы, полицейский: синяя фуражка), Ханна (кузина Тома, из Вены), подруга Лилли Эмма (бирюзовое платье).
# Кто «то самое слово» — над тем красная стрелка вниз (mark). Букв в картинках нет; знак «=» и «?» в пузыре можно.
from kid import *
from t002 import floor_, bulb, baby
from t004 import lisa
from t005 import jana, tom, ben, lilli, G, plate, tablep, chairp
from t001 import hannah as _hannah, wheel, lighthouse, cat, board

SC = {}
def sc(k, paper):
    def d(f): SC[k] = (paper, f); return f
    return d

def hy(y, s): return y - 77*s
def gisela(x, y=G, s=1.05, **kw):
    a = dict(body="dress", c=C["lilac"], hair=("bun", C["lgrey"]), glasses=True, shawl=[C["plum"], C["rasp"]]); a.update(kw); return person(x, y, s, **a)
def stefan(x, y=G, s=1.15, **kw):
    a = dict(body="shirt", c=C["navy"], c2=C["night"], hair=("short", C["black"]), hat=("cap", C["blue"])); a.update(kw); return person(x, y, s, **a)
def hannah(x, y=G, s=1.05, **kw): return _hannah(x, y, s, **kw)
def emma(x, y=G, s=.78, **kw):
    a = dict(body="dress", c=C["emerald"], hair=("long", C["black"]), skin=C["skin2"]); a.update(kw); return person(x, y, s, **a)
def nora(x, y=G, s=1.05, **kw):
    a = dict(body="shirt", c=C["coral"], c2=C["navy"], hair=("bun", C["hbrown"])); a.update(kw); return person(x, y, s, **a)
def cousin(x, y=G, s=1.0, **kw):
    a = dict(body="shirt", c=C["purple"], c2=C["navy"], hair=("spiky", C["amber"])); a.update(kw); return person(x, y, s, **a)
def onkel(x, y=G, s=1.2, **kw):
    a = dict(body="shirt", c=C["dgreen"], c2=C["dgrey"], hair=("bald", C["hbrown"]), beard=C["hbrown"]); a.update(kw); return person(x, y, s, **a)
def man_(x, y=G, s=1.1, c=C["teal"], hc=C["black"], **kw):
    a = dict(body="shirt", c=c, c2=C["night"], hair=("short", hc)); a.update(kw); return person(x, y, s, **a)
def woman_(x, y=G, s=1.05, c=C["rasp"], hc=C["hbrown"], **kw):
    a = dict(body="dress", c=c, hair=("long", hc)); a.update(kw); return person(x, y, s, **a)
def kid_(x, y=G, s=.75, c=C["sky"], hc=C["amber"], girl=False, **kw):
    a = dict(body="dress" if girl else "shirt", c=c, c2=C["navy"], hair=("pigtails" if girl else "short", hc)); a.update(kw); return person(x, y, s, **a)

# ---------- предметы темы ----------
def mark(x, y, c=C["red"]):                        # стрелка вниз: «вот он / вот она»
    return P(f"M{x} {y-22} v16", c, 3.6) + solid(f"M{x-7} {y-8} l7 9 l7 -9 Z", c)
def head(x, y, r=12, hair=("short", C["hbrown"]), skin=SKIN, beard=None, glasses=False, face="smile", eyes="open", body=None):
    """портрет для фото: плечи цвета body, голова с причёской, лицо"""
    s = r/13; ht, hc = hair; o = ""
    if body: o += scribble(f"M{x-r*1.5:.1f} {y+r*2.2:.1f} Q{x-r*1.4:.1f} {y+r*.9:.1f} {x:.1f} {y+r*.9:.1f} Q{x+r*1.4:.1f} {y+r*.9:.1f} {x+r*1.5:.1f} {y+r*2.2:.1f} Z", (x - r*1.5, y + r*.9, x + r*1.5, y + r*2.2), body, ow=2.4)
    if ht == "long": o += P(f"M{x-r:.1f} {y:.1f} Q{x-r-3*s:.1f} {y+14*s:.1f} {x-r+1:.1f} {y+20*s:.1f} M{x+r:.1f} {y:.1f} Q{x+r+3*s:.1f} {y+14*s:.1f} {x+r-1:.1f} {y+20*s:.1f}", hc, 5*s)
    if ht == "pigtails": o += fillc(x - r - 4*s, y + 2*s, 5*s, hc, ow=2.2) + fillc(x + r + 4*s, y + 2*s, 5*s, hc, ow=2.2)
    o += circ(x, y, r, INK, 2.6*s + .4, skin)
    if ht == "curly":
        for a in range(190, 355, 22): aa = math.radians(a); o += dot(x + math.cos(aa)*r*.95, y + math.sin(aa)*r*.95, 4.6*s, hc)
        o += dot(x - r*.98, y + 3*s, 4*s, hc) + dot(x + r*.98, y + 3*s, 4*s, hc)
    elif ht in ("short", "pigtails", "long", "bun"):
        o += solid(f"M{x-r-1:.1f} {y+1:.1f} Q{x-r:.1f} {y-r-3*s:.1f} {x:.1f} {y-r-1*s:.1f} Q{x+r:.1f} {y-r-3*s:.1f} {x+r+1:.1f} {y+1:.1f} Q{x+4*s:.1f} {y-8*s:.1f} {x-r-1:.1f} {y+1:.1f} Z", hc)
        if ht == "bun": o += fillc(x, y - r - 4*s, 5*s, hc, ow=2.2)
    elif ht == "spiky": o += P(f"M{x-r+1:.1f} {y-r*0.55:.1f} l3 -7 l3 6 l3 -8 l3 8 l3 -7 l3 7 l3 -6", hc, 2.6*s)
    elif ht == "bald": o += P(f"M{x-r:.1f} {y-2*s:.1f} q-2 6 1 9 M{x+r:.1f} {y-2*s:.1f} q2 6 -1 9", hc, 4*s)
    if beard: o += P(f"M{x-r+2:.1f} {y+5*s:.1f} Q{x:.1f} {y+r+8*s:.1f} {x+r-2:.1f} {y+5*s:.1f}", beard, 4*s)
    o += face_(x, y, s, face, eyes)
    if glasses: o += circ(x - 4.6*s, y - 1*s, 3.6*s, INK, 1.4) + circ(x + 4.6*s, y - 1*s, 3.6*s, INK, 1.4)
    return o + f'<g opacity="0.85">{dot(x-8*s, y+4*s, 2.2*s, CHEEK)}{dot(x+8*s, y+4*s, 2.2*s, CHEEK)}</g>'
H_JANA = dict(hair=("long", C["dorange"]), body=C["green"])
H_TOM = dict(hair=("short", C["hbrown"]), beard=C["hbrown"], glasses=True, body=C["navy"])
H_BEN = dict(hair=("curly", C["black"]), body=C["orange"])
H_LILLI = dict(hair=("pigtails", C["amber"]), body=C["yellow"])
H_GIS = dict(hair=("bun", C["lgrey"]), glasses=True, body=C["lilac"])
H_LISA = dict(hair=("short", C["hbrown"]), body=C["cherry"])
def photo(x, y, w, h, inner="", frame=C["wood"], bg=C["ice"], ow=5):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bg}" stroke="none"/>' + inner
            + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{frame}" stroke-width="{ow}"/>')
def ring(x, y, r=9, c=C["amber"], w=3.6):
    return circ(x, y, r, c, w) + fillc(x, y - r - 3, 3.4, C["ice"], ow=1.6)
def rings(x, y, r=11): return circ(x - r*.55, y, r, C["amber"], 3.8) + circ(x + r*.55, y, r, C["ochre"], 3.8) + sparkle(x + r*1.6, y - r, C["amber"], 4)
def bheart(x, y, s=1.0):                              # разбитое сердце
    return heart(x - 3*s, y, s, C["red"]) + heart(x + 3*s, y, s, C["coral"]) + P(f"M{x} {y-8*s:.1f} l-4 6 l5 5 l-4 6 l3 6", WHITE, 2.4*s)
def roof(x0, x1, y, h=40, c=C["red"]):
    return P(f"M{x0} {y} L{(x0+x1)/2} {y-h} L{x1} {y}", c, 6)
def brace(x0, x1, y, c=C["red"], up=True):           # фигурная скобка над группой
    d = -1 if up else 1
    return P(f"M{x0} {y} q0 {d*8} 8 {d*8} H{(x0+x1)/2-6} q6 0 6 {d*8} q0 {-d*8} 6 {-d*8} H{x1-8} q8 0 8 {-d*8}", c, 3)
def pram(x, y, c=C["sky"]):
    return (scribble(f"M{x-34} {y-40} A34 26 0 0 0 {x+34} {y-40} Z", (x - 34, y - 40, x + 34, y - 14), c)
            + scribble(f"M{x-34} {y-40} Q{x-32} {y-74} {x} {y-70} L{x} {y-40} Z", (x - 34, y - 74, x, y - 40), C["navy"])
            + P(f"M{x+34} {y-40} l14 -16 h8", INK, 3) + circ(x - 20, y - 6, 9, INK, 3) + circ(x + 20, y - 6, 9, INK, 3)
            + circ(x + 12, y - 48, 8, INK, 2.4, SKIN) + dot(x + 9, y - 49, 1.2) + dot(x + 15, y - 49, 1.2) + P(f"M{x+10} {y-45} q2 2 4 0", INK, 1.4))
def doc_(x, y, w=80, h=104, rows=5, boxes=True):
    o = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{WHITE}" stroke="{INK}" stroke-width="2.8"/>'
    for k in range(rows):
        yy = y + 16 + k*(h - 24)/rows
        if boxes: o += f'<rect x="{x+8}" y="{yy-6}" width="10" height="10" fill="none" stroke="{INK}" stroke-width="2"/>'
        o += P(f"M{x+(24 if boxes else 8)} {yy} h{w-(32 if boxes else 16)}", C["grey"], 2.4)
    return o
def tick(x, y, c=C["green"]): return P(f"M{x-5} {y} l4 5 l8 -10", c, 3.4)
def xmark(x, y, r=8, c=C["red"]): return P(f"M{x-r} {y-r} l{2*r} {2*r} M{x+r} {y-r} l{-2*r} {2*r}", c, 3.6)
def helmet(x, y, s=1.1, c=C["yellow"]):            # каска на голове человека s
    h_ = hy(y, s); r = 13*s
    return solid(f"M{x-r-3:.1f} {h_-3*s:.1f} Q{x:.1f} {h_-r-12*s:.1f} {x+r+3:.1f} {h_-3*s:.1f} Z", c) + P(f"M{x-r-5:.1f} {h_-3*s:.1f} H{x+r+5:.1f}", C["amber"], 3.4) + P(f"M{x:.1f} {h_-r-6*s:.1f} v6", C["amber"], 2.2)
def gear(x, y, r=14, c=C["grey"]):
    o = ""
    for k in range(8):
        a = math.radians(k*45); o += P(f"M{x+math.cos(a)*r:.1f} {y+math.sin(a)*r:.1f} L{x+math.cos(a)*(r+6):.1f} {y+math.sin(a)*(r+6):.1f}", c, 5)
    return fillc(x, y, r, c, ow=2.6) + circ(x, y, r*.35, INK, 2.4, WHITE) + o
def blueprint(x, y, w=60, h=44):
    return fillrect(x, y, w, h, C["blue"], ow=2.6) + P(f"M{x+8} {y+h-8} h{w*.5:.0f} v{-h*.5:.0f} h{w*.25:.0f}", WHITE, 2) + circ(x + w*.75, y + h*.35, 6, WHITE, 2)
def uni(x, y, w=90, h=60):
    o = solid(f"M{x-6} {y-h} L{x+w/2} {y-h-26} L{x+w+6} {y-h} Z", C["lgrey"]) + P(f"M{x-6} {y-h} L{x+w/2} {y-h-26} L{x+w+6} {y-h} Z", INK, 2.6)
    for k in range(4): o += fillrect(x + 6 + k*(w - 16)/3, y - h + 4, 10, h - 8, C["tan"], ow=2.4)
    return o + P(f"M{x-4} {y} h{w+8} M{x} {y-h} h{w}", INK, 3.4)
def gradcap(x, y, c=C["night"]):
    return solid(f"M{x-18} {y} L{x} {y-8} L{x+18} {y} L{x} {y+8} Z", c) + fillrect(x - 9, y + 2, 18, 8, c, ow=2) + P(f"M{x+12} {y+2} v12", C["amber"], 2.2) + dot(x + 12, y + 15, 2.6, C["amber"])
def broom(x, y, s=1):
    return P(f"M{x} {y} L{x+30*s:.1f} {y-70*s:.1f}", C["wood"], 4*s) + scribble(f"M{x-12*s:.1f} {y+12*s:.1f} L{x-4*s:.1f} {y-6*s:.1f} L{x+8*s:.1f} {y-2*s:.1f} L{x+8*s:.1f} {y+16*s:.1f} Z", (x - 12*s, y - 6*s, x + 8*s, y + 16*s), C["amber"], ow=2.2)
def bucket(x, y, c=C["blue"]):
    return scribble(f"M{x-14} {y-26} h28 l-4 26 h-20 Z", (x - 14, y - 26, x + 14, y), c, ow=2.6) + P(f"M{x-14} {y-26} q14 -18 28 0", INK, 2)
def basket(x, y, c=C["tan"]):
    return scribble(f"M{x-22} {y-24} h44 l-6 24 h-32 Z", (x - 22, y - 24, x + 22, y), c, ow=2.6) + fillc(x - 8, y - 28, 7, C["rasp"], ow=1.8) + fillc(x + 8, y - 30, 8, C["sky"], ow=1.8)
def armchair(x, y, c=C["rasp"]):
    return fillrect(x - 4, y - 74, 60, 52, c, ow=3) + fillrect(x - 10, y - 34, 72, 22, c, ow=3) + fillrect(x - 14, y - 50, 12, 38, c, ow=2.6) + fillrect(x + 54, y - 50, 12, 38, c, ow=2.6) + P(f"M{x-6} {y-12} v12 M{x+58} {y-12} v12", C["wood"], 4)
def yarn(x, y, c=C["coral"]):
    return fillc(x, y, 10, c, ow=2.4) + P(f"M{x-8} {y-4} q8 4 16 -2 M{x-9} {y+3} q9 4 18 -2", WHITE, 1.4) + P(f"M{x+8} {y-6} q12 -14 24 -20", c, 1.6)
def umbrella(x, y, r=46, c=C["red"]):
    d = f"M{x-r} {y} Q{x-r} {y-r*.9:.1f} {x} {y-r*.9:.1f} Q{x+r} {y-r*.9:.1f} {x+r} {y} q{-r/4:.1f} -8 {-r/2:.1f} 0 q{-r/4:.1f} -8 {-r/2:.1f} 0 q{-r/4:.1f} -8 {-r/2:.1f} 0 q{-r/4:.1f} -8 {-r/2:.1f} 0 Z"
    return scribble(d, (x - r, y - r*.9, x + r, y), c) + P(f"M{x} {y-r*.9:.1f} v-6", INK, 3)
def rain(xs):
    return "".join(P(f"M{x} {y} l-3 8", C["blue"], 2.2) for x, y in xs)
def stork(x, y):
    return (solid(f"M{x-30} {y} Q{x-10} {y-16} {x+22} {y-6} Q{x+6} {y+10} {x-30} {y} Z", WHITE) + P(f"M{x-30} {y} Q{x-10} {y-16} {x+22} {y-6} Q{x+6} {y+10} {x-30} {y} Z", INK, 2.4)
            + P(f"M{x-14} {y-4} l-14 -22 l26 10", INK, 2.4) + solid(f"M{x-28} {y-26} l26 10 l-8 4 Z", C["dgrey"])
            + P(f"M{x+22} {y-6} q10 -4 14 -16", INK, 3) + circ(x + 38, y - 24, 6, INK, 2.4, WHITE) + dot(x + 40, y - 25, 1.4)
            + P(f"M{x+44} {y-24} l18 6", C["orange"], 3.6) + P(f"M{x-8} {y+2} l-6 16 M{x+2} {y+2} l-2 16", C["orange"], 2.6))
def bundle(x, y, c=C["ice"]):
    return fillc(x, y, 12, c, ow=2.4) + circ(x - 4, y - 4, 6, INK, 2, SKIN) + dot(x - 6, y - 5, 1.1) + dot(x - 2, y - 5, 1.1) + P(f"M{x} {y-12} q0 -12 8 -14", INK, 1.6)
def box_(x, y, w=34, h=28, c=C["tan"]):
    return fillrect(x, y - h, w, h, c, ow=2.6) + P(f"M{x} {y-h+8} h{w} M{x+w/2} {y-h} v8", C["wood"], 2.2)
def candle(x, y, c=WHITE, h=30):
    return fillrect(x - 5, y - h, 10, h, c, ow=2.2) + P(f"M{x} {y-h} v-4", INK, 1.6) + solid(f"M{x} {y-h-16} q6 8 0 12 q-6 -4 0 -12 Z", C["amber"])
def xtree(x, y):
    o = ""
    for k, (w, h) in enumerate(((60, 30), (48, 28), (34, 26))):
        yy = y - 12 - k*22; o += scribble(f"M{x-w/2} {yy} L{x} {yy-h-10} L{x+w/2} {yy} Z", (x - w/2, yy - h - 10, x + w/2, yy), C["dgreen"], ow=2.6)
    o += fillrect(x - 6, y - 12, 12, 12, C["wood"], ow=2.2) + star(x, y - 90, 8, C["yellow"])
    return o + "".join(dot(x + dx, y + dy, 3, c) for dx, dy, c in ((-14, -20, C["red"]), (12, -32, C["blue"]), (-8, -46, C["amber"]), (8, -60, C["red"]), (-2, -72, C["blue"])))
def bolt(x, y, c=C["amber"]): return solid(f"M{x} {y} l-10 18 h8 l-6 18 l16 -22 h-8 l6 -14 Z", c)
def nest(x, y):
    o = scribble(f"M{x-40} {y-14} Q{x} {y+20} {x+40} {y-14} Z", (x - 40, y - 14, x + 40, y + 10), C["wood"], ow=2.8)
    return o + P(f"M{x-42} {y-12} q20 6 40 0 t40 0 M{x-36} {y-4} q18 6 36 0 t36 0", C["tan"], 2)
def chick(x, y, r=12, c=C["yellow"], open_=True):
    o = fillc(x, y, r, c, ow=2.4) + dot(x - r*.3, y - r*.25, 1.8) + dot(x + r*.3, y - r*.25, 1.8)
    if open_: o += solid(f"M{x-5} {y+1} L{x} {y-3} L{x+5} {y+1} L{x} {y+8} Z", C["orange"])
    return o
def bird_(x, y, s=1, c=C["blue"]):
    return fillc(x, y, 16*s, c, ow=2.6) + fillc(x + 14*s, y - 12*s, 9*s, c, ow=2.4) + dot(x + 16*s, y - 14*s, 1.8) + solid(f"M{x+22*s} {y-12*s} l9 3 l-9 3 Z", C["orange"]) + P(f"M{x-14*s} {y-4*s} l-12 -6", c, 4)
def lollipop(x, y, c=C["rasp"]): return P(f"M{x} {y} v24", C["tan"], 2.4) + fillc(x, y, 8, c, ow=2)
def ball(x, y, r=12): return fillc(x, y, r, C["red"], ow=2.4) + P(f"M{x-r} {y} Q{x} {y-8} {x+r} {y} M{x} {y-r} Q{x+6} {y} {x} {y+r}", WHITE, 2)
def balloon(x, y, c=C["red"], sx=None, sy=None):
    return fillc(x, y, 14, c, ow=2.4) + P(f"M{x} {y+14} Q{x-4} {y+30} {sx if sx else x} {sy if sy else y+46}", INK, 1.6) + solid(f"M{x-3} {y+14} l3 4 l3 -4 Z", c)
def bookopen(x, y, w=150, h=90):
    return (f'<path d="M{x} {y} Q{x+w/4} {y-8} {x+w/2} {y} V{y+h} Q{x+w/4} {y+h-8} {x} {y+h} Z" fill="{WHITE}" stroke="{INK}" stroke-width="2.8"/>'
            + f'<path d="M{x+w/2} {y} Q{x+w*3/4} {y-8} {x+w} {y} V{y+h} Q{x+w*3/4} {y+h-8} {x+w/2} {y+h} Z" fill="{WHITE}" stroke="{INK}" stroke-width="2.8"/>')
def poster(x, y, w, h): return fillrect(x, y, w, h, C["lemon"], ow=2.8) + P(f"M{x+6} {y-4} l4 8 M{x+w-6} {y-4} l-4 8", C["red"], 2.6)
def eq(x, y, c=C["red"]): return P(f"M{x-10} {y-5} h20 M{x-10} {y+5} h20", c, 4)
def ruler_(x, y0, y1):
    o = fillrect(x, y1, 16, y0 - y1, C["lemon"], ow=2.6)
    for k in range(int((y0 - y1)/10)): o += P(f"M{x} {y0-k*10} h{8 if k % 2 else 12}", INK, 1.8)
    return o
def ringbox(x, y):
    return fillrect(x - 14, y - 12, 28, 14, C["cherry"], ow=2.4) + solid(f"M{x-14} {y-12} L{x-12} {y-28} H{x+12} L{x+14} {y-12} Z", C["cherry"]) + ring(x, y - 16, 6, C["amber"], 3)

# ---------- семья ----------
@sc("familie", "yellow")
def _(): return roof(10, 190, 92, 62) + floor_() + tom(38, s=1.0, arms=("down", (20, 6)), face="big") + jana(80, s=.95, arms=((-18, 8), (18, 8)), face="big") + ben(124, s=.88, arms=((-16, 8), (16, 8)), face="smile") + lilli(164, s=.72, arms=((-16, 4), "up"), face="big", eyes="happy") + heart(100, 46, .8)

@sc("eltern", "peach")
def _(): return floor_() + tom(52, s=1.1, arms=("down", (30, 8)), face="big") + jana(148, s=1.05, arms=((-30, 8), "down"), face="big") + lilli(100, s=.66, arms=((-18, -22), (18, -22)), face="big", eyes="happy") + mark(52, 76) + mark(148, 80) + heart(100, 40, .9)

@sc("vater", "blue")
def _(): return floor_() + tom(80, s=1.25, arms=("down", (34, 18)), face="big") + lilli(146, s=.72, arms=((-20, -8), "up"), face="big", eyes="happy") + mark(80, 60) + heart(150, 60, .6)

@sc("mutter", "pink")
def _(): return floor_() + jana(84, s=1.2, arms=("down", (32, 16)), face="big") + lilli(146, s=.72, arms=((-22, -6), "up"), face="big", eyes="happy") + mark(84, 64) + heart(150, 60, .6)

@sc("bruder", "mint")
def _(): return floor_() + ben(72, s=1.05, arms=("down", (24, 4)), face="smile") + lilli(140, s=.78, arms=((-30, -16), "down"), face="big") + mark(72, 70)

@sc("schwester", "lav")
def _(): return floor_() + jana(62, s=1.05, arms=("down", (26, -6)), face="big") + lisa(138, s=1.05, arms=((-26, -6), "down"), face="big") + mark(138, 72) + heart(100, 60, .6)

@sc("geschwister", "yellow")
def _(): return floor_() + ben(70, s=1.0, arms=("down", (28, 14)), face="big") + lilli(130, s=.8, arms=((-26, 8), "up"), face="big", eyes="happy") + brace(56, 144, 66) + mark(70, 52) + mark(130, 52)

@sc("kind", "mint")
def _(): return floor_() + lilli(96, s=.95, arms=("down", (18, -30)), face="big", eyes="happy") + balloon(128, 36, C["red"], 118, 96) + ball(56, 172, 12) + sun(170, 30, 12, face=False)

@sc("sohn", "cream")
def _(): return floor_() + jana(34, s=.9, arms=("down", (26, -6)), face="smile") + tom(166, s=.95, arms=((-26, -6), "down"), face="smile") + ben(100, s=1.0, arms=("down", "down"), face="big") + mark(100, 74) + heart(66, 52, .5) + heart(134, 52, .5)

@sc("tochter", "pink")
def _(): return floor_() + jana(34, s=.9, arms=("down", (26, -6)), face="smile") + tom(166, s=.95, arms=((-26, -6), "down"), face="smile") + lilli(100, s=.85, arms=("up", "up"), face="big", eyes="happy") + mark(100, 96) + heart(66, 52, .5) + heart(134, 52, .5)

@sc("mann", "blue")
def _(): return floor_() + tom(70, s=1.3, arms=("down", (30, 6)), face="big") + jana(150, s=.95, arms=((-28, 6), "down"), face="smile") + mark(70, 54)

@sc("frau", "pink")
def _(): return floor_() + tom(50, s=.95, arms=("down", (28, 6)), face="smile") + jana(130, s=1.3, arms=((-30, 6), "down"), face="big") + mark(130, 54)

@sc("verheiratet", "yellow")
def _(): return floor_() + tom(62, s=1.1, arms=("down", (26, 10)), face="big") + jana(138, s=1.05, arms=((-26, 10), "down"), face="big") + bubble(66, 6, 68, 40, 100, 70, rings(100, 26, 10)) + heart(100, 134, .5)

@sc("ledig", "lav")
def _(): return floor_() + lisa(76, s=1.15, arms=("down", (26, -34)), face="smile") + bubble(112, 20, 66, 50, 106, 70, ring(145, 50, 10) + xmark(145, 46, 15)) + cup(150, 180, C["teal"]) + flower(30, 186, C["rasp"])

@sc("heiraten", "peach")
def _():
    veil = solid("M128 62 Q150 70 156 150 Q140 120 128 62 Z", C["white"]) + P("M128 62 Q150 70 156 150", C["lgrey"], 1.8)
    return (floor_() + veil + person(66, G, 1.15, c=C["black"], c2=C["black"], hair=("short", C["hbrown"]), tie=C["red"], arms=("down", (28, 8)), face="big")
            + person(132, G, 1.1, body="dress", c=C["white"], hair=("bun", C["hbrown"]), arms=((-28, 8), (20, -14)), hands=(None, None), face="big") + bouquet(156, 92)
            + rings(100, 30, 10) + "".join(dot(x, y, 2.6, c) for x, y, c in ((30, 40, C["rasp"]), (50, 20, C["amber"]), (170, 30, C["sky"]), (182, 60, C["rasp"]), (20, 76, C["sky"]), (150, 12, C["amber"]))))

@sc("ehemann", "mint")
def _(): return floor_() + photo(140, 18, 50, 40, head(155, 38, 8, **H_TOM) + head(176, 38, 8, **H_JANA)) + tom(70, s=1.25, arms=("down", (30, -10)), face="big") + ring(102, 104, 5) + jana(150, s=.9, arms=((-24, 6), "down"), face="smile") + mark(70, 58)

@sc("ehefrau", "pink")
def _(): return floor_() + photo(10, 18, 50, 40, head(25, 38, 8, **H_TOM) + head(46, 38, 8, **H_JANA)) + tom(50, s=.9, arms=("down", (24, 6)), face="smile") + jana(130, s=1.25, arms=((-30, -10), "down"), face="big") + ring(98, 104, 5) + mark(130, 58)

@sc("partner", "blue")
def _(): return floor_() + lisa(62, s=1.0, arms=("down", (26, 10)), face="big") + stefan(136, s=1.2, arms=((-26, 10), "down"), face="big") + heart(100, 62, .7) + mark(136, 48)

@sc("partnerin", "lav")
def _():
    def wh(x, s):
        yb = G - 66*s; return P(f"M{x-6} {yb+1:.1f} L{x} {yb+16:.1f} L{x+6} {yb+1:.1f}", WHITE, 1.8) + fillc(x, yb + 19, 3.6, C["lgrey"], ow=1.6)
    return floor_() + man_(64, s=1.15, c=C["red"], hc=C["amber"], arms=("down", (26, 10)), face="big") + wh(64, 1.15) + woman_(140, s=1.1, c=C["red"], hc=C["black"], arms=((-26, 10), "down"), face="big") + wh(140, 1.1) + heart(102, 64, .6) + mark(140, 54)

@sc("baby", "cream")
def _(): return floor_() + pram(96, 182) + star(40, 40, 6, C["yellow"]) + star(160, 34, 5, C["yellow"]) + heart(150, 76, .6)

# ---------- работа и жизнь ----------
@sc("arbeiten-als", "grey")
def _(): return floor_() + tom(70, s=1.2, arms=("down", (30, -4)), face="smile") + helmet(70, G, 1.2) + blueprint(110, 92, 64, 44) + gear(160, 158, 12) + gear(130, 170, 8, C["amber"])

@sc("von-beruf-sein", "cream")
def _(): return board(70, 22, 120, 78) + P("M84 46 h40 M84 62 h60 M84 78 h30", WHITE, 2.6) + floor_() + jana(44, s=1.15, arms=("down", (34, -30)), face="big") + P("M80 70 L102 50", C["wood"], 3) + book(120, 148, C["red"]) + book(146, 148, C["blue"])

@sc("studieren", "mint")
def _(): return floor_() + uni(96, G - 2, 92, 62) + cousin(54, s=1.1, arms=("down", (24, 6)), face="big") + book(64, 132, C["red"], 22, 30) + gradcap(54, 76)

@sc("bei-den-eltern-wohnen", "yellow")
def _(): return P("M10 186 V96 L100 30 L190 96 V186", C["red"], 5) + window(144, 104, 30, 30) + floor_() + tom(44, s=.95, arms=("down", (20, 6)), face="smile") + jana(84, s=.9, arms=((-20, 6), (20, 6)), face="smile") + ben(126, s=1.0, arms=((-20, 6), "down"), face="big") + mark(126, 92)

@sc("familienstand", "grey")
def _(): return doc_(44, 22, 112, 150, rows=5) + tick(57, 43) + tick(57, 69) + ring(124, 94, 7) + tick(57, 95) + circ(62, 95, 12, C["red"], 2.6) + P("M164 150 l14 -50", C["blue"], 4) + solid("M164 150 l-2 8 l6 -4 Z", INK)

@sc("geschieden", "grey")
def _(): return floor_() + man_(46, s=1.1, c=C["teal"], arms=("down", "down"), face="sad") + woman_(154, s=1.05, c=C["coral"], arms=("down", "down"), face="sad") + bheart(100, 70, 1.4) + ring(84, 130, 7) + ring(118, 136, 7) + motion(18, 120, C["grey"], -1) + motion(182, 120, C["grey"], 1)

@sc("juenger", "mint")
def _(): return floor_() + ben(70, s=1.15, arms=("down", (22, 4)), face="smile") + lilli(134, s=.72, arms=((-20, 4), "up"), face="big", eyes="happy") + mark(134, 108) + P("M160 132 v34", C["green"], 3.4) + solid("M154 160 l6 10 l6 -10 Z", C["green"])

@sc("einzelkind", "peach")
def _(): return floor_() + woman_(40, s=1.05, c=C["teal"], hc=C["black"], skin=C["skin2"], arms=("down", (28, 8)), face="smile") + man_(160, s=1.1, c=C["olive"], arms=((-28, 8), "down"), face="smile") + emma(100, arms=((-18, 0), (18, 0)), face="big") + star(100, 88, 10, C["amber"])

@sc("haushalt", "lav")
def _(): return floor_() + ben(60, s=1.0, arms=((24, -10), (30, -10)), face="meh", eyes="half") + broom(84, 150, 1.0) + P("M70 176 q-8 -6 -14 0 M64 168 q-6 -8 -12 -2", C["lgrey"], 2.4) + bucket(132, G) + basket(172, G) + plate(170, 150, 16) + plate(170, 144, 16) + plate(170, 138, 16)

@sc("enkel", "cream")
def _(): return floor_() + gisela(64, s=1.1, arms=("down", (30, 6)), face="big") + ben(140, s=.95, arms=((-28, 6), "down"), face="big") + heart(100, 56, .6) + mark(140, 76)

@sc("enkelin", "pink")
def _(): return floor_() + gisela(70, s=1.1, arms=("down", (30, 8)), face="big") + lilli(138, s=.75, arms=((-24, -4), "up"), face="big", eyes="happy") + heart(104, 56, .6) + mark(138, 104)

@sc("cousin", "blue")
def _(): return wheel(168, 74, 26) + floor_() + cousin(104, s=1.05, arms=("down", "hi"), face="big") + mark(104, 76) + lilli(40, s=.75, arms=("down", (26, -20)), face="big")

@sc("cousine", "pink")
def _(): return wheel(30, 60, 24) + floor_() + tom(64, s=1.05, arms=("down", (28, 6)), face="big") + hannah(140, arms=((-28, 6), "hi"), face="big") + mark(140, 70)

@sc("sich-gut-verstehen", "yellow")
def _(): return floor_() + ben(70, s=1.0, arms=("down", (26, -32)), face="laugh", eyes="happy") + lilli(132, s=.8, arms=((26, -36), "down"), face="laugh", eyes="happy") + sparkle(104, 86, C["amber"], 8) + smiley(100, 40, 12) + heart(150, 40, .5)

@sc("onkel", "peach")
def _(): return lighthouse(172, G) + floor_() + onkel(66, s=1.25, arms=("down", (28, 4)), face="big") + lilli(124, s=.72, arms=((-24, -6), "hi"), face="big", eyes="happy") + mark(66, 58)

@sc("zwilling", "mint")
def _():
    one = lambda x: head(x, 76, 22, hair=("short", C["amber"]), body=C["red"], face="big")
    return photo(24, 26, 152, 120, one(66) + one(134)) + eq(100, 120, C["red"]) + floor_()

@sc("verlobt", "lav")
def _(): return floor_() + hannah(60, arms=("down", (24, -20)), face="o") + man_(140, s=1.1, c=C["blue"], hc=C["hbrown"], arms=((-34, -2), "down"), face="big") + ringbox(92, 120) + heart(60, 40, .6) + heart(140, 40, .6) + sparkle(100, 60, C["amber"])

@sc("erwachsen", "grey")
def _(): return ruler_(18, G, 50) + floor_() + tom(80, s=1.3, arms=("down", "hi"), face="big") + kid_(150, s=.6, c=C["orange"], hc=C["hbrown"], arms=("up", "down"), face="big") + P("M38 72 H66", C["red"], 3) + mark(80, 54)

@sc("aelter", "mint")
def _(): return floor_() + ben(72, s=1.15, arms=("down", (22, 4)), face="big") + lilli(134, s=.72, arms=((-20, 4), "down"), face="smile") + mark(72, 76) + P("M36 112 v-34", C["green"], 3.4) + solid("M30 84 l6 -10 l6 10 Z", C["green"])

@sc("in-rente-sein", "yellow")
def _(): return floor_() + armchair(56, G) + gisela(86, G - 22, .9, arms=((22, 14), (-4, 20)), face="big", eyes="happy") + P("M96 132 l20 -14 M102 134 l18 -18", C["grey"], 2.4) + yarn(140, 170) + sun(170, 34, 13) + cup(30, 150, C["blue"])

@sc("getrennt-leben", "grey")
def _(): return house(4, 150, 58, 50) + house(138, 150, 58, 50, wall=C["sky"], roof=C["navy"]) + floor_() + man_(34, s=.8, c=C["olive"], arms=("down", "hi"), face="smile") + woman_(166, s=.78, c=C["teal"], hc=C["black"], skin=C["skin2"], arms=("hi", "down"), face="smile") + emma(100, arms=((-24, -10), (24, -10)), face="meh") + arrow(84, 112, 62, 112, C["grey"], 2.6) + arrow(116, 112, 138, 112, C["grey"], 2.6)

def half(girl):
    o = (head(100, 30, 12, hair=("long", C["black"]), skin=C["skin2"], body=C["teal"]) + head(40, 30, 12, hair=("short", C["hbrown"]), body=C["olive"]) + head(160, 30, 12, hair=("short", C["amber"]), body=C["blue"]))
    o += P("M52 60 V80 H88 V60 M112 60 V80 H148 V60 M70 80 V100 M130 80 V100", INK, 2.6)
    o += floor_() + emma(70, arms=("down", (20, 6)), face="big") + mark(130, 118)
    o += kid_(130, s=.55, c=C["rasp"], hc=C["amber"], girl=True, arms=((-20, 6), "up"), face="big") if girl else kid_(130, s=.55, c=C["sky"], hc=C["amber"], arms=((-20, 6), "up"), face="big")
    return o
@sc("halbschwester", "mint")
def _(): return half(True)
@sc("halbbruder", "blue")
def _(): return half(False)

@sc("sich-kuemmern-um", "peach")
def _(): return rain(((20, 20), (40, 50), (160, 24), (184, 60), (30, 90), (176, 100), (60, 14), (140, 10))) + floor_() + gisela(72, s=1.1, arms=((14, -40), (24, 10)), face="big") + umbrella(108, 66, 52) + P("M86 66 V112", INK, 2.6) + lilli(132, s=.75, arms=((-22, 0), "down"), face="big", eyes="happy")

@sc("erziehen", "cream")
def _(): return floor_() + jana(48, s=1.1, arms=("down", (22, -30)), face="smile") + tom(152, s=1.15, arms=((-26, 4), "down"), face="smile") + lilli(100, s=.72, arms=((-18, 8), (18, 8)), face="smile") + bulb(100, 40)

@sc("kinderlos", "lav")
def _():
    ghost = P("M100 120 m-10 0 a10 10 0 1 0 20 0 a10 10 0 1 0 -20 0 M92 134 h16 l6 26 h-28 Z M94 160 v20 M106 160 v20", C["grey"], 2.4, extra='stroke-dasharray="4 5"')
    return floor_() + lisa(48, s=1.05, arms=("down", (20, 8)), face="smile") + stefan(156, s=1.1, arms=((-20, 8), "down"), face="smile") + ghost + xmark(100, 150, 18, C["red"])

@sc("nachwuchs", "yellow")
def _(): return house(110, G, 74, 56, lit=True) + floor_() + stork(70, 64) + P("M60 66 v24", INK, 2) + bundle(60, 100) + cloud(150, 40, 1.2) + heart(172, 104, .5)

@sc("schwiegereltern", "cream")
def _(): return floor_() + doorway(150, G, 40, 96) + jana(36, s=1.0, arms=("down", (24, -8)), face="big") + bouquet(66, 102) + person(96, G, 1.0, c=C["brown"], c2=C["dgrey"], hair=("bald", C["lgrey"]), beard=C["lgrey"], glasses=True, arms=((-22, -4), "down"), face="big") + person(138, G, 1.0, body="dress", c=C["sky"], hair=("bun", C["lgrey"]), arms=((-22, -4), "down"), face="big") + brace(84, 152, 82) + mark(117, 66)

@sc("schwager", "blue")
def _(): return floor_() + jana(36, s=1.0, arms=("down", (24, 6)), face="smile") + tom(100, s=1.1, arms=((-24, 6), (24, 6)), face="smile") + person(164, G, 1.15, c=C["teal"], c2=C["dgrey"], hair=("short", C["hbrown"]), beard=C["hbrown"], arms=((-24, 6), "down"), face="big") + mark(164, 76)

@sc("neffe", "mint")
def _(): return floor_() + lisa(62, s=1.1, arms=("down", (30, 4)), face="big") + ben(138, s=.95, arms=((-28, 4), "down"), face="big") + mark(138, 82) + heart(100, 60, .5)

@sc("nichte", "pink")
def _(): return floor_() + lisa(66, s=1.1, arms=("down", (30, 8)), face="big") + lilli(136, s=.75, arms=((-24, -4), "up"), face="big", eyes="happy") + mark(136, 104) + heart(100, 60, .5)

@sc("zusammenleben", "peach")
def _(): return P("M30 186 V90 L100 36 L170 90 V186", C["red"], 5) + floor_() + lisa(66, s=1.0, arms=((12, 12), (30, 12)), face="big") + box_(58, 156, 36, 30) + stefan(136, s=1.05, arms=((-30, 12), (-12, 12)), face="big") + box_(108, 158, 34, 30, C["sand"]) + heart(100, 62, .7)

@sc("alleinerziehend", "pink")
def _(): return floor_() + woman_(76, s=1.15, c=C["teal"], hc=C["black"], skin=C["skin2"], arms=((-24, 10), (30, 10)), face="smile") + fillrect(36, 130, 22, 26, C["amber"], ow=2.2) + P("M40 130 q7 -10 14 0", INK, 2) + emma(136, arms=((-26, -2), "down"), face="big") + fillrect(140, 128, 18, 20, C["red"], ow=2) + star(76, 46, 8, C["amber"])

@sc("verwitwet", "grey")
def _():
    o = photo(110, 30, 64, 74, head(142, 62, 18, hair=("short", C["lgrey"]), body=C["brown"], face="smile"), frame=C["dbrown"], bg=C["pgrey"])
    o += solid("M152 30 h22 v22 Z", C["black"])
    return o + floor_() + gisela(60, s=1.1, arms=("down", (34, -40)), face="line", eyes="half") + tablep(118, 150, 60) + candle(160, 148, WHITE, 24) + flower(132, 148, C["lgrey"])

@sc("stiefvater", "lav")
def _(): return floor_() + woman_(40, s=1.05, c=C["teal"], hc=C["black"], skin=C["skin2"], arms=("down", (26, 10)), face="smile") + emma(98, arms=((-22, 2), (22, -10)), face="big") + man_(158, s=1.15, c=C["amber"], hc=C["copper"], arms=((-26, -4), "down"), face="big") + mark(158, 64) + heart(126, 70, .5)

@sc("patchworkfamilie", "yellow")
def _():
    o = ""
    cols = (C["coral"], C["sky"], C["lgreen"], C["lemon"], C["lilac"], C["sand"])
    for r_ in range(2):
        for k in range(6): o += f'<rect x="{10+k*30}" y="{14+r_*28}" width="30" height="28" fill="{cols[(k+r_*3) % 6]}" stroke="{INK}" stroke-width="1.6" stroke-dasharray="3 3" opacity=".85"/>'
    o += floor_() + man_(28, s=1.0, c=C["blue"], arms=("down", (20, 10)), face="big") + woman_(172, s=1.0, c=C["coral"], arms=((-20, 10), "down"), face="big")
    o += kid_(66, s=.6, c=C["sky"], hc=C["hbrown"]) + kid_(92, s=.66, c=C["coral"], hc=C["black"], girl=True) + kid_(116, s=.5, c=C["lgreen"], hc=C["amber"]) + kid_(140, s=.62, c=C["rasp"], hc=C["copper"], girl=True)
    return o + tablep(52, 150, 100)

@sc("stiefmutter", "cream")
def _():
    bad = head(46, 52, 15, hair=("bun", C["black"]), body=C["dviolet"], face="frown")
    good = head(130, 52, 14, hair=("long", C["copper"]), body=C["green"], face="big") + head(156, 62, 9, hair=("pigtails", C["amber"]), body=C["yellow"], face="big")
    return bookopen(14, 22, 172, 96) + bad + bolt(76, 34, C["dviolet"]) + good + heart(146, 36, .45) + floor_() + lilli(100, s=.8, arms=((-22, -26), (22, -26)), face="o")

@sc("pflegefamilie", "mint")
def _(): return doorway(156, G, 38, 100) + floor_() + lisa(40, s=1.05, arms=("down", (26, 6)), face="big") + stefan(136, s=1.1, arms=((-22, 6), "down"), face="big") + kid_(90, s=.62, c=C["sky"], hc=C["hbrown"], arms=((-20, 4), (14, 14)), face="smile") + suitcase(102, 182, C["orange"], .5) + heart(90, 74, .6)

@sc("familienmitglied", "peach")
def _(): return photo(14, 14, 172, 166, head(48, 70, 16, **H_TOM) + head(86, 66, 16, **H_JANA) + head(124, 76, 13, **H_BEN) + head(156, 84, 11, **H_LILLI) + '<g transform="translate(100 166) scale(1.35) translate(-100 -166)">' + cat(100, 166) + "</g>", frame=C["wood"], bg=C["lemon"]) + heart(150, 140, .7)

@sc("lebensgefaehrte", "blue")
def _(): return P("M10 120 L100 40 L190 120", C["red"], 5) + floor_() + lisa(72, G, .95, arms=("down", (22, 10)), face="big") + person(128, G, 1.05, c=C["sky"], c2=C["night"], hair=("short", C["black"]), arms=((-22, 10), "down"), face="big") + heart(100, 92, .5) + mark(128, 82)

@sc("sorgerecht", "grey")
def _(): return doc_(62, 14, 76, 60, rows=3, boxes=False) + seal(122, 60) + floor_() + man_(38, s=1.05, c=C["olive"], arms=("down", (28, 4)), face="smile") + woman_(162, s=1.0, c=C["teal"], hc=C["black"], skin=C["skin2"], arms=((-28, 4), "down"), face="smile") + emma(100, arms=((-24, 2), (24, 2)), face="big") + P("M100 76 v20", C["grey"], 2, extra='stroke-dasharray="3 4"')

@sc("grossziehen", "cream")
def _(): return floor_() + gisela(40, s=1.05, arms=("down", (24, -6)), face="big") + kid_(86, s=.5, c=C["red"], hc=C["hbrown"]) + kid_(122, s=.7, c=C["sky"], hc=C["hbrown"], girl=True) + kid_(162, s=.92, c=C["green"], hc=C["hbrown"]) + arrow(80, 120, 170, 64, C["green"], 3, curve=10)

@sc("unter-einem-dach", "peach")
def _():
    o = P("M30 186 V40 L100 6 L170 40 V186 M30 88 H170 M30 136 H170", C["wood"], 4)
    o += head(100, 62, 11, **H_GIS) + head(70, 110, 11, **H_TOM) + head(130, 110, 11, **H_JANA) + head(80, 160, 9, **H_BEN) + head(120, 160, 8, **H_LILLI)
    return o + floor_() + roof(24, 176, 42, 38)

@sc("eng-verbunden", "pink")
def _(): return floor_() + gisela(70, s=1.1, arms=("down", (30, -4)), face="big", eyes="happy") + lilli(132, s=.78, arms=((-26, -10), "down"), face="big", eyes="happy") + heart(86, 46, .6) + heart(104, 40, .7) + heart(120, 50, .55) + P("M86 52 Q96 60 104 48 Q112 58 120 54", C["red"], 2)

@sc("schwaegerin", "lav")
def _(): return floor_() + tom(36, s=1.05, arms=("down", (24, 6)), face="smile") + jana(100, s=1.0, arms=((-24, 6), (24, 6)), face="smile") + lisa(164, s=1.05, arms=((-24, 6), "down"), face="big") + mark(164, 74)

@sc("sich-aehnlich-sehen", "mint")
def _(): return (photo(14, 34, 76, 96, head(52, 74, 20, hair=("long", C["dorange"]), body=C["green"], face="big")) + photo(110, 34, 76, 96, head(148, 74, 20, hair=("long", C["dorange"]), body=C["cherry"], face="big"))
                 + eq(100, 82) + floor_() + P("M52 150 q48 20 96 0", C["red"], 2.4, extra='stroke-dasharray="4 5"'))

@sc("zerstritten", "grey")
def _(): return floor_() + onkel(52, s=1.1, arms=("chest", "chest"), face="frown") + person(148, G, 1.1, c=C["navy"], c2=C["dgrey"], hair=("bald", C["lgrey"]), beard=C["lgrey"], arms=("chest", "chest"), face="frown") + cloud(78, 40, 2.2, C["lgrey"]) + bolt(100, 50) + P("M100 120 v60", C["red"], 3, extra='stroke-dasharray="6 5"')

@sc("verwandtschaft", "cream")
def _():
    o = floor_() + xtree(100, G)
    for x, s, c, hc, g in ((20, .9, C["teal"], C["lgrey"], 1), (46, .7, C["red"], C["amber"], 0), (150, .75, C["blue"], C["hbrown"], 0), (178, .95, C["plum"], C["lgrey"], 1)):
        o += (woman_ if g else man_)(x, s=s, c=c, hc=hc, arms=("down", "hi"), face="big")
    return o + gift(56, 166, 16, C["red"]) + gift(128, 168, 14, C["blue"]) + star(26, 26, 4, C["amber"]) + star(176, 22, 4, C["amber"])

@sc("nach-jemandem-kommen", "blue")
def _(): return floor_() + tom(56, s=1.3, arms=("down", "down"), face="line") + ben(144, s=1.25, arms=("down", "down"), face="line") + eq(100, 120) + P("M56 46 Q100 20 144 50", C["red"], 2.4, extra='stroke-dasharray="4 5"') + solid("M138 44 l8 8 l2 -10 Z", C["red"])

@sc("nesthaekchen", "yellow")
def _(): return P("M0 176 Q60 160 120 168 L200 150", C["wood"], 8) + nest(100, 150) + chick(70, 130, 13) + chick(100, 126, 13) + chick(130, 138, 9) + heart(130, 112, .5) + bird_(150, 56, .9) + sun(36, 36, 12, face=False)

@sc("patenkind", "peach")
def _(): return floor_() + hannah(84, arms=((22, 10), (30, 4)), face="big", eyes="happy") + baby(108, 104, WHITE) + candle(160, 170, WHITE, 40) + star(40, 40, 6, C["amber"]) + heart(140, 70, .5) + mark(108, 76)

@sc("tante", "lav")                                # только для английской темы (aunt): тётя Лиза с племянниками
def _(): return floor_() + lisa(70, s=1.15, arms=("down", (30, 4)), face="big") + ben(128, s=.85, arms=((-24, 4), "down"), face="big") + lilli(166, s=.65, arms=((-20, -4), "hi"), face="big", eyes="happy") + mark(70, 66) + heart(118, 64, .5)

@sc("hast-du-geschwister", "mint")
def _(): return floor_() + lilli(52, s=.85, arms=("down", (22, -14)), face="o") + emma(148, s=.85, arms=((-16, 4), "down"), face="smile") + bubble(60, 10, 96, 52, 64, 96, head(86, 34, 9, **H_BEN) + head(110, 38, 7, **H_LILLI) + txt(138, 48, "?", 26, C["red"]))

@sc("hast-du-kinder", "lav")
def _(): return floor_() + gisela(52, s=1.05, arms=("down", (24, -10)), face="smile") + nora(150, arms=((-20, 4), "down"), face="smile") + bubble(70, 6, 84, 50, 66, 72, head(96, 30, 8, hair=("short", C["amber"]), body=C["sky"]) + head(116, 34, 7, hair=("pigtails", C["hbrown"]), body=C["rasp"]) + txt(140, 42, "?", 26, C["red"]))

from t005 import book, suitcase
from t002 import seal

KEYS = {
 "die Familie": "familie", "die Eltern": "eltern", "der Vater": "vater", "die Mutter": "mutter", "der Bruder": "bruder", "die Schwester": "schwester",
 "die Geschwister": "geschwister", "das Kind": "kind", "der Sohn": "sohn", "die Tochter": "tochter", "der Mann": "mann", "die Frau": "frau",
 "verheiratet": "verheiratet", "ledig": "ledig", "heiraten": "heiraten", "der Ehemann": "ehemann", "die Ehefrau": "ehefrau", "der Partner": "partner",
 "die Partnerin": "partnerin", "das Baby": "baby", "arbeiten als": "arbeiten-als", "von Beruf sein": "von-beruf-sein", "studieren": "studieren",
 "bei den Eltern wohnen": "bei-den-eltern-wohnen", "der Familienstand": "familienstand", "geschieden": "geschieden", "jünger": "juenger",
 "das Einzelkind": "einzelkind", "der Haushalt": "haushalt", "der Enkel": "enkel", "die Enkelin": "enkelin", "der Cousin": "cousin", "die Cousine": "cousine",
 "sich gut verstehen": "sich-gut-verstehen", "der Onkel": "onkel", "der Zwilling": "zwilling", "verlobt": "verlobt", "erwachsen": "erwachsen",
 "älter": "aelter", "in Rente sein": "in-rente-sein", "getrennt leben": "getrennt-leben", "die Halbschwester": "halbschwester", "sich kümmern um": "sich-kuemmern-um",
 "erziehen": "erziehen", "der Halbbruder": "halbbruder", "kinderlos": "kinderlos", "der Nachwuchs": "nachwuchs", "die Schwiegereltern": "schwiegereltern",
 "der Schwager": "schwager", "der Neffe": "neffe", "die Nichte": "nichte", "zusammenleben": "zusammenleben", "alleinerziehend": "alleinerziehend",
 "verwitwet": "verwitwet", "der Stiefvater": "stiefvater", "die Patchworkfamilie": "patchworkfamilie", "die Stiefmutter": "stiefmutter",
 "die Pflegefamilie": "pflegefamilie", "das Familienmitglied": "familienmitglied", "der Lebensgefährte": "lebensgefaehrte", "das Sorgerecht": "sorgerecht",
 "großziehen": "grossziehen", "unter einem Dach wohnen": "unter-einem-dach", "eng verbunden": "eng-verbunden", "die Schwägerin": "schwaegerin",
 "sich ähnlich sehen": "sich-aehnlich-sehen", "zerstritten": "zerstritten", "die Verwandtschaft": "verwandtschaft", "nach jemandem kommen": "nach-jemandem-kommen",
 "das Nesthäkchen": "nesthaekchen", "das Patenkind": "patenkind", "Hast du Geschwister?": "hast-du-geschwister", "Hast du Kinder?": "hast-du-kinder",
 "die Tante": "tante",          # для английской темы (aunt)
}
