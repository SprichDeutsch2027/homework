#!/usr/bin/env python3
"""Аудит «ученик отвечает — преподаватель видит» в видеоуроке (Sprich Meet), 15.12 (по просьбе преподавателя):
у ученика и преподавателя один и тот же пункт (в том числе когда у ученика экран без круга — планшет «стоя»), верный ответ ученика —
у обоих зелёное и переход к следующему пункту (сцена), кирпичики — реакция «верно», пары — следующая страница, когда страница решена.
Запуск: python3 tools/test/meet_answer_audit.py [репо] [страница] [учитель WxH] [ученик WxH] [упражнения через запятую]
Нужны: `npm i peer@1` в /tmp/ref, node, playwright, /usr/bin/google-chrome. SHOT=1 — снимки /tmp/ans_*.png"""
import json, os, subprocess, sys, time, urllib.parse, functools
from playwright.sync_api import sync_playwright
print = functools.partial(print, flush=True)
HW = sys.argv[1] if len(sys.argv) > 1 else "."
LES = sys.argv[2] if len(sys.argv) > 2 else "lessons/en11_U7_A1_2026-12-15/part2.html"
TW, TH = map(int, (sys.argv[3] if len(sys.argv) > 3 else "1440x900").split("x")); SW, SH = map(int, (sys.argv[4] if len(sys.argv) > 4 else "820x1180").split("x"))
EXS = (sys.argv[5] if len(sys.argv) > 5 else "2.1,2.4,2.5,2.6").split(",")
SHOT = os.environ.get("SHOT") == "1"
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
W_ = "document.querySelector('#mt-site').contentWindow"
def ans(pg, num, idx):
    return pg.evaluate(f"""async ([n, i]) => {{ const w = {W_};
      const tap = e => {{ e.dispatchEvent(new w.PointerEvent('pointerdown', {{bubbles: true}})); e.click() }};
      const g = w.__gm.groups.find(x => x.num === n), E = w.siteLX.ex(n), it = [...g.el.querySelectorAll('.it > p')][i];
      const nz = s => String(s).toLowerCase().replace(/[^a-z0-9äöüß①②③④ ]+/g, ' ').replace(/\\s+/g, ' ').trim();
      if (!it) return 'нет пункта'; const k = E.a[i] && E.a[i].a;
      const opt = [...it.querySelectorAll('.ia-opt')]; if (opt.length) {{ const o = opt.find(o => nz(o.textContent) === nz(k)); if (!o) return 'нет варианта ' + k; tap(o); return 'pick ' + k }}
      const sl = [...it.querySelectorAll('.ia-slot')]; if (sl.length) {{ const o = sl.find(o => (o.dataset.lab || o.textContent).trim() === k.trim()); if (!o) return 'нет места ' + k; tap(o); return 'slot ' + k }}
      const ch = [...it.querySelectorAll('.ia-parts .ia-chip')]; if (ch.length) {{ let rest = nz(k); const out = [];
        while (rest) {{ const free = ch.filter(c => !out.includes(c)); const c = free.slice().sort((a, b) => b.textContent.length - a.textContent.length).find(c => {{ const t = nz(c.textContent); return t && (rest === t || rest.startsWith(t + ' ')) }}); if (!c) break; out.push(c); rest = rest.slice(nz(c.textContent).length).trim() }}
        ch.filter(c => !out.includes(c)).forEach(c => out.push(c));
        for (const c of out) {{ tap(c); await new Promise(r => setTimeout(r, 150)) }} return 'bricks ' + out.map(c => c.textContent).join(' ') }}
      return 'неизвестный пункт' }}""", [num, idx])
def see(pg):
    return pg.evaluate(f"""() => {{ const w = {W_}, g = w.__gm.groups.find(x => x.el.classList.contains('gm-card')); if (!g) return {{none: 1}};
      const vis = e => e.getClientRects().length && !e.closest('.gm-ck-off');
      const its = [...g.el.querySelectorAll('.it > p, .it > li')].filter(vis).map(p => ((p.querySelector('.n') || {{}}).textContent || '?').trim());
      return {{n: g.num, ring: !!(w.sdRing && w.sdRing.on), ck: g.ck, nck: g.cks ? g.cks.length : 1, fx: !!g.fx, mir: !!g.mir, its,
        ok: g.el.querySelectorAll('.ia-build.fx-ok').length, bad: g.el.querySelectorAll('.ia-build.fx-wr').length}} }}""")
probs = 0
def bad(s):
    global probs; probs += 1; print("✗ " + s)
pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9001"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
             "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
        errs = []
        tc, sc = mk(br, TW, TH, LES, nick="teach"), mk(br, SW, SH, LES)
        tp, sp = tc.new_page(), sc.new_page(); tp.on("pageerror", lambda e: errs.append("T " + str(e)[:150])); sp.on("pageerror", lambda e: errs.append("S " + str(e)[:150]))
        for pg in (tp, sp):
            pg.goto(SITE + "meet.html#" + CODE); pg.wait_for_selector(".mt-big", timeout=15000); pg.click(".mt-big"); pg.wait_for_timeout(1200)
        tp.wait_for_function("window.sdMeet && window.sdMeet.live === true", timeout=40000)
        sp.wait_for_function("window.sdMeet && window.sdMeet.live === true && window.sdMeet.verified === true", timeout=40000)
        tp.wait_for_timeout(4000)
        # окна видео одинаковой формы
        for nm, pg in (("учитель", tp), ("ученик", sp)):
            sz = pg.evaluate("() => ['.mt-them', '.mt-me'].map(s => { const r = document.querySelector(s).getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)] })")
            ok = all(h and abs(h / w - .75) < .05 for w, h in sz if w)          # одна форма 4 : 3 (на телефоне своё окно — маленькое в углу, той же формы)
            print(f"{'✓' if ok else '✗'} окна видео у {nm}: {sz}");
            if not ok: probs += 1
        print(f"== {LES} · учитель {TW}x{TH} · ученик {SW}x{SH}")
        for num in EXS:
            i = tp.evaluate(f"() => {W_}.__gm.groups.findIndex(g => g.num === {json.dumps(num)})")
            tp.evaluate(f"() => {W_}.__gm.go({i})"); tp.wait_for_timeout(3500)
            a, b = see(tp), see(sp)
            print(f"-- {num}: учитель ring={a['ring']} fx={a['fx']} {a['ck']}/{a['nck']} пункты {a['its']} · ученик ring={b['ring']} mir={b['mir']} {b['ck']}/{b['nck']} пункты {b['its']}")
            if SHOT: tp.screenshot(path=f"/tmp/ans_{num}_t0.png"); sp.screenshot(path=f"/tmp/ans_{num}_s0.png")
            if a["n"] != b["n"]:
                for _ in range(6):
                    sp.wait_for_timeout(1500); b = see(sp)
                    if os.environ.get("DBG"): print("   … ученик", b, sp.evaluate(f"() => {{ const w = {W_}; return [w.__gm.groups.findIndex(g => g.el.classList.contains('gm-card'))] }}"))
                    if a["n"] == b["n"]: break
                if a["n"] != b["n"]: bad(f"{num}: разные упражнения (ученик остался на {b['n']})"); continue
            if a["its"] != b["its"] and num != "2.6": bad(f"{num}: разные пункты: учитель {a['its']} · ученик {b['its']}")
            if num == "2.6":
                # пары: ученик соединяет верно пары первой страницы учителя
                rows = tp.evaluate(f"() => {{ const w = {W_}, g = w.__gm.groups.find(x => x.el.classList.contains('gm-card')); return g.cks ? g.cks[g.ck].map(r => g.ckK.U.indexOf(r)) : [] }}")
                key = sp.evaluate(f"() => {W_}.siteLX.ex('2.6').a[0].a")
                import re
                pr = {int(m.group(1)) - 1: m.group(2) for m in re.finditer(r"(\d)([a-j])", key)}
                for r in rows:
                    sp.evaluate(f"""([i, l]) => {{ const w = {W_}, m = w.document.querySelector('.gm-card .match'), tap = e => {{ e.dispatchEvent(new w.PointerEvent('pointerdown', {{bubbles: true}})); e.click() }};
                      const L = [...m.querySelectorAll('.ia-ml')], R = [...m.querySelectorAll('.ia-mr')].find(x => (x.querySelector('.n') || {{}}).textContent.trim().replace('.', '') === l);
                      tap(L[i]); tap(R) }}""", [r, pr[r]]); sp.wait_for_timeout(400)
                tp.wait_for_timeout(3500); a2 = see(tp)
                print(f"   пары {rows} соединены учеником → у учителя страница {a2['ck'] + 1}/{a2['nck']}")
                if a2["ck"] != a["ck"] + 1: bad(f"2.6: страница не сменилась у учителя ({a['ck']} → {a2['ck']})")
                continue
            for k in range(3):
                r = ans(sp, num, k); sp.wait_for_timeout(600)
                if SHOT and k == 0: tp.screenshot(path=f"/tmp/ans_{num}_t1.png"); sp.screenshot(path=f"/tmp/ans_{num}_s1.png")
                if num == "2.5":
                    tp.wait_for_timeout(900); a1 = see(tp); b1 = see(sp)
                    if a1["ok"] < k + 1 or b1["ok"] < k + 1: bad(f"2.5 пункт {k+1}: нет «верно» у кирпичиков (учитель {a1['ok']}, ученик {b1['ok']}, неверно {a1['bad']}/{b1['bad']})")
                tp.wait_for_timeout(4200); a, b = see(tp), see(sp)
                print(f"   ответ «{r}» → учитель {a['ck'] + 1}/{a['nck']} {a['its']} · ученик {b['ck'] + 1}/{b['nck']} {b['its']}")
                if a["fx"] and a["ck"] != k + 1: bad(f"{num}: у учителя нет перехода к пункту {k + 2}")
                if a["its"] != b["its"]: bad(f"{num}: после ответа разные пункты: учитель {a['its']} · ученик {b['its']}")
        if errs: bad("JS: " + "; ".join(errs[:3]))
        tc.close(); sc.close(); br.close()
finally:
    own.terminate(); pub.terminate()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
