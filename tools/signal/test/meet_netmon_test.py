# Sprich Meet (17.12): 🩺 проверка интернета у обоих — замеры ученика приходят преподавателю, диагноз, подсказки, запись в «чёрный ящик».
# «Слух» (127.0.0.1:9010) — имитация в Playwright (ожидание — wait_for_timeout: синхронные обработчики маршрутов работают только пока Playwright крутит события). Потери — iptables (нужен root).
# python3 tools/signal/test/meet_netmon_test.py <хранилище>
import os, sys, time, json, threading, subprocess, http.server
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])

JR = []; REQ = []
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _ok(self, body):
        b = json.dumps(body).encode(); self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Access-Control-Allow-Private-Network", "true"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_OPTIONS(self):
        self.send_response(204); self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true"); self.send_header("Access-Control-Allow-Methods", "GET,POST"); self.end_headers()
    def do_GET(self): REQ.append(("GET", self.path, time.time())); self._ok({"ok": True, "v": 16, "box": {"n": 0, "min": 0}})
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); d = self.rfile.read(n)
        if self.path.startswith("/journal"):
            try: JR.extend(json.loads(d).get("ev") or [])
            except Exception: pass
        self._ok({"ok": True})
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 9010), H); threading.Thread(target=srv.serve_forever, daemon=True).start()

KEEP = ["-m", "multiport", "!", "--ports", "9001,9002,9010,20000:20100,53,5353"]
def loss(p, on):
    subprocess.run(["iptables", "-A" if on else "-D", "OUTPUT", "-p", "udp"] + KEEP + ["-m", "statistic", "--mode", "random", "--probability", str(p), "-j", "DROP"], check=on)

def evs(kind): return [e for e in JR if e.get("ev") == kind]

pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = own_up()
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
         "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
    srv_for = {"t": OWN, "s": OWN}
    tc, tp, te = mk(br, False, srv_for, nick="teach")
    def hear(route):                                                # «слух» — прямо в Playwright
        r = route.request
        if r.method == "POST" and "/journal" in r.url:
            try: JR.extend(json.loads(r.post_data or "{}").get("ev") or [])
            except Exception: pass
        route.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": True, "v": 16, "box": {"n": 0, "min": 0}}), headers={"Access-Control-Allow-Origin": "*"})
    tc.route("http://127.0.0.1:9010/**", hear)
    sc, sp, se = mk(br, True, srv_for)
    FAILS = []; tp.on("requestfailed", lambda r: FAILS.append((r.url[:60], r.failure))) ; tp.on("console", lambda m: FAILS.append(("console", m.text[:120])) if "9010" in m.text else None)
    enter(tp); tp.wait_for_timeout(1500); enter(sp)
    ok("связь у обоих", live(tp) and live(sp))
    sp.wait_for_function("window.sdMeet.verified === true", timeout=20000)
    tp.wait_for_function("window.sdBox && window.sdBox.on()", timeout=45000)       # первая проверка «слуха» — раз в 30 с
    tp.wait_for_timeout(int(12 * 1000))
    tp.evaluate("window.sdBox && window.sdBox.flush()"); tp.wait_for_timeout(int(1 * 1000))
    N = evs("net")
    ok(f"в журнал урока пишется ev net ({len(N)})", len(N) >= 1)
    ok("в ev net есть замеры преподавателя и ученика", any(e.get("me") and e.get("s") and "r" in e["s"] and "ki" in e["me"] for e in N))
    if N: print("   пример:", json.dumps(N[-1], ensure_ascii=False)[:400])
    tp.eval_on_selector('.mt-bar [data-a="q"]', 'e => e.click()'); tp.wait_for_timeout(int(3.5 * 1000))
    txt = tp.inner_text(".mt-qm")
    ok("окошко качества: обе стороны", "🩺 Ви:" in txt and "🩺 Учень:" in txt)
    print("   " + txt.replace("\n", " | ")[:400])
    st = sp.inner_text("body")
    ok("у ученика в окне нет цифр преподавателя", "🩺 Учень" not in st)

    print("— потери 25 % UDP", flush=True); JR.clear()
    loss(0.25, True)
    try:
        tp.wait_for_timeout(int(22 * 1000)); tp.evaluate("window.sdBox && window.sdBox.flush()"); tp.wait_for_timeout(int(1 * 1000))
        W = [w for e in evs("net") for w in e.get("why") or []]
        ok(f"диагноз при потерях ({sorted(set(W))})", bool(W))
        tt = [l for l in tp.evaluate("sdMeetLog()").split("\n") if "🩺" in l]
        ok(f"подсказка преподавателю показана ({tt[-1:]!r})", bool(tt))
        if not tt: print("   DBG", tp.evaluate("JSON.stringify({hist: sdMeetNet.hist, why: sdMeetNet.why, tipAt: sdMeetNet.tipAt})"), tp.evaluate("sdMeetLog()").split("\n")[-8:])
    finally: loss(0.25, False)

    print("— вкладка ученика свёрнута", flush=True); JR.clear()
    sp.evaluate("Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'hidden' })")
    tp.wait_for_timeout(int(16 * 1000)); tp.evaluate("window.sdBox && window.sdBox.flush()"); tp.wait_for_timeout(int(1 * 1000))
    if 0: print("   NM:", tp.evaluate("JSON.stringify({why: sdMeetNet.why, peer: sdMeetNet.peer, age: Date.now() - sdMeetNet.peerAt, on: sdBox.on()})"))
    W = [w for e in evs("net") for w in e.get("why") or []]
    ok(f"диагноз «вкладка ученика свёрнута» ({sorted(set(W))})", "s:bg" in W)
    sp.evaluate("Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => 'visible' })")

    print("— обрыв звонка", flush=True); JR.clear()
    sp.evaluate("sdMeet.call.peerConnection.close()")
    ok("перезвон", live(sp, 30000) and live(tp, 30000))
    sp.wait_for_function("window.sdMeet.verified === true", timeout=20000)
    tp.wait_for_timeout(int(12 * 1000)); tp.evaluate("window.sdBox && window.sdBox.flush()"); tp.wait_for_timeout(int(1 * 1000))
    if 0: print("   box:", tp.evaluate("JSON.stringify({ok: sdBox.st().ok, hAt: Date.now() - sdBox.st().hAt})"), [r for r in REQ if r[1].startswith("/health")][-3:])
    if 0: print("   FAILS:", [f for f in FAILS if "9010" in str(f)][-6:])
    ok(f"ev drop у преподавателя ({len(evs('drop'))})", len(evs("drop")) >= 1)
    ok(f"ev drop_s от ученика после перезвона ({len(evs('drop_s'))})", len(evs("drop_s")) >= 1)
    if evs("drop_s"): print("   drop_s:", json.dumps(evs("drop_s")[0], ensure_ascii=False)[:300])
    ok("без ошибок JS", not te and not se)
    if te or se: print(te, se)
    tc.close(); sc.close(); br.close()
pub.terminate(); own.terminate(); srv.shutdown()
bad = sum(1 for r in res if r[0] == "✗")
print(f"\nитого: {len(res) - bad}/{len(res)}")
sys.exit(1 if bad else 0)
