# быстрый осмотр мест: schau.py WxH st… → out/sch_<W>_<n>.jpg: разговор | дальняя точка | предметы
import sys,cv2,numpy as np
from playwright.sync_api import sync_playwright
W,H=map(int,sys.argv[1].split('x'));L=[int(x) for x in sys.argv[2:]]
JS='''async st=>{const S=SdS,z=await S.thema(st),B=S.B,V=B.V;S.alleWeg();B.aus=1;const o=await B.zeig(z.ort),h=innerHeight>innerWidth,p0=S.PL[z.ort]||S.stellen(o),pl=h?{w:[0,S.zN()],v:p0.v,g:S.PL[z.ort]?[-1.15,-3.4]:[Math.min(p0.g[0],-.95),Math.min(p0.g[1],-3.2)]}:p0;S.einst(h?.3:.2);
const w=await S.mensch(z.wirt[0],z.wirt[1]),p=await S.mensch(z.guide[0],z.guide[1]);const Z=(n)=>{for(let i=0;i<14;i++)B.schritt(.05,1);B.r.render(B.s,B.c)};window._t={S,z,o,w,p,pl,Z};
w.stell(pl.w[0],pl.w[1],0);p.stell(pl.g[0],pl.g[1],pl.g[0]<0?.7:-.7);await w.spiel('idle',{ein:0});await p.spiel('idle',{ein:0});B.schritt(.01,1);S.nah(w,pl.w[1]);w.schau('du');p.schau(w);Z();return [z.ort,pl.v.map(x=>+x.toFixed(1)),pl.g.map(x=>+x.toFixed(1)),+o.L.toFixed(2)]}'''
J2='''()=>{const{S,z,o,w,p,pl,Z}=_t;const s1=S.platz(o,z.d,pl.w),s2=S.platz(o,z.d,pl.g,s1);w.stell(pl.v[0],pl.v[1],0);p.stell(pl.g[0],pl.g[1],.2);Z()}'''
J3='''()=>{const{S,z,o,w,p,pl,Z}=_t;const s1=S.platz(o,z.d,pl.w),s2=S.platz(o,z.d,pl.g,s1);w.stell(s1[0],s1[1],-.35);p.stell(s2[0],s2[1],.2);S.einst(0);Z();const P=S.punkte(z.d,o);P.f();Z();for(const q of P)q.b.classList.add('zeig');const zu=[];const Q=P.map(q=>[S.B.proj(q.p),q.d[0]]);for(const m of[w,p]){const a=S.B.proj(m.kopf.getWorldPosition(q3(m)).setY(m.kopf.getWorldPosition(q3(m)).y+.15)),f=S.B.proj(m.o.position.clone()),hw=(f.y-a.y)*.17;for(const[s,n]of Q)if(Math.abs(s.x-f.x)<hw&&s.y>a.y&&s.y<f.y)zu.push(n)}return zu}'''
R=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);g=b.new_page(viewport={'width':W,'height':H},has_touch=W<800,is_mobile=W<800);g.on('console',lambda m:print('C',m.text[:200]) if m.type=='error' and '404' not in m.text else None);g.on('pageerror',lambda e:print('E',e))
    g.goto('http://localhost:8123/stadt.html?test=1&ab=karte');g.wait_for_selector('#plan',timeout=60000);g.evaluate("document.querySelector('#plan').remove();document.querySelector('#schw').remove();document.querySelector('#unten').innerHTML='';window.q3=m=>m.o.position.clone();0")
    for st in L:
        try: i=g.evaluate(JS,st)
        except Exception as e: print(st,'ОШИБКА',str(e)[:200]);continue
        s=lambda:cv2.resize(cv2.imdecode(np.frombuffer(g.screenshot(type='jpeg',quality=88),'u1'),1),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        a=s();g.evaluate(J2);c=s();z=g.evaluate(J3);d=s();g.evaluate("document.querySelector('#punkte').innerHTML='';SdS.B.tick=[]")
        0 and cv2.putText(a,f'{st} {i[0]} v{i[1]} g{i[2]} L{i[3]}',(6,22),0,.5,(0,0,255),2);print(st,i,'закрыто:',z,flush=True);R.append(np.hstack([a,c,d]))
        cv2.imwrite(f'/tmp/w3/out/sch_{W}_{st}.jpg',R[-1])
