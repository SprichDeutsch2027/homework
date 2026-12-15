#!/usr/bin/env python3
"""Аудит синхронизации круга в видеоуроке (Sprich Meet): преподаватель и ученик на РАЗНЫХ экранах должны видеть
одно и то же — тот же кусок упражнения, целиком, ничего пустого. Преподаватель проходит все упражнения и все куски,
после каждого шага сравниваются видимые пункты у обоих.
Запуск: python3 tools/test/meet_sync_audit.py [репо] [страница,…] [учитель WxH] [ученик WxH]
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
            tp.wait_for_timeout(4000)
            tw = "document.querySelector('#mt-site').contentWindow"
            n = tp.evaluate(f"{tw}.__gm ? {tw}.__gm.groups.length : 0")
            print(f"== {les} · учитель {TW}x{TH} · ученик {SW}x{SH} · упражнений {n}")
            for i in range(n):
                tp.evaluate(f"{tw}.__gm.go({i})"); tp.wait_for_timeout(2200); tp.evaluate(WAIT); sp.evaluate(WAIT)
                nck = tp.evaluate(SEE)["nck"]
                for k in range(nck):
                    if k: tp.evaluate(f"{tw}.__gm.ck({k})"); tp.wait_for_timeout(1800); tp.evaluate(WAIT); sp.evaluate(WAIT)
                    a, b = tp.evaluate(SEE), sp.evaluate(SEE); iss = []
                    if a.get("none") or b.get("none"): iss.append("нет карточки")
                    else:
                        if a["n"] != b["n"]: iss.append(f"разные упражнения {a['n']} / {b['n']}")
                        if a["empty"]: iss.append("ПУСТО у учителя")
                        if b["empty"]: iss.append("ПУСТО у ученика")
                        if a["ring"] and (b["ring"] or (b.get("mir") and a["kind"] == "match")) and a["items"] != b["items"]:      # 15.12: пары — одинаково и на экране без круга
                            iss.append(f"разное [{a['kind']} {a['nU']}u O{a['O']} / {b['kind']} {b['nU']}u O{b['O']}]: учитель {a['ck']}/{a['nck']} pi{a['pi']} {a['items'][:3]} · ученик {b['ck']}/{b['nck']} pi{b['pi']} {b['items'][:3]}")
                        if a["ring"] and not b["ring"] and a["kind"] == "match" and not b.get("mir"): iss.append("пары: у ученика без круга — не тот же кусок (нет зеркала)")
                        if a["ring"] != b["ring"]: print(f"   {a['n']}: у {'ученика' if a['ring'] else 'учителя'} обычной карточкой (не влезло в круг) — видно всё упражнение")
                    if iss: probs += 1; print(f"✗ {a.get('n')} кусок {k+1}/{nck}: " + " · ".join(iss))
                    else: print(f"✓ {a.get('n')} кусок {k+1}/{nck}")
            if errs: probs += 1; print("✗ JS:", errs[:3])
            tc.close(); sc.close()
        br.close()
finally:
    own.terminate(); pub.terminate()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
