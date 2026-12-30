#!/usr/bin/env python3
"""▮ 30.12.2026: видеоурок вдвоём с боковыми полосами (настоящий Sprich Meet). Проверяет: окна рядом вверху, ученик слева, преподаватель справа — у обоих; уголок окна тянется, упражнение остаётся под окнами,
полосы не меняются; размер текста у каждого свой; доска посередине, слова уходят за стекло и не ложатся на упражнение; кнопки не налезают. SHOT=1 — снимки в /tmp/shots.
python3 tools/test/meet_rail_audit.py [урок/partN.html] [преп. WxH] [ученик WxH]"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = sys.argv[1:]
import meet_winter_audit as M
from playwright.sync_api import sync_playwright
F = M.F; LES = "lessons/" + (A[0] if A else "de18_U16_Starter_2026-12-29/part1.html"); TW = tuple(map(int, (A[1] if len(A) > 1 else "1440x900").split("x"))); SW = tuple(map(int, (A[2] if len(A) > 2 else "1366x650").split("x"))); SHOT = os.environ.get("SHOT") == "1"
JS = re.search(r'JS = r"""(.*?)"""', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rail_audit.py"), encoding="utf-8").read(), re.S).group(1)
IN = f"() => {{ const w = {F}; return w.eval({JS!r})() }}"
GEO = f"() => {{ const w = {F}, q = s => {{ const e = document.querySelector(s); const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(Math.round) }}, P = w.document.querySelector('.page').getBoundingClientRect(), R = w.sdRing; return {{ me: q('.mt-me'), them: q('.mt-them'), top: Math.round(P.top), rail: w.sdRailGeo.w, z: R.z, x0: R.x0, x1: R.x1, W: innerWidth }} }}"
WORDS = f"""() => {{ const w = {F}, d = w.document, C = [...d.querySelectorAll('.page .gm-show .gm-lens,.page>.sd-fx-bank .ia-chip')].map(e => e.getBoundingClientRect()).filter(r => r.width > 4), V = ['.mt-me', '.mt-them'].map(s => document.querySelector(s).getBoundingClientRect());
 return [...d.querySelectorAll('.smn-rg')].map(g => {{ const r = g.querySelector('.hf.w').getBoundingClientRect(), hit = X => X.some(b => Math.min(r.right, b.right) - Math.max(r.left, b.left) > 6 && Math.min(r.bottom, b.bottom) - Math.max(r.top, b.top) > 8); return [g.querySelector('.hf.w').textContent, +getComputedStyle(g).opacity, g.classList.contains('under') ? 0 : hit(C) ? 'на упражнении' : hit(V) ? 'на видео' : r.left < w.sdRing.x0 || r.right > w.sdRing.x1 ? 'на полосе' : 0] }}) }}"""
def main():
    a = M.start(); errs = []; probs = 0
    def ok(c, s):
        nonlocal probs; print(("✓ " if c else "✗ ") + s); probs += 0 if c else 1
    try:
        with sync_playwright() as p:
            br, tp, sp = M.pair(p, TW, SW, LES, errs); phone = SW[0] < 760; both = [("преподаватель", tp)] + ([] if phone else [("ученик", sp)])
            def allok(tag):
                for n, pg in both:
                    b = pg.evaluate(IN); g = pg.evaluate(GEO); v = [g["me"], g["them"]]; under = g["top"] >= max(x[3] for x in v) - 1; side = min(x[0] for x in v) >= g["x0"] - 1 and max(x[2] for x in v) <= g["x1"] + 1
                    ok(not b and under and side, f"{tag} · {n}: {'; '.join(b[:3]) or 'наложений нет'}, упражнение {'под окнами' if under else 'НА ОКНАХ'}{'' if side else ', окна на полосах'}")
            for n, pg in both:
                g = pg.evaluate(GEO); L, R = (g["them"], g["me"]) if n == "преподаватель" else (g["me"], g["them"]); ok(L[2] <= R[0] and abs((L[0] + R[2]) / 2 - g["W"] / 2) < 3 and L[1] == R[1], f"{n}: ученик слева, преподаватель справа, по центру {L} {R}")
            allok("начало"); r0 = [pg.evaluate(GEO) for _, pg in both]
            for n, pg in both:                                   # уголок вниз — больше, потом меньше
                for dy, t in ((400, "окна самые большие"), (-900, "окна самые маленькие"), (90, "окна средние")):
                    b = pg.query_selector(".mt-rsz.r").bounding_box(); x, y = b["x"] + 15, b["y"] + 15; pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x, y + dy / 2, steps=4); pg.mouse.move(x, y + dy, steps=6); pg.mouse.up(); pg.wait_for_timeout(1300)
                    g = pg.evaluate(GEO); i = [k for k, _ in both].index(n); ok(g["rail"] == r0[i]["rail"] and g["z"] == r0[i]["z"], f"{n}, {t}: полосы и шрифт те же ({g['me']})"); allok(t)
                    if SHOT and dy == 400: pg.screenshot(path=f"/tmp/shots/mr_{'t' if pg is tp else 's'}_big.png")
            z0 = tp.evaluate(GEO)["z"]
            if not phone:
                for _ in range(5): sp.keyboard.press("Control+Equal")
                sp.wait_for_timeout(900); ok(sp.evaluate(GEO)["z"] > 1.5 * r0[1]["z"] and tp.evaluate(GEO)["z"] == z0, "Ctrl + у ученика: текст крупнее только у него"); allok("текст ученика 180 %")
            for w in ("der Bahnhof", "geradeaus — прямо", "die Ampel", "links abbiegen", "Entschuldigung, wie komme ich zum Bahnhof?", "die Kreuzung", "über die Brücke gehen"):
                tp.evaluate(f"() => {F}.document.querySelector('.smn-pentab').click()"); tp.wait_for_timeout(500); tp.keyboard.type(w, delay=6)
                if w == "der Bahnhof":
                    tp.wait_for_timeout(900)
                    for n, pg in both:
                        q = pg.evaluate(f"() => {{ const w = {F}, e = w.document.querySelector('.smn-pen,.smn-pg'), r = e && e.getBoundingClientRect(); return e && {{ l: r.left, r: r.right, t: r.top, b: r.bottom, x0: w.sdRing.x0, x1: w.sdRing.x1, y: w.sdRing.yc, tx: (e.querySelector('textarea') || {{}}).value || e.textContent }} }}"); ok(bool(q) and q["l"] >= q["x0"] and q["r"] <= q["x1"] and q["t"] >= q["y"] and q["b"] <= pg.viewport_size["height"] and abs((q["l"] + q["r"]) - (q["x0"] + q["x1"])) < 4 and "Bahnhof" in q["tx"], f"доска посередине · {n}")
                tp.keyboard.press("Enter"); tp.wait_for_timeout(700)
            tp.wait_for_timeout(4500)
            for n, pg in both:
                W = pg.evaluate(WORDS); ok(len(W) >= 5 and not [x for x in W if x[2]], f"слова за стеклом · {n}: {[x[0] for x in W]} {[x for x in W if x[2]]}")
                if SHOT: pg.screenshot(path=f"/tmp/shots/mr_{'t' if pg is tp else 's'}_words.png")
            N = tp.evaluate(f"() => {F}.__gm.groups.length")
            for i in range(N):
                tp.evaluate(f"i => {F}.__gm.go(i)", i); tp.wait_for_timeout(2600); allok(f"упр. {i + 1}/{N}"); same = f"() => {{ const g = {F}.__gm; return [g.std.cur(), g.groups[g.std.cur()].ck || 0] + '' }}"; ok(tp.evaluate(same) == sp.evaluate(same), f"упр. {i + 1}: у обоих одно и то же")
                for n, pg in both:
                    W = [x for x in pg.evaluate(WORDS) if x[2]]; ok(not W, f"слова не на упражнении · {n} {W}")
            if phone and SHOT: sp.screenshot(path="/tmp/shots/mr_phone.png")
            ok(not errs, f"ошибок JS нет {errs[:3]}")
    finally:
        for x in a: x.terminate()
    print("ИТОГ: замечаний", probs); return 1 if probs else 0
if __name__ == "__main__": sys.exit(main())
