"""🎄 Праздничный режим (thaw-xmas.js): python3 tools/test/xmas_test.py chromium|webkit W H [mob] [ru] [en] [x — праздничные слова] mix|man|gift|fight|tour /tmp/папка"""
import sys,json,threading,http.server,functools,os
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); MODE=next((m for m in('man','gift','fight','tour') if m in F),'mix')
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
bad=0
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F) if E!='x' else None; g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300])); tl='en' if 'en' in F else 'de'
    st=json.dumps({"v":1,"w":{},"goal":{"n":100,"d":2,"at":1,"lv":"A1","path":1,"date":""},"day":{},"src":{"board":1,"basket":1,"less":1,"level":1},"xs":"x" if 'x' in F else ""})
    c.add_init_script(f"window.__thTest=1;localStorage.wr_ui_l='{'ru' if 'ru' in F else 'uk'}';if(!localStorage.sd_wd_{tl})localStorage.sd_wd_{tl}={json.dumps(st)};window.SpeechRecognition=undefined;window.webkitSpeechRecognition=undefined;window.LanguageModel=undefined;")
    g.goto(U+'sprint.html?xmas=1&tl='+tl); g.wait_for_function("document.querySelector('#xmas [data-m=mix]')&&!document.querySelector('#xmas [data-m=mix]').disabled",timeout=40000); g.wait_for_timeout(900); g.screenshot(path=f'{D}/{E}_{W}_home.png')
    ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),'главная без прокрутки вбок')
    g.click(f'#xmas [data-m={"mix" if MODE=="tour" else MODE}]'); g.wait_for_selector('.th.sx .th-st',timeout=40000); g.wait_for_timeout(700)
    stt=lambda: g.evaluate("(()=>{const o=Thaw._cur()&&Thaw._cur()._;return o&&o.pos<o.Q.length?[o.pos,...o.Q[o.pos]]:null})()")
    fits=lambda: g.evaluate("""(()=>{const s=document.querySelector('.th-st').getBoundingClientRect();return [document.querySelector('.th').scrollWidth>innerWidth+1,[...document.querySelectorAll('.th-b *')].filter(e=>!e.closest('svg,.tx-sc,.tx-ta,.tx-fo,.tx-sp,.tx-ba,.tx-tr')&&!e.matches('.tx-sp,.tx-ba')).filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.right>s.right+2||r.left<s.left-2)}).map(e=>e.className||e.tagName).slice(0,4),[...document.querySelectorAll('.th-b b,.th-b span,.th-b u,.th-b button')].filter(e=>e.scrollWidth>e.clientWidth+3&&e.clientWidth&&getComputedStyle(e).display!=='inline'&&!e.closest('.th-cu')).map(e=>(e.className||e.tagName)+':'+e.textContent.slice(0,20)).slice(0,4)]})()""")
    if MODE=='fight':
        g.wait_for_timeout(300); g.screenshot(path=f'{D}/{E}_{W}_fight0.png'); g.click('.th-go'); g.wait_for_timeout(1300); g.screenshot(path=f'{D}/{E}_{W}_fight.png')
        for k in range(9): g.evaluate("typeof __thTest==='function'&&__thTest()"); g.wait_for_timeout(1250)
        ck(int(g.inner_text('[data-sc]'))>=6,'бой считает попадания',g.inner_text('[data-sc]')); g.wait_for_timeout(21000); g.screenshot(path=f'{D}/{E}_{W}_fight2.png'); ck(g.locator('[data-e]').count()==1,'бой заканчивается, когда засыпало'); g.click('[data-e]'); g.wait_for_timeout(400); ck(not g.locator('.th').count(),'закрылось')
    elif MODE=='tour':
        L=g.evaluate("Thaw._cur()._.W.map(o=>[o.b,o.a,o.ex.length,o.ph,o.ex.map(e=>e.p+'['+e.f+']'+e.q+' = '+e.t)])"); [print('  ',l[0],l[1],l[2],l[4][:3]) for l in L]
        for q in 'globe garland sack chimney throw train advent gift icing sock candles man'.split():
            i=-1 if q in('chimney','gift','sock','candles','man') else next((k for k,x in enumerate(L) if x[2]>0 and not x[3] and 4<=len(x[0])<=11),0); g.evaluate("([a,i])=>{window.__thTest=1;Thaw._cur().go(a,i)}",[q,i]); g.wait_for_timeout(1500 if q=='sack' else 900); P=stt()[0]; g.screenshot(path=f'{D}/{E}_{W}_{q}.png'); f=fits(); ck(not f[0] and not f[1] and not f[2],f'{q}: помещается',f); h=g.inner_text('.th-h'); n=0
            while n<130 and stt() and stt()[0]==P:
                g.evaluate("typeof __thTest==='function'&&__thTest()"); n+=1; g.wait_for_timeout(330)
                if n==(3 if q!='man' else 5): g.screenshot(path=f'{D}/{E}_{W}_{q}2.png')
            ck(n<130,f'{q}: пройдена «{h}»',stt())
    else:
        log=[]; last=-1; n=0
        while stt() and n<700:
            s=stt()
            if not s: break
            if s[0]!=last: last=s[0]; log.append(s[1]); g.wait_for_timeout(250)
            festive=s[1] in 'globe garland sack chimney throw train advent gift icing sock candles man'.split()
            if festive: g.evaluate("typeof __thTest==='function'&&__thTest()")
            else:
                g.evaluate("()=>{window.__thTest=1;const o=Thaw._cur()._;o.aid&&o.aid()}")
                if s[1]=='ice': g.evaluate("()=>{const a=document.querySelector('[data-w]'),b=document.querySelector('.th-b .th-go');if(!b.disabled)b.click();else a.click()}")
                elif n%40==39: g.evaluate("()=>{const c=Thaw._cur();c._.Q.splice(c._.pos+1,0);document.querySelectorAll('.th-b button').forEach(b=>b.click())}")
            n+=1; g.wait_for_timeout(230)
        print('шаги:',len(log),' '.join(log)); ck(not stt(),'забег дошёл до конца',stt()); g.wait_for_timeout(900); g.screenshot(path=f'{D}/{E}_{W}_{MODE}_end.png'); print('ошибки слов:',g.evaluate("Thaw._cur()._.err"),g.evaluate("Thaw._cur()._.W.map(o=>[o.w,o.sk])"))
        g.click('.tx-3 button'); g.wait_for_timeout(1100); g.screenshot(path=f'{D}/{E}_{W}_{MODE}_toy.png'); g.wait_for_timeout(1800); ck(g.locator('.tx-sh .on').count()==1,'игрушка в коллекции'); ck(g.evaluate(f"Object.values(JSON.parse(localStorage.sd_wd_{tl}).w).filter(r=>r.b>0).length")>=4,'слова записаны в повторения',g.evaluate(f"localStorage.sd_wd_{tl}")[:300])
        g.click('.th-b>.th-r .th-go'); g.wait_for_timeout(900); ck(not g.locator('.th').count(),'закрылось'); g.screenshot(path=f'{D}/{E}_{W}_{MODE}_home2.png')
    ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
