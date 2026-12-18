#!/usr/bin/env python3
"""Аудит 📖 чтения вслух и правок в пропусках (15.12): ученик и преподаватель видят правки друг друга в пропусках текста (1.3),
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
        tp.evaluate(f"() => {F}.__gm.go({i})"); tp.wait_for_timeout(3500)
        print(f"== {LES} {EX} · учитель {TW}x{TH} · ученик {SW}x{SH}")
        if EX.startswith("3."):          # 💭 говорение: ученик рассказывает — наводящие слова у края круга у обоих
            sp.wait_for_function(f"() => {F}.__rd.st().on", timeout=12000) if True else None
            ok(sp.evaluate(f"() => {F}.__rd.st().on"), "📖 сам включился у ученика в говорении")
            sp.evaluate(f"() => {F}.__say('I think every kid does not need their own room because the children can share', true)"); sp.wait_for_timeout(3500)
            hs = sp.evaluate(f"() => [...{F}.document.querySelectorAll('.sd-gm-frost .fr-h em, .sd-gm-hnbar b')].map(x => x.textContent)")      # без круга (зеркало) — полоской
            ht = tp.evaluate(f"() => [...{F}.document.querySelectorAll('.sd-gm-frost .fr-h em')].map(x => x.textContent)")
            ok(len(hs) >= 3 and hs == ht, f"наводящие слова у ученика {hs} и у учителя {ht}")
            # 15.12 (вечер, 6): у учителя — источник слова (сайт / модель / вместе) и счёт «сказал сам»; у ученика — без пометок
            srcT = tp.evaluate(f"() => [...{F}.document.querySelectorAll('.sd-gm-frost .fr-h')].map(x => [...x.classList].filter(c => c.startsWith('s-')).join(''))")
            srcS = sp.evaluate(f"() => [...{F}.document.querySelectorAll('.sd-gm-frost .fr-h, .sd-gm-hnbar span')].map(x => [...x.classList].filter(c => c.startsWith('s-')).join(''))")
            ok(srcT and all(srcT) and not any(srcS), f"источник слова виден только учителю: учитель {srcT} · ученик {srcS}")
            w0 = ht[0] if ht else "bedroom"
            sp.evaluate(f"() => {F}.__say('and the children can play in the ' + {json.dumps(w0)}, true)"); sp.wait_for_timeout(2500)
            hitT = tp.evaluate(f"() => [...{F}.document.querySelectorAll('.sd-gm-frost .fr-h.hit em')].map(x => x.textContent)")
            hitS = sp.evaluate(f"() => [...{F}.document.querySelectorAll('.sd-gm-frost .fr-h.hit em, .sd-gm-hnbar span.hit b')].map(x => x.textContent)")
            pill = tp.evaluate(f"() => {{ const b = {F}.document.querySelector('.sd-gm-hnst'); return b ? b.textContent : '' }}")
            ok(w0 in hitT and w0 in hitS and "1/" in pill, f"слово «{w0}» ученик сказал сам — отмечено у обоих: {hitT} / {hitS}; счёт: {pill!r}")
            tv = tp.evaluate(f"() => !!{F}.__rd.hn().tv")
            ok(tv, "у учителя слушается и его речь (в говорении, пока у ученика 📖)")
            tp.evaluate(f"() => {F}.__say('what can you see from your window', true)"); tp.wait_for_timeout(2500)
            ts = tp.evaluate(f"() => {F}.__rd.hn().tsaid.join(' ')")
            ok("window" in ts, f"речь учителя учтена в подсказках: {ts!r}")
            if SHOT: tp.screenshot(path="/tmp/hn_t.png"); sp.screenshot(path="/tmp/hn_s.png")
            if errs: ok(False, "JS: " + "; ".join(errs[:3]))
            tc.close(); sc.close(); br.close(); raise SystemExit
        # подсказка в ячейке, номеров не видно
        for nm, pg in (("учитель", tp), ("ученик", sp)):
            r = pg.evaluate(f"""() => {{ const d = {F}.document, c = d.querySelector('.gm-card'); const vis = e => e.getClientRects().length;
              return {{ ph: [...c.querySelectorAll('.gap[data-ph]')].length, sn: [...c.querySelectorAll('.sn')].filter(vis).length, hint: [...c.querySelectorAll('.hint')].filter(vis).filter(h => /[а-яіїє]/i.test(h.textContent)).length,
                before: d.defaultView.getComputedStyle(c.querySelector('.gap[data-ph]'), '::before').content }} }}""")
            ok(r["ph"] > 0 and r["sn"] == 0 and r["hint"] == 0 and r["before"] not in ("none", ""), f"{nm}: подсказки в ячейках {r}")
        # правки в пропусках — в обе стороны (у получателя курсор в том же пропуске)
        def typein(pg, k, s, clear=True):
            pg.evaluate(f"() => {{ const g = [...{F}.document.querySelectorAll('.gm-card .gap.ia-w')][{k}]; g.focus(); const r = {F}.document.createRange(); r.selectNodeContents(g); const s = {F}.getSelection(); s.removeAllRanges(); s.addRange(r) }}")
            if clear: pg.keyboard.press("Backspace")
            pg.keyboard.type(s, delay=60)
        typein(tp, 0, "apartmant"); tp.wait_for_timeout(2500)
        ok(gaps(sp)[0] == "apartmant", f"правка учителя видна ученику: {gaps(sp)[:2]}")
        sp.evaluate(f"() => [...{F}.document.querySelectorAll('.gm-card .gap.ia-w')][0].focus()"); tp.wait_for_timeout(300)
        typein(tp, 0, "apartment"); tp.wait_for_timeout(2600)
        ok(gaps(sp)[0] == "apartment", f"правка учителя видна ученику с курсором в том же пропуске: {gaps(sp)[:2]}")
        typein(sp, 1, "living rom"); sp.wait_for_timeout(2500)
        ok(gaps(tp)[1] == "living rom", f"правка ученика видна учителю: {gaps(tp)[:2]}")
        typein(sp, 1, "living room"); sp.evaluate(f"() => {F}.document.activeElement.blur()"); sp.wait_for_timeout(2500)
        ok(gaps(tp)[1] == "living room", f"исправление ученика видно учителю: {gaps(tp)[:2]}")
        # 18.12 (решение преподавателя): 📖 по умолчанию ВЫКЛЮЧЕН у ученика; учитель включает, выключает и включает снова
        tp.wait_for_timeout(4000)
        ok(not sp.evaluate(f"() => {F}.__rd.st().on"), "📖 сам НЕ включился у ученика (по умолчанию выключен)")
        tp.evaluate(f"() => {{ const b = [...{F}.document.querySelectorAll('.sd-gm-rb')].find(x => x.textContent === '📖'); b.click() }}"); tp.wait_for_timeout(1500)
        ok(sp.evaluate(f"() => {F}.__rd.st().on"), "📖 учителя включил слушание у ученика")
        tp.evaluate(f"() => {{ const b = [...{F}.document.querySelectorAll('.sd-gm-rb')].find(x => x.textContent === '📖'); b.click() }}"); tp.wait_for_timeout(4500)
        ok(not sp.evaluate(f"() => {F}.__rd.st().on"), "📖 учителя выключил у ученика (и само больше не включается)")
        tp.evaluate(f"() => {{ const b = [...{F}.document.querySelectorAll('.sd-gm-rb')].find(x => x.textContent === '📖'); b.click() }}"); tp.wait_for_timeout(1500)
        on = sp.evaluate(f"() => {F}.__rd.st().on")
        ok(on, "📖 учителя снова включил слушание у ученика")
        ok(tp.evaluate(f"() => {F}.document.documentElement.classList.contains('gm-rd')"), "у учителя — «изморозь» (идёт слушание)")
        sp.evaluate(f"() => {F}.__say('Jessica is in her new apartment she is showing it to Grandma Rose on the phone this is the living room Jessica says there is a big window', true)")
        sp.wait_for_timeout(3500)
        ok(gaps(sp)[2] == "window" and gaps(tp)[2] == "window", f"сказанное «window» встало в пропуск у обоих: ученик {gaps(sp)[:3]} · учитель {gaps(tp)[:3]}")
        # 16.12 (просьба преподавателя): прочитанное не подсвечивается; что 📖 слушает — мерцание изморози
        hl = tp.evaluate(f"() => {{ const H = {F}.CSS.highlights.get('sd-rd'); return H ? [...H].map(r => r.toString()) : [] }}")
        an = tp.evaluate(f"() => {{ const c = {F}.document.querySelector('.sd-gm-frost.on .fr-c'); return c ? getComputedStyle(c).animationName : '' }}")
        ok(not hl and "frGlim" in an, f"место чтения не подсвечено ({hl}), изморозь мерцает ({an})")
        if SHOT: tp.screenshot(path="/tmp/rd_t.png"); sp.screenshot(path="/tmp/rd_s.png")
        sp.evaluate(f"() => {F}.__say('Nice what is that Grandma Rose asks that is the bathroom', true)"); sp.wait_for_timeout(2500)
        ok(gaps(tp)[3] == "", f"неверное слово (bathroom вместо kitchen) не вписано: {gaps(tp)[:4]}")
        # 15.12 (вечер, 5): черновое слово вписывается, только когда устоялось; поправки 📖 от Sprich-Kern; что расслышал 📖 — в дневник у учителя
        tp.evaluate("() => { window.__rdl = []; window.sdHear.rdLog = o => window.__rdl.push(o); window.sdHear.rdMap = async () => [['kitten', 'kitchen']] }")
        tp.evaluate(f"() => {F}.__rd.mapSend()"); tp.wait_for_timeout(1500)
        ok(sp.evaluate(f"() => {F}.__rd.st().map.length") == 1, "поправки 📖 от учителя дошли до ученика")
        sp.evaluate(f"() => {F}.__say('nice whats that Grandma Rose asks thats the kitten', false)"); sp.wait_for_timeout(1200)
        g1 = gaps(sp)[3]
        sp.evaluate(f"() => {F}.__say('nice whats that Grandma Rose asks thats the kitten its', false)"); sp.wait_for_timeout(2500)
        ok(g1 == "" and gaps(sp)[3] == "kitchen" and gaps(tp)[3] == "kitchen", f"черновое «kitten» (поправка → kitchen) вписано только со второго раза: {g1!r} → {gaps(sp)[3]!r} / у учителя {gaps(tp)[3]!r}")
        sp.evaluate(f"() => {F}.__say('nice whats that Grandma Rose asks thats the kitten its small but I like it and the bedroom', true)"); sp.wait_for_timeout(1500)
        rl = tp.evaluate("() => window.__rdl")
        ok(any("bedroom" in o.get("text", "") for o in rl), f"законченная фраза 📖 ушла в дневник учителя: {[o.get('text') for o in rl][-2:]}")
        tp.evaluate(f"() => {{ const b = [...{F}.document.querySelectorAll('.sd-gm-rb')].find(x => x.textContent === '📖'); b.click() }}"); tp.wait_for_timeout(2000)
        ok(not sp.evaluate(f"() => {F}.__rd.st().on") and not tp.evaluate(f"() => {F}.document.documentElement.classList.contains('gm-rd')"), "второе нажатие 📖 — слушание выключено у обоих")
        # 16.12: 📖 выключен, у учителя идёт 🧠 — у ученика «тень»: браузер тихо слушает (для обучения 📖), ничего не вписывает и не показывает
        tp.evaluate(f"() => {F}.document.dispatchEvent(new CustomEvent('gm:send', {{ detail: {{ rd: {{ sh: 1 }} }} }}))"); sp.wait_for_timeout(4500)
        stS = sp.evaluate(f"() => ({{ on: {F}.__rd.st().on, sh: {F}.__rd.st().shadow }})")
        g0 = gaps(sp)[:5]; n0 = len(tp.evaluate("() => window.__rdl || []"))
        sp.evaluate(f"() => {F}.__say('nice whats that Grandma Rose asks thats the bathroom', true)"); sp.wait_for_timeout(2500)
        rl = tp.evaluate("() => window.__rdl || []")
        # 18.12 (решение преподавателя): «тени» больше нет — при выключенном 📖 браузер ученика не слушает
        ok(not stS["on"] and not stS["sh"] and gaps(sp)[:5] == g0 and not tp.evaluate(f"() => {F}.document.documentElement.classList.contains('gm-rd')"),
           f"«тень» 📖 выключена: не слушает {stS}, ничего не вписано ({gaps(sp)[:5]}), у учителя изморози нет")
        if errs: bad("JS: " + "; ".join(errs[:3]))
        tc.close(); sc.close(); br.close()
except SystemExit: pass
finally:
    own.terminate(); pub.terminate()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
