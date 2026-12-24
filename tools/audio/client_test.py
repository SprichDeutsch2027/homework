"""Озвучка из хранилища: say.js и voice.js берут запись с host.json, нет ответа — рядом с сайтом, потом голос браузера. python3 tools/audio/client_test.py chromium|webkit"""
import sys,json,threading,http.server,functools,os
from playwright.sync_api import sync_playwright
E=sys.argv[1]; R=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..')); bad=0; far=[]; near=[]; mode='ok'; gone=False
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=R)); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
CORS={'Access-Control-Allow-Origin':'*'}
def rf(rt):
    p=rt.request.url.split('au.test/')[1]; far.append(p)
    if mode=='off': return rt.abort()
    f=os.path.join(R,p); rt.fulfill(path=f,content_type='audio/mpeg',headers=CORS) if os.path.exists(f) else rt.fulfill(status=404,headers=CORS,body='')
def rn(rt):
    near.append(rt.request.url); rt.fulfill(status=404,body='') if gone else rt.continue_()
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required']); 
    for page,play in (('sprint.html?tl=de',"w=>{SiteSay.say(w,{tl:'de'})}"),('words/index.html',"w=>{voPlay(w,'de','f',1,()=>{window.__e=1},()=>{window.__fb=1})}")):
        c=b.new_context(service_workers='block'); g=c.new_page(); g.route('https://au.test/**',rf); g.route('**/audio/**/*.mp3',lambda rt: rf(rt) if 'au.test' in rt.request.url else rn(rt)); g.route('**/audio/host.json',lambda rt: rt.fulfill(json={'u':'https://au.test/'}))
        mode,gone='ok',False; g.goto(U+page); g.wait_for_timeout(2500); far.clear(); near.clear(); g.evaluate(play,'Kaffee'); g.wait_for_timeout(1500); ck(far and not near,page+': запись из хранилища',(far,near))
        far.clear(); near.clear(); mode='off'; g.evaluate(play,'Tee'); g.wait_for_timeout(1800); ck(far and near,page+': хранилище молчит → рядом с сайтом',(far,near))
        far.clear(); near.clear(); gone=True; mode='ok'; g.evaluate(play,'Wasser'); g.wait_for_timeout(1500); ck(far and not near,page+': файлов на сайте нет — играет из хранилища',(far,near)); c.close()
    b.close()
print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}')
