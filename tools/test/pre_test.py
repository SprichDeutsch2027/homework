"""🎤 «Спершу сам» (mind.js, p.fx-pre) на странице показа: python3 tools/test/pre_test.py chromium|webkit W H [mob] /tmp/папка"""
import sys,threading,http.server,functools,os
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); bad=0
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200]) if 'access control' not in str(e) else None); n=f'{D}/{E[0]}{W}'
    g.goto(U+'lessons/demo_mind/part3.html?mind=1'); g.wait_for_selector('.mi-pre button',state='attached',timeout=30000); g.wait_for_timeout(2500); ck(g.locator('.fx-pre.mi-p0').count()==3,'три фразы закрыты'); g.screenshot(path=n+'_0.png')
    q=g.locator('.mi-pre button').first; ck(not g.locator('.fx-pre .ia-pick').first.is_visible(),'ответа и кнопок до попытки не видно'); q.click(); g.wait_for_timeout(700); ck(g.locator('.fx-pre .mi-cov').first.is_visible(),'фраза открылась'); ck('kurz helfen' in g.locator('.fx-pre .mi-cov').first.inner_text(),'текст фразы'); g.screenshot(path=n+'_1.png')
    g.wait_for_function("()=>document.querySelector('.fx-pre .mi-hush b')",timeout=20000); g.screenshot(path=n+'_2.png'); ck(True,'после тишины — «ещё раз»')
    g.locator('.fx-pre .ia-opt').first.click(); g.wait_for_timeout(400); ck(g.locator('.fx-pre .ia-opt.on').count()==1,'выбор работает')
    g.evaluate("document.dispatchEvent(new CustomEvent('gm:recv',{detail:{mi:{y1:1}}}))"); g.wait_for_timeout(200); ck(g.locator('.fx-pre.mi-p0').count()==1,'открытие у собеседника видно и здесь')
    g.reload(); g.wait_for_selector('.fx-pre .mi-cov',state='attached'); g.wait_for_timeout(1500); ck(g.locator('.fx-pre.mi-p0').count()==1,'после перезагрузки открытое — открыто'); ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),'нет бокового сдвига')
    ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
