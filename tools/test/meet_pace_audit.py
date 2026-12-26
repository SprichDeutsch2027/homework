#!/usr/bin/env python3
"""⏱ Подсказка времени (pace.js, 25.12) в видеоуроке на двоих: у преподавателя кнопка на ободке, цвет и «+N», окошко с планом, короткая строка у лишнего упражнения;
у ученика — ничего (файл даже не загружается). Переход в Часть 2 — время Части 1 помнится. Стандартный вид, украинский, другой курс.
Запуск: python3 tools/test/meet_pace_audit.py [репо] [урок] [учитель WxH] [ученик WxH]. Нужны `npm i peer@1` в /tmp/ref, node, playwright. SHOT=1 — снимки /tmp/pace_*.png"""
import os, sys
HW = sys.argv[1] if len(sys.argv) > 1 else "."; SLUG = sys.argv[2] if len(sys.argv) > 2 else "de89_U12_A2_2026-12-24"
A = [sys.argv[0], HW, f"lessons/{SLUG}/part1.html"] + (sys.argv[3:5] if len(sys.argv) > 4 else ["1440x900", "1366x768"]); sys.argv = A
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_box_audit.py"), encoding="utf-8").read(); exec(src[:src.index("import urllib.request")])      # подставной сайт и сервер — общие с meet_box_audit
JS = {"T": [], "S": []}
pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9001"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
BTN = f"[...{F}.document.querySelectorAll('[data-pace]')].find(b => b.getClientRects().length)"
st = lambda pg: pg.evaluate(f"() => {{ const b = {BTN}, R = {F}.SdPace && {F}.SdPace.st(); return {{ b: b ? [b.dataset.pace, b.dataset.pv] : null, st: R && R.st, over: R && R.over, skip: R && R.skip.map(q => q.n), keep: R && R.keep.map(q => q.n) }} }}")
clk = lambda pg, m: pg.evaluate(f"() => {{ window.sdMeetClock.set({m} * 60e3); {F}.SdPace.tick() }}")
go = lambda pg, n: pg.evaluate(f"() => {{ const G = {F}.__gm.groups; {F}.__gm.go(G.findIndex(g => g.num === {json.dumps(n)})) }}")
txtp = lambda pg: pg.evaluate(f"() => {{ const p = {F}.document.querySelector('.sd-gm-pop'); return p && !p.hidden && p.getClientRects().length ? p.innerText : '' }}")
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--autoplay-policy=no-user-gesture-required", "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
        errs = []; tc, sc = mk(br, TW, TH, LES, nick="teach"), mk(br, SW, SH, LES); tp, sp = tc.new_page(), sc.new_page()
        for pg, k in ((tp, "T"), (sp, "S")): pg.on("pageerror", lambda e, k=k: errs.append(k + " " + str(e)[:150])); pg.on("request", lambda r, k=k: JS[k].append(r.url))
        for pg in (tp, sp): pg.goto(SITE + "meet.html#" + CODE); pg.wait_for_selector(".mt-big", timeout=15000); pg.click(".mt-big"); pg.wait_for_timeout(1200)
        tp.wait_for_function("window.sdMeet && window.sdMeet.live === true", timeout=40000); sp.wait_for_function("window.sdMeet && window.sdMeet.live === true && window.sdMeet.verified === true", timeout=40000)
        tp.wait_for_function(f"() => {F}.SdPace && {F}.SdPace.st()", timeout=30000); tp.wait_for_timeout(2500)
        clk(tp, 1); tp.wait_for_timeout(800); z = st(tp); print("  начало:", z); ok(z["b"] and z["b"][0] == z["st"] == "warn" and z["b"][1].startswith("+"), "у преподавателя ⏱ на ободке, жёлтая, «+N»")
        if SHOT: tp.screenshot(path="/tmp/pace_t0.png")
        tp.evaluate(f"() => {BTN}.click()"); tp.wait_for_timeout(500); s = txtp(tp); print("  окно:", " / ".join(s.split("\n"))[:600]); ok("Осталось 59 мин" in s and "Пропустить" in s and "Часть 3" in s, "окошко: сколько осталось, что пропустить, три части")
        r = tp.evaluate(f"() => {{ const q = {F}.document.querySelector('.sd-gm-pop').getBoundingClientRect(); return [q.left, q.top, q.right, q.bottom, {F}.innerWidth, {F}.innerHeight] }}"); ok(r[0] >= 0 and r[1] >= 0 and r[2] <= r[4] + 1 and r[3] <= r[5] + 1, f"окошко целиком на экране {[round(v) for v in r]}")
        if SHOT: tp.screenshot(path="/tmp/pace_t1.png"); sp.screenshot(path="/tmp/pace_s1.png")
        cov = "(sel) => { const F = document.querySelector('#mt-site'), f = F.getBoundingClientRect(), r = F.contentDocument.querySelector(sel).getBoundingClientRect(); return [...document.querySelectorAll('.mt-dock video')].map(e => e.getBoundingClientRect()).filter(v => v.width > 40).some(v => v.left - f.left < r.right - 1 && v.right - f.left > r.left + 1 && v.top - f.top < r.bottom - 1 && v.bottom - f.top > r.top + 1) }"
        ok(not tp.evaluate(cov, ".sd-gm-pop"), "видео не закрывает окошко")
        ok(not txtp(sp), "у ученика окошко не открылось"); tp.evaluate(f"() => {BTN}.click()"); tp.wait_for_timeout(300)
        clk(tp, 1); n = next((x for x in z["skip"] if x[0] == "1"), None) or "1.6"; clk(tp, 20 if n in z["skip"] else 35); go(tp, n); tp.wait_for_timeout(5600); m = tp.evaluate(f"() => {{ const t = {F}.document.querySelector('.sd-pace-t.on'); return t ? t.textContent : '' }}"); ok(n in m and "пропустить" in m, f"открыли {n}: «{m}»"); ok(not tp.evaluate(cov, ".sd-pace-t"), "видео не закрывает строку")
        if SHOT: tp.screenshot(path="/tmp/pace_t2.png")
        ok(sp.evaluate(f"() => {F}.__gm.groups[{F}.__gm.std.cur()].num") == n, "ученик перешёл вместе с преподавателем"); ok(not sp.evaluate(f"() => {F}.document.querySelector('.sd-pace-t')"), "у ученика этой строки нет")
        ids = tp.evaluate("() => Object.keys(sessionStorage).filter(k => k.startsWith('sd_pace_')).map(k => JSON.parse(sessionStorage[k]))"); ok(ids and any(v > .05 for v in ids[0]["s"].values()), f"время упражнений копится {ids and ids[0]['s']}")
        if tp.evaluate(f"() => {F}.__gm.groups.some(g => g.num === '1.9')"):
            go(tp, "1.9"); tp.wait_for_timeout(1000); tp.evaluate(f"() => {{ {F}.SdPace._ld().s['1|1.9'] = 6.05; {F}.SdPace.tick() }}"); tp.wait_for_timeout(500); m = tp.evaluate(f"() => ({F}.document.querySelector('.sd-pace-t.on') || {{}}).textContent || ''"); ok("1.9 идёт уже 6 мин — пора дальше" in m, f"1.9 дольше 6 минут: «{m}»"); ok(not sp.evaluate(f"() => {F}.document.querySelector('.sd-pace-t')"), "у ученика этой строки нет")
            if SHOT: tp.screenshot(path="/tmp/pace_lim.png")
        clk(tp, 57); tp.wait_for_timeout(400); z = st(tp); ok(z["b"][0] == "bad", f"осталось 3 минуты, а мы в Части 1 — красная {z['b']}")
        tp.evaluate(f"() => {{ {F}.location.href = '/homework/lessons/{SLUG}/part2.html' }}"); tp.wait_for_function(f"() => {F}.location.pathname.endsWith('part2.html') && {F}.SdPace && {F}.SdPace.st()", timeout=40000); tp.wait_for_timeout(1500); clk(tp, 25); tp.wait_for_timeout(500); z = st(tp); print("  Часть 2:", z)
        ok(z["b"] and not any(x.startswith("1.") and x != "1.10" for x in z["keep"] + z["skip"]), "в Части 2 — только то, что впереди"); ok(tp.evaluate("() => Object.keys(sessionStorage).filter(k => k.startsWith('sd_pace_')).some(k => Object.keys(JSON.parse(sessionStorage[k]).s).some(x => x.startsWith('1|')))"), "время Части 1 помнится")
        clk(tp, 61); tp.evaluate(f"() => {BTN}.click()"); tp.wait_for_timeout(400); ok("вышло" in txtp(tp), "после часа — «Время урока вышло»"); tp.evaluate(f"() => {BTN}.click()")
        tp.evaluate(f"() => {{ localStorage.setItem('wr_ui_l', 'uk'); {F}.SdPace.tick() }}"); clk(tp, 25); tp.evaluate(f"() => {BTN}.click()"); tp.wait_for_timeout(400); ok("Залишилось" in txtp(tp), "украинский"); tp.evaluate(f"() => {BTN}.click()")
        tp.evaluate("() => localStorage.setItem('wr_ui_l', 'ru')"); tp.evaluate(f"() => {F}.sdStdSet(true)"); tp.wait_for_timeout(2500); b = tp.evaluate(f"() => {{ const b = {BTN}; return b && [b.className, b.dataset.pv] }}"); ok(b and "sds-t" in b[0], f"стандартный вид: ⏱ в списке инструментов {b}")
        tp.evaluate(f"() => {BTN}.click()"); tp.wait_for_timeout(500); ok("Осталось" in txtp(tp) and not tp.evaluate(cov, ".sd-gm-pop"), "стандартный вид: окошко открылось, видео его не закрывает")
        if SHOT: tp.screenshot(path="/tmp/pace_std.png")
        ok(not sp.evaluate(f"() => !!{F}.SdPace") and not any("pace.js" in u or "pace.json" in u for u in JS["S"]), "ученик подсказку не загружает вообще"); ok(any("pace.js" in u for u in JS["T"]), "преподаватель — загружает")
        if errs: ok(False, "JS: " + "; ".join(errs[:4]))
        tc.close(); sc.close(); br.close()
finally: own.terminate(); pub.terminate()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
