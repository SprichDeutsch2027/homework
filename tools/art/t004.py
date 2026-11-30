# Тема 4 · Zahlen, Alter & Preise bis 100 — блошиный рынок: Лиза из банка (каштановый хвост, бордовый пиджак) учит студента Макса
# (вязаная шапка, потёртая зелёная парка, вечно пустой кошелёк) считать монеты и торговаться.
# Тема про числа и цены, поэтому цифры и знаки € % + = в картинках можно — это и есть смысл слова. Немецкое слово-ответ не пишем.
from kid import *
from t002 import floor_, bulb

SC = {}
def sc(k, paper):
    def d(f): SC[k] = (paper, f); return f
    return d

G = 186
def _hy(y, s): return y - 77*s
def lisa(x, y=G, s=1.15, **kw):          # Лиза: бордовый пиджак, каштановый хвост
    a = dict(body="shirt", c=C["cherry"], c2=C["night"], hair=("short", C["hbrown"])); a.update(kw)
    hy = _hy(y, s); r = 13*s
    tail = P(f"M{x+r-2:.1f} {hy-r*.4:.1f} q{12*s:.1f} {2*s:.1f} {8*s:.1f} {20*s:.1f}", C["hbrown"], 6*s)
    return tail + person(x, y, s, **a) + dot(x + r - 1, hy - r*.45, 2.4*s, C["red"])
def max_(x, y=G, s=1.1, **kw):           # Макс: зелёная парка, вязаная шапка с помпоном
    a = dict(body="shirt", c=C["olive"], c2=C["navy"], hair=("short", C["hbrown"])); a.update(kw)
    hy = _hy(y, s); r = 13*s
    hat = (solid(f"M{x-r-1:.1f} {hy-3*s:.1f} Q{x:.1f} {hy-r-14*s:.1f} {x+r+1:.1f} {hy-3*s:.1f} Z", C["dorange"])
           + P(f"M{x-r-1:.1f} {hy-4*s:.1f} H{x+r+1:.1f}", C["amber"], 4*s) + fillc(x, hy - r - 9*s, 4*s, C["amber"], ow=2))
    return person(x, y, s, **a) + hat
def kid_(x, y=G, s=.8, **kw):            # мальчик за прилавком
    a = dict(body="shirt", c=C["sky"], c2=C["navy"], hair=("spiky", C["amber"])); a.update(kw); return person(x, y, s, **a)
def seller(x, y=G, s=1.1, **kw):         # продавщица (Mitte dreißig): платок, фартук
    a = dict(body="dress", c=C["teal"], hair=("long", C["black"]), skin=C["skin2"]); a.update(kw); return person(x, y, s, **a)

# ---------- предметы темы ----------
def coin(x, y, r=12, c=C["amber"], t="", tc=INK, rim=None):
    o = fillc(x, y, r, rim or c, ow=2.6)
    if rim: o += fillc(x, y, r*.62, c, ow=1.6)
    return o + (txt(x, y + r*.38, t, int(r*1.05), tc) if t else "")
def euro(x, y, r=14): return coin(x, y, r, C["amber"], "€", C["dbrown"], rim=C["lgrey"])
def cent(x, y, r=8): return coin(x, y, r, C["copper"])
def note(x, y, w=64, h=34, c=C["mint"], c2=C["green"], t=""):
    o = fillrect(x, y, w, h, c, ow=2.6) + circ(x + w*.72, y + h/2, h*.3, c2, 2.2) + P(f"M{x+6} {y+h-7} h{w*.4:.1f}", c2, 2.2)
    return o + (txt(x + w*.3, y + h*.62, t, int(h*.42), c2) if t else "")
def ptag(x, y, t, c=WHITE, tc=C["red"], w=None, h=24, string=True):    # ценник: бирка с дырочкой и ниточкой
    w = w or max(34, 12*len(t) + 12)
    d = f"M{x} {y+h/2} l10 {-h/2} h{w-10} v{h} h{-(w-10)} Z"
    o = (P(f"M{x+4} {y+h/2} q-10 -16 -4 -28", INK, 1.6) if string else "") + solid(d, INK) + f'<path d="{d}" fill="{c}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
    return o + circ(x + 8, y + h/2, 2.4, INK, 1.4) + txt(x + 10 + (w - 10)/2, y + h*.72, t, int(h*.6), tc)
def wallet(x, y, c=C["brown"], open_=False):
    o = fillrect(x, y, 56, 36, c, ow=2.8) + P(f"M{x+36} {y+12} h20 v12 h-20 Z", INK, 2.2) + dot(x + 44, y + 18, 2.4, C["amber"])
    if open_: o = fillrect(x, y - 6, 56, 10, C["tan"], ow=2.4) + o
    return o
def pig(x, y, s=1, c=C["pink"]):
    return (fillc(x, y, 26*s, c, ow=2.8) + fillc(x + 26*s, y + 2*s, 9*s, c, ow=2.4) + dot(x + 24*s, y + 2*s, 1.6*s) + dot(x + 29*s, y + 2*s, 1.6*s)
            + dot(x + 10*s, y - 8*s, 2.2*s) + P(f"M{x-14*s:.1f} {y+22*s:.1f} v8 M{x+12*s:.1f} {y+22*s:.1f} v8", INK, 4*s)
            + P(f"M{x-6*s:.1f} {y-24*s:.1f} h12", INK, 3.6*s) + P(f"M{x-26*s:.1f} {y:.1f} q-8 -4 -6 -10", INK, 2.4))
def lamp(x, y, s=1, c=C["yellow"]):
    return (fillrect(x - 14*s, y - 6*s, 28*s, 6*s, C["green"], ow=2.4) + P(f"M{x} {y-6*s:.1f} v{-40*s:.1f}", C["ochre"], 3.4*s)
            + solid(f"M{x-20*s:.1f} {y-40*s:.1f} L{x-12*s:.1f} {y-64*s:.1f} H{x+12*s:.1f} L{x+20*s:.1f} {y-40*s:.1f} Z", INK)
            + scribble(f"M{x-20*s:.1f} {y-40*s:.1f} L{x-12*s:.1f} {y-64*s:.1f} H{x+12*s:.1f} L{x+20*s:.1f} {y-40*s:.1f} Z", (x - 20*s, y - 64*s, x + 20*s, y - 40*s), c))
def plate(x, y, r=18, c=C["blue"]):
    return f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.4:.1f}" fill="{WHITE}" stroke="{INK}" stroke-width="2.4"/>' + f'<ellipse cx="{x}" cy="{y}" rx="{r*.6:.1f}" ry="{r*.22:.1f}" fill="none" stroke="{c}" stroke-width="2"/>'
def chair(x, y, c=C["wood"]):
    return P(f"M{x} {y} v-60 M{x} {y-28} h30 v28 M{x+30} {y-28} v0", c, 5) + fillrect(x - 2, y - 32, 34, 6, c, ow=2.4)
def jacket(x, y, c=C["red"]):
    d = f"M{x-22} {y} v-46 l12 -10 h20 l12 10 v46 Z"
    return scribble(d, (x - 22, y - 56, x + 22, y), c) + P(f"M{x} {y-56} v56 M{x-10} {y-56} l10 14 l10 -14", INK, 2) + P(f"M{x-14} {y-70} q14 -12 28 0 M{x} {y-74} v-6", INK, 2.4)
def camera(x, y, c=C["dgrey"]):
    return fillrect(x - 30, y - 22, 60, 38, c, ow=2.8) + fillrect(x - 22, y - 30, 16, 8, c, ow=2.2) + fillc(x, y - 3, 13, C["lgrey"], ow=2.6) + fillc(x, y - 3, 6, C["night"], ow=1.6) + dot(x + 20, y - 14, 3, C["amber"])
def book(x, y, c=C["blue"], w=22, h=34): return fillrect(x, y - h, w, h, c, ow=2.4) + P(f"M{x+4} {y-h+6} h{w-8}", WHITE, 2)
def glass(x, y, c=C["ice"]): return f'<path d="M{x-8} {y-30} L{x-6} {y} H{x+6} L{x+8} {y-30} Z" fill="{c}" stroke="{INK}" stroke-width="2.2"/>'
def cake(x, y, n=3, c=C["pink"]):
    o = fillrect(x - 34, y - 34, 68, 34, c, ow=2.8) + P(f"M{x-34} {y-22} q8 6 17 0 t17 0 t17 0 t17 0", WHITE, 3)
    for k in range(n):
        cx = x - 20 + k*(40/(max(1, n - 1)))
        o += fillrect(cx - 3, y - 52, 6, 18, C["sky"], ow=1.8) + solid(f"M{cx} {y-64} q5 6 0 10 q-5 -4 0 -10 Z", C["orange"])
    return o
def receipt(x, y, w=60, h=96, rows=3, total="", tc=C["red"]):
    zig = " ".join(f"l{w/8:.1f} {4 if i % 2 else -4}" for i in range(8))
    o = f'<path d="M{x} {y} h{w} v{h} {zig.replace("l", "l-")} Z" fill="{WHITE}" stroke="{INK}" stroke-width="2.4"/>'
    for i in range(rows): o += P(f"M{x+8} {y+16+i*14} h{w*.4:.1f} M{x+w-22} {y+16+i*14} h12", C["grey"], 2)
    o += P(f"M{x+8} {y+18+rows*14} h{w-16}", INK, 2.4)
    return o + (txt(x + w/2, y + 40 + rows*14, total, 18, tc) if total else "")
def calc(x, y, c=C["dgrey"], show=""):
    o = fillrect(x, y, 48, 64, c, ow=2.6) + f'<rect x="{x+6}" y="{y+6}" width="36" height="16" fill="{C["mint"]}" stroke="{INK}" stroke-width="1.6"/>'
    for r_ in range(3):
        for k in range(3): o += f'<rect x="{x+7+k*12}" y="{y+28+r_*11}" width="9" height="8" rx="1.5" fill="{WHITE}" stroke="{INK}" stroke-width="1"/>'
    return o + (txt(x + 24, y + 19, show, 12, C["navy"]) if show else "")
def pie(x, y, r, n, k, c=C["orange"]):          # круг из n долей, закрашено k
    o = circ(x, y, r, INK, 2.8, WHITE)
    for i in range(k):
        a0, a1 = math.radians(-90 + 360*i/n), math.radians(-90 + 360*(i + 1)/n)
        d = f"M{x} {y} L{x+r*math.cos(a0):.1f} {y+r*math.sin(a0):.1f} A{r} {r} 0 0 1 {x+r*math.cos(a1):.1f} {y+r*math.sin(a1):.1f} Z"
        o += scribble(d, (x - r, y - r, x + r, y + r), c, outline=False)
    for i in range(n):
        a = math.radians(-90 + 360*i/n); o += P(f"M{x} {y} L{x+r*math.cos(a):.1f} {y+r*math.sin(a):.1f}", INK, 2.6)
    return o + circ(x, y, r, INK, 2.8)
def balance(x, y, tilt=0, left="", right=""):    # весы: tilt > 0 — правая чаша ниже
    o = P(f"M{x} {y} v-80 M{x-20} {y} h40", INK, 4)
    lx, ly, rx, ry = x - 50, y - 80 - tilt, x + 50, y - 80 + tilt
    o += P(f"M{lx} {ly} L{rx} {ry}", INK, 3.4) + dot(x, y - 80, 4, C["red"])
    for px_, py_, inner in ((lx, ly, left), (rx, ry, right)):
        o += P(f"M{px_} {py_} l-14 26 M{px_} {py_} l14 26", C["grey"], 1.8) + f'<path d="M{px_-20} {py_+26} h40 q-4 10 -20 10 q-16 0 -20 -10 Z" fill="{C["lgrey"]}" stroke="{INK}" stroke-width="2.2"/>' + inner
    return o
def stall(x=0, y=G, w=200, c=C["red"]):          # прилавок в полосатой скатерти
    o = fillrect(x, y - 52, w, 8, C["wood"], ow=2.4)
    for k in range(int(w/20)): o += fillrect(x + k*20, y - 44, 20, 30, c if k % 2 == 0 else WHITE, ow=1.8, outline=False)
    return o + P(f"M{x} {y-44} h{w} v30 h{-w} Z", INK, 2.4) + P(f"M{x+8} {y-14} V{y} M{x+w-8} {y-14} V{y}", C["wood"], 4)
def check(x, y, s=1, c=C["green"]): return P(f"M{x-10*s} {y} l{8*s} {9*s} l{16*s} {-20*s}", c, 5*s)
def cross(x, y, s=1, c=C["red"]): return P(f"M{x-10*s} {y-10*s} l{20*s} {20*s} M{x+10*s} {y-10*s} l{-20*s} {20*s}", c, 5*s)
def tile(x, y, ch, size=40, c=C["sky"], tc=INK):
    return fillrect(x, y, size, size, c, ow=2.8) + txt(x + size/2, y + size*.74, ch, int(size*.72), tc)
def cobweb(x, y, r=26):
    o = ""
    for a in (0, 30, 60, 90): o += P(f"M{x} {y} l{r*math.cos(math.radians(a)):.1f} {r*math.sin(math.radians(a)):.1f}", C["grey"], 1.2)
    for rr in (9, 17, 25): o += P(f"M{x+rr} {y} Q{x+rr*.8:.1f} {y+rr*.8:.1f} {x} {y+rr}", C["grey"], 1.2)
    return o
def bar(x, y, w, h, f, c=C["green"], seg=10):     # шкала из seg делений, заполнено f (0..1)
    o = fillrect(x, y, w, h, WHITE, ow=2.6, outline=False)
    if f > 0: o += fillrect(x, y, w*f, h, c, ow=2.2, outline=False)
    o += P(f"M{x} {y} h{w} v{h} h{-w} Z", INK, 2.6)
    for k in range(1, seg): o += P(f"M{x+w*k/seg:.1f} {y} v{h}", INK, 1.2)
    return o
def bottle(x, y, c=C["dgreen"], lab=""):
    d = f"M{x-14} {y} v-52 q0 -12 10 -16 v-18 h8 v18 q10 4 10 16 v52 Z"
    return scribble(d, (x - 14, y - 86, x + 14, y), c) + fillrect(x - 14, y - 46, 28, 24, C["lemon"], ow=2, outline=False) + P(f"M{x-14} {y-46} h28 v24 h-28 Z", INK, 2) + (txt(x, y - 29, lab, 11, C["dred"]) if lab else "")
def idcard(x, y, w=64, h=42, t="18+", c=C["sky"]):
    return fillrect(x, y, w, h, c, ow=2.6) + fillrect(x + 6, y + 8, 16, 20, C["pgrey"], ow=1.6) + dot(x + 14, y + 15, 3) + txt(x + 44, y + 26, t, 14, C["red"]) + P(f"M{x+6} {y+h-8} h{w-12}", INK, 1.6)
def hand_give(x, y, side=1, c=SKIN):              # рука, протянутая из-за края
    return P(f"M{x} {y} h{side*30}", C["olive"] if side > 0 else C["cherry"], 10) + fillc(x + side*36, y, 7, c, ow=2.2)
def eq(x, y, s=1): return txt(x, y, "=", int(26*s))

# ---------- сцены ----------
@sc("kosten", "cream")
def _(): return lamp(48, 168, 1.1) + ptag(16, 50, "5 €", w=50) + eq(104, 124) + coin(140, 154, 12, C["amber"], rim=C["lgrey"]) + coin(166, 154, 12, C["amber"], rim=C["lgrey"]) + coin(140, 128, 12, C["amber"], rim=C["lgrey"]) + coin(166, 128, 12, C["amber"], rim=C["lgrey"]) + coin(153, 102, 12, C["amber"], rim=C["lgrey"]) + floor_()

@sc("preis", "yellow")
def _(): return P("M100 8 v40", INK, 2) + ptag(46, 58, "12 €", w=110, h=56, string=False) + P("M58 86 q-12 -30 42 -38", INK, 1.8) + sparkle(170, 40, C["amber"], 7) + sparkle(30, 150, C["rasp"]) + floor_()

@sc("euro", "blue")
def _(): return coin(100, 90, 56, C["amber"], "€", C["dbrown"], rim=C["lgrey"]) + sparkle(170, 30, C["amber"], 7) + sparkle(30, 160, C["amber"]) + floor_()

@sc("cent", "peach")
def _(): return euro(52, 96, 34) + txt(104, 108, ">", 30, C["grey"]) + "".join(cent(140 + dx, 120 + dy, 11) for dx, dy in ((0, 0), (24, 4), (12, -18), (34, -16), (22, 20))) + floor_()

@sc("teuer", "pink")
def _(): return floor_() + max_(50, arms=("up", "up"), face="o") + jacket(140, 172, C["blue"]) + ptag(110, 70, "99 €", C["lemon"], C["red"], w=70, h=30) + excl(186, 50) + excl(176, 40)

@sc("billig", "mint")
def _(): return floor_() + chair(110, G, C["wood"]) + ptag(130, 100, "1 €", w=44, tc=C["green"]) + max_(54, arms=("down", "hi"), face="big", eyes="happy")

@sc("guenstig", "yellow")
def _(): return floor_() + lisa(52, arms=("down", "up"), face="big", hands=(None, "spikes")) + jacket(140, 176, C["lgreen"]) + ptag(118, 88, "5 €", w=46, tc=C["green"]) + check(176, 70, .8)

@sc("alter", "peach")
def _(): return cake(100, 178, 3, C["pink"]) + txt(100, 76, "24", 44, C["blue"]) + sparkle(40, 60, C["amber"], 7) + sparkle(160, 50, C["rasp"], 6) + floor_()

@sc("jahr", "blue")
def _():
    o = circ(100, 92, 64, C["grey"], 2.4)
    for k, (c, a) in enumerate(((C["green"], -90), (C["yellow"], 0), (C["orange"], 90), (C["sky"], 180))):
        r = math.radians(a); o += fillc(100 + 64*math.cos(r), 92 + 64*math.sin(r), 14, c, ow=2.4)
    return o + arrow(150, 40, 164, 60, C["grey"]) + calendar(74, 70, 52, 46, C["red"]) + floor_()

@sc("viel", "yellow")
def _():
    o = floor_() + lisa(40, arms=("down", "out"), face="big", eyes="happy")
    for i, (x, y) in enumerate(((100, 176), (126, 176), (152, 176), (178, 176), (113, 156), (139, 156), (165, 156), (126, 136), (152, 136), (139, 116))):
        o += coin(x, y, 12, C["amber"], rim=C["lgrey"])
    return o + note(110, 64, 60, 30) + note(124, 46, 60, 30, C["sky"], C["blue"]) + sparkle(186, 30, C["amber"])

@sc("wenig", "grey")
def _(): return floor_() + max_(54, arms=("down", (28, -6)), face="meh") + wallet(100, 96, open_=True) + cent(128, 80, 7) + qmark(176, 70, C["grey"])

@sc("macht-zusammen", "cream")
def _(): return (cup(28, 70, C["red"], steam=False) + txt(56, 70, "+", 24) + book(70, 82, C["blue"]) + txt(108, 70, "+", 24) + plate(140, 72, 20)
                 + seller(40, G, .9, arms=("down", "fwd"), face="big") + bubble(70, 110, 110, 40, 60, 140, txt(125, 140, "= 8 €", 24, C["red"])))

@sc("geld", "mint")
def _(): return note(30, 50, 100, 54, t="20") + note(60, 80, 100, 54, C["sky"], C["blue"], t="10") + euro(56, 162, 18) + euro(96, 160, 16) + cent(132, 164, 10) + cent(152, 160, 9) + floor_()

@sc("angebot", "peach")
def _(): return floor_() + seller(156, G - 14, 1.0, arms=((-26, 4), "down"), face="big") + stall(96, G, 104, C["blue"]) + lamp(116, 134, .7) + bubble(10, 20, 70, 40, 80, 70, txt(45, 48, "10 €", 18, C["red"])) + max_(40, arms=("down", "chest"), face="o", s=.9)

@sc("alt", "grey")
def _(): return floor_() + bike(100, 160, C["taupe"]) + cobweb(30, 40) + P("M60 150 q4 -3 8 0 M140 140 q4 -3 8 0", C["brown"], 2) + dot(70, 170, 2, C["brown"]) + dot(150, 172, 2, C["brown"]) + clock(160, 50, 18, 10, 10, C["grey"])

@sc("zahl", "yellow")
def _(): return tile(16, 60, "7", 52, C["coral"]) + tile(74, 60, "3", 52, C["sky"]) + tile(132, 60, "9", 52, C["mint"]) + sparkle(100, 30, C["amber"], 6) + floor_()

@sc("fast", "mint")
def _(): return floor_() + max_(40, arms=("down", "up"), face="o") + bar(80, 70, 110, 26, .9, C["green"]) + P("M189 70 v-30", INK, 2.4) + solid("M189 40 l14 6 l-14 6 Z", C["red"]) + txt(176, 124, "10", 20, C["grey"])

@sc("pro-stueck", "cream")
def _(): return floor_() + "".join(plate(40 + k*60, 150, 22, (C["blue"], C["red"], C["green"])[k]) + ptag(18 + k*60, 92, "2 €", w=44, h=22) for k in range(3))

@sc("pro-person", "blue")
def _(): return floor_() + person(40, G, .8, c=C["red"], hair=("short", C["hbrown"])) + person(100, G, .8, body="dress", c=C["violet"], hair=("long", C["amber"])) + person(160, G, .8, c=C["green"], hair=("curly", C["black"]), skin=C["skin3"]) + "".join(coin(40 + k*60, 62, 12, C["amber"], "1", C["dbrown"], rim=C["lgrey"]) for k in range(3))

@sc("geldschein", "mint")
def _(): return note(26, 52, 148, 82, t="50") + sparkle(176, 40, C["amber"], 7) + floor_()

@sc("kostenlos", "pink")
def _(): return floor_() + max_(56, arms=("down", (26, -4)), face="big", eyes="happy") + cup(118, 104, C["red"]) + ptag(140, 120, "0 €", w=46, tc=C["green"]) + heart(166, 52, .8)

@sc("rechnen", "lav")
def _(): return floor_() + lisa(52, arms=("down", (8, -40)), face="line", eyes="side") + think(84, 16, 110, 56, 70, 86, txt(139, 52, "3+5=8", 22, C["blue"]))

@sc("ausgeben", "peach")
def _(): return floor_() + wallet(28, 120, open_=True) + arrow(70, 112, 112, 66, C["grey"]) + arrow(84, 124, 144, 104, C["grey"]) + euro(124, 54, 15) + euro(160, 104, 15) + cent(108, 30, 9) + note(132, 18, 50, 26, C["sky"], C["blue"])

@sc("sparen", "mint")
def _(): return floor_() + pig(110, 150, 1.2) + euro(102, 70, 14) + arrow(102, 90, 102, 108, C["grey"]) + max_(36, s=.95, arms=("down", (26, -6)), face="big")

@sc("vergleichen", "cream")
def _(): return floor_() + lamp(40, 140, .9) + ptag(18, 66, "8 €", w=44) + lamp(160, 140, .9, C["sky"]) + ptag(138, 66, "5 €", w=44, tc=C["green"]) + lisa(100, s=.9, arms=("out", "out"), face="o", eyes="side") + txt(100, 40, "?", 26, C["blue"])

@sc("mitte-dreissig", "peach")
def _(): return floor_() + seller(100, G, 1.05, arms=("down", "down"), face="smile") + P("M20 40 H180", INK, 3) + P("M20 32 v16 M180 32 v16 M100 34 v12", INK, 3) + txt(20, 26, "30", 14, C["grey"]) + txt(180, 26, "40", 14, C["grey"]) + solid("M100 50 l-7 12 h14 Z", C["red"])

@sc("preiswert", "mint")
def _(): return book(60, 170, C["red"], 40, 64) + book(104, 170, C["blue"], 40, 70) + ptag(126, 84, "1 €", w=44, tc=C["green"]) + check(170, 60, .9) + floor_()

@sc("zaehlen", "yellow")
def _(): return floor_() + max_(46, arms=("down", (26, 10)), face="o", eyes="side") + "".join(coin(96 + k*26, 150, 11, C["amber"], rim=C["lgrey"]) + txt(96 + k*26, 126, str(k + 1), 16, C["blue"]) for k in range(4))

@sc("ungefaehr", "cream")
def _(): return camera(70, 140) + bubble(96, 30, 92, 50, 90, 110, txt(142, 66, "~30", 26, C["blue"])) + floor_()

@sc("insgesamt", "lav")
def _(): return receipt(64, 20, 72, 120, 4, "12 €") + P("M80 132 h40", C["red"], 3) + floor_()

@sc("muenze", "yellow")
def _(): return coin(100, 92, 54, C["amber"], "1", C["dbrown"], rim=C["lgrey"]) + sparkle(30, 40, C["amber"], 7) + floor_()

@sc("rabatt", "pink")
def _(): return jacket(64, 176, C["blue"]) + ptag(96, 58, "-20%", C["lemon"], C["red"], w=86, h=36) + sparkle(170, 130, C["amber"], 7) + floor_()

@sc("haelfte", "peach")
def _(): return pie(100, 90, 58, 2, 1, C["orange"]) + floor_()

@sc("schaetzen", "lav")
def _(): return floor_() + lisa(48, arms=("down", (6, -38)), face="line", eyes="side") + lamp(150, 172, 1.0) + think(86, 14, 64, 40, 70, 70, txt(118, 42, "20?", 20, C["blue"]))

@sc("knapp", "grey")
def _(): return floor_() + max_(50, arms=("down", "down"), face="meh") + bar(92, 70, 96, 24, .1, C["red"]) + excl(100, 50) + cent(140, 140, 8)

@sc("handeln", "cream")
def _(): return floor_() + stall(60, G, 80, C["red"]) + lisa(36, arms=("down", "fwd"), face="big") + seller(168, G, 1.0, arms=("fwd", "down"), face="o") + bubble(4, 14, 50, 30, 36, 70, txt(29, 36, "8?", 18, C["green"])) + bubble(140, 10, 56, 30, 166, 72, txt(168, 32, "10!", 18, C["red"]))

@sc("betrag", "blue")
def _(): return fillrect(36, 26, 128, 140, WHITE, ow=2.8) + P("M50 48 h60 M50 64 h80 M50 80 h40", C["grey"], 2) + fillrect(60, 100, 92, 40, C["lemon"], ow=2.4) + txt(106, 128, "25 €", 22, C["red"]) + floor_()

@sc("summe", "cream")
def _(): return txt(110, 54, "3", 30, C["blue"]) + txt(110, 86, "4", 30, C["blue"]) + txt(80, 86, "+", 26) + txt(110, 118, "5", 30, C["blue"]) + P("M70 130 h70", INK, 3.4) + txt(104, 166, "12", 32, C["red"]) + floor_()

@sc("drittel", "mint")
def _(): return pie(100, 90, 58, 3, 1, C["green"]) + floor_()

@sc("durchschnitt", "yellow")
def _(): return fillrect(36, 110, 30, 66, C["sky"], ow=2.4) + fillrect(86, 70, 30, 106, C["coral"], ow=2.4) + fillrect(136, 130, 30, 46, C["mint"], ow=2.4) + P("M24 104 H180", C["red"], 3, extra='stroke-dasharray="7 5"') + floor_()

@sc("jahrzehnt", "blue")
def _():
    o = P("M14 120 H186", INK, 3)
    for k in range(11): o += P(f"M{20+k*16} 112 v16", INK, 2.4 if k in (0, 10) else 1.6)
    return o + P("M20 96 v-8 h160 v8", C["red"], 3) + txt(100, 78, "10", 28, C["red"]) + calendar(84, 140, 32, 28, C["blue"]) + floor_()

@sc("wechselgeld", "peach")
def _(): return note(30, 40, 70, 36, t="10") + arrow(104, 58, 150, 58, C["green"]) + arrow(150, 120, 104, 120, C["blue"]) + euro(60, 120, 14) + euro(86, 124, 12) + cent(48, 146, 8) + seller(170, G, .9, arms=((-24, -2), "down")) + floor_()

@sc("kleingeld", "yellow")
def _():
    o = P("M40 150 q60 40 120 0", SKIN, 22) + P("M40 150 q60 40 120 0", INK, 2.4) + floor_()
    for x, y in ((70, 140), (90, 146), (110, 146), (130, 140), (80, 126), (100, 130), (120, 126), (100, 112)): o += cent(x, y, 9)
    return o

@sc("doppelte", "cream")
def _(): return lamp(44, 150, .8) + ptag(20, 70, "5 €", w=44) + arrow(84, 110, 120, 110, C["red"]) + lamp(156, 150, .8, C["sky"]) + ptag(132, 70, "10 €", w=54) + txt(102, 96, "x2", 18, C["red"]) + floor_()

@sc("aufrunden", "mint")
def _(): return txt(60, 140, "9,60", 28, C["blue"]) + arrow(100, 130, 140, 70, C["green"], 3.4) + txt(160, 70, "10", 34, C["green"]) + floor_()

@sc("volljaehrig", "lav")
def _(): return floor_() + max_(56, arms=("down", (26, -8))) + idcard(98, 70, 76, 48, "18+") + check(170, 150, .9)

@sc("minderjaehrig", "pink")
def _(): return floor_() + kid_(60, arms=("down", "hi"), face="big") + idcard(100, 70, 76, 48, "18+") + cross(160, 90, .7)

@sc("abrunden", "mint")
def _(): return txt(60, 70, "5,40", 28, C["blue"]) + arrow(100, 80, 140, 140, C["orange"], 3.4) + txt(160, 156, "5", 34, C["orange"]) + floor_()

@sc("umrechnen", "blue")
def _(): return euro(54, 90, 34) + coin(146, 90, 34, C["lgreen"], "$", C["dgreen"], rim=C["lgrey"]) + arrow(92, 70, 108, 70, C["grey"], curve=-6) + arrow(108, 112, 92, 112, C["grey"], curve=-6) + calc(76, 128, show="=") + floor_()

@sc("preis-leistung", "yellow")
def _(): return balance(100, 180, 0, ptag(56, 96, "€", w=34, h=20, string=False), star(150, 96, 12, C["amber"])) + sparkle(30, 40, C["amber"]) + floor_()

@sc("altersgrenze", "peach")
def _(): return floor_() + P("M60 186 v-90 M60 104 H190", INK, 4) + "".join(fillrect(66 + k*30, 98, 30, 12, C["red"] if k % 2 == 0 else WHITE, ow=1.6) for k in range(4)) + fillc(60, 64, 26, WHITE, ow=2.8) + txt(60, 72, "16+", 18, C["red"]) + kid_(150, s=.7, arms=("down", "up"), face="meh")

@sc("jahrgang", "lav")
def _(): return bottle(80, 176, C["plum"], "2001") + bottle(130, 176, C["dgreen"]) + glass(170, 176, C["lilac"]) + floor_()

@sc("preisspanne", "cream")
def _(): return P("M30 100 H170", INK, 3) + P("M30 90 v20 M170 90 v20", INK, 3) + txt(30, 140, "1 €", 18, C["green"]) + txt(170, 140, "100 €", 18, C["red"]) + arrow(100, 70, 40, 70, C["grey"]) + arrow(100, 70, 160, 70, C["grey"]) + floor_()

@sc("ueberteuert", "pink")
def _(): return floor_() + chair(30, G, C["taupe"]) + ptag(70, 40, "999 €", C["lemon"], C["red"], w=120, h=46) + lisa(160, s=.95, arms=("down", "hip"), face="frown")

@sc("erschwinglich", "mint")
def _(): return floor_() + max_(48, arms=("down", (28, -4)), face="big") + wallet(84, 100) + arrow(142, 110, 158, 110, C["green"]) + book(160, 176, C["blue"], 26, 40) + ptag(150, 100, "2 €", w=44, tc=C["green"], string=False) + check(186, 70, .7)

@sc("spottbillig", "yellow")
def _(): return floor_() + max_(50, arms=("up", "up"), face="laugh", eyes="happy") + jacket(146, 176, C["coral"]) + ptag(122, 84, "0,50 €", w=74, tc=C["green"]) + sparkle(100, 30, C["amber"], 7) + sparkle(180, 40, C["rasp"])

@sc("zweistellig", "blue")
def _(): return tile(44, 60, "4", 52, C["coral"]) + tile(104, 60, "2", 52, C["coral"]) + P("M44 132 v10 h112 v-10", C["red"], 3) + txt(100, 170, "2", 22, C["red"]) + floor_()

@sc("im-schnitt", "cream")
def _(): return "".join(book(26 + k*54, 170, (C["red"], C["blue"], C["green"])[k], 34, 56) + ptag(18 + k*54, 82, t, w=44, h=22) for k, t in enumerate(("1 €", "3 €", "2 €"))) + P("M14 70 H186", C["grey"], 2, extra='stroke-dasharray="6 5"') + txt(100, 48, "~2 €", 22, C["blue"]) + floor_()

@sc("verrechnen", "pink")
def _(): return floor_() + seller(48, arms=((24, 4), (8, -40)), face="o") + calc(80, 74, show="5") + txt(150, 60, "2+2", 22, C["blue"]) + cross(152, 100, 1.0) + excl(184, 40)

@sc("stueckpreis", "mint")
def _(): return "".join(glass(30 + k*22, 176, C["pgrey"]) for k in range(7)) + glass(100, 176, C["ice"]) + circ(100, 160, 22, C["red"], 2.6) + ptag(66, 70, "1 €", w=48) + P("M100 124 v-30", C["grey"], 1.6) + floor_()

@sc("schnaeppchen", "yellow")
def _(): return floor_() + camera(54, 154) + ptag(76, 40, "50 €", w=60, tc=C["grey"]) + P("M88 46 l44 14", C["red"], 3.4) + ptag(76, 86, "5 €", C["lemon"], C["green"], w=56) + max_(168, s=.9, arms=("up", "down"), face="laugh", eyes="happy") + sparkle(30, 40, C["amber"], 7)

@sc("was-kostet-das", "cream")
def _(): return floor_() + max_(50, arms=("down", "point"), face="o") + lamp(150, 176, 1.0) + ptag(150, 112, "?", w=34) + bubble(70, 14, 70, 40, 60, 80, txt(105, 44, "€?", 24, C["blue"]))

@sc("wie-alt-bist-du", "peach")
def _(): return floor_() + lisa(48, arms=("down", "fwd"), face="o") + kid_(156, s=.8, arms=("hi", "down"), face="big") + bubble(78, 16, 62, 44, 62, 76, txt(109, 48, "?", 30, C["blue"])) 

KEYS = {
 "kosten": "kosten", "der Preis": "preis", "der Euro": "euro", "der Cent": "cent", "teuer": "teuer", "billig": "billig", "günstig": "guenstig",
 "das Alter": "alter", "das Jahr": "jahr", "viel": "viel", "wenig": "wenig", "Das macht zusammen": "macht-zusammen", "das Geld": "geld",
 "das Angebot": "angebot", "alt": "alt", "die Zahl": "zahl", "fast": "fast", "pro Stück": "pro-stueck", "pro Person": "pro-person",
 "der Geldschein": "geldschein", "kostenlos": "kostenlos", "rechnen": "rechnen", "ausgeben": "ausgeben", "sparen": "sparen", "vergleichen": "vergleichen",
 "Mitte dreißig": "mitte-dreissig", "preiswert": "preiswert", "zählen": "zaehlen", "ungefähr": "ungefaehr", "insgesamt": "insgesamt", "die Münze": "muenze",
 "der Rabatt": "rabatt", "die Hälfte": "haelfte", "schätzen": "schaetzen", "knapp": "knapp", "handeln": "handeln", "der Betrag": "betrag", "die Summe": "summe",
 "das Drittel": "drittel", "der Durchschnitt": "durchschnitt", "das Jahrzehnt": "jahrzehnt", "das Wechselgeld": "wechselgeld", "das Kleingeld": "kleingeld",
 "das Doppelte": "doppelte", "aufrunden": "aufrunden", "volljährig": "volljaehrig", "minderjährig": "minderjaehrig", "abrunden": "abrunden", "umrechnen": "umrechnen",
 "das Preis-Leistungs-Verhältnis": "preis-leistung", "die Altersgrenze": "altersgrenze", "der Jahrgang": "jahrgang", "die Preisspanne": "preisspanne",
 "überteuert": "ueberteuert", "erschwinglich": "erschwinglich", "spottbillig": "spottbillig", "zweistellig": "zweistellig", "im Schnitt": "im-schnitt",
 "sich verrechnen": "verrechnen", "der Stückpreis": "stueckpreis", "das Schnäppchen": "schnaeppchen", "Was kostet das?": "was-kostet-das", "Wie alt bist du?": "wie-alt-bist-du",
}
