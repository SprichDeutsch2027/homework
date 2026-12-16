#!/usr/bin/env python3
"""Аудит 📼 «чёрного ящика» урока (16.12): журнал урока у преподавателя (что на экране, ответ ученика в пропуске, 👍), речь преподавателя кусками, «Итог урока» после звонка —
всё в «слухе» (hear.py на 127.0.0.1:9010, его папка — KB, по умолчанию /tmp/kb). Запуск: python3 tools/test/meet_box_audit.py [репо] [страница] [учитель WxH] [ученик WxH] [-] [wav]
Старое описание: Аудит 🧠 Sprich-Kern · Слух (15.12): у ученика подставной микрофон говорит ответ (wav), у преподавателя включён «слух» (hear.py на 127.0.0.1:9010 —
запустить заранее), ответ сам встаёт (кирпичики 2.5), у обоих — «верно», в дневнике «слуха» — оценка ok. Запуск: … [wav] [упражнение]
Старое описание: аудит 📖 чтения вслух и правок в пропусках (15.12): ученик и преподаватель видят правки друг друга в пропусках текста (1.3),
преподаватель нажимает 📖 — у ученика включается слушание (подставной распознаватель), сказанное верное слово само встаёт в пропуск у обоих,
у преподавателя — место чтения (подсветка) и «изморозь» круга. Номера пропусков спрятаны, подсказка — в ячейке.
Старое описание: аудит «ученик отвечает — преподаватель видит» в видеоуроке (Sprich Meet), 15.12 (по просьбе преподавателя):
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
    if nick: init += "localStorage.setItem('sd_box_min', '0.1');"
    ctx.add_init_script(init); return ctx
W_ = "document.querySelector('#mt-site').contentWindow"


F = "document.querySelector('#mt-site').contentWindow"
probs = 0
def ok(c, s):
    print(("✓ " if c else "✗ ") + s)
    if not c:
        global probs; probs += 1
import urllib.request
try: h = json.loads(urllib.request.urlopen("http://127.0.0.1:9010/health", timeout=3).read())
except Exception: print("слух не запущен на 127.0.0.1:9010"); sys.exit(2)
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
        tp.wait_for_timeout(3000)
        KB = os.environ.get("KB", "/tmp/kb"); day = time.strftime("%Y-%m-%d")
        def jrnl():
            try: return [json.loads(l) for l in open(os.path.join(KB, "data", day, "Тест.jrnl"), encoding="utf-8")]
            except OSError: return []
        i = tp.evaluate(f"() => {F}.__gm.groups.findIndex(g => g.kind === 'ex' && g.el.querySelector('.gap.ia-w'))")
        tp.evaluate(f"() => {F}.__gm.go({i})"); tp.wait_for_timeout(2500)
        exn = tp.evaluate(f"() => {F}.__gm.groups[{i}].num")
        print(f"== {LES} упр. {exn}")
        ok(tp.evaluate("() => window.sdBox && window.sdBox.on()") and not sp.evaluate("() => !!(window.sdBox && window.sdBox.on())"), "ящик пишет только у преподавателя")
        tp.wait_for_timeout(5000)
        J = jrnl(); ok(any(e.get("ev") == "start" for e in J) and any(e.get("ev") == "view" and e.get("ex") == exn for e in J), f"журнал: начало урока и упражнение {exn} на экране ({len(J)} событий)")
        sp.evaluate(f"""() => {{ const d = {F}.document, gm = {F}.__gm, g = gm.groups.find(x => x.num === {json.dumps(exn)}); const gap = [...g.el.querySelectorAll('.gap.ia-w')].find(x => x.getClientRects().length);
          gap.focus(); gap.textContent = 'xyzzy'; gap.dispatchEvent(new InputEvent('input', {{bubbles: true}})); gap.blur() }}""")
        tp.wait_for_timeout(7000)
        J = jrnl(); A = [e for e in J if e.get("ev") == "ans"]
        ok(any("xyzzy" in (e.get("a") or "") and e.get("by") == "s" for e in A), f"ответ ученика в журнале (кто — ученик): {[(e.get('a'), e.get('st'), e.get('by'), e.get('key')) for e in A][-2:]}")
        tp.evaluate(f"() => {{ const b = [...{F}.document.querySelectorAll('button')].find(b => (b.title || '').startsWith('Оценить')); b && b.click() }}"); tp.wait_for_timeout(500)
        tp.evaluate(f"() => {{ const b = {F}.document.querySelector('.sd-gm-rate button[data-v=\"1\"]'); b && b.click() }}"); tp.wait_for_timeout(5500)
        J = jrnl(); ok(any(e.get("ev") == "rate" and e.get("v") == 1 and e.get("ex") == exn for e in J), "👍 упражнению — в журнале")
        h = json.loads(urllib.request.urlopen("http://127.0.0.1:9010/health", timeout=5).read()).get("box", {})
        ok(h.get("tapes", 0) >= 1, f"речь преподавателя — кусками в «слухе»: {h}")
        ok(tp.evaluate("() => !!document.querySelector('.mt-me .mt-box')") and not sp.evaluate("() => !!document.querySelector('.mt-box')"), "📼 в своём окне — только у преподавателя")
        if SHOT: tp.screenshot(path="/tmp/box_t.png")
        tp.evaluate("() => document.querySelector('button[data-a=\"end\"]').click()"); tp.wait_for_timeout(3500)
        ok(tp.evaluate("() => !!document.querySelector('.mt-debrief')") and not sp.evaluate("() => !!document.querySelector('.mt-debrief')"), "после звонка у преподавателя — «Итог урока»")
        if SHOT: tp.screenshot(path="/tmp/box_end.png")
        n0 = h.get("tapes", 0); tp.click(".mt-db-rec"); tp.wait_for_timeout(4000); tp.click(".mt-db-rec"); tp.wait_for_timeout(2500)
        st = tp.evaluate("() => (document.querySelector('.mt-db-st') || {}).textContent || ''")
        T = [json.loads(l) for l in open(os.path.join(KB, "data", day, "Тест.tch"), encoding="utf-8")] if os.path.isfile(os.path.join(KB, "data", day, "Тест.tch")) else []
        ok("сохран" in st and any(x.get("kind") == "debrief" for x in T), f"итог урока записан: «{st}», кусков речи {sum(x.get('kind') == 'speech' for x in T)}, итогов {sum(x.get('kind') == 'debrief' for x in T)}")
        J = jrnl(); ok(any(e.get("ev") == "end" for e in J), "журнал: конец урока")
        if errs: ok(False, "JS: " + "; ".join(errs[:3]))
        tc.close(); sc.close(); br.close()
finally:
    own.terminate(); pub.terminate()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
