#!/usr/bin/env python3
"""Облегчает страницы уроков: вшитые анимированные GIF -> анимированный WebP.

    python3 tools/shrink_pages.py            # все *.html в корне и lessons/*/*.html
    python3 tools/shrink_pages.py файл.html  # только эти файлы
    --dry                                    # только посчитать, ничего не менять

Картинка заменяется, только если WebP вышел меньше. Кадры, их длительность и повтор сохраняются.
Качество 80 (на глаз не отличается от GIF, вес в 3-4 раза меньше).
"""
import base64, glob, io, re, sys
from PIL import Image, ImageSequence

Q = 80
RX = re.compile(r'data:image/gif;base64,([A-Za-z0-9+/=]+)')


def to_webp(raw):
    im = Image.open(io.BytesIO(raw))
    frames, durs = [], []
    for fr in ImageSequence.Iterator(im):
        frames.append(fr.convert('RGBA'))
        durs.append(fr.info.get('duration', im.info.get('duration', 100)) or 100)
    out = io.BytesIO()
    if len(frames) == 1:
        frames[0].save(out, 'WEBP', quality=Q, method=6)
    else:
        frames[0].save(out, 'WEBP', save_all=True, append_images=frames[1:], duration=durs,
                       loop=im.info.get('loop', 0), quality=Q, method=6)
    return out.getvalue()


def shrink(path, dry=False):
    s = open(path, encoding='utf-8').read()
    cache = {}

    def rep(m):
        b64 = m.group(1)
        if b64 not in cache:
            raw = base64.b64decode(b64)
            w = to_webp(raw)
            cache[b64] = ('data:image/webp;base64,' + base64.b64encode(w).decode()) if len(w) < len(raw) else m.group(0)
        return cache[b64]

    t = RX.sub(rep, s)
    if t != s and not dry:
        open(path, 'w', encoding='utf-8').write(t)
    return len(s.encode()), len(t.encode())


if __name__ == '__main__':
    dry = '--dry' in sys.argv
    files = [a for a in sys.argv[1:] if not a.startswith('--')] or sorted(glob.glob('*.html') + glob.glob('lessons/*/*.html'))
    a = b = 0
    for f in files:
        if 'image/gif' not in open(f, encoding='utf-8').read():
            continue
        x, y = shrink(f, dry)
        a += x; b += y
        print(f'{x/1e6:6.2f} -> {y/1e6:6.2f} MB  {f}')
    print(f'итого: {a/1e6:.1f} -> {b/1e6:.1f} MB (−{(a-b)/1e6:.1f} MB)')
