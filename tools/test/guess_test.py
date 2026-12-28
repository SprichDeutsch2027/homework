"""❄️ «Вгадай!» — все слова коллажа (mind.js + play.js): python3 tools/test/guess_test.py chromium|webkit W H [mob] [flow] /tmp/папка [адрес части 1 …]
Все слова в тесте, ‹ › листают слова, возврат из карточек и из соседнего упражнения, перезагрузка, состояние собеседника."""
import sys,threading,http.server,functools,os
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); bad=0
PS=[a for a in A if a.startswith('lessons/')] or ['lessons/de97_U15_A2_2026-12-25/part1.html']
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
ST="""()=>{const g=__gm.groups[__gm.std.cur()],n=document.querySelector('.mi-gl')&&document.querySelector('.mi-gl').closest('.mi-st'),L=n?[...n.querySelectorAll('.mi-lamps i')]:[],v=!!(n&&n.getClientRects().length);
 return {num:g.num,ck:g.ck||0,test:v,N:L.length,i:L.findIndex(x=>x.classList.contains('now')),done:L.filter(x=>/yes|nop/.test(x.className)).length,right:L.filter(x=>x.classList.contains('yes')).length,ans:n?n.querySelectorAll('.mi-ch button:disabled').length:0,opts:n?[...n.querySelectorAll('.mi-ch button')].map(b=>b.textContent):[],end:!!(n&&n.querySelector('.mi-fan')),
 cards:[...g.el.querySelectorAll('.sd-gm-fc')].filter(c=>c.getClientRects().length&&getComputedStyle(c).visibility!=='hidden').length,all:g.el.querySelectorAll('.sd-gm-fc').length}}"""
OUT="""()=>{const n=document.querySelector('.mi-gl').closest('.mi-st'),R=window.sdRing,b=n.firstElementChild;return [...b.querySelectorAll('button,p,.mi-pic')].filter(e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden').filter(e=>{const r=e.getBoundingClientRect();if(r.left<-1||r.right>innerWidth+1)return true;if(!(R&&R.on)||e.closest('.mi-fan'))return false;return [[r.left,r.top],[r.right,r.top],[r.left,r.bottom],[r.right,r.bottom]].some(([x,y])=>((x-R.cx)/R.Rx)**2+((y-R.cy)/R.R)**2>1.03)}).map(e=>e.className+':'+e.textContent.slice(0,20))}"""
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for P in PS:
        print('—',P,f'{W}×{H}',*sorted(F&{'mob','flow'})); c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200]) if 'access control' not in str(e) else None); nm=f"{D}/{E[0]}{W}_{P.split('/')[1][:12]}{'_flow' if 'flow' in F else ''}"
        if 'flow' in F: g.add_init_script("localStorage.sd_std='1'")
        def load():
            g.wait_for_function("window.__gm&&__gm.std",timeout=40000); g.wait_for_timeout(700); g.evaluate("__gm.go(__gm.groups.findIndex(x=>x.el.querySelector('img.collage')))"); g.wait_for_function("document.querySelector('.mi-gl,.sd-gm-flip')",timeout=20000); g.wait_for_timeout(2200)
        s=lambda: g.evaluate(ST); nxt=lambda: (g.evaluate("document.querySelector('.sd-gm-ok').click()"),g.wait_for_timeout(1100)); prv=lambda: (g.evaluate("document.querySelector('.sd-gm-prev').click()"),g.wait_for_timeout(1100))
        def to(k):
            for _ in range(12):
                if g.evaluate("__gm.std.cur()")==k: break
                g.evaluate(f"__gm.go({k})"); g.wait_for_timeout(900)
            g.wait_for_timeout(900)
        def ans(good=True):
            g.evaluate("""good=>{const st=document.querySelector('.mi-gl').closest('.mi-st'),B=[...st.querySelectorAll('.mi-ch button')],bg=st.querySelector('.mi-b>.mi-pic>span').style.backgroundPosition,f=[...document.querySelectorAll('.sd-gm-fc')].find(c=>c.querySelector('.sd-gm-ff').style.backgroundPosition===bg),w=f.querySelector('.sd-gm-fcap').textContent.replace(/\\s+/g,' ').trim();B.find(b=>(b.dataset.w===w)===good).click()}""",good)
        g.goto(U+P,wait_until='domcontentloaded'); load(); i0=g.evaluate("__gm.std.cur()"); x=s(); N=x['all']
        ck(x['test'] and x['N']==N and x['i']==0 and x['cards']==0,f'в тесте все слова коллажа ({N})',x); ck(not g.locator('.mi-gl ~ .mi-h').count(),'строки «Что это?» нет'); ck(len(set(x['opts']))==3,'три разных варианта',x['opts']); o=g.evaluate(OUT); ck(not o,'всё помещается',o); g.screenshot(path=nm+'_1.png')
        ans(); g.wait_for_timeout(2900); x=s(); ck(x['i']==1 and x['right']==1,'верно → сам дальше',x); ans(False); g.wait_for_timeout(3800); x=s(); ck(x['i']==2 and x['done']==2 and x['right']==1,'неверно → сам дальше',x)
        prv(); x=s(); ck(x['test'] and x['i']==1 and x['ans']==3 and x['num']==s()['num'],'‹ — предыдущее слово, тест на месте, ответ виден',x); g.wait_for_timeout(3600); x=s(); ck(x['i']==1,'на пройденном слове тест стоит, не убегает',x); g.screenshot(path=nm+'_back.png')
        prv(); ck(s()['i']==0,'‹ ещё раз'); nxt(); nxt(); x=s(); ck(x['i']==2 and x['ans']==0,'› › — снова на новое слово',x)
        to(i0+1); ck(not s()['test'] or 'flow' in F,'в другом упражнении теста нет'); to(i0); x=s(); ck(x['test'] and x['i']==2,'вернулись из другого упражнения — то же слово',x)
        ans(); g.wait_for_timeout(400); g.reload(wait_until='domcontentloaded'); load(); x=s(); ck(x['test'] and x['done']==3,'после перезагрузки тест и ответы на месте',x)
        if x['i']==2: nxt()
        for k in range(s()['i'],N):
            t=s(); assert t['i']==k and len(set(t['opts']))==3,(k,t); ans(); g.wait_for_timeout(2750)
        x=s(); g.wait_for_timeout(900); ck(x['end'] and x['done']==N and x['right']==N-1,'итог после последнего слова',x); o=g.evaluate(OUT); ck(not o,'итог помещается',o); g.screenshot(path=nm+'_end.png'); t=g.locator('.mi-st .mi-h').first.inner_text(); ck(str(N-1) in t and str(N) in t,'в итоге верное число',t)
        nxt(); g.wait_for_timeout(1000); ck(g.evaluate("[__gm.std.cur(),!!__gm.std.S.done[%d]]"%i0)==[i0+1,True],'› — следующее упражнение, это — сделано',g.evaluate("__gm.std.cur()")); g.screenshot(path=nm+'_next.png')
        to(i0); x=s(); ck(x['test'] and x['end'],'вернулись — итог, карточек нет',x); g.evaluate("document.querySelector('.mi-nx').click()"); g.wait_for_timeout(1800); ck(g.evaluate("__gm.std.cur()")==i0+1,'«Дальше» — следующее упражнение',g.evaluate("__gm.std.cur()"))
        to(i0); prv(); g.evaluate("document.querySelector('.mi-x[data-x]').click()"); g.wait_for_timeout(1500); x=s(); ck(not x['test'] and x['cards']>0 and x['ck']==0,'«К словам» — карточки с первой страницы',x); g.screenshot(path=nm+'_cards.png')
        prv(); x=s(); ck(x['test'] and x['i']==N-1,'‹ с первых карточек — снова тест',x); nxt(); x=s(); ck(x['end'],'› — итог',x); prv(); x=s(); ck(x['test'] and x['i']==N-1 and x['ans']==3,'‹ — последнее слово',x)
        # собеседник: старое состояние не перебивает новое, новое — принимается, при связи верно состояние ученика
        ev=lambda q,role,**k: (g.evaluate("([q,r,k])=>document.dispatchEvent(new CustomEvent('gm:recv',{detail:{role:r,mi:Object.assign({q},k)}}))",[q,role,k]),g.wait_for_timeout(700))
        ev({'a':[],'n':0,'x':1,'c':1},'s'); x=s(); ck(x['test'] and x['i']==N-1,'устаревшее состояние собеседника не закрывает тест',x); ev({'a':[],'n':4,'x':0,'c':999},'s'); x=s(); ck(x['i']==4 and x['done']==0,'новое состояние собеседника принято',x)
        ev({'a':[],'n':1,'x':0,'c':2},'t',own=1); x=s(); ck(x['i']==1,'связь: преподаватель берёт место ученика',x)
        r=g.evaluate("()=>{const o=[];const f=e=>e.detail.mi&&o.push(e.detail.mi);document.addEventListener('gm:send',f);document.dispatchEvent(new CustomEvent('gm:link',{detail:{role:'t'}}));document.dispatchEvent(new CustomEvent('gm:link',{detail:{role:'s'}}));document.removeEventListener('gm:send',f);return o.map(x=>[!!x.ask,!!x.own,!!x.q])}"); ck(r==[[True,False,False],[False,True,True]],'при связи шлёт только ученик',r)
        # старое состояние из пяти слов
        slug=P.split('/')[1]; g.evaluate("k=>{const s=JSON.parse(localStorage[k]);const a=s.q.a;delete s.q;s.g={a:['x','x','x','x','x'],n:5,x:1};localStorage[k]=JSON.stringify(s)}",f'sd_mi:{slug}:part1'); g.reload(wait_until='domcontentloaded'); load(); x=s(); ck(x['test'] and x['i']==5 and x['done']==5,'начатый раньше тест из 5 слов продолжается с шестого',x)
        ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),'нет бокового сдвига'); ck(not er,'без ошибок JS',er[:3]); c.close()
    print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
sys.exit(1 if bad else 0)
