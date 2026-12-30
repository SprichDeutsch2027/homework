/* 📋 Таблицы-подсказки на среднем ободке круга (15.12, по просьбе преподавателя).
   Средний ободок (ring.js SDR.orb: ti…to) — между ободком урока (инструменты, навигация) и внешним ободком с разделами сайта.
   На нём маленькие значки (меньше навигационных): слева — таблицы A1, справа — A2; изучаемый язык страницы — немецкий или английский.
   Нажатие — небольшая табличка ВНЕ круга (рядом со значком, наружу; на бумагу круга не заходит, пока есть место); ✕ / Esc / щелчок мимо — закрыть.
   Данные — words/data/tips/<de|en>.json (tools/tips_build.py). Раскладывает site.js orbLay → window.sdTips.lay(g), g = {cx, cy, R, band, top}. */
(function () {
  "use strict";
  if (window.sdTips) return;
  const me = document.currentScript, BASE = me && me.src ? me.src.replace(/tips\.js(\?.*)?$/, "") : "/homework/";
  const D = 57.2958, RM = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  const lang = () => { try { const l = window.siteLang && window.siteLang(); if (l === "uk" || l === "ru") return l } catch (e) { } return document.documentElement.lang === "ru" ? "ru" : "uk" };
  const tl = () => { try { const t = window.sdTipsTL && window.sdTipsTL(); if (t === "de" || t === "en") return t } catch (e) { } return "de" };
  const TX = { uk: { more: "Детальніше в Граматиці", close: "Закрити", title: "Таблиці-підказки" }, ru: { more: "Подробнее в Грамматике", close: "Закрыть", title: "Таблицы-подсказки" } };
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const loc = s => esc(String(s)).replace(/\{([^{}]*)\|\|([^{}]*)\}/g, (_, ru, uk) => "<i>" + (lang() === "ru" ? ru : uk) + "</i>").replace(/\*([^*]+)\*/g, "<b>$1</b>")          // <i> — родной язык (в ячейках светлее), <b> — главное
    .replace(/(^|[\s(>,])-(?=[^\s<])/g, "$1-\u2060").replace(/ · /g, "\u00a0· ").replace(/\n/g, "<br>");
  const LV = { A1: "#0E9F78", A2: "#0B8FD0", B1: "#7B55C7", B2: "#C24E83", C1: "#B5651D" };
  /* 22.12: показ по уровню урока — A1–A2 видны всегда (их открывают и на Starter), таблицы B1 и выше — на уроках этого уровня и выше,
     на страницах без уровня (Архив, тренажёр) — все; таблица выше уровня, которая зажглась на ошибке, показывается, пока горит или красная */
  const RK = { Starter: 1, A1: 1, A2: 2, B1: 3, B2: 4, C1: 5 };
  const pageRk = () => { const m = location.pathname.match(/_(Starter|A1|A2|B1|B2|C1)(?=[_\/.]|$)/); return m ? RK[m[1]] : 9 };
  const shown = x => (RK[x.lv] || 1) <= Math.max(2, pageRk()) || ERR.has(x.id) || RED.has(x.id);
  let shownKey = "";
  const DATA = {};
  function data(t) { return DATA[t] || (DATA[t] = fetch(BASE + "words/data/tips/" + t + ".json?v=2").then(r => r.ok ? r.json() : []).catch(() => [])) }

  const st = document.createElement("style"); st.id = "sd-tp-css";
  st.textContent = `.sd-tp{position:fixed;left:0;top:0;width:0;height:0;z-index:870}
html:not(.sd-orb):not(.sd-std) .sd-tp,html:not(.sd-orb):not(.sd-std) .sd-tp-pop{display:none!important}
.sd-tp-b{position:fixed;transform:translate(-50%,-50%);width:28px;height:28px;padding:0;border-radius:50%;display:grid;place-items:center;cursor:pointer;
 background:radial-gradient(circle at 50% 32%,#FFFFFF,#E6ECF3);border:1px solid rgba(120,142,170,.55);box-shadow:0 1px 0 #fff inset,0 3px 7px -3px rgba(20,35,60,.45);
 font:700 9.5px/1 "Onest",system-ui,sans-serif;color:#2C4566;letter-spacing:-.02em;transition:transform .15s,box-shadow .15s,background .15s;white-space:nowrap;overflow:hidden}
.sd-tp-b::after{content:"";position:absolute;right:1px;top:1px;width:6px;height:6px;border-radius:50%;background:var(--lv);box-shadow:0 0 0 1.5px #fff}
.sd-tp-b:hover,.sd-tp-b:focus-visible{transform:translate(-50%,-50%) scale(1.18);box-shadow:0 1px 0 #fff inset,0 0 0 3px rgba(150,180,215,.38),0 5px 12px -4px rgba(20,35,60,.5);outline:none;z-index:2}
.sd-tp-b.on{background:radial-gradient(circle at 50% 32%,#5577A3,#2F4766);color:#fff;border-color:#2C4566}
.sd-tp-b.in{animation:sdTpIn .4s cubic-bezier(.2,.9,.3,1.2) both;animation-delay:var(--d,0s)}
.sd-tp-b.k1{background:radial-gradient(circle at 50% 32%,#FFFFFF,#FFF1D2);border-color:rgba(214,160,60,.75);box-shadow:0 1px 0 #fff inset,0 0 0 2px rgba(255,205,110,.45),0 0 12px 1px rgba(255,190,80,.38)}
.sd-tp-b.k2{background:radial-gradient(circle at 50% 32%,#FFF8E6,#FFCF6E);border-color:#C98A1E;color:#5A3A00;box-shadow:0 1px 0 #fff inset,0 0 0 3px rgba(255,180,50,.55),0 0 18px 4px rgba(255,170,40,.55);animation:sdTpHot 1.1s ease-in-out 3}
.sd-tp-b.k2.on{color:#fff}
@keyframes sdTpHot{50%{transform:translate(-50%,-50%) scale(1.22);box-shadow:0 1px 0 #fff inset,0 0 0 6px rgba(255,180,50,.35),0 0 26px 8px rgba(255,170,40,.6)}}
/* 17.12: табличка зажглась при ошибке — горит ровно (k2), ошибка повторилась — пульсирует (k2p), упражнение кончилось — красная напоминалка (k3), пока её не откроют */
.sd-tp-b.k2.k2s{animation:none}
.sd-tp-b.k2.k2p{animation:sdTpHot .9s ease-in-out 4}
.sd-tp-b.k3{background:radial-gradient(circle at 50% 32%,#FFF1F1,#FF8A8A);border-color:#C62E3B;color:#5E0A12;box-shadow:0 1px 0 #fff inset,0 0 0 3px rgba(230,60,70,.5),0 0 18px 4px rgba(230,50,60,.55);animation:sdTpRed 1.2s ease-in-out 2}
.sd-tp-b.k3.on{color:#fff}
@keyframes sdTpRed{50%{transform:translate(-50%,-50%) scale(1.2);box-shadow:0 1px 0 #fff inset,0 0 0 6px rgba(230,60,70,.3),0 0 26px 8px rgba(230,50,60,.6)}}
.sd-tp-pop td.hl{background:#FFF1CC!important;box-shadow:inset 0 0 0 1.5px #E3A33A;border-radius:6px}
@keyframes sdTpIn{from{opacity:0;transform:translate(-50%,-50%) scale(.5)}}
.sd-tp-tip{position:fixed;z-index:965;pointer-events:none;transform:translate(-50%,-140%);padding:4px 10px;border-radius:999px;background:rgba(255,255,255,.97);border:1px solid #D5DEE9;
 color:#22344C;font:600 12.5px/1.2 "Onest",system-ui,sans-serif;white-space:nowrap;box-shadow:0 6px 16px -8px rgba(20,40,70,.5)}
.sd-tp-pop{position:fixed;z-index:960;max-width:min(640px,calc(100vw - 20px));max-height:calc(100vh - 24px);overflow:auto;box-sizing:border-box;padding:12px 14px 12px;border-radius:16px;
 background:linear-gradient(#FFFFFF,#F6F9FC);border:1px solid #CFD9E6;box-shadow:0 18px 40px -14px rgba(20,40,70,.45),0 1px 0 #fff inset;color:#1C2A40;font:14px/1.35 "Onest",system-ui,sans-serif}
.sd-tp-pop.in{animation:sdTpPop .22s ease-out}
@keyframes sdTpPop{from{opacity:0;transform:scale(.96)}}
.sd-tp-pop h4{margin:0 26px 2px 0;font:650 15px/1.25 "Unbounded","Onest",system-ui,sans-serif;color:#22344C}
.sd-tp-pop .sd-tp-sub{margin:0 26px 8px 0;font-size:12.5px;color:#5B6B82}
.sd-tp-pop .sd-tp-lv{display:inline-block;margin-right:6px;padding:1px 7px;border-radius:999px;color:#fff;font:700 10.5px/1.5 "Onest",system-ui,sans-serif;vertical-align:1px}
.sd-tp-pop table{border-collapse:separate;border-spacing:0;width:100%;font-size:13.5px}
.sd-tp-pop th,.sd-tp-pop td{padding:4px 8px;text-align:left;vertical-align:top;border-bottom:1px solid #E5EBF2}
.sd-tp-pop th,.sd-tp-pop td{font-family:"Onest",system-ui,sans-serif!important;letter-spacing:0!important;text-transform:none!important}
.sd-tp-pop th{font-size:11.5px;font-weight:700;color:#5B6B82;background:#EEF3F8}
.sd-tp-pop th:first-child{border-radius:8px 0 0 0}.sd-tp-pop th:last-child{border-radius:0 8px 0 0}
.sd-tp-pop td:first-child{font-weight:650;color:#2C4566;white-space:nowrap}
.sd-tp-pop tr:last-child td{border-bottom:0}
.sd-tp-pop tbody tr:nth-child(even) td{background:rgba(238,243,248,.55)}
/* 29.12: краткая шпаргалка — только формы и схемы (tools/tips_short.txt): крупнее, *главное* золотом */
.sd-tp-pop{width:max-content;padding:14px 16px 13px;border:1px solid #D9C08A;border-radius:18px;background:linear-gradient(#FFFFFF,#FBFAF7);box-shadow:0 18px 40px -14px rgba(16,28,52,.5),0 0 0 3px rgba(255,255,255,.85)}
.sd-tp-pop table{font-size:15px;width:auto;min-width:100%}
.sd-tp-pop th,.sd-tp-pop td{padding:5px 9px 5px 7px;border-bottom:1px solid #ECE7DB;line-height:1.3}
.sd-tp-pop th{font-size:12.5px;color:#fff;background:#24406B}
.sd-tp-pop tbody tr:nth-child(even) td{background:rgba(244,240,230,.6)}
.sd-tp-pop td:first-child{color:#24406B}
.sd-tp-pop i{font-style:normal}.sd-tp-pop td:not(:first-child) i{color:#6B7A90;font-size:.93em}
.sd-tp-pop td b,.sd-tp-pop i b{white-space:nowrap;font-weight:750;color:#A3620A}
html[data-ring] .sd-tp-b{border-color:#D8BC82;box-shadow:0 0 0 1px rgba(8,16,34,.35),0 3px 7px -3px rgba(8,16,34,.6)}
.sd-tp-pop .sd-tp-x{position:absolute;right:8px;top:8px;width:26px;height:26px;border-radius:50%;border:1px solid #D5DEE9;background:#fff;color:#3D5068;cursor:pointer;font:16px/1 system-ui;display:grid;place-items:center;padding:0}
.sd-tp-pop .sd-tp-x:hover{background:#EEF3F8}
.sd-tp-pop .sd-tp-more{display:inline-block;margin-top:9px;font-size:12.5px;font-weight:600;color:#2C5B95;text-decoration:none}
.sd-tp-pop .sd-tp-more:hover{text-decoration:underline}
@media print{.sd-tp,.sd-tp-pop,.sd-tp-tip{display:none!important}}
@media (prefers-reduced-motion:reduce){.sd-tp-b.in,.sd-tp-pop.in,.sd-tp-b.k2,.sd-tp-b.k3{animation:none}}`;
  (document.head || document.documentElement).appendChild(st);

  const box = document.createElement("div"); box.className = "sd-tp"; box.setAttribute("role", "toolbar");
  /* ▭ 24.12: стандартный вид — значки таблиц стоят в боковых колонках (std.js): A1 — в левой (box), A2 и выше — в правой (box2) */
  const box2 = box.cloneNode(false), BX = [box, box2], onBox = (ev, fn) => BX.forEach(b => b.addEventListener(ev, fn));
  let pop = null, tip = null, G = null, items = [], key = "", openId = "";
  function mount() {
    if (G && G.std) { if (box.parentNode !== G.std.l) G.std.l.appendChild(box); if (box2.parentNode !== G.std.r) G.std.r.appendChild(box2); return }
    if (box.parentNode !== document.body) document.body.appendChild(box); if (box2.parentNode) { box.append(...box2.children); box2.remove() } }
  function placeStd() { const vis = items.filter(shown); shownKey = vis.map(x => x.id).join();
    items.forEach(x => { const l = x.lv === "A1", b = x.btn, to = l ? box : box2; if (b.parentNode !== to) to.appendChild(b); b.hidden = !shown(x); b.style.left = b.style.top = ""; b.dataset.sd = l ? "l" : "r" }) }

  /* раскладка: A1 — слева, A2 — справа, вокруг экватора; только видимая часть ободка (верх и низ среднего ободка могут уходить за экран, окна видео сверху) */
  function place(g) {
    if (g.std) return placeStd();
    const o = window.SDR.orb(g.R, g.band), r = o.tm, H = innerHeight, W = innerWidth, top = Math.max(16, (g.top || 0) + 18);
    const vis = items.filter(shown); shownKey = vis.map(x => x.id).join(); items.forEach(x => { if (!shown(x)) x.btn.hidden = true });
    const yOk = y => y > top && y < H - 16, side = { l: vis.filter(x => x.lv === "A1"), r: vis.filter(x => x.lv !== "A1") };
    const tmin = Math.acos(Math.max(-1, Math.min(1, (g.cy - top) / r))) * D, tmax = 180 - Math.acos(Math.max(-1, Math.min(1, (H - 16 - g.cy) / r))) * D;
    const want = 33 / r * D, minS = 29 / r * D;
    ["l", "r"].forEach(sd => { const L = side[sd], n = L.length; if (!n) return;
      const span = tmax - tmin, step = n > 1 ? Math.max(minS, Math.min(want, span / (n - 1))) : 0, mid = (tmin + tmax) / 2;
      L.forEach((x, i) => { const deg = mid + (i - (n - 1) / 2) * step, a = (sd === "l" ? -deg : deg) / D, X = g.cx + Math.sin(a) * r, Y = g.cy - Math.cos(a) * r;
        const b = x.btn; b.style.left = Math.round(X) + "px"; b.style.top = Math.round(Y) + "px"; b.hidden = !(yOk(Y) && X > 14 && X < W - 14); b.dataset.sd = sd }) });
  }
  /* 15.12: Sprich-Kern подсвечивает таблицы — k1 «пригодится в этом упражнении» (слегка), k2 «подскажет при этой ошибке» (зажигается);
     words — слова ответа: в открытой табличке их клетки отмечены. kernhint.js → window.sdTips.hint(level, ids, words) */
  const HINT = { 1: new Set(), 2: new Set(), w: [] };
  /* 17.12 (просьба преподавателя): табличка загорается, когда есть ошибка (до ошибки ничего не подсвечено — k1 больше не рисуется);
     ошибка той же темы повторилась — пульсирует; верный ответ — горит ровно; конец упражнения (переход к другому) — все таблички, где были ошибки,
     становятся красными — напоминалка, что на них надо посмотреть; красная гаснет, когда табличку открыли или через одно упражнение без её ошибок.
     ERR — таблички ошибок этого упражнения {n — сколько раз, at}; RED — красные напоминалки {id → номер упражнения}. */
  const ERR = new Map(), RED = new Map(); let EXN = "", exK = 0;
  function hintPaint(rep) { items.forEach(x => { const b = x.btn, e = ERR.get(x.id), hot = !!e, red = RED.has(x.id) && !hot, was = b.classList.contains("k2"), rw = b.classList.contains("k3");
    b.classList.remove("k1");
    if (hot && (!was || (rep && rep.has(x.id))) && !RM) { b.classList.remove("k2", "k2p", "k2s"); void b.offsetWidth }
    b.classList.toggle("k2", hot); b.classList.toggle("k2p", hot && e.n > 1 && !e.calm); b.classList.toggle("k2s", hot && (e.n === 1 || e.calm));
    if (red && !rw && !RM) { void b.offsetWidth } b.classList.toggle("k3", red) });
    if (G && items.filter(shown).map(x => x.id).join() !== shownKey) place(G) }
  function hint(level, ids, words) {
    const L = level === 2 || level === "hot" ? 2 : 1; HINT[L] = new Set(ids || []);
    if (L !== 2) return;
    HINT.w = (words || []).map(w => String(w).toLowerCase()).filter(Boolean);
    const now = Date.now(), rep = new Set();
    if (!ids || !ids.length) { ERR.forEach(e => { e.calm = true }); hintPaint(); return }       // верный ответ — не пульсирует, но горит
    ids.forEach(id => { const e = ERR.get(id); if (!e) { ERR.set(id, { n: 1, at: now }); return }
      if (now - e.at > 1800) { e.n++; rep.add(id) } e.at = now; e.calm = false });              // один и тот же ответ (быстрый разбор + уточнение) — одна ошибка
    hintPaint(rep);
  }
  function exStart(num) {                                  // play.js: другое упражнение — ошибки прошлого становятся красными напоминалками
    num = String(num || ""); if (num === EXN) return; exK++;
    RED.forEach((k, id) => { if (exK - k > 1) RED.delete(id) });
    ERR.forEach((e, id) => RED.set(id, exK)); ERR.clear(); EXN = num; HINT[2] = new Set(); hintPaint();
  }
  function build(list) {
    box.innerHTML = ""; items = list.map((x, i) => { const b = document.createElement("button"); b.type = "button"; b.className = "sd-tp-b" + (RM ? "" : " in"); b.textContent = x.ic;
      const nm = lang() === "ru" ? x.ru : x.uk; b.setAttribute("aria-label", nm + " · " + x.lv); b.style.setProperty("--lv", LV[x.lv] || "#7A93B5"); b.style.setProperty("--d", (i * .012).toFixed(3) + "s");
      b.dataset.id = x.id; box.appendChild(b); return Object.assign({}, x, { btn: b }) });
    hintPaint();
  }
  async function lay(g) {
    G = g || null; if (!g || (!g.std && (!window.SDR || !window.SDR.orb))) { popClose(); BX.forEach(b => { b.hidden = true }); return }
    const t = tl(), k = t + "|" + lang(); mount(); BX.forEach(b => { b.hidden = false });
    if (k !== key) { key = k; popClose(); const list = await data(t); if (key !== k) return; build(list) }
    if (G) place(G); if (pop && openId) popPlace();
  }

  /* подпись при наведении */
  onBox("pointerover", e => { const b = e.target.closest(".sd-tp-b"); if (!b || b.classList.contains("on")) return; const x = items.find(y => y.btn === b); if (!x) return;
    if (!tip) { tip = document.createElement("div"); tip.className = "sd-tp-tip"; document.body.appendChild(tip) }
    tip.textContent = (lang() === "ru" ? x.ru : x.uk); const r = b.getBoundingClientRect(); tip.style.left = (r.left + r.width / 2) + "px"; tip.style.top = r.top + "px"; tip.hidden = false });
  onBox("pointerout", e => { if (tip && e.target.closest(".sd-tp-b")) tip.hidden = true });

  /* 17.12: какую таблицу открыли на уроке (ev "tipopen") — в журнал урока на Mac (только у преподавателя в видеоуроке) */
  const kbox = o => { try { const b = window.parent !== window && window.parent.sdBox; if (b && b.on && b.on()) b.ev(Object.assign({ t: Date.now(), page: location.pathname.split("/").slice(-2).join("/") }, o)) } catch (e) { } };
  /* 30.12: таблица — панель поверх упражнения, сама уходит через 10 с (site.js sdDrawer) */
  function popClose() { if (pop) { if (window.sdDrawer) window.sdDrawer.ghost(pop); pop.remove(); pop = null } openId = ""; items.forEach(x => x.btn.classList.remove("on")) }
  function popOpen(x) {
    popClose(); if (tip) tip.hidden = true; openId = x.id; x.btn.classList.add("on"); kbox({ ev: "tipopen", id: x.id, lv: x.lv || "", lit: x.btn.classList.contains("k3") ? 3 : x.btn.classList.contains("k2") ? 2 : x.btn.classList.contains("k1") ? 1 : 0 });
    if (RED.delete(x.id)) hintPaint();                     // 17.12: посмотрели — красная напоминалка гаснет
    const L = lang(), T = TX[L], head = x.h ? `<thead><tr>${x.h.map(c => `<th>${loc(c)}</th>`).join("")}</tr></thead>` : "";
    const cols = Math.max(...x.rows.map(r => r.length), x.h ? x.h.length : 0);
    const body = x.rows.map(r => { const cells = r.slice(); const filled = cells.filter(c => c !== "").length;
      if (filled && cells[1] !== "" && cells.length > 2 && cells.slice(2).every(c => c === "")) return `<tr><td>${loc(cells[0])}</td><td colspan="${cols - 1}">${loc(cells[1])}</td></tr>`;      // строка-пояснение на всю ширину
      while (cells.length < cols) cells.push(""); return `<tr>${cells.map(c => `<td>${loc(c)}</td>`).join("")}</tr>` }).join("");
    pop = document.createElement("div"); pop.className = "sd-tp-pop" + (RM ? "" : " in"); pop.setAttribute("role", "dialog"); pop.setAttribute("aria-label", L === "ru" ? x.ru : x.uk);
    pop.innerHTML = `<button type="button" class="sd-tp-x" aria-label="${esc(T.close)}" title="${esc(T.close)}">✕</button>
      <h4><span class="sd-tp-lv" style="background:${LV[x.lv] || "#7A93B5"}">${esc(x.lv)}</span>${esc(L === "ru" ? x.ru : x.uk)}</h4><p class="sd-tp-sub" lang="${tl()}">${esc(x.t)}</p>
      <table lang="${tl()}">${head}<tbody>${body}</tbody></table>` +
      (x.g ? `<a class="sd-tp-more" href="${esc(BASE + "words/#/gram/" + x.g)}" target="_blank" rel="noopener">💡 ${esc(T.more)} →</a>` : "");
    if (HINT[2].has(x.id) && HINT.w.length) { const W = new Set(HINT.w), tok = t => String(t || "").toLowerCase().split(/[^a-zäöüß'’-]+/).filter(Boolean);
      pop.querySelectorAll("tbody td").forEach(td => { if (tok(td.textContent).some(w => W.has(w))) td.classList.add("hl") }) }
    document.body.appendChild(pop); if (window.ResizeObserver) { const e = pop, ro = new ResizeObserver(() => { if (pop !== e) return ro.disconnect(); popPlace() }); ro.observe(e) }      // шрифт догрузился — таблица стала другой высоты
    pop.querySelector(".sd-tp-x").addEventListener("click", popClose); if (window.sdDrawer && G && G.std) window.sdDrawer.skin(pop, x.btn.dataset.sd === "l" ? "l" : "r"); popPlace(); if (window.sdDrawer && G && G.std) window.sdDrawer.open(pop, x.btn.dataset.sd === "l" ? "l" : "r", popClose);
  }
  /* табличка — вне круга: к краю экрана со стороны значка; бумагу круга (радиус R) не задевает, пока места хватает */
  function popPlace() {
    const x = items.find(y => y.id === openId); if (!pop || !x || !G) return;
    if (G.std) {                       // стандартный вид: поверх своей колонки, на лист упражнения заходит, только если таблице не хватает ширины
      /* 30.12: рядом с полосой, под окнами видео; ложится поверх упражнения, ничего не сдвигает */
      const L_ = x.btn.dataset.sd === "l", rw = (window.sdRailGeo || {}).w || 0, WW = document.documentElement.clientWidth, W = WW - 2 * rw, y0 = ((window.sdRing || {}).flat ? window.sdRing.yc || 0 : 0) + 8; pop.style.maxWidth = Math.max(300, Math.min(560, Math.round(W * .52))) + "px"; pop.style.maxHeight = Math.max(170, innerHeight - y0 - 8) + "px";
      const b0 = x.btn.getBoundingClientRect(), h0 = pop.offsetHeight; pop.style.left = L_ ? rw + 8 + "px" : "auto"; pop.style.right = L_ ? "auto" : rw + 8 + "px"; pop.style.top = Math.round(Math.max(y0, Math.min(innerHeight - h0 - 8, b0.top + 14 - h0 / 2))) + "px"; return }
    const b = x.btn.getBoundingClientRect(), W = innerWidth, H = innerHeight, bx = b.left + b.width / 2, by = b.top + b.height / 2, left = x.btn.dataset.sd === "l";
    const paper = (y0, y1) => { const far = Math.min(Math.abs(y0 - G.cy), Math.abs(y1 - G.cy)), k = y0 < G.cy && y1 > G.cy ? 0 : far; return k >= G.R ? 0 : Math.sqrt(G.R * G.R - k * k) };
    /* ширина — сколько есть снаружи бумаги (не уже 370 px, иначе строки шпаргалки рвутся; таблица переносит строки) */
    pop.style.maxWidth = ""; let w = pop.offsetWidth, h = pop.offsetHeight, y = Math.max(12, Math.min(H - h - 12, by - h / 2));
    for (let it = 0; it < 2; it++) { const half0 = paper(y, y + h) + 6, room = left ? G.cx - half0 - 10 : W - 10 - (G.cx + half0);
      if (room < w) { pop.style.maxWidth = Math.max(370, Math.floor(room)) + "px"; w = pop.offsetWidth; h = pop.offsetHeight; y = Math.max(12, Math.min(H - h - 12, by - h / 2)) } }
    if (pop.scrollWidth > pop.clientWidth + 2) { pop.style.maxWidth = pop.scrollWidth + 20 + "px"; w = pop.offsetWidth; h = pop.offsetHeight; y = Math.max(12, Math.min(H - h - 12, by - h / 2)) }      // широкая таблица — читаемость важнее: пусть заходит на круг
    let X = left ? bx - 22 - w : bx + 22;
    const half = paper(y, y + h) + 6;          // половина ширины бумаги на высоте таблички
    if (left) { if (X < 10) X = 10; if (X + w > G.cx - half && 10 + w <= G.cx - half) X = G.cx - half - w } else { if (X + w > W - 10) X = W - 10 - w; if (X < G.cx + half && G.cx + half + w <= W - 10) X = G.cx + half }
    X = Math.max(10, Math.min(W - 10 - w, X)); pop.style.left = Math.round(X) + "px"; pop.style.top = Math.round(y) + "px";
  }
  onBox("click", e => { const b = e.target.closest(".sd-tp-b"); if (!b) return; const x = items.find(y => y.btn === b); if (!x) return;
    if (openId === x.id) popClose(); else popOpen(x) });
  document.addEventListener("pointerdown", e => { if (pop && !pop.contains(e.target) && !BX.some(b => b.contains(e.target))) popClose() }, true);
  document.addEventListener("keydown", e => { if (e.key === "Escape" && pop) popClose() });
  addEventListener("resize", () => { if (pop) popPlace() });

  window.sdTips = { lay, close: popClose, hint, exStart, st: () => ({ err: [...ERR].map(([id, e]) => [id, e.n]), red: [...RED.keys()] }), list: () => items.map(x => ({ id: x.id, g: x.g, lv: x.lv, hidden: x.btn.hidden })), data: t => data(t || tl()) };
  if (window.sdOrbGeo || window.sdStdGeo) lay(window.sdOrbGeo || window.sdStdGeo);
})();
