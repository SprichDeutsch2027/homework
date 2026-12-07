# 07.12: интерактив страницы урока (interact.py, window.__ia v2) во время видеоурока — преподаватель видит, что нажимает ученик, и наоборот:
# выбор [… / …], пары, лото, кирпичики, рамка слов и пропуски, ↺; преподаватель пришёл позже / перезагрузил — получает всё; в браузер преподавателя не пишется.
# Стенд — как meet_signal_test.py (нужен `npm i peer@1` в /tmp/ref). python3 tools/signal/test/meet_ia_test.py <хранилище>   ONLY=uk,ru  SHOT=1
import os, sys, time, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])

LESSON = os.environ.get("LESSON") or next(d for d in sorted(os.listdir(os.path.join(HW, "lessons")))
    if os.path.isfile(os.path.join(HW, "lessons", d, "part2.html")) and "__iaLayer = 2" in open(os.path.join(HW, "lessons", d, "part2.html"), encoding="utf-8").read())
P1, P2 = f"lessons/{LESSON}/part1.html", f"lessons/{LESSON}/part2.html"
SHOT = os.environ.get("SHOT")
W = "document.querySelector('#mt-site').contentWindow"

def frame_go(pg, path):
    pg.evaluate(f"{W}.location.href = '{SITE}{path}'")
    pg.wait_for_function("(() => { try { const w = " + W + "; return w.location.href.includes('" + path + "') && w.document.readyState === 'complete' && !!w.siteMN && !!(w.__ia && w.__ia.ready) } catch (e) { return false } })()", timeout=20000)
    pg.wait_for_timeout(1500)

def fe(pg, body):            # выполнить в окне рамки: d — документ, w — окно
    return pg.evaluate(f"(() => {{ const w = {W}, d = w.document; {body} }})()")

def click(pg, sel, i=0):
    return fe(pg, f"const e = d.querySelectorAll({json.dumps(sel)})[{i}]; if (!e) return false; e.scrollIntoView({{block: 'center'}}); e.click(); return true")

def look(pg):                # что видно в упражнениях: выбор, пары, лото, сборка, пропуски, места
    return fe(pg, """return [...d.querySelectorAll('.page .ex')].map(ex => ({
      opt: [...ex.querySelectorAll('.ia-opt')].map((b, i) => b.classList.contains('on') ? i : -1).filter(i => i >= 0).join(','),
      pair: [...ex.querySelectorAll('.cb')].map(c => c.textContent.trim()).join(','),
      loto: [...ex.querySelectorAll('td.ia-on')].length,
      build: [...ex.querySelectorAll('.ia-build')].map(b => [...b.children].map(c => c.textContent).join(' ')).join('|'),
      gap: [...ex.querySelectorAll('.ia-w')].map(g => g.textContent.trim()).join('|'),
      slot: [...ex.querySelectorAll('.ia-slot.ia-c')].length }))""")

def wait_same(a, b, ms=6000):
    t0 = time.time()
    while time.time() - t0 < ms / 1000:
        la, lb = look(a), look(b)
        if la == lb: return True, la, lb
        a.wait_for_timeout(300)
    return False, la, lb

def diff(la, lb): return [(i, x, y) for i, (x, y) in enumerate(zip(la, lb)) if x != y][:3]

def run(browser, lang):
    T = f"[{lang}]"; print("—", T, LESSON, flush=True)
    KEY.clear(); LIVE.clear(); srv = {"t": OWN, "s": OWN}
    tc, tp, te = mk(browser, False, srv, nick="teach"); tc.add_init_script(f"localStorage.setItem('wr_ui_l', '{lang}')")
    sc, sp, se = mk(browser, False, srv); sc.add_init_script(f"localStorage.setItem('wr_ui_l', '{lang}')")
    enter(tp); time.sleep(1.5); enter(sp)
    ok(f"{T} связь", live(tp) and live(sp)); sp.wait_for_function("window.sdMeet.verified === true", timeout=20000); time.sleep(1.5)

    # ученик начал на части 1, пока преподаватель ещё не на ней
    frame_go(sp, P1)
    click(sp, ".ia-opt", 1); click(sp, ".ia-ml", 0); click(sp, ".ia-mr", 2); sp.wait_for_timeout(600)
    frame_go(tp, P1)
    s, la, lb = wait_same(tp, sp)
    ok(f"{T} преподаватель пришёл позже — видит сделанное учеником", s and any(x["opt"] for x in la) and any(x["pair"].strip(",") for x in la))
    if not s: print("   ", diff(la, lb))

    # ученик: пропуск рамкой слов (нажать слово, потом пропуск) и вписать от руки
    had_bank = fe(sp, "return !!d.querySelector('.ia-bank .ia-chip')")
    if had_bank:
        click(sp, ".ia-bank .ia-chip", 0); click(sp, ".ia-w", 0); sp.wait_for_timeout(300)
    fe(sp, "const g = d.querySelectorAll('.ia-w')[1]; g.focus(); d.execCommand('insertText', false, 'pancakes'); g.blur(); return 1")
    s, la, lb = wait_same(tp, sp)
    ok(f"{T} рамка слов и пропуск от руки — у преподавателя", s and "pancakes" in json.dumps(la, ensure_ascii=False) and (not had_bank or la != []))
    if not s: print("   ", diff(la, lb))

    # часть 2: выбор, места, кирпичики, лото, пары — оба на одной странице
    frame_go(tp, P2); frame_go(sp, P2)
    click(sp, ".ia-opt", 0); click(sp, ".ia-opt", 3)
    click(sp, ".ia-slot", 1)
    n_chip = fe(sp, "const p = d.querySelector('.ia-parts'); return p ? p.children.length : 0")
    for k in (2, 0): click(sp, ".ia-parts .ia-chip", k)
    click(sp, "td.ia-cell", 0); click(sp, "td.ia-cell", 1)
    click(sp, ".ia-ml", 1); click(sp, ".ia-mr", 0)
    s, la, lb = wait_same(tp, sp)
    ok(f"{T} часть 2: выбор, место слова, кирпичики, лото, пары — у преподавателя то же", s and sum(1 for x in la if x["opt"]) >= 1 and any(x["loto"] == 2 for x in la) and any(x["build"] for x in la) and any(x["slot"] for x in la))
    if not s: print("   ", diff(la, lb))
    ok(f"{T} кирпичики — в том же порядке", s and n_chip >= 3 and any(len(x["build"].split(" ")) >= 2 for x in la))

    # преподаватель нажимает сам — видит ученик
    click(tp, ".ia-opt", 5); click(tp, "td.ia-cell", 4)
    s, la, lb = wait_same(sp, tp)
    ok(f"{T} преподаватель нажал — ученик видит", s and any(x["loto"] == 3 for x in la))
    if not s: print("   ", diff(la, lb))

    # ученик пишет в пропуске, преподаватель в это время тоже в упражнении — набранное преподавателем не теряется
    gi = fe(tp, "const gs = [...d.querySelectorAll('.ia-w')]; const g = gs.find(g => g.closest('.ex') === gs[0].closest('.ex') && g !== gs[0]) || gs[0]; g.focus(); d.execCommand('insertText', false, 'Lehrer'); return gs.indexOf(g)")
    fe(sp, "const g = d.querySelectorAll('.ia-w')[0]; g.focus(); d.execCommand('insertText', false, 'eggs'); g.blur(); return 1"); sp.wait_for_timeout(1200)
    still = fe(tp, f"const g = d.querySelectorAll('.ia-w')[{gi}]; return d.activeElement === g && g.textContent.includes('Lehrer')")
    ok(f"{T} пока преподаватель пишет — фокус и текст на месте", still)
    fe(tp, "d.activeElement && d.activeElement.blur(); return 1")
    s, la, lb = wait_same(tp, sp)
    ok(f"{T} после — у обоих и «eggs», и «Lehrer»", s and "eggs" in json.dumps(la) and "Lehrer" in json.dumps(la))
    if not s: print("   ", diff(la, lb))
    if not (s and "Lehrer" in json.dumps(la)): print("   gaps t:", [x["gap"] for x in la if x["gap"]], "\n   gaps s:", [x["gap"] for x in lb if x["gap"]])

    # 📌 пометка у строки упражнения переживает перестройку
    pin = fe(tp, "const el = [...d.querySelectorAll('.page .ex .ia-pick')].map(x => x.closest('p,li'))[0]; return !!(el && w.siteMN.add(el, 'Merk dir das'))"); tp.wait_for_timeout(2500)
    click(sp, ".ia-opt", 1); sp.wait_for_timeout(1500)
    pins = fe(tp, "return d.querySelectorAll('.smn-c, .smn-pin').length")
    ok(f"{T} пометка на полях на месте после изменений ученика", pin and pins >= 1)

    # перезагрузка у преподавателя — всё снова от ученика; в браузер преподавателя ничего не записано
    frame_go(tp, P2)
    s, la, lb = wait_same(tp, sp)
    ok(f"{T} преподаватель перезагрузил — получил всё у ученика", s)
    if not s: print("   ", diff(la, lb))
    kept_t = tp.evaluate(f"(() => {{ const L = {W}.localStorage; return Object.keys(L).filter(k => k.startsWith('ia1:')).map(k => L.getItem(k)).join(' ') }})()")
    ok(f"{T} у преподавателя ответы ученика не сохраняются в его браузере", not any(w in kept_t for w in ("pancakes", "eggs", '"l":{"0')))
    if any(w in kept_t for w in ("pancakes", "eggs")): print("   ", kept_t[:300])
    keys_s = sp.evaluate(f"Object.keys({W}.localStorage).filter(k => k.startsWith('ia1:'))")
    ok(f"{T} у ученика всё сохранено в его браузере", len(keys_s) >= 2)

    # ↺ у ученика — чисто у обоих
    ex_i = fe(sp, "const r = d.querySelector('.ex .ia-reset'); const exs = [...d.querySelectorAll('.page .ex')]; const i = exs.indexOf(r.closest('.ex')); r.click(); return i")
    s, la, lb = wait_same(tp, sp)
    ok(f"{T} ↺ у ученика — упражнение чистое и у преподавателя", s and not la[ex_i]["opt"] and not la[ex_i]["gap"].strip("|"))

    # ученик перезагрузил страницу — сделанное на месте и у преподавателя то же
    frame_go(sp, P2)
    s, la, lb = wait_same(tp, sp)
    ok(f"{T} ученик перезагрузил — всё на месте, у обоих одинаково", s and any(x["loto"] == 3 for x in la))
    if SHOT: tp.screenshot(path=f"/tmp/ia_t_{lang}.png"); sp.screenshot(path=f"/tmp/ia_s_{lang}.png")
    ok(f"{T} без ошибок JS", not te and not se)
    if te or se: print(te, se)
    tc.close(); sc.close()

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
