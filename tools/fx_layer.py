#!/usr/bin/env python3
"""FX-слой страницы урока (22.12, решение преподавателя: «слова исчезают и появляются, стильно и под дизайн сайта», 3D).
Ставится в страницу так же, как interact.py — между <!--fx-layer--> и <!--/fx-layer-->; повторный запуск заменяет слой.
Работает вместе со слоем interact.py и с кругом сайта (play.js): обработчики — через document, состояние — по номеру упражнения.

Разметка, которую понимает слой:
  span.fx-f[data-l="1|2|3"]   — «исчезающая опора»: слово или кусок реплики. Слова с data-l ≤ ступени упражнения скрыты
                                 (размываются и тают, на месте — пунктирный след нужной длины). Ступень по умолчанию — 1;
                                 кнопка 🫥 у пункта прячет / показывает опору этого пункта; нажатие на скрытое слово — подсмотреть на 1,5 с.
                                 Каркас «исчезает к 3-му пункту»: в пункте 1 data-l="3", в пункте 2 — "2", в пункте 3 — "1".
  img.fx-card + span.fx-tr    — 1.10 «Згадай слово» (22.12, решение преподавателя: одной картинки мало): под карточкой — перевод слова на L1 (span.fx-tr),
                                 дальше предложение на изучаемом языке с пропуском. Картинку без перевода и предложения не ставить.
  img.fx-card                 — 3D-карточка (1.10): наклон за курсором, блик; когда в пропуск этого пункта
                                 вписано слово, карточка переворачивается и показывает написанное; род и цвет — из ключа урока, если слово и артикль верны
                                 (der — синий, die — красный, das — зелёный, мн. ч. — жёлтый); нажатие — перевернуть обратно.
  span.fx-k[data-k="…"]       — сочетание урока (1.2), которое возвращается в Тексте и Частях 2–3: только цветная лента (22.12, решение преподавателя:
                                 никаких цифр в тексте и никакой информации при наведении — подсказку, маршрут и подсветку не возвращать).
  p.fx-say[data-h="…; …; …|…|…"] — карточки-ответы (1.9 «Слово про мене», просьба преподавателя 22.12): в пункте — начало фразы на изучаемом
                                 языке и выбор [A / B / C] — её продолжения; кнопки становятся карточками, нажатая зажигается и
                                 переворачивается: на обороте — 2–3 фразы, которые помогут продолжить рассказ (data-h: варианты через «|», фразы через «;»).
  p[data-b="🧳 den Koffer {packen}; …|…|…"] — ветки (22.12, вечер; в 1.9 и в любом пункте с кнопками «[A / B / C]»): после выбора под ним раскрываются 2–3 сочетания
                                 именно для этого варианта; слово в {…} скрыто туманом (видна первая буква и длина) — ученик вспоминает
                                 и называет его, нажатие открывает слово по буквам; внизу собирается «дорожка» выбранного (что сказать целиком).
                                 Состояние — FS["b<упр>:<пункт>"] (биты: вариант*4 + сочетание), синхронизация тем же каналом gm:send.
                                 Повторное нажатие — обратно. Выбор хранит и пересылает собеседнику слой interact.py (S.p) — переворот общий.
  слова рамки (ia-chip) и слова с артиклем в .fx-g — цветная метка рода.
Вместе (видеоурок, mn.js): состояние кнопок 🫥 и ручной переворот карточек идут каналом «gm:send» / «gm:recv» ({fx: {…}}).
Пример: python3 fx_layer.py part1.html part2.html part3.html   (после interact.py, перед публикацией)
        python3 fx_layer.py --report part2.html
"""
import re, sys
# 22.12: всюду .fx-k[data-k], не просто .fx-k — слой трогает только нитки из разметки урока, а не одноимённые классы оболочки (play.js)

CSS = r'''.page .it>p.fx-say{width:470px;max-width:100%;box-sizing:border-box}
.page .fx-say .ia-pick{display:grid!important;grid-template-columns:repeat(3,minmax(min-content,1fr));align-items:stretch;gap:9px;width:100%;max-width:470px;transition:grid-template-columns .55s cubic-bezier(.2,.9,.25,1);box-sizing:border-box;margin:12px auto 4px!important;padding:0!important;background:none!important;border:0!important;border-radius:0!important;box-shadow:none!important;white-space:normal;line-height:1.3;text-align:center}
.page .fx-say .ia-pick[data-on="0"]{grid-template-columns:1fr 46px 46px}.page .fx-say .ia-pick[data-on="1"]{grid-template-columns:46px 1fr 46px}.page .fx-say .ia-pick[data-on="2"]{grid-template-columns:46px 46px 1fr}
.page .fx-say .ia-pick>i{display:none!important}
.fx-sc{display:grid;min-width:0;perspective:1000px}
.fx-sci{position:relative;display:grid;min-width:0;transform-style:preserve-3d;transition:transform .7s cubic-bezier(.2,.9,.25,1.12)}
.fx-sc.on .fx-sci{transform:rotateY(180deg)}
.page .fx-say .fx-sci>.ia-opt,.fx-scb{grid-area:1/1;box-sizing:border-box;width:auto!important;max-width:none!important;justify-self:stretch;min-width:0;min-height:122px;display:flex!important;flex-direction:column;align-items:center;justify-content:center;gap:6px;margin:0!important;padding:12px 6px!important;border-radius:16px!important;white-space:normal!important;overflow-wrap:break-word;backface-visibility:hidden;-webkit-backface-visibility:hidden;cursor:pointer}
.page .fx-say .fx-sci>.ia-opt{font-size:var(--fxs,.94em)!important;font-weight:600!important;line-height:1.3!important;color:#2C4566!important;background:linear-gradient(165deg,#FFFFFF,#EEF3FA)!important;border:1.5px solid #C3D0E3!important;box-shadow:0 6px 16px rgba(30,50,90,.13)!important;opacity:1!important;animation:none!important;transform:none!important;transition:border-color .2s,box-shadow .25s!important}
.page .fx-say .fx-sci>.ia-opt:hover,.page .fx-say .fx-sci>.ia-opt:focus-visible{border-color:#7357F6!important;box-shadow:0 10px 24px rgba(115,87,246,.25)!important}
.fx-say .fx-se{font-size:1.75em;line-height:1.1}
.fx-scb{padding:11px 12px!important;transform:rotateY(180deg);justify-content:flex-start!important;gap:5px!important;text-align:left;align-items:stretch!important;position:absolute;inset:0;overflow:hidden;color:#2B2840;background:linear-gradient(160deg,#FFFBEF,#FFF0C9);border:2px solid #E39A2D;box-shadow:0 0 0 4px rgba(227,154,45,.22),0 10px 26px rgba(227,154,45,.32)}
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
.fx-tr{display:block;width:fit-content;max-width:100%;margin:0 auto 10px;padding:3px 14px;border-radius:999px;background:#EFEAFF;color:#4A3FA0;font-weight:600;font-size:.92em;line-height:1.35;text-align:center}
.fx-back{position:absolute;inset:0;transform:rotateY(180deg);display:flex;align-items:center;justify-content:center;flex-direction:column;gap:6px;padding:12px;background:linear-gradient(150deg,#FFFDF8,#F6F1FF);border:2px solid var(--fx-c,#7357F6)}
.fx-back b{font-family:"Caveat",cursive;font-size:30px;line-height:1.05;color:var(--fx-c,#3D6CB5);text-align:center;word-break:break-word}
.fx-back i{font-style:normal;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--fx-c,#7357F6);opacity:.8}
.fx-k[data-k]{--kc:#7357F6;--kc2:rgba(115,87,246,.20);--kc3:rgba(115,87,246,.32);position:relative;border-radius:4px;padding:0 1px;background-image:linear-gradient(transparent 58%,var(--kc2) 58%,var(--kc2) 92%,transparent 92%);background-repeat:no-repeat;background-size:0% 100%;-webkit-box-decoration-break:clone;box-decoration-break:clone;transition:background-size 1.1s cubic-bezier(.2,.8,.2,1)}
.fx-k[data-k].fx-drawn{background-size:100% 100%}
.fx-k[data-k].fx-full{background-image:linear-gradient(var(--kc2),var(--kc2))}
.fx-k[data-k].fx-spark{animation:fxSpark .9s cubic-bezier(.2,.8,.2,1)}
@keyframes fxSpark{0%{box-shadow:0 0 0 0 var(--kc3)}60%{box-shadow:0 0 0 10px rgba(255,255,255,0)}100%{box-shadow:none}}
.fx-3d.fx-rise{opacity:0;transform:translateY(22px) rotateX(24deg) scale(.94)}
.fx-3d.fx-rise.fx-seen{opacity:1;transform:none;transition:opacity .7s ease var(--fx-d,0s),transform .9s cubic-bezier(.2,.9,.25,1.1) var(--fx-d,0s)}
.ia-chip[data-fxg],.fx-g[data-fxg]{box-shadow:inset 4px 0 0 var(--fxg)}
.fx-pop{animation:fxPop .5s cubic-bezier(.2,.9,.3,1.3)}
@keyframes fxPop{0%{transform:scale(.85);opacity:.2}100%{transform:scale(1);opacity:1}}
.fx-msg{position:relative;max-width:min(560px,86%);margin:10px auto 10px 0!important;padding:10px 14px 11px!important;border-radius:18px 18px 18px 6px;background:linear-gradient(180deg,#F6F3FF,#EFEAFF);box-shadow:0 1px 0 rgba(115,87,246,.10),0 6px 16px rgba(60,40,140,.06);animation:fxMsgIn .5s cubic-bezier(.2,.9,.3,1.1) both}
.fx-msg.fx-me{margin:10px 0 10px auto!important;border-radius:18px 18px 6px 18px;background:linear-gradient(180deg,#EAF6FF,#DDEFFF);box-shadow:0 1px 0 rgba(11,143,208,.12),0 6px 16px rgba(11,100,160,.07)}
.fx-msg .who{display:block;margin:0 0 3px;font:700 11.5px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;letter-spacing:.04em;text-transform:uppercase;color:#7357F6}
.fx-msg.fx-me .who{color:#0B7FC0;text-align:right}
.fx-msg .tm{float:right;margin:6px 0 -4px 10px;font:11px system-ui,sans-serif;color:#9A97B0}
@keyframes fxMsgIn{from{opacity:0;transform:translateY(10px) scale(.97)}to{opacity:1;transform:none}}
.fx-mail{position:relative;margin:0 0 0 0!important;padding:9px 16px 9px 18px!important;background:#FFFDF8;border-left:3px solid #E7C98B;border-right:1px solid #F1E6CF}
.fx-mail:first-of-type{border-top:1px solid #F1E6CF;border-radius:12px 12px 0 0;padding-top:12px!important}
.fx-mail:last-of-type{border-bottom:1px solid #F1E6CF;border-radius:0 0 12px 12px;padding-bottom:13px!important;box-shadow:0 10px 24px rgba(120,90,30,.08)}
.fx-mail .mh{display:block;margin:-2px 0 9px;padding:0 0 8px;border-bottom:1px dashed #EAD9B6;font:600 12.5px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif;color:#9A7A3A}
.fx-mail .mh b{color:#5E4A1E}
.fx-mail .mail-l{font-family:Georgia,"Times New Roman",serif;font-size:1.02em}
@media print{.fx-msg{animation:none;box-shadow:none;border:1px solid #DDD}}
.fx-prev{display:block;margin:-2px 0 8px;padding:6px 10px;border-radius:12px;background:rgba(255,255,255,.55);border:1px dashed rgba(115,87,246,.25);font-size:.78em;line-height:1.35;color:#6F6A8C;opacity:.85;text-align:left}
.fx-prev b{font:700 10.5px/1 system-ui,sans-serif;letter-spacing:.05em;text-transform:uppercase;color:#9C8FE8;margin-right:6px}
.fx-mail .fx-prev{border-color:#EAD9B6;color:#8A7A58;font-family:Georgia,serif}
.fx-prev i{font-style:normal;color:#7357F6;font-weight:600}
@media print{.fx-prev{display:none!important}}
.fx-br{display:block;margin:10px auto 2px;max-width:470px;text-align:left}
.fx-br[hidden]{display:none}
.fx-br .bt{display:block;margin:0 0 7px 2px;font:600 12px/1.3 system-ui,-apple-system,"Segoe UI",sans-serif;letter-spacing:.03em;color:#9A7A3A}
.fx-br .bl{display:flex;flex-wrap:wrap;gap:8px}
.fx-bc{position:relative;display:inline-flex;align-items:center;gap:6px;padding:7px 13px 7px 10px;border-radius:999px;border:1.5px solid #E7C98B;background:linear-gradient(180deg,#FFFDF6,#FFF3D6);color:#3A3326;font:inherit;font-size:.93em;line-height:1.3;cursor:pointer;box-shadow:0 3px 10px rgba(185,130,30,.13);opacity:0;transform:translateY(10px) scale(.92);animation:fxBcIn .5s cubic-bezier(.2,.9,.3,1.25) forwards;animation-delay:var(--d,0s);transition:border-color .2s,box-shadow .25s,background .3s}
.fx-bc:hover,.fx-bc:focus-visible{border-color:#E39A2D;box-shadow:0 6px 16px rgba(227,154,45,.28);outline:none}
.fx-bc .be{font-size:1.15em}
.fx-v{display:inline-flex;align-items:baseline;padding:0 5px;border-radius:7px;background:rgba(115,87,246,.13);box-shadow:inset 0 -2px 0 rgba(115,87,246,.5);color:#6E5FD0;font-weight:700;letter-spacing:.06em}
.fx-v i{font-style:normal;filter:blur(1.6px);opacity:.75;letter-spacing:.12em}
.fx-bc.ok{border-color:#2BA57A;background:linear-gradient(180deg,#F4FFF9,#DDF6EA);box-shadow:0 0 0 3px rgba(43,165,122,.16),0 6px 16px rgba(43,165,122,.18);cursor:default}
.fx-bc.ok .fx-v{background:none;box-shadow:inset 0 -2px 0 rgba(43,165,122,.55);color:#16795A;letter-spacing:0}
.fx-v .ch{display:inline-block;opacity:0;transform:translateY(-.5em) rotateX(80deg);animation:fxCh .42s cubic-bezier(.2,.9,.3,1.3) forwards;animation-delay:calc(var(--c) * 55ms)}
.fx-path{display:flex;flex-wrap:wrap;align-items:center;gap:5px;margin:12px 0 0;padding:9px 12px;border-radius:14px;background:linear-gradient(90deg,rgba(115,87,246,.07),rgba(43,165,122,.07));border:1.5px dashed rgba(115,87,246,.3);font-size:.92em}
.fx-path[hidden]{display:none}
.fx-path span{padding:2px 9px;border-radius:10px;background:#fff;box-shadow:0 1px 4px rgba(40,30,90,.08);animation:fxBcIn .45s cubic-bezier(.2,.9,.3,1.2) both}
.fx-path i{font-style:normal;color:#9C8FE8}
.fx-path .mic{margin-left:auto;background:none;box-shadow:none;font-weight:700;color:#7357F6;animation:fxPulse 1.8s ease-in-out infinite}
@keyframes fxBcIn{to{opacity:1;transform:none}}
@keyframes fxCh{to{opacity:1;transform:none}}
@keyframes fxPulse{0%,100%{opacity:.65}50%{opacity:1}}
@media (prefers-reduced-motion:reduce){.fx-bc,.fx-v .ch,.fx-path span{animation:none!important;opacity:1;transform:none}}
@media print{.fx-br,.fx-path{display:none!important}}
@media (prefers-reduced-motion:reduce){.fx-msg{animation:none}}
@media (prefers-reduced-motion:reduce){.fx-f,.fx-in,.fx-eye,.fx-k[data-k],.fx-3d{transition:none!important}.fx-pop,.fx-k[data-k]{animation:none!important}.fx-k[data-k]{background-size:100% 100%}.fx-3d.fx-rise{opacity:1;transform:none}.fx-sci{transition:none}}
@media print{.fx-sc .fx-sci{transform:none!important}.fx-scb{display:none!important}.fx-say .fx-dim{opacity:1}.fx-k[data-k]{background-size:100% 100%!important;box-shadow:none!important}.fx-3d.fx-rise{opacity:1!important;transform:none!important}.fx-eye{display:none!important}.fx-f.fx-h{filter:none;opacity:1;color:inherit;background:none}.fx-3d .fx-in{box-shadow:none;transform:none!important}.fx-back{display:none}}'''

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
  /* 22.12 (решение преподавателя, скриншот a2_5: «der Garage» → карточка «DER»): род карточки — из ключа урока (siteLX, check.json), а не из того, что вписал ученик.
     {a: род} — слово и артикль верны; {q: 1} — слово верное, а артикль неверный или пропущен: «der · die · das ?», серым; null — слово другое или ключа нет: род не показываем */
  function keyGender(w, t) {
    var L = window.siteLX, E = L && L.ex && L.ex(exNum(w)), p = itemOf(w), n = p && p.querySelector(".n"); if (!E || !Array.isArray(E.a)) return null;
    var e = E.a[(parseInt(n && n.textContent, 10) || 0) - 1]; if (!e) return null;
    var RX = /^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|mein|meine|dein|deine|sein|seine|ihr|ihre|unser|unsere)\s+(.+)$/i;
    function nm(x) { return String(x || "").toLowerCase().replace(/ß/g, "ss").replace(/[.,!?;:]/g, "").replace(/\s+/g, " ").trim() }
    var V = [].concat(e.a, e.alt || []).join(" / ").replace(/\([^)]*\)/g, " ").split(/\s+\/\s+/).map(nm).filter(Boolean);
    var a = null; V.forEach(function (x) { a = a || gender(x + " ") }); if (!a) return null;
    var m = RX.exec(nm(t)), noun = m ? m[2] : nm(t), same = V.some(function (x) { var k = RX.exec(x); return (k ? k[2] : x) === noun }); if (!same) return null;
    return V.indexOf(nm(t)) >= 0 && m ? { a: a } : { q: 1 };
  }
  function gender(t) { var m = /^\s*(der|die|das)\s/i.exec(t || ""); return m ? m[1].toLowerCase() : null }
  function cardPaint(w) {
    var p = itemOf(w), g = p && p.querySelector(".gap"), t = g ? (g.textContent || "").trim() : "", k = keyOf(w), man = FS["f" + k];
    var back = w.querySelector(".fx-back"), b = back.querySelector("b"), i = back.querySelector("i");
    var flip = man != null ? !!man : !!t;
    if (t) { var kg = keyGender(w, t), a = kg && kg.a; back.style.setProperty("--fx-c", a ? GC[a] : kg ? "#8A8FA3" : "#7357F6"); if (b.textContent !== t) b.textContent = t; var lb = a ? a : kg ? "der · die · das ?" : (UK ? "твоє слово" : "твоё слово"); if (i.textContent !== lb) i.textContent = lb }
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
      if (!pk.querySelector(".fx-sc")) { var mx = 0;
        Array.prototype.forEach.call(pk.querySelectorAll(".ia-opt"), function (b, j) {
          var s = (b.textContent || "").trim(), m = /^(\S+)\s+([\s\S]+)$/.exec(s), emo = m && !/[A-Za-zА-Яа-яЁёІіЇїЄєҐґÄÖÜäöüß0-9]/.test(m[1]) ? m[1] : "", say = emo ? m[2] : s;
          if (emo) { b.textContent = ""; var e = document.createElement("span"); e.className = "fx-se"; e.textContent = emo; b.appendChild(e); b.appendChild(document.createTextNode(" ")); var q = document.createElement("span"); q.textContent = say; b.appendChild(q) }
          var w = document.createElement("span"); w.className = "fx-sc"; var inn = document.createElement("span"); inn.className = "fx-sci"; var bk = document.createElement("span"); bk.className = "fx-scb"; bk.setAttribute("role", "button");
          var h = document.createElement("b"); h.textContent = (emo ? emo + " " : "") + "… " + say; bk.appendChild(h);
          (H[j] || "").split(";").forEach(function (x) { x = x.trim(); if (x) { var u = document.createElement("u"); u.textContent = x; bk.appendChild(u) } });
          b.parentNode.insertBefore(w, b); w.appendChild(inn); inn.appendChild(b); inn.appendChild(bk); b.title = say;
          say.split(/\s+/).forEach(function (x) { mx = Math.max(mx, x.length) });
          bk.addEventListener("click", function (ev) { ev.stopPropagation(); b.click() }) });
        if (mx > 9) pk.style.setProperty("--fxs", (.94 * 9.2 / mx).toFixed(3) + "em");          // длинное слово (department, Erdgeschoss) — шрифт карточек мельче, чтобы не касалось края
        try { new MutationObserver(function () { sayPaint(pk) }).observe(pk, { attributes: true, attributeFilter: ["class"], subtree: true }) } catch (e) { }
      }
      sayPaint(pk) }) }

  /* ---------- ветки: сочетания раскрываются под выбранной карточкой (p.fx-say[data-b]) ---------- */
  function brParse(x) { var m = /^\s*(\S+)\s+([\s\S]*)$/.exec(x || ""), emo = "", t = (x || "").trim();
    if (m && !/[A-Za-zÄÖÜäöüß0-9{]/.test(m[1])) { emo = m[1]; t = m[2].trim() }
    var h = /^([\s\S]*?)\{([^}]+)\}([\s\S]*)$/.exec(t); return h ? { e: emo, a: h[1], w: h[2], z: h[3], t: (h[1] + h[2] + h[3]).replace(/\s+/g, " ").trim() } : { e: emo, a: t, w: "", z: "", t: t } }
  function brStem(p) { var c = p.cloneNode(true); Array.prototype.forEach.call(c.querySelectorAll(".n,.emo,.ia-pick,.fx-br,.fx-path,.fx-eye,button"), function (x) { x.remove() });
    return (c.textContent || "").replace(/\s+/g, " ").replace(/[\s…\.]+$/, "").trim() }
  function brChip(c, open, d) { var b = document.createElement("button"); b.type = "button"; b.className = "fx-bc" + (open ? " ok" : ""); b.style.setProperty("--d", d + "s");
    if (c.e) { var e = document.createElement("span"); e.className = "be"; e.textContent = c.e; b.appendChild(e) }
    var t = document.createElement("span"); t.appendChild(document.createTextNode(c.a));
    if (c.w) { var v = document.createElement("span"); v.className = "fx-v";
      if (open) c.w.split("").forEach(function (ch, k) { var q = document.createElement("span"); q.className = "ch"; q.style.setProperty("--c", k); q.textContent = ch === " " ? "\u00a0" : ch; v.appendChild(q) });
      else { v.appendChild(document.createTextNode(c.w.charAt(0))); var i = document.createElement("i"); i.textContent = c.w.slice(1).replace(/\S/g, "·"); v.appendChild(i) }
      t.appendChild(v) }
    t.appendChild(document.createTextNode(c.z)); b.appendChild(t); return b }
  function brPaint(p) { var pk = p.querySelector(".ia-pick"), br = p.querySelector(":scope > .fx-br"), pa = p.querySelector(":scope > .fx-path"); if (!pk || !br) return;
    var opts = pk.querySelectorAll(".ia-opt"), oi = Array.prototype.findIndex.call(opts, function (b) { return b.classList.contains("on") });
    var k = keyOf(p), bits = k && FS["b" + k] ? FS["b" + k] : 0, B = p.__B;
    if (oi < 0 || !B[oi] || !B[oi].length) { br.hidden = true; pa.hidden = true; br.removeAttribute("data-i"); return }
    br.hidden = false; var sig = oi + ":" + bits;
    if (br.getAttribute("data-s") !== sig) { var fresh = br.getAttribute("data-i") !== String(oi), old = +(br.getAttribute("data-b") || 0);
      var bl = br.querySelector(".bl"); bl.textContent = "";
      B[oi].forEach(function (c, j) { var on = !!(bits & (1 << (oi * 4 + j))), was = !!(old & (1 << (oi * 4 + j)));
        var ch = brChip(c, on, fresh ? .08 * j + .25 : 0); if (!fresh) ch.style.animation = "none", ch.style.opacity = 1, ch.style.transform = "none";
        if (on && was) Array.prototype.forEach.call(ch.querySelectorAll(".ch"), function (q) { q.style.animation = "none"; q.style.opacity = 1; q.style.transform = "none" });
        ch.setAttribute("data-j", j); bl.appendChild(ch) });
      br.setAttribute("data-s", sig); br.setAttribute("data-i", oi); br.setAttribute("data-b", bits) }
    var parts = (p.classList.contains("fx-say") && p.__stem ? [p.__stem] : []).concat([(opts[oi].textContent || "").replace(/\s+/g, " ").trim()]), base = parts.length;
    B[oi].forEach(function (c, j) { if (bits & (1 << (oi * 4 + j))) parts.push((c.e ? c.e + " " : "") + c.t) });
    var any = parts.length > base, html = parts.map(function (x) { return "<span>" + esc(x) + "</span>" }).join("<i>→</i>") + (any ? '<span class="mic">🎤 ' + (UK ? "скажи все разом" : "скажи всё целиком") + "</span>" : "");
    pa.hidden = !any; if (pa.__h !== html) { pa.innerHTML = html; pa.__h = html } }
  function brAll() { Array.prototype.forEach.call(document.querySelectorAll("p[data-b]"), function (p) {
      var pk = p.querySelector(".ia-pick"); if (!pk) return;
      if (!p.__B) { p.__B = p.getAttribute("data-b").split("|").map(function (o) { return o.split(";").map(function (x) { return x.trim() }).filter(Boolean).map(brParse) });
        p.__stem = brStem(p);
        var br = document.createElement("span"); br.className = "fx-br"; br.hidden = true;
        br.innerHTML = '<span class="bt">' + (UK ? "Як саме? Натисни — і згадай приховане слово" : "Как именно? Нажми — и вспомни скрытое слово") + '</span><span class="bl"></span>';
        var pa = document.createElement("span"); pa.className = "fx-path"; pa.hidden = true; p.appendChild(br); p.appendChild(pa);
        br.addEventListener("click", function (ev) { var c = ev.target.closest(".fx-bc"); if (!c || c.classList.contains("ok")) return; ev.stopPropagation();
          var oi = +br.getAttribute("data-i"), j = +c.getAttribute("data-j"), k = keyOf(p); if (!k) return;
          FS["b" + k] = (FS["b" + k] || 0) | (1 << (oi * 4 + j)); save(); var o = {}; o["b" + k] = FS["b" + k]; send(o); brPaint(p) });
        try { new MutationObserver(function () { brPaint(p) }).observe(pk, { attributes: true, attributeFilter: ["class"], subtree: true }) } catch (e) { } }
      brPaint(p) }) }
  /* ---------- сочетания урока и род ---------- */
  var KC = ["#7357F6", "#E0457B", "#0B8FD0", "#E39A2D", "#2BA57A", "#B04FC4", "#3F6FD8", "#D2662B"];
  function rgba(h, a) { var n = parseInt(h.slice(1), 16); return "rgba(" + (n >> 16 & 255) + "," + (n >> 8 & 255) + "," + (n & 255) + "," + a + ")" }
  var io = null; try { io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add(e.target.classList.contains("fx-k") ? "fx-drawn" : "fx-seen"); io.unobserve(e.target) } }) }, { threshold: .35 }) } catch (e) { io = null }
  function reveal(el, cls) { if (el.__fxr) return; el.__fxr = 1; if (io) io.observe(el); else el.classList.add(cls) }
  function kAll() { Array.prototype.forEach.call(document.querySelectorAll(".fx-k[data-k]"), function (k) {
      var c = +k.getAttribute("data-c") || 0, col = KC[(c ? c - 1 : 0) % KC.length];
      if (!k.__fxc) { k.__fxc = 1; k.style.setProperty("--kc", col); k.style.setProperty("--kc2", rgba(col, .2)); k.style.setProperty("--kc3", rgba(col, .34)) }
      var gs = k.querySelectorAll(".gap"), full = gs.length > 0; Array.prototype.forEach.call(gs, function (g) { if (!(g.textContent || "").trim()) full = false });
      if (full && !k.classList.contains("fx-full")) { k.classList.add("fx-spark"); setTimeout(function () { k.classList.remove("fx-spark") }, 900) }
      k.classList.toggle("fx-full", full); reveal(k, "fx-drawn") });
    Array.prototype.forEach.call(document.querySelectorAll(".fx-3d"), function (w, i) { if (!w.classList.contains("fx-rise")) { w.classList.add("fx-rise"); var it = w.closest(".it"), n = it ? Array.prototype.indexOf.call(it.querySelectorAll(".fx-3d"), w) : 0; w.style.setProperty("--fx-d", (n * .09).toFixed(2) + "s") } reveal(w, "fx-seen") }) }
  function gAll() { Array.prototype.forEach.call(document.querySelectorAll(".ia-chip,.fx-g"), function (c) { var a = gender(c.textContent); if (a) { c.setAttribute("data-fxg", a); c.style.setProperty("--fxg", GC[a]) } }) }

  /* ---------- связная история в круге: предыдущая реплика / строка письма над текущей ---------- */
  function plain(p) { var c = p.cloneNode(true); Array.prototype.forEach.call(c.querySelectorAll(".n,.fx-prev,.mh,.who,.fx-eye,.au,button"), function (x) { x.remove() });
    var ml = p.classList.contains("fx-mail"), fix = "";
    Array.prototype.forEach.call(c.querySelectorAll(".gap"), function (g, k) { var v = ((p.querySelectorAll(".gap")[k] || {}).textContent || "").trim();
      if (ml && g.classList.contains("l")) { if (v) fix = v; g.remove(); return } g.replaceWith(v ? "\u0001" + v + "\u0002" : "…") });
    if (fix) return "\u0001" + fix + "\u0002";
    return (c.textContent || "").replace(/\s+/g, " ").trim() }
  function esc(x) { return x.replace(/[&<>]/g, function (m) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;" }[m] }) }
  function prevAll() { Array.prototype.forEach.call(document.querySelectorAll(".it"), function (it) {
      var ps = Array.prototype.filter.call(it.children, function (x) { return x.matches && x.matches("p.fx-msg,p.fx-mail") });
      ps.forEach(function (p, k) { var g = p.querySelector(":scope > .fx-prev"); if (!k) { if (g) g.remove(); return }
        var pr = ps[k - 1], hid = !pr.offsetParent || getComputedStyle(pr).display === "none";
        if (!hid) { if (g) g.remove(); return }
        var who = pr.querySelector(".who"), txt = esc(plain(pr)).replace(/\u0001/g, "<i>").replace(/\u0002/g, "</i>");
        var html = (who ? "<b>" + esc(who.textContent) + "</b>" : "↑ ") + txt;
        if (!g) { g = document.createElement("span"); g.className = "fx-prev"; var n = p.querySelector(":scope > .n"); p.insertBefore(g, n ? n.nextSibling : p.firstChild) }
        if (g.innerHTML !== html) g.innerHTML = html }) }) }
  var pvT = 0; function prevSoon() { clearTimeout(pvT); pvT = setTimeout(prevAll, 120) }
  ["click", "keyup", "input", "ia:change", "gm:recv"].forEach(function (ev) { document.addEventListener(ev, prevSoon, true) });
  setInterval(function () { if (!document.hidden && document.querySelector(".fx-msg,.fx-mail")) prevAll() }, 900);
  /* ---------- клики ---------- */
  document.addEventListener("click", function (e) {
    var t = e.target; if (!t.closest) return;
    var eye = t.closest(".fx-eye"); if (eye) { e.preventDefault(); e.stopPropagation(); var p = itemOf(eye), k = keyOf(p.querySelector(".fx-f") || eye); if (!k) return;
      var hidden = !!p.querySelector(".fx-f.fx-h"); FS["e" + k] = hidden ? 1 : 2; save(); paintItem(p); var o = {}; o["e" + k] = FS["e" + k]; send(o); return }
    var f = t.closest(".fx-f.fx-h"); if (f) { e.preventDefault(); f.classList.add("fx-peek"); setTimeout(function () { f.classList.remove("fx-peek") }, 1500); return }
    var w = t.closest(".fx-3d"); if (w) { var k2 = keyOf(w); if (!k2) return; FS["f" + k2] = w.classList.contains("fx-flip") ? 0 : 1; save(); cardPaint(w); var o2 = {}; o2["f" + k2] = FS["f" + k2]; send(o2) }
  }, true);
  document.addEventListener("input", function (e) { if (e.target.closest && e.target.closest(".fx-k[data-k]")) kAll(); var w = e.target.closest && e.target.closest("p"); if (w && w.querySelector(".fx-3d")) { var k = keyOf(w.querySelector(".fx-3d")); delete FS["f" + k]; save(); cardPaint(w.querySelector(".fx-3d")) } });
  /* ---------- вместе (mn.js) ---------- */
  document.addEventListener("gm:recv", function (e) { var m = e.detail || {}; if (!m.fx || typeof m.fx !== "object") return;
    Object.keys(m.fx).forEach(function (k) { if (/^[efb][\d.]+:\d+$/.test(k) && (m.fx[k] === null || typeof m.fx[k] === "number")) { if (m.fx[k] === null) delete FS[k]; else FS[k] = m.fx[k] } });
    if (m.fx.all) { } save(); paintAll(); cardsAll(); brAll() });
  document.addEventListener("gm:link", function () { var o = {}; Object.keys(FS).forEach(function (k) { o[k] = FS[k] }); if (Object.keys(o).length) send(o) });
  /* ---------- запуск и слежение (круг сайта, слой interact.py) ---------- */
  var busy = false; function all() { if (busy) return; busy = true; try { paintAll(); cardsAll(); sayAll(); brAll(); kAll(); gAll() } finally { busy = false } }
  var tm; try { new MutationObserver(function () { clearTimeout(tm); tm = setTimeout(all, 120) }).observe(document.body, { childList: true, subtree: true, characterData: true }) } catch (e) { }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", all); else all();
  document.addEventListener("ia:ready", all);
  (function lx(n) { if (window.siteLX && window.siteLX.ready && window.siteLX.ready()) return cardsAll(); if (n < 60) setTimeout(function () { lx(n + 1) }, 500) })(0);      // ключ загрузился — род на карточках
})();'''

BLOCK = "<!--fx-layer--><style>" + CSS + "</style><script>" + JS + "</script><!--/fx-layer-->"


def inject(path):
    t = open(path, encoding="utf-8").read()
    t = re.sub(r"<!--fx-layer-->.*?<!--/fx-layer-->", "", t, flags=re.S)
    t = re.sub(r'\s*<span class="hint">\((?:урок|lesson|Lektion)\s*\d+\)</span>', "", t)      # «(урок 7)» у слова прошлого урока — цифр в тексте нет (22.12)
    t = re.sub(r'(<span class="fx-k"[^>]*?) data-w="[^"]*"', r"\1", t)                          # маршрут «1.3 · 1.9 · 2.1» больше не показывается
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
        if 'data-b="' in b: k.append(f"ветки ({b.count('data-b=')})")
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
