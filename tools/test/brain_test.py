"""🏮 Одна память на сайт (brain.js): python3 tools/test/brain_test.py chromium|webkit W H [mob] [ru] /tmp/папка
Подставной ученик: вчерашний урок → слова утром ждут; тест ДЗ → память слов и строки преподавателю; «Стежка дня» → остановки → плашка «Далі»; выход → память уходит с устройства."""
import sys,json,threading,http.server,functools,os,time,re
from playwright.sync_api import sync_playwright
A=sys.argv[1:]; E,W,H=A[0],int(A[1]),int(A[2]); F=set(A[3:]); D=next(a for a in A if a.startswith('/')); os.makedirs(D,exist_ok=True); bad=0
LES='de89_U12_A2_2026-12-24'
def ck(c,m,x=''):
    global bad; bad+=0 if c else 1; print('✓' if c else '✗',m,x if not c else '',flush=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))); threading.Thread(target=srv.serve_forever,daemon=True).start(); U=f'http://127.0.0.1:{srv.server_port}/'
CLOUD={}; POST=[]
def api(rt):
    r=rt.request
    if r.method=='POST':
        try: p=json.loads(r.post_data)
        except Exception: p={}
        t=p.get('type')
        if t=='get': return rt.fulfill(json={'ok':True,'data':{k:CLOUD.get(k,'') for k in p.get('keys',[])}})
        if t=='put': CLOUD[p['key']]=p['data']; return rt.fulfill(json={'ok':True})
        if 'report' in p: POST.append(p); return rt.fulfill(json={'status':'ok'})
        return rt.fulfill(json={'ok':t!='meet'})
    m=re.search(r'callback=(\w+)',r.url)
    if m: return rt.fulfill(body=m[1]+'({"status":"ok"})',content_type='application/javascript')
    rt.fulfill(json={'v':21})
with sync_playwright() as p:
    b=p.webkit.launch() if E=='webkit' else p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':W,'height':H},is_mobile='mob' in F,has_touch='mob' in F,service_workers='block'); c.route('**/script.google.com/**',api); g=c.new_page(); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:300]) if 'access control' not in str(e) else None)
    g.on('dialog',lambda d:d.accept()); n=f'{D}/br{E[0]}{W}'; y=int((time.time()-86400)*1000)
    g.goto(U+'offline.html'); g.evaluate("""([les,y,l])=>{localStorage.wr_ui_l=l;localStorage.sd_acc=JSON.stringify({nick:'Проба',tok:'t'});localStorage.sd_own='проба';
      localStorage.sd_lp=JSON.stringify({L:{[les]:{t:'Kino',at:y,hw:les+'.html',n:3,p:{1:1500000,2:1200000,3:900000},x:{1:[9,10]}}},H:{}});
      localStorage.sd_naht=JSON.stringify({v:1,at:1,e:{a:{id:'a',tl:'de',s:'Ich ___ müde.',r:'bin',x:'habe',o:['bin','habe'],n:0,due:1,at:1},b:{id:'b',tl:'de',s:'Er ___ müde.',r:'ist',x:'hat',o:['ist','hat'],n:0,due:1,at:1}}})}""",[LES,y,'ru' if 'ru' in F else 'uk'])
    CLOUD['lx_wd_de']=json.dumps({'v':1,'at':5,'w':{'die bühne':{'b':6,'due':y+9*86400000,'ok':4,'bad':0,'t':y,'s':9,'d':4,'lt':y,'n':3}},'day':{},'goal':{'n':20,'d':2,'lv':'A2','path':1,'date':''},'fg':{'w':{**{f'v:{x}':{'b':2,'due':1,'ok':2,'bad':0,'t':y,'s':3,'d':5,'lt':y,'n':2} for x in ('singen','gehen','sehen','kommen')},'v:nehmen':{'b':1,'due':y+9*86400000,'t':5}},'sp':4}})
    g.evaluate("y=>localStorage.sd_wd_de=JSON.stringify({v:1,at:9,w:{'das ei':{b:2,due:y+9e8,t:y,s:3,d:5,lt:y,n:2}},day:{},goal:{n:20,d:2,lv:'A2',path:1,date:''},fg:{w:{'v:nehmen':{b:3,due:y+9e9,t:y}},sp:2}})",y)
    g.goto(U+'index.html'); g.wait_for_selector('#path li',state='attached',timeout=30000); g.wait_for_timeout(1500)
    w=json.loads(g.evaluate("localStorage.sd_wd_de"))['w']; pl=[k for k in w if w[k].get('pl')]; ck(len(pl)>=15,'слова вчерашнего урока сели в память',len(pl)); ck(all(w[k]['due']<=time.time()*1000 for k in pl),'и ждут сегодня'); ck(w['die bühne']['s']==9 and 'pl' not in w['die bühne'],'слово из облака не тронуто'); ck(not any('(' in k for k in w),'без справок в скобках',[k for k in w if '(' in k][:3]); g.wait_for_timeout(700); ck(len(json.loads(CLOUD['lx_wd_de'])['w'])>=15,'и в облаке')
    print('  ',g.evaluate("document.querySelector('#path').textContent").replace('\n',' ')[:200]); ck(g.locator('#path li').count()>=3,'на дороге ≥ 3 остановок'); ck(not g.locator('#lastw').is_visible(),'старая карточка слов не двоит дорогу'); ck(g.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),'нет бокового сдвига'); g.wait_for_timeout(1500); R=g.locator('.bp-ring').count()>0; ck(R or g.locator('#path').is_visible(),'дорога видна'); g.screenshot(path=n+'_home.png'); (g.locator('#path').screenshot(path=n+'_path.png') if not R else None); g.screenshot(path=n+'_home.png')
    ov=g.evaluate("()=>[...document.querySelectorAll('#path b,#path small,#path h2')].filter(e=>e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!=='inline').map(e=>e.textContent)"); ck(not ov,'подписи помещаются',ov)
    g.click('.bp-ring .bp-go' if R else '#path .bp-go'); g.wait_for_function("()=>window.SdGroza&&SdGroza._.R()&&SdGroza._.R().it",timeout=40000); nq=g.evaluate("SdGroza._.R().D.length+SdGroza._.R().cur.length"); ck('go=due' in g.url and 10<=nq<=25,'первая остановка — вспомнить, не больше 25 слов',(g.url,nq))
    # вспомнили всё: сроки ушли вперёд
    g.evaluate("()=>{const C=SdGroza._.C(),S=C.S();for(const k in S.w)if(S.w[k].due<=Date.now()&&S.w[k].b>0)SdMem.review(S,S.w[k],3);C.save()}"); g.wait_for_selector('.bp-pill',state='attached',timeout=8000); print('  ',g.inner_text('.bp-pill').replace('\n',' | ')); g.evaluate("()=>{const x=document.querySelector('#gz [data-a=close]');if(x)x.click()}"); g.wait_for_timeout(700); g.screenshot(path=n+'_pill.png'); print('   →',g.evaluate("document.querySelector('.bp-pill').href"),g.url); g.evaluate("document.querySelector('.bp-pill').click()"); g.wait_for_timeout(2500); print('   ',g.url); ck('go=forge' in g.url,'плашка ведёт дальше',g.url); g.wait_for_timeout(1200); ck(g.locator('.bp-pill').count()==0,'на второй остановке плашки ещё нет')
    # 🔥 формы из Кузни: память с двух устройств сложена, остановка на дороге ведёт на повторение, сделал — плашка дальше
    q=json.loads(g.evaluate("localStorage.sd_wd_de")).get('fg',{}); ck(len(q.get('w',{}))==5 and q['w']['v:nehmen']['b']==3 and q.get('sp')==4,'формы Кузни из облака и с устройства сложены',q)
    f=g.evaluate("()=>{const P=SdBrain._.load(),x=P.L.find(x=>x.k==='f');return x&&SdBrain._.url(x)}"); ck(bool(f),'🔥 на дороге',f)
    if f:
        g.goto(f); g.wait_for_function("()=>window.SdForge&&SdForge._.R()",timeout=30000); g.wait_for_timeout(900); g.screenshot(path=n+'_forge.png'); ck(g.evaluate("SdForge.due('v').length")==4,'четыре формы ждут'); g.evaluate("()=>{const W=JSON.parse(localStorage.sd_wd_de);for(const k in W.fg.w)W.fg.w[k].due=Date.now()+9e8;localStorage.sd_wd_de=JSON.stringify(W)}"); g.wait_for_timeout(1800); print('  ',g.inner_text('.bp-pill').replace('\n',' ') if g.locator('.bp-pill').count() else '—'); ck(g.locator('.bp-pill').count()==1,'после Кузни — плашка дальше')
    # тест ДЗ: слова — в память, преподавателю — что гаснет
    g.goto(U+LES+'.html'); g.wait_for_function("window.hwx&&window.SdBrain&&window.SdMem",timeout=20000); g.wait_for_timeout(1500); T=g.evaluate("()=>{const t=SdBrain._.testData();return t&&{v1:t.D.v1.map(x=>x.tag),ttl:t.C.titles}}"); ck(T and len(T['v1'])>3,'данные теста прочитаны',T)
    b4=json.loads(g.evaluate("localStorage.sd_wd_de"))['w']; g.evaluate("""()=>{const i=document.getElementById('who');i.value='Проба';i.dispatchEvent(new Event('input',{bubbles:true}));document.querySelectorAll('#v1 input.inp').forEach(i=>{i.value='xx';i.dispatchEvent(new Event('input',{bubbles:true}))});document.querySelector('[data-check=v1]').click()}"""); g.wait_for_timeout(500); g.evaluate("document.getElementById('send').click()"); g.wait_for_timeout(600); g.evaluate("()=>{const b=document.querySelectorAll('.hwx-b button')[1];if(b)b.click()}"); g.wait_for_timeout(4500)
    ck(len(POST)==1,'письмо ушло',len(POST)); q=POST[0] if POST else {}; print('  ',(q.get('md') or '')[-330:].strip().replace('\n',' | ')); ck('## Память слов (сайт)' in q.get('md',''),'в .md — память слов'); ck('🌌' in q.get('report',''),'в письме — что гаснет'); af=json.loads(g.evaluate("localStorage.sd_wd_de"))['w']; wr=[k for k in af if (af[k].get('bad') or 0)>((b4.get(k) or {}).get('bad') or 0)]; ck(len(wr)>=3,'ошибки теста вернут слова завтра',(wr,T['v1'])); ck(all(af[k]['due']-time.time()*1000<86400000*1.3 for k in wr),'завтра')
    # выход: память этого ученика — в его облаке, на устройстве её нет
    g.goto(U+'index.html'); g.wait_for_timeout(1500); CLOUD.pop('lx_wd_de'); g.evaluate("siteAcc.logout()"); g.wait_for_timeout(3000); ck(not g.evaluate("localStorage.sd_wd_de"),'после выхода памяти слов на устройстве нет'); ck(len((json.loads(CLOUD.get('lx_wd_de') or '{}').get('fg') or {}).get('w',{}))==5,'формы Кузни ушли в облако'); ck(len(json.loads(CLOUD.get('lx_wd_de','{}')).get('w',{}))>=15,'она в облаке ученика')
    ck(not er,'без ошибок JS',er[:3]); print('ИТОГ:','всё прошло' if not bad else f'не прошло {bad}'); b.close()
