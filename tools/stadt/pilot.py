# автопилот: pilot.py WxH ui имя сек запрос [запрос…] — запрос: "tl=de&ab=auf&st=5" ; LS через ENV LS='{"k":"v"}'
import sys,time,json,os
from playwright.sync_api import sync_playwright
W,H=map(int,sys.argv[1].split('x'));ui,n,sec=sys.argv[2],sys.argv[3],float(sys.argv[4]);Q=sys.argv[5:]
P=r'''(()=>{if(window.__p)return;const L=window.__p={log:[],t:Date.now(),s:'',falsch:0,schuss:[]};const q=s=>document.querySelector(s),A=s=>[...document.querySelectorAll(s)];let n=0,rz=null,weg=0;
const tun=(name,e)=>{const x=name+'|'+(q('#unten')?.innerText||q('#kapitel')?.innerText||'').replace(/\n/g,' ').slice(0,110);if(x!==L.s){L.s=x;L.t=Date.now();L.log.push(x)}e&&e.click()};
setInterval(()=>{n++;if(L.ende)return;if(q('.erg')){tun('erg');const wd=[...q('.erg').querySelectorAll('button')].find(b=>/мой день|мій день/i.test(b.innerText));if(wd){wd.click();return}L.ende=q('.erg').innerText.replace(/\n/g,' ');return}
if(q('#kapitel.da button'))return tun('kapitel',q('#kapitel button'));if(q('#brief.da')){const f=q('#brief .les .ant:not(.fest) button[data-ok="1"]');if(f)return tun('lesen',f);const w=q('#brief .weiter')||(!q('#brief .zu')?.hidden&&q('#brief .zu'));if(w)return tun('brief',w);return}
if(q('#held .haupt')){const h=q('#held .haupt');if(h.disabled)return tun('held',A('#held .hk')[n%5]);return tun('held>',h)}
if(q('#kal .haupt'))return tun('kal',q('#kal .haupt'));if(q('#plan')){L.ende='plan '+L.log.length;return}
if(q('.fahrt')){const f=q('.fahrt [data-f=fuss]')||q('.fahrt button');return tun('fahrt',f)}
if(q('.dinge [data-ok="1"]:not(.ja)'))return tun('ding',q('.dinge [data-ok="1"]'));if(q('.karte .tu .haupt:not(.ok):not(:disabled)'))return tun('kauf',q('.karte .tu .haupt'));
if(q('.kacheln button:not(.weg)')&&q('.bau')){const b=A('.kacheln button:not(.weg)').sort((a,b)=>a.dataset.j-b.dataset.j)[0];return tun('bau',b)}
const f=q('.ant:not(.fest) button[data-ok="1"]');if(f){if(!L.falsch&&n%7===0){const x=q('.ant:not(.fest) button[data-ok="0"]:not(.nein)');if(x){L.falsch=1;return tun('falsch',x)}}return tun('frage',f)}
const spr=A('button').find(b=>/Сразу туда|Одразу туди/.test((b.getAttribute('aria-label')||'')+(b.title||'')+b.innerText)&&b.offsetParent);if(spr){if(n%30===0){tun('sprung',spr);L.t=Date.now()}return}
const pk=A('.pk').filter(p=>p.onclick);if(pk.length&&!q('.pk.recht')){const h=q('.pk.hin:not(.falsch)');if(n%4)return;const u=pk.filter(p=>!p.classList.contains('da')&&!p.classList.contains('falsch')&&!p.dataset.p_);const b=q('#unten .haupt');if(h)return tun('hin',h);if(u.length&&!(b&&u.length<pk.length-7)){const x=u[Math.floor(Math.random()*u.length)];x.dataset.p_=1;return tun('pk',x)}if(b)return tun('haupt',b);pk.forEach(p=>delete p.dataset.p_);return}
const b=q('#unten .haupt:not(:disabled)');if(b)return tun('haupt',b)},160)})()'''
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    def bilder_(r):
        p_='/tmp/imgs/'+r.request.url.split('/',3)[-1].split('?')[0]
        r.fulfill(path=p_) if os.path.exists(p_) else r.fulfill(status=404)
    for i,x in enumerate(Q):
        c=b.new_context(viewport={'width':W,'height':H},has_touch=W<800,is_mobile=W<800);g=c.new_page();E=[];c.route('**/words/img/**',bilder_);c.add_init_script('window.STADT_SCHNELL=1');c.route('**/v5.json',lambda r:r.fulfill(status=200,body='[]',content_type='application/json')) if os.environ.get('FAST','1')=='1' else None
        g.on('console',lambda m:E.append('C '+m.text[:260]) if m.type=='error' and '404' not in m.text else None);g.on('pageerror',lambda e:E.append('E '+str(e)[:260]+' '+(e.stack or '')[:300]));g.on('response',lambda r:E.append('404 '+r.url.split('/',3)[-1]) if r.status==404 else None)
        g.goto('http://localhost:8123/robots.txt');g.evaluate("([a,x])=>{localStorage.setItem('sd_taler',JSON.stringify({v:{a:[200,0]},d:['das Fahrrad'],s:200,g:210}));if(!/neu=1/.test(x))localStorage.setItem('st_fahrt','boot');for(const k in a)localStorage.setItem(k,typeof a[k]==='string'?a[k]:JSON.stringify(a[k]))}",[json.loads(os.environ.get('LS','{}')),x])
        import re as _r
        m_=_r.search(r'gs=(\d+)',x)
        if m_:
            t_=int(time.time()//864e2);tl_='de' if 'tl=de' in x else 'en';g.evaluate('([a,b])=>{localStorage.setItem("sd_stadt",a);localStorage.setItem("sd_stadt_g",b)}',[json.dumps({tl_:{'w':{},'t':{str(i):[1,90,t_-3] for i in range(1,101)}}}),json.dumps({tl_:{'s':int(m_[1]),'f':['suchen','liebe','geben','schreiben','alle','zeit','zuhoeren','anrufen','ehrlich'],'g':[],'z':[],'v':[]}})])
        g.goto(f'http://localhost:8123/stadt.html?test=1&ui={ui}&{x}');t0=time.time();sh_=0;r='ZEIT'
        try:
            g.wait_for_function('window.SdS',timeout=60000);g.evaluate(P)
            while time.time()-t0<sec:
                g.wait_for_timeout(1000)
                if os.environ.get('SHOTS') and int(time.time()-t0)//int(os.environ['SHOTS'])>sh_: sh_=int(time.time()-t0)//int(os.environ['SHOTS']);g.screenshot(path=f'/tmp/w3/out/s_{n}_{i:03d}_{sh_}.jpg',type='jpeg',quality=60)
                s=g.evaluate('({e:__p.ende,a:Date.now()-__p.t,n:__p.log.length})')
                if s['e']: r='OK '+s['e'][:90];break
                if s['a']>90000: r='STECKT';break
        except Exception as e: r='! '+str(e)[:200]
        L=g.evaluate('window.__p?__p.log:[]');g.screenshot(path=f'/tmp/w3/out/p_{n}_{i:02d}.jpg',type='jpeg',quality=80);print(f'[{x}] {round(time.time()-t0)}s шагов {len(L)}: {r}',flush=True)
        for e in dict.fromkeys(E): print('   ',e,flush=True)
        if not r.startswith('OK'): print('    …',' // '.join(L[-4:]),flush=True)
        json.dump(L,open(f'/tmp/w3/out/p_{n}_{i:02d}.json','w'),ensure_ascii=False);c.close()
    b.close()
