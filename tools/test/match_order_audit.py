#!/usr/bin/env python3
"""Аудит сопоставлений в круге (23.12): на каких страницах пар ответ стоит прямо напротив своего начала (должно быть 0) и сколько страниц по 2 пары.
Запуск:  python3 tools/test/match_order_audit.py [фильтр-урока] [ширинаxвысота]      (1100x640 ≈ круг с окнами видеоурока)
Порядок правого столбца на странице — play.js mOrder."""
import sys,os,glob,re,mimetypes
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); B='http://site.test/homework/'
flt=sys.argv[1] if len(sys.argv)>1 else ''; W,H=map(int,(sys.argv[2] if len(sys.argv)>2 else '1440x900').split('x')); shot=sys.argv[3] if len(sys.argv)>3 else ''
def route(r):
    u=r.request.url
    if u.startswith(B):
        p=u[len(B):].split('?')[0].split('#')[0]; f=os.path.join(R,p)
        if os.path.isfile(f): return r.fulfill(path=f,headers={'content-type':mimetypes.guess_type(f)[0] or 'application/octet-stream'})
        return r.fulfill(status=404,body='nf')
    if 'script.google.com' in u: return r.fulfill(status=200,body='{}',headers={'content-type':'application/json'})
    return r.abort()
JS='''i=>{const g=window.__gm.groups[i],m=g.el.querySelector('.match');if(!m)return null;const E=window.siteLX&&siteLX.ex(g.num);if(!E)return {n:g.num,nokey:1};
const key={};E.a.map(x=>String(x.a||'')).join(', ').toLowerCase().replace(/(?:^|[\\s,;])(\\d{1,2})\\s*[-–—:.)]?\\s*([a-z])(?![a-zа-яäöüß])/g,(_,a,b)=>{key[a]=key[a]||b});if(Object.keys(key).length<2)E.a.forEach((x,i)=>{const q=String(x.a||'').trim().toLowerCase().match(/^([a-z])[.)]?$/);if(q)key[i+1]=q[1]});
const C=[...m.children].filter(x=>x.tagName==='DIV'&&!x.matches('.lx-lines,.sd-gm-thr')),L=[],Q=[];const nn=c=>((c.querySelector('.n')||{}).textContent||'').trim().replace(/[.)]/g,'').toLowerCase();
for(let k=0;k+2<C.length;k+=3){const a=C[k],b=C[k+2];if(a.getClientRects().length&&a.textContent.trim()){const r=a.getBoundingClientRect();L.push([nn(a),r.top,r.bottom])}if(b.getClientRects().length){const r=b.getBoundingClientRect();Q.push([nn(b),(r.top+r.bottom)/2])}}
const opp=L.filter(([n,t,b])=>Q.some(([q,y])=>q===key[n]&&y>t-4&&y<b+4)).length;return {n:g.num,L:L.length,Q:Q.length,opp,ord:L.map(l=>l[0]).join('')+'|'+Q.sort((a,b)=>a[1]-b[1]).map(q=>q[0]).join('')}}'''
tot=allopp=bad=two=0; er=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); c=b.new_context(viewport={'width':W,'height':H}); c.route('**/*',route); c.add_init_script("try{localStorage.setItem('wr_ui_l','uk');localStorage.removeItem('sd_fx')}catch(e){}")
    pg=c.new_page(); pg.on('pageerror',lambda e:er.append(str(e)[:120]))
    for f in sorted(glob.glob(R+'/lessons/*/part*.html')):
        s=os.path.relpath(f,R)
        d=re.search(r'_(\d{4}-\d{2}-\d{2})',s)
        if flt not in s or not d or d.group(1)<'2026-12-12' or 'class="match' not in open(f,encoding='utf-8').read(): continue
        pg.goto(B+s+'?play=1'); pg.wait_for_timeout(1500); n=pg.evaluate("()=>window.__gm&&__gm.groups?__gm.groups.length:0")
        for i in range(n):
            if not pg.evaluate(f"()=>!!__gm.groups[{i}].el.querySelector('.match')"): continue
            pg.evaluate(f"()=>__gm.go({i})"); pg.wait_for_timeout(1100); k=pg.evaluate(f"()=>{{const g=__gm.groups[{i}];return g.cks?g.cks.length:1}}")
            out=[]
            for j in range(k):
                if j: pg.evaluate(f"()=>__gm.ck({j})"); pg.wait_for_timeout(650)
                x=pg.evaluate(JS,i)
                if not x or x.get('nokey'): continue
                tot+=1; two+=x['L']==2; bad+=x['opp']>0; allopp+=x['opp']==x['L']; out.append(f"{x['ord']} напротив {x['opp']}/{x['L']}")
                if shot and x['n']==shot: pg.screenshot(path=f'/tmp/m_{shot}_{j}.png')
            if out: print(s.split('/')[1][:26],s[-10:-5],x['n'] if x else '',' ; '.join(out),flush=True)
print('страниц',tot,'по 2 пары',two,'есть ответ напротив',bad,'ВСЕ ответы напротив',allopp,'ошибки',er[:5])
