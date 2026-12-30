# Sprich Meet (30.12.2026): ученик без входа взял слово в Корзинку (двойной щелчок) — и всё равно переходит за преподавателем.
# Раньше на переходе вставало окно браузера «Покинуть страницу?»; «Отмена» — и ученик до конца урока оставался на прежней Части (de48_U8, 30.12, 18:50).
# Ещё: переход потерялся по дороге — преподаватель отправляет его снова, пока ученик не окажется на месте.
# python3 tools/signal/test/meet_leave_test.py <хранилище> [урок]
import os, sys, time, subprocess
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])
LES = "lessons/" + (sys.argv[2] if len(sys.argv) > 2 else "de48_U8_B1_2026-12-29") + "/"
FR = "document.querySelector('#mt-site').contentWindow"
def go(tp, u): tp.evaluate(FR + ".location.href = '%s'" % (SITE + u))
def at(pg, u, ms=9000):
    try: pg.wait_for_function(FR + ".location.pathname.endsWith('%s')" % u, timeout=ms); return True
    except Exception: return False
pp = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9002"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream", "--disable-features=LocalNetworkAccessChecks"])
        srv = {"t": "", "s": ""}; tc, tp, te = mk(br, False, srv, nick="teach"); sc, sp, se = mk(br, False, srv)
        dlg = []; sp.on("dialog", lambda d: (dlg.append(d.type), d.dismiss()))      # ученик жмёт «Отмена»
        enter(tp); time.sleep(1.5); enter(sp); ok("связь", live(tp) and live(sp)); sp.wait_for_function("window.sdMeet.verified === true", timeout=20000)
        go(tp, LES + "part1.html"); ok("Часть 1: ученик следом", at(sp, "part1.html")); sp.wait_for_timeout(4000)
        # ученик двойным щелчком берёт слово с листа: настоящая мышь внутри рамки
        xy = sp.evaluate("""(() => { const f = document.querySelector('#mt-site'), w = f.contentWindow, d = w.document, R = f.getBoundingClientRect(); const tw = d.createTreeWalker(d.querySelector('.gm-card') || d.body, 4); let n;
          while ((n = tw.nextNode())) { const m = /[A-Za-zÄÖÜäöüß]{4,}/.exec(n.data); if (!m || n.parentElement.closest('[data-nobk],svg')) continue; const r = d.createRange(); r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length); const b = r.getBoundingClientRect();
            if (b.width > 8 && b.top > 60 && b.bottom < w.innerHeight - 10 && d.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2) && n.parentElement.contains(d.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2))) return [R.x + b.x + b.width / 2, R.y + b.y + b.height / 2, m[0]] } return null })()""")
        print("   слово:", xy); sp.mouse.dblclick(xy[0], xy[1]); sp.wait_for_timeout(2500)
        bas = "JSON.parse(localStorage.getItem('sd_basket') || '[]')"
        n = sp.evaluate(bas + ".filter(o => o.ask).length"); ok("слово в Корзинке ученика", n >= 1)
        go(tp, LES + "part2.html"); r = at(sp, "part2.html"); ok(f"Часть 2: ученик следом, без окна браузера (окон: {len(dlg)})", r and not dlg)
        sp.wait_for_timeout(2500); ok("слово осталось в Корзинке", sp.evaluate(bas + ".length") >= 1)
        ok("окно «Слова с прошлой страницы» во время звонка не закрывает урок", sp.evaluate(f"(() => {{ const a = {FR}.document.querySelector('.sask'); return !a || a.hidden }})()"))
        # переход потерялся: первое сообщение «go» до ученика не дошло
        tp.evaluate("(() => { const c = window.sdMeet.conn, s = c.send.bind(c); let lost = 0; c.send = m => { if (m && m.t === 'go' && !lost) { lost = 1; window.__lost = 1; return } return s(m) } })()")
        go(tp, LES + "part3.html"); r = at(sp, "part3.html", 14000); ok("Часть 3: первое сообщение потеряно — ученик всё равно следом", r and tp.evaluate("window.__lost === 1"))
        # ученик сам ушёл на другую страницу — назад его не тянут
        sp.wait_for_timeout(2500)
        sp.evaluate(FR + ".location.href = '%snotes.html'" % SITE); at(sp, "notes.html"); sp.wait_for_timeout(14000); ok("ученик сам открыл заметки — остаётся там", at(sp, "notes.html", 500))
        go(tp, LES + "part1.html"); ok("преподаватель пошёл дальше — ученик следом", at(sp, "part1.html"))
        go(tp, "index.html#hw"); ok("главная — ученик следом", at(sp, "index.html"))
        # быстро туда-обратно
        go(tp, LES + "part1.html"); at(tp, "part1.html"); tp.wait_for_timeout(700); go(tp, LES + "part2.html"); ok("два быстрых перехода — ученик на последнем", at(sp, "part2.html")); sp.wait_for_timeout(9000); ok("…и остаётся на нём", at(sp, "part2.html", 500))
        ok("без ошибок JS", not te and not se)
        if te or se: print(te[:3], se[:3])
        br.close()
finally: pp.terminate()
bad = sum(1 for r in res if r[0] == "✗"); print(f"\nитого: {len(res) - bad}/{len(res)}"); sys.exit(1 if bad else 0)
