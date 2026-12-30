"""🙋 Карточки 1.9 (fx_layer.py, p.fx-say[data-steps]): 3 карточки, внутри сразу три вопроса с пропущенным словом (28.12); слово вписывают (первая буква есть), Enter — верное слово (без надписи «Ответь вслух»), дальше — кнопкой; «‹» — шаг назад.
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
    mob='mob' in F; c=b.new_context(viewport={'width':W,'height':H},is_mobile=mob,has_touch=mob); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200]) if 'access control' not in str(e) else None); n=f'{D}/{E[0]}{W}'
    g.add_init_script("window.__ev=[];['gm:send','sd:good','sd:oops'].forEach(t=>document.addEventListener(t,e=>__ev.push([t,e.detail])))")
    g.goto(U+P,wait_until='domcontentloaded'); g.wait_for_selector('p.fx-say .fx-sc',state='attached',timeout=40000); g.wait_for_timeout(3500)
    if 'flow' in F: g.evaluate("[...document.querySelectorAll('button')].find(b=>/без круга|без кола/i.test(b.textContent)).click()"); g.wait_for_timeout(1500)
    for _ in range(80):                                                       # круг: листаем до 1.9
        if g.locator('p.fx-say').first.is_visible(): break
        g.keyboard.press('ArrowRight'); g.wait_for_timeout(350)
    ck(g.locator('p.fx-say').first.is_visible(),'1.9 на экране'); s0=g.locator('p.fx-say').first; s0.locator('.ia-opt').first.click(); g.wait_for_timeout(1500)
    now=lambda: s0.locator('.fx-st.now').inner_text().replace('\n',' '); at=lambda: s0.evaluate("p=>[...p.querySelectorAll('.fx-st')].findIndex(x=>x.classList.contains('now'))"); k=[0]
    foc=lambda: g.evaluate("(document.activeElement||{}).className||''"); word=lambda: s0.locator('.fx-st.now .fx-v .gh').text_content(); wi=s0.locator('.fx-st.now .fx-wi'); okb=s0.locator('.fx-st.now .fx-bc.ok'); hs=set()
    def shot(): g.screenshot(path=f'{n}_{k[0]}.png'); k[0]+=1
    def h(): hs.add(round(s0.locator('.fx-sh').bounding_box()['height']))
    def nq():                                                                  # до следующей фразы
        for _ in range(12):
            if wi.count(): return True
            if at()>=N-1: return False
            nx.click(); g.wait_for_timeout(700)
    N=s0.locator('.fx-st').count(); bk=s0.locator('.fx-bk'); nx=s0.locator('.fx-nx'); shot(); h()
    ck(not bk.is_visible(),'на первом шаге «назад» нет'); ck(s0.locator('.fx-st.now .fx-tk').count()==1,'вопрос задаёт собеседник',now()); ck(g.locator('p.fx-say').count()==3,'карточек три',g.locator('p.fx-say').count()); ck(s0.locator('.fx-st.qa').count()==3 and N==4,'внутри три вопроса и «всё вместе»',N); ck(all(x.strip().endswith('?') for x in s0.evaluate("p=>[...p.querySelectorAll('.fx-st.qa .fx-bc')].map(e=>e.textContent)")),'каждый шаг — вопрос'); ck(okb.count()==0 and wi.count()==1,'слово закрыто, есть поле'); w0=word()
    ck(s0.locator('.fx-st.now .fl').text_content()==w0[0],'первая буква видна'); ck(len(w0)<3 or s0.locator('.fx-st.now .ll').text_content()==w0[-1],'последняя буква видна'); ck(g.locator('p.fx-say').first.evaluate("p=>![...p.closest('.ex').querySelectorAll('.n')].some(n=>/^0/.test(n.textContent.trim()))"),'образца «0.» нет'); ck(nx.inner_text()=='⏎ Enter','кнопка «⏎ Enter»',nx.inner_text())
    ck(('fx-wi' in foc())==(not mob),'курсор в слове — только на компьютере',foc())
    if mob: wi.click()
    # 1) верно: дописал только середину
    mid=w0[1:-1] if len(w0)>2 else w0[1:]; g.keyboard.type(mid,delay=25); g.wait_for_timeout(400); shot(); h(); ck(okb.count()==0,'до Enter ничего не решено'); ck(any(t=='gm:send' and any(str(z).startswith('v') and v==mid for z,v in (d.get('fx') or {}).items()) for t,d in g.evaluate('__ev')),'собеседник видит, что пишут')
    g.keyboard.press('Enter'); g.wait_for_timeout(500); ck(okb.count()==1 and s0.locator('.fx-st.now .sh').count()==0 and s0.locator('.fx-st.now .mk').inner_text()=='✓','верно — зелёное'); ck(w0 in now(),'слово целиком',now()); ck(any(t=='sd:good' for t,_ in g.evaluate('__ev')),'верный ответ засчитан'); shot(); h()
    g.wait_for_timeout(3200); ck(at()==0,'вопрос ждёт ответа, сам не ушёл',at()); ck(s0.locator('.fx-st .say').count()==0,'надписи «Ответь вслух» нет'); nx.click(); g.wait_for_timeout(900); ck(at()==1,'дальше — кнопкой',at())
    bk.click(); g.wait_for_timeout(700); ck(at()==0 and okb.count()==1,'«‹» — назад, слово открыто'); g.wait_for_timeout(2500); ck(at()==0,'сам вперёд не убежал'); nx.click(); g.wait_for_timeout(900)
    # 2) пусто + Enter
    nq(); w1=word(); wi.click(); g.keyboard.press('Enter'); g.wait_for_timeout(500); ck(okb.count()==1 and s0.locator('.fx-st.now .ok.sh').count()==1 and w1 in now(),'пусто + Enter — слово встало само',now()); shot(); h(); nx.click(); g.wait_for_timeout(800)
    # 3) неверно
    ck(nq(),'есть третья фраза'); w2=word(); wi.click(); g.keyboard.type(w2[0]+'xq'); g.wait_for_timeout(300); nx.click(); g.wait_for_timeout(500); ck(okb.count()==1 and w2 in now() and 'xq' in s0.locator('.fx-st.now .mk s').inner_text(),'неверно + кнопка «⏎» — верное слово, ошибка зачёркнута',now()); ck(any(t=='sd:oops' for t,_ in g.evaluate('__ev')),'ошибка засчитана'); shot(); h()
    nx.click(); g.wait_for_timeout(800)
    # 4) слово целиком, с первой буквой и заглавными
    if nq():
        w3=word(); wi.click(); g.keyboard.type(w3.upper()); g.wait_for_timeout(300); shot(); g.keyboard.press('Enter'); g.wait_for_timeout(500); ck(s0.locator('.fx-st.now .sh').count()==0 and okb.count()==1,'слово целиком с первой буквой — тоже верно',now()); h()
    for _ in range(12):
        i=at(); h()
        if s0.locator('.fx-st.now.q').count(): shot(); s0.locator('.fx-lp').click(); g.wait_for_timeout(700); shot()
        if i==N-1: break
        nx.click(); g.wait_for_timeout(700)
    ck(at()==N-1,'дошли до конца',at()); shot(); bk.click(); g.wait_for_timeout(500); ck(at()==N-2,'назад с последнего шага')
    ck(max(hs)-min(hs)<=(24 if 'flow' in F else 2),'высота карточки не прыгает',hs)
    fs=lambda: g.evaluate("JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>k.startsWith('fx1:')))||'{}')"); K=[z for z in fs()]; T=next(z for z in K if z[0]=='t'); V=[z for z in K if z[0]=='v']; ck(len(V)>=2,'вписанное сохранено',V)
    nx.click(); g.wait_for_timeout(500); nx.click(); g.wait_for_timeout(700); ck(at()==0 and okb.count()==0 and wi.text_content()=='' and not [z for z in fs() if z[0]=='v'],'«↺ Сначала» — слова снова спрятаны',(at(),now(),fs()))
    g.evaluate("document.activeElement.blur()"); vk='v'+T[1:]+':0.0'
    g.evaluate("k=>document.dispatchEvent(new CustomEvent('gm:recv',{detail:{fx:{[k]:'zz'}}}))",vk); g.wait_for_timeout(500); ck(wi.text_content()=='zz','текст собеседника виден',wi.text_content())
    g.evaluate("a=>document.dispatchEvent(new CustomEvent('gm:recv',{detail:{fx:{[a[0]]:1,[a[1]]:'<b>x</b>'}}}))",['g'+T[1:],vk]); g.wait_for_timeout(500); ck(okb.count()==1 and s0.locator('.mk b').count()==0,'Enter собеседника виден; разметка не проходит')
    if not mob:                                                                # весь круг — одной клавишей Enter
        g.evaluate("k=>document.dispatchEvent(new CustomEvent('gm:recv',{detail:{fx:{[k]:0}}}))",'g'+T[1:]); g.wait_for_timeout(400); wi.click()
        for _ in range(2*N+4):
            if at()==N-1: break
            g.keyboard.press('Enter'); g.wait_for_timeout(800)
        ck(at()==N-1,'весь круг — клавишей Enter',at())
    ov=s0.evaluate("""p=>{const r=p.querySelector('.fx-sh').getBoundingClientRect();return [...p.querySelectorAll('.fx-st,.fx-ft,.fx-ft>*')].filter(e=>{const q=e.getBoundingClientRect();return q.width&&(q.right>r.right+1||q.left<r.left-1)}).map(e=>e.className)}"""); ck(not ov,'ничего не вылезает',ov)
    ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),'нет бокового сдвига'); ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
sys.exit(bad>0)
