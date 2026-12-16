#!/usr/bin/env python3
"""Аудит «верный ответ → дальше, и у обоих одно и то же» в видеоуроке (Sprich Meet), 16.12 (просьба преподавателя:
«перелистывается у меня на одну страницу, а у ученика на другую», «многие упражнения не переходят дальше после верного ответа»).
Проходит ВСЕ упражнения части по порядку и все пункты каждого: отвечают по очереди ученик и преподаватель (верно, по ключу check.json).
По каждому пункту: стало ли «верно» (fxSt / fx-ok / пары по ключу), был ли переход к следующему пункту/странице (сцена, пары),
стоят ли оба на одном упражнении и видят ли одни и те же пункты. После последнего пункта — перешли ли оба к следующему упражнению.
Запуск: python3 tools/test/meet_flow_audit.py [репо] [страница] [учитель WxH] [ученик WxH]
  ONLY=2.1,2.6 — только эти упражнения; WHO=s|t|mix (кто отвечает, по умолчанию mix); MAXI=4 — не больше N пунктов на упражнение.
Нужны: `npm i peer@1` в /tmp/ref, node, playwright, /usr/bin/google-chrome. Вывод: строки ✓/✗ и сводка по упражнениям."""
import json, os, re, subprocess, sys, time, urllib.parse, functools
from playwright.sync_api import sync_playwright
print = functools.partial(print, flush=True)
HW = sys.argv[1] if len(sys.argv) > 1 else "."
LES = sys.argv[2] if len(sys.argv) > 2 else "lessons/en11_U7_A1_2026-12-15/part2.html"
TW, TH = map(int, (sys.argv[3] if len(sys.argv) > 3 else "1440x900").split("x")); SW, SH = map(int, (sys.argv[4] if len(sys.argv) > 4 else "1280x720").split("x"))
ONLY = [x for x in os.environ.get("ONLY", "").split(",") if x]; WHO = os.environ.get("WHO", "mix"); MAXI = int(os.environ.get("MAXI", "99"))
BP = int(os.environ.get("BASEPORT", "9001")); SITE = "http://localhost:8123/homework/"; CODE = "clk12345"; OWN = f"127.0.0.1:{BP}"; KEY = {}
ROOT = os.path.join(os.path.abspath(HW), "tools", "signal")
MIME = {".html": "text/html", ".js": "application/javascript", ".css": "text/css", ".json": "application/json", ".woff2": "font/woff2", ".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg", ".gif": "image/gif", ".mp3": "audio/mpeg"}
ROOM = {"c": CODE, "lb": "Тест", "at": 1, "m": 60}
def mk(browser, W, H, les, nick=None):
    ctx = browser.new_context(viewport={"width": W, "height": H}, permissions=["camera", "microphone"])
    def site(route):
        u = urllib.parse.urlparse(route.request.url); f = os.path.join(HW, urllib.parse.unquote(u.path[len("/homework/"):]) or "index.html")
        if os.path.isfile(f): route.fulfill(path=f, content_type=MIME.get(os.path.splitext(f)[1], "application/octet-stream"))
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
    init = f"localStorage.setItem('wr_ui_l', 'ru'); localStorage.setItem('sd_meet_pub', '127.0.0.1:{BP + 1}'); sessionStorage.setItem('sd_meet_page', '{SITE}{les}');"
    if nick: init += f"localStorage.setItem('sd_acc', JSON.stringify({{nick: '{nick}', tok: 'tok1'}}));"
    ctx.add_init_script(init); return ctx
W_ = "document.querySelector('#mt-site').contentWindow"

# что видно на экране: упражнение, кусок, номера видимых пунктов, состояние пунктов
SEE = """() => { const w = %s; if (!w || !w.__gm || !w.__gm.groups) return {none: 1}; const G = w.__gm.groups, g = G.find(x => x.el.classList.contains('gm-card')); if (!g) return {none: 1};
  const vis = e => e.getClientRects().length && !e.closest('.gm-ck-off');
  const its = [...g.el.querySelectorAll('.it > p, .it > li, .match .ia-ml')].filter(vis).map(p => ((p.querySelector('.n') || {}).textContent || p.textContent.slice(0, 12)).trim());
  const dkn = g.el.querySelector('.sd-gm-deck .sd-gm-dn');
  return {end: !!w.document.querySelector('.sd-gm-end'), dk: dkn ? dkn.textContent.trim() : null, n: g.num, i: G.indexOf(g), ring: !!(w.sdRing && w.sdRing.on), ck: g.ck || 0, nck: g.cks ? g.cks.length : 1, fx: !!g.fx, mir: !!g.mir, its, st: (g.fxSt || []).slice(),
    kind: g.ckK ? g.ckK.kind : null, done: g.el.classList.contains('gm-done'),
    left: [...g.el.querySelectorAll('p, li')].filter(vis).filter(p => p.querySelector('.gap.ia-w,.ia-slot,.ia-build,.sd-pk,.ia-opt')).filter(p => {
      const gs = [...p.querySelectorAll('.gap.ia-w')], okG = gs.every(x => x.classList.contains('fx-ok')), okP = !p.querySelector('.sd-pk,.ia-opt') || p.querySelector('.sd-pk-ok') || p.querySelector('.ia-opt.on'),
        okB = !p.querySelector('.ia-build') || p.querySelector('.ia-build.fx-ok'), okS = !p.querySelector('.ia-slot') || p.querySelector('.ia-slot.ia-c'); return !(okG && okP && okB && okS) }).length }; }""" % W_

# список упражнений части: номер, вид, число пунктов, есть ли ключ
LIST = """() => { const w = %s, G = w.__gm.groups; return G.map((g, i) => { const E = w.siteLX && w.siteLX.ex(g.num);
  return {i, n: g.num, kind: g.kind, oral: !!g.oral, key: !!(E && Array.isArray(E.a)), m: E ? E.m : null,
    opts: g.el.querySelectorAll('.ia-opt').length, gaps: g.el.querySelectorAll('.gap.ia-w').length, slots: g.el.querySelectorAll('.ia-slot').length,
    bricks: g.el.querySelectorAll('.ia-build').length, match: !!g.el.querySelector('.match .ia-ml'), loto: g.el.querySelectorAll('.ia-cell').length,
    items: g.el.querySelectorAll('.it > p, .it > li').length } }) }""" % W_

# верный ответ на ТЕКУЩЕМ куске упражнения (сцена: один пункт; иначе — первый ещё не решённый пункт куска)
ANS = """async () => { const w = %s, d = w.document, sl = ms => new Promise(r => setTimeout(r, ms));
  const tap = e => { e.dispatchEvent(new w.PointerEvent('pointerdown', {bubbles: true})); e.click() };
  const G = w.__gm.groups, g = G.find(x => x.el.classList.contains('gm-card')); if (!g) return 'нет карточки'; const E = w.siteLX && w.siteLX.ex(g.num);
  if (!E || !Array.isArray(E.a)) return 'нет ключа';
  const nz = s => String(s).toLowerCase().replace(/[’']/g, "'").replace(/[^a-z0-9äöüßéàèçñ'①②③④⑤ ]+/g, ' ').replace(/\\s+/g, ' ').trim();
  const vis = e => e.getClientRects().length && !e.closest('.gm-ck-off');
  const dkc = g.el.querySelector('.sd-gm-deck .sd-gm-dcard');
  if (dkc) { const i = parseInt(((dkc.querySelector('.sd-gm-dn') || {}).textContent || '0'), 10) - 1;
    const items = [...g.el.querySelectorAll('.it > p')].filter(p => { const pk = p.querySelectorAll('.ia-pick'); return pk.length === 1 && pk[0].querySelectorAll('.ia-opt').length === 2 });
    const p = items[i]; if (!p) return 'колода: нет карточки'; const num = parseInt(((p.querySelector('.n') || {}).textContent || ''), 10), e = E.a[num - 1]; const k = e ? String(e.a) : '';
    const lc = s => String(s).toLowerCase().replace(/[^\\p{L}\\p{N} ]+/gu, ' ').replace(/\\s+/g, ' ').trim();
    const opts = [...p.querySelectorAll('.ia-opt')], j = opts.findIndex(o => lc(o.textContent) && (lc(k) === lc(o.textContent) || lc(k).startsWith(lc(o.textContent) + ' ')));
    if (j < 0) return 'колода: нет варианта «' + k + '»'; const b = g.el.querySelector(j === 0 ? '.sd-gm-db.r' : '.sd-gm-db.l'); tap(b); return 'колода ' + opts[j].textContent }
  const m = g.el.querySelector('.match');
  if (m && m.querySelector('.ia-ml')) {      // пары: все видимые левые → их правые по ключу
    const all = E.a.map(x => String(x.a || '')).join(', ').toLowerCase(), key = [];
    for (const x of all.matchAll(/(?:^|[\\s,;])(\\d{1,2})\\s*[-–—:.)]?\\s*([a-z])(?![a-zа-яäöüß])/g)) if (!key[+x[1] - 1]) key[+x[1] - 1] = x[2];
    if (key.filter(Boolean).length < 2 && E.a.every(x => /^[a-z]$/i.test(String(x.a || '').trim()))) E.a.forEach((x, i) => key[i] = String(x.a).trim().toLowerCase());
    if (key.filter(Boolean).length < 2) return 'пары: ключ без букв';
    const L = [...m.querySelectorAll('.ia-ml')], R = [...m.querySelectorAll('.ia-mr')], let_ = r => ((r.querySelector('.n') || {}).textContent || r.dataset.l || '').trim().replace(/[.)]/g, '').toLowerCase();
    let n = 0; for (let i = 0; i < L.length; i++) { if (!vis(L[i]) || L[i].classList.contains('ia-c')) continue; const r = R.find(x => let_(x) === key[i]); if (!r) continue; tap(L[i]); await sl(120); tap(r); await sl(260); n++ }
    return 'пары ' + n }
  const U = (g.cks && g.cks[g.ck]) ? g.cks[g.ck].map(u => Array.isArray(u) ? u[0] : u) : [...g.el.querySelectorAll('p, li')];
  const its = U.filter(u => u && u.matches && u.matches('p,li') && vis(u)).filter(p => p.querySelector('.gap.ia-w,.ia-slot,.ia-build,.sd-pk,.ia-opt')); const st = g.fxSt || [];
  if (!its.length && g.cks && g.ck < g.cks.length - 1) return 'страница без заданий';
  const open_ = p => [...p.querySelectorAll('.gap.ia-w')].some(x => !x.classList.contains('fx-ok')) || (p.querySelector('.sd-pk,.ia-opt') && !p.querySelector('.sd-pk-ok') && !p.querySelector('.ia-opt.on')) ||
    (p.querySelector('.ia-build') && !p.querySelector('.ia-build.fx-ok')) || (p.querySelector('.ia-slot') && !p.querySelector('.ia-slot.ia-c'));
  const it = its.find(open_);
  if (!it) return its.length ? 'страница решена — дальше не идёт' : 'нет пункта';
  const num = parseInt(((it.querySelector('.n') || {}).textContent || ''), 10), allIt = [...g.el.querySelectorAll('.it > p, .it > li')];
  const e = num > 0 ? E.a[num - 1] : E.a[allIt.indexOf(it)]; const k = e ? String(e.a) : '';
  const k1 = k.split(/\\s+\\/\\s+/)[0].replace(/\\([^)]*\\)/g, ' ').replace(/\\s+/g, ' ').trim();
  const opt = [...it.querySelectorAll('.ia-opt')].filter(vis);
  if (opt.length) { const groups = [...new Set(opt.map(o => o.closest('.ia-pick')))]; let out = [];
    for (const gr of groups) { const os = [...gr.querySelectorAll('.ia-opt')]; const o = os.find(o => nz(o.textContent) === nz(k1)) || os.find(o => nz(k).split(' ').includes(nz(o.textContent)) && nz(o.textContent)) || os.find(o => nz(k).includes(nz(o.textContent)) && nz(o.textContent).length > 1);
      if (!o) return 'выбор: нет варианта «' + k1 + '» среди ' + os.map(o => o.textContent).join('|'); tap(o); out.push(o.textContent); await sl(200) }
    return 'выбор ' + out.join(' + ') }
  const sls = [...it.querySelectorAll('.ia-slot')]; if (sls.length) { const o = sls.find(o => (o.dataset.lab || o.textContent).trim() === k.trim()) || sls.find(o => k.includes((o.dataset.lab || o.textContent).trim())); if (!o) return 'место: нет «' + k + '»'; tap(o); return 'место ' + k }
  const ch = [...it.querySelectorAll('.ia-parts .ia-chip')]; if (ch.length) { let rest = nz(k1); const out = [];
    while (rest) { const free = ch.filter(c => !out.includes(c)); const c = free.slice().sort((a, b) => b.textContent.length - a.textContent.length).find(c => { const t = nz(c.textContent); return t && (rest === t || rest.startsWith(t + ' ')) }); if (!c) break; out.push(c); rest = rest.slice(nz(c.textContent).length).trim() }
    if (rest) return 'кирпичики: не собрать «' + k1 + '» (осталось «' + rest + '»)';
    ch.filter(c => !out.includes(c)).forEach(c => out.push(c));      // знаки препинания (?, !, .) — в конец
    for (const c of out) { tap(c); await sl(150) } return 'кирпичики ' + out.length }
  const gaps = [...it.querySelectorAll('.gap.ia-w')]; if (gaps.length) { const allG = [...g.el.querySelectorAll('.gap.ia-w')];
    const parts = gaps.length > 1 ? k1.split(/\\s*(?:\\.\\.\\.|…|;|,| \\| )\\s*/).filter(Boolean) : [k1];
    for (let j = 0; j < gaps.length; j++) { const gp = gaps[j]; let kk = E.a.length === allG.length ? String(E.a[allG.indexOf(gp)].a).split(/\\s+\\/\\s+/)[0].replace(/\\([^)]*\\)/g, ' ').trim() : (parts[j] || parts[0]);
      gp.focus(); gp.textContent = kk; gp.dispatchEvent(new w.InputEvent('input', {bubbles: true})); await sl(80);
      gp.dispatchEvent(new w.KeyboardEvent('keydown', {key: 'Enter', bubbles: true, cancelable: true})); await sl(150) }
    if (d.activeElement && d.activeElement.blur) d.activeElement.blur(); return 'пропуски ' + gaps.length }
  if (it.querySelector('textarea,input')) return 'свободный ответ';
  return 'без поля ответа' }""" % W_

probs = 0; rows = []
def bad(s):
    global probs; probs += 1; print("✗ " + s)
pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: %d, host: "127.0.0.1", path: "/"})' % (BP + 1)], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = subprocess.Popen(["node", os.path.join(ROOT, "server.js"), "--test"], env=dict(os.environ, SIGNAL_PORT=str(BP)), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.0)
def wait_change(pg, before, ms):
    t0 = time.time()
    while (time.time() - t0) * 1000 < ms:
        pg.wait_for_timeout(250); s = pg.evaluate(SEE)
        if s.get("i") != before.get("i") or s.get("ck") != before.get("ck") or s.get("dk") != before.get("dk"): return s
    return pg.evaluate(SEE)
try:
    with sync_playwright() as p:
        br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
             "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
        errs = []
        tc, sc = mk(br, TW, TH, LES, nick="teach"), mk(br, SW, SH, LES)
        tp, sp = tc.new_page(), sc.new_page(); tp.on("pageerror", lambda e: errs.append("T " + str(e)[:150])); sp.on("pageerror", lambda e: errs.append("S " + str(e)[:150]))
        for pg in (tp, sp):
            pg.goto(SITE + "meet.html#" + CODE); pg.wait_for_selector(".mt-big", timeout=15000); pg.click(".mt-big"); pg.wait_for_timeout(1200)
        tp.wait_for_function("window.sdMeet && window.sdMeet.live === true", timeout=40000)
        sp.wait_for_function("window.sdMeet && window.sdMeet.live === true && window.sdMeet.verified === true", timeout=40000)
        tp.wait_for_timeout(4000)
        for pg in (tp, sp): pg.wait_for_function(f"() => {{ const w = {W_}; return w && w.__gm && w.__gm.groups && w.siteLX }}", timeout=30000)
        tp.wait_for_timeout(1500)
        L = tp.evaluate(LIST)
        if os.environ.get("DBG"):
            for pg in (tp, sp): pg.evaluate(f"""() => {{ const w = {W_}; w.__lg = []; const t0 = Date.now(); const f = (k, e) => {{ const st = e.detail && e.detail.st; w.__lg.push([k, Date.now() - t0, st ? [st.cur, st.cp, st.ns, st.ck] : Object.keys(e.detail || {{}}).join()]) }};
              w.document.addEventListener('gm:send', e => f('send', e)); w.document.addEventListener('gm:recv', e => f('recv', e)) }}""")
        print(f"== {LES} · учитель {TW}x{TH} · ученик {SW}x{SH} · упражнений {len(L)}")
        turn = 0
        for ex in L:
            if ONLY and ex["n"] not in ONLY: continue
            if ex["kind"] == "memo": continue
            tp.evaluate(f"() => {W_}.__gm.go({ex['i']})"); tp.wait_for_timeout(3200)
            a, b = tp.evaluate(SEE), sp.evaluate(SEE)
            for _ in range(6):
                if a.get("n") == b.get("n"): break
                sp.wait_for_timeout(1000); b = sp.evaluate(SEE)
            inter = ex["opts"] or ex["gaps"] or ex["slots"] or ex["bricks"] or ex["match"]
            head = f"-- {ex['n']} [{'ключ' if ex['key'] else 'без ключа'}{', ' + ex['m'] if ex['m'] else ''}; выбор {ex['opts']}, пропуски {ex['gaps']}, места {ex['slots']}, кирпичики {ex['bricks']}{', пары' if ex['match'] else ''}{', лото' if ex['loto'] else ''}] " + \
                   f"учитель {a.get('ck', 0) + 1}/{a.get('nck')} fx={a.get('fx')} · ученик {b.get('ck', 0) + 1}/{b.get('nck')} mir={b.get('mir')}"
            print(head)
            R = {"n": ex["n"], "inter": bool(inter), "key": ex["key"], "items": 0, "ok": 0, "adv": 0, "same": 0, "notes": []}
            if a.get("n") != b.get("n"): bad(f"{ex['n']}: разные упражнения (ученик на {b.get('n')})"); R["notes"].append("разные упражнения"); rows.append(R); continue
            if os.environ.get("DBG"):
                for _ in range(3):
                    print("   DBG pi", [pg.evaluate(f"() => {{ const g = {W_}.__gm.groups.find(x => x.el.classList.contains('gm-card')); return [g.pi, g.piMin, g.piSent, g.apPi, g.cks && g.cks.length, g.ck] }}") for pg in (tp, sp)]); tp.wait_for_timeout(2000)
                a, b = tp.evaluate(SEE), sp.evaluate(SEE)
                for nm, pg in (("T", tp), ("S", sp)): print("   DBG", nm, pg.evaluate(f"() => [{W_}.__lg.slice(0, 30), Date.now() % 100000, ({W_}.__gc || []).slice(-25)]"))
            if a.get("its") != b.get("its"):
                t0 = time.time()
                while time.time() - t0 < 7 and a.get("its") != b.get("its"): tp.wait_for_timeout(500); a, b = tp.evaluate(SEE), sp.evaluate(SEE)
                if a.get("its") != b.get("its"): bad(f"{ex['n']}: при входе разные пункты и через 10 с: учитель {a.get('its')} · ученик {b.get('its')}"); R["notes"].append("разное при входе")
                else: print(f"   (при входе страницы выровнялись за {3.2 + time.time() - t0:.1f} с)"); R["notes"].append(f"выровнялись за {3.2 + time.time() - t0:.0f} с")
            if not inter or ex["m"] == "open": print("   (без автопроверки: говорение / перевод / свободный ответ / мнение)"); rows.append(R); continue
            steps = 0
            while steps < min(MAXI, 40):
                steps += 1
                who = {"s": "s", "t": "t"}.get(WHO, "s" if turn % 2 == 0 else "t"); turn += 1
                P, Q = (sp, tp) if who == "s" else (tp, sp)
                before = P.evaluate(SEE)
                if before.get("n") != ex["n"]:
                    o2 = (Q.evaluate(SEE) or {}).get("n")
                    if o2 != before.get("n"): bad(f"{ex['n']}: экраны на разных упражнениях: {'ученик' if who == 's' else 'учитель'} {before.get('n')}, второй {o2}"); R["notes"].append("разные упражнения")
                    break      # упражнение решено — оба ушли дальше сами
                r = P.evaluate(ANS)
                if r == "страница без заданий":
                    print(f"   {'ученик' if who == 's' else 'учитель'}: страница {before.get('ck', 0) + 1} без заданий (только текст) — листает кнопкой ›")
                    P.evaluate(f"() => {W_}.__gm.ck({before.get('ck', 0) + 1})"); P.wait_for_timeout(2500); continue
                if r.startswith("страница решена"):
                    t2 = time.time(); aft0 = P.evaluate(SEE)
                    while time.time() - t2 < 6.5 and aft0.get("i") == before.get("i") and aft0.get("ck") == before.get("ck") and not aft0.get("end"): P.wait_for_timeout(300); aft0 = P.evaluate(SEE)
                    if aft0.get("i") != before.get("i") or aft0.get("ck") != before.get("ck") or aft0.get("end"):
                        print(f"   (страница уже решена собеседником — перешли дальше сами)"); continue
                if r.startswith(("страница решена", "колода: нет", "нет ключа", "пары: ключ без", "выбор: нет", "место: нет", "кирпичики: не", "свободный", "без поля", "нет пункта")):
                    print(f"   {who}: {r}"); R["notes"].append(r)
                    if r.startswith("страница решена"): bad(f"{ex['n']} кусок {before.get('ck', 0) + 1}: страница решена верно, но дальше не идёт")
                    break
                if os.environ.get("DBG"): P.wait_for_timeout(1500); print("   DBG", P.evaluate(f"() => {{ const w = {W_}, g = w.__gm.groups.find(x => x.el.classList.contains('gm-card')); const it = [...g.el.querySelectorAll('.it > p')].find(p => p.getClientRects().length && !p.closest('.gm-ck-off')); return [w.siteLX.ex(g.num).a[0], it && it.outerHTML.slice(0, 900), g.fxSt] }}"))
                aft = wait_change(P, before, 5200); Q.wait_for_timeout(1300)
                a2, b2 = (aft, Q.evaluate(SEE)) if who == "t" else (Q.evaluate(SEE), aft)
                if who == "s": a2, b2 = tp.evaluate(SEE), aft
                okst = False
                k = before.get("ck", 0); st = aft.get("st") or []
                if before.get("dk") or aft.get("dk"): okst = aft.get("dk") != before.get("dk") or aft.get("i") != before.get("i")
                elif before.get("kind") == "match": okst = aft.get("ck") != k or aft.get("i") != before.get("i")
                else: okst = (len(st) > k and st[k] == "ok") or (aft.get("i") != before.get("i")) or aft.get("ck") != k or (not before.get("fx") and aft.get("left", 9) < before.get("left", 0))
                pagewait = not before.get("fx") and before.get("kind") != "match" and aft.get("i") == before.get("i") and aft.get("ck") == k and aft.get("left", 0) > 0 and okst
                moved = aft.get("i") != before.get("i") or aft.get("ck") != before.get("ck") or aft.get("dk") != before.get("dk")
                same = a2.get("n") == b2.get("n") and a2.get("its") == b2.get("its") and a2.get("dk") == b2.get("dk")
                t1 = time.time()
                while not same and time.time() - t1 < 3.5:      # переход второго экрана идёт на 0,9–1,2 с позже — сравниваем, когда оба успокоились
                    tp.wait_for_timeout(400); a2, b2 = tp.evaluate(SEE), sp.evaluate(SEE); same = a2.get("n") == b2.get("n") and a2.get("its") == b2.get("its") and a2.get("dk") == b2.get("dk")
                    if who == "s": aft = b2
                    else: aft = a2
                R["items"] += 1; R["ok"] += okst; R["adv"] += moved; R["same"] += same
                last = before.get("ck", 0) >= before.get("nck", 1) - 1
                if os.environ.get("DBG"): print("   DBG au", P.evaluate(f"() => [{W_}.__gmAu, Date.now() % 100000, (() => {{ const g = {W_}.__gm.groups.find(x => x.el.classList.contains('gm-card')); return (g.cks || []).map(ch => ch.map(u => (Array.isArray(u) ? u[0] : u).tagName + ':' + (Array.isArray(u) ? u[0] : u).querySelectorAll('.gap.ia-w').length + ':' + [...(Array.isArray(u) ? u[0] : u).querySelectorAll('.gap.ia-w')].map(x => x.className.replace('gap ', '')).join('/')).join(' ')) }})()]"))
                print(f"   {'ученик' if who == 's' else 'учитель'} «{r}» → {'верно' if okst else 'НЕ ВЕРНО/нет реакции'}; {'дальше' if moved else 'стоит'} "
                      f"(учитель {a2.get('n')} {a2.get('ck', 0) + 1}/{a2.get('nck')} {a2.get('its')} · ученик {b2.get('n')} {b2.get('ck', 0) + 1}/{b2.get('nck')} {b2.get('its')})")
                if not okst: bad(f"{ex['n']} кусок {k + 1}: верный ответ не признан"); R["notes"].append(f"не признан ({r})")
                if not moved and not last and okst and not pagewait: bad(f"{ex['n']} кусок {k + 1}: нет перехода дальше")
                if not same: bad(f"{ex['n']} кусок {k + 1}: у учителя и ученика разное")
                if not moved and not pagewait:
                    if last or not okst: break
                if aft.get("n") != ex["n"]: break
            a3, b3 = tp.evaluate(SEE), sp.evaluate(SEE)
            if os.environ.get("DBG"):
                for nm, pg in (("T", tp), ("S", sp)): print("   DBG end", nm, pg.evaluate(f"() => {{ const w = {W_}, g = w.__gm.groups.find(x => x.el.classList.contains('gm-card')); return [g.num, (w.__lg || []).slice(-24), w.__gmErr, [...g.el.querySelectorAll('.gap.ia-w')].map(x => x.textContent + (x.classList.contains('fx-ok') ? '+' : '')).join('|')] }}"))
            t3 = time.time()
            while R["items"] and a3.get("n") == ex["n"] and not a3.get("end") and time.time() - t3 < 6: tp.wait_for_timeout(400); a3, b3 = tp.evaluate(SEE), sp.evaluate(SEE)
            print(f"   экран конца: учитель {'да' if a3.get('end') else 'нет'} · ученик {'да' if b3.get('end') else 'нет'}") if a3.get("end") or b3.get("end") else None
            if a3.get("n") != b3.get("n"): bad(f"{ex['n']}: после упражнения разные упражнения: учитель {a3.get('n')} · ученик {b3.get('n')}")
            R["end"] = "следующее упражнение" if a3.get("n") != ex["n"] else ("экран конца части" if a3.get("end") else "стоит на упражнении")
            print(f"   конец упражнения: {R['end']} (учитель {a3.get('n')} · ученик {b3.get('n')})")
            rows.append(R)
        if errs: bad("JS: " + "; ".join(sorted(set(errs))[:4]))
        tc.close(); sc.close(); br.close()
finally:
    own.terminate(); pub.terminate()
print("\nСВОДКА " + json.dumps(rows, ensure_ascii=False))
print(f"\nпроблем: {probs}"); sys.exit(1 if probs else 0)
