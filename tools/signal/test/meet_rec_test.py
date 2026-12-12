# 12.12: Sprich Meet — 🎮 игровой режим вместе (mn.js {op: "gm"}), 🎤 ответ голосом у собеседника, 🎙 запись голоса ученика преподавателем (HANDOFF §72–73).
# Стенд — как meet_signal_test.py (нужен `npm i peer@1` в /tmp/ref). python3 tools/signal/test/meet_rec_test.py <хранилище>   LESSON=de29_U12_A1_2026-12-12
import os, sys, time, json, base64
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])
LESSON = os.environ.get("LESSON") or "de29_U12_A1_2026-12-12"
P1, P3 = f"lessons/{LESSON}/part1.html", f"lessons/{LESSON}/part3.html"
W = "document.querySelector('#mt-site').contentWindow"
REC = []
FAKE_SR = """window.__say=''; class FakeSR { start(){ const me=this; setTimeout(()=>{ const r=[{transcript: window.__say}]; r.isFinal=true; me.onresult({resultIndex:0, results:[r]}); me.onend() }, 150) } stop(){} }
window.SpeechRecognition = FakeSR; window.webkitSpeechRecognition = FakeSR;"""

def frame_go(pg, path):
    pg.evaluate(f"{W}.location.href = '{SITE}{path}'")
    pg.wait_for_function("(() => { try { const w = " + W + "; return w.location.href.includes('" + path.split('?')[0] + "') && w.document.readyState === 'complete' && !!w.siteMN && !!(w.__ia && w.__ia.ready) && !!w.__gm } catch (e) { return false } })()", timeout=20000)
    pg.wait_for_timeout(1800)
def fe(pg, body): return pg.evaluate(f"(() => {{ const w = {W}, d = w.document; {body} }})()")
def gmst(pg): return fe(pg, "return {on: d.documentElement.classList.contains('gm'), cur: (d.querySelector('.page>.ex.gm-show .num')||{}).textContent || ''}")

def run(browser):
    KEY.clear(); LIVE.clear(); srv = {"t": OWN, "s": OWN}
    tc, tp, te = mk(browser, False, srv, nick="teach")
    def gs_rec(route):
        r = route.request
        if r.method == "POST":
            d = json.loads(r.post_data or "{}")
            if d.get("type") == "rec":
                REC.append(d); route.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": True, "n": len(d.get("items", []))}), headers={"Access-Control-Allow-Origin": "*"}); return
        route.fallback()
    tc.route("https://script.google.com/**", gs_rec)
    sc, sp, se = mk(browser, False, srv); sc.add_init_script(FAKE_SR)
    enter(tp); time.sleep(1.5); enter(sp)
    ok("связь", live(tp) and live(sp)); sp.wait_for_function("window.sdMeet.verified === true", timeout=20000); time.sleep(1.5)

    # 🎮 ученик в игровом режиме на 1.2, преподаватель приходит — оказывается там же
    frame_go(sp, P1 + "?play=1"); fe(sp, "w.__gm.go(1); return 1"); sp.wait_for_timeout(1200)
    frame_go(tp, P1); tp.wait_for_timeout(2500)
    a, b = gmst(sp), gmst(tp)
    ok(f"игровой режим: преподаватель пришёл — та же карточка ({a} / {b})", a == b and a["on"] and a["cur"] == "1.2")
    fe(tp, "w.__gm.go(3); return 1"); tp.wait_for_timeout(1800)
    a, b = gmst(sp), gmst(tp); ok(f"преподаватель перешёл на 1.5 — ученик тоже ({a['cur']})", a == b and a["cur"] == "1.5")
    # 🎤 ученик отвечает голосом — у преподавателя слово в пропуске и строка результата
    fe(sp, "w.__say = 'Enkel'; const b = d.querySelector('.page>.ex.gm-show .sd-va-b'); b.click(); return 1"); sp.wait_for_timeout(2500)
    g = fe(tp, "return (d.querySelector('.page>.ex.gm-show .gap.ia-w')||{}).textContent")
    line = fe(tp, "return (d.querySelector('.page>.ex.gm-show .sd-va-r')||{}).textContent || ''")
    ok(f"🎤 ученика — у преподавателя пропуск «{g}» и строка «{line[:40]}»", g == "Enkel" and "Enkel" in line)

    # 🎙 запись: кнопка только у преподавателя, на говорении
    frame_go(tp, P3); frame_go(sp, P3); tp.wait_for_timeout(1500)
    nt = fe(tp, "return d.querySelectorAll('.sd-rec-b').length"); ns = fe(sp, "return d.querySelectorAll('.sd-rec-b').length")
    ok(f"кнопка записи: у преподавателя {nt}, у ученика {ns}", nt >= 8 and ns == 0)
    fe(tp, "w.__gm && w.__gm.mode(false); const b = [...d.querySelectorAll('.page>.ex')].find(e => e.querySelector('.num').textContent === '3.6').querySelector('.sd-rec-b'); b.click(); return 1")
    tp.wait_for_timeout(3500)
    on_t = tp.evaluate("!!document.querySelector('.mt-recpill.on')"); on_s = sp.evaluate("(document.querySelector('.mt-recs')||{}).textContent || ''")
    lab = fe(tp, "return [...d.querySelectorAll('.sd-rec-b.on')].map(b => b.textContent).join('|')")
    ok(f"идёт запись: у преподавателя ● REC и «{lab}», у ученика «{on_s[:30]}»", on_t and "Стоп" in lab or "Стоп" in lab and bool(on_s))
    ok("ученик видит пометку записи", bool(on_s))
    fe(tp, "const b = [...d.querySelectorAll('.page>.ex')].find(e => e.querySelector('.num').textContent === '3.7').querySelector('.sd-rec-b'); b.click(); return 1")   # другая — первая сама останавливается
    tp.wait_for_timeout(2500)
    n_idb = tp.evaluate("window.sdMeetRec.list().then(l => l.length)")
    ok(f"первая запись сохранена (IndexedDB: {n_idb})", n_idb >= 1)
    tp.click(".mt-dock [data-a='end']"); tp.wait_for_timeout(6000)
    ok(f"конец звонка — записи ушли на сервер ({len(REC)} запрос)", len(REC) == 1 and len(REC[0].get("items", [])) == 2)
    if REC:
        it = REC[0]["items"]; sizes = [len(base64.b64decode(x["b64"])) for x in it]
        ok(f"файлы: {[x['file'] for x in it]}, байт {sizes}", all(s > 2000 for s in sizes) and it[0]["ex"] == "3.6" and it[1]["ex"] == "3.7" and REC[0]["tok"] == "tok1")
        with open("/tmp/rec_test_" + it[0]["file"], "wb") as f: f.write(base64.b64decode(it[0]["b64"]))
    sent = tp.evaluate("(document.querySelector('.mt-recblk')||{}).textContent || ''")
    ok(f"карточка конца: «{sent[:60]}»", "✓" in sent)
    left = tp.evaluate("window.sdMeetRec.list().then(l => l.length)"); ok(f"после отправки в IndexedDB пусто ({left})", left == 0)
    ok("ошибок JS нет", not te and not se); print(te[:3], se[:3])
    tc.close(); sc.close()

own = own_up()
pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
         "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights", "--autoplay-policy=no-user-gesture-required"])
    run(br); br.close()
pub.terminate(); own.terminate()
bad = sum(1 for r in res if r[0] == "✗"); print(f"\nитого: {len(res) - bad}/{len(res)}"); sys.exit(1 if bad else 0)
