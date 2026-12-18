#!/usr/bin/env python3
"""Аудит «льда» и значков пометок (17.12, просьба преподавателя):
1) говорение: подсказки 💭 появляются сразу после начала упражнения (до первого слова), сказанное учеником и преподавателем
   проступает под изморозью сразу — по черновому распознаванию, у обоих;
2) пометка преподавателя к упражнению через минуту «складывается» в значок на внешнем призрачном круге (у обоих), с картинкой-эмодзи,
   у ученика слова пометки сами ушли в Корзинку (без окна) и в тренажёр (wr_inbox); нажатие на значок разворачивает карточку.
Запуск: python3 tools/test/meet_ice_audit.py [репо] [страница] [учитель WxH] [ученик WxH] [упражнение]  (SHOT=1 — /tmp/ice_*.png)"""
import json, os, subprocess, sys, time, urllib.parse, functools
from playwright.sync_api import sync_playwright
print = functools.partial(print, flush=True)
HW = sys.argv[1] if len(sys.argv) > 1 else "."
LES = sys.argv[2] if len(sys.argv) > 2 else "lessons/en11_U7_A1_2026-12-15/part1.html"
TW, TH = map(int, (sys.argv[3] if len(sys.argv) > 3 else "1440x900").split("x")); SW, SH = map(int, (sys.argv[4] if len(sys.argv) > 4 else "820x1180").split("x"))
EX = sys.argv[5] if len(sys.argv) > 5 else "1.3"
SHOT = os.environ.get("SHOT") == "1"
SITE = "http://localhost:8123/homework/"; CODE = "clk12345"; OWN = "127.0.0.1:9001"; KEY = {}
ROOT = os.path.join(os.path.abspath(HW), "tools", "signal")
MIME = {".html": "text/html", ".js": "application/javascript", ".css": "text/css", ".json": "application/json", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg"}
FAKESR = r""";(function(){ class F { constructor(){ window.__fsr = this; this.acc = [] } start(){ this._on = 1 } stop(){ this._on = 0; this.onend && this.onend() } abort(){ this._on = 0 } }
window.webkitSpeechRecognition = F; window.SpeechRecognition = F;
window.__say = (t, fin) => { const r = window.__fsr; if (!r || !r.onresult || !r._on) return 'no'; const x = [{ transcript: t }]; x.isFinal = !!fin; if (fin) r.acc.push(x); const res = r.acc.slice(); if (!fin) res.push(x); r.onresult({ resultIndex: 0, results: res }); return 'ok' } })();"""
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
    init += FAKESR          # 15.12 (вечер, 6): и у учителя — его речь в говорении
    ctx.add_init_script(init); return ctx
W_ = "document.querySelector('#mt-site').contentWindow"

F = "document.querySelector('#mt-site').contentWindow"
probs = 0
def bad(s):
    global probs; probs += 1; print("✗ " + s)
def ok(c, s):
    print(("✓ " if c else "✗ ") + s)
    if not c:
        global probs; probs += 1
def gaps(pg): return pg.evaluate(f"() => [...{F}.document.querySelectorAll('.gm-card .gap.ia-w')].map(g => g.textContent.trim())")

pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9001"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
LES = sys.argv[2] if len(sys.argv) > 2 else "lessons/en11_U7_A1_2026-12-15/part3.html"
EX = sys.argv[5] if len(sys.argv) > 5 else "3.11"
SW_JS = f"() => [...{F}.document.querySelectorAll('.sd-gm-frost .fr-t:not(.out)')].map(x => (x.classList.contains('w-t') ? 't:' : 's:') + x.textContent)"
HN_JS = f"() => [...{F}.document.querySelectorAll('.sd-gm-frost .fr-h.in em')].map(x => x.textContent)"
def until(pg, js, cond, ms):
    t0 = time.time(); v = None
    while time.time() - t0 < ms / 1000:
        v = pg.evaluate(js)
        if cond(v): return v, int((time.time() - t0) * 1000)
        pg.wait_for_timeout(100)
    return v, -1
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
        i = tp.evaluate(f"() => {F}.__gm.groups.findIndex(g => g.num === {json.dumps(EX)})")
        tp.evaluate(f"() => {F}.__gm.go({i})")
        print(f"== {LES} {EX} · учитель {TW}x{TH} · ученик {SW}x{SH}")
        # 1) 📖 сам — и подсказки сразу, до первого слова
        on, t_on = until(sp, f"() => {F}.__rd.st().on && !!{F}.__rd.st().g && {F}.__rd.st().g.num === {json.dumps(EX)}", bool, 12000)
        ok(on, f"📖 сам включился у ученика ({t_on} мс после перехода)")
        h, t_h = until(sp, HN_JS, lambda v: len(v) >= 3, 4000)
        ok(len(h) >= 3 and 0 <= t_h <= 2500, f"подсказки у ученика сразу, до первого слова: {h} за {t_h} мс")
        # 2) черновое (не законченное) сказанное ученика — во льду сразу у обоих
        sp.evaluate(f"() => {F}.__say('I think the children share a bedroom', false)")
        s1, t1 = until(sp, SW_JS, lambda v: any("children" in x for x in v), 2000)
        s2, t2 = until(tp, SW_JS, lambda v: any("children" in x for x in v), 3000)
        ok(0 <= t1 <= 600 and t2 >= 0, f"сказанное ученика во льду: ученик {s1} за {t1} мс · учитель {s2} за {t2} мс")
        ok(all(x.startswith("s:") for x in s1) and "s:the" not in s1, f"служебные слова не показаны, слова ученика — синие: {s1}")
        sp.evaluate(f"() => {F}.__say('I think the children share a bathroom', false)")
        s3, t3 = until(tp, SW_JS, lambda v: any("bathroom" in x for x in v), 3000)
        ok(t3 >= 0 and not any("bedroom" in x for x in s3), f"черновое слово, которое браузер исправил, меняется на месте у учителя: {s3}")
        # 3) речь преподавателя — тоже сразу, у обоих
        tv, t_tv = until(tp, f"() => !!{F}.__rd.hn().tv", bool, 9000)
        ok(tv, "у учителя слушается его речь (говорение, у ученика 📖)")
        tp.evaluate(f"() => {F}.__say('what about your garden', false)")
        u1, tu1 = until(tp, SW_JS, lambda v: "t:garden" in v, 1500)
        u2, tu2 = until(sp, SW_JS, lambda v: "t:garden" in v, 3000)
        ok(0 <= tu1 <= 600 and tu2 >= 0, f"речь учителя во льду: учитель {u1} за {tu1} мс · ученик {u2} за {tu2} мс")
        pos = tp.evaluate(f"""() => {{ const r = {F}.sdRing, out = []; {F}.document.querySelectorAll('.sd-gm-frost .fr-t:not(.out)').forEach(e => {{ const b = e.getBoundingClientRect();
            out.push([Math.round(b.left + b.width / 2 - r.cx), Math.round(b.top + b.height / 2 - r.cy)]) }}); return {{ out, R: r.R }} }}""")
        ok(pos["out"] and all(y < -pos["R"] * .7 for _, y in pos["out"]), f"сказанное — дугой по верху круга: {pos['out']} (R {pos['R']})")
        if SHOT: tp.screenshot(path="/tmp/ice_t.png"); sp.screenshot(path="/tmp/ice_s.png")
        # 4) пометка преподавателя → сразу надписью по краю внутреннего круга, через минуту — по ободку внешнего (18.12; до этого — карточка и значок)
        nid = tp.evaluate(f"() => {{ const c = {F}.sdRing.card, el = [...c.querySelectorAll('.it p, p')].find(x => x.getClientRects().length) || c; const it = {F}.siteMN.add(el, 'Akkusativ: den Schlüssel, die Tür'); return it && it.id }}")
        tp.wait_for_timeout(2500)
        RIM = lambda cls: f"() => [...{F}.document.querySelectorAll('.smn-rg.{cls}')].map(g => g.dataset.id + '|' + g.textContent)"
        card = tp.evaluate(f"() => {{ const c = {F}.document.querySelector('.smn-c[data-id=\"{nid}\"]'); return !!(c && c.getClientRects().length && !c.classList.contains('smn-fold')) }}")
        inT, t_inT = until(tp, RIM("in"), lambda v: any(nid in x for x in v), 4000)
        inS, t_inS = until(sp, RIM("in"), lambda v: any(nid in x for x in v), 6000)
        ok(nid and not card and t_inT >= 0 and t_inS >= 0 and any("Schlüssel" in x for x in inT), f"пометка — сразу надписью по краю внутреннего круга у обоих, без карточки ({nid}): {inT} · {inS}")
        geo0 = tp.evaluate(f"""() => {{ const r = {F}.sdRing, t = {F}.document.querySelector('.smn-rg.in[data-id=\"{nid}\"] text'), p = t.getStartPositionOfChar(Math.floor(t.getNumberOfChars() / 2));
            return {{ k: +Math.hypot((p.x - r.cx) / r.Rx, (p.y - r.cy) / r.R).toFixed(2), dy: Math.round(p.y - r.cy) }} }}""")
        ok(.8 < geo0["k"] < 1 and geo0["dy"] > 0, f"надпись — у края внутреннего круга, снизу: {geo0}")
        age = f"""() => {{ Object.keys(localStorage).filter(k => k.startsWith('sd_mn:')).forEach(k => {{ const o = JSON.parse(localStorage.getItem(k) || '{{}}'); if (!o.items) return;
            o.items.forEach(x => {{ if (x.id === '{nid}') {{ x.at -= 70000; if (x.ed) x.ed -= 70000 }} }}); localStorage.setItem(k, JSON.stringify(o)) }}) }}"""
        tp.evaluate(age); sp.evaluate(age)          # «прошла минута»
        ic, t_ic = until(tp, RIM("out"), lambda v: any(nid in x for x in v), 6000)
        print("   надпись на ободке через", t_ic, "мс")
        gone = tp.evaluate(f"() => !{F}.document.querySelector('.smn-rg.in[data-id=\"{nid}\"]') && !{F}.document.querySelector('.smn-ic')")
        ok(t_ic >= 0 and gone, f"через минуту надпись ушла на ободок внешнего круга (значков нет): {ic}")
        geo = tp.evaluate(f"""() => {{ const r = {F}.sdRing, t = {F}.document.querySelector('.smn-rg.out[data-id=\"{nid}\"] text'), p = t.getStartPositionOfChar(Math.floor(t.getNumberOfChars() / 2)), o = {F}.SDR.orb(r.R, r.Ro - r.R);
            const x = p.x - r.cx, y = p.y - r.cy, k = Math.hypot(x / ((r.Ro2x + o.ro + r.Rx - r.R) / 2), y / ((r.Ro2 + o.ro) / 2)); return {{ k: +k.toFixed(2), ro: o.ro, Ro2: r.Ro2 }} }}""")
        ok(.85 < geo["k"] < 1.15, f"надпись — на внешнем призрачном круге (за меню сайта): {geo}")
        icS, t_icS = until(sp, RIM("out"), lambda v: any(nid in x for x in v), 6000)
        ok(t_icS >= 0, f"на ободке и у ученика: {icS}")
        bk, t_bk = until(sp, "() => ({ inbox: JSON.parse(localStorage.getItem('wr_inbox') || '[]').map(x => x.w), basket: JSON.parse(localStorage.getItem('sd_basket') || '[]').map(x => x.w + ':' + x.ask), ask: !document.querySelector('.sask') || document.querySelector('.sask').hidden })",
                         lambda v: "den Schlüssel" in v["inbox"] and "die Tür" in v["inbox"], 15000)
        ok(t_bk >= 0 and "den Schlüssel:0" in bk["basket"] and bk["ask"], f"у ученика слова пометки сами — в тренажёр и в Корзинку, без окна: {bk}")
        tb = tp.evaluate("() => JSON.parse(localStorage.getItem('wr_inbox') || '[]').length")
        ok(tb == 0, f"у учителя в его тренажёр ничего не ушло ({tb})")
        if SHOT: tp.wait_for_timeout(900); tp.screenshot(path="/tmp/ice_t2.png"); sp.screenshot(path="/tmp/ice_s2.png")
        pt = tp.evaluate(f"""() => {{ const f = {F}.frameElement ? {F}.frameElement.getBoundingClientRect() : {{ left: 0, top: 0 }}, t = {F}.document.querySelector('.smn-rg.out[data-id=\"{nid}\"] text'), p = t.getStartPositionOfChar(4); return [f.left + p.x, f.top + p.y] }}""")
        tp.mouse.move(pt[0], pt[1]); tp.wait_for_timeout(1200)
        pop = tp.evaluate(f"() => {{ const p = {F}.document.querySelector('.smn-icpop'); return p && !p.hidden ? p.innerText : '' }}")
        ok("Schlüssel" in pop, f"наведение — подсказка целиком: {pop[:90]!r}")
        if SHOT: tp.screenshot(path="/tmp/ice_t3.png")
        tp.mouse.move(5, 450); tp.wait_for_timeout(600)
        tp.mouse.click(pt[0], pt[1]); tp.wait_for_timeout(1500)
        back = tp.evaluate(f"() => {{ const c = {F}.document.querySelector('.smn-c[data-id=\"{nid}\"]'); return !!(c && c.getClientRects().length && !c.classList.contains('smn-fold')) }}")
        ok(back, "нажатие на надпись разворачивает карточку")
        if errs: bad("JS: " + "; ".join(errs[:3]))
        tc.close(); sc.close(); br.close()
finally:
    own.terminate(); pub.terminate()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
