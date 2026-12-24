"""⚡ Гроза (groza.js): python3 tools/test/groza_test.py chromium|webkit W H [mob] [ru] [en] [act] [vt2] [bad] [N=25] [src=B1] /tmp/папка"""
import sys,json,threading,http.server,functools,os,random
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); tl='en' if 'en' in F else 'de'
opt=lambda n,d: next((a.split('=')[1] for a in A if a.startswith(n+'=')),d); N=int(opt('N','25')); SRC=opt('src','A2'); NAME=f'{D}/{E[0]}{W}_{tl}{SRC}'; random.seed(3)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
bad=0
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
CUR="""()=>{const R=SdGroza._.R(); if(!R||!R.it) return null; const it=R.it,C=SdGroza._.C(),o=C.info(it.k); const vis=s=>!!document.querySelector('#gz '+s);
 return {k:it.k,kind:it.st===0?'guess':it.kind,w:o.w,tr:C.tr(o),f:it.e&&it.e.f,ft:vis('.ft'),op:[...document.querySelectorAll('#gz .op button')].map(b=>b.textContent),pc:vis('.ti')?SdGroza._.pieces(o,it.k):null,inp:vis('form input'),quiet:vis('#qt'),rain:vis('#rt'),end:vis('.st'),ask:vis('.ask'),left:R.G?R.G.L.length:-1,ids:R.ids.length}}"""
OVER="""()=>[...document.querySelectorAll('#gz *,.gzp *')].filter(e=>!e.closest('svg')&&!e.matches('.mic')&&e.tagName!=='CANVAS').filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.right>innerWidth+1||r.left<-1)||e.matches('button,.w,b,h2,h3')&&getComputedStyle(e).display!=='inline'&&e.scrollWidth>e.clientWidth+2}).map(e=>e.tagName+'.'+e.className+':'+e.textContent.slice(0,30)).slice(0,4)"""
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300]) if 'access control' not in str(e) else None); g.on('dialog',lambda d:d.accept())
    c.add_init_script(f"window.__thTest=1;localStorage.wr_ui_l='{'ru' if 'ru' in F else 'uk'}';window.SpeechRecognition=undefined;window.webkitSpeechRecognition=undefined;window.LanguageModel=undefined;")
    shot=lambda n: g.screenshot(path=f'{NAME}_{n}.png')
    g.goto(U+'sprint.html?tl='+tl); g.wait_for_selector('#groza .btn',timeout=30000); g.wait_for_timeout(1500); shot('home'); g.click('#groza [data-g=open]'); g.wait_for_selector('#gz [data-n]',timeout=30000)
    g.click(f'#gz [data-s="l:{SRC}"]'); g.wait_for_function("s=>document.querySelector(`#gz [data-s='l:${s}']`).getAttribute('aria-pressed')==='true'",arg=SRC); g.click(f'#gz [data-n="{N}"]') if N in(10,25,50,100,200) else 0
    g.click(f'#gz [data-act="{1 if "act" in F else 0}"]')
    if 'vt2' in F: g.click('#gz .vt'); g.wait_for_timeout(200); shot('vt'); ck(not g.evaluate(OVER),'выбор напряжения помещается',g.evaluate(OVER)); g.click('.gzp [data-v="2"]')
    g.wait_for_timeout(300); shot('setup'); ck(not g.evaluate(OVER),'начало помещается',g.evaluate(OVER)); print('  ',g.inner_text('#gz .pz').replace('\n',' | ')[:330])
    g.click('#gz [data-a=go]'); seen=set(); steps=0; log=[]; wrong=0
    while steps<N*8+60:
        steps+=1; g.wait_for_timeout(60); s=g.evaluate(CUR)
        if not s: continue
        if s['end']: break
        if s['quiet']: shot('quiet'); ck(not g.evaluate(OVER),'тишина помещается'); g.click('#gz [data-a=sk]'); continue
        if s['rain']:
            ws=g.evaluate("SdGroza._.R().cur.slice(0,3).map(k=>SdGroza._.C().info(k).w)")
            for w in ws: g.fill('#gz input',w); g.wait_for_timeout(40)
            ck(g.locator('#gz .rl span').count()>=2,'дождь засчитывает слова',ws); shot('rain'); g.click('#gz [data-a=sk]'); g.wait_for_timeout(200); continue
        if s['ask']: shot('ask'); ck(not g.evaluate(OVER),'советчик помещается'); g.click('#gz .ask [data-z="1"]'); continue
        if s['ft']: g.click('#gz .ft .d, #gz .ft .nxt',timeout=3000); continue
        kd=s['kind']; key=kd+('b' if s['pc'] else 'i' if s['inp'] else 'o')
        if key not in seen: seen.add(key); g.wait_for_timeout(250); shot('k_'+key); o=g.evaluate(OVER); ck(not o,f'вид {key} помещается',o)
        ok=random.random()>(.45 if 'bad' in F else .15)
        if kd=='say': g.click('#gz .mic'); g.wait_for_timeout(120); shot('say2') if 'say2' not in seen else 0; seen.add('say2'); g.click('#gz [data-v="%d"]'%ok)
        elif s['inp']: g.fill('#gz input',s['w'] if ok else 'xxx'); g.click('#gz form [type=submit]')
        elif s['pc']:
            if ok:
                for x in s['pc']: g.evaluate("x=>[...document.querySelectorAll('#gz .ti button')].find(b=>!b.disabled&&b.textContent.toLowerCase()===x.toLowerCase()).click()",x)
            else: g.click('#gz [data-a=idk]')
        else:
            r=s['tr'] if kd in('guess','hear','ctx','mean') else s['f'] if kd=='gapw' and s['f'] in s['op'] else s['w']
            if r not in s['op']: ck(False,'нет верного ответа среди вариантов',s); break
            if len(set(s['op']))!=len(s['op']) or len(s['op'])<(3 if kd=='guess' else 4): ck(False,'варианты',s)
            i=s['op'].index(r); i=i if ok else (i+1)%len(s['op']); g.click(f'#gz .op [data-i="{i}"]')
        log.append(kd); wrong+=not ok; g.wait_for_timeout(60); fk=('fo' if ok else 'fn')+(kd if kd=='guess' else '')+('s' if g.locator('#gz .ft .bt button').count()>1 else '')
        if fk not in seen: seen.add(fk); g.wait_for_timeout(200); shot('f_'+fk); o=g.evaluate(OVER); ck(not o,f'ответ {fk} помещается',o)
    g.wait_for_timeout(700); shot('end'); ck(g.locator('#gz .st').count()==1,'конец волны'); print('  вопросов:',len(log),{k:log.count(k) for k in set(log)},'неверных',wrong,'|',g.inner_text('#gz .st').replace('\n',' '))
    st=json.loads(g.evaluate(f"localStorage.sd_wd_{tl}")); w=st['w']; print('  слов в памяти:',len(w),'осталось в плане:',st.get('gz') and len(st['gz']['L'])); ck(all(r.get('due',0)>0 for r in w.values()),'у всех слов назначен день')
    g.click('#gz [data-a=close]'); g.wait_for_timeout(500); shot('home2')
    # грім: прошли сутки
    g.evaluate("()=>{const S=SdGroza._.C().S();for(const k in S.w){S.w[k].due=Date.now()-1000;S.w[k].lt=Date.now()-864e5}SdGroza._.C().save()}"); g.reload(); g.wait_for_selector('#groza [data-g=due]',timeout=20000); shot('home_due'); ck(g.locator('#mem canvas').is_visible(),'небо памяти видно'); g.locator('#mem').scroll_into_view_if_needed(); g.wait_for_timeout(400); g.locator('#mem').screenshot(path=f'{NAME}_sky.png'); g.locator('#mem input').evaluate('e=>{e.value=21;e.dispatchEvent(new Event("input"))}'); g.wait_for_timeout(200); g.locator('#mem').screenshot(path=f'{NAME}_sky21.png'); g.click('#groza [data-g=due]'); g.wait_for_function("()=>SdGroza._.R()&&SdGroza._.R().it",timeout=30000); g.wait_for_timeout(300); s=g.evaluate(CUR); print('  гром:',s['kind'],s['w']); shot('thunder')
    if s['kind']=='say': g.click('#gz .mic'); g.wait_for_timeout(120); g.click('#gz [data-v="1"]')
    elif s['inp']: g.fill('#gz input',s['w']); g.click('#gz form [type=submit]')
    elif s['pc']: [g.evaluate("x=>[...document.querySelectorAll('#gz .ti button')].find(b=>!b.disabled&&b.textContent.toLowerCase()===x.toLowerCase()).click()",x) for x in s['pc']]
    else: g.click(f"#gz .op [data-i=\"{s['op'].index(s['tr'] if s['kind'] in('hear','ctx','mean') else s['f'] if s['f'] in s['op'] else s['w'])}\"]")
    g.wait_for_timeout(300); shot('thunder_ok'); ck(g.locator('#gz .mcv').count()==1,'кривая памяти в ответе'); g.wait_for_timeout(1500); shot('curve'); ck(not g.evaluate(OVER),'ответ грома помещается',g.evaluate(OVER)); ck('км' in g.inner_text('#gz .ft'),'ставка выиграна'); g.click('#gz [data-r=bad]'); g.wait_for_timeout(150); shot('bad'); g.click('.gzp [data-q=s]'); ck(g.evaluate("JSON.parse(localStorage.sd_qc||'[]').length")==1,'замечание записано')
    ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
