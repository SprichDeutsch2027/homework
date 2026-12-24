"""🎭 «Разговор по шагам» (mind.js, p.fx-rolle): python3 tools/test/rolle_test.py chromium|webkit W H [mob] [flow] /tmp/папка [адрес части]"""
import sys,threading,http.server,functools,os
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); bad=0
P=next((a for a in A if a.startswith('lessons/')),'lessons/de82_U15_B1_2026-12-23/part3.html')
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200]) if 'access control' not in str(e) else None); n=f'{D}/{E[0]}{W}'
    g.goto(U+P,wait_until='domcontentloaded'); g.wait_for_selector('[data-k=r0] .mi-ro',state='attached',timeout=40000); g.wait_for_timeout(3500)
    if 'flow' in F: g.evaluate("[...document.querySelectorAll('button')].find(b=>/Вид без круга/.test(b.textContent)).click()"); g.wait_for_timeout(1500)
    q=lambda: g.locator('[data-k=r0] .mi-ro .rb').inner_text().replace('\n',' | '); k=[0]
    def shot(): g.screenshot(path=f'{n}_{k[0]}.png'); k[0]+=1
    def until(sel,t=25000): g.wait_for_selector(sel,timeout=t); g.wait_for_timeout(900)
    ck(g.locator('[data-k=r0] .mi-ro').is_visible(),'карточка видна'); ck(not g.locator('p.fx-rolle').first.is_visible(),'весь текст сразу не показан'); shot()
    t0=q(); g.wait_for_timeout(1500); ck(q()==t0,'до «Начать» ничего не идёт'); g.locator('[data-k=r0] .mi-ro [data-a=fwd]').last.click(); g.wait_for_timeout(1200); a=q(); shot()
    until('[data-k=r0] .mi-ro .rw'); ck(q()!=a,'шаг сам исчез и сменился'); g.wait_for_timeout(1500); shot()
    until('[data-k=r0] .mi-ro [data-a=hint]'); ck('?' in q(),'вопрос словами',q()); g.locator('[data-k=r0] .mi-ro [data-a=hint]').click(); g.wait_for_timeout(700); shot(); g.wait_for_timeout(4300); ck(float(g.locator('[data-k=r0] .mi-ro .rh b').evaluate('e=>getComputedStyle(e).opacity'))<.05,'подсказка исчезла')
    g.locator('[data-k=r0] .mi-ro [data-a=said]').click(); until('[data-k=r0] .mi-ro .rg.me'); shot()
    until('[data-k=r0] .mi-ro .talk'); ck(g.evaluate("()=>new Promise(r=>{let i=0;const t=setInterval(()=>{if(document.querySelector('.au-b.on')){clearInterval(t);r(true)}if(i++>25){clearInterval(t);r(false)}},100)})"),'звучит запись'); g.wait_for_timeout(1500); shot()
    until('[data-k=r0] .mi-ro [data-o]'); ck(g.locator('[data-k=r0] .mi-ro .rg').count()==0,'текст ответа исчез до проверки'); g.locator('[data-k=r0] .mi-ro [data-o="0"]').click(); g.wait_for_timeout(500); ck(g.locator('[data-k=r0] .mi-ro [data-o].nop').count()==1,'неверный — красный'); shot(); g.wait_for_timeout(1500); ck(g.locator('[data-k=r0] .mi-ro [data-o]').count()==3,'после ошибки остаёмся')
    g.locator('[data-k=r0] .mi-ro [data-o="1"]').click(); until('[data-k=r0] .mi-ro .talk'); until('[data-k=r0] .mi-ro [data-o]'); ck('проектор' in q(),'пункт 2',q()); g.locator('[data-k=r0] .mi-ro [data-o="1"]').click(); g.wait_for_timeout(2600); ck('ноутбука' in q(),'ветка «нет»',q()); shot()
    ev=lambda st: (g.evaluate("s=>document.dispatchEvent(new CustomEvent('gm:recv',{detail:{mi:{r0:s}}}))",st),g.wait_for_timeout(1400))
    ev({'i':7,'b':0}); ck('проектор' in q(),'шаг собеседника',q()); ev({'i':14,'b':0}); ck('Uhr' in q(),'шаг собеседника 2',q())
    for _ in range(4):
        if g.locator('[data-k=r0] .mi-ro input').count(): break
        g.locator('[data-k=r0] .mi-ro .rt [data-a=fwd]').click(); g.wait_for_timeout(700)
    g.locator('[data-k=r0] .mi-ro input').fill('20'); g.keyboard.press('Enter'); g.wait_for_timeout(400); ck(g.locator('[data-k=r0] .mi-ro input.nop').count()==1,'неверное время'); shot()
    g.locator('[data-k=r0] .mi-ro input').fill('22 Uhr'); g.keyboard.press('Enter'); g.wait_for_timeout(2400); ck('залог' in q(),'верное время → дальше',q())
    g.reload(wait_until='domcontentloaded'); g.wait_for_selector('[data-k=r0] .mi-ro',state='attached'); g.wait_for_timeout(3000); ck('залог' in q().lower() or 'Kaution' in q(),'после перезагрузки — тот же шаг',q())
    for _ in range(6):
        if g.locator('[data-k=r0] .mi-ro .rl').count(): break
        g.locator('[data-k=r0] .mi-ro .rt [data-a=fwd]').click(); g.wait_for_timeout(700)
    g.wait_for_timeout(2600); ck(g.locator('[data-k=r0] .mi-ro .rl span').count()==4,'итог'); shot()
    ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),'нет бокового сдвига'); ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
