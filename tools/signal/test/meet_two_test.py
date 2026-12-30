# Sprich Meet (05.12): 👥 два ученика в одной комнате — преподаватель (ноутбук) и два ученика (телефоны), Chrome с фейковой камерой.
# Сервер знакомства — наш server.js на 127.0.0.1:9002 (как «общий»), Code.gs — имитация из meet_signal_test.py.
# python3 tools/signal/test/meet_two_test.py <хранилище>      SHOT=1 — снимки /tmp/two_*.png
import os, sys, time, subprocess
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])
SHOT = os.environ.get("SHOT")

def pub_up():
    p = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9002"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0); return p

def tile(pg): return pg.evaluate("(() => { const w = document.querySelector('.mt-two'), v = w && w.querySelector('video'); return !!(w && !w.hidden && v && v.srcObject && v.videoWidth > 0) })()")
def wait_tile(pg, want=True, ms=30000):
    end = time.time() + ms / 1000
    while time.time() < end:
        if tile(pg) == want: return True
        pg.wait_for_timeout(500)
    return False

def run(br, two):
    title = "две ученика" if two else "одна ученица (как раньше)"; print("—", title, flush=True); KEY.clear(); LIVE.clear()
    srv = {"t": "", "s": ""}
    tc, tp, te = mk(br, False, srv, nick="teach")
    s1c, s1, e1 = mk(br, True, srv); s2c, s2, e2 = mk(br, True, srv)
    tp.goto(SITE + "meet.html#" + CODE); tp.wait_for_selector("#mt-two2", timeout=20000)
    ok(f"{title}: у преподавателя перед уроком — галочка «Два учня»", tp.locator("#mt-two2").count() == 1)
    if two: tp.eval_on_selector("#mt-two2", 'e => { e.checked = true; e.dispatchEvent(new Event("change", { bubbles: true })) }')
    tp.eval_on_selector('.mt-big[data-a="join"]', 'e => e.click()'); tp.wait_for_selector(".mt-dock", timeout=15000)
    ok(f"{title}: отметка комнаты сохранилась у преподавателя", tp.evaluate("JSON.parse(localStorage.getItem('sd_meet_two') || '[]').includes('%s')" % CODE) == two)
    enter(s1); ok(f"{title}: ученик 1 на связи", live(s1) and live(tp))
    s1.wait_for_function("window.sdMeet.verified === true", timeout=20000)
    enter(s2); s2.wait_for_timeout(6000)
    if two:
        s2.wait_for_function("window.sdMeet.live === true", timeout=25000)
        ok(f"{title}: ученик 2 вошёл без «Пустить»", tp.locator(".mt-knock").count() == 0)
        try: s2.wait_for_function("window.sdMeet.verified === true", timeout=20000); v2 = True
        except Exception: v2 = False
        ok(f"{title}: ученик 2 проверил подпись преподавателя", v2)
        ok(f"{title}: преподаватель видит ученика 2 в окошке", wait_tile(tp))
        ok(f"{title}: преподаватель по-прежнему видит ученика 1", video_ok(tp))
        ok(f"{title}: ученик 1 видит ученика 2 (через преподавателя)", wait_tile(s1))
        ok(f"{title}: ученик 2 видит ученика 1", wait_tile(s2))
        time.sleep(4)   # 05.12: пересылка между учениками — не выше «Эконома» (250 кбит/с), звук преподавателя — с высоким приоритетом
        rb = tp.evaluate("['a', 'b'].map(k => { const c = sdMeet.rel[k], s = c && c.peerConnection && c.peerConnection.getSenders().find(x => x.track && x.track.kind === 'video'); return s ? s.getParameters().encodings[0].maxBitrate || 0 : -1 })")
        ok(f"{title}: пересылка между учениками — 250 кбит/с ({rb})", rb == [250000, 250000])
        ok(f"{title}: своё видео ученикам — 700 кбит/с", tp.evaluate("[sdMeet.call, sdMeet.B.call].map(c => c.peerConnection.getSenders().find(x => x.track && x.track.kind === 'video').getParameters().encodings[0].maxBitrate)") == [700000, 700000])
        ok(f"{title}: ученик 2 видит преподавателя", video_ok(s2))
        ok(f"{title}: подпись окошка у ученика — «Другий учень»", "Другий учень" in s1.inner_text(".mt-two .mt-tag2"))
        ok(f"{title}: звук окошка не выключен", s1.evaluate("!document.querySelector('.mt-two video').muted"))
        if SHOT: tp.screenshot(path="/tmp/two_teacher.png"); s1.screenshot(path="/tmp/two_s1.png"); s2.screenshot(path="/tmp/two_s2.png")
        # «Показать ученику, где я» — уходит обоим
        tp.evaluate("document.querySelector('#mt-site').contentWindow.location.href = '%sindex.html#hw'" % SITE); tp.wait_for_timeout(2500)
        tp.evaluate("window.sdMeet && 0"); tp.eval_on_selector('[data-a="send"]', 'e => e.click()') if tp.locator('[data-a="send"]').is_visible() else tp.evaluate("void 0")
        # 29.12: преподаватель открыл другую Часть того же урока — оба ученика переходят следом без галочки «Вести за собой»
        fr = "document.querySelector('#mt-site').contentWindow.location"
        def at(pg, u, ms=30000):
            try: pg.wait_for_function(fr + ".pathname.endsWith('%s')" % u, timeout=ms); return True
            except Exception: return False
        les = "lessons/be24_U14_A2_2026-12-28/"
        tp.evaluate(fr + ".href = '%s'" % (SITE + les + "part1.html")); tp.wait_for_timeout(8000)   # с главной в урок ученика ведёт прежний autoShow
        tp.evaluate(fr + ".href = '%s'" % (SITE + les + "part2.html"))
        ok(f"{title}: другая Часть — оба ученика следом", at(s1, "part2.html") and at(s2, "part2.html"))
        tp.evaluate(fr + ".href = '%snotes.html'" % SITE); tp.wait_for_timeout(6000)
        ok(f"{title}: «Вести за собой» включена сама, заметки — оба следом", at(s1, "notes.html") and at(s2, "notes.html"))      # 30.12
        tp.evaluate("document.querySelector('.mt-lead input').click()"); tp.evaluate(fr + ".href = '%sstats.html'" % SITE); tp.wait_for_timeout(6000)
        ok(f"{title}: галочку снял — ученики на месте", at(s1, "notes.html", 500) and at(s2, "notes.html", 500))
        tp.evaluate("document.querySelector('.mt-lead input').click()")
        # третий — только через «Пустить»
        s3c, s3, e3 = mk(br, True, srv); enter(s3)
        try: tp.wait_for_selector(".mt-knock", timeout=20000); kn = True
        except Exception: kn = False
        ok(f"{title}: третье устройство — только по «Пустити»", kn)
        if kn: tp.eval_on_selector('.mt-knock [data-k="0"]', 'e => e.click()')
        try: s3.wait_for_function("window.sdMeet.ended === true", timeout=15000); dn = True
        except Exception: dn = False
        ok(f"{title}: «Ні» — третьего не пустили", dn)
        s3c.close()
        # ученик 2 вышел
        s2.eval_on_selector('[data-a="end"]', 'e => e.click()'); tp.wait_for_timeout(3000)
        ok(f"{title}: ученик 2 вышел — окошко у преподавателя закрылось", wait_tile(tp, False, 15000))
        ok(f"{title}: и у ученика 1 тоже", wait_tile(s1, False, 15000))
        ok(f"{title}: урок с учеником 1 идёт дальше", live(s1, 3000) and video_ok(s1))
        # ученик 2 вернулся
        s2.eval_on_selector('[data-a="back"]', 'e => e.click()'); s2.wait_for_selector('.mt-big[data-a="join"]', timeout=10000); s2.eval_on_selector('.mt-big[data-a="join"]', 'e => e.click()')
        ok(f"{title}: ученик 2 вернулся — снова видят друг друга", wait_tile(tp) and wait_tile(s1, True, 40000) and wait_tile(s2, True, 40000))
        # конец урока
        tp.eval_on_selector('[data-a="end"]', 'e => e.click()')
        try: s1.wait_for_function("window.sdMeet.ended === true", timeout=15000); s2.wait_for_function("window.sdMeet.ended === true", timeout=15000); en = True
        except Exception: en = False
        ok(f"{title}: «Завершити урок» — урок закончен у обоих учеников", en)
    else:
        try: tp.wait_for_selector(".mt-knock", timeout=15000); kn = True
        except Exception: kn = False
        ok(f"{title}: второе устройство — «Пустити» (как раньше)", kn)
        ok(f"{title}: окошка второго ученика нет", not tile(tp))
        if SHOT: tp.screenshot(path="/tmp/two_knock.png")
        ok(f"{title}: в вопросе — что это может быть тот же ученик", "той самий учень" in tp.inner_text(".mt-knock"))
        # 24.12: урок закончен — устройство первого ученика забыто: следующий ученик в той же комнате и вкладке входит без «Пустить»
        s2.goto(SITE + "nf.html")
        tp.eval_on_selector('[data-a="end"]', 'e => e.click()'); s1.wait_for_function("window.sdMeet.ended === true", timeout=15000); tp.wait_for_timeout(1500)
        tp.eval_on_selector('[data-a="back"]', 'e => e.click()'); tp.wait_for_selector('.mt-big[data-a="join"]', timeout=10000); tp.eval_on_selector('.mt-big[data-a="join"]', 'e => e.click()'); tp.wait_for_selector(".mt-dock", timeout=15000)
        enter(s2); ok(f"{title}: следующий урок — другой ученик на связи без «Пустить»", live(s2) and live(tp) and tp.locator(".mt-knock").count() == 0)
        s1.goto(SITE + "nf.html"); enter(s1)
        try: tp.wait_for_selector(".mt-knock", timeout=15000); kn = True
        except Exception: kn = False
        ok(f"{title}: во время урока другое устройство по-прежнему только по «Пустить»", kn)
    errs = te + e1 + e2
    ok(f"{title}: без ошибок JS", not errs)
    if errs: print(errs[:6])
    for c in (tc, s1c, s2c): c.close()

pp = pub_up()
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--disable-features=LocalNetworkAccessChecks"])
        run(br, True); run(br, False)
        br.close()
finally:
    pp.terminate()
bad = sum(1 for r in res if r[0] == "✗")
print(f"\nитого: {len(res) - bad}/{len(res)}")
sys.exit(1 if bad else 0)
