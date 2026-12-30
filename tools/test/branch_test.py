"""Ветки data-b в Части 3 (fx_layer.py): слово в подсказке вписывают (первая буква есть), Enter или ⏎ — верное слово.
python3 tools/test/branch_test.py W H [mob] [flow] [vp] /tmp/папка адрес_части_3 [№ пункта среди p[data-b], с 0]"""
import sys,threading,http.server,functools,os
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; W,H=int(A[0]),int(A[1]); F=set(A[2:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); bad=0
P=next(a for a in A if a.startswith('lessons/')); I=int(A[-1]) if A[-1].isdigit() else 0
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
class T(http.server.ThreadingHTTPServer):
    def handle_error(s,*a): pass
srv=T(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); mob='mob' in F; c=b.new_context(viewport={'width':W,'height':H},is_mobile=mob,has_touch=mob); g=c.new_page(); er=[]
    g.on('pageerror',lambda e:er.append(str(e)[:200])); g.add_init_script("window.__ev=[];['gm:send','sd:good','sd:oops'].forEach(t=>document.addEventListener(t,e=>__ev.push([t,e.detail])))")
    if 'vp' in F: g.add_init_script("document.addEventListener('DOMContentLoaded',()=>{const m=document.createElement('meta');m.name='viewport';m.content='width=device-width,initial-scale=1';document.head.append(m)})")      # в старых страницах нет viewport
    g.goto(U+P,wait_until='domcontentloaded'); g.wait_for_selector('p[data-b] .ia-opt',state='attached',timeout=40000); g.wait_for_timeout(3500)
    if 'flow' in F: g.evaluate("[...document.querySelectorAll('button')].find(b=>/без круга|без кола/i.test(b.textContent)).click()"); g.wait_for_timeout(1500)
    s=g.locator('p[data-b]').nth(I)
    here=lambda: s.evaluate("p=>[...p.closest('.ex').querySelectorAll('.it p')].some(q=>q.offsetParent&&getComputedStyle(q).visibility!=='hidden')")
    for _ in range(25):                                                       # круг: до упражнения стрелкой, до пункта — точками сверху
        if s.is_visible() or here(): break
        g.keyboard.press('ArrowRight'); g.wait_for_timeout(900)
    for q in range(12):
        if s.is_visible(): break
        z=g.locator('.sd-gm-ck button[data-k]'); 
        if q<z.count(): z.nth(q).click(force=True); g.wait_for_timeout(900)
    g.screenshot(path=f'{D}/{W}_{I}_nav.png')
    ck(s.is_visible(),'пункт на экране'); s.scroll_into_view_if_needed(); k=[0]
    def shot(): g.screenshot(path=f'{D}/{W}_{I}_{k[0]}.png'); k[0]+=1
    op=s.locator('.ia-opt'); op.first.click(); g.wait_for_timeout(1700); wi=s.locator('.fx-bc.ask .fx-wi'); ok=s.locator('.fx-bc.ok'); n=wi.count(); ck(n>=2,'поля для слов',n); shot()
    w=s.locator('.fx-bc.ask .gh').all_text_contents(); hh=lambda: round(s.locator('.fx-sh').bounding_box()['height']); h0=hh(); ev=lambda t:[d for z,d in g.evaluate('__ev') if z==t]
    ck([x[0] for x in w]==s.locator('.fx-bc.ask .fl').all_text_contents(),'первые буквы видны'); ck([x[-1] for x in w if len(x)>2]==s.locator('.fx-bc.ask .ll').all_text_contents(),'последние буквы видны'); mid=w[0][1:-1] if len(w[0])>2 else w[0][1:]; foc=lambda: g.evaluate("(document.activeElement||{}).className||''"); ck(('fx-wi' in foc())==(not mob),'курсор в слове — только на компьютере',foc())
    wi.first.click(); g.keyboard.type(mid,delay=20); g.wait_for_timeout(400); ck(ok.count()==0,'до Enter ничего не решено'); ck(any(str(q).startswith('v') and v==mid for d in ev('gm:send') for q,v in (d.get('fx') or {}).items()),'собеседник видит, что пишут')
    g.keyboard.press('Enter'); g.wait_for_timeout(700); ck(ok.count()==1 and s.locator('.fx-bc.sh').count()==0 and ev('sd:good'),'верно — зелёное'); shot()
    if not mob: ck('fx-wi' in foc(),'курсор сам перешёл в следующее слово',foc())
    wi.first.click(); g.keyboard.type(w[1][0]+'xq'); g.wait_for_timeout(300); s.locator('.fx-bc.ask button.fx-en').first.click(); g.wait_for_timeout(700)
    ck(ok.count()==2 and s.locator('.fx-bc.sh .mk s').inner_text().startswith(w[1][0]+'xq') and ev('sd:oops'),'неверно + ⏎ — верное слово, ошибка зачёркнута',s.inner_text()); ck(w[1] in s.locator('.fx-bc.sh').inner_text().replace('\n',''),'слово целиком'); shot(); ck(abs(hh()-h0)<=2,'высота не прыгает',(h0,hh()))
    nx=s.locator('.fx-nx'); nx.click(); g.wait_for_timeout(800); ck(s.locator('.fx-st.s.now').count()==1,'«Целиком» открывается'); shot()
    if op.nth(1).is_visible():                                                # после верного выбора в 3.3 второй вариант спрятан
        op.nth(1).click(); g.wait_for_timeout(1700); m=wi.count(); ck(m>=1,'у второго варианта свои слова',m); w2=s.locator('.fx-bc.ask .gh').all_text_contents()
        wi.first.click(); g.keyboard.press('Enter'); g.wait_for_timeout(700); ck(ok.count()==1 and s.locator('.fx-bc.sh .mk').count()==0,'пусто + Enter — слово встало само')
        wi.first.click(); g.keyboard.type(w2[1]); nx.click(); g.wait_for_timeout(700); ck(ok.count()==2 and s.locator('.fx-bc.sh').count()==1 and s.locator('.fx-st.w.now').count()==1,'вписал и нажал «Целиком» — сначала проверка'); shot()
    r=s.evaluate("p=>{const h=p.querySelector('.fx-sh').getBoundingClientRect();return [...p.querySelectorAll('.fx-bc,.fx-ft>*')].filter(e=>{const q=e.getBoundingClientRect();return q.width&&(q.right>h.right+1||q.left<h.left-1)}).length}"); ck(r==0,'ничего не вылезает',r)
    ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),'нет бокового сдвига'); g.reload(wait_until='domcontentloaded'); g.wait_for_selector('p[data-b] .ia-opt',state='attached'); g.wait_for_timeout(3500); ck(s.locator('.fx-bc.ok').count()==2,'после обновления страницы ответы на месте',s.locator('.fx-bc.ok').count())
    ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
sys.exit(bad>0)
