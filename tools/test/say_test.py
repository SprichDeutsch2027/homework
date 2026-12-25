"""🙋 Карточки 1.9 (fx_layer.py, p.fx-say[data-steps]): двое говорят, один из них спрашивает; «‹» — шаг назад.
python3 tools/test/say_test.py chromium|webkit W H [mob] [flow] /tmp/папка [адрес части 1]"""
import sys,threading,http.server,functools,os
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); bad=0
P=next((a for a in A if a.startswith('lessons/')),'lessons/de97_U15_A2_2026-12-25/part1.html')
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200]) if 'access control' not in str(e) else None); n=f'{D}/{E[0]}{W}'
    g.goto(U+P,wait_until='domcontentloaded'); g.wait_for_selector('p.fx-say .fx-sc',state='attached',timeout=40000); g.wait_for_timeout(3500)
    if 'flow' in F: g.evaluate("[...document.querySelectorAll('button')].find(b=>/без круга|без кола/i.test(b.textContent)).click()"); g.wait_for_timeout(1500)
    for _ in range(80):                                                       # круг: листаем до 1.9
        if g.locator('p.fx-say').first.is_visible(): break
        g.keyboard.press('ArrowRight'); g.wait_for_timeout(350)
    ck(g.locator('p.fx-say').first.is_visible(),'1.9 на экране'); s0=g.locator('p.fx-say').first; s0.locator('.ia-opt').first.click(); g.wait_for_timeout(1200)
    now=lambda: s0.locator('.fx-st.now').inner_text().replace('\n',' '); at=lambda: s0.evaluate("p=>[...p.querySelectorAll('.fx-st')].findIndex(x=>x.classList.contains('now'))"); k=[0]
    def shot(): g.screenshot(path=f'{n}_{k[0]}.png'); k[0]+=1
    N=s0.locator('.fx-st').count(); bk=s0.locator('.fx-bk'); nx=s0.locator('.fx-nx'); hs=set(); shot()
    ck(not bk.is_visible(),'на первом шаге «назад» нет'); ck(s0.locator('.fx-st.now .fx-tk').count()==1,'фразу говорит собеседник',now()); w1=now()
    nx.click(); g.wait_for_timeout(500); ck(s0.locator('.fx-st.now .fx-bc.ok').count()==1,'слово открылось'); g.wait_for_timeout(2600); ck(at()==1,'следующий шаг пришёл сам',at()); shot()
    bk.click(); g.wait_for_timeout(700); ck(at()==0,'«‹» — назад'); ck(s0.locator('.fx-st.now .fx-bc.ok').count()==1,'слово осталось открытым'); shot(); g.wait_for_timeout(2500); ck(at()==0,'сам вперёд не убежал')
    nx.click(); g.wait_for_timeout(400); nx.click(); g.wait_for_timeout(300); bk.click(); g.wait_for_timeout(3000); ck(at()==0,'«‹» сразу после слова — таймер снят',at())
    seen=[]
    for _ in range(30):
        i=at(); h=round(s0.locator('.fx-sh').bounding_box()['height']); hs.add(h); (print('   шаг',i,'высота',h) if 'dbg' in F else None)
        if i not in seen:
            seen.append(i)
            if s0.locator('.fx-st.now.q').count(): ck(s0.locator('.fx-st.now .fx-qb').count()==1,'вопрос — реплика собеседника',now()); shot(); s0.locator('.fx-lp').click(); g.wait_for_timeout(700); shot()
        if i==N-1: break
        nx.click(); g.wait_for_timeout(500)
    ck(at()==N-1,'дошли до конца',at()); shot(); bk.click(); g.wait_for_timeout(500); ck(at()==N-2,'назад с последнего шага')
    ck(max(hs)-min(hs)<=(24 if 'flow' in F else 0),'высота карточки не прыгает',hs)
    key=g.evaluate("Object.keys(JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>k.startsWith('fx1:')))||'{}')).find(k=>k[0]=='t')")
    g.evaluate("k=>document.dispatchEvent(new CustomEvent('gm:recv',{detail:{fx:{[k]:0}}}))",key); g.wait_for_timeout(700); ck(at()==0,'шаг назад собеседника виден у второго',(key,at()))
    ov=s0.evaluate("""p=>{const r=p.querySelector('.fx-sh').getBoundingClientRect();return [...p.querySelectorAll('.fx-st,.fx-ft,.fx-ft>*')].filter(e=>{const q=e.getBoundingClientRect();return q.width&&(q.right>r.right+1||q.left<r.left-1)}).map(e=>e.className)}"""); ck(not ov,'ничего не вылезает',ov)
    ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),'нет бокового сдвига'); ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
sys.exit(bad>0)
