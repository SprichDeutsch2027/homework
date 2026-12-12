/* 🎮 Игровой режим частей урока (пилот 12.12, HANDOFF §71).
   Вместо листа — одно упражнение на экране: карточка въезжает, после «✓ Готово» улетает, появляется следующая.
   🧭 Компас внизу — кольцо прогресса части; по нажатию — круговое меню упражнений (полупрозрачное).
   Механики поверх слоя interact.py (его состояние, синхронизация в Sprich Meet и 📌 пометки не трогаются):
   коллаж — карточки-перевёртыши (перевод на родной язык + пример, без озвучки); пары — нитки; 2.6 — пазлы;
   1.3 — реплики пузырями; 1.5 — слова-магниты летят в пропуск; памятка собирается по строкам; выбор — карточки;
   2.2 — свайп; 2.4 — слово падает в щель; 2.5 — объёмные кирпичики; 2.7 и 3.1 — мессенджер; 3.4 — камера по картинке;
   3.6, 3.7, 3.9 — запись голоса; 3.10 — термометр; 3.11 — весы.
   Включение: ?play=1 (запоминается, sd_gm), выключение — «📄 Лист» в меню или ?play=0. Печать — всегда листом.
   Правило: на детей .page классы с префиксами lk-/sd-/lx-/dc-/smn НЕ ставим (mn.js их пропускает при привязке пометок),
   свои вставленные элементы — только с префиксом sd-gm-; новых p/li/tr внутрь упражнений не добавляем. */
(function () {
  "use strict";
  if (window.__gm) return;
  const page = document.querySelector(".page");
  if (!page || !page.querySelector(":scope>.chap") || !page.querySelector(":scope>.ex")) return;
  window.__gm = { v: 1 };
  const RM = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  const lang = () => { try { if (window.siteLang) { const l = window.siteLang(); if (l === "uk" || l === "ru") return l } } catch (e) { }
    return document.documentElement.lang === "uk" ? "uk" : "ru" };
  const TT = {
    ru: { more: "Дальше", part: "Часть", menu: "Упражнения части", done: "Готово", did: "Сделано — дальше", skip: "Пропустить", back: "Назад", sheet: "📄 Лист", game: "🎮 Режим игры",
      of: (d, n) => `${d} из ${n}`, left: n => `ещё ${n}`, fin: "Часть пройдена!", finSome: (d, n) => `Сделано ${d} из ${n} упражнений`, toSkipped: n => `Вернуться к пропущенным (${n})`,
      again: "Пройти заново", lessonPage: "Страница урока", flipAll: "Перевернуть все", flipHint: "Нажми на карточку — увидишь перевод и пример.",
      swipe: "Тяни карточку вправо или влево — или нажми кнопку.", deckAgain: "🃏 Карточками ещё раз", rec: "Запиши себя", recStop: "Стоп", noMic: "Нет доступа к микрофону — разреши его в браузере.",
      take: "Запись", goal: "цель: 40–60 секунд", said: "сказано", side: "твоя сторона", pro: "ЗА", con: "ПРОТИВ", say: "Послушать", memo: "📌 Правило урока", close: "Закрыть",
      agree: ["совсем нет", "полностью"], cur: "сейчас здесь", tap: "Выбери упражнение", go: "Перейти" },
    uk: { more: "Далі", part: "Частина", menu: "Вправи частини", done: "Готово", did: "Зроблено — далі", skip: "Пропустити", back: "Назад", sheet: "📄 Аркуш", game: "🎮 Режим гри",
      of: (d, n) => `${d} з ${n}`, left: n => `ще ${n}`, fin: "Частину пройдено!", finSome: (d, n) => `Зроблено ${d} з ${n} вправ`, toSkipped: n => `Повернутися до пропущених (${n})`,
      again: "Пройти знову", lessonPage: "Сторінка уроку", flipAll: "Перевернути всі", flipHint: "Натисни на картку — побачиш переклад і приклад.",
      swipe: "Тягни картку вправо чи вліво — або натисни кнопку.", deckAgain: "🃏 Картками ще раз", rec: "Запиши себе", recStop: "Стоп", noMic: "Немає доступу до мікрофона — дозволь його в браузері.",
      take: "Запис", goal: "мета: 40–60 секунд", said: "сказано", side: "твій бік", pro: "ЗА", con: "ПРОТИ", say: "Послухати", memo: "📌 Правило уроку", close: "Закрити",
      agree: ["зовсім ні", "повністю"], cur: "зараз тут", tap: "Обери вправу", go: "Перейти" } };
  const T = TT[lang()];
  const txt = e => (e ? e.textContent || "" : "").replace(/\s+/g, " ").trim();
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const LSg = k => { try { return localStorage.getItem(k) } catch (e) { return null } };
  const LSs = (k, v) => { try { localStorage.setItem(k, v) } catch (e) { } };

  /* ---------- состояние ---------- */
  const KEY = "gm1:" + location.pathname;
  let S = {}; try { S = JSON.parse(LSg(KEY) || "{}") || {} } catch (e) { S = {} }
  S.done = S.done || {}; S.said = S.said || {};
  const save = () => LSs(KEY, JSON.stringify(S));
  let ON;
  if (/[?&]play=1\b/.test(location.search)) { ON = true; LSs("sd_gm", "1") }
  else if (/[?&]play=0\b/.test(location.search)) { ON = false; LSs("sd_gm", "0") }
  else ON = LSg("sd_gm") === "1" || (LSg("sd_gm") !== "0" && (() => { try { return window.parent !== window && /\/meet\.html$/.test(window.parent.location.pathname) } catch (e) { return false } })());   // 12.12: в видеоуроке — сразу круг

  /* ---------- карточки: упражнения и памятка; заголовки разделов — подписью над карточкой ---------- */
  const G = []; let sec = null, lvl = null, pics = [];
  [...page.children].forEach(el => {
    const c = el.classList;
    if (c.contains("sec")) { sec = el; lvl = null }
    else if (c.contains("lvl")) lvl = el;
    else if (c.contains("pic")) pics.push(el);
    else if (c.contains("rule")) G.push({ kind: "memo", el, els: [el], sec, lvl: null });
    else if (c.contains("ex") && !c.contains("lx-ghost")) { G.push({ kind: "ex", el, els: pics.concat(el), sec, lvl }); pics = [] }
  });
  if (!G.length) return;
  G.forEach((g, i) => {
    g.i = i; g.secT = txt(g.sec); g.lvlT = txt(g.lvl);
    if (g.kind === "memo") { g.num = "📌"; g.emo = "📌"; g.name = g.secT.replace(/^📌\s*/, "") || "Правило"; g.stars = 0; return }
    const h = g.el.querySelector("h2");
    g.num = txt(h && h.querySelector(".num"));
    g.stars = (txt(h && h.querySelector(".stars")).match(/★/g) || []).length;
    const e = h && h.querySelector(":scope>span:not(.stars):not(.num)"); g.emo = txt(e) || "✏️";
    g.name = h ? [...h.childNodes].filter(n => n.nodeType === 3).map(n => n.data).join(" ").replace(/\s+/g, " ").trim() : "";
    g.oral = /^3\./.test(g.num);
  });
  const N = G.length;
  /* игровой режим — только для страниц, где каждое упражнение с номером (части уроков навыков); страницы-тесты с полем имени и «Отправить» (DTZ 3) — листом, 🎤 остаётся */
  const GAME_OK = G.every(g => g.kind === "memo" || /^(П|\d+\.\d+|[A-ZÄÖÜ]{1,2}\d{1,2})$/.test(g.num));
  const partNo = txt(page.querySelector(".chap .bubble")) || "";
  const footT = txt(page.querySelector(".foot span")); const partName = footT.split(" · ").slice(1).join(" · ") || "";
  const nav = page.querySelector(".lnav"), navNext = nav && nav.querySelector("a.next"), navHome = nav && nav.querySelector("a:not(.next)");
  const memoG = G.find(g => g.kind === "memo");
  const PBASE = ((document.currentScript && document.currentScript.src) || "").replace(/play\.js(\?.*)?$/, "") || "/homework/";
  let ROLE = "s", QUIET = 0;
  let cur = Math.min(Math.max(0, +S.cur || 0), N - 1), busy = false;

  /* ---------- стили ---------- */
  const css = document.createElement("style"); css.id = "sd-gm-css"; css.textContent = CSS(); document.head.appendChild(css);

  /* ---------- подпись над карточкой и нижняя панель ---------- */
  const head = document.createElement("div"); head.className = "sd-gm-head";
  const bar = document.createElement("div"); bar.className = "sd-gm-bar"; bar.setAttribute("role", "toolbar");
  bar.innerHTML = `<button type="button" class="sd-gm-cmp" aria-label="${esc(T.menu)}" title="${esc(T.menu)}">${compassSvg()}<b class="sd-gm-cnt"></b></button>
    <button type="button" class="sd-gm-prev" aria-label="${esc(T.back)}" title="${esc(T.back)}">‹</button>
    ${memoG ? `<button type="button" class="sd-gm-memob" title="${esc(T.memo)}" aria-label="${esc(T.memo)}">📌</button>` : ""}
    <button type="button" class="sd-gm-skip">${esc(T.skip)}</button>
    <button type="button" class="sd-gm-ok"><span class="sd-gm-okt">✓ ${esc(T.done)}</span><small class="sd-gm-okn"></small><span class="sd-gm-okm">${esc(T.more)} ›</span></button>`;
  const pill = document.createElement("button"); pill.type = "button"; pill.className = "sd-gm-pill"; pill.textContent = T.game;
  bar.querySelector(".sd-gm-cmp").onclick = () => menuOpen();
  bar.querySelector(".sd-gm-prev").onclick = () => { const g = G[cur]; if (g && g.cks && g.ck > 0) return ckGo(g.ck - 1); if (cur > 0) go(cur - 1, -1) };
  bar.querySelector(".sd-gm-skip").onclick = () => { if (cur < N - 1) go(cur + 1, 1); else endScreen() };
  bar.querySelector(".sd-gm-ok").onclick = () => { const g = G[cur]; if (g && g.cks && g.ck < g.cks.length - 1) return ckGo(g.ck + 1); doneCur() };
  if (memoG) bar.querySelector(".sd-gm-memob").onclick = () => memoPop();
  pill.onclick = () => setMode(true);

  function compassSvg() {
    return `<svg class="sd-gm-ring" viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="28" fill="none" stroke="#F3E3C2" stroke-width="5"/>
      <circle class="sd-gm-arc" cx="32" cy="32" r="28" fill="none" stroke="#3FA35B" stroke-width="5" stroke-linecap="round" stroke-dasharray="0 176" transform="rotate(-90 32 32)"/>
      <g class="sd-gm-rose"><path d="M32 13 L36 32 L32 51 L28 32Z" fill="#E39A2D"/><path d="M32 13 L36 32 L28 32Z" fill="#C2410C"/><path d="M13 32 L32 28 L51 32 L32 36Z" fill="#9DB7D8" opacity=".85"/><circle cx="32" cy="32" r="3.2" fill="#fff" stroke="#7A5200" stroke-width="1.4"/></g></svg>`;
  }

  /* ---------- режим ---------- */
  function setMode(on, remote) {
    ON = !!on; if (!remote) LSs("sd_gm", ON ? "1" : "0");
    document.documentElement.classList.toggle("gm", ON);
    if (ON) { if (pill.parentNode) pill.remove(); document.body.appendChild(bar); render(cur, 0); window.scrollTo(0, 0) }
    else { if (bar.parentNode) bar.remove(); head.remove(); G.forEach(g => g.els.forEach(e => e.classList.remove("gm-show", "gm-card"))); recStopAll(); document.body.appendChild(pill); ringOff() }
    gmPush();
  }

  function render(i) {
    recStopAll();
    G.forEach((g, k) => g.els.forEach(e => { e.classList.toggle("gm-show", k === i); e.classList.toggle("gm-card", k === i && e === g.el) }));
    cur = i; S.cur = i; save();
    const g = G[i];
    head.innerHTML = `<span class="sd-gm-sec">${esc(g.secT || "")}</span>${g.lvlT ? `<span class="sd-gm-lvl">${esc(g.lvlT)}</span>` : ""}` +
      `${S.done[i] ? `<span class="sd-gm-dn">✓</span>` : ""}<span class="sd-gm-pos">${i + 1} / ${N}</span>`;
    page.insertBefore(head, g.els[0]);
    enhance(g);
    g.ck = (S.ck && +S.ck[i]) || 0; g.cks = undefined; if (RG.on) ckApply(g);
    upd(); gmPush(); ringFit(true);
  }
  function scrollToCard() {
    if (RG.on) return;
    const y = head.getBoundingClientRect().top + window.scrollY - 112;
    if (Math.abs(window.scrollY - Math.max(0, y)) > 4) window.scrollTo({ top: Math.max(0, y), behavior: "auto" });
  }
  function go(i, dir) {
    if (i === cur || i < 0 || i >= N || busy) return;
    dir = dir || (i > cur ? 1 : -1);
    const old = G[cur];
    if (RM) { render(i); scrollToCard(); return }
    busy = true; if (RG.on) { spin(dir * 34); document.documentElement.classList.add(dir > 0 ? "gm-sw-l" : "gm-sw-r"); setTimeout(() => document.documentElement.classList.remove("gm-sw-l", "gm-sw-r"), 900) }
    old.els.forEach(e => e.classList.add(dir > 0 ? "gm-out-l" : "gm-out-r"));
    setTimeout(() => {
      old.els.forEach(e => e.classList.remove("gm-out-l", "gm-out-r"));
      render(i); scrollToCard();
      const ne = G[i].els, cl = dir > 0 ? "gm-in-r" : "gm-in-l";
      ne.forEach(e => e.classList.add(cl)); head.classList.add("gm-in-h");
      setTimeout(() => { ne.forEach(e => e.classList.remove(cl)); head.classList.remove("gm-in-h"); busy = false }, 560);
    }, 290);
  }


  /* =================== ⭕ Круг (12.12; v2 — вторая просьба преподавателя в тот же день) ===================
     На компьютере (≥ 960×600, игровой режим) карточка — внутренний круг-бумага, вокруг — внешнее кольцо другого цвета, снаружи — третий фон.
     • Упражнение показывается кусками по 2–3 предложения (абзаца, блока памятки) — «⦁ ⦁ ⦁» внизу круга, «Далі ›» листает куски, на последнем — «✓ Готово».
       Кусок вписывается в круг подбором ширины текста и zoom по «чернилам» (строки, картинки, кнопки). Пока пишут — размер не прыгает.
     • На кольце: сверху — значки упражнений части (бегунок едет к текущему), снизу — ‹ назад, ✓ Готово / Далі, Пропустить, 📌, компас-меню.
     • Снаружи кольца — 🧑‍🏫 доска, ✨ AI (mn.js по window.sdRing.Ro), справа — язычки доски. Шапка сайта — внизу.
     • В видеоуроке сверху посередине — два окна видео (meet.js), круг ниже них: meet.js сообщает высоту полосы (window.sdRingTop, событие «mt:top»).
     • Смена упражнения: внутри карточка уезжает/въезжает, снаружи кольцо поворачивается, бегунок едет по дуге, дошечки прилетают заново. */
  const IN_MEET = (() => { try { return window.parent !== window && /\/meet\.html$/.test(window.parent.location.pathname) } catch (e) { return false } })();
  const BAND = 58;
  const ringEl = document.createElement("div"); ringEl.className = "sd-gm-o"; ringEl.setAttribute("aria-hidden", "true");
  ringEl.innerHTML = `<div class="sd-gm-o1"></div><div class="sd-gm-o2"></div><div class="sd-gm-o3"></div>`;
  const navEl = document.createElement("nav"); navEl.className = "sd-gm-nav"; navEl.setAttribute("aria-label", T.menu);
  const ckEl = document.createElement("div"); ckEl.className = "sd-gm-ck";
  let RG = { on: false }, rgT = 0, rgBusy = false, rgNat = 0, rgPend = false, rot = 0;
  const ringWant = () => ON && innerWidth >= 960 && innerHeight >= 600 && !(window.matchMedia && matchMedia("print").matches);
  const ringTop = () => IN_MEET ? (+window.sdRingTop > 0 ? +window.sdRingTop : 150) : 14;
  let rnS = 7; const rn = () => (rnS = rnS * 16807 % 2147483647) / 2147483647;
  const crLoop = (c, r, a, n) => { let d = ""; const ph = rn() * 6.28, ph2 = rn() * 6.28;
    for (let i = 0; i <= n + 5; i++) { const t = i / n * Math.PI * 2 - Math.PI / 2, rr = r + Math.sin(t * 3 + ph) * a + Math.sin(t * 7 + ph2) * a * .45 + (rn() - .5) * a * .5 + (i > n ? (i - n) * .9 : 0);
      d += (i ? " L" : "M") + (c + Math.cos(t) * rr).toFixed(1) + " " + (c + Math.sin(t) * rr).toFixed(1) } return d };
  const FLT = `<filter id="sd-gm-cr" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="2.4" xChannelSelector="R" yChannelSelector="G" result="d"/><feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="1" seed="8" result="g"/>
      <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -2 0 0 0 1.55" result="ga"/><feComposite in="d" in2="ga" operator="in"/></filter>`;
  function ringArt(R, Ro, Ro2) {        // неподвижное: полупрозрачный внешний круг (для дошечек и пометок), тёплое кольцо, бумага; поворачивается — узор мелком на кольце
    rnS = 7; const D = 2 * Ro2 + 24, c = D / 2, Rm = R + BAND / 2;
    const base = `<svg width="${D}" height="${D}" viewBox="0 0 ${D} ${D}"><defs>${FLT}<radialGradient id="sd-gm-pp" cx="50%" cy="42%" r="60%"><stop offset="0" stop-color="#FFFEFA"/><stop offset="1" stop-color="#FFF8EA"/></radialGradient></defs>
      <path d="M${c - Ro2} ${c}a${Ro2} ${Ro2} 0 1 0 ${2 * Ro2} 0a${Ro2} ${Ro2} 0 1 0 ${-2 * Ro2} 0ZM${c - Ro} ${c}a${Ro} ${Ro} 0 1 1 ${2 * Ro} 0a${Ro} ${Ro} 0 1 1 ${-2 * Ro} 0Z" fill="#FFFFFF" fill-opacity=".38" fill-rule="evenodd"/>
      <g filter="url(#sd-gm-cr)" fill="none"><path d="${crLoop(c, Ro2, 2.4, 150)}" stroke="#FFFFFF" stroke-width="2.6" stroke-dasharray="3 9" stroke-linecap="round" opacity=".95"/></g>
      <circle cx="${c}" cy="${c}" r="${Ro}" fill="#F3E2C0"/><circle cx="${c}" cy="${c}" r="${R + 2}" fill="url(#sd-gm-pp)"/>
      <g filter="url(#sd-gm-cr)" fill="none" stroke-linecap="round"><path d="${crLoop(c, R, 2.2, 110)}" stroke="#E39A2D" stroke-width="3.2" opacity=".85"/>
      <path d="${crLoop(c, Ro, 2, 120)}" stroke="#D9B47A" stroke-width="2.6" opacity=".9"/></g></svg>`;
    const COL = ["#F2994A", "#56B4D3", "#EB6F92", "#7BC67E", "#B48EE0", "#F2C94C"]; let dec = "";
    for (let i = 0; i < 48; i++) { const t0 = i / 48 * 6.2832, t1 = t0 + .055, r = Rm + (i % 2 ? 9 : -9) + (rn() - .5) * 3;
      dec += `<path d="M${(c + Math.cos(t0) * r).toFixed(1)} ${(c + Math.sin(t0) * r).toFixed(1)} A${r.toFixed(1)} ${r.toFixed(1)} 0 0 1 ${(c + Math.cos(t1) * r).toFixed(1)} ${(c + Math.sin(t1) * r).toFixed(1)}" stroke="${COL[i % 6]}" stroke-width="3.4" opacity=".55"/>` }
    for (let i = 0; i < 12; i++) { const t = (i + .5) / 12 * 6.2832; dec += `<circle cx="${(c + Math.cos(t) * Rm).toFixed(1)}" cy="${(c + Math.sin(t) * Rm).toFixed(1)}" r="2.2" fill="#C9A36A" stroke="none" opacity=".7"/>` }
    return [base, `<svg width="${D}" height="${D}" viewBox="0 0 ${D} ${D}"><g filter="url(#sd-gm-cr)" fill="none" stroke-linecap="round">${dec}</g></svg>`, rimSvg(c, Rm)];
  }
  /* ---------- куски упражнения: по 2–3 предложения ---------- */
  function ckUnits(g) {
    const el = g.el, fg = el.querySelector(".sd-gm-fg");
    if (fg) { const U = [...fg.children].filter(x => x.classList.contains("sd-gm-fc")); return U.length > 6 ? U : null }      // коллаж — по 4–6 карточек, крупно
    if (el.querySelector(".match,img.collage,table.loto,.sd-gm-deck") || /^3\.11$/.test(g.num)) return null;
    let box;
    if (g.kind === "memo") box = [el];
    else { const rd = el.querySelector(".reading"); box = rd ? [rd] : [...el.querySelectorAll(".it")].filter(x => !x.closest(".reading")) }
    const U = []; box.forEach(b => [...b.children].forEach(c => { if (!/^(SCRIPT|STYLE|svg)$/i.test(c.tagName) && !c.classList.contains("lk-fr") && !c.classList.contains("lk-stks") && !c.classList.contains("lk-stkrow")) U.push(c) }));
    return U.length >= 4 ? U : null;
  }
  function ckPlan(g, U) {                  // куски: предложения — по 3 (длинные — по 2); абзацы и блоки памятки — по объёму текста; карточки коллажа — поровну по 4–6
    if (U[0] && U[0].classList.contains("sd-gm-fc")) { const k = Math.ceil(U.length / 5), per = Math.ceil(U.length / k), out = [];
      for (let i = 0; i < U.length; i += per) out.push(U.slice(i, i + per)); const fg = U[0].parentElement; fg.classList.toggle("gm-fg2", per <= 4); return out }
    const n = U.map(u => txt(u).length), list = g.kind === "ex" && !g.el.querySelector(".reading"), out = []; let cur_ = [], sum = 0;
    const lim = list ? (n.reduce((a, b) => a + b, 0) / n.length > 110 || U.some(u => u.classList.contains("gm-chat")) ? 2 : 3) : 4, budget = g.kind === "memo" ? 260 : 300;
    U.forEach((u, i) => { const w = g.kind === "memo" && u.tagName === "TABLE" ? Math.max(n[i], 160) : n[i];
      if (cur_.length && (cur_.length >= lim || (!list && sum + w > budget))) { out.push(cur_); cur_ = []; sum = 0 } cur_.push(u); sum += w });
    if (cur_.length) { if (out.length && cur_.length === 1 && list && lim === 3 && out[out.length - 1].length === 3) { /* 3+1 → 2+2 */ const l = out[out.length - 1]; cur_.unshift(l.pop()) } out.push(cur_) }
    return out;
  }
  function ckApply(g, anim) {               // показать кусок g.ck; вне круга — всё
    const all = g.el.querySelectorAll(".gm-ck-off"); all.forEach(x => x.classList.remove("gm-ck-off", "gm-ck-in"));
    g.cks = null; if (!RG.on && !ringWant()) return paintCk(g);
    const U = ckUnits(g); if (!U) return paintCk(g);
    const P = ckPlan(g, U); if (P.length < 2) return paintCk(g);
    g.cks = P; g.ck = Math.max(0, Math.min(P.length - 1, g.ck || 0));
    P.forEach((ch, k) => ch.forEach(u => { u.classList.toggle("gm-ck-off", k !== g.ck); if (k === g.ck && anim) { u.classList.add("gm-ck-in"); u.style.setProperty("--ckd", anim > 0 ? "26px" : "-26px") } }));
    if (anim) setTimeout(() => g.el.querySelectorAll(".gm-ck-in").forEach(x => x.classList.remove("gm-ck-in")), 520);
    paintCk(g);
  }
  function paintCk(g) {
    const P = g && g.cks; ckEl.hidden = !P || !RG.on;
    if (P) ckEl.innerHTML = P.map((_, k) => `<button type="button" class="${k === g.ck ? "on" : ""}" data-k="${k}" aria-label="${k + 1} / ${P.length}"></button>`).join("");
    const ok = bar.querySelector(".sd-gm-ok"); if (ok) ok.classList.toggle("more", !!(P && g.ck < P.length - 1));
  }
  function ckGo(k, push) {
    const g = G[cur]; if (!g || !g.cks || k < 0 || k >= g.cks.length || k === g.ck) return false;
    const dir = k > g.ck ? 1 : -1; g.ck = k; S.ck = S.ck || {}; S.ck[cur] = k; save();
    ckApply(g, dir); ringFit(true); upd(); spin(dir * 8); if (push !== false) gmPush(); return true;
  }
  ckEl.addEventListener("click", e => { const b = e.target.closest("button[data-k]"); if (b) ckGo(+b.dataset.k) });
  /* ---------- значки упражнений на кольце ---------- */
  function navBuild() {
    navEl.innerHTML = G.map((g, k) => `<button type="button" class="sd-gm-b" data-k="${k}" title="${esc((g.num && g.num !== "📌" ? g.num + " · " : "") + (g.name || ""))}">${esc(g.kind === "memo" ? "📌" : g.num || String(k + 1))}</button>`).join("") +
      `<div class="sd-gm-navi"><i></i></div>`;
  }
  navEl.addEventListener("click", e => { const b = e.target.closest(".sd-gm-b"); if (b) { const k = +b.dataset.k; if (k !== cur) go(k, k > cur ? 1 : -1) } });
  function navPaint() {
    if (!RG.on) return; if (!navEl.firstChild) navBuild();
    const { cx, cy, R } = RG, Rm = R + BAND / 2, step = Math.max(34 / Rm, Math.min(.2, 3.6 / Math.max(1, N - 1))), span = Math.min(3.66, step * (N - 1)), st = N > 1 ? span / (N - 1) : 0;
    const ang = k => -span / 2 + k * st;
    navEl.querySelectorAll(".sd-gm-b").forEach(b => { const k = +b.dataset.k, a = ang(k);
      b.style.left = (cx + Math.sin(a) * Rm) + "px"; b.style.top = (cy - Math.cos(a) * Rm) + "px";
      b.classList.toggle("cur", k === cur); b.classList.toggle("done", !!S.done[k]) });
    const ni = navEl.querySelector(".sd-gm-navi"); ni.style.left = cx + "px"; ni.style.top = cy + "px"; ni.style.setProperty("--rm", Rm + "px"); ni.style.transform = `rotate(${(ang(cur) * 57.2958).toFixed(2)}deg)`;
  }
  function barPlace() {                    // кнопки игры — на нижней дуге кольца
    if (!RG.on) return; const { cx, cy, R } = RG, Rm = R + BAND / 2, at = (el, deg) => { if (!el) return; const a = deg / 57.2958; el.style.left = (cx + Math.sin(a) * Rm) + "px"; el.style.top = (cy - Math.cos(a) * Rm) + "px" };
    at(bar.querySelector(".sd-gm-ok"), 180); at(bar.querySelector(".sd-gm-skip"), 146); at(bar.querySelector(".sd-gm-cmp"), 122);
    at(bar.querySelector(".sd-gm-prev"), 212); at(bar.querySelector(".sd-gm-memob"), 236);
  }
  /* ---------- ободок: всё, кроме самого упражнения (раздел, уровень, звёзды, номер, ✓ / «пройдено», ↺, 🔑 …), — на кольце ----------
     Слева по дуге — надпись «★ · 📚 Раздел · Уровень · 3 / 5», справа сверху — круглые кнопки-двойники (нажатие — нажатие настоящей кнопки в заголовке,
     подпись и вид повторяют её; заголовок следится MutationObserver). Внутри круга остаётся название, условие и текст упражнения. */
  const rimB = document.createElement("div"); rimB.className = "sd-gm-rimb";
  function rimSvg(c, Rm) {
    const a0 = -122 / 57.2958, a1 = -48 / 57.2958, P = a => [(c + Math.sin(a) * Rm).toFixed(1), (c - Math.cos(a) * Rm).toFixed(1)], [x0, y0] = P(a0), [x1, y1] = P(a1);
    return `<svg width="${2 * c}" height="${2 * c}" viewBox="0 0 ${2 * c} ${2 * c}"><path id="sd-gm-rp" d="M${x0} ${y0}A${Rm} ${Rm} 0 0 1 ${x1} ${y1}" fill="none"/>
      <text class="sd-gm-rt"><textPath href="#sd-gm-rp" startOffset="50%" text-anchor="middle"></textPath></text></svg>`;
  }
  const RIM_ICO = b => b.classList.contains("ia-reset") ? "↺" : b.classList.contains("lx-key") ? (/🔒/.test(b.textContent) ? "🔒" : "🔑") : b.classList.contains("mk-b") ? (b.classList.contains("on") ? "✓" : "☐")
    : ([...String(b.textContent || "").trim()][0] || "•");
  let rimObs = null, rimFor = null;
  function rimSync() {
    if (!RG.on) return; const g = G[cur]; if (!g) return; if (!rimB.parentNode) document.body.appendChild(rimB);
    const h = g.el.querySelector("h2,h3"), tp = ringEl.querySelector(".sd-gm-rt textPath");
    if (tp) { const hd = head.cloneNode(true); hd.querySelectorAll(".sd-gm-dn").forEach(x => x.textContent = "✓");
      const parts = [g.stars ? "★".repeat(g.stars) : "", ...[...hd.children].map(x => x.textContent.trim())].filter(Boolean); tp.textContent = parts.join("  ·  ") }
    if (h) h.querySelectorAll(":scope>span:not([class])").forEach(sp => { if (!/\p{L}/u.test(sp.textContent) && sp.textContent.trim().length <= 4) sp.classList.add("gm-rim-x") });
    const bs = h ? [...h.querySelectorAll("button")].filter(b => !b.closest(".sd-gm-rimb")) : [];
    if (rimFor !== h) { if (rimObs) rimObs.disconnect(); rimFor = h; if (h && window.MutationObserver) { rimObs = new MutationObserver(() => { clearTimeout(rimObs._t); rimObs._t = setTimeout(rimSync, 40) }); rimObs.observe(h, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ["class", "title", "disabled", "hidden"] }) } }
    const { cx, cy, R } = RG, Rm = R + BAND / 2;
    rimB.innerHTML = ""; bs.forEach((b, i) => { if (b.hidden) return; const x = document.createElement("button"); x.type = "button"; x.className = "sd-gm-rb" + (b.classList.contains("on") ? " on" : "");
      x.textContent = RIM_ICO(b); x.title = (b.title || b.textContent || "").trim(); x.setAttribute("aria-label", (b.getAttribute("aria-label") || b.textContent || x.title).trim()); x.disabled = b.disabled;
      const a = (50 + i * 11) / 57.2958; x.style.left = (cx + Math.sin(a) * Rm) + "px"; x.style.top = (cy - Math.cos(a) * Rm) + "px";
      x.onclick = e => { e.stopPropagation(); b.click() }; rimB.appendChild(x) });
  }
  /* ---------- пейзаж в видеоуроке: ёлочный лес, замёрзшая река; изредка — недолгий снег (раз в ~минуту, 12 с, ~26 снежинок, только transform) ---------- */
  const SCENE = IN_MEET || /[?&]scene=1\b/.test(location.search);
  let sceneDone = false, snowT = 0;
  function sceneSvg() {
    let sd = 11; const r = () => (sd = sd * 16807 % 2147483647) / 2147483647;
    const fir = (x, b, h, c1, c2, snow) => { const w = h * .42; let d = "", sn = "";
      for (let k = 0; k < 4; k++) { const t = b - h * (.12 + k * .2), ww = w * (1 - k * .2), top = t - h * .34;
        d += `M${(x - ww).toFixed(1)} ${t.toFixed(1)}L${x.toFixed(1)} ${top.toFixed(1)}L${(x + ww).toFixed(1)} ${t.toFixed(1)}Z`;
        if (snow) sn += `M${(x - ww * .55).toFixed(1)} ${(t - h * .1).toFixed(1)}Q${x.toFixed(1)} ${(top + h * .04).toFixed(1)} ${(x + ww * .6).toFixed(1)} ${(t - h * .12).toFixed(1)}Q${x.toFixed(1)} ${(t - h * .03).toFixed(1)} ${(x - ww * .55).toFixed(1)} ${(t - h * .1).toFixed(1)}Z` }
      return `<rect x="${(x - h * .03).toFixed(1)}" y="${(b - h * .14).toFixed(1)}" width="${(h * .06).toFixed(1)}" height="${(h * .14).toFixed(1)}" fill="#6B5444"/><path d="${d}" fill="${c1}" stroke="${c2}" stroke-width="1.2"/>${snow ? `<path d="${sn}" fill="#FDFEFF" opacity=".92"/>` : ""}` };
    let far = "", mid = "", near = "";
    for (let x = -20; x < 1640; x += 14 + r() * 16) far += fir(x, 478 + r() * 10, 38 + r() * 34, "#9DB4C2", "#8AA3B3", false);
    for (let x = -30; x < 1640; x += 26 + r() * 30) { if (x > 560 && x < 1040 && r() < .55) continue; mid += fir(x, 540 + r() * 26, 70 + r() * 60, "#4E7C6B", "#3D6657", true) }
    for (const [x, h] of [[40, 330], [150, 260], [-20, 220], [1560, 340], [1450, 270], [1640, 230], [300, 170], [1320, 180]]) near += fir(x, 905 + r() * 10, h, "#2F5E4E", "#244D40", true);
    const river = `M-40 900C160 820 300 760 520 700C700 650 760 610 820 575C850 558 880 552 930 548L960 552C900 566 860 590 820 625C760 680 640 760 470 830C380 870 320 890 300 905Z`;
    let ice = ""; for (let i = 0; i < 9; i++) { const t = .15 + i * .09, x = -40 + t * 900, y = 900 - t * 330; ice += `<path d="M${(x + 40).toFixed(0)} ${(y - 10).toFixed(0)}q${(30 + r() * 30).toFixed(0)} ${(-8 - r() * 8).toFixed(0)} ${(70 + r() * 30).toFixed(0)} ${(-20 - r() * 6).toFixed(0)}" stroke="#FFFFFF" stroke-width="${(2 + r() * 2).toFixed(1)}" opacity=".7" fill="none" stroke-linecap="round"/>` }
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMax slice"><defs>
      <linearGradient id="k" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFD6E8"/><stop offset=".55" stop-color="#E4EEF6"/><stop offset="1" stop-color="#F4F8FB"/></linearGradient>
      <linearGradient id="i" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#B9DAEB"/><stop offset="1" stop-color="#DDEFF8"/></linearGradient>
      <filter id="c" x="-2%" y="-2%" width="104%" height="104%"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="3" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="3" xChannelSelector="R" yChannelSelector="G"/></filter></defs>
      <rect width="1600" height="900" fill="url(#k)"/><circle cx="1290" cy="170" r="150" fill="#FFF5DC" opacity=".55"/><circle cx="1290" cy="170" r="70" fill="#FFF9EC" opacity=".8"/>
      <g filter="url(#c)"><path d="M-20 470C200 420 380 445 560 430C760 412 920 448 1120 425C1300 405 1450 440 1620 420V560H-20Z" fill="#DCE7F0"/>${far}
      <path d="M-20 520C300 505 600 530 900 515C1200 500 1400 525 1620 512V905H-20Z" fill="#F2F7FB"/>${mid}
      <path d="${river}" fill="url(#i)" stroke="#9EC4D8" stroke-width="2"/>${ice}
      <path d="M-20 760C200 730 320 790 500 800C700 812 1000 760 1200 790C1380 815 1500 770 1620 780V905H-20Z" fill="#FFFFFF" opacity=".7"/>${near}</g></svg>`;
  }
  function sceneOn() {
    if (!SCENE || sceneDone) return; sceneDone = true;
    try { document.documentElement.style.setProperty("--gm-scene", `url("data:image/svg+xml;charset=utf-8,${encodeURIComponent(sceneSvg())}")`) } catch (e) { return }
    document.documentElement.classList.add("gm-scene");
    if (!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches)) snowT = setTimeout(snowBurst, 9000);
  }
  function snowBurst() {
    clearTimeout(snowT); snowT = setTimeout(snowBurst, 55000 + Math.random() * 30000);
    if (!RG.on || document.hidden) return; const box = document.createElement("div"); box.className = "sd-gm-snow"; box.setAttribute("aria-hidden", "true");
    let h = ""; for (let i = 0; i < 26; i++) { const sz = 3 + Math.random() * 5; h += `<i style="left:${(Math.random() * 100).toFixed(1)}%;width:${sz.toFixed(1)}px;height:${sz.toFixed(1)}px;--dx:${(Math.random() * 80 - 40).toFixed(0)}px;animation-duration:${(7 + Math.random() * 5).toFixed(1)}s;animation-delay:${(Math.random() * 6).toFixed(1)}s;opacity:${(.55 + Math.random() * .4).toFixed(2)}"></i>` }
    box.innerHTML = h; document.body.appendChild(box); setTimeout(() => box.remove(), 20000);
  }
  window.sdSnow = snowBurst;
  function spin(deg) { rot += deg; ringEl.style.setProperty("--rot", rot + "deg") }
  function ringOff() {
    if (!RG.on) return; RG = { on: false }; window.sdRing = RG;
    const R_ = document.documentElement; R_.classList.remove("gm-ring"); ["--rl", "--rz", "--rx", "--ry", "--rcx", "--rcy", "--rR", "--rRo", "--rsb"].forEach(k => R_.style.removeProperty(k));
    ringEl.remove(); navEl.remove(); ckEl.remove(); rimB.remove(); document.documentElement.classList.remove("gm-scene");
    if (sceneDone) { sceneDone = false; clearTimeout(snowT) } document.querySelectorAll(".sd-gm-snow").forEach(x => x.remove()); bar.querySelectorAll("button").forEach(b => { b.style.left = ""; b.style.top = "" });
    G.forEach(g => { g.el.querySelectorAll(".gm-ck-off").forEach(x => x.classList.remove("gm-ck-off")); g.cks = null });
    try { document.dispatchEvent(new CustomEvent("gm:ring", { detail: RG })) } catch (e) { }
  }
  function ringFit(force) {
    if (!ringWant()) return ringOff();
    if (rgBusy) return; const a = document.activeElement, g = G[cur];
    if (!force && RG.on && a && a.isContentEditable && g && g.el.contains(a)) { rgPend = true; return }     // пока пишут — шрифт не прыгает; подгоним после
    rgBusy = true; rgPend = false;
    const R_ = document.documentElement, W = innerWidth, H = innerHeight, first = !RG.on; R_.classList.add("gm-ring");
    if (!ringEl.parentNode) document.body.insertBefore(ringEl, document.body.firstChild);
    if (!navEl.parentNode) document.body.appendChild(navEl); if (!ckEl.parentNode) document.body.appendChild(ckEl);
    const sb = document.querySelector(".sitebar .sb-dock"), SB = (sb ? sb.offsetHeight : 48) + 12, TOP = ringTop();
    const Ro = Math.max(250, Math.floor(Math.min((H - SB - TOP - 10) / 2, W / 2 - 250))), R = Ro - BAND, cx = Math.round(W / 2), cy = Math.round(TOP + 4 + Ro);
    if (first || (g && g.cks === undefined)) { RG = { on: true, cx, cy, R, Ro }; if (g) ckApply(g) }      // куски считаются, когда круг уже включён
    R_.style.setProperty("--rz", "1");
    /* «чернила» содержимого: строки текста и картинки/кнопки — не весь прямоугольник (рваный край строк оставляет углы круга пустыми) */
    const ink = () => { const pr = page.getBoundingClientRect(), out = [], add = r => { if (r.width > 1 && r.height > 1) out.push([r.left - pr.left, r.top - pr.top, r.right - pr.left, r.bottom - pr.top]) };
      const tw = document.createTreeWalker(page, NodeFilter.SHOW_TEXT, { acceptNode: n => n.data.trim() && n.parentElement && n.parentElement.offsetParent !== null && !n.parentElement.closest(".dc-layer") ? 1 : 2 }), rg = document.createRange(); let n, k = 0;
      while ((n = tw.nextNode()) && k++ < 1500) { rg.selectNodeContents(n); for (const r of rg.getClientRects()) add(r) }
      page.querySelectorAll("img,svg,button,input,textarea,.gap,.ia-chip,.ia-build,canvas,table,.sd-gm-fc,.ia-ml,.ia-mr,.cb,p.gm-chat,.sd-gm-msg").forEach(e => { if (e.closest(".dc-layer,.lk-fr,.sd-gm-head") || !e.getClientRects().length) return; add(e.getBoundingClientRect()) });
      return { out, w: pr.width, h: pr.height } };
    const CAND = [420, 480, 540, 610, 690, 780, 880], Rin = R - 16, Ybot = R - (g && g.cks ? 40 : 18), M = [];
    for (const L of CAND) { R_.style.setProperty("--rl", L + "px"); const I = ink(); if (I.h && I.out.length) M.push({ L, I }) }
    if (!M.length) { rgBusy = false; return }
    let best = null;
    M.forEach(({ L, I }) => { const mx = I.w / 2, my = I.h / 2; let e = .01, ybot = 1, ytop = 1;
      I.out.forEach(([x0, y0, x1, y1]) => { for (const x of [x0 - mx, x1 - mx]) for (const y of [y0 - my, y1 - my]) e = Math.max(e, Math.hypot(x, y) / Rin); ybot = Math.max(ybot, y1 - my); ytop = Math.max(ytop, my - y0) });
      const sc = Math.min(1.45, 1 / e, Ybot / ybot, (R - 10) / ytop); if (!best || sc > best.s + .01) best = { L, h: I.h, s: sc } });
    const s = Math.max(.42, best.s), wv = best.L * s, hv = best.h * s;
    R_.style.setProperty("--rl", best.L + "px"); R_.style.setProperty("--rz", s.toFixed(4));
    R_.style.setProperty("--rx", ((cx - wv / 2) / s).toFixed(2) + "px"); R_.style.setProperty("--ry", ((cy - hv / 2 - (g && g.cks ? 10 : 0)) / s).toFixed(2) + "px");
    R_.style.setProperty("--rcx", cx + "px"); R_.style.setProperty("--rcy", cy + "px"); R_.style.setProperty("--rR", R + "px"); R_.style.setProperty("--rRo", Ro + "px"); R_.style.setProperty("--rsb", "6px");
    const Ro2 = Ro + Math.round(Math.max(150, Math.min(250, W / 2 - Ro - 24)));
    if (ringEl._R !== R + "|" + Ro + "|" + Ro2) { ringEl._R = R + "|" + Ro + "|" + Ro2; const [b0, b1, b2] = ringArt(R, Ro, Ro2); ringEl.children[0].innerHTML = b0; ringEl.children[1].innerHTML = b1; ringEl.children[2].innerHTML = b2 }
    ringEl.style.left = cx - Ro2 - 12 + "px"; ringEl.style.top = cy - Ro2 - 12 + "px"; ringEl.style.width = ringEl.style.height = 2 * Ro2 + 24 + "px";
    ckEl.style.left = cx + "px"; ckEl.style.top = (cy + R - 22) + "px";
    rgNat = best.h; const was = RG; RG = { on: true, cx, cy, R, Ro, Ro2, Rx: R, top: TOP, z: s, card: g ? g.el : null }; window.sdRing = RG;
    navPaint(); barPlace(); paintCk(g); rimSync(); sceneOn();
    if (!was.card || was.card !== RG.card || was.cx !== cx || was.cy !== cy || was.R !== R) try { document.dispatchEvent(new CustomEvent("gm:ring", { detail: RG })) } catch (e) { }
    rgBusy = false;
  }
  const ringLater = (ms, force) => { clearTimeout(rgT); rgT = setTimeout(() => ringFit(force), ms == null ? 80 : ms) };
  addEventListener("resize", () => ringLater(120, true));
  document.addEventListener("mt:top", () => ringLater(30, true));
  window.sdRingFit = () => ringLater(30, true);
  document.addEventListener("focusout", () => setTimeout(() => { if (rgPend) ringFit() }, 30));
  if (window.ResizeObserver) new ResizeObserver(() => { if (!RG.on || rgBusy) return; const h = page.offsetHeight;      // содержимое выросло / уменьшилось заметно — подогнать
    if (Math.abs(h - rgNat) > Math.max(14, rgNat * .06)) ringLater(160) }).observe(page);
  window.sdRing = RG;
  /* ---------- прогресс упражнения: всё ли заполнено ---------- */
  function prog(g) {
    if (g.kind === "memo" || g.oral) return { have: 0, need: 0 };
    const ex = g.el; let have = 0, need = 0;
    ex.querySelectorAll(".gap.ia-w").forEach(x => { need++; if (txt(x)) have++ });
    ex.querySelectorAll(".ia-pick").forEach(x => { need++; if (x.classList.contains("ia-done")) have++ });
    ex.querySelectorAll(".ia-ml").forEach(x => { need++; if (x.classList.contains("ia-c")) have++ });
    ex.querySelectorAll(".it p").forEach(p => { if (p.querySelector(".ia-slot")) { need++; if (p.querySelector(".ia-slot.ia-c")) have++ } });
    ex.querySelectorAll(".ia-build").forEach(b => { need++; const p = b.closest("p"), rest = p ? p.querySelectorAll(".ia-parts .ia-chip").length : 1; if (b.children.length && !rest) have++ });
    return { have, need };
  }
  let updT = 0;
  function upd() {
    clearTimeout(updT); updT = setTimeout(() => {
      if (!ON) return;
      const g = G[cur], p = prog(g), full = !p.need || p.have >= p.need, ok = bar.querySelector(".sd-gm-ok");
      const more = !!(g.cks && g.ck < g.cks.length - 1); ok.disabled = !more && !full && !S.done[cur]; ok.classList.toggle("more", more && RG.on);
      ok.querySelector(".sd-gm-okt").textContent = S.done[cur] ? "✓ " + T.did : "✓ " + T.done;
      ok.querySelector(".sd-gm-okn").textContent = !full && p.need ? `${p.have}/${p.need}` : "";
      ok.classList.toggle("ready", full && !S.done[cur]);
      bar.querySelector(".sd-gm-prev").disabled = cur === 0 && !(g.cks && g.ck > 0); navPaint();
      const d = Object.keys(S.done).filter(k => S.done[k] && +k < N).length;
      bar.querySelector(".sd-gm-arc").setAttribute("stroke-dasharray", `${(176 * d / N).toFixed(1)} 176`);
      bar.querySelector(".sd-gm-cnt").textContent = `${d}/${N}`;
      if (memoG) bar.querySelector(".sd-gm-memob").hidden = G[cur] === memoG;
    }, 60);
  }
  ["input", "click", "pointerup", "keyup"].forEach(ev => page.addEventListener(ev, upd, true));
  document.addEventListener("ia:change", upd);

  function doneCur() {
    if (busy) return;
    const was = S.done[cur]; S.done[cur] = 1; save(); gmPush();
    if (!was) { stamp(G[cur].el); burst(bar.querySelector(".sd-gm-ok")) }
    upd();
    let nx = -1; for (let k = cur + 1; k < N; k++) if (!S.done[k]) { nx = k; break }
    if (nx < 0) for (let k = 0; k < cur; k++) if (!S.done[k]) { nx = k; break }
    setTimeout(() => { if (nx < 0) endScreen(); else go(nx, nx > cur ? 1 : -1) }, was ? 0 : 420);
  }
  function stamp(el) {
    if (RM) return; const r = el.getBoundingClientRect(), s = document.createElement("div"); s.className = "sd-gm-stamp"; s.textContent = "✓";
    s.style.left = (r.left + r.width / 2) + "px"; s.style.top = (Math.min(window.innerHeight - 120, Math.max(120, r.top + Math.min(r.height, window.innerHeight) / 2))) + "px";
    document.body.appendChild(s); setTimeout(() => s.remove(), 900);
  }
  const CONF = ["#E39A2D", "#3FA35B", "#3D86D6", "#D9577A", "#8A5BE0", "#F2C94C"];
  function burst(from, n) {
    if (RM) return; n = n || 16; const r = from.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    for (let k = 0; k < n; k++) {
      const c = document.createElement("i"); c.className = "sd-gm-cf"; const a = Math.PI * (1.05 + Math.random() * .9), d = 60 + Math.random() * 90;
      c.style.cssText = `left:${cx}px;top:${cy}px;background:${CONF[k % CONF.length]};--dx:${(Math.cos(a) * d).toFixed(0)}px;--dy:${(Math.sin(a) * d).toFixed(0)}px;--r:${(Math.random() * 540 - 270).toFixed(0)}deg`;
      document.body.appendChild(c); setTimeout(() => c.remove(), 950);
    }
  }
  function rain() {
    if (RM) return; for (let k = 0; k < 70; k++) {
      const c = document.createElement("i"); c.className = "sd-gm-rain";
      c.style.cssText = `left:${Math.random() * 100}vw;background:${CONF[k % CONF.length]};animation-delay:${(Math.random() * .9).toFixed(2)}s;--r:${(Math.random() * 720 - 360).toFixed(0)}deg;--x:${(Math.random() * 120 - 60).toFixed(0)}px`;
      document.body.appendChild(c); setTimeout(() => c.remove(), 3200);
    }
  }

  /* ---------- 🧭 круговое меню ---------- */
  let MENU = null;
  function menuOpen() {
    if (MENU) return menuClose();
    const d = Object.keys(S.done).filter(k => S.done[k] && +k < N).length;
    const m = document.createElement("div"); m.className = "sd-gm-menu"; m.setAttribute("role", "dialog"); m.setAttribute("aria-label", T.menu);
    const vw = window.innerWidth, vh = window.innerHeight, small = vw < 640;
    const R = Math.round(Math.max(small ? 112 : 150, Math.min(small ? 150 : 250, Math.min(vw, vh - 60) / 2 - (small ? 44 : 70))));
    const it = G.map((g, i) => {
      const a = -Math.PI / 2 + i * 2 * Math.PI / N, x = Math.round(Math.cos(a) * R), y = Math.round(Math.sin(a) * R);
      const k = g.kind === "memo" ? "m" : "s" + Math.min(3, Math.max(1, g.stars));
      return `<button type="button" class="sd-gm-it k-${k}${S.done[i] ? " done" : ""}${i === cur ? " cur" : ""}" data-i="${i}" style="--x:${x}px;--y:${y}px;--d:${i}" aria-label="${esc(g.num + " " + g.name)}">` +
        `<span class="sd-gm-ib"><span class="sd-gm-ie">${esc(g.emo)}</span><span class="sd-gm-in">${esc(g.kind === "memo" ? "" : g.num)}</span></span><span class="sd-gm-il">${esc(g.name)}</span></button>`;
    }).join("");
    m.innerHTML = `<div class="sd-gm-mback"></div><div class="sd-gm-wheel" style="--R:${R}px"><div class="sd-gm-disc"></div>${it}
      <div class="sd-gm-ctr"><div class="sd-gm-cdef"><b class="sd-gm-cp">${esc(partNo)}</b><span class="sd-gm-cn">${esc(partName)}</span>
        <span class="sd-gm-cd">✓ ${esc(T.of(d, N))}</span>
        <span class="sd-gm-cb"><button type="button" class="sd-gm-sheet">${esc(T.sheet)}</button>${navNext ? `<a class="sd-gm-nx" href="${esc(navNext.getAttribute("href"))}">${esc(txt(navNext))}</a>` : ""}</span></div>
        <div class="sd-gm-chov" hidden></div></div>
      <button type="button" class="sd-gm-mx" aria-label="${esc(T.close)}">✕</button></div>`;
    document.body.appendChild(m); MENU = m;
    const cr = bar.querySelector(".sd-gm-cmp").getBoundingClientRect();
    m.style.setProperty("--ox", (cr.left + cr.width / 2 - vw / 2) + "px"); m.style.setProperty("--oy", (cr.top + cr.height / 2 - vh / 2) + "px");
    bar.classList.add("menu");
    requestAnimationFrame(() => m.classList.add("in"));
    const hov = m.querySelector(".sd-gm-chov"), def = m.querySelector(".sd-gm-cdef");
    m.querySelectorAll(".sd-gm-it").forEach(b => {
      const g = G[+b.dataset.i];
      const show = () => { hov.innerHTML = `<span class="sd-gm-he">${esc(g.emo)}</span><b>${esc(g.kind === "memo" ? "" : g.num)} ${esc(g.name)}</b>` +
        `<span class="sd-gm-hs">${g.stars ? "★".repeat(g.stars) : ""}${S.done[g.i] ? " · ✓" : ""}${g.i === cur ? " · " + esc(T.cur) : ""}</span>`; hov.hidden = false; def.hidden = true };
      const hide = () => { hov.hidden = true; def.hidden = false };
      b.addEventListener("mouseenter", show); b.addEventListener("focus", show); b.addEventListener("mouseleave", hide); b.addEventListener("blur", hide);
      b.onclick = () => { menuClose(); if (g.i !== cur) setTimeout(() => go(g.i), RM ? 0 : 180) };
    });
    m.querySelector(".sd-gm-mback").onclick = menuClose; m.querySelector(".sd-gm-mx").onclick = menuClose;
    m.querySelector(".sd-gm-sheet").onclick = () => { menuClose(); setMode(false) };
    const f = m.querySelector(".sd-gm-it.cur") || m.querySelector(".sd-gm-it"); if (f) setTimeout(() => f.focus({ preventScroll: true }), RM ? 0 : 380);
  }
  function menuClose() {
    if (!MENU) return; const m = MENU; MENU = null; bar.classList.remove("menu"); m.classList.remove("in"); m.classList.add("out");
    setTimeout(() => m.remove(), RM ? 0 : 260); try { bar.querySelector(".sd-gm-cmp").focus({ preventScroll: true }) } catch (e) { }
  }
  document.addEventListener("keydown", e => {
    if (!ON) return;
    if (e.key === "Escape") { if (MENU) { menuClose(); e.preventDefault() } else if (memoBox) memoClose(); else if (endBox) endClose(); return }
    const a = document.activeElement; if (MENU || (a && (a.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)))) return;
    if (e.key === "ArrowRight" && !e.altKey) { if (cur < N - 1) go(cur + 1, 1) } else if (e.key === "ArrowLeft" && !e.altKey) { if (cur > 0) go(cur - 1, -1) }
  });

  /* ---------- 📌 памятка поверх упражнения (Часть 2) ---------- */
  let memoBox = null;
  function memoPop() {
    if (memoBox) return memoClose();
    const b = document.createElement("div"); b.className = "sd-gm-memo";
    b.innerHTML = `<div class="sd-gm-mb2"></div><div class="sd-gm-mc" role="dialog" aria-label="${esc(T.memo)}"><button type="button" class="sd-gm-mx2" aria-label="${esc(T.close)}">✕</button><div class="sd-gm-mt">${esc(T.memo)}</div></div>`;
    const cl = memoG.el.cloneNode(true); cl.classList.remove("gm-show", "gm-card"); b.querySelector(".sd-gm-mc").appendChild(cl);
    document.body.appendChild(b); memoBox = b; requestAnimationFrame(() => b.classList.add("in"));
    b.querySelector(".sd-gm-mb2").onclick = memoClose; b.querySelector(".sd-gm-mx2").onclick = memoClose;
  }
  function memoClose() { if (!memoBox) return; const b = memoBox; memoBox = null; b.classList.remove("in"); setTimeout(() => b.remove(), RM ? 0 : 220) }

  /* ---------- конец части ---------- */
  let endBox = null;
  function endScreen() {
    if (endBox) return; const d = Object.keys(S.done).filter(k => S.done[k] && +k < N).length, all = d >= N, miss = G.filter(g => !S.done[g.i]);
    const b = document.createElement("div"); b.className = "sd-gm-end";
    b.innerHTML = `<div class="sd-gm-eb"></div><div class="sd-gm-ec" role="dialog"><div class="sd-gm-ee">${all ? "🎉" : "🧭"}</div>
      <h3>${esc(all ? T.fin : T.finSome(d, N))}</h3><p>${esc(partName)}</p><div class="sd-gm-ebt">
      ${!all ? `<button type="button" class="sd-gm-e1 main">${esc(T.toSkipped(miss.length))}</button>` : ""}
      ${navNext ? `<a class="sd-gm-e2${all ? " main" : ""}" href="${esc(navNext.getAttribute("href"))}">${esc(txt(navNext))}</a>` : ""}
      ${navHome ? `<a class="sd-gm-e3" href="${esc(navHome.getAttribute("href"))}">${esc(T.lessonPage)}</a>` : ""}
      <button type="button" class="sd-gm-e4">🧭 ${esc(T.menu)}</button>${all ? `<button type="button" class="sd-gm-e5">↺ ${esc(T.again)}</button>` : ""}</div></div>`;
    document.body.appendChild(b); endBox = b; requestAnimationFrame(() => b.classList.add("in")); if (all) rain();
    b.querySelector(".sd-gm-eb").onclick = endClose;
    const e1 = b.querySelector(".sd-gm-e1"); if (e1) e1.onclick = () => { endClose(); go(miss[0].i) };
    b.querySelector(".sd-gm-e4").onclick = () => { endClose(); setTimeout(menuOpen, 120) };
    const e5 = b.querySelector(".sd-gm-e5"); if (e5) e5.onclick = () => { S.done = {}; save(); gmPush(); endClose(); render(0); window.scrollTo(0, 0) };
  }
  function endClose() { if (!endBox) return; const b = endBox; endBox = null; b.classList.remove("in"); setTimeout(() => b.remove(), RM ? 0 : 220) }

  /* =================== механики упражнений =================== */
  const content = ex => [...ex.children].find(c => c.tagName === "DIV" && !c.classList.contains("side") && !c.classList.contains("lk-stkrow")) || ex;
  function enhance(g) {
    if (g.kind === "memo") { memoAnim(g.el); return }
    const ex = g.el;
    if (!ex._gmObs) {                 // ↺ и изменения собеседника перестраивают упражнение (interact.py) — механики ставим заново
      ex._gmObs = new MutationObserver(() => { clearTimeout(ex._gmT); ex._gmT = setTimeout(() => { if (ON && G[cur] === g) { mech(g); if (g.cks) ckApply(g) } }, 60) });
      ex._gmObs.observe(ex, { childList: true });
    }
    mech(g);
  }
  function mech(g) {
    const ex = g.el, n = g.num;
    try {
      if (ex.querySelector("img.collage")) mCollage(g);
      if (ex.querySelector(".match")) mMatch(g);
      if (n === "1.3") mRead(g);
      if (ex.querySelector(".ia-bank")) mBank(g);
      if (n === "2.2") mDeck(g);
      if (ex.querySelector(".ia-build")) mBricks(g);
      if (n === "2.7" || n === "3.1") mChat(g);
      if (ex.querySelector(".pic img")) mPic(g);
      if (/^3\.(6|7|9)$/.test(n)) mRec(g);
      mGauge(g);
      if (n === "3.11") mScales(g);
    } catch (e) { if (window.console) console.warn("gm", e) }
  }
  function memoAnim(el) {
    el.querySelectorAll("table.rt").forEach((t, ti) => t.querySelectorAll("tr").forEach((r, ri) => r.style.setProperty("--i", ti * 3 + ri)));
    el.querySelectorAll(".rs>*").forEach((b, i) => b.style.setProperty("--i", i));
    el.querySelectorAll(".rx").forEach((b, i) => b.style.setProperty("--i", i));
  }

  /* --- 1.1 коллаж: карточки-перевёртыши --- */
  let metaP = null;
  const meta = () => metaP || (metaP = fetch("meta.json", { cache: "no-cache" }).then(r => r.ok ? r.json() : null).catch(() => null));
  const clean = w => String(w || "").replace(/\([^)]*\)/g, "").replace(/\s\+\s.*$/, "").replace(/\s+/g, " ").trim();
  function colWords(m) {
    if (!m || !Array.isArray(m.words)) return [];
    const L = lang(), w2 = Array.isArray(m.words2) ? m.words2 : [];
    return m.words.filter(w => w.k === "c" || !w.k).map(w => {
      let tr = w.tr || "";
      if (L !== (m.lang || "ru")) { const o = w2.find(x => clean(x.w).toLowerCase() === clean(w.w).toLowerCase()); if (o && o[L]) tr = o[L] }
      return { w: w.w, tr, ex: w.ex || "" };
    });
  }
  const imgReady = im => im.complete && im.naturalWidth ? Promise.resolve() : new Promise(r => { im.addEventListener("load", r, { once: true }); im.addEventListener("error", r, { once: true }) });
  function bands(prof, k, size) {         // полосы «есть рисунок» между пустыми промежутками фона
    let mx = 0; prof.forEach(v => { if (v > mx) mx = v }); if (!mx) return null;
    const t = mx * .06; let runs = [], s = -1;
    prof.forEach((v, i) => { if (v > t) { if (s < 0) s = i } else if (s >= 0) { runs.push([s, i]); s = -1 } }); if (s >= 0) runs.push([s, prof.length]);
    runs = runs.filter(r => r[1] - r[0] > size * .012);
    while (runs.length > k) { let bi = 0, bg = 1e9; for (let i = 0; i < runs.length - 1; i++) { const gp = runs[i + 1][0] - runs[i][1]; if (gp < bg) { bg = gp; bi = i } } runs.splice(bi, 2, [runs[bi][0], runs[bi + 1][1]]) }
    if (runs.length !== k) return null;
    const len = runs.map(r => r[1] - r[0]), avg = len.reduce((a, b) => a + b, 0) / k; if (len.some(l => l < avg * .6 || l > avg * 1.5)) return null;
    return runs.map(r => [Math.max(0, r[0] - size * .004) / size, Math.min(size, r[1] + size * .004) / size]);
  }
  function detectGrid(im, cols, rows) {
    try {
      const W = 480, H = Math.max(1, Math.round(im.naturalHeight * W / im.naturalWidth)), c = document.createElement("canvas"); c.width = W; c.height = H;
      const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(im, 0, 0, W, H); const d = x.getImageData(0, 0, W, H).data;
      const br = [], bgc = [], bb = []; for (let i = 0; i < W; i += 4) [1, H - 2].forEach(y => { const o = (y * W + i) * 4; br.push(d[o]); bgc.push(d[o + 1]); bb.push(d[o + 2]) });
      for (let y = 0; y < H; y += 4) [1, W - 2].forEach(i => { const o = (y * W + i) * 4; br.push(d[o]); bgc.push(d[o + 1]); bb.push(d[o + 2]) });
      const med = a => a.sort((p, q) => p - q)[a.length >> 1], R = med(br), Gc = med(bgc), B = med(bb);
      const cp = new Float32Array(W), rp = new Float32Array(H);
      for (let y = 0; y < H; y++) for (let i = 0; i < W; i++) { const o = (y * W + i) * 4; if (Math.abs(d[o] - R) + Math.abs(d[o + 1] - Gc) + Math.abs(d[o + 2] - B) > 70) { cp[i]++; rp[y]++ } }
      const X = bands(cp, cols, W), Y = bands(rp, rows, H); return X && Y ? { X, Y } : null;
    } catch (e) { return null }
  }
  async function mCollage(g) {
    const ex = g.el, im = ex.querySelector("img.collage"), box = content(ex);
    if (box.querySelector(".sd-gm-flip")) { if (ex._gmFlip) ex._gmFlip(); return }
    if (!im || ex._gmCol) return; ex._gmCol = 1;
    const words = colWords(await meta()); await imgReady(im); ex._gmCol = 0;
    if (!words.length || box.querySelector(".sd-gm-flip") || !im.naturalWidth) return;
    const cols = 5, rows = Math.ceil(words.length / cols), n = Math.min(words.length, cols * rows);
    const gr = detectGrid(im, cols, rows) || { X: [...Array(cols)].map((_, i) => [i / cols, (i + 1) / cols]), Y: [...Array(rows)].map((_, i) => [i / rows, (i + 1) / rows]) };
    const wrap = document.createElement("div"); wrap.className = "sd-gm-flip"; wrap.style.setProperty("--gm-src", `url("${im.src}")`);
    let html = `<div class="sd-gm-fbar"><span>${esc(T.flipHint)}</span><button type="button" class="sd-gm-fall">🔄 ${esc(T.flipAll)}</button></div><div class="sd-gm-fg">`;
    for (let i = 0; i < n; i++) {
      const c = i % cols, r = Math.floor(i / cols), [x0, x1] = gr.X[c], [y0, y1] = gr.Y[r], w = x1 - x0, h = y1 - y0, W = words[i];
      const ar = (w * im.naturalWidth) / (h * im.naturalHeight);
      const bp = `${(w >= 1 ? 0 : x0 / (1 - w) * 100).toFixed(3)}% ${(h >= 1 ? 0 : y0 / (1 - h) * 100).toFixed(3)}%`, bs = `${(100 / w).toFixed(3)}% ${(100 / h).toFixed(3)}%`;
      html += `<button type="button" class="sd-gm-fc" style="--d:${i};aspect-ratio:${ar.toFixed(3)}" aria-pressed="false" aria-label="${esc(clean(W.w))}"><span class="sd-gm-fi">` +
        `<span class="sd-gm-ff" style="background-size:${bs};background-position:${bp}"></span>` +
        `<span class="sd-gm-fb"><b lang="de">${esc(W.w.replace(/\s*\(nur Plural\)/, ""))}</b><i>${esc(W.tr)}</i>${W.ex ? `<span lang="de">${esc(W.ex)}</span>` : ""}</span></span>` +
        `<span class="sd-gm-fcap" lang="de" aria-hidden="true">${esc(W.w.replace(/\s*\(nur Plural\)/, ""))}</span></button>`;
    }
    wrap.innerHTML = html + `</div>`;
    box.appendChild(wrap); ex.classList.add("gm-cards");
    const fs = [...wrap.querySelectorAll(".sd-gm-fc")], fstore = () => { S.flip = fs.map((b, i) => b.getAttribute("aria-pressed") === "true" ? i : -1).filter(i => i >= 0); save(); gmPush() };
    fs.forEach((b, i) => { b.setAttribute("aria-pressed", (S.flip || []).includes(i)); b.onclick = () => { b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") !== "true"); fstore() } });
    wrap.querySelector(".sd-gm-fall").onclick = () => { const on = fs.some(b => b.getAttribute("aria-pressed") !== "true");
      fs.forEach((b, i) => setTimeout(() => b.setAttribute("aria-pressed", on), RM ? 0 : i * 45)); setTimeout(fstore, RM ? 0 : fs.length * 45 + 20) };
    ex._gmFlip = () => fs.forEach((b, i) => b.setAttribute("aria-pressed", (S.flip || []).includes(i)));
    if (RG.on && G[cur] === g) { ckApply(g); ringFit(true) }          // ⭕ карточки появились позже (картинка грузится) — теперь делим на куски
  }

  /* --- пары: нитки; 2.6 — пазлы --- */
  function mMatch(g) {
    const ex = g.el; if (g.num === "2.6") ex.classList.add("gm-puz");
    ex.querySelectorAll(".match").forEach(m => {
      if (m._gmThr && m.contains(m._gmThr)) { m._gmDraw(); return }
      const sv = document.createElementNS("http://www.w3.org/2000/svg", "svg"); sv.setAttribute("class", "sd-gm-thr"); sv.setAttribute("aria-hidden", "true");
      m.insertBefore(sv, m.firstChild); m._gmThr = sv; m.classList.add("gm-m"); let seen = {};
      m._gmDraw = () => {
        const R = m.getBoundingClientRect(), k = (R.width && m.offsetWidth / R.width) || 1;      // ⭕ в круге страница под zoom: координаты — в его единицах
        sv.setAttribute("width", R.width * k); sv.setAttribute("height", R.height * k); sv.setAttribute("viewBox", `0 0 ${R.width} ${R.height}`);
        const L = [...m.querySelectorAll(".ia-ml.ia-c")], Rr = [...m.querySelectorAll(".ia-mr.ia-c")], now = {}; let h = "";
        L.forEach(l => { const c = l.style.getPropertyValue("--ia-bd"), r = Rr.find(x => x.style.getPropertyValue("--ia-bd") === c); if (!r) return;
          const cb = l.nextElementSibling && l.nextElementSibling.classList.contains("cb") ? l.nextElementSibling : l, a = cb.getBoundingClientRect(), b = r.getBoundingClientRect(), x1 = a.right - R.left + 1, y1 = a.top + a.height / 2 - R.top, x2 = b.left - R.left + 2, y2 = b.top + b.height / 2 - R.top, k = txt(l).slice(0, 20) + ">" + txt(r).slice(0, 20), dx = Math.max(24, (x2 - x1) * .5);
          now[k] = 1; h += `<path class="${seen[k] ? "" : "nw"}" d="M${x1.toFixed(1)} ${y1.toFixed(1)} C${(x1 + dx).toFixed(1)} ${y1.toFixed(1)} ${(x2 - dx).toFixed(1)} ${y2.toFixed(1)} ${x2.toFixed(1)} ${y2.toFixed(1)}" stroke="${c}"/>` +
            `<circle cx="${x1.toFixed(1)}" cy="${y1.toFixed(1)}" r="3.6" fill="${c}"/><circle cx="${x2.toFixed(1)}" cy="${y2.toFixed(1)}" r="3.6" fill="${c}"/>` });
        sv.innerHTML = h; seen = now;
      };
      let t = 0; const later = () => { clearTimeout(t); t = setTimeout(m._gmDraw, 30) };
      new MutationObserver(later).observe(m, { attributes: true, subtree: true, attributeFilter: ["class", "style"] });
      if (window.ResizeObserver) new ResizeObserver(later).observe(m);
      m._gmDraw();
    });
  }

  /* --- 1.3 текст: реплики пузырями, абзацы появляются по очереди --- */
  function mRead(g) {
    g.el.querySelectorAll(".reading p").forEach((p, i) => { p.style.setProperty("--i", i); if (/^\s*[—–-]\s/.test(p.textContent)) p.classList.add("gm-say") });
    g.el.classList.add("gm-read");
  }

  /* --- 1.5 рамка слов: магниты летят в пропуск --- */
  function mBank(g) {
    const ex = g.el; ex.classList.add("gm-mag");
    ex.querySelectorAll(".ia-bank .ia-chip").forEach((c, i) => c.style.setProperty("--rt", [-3, 2, -1.5, 3, -2.5, 1.5][i % 6] + "deg"));
    if (ex._gmMag) return; ex._gmMag = 1;
    let snap = null;
    const take = () => { snap = new Map(); ex.querySelectorAll(".ia-bank .ia-chip").forEach(c => snap.set(c.textContent, { r: c.getBoundingClientRect(), used: c.classList.contains("ia-used") })) };
    ex.addEventListener("pointerdown", take, true); ex.addEventListener("keydown", take, true);
    const check = () => setTimeout(() => {
      if (!snap) return; const was = snap; snap = null; if (RM) return;
      ex.querySelectorAll(".ia-bank .ia-chip.ia-used").forEach(c => {
        const o = was.get(c.textContent); if (!o || o.used) return;
        const bgc = c.style.getPropertyValue("--ia-bg"), gp = [...ex.querySelectorAll(".gap.ia-w.ia-c")].find(x => x.style.getPropertyValue("--ia-bg") === bgc && txt(x) === txt(c)); if (!gp) return;
        const to = gp.getBoundingClientRect(), f = document.createElement("div"); f.className = "sd-gm-fly"; f.textContent = c.textContent;
        f.style.cssText = `left:${o.r.left}px;top:${o.r.top}px;background:${bgc};border-color:${c.style.getPropertyValue("--ia-bd")}`;
        document.body.appendChild(f); gp.classList.add("gm-wait");
        requestAnimationFrame(() => requestAnimationFrame(() => { f.style.transform = `translate(${to.left - o.r.left}px,${to.top - o.r.top}px) rotate(0deg) scale(1.02)` }));
        setTimeout(() => { f.remove(); gp.classList.remove("gm-wait"); gp.classList.add("gm-pop"); setTimeout(() => gp.classList.remove("gm-pop"), 450) }, 430);
      });
    }, 0);
    ex.addEventListener("click", check, true); ex.addEventListener("pointerup", check, true); ex.addEventListener("keyup", check, true);
  }

  /* --- 2.2 «Что это значит?»: колода, свайп вправо — первый вариант, влево — второй --- */
  function mDeck(g) {
    const ex = g.el, box = content(ex), it = box.querySelector(".it"); if (!it) return;
    const items = [...it.querySelectorAll("p")].filter(p => { const pk = p.querySelectorAll(".ia-pick"); return pk.length === 1 && pk[0].querySelectorAll(".ia-opt").length === 2 });
    if (items.length < 2) return;
    let dk = box.querySelector(".sd-gm-deck");
    if (!dk) { dk = document.createElement("div"); dk.className = "sd-gm-deck"; box.insertBefore(dk, it.nextSibling) }
    const answered = p => p.querySelector(".ia-pick").classList.contains("ia-done");
    const first = () => items.findIndex(p => !answered(p));
    S.dk = S.dk || {};
    if (S.dk[g.i] !== undefined && S.dk[g.i] !== dk._s) { dk._i = S.dk[g.i]; dk._s = S.dk[g.i] }
    if (dk._i === undefined || dk._i < -1 || dk._i >= items.length) dk._i = first();
    function show() {
      const i = dk._i; ex.classList.toggle("gm-deck-on", i >= 0);
      if (S.dk[g.i] !== i) { S.dk[g.i] = i; dk._s = i; save(); gmPush() }
      if (i < 0) { dk.innerHTML = `<button type="button" class="sd-gm-dagain">${esc(T.deckAgain)}</button>`; dk.querySelector("button").onclick = () => { dk._i = 0; show() }; return }
      const vb = document.createElement("button"); vb.type = "button"; vb.className = "sd-gm-dmic"; vb.title = VT[lang()].btn; vb.textContent = "🎤";
      const p = items[i], cl = p.cloneNode(true); cl.querySelectorAll(".n,.ia-pick,.lk-fr").forEach(x => x.remove());
      const s = txt(cl), k = s.lastIndexOf(" — "), de = k > 0 ? s.slice(0, k) : s, qq = k > 0 ? s.slice(k + 3) : "";
      const opts = [...p.querySelectorAll(".ia-opt")], on = opts.findIndex(o => o.classList.contains("on"));
      dk.innerHTML = `<div class="sd-gm-dh"></div><div class="sd-gm-dstage"><div class="sd-gm-dcard${on >= 0 ? " ans" : ""}" tabindex="0">` +
        `<span class="sd-gm-dn">${i + 1} / ${items.length}</span><span class="sd-gm-dde" lang="de">${esc(de)}</span><span class="sd-gm-dq">${esc(qq)}</span>` +
        `<span class="sd-gm-dl">← ${esc(txt(opts[1]))}</span><span class="sd-gm-dr">${esc(txt(opts[0]))} →</span></div></div>` +
        `<div class="sd-gm-dbt"><button type="button" class="sd-gm-db l${on === 1 ? " on" : ""}">← ${esc(txt(opts[1]))}</button><span class="sd-gm-ddots">${items.map((q, j) => `<i class="${answered(q) ? "a" : ""}${j === i ? " c" : ""}"></i>`).join("")}</span><button type="button" class="sd-gm-db r${on === 0 ? " on" : ""}">${esc(txt(opts[0]))} →</button></div>`;
      dk.querySelector(".sd-gm-dh").textContent = T.swipe;           // span/p внутри .ex: служебная строка, без номера — пометкам не мешает
      const card = dk.querySelector(".sd-gm-dcard");
      const answer = j => { if (!opts[j].classList.contains("on")) opts[j].click(); fly(j === 0 ? 1 : -1) };
      function fly(dir) {
        card.style.transition = RM ? "none" : "transform .32s ease-in, opacity .32s"; card.style.transform = `translateX(${dir * 140}%) rotate(${dir * 18}deg)`; card.style.opacity = "0";
        setTimeout(() => { const nx = items.findIndex((q, j) => j > i && !answered(q)); dk._i = nx >= 0 ? nx : first(); if (dk._i < 0) dk._i = -1; show(); upd() }, RM ? 0 : 300);
      }
      dk.querySelector(".sd-gm-db.l").onclick = () => answer(1); dk.querySelector(".sd-gm-db.r").onclick = () => answer(0);
      dk.querySelector(".sd-gm-dbt").insertBefore(vb, dk.querySelector(".sd-gm-db.r"));
      vb.onclick = () => { const d = vDescOf(p); if (!d) return; vRun(d, { out: dk.querySelector(".sd-gm-dh"), btn: vb }).then(r => { if (r && r.j >= 0) setTimeout(() => fly(r.j === 0 ? 1 : -1), 1400) }) };
      card.addEventListener("keydown", e => { if (e.key === "ArrowLeft") { e.preventDefault(); e.stopPropagation(); answer(1) } else if (e.key === "ArrowRight") { e.preventDefault(); e.stopPropagation(); answer(0) } });
      card.addEventListener("pointerdown", e => {
        if (e.button) return; const sx = e.clientX; let dx = 0; card.setPointerCapture(e.pointerId); card.style.transition = "none";
        const mv = ev => { dx = ev.clientX - sx; card.style.transform = `translateX(${dx}px) rotate(${dx / 18}deg)`; card.classList.toggle("tl", dx < -40); card.classList.toggle("tr", dx > 40) };
        const up = () => { card.removeEventListener("pointermove", mv); card.removeEventListener("pointerup", up); card.removeEventListener("pointercancel", up); card.classList.remove("tl", "tr");
          if (Math.abs(dx) > 90) answer(dx > 0 ? 0 : 1); else { card.style.transition = "transform .25s"; card.style.transform = "" } };
        card.addEventListener("pointermove", mv); card.addEventListener("pointerup", up); card.addEventListener("pointercancel", up);
      });
    }
    show();
  }

  /* --- 2.5 «Собери предложение»: объёмные кирпичики --- */
  const BRK = ["#F6B73C", "#6FB7F2", "#8FD17D", "#F48FA8", "#B59AF2", "#F7A46B", "#5FCDBB", "#E3C567"];
  function mBricks(g) {
    const ex = g.el, box = content(ex); ex.classList.add("gm-bricks");
    ex.querySelectorAll(".ia-chip").forEach(c => { if (c.closest(".ia-bank")) return; c.style.setProperty("--bc", BRK[(+c.dataset.k || 0) % BRK.length]) });
    if (box._gmBo) return;
    box._gmBo = new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(nd => {
      if (nd.nodeType !== 1 || !nd.classList.contains("ia-chip") || RM) return;
      nd.classList.remove("gm-drop"); void nd.offsetWidth; nd.classList.add("gm-drop"); setTimeout(() => nd.classList.remove("gm-drop"), 500) })));
    box._gmBo.observe(box, { childList: true, subtree: true });
  }

  /* --- 2.7 и 3.1: мессенджер --- */
  function speak(s) { try { const u = new SpeechSynthesisUtterance(s); u.lang = "de-DE"; u.rate = .95; speechSynthesis.cancel(); speechSynthesis.speak(u) } catch (e) { } }
  function mChat(g) {
    g.el.classList.add("gm-chatx");
    g.el.querySelectorAll(".it>p").forEach(p => {
      if (p.dataset.gm === "chat" || !p.querySelector("br") || !p.querySelector(".gap")) return;
      const lines = [[]]; [...p.childNodes].forEach(nd => { if (nd.nodeName === "BR") lines.push([]); else lines[lines.length - 1].push(nd) });
      const L = lines.filter(l => l.some(nd => nd.nodeType === 1 || nd.data.trim()));
      const out = document.createDocumentFragment(); let num = p.querySelector(":scope>.n"), meTask = null;
      const bubble = (cls) => { const b = document.createElement("span"); b.className = "sd-gm-msg " + cls; return b };
      const strip = l => { const f = l.find(nd => nd.nodeType === 3 && nd.data.trim()); if (f) f.data = f.data.replace(/^\s*[—–-]\s*/, "") };
      L.forEach(l => {
        const hasGap = l.some(nd => nd.nodeType === 1 && (nd.matches(".gap") || nd.querySelector(".gap")));
        const hasHint = l.some(nd => nd.nodeType === 1 && nd.matches(".hint"));
        const t = l.map(nd => nd.textContent).join("").trim();
        if (hasGap) { const b = meTask || bubble("me"); meTask = null; strip(l); l.forEach(nd => { if (nd !== num) b.appendChild(nd) }); out.appendChild(b) }
        else if (hasHint) { const b = bubble("me task"); l.forEach(nd => { if (nd === num) return; if (nd.nodeType === 3) { const s = nd.data.trim().replace(/:$/, ""); if (s) { const w = document.createElement("span"); w.className = "sd-gm-who"; w.textContent = s; b.appendChild(w) } } else b.appendChild(nd) }); meTask = b }
        else if (/→\s*$/.test(t)) { const k = document.createElement("span"); k.className = "sd-gm-kw"; l.forEach(nd => { if (nd !== num) k.appendChild(nd) }); out.appendChild(k) }
        else {
          const b = bubble("them"); strip(l); l.forEach(nd => { if (nd !== num) b.appendChild(nd) });
          const f = [...b.childNodes].find(nd => nd.nodeType === 3 && nd.data.trim()), mm = f && f.data.match(/^\s*([A-ZÄÖÜ][\wäöüß.]*(?:\s[A-ZÄÖÜ][\wäöüß.]*)?):\s*/);
          if (mm) { f.data = f.data.slice(mm[0].length); const w = document.createElement("span"); w.className = "sd-gm-who"; w.textContent = mm[1]; b.insertBefore(w, b.firstChild) }
          const sb = document.createElement("button"); sb.type = "button"; sb.className = "sd-gm-say"; sb.textContent = "🔊"; sb.title = T.say;
          sb.onclick = ev => { ev.stopPropagation(); const c = b.cloneNode(true); c.querySelectorAll(".sd-gm-who,.sd-gm-say").forEach(x => x.remove()); speak(txt(c)) };
          b.appendChild(sb); out.appendChild(b);
        }
      });
      if (meTask) out.appendChild(meTask);
      const kw = out.querySelector(".sd-gm-kw"); if (num && kw) kw.insertBefore(num, kw.firstChild);
      [...p.childNodes].forEach(nd => { if (nd !== num) nd.remove() });
      p.appendChild(out); p.dataset.gm = "chat"; p.classList.add("gm-chat");
    });
  }

  /* --- 3.4 картинка: камера медленно ездит по сцене --- */
  function mPic(g) {
    g.el.querySelectorAll(".pic img").forEach(im => {
      if (im.parentElement.classList.contains("sd-gm-kb")) return;
      const w = document.createElement("span"); w.className = "sd-gm-kb"; im.parentElement.insertBefore(w, im); w.appendChild(im);
      w.onclick = () => w.classList.toggle("stop");
    });
  }

  /* --- 3.6, 3.7, 3.9: запись голоса --- */
  const RECS = [];
  function recStopAll() { RECS.forEach(r => { try { r() } catch (e) { } }); RECS.length = 0 }
  function mRec(g) {
    const ex = g.el, box = content(ex); if (box.querySelector(".sd-gm-rec") || !(navigator.mediaDevices && window.MediaRecorder)) return;
    const goal = g.num === "3.7";
    const w = document.createElement("div"); w.className = "sd-gm-rec";
    w.innerHTML = `<button type="button" class="sd-gm-mic" aria-label="${esc(T.rec)}"><svg viewBox="0 0 80 80" aria-hidden="true"><circle cx="40" cy="40" r="35" fill="none" stroke="#F3E3C2" stroke-width="6"/>` +
      `<circle class="sd-gm-ra" cx="40" cy="40" r="35" fill="none" stroke="#3FA35B" stroke-width="6" stroke-linecap="round" stroke-dasharray="0 220" transform="rotate(-90 40 40)"/></svg><span>🎙️</span></button>` +
      `<div class="sd-gm-rmid"><b class="sd-gm-rl">${esc(T.rec)}</b><canvas width="360" height="54"></canvas><span class="sd-gm-rt">0:00${goal ? " · " + esc(T.goal) : ""}</span></div><div class="sd-gm-takes"></div>`;
    box.appendChild(w);
    const mic = w.querySelector(".sd-gm-mic"), cv = w.querySelector("canvas"), cx = cv.getContext("2d"), rt = w.querySelector(".sd-gm-rt"), ra = w.querySelector(".sd-gm-ra"), lb = w.querySelector(".sd-gm-rl");
    let st = null, nTake = 0;
    const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
    function stop() { if (!st) return; const s = st; st = null; cancelAnimationFrame(s.raf); clearInterval(s.iv); try { s.mr.state !== "inactive" && s.mr.stop() } catch (e) { } try { s.ac.close() } catch (e) { } w.classList.remove("on"); lb.textContent = T.rec }
    mic.onclick = async () => {
      if (st) return stop();
      let stream; try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }) } catch (e) { rt.textContent = T.noMic; return }
      const mr = new MediaRecorder(stream), ch = [], t0 = Date.now(); let ac = null, an = null;
      try { ac = new (window.AudioContext || window.webkitAudioContext)(); an = ac.createAnalyser(); an.fftSize = 1024; ac.createMediaStreamSource(stream).connect(an) } catch (e) { }
      mr.ondataavailable = e => { if (e.data && e.data.size) ch.push(e.data) };
      mr.onstop = () => { stream.getTracks().forEach(t => t.stop()); if (!ch.length) return; const sec = (Date.now() - t0) / 1000, url = URL.createObjectURL(new Blob(ch, { type: mr.mimeType || "audio/webm" }));
        const d = document.createElement("div"); d.className = "sd-gm-take"; d.innerHTML = `<span>${esc(T.take)} ${++nTake} · ${fmt(sec)}</span><audio controls preload="metadata" src="${url}"></audio>`;
        const tk = w.querySelector(".sd-gm-takes"); tk.insertBefore(d, tk.firstChild); while (tk.children.length > 3) tk.lastChild.remove() };
      mr.start(250); w.classList.add("on"); lb.textContent = T.recStop;
      const buf = an ? new Uint8Array(an.fftSize) : null;
      const draw = () => { cx.clearRect(0, 0, cv.width, cv.height); if (an) { an.getByteTimeDomainData(buf); cx.beginPath(); cx.lineWidth = 2.4; cx.strokeStyle = "#D9577A";
        for (let i = 0; i < buf.length; i += 8) { const x = i / buf.length * cv.width, y = buf[i] / 255 * cv.height; i ? cx.lineTo(x, y) : cx.moveTo(x, y) } cx.stroke() } if (st) st.raf = requestAnimationFrame(draw) };
      st = { mr, ac, raf: 0, iv: 0 }; draw();
      st.iv = setInterval(() => { const s = (Date.now() - t0) / 1000; rt.textContent = fmt(s) + (goal ? " · " + T.goal : "");
        const p = Math.min(1, s / 60); ra.setAttribute("stroke-dasharray", `${(220 * p).toFixed(1)} 220`); ra.setAttribute("stroke", !goal ? "#3FA35B" : s < 40 ? "#E39A2D" : s <= 60 ? "#3FA35B" : "#D9577A");
        if (s > 180) stop() }, 200);
    };
    RECS.push(stop);
  }

  /* --- 3.10: термометр вместо кнопок 1–5 --- */
  function mGauge(g) {
    g.el.querySelectorAll(".ia-pick").forEach(pk => {
      const opts = [...pk.querySelectorAll(".ia-opt")]; if (opts.length !== 5 || !opts.every((o, i) => txt(o) === String(i + 1))) return;
      g.el.classList.add("gm-gaugex");
      let gg = pk.nextElementSibling; if (!gg || !gg.classList.contains("sd-gm-gauge")) {
        gg = document.createElement("span"); gg.className = "sd-gm-gauge";
        gg.innerHTML = `<span class="sd-gm-ge">${esc(T.agree[0])}</span><span class="sd-gm-gt"><span class="sd-gm-gf"></span>${opts.map((o, i) => `<button type="button" class="sd-gm-gs" data-j="${i}">${i + 1}</button>`).join("")}</span><span class="sd-gm-gb"></span><span class="sd-gm-ge">${esc(T.agree[1])}</span>`;
        pk.parentNode.insertBefore(gg, pk.nextSibling);
      }
      const paint = () => { const j = opts.findIndex(o => o.classList.contains("on")); gg.style.setProperty("--lv", j < 0 ? 0 : (j + 1) / 5); gg.style.setProperty("--hue", j < 0 ? 210 : 210 - j * 50);
        gg.querySelectorAll(".sd-gm-gs").forEach((b, i) => b.classList.toggle("on", i === j)); gg.classList.toggle("set", j >= 0) };
      gg.querySelectorAll(".sd-gm-gs").forEach(b => b.onclick = () => { const j = +b.dataset.j; if (!opts[j].classList.contains("on")) opts[j].click(); paint(); upd() });
      paint();
    });
  }

  /* --- 3.11 дебаты: весы --- */
  function mScales(g) {
    const ex = g.el, box = content(ex), rd = box.querySelector(".reading"); if (!rd) return;
    const s = txt(rd), mine = /ПРОТИВ|ПРОТИ\b|ПРОТИ:|CONTRA|DAGEGEN/i.test(s.split(/Ты:|Ти:/).pop()) ? "con" : "pro";
    let sc = box.querySelector(".sd-gm-scales");
    if (!sc) {
      sc = document.createElement("div"); sc.className = "sd-gm-scales " + mine;
      sc.innerHTML = `<svg viewBox="0 0 320 150" aria-hidden="true"><path d="M160 30 L160 138 M120 140 L200 140" stroke="#8A6A3A" stroke-width="6" stroke-linecap="round"/>` +
        `<g class="sd-gm-beam"><path d="M48 34 L272 34" stroke="#8A6A3A" stroke-width="6" stroke-linecap="round"/><circle cx="160" cy="34" r="7" fill="#E39A2D"/>` +
        `<g class="sd-gm-pan l"><path d="M48 34 L28 92 M48 34 L68 92" stroke="#B9A37A" stroke-width="2"/><path d="M14 92 Q48 112 82 92Z" fill="#F7E7C6" stroke="#B9A37A" stroke-width="2"/><g class="w"></g><text x="48" y="128" text-anchor="middle">${esc(T.pro)}</text></g>` +
        `<g class="sd-gm-pan r"><path d="M272 34 L252 92 M272 34 L292 92" stroke="#B9A37A" stroke-width="2"/><path d="M238 92 Q272 112 306 92Z" fill="#F7E7C6" stroke="#B9A37A" stroke-width="2"/><g class="w"></g><text x="272" y="128" text-anchor="middle">${esc(T.con)}</text></g></g></svg>` +
        `<span class="sd-gm-side">👉 ${esc(T.side)}: <b>${esc(mine === "pro" ? T.pro : T.con)}</b></span>`;
      rd.parentNode.insertBefore(sc, rd.nextSibling);
    }
    const ps = [...box.querySelectorAll(".it>p")];
    const paint = () => {
      const n = ps.filter((p, i) => S.said[g.i + "." + i]).length, my = n, other = 1.5, tilt = Math.max(-14, Math.min(14, (my - other) * 7)) * (mine === "pro" ? -1 : 1);
      const bm = sc.querySelector(".sd-gm-beam"); bm.style.transform = `rotate(${tilt}deg)`;
      sc.querySelectorAll(".sd-gm-pan").forEach(pn => { pn.style.transform = `rotate(${-tilt}deg)`; const isMine = pn.classList.contains(mine === "pro" ? "l" : "r"), cnt = isMine ? my : 1, x0 = pn.classList.contains("l") ? 48 : 272;
        pn.querySelector(".w").innerHTML = [...Array(cnt)].map((_, k) => `<rect x="${x0 - 22 + k * 15}" y="${78 - (k % 2) * 3}" width="13" height="13" rx="3" fill="${isMine ? CONF[k % CONF.length] : "#C9BFAE"}"/>`).join("") });
      sc.classList.toggle("win", my >= 3);
    };
    ps.forEach((p, i) => {
      let b = p.querySelector(".sd-gm-said"); if (!b) { b = document.createElement("button"); b.type = "button"; b.className = "sd-gm-said"; p.appendChild(b) }
      const k = g.i + "." + i, set = () => { b.textContent = S.said[k] ? "✓ " + T.said : "○ " + T.said; b.classList.toggle("on", !!S.said[k]); b.setAttribute("aria-pressed", !!S.said[k]) };
      b.onclick = () => { if (S.said[k]) delete S.said[k]; else S.said[k] = 1; save(); gmPush(); set(); paint(); if (S.said[k] && ps.every((q, j) => S.said[g.i + "." + j])) burst(sc, 22) };
      set();
    });
    paint();
  }

  /* =================== вместе: Sprich Meet и урок без видео (mn.js, HANDOFF §72) ===================
     Состояние игрового режима {on, cur, done, said, flip, dk} уходит собеседнику событием «gm:send» → mn.js {op: "gm", st};
     ответы в упражнениях (пропуски, выбор, пары, кирпичики…) идут как раньше — слоем interact.py ({op: "ia"}).
     При связи преподаватель спрашивает состояние ученика ({q: 1}) и переходит туда же; дальше ведёт тот, кто нажал. */
  let gmT = 0;
  function gmPush(force) {
    if (!GAME_OK || (!force && Date.now() < QUIET)) return;
    clearTimeout(gmT); gmT = setTimeout(() => { try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { st: { on: ON, cur, ck: (G[cur] && G[cur].ck) || 0, done: S.done, said: S.said, flip: S.flip || [], dk: S.dk || {}, t: Date.now() } } })) } catch (e) { } }, force ? 0 : 80);
  }
  const okMap = o => { const r = {}; if (o && typeof o === "object" && !Array.isArray(o)) Object.keys(o).slice(0, 200).forEach(k => { if (/^[\w.]{1,12}$/.test(k) && (typeof o[k] === "number" || o[k] === 1 || o[k] === true)) r[k] = o[k] }); return r };
  function applySt(st) {
    if (!st || typeof st !== "object" || !GAME_OK) return; QUIET = Date.now() + 700;
    S.done = okMap(st.done); S.said = okMap(st.said); S.flip = Array.isArray(st.flip) ? st.flip.filter(x => Number.isInteger(x)).slice(0, 40) : []; S.dk = okMap(st.dk); save();
    const c = Number.isInteger(st.cur) && st.cur >= 0 && st.cur < N ? st.cur : cur;
    const ck = Number.isInteger(st.ck) && st.ck >= 0 && st.ck < 40 ? st.ck : 0; S.ck = S.ck || {}; S.ck[c] = ck; save();
    if (!!st.on !== ON) { cur = c; setMode(!!st.on, true) }
    else if (ON && c !== cur) go(c);
    else if (ON) { mech(G[cur]); if (G[cur].cks && G[cur].ck !== ck) ckGo(ck, false); upd(); if (MENU) { menuClose() } }
  }
  document.addEventListener("gm:recv", e => {
    const m = e.detail || {}; if (m.role) ROLE = m.role;
    if (m.q) { if (ROLE !== "t") gmPush(true); return }
    if (m.st) applySt(m.st);
    if (m.va) vShowRemote(m.va);
  });
  document.addEventListener("gm:link", e => { const r = e.detail && e.detail.role; if (r) ROLE = r;
    if (ROLE === "t") try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { q: 1 } })) } catch (x) { } else gmPush(true) });

  /* =================== 🎤 Ответить голосом (HANDOFF §72) ===================
     У каждого пункта — 🎤: ученик говорит ответ, распознанное встаёт в упражнение (пропуск, выбор, пара, место, кирпичики) через слой interact.py
     (значит, и у собеседника в Meet) и сравнивается с ключом урока (check.json через window.siteLX из site.js).
     Ответ и пояснение из ключа — только после сданной домашки или преподавателю (как «🔑 Ключ»); до неё — ✓ / ✗.
     Распознавание: речь браузера (Chrome, Edge, Safari); нет её или сбой сети — Whisper прямо в браузере (words/pron-worker.js, как 🎤 в Тренажёре). */
  const VT = {
    ru: { btn: "Ответить голосом", listen: "Слушаю… говори", none: "Не расслышал — нажми 🎤 и скажи ещё раз", nomic: "Нет доступа к микрофону — разреши его в браузере",
      unsup: "Этот браузер не умеет распознавать речь — открой урок в Chrome, Edge или Safari", load: p => `Загружаю распознавание речи${p ? " · " + p + "%" : "…"}`, work: "Распознаю…",
      ok: "✓ Верно", near: "✗ Почти — проверь окончания и порядок слов", near1: "✗ Почти — проверь окончание", bad: "✗ Неверно", right: "Правильно:", sample: "Образец:", lock: "🔒 ответ и пояснение — после домашки",
      nofit: "Не нашёл в ответе ни одного варианта — скажи ещё раз", nokey: "", stu: "ученик",
      nearE: "≈ Почти — проверь отмеченное (окончание)", nearO: "≈ Почти — проверь порядок слов", badZ: "✗ Есть ошибка — отмечено красным", ord: "другой порядок слов — тоже верно",
      alt: "так тоже верно", fix: "Исправь:", miss: "пропущено", extra: "лишнее", order: "порядок слов", mvT: "не на своём месте" },
    uk: { btn: "Відповісти голосом", listen: "Слухаю… говори", none: "Не розчув — натисни 🎤 і скажи ще раз", nomic: "Немає доступу до мікрофона — дозволь його в браузері",
      unsup: "Цей браузер не вміє розпізнавати мову — відкрий урок у Chrome, Edge чи Safari", load: p => `Завантажую розпізнавання мови${p ? " · " + p + "%" : "…"}`, work: "Розпізнаю…",
      ok: "✓ Правильно", near: "✗ Майже — перевір закінчення і порядок слів", near1: "✗ Майже — перевір закінчення", bad: "✗ Неправильно", right: "Правильно:", sample: "Зразок:", lock: "🔒 відповідь і пояснення — після домашки",
      nofit: "Не знайшов у відповіді жодного варіанта — скажи ще раз", nokey: "", stu: "учень",
      nearE: "≈ Майже — перевір позначене (закінчення)", nearO: "≈ Майже — перевір порядок слів", badZ: "✗ Є помилка — позначено червоним", ord: "інший порядок слів — теж правильно",
      alt: "так теж правильно", fix: "Виправ:", miss: "пропущено", extra: "зайве", order: "порядок слів", mvT: "не на своєму місці" } };
  const VX = () => VT[lang()];
  const vn = s => String(s || "").toLowerCase().normalize("NFC").replace(/ß/g, "ss").replace(/[„“”"«»‚‘’'`´.,!?;:…()\[\]\-–—→]/g, " ").replace(/\s+/g, " ").trim();
  const LX = () => window.siteLX || null;
  let TEACH = false; const teachP = () => (LX() && LX().teacher ? Promise.resolve(LX().teacher()).then(v => { TEACH = !!v; return TEACH }) : Promise.resolve(false));
  const unlocked = () => TEACH || ROLE === "t" || !!(LX() && LX().unlocked && LX().unlocked());
  const EXS = () => [...page.querySelectorAll(":scope>.ex:not(.lx-ghost)")];
  const numOf = ex => txt(ex.querySelector("h2 .num"));
  const pickOf = p => { const k = p.querySelectorAll(".ia-pick"); if (k.length !== 1) return null; const o = [...k[0].querySelectorAll(".ia-opt")]; return o.length >= 2 && !o.every((x, i) => txt(x) === String(i + 1)) ? o : null };
  /* ключи упражнения → по пункту: {ans: [варианты], n: пояснение}; «да · 2. нет» (пары пунктов в одной строке) раскладываются */
  function keysOf(ex, count) {
    const E = LX() && LX().ex(numOf(ex)); if (!E || !Array.isArray(E.a)) return null;
    let A = E.a.map(x => ({ a: String(x.a || ""), alt: x.alt || [], n: x.n || "" }));
    if (E.m === "text" && A.length === 1 && count > 1) {                       // «1b, 2i, … Лишние: h — …; j — …» (половинки)
      const s = A[0].a, mm = [...s.matchAll(/(\d+)\s*([a-j])\b/g)], ex2 = {}, lm = s.split(/Лишние:|Зайві:/)[1] || "";
      lm.split(/;\s*(?=[a-j]\s+[—–-])/).forEach(z => { const q = z.trim().match(/^([a-j])\s+[—–-]\s+(.*)$/); if (q) ex2[q[1]] = q[2] });
      if (mm.length >= count) { const r = []; mm.forEach(x => { r[+x[1] - 1] = { a: x[2], alt: [], n: "" } }); r.extra = ex2; return r }
    }
    if (A.length < count && A.some(x => /\s·\s\d+\.\s/.test(x.a))) {
      const r = []; A.forEach(x => x.a.split(/\s·\s(?=\d+\.\s)/).forEach(y => r.push({ a: y.replace(/^\d+\.\s*/, ""), alt: [], n: x.n }))); A = r;
    }
    A.m = E.m; return A;
  }
  const answersOf = k => { const out = []; [k.a].concat(k.alt || []).forEach(x => String(x || "").split(/\s+\/\s+/).forEach(y => {
    y = y.replace(/\([^)]*\)/g, "").replace(/\s\+R\b.*$/, "").replace(/⬆.*$/, "").trim(); if (y) out.push(y) })); return out };
  function lev(a, b) { const d = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { let p = d[0]; d[0] = i;
    for (let j = 1; j <= b.length; j++) { const t = d[j]; d[j] = Math.min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] === b[j - 1] ? 0 : 1)); p = t } } return d[b.length] }
  function cmpSaid(said, k) {
    const a = vn(said), A = answersOf(k).map(vn).filter(Boolean); if (!A.length) return "open"; if (!a) return "bad";
    if (A.includes(a)) return "ok";
    const best = Math.min(...A.map(b => lev(a, b))); return best <= Math.max(2, Math.round(Math.min(a.length, 60) * .06)) ? "near" : "bad";
  }

  /* 12.12 (HANDOFF §75): ответ-предложение проверяет Sprich-Kern (sdcheck.js): равноценные варианты ключа (Вы → ihr / Sie, без dass, второй одинаковый глагол можно опустить),
     на слух одинаковые слова (ihm / im) и искажённые имена — не ошибка; окончания — «почти»; порядок слов — разборщик parse.js. Ошибки — по словам, подсказка — только там. */
  const vScript = (src, name) => new Promise(res => { if (window[name]) return res(window[name]);
    const sc = document.createElement("script"); sc.src = PBASE + src; sc.onload = () => res(window[name] || null); sc.onerror = () => res(null); document.head.appendChild(sc) });
  let CKp = null, PRp = null;
  const ckGet = () => CKp || (CKp = vScript("sdcheck.js?v=1", "sdCheck"));
  const prGet = () => PRp || (PRp = vScript("parse.js?v=2", "sdParse"));
  const srcOf = d => { const p = d.host.closest ? (d.host.matches && d.host.matches("p") ? d.host : d.host.closest("p")) : null; if (!p) return "";
    let s = ""; for (const nd of p.childNodes) { if (nd.nodeType === 1 && nd.tagName === "BR") break; if (nd.nodeType === 3 || (nd.nodeType === 1 && !nd.classList.contains("n"))) s += nd.textContent } return s };
  /* проверка порядка слов (разборщик грузится только когда нужен) → строка результата перерисовывается */
  function vFinish(out, said, J, who) {
    if (!J || !J.d || !J.d.pend || !window.sdCheck) return;
    prGet().then(P => window.sdCheck.order(J.d, P)).then(r => { if (!r || out._vaSaid !== said) return; vPaint(out, said, Object.assign({}, J, { res: r.res, d: r }), who) }).catch(() => { });
  }

  /* --- пункты упражнения: где 🎤 и что делать с распознанным --- */
  function vItems(ex) {
    const num = numOf(ex), it = ex.querySelector(".it"), D = [];
    if (!num) return D;
    const mt = ex.querySelector(".match");
    if (mt) { [...mt.querySelectorAll(".ia-ml")].forEach((l, i) => D.push({ kind: "match", host: l, i, m: mt })); return D }
    const ps = it ? [...it.querySelectorAll(":scope>p")] : [], E = LX() && LX().ex(num), part3 = /^3\./.test(num) || (E && (E.m === "open" || E.m === "text"));
    const items = ps.filter(p => p.querySelector(".n"));
    if (items.some(p => p.querySelector(".ia-pick") && !pickOf(p))) return D;          // шкала 1–5 (3.10) — мнение, ключа нет
    if (items.length && !(E && E.m === "text")) {                                    // по пункту: у каждого пункта своя механика (бывают смешанные, как DTZ 2.10)
      items.forEach((p, i) => {
        if (p.querySelector(".ia-build")) D.push({ kind: "build", host: p, i });
        else if (p.querySelector(".ia-slot")) D.push({ kind: "slot", host: p, i });
        else if (pickOf(p)) D.push({ kind: "pick", host: p, i, l1: /[а-яёіїєґ]/i.test(txt(p.querySelector(".ia-pick"))) });
        else { const gs = [...p.querySelectorAll(".gap.ia-w")];
          if (gs.length === 1 && !gs[0].classList.contains("l")) D.push({ kind: "gap", host: gs[0], i });
          else if (gs.length) D.push({ kind: "line", host: p, i });
          else if (part3) D.push({ kind: "open", host: p, i }) }
      });
      if (D.length) return D;
    }
    const loose = [...ex.querySelectorAll(".reading .gap.ia-w:not(.l), .it .gap.ia-w:not(.l)")];
    if (loose.length && !items.length) { loose.forEach((g, i) => D.push({ kind: "gap", host: g, i })); return D }
    if (ps.length && !items.length && ps.some(p => p.querySelector(".gap"))) { D.push({ kind: "text", host: it, i: 0, whole: 1 }); return D }   // 3.5: перевод целиком
    if (E && E.m === "text" && part3) { D.push({ kind: "text", host: it || ex.querySelector(".reading"), i: 0, whole: 1 }); return D }
    return D;
  }
  function vSetup(ex) {
    if (!ex || ex.classList.contains("lx-ghost")) return;
    const D = vItems(ex); ex._va = D;
    D.forEach(d => {
      let b = d.whole ? d.host.parentNode.querySelector(":scope>.sd-va-x .sd-va-b") : d.kind === "gap" ? (d.host.nextElementSibling && d.host.nextElementSibling.classList.contains("sd-va-b") ? d.host.nextElementSibling : null) : d.host.querySelector(".sd-va-b");
      if (!b) {
        b = document.createElement("button"); b.type = "button"; b.className = "sd-va-b"; b.textContent = "🎤"; b.title = VX().btn; b.setAttribute("aria-label", VX().btn);
        if (d.whole) { const w = document.createElement("div"); w.className = "sd-va-x"; w.appendChild(b); d.host.parentNode.insertBefore(w, d.host.nextSibling) }
        else if (d.kind === "gap") d.host.parentNode.insertBefore(b, d.host.nextSibling);
        else if (d.kind === "line") { const g = d.host.querySelector(".gap"); g.parentNode.insertBefore(b, g.nextSibling) }
        else d.host.appendChild(b);
      }
      d.btn = b;
      b.onclick = e => { e.preventDefault(); e.stopPropagation(); vRun(d) };
      b.onpointerdown = e => e.stopPropagation();
    });
    const keep = new Set(D.map(d => d.btn));                                    // ключи пришли позже — пункты могли стать другими: лишние 🎤 убираем
    ex.querySelectorAll(".sd-va-b").forEach(b => { if (keep.has(b) || b.classList.contains("sd-gm-dmic")) return; const x = b.closest(".sd-va-x"), r = b.nextElementSibling;
      if (r && r.classList.contains("sd-va-r")) r.remove(); if (x) x.remove(); else b.remove() });
    const R = ex._vaRes || {};                                                  // ↺ или изменения собеседника перестроили упражнение — строки результата возвращаем
    D.forEach(d => { const q = R[d.i]; if (!q) return; const o = vOut(d); if (o.innerHTML) return; const J = judge(d, q.said, { chosen: q.chosen || null }); vPaint(o, q.said, J, q.who); vFinish(o, q.said, J, q.who) });
    if (!ex._vaRs) { ex._vaRs = 1; ex.addEventListener("click", e => { if (e.target.closest && e.target.closest(".ia-reset")) ex._vaRes = {} }, true) }
  }
  function vOut(d, o) {
    if (o && o.out) return o.out;
    const host = d.whole ? d.btn.parentNode : d.kind === "gap" ? d.btn : d.btn;
    let r = d.whole ? host.querySelector(".sd-va-r") : host.nextElementSibling && host.nextElementSibling.classList.contains("sd-va-r") ? host.nextElementSibling : null;
    if (!r) { r = document.createElement("span"); r.className = "sd-va-r"; host.parentNode.insertBefore(r, d.whole ? null : host.nextSibling); if (d.whole) host.appendChild(r) }
    return r;
  }
  function vDescOf(p) { const ex = p.closest(".ex"); if (!ex) return null; if (!ex._va) vSetup(ex); return (ex._va || []).find(d => d.host === p) || null }

  /* --- распознавание --- */
  const SRC = window.SpeechRecognition || window.webkitSpeechRecognition;
  let VCUR = null, useW = LSg("sd_va_w") === "1";
  const srLang = l => ({ de: "de-DE", en: "en-US", ru: "ru-RU", uk: "uk-UA" })[l] || "de-DE";
  function listenSR(l, onInt) {
    return new Promise(res => {
      let r; try { r = new SRC() } catch (e) { return res({ err: "unsup" }) }
      r.lang = srLang(l); r.interimResults = true; r.maxAlternatives = 3; r.continuous = false;
      let fin = null, done = false; const end = v => { if (done) return; done = true; clearTimeout(to); VCUR = null; res(v) };
      r.onresult = e => { let t = ""; for (let i = e.resultIndex; i < e.results.length; i++) { const x = e.results[i]; if (x.isFinal) fin = { text: x[0].transcript, alts: [...x].map(a => a.transcript) }; else t += x[0].transcript } if (t && onInt) onInt(t) };
      r.onerror = e => end({ err: e.error || "err" });
      r.onend = () => end(fin || { err: "no-speech" });
      const to = setTimeout(() => { try { r.stop() } catch (e) { } }, 15000);
      VCUR = { stop: () => { try { r.stop() } catch (e) { } } };
      try { r.start() } catch (e) { end({ err: "start" }) }
    });
  }
  let WK = null, wid = 0; const wwait = {}; let wprog = null;
  function wworker() {
    if (WK) return WK;
    try { WK = new Worker(PBASE + "words/pron-worker.js?v=1", { type: "module" }) } catch (e) { WK = null; return null }
    WK.onmessage = ({ data }) => { if (data.type === "progress") { wprog = data; if (wwait.prog) wwait.prog() } else if (data.type === "res" && wwait[data.id]) { wwait[data.id](data); delete wwait[data.id] }
      else if (data.type === "error") { Object.keys(wwait).forEach(k => { if (k !== "prog") { wwait[k]({ err: data.msg }); delete wwait[k] } }); WK = null } };
    WK.postMessage({ type: "load" }); return WK;
  }
  async function listenW(l, onInt, onProg) {
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC || !window.Worker || !navigator.mediaDevices) return { err: "unsup" };
    let stream; try { stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, channelCount: 1 } }) } catch (e) { return { err: "not-allowed" } }
    wworker(); const ac = new AC(); if (ac.state === "suspended") try { await ac.resume() } catch (e) { }
    const src = ac.createMediaStreamSource(stream), pr = ac.createScriptProcessor(4096, 1, 1), mute = ac.createGain(); mute.gain.value = 0;
    const parts = [], t0 = performance.now(); let floor = 0, nf = 0, sp = false, last = 0, stop = null;
    const done = new Promise(r => { stop = r });
    pr.onaudioprocess = e => { const x = e.inputBuffer.getChannelData(0); parts.push(new Float32Array(x)); let s = 0; for (let i = 0; i < x.length; i++) s += x[i] * x[i];
      const rms = Math.sqrt(s / x.length), now = performance.now() - t0; if (now < 300) { floor = (floor * nf + rms) / (++nf); return }
      if (rms > Math.max(.015, floor * 3)) { sp = true; last = now } if ((sp && now - last > 1100) || now > 14000 || (!sp && now > 6000)) stop() };
    src.connect(pr); pr.connect(mute); mute.connect(ac.destination);
    VCUR = { stop: () => stop() }; await done; VCUR = null;
    try { pr.disconnect(); src.disconnect(); mute.disconnect() } catch (e) { } stream.getTracks().forEach(t => t.stop()); const sr = ac.sampleRate; try { ac.close() } catch (e) { }
    if (!sp) return { err: "no-speech" };
    let n = 0; parts.forEach(p => n += p.length); const all = new Float32Array(n); let o = 0; parts.forEach(p => { all.set(p, o); o += p.length });
    let audio = all; if (sr !== 16000) { const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext, len = Math.ceil(all.length * 16000 / sr), oc = new OAC(1, len, 16000), b = oc.createBuffer(1, all.length, sr);
      b.getChannelData(0).set(all); const s = oc.createBufferSource(); s.buffer = b; s.connect(oc.destination); s.start(); audio = (await oc.startRendering()).getChannelData(0).slice() }
    if (onProg) { wwait.prog = () => onProg(wprog && wprog.total ? Math.round(100 * wprog.loaded / wprog.total) : 0); onProg(0) }
    const id = ++wid, res = await new Promise(ok => { wwait[id] = ok; const w = wworker(); if (!w) ok({ err: "unsup" }); else w.postMessage({ type: "run", id, audio, lang: l, chunks: [], vars: [] }) });
    delete wwait.prog; return res.err ? { err: res.err } : { text: res.hyp || "", alts: [] };
  }
  async function listen(l, onInt, onProg, onRec) {
    if (SRC && !useW) { const r = await listenSR(l, onInt);
      if (r.err === "network" || r.err === "service-not-allowed" || r.err === "language-not-supported" || r.err === "unsup") { useW = true; LSs("sd_va_w", "1"); onRec && onRec(); return listenW(l, onInt, onProg) }
      return r }
    return listenW(l, onInt, onProg);
  }

  /* --- распознанное → в упражнение --- */
  const cap = s => s ? s[0].toUpperCase() + s.slice(1) : s;
  function setGap(g, s) { if (!g) return; g.textContent = s; try { g.dispatchEvent(new Event("input", { bubbles: true })) } catch (e) { } }
  function words(s) { return vn(s).split(" ").filter(Boolean) }
  function findSeq(hay, needle, from) { for (let i = from || 0; i + needle.length <= hay.length; i++) if (needle.every((w, j) => hay[i + j] === w)) return i; return -1 }
  function apply(d, said, alts) {
    const ex = d.host.closest(".ex");
    if (d.kind === "gap") { setGap(d.host, said.trim()); return {} }
    if (d.kind === "line") { const g = d.host.querySelector(".gap.ia-w"); const k = d.keys && d.keys[d.i], end = k && /\?\s*$/.test(k.a) ? "?" : k && /!\s*$/.test(k.a) ? "!" : ".";
      setGap(g, cap(said.trim().replace(/[.!?]+$/, "")) + end); return {} }
    if (d.kind === "text") { const g = (d.host.querySelector && d.host.querySelector(".gap.ia-w")) || null; if (g) setGap(g, cap(said.trim())); return {} }
    if (d.kind === "pick") {
      const opts = pickOf(d.host) || [], cands = [said].concat(alts || []).map(words);
      for (const W of cands) { const hit = opts.map((o, j) => ({ j, w: words(txt(o)) })).filter(x => x.w.length && findSeq(W, x.w) >= 0);
        if (hit.length === 1 || (hit.length > 1 && hit.sort((a, b) => b.w.length - a.w.length)[0].w.length > hit[1].w.length)) { const j = hit[0].j; if (!opts[j].classList.contains("on")) opts[j].click(); return { j, chosen: txt(opts[j]) } } }
      return { nofit: 1 };
    }
    if (d.kind === "slot") {
      const p = d.host, sl = [...p.querySelectorAll(".ia-slot")], put = p.querySelector(".put"), word = put ? txt(put) : "", W = words(said);
      const sent = si => { let s = ""; let after = !put; [...p.childNodes].forEach(nd => { if (nd.nodeType === 1 && (nd.classList.contains("n") || nd.classList.contains("sd-va-b") || nd.classList.contains("sd-va-r"))) return;
        if (nd === put) { after = false; return } if (nd.nodeType === 1 && nd.classList.contains("ia-slot")) { if (sl.indexOf(nd) === si) s += " " + word + " "; return }
        let t = nd.textContent; if (!after && /→/.test(t)) { t = t.slice(t.indexOf("→") + 1); after = true } if (after) s += t }); return words(s) };
      const sc = sl.map((_, si) => { const c = sent(si); return lev(W.join(" "), c.join(" ")) }), mn = Math.min(...sc), si = sc.indexOf(mn);
      if (sc.filter(x => x === mn).length > 1 || mn > Math.max(6, W.join(" ").length * .35)) return { nofit: 1 };
      if (!sl[si].classList.contains("ia-c")) sl[si].click(); return { j: si, chosen: sl[si].dataset.lab || String(si + 1) };
    }
    if (d.kind === "build") {
      const p = d.host, chips = [...p.querySelectorAll(".ia-chip")], W = words(said), used = [], pos = chips.map(c => { const w = words(c.textContent);
        let i = -1, f = 0; while ((i = findSeq(W, w, f)) >= 0 && used.some(u => i < u[1] && i + w.length > u[0])) f = i + 1; if (i >= 0) used.push([i, i + w.length]); return i });
      if (pos.some(x => x < 0)) return {};
      const build = p.querySelector(".ia-build"); [...build.querySelectorAll(".ia-chip")].forEach(c => c.click());
      chips.map((c, k) => [c, pos[k]]).sort((a, b) => a[1] - b[1]).forEach(([c]) => { const fresh = [...p.querySelectorAll(".ia-chip")].find(x => x.dataset.k === c.dataset.k); if (fresh) fresh.click() });
      return {};
    }
    if (d.kind === "match") {
      const R = [...d.m.querySelectorAll(".ia-mr")], W = words(said), Lw = new Set(words(txt(d.host)));
      const sc = R.map(r => { const w = words(txt(r)).filter(x => !/^[a-j]$/.test(x) && !Lw.has(x)); const hit = w.filter(x => W.includes(x)).length; return { r, s: w.length ? hit / w.length : 0, hit } })
        .sort((a, b) => b.s - a.s || b.hit - a.hit);
      if (!sc.length || sc[0].s < .6 || (sc[1] && sc[1].s === sc[0].s && sc[1].hit === sc[0].hit)) return { nofit: 1 };
      const r = sc[0].r, lab = txt(r.querySelector(".n")).replace(/[.)]$/, "");
      if (!(d.host.classList.contains("ia-c") && r.classList.contains("ia-c") && d.host.style.getPropertyValue("--ia-bd") === r.style.getPropertyValue("--ia-bd"))) { d.host.click(); r.click() }
      return { chosen: lab };
    }
    return {};
  }
  /* --- проверка по ключу и строка результата --- */
  function judge(d, said, ap) {
    const ex = d.host.closest(".ex"), cnt = (ex._va || []).length, K = keysOf(ex, cnt); d.keys = K; const k = K ? K[d.i] : null;
    if (d.kind === "open" || d.kind === "text" || (K && K.m === "open")) { const smp = !K ? "" : K.length === cnt && k ? answersOf(k).join(" / ") : K.map(x => x.a).join(" "); return { res: "open", key: smp, n: "" } }
    if (!k) return { res: "", key: "", n: "" };
    let res, n = k.n || "";
    if (d.kind === "pick" || d.kind === "slot") res = ap.chosen ? (vn(ap.chosen) === vn(k.a) ? "ok" : "bad") : "bad";
    else if (d.kind === "match") { res = ap.chosen ? (ap.chosen === k.a.trim() ? "ok" : "bad") : "bad"; if (res === "bad" && K.extra && K.extra[ap.chosen]) n = ap.chosen + " — " + K.extra[ap.chosen] }
    else if (window.sdCheck && (d.kind === "gap" || d.kind === "line" || d.kind === "build")) {
      const tl = (LX() && LX().tl && LX().tl()) || "de", r = window.sdCheck.cmp(said, answersOf(k), { tl, voice: true, src: srcOf(d) });
      if (r.res === "open") res = cmpSaid(said, k);
      else return { res: r.res, key: r.best || answersOf(k)[0] || "", n, d: r };
    }
    else res = cmpSaid(said, k);
    const key = d.kind === "match" ? k.a : d.kind === "slot" ? k.a : answersOf(k).join(" / ");
    return { res, key, n };
  }
  function vPaint(out, said, J, who) {
    if (J && J.d && window.sdCheck) return vPaintD(out, said, J, who);
    const t = VX(), U = unlocked(), cls = J.res || "open";
    out._vaSaid = said;
    let h = `<span class="sd-va-s">${who ? "👤 " : "🎤 "}«${esc(said)}»</span>`;
    if (J.res === "ok") h += ` <b class="sd-va-v ok">${esc(t.ok)}</b>`;
    else if (J.res === "near" || J.res === "bad") h += ` <b class="sd-va-v bad">${esc(J.res === "near" ? (/\s/.test(said.trim()) ? t.near : t.near1) : t.bad)}</b>`;
    if (J.res && J.res !== "ok") {
      if (U) { if (J.key) h += `<span class="sd-va-k">${esc(J.res === "open" ? t.sample : t.right)} <b lang="de">${esc(J.key)}</b></span>`; if (J.n && J.res !== "open") h += `<span class="sd-va-n">💡 ${esc(J.n)}</span>` }
      else if (J.key || J.n) h += `<span class="sd-va-l">${esc(t.lock)}</span>`;
    }
    out.className = (out.classList.contains("sd-gm-dh") ? "sd-gm-dh " : "") + "sd-va-r " + cls; out.innerHTML = h;
  }
  /* ответ по словам: красное — ошибка, жёлтое — окончание / опечатка, пунктир — не на месте, ‸ — пропущено; подсказка — только к этим местам */
  /* 💡 пояснение ключа — только если оно про то место, где ошибка (слово ошибки или исправления есть в пояснении) */
  function noteFits(n, r) {
    const N = (String(n).toLowerCase().match(/[a-zäöüß]{2,}/g) || []), W = [];
    (r.fixes || []).forEach(f => { if (f.from) W.push(f.from); if (f.to) W.push(f.to) }); (r.toks || []).forEach(x => { if (x.st === "mv") W.push(x.o) });
    return W.map(w => w.toLowerCase()).some(w => N.some(z => z === w || (z.length >= 3 && w.startsWith(z)) || (w.length >= 3 && z.startsWith(w))));
  }
  function vPaintD(out, said, J, who) {
    const t = VX(), U = unlocked(), r = J.d, cls = J.res === "near" ? "near" : J.res || "open";
    out._vaSaid = said;
    let h = `<span class="sd-va-s">${who ? "👤 " : "🎤 "}«${window.sdCheck.html(r, esc)}»</span>`;
    const anyOk = (r.toks || []).some(x => x.st === "ok");
    if (J.res === "ok") h += ` <b class="sd-va-v ok">${esc(t.ok)}</b>` + (r.order === 1 ? ` <span class="sd-va-o">· ${esc(t.ord)}</span>` : r.why && r.why !== "key" ? ` <span class="sd-va-o">· ${esc(t.alt)}</span>` : "");
    else if (J.res === "near") h += ` <b class="sd-va-v near">${esc(r.order === -1 || (r.toks || []).some(x => x.st === "mv") ? t.nearO : t.nearE)}</b>`;
    else if (J.res === "bad") h += ` <b class="sd-va-v bad">${esc(anyOk ? t.badZ : t.bad)}</b>`;
    if (J.res && J.res !== "ok") {
      if (U) {
        const fx = (r.fixes || []).slice(0, 4).map(f => f.why === "miss" ? `<b lang="de">＋ ${esc(f.to)}</b> <i>(${esc(t.miss)})</i>` : f.why === "extra" ? `<s>${esc(f.from)}</s> <i>(${esc(t.extra)})</i>`
          : `${esc(f.from)} → <b lang="de">${esc(f.to)}</b>`);
        if ((r.toks || []).some(x => x.st === "mv")) fx.push(`<i>${esc(t.order)}</i>`);
        if (fx.length) h += `<span class="sd-va-f">${esc(t.fix)} ${fx.join(" · ")}</span>`;
        if (J.key) h += `<span class="sd-va-k">${esc(t.right)} <b lang="de">${esc(J.key)}</b></span>`;
        if (J.n && J.res === "bad" && noteFits(J.n, r)) h += `<span class="sd-va-n">💡 ${esc(J.n)}</span>`;
      } else h += `<span class="sd-va-l">${esc(t.lock)}</span>`;
    }
    out.className = (out.classList.contains("sd-gm-dh") ? "sd-gm-dh " : "") + "sd-va-r " + cls; out.innerHTML = h;
  }
  async function vRun(d, o) {
    o = o || {}; const btn = o.btn || d.btn, t = VX();
    if (VCUR) { VCUR.stop(); return {} }
    const out = vOut(d, o), ex = d.host.closest(".ex"), l = d.l1 ? (document.documentElement.lang === "uk" ? "uk" : "ru") : ((LX() && LX().tl && LX().tl()) || "de");
    if (!SRC && !window.Worker) { out.className = "sd-va-r bad"; out.textContent = t.unsup; return {} }
    teachP();
    btn.classList.add("on"); out.className = (out.classList.contains("sd-gm-dh") ? "sd-gm-dh " : "") + "sd-va-r wait"; out.textContent = t.listen;
    const r = await listen(l, s => { out.textContent = "🎤 " + s + " …" }, p => { out.textContent = t.load(p) }, () => { out.textContent = t.listen });
    btn.classList.remove("on");
    if (r.err) { out.className = out.className.replace(/\bwait\b/, "bad"); out.textContent = r.err === "not-allowed" ? t.nomic : r.err === "unsup" ? t.unsup : t.none; return {} }
    const said = String(r.text || "").trim(); if (!said) { out.textContent = t.none; return {} }
    if (!ex._va) vSetup(ex);
    if (!d.keys) d.keys = keysOf(ex, (ex._va || []).length);
    await Promise.race([ckGet(), new Promise(z => setTimeout(z, 4000))]);
    const ap = apply(d, said, r.alts);
    if (ap.nofit) { out.className = "sd-va-r bad"; out.innerHTML = `<span class="sd-va-s">🎤 «${esc(said)}»</span> ${esc(t.nofit)}`; return {} }
    const J = judge(d, said, ap); vPaint(out, said, J); vFinish(out, said, J); (ex._vaRes = ex._vaRes || {})[d.i] = { said, chosen: ap.chosen || "" };
    try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { va: { e: EXS().indexOf(ex), i: d.i, said: said.slice(0, 300), chosen: ap.chosen || "" } } })) } catch (e) { }
    upd(); return { j: ap.j === undefined ? -1 : ap.j };
  }
  function vShowRemote(va) {
    if (!va || typeof va !== "object") return; const ex = EXS()[va.e]; if (!ex) return; if (!ex._va) vSetup(ex);
    const d = (ex._va || []).find(x => x.i === va.i); if (!d) return;
    const said = String(va.said || "").slice(0, 300), J = judge(d, said, { chosen: String(va.chosen || "").slice(0, 60) || null });
    (ex._vaRes = ex._vaRes || {})[d.i] = { said, chosen: String(va.chosen || "").slice(0, 60), who: true };
    Promise.all([teachP(), ckGet()]).then(() => { const dd = (ex._va || []).find(x => x.i === va.i) || d, o = vOut(dd), J2 = judge(dd, said, { chosen: String(va.chosen || "").slice(0, 60) || null }); vPaint(o, said, J2, true); vFinish(o, said, J2, true) });
  }
  function vInit() {
    if (!SRC && !(window.Worker && window.WebAssembly)) return;
    ckGet();
    EXS().forEach(ex => {
      try { vSetup(ex) } catch (e) { if (window.console) console.warn("va", e) }
      new MutationObserver(() => { clearTimeout(ex._vaT); ex._vaT = setTimeout(() => { try { vSetup(ex) } catch (e) { } }, 80) }).observe(ex, { childList: true });
    });
    document.addEventListener("lx:ready", () => EXS().forEach(ex => { try { vSetup(ex) } catch (e) { } }));
    window.__gm.voice = { run: (ei, i) => { const ex = EXS()[ei]; if (!ex) return; if (!ex._va) vSetup(ex); const d = (ex._va || []).find(x => x.i === i); return d ? vRun(d) : null }, items: ei => (EXS()[ei] || {})._va };
  }

  /* =================== 🎙 Запись голоса ученика — кнопка у упражнений на говорение (только преподаватель в Sprich Meet, HANDOFF §73) ===================
     Пишет meet.js (рамка-родитель, window.sdMeetRec): звук ученика из звонка, все записи — письмом в конце звонка. Ученик кнопки не видит. */
  const RECT = { ru: { rec: "⏺ Записать ученика", on: s => `⏹ Стоп · ${s}`, tip: "Записать голос ученика к этому упражнению. Записи придут вам на почту в конце звонка. Кнопку видите только вы." },
                 uk: { rec: "⏺ Записати учня", on: s => `⏹ Стоп · ${s}`, tip: "Записати голос учня до цієї вправи. Записи прийдуть вам на пошту наприкінці дзвінка. Кнопку бачите лише ви." } };
  const MREC = () => { try { return window.parent !== window && window.parent.sdMeetRec ? window.parent.sdMeetRec : null } catch (e) { return null } };
  const SPK_SEC = /говор|мовлен|речь|sprechen|speaking|перевод|переклад/i;
  const SPK_NAME = /sprechen|speaking|говор|монолог|диалог|діалог|дебат|голосов|расскаж|розкаж|перескаж|скажи|опыт|досвід|про меня|про мене|ролев|рольов|vortrag|diskussion|präsentation|interview|gespräch/i;
  const SLUG = location.pathname.split("/").filter(Boolean).slice(-2, -1)[0] || "";
  const speakG = G.filter(g => g.kind === "ex" && (SPK_SEC.test(g.secT) || SPK_NAME.test(g.name) || SPK_NAME.test(txt(g.el.querySelector("h2")))));
  const mmss = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  function recUi() {
    const M = MREC(); let can = false, st = null; try { can = !!(M && M.can && M.can()); st = can && M.state ? M.state() : null } catch (e) { can = false }
    const R = RECT[lang()];
    speakG.forEach(g => {
      const h = g.el.querySelector("h2"); if (!h) return; let b = h.querySelector(".sd-rec-b");
      if (!can) { if (b) b.remove(); return }
      if (!b) { b = document.createElement("button"); b.type = "button"; b.className = "sd-rec-b"; b.title = R.tip; h.appendChild(b);
        b.onclick = e => { e.preventDefault(); e.stopPropagation(); const M2 = MREC(); if (!M2) return; try { M2.toggle({ ex: g.num, name: g.name, les: SLUG, title: document.title, page: location.pathname }) } catch (x) { } recUi() } }
      const on = !!(st && st.on && st.ex === g.num && st.page === location.pathname);
      b.classList.toggle("on", on); b.textContent = on ? R.on(mmss(st.sec || 0)) : R.rec;
    });
  }
  if (speakG.length && window.parent !== window) { setInterval(recUi, 1000); recUi() }

  /* ---------- старт ---------- */
  function start() {
    if (!GAME_OK) { ON = false; return }
    if (ON) setMode(true); else document.body.appendChild(pill);
    window.addEventListener("resize", () => { if (MENU) { menuClose() } });
    window.__gm.go = go; window.__gm.groups = G; window.__gm.mode = setMode; window.__gm.menu = menuOpen;
  }
  { let did = false; const s = () => { if (!did) { did = true; start(); vInit() } };
    if ((window.__ia && window.__ia.ready) || (!window.__iaLayer && document.readyState === "complete")) s();
    else { document.addEventListener("ia:ready", s); if (document.readyState === "complete") setTimeout(s, 400); else window.addEventListener("load", () => setTimeout(s, 50)) } }

  /* =================== стили =================== */
  function CSS() { return `@media screen{

/* ⭕ круг (12.12, v2): бумага внутри, тёплое кольцо, прохладный фон снаружи */
html.gm-ring,html.gm-ring body{overflow:hidden!important;height:100%}
html.gm-ring body{background:radial-gradient(#D3DBE6 1.1px,transparent 1.6px) 0 0/24px 24px,radial-gradient(circle at 50% 46%,#F2F5F9 0,#E5EAF1 72%)!important;background-attachment:fixed!important}
.sd-gm-o{position:fixed;z-index:0;pointer-events:none}
.sd-gm-o1,.sd-gm-o2{position:absolute;inset:0}
.sd-gm-o1{filter:drop-shadow(0 20px 36px rgba(50,60,95,.2))}
.sd-gm-o2{transform:rotate(var(--rot,0deg));transition:transform .9s cubic-bezier(.3,1.25,.5,1)}
.sd-gm-o svg{display:block}
html.gm-sw-l .sd-gm-o1,html.gm-sw-r .sd-gm-o1{animation:gm-ringpulse .8s ease}
@keyframes gm-ringpulse{35%{transform:scale(.985)}70%{transform:scale(1.008)}}
html.gm-ring .page{position:fixed!important;left:var(--rx)!important;top:var(--ry)!important;width:var(--rl)!important;max-width:none!important;margin:0!important;padding:0!important;min-height:0!important;zoom:var(--rz);
 background:none!important;box-shadow:none!important;border:0!important;z-index:2}
html.gm-ring .page>.chap,html.gm-ring .page .lk-stkrow,html.gm-ring .page .lk-stks{display:none!important}
html.gm-ring .page>.ex.gm-card{grid-template-columns:1fr!important}
html.gm-ring .page>.ex.gm-card>.side:empty{display:none}
html.gm-ring .page .reading{margin-left:0!important}
html.gm-ring .page>.ex.gm-card,html.gm-ring .page>.rule.gm-card{background:none!important;border:0!important;box-shadow:none!important;padding:0!important;margin:0!important}
html.gm-ring .page>.ex.gm-card>.lk-fr,html.gm-ring .page .reading>.lk-fr{display:none!important}
html.gm-ring .page>.ex.gm-card *{scrollbar-width:none}
html.gm-ring .page>.ex.gm-card ::-webkit-scrollbar{display:none}
html.gm-ring .page>.pic.gm-show{margin:0 auto 8px!important;max-width:70%}
html.gm-ring .sd-gm-head{justify-content:center;margin:0 0 4px}
html.gm-ring .sd-gm-head .sd-gm-pos{margin-left:0}
html.gm-ring .page .sd-gm-head,html.gm-ring .page .dc-layer,html.gm-ring .page .gm-show h2>button,html.gm-ring .page .gm-show h2 .stars,html.gm-ring .page .gm-show h2 .num,
html.gm-ring .page .gm-show h2 .gm-rim-x,html.gm-ring .page .gm-show h2 .mk-b,html.gm-ring .page .gm-show h3>button{display:none!important}
html.gm-ring .page .reading::before,html.gm-ring .page .reading::after{display:none!important}
html.gm-ring .page .reading{background:none!important;box-shadow:none!important;border:0!important;padding-left:0!important;padding-right:0!important}
html.gm-ring .page .gm-show h2{justify-content:center;text-align:center}
.sd-gm-o3{position:absolute;inset:0}
.sd-gm-o3 svg{display:block}
.sd-gm-rt{font:700 15px/1 "Unbounded","Onest",system-ui,sans-serif;fill:#8A5A12;letter-spacing:.03em}
.sd-gm-rimb{position:fixed;left:0;top:0;width:0;height:0;z-index:850}
html:not(.gm-ring) .sd-gm-rimb{display:none}
.sd-gm-rb{position:fixed;transform:translate(-50%,-50%);width:38px;height:38px;border-radius:50%;border:2px solid #E2C48D;background:#FFFDF6;color:#7A5200;font:700 16px/1 system-ui,sans-serif;
 cursor:pointer;box-shadow:0 3px 8px -3px rgba(120,70,0,.4);transition:transform .2s}
.sd-gm-rb:hover{transform:translate(-50%,-50%) scale(1.12)}
.sd-gm-rb.on{background:#DDF3E3;border-color:#7FCB95;color:#1F7A3E}
.sd-gm-rb:disabled{opacity:.45;cursor:default}
html.gm-ring.gm-scene body{background:var(--gm-scene) center bottom/cover no-repeat fixed,#E4EEF6!important}
.sd-gm-snow{position:fixed;inset:0;pointer-events:none;z-index:1;overflow:hidden}
.sd-gm-snow i{position:absolute;top:-12px;border-radius:50%;background:#fff;box-shadow:0 0 3px rgba(255,255,255,.9);animation-name:sd-gm-fall;animation-timing-function:linear;animation-fill-mode:both;will-change:transform}
@keyframes sd-gm-fall{to{transform:translate(var(--dx,0),calc(100vh + 24px))}}
@media (prefers-reduced-motion:reduce){.sd-gm-snow{display:none}}
.sd-gm-fcap{display:none}
html.gm-ring .sd-gm-flip{margin-left:0!important}
html.gm-ring .sd-gm-fg{display:flex!important;flex-wrap:wrap;justify-content:center;gap:50px 16px;margin-bottom:46px;max-width:560px;margin-left:auto;margin-right:auto}
html.gm-ring .sd-gm-fg>.sd-gm-fc{width:170px;flex:0 0 170px}
html.gm-ring .sd-gm-fg.gm-fg2{max-width:440px}html.gm-ring .sd-gm-fg.gm-fg2>.sd-gm-fc{width:200px;flex-basis:200px}
html.gm-ring .sd-gm-fcap{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden;position:absolute;left:-8px;right:-8px;top:calc(100% + 5px);text-align:center;font:700 16px/1.15 "Onest",system-ui,sans-serif;color:#3B3326}
html.gm-ring .sd-gm-fb b{font-size:20px}html.gm-ring .sd-gm-fb i{font-size:16px}
html.gm-ring .gm-ck-off{display:none!important}
.gm-ck-in{animation:gm-ck .45s cubic-bezier(.2,.9,.3,1) both}
@keyframes gm-ck{from{opacity:0;transform:translateX(var(--ckd,26px))}}
.sd-gm-nav{position:fixed;left:0;top:0;width:0;height:0;z-index:840}
html:not(.gm-ring) .sd-gm-nav,html:not(.gm-ring) .sd-gm-ck{display:none}
.sd-gm-b{position:fixed;transform:translate(-50%,-50%);min-width:36px;height:36px;padding:0 7px;border-radius:18px;border:2px solid #E2C48D;background:#FFFDF6;color:#7A5200;
 font:700 12.5px/1 var(--sd-font,"Golos Text",system-ui,sans-serif);cursor:pointer;box-shadow:0 3px 8px -3px rgba(120,70,0,.4);transition:transform .25s,background .3s,border-color .3s,color .3s}
.sd-gm-b:hover{transform:translate(-50%,-50%) scale(1.12)}
.sd-gm-b.done{background:#DDF3E3;border-color:#7FCB95;color:#1F7A3E}
.sd-gm-b.cur{background:#E39A2D;border-color:#C27612;color:#fff;transform:translate(-50%,-50%) scale(1.2)}
.sd-gm-navi{position:fixed;width:0;height:0;pointer-events:none;transition:transform .65s cubic-bezier(.35,1.35,.5,1)}
.sd-gm-navi i{position:absolute;left:-27px;top:calc(-1 * var(--rm,300px) - 27px);width:48px;height:48px;border-radius:50%;border:3px dashed #E39A2D;opacity:.8;animation:gm-navspin 6s linear infinite}
@keyframes gm-navspin{to{transform:rotate(360deg)}}
.sd-gm-ck{position:fixed;transform:translate(-50%,-50%);display:flex;align-items:center;gap:7px;z-index:850}
.sd-gm-ck[hidden]{display:none}
.sd-gm-ck button{width:12px;height:12px;border-radius:6px;border:2px solid #E39A2D;background:#fff;padding:0;cursor:pointer;transition:width .3s,background .3s}
.sd-gm-ck button.on{background:#E39A2D;width:26px}
html.gm-ring .sd-gm-bar{display:contents!important}
html.gm-ring .sd-gm-bar>button{position:fixed!important;transform:translate(-50%,-50%)!important;z-index:850;margin:0!important;transition:left .4s,top .4s,transform .2s}
html.gm-ring .sd-gm-bar>button[hidden]{display:none}
html.gm-ring .sd-gm-bar>.sd-gm-prev,html.gm-ring .sd-gm-bar>.sd-gm-memob{width:42px;height:42px;border-radius:50%;padding:0;background:#fff;border:2px solid #E2C48D;box-shadow:0 3px 8px -3px rgba(120,70,0,.4)}
html.gm-ring .sd-gm-bar>.sd-gm-skip{background:#fff;border:2px solid #E2C48D;border-radius:20px;padding:8px 14px;box-shadow:0 3px 8px -3px rgba(120,70,0,.4)}
html.gm-ring .sd-gm-bar>.sd-gm-cmp{width:52px;height:52px;background:#fff;border-radius:50%;box-shadow:0 3px 8px -3px rgba(120,70,0,.4)}
html.gm-ring .sd-gm-bar>.sd-gm-ok{box-shadow:0 6px 16px -6px rgba(30,110,50,.55)}
.sd-gm-okm{display:none}
html.gm-ring .sd-gm-ok.more .sd-gm-okm{display:inline}
html.gm-ring .sd-gm-ok.more .sd-gm-okt,html.gm-ring .sd-gm-ok.more .sd-gm-okn{display:none}
html.gm-ring .sd-gm-ok.more{background:#E39A2D!important;border-color:#C27612!important;color:#fff!important}
html.gm-ring .sitebar{position:fixed!important;top:auto!important;bottom:var(--rsb,6px)!important;left:0;right:0;padding:0 14px!important;z-index:860}
html.gm-ring .sitebar .sb-dock{max-width:max-content}
html.gm-ring .sd-gm-pill{display:none}
@media (prefers-reduced-motion:reduce){.sd-gm-o2,.sd-gm-navi{transition:none}.sd-gm-navi i,.gm-ck-in,html.gm-sw-l .sd-gm-o1,html.gm-sw-r .sd-gm-o1{animation:none}}
.sd-gm-pill{position:fixed;left:50%;bottom:14px;transform:translateX(-50%);z-index:870;font:700 15px/1 var(--sd-font,"Golos Text",system-ui,sans-serif);padding:11px 20px;border-radius:24px;border:2px solid #E39A2D;background:#fff;color:#B4650B;box-shadow:0 8px 24px -10px rgba(120,70,0,.45);cursor:pointer}
.sd-gm-pill:hover{background:#FFF4DE}
html.gm .page>.ex:not(.gm-show),html.gm .page>.sec,html.gm .page>.lvl,html.gm .page>.rule:not(.gm-show),html.gm .page>.pic:not(.gm-show),html.gm .page>.dc-ground,html.gm .page>.lnav,html.gm .page>.foot,html.gm .page>.ex.lx-ghost{display:none!important}
html.gm .page{padding-bottom:130px;min-height:100vh}
html.gm .page>.chap{margin-bottom:12px}
.sd-gm-head{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;margin:6px 0 2px;font:600 13px/1.3 var(--sd-font,"Golos Text",system-ui,sans-serif);color:#857E73}
.sd-gm-head>span{padding:3px 10px;border-radius:12px;background:rgba(255,255,255,.75);border:1.5px solid #F2CF8E}
.sd-gm-head .sd-gm-lvl{color:#B4650B}.sd-gm-head .sd-gm-dn{color:#fff;background:#3FA35B;border-color:#3FA35B}
.sd-gm-head .sd-gm-pos{margin-left:auto;background:#E39A2D;border-color:#E39A2D;color:#fff}
html.gm .page>.rule.gm-card{background:#fff;border:2px solid #F2CF8E;border-radius:18px;padding:16px 18px;box-shadow:0 14px 30px -22px rgba(120,70,0,.5)}
.gm-out-l{animation:gm-outl .29s ease-in forwards}.gm-out-r{animation:gm-outr .29s ease-in forwards}
.gm-in-r{animation:gm-inr .52s cubic-bezier(.2,.9,.25,1.12) both}.gm-in-l{animation:gm-inl .52s cubic-bezier(.2,.9,.25,1.12) both}.gm-in-h{animation:gm-fade .4s both}
@keyframes gm-outl{to{transform:perspective(1300px) translateX(-90px) rotateY(24deg) scale(.92);opacity:0}}
@keyframes gm-outr{to{transform:perspective(1300px) translateX(90px) rotateY(-24deg) scale(.92);opacity:0}}
@keyframes gm-inr{from{transform:perspective(1300px) translateX(110px) rotateY(-28deg) scale(.9);opacity:0}to{transform:none;opacity:1}}
@keyframes gm-inl{from{transform:perspective(1300px) translateX(-110px) rotateY(28deg) scale(.9);opacity:0}to{transform:none;opacity:1}}
@keyframes gm-fade{from{opacity:0;transform:translateY(-6px)}}
.sd-gm-bar{position:fixed;left:50%;bottom:12px;transform:translateX(-50%);z-index:870;display:flex;align-items:center;gap:8px;padding:7px 9px;border-radius:40px;background:rgba(255,253,248,.86);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);border:2px solid #F2CF8E;box-shadow:0 12px 30px -14px rgba(120,70,0,.5);font:600 15px/1 var(--sd-font,"Golos Text",system-ui,sans-serif);max-width:calc(100vw - 16px)}
.sd-gm-bar button{font:inherit;cursor:pointer}
.sd-gm-cmp{position:relative;width:60px;height:60px;border-radius:50%;border:0;background:#fff;padding:0;box-shadow:0 4px 12px -4px rgba(120,70,0,.4);flex:none;transition:transform .2s}
.sd-gm-cmp:hover{transform:scale(1.06)}.sd-gm-cmp svg{width:60px;height:60px;display:block}
.sd-gm-rose{transform-origin:32px 32px;transition:transform .5s cubic-bezier(.3,1.4,.5,1)}.sd-gm-bar.menu .sd-gm-rose{transform:rotate(225deg)}
.sd-gm-arc{transition:stroke-dasharray .6s}
.sd-gm-cnt{position:absolute;right:-6px;bottom:-4px;font-size:11px;background:#3FA35B;color:#fff;border-radius:9px;padding:2px 5px;line-height:1}
.sd-gm-prev,.sd-gm-memob{width:42px;height:42px;border-radius:50%;border:2px solid #F2CF8E;background:#fff;color:#B4650B;font-size:22px!important;line-height:1;flex:none}
.sd-gm-memob{font-size:18px!important}.sd-gm-prev:disabled{opacity:.35;cursor:default}
.sd-gm-skip{white-space:nowrap;border:0;background:none;color:#857E73;padding:10px 8px;border-radius:20px}.sd-gm-skip:hover{background:#FBF0D6}
.sd-gm-ok{display:flex;align-items:center;gap:6px;white-space:nowrap;border:0;border-radius:26px;padding:13px 20px;background:#CFC6B6;color:#fff;transition:background .2s,transform .2s}
.sd-gm-ok:not(:disabled){background:#3FA35B}.sd-gm-ok.ready{animation:gm-pulse 1.6s infinite}.sd-gm-ok:disabled{cursor:default}
.sd-gm-ok small{font-size:12px;opacity:.9}.sd-gm-ok small:empty{display:none}
@keyframes gm-pulse{0%,100%{box-shadow:0 0 0 0 rgba(63,163,91,.5)}50%{box-shadow:0 0 0 9px rgba(63,163,91,0)}}
.sd-gm-stamp{position:fixed;z-index:880;transform:translate(-50%,-50%);font:700 120px/1 system-ui,sans-serif;color:#3FA35B;text-shadow:0 6px 18px rgba(63,163,91,.35);pointer-events:none;animation:gm-stamp .9s ease-out forwards}
@keyframes gm-stamp{0%{transform:translate(-50%,-50%) scale(2.2) rotate(-20deg);opacity:0}25%{transform:translate(-50%,-50%) scale(1) rotate(-8deg);opacity:1}70%{opacity:1}100%{transform:translate(-50%,-50%) scale(1.1) rotate(-8deg);opacity:0}}
.sd-gm-cf{position:fixed;z-index:881;width:9px;height:9px;border-radius:2px;pointer-events:none;animation:gm-cf .9s cubic-bezier(.2,.8,.4,1) forwards}
@keyframes gm-cf{to{transform:translate(var(--dx),var(--dy)) rotate(var(--r));opacity:0}}
.sd-gm-rain{position:fixed;top:-20px;z-index:3990;width:10px;height:14px;border-radius:2px;pointer-events:none;animation:gm-rain 2.4s ease-in forwards}
@keyframes gm-rain{to{transform:translate(var(--x),105vh) rotate(var(--r))}}
/* меню */
.sd-gm-menu{position:fixed;inset:0;z-index:3900}
.sd-gm-mback{position:absolute;inset:0;background:rgba(255,248,232,.5);backdrop-filter:blur(5px);-webkit-backdrop-filter:blur(5px);opacity:0;transition:opacity .25s}
.sd-gm-menu.in .sd-gm-mback{opacity:1}
.sd-gm-wheel{position:absolute;left:50%;top:50%;width:0;height:0;transform:translate(var(--ox),var(--oy)) scale(.2);opacity:0;transition:transform .42s cubic-bezier(.2,.9,.25,1.12),opacity .25s}
.sd-gm-menu.in .sd-gm-wheel{transform:none;opacity:1}.sd-gm-menu.out .sd-gm-wheel{transform:translate(var(--ox),var(--oy)) scale(.2);opacity:0;transition-duration:.25s}
.sd-gm-disc{position:absolute;left:calc(-1 * var(--R) - 46px);top:calc(-1 * var(--R) - 46px);width:calc(2 * var(--R) + 92px);height:calc(2 * var(--R) + 92px);border-radius:50%;
 background:radial-gradient(circle,rgba(255,255,255,.92) 0 calc(var(--R) - 46px),rgba(255,250,238,.62) calc(var(--R) - 45px) calc(var(--R) + 40px),rgba(255,255,255,.35) 100%);
 border:2.5px dashed rgba(227,154,45,.45);box-shadow:0 30px 60px -30px rgba(120,70,0,.45),inset 0 0 0 calc(var(--R) - 46px) rgba(255,255,255,0)}
.sd-gm-disc::after{content:"";position:absolute;inset:calc(46px + 46px);border-radius:50%;border:2px solid rgba(242,207,142,.8)}
.sd-gm-it{position:absolute;left:0;top:0;width:66px;margin:-33px 0 0 -33px;border:0;background:none;padding:0;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:3px;
 transform:translate(0,0) scale(.3) rotate(-90deg);opacity:0;transition:transform .5s cubic-bezier(.2,.9,.25,1.15),opacity .3s;transition-delay:calc(var(--d) * 28ms);font-family:var(--sd-font,"Golos Text",system-ui,sans-serif)}
.sd-gm-menu.in .sd-gm-it{transform:translate(var(--x),var(--y));opacity:1}
.sd-gm-ib{position:relative;width:66px;height:66px;border-radius:50%;display:grid;place-items:center;background:var(--bg);border:3px solid var(--bd);box-shadow:0 8px 16px -10px rgba(60,40,0,.55);transition:transform .2s}
.sd-gm-it:hover .sd-gm-ib,.sd-gm-it:focus-visible .sd-gm-ib{transform:scale(1.13)}.sd-gm-it:focus-visible{outline:none}.sd-gm-it:focus-visible .sd-gm-ib{box-shadow:0 0 0 4px rgba(115,87,246,.35)}
.sd-gm-ie{font-size:25px;line-height:1;margin-top:-6px}.sd-gm-in{position:absolute;bottom:6px;font:700 11.5px/1 system-ui,sans-serif;color:var(--bd)}
.sd-gm-il{max-width:124px;font-size:12.5px;line-height:1.2;font-weight:600;color:#5B4A2E;text-align:center;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;background:rgba(255,255,255,.7);border-radius:8px;padding:1px 5px}
.sd-gm-it.k-s1{--bg:#FFF1D6;--bd:#E39A2D}.sd-gm-it.k-s2{--bg:#DDEBFF;--bd:#3D86D6}.sd-gm-it.k-s3{--bg:#ECE3FF;--bd:#8A5BE0}.sd-gm-it.k-m{--bg:#FFE1EA;--bd:#D9577A}
.sd-gm-it.done .sd-gm-ib::after{content:"✓";position:absolute;right:-5px;top:-5px;width:22px;height:22px;border-radius:50%;background:#3FA35B;color:#fff;font:700 13px/22px system-ui;text-align:center;box-shadow:0 2px 5px rgba(0,0,0,.2)}
.sd-gm-it.cur .sd-gm-ib{animation:gm-cur 1.6s infinite}
@keyframes gm-cur{0%,100%{box-shadow:0 0 0 0 rgba(227,154,45,.55)}50%{box-shadow:0 0 0 10px rgba(227,154,45,0)}}
.sd-gm-ctr{position:absolute;left:0;top:0;width:calc(2 * var(--R) - 120px);max-width:300px;transform:translate(-50%,-50%);text-align:center;font-family:var(--sd-font,"Golos Text",system-ui,sans-serif);color:#5B4A2E}
.sd-gm-cdef,.sd-gm-chov{display:flex;flex-direction:column;align-items:center;gap:6px}.sd-gm-cdef[hidden],.sd-gm-chov[hidden]{display:none}
.sd-gm-cp{width:52px;height:52px;border:2.5px solid #E39A2D;border-radius:50% 50% 50% 9px;display:grid;place-items:center;color:#E39A2D;font-size:24px}
.sd-gm-cn{font-weight:700;font-size:17px}.sd-gm-cd{font-size:14px;color:#3FA35B;font-weight:700}
.sd-gm-cb{display:flex;flex-wrap:wrap;gap:6px;justify-content:center;margin-top:4px}
.sd-gm-cb button,.sd-gm-cb a{font-weight:600;font-size:13.5px;line-height:1;font-family:inherit;padding:8px 12px;border-radius:16px;border:1.5px solid #F2CF8E;background:#fff;color:#7A5200;text-decoration:none;cursor:pointer}
.sd-gm-cb a{background:#E39A2D;border-color:#E39A2D;color:#fff}
.sd-gm-he{font-size:40px;line-height:1}.sd-gm-chov b{font-size:16.5px;line-height:1.25}.sd-gm-hs{color:#B4650B;font-size:14px}
.sd-gm-mx{position:absolute;left:0;top:0;transform:translate(calc(var(--R) + 26px),calc(-1 * var(--R) - 30px));width:38px;height:38px;border-radius:50%;border:0;background:#fff;color:#7A5200;font:700 16px system-ui;box-shadow:0 4px 12px -4px rgba(0,0,0,.3);cursor:pointer}
@media (max-width:640px){.sd-gm-it{width:52px;margin:-26px 0 0 -26px}.sd-gm-ib{width:50px;height:50px}.sd-gm-ie{font-size:20px}.sd-gm-in{font-size:10px;bottom:4px}
 .sd-gm-il{font-size:10px;max-width:72px}.sd-gm-disc{left:calc(-1 * var(--R) - 36px);top:calc(-1 * var(--R) - 36px);width:calc(2 * var(--R) + 72px);height:calc(2 * var(--R) + 72px)}
 .sd-gm-ctr{width:calc(2 * var(--R) - 90px)}.sd-gm-cn{font-size:14px}.sd-gm-cp{width:40px;height:40px;font-size:19px}.sd-gm-chov b{font-size:13.5px}.sd-gm-he{font-size:30px}
 .sd-gm-mx{transform:translate(calc(var(--R) - 6px),calc(-1 * var(--R) - 70px))}
 .sd-gm-bar{gap:5px;padding:6px 7px}.sd-gm-cmp,.sd-gm-cmp svg{width:52px;height:52px}.sd-gm-prev,.sd-gm-memob{width:38px;height:38px}.sd-gm-ok{padding:12px 14px}.sd-gm-skip{padding:8px 4px;font-size:14px}}
/* памятка и конец части */
.sd-gm-memo,.sd-gm-end{position:fixed;inset:0;z-index:3920}
.sd-gm-mb2,.sd-gm-eb{position:absolute;inset:0;background:rgba(40,30,10,.18);opacity:0;transition:opacity .2s}.sd-gm-memo.in .sd-gm-mb2,.sd-gm-end.in .sd-gm-eb{opacity:1}
.sd-gm-mc{position:absolute;left:50%;top:50%;width:min(760px,calc(100vw - 20px));max-height:calc(100vh - 40px);overflow:auto;transform:translate(-50%,-46%) scale(.96);opacity:0;transition:.22s;background:#FFFDF8;border:2px solid #F2CF8E;border-radius:20px;padding:16px 18px;box-shadow:0 30px 60px -30px rgba(60,40,0,.6)}
.sd-gm-memo.in .sd-gm-mc{transform:translate(-50%,-50%);opacity:1}
.sd-gm-mt{font:700 17px var(--sd-font,"Golos Text",system-ui,sans-serif);color:#B4650B;margin:0 40px 8px 0}
.sd-gm-mx2{position:sticky;top:0;float:right;width:34px;height:34px;border-radius:50%;border:0;background:#FBF0D6;color:#7A5200;font:700 15px system-ui;cursor:pointer}
.sd-gm-mc .rule table.rt{margin:0 0 10px}
.sd-gm-ec{position:absolute;left:50%;top:50%;width:min(440px,calc(100vw - 24px));transform:translate(-50%,-44%) scale(.9);opacity:0;transition:.3s cubic-bezier(.2,.9,.25,1.15);background:#FFFDF8;border:2.5px solid #F2CF8E;border-radius:26px;padding:22px 22px 20px;text-align:center;box-shadow:0 30px 60px -30px rgba(60,40,0,.6);font-family:var(--sd-font,"Golos Text",system-ui,sans-serif)}
.sd-gm-end.in .sd-gm-ec{transform:translate(-50%,-50%);opacity:1}
.sd-gm-ee{font-size:58px;line-height:1}.sd-gm-ec h3{margin:8px 0 2px;font-size:23px;color:#B4650B}.sd-gm-ec p{margin:0 0 14px;color:#857E73}
.sd-gm-ebt{display:flex;flex-direction:column;gap:8px}
.sd-gm-ebt a,.sd-gm-ebt button{font-weight:600;font-size:15.5px;line-height:1.2;font-family:inherit;padding:12px 16px;border-radius:22px;border:2px solid #F2CF8E;background:#fff;color:#7A5200;text-decoration:none;cursor:pointer}
.sd-gm-ebt .main{background:#3FA35B;border-color:#3FA35B;color:#fff}
/* памятка: строки и блоки собираются */
html.gm .rule.gm-show table.rt tr{animation:gm-row .45s both;animation-delay:calc(var(--i,0) * 70ms + .15s)}
html.gm .rule.gm-show .rs>*{animation:gm-blk .5s cubic-bezier(.2,.9,.25,1.3) both;animation-delay:calc(var(--i,0) * 120ms + .5s)}
html.gm .rule.gm-show .rx{animation:gm-row .45s both;animation-delay:calc(var(--i,0) * 150ms + 1.1s)}
@keyframes gm-row{from{opacity:0;transform:translateX(-16px)}}
@keyframes gm-blk{from{opacity:0;transform:translateY(-26px) rotate(-6deg)}}
/* коллаж */
html.gm .ex.gm-cards .it,html.gm .ex.gm-cards .lx-ihint{display:none}
.sd-gm-flip{display:none}html.gm .sd-gm-flip{display:block;margin:4px 0 0 50px}
.sd-gm-fbar{display:flex;flex-wrap:wrap;align-items:center;gap:8px;justify-content:space-between;margin:0 0 10px;font-size:14px;color:#857E73}
.sd-gm-fall{font:600 13.5px var(--sd-font,inherit);border:1.5px solid #F2CF8E;background:#fff;color:#7A5200;border-radius:16px;padding:6px 12px;cursor:pointer}
.sd-gm-fg{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px;perspective:1100px}
.sd-gm-fc{position:relative;border:0;padding:0;background:none;cursor:pointer;animation:gm-deal .5s cubic-bezier(.2,.9,.25,1.2) both;animation-delay:calc(var(--d) * 45ms)}
@keyframes gm-deal{from{opacity:0;transform:translateY(30px) rotate(-8deg) scale(.8)}}
.sd-gm-fi{position:absolute;inset:0;transform-style:preserve-3d;transition:transform .6s cubic-bezier(.3,1.3,.5,1)}
.sd-gm-fc[aria-pressed=true] .sd-gm-fi{transform:rotateY(180deg)}.sd-gm-fc:hover .sd-gm-fi{box-shadow:none}
.sd-gm-ff,.sd-gm-fb{position:absolute;inset:0;backface-visibility:hidden;-webkit-backface-visibility:hidden;border-radius:10px;box-shadow:0 8px 16px -10px rgba(60,40,0,.6);border:1.5px solid #EBD5A6}
.sd-gm-ff{background-image:var(--gm-src);background-repeat:no-repeat;background-color:#fff}
.sd-gm-fc:hover .sd-gm-ff{transform:translateZ(0) scale(1.02)}
.sd-gm-fb{transform:rotateY(180deg);background:linear-gradient(160deg,#FFF8E6,#FFEBC7);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;padding:8px;text-align:center;overflow:hidden}
.sd-gm-fb b{font-size:15px;line-height:1.2;color:#2F2C28}.sd-gm-fb i{font-style:normal;font-size:14.5px;font-weight:700;color:#B4650B;line-height:1.2}
.sd-gm-fb span{font-size:12.5px;line-height:1.3;color:#5B4A2E;border-top:1.5px dashed #F2CF8E;padding-top:5px}
@media (max-width:700px){.sd-gm-fg{grid-template-columns:repeat(3,minmax(0,1fr))}html.gm .sd-gm-flip{margin-left:0}.sd-gm-fb b{font-size:13px}.sd-gm-fb i{font-size:12.5px}.sd-gm-fb span{font-size:11px}}
/* нитки */
.match.gm-m{position:relative}.sd-gm-thr{display:none}html.gm .sd-gm-thr{display:block;position:absolute;left:0;top:0;pointer-events:none;overflow:visible;z-index:2}
.sd-gm-thr path{fill:none;stroke-width:3;stroke-linecap:round;opacity:.8}.sd-gm-thr path.nw{stroke-dasharray:400;stroke-dashoffset:400;animation:gm-thr .5s ease-out forwards}
@keyframes gm-thr{to{stroke-dashoffset:0}}
html.gm .gm-puz .match .ia-ml{border-radius:9px 2px 2px 9px;position:relative}
html.gm .gm-puz .match .ia-mr{border-radius:2px 9px 9px 2px;position:relative}
html.gm .gm-puz .match .ia-ml::after{content:"";position:absolute;right:-9px;top:50%;width:14px;height:14px;margin-top:-7px;border-radius:50%;background:inherit;border:1.5px solid #F2CF8E;border-left-color:transparent;z-index:1}
html.gm .gm-puz .match .ia-ml.ia-c::after{border-color:var(--ia-bd);border-left-color:transparent}
html.gm .gm-puz .match .ia-c{animation:gm-snap .35s cubic-bezier(.3,1.6,.5,1)}
@keyframes gm-snap{0%{transform:scale(.94)}100%{transform:none}}
/* текст 1.3 */
html.gm .gm-read.gm-show .reading p{animation:gm-row .45s both;animation-delay:calc(var(--i,0) * 90ms + .2s)}
html.gm .gm-read .reading p.gm-say{background:#fff;border:1.5px solid #F2CF8E;border-radius:16px 16px 16px 4px;padding:4px 12px;margin:4px 40px 8px 0;display:block;width:fit-content;max-width:100%}
/* магниты */
html.gm .gm-mag .ia-bank .ia-chip{transform:rotate(var(--rt,0deg));box-shadow:0 3px 0 rgba(0,0,0,.12),0 6px 10px -6px rgba(60,40,0,.5);border-width:2px;font-weight:600;transition:transform .2s,box-shadow .2s}
html.gm .gm-mag .ia-bank .ia-chip:hover{transform:rotate(0) translateY(-2px) scale(1.05)}
html.gm .gm-mag .ia-bank .ia-chip.ia-used{opacity:.55;transform:rotate(0) scale(.95);box-shadow:none}
.sd-gm-fly{position:fixed;z-index:3800;padding:0 10px;border:2px solid;border-radius:14px;font:600 15px/1.65 var(--sd-font,"Golos Text",sans-serif);pointer-events:none;transition:transform .42s cubic-bezier(.3,1.25,.5,1);transform:rotate(-6deg) scale(1.15);box-shadow:0 10px 18px -8px rgba(60,40,0,.5)}
.gap.gm-wait{color:transparent!important}.gap.gm-pop{animation:gm-pop .45s cubic-bezier(.3,1.6,.5,1)}
@keyframes gm-pop{0%{transform:scale(1.25)}100%{transform:none}}
/* выбор: карточки */
html.gm .gm-show .ia-opt{transition:transform .35s cubic-bezier(.3,1.4,.5,1),opacity .3s,background .2s;box-shadow:0 2px 0 rgba(0,0,0,.08)}
html.gm .gm-show .ia-opt:hover{transform:translateY(-2px)}
html.gm .gm-show .ia-opt.on{animation:gm-coin .45s}
html.gm .gm-show .ia-pick.ia-done .ia-opt:not(.on){transform:perspective(300px) rotateX(60deg) scale(.92);opacity:.35}
@keyframes gm-coin{0%{transform:perspective(300px) rotateY(0)}100%{transform:perspective(300px) rotateY(360deg)}}
/* 2.4 слово в щель */
html.gm .gm-show .ia-slot.ia-c{animation:gm-drop .5s cubic-bezier(.3,1.5,.5,1)}
html.gm .gm-show .put.ia-put{box-shadow:0 3px 0 #D99A00,0 6px 10px -6px rgba(60,40,0,.5)}
@keyframes gm-drop{0%{transform:translateY(-22px) scale(1.15);opacity:.3}60%{transform:translateY(3px)}100%{transform:none;opacity:1}}
/* 2.2 колода */
.sd-gm-deck{display:none}html.gm .sd-gm-deck{display:block;margin:4px 0 0 50px}
html.gm .gm-deck-on .it{display:none}
.sd-gm-dh{margin:0 0 8px;font-size:14px;color:#857E73}
.sd-gm-dstage{position:relative;height:210px;display:grid;place-items:center;perspective:900px}
.sd-gm-dstage::before,.sd-gm-dstage::after{content:"";position:absolute;width:min(440px,92%);height:170px;border-radius:20px;background:#FFF1D6;border:2px solid #F2CF8E;transform:rotate(-3deg) translateY(8px);z-index:0}
.sd-gm-dstage::after{transform:rotate(2.5deg) translateY(4px);background:#FFF8E6}
.sd-gm-dcard{position:relative;z-index:1;width:min(440px,92%);min-height:170px;box-sizing:border-box;border-radius:20px;background:#fff;border:2.5px solid #E39A2D;box-shadow:0 18px 30px -18px rgba(60,40,0,.55);padding:18px 18px 34px;display:flex;flex-direction:column;justify-content:center;gap:10px;text-align:center;cursor:grab;touch-action:pan-y;user-select:none;-webkit-user-select:none;animation:gm-dcard .4s cubic-bezier(.2,.9,.25,1.2)}
@keyframes gm-dcard{from{transform:translateY(20px) scale(.92);opacity:0}}
.sd-gm-dcard:focus-visible{outline:3px solid rgba(115,87,246,.4)}
.sd-gm-dn{position:absolute;top:8px;left:12px;font-size:12px;color:#857E73}.sd-gm-dde{font-size:19px;font-weight:600;line-height:1.35}.sd-gm-dq{font-size:15.5px;color:#7A5200}
.sd-gm-dl,.sd-gm-dr{position:absolute;bottom:8px;font-size:12px;color:#B9B1A3;transition:color .15s,transform .15s}.sd-gm-dl{left:12px}.sd-gm-dr{right:12px}
.sd-gm-dcard.tl .sd-gm-dl{color:#D9712A;transform:scale(1.25)}.sd-gm-dcard.tr .sd-gm-dr{color:#2F7FC8;transform:scale(1.25)}
.sd-gm-dbt{display:flex;align-items:center;justify-content:center;gap:12px;margin-top:10px}
.sd-gm-db{font:600 15px var(--sd-font,inherit);padding:10px 16px;border-radius:20px;border:2px solid #F2CF8E;background:#fff;cursor:pointer;color:#5B4A2E}
.sd-gm-db.l:hover,.sd-gm-db.l.on{border-color:#D9712A;background:#FFE9DA}.sd-gm-db.r:hover,.sd-gm-db.r.on{border-color:#2F7FC8;background:#E3F0FF}
.sd-gm-ddots{display:flex;gap:4px}.sd-gm-ddots i{width:8px;height:8px;border-radius:50%;background:#EDE3CF}.sd-gm-ddots i.a{background:#E39A2D}.sd-gm-ddots i.c{outline:2px solid #7357F6;outline-offset:1px}
.sd-gm-dagain{font:600 14px var(--sd-font,inherit);border:1.5px solid #F2CF8E;background:#fff;color:#7A5200;border-radius:16px;padding:7px 14px;cursor:pointer;margin-top:8px}
@media (max-width:700px){html.gm .sd-gm-deck{margin-left:0}.sd-gm-dde{font-size:17px}}
/* 2.5 кирпичики */
html.gm .gm-bricks .ia-chip{--bc:#F6B73C;position:relative;background:var(--bc)!important;border:0!important;color:#2F2C28;font-weight:600;border-radius:6px;padding:3px 12px 2px;margin:9px 4px 6px;
 box-shadow:inset 0 -5px 0 rgba(0,0,0,.16),inset 0 2px 0 rgba(255,255,255,.5),0 6px 10px -6px rgba(60,40,0,.6);transform:perspective(400px) rotateX(10deg)}
html.gm .gm-bricks .ia-chip::before{content:"";position:absolute;left:8px;right:8px;top:-6px;height:7px;background:radial-gradient(circle at 6px 4px,var(--bc) 0 4px,transparent 4.5px) 0 0/16px 7px repeat-x;filter:brightness(.97);opacity:.95}
html.gm .gm-bricks .ia-build{min-height:2.6em;border-bottom:3px solid #C8B898;background:repeating-linear-gradient(90deg,rgba(242,207,142,.18) 0 18px,transparent 18px 36px);border-radius:4px 4px 0 0;padding:4px}
html.gm .gm-bricks .ia-chip.gm-drop{animation:gm-brick .45s cubic-bezier(.3,1.5,.5,1)}
@keyframes gm-brick{0%{transform:perspective(400px) translateY(-24px) rotateX(40deg) rotate(-6deg);opacity:.4}100%{transform:perspective(400px) rotateX(10deg)}}
/* мессенджер */
html.gm .gm-chatx .it>p.gm-chat{display:flex;flex-direction:column;gap:6px;padding:10px 12px;margin:0 0 12px;border-radius:18px;background:linear-gradient(180deg,#F4F7FB,#EEF3F9);border:1.5px solid #DCE6F2}
.sd-gm-msg,.sd-gm-kw{display:block}
html.gm .gm-chat>.n{align-self:flex-start;font-size:12.5px;color:#857E73;min-width:0}html.gm .sd-gm-kw .n{min-width:0;margin-right:6px;font-weight:700}
html.gm .sd-gm-kw{align-self:center;font-size:13.5px;color:#5B4A2E;background:#FFF1D6;border:1.5px dashed #E3C37E;border-radius:12px;padding:2px 10px}
html.gm .sd-gm-msg{position:relative;max-width:88%;padding:7px 12px;border-radius:16px;line-height:1.5;box-shadow:0 2px 0 rgba(0,0,0,.05)}
html.gm .sd-gm-msg.them{align-self:flex-start;background:#fff;border-radius:16px 16px 16px 4px;padding-right:38px}
html.gm .sd-gm-msg.me{align-self:flex-end;background:#DCF5D9;border-radius:16px 16px 4px 16px;min-width:min(320px,88%)}
html.gm .sd-gm-msg.me .gap{min-width:100%!important;display:block}
html.gm .sd-gm-msg .hint{display:block;font-size:13.5px}
.sd-gm-who{display:block;font-size:12px;font-weight:700;color:#3D86D6}.me .sd-gm-who{color:#2E8A4A}
.sd-gm-say{position:absolute;right:6px;top:6px;border:0;background:#EEF3F9;border-radius:50%;width:26px;height:26px;cursor:pointer;font-size:13px;line-height:26px;padding:0}
html:not(.gm) .sd-gm-say{display:none}
html:not(.gm) .sd-gm-msg,html:not(.gm) .sd-gm-kw{display:block}
/* 3.4 камера */
.sd-gm-kb{display:block;overflow:hidden;border-radius:4px}
html.gm .gm-show .sd-gm-kb img{animation:gm-kb 26s ease-in-out infinite alternate;transform-origin:30% 40%}
html.gm .gm-show .sd-gm-kb.stop img{animation-play-state:paused}
@keyframes gm-kb{0%{transform:scale(1)}35%{transform:scale(1.22) translate(4%,2%)}70%{transform:scale(1.18) translate(-5%,-2%)}100%{transform:scale(1.05) translate(1%,1%)}}
/* запись голоса */
.sd-gm-rec{display:none}html.gm .sd-gm-rec{display:flex;flex-wrap:wrap;align-items:center;gap:10px 14px;margin:14px 0 0 50px;padding:10px 12px;border-radius:18px;background:#FFF8EC;border:1.5px dashed #F2CF8E}
.sd-gm-mic{position:relative;width:72px;height:72px;border-radius:50%;border:0;background:#fff;cursor:pointer;padding:0;flex:none;box-shadow:0 6px 14px -8px rgba(60,40,0,.6)}
.sd-gm-mic svg{position:absolute;inset:0;width:72px;height:72px}.sd-gm-mic span{font-size:28px;position:relative}
.sd-gm-rec.on .sd-gm-mic{background:#FFE1EA;animation:gm-rec 1.2s infinite}
@keyframes gm-rec{0%,100%{box-shadow:0 0 0 0 rgba(217,87,122,.45)}50%{box-shadow:0 0 0 10px rgba(217,87,122,0)}}
.sd-gm-rmid{display:flex;flex-direction:column;gap:2px;flex:1;min-width:180px}.sd-gm-rl{font-size:14.5px;color:#7A5200}.sd-gm-rmid canvas{width:100%;max-width:360px;height:40px}
.sd-gm-rt{font-size:13px;color:#857E73}.sd-gm-takes{display:flex;flex-direction:column;gap:4px;width:100%}.sd-gm-take{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:13px;color:#5B4A2E}.sd-gm-take audio{height:34px;max-width:100%}
@media (max-width:700px){html.gm .sd-gm-rec{margin-left:0}}
/* 3.10 термометр */
html.gm .gm-gaugex .ia-pick{display:none}.sd-gm-gauge{display:none}
html.gm .sd-gm-gauge{display:flex;align-items:center;gap:8px;margin:6px 0 4px;max-width:440px;--lv:0;--hue:210}
.sd-gm-ge{font-size:12px;color:#857E73;white-space:nowrap}
.sd-gm-gt{position:relative;flex:1;height:30px;border-radius:15px;background:linear-gradient(180deg,#fff,#F3EEE4);border:2px solid #E2D6BF;display:flex;overflow:hidden;box-shadow:inset 0 3px 6px rgba(0,0,0,.08)}
.sd-gm-gf{position:absolute;left:0;top:0;bottom:0;width:calc(var(--lv) * 100%);background:linear-gradient(90deg,hsl(210 75% 62%),hsl(var(--hue) 78% 58%));transition:width .45s cubic-bezier(.3,1.3,.5,1);border-radius:15px;box-shadow:inset 0 6px 0 rgba(255,255,255,.35)}
.sd-gm-gs{position:relative;flex:1;border:0;background:none;font:700 13px system-ui;color:#857E73;cursor:pointer;border-left:1px dashed rgba(0,0,0,.08)}
.sd-gm-gs:first-child{border-left:0}.sd-gm-gs.on{color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.35);font-size:16px}
.sd-gm-gb{width:22px;height:22px;border-radius:50%;margin-left:-14px;background:hsl(var(--hue) 78% 58%);border:2px solid #E2D6BF;flex:none;transition:background .4s}
.sd-gm-gauge:not(.set) .sd-gm-gb{background:#fff}
/* 3.11 весы */
.sd-gm-scales{display:none}html.gm .sd-gm-scales{display:flex;flex-direction:column;align-items:center;margin:4px 0 6px 50px}
.sd-gm-scales svg{width:min(340px,100%);height:auto;overflow:visible}.sd-gm-scales text{font:700 15px var(--sd-font,system-ui);fill:#7A5200}
.sd-gm-beam,.sd-gm-pan{transition:transform .7s cubic-bezier(.3,1.4,.5,1)}.sd-gm-beam{transform-origin:160px 34px}.sd-gm-pan.l{transform-origin:48px 34px}.sd-gm-pan.r{transform-origin:272px 34px}
.sd-gm-side{font-size:14px;color:#5B4A2E}.sd-gm-scales.win .sd-gm-side b{color:#3FA35B}
.sd-gm-said{display:none}html.gm .sd-gm-said{display:inline-block;margin-left:8px;font:600 12.5px var(--sd-font,inherit);border:1.5px solid #F2CF8E;background:#fff;color:#857E73;border-radius:12px;padding:2px 9px;cursor:pointer;vertical-align:1px}
html.gm .sd-gm-said.on{background:#3FA35B;border-color:#3FA35B;color:#fff}
@media (max-width:700px){html.gm .sd-gm-scales{margin-left:0}}
@media (max-width:520px){.sd-gm-ge{display:none}html.gm .sd-gm-gauge{max-width:100%}}
@media (prefers-reduced-motion:reduce){html.gm *{animation:none!important;transition:none!important}}
}
/* 🎤 ответ голосом */
.sd-va-b{display:inline-grid;place-items:center;width:28px;height:28px;margin:0 2px 0 6px;padding:0;border-radius:50%;border:1.5px solid #E8D3F5;background:#FBF5FF;color:#7357F6;font-size:14px;line-height:1;cursor:pointer;vertical-align:middle;transition:transform .15s,background .15s}
.sd-va-b:hover{transform:scale(1.12);background:#F1E6FF}.sd-va-b.on{background:#FFE1EA;border-color:#D9577A;animation:gm-rec 1.1s infinite}
.match .sd-va-b{width:24px;height:24px;font-size:12px;margin:1px 0 0 6px;float:right}.match .sd-va-r{clear:both}
.sd-va-x{margin:6px 0 0 50px}
.sd-va-r{display:block;margin:4px 0 6px;padding:5px 10px;border-radius:12px;font-size:14px;line-height:1.45;background:#F6F1FF;border:1.5px solid #E4DBFF;color:#4B3AA8;max-width:100%;white-space:normal}
.sd-va-r.ok{background:#E9F7EC;border-color:#BFE5C8;color:#22663A}.sd-va-r.bad,.sd-va-r.near{background:#FFF1EC;border-color:#F6CDBF;color:#9A3412}.sd-va-r.open{background:#FFF8E6;border-color:#F2CF8E;color:#5B4A2E}
.sd-va-r.wait{background:#FBF5FF;color:#7357F6}
.sd-va-r.near{background:#FFF8E6;border-color:#F2CF8E;color:#7A5200}.sd-va-v.near{color:#9A6700}.sd-va-o{color:#3E7D52;font-size:13px}
.sd-ck-t{font-style:normal;border-radius:4px;padding:0 2px}.sd-ck-t.bad,.sd-ck-t.x{background:#FFD9D2;color:#B42318;text-decoration:underline wavy #D92D20 1px;text-underline-offset:3px}
.sd-ck-t.x{text-decoration:line-through #B42318}.sd-ck-t.near{background:#FFEDB3;color:#8A5A00}.sd-ck-t.mv{background:#FFE7D6;color:#B54708;border-bottom:2px dashed #E04F16;border-radius:2px}
.sd-ck-t.miss{color:#D92D20;font-weight:800;padding:0 1px;cursor:help}.sd-va-f{display:block;margin-top:2px}.sd-va-f i{color:#857E73;font-size:13px}
.sd-va-s{font-style:italic}.sd-va-v{margin-left:4px}.sd-va-k,.sd-va-n,.sd-va-l{display:block;margin-top:2px}.sd-va-k b{font-weight:600}.sd-va-n{color:#7A5200}.sd-va-l{color:#857E73;font-size:13px}
.match .sd-va-r{font-size:12.5px;padding:3px 8px}
.sd-gm-dmic{width:42px;height:42px;border-radius:50%;border:2px solid #E8D3F5;background:#FBF5FF;font-size:18px;cursor:pointer}
.sd-gm-dh.sd-va-r{margin:0 0 8px}
.sd-rec-b{margin-left:8px;flex:none;font:700 13px/1 var(--sd-font,system-ui,sans-serif);padding:6px 11px;border-radius:14px;border:1.5px solid #F3B5C4;background:#FFF0F3;color:#B4234A;cursor:pointer;white-space:nowrap}
.sd-rec-b:hover{background:#FFE1E8}.sd-rec-b.on{background:#D9244F;border-color:#D9244F;color:#fff;animation:gm-recb 1.4s infinite}
@keyframes gm-recb{0%,100%{box-shadow:0 0 0 0 rgba(217,36,79,.45)}50%{box-shadow:0 0 0 7px rgba(217,36,79,0)}}
@media print{.sd-va-b,.sd-rec-b,.sd-va-r,.sd-va-x,.sd-gm-dmic{display:none!important}}
@media print{.sd-gm-bar,.sd-gm-pill,.sd-gm-head,.sd-gm-menu,.sd-gm-flip,.sd-gm-deck,.sd-gm-rec,.sd-gm-gauge,.sd-gm-scales,.sd-gm-said,.sd-gm-say,.sd-gm-memo,.sd-gm-end,.sd-gm-thr{display:none!important}}` }
})();
