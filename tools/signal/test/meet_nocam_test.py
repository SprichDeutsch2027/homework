# Sprich Meet (16.12): у ученика нет камеры (нет, занята, запрещена) — он всё равно видит преподавателя.
# Раньше ученик без камеры звонил только со звуком, и видео преподавателя до него не доходило (окно «Викладач» пустое).
# Стенд — как meet_signal_test.py (нужен `npm i peer@1` в /tmp/ref). python3 tools/signal/test/meet_nocam_test.py <хранилище>
import os, sys, time
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])

NOCAM = """(() => { const md = navigator.mediaDevices, g = md.getUserMedia.bind(md); window._camOK = false;
  md.getUserMedia = c => (c && c.video && !window._camOK) ? Promise.reject(new DOMException('no camera', 'NotFoundError')) : g(c) })()"""
PH = "(() => { const p = document.querySelector('.mt-them .mt-ph'); return p && !p.hidden ? (p.querySelector('.mt-stx') || {}).textContent || 'ph' : '' })()"

def run(browser):
    title = "ученик без камеры"; print("—", title, flush=True)
    KEY.clear(); LIVE.clear(); srv = {"t": OWN, "s": OWN}
    tc, tp, te = mk(browser, False, srv, nick="teach"); sc, sp, se = mk(browser, True, srv)
    sp.add_init_script(NOCAM)
    enter(tp); time.sleep(1.5); enter(sp)
    a, b = live(tp), live(sp)
    ok(f"{title}: связь у обоих", a and b)
    if a and b:
        time.sleep(3)
        ok(f"{title}: у ученика своей камеры нет", sp.evaluate("sdMeet.local.getVideoTracks().length") == 0)
        ok(f"{title}: ученик видит преподавателя (видео пришло)", video_ok(sp))
        ok(f"{title}: у ученика окно преподавателя без заглушки", sp.evaluate(PH) == "")
        ok(f"{title}: у преподавателя в окне ученика — «Камеру вимкнено»", "Камер" in tp.evaluate(PH))
        # камера появилась — ученик включает её кнопкой
        sp.evaluate("window._camOK = true"); sp.eval_on_selector('[data-a="cam"]', 'e => e.click()')
        time.sleep(1); b2 = live(sp, 30000) and live(tp, 30000); time.sleep(3)
        ok(f"{title}: включил камеру — перезвонил, связь есть", b2)
        if os.environ.get("DBG"):
            time.sleep(5)
            print(sp.evaluate("JSON.stringify({cam: sdMeet.cam, vt: sdMeet.local.getVideoTracks().map(t=>[t.enabled,t.readyState]), snd: sdMeet.call && sdMeet.call.peerConnection.getSenders().map(x=>x.track&&x.track.kind), sdp: sdMeet.call && (sdMeet.call.peerConnection.localDescription.sdp.match(/^m=video.*|^a=(sendrecv|recvonly|sendonly|inactive)/gm)||[]).join('|')})"))
            print(tp.evaluate("JSON.stringify({rCam: sdMeet.rCam, ph: " + PH + ", tr: (document.querySelector('.mt-them > video').srcObject||{getTracks:()=>[]}).getTracks().map(t=>[t.kind,t.muted,t.readyState]), w: document.querySelector('.mt-them > video').videoWidth})"))
        ok(f"{title}: теперь и преподаватель видит ученика", video_ok(tp) and tp.evaluate(PH) == "")
        ok(f"{title}: ученик по-прежнему видит преподавателя", video_ok(sp))
    ok(f"{title}: без ошибок JS", not te and not se)
    if te or se: print(te, se)
    tc.close(); sc.close()

pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = own_up()
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
         "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
    run(br); br.close()
pub.terminate(); own.terminate()
bad = sum(1 for r in res if r[0] == "✗")
print(f"\nитого: {len(res) - bad}/{len(res)}")
sys.exit(1 if bad else 0)
