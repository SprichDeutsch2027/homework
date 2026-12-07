"""Значки приложения (PWA): лесенка из шести цветов уровней A1–C2, как логотип в шапке (site.js, LOGO), мелком.
Рисует Chrome (Playwright) — тот же фильтр мелка, что на сайте.
Запуск из корня хранилища:  python3 tools/pwa_icons.py   → img/app/*.png
  icon-192.png, icon-512.png       — обычные (purpose any)
  maskable-512.png                 — с полями: Android обрезает до круга/капли (безопасная зона 80 %)
  apple-touch-icon.png (180)       — iPhone / iPad («На экран Домой»)
  favicon-32.png                   — вкладка браузера
  badge-96.png                     — значок в строке уведомлений Android: белая лесенка на прозрачном (система берёт только форму)
"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "img", "app")
COLS = ["#0E9F78", "#0B8FD0", "#B87500", "#E8641B", "#DC3F5B", "#7357F6"]
BG = "#F4F5F9"


def ladder():
    # те же ступени, что LOGO в site.js (viewBox -1 -1 30 26)
    return "".join(
        f'<path d="M{i * 4.7 + .3} {23.6 - (4 + i * 3.6)}l{4 + (.3 if i % 2 else -.2)} {-.4 if i % 3 else .3}V23.6H{i * 4.7}z" '
        f'fill="{c}" stroke="{c}" stroke-width="1" stroke-linejoin="round"/>' for i, c in enumerate(COLS))


def svg(size, part):
    """part — какая доля стороны занята лесенкой по ширине"""
    w = 30 * 1.0 / part            # ширина видимой области в единицах логотипа
    h = w                          # квадрат
    x0 = -1 + 15 - w / 2           # центр логотипа по x = 14
    y0 = -1 + 13 - h / 2 + .4      # центр по y = 12 (+ чуть ниже: визуальный центр лесенки)
    flt = ('<filter id="c" x="-20%" y="-20%" width="140%" height="140%">'
           '<feTurbulence type="fractalNoise" baseFrequency="0.5" numOctaves="2" seed="3" result="n"/>'
           '<feDisplacementMap in="SourceGraphic" in2="n" scale="0.6" xChannelSelector="R" yChannelSelector="G" result="d"/>'
           '<feTurbulence type="fractalNoise" baseFrequency="2.2" numOctaves="1" seed="9" result="g"/>'
           '<feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -1.6 0 0 0 2.15" result="ga"/>'
           '<feComposite in="d" in2="ga" operator="in"/></filter>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="{x0} {y0} {w} {h}">'
            f'<defs>{flt}</defs><rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{BG}"/>'
            f'<g filter="url(#c)">{ladder()}</g></svg>')


JOBS = [("icon-192.png", 192, .70), ("icon-512.png", 512, .70), ("maskable-512.png", 512, .52),
        ("apple-touch-icon.png", 180, .66), ("favicon-32.png", 32, .92)]

def badge(size=96):
    lad = "".join(
        f'<path d="M{i * 4.7 + .3} {23.6 - (4 + i * 3.6)}l4 0V23.6H{i * 4.7}z" fill="#fff" stroke="#fff" stroke-width="1" stroke-linejoin="round"/>' for i in range(6))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="-2 -3.5 32 32">{lad}</svg>'


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page()
        for name, size, part in JOBS:
            pg.set_viewport_size({"width": size, "height": size})
            pg.set_content(f'<html><body style="margin:0">{svg(size, part)}</body></html>')
            pg.locator("svg").screenshot(path=os.path.join(OUT, name), omit_background=False)
            print(name, size)
        pg.set_viewport_size({"width": 96, "height": 96})
        pg.set_content(f'<html><body style="margin:0;background:transparent">{badge()}</body></html>')
        pg.locator("svg").screenshot(path=os.path.join(OUT, "badge-96.png"), omit_background=True)
        print("badge-96.png", 96)
        b.close()
