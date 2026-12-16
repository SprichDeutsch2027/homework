# Sprich Meet (16.12): страница без перезагрузки переживает пропажу серверов знакомства и смену адреса своего сервера; журнал связи.
# python3 tools/signal/test/meet_heal_test.py <хранилище>   (нужен `npm i peer@1` в /tmp/ref)
import os, sys, time, json, subprocess
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])
ST = "JSON.stringify({ st: ((document.querySelector('.mt-stx') || {}).textContent || ''), live: !!sdMeet.live, cid: sdMeet.call && sdMeet.call.connectionId, peers: Object.entries(sdMeet.peers || {}).filter(([k, p]) => p.open).map(([k]) => k).join(), kinds: (sdMeet.kinds || []).join() })"
st = lambda pg: json.loads(pg.evaluate(ST))
def wait(cond, secs):
    t0 = time.time()
    while time.time() - t0 < secs:
        if cond(): return time.time() - t0
        time.sleep(0.5)
    return None
def pub_up(port=9002):
    return subprocess.Popen(["node", "-e", f'require("peer").PeerServer({{port: {port}, host: "127.0.0.1", path: "/"}})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def own_at(port):
    p = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT=str(port)), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1); return p

def run(browser):
    global pub, own
    title = "восстановление"; print("—", title, flush=True)
    KEY.clear(); LIVE.clear(); srv = {"t": OWN, "s": OWN}
    tc, tp, te = mk(browser, False, srv, nick="teach"); sc, sp, se = mk(browser, True, srv)
    tc.grant_permissions(["clipboard-read", "clipboard-write"], origin="http://localhost:8123")
    enter(tp); time.sleep(1.5); enter(sp)
    ok(f"{title}: связь", live(tp) and live(sp)); sp.wait_for_function("window.sdMeet.verified === true", timeout=20000)
    cid = st(sp)["cid"]

    # свой сервер выключился, потом поднялся на другом адресе (новый туннель) — страница сама находит новый адрес
    own.terminate(); own = own_at(9003); srv["t"] = srv["s"] = "127.0.0.1:9003"
    d = wait(lambda: "o" in st(tp)["peers"] and "o" in st(sp)["peers"], 60)
    ok(f"{title}: свой сервер сменил адрес — страница сама переключилась ({'%.0f с' % d if d else 'нет'})", d is not None)
    ok(f"{title}: звонок при этом не прерывался", st(sp)["cid"] == cid and st(sp)["live"] and st(tp)["live"])

    # оба сервера знакомства пропали на 20 с — «нет связи», потом сами вернулись, без перезагрузки; звонок идёт
    own.terminate(); pub.terminate(); time.sleep(20)
    a = st(tp); print("   без серверов:", a)
    ok(f"{title}: оба сервера пропали — звонок всё равно идёт (видео напрямую)", st(sp)["cid"] == cid and st(sp)["live"])
    pub = pub_up(); own = own_at(9003)
    d = wait(lambda: st(tp)["peers"] and st(sp)["peers"], 30)
    ok(f"{title}: серверы вернулись — страница сама восстановила знакомство за {('%.0f с' % d) if d else 'нет'}", d is not None and d < 25)
    d2 = wait(lambda: "o" in st(tp)["peers"], 30)
    ok(f"{title}: и свой сервер снова первым", d2 is not None)

    # без звонка: преподаватель ждёт, а серверы пропадают и возвращаются — статус «нет связи» сам уходит
    sc.close(); wait(lambda: not st(tp)["live"], 15)
    own.terminate(); pub.terminate(); time.sleep(12)
    a = st(tp); print("   ждёт, без серверов:", a)
    pub = pub_up(); own = own_at(9003)
    d = wait(lambda: st(tp)["peers"] and "Немає" not in st(tp)["st"], 30)
    ok(f"{title}: преподаватель ждёт — «нет связи» ушло само за {('%.0f с' % d) if d else 'нет'} (сейчас «{st(tp)['st']}»)", d is not None)
    sc, sp, se2 = mk(browser, True, srv); tp.evaluate("sessionStorage.removeItem('sd_meet_lock_' + sdMeet.code)"); enter(sp)
    ok(f"{title}: ученик снова может прийти", live(sp, 30000) and live(tp))

    # журнал связи и версия в окошке качества
    tp.eval_on_selector('.mt-bar [data-a="q"]', 'e => e.click()'); time.sleep(0.5)
    v = tp.evaluate("(document.querySelector('.mt-qv small') || {}).textContent")
    got = []; tp.on("dialog", lambda dg: (got.append(dg.default_value), dg.dismiss()))
    tp.eval_on_selector('.mt-qv [data-a="mlog"]', 'e => e.click()'); time.sleep(0.8)
    clip = (got[0] if got else "") or tp.evaluate("navigator.clipboard.readText().catch(() => '')")   # в стенде клик скриптом — не жест пользователя: буфер закрыт, журнал — в окне prompt
    print("   журнал (конец):\n     " + "\n     ".join(clip.splitlines()[-8:]))
    ok(f"{title}: в окошке качества версия ({v})", bool(v) and v.startswith("v") and v[1:].isdigit())
    ok(f"{title}: «Скопировать журнал связи» — в буфере журнал ({len(clip.splitlines())} строк)", "страница, v" in clip and "открыт" in clip and "восстанавливаю" in clip)
    ok(f"{title}: без ошибок JS", not te and not se and not se2)
    if te or se or se2: print(te[:3], se[:3], se2[:3])
    tc.close(); sc.close()

pub = pub_up(); own = own_up()
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
             "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
        run(br); br.close()
finally:
    pub.terminate(); own.terminate()
bad = sum(1 for r in res if r[0] == "✗")
print(f"\nитого: {len(res) - bad}/{len(res)}")
sys.exit(1 if bad else 0)
