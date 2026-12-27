"""Карты движения для живых фонов (scene3.js): R — качается от ветра, G — течёт (огонь, дым, облака), B — светится неровно (фонари, очаг, молния).
Координаты — в точках картинки 1341×754. Запуск: python3 tools/home/motion_maps.py → img/games/<имя>_m.webp"""
import cv2, numpy as np
W, H = 1341, 754; O = "/home/claude/garden/img/games/"; Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
def el(x, y, rx, ry, p=1.): return np.clip(1 - ((X - x) / rx) ** 2 - ((Y - y) / ry) ** 2, 0, 1) ** p
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def load(n): im = cv2.imread(O + n + ".webp").astype(np.float32); d = cv2.resize(cv2.imread(O + n + "_d.webp", 0), (W, H)).astype(np.float32) / 255; return im, d
def save(n, r, g, b): m = np.dstack([b, g, r]); m = cv2.resize(np.clip(m, 0, 1), (480, 270), interpolation=cv2.INTER_AREA); cv2.imwrite(O + n + "_m.webp", (cv2.GaussianBlur(m, (5, 5), 0) * 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88])
Z = np.zeros((H, W), np.float32)
im, d = load("storm"); lum = im.max(2); bolt = np.maximum.reduce([el(935, 250, 130, 190, .7)]); sky = (1 - ss(.10, .22, d)) * (1 - ss(330, 420, Y))
save("storm", ss(.45, .7, d) * (1 - ss(560, 640, Y)) * .7, sky * (1 - el(935, 250, 120, 170, .5)), np.clip(cv2.GaussianBlur(np.clip((lum - 105) / 110, 0, 1) * bolt, (0, 0), 3) * 1.2 + el(935, 300, 330, 260, 1) * .75 + el(560, 260, 230, 200, 1) * .35, 0, 1))
im, d = load("forge"); save("forge", el(980, 95, 330, 70, 1) * .5 + el(560, 150, 130, 80, 1) * .5, el(1021, 372, 82, 92, .8), np.clip(el(1010, 420, 430, 420, 1.2) + el(1021, 375, 110, 110, .6), 0, 1))
im, d = load("garden"); leaf = ss(.28, .5, d) * (1 - ss(330, 470, Y)); save("garden", leaf * np.clip(1.15 - el(70, 420, 130, 420, .5) - el(1215, 420, 130, 420, .5), 0.12, 1), Z, np.maximum.reduce([el(x, y, r, r, 1) for x, y, r in ((352, 238, 120), (561, 386, 70), (1064, 285, 130), (866, 376, 70), (225, 400, 180))]))
save("market", el(671, 40, 370, 62, .8) * .8, Z, np.maximum.reduce([el(671, 165, 190, 170, 1.2)] + [el(x, y, 60, 60, 1) for x, y in ((106, 415), (291, 432), (369, 437), (1242, 420), (1082, 432), (1012, 434), (494, 392), (860, 398))]))
sm = np.maximum.reduce([el(x, y, rx, ry, .8) for x, y, rx, ry in ((66, 372, 46, 85), (326, 440, 40, 62), (378, 432, 24, 34), (466, 465, 14, 22), (552, 505, 18, 42), (592, 530, 48, 66), (1094, 374, 34, 62), (838, 455, 16, 24), (870, 448, 18, 26), (690, 470, 16, 28))]); save("post", Z, sm, np.maximum(el(335, 143, 130, 130, 1), 0))

# 27.12, вечер: озеро «Розморозки» — ветер в кронах, водопад (течёт только оттаявшим), окна и дорожка солнца на воде
im, d = load("thaw"); crown = ((im[..., 1] > im[..., 2] * 1.02) & (im[..., 1] < 190)).astype(np.float32); crown = cv2.GaussianBlur(crown, (0, 0), 4) * np.maximum.reduce([el(75, 230, 130, 260, .5), el(215, 230, 90, 180, .5), el(1270, 260, 120, 240, .5), el(1050, 110, 60, 130, .5), el(1150, 90, 70, 130, .5)])
fall = np.maximum.reduce([el(1118, 285, 40, 80, .4), el(1090, 385, 58, 70, .4)]) * ss(120, 185, cv2.GaussianBlur(im.min(2), (0, 0), 2)); save("thaw", crown, fall, np.maximum.reduce([el(461, 372, 60, 40, 1), el(525, 382, 45, 34, 1), el(790, 380, 90, 40, 1), el(610, 560, 60, 150, 1) * .8]))
