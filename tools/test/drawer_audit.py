#!/usr/bin/env python3
"""30.12.2026: панели из-под значков полос (таблицы, 💡, ℹ️, 🧭) — у обоих в настоящем видеоуроке: целиком между полосами и под окнами видео, упражнение не сдвигают, сами уходят через 10 с.
python3 tools/test/drawer_audit.py [урок/partN.html] [преп. WxH] [ученик WxH]; SHOT=1 — снимки в /tmp/shots"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = sys.argv[1:]
import meet_winter_audit as M
from playwright.sync_api import sync_playwright
F = M.F; LES = "lessons/" + (A[0] if A else "de84_U17_B1_2026-12-29/part1.html"); wh = lambda i, d: tuple(map(int, (A[i] if len(A) > i else d).split("x")))
ST = f"""() => {{ const w = {F}, d = w.document, V = [...d.querySelectorAll('.sd-dw')].filter(x => !x.hidden && !x.classList.contains('dw-out')), W = d.documentElement.clientWidth, rw = w.sdRailGeo.w, H = w.innerHeight;
 const E = [...d.querySelectorAll('.gm-show, .gm-show p, .gm-show .gap, .gm-show td, .page')].filter(x => x.offsetWidth).slice(0, 60).map(x => {{ const r = x.getBoundingClientRect(); return [r.left, r.top, r.width].map(Math.round) }});
 return {{ n: V.length, bad: V.map(x => x.getBoundingClientRect()).filter(r => r.left < rw - 1 || r.right > W - rw + 1 || r.top < w.sdRing.y0 - 1 || r.bottom > H + 1).map(r => [r.left, r.top, r.right, r.bottom].map(Math.round)), pos: JSON.stringify(E) }} }}"""
def main():
    a = M.start(); errs = []; P = 0
    def ok(c, s):
        nonlocal P; print(("✓ " if c else "✗ ") + s, flush=True); P += 0 if c else 1
    try:
        with sync_playwright() as p:
            br, tp, sp = M.pair(p, wh(1, "1440x900"), wh(2, "1366x650"), LES, errs); N = {"преподаватель": tp, "ученик": sp}
            for num in ("1.0", "1.3", "1.5"):
                i = tp.evaluate(f"n => {F}.__gm.groups.findIndex(g => g.num === n)", num)
                if i < 0: continue
                tp.evaluate(f"i => {F}.__gm.go(i)", i); tp.wait_for_timeout(3500)
                for who, pg in N.items():
                    n = pg.evaluate(f"() => {F}.document.querySelectorAll('.sd-tp-b').length"); K = [f"[...d.querySelectorAll('.sd-tp-b')][{k}]" for k in (0, 5, n - 14, n - 1)] + [f"[...d.querySelectorAll('.sd-gm-rb')].find(x => x.textContent === '{t}')" for t in ("ℹ️", "💡")] + ["d.querySelector('.sd-gm-cmp')"]
                    base = pg.evaluate(ST)["pos"]; bad = []; mv = 0; op = 0
                    for q in K:
                        if not pg.evaluate(f"() => {{ const d = {F}.document, b = {q}; if (!b || !b.offsetWidth) return 0; b.click(); return 1 }}"): continue
                        pg.wait_for_timeout(1300); s = pg.evaluate(ST); op += s["n"] > 0; bad += s["bad"]; mv += s["pos"] != base
                        if os.environ.get("SHOT") == "1" and "💡" in q: pg.screenshot(path=f"/tmp/shots/dr_{who[0]}_{num}.png")
                    ok(op >= 5 and not bad and not mv, f"{num} · {who}: открылось {op}, за краем {bad}, упражнение сдвинулось {mv} раз")
            for pg in N.values(): pg.evaluate(f"() => {{ const d = {F}.document; if ({F}.sdTips) {F}.sdTips.close(); [...d.querySelectorAll('.sd-tp-b')][3].click() }}"); pg.mouse.move(700, 640)
            tp.wait_for_timeout(8000); x = [q.evaluate(ST)["n"] for q in N.values()]; ok(all(x), f"через 8 с ещё открыты {x}"); tp.wait_for_timeout(3500); x = [q.evaluate(ST)["n"] for q in N.values()]; ok(not any(x), f"через 11,5 с ушли {x}")
            ok(not errs, f"ошибок JS нет {errs[:3]}")
    finally:
        for x in a: x.terminate()
    print("ИТОГ: замечаний", P); return 1 if P else 0
if __name__ == "__main__": sys.exit(main())
