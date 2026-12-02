# Рождественские шапки героям: words/img/loc/sp/<герой>_<поза>.webp → words/img/loc/sp_x/ (те же имена, те же кадры).
# site.js с 2 декабря по 7 января подменяет «loc/sp/» на «loc/sp_x/» во всех картинках героев (xmasSprites).
#   python3 tools/art/hats.py [герой…]      — по умолчанию все люди (кошку и собаку не трогаем)
# Голова в каждом кадре: верх — самый высокий непрозрачный пиксель в полосе по центру головы (руки сбоку не мешают),
# ширина — самая широкая строка в верхних ~45 % головы. Шапка рисуется в 4× и уменьшается (сглаживание).
import os, sys, glob, math
from PIL import Image, ImageSequence, ImageDraw, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(HERE, "..", "..", "words", "img", "loc", "sp"); OUT = SP + "_x"
PEOPLE = ["amir", "danya", "igor", "irina", "lyuda", "nika", "rosa", "vitya", "malysh"]
SIDE = {"amir": 1, "danya": -1, "igor": 1, "irina": -1, "lyuda": 1, "nika": -1, "rosa": 1, "vitya": -1, "malysh": 1}   # куда свисает кончик

def head(fr, cx0, wmax=None):
    a = fr.split()[3].point(lambda v: 255 if v > 60 else 0); W, H = fr.size; px = a.load()
    strip = range(max(0, cx0 - 12), min(W, cx0 + 13))
    top = next((y for y in range(H) if any(px[x, y] for x in strip)), None)
    if top is None: return None
    rows = []
    for y in range(top, min(H, top + 110)):
        c = next((x for x in sorted(strip, key=lambda x: abs(x - cx0)) if px[x, y]), None)
        if c is None: continue
        l = r = c
        while l - 1 >= 0 and px[l - 1, y]: l -= 1
        while r + 1 < W and px[r + 1, y]: r += 1
        if wmax and r - l > wmax * 1.12: continue               # руки рядом с головой — строку не считаем
        rows.append((y, l, r))
    if not rows: return None
    w = max(r - l for _, l, r in rows)
    y78, l, r = next(((y, l, r) for y, l, r in rows if r - l >= .78 * w), rows[0])
    return top, (l + r) // 2, w, y78

def hat(size, top, cx, w, side, y78=None):
    S = 4; W, H = size; im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = max(w, 30); band_y = (y78 if y78 is not None else top + w * .2) + w * .07; bw = w * .95; bh = w * .19
    X = lambda x: cx + side * (x - cx)                          # кончик влево — зеркало
    base_l, base_r = cx - bw * .46, cx + bw * .46
    tip = (cx + w * .56, band_y - w * .56)
    def bez(p0, c, p1, n=40): return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]) for t in (i / n for i in range(n + 1))]
    pts = bez((base_l, band_y), (cx - w * .12, band_y - w * .9), tip) + bez(tip, (cx + w * .38, band_y - w * .42), (base_r, band_y))[1:]
    P = [(X(x) * S, y * S) for x, y in pts]
    d.polygon(P, fill=(206, 32, 41, 255))
    hl = Image.new("L", im.size, 0); dh = ImageDraw.Draw(hl)
    xa, xb = sorted([X(cx - bw * .36), X(cx - bw * .02)])
    dh.ellipse([xa * S, (band_y - w * .55) * S, xb * S, (band_y + 2) * S], fill=120)
    hl = hl.filter(ImageFilter.GaussianBlur(9)); sh = Image.new("L", im.size, 0); ds = ImageDraw.Draw(sh)
    xa, xb = sorted([X(cx + bw * .1), X(cx + bw * .62)])
    ds.ellipse([xa * S, (band_y - w * .5) * S, xb * S, (band_y + 4) * S], fill=110); sh = sh.filter(ImageFilter.GaussianBlur(10))
    mask = im.split()[3]
    light = Image.new("RGBA", im.size, (255, 120, 120, 0)); light.putalpha(ImageChops.multiply(hl, mask)); im.alpha_composite(light)
    dark = Image.new("RGBA", im.size, (90, 0, 10, 0)); dark.putalpha(ImageChops.multiply(sh, mask)); im.alpha_composite(dark)
    d = ImageDraw.Draw(im); n = 11
    for i in range(n):
        t = i / (n - 1); x = cx - bw * .52 + bw * 1.04 * t; y = band_y - math.sin(t * math.pi) * bh * .12; r = bh * (.62 + .1 * math.sin(i * 1.7))
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(246, 246, 242, 255))
    for i in range(n):
        t = i / (n - 1); x = cx - bw * .5 + bw * t; y = band_y + bh * .32; r = bh * .3
        d.ellipse([(x - r) * S, (y - r * .6) * S, (x + r) * S, (y + r * .6) * S], fill=(214, 216, 220, 255))
    for i in range(n):
        t = i / (n - 1); x = cx - bw * .52 + bw * 1.04 * t; y = band_y - bh * .08; r = bh * .48
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(252, 252, 250, 255))
    pr = w * .13; px_, py_ = X(tip[0]), tip[1]
    d.ellipse([(px_ - pr) * S, (py_ - pr) * S, (px_ + pr) * S, (py_ + pr) * S], fill=(240, 240, 236, 255))
    d.ellipse([(px_ - pr * .75) * S, (py_ - pr * .85) * S, (px_ + pr * .45) * S, (py_ + pr * .35) * S], fill=(255, 255, 255, 255))
    return im.resize(size, Image.LANCZOS)

def run(names):
    os.makedirs(OUT, exist_ok=True); n = 0
    for who in names:
        ref = Image.open(os.path.join(SP, f"{who}_idle.webp")); fr0 = next(ImageSequence.Iterator(ref)).convert("RGBA")
        bb = fr0.split()[3].point(lambda v: 255 if v > 60 else 0).getbbox(); a = fr0.split()[3].load()
        top0 = bb[1]; xs = [x for x in range(fr0.width) if a[x, top0 + 6] > 60]; cx0 = (min(xs) + max(xs)) // 2
        w0 = head(fr0, cx0)[2]
        for f in sorted(glob.glob(os.path.join(SP, f"{who}_*.webp"))):
            im = Image.open(f); frames, durs = [], []
            for fr in ImageSequence.Iterator(im):
                fr = fr.convert("RGBA"); h = head(fr, cx0, w0)
                if h:
                    top, cx, w, y78 = h
                    if abs(cx - cx0) > 40: cx = cx0                        # голова не уезжает далеко
                    out = fr.copy(); out.alpha_composite(hat(fr.size, top, cx, min(w, w0 * 1.08), SIDE.get(who, 1), y78)); frames.append(out)
                else: frames.append(fr)
                durs.append(fr.info.get("duration", im.info.get("duration", 120)) or 120)
            dst = os.path.join(OUT, os.path.basename(f))
            frames[0].save(dst, save_all=len(frames) > 1, append_images=frames[1:], duration=durs, loop=im.info.get("loop", 0), lossless=False, quality=88, method=6)
            n += 1
    print("готово:", n, "файлов →", OUT)

if __name__ == "__main__":
    run(sys.argv[1:] or PEOPLE)
