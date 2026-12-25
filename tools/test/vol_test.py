"""🔈 Ползунок громкости записей (site.js, .sd-vol): python3 tools/test/vol_test.py chromium|webkit /tmp/папка"""
import sys,threading,http.server,functools,os,glob
from playwright.sync_api import sync_playwright
E,D=sys.argv[1:3]; os.makedirs(D,exist_ok=True); bad=0; RT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=RT)); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
SPY="window.__v=[];const pl=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){const e=this;window.__el=e;return pl.apply(this,arguments)};"
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':1366,'height':768}); c.add_init_script(SPY); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:160]))
    def page(name,url,btn,walk=0):
        g.goto(U+url,wait_until='domcontentloaded'); g.wait_for_timeout(5000)
        B=g.locator(btn)
        for _ in range(60 if walk else 0):
            if g.evaluate("s=>[...document.querySelectorAll(s)].some(x=>x.offsetParent&&x.getBoundingClientRect().width>0&&(!x.checkVisibility||x.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})))",btn): break
            g.keyboard.press('ArrowRight'); g.wait_for_timeout(300)
        i=g.evaluate("s=>[...document.querySelectorAll(s)].findIndex(x=>x.offsetParent&&x.getBoundingClientRect().width>0&&(!x.checkVisibility||x.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})))",btn)
        if i<0: ck(False,name+': кнопка записи не найдена'); return
        B=B.nth(i); B.scroll_into_view_if_needed(); before=g.evaluate("(document.querySelector('.gm-show .num')||{}).textContent||''"); B.click(); g.wait_for_timeout(900); V=g.locator('.sd-vol:visible'); ck(V.count()>0,name+': ползунок виден'); 
        j=g.evaluate("()=>{const a=[...document.querySelectorAll('.sd-vol')];return a.findIndex(x=>x.offsetParent&&x.getBoundingClientRect().width>0&&(!x.checkVisibility||x.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})))}"); s=g.locator('.sd-vol').nth(max(j,0)); s.scroll_into_view_if_needed(); g.wait_for_timeout(300); g.screenshot(path=f'{D}/{name}.png')
        r=s.locator('i').bounding_box(); g.mouse.move(r['x']+r['width']*.9,r['y']+3); g.mouse.down(); g.mouse.move(r['x']+r['width']*.5,r['y']+3,steps=4); g.mouse.up(); g.wait_for_timeout(250)
        v=g.evaluate("sdVol.get()"); e=g.evaluate("window.__el?window.__el.volume:null"); ck(.4<v<.6,name+': половина шкалы',v); e is None or ck(abs(e-v**1.6)<.03,name+': громкость записи изменилась на ходу',(e,v))
        ck(g.evaluate("+localStorage.getItem('sd_vol')")==v,name+': запомнилось'); s.focus(); g.keyboard.press('ArrowRight'); g.wait_for_timeout(200); ck(abs(g.evaluate("sdVol.get()")-v-.05)<.011,name+': стрелка меняет громкость'); ck(g.evaluate("(document.querySelector('.gm-show .num')||{}).textContent||''")==before,name+': урок не перелистнулся')
        q=s.bounding_box(); g.mouse.click(q['x']+12,q['y']+15); g.wait_for_timeout(150); ck(g.evaluate("sdVol.get()")==0,name+': значок — без звука'); g.screenshot(path=f'{D}/{name}_0.png'); g.mouse.click(q['x']+12,q['y']+15); g.wait_for_timeout(150); ck(g.evaluate("sdVol.get()")>.4,name+': значок — вернуть'); g.evaluate("sdVol.set(1)")
    page('урок','lessons/de97_U15_A2_2026-12-25/part1.html','.au-b',1)
    page('тест','de97_U15_A2_2026-12-25.html','.aub:not(.slow)',1)
    page('dtz','lessons/dtz6_B1_2026-12-23/part3.html','.player .pb',1)
    page('a2','lessons/a2_6_A2_2026-12-24/part3.html','.player .pb',1)
    page('епд','lessons/epd4_B2_2026-12-20/part3.html','.hp-go',1)
    page('читай','lesen.html?l=de97_U15_A2_2026-12-25','#all')
    ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
sys.exit(bad>0)
