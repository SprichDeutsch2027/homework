"""🏔 Рівні A1–B1 (levels.js): python3 tools/test/levels_test.py chromium|webkit W H [mob] [ru] [en] [A2|B1] [thaw] [fail] /tmp/папка"""
import sys,json,threading,http.server,functools,os
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); LV=next((l for l in('A2','B1','B2','C1') if l in F),'A1'); tl='en' if 'en' in F else 'de'; NAME=f'{D}/{E[0]}{W}_{tl}{LV}'
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
bad=0
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F and E!='x',has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300])); g.on('dialog',lambda d:d.accept())
    c.add_init_script(f"window.__thTest=1;localStorage.wr_ui_l='{'ru' if 'ru' in F else 'uk'}';window.SpeechRecognition=undefined;window.webkitSpeechRecognition=undefined;window.LanguageModel=undefined;")
    shot=lambda n,full=False: g.screenshot(path=f'{NAME}_{n}.png')
    over=lambda s: g.evaluate("(s)=>[...document.querySelectorAll(s+' *')].filter(e=>!e.closest('svg')).filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.right>innerWidth+1||r.left<-1)||e.matches('button,.w,b,span,p,h2,h3')&&getComputedStyle(e).display!=='inline'&&e.clientWidth&&e.scrollWidth>e.clientWidth+2}).map(e=>(e.className||e.tagName)+':'+(e.textContent||'').slice(0,30)).slice(0,5)",s)
    g.goto(U+'sprint.html?tl='+tl); g.wait_for_selector('#lvls .pk button small',timeout=30000); g.wait_for_timeout(1500); shot('home'); ck(not over('#lvls'),'карточка помещается',over('#lvls'))
    g.click(f'#lvls [data-lv={LV}]'); g.wait_for_selector('#lv .stn'); g.wait_for_timeout(400); shot('map'); n=g.locator('.stn').count(); print('  станций:',n,g.inner_text('.lvb').replace('\n',' ')); ck(not over('#lv'),'карта помещается',over('#lv')); ck(n>15,'станции есть',n)
    ck(g.evaluate("(()=>{const R=[...document.querySelectorAll('.stn')].map(e=>e.getBoundingClientRect());return R.every((a,i)=>R.every((b,j)=>i===j||Math.hypot(a.x-b.x,a.y-b.y)>a.width))})()"),'станции не накладываются')
    g.click('[data-a=ex]'); g.wait_for_timeout(300); shot('expr'); ck(not over('#lv'),'выражения помещаются',over('#lv')); ck(g.locator('.wl li').count()>=20,'выражения есть'); print('  без примера:',g.evaluate("[...document.querySelectorAll('.wl li')].filter(l=>!l.querySelector('small')).length")); g.click('[data-a=map]')
    g.click('.stn >> nth=2'); g.wait_for_timeout(300); shot('station'); ck(not over('#lv'),'станция помещается',over('#lv')); tot=g.locator('.wl li').count(); g.click('.wl .kn >> nth=0'); ck(g.get_attribute('.wl .kn >> nth=0','aria-pressed')=='true','«уже знаю» отмечается')
    if 'thaw' in F:
        g.click('[data-a=learn]'); g.wait_for_selector('.th .th-st',timeout=40000); g.wait_for_timeout(1000); shot('thaw'); ks=g.evaluate("Thaw._cur()._.W.map(o=>o.w)"); print('  слова:',ks); inst=g.evaluate("([k,s])=>SdLevels._.DATA[k].ST[2].map(o=>o.w)",[tl+LV,0]); ck(all(k in inst for k in ks),'слова — этой станции',[k for k in ks if k not in inst])
        g.click('.th button >> nth=0'); g.wait_for_timeout(1000); ck(g.locator('#lv:not([hidden]) .wl').count()==1,'после Розморозки — снова станция'); shot('back')
    def solve(n,good):
        for i in range(n):
            g.wait_for_selector('#qb:empty',state='attached',timeout=8000); k=g.evaluate("()=>{const z=SdLevels._.quiz(),q=z.Q[z.i];return [z.i,q.kind,q.right||'',q.o.w,q.o.ex,(q.opts||[]).length]}")
            if k[1] not in seen: seen.add(k[1]); g.wait_for_timeout(250); shot(f'q{k[1]}'); o=over('#lv'); ck(not o,f'вопрос вида {k[1]} помещается',o)
            ok=i<good
            if k[1]==4: g.fill('#qi',k[3] if ok else 'xx'); g.click('#qf [type=submit]')
            else:
                g.evaluate("([ok,r])=>{const B=[...document.querySelectorAll('.opt')];const b=B.find(x=>(x.textContent===r)===ok);b.click()}",[ok,k[2]])
            if not ok: g.wait_for_selector('#qgo'); g.click('#qgo')
            else: g.wait_for_timeout(820)
    seen=set(); g.click('[data-a=check]'); g.wait_for_selector('.qz .kind'); solve(15,9); g.wait_for_selector('.q.end'); shot('st_fail'); ck(not over('#lv'),'итог помещается',over('#lv')); g.click('[data-a=check]'); g.wait_for_selector('.qz .kind'); solve(15,14); g.wait_for_selector('.q.end'); shot('st_ok'); g.click('[data-a=map]'); g.wait_for_timeout(300); ck('on' in g.get_attribute('.stn >> nth=2','class'),'станция зажглась'); shot('map2')
    g.click('[data-a=exam]'); g.wait_for_timeout(200); shot('exam'); g.click('[data-a=exgo]'); g.wait_for_selector('.qz .kind'); N=g.evaluate("SdLevels._.quiz().Q.length"); print('  вопросов:',N,'видов:',g.evaluate("SdLevels._.quiz().Q.reduce((a,q)=>(a[q.kind]=(a[q.kind]||0)+1,a),{})"),'выражений:',g.evaluate("SdLevels._.quiz().Q.filter(q=>q.o.x).length"))
    solve(N,20 if 'fail' in F else N-2); g.wait_for_selector('.q.end'); g.wait_for_timeout(900); shot('exam_end'); ck(not over('#lv'),'итог экзамена помещается',over('#lv'))
    if 'fail' not in F:
        ck(g.locator('.ctf').count()==1,'грамота есть'); g.fill('#cn','Олена Коваленко'); g.wait_for_timeout(600); open(NAME+'_cert.png','wb').write(__import__('base64').b64decode(g.evaluate("document.querySelector('.ctf').toDataURL().split(',')[1]"))); ck((g.get_attribute('#cs','href') or '').startswith('blob:'),'картинку можно сохранить')
        g.click('#rst'); g.wait_for_timeout(300)
    g.click('.tb [data-a=map]'); g.wait_for_timeout(300); shot('map3'); g.click('[data-a=close]'); g.wait_for_timeout(500); shot('home2'); st=json.loads(g.evaluate(f"localStorage.sd_wd_{tl}")); print('  S.lx',json.dumps(st.get('lx'),ensure_ascii=False)[:200],'слов',len(st['w'])); ck(st['lx'][LV].get('e'),'результат экзамена записан')
    g.goto(U+f'sprint.html?lv=B1&tl={"de" if tl=="en" else "en"}'); g.wait_for_selector('#lv .stn',timeout=20000); g.wait_for_timeout(300); ck(g.inner_text('.lvh h2')=='B1','адрес ?lv= открывает карту'); g.click(f'#lv [data-tl={tl}]'); g.wait_for_timeout(1500); g.wait_for_selector('#lv .stn'); ck(g.locator(f'#lv [data-tl={tl}].on').count()==1,'язык переключается')
    ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
