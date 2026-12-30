#!/usr/bin/env python3
"""🖍 30.12.2026: мелок (выделение текста в видеоуроке) исчезает у обоих, как только перелистнули — страницу упражнения или упражнение; назад вернулись — его нет.
Настоящий Sprich Meet, выделение мышью. python3 tools/test/meet_hl_audit.py [урок/partN.html] [преп. WxH] [ученик WxH]; SHOT=1 — снимки в /tmp/shots"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = sys.argv[1:]
import meet_winter_audit as M
from playwright.sync_api import sync_playwright
F = M.F; LES = "lessons/" + (A[0] if A else "de84_U17_B1_2026-12-29/part1.html"); wh = lambda i, d: tuple(map(int, (A[i] if len(A) > i else d).split("x"))); SHOT = os.environ.get("SHOT") == "1"
MARK = f"() => ({F}.document.querySelectorAll('.mt-hlL path').length)"; BLUE = f"() => String({F}.getSelection())"; SPOT = f"() => {F}.sdSpot"
TXT = f"""() => {{ const w = {F}, d = w.document, tw = d.createTreeWalker(d.querySelector('.page'), 4); let n; while ((n = tw.nextNode())) {{ if (!/[A-Za-zА-я]{{4,}} [A-Za-zА-я]{{3,}}/.test(n.data) || n.parentElement.closest('button,.ia-opt,.ia-ml,.ia-mr,.ia-chip,.sd-fx-bank,h2,h3,svg')) continue;
 const r = d.createRange(); r.selectNodeContents(n); const b = r.getClientRects()[0]; if (b && b.width > 60 && b.height > 8 && b.top > 0 && b.bottom < w.innerHeight - 40) {{ const e = d.elementFromPoint(b.left + 30, b.top + b.height / 2); if (e && (e === n.parentElement || n.parentElement.contains(e) || e.contains(n.parentElement))) return [b.left + 2, b.top + b.height / 2, Math.min(b.width - 4, 170)] }} }} return null }}"""
def main():
    a = M.start(); errs = []; P = 0
    def ok(c, s):
        nonlocal P; print(("✓ " if c else "✗ ") + s, flush=True); P += 0 if c else 1
    try:
        with sync_playwright() as p:
            br, tp, sp = M.pair(p, wh(1, "1440x900"), wh(2, "1366x768"), LES, errs); N = {"преподаватель": tp, "ученик": sp}
            def mark(pg):
                t = pg.evaluate(TXT)
                if not t: return False
                pg.mouse.move(t[0], t[1]); pg.mouse.down(); pg.mouse.move(t[0] + t[2] / 2, t[1], steps=4); pg.mouse.move(t[0] + t[2], t[1], steps=4); pg.mouse.up(); pg.wait_for_timeout(900); return True
            def gone(who, how):
                for n, pg in N.items(): m = pg.evaluate(MARK); ok(m == 0 and not pg.evaluate(BLUE), f"{who} выделил, {how}: у {n[:-2]}… следа нет ({m})")
            G = tp.evaluate(f"() => {F}.__gm.groups.length"); done = 0
            for i in range(G):
                tp.evaluate(f"i => {F}.__gm.go(i)", i); tp.wait_for_timeout(2600)
                for who, pg in N.items():
                    if not mark(pg): continue
                    m = [q.evaluate(MARK) for q in N.values()]; ok(all(m), f"упр. {i + 1}: {who} выделил — видно у обоих {m}"); done += 1
                    if SHOT and done < 3: tp.screenshot(path=f"/tmp/shots/hl_{done}.png")
                    k = tp.evaluate(f"() => ({F}.__gm.groups[{F}.__gm.std.cur()].cks || []).length"); c = tp.evaluate(f"() => {F}.__gm.groups[{F}.__gm.std.cur()].ck || 0")
                    turn = pg if who == "ученик" else tp                   # перелистывает тот же, кто выделил
                    if k > 1:
                        turn.evaluate(f"k => {F}.__gm.ck(k)", c + 1 if c + 1 < k else c - 1); turn.wait_for_timeout(150); ok(turn.evaluate(MARK) == 0, f"упр. {i + 1}: сразу после перелистывания следа нет"); turn.wait_for_timeout(1700); gone(who, "другая страница")
                        turn.evaluate(f"k => {F}.__gm.ck(k)", c); turn.wait_for_timeout(1700); gone(who, "вернулись назад")
                    else:
                        j = i + 1 if i + 1 < G else i - 1; turn.evaluate(f"i => {F}.__gm.go(i)", j); turn.wait_for_timeout(2600); gone(who, "другое упражнение"); turn.evaluate(f"i => {F}.__gm.go(i)", i); turn.wait_for_timeout(2600); gone(who, "вернулись к упражнению")
            # перелистнул и сразу выделил на новом месте — новое остаётся у обоих
            tp.evaluate(f"() => {F}.__gm.go(1)"); tp.wait_for_timeout(700); mk = mark(tp); tp.wait_for_timeout(1800); m = [q.evaluate(MARK) for q in N.values()]; ok(not mk or all(m), f"выделил сразу после перелистывания — осталось у обоих {m}")
            ok(done >= 4, f"проверено выделений: {done}"); ok(not errs, f"ошибок JS нет {errs[:3]}")
    finally:
        for x in a: x.terminate()
    print("ИТОГ: замечаний", P); return 1 if P else 0
if __name__ == "__main__": sys.exit(main())
