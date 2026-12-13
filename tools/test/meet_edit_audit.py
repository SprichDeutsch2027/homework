#!/usr/bin/env python3
"""Видеоурок: правки в упражнении не должны «перелистывать» страницы круга у собеседника.
Учитель и ученик на разных экранах; у ученика выключена сцена (список), у учителя — сцена (по одному пункту).
Проверяется: 1) режим сцена/список выравнивается, оба видят один пункт; 2) учитель собирает кирпичики — у обоих тот же пункт;
3) ученик пишет в пропуск — у учителя страница не прыгает; 4) учитель листает — ученик следом.
Запуск: python3 tools/test/meet_edit_audit.py [репо] [страница] [номер упр. с кирпичиками] [номер упр. с пропусками]"""
import json, os, subprocess, sys, time, urllib.parse, functools
from playwright.sync_api import sync_playwright
print = functools.partial(print, flush=True)
HW = sys.argv[1] if len(sys.argv) > 1 else "."
PAGES = [sys.argv[2] if len(sys.argv) > 2 else "lessons/de9_U3_Starter_2026-12-12/part2.html"]; EXB = sys.argv[3] if len(sys.argv) > 3 else "2.5"; EXG = sys.argv[4] if len(sys.argv) > 4 else "2.7"
TW, TH, SW, SH = 1810, 1100, 1366, 768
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
 return {O:gg&&gg.ckO?gg.ckO.map(p=>p?p.length:0).join(','):'', fcn:g.querySelectorAll('.sd-gm-fc').length, nU:gg&&gg.ckK?gg.ckK.U.length:0, kind:gg&&gg.ckK?gg.ckK.kind:'', n:h?h.textContent:'?', ring:!!R.on, z:R.z, ck:gg?gg.ck:null, nck:gg&&gg.cks?gg.cks.length:1, pi:gg?gg.pi:null, items:leaf.sort(), empty:seen===0}})()"""
WAIT = r"""(async()=>{const w=document.querySelector('#mt-site').contentWindow; for(let k=0;k<30;k++){const A=w.document.getAnimations().filter(a=>{const t=a.effect&&a.effect.getComputedTiming();return t&&isFinite(t.endTime)&&a.playState==='running'}); if(!A.length)break; await new Promise(r=>setTimeout(r,120))} await new Promise(r=>setTimeout(r,250))})()"""

probs = 0
def chk(cond, msg):
    global probs
    if cond: print("✓", msg)
    else: probs += 1; print("✗", msg)
pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9001"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
FW = "document.querySelector('#mt-site').contentWindow"
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
             "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
        les = PAGES[0]; errs = []
        tc, sc = mk(br, TW, TH, les, nick="teach"), mk(br, SW, SH, les)
        sc.add_init_script("localStorage.setItem('sd_fx','0')")
        tp, sp = tc.new_page(), sc.new_page(); tp.on("pageerror", lambda e: errs.append("T " + str(e)[:150])); sp.on("pageerror", lambda e: errs.append("S " + str(e)[:150]))
        for pg in (tp, sp):
            pg.goto(SITE + "meet.html#" + CODE); pg.wait_for_selector(".mt-big", timeout=15000); pg.click(".mt-big"); pg.wait_for_timeout(1200)
        tp.wait_for_function("window.sdMeet && window.sdMeet.live === true", timeout=40000)
        sp.wait_for_function("window.sdMeet && window.sdMeet.live === true && window.sdMeet.verified === true", timeout=40000)
        tp.wait_for_timeout(4000)
        idx = lambda pg, num: pg.evaluate(f"{FW}.__gm.groups.findIndex(g=>g.num==='{num}')")
        def settle(ms=1800): tp.wait_for_timeout(ms); tp.evaluate(WAIT); sp.evaluate(WAIT)
        def both(): return tp.evaluate(SEE), sp.evaluate(SEE)
        def same(tag):
            a, b = both(); ok = a["n"] == b["n"] and a["items"] == b["items"] and not a["empty"] and not b["empty"]
            chk(ok, f"{tag}: учитель {a['n']} {a['ck']}/{a['nck']} {a['items'][:2]} · ученик {b['n']} {b['ck']}/{b['nck']} {b['items'][:2]}"); return a, b
        gi = idx(tp, EXB); tp.evaluate(f"{FW}.__gm.go({gi})"); settle(2500)
        a, b = same(f"{EXB} вход (сцена у учителя / список у ученика)")
        fxs = sp.evaluate(f"{FW}.__gm.groups[{gi}].fx"); chk(fxs == tp.evaluate(f"{FW}.__gm.groups[{gi}].fx"), f"режим выровнен (ученик fx={fxs})")
        tp.evaluate(f"{FW}.__gm.ck(1)"); settle(); same(f"{EXB} учитель листает на пункт 2")
        # учитель кладёт кирпичики (в «неправильном» порядке — без автоперехода)
        tf = tp.frame_locator("#mt-site")
        for k in range(3):
            ch = tf.locator(".gm-card .gm-lens:visible .ia-parts .ia-chip").last
            if ch.count(): ch.click(); tp.wait_for_timeout(500)
        settle(2200); a, b = same(f"{EXB} учитель собрал кирпичики")
        chk(a["ck"] == 1 and b["ck"] == 1, f"страница не сменилась (учитель {a['ck']}, ученик {b['ck']})")
        # ученик пишет в пропуск
        gi2 = idx(tp, EXG); tp.evaluate(f"{FW}.__gm.go({gi2})"); settle(2500); tp.evaluate(f"{FW}.__gm.ck(1)"); settle(); a0, b0 = same(f"{EXG} учитель на странице 2")
        sf = sp.frame_locator("#mt-site"); gp = sf.locator(".gm-card .gm-lens:visible .gap.ia-w").first
        seq = []
        if gp.count():
            gp.click(); sp.wait_for_timeout(200)
            for w in ["Wann ", "hast ", "du ", "Geburtstag?"]:
                sp.keyboard.type(w, delay=60); tp.wait_for_timeout(700); seq.append(tp.evaluate(SEE)["ck"])
            sp.keyboard.press("Tab"); settle(2500)
        else: chk(False, "у ученика нет видимого пропуска")
        a, b = both()
        chk(all(x == a0["ck"] for x in seq) and a["ck"] == a0["ck"], f"у учителя страница не прыгала, пока ученик писал: {seq} → {a['ck']}")
        same(f"{EXG} после ввода ученика")
        tp.evaluate(f"{FW}.__gm.ck(0)"); settle(); same(f"{EXG} учитель листает назад")
        if errs: probs += 1; print("✗ JS:", errs[:3])
        tc.close(); sc.close(); br.close()
finally:
    own.terminate(); pub.terminate()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
