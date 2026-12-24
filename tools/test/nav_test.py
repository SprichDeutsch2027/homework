"""Главная и панель после 24.12: ⚡ «Слова» вместо Тренажёра, слова последних уроков. python3 tools/test/nav_test.py chromium|webkit W H [mob] [ru] /tmp/папка"""
import sys,json,threading,http.server,functools,os,time
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); NAME=f'{D}/{E[0]}{W}'
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'); srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=R)); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
ls=[l for l in json.load(open(R+'/lessons.json')) if l['slug'].startswith('de') and l.get('part3')][:3]; now=int(time.time()*1000); lp={'L':{l['slug']:{'t':l['title'],'at':now-i*864e5,'n':3,'p':{'1':1e6,'2':1e6,'3':1e6},'x':{}} for i,l in enumerate(ls)},'H':{}}
bad=0
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300]) if 'access control' not in str(e) else None)
    c.add_init_script(f"window.__thTest=1;localStorage.wr_ui_l='{'ru' if 'ru' in F else 'uk'}';if(!localStorage.sd_lp)localStorage.sd_lp={json.dumps(json.dumps(lp))}")
    g.goto(U); g.wait_for_selector('#lastw:not([hidden]) a',state='attached',timeout=20000); g.wait_for_timeout(1500); g.screenshot(path=NAME+'_home.png'); print('  ',g.locator('#lastw').text_content().replace('\n',' | '))
    ck(g.locator('.sb-tab[data-k=train]').count()==0,'значка Тренажёра нет'); ck(g.locator('.sb-tab[data-k=sprint]').count()==1,'есть ⚡ Слова'); ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),'главная не шире экрана')
    g.goto(U+g.get_attribute('#lastw a.m','href')); g.wait_for_timeout(6000); g.screenshot(path=NAME+'_x.png'); g.wait_for_selector('#gz .pz .tm',timeout=30000); g.wait_for_timeout(400); g.screenshot(path=NAME+'_ls.png'); print('  ',g.inner_text('#gz [data-s][aria-pressed=true]').replace('\n',' '),'|',g.inner_text('#gz .tm')); g.click('#gz [data-a=close]'); g.wait_for_timeout(500)
    ck(g.locator('#lsn .lsr').count()==3,'три последних урока в Спринте'); g.evaluate("document.querySelector('#lsn').scrollIntoView()"); g.wait_for_timeout(300); g.screenshot(path=NAME+'_lsn.png'); g.evaluate("document.querySelector('#oth').open=true;document.querySelector('#oth').scrollIntoView()"); g.wait_for_timeout(300); g.screenshot(path=NAME+'_oth.png')
    g.goto(U+'lessons/'+ls[0]['slug']+'/'); g.wait_for_timeout(2500); g.screenshot(path=NAME+'_lesson.png'); ck(g.locator('.sb-wd').count()==1,'⚡ на странице урока')
    ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
