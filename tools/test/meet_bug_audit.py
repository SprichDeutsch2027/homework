#!/usr/bin/env python3
"""Аудит 🐞 сбоев на уроке у обеих сторон (17.12.2026, просьба преподавателя): ошибка скрипта и незагрузившаяся картинка в рамке урока
у ученика и у преподавателя, ошибка самого видеоурока — всё попадает в журнал урока преподавателя (ev "bug", side s/t); переход ученика на
другую страницу — ev "spg". «Слух» подставной (свой мини-сервер на 127.0.0.1:9010 пишет /journal в KB/data/<день>/<ученик>.jrnl).
Запуск: python3 tools/test/meet_bug_audit.py [репо] [страница] [учитель WxH] [ученик WxH]
Нужны: `npm i peer@1` в /tmp/ref, node, playwright, /usr/bin/google-chrome."""
import json, os, subprocess, sys, time, urllib.parse, functools
from playwright.sync_api import sync_playwright
print = functools.partial(print, flush=True)
HW = sys.argv[1] if len(sys.argv) > 1 else "."
LES = sys.argv[2] if len(sys.argv) > 2 else "lessons/de95_U13_A2_2026-12-17/part2.html"
TW, TH = map(int, (sys.argv[3] if len(sys.argv) > 3 else "1440x900").split("x")); SW, SH = map(int, (sys.argv[4] if len(sys.argv) > 4 else "820x1180").split("x"))
EX = sys.argv[5] if len(sys.argv) > 5 else "2.5"
WAV = ""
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
    if nick: init += "localStorage.setItem('sd_box_min', '0.1');"
    ctx.add_init_script(init); return ctx
W_ = "document.querySelector('#mt-site').contentWindow"


F = "document.querySelector('#mt-site').contentWindow"
probs = 0
def ok(c, s):
    print(("✓ " if c else "✗ ") + s)
    if not c:
        global probs; probs += 1
import urllib.request, threading, http.server, tempfile
KB = os.environ.get("KB") or tempfile.mkdtemp(prefix="kb_bug_"); day = time.strftime("%Y-%m-%d")
class Fake(http.server.BaseHTTPRequestHandler):            # подставной «слух»: /health и /journal, остальное — пустой ответ
    def log_message(self, *a): pass
    def _send(self, o):
        b = json.dumps(o).encode(); self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_OPTIONS(self):
        self.send_response(204); [self.send_header(k, v) for k, v in (("Access-Control-Allow-Origin", "*"), ("Access-Control-Allow-Headers", "*"), ("Access-Control-Allow-Methods", "GET,POST"), ("Access-Control-Allow-Private-Network", "true"))]; self.end_headers()
    def do_GET(self): self._send({"ok": True, "box": {"ev": 0, "tapes": 0}})
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); d = self.rfile.read(n)
        if self.path.startswith("/journal"):
            o = json.loads(d or b"{}"); dd = os.path.join(KB, "data", day); os.makedirs(dd, exist_ok=True)
            with open(os.path.join(dd, "Тест.jrnl"), "a", encoding="utf-8") as f:
                for e in o.get("ev") or []: f.write(json.dumps(dict({"stu": o.get("stu"), "sess": o.get("sess")}, **e), ensure_ascii=False) + "\n")
        self._send({"ok": True})
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 9010), Fake); threading.Thread(target=srv.serve_forever, daemon=True).start()
def jrnl():
    try: return [json.loads(l) for l in open(os.path.join(KB, "data", day, "Тест.jrnl"), encoding="utf-8")]
    except OSError: return []
pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9001"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
             "--autoplay-policy=no-user-gesture-required", "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
        errs = []
        tc, sc = mk(br, TW, TH, LES, nick="teach"), mk(br, SW, SH, LES)
        tp, sp = tc.new_page(), sc.new_page(); tp.on("pageerror", lambda e: errs.append("T " + str(e)[:150])); sp.on("pageerror", lambda e: errs.append("S " + str(e)[:150]))
        for pg in (tp, sp):
            pg.goto(SITE + "meet.html#" + CODE); pg.wait_for_selector(".mt-big", timeout=15000); pg.click(".mt-big"); pg.wait_for_timeout(1200)
        tp.wait_for_function("window.sdMeet && window.sdMeet.live === true", timeout=40000)
        sp.wait_for_function("window.sdMeet && window.sdMeet.live === true && window.sdMeet.verified === true", timeout=40000)
        tp.wait_for_timeout(4000)
        ok(tp.evaluate("() => !!(window.sdBox && window.sdBox.on())"), "ящик пишет у преподавателя (подставной «слух»)")
        ok(sp.evaluate(f"() => typeof window.sdMeetBug === 'function' && !!{F}.__gm"), "у ученика есть sdMeetBug и урок в рамке")
        # намеренные сбои: у ученика — ошибка скрипта и картинка 404 в рамке урока, ошибка видеоурока; у преподавателя — ошибка в рамке
        sp.evaluate(f"() => {{ {F}.eval(\"setTimeout(() => {{ throw new Error('bugtest-s') }}, 0); const i = document.createElement('img'); i.src = 'img/nope_bugtest.png'; document.body.appendChild(i)\") }}")
        sp.evaluate("() => setTimeout(() => { throw new Error('bugtest-meet-s') }, 0)")
        tp.evaluate(f"() => {{ {F}.eval(\"setTimeout(() => {{ throw new Error('bugtest-t') }}, 0)\") }}")
        tp.wait_for_timeout(16000)                              # 17.12: журнал (box.js) копит события и пишет через 4 с тишины — 7 с не хватало
        print("   рамка ученика:", sp.evaluate(f"() => {{ const b = {F}.__gmBug; return b ? [b.n, b.last, [...b.seen]] : 'нет __gmBug' }}"))
        J = jrnl(); B = [e for e in J if e.get("ev") == "bug"]
        print("   bug:", [(e.get("side"), e.get("k"), e.get("m"), e.get("page"), e.get("ex")) for e in B])
        ok(any(e.get("side") == "s" and e.get("k") == "js" and "bugtest-s" in (e.get("m") or "") and e.get("page") != "meet" and e.get("ex") for e in B), "ошибка скрипта у ученика (рамка урока, с номером упражнения) — в журнале преподавателя")
        ok(any(e.get("side") == "s" and e.get("k") == "load" and "nope_bugtest" in (e.get("src") or "") for e in B), "незагрузившаяся картинка у ученика — в журнале")
        ok(any(e.get("side") == "s" and e.get("page") == "meet" and "bugtest-meet-s" in (e.get("m") or "") for e in B), "ошибка видеоурока у ученика — в журнале")
        ok(any(e.get("side") == "t" and "bugtest-t" in (e.get("m") or "") and e.get("ex") for e in B), "ошибка у преподавателя (с номером упражнения) — в журнале")
        # переход ученика на другую страницу → spg
        other = LES.replace("part2", "part1") if "part2" in LES else LES.replace("part1", "part2")
        sp.evaluate(f"() => {{ document.querySelector('#mt-site').src = {json.dumps(SITE + other)} }}"); sp.wait_for_timeout(6000)
        J = jrnl(); ok(any(e.get("ev") == "spg" and other.split("/")[-1] in (e.get("u") or "") for e in J), f"переход ученика на {other.split('/')[-1]} — в журнале (spg)")
        # 17.12: таблицы-подсказки среднего ободка — открыли таблицу (tipopen), пробел «нет таблички» (tipgap) — в журнале урока
        tp.evaluate(f"() => {{ const w = {F}; w.location.href = {json.dumps(SITE + LES)} }}"); tp.wait_for_timeout(6000)
        nb = tp.evaluate(f"() => {F}.document.querySelectorAll('.sd-tp-b').length")
        tp.evaluate(f"() => {{ const b = {F}.document.querySelector('.sd-tp-b'); b && b.click() }}"); tp.wait_for_timeout(600)
        tp.evaluate(f"() => {{ const K = {F}.sdKernHint; K && K._.report({{ tl: 'de', why: 'no-table', g: ['bugtest_gram'], u: 'xx', k: 'yy', s: 'yy', num: '2.1', item: 1, les: 'test', d: [['xx', 'yy']] }}) }}")
        tp.wait_for_timeout(6000)
        J = jrnl()
        ok(nb > 0 and any(e.get("ev") == "tipopen" and e.get("id") for e in J), f"открытая таблица среднего ободка — в журнале (значков {nb})")
        ok(any(e.get("ev") == "tipgap" and "bugtest_gram" in (e.get("g") or []) for e in J), "пробел «нет таблички» — в журнале (tipgap)")
        real = [e for e in errs if "bugtest" not in e]
        ok(not real, "других ошибок JS нет" + ("" if not real else ": " + "; ".join(real[:3])))
        tc.close(); sc.close(); br.close()
finally:
    own.terminate(); pub.terminate(); srv.shutdown()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
