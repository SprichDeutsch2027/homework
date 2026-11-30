# Жесты темы 5 (Wochentage & Uhrzeit): дни недели (полоска из 7 клеток), часы с закрашенными секторами, календарь,
# «опоздал / вовремя», перенос встречи, летнее и зимнее время, часовые пояса, «не раньше / не позже».
# Цепочка gestures → gest3 → gest4 → gest5; рисуются только новые:
#   cd tools/art3d && python3 gest5.py ../../words/img/fam/g noplates [часть/из]   → g/<жест>.webp
#   python3 intro5.py ../../words/img/fam/i [часть/из]                            → i/<жест>.webp, _t.webp
#   python3 gest5.py x still                                                       → /tmp/g5_<жест>.png
import math, os, sys
from PIL import ImageFont
import gest4
import gestures as g
from gestures import W, thumb_up, fingers

FL = g.FL
_G, _icon2 = g.G, g.icon2
RED, GREEN, BLUE, AMBER, INKC = (229, 57, 53), (67, 160, 71), (30, 136, 229), (245, 166, 35), (58, 42, 32)
WHITE, GREYC, LEMON, CORAL, LGREEN, NAVY = (255, 255, 255), (170, 160, 150), (255, 236, 130), (240, 128, 110), (156, 204, 101), (38, 55, 90)
FAM = ("igor", "lyuda", "nika", "danya", "irina", "vitya")
DAYS = [f"wd{k}" for k in range(7)]
CLOCKS = {"clock": None, "c_half": (0, 30, LEMON), "c_q_to": (45, 60, CORAL), "c_q_past": (0, 15, LGREEN), "c_quarter": (20, 35, CORAL),
          "c_hour": (0, 60, LGREEN), "c_min": (0, 1, CORAL), "c_sec": None}
OTHER = ["today", "cal_back", "cal_fwd2", "sun_am", "sun_mid", "sun_pm", "late", "ontime", "appoint", "move", "long", "repeat_t",
         "workweek", "dst", "tz", "deadline", "earliest", "tpoint", "open", "askok"]
NEW = DAYS + list(CLOCKS) + OTHER
WHO5 = {n: FAM[k % 6] for k, n in enumerate(NEW)}
WHO5.update(late="danya", ontime="nika", long="vitya", askok="irina", clock="igor", open="lyuda")


def G(name, t):
    if name not in WHO5: return _G(name, t)
    w = W(t); w2 = 0.5 - 0.5*math.cos(2*math.pi*t); one = lambda **kw: [dict(**kw)]; who = WHO5[name]
    talk = dict(pose=("down", (0.5 + 0.08*w, 1.05, 0.25)), face="big" if int(t*8) % 2 else "smile", eyes="happy")
    if name == "clock":   # постучать пальцем по запястью
        return one(who=who, kw=dict(pose=((0.05, 1.0, 0.42), (-0.05 + 0.02*w, 1.08 + 0.03*w2, 0.45)), eyes="side", face="o")), ["k:clock"]
    if name == "late":
        return one(who=who, kw=dict(pose=((0.55, 1.0 + 0.25*w, 0.2), (0.55, 1.0 - 0.25*w, 0.2)), face="o", eyes="open", head=(0.03*w, 0))), ["k:late"]
    if name == "ontime":
        return one(who=who, kw=dict(pose=("down", (0.45, 1.05 + 0.04*w, 0.35)), face="big", eyes="happy"), extra=[("r", thumb_up)]), ["k:ontime"]
    if name == "long":
        return one(who=who, kw=dict(pose=((0.5 + 0.12*w2, 1.1, 0.2), (0.5 + 0.12*w2, 1.1, 0.2)), face="meh", eyes="half")), ["k:long"]
    if name == "askok":
        return one(who=who, kw=dict(pose=("down", (0.45, 1.05 + 0.04*w, 0.35)), face="smile", eyes="open", head=(0, 0.05*w)), extra=[("r", thumb_up)]), ["k:askok"]
    if name in ("cal_back", "cal_fwd2", "move", "deadline", "earliest"):
        sgn = -1 if name in ("cal_back",) else 1
        return one(who=who, kw=dict(pose=("down", (0.45 + 0.15*sgn*w2, 1.1, 0.35)), eyes="open")), ["k:" + name]
    if name == "repeat_t":
        a = 2*math.pi*t
        return one(who=who, kw=dict(pose=("down", (0.45 + 0.1*math.cos(a), 1.15 + 0.1*math.sin(a), 0.35)), eyes="happy")), ["k:" + name]
    return one(who=who, kw=talk), ["k:" + name]


def icon2(d, kind, k, t):
    if not kind.startswith("k:"): return _icon2(d, kind, k, t)
    name = kind[2:]; S = lambda v: v*k; lw = lambda v: max(1, int(S(v)))
    def card(): d.rounded_rectangle((S(226), S(30), S(352), S(132)), radius=S(14), fill=WHITE, outline=INKC, width=lw(4))
    def say(txt, col, size=40, x=289, y=81):
        f = ImageFont.truetype(FL, int(S(size))); bb = d.textbbox((0, 0), txt, font=f)
        d.text((S(x) - (bb[2] - bb[0])/2 - bb[0], S(y) - (bb[3] - bb[1])/2 - bb[1]), txt, font=f, fill=col)
    def clock(cx, cy, r, h, m, shade=None, rim=BLUE):
        d.ellipse((S(cx - r), S(cy - r), S(cx + r), S(cy + r)), fill=WHITE, outline=rim, width=lw(5))
        if shade:
            m0, m1, c = shade
            if m1 - m0 >= 60: d.ellipse((S(cx - r + 5), S(cy - r + 5), S(cx + r - 5), S(cy + r - 5)), fill=c)
            else: d.pieslice((S(cx - r + 5), S(cy - r + 5), S(cx + r - 5), S(cy + r - 5)), m0*6 - 90, m1*6 - 90, fill=c)
        for i in range(12):
            a = math.radians(i*30); d.line((S(cx + math.cos(a)*(r - 5)), S(cy + math.sin(a)*(r - 5)), S(cx + math.cos(a)*(r - 9)), S(cy + math.sin(a)*(r - 9))), fill=INKC, width=lw(2))
        ah = math.radians((h % 12)*30 + m*0.5 - 90); am = math.radians(m*6 - 90)
        d.line((S(cx), S(cy), S(cx + math.cos(ah)*r*.5), S(cy + math.sin(ah)*r*.5)), fill=INKC, width=lw(5))
        d.line((S(cx), S(cy), S(cx + math.cos(am)*r*.78), S(cy + math.sin(am)*r*.78)), fill=INKC, width=lw(3))
        d.ellipse((S(cx - 3), S(cy - 3), S(cx + 3), S(cy + 3)), fill=RED)
    def strip(on, y=70, x0=222, cw=15, gap=2, h=22, c=AMBER):
        for i in range(7):
            x = x0 + i*(cw + gap)
            d.rounded_rectangle((S(x), S(y), S(x + cw), S(y + h)), radius=S(4), fill=c if i in on else WHITE, outline=RED if i >= 5 else INKC, width=lw(3))
    def cal(x, y, marks=(), ring=None, cols=5, rows=3, cw=18, ch=16, mc=LEMON):
        wdt = cw*cols + 8; d.rounded_rectangle((S(x), S(y), S(x + wdt), S(y + 14 + ch*rows + 4)), radius=S(5), fill=WHITE, outline=INKC, width=lw(3))
        d.rectangle((S(x), S(y), S(x + wdt), S(y + 12)), fill=RED, outline=INKC, width=lw(2))
        for i in range(cols*rows):
            cx = x + 4 + cw*(i % cols) + cw/2; cy = y + 14 + ch*(i // cols) + ch/2
            if i in marks: d.ellipse((S(cx - 6), S(cy - 6), S(cx + 6), S(cy + 6)), fill=marks[i] if isinstance(marks, dict) else mc)
            else: d.ellipse((S(cx - 2), S(cy - 2), S(cx + 2), S(cy + 2)), fill=GREYC)
            if ring == i: d.ellipse((S(cx - 8), S(cy - 8), S(cx + 8), S(cy + 8)), outline=RED, width=lw(3))
        return lambda i: (x + 4 + cw*(i % cols) + cw/2, y + 14 + ch*(i // cols) + ch/2)
    def arr(x0, y0, x1, y1, c, wd=4):
        d.line((S(x0), S(y0), S(x1), S(y1)), fill=c, width=lw(wd)); a = math.atan2(y1 - y0, x1 - x0)
        d.polygon([(S(x1), S(y1)), (S(x1 - 12*math.cos(a - 0.5)), S(y1 - 12*math.sin(a - 0.5))), (S(x1 - 12*math.cos(a + 0.5)), S(y1 - 12*math.sin(a + 0.5)))], fill=c)
    def sun(cx, cy, r=14):
        for i in range(8):
            a = math.radians(i*45); d.line((S(cx + math.cos(a)*(r + 3)), S(cy + math.sin(a)*(r + 3)), S(cx + math.cos(a)*(r + 9)), S(cy + math.sin(a)*(r + 9))), fill=AMBER, width=lw(3))
        d.ellipse((S(cx - r), S(cy - r), S(cx + r), S(cy + r)), fill=(253, 216, 53), outline=(251, 140, 0), width=lw(2))
    def tline(y=96):
        d.line((S(226), S(y), S(338), S(y)), fill=INKC, width=lw(4))
        for i in range(7): d.line((S(226 + i*18), S(y - 6), S(226 + i*18), S(y + 6)), fill=INKC, width=lw(2))

    if name in DAYS:
        k_ = int(name[2:]); strip(on=(k_,) if int(t*4) % 4 != 3 else (), c=AMBER if k_ < 5 else CORAL); return
    if name in CLOCKS:
        if name == "clock": clock(290, 80, 44, 3 + t*2, (t*120) % 60); return
        if name == "c_sec":
            d.rectangle((S(282), S(28), S(298), S(38)), fill=(90, 90, 95)); clock(290, 84, 44, 0, int(t*12) % 60 / 1, (0, int(t*12) % 60 + 0.01, CORAL), rim=(90, 90, 95)); return
        sh = CLOCKS[name]; hm = {"c_half": (3, 30), "c_q_to": (3, 45), "c_q_past": (3, 15), "c_quarter": (4, 35), "c_hour": (3, 0), "c_min": (3, 1)}[name]
        clock(290, 80, 46, hm[0], hm[1], sh if int(t*4) % 4 != 3 else None); return
    if name == "today":
        c = cal(238, 40, marks={6: LEMON}, ring=6); x, y = c(6); arr(x, y - 40 + 6*math.sin(t*12.6), x, y - 14, RED); return
    if name == "cal_back":
        c = cal(238, 50, marks={5: (144, 202, 249)}, ring=7); (x0, y0), (x1, _) = c(7), c(5); f = min(1, t*1.6)
        arr(x0, y0 - 18, x0 + (x1 - x0)*f, y0 - 18, BLUE); return
    if name == "cal_fwd2":
        c = cal(238, 50, marks={9: LGREEN}, ring=7); (x0, y0), (x1, _) = c(7), c(9); f = min(1, t*1.6)
        arr(x0, y0 - 18, x0 + (x1 - x0)*f, y0 - 18, GREEN); return
    if name in ("sun_am", "sun_mid", "sun_pm"):
        d.arc((S(226), S(44), S(338), S(150)), 180, 360, fill=GREYC, width=lw(2))
        a = {"sun_am": 210, "sun_mid": 270, "sun_pm": 330}[name] + 6*math.sin(t*6.28)
        sun(282 + 56*math.cos(math.radians(a)), 97 + 53*math.sin(math.radians(a))); return
    if name == "late":
        clock(296, 70, 38, 7, 20 + 15*t, (0, 20 + 15*t, CORAL), rim=RED); say("!", RED, 44, 342, 120); return
    if name == "ontime":
        clock(280, 72, 38, 9, 0, rim=GREEN); d.line((S(320), S(118), S(332), S(130), S(352), S(100)), fill=GREEN, width=lw(6)); return
    if name == "appoint":
        c = cal(238, 44, marks={6: LEMON}); x, y = c(6)
        if int(t*4) % 2: d.ellipse((S(x - 9), S(y - 9), S(x + 9), S(y + 9)), outline=RED, width=lw(3))
        clock(330, 118, 18, 3, 30); return
    if name == "move":
        c = cal(238, 50, marks={5: (210, 205, 200)}); (x0, y0), (x1, y1) = c(5), c(8); f = min(1, t*1.4)
        x, y = x0 + (x1 - x0)*f, y0 + (y1 - y0)*f
        d.rounded_rectangle((S(x - 11), S(y - 9), S(x + 11), S(y + 9)), radius=S(3), fill=LEMON, outline=INKC, width=lw(2)); return
    if name == "long":
        x, y = 290, 80; d.line((S(x - 22), S(y - 44), S(x + 22), S(y - 44)), fill=(150, 100, 58), width=lw(6)); d.line((S(x - 22), S(y + 44), S(x + 22), S(y + 44)), fill=(150, 100, 58), width=lw(6))
        d.line((S(x - 16), S(y - 40), S(x + 16), S(y + 40)), fill=INKC, width=lw(3)); d.line((S(x + 16), S(y - 40), S(x - 16), S(y + 40)), fill=INKC, width=lw(3))
        top = 30*(1 - t); d.polygon([(S(x - top*.5), S(y - 36)), (S(x + top*.5), S(y - 36)), (S(x), S(y - 6))], fill=AMBER)
        bot = 30*t; d.polygon([(S(x - bot*.5), S(y + 40)), (S(x + bot*.5), S(y + 40)), (S(x), S(y + 40 - bot*.8))], fill=AMBER)
        d.line((S(x), S(y - 4), S(x), S(y + 38)), fill=AMBER, width=lw(2)); return
    if name == "repeat_t":
        d.arc((S(246), S(40), S(334), S(128)), 30 + t*360, 300 + t*360, fill=GREEN, width=lw(6))
        a = math.radians(300 + t*360); x, y = 290 + 44*math.cos(a), 84 + 44*math.sin(a)
        d.ellipse((S(x - 7), S(y - 7), S(x + 7), S(y + 7)), fill=GREEN); strip(on=range(7), y=73, x0=248, cw=10, gap=2, h=16, c=LGREEN); return
    if name == "workweek":
        n = min(5, int(t*7) + 1); strip(on=range(n), c=(144, 202, 249)); return
    if name == "dst":
        clock(276, 84, 40, 3, 0); up = t < 0.5
        say("+1" if up else "-1", GREEN if up else RED, 34, 330, 50); arr(328, 76 if up else 120, 328, 120 if up else 76, GREEN if up else RED); return
    if name == "tz":
        clock(252, 72, 26, 9, 0); clock(312, 72, 26, 3 + t, 0, rim=RED)
        d.line((S(252), S(106), S(252), S(116), S(312), S(116), S(312), S(106)), fill=(251, 140, 0), width=lw(4)); return
    if name in ("deadline", "earliest", "tpoint"):
        tline(); col = RED if name == "deadline" else GREEN
        if name == "tpoint":
            x = 282; y = 40 + 40*min(1, t*1.6); arr(x, 40, x, y + 10, RED); d.ellipse((S(x - 8), S(88), S(x + 8), S(104)), fill=RED); return
        x = 310 if name == "deadline" else 256; d.line((S(x), S(54), S(x), S(130)), fill=col, width=lw(7))
        if name == "deadline": px = 230 + 70*min(1, t*1.4); arr(230, 76, px, 76, GREEN)
        else: px = 264 + 64*min(1, t*1.4); arr(264, 76, px, 76, BLUE)
        return
    if name == "open":
        d.rectangle((S(236), S(40), S(290), S(132)), fill=(196, 140, 80), outline=INKC, width=lw(4))
        d.ellipse((S(278), S(86), S(286), S(94)), fill=AMBER); clock(322, 66, 26, 9 + 9*t, 0, rim=GREEN)
        d.rounded_rectangle((S(244), S(60), S(282), S(78)), radius=S(3), fill=LGREEN, outline=INKC, width=lw(2)); return
    if name == "askok":
        c = cal(230, 46, marks={6: LEMON}); say("?", RED, 46, 336, 70); return
    return _icon2(d, kind, k, t)


g.G, g.icon2 = G, icon2

if __name__ == "__main__":
    out_root = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else ""
    if mode == "still":
        for n in NEW: g.frame(n, "ru", 5, 240).save(f"/tmp/g5_{n}.png")
        sys.exit()
    import toys; toys.PLATES = False; os.makedirs(out_root, exist_ok=True)
    part, parts = (int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "1/1").split("/"))
    for k, n in enumerate(NEW):
        if k % parts == part - 1: g.clip(n, "ru", os.path.join(out_root, f"{n}.webp")); print("g", n, flush=True)
    print("ok")
