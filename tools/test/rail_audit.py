#!/usr/bin/env python3
"""▮ 30.12.2026: боковые полосы вместо круга — ничто ни на что не налезает.
Без видеоурока: каждая страница каждого упражнения × размеры окна × размер текста. Окна видео подменяются (sdRingTop), как их задаёт meet.js.
Проверяется: упражнение не заходит на полосы и под окна видео; кнопки полос не налезают друг на друга и видны целиком; части упражнения не налезают друг на друга (lay.js scan); нет ошибок JS.
python3 tools/test/rail_audit.py <урок | *> [--sizes 1366x650,…] [--fs 1,1.6] [--vid 211,330] [--shots папка]"""
import sys, os, json, urllib.parse, argparse, glob
from playwright.sync_api import sync_playwright
HW = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap = argparse.ArgumentParser(); ap.add_argument("les", nargs="+"); ap.add_argument("--sizes", default="1920x1080,1440x900,1366x650,1093x520,780x371"); ap.add_argument("--fs", default="1,1.6,2.3"); ap.add_argument("--vid", default="0,211,330"); ap.add_argument("--shots", default="")
A = ap.parse_args(); MIME = {".html": "text/html", ".js": "application/javascript", ".css": "text/css", ".json": "application/json", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".mp3": "audio/mpeg"}
JS = r"""() => { document.getAnimations().forEach(a => { const t = a.effect && a.effect.getComputedTiming(); if (t && isFinite(t.endTime)) try { a.finish() } catch (e) { } }); const R = window.sdRing, bad = [], V = e => { if (!e.getClientRects().length) return null; const c = getComputedStyle(e); if (c.visibility === 'hidden' || +c.opacity < .05) return null; const r = e.getBoundingClientRect(); return r.width > 2 && r.height > 2 ? r : null };
 if (!R || !R.on || !R.flat) return ['полос нет']; const Q = s => [...document.querySelectorAll(s)], pg = document.querySelector('.page'), P = pg.getBoundingClientRect();
 if (pg.scrollWidth > pg.clientWidth + 3) bad.push('шире места: ' + (pg.scrollWidth - pg.clientWidth));
 if (P.left < R.x0 - 1 || P.right > R.x1 + 1 || P.top < R.y0 - 1) bad.push('упражнение вышло на полосу или под видео');
 R.card.querySelectorAll('.gm-lens, .gm-lens *').forEach(e => { if (e.closest('svg,.sd-gm-hv')) return; const r = V(e); if (r && (r.left < R.x0 - 2 || r.right > R.x1 + 2) && ![...e.children].length) bad.push('за полосу: ' + (e.className || e.tagName) + ' ' + Math.round(r.left - R.x0) + '/' + Math.round(R.x1 - r.right)) });
 const B = Q('.sd-rl .sd-gm-b,.sd-rl .sd-gm-rb,.sd-gm-bar>button,.sitebar [data-gs],.smn-pentab,.sd-rl .sd-tp-b').map(e => [e, V(e)]).filter(x => x[1]).filter(([e, r]) => { const b = e.closest('.sd-rl-m .sd-tp,.sd-rl-n'); if (!b) return true; const q = b.getBoundingClientRect(), cs = getComputedStyle(b); return r.top > q.top - 4 && r.bottom < q.bottom + 4 });
 const ic = (window.sdRailGeo || { d: {} }).d.ic; Q('.sd-rl .sd-gm-b,.sd-rl .sd-gm-rb,.sd-gm-bar>button,.sitebar [data-gs],.smn-pentab,.sd-rl .sd-tp-b').forEach(e => { if (e.offsetWidth && (Math.abs(e.offsetWidth - ic) > 1 || Math.abs(e.offsetHeight - ic) > 1)) bad.push('другой размер значка: ' + (e.title || e.textContent || e.className).slice(0, 24) + ' ' + e.offsetWidth + '×' + e.offsetHeight + ' вместо ' + ic) });
 if (/[👍📐↺🔒🔤]/u.test(Q('.sd-rl-n').map(e => e.textContent).join(''))) bad.push('убранный значок вернулся');
 for (let i = 0; i < B.length; i++) { const a = B[i][1]; if (a.left < -1 || a.right > innerWidth + 1 || a.top < -1 || a.bottom > innerHeight + 1) bad.push('кнопка за краем: ' + (B[i][0].title || B[i][0].textContent)); for (let j = i + 1; j < B.length; j++) { const b = B[j][1]; if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1) bad.push('кнопки: ' + (B[i][0].title || B[i][0].textContent).slice(0, 24) + ' × ' + (B[j][0].title || B[j][0].textContent).slice(0, 24)) } }
 const s = window.SdLay && window.SdLay.scan ? window.SdLay.scan() : null; if (s) for (const [p, c] of s.bad) bad.push([...c].join('+') + ': ' + (p.e.textContent || p.e.className || '').trim().slice(0, 30));
 return [...new Set(bad)] }"""
def main():
    les = sorted({os.path.basename(p.rstrip("/")) for x in A.les for p in glob.glob(os.path.join(HW, "" if x.endswith(".html") else "lessons", x))});      # урок — папкой, домашний тест — файлом .html
    tot = 0; n = 0
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for sz in A.sizes.split(","):
            W, H = map(int, sz.split("x")); ctx = br.new_context(viewport={"width": W, "height": H})
            def site(route):
                u = urllib.parse.urlparse(route.request.url); f = os.path.join(HW, urllib.parse.unquote(u.path[len("/homework/"):]) or "index.html")
                if os.path.isfile(f): route.fulfill(path=f, content_type=MIME.get(os.path.splitext(f)[1], "application/octet-stream"))
                else: route.fulfill(status=404, body="nf")
            ctx.route("**/*", lambda r: site(r) if r.request.url.startswith("http://localhost:8123/") else r.abort())
            ctx.add_init_script("localStorage.setItem('wr_ui_l','ru');")
            for l in les:
                for part in ((0,) if l.endswith(".html") else (1, 2, 3)):
                    url = l if not part else f"lessons/{l}/part{part}.html"
                    if not os.path.isfile(os.path.join(HW, url)): continue
                    pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160])); pg.goto("http://localhost:8123/homework/" + url)
                    try: pg.wait_for_function("window.sdRing && window.sdRing.on && window.SdLay", timeout=15000)
                    except Exception: print("✗", sz, l, part, "не собралось", errs[:2]); tot += 1; pg.close(); continue
                    pg.wait_for_timeout(500); N = pg.evaluate("__gm.groups.length")
                    for i in range(N):
                        pg.evaluate(f"__gm.go({i})"); pg.wait_for_timeout(950)
                        K = pg.evaluate(f"(__gm.groups[{i}].cks || [0]).length"); full = [(v, f) for v in A.vid.split(",") for f in A.fs.split(",")]
                        for k in range(K):
                            if k: pg.evaluate(f"__gm.ck({k})"); pg.wait_for_timeout(560)
                            for vid, fs in (full if not k else [full[len(full) // 2], full[-2 % len(full)]][: 1 + (len(full) > 1)]):
                                vv = max(0, min(int(vid), H - 170))
                                pg.evaluate("([v,f]) => { localStorage.setItem('sd_fs', f); window.sdRingTopT = v; sdRingFit() }", [vv, fs]); pg.wait_for_timeout(110); b = pg.evaluate(JS); n += 1
                                if b: pg.wait_for_timeout(2300); b = pg.evaluate(JS)      # въезд строк таблицы и реплик закончился
                                if b:
                                    tot += 1; num = pg.evaluate(f"__gm.groups[{i}].num || __gm.groups[{i}].kind"); print("✗", sz, l, f"ч{part}", num, f"стр {k + 1} видео {vv} текст {fs}:", "; ".join(b[:4]), flush=True)
                                    if A.shots: pg.screenshot(path=os.path.join(A.shots, f"{sz}_{l[:9]}_p{part}_{num}_{k}_{vv}_{fs}.png"))
                    if errs: tot += 1; print("✗ JS", sz, l, part, errs[:3])
                    pg.close()
            ctx.close()
        br.close()
    print(f"ИТОГ: видов {n}, с замечаниями {tot}"); return 1 if tot else 0
sys.exit(main())
