#!/usr/bin/env python3
"""Аудит игрового круга (play.js) по ВСЕМ урокам с игровым режимом (дата урока ≥ 2026-12-12) — гонять перед каждой выкладкой правок круга.
Для каждого упражнения каждой части в нескольких размерах окна проверяет:
  • ничего видимое (рамки, подложки, текст, картинки) не выходит за овал круга;
  • нет «аварийного» мелкого масштаба (z ≤ 0.74 — подбор не нашёл раскладку);
  • содержимое не уехало за экран;
  • нет ошибок JS.
Запуск:  python3 tools/test/ring_audit.py [/путь/к/репо] [фильтр-урока] [ширинаxвысота,...]
Нужны: playwright (python), /usr/bin/google-chrome. Файлы отдаются с диска (сеть не нужна)."""
import os, sys, re, glob, mimetypes, functools
print = functools.partial(print, flush=True)
from playwright.sync_api import sync_playwright
REPO = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FLT = sys.argv[2] if len(sys.argv) > 2 else ""
SIZES = [tuple(map(int, s.split("x"))) for s in (sys.argv[3] if len(sys.argv) > 3 else "1440x900,1920x1080,1280x720").split(",")]
BASE = "http://site.test/homework/"
def route(r):
    u = r.request.url
    if u.startswith(BASE):
        p = u[len(BASE):].split("?")[0].split("#")[0]
        if p == "" or p.endswith("/"): p += "index.html"
        f = os.path.join(REPO, p)
        if os.path.isfile(f): return r.fulfill(path=f, headers={"content-type": mimetypes.guess_type(f)[0] or "application/octet-stream"})
        return r.fulfill(status=404, body="nf")
    if "script.google.com" in u: return r.fulfill(status=200, body="{}", headers={"content-type": "application/json"})
    return r.abort()
pages = []
for d in sorted(glob.glob(os.path.join(REPO, "lessons", "*"))):
    m = re.search(r"_(\d{4}-\d{2}-\d{2})(?:_\d+)?$", d)
    if not m or m.group(1) < "2026-12-12" or FLT not in d: continue
    for f in sorted(glob.glob(os.path.join(d, "part*.html"))): pages.append(os.path.relpath(f, REPO))
JS = r"""()=>{const R=window.sdRing, g=document.querySelector('.gm-card')||document.querySelector('.gm-show'); if(!R||!R.on||!g) return {skip:1};
 const W=innerWidth,H=innerHeight, m=2, inE=(x,y)=>((x-R.cx)/(R.Rx-m))**2+((y-R.cy)/(R.R-m))**2<=1, bad=[], off=[];
 for (const e of g.querySelectorAll('*')) { if (e.closest('svg') || !e.getClientRects().length) continue; const r=e.getBoundingClientRect(); if (r.width<3||r.height<3) continue;
   const cs=getComputedStyle(e); if (cs.visibility==='hidden' || +cs.opacity===0) continue;
   const seen=(parseFloat(cs.borderTopWidth)>0&&cs.borderTopStyle!=='none')||(parseFloat(cs.borderLeftWidth)>0&&cs.borderLeftStyle!=='none')||cs.backgroundColor!=='rgba(0, 0, 0, 0)'||cs.backgroundImage!=='none'
     ||[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())||/^(IMG|CANVAS|INPUT|TEXTAREA|BUTTON|VIDEO)$/.test(e.tagName);
   if (!seen) continue; const tag=(e.getAttribute('class')||e.tagName).slice(0,28);
   if (r.bottom<0||r.top>H||r.right<0||r.left>W) { off.push(tag); continue }
   if (![[r.left,r.top],[r.right,r.top],[r.left,r.bottom],[r.right,r.bottom]].every(p=>inE(p[0],p[1]))) bad.push(tag+'@'+Math.round(r.left)+','+Math.round(r.top)+' '+Math.round(r.width)+'x'+Math.round(r.height)) }
 const h=g.querySelector('h2 .num');
 /* пусто? — есть ли хоть что-то видимое (непрозрачное) внутри круга: текст, картинка, поле, карточка */
 const op=e=>{let o=1; for(let x=e;x&&x!==document.body;x=x.parentElement) o*=+getComputedStyle(x).opacity; return o};
 let seen=0; for (const e of g.querySelectorAll('*')) { if (!e.getClientRects().length) continue; const r=e.getBoundingClientRect(); if (r.width<4||r.height<4||r.bottom<0||r.top>H) continue;
   const cs=getComputedStyle(e); const vis=[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())||/^(IMG|CANVAS|INPUT|TEXTAREA|VIDEO)$/.test(e.tagName)||(cs.backgroundImage!=='none'&&r.width>40);
   if (vis && cs.visibility!=='hidden' && op(e)>.5) { seen++; if (seen>2) break } }
 return {n:h?h.textContent:'?', z:R.z, bad:bad.slice(0,4), nb:bad.length, off:off.slice(0,3), no:off.length, empty:seen===0} }"""
# дождаться конца конечных анимаций (появление, поворот «колеса»), чтобы мерить итог, а не середину движения
WAIT = """async()=>{for(let k=0;k<30;k++){const A=document.getAnimations().filter(a=>{const t=a.effect&&a.effect.getComputedTiming();return t&&isFinite(t.endTime)&&a.playState==='running'});
 if(!A.length)break; await new Promise(r=>setTimeout(r,120))} await new Promise(r=>setTimeout(r,200))}"""
probs = 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for (W, H) in SIZES:
        c = b.new_context(viewport={"width": W, "height": H}); c.route("**/*", route)
        c.add_init_script("try{localStorage.setItem('wr_ui_l','ru');localStorage.removeItem('sd_fx')}catch(e){}")
        pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        for pp in pages:
            errs.clear()
            try:
                pg.goto(BASE + pp + "?play=1"); pg.wait_for_timeout(1800)
                n = pg.evaluate("()=>window.__gm&&window.__gm.groups?window.__gm.groups.length:0")
            except Exception as e: print(f"!! {W}x{H} {pp}: {e}"); probs += 1; continue
            if not n: print(f"-- {W}x{H} {pp}: нет игрового режима"); continue
            for i in range(n):
                pg.evaluate(f"()=>window.__gm.go({i})"); pg.wait_for_timeout(450)
                pg.evaluate(WAIT)
                nck = pg.evaluate(f"()=>{{const g=window.__gm.groups[{i}];return g.cks?g.cks.length:1}}")
                for k in range(nck):
                  if k: pg.evaluate(f"()=>window.__gm.ck({k})"); pg.wait_for_timeout(200); pg.evaluate(WAIT)
                  r = pg.evaluate(JS)
                  if r.get("skip"):
                    nm = pg.evaluate(f"()=>{{const g=window.__gm.groups[{i}];return g.num+(g.sheet?' (лист экзамена)':'')}}"); print(f"   {W}x{H} {pp} {nm}: обычной карточкой"); break
                  issues = []
                  if r["empty"]: issues.append("ПУСТО")
                  if r["nb"]: issues.append(f"за кругом {r['nb']}: {r['bad']}")
                  if r["z"] <= .74: issues.append(f"мелко z={r['z']}")
                  if r["no"]: issues.append(f"за экраном {r['no']}: {r['off']}")
                  if issues: probs += 1; print(f"✗ {W}x{H} {pp} {r['n']} кусок {k+1}/{nck}: " + " · ".join(issues))
            if errs: probs += 1; print(f"✗ {W}x{H} {pp} JS: {errs[:3]}")
        c.close()
    b.close()
print(f"\nстраниц: {len(pages)} · размеров: {len(SIZES)} · проблем: {probs}")
sys.exit(1 if probs else 0)
