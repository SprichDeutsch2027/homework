# Sprich Meet (04.12): свёрнутые кнопки и плашка «Ученик сейчас», вид «по бокам упражнения».
# Тот же стенд, что meet_signal_test.py (два Chrome, имитация Code.gs, эталонный PeerJS в /tmp/ref, свой server.js).
# python3 tools/signal/test/meet_view_test.py <хранилище>     SHOT=1 — снимки в /tmp/view_*.png
import os, re, sys, time
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "meet_signal_test.py"), encoding="utf-8").read()
exec(src[:src.index("def scenario(")])          # mk, enter, live, ok, own_up, имитация Code.gs

LESSON = next(d for d in sorted(os.listdir(os.path.join(HW, "lessons"))) if os.path.isfile(os.path.join(HW, "lessons", d, "part1.html")))
SHOT = os.environ.get("SHOT")
vis = lambda pg, sel: pg.evaluate(f"(() => {{ const e = document.querySelector('{sel}'); return !!(e && e.offsetParent !== null && e.getBoundingClientRect().width > 0) }})()")
rect = lambda pg, sel: pg.evaluate(f"(() => {{ const r = document.querySelector('{sel}').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom] }})()")

def text_col(pg):           # левая и правая граница текста .page в рамке (контентная область)
    return pg.evaluate("""(() => { const d = document.querySelector('#mt-site').contentDocument, p = d.querySelector('.page'); if (!p) return null;
      const r = p.getBoundingClientRect(), cs = getComputedStyle(p); return [r.left + parseFloat(cs.paddingLeft), r.right - parseFloat(cs.paddingRight)] })()""")

def frame_go(pg, path):
    pg.evaluate(f"document.querySelector('#mt-site').contentWindow.location.href = '{SITE}{path}'")
    pg.wait_for_function("(() => { try { const d = document.querySelector('#mt-site').contentDocument; return d && d.readyState === 'complete' && !!d.querySelector('.page') } catch (e) { return false } })()", timeout=20000)
    time.sleep(1.6)

def dev_check(pg, key, on):
    if not vis(pg, ".mt-dv"): pg.click('.mt-bar [data-a="dev"]'); time.sleep(.4)
    c = pg.locator(f'.mt-dv [data-d="{key}"]')
    if c.is_checked() != on: c.evaluate("e => e.click()"); time.sleep(1.2)
    pg.click('.mt-bar [data-a="dev"]'); time.sleep(.4)

def run(browser, lang, width):
    title = f"вид ({lang}, {width})"; print("—", title, flush=True)
    KEY.clear(); LIVE.clear(); srv = {"t": OWN, "s": OWN}
    tc, tp, te = mk(browser, False, srv, nick="teach"); sc, sp, se = mk(browser, True, srv)
    tp.set_viewport_size({"width": width, "height": 820})
    for pg in (tp, sp): pg.add_init_script(f"localStorage.setItem('wr_ui_l', '{lang}')")
    enter(tp); time.sleep(1.5); enter(sp)
    ok(f"{title}: связь", live(tp) and live(sp))
    sp.wait_for_function("window.sdMeet.verified === true", timeout=20000); time.sleep(2)
    bad = "ыэёъ" if lang == "uk" else "іїєґ"

    # 1. свернуть кнопки
    n0 = tp.evaluate("[...document.querySelectorAll('.mt-bar>button')].filter(b => b.offsetParent).length")
    tp.click('.mt-bar [data-a="fold"]'); time.sleep(.4)
    n1 = tp.evaluate("[...document.querySelectorAll('.mt-bar>button')].filter(b => b.offsetParent).length")
    ok(f"{title}: кнопки свёрнуты в одну ({n0} → {n1})", n0 >= 6 and n1 == 1)
    tp.evaluate("document.querySelector('.mt-bar [data-a=\"mic\"]').click()"); time.sleep(.3)
    ok(f"{title}: свёрнуто и микрофон выключен — красная точка", tp.evaluate("document.querySelector('.mt-bar .fold').classList.contains('warn')"))
    tp.evaluate("document.querySelector('.mt-bar [data-a=\"mic\"]').click()"); time.sleep(.3)
    ok(f"{title}: подсказка кнопки без букв другого языка", not any(ch in tp.get_attribute('.mt-bar .fold', 'title').lower() for ch in bad))
    if SHOT: tp.screenshot(path=f"/tmp/view_fold_{lang}_{width}.png")
    tp.click('.mt-bar [data-a="fold"]'); time.sleep(.4)
    ok(f"{title}: кнопки развёрнуты", tp.evaluate("[...document.querySelectorAll('.mt-bar>button')].filter(b => b.offsetParent).length") == n0)

    # 2. плашка «Ученик сейчас»
    tp.wait_for_selector(".mt-pg:not([hidden])", timeout=15000)
    tp.click(".mt-pg .mt-fold"); time.sleep(.4)
    ok(f"{title}: плашка свёрнута в «📍 …»", vis(tp, ".mt-pg .mt-pgc") and not vis(tp, ".mt-pg .mt-row") and tp.evaluate("localStorage.sd_meet_fpg") == "1")
    chip = tp.inner_text(".mt-pg .mt-pgc"); ok(f"{title}: подпись «{chip.strip()}» без букв другого языка", not any(ch in chip.lower() for ch in bad))
    tp.click(".mt-pg .mt-pgc"); time.sleep(.4)
    ok(f"{title}: плашка развёрнута", vis(tp, ".mt-pg .mt-row") and not vis(tp, ".mt-pg .mt-pgc"))

    # 3. по бокам упражнения
    frame_go(tp, f"lessons/{LESSON}/part1.html")
    tc0 = text_col(tp)
    dev_check(tp, "side", True); time.sleep(1.5)
    ok(f"{title}: окно стало «по бокам»", tp.evaluate("document.querySelector('.mt-dock').classList.contains('side')"))
    me, th, bar = rect(tp, ".mt-me"), rect(tp, ".mt-them"), rect(tp, ".mt-bar")
    tc1 = text_col(tp)
    print("   текст", tc0, "→", tc1, " вы", me, " ученик", th, " кнопки", bar)
    ok(f"{title}: вы — слева от текста", me[2] <= tc1[0] + 1)
    ok(f"{title}: ученик — справа от текста", th[0] >= tc1[1] - 1)
    ok(f"{title}: кнопки — под учеником, текст не закрывают", bar[0] >= tc1[1] - 1 and bar[1] >= th[3])
    ok(f"{title}: окна вверху, под шапкой сайта", abs(me[1] - th[1]) < 2 and 40 < me[1] < 140)
    ok(f"{title}: окна в пределах экрана", me[0] >= 0 and th[2] <= width)
    ok(f"{title}: видео ученика идёт", tp.evaluate("(() => { const v = document.querySelector('.mt-them video'); return v.videoWidth > 0 && !v.paused })()"))
    tp.evaluate("document.querySelector('#mt-site').contentWindow.scrollTo(0, 900)"); time.sleep(1.4)
    ok(f"{title}: при прокрутке окна остаются вверху", abs(rect(tp, ".mt-me")[1] - me[1]) < 2)
    tp.click('.mt-bar [data-a="fold"]'); time.sleep(.4)
    if SHOT: tp.screenshot(path=f"/tmp/view_side_{lang}_{width}.png")
    tp.click('.mt-bar [data-a="fold"]'); time.sleep(.3)
    tp.click('.mt-bar [data-a="size"]'); time.sleep(1.5)
    me2 = rect(tp, ".mt-me"); tc2 = text_col(tp)
    ok(f"{title}: другой размер — по-прежнему не закрывает текст", me2[2] <= tc2[0] + 1 and rect(tp, ".mt-them")[0] >= tc2[1] - 1)
    frame_go(tp, f"lessons/{LESSON}/part2.html"); time.sleep(.5)
    tc3 = text_col(tp)
    ok(f"{title}: другая часть урока — тоже по бокам", tp.evaluate("document.querySelector('.mt-dock').classList.contains('side')") and rect(tp, ".mt-me")[2] <= tc3[0] + 1 and rect(tp, ".mt-them")[0] >= tc3[1] - 1)
    dev_check(tp, "split", True); time.sleep(1)
    ok(f"{title}: «два окна рядом» выключает «по бокам»", not tp.evaluate("document.querySelector('.mt-dock').classList.contains('side')") and tp.evaluate("localStorage.sd_meet_side") == "0"
       and not tp.evaluate("document.querySelector('#mt-site').contentDocument.documentElement.classList.contains('mt-side')"))
    tc4 = text_col(tp); ok(f"{title}: страница вернулась к обычной ширине", abs((tc4[1] - tc4[0]) - (tc0[1] - tc0[0])) < 2)
    dev_check(tp, "split", False)
    if not vis(sp, ".mt-dv"): sp.click('.mt-bar [data-a="dev"]'); time.sleep(.4)
    ok(f"{title}: на телефоне ученика пункта «по бокам» нет", sp.locator('.mt-dv [data-d="side"]').count() == 0)
    sp.click('.mt-bar [data-a="dev"]')
    ok(f"{title}: без ошибок JS", not te and not se)
    if te or se: print(te, se)
    tc.close(); sc.close()

def student_desktop(browser):
    title = "ученик на ноутбуке, по бокам"; print("—", title, flush=True)
    KEY.clear(); LIVE.clear(); srv = {"t": OWN, "s": OWN}
    tc, tp, te = mk(browser, False, srv, nick="teach"); sc, sp, se = mk(browser, False, srv)
    sp.add_init_script("localStorage.setItem('sd_meet_side', '1')")
    enter(tp); time.sleep(1.5); enter(sp)
    ok(f"{title}: связь", live(tp) and live(sp))
    time.sleep(2); frame_go(sp, f"lessons/{LESSON}/part1.html"); time.sleep(1)
    tcol = text_col(sp); me, th = rect(sp, ".mt-me"), rect(sp, ".mt-them")
    ok(f"{title}: преподаватель слева, ученик (вы) справа", th[2] <= tcol[0] + 1 and me[0] >= tcol[1] - 1)
    if SHOT: sp.screenshot(path="/tmp/view_student_side.png")
    ok(f"{title}: без ошибок JS", not te and not se)
    if te or se: print(te, se)
    tc.close(); sc.close()

pub = subprocess.Popen(["node", "-e", 'require("peer").PeerServer({port: 9002, host: "127.0.0.1", path: "/"})'], cwd="/tmp/ref", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
own = own_up()
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream",
         "--disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights"])
    run(br, "ru", 1280); run(br, "uk", 1600); run(br, "uk", 1100)
    student_desktop(br)
    br.close()
pub.terminate(); own.terminate()
bad = sum(1 for r in res if r[0] == "✗")
print(f"\nитого: {len(res) - bad}/{len(res)}")
sys.exit(1 if bad else 0)
