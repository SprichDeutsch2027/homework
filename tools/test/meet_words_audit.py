#!/usr/bin/env python3
"""Видеоурок → Корзинка (22.12): настоящий звонок двух браузеров; заметки преподавателя; конец звонка → у ученика в Корзинке слова урока и всё из заметок.
Нужны: `npm i peer` в /tmp/ref, node, playwright. Запуск: python3 tools/test/meet_words_audit.py [репо] [страница]"""
import json, os, subprocess, sys, time, urllib.parse, functools
from playwright.sync_api import sync_playwright
print = functools.partial(print, flush=True)
HW = sys.argv[1] if len(sys.argv) > 1 else "."
LES = sys.argv[2] if len(sys.argv) > 2 else "lessons/de88_U11_A2_2026-12-22/part1.html"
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
        tc, sc = mk(br, 1440, 900, LES, nick="teach"), mk(br, 1280, 800, LES)
        tp, sp = tc.new_page(), sc.new_page(); tp.on("pageerror", lambda e: errs.append("T " + str(e)[:150])); sp.on("pageerror", lambda e: errs.append("S " + str(e)[:150]))
        for pg in (tp, sp):
            pg.goto(SITE + "meet.html#" + CODE); pg.wait_for_selector(".mt-big", timeout=15000); pg.click(".mt-big"); pg.wait_for_timeout(1200)
        tp.wait_for_function("window.sdMeet && window.sdMeet.live === true", timeout=40000)
        sp.wait_for_function("window.sdMeet && window.sdMeet.live === true && window.sdMeet.verified === true", timeout=40000); sp.wait_for_timeout(5000)
        for tx in ("der Beitrag — взнос\\nden Schlüssel", "Ich muss morgen unbedingt meinen Chef anrufen und zum Arzt gehen."):
            tp.evaluate(f"() => {{ const c = {F}.sdRing.card, el = [...c.querySelectorAll('.it p, p')].find(x => x.getClientRects().length) || c; {F}.siteMN.add(el, '{tx}') }}"); tp.wait_for_timeout(700)
        sp.evaluate(f"() => {{ const n = {F}.document.querySelector('.gm-card p, .ex p').firstChild; const r = {F}.document.createRange(); r.selectNodeContents(n.parentNode); const g = {F}.getSelection(); g.removeAllRanges(); g.addRange(r) }}"); sp.wait_for_timeout(1200)
        ok(sp.evaluate(f"() => !{F}.document.querySelector('.sxb:not([hidden])')"), "во время звонка выделение остаётся мелком — вопроса нет")
        sp.wait_for_timeout(16000)
        B = "() => JSON.parse(localStorage.getItem('sd_basket') || '[]').map(x => [x.w, x.tr.ru, x.k || ''])"
        ok(not any(x[2] == "les" for x in sp.evaluate(B)), "во время урока слова урока ещё не добавляются"); print("   sd_vl:", sp.evaluate("() => localStorage.sd_vl"), "· у учителя:", tp.evaluate("() => localStorage.sd_vl || 'нет'"))
        tp.evaluate("() => { const b = document.querySelector('[data-a=end]'); b.click() }"); tp.wait_for_timeout(900)
        tp.evaluate("() => { const b = [...document.querySelectorAll('.mt-back [data-a], .mt-card [data-a]')].find(x => /^(end|endyes|yes)$/.test(x.dataset.a)); b && b.click() }")
        v, ms = until(sp, B, lambda v: sum(1 for x in v if x[2] == "les") > 15, 25000); print("   через", ms, "мс:", len(v), [x for x in v if x[2] == "note"])
        ok(ms >= 0, "после конца звонка слова урока — в Корзинке ученика"); w = {x[0] for x in v}
        ok({"der Beitrag", "der Schlüssel"} <= w and any("anrufen" in x for x in w) and any("Arzt" in x for x in w), "слова и выражения из заметок преподавателя — тоже")
        ok(tp.evaluate("() => !JSON.parse(localStorage.getItem('sd_basket') || '[]').length && !JSON.parse(localStorage.getItem('sd_saved') || '[]').length"), "у преподавателя Корзинка не меняется"); ok(not errs, f"без ошибок JS {errs}")
finally:
    pub.kill(); own.kill()
print("проблем:", probs)
