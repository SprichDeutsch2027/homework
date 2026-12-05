# 05.12: после видеоурока у ученика со входом пометки, 🧑‍🏫 доска и ✨ AI-доска сами сохраняются в профиль («Заметки») и при новом открытии урока
# (другое устройство) стоят там же; другим людям — гостю, другому ученику, следующему ученику преподавателя в той же вкладке Meet — урок чистый.
# Стенд — как meet_signal_test.py (нужен `npm i peer@1` в /tmp/ref). python3 tools/signal/test/meet_board_profile_test.py <хранилище>   ONLY=uk,ru  SHOT=1
import os, sys, time, json, urllib.parse
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])

LESSON = next(d for d in sorted(os.listdir(os.path.join(HW, "lessons"))) if os.path.isfile(os.path.join(HW, "lessons", d, "part2.html")))
P1 = f"lessons/{LESSON}/part1.html"
SHOT = os.environ.get("SHOT")
STORE = {}   # имитация облака: ник → ключ → строка

def acc(ctx, nick):          # учётная запись (не преподаватель): get/put в STORE
    def gs(route):
        r = route.request
        if r.method == "POST":
            d = json.loads(r.post_data or "{}"); ty = d.get("type"); me = STORE.setdefault(nick, {})
            if ty == "put": me[d.get("key")] = d.get("data"); body = {"ok": True}
            elif ty == "get": body = {"ok": True, "data": {k: me[k] for k in (d.get("keys") or []) if k in me}}
            elif ty == "meet" and d.get("act") == "host": body = {"ok": False, "err": "nothost"}
            elif ty == "me": body = {"ok": True, "nick": nick}
            elif ty == "pts": body = {"ok": True}
            else: return route.fallback()
            return route.fulfill(status=200, content_type="application/json", body=json.dumps(body), headers={"Access-Control-Allow-Origin": "*"})
        route.fallback()
    ctx.route("https://script.google.com/**", gs)

def gemini(ctx):
    ans = {"w": "der Termin, -e", "tr": "зустріч, прийом", "ex": [{"s": "Ich habe einen Termin.", "t": "У мене зустріч."}, {"s": "Der Termin ist morgen.", "t": "Зустріч завтра."}]}
    body = json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps(ans, ensure_ascii=False)}]}}]})
    ctx.route("https://generativelanguage.googleapis.com/**", lambda r: r.fulfill(status=200, content_type="application/json", body=body, headers={"Access-Control-Allow-Origin": "*"}))

def frame_go(pg, path):
    pg.evaluate(f"document.querySelector('#mt-site').contentWindow.location.href = '{SITE}{path}'")
    pg.wait_for_function("(() => { try { const w = document.querySelector('#mt-site').contentWindow; return w.location.href.includes('" + path + "') && w.document.readyState === 'complete' && !!w.siteMN } catch (e) { return false } })()", timeout=20000)
    time.sleep(1.5)

def add_pin(pg, i, text):
    return pg.evaluate(f"""(() => {{ const w = document.querySelector('#mt-site').contentWindow, d = w.document;
      const el = [...d.querySelectorAll('.page p, .page li')].filter(e => e.textContent.trim().length > 8)[{i}]; return !!w.siteMN.add(el, {json.dumps(text)}) }})()""")

def board(pg, text):         # 🧑‍🏫 язычок «Доска» → написать → Enter
    f = pg.frame_locator("#mt-site")
    pg.evaluate("document.querySelector('#mt-site').contentWindow.document.querySelector('.smn-bdt:not(.smn-ait)').click()"); time.sleep(.5)
    f.locator(".smn-wbta").fill(text); f.locator(".smn-wbta").press("Enter"); time.sleep(.6)

def ai(pg, q):               # ✨ язычок «AI» (только преподаватель) → вопрос → Enter
    f = pg.frame_locator("#mt-site")
    pg.evaluate("document.querySelector('#mt-site').contentWindow.document.querySelector('.smn-ait').click()"); time.sleep(.5)
    f.locator(".smn-aii").fill(q); time.sleep(.2); f.locator(".smn-aii").press("Enter"); time.sleep(2)

def store_items(pg, frame=True, sep=False):   # хранилище ученика (без «|») на странице / в рамке
    w = "document.querySelector('#mt-site').contentWindow" if frame else "window"
    return pg.evaluate(f"(() => {{ const L = {w}.localStorage, o = []; for (let i = 0; i < L.length; i++) {{ const k = L.key(i); if (!k.startsWith('sd_mn:') || k.includes('|')) continue;"
                       f" (JSON.parse(L.getItem(k)).items || []).forEach(x => {{ if (!x.x) o.push(Object.assign({{k}}, x)) }}) }} return o }})()")

def shown(pg):               # что видно на странице урока: дошечки, AI-заметки, пометки
    return pg.evaluate("""(() => ({ wb: [...document.querySelectorAll('.smn-wb:not(.ghost):not(.smn-ai)')].map(e => e.textContent),
      ai: [...document.querySelectorAll('.smn-wb.smn-ai:not(.ghost)')].map(e => e.textContent),
      pins: [...document.querySelectorAll('.smn-c .smn-t, .smn-pin')].map(e => e.textContent).join(' ') }))()""")

def spot(pg, frame=True):    # где стоят дошечки относительно своего упражнения и их a.x/a.y
    w = "document.querySelector('#mt-site').contentWindow" if frame else "window"
    return pg.evaluate(f"""(() => {{ const W = {w}, d = W.document, its = [];
      for (let i = 0; i < W.localStorage.length; i++) {{ const k = W.localStorage.key(i); if (k.startsWith('sd_mn:') && !k.includes('|')) its.push(...JSON.parse(W.localStorage.getItem(k)).items.filter(x => x.w && !x.x)) }}
      return its.map(it => {{ const e = d.querySelector('.smn-wb[data-id="' + it.id + '"]'); if (!e) return null;
        const tops = [...d.querySelector('.page').children].filter(x => !/^(SCRIPT|STYLE|TEMPLATE|svg)$/i.test(x.tagName) && ![...x.classList].some(c => /^(lk-|sd-|lx-|dc-|smn)/.test(c)));
        const ex = tops[it.a.i], er = ex.getBoundingClientRect(), r = e.getBoundingClientRect();
        return {{ id: it.id, dx: Math.round(r.left - er.left), dy: Math.round(r.top - er.top), ax: it.a.x, ay: it.a.y, c: it.c || 0, mk: getComputedStyle(e).getPropertyValue('--mk').trim() }} }}) }})()""")

def page(browser, nick, lang):   # отдельное устройство: часть 1 урока напрямую (не в Meet)
    ctx = browser.new_context(viewport={"width": 1280, "height": 800})
    ctx.route("http://localhost:8123/**", lambda route: route.fulfill(path=os.path.join(HW, urllib.parse.urlparse(route.request.url).path[len("/homework/"):]),
              content_type=MIME.get(os.path.splitext(route.request.url.split("?")[0])[1], "application/octet-stream")) if os.path.isfile(os.path.join(HW, urllib.parse.urlparse(route.request.url).path[len("/homework/"):])) else route.fulfill(status=404, body="nf"))
    ctx.route("https://script.google.com/**", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps({"v": 17} if "v=1" in r.request.url else {"ok": False}), headers={"Access-Control-Allow-Origin": "*"}))
    if nick: acc(ctx, nick)
    ctx.route(lambda u: not u.startswith("http://localhost:8123") and not u.startswith("https://script.google.com"), lambda r: r.abort())
    init = f"localStorage.setItem('wr_ui_l', '{lang}');" + (f"localStorage.setItem('sd_acc', JSON.stringify({{nick: '{nick}', tok: 'tok-{nick}'}}));" if nick else "")
    ctx.add_init_script("if (!localStorage.getItem('__t0')) { localStorage.setItem('__t0', '1');" + init + "}"); pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(SITE + P1); pg.wait_for_function("!!window.siteMN", timeout=20000); time.sleep(3)
    return ctx, pg, errs

def run(browser, lang):
    T = f"[{lang}]"; print("—", T, flush=True)
    KEY.clear(); LIVE.clear(); STORE.clear(); srv = {"t": OWN, "s": OWN}
    tc, tp, te = mk(browser, False, srv, nick="teach"); gemini(tc); tc.add_init_script(f"localStorage.setItem('sd_ai_key', 'AQ.test_key_1234567890abcd'); localStorage.setItem('wr_ui_l', '{lang}')")
    sc, sp, se = mk(browser, False, srv); acc(sc, "anna"); sc.add_init_script(f"localStorage.setItem('sd_acc', JSON.stringify({{nick: 'anna', tok: 'tok-anna'}})); localStorage.setItem('wr_ui_l', '{lang}')")
    enter(tp); time.sleep(1.5); enter(sp)
    ok(f"{T} связь", live(tp) and live(sp)); sp.wait_for_function("window.sdMeet.verified === true", timeout=20000); time.sleep(1.5)
    frame_go(tp, P1); frame_go(sp, P1); time.sleep(2)

    # ---- урок: пометка, доска и AI преподавателя, доска ученика
    ok(f"{T} преподаватель: пометка", add_pin(tp, 1, "Wichtig: Perfekt mit sein"))
    board(tp, "der Bahnhof — вокзал"); ai(tp, "Termin")
    board(sp, "Ich gehe zum Bahnhof"); time.sleep(4)
    its = store_items(sp); kinds = sorted((x.get("w") or 0) for x in its)
    ok(f"{T} у ученика: пометка, 2 записи доски, AI-заметка", kinds == [0, 1, 1, 2])
    lesson_spot = {s["id"]: s for s in spot(sp) if s}
    for i in range(40):                                                # зеркало в профиль — само (2,5 с после правки + перевод пометки)
        notes = json.loads(STORE.get("anna", {}).get("notes") or "{}").get("items", []); mn = [n for n in notes if n.get("mn")]
        if len(mn) >= 4: break
        sp.wait_for_timeout(500)                                      # (sync Playwright отвечает на запросы страницы только внутри своих вызовов)
    ok(f"{T} во время урока всё само ушло в профиль (4 записи)", len(mn) == 4)
    if len(mn) != 4: print("   профиль:", STORE.get("anna", {}).keys(), [(n.get("t"), (n.get("mn") or {}).get("w")) for n in notes])
    ok(f"{T} в профиле доска — с местом и маркером", any(n["mn"].get("w") == 1 and n["mn"]["a"].get("x") is not None for n in mn))
    ok(f"{T} в профиле AI — перевод и 2 примера", any(n["mn"].get("w") == 2 and n["mn"].get("ai", {}).get("tr") and len(n["mn"]["ai"].get("ex", [])) == 2 for n in mn))

    # ---- преподаватель: ничего не легло в заготовки (|t), временный ключ звонка (|m:) отдан ученику
    tk = tp.evaluate("Object.keys(localStorage).filter(k => k.startsWith('sd_mn:'))")
    tcount = lambda suf: tp.evaluate(f"Object.keys(localStorage).filter(k => k.startsWith('sd_mn:') && k.endsWith('{suf}')).reduce((n, k) => n + JSON.parse(localStorage[k]).items.length, 0)")
    ok(f"{T} у преподавателя заготовки пусты", tcount("|t") == 0)
    ok(f"{T} у преподавателя всё — под учеником «anna»", tcount("|n:anna") == 4 and not any("|m:" in k for k in tk))

    # ---- конец урока: у ученика со входом сохранено само, без кнопки
    tp.evaluate("document.querySelector('.mt-bar [data-a=\"end\"]').click()")
    sp.wait_for_selector(".mt-mn", timeout=15000)
    try: sp.wait_for_selector(".mt-mn .mt-mnok", timeout=15000); auto = True
    except Exception: auto = False
    ok(f"{T} конец урока: «сохранено в профиле» без нажатия", auto and sp.locator('.mt-mn [data-a="mnsave"]').count() == 0)
    txt = sp.inner_text(".mt-card"); bad = "ыэёъ" if lang == "uk" else "іїєґ"
    ok(f"{T} карточка без букв другого языка", not any(ch in txt.lower() for ch in bad))
    if SHOT: sp.screenshot(path=f"/tmp/bp_end_{lang}.png")
    sp.click('.mt-card [data-a="close"]'); time.sleep(1.2)
    ok(f"{T} «Закрыть» — сразу, без вопроса", sp.locator('[data-a="mnsaveclose"]').count() == 0)

    # ---- то же устройство, урок открыт снова (без звонка)
    sp.goto(SITE + P1); sp.wait_for_function("!!window.siteMN", timeout=20000); time.sleep(2.5)
    s0 = shown(sp)
    ok(f"{T} снова открыл урок: доска, AI и пометка на месте", len(s0["wb"]) == 2 and len(s0["ai"]) == 1 and ("Perfekt" in s0["pins"] or "📌" in s0["pins"]))

    # ---- другое устройство anna: всё из профиля, там же
    ac, ap, ae = page(browser, "anna", lang)
    s1 = shown(ap); sp1 = {s["id"]: s for s in spot(ap, False) if s}
    ok(f"{T} новое устройство: 2 записи доски и AI-заметка", len(s1["wb"]) == 2 and len(s1["ai"]) == 1)
    ok(f"{T} новое устройство: тексты те же", any("Bahnhof" in x for x in s1["wb"]) and any("Termin" in x and "зустріч" in x for x in s1["ai"]))
    same = all(i in sp1 and sp1[i]["ax"] == s["ax"] and sp1[i]["ay"] == s["ay"] and abs(sp1[i]["dy"] - s["dy"]) <= 2 and sp1[i]["c"] == s["c"] for i, s in lesson_spot.items())
    ok(f"{T} новое устройство: на тех же местах упражнения и того же цвета", bool(lesson_spot) and same)
    if not same: print("   урок:", lesson_spot, "\n   новое:", sp1)
    ok(f"{T} новое устройство: пометка на полях", "Perfekt" in s1["pins"] or "📌" in s1["pins"])
    if SHOT: ap.screenshot(path=f"/tmp/bp_dev2_{lang}.png")
    # Заметки: доска и AI видны как записи урока
    ap.goto(SITE + "notes.html"); time.sleep(3)
    nt = ap.inner_text("#out")
    ok(f"{T} «Заметки»: доска и AI-доска урока", ("Дошка уроку" if lang == "uk" else "Доска урока") in nt and ("AI-дошка уроку" if lang == "uk" else "AI-доска урока") in nt and "der Termin" in nt)
    if SHOT: ap.screenshot(path=f"/tmp/bp_notes_{lang}.png", full_page=True)
    # общий компьютер: зашёл другой ученик без выхода — чужого не видно; гость — тоже
    ap.evaluate("localStorage.setItem('sd_acc', JSON.stringify({nick: 'boris', tok: 'tok-boris'}))"); ap.goto(SITE + P1); ap.wait_for_function("!!window.siteMN", timeout=20000); time.sleep(3)
    s2 = shown(ap); ok(f"{T} то же устройство, другой ученик: урок чистый", not s2["wb"] and not s2["ai"] and "Perfekt" not in s2["pins"])
    if s2["wb"] or s2["ai"]: print("   DBG", s2, ap.evaluate("JSON.stringify({own: localStorage.sd_own, mo: localStorage.sd_mn_own, acc: localStorage.sd_acc, keys: Object.keys(localStorage).filter(k => /^sd_/.test(k)), n: (JSON.parse(localStorage.sd_notes||'{}').items||[]).length})"), STORE.get("boris", {}).keys())
    ap.evaluate("localStorage.removeItem('sd_acc')"); ap.goto(SITE + P1); ap.wait_for_function("!!window.siteMN", timeout=20000); time.sleep(2)
    s3 = shown(ap); ok(f"{T} то же устройство, гость: урок чистый", not s3["wb"] and not s3["ai"] and "Perfekt" not in s3["pins"])
    ok(f"{T} без ошибок JS (устройство 2)", not ae); ac.close()

    # ---- гость и другой ученик на своих устройствах
    for who in (None, "boris"):
        gc, gp, ge = page(browser, who, lang); s = shown(gp)
        ok(f"{T} {'гость' if not who else 'другой ученик'}: урок чистый", not s["wb"] and not s["ai"] and "Perfekt" not in s["pins"] and not ge); gc.close()

    # ---- следующий урок преподавателя в той же вкладке Meet — с другим учеником (boris): прошлого ученика у него нет
    sc.close()
    tp.reload(); tp.wait_for_selector(".mt-big", timeout=15000); tp.click(".mt-big"); time.sleep(1.5)
    bc, bp, be = mk(browser, False, srv); acc(bc, "boris"); bc.add_init_script(f"localStorage.setItem('sd_acc', JSON.stringify({{nick: 'boris', tok: 'tok-boris'}})); localStorage.setItem('wr_ui_l', '{lang}')")
    enter(bp)
    try: tp.wait_for_selector('[data-k="1"]', timeout=15000); tp.click('[data-k="1"]')   # та же комната, новое устройство — преподаватель «Пустить» (замок комнаты Meet)
    except Exception: pass
    lv = live(tp) and live(bp); ok(f"{T} второй урок: связь", lv)
    if not lv: print("   DBG t:", tp.inner_text("body")[:300].replace("\n", " | "), "\n   DBG s:", bp.inner_text("body")[:300].replace("\n", " | ")); tp.screenshot(path="/tmp/bp_t2.png"); bp.screenshot(path="/tmp/bp_s2.png")
    bp.wait_for_function("window.sdMeet.verified === true", timeout=20000); time.sleep(1.5)
    frame_go(tp, P1); frame_go(bp, P1); time.sleep(4)
    b_its = store_items(bp)
    ok(f"{T} второй урок: у boris нет пометок, доски и AI с урока anna", not any(("Bahnhof" in x.get("t", "")) or ("Perfekt" in x.get("t", "")) or x.get("ai") for x in b_its))
    add_pin(tp, 2, "Für Boris"); time.sleep(3)
    ok(f"{T} второй урок: новая пометка дошла до boris", any("Für Boris" in x.get("t", "") for x in store_items(bp)))
    ok(f"{T} второй урок: у преподавателя пометка — под «boris», не в заготовках", tcount("|t") == 0 and tp.evaluate("Object.keys(localStorage).filter(k => k.endsWith('|n:boris')).some(k => localStorage[k].includes('Für Boris'))"))
    ok(f"{T} без ошибок JS (Meet)", not te and not se and not be)
    if te or se or be: print(te, se, be)
    tc.close(); bc.close()

pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = own_up()
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
         "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
    for lang in (os.environ.get("ONLY") or "uk,ru").split(","): run(br, lang)
    br.close()
pub.terminate(); own.terminate()
bad = sum(1 for r in res if r[0] == "✗")
print(f"\nитого: {len(res) - bad}/{len(res)}")
sys.exit(1 if bad else 0)
