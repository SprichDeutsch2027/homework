"""🌌 Память на sprint.html: старые слова (ступени) → небо, Забег, зацепка. python3 tools/test/mem_page_test.py chromium|webkit W H [mob] [ru] /tmp/папка"""
import sys,json,threading,http.server,functools,os,time
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
bad=0
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300]) if 'access control' not in str(e) else None)
    c.add_init_script(f"window.__thTest=1;localStorage.wr_ui_l='{'ru' if 'ru' in F else 'uk'}'")
    g.goto(U+'sprint.html?tl=de'); g.wait_for_selector('#groza .btn',timeout=30000); g.wait_for_timeout(1200); ck(g.locator('#mem').is_hidden(),'без слов неба нет')
    ks=g.evaluate("()=>{const d=Object.keys(SdGroza._.C().S().w);return [...document.querySelectorAll('script')].length&&SdGroza._.C().pool().slice(0,700)}"); ck(len(ks)>30,'слова есть',len(ks)); ks+=[f'пробное{i}' for i in range(600)]; now=int(time.time()*1000); D1=864e5
    w={}
    for i,k in enumerate(ks[:600]):
        bx=[1,3,4,5,6,7,8][i%7]; iv=[0,10,60,300,1440,4320,10080,30240,86400][bx]*6e4; t=now-iv*((i*37%100)/100 if i>=30 else 1.2); w[k]={'b':bx,'due':t+iv,'ok':3,'bad':3 if i<30 else i%4,'t':t}
    g.evaluate("w=>{localStorage.sd_wd_de=JSON.stringify({w,day:{},v:1})}",w); g.reload(); g.wait_for_selector('#mem canvas',timeout=30000); g.wait_for_timeout(900)
    n=g.evaluate("SdMem._.stars()"); ck(n==600,'все старые слова на небе',n); print('  ',g.inner_text('#mem .ft').replace('\n',' | ')); ck(int(g.inner_text('#mem .btn').split()[-2])==30,'на сегодня ровно то, что пришло по старым срокам',g.inner_text('#mem .btn'))
    g.locator('#mem').scroll_into_view_if_needed(); g.wait_for_timeout(500); g.locator('#mem').screenshot(path=f'{D}/sky{E[0]}{W}_0.png')
    bx=g.locator('#mem canvas').bounding_box(); q=g.evaluate("()=>{const c=document.querySelector('#mem canvas'),r=c.getBoundingClientRect();for(let y=r.height*.5;y<r.height-20;y+=9)for(let x=60;x<r.width-60;x+=9){c.dispatchEvent(new MouseEvent('click',{clientX:r.left+x,clientY:r.top+y,bubbles:true}));if(!document.querySelector('#mem .tip').hidden)return document.querySelector('#mem .tip').textContent}return ''}"); ck('%' in q,'звезда показывает слово',q); print('  ',q); g.wait_for_timeout(200); g.locator('#mem').screenshot(path=f'{D}/sky{E[0]}{W}_tip.png')
    a=g.inner_text('#mem .num b'); g.locator('#mem input').evaluate('e=>{e.value=30;e.dispatchEvent(new Event("input"))}'); z=g.inner_text('#mem .num b'); f=lambda s:int(s.split()[1]); ck(f(z)<f(a),'через месяц звёзд меньше',(a,z)); g.wait_for_timeout(200); g.locator('#mem').screenshot(path=f'{D}/sky{E[0]}{W}_30.png'); ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth"),'нет бокового сдвига')
    ms=g.evaluate("()=>{const e=document.querySelector('#mem input'),t=performance.now();for(let i=0;i<20;i++){e.value=i;e.dispatchEvent(new Event('input'))}return (performance.now()-t)/20}"); ck(ms<40,'небо рисуется быстро',ms); print('   кадр',round(ms,1),'мс')
    # зацепка: слово, которое забывали трижды, снова не вспомнил
    g.click('#mem .btn'); g.wait_for_function("()=>SdGroza._.R()&&SdGroza._.R().it",timeout=30000); hk=cv=0; sen={}
    for i in range(60):
        g.wait_for_timeout(120); s=g.evaluate("()=>{const R=SdGroza._.R(),it=R&&R.it;if(!it)return null;const v=q=>!!document.querySelector('#gz '+q);return {k:it.k,kind:it.kind,ft:v('.ft'),hk:v('.hk'),inp:v('form input'),e:it.e&&it.e.t||'',qr:v('#qt')||v('#rt')||v('.st'),ask:v('.ask')}}")
        if not s: continue
        if s['ask']: g.click('#gz .ask [data-z="1"]'); continue
        if s['qr']: break
        if s['hk'] and not hk: g.wait_for_timeout(500); g.screenshot(path=f'{D}/hk{E[0]}{W}.png'); hk=s['k']; g.click('#gz .hk button'); g.wait_for_timeout(150); g.screenshot(path=f'{D}/hk{E[0]}{W}_2.png'); ck(g.evaluate("k=>JSON.parse(localStorage.sd_wd_de).w[k].hk",hk)==1,'сценка записана'); break
        if s['ft']: g.click('#gz .ft .nxt, #gz .ft .d'); continue
        if s['kind']=='say': g.click('#gz .mic'); g.wait_for_timeout(150); g.click('#gz [data-v="0"]')
        elif s['inp']: g.fill('#gz input','xxx'); g.click('#gz form [type=submit]')
        elif g.locator('#gz .op button').count(): g.evaluate("()=>{const R=SdGroza._.R(),C=SdGroza._.C(),o=C.info(R.it.k),z=[C.tr(o),o.w,R.it.e&&R.it.e.f];[...document.querySelectorAll('#gz .op button')].find(b=>!z.includes(b.textContent)).click()}")
        else: g.click('#gz [data-a=idk]')
    ck(hk,'📎 зацепка после ошибки у трудного слова'); r=g.evaluate("k=>JSON.parse(localStorage.sd_wd_de).w[k]",hk) if hk else {}; print('  ',hk,r)
    # Забег: старый режим на новом графике
    g.goto(U+'sprint.html?tl=de'); g.wait_for_selector('#go',state='attached',timeout=30000); g.wait_for_timeout(800); g.evaluate("()=>{document.querySelectorAll('details').forEach(d=>d.open=true);(document.querySelector('#rv')||document.querySelector('#go')).click()}"); g.wait_for_timeout(600); n=0; g.evaluate("window.__t0=Date.now()")
    for i in range(40):
        g.wait_for_timeout(150); k=g.evaluate("()=>{const i=document.querySelector('#stage input, .q input'),o=[...document.querySelectorAll('.q .opt')],x=document.querySelector('#nx');if(x&&x.offsetParent){x.click();return 'nx'}if(o.length&&!o.some(b=>b.classList.contains('good'))){o[0].click();return 'opt'}if(i&&!i.disabled){return 'inp'}return ''}")
        if k=='inp': g.keyboard.press('Enter') if i%2 else (g.locator('.q input').first.fill('xyz'),g.keyboard.press('Enter')); n+=1
        elif k: n+=1
    w2=g.evaluate("JSON.parse(localStorage.sd_wd_de).w"); ch=[r for r in w2.values() if r.get('s') and r['t']>g.evaluate('window.__t0')]; print('   Забег: ответов',n,'слов с новой памятью',len(ch)); ck(len(ch)>0,'Забег пишет новую память'); ck(all(r['due']>now and r['b']>0 for r in ch),'сроки в будущем',ch[:2])
    ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
