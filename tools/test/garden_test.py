"""🌳 Сад слов (garden.js): python3 tools/test/garden_test.py chromium|webkit W H [mob] [ru] [en] [bad] [all] [xmas|plain] /tmp/папка — прогулка целиком, как ученик: каждая игра, ошибки JS, выход за экран, запись прогресса, повторение; all — каждое дерево и сочетание помещается."""
import sys,json,threading,http.server,functools,os,random
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); tl='en' if 'en' in F else 'de'; NAME=f'{D}/{E[0]}{W}_{tl}'+('p' if 'plain' in F else ''); random.seed(5)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_GET(s):
        try: super().do_GET()
        except (BrokenPipeError,ConnectionResetError): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
bad=0
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
OVER="""()=>[...document.querySelectorAll('#gd *')].filter(e=>!e.closest('svg')&&!e.closest('.lv')&&!e.closest('.kt')&&!e.matches('.pt,.gx-s')).filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.right>innerWidth+1||r.left<-1)||e.matches('button:not(.ok),.sign,.hub,h2,.tr')&&getComputedStyle(e).display!=='inline'&&e.scrollWidth>e.clientWidth+2}).map(e=>e.tagName+'.'+e.className+':'+e.textContent.slice(0,40)).slice(0,5)"""
LAP="""()=>{const o=[],B=[...document.querySelectorAll('#gd .bud,#gd .sign,#gd .tree .sign')].filter((e,i,a)=>a.indexOf(e)===i).map(e=>[e,(e.querySelector('span')||e).getBoundingClientRect()]);for(let i=0;i<B.length;i++)for(let j=i+1;j<B.length;j++){const a=B[i][1],b=B[j][1],w=Math.min(a.right,b.right)-Math.max(a.left,b.left),h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(w>3&&h>3)o.push(B[i][0].textContent.slice(0,24)+' × '+B[j][0].textContent.slice(0,24))}const F=[...document.querySelectorAll('#gd .fw span')],u=document.querySelector('#gd .hub');if(u){const a=u.getBoundingClientRect();F.forEach(e=>{const b=e.getBoundingClientRect(),w=Math.min(a.right,b.right)-Math.max(a.left,b.left),h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(w>3&&h>3)o.push('центр × '+e.textContent)})}return o}"""
ST="""()=>{const R=SdGarden._.R();if(!R)return null;const s=R.q[R.i-1]||{},x=Array.isArray(s.x)?0:s.x;return{g:s.g,i:R.i,n:R.q.length,x:x?{id:x.id,t:x.t,b:x.b,w:x.w}:0,end:!!document.querySelector('#gd .end'),nx:!!document.querySelector('#gd [data-n]')}}"""
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300]) if 'access control' not in str(e) else None); g.on('dialog',lambda d:d.accept())
    c.add_init_script(f"localStorage.wr_ui_l='{'ru' if 'ru' in F else 'uk'}';window.SpeechRecognition=undefined;window.webkitSpeechRecognition=undefined;")
    shot=lambda n: g.screenshot(path=f'{NAME}_{n}.png')
    g.goto(U+'sprint.html?tl='+tl+('&xmas=0' if 'plain' in F else '&xmas=1' if 'xmas' in F else '')); g.wait_for_selector('#garden .btn',timeout=40000); g.wait_for_timeout(1500); g.click('#today [data-l="A2"]'); g.wait_for_timeout(2500); g.locator('#garden').scroll_into_view_if_needed(); shot('card')
    g.click('#garden [data-k="go"]'); g.wait_for_selector('#gd .wall button',timeout=20000); g.wait_for_timeout(300); shot('wall'); o=g.evaluate(OVER); ck(not o,'сад помещается',o)
    if 'all' in F:
        n=g.evaluate("async()=>(await SdGarden._.cur()).T.length"); pr=[]
        for i in range(n):
            m=g.evaluate("""async i=>{const o=await SdGarden._.cur(),T=o.T[i];document.querySelector('#gd .in').innerHTML='<div class="q"></div>';SdGarden._.setR({o,A:[T],q:[],i:0,err:{},seen:{},done:new Set(),was:new Map(),all:0,ok:0});SdGarden._.G.grow(T);document.querySelectorAll('#gd .bud').forEach(b=>b.click());return T.k}""",i); g.wait_for_timeout(700); r=g.evaluate(OVER)+g.evaluate(LAP)
            if r: pr.append((m,r)); shot('bad_'+str(i))
            for j in range(g.evaluate("i=>SdGarden._.cur().then(o=>o.T[i].x.length)",i)):
                m=g.evaluate("([i,j])=>SdGarden._.cur().then(o=>{SdGarden._.G.bee(o.T[i].x[j]);return o.T[i].x[j].t})",[i,j]); g.wait_for_timeout(30); r=g.evaluate(OVER)+g.evaluate(LAP)
                if r: pr.append((m,r))
        ck(not pr,f'все {n} деревьев и сочетания помещаются',pr[:12]); print('ошибки JS:',er); b.close(); sys.exit(bool(bad or er))
    g.click('#gd [data-a=go]'); seen={}; n=0; wrong='bad' in F
    lim=__import__('time').time()+240
    while n<500 and __import__('time').time()<lim:
        n+=1; g.wait_for_timeout(80); s=g.evaluate(ST)
        if not s: ck(False,'прогулка оборвалась'); break
        if s['end']: break
        k=s['g']; x=s['x']
        if s['nx']:
            if k+'_2' not in seen: seen[k+'_2']=1; g.wait_for_timeout(500); shot('g_'+k+'2'); o=g.evaluate(OVER); ck(not o,f'{k} после ответа помещается',o)
            try: g.click('#gd [data-n]',timeout=1500)
            except Exception: pass
            continue
        if k not in seen: seen[k]=0; g.wait_for_timeout(700); shot('g_'+k); o=g.evaluate(OVER); ck(not o,f'{k} помещается',o)
        seen[k]+=1; miss=wrong and seen[k]%2==0
        try:
            if k=='grow': g.evaluate("()=>document.querySelectorAll('#gd .bud:not(.on)').forEach(b=>b.click())"); g.wait_for_timeout(650); (shot('g_grow1') if seen[k]==1 else 0); g.evaluate("()=>document.querySelectorAll('#gd .fr:not(.on)').forEach(b=>b.click())"); g.wait_for_timeout(200)
            elif k=='bee':
                if miss: g.evaluate("w=>[...document.querySelectorAll('#gd .fw')].find(b=>b.innerText.trim()===w).click()",x['w'][0]); g.wait_for_timeout(1100); shot('g_bee_no')
                g.evaluate("w=>[...document.querySelectorAll('#gd .fw')].find(b=>b.innerText.trim()===w).click()",x['b']); g.wait_for_timeout(750)
            elif k=='leaves': g.evaluate("""m=>{const s=document.querySelector('#gd .lf span').textContent.toLowerCase(),R=SdGarden._.R(),A=R.q[R.i-1].x,f=A.flatMap(x=>x.f.concat([x.key])).filter(f=>f.w.toLowerCase().replace(/^(der|die|das|sich) /,'')===s);if(!f.length)return;const c=f[0].c==='p'?'n':f[0].c;if(m)document.querySelector(`#gd .brs button:not([data-c=${c}])`).click();document.querySelector(`#gd .brs [data-c=${c}]`).click()}""",miss); g.wait_for_timeout(400)
            elif k=='graft': g.evaluate("""m=>{const R=SdGarden._.R(),f=R.q[R.i-1].x,B=[...document.querySelectorAll('#gd .sc button')],r=B.find(b=>b.firstChild.textContent===f.w);if(m)B.find(b=>b!==r).click();r.click()}""",miss); g.wait_for_timeout(600)
            elif k=='harvest': g.evaluate("""m=>{const R=SdGarden._.R(),A=R.q[R.i-1].x,T=new Set(A.map(x=>x.t)),B=[...document.querySelectorAll('#gd .hv button')];if(m||1)B.filter(b=>!T.has(b.textContent)).slice(0,1).forEach(b=>b.click());B.filter(b=>T.has(b.textContent)).forEach(b=>b.click())}""",miss); g.wait_for_timeout(300)
            elif k=='wind':
                if g.locator('#gd [data-s]').count(): g.click('#gd [data-s]'); g.wait_for_timeout(450); shot('g_wind1')
                g.evaluate("""()=>{const k=document.querySelector('#gd .kt'),R=SdGarden._.R(),T=new Set(R.q[R.i-1].x.map(x=>x.t));if(k&&k.className==='kt'){const b=document.querySelector(`#gd .yn [data-y="${T.has(k.textContent)?1:0}"]`);b&&!b.disabled&&b.click()}}"""); g.wait_for_timeout(300)
            elif k in('water','root'):
                w=g.evaluate("()=>{const R=SdGarden._.R(),x=R.q[R.i-1].x;return x.t||x.w}")
                if miss: g.fill('#gd input','xyz'); g.click('#gd [data-k]'); g.wait_for_timeout(200); shot('g_'+k+'_no')
                g.fill('#gd input',w.upper() if seen[k]==1 else w); g.press('#gd input','Enter'); g.wait_for_timeout(300)
        except Exception as e: print('  !',k,str(e)[:200])
    g.wait_for_timeout(2200); shot('end'); ck({'grow','bee','leaves','graft','harvest','water','root'}<=set(seen),'все игры были',sorted(seen)); print('  заданий',g.evaluate("SdGarden._.R().q.length"))
    w=g.evaluate("t=>{const w=(JSON.parse(localStorage['sd_wd_'+t]).fg||{}).w||{};return Object.entries(w).filter(x=>x[0][0]==='t').map(x=>[x[0],x[1].b,Math.round((x[1].due-Date.now())/36e5)])}",tl); ck(len(w)>=6 and all(x[1]>0 and x[2]>0 for x in w),'прогресс записан',w[:5]); print('  ',len(w),w[:3])
    g.click('#gd [data-home]'); g.wait_for_timeout(400)
    g.evaluate("t=>{const S=JSON.parse(localStorage['sd_wd_'+t]);for(const k in S.fg.w){S.fg.w[k].due=Date.now()-1000;S.fg.w[k].t-=864e5*2;if(S.fg.w[k].lt)S.fg.w[k].lt-=864e5*2}localStorage['sd_wd_'+t]=JSON.stringify(S)}",tl); g.goto(U+f'sprint.html?go=forge&rev=1&sh=t&tl={tl}'+('&xmas=0' if 'plain' in F else '')); g.wait_for_selector('#gd input',timeout=30000); g.wait_for_timeout(500); shot('rev'); ck(True,'повторение открывается по ссылке')
    ck(not er,'без ошибок JS',er); b.close()
print('ИТОГ','всё прошло' if not bad else f'не прошло: {bad}'); sys.exit(bool(bad))
