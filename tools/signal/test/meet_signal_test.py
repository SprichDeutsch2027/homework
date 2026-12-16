# Sprich Meet + свой сервер связи: преподаватель (ноутбук) и ученик (телефон) в двух контекстах Chrome с фейковой камерой.
# Сайт — файлы хранилища через page.route на http://localhost:8123/homework/; Code.gs — имитация (комната, преподаватель, srv).
# «Общий» сервер — эталонный PeerJS на 127.0.0.1:9002 (sd_meet_pub), «свой» — наш server.js на 127.0.0.1:9001.
# python3 test/meet_signal_test.py /home/claude/hw
import json, os, subprocess, sys, time, urllib.parse
from playwright.sync_api import sync_playwright

HW = sys.argv[1]
SITE = "http://localhost:8123/homework/"
CODE = "abcdef12"
OWN, PUB, DEAD = "127.0.0.1:9001", "127.0.0.1:9002", "127.0.0.1:9009"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIME = {".html": "text/html", ".js": "application/javascript", ".css": "text/css", ".json": "application/json", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp"}
res = []
LIVE = {}  # имитация act: live Code.gs v19
FAKE_TURN = [{"urls": ["turn:127.0.0.1:3479?transport=udp"], "username": "u", "credential": "c"}]
KEY = {}   # имитация MEET_KEY Code.gs v17: первый ключ компьютера преподавателя
def ok(name, v): res.append(("✓" if v else "✗", name)); print(("✓" if v else "✗"), name, flush=True)

def own_up():
    p = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9001"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0); return p

def mk(browser, mobile, srv_for, nick=None):
    ctx = browser.new_context(viewport={"width": 390, "height": 844} if mobile else {"width": 1280, "height": 800}, permissions=["camera", "microphone"])
    def site(route):
        u = urllib.parse.urlparse(route.request.url); path = u.path[len("/homework/"):] or "index.html"
        f = os.path.join(HW, path)
        if os.path.isfile(f): route.fulfill(path=f, content_type=MIME.get(os.path.splitext(f)[1], "application/octet-stream"))
        else: route.fulfill(status=404, body="nf")
    def gs(route):
        r = route.request; q = urllib.parse.parse_qs(urllib.parse.urlparse(r.url).query)
        if r.method == "POST":
            d = json.loads(r.post_data or "{}")
            if d.get("type") == "meet" and d.get("act") == "live":
                LIVE[d.get("code")] = not d.get("off"); body = {"ok": True, "ice": None if d.get("ice") is False or d.get("off") else FAKE_TURN}
            elif d.get("type") == "meet" and d.get("act") == "key":
                if "jwk" not in KEY: KEY["jwk"] = d.get("jwk")
                body = {"ok": True, "mine": (d.get("jwk") or {}).get("x") == KEY["jwk"].get("x")}
            elif d.get("type") == "meet": body = {"ok": True, "host": d.get("act") == "host" and d.get("code") == CODE, "rooms": [{"c": CODE, "lb": "Тест", "at": 1}], "srv": srv_for["t"]}
            elif d.get("type") == "me": body = {"ok": True, "nick": nick}
            else: body = {"ok": True}
        elif "room" in q and "turn" not in q: body = {"room": q["room"][0] == CODE, "srv": srv_for["s"], "key": KEY.get("jwk")}
        elif "v" in q: body = {"v": 17}
        elif "turn" in q: body = {"ice": FAKE_TURN} if LIVE.get(q.get("room", [""])[0]) else {"ice": None, "wait": True}
        else: body = {"ice": None}
        route.fulfill(status=200, content_type="application/json", body=json.dumps(body), headers={"Access-Control-Allow-Origin": "*"})
    ctx.route("http://localhost:8123/**", site)
    ctx.route("https://script.google.com/**", gs)
    ctx.route(lambda u: not u.startswith("http://localhost:8123") and not u.startswith("https://script.google.com") and "127.0.0.1" not in u, lambda r: r.abort())
    init = f"localStorage.setItem('sd_meet_pub', '{PUB}'); localStorage.setItem('wr_ui_l', 'uk');"
    if nick: init += f"localStorage.setItem('sd_acc', JSON.stringify({{nick: '{nick}', tok: 'tok1'}}));"
    ctx.add_init_script(init)
    pg = ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    return ctx, pg, errs

def enter(pg):
    pg.goto(SITE + "meet.html#" + CODE)
    pg.wait_for_selector(".mt-big", timeout=15000)
    pg.click(".mt-big")

def live(pg, ms=25000):
    try: pg.wait_for_function("window.sdMeet && window.sdMeet.live === true", timeout=ms); return True
    except Exception: return False

def via(pg): return pg.evaluate("window.sdMeet.via")
def video_ok(pg): return pg.evaluate("(() => { const v = document.querySelector('.mt-rem video'); return !!(v && v.srcObject && v.videoWidth > 0) })()")

def scenario(browser, title, srv_for, expect_via, kill_own_mid=False, own=None, reload_s=False):
    print("—", title, flush=True)
    KEY.clear(); LIVE.clear()          # новый контекст Chrome — новый компьютер преподавателя
    tc, tp, te = mk(browser, False, srv_for, nick="teach")
    sc, sp, se = mk(browser, True, srv_for)
    sp_log = []; sp.on("console", lambda m: sp_log.append(m.text[:160]))
    enter(tp); time.sleep(1.5); enter(sp)
    a, b = live(tp), live(sp)
    ok(f"{title}: связь у обоих", a and b)
    if a and b:
        time.sleep(2)
        ok(f"{title}: видео у обоих", video_ok(tp) and video_ok(sp))
        ok(f"{title}: ученик звонит через «{expect_via}»", via(sp) == expect_via)
        ok(f"{title}: ученик проверил подпись преподавателя", sp.evaluate("!!window.sdMeet.verified"))
        hasT = "(window.sdMeet.ice || []).some(x => [].concat(x.urls || []).some(u => /^turn/.test(u)))"
        ok(f"{title}: TURN у обоих (преподаватель в комнате)", tp.evaluate(hasT) and sp.evaluate(hasT))
        if via(sp) != expect_via: print("   диагностика:", sp.evaluate("JSON.stringify({via: sdMeet.via, kinds: sdMeet.kinds, srv: sdMeet.srv, peers: Object.fromEntries(Object.entries(sdMeet.peers||{}).map(([k,p])=>[k,{open:p.open,dis:p.disconnected,des:p.destroyed}])), oFail: sdMeet.oFail})"), sp_log[-8:])
        if kill_own_mid and own:
            own.terminate(); own.wait(); time.sleep(6)
            ok(f"{title}: свой сервер выключили во время урока — урок идёт", tp.evaluate("window.sdMeet.live") and sp.evaluate("window.sdMeet.live") and video_ok(sp))
        if reload_s:
            sp.reload(); sp.wait_for_selector(".mt-big", timeout=15000); sp.click(".mt-big")
            ok(f"{title}: ученик перезагрузил страницу — снова в уроке", live(sp, 40000) and live(tp, 20000))
            ok(f"{title}: после перезагрузки — через «{expect_via}»", via(sp) == expect_via)
    ok(f"{title}: без ошибок JS", not te and not se)
    if te or se: print(te, se)
    tc.close(); sc.close()

def early(browser):
    title = "ученик пришёл раньше преподавателя"; print("—", title, flush=True)
    KEY.clear(); LIVE.clear(); srv = {"t": OWN, "s": OWN}
    tc, tp, te = mk(browser, False, srv, nick="teach"); sc, sp, se = mk(browser, True, srv)
    hasT = "(window.sdMeet.ice || []).some(x => [].concat(x.urls || []).some(u => /^turn/.test(u)))"
    enter(sp); time.sleep(4)
    ok(f"{title}: без преподавателя TURN не выдан", not sp.evaluate(hasT))
    enter(tp)
    ok(f"{title}: связь", live(tp, 40000) and live(sp, 40000))
    time.sleep(13); sp.wait_for_function(hasT, timeout=20000)
    ok(f"{title}: ученик получил TURN, когда пришёл преподаватель", sp.evaluate(hasT))
    tp.evaluate("document.querySelector('.mt-bar [data-a=\"end\"]').click()"); time.sleep(2)
    ok(f"{title}: конец урока — комната больше не «живая»", LIVE.get(CODE) is False)
    ok(f"{title}: без ошибок JS", not te and not se)
    if te or se: print(te, se)
    tc.close(); sc.close()

def quality(browser, lang):
    title = f"качество ({lang})"; print("—", title, flush=True)
    KEY.clear(); srv = {"t": OWN, "s": OWN}
    tc, tp, te = mk(browser, False, srv, nick="teach"); sc, sp, se = mk(browser, True, srv)
    for pg in (tp, sp): pg.add_init_script(f"localStorage.setItem('wr_ui_l', '{lang}')")
    enter(tp); time.sleep(1.5); enter(sp)
    ok(f"{title}: связь", live(tp) and live(sp))
    sp.wait_for_function("window.sdMeet.verified === true", timeout=20000)
    time.sleep(2)
    ok(f"{title}: по умолчанию SD у обоих", tp.inner_text('.mt-bar [data-a="q"]') == "SD" and sp.inner_text('.mt-bar [data-a="q"]') == "SD")
    tp.eval_on_selector('.mt-bar [data-a="q"]', 'e => e.click()'); time.sleep(3.5)
    txt = tp.inner_text(".mt-qm")
    if os.environ.get("SHOT"): tp.screenshot(path=f"/tmp/q_teacher_{lang}.png"); sp.eval_on_selector('.mt-bar [data-a="q"]', 'e => e.click()'); time.sleep(3); sp.screenshot(path=f"/tmp/q_student_{lang}.png"); sp.eval_on_selector('.mt-bar [data-a="q"]', 'e => e.click()')
    ok(f"{title}: окошко показывает связь", "×" in txt and ("напрям" in txt))
    bad = "ыэёъ" if lang == "uk" else "іїєґ"
    ok(f"{title}: окошко без букв другого языка", not any(ch in txt.lower() for ch in bad))
    tp.eval_on_selector('.mt-qm [data-q="eco"]', 'e => e.click()'); time.sleep(5)
    ok(f"{title}: у ученика стало LD", sp.inner_text('.mt-bar [data-a="q"]') == "LD" and sp.evaluate("window.sdMeet.q") == "eco")
    br = lambda pg: pg.evaluate("(() => { const s = sdMeet.call.peerConnection.getSenders().find(x => x.track && x.track.kind === 'video'); return s.getParameters().encodings[0].maxBitrate })()")
    ok(f"{title}: эконом — 250 кбит/с у обоих", br(tp) == 250000 and br(sp) == 250000)
    w = lambda pg: pg.evaluate("sdMeet.local.getVideoTracks()[0].getSettings().width")
    ok(f"{title}: эконом — камера 320 px", w(tp) == 320 and w(sp) == 320)
    sp.eval_on_selector('.mt-bar [data-a="q"]', 'e => e.click()'); sp.eval_on_selector('.mt-qm [data-q="hd"]', 'e => e.click()'); time.sleep(5)
    ok(f"{title}: ученик выбрал HD — у преподавателя HD", tp.evaluate("window.sdMeet.q") == "hd" and br(tp) == 1800000)
    ok(f"{title}: HD — камера 1280 px", w(tp) == 1280)
    inw = tp.evaluate("(async () => { let w = 0; (await sdMeet.call.peerConnection.getStats()).forEach(x => { if (x.type === 'inbound-rtp' && x.kind === 'video') w = x.frameWidth }); return w })()")
    ok(f"{title}: преподаватель получает картинку больше 640 px ({inw})", inw > 640)
    ok(f"{title}: без ошибок JS", not te and not se)
    if te or se: print(te, se)
    tc.close(); sc.close()

pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = own_up()
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
         "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
    scenario(br, "свой и общий работают", {"t": OWN, "s": OWN}, "o")
    if os.environ.get("E"): early(br); br.close(); pub.terminate(); bad = sum(1 for r in res if r[0] == "✗"); print(f"\nитого: {len(res) - bad}/{len(res)}"); sys.exit(1 if bad else 0)
    if os.environ.get("Q"):
        quality(br, "uk"); quality(br, "ru"); br.close(); pub.terminate()
        bad = sum(1 for r in res if r[0] == "✗"); print(f"\nитого: {len(res) - bad}/{len(res)}"); sys.exit(1 if bad else 0)
    if os.environ.get("ONE"): br.close(); pub.terminate(); sys.exit()
    scenario(br, "свой сервер выключен (адрес устарел)", {"t": DEAD, "s": DEAD}, "p")
    scenario(br, "преподаватель не на своём", {"t": "", "s": OWN}, "p")
    scenario(br, "своего нет — как раньше", {"t": "", "s": ""}, "p")
    scenario(br, "перезагрузка ученика", {"t": OWN, "s": OWN}, "o", reload_s=True)
    own.terminate(); own.wait(); own = own_up()
    quality(br, "uk"); quality(br, "ru")
    early(br)
    scenario(br, "свой сервер падает посреди урока", {"t": OWN, "s": OWN}, "o", kill_own_mid=True, own=own)
    br.close()
pub.terminate()
bad = sum(1 for r in res if r[0] == "✗")
print(f"\nитого: {len(res) - bad}/{len(res)}")
sys.exit(1 if bad else 0)
