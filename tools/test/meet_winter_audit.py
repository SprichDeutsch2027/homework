#!/usr/bin/env python3
import json, os, subprocess, sys, time, urllib.parse, functools
from playwright.sync_api import sync_playwright
print = functools.partial(print, flush=True)
HW = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LES = "lessons/de94_U15_B1_2026-12-25/part1.html"
TW=TH=SW=SH=0
EX=""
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


def until(pg, js, cond, ms):
    t0 = time.time(); v = None
    while time.time() - t0 < ms / 1000:
        v = pg.evaluate(js)
        if cond(v): return v, int((time.time() - t0) * 1000)
        pg.wait_for_timeout(100)
    return v, -1

def start():
    pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    own = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9001"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0); return pub, own
def pair(p, tw=(1440,900), sw=(1366,768), les=LES, errs=None):
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
             "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
    tc, sc = mk(br, *tw, les, nick="teach"), mk(br, *sw, les)
    tp, sp = tc.new_page(), sc.new_page()
    for pg, n in ((tp,"T"),(sp,"S")):
        pg.on("pageerror", lambda e, n=n: errs.append(n+" "+str(e)[:300]))
        pg.goto(SITE + "meet.html#" + CODE); pg.wait_for_selector(".mt-big", timeout=15000); pg.click(".mt-big"); pg.wait_for_timeout(1200)
    tp.wait_for_function("window.sdMeet && window.sdMeet.live === true", timeout=60000)
    sp.wait_for_function("window.sdMeet && window.sdMeet.live === true && window.sdMeet.verified === true", timeout=60000)
    tp.wait_for_timeout(5000)
    return br, tp, sp

"""❄ Зима урока (25.12): настоящий Sprich Meet, преподаватель 1440×900 и ученик 1366×768.
ошибка ученика → иней у обоих одинаковый; другая ошибка в том же пункте прибавляет, верный — тает, солнце ярче; слово с доски — вверху круга с переводом, через минуту на ободке, ободок заснежен;
в 2.0 вопросы — на языке ученика. SHOT=1 — снимки /tmp/winter_*.png. Нужны: /tmp/ref (npm i peer ws), google-chrome.  python3 tools/test/meet_winter_audit.py"""
if __name__ == "__main__":
    a = start(); errs = []; SHOT = os.environ.get("SHOT") == "1"
    ST = f"() => {F}.sdRime.st()"; GO = f"n => {F}.__gm.go({F}.__gm.groups.findIndex(g => g.num === n))"
    PICK = f"i => {{ const o = [...{F}.sdRing.card.querySelectorAll('.ia-opt')].filter(x => x.getClientRects().length); o[i].click(); return o.length }}"
    ADD = f"w => {{ const c = {F}.sdRing.card, el = [...c.querySelectorAll('.it p, p')].find(x => x.getClientRects().length) || c; {F}.siteMN.add(el, w) }}"
    AGE = f"() => {{ Object.keys(localStorage).filter(k => k.startsWith('sd_mn:')).forEach(k => {{ const o = JSON.parse(localStorage.getItem(k) || '{{}}'); if (!o.items) return; o.items.forEach(x => {{ x.at -= 70000; if (x.ed) x.ed -= 70000 }}); localStorage.setItem(k, JSON.stringify(o)) }}) }}"
    RG = f"c => [...{F}.document.querySelectorAll('.smn-rg.' + c)].map(g => g.querySelector('.hf.w').textContent + ' → ' + g.querySelector('.hf.t').textContent + (g.classList.contains('tron') ? ' *' : '') + ' ' + g.style.getPropertyValue('--fs'))"
    try:
        with sync_playwright() as p:
            br, tp, sp = pair(p, errs=errs, les="lessons/de94_U15_B1_2026-12-25/part2.html")
            tp.evaluate(GO, "2.0"); tp.wait_for_timeout(5000)
            q = sp.evaluate(f"() => {F}.sdRing.card.innerText"); ok("Яке слово" in q, "2.0: вопрос на языке ученика")
            for i, n, s in ((0, 1, "первая ошибка"), (2, 2, "другая ошибка в том же пункте"), (0, 2, "та же ошибка ещё раз — не считается"), (1, 1.5, "верный ответ — иней тает")):
                (sp if i != 1 else tp).evaluate(PICK, i); tp.wait_for_timeout(7500); x, y = sp.evaluate(ST), tp.evaluate(ST)
                ok(x["n"] == n == y["n"] and x["u"] == y["u"] and abs(x["in"] - y["in"]) < .03 and x["in"] > 0, f"{s}: ученик {x['n']} · {x['in']}, преподаватель {y['n']} · {y['in']}, солнце {x['u']}")
            for w in ("der Klapptisch", "merkwürdig — дивний"): tp.evaluate(ADD, w)
            tp.wait_for_timeout(6500); v, s_ = tp.evaluate(RG, "in"), sp.evaluate(RG, "in"); ok(len(v) == 2 == len(s_) and any("розкладний стіл *" in x for x in s_), f"слова вверху круга, перевод появился: {s_}")
            if SHOT: tp.screenshot(path="/tmp/winter_t1.png"); sp.screenshot(path="/tmp/winter_s1.png")
            tp.evaluate(AGE); sp.evaluate(AGE); tp.wait_for_timeout(5500); o = sp.evaluate(RG, "out"); st = sp.evaluate(ST); ok(len(o) == 2 and st["w"] == 2 and st["out"] > 0, f"через минуту — на ободке, ободок заснежен: {o} {st}")
            vis, t = until(sp, f"() => [...{F}.document.querySelectorAll('.smn-rg.out.tron')].length", bool, 22000); ok(t >= 0 and vis == 1, f"на ободке перевод вместо слова — по одному (через {t} мс)")
            if SHOT: tp.screenshot(path="/tmp/winter_t2.png"); sp.screenshot(path="/tmp/winter_s2.png")
            ok(not errs, f"ошибок JS нет {errs[:3]}")
    finally:
        for x in a: x.terminate()
    print("ИТОГ: замечаний", probs); sys.exit(1 if probs else 0)
