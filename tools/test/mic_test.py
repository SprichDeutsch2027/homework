'''🎤 только дома (site.js, MICL): python3 tools/test/mic_test.py 'talk.html?demo=1' lessons/<урок>/part1.html'''
import asyncio,sys,http.server,threading,functools,os
from playwright.async_api import async_playwright
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(s,p): return super().translate_path(p.replace('/homework','',1) if p.startswith('/homework') else p)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8931),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
B='http://127.0.0.1:8931/homework/'; TALK=sys.argv[1]; LES=sys.argv[2]
FAKE='''(()=>{class F extends EventTarget{set onresult(f){this._r=f}get onresult(){return this._r}
 start(){window.__st=(window.__st||0)+1;setTimeout(()=>{const a=[{transcript:window.__say||"Kaputtnik",confidence:.8}];a.isFinal=true;this._r&&this._r({resultIndex:0,results:[a]});this.dispatchEvent(new Event("end"))},60)}
 stop(){this.dispatchEvent(new Event("end"))}abort(){window.__ab=(window.__ab||0)+1;this.dispatchEvent(new Event("end"))}}
 for(const k of["end","error"])Object.defineProperty(F.prototype,"on"+k,{set(f){this["_"+k]&&this.removeEventListener(k,this["_"+k]);this["_"+k]=f;f&&this.addEventListener(k,f)},get(){return this["_"+k]}});
 window.SpeechRecognition=window.webkitSpeechRecognition=F})()'''
ST='()=>({sr:!!(window.SpeechRecognition||window.webkitSpeechRecognition),nomic:!!window.SD_NOMIC,nosr:!!window.SD_NOSR})'
async def main():
  async with async_playwright() as pw:
    for bn in ('chromium','webkit'):
      try: b=await getattr(pw,bn).launch()
      except Exception as e: print(bn,'нет',str(e)[:80]); continue
      async def ctx(fake=True,init=''):
        c=await b.new_context(viewport={'width':1280,'height':800},service_workers='block'); 
        if fake: await c.add_init_script(FAKE)
        if init: await c.add_init_script(init)
        return c
      c=await ctx(); p=await c.new_page(); er=[]; p.on('pageerror',lambda e:er.append(str(e)[:120]))
      for u in ('sprint.html','words/index.html',TALK,LES,'de83_U7_A2_2026-12-18.html'):
        await p.goto(B+u,wait_until='load'); await p.wait_for_timeout(900); x=await p.evaluate(ST)
        if u.startswith('de83'): x['rec']=await p.evaluate('()=>{const e=document.getElementById("spgo");return e&&getComputedStyle(e).display!=="none"&&!e.hidden}'); x['va']=await p.evaluate('()=>[...document.querySelectorAll(".sd-va-b")].filter(e=>e.offsetParent).length')
        print(bn,'дома',u[:34],x)
      live="try{localStorage.setItem('sd_meet_live',String(Date.now()))}catch(e){}"
      c2=await ctx(init=live); q=await c2.new_page()
      for u in ('sprint.html','de83_U7_A2_2026-12-18.html'):
        await q.goto(B+u,wait_until='load'); await q.wait_for_timeout(500); print(bn,'звонок в др. вкладке',u[:20],await q.evaluate(ST))
      c3=await ctx(); r=await c3.new_page()
      await r.route('**/homework/meet.html',lambda rt:rt.fulfill(content_type='text/html',body='<iframe src="box_t.html" width=900 height=700></iframe>'))
      await r.route('**/homework/box_t.html',lambda rt:rt.fulfill(content_type='text/html',body='<iframe src="sprint.html?embed=1" width=800 height=600></iframe>'))
      await r.goto(B+'meet.html'); await r.wait_for_timeout(1500)
      f=[f for f in r.frames if 'sprint' in f.url][0]; print(bn,'внутри урока, 2 рамки',await f.evaluate(ST))
      # звонок начался, пока открыто
      await p.goto(B+'sprint.html'); await p.wait_for_timeout(500)
      print(bn,'звонок начался:',await p.evaluate('''async()=>{const go=()=>new Promise(z=>{const r=new SpeechRecognition(),o=[];r.onerror=e=>o.push(e.error);r.onresult=()=>o.push("result");r.onend=()=>z(o.join()||"end");r.start()});const a=await go();localStorage.setItem("sd_meet_live",String(Date.now()));const b=await go();localStorage.setItem("sd_meet_live",String(Date.now()-95000));const c=await go();localStorage.removeItem("sd_meet_live");return[a,b,c]}'''))
      # разговор
      await p.goto(B+TALK); await p.wait_for_timeout(700); await p.click('#go'); await p.wait_for_timeout(500)
      await p.evaluate('window.__say="Ich gehe gern ins Museum"'); vis=await p.is_visible('#mic'); await p.click('#mic'); await p.wait_for_timeout(400)
      print(bn,'разговор: 🎤',vis,await p.evaluate('[document.getElementById("i").value,document.getElementById("ok").disabled,document.getElementById("i").placeholder]'))
      await p.screenshot(path=f'/tmp/talk_{bn}.png'); await p.set_viewport_size({'width':390,'height':800}); await p.screenshot(path=f'/tmp/talkm_{bn}.png'); await p.set_viewport_size({'width':1280,'height':800})
      await q.goto(B+TALK); await q.wait_for_timeout(700); await q.click('#go'); await q.wait_for_timeout(400); print(bn,'разговор на уроке: 🎤',await q.is_visible('#mic'),await q.evaluate('document.getElementById("i").placeholder'))
      print(bn,'ошибки:',er); await b.close()
asyncio.run(main())
