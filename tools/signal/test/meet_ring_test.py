# Sprich Meet 12.12 (HANDOFF §74): будильник в углу видео преподавателя, кнопки под видео, урок в круге — окна на «плечах» круга.
# Стенд — как meet_clock_test.py (нужен `npm i peer@1` в /tmp/ref). Запуск: python3 tools/signal/test/meet_ring_test.py <хранилище>   (ONLY=uk,ru; LES=<страница в рамке>)
import json, os, subprocess, sys, time, urllib.parse
from playwright.sync_api import sync_playwright
HW = sys.argv[1] if len(sys.argv) > 1 else "."; SITE = "http://localhost:8123/homework/"; CODE = "clk12345"; OWN = "127.0.0.1:9001"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIME = {".html": "text/html", ".js": "application/javascript", ".css": "text/css", ".json": "application/json", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg"}
res, KEY, LIVE = [], {}, {}
ROOM = {"c": CODE, "lb": "Тест", "at": 1, "m": 60}
LES = os.environ.get("LES") or "lessons/de29_U12_A1_2026-12-12/part2.html"
def ok(name, v): res.append(("✓" if v else "✗", name)); print(("✓" if v else "✗"), name, flush=True)
def mk(browser, W, H, lang, nick=None):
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
    init = f"localStorage.setItem('wr_ui_l', '{lang}'); localStorage.setItem('sd_meet_pub', '127.0.0.1:9002'); sessionStorage.setItem('sd_meet_page', '{SITE}{LES}');"
    if nick: init += f"localStorage.setItem('sd_acc', JSON.stringify({{nick: '{nick}', tok: 'tok1'}}));"
    ctx.add_init_script(init); return ctx
def page(ctx, errs): pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); return pg
def enter(pg): pg.goto(SITE + "meet.html#" + CODE); pg.wait_for_selector(".mt-big", timeout=15000); pg.click(".mt-big")
def both_live(tp, sp, ms=40000):
    try:
        tp.wait_for_function("window.sdMeet && window.sdMeet.live === true", timeout=ms)
        sp.wait_for_function("window.sdMeet && window.sdMeet.live === true && window.sdMeet.verified === true", timeout=ms); return True
    except Exception: return False
vis = lambda pg, sel: pg.evaluate(f"(()=>{{const e=document.querySelector('{sel}'); if(!e) return false; const c=getComputedStyle(e); const r=e.getBoundingClientRect(); return c.opacity>.5 && r.height>4 && c.visibility!=='hidden'}})()")
def run(br, lang):
    T = f"[{lang}]"; KEY.clear(); te, se = [], []
    tc, sc = mk(br, 1440, 900, lang, nick="teach"), mk(br, 1280, 800, lang)
    tp, sp = page(tc, te), page(sc, se)
    enter(tp); tp.wait_for_timeout(1500); enter(sp); ok(f"{T} связь", both_live(tp, sp))
    tp.wait_for_timeout(5000)
    # будильник: у преподавателя — в своём окне (.mt-me), у ученика — в окне собеседника (.mt-them)
    ok(f"{T} будильник в углу видео преподавателя у преподавателя", tp.locator(".mt-me > .mt-clk").count() == 1)
    ok(f"{T} будильник в углу видео преподавателя у ученика", sp.locator(".mt-them > .mt-clk").count() == 1)
    geo = sp.evaluate("(()=>{const c=document.querySelector('.mt-clk').getBoundingClientRect(), v=document.querySelector('.mt-them').getBoundingClientRect(); return [c.top-v.top, v.right-c.right, c.width, v.width]})()")
    ok(f"{T} будильник — верхний правый угол ({[round(x) for x in geo]})", geo[0] < 12 and geo[1] < 12 and 40 <= geo[2] <= 100)
    d1 = sp.evaluate("document.querySelector('.mt-clk .sec').getAttribute('d')"); sp.wait_for_timeout(4000); d2 = sp.evaluate("document.querySelector('.mt-clk .sec').getAttribute('d')")
    ok(f"{T} сектор оставшегося времени тает", d1 and d2 and d1 != d2)
    ok(f"{T} в начале — не красный", "red" not in tp.evaluate("document.querySelector('.mt-clk').className"))
    tp.evaluate("window.sdMeetClock.set(20 * 60000)"); tp.wait_for_timeout(300)
    hd = tp.evaluate("document.querySelector('.mt-clk .hd').getAttribute('transform')")
    ok(f"{T} прошло 20 мин из 60 — стрелка на 4 часах, пустое место растёт по часовой ({hd})", "rotate(120" in hd)
    tp.locator(".mt-clk").screenshot(path=f"/tmp/mr_clk20_{lang}.png", scale="device")
    sp.locator(".mt-clk").screenshot(path=f"/tmp/mr_clk_{lang}.png", scale="device")
    sp.click(".mt-clk"); sp.wait_for_timeout(300); bt = sp.evaluate("document.querySelector('.mt-clkb').textContent")
    bad = "ыэёъ" if lang == "uk" else "іїєґ"
    ok(f"{T} нажатие — подсказка «осталось/прошло» ({bt})", ("хв" in bt if lang == "uk" else "мин" in bt) and not any(ch in bt.lower() for ch in bad))
    # кнопки спрятаны под видео
    ok(f"{T} кнопки и 📍 спрятаны (преподаватель)", not vis(tp, ".mt-bar") and not vis(tp, ".mt-pg") and not vis(tp, ".mt-tag"))
    ok(f"{T} кнопки спрятаны (ученик)", not vis(sp, ".mt-bar") and not vis(sp, ".mt-tag"))
    # урок в круге: окна на плечах круга, не заходят в круг
    tp.wait_for_timeout(2500)
    for pg, who in ((tp, "преподаватель"), (sp, "ученик")):
        rg = pg.evaluate("(()=>{const w=document.querySelector('#mt-site').contentWindow, r=w.sdRing, p=w.document.querySelector('.page').getBoundingClientRect(); return r && {on:r.on,cx:r.cx,cy:r.cy,R:r.R,Ro:r.Ro,page:[p.left,p.top,p.right,p.bottom]}})()")
        ok(f"{T} [{who}] в рамке урок в круге", bool(rg and rg["on"]))
        if not rg: continue
        a = pg.evaluate("(()=>{const r=document.querySelector('.mt-me').getBoundingClientRect(); return [r.left,r.top,r.right,r.bottom]})()")
        b = pg.evaluate("(()=>{const r=document.querySelector('.mt-them').getBoundingClientRect(); return [r.left,r.top,r.right,r.bottom]})()")
        L, Rr = (a, b) if who == "преподаватель" else (b, a)
        W = pg.evaluate("innerWidth")
        ok(f"{T} [{who}] два окна рядом вверху посередине ({[round(x) for x in L]} | {[round(x) for x in Rr]})", L[2] < Rr[0] and abs(L[1] - Rr[1]) < 2 and L[1] < 20 and abs((L[0] + Rr[2]) / 2 - W / 2) < 4)
        low = max(L[3], Rr[3])
        ok(f"{T} [{who}] окна на верхней части ободка, текст ниже них (низ окон {round(low)}, верх ободка {round(rg['cy'] - rg['Ro'])}, текст {round(rg['page'][1])})", rg["cy"] - rg["Ro"] < 12 and low < rg["page"][1])
    tp.screenshot(path=f"/tmp/mr_t_{lang}.png"); sp.screenshot(path=f"/tmp/mr_s_{lang}.png")
    # щелчок по видео — кнопки появляются, потом прячутся
    tp.click(".mt-them", position={"x": 40, "y": 60}); tp.wait_for_timeout(500)
    ok(f"{T} щелчок по видео — кнопки появились", vis(tp, ".mt-bar"))
    tp.screenshot(path=f"/tmp/mr_t2_{lang}.png"); tp.mouse.move(700, 450)
    tp.wait_for_timeout(9500); ok(f"{T} через 8 с спрятались сами", not vis(tp, ".mt-bar"))
    sp.click(".mt-them", position={"x": 30, "y": 80}); sp.wait_for_timeout(500); ok(f"{T} у ученика тоже по щелчку", vis(sp, ".mt-bar"))
    ok(f"{T} без ошибок JS", not te and not se)
    if te or se: print(te[:3], se[:3])
    tc.close(); sc.close()
pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9001"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
             "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
        for lang in (os.environ.get("ONLY") or "uk,ru").split(","): run(br, lang)
        br.close()
finally:
    own.terminate(); pub.terminate()
bad = sum(1 for r in res if r[0] == "✗"); print(f"\nитого: {len(res) - bad}/{len(res)}")
