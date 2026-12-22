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
  p.fx-say[data-h="…; …; …|…|…"] — карточки-ответы (1.9 «Слово про мене», просьба преподавателя 22.12): в пункте — начало фразы на изучаемом
                                 языке и выбор [A / B / C] — её продолжения; кнопки становятся карточками, нажатая зажигается и
                                 переворачивается: на обороте — 2–3 фразы, которые помогут продолжить рассказ (data-h: варианты через «|», фразы через «;»).
                                 Повторное нажатие — обратно. Выбор хранит и пересылает собеседнику слой interact.py (S.p) — переворот общий.
  слова рамки (ia-chip) и слова с артиклем в .fx-g — цветная метка рода.
Вместе (видеоурок, mn.js): состояние кнопок 🫥 и ручной переворот карточек идут каналом «gm:send» / «gm:recv» ({fx: {…}}).
Пример: python3 fx_layer.py part1.html part2.html part3.html   (после interact.py, перед публикацией)
        python3 fx_layer.py --report part2.html
"""
import re, sys
# 22.12: всюду .fx-k[data-k], не просто .fx-k — слой трогает только нитки из разметки урока, а не одноимённые классы оболочки (play.js)

CSS = r'''.page .it>p.fx-say{width:100%;box-sizing:border-box}
.page .fx-say .ia-pick{display:grid!important;grid-template-columns:1fr 1fr 1fr;align-items:stretch;gap:9px;width:100%;max-width:470px;transition:grid-template-columns .55s cubic-bezier(.2,.9,.25,1);box-sizing:border-box;margin:12px auto 4px!important;padding:0!important;background:none!important;border:0!important;border-radius:0!important;box-shadow:none!important;white-space:normal;line-height:1.3;text-align:center}
.page .fx-say .ia-pick[data-on="0"]{grid-template-columns:1fr 46px 46px}.page .fx-say .ia-pick[data-on="1"]{grid-template-columns:46px 1fr 46px}.page .fx-say .ia-pick[data-on="2"]{grid-template-columns:46px 46px 1fr}
.page .fx-say .ia-pick>i{display:none!important}
.fx-sc{display:grid;min-width:0;perspective:1000px}
.fx-sci{position:relative;display:grid;min-width:0;transform-style:preserve-3d;transition:transform .7s cubic-bezier(.2,.9,.25,1.12)}
.fx-sc.on .fx-sci{transform:rotateY(180deg)}
.page .fx-say .fx-sci>.ia-opt,.fx-scb{grid-area:1/1;box-sizing:border-box;width:100%;min-width:0;min-height:122px;display:flex!important;flex-direction:column;align-items:center;justify-content:center;gap:6px;margin:0!important;padding:12px 10px!important;border-radius:16px!important;white-space:normal!important;overflow-wrap:break-word;backface-visibility:hidden;-webkit-backface-visibility:hidden;cursor:pointer}
.page .fx-say .fx-sci>.ia-opt{font-size:1em!important;font-weight:600!important;line-height:1.3!important;color:#2C4566!important;background:linear-gradient(165deg,#FFFFFF,#EEF3FA)!important;border:1.5px solid #C3D0E3!important;box-shadow:0 6px 16px rgba(30,50,90,.13)!important;opacity:1!important;animation:none!important;transform:none!important;transition:border-color .2s,box-shadow .25s!important}
.page .fx-say .fx-sci>.ia-opt:hover,.page .fx-say .fx-sci>.ia-opt:focus-visible{border-color:#7357F6!important;box-shadow:0 10px 24px rgba(115,87,246,.25)!important}
.fx-say .fx-se{font-size:1.75em;line-height:1.1}
.fx-scb{transform:rotateY(180deg);justify-content:flex-start!important;gap:5px!important;text-align:left;align-items:stretch!important;position:absolute;inset:0;overflow:hidden;color:#2B2840;background:linear-gradient(160deg,#FFFBEF,#FFF0C9);border:2px solid #E39A2D;box-shadow:0 0 0 4px rgba(227,154,45,.22),0 10px 26px rgba(227,154,45,.32)}
.fx-scb,.fx-scb>*{visibility:hidden;transition:visibility 0s .3s}.fx-sc.on .fx-scb,.fx-sc.on .fx-scb>*{visibility:visible;transition:none}.fx-sc.on .fx-scb{position:static}.page .fx-say .fx-sc.on .fx-sci>.ia-opt{position:absolute;inset:0}.page .fx-say .fx-dim .ia-opt{padding:8px 2px!important}.fx-say .fx-dim .fx-se~span{display:none}
.fx-scb b{font-size:.86em;line-height:1.25;color:#9A5B00;text-align:center;padding-bottom:4px;border-bottom:1.5px dashed rgba(227,154,45,.6)}
.fx-scb u{display:block;text-decoration:none;font-size:.82em;line-height:1.28;font-weight:500}
.fx-scb u::before{content:"＋ ";color:#D98A12;font-weight:700}
.fx-say .fx-dim{opacity:.62;transition:opacity .3s}.fx-say .fx-dim:hover{opacity:1}
@media(max-width:560px){.page .fx-say .ia-pick{grid-template-columns:minmax(0,1fr);width:100%;max-width:320px;gap:9px}.page .fx-say .ia-pick[data-on]{grid-template-columns:minmax(0,1fr)}.fx-say .fx-dim .fx-se~span{display:inline}.page .fx-say .fx-sci>.ia-opt{min-height:62px}.fx-scb{min-height:62px}}
.fx-f{position:relative;display:inline;border-radius:6px;transition:filter .45s cubic-bezier(.2,.8,.2,1),opacity .45s,color .45s,background .45s;cursor:default}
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
.fx-k[data-k]{--kc:#7357F6;--kc2:rgba(115,87,246,.20);--kc3:rgba(115,87,246,.32);position:relative;border-radius:4px;padding:0 1px;background-image:linear-gradient(transparent 58%,var(--kc2) 58%,var(--kc2) 92%,transparent 92%);background-repeat:no-repeat;background-size:0% 100%;-webkit-box-decoration-break:clone;box-decoration-break:clone;transition:background-size 1.1s cubic-bezier(.2,.8,.2,1),box-shadow .35s,background-color .35s;cursor:help}
.fx-k[data-k].fx-drawn{background-size:100% 100%}
.fx-k[data-k]::after{content:attr(data-badge);display:inline-block;margin-left:3px;padding:1px 5px 0;border-radius:9px;font:700 9.5px/1.35 system-ui,-apple-system,"Segoe UI",sans-serif;letter-spacing:.02em;color:#fff;background:var(--kc);vertical-align:.55em;box-shadow:0 1px 3px var(--kc3);transform:scale(.6);opacity:0;transition:transform .45s cubic-bezier(.2,.9,.3,1.4) .5s,opacity .3s .5s}
.fx-k[data-k].fx-drawn::after{transform:scale(1);opacity:.92}
.fx-k[data-k].fx-glow{background-color:var(--kc2);box-shadow:0 0 0 3px var(--kc2),0 6px 18px var(--kc3);animation:fxThread 1.6s ease-in-out infinite}
.fx-k[data-k].fx-full{background-image:linear-gradient(var(--kc2),var(--kc2))}
.fx-k[data-k].fx-spark{animation:fxSpark .9s cubic-bezier(.2,.8,.2,1)}
@keyframes fxThread{0%,100%{box-shadow:0 0 0 3px var(--kc2),0 6px 18px var(--kc3)}50%{box-shadow:0 0 0 5px var(--kc2),0 8px 24px var(--kc3)}}
@keyframes fxSpark{0%{box-shadow:0 0 0 0 var(--kc3)}60%{box-shadow:0 0 0 10px rgba(255,255,255,0)}100%{box-shadow:none}}
.fx-tip{position:fixed;z-index:9999;max-width:290px;padding:10px 13px 11px;border-radius:14px;background:rgba(255,255,255,.96);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);border:1.5px solid var(--kc,#7357F6);box-shadow:0 14px 34px rgba(40,30,90,.18),0 2px 6px rgba(40,30,90,.08);font:14px/1.35 system-ui,-apple-system,"Segoe UI",sans-serif;color:#2B2840;pointer-events:none;opacity:0;transform:translateY(6px) scale(.96);transform-origin:50% 100%;transition:opacity .22s,transform .3s cubic-bezier(.2,.9,.3,1.2)}
.fx-tip.on{opacity:1;transform:none}
.fx-tip .t{display:flex;align-items:center;gap:6px;font-size:12px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:var(--kc,#7357F6)}
.fx-tip .t b{display:inline-flex;align-items:center;justify-content:center;min-width:20px;height:20px;border-radius:10px;background:var(--kc,#7357F6);color:#fff;font-size:11px}
.fx-tip .w{display:flex;flex-wrap:wrap;align-items:center;gap:4px;margin-top:7px}
.fx-tip .w span{padding:2px 8px;border-radius:9px;border:1.5px solid var(--kc2,#DDD5FF);font-size:12.5px;font-weight:600;color:#5A5577;background:#fff}
.fx-tip .w span.me{background:var(--kc,#7357F6);border-color:var(--kc,#7357F6);color:#fff}
.fx-tip .w i{font-style:normal;color:var(--kc,#7357F6);opacity:.7;font-size:12px}
.fx-tip .h{margin-top:6px;font-size:12px;color:#77738F}
.fx-3d.fx-rise{opacity:0;transform:translateY(22px) rotateX(24deg) scale(.94)}
.fx-3d.fx-rise.fx-seen{opacity:1;transform:none;transition:opacity .7s ease var(--fx-d,0s),transform .9s cubic-bezier(.2,.9,.25,1.1) var(--fx-d,0s)}
.ia-chip[data-fxg],.fx-g[data-fxg]{box-shadow:inset 4px 0 0 var(--fxg)}
.fx-pop{animation:fxPop .5s cubic-bezier(.2,.9,.3,1.3)}
@keyframes fxPop{0%{transform:scale(.85);opacity:.2}100%{transform:scale(1);opacity:1}}
@media (prefers-reduced-motion:reduce){.fx-f,.fx-in,.fx-eye,.fx-k[data-k],.fx-k[data-k]::after,.fx-tip,.fx-3d{transition:none!important}.fx-pop,.fx-k[data-k]{animation:none!important}.fx-k[data-k]{background-size:100% 100%}.fx-3d.fx-rise{opacity:1;transform:none}.fx-sci{transition:none}}
@media print{.fx-sc .fx-sci{transform:none!important}.fx-scb{display:none!important}.fx-say .fx-dim{opacity:1}.fx-tip{display:none!important}.fx-k[data-k]{background-size:100% 100%!important;box-shadow:none!important}.fx-3d.fx-rise{opacity:1!important;transform:none!important}.fx-eye{display:none!important}.fx-f.fx-h{filter:none;opacity:1;color:inherit;background:none}.fx-3d .fx-in{box-shadow:none;transform:none!important}.fx-back{display:none}}'''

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
  /* ---------- карточки-ответы с подсказками на обороте (p.fx-say) ---------- */
  function sayPaint(pk) { var any = !!pk.querySelector(".ia-opt.on"), oi = Array.prototype.findIndex.call(pk.querySelectorAll(".ia-opt"), function (b) { return b.classList.contains("on") });
    if (any) { if (pk.getAttribute("data-on") !== String(oi)) pk.setAttribute("data-on", oi) } else pk.removeAttribute("data-on");
    Array.prototype.forEach.call(pk.querySelectorAll(".fx-sc"), function (w) { var b = w.querySelector(".ia-opt"), on = b.classList.contains("on");
      if (w.classList.contains("on") !== on) w.classList.toggle("on", on); w.classList.toggle("fx-dim", any && !on); b.setAttribute("aria-pressed", on ? "true" : "false");
      w.querySelector(".fx-scb").setAttribute("aria-hidden", on ? "false" : "true") }) }
  function sayAll() { Array.prototype.forEach.call(document.querySelectorAll("p.fx-say[data-h]"), function (p) {
      var pk = p.querySelector(".ia-pick"); if (!pk) return; var H = p.getAttribute("data-h").split("|");
      if (!pk.querySelector(".fx-sc")) {
        Array.prototype.forEach.call(pk.querySelectorAll(".ia-opt"), function (b, j) {
          var s = (b.textContent || "").trim(), m = /^(\S+)\s+([\s\S]+)$/.exec(s), emo = m && !/[A-Za-zА-Яа-яЁёІіЇїЄєҐґÄÖÜäöüß0-9]/.test(m[1]) ? m[1] : "", say = emo ? m[2] : s;
          if (emo) { b.textContent = ""; var e = document.createElement("span"); e.className = "fx-se"; e.textContent = emo; b.appendChild(e); b.appendChild(document.createTextNode(" ")); var q = document.createElement("span"); q.textContent = say; b.appendChild(q) }
          var w = document.createElement("span"); w.className = "fx-sc"; var inn = document.createElement("span"); inn.className = "fx-sci"; var bk = document.createElement("span"); bk.className = "fx-scb"; bk.setAttribute("role", "button");
          var h = document.createElement("b"); h.textContent = (emo ? emo + " " : "") + "… " + say; bk.appendChild(h);
          (H[j] || "").split(";").forEach(function (x) { x = x.trim(); if (x) { var u = document.createElement("u"); u.textContent = x; bk.appendChild(u) } });
          b.parentNode.insertBefore(w, b); w.appendChild(inn); inn.appendChild(b); inn.appendChild(bk); b.title = say;
          bk.addEventListener("click", function (ev) { ev.stopPropagation(); b.click() }) });
        try { new MutationObserver(function () { sayPaint(pk) }).observe(pk, { attributes: true, attributeFilter: ["class"], subtree: true }) } catch (e) { }
      }
      sayPaint(pk) }) }
  /* ---------- сочетания урока и род ---------- */
  var KC = ["#7357F6", "#E0457B", "#0B8FD0", "#E39A2D", "#2BA57A", "#B04FC4", "#3F6FD8", "#D2662B"];
  function rgba(h, a) { var n = parseInt(h.slice(1), 16); return "rgba(" + (n >> 16 & 255) + "," + (n >> 8 & 255) + "," + (n & 255) + "," + a + ")" }
  var io = null; try { io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add(e.target.classList.contains("fx-k") ? "fx-drawn" : "fx-seen"); io.unobserve(e.target) } }) }, { threshold: .35 }) } catch (e) { io = null }
  function reveal(el, cls) { if (el.__fxr) return; el.__fxr = 1; if (io) io.observe(el); else el.classList.add(cls) }
  function kAll() { Array.prototype.forEach.call(document.querySelectorAll(".fx-k[data-k]"), function (k) {
      var c = +k.getAttribute("data-c") || 0, col = KC[(c ? c - 1 : 0) % KC.length];
      if (!k.__fxc) { k.__fxc = 1; k.style.setProperty("--kc", col); k.style.setProperty("--kc2", rgba(col, .2)); k.style.setProperty("--kc3", rgba(col, .34)); k.setAttribute("tabindex", "0");
        k.setAttribute("data-badge", (k.getAttribute("data-src") || "1.2") + (c ? "·" + c : "")) }
      var gs = k.querySelectorAll(".gap"), full = gs.length > 0; Array.prototype.forEach.call(gs, function (g) { if (!(g.textContent || "").trim()) full = false });
      if (full && !k.classList.contains("fx-full")) { k.classList.add("fx-spark"); setTimeout(function () { k.classList.remove("fx-spark") }, 900) }
      k.classList.toggle("fx-full", full); reveal(k, "fx-drawn") });
    Array.prototype.forEach.call(document.querySelectorAll(".fx-3d"), function (w, i) { if (!w.classList.contains("fx-rise")) { w.classList.add("fx-rise"); var it = w.closest(".it"), n = it ? Array.prototype.indexOf.call(it.querySelectorAll(".fx-3d"), w) : 0; w.style.setProperty("--fx-d", (n * .09).toFixed(2) + "s") } reveal(w, "fx-seen") }) }
  var tip = null, tipFor = null;
  function tipShow(k) {
    if (!tip) { tip = document.createElement("div"); tip.className = "fx-tip"; tip.setAttribute("role", "tooltip"); document.body.appendChild(tip) }
    var c = +k.getAttribute("data-c") || 0, me = exNum(k), ws = (k.getAttribute("data-w") || "").split(/\s*[·,]\s*/).filter(Boolean);
    if (ws.indexOf(me) < 0) ws.push(me); var OR = { "1.9": 1.25, "1.11": 1.35, "1.10": 1.95 }; function ord(w) { if (OR[w]) return OR[w]; var x = w.split(".").map(Number); return x[0] + (x[1] || 0) / 100 } ws.sort(function (a, b) { return ord(a) - ord(b) });
    var src = k.getAttribute("data-src") || "1.2";
    tip.innerHTML = '<div class="t">🧵 ' + (UK ? "Сполучення з " : "Сочетание из ") + src + (c ? ' · <b>' + c + '</b>' : "") + '</div><div class="w">' +
      ['<span>' + src + '</span>'].concat(ws.filter(function (w) { return w !== src }).map(function (w) { return '<span' + (w === me ? ' class="me"' : "") + '>' + w + '</span>' })).join("<i>→</i>") + '</div><div class="h">' +
      (UK ? "Згадай пару з " + src + " — і скажи сполучення цілим." : "Вспомни пару из " + src + " — и скажи сочетание целиком.") + '</div>';
    ["--kc", "--kc2"].forEach(function (v) { tip.style.setProperty(v, k.style.getPropertyValue(v)) });
    var r = k.getBoundingClientRect(), tw = Math.min(290, window.innerWidth - 16); tip.style.maxWidth = tw + "px";
    var th = tip.offsetHeight || 90, x = Math.max(8, Math.min(window.innerWidth - tw - 8, r.left + r.width / 2 - tw / 2)), y = r.top - th - 12; if (y < 8) y = r.bottom + 12;
    tip.style.left = x + "px"; tip.style.top = y + "px"; tipFor = k; requestAnimationFrame(function () { tip && tip.classList.add("on") });
    var v = k.getAttribute("data-k") || ""; Array.prototype.forEach.call(document.querySelectorAll(".fx-k[data-k]"), function (z) { z.classList.toggle("fx-glow", z.getAttribute("data-k") === v) }) }
  function tipHide() { if (tip) tip.classList.remove("on"); tipFor = null; Array.prototype.forEach.call(document.querySelectorAll(".fx-k[data-k].fx-glow"), function (z) { z.classList.remove("fx-glow") }) }
  document.addEventListener("pointerover", function (e) { if (e.pointerType === "touch") return; var k = e.target.closest && e.target.closest(".fx-k[data-k]"); if (k && k !== tipFor && !(e.target.closest(".gap"))) tipShow(k) });
  document.addEventListener("pointerout", function (e) { var k = e.target.closest && e.target.closest(".fx-k[data-k]"); if (!k || (e.relatedTarget && k.contains(e.relatedTarget))) return; tipHide() });
  document.addEventListener("focusin", function (e) { var k = e.target.closest && e.target.closest(".fx-k[data-k]"); if (k && e.target === k) tipShow(k) });
  document.addEventListener("focusout", function (e) { if (e.target.classList && e.target.classList.contains("fx-k")) tipHide() });
  window.addEventListener("scroll", function () { if (tipFor) tipHide() }, { passive: true });
  function gAll() { Array.prototype.forEach.call(document.querySelectorAll(".ia-chip,.fx-g"), function (c) { var a = gender(c.textContent); if (a) { c.setAttribute("data-fxg", a); c.style.setProperty("--fxg", GC[a]) } }) }
  /* ---------- клики ---------- */
  document.addEventListener("click", function (e) {
    var t = e.target; if (!t.closest) return;
    var eye = t.closest(".fx-eye"); if (eye) { e.preventDefault(); e.stopPropagation(); var p = itemOf(eye), k = keyOf(p.querySelector(".fx-f") || eye); if (!k) return;
      var hidden = !!p.querySelector(".fx-f.fx-h"); FS["e" + k] = hidden ? 1 : 2; save(); paintItem(p); var o = {}; o["e" + k] = FS["e" + k]; send(o); return }
    var kk = t.closest(".fx-k[data-k]"); if (kk && !t.closest(".gap") && !t.closest(".fx-f") && !t.closest("button")) { if (tipFor === kk) tipHide(); else tipShow(kk) } else if (tipFor && !t.closest(".fx-tip")) tipHide();
    var f = t.closest(".fx-f.fx-h"); if (f) { e.preventDefault(); f.classList.add("fx-peek"); setTimeout(function () { f.classList.remove("fx-peek") }, 1500); return }
    var w = t.closest(".fx-3d"); if (w) { var k2 = keyOf(w); if (!k2) return; FS["f" + k2] = w.classList.contains("fx-flip") ? 0 : 1; save(); cardPaint(w); var o2 = {}; o2["f" + k2] = FS["f" + k2]; send(o2) }
  }, true);
  document.addEventListener("input", function (e) { if (e.target.closest && e.target.closest(".fx-k[data-k]")) kAll(); var w = e.target.closest && e.target.closest("p"); if (w && w.querySelector(".fx-3d")) { var k = keyOf(w.querySelector(".fx-3d")); delete FS["f" + k]; save(); cardPaint(w.querySelector(".fx-3d")) } });
  /* ---------- вместе (mn.js) ---------- */
  document.addEventListener("gm:recv", function (e) { var m = e.detail || {}; if (!m.fx || typeof m.fx !== "object") return;
    Object.keys(m.fx).forEach(function (k) { if (/^[ef][\d.]+:\d+$/.test(k) && (m.fx[k] === null || typeof m.fx[k] === "number")) { if (m.fx[k] === null) delete FS[k]; else FS[k] = m.fx[k] } });
    if (m.fx.all) { } save(); paintAll(); cardsAll() });
  document.addEventListener("gm:link", function () { var o = {}; Object.keys(FS).forEach(function (k) { o[k] = FS[k] }); if (Object.keys(o).length) send(o) });
  /* ---------- запуск и слежение (круг сайта, слой interact.py) ---------- */
  var busy = false; function all() { if (busy) return; busy = true; try { paintAll(); cardsAll(); sayAll(); kAll(); gAll() } finally { busy = false } }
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
        if 'class="fx-say' in b: k.append(f"карточки-ответы ({b.count('class=\"fx-say')})")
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
