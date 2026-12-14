/* из lessons/de29_U12_A1_2026-12-12/part1.html — tools/ia_extract.py */
(function () {
  "use strict";
  if (window.__iaLayer) return; window.__iaLayer = 2;
  var PAL = [["#FFE6A8", "#D99A00"], ["#CFE8FF", "#2F7FC8"], ["#D5F2D5", "#3A9550"], ["#FFD3DE", "#CF3F66"], ["#E4DBFF", "#6B4FE0"],
    ["#FFDCC4", "#D9712A"], ["#CDF1EC", "#1C9585"], ["#F1E0C2", "#946327"], ["#E5EEC3", "#6F9017"], ["#EFD5F7", "#9A36B8"]];
  var UK = (document.documentElement.lang || "").slice(0, 2) === "uk";
  var T = UK ? { reset: "Почати вправу заново", build: "перетягни сюди частини", loto: "Лото!" }
             : { reset: "Начать упражнение заново", build: "перетащи сюда части", loto: "Лото!" };
  var KEY = "ia1:" + location.pathname + "|" + document.title, ST = {};
  try { ST = JSON.parse(localStorage.getItem(KEY) || "{}") || {} } catch (e) { ST = {} }
  // v2 (07.12): «вместе» — во время видеоурока (Sprich Meet) и урока без видео сайт (mn.js) пересылает изменения собеседнику:
  // событие document «ia:change» {x: {упражнение: {s: [[путь, значение]], d: [путь]}}} и window.__ia {patch, setAll, full, mem}
  var MEM = false, READY = false, EXL = [], SNAP = {}, PEND = {};
  var saveT; function save() { clearTimeout(saveT); saveT = setTimeout(function () { if (!MEM) try { localStorage.setItem(KEY, JSON.stringify(ST)) } catch (e) { } emit() }, 150) }
  function isObj(v) { return !!v && typeof v === "object" && !Array.isArray(v) }
  function flat(o, pre, out) { out = out || {}; if (isObj(o)) Object.keys(o).forEach(function (k) { var v = o[k], q = pre ? pre + "." + k : k; if (isObj(v)) flat(v, q, out); else out[q] = JSON.stringify(v) }); return out }
  function emit() {
    if (!READY) return; var x = {}, n = 0;
    EXL.forEach(function (ex, ei) {
      if (!ex) return; var now = flat(ST[ei]), was = SNAP[ei] || {}, s = [], d = [];
      Object.keys(now).forEach(function (q) { if (was[q] !== now[q]) s.push([q, JSON.parse(now[q])]) });
      Object.keys(was).forEach(function (q) { if (!(q in now)) d.push(q) });
      SNAP[ei] = now; if (s.length || d.length) { x[ei] = { s: s, d: d }; n++ }
    });
    if (n) try { document.dispatchEvent(new CustomEvent("ia:change", { detail: { x: x } })) } catch (e) { }
  }
  function okKey(k) { return /^[\w-]{1,24}$/.test(k) && !/^(__proto__|constructor|prototype)$/.test(k) }
  function okVal(v) { return typeof v === "number" ? isFinite(v) : typeof v === "string" ? v.length <= 400 : typeof v === "boolean" ? true
    : Array.isArray(v) ? v.length <= 80 && v.every(function (z) { return typeof z === "number" && isFinite(z) }) : false }
  function sync(dst, src) {           // то же состояние без замены объектов: на них держатся обработчики упражнения
    Object.keys(dst).forEach(function (k) { if (!isObj(src) || !src.hasOwnProperty(k)) delete dst[k] });
    if (isObj(src)) Object.keys(src).forEach(function (k) { if (!okKey(k)) return; var v = src[k];
      if (isObj(v)) { if (!isObj(dst[k])) dst[k] = {}; sync(dst[k], v) } else if (okVal(v)) dst[k] = Array.isArray(v) ? v.slice() : v; else delete dst[k] });
  }
  function keepFocus(ex, ei) {        // в этом упражнении сейчас пишут — перестроим его, когда фокус уйдёт; набранное не теряем
    var a = document.activeElement; if (!a || !ex.contains(a) || !a.isContentEditable) return false;
    var gs = Array.prototype.slice.call(ex.querySelectorAll(".ia-w")), gi = gs.indexOf(a), S = ST[ei];
    if (gi >= 0 && S) { S.g = S.g || {}; var v = txt(a); if (v) S.g[gi] = v; else delete S.g[gi] }
    PEND[ei] = 1; return true;
  }
  // 12.12: пропуски (g, b) и выбор (p) собеседника — на месте, без перестройки упражнения (иначе у второго текст «мигал» на каждую букву)
  function soft(ex, k) {
    if (!ex || !k) return false; var ks = Object.keys(k);
    if (!ks.length || !ks.every(function (x) { return (x === "g" || x === "b") ? !!ex._iaSoftG : x === "p" ? !!(ex._iaSoftP && ex._iaSoftP.length) : !!(ex._iaSoftK && ex._iaSoftK[x]) })) return false;
    try { if (k.g || k.b) ex._iaSoftG(); if (k.p) ex._iaSoftP.forEach(function (f) { f() }); ks.forEach(function (x) { if (ex._iaSoftK && ex._iaSoftK[x]) ex._iaSoftK[x]() }) } catch (e) { return false }
    return true;
  }
  function after(list, keys) { list.forEach(function (ei) { SNAP[ei] = flat(ST[ei]); if (soft(EXL[ei], keys && keys[ei])) return; if (!keepFocus(EXL[ei], ei)) rebuild(ei) }); if (list.length) save() }
  function tops(a, b) { var o = {}; Object.keys(a).concat(Object.keys(b)).forEach(function (q) { if (a[q] !== b[q]) o[q.split(".")[0]] = 1 }); return o }
  function patch(x) {
    if (!READY || !isObj(x)) return 0; var ch = [], KS = {};
    emit();                           // сначала отдать своё ещё не отправленное — иначе оно растворится в снимке
    Object.keys(x).forEach(function (ei) {
      var ex = EXL[ei], p = x[ei]; if (!ex || !isObj(p)) return; var S = ST[ei] = ST[ei] || {}, did = false, was = flat(S);
      (Array.isArray(p.d) ? p.d : []).slice(0, 400).forEach(function (q) { var ks = String(q).split("."), o = S;
        for (var i = 0; i < ks.length - 1 && isObj(o); i++) o = okKey(ks[i]) ? o[ks[i]] : null;
        if (isObj(o) && okKey(ks[ks.length - 1]) && o.hasOwnProperty(ks[ks.length - 1])) { delete o[ks[ks.length - 1]]; did = true } });
      (Array.isArray(p.s) ? p.s : []).slice(0, 400).forEach(function (e) { if (!Array.isArray(e) || !okVal(e[1])) return; var ks = String(e[0]).split("."), o = S;
        if (ks.length > 4 || !ks.every(okKey)) return;
        for (var i = 0; i < ks.length - 1; i++) { if (!isObj(o[ks[i]])) o[ks[i]] = {}; o = o[ks[i]] }
        o[ks[ks.length - 1]] = Array.isArray(e[1]) ? e[1].slice() : e[1]; did = true });
      if (did) { ch.push(+ei); KS[+ei] = tops(was, flat(S)) }
    });
    after(ch, KS); return ch.length;
  }
  function setAll(all) {
    if (!READY || !isObj(all)) return 0; var ch = [];
    emit();                           // сначала отдать своё ещё не отправленное — иначе оно растворится в снимке
    var KS = {};
    EXL.forEach(function (ex, ei) { if (!ex) return; var S = ST[ei] = ST[ei] || {}, w0 = flat(S), was = JSON.stringify(w0);
      sync(S, isObj(all[ei]) ? all[ei] : {}); var w1 = flat(S); if (JSON.stringify(w1) !== was) { ch.push(ei); KS[ei] = tops(w0, w1) } });
    after(ch, KS); return ch.length;
  }
  document.addEventListener("focusout", function () { setTimeout(function () { Object.keys(PEND).forEach(function (ei) {
    var ex = EXL[ei], a = document.activeElement; if (ex && a && ex.contains(a) && a.isContentEditable) return; delete PEND[ei]; if (ex) rebuild(+ei) }) }, 0) });
  function each(list, fn) { Array.prototype.forEach.call(list, fn) }
  function col(el, i) { var c = PAL[i % PAL.length]; el.style.setProperty("--ia-bg", c[0]); el.style.setProperty("--ia-bd", c[1]); el.classList.add("ia-c") }
  function uncol(el) { el.style.removeProperty("--ia-bg"); el.style.removeProperty("--ia-bd"); el.classList.remove("ia-c", "ia-hot") }
  function txt(el) { return (el.textContent || "").replace(/\s+/g, " ").trim() }
  function tap(el, fn) {
    el.addEventListener("click", function (e) { if (el._iaNo) return; fn(e) });
    el.addEventListener("keydown", function (e) { if ((e.key === "Enter" || e.key === " ") && el.tagName !== "BUTTON" && !el.isContentEditable) { e.preventDefault(); fn(e) } });
  }
  function hotPair(a, b) {
    function on() { if (a.classList.contains("ia-c") && b.classList.contains("ia-c")) { a.classList.add("ia-hot"); b.classList.add("ia-hot") } }
    function off() { a.classList.remove("ia-hot"); b.classList.remove("ia-hot") }
    a.onmouseenter = b.onmouseenter = on; a.onmouseleave = b.onmouseleave = off;
  }
  // перетаскивание мышью, пером и пальцем (у больших ячеек — без пальца, чтобы страница прокручивалась)
  function draggable(el, o) {
    el.addEventListener("pointerdown", function (e) {
      if (e.button !== 0 || (o.noTouch && e.pointerType === "touch") || el.isContentEditable) return;
      if (e.pointerType === "mouse") e.preventDefault();          // 08.12: без выделения текста страницы во время перетаскивания
      var sx = e.clientX, sy = e.clientY, g = null, last = null, moved = false;
      function mv(ev) {
        if (!moved) {
          if (Math.abs(ev.clientX - sx) + Math.abs(ev.clientY - sy) < 7) return;
          moved = true; g = document.createElement("div"); g.className = "ia-ghost"; g.textContent = txt(el);
          document.body.appendChild(g); el.classList.add("ia-drag"); try { getSelection().removeAllRanges() } catch (x) { }
        }
        ev.preventDefault(); g.style.left = (ev.clientX + 10) + "px"; g.style.top = (ev.clientY + 10) + "px";
        var t = document.elementFromPoint(ev.clientX, ev.clientY); if (t !== last) { last = t; if (o.over) o.over(t) }
      }
      function up(ev) {
        document.removeEventListener("pointermove", mv); document.removeEventListener("pointerup", up); document.removeEventListener("pointercancel", up);
        if (!moved) return; if (g) g.remove(); el.classList.remove("ia-drag");
        el._iaNo = true; setTimeout(function () { el._iaNo = false }, 30);
        var t = ev.type === "pointercancel" ? null : document.elementFromPoint(ev.clientX, ev.clientY);
        if (o.over) o.over(null); if (t && o.drop) o.drop(t);
      }
      document.addEventListener("pointermove", mv, { passive: false }); document.addEventListener("pointerup", up); document.addEventListener("pointercancel", up);
    });
  }
  // 08.12: в пропуск — только простой текст: без разметки, перетащенных кусков страницы, картинок и переносов строк
  function plainEdit(g) {
    try { g.contentEditable = "plaintext-only" } catch (e) { } if (g.contentEditable !== "plaintext-only") g.contentEditable = "true";
    g.addEventListener("dragover", function (e) { e.preventDefault() });
    g.addEventListener("drop", function (e) { e.preventDefault(); var s = ""; try { s = e.dataTransfer.getData("text/plain") || "" } catch (x) { }
      s = s.replace(/\s+/g, " ").trim().slice(0, 120); if (!s) return; g.focus(); document.execCommand("insertText", false, s) });
    g.addEventListener("beforeinput", function (e) { var t = e.inputType || ""; if (/^format|^insertFromDrop$|^insertParagraph$|^insertLineBreak$|^insertFromYank$/.test(t)) e.preventDefault() });
  }
  function mkChip(text, k) { var c = document.createElement("span"); c.className = "ia-chip"; c.tabIndex = 0; c.textContent = text; c.dataset.k = k; return c }

  // 1. «Собери предложение»: части через « / » и линейка gap l после <br>
  function assembly(ex, S) {
    var found = false; S.a = S.a || {};
    each(ex.querySelectorAll(".it p, .it li"), function (p, pi) {
      var gl = p.querySelector("span.gap.l"); if (!gl || !gl.previousElementSibling || gl.previousElementSibling.tagName !== "BR") return;
      var br = gl.previousElementSibling, t = null, n = 0;
      for (var c = p.firstChild; c && c !== br; c = c.nextSibling) if (c.nodeType === 3 && c.data.trim()) { t = c; n++ }
      if (n !== 1) return;
      var s = t.data, pre = "", k = s.lastIndexOf("→"); if (k >= 0) { pre = s.slice(0, k + 1) + " "; s = s.slice(k + 1) }
      var parts = s.split(" / ").map(function (x) { return x.trim() }).filter(Boolean); if (parts.length < 3) return;
      found = true;
      var box = document.createElement("span"); box.className = "ia-parts";
      var chips = parts.map(function (w, i) { var ch = mkChip(w, i); box.appendChild(ch); return ch });
      var lead = s.match(/^\s*/)[0]; var frag = document.createDocumentFragment();
      if (pre) frag.appendChild(document.createTextNode(pre)); else if (lead) frag.appendChild(document.createTextNode(lead));
      frag.appendChild(box); p.replaceChild(frag, t);
      var build = document.createElement("span"); build.className = "ia-build"; build.dataset.ph = T.build; p.replaceChild(build, gl);
      function home(ch) { var k = +ch.dataset.k, nx = null; each(box.children, function (x) { if (!nx && +x.dataset.k > k) nx = x }); box.insertBefore(ch, nx) }
      function store() { var o = []; each(build.children, function (x) { o.push(+x.dataset.k) }); if (o.length) S.a[pi] = o; else delete S.a[pi]; save() }
      chips.forEach(function (ch) {
        tap(ch, function () { if (ch.parentNode === build) home(ch); else build.appendChild(ch); store() });
        draggable(ch, {
          over: function (t) { each(build.querySelectorAll(".ia-ins"), function (x) { x.classList.remove("ia-ins") }); build.classList.remove("ia-over");
            if (!t) return; var c2 = t.closest && t.closest(".ia-chip"); if (c2 && c2.parentNode === build && c2 !== ch) c2.classList.add("ia-ins"); else if (t.closest && t.closest(".ia-build") === build) build.classList.add("ia-over") },
          drop: function (t) {
            var c2 = t.closest && t.closest(".ia-chip"), inB = t.closest && t.closest(".ia-build") === build;
            if (c2 && c2.parentNode === build && c2 !== ch) build.insertBefore(ch, c2);
            else if (inB) build.appendChild(ch);
            else if (ch.parentNode === build) home(ch);
            store();
          }
        });
      });
      (S.a[pi] || []).forEach(function (k) { if (chips[k]) build.appendChild(chips[k]) });
      (ex._iaSoftA = ex._iaSoftA || []).push(function () { var o = (S.a || {})[pi] || []; chips.forEach(function (ch) { if (ch.parentNode === build && o.indexOf(+ch.dataset.k) < 0) home(ch) }); o.forEach(function (k) { if (chips[k]) build.appendChild(chips[k]) }) });
    });
    if (found) { var sa = ex._iaSoftA; ex._iaSoftA = null; (ex._iaSoftK = ex._iaSoftK || {}).a = function () { S.a = S.a || {}; sa.forEach(function (f) { f() }) } }
    return found;
  }

  // 2. Сопоставление div.match: пары своим цветом, буква в квадрате
  function match(ex, S) {
    var found = false;
    each(ex.querySelectorAll(".match"), function (m, mi) {
      var cells = Array.prototype.slice.call(m.children); if (cells.length < 6 || cells.length % 3) return;
      var L = [], R = [], CB = [];
      for (var i = 0; i < cells.length; i += 3) {
        if (cells[i].querySelector(".n")) { L.push(cells[i]); CB.push(cells[i + 1]) }
        if (cells[i + 2].querySelector(".n")) R.push(cells[i + 2]);
      }
      if (L.length < 2 || R.length < 2) return; found = true;
      var st = S["m" + mi] = S["m" + mi] || {}, sel = null;
      function lab(r) { return txt(r.querySelector(".n")).replace(/[.)]$/, "") }
      function paint() {
        var used = {}; L.forEach(function (l, li) {
          var ri = st[li], cb = CB[li];
          if (ri !== undefined && R[ri]) { col(l, li); col(R[ri], li); used[ri] = 1; cb.textContent = lab(R[ri]); cb.classList.add("done", "ia-cbf"); col(cb, li); hotPair(l, R[ri]) }
          else { uncol(l); cb.textContent = ""; cb.classList.remove("done", "ia-cbf"); uncol(cb) }
        });
        R.forEach(function (r, ri) { if (!used[ri]) uncol(r) });
        L.concat(R).forEach(function (x) { x.classList.toggle("ia-sel", !!sel && sel.el === x) });
        save();
      }
      function pair(li, ri) { Object.keys(st).forEach(function (k) { if (st[k] === ri) delete st[k] }); st[li] = ri; sel = null; paint() }
      function unpairL(li) { delete st[li] } function unpairR(ri) { Object.keys(st).forEach(function (k) { if (st[k] === ri) delete st[k] }) }
      function click(side, i, el) {
        var paired = side === "l" ? st[i] !== undefined : Object.keys(st).some(function (k) { return st[k] === i });
        if (sel && sel.side !== side) { side === "l" ? pair(i, sel.i) : pair(sel.i, i); return }
        if (paired) { side === "l" ? unpairL(i) : unpairR(i); sel = { side: side, i: i, el: el }; paint(); return }
        sel = sel && sel.el === el ? null : { side: side, i: i, el: el }; paint();
      }
      L.forEach(function (l, i) { l.classList.add("ia-ml"); l.tabIndex = 0; tap(l, function () { click("l", i, l) }) });
      R.forEach(function (r, i) { r.classList.add("ia-mr"); r.tabIndex = 0; tap(r, function () { click("r", i, r) }) });
      function hook(el, side, i) {
        var other = side === "l" ? R : L, cur = null;
        draggable(el, { noTouch: true,
          over: function (t) { if (cur) cur.classList.remove("ia-over"); cur = null; if (!t || !t.closest) return; var c = t.closest(side === "l" ? ".ia-mr" : ".ia-ml"); if (c && other.indexOf(c) >= 0) { cur = c; c.classList.add("ia-over") } },
          drop: function (t) { var c = t.closest && t.closest(side === "l" ? ".ia-mr" : ".ia-ml"), j = other.indexOf(c); if (j < 0) return; side === "l" ? pair(i, j) : pair(j, i) } });
      }
      L.forEach(function (l, i) { hook(l, "l", i) }); R.forEach(function (r, i) { hook(r, "r", i) });
      paint(); (ex._iaSoftK = ex._iaSoftK || {})["m" + mi] = function () { st = S["m" + mi] = S["m" + mi] || {}; sel = null; paint() };
    });
    return found;
  }

  // 3. «Куда поставить слово?»: span.slot (①②③) и span.put (слово)
  function slots(ex, S) {
    var found = false; S.s = S.s || {};
    each(ex.querySelectorAll(".it p"), function (p, pi) {
      var sl = Array.prototype.slice.call(p.querySelectorAll(".slot")); if (sl.length < 2) return; found = true;
      var put = p.querySelector(".put"), word = put ? txt(put) : "✓";
      sl.forEach(function (s) { s.dataset.lab = txt(s); s.classList.add("ia-slot"); s.tabIndex = 0 });
      function paint() { sl.forEach(function (s, si) { var on = S.s[pi] === si; s.textContent = on ? word : s.dataset.lab; on ? col(s, pi) : uncol(s); s.classList.toggle("ia-dim", S.s[pi] !== undefined && !on) });
        if (put) { S.s[pi] !== undefined ? col(put, pi) : uncol(put) } save() }
      function choose(si) { if (S.s[pi] === si) delete S.s[pi]; else S.s[pi] = si; paint() }
      sl.forEach(function (s, si) { tap(s, function () { choose(si) }) });
      if (put) { put.classList.add("ia-put"); var cur = null;
        draggable(put, { over: function (t) { if (cur) cur.classList.remove("ia-over"); cur = null; var c = t && t.closest && t.closest(".ia-slot"); if (c && sl.indexOf(c) >= 0) { cur = c; c.classList.add("ia-over") } },
          drop: function (t) { var c = t.closest && t.closest(".ia-slot"), j = sl.indexOf(c); if (j >= 0) { S.s[pi] = j; paint() } } }) }
      paint(); (ex._iaSoftS = ex._iaSoftS || []).push(paint);
    });
    if (found) { var ss = ex._iaSoftS; ex._iaSoftS = null; (ex._iaSoftK = ex._iaSoftK || {}).s = function () { S.s = S.s || {}; ss.forEach(function (f) { f() }) } }
    return found;
  }

  // 4. Лото: table.loto — клетка по клику зажигается, полный ряд — «Лото!»
  function loto(ex, S) {
    var tb = ex.querySelector("table.loto"); if (!tb) return false; S.l = S.l || {};
    var rows = Array.prototype.slice.call(tb.querySelectorAll("tr")).filter(function (r) { return r.querySelector("td") });
    var badge = document.createElement("span"); badge.className = "ia-badge"; badge.textContent = "🎉 " + T.loto; badge.hidden = true; tb.parentNode.insertBefore(badge, tb.nextSibling);
    function paint() { var any = false; rows.forEach(function (r, ri) { var tds = r.querySelectorAll("td"), all = tds.length > 0;
      each(tds, function (td, ci) { var on = !!S.l[ri + "-" + ci]; td.classList.toggle("ia-on", on); if (!on) all = false });
      r.classList.toggle("ia-row", all); if (all) any = true }); badge.hidden = !any; save() }
    rows.forEach(function (r, ri) { each(r.querySelectorAll("td"), function (td, ci) { td.tabIndex = 0; td.classList.add("ia-cell");
      tap(td, function () { var k = ri + "-" + ci; if (S.l[k]) delete S.l[k]; else S.l[k] = 1; paint() }) }) });
    paint(); (ex._iaSoftK = ex._iaSoftK || {}).l = function () { S.l = S.l || {}; paint() }; return true;
  }

  // 5. Выбор «[вариант / вариант]» — кнопки
  var SKIPSEL = ".hint,.sn,.n,.gl,.task,.ia-chip,.ia-pick,.box,button,script,style";
  function choices(ex, S) {
    var found = false, n = 0; S.p = S.p || {};
    var tw = document.createTreeWalker(ex, NodeFilter.SHOW_TEXT, { acceptNode: function (t) {
      return /\[[^\[\]]*\/[^\[\]]*\]/.test(t.data) && t.parentElement && t.parentElement.closest(".it,.reading") && !t.parentElement.closest(SKIPSEL) ? 1 : 3 } });
    var list = [], t; while ((t = tw.nextNode())) list.push(t);
    list.forEach(function (t) {
      var frag = document.createDocumentFragment(), re = /\[([^\[\]]*\/[^\[\]]*)\]/g, m, last = 0, s = t.data;
      while ((m = re.exec(s))) {
        var opts = m[1].split("/").map(function (x) { return x.trim() }); if (opts.some(function (o) { return !o || /^[.…]+$/.test(o) })) continue;
        frag.appendChild(document.createTextNode(s.slice(last, m.index))); last = m.index + m[0].length;
        var id = n++, w = document.createElement("span"); w.className = "ia-pick"; w.appendChild(document.createTextNode("["));
        opts.forEach(function (o, j) { if (j) { var i = document.createElement("i"); i.textContent = " / "; w.appendChild(i) }
          var b = document.createElement("button"); b.type = "button"; b.className = "ia-opt"; b.textContent = o; w.appendChild(b);
          b.onclick = function () { if (S.p[id] === j) delete S.p[id]; else S.p[id] = j; paint() } });
        w.appendChild(document.createTextNode("]"));
        function paint() { var on = S.p[id]; each(w.querySelectorAll(".ia-opt"), function (b, j) { b.classList.toggle("on", on === j) }); w.classList.toggle("ia-done", on !== undefined); save() }
        frag.appendChild(w); paint(); found = true; (ex._iaSoftP = ex._iaSoftP || []).push(paint);
      }
      if (last) { frag.appendChild(document.createTextNode(s.slice(last))); t.parentNode.replaceChild(frag, t) }
    });
    return found;
  }

  // 6. Пропуски: вписать от руки; рамка слов (.box.bank) — перетащить или нажать слово, потом пропуск
  // 14.12: пропуск с курсором — правка собеседника встаёт, как только здесь ~1 с не печатают (раньше не вставала вовсе: у второго оставался свой текст)
  function iaLate(g, get) {
    clearTimeout(g._iaLt); var w = 1100 - (Date.now() - (g._iaTy || 0));
    if (w > 0) { g._iaLt = setTimeout(function () { iaLate(g, get) }, w + 30); return }
    var v = get(); if (txt(g) === v || g._fx) return; g.textContent = v;
    try { if (document.activeElement === g) { var r = document.createRange(), s = getSelection(); r.selectNodeContents(g); r.collapse(false); s.removeAllRanges(); s.addRange(r) } } catch (e) { }
  }
  function gaps(ex, S) {
    var gs = Array.prototype.slice.call(ex.querySelectorAll("span.gap")); S.g = S.g || {}; S.b = S.b || {};
    var bankBox = ex.querySelector(".box.bank");
    if (!bankBox) each(ex.querySelectorAll(".side .box"), function (b) { if (!bankBox && txt(b).split(" · ").length >= 8) bankBox = b });
    if (!gs.length) return false;
    var chips = [], sel = null;
    if (bankBox) {
      var words = txt(bankBox).split(/\s+·\s+/).map(function (x) { return x.trim() }).filter(Boolean);
      bankBox.innerHTML = ""; bankBox.classList.add("ia-bank");
      words.forEach(function (w, k) { var c = mkChip(w, k); bankBox.appendChild(c); chips.push(c) });
    }
    function chipOf(gi) { return S.b[gi] !== undefined ? chips[S.b[gi]] : null }
    function paintG(gi) { var g = gs[gi], c = chipOf(gi); if (c) { col(g, S.b[gi]); col(c, S.b[gi]); c.classList.add("ia-used"); hotPair(g, c) } else uncol(g) }
    function paintChips() { chips.forEach(function (c, k) { var used = Object.keys(S.b).some(function (gi) { return S.b[gi] === k }); if (!used) { uncol(c); c.classList.remove("ia-used") } c.classList.toggle("ia-sel", sel === c) }) }
    function place(k, gi) {
      Object.keys(S.b).forEach(function (x) { if (S.b[x] === k && +x !== gi) { delete S.b[x]; gs[x].textContent = ""; delete S.g[x]; paintG(+x) } });
      S.b[gi] = k; gs[gi].textContent = chips[k].textContent; S.g[gi] = gs[gi].textContent; sel = null; paintG(gi); paintChips(); save();
    }
    function unplace(k) { Object.keys(S.b).forEach(function (x) { if (S.b[x] === k) { delete S.b[x]; gs[x].textContent = ""; delete S.g[x]; paintG(+x) } }); paintChips(); save() }
    gs.forEach(function (g, gi) {
      g.classList.add("ia-w"); plainEdit(g); g.spellcheck = false; g.setAttribute("autocorrect", "off"); g.setAttribute("autocapitalize", "off");
      if (S.g[gi]) g.textContent = S.g[gi];
      g.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); g.blur() } });
      g.addEventListener("paste", function (e) { e.preventDefault(); var s = (e.clipboardData || window.clipboardData).getData("text"); document.execCommand("insertText", false, s.replace(/\s+/g, " ")) });
      g.addEventListener("input", function () { g._iaTy = Date.now(); var v = txt(g); if (v) S.g[gi] = v; else { delete S.g[gi]; if (S.b[gi] !== undefined) { delete S.b[gi]; paintG(gi); paintChips() } } save() });
      g.addEventListener("click", function (e) { if (sel) { e.preventDefault(); place(+sel.dataset.k, gi); g.blur() } });
    });
    chips.forEach(function (c, k) {
      tap(c, function () { if (c.classList.contains("ia-used")) { unplace(k); return } sel = sel === c ? null : c; paintChips() });
      var cur = null;
      draggable(c, { over: function (t) { if (cur) cur.classList.remove("ia-over"); cur = null; var g = t && t.closest && t.closest(".ia-w"); if (g && gs.indexOf(g) >= 0) { cur = g; g.classList.add("ia-over") } },
        drop: function (t) { var g = t.closest && t.closest(".ia-w"), gi = gs.indexOf(g); if (gi >= 0) place(k, gi); else if (t.closest && t.closest(".ia-bank") === bankBox) unplace(k) } });
    });
    gs.forEach(function (g, gi) { paintG(gi) }); paintChips();
    ex._iaSoftG = function () { gs.forEach(function (g, gi) { var v = S.g[gi] || ""; if (txt(g) !== v) { if (document.activeElement !== g) g.textContent = v; else iaLate(g, function () { return S.g[gi] || "" }) } paintG(gi) }); paintChips() };
    return true;
  }

  function addReset(ex, ei) {
    var h = ex.querySelector("h2"); if (!h || h.querySelector(".ia-reset")) return;
    var b = document.createElement("button"); b.type = "button"; b.className = "ia-reset"; b.title = T.reset; b.setAttribute("aria-label", T.reset); b.textContent = "↺";
    b.onclick = function () { var S = ST[ei] = ST[ei] || {}; Object.keys(S).forEach(function (k) { delete S[k] }); delete PEND[ei]; rebuild(ei); save() };
    h.appendChild(b);
  }
  function rebuild(ei) {             // упражнение заново из исходной разметки и по ST[ei] (↺ и изменения собеседника)
    // 08.12: заменяются только свои части упражнения; то, что добавил сайт (рамка, стикеры, «Ключ» в заголовке), остаётся на месте
    var ex = EXL[ei]; if (!ex || !ex._iaOrig) return; var h = ex.querySelector("h2"), fresh = ex._iaOrig.cloneNode(true);
    var own = (ex._iaOwn || []).filter(function (c) { return c.parentNode === ex }), at = own.length ? own[0] : null, frag = document.createDocumentFragment(), nu = [];
    Array.prototype.slice.call(fresh.childNodes).forEach(function (c) { if (c.nodeType === 1 && c.tagName === "H2") return; if (c.nodeType === 1) nu.push(c); frag.appendChild(c) });
    if (at) ex.insertBefore(frag, at); else ex.appendChild(frag);
    own.forEach(function (c) { ex.removeChild(c) }); ex._iaOwn = nu;
    try { setup(ex, ei) } catch (e) { if (window.console) console.warn("ia", e) }
  }
  function pristine(ex) {            // исходная разметка упражнения без того, что могли добавить скрипты сайта
    var c = ex.cloneNode(true);
    Array.prototype.slice.call(c.children).forEach(function (k) { var cl = typeof k.className === "string" ? k.className : "";
      if (k.tagName !== "H2" && (k.tagName.toLowerCase() === "svg" || /(^|\s)(lk-|lx-|sd-|smn-)/.test(cl))) c.removeChild(k) });
    var h = c.querySelector("h2"); if (h) Array.prototype.slice.call(h.querySelectorAll("button")).forEach(function (b) { b.remove() });
    return c;
  }
  function own(ex) { return Array.prototype.slice.call(ex.children).filter(function (k) { var cl = typeof k.className === "string" ? k.className : "";
    return k.tagName !== "H2" && k.tagName.toLowerCase() !== "svg" && !/(^|\s)(lk-|lx-|sd-|smn-)/.test(cl) }) }
  // исходная разметка снимается сразу, пока страница читается, — до скриптов сайта (defer), которые потом добавляют рамки и стикеры
  each(document.querySelectorAll(".page .ex"), function (ex) { if (!ex._iaPre) { ex._iaPre = pristine(ex); ex._iaOwn = own(ex) } });
  function setup(ex, ei) {
    var S = ST[ei] = ST[ei] || {}; ex._iaSoftP = []; ex._iaSoftG = null; ex._iaSoftK = {};
    var any = assembly(ex, S); any = match(ex, S) || any; any = slots(ex, S) || any; any = loto(ex, S) || any; any = choices(ex, S) || any; any = gaps(ex, S) || any;
    if (any) addReset(ex, ei);
  }
  function init() {
    each(document.querySelectorAll(".page .ex"), function (ex, ei) { if (ex.classList.contains("ia-skip") || ex._iaOrig) return; ex._iaOrig = ex._iaPre || pristine(ex); if (!ex._iaOwn) ex._iaOwn = own(ex); EXL[ei] = ex; try { setup(ex, ei) } catch (e) { if (window.console) console.warn("ia", e) } });
    EXL.forEach(function (ex, ei) { if (ex) SNAP[ei] = flat(ST[ei]) }); READY = true; window.__ia.ready = true;
    try { document.dispatchEvent(new CustomEvent("ia:ready")) } catch (e) { }
  }
  window.__ia = { v: 2, ready: false, patch: patch, setAll: setAll, mem: function (on) { MEM = !!on },
    full: function () { var o = {}; EXL.forEach(function (ex, ei) { if (ex) o[ei] = ST[ei] || {} }); return JSON.parse(JSON.stringify(o)) } };
  // 08.12: куски упражнений и картинки не перетаскиваются браузером (иначе они попадают в пропуски и ломают разметку)
  document.addEventListener("dragstart", function (e) { var t = e.target; if (t && t.nodeType !== 1) t = t.parentElement;
    if (t && t.closest && t.closest(".page .ex")) e.preventDefault() }, true);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();