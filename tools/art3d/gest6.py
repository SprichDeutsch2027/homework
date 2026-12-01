# Жесты темы 6 (Meine Familie): значки-портреты родни (головы с причёсками), кольца, сердце пополам, дом, аист, гнездо…
# Цепочка gestures → gest3 → gest4 → gest5 → gest6; рисуются только новые:
#   cd tools/art3d && python3 gest6.py ../../words/img/fam/g noplates [часть/из]   → g/<жест>.webp
#   python3 intro6.py ../../words/img/fam/i [часть/из]                            → i/<жест>.webp, _t.webp
#   python3 gest6.py x still                                                       → /tmp/g6_<жест>.png
#   python3 gest6.py x icons                                                       → /tmp/g6_icons.png (все значки без 3D, быстро)
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
import gest5
import gestures as g
from gestures import W, thumb_up

FL = g.FL
_G, _icon2 = g.G, g.icon2
RED, GREEN, BLUE, AMBER, INKC = (229, 57, 53), (67, 160, 71), (30, 136, 229), (245, 166, 35), (58, 42, 32)
WHITE, GREYC, LEMON, CORAL, LGREEN, NAVY = (255, 255, 255), (170, 160, 150), (255, 236, 130), (240, 128, 110), (156, 204, 101), (38, 55, 90)
SKIN, CHEEK, WOOD, PINK = (251, 233, 215), (242, 155, 176), (150, 100, 58), (244, 143, 177)
HBROWN, DORANGE, BLACK, LGREY, AMBERH = (93, 58, 26), (230, 81, 0), (31, 29, 26), (189, 182, 171), (245, 166, 35)
ORANGE, YELLOW, LILAC, CHERRY, TEAL, PURPLE, SKY = (251, 140, 0), (253, 216, 53), (206, 147, 216), (173, 20, 87), (47, 143, 138), (155, 107, 208), (108, 180, 224)
FAM = ("igor", "lyuda", "nika", "danya", "irina", "vitya")
# портреты: (причёска, цвет волос, цвет одежды, борода, очки)
TOM = ("short", HBROWN, NAVY, HBROWN, True); JANA = ("long", DORANGE, GREEN, None, False); BEN = ("curly", BLACK, ORANGE, None, False)
LILLI = ("pig", AMBERH, YELLOW, None, False); GIS = ("bun", LGREY, LILAC, None, True); LISA = ("tail", HBROWN, CHERRY, None, False)
MANX = ("short", BLACK, TEAL, None, False); WOMX = ("long", HBROWN, CORAL, None, False); BOY = ("short", AMBERH, SKY, None, False); GIRL = ("pig", HBROWN, PINK, None, False)
OPA = ("bald", LGREY, (109, 76, 65), LGREY, True); ONKEL = ("bald", HBROWN, (27, 94, 32), HBROWN, False)

NEW = ["fam", "parents", "dad", "mom", "bro", "sis", "sibs", "kid", "son", "daughter", "man", "woman", "rings", "single", "wedding", "husband", "wife",
       "couple", "job", "study", "livewith", "famstat", "divorce", "younger", "older", "only1", "chores", "grandkid", "cousin", "getalong", "uncle", "twins",
       "engaged", "retired", "apart", "halfsib", "care", "raise", "nokids", "stork", "inlaws", "nephew", "movein", "solo", "widow", "step", "patchwork",
       "foster", "custody", "alike", "quarrel", "relatives", "chick", "godchild", "asksibs", "askkids"]
WHO6 = {n: FAM[k % 6] for k, n in enumerate(NEW)}
WHO6.update(dad="igor", mom="lyuda", bro="danya", sis="nika", man="vitya", woman="irina", kid="nika", divorce="vitya", care="lyuda", getalong="danya",
            asksibs="nika", askkids="irina", quarrel="vitya", retired="lyuda", job="igor", study="danya")


def G(name, t):
    if name not in WHO6: return gest5.G(name, t)
    w = W(t); w2 = 0.5 - 0.5*math.cos(2*math.pi*t); one = lambda **kw: [dict(**kw)]; who = WHO6[name]
    talk = dict(pose=("down", (0.5 + 0.08*w, 1.05, 0.25)), face="big" if int(t*8) % 2 else "smile", eyes="happy")
    if name in ("getalong", "rings", "engaged"):
        return one(who=who, kw=dict(pose=("down", (0.45, 1.05 + 0.04*w, 0.35)), face="big", eyes="happy"), extra=[("r", thumb_up)]), ["f:" + name]
    if name in ("divorce", "quarrel", "nokids", "widow", "single"):
        return one(who=who, kw=dict(pose=((0.2, 0.95, 0.3), (0.2, 0.9, 0.28)), face="line", eyes="side", head=(0.02*w, 0))), ["f:" + name]
    if name in ("care", "raise", "fam", "relatives", "familie"):
        return one(who=who, kw=dict(pose=((0.12, 1.0, 0.33), (0.12, 1.0, 0.33)), face="big", eyes="happy", head=(0.02*w, 0))), ["f:" + name]
    if name in ("asksibs", "askkids"):
        return one(who=who, kw=dict(pose=((0.55, 0.95 + 0.05*w2, 0.2),)*2, eyes="open", head=(0.03*w, 0))), ["f:" + name]
    if name in ("younger", "older", "alike", "twins"):
        return one(who=who, kw=dict(pose=("down", (0.45, 1.0 + 0.2*w2, 0.3)), eyes="open")), ["f:" + name]
    return one(who=who, kw=talk), ["f:" + name]


def icon2(d, kind, k, t):
    if not kind.startswith("f:"): return gest5.icon2(d, kind, k, t)
    name = kind[2:]; S = lambda v: v*k; lw = lambda v: max(1, int(S(v))); pul = 1 + 0.06*math.sin(t*6.28)
    def say(txt, col, size=40, x=289, y=81):
        f = ImageFont.truetype(FL, int(S(size))); bb = d.textbbox((0, 0), txt, font=f)
        d.text((S(x) - (bb[2] - bb[0])/2 - bb[0], S(y) - (bb[3] - bb[1])/2 - bb[1]), txt, font=f, fill=col)
    def card(x0=226, y0=30, x1=352, y1=132): d.rounded_rectangle((S(x0), S(y0), S(x1), S(y1)), radius=S(14), fill=WHITE, outline=INKC, width=lw(4))
    def hd(x, y, r, p, face="smile", body=True):
        ht, hc, bc, beard, gl = p
        if body: d.chord((S(x - r*1.45), S(y + r*.8), S(x + r*1.45), S(y + r*3.6)), 180, 360, fill=bc, outline=INKC, width=lw(2.4))
        if ht == "long": d.rectangle((S(x - r - 3), S(y - 2), S(x + r + 3), S(y + r*1.3)), fill=hc)
        if ht == "pig":
            for sx in (-1, 1): d.ellipse((S(x + sx*(r + 4) - 5), S(y - 3), S(x + sx*(r + 4) + 5), S(y + 7)), fill=hc, outline=INKC, width=lw(1.6))
        if ht == "tail": d.line((S(x + r - 2), S(y - r*.4), S(x + r + 8), S(y + r*.8)), fill=hc, width=lw(6))
        d.ellipse((S(x - r), S(y - r), S(x + r), S(y + r)), fill=SKIN, outline=INKC, width=lw(2.4))
        if ht in ("short", "long", "pig", "bun", "tail"):
            d.chord((S(x - r - 1), S(y - r - 2), S(x + r + 1), S(y + r*.5)), 180, 360, fill=hc)
            if ht == "bun": d.ellipse((S(x - 5), S(y - r - 9), S(x + 5), S(y - r + 1)), fill=hc, outline=INKC, width=lw(1.6))
        elif ht == "curly":
            for a in range(190, 355, 24):
                aa = math.radians(a); cx, cy = x + math.cos(aa)*r*.95, y + math.sin(aa)*r*.95; d.ellipse((S(cx - 4.5), S(cy - 4.5), S(cx + 4.5), S(cy + 4.5)), fill=hc)
        elif ht == "bald":
            for sx in (-1, 1): d.arc((S(x + sx*r - 4), S(y - 4), S(x + sx*r + 4), S(y + 8)), 0, 360, fill=hc, width=lw(3))
        if beard: d.arc((S(x - r + 2), S(y - r*.2), S(x + r - 2), S(y + r + 6)), 20, 160, fill=beard, width=lw(4))
        e = r*.36
        for sx in (-1, 1):
            d.ellipse((S(x + sx*e - 1.8), S(y - 2.8), S(x + sx*e + 1.8), S(y + .8)), fill=INKC)
            d.ellipse((S(x + sx*r*.62 - 2.2), S(y + r*.25 - 2), S(x + sx*r*.62 + 2.2), S(y + r*.25 + 2)), fill=CHEEK)
            if gl: d.ellipse((S(x + sx*e - 3.6), S(y - 4.6), S(x + sx*e + 3.6), S(y + 2.6)), outline=INKC, width=lw(1.2))
        if face == "sad": d.arc((S(x - r*.35), S(y + r*.3), S(x + r*.35), S(y + r*.75)), 200, 340, fill=INKC, width=lw(1.8))
        elif face == "line": d.line((S(x - r*.3), S(y + r*.45), S(x + r*.3), S(y + r*.45)), fill=INKC, width=lw(1.8))
        else: d.arc((S(x - r*.38), S(y + r*.05), S(x + r*.38), S(y + r*.6)), 20, 160, fill=INKC, width=lw(1.8))
    def heart(x, y, s=1.0, c=RED):
        s *= pul; d.ellipse((S(x - 9*s), S(y - 8*s), S(x + 1*s), S(y + 2*s)), fill=c); d.ellipse((S(x - 1*s), S(y - 8*s), S(x + 9*s), S(y + 2*s)), fill=c)
        d.polygon([(S(x - 9*s), S(y - 2*s)), (S(x + 9*s), S(y - 2*s)), (S(x), S(y + 10*s))], fill=c)
    def ring(x, y, r=11, c=AMBER):
        d.ellipse((S(x - r), S(y - r), S(x + r), S(y + r)), outline=c, width=lw(4)); d.ellipse((S(x - 4), S(y - r - 7), S(x + 4), S(y - r + 1)), fill=(179, 229, 252), outline=INKC, width=lw(1.4))
    def arrdn(x, y, c=RED):
        yy = y + 4*math.sin(t*12.6); d.line((S(x), S(yy - 16), S(x), S(yy - 4)), fill=c, width=lw(4)); d.polygon([(S(x - 7), S(yy - 6)), (S(x + 7), S(yy - 6)), (S(x), S(yy + 4))], fill=c)
    def arr(x0, y0, x1, y1, c, wd=4):
        d.line((S(x0), S(y0), S(x1), S(y1)), fill=c, width=lw(wd)); a = math.atan2(y1 - y0, x1 - x0)
        d.polygon([(S(x1), S(y1)), (S(x1 - 11*math.cos(a - 0.5)), S(y1 - 11*math.sin(a - 0.5))), (S(x1 - 11*math.cos(a + 0.5)), S(y1 - 11*math.sin(a + 0.5)))], fill=c)
    def xm(x, y, r=12): d.line((S(x - r), S(y - r), S(x + r), S(y + r)), fill=RED, width=lw(5)); d.line((S(x + r), S(y - r), S(x - r), S(y + r)), fill=RED, width=lw(5))
    def roof(x0, x1, y, h=26, c=RED): d.line((S(x0), S(y), S((x0 + x1)/2), S(y - h), S(x1), S(y)), fill=c, width=lw(6), joint="curve")
    def house(x, y, w=44, h=34, wall=(224, 168, 58), rf=RED):
        d.rectangle((S(x), S(y - h), S(x + w), S(y)), fill=wall, outline=INKC, width=lw(3))
        d.polygon([(S(x - 5), S(y - h)), (S(x + w/2), S(y - h - 22)), (S(x + w + 5), S(y - h))], fill=rf, outline=INKC)
        d.rectangle((S(x + w/2 - 6), S(y - 16), S(x + w/2 + 6), S(y)), fill=WOOD, outline=INKC, width=lw(2))
    def brace(x0, x1, y):
        d.line((S(x0), S(y + 6), S(x0), S(y), S(x1), S(y), S(x1), S(y + 6)), fill=RED, width=lw(3)); d.line((S((x0 + x1)/2), S(y), S((x0 + x1)/2), S(y - 6)), fill=RED, width=lw(3))
    def eq(x, y): d.line((S(x - 9), S(y - 5), S(x + 9), S(y - 5)), fill=RED, width=lw(4)); d.line((S(x - 9), S(y + 5), S(x + 9), S(y + 5)), fill=RED, width=lw(4))
    def star(x, y, r=8, c=AMBER):
        pts = [(S(x + math.cos(math.radians(-90 + i*36))*(r if i % 2 == 0 else r*.45)), S(y + math.sin(math.radians(-90 + i*36))*(r if i % 2 == 0 else r*.45))) for i in range(10)]
        d.polygon(pts, fill=c)
    def kidbody(x, y, s=1, c=SKY):
        d.ellipse((S(x - 6*s), S(y - 6*s), S(x + 6*s), S(y + 6*s)), fill=SKIN, outline=INKC, width=lw(2)); d.polygon([(S(x), S(y + 6*s)), (S(x - 8*s), S(y + 24*s)), (S(x + 8*s), S(y + 24*s))], fill=c, outline=INKC)
    def doc(x, y, w=54, h=70, rows=4, boxes=True):
        d.rectangle((S(x), S(y), S(x + w), S(y + h)), fill=WHITE, outline=INKC, width=lw(3))
        for i in range(rows):
            yy = y + 12 + i*(h - 16)/rows
            if boxes: d.rectangle((S(x + 6), S(yy - 4), S(x + 13), S(yy + 3)), outline=INKC, width=lw(1.6))
            d.line((S(x + (18 if boxes else 6)), S(yy), S(x + w - 6), S(yy)), fill=GREYC, width=lw(2))
    def tick(x, y): d.line((S(x - 4), S(y), S(x - 1), S(y + 4), S(x + 6), S(y - 6)), fill=GREEN, width=lw(3))
    def bolt(x, y): d.polygon([(S(x), S(y)), (S(x - 9), S(y + 16)), (S(x - 2), S(y + 16)), (S(x - 7), S(y + 32)), (S(x + 8), S(y + 12)), (S(x + 1), S(y + 12)), (S(x + 6), S(y))], fill=AMBER, outline=INKC)
    def candle(x, y, h=30):
        d.rectangle((S(x - 5), S(y - h), S(x + 5), S(y)), fill=WHITE, outline=INKC, width=lw(2))
        f = 1 + 0.15*math.sin(t*25); d.ellipse((S(x - 4*f), S(y - h - 14*f), S(x + 4*f), S(y - h - 2)), fill=AMBER)
    def chick(x, y, r=10, c=YELLOW):
        d.ellipse((S(x - r), S(y - r), S(x + r), S(y + r)), fill=c, outline=INKC, width=lw(2))
        for sx in (-1, 1): d.ellipse((S(x + sx*r*.35 - 1.6), S(y - r*.35 - 1.6), S(x + sx*r*.35 + 1.6), S(y - r*.35 + 1.6)), fill=INKC)
        d.polygon([(S(x - 4), S(y + 1)), (S(x + 4), S(y + 1)), (S(x), S(y + 7))], fill=ORANGE)
    def broom(x, y):
        d.line((S(x), S(y), S(x + 24), S(y - 60)), fill=WOOD, width=lw(4)); d.polygon([(S(x - 10), S(y + 12)), (S(x - 4), S(y - 4)), (S(x + 6), S(y)), (S(x + 4), S(y + 14))], fill=AMBER, outline=INKC)
    def box(x, y, w=30, h=24): d.rectangle((S(x), S(y - h), S(x + w), S(y)), fill=(200, 162, 122), outline=INKC, width=lw(2.4)); d.line((S(x), S(y - h + 7), S(x + w), S(y - h + 7)), fill=WOOD, width=lw(2))
    def wheel(x, y, r=26):
        d.ellipse((S(x - r), S(y - r), S(x + r), S(y + r)), outline=RED, width=lw(3))
        for i in range(8):
            a = math.radians(i*45 + t*90); d.line((S(x), S(y), S(x + math.cos(a)*r), S(y + math.sin(a)*r)), fill=GREYC, width=lw(1.6))
            cx, cy = x + math.cos(a)*r, y + math.sin(a)*r; d.rectangle((S(cx - 3), S(cy - 3), S(cx + 3), S(cy + 3)), fill=(BLUE, GREEN, AMBER, RED)[i % 4])
    def umbrella(x, y, r=40):
        d.pieslice((S(x - r), S(y - r*.8), S(x + r), S(y + r*.8)), 180, 360, fill=RED, outline=INKC, width=lw(2.4)); d.line((S(x), S(y), S(x), S(y + 34)), fill=INKC, width=lw(3))
    def drops(pts):
        for x, y in pts:
            yy = y + (t*40) % 14; d.line((S(x), S(yy), S(x - 2), S(yy + 7)), fill=BLUE, width=lw(2.4))
    def cardq(x=338, y=52): say("?", RED, 46, x, y)
    card()
    if name == "fam":
        roof(236, 344, 70, 30); [hd(x, 86, r, p) for x, r, p in ((252, 11, TOM), (278, 11, JANA), (304, 10, BEN), (328, 9, LILLI))]; heart(290, 50, .8); return
    if name == "parents":
        hd(262, 66, 13, TOM); hd(318, 66, 13, JANA); heart(290, 58, .9); hd(290, 102, 8, LILLI); return
    if name in ("dad", "mom"):
        hd(268, 72, 17, TOM if name == "dad" else JANA); hd(324, 98, 9, LILLI); arrdn(268, 44); heart(324, 64, .6); return
    if name in ("bro", "sis"):
        a, b = (BEN, LILLI) if name == "bro" else (LILLI, BEN)
        hd(268, 80, 15 if name == "bro" else 12, a); hd(322, 86, 12 if name == "bro" else 15, b); arrdn(268, 56 if name == "bro" else 62); return
    if name == "sibs":
        hd(266, 84, 14, BEN); hd(316, 88, 12, LILLI); brace(260, 322, 52); return
    if name == "kid":
        hd(282, 86, 15, LILLI); d.line((S(298), S(96), S(326), S(56)), fill=INKC, width=lw(1.6)); d.ellipse((S(316), S(36), S(338), S(60)), fill=RED, outline=INKC, width=lw(2)); return
    if name in ("son", "daughter"):
        hd(254, 56, 10, JANA); hd(326, 56, 10, TOM); hd(290, 94, 13, BEN if name == "son" else LILLI); arrdn(290, 70); return
    if name in ("man", "woman"):
        hd(290, 70, 22, TOM if name == "man" else JANA); return
    if name == "rings":
        r = 16; d.ellipse((S(272 - r), S(82 - r), S(272 + r), S(82 + r)), outline=AMBER, width=lw(6)); d.ellipse((S(300 - r), S(82 - r), S(300 + r), S(82 + r)), outline=(224, 168, 58), width=lw(6)); star(326, 52, 7*pul); return
    if name == "single":
        hd(262, 72, 15, LISA); ring(320, 84, 13); xm(320, 82, 16); return
    if name == "wedding":
        hd(262, 74, 14, ("short", HBROWN, BLACK, None, False)); d.polygon([(S(318), S(52)), (S(336), S(62)), (S(342), S(116)), (S(330), S(96))], fill=(250, 250, 250), outline=GREYC)
        hd(318, 74, 14, ("bun", HBROWN, (250, 250, 250), None, False)); heart(290, 46, .7)
        for i, (x, y) in enumerate(((240, 40), (342, 40), (250, 120), (334, 124))): d.ellipse((S(x - 3), S(y - 3 + 6*((t*3 + i/4) % 1)), S(x + 3), S(y + 3 + 6*((t*3 + i/4) % 1))), fill=(PINK, SKY, AMBER, LGREEN)[i])
        return
    if name in ("husband", "wife"):
        a, b = (TOM, JANA) if name == "husband" else (JANA, TOM)
        hd(268, 74, 17, a); hd(326, 92, 10, b); ring(306, 56, 8); arrdn(268, 48); return
    if name == "couple":
        hd(264, 76, 14, LISA); hd(316, 76, 14, ("short", BLACK, NAVY, None, False)); heart(290, 46, .9); return
    if name == "job":
        x, y = 290, 88; d.rectangle((S(x - 34), S(y - 22), S(x + 34), S(y + 24)), fill=(109, 76, 65), outline=INKC, width=lw(3))
        d.rectangle((S(x - 12), S(y - 32), S(x + 12), S(y - 22)), outline=INKC, width=lw(3)); d.line((S(x - 34), S(y), S(x + 34), S(y)), fill=INKC, width=lw(2))
        d.rectangle((S(x - 5), S(y - 4), S(x + 5), S(y + 4)), fill=AMBER); return
    if name == "study":
        x, y = 290, 60; d.polygon([(S(x - 34), S(y)), (S(x), S(y - 14)), (S(x + 34), S(y)), (S(x), S(y + 14))], fill=NAVY, outline=INKC)
        d.rectangle((S(x - 16), S(y + 4), S(x + 16), S(y + 18)), fill=NAVY); d.line((S(x + 24), S(y + 4), S(x + 24), S(y + 26)), fill=AMBER, width=lw(3))
        d.rectangle((S(258), S(96), S(322), S(118)), fill=RED, outline=INKC, width=lw(2.4)); d.line((S(290), S(96), S(290), S(118)), fill=INKC, width=lw(2)); return
    if name == "livewith":
        roof(236, 344, 66, 30); d.line((S(244), S(64), S(244), S(124), S(336), S(124), S(336), S(64)), fill=WOOD, width=lw(4))
        hd(266, 86, 11, TOM); hd(292, 86, 11, JANA); hd(318, 90, 10, BEN); arrdn(318, 66); return
    if name == "famstat":
        doc(246, 40, 64, 84); [tick(258, 52 + i*17) for i in range(2)]; d.ellipse((S(250), S(70), S(266), S(86)), outline=RED, width=lw(3)); ring(330, 88, 10); return
    if name == "divorce":
        o = 6*min(1, t*2); heart(282 - o, 80, 1.8, RED); heart(298 + o, 80, 1.8, CORAL)
        d.line((S(290), S(62), S(284), S(74), S(294), S(84), S(286), S(96), S(290), S(102)), fill=WHITE, width=lw(4)); return
    if name in ("younger", "older"):
        hd(262, 64, 15, BEN); hd(318, 92, 10, LILLI)
        if name == "older": arrdn(262, 40, GREEN); d.line((S(240), S(110), S(240), S(66)), fill=GREEN, width=lw(4)); d.polygon([(S(233), S(70)), (S(247), S(70)), (S(240), S(58))], fill=GREEN)
        else: arrdn(318, 74, GREEN); d.line((S(342), S(70), S(342), S(112)), fill=GREEN, width=lw(4)); d.polygon([(S(335), S(108)), (S(349), S(108)), (S(342), S(120))], fill=GREEN)
        return
    if name == "only1":
        hd(252, 64, 11, WOMX); hd(328, 64, 11, MANX); hd(290, 94, 11, ("long", BLACK, TEAL, None, False)); star(290, 62, 10*pul); return
    if name == "chores":
        broom(256, 116); d.polygon([(S(286), S(92)), (S(318), S(92)), (S(314), S(122)), (S(290), S(122))], fill=BLUE, outline=INKC); d.arc((S(286), S(78), S(318), S(106)), 180, 360, fill=INKC, width=lw(2))
        for i in range(3): d.ellipse((S(318), S(62 - i*7), S(346), S(72 - i*7)), fill=WHITE, outline=INKC, width=lw(2))
        return
    if name == "grandkid":
        hd(266, 70, 16, GIS); hd(322, 88, 11, LILLI); heart(296, 50, .7); return
    if name == "cousin":
        wheel(318, 72, 26); hd(262, 84, 14, ("spiky" if False else "short", AMBERH, PURPLE, None, False)); return
    if name == "getalong":
        hd(262, 80, 13, BEN); hd(318, 84, 11, LILLI); f = 1 + 0.4*abs(math.sin(t*6.28)); star(290, 50, 9*f); return
    if name == "uncle":
        hd(266, 70, 17, ONKEL); hd(324, 92, 9, LILLI); arrdn(266, 42); return
    if name == "twins":
        hd(262, 76, 15, BOY); hd(318, 76, 15, BOY); eq(290, 74); return
    if name == "engaged":
        x, y = 290, 100; d.rectangle((S(x - 24), S(y - 18), S(x + 24), S(y + 4)), fill=CHERRY, outline=INKC, width=lw(2.4))
        a = min(1, t*2); d.polygon([(S(x - 24), S(y - 18)), (S(x - 20), S(y - 18 - 26*a)), (S(x + 20), S(y - 18 - 26*a)), (S(x + 24), S(y - 18))], fill=CHERRY, outline=INKC)
        ring(x, y - 26, 10); heart(330, 44, .6); heart(250, 44, .6); return
    if name == "retired":
        hd(266, 76, 16, GIS, face="smile"); x, y = 326, 54; d.ellipse((S(x - 12), S(y - 12), S(x + 12), S(y + 12)), fill=YELLOW, outline=ORANGE, width=lw(2))
        d.ellipse((S(312), S(98), S(334), S(120)), fill=CORAL, outline=INKC, width=lw(2)); d.line((S(306), S(92), S(330), S(110)), fill=GREYC, width=lw(2)); return
    if name == "apart":
        house(234, 120, 36, 28); house(308, 120, 36, 28, (108, 180, 224), NAVY); kidbody(290, 80, .9, (38, 166, 154))
        o = 6*math.sin(t*6.28); arr(280 + o, 106, 268, 106, GREYC, 3); arr(300 + o, 106, 312, 106, GREYC, 3); return
    if name == "halfsib":
        hd(290, 46, 9, ("long", BLACK, TEAL, None, False)); hd(248, 46, 9, MANX); hd(332, 46, 9, BOY)
        d.line((S(256), S(66), S(256), S(76), S(284), S(76), S(284), S(66)), fill=INKC, width=lw(2)); d.line((S(296), S(66), S(296), S(76), S(324), S(76), S(324), S(66)), fill=INKC, width=lw(2))
        d.line((S(270), S(76), S(270), S(88)), fill=INKC, width=lw(2)); d.line((S(310), S(76), S(310), S(88)), fill=INKC, width=lw(2))
        hd(270, 100, 8, ("long", BLACK, TEAL, None, False)); hd(310, 102, 7, GIRL); return
    if name == "care":
        umbrella(290, 74, 44); hd(290, 104, 11, LILLI, body=False); drops(((240, 38), (338, 40), (250, 60), (332, 66))); return
    if name == "raise":
        for x, r, y in ((252, 7, 110), (282, 9, 100), (318, 12, 88)): hd(x, y, r, BOY)
        arr(250, 70, 330, 46, GREEN, 3); return
    if name == "nokids":
        hd(256, 70, 12, LISA); hd(324, 70, 12, ("short", BLACK, NAVY, None, False))
        d.ellipse((S(281), S(86), S(299), S(104)), outline=GREYC, width=lw(2)); xm(290, 98, 13); return
    if name == "stork":
        x, y = 280 + 10*math.sin(t*6.28), 62
        d.ellipse((S(x - 28), S(y - 10), S(x + 20), S(y + 10)), fill=WHITE, outline=INKC, width=lw(2)); d.ellipse((S(x + 22), S(y - 26), S(x + 34), S(y - 14)), fill=WHITE, outline=INKC, width=lw(2))
        d.line((S(x + 16), S(y - 6), S(x + 26), S(y - 18)), fill=INKC, width=lw(3)); d.line((S(x + 34), S(y - 20), S(x + 50), S(y - 16)), fill=ORANGE, width=lw(4))
        d.polygon([(S(x - 10), S(y - 6)), (S(x - 30), S(y - 28)), (S(x + 6), S(y - 8))], fill=GREYC, outline=INKC)
        d.line((S(x - 6), S(y + 8), S(x - 6), S(y + 30)), fill=INKC, width=lw(1.6)); d.ellipse((S(x - 18), S(y + 28), S(x + 6), S(y + 52)), fill=(179, 229, 252), outline=INKC, width=lw(2))
        d.ellipse((S(x - 12), S(y + 31), S(x - 2), S(y + 41)), fill=SKIN, outline=INKC, width=lw(1.4)); return
    if name == "inlaws":
        hd(262, 62, 12, OPA); hd(296, 62, 12, GIS); brace(250, 308, 40); hd(330, 96, 12, JANA); ring(300, 104, 8); return
    if name == "nephew":
        hd(262, 70, 16, LISA); hd(312, 94, 10, BEN); hd(336, 98, 8, LILLI); heart(312, 60, .6); return
    if name == "movein":
        roof(236, 344, 64, 28); box(254, 120, 32, 26); box(292, 120, 32, 26); box(272, 94, 30, 24); heart(290, 52, .6); return
    if name == "solo":
        hd(266, 70, 16, ("long", BLACK, TEAL, None, False)); hd(322, 92, 10, ("long", BLACK, (38, 166, 154), None, False)); star(320, 52, 8*pul); return
    if name == "widow":
        d.rectangle((S(240), S(40), S(302), S(110)), fill=(232, 225, 212), outline=(62, 39, 35), width=lw(4)); hd(271, 68, 15, OPA)
        d.polygon([(S(282), S(40)), (S(302), S(40)), (S(302), S(60))], fill=BLACK); candle(330, 122, 34); return
    if name == "step":
        hd(256, 70, 12, WOMX); hd(284, 92, 9, GIRL); say("+", RED, 34, 306, 76); hd(330, 70, 14, ("short", (192, 96, 42), AMBER, None, False)); arrdn(330, 44); return
    if name == "patchwork":
        cols = (CORAL, SKY, LGREEN, LEMON, LILAC, (215, 168, 110))
        for r in range(2):
            for c in range(4): d.rectangle((S(240 + c*28), S(40 + r*26), S(268 + c*28), S(66 + r*26)), fill=cols[(c + r*3) % 6], outline=INKC, width=lw(1.4))
        for i, (x, p) in enumerate(((256, BOY), (284, GIRL), (312, BEN), (338, LILLI))): hd(x, 104 - 3*math.sin(t*6.28 + i), 8, p, body=False)
        return
    if name == "foster":
        house(298, 120, 44, 34); kidbody(262, 86, 1); d.rectangle((S(270), S(102), S(286), S(116)), fill=ORANGE, outline=INKC, width=lw(2)); heart(262, 52, .7); return
    if name == "custody":
        doc(240, 38, 60, 70, rows=3, boxes=False); d.ellipse((S(284), S(84), S(302), S(102)), fill=RED, outline=INKC, width=lw(2)); kidbody(328, 76, 1.1, (38, 166, 154)); return
    if name == "alike":
        p = ("long", DORANGE, GREEN, None, False); hd(262, 76, 15, p); hd(318, 76, 15, ("long", DORANGE, CHERRY, None, False)); eq(290, 74); return
    if name == "quarrel":
        hd(258, 88, 13, ONKEL, face="sad"); hd(322, 88, 13, OPA, face="sad"); bolt(290, 40 + 3*math.sin(t*12)); return
    if name == "relatives":
        x = 290; [d.polygon([(S(x - w), S(y)), (S(x), S(y - 26)), (S(x + w), S(y))], fill=(27, 94, 32), outline=INKC) for w, y in ((26, 118), (20, 98), (14, 78))]
        star(x, 48, 8*pul, YELLOW)
        for xx, yy, p in ((244, 84, GIS), (246, 112, BEN), (336, 84, ONKEL), (334, 112, LILLI)): hd(xx, yy, 8, p, body=False)
        return
    if name == "chick":
        d.chord((S(244), S(86), S(336), S(130)), 0, 180, fill=WOOD, outline=INKC, width=lw(2.4)); chick(266, 92, 12); chick(292, 90, 12); chick(318, 98, 8 + abs(math.sin(t*6.28))); heart(318, 76, .5); return
    if name == "godchild":
        x, y = 278, 84; d.ellipse((S(x - 20), S(y - 14), S(x + 20), S(y + 24)), fill=WHITE, outline=INKC, width=lw(2)); d.ellipse((S(x - 9), S(y - 14), S(x + 9), S(y + 4)), fill=SKIN, outline=INKC, width=lw(1.6))
        candle(326, 122, 44); star(250, 46, 6); return
    if name == "asksibs":
        hd(262, 84, 12, BEN); hd(296, 88, 10, LILLI); cardq(334, 70); return
    if name == "askkids":
        hd(270, 86, 13, BOY); cardq(324, 70); return
    hd(290, 80, 18, MANX)


g.G, g.icon2 = G, icon2

if __name__ == "__main__":
    out_root = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else ""
    if mode == "icons":                                  # все значки на одном листе (без 3D)
        k = 1.0; cols = 8; rows = (len(NEW) + cols - 1)//cols; sheet = Image.new("RGB", (int(140*cols), int(120*rows)), (240, 236, 228))
        for i, n in enumerate(NEW):
            im = Image.new("RGB", (360, 360), (240, 236, 228)); d = ImageDraw.Draw(im); icon2(d, "f:" + n, k, 0.3)
            im = im.crop((216, 20, 362, 142)).resize((140, 116)); ImageDraw.Draw(im).text((4, 104), n, fill=(0, 0, 0)); sheet.paste(im, ((i % cols)*140, (i//cols)*120))
        sheet.save("/tmp/g6_icons.png"); print("/tmp/g6_icons.png"); sys.exit()
    if mode == "still":
        for n in NEW: g.frame(n, "ru", 5, 240).save(f"/tmp/g6_{n}.png")
        sys.exit()
    import toys; toys.PLATES = False; os.makedirs(out_root, exist_ok=True)
    part, parts = (int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "1/1").split("/"))
    for k, n in enumerate(NEW):
        if k % parts == part - 1: g.clip(n, "ru", os.path.join(out_root, f"{n}.webp")); print("g", n, flush=True)
    print("ok")
