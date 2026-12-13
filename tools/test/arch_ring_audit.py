#!/usr/bin/env python3
"""📦 Архив в круге: на каждом размере, в каждом режиме (темы слов / грамматика / таблицы) и на каждой странице карточек —
все карточки внутри круга (овала), не налезают друг на друга и на кнопки ободка, кнопки ободка не налезают друг на друга; ошибок JS нет.
Плюс: выбор темы → карточки выбора; подборка (archive.html?x=…) открывается кругом play.js.
Запуск: python3 tools/test/arch_ring_audit.py [репо] [WxH,...]"""
import os, sys, mimetypes, functools
print = functools.partial(print, flush=True)
from playwright.sync_api import sync_playwright
REPO = sys.argv[1] if len(sys.argv) > 1 else "."
SIZES = [tuple(map(int, s.split("x"))) for s in (sys.argv[2] if len(sys.argv) > 2 else "1440x900,1920x1080,1280x720").split(",")]
BASE = "http://site.test/homework/"
def route(r):
    u = r.request.url
    if u.startswith(BASE):
        q = u[len(BASE):].split("?")[0].split("#")[0]; p = os.path.join(REPO, q + "index.html" if q == "" or q.endswith("/") else q)
        if os.path.isfile(p): return r.fulfill(path=p, content_type=mimetypes.guess_type(p)[0] or "application/octet-stream")
        return r.fulfill(status=404, body="nf")
    if "script.google.com" in u: return r.fulfill(status=200, body="{}", headers={"content-type": "application/json"})
    return r.abort()
CHK = r"""()=>{const R=[...document.querySelectorAll('.arr-card')].map(e=>e.getBoundingClientRect()), B=[...document.querySelectorAll('.arr-rb')].map(e=>e.getBoundingClientRect());
 const W=innerWidth,H=innerHeight; const g=(()=>{const a=document.querySelector('.arr-art'); if(!a) return null; return a.getBoundingClientRect()})();
 const ov=(a,b,m)=>a.left<b.right-m&&a.right>b.left+m&&a.top<b.bottom-m&&a.bottom>b.top+m, bad=[];
 R.forEach((a,i)=>{R.forEach((b,j)=>{if(j>i&&ov(a,b,1)) bad.push('карточки '+i+'/'+j)}); B.forEach((b,j)=>{if(ov(a,b,2)) bad.push('карточка '+i+' на кнопке '+j)}); if(a.left<0||a.top<0||a.right>W||a.bottom>H) bad.push('карточка '+i+' за экраном')});
 B.forEach((a,i)=>B.forEach((b,j)=>{if(j>i&&ov(a,b,3)) bad.push('кнопки '+i+'/'+j)}));
 return {n:R.length, bad, pg:(document.querySelector('.arr-pgl')||{}).textContent||'1 / 1'}}"""
IN = r"""()=>{const s=document.querySelector('.arr-lab path'); const cards=[...document.querySelectorAll('.arr-card')]; if(!cards.length) return [];
 const W=innerWidth,H=innerHeight,cx=Math.round(W/2),cy=Math.round(H/2),band=window.SDR.bandFor(H),R=Math.floor(H/2)-1-band;
 const sl=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--sd-sl'))||210, q=Math.max(1,Math.min(1.25,(W/2-sl-16-band)/R)), Rx=Math.round(R*q);
 const inE=(x,y)=>((x-cx)/(Rx-2))**2+((y-cy)/(R-2))**2<=1, out=[];
 cards.forEach((c,i)=>{const r=c.getBoundingClientRect(); if(![[r.left,r.top],[r.right,r.top],[r.left,r.bottom],[r.right,r.bottom]].every(p=>inE(p[0],p[1]))) out.push(i)}); return out}"""
probs = 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for W, H in SIZES:
        for lang in ("uk", "ru"):
            c = b.new_context(viewport={"width": W, "height": H}); c.route("**/*", route)
            c.add_init_script(f"localStorage.setItem('wr_ui_l','{lang}');sessionStorage.clear()")
            pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
            pg.goto(BASE + "archive.html"); pg.wait_for_timeout(2000)
            for m in ("th", "gr", "rl"):
                pg.click(f".arr-rb[data-m='{m}']"); pg.wait_for_timeout(900)
                for k in range(12):
                    pg.wait_for_timeout(650); r = pg.evaluate(CHK); out = pg.evaluate(IN)
                    iss = r["bad"] + ([f"за кругом: карточки {out}"] if out else [])
                    if iss: probs += 1; print(f"✗ {W}x{H} {lang} {m} стр. {r['pg']}: " + "; ".join(iss[:4]))
                    nx = pg.query_selector(".arr-rb[data-pg='1']:not([disabled])")
                    if not nx: break
                    nx.click()
                print(f"✓ {W}x{H} {lang} {m}: до стр. {r['pg']}")
            pg.click(".arr-rb[data-m='th']"); pg.wait_for_timeout(700); pg.click(".arr-card[data-i='0']"); pg.wait_for_timeout(900)
            r = pg.evaluate(CHK); iss = r["bad"]
            if not r["n"] or iss: probs += 1; print(f"✗ {W}x{H} {lang} выбор темы: {r['n']} карточек; " + "; ".join(iss[:3]))
            pg.click(".arr-card[data-i='0']"); pg.wait_for_timeout(3500)
            st = pg.evaluate("({ring: !!(window.sdRing&&sdRing.on), g: window.__gm? __gm.groups.length:0, ia: !!(window.__ia&&__ia.ready), x: location.search})")
            if not (st["g"] and st["ia"]): probs += 1; print(f"✗ {W}x{H} {lang} подборка: {st}")
            else: print(f"✓ {W}x{H} {lang} подборка {st}")
            if errs: probs += 1; print("✗ JS:", errs[:3])
            c.close()
    b.close()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
