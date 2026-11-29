# Тема 3 · Buchstabieren & Nummern diktieren — секретариат школы: господин Йылмаз записывает детей на экскурсию,
# Лея диктует фамилию по буквам, Финн — номер родителей, секретарша фрау Кох всё переспрашивает.
# Тема про буквы и цифры, поэтому здесь буквы, цифры и знаки (@ . - _ /) в картинках можно — это и есть смысл слова.
# Немецкое слово-ответ целиком в рисунке не пишем.
from kid import *
from t002 import yilmaz, lea, finn, floor_, doc, desk, tag, bulb

SC = {}
def sc(k, paper):
    def d(f): SC[k] = (paper, f); return f
    return d

G = 186
def koch(x, y=G, s=1.15, **kw):          # секретарша фрау Кох: очки, пучок, жёлтая кофта
    a = dict(body="dress", c=C["amber"], hair=("bun", C["copper"]), glasses=True, skin=C["skin2"]); a.update(kw); return person(x, y, s, **a)

# ---------- предметы темы ----------
X = lambda t: t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def tile(x, y, ch, size=40, c=C["sky"], tc=INK, fs=None):
    return fillrect(x, y, size, size, c, ow=2.8) + txt(x + size/2, y + size*.74, X(ch), fs or int(size*.72), tc)
def word(x, y, s, size=22, c=INK, hl=None, hc=C["red"]):       # строка символов, hl — индексы, выделенные цветом
    o = ""; w = size*.62
    for i, ch in enumerate(s):
        o += txt(x + i*w, y, X(ch), size, hc if hl and i in hl else c)
    return o
def sym(ch, hl_y=None):                  # «a ? b»: буквы синие, знак — красный посередине
    o = txt(44, 120, "a", 72, C["blue"]) + txt(156, 120, "b", 72, C["blue"]) + txt(100, 120, X(ch), 72, C["red"])
    return o + (fillrect(80, hl_y, 40, 10, C["yellow"], outline=False, vertical=False) if hl_y else "") + floor_()
def ring(x, y, r=14, c=C["red"]): return circ(x, y, r, c, 2.8)
def check(x, y, s=1, c=C["green"]): return P(f"M{x-10*s} {y} l{8*s} {9*s} l{16*s} {-20*s}", c, 5*s)
def cross(x, y, s=1, c=C["red"]): return P(f"M{x-10*s} {y-10*s} l{20*s} {20*s} M{x+10*s} {y-10*s} l{-20*s} {20*s}", c, 5*s)
def pad(x, y, w=60, h=74, rows=4, c=C["lemon"], scrib=None):
    o = fillrect(x, y, w, h, c, ow=2.6) + P(" ".join(f"M{x+6+k*10} {y-4} v8" for k in range(int(w/10))), C["grey"], 2)
    for i in range(rows):
        yy = y + 16 + i*14; o += P(f"M{x+6} {yy} h{w-12}", C["sky"], 1.4)
    return o + (scrib or "")
def pencil(x, y, a=-40, c=C["amber"]):
    r = math.radians(a); dx, dy = math.cos(r)*30, math.sin(r)*30
    return P(f"M{x} {y} l{dx:.1f} {dy:.1f}", c, 7) + P(f"M{x} {y} l{dx*.18:.1f} {dy*.18:.1f}", INK, 3)
def envelope(x, y, w=80, h=52, c=WHITE):
    return fillrect(x, y, w, h, c, ow=2.8) + P(f"M{x} {y} L{x+w/2} {y+h*.55} L{x+w} {y}", INK, 2.4)
def deskphone(x, y, c=C["red"]):
    o = fillrect(x - 26, y - 22, 52, 22, c, ow=2.6) + solid(f"M{x-30} {y-24} q0 -12 12 -12 h36 q12 0 12 12 l-10 0 l-4 -5 h-32 l-4 5 Z", c)
    for i in range(3):
        for k in range(3): o += dot(x - 10 + k*10, y - 16 + i*6, 1.8, WHITE)
    return o
def screen(x, y, w=70, h=44, inner="", c=C["night"]):
    return fillrect(x, y, w, h, c, ow=2.8) + f'<rect x="{x+6}" y="{y+6}" width="{w-12}" height="{h-12}" fill="{WHITE}" stroke="{INK}" stroke-width="1.6"/>' + inner
def keyboard(x, y, w=110, hl=None):
    o = fillrect(x, y, w, 30, C["lgrey"], ow=2.6)
    for r in range(3):
        for k in range(int((w - 8)/12)):
            col = C["red"] if hl == (r, k) else WHITE
            o += f'<rect x="{x+5+k*12}" y="{y+4+r*8}" width="9" height="6" rx="1" fill="{col}" stroke="{INK}" stroke-width="1"/>'
    return o
def snail(x, y):
    return (fillc(x, y - 14, 14, C["orange"], ow=2.6) + P(f"M{x} {y-14} m-6 0 a6 6 0 1 1 6 6 a3 3 0 1 1 -3 -3", INK, 2)
            + fillrect(x - 22, y - 6, 48, 9, C["lgreen"], ow=2.4) + P(f"M{x+22} {y-6} l4 -12 M{x+18} {y-6} l-1 -12", INK, 2) + dot(x + 26, y - 18, 2) + dot(x + 17, y - 18, 2))
def ear(x, y): return P(f"M{x} {y} q10 -14 18 0 q2 10 -8 14 q-4 2 -4 8", INK, 3) + fillc(x + 8, y - 2, 6, SKIN, ow=0, outline=False)
def loop(x, y, r=14, c=C["green"]): return P(f"M{x+r} {y} a{r} {r} 0 1 1 {-r*.6:.1f} {-r*.8:.1f}", c, 3.2) + solid(f"M{x+r-6} {y-4} l6 8 l6 -8 Z", c)
def office(): return P("M0 186 H200", C["wood"], 3) + fillrect(120, 120, 80, 10, C["wood"], ow=2.4)
def scissors(x, y):
    return circ(x - 6, y + 10, 5, C["red"], 2.6) + circ(x + 6, y + 10, 5, C["red"], 2.6) + P(f"M{x-4} {y+6} L{x+5} {y-14} M{x+4} {y+6} L{x-5} {y-14}", C["grey"], 3)

# ---------- сцены ----------
@sc("buchstabieren", "cream")
def _(): return floor_() + lea(44, arms=("down", "chest"), face="big") + bubble(70, 26, 124, 46, 64, 88, word(84, 58, "L-E-A", 24, C["blue"], hl={1, 3}, hc=C["grey"]))

@sc("buchstabe", "yellow")
def _(): return tile(56, 40, "B", 88, C["sky"]) + sparkle(160, 40, C["amber"], 7) + sparkle(40, 150, C["rasp"]) + floor_()

@sc("wiederholen", "mint")
def _(): return floor_() + finn(50, arms=("down", "fwd"), face="big") + bubble(80, 20, 50, 40, 70, 84, txt(105, 50, "7", 28, C["blue"])) + bubble(136, 60, 50, 40, 120, 100, txt(161, 90, "7", 28, C["blue"])) + loop(130, 40, 12)

@sc("noch-einmal", "peach")
def _(): return floor_() + koch(60, arms=("down", "up"), face="o") + loop(140, 70, 22, C["green"]) + txt(140, 80, "1", 22, C["green"])

@sc("langsam", "mint")
def _(): return floor_() + lea(46, arms=("down", "fwd"), face="o") + bubble(76, 24, 118, 40, 64, 84, word(92, 52, "a . b . c", 18, C["blue"])) + snail(140, G - 2)

@sc("nummer", "blue")
def _(): return doorway(70, G, 60, 120, inside=C["sky"], open_=False) + fillrect(84, 80, 32, 22, WHITE, ow=2.6) + txt(100, 98, "12", 18, C["red"]) + dot(122, 130, 3, C["amber"]) + floor_()

@sc("vorwahl", "cream")
def _(): return deskphone(44, 150) + bubble(70, 50, 124, 46, 50, 120, fillrect(78, 58, 42, 30, C["yellow"], outline=False) + word(82, 82, "030 4711", 20, C["grey"], hl={0, 1, 2}, hc=C["red"])) + floor_()

@sc("e-mail-adresse", "lav")
def _(): return envelope(60, 40, 84, 56) + fillrect(30, 120, 144, 34, WHITE, ow=2.6) + word(40, 144, "lea@kino.de", 18, C["blue"], hl={3}) + floor_()

@sc("richtig", "mint")
def _(): return floor_() + lea(60, arms=("down", "up"), face="big", eyes="happy") + fillrect(110, 50, 70, 84, WHITE, ow=2.6) + word(122, 82, "LEA", 20, C["blue"]) + check(146, 112, 1.1)

@sc("falsch", "pink")
def _(): return floor_() + finn(60, arms=("down", "down"), face="meh") + fillrect(110, 50, 70, 84, WHITE, ow=2.6) + word(122, 82, "FIN", 20, C["blue"]) + cross(146, 114, 1.1)

@sc("postleitzahl", "peach")
def _(): return envelope(30, 56, 140, 86) + fillrect(48, 108, 72, 22, WHITE, ow=2) + word(54, 126, "10115", 18, C["red"]) + fillrect(146, 64, 18, 22, C["red"], ow=2) + floor_()

@sc("schreiben", "cream")
def _(): return floor_() + lea(54, arms=("down", (30, 20))) + desk(70, 150, 110) + pad(96, 96, 64, 54, rows=3, c=WHITE, scrib=P("M102 112 q6 -6 12 0 t12 0 t12 0", C["blue"], 2.4)) + pencil(146, 112)

@sc("notieren", "yellow")
def _(): return office() + koch(60, arms=((20, -22), (34, 10))) + phone(82, 84, C["red"], .9) + pad(116, 56, 60, 64, scrib=P("M122 76 h20 M122 90 h30", C["blue"], 2.6)) + pencil(150, 96)

@sc("telefonnummer", "blue")
def _(): return deskphone(52, 158, C["red"]) + bubble(76, 40, 118, 44, 56, 128, word(86, 70, "71 23 05", 20, C["blue"])) + floor_()

@sc("handynummer", "mint")
def _(): return floor_() + finn(50, arms=("down", (26, -10))) + mobile(130, 100, C["night"], 3.4) + word(116, 98, "0171", 9, C["blue"]) + waves(158, 90, C["grey"], 1, 2)

@sc("punkt", "cream")
def _(): return sym(".") + ring(100, 112, 16)

@sc("bestaetigen", "mint")
def _(): return office() + koch(56, arms=("down", "hi"), face="big", eyes="happy") + doc(104, 40, 70, 86, photo=False, rows=4) + fillc(156, 110, 14, C["green"], ow=2.6) + check(156, 112, .6, WHITE)

@sc("deutlich", "yellow")
def _(): return floor_() + lea(44, arms=("down", "fwd"), face="big") + bubble(72, 24, 122, 60, 64, 84, word(90, 66, "ABC", 36, C["navy"])) + sparkle(186, 30, C["amber"])

@sc("kundennummer", "blue")
def _(): return fillrect(36, 54, 128, 80, C["sky"], ow=2.8) + fillrect(48, 66, 30, 22, C["amber"], outline=False) + P(" ".join(f"M{96+k*5} 70 v22" for k in range(12)), INK, 2) + word(56, 122, "#4711", 20, C["red"]) + floor_()

@sc("undeutlich", "grey")
def _(): return floor_() + finn(44, arms=("down", "down"), face="line") + bubble(72, 24, 122, 60, 60, 84, P("M86 58 q6 -10 12 0 t12 2 q-4 8 10 -4 t14 4 t12 -6 t12 4", C["lgrey"], 4) + word(96, 64, "?", 22, C["lgrey"]))

@sc("umlaut", "pink")
def _(): return tile(60, 56, "A", 80, C["lemon"]) + fillc(84, 40, 7, C["red"], ow=2.2) + fillc(116, 40, 7, C["red"], ow=2.2) + floor_()

@sc("diktieren", "cream")
def _(): return floor_() + yilmaz(40, arms=("down", "fwd"), face="big") + bubble(66, 14, 70, 34, 56, 70, word(76, 38, "L-E-A", 16, C["blue"])) + finn(160, s=.85, arms=((-20, 16), "down")) + pad(110, 104, 40, 50, rows=2, c=WHITE)

@sc("bindestrich", "cream")
def _(): return sym("-")

@sc("at-zeichen", "lav")
def _(): return fillc(100, 96, 56, WHITE, ow=3) + txt(100, 124, "@", 84, C["red"]) + floor_()

@sc("nachfragen", "peach")
def _(): return office() + koch(54, arms=("down", (26, -24)), face="o") + phone(76, 70, C["red"], .8) + bubble(90, 24, 50, 40, 74, 70, qmark(115, 52, C["blue"], 1.2)) + finn(160, s=.85, arms=("down", "fwd"))

@sc("alphabet", "yellow")
def _():
    o = fillrect(14, 20, 172, 130, C["dgreen"], ow=3)
    for i, ch in enumerate("ABCDEFGHIJKL"): o += txt(34 + (i % 6)*27, 60 + (i // 6)*44, ch, 26, WHITE)
    return o + P("M0 186 H200", C["wood"], 3) + P("M30 168 h20", WHITE, 4)

@sc("a-wie-anton", "mint")
def _(): return floor_() + tile(26, 40, "A", 60, C["lemon"]) + txt(108, 80, "=", 30, INK) + person(152, G, 1.0, body="shirt", c=C["blue"], c2=C["navy"], hair=("short", C["hbrown"]), arms=("hi", "down"), face="big")

@sc("aufschreiben", "blue")
def _(): return floor_() + koch(46, arms=("down", "fwd")) + bubble(72, 18, 80, 32, 60, 70, word(80, 40, "0 3 0", 16, C["blue"])) + arrow(120, 54, 140, 90, C["grey"]) + pad(126, 94, 56, 60, c=WHITE, scrib=word(134, 118, "030", 14, C["blue"])) + pencil(170, 128)

@sc("unterstrich", "cream")
def _(): return sym("_")

@sc("doppelt", "peach")
def _(): return tile(36, 60, "L", 60, C["sky"]) + tile(104, 60, "L", 60, C["sky"]) + txt(100, 160, "x2", 26, C["red"]) + floor_()

@sc("leerzeichen", "cream")
def _(): return tile(24, 66, "a", 50, C["lemon"]) + tile(126, 66, "b", 50, C["lemon"]) + P("M84 130 v10 h32 v-10", C["red"], 4) + P("M86 96 h28", C["grey"], 2, extra='stroke-dasharray="3 4"') + floor_()

@sc("verschreiben", "pink")
def _(): return floor_() + lea(50, arms=("down", (26, 4)), face="o") + fillrect(96, 46, 90, 70, WHITE, ow=2.6) + word(104, 84, "Laea", 22, C["blue"]) + P("M128 70 l12 18", C["red"], 3.4) + excl(178, 40)

@sc("schreibweise", "lav")
def _(): return fillrect(18, 40, 78, 44, WHITE, ow=2.6) + word(26, 70, "Meier", 18, C["blue"]) + fillrect(104, 40, 78, 44, WHITE, ow=2.6) + word(112, 70, "Mayer", 18, C["blue"], hl={1, 2}) + qmark(100, 130, C["red"], 1.4) + floor_()

@sc("leserlich", "mint")
def _(): return fillrect(30, 30, 140, 110, WHITE, ow=2.8) + word(44, 72, "Hallo", 30, C["navy"]) + P("M44 100 h110", C["sky"], 2) + check(150, 124) + floor_()

@sc("verstaendlich", "yellow")
def _(): return floor_() + yilmaz(46, arms=("down", "fwd"), face="big") + bubble(70, 26, 60, 36, 60, 70, word(80, 50, "A B", 18, C["navy"])) + finn(156, s=.9, arms=("down", "hi"), face="big", eyes="happy") + bulb(156, 40)

@sc("rufnummer", "blue")
def _(): return phone(60, 120, C["red"], 2.2) + bubble(96, 40, 96, 40, 80, 100, word(106, 66, "110 112", 16, C["red"])) + floor_()

@sc("grossgeschrieben", "cream")
def _(): return tile(24, 40, "A", 100, C["sky"]) + tile(140, 104, "a", 40, C["pgrey"]) + sparkle(150, 40, C["amber"], 7) + floor_()

@sc("kleingeschrieben", "cream")
def _(): return tile(20, 70, "A", 70, C["pgrey"]) + tile(126, 110, "a", 44, C["sky"]) + ring(148, 132, 30, C["red"]) + floor_()

@sc("ziffer", "yellow")
def _(): return tile(56, 40, "7", 88, C["coral"]) + floor_()

@sc("verhoeren", "peach")
def _(): return floor_() + lea(40, arms=("down", "fwd"), face="big") + bubble(56, 20, 40, 36, 50, 70, txt(76, 46, "P", 24, C["blue"])) + finn(156, arms=("down", (8, -40)), face="o") + think(116, 14, 46, 36, 150, 64, txt(139, 40, "B", 22, C["red"]))

@sc("durchwahl", "blue")
def _(): return office() + deskphone(160, 118, C["blue"]) + fillrect(14, 40, 120, 40, WHITE, ow=2.6) + word(22, 66, "4711-", 18, C["grey"]) + word(88, 66, "23", 20, C["red"]) + koch(60, G, .9, arms=("down", "point"))

@sc("ablesen", "mint")
def _(): return floor_() + finn(60, arms=((24, -10), (26, -14)), eyes="side", face="o") + fillrect(84, 56, 50, 40, WHITE, ow=2.4) + word(90, 80, "0 3 0", 12, C["blue"]) + bubble(140, 20, 52, 34, 120, 70, word(148, 42, "030", 14, C["blue"]))

@sc("schraegstrich", "cream")
def _(): return sym("/")

@sc("scharfe-s", "pink")
def _(): return tile(56, 40, "ß", 88, C["lemon"], tc=C["red"]) + floor_()

@sc("zwo", "peach")
def _(): return floor_() + koch(46, arms=("down", "up"), face="big") + bubble(80, 30, 56, 50, 64, 84, txt(108, 68, "2", 36, C["green"])) + txt(164, 70, "3", 30, C["lgrey"]) + cross(164, 60, .8)

@sc("zahlendreher", "yellow")
def _(): return tile(30, 40, "4", 44, C["sky"]) + tile(78, 40, "7", 44, C["sky"]) + tile(30, 120, "7", 44, C["coral"]) + tile(78, 120, "4", 44, C["coral"]) + arrow(52, 90, 96, 118, C["red"]) + arrow(100, 90, 56, 118, C["red"]) + floor_()

@sc("tippfehler", "grey")
def _(): return screen(40, 30, 120, 60, word(52, 68, "Haloo", 22, C["navy"], hl={3})) + keyboard(40, 110, 120, hl=(1, 4)) + floor_()

@sc("gross-und-kleinschreibung", "lav")
def _(): return tile(20, 50, "A", 46, C["sky"]) + tile(70, 72, "a", 24, C["pgrey"]) + tile(104, 50, "B", 46, C["sky"]) + tile(154, 72, "b", 24, C["pgrey"]) + P("M20 120 h160", C["grey"], 2) + floor_()

@sc("sonderzeichen", "blue")
def _(): return tile(22, 50, "#", 40, C["lemon"]) + tile(70, 50, "&", 40, C["pink"]) + tile(118, 50, "%", 40, C["mint"]) + tile(70, 104, "@", 40, C["sky"]) + sparkle(170, 120, C["amber"], 6) + floor_()

@sc("grossbuchstabe", "yellow")
def _(): return tile(50, 24, "G", 100, C["coral"]) + P("M30 130 v-100 M24 40 l6 -10 l6 10", C["red"], 3) + floor_()

@sc("zusammenschreiben", "mint")
def _(): return word(20, 60, "ab", 28, C["blue"]) + txt(64, 60, "+", 28) + word(80, 60, "cd", 28, C["blue"]) + arrow(100, 74, 100, 104, C["green"]) + fillrect(52, 110, 96, 40, WHITE, ow=2.6) + word(66, 140, "abcd", 28, C["green"]) + floor_()

@sc("fehlerfrei", "mint")
def _():
    o = fillrect(40, 24, 120, 140, WHITE, ow=2.8)
    for i in range(3): o += P(f"M52 {52+i*34} h70", C["blue"], 3) + check(140, 52 + i*34, .6)
    return o + sparkle(170, 30, C["amber"], 7) + floor_()

@sc("schreibweise-klaeren", "lav")
def _(): return floor_() + koch(40, s=1, arms=("down", "fwd")) + bubble(62, 14, 70, 34, 50, 70, word(70, 38, "Meier?", 14, C["blue"])) + lea(160, s=.95, arms=("fwd", "down")) + bubble(110, 76, 72, 34, 152, 112, word(118, 100, "M-A-Y", 14, C["green"]))

@sc("eszett", "peach")
def _(): return tile(24, 60, "ß", 64, C["lemon"], tc=C["red"]) + txt(104, 108, "=", 30) + word(128, 108, "sz", 40, C["blue"]) + floor_()

@sc("getrennt-geschrieben", "cream")
def _(): return fillrect(18, 70, 70, 44, WHITE, ow=2.6) + word(30, 102, "ab", 28, C["blue"]) + fillrect(112, 70, 70, 44, WHITE, ow=2.6) + word(124, 102, "cd", 28, C["blue"]) + P("M100 50 v90", C["red"], 2.4, extra='stroke-dasharray="5 5"') + scissors(100, 40) + floor_()

@sc("wie-schreibt-man-das", "cream")
def _(): return floor_() + koch(56, arms=("down", (20, -20)), face="o") + bubble(90, 20, 100, 44, 74, 70, word(100, 50, "A-B-?", 20, C["blue"]))

@sc("gross-oder-klein", "yellow")
def _(): return floor_() + finn(46, arms=("down", (24, -14)), face="o", eyes="side") + bubble(76, 24, 116, 56, 60, 84, tile(86, 32, "A", 36, C["sky"]) + txt(134, 62, "/", 24) + tile(146, 44, "a", 24, C["pgrey"])) + qmark(176, 120, C["red"], 1.2)

@sc("stimmt-das-so", "mint")
def _(): return floor_() + lea(56, arms=("up", "down"), face="o") + fillrect(80, 26, 70, 56, WHITE, ow=2.6) + word(88, 58, "LEA", 18, C["blue"]) + qmark(166, 60, C["blue"], 1.3) + check(166, 120, .8)

KEYS = {
 "buchstabieren": "buchstabieren", "der Buchstabe": "buchstabe", "wiederholen": "wiederholen", "noch einmal": "noch-einmal", "langsam": "langsam",
 "die Nummer": "nummer", "die Vorwahl": "vorwahl", "die E-Mail-Adresse": "e-mail-adresse", "richtig": "richtig", "falsch": "falsch",
 "die Postleitzahl": "postleitzahl", "schreiben": "schreiben", "notieren": "notieren", "die Telefonnummer": "telefonnummer", "die Handynummer": "handynummer",
 "der Punkt": "punkt", "bestätigen": "bestaetigen", "deutlich": "deutlich", "die Kundennummer": "kundennummer", "undeutlich": "undeutlich",
 "der Umlaut": "umlaut", "diktieren": "diktieren", "der Bindestrich": "bindestrich", "das At-Zeichen": "at-zeichen", "nachfragen": "nachfragen",
 "das Alphabet": "alphabet", "A wie Anton": "a-wie-anton", "aufschreiben": "aufschreiben", "der Unterstrich": "unterstrich", "doppelt": "doppelt",
 "das Leerzeichen": "leerzeichen", "sich verschreiben": "verschreiben", "die Schreibweise": "schreibweise", "leserlich": "leserlich",
 "verständlich": "verstaendlich", "die Rufnummer": "rufnummer", "großgeschrieben": "grossgeschrieben", "kleingeschrieben": "kleingeschrieben",
 "die Ziffer": "ziffer", "sich verhören": "verhoeren", "die Durchwahl": "durchwahl", "ablesen": "ablesen", "der Schrägstrich": "schraegstrich",
 "das scharfe S": "scharfe-s", "zwo": "zwo", "der Zahlendreher": "zahlendreher", "der Tippfehler": "tippfehler",
 "die Groß- und Kleinschreibung": "gross-und-kleinschreibung", "das Sonderzeichen": "sonderzeichen", "der Großbuchstabe": "grossbuchstabe",
 "zusammenschreiben": "zusammenschreiben", "fehlerfrei": "fehlerfrei", "die Schreibweise klären": "schreibweise-klaeren", "das Eszett": "eszett",
 "getrennt geschrieben": "getrennt-geschrieben", "Wie schreibt man das?": "wie-schreibt-man-das", "groß oder klein?": "gross-oder-klein",
 "Stimmt das so?": "stimmt-das-so",
}
