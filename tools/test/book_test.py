"""📖 Книга → слова по уровням → план → ⚡ Гроза (text-words.js, retell.html). python3 tools/test/book_test.py chromium|webkit W H [mob] [ru] [ocr] /tmp/папка   — файлы для проверки: /tmp/t/files (см. HANDOFF)"""
import sys,json,threading,http.server,functools,os
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=[a for a in A if a.startswith('/')][0]; os.makedirs(D,exist_ok=True); NAME=f'{D}/{E[0]}{W}'; X='/tmp/t/files/'
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=R)); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
bad=0
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
OVER="()=>[...document.querySelectorAll('.tw *,.twg,.twp')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.right>innerWidth+1||r.left<-1)||e.matches('button,b,h3')&&getComputedStyle(e).display!=='inline'&&e.scrollWidth>e.clientWidth+2}).map(e=>e.tagName+'.'+e.className+':'+e.textContent.slice(0,30)).slice(0,4)"
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300]) if 'access control' not in str(e) else None)
    c.add_init_script(f"window.__thTest=1;localStorage.wr_ui_l='{'ru' if 'ru' in F else 'uk'}';window.LanguageModel=undefined;")
    shot=lambda n: g.screenshot(path=f'{NAME}_{n}.png')
    g.goto(U+'retell.html'); g.wait_for_timeout(2500); shot('list')
    for f,w in (('film.srt','überall gesucht.'),('film.ass','sofort verschwinden'),('buch.fb2','Kommissar')):
        g.set_input_files('#file',X+f); g.wait_for_selector('#tx',timeout=15000); g.wait_for_timeout(300); v=g.input_value('#tx'); ck(w in v and '-->' not in v and '<' not in v,f'{f} прочитан',v[:200]); print('   ',repr(v[:110])); g.goto(U+'retell.html'); g.wait_for_timeout(900)
    if 'ocr' in F:
        for f in('scan.png','scan.pdf'): g.set_input_files('#file',X+f); g.wait_for_selector('#tx',timeout=90000); v=g.input_value('#tx'); ck('Kommissar' in v and 'eingeschaltet' in v,f+' распознан',v[:200]); print('   ',repr(v[:150])); g.goto(U+'retell.html'); g.wait_for_timeout(900)
    g.set_input_files('#file',X+'krimi.epub'); g.wait_for_selector('#tw [data-t=scan]',timeout=20000); g.wait_for_timeout(500); shot('book'); ck(g.locator('#pgr button').count()==2,'книга по страницам'); print('   ',g.inner_text('#out h2'),g.inner_text('#pgr').replace('\n',' '))
    g.click('#tw [data-t=scan]'); g.wait_for_selector('.twl',timeout=60000); g.wait_for_timeout(500); shot('levels'); ck(not g.evaluate(OVER),'уровни помещаются',g.evaluate(OVER)); print('   ',g.inner_text('.twl').replace('\n',' ')[:300]); print('   ',g.inner_text('.twv').replace('\n',' | '))
    lv=g.get_attribute('.twt[data-l][aria-pressed=true] >> nth=0','data-l'); g.click(f'[data-o={lv}]'); g.wait_for_selector('.twc button'); shot('sample'); n=g.locator('.twc button').count(); ck(6<=n<=12,f'слова-примеры: {n}'); print('   ',g.inner_text('.twc').replace('\n✓\n',' ; ').replace('\n','=')[:420])
    for i in range(min(10,n)): g.locator('.twc button').nth(i).click(); g.wait_for_timeout(30)
    g.wait_for_timeout(200); g.evaluate("document.querySelector('.tws').scrollIntoView({block:'center'})"); shot('sample2'); ck(g.locator('.tws [data-t=all]').count()==1 or n<11,'предлагает считать уровень знакомым'); ck(not g.evaluate(OVER),'примеры помещаются',g.evaluate(OVER))
    g.evaluate("()=>{const r=document.querySelector('.tw input[type=range]');r.value=5;r.dispatchEvent(new Event('input'))}"); g.wait_for_timeout(200); g.evaluate("document.querySelector('.twv').scrollIntoView({block:'start'})"); shot('plan'); print('   ',g.inner_text('#twd')); ck(not g.evaluate(OVER),'план помещается',g.evaluate(OVER))
    g.evaluate("document.querySelector('.twg').scrollIntoView({block:'start'})"); g.wait_for_timeout(200); shot('hl'); print('   ',g.inner_text('.twg').replace('\n',' ')); ck(g.locator('.w.s2').count()>0 and g.locator('.w.s0').count()>0,'подсветка: выученные и новые')
    if 'mob' not in F or 1:
        g.evaluate("SdText._.cur().R.X.unshift({f:'Quarzl',n:1,s:'x'})"); A2=g.evaluate("()=>SdText._.parse('| Verdächtigen | der Verdächtige | B2 | підозрюваний | подозреваемый |\\n1. Eile | die Eile | B1 | поспіх | спешка | Er schrieb in großer Eile.\\nничего')"); ck(len(A2)==2 and A2[1]['s']=='Er schrieb in großer Eile.','ответ ИИ разбирается',A2)
    g.click('[data-t=mk]'); g.wait_for_selector('#gz .pz .tm',timeout=60000); g.wait_for_timeout(500); shot('groza'); print('   ',g.inner_text('#gz [data-s][aria-pressed=true]').replace('\n',' '),g.inner_text('#gz .tm')); g.click('#gz [data-a=go]'); g.wait_for_selector('#gz .op',timeout=20000); g.wait_for_timeout(500); shot('q'); g.goto(U+'sprint.html'); g.wait_for_selector('#bkc .lsr',timeout=20000); g.evaluate("document.querySelector('#bkc').scrollIntoView({block:'center'})"); g.wait_for_timeout(400); shot('sprint'); print('   ',g.inner_text('#bkc').replace('\n',' '))
    g.goto(U+'retell.html'); g.wait_for_timeout(1200); shot('list2'); g.click('.rt-it >> nth=0'); g.wait_for_selector('[data-t=today]',timeout=30000); g.wait_for_timeout(500); shot('back'); print('   ',g.inner_text('#tw .row').replace('\n',' '))
    ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
