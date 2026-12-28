"""🎯 1.0 «Сегодня я смогу» — тест по новой теме (p.fx-three; REGELN, раздел 5): три варианта, неверный краснеет, верный зеленеет, остальные пропадают.
python3 tools/test/three_test.py W H [mob] /tmp/папка lessons/…/part1.html"""
import sys,threading,http.server,functools,os,json
from playwright.sync_api import sync_playwright
RT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); sys.path.insert(0,os.path.join(RT,'tools')); import lesson_check as LC
A=sys.argv[1:]; W,H=int(A[0]),int(A[1]); F=set(A[2:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); P=next(a for a in A if a.startswith('lessons/')); bad=0; SL=P.split('/')[1]
K=[z['a'] for z in LC.decode(json.load(open(os.path.join(RT,'lessons',SL,'check.json'),encoding='utf-8')),SL)['ex']['1.0']['a']]
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=RT)); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200]))
    g.goto(U+P+('' if 'list' in F else '?play=1'),wait_until='domcontentloaded'); g.wait_for_timeout(5000)
    g.evaluate("()=>{const ex=document.querySelector('p.fx-three').closest('.ex'),m=window.__gm;const k=m&&m.groups?m.groups.findIndex(x=>x.el===ex):-1;if(k>=0&&m.go)m.go(k);else ex.scrollIntoView()}"); g.wait_for_timeout(2500)
    I=g.locator('p.fx-three'); ck(I.count()==len(K),'пунктов столько же, сколько ответов',(I.count(),len(K)))
    for i,a in enumerate(K):
        g.evaluate("i=>{const e=document.querySelectorAll('p.fx-three')[i],m=window.__gm,G=m&&m.groups&&m.groups[m.cur!==undefined?m.cur:0];if(G&&G.cks&&m.ck){const k=G.cks.findIndex(c=>[].concat(c.els||c.ps||c||[]).some(x=>x===e||x&&x.contains&&x.contains(e)));if(k>=0)m.ck(k)}}",i); g.wait_for_timeout(700)
        q=I.nth(i); o=q.locator('.ia-opt'); t=[z.strip() for z in o.all_text_contents()]; ck(len(t)==3 and t.count(a)==1,f'п. {i+1}: три варианта, верный один',t); r=t.index(a); w=(r+1)%3
        if not o.nth(w).is_visible(): print(f'  п. {i+1} не на экране — нажимаю программно')
        cl=lambda j:o.nth(j).click(timeout=4000) if o.nth(j).is_visible() else o.nth(j).evaluate('e=>e.click()')
        if i==0: g.screenshot(path=f'{D}/{W}_0.png')
        cl(w); g.wait_for_timeout(600); ck('sd-pk-bad' in q.get_attribute('class') and 'sd-pk-ok' not in q.get_attribute('class'),f'п. {i+1}: неверное — красное')
        if i==0: g.screenshot(path=f'{D}/{W}_1.png')
        cl(r); g.wait_for_timeout(2600 if i==0 else 700); ck('sd-pk-ok' in q.get_attribute('class'),f'п. {i+1}: верное — зелёное'); ck(o.nth(w).evaluate("e=>getComputedStyle(e).display")=='none',f'п. {i+1}: неверные пропали')
        if i==0: g.screenshot(path=f'{D}/{W}_2.png')
    g.screenshot(path=f'{D}/{W}_3.png'); ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),'нет бокового сдвига'); ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}',P,W); b.close()
sys.exit(bad>0)
