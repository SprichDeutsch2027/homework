#!/usr/bin/env python3
"""❄ Розморозка (thaw.js, sprint.html): полный забег на словах Корзинки — все станции, лавина, повторения, снежинки. Файлы с диска, облако и ИИ — подставные.
Запуск: python3 tools/test/thaw_test.py [репо] [chromium|webkit] [ширина] [высота] [mob] [ru] [ai] [err] [en] [tour — все игры по одной] [again — слова уже повторялись] [папка снимков]"""
import os, sys, json, mimetypes, functools
print = functools.partial(print, flush=True)
from playwright.sync_api import sync_playwright
A = sys.argv[1:]; REPO = A[0] if A else "."; ENG = A[1] if len(A) > 1 else "chromium"; W, H = (int(A[2]), int(A[3])) if len(A) > 3 else (1440, 900); F = set(A[4:]); MOB = "mob" in F; SHOT = next((x for x in A[4:] if "/" in x), "/tmp/thaw"); os.makedirs(SHOT, exist_ok=True)
BASE = "http://site.test/homework/"; bad = 0
def ck(c, m, x=""):
    global bad; bad += 0 if c else 1; print("✓" if c else "✗", m, "" if c else x)
mk = lambda w, lem, uk, ru, ex="": dict(w=w, lem=lem, tr=dict(uk=uk, ru=ru), ex=ex, tl="de", at=1, tv=4)
BK = [mk("der Vertrag", "Vertrag", "договір, контракт", "договор, контракт", "Heute unterschreibt sie den neuen Vertrag."), mk("umziehen", "umziehen", "переїжджати", "переезжать", "Nächste Woche will sie umziehen."), mk("die Kaution", "Kaution", "застава", "залог", "Die Kaution ist sehr hoch."),
      mk("sich bewerben um", "", "≈ подавати заявку", "≈ подавать заявку"), mk("das Fenster", "Fenster", "вікно", "окно"), mk("die Schwester", "Schwester", "сестра", "сестра"), mk("arbeiten", "arbeiten", "працювати", "работать")]
AI = """window.LanguageModel={availability:async()=>'available',create:async()=>{const S={clone:async()=>S,destroy(){},prompt:async(p)=>{window.__p=p;const w=[...p.matchAll(/^\\d+\\. (.+)$/gm)].map(m=>m[1]);
 const D={'der Vertrag':'Am Montag liest Lena den Vertrag.','umziehen':'Sie will nach Berlin umziehen.','die Kaution':'Aber sie hat kein Geld für die Kaution.','sich bewerben um':'Darum will sie sich bewerben um eine Stelle.','das Fenster':'Am Abend sieht sie durch das Fenster den neuen Chef.','die Schwester':'Da ruft ihre Schwester an.','arbeiten':'Heute muss sie lange arbeiten.'};
 return JSON.stringify({l:w.map((x,i)=>({i:i+1,s:D[x]||x}))})}};return S}};window.Translator={availability:async()=>'available',create:async()=>({translate:async s=>'переклад: '+s.length})};"""
TL = "en" if "en" in F else "de"
if TL == "en": BK = [dict(w=w, lem=w, tr=dict(uk=u, ru=r), ex=e, tl="en", at=1, tv=4) for w, u, r, e in [("contract", "договір", "договор", "She signed the contract yesterday."), ("move", "переїжджати", "переезжать", "They will move to Boston."), ("deposit", "застава", "залог", "The deposit is very high."), ("look for", "шукати", "искать", "I look for a new job."), ("window", "вікно", "окно", "Please open the window."), ("sister", "сестра", "сестра", ""), ("tea", "чай", "чай", "")]]
import time; OLD = {"w": {k: {"b": 3, "a": 7, "due": 1, "ok": 2, "bad": 0, "t": 1} for k in ["der vertrag", "umziehen", "die kaution", "sich bewerben um", "das fenster"]}, "day": {}, "goal": {"lv": "A2"}} if "again" in F else None
def route(r):
    u = r.request.url
    if u.startswith(BASE):
        q = u[len(BASE):].split("?")[0].split("#")[0]; p = os.path.join(REPO, q)
        return r.fulfill(path=p, content_type=mimetypes.guess_type(p)[0] or "application/octet-stream") if os.path.isfile(p) else r.fulfill(status=404, body="nf")
    return r.abort()
SOLVE = r"""window.solve=(wrong)=>{const c=Thaw._cur(),o=c._,[q,i]=o.Q[o.pos]||[],W=o.W,w=W[i],Q=s=>document.querySelector('.th-b '+s),A=s=>[...document.querySelectorAll('.th-b '+s)],n=s=>s.replace(/[.!?]+$/,''),sh=s=>String(s||'').replace(/\s*\([^)]*\)/g,'').split(/[;,]/)[0].trim(),hit=e=>{if(!e)return;const d=e.getBoundingClientRect();if(e.onpointerdown)e.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,clientX:d.x+9,clientY:d.y+9}));else e.click()},F=e=>e.p+e.f+e.q;
 if(Q('.tk-wh')){A('.tk-wh').forEach((e,k)=>{if(e.querySelector('b').textContent!==[...w.b][k])e.querySelector('[data-d="1"]').click()});return ''}
 if(Q('.tk-mz')||Q('.tk-cr')){o.aid&&o.aid();return ''}
 if(Q('.tk-dr')){hit(A('.tk-dr button')[w.st]);return ''}
 if(Q('.tk-ball')){const S=A('.th-w').map(b=>b.textContent).sort().join('|'),e=w.ex.find(x=>F(x).trim().split(/\s+/).sort().join('|')===S),n=A('.th-w.th-off').length;if(e){const T=F(e).trim().split(/\s+/);hit(A('.th-w:not(.th-off)').find(b=>b.textContent===T[n]))}return ''}
 if(Q('.tk-al')){const T=A('.tk-al button').map(b=>b.textContent);if(!Q('.gone'))T.some((_,k)=>{const s=T.filter((_,j)=>j!==k).join(' ');if(w.ex.some(e=>F(e).trim().replace(/\s+/g,' ')===s)){A('.tk-al button')[k].click();return 1}});return ''}
 if(q==='twin'&&Q('.tg-c')){const a=A('.tg-c[data-s="0"]:not(.ok)')[0];if(a){a.click();A('.tg-c[data-s="1"]:not(.ok)').find(e=>e.dataset.i===a.dataset.i).click()}return ''}
 if(Q('.t3-i')){const t=Q('.t3-i');if(!t.readOnly){t.value=(w.ex[0]?F(w.ex[0]).trim():'')||'Ich sage heute '+w.b;if(t.value.split(/\s+/).length<4)t.value='Ich sage heute '+w.b;Q('.th-go').click()}return ''}
 if(Q('.tk-ca')){const t=Q('textarea');if(!t.value)t.value='Das ist ein gutes Beispiel.';const g=Q('.th-go');if(!g.disabled)g.click();return ''}
 if(Q('.tg-ho')){const t=Q('[data-q]').textContent,b=A('.tg-hb.up button').find(b=>BK.some(x=>sh(x[1])===t&&x[0]===b.textContent)||W.some(x=>sh(x.tr)===t&&x.b===b.textContent));hit(b);return ''}
 if(q==='ice'){if(!Q('.th-go').disabled)Q('.th-go').click();else Q('[data-w]').click()}
 if(q==='lamp')hit(A('.th-dw').find(e=>e.dataset.w===w.b)); if(q==='fish'||Q('.tg-w'))hit(A('.tg-f').find(e=>(e.dataset.x===w.b)!==wrong));
 if(Q('.th-sh')){const k=A('.th-slot.in').length;hit(A('.th-sh:not(.th-off)').find(e=>(e.dataset.x===w.p[k])!==wrong))}
 if(Q('.tg-ri')){const k=A('.tg-l.on').length;const e=A('.tg-l:not(.on)').find(e=>e.dataset.c.toLowerCase()===[...w.b][k]?.toLowerCase());e&&e.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}))}
 if(Q('.tg-wr i.cur')){const k=A('.tg-wr i').findIndex(e=>e.classList.contains('cur'));hit(A('[data-c]').find(e=>e.dataset.c===[...w.b][k].toLowerCase()))}
 if(Q('.tg-wr button')){const T=A('.tg-wr button').map(e=>e.textContent||' ').join(''),D=[...w.b].map((x,k)=>x!==(T[k])?k:-1).filter(k=>k>=0&&[...w.b][k]!==' ');if(wrong)A('.tg-wr button')[(D[0]+1)%T.length].click();else if(D.length===2){A('.tg-wr button')[D[0]].click();A('.tg-wr button')[D[1]].click()}}
 if(Q('.th-fl')){const g=A('.th-fl:not(.no)').filter(e=>w.ex.some(x=>x.f===e.dataset.x&&F(x).includes(Q('.th-s').textContent.split('\u00a0')[0].trim().slice(0,12))));if(Q('.th-gap.fill'))return '';hit(wrong?A('.th-fl:not(.no)').find(e=>!g.includes(e)):g[0])}
 if(Q('.tg-br')){const e=w.ex.find(x=>x.t===Q('.th-s').textContent);if(e){const T=F(e).trim(),d=A('.tg-pl:not(.e)').map(x=>x.textContent).join(' ');const r=T.slice(d.length).trim();hit(A('.th-w:not(.th-off)').find(b=>r===b.textContent||r.startsWith(b.textContent+' ')))}}
 if(q==='place'||q==='radio'){if(Q('.tg-se')&&!Q('.tg-se .ok')){const b=A('.tg-se button:not(.no)').find(b=>w.ex.some(x=>q==='radio'?x.t===b.textContent:x.p+'\u00a0'+x.q===b.textContent));hit(b)}}
 if(Q('.tg-be')){const g=Q('.th-go');if(g.style.visibility==='hidden')return '';if(!g.disabled)return g.click(),'';hit(A('.tg-be button:not(.no)')[Math.random()*A('.tg-be button:not(.no)').length|0])}
 if(q!=='story'&&Q('.th-ln')){const d=A('.th-ln span').map(x=>x.textContent).join(' '),L=A('button.th-w').map(e=>e.dataset.x).sort().join('|'),e=w.ex.find(x=>n(F(x).trim()).split(/\s+/).sort().join('|')===L);if(e){const T=n(F(e).trim()).split(/\s+/),k=A('.th-ln span').length;hit(0);const b=A('button.th-w:not(.th-off)').find(b=>b.dataset.x===T[k]);if(b)Q('.th-ln').nextElementSibling.onclick({target:b})}}
 if(q==='foto'||q==='voice'||q==='phrase'){if(Q('.th-mic')&&!Q('.th-mic.on')&&!Q('.c2')&&!/100/.test((Q('[data-m]')||{}).textContent||''))Q('.th-mic').click()}
 if(q==='magnet'||Q('.th-mag')){const x=W.find(x=>x.b===Q('.th-chip').textContent);hit(A('.th-pole').find(e=>e.dataset.a===x.a))}
 if(Q('.tg-sl')&&!Q('.tg-ga .r')){const x=W.find(x=>x.b===Q('.tg-sd b').textContent);const b=x&&A('.tg-ga button').find(e=>e.textContent===x.a);b&&b.click()}
 if(q==='thread'){const a=A('.th-n[data-s="0"]:not(.ok)')[0];if(a){const b=A('.th-n[data-s="1"]').find(e=>e.dataset.i===a.dataset.i),k=e=>e.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));k(a);k(b)}}
 if(q==='pairs'){const h=A('.tg-c.h');const o_=A('.tg-c:not(.h):not(.ok)');if(h.length&&o_.length<2){const a=o_[0]||h[0];if(!o_.length)a.click();const b=h.find(e=>e!==a&&e.dataset.i===a.dataset.i);b&&b.click()}}
 if(q==='truth'&&Q('.tg-sc')){const x=W.find(x=>(x.a?x.a+' ':'')+x.b===Q('.tg-sc b').textContent);x&&Q(sh(x.tr)===Q('.tg-sc p').textContent?'.y':'.n').click()}
 if(Q('.tg-r')){const h=Q('.th-ear');if(!window.__pl)window.__pl=1;const x=W.find(x=>A('.tg-fo:not([data-on]):not(.sink)').length>2&&x.w===o.said);hit(x&&A('.tg-fo:not([data-on])').find(e=>e.textContent===sh(x.tr).slice(0,40)))}
 if(q==='story'&&Q('[data-k]')){const S=o.story(),t=Q('.th-l').textContent,G=(S||W.flatMap(x=>x.ex.map(e=>({...e,t:e.t||x.tr})))).filter(e=>e.t===t).map(e=>e.f);hit(A('[data-k]:not(.th-off)').find(b=>G.includes(b.textContent)))}
 if(q!=='foto'&&Q('.th-e.cur')||q==='breath'){const E=A('.th-e'),k=E.findIndex(e=>e.classList.contains('cur'));if(k>=0){const T=Q('.tg-wi')?w.b:null;if(T)return T[k];const L=E.length,e=[w.b,...w.ex.map(x=>x.f)].find(f=>f.length===L&&(!Q('.th-s [data-c]')||Q('.th-s').textContent.trim()===''||w.ex.some(x=>x.f===f&&Q('.th-s').textContent.startsWith(x.p))||f===w.b&&!w.ex.length));return e?e[k]:''}}
 return ''}"""
with sync_playwright() as p:
    b = getattr(p, ENG).launch(**({"executable_path": "/usr/bin/google-chrome", "args": ["--no-sandbox"]} if ENG == "chromium" else {}))
    c = b.new_context(viewport={"width": W, "height": H}, is_mobile=MOB, has_touch=MOB); c.route("**/*", route)
    c.add_init_script("if(!localStorage.sd_saved){localStorage.sd_saved=%s;localStorage.wr_ui_l='%s';%s};%s" % (json.dumps(json.dumps(BK)), "ru" if "ru" in F else "uk", ("localStorage.sd_wd_de=" + json.dumps(json.dumps(OLD))) if OLD else "", AI if "ai" in F else "delete window.LanguageModel;delete window.Translator;") + "window.SpeechRecognition=undefined;window.webkitSpeechRecognition=%s;" % ("class{start(){setTimeout(()=>{const o=Thaw._cur()._;const i=o.Q[o.pos][1];const z=[...document.querySelectorAll('.th-b [data-x]')].map(e=>e.textContent).join(' ');this.onresult({results:[[{transcript:z||o.W[i].b}]]});this.onend&&this.onend()},250)}abort(){}}"))
    pg = c.new_page(); er = []; pg.on("pageerror", lambda e: er.append(str(e)[:260]))
    pg.goto(BASE + "sprint.html?src=basket&tl=" + TL); pg.wait_for_function("document.querySelector('#th')&&!document.querySelector('#th').disabled&&document.querySelectorAll('.thp div').length===5", timeout=30000); pg.wait_for_timeout(600); pg.screenshot(path=f"{SHOT}/{ENG}_{W}_home.png")
    ck(("Слова вмёрзли" in pg.inner_text("#thaw")) == ("ru" in F), "язык страницы = выбор ученика", pg.inner_text("#thaw")[:80])
    pg.click("#th"); pg.wait_for_selector(".th-st", timeout=30000); pg.wait_for_timeout(700)
    print("слова:", pg.evaluate("Thaw._cur()._.W.map(o=>[o.w,o.p.join('·'),o.ex.map(e=>e.p+'['+e.f+']'+e.q+' = '+e.t)])"))
    pg.evaluate(SOLVE.replace("BK.some", json.dumps([[x["w"].split(" ", 1)[1] if x["w"][:4] in ("der ", "die ", "das ") else x["w"], x["tr"]["ru" if "ru" in F else "uk"].replace("≈ ", "")] for x in BK]) + ".some")); pg.evaluate("(()=>{const P=HTMLMediaElement.prototype.play;const m={};BKW.forEach(w=>m[w]=1);})()".replace("BKW", "[]")); st = lambda: pg.evaluate("(()=>{const o=Thaw._cur()&&Thaw._cur()._;return o&&o.pos<o.Q.length&&!document.querySelector('.th-res')?[o.pos,...o.Q[o.pos]]:null})()"); log = []; used = {}
    def play(P, q, i, wrong=False, shot=""):
        """проходит открытую станцию; wrong — сначала одна ошибка"""
        if q == "ice" and not MOB and shot:
            bx = pg.locator(".th-pane").bounding_box(); pg.mouse.move(bx["x"] + 10, bx["y"] + 20); pg.mouse.down()
            for k in range(7): pg.mouse.move(bx["x"] + (bx["width"] - 10 if k % 2 == 0 else 10), bx["y"] + 16 + k * 17, steps=8)
            pg.mouse.up()
        if q in ("drip", "breath"): pg.wait_for_timeout(400)
        n = 0
        while n < 420:
            s = st()
            if not s or s[0] != P or s[1] != q: return True
            if shot and n == (9 if q in ("snow", "drip") else 4): pg.screenshot(path=f"{SHOT}/{ENG}_{W}_{shot}.png")
            if n > 5 or not shot:
                k = pg.evaluate("w=>solve(w)", bool(wrong and n < 9))
                if k: pg.keyboard.type(k)
            pg.wait_for_timeout(110); n += 1
        return False
    for _ in range(90):
        s = st()
        if not s: break
        P, q, i = s; log.append(q); used.setdefault(i, []).append(q)
        if not play(P, q, i, "err" in F and q in ("snow", "shard", "swap") and log.count(q) == 1): ck(False, f"станция {q} зависла", er); pg.screenshot(path=f"{SHOT}/{ENG}_{W}_stuck.png"); break
        if pg.evaluate("document.querySelector('.th').scrollWidth>innerWidth+1"): ck(False, "горизонтальная прокрутка на " + q)
    pg.wait_for_timeout(1700); pg.screenshot(path=f"{SHOT}/{ENG}_{W}_end.png"); print("шаги:", len(log), " ".join(log)); R = pg.evaluate("[Thaw._cur()._.W.map(o=>[o.w,o.sk]),Thaw._cur()._.err,Thaw._cur()._.temp]"); print("снежинки:", R)
    rep = {i: v for i, v in used.items() if i >= 0 and len(set(v)) < len(v)}; ck(not rep, "слово не встречает одну игру дважды", rep); print("заходов на слово:", {i: len(v) for i, v in used.items() if i >= 0})
    ck(pg.locator(".th-res li").count() == 5, "итог показан"); ck(pg.locator(".th-tree").count() == 1, "ёлка на итоге"); ck(log[-1] in ("story", "cross") and (OLD or "ice" in log), "начало и финал на месте", log)
    if "ai" in F: print("ИИ-примеры:", pg.evaluate("localStorage.sd_thaw_ex||'нет'")[:400])
    pg.click("[data-v]"); pg.click(".th-go"); pg.wait_for_timeout(700)
    for k in range(5):
        pg.evaluate("""()=>{const t=document.querySelector('.th-ball').textContent,o=Thaw._cur()._.W.map(o=>({b:o.b,tr:o.tr})).concat(BKX).find(o=>o.tr.split(/[,;(]/)[0].slice(0,34)===t);if(!o)return;const T=[...document.querySelectorAll('.th-t')];for(const a of T)for(const b of T)if(a!==b&&(a.dataset.x+b.dataset.x).toLowerCase()===o.b.toLowerCase()){a.click();b.click();return}}""".replace("BKX", json.dumps([dict(b=x["w"].split(" ", 1)[1] if x["w"][:4] in ("der ", "die ", "das ") else x["w"], tr=x["tr"]["ru" if "ru" in F else "uk"].replace("≈ ", "")) for x in BK]))); pg.wait_for_timeout(350)
        if k == 1: pg.wait_for_timeout(2500); pg.screenshot(path=f"{SHOT}/{ENG}_{W}_ava.png")
    ck(int(pg.inner_text("[data-sc]")) >= 3, "лавина считает слова", pg.inner_text("[data-sc]")); pg.click(".th-x[data-x]"); pg.wait_for_timeout(700); ck(not pg.locator(".th").count(), "закрылось")
    if "tour" in F:
        pg.click("#th"); pg.wait_for_selector(".th-st", timeout=30000); pg.wait_for_timeout(800); LW = pg.evaluate("Thaw._cur()._.W.map(o=>[o.b,o.a,o.ex.length,o.ph])"); one = lambda f: next((k for k, x in enumerate(LW) if f(x)), 0)
        for g in ("lamp fish shard rink vowel swap lock maze snow bridge place alien echo bells radio stress dict snowb drip breath voice phrase fire magnet sled thread pairs truth floes twin story cross".split() + (["card"] if "ai" in F else [])):
            if TL == "en" and g in ("magnet", "sled", "stress"): continue
            i = -1 if g in "magnet sled thread pairs truth floes twin story cross".split() else one(lambda x: x[2] > 0 and not x[3] and 5 <= len(x[0]) <= 10); pg.evaluate("([g,i])=>Thaw._cur().go(g,i)", [g, i]); pg.wait_for_timeout(500); P = st()[0]; h = pg.inner_text(".th-h"); ov = pg.evaluate("document.querySelector('.th').scrollWidth>innerWidth+1||[...document.querySelectorAll('.th-b *')].some(e=>!e.closest('svg,.th-dark,.tg-w,.tg-ho,.th-sky,.tg-sl')&&e.offsetWidth&&e.getBoundingClientRect().right>innerWidth+3)"); ck(not ov, f"{g}: помещается"); ck(play(P, g, i, shot=g), f"игра {g} пройдена · {h}")
        pg.click(".th-x[data-x]"); pg.wait_for_timeout(500); pg.click("#th"); pg.wait_for_selector(".th-st"); pg.wait_for_timeout(500); pg.evaluate("Thaw._cur().balls()"); pg.click(".th-go"); pg.wait_for_timeout(900); pg.screenshot(path=f"{SHOT}/{ENG}_{W}_balls.png")
        for k in range(190): pg.evaluate("w=>solve(w)", False); pg.wait_for_timeout(110)
        ck(int(pg.inner_text("[data-sc]")) >= 3, "снежки считают попадания", pg.inner_text("[data-sc]")); pg.click(".th-x[data-x]"); pg.wait_for_timeout(600)
    pg.evaluate("document.querySelector('#snow').scrollIntoView()"); pg.wait_for_timeout(300); pg.screenshot(path=f"{SHOT}/{ENG}_{W}_coll.png")
    S = pg.evaluate("Object.entries(JSON.parse(localStorage.sd_wd_" + TL + ").w).filter(x=>x[1].a).map(([k,r])=>[k,r.b,r.a,Math.round((r.due-Date.now())/6e4)])"); print("повторения:", S); ck(len(S) >= 5 and ("tour" in F or all(x[1] >= 1 for x in S)), "слова записаны в повторения"); ck(pg.locator(".sno button").count() == len(S), "«Мої сніжинки»"); ck(not er, "без ошибок JS", er); b.close()
print("ИТОГ:", "всё прошло" if not bad else f"✗ {bad}")
