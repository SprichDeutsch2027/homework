#!/usr/bin/env python3
"""12.12: «мигание» упражнения во время видеоурока. Слой interact.py (v2) перестраивал всё упражнение на каждую букву собеседника
(текст пропадал и появлялся заново, в игровом режиме абзацы снова «въезжали»). Эта правка слоя: пропуски (g, b) и выбор (p)
собеседника применяются на месте, без перестройки; остальное (пары, кирпичики, места, лото) — как раньше.
Слой копируют навыки уроков, поэтому lesson_publish.py вызывает soft_fix() для каждой выкладываемой страницы (уже исправленную не трогает).
Вручную: python3 tools/ia_soft.py lessons/<урок>/part*.html"""
import sys

R = [
('''  function after(list) { list.forEach(function (ei) { SNAP[ei] = flat(ST[ei]); if (!keepFocus(EXL[ei], ei)) rebuild(ei) }); if (list.length) save() }''',
'''  // 12.12: пропуски (g, b) и выбор (p) собеседника — на месте, без перестройки упражнения (иначе у второго текст «мигал» на каждую букву)
  function soft(ex, k) {
    if (!ex || !k) return false; var ks = Object.keys(k);
    if (!ks.length || !ks.every(function (x) { return (x === "g" || x === "b") ? !!ex._iaSoftG : x === "p" ? !!(ex._iaSoftP && ex._iaSoftP.length) : false })) return false;
    try { if (k.g || k.b) ex._iaSoftG(); if (k.p) ex._iaSoftP.forEach(function (f) { f() }) } catch (e) { return false }
    return true;
  }
  function after(list, keys) { list.forEach(function (ei) { SNAP[ei] = flat(ST[ei]); if (soft(EXL[ei], keys && keys[ei])) return; if (!keepFocus(EXL[ei], ei)) rebuild(ei) }); if (list.length) save() }
  function tops(a, b) { var o = {}; Object.keys(a).concat(Object.keys(b)).forEach(function (q) { if (a[q] !== b[q]) o[q.split(".")[0]] = 1 }); return o }'''),
('''    if (!READY || !isObj(x)) return 0; var ch = [];''', '''    if (!READY || !isObj(x)) return 0; var ch = [], KS = {};'''),
('''      var ex = EXL[ei], p = x[ei]; if (!ex || !isObj(p)) return; var S = ST[ei] = ST[ei] || {}, did = false;''',
 '''      var ex = EXL[ei], p = x[ei]; if (!ex || !isObj(p)) return; var S = ST[ei] = ST[ei] || {}, did = false, was = flat(S);'''),
('''      if (did) ch.push(+ei);
    });
    after(ch); return ch.length;''', '''      if (did) { ch.push(+ei); KS[+ei] = tops(was, flat(S)) }
    });
    after(ch, KS); return ch.length;'''),
('''    EXL.forEach(function (ex, ei) { if (!ex) return; var S = ST[ei] = ST[ei] || {}, was = JSON.stringify(flat(S));
      sync(S, isObj(all[ei]) ? all[ei] : {}); if (JSON.stringify(flat(S)) !== was) ch.push(ei) });
    after(ch); return ch.length;''', '''    var KS = {};
    EXL.forEach(function (ex, ei) { if (!ex) return; var S = ST[ei] = ST[ei] || {}, w0 = flat(S), was = JSON.stringify(w0);
      sync(S, isObj(all[ei]) ? all[ei] : {}); var w1 = flat(S); if (JSON.stringify(w1) !== was) { ch.push(ei); KS[ei] = tops(w0, w1) } });
    after(ch, KS); return ch.length;'''),
('''        frag.appendChild(w); paint(); found = true;''', '''        frag.appendChild(w); paint(); found = true; (ex._iaSoftP = ex._iaSoftP || []).push(paint);'''),
('''    gs.forEach(function (g, gi) { paintG(gi) }); paintChips();
    return true;''', '''    gs.forEach(function (g, gi) { paintG(gi) }); paintChips();
    ex._iaSoftG = function () { gs.forEach(function (g, gi) { if (document.activeElement !== g) { var v = S.g[gi] || ""; if (txt(g) !== v) g.textContent = v } paintG(gi) }); paintChips() };
    return true;'''),
('''  function setup(ex, ei) {
    var S = ST[ei] = ST[ei] || {};''', '''  function setup(ex, ei) {
    var S = ST[ei] = ST[ei] || {}; ex._iaSoftP = []; ex._iaSoftG = null;'''),
]


def soft_fix(h):
    """Страница с исправленным слоем; без слоя или с незнакомым слоем — без изменений."""
    if "<!--ia-layer-->" not in h or "_iaSoftG" in h: return h
    out = h
    for a, b in R:
        if out.count(a) != 1: return h
        out = out.replace(a, b)
    return out


if __name__ == "__main__":
    for f in sys.argv[1:]:
        h = open(f, encoding="utf-8").read(); n = soft_fix(h)
        if n != h: open(f, "w", encoding="utf-8").write(n); print(f, "— исправлено")
        else: print(f, "— без изменений")
