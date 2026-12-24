"""🔥 Кузня (forge.js), ☀ «Сьогодні» (today.js), «Проявка» и «Багаття» (thaw-games3.js):
python3 tools/test/forge_test.py chromium|webkit W H [mob] [ru] [en] [sh=v|n|r] [bad] [fam=ei-ie-ie] /tmp/папка — смена целиком: каждая игра решается, как учеником; ошибки JS, выход за экран, запись прогресса.
FALLBACK=https://sprichdeutsch2027.github.io/homework/ — чего нет в копии (озвучка, картинки), берётся с сайта."""
import sys,json,threading,http.server,functools,os,random,urllib.request
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); tl='en' if 'en' in F else 'de'
opt=lambda n,d: next((a.split('=')[1] for a in A if a.startswith(n+'=')),d); SH=opt('sh','v'); FAM=opt('fam',''); NAME=f'{D}/{E[0]}{W}_{tl}{SH}'; random.seed(5); FB=os.environ.get('FALLBACK','')
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_GET(s):
        p=s.translate_path(s.path)
        if FB and not os.path.exists(p) and '/words/audio/' not in s.path:
            try:
                r=urllib.request.urlopen(FB+s.path.lstrip('/'),timeout=20); b=r.read(); s.send_response(200); s.send_header('Content-Type',r.headers.get('Content-Type','')); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b); return
            except Exception: pass
        try: super().do_GET()
        except (BrokenPipeError,ConnectionResetError): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
bad=0
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
OVER="""()=>[...document.querySelectorAll('#fg *')].filter(e=>!e.closest('svg')&&!e.closest('.sk')&&!e.closest('.tn')&&!e.closest('.cp')&&!e.closest('.ti')&&e.tagName!=='CANVAS').filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.right>innerWidth+1||r.left<-1)||e.matches('button,.bar,b,h2,.tr,.vb')&&getComputedStyle(e).display!=='inline'&&e.scrollWidth>e.clientWidth+2}).map(e=>e.tagName+'.'+e.className+':'+e.textContent.slice(0,30)).slice(0,5)"""
ST="""()=>{const R=SdForge._.R(); if(!R) return null; const s=R.q[R.i-1]||{}, x=Array.isArray(s.x)?0:s.x; return {g:s.g,i:R.i,n:R.q.length,x:x&&{id:x.id,i:x.i,p:x.p,q:x.q,a:x.a,c:x.c,e:x.x&&(x.x.f?[x.x]:x.x)},end:!!document.querySelector('#fg .cast'),nx:!!document.querySelector('#fg [data-n]')}}"""
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300]) if 'access control' not in str(e) else None); g.on('dialog',lambda d:d.accept())
    c.add_init_script(f"localStorage.wr_ui_l='{'ru' if 'ru' in F else 'uk'}';window.SpeechRecognition=undefined;window.webkitSpeechRecognition=undefined;window.LanguageModel=undefined;")
    shot=lambda n: g.screenshot(path=f'{NAME}_{n}.png')
    g.goto(U+'sprint.html?tl='+tl); g.wait_for_selector('#forge .btn',timeout=40000); g.wait_for_timeout(2500); shot('home')
    ck(g.locator('#today [data-l]').count()==6,'новичок выбирает уровень'); g.click('#today [data-l="B1"]'); g.wait_for_selector('#today [data-go]:not([disabled])',timeout=40000); g.wait_for_timeout(400); g.evaluate("scrollTo(0,0)"); shot('today'); print('  ',g.inner_text('#today').replace('\n',' | ')[:200])
    g.click(f'#forge [data-k="{SH}"]'); g.wait_for_selector('#fg .wall button',timeout=20000); g.wait_for_timeout(300); shot('wall'); o=g.evaluate(OVER); ck(not o,'стена помещается',o)
    if FAM: g.evaluate("async f=>{const o=await SdForge._.cur();const i=o.F.v.findIndex(x=>x.f===f);document.querySelectorAll('#fg .wall button')[i].click()}",FAM)
    else: g.click('#fg [data-a=go]')
    seen={}; n=0; wrong='bad' in F
    while n<400:
        n+=1; g.wait_for_timeout(90); s=g.evaluate(ST)
        if not s: ck(False,'смена оборвалась'); break
        if s['end']: break
        if s['nx']: 
            try: g.click('#fg [data-n]',timeout=1500)
            except Exception: pass
            continue
        k=s['g']; x=s['x']
        if k not in seen: seen[k]=0; g.wait_for_timeout(750); shot('g_'+k); o=g.evaluate(OVER); ck(not o,f'{k} помещается',o)
        seen[k]+=1; miss=wrong and seen[k]%2==0
        try:
            if k=='hit': g.click('#fg .an',timeout=2000); g.wait_for_timeout(600)
            elif k in('vowel','copy'):
                g.evaluate("""([k,miss])=>{const R=SdForge._.R(),x=R.q[R.i-1].x,B=[...document.querySelectorAll('#fg .di button:not(.no)')];if(!B.length||document.querySelector('#fg .di .ok'))return;let r;if(k==='copy')r=B.find(b=>b.textContent.replace(/^die /,'')===x.p);else{const h=document.querySelector('#fg .k').textContent;const s=/минуле|прошедшее/.test(h)?'p':'q',f=s==='p'?x.p.split('/')[0]:x.q,v=SdForge._.vowelOk(x,s);r=B.find(b=>b.textContent===(v?v.v.toLowerCase():f))}if(!r)throw Error('нет верного варианта '+x.id+' '+B.map(b=>b.textContent));if(miss&&B.length>3){const w=B.find(b=>b!==r);w.click()}r.click()}""",[k,miss]); g.wait_for_timeout(700)
            elif k=='train': g.evaluate("""()=>{const w=[...document.querySelectorAll('#fg .wg')].filter(z=>z.classList.contains('f')).length,c=document.querySelector('#fg .wg.cur');if(!c)return;const T=document.querySelector('#fg .tr').textContent,R=SdForge._.R(),v=R.o.v.find(y=>[y.uk,y.ru].includes(T)&&[...document.querySelectorAll('#fg .ti button')].some(b=>b.textContent===y.i));const f=[v.i,v.p,v.q][+c.dataset.w];const b=[...document.querySelectorAll('#fg .ti button:not(:disabled)')].find(b=>b.textContent===f&&b.style.position!=='fixed');if(!b)throw Error('нет плитки '+f);b.click()}"""); g.wait_for_timeout(520)
            elif k=='scales': g.evaluate("""m=>{const w=document.querySelector('#fg .wt');if(!w||w.style.visibility==='hidden'||!w.textContent)return;const v=SdForge._.R().o.v.find(y=>y.q===w.textContent&&y.a!=='hs');const s=v.a==='s'?1:0;if(m)document.querySelector(`#fg [data-s="${1-s}"]`).click();document.querySelector(`#fg [data-s="${s}"]`).click()}""",miss); g.wait_for_timeout(500)
            elif k=='kilns': g.evaluate("""()=>{const t=document.querySelector('#fg [data-v]').textContent;if(!t||t.includes('·'))return;const v=SdForge._.R().o.v.find(y=>y.i===t),p=v.p.split('/')[0],k=v.i===p&&p===v.q?0:v.i===v.q?1:p===v.q?2:3;document.querySelectorAll('#fg .ki button')[k].click()}"""); g.wait_for_timeout(500)
            elif k=='catch':
                if seen[k]==25: shot('g_catch2')
                g.evaluate("""m=>{const R=SdForge._.R(),A=R.q[R.i-1].x,T=new Set(A.flatMap(x=>[x.p,...String(x.p).split('/'),x.q]));[...document.querySelectorAll('#fg .sk button:not(.ok):not(.no)')].forEach(b=>{const y=b.getBoundingClientRect().top;if(y<innerHeight*.75){const ok=T.has(b.textContent.replace(/^die /,''));if(ok||m&&Math.random()<.1)b.click()}})}""",wrong); g.wait_for_timeout(250)
            elif k=='gap':
                g.evaluate("""()=>{const e=document.querySelector('#fg .ax');if(!e)return;const R=SdForge._.R(),x=R.q[R.i-1].x;const P=x.x.map(y=>(y.p+y.q).match(/\\{([^}]+)\\}/)).filter(Boolean).map(m=>m[1]);const b=[...e.querySelectorAll('button')].find(b=>P.includes(b.dataset.x));b.click()}""")
                f=g.evaluate("""()=>{const R=SdForge._.R(),x=R.q[R.i-1].x,t=document.querySelector('#fg .mut').textContent;const e=x.x.find(y=>[y.uk,y.ru].includes(t));return e.f}""")
                if miss: g.fill('#fg .sn input','xyz'); g.click('#fg [data-o]'); g.wait_for_timeout(200)
                g.fill('#fg .sn input',f); g.click('#fg [data-o]'); g.wait_for_timeout(200)
            elif k=='chain':
                for i,v in enumerate([x['i'],x['p'],x['q']]):
                    q=g.locator('#fg .ch3 input[data-k]').nth(i)
                    if q.get_attribute('readonly') is None:
                        if miss and i==1: q.fill('xx'); g.click('#fg [data-o]'); q.fill('yy'); g.click('#fg [data-o]')
                        q.fill(v); g.click('#fg [data-o]'); g.wait_for_timeout(120)
            elif k=='two': g.fill('#fg .sn input',x['p']); g.click('#fg [data-o]')
            elif k=='magnet':
                if g.locator('#fg .pn').count(): 
                    if seen[k]<4: shot('g_pole')
                    g.click(f'#fg .pn [data-c="{x["c"]}"]')
                else: g.evaluate("([p,m])=>{const B=[...document.querySelectorAll('#fg .mg button.fl')];if(m){const w=B.find(b=>b.textContent!==p);w&&w.click()}const b=B.find(b=>b.textContent===p);b&&b.click()}",[x['p'],miss]); g.wait_for_timeout(900)
            elif k=='wires': g.evaluate("""()=>{const L=[...document.querySelectorAll('#fg [data-l]:not(.ok)')],Rr=[...document.querySelectorAll('#fg [data-r]:not(.ok)')],R=SdForge._.R();if(!L.length)return;const x=L[0],y=R.o.r.filter(z=>z.i===x.textContent).map(z=>z.p),r=Rr.filter(b=>y.includes(b.textContent));for(const b of r){x.click();b.click();if(x.classList.contains('ok'))break}}"""); g.wait_for_timeout(350)
            elif k=='gapp': g.fill('#fg .sn input',x['p']); g.click('#fg [data-o]')
        except Exception as e: ck(False,k,str(e)[:300]); shot('err'); break
        if er: break
    g.wait_for_timeout(2400); shot('end'); o=g.evaluate(OVER); ck(not o,'итог помещается',o); w=g.evaluate("JSON.parse(localStorage.sd_wd_%s).fg.w"%tl); ck(len(w)>2 and all(r['due']>0 for r in w.values()),'прогресс записан',w); print('  игры:',seen,'слов',len(w),'шагов',n); print('  ',g.inner_text('#fg .in').replace('\n',' | ')[:200])
    g.click('#fg [data-h]'); g.wait_for_timeout(800); ck(g.evaluate("document.querySelector('#fg').hidden"),'закрылось'); gl=g.evaluate("(JSON.parse(localStorage.sd_gl||'{}').L||[]).length"); ck(gl>5,'журнал игр пишет',gl)
    ck(not er,'ошибок JS нет',er); b.close()
print('ИТОГ:', 'чисто' if not bad else f'{bad} ✗'); sys.exit(bad>0)
