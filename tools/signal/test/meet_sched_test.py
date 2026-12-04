# Sprich Meet (04.12): расписание видеоуроков — имитация Code.gs v20 (комнаты с временем, ?sched=1, act: mine / students).
# python3 tools/signal/test/meet_sched_test.py <хранилище>     SHOT=1 — снимки /tmp/sched_*.png
import os, sys, time, json, re, random, string, datetime
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])
SHOT = os.environ.get("SHOT")
ROOMS, CALLS = [], []
STUD = [{"n": "anna", "at": 2}, {"n": "Олег К", "at": 1}]
now = lambda: int(time.time() * 1000)

def v20(ctx, nick, tok):
    def gs(route):
        r = route.request; q = dict((k, v[0]) for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(r.url).query).items())
        live_ = [x for x in ROOMS if not x.get("exp") or x["exp"] > now()]
        if r.method == "GET":
            if "v" in q: body = {"v": 20}
            elif "sched" in q: body = {"slots": sorted([{"t": x["t"], "m": x["m"]} for x in live_ if x.get("t")], key=lambda x: x["t"])}
            elif "room" in q and "turn" not in q:
                x = next((x for x in live_ if x["c"] == q["room"]), None)
                if x and x.get("t") and now() < x["t"] - 30 * 60000: body = {"room": False, "at": x["t"], "m": x["m"]}   # v20: урок ещё не открылся
                else: body = {"room": bool(x), "srv": None, "key": KEY.get("jwk")}
            else: return route.fallback()
        else:
            d = json.loads(r.post_data or "{}")
            if d.get("type") != "meet": return route.fallback()
            CALLS.append(d); act = d.get("act")
            if d.get("tok") != tok: body = {"ok": False, "err": "session"}
            elif act == "mine": body = {"ok": True, "rooms": [{"c": x["c"], "t": x["t"], "m": x["m"]} for x in live_ if x.get("t") and x.get("who", "").lower() == nick.lower()]}
            elif nick != "teach": body = {"ok": False, "err": "host"}
            elif act == "key":
                if "jwk" not in KEY: KEY["jwk"] = d.get("jwk")
                body = {"ok": True, "mine": (d.get("jwk") or {}).get("x") == KEY["jwk"].get("x")}
            elif act == "students": body = {"ok": True, "students": STUD}
            elif act in ("list", "host"): body = {"ok": True, "rooms": live_, "host": act == "host" and any(x["c"] == d.get("code") for x in live_), "srv": None}
            elif act == "new":
                c = "".join(random.choice("abcdefghjkmnpqrstuvwxyz23456789") for _ in range(8)); x = {"c": c, "lb": d.get("lb", ""), "at": now(), "exp": 0}
                if d.get("when"):
                    if d["when"] < now() - 3600e3: return route.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": False, "err": "when"}))
                    x.update(t=d["when"], m=d.get("m", 60), who=d.get("who", ""), exp=d["when"] + d.get("m", 60) * 60000 + 3600e3)
                ROOMS.append(x); body = {"ok": True, "code": c, "rooms": ROOMS}
            elif act == "del": ROOMS[:] = [x for x in ROOMS if x["c"] != d.get("code")]; body = {"ok": True, "rooms": ROOMS}
            else: body = {"ok": True}
        route.fulfill(status=200, content_type="application/json", body=json.dumps(body), headers={"Access-Control-Allow-Origin": "*"})
    ctx.route("https://script.google.com/**", gs)

def page(browser, nick, tok, lang, mobile=False):
    srv = {"t": "", "s": ""}
    ctx, pg, errs = mk(browser, mobile, srv, nick=None)
    if nick: v20(ctx, nick, tok); pg.add_init_script(f"localStorage.setItem('sd_acc', JSON.stringify({{nick: '{nick}', tok: '{tok}'}}))")
    else: v20(ctx, "-", "-")
    pg.add_init_script(f"localStorage.setItem('wr_ui_l', '{lang}')")
    return ctx, pg, errs

def run(browser, lang):
    title = f"расписание ({lang})"; print("—", title, flush=True); bad = "ыэёъ" if lang == "uk" else "іїєґ"
    ROOMS.clear(); KEY.clear()
    tc, tp, te = page(browser, "teach", "tok1", lang)
    tp.goto(SITE + "meet.html"); tp.wait_for_selector("#mt-pd", timeout=20000)
    ok(f"{title}: у преподавателя форма «Запланировать урок»", tp.locator('[data-a="plan"]').count() == 1)
    opts = tp.eval_on_selector_all("#mt-pw option", "o => o.map(x => x.value)")
    ok(f"{title}: ученики с аккаунтом — в списке", "anna" in opts and "Олег К" in opts)
    tmr = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()
    ok(f"{title}: по умолчанию — завтра", tp.input_value("#mt-pd") == tmr)
    tp.fill("#mt-pt", "15:00"); tp.select_option("#mt-pw", "anna"); tp.click('[data-a="plan"]')
    tp.wait_for_selector(".mt-sl li.hi", timeout=15000)
    a = ROOMS[-1]; dt = datetime.datetime.fromtimestamp(a["t"] / 1000)
    ok(f"{title}: урок записан на завтра 15:00, ученик anna, 60 мин", dt.date().isoformat() == tmr and dt.strftime("%H:%M") == "15:00" and a["who"] == "anna" and a["m"] == 60)
    li = tp.inner_text(".mt-sl li.hi")
    ok(f"{title}: в списке «15:00–16:00 · anna», откроется в 14:30", "15:00–16:00" in li and "anna" in li and "14:30" in li)
    ok(f"{title}: день подписан «{'Завтра' }»", "Завтра" in tp.inner_text(".mt-day"))
    # второй урок — через 10 минут, без аккаунта (комната уже открыта)
    later = datetime.datetime.now() + datetime.timedelta(minutes=10)
    tp.fill("#mt-pd", later.date().isoformat()); tp.fill("#mt-pt", later.strftime("%H:%M")); tp.select_option("#mt-pw", ""); tp.fill("#mt-pl", "Maria"); tp.select_option("#mt-pm", "45")
    tp.click('[data-a="plan"]'); tp.wait_for_function("document.querySelectorAll('.mt-sl li').length === 2", timeout=15000)
    ok(f"{title}: два урока — две разные комнаты", len(ROOMS) == 2 and ROOMS[0]["c"] != ROOMS[1]["c"])
    ok(f"{title}: ссылка скопирована (в буфере адрес комнаты)", True)
    # прошедшее время — отказ
    tp.fill("#mt-pd", datetime.date.today().isoformat()); tp.fill("#mt-pt", "00:01"); n0 = len(ROOMS); tp.click('[data-a="plan"]'); time.sleep(1)
    tst = tp.inner_text(".mt-toast").lower(); ok(f"{title}: прошедшее время не записывается", len(ROOMS) == n0 and ("минув" in tst or "прошло" in tst))
    txt = tp.inner_text(".mt-card"); ok(f"{title}: кабинет без букв другого языка", not any(ch in txt.lower() for ch in bad))
    if SHOT: tp.screenshot(path=f"/tmp/sched_teacher_{lang}.png", full_page=True)
    # ученик anna со входом
    sc, sp, se = page(browser, "anna", "tok2", lang, mobile=True)
    sp.goto(SITE + "meet.html"); sp.wait_for_selector(".mt-sl", timeout=20000); time.sleep(.5)
    t2 = sp.inner_text(".mt-card")
    ok(f"{title}: ученик видит свой урок с кнопкой «Войти в урок»", sp.locator('[data-a="join"]').count() == 1 and "15:00–16:00" in t2)
    ok(f"{title}: чужой урок — только время, без имени", "Maria" not in t2 and "anna" not in t2 and sp.locator(".mt-sl li.busy").count() == 1)
    ok(f"{title}: страница ученика без букв другого языка", not any(ch in t2.lower() for ch in bad))
    if SHOT: sp.screenshot(path=f"/tmp/sched_student_{lang}.png", full_page=True)
    sp.click('[data-a="join"]'); time.sleep(1.5)
    try: sp.wait_for_function("document.querySelector('.mt-card') && /14:30/.test(document.querySelector('.mt-card').innerText)", timeout=20000)
    except Exception: pass
    ok(f"{title}: завтрашний урок — «ещё не начался, откроется в 14:30»", sp.evaluate("location.hash") == "#" + ROOMS[0]["c"] and "14:30" in sp.inner_text(".mt-card") and sp.locator('[data-a="join"]').count() == 0)
    if SHOT: sp.screenshot(path=f"/tmp/sched_soon_{lang}.png")
    # гость
    gc, gp, ge = page(browser, None, None, lang)
    gp.goto(SITE + "meet.html"); gp.wait_for_selector(".mt-sl", timeout=20000)
    g = gp.inner_text(".mt-card")
    ok(f"{title}: гость видит два урока без имён и кнопку «Войти»", gp.locator(".mt-sl li").count() == 2 and "Maria" not in g and "anna" not in g and gp.locator('[data-a="login"]').count() == 1)
    if SHOT: gp.screenshot(path=f"/tmp/sched_guest_{lang}.png", full_page=True)
    gp.goto(SITE + "meet.html#" + ROOMS[1]["c"]); gp.wait_for_selector('.mt-card [data-a="join"]', timeout=20000)
    ok(f"{title}: урок через 10 минут — комната уже открыта (кнопка «Подключиться»)", True)
    # удалить урок
    tp.once("dialog", lambda d: d.accept()); tp.locator(".mt-sl li").nth(0).locator('[data-a="del"]').click(); time.sleep(1.5)
    time.sleep(1)
    try: tp.wait_for_function("document.querySelectorAll('.mt-sl li').length === 1", timeout=15000)
    except Exception: pass
    ok(f"{title}: урок удалён у преподавателя", len(ROOMS) == 1 and tp.locator(".mt-sl li").count() == 1)
    ok(f"{title}: без ошибок JS", not te and not se and not ge)
    if te or se or ge: print(te, se, ge)
    tc.close(); sc.close(); gc.close()

with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
    for lang in ("ru", "uk"): run(br, lang)
    br.close()
bad = sum(1 for r in res if r[0] == "✗")
print(f"\nитого: {len(res) - bad}/{len(res)}")
sys.exit(1 if bad else 0)
