# Sprich Meet (04.12): после видеоурока ученик сохраняет пометки с урока — без входа файлом на компьютер, со входом в профиль («Заметки»).
# Стенд — как meet_signal_test.py. python3 tools/signal/test/meet_notes_test.py <хранилище>     SHOT=1 — снимки /tmp/notes_*.png
import os, sys, time, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])

LESSON = next(d for d in sorted(os.listdir(os.path.join(HW, "lessons"))) if os.path.isfile(os.path.join(HW, "lessons", d, "part2.html")))
SHOT = os.environ.get("SHOT")
PUTS = []

def frame_go(pg, path, mn=True):
    pg.evaluate(f"document.querySelector('#mt-site').contentWindow.location.href = '{SITE}{path}'")
    if not mn: time.sleep(2.5); return
    pg.wait_for_function("(() => { try { const w = document.querySelector('#mt-site').contentWindow; return w.location.href.includes('" + path.split("#")[0] + "') && w.document.readyState === 'complete' && !!w.siteMN } catch (e) { return false } })()", timeout=20000)
    time.sleep(1.2)

def add_note(pg, i, text):   # пометка к i-й строке-абзацу страницы в рамке
    return pg.evaluate(f"""(() => {{ const w = document.querySelector('#mt-site').contentWindow, d = w.document;
      const el = [...d.querySelectorAll('.page p, .page li')].filter(e => e.textContent.trim().length > 8)[{i}]; return !!w.siteMN.add(el, {json.dumps(text)}) }})()""")

def student_acc(ctx, nick):  # учётная запись ученика: не преподаватель; get/put Заметок
    def gs(route):
        r = route.request
        if r.method == "POST":
            d = json.loads(r.post_data or "{}")
            if d.get("type") == "put": PUTS.append(d); body = {"ok": True}
            elif d.get("type") == "get": body = {"ok": True, "data": {}}
            elif d.get("type") == "meet" and d.get("act") == "host": body = {"ok": False, "err": "nothost"}
            elif d.get("type") == "me": body = {"ok": True, "nick": nick}
            else: return route.fallback()
            return route.fulfill(status=200, content_type="application/json", body=json.dumps(body), headers={"Access-Control-Allow-Origin": "*"})
        route.fallback()
    ctx.route("https://script.google.com/**", gs)

def lesson(browser, lang, logged):
    title = f"пометки ({lang}, {'со входом' if logged else 'без входа'})"; print("—", title, flush=True)
    KEY.clear(); LIVE.clear(); PUTS.clear(); srv = {"t": OWN, "s": OWN}
    tc, tp, te = mk(browser, False, srv, nick="teach"); sc, sp, se = mk(browser, False, srv)
    if logged: student_acc(sc, "anna"); sp.add_init_script("localStorage.setItem('sd_acc', JSON.stringify({nick: 'anna', tok: 'tok2'}))")
    for pg in (tp, sp): pg.add_init_script(f"localStorage.setItem('wr_ui_l', '{lang}')")
    enter(tp); time.sleep(1.5); enter(sp)
    ok(f"{title}: связь", live(tp) and live(sp))
    sp.wait_for_function("window.sdMeet.verified === true", timeout=20000); time.sleep(1.5)
    frame_go(tp, f"lessons/{LESSON}/part1.html"); frame_go(sp, f"lessons/{LESSON}/part1.html"); time.sleep(2)
    ok(f"{title}: преподаватель оставил пометку", add_note(tp, 1, "Wichtig: Perfekt mit sein"))
    time.sleep(3)
    got = sp.evaluate("Object.keys(localStorage).filter(k => k.startsWith('sd_mn:')).map(k => localStorage[k]).join(' ')")
    ok(f"{title}: пометка преподавателя дошла до ученика", "Perfekt mit sein" in got)
    frame_go(sp, f"lessons/{LESSON}/part2.html"); ok(f"{title}: ученик оставил свою пометку на части 2", add_note(sp, 0, "Ich bin gegangen"))
    frame_go(sp, "words/#/gram", False)                       # ушёл с урока на другую страницу сайта
    tp.evaluate("document.querySelector('.mt-bar [data-a=\"end\"]').click()")
    sp.wait_for_selector(".mt-mn", timeout=15000); time.sleep(.5)
    txt = sp.inner_text(".mt-card"); bad = "ыэёъ" if lang == "uk" else "іїєґ"
    ok(f"{title}: в конце урока — блок «пометки с урока: 2»", "2" in sp.inner_text(".mt-mn b"))
    ok(f"{title}: карточка без букв другого языка", not any(ch in txt.lower() for ch in bad))
    if SHOT: sp.screenshot(path=f"/tmp/notes_end_{lang}_{int(logged)}.png")
    if not logged:
        ok(f"{title}: предлагается файл на компьютер и вход", sp.locator('.mt-mn [data-a="mnsave"]').count() == 1 and sp.locator('.mt-mn [data-a="mnlogin"]').count() == 1)
        with sp.expect_download(timeout=25000) as dl: sp.click('.mt-mn [data-a="mnsave"]')
        f = dl.value.path(); body = open(f, encoding="utf-8").read()
        ok(f"{title}: файл «{dl.value.suggested_filename}»", dl.value.suggested_filename.endswith(".txt"))
        ok(f"{title}: в файле пометки обеих частей", "Perfekt mit sein" in body and "Ich bin gegangen" in body)
        sp.wait_for_selector(".mt-mnok", timeout=5000); ok(f"{title}: отмечено «сохранено»", True)
        # новая пометка после сохранения → снова не сохранено → «Закрыть» спрашивает
        add_note(sp, 2, "Noch eine Notiz"); time.sleep(.5); sp.evaluate("sdMeet && 0");
        sp.click('.mt-card [data-a="close"]'); time.sleep(.5)
        ok(f"{title}: «Закрыть» с несохранённой пометкой — вопрос", sp.locator('[data-a="mnsaveclose"]').count() == 1)
        # закрыть вкладку: обработчик beforeunload просит браузер спросить; остался — карточка с сохранением (сам диалог Chrome здесь не проверяем)
        sp.evaluate("document.querySelector('.mt-back').remove()"); time.sleep(1.3)
        ok(f"{title}: карточку убрали — внизу кнопка «Сохранить пометки»", sp.locator(".mt-savepill").count() == 1)
        asked = sp.evaluate("(() => { const e = new Event('beforeunload', { cancelable: true }); window.dispatchEvent(e); return e.defaultPrevented })()")
        ok(f"{title}: закрытие вкладки — браузер спросит", asked)
        time.sleep(1)
        ok(f"{title}: остался — снова карточка с сохранением", sp.locator(".mt-mn.hi").count() == 1)
        sp.click('.mt-mn [data-a="mnlogin"]'); time.sleep(1.4)
        ok(f"{title}: «Войти» — карточка уступает окну входа, внизу кнопка", sp.locator(".mt-back").count() == 0 and sp.locator(".mt-savepill").count() == 1)
        sp.evaluate("document.querySelector('#mt-site').contentWindow.localStorage.setItem('sd_acc', JSON.stringify({nick: 'olha', tok: 'tok3'}))"); time.sleep(1.2)
        try: sp.wait_for_selector(".mt-mn .mt-mnok", timeout=15000); auto = True    # 05.12: вошёл — сохраняется в профиль сам
        except Exception: auto = False
        ok(f"{title}: вошёл — сохранилось в профиль само", auto and sp.locator('.mt-mn [data-a="mnlogin"]').count() == 0)
    else:
        sp.wait_for_selector(".mt-mnok", timeout=20000); txt = sp.inner_text(".mt-card")       # 05.12: со входом — в профиль само, без кнопки
        ok(f"{title}: сохранено в профиль само, не файлом", sp.locator('.mt-mn [data-a="mnsave"]').count() == 0 and sp.locator('.mt-mn [data-a="mnlogin"]').count() == 0 and ("профил" in txt or "профіл" in txt))
        notes = [json.loads(p["data"]) for p in PUTS if p.get("key") == "notes"]
        items = notes[-1]["items"] if notes else []
        ok(f"{title}: Заметки ушли в профиль (обе пометки)", any("Perfekt mit sein" in n.get("t", "") for n in items) and any("Ich bin gegangen" in n.get("t", "") for n in items))
        sp.click('.mt-card [data-a="close"]'); time.sleep(1.5)
        ok(f"{title}: сохранено — «Закрыть» сразу закрывает", "meet.html" not in sp.url)
    ok(f"{title}: у преподавателя блока пометок нет", tp.locator(".mt-mn").count() == 0)
    ok(f"{title}: без ошибок JS", not te and not se)
    if te or se: print(te, se)
    tc.close(); sc.close()

pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = own_up()
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
         "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
    for a in (os.environ.get("ONLY") or "uk0,ru1,ru0,uk1").split(","): lesson(br, a[:2], a[2] == "1")
    br.close()
pub.terminate(); own.terminate()
bad = sum(1 for r in res if r[0] == "✗")
print(f"\nитого: {len(res) - bad}/{len(res)}")
sys.exit(1 if bad else 0)
