#!/usr/bin/env python3
"""❄️ «Вгадай!» в видеоуроке вдвоём (mind.js): то же слово у преподавателя и ученика, ‹ ›, «оба нажали», новая связь, карточки и назад.
Запуск: python3 tools/test/meet_guess_audit.py [репо] [страница,…] [учитель WxH] [ученик WxH]
Нужны: `npm i peer@1` в /tmp/ref, node, playwright, /usr/bin/google-chrome."""
import json, os, subprocess, sys, time, urllib.parse, functools
from playwright.sync_api import sync_playwright
print = functools.partial(print, flush=True)
HW = sys.argv[1] if len(sys.argv) > 1 else "."
PAGES = (sys.argv[2] if len(sys.argv) > 2 else "lessons/en14_U6_A1_2026-12-12/part1.html").split(",")
TW, TH = map(int, (sys.argv[3] if len(sys.argv) > 3 else "1440x900").split("x")); SW, SH = map(int, (sys.argv[4] if len(sys.argv) > 4 else "1280x720").split("x"))
SITE = "http://localhost:8123/homework/"; CODE = "clk12345"; OWN = "127.0.0.1:9001"; KEY = {}
ROOT = os.path.join(os.path.abspath(HW), "tools", "signal")
MIME = {".html": "text/html", ".js": "application/javascript", ".css": "text/css", ".json": "application/json", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg"}
ROOM = {"c": CODE, "lb": "Тест", "at": 1, "m": 60}
def mk(browser, W, H, les, nick=None):
    ctx = browser.new_context(viewport={"width": W, "height": H}, permissions=["camera", "microphone"])
    def site(route):
        u = urllib.parse.urlparse(route.request.url); f = os.path.join(HW, u.path[len("/homework/"):] or "index.html")
        if os.path.isfile(f): route.fulfill(path=f, content_type=MIME.get(os.path.splitext(f)[1], "application/octet-stream"))
        else: route.fulfill(status=404, body="nf")
    def gs(route):
        r = route.request; q = urllib.parse.parse_qs(urllib.parse.urlparse(r.url).query)
        if r.method == "POST":
            d = json.loads(r.post_data or "{}")
            if d.get("type") == "meet" and d.get("act") == "live": body = {"ok": True, "ice": None}
            elif d.get("type") == "meet" and d.get("act") == "key":
                if "jwk" not in KEY: KEY["jwk"] = d.get("jwk")
                body = {"ok": True, "mine": (d.get("jwk") or {}).get("x") == KEY["jwk"].get("x")}
            elif d.get("type") == "meet": body = {"ok": True, "host": d.get("act") == "host" and d.get("code") == CODE, "rooms": [ROOM], "srv": OWN}
            elif d.get("type") == "me": body = {"ok": True, "nick": nick}
            else: body = {"ok": True}
        elif "room" in q and "turn" not in q: body = {"room": q["room"][0] == CODE, "srv": OWN, "key": KEY.get("jwk")}
        elif "v" in q: body = {"v": 20}
        else: body = {"ice": None}
        route.fulfill(status=200, content_type="application/json", body=json.dumps(body), headers={"Access-Control-Allow-Origin": "*"})
    ctx.route("http://localhost:8123/**", site); ctx.route("https://script.google.com/**", gs)
    ctx.route(lambda u: not u.startswith("http://localhost:8123") and not u.startswith("https://script.google.com") and "127.0.0.1" not in u, lambda r: r.abort())
    init = f"localStorage.setItem('wr_ui_l', 'ru'); localStorage.setItem('sd_meet_pub', '127.0.0.1:9002'); sessionStorage.setItem('sd_meet_page', '{SITE}{les}');"
    if nick: init += f"localStorage.setItem('sd_acc', JSON.stringify({{nick: '{nick}', tok: 'tok1'}}));"
    ctx.add_init_script(init); return ctx
# что видно в круге: номер упражнения, кусок, тексты видимых пунктов; пусто ли
SEE = r"""(()=>{const w=document.querySelector('#mt-site').contentWindow, d=w.document, R=w.sdRing||{}, g=d.querySelector('.gm-card');
 if(!g) return {none:1}; const h=g.querySelector('h2 .num');
 const op=e=>{let o=1; for(let x=e;x&&x!==d.body;x=x.parentElement) o*=+w.getComputedStyle(x).opacity; return o};
 const items=[...g.querySelectorAll('.gm-mL,.gm-mR,.sd-gm-fc,.gm-lens')].filter(e=>e.getClientRects().length && !e.closest('.gm-ck-off'));
 const leaf=items.filter(e=>!items.some(o=>o!==e && e.contains(o))).map(e=>(e.getAttribute('aria-label')||e.textContent||'').replace(/\s+/g,' ').trim().slice(0,40)).filter(Boolean);
 let seen=0; for(const e of g.querySelectorAll('*')){ if(!e.getClientRects().length) continue; const r=e.getBoundingClientRect(); if(r.width<4||r.height<4) continue;
   const cs=w.getComputedStyle(e); const v=[...e.childNodes].some(n=>n.nodeType===3&&n.data.trim())||/^(IMG|INPUT|TEXTAREA)$/.test(e.tagName)||(cs.backgroundImage!=='none'&&r.width>40);
   if(v&&cs.visibility!=='hidden'&&op(e)>.5){seen++; if(seen>2) break} }
 const gg=w.__gm&&w.__gm.groups.find(x=>x.el===g);
 return {mir:!!(gg&&gg.mir), O:gg&&gg.ckO?gg.ckO.map(p=>p?p.length:0).join(','):'', fcn:g.querySelectorAll('.sd-gm-fc').length, nU:gg&&gg.ckK?gg.ckK.U.length:0, kind:gg&&gg.ckK?gg.ckK.kind:'', n:h?h.textContent:'?', ring:!!R.on, z:R.z, ck:gg?gg.ck:null, nck:gg&&gg.cks?gg.cks.length:1, pi:gg?gg.pi:null, items:leaf.sort(), empty:seen===0}})()"""
WAIT = r"""(async()=>{const w=document.querySelector('#mt-site').contentWindow; for(let k=0;k<30;k++){const A=w.document.getAnimations().filter(a=>{const t=a.effect&&a.effect.getComputedTiming();return t&&isFinite(t.endTime)&&a.playState==='running'}); if(!A.length)break; await new Promise(r=>setTimeout(r,120))} await new Promise(r=>setTimeout(r,250))})()"""
probs = 0
pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9001"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
             "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
        for les in PAGES:
            KEY.clear(); errs = []
            tc, sc = mk(br, TW, TH, les, nick="teach"), mk(br, SW, SH, les)
            tp, sp = tc.new_page(), sc.new_page(); tp.on("pageerror", lambda e: errs.append("T " + str(e)[:150])); sp.on("pageerror", lambda e: errs.append("S " + str(e)[:150]))
            for pg in (tp, sp):
                pg.goto(SITE + "meet.html#" + CODE); pg.wait_for_selector(".mt-big", timeout=15000); pg.click(".mt-big"); pg.wait_for_timeout(1200)
            try:
                tp.wait_for_function("window.sdMeet && window.sdMeet.live === true", timeout=40000)
                sp.wait_for_function("window.sdMeet && window.sdMeet.live === true && window.sdMeet.verified === true", timeout=40000)
            except Exception: print(f"!! {les}: нет связи"); probs += 1; tc.close(); sc.close(); continue
            for pg in (tp, sp): pg.wait_for_function("(()=>{const w=document.querySelector('#mt-site').contentWindow;return !!(w.__gm&&w.__gm.groups&&w.__gm.std)})()", timeout=60000)
            tp.wait_for_timeout(4000)
            tw = "document.querySelector('#mt-site').contentWindow"
            n = tp.evaluate(f"{tw}.__gm ? {tw}.__gm.groups.length : 0")
            print(f"== {les} · учитель {TW}x{TH} · ученик {SW}x{SH} · упражнений {n}")
            Q = lambda pg: pg.evaluate("""()=>{const w=document.querySelector('#mt-site').contentWindow,d=w.document,g=w.__gm.groups[w.__gm.std.cur()],m=d.querySelector('.mi-gl'),n=m&&m.closest('.mi-st'),L=n?[...n.querySelectorAll('.mi-lamps i')]:[];return {num:g.num,ck:g.ck||0,test:!!(n&&n.getClientRects().length),N:L.length,i:L.findIndex(x=>x.classList.contains('now')),done:L.filter(x=>/yes|nop/.test(x.className)).length,end:!!(n&&n.querySelector('.mi-fan'))}}""")
            J = lambda pg, js, ms=1300: (pg.evaluate(f"(()=>{{const w={tw},d=w.document;{js}}})()"), tp.wait_for_timeout(ms))
            OK, PRV, ANS = "d.querySelector('.sd-gm-ok').click()", "d.querySelector('.sd-gm-prev').click()", "d.querySelector('.mi-ch button:not(:disabled)').click()"
            def same(m, **want):
                global probs
                for _ in range(30):      # два окна с видео на слабой машине переходят долго — ждём, пока сойдутся
                    a, b = Q(tp), Q(sp); ok = a == b and all(a[k] == v for k, v in want.items())
                    if ok: break
                    tp.wait_for_timeout(400)
                probs += 0 if ok else 1; print("✓" if ok else "✗", m, "" if ok else f"учитель {a} · ученик {b} · ждали {want}")
            J(tp, "w.__gm.go(w.__gm.groups.findIndex(x=>x.el.querySelector('img.collage')))", 3500); same("тест открыт у обоих", test=True, i=0); N = Q(tp)["N"]
            RG_ = lambda pg: pg.evaluate("()=>{const w=document.querySelector('#mt-site').contentWindow,R=w.sdRing;return [!!(R&&R.on),!!(R&&R.vin)]}"); r = [RG_(tp), RG_(sp)]; ok = all(x[0] for x in r); probs += 0 if ok else 1; print("✓" if ok else "✗", "тест в круге у обоих", r)
            J(sp, ANS, 4500); same("ответил ученик → дальше у обоих, на один шаг", i=1, done=1); J(tp, ANS, 4500); same("ответил преподаватель", i=2, done=2)
            J(tp, PRV); same("преподаватель ‹ — предыдущее слово у обоих", test=True, i=1); tp.wait_for_timeout(3500); same("и стоит на месте", test=True, i=1); J(sp, PRV); same("ученик ‹", i=0)
            tp.evaluate(f"(()=>{{{tw}.document.querySelector('.sd-gm-ok').click()}})()"); sp.wait_for_timeout(250); sp.evaluate(f"(()=>{{{tw}.document.querySelector('.sd-gm-ok').click()}})()"); tp.wait_for_timeout(1500); same("оба нажали › почти вместе — один шаг", i=1)
            tp.screenshot(path="/tmp/g/meet_t.png"); sp.screenshot(path="/tmp/g/meet_s.png")
            for pg in (tp, sp): J(pg, "d.dispatchEvent(new w.CustomEvent('gm:link',{detail:{role:%s}}))" % ("'t'" if pg is tp else "'s'"), 900)
            same("связь восстановилась — тест на месте", test=True, i=1, done=2)
            # преподаватель просмотрел тест заранее и закрыл его; ученик открывает урок впервые
            J(sp, "d.querySelectorAll('.mi-lamps button')[%d].click()" % (N - 1)); same("лампочка — к последнему слову", i=N - 1); J(sp, ANS, 4500); same("итог у обоих", end=True); I0 = tp.evaluate(f"{tw}.__gm.std.cur()"); J(tp, OK, 3500); CU = lambda: [pg.evaluate(f"{tw}.__gm.std.cur()") for pg in (tp, sp)]; [tp.wait_for_timeout(400) for _ in range(30) if CU() != [I0 + 1] * 2]; tp.wait_for_timeout(2500); cu = CU(); ok = cu == [I0 + 1] * 2; probs += 0 if ok else 1; print("✓" if ok else "✗", "› — следующее упражнение у обоих", cu)
            J(tp, f"w.__gm.go({I0})", 3500); print("  go назад:", CU()); same("назад — итог у обоих", end=True); J(tp, PRV, 1800); J(tp, "d.querySelector('.mi-x[data-x]').click()", 3500); same("«К словам» — карточки у обоих", test=False, ck=0); print("  карточки в круге:", RG_(tp), RG_(sp)); tp.screenshot(path="/tmp/g/meet_ct.png"); sp.screenshot(path="/tmp/g/meet_cs.png"); J(tp, OK, 1800); same("вторая страница карточек", test=False, ck=1); J(sp, PRV, 1800); same("‹ — первая страница", test=False, ck=0); J(sp, PRV, 1800); same("‹ — снова тест", test=True, i=N - 1)
            if errs: probs += 1; print("✗ JS:", errs[:3])
            tc.close(); sc.close()
        br.close()
finally:
    own.terminate(); pub.terminate()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
