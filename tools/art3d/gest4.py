# Жесты темы 4 (Zahlen, Alter & Preise bis 100): деньги, цены, счёт, возраст, «дорого/дёшево», торг, округление.
# Дописываются к общим жестам (gestures.py) и жестам темы 3 (gest3.py), рисуются только новые:
#   cd tools/art3d && python3 gest4.py ../../words/img/fam            → <ru|uk>/g_<жест>.webp
#   python3 gest4.py ../../words/img/fam/g noplates                   → g/<жест>.webp (без табличек, одни на оба языка)
#   python3 gest4.py x still                                          → /tmp/g4_<жест>.png (проверить кадр)
import math, os, sys
from PIL import ImageFont
import gest3
import gestures as g
from gestures import W, thumb_up, fingers, finger_fwd

FL = g.FL
_G, _icon2 = g.G, g.icon2
RED, GREEN, BLUE, AMBER, INKC = (229, 57, 53), (67, 160, 71), (30, 136, 229), (245, 166, 35), (58, 42, 32)
# карточка с надписью (появляется по буквам): текст, цвет, кто показывает
GLYPH = {"m_eur": ("€", AMBER, "igor"), "m_ct": ("ct", (192, 96, 42), "lyuda"), "m_pct": ("-%", RED, "nika"), "m_zero": ("0 €", GREEN, "danya"),
         "m_plus": ("+ =", BLUE, "irina"), "m_half": ("½", (251, 140, 0), "vitya"), "m_third": ("1/3", GREEN, "igor"), "m_x2": ("x2", RED, "danya"),
         "m_avg": ("Ø", BLUE, "lyuda"), "m_approx": ("~30", BLUE, "nika"), "m_18": ("18+", RED, "vitya"), "m_year": ("365", BLUE, "irina"),
         "m_count": ("1 2 3", BLUE, "danya"), "m_price": ("€?", RED, "nika"), "m_range": ("1-100", (251, 140, 0), "igor")}
CARD = {"expensive": ("€€€", RED), "cheap": ("1 €", GREEN)}
NEW = list(GLYPH) + ["expensive", "cheap", "many", "save", "haggle", "pay", "compare", "m_age", "rup", "rdown"]
WHO4 = dict({k: v[2] for k, v in GLYPH.items()}, expensive="vitya", cheap="nika", many="igor", save="lyuda", haggle="irina", pay="danya",
            compare="igor", m_age="lyuda", rup="vitya", rdown="nika")


def G(name, t):
    w = W(t); w2 = 0.5 - 0.5*math.cos(2*math.pi*t); one = lambda **kw: [dict(**kw)]
    talk = lambda who, **x: dict(who=who, kw=dict(dict(pose=("down", (0.5 + 0.08*w, 1.05, 0.25)), face="big" if int(t*8) % 2 else "smile", eyes="happy"), **x))
    if name in GLYPH:
        if name == "m_count": return one(who="danya", kw=dict(pose=("down", (0.45, 1.2 + 0.03*w, 0.35)), eyes="open"), extra=[("r", fingers)]), ["g:" + name]
        return one(**talk(GLYPH[name][2])), ["g:" + name]
    if name == "expensive": return one(who="vitya", kw=dict(pose=((0.14, 1.42, 0.3), (0.14, 1.42, 0.3)), face="o", eyes="open", head=(0.04*w, 0))), ["c:expensive"]
    if name == "cheap": return one(who="nika", kw=dict(pose=("down", (0.45, 1.05 + 0.04*w, 0.35)), face="big", eyes="happy"), extra=[("r", thumb_up)]), ["c:cheap"]
    if name == "many": return one(who="igor", kw=dict(pose=((0.78, 1.25 + 0.08*w, 0.1), (0.78, 1.25 + 0.08*w, 0.1)), face="big", eyes="happy")), ["coins"]
    if name == "save": return one(who="lyuda", kw=dict(pose=((0.2, 1.0, 0.4), (0.2, 1.0, 0.4)), face="smile", eyes="happy", head=(0, -0.02*w2))), ["piggy"]
    if name == "haggle": return one(**talk("irina", pose=("down", (0.25 + 0.15*w2, 1.1, 0.45)))), ["haggle"]
    if name == "pay": return one(who="danya", kw=dict(pose=("down", (0.25 + 0.2*w2, 1.0, 0.5)), eyes="happy")), ["pay"]
    if name == "compare": return one(who="igor", kw=dict(pose=((0.45, 1.05 + 0.12*w, 0.3), (0.45, 1.05 - 0.12*w, 0.3)), eyes="side", head=(0.03*w, 0))), ["scales"]
    if name == "m_age": return one(**talk("lyuda")), ["cake"]
    if name == "rup": return one(who="vitya", kw=dict(pose=("down", (0.45, 1.0 + 0.6*w2, 0.3)), eyes="open")), ["rup"]
    if name == "rdown": return one(who="nika", kw=dict(pose=("down", (0.45, 1.6 - 0.6*w2, 0.3)), eyes="open")), ["rdown"]
    return _G(name, t)


def icon2(d, kind, k, t):
    S = lambda v: v*k
    card = lambda: d.rounded_rectangle((S(232), S(36), S(350), S(126)), radius=S(14), fill=(255, 255, 255), outline=INKC, width=int(S(4)))
    def say(txt, col, size=58, y=82, x=291):
        f = ImageFont.truetype(FL, int(S(size))); bb = d.textbbox((0, 0), txt, font=f)
        d.text((S(x) - (bb[2] - bb[0])/2 - bb[0], S(y) - (bb[3] - bb[1])/2 - bb[1]), txt, font=f, fill=col)
    def coin(x, y, r=18, c=AMBER):
        d.ellipse((S(x - r), S(y - r), S(x + r), S(y + r)), fill=(200, 196, 188), outline=INKC, width=int(S(3)))
        d.ellipse((S(x - r*.6), S(y - r*.6), S(x + r*.6), S(y + r*.6)), fill=c)
    if kind.startswith("g:") and kind[2:] in GLYPH:
        txt, col, _ = GLYPH[kind[2:]]; card(); n = len(txt.replace(" ", "")); shown = max(1, min(n, int(t*n*1.4) + 1)); out, c = "", 0
        for ch in txt:
            if ch != " ": c += 1
            if c > shown: break
            out += ch
        say(out, col, (58 if len(txt) <= 3 else 44)*(1 + 0.06*math.sin(t*6.28))); return
    if kind.startswith("c:"):
        txt, col = CARD[kind[2:]]; card(); say(txt, col, 54*(1 + 0.08*math.sin(t*12.56))); return
    if kind == "coins":
        n = 1 + int(min(1, t*1.3)*9)
        pos = [(240, 118), (272, 118), (304, 118), (336, 118), (256, 92), (288, 92), (320, 92), (272, 66), (304, 66), (288, 40)]
        for x, y in pos[:n]: coin(x, y, 16)
        return
    if kind == "piggy":
        d.ellipse((S(234), S(70), S(330), S(140)), fill=(244, 143, 177), outline=INKC, width=int(S(4)))
        d.ellipse((S(316), S(92), S(342), S(116)), fill=(244, 143, 177), outline=INKC, width=int(S(3)))
        d.line((S(272), S(74), S(294), S(74)), fill=INKC, width=int(S(5)))
        d.ellipse((S(290), S(90), S(298), S(98)), fill=INKC)
        y = 10 + 60*min(1, (t % 0.5)*2.4)
        if y < 70: coin(283, y, 15)
        return
    if kind == "haggle":
        card()
        if t < 0.5: say("10", RED, 60)
        else:
            say("10", (190, 180, 170), 40, 62, 262); d.line((S(244), S(72), S(282), S(52)), fill=RED, width=int(S(5)))
            say("8", GREEN, 64, 92, 316)
        return
    if kind == "pay":
        x = 240 + 100*min(1, t*1.4); coin(x, 80, 20)
        d.line((S(236), S(120), S(346), S(120)), fill=(190, 180, 170), width=int(S(3)))
        return
    if kind == "scales":
        a = 0.25*math.sin(t*6.28); cx, cy = 294, 56
        dx, dy = 36*math.cos(a), 36*math.sin(a)
        d.line((S(cx), S(cy), S(cx), S(132)), fill=INKC, width=int(S(5))); d.line((S(cx - 22), S(132), S(cx + 22), S(132)), fill=INKC, width=int(S(5)))
        d.line((S(cx - dx), S(cy - dy), S(cx + dx), S(cy + dy)), fill=INKC, width=int(S(5)))
        for sx, col in ((-1, RED), (1, GREEN)):
            px, py = cx + sx*dx, cy + sx*dy
            d.line((S(px), S(py), S(px), S(py + 24)), fill=(150, 140, 130), width=int(S(2)))
            d.pieslice((S(px - 20), S(py + 10), S(px + 20), S(py + 36)), 0, 180, fill=col, outline=INKC, width=int(S(3)))
        return
    if kind == "cake":
        d.rounded_rectangle((S(246), S(84), S(338), S(130)), radius=S(8), fill=(244, 143, 177), outline=INKC, width=int(S(4)))
        for i in range(3):
            x = 266 + i*26
            d.rectangle((S(x - 4), S(56), S(x + 4), S(84)), fill=(108, 180, 224), outline=INKC, width=int(S(2)))
            fl = 1 + 0.25*math.sin(t*25 + i*2)
            d.ellipse((S(x - 6), S(56 - 18*fl), S(x + 6), S(56)), fill=(251, 140, 0))
        return
    if kind in ("rup", "rdown"):
        card(); up = kind == "rup"
        if t < 0.45: say("9,6" if up else "5,4", BLUE, 50)
        else:
            say("10" if up else "5", GREEN if up else (251, 140, 0), 60, 82, 270)
            x = 326; y0, y1 = (112, 52) if up else (52, 112)
            d.line((S(x), S(y0), S(x), S(y1)), fill=INKC, width=int(S(6)))
            sgn = -1 if up else 1
            d.polygon([(S(x - 12), S(y1 - sgn*14)), (S(x + 12), S(y1 - sgn*14)), (S(x), S(y1 + sgn*4))], fill=INKC)
        return
    return _icon2(d, kind, k, t)


g.G, g.icon2 = G, icon2

if __name__ == "__main__":
    out_root = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else ""
    if mode == "still":
        for n in NEW: g.frame(n, "ru", 8, 240).save(f"/tmp/g4_{n}.png")
        sys.exit()
    if mode == "noplates":
        import toys; toys.PLATES = False; os.makedirs(out_root, exist_ok=True)
        part, parts = (int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "1/1").split("/"))
        for k, n in enumerate(NEW):
            if k % parts == part - 1: g.clip(n, "ru", os.path.join(out_root, f"{n}.webp")); print("g", n, flush=True)
        print("ok"); sys.exit()
    part, parts = (int(x) for x in (mode or "1/1").split("/"))
    for lang in ("ru", "uk"):
        for k, n in enumerate(NEW):
            if k % parts == part - 1: g.clip(n, lang, os.path.join(out_root, lang, f"g_{n}.webp")); print(lang, n, flush=True)
    print("ok")
