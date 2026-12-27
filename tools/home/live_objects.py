"""27.12.2026: предметы лавок Ярмарки, домик урока, блюда «Ужина», карусель и озеро «Розморозки» из картинок Gemini (снимки половин LEFT/RIGHT).
Запуск: python3 tools/home/live_objects.py <папка со снимками>"""
import sys, glob, json, cv2, numpy as np
D = sys.argv[1]; g = lambda n: cv2.imread(glob.glob(f"{D}/*/*{n}*")[0]); grid = lambda a, b: np.hstack([g(a), g(b)]); R = "/home/claude/garden/img/"
def cut(im, names, ch, out, minA=6000, frames=(), scale=1., q=86, rows=2):
    """ch: 1 — зелёный фон, 0 — синий"""
    ims = [im, *frames]; H = im.shape[0]; bg = np.median(im[:20].reshape(-1, 3), 0); ot = [i for i in range(3) if i != ch]
    key = lambda c: np.clip((c[..., ch] - np.maximum(c[..., ot[0]], c[..., ot[1]])) / (bg[ch] - max(bg[ot[0]], bg[ot[1]])), 0, 1)
    f = im.astype(np.float32); fg = (key(f) < .5).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(fg); B = sorted([k for k in range(1, n) if st[k][4] > minA], key=lambda k: (int((st[k][1] + st[k][3] / 2) // (H / rows)), st[k][0])); info = {}
    assert len(B) == len(names), (len(B), names)
    for k, nm in zip(B, names):
        x, y, w, h = [int(v) for v in st[k][:4]]; x = max(0, x - 6); y = max(0, y - 6); w += 12; h += 12; sl = (slice(y, y + h), slice(x, x + w)); near = cv2.dilate((lab[sl] == k).astype(np.uint8), np.ones((9, 9)))
        for t, fr in enumerate(ims):
            c = fr[sl].astype(np.float32); al = np.clip(1.12 - key(c) * 1.32, 0, 1); al[al > .93] = 1; al *= near if not t else cv2.dilate(near, np.ones((5, 5))); A = np.maximum(al, .04)[..., None]; col = np.clip((c - bg * (1 - A)) / A, 0, 255); m = np.maximum(col[..., ot[0]], col[..., ot[1]]); inner = cv2.erode((al > .98).astype(np.uint8), np.ones((5, 5))) == 1
            col[..., ch] = np.where(inner, col[..., ch], np.minimum(col[..., ch], m)); o = np.dstack([col * (al[..., None]), al * 255])
            if scale != 1: o = cv2.resize(o, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
            a = o[..., 3:] / 255; o[..., :3] = np.where(a > 0, o[..., :3] / np.maximum(a, .004), 0); cv2.imwrite(f"{R}{out}/{nm}{'_' + str(t) if t else ''}.webp", o.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, q])
        info[nm] = [o.shape[1], o.shape[0]]
    print(info); return info
if __name__ == "__main__":
    cut(grid("ej2pxr-d28f6275", "2b6den-e2727837"), ["g_pot", "g_bell", "g_haus", "g_horse", "g_brief", "g_cabin"], 1, "markt", frames=[grid("t7675w-c996423e", "6djmaz-d355e5db")])
    cut(grid("arrfpt-c6260d98", "e529g0-513e1bfb"), "keule suppe salat kartoffel karotte fisch brot kaese pie dumpling torte muffin keks obst tee".split(), 0, "tafel", minA=9000, scale=.62, rows=3)
    cut(grid("kf2g2c-586c2afe", "y2mo50-d52f99f2"), "geschenk wein nuss honig schoko brezel donut garnele".split(), 0, "tafel", minA=9000, scale=.55, rows=2)
    cut(grid("h6qn8u-95af598f", "7hsjad-04e08528"), ["g_karus"], 1, "markt", minA=40000, rows=1)
    k = cv2.imread(R + "markt/g_karus.webp", -1); h = k.shape[0]; top = k.copy(); cut_y = 383; top[cut_y:, :, 3] = (top[cut_y:, :, 3] * np.zeros((h - cut_y, 1))).astype(np.uint8); cv2.imwrite(R + "markt/g_karus_t.webp", top, [cv2.IMWRITE_WEBP_QUALITY, 86])   # крыша — поверх лошадок
    c = k.copy(); c[620:, :, 3] = 0; c[:, :300, 3] = 0; c[:, 548:, 3] = 0; cv2.imwrite(R + "markt/g_karus_c.webp", c, [cv2.IMWRITE_WEBP_QUALITY, 86])                 # середина — между задними и передними
    for n, a, b in (("thaw_n", "ekieo9-a5be1363", "wwe3dt-5aa3f42d"), ("thaw", "97aqc0-c014ee49", "w2myc3-de4167be")): cv2.imwrite(f"{R}games/{n}.webp", grid(a, b), [cv2.IMWRITE_WEBP_QUALITY, 80])
