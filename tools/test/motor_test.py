#!/usr/bin/env python3
"""🎬 Таймер говорения (motor.js) и «Три дубля» 4 + 2 слова (mind.js), 30.12.2026.
   python3 tools/test/motor_test.py <урок> [ШxВ …]   — по умолчанию 1440x900 и 390x844. Код выхода 1 — есть ✗."""
import sys,os,threading,http.server,functools
from playwright.sync_api import sync_playwright
L=sys.argv[1]; Z=sys.argv[2:] or ['1440x900','390x844']; ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); bad=0
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('  ✓' if c else '  ✗',m,'' if c else x,flush=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*x): pass
    def do_GET(s):
        s.path=s.path.replace('/homework/','/',1)
        try: super().do_GET()
        except (BrokenPipeError,ConnectionResetError): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/homework/lessons/{L}/part3.html'
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    for z in Z:
        W,H=map(int,z.split('x')); print(z); c=b.new_context(viewport={'width':W,'height':H},is_mobile=W<600,has_touch=W<600); g=c.new_page(); er=[]; g.on('pageerror',lambda e:'ResizeObserver' in str(e) or er.append(str(e)[:160]))
        def go(n): g.evaluate("n=>{const m=window.__gm,i=m&&m.groups?m.groups.findIndex(x=>String(x.num)===n):-1;if(i>=0)m.go(i)}",n); g.wait_for_timeout(2200)
        g.goto(U); g.wait_for_timeout(5000); T=g.evaluate("()=>SdMotor.W.map(w=>[w.n,w.g])"); ck(bool(T),'таймер есть у заданий: '+', '.join(f'{n} — {s} с' for n,s in T))
        g.evaluate("()=>{window.__s=[];document.addEventListener('gm:send',e=>{if(e.detail.mot)window.__s.push(e.detail.mot)})}")
        ck(not any(n in ('3.0','3.5','3.14','3.15') for n,_ in T),'у 3.0, 3.5, 3.14 и 3.15 его нет',T)
        for n,s in T:
            go(n); B=g.locator('.sd-mot:visible'); ring=g.evaluate("()=>!!(window.sdRing&&sdRing.on)")
            if not B.count(): ck(False,f'{n}: кнопка видна'); continue
            B=B.first if ring else g.locator('.ex',has=g.locator('.num',has_text=n)).locator('.sd-mot').first
            B.scroll_into_view_if_needed(); hit=B.evaluate("e=>{const r=e.getBoundingClientRect(),x=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return r.top>=0&&r.bottom<=innerHeight+1&&(x===e||e.contains(x))}") if ring else True
            ck(hit,f'{n}: кнопка целиком на экране и ничем не закрыта'); B.evaluate('e=>e.click()'); g.wait_for_timeout(2300); t=B.inner_text().split('\n')[0]; ck(t in ('1','2','3'),f'{n}: время идёт',t); B.evaluate('e=>e.click()'); g.wait_for_timeout(300); d=B.inner_text(); ck('↺' in d,f'{n}: стоп — секунды и «заново»',d)
        s=g.evaluate("()=>window.__s"); ck(len(s)==2*len(T) and s[0]['on']==1 and s[1]['on']==0 and s[1]['s']>=1,'второму экрану уходят старт и стоп',s[:3])
        n0=T[0][0]; go(n0); g.evaluate("k=>document.dispatchEvent(new CustomEvent('gm:recv',{detail:{role:'s',mot:{k,on:1,s:7}}}))",n0+'|0'); g.wait_for_timeout(500); st=g.evaluate("()=>SdMotor.st()"); ck(st and st['k']==n0+'|0' and 7<=st['s']<=9,'старт собеседника виден у меня',st)
        g.evaluate("k=>document.dispatchEvent(new CustomEvent('gm:recv',{detail:{role:'s',mot:{k,on:0,s:12}}}))",n0+'|0'); g.wait_for_timeout(400); ck(g.evaluate("()=>SdMotor.st()") is None and '12' in g.locator('.sd-mot:visible').first.inner_text(),'стоп собеседника — его секунды')
        if g.locator('p.fx-takes').count():
            go('3.15'); n=g.locator('.mi-film i').count(); ck(1<=n<=3,f'3.15: пунктов {n}, не больше трёх')
            for i in range(n):
                a=g.locator('.mi-op:not(.ex) span').count(); x=g.locator('.mi-op.ex span').count(); ck(a<=4 and x<=2,f'3.15 · {i+1}: слов {a} + {x}'); g.locator('.mi-rec').evaluate('e=>e.click()'); g.wait_for_timeout(1300); ck(g.locator('.mi-op:not(.ex) span').count()==a,'слова видны, пока идёт время'); g.locator('.mi-rec').evaluate('e=>e.click()'); g.wait_for_timeout(300); g.locator('[data-a=next]').evaluate('e=>e.click()'); g.wait_for_timeout(500)
            ck(g.locator('.mi-bars u').count()==n,'итог: по строке на пункт')
        ck(not er,'ошибок JS нет',er[:3]); c.close()
print('с замечаниями:',bad); sys.exit(1 if bad else 0)
