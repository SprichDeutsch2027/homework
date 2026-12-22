#!/usr/bin/env python3
"""❄ Розморозка (thaw.js, sprint.html): полный забег на словах Корзинки — все станции, лавина, повторения, снежинки. Файлы с диска, облако и ИИ — подставные.
Запуск: python3 tools/test/thaw_test.py [репо] [chromium|webkit] [ширина] [высота] [mob] [ru] [ai] [err] [en] [again — слова уже повторялись] [папка снимков]"""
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
with sync_playwright() as p:
    b = getattr(p, ENG).launch(**({"executable_path": "/usr/bin/google-chrome", "args": ["--no-sandbox"]} if ENG == "chromium" else {}))
    c = b.new_context(viewport={"width": W, "height": H}, is_mobile=MOB, has_touch=MOB); c.route("**/*", route)
    c.add_init_script("if(!localStorage.sd_saved){localStorage.sd_saved=%s;localStorage.wr_ui_l='%s';%s};%s" % (json.dumps(json.dumps(BK)), "ru" if "ru" in F else "uk", ("localStorage.sd_wd_de=" + json.dumps(json.dumps(OLD))) if OLD else "", AI if "ai" in F else "delete window.LanguageModel;delete window.Translator;") + "window.SpeechRecognition=undefined;window.webkitSpeechRecognition=%s;" % ("class{start(){setTimeout(()=>{const o=Thaw._cur()._;const i=o.Q[o.pos][1];this.onresult({results:[[{transcript:o.W[i].b}]]});this.onend&&this.onend()},250)}abort(){}}"))
    pg = c.new_page(); er = []; pg.on("pageerror", lambda e: er.append(str(e)[:260]))
    pg.goto(BASE + "sprint.html?src=basket&tl=" + TL); pg.wait_for_function("document.querySelector('#th')&&!document.querySelector('#th').disabled&&document.querySelectorAll('.thp div').length===5", timeout=30000); pg.wait_for_timeout(600); pg.screenshot(path=f"{SHOT}/{ENG}_{W}_home.png")
    ck(("Слова вмёрзли" in pg.inner_text("#thaw")) == ("ru" in F), "язык страницы = выбор ученика", pg.inner_text("#thaw")[:80])
    pg.click("#th"); pg.wait_for_selector(".th-st", timeout=30000); pg.wait_for_timeout(700)
    print("слова:", pg.evaluate("Thaw._cur()._.W.map(o=>[o.w,o.p.join('·'),o.ex.map(e=>e.p+'['+e.f+']'+e.q+' = '+e.t)])"))
    st = lambda: pg.evaluate("(()=>{const o=Thaw._cur()&&Thaw._cur()._;return o&&o.pos<o.Q.length&&!document.querySelector('.th-res')?[o.pos,...o.Q[o.pos]]:null})()"); seen, log, errd = set(), [], set()
    J = "(x)=>{const e=[...document.querySelectorAll(x[0])].find(e=>e.dataset.x===x[1]);e&&e.click()}"
    def typ(w):
        pg.keyboard.type("".join(ch for ch in w if ch.isalpha()))
    for _ in range(90):
        s = st()
        if not s: break
        P, q, i = s; o = pg.evaluate("i=>i<0?null:Thaw._cur()._.W[i]", i); first = q not in seen; seen.add(q); log.append(q[:2]); shot = lambda n="": pg.screenshot(path=f"{SHOT}/{ENG}_{W}_{q}{n}.png")
        if q == "ice":
            bx = pg.locator(".th-pane").bounding_box()
            if first and not MOB:
                pg.mouse.move(bx["x"] + 10, bx["y"] + 20); pg.mouse.down()
                for k in range(7):
                    pg.mouse.move(bx["x"] + (bx["width"] - 10 if k % 2 == 0 else 10), bx["y"] + 16 + k * 17, steps=8)
                    if k == 2: shot()
                pg.mouse.up()
            else:
                if first: shot()
                pg.click("[data-w]")
            pg.wait_for_timeout(250); pg.click(".th-go")
        elif q == "shard" or (q == "echo" and pg.locator(".th-sh").count()):
            if first: shot()
            if "err" in F and i not in errd: errd.add(i); pg.evaluate("p=>{const e=[...document.querySelectorAll('.th-sh')].find(e=>e.dataset.x!==p);e&&e.click()}", o["p"][0]); pg.wait_for_timeout(100)
            for x in o["p"]: pg.evaluate("x=>[...document.querySelectorAll('.th-sh:not(.th-off)')].find(e=>e.dataset.x===x).click()", x)
        elif q == "lamp":
            if first: d = pg.locator(".th-dark").bounding_box(); pg.mouse.move(d["x"] + d["width"] * .3, d["y"] + d["height"] * .3); pg.wait_for_timeout(150); shot()
            pg.evaluate("w=>[...document.querySelectorAll('.th-dw')].find(e=>e.dataset.w===w).click()", o["b"])
        elif q == "magnet":
            n = pg.evaluate("Thaw._cur()._.W.filter(o=>o.a).length")
            for k in range(n):
                a = pg.evaluate("Thaw._cur()._.W.filter(o=>o.a)[%d].a" % k); ch = pg.locator(".th-chip").bounding_box(); po = pg.locator(f".th-pole[data-a={a}]").bounding_box()
                if k == 0:
                    pg.mouse.move(ch["x"] + ch["width"] / 2, ch["y"] + 30); pg.mouse.down(); pg.mouse.move(po["x"] + po["width"] / 2, po["y"] - 10, steps=8); shot(); pg.mouse.up()
                else: pg.click(f".th-pole[data-a={a}]")
                pg.wait_for_timeout(1500)
        elif q == "thread":
            for k in pg.evaluate("[...document.querySelectorAll('.th-n[data-s=\"0\"]')].map(e=>e.dataset.i)"):
                a = pg.locator(f".th-n[data-s='0'][data-i='{k}']").bounding_box(); z = pg.locator(f".th-n[data-s='1'][data-i='{k}']").bounding_box(); pg.mouse.move(a["x"] + 20, a["y"] + 20); pg.mouse.down(); pg.mouse.move(z["x"] + 30, z["y"] + 20, steps=6); pg.mouse.up(); pg.wait_for_timeout(400)
                if k == "2": shot()
        elif q == "snow":
            pg.wait_for_timeout(1500)
            if first: shot()
            pg.evaluate("f=>[...document.querySelectorAll('.th-fl')].find(e=>e.dataset.x===f).click()", o["ex"][0]["f"])
        elif q == "drip" or q == "echo" and o["ex"] == []:
            f = (o["ex"][1 % len(o["ex"])]["f"] if o["ex"] else o["b"]); pg.wait_for_timeout(1300)
            if first: shot()
            pg.wait_for_timeout(1100 + 90 * len(f)); typ(f)
        elif q == "echo":
            if first: shot()
            t = pg.evaluate("[...document.querySelectorAll('.th-w')].map(e=>e.dataset.x)"); full = next((e["p"] + e["f"] + e["q"] for e in o["ex"] if sorted((e["p"] + e["f"] + e["q"]).strip().rstrip(".!?").split()) == sorted(t)), None)
            if not full: print("ЭХО", o["w"], t, pg.evaluate("document.querySelector('.th-pane,.th-st').innerHTML.slice(0,300)"), [x["p"]+x["f"]+x["q"] for x in o["ex"]]); break
            for x in full.strip().rstrip(".!?").split(): pg.evaluate("x=>[...document.querySelectorAll('.th-w:not(.th-off)')].find(e=>e.dataset.x===x&&e.tagName==='BUTTON').click()", x)
        elif q == "voice":
            if first: shot()
            pg.click(".th-mic")
        elif q == "story":
            L = pg.evaluate("(()=>{const o=Thaw._cur()._,s=o.story();return s?s.map(x=>x.f):o.W.map(w=>{const e=w.ex[2]||w.ex[1]||w.ex[0];return e&&e.f}).filter(Boolean)})()"); print("история:", L, "| ИИ:", pg.evaluate("!!Thaw._cur()._.story()"))
            for k, f in enumerate(L):
                if k == min(2, len(L) - 1): shot()
                typ(f); pg.wait_for_timeout(1750)
        n = 0
        while st() and st()[0] == P and n < 90: pg.wait_for_timeout(100); n += 1
        if n >= 90: ck(False, f"станция {q} зависла", (o and o["w"], er)); pg.screenshot(path=f"{SHOT}/{ENG}_{W}_stuck.png"); break
        if pg.evaluate("document.querySelector('.th').scrollWidth>innerWidth+1"): ck(False, "горизонтальная прокрутка на " + q)
    pg.wait_for_timeout(900); pg.screenshot(path=f"{SHOT}/{ENG}_{W}_end.png"); print("шаги:", len(log), " ".join(log)); R = pg.evaluate("[Thaw._cur()._.W.map(o=>[o.w,o.sk]),Thaw._cur()._.err,Thaw._cur()._.temp]"); print("снежинки:", R)
    ck(pg.locator(".th-res li").count() == 5, "итог показан"); ck({"ice", "shard", "lamp", "magnet", "snow", "thread", "voice", "drip", "story", "echo"} - ({"magnet"} if TL == "en" else set()) - ({"ice", "voice", "echo", "shard", "snow"} if OLD else set()) <= seen, "все станции встретились", seen)
    pg.click("[data-v]"); pg.click(".th-go"); pg.wait_for_timeout(700)
    for k in range(5):
        pg.evaluate("""()=>{const t=document.querySelector('.th-ball').textContent,o=Thaw._cur()._.W.map(o=>({b:o.b,tr:o.tr})).concat(BKX).find(o=>o.tr.split(/[,;(]/)[0].slice(0,34)===t);if(!o)return;const T=[...document.querySelectorAll('.th-t')];for(const a of T)for(const b of T)if(a!==b&&(a.dataset.x+b.dataset.x).toLowerCase()===o.b.toLowerCase()){a.click();b.click();return}}""".replace("BKX", json.dumps([dict(b=x["w"].split(" ", 1)[1] if x["w"][:4] in ("der ", "die ", "das ") else x["w"], tr=x["tr"]["ru" if "ru" in F else "uk"].replace("≈ ", "")) for x in BK]))); pg.wait_for_timeout(350)
        if k == 1: pg.wait_for_timeout(2500); pg.screenshot(path=f"{SHOT}/{ENG}_{W}_ava.png")
    ck(int(pg.inner_text("[data-sc]")) >= 3, "лавина считает слова", pg.inner_text("[data-sc]")); pg.click(".th-x[data-x]"); pg.wait_for_timeout(700); ck(not pg.locator(".th").count(), "закрылось"); pg.evaluate("document.querySelector('#snow').scrollIntoView()"); pg.wait_for_timeout(300); pg.screenshot(path=f"{SHOT}/{ENG}_{W}_coll.png")
    S = pg.evaluate("Object.entries(JSON.parse(localStorage.sd_wd_" + TL + ").w).filter(x=>x[1].a).map(([k,r])=>[k,r.b,r.a,Math.round((r.due-Date.now())/6e4)])"); print("повторения:", S); ck(len(S) >= 5 and all(x[1] >= 1 for x in S), "слова записаны в повторения"); ck(pg.locator(".sno button").count() == len(S), "«Мої сніжинки»"); ck(not er, "без ошибок JS", er); b.close()
print("ИТОГ:", "всё прошло" if not bad else f"✗ {bad}")
