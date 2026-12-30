#!/usr/bin/env python3
"""⭕ Ободки круга из рисунка Gemini (29.12.2026): tools/ring_src/<вид>.jpg → профиль поперёк ободков → ring.js (между метками SKIN).
Рисунок не вставляется картинкой: по нему снимается цвет каждой окружности (A углов × K радиусов, с шагом четверть пикселя), а ring.js
рисует окружности заново в нужном размере — чётко на любом экране и при любой высоте окна. Деления и гравировка — рисует ring.js.
Запуск: python3 tools/ring_skin.py   (нужны numpy, scipy, pillow)"""
import base64, json, os, re
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter1d
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = 24                                  # углов (плавные блики)
# центр, вытянутость; границы: бумага | ободок урока | кромки и жёлоб | средний | кромки и жёлоб | внешний | край; ticks — радиусы делений (убираются из профиля)
SRC = {"gold": dict(c=(458.71, 458.67, 1.0004), b=(229.5, 294.5, 312, 343, 361, 416.5), ticks=(270, 293)),
       "nacht": dict(c=(458.00, 456.54, 1.0009), b=(221.5, 296, 311.5, 334, 349.5, 413.5), ticks=(252, 290))}
K = (64, 26, 30, 26, 58)                # сколько окружностей снять на каждый участок
def tone(x, name):                      # фарфор — белее и холоднее (под зимний фон сайта), золото — живее, эмаль — чуть насыщеннее
    y = x.mean(-1, keepdims=True); sat = (x.max(-1, keepdims=True) - x.min(-1, keepdims=True)) / np.maximum(1, x.max(-1, keepdims=True))
    if name == "gold":
        white = np.clip((y - 205) / 20, 0, 1) * np.clip((.16 - sat) / .06, 0, 1); w = 255 - (255 - (y + (x - y) * .45)) * .50
        warm = np.clip((x[..., :1] - x[..., 2:] - 18) / 25, 0, 1) * (1 - white); gold = (y + (x - y) * 1.35) * np.array([1.16, 1.10, 1.0])
        blue = np.clip((x[..., 2:] - x[..., :1] - 8) / 20, 0, 1); en = (y + (x - y) * 1.25) * 1.08
        return x * (1 - white) * (1 - warm) * (1 - blue) + w * white + gold * warm * (1 - white) + en * blue * (1 - warm) * (1 - white)
    blue = np.clip((x[..., 2:] - x[..., :1] - 15) / 25, 0, 1); return x * (1 - blue) * 1.04 + (y + (x - y) * 1.18) * 1.12 * blue
def skin(name, s):
    a = np.asarray(Image.open(f"{ROOT}/tools/ring_src/{name}.jpg").convert("RGB")).astype(float); cx, cy, ex = s["c"]
    N = 1440; th = np.linspace(0, 2 * np.pi, N, endpoint=False)          # 0 — сверху, по часовой
    b = s["b"]; rs = np.concatenate([b[i] + (np.arange(k) + .5) / k * (b[i + 1] - b[i]) for i, k in enumerate(K)]); R, T = np.meshgrid(rs, th, indexing="ij")
    P = np.stack([map_coordinates(a[..., ch], [cy - R * np.cos(T) / ex, cx + R * np.sin(T) * ex], order=3, mode="nearest") for ch in range(3)], -1)
    w = N // A; out = np.stack([np.median(P[:, (np.arange(-w * 2, w * 2) + j * w) % N], axis=1) for j in range(A)], 1)          # медиана — без звёзд и шума
    F = np.fft.rfft(out, axis=1); F[:, 4:] = 0; out = np.fft.irfft(F, A, axis=1)          # только плавные блики (3 волны на круг)
    t0, t1 = np.searchsorted(rs, s["ticks"][0]), min(K[0] - 1, np.searchsorted(rs, s["ticks"][1])); r0 = out[t0 - 6:t0].mean(0)          # под делениями — ровный цвет ободка
    for i in range(t0, t1): out[i] = r0
    o0 = K[0] + K[1] + 4; m = slice(o0, o0 + K[2] - 8); out[m] = gaussian_filter1d(out[m], 4, axis=0, mode="nearest")          # средний ободок — без следов гравировки
    if name == "nacht": q = slice(sum(K[:4]) + 9, sum(K) - 14); out[q] = gaussian_filter1d(out[q], 5, axis=0, mode="nearest")
    return {"d": base64.b64encode(np.clip(tone(out, name) + .5, 0, 255).astype("uint8").tobytes()).decode()}
data = {n: skin(n, s) for n, s in SRC.items()}
p = os.path.join(ROOT, "ring.js"); js = open(p, encoding="utf-8").read()
new = "/*SKIN*/ const SKA = %d, SKK = %s, SKD = %s; /*/SKIN*/" % (A, json.dumps(list(K)), json.dumps({n: v["d"] for n, v in data.items()}, separators=(",", ":")))
assert "/*SKIN*/" in js; js = re.sub(r"/\*SKIN\*/.*?/\*/SKIN\*/", lambda _: new, js, flags=re.S); open(p, "w", encoding="utf-8").write(js)
print({n: len(v["d"]) for n, v in data.items()})
