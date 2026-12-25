"""🎭 «Разговор по шагам» (mind.js, p.fx-rolle): надписи на изучаемом языке, образец — только под 💡, ползунок громкости.
python3 tools/test/rolle_test.py chromium|webkit W H [mob] /tmp/папка [адрес части]"""
import sys,threading,http.server,functools,os,re
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); bad=0
P=next((a for a in A if a.startswith('lessons/')),'lessons/de82_U15_B1_2026-12-23/part3.html'); CY=re.compile('[а-яіїєґ]',re.I)
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200]) if 'access control' not in str(e) else None); n=f'{D}/{E[0]}{W}'
    g.goto(U+P,wait_until='domcontentloaded'); R='[data-k=r0] .mi-ro '; g.wait_for_selector(R,state='attached',timeout=40000); g.wait_for_timeout(3500); k=[0]
    q=lambda: g.locator(R+'.rb').inner_text().replace('\n',' | ')
    def shot(): g.screenshot(path=f'{n}_{k[0]}.png'); k[0]+=1
    ST=g.evaluate("[...document.querySelector('p.fx-rolle').querySelectorAll('.fx-rs')].map(x=>({k:x.dataset.k,on:x.dataset.on,m:x.dataset.m||'',y:x.dataset.y,a:(x.dataset.a||'').split(';')[0]}))")
    ck(g.locator(R).is_visible(),'карточка видна'); ck(not CY.search(q()),'начало на изучаемом языке',q()); shot(); g.locator(R+'.rb [data-a=fwd]').click(); g.wait_for_timeout(1000)
    for br in ('0',):
        L=[s for s in ST if s['on'] in (None,br)]; first=1
        for i,s in enumerate(L):
            at=lambda: g.evaluate("()=>{const p=document.querySelector('[data-k=r0]');return p.querySelector('.rb').innerText}")
            ck(not CY.search(q()),f"шаг {i+1} {s['k']}: без языка ученика",q())
            if s['k']=='ask':
                ck(s['m'] not in q(),'образца не видно',q()); h=g.locator(R+'[data-a=hint]'); 
                if first: g.wait_for_timeout(2500); ck(s['m'] not in q(),'сам не появился'); shot()
                h.click(); g.wait_for_timeout(500); ck(s['m'] not in q() and '…' in q(),'💡 — начала фраз',q()); first and shot(); h.click(); g.wait_for_timeout(500); ck(s['m'] in q(),'💡💡 — целая фраза',q()); first and shot(); h.click(); g.wait_for_timeout(300); ck(s['m'] not in q(),'💡 — спрятать'); first=0
                g.locator(R+'[data-a=said]').click(); g.wait_for_timeout(900); ck(s['m'] not in q(),'после «✓» образца нет',q()); continue
            if s['k'] in ('quiz','pick'): g.locator(R+f"[data-o=\"{s['y'] if s['k']=='quiz' else br}\"]").click()
            elif s['k']=='write': g.locator(R+'input').fill(s['a']); g.keyboard.press('Enter')
            elif s['k']=='end': shot(); break
            else:
                if s['k']=='hear' and i<8: g.wait_for_timeout(900); shot()
                g.locator(R+'.rt [data-a=fwd]').click()
            g.wait_for_timeout(1800 if s['k'] in ('quiz','pick','write') else 900)
    ck(g.locator(R+'.rl span').count()==4,'итог')
    ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),'нет бокового сдвига'); ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
sys.exit(bad>0)
