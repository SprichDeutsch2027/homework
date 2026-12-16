# Sprich Meet (16.12): связь не рвётся при слабом интернете — голос (Opus FEC + RED первым), память ступени после переподключения,
# смена сети (online / тип сети) — переподключение без перезагрузки, запасной путь через TURN после двух неудач.
# Стенд — как meet_signal_test.py (нужен `npm i peer@1` в /tmp/ref). python3 tools/signal/test/meet_voice_test.py <хранилище>
import os, sys, time
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])

SDP = """(() => { const pc = sdMeet.call.peerConnection, f = d => { const L = (d && d.sdp || '').split('\\r\\n'), m = L.find(l => /^m=audio /.test(l)) || '';
  const pt = m.split(' ')[3], rm = L.find(l => l.startsWith('a=rtpmap:' + pt + ' ')) || '', op = L.find(l => /^a=rtpmap:\\d+ opus/i.test(l)) || '';
  const opt = (op.match(/^a=rtpmap:(\\d+)/) || [])[1], fm = L.find(l => l.startsWith('a=fmtp:' + opt + ' ')) || '';
  return { first: rm.split(' ')[1] || '', fec: /useinbandfec=1/.test(fm), dtx0: /usedtx=0/.test(fm) } };
  return { loc: f(pc.localDescription), rem: f(pc.remoteDescription) } })()"""
CODEC = """(async () => { const r = await sdMeet.call.peerConnection.getStats(); let id = ''; const cs = {};
  r.forEach(x => { if (x.type === 'outbound-rtp' && x.kind === 'audio') id = x.codecId; if (x.type === 'codec') cs[x.id] = x.mimeType }); return cs[id] || '' })()"""
BAD_ON = """(() => { const pc = sdMeet.call.peerConnection; if (pc._gs0) return; pc._gs0 = pc.getStats.bind(pc);
  pc.getStats = async (...a) => { const r = await pc._gs0(...a), m = new Map();
    r.forEach((v, k) => { const x = Object.assign({}, v); if (x.type === 'remote-inbound-rtp') { x.fractionLost = 0.2; x.roundTripTime = 0.5 } m.set(k, x) }); return m } })()"""
LV = "((sdMeet.call && sdMeet.call._ad && sdMeet.call._ad.lv) || 0)"
VBR = "(() => { const s = sdMeet.call.peerConnection.getSenders().find(x => x.track && x.track.kind === 'video'); return (s.getParameters().encodings[0] || {}).maxBitrate || 0 })()"

def conn(pg, ms=25000):
    try: pg.wait_for_function("window.sdMeet && sdMeet.live && sdMeet.call && sdMeet.call.peerConnection && sdMeet.call.peerConnection.connectionState === 'connected'", timeout=ms); return True
    except Exception: return False

def run(browser):
    NR = os.environ.get("NORED")
    title = "голос и переподключение"; print("—", title, flush=True)
    KEY.clear(); LIVE.clear(); srv = {"t": OWN, "s": OWN}
    tc, tp, te = mk(browser, False, srv, nick="teach"); sc, sp, se = mk(browser, True, srv)
    if NR:
        for c in (tc, sc): c.add_init_script("localStorage.setItem('sd_meet_nored', '1')")
    enter(tp); time.sleep(1.5); enter(sp)
    ok(f"{title}: связь", live(tp) and live(sp))
    sp.wait_for_function("window.sdMeet.verified === true", timeout=20000); time.sleep(2)
    ok(f"{title}: подпись преподавателя проверена (правка SDP её не ломает)", sp.evaluate("sdMeet.verified") is True)
    a, b = sp.evaluate(SDP), tp.evaluate(SDP)
    print("   SDP ученик:", a, "\n   SDP преподаватель:", b)
    ok(f"{title}: RED первым у обоих", a["loc"]["first"].startswith("red/") and a["rem"]["first"].startswith("red/") and b["loc"]["first"].startswith("red/"))
    ok(f"{title}: Opus с FEC, без DTX", all(x["fec"] and x["dtx0"] for x in (a["loc"], a["rem"], b["loc"], b["rem"])))
    time.sleep(2)
    AV = "(async () => { const r = await sdMeet.call.peerConnection.getStats(); let o = null; r.forEach(x => { if (x.type === 'outbound-rtp' && x.kind === 'audio') o = x }); return o ? Math.round(o.bytesSent / o.packetsSent) : 0 })()"
    ba, bb = sp.evaluate(AV), tp.evaluate(AV); print("   байт на пакет звука:", ba, bb)
    ok(f"{title}: звук реально идёт с копией прошлого кусочка ({ba}, {bb} байт на пакет; без RED ≈ 58)", (ba > 90 and bb > 90) if not NR else (ba < 80 and bb < 80))
    if os.environ.get("QUICK"): return
    ok(f"{title}: звук слышно — на приёме есть пакеты", sp.evaluate("""(async () => { const r = await sdMeet.call.peerConnection.getStats(); let n = 0; r.forEach(x => { if (x.type === 'inbound-rtp' && x.kind === 'audio') n = x.packetsReceived }); return n })()""") > 50)

    # память ступени: у ученика плохо → ступень ≥ 3 → обрыв → новый звонок начинается со ступени-1, а не с полного качества
    sp.evaluate(BAD_ON); sp.wait_for_function(f"{LV} >= 3", timeout=60000); lv0 = sp.evaluate(LV)
    old = sp.evaluate("sdMeet.call.connectionId")
    sp.evaluate("sdMeet.call.close()")
    sp.wait_for_function(f"sdMeet.live && sdMeet.call && sdMeet.call.connectionId !== '{old}'", timeout=30000); time.sleep(4.5)
    lv1, br1 = sp.evaluate(LV), sp.evaluate(VBR)
    ok(f"{title}: после обрыва — сразу пониже (было {lv0}, стало {lv1}, {br1} бит/с)", lv1 == lv0 - 1 and 0 < br1 < 700000)
    ok(f"{title}: у преподавателя качество своё (полное)", tp.evaluate(LV) == 0)

    # смена сети: путь умер (пакеты перестали приходить), пришло «online» — новое соединение с сервером знакомства и перезвон сразу
    FREEZE = """(() => { const pc = sdMeet.call.peerConnection, g = pc.getStats.bind(pc); let fz = null;
      pc.getStats = async (...a) => { const r = await g(...a), m = new Map(); r.forEach((v, k) => { const x = Object.assign({}, v);
        if (x.type === 'inbound-rtp') { fz = fz || {}; if (fz[k] === undefined) fz[k] = x.packetsReceived; x.packetsReceived = fz[k] } m.set(k, x) }); return m } })()"""
    UP = "window.sdMeet && sdMeet.live && sdMeet.call && sdMeet.call.connectionId !== '%s' && sdMeet.call.peerConnection && sdMeet.call.peerConnection.connectionState === 'connected'"
    sp.evaluate("sdMeet.failN = 0"); old = sp.evaluate("sdMeet.call.connectionId"); sp.evaluate(FREEZE)
    t0 = time.time(); sp.evaluate("dispatchEvent(new Event('online'))")
    sp.wait_for_function(f"sdMeet.call && sdMeet.call.connectionId !== '{old}'", timeout=15000); d1 = time.time() - t0
    sp.wait_for_function(UP % old, timeout=15000); d2 = time.time() - t0
    ok(f"{title}: сеть сменилась — обрыв замечен за {d1:.1f} с, связь снова есть через {d2:.1f} с без перезагрузки", d1 < 1.2 and d2 < 2.5)
    sp.wait_for_function("window.sdMeet.verified === true", timeout=20000); dv = time.time() - t0
    ok(f"{title}: и преподаватель снова проверен ({dv:.1f} с)", conn(sp) and live(tp))
    ok(f"{title}: серверы знакомства переподключены, номер тот же", sp.evaluate("Object.values(sdMeet.peers).every(p => p.open && p.id === sdMeet.id)"))
    old = sp.evaluate("sdMeet.call.connectionId"); sp.evaluate("dispatchEvent(new Event('online'))"); time.sleep(4)
    ok(f"{title}: здоровый звонок «online» не рвёт", sp.evaluate("sdMeet.call.connectionId") == old and sp.evaluate("sdMeet.live"))

    # тихий обрыв (без события сети, как на iPhone): пакетов нет 2 с — перезвон, не дожидаясь «disconnected» + 7 с
    sp.evaluate("sdMeet.failN = 0"); old = sp.evaluate("sdMeet.call.connectionId"); sp.evaluate(FREEZE); t0 = time.time()
    sp.wait_for_function(UP % old, timeout=20000); d = time.time() - t0
    ok(f"{title}: тихий обрыв — связь снова есть через {d:.1f} с", d < 3.2)
    sp.wait_for_function("window.sdMeet.verified === true", timeout=20000)

    # ложных обрывов нет: у преподавателя выключены и микрофон, и камера — тишина и чёрная картинка всё равно идут пакетами
    old = sp.evaluate("sdMeet.call.connectionId"); tp.evaluate("sdMeet.local.getTracks().forEach(x => x.enabled = false)"); time.sleep(6)
    ok(f"{title}: преподаватель выключил микрофон и камеру — звонок не рвётся", sp.evaluate("sdMeet.call.connectionId") == old and sp.evaluate("sdMeet.live"))
    tp.evaluate("sdMeet.local.getTracks().forEach(x => x.enabled = true)")

    # запасной путь: две неудачи подряд → только через TURN (у стенда TURN ненастоящий — не соединится) → ещё две → снова все пути → на связи
    sp.wait_for_function("window.sdMeet.verified === true", timeout=20000)
    ok(f"{title}: TURN у ученика есть", sp.evaluate("(sdMeet.ice || []).some(x => [].concat(x.urls).some(u => /^turns?:/.test(u)))"))
    sp.evaluate("sdMeet.failN = 1; sdMeet.liveAt = Date.now(); sdMeet.call.close()")
    sp.wait_for_function("sdMeet.relay === true", timeout=10000)
    pol = sp.evaluate("Object.values(sdMeet.peers).map(p => p.options.config.iceTransportPolicy)")
    ok(f"{title}: две неудачи — звонок только через TURN {pol}", all(x == "relay" for x in pol))
    sp.wait_for_function("sdMeet.relay === false", timeout=60000)
    ok(f"{title}: через TURN не вышло — снова все пути", True)
    up = conn(sp, 60000)
    ok(f"{title}: и снова на связи напрямую (путь поднят)", up and sp.evaluate("sdMeet.relay") is False)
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
