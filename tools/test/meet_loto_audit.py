#!/usr/bin/env python3
"""🎧 Лото по шагам в видеоуроке (24.12): у преподавателя и ученика — одна и та же запись, варианты появляются у обоих после записи,
ошибка и верный ответ видны обоим, «→» нажимает то один, то другой. Стенд — как в meet_sync_audit.py.
Запуск: python3 tools/test/meet_loto_audit.py [репо] [страница,…] [учитель WxH] [ученик WxH]
Нужны: `npm i peer@1` в /tmp/ref, node, playwright, /usr/bin/google-chrome."""
import json, os, subprocess, sys, time, urllib.parse, functools
from playwright.sync_api import sync_playwright
print = functools.partial(print, flush=True)
HW = sys.argv[1] if len(sys.argv) > 1 else "."
PAGES = (sys.argv[2] if len(sys.argv) > 2 else "lessons/de89_U12_A2_2026-12-24/part1.html").split(",")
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
            tp.wait_for_timeout(4000)
            tw = "document.querySelector('#mt-site').contentWindow"
            n = tp.evaluate(f"{tw}.__gm ? {tw}.__gm.groups.length : 0")
            print(f"== {les} · учитель {TW}x{TH} · ученик {SW}x{SH} · упражнений {n}")
            i = tp.evaluate(f"{tw}.__gm.groups.findIndex(g=>g.el.querySelector('table.loto')&&g.el.querySelector('.it>p .au-b'))")
            if i < 0: print("нет лото по записям"); probs += 1; continue
            tp.evaluate(f"{tw}.__gm.go({i})")
            sp.wait_for_function("i=>{const w=document.querySelector('#mt-site').contentWindow;return w.__gm&&w.__gm.groups[i].el.classList.contains('gm-show')}", arg=i, timeout=20000); tp.wait_for_timeout(2600)
            LS = """(i)=>{const w=document.querySelector('#mt-site').contentWindow,g=w.__gm.groups[i],t=g.el.querySelector('table.loto'),v=e=>e.getClientRects().length>0;
              return {cur:w.__gm.groups.findIndex(x=>x.el.classList.contains('gm-show')),p:[...g.el.querySelectorAll('.it>p')].map((x,k)=>v(x)?k+1:0).filter(Boolean),wait:t.classList.contains('lt-wait'),td:[...t.querySelectorAll('td')].filter(v).map(x=>x.textContent+(x.classList.contains('lt-ok')?' OK':x.classList.contains('lt-bad')?' BAD':x.classList.contains('lt-go')?' GO':'')),ring:!!(w.sdRing||{}).on}}"""
            def cmp(what, need):
                global probs
                a, b = tp.evaluate(LS, i), sp.evaluate(LS, i); r = {k: a[k] for k in ("cur", "p", "wait", "td")} == {k: b[k] for k in ("cur", "p", "wait", "td")}; ok = r and need(a)
                if not ok: probs += 1
                print("✓" if ok else "✗", what, a if ok else f"\n   T {a}\n   S {b}")
            fr = lambda pg: pg.frame_locator("#mt-site")
            def click(pg, sel, **k): fr(pg).locator(sel, **k).locator("visible=true").first.click(timeout=8000)
            P = tp.evaluate(f"(()=>{{const L={tw}.__gm.t.ltPlan({tw}.__gm.groups[{i}]);return {{n:L.U.length,a:L.ans.map(x=>L.cells[x].textContent),bad:L.show.map((s,k)=>L.cells[s.find(x=>x!==L.ans[k])].textContent)}}}})()")
            for k in range(P["n"]):
                if k: click((sp if k % 2 else tp), ".sd-gm-ok"); tp.wait_for_timeout(2500)
                cmp(f"запись {k+1}: до прослушивания", lambda a: a["p"] == [k + 1] and a["wait"] and len(a["td"]) == 3)
                click(tp if k % 2 == 0 else sp, ".gm-show .au-b"); tp.wait_for_timeout(1500)
                for pg in (tp, sp): pg.wait_for_function("()=>!document.querySelector('#mt-site').contentDocument.querySelector('.gm-show .au-b.on')", timeout=40000)
                tp.wait_for_timeout(1200); cmp("прозвучала", lambda a: not a["wait"])
                click(sp, "table.gm-lt td", has_text=P["bad"][k]); tp.wait_for_function("()=>document.querySelector('#mt-site').contentDocument.querySelector('.gm-show .lt-bad')", timeout=1300, polling=50); cmp("ученик ошибся", lambda a: any(x.endswith(" BAD") for x in a["td"]))
                tp.wait_for_timeout(2200); cmp("ошибка погасла", lambda a: not any(x.endswith(" BAD") for x in a["td"]))
                click(sp, "table.gm-lt td", has_text=P["a"][k]); tp.wait_for_timeout(1300); cmp("верно", lambda a: P["a"][k] + " OK" in a["td"] and sum(x.endswith(" GO") for x in a["td"]) == 2)
            if errs: probs += 1; print("✗ JS:", errs[:3])
            tc.close(); sc.close()
        br.close()
finally:
    own.terminate(); pub.terminate()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
