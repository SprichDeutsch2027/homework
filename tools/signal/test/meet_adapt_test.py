# Sprich Meet (05.12): автоподстройка качества, пауза видео при слабом интернете, надпись «у вас / со стороны ученика», режим произношения.
# Плохой интернет имитируется подменой getStats у звонка преподавателя: в отчётах «как меня принимает ученик» (remote-inbound-rtp) — 20 % потерь.
# Стенд — как meet_signal_test.py (нужен `npm i peer@1` в /tmp/ref). python3 tools/signal/test/meet_adapt_test.py <хранилище>   SHOT=1 — снимки /tmp/adapt_*.png
import os, sys, time
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])
SHOT = os.environ.get("SHOT")

BAD_ON = """(() => { const pc = sdMeet.call.peerConnection; if (pc._gs0) return; pc._gs0 = pc.getStats.bind(pc);
  pc.getStats = async (...a) => { const r = await pc._gs0(...a), m = new Map();
    r.forEach((v, k) => { const x = Object.assign({}, v); if (x.type === 'remote-inbound-rtp') { x.fractionLost = 0.2; x.roundTripTime = 0.5 } m.set(k, x) }); return m } })()"""
BAD_OFF = "(() => { const pc = sdMeet.call.peerConnection; if (pc._gs0) { pc.getStats = pc._gs0; delete pc._gs0 } })()"
LV = "((sdMeet.call && sdMeet.call._ad && sdMeet.call._ad.lv) || 0)"
ENC = "(() => { const s = sdMeet.call.peerConnection.getSenders().find(x => x.track && x.track.kind === '{k}'); const e = s.getParameters().encodings[0]; return { br: e.maxBitrate || 0, act: e.active !== false, sc: e.scaleResolutionDownBy || 1, pr: e.priority || '' } })()"
enc = lambda pg, k: pg.evaluate(ENC.replace('{k}', k))
warn = lambda pg: pg.evaluate("(() => { const w = document.querySelector('.mt-warn'); return w && !w.hidden ? w.textContent : '' })()")

def run(browser, lang):
    title = f"автоподстройка ({lang})"; print("—", title, flush=True)
    KEY.clear(); LIVE.clear(); srv = {"t": OWN, "s": OWN}
    tc, tp, te = mk(browser, False, srv, nick="teach"); sc, sp, se = mk(browser, True, srv)
    for pg in (tp, sp): pg.add_init_script(f"localStorage.setItem('wr_ui_l', '{lang}')")
    enter(tp); time.sleep(1.5); enter(sp)
    ok(f"{title}: связь", live(tp) and live(sp))
    sp.wait_for_function("window.sdMeet.verified === true", timeout=20000); time.sleep(3.5)
    a, v = enc(tp, "audio"), enc(tp, "video")
    ok(f"{title}: звук с высоким приоритетом", a["pr"] == "high" and enc(sp, "audio")["pr"] == "high")
    ok(f"{title}: видео сначала полностью (700 кбит/с)", v["br"] == 700000 and v["act"])

    tp.evaluate(BAD_ON)
    tp.wait_for_function(f"{LV} >= 1", timeout=40000)
    ok(f"{title}: плохо принимают — качество снизилось", enc(tp, "video")["br"] < 700000)
    ok(f"{title}: на кнопке ↓", tp.inner_text('.mt-bar [data-a="q"]') == "SD↓")
    tp.wait_for_function(f"{LV} >= 3", timeout=30000)
    v = enc(tp, "video")
    ok(f"{title}: ступень 3 — меньше бит/с и кадр ({v['br']}, ×{v['sc']})", v["br"] <= 140000 and v["sc"] > 1)
    ww = warn(tp)
    ok(f"{title}: надпись у преподавателя — «у вас слабый интернет» ({ww})", ("У вас слабкий" if lang == "uk" else "У вас слабый") in ww)
    ok(f"{title}: у ученика своей надписи нет (у него всё хорошо)", warn(sp) == "")
    ok(f"{title}: ученику качество не меняли", sp.evaluate(LV) == 0 and enc(sp, "video")["br"] == 700000)
    tp.wait_for_function(f"{LV} >= 4", timeout=30000); time.sleep(2)
    ok(f"{title}: ступень 4 — видео на паузе, звук идёт", not enc(tp, "video")["act"] and enc(tp, "audio")["act"])
    stx = sp.inner_text(".mt-stx")
    ok(f"{title}: ученик видит «видео на паузе» ({stx})", ("Відео на паузі" if lang == "uk" else "Видео на паузе") in stx and sp.is_visible(".mt-ph"))
    tp.eval_on_selector('.mt-bar [data-a="q"]', 'e => e.click()'); time.sleep(3.5)
    qt = tp.inner_text(".mt-qm")
    ok(f"{title}: в окошке качества — пауза и ↓4", ("відео на паузі" if lang == "uk" else "видео на паузе") in qt and "↓4" in qt)
    bad = "ыэёъ" if lang == "uk" else "іїєґ"
    ok(f"{title}: окошко без букв другого языка", not any(ch in qt.lower() for ch in bad))
    if SHOT: tp.screenshot(path=f"/tmp/adapt_t_{lang}.png"); sp.screenshot(path=f"/tmp/adapt_s_{lang}.png")
    tp.eval_on_selector('.mt-bar [data-a="q"]', 'e => e.click()')

    tp.evaluate(BAD_OFF)
    tp.wait_for_function(f"{LV} <= 3", timeout=45000); time.sleep(3)
    ok(f"{title}: связь наладилась — видео снова идёт", enc(tp, "video")["act"])
    sp.wait_for_function("!document.querySelector('.mt-ph') || document.querySelector('.mt-ph').hidden", timeout=10000)
    ok(f"{title}: у ученика снова картинка", sp.is_hidden(".mt-ph"))

    # 🗣 режим произношения: включает преподаватель — у обоих без шумоподавления
    ns = lambda pg: pg.evaluate("(() => { const s = sdMeet.local.getAudioTracks()[0].getSettings(); return [s.noiseSuppression, s.autoGainControl, s.echoCancellation] })()")
    ok(f"{title}: сначала шумоподавление включено", ns(tp)[0] is True and ns(sp)[0] is True)
    ok(f"{title}: у ученика переключателя нет", (sp.eval_on_selector('.mt-bar [data-a="dev"]', 'e => e.click()'), time.sleep(1), sp.query_selector('.mt-dv [data-d="pron"]'))[2] is None)
    tp.eval_on_selector('.mt-bar [data-a="dev"]', 'e => e.click()'); tp.wait_for_selector('.mt-dv [data-d="pron"]'); tp.eval_on_selector('.mt-dv [data-d="pron"]', 'e => { e.checked = true; e.dispatchEvent(new Event("change", { bubbles: true })) }'); time.sleep(4)
    ok(f"{title}: преподаватель — без шумоподавления и автоусиления, эхоподавление есть {ns(tp)}", ns(tp) == [False, False, True])
    ok(f"{title}: ученик — тоже {ns(sp)}", ns(sp) == [False, False, True])
    ok(f"{title}: звук идёт (дорожки живые)", tp.evaluate("sdMeet.call.peerConnection.getSenders().find(x => x.track && x.track.kind === 'audio').track.readyState") == "live"
       and sp.evaluate("sdMeet.call.peerConnection.getSenders().find(x => x.track && x.track.kind === 'audio').track.readyState") == "live")
    ok(f"{title}: звуку — 64 кбит/с", enc(tp, "audio")["br"] == 64000 and enc(sp, "audio")["br"] == 64000)
    if SHOT: tp.screenshot(path=f"/tmp/adapt_pron_{lang}.png")
    tp.eval_on_selector('.mt-dv [data-d="pron"]', 'e => { e.checked = false; e.dispatchEvent(new Event("change", { bubbles: true })) }'); time.sleep(4)
    ok(f"{title}: выключили — у ученика снова шумоподавление", ns(sp)[0] is True and ns(tp)[0] is True)
    ok(f"{title}: без ошибок JS", not te and not se)
    if te or se: print(te, se)
    tc.close(); sc.close()

pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = own_up()
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
         "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
    for lang in (os.environ.get("ONLY") or "uk,ru").split(","): run(br, lang)
    br.close()
pub.terminate(); own.terminate()
bad = sum(1 for r in res if r[0] == "✗")
print(f"\nитого: {len(res) - bad}/{len(res)}")
sys.exit(1 if bad else 0)
