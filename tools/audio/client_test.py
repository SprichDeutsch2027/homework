"""Озвучка из хранилища: say.js и voice.js берут запись с host.json, нет ответа — ветка audio на GitHub (host.json {b}), потом голос браузера. python3 tools/audio/client_test.py chromium|webkit"""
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
    bk='bk.test' in rt.request.url; p=rt.request.url.split('.test/')[1].split('?')[0]; (near if bk else far).append(p)
    if mode=='off' and not bk or mode=='none': return rt.abort()
    f=os.path.join(R,p); rt.fulfill(path=f,content_type='audio/mpeg',headers=CORS) if os.path.exists(f) else rt.fulfill(status=404,headers=CORS,body='')
def rn(rt): local.append(rt.request.url); rt.fulfill(status=404,body='')      # рядом с сайтом записей больше нет
local=[]
W1,W2,W3,W4='Kaffee','Tee','Wasser','Brot'
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    for page,play in (('sprint.html?tl=de',"w=>{SiteSay.say(w,{tl:'de'})}"),('words/index.html',"w=>{voPlay(w,'de','f',1,()=>{window.__e=1},()=>{window.__fb=1})}")):
        c=b.new_context(service_workers='block'); g=c.new_page(); g.add_init_script("window.__p=[];const P=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){if(!this.__h){this.__h=1;this.addEventListener('playing',()=>window.__p.push(this.currentSrc))}return P.call(this)}")
        g.route('**/audio/**/*.mp3*',lambda rt: rf(rt) if '.test/' in rt.request.url else rn(rt)); g.route('**/audio/host.json',lambda rt: rt.fulfill(json={'u':'https://au.test/','v':3,'b':'https://bk.test/'}))
        def go(w): far.clear(); near.clear(); local.clear(); g.evaluate('()=>{window.__p=[]}'); g.evaluate(play,w); g.wait_for_timeout(1900); return [x for x in g.evaluate('window.__p') if x.startswith('http')]
        mode='ok'; g.goto(U+page); g.wait_for_timeout(2500)
        s=go(W1); ck(s and 'au.test' in s[-1] and not near and not local,page+': запись из хранилища',(s,far,near,local))
        mode='off'; s=go(W2); ck(s and 'bk.test' in s[-1] and not local,page+': хранилище молчит → запасной путь (ветка audio)',(s,far,near,local))
        for w in ('Milch','Haus'): go(w)
        s=go(W3); ck(s and 'bk.test' in s[-1] and not far,page+': после трёх сбоев — сразу запасной',(s,far,near,local))
        c.close(); c=b.new_context(service_workers='block'); g=c.new_page(); g.add_init_script("window.__p=[];const P=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){if(!this.__h){this.__h=1;this.addEventListener('playing',()=>window.__p.push(this.currentSrc))}return P.call(this)}")
        g.route('**/audio/**/*.mp3*',lambda rt: rf(rt) if '.test/' in rt.request.url else rn(rt)); g.route('**/audio/host.json',lambda rt: rt.fulfill(json={'u':'https://au.test/','v':3,'b':'https://bk.test/'}))
        mode='ok'; g.goto(U+page); g.wait_for_timeout(2500)
        for w in ('xqzwort','xqzbaum','xqzhaus','xqzhund'): go(w)
        s=go(W4); ck(s and 'au.test' in s[-1],page+': слова без записи хранилище не отключают',(s,far,near,local)); c.close()
    b.close()
print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}')
