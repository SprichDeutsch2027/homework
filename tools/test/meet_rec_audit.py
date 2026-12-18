#!/usr/bin/env python3
"""Аудит «слух» v20 + hear.js v10 + box.js v2 (18.12, решение преподавателя — урок подтормаживал): на уроке Mac только ЗАПИСЫВАЕТ.
У ученика и преподавателя подставной микрофон (wav с «фразами» и паузами). Проверяется: фразы ученика (hear.js, нарезка в AudioWorklet) и речь
преподавателя (box.js) доходят до «слуха» (hear.py на 127.0.0.1:9010, папка KB — /tmp/kb, kern.json с origins localhost:8123); Whisper не загружается;
звук — wav (сжатие ночью); на уроке ничего не вписывается; в ⚙ строка «слух записывает…»; ошибок JS нет.
Запуск: python3 tools/test/meet_rec_audit.py [репо] [страница] [учитель WxH] [ученик WxH] [упражнение] [wav]. Нужны: `npm i peer@1` в /tmp/ref, node, playwright, google-chrome."""
import json, os, subprocess, sys, time, urllib.parse, functools
from playwright.sync_api import sync_playwright
print = functools.partial(print, flush=True)
HW = sys.argv[1] if len(sys.argv) > 1 else "."
LES = sys.argv[2] if len(sys.argv) > 2 else "lessons/en11_U7_A1_2026-12-15/part2.html"
TW, TH = map(int, (sys.argv[3] if len(sys.argv) > 3 else "1440x900").split("x")); SW, SH = map(int, (sys.argv[4] if len(sys.argv) > 4 else "820x1180").split("x"))
EX = sys.argv[5] if len(sys.argv) > 5 else "2.5"
WAV = sys.argv[6] if len(sys.argv) > 6 else "/tmp/piper/mic1.wav"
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
    if nick: init += "localStorage.setItem('sd_hear_Тест', '1');"
    ctx.add_init_script(init); return ctx
W_ = "document.querySelector('#mt-site').contentWindow"


F = "document.querySelector('#mt-site').contentWindow"
KB = os.environ.get("KB", "/tmp/kb")
probs = 0
def ok(c, s):
    print(("✓ " if c else "✗ ") + s)
    if not c:
        global probs; probs += 1
import urllib.request
def health(): return json.loads(urllib.request.urlopen("http://127.0.0.1:9010/health", timeout=3).read())
try: h0 = health()
except Exception: print("слух не запущен на 127.0.0.1:9010"); sys.exit(2)
ok(h0.get("mode") == "rec" and h0.get("v", 0) >= 20, f"«слух» v{h0.get('v')} в режиме записи: {h0.get('mode')}")
def nlines(f): return sum(1 for _ in open(f, encoding="utf-8")) if os.path.isfile(f) else 0
DAY0 = time.strftime("%Y-%m-%d"); N0 = {x: nlines(os.path.join(KB, "data", DAY0, "Тест." + x)) for x in ("pend", "tch")}
CL0 = set(os.listdir(os.path.join(KB, "clips", DAY0))) if os.path.isdir(os.path.join(KB, "clips", DAY0)) else set()
AU0 = set(os.listdir(os.path.join(KB, "audio", DAY0))) if os.path.isdir(os.path.join(KB, "audio", DAY0)) else set()
pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9001"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--use-file-for-fake-audio-capture=" + WAV,
             "--autoplay-policy=no-user-gesture-required", "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
        errs = []
        tc, sc = mk(br, TW, TH, LES, nick="teach"), mk(br, SW, SH, LES)
        tp, sp = tc.new_page(), sc.new_page(); tp.on("pageerror", lambda e: errs.append("T " + str(e)[:150])); sp.on("pageerror", lambda e: errs.append("S " + str(e)[:150]))
        for pg in (tp, sp):
            pg.goto(SITE + "meet.html#" + CODE); pg.wait_for_selector(".mt-big", timeout=15000); pg.click(".mt-big"); pg.wait_for_timeout(1200)
        tp.wait_for_function("window.sdMeet && window.sdMeet.live === true", timeout=40000)
        sp.wait_for_function("window.sdMeet && window.sdMeet.live === true && window.sdMeet.verified === true", timeout=40000)
        tp.wait_for_timeout(2000)
        i = tp.evaluate(f"() => {F}.__gm.groups.findIndex(g => g.num === {json.dumps(EX)})")
        tp.evaluate(f"() => {F}.__gm.go({i})")
        ok(tp.evaluate("() => !!document.querySelector('.mt-rem .mt-kern')") and not sp.evaluate("() => !!document.querySelector('.mt-kern')"), "значок 🧠 — только у преподавателя")
        tp.wait_for_timeout(22000)
        st = tp.evaluate("() => { const h = window.sdHear.st(); return {rec: h.rec, run: h.run, sent: h.sent, busy: h.busy, mode: h.health && h.health.mode} }")
        bx = tp.evaluate("() => { const b = window.sdBox.st(); return {run: b.run, ok: b.ok} }")
        h1 = health(); day = time.strftime("%Y-%m-%d")
        ok(st["rec"] and not st["run"] and st["sent"] >= 2, f"фразы ученика ушли «слуху» (нарезка в звуковом потоке): {st}")
        pend = os.path.join(KB, "data", day, "Тест.pend")
        P = [json.loads(l) for l in open(pend, encoding="utf-8")][N0["pend"]:] if os.path.isfile(pend) else []
        ok(len(P) >= 2 and all(p.get("ctx", {}).get("ex") for p in P), f"в .pend записано {len(P)} фраз с упражнением: {[(p['dur'], p['ctx'].get('ex')) for p in P[:4]]}")
        durs = [p["dur"] for p in P]
        ok(all(0.9 <= d <= 3.5 for d in durs), f"длина фраз ≈ «сказанному» (1,4 с + паузы): {durs[:6]}")
        clips = sorted(set(os.listdir(os.path.join(KB, "clips", day))) - CL0) if os.path.isdir(os.path.join(KB, "clips", day)) else []
        ok(clips and all(c.endswith(".wav") for c in clips), f"клипы — wav (сжатие ночью): {len(clips)}")
        ok(not h1.get("loaded"), "модель распознавания не загружена")
        ok(h1["today"]["n"] >= 2 and h1["today"]["pend"] >= 2, f"/health today: {h1['today']}")
        tch = os.path.join(KB, "data", day, "Тест.tch")
        T = [json.loads(l) for l in open(tch, encoding="utf-8")][N0["tch"]:] if os.path.isfile(tch) else []
        ok(bx["run"] and len(T) >= 2, f"речь преподавателя (box.js, звуковой поток) — кусков {len(T)}: {[t['dur'] for t in T[:4]]}")
        aud = sorted(set(os.listdir(os.path.join(KB, "audio", day))) - AU0) if os.path.isdir(os.path.join(KB, "audio", day)) else []
        ok(aud and all(a.endswith(".wav") for a in aud), f"речь преподавателя — wav: {len(aud)}")
        hv = tp.evaluate(f"() => {F}.document.querySelectorAll('.sd-gm-hv').length")
        ok(hv == 0, "на уроке ничего не вписывается и не отмечается ✓🎤")
        tp.evaluate("() => { const d = document.createElement('div'); d.innerHTML = window.sdHear.panel(); document.body.appendChild(d); window.sdHear.status() }"); tp.wait_for_timeout(1200)
        kst = tp.evaluate("() => (document.querySelector('[data-kst]') || {}).textContent || ''")
        ok("записывает" in kst, f"строка в ⚙: {kst[:140]!r}")
        if SHOT: tp.screenshot(path="/tmp/rec_t.png")
        if errs: ok(False, "JS: " + "; ".join(errs[:3]))
        tc.close(); sc.close(); br.close()
finally:
    own.terminate(); pub.terminate()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
