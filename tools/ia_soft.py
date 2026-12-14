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


# 14.12: пропуск, в котором стоит курсор, правку собеседника не показывал вовсе — у ученика оставался свой текст, хотя преподаватель
# его исправил (в круге курсор почти всегда в пропуске). Теперь правка встаёт в такой пропуск, как только в нём ~1 с не печатают (курсор — в конец).
R2 = [
('''  function gaps(ex, S) {''',
'''  // 14.12: пропуск с курсором — правка собеседника встаёт, как только здесь ~1 с не печатают (раньше не вставала вовсе: у второго оставался свой текст)
  function iaLate(g, get) {
    clearTimeout(g._iaLt); var w = 1100 - (Date.now() - (g._iaTy || 0));
    if (w > 0) { g._iaLt = setTimeout(function () { iaLate(g, get) }, w + 30); return }
    var v = get(); if (txt(g) === v || g._fx) return; g.textContent = v;
    try { if (document.activeElement === g) { var r = document.createRange(), s = getSelection(); r.selectNodeContents(g); r.collapse(false); s.removeAllRanges(); s.addRange(r) } } catch (e) { }
  }
  function gaps(ex, S) {'''),
('''g.addEventListener("input", function () { var v = txt(g);''', '''g.addEventListener("input", function () { g._iaTy = Date.now(); var v = txt(g);'''),
('''    ex._iaSoftG = function () { gs.forEach(function (g, gi) { if (document.activeElement !== g) { var v = S.g[gi] || ""; if (txt(g) !== v) g.textContent = v } paintG(gi) }); paintChips() };''',
'''    ex._iaSoftG = function () { gs.forEach(function (g, gi) { var v = S.g[gi] || ""; if (txt(g) !== v) { if (document.activeElement !== g) g.textContent = v; else iaLate(g, function () { return S.g[gi] || "" }) } paintG(gi) }); paintChips() };'''),
]


# 14.12 (R3): «лишний кадр» — места (s), пары (m0, m1…), кирпичики (a) и лото (l) собеседника тоже на месте, без перестройки упражнения.
# Перестройка вставляла новые узлы, и на кадр в круге появлялись все пункты упражнения (деление на куски ставилось позже). Ключи — ex._iaSoftK.
R3 = [
('''    var S = ST[ei] = ST[ei] || {}; ex._iaSoftP = []; ex._iaSoftG = null;''',
 '''    var S = ST[ei] = ST[ei] || {}; ex._iaSoftP = []; ex._iaSoftG = null; ex._iaSoftK = {};'''),
('''return (x === "g" || x === "b") ? !!ex._iaSoftG : x === "p" ? !!(ex._iaSoftP && ex._iaSoftP.length) : false })) return false;''',
 '''return (x === "g" || x === "b") ? !!ex._iaSoftG : x === "p" ? !!(ex._iaSoftP && ex._iaSoftP.length) : !!(ex._iaSoftK && ex._iaSoftK[x]) })) return false;'''),
('''try { if (k.g || k.b) ex._iaSoftG(); if (k.p) ex._iaSoftP.forEach(function (f) { f() }) } catch (e) { return false }''',
 '''try { if (k.g || k.b) ex._iaSoftG(); if (k.p) ex._iaSoftP.forEach(function (f) { f() }); ks.forEach(function (x) { if (ex._iaSoftK && ex._iaSoftK[x]) ex._iaSoftK[x]() }) } catch (e) { return false }'''),
('''      (S.a[pi] || []).forEach(function (k) { if (chips[k]) build.appendChild(chips[k]) });
    });
    return found;''',
 '''      (S.a[pi] || []).forEach(function (k) { if (chips[k]) build.appendChild(chips[k]) });
      (ex._iaSoftA = ex._iaSoftA || []).push(function () { var o = (S.a || {})[pi] || []; chips.forEach(function (ch) { if (ch.parentNode === build && o.indexOf(+ch.dataset.k) < 0) home(ch) }); o.forEach(function (k) { if (chips[k]) build.appendChild(chips[k]) }) });
    });
    if (found) { var sa = ex._iaSoftA; ex._iaSoftA = null; (ex._iaSoftK = ex._iaSoftK || {}).a = function () { S.a = S.a || {}; sa.forEach(function (f) { f() }) } }
    return found;'''),
('''      L.forEach(function (l, i) { hook(l, "l", i) }); R.forEach(function (r, i) { hook(r, "r", i) });
      paint();''',
 '''      L.forEach(function (l, i) { hook(l, "l", i) }); R.forEach(function (r, i) { hook(r, "r", i) });
      paint(); (ex._iaSoftK = ex._iaSoftK || {})["m" + mi] = function () { st = S["m" + mi] = S["m" + mi] || {}; sel = null; paint() };'''),
('''          drop: function (t) { var c = t.closest && t.closest(".ia-slot"), j = sl.indexOf(c); if (j >= 0) { S.s[pi] = j; paint() } } }) }
      paint();
    });
    return found;''',
 '''          drop: function (t) { var c = t.closest && t.closest(".ia-slot"), j = sl.indexOf(c); if (j >= 0) { S.s[pi] = j; paint() } } }) }
      paint(); (ex._iaSoftS = ex._iaSoftS || []).push(paint);
    });
    if (found) { var ss = ex._iaSoftS; ex._iaSoftS = null; (ex._iaSoftK = ex._iaSoftK || {}).s = function () { S.s = S.s || {}; ss.forEach(function (f) { f() }) } }
    return found;'''),
('''    paint(); return true;
  }

  // 5.''',
 '''    paint(); (ex._iaSoftK = ex._iaSoftK || {}).l = function () { S.l = S.l || {}; paint() }; return true;
  }

  // 5.'''),
]


def k_fix(h):
    """14.12 (R3): места, пары, кирпичики, лото собеседника — без перестройки. Уже исправленный слой не трогает; незнакомый — тоже."""
    if "_iaSoftG" not in h or "ex._iaSoftK = {}" in h: return h
    out = h
    for a, b in R3:
        if out.count(a) != 1: return h
        out = out.replace(a, b)
    return out


def late_fix(h):
    """14.12 (R2): правка собеседника — и в пропуск с курсором. Уже исправленный слой не трогает."""
    if "_iaSoftG" not in h: return h
    if "function iaLate(" in h: return k_fix(h)
    out = h
    for a, b in R2:
        if out.count(a) != 1: return h
        out = out.replace(a, b)
    return k_fix(out)


def soft_fix(h):
    """Страница с исправленным слоем; без слоя или с незнакомым слоем — без изменений."""
    if "<!--ia-layer-->" not in h: return h
    if "_iaSoftG" in h: return late_fix(h)
    out = h
    for a, b in R:
        if out.count(a) != 1: return h
        out = out.replace(a, b)
    return late_fix(out)


if __name__ == "__main__":
    for f in sys.argv[1:]:
        h = open(f, encoding="utf-8").read(); n = soft_fix(h) if "<!--ia-layer-->" in h else late_fix(h)   # ia-layer.js, interact.py — без пометки слоя
        if n != h: open(f, "w", encoding="utf-8").write(n); print(f, "— исправлено")
        else: print(f, "— без изменений")
