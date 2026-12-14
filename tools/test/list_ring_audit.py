#!/usr/bin/env python3
"""⭕ Главная, «Уроки» (как преподаватель — видит все уроки), страница урока и «Экзамены» в круге:
карточки внутри круга, не налезают друг на друга и на кнопки ободка; листание по всем страницам; ошибок JS нет. Прежний текст: 📦 Архив в круге: на каждом размере, в каждом режиме (темы слов / грамматика / таблицы) и на каждой странице карточек —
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
LENS = r"""()=>{const a=document.querySelector('.ru-lens-el')||document.getElementById('app'); if(!document.documentElement.classList.contains('ru-lens')) return {lens:0};
 const W=innerWidth,H=innerHeight,cx=Math.round(W/2),cy=Math.round(H/2),band=window.SDR.bandFor(H),R=Math.floor(H/2)-1-band, out=[];
 for(const e of a.querySelectorAll('*')){ if(e.closest('.ru-mv')||!e.getClientRects().length) continue; const r=e.getBoundingClientRect(); if(r.width<4||r.height<4) continue;
   const cs=getComputedStyle(e); if(cs.visibility==='hidden'||+cs.opacity===0) continue; const own=[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())||/^(IMG|INPUT|TEXTAREA|BUTTON)$/.test(e.tagName); if(!own) continue;
   if(![[r.left,r.top],[r.right,r.top],[r.left,r.bottom],[r.right,r.bottom]].every(([x,y])=>(x-cx)**2+(y-cy)**2<=(R-1)**2)) out.push((e.className||e.tagName)+':'+(e.textContent||'').trim().slice(0,20)) }
 const z=+getComputedStyle(a).zoom||1; return {lens:1, out:out.slice(0,4), z:+z.toFixed(2)}}"""
probs = 0
PAGES = ["basket.html", "notes.html", "retell.html", "stats.html", "index.html", "index.html#hw", "lessons/de9_U3_Starter_2026-12-12/index.html", "lessons/epd2_B2_2026-12-12/index.html", "words/#/goethe"]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for W, H in SIZES:
        for lang in ("uk", "ru"):
            for u in PAGES:
                c = b.new_context(viewport={"width": W, "height": H}); c.route("**/*", route)
                c.add_init_script(f"localStorage.setItem('wr_ui_l','{lang}');localStorage.setItem('sd_acc', JSON.stringify({{nick:'teach',tok:'t1'}}));localStorage.setItem('sd_ist_teach','1');sessionStorage.clear()")
                pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
                pg.goto(BASE + u); n = 0
                try: pg.wait_for_selector(".arr-card,html.ru-lens", timeout=9000)
                except Exception: pass
                pg.wait_for_timeout(2500 if "#hw" in u else 1200)
                if not pg.query_selector(".arr"): probs += 1; print(f"✗ {W}x{H} {lang} {u}: нет круга"); c.close(); continue
                Lz = pg.evaluate(LENS)
                if Lz.get("lens"):
                    r = pg.evaluate(CHK); iss = r["bad"] + (["за кругом: " + ", ".join(Lz["out"])] if Lz["out"] else []) + ([f"мелко: zoom {Lz['z']}"] if Lz["z"] < .55 else [])
                    if iss: probs += 1; print(f"✗ {W}x{H} {lang} {u}: " + "; ".join(iss[:4]))
                    else: print(f"✓ {W}x{H} {lang} {u}: линза, zoom {Lz['z']}")
                    if errs: probs += 1; print("✗ JS:", errs[:3])
                    c.close(); continue
                for k in range(30):
                    pg.wait_for_timeout(500); r = pg.evaluate(CHK); out = pg.evaluate(IN); n += r["n"]
                    iss = r["bad"] + ([f"за кругом: карточки {out}"] if out else [])
                    if iss: probs += 1; print(f"✗ {W}x{H} {lang} {u} стр. {r['pg']}: " + "; ".join(iss[:4]))
                    nx = pg.query_selector(".arr-rb[data-pg='1']:not([disabled])")
                    if not nx: break
                    nx.click()
                if not n: probs += 1; print(f"✗ {W}x{H} {lang} {u}: нет карточек")
                else: print(f"✓ {W}x{H} {lang} {u}: {n} карточек, стр. {r['pg']}")
                if errs: probs += 1; print("✗ JS:", errs[:3])
                c.close()
    b.close()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
