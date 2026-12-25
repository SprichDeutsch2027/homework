#!/usr/bin/env python3
"""📐 Проверка раскладки урока на экранах учеников (25.12.2026): открывает части в «видеоуроке» (окна видео внутри круга) и проходит все пункты.
   python3 tools/test/layout_audit.py <урок> [part1 …] [--webkit] [--sizes 1366x650,1280x640] [--raw] [--shots DIR]
   Меряет тот же контролёр, что работает у ученика (lay.js, window.SdLay.scan): hit — части налезли, out — за кругом, vid — под окнами видео, btn — под кнопками.
   Для «Собери» смотрит три состояния: пусто, половина, собрано. --raw — без самопочинки (что было бы без контролёра). Код выхода 1 — остались ошибки."""
import sys,os,threading,http.server,functools,argparse
from playwright.sync_api import sync_playwright
ap=argparse.ArgumentParser(); ap.add_argument('lesson'); ap.add_argument('parts',nargs='*'); ap.add_argument('--webkit',action='store_true'); ap.add_argument('--raw',action='store_true'); ap.add_argument('--shots'); ap.add_argument('--sizes',default='1366x650,1280x640,1536x730,1440x790')
a=ap.parse_args(); ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); PG=a.parts or [f'part{i}' for i in (1,2,3) if os.path.exists(f'{ROOT}/lessons/{a.lesson}/part{i}.html')]
FAKE='''<!DOCTYPE html><body style="margin:0"><iframe id=f src="lessons/%s/%s.html" style="border:0;position:fixed;inset:0;width:100vw;height:100vh"></iframe><div id=a class=v></div><div id=b class=v></div><style>.v{position:fixed;background:#345c;border-radius:14px}</style><script>
const fr=document.getElementById("f"),gap=8;let last="";
setInterval(()=>{const fw=fr.contentWindow,rg=fw&&fw.sdRing;if(!rg||!rg.on)return;const m=12,Ai=rg.Rx-m,Bi=rg.R-m,cy=rg.cy,IC=[],hIn=ww=>Math.round(Math.min(ww*.75,innerHeight*.3)),wMax=Math.round(Math.min(300,innerWidth*.21)*1.3);let S=-1;
for(const f of [.04,.14,.26,.38,.5])for(let ww=wMax;ww>=120;ww-=6){const k=(ww+gap/2)/Ai;if(k>=.96)continue;const yT=Math.round(cy-Bi*Math.sqrt(1-k*k)+6),h=hIn(ww);if(yT+h<=cy-rg.R*f){if(!IC.length||IC[IC.length-1].w-ww>=12){IC.push({w:ww,y:yT,h});if(f===.5)S=IC.length-1}break}}
const inn=IC[Math.max(0,Math.min(IC.length-1,+rg.vk||0))];if(!inn)return;const s=IC.map(c=>Math.round(c.y+c.h+8)+":"+(2*c.w+gap)).join(",");
if(s!==last){last=s;fw.sdRingInS=S;fw.sdRingTop=150;fw.sdRingTopW=600;fw.sdRingInTop=inn.y+inn.h+8;fw.sdRingInW=2*inn.w+gap;fw.sdRingInC=s;fw.document.dispatchEvent(new CustomEvent("mt:top"))}
a.style.cssText=`left:${rg.cx-inn.w-4}px;top:${inn.y}px;width:${inn.w}px;height:${inn.h}px`;b.style.cssText=`left:${rg.cx+4}px;top:${inn.y}px;width:${inn.w}px;height:${inn.h}px`},300)</script>'''
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*x): pass
    def do_GET(s):
        if s.path.startswith('/homework/meet.html'):
            b=(FAKE%(a.lesson,s.path.split('p=')[1])).encode(); s.send_response(200); s.send_header('Content-Type','text/html; charset=utf-8'); s.end_headers(); s.wfile.write(b); return
        s.path=s.path.replace('/homework/','/',1)
        try: super().do_GET()
        except (BrokenPipeError,ConnectionResetError): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/homework/'
SCAN="()=>{const s=window.SdLay&&SdLay.scan();return s?{c:s.c,fs:s.fs,on:s.on,n:s.P.length,vk:(window.sdRing||{}).vk,bad:[...s.bad].slice(0,4).map(([p,c])=>[...c].join('+')+' '+p.k+' «'+(p.e.textContent||'').trim().slice(0,24)+'»')}:null}"
bad=tot=0; small={}
with sync_playwright() as p:
    b=p.webkit.launch() if a.webkit else p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None,args=['--no-sandbox'])
    for size in a.sizes.split(','):
        W,H=map(int,size.split('x'))
        for pg in PG:
            c=b.new_context(viewport={'width':W,'height':H}); g=c.new_page(); er=[]; g.on('pageerror',lambda e:'ResizeObserver loop' in str(e) or er.append(str(e)[:160])); g.goto(U+'meet.html?p='+pg)
            if a.raw: g.add_init_script("window.__layraw=1")
            g.wait_for_timeout(5000); F=[f for f in g.frames if f'/{pg}.html' in f.url][0]; 
            try: F.wait_for_function("()=>window.__gm&&window.__gm.groups&&window.SdLay",timeout=12000)
            except Exception: print(f'  · {size} {pg}: страница без круга — пропущено'); c.close(); continue
            if a.raw: F.evaluate("()=>{__gm.lay.heal=()=>''}")
            for i,num in enumerate(F.evaluate("__gm.groups.map(x=>String(x.num))")):
                F.evaluate("i=>__gm.go(i)",i); g.wait_for_timeout(1700); k=0; n=F.evaluate("()=>{const g=__gm.groups[__gm.std.cur()];return g.cks?g.cks.length:1}")
                while k<n:
                    if k: F.evaluate("k=>__gm.ck(k)",k); g.wait_for_timeout(1300)
                    B=F.evaluate("()=>document.querySelectorAll('.gm-show .ia-build').length&&[...document.querySelectorAll('.gm-show .ia-parts .ia-chip')].filter(x=>x.getClientRects().length).length")
                    for st in ([0,1,2] if B else [0]):
                        if st: F.evaluate("([s,n])=>{const v=[...document.querySelectorAll('.gm-show .ia-parts .ia-chip')].filter(x=>x.getClientRects().length);v.slice(0,s===1?Math.ceil(n/2):99).forEach(x=>x.click())}",[st,B]); g.wait_for_timeout(1300)
                        r=F.evaluate(SCAN); t=0
                        while r and r['c'] and t<9 and not a.raw: g.wait_for_timeout(1000); r=F.evaluate(SCAN); t+=1
                        if r and r['c'] and a.raw: g.wait_for_timeout(600); r=F.evaluate(SCAN)
                        tot+=1
                        if r and r['c']: bad+=1; print(f"  ✗ {size} {pg} {num} · {k+1}/{n}{['',' · половина',' · собрано'][st]}: {r['c']} шрифт {r['fs']} · {r['bad']}",flush=True)
                        elif t: print(f"  ~ {size} {pg} {num} · {k+1}: исправлено за {t} с, шрифт {r['fs']}, окна {r['vk']}",flush=True)
                        if r and r['fs']: small[r['fs']]=small.get(r['fs'],[])+[f'{size} {pg} {num}']
                        if a.shots and r and r['c']: os.makedirs(a.shots,exist_ok=True); g.screenshot(path=f"{a.shots}/{size}_{pg}_{num}_{k+1}_{st}.png")
                    k+=1; n=F.evaluate("()=>{const g=__gm.groups[__gm.std.cur()];return g.cks?g.cks.length:1}")
            if er: bad+=1; print('  ✗ ошибки JS',size,pg,er[:3])
            c.close()
print(f"Проверено видов: {tot} · с замечаниями: {bad}"+(f" · самый мелкий шрифт {min(small)} px ({small[min(small)][0]})" if small else '')); sys.exit(1 if bad else 0)
