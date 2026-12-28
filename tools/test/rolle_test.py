"""🎭 «Разговор по шагам» (3.2, 3.7 — mind.js, p.fx-rolle; REGELN, раздел 9): говорит собеседник, его реплика остаётся на экране, ученик отвечает; вопросы о содержании — после разговора.
python3 tools/test/rolle_test.py chromium|webkit W H [mob] /tmp/папка [адрес части] [ветка 0|1] [номер карточки]"""
import sys,threading,http.server,functools,os,re
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); bad=0
P=next((a for a in A if a.startswith('lessons/')),'lessons/de82_U15_B1_2026-12-23/part3.html'); CY=re.compile('[а-яіїєґ]',re.I); Z=[a for a in A[3:] if a.isdigit()]; BR=Z[0] if Z else '0'; I=int(Z[1]) if len(Z)>1 else 0
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1
    if not c or '-v' in F: print('✓' if c else '✗',m,x if not c else '',flush=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F,reduced_motion=None if 'anim' in F else 'reduce'); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200]) if 'access control' not in str(e) else None); n=f'{D}/{E[0]}{W}_{BR}'
    g.goto(U+P,wait_until='domcontentloaded'); R=f'[data-k=d{I}] .mi-ro '; g.wait_for_timeout(4500)
    g.evaluate("i=>{const ex=document.querySelectorAll('p.fx-rolle')[i].closest('.ex'),m=window.__gm;const k=m&&m.groups?m.groups.findIndex(x=>x.el===ex):-1;if(k>=0&&m.go)m.go(k);else ex.scrollIntoView()}",I); g.wait_for_selector(R,state='attached',timeout=40000); g.wait_for_timeout(2500); k=[0]
    q=lambda: g.locator(R+'.rb').inner_text().replace('\n',' | ')
    def shot(): g.screenshot(path=f'{n}_{k[0]}.png'); k[0]+=1
    ST=g.evaluate("i=>[...document.querySelectorAll('p.fx-rolle')[i].querySelectorAll('.fx-rs')].map(x=>{const c=x.cloneNode(true);c.querySelectorAll('.emo,.au,.au-w').forEach(y=>y.remove());return{k:x.dataset.k,on:x.dataset.on,m:x.dataset.m||'',y:x.dataset.y,a:(x.dataset.a||'').split(';')[0],src:x.dataset.src,l:x.dataset.l,t:c.textContent.replace(/\\s+/g,' ').trim()}})",I)
    ck(g.locator(R).is_visible(),'карточка видна'); ck(not CY.search(q()),'начало на изучаемом языке',q()); shot(); g.locator(R+'.rb [data-a=fwd]').click(); g.wait_for_timeout(1000)
    L=[s for s in ST if s['on'] in (None,BR)]; last=''; inq=0; seen=set()
    for i,s in enumerate(L):
        if s['k'] in ('quiz','write') and not inq: inq=1; ck('🧠' in q(),'после разговора — «Что ты запомнил?»',q()); shot(); g.locator(R+'.rt [data-a=fwd]').click(); g.wait_for_timeout(900)
        ck(not CY.search(q()),f"шаг {i+1} {s['k']}: без языка ученика",q()); new=s['k'] not in seen; seen.add(s['k'])
        if s['k']=='hear':
            last=s['t']; new and shot()
            if L[i+1]['k'] in ('ask','pick'): g.wait_for_selector(R+'.rz',timeout=40000); g.wait_for_timeout(500)      # после реплики очередь ученика приходит сама
            else: g.locator(R+'.rt [data-a=fwd]').click(); g.wait_for_timeout(700)
            continue
        if s['k'] in ('ask','pick'):
            ck(last[:18] in q().replace(' | ',' ') or last=='','на экране — реплика собеседника',q()+' // '+last)
        if s['k']=='ask':
            ck(s['m'] not in q(),'образца не видно',q()); h=g.locator(R+'[data-a=hint]'); new and shot()
            h.click(); g.wait_for_timeout(400); ck(s['m'] not in q() and '…' in q(),'💡 — начала фраз',q()); new and shot(); h.click(); g.wait_for_timeout(400); ck(s['m'] in q(),'💡💡 — целая фраза',q()); new and shot(); h.click(); g.wait_for_timeout(250); ck(s['m'] not in q(),'💡 — спрятать')
            g.locator(R+'[data-a=said]').click(); g.wait_for_timeout(900); continue
        if s['k'] in ('quiz','pick'): new and shot(); g.locator(R+f"[data-o=\"{s['y'] if s['k']=='quiz' else BR}\"]").click()
        elif s['k']=='write': shot(); g.locator(R+'input').fill(s['a']); g.keyboard.press('Enter')
        elif s['k']=='end': shot(); break
        else: g.locator(R+'.rt [data-a=fwd]').click()
        g.wait_for_timeout(1900 if s['k'] in ('quiz','pick','write') else 900)
    ks=[s['k'] for s in L]; ck(max([i for i,x in enumerate(ks) if x=='hear'])<min([i for i,x in enumerate(ks) if x in('quiz','write')] or [99]),'вопросы — после разговора',ks)
    ck(g.locator(R+('.ro button' if L[-1]['l'] else '.rl span')).count()>=3,'итог',q())
    ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),'нет бокового сдвига'); ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}',P,BR); b.close()
sys.exit(bad>0)
