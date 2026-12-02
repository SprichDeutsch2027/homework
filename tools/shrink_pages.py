#!/usr/bin/env python3
"""Облегчает страницы уроков: анимация (GIF или анимированный WebP) нужна только в день урока.

Начиная со следующего дня каждая вшитая анимация заменяется одной статичной картинкой WebP:
берётся последний кадр (на нём сцена самая полная), размер в пикселях тот же.

    python3 tools/shrink_pages.py          # все *.html в корне и lessons/*/*.html
    python3 tools/shrink_pages.py --all    # не ждать следующего дня (все страницы сразу)
    python3 tools/shrink_pages.py --dry    # только посчитать, ничего не менять
    python3 tools/shrink_pages.py f.html   # только эти файлы

«День урока»: дата в имени (…_2026-12-02.html, lessons/…_2026-12-02/) или, если даты нет либо
анимацию на старой странице заменили новой, — день, когда скрипт впервые её увидел
(tools/shrink_seen.json). Даты — по Киеву. Каждую ночь скрипт запускает
GitHub Actions («Статичные картинки», .github/workflows/static-pics.yml).
"""
import base64, datetime, glob, hashlib, io, json, os, re, sys
from zoneinfo import ZoneInfo
from PIL import Image

Q = 82
RX = re.compile(r'data:image/(gif|webp);base64,([A-Za-z0-9+/=]+)')
DATE = re.compile(r'_(\d{4}-\d{2}-\d{2})(?:\.html|/)')
SEEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shrink_seen.json')
TODAY = datetime.datetime.now(ZoneInfo('Europe/Kyiv')).date().isoformat()


def is_anim(kind, raw):
    if kind == 'gif':
        return True                      # любой GIF -> WebP (и статичный тоже легче)
    im = Image.open(io.BytesIO(raw))
    return getattr(im, 'n_frames', 1) > 1


def to_static(raw):
    im = Image.open(io.BytesIO(raw))
    im.seek(getattr(im, 'n_frames', 1) - 1)          # последний кадр
    fr = im.convert('RGBA')
    if fr.getextrema()[3][0] == 255:
        fr = fr.convert('RGB')
    out = io.BytesIO()
    fr.save(out, 'WEBP', quality=Q, method=6)
    return out.getvalue()


def anims(s):
    res = []
    for m in RX.finditer(s):
        raw = base64.b64decode(m.group(2))
        if is_anim(m.group(1), raw):
            res.append((m.group(0), raw))
    return res


def main():
    args = sys.argv[1:]
    dry, force = '--dry' in args, '--all' in args
    files = [a for a in args if not a.startswith('--')] or sorted(glob.glob('*.html') + glob.glob('lessons/*/*.html'))
    seen = json.load(open(SEEN, encoding='utf-8')) if os.path.exists(SEEN) else {}
    a = b = 0
    for f in files:
        s = open(f, encoding='utf-8').read()
        if 'data:image/gif' not in s and 'data:image/webp' not in s:
            seen.pop(f, None); continue
        found = anims(s)
        if not found:
            seen.pop(f, None); continue
        h = hashlib.sha1(''.join(x for x, _ in found).encode()).hexdigest()[:12]
        st = seen.get(f)
        if st and st['h'] == h:
            day = st['d']
        else:
            m = DATE.search(f)
            day = m.group(1) if (m and not st) else TODAY
            seen[f] = {'h': h, 'd': day}
        if not force and day >= TODAY:
            print(f'   день урока ({day}), анимация остаётся  {f}')
            continue
        t = s
        for uri, raw in found:
            t = t.replace(uri, 'data:image/webp;base64,' + base64.b64encode(to_static(raw)).decode())
        a += len(s.encode()); b += len(t.encode())
        print(f'{len(s.encode())/1e6:6.2f} -> {len(t.encode())/1e6:6.2f} MB  {f}')
        if not dry:
            open(f, 'w', encoding='utf-8').write(t)
            seen.pop(f, None)
    if not dry:
        json.dump(dict(sorted(seen.items())), open(SEEN, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'итого: {a/1e6:.1f} -> {b/1e6:.1f} MB (−{(a-b)/1e6:.1f} MB)')


if __name__ == '__main__':
    main()
