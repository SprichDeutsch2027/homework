# Тема 7 · Im Café: Getränke bestellen — Марко открывает у моста бистро «Linde», Анна печёт для него пироги;
# в первый день гости заказывают кофе, чай и воду, а Марко путается с заказами.
# Новые герои: Марко (35, повар: тёмные волосы, белый китель с двумя рядами пуговиц, красная бандана),
# Анна (30, пекарь: светлый пучок, бежевый фартук в муке). Гости — Клаус (t001), Макс (t004), Амир (kid), прохожие (t006).
# «То самое слово» — крупно; где важно «кто/что именно» — красная стрелка вниз (mark из t006). Букв нет; «?», «+» в пузырях можно.
from kid import *
from t005 import G, chairp
from t006 import mark, man_, woman_, kid_, bolt, eq, xmark, tick, box_, head
from t004 import coin, jacket, wallet, receipt
from t003 import pad, pencil
from t001 import klaus as _klaus, sky
from t004 import max_ as _max
from t005 import snow

SC = {}
def sc(k, paper):
    def d(f): SC[k] = (paper, f); return f
    return d

# ---------- герои ----------
def _geo(x, y, s):
    L, B, r = 30*s, 36*s, 13*s; yb = y - L - B; return L, B, r, yb, yb - r + 2*s
def handp(x, y, s, side, a):
    """где кисть руки person(): side −1 левая, +1 правая; a — как в arms"""
    L, B, r, yb, hy_ = _geo(x, y, s)
    dx, dy = a if isinstance(a, tuple) else ARM[a]
    return x + side*10*s + side*dx*s, yb + 7*s + dy*s

def marco(x, y=G, s=1.15, apron=False, **kw):
    a = dict(body="shirt", c=WHITE, c2=C["dgrey"], hair=("short", C["black"])); a.update(kw)
    L, B, r, yb, hy_ = _geo(x, y, s)
    o = person(x, y, s, **a)
    o += P(f"M{x-11*s:.1f} {yb+2*s:.1f} V{y-L:.1f} H{x+11*s:.1f} V{yb+2*s:.1f}", INK, 2.2)          # белый китель
    for k in range(3):
        o += dot(x - 4*s, yb + 10*s + k*8*s, 1.5*s, C["grey"]) + dot(x + 4*s, yb + 10*s + k*8*s, 1.5*s, C["grey"])
    o += solid(f"M{x-r-1:.1f} {hy_-2*s:.1f} Q{x:.1f} {hy_-r-10*s:.1f} {x+r+1:.1f} {hy_-2*s:.1f} Q{x:.1f} {hy_-7*s:.1f} {x-r-1:.1f} {hy_-2*s:.1f} Z", C["red"])  # бандана
    o += dot(x - 5*s, hy_ - 9*s, 1.3*s, WHITE) + dot(x + 4*s, hy_ - 10*s, 1.3*s, WHITE)
    o += P(f"M{x+r:.1f} {hy_-4*s:.1f} l{7*s:.1f} {5*s:.1f} M{x+r:.1f} {hy_-4*s:.1f} l{8*s:.1f} {-1*s:.1f}", C["red"], 3*s)
    if apron:                                          # длинный фартук официанта
        o += fillrect(round(x - 13*s, 1), round(y - L - 4*s, 1), round(26*s, 1), round(22*s, 1), C["night"], ow=2.2) + P(f"M{x-12*s:.1f} {y-L-4*s:.1f} h{24*s:.1f}", C["night"], 3)
    return o

def anna(x, y=G, s=1.1, **kw):
    a = dict(body="dress", c=C["sand"], hair=("bun", C["yellow"])); a.update(kw)
    L, B, r, yb, hy_ = _geo(x, y, s)
    o = person(x, y, s, **a)
    for dx, dy in ((-6, 30), (6, 33), (-2, 14), (9, 26), (-10, 34)):
        o += dot(x + dx*s, yb + dy*s, 1.4*s, WHITE)                                                   # мука
    return o

def klaus(x, y=G, s=1.1, **kw): return _klaus(x, y, s, **kw)
def max_(x, y=G, s=1.05, **kw): return _max(x, y, s, **kw)

def seated(who, x, s=1.0, side=1, seat=G - 34, chair=True, c2=None, thin=False, **kw):
    """человек сидит на стуле лицом в сторону side; who — функция героя (marco, anna, man_, …)"""
    L = 30*s; y = seat + L; i = uid("st")
    o = ""
    if chair:
        bx = x - side*14*s
        o += P(f"M{bx:.1f} {seat-36*s:.1f} V{G} M{bx:.1f} {seat:.1f} H{x+side*14*s:.1f} V{G}", C["wood"], 4)
    o += f'<clipPath id="{i}"><rect x="0" y="0" width="200" height="{seat+1:.1f}"/></clipPath><g clip-path="url(#{i})">{who(x, y, s=s, **kw)}</g>'
    lc = c2 or C["navy"]
    for dx in (-4, 4):
        kx = x + dx*s + side*22*s
        o += P(f"M{x+dx*s:.1f} {seat:.1f} L{kx:.1f} {seat:.1f} L{kx:.1f} {G-1}", INK if thin else lc, 3*s if thin else 6*s) + P(f"M{kx:.1f} {G-1} l{side*6} 1", INK, 3*s)
    return o

# ---------- предметы ----------
def fl(): return P(f"M0 {G+3} H200", C["tan"], 6) + P("M20 195 h20 M80 196 h24 M150 195 h22", C["tan"], 2)
def bistro(x, ty, w=60, c=C["wood"]):                # столик: столешница на высоте ty, одна ножка
    return P(f"M{x} {ty+6} V{G-2}", c, 5) + P(f"M{x-16} {G} h32", c, 4) + fillrect(x - w/2, ty, w, 7, c, ow=2.4)
def saucer(x, y, r=16, c=C["sky"]):
    return f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.3:.1f}" fill="{WHITE}" stroke="{INK}" stroke-width="2.2"/>' + f'<ellipse cx="{x}" cy="{y-.5:.1f}" rx="{r*.55:.1f}" ry="{r*.14:.1f}" fill="none" stroke="{c}" stroke-width="1.6"/>'
def steam(x, y, n=2, s=1.0, c=C["grey"], h=1.0):
    o = ""
    for k in range(n):
        xx = x + (k - (n - 1)/2)*6*s
        o += P(f"M{xx:.1f} {y:.1f} q{-3*s:.1f} {-4*s*h:.1f} 0 {-8*s*h:.1f} q{3*s:.1f} {-4*s*h:.1f} 0 {-8*s*h:.1f}", c, 1.8 + .4*s)
    return o
def tcup(x, y, s=1.0, c=WHITE, band=C["sky"], liquid=None, steam_=0, sauc=True, hand=True):
    """чашка на блюдце; y — низ чашки"""
    d = f"M{x-10*s:.1f} {y-14*s:.1f} h{20*s:.1f} l{-3*s:.1f} {14*s:.1f} h{-14*s:.1f} Z"
    o = saucer(x, y + 1, 17*s, band) if sauc else ""
    if hand: o += P(f"M{x+8.5*s:.1f} {y-11*s:.1f} q{8*s:.1f} {1*s:.1f} {1.5*s:.1f} {8*s:.1f}", INK, 2.2 + .3*s)
    o += (f'<path d="{d}" fill="{WHITE}" stroke="{INK}" stroke-width="{2.2+.3*s:.1f}"/>' if c == WHITE else scribble(d, (x - 10*s, y - 14*s, x + 10*s, y), c, ow=2.2 + .3*s))
    if band and c == WHITE: o += P(f"M{x-9.2*s:.1f} {y-9*s:.1f} h{18.4*s:.1f}", band, 1.6 + .6*s)
    if liquid: o += f'<ellipse cx="{x}" cy="{y-14*s:.1f}" rx="{9*s:.1f}" ry="{2.4*s:.1f}" fill="{liquid}" stroke="{INK}" stroke-width="1.4"/>'
    if steam_: o += steam(x, y - 18*s, steam_, s)
    return o
def mug(x, y, s=1.0, c=C["coral"], liquid=C["wood"], steam_=0):
    d = f"M{x-9*s:.1f} {y-28*s:.1f} h{18*s:.1f} v{28*s:.1f} h{-18*s:.1f} Z"
    o = P(f"M{x+9*s:.1f} {y-22*s:.1f} q{11*s:.1f} {2*s:.1f} 0 {14*s:.1f}", c, 3 + .8*s) + scribble(d, (x - 9*s, y - 28*s, x + 9*s, y), c, ow=2.2 + .4*s)
    if liquid: o += f'<ellipse cx="{x}" cy="{y-28*s:.1f}" rx="{8*s:.1f}" ry="{2.2*s:.1f}" fill="{liquid}" stroke="{INK}" stroke-width="1.4"/>'
    if steam_: o += steam(x, y - 32*s, steam_, s)
    return o
def espcup(x, y, s=1.0, c=WHITE):
    return tcup(x, y, s*.55, c, C["red"], C["dbrown"])
def glass_(x, y, s=1.0, liquid=None, level=.75, h=40, w=24, ice=False, bubbles=False, straw=None, fruit=None):
    """стакан; y — низ"""
    t, b = w/2*s, w/2*s*.8; H = h*s
    d = f"M{x-t:.1f} {y-H:.1f} L{x-b:.1f} {y:.1f} H{x+b:.1f} L{x+t:.1f} {y-H:.1f} Z"
    o = f'<path d="{d}" fill="{C["ice"]}" fill-opacity="0.35" stroke="none"/>'
    if liquid:
        ly = y - H*level; lt = b + (t - b)*level
        dl = f"M{x-lt:.1f} {ly:.1f} L{x-b:.1f} {y:.1f} H{x+b:.1f} L{x+lt:.1f} {ly:.1f} Z"
        o += scribble(dl, (x - lt, ly, x + lt, y), liquid, outline=False, w=2.6)
        o += P(f"M{x-lt:.1f} {ly:.1f} H{x+lt:.1f}", liquid, 2.4)
    if ice:
        for k, (dx, dy) in enumerate(((-.35, .3), (.25, .22), (-.05, .42))):
            cx, cy = x + dx*w*s, y - H*level + dy*H
            o += f'<rect x="{cx-5*s:.1f}" y="{cy-5*s:.1f}" width="{10*s:.1f}" height="{10*s:.1f}" rx="2" fill="{WHITE}" fill-opacity=".75" stroke="{C["sky"]}" stroke-width="1.6" transform="rotate({12*(k-1)} {cx:.1f} {cy:.1f})"/>'
    if bubbles:
        for k in range(6):
            o += circ(x + R.uniform(-b*.7, b*.7), y - R.uniform(.1, .65)*H, R.uniform(1.2, 2.4)*s, WHITE, 1.2)
    if straw: o += P(f"M{x+2*s:.1f} {y-H*.5:.1f} L{x+8*s:.1f} {y-H-14*s:.1f} l{6*s:.1f} {-4*s:.1f}", straw, 3.4*s)
    if fruit: o += solid(f"M{x+t-2*s:.1f} {y-H:.1f} a{9*s:.1f} {9*s:.1f} 0 0 1 {18*s:.1f} 0 Z", fruit) + P(f"M{x+t-2*s:.1f} {y-H:.1f} a{9*s:.1f} {9*s:.1f} 0 0 1 {18*s:.1f} 0 Z M{x+t+7*s:.1f} {y-H:.1f} l0 {-7*s:.1f} M{x+t+7*s:.1f} {y-H:.1f} l-5 -5 M{x+t+7*s:.1f} {y-H:.1f} l5 -5", C["amber"], 1.8)
    o += P(d, INK, 2.2 + .3*s) + P(f"M{x-t+4*s:.1f} {y-H+5*s:.1f} l{2*s:.1f} {H*.55:.1f}", WHITE, 2.2)
    return o
def teapot(x, y, s=1.0, c=C["ice"], tea=C["amber"], glassy=True):
    d = f"M{x-20*s:.1f} {y-4*s:.1f} Q{x-26*s:.1f} {y-30*s:.1f} {x:.1f} {y-32*s:.1f} Q{x+26*s:.1f} {y-30*s:.1f} {x+20*s:.1f} {y-4*s:.1f} Q{x:.1f} {y+2*s:.1f} {x-20*s:.1f} {y-4*s:.1f} Z"
    o = P(f"M{x+20*s:.1f} {y-14*s:.1f} q{12*s:.1f} {-2*s:.1f} {16*s:.1f} {-16*s:.1f}", INK, 3*s) + P(f"M{x-20*s:.1f} {y-24*s:.1f} q{-14*s:.1f} {2*s:.1f} {-2*s:.1f} {16*s:.1f}", INK, 3*s)
    if glassy:
        o += f'<path d="{d}" fill="{c}" fill-opacity=".45" stroke="none"/>'
        i = uid("tp")
        o += f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">' + scribble(f"M{x-26*s:.1f} {y-16*s:.1f} H{x+26*s:.1f} V{y+2*s:.1f} H{x-26*s:.1f} Z", (x - 26*s, y - 16*s, x + 26*s, y + 2*s), tea, outline=False, w=2.6) + "</g>"
        o += P(d, INK, 2.4)
    else:
        o += scribble(d, (x - 22*s, y - 32*s, x + 22*s, y), c, ow=2.4)
    o += f'<ellipse cx="{x}" cy="{y-32*s:.1f}" rx="{10*s:.1f}" ry="{3*s:.1f}" fill="{WHITE}" stroke="{INK}" stroke-width="2"/>' + dot(x, y - 37*s, 3*s, INK)
    return o
def teabag(x, y, s=1.0):                             # нитка с ярлычком снаружи
    return P(f"M{x:.1f} {y:.1f} q{6*s:.1f} {-10*s:.1f} {14*s:.1f} {-8*s:.1f}", INK, 1.4) + fillrect(round(x + 13*s, 1), round(y - 12*s, 1), round(8*s, 1), round(8*s, 1), C["orange"], ow=1.6)
def bottle_(x, y, s=1.0, c=C["sky"], cap=C["blue"], bubbles=False, op=1):
    d = f"M{x-12*s:.1f} {y:.1f} v{-48*s:.1f} q0 {-10*s:.1f} {8*s:.1f} {-14*s:.1f} v{-12*s:.1f} h{8*s:.1f} v{12*s:.1f} q{8*s:.1f} {4*s:.1f} {8*s:.1f} {14*s:.1f} v{48*s:.1f} Z"
    o = scribble(d, (x - 12*s, y - 74*s, x + 12*s, y), c, ow=2.4)
    o += fillrect(round(x - 5*s, 1), round(y - 78*s, 1), round(10*s, 1), round(6*s, 1), cap, ow=1.8)
    o += P(f"M{x-12*s:.1f} {y-34*s:.1f} h{24*s:.1f} M{x-12*s:.1f} {y-20*s:.1f} h{24*s:.1f}", WHITE, 2.4)
    if bubbles:
        for k in range(7): o += circ(x + R.uniform(-8, 8)*s, y - R.uniform(8, 60)*s, R.uniform(1.4, 2.8)*s, WHITE, 1.4)
    return o
def milkbottle(x, y, s=1.0):
    d = f"M{x-14*s:.1f} {y:.1f} v{-40*s:.1f} q0 {-8*s:.1f} {7*s:.1f} {-14*s:.1f} v{-10*s:.1f} h{14*s:.1f} v{10*s:.1f} q{7*s:.1f} {6*s:.1f} {7*s:.1f} {14*s:.1f} v{40*s:.1f} Z"
    return (f'<path d="{d}" fill="{WHITE}" stroke="{INK}" stroke-width="2.6"/>' + fillrect(round(x - 8*s, 1), round(y - 70*s, 1), round(16*s, 1), round(7*s, 1), C["blue"], ow=1.8)
            + P(f"M{x-10*s:.1f} {y-30*s:.1f} l{3*s:.1f} {24*s:.1f}", C["ice"], 2.4))
def togo(x, y, s=1.0, c=C["tan"]):
    d = f"M{x-11*s:.1f} {y-30*s:.1f} h{22*s:.1f} l{-3*s:.1f} {30*s:.1f} h{-16*s:.1f} Z"
    return (scribble(d, (x - 11*s, y - 30*s, x + 11*s, y), WHITE, ow=2.4) + P(d, INK, 2.4)
            + fillrect(round(x - 10*s, 1), round(y - 22*s, 1), round(20*s, 1), round(10*s, 1), c, ow=2)
            + fillrect(round(x - 13*s, 1), round(y - 36*s, 1), round(26*s, 1), round(6*s, 1), C["dbrown"], ow=2) + P(f"M{x-6*s:.1f} {y-37*s:.1f} h{12*s:.1f} l-2 -3 h-8 Z", C["dbrown"], 2))
def slice_(x, y, s=1.0, top=C["pink"], cream=True):   # кусок торта на тарелке; y — тарелка
    o = f'<ellipse cx="{x}" cy="{y}" rx="{30*s:.1f}" ry="{7*s:.1f}" fill="{WHITE}" stroke="{INK}" stroke-width="2.2"/>'
    d = f"M{x-24*s:.1f} {y-2*s:.1f} L{x+20*s:.1f} {y-2*s:.1f} L{x+20*s:.1f} {y-28*s:.1f} L{x-24*s:.1f} {y-14*s:.1f} Z"
    o += scribble(d, (x - 24*s, y - 28*s, x + 20*s, y - 2*s), C["sand"], ow=2.4)
    o += P(f"M{x-24*s:.1f} {y-8*s:.1f} L{x+20*s:.1f} {y-14*s:.1f}", top, 3.4*s)
    if cream: o += P(f"M{x-24*s:.1f} {y-15*s:.1f} L{x+20*s:.1f} {y-29*s:.1f}", WHITE, 4.4*s) + P(f"M{x-24*s:.1f} {y-15*s:.1f} L{x+20*s:.1f} {y-29*s:.1f}", INK, 1.2)
    return o + fillc(x + 12*s, y - 32*s, 4*s, C["red"], ow=1.6)
def fork(x, y, s=1.0, a=0):
    return f'<g transform="rotate({a} {x} {y})">' + P(f"M{x:.1f} {y:.1f} v{-22*s:.1f} M{x-3*s:.1f} {y-22*s:.1f} v{-8*s:.1f} M{x:.1f} {y-22*s:.1f} v{-8*s:.1f} M{x+3*s:.1f} {y-22*s:.1f} v{-8*s:.1f} M{x-3*s:.1f} {y-22*s:.1f} h{6*s:.1f}", C["grey"], 2.2) + "</g>"
def spoon(x, y, s=1.0, a=0):
    return f'<g transform="rotate({a} {x} {y})">' + P(f"M{x:.1f} {y:.1f} v{-20*s:.1f}", C["grey"], 2.6) + f'<ellipse cx="{x}" cy="{y-24*s:.1f}" rx="{4*s:.1f}" ry="{6*s:.1f}" fill="{C["lgrey"]}" stroke="{INK}" stroke-width="1.6"/></g>'
def cake_round(x, y, r=22, c=C["pink"], c2=C["sand"]):  # торт целиком (для витрины)
    return (fillrect(x - r, y - r*.8, 2*r, r*.8, c2, ow=2.2) + P(f"M{x-r} {y-r*.8:.1f} q{r/4:.1f} {r*.3:.1f} {r/2:.1f} 0 t{r/2:.1f} 0 t{r/2:.1f} 0 t{r/2:.1f} 0", c, 3.6)
            + fillc(x, y - r*.8 - 4, 3.4, C["red"], ow=1.4))
def counter_(x0, x1, top, c=C["wood"], c2=C["ochre"]):
    return fillrect(x0, top, x1 - x0, G - top, c2, ow=2.6) + fillrect(x0 - 4, top - 6, x1 - x0 + 8, 7, c, ow=2.4)
def vitrine(x, y, w=110, h=46, cakes=((C["pink"], C["sand"]), (C["dbrown"], C["brown"]), (C["yellow"], C["sand"]))):
    o = f'<rect x="{x}" y="{y-h}" width="{w}" height="{h}" fill="{C["ice"]}" fill-opacity=".35" stroke="none"/>'
    n = len(cakes)
    for k, (c, c2) in enumerate(cakes):
        o += cake_round(x + w*(k + .5)/n, y - 4, min(16, w/(2.6*n)), c, c2)
    return o + P(f"M{x} {y} V{y-h} H{x+w} V{y}", INK, 2.4) + P(f"M{x+6} {y-h+6} l10 {h-14}", WHITE, 2.4)
def machine(x, y, s=1.0, c=C["lgrey"]):           # кофемашина; y — низ
    o = fillrect(round(x - 30*s), round(y - 56*s), round(60*s), round(56*s), c, ow=2.6)
    o += fillrect(round(x - 30*s), round(y - 62*s), round(60*s), round(8*s), C["dgrey"], ow=2.2)
    o += P(f"M{x-16*s:.1f} {y-44*s:.1f} h{32*s:.1f}", C["dgrey"], 6*s) + P(f"M{x:.1f} {y-42*s:.1f} v{6*s:.1f}", INK, 4*s)
    o += P(f"M{x-6*s:.1f} {y-38*s:.1f} h{-16*s:.1f}", C["black"], 4*s)
    o += fillrect(round(x - 22*s), round(y - 8*s), round(44*s), round(6*s), C["grey"], ow=1.8)
    o += dot(x + 20*s, y - 52*s, 3*s, C["red"]) + dot(x + 12*s, y - 52*s, 3*s, C["green"])
    return o
def menucard(x, y, w=70, h=94, c=C["red"]):
    o = fillrect(x, y, w, h, c, ow=2.6) + f'<rect x="{x+6}" y="{y+6}" width="{w-12}" height="{h-12}" fill="{WHITE}" stroke="{INK}" stroke-width="1.6"/>'
    rows = 4; step = (h - 20)/rows; k_ = min(1.4, step/30); ix = x + 10 + 10*k_
    for k in range(rows):
        yy = y + 12 + step*k + step*.75
        ic = [tcup(ix, yy, .5*k_, WHITE, C["red"], C["wood"], sauc=False, hand=False), glass_(ix, yy, .45*k_, C["orange"]), glass_(ix, yy, .45*k_, C["sky"]), teapot(ix, yy, .34*k_, C["ice"], C["amber"])][k]
        o += ic + P(f"M{ix+12*k_:.1f} {yy-6*k_:.1f} H{x+w-16:.1f}", C["grey"], 2.2) + dot(x + w - 11, yy - 6*k_, 2.2, C["red"])
    return o
def scl(inner, x, y, s): return f'<g transform="translate({x} {y}) scale({s})">{inner}</g>'
def chair_(x, back=1, c=C["wood"]):               # пустой стул, спинка справа (back=1) или слева (−1)
    bx = x + back*12
    return P(f"M{x-12} {G} V{G-34} H{x+12} V{G} M{bx} {G-34} V{G-66}", c, 4)
def bean(x, y, a=0): return f'<g transform="rotate({a} {x} {y})"><ellipse cx="{x}" cy="{y}" rx="7" ry="5" fill="{C["brown"]}" stroke="{INK}" stroke-width="1.6"/></g>' + P(f"M{x-5} {y} q5 -3 10 0", C["dbrown"], 1.4)
def bowl(x, y, s=1.0, c=C["sky"], liquid=C["tan"]):
    d = f"M{x-22*s:.1f} {y-22*s:.1f} Q{x-22*s:.1f} {y:.1f} {x:.1f} {y:.1f} Q{x+22*s:.1f} {y:.1f} {x+22*s:.1f} {y-22*s:.1f} Z"
    return scribble(d, (x - 22*s, y - 22*s, x + 22*s, y), c, ow=2.4) + f'<ellipse cx="{x}" cy="{y-22*s:.1f}" rx="{22*s:.1f}" ry="{4*s:.1f}" fill="{liquid}" stroke="{INK}" stroke-width="2"/>'
def tall_glass(x, y, s=1.0):                         # кофейное «чудо» слоями
    H = 70*s; t = 13*s; b = 10*s
    d = f"M{x-t:.1f} {y-H:.1f} L{x-b:.1f} {y:.1f} H{x+b:.1f} L{x+t:.1f} {y-H:.1f} Z"
    i = uid("tg"); o = f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">'
    for k, (c, f0, f1) in enumerate(((WHITE, 0, .35), (C["tan"], .35, .62), (C["brown"], .62, .82))):
        o += f'<rect x="{x-t-2:.1f}" y="{y-H*f1:.1f}" width="{2*t+4:.1f}" height="{H*(f1-f0)+.5:.1f}" fill="{c}"/>'
    o += "</g>" + P(d, INK, 2.6)
    o += fillc(x - 6*s, y - H - 2*s, 7*s, WHITE, ow=1.6) + fillc(x + 6*s, y - H - 2*s, 7*s, WHITE, ow=1.6) + fillc(x, y - H - 9*s, 7*s, WHITE, ow=1.6)
    o += P(f"M{x-8*s:.1f} {y-H-4*s:.1f} q4 -6 8 0 t8 0", C["dbrown"], 2.2) + P(f"M{x+5*s:.1f} {y-H*.6:.1f} L{x+12*s:.1f} {y-H-24*s:.1f}", C["rasp"], 3.4*s)
    return o
def bill(x, y, w=40, h=54): return receipt(x, y, w, h, rows=3)
def card(x, y, c=C["blue"], a=0):
    return f'<g transform="rotate({a} {x} {y})">' + fillrect(x - 16, y - 10, 32, 20, c, ow=2.2) + fillrect(x - 11, y - 5, 8, 6, C["amber"], ow=1.4, outline=False) + P(f"M{x-12} {y+5} h20", WHITE, 1.6) + "</g>"
def terminal(x, y):
    return fillrect(x - 12, y - 30, 24, 30, C["dgrey"], ow=2.4) + fillrect(x - 8, y - 26, 16, 9, C["lgreen"], ow=1.4) + "".join(dot(x - 6 + 6*(k % 3), y - 12 + 5*(k//3), 1.5, WHITE) for k in range(6))
def awning(x0, x1, y, c=C["red"]):
    o = ""; n = 6; w = (x1 - x0)/n
    for k in range(n):
        d = f"M{x0+k*w:.1f} {y-24} h{w:.1f} v24 q{-w/2:.1f} 8 {-w:.1f} 0 Z"
        o += scribble(d, (x0 + k*w, y - 24, x0 + (k + 1)*w, y + 8), c if k % 2 == 0 else WHITE, ow=2.2)
    return o
def bistro_front(x0=14, x1=186, y=G, top=40, wall=C["mint"]):
    o = fillrect(x0, top, x1 - x0, y - top, wall, ow=2.8)
    o += awning(x0 - 6, x1 + 6, top + 30, C["red"])
    o += fillrect(x0 + 14, top + 46, 44, 40, C["ice"], ow=2.6) + fillrect(x1 - 58, top + 46, 44, 40, C["ice"], ow=2.6)
    o += fillrect((x0 + x1)/2 - 14, y - 60, 28, 60, C["wood"], ow=2.6) + dot((x0 + x1)/2 + 8, y - 30, 1.8)
    return o + P(f"M{x0+20} {top+60} q14 -10 32 0 M{x1-52} {top+60} q14 -10 32 0", WHITE, 2)
def cube(x, y, s=1.0):
    return f'<rect x="{x-5*s:.1f}" y="{y-5*s:.1f}" width="{10*s:.1f}" height="{10*s:.1f}" rx="1.5" fill="{WHITE}" stroke="{INK}" stroke-width="2"/>' + P(f"M{x-5*s:.1f} {y-5*s:.1f} l{3*s:.1f} {-3*s:.1f} h{10*s:.1f} l{-3*s:.1f} {3*s:.1f} M{x+5*s:.1f} {y+5*s:.1f} l{3*s:.1f} {-3*s:.1f} v{-10*s:.1f}", INK, 1.6)
def flame(x, y, s=1.0):
    return (solid(f"M{x:.1f} {y-26*s:.1f} q{14*s:.1f} {12*s:.1f} {10*s:.1f} {20*s:.1f} q{-3*s:.1f} {6*s:.1f} {-10*s:.1f} {6*s:.1f} q{-8*s:.1f} 0 {-10*s:.1f} {-7*s:.1f} q{-2*s:.1f} {-7*s:.1f} {4*s:.1f} {-11*s:.1f} q0 {6*s:.1f} {3*s:.1f} {7*s:.1f} q{1*s:.1f} {-8*s:.1f} {3*s:.1f} {-15*s:.1f} Z", C["orange"])
            + solid(f"M{x:.1f} {y-12*s:.1f} q{5*s:.1f} {5*s:.1f} {3*s:.1f} {9*s:.1f} q{-3*s:.1f} {3*s:.1f} {-6*s:.1f} 0 q{-1*s:.1f} {-5*s:.1f} {3*s:.1f} {-9*s:.1f} Z", C["yellow"]))
def oat(x, y, s=1.0):
    o = P(f"M{x:.1f} {y:.1f} q{-2*s:.1f} {-30*s:.1f} {4*s:.1f} {-50*s:.1f}", C["ochre"], 2.4)
    for k in range(5):
        yy = y - 22*s - k*7*s; xx = x + k*.8*s
        o += f'<ellipse cx="{xx-5*s:.1f}" cy="{yy:.1f}" rx="{2.6*s:.1f}" ry="{4.4*s:.1f}" fill="{C["amber"]}" stroke="{C["ochre"]}" stroke-width="1.2" transform="rotate(-35 {xx-5*s:.1f} {yy:.1f})"/>'
        o += f'<ellipse cx="{xx+5*s:.1f}" cy="{yy-3*s:.1f}" rx="{2.6*s:.1f}" ry="{4.4*s:.1f}" fill="{C["amber"]}" stroke="{C["ochre"]}" stroke-width="1.2" transform="rotate(35 {xx+5*s:.1f} {yy-3*s:.1f})"/>'
    return o
def carton(x, y, s=1.0, c=C["ochre"], c2=WHITE):
    d = f"M{x-16*s:.1f} {y:.1f} v{-50*s:.1f} l{16*s:.1f} {-16*s:.1f} l{16*s:.1f} {16*s:.1f} v{50*s:.1f} Z"
    return (scribble(d, (x - 16*s, y - 66*s, x + 16*s, y), c2, ow=2.6) + P(d, INK, 2.6) + fillrect(round(x - 16*s, 1), round(y - 30*s, 1), round(32*s, 1), round(16*s, 1), c, ow=2)
            + fillrect(round(x - 4*s, 1), round(y - 74*s, 1), round(8*s, 1), round(8*s, 1), C["green"], ow=1.6))
def tap(x, y, s=1.0):                                # кран: вода льётся вниз из (x, y)
    return (P(f"M{x-40*s:.1f} {y-26*s:.1f} H{x:.1f} V{y:.1f}", C["grey"], 8*s) + P(f"M{x-40*s:.1f} {y-26*s:.1f} H{x:.1f} V{y:.1f}", INK, 1.4)
            + P(f"M{x-16*s:.1f} {y-30*s:.1f} v-10 M{x-24*s:.1f} {y-40*s:.1f} h16", C["dgrey"], 4*s))
def stream(x, y0, y1, c=C["sky"]):
    return P(f"M{x} {y0} q2 {(y1-y0)/2:.1f} 0 {y1-y0}", c, 5) + P(f"M{x-1} {y0+4} v{(y1-y0)*.6:.1f}", WHITE, 1.4)
def drop(x, y, s=1.0, c=C["sky"]):
    return solid(f"M{x:.1f} {y-8*s:.1f} q{6*s:.1f} {8*s:.1f} 0 {11*s:.1f} q{-6*s:.1f} {-3*s:.1f} 0 {-11*s:.1f} Z", c)
def herb(x, y, s=1.0, c=C["green"]):
    o = P(f"M{x:.1f} {y:.1f} q{-2*s:.1f} {-20*s:.1f} {2*s:.1f} {-34*s:.1f}", C["dgreen"], 2.2)
    for k in range(4):
        yy = y - 8*s - k*8*s; sd = -1 if k % 2 else 1
        o += f'<ellipse cx="{x+sd*7*s:.1f}" cy="{yy:.1f}" rx="{7*s:.1f}" ry="{3.6*s:.1f}" fill="{c}" stroke="{C["dgreen"]}" stroke-width="1.4" transform="rotate({-sd*25} {x+sd*7*s:.1f} {yy:.1f})"/>'
    return o
def kaennchen(x, y, s=1.0, c=C["lgrey"]):
    d = f"M{x-12*s:.1f} {y:.1f} q{-4*s:.1f} {-18*s:.1f} {2*s:.1f} {-30*s:.1f} h{20*s:.1f} q{6*s:.1f} {12*s:.1f} {2*s:.1f} {30*s:.1f} Z"
    return (P(f"M{x+12*s:.1f} {y-22*s:.1f} l{10*s:.1f} {-10*s:.1f}", INK, 3*s) + P(f"M{x-12*s:.1f} {y-24*s:.1f} q{-10*s:.1f} {4*s:.1f} {-2*s:.1f} {16*s:.1f}", INK, 2.6*s)
            + scribble(d, (x - 16*s, y - 30*s, x + 14*s, y), c, ow=2.4) + f'<ellipse cx="{x:.1f}" cy="{y-31*s:.1f}" rx="{11*s:.1f}" ry="{3*s:.1f}" fill="{C["dgrey"]}" stroke="{INK}" stroke-width="1.8"/>' + dot(x, y - 35*s, 2.4*s))
def jug(x, y, s=1.0, c=C["lgrey"], foam=False):
    d = f"M{x-14*s:.1f} {y-40*s:.1f} h{28*s:.1f} l{-2*s:.1f} {40*s:.1f} h{-24*s:.1f} Z"
    o = P(f"M{x+13*s:.1f} {y-34*s:.1f} q{10*s:.1f} {2*s:.1f} {1*s:.1f} {22*s:.1f}", INK, 3*s) + scribble(d, (x - 14*s, y - 40*s, x + 14*s, y), c, ow=2.4)
    o += P(f"M{x-14*s:.1f} {y-40*s:.1f} l{-6*s:.1f} {-4*s:.1f}", INK, 2.4)
    if foam:
        for k in range(9):
            o += fillc(x - 16*s + (k % 5)*8*s, y - 42*s - (k//5)*7*s - (k % 2)*2*s, 5.4*s, WHITE, ow=1.6)
    return o
def flask(x, y, s=1.0, c=C["amber"]):
    d = f"M{x-8*s:.1f} {y:.1f} v{-20*s:.1f} q0 {-6*s:.1f} {5*s:.1f} {-8*s:.1f} v{-6*s:.1f} h{6*s:.1f} v{6*s:.1f} q{5*s:.1f} {2*s:.1f} {5*s:.1f} {8*s:.1f} v{20*s:.1f} Z"
    return scribble(d, (x - 8*s, y - 34*s, x + 8*s, y), c, ow=2.2) + fillrect(round(x - 3*s, 1), round(y - 38*s, 1), round(6*s, 1), round(5*s, 1), C["brown"], ow=1.4)
def tray_(x, y, w=44, items=None):
    return (items or "") + P(f"M{x-w/2:.1f} {y:.1f} h{w}", C["grey"], 5) + P(f"M{x-w/2:.1f} {y:.1f} h{w}", INK, 1.2)
def thermo(x, y, lev=.5, c=C["red"]):
    h = 60
    return (f'<rect x="{x-6}" y="{y-h}" width="12" height="{h}" rx="6" fill="{WHITE}" stroke="{INK}" stroke-width="2.2"/>'
            + P(f"M{x} {y-4} V{y-4-(h-10)*lev:.1f}", c, 5) + fillc(x, y + 4, 9, c, ow=2.2) + P(f"M{x+6} {y-h*.3:.1f} h5 M{x+6} {y-h*.55:.1f} h5 M{x+6} {y-h*.8:.1f} h5", INK, 1.6))
def topcup(x, y, r=40, coffee=C["wood"], foam=None, heart_=False, c=C["sky"]):   # чашка сверху
    o = f'<ellipse cx="{x}" cy="{y+4}" rx="{r*1.45:.1f}" ry="{r*1.15:.1f}" fill="{WHITE}" stroke="{INK}" stroke-width="2.4"/>'
    o += f'<ellipse cx="{x}" cy="{y+4}" rx="{r*1.25:.1f}" ry="{r*.98:.1f}" fill="none" stroke="{c}" stroke-width="2"/>'
    o += P(f"M{x+r:.1f} {y-4:.1f} q{r*.55:.1f} {-8:.1f} {r*.5:.1f} {16}", INK, 4)
    o += circ(x, y, r, INK, 3, WHITE) + fillc(x, y, r - 4, coffee, ow=.01, outline=False)
    if foam: o += fillc(x, y, r*.72, foam, ow=.01, outline=False)
    if heart_: o += heart(x, y + 2, r/22, WHITE) + heart(x, y + 2, r/22, WHITE)
    return o
def ebrow(x, y, s=1.0, up=1):       # приподнятая бровь над правым глазом героя (x — центр головы)
    return P(f"M{x+2*s:.1f} {y-8*s:.1f} q{3*s:.1f} {-4*s*up:.1f} {7*s:.1f} {-1*s:.1f} M{x-8*s:.1f} {y-6*s:.1f} h{5*s:.1f}", INK, 1.8)
def tongue(x, y, s=1.0): return f'<ellipse cx="{x+3*s:.1f}" cy="{y+8*s:.1f}" rx="{2.6*s:.1f}" ry="{1.8*s:.1f}" fill="{C["pink"]}" stroke="{INK}" stroke-width="1"/>'
def bag_(x, y, c=C["rasp"], w=34, h=30):
    return fillrect(x - w/2, y - h, w, h, c, ow=2.6) + P(f"M{x-w/4:.1f} {y-h} q{w/4:.1f} -16 {w/2:.1f} 0", INK, 2.6)
def pipingbag(x, y, s=1.0):
    d = f"M{x:.1f} {y:.1f} l{-14*s:.1f} {-30*s:.1f} q{14*s:.1f} {-8*s:.1f} {28*s:.1f} 0 Z"
    return scribble(d, (x - 14*s, y - 38*s, x + 14*s, y), C["ice"], ow=2.4) + P(f"M{x:.1f} {y:.1f} l{-2*s:.1f} {4*s:.1f} h{4*s:.1f} Z", INK, 2)
def cream_blob(x, y, s=1.0):
    return fillc(x - 6*s, y, 6*s, WHITE, ow=1.6) + fillc(x + 6*s, y, 6*s, WHITE, ow=1.6) + fillc(x, y - 6*s, 7*s, WHITE, ow=1.6) + solid(f"M{x-3*s:.1f} {y-12*s:.1f} q{3*s:.1f} {-6*s:.1f} {5*s:.1f} {-8*s:.1f} q{0:.1f} {6*s:.1f} {-2*s:.1f} {9*s:.1f} Z", WHITE)
def hightable(x, ty=G - 74, w=50, c=C["wood"]):
    return P(f"M{x} {ty+6} V{G-2}", c, 5) + P(f"M{x-18} {G} h36", c, 4) + f'<ellipse cx="{x}" cy="{ty+3}" rx="{w/2}" ry="5" fill="{C["lgrey"]}" stroke="{INK}" stroke-width="2.4"/>'
def filtercone(x, y, s=1.0):
    d = f"M{x-24*s:.1f} {y-30*s:.1f} h{48*s:.1f} l{-16*s:.1f} {28*s:.1f} h{-16*s:.1f} Z"
    return scribble(d, (x - 24*s, y - 30*s, x + 24*s, y - 2*s), WHITE, ow=2.6) + P(d, INK, 2.6) + f'<ellipse cx="{x}" cy="{y-30*s:.1f}" rx="{22*s:.1f}" ry="{4*s:.1f}" fill="{C["dbrown"]}" stroke="{INK}" stroke-width="1.6"/>' + fillrect(round(x - 32*s), round(y - 34*s), round(64*s), round(5*s), C["red"], ow=2)
def carafe(x, y, s=1.0, level=.45, c=C["dbrown"]):
    d = f"M{x-14*s:.1f} {y-56*s:.1f} h{28*s:.1f} l{10*s:.1f} {28*s:.1f} q{4*s:.1f} {26*s:.1f} {-10*s:.1f} {28*s:.1f} h{-28*s:.1f} q{-14*s:.1f} {-2*s:.1f} {-10*s:.1f} {-28*s:.1f} Z"
    o = f'<path d="{d}" fill="{C["ice"]}" fill-opacity=".4" stroke="none"/>'
    i = uid("cf")
    o += f'<clipPath id="{i}"><path d="{d}"/></clipPath><g clip-path="url(#{i})">' + scribble(f"M{x-30*s:.1f} {y-56*s*level:.1f} H{x+30*s:.1f} V{y:.1f} H{x-30*s:.1f} Z", (x - 30*s, y - 56*s*level, x + 30*s, y), c, outline=False, w=2.8) + "</g>"
    return o + P(d, INK, 2.6) + P(f"M{x+14*s:.1f} {y-50*s:.1f} q{18*s:.1f} {4*s:.1f} {12*s:.1f} {26*s:.1f}", INK, 3*s)
def plus(x, y, c=C["green"], r=7): return P(f"M{x-r} {y} h{2*r} M{x} {y-r} v{2*r}", c, 4)
def leaf_heart(x, y, s=1.0): return heart(x, y, s, C["red"])

# ---------- сцены ----------
TY = G - 50                                          # высота столика у сидящих
def sy(s=1.0): return G - 34 + 30*s                  # «земля» сидящего (для handp)

@sc("bestellen", "cream")
def _():
    return (fl() + seated(woman_, 44, 1.0, 1, thin=True, arms=("down", (14, -30)), face="big") + bistro(100, TY, 50)
            + bubble(8, 8, 74, 54, 50, 86, tcup(44, 46, 1.25, WHITE, C["red"], C["wood"], steam_=2))
            + marco(160, arms=((18, 6), (-2, 12)), face="smile") + pad(112, 108, 24, 30, 2) + pencil(150, 130, -150, C["amber"]))

@sc("nehmen", "peach")
def _():
    o = fl() + marco(54, arms=((14, 2), (26, 2)), face="smile")
    o += tray_(66, 122, 56, tcup(50, 120, .8, liquid=C["wood"], sauc=False) + tcup(70, 120, .8, liquid=C["wood"], sauc=False))
    o += woman_(152, arms=((32, -14), "down"), face="big", c=C["teal"])
    o += tcup(108, 102, .9, liquid=C["wood"], sauc=False) + arrow(90, 118, 104, 86, C["red"], 3, curve=4)
    return o

@sc("kaffee", "cream")
def _():
    return (tcup(100, 160, 3.2, WHITE, C["red"], C["brown"]) + steam(100, 104, 3, 2.2, h=1.0)
            + bean(30, 170, 20) + bean(44, 182, -30) + bean(166, 176, 40) + bean(178, 160, -10))

@sc("tee", "mint")
def _():
    return (P("M0 186 H200", C["tan"], 6) + teapot(68, 180, 1.6, C["ice"], C["amber"])
            + tcup(150, 180, 1.5, WHITE, C["green"], C["amber"], steam_=2) + teabag(146, 158, 1.2))

@sc("wasser", "blue")
def _():
    return glass_(100, 180, 3.2, C["sky"], .78) + drop(40, 60, 1.6) + drop(160, 50, 1.3) + drop(30, 120, 1.0) + drop(170, 110, 1.4)

@sc("milch", "blue")
def _():
    return P("M0 186 H200", C["tan"], 6) + milkbottle(66, 182, 1.75) + glass_(146, 182, 2.0, WHITE, .85)

@sc("zum-mitnehmen", "yellow")
def _():
    o = sky(C["ice"], 60) + grass(G + 2) + bistro_front(6, 92, G, 56)
    o += max_(146, arms=("down", (26, 4)), face="big") + togo(186, 146, .95)
    o += motion(116, 118, INK, -1) + arrow(130, 40, 186, 40, C["red"], 3.4)
    return o

@sc("zum-hier-trinken", "peach")
def _():
    o = fl() + marco(46, arms=("down", (30, 8)), face="smile")
    o += seated(man_, 156, 1.0, -1, arms=((22, 6), "down"), face="big", c=C["coral"])
    o += bistro(100, TY, 54) + tcup(98, TY, 1.25, WHITE, C["sky"], C["wood"], steam_=2) + spoon(118, TY - 2, .6, 30)
    return o

@sc("gross", "lav")
def _():
    return P("M0 186 H200", C["tan"], 6) + mug(70, 182, 2.6, C["blue"], C["wood"]) + tcup(156, 182, .9, WHITE, C["red"], C["wood"]) + mark(70, 92)

@sc("klein", "lav")
def _():
    return P("M0 186 H200", C["tan"], 6) + tcup(52, 182, .75, WHITE, C["red"], C["dbrown"]) + mug(136, 182, 2.6, C["blue"], C["wood"]) + mark(52, 156)

@sc("milchkaffee", "cream")
def _():
    hx, hy_ = handp(56, G, 1.15, 1, (26, 4))
    return fl() + marco(56, arms=("down", (26, 4)), face="big") + saucer(hx + 26, hy_ + 2, 30) + bowl(hx + 26, hy_, 1.2, C["sky"], C["tan"]) + steam(hx + 26, hy_ - 32, 3, 1.4)

@sc("saft", "yellow")
def _():
    return (P("M0 186 H200", C["tan"], 6) + glass_(86, 182, 2.6, C["orange"], .8, straw=C["green"], fruit=C["orange"])
            + fillc(160, 168, 16, C["orange"], ow=2.6) + P("M160 152 q6 -8 12 -6", C["green"], 3) + fillc(180, 140, 11, C["orange"], ow=2.4))

@sc("getraenk", "mint")
def _():
    return (P("M0 182 H200", C["tan"], 6) + glass_(24, 178, 1.2, C["orange"], .8) + glass_(62, 178, 1.2, C["sky"], .8)
            + tcup(102, 178, 1.3, WHITE, C["red"], C["wood"], steam_=2) + glass_(142, 178, 1.2, C["dbrown"], .8, ice=True, straw=C["red"])
            + bottle_(180, 178, .9, C["sky"], C["blue"]) + sparkle(60, 60) + sparkle(140, 50, C["rasp"]))

@sc("tasse", "pink")
def _():
    return tcup(100, 150, 3.4, WHITE, C["rasp"], WHITE) + heart(170, 50, .6, C["rasp"])

@sc("glas", "blue")
def _():
    return glass_(100, 180, 3.4) + sparkle(150, 60, WHITE, 7) + sparkle(46, 80, WHITE, 5)

@sc("zahlen-bitte", "cream")
def _():
    return (fl() + seated(man_, 44, 1.0, 1, arms=("down", "up"), face="big", c=C["coral"]) + bistro(96, TY, 50)
            + scl(wallet(0, 0, C["brown"]), 82, TY - 14, .5) + tcup(110, TY, .7, sauc=False)
            + marco(162, arms=("down", (20, -14)), face="smile") + excl(66, 50, C["red"], 1.2))

@sc("rechnung", "cream")
def _():
    return saucer(98, 160, 72, C["sky"]) + bill(72, 70, 52, 84) + pencil(140, 150, -70, C["red"]) + coin(52, 156, 9) + coin(40, 162, 8)

@sc("besetzt", "peach")
def _():
    o = fl() + seated(woman_, 30, .95, 1, thin=True, arms=("down", (20, 6)), face="smile") + seated(man_, 110, .95, -1, arms=((20, 6), "down"), face="smile", c=C["teal"])
    o += bistro(70, G - 48, 40) + tcup(64, G - 48, .7, sauc=False) + tcup(78, G - 48, .7, WHITE, C["red"], sauc=False)
    o += chair_(162, -1) + scl(jacket(0, 0, C["green"]), 150, G - 30, .6) + bag_(170, G - 34, C["rasp"], 22, 18) + mark(160, 104)
    return o

@sc("draussen-sitzen", "yellow")
def _():
    o = sky(C["ice"], 46) + sun(176, 22, 12, face=False) + bistro_front(10, 190, G - 14, 24) + grass(G + 2)
    o += seated(woman_, 50, .95, 1, thin=True, arms=("down", (20, 0)), face="big", c=C["rasp"]) + seated(man_, 150, .95, -1, arms=((20, 0), "down"), face="big", c=C["teal"])
    o += bistro(100, G - 48, 50) + tcup(92, G - 48, .7, sauc=False) + glass_(110, G - 48, .5, C["orange"])
    return o

@sc("kuchen", "pink")
def _(): return slice_(96, 162, 2.5) + fork(168, 176, 1.4, 20)

@sc("kalt", "blue")
def _():
    return glass_(92, 182, 2.6, C["lemon"], .8, ice=True, straw=C["blue"]) + snow(160, 50, 16) + snow(38, 46, 11) + snow(166, 120, 9)

@sc("trinken", "mint")
def _():
    x, s = 92, 1.35; L, B, r, yb, hy_ = _geo(x, G, s)
    gx, gy = x + 27*s, hy_ - 14*s
    return (grass(G + 2) + person(x, G, s, body="shirt", c=C["orange"], c2=C["navy"], hair=("short", C["hbrown"]), arms=("down", (9, -24)), eyes="closed")
            + f'<g transform="rotate(-135 {gx:.1f} {gy:.1f})">{glass_(gx, gy, .85, C["sky"], .35)}</g>' + drop(x + 4, hy_ + 18*s, .7) + drop(160, 120, 1.2) + drop(170, 144, .9))

@sc("zahlen", "cream")
def _():
    o = marco(170, arms=("down", "down"), face="big") + counter_(112, 200, 126)
    o += terminal(126, 120) + woman_(56, arms=("down", (32, -8)), face="smile", c=C["purple"])
    hx, hy_ = handp(56, G, 1.05, 1, (32, -8))
    return fl() + o + card(hx + 6, hy_ - 2, C["blue"], -20) + waves(hx + 26, hy_ - 4, C["red"], 1)

@sc("cafe", "yellow")
def _():
    o = sky(C["ice"], 40) + sun(30, 22, 11, face=False) + bistro_front(40, 196, G, 36) + grass(G + 2)
    o += bistro(26, G - 42, 34) + tcup(26, G - 42, .7, sauc=False) + chairp(4) + P("M140 58 q10 -8 20 0", WHITE, 2)
    o += flower(186, G - 2, C["red"]) + flower(56, G - 2, C["rasp"])
    return o

@sc("bekommen", "peach")
def _():
    o = fl() + marco(48, arms=("down", (28, 0)), face="smile")
    o += woman_(150, arms=((26, -2), (-6, 6)), face="big", eyes="happy", c=C["emerald"])
    o += tcup(108, 120, 1.0, liquid=C["wood"], steam_=2) + mark(150, 56) + heart(180, 64, .5)
    return o

@sc("mitnehmen", "mint")
def _():
    o = fl() + woman_(62, arms=("down", (30, 4)), face="big", c=C["coral"]) + bag_(122, 172, C["rasp"], 40, 40)
    o += box_(104, 96, 36, 28, C["pink"]) + P("M122 68 v28 M104 82 h36", C["red"], 2.4) + arrow(122, 104, 122, 128, C["red"], 3.4)
    return o

@sc("zucker", "cream")
def _():
    o = cube(60, 150, 1.6) + cube(80, 142, 1.6) + cube(100, 150, 1.6) + cube(76, 126, 1.6)
    o = o + scribble("M34 150 Q34 186 92 186 Q150 186 150 150 Z", (34, 150, 150, 186), C["sky"], ow=2.6) + f'<ellipse cx="92" cy="150" rx="58" ry="7" fill="none" stroke="{INK}" stroke-width="2.4"/>'
    o += P("M150 136 L178 76 M160 140 L184 82", C["grey"], 3) + cube(160, 182, 1.2) + cube(30, 60, 1.3) + cube(150, 40, 1.2)
    return o

@sc("mineralwasser", "blue")
def _():
    o = P("M0 186 H200", C["tan"], 6) + bottle_(70, 182, 1.75, C["sky"], C["blue"], bubbles=True) + glass_(146, 182, 1.9, C["ice"], .8, bubbles=True)
    for k in range(6): o += circ(140 + R.uniform(-10, 10), 90 - k*9, 2 + R.uniform(0, 1.6), C["blue"], 1.6)
    return o

@sc("getraenkekarte", "lav")
def _(): return menucard(46, 14, 108, 166, C["red"]) + tcup(170, 186, .8, liquid=C["wood"], sauc=False)

@sc("zusammen-oder-getrennt", "peach")
def _():
    o = fl() + marco(100, s=1.05, arms=((14, 10), (14, 10)), face="smile")
    o += seated(woman_, 30, .9, 1, thin=True, arms=("down", (16, 4)), face="smile") + seated(man_, 170, .9, -1, arms=((16, 4), "down"), face="smile", c=C["teal"])
    o += bistro(100, G - 44, 56)
    o += bubble(8, 6, 184, 58, 100, 74, bill(24, 14, 24, 32) + txt(100, 46, "?", 30, C["red"]) + bill(140, 14, 20, 28) + bill(164, 18, 20, 28))
    return o

@sc("heiss", "peach")
def _(): return tcup(84, 172, 2.6, WHITE, C["red"], C["brown"]) + steam(84, 124, 3, 2.4, C["grey"], 1.3) + flame(164, 176, 1.8)

@sc("sich-beschweren", "grey")
def _():
    o = fl() + seated(man_, 44, 1.0, 1, arms=("down", "point"), face="frown", c=C["coral"]) + bistro(100, TY, 50)
    o += tcup(102, TY, 1.1, liquid=C["brown"]) + snow(102, 102, 10)
    o += marco(166, arms=("chest", "chest"), face="sad") + drop(186, 82, .9, C["sky"])
    o += P("M22 74 l6 6 M40 66 v8 M58 74 l-6 6", C["red"], 3)
    return o

@sc("cola", "cream")
def _(): return glass_(100, 182, 2.7, C["dbrown"], .82, ice=True, straw=C["red"]) + sparkle(160, 60, C["amber"])

@sc("kellner", "mint")
def _():
    x, s = 86, 1.3; hx, hy_ = handp(x, G, s, 1, (16, -22))
    return (fl() + marco(x, s=s, apron=True, arms=("down", (16, -22)), face="big") + tray_(hx + 4, hy_ - 2, 54, tcup(hx - 8, hy_ - 4, .8, liquid=C["wood"], sauc=False) + glass_(hx + 14, hy_ - 4, .6, C["orange"]))
            + mark(x, 46))

@sc("kellnerin", "pink")
def _():
    x, s = 86, 1.25; hx, hy_ = handp(x, G, s, 1, (16, -20))
    return (fl() + anna(x, s=s, arms=("down", (16, -20)), face="big") + tray_(hx + 4, hy_ - 2, 50, tcup(hx - 8, hy_ - 4, .8, liquid=C["wood"], sauc=False) + tcup(hx + 14, hy_ - 4, .8, WHITE, C["red"], C["wood"], sauc=False))
            + mark(x, 50))

@sc("probieren", "lav")
def _():
    x, s = 78, 1.3; L, B, r, yb, hy_ = _geo(x, G, s)
    o = fl() + woman_(x, s=s, arms=("down", (6, -4)), face="o", eyes="closed", c=C["emerald"])
    o += spoon(x + 21*s, hy_ + 18*s, .9, -59) + sparkle(x - 30, hy_ - 10) + sparkle(x + 34, hy_ - 22, C["rasp"])
    o += bistro(156, G - 60, 50) + slice_(156, G - 62, .7)
    return o

@sc("cappuccino", "yellow")
def _():
    return fl() + marco(46, arms=("down", (30, -6)), face="big") + topcup(132, 104, 32, C["wood"], C["tan"], True) + sparkle(178, 48) + sparkle(96, 52)

@sc("becher", "peach")
def _(): return P("M0 186 H200", C["tan"], 6) + mug(94, 182, 3.4, C["teal"], C["wood"], steam_=2)

@sc("leitungswasser", "blue")
def _():
    o = "".join(P(f"M0 {y} H200", WHITE, 1.6) for y in (40, 80, 120)) + "".join(P(f"M{x} 0 V150", WHITE, 1.6) for x in (40, 80, 120, 160))
    o += fillrect(10, 150, 180, 40, C["lgrey"], ow=2.6) + tap(112, 50, 1.4)
    o += stream(112, 52, 110) + glass_(112, 168, 2.0, C["sky"], .55)
    return o

@sc("bedienung", "mint")
def _():
    o = fl() + seated(woman_, 40, 1.0, 1, thin=True, arms=("down", (18, 4)), face="smile", c=C["purple"]) + bistro(94, TY, 46)
    o += amir(150, G, s=1.15, arms=((18, 6), (-2, 12)), face="big") + fillrect(136, 120, 28, 30, C["night"], ow=2) + pad(110, 110, 22, 28, 2) + mark(150, 56)
    return o

@sc("kaennchen", "cream")
def _(): return P("M0 186 H200", C["tan"], 6) + tray_(100, 182, 150) + kaennchen(72, 178, 1.5, C["lgrey"]) + tcup(140, 178, 1.5, WHITE, C["sky"], C["wood"]) + steam(72, 122, 2, 1.1) + cube(110, 172, .9)

@sc("lecker", "pink")
def _():
    x, s = 72, 1.4; L, B, r, yb, hy_ = _geo(x, G, s)
    o = fl() + woman_(x, s=s, arms=("down", (12, -16)), face="big", eyes="happy", c=C["sky"], hc=C["copper"]) + tongue(x, hy_, s)
    hx, hy2 = handp(x, G, s, 1, (12, -16))
    o += fork(hx, hy2 + 4, 1, 10) + heart(130, 50, .6) + heart(150, 34, .45) + bistro(156, G - 56, 50) + slice_(156, G - 58, .7)
    return o

@sc("trinkgeld", "yellow")
def _():
    return (saucer(96, 156, 70, C["amber"]) + tcup(82, 154, 1.7, WHITE, C["amber"], WHITE, sauc=False)
            + coin(136, 156, 11) + coin(150, 150, 10) + coin(144, 140, 9) + sparkle(160, 120) + sparkle(120, 118, C["orange"], 4) + heart(40, 60, .5))

@sc("sahne", "lav")
def _():
    x, s = 58, 1.1; hx, hy_ = handp(x, G, s, 1, (24, -18))
    return (fl() + anna(x, s=s, arms=("down", (24, -18)), face="big") + bistro(128, G - 42, 70) + slice_(128, G - 44, 1.05)
            + cream_blob(126, 108, 1.2) + pipingbag(124, 92, 1.0))

@sc("espresso", "cream")
def _():
    o = counter_(0, 200, 150) + machine(100, 144, 1.7)
    o += P("M100 82 v42", C["dbrown"], 4) + tcup(100, 138, 1.0, WHITE, C["red"], C["dbrown"]) + bean(170, 136, 20) + bean(184, 140, -20)
    return fl() + o

@sc("hafermilch", "mint")
def _():
    return P("M0 186 H200", C["tan"], 6) + oat(30, 182, 1.3) + oat(48, 182, 1.1) + carton(98, 182, 1.75, C["ochre"]) + glass_(162, 182, 1.6, C["pgrey"], .8)

@sc("theke", "peach")
def _():
    o = fl() + counter_(14, 186, 112) + machine(150, 106, .8) + tcup(56, 104, .8, liquid=C["wood"]) + tcup(84, 104, .8, WHITE, C["red"], C["wood"])
    o += glass_(110, 104, .5, C["orange"]) + P("M14 140 h172 M14 160 h172", C["wood"], 2)
    return o + mark(100, 150)

@sc("koffeinfrei", "cream")
def _(): return tcup(76, 176, 2.4, WHITE, C["green"], C["wood"], steam_=2) + bolt(160, 52) + xmark(158, 70, 22)

@sc("nachbestellen", "cream")
def _():
    hx, hy_ = handp(50, sy(), 1.0, 1, "up")
    o = fl() + seated(man_, 50, 1.0, 1, arms=("down", "up"), face="big", c=C["teal"]) + glass_(hx + 2, hy_ + 6, .75) + bistro(100, TY, 50) + glass_(104, TY, .6)
    o += bubble(96, 10, 76, 50, 90, 72, glass_(120, 50, .7, C["orange"]) + plus(150, 34)) + marco(170, s=1.0, arms=("down", "down"), face="smile")
    return o

@sc("servieren", "yellow")
def _():
    o = fl() + marco(46, apron=True, arms=("down", (30, 8)), face="smile")
    o += seated(woman_, 158, 1.0, -1, thin=True, arms=((20, 6), "down"), face="big", eyes="happy", c=C["rasp"])
    o += bistro(104, TY, 60) + slice_(102, TY - 2, .8)
    return o

@sc("einschenken", "mint")
def _():
    x, s = 46, 1.1; hx, hy_ = handp(x, G, s, 1, (28, -10))
    tx, ty = hx + 18, hy_ + 18
    o = fl() + anna(x, s=s, arms=("down", (28, -10)), face="smile") + f'<g transform="rotate(30 {tx:.1f} {ty:.1f})">{teapot(tx, ty, 1.0, C["lgrey"], glassy=False)}</g>'
    o += stream(141, 114, 136, C["amber"]) + bistro(146, TY, 50) + tcup(144, TY, 1.0, WHITE, C["green"], C["amber"])
    return o

@sc("kraeutertee", "mint")
def _():
    x, s = 56, 1.1; hx, hy_ = handp(x, G, s, 1, (22, -4))
    o = fl() + anna(x, s=s, arms=("down", (22, -4)), face="big", eyes="happy") + tcup(hx + 12, hy_ + 4, 1.0, WHITE, C["green"], C["lgreen"], steam_=2)
    o += scribble("M136 186 l-6 -30 h44 l-6 30 Z", (130, 156, 174, 186), C["coral"], ow=2.6) + herb(146, 158, 1.5) + herb(160, 156, 1.3, C["lgreen"])
    o += f'<ellipse cx="{hx+12:.1f}" cy="{hy_-10:.1f}" rx="5" ry="2.4" fill="{C["green"]}" stroke="{C["dgreen"]}" stroke-width="1"/>'
    return o

@sc("lauwarm", "cream")
def _(): return tcup(70, 166, 2.4, WHITE, C["amber"], C["tan"], steam_=1) + thermo(158, 160, .45, C["orange"]) + smiley(158, 38, 12, C["amber"], "meh")

@sc("barista", "peach")
def _():
    x, s = 58, 1.2; hx, hy_ = handp(x, G, s, 1, (22, -2))
    o = fl() + counter_(100, 200, 146) + machine(156, 140, 1.0)
    o += marco(x, s=s, arms=("down", (22, -2)), face="big") + jug(hx + 14, hy_ + 30, .7, C["lgrey"], foam=True)
    o += P(f"M140 106 L{hx+16:.1f} {hy_+4:.1f}", C["dgrey"], 3) + steam(hx + 16, hy_ - 4, 2, 1.0) + sparkle(30, 50) + sparkle(100, 40, C["rasp"]) + star(18, 90, 5, C["amber"]) + mark(x, 54)
    return o

@sc("kaffeespezialitaet", "lav")
def _():
    hx, hy_ = handp(52, G, 1.15, 1, (28, 2))
    return fl() + marco(52, arms=("down", (28, 2)), face="big", eyes="happy") + tall_glass(hx + 22, hy_ + 30, 1.25) + sparkle(160, 50) + sparkle(176, 92, C["rasp"]) + star(150, 30, 5, C["amber"])

@sc("filterkaffee", "cream")
def _():
    return (P("M0 186 H200", C["tan"], 6) + carafe(100, 182, 1.4) + filtercone(100, 102, 1.3) + drop(100, 112, .8, C["dbrown"]) + drop(100, 124, .6, C["dbrown"])
            + steam(100, 56, 2, 1.0))

@sc("stehtisch", "yellow")
def _():
    o = fl() + man_(54, s=1.15, arms=("down", (24, -6)), face="big", c=C["teal"]) + woman_(148, s=1.1, arms=((24, -6), "down"), face="big", c=C["rasp"])
    o += hightable(100, G - 74, 60) + tcup(88, G - 74, .8, liquid=C["wood"], sauc=False) + tcup(112, G - 74, .8, WHITE, C["red"], C["wood"], sauc=False)
    return o

@sc("aufgeschaeumt", "blue")
def _():
    x, y, s = 92, 182, 1.7
    o = P("M0 186 H200", C["tan"], 6) + jug(x, y, s, C["ice"])
    o += solid(f"M{x-26} {y-68} q-6 -16 10 -20 q6 -16 22 -8 q14 -10 22 6 q16 2 8 22 Z", WHITE) + P(f"M{x-26} {y-68} q-6 -16 10 -20 q6 -16 22 -8 q14 -10 22 6 q16 2 8 22", INK, 2.2)
    for k in range(7): o += circ(x - 18 + R.uniform(0, 40), y - 78 - R.uniform(0, 16), R.uniform(1.6, 3.2), C["lgrey"], 1.4)
    o += P(f"M{x+6} {y-74} L{x+70} {y-150}", C["dgrey"], 5) + circ(x + 4, y - 72, 5, C["dgrey"], 2.2) + fillrect(x + 62, y - 176, 16, 30, C["night"], ow=2.2)
    return o + circ(40, 50, 3.4, WHITE, 2) + circ(52, 70, 2.6, WHITE, 2) + circ(30, 84, 2, WHITE, 2)

@sc("ungesuesst", "mint")
def _(): return tcup(78, 176, 2.3, WHITE, C["green"], C["amber"], steam_=2) + teabag(70, 128, 1.4) + cube(156, 66, 2.6) + xmark(158, 66, 26)

@sc("mit-schuss", "peach")
def _():
    x, s = 56, 1.15; hx, hy_ = handp(x, G, s, 1, (26, -14))
    o = fl() + marco(x, s=s, arms=("down", (26, -14)), face="big", eyes="happy") + f'<g transform="rotate(120 {hx+4:.1f} {hy_:.1f})">{flask(hx + 4, hy_ + 14, 1.1)}</g>'
    o += P(f"M{hx+20:.1f} {hy_+10:.1f} q2 10 4 22", C["amber"], 3) + bistro(136, TY, 50) + tcup(130, TY, 1.1, WHITE, C["red"], C["wood"]) + sparkle(150, 74)
    return o

@sc("stammgast", "cream")
def _():
    o = fl() + photo_wall(84, 22) + seated(klaus, 52, 1.0, 1, arms=("down", (18, 2)), face="big") + bistro(104, TY, 46)
    o += marco(166, arms=((24, -4), "down"), face="big") + tcup(126, 116, .9, liquid=C["wood"], steam_=1) + heart(98, 86, .5) + mark(52, 76)
    return o

@sc("aufs-haus", "pink")
def _():
    o = fl() + marco(46, arms=("down", (30, 8)), face="big", eyes="happy") + seated(man_, 160, 1.0, -1, arms=((20, 6), "down"), face="o", c=C["teal"])
    o += bistro(104, TY, 60) + slice_(102, TY - 2, .8) + heart(124, 116, .45)
    o += bubble(6, 6, 64, 46, 40, 72, coin(38, 28, 12) + xmark(38, 28, 13))
    return o

@sc("sich-etwas-goennen", "lav")
def _():
    o = fl() + seated(anna, 58, 1.1, 1, thin=True, arms=("down", (18, 4)), face="big", eyes="closed") + bistro(118, TY, 64)
    o += slice_(122, TY - 2, 1.0) + tcup(150, TY, .7, sauc=False) + heart(40, 52, .6) + heart(90, 40, .45) + sparkle(150, 60) + sparkle(178, 90, C["rasp"])
    return o

@sc("milchschaum", "blue")
def _():
    o = topcup(96, 100, 54, C["tan"]) + f'<circle cx="96" cy="100" r="42" fill="{WHITE}" stroke="none"/>'
    for k in range(16): o += circ(96 + R.uniform(-30, 30), 100 + R.uniform(-28, 28), R.uniform(2, 5), C["lgrey"], 1.4)
    return o + spoon(170, 190, 1.4, 20)

@sc("kuchentheke", "peach")
def _():
    o = fl() + anna(100, s=1.2, arms=((16, -6), (16, -6)), face="big")
    o += f'<rect x="12" y="108" width="176" height="78" fill="{C["ice"]}" fill-opacity=".45"/>'
    for k, (c, c2) in enumerate(((C["pink"], C["sand"]), (C["dbrown"], C["brown"]), (C["yellow"], C["sand"]), (C["rasp"], WHITE))):
        o += cake_round(38 + k*42, 140, 14, c, c2) + cake_round(38 + k*42, 180, 14, (C["red"], C["lgreen"], C["orange"], C["pink"])[k], C["sand"])
    o += P("M12 146 H188", C["wood"], 3) + P("M12 186 V108 H188 V186", INK, 2.6) + P("M20 116 l12 60", WHITE, 2.6)
    return o

@sc("ich-haette-gern", "cream")
def _():
    o = fl() + anna(160, s=1.05, arms=("down", "down"), face="smile")
    o += vitrine(96, G, 100, 64, ((C["pink"], C["sand"]), (C["dbrown"], C["brown"])))
    o += woman_(46, arms=("down", (36, 12)), face="smile", c=C["teal"]) + bubble(8, 8, 76, 50, 40, 76, slice_(46, 48, .7))
    return o

@sc("was-darfs-sein", "mint")
def _():
    o = fl() + marco(58, arms=((18, 6), (-2, 12)), face="big") + pad(26, 108, 24, 30, 2) + pencil(80, 122, -150)
    o += bubble(14, 6, 66, 46, 50, 74, txt(47, 40, "?", 34, C["red"]))
    o += seated(woman_, 156, 1.0, -1, thin=True, arms=((16, 4), "down"), face="smile", c=C["rasp"]) + bistro(112, TY, 40) + scl(menucard(0, 0, 70, 94), 100, TY - 30, .3)
    return o

@sc("sonst-noch-etwas", "yellow")
def _():
    o = fl() + marco(140, arms=("down", (18, -6)), face="smile") + ebrow(140, G - 77*1.15, 1.15) + counter_(92, 200, 130)
    o += tcup(116, 124, .8, liquid=C["wood"]) + slice_(160, 124, .55)
    o += woman_(44, arms=("down", "down"), face="smile", c=C["purple"]) + bubble(120, 8, 76, 48, 150, 60, plus(144, 32, C["green"], 9) + txt(174, 44, "?", 30, C["red"]))
    return o

@sc("ist-hier-noch-frei", "peach")
def _():
    o = fl() + seated(man_, 36, .95, 1, arms=("down", (16, 4)), face="smile", c=C["teal"]) + bistro(84, G - 48, 44) + tcup(80, G - 48, .7, sauc=False)
    o += chair_(124, 1) + woman_(170, arms=((34, 16), "down"), face="smile", c=C["rasp"]) + bubble(130, 4, 60, 44, 162, 66, txt(160, 38, "?", 30, C["red"]))
    return o

def photo_wall(x, y):                                # фото Клауса на стене: «он тут всегда»
    return f'<rect x="{x}" y="{y}" width="34" height="40" fill="{C["ice"]}"/>' + head(x + 17, y + 18, 9, hair=("bald", C["lgrey"]), beard=C["lgrey"], body=C["brown"]) + f'<rect x="{x}" y="{y}" width="34" height="40" fill="none" stroke="{C["wood"]}" stroke-width="4"/>'

KEYS = {
 "bestellen": "bestellen", "nehmen": "nehmen", "der Kaffee": "kaffee", "der Tee": "tee", "das Wasser": "wasser", "die Milch": "milch",
 "zum Mitnehmen": "zum-mitnehmen", "zum Hier-Trinken": "zum-hier-trinken", "groß": "gross", "klein": "klein", "der Milchkaffee": "milchkaffee",
 "der Saft": "saft", "das Getränk": "getraenk", "die Tasse": "tasse", "das Glas": "glas", "Zahlen bitte": "zahlen-bitte", "die Rechnung": "rechnung",
 "besetzt": "besetzt", "draußen sitzen": "draussen-sitzen", "der Kuchen": "kuchen", "kalt": "kalt", "trinken": "trinken", "zahlen": "zahlen",
 "das Café": "cafe", "bekommen": "bekommen", "mitnehmen": "mitnehmen", "der Zucker": "zucker", "das Mineralwasser": "mineralwasser",
 "die Getränkekarte": "getraenkekarte", "zusammen oder getrennt": "zusammen-oder-getrennt", "heiß": "heiss", "sich beschweren": "sich-beschweren",
 "die Cola": "cola", "der Kellner": "kellner", "die Kellnerin": "kellnerin", "probieren": "probieren", "der Cappuccino": "cappuccino",
 "der Becher": "becher", "das Leitungswasser": "leitungswasser", "die Bedienung": "bedienung", "das Kännchen": "kaennchen", "lecker": "lecker",
 "das Trinkgeld": "trinkgeld", "die Sahne": "sahne", "der Espresso": "espresso", "die Hafermilch": "hafermilch", "die Theke": "theke",
 "koffeinfrei": "koffeinfrei", "nachbestellen": "nachbestellen", "servieren": "servieren", "einschenken": "einschenken", "der Kräutertee": "kraeutertee",
 "lauwarm": "lauwarm", "der Barista": "barista", "die Kaffeespezialität": "kaffeespezialitaet", "der Filterkaffee": "filterkaffee",
 "der Stehtisch": "stehtisch", "aufgeschäumt": "aufgeschaeumt", "ungesüßt": "ungesuesst", "mit Schuss": "mit-schuss", "der Stammgast": "stammgast",
 "aufs Haus": "aufs-haus", "sich etwas gönnen": "sich-etwas-goennen", "der Milchschaum": "milchschaum", "die Kuchentheke": "kuchentheke",
 "Ich hätte gern …": "ich-haette-gern", "Was darf's sein?": "was-darfs-sein", "Sonst noch etwas?": "sonst-noch-etwas", "Ist hier noch frei?": "ist-hier-noch-frei",
}
