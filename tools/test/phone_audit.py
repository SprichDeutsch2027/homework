"""Телефон: что вылезает за край на страницах уроков (390 px, обычная страница). python3 tools/test/phone_audit.py [ширина] [файл со списком страниц]
Каждая страница: боковой сдвиг и самые крупные элементы за правым краем (внутри прокручиваемых блоков — не считаются)."""
import sys,threading,http.server,functools,os,glob,json
from concurrent.futures import ThreadPoolExecutor
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; W=int(A[0]) if A and A[0].isdigit() else 390; R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')
L=open(A[-1]).read().split() if A and os.path.isfile(A[-1]) else sorted(os.path.relpath(f,R) for f in glob.glob(R+'/lessons/*/part*.html'))
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
class T(http.server.ThreadingHTTPServer):
    def handle_error(s,*a): pass
srv=T(('127.0.0.1',0),functools.partial(S,directory=R)); threading.Thread(target=srv.serve_forever,daemon=True).start()
JS="""()=>{const W=innerWidth,out=[];const clip=e=>{for(let q=e.parentElement;q&&q!==document.body;q=q.parentElement){const s=getComputedStyle(q);if(/auto|scroll/.test(s.overflowX)&&q.getBoundingClientRect().right<=W+2)return true}return false};
document.querySelectorAll('.page .ex.gm-show *').forEach(e=>{if(!e.textContent.trim()&&!/^(IMG|BUTTON|INPUT|CANVAS)$/.test(e.tagName)||e.closest('[aria-hidden=true]'))return;const r=e.getBoundingClientRect();if(!r.width||!r.height||r.right<=W+3&&r.left>=-3||r.left>=W+400)return;if(e.closest('svg')&&e.tagName!=='svg')return;const s=getComputedStyle(e);if(s.visibility==='hidden'||s.opacity==='0'||s.position==='fixed'||clip(e))return;if(out.some(o=>o.e.contains(e)))return;out.push({e,r})});
return {w:W,sw:document.documentElement.scrollWidth,ring:document.documentElement.classList.contains('gm-ring'),o:out.slice(0,6).map(({e,r})=>{const x=e.closest('.ex'),n=x&&x.querySelector('.num');return [n?n.textContent.trim():'',e.tagName.toLowerCase()+'.'+(e.getAttribute('class')||'').split(' ').slice(0,3).join('.'),Math.round(r.left),Math.round(r.right),e.textContent.trim().slice(0,40)]})}}"""
CUR="()=>[...document.querySelectorAll('.page .ex')].findIndex(e=>e.classList.contains('gm-show'))"
def job(part):
    out=[]
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(viewport={'width':W,'height':844},is_mobile=True,has_touch=True)
        c.route('**/*',lambda r:r.continue_() if r.request.url.startswith('http://127.0.0.1') and not r.request.url.endswith(('.mp3','.m4a')) else r.abort())
        for f in part:
            g=c.new_page()
            try:
                g.goto(f'http://127.0.0.1:{srv.server_port}/{f}',wait_until='domcontentloaded',timeout=30000); g.wait_for_timeout(2600); d=g.evaluate(JS); seen={g.evaluate(CUR)}
                for _ in range(16):                                        # следующее упражнение
                    if not g.evaluate("()=>{const b=document.querySelector('.sd-gm-skip');if(!b||!b.offsetParent)return false;const n=Date.now,q=performance.now.bind(performance);window.__sh=(window.__sh||0)+3000;if(!window.__dn){window.__dn=n.bind(Date);window.__pn=q}Date.now=()=>__dn()+__sh;performance.now=()=>__pn()+__sh;b.click();return true}"): break
                    g.wait_for_timeout(1250); n=g.evaluate(CUR)
                    if n in seen: break
                    seen.add(n); z=g.evaluate(JS); d['o']+=z['o']; d['sw']=max(d['sw'],z['sw'])
                d['n']=len(seen)
            except Exception as e: d={'err':str(e)[:120]}
            out.append((f,d)); g.close()
        b.close()
    return out
N=2
with ThreadPoolExecutor(N) as ex: Z=sorted(sum(ex.map(job,[L[i::N] for i in range(N)]),[]))
bad=0
for f,d in Z:
    if d.get('err') or d.get('ring') or d['sw']>d['w']+1 or d['o']: bad+=1; print(f, d.get('err') or (('КРУГ ' if d['ring'] else '')+f"ширина {d['w']}/{d['sw']}"), *(d.get('o') or []), sep='\n   ')
print(f"страниц {len(Z)}, упражнений {sum(d.get('n',0) for _,d in Z)}, с замечаниями {bad}")
