#!/usr/bin/env python3
"""Аудит «ученик отвечает — преподаватель видит» в видеоуроке (Sprich Meet), 15.12 (по просьбе преподавателя):
у ученика и преподавателя один и тот же пункт (в том числе когда у ученика экран без круга — планшет «стоя»), верный ответ ученика —
у обоих зелёное и переход к следующему пункту (сцена), кирпичики — реакция «верно», пары — следующая страница, когда страница решена.
Запуск: python3 tools/test/meet_answer_audit.py [репо] [страница] [учитель WxH] [ученик WxH] [упражнения через запятую]
Нужны: `npm i peer@1` в /tmp/ref, node, playwright, /usr/bin/google-chrome. SHOT=1 — снимки /tmp/ans_*.png
15.12 (вечер): пропуски с рамкой слов (фишка или ввод: TYPEF=1 — ввод, если фишки нет); IDX=0,4,5 — какие пункты; NAV=1 — ученик сначала переходит к пункту бусиной;
TRACE=1 — ход пункта у обоих по времени (прыжки у учителя — ошибка); LAG=600 — задержка сети до 600 мс (порядок сохраняется); TOUCH=1 — учитель трогает карточку;
FAST=300 — ученик отвечает сразу, как пункт сменился; FX0=1 — режим «список» вместо сцены; PVS / PVT = номер версии play.js у ученика / учителя или old (код без номера версии) —
проверка перезагрузки при разных версиях (play.js pvSeen)."""
import json, os, subprocess, sys, time, urllib.parse, functools
from playwright.sync_api import sync_playwright
print = functools.partial(print, flush=True)
HW = sys.argv[1] if len(sys.argv) > 1 else "."
LES = sys.argv[2] if len(sys.argv) > 2 else "lessons/en11_U7_A1_2026-12-15/part2.html"
TW, TH = map(int, (sys.argv[3] if len(sys.argv) > 3 else "1440x900").split("x")); SW, SH = map(int, (sys.argv[4] if len(sys.argv) > 4 else "820x1180").split("x"))
EXS = (sys.argv[5] if len(sys.argv) > 5 else "2.1,2.4,2.5,2.6").split(",")
SHOT = os.environ.get("SHOT") == "1"
SITE = "http://localhost:8123/homework/"; CODE = "clk12345"; OWN = "127.0.0.1:9001"; KEY = {}
ROOT = os.path.join(os.path.abspath(HW), "tools", "signal")
MIME = {".html": "text/html", ".js": "application/javascript", ".css": "text/css", ".json": "application/json", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg"}
ROOM = {"c": CODE, "lb": "Тест", "at": 1, "m": 60}
def mk(browser, W, H, les, nick=None, pvx=None):
    ctx = browser.new_context(viewport={"width": W, "height": H}, permissions=["camera", "microphone"])
    def site(route):
        u = urllib.parse.urlparse(route.request.url); f = os.path.join(HW, u.path[len("/homework/"):] or "index.html")
        if os.path.isfile(f) and pvx and pvx != "old" and f.endswith("site.js"):      # другая версия play.js у этого экрана (проверка pvSeen)
            import re as _re; body = _re.sub(r'"play\.js\?v=\d+"', '"play.js?v=' + pvx + '"', open(f, encoding="utf-8").read()); route.fulfill(status=200, content_type="application/javascript", body=body)
        elif os.path.isfile(f) and pvx == "old" and f.endswith("play.js"):      # код до 15.12: без номера версии и без pvSeen
            body = open(f, encoding="utf-8").read().replace("st: { pv: PV, ", "st: { ").replace("if (m.st) pvSeen(m.st.pv);", ""); route.fulfill(status=200, content_type="application/javascript", body=body)
        elif os.path.isfile(f): route.fulfill(path=f, content_type=MIME.get(os.path.splitext(f)[1], "application/octet-stream"))
        else: route.fulfill(status=404, body="nf")
    def gs(route):
        r = route.request; q = urllib.parse.parse_qs(urllib.parse.urlparse(r.url).query)
        if r.method == "POST":
            d = json.loads(r.post_data or "{}")
            if d.get("type") == "meet" and d.get("act") == "live": body = {"ok": True, "ice": None}
            elif d.get("type") == "meet" and d.get("act") == "key":
                if "jwk" not in KEY: KEY["jwk"] = d.get("jwk")
                body = {"ok": True, "mine": (d.get("jwk") or {}).get("x") == KEY["jwk"].get("x")}
            elif d.get("type") == "meet": body = {"ok": True, "host": d.get("act") == "host" and d.get("code") == CODE, "rooms": [ROOM], "srv": OWN}
            elif d.get("type") == "me": body = {"ok": True, "nick": nick}
            else: body = {"ok": True}
        elif "room" in q and "turn" not in q: body = {"room": q["room"][0] == CODE, "srv": OWN, "key": KEY.get("jwk")}
        elif "v" in q: body = {"v": 20}
        else: body = {"ice": None}
        route.fulfill(status=200, content_type="application/json", body=json.dumps(body), headers={"Access-Control-Allow-Origin": "*"})
    ctx.route("http://localhost:8123/**", site); ctx.route("https://script.google.com/**", gs)
    ctx.route(lambda u: not u.startswith("http://localhost:8123") and not u.startswith("https://script.google.com") and "127.0.0.1" not in u, lambda r: r.abort())
    init = ("localStorage.setItem('sd_fx', '0');" if os.environ.get('FX0') else "") + f"localStorage.setItem('wr_ui_l', 'ru'); localStorage.setItem('sd_meet_pub', '127.0.0.1:9002'); sessionStorage.setItem('sd_meet_page', '{SITE}{les}');"
    if nick: init += f"localStorage.setItem('sd_acc', JSON.stringify({{nick: '{nick}', tok: 'tok1'}}));"
    ctx.add_init_script(init); return ctx
W_ = "document.querySelector('#mt-site').contentWindow"
def ans(pg, num, idx):
    return pg.evaluate(f"""async ([n, i]) => {{ const w = {W_};
      const tap = e => {{ e.dispatchEvent(new w.PointerEvent('pointerdown', {{bubbles: true}})); e.click() }};
      const g = w.__gm.groups.find(x => x.num === n), E = w.siteLX.ex(n), it = [...g.el.querySelectorAll('.it > p')][i];
      const nz = s => String(s).toLowerCase().replace(/[^a-z0-9äöüß①②③④ ]+/g, ' ').replace(/\\s+/g, ' ').trim();
      if (!it) return 'нет пункта'; const k = E.a[i] && E.a[i].a;
      const opt = [...it.querySelectorAll('.ia-opt')]; if (opt.length) {{ const o = opt.find(o => nz(o.textContent) === nz(k)); if (!o) return 'нет варианта ' + k; tap(o); return 'pick ' + k }}
      const sl = [...it.querySelectorAll('.ia-slot')]; if (sl.length) {{ const o = sl.find(o => (o.dataset.lab || o.textContent).trim() === k.trim()); if (!o) return 'нет места ' + k; tap(o); return 'slot ' + k }}
      const ch = [...it.querySelectorAll('.ia-parts .ia-chip')]; if (ch.length) {{ let rest = nz(k); const out = [];
        while (rest) {{ const free = ch.filter(c => !out.includes(c)); const c = free.slice().sort((a, b) => b.textContent.length - a.textContent.length).find(c => {{ const t = nz(c.textContent); return t && (rest === t || rest.startsWith(t + ' ')) }}); if (!c) break; out.push(c); rest = rest.slice(nz(c.textContent).length).trim() }}
        ch.filter(c => !out.includes(c)).forEach(c => out.push(c));
        for (const c of out) {{ tap(c); await new Promise(r => setTimeout(r, 150)) }} return 'bricks ' + out.map(c => c.textContent).join(' ') }}
      const gp = it.querySelector('.gap.ia-w'); if (gp) {{ const kk = String(k).split(/\\s+\\/\\s+/)[0].replace(/\\([^)]*\\)/g, '').trim();
        const art = x => nz(x).replace(/^(der|die|das|sich) /, ''), chip = [...g.el.querySelectorAll('.ia-bank .ia-chip:not(.ia-used)'), ...w.document.querySelectorAll('.sd-fx-bk .ia-chip:not(.ia-used)')].find(c => art(c.textContent) === art(kk));
        if (chip && !w.TYPE) {{ tap(chip); await new Promise(r => setTimeout(r, 200)); gp.click(); await new Promise(r => setTimeout(r, 200)); return 'chip ' + kk }}
        if (!w.TYPE && !w.TYPEF) return "нет фишки " + kk; gp.focus(); gp.textContent = kk; gp.dispatchEvent(new w.InputEvent('input', {{bubbles: true}})); gp.dispatchEvent(new w.KeyboardEvent('keydown', {{key: 'Enter', bubbles: true}})); return 'type ' + kk }}
      return 'неизвестный пункт' }}""", [num, idx])
def see(pg):
    return pg.evaluate(f"""() => {{ const w = {W_}, g = w.__gm.groups.find(x => x.el.classList.contains('gm-card')); if (!g) return {{none: 1}};
      const vis = e => e.getClientRects().length && !e.closest('.gm-ck-off');
      const its = [...g.el.querySelectorAll('.it > p, .it > li')].filter(vis).map(p => ((p.querySelector('.n') || {{}}).textContent || '?').trim());
      return {{n: g.num, ring: !!(w.sdRing && w.sdRing.on), ck: g.ck, nck: g.cks ? g.cks.length : 1, fx: !!g.fx, mir: !!g.mir, its,
        ok: g.el.querySelectorAll('.ia-build.fx-ok').length, bad: g.el.querySelectorAll('.ia-build.fx-wr').length}} }}""")
probs = 0
def bad(s):
    global probs; probs += 1; print("✗ " + s)
pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT="9001"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
             "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
        errs = []
        tc, sc = mk(br, TW, TH, LES, nick="teach", pvx=os.environ.get('PVT')), mk(br, SW, SH, LES, pvx=os.environ.get('PVS'))
        loads = {"t": 0, "s": 0}
        for nm, c in (("t", tc), ("s", sc)): c.on("request", lambda r, nm=nm: (loads.__setitem__(nm, loads[nm] + 1), os.environ.get('DBGL') and print('   загрузка', nm, r.url[-90:], r.frame.parent_frame and r.frame.parent_frame.url[-40:])) if "/lessons/" in r.url and r.url.split("?")[0].endswith(".html") and r.resource_type == "document" else None)
        tp, sp = tc.new_page(), sc.new_page(); tp.on("pageerror", lambda e: errs.append("T " + str(e)[:150])); sp.on("pageerror", lambda e: errs.append("S " + str(e)[:150]))
        for pg in (tp, sp):
            pg.goto(SITE + "meet.html#" + CODE); pg.wait_for_selector(".mt-big", timeout=15000); pg.click(".mt-big"); pg.wait_for_timeout(1200)
        tp.wait_for_function("window.sdMeet && window.sdMeet.live === true", timeout=40000)
        sp.wait_for_function("window.sdMeet && window.sdMeet.live === true && window.sdMeet.verified === true", timeout=40000)
        tp.wait_for_timeout(4000)
        # окна видео одинаковой формы
        for nm, pg in (("учитель", tp), ("ученик", sp)):
            sz = pg.evaluate("() => ['.mt-them', '.mt-me'].map(s => { const r = document.querySelector(s).getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)] })")
            ok = all(h and abs(h / w - .75) < .05 for w, h in sz if w)          # одна форма 4 : 3 (на телефоне своё окно — маленькое в углу, той же формы)
            print(f"{'✓' if ok else '✗'} окна видео у {nm}: {sz}");
            if not ok: probs += 1
        print(f"== {LES} · учитель {TW}x{TH} · ученик {SW}x{SH}")
        if os.environ.get('PVT') or os.environ.get('PVS'):
            tp.wait_for_timeout(9000); print(f"   загрузок урока: учитель {loads['t']}, ученик {loads['s']}; версия play.js: учитель", tp.evaluate("() => [...document.querySelector('#mt-site').contentDocument.scripts].map(s => s.src).find(s => /play\\.js/.test(s))"), "· ученик", sp.evaluate("() => [...document.querySelector('#mt-site').contentDocument.scripts].map(s => s.src).find(s => /play\\.js/.test(s))"), "· адрес у ученика", sp.evaluate("() => document.querySelector('#mt-site').contentWindow.location.search"))
        LAG = int(os.environ.get('LAG', '0'))
        if LAG:      # сеть: задержка 40…LAG мс, порядок сообщений сохраняется (канал данных упорядочен)
            for pg in (tp, sp): pg.evaluate(f"""(L) => {{ const w = {W_}, d = w.document, de = d.dispatchEvent.bind(d); let last = 0;
              const q = f => {{ const at = Math.max(last + 1, Date.now() + 40 + Math.random() * (L - 40)); last = at; setTimeout(f, at - Date.now()) }};
              d.dispatchEvent = e => {{ if (e.type === 'gm:recv') {{ q(() => de(e)); return true }} return de(e) }};
              const P = w.__ia.patch, A = w.__ia.setAll; w.__ia.patch = x => {{ q(() => P(x)); return 1 }}; w.__ia.setAll = x => {{ q(() => A(x)); return 1 }} }}""", LAG)
        for num in EXS:
            i = tp.evaluate(f"() => {W_}.__gm.groups.findIndex(g => g.num === {json.dumps(num)})")
            tp.evaluate(f"() => {W_}.__gm.go({i})"); tp.wait_for_timeout(3500)
            if os.environ.get('PVT') or os.environ.get('PVS'): tp.wait_for_timeout(8000); print(f"   после перехода загрузок урока: учитель {loads['t']}, ученик {loads['s']}")
            a, b = see(tp), see(sp)
            print(f"-- {num}: учитель ring={a['ring']} fx={a['fx']} {a['ck']}/{a['nck']} пункты {a['its']} · ученик ring={b['ring']} mir={b['mir']} {b['ck']}/{b['nck']} пункты {b['its']}")
            if SHOT: tp.screenshot(path=f"/tmp/ans_{num}_t0.png"); sp.screenshot(path=f"/tmp/ans_{num}_s0.png")
            if a["n"] != b["n"]:
                for _ in range(6):
                    sp.wait_for_timeout(1500); b = see(sp)
                    if os.environ.get("DBG"): print("   … ученик", b, sp.evaluate(f"() => {{ const w = {W_}; return [w.__gm.groups.findIndex(g => g.el.classList.contains('gm-card'))] }}"))
                    if a["n"] == b["n"]: break
                if a["n"] != b["n"]: bad(f"{num}: разные упражнения (ученик остался на {b['n']})"); continue
            if a["its"] != b["its"] and num != "2.6": bad(f"{num}: разные пункты: учитель {a['its']} · ученик {b['its']}")
            if num == "2.6":
                # пары: ученик соединяет верно пары первой страницы учителя
                rows = tp.evaluate(f"() => {{ const w = {W_}, g = w.__gm.groups.find(x => x.el.classList.contains('gm-card')); return g.cks ? g.cks[g.ck].map(r => g.ckK.U.indexOf(r)) : [] }}")
                A = sp.evaluate(f"() => {W_}.siteLX.ex('2.6').a.map(x => String(x.a))")
                import re
                if all(re.fullmatch(r"[a-j]", x.strip()) for x in A): pr = {i: x.strip() for i, x in enumerate(A)}      # 16.12: ключ пар — буква на пункт (tools/match_keys.py)
                else: pr = {int(m.group(1)) - 1: m.group(2) for m in re.finditer(r"(\d)([a-j])", ", ".join(A))}
                for r in rows:
                    sp.evaluate(f"""([i, l]) => {{ const w = {W_}, m = w.document.querySelector('.gm-card .match'), tap = e => {{ e.dispatchEvent(new w.PointerEvent('pointerdown', {{bubbles: true}})); e.click() }};
                      const L = [...m.querySelectorAll('.ia-ml')], R = [...m.querySelectorAll('.ia-mr')].find(x => (x.querySelector('.n') || {{}}).textContent.trim().replace('.', '') === l);
                      tap(L[i]); tap(R) }}""", [r, pr[r]]); sp.wait_for_timeout(400)
                tp.wait_for_timeout(3500); a2 = see(tp)
                print(f"   пары {rows} соединены учеником → у учителя страница {a2['ck'] + 1}/{a2['nck']}")
                if a2["ck"] != a["ck"] + 1: bad(f"2.6: страница не сменилась у учителя ({a['ck']} → {a2['ck']})")
                continue
            IDX = [int(x) for x in os.environ.get('IDX', '0,1,2').split(',')]
            for j, k in enumerate(IDX):
                if os.environ.get('TYPEF'): sp.evaluate(f'() => {{ {W_}.TYPEF = 1 }}')
                if os.environ.get('NAV'):
                    sp.evaluate(f"(k) => {{ const b = {W_}.document.querySelector('.sd-gm-ck button[data-k=\"' + k + '\"]'); if (b) b.click() }}", k); sp.wait_for_timeout(2500)
                    a0, b0 = see(tp), see(sp); print(f"   ученик перешёл к {k + 1} → учитель {a0['ck'] + 1} · ученик {b0['ck'] + 1}")
                TR = "() => { const w = %s; w.__trk = []; const t0 = Date.now(); clearInterval(w.__trkT); w.__trkT = setInterval(() => { const g = w.__gm.groups.find(x => x.el.classList.contains('gm-card')); const v = g ? g.ck : null; const L = w.__trk; if (!L.length || L[L.length - 1][1] !== v) L.push([Date.now() - t0, v]) }, 40) }" % W_
                if os.environ.get('TRACE'): tp.evaluate(TR); sp.evaluate(TR)
                if os.environ.get('TOUCH'): tp.evaluate(f"""() => {{ const w = {W_}; clearInterval(w.__tch); w.__tch = setInterval(() => {{ const g = w.document.querySelector('.gm-card .it'); if (g) g.dispatchEvent(new w.PointerEvent('pointerdown', {{bubbles: true}})) }}, 1200) }}""")
                r = ans(sp, num, k); sp.wait_for_timeout(600)
                if SHOT and k == 0: tp.screenshot(path=f"/tmp/ans_{num}_t1.png"); sp.screenshot(path=f"/tmp/ans_{num}_s1.png")
                if num == "2.5":
                    tp.wait_for_timeout(900); a1 = see(tp); b1 = see(sp)
                    if a1["ok"] < k + 1 or b1["ok"] < k + 1: bad(f"2.5 пункт {k+1}: нет «верно» у кирпичиков (учитель {a1['ok']}, ученик {b1['ok']}, неверно {a1['bad']}/{b1['bad']})")
                if os.environ.get('FAST'):
                    for _ in range(50):
                        if see(sp)['ck'] != k: break
                        sp.wait_for_timeout(100)
                    sp.wait_for_timeout(int(os.environ.get('FAST')))
                else: tp.wait_for_timeout(int(os.environ.get('WAITMS', '4200')))
                a, b = see(tp), see(sp)
                if os.environ.get('TRACE'):
                    tt, st_ = tp.evaluate(f'() => {W_}.__trk'), sp.evaluate(f'() => {W_}.__trk'); print('     ход учителя', tt, '· ученика', st_)
                    if len(tt) > 2: bad(f"{num}: у учителя пункт прыгал: {[x[1] for x in tt]}")
                print(f"   ответ «{r}» → учитель {a['ck'] + 1}/{a['nck']} {a['its']} · ученик {b['ck'] + 1}/{b['nck']} {b['its']}")
                if a["fx"] and a["ck"] == k: bad(f"{num}: у учителя нет перехода с пункта {k + 1}")
                if a["ck"] != b["ck"]: bad(f"{num}: учитель на пункте {a['ck'] + 1}, ученик на {b['ck'] + 1}")
                if a["its"] != b["its"]: bad(f"{num}: после ответа разные пункты: учитель {a['its']} · ученик {b['its']}")
        if os.environ.get('PVT') or os.environ.get('PVS'): print(f"   в конце загрузок урока: учитель {loads['t']}, ученик {loads['s']}")
        if errs: bad("JS: " + "; ".join(errs[:3]))
        tc.close(); sc.close(); br.close()
finally:
    own.terminate(); pub.terminate()
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
