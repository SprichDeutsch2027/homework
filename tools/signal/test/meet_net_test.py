# Sprich Meet (16.12): видеосвязь при плохой сети — настоящие потери и обрывы UDP (iptables), настоящий TURN (coturn, TCP).
# Нужно: root, iptables с модулем statistic, coturn (apt-get install coturn), `npm i peer@1` в /tmp/ref, Google Chrome.
# python3 tools/signal/test/meet_net_test.py <хранилище>   (NORED=1 — без RED, для сравнения; ONLY=loss,cut,udp,sig,data — выбор)
import os, sys, time, json, subprocess
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])

FAKE_TURN = [{"urls": ["turn:127.0.0.1:3478?transport=udp", "turn:127.0.0.1:3478?transport=tcp"], "username": "u", "credential": "c"}]
KEEP = ["-m", "multiport", "!", "--ports", "20000:20100,53,5353"]          # «интернет» между TURN и собеседником не трогаем
def ipt(op, *spec): subprocess.run(["iptables", op, "OUTPUT", "-p", "udp"] + KEEP + list(spec) + ["-j", "DROP"], check=True)
LOSS = lambda p: ["-m", "statistic", "--mode", "random", "--probability", str(p)]
TCPX = ["-p", "tcp", "-m", "multiport", "--ports", "3478,9001,9002", "-j", "DROP"]
def full(on):
    if on: ipt("-A"); subprocess.run(["iptables", "-A", "OUTPUT"] + TCPX, check=True)
    else: ipt_clear()
def ipt_clear():
    while subprocess.run(["iptables", "-D", "OUTPUT"] + TCPX, capture_output=True).returncode == 0: pass
    while subprocess.run(["iptables", "-D", "OUTPUT", "-p", "udp"] + KEEP + ["-j", "DROP"], capture_output=True).returncode == 0: pass
    for p in (0.05, 0.15, 0.3):
        while subprocess.run(["iptables", "-D", "OUTPUT", "-p", "udp"] + KEEP + LOSS(p) + ["-j", "DROP"], capture_output=True).returncode == 0: pass

SNAP = """(async () => { const c = sdMeet.call; if (!c || !c.peerConnection) return { cid: null, live: !!sdMeet.live };
  const pc = c.peerConnection, r = await pc.getStats(), o = { cid: c.connectionId, live: !!sdMeet.live, ver: !!sdMeet.verified, st: pc.connectionState, lv: (c._ad || {}).lv || 0, lc: {} };
  r.forEach(x => {
    if (x.type === 'inbound-rtp' && x.kind === 'audio') Object.assign(o, { aRecv: x.packetsReceived || 0, conc: x.concealedSamples || 0, tot: x.totalSamplesReceived || 0 });
    if (x.type === 'inbound-rtp' && x.kind === 'video') Object.assign(o, { vW: x.frameHeight || 0, fz: x.freezeCount || 0, fzD: x.totalFreezesDuration || 0 });
    if (x.type === 'transport' && x.selectedCandidatePairId) o.pair = x.selectedCandidatePairId;
    if (x.type === 'candidate-pair') o.lc['p:' + x.id] = x.localCandidateId;
    if (x.type === 'local-candidate') o.lc[x.id] = x.candidateType + '/' + (x.relayProtocol || x.protocol) });
  o.path = o.pair ? (o.lc[o.lc['p:' + o.pair]] || '') : ''; delete o.lc; delete o.pair; return o })()"""

def watch(tp, sp, secs, label):
    """выборки раз в 0,25 с: самая длинная пауза звука у каждого, доля «додуманного» звука, зависания видео, переподключения"""
    st = {k: {"gap": 0.0, "last": None, "lastAt": time.time(), "cids": set(), "c0": None, "t0": None, "fz0": None, "pz": set(), "lv": set(), "path": set(), "conc": 0, "tot": 0, "fz": 0, "fzD": 0} for k in ("t", "s")}
    end = time.time() + secs
    while time.time() < end:
        for k, pg in (("t", tp), ("s", sp)):
            try: o = pg.evaluate(SNAP)
            except Exception: continue
            d = st[k]; now = time.time()
            if o.get("cid"): d["cids"].add(o["cid"])
            if o.get("path"): d["path"].add(o["path"])
            d["lv"].add(o.get("lv", 0))
            a = o.get("aRecv")
            if a is not None and (d["last"] is None or a > d["last"] or o["cid"] != d.get("cid")):
                d["gap"] = max(d["gap"], now - d["lastAt"]); d["lastAt"] = now; d["last"] = a
            if o.get("cid") != d.get("cid"):                         # новый звонок — счётчики заново
                d["cid"] = o.get("cid"); d["c0"] = (o.get("conc", 0), o.get("tot", 0)); d["fz0"] = (o.get("fz", 0), o.get("fzD", 0))
            if d["c0"] and o.get("tot") is not None:
                d["conc"] = d.get("concAcc", 0) + o["conc"] - d["c0"][0]; d["tot"] = d.get("totAcc", 0) + o["tot"] - d["c0"][1]
                d["fz"] = d.get("fzAcc", 0) + o.get("fz", 0) - d["fz0"][0]; d["fzD"] = d.get("fzDAcc", 0) + o.get("fzD", 0) - d["fz0"][1]
        time.sleep(0.25)
    for k in st:
        d = st[k]; d["gap"] = max(d["gap"], time.time() - d["lastAt"])
    out = {}
    for k, d in st.items():
        out[k] = {"gap": round(d["gap"], 1), "conc": round(100 * d["conc"] / d["tot"], 1) if d["tot"] else None, "redial": len(d["cids"]) - 1,
                  "fz": d["fz"], "fzD": round(d["fzD"], 1), "lv": sorted(d["lv"]), "path": sorted(d["path"])}
    print(f"   {label}: преподаватель слышит — пауза звука ≤ {out['t']['gap']} с, додумано {out['t']['conc']} %; ученик слышит — пауза ≤ {out['s']['gap']} с, додумано {out['s']['conc']} %;"
          f" переподключений {out['s']['redial']}; ступени у преподавателя {out['t']['lv']}, у ученика {out['s']['lv']}; зависаний видео у ученика {out['s']['fz']} ({out['s']['fzD']} с); путь {out['s']['path']}", flush=True)
    return out

def flow(sp, tp, old, secs):
    """новый звонок (не old) на связи, преподаватель проверен, и звук реально идёт в обе стороны"""
    end = time.time() + secs; prev = {}
    while time.time() < end:
        a, b = sp.evaluate(SNAP), tp.evaluate(SNAP)
        if a.get("cid") and a["cid"] != old and a.get("st") == "connected" and a.get("ver"):
            if prev.get("a") is not None and a.get("aRecv", 0) > prev["a"] and b.get("aRecv", 0) > prev["b"] and b.get("cid") == a["cid"]: return True
            prev = {"a": a.get("aRecv", 0), "b": b.get("aRecv", 0)}
        time.sleep(0.1)
    return False

def conn(pg, ms=25000):
    try: pg.wait_for_function("window.sdMeet && sdMeet.live && sdMeet.verified !== false && sdMeet.call && sdMeet.call.peerConnection && sdMeet.call.peerConnection.connectionState === 'connected'", timeout=ms); return True
    except Exception: return False

def run(browser):
    title = "плохая сеть" + (" (без RED)" if os.environ.get("NORED") else ""); print("—", title, flush=True)
    only = set((os.environ.get("ONLY") or "loss,cut,udp,sig,data").split(","))
    KEY.clear(); LIVE.clear(); srv = {"t": OWN, "s": OWN}
    tc, tp, te = mk(browser, False, srv, nick="teach"); sc, sp, se = mk(browser, True, srv)
    if os.environ.get("NORED"):
        for c in (tc, sc): c.add_init_script("localStorage.setItem('sd_meet_nored', '1')")
    enter(tp); time.sleep(1.5); enter(sp)
    sp.wait_for_function("window.sdMeet && sdMeet.verified === true", timeout=30000)
    ok(f"{title}: связь", conn(sp) and live(tp)); time.sleep(3)
    base = watch(tp, sp, 8, "обычная сеть")
    ok(f"{title}: обычная сеть — звук без пауз", base["t"]["gap"] < 0.8 and base["s"]["gap"] < 0.8)

    if "loss" in only:
        for p, gmax, rmax in ((0.05, 0.8, 0), (0.15, 1.0, 0), (0.30, 1.5, 0)):
            ipt("-A", *LOSS(p)); r = watch(tp, sp, 30, f"потери {int(p*100)} % в обе стороны"); ipt_clear()
            ok(f"{title}: потери {int(p*100)} % — звонок не рвётся (переподключений {r['s']['redial']})", r["s"]["redial"] <= rmax)
            ok(f"{title}: потери {int(p*100)} % — звук без пауз длиннее {gmax} с (у ученика {r['s']['gap']}, у преподавателя {r['t']['gap']})", r["s"]["gap"] <= gmax and r["t"]["gap"] <= gmax)
            if p >= 0.30: ok(f"{title}: потери {int(p*100)} % — видео уменьшилось у обоих ({r['t']['lv']}, {r['s']['lv']})", max(r["t"]["lv"]) >= 1 and max(r["s"]["lv"]) >= 1)
            ok(f"{title}: потери {int(p*100)} % — видео у ученика не зависает дольше 2 с ({r['s']['fz']} зависаний, {r['s']['fzD']} с)", r["s"]["fzD"] <= 2)
            time.sleep(1)
        r = watch(tp, sp, 45, "сеть снова хорошая")
        ok(f"{title}: сеть наладилась — качество возвращается вверх ({r['t']['lv']}, {r['s']['lv']})", min(r["t"]["lv"]) < max(r["t"]["lv"]) or max(r["t"]["lv"]) == 0)

    if "cut" in only:
        old = sp.evaluate("sdMeet.call.connectionId")
        ipt("-A"); time.sleep(1.5); ipt_clear(); r = watch(tp, sp, 6, "обрыв на 1,5 с")
        ok(f"{title}: мелкий обрыв 1,5 с — без переподключения, звук сам вернулся", sp.evaluate("sdMeet.call.connectionId") == old and r["s"]["gap"] < 0.8)
        old = sp.evaluate("sdMeet.call.connectionId")
        full(True); time.sleep(8); full(False); t0 = time.time()       # интернета нет совсем (и знакомства тоже) 8 с
        up = flow(sp, tp, old, 30); d = time.time() - t0
        ok(f"{title}: полный обрыв 8 с (нет ни интернета, ни знакомства) — звук снова через {d:.1f} с после возвращения сети", up and d < 6)
        r = watch(tp, sp, 6, "после обрыва 6 с")
        ok(f"{title}: после обрыва звук идёт", r["s"]["gap"] < 0.8 and r["t"]["gap"] < 0.8)

    if "udp" in only:
        sp.evaluate("sdMeet.failN = 0"); old = sp.evaluate("sdMeet.call.connectionId")
        ipt("-A"); t0 = time.time()                                    # Wi-Fi, где UDP закрыт: пробиться можно только через TURN по TCP
        up = flow(sp, tp, old, 30); d = time.time() - t0
        time.sleep(1); path = sp.evaluate(SNAP).get("path", "")
        ok(f"{title}: UDP закрыт посреди урока — звук снова через {d:.1f} с, через TURN (путь {path})", up and d < 4)                  # путь — через TURN (свой по TCP или TURN собеседника)
        r = watch(tp, sp, 12, "только TURN по TCP")
        ok(f"{title}: через TURN звук без пауз", r["s"]["gap"] < 0.8 and r["t"]["gap"] < 0.8)
        ipt_clear(); time.sleep(2)

    if "sig" in only:
        # у преподавателя сменилась сеть «тихо»: соединение с сервером знакомства висит (сообщения пропадают), путь звонка умер
        sp.evaluate("sdMeet.failN = 0")
        sp.wait_for_function("window.sdMeet && sdMeet.verified === true", timeout=20000)
        tp.evaluate("""Object.values(sdMeet.peers).forEach(p => { const w = p.socket && p.socket._socket; if (w) { w.onmessage = null; w.send = () => { } } })""")
        FZ = """(() => { const pc = sdMeet.call.peerConnection, g = pc.getStats.bind(pc); let fz = null; pc.getStats = async (...a) => { const r = await g(...a), m = new Map(); r.forEach((v, k) => { const x = Object.assign({}, v); if (x.type === 'inbound-rtp') { fz = fz || {}; if (fz[k] === undefined) fz[k] = x.packetsReceived; x.packetsReceived = fz[k] } m.set(k, x) }); return m } })()"""
        old = sp.evaluate("sdMeet.call.connectionId"); t0 = time.time()
        tp.evaluate(FZ); sp.evaluate(FZ)                                 # путь звонка умер у обоих (пакеты не приходят)
        sp.evaluate("dispatchEvent(new Event('online'))")               # у ученика об этом сообщила сеть; у преподавателя — нет
        up = flow(sp, tp, old, 30); d = time.time() - t0
        ok(f"{title}: у преподавателя «висело» соединение со знакомством — звук снова через {d:.1f} с", up and d < 5.5)

    if "data" in only:
        # канал урока умер, а видео живо: новый канал, проверка преподавателя, страница снова доходит
        sp.wait_for_function("window.sdMeet && sdMeet.verified === true", timeout=20000); time.sleep(2)
        cid = sp.evaluate("sdMeet.call.connectionId"); d0 = sp.evaluate("sdMeet.conn && sdMeet.conn.connectionId")
        sp.evaluate("sdMeet.conn.peerConnection.close()"); t0 = time.time()
        try: sp.wait_for_function(f"sdMeet.conn && sdMeet.conn.connectionId !== '{d0}' && sdMeet.conn.open && !sdMeet.conn._unv", timeout=20000); dd = time.time() - t0
        except Exception: dd = 99
        ok(f"{title}: канал урока умер у ученика — открыт заново и проверен за {dd:.1f} с, видео не трогали", dd < 8 and sp.evaluate("sdMeet.call.connectionId") == cid and sp.evaluate("sdMeet.verified"))
        tp.evaluate("sdMeet.sPage = null"); sp.evaluate("history.replaceState(null, '', location.href); window.__x = 1")
        sp.evaluate("sdMeet.conn.send({ t: 'pg', u: '/homework/x.html', ti: 'проверка' })"); time.sleep(1.5)
        ok(f"{title}: по новому каналу страница ученика доходит до преподавателя", (tp.evaluate("sdMeet.sPage && sdMeet.sPage.ti") or "") == "проверка")
        d1 = sp.evaluate("sdMeet.conn.connectionId"); tp.evaluate("sdMeet.conn.peerConnection.close()"); t0 = time.time()
        try: sp.wait_for_function(f"sdMeet.conn && sdMeet.conn.connectionId !== '{d1}' && sdMeet.conn.open && !sdMeet.conn._unv", timeout=25000); dd = time.time() - t0
        except Exception: dd = 99
        ok(f"{title}: канал урока умер у преподавателя — ученик открыл заново за {dd:.1f} с", dd < 12 and sp.evaluate("sdMeet.call.connectionId") == cid)
        ok(f"{title}: ученик не считает преподавателя поддельным", sp.evaluate("sdMeet.verified") is True and not sp.evaluate("!!document.querySelector('.mt-over')"))

    ok(f"{title}: без ошибок JS", not te and not se)
    if te or se: print(te[:5], se[:5])
    tc.close(); sc.close()

ipt_clear()
turn = subprocess.Popen(["turnserver", "-n", "--listening-ip=127.0.0.1", "--listening-port=3478", "--relay-ip=127.0.0.1", "--min-port=20000", "--max-port=20100",
                         "--lt-cred-mech", "--user=u:c", "--realm=test", "--no-tls", "--no-dtls", "--allow-loopback-peers", "--no-cli", "--log-file=stdout"],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = own_up()
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
             "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
        run(br); br.close()
finally:
    ipt_clear(); pub.terminate(); own.terminate(); turn.terminate()
bad = sum(1 for r in res if r[0] == "✗")
print(f"\nитого: {len(res) - bad}/{len(res)}")
sys.exit(1 if bad else 0)
