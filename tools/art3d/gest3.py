# Жесты темы 3 (Buchstabieren & Nummern diktieren): буквы, цифры, знаки адреса, «повтори», «медленно», «верно/неверно».
# Дописываются к общим жестам (gestures.py), рисуются только новые:
#   cd tools/art3d && python3 gest3.py ../../words/img/fam        → <ru|uk>/g_<жест>.webp
import math, os, sys
from PIL import ImageFont
import gestures as g
from gestures import W, finger_fwd, phone_ear

FL = g.FL
_G, _icon2 = g.G, g.icon2
GLYPH = {"sp_abc": "A B C", "sp_num": "0 1 7", "sp_at": "@", "sp_dot": "a.b", "sp_dash": "a-b", "sp_under": "a_b", "sp_slash": "a/b", "sp_uml": "ä ö ü",
         "sp_ss": "ß", "sp_caps": "A a", "sp_double": "LL", "sp_space": "a b"}
NEW = list(GLYPH) + ["write", "repeat", "slow", "right", "wrong", "clear", "unclear"]


def G(name, t):
    w = W(t); w2 = 0.5 - 0.5*math.cos(2*math.pi*t); one = lambda **kw: [dict(**kw)]
    talk = lambda who: dict(who=who, kw=dict(pose=("down", (0.5 + 0.08*w, 1.05, 0.25)), face="big" if int(t*8) % 2 else "smile", eyes="happy"))
    if name in GLYPH:
        who = {"sp_abc": "irina", "sp_num": "nika", "sp_at": "danya", "sp_dot": "igor", "sp_dash": "vitya", "sp_under": "lyuda", "sp_slash": "danya",
               "sp_uml": "irina", "sp_ss": "igor", "sp_caps": "nika", "sp_double": "vitya", "sp_space": "lyuda"}[name]
        return one(**talk(who)), ["g:" + name]
    if name == "write": return one(who="vitya", kw=dict(pose=((0.22, 1.0, 0.42), (0.3 + 0.1*w, 1.0, 0.45)), eyes="side", head=(0, -0.04))), ["pen"]
    if name == "repeat": return one(who="danya", kw=dict(pose=("down", (0.45 + 0.1*math.cos(t*6.28), 1.3 + 0.1*math.sin(t*6.28), 0.3)), eyes="open")), ["loop"]
    if name == "slow": return one(who="igor", kw=dict(pose=((0.4, 1.0 + 0.05*w, 0.35), (0.4, 1.0 - 0.05*w, 0.35)), face="line", eyes="closed", head=(0, -0.02*w2))), ["snail"]
    if name == "right": return one(who="nika", kw=dict(pose=("down", (0.45, 1.05 + 0.04*w, 0.35)), face="big", eyes="happy"), extra=[("r", g.thumb_up)]), ["check"]
    if name == "wrong": return one(who="vitya", kw=dict(pose=("down", (0.45 + 0.1*w, 1.15, 0.35)), face="meh", eyes="side", head=(0.04*w, 0))), ["cross"]
    if name == "clear": return one(**talk("irina")), ["g:clear"]
    if name == "unclear": return one(who="danya", kw=dict(pose=("down", (0.3, 1.5, 0.2)), face="meh", eyes="side", head=(0.03*w, 0))), ["g:unclear"]
    return _G(name, t)


def icon2(d, kind, k, t):
    S = lambda v: v*k; ink = (58, 42, 32)
    card = lambda: d.rounded_rectangle((S(232), S(36), S(350), S(126)), radius=S(14), fill=(255, 255, 255), outline=ink, width=int(S(4)))
    if kind.startswith("g:"):
        key = kind[2:]; card()
        if key in ("clear", "unclear"):
            f = ImageFont.truetype(FL, int(S(46)))
            for i, ch in enumerate("Abc"):
                dy = 0 if key == "clear" else 6*math.sin(t*12 + i*2)
                col = (30, 136, 229) if key == "clear" else (170, 160, 150)
                d.text((S(250 + i*30), S(54 + dy)), ch, font=f, fill=col)
                if key == "unclear": d.text((S(253 + i*30), S(57 - dy)), ch, font=f, fill=(200, 190, 180))
            return
        if key == "sp_space":
            f = ImageFont.truetype(FL, int(S(52))); d.text((S(246), S(46)), "a", font=f, fill=(229, 57, 53)); d.text((S(312), S(46)), "b", font=f, fill=(229, 57, 53))
            d.line((S(272), S(104), S(272), S(112), S(306), S(112), S(306), S(104)), fill=(30, 136, 229), width=int(S(5))); return
        txt = GLYPH[key]; n = len(txt.replace(" ", "")); shown = max(1, min(n, int(t*n*1.4) + 1)); out, c = "", 0
        for ch in txt:
            if ch != " ": c += 1
            if c > shown: break
            out += ch
        size = 58 if len(txt) <= 3 else 44
        f = ImageFont.truetype(FL, int(S(size*(1 + 0.06*math.sin(t*6.28)))))
        bb = d.textbbox((0, 0), out, font=f); x = S(291) - (bb[2] - bb[0])/2
        d.text((x, S(82) - (bb[3] - bb[1])/2 - bb[1]), out, font=f, fill=(229, 57, 53))
        return
    if kind == "pen":
        card(); n = int(10*min(1, t*1.3))
        pts = [(S(248 + x*9), S(84 + 8*math.sin(x*1.3))) for x in range(n + 1)]
        if len(pts) > 1: d.line(pts, fill=(30, 136, 229), width=int(S(5)))
        x, y = pts[-1]; d.line((x, y, x + S(18), y - S(30)), fill=(245, 166, 35), width=int(S(9)))
        return
    if kind == "loop":
        a0 = t*360; d.arc((S(246), S(40), S(336), S(126)), a0, a0 + 290, fill=(67, 160, 71), width=int(S(9)))
        r = math.radians(a0 + 290); cx, cy = S(291) + S(45)*math.cos(r), S(83) + S(43)*math.sin(r)
        d.ellipse((cx - S(10), cy - S(10), cx + S(10), cy + S(10)), fill=(67, 160, 71))
        return
    if kind == "snail":
        x = S(240 + 40*t)
        d.ellipse((x + S(20), S(60), x + S(76), S(116)), fill=(245, 166, 35), outline=ink, width=int(S(4)))
        d.arc((x + S(34), S(74), x + S(62), S(102)), 0, 300, fill=ink, width=int(S(4)))
        d.rounded_rectangle((x, S(104), x + S(96), S(122)), radius=S(9), fill=(139, 195, 74), outline=ink, width=int(S(3)))
        d.line((x + S(90), S(106), x + S(98), S(86)), fill=ink, width=int(S(3)))
        return
    if kind == "check":
        card(); n = min(1, t*1.5)
        p = [(S(256), S(84)), (S(282), S(108)), (S(330), S(52))]
        d.line([p[0], (p[0][0] + (p[1][0] - p[0][0])*min(1, n*2), p[0][1] + (p[1][1] - p[0][1])*min(1, n*2))], fill=(67, 160, 71), width=int(S(11)))
        if n > .5: d.line([p[1], (p[1][0] + (p[2][0] - p[1][0])*(n - .5)*2, p[1][1] + (p[2][1] - p[1][1])*(n - .5)*2)], fill=(67, 160, 71), width=int(S(11)))
        return
    if kind == "cross":
        card(); n = min(1, t*1.5)
        d.line((S(262), S(54), S(262 + 58*min(1, n*2)), S(54 + 58*min(1, n*2))), fill=(229, 57, 53), width=int(S(11)))
        if n > .5: d.line((S(320), S(54), S(320 - 58*(n - .5)*2), S(54 + 58*(n - .5)*2)), fill=(229, 57, 53), width=int(S(11)))
        return
    return _icon2(d, kind, k, t)


g.G, g.icon2 = G, icon2

if __name__ == "__main__":
    out_root = sys.argv[1]; langs = ["ru", "uk"]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else NEW
    if only == ["still"]:
        for n in NEW: g.frame(n, "ru", 6, 240).save(f"/tmp/g3_{n}.png")
        sys.exit()
    for lang in langs:
        for n in only:
            g.clip(n, lang, os.path.join(out_root, lang, f"g_{n}.webp")); print(lang, n, flush=True)
    print("ok")
