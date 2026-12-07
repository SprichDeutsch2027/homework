# ⏱ Часы урока мелом в Sprich Meet (07.12): преподаватель (ноутбук) и ученик (телефон), два контекста Chrome с фейковой камерой.
# Стенд — как meet_signal_test.py: сайт через page.route, имитация Code.gs (комната с длительностью m), свой сервер server.js на 127.0.0.1:9001.
# Нужен `npm i peer@1` в /tmp/ref (общий сервер на 9002). Запуск: python3 tools/signal/test/meet_clock_test.py <хранилище>  (SHOT=1 — снимки /tmp/clk_*.png)
import json, os, subprocess, sys, time, urllib.parse
from playwright.sync_api import sync_playwright

HW = sys.argv[1]
SITE = "http://localhost:8123/homework/"
CODE = "clk12345"
OWN = "127.0.0.1:9001"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIME = {".html": "text/html", ".js": "application/javascript", ".css": "text/css", ".json": "application/json", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp"}
SHOT = os.environ.get("SHOT")
res, KEY, LIVE = [], {}, {}
ROOM = {"c": CODE, "lb": "Тест", "at": 1, "m": 60}
def ok(name, v): res.append(("✓" if v else "✗", name)); print(("✓" if v else "✗"), name, flush=True)

def mk(browser, mobile, lang, nick=None):
    ctx = browser.new_context(viewport={"width": 390, "height": 844} if mobile else {"width": 1280, "height": 800}, permissions=["camera", "microphone"])
    def site(route):
        u = urllib.parse.urlparse(route.request.url); f = os.path.join(HW, u.path[len("/homework/"):] or "index.html")
        if os.path.isfile(f): route.fulfill(path=f, content_type=MIME.get(os.path.splitext(f)[1], "application/octet-stream"))
        else: route.fulfill(status=404, body="nf")
    def gs(route):
        r = route.request; q = urllib.parse.parse_qs(urllib.parse.urlparse(r.url).query)
        if r.method == "POST":
            d = json.loads(r.post_data or "{}")
            if d.get("type") == "meet" and d.get("act") == "live": LIVE[d.get("code")] = not d.get("off"); body = {"ok": True, "ice": None}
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
    ctx.route("http://localhost:8123/**", site)
    ctx.route("https://script.google.com/**", gs)
    ctx.route(lambda u: not u.startswith("http://localhost:8123") and not u.startswith("https://script.google.com") and "127.0.0.1" not in u, lambda r: r.abort())
    init = f"localStorage.setItem('wr_ui_l', '{lang}'); localStorage.setItem('sd_meet_pub', '127.0.0.1:9002');"
    if nick: init += f"localStorage.setItem('sd_acc', JSON.stringify({{nick: '{nick}', tok: 'tok1'}}));"
    ctx.add_init_script(init)
    return ctx

def page(ctx, errs):
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); return pg

def enter(pg):
    pg.goto(SITE + "meet.html#" + CODE); pg.wait_for_selector(".mt-big", timeout=15000); pg.click(".mt-big")

def both_live(tp, sp, ms=40000):
    try:
        tp.wait_for_function("window.sdMeet && window.sdMeet.live === true", timeout=ms)
        sp.wait_for_function("window.sdMeet && window.sdMeet.live === true && window.sdMeet.verified === true", timeout=ms); return True
    except Exception: return False

clk = lambda pg: pg.evaluate("window.sdMeetClock.get()")
sec = lambda pg: (clk(pg) or {}).get("ms", 0) / 1000
cls = lambda pg: pg.evaluate("(document.querySelector('.mt-clk') || {}).className || ''")
digits = lambda pg: pg.evaluate("""(() => { const D = ["abcdef","bc","abdeg","abcdg","bcfg","acdfg","acdefg","abc","abcdefg","abcdfg"];
  return [...document.querySelectorAll('.mt-clk .dg')].map(g => { const on = [...g.querySelectorAll('.sg.on')].map(s => s.dataset.s).sort().join('');
    const i = D.findIndex(x => [...x].sort().join('') === on); return i < 0 ? '?' : String(i) }).join('') })()""")

def run(browser, lang):
    T = f"[{lang}]"; print("—", T, flush=True); KEY.clear(); LIVE.clear()
    te, se = [], []
    tc, sc = mk(browser, False, lang, nick="teach"), mk(browser, True, lang)
    tp, sp = page(tc, te), page(sc, se)
    enter(tp); tp.wait_for_timeout(1500)
    ok(f"{T} часы под видео у преподавателя ещё до ученика, на паузе", tp.locator(".mt-dock .mt-rem + .mt-clk").count() == 1 and "on" not in cls(tp).split())
    ok(f"{T} без ученика время не идёт", sec(tp) == 0)
    enter(sp); ok(f"{T} связь", both_live(tp, sp))
    tp.wait_for_timeout(6000)
    a, b = sec(tp), sec(sp)
    ok(f"{T} идёт у обоих ({a:.1f} / {b:.1f} с)", 3.5 < a < 9 and 2.5 < b < 9 and abs(a - b) < 2.5)
    ok(f"{T} один урок (id) у обоих", clk(tp)["id"] and clk(tp)["id"] == clk(sp)["id"])
    ok(f"{T} цифры на экране = время ({digits(tp)})", digits(tp)[:2] == "00" and len(digits(tp)) == 4 and int(digits(tp)[2:]) in range(int(sec(tp)) - 1, int(sec(tp)) + 2))
    ok(f"{T} не красные в начале урока", "red" not in cls(tp).split() and "red" not in cls(sp).split())
    tip = tp.get_attribute(".mt-clk", "title") + sp.get_attribute(".mt-clk", "title")
    bad = "ыэёъ" if lang == "uk" else "іїєґ"
    ok(f"{T} подсказка на своём языке", ("60" in tip) and not any(ch in tip.lower() for ch in bad))
    if SHOT: tp.screenshot(path=f"/tmp/clk_t_{lang}.png"); sp.screenshot(path=f"/tmp/clk_s_{lang}.png")

    # ученик ушёл на 8 с и вернулся — время на паузе, потом продолжается
    sp.close(); tp.wait_for_timeout(2500); t1 = sec(tp); tp.wait_for_timeout(8000); t2 = sec(tp)
    ok(f"{T} ученик вышел — у преподавателя пауза ({t1:.1f} → {t2:.1f})", t2 - t1 < 1.2 and "on" not in cls(tp).split())
    sp = page(sc, se); enter(sp); ok(f"{T} ученик вернулся", both_live(tp, sp))
    tp.wait_for_timeout(3000); t3, s3 = sec(tp), sec(sp)
    ok(f"{T} счёт продолжился, а не с нуля ({t3:.1f} / {s3:.1f})", t3 > t2 + 1 and s3 > t2 and abs(t3 - s3) < 2.5)

    # преподаватель перезагрузил страницу — время сохранилось
    tp.reload(); tp.wait_for_selector(".mt-big", timeout=15000); tp.click(".mt-big")
    ok(f"{T} преподаватель перезагрузил — снова связь", both_live(tp, sp, 60000))
    tp.wait_for_timeout(1500)
    ok(f"{T} после перезагрузки время не обнулилось ({sec(tp):.1f})", sec(tp) >= t3 - 0.5)

    # 54:57 → через 3 с минуты красные у обоих
    def jump(ms):
        tp.evaluate(f"(() => {{ const k = 'sd_meet_clk_{CODE}', o = JSON.parse(localStorage.getItem(k)); o.ms = {ms}; o.fw = 0; localStorage.setItem(k, JSON.stringify(o)) }})()")
        tp.reload(); tp.wait_for_selector(".mt-big", timeout=15000); tp.click(".mt-big"); both_live(tp, sp, 60000)
    jump(54 * 60000 + 57000); tp.wait_for_timeout(9000)
    ok(f"{T} за 5 минут до конца — минуты красные у обоих ({digits(tp)} / {digits(sp)})", "red" in cls(tp).split() and "red" in cls(sp).split() and digits(sp).startswith("55"))
    red_px = tp.evaluate("getComputedStyle(document.querySelector('.mt-clk .dg.mm path')).stroke")
    sec_px = tp.evaluate("getComputedStyle(document.querySelector('.mt-clk .dg.ss path')).stroke")
    ok(f"{T} красные именно минуты ({red_px}), секунды белые ({sec_px})", red_px != sec_px and "255, 107, 107" in red_px)
    if SHOT: tp.screenshot(path=f"/tmp/clk_red_t_{lang}.png"); sp.screenshot(path=f"/tmp/clk_red_s_{lang}.png")

    # 59:56 → салют у обоих
    jump(59 * 60000 + 56000)
    tp.evaluate("window.__fw = 0; new MutationObserver(() => { if (document.querySelector('.mt-fw')) window.__fw = 1 }).observe(document.body, {childList: true})")
    sp.evaluate("window.__fw = 0; new MutationObserver(() => { if (document.querySelector('.mt-fw')) window.__fw = 1 }).observe(document.body, {childList: true})")
    tp.wait_for_timeout(9000)
    if SHOT: tp.screenshot(path=f"/tmp/clk_fw_t_{lang}.png")
    ok(f"{T} 60 минут — салют у преподавателя и ученика", tp.evaluate("window.__fw") == 1 and sp.evaluate("window.__fw") == 1)
    ok(f"{T} салют один раз (fw запомнен)", clk(tp)["fw"] and clk(sp)["fw"])
    tp.wait_for_timeout(5000)
    ok(f"{T} салют убрался сам", tp.locator(".mt-fw").count() == 0)

    # «Завершить урок» — отсчёт сброшен у обоих
    tp.evaluate("document.querySelector('.mt-bar [data-a=\"end\"]').click()"); tp.wait_for_timeout(2500)
    gone = lambda pg: pg.evaluate(f"localStorage.getItem('sd_meet_clk_{CODE}')") is None
    ok(f"{T} конец урока — время урока стёрто у обоих", gone(tp) and gone(sp))
    ok(f"{T} без ошибок JS", not te and not se)
    if te or se: print(te, se)
    tc.close(); sc.close()

def phone_layout(browser):
    T = "[телефон 390, вид «два окна», кружок]"; print("—", T, flush=True); KEY.clear()
    te, se = [], []
    tc, sc = mk(browser, False, "uk", nick="teach"), mk(browser, True, "uk")
    sc.add_init_script("localStorage.setItem('sd_meet_split', '1')")
    tp, sp = page(tc, te), page(sc, se)
    enter(tp); tp.wait_for_timeout(1500); enter(sp); both_live(tp, sp); sp.wait_for_timeout(3000)
    r = sp.evaluate("(() => { const r = document.querySelector('.mt-clk').getBoundingClientRect(); return [r.left, r.right, r.width, innerWidth] })()")
    ok(f"{T} часы помещаются на экране ({[round(x) for x in r]})", r[0] >= 0 and r[1] <= r[3] and r[2] > 60)
    if SHOT: sp.screenshot(path="/tmp/clk_phone_split.png")
    sp.evaluate("document.querySelector('.mt-bar [data-a=\"mini\"]').click()"); sp.wait_for_timeout(800)
    w = sp.evaluate("document.querySelector('.mt-clk').getBoundingClientRect().width")
    ok(f"{T} в кружке часы маленькие ({w:.0f} px)", 30 < w <= 80)
    if SHOT: sp.screenshot(path="/tmp/clk_phone_mini.png")
    ok(f"{T} без ошибок JS", not te and not se)
    tc.close(); sc.close()

pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9001"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
             "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
        for lang in (os.environ.get("ONLY") or "uk,ru").split(","): run(br, lang)
        phone_layout(br)
        br.close()
finally:
    own.terminate(); pub.terminate()
bad = sum(1 for r in res if r[0] == "✗")
print(f"\nитого: {len(res) - bad}/{len(res)}")
sys.exit(1 if bad else 0)
