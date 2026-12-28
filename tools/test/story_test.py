"""📖 «История из картинок» (3.6–3.9 — mind.js, p.fx-story; REGELN, раздел 10): вопрос → рассказ с пропусками → плёнка.
python3 tools/test/story_test.py W H [mob] /tmp/папка lessons/…/part3.html"""
import sys,threading,http.server,functools,os,re
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; W,H=int(A[0]),int(A[1]); F=set(A[2:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); P=next(a for a in A if a.startswith('lessons/')); bad=0
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1
    if not c or '-v' in F: print('✓' if c else '✗',m,x if not c else '',flush=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200]))
    g.goto(U+P,wait_until='domcontentloaded'); g.wait_for_timeout(4500); R='[data-k=s0] .mi-sy '
    go="()=>{const ex=document.querySelector('p.fx-story').closest('.ex'),m=window.__gm;const k=m&&m.groups?m.groups.findIndex(x=>x.el===ex):-1;if(k>=0&&m.go)m.go(k);else ex.scrollIntoView()}"
    g.evaluate(go); g.wait_for_selector(R,state='attached',timeout=30000); g.wait_for_timeout(2500); k=[0]
    def shot(): g.screenshot(path=f'{D}/{W}_{k[0]}.png'); k[0]+=1
    n=g.evaluate("()=>document.querySelectorAll('p.fx-story .fx-sc').length"); own=0
    for i in range(n):
        ck(g.locator(R+'.tx').count()==0 and g.locator(R+'.rq').inner_text().strip().endswith('?'),f'сцена {i+1}: сначала только вопрос'); i==0 and shot(); g.locator(R+'.rb [data-a=fwd]').click(); g.wait_for_timeout(1300)
        ck(g.locator(R+'.tx mark').count()>=1,f'сцена {i+1}: шаблоны выделены'); m=g.locator(R+'.tx button').count(); ck(m>=1 and g.locator(R+'.rb [data-a=fwd]').count()==0,'пропуски есть, дальше — после них'); i==0 and shot()
        for q in range(m):
            if i==1 and q==0: g.locator(R+'[data-o=w]').click(); g.wait_for_timeout(300); shot(); g.locator(R+'input').fill('Test'); g.keyboard.press('Enter'); own=1
            else: g.locator(R+f'[data-o="{(q+i)%3}"]').click()
            g.wait_for_timeout(900); i==0 and q==0 and shot()
        ck(g.locator(R+'.sc b.q').count()==0,'картинка собрана'); i in(0,2) and shot(); g.locator(R+'.rb [data-a=fwd]').click(); g.wait_for_timeout(1000)
    ck(g.locator(R+'.fi button').count()==n,'плёнка из сцен'); g.wait_for_timeout(1800); shot(); g.locator(R+'.fi button').nth(1).click(); g.wait_for_timeout(500); ck('Test' in g.locator(R+'.fs').inner_text(),'кадр возвращает фразу со своим словом',g.locator(R+'.fs').inner_text()); shot()
    if g.locator(R+'.ro button').count(): g.locator(R+'.ro button').first.click(); ck(g.locator(R+'.ro button.o').count()==1,'слово зажглось')
    g.reload(wait_until='domcontentloaded'); g.wait_for_timeout(4500); g.evaluate(go); g.wait_for_timeout(2500); ck(g.locator(R+'.fi').count()==1,'после обновления всё на месте')
    ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),'нет бокового сдвига'); ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}',P,W); b.close()
sys.exit(bad>0)
