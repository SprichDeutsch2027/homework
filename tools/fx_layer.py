#!/usr/bin/env python3
"""FX-слой страницы урока (22.12, решение преподавателя: «слова исчезают и появляются, стильно и под дизайн сайта», 3D).
Ставится в страницу так же, как interact.py — между <!--fx-layer--> и <!--/fx-layer-->; повторный запуск заменяет слой.
Работает вместе со слоем interact.py и с кругом сайта (play.js): обработчики — через document, состояние — по номеру упражнения.

Разметка, которую понимает слой:
  span.fx-f[data-l="1|2|3"]   — «исчезающая опора»: слово или кусок реплики. Слова с data-l ≤ ступени упражнения скрыты
                                 (размываются и тают, на месте — пунктирный след нужной длины). Ступень по умолчанию — 1;
                                 кнопка 🫥 у пункта прячет / показывает опору этого пункта; нажатие на скрытое слово — подсмотреть на 1,5 с.
                                 Каркас «исчезает к 3-му пункту»: в пункте 1 data-l="3", в пункте 2 — "2", в пункте 3 — "1".
  img.fx-card                 — 3D-карточка (1.10 «Згадай без підпису»): наклон за курсором, блик; когда в пропуск этого пункта
                                 вписано слово, карточка переворачивается и показывает написанное — цвет по артиклю
                                 (der — синий, die — красный, das — зелёный, мн. ч. — жёлтый); нажатие — перевернуть обратно.
  span.fx-k[data-k="…"]       — сочетание урока (1.2), которое возвращается в Тексте и Частях 2–3: мягкая подсветка, метка «1.2»;
                                 при наведении светятся все места урока с тем же data-k.
  слова рамки (ia-chip) и слова с артиклем в .fx-g — цветная метка рода.
Вместе (видеоурок, mn.js): состояние кнопок 🫥 и ручной переворот карточек идут каналом «gm:send» / «gm:recv» ({fx: {…}}).
Пример: python3 fx_layer.py part1.html part2.html part3.html   (после interact.py, перед публикацией)
        python3 fx_layer.py --report part2.html
"""
import re, sys

CSS = r'''.fx-f{position:relative;display:inline;border-radius:6px;transition:filter .45s cubic-bezier(.2,.8,.2,1),opacity .45s,color .45s,background .45s;cursor:default}
.fx-f.fx-h{filter:blur(2.6px);opacity:.9;color:#6E5FD0;background:rgba(115,87,246,.16);box-shadow:inset 0 -2px 0 rgba(115,87,246,.55);padding:0 3px;cursor:pointer;user-select:none;-webkit-user-select:none}
.fx-f.fx-h.fx-peek{filter:none;opacity:1;color:inherit;background:rgba(115,87,246,.10)}
.fx-eye{display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;margin-left:6px;border-radius:50%;border:1.5px solid var(--accline,#F2CF8E);background:#fff;font-size:14px;line-height:1;cursor:pointer;vertical-align:middle;transition:transform .25s,background .2s,border-color .2s}
.fx-eye:hover{transform:scale(1.12);border-color:var(--acc,#E39A2D)}.fx-eye.on{background:#EFEAFF;border-color:#7357F6}
.fx-3d{display:block;width:220px;max-width:100%;margin:6px auto 8px;perspective:900px}
.fx-in{position:relative;display:block;transform-style:preserve-3d;transition:transform .75s cubic-bezier(.2,.9,.25,1.15);border-radius:14px;box-shadow:0 10px 24px rgba(40,40,80,.16),0 2px 6px rgba(40,40,80,.08);cursor:pointer}
.fx-3d.fx-flip .fx-in{transform:rotateY(180deg)!important}
.fx-front,.fx-back{display:block;backface-visibility:hidden;-webkit-backface-visibility:hidden;border-radius:14px;overflow:hidden}
.fx-front img{display:block;width:100%;height:auto;margin:0!important;border-radius:14px!important}
.fx-front::after{content:"";position:absolute;inset:0;border-radius:14px;pointer-events:none;background:radial-gradient(circle at var(--fx-x,30%) var(--fx-y,20%),rgba(255,255,255,.45),rgba(255,255,255,0) 55%);opacity:var(--fx-sh,0);transition:opacity .3s}
.fx-back{position:absolute;inset:0;transform:rotateY(180deg);display:flex;align-items:center;justify-content:center;flex-direction:column;gap:6px;padding:12px;background:linear-gradient(150deg,#FFFDF8,#F6F1FF);border:2px solid var(--fx-c,#7357F6)}
.fx-back b{font-family:"Caveat",cursive;font-size:30px;line-height:1.05;color:var(--fx-c,#3D6CB5);text-align:center;word-break:break-word}
.fx-back i{font-style:normal;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--fx-c,#7357F6);opacity:.8}
.fx-k{background:linear-gradient(transparent 62%,rgba(115,87,246,.16) 62%);border-radius:3px;transition:background .3s,box-shadow .3s}
.fx-k::after{content:attr(data-src);font-size:10px;font-weight:700;color:#7357F6;vertical-align:super;margin-left:2px;opacity:.75}
.fx-k.fx-glow{background:rgba(115,87,246,.18);box-shadow:0 0 0 3px rgba(115,87,246,.18)}
.ia-chip[data-fxg],.fx-g[data-fxg]{box-shadow:inset 4px 0 0 var(--fxg)}
.fx-pop{animation:fxPop .5s cubic-bezier(.2,.9,.3,1.3)}
@keyframes fxPop{0%{transform:scale(.85);opacity:.2}100%{transform:scale(1);opacity:1}}
@media (prefers-reduced-motion:reduce){.fx-f,.fx-in,.fx-eye{transition:none!important}.fx-pop{animation:none}}
@media print{.fx-eye{display:none!important}.fx-f.fx-h{filter:none;opacity:1;color:inherit;background:none}.fx-3d .fx-in{box-shadow:none;transform:none!important}.fx-back{display:none}}'''

JS = r'''(function () {
  "use strict";
  if (window.__fxLayer) return; window.__fxLayer = 1;
  var UK = (document.documentElement.lang || "").slice(0, 2) === "uk";
  var KEY = "fx1:" + location.pathname + "|" + document.title, FS = {};
  try { FS = JSON.parse(localStorage.getItem(KEY) || "{}") || {} } catch (e) { FS = {} }
  var GC = { der: "#2F7FC8", die: "#CF3F66", das: "#3A9550", pl: "#D99A00" };
  function save() { try { localStorage.setItem(KEY, JSON.stringify(FS)) } catch (e) { } }
  function send(o) { try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { fx: o } })) } catch (e) { } }
  function exNum(el) { var ex = el.closest(".ex"), n = ex && ex.querySelector(".num"); return n ? n.textContent.trim() : "?" }
  function itemOf(el) { return el.closest("p") || el.closest(".it") || el.parentNode }
  function keyOf(el) { var p = itemOf(el), ex = el.closest(".ex"); if (!ex || !p) return null;
    var ps = Array.prototype.slice.call(ex.querySelectorAll("p")); return exNum(el) + ":" + ps.indexOf(p) }
  function stepOf(p) { var k = keyOf(p.querySelector(".fx-f") || p); return k && FS["e" + k] != null ? FS["e" + k] : null }
  /* ---------- исчезающая опора ---------- */
  function paintItem(p) {
    var fs = p.querySelectorAll(".fx-f"); if (!fs.length) return; var st = stepOf(p);          // null — по разметке, 1 — всё видно, 2 — всё скрыто
    Array.prototype.forEach.call(fs, function (f) { var l = +f.getAttribute("data-l") || 1, hide = st === 1 ? false : st === 2 ? true : l <= 1;
      f.classList.toggle("fx-h", hide); if (hide) f.setAttribute("title", UK ? "Натисни — підглянути" : "Нажми — подсмотреть"); else f.removeAttribute("title") });
    var b = p.querySelector(".fx-eye"); if (!b) { b = document.createElement("button"); b.type = "button"; b.className = "fx-eye";
      b.setAttribute("aria-label", UK ? "Сховати / показати підказку" : "Скрыть / показать подсказку"); p.appendChild(b) }
    var anyHidden = p.querySelector(".fx-f.fx-h"); b.textContent = anyHidden ? "👁" : "🫥"; b.classList.toggle("on", !!anyHidden);
  }
  function paintAll() { var seen = []; Array.prototype.forEach.call(document.querySelectorAll(".fx-f"), function (f) { var p = itemOf(f); if (seen.indexOf(p) < 0) { seen.push(p); paintItem(p) } }) }
  /* ---------- 3D-карточки ---------- */
  function cardWrap(img) {
    if (img.closest(".fx-3d")) return; var w = document.createElement("span"); w.className = "fx-3d";
    w.innerHTML = '<span class="fx-in"><span class="fx-front"></span><span class="fx-back"><i></i><b></b></span></span>';
    img.parentNode.insertBefore(w, img); w.querySelector(".fx-front").appendChild(img); img.removeAttribute("style");
  }
  function gender(t) { var m = /^\s*(der|die|das)\s/i.exec(t || ""); return m ? m[1].toLowerCase() : null }
  function cardPaint(w) {
    var p = itemOf(w), g = p && p.querySelector(".gap"), t = g ? (g.textContent || "").trim() : "", k = keyOf(w), man = FS["f" + k];
    var back = w.querySelector(".fx-back"), b = back.querySelector("b"), i = back.querySelector("i");
    var flip = man != null ? !!man : !!t;
    if (t) { var a = gender(t); back.style.setProperty("--fx-c", a ? GC[a] : "#7357F6"); b.textContent = t; i.textContent = a ? a : (UK ? "твоє слово" : "твоё слово") }
    else { back.style.setProperty("--fx-c", "#7357F6"); b.textContent = "?"; i.textContent = UK ? "напиши слово" : "напиши слово" }
    if (w.classList.contains("fx-flip") !== flip) { w.classList.toggle("fx-flip", flip); if (flip) back.classList.add("fx-pop") }
  }
  function cardsAll() { Array.prototype.forEach.call(document.querySelectorAll("img.fx-card"), cardWrap); Array.prototype.forEach.call(document.querySelectorAll(".fx-3d"), cardPaint) }
  document.addEventListener("pointermove", function (e) { var w = e.target.closest && e.target.closest(".fx-3d"); if (!w || w.classList.contains("fx-flip")) return;
    var r = w.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height, inn = w.querySelector(".fx-in");
    inn.style.transform = "rotateY(" + ((x - .5) * 16).toFixed(1) + "deg) rotateX(" + ((.5 - y) * 12).toFixed(1) + "deg)";
    inn.style.setProperty("--fx-x", (x * 100).toFixed(0) + "%"); inn.style.setProperty("--fx-y", (y * 100).toFixed(0) + "%"); inn.style.setProperty("--fx-sh", "1") }, { passive: true });
  document.addEventListener("pointerout", function (e) { var w = e.target.closest && e.target.closest(".fx-3d"); if (!w || (e.relatedTarget && w.contains(e.relatedTarget))) return;
    var inn = w.querySelector(".fx-in"); inn.style.transform = ""; inn.style.setProperty("--fx-sh", "0") });
  /* ---------- сочетания урока и род ---------- */
  function kAll() { Array.prototype.forEach.call(document.querySelectorAll(".fx-k"), function (k) { if (!k.getAttribute("data-src")) k.setAttribute("data-src", "1.2") }) }
  document.addEventListener("pointerover", function (e) { var k = e.target.closest && e.target.closest(".fx-k"); if (!k) return; var v = k.getAttribute("data-k");
    Array.prototype.forEach.call(document.querySelectorAll('.fx-k[data-k="' + (v || "").replace(/"/g, "") + '"]'), function (z) { z.classList.add("fx-glow") }) });
  document.addEventListener("pointerout", function (e) { var k = e.target.closest && e.target.closest(".fx-k"); if (!k) return;
    Array.prototype.forEach.call(document.querySelectorAll(".fx-k.fx-glow"), function (z) { z.classList.remove("fx-glow") }) });
  function gAll() { Array.prototype.forEach.call(document.querySelectorAll(".ia-chip,.fx-g"), function (c) { var a = gender(c.textContent); if (a) { c.setAttribute("data-fxg", a); c.style.setProperty("--fxg", GC[a]) } }) }
  /* ---------- клики ---------- */
  document.addEventListener("click", function (e) {
    var t = e.target; if (!t.closest) return;
    var eye = t.closest(".fx-eye"); if (eye) { e.preventDefault(); e.stopPropagation(); var p = itemOf(eye), k = keyOf(p.querySelector(".fx-f") || eye); if (!k) return;
      var hidden = !!p.querySelector(".fx-f.fx-h"); FS["e" + k] = hidden ? 1 : 2; save(); paintItem(p); var o = {}; o["e" + k] = FS["e" + k]; send(o); return }
    var f = t.closest(".fx-f.fx-h"); if (f) { e.preventDefault(); f.classList.add("fx-peek"); setTimeout(function () { f.classList.remove("fx-peek") }, 1500); return }
    var w = t.closest(".fx-3d"); if (w) { var k2 = keyOf(w); if (!k2) return; FS["f" + k2] = w.classList.contains("fx-flip") ? 0 : 1; save(); cardPaint(w); var o2 = {}; o2["f" + k2] = FS["f" + k2]; send(o2) }
  }, true);
  document.addEventListener("input", function (e) { var w = e.target.closest && e.target.closest("p"); if (w && w.querySelector(".fx-3d")) { var k = keyOf(w.querySelector(".fx-3d")); delete FS["f" + k]; save(); cardPaint(w.querySelector(".fx-3d")) } });
  /* ---------- вместе (mn.js) ---------- */
  document.addEventListener("gm:recv", function (e) { var m = e.detail || {}; if (!m.fx || typeof m.fx !== "object") return;
    Object.keys(m.fx).forEach(function (k) { if (/^[ef][\d.]+:\d+$/.test(k) && (m.fx[k] === null || typeof m.fx[k] === "number")) { if (m.fx[k] === null) delete FS[k]; else FS[k] = m.fx[k] } });
    if (m.fx.all) { } save(); paintAll(); cardsAll() });
  document.addEventListener("gm:link", function () { var o = {}; Object.keys(FS).forEach(function (k) { o[k] = FS[k] }); if (Object.keys(o).length) send(o) });
  /* ---------- запуск и слежение (круг сайта, слой interact.py) ---------- */
  var busy = false; function all() { if (busy) return; busy = true; try { paintAll(); cardsAll(); kAll(); gAll() } finally { busy = false } }
  var tm; try { new MutationObserver(function () { clearTimeout(tm); tm = setTimeout(all, 120) }).observe(document.body, { childList: true, subtree: true, characterData: true }) } catch (e) { }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", all); else all();
  document.addEventListener("ia:ready", all);
})();'''

BLOCK = "<!--fx-layer--><style>" + CSS + "</style><script>" + JS + "</script><!--/fx-layer-->"


def inject(path):
    t = open(path, encoding="utf-8").read()
    t = re.sub(r"<!--fx-layer-->.*?<!--/fx-layer-->", "", t, flags=re.S)
    i = t.rfind("</body>")
    t = t[:i] + BLOCK + t[i:] if i >= 0 else t + BLOCK
    open(path, "w", encoding="utf-8").write(t)


def report(path):
    t = re.sub(r"<!--fx-layer-->.*?<!--/fx-layer-->", "", open(path, encoding="utf-8").read(), flags=re.S)
    on = "<!--fx-layer-->" in open(path, encoding="utf-8").read()
    out = []
    for m in re.finditer(r'<span class="num">([\d.]+)</span>(.*?)(?=<span class="num">|$)', t, re.S):
        b = m.group(2); k = []
        if 'class="fx-f' in b: k.append(f"исчезающая опора ({b.count('class=\"fx-f')})")
        if 'fx-card' in b: k.append(f"3D-карточки ({b.count('fx-card')})")
        if 'class="fx-k' in b: k.append(f"сочетания урока ({b.count('class=\"fx-k')})")
        if k: out.append(f"{m.group(1)}: " + ", ".join(k))
    print(path + ": " + ("; ".join(out) if out else "fx-разметки нет") + (" · слой стоит" if on else " · слоя нет"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == "--report":
        for p in a[1:]: report(p)
    else:
        for p in a: inject(p); print(p + ": fx-слой поставлен")
