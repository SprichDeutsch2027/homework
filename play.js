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
    ru: { more: "Дальше", part: "Часть", menu: "Упражнения части", done: "Готово", did: "Сделано — дальше", skip: "Пропустить", back: "Назад", sheet: "📄 Лист", game: "По одному упражнению",
      of: (d, n) => `${d} из ${n}`, left: n => `ещё ${n}`, fin: "Часть пройдена!", finSome: (d, n) => `Сделано ${d} из ${n} упражнений`, toSkipped: n => `Вернуться к пропущенным (${n})`,
      hwFin: "Всё сделано — осталось отправить", again: "Пройти заново", lessonPage: "Страница урока", flipAll: "Перевернуть все", flipHint: "Нажми на карточку — увидишь перевод и пример.",
      swipe: "Тяни карточку вправо или влево — или нажми кнопку.", deckAgain: "🃏 Карточками ещё раз", rec: "Запиши себя", recStop: "Стоп", noMic: "Нет доступа к микрофону — разреши его в браузере.",
      take: "Запись", goal: "цель: 40–60 секунд", said: "сказано", side: "твоя сторона", pro: "ЗА", con: "ПРОТИВ", say: "Послушать", memo: "📌 Правило урока", close: "Закрыть",
      agree: ["совсем нет", "полностью"], cur: "сейчас здесь", tap: "Выбери упражнение", go: "Перейти",
      hwSend: "📤 Отправить преподавателю", hwBusy: "Отправляю…", hwOk: "✓ Отправлено", hwRetry: "📤 Попробовать ещё раз", hwToSend: "Открыть раздел «Отправить»", hwRemind: "Домашка ещё не у преподавателя — нажми кнопку ниже.", waitT: "Уже перелистнули — сначала ответьте или подождите несколько секунд" },
    uk: { more: "Далі", part: "Частина", menu: "Вправи частини", done: "Готово", did: "Зроблено — далі", skip: "Пропустити", back: "Назад", sheet: "📄 Аркуш", game: "По одній вправі",
      of: (d, n) => `${d} з ${n}`, left: n => `ще ${n}`, fin: "Частину пройдено!", finSome: (d, n) => `Зроблено ${d} з ${n} вправ`, toSkipped: n => `Повернутися до пропущених (${n})`,
      hwFin: "Усе зроблено — залишилося надіслати", again: "Пройти знову", lessonPage: "Сторінка уроку", flipAll: "Перевернути всі", flipHint: "Натисни на картку — побачиш переклад і приклад.",
      swipe: "Тягни картку вправо чи вліво — або натисни кнопку.", deckAgain: "🃏 Картками ще раз", rec: "Запиши себе", recStop: "Стоп", noMic: "Немає доступу до мікрофона — дозволь його в браузері.",
      take: "Запис", goal: "мета: 40–60 секунд", said: "сказано", side: "твій бік", pro: "ЗА", con: "ПРОТИ", say: "Послухати", memo: "📌 Правило уроку", close: "Закрити",
      agree: ["зовсім ні", "повністю"], cur: "зараз тут", tap: "Обери вправу", go: "Перейти",
      hwSend: "📤 Надіслати викладачу", hwBusy: "Надсилаю…", hwOk: "✓ Надіслано", hwRetry: "📤 Спробувати ще раз", hwToSend: "Відкрити розділ «Надіслати»", hwRemind: "Домашка ще не у викладача — натисни кнопку нижче.", waitT: "Вже перегорнули — спершу дайте відповідь або зачекайте кілька секунд" } };
  const T = TT[lang()];
  const txt = e => (e ? e.textContent || "" : "").replace(/\s+/g, " ").trim();
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const LSg = k => { try { return localStorage.getItem(k) } catch (e) { return null } };
  const LSs = (k, v) => { try { localStorage.setItem(k, v) } catch (e) { } };

  /* ---------- состояние ---------- */
  const KEY = "gm1:" + location.pathname + (/\/archive\.html$/.test(location.pathname) ? location.search : "");      // 📦 подборки Архива — у каждой своё
  let S = {}; try { S = JSON.parse(LSg(KEY) || "{}") || {} } catch (e) { S = {} }
  S.done = S.done || {}; S.said = S.said || {};
  const save = () => LSs(KEY, JSON.stringify(S));
  let ON;
  if (window.sdGmForce) ON = true;      // 📦 подборка Архива — всегда кругом (на маленьком экране круг сам уступит карточке)
  else if (/[?&]play=1\b/.test(location.search)) { ON = true; LSs("sd_gm", "1") }
  else if (/[?&]play=0\b/.test(location.search)) { ON = false; LSs("sd_gm", "0") }
  else ON = LSg("sd_gm") !== "0";      // 14.12: всё — в круге (и части уроков, и тест ДЗ); «📄 Лист» в меню запоминается (sd_gm = 0)

  /* ---------- карточки: упражнения и памятка; заголовки разделов — подписью над карточкой ---------- */
  const HWT = !/\/lessons\//.test(location.pathname) && !/\/archive\.html$/.test(location.pathname);      // 14.12: тест домашнего задания (страница в корне сайта)
  if (HWT) document.documentElement.classList.add("gm-hwt");
  const G = [], INFO = []; let sec = null, lvl = null, pics = [];
  [...page.children].forEach(el => {
    const c = el.classList;
    if (c.contains("sec")) { sec = el; lvl = null }
    else if (c.contains("lvl")) lvl = el;
    else if (c.contains("pic")) pics.push(el);
    else if (c.contains("rule")) G.push({ kind: "memo", el, els: [el], sec, lvl: null });
    else if (c.contains("ex") && !c.contains("lx-ghost")) { G.push({ kind: "ex", el, els: pics.concat(el), sec, lvl }); pics = [] }
    /* 13.12: прочие блоки страницы после упражнения (листы экзамена ЕПД .epx и т. п.) — часть этого упражнения: видны только с ним.
       Лист экзамена (sheet) в круг не вписать — на нём круг уступает место обычной карточке */
    else if (G.length && el.nodeType === 1 && !/^(SCRIPT|STYLE|LINK|TEMPLATE)$/.test(el.tagName) && !el.matches(".chap,.subt,.sc-bar,.foot,.lnav,.dc-ground,.dc-layer,.lk-stkrow,.sd-gm-head,.sitebar") && G[G.length - 1].kind === "ex") {
      const g = G[G.length - 1]; g.els.push(el); el.classList.add("gm-x"); if (c.contains("epx")) g.sheet = true }
    /* 13.12: всё, что стоит на странице до первого упражнения и не шапка (цель урока .goal, подзаголовок, теги MSA, вступление…), — в игре не висит над каждым
       упражнением, а лежит под 🎯 на ободке */
    else if (!G.length && el.nodeType === 1 && !/^(SCRIPT|STYLE|LINK|TEMPLATE|SVG)$/i.test(el.tagName) && !el.matches(".chap,.dc-ground,.dc-layer,.lk-stkrow,.sd-gm-head,.sitebar,.lnav,.foot") && txt(el).trim()) { el.classList.add("gm-x"); INFO.push(el) }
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
    g.oral = HWT ? /🎤|🗣/u.test(g.emo) : /^3\./.test(g.num);
    if (HWT && !g.num) g.num = g.emo;          // «Перед началом» — без номера
  });
  const N = G.length;
  /* игровой режим — только для страниц, где каждое упражнение с номером (части уроков навыков); страницы-тесты с полем имени и «Отправить» (DTZ 3) — листом, 🎤 остаётся */
  const GAME_OK = HWT || G.every(g => g.kind === "memo" || /^(П|\d+\.\d+|[A-ZÄÖÜ]{1,2}\d{1,2}|\+\d{1,2})$/.test(g.num));      // 14.12: тест ДЗ — тоже кругом; 17.12: «+1…» — доп. упражнения (extra1.html)
  const partNo = txt(page.querySelector(".chap .bubble")) || "";
  const footT = txt(page.querySelector(".foot span")); const partName = footT.split(" · ").slice(1).join(" · ") || "";
  const nav = page.querySelector(".lnav"), navNext = nav && nav.querySelector("a.next"), navHome = nav && nav.querySelector("a:not(.next)");
  const memoG = G.find(g => g.kind === "memo");
  const PBASE = ((document.currentScript && document.currentScript.src) || "").replace(/play\.js(\?.*)?$/, "") || "/homework/";
  /* 15.12 (рассинхрон во время урока): номер версии play.js — уходит собеседнику в состоянии «gm» (pv). Выложили новую версию посреди урока —
     у двоих разный код синхронизации, и один «бросает» другого между пунктами. Кто старее — перезагружает страницу урока сам (см. pvSeen). */
  const PV = +((((document.currentScript && document.currentScript.src) || "").match(/[?&]v=(\d+)/) || [])[1] || 0);
  if (/[?&]sdr=\d+/.test(location.search)) try { const u = new URL(location.href); u.searchParams.delete("sdr"); history.replaceState(history.state, "", u.pathname + u.search + u.hash) } catch (e) { }
  let ROLE = "s", QUIET = 0;
  let cur = Math.min(Math.max(0, +S.cur || 0), N - 1), busy = false;
  /* 16.12 (жалоба преподавателя: «у меня перелистывается на одну страницу, а у ученика на другую»): порядок переходов в видеоуроке.
     NS — номер последнего перехода (упражнение или страница), растёт при каждом СВОЁМ переходе и уходит в состоянии (st.ns).
     Сообщение собеседника со старым номером — устаревшее (пришло позже моего перехода): не возвращает меня назад, а я заново шлю своё место.
     Одинаковые номера и разные упражнения (оба нажали одновременно) — ведёт преподаватель. Переход по сообщению собеседника номер не увеличивает (NAV_R). */
  let NS = 0, NAV_R = 0, pendSt = null, pendT = 0;
  const navMine = () => { if (!NAV_R) NS++ };
  /* 19.12 (просьба преподавателя: «я нажал “Далі”, ученик тоже — и мы не на следующей странице, а через одну»): в уроке вдвоём «Далі» / колесо вниз /
     «Пропустити» / → двигают на ОДИН шаг на двоих. После шага вперёд (своего, собеседника или автоперехода) следующий шаг вперёд — только когда на новой странице
     началась работа (нажатие в упражнении, ввод, ответ — свой или собеседника) или прошло 15 с. Номера упражнений на ободке, лампочки, ‹ и меню — без ограничения. */
  const FWD_MS = 15000, FWD = { t: 0, act: true }; let PEER = false;
  const fwdMark = () => { FWD.t = Date.now(); FWD.act = false };
  const fwdLock = () => PEER && !FWD.act && Date.now() - FWD.t < FWD_MS;
  const fwdTry = () => { if (!fwdLock()) return true; fwdBlocked(); return false };

  /* ---------- стили ---------- */
  const css = document.createElement("style"); css.id = "sd-gm-css"; css.textContent = CSS(); document.head.appendChild(css);

  /* ---------- подпись над карточкой и нижняя панель ---------- */
  const head = document.createElement("div"); head.className = "sd-gm-head";
  const bar = document.createElement("div"); bar.className = "sd-gm-bar"; bar.setAttribute("role", "toolbar");
  bar.innerHTML = `<button type="button" class="sd-gm-cmp" aria-label="${esc(T.menu)}" title="${esc(T.menu)}">${compassSvg()}<b class="sd-gm-cnt"></b></button>
    <button type="button" class="sd-gm-prev" aria-label="${esc(T.back)}" title="${esc(T.back)}">‹</button>
    ${memoG ? `<button type="button" class="sd-gm-memob" title="${esc(T.memo)}" aria-label="${esc(T.memo)}">📌</button>` : ""}
    <button type="button" class="sd-gm-skip" title="${esc(T.skip)}" aria-label="${esc(T.skip)}"><svg class="sd-gm-i" viewBox="0 0 24 24" aria-hidden="true"><path d="m5.5 6.5 5.5 5.5-5.5 5.5M12 6.5l5.5 5.5-5.5 5.5M19.5 6v12"/></svg><span class="sd-gm-skt">${esc(T.skip)}</span></button>
    <button type="button" class="sd-gm-ok"><svg class="sd-gm-okr" viewBox="0 0 56 56" aria-hidden="true"><circle cx="28" cy="28" r="25.5"/><circle class="fg" cx="28" cy="28" r="25.5" stroke-dasharray="0 161" transform="rotate(-90 28 28)"/></svg><svg class="sd-gm-i sd-gm-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="m5.5 12.5 4.3 4.3 8.7-9.3"/></svg><svg class="sd-gm-i sd-gm-in" viewBox="0 0 24 24" aria-hidden="true"><path d="m9.5 5.5 6.5 6.5-6.5 6.5"/></svg><span class="sd-gm-okt">✓ ${esc(T.done)}</span><small class="sd-gm-okn"></small><span class="sd-gm-okm">${esc(T.more)} ›</span></button>`;
  const pill = document.createElement("button"); pill.type = "button"; pill.className = "sd-gm-pill"; pill.textContent = T.game;
  bar.querySelector(".sd-gm-cmp").onclick = () => menuOpen();
  /* 25.12 (жалоба преподавателя: «тест исчезает при возврате на предыдущее слово»): пока в 1.1 открыт тест «Вгадай!» (mind.js), ‹ › и стрелки листают его слова */
  const miNav = (d, dry) => { try { const M = window.sdMind, g = G[cur]; return M && M.nav && g ? M.nav(g.el, d, (g.cks && g.ck) || 0, dry) : false } catch (e) { return false } };
  const miOn = () => { try { const M = window.sdMind, g = G[cur]; return !!(M && M.testOn && g && M.testOn(g.el)) } catch (e) { return false } };
  /* 28.12: итог теста пройден — сразу следующее упражнение (с отметкой «сделано»), карточки коллажа не открываются */
  const miNext = () => { if (!fwdTry()) return; fwdMark(); doneCur() };
  const miFwd = () => { const r = miNav(1); if (r === "next") miNext(); return !!r };
  const miBack = () => { const r = miNav(-1); if (r === "out") { if (cur > 0) go(cur - 1, -1); return true } return !!r };
  bar.querySelector(".sd-gm-prev").onclick = () => { if (miBack()) return; const g = G[cur]; if (g && g.cks && g.ck > 0) return ckGo(g.ck - 1); if (ltGo(g, -1)) return; if (cur > 0) go(cur - 1, -1) };
  bar.querySelector(".sd-gm-skip").onclick = () => { if (!fwdTry()) return; fwdMark(); if (cur < N - 1) go(cur + 1, 1); else endScreen() };
  /* 14.12 (вечер): на последней странице упражнения кнопка активна всегда: всё сделано — «✓ Готово», нет — «Дальше ›» (к следующему упражнению, без отметки «сделано») */
  bar.querySelector(".sd-gm-ok").onclick = () => { if (miFwd()) return; if (!fwdTry()) return; fwdMark(); const g = G[cur]; if (g && g.cks && g.ck < g.cks.length - 1) return ckGo(g.ck + 1);
    if (ltGo(g, 1)) return;
    if (HWT && window.hwx && !S.done[cur] && window.hwx.tryCheck(g.el)) return;      // всё вписано, но не проверено — сначала проверка, потом дальше
    const p = prog(g); if (p.need && p.have < p.need && !S.done[cur]) { if (cur < N - 1) go(cur + 1, 1); else endScreen(); return } doneCur() };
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
    else { if (bar.parentNode) bar.remove(); head.remove(); G.forEach(g => { g.els.forEach(e => e.classList.remove("gm-show", "gm-card")); ltPaint(g) }); recStopAll(); document.body.appendChild(pill); ringOff(); popHide() }
    stdTick(); gmPush();
  }

  function render(i) {
    recStopAll(); if (RD.on && RD.g !== G[i]) rdStop(); setTimeout(() => { try { rdAutoTick() } catch (e) { } }, 250);      // 17.12: 📖 у ученика — почти сразу (было 0,9 с)
    G.forEach((g, k) => g.els.forEach(e => { e.classList.toggle("gm-show", k === i); e.classList.toggle("gm-card", k === i && e === g.el) }));
    page.querySelectorAll(":scope>.sc-bar").forEach(b => b.classList.toggle("gm-show", !!G[i] && b.dataset.ex === G[i].num));      // самопроверка ЕПД — только у своего упражнения
    cur = i; S.cur = i; save();
    const g = G[i];
    head.innerHTML = `<span class="sd-gm-sec">${esc(g.secT || "")}</span>${g.lvlT ? `<span class="sd-gm-lvl">${esc(g.lvlT)}</span>` : ""}` +
      `${S.done[i] ? `<span class="sd-gm-dn">✓</span>` : ""}<span class="sd-gm-pos">${i + 1} / ${N}</span>`;
    page.insertBefore(head, g.els[0]);
    enhance(g); if (g.mir) mirOff(g);
    g.ck = (S.ck && +S.ck[i]) || 0; g.ckK = undefined; g.pi = null; g.piSent = null; if (typeof popHide === "function") popHide();      // 16.12: при каждом входе своё деление сообщается заново (иначе у собеседника 4 пары на странице, у меня 2)
    upd(); gmPush(!stAfter); ringFit(true); stdTick(); try { khEx(g) } catch (e) { }          // 15.12: своя смена упражнения уходит всегда (не глушится «тишиной» после чужого сообщения — иначе собеседник оставался на старом)          // 15.12: таблички тем упражнения (Sprich-Kern)
    if (stAfter) { const x = stAfter; stAfter = null; if (+x.cur === i) alignSt(x) }
  }
  function scrollToCard() {
    if (RG.on) return;
    if (STDON()) return window.scrollTo(0, 0);
    const y = head.getBoundingClientRect().top + window.scrollY - 112;
    if (Math.abs(window.scrollY - Math.max(0, y)) > 4) window.scrollTo({ top: Math.max(0, y), behavior: "auto" });
  }
  function go(i, dir) {
    if (i === cur || i < 0 || i >= N || busy) return;
    navMine(); dir = dir || (i > cur ? 1 : -1); if (dir < 0) fwdAct();
    const old = G[cur];
    if (RM) { render(i); scrollToCard(); return }
    busy = true; if (RG.on) { spin(dir * 34, dir > 0 ? "next" : "prev", G[i]); document.documentElement.classList.add(dir > 0 ? "gm-sw-l" : "gm-sw-r"); setTimeout(() => document.documentElement.classList.remove("gm-sw-l", "gm-sw-r"), 900) }
    old.els.forEach(e => e.classList.add(dir > 0 ? "gm-out-l" : "gm-out-r"));
    setTimeout(() => {
      old.els.forEach(e => e.classList.remove("gm-out-l", "gm-out-r"));
      render(i); scrollToCard();
      const ne = G[i].els, cl = dir > 0 ? "gm-in-r" : "gm-in-l";
      ne.forEach(e => e.classList.add(cl)); head.classList.add("gm-in-h");
      setTimeout(() => { ne.forEach(e => e.classList.remove(cl)); head.classList.remove("gm-in-h"); busy = false }, 560);
    }, 290);
  }


  /* =================== ⭕ Круг v4 (12.12 вечер, четвёртая просьба преподавателя; v1–v3 — HANDOFF §74–74б) ===================
     На компьютере (≥ 960×600, игровой режим) урок — в круге: внешний край ободка касается верха и низа окна, для длинного куска круг чуть вытягивается в овал.
     • Внутри круга — ТОЛЬКО компоненты упражнения на светлом фоне: без названия, условия, картинок, стикеров, 🎤, «Запиши себе».
       Раскладка «линзой»: каждый блок (пункт, абзац, пары, карточки) получает ширину хорды круга на своей высоте — текст занимает всю плоскость круга, а не квадрат.
       Шрифт — удобный (zoom 0,9–1,05); не помещается — кусок меньше (по 3 → 2 → 1 пункту), потом овал шире, и только потом мельче.
       Пары 8 × 8 — по 4 × 4: к левым пунктам куска — их правые ответы из ключа (check.json), логика задания та же.
     • Ободок: сверху — окна видео (Sprich Meet кладёт их поверх ободка, содержимое под ними не ставится); слева — «Граматика / Лексика / Говоріння»
       и номера упражнений (текущий подсвечен); справа сверху — инструменты: ℹ️ задание, 💡 подсказки (рамки с фразами, стикеры), 🎤, 🔄, ↺, 🔑, ☐ пройдено;
       справа — 🧑‍🏫 доска и ✨ AI (mn.js); снизу — ‹, Готово / Далі, Пропустити, компас-меню. Кнопки при наведении подсвечиваются.
     • Вид: холодные «взрослые» цвета, гладкие края с тенью, узор-«безель» на ободке, иней по краям; снаружи — полупрозрачный круг для дошечек и пометок (mn.js).
     • Смена упражнения: внутри кусок уезжает/въезжает, на ободке безель поворачивается, номер подсвечивается, дошечки прилетают. */
  const IN_MEET = (() => { try { return window.parent !== window && /\/meet\.html$/.test(window.parent.location.pathname) } catch (e) { return false } })();
  let BAND = 78; const DEG = 57.2958;      // 13.12: ободок шире (было 64) — три грани; на невысоких экранах уже (bandFor), чтобы упражнения вписывались
  const ringEl = document.createElement("div"); ringEl.className = "sd-gm-o"; ringEl.setAttribute("aria-hidden", "true");
  ringEl.innerHTML = `<div class="sd-gm-o1"></div><div class="sd-gm-o2"></div><div class="sd-gm-o3"></div>`;
  const navEl = document.createElement("nav"); navEl.className = "sd-gm-nav"; navEl.setAttribute("aria-label", T.menu);
  const ckEl = document.createElement("div"); ckEl.className = "sd-gm-ck";
  let RG = { on: false }, rgT = 0, rgBusy = false, rgNat = 0, rgPend = false, rot = 0, rgQ = 1, rgZ = 1;
  const STDF = () => { try { return localStorage.getItem("sd_std") === "1" } catch (e) { return false } };      // ▭ 24.12: стандартный вид — без круга (std.js)
  const STDON = () => ON && !RG.on && !!window.sdStdOn;
  const ringWant = () => ON && !STDF() && !(G[cur] && (G[cur].sheet || G[cur].noRing === innerWidth + "x" + innerHeight && !miOn())) && innerWidth >= 960 && innerHeight >= 600 && !(window.matchMedia && matchMedia("print").matches);
  /* 14.12: окна видео — всегда внутри круга, вверху (любое упражнение); meet.js даёт варианты размера sdRingInC «низ окон:ширина,…» от больших к меньшим,
     упражнение берёт самый крупный, с которым вписывается (g.vk → sdRing.vk) */
  const vidC = () => { const s = IN_MEET && typeof window.sdRingInC === "string" ? window.sdRingInC : ""; return s ? s.split(",").map(x => x.split(":").map(Number)).filter(x => x[0] > 0) : [] };
  const vidK = () => { const C = vidC(), g = G[cur]; return C.length && !(g && g.vidOut === innerWidth + "x" + innerHeight) ? Math.max(0, Math.min(C.length - 1, (g && g.vk) || 0)) : -1 };
  /* 25.12: последняя ступень для «хочется крупнее» — самые маленькие окна (sdRingInS) берутся, только если упражнение иначе не помещается */
  const vidL = () => { const n = vidC().length - 1, s = +window.sdRingInS; return s > 0 && s === n ? n - 1 : n };
  const vidIn = () => !!(G[cur] && vidK() >= 0) || !!(IN_MEET && +window.sdRingInTop > 0 && G[cur] && G[cur].fx && !vidC().length && G[cur].vidOut !== innerWidth + "x" + innerHeight);      // сцена в видеоуроке: окна — внутри круга, вверху (meet.js)
  const ringTop = () => IN_MEET ? (vidK() >= 0 ? vidC()[vidK()][0] : vidIn() ? +window.sdRingInTop : +window.sdRingTop > 0 ? +window.sdRingTop : 150) : 0;
  let rnS = 7; const rn = () => (rnS = rnS * 16807 % 2147483647) / 2147483647;
  const RTX = { uk: { goal: "Мета уроку", rep: "Повторення", chk: "Перевірити себе", lex: "Лексика", gram: "Граматика", speak: "Говоріння", task: "Завдання", hints: "Підказки", kw: "Ключові слова уроку", nw: "Нові слова у цій вправі", nwNo: "Нових слів немає — усі вже траплялися в уроці", nwLd: "Sprich-Kern шукає нові слова…", mic: "Відповісти голосом", flip: "Перевернути всі", page: "📘 Сторінка уроку", mine: "📚 Мої уроки", close: "Закрити" },
               ru: { goal: "Цель урока", rep: "Повторение", chk: "Проверить себя", lex: "Лексика", gram: "Грамматика", speak: "Говорение", task: "Задание", hints: "Подсказки", kw: "Ключевые слова урока", nw: "Новые слова в этом упражнении", nwNo: "Новых слов нет — все уже встречались в уроке", nwLd: "Sprich-Kern ищет новые слова…", mic: "Ответить голосом", flip: "Перевернуть все", page: "📘 Страница урока", mine: "📚 Мои уроки", close: "Закрыть" } }[lang()] ;
  const secShort = g => { const s = String(g.secT || "").toLowerCase();
    if (/повтор|wiederh|review|repeat/.test(s) || g.num === "П") return RTX.rep;
    if (/лекси|слов|vocab|wort/.test(s)) return RTX.lex; if (/грам|правил|gramm/.test(s)) return RTX.gram; if (/говор|мовл|розмов|разгов|speak|sprech/.test(s)) return RTX.speak;
    const p = String(partNo || ""); return p === "1" ? RTX.lex : p === "2" ? RTX.gram : p === "3" ? RTX.speak : String(g.secT || "").split(/[·|:—]/)[0].replace(/[^\p{L}\s-]/gu, "").trim().slice(0, 18) };
  /* точка на ободке: угол по часовой от 12 часов; овал — полуоси (ax, ay) */
  const onRim = (deg, k) => { const a = deg / DEG, ax = RG.Rx + BAND * (k == null ? .5 : k), ay = RG.R + BAND * (k == null ? .5 : k); return [RG.cx + Math.sin(a) * ax, RG.cy - Math.cos(a) * ay] };
  const ellD = (cx, cy, a, b) => `M${(cx - a).toFixed(1)} ${cy.toFixed(1)}a${a.toFixed(1)} ${b.toFixed(1)} 0 1 0 ${(2 * a).toFixed(1)} 0a${a.toFixed(1)} ${b.toFixed(1)} 0 1 0 ${(-2 * a).toFixed(1)} 0Z`;
  function ringArt(Rx, R, O2x, O2y) {   // рисунок ободка — ring.js (SDR.art, общий с Архивом); без него — простой круг
    const W_ = 2 * O2x + 40, H_ = 2 * O2y + 40, c = W_ / 2, d = H_ / 2;
    if (window.SDR && window.SDR.art) { const [b0, b1] = window.SDR.art(Rx, R, O2x, O2y, BAND); return [b0, b1, rimSvg(c, d)] }
    const Ox = Rx + BAND, Oy = R + BAND;
    return [`<svg width="${W_}" height="${H_}" viewBox="0 0 ${W_} ${H_}"><path d="${ellD(c, d, Ox, Oy)}" fill="#D3DDE8"/><path d="${ellD(c, d, Rx, R)}" fill="#FAFCFE"/></svg>`, `<svg width="${W_}" height="${H_}"></svg>`, rimSvg(c, d)];
  }
  /* ---------- куски упражнения ---------- */
  /* 26.12 (ученик: «задания для письма не отображались»): на ноутбуке поле для текста уезжало на последнюю подстраницу, уже без плана. Одно поле в упражнении — не делим */
  const hwWrite = el => el.querySelectorAll("textarea:not(.out)").length === 1 && !el.querySelector(".opts,.match,input:not([type=hidden])");
  /* 29.12 (преподаватель: «слова для вставки — под текстом, текст необязательно весь, шрифт крупнее, слова всегда перед глазами»; epd6 1.3): связный текст с пропусками и рамкой слов.
     Рамка — в круге под текстом (не под 💡) и стоит на одном месте на всех страницах; текст — по 2–3 предложения (span.gm-sn: одним абзацем он раньше не делился), шрифт на всех страницах один.
     Без круга (телефон, стандартный вид) рамка прилипает к низу экрана, пока текст на экране. Тест ДЗ — рамка тоже под предложениями (CSS gm-hwt) */
  const bkTxt = g => !!(g && !HWT && !g.sheet && g.el.querySelector(".reading .gap") && g.el.querySelector(".box.bank,.box.ia-bank"));
  const BK_ABB = /(?:^|[\s(„"«])(?:z\.\s?B|d\.\s?h|u\.\s?a|bzw|ca|Dr|Prof|Hr|Fr|Nr|St|Str|usw|etc|inkl|Mr|Mrs|Ms|vs|\d{1,2}|\p{Lu})\.$/u;
  function snWrap(p) {                     // абзац → предложения; сами пропуски не пересоздаются (на них держатся ответы и синхронизация)
    if (p.querySelector(":scope>.gm-sn")) return; const cut = [];
    [...p.childNodes].forEach(n => { if (n.nodeType !== 3) return; let m; const pv = n.previousSibling, re = /[.!?…][“”"»)]*\s+(?=[„“"«(–—]*\s*[\p{Lu}\d])/gu;
      const m0 = pv && pv.nodeType === 1 && /[.!?…][“”"»)]*$/.test(pv.textContent) && n.data.match(/^\s+(?=[„“"«(–—]*\s*[\p{Lu}\d])/u); if (m0) cut.push([n, m0[0].length]);
      while ((m = re.exec(n.data))) if (!BK_ABB.test(n.data.slice(0, m.index + 1))) cut.push([n, m.index + m[0].length]) });
    if (!cut.length) return; const first = new Set();
    for (let i = cut.length - 1; i >= 0; i--) { const [n, at] = cut[i]; first.add(at < n.data.length ? n.splitText(at) : n.nextSibling) }
    let sp = null; [...p.childNodes].forEach(n => { if (!sp || first.has(n)) { sp = document.createElement("span"); sp.className = "gm-sn"; p.insertBefore(sp, n) } sp.appendChild(n) });
  }
  function bkUnits(g) {
    const U = []; g.el.querySelectorAll(".reading p:not(.hint)").forEach(p => { if (txt(p).length > 160) snWrap(p); const S_ = [...p.querySelectorAll(":scope>.gm-sn")]; S_.length ? U.push(...S_) : U.push(p) });
    return U.length >= 2 ? { kind: "read", bk: 1, U } : null;
  }
  function ckUnits(g) {                    // { kind, U } — что делить; null — упражнение целиком
    const el = g.el, fg = el.querySelector(".sd-gm-fg");
    if (fg) { const U = [...fg.children].filter(x => x.classList.contains("sd-gm-fc")); return U.length > 4 ? { kind: "fc", U } : null }
    if (HWT && el.querySelector("#spgo")) return null;      // 23.12: говорение теста — одной страницей: план, запись и плеер вместе
    if (HWT && hwWrite(el)) return null;      // 26.12: письмо теста — тоже одной страницей: план и поле для текста вместе
    const m = el.querySelector(".match");
    if (m && m.querySelector(":scope>.cb,:scope>.cb1")) { const cells = [...m.children].filter(x => !/^(svg)$/i.test(x.tagName) && !x.classList.contains("sd-gm-thr") && !x.classList.contains("lx-lines")), rows = [];
      for (let i = 0; i + 2 < cells.length; i += 3) rows.push([cells[i], cells[i + 1], cells[i + 2]]);
      if (rows.length > 4) return { kind: "match", U: rows, m } }
    if (bkTxt(g)) return bkUnits(g);
    const lt = ltPlan(g); if (lt) return { kind: "list", U: lt.U, lt: 1 };      // 24.12: 🎧 «Лото змісту» — по одной записи (см. «Лото по шагам»)
    if (el.querySelector("img.collage,table.loto,.sd-gm-deck") || /^3\.11$/.test(g.num)) return null;
    if (g.kind === "memo") { const U = [...el.children].filter(c => !/^(SCRIPT|STYLE|svg|H2|H3)$/i.test(c.tagName) && !c.matches(".lk-fr,.lk-stks,.lk-stkrow,.box,.task,.pic,.side")); return U.length >= 3 ? { kind: "memo", U } : null }
    /* пункты .it без текста для чтения — «список» (сцена); всё прочее — общий обход: абзацы текста, пункты ol/ul, строки больших таблиц, левый столбец
       простых пар (правый виден всегда), реплики, строки для письма — и деление по объёму (13.12: раньше такие упражнения не делились и сжимались до нечитаемого) */
    const its = [...el.querySelectorAll(".it")].filter(x => !x.closest(".reading"));
    if (!el.querySelector(".reading") && its.length) { const U = []; its.forEach(b => [...b.children].forEach(c => { if (!/^(SCRIPT|STYLE|svg|H2|H3)$/i.test(c.tagName) && !c.matches(".lk-fr,.lk-stks,.lk-stkrow,.box,.task,.pic,.side")) U.push(c) }));
      if (U.length >= 3 && U.every(u => u.tagName === "P" || u.tagName === "LI")) return { kind: "list", U } }
    const U = ckWalk(g); return U.length >= 2 ? { kind: "read", U } : null;
  }
  /* 13.12: единицы, скрытые в круге (вспомогательные блоки и т. п.), в куски не идут — иначе бывал пустой кусок (вторая страница памятки) */
  function ckSeen(g, K) {
    if (!K || K.kind === "match" || K.kind === "fc") return K;
    const off = [...g.el.querySelectorAll(".gm-ck-off")]; off.forEach(x => x.classList.remove("gm-ck-off"));
    const U = K.U.filter(u => u.getClientRects().length && getComputedStyle(u).visibility !== "hidden"); off.forEach(x => x.classList.add("gm-ck-off"));
    return U.length >= (K.kind === "list" ? 2 : 2) ? Object.assign({}, K, { U }) : null;
  }
  function ckWalk(g) {
    const U = [], skip = ".lk-fr,.lk-stks,.lk-stkrow,.box,.task,.pic,.side,.sd-gm-head,.dc-layer,.sd-gm-rec,.sc-bar,.sd-va-x,.sd-gm-dmic";
    const sit = c => c.matches(".reading") && secShort(g) === RTX.speak && c.nextElementSibling && c.nextElementSibling.matches(".it") && c.nextElementSibling.querySelector(".n");
    const walk = box => [...box.children].forEach(c => {
      if (/^(SCRIPT|STYLE|svg|H2|H3)$/i.test(c.tagName) || c.matches(skip)) return;
      if (HWT && c.matches("p.it") && c.querySelector("button")) return;      // 14.12: «Проверить» теста ДЗ — на каждом куске, не отдельной страницей
      if (HWT && c.matches(".it") && c.querySelector("textarea")) return U.push(c);      // поле письма со счётчиком слов — одной единицей
      if (sit(c)) return U.push(c);
      if (/^(OL|UL)$/.test(c.tagName) && c.children.length > 1) return [...c.children].forEach(li => U.push(li));
      if (c.tagName === "TABLE") { const rows = [...c.querySelectorAll("tr")].filter(r => r.querySelector("td")); return rows.length >= 4 ? rows.forEach(r => U.push(r)) : U.push(c) }
      const mc = c.matches(".match") ? [...c.children].filter(x => x.tagName === "DIV" && !x.matches(".lx-lines,.sd-gm-thr")) : [];
      if (mc.length === 2 && !c.querySelector(":scope>.cb,:scope>.cb1")) { const L = [...mc[0].children]; return L.length >= 4 ? L.forEach(x => U.push(x)) : U.push(c) }
      if (c.matches(".it,.reading") || (c.tagName === "DIV" && !c.className && c.children.length && ![...c.childNodes].some(n => n.nodeType === 3 && n.data.trim()))) return walk(c);
      U.push(c) });
    walk(g.el); return U;
  }
  function ckOpts(g, K) {                   // варианты деления — от крупных кусков к мелким
    if (!K) return [null];
    const U = K.U, n = U.length, even = per => { const k = Math.ceil(n / per), p = Math.ceil(n / k), out = []; for (let i = 0; i < n; i += p) out.push(U.slice(i, i + p)); return out };
    if (K.kind === "fc") return [6, 5, 4, 3].filter((p, i, a) => i === 0 || Math.ceil(n / p) !== Math.ceil(n / a[i - 1])).map(even);
    if (K.kind === "match") { if (!mKeyOk(g, U)) return [null];
      const UL = U.filter(r_ => txt(r_[0]).trim()), nl = UL.length, evL = per => { const k = Math.ceil(nl / per), p = Math.ceil(nl / k), out = []; for (let i = 0; i < nl; i += p) out.push(UL.slice(i, i + p)); return out };
      /* 15.12: страницы — поровну (размеры отличаются не больше чем на 1) и не меньше 2 пар на странице: по одной паре ответ виден сразу,
         а «4, потом 1–2» ломало упражнение. Деление одно на всё упражнение (ringFit: apPi — все страницы вписываются) */
      const evB = k => { const out = [], b = Math.floor(nl / k), x = nl % k; let i = 0; for (let j = 0; j < k; j++) { const c = b + (j < x ? 1 : 0); out.push(UL.slice(i, i + c)); i += c } return out };
      const ks = [...new Set([4, 3, 2].map(p => Math.max(1, Math.min(Math.ceil(nl / p), Math.floor(nl / 2)))))];
      return ks.map(evB) }
    if (K.lt) return g.fx ? [even(1)] : [null];      // лото: по одной записи; ☰ «списком» — всё целиком, как раньше
    if (K.kind === "list") return g.fx ? [even(1)] : [3, 2, 1].map(even);
    if (K.bk) return bkPages(U);
    if (ckText_(g, K)) return ckEven(U);
    /* 13.12: единица без текста (строки для ответа, пустые поля) не начинает новый кусок — остаётся с текстом, к которому относится (иначе «пустая страница») */
    const blank = U.map(u => !txt(u).trim()), len = U.map(u => txt(u).length), byBudget = b => { const out = []; let c_ = [], s = 0; U.forEach((u, i) => { const w = K.kind === "memo" && u.tagName === "TABLE" ? Math.max(len[i], 160) : len[i];
      if (c_.length && !blank[i] && (s + w > b || c_.length >= 4)) { out.push(c_); c_ = []; s = 0 } c_.push(u); s += w }); if (c_.length) out.push(c_); return out };
    return (K.kind === "memo" ? [320, 220, 140, 1] : [420, 300, 200, 1]).map(byBudget);
  }
  /* 22.12 (преподаватель: «режет текст на слишком много частей», be23_U13 1.3 в видеоуроке): связный текст делим на МИНИМУМ страниц и поровну.
     Раньше набирали абзацы подряд до бюджета 420 / 300 / 200 знаков: на ноутбуке ученика не влезало 300 — сразу «по 200», одна фраза на странице, и то же у преподавателя.
     Теперь варианты — k, k + 1, k + 2 … страниц (k — сколько нужно, чтобы страница была не длиннее ≈ 450–500 знаков); границы — где самая длинная страница короче всего.
     Вес абзаца — без вписанного в пропуски (иначе у двух экранов деление разошлось бы) */
  function bkPages(U) {                    // 29.12: текст с рамкой слов — от 1 страницы на ≈ 420 знаков (обычно 2–4, тесный экран — до 6), поровну; на каждой есть пропуск
    const n = U.length, gp = U.map(u => u.querySelectorAll(".gap").length), w = U.map(u => { const G_ = [...u.querySelectorAll(".gap")]; return Math.max(30, txt(u).length - G_.reduce((a, x) => a + txt(x).length, 0) + G_.length * 12) });
    const W_ = [0], N_ = [0]; w.forEach((x, i) => { W_.push(W_[i] + x); N_.push(N_[i] + gp[i]) });
    const cut = k => { let best = null; const go = (i, left, acc, mx) => { if (best && mx >= best[0]) return; if (left === 1) { if (N_[n] > N_[i]) { const v = Math.max(mx, W_[n] - W_[i]); if (!best || v < best[0]) best = [v, acc.concat(n)] } return }
      for (let j = i + 1; j <= n - left + 1; j++) if (N_[j] > N_[i]) go(j, left - 1, acc.concat(j), Math.max(mx, W_[j] - W_[i])) }; go(0, k, [], 0); return best && best[1].map((j, x, a) => U.slice(x ? a[x - 1] : 0, j)) };
    const k0 = Math.max(1, Math.min(3, Math.ceil(W_[n] / 420))), out = []; for (let k = k0; k <= Math.min(6, n); k++) { const P = cut(k); if (P) out.push(P) }
    return out.length ? out : [[U]];
  }
  const ckText_ = (g, K) => !!(K && K.kind === "read" && K.U.length > 2 && K.U.every(u => u.tagName === "P" && u.closest(".reading") && !u.closest(".it")));
  function ckEven(U) {
    const n = U.length, w = U.map(u => { const gp = [...u.querySelectorAll(".gap")]; return Math.max(50, txt(u).length - gp.reduce((a, x) => a + txt(x).length, 0) + gp.length * 12) + 25 }), blank = U.map(u => !txt(u).trim() && !u.querySelector(".gap"));
    const sum = [0]; w.forEach(x => sum.push(sum[sum.length - 1] + x));
    const F = [[0].concat(Array(n).fill(1e9))], B = [[]];      // F[k][i] — самая длинная страница, если первые i абзацев разложить на k страниц
    for (let k = 1; k <= n; k++) { F.push(Array(n + 1).fill(1e9)); B.push([]);
      for (let i = k; i <= n; i++) for (let j = k - 1; j < i; j++) { if (j && blank[j]) continue; const v = Math.max(F[k - 1][j], sum[i] - sum[j]); if (v < F[k][i]) { F[k][i] = v; B[k][i] = j } } }
    const cut = k => { const out = []; for (let i = n; k > 0; k--) { const j = B[k][i]; out.unshift(U.slice(j, i)); i = j } return out };
    const lim = Math.max(600, ...w), K_ = []; let k0 = 1; while (k0 < n && F[k0][n] > lim) k0++;
    for (let k = k0; k <= Math.min(n, k0 + 4); k++) if (F[k][n] < 1e9) K_.push(k);
    let kn = n; while (kn > 1 && F[kn][n] >= 1e9) kn--; if (!K_.includes(kn)) K_.push(kn);
    return K_.map(cut);
  }
  function mKey(g) {                        // пары: номер левого пункта → буква ответа (ключ check.json)
    try { const E = window.siteLX && window.siteLX.ex(g.num); if (!E || !Array.isArray(E.a)) return null;
      /* 13.12: ключ бывает и одной строкой «1h, 2e°, 3a, 4c°…» (m: "text") — разбираем пары «номер-буква» */
      const all = E.a.map(x => String(x.a || "")).join(", "), pr = [...all.toLowerCase().matchAll(/(?:^|[\s,;])(\d{1,2})\s*[-–—:.)]?\s*([a-z])(?![a-zа-яäöüß])/g)];      /* 13.12: только латинские буквы ответа; пояснения («на 2-м месте») не в счёт */
      if (E.a.length === 1 || pr.length > E.a.length) { const out = []; pr.forEach(m => { if (!out[+m[1] - 1]) out[+m[1] - 1] = m[2] }); if (out.filter(Boolean).length >= 2) return [...out].map(x => x || "") }
      return E.a.map(x => { const m = String(x.a || "").trim().toLowerCase().match(/(?:^|[\s—–-])([a-zа-я])\)?\.?$/i) || String(x.a || "").trim().toLowerCase().match(/^([a-z])$/); return m ? m[1] : "" }) } catch (e) { return null }
  }
  /* пары можно делить на куски, только если по ключу известно, какой правый пункт к какому левому (иначе в куске оказались бы неподходящие половинки) */
  function mKeyOk(g, rows) { const key = mKey(g), letter = c => ((c.querySelector(".n") || {}).textContent || "").trim().replace(/[.)]/g, "").toLowerCase(), rights = rows.map(r_ => r_[2]);
    const L = rows.filter(r_ => txt(r_[0]).trim()).length;
    return !!(key && key.length >= L && key.slice(0, L).every(Boolean) && new Set(key.slice(0, L)).size === L && key.slice(0, L).every(k => rights.some(r => letter(r) === k))) }
  /* кусок пар (слева — строки куска, справа — их ответы по ключу и по одному лишнему концу); тот же и на экране без круга в видеоуроке (mirApply) */
  function mChunk(g, K, plan, anim) {
      const rows = K.U, letter = c => ((c.querySelector(".n") || {}).textContent || "").trim().replace(/[.)]/g, "").toLowerCase(), key = mKey(g);
      rows.forEach(([l, cb, r]) => { l.classList.add("gm-mL"); cb.classList.add("gm-mC"); r.classList.add("gm-mR"); if (!txt(l).trim()) { l.classList.add("gm-ck-off"); cb.classList.add("gm-ck-off") } });
      const pos = new Map(rows.map((r_, i) => [r_, i])), rights = rows.map(r_ => r_[2]);
      const ok = mKeyOk(g, rows); let cur_ = null;
      plan.forEach((ch, k) => { const on = k === g.ck, idx = ch.map(r_ => pos.get(r_));
        ch.forEach(([l, cb]) => { l.classList.toggle("gm-ck-off", !on); cb.classList.toggle("gm-ck-off", !on) });
        const R_ = ok ? idx.map(i => rights.find(r => letter(r) === key[i])) : idx.map(i => rights[i]);
        R_.forEach(r => r && r.classList.toggle("gm-ck-off", !on));
        /* 13.12: лишние правые («два конца лишние») — по одному в кусок, по кругу (слева 4 — справа 5), а не все сразу */
        if (ok) rights.filter(r => !key.includes(letter(r))).forEach((r, j) => { const mine = j % plan.length === k; if (mine) { r.classList.toggle("gm-ck-off", !on); if (on) R_.push(r) } });
        if (on && ok) cur_ = { ans: R_.slice(0, idx.length), all: R_, k, ch };
        if (on && anim) ch.flat().concat(R_).forEach(u => { if (u) { u.classList.add("gm-ck-in"); u.style.setProperty("--ckd", anim > 0 ? "26px" : "-26px") } }) });
      if (cur_) mOrder(g, cur_, rights);
  }
  /* 23.12 (преподаватель: «упражнение сломалось», dtz6 1.2 в видеоуроке): на странице из 2–4 пар правые варианты шли в порядке букв, и ответ часто стоял ПРЯМО НАПРОТИВ начала
     (1c, 2f → «c, f» — обе пары готовы без соединения). Теперь порядок правого столбца на каждой странице свой: ни один ответ не стоит в строке своего начала.
     Страница из 2 пар без лишних концов — плюс один вариант с другой страницы (иначе второй ответ известен сразу). Порядок считается из номера упражнения и страницы —
     у преподавателя и ученика он одинаковый; разметка не меняется: --mo → order, вне круга порядок прежний. Проверка: tools/test/match_order_audit.py */
  function mOrder(g, P, rights) {
    const A = P.ans, n = A.length, all = P.all.filter(Boolean), bd = x => x.style.getPropertyValue("--ia-bd"), used = x => x.classList.contains("ia-c");
    if (n < 1 || A.some(x => !x)) return;
    if (n === 2 && all.length === 2) { const mine = P.ch.map(r_ => r_[0]).filter(used).map(bd), rest = rights.filter(r => !all.includes(r) && (!used(r) || mine.includes(bd(r))));
      const d = rest.find(r => used(r)) || rest[(P.k * 3 + 1) % (rest.length || 1)]; if (d) { d.classList.remove("gm-ck-off"); all.push(d) } }
    if (all.length < 2) return;
    let h = 2166136261; for (const c of g.num + "|" + P.k + "|" + n + "|" + all.length) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0;
    const rnd = () => { h = Math.imul(h ^ (h >>> 15), 2246822507) >>> 0; h = (h + 0x9E3779B9) >>> 0; return (h ^ (h >>> 13)) >>> 0 };
    let ord = all.slice();
    for (let t = 0; t < 200; t++) { for (let i = ord.length - 1; i > 0; i--) { const j = rnd() % (i + 1); [ord[i], ord[j]] = [ord[j], ord[i]] } if (A.every((r, i) => ord[i] !== r)) break }
    if (!A.every((r, i) => ord[i] !== r)) ord = all.slice(1).concat(all[0]);
    ord.forEach((r, i) => { const v = String(i + 1); if (r.style.getPropertyValue("--mo") !== v) r.style.setProperty("--mo", v) });
  }
  /* =================== 🎧 Лото по шагам (24.12, просьба преподавателя: «чтоб он видел за один раз только то, что ему нужно сейчас, чтобы ответить на первый пункт,
     потом второй… чтоб необходимая информация появлялась и затем исчезала»; de89_U12 1.8 «Лото змісту») ===================
     Было: три записи и все шесть клеток сразу. Теперь один шаг — одна запись, и сам шаг раскрывается по очереди:
     1) на экране только 🔊; 2) запись прозвучала — прилетают 3 клетки: ответ этой записи и две лишние; 3) верная загорается, две другие тают;
     «→» — всё исчезает, следующая запись. Неверная клетка вздрагивает и через 1,4 с гаснет сама (на том экране, где нажали; второму придёт синхронизацией).
     Разметка урока прежняя: пункты .it p с записью (.au-b) + table.loto, ответы — тексты клеток в ключе (check.json). Нет ключа или ответ не совпал
     с клеткой — упражнение целиком, как раньше. Лото без записей (грамматическое, словесное в говорении) не меняется.
     Лишние клетки — по порядку таблицы: 1-я лишняя — ловушка к записи 1, 2-я — к записи 2 …; вторая лишняя на шаге — ловушка соседней записи.
     Чужой ответ на шаге не показывается никогда: иначе он выдал бы следующую запись. Экран без круга — те же шаги (g.ltk). */
  const LTT = { uk: { show: "Показати варіанти" }, ru: { show: "Показать варианты" } }[lang()], ltAsk = () => khTL() === "en" ? "What fits?" : "Was passt?";      // надписи в упражнении — на изучаемом языке, без «нажми» (REGELN, раздел 6)
  const LT = { local: 0 }, ltOn = td => !!td && td.classList.contains("ia-on");
  const ltN = s => String(s || "").toLowerCase().normalize("NFC").replace(/[«»"„“”'’.,!?;:…]/g, "").replace(/\s+/g, " ").trim();
  function ltPlan(g) {                      // { U: пункты, tb, cells, ans: [клетка], show: [[клетки шага]] } | null
    const tb = g && g.el && g.kind !== "memo" ? g.el.querySelector("table.loto") : null; if (!tb) return null;
    const U = [...g.el.querySelectorAll(".it>p")].filter(p => p.querySelector(".au-b")), cells = [...tb.querySelectorAll("td")];
    if (U.length < 2 || U.length !== g.el.querySelectorAll(".it>p").length || g.el.querySelector(".ia-pick,.gap,.ia-build,.ia-slot")) return null;
    const E = window.siteLX && window.siteLX.ex(g.num); if (!E || E.m === "open" || !Array.isArray(E.a) || E.a.length !== U.length) return null;
    const T_ = cells.map(td => ltN(txt(td))), ans = E.a.map(x => T_.indexOf(ltN(x.a))); if (ans.includes(-1) || new Set(ans).size !== ans.length) return null;
    const ex = cells.map((_, i) => i).filter(i => !ans.includes(i)), n = ex.length; if (!n) return null;
    return { U, tb, cells, ans, show: ans.map((a, k) => [...new Set([a, ex[k % n], ex[(k + n - 1) % n]])].sort((x, y) => x - y)) };
  }
  const ltK = (g, L) => Math.max(0, Math.min(L.U.length - 1, (g.cks ? g.ck : g.ltk) || 0));
  const ltState = (g, L, k) => ltOn(L.cells[L.ans[k]]) ? "ok" : k === ltK(g, L) && L.show[k].some(c => ltOn(L.cells[c])) ? "bad" : "";
  /* шаги действуют: круг в режиме сцены, экран-зеркало в видеоуроке или обычный экран (телефон, ▭) в игровом режиме */
  const ltLive = g => ON && G[cur] === g && (g.cks ? g.cks.length > 1 : !RG.on && !ringWant() && fxPref());
  const ltMore = g => { if (!g || g.cks || !ltLive(g)) return false; const L = ltPlan(g); return !!L && ltK(g, L) < L.U.length - 1 };
  function ltGo(g, d) {                     // «→» и «‹» на экране без круга
    if (!g || g.cks || !ltLive(g)) return false; const L = ltPlan(g), k = L ? ltK(g, L) + d : -1; if (!L || k < 0 || k >= L.U.length) return false;
    g.ltk = k; upd(); ltPaint(g); return true;
  }
  function ltPaint(g) {
    if (!g || !g.el) return; const tb = g.el.querySelector("table.loto"); if (!tb || (!tb.classList.contains("gm-lt") && !g.el.querySelector(".au-b"))) return;
    const L = ltLive(g) ? ltPlan(g) : null, set = (e, c, on) => { if (e.classList.contains(c) !== !!on) e.classList.toggle(c, !!on) };
    if (!L) { set(tb, "gm-lt", 0); set(tb, "lt-wait", 0); tb.inert = false; tb.querySelectorAll("td").forEach(td => ["lt-no", "lt-ok", "lt-bad", "lt-go"].forEach(c => set(td, c, 0)));
      g.el.querySelectorAll(".lt-off").forEach(x => x.classList.remove("lt-off")); g.el.querySelectorAll(".lt-ask").forEach(x => x.remove()); g.ltS = null; return }
    const k = ltK(g, L), st = ltState(g, L, k), H = g.ltH = g.ltH || {}, step = g.ltS !== k || g.ltT !== tb; g.ltS = k; g.ltT = tb;
    if (st) H[k] = 1;                       // ответили (или собеседник ответил) — значит, варианты уже нужны
    set(tb, "gm-lt", 1); const wait = !H[k];
    L.U.forEach((u, i) => set(u, "lt-off", !g.cks && i !== k));
    L.cells.forEach((td, i) => { const vis_ = L.show[k].includes(i), on = ltOn(td), own = i === L.ans[k];
      set(td, "lt-no", !vis_); set(td, "lt-ok", vis_ && on && own); set(td, "lt-bad", vis_ && on && !own); set(td, "lt-go", vis_ && st === "ok" && !own);
      if (vis_) { const j = String(L.show[k].indexOf(i)); if (td.style.getPropertyValue("--i") !== j) td.style.setProperty("--i", j) } });
    let b = g.el.querySelector(".lt-ask"); if (!b) { b = document.createElement("div"); b.className = "lt-ask"; b.innerHTML = `<b aria-hidden="true">2</b><span>${esc(ltAsk())}</span><button type="button" title="${esc(LTT.show)}" aria-label="${esc(LTT.show)}"><i></i><i></i><i></i></button>`; tb.before(b);
      b.querySelector("button").onclick = () => { const L_ = ltPlan(g); if (!L_) return; g.ltH[ltK(g, L_)] = 1; ltPaint(g) } }
    set(b, "wait", wait); set(tb, "lt-wait", wait); if (tb.inert !== wait) tb.inert = wait;
    if (step && !wait) { tb.classList.remove("lt-in"); void tb.offsetWidth } set(tb, "lt-in", !wait);
  }
  /* запись пункта прозвучала (или её остановили) — показать клетки; нажали клетку / её нажал собеседник — перекрасить */
  new MutationObserver(ms => { const g = G[cur]; if (!ON || !g || !g.el.querySelector("table.loto")) return; let p = 0;
    ms.forEach(m => { const t = m.target; if (!g.el.contains(t)) return;
      if (t.matches("table.loto td") && /\bia-on\b/.test(m.oldValue || "") !== ltOn(t)) p = 1;
      if (t.matches(".au-b") && /(^|\s)on(\s|$)/.test(m.oldValue || "") && !t.classList.contains("on")) { const L = ltPlan(g), i = L ? L.U.indexOf(t.closest("p")) : -1; if (i >= 0) { (g.ltH = g.ltH || {})[i] = 1; p = 1 } } });
    if (p) { ltPaint(g); ltWrong(g) } }).observe(page, { subtree: true, attributes: true, attributeFilter: ["class"], attributeOldValue: true });
  document.addEventListener("pointerdown", e => { if (e.target.closest && e.target.closest("table.gm-lt td")) LT.local = Date.now() }, true);
  document.addEventListener("keydown", e => { if (e.isTrusted && e.target.closest && e.target.closest("table.gm-lt td")) LT.local = Date.now() }, true);
  function ltWrong(g) {
    const L = ltLive(g) && ltPlan(g); if (!L || Date.now() - LT.local > 3000) return; const k = ltK(g, L);
    if (!(FX.on && FX.g === g) && ltState(g, L, k) === "bad") oops(g, L.U[k]);
    L.show[k].filter(c => c !== L.ans[k] && ltOn(L.cells[c]) && !L.cells[c]._ltW).forEach(c => { const td = L.cells[c]; td._ltW = 1;
      setTimeout(() => { td._ltW = 0; if (td.isConnected && ltOn(td)) td.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", bubbles: true })) }, 1400) });
  }
  /* 29.12 (преподаватель: «шрифт мелковат», a2_2 3.1): пары — первое упражнение части — открывались раньше ключа: без ключа деления нет, и все 8 пар навсегда оставались одной страницей шрифтом 13–15 px */
  const mLate = g => !!(g.ckK && g.ckK.kind === "match" && g.ckO && g.ckO.length === 1 && !g.ckO[0] && mKeyOk(g, g.ckK.U));
  document.addEventListener("lx:ready", () => setTimeout(() => { const g = G[cur]; if (ON && g && (g.ckK === null && ltPlan(g) || mLate(g))) { if (mLate(g)) { g.vidOut = g.noRing = g.apK = null; g.vk = g.nrTry = 0 }      // то, что круг решил про 8 пар одной страницей (окна вынести, круг убрать), больше не в силе
      ckReset(g); g.pi = null; ringFit(true) } else upd() }, 0));      // ключ пришёл позже круга
  function ckApply(g, anim, plan) {          // показать кусок g.ck выбранного деления; вне круга — всё
    g.el.querySelectorAll(".gm-ck-off,.gm-ck-in").forEach(x => x.classList.remove("gm-ck-off", "gm-ck-in"));
    g.el.querySelectorAll(".gm-mL,.gm-mC,.gm-mR").forEach(x => x.classList.remove("gm-mL", "gm-mC", "gm-mR"));
    if (plan === undefined) plan = g.cks || null; g.cks = null;
    if (!RG.on && !ringWant()) { if (g.mir) { g.cks = g.mir.P; g.ck = Math.max(0, Math.min(g.cks.length - 1, g.ck || 0)); mirApply(g) } return paintCk(g) }      // 15.12: экран без круга в видеоуроке — тот же кусок, что у собеседника
    const K = g.ckK; if (!plan || plan.length < 2) return paintCk(g);
    g.cks = plan; g.ck = Math.max(0, Math.min(plan.length - 1, g.ck || 0));
    if (K && K.kind === "match") mChunk(g, K, plan, anim);
    else plan.forEach((ch, k) => ch.forEach(u => { u.classList.toggle("gm-ck-off", k !== g.ck); if (k === g.ck && anim) { u.classList.add("gm-ck-in"); u.style.setProperty("--ckd", anim > 0 ? "26px" : "-26px"); u.style.setProperty("--ckr", anim > 0 ? "7deg" : "-7deg") } }));
    if (anim) setTimeout(() => g.el.querySelectorAll(".gm-ck-in").forEach(x => x.classList.remove("gm-ck-in")), 520);
    const m = g.el.querySelector(".match"); if (m && m._gmDraw) setTimeout(m._gmDraw, 30);
    paintCk(g);
  }
  /* 19.12 (просьба преподавателя): вместо точек — гирлянда лампочек внизу круга: горят пройденные страницы упражнения и текущая (она ярче),
     новая загорается со вспышкой; нажатие на лампочку — к той странице, как раньше точка */
  const BULB = `<svg viewBox="0 0 20 30" aria-hidden="true"><rect class="b0" x="6.6" y="0" width="6.8" height="6.5" rx="1.4"/><path class="b1" d="M10 5.5C5 8.8 3 13.2 3 18a7 7 0 0 0 14 0c0-4.8-2-9.2-7-12.5Z"/><path class="b2" d="M8 12.5l1 6.5h2l1-6.5"/><ellipse class="b3" cx="7.4" cy="15.6" rx="1.6" ry="3.1"/></svg>`;
  function paintCk(g) {
    ltPaint(g);
    const P = g && g.cks; ckEl.hidden = !P || !RG.on;
    if (P) { const same = ckEl._g === g && ckEl._n === P.length, was = same ? ckEl._ck : -1;
      ckEl.innerHTML = `<svg class="sd-gm-ckw" width="0" height="0" aria-hidden="true"><path d=""/><defs><radialGradient id="sd-gm-bg" cx=".42" cy=".62" r=".62"><stop offset="0" stop-color="#FFFBE3"/><stop offset=".45" stop-color="#FFD45E"/><stop offset="1" stop-color="#F29A1E"/></radialGradient></defs></svg>`
        + P.map((_, k) => `<button type="button" class="${k < g.ck ? "lit" : k === g.ck ? "lit on" : ""}${k <= g.ck && k > was && same ? " pop" : ""}" data-k="${k}" aria-label="${k + 1} / ${P.length}" title="${k + 1} / ${P.length}">${BULB}</button>`).join("");
      if (HWT) { const b = document.createElement("button"), last = g.ck >= P.length - 1, U_ = lang() === "uk"; b.type = "button"; b.className = "sd-gm-pgn" + (last ? " last" : ""); b.disabled = last;      // 26.12: тест ДЗ — страницы видны словами, не только лампочками
        b.textContent = `${U_ ? "Сторінка" : "Страница"} ${g.ck + 1} ${U_ ? "з" : "из"} ${P.length}${last ? "" : U_ ? " · далі ›" : " · дальше ›"}`; b.onclick = () => ckGo(g.ck + 1); ckEl.appendChild(b) }
      ckEl._g = g; ckEl._n = P.length; ckEl._ck = g.ck; ckPlace() }
    const ok = bar.querySelector(".sd-gm-ok"); if (ok) ok.classList.toggle("more", !!(P && g.ck < P.length - 1) || ok.classList.contains("nx"));
  }
  /* лампочки — по нижней дуге ободка внутреннего круга (между ‹ и «Далі»), цоколем к центру, на проводе вдоль ободка */
  function ckPlace() {
    const bs = [...ckEl.querySelectorAll("button[data-k]")]; if (!RG.on || !bs.length) return;
    const pg = ckEl.querySelector(".sd-gm-pgn"); if (pg) { pg.style.left = RG.cx + "px"; pg.style.top = RG.cy + RG.R - 28 + "px" }
    const Rm = (RG.R + RG.Rx) / 2 + BAND / 2, n = bs.length, st = Math.min(30 / Rm * DEG, 36 / Math.max(1, n - 1)), a0 = 180 + (n - 1) * st / 2;
    bs.forEach((b, i) => { const d = a0 - i * st, [x, y] = onRim(d, .44); b.style.left = x + "px"; b.style.top = y + "px"; b.style.setProperty("--rot", (d - 180) + "deg") });
    const w = ckEl.querySelector(".sd-gm-ckw"), ax = RG.Rx + BAND * .44 - 13, ay = RG.R + BAND * .44 - 13, A = d => [RG.cx + Math.sin(d / DEG) * ax, RG.cy - Math.cos(d / DEG) * ay], e = st * .7,
      [x0, y0] = A(a0 + e), [x1, y1] = A(a0 - (n - 1) * st - e);
    w.setAttribute("width", innerWidth); w.setAttribute("height", innerHeight);
    w.querySelector("path").setAttribute("d", `M${x0.toFixed(1)} ${y0.toFixed(1)}A${ax.toFixed(1)} ${ay.toFixed(1)} 0 0 0 ${x1.toFixed(1)} ${y1.toFixed(1)}`);
  }
  function ckGo(k, push) {
    const g = G[cur]; if (!g || !g.cks || k < 0 || k >= g.cks.length || k === g.ck) return false;
    const dir = k > g.ck ? 1 : -1; if (dir < 0) fwdAct(); if (push !== false) navMine(); g.ck = k; S.ck = S.ck || {}; S.ck[cur] = k; save(); clearTimeout(FX.waitT); FX.wait = null; clearTimeout(mtT);
    ckApply(g, dir); ringFit(true, true); upd(); spin(dir * 6); if (dir > 0) glint(); if (push !== false) gmPush(true); return true;
  }
  ckEl.addEventListener("click", e => { const b = e.target.closest("button[data-k]"); if (b) ckGo(+b.dataset.k) });
  /* 13.12: колесо мыши — страницы (куски) упражнения; к следующему упражнению — стрелкой «Дальше» */
  let whT = 0; addEventListener("wheel", e => { if (!ON || !RG.on || Math.abs(e.deltaY) < 6) return; const g = G[cur]; if (!g || !g.cks || g.cks.length < 2) return;
    if (e.target.closest && e.target.closest(".sd-gm-pop,textarea,.sd-gm-menu,.mt-dock,select,.smn-layer")) return; if (Date.now() - whT < 420) return;
    const k = g.ck + (e.deltaY > 0 ? 1 : -1); if (k < 0 || k >= g.cks.length) return; whT = Date.now();
    if (miOn()) return; if (e.deltaY > 0) { if (!fwdTry()) return; fwdMark() } ckGo(k) }, { passive: true });
  /* работа на странице снимает ограничение «Далі»: нажатие не по кнопкам навигации, ввод, ответ (свой — ia:change, собеседника — ia:peer из mn.js) */
  function fwdAct() { if (FWD.act) return; FWD.act = true; const w = document.querySelector(".sd-gm-wait"); if (w) w.hidden = true }
  const FWD_NAV = ".sd-gm-bar,.sd-gm-nav,.sd-gm-ck,.sd-gm-rimb,.sd-gm-menu,.sd-gm-wait,.sitebar,.sd-tp-b,.smn-tabs,.smn-tab,.smn-bdt";
  document.addEventListener("pointerdown", e => { if (!FWD.act && e.isTrusted && !(e.target.closest && e.target.closest(FWD_NAV))) fwdAct() }, true);
  document.addEventListener("input", e => { if (e.isTrusted) fwdAct() }, true);
  document.addEventListener("ia:change", fwdAct); document.addEventListener("ia:peer", fwdAct);
  let fwdT = 0;
  function fwdBlocked() {          // «Далі» не сработал: кнопка вздрагивает, над ней — сколько секунд осталось
    const b = bar.querySelector(".sd-gm-ok"); if (!b) return; b.classList.remove("hold"); void b.offsetWidth; b.classList.add("hold");
    let w = document.querySelector(".sd-gm-wait"); if (!w) { w = document.createElement("div"); w.className = "sd-gm-wait"; w.setAttribute("role", "status"); document.body.appendChild(w) }
    w.textContent = "⏳ " + Math.max(1, Math.ceil((FWD_MS - (Date.now() - FWD.t)) / 1000)); w.title = T.waitT;
    const r = b.getBoundingClientRect(); w.style.left = Math.round(r.left + r.width / 2) + "px"; w.style.top = Math.round(r.top - 8) + "px"; w.hidden = false;
    clearTimeout(fwdT); fwdT = setTimeout(() => { w.hidden = true; b.classList.remove("hold") }, 1700);
  }
  /* 13.12: место в упражнении — номер первой единицы текущего куска (не номер куска): так два экрана с разным делением
     (сцена / список, 3 или 2 пункта на страницу) и упражнение, перестроенное после правки собеседника, остаются на том же месте */
  const ukU = u => Array.isArray(u) ? u[0] : u;
  const ckReset = g => { if (g.ckK) g.ckPrev = g.ckK; g.ckK = undefined; if (g.bkt) g.apK = null };      // 29.12: ↺ у текста с рамкой слов — деление и шрифт подобрать заново
  const unitAt = g => (g && g.ckK && g.cks && g.cks[g.ck]) ? g.ckK.U.findIndex(u => ukU(u) === ukU(g.cks[g.ck][0])) : -1;
  const ckOfUnit = (g, i) => { const u = g && g.ckK && g.ckK.U[i]; return u && g.cks ? g.cks.findIndex(ch => ch.some(x => ukU(x) === ukU(u))) : -1 };
  /* ---------- номера упражнений — на ободке слева ---------- */
  function navBuild() {
    navEl.innerHTML = G.map((g, k) => `<button type="button" class="sd-gm-b" data-k="${k}" title="${esc((g.num && g.kind !== "memo" ? g.num + " · " : "") + (g.name || ""))}">${esc(g.kind === "memo" ? "📌" : g.num || String(k + 1))}</button>`).join("");
  }
  navEl.addEventListener("click", e => { const b = e.target.closest(".sd-gm-b"); if (b) { const k = +b.dataset.k; if (k !== cur) go(k, k > cur ? 1 : -1) } });
  /* окна видео сверху (видеоурок): их полуугол на ободке — надпись раздела, номера упражнений и кнопки ободка расступаются */
  const vidA = () => { const w = IN_MEET && !vidIn() ? +window.sdRingTopW || 0 : 0; if (!w || !RG.on) return 0;      /* окна внутри круга (сцена) — ободок свободен */ return Math.asin(Math.min(.97, (w / 2 + 18) / ((RG.Rx || RG.R) + BAND / 2))) * DEG };
  const lblA = () => { const e = Math.min(-26, -(vidA() + 3)); return [e - 32, e] };
  function navPaint() {
    if (!RG.on) return; if (!navEl.firstChild) navBuild();
    const Rm = RG.R + BAND / 2, a0 = Math.min(-64, lblA()[0] - 5), room = Math.max(40, 140 + a0),
      step = Math.min(7.2, Math.max(4.2, 92 / Math.max(1, N - 1)), room / Math.max(1, N - 1)) * Math.min(1, 40 / (Rm * 7.2 / DEG) * 1.05);
    /* 19.12: кнопки одного размера (40 px) — шаг не меньше 44 px; не помещаются до ‹ — ‹ отходит ниже по ободку (не дальше 206°, там лампочки), потом шаг ужимается */
    const px = DEG / Rm, n1 = Math.max(1, N - 1), want = Math.max(step, 44 * px), pA = Math.max(-154, Math.min(-146, a0 - n1 * want - 46 * px)), stp = Math.min(want, (a0 - pA - 46 * px) / n1);
    RG.prevA = 360 + pA;
    navEl.querySelectorAll(".sd-gm-b").forEach(b => { const k = +b.dataset.k, [x, y] = onRim(a0 - k * stp);
      b.style.left = x + "px"; b.style.top = y + "px"; b.classList.toggle("cur", k === cur); b.classList.toggle("done", !!S.done[k]) });
  }
  function barPlace() {                    // ‹ — слева снизу; Готово / Далі, Пропустити, компас — справа снизу
    if (!RG.on) return; const at = (el, deg) => { if (!el) return; const [x, y] = onRim(deg); el.style.left = x + "px"; el.style.top = y + "px" };
    at(bar.querySelector(".sd-gm-ok"), 146); at(bar.querySelector(".sd-gm-skip"), 127); at(bar.querySelector(".sd-gm-cmp"), 110); at(bar.querySelector(".sd-gm-prev"), RG.prevA || 214);
  }
  /* ---------- ободок: надпись раздела и инструменты ---------- */
  const rimB = document.createElement("div"); rimB.className = "sd-gm-rimb";
  const popEl = document.createElement("div"); popEl.className = "sd-gm-pop"; popEl.hidden = true; popEl.setAttribute("role", "dialog");
  function rimSvg(c, d) {
    const Rx = RG.Rx || 300, R = RG.R || 300, ax = Rx + BAND / 2 + 5, ay = R + BAND / 2 + 5, P = a => [(c + Math.sin(a / DEG) * ax).toFixed(1), (d - Math.cos(a / DEG) * ay).toFixed(1)], [la, lb] = lblA(), [x0, y0] = P(la), [x1, y1] = P(lb);
    return `<svg width="${2 * c}" height="${2 * d}" viewBox="0 0 ${2 * c} ${2 * d}"><path id="sd-gm-rp" d="M${x0} ${y0}A${ax.toFixed(1)} ${ay.toFixed(1)} 0 0 1 ${x1} ${y1}" fill="none"/>
      <text class="sd-gm-rtx"><textPath href="#sd-gm-rp" startOffset="50%" text-anchor="middle"></textPath></text></svg>`;
  }
  const RIM_ICO = b => b.classList.contains("ia-reset") ? "↺" : b.classList.contains("lx-key") ? (/🔒/.test(b.textContent) ? "🔒" : "🔑") : b.classList.contains("mk-b") ? (b.classList.contains("on") ? "✓" : "☐")
    : ([...String(b.textContent || "").trim()][0] || "•");
  let rimObs = null, rimFor = null, lastIt = null;
  function popShow(btn, html, wide) {
    const key = (btn.title || "") + "|" + btn.textContent;            // кнопки ободка перестраиваются — узнаём «ту же» кнопку по подписи
    if (!popEl.hidden && (popEl._b === btn || popEl._key === key)) return popHide();
    popEl._key = key; popEl.innerHTML = `<button type="button" class="sd-gm-popx" aria-label="${esc(RTX.close)}">✕</button><div class="sd-gm-popb">${html}</div>`; popEl.hidden = false; popEl._b = btn;
    if (!popEl.parentNode) document.body.appendChild(popEl); popEl._w = wide || 340; popPlace(btn);
  }
  /* 22.12: варианты продолжения в вопросах к картинке (под 💡) — нажимают настоящую кнопку упражнения, поэтому выбор хранится и виден собеседнику */
  function picPick(g) {
    const B = [...popEl.querySelectorAll(".sd-gm-pqo")]; if (!B.length) return; const it = g.el.querySelector(".it"), P = it ? [...it.querySelectorAll(".ia-pick")] : [];
    const src = b => { const p = P[+b.dataset.i]; return p ? p.querySelectorAll(".ia-opt")[+b.dataset.j] : null };
    const paint = () => B.forEach(b => { const o = src(b), on = !!(o && o.classList.contains("on")); b.classList.toggle("on", on); b.setAttribute("aria-pressed", on ? "true" : "false") });
    const hit = (b, e) => { e.preventDefault(); e.stopPropagation(); const o = src(b); if (o) o.click(); paint() };
    B.forEach(b => { b.onclick = e => hit(b, e); b.onkeydown = e => { if (e.key === "Enter" || e.key === " ") hit(b, e) } });
    if (window.MutationObserver) P.forEach(p => { const mo = new MutationObserver(() => { if (!B[0].isConnected) return mo.disconnect(); paint() }); mo.observe(p, { subtree: true, attributes: true, attributeFilter: ["class"] }) });
    paint();
  }
  function popPlace(btn) {
    const r = btn.getBoundingClientRect(), w = Math.min(popEl._w || 340, innerWidth - 24); popEl.style.width = w + "px";
    let x = r.right + 12, y = r.top - 10; if (x + w > innerWidth - 10) x = r.left - w - 12; popEl.style.left = Math.max(10, x) + "px";
    popEl.style.top = Math.max(10, Math.min(innerHeight - popEl.offsetHeight - 10, y)) + "px";
    popEl.querySelector(".sd-gm-popx").onclick = popHide;
  }
  /* картинка под 💡 — в самое просторное свободное место (над заданием, под ним или сбоку от круга), чтобы вопросы оставались видны; окно можно перетащить */
  /* картинка под 💡 (13.12): только внутри круга — не заходит на ободок; место — над заданием или под ним (с учётом бусин и слов сцены),
     ширина по хорде круга на дальнем крае картинки; не хватает места — по центру круга поверх задания (вписанный прямоугольник) */
  function picPlace(g, rb) {
    const im = popEl.querySelector(".sd-gm-pic img,.sd-gm-pic svg"); if (!im) return popPlace(rb);
    const a = (im.naturalWidth && im.naturalHeight) ? im.naturalWidth / im.naturalHeight : 1.6, { cx, cy, R } = RG, A = RG.Rx - 18, B = R - 18;
    const occ = [...g.el.querySelectorAll(".gm-lens")].concat(FX.on ? [...fxEl.querySelectorAll(".sd-fx-bd,.ia-chip")] : []).filter(e => e.getClientRects().length).map(e => e.getBoundingClientRect()).filter(r => r.height);
    const top = occ.length ? Math.min(...occ.map(r => r.top)) : cy, bot = occ.length ? Math.max(...occ.map(r => r.bottom)) : cy;
    const yIn0 = Math.max(cy - B, ringTop() ? ringTop() + 8 : 0), yIn1 = cy + B;
    const half = y => { const k = (y - cy) / B; return Math.abs(k) >= 1 ? 0 : A * Math.sqrt(1 - k * k) };
    popEl.style.width = "520px"; im.style.maxHeight = "none"; const ih = im.getBoundingClientRect().height, extra = popEl.offsetHeight - ih, padX = 34;
    const fit = (ya, yb, up) => {          // лучший прямоугольник в полосе [ya, yb], прижатый к заданию (up — полоса над ним)
      let best = null; for (let h = yb - ya; h >= 120; h -= 8) { const y0 = up ? yb - h : ya, far = up ? y0 : y0 + h, w = Math.min(2 * half(far) - padX, (h - extra) * a, 900);
        if (w > 0 && (!best || w > best.w)) best = { w, y0, h } } return best };
    const cand = [top - 14 > yIn0 + 120 ? fit(yIn0, top - 14, true) : null, yIn1 - (bot + 14) > 120 ? fit(bot + 14, yIn1, false) : null].filter(Boolean).sort((x, y) => y.w - x.w);
    const up = !!(cand[0] && cand[0].w >= 220 && cand[0].y0 < top);
    let w, y0;
    if (cand[0] && cand[0].w >= 220) { w = cand[0].w; y0 = cand[0].y0 }
    else { const hh = 1 / Math.sqrt((a / A) ** 2 + (1 / B) ** 2) * .92, ww = a * hh; w = 2 * ww - padX; y0 = cy - hh }
    const inE = (x, y) => ((x - cx) / A) ** 2 + ((y - cy) / B) ** 2 <= 1.0001;
    for (let i = 0; i < 12; i++) { popEl.style.width = Math.round(w + padX) + "px"; im.style.maxHeight = Math.floor(w / a) + "px";
      const pw = popEl.offsetWidth, ph = popEl.offsetHeight, t = up ? top - 14 - ph : (cand[0] && cand[0].w >= 220 ? y0 : cy - ph / 2), l = cx - pw / 2;
      popEl.style.left = Math.round(l) + "px"; popEl.style.top = Math.round(t) + "px";
      if ([[l, t], [l + pw, t], [l, t + ph], [l + pw, t + ph]].every(p_ => inE(p_[0], p_[1]))) break; w *= .92 }
  }
  popEl.addEventListener("pointerdown", e => {
    if (e.button || e.target.closest("button,a,input,textarea,.ia-chip,[contenteditable]")) return; e.preventDefault();
    const x0 = e.clientX - popEl.offsetLeft, y0 = e.clientY - popEl.offsetTop; popEl.classList.add("drag");
    const mv = ev => { popEl.style.left = Math.max(-popEl.offsetWidth + 60, Math.min(innerWidth - 60, ev.clientX - x0)) + "px"; popEl.style.top = Math.max(0, Math.min(innerHeight - 40, ev.clientY - y0)) + "px" };
    const up = () => { popEl.classList.remove("drag"); removeEventListener("pointermove", mv); removeEventListener("pointerup", up) };
    addEventListener("pointermove", mv); addEventListener("pointerup", up);
  });
  function popHide() { popEl.hidden = true; popEl._b = null; popEl._key = ""; popEl._keep = false; bankOut() }
  document.addEventListener("pointerdown", e => { const g = G[cur];          // 💡 (popEl._keep) остаётся, пока не нажмут 💡 ещё раз или ✕
    if (!popEl.hidden && !popEl._keep && !popEl.contains(e.target) && !e.target.closest(".sd-gm-rb,.sds-t,.sd-gm-ok,.sd-gm-prev,.sd-gm-ck") && !(g && g.el.contains(e.target))) popHide() }, true);
  /* 💡 рамка слов (12.12, просьба преподавателя): во всплывашке — настоящие слова рамки (слой interact.py: нажать слово, потом пропуск, или перетащить);
     вставленное слово само становится нужной формой из ключа (check.json), если это то же слово (Mathematikerin → Mathematikerinnen, einbringen → eingebracht). */
  let bankPh = null, bankEl = null;
  function bankIn(b) { bankOut(); const slot = popEl.querySelector(".sd-gm-bankslot"); if (!slot) return; bankPh = document.createComment("bank"); b.before(bankPh); bankEl = b; slot.appendChild(b); b.classList.add("sd-gm-bankpop") }
  function bankOut() { if (bankEl && bankPh && bankPh.parentNode) { bankPh.replaceWith(bankEl); bankEl.classList.remove("sd-gm-bankpop") } bankEl = bankPh = null }
  const fNorm = x => String(x || "").toLowerCase().normalize("NFC").replace(/ß/g, "ss").replace(/^(der|die|das|den|dem|des|ein|eine|einen|einem|einer)\s+/, "").replace(/[.,!?;:()]/g, "").trim();
  const pfx = (a, b) => { let i = 0; while (i < a.length && i < b.length && a[i] === b[i]) i++; return i };
  /* 14.12: «то же слово» — по словам выражения (go for a run → goes for a run, call a friend → called a friend, a sofa → sofa, sich gut verstehen → versteht);
     раньше всё выражение сравнивалось с каждым словом ответа, и у выражений и коротких слов форма не ставилась. Проверено на всех рамках уроков: 288 из 288 — одно своё слово. */
  const SW_STOP = new Set("a an the to der die das den dem des ein eine einen einem einer sich".split(" "));
  const SW_IRR = (() => { const m = {}; ("be:was,were,been,am,is,are|go:went,gone,goes|get:got,gotten,gets|take:took,taken|have:had,has|do:did,done,does|make:made|say:said|come:came|see:saw,seen|know:knew,known|give:gave,given|find:found|think:thought|tell:told|become:became|leave:left|feel:felt|bring:brought|begin:began,begun|keep:kept|hold:held|write:wrote,written|stand:stood|hear:heard|let:let|mean:meant|set:set|meet:met|run:ran|pay:paid|sit:sat|speak:spoke,spoken|lie:lay,lain,lying|lead:led|read:read|grow:grew,grown|lose:lost|fall:fell,fallen|send:sent|build:built|understand:understood|draw:drew,drawn|break:broke,broken|spend:spent|cut:cut|rise:rose,risen|drive:drove,driven|buy:bought|wear:wore,worn|choose:chose,chosen|eat:ate,eaten|drink:drank,drunk|sleep:slept|wake:woke,woken|swim:swam,swum|sing:sang,sung|fly:flew,flown|forget:forgot,forgotten|catch:caught|teach:taught|sell:sold|win:won|throw:threw,thrown|put:put|shut:shut|hurt:hurt|ride:rode,ridden|hang:hung|feed:fed|fight:fought|lend:lent|shake:shook,shaken|steal:stole,stolen|tear:tore,torn|hide:hid,hidden|bite:bit,bitten|blow:blew,blown|dig:dug|light:lit|stick:stuck|sweep:swept|bear:bore,born|scheiden:schied,schieden,geschieden|stehen:stand,gestanden|gehen:ging,gegangen|ring:rang,rung|shine:shone|spin:spun|show:shown|freeze:froze,frozen|forgive:forgave,forgiven|lay:laid|bend:bent|deal:dealt|dream:dreamt|learn:learnt|smell:smelt|spell:spelt" +
    "|sein:war,waren,gewesen,ist,bin,bist,sind,seid|haben:hatte,hatten,gehabt,hat,hast|werden:wurde,wurden,geworden,wird,wirst|gehen:ging,gingen,gegangen|kommen:kam,kamen,gekommen|nehmen:nahm,genommen,nimmt|geben:gab,gegeben,gibt|sehen:sah,gesehen,sieht|essen:aß,gegessen,isst|trinken:trank,getrunken|schlafen:schlief,geschlafen,schläft|fahren:fuhr,gefahren,fährt|lesen:las,gelesen,liest|schreiben:schrieb,geschrieben|finden:fand,gefunden|bleiben:blieb,geblieben|stehen:stand,gestanden|liegen:lag,gelegen|sitzen:saß,gesessen|helfen:half,geholfen,hilft|sprechen:sprach,gesprochen,spricht|treffen:traf,getroffen,trifft|denken:dachte,gedacht|bringen:brachte,gebracht|wissen:wusste,gewusst,weiß|tun:tat,getan|laufen:lief,gelaufen,läuft|ziehen:zog,gezogen|rufen:rief,gerufen|waschen:wusch,gewaschen,wäscht|tragen:trug,getragen,trägt|halten:hielt,gehalten,hält|lassen:ließ,gelassen,lässt|fallen:fiel,gefallen,fällt|vergessen:vergaß,vergessen,vergisst|beginnen:begann,begonnen|verlieren:verlor,verloren")
    .split("|").forEach(r => { const [b, fs] = r.split(":"); m[b] = fs.split(",").map(x => x.replace(/ß/g, "ss")) }); return m })();
  const SW_END = /^(s|es|d|ed|ing|n|en|er|ers|est|e|r|st|t|te|ten|tet|et|em|es|ung|in|innen|n|ies|ied|y|ly)$/;
  const PRO = /^(he|she|it|they|we|you|i|er|sie|es|wir|ihr)(?:['’](s|re|m|ve|ll|d))?$/;      // 18.12 (be22 1.5): «She's coming» из рамки → ответ «He's coming»
  function tokSame(x, y) {
    if (x === y) return true;
    { const a = x.match(PRO), b = y.match(PRO); if (a && b && (a[2] || "") === (b[2] || "")) return true }
    const yu = y.replace(/äu/g, "au").replace(/ä/g, "a").replace(/ö/g, "o").replace(/ü/g, "u"); if (yu === x) return true;    // Sandkasten → Sandkästen
    for (const b in SW_IRR) if (x.endsWith(b) && x.length - b.length <= 6) { const p = x.slice(0, x.length - b.length); if (SW_IRR[b].some(f => y === p + f || y === p + f.replace(/^ge/, "") || (p && y === p + "ge" + f.replace(/^ge/, "")))) return true }   // entscheiden → entschieden, aufstehen → aufgestanden
    if ((y.startsWith(x) && SW_END.test(y.slice(x.length))) || (yu !== y && yu.startsWith(x) && /^(e|er|en|n)$/.test(yu.slice(x.length)))) return true;   // go → goes, call → called, Rang → Ränge
    if (/e$/.test(x) && y.startsWith(x.slice(0, -1)) && /^(ing|ed|er|est)$/.test(y.slice(x.length - 1))) return true;    // make → making
    if (/[^aeiou]y$/.test(x) && y.startsWith(x.slice(0, -1)) && /^(ies|ied|ier|iest)$/.test(y.slice(x.length - 1))) return true;   // study → studies
    if (y.startsWith(x + x.slice(-1)) && /^(ing|ed|er|est)$/.test(y.slice(x.length + 1))) return true;                // stop → stopped, run → running
    const yg = y.replace(/^([a-zäöü]{0,8}?)ge(?=[a-zäöü]{3})/, "$1"), yz = y.replace(/^([a-zäöü]{1,8}?)zu(?=[a-zäöü]{3})/, "$1"), st = x.replace(/e?n$/, ""), ok_ = (z, t) => z.startsWith(t) && SW_END.test(z.slice(t.length));
    if (/[a-zäöü]{2}e?n$/.test(x) && st.length >= 3) for (const z of [y, yu, yg, yz, yg.replace(/äu/g, "au").replace(/ä/g, "a").replace(/ö/g, "o").replace(/ü/g, "u")]) if (z === x || ok_(z, st) || ok_(z, x)) return true;   // sagen → gesagt, stören → stört, runterkommen → runterzukommen
    if (x.length >= 5) { const need = Math.max(5, Math.ceil(x.length * .6));
      if (pfx(x, y) >= need || (yg !== y && pfx(x, yg) >= 5) || pfx(st, y) >= need) return true }
    return false;
  }
  /* 18.12 (скриншоты преподавателя): 1) отделяемый глагол — приставка уже стоит в предложении («Meine Nachbarn ___ schon lange zusammen»):
     слово рамки «zusammenleben» = ответ «leben»; 2) слова выражения уже есть рядом с пропуском («sie ___ sich gut.»): «sich gut verstehen» → «verstehen».
     gapCtx(gap) — слова предложения до и после пропуска (другие пропуски — граница), ctxTrim — выражение без слов, которые уже стоят рядом. */
  const SEPV = "zusammen zurück weiter vorbei heraus herein hinaus hinein heraus herunter hinunter herum hinauf herauf voraus voran fern fest frei kennen statt teil weg los nach mit vor auf aus ein ab an zu bei her hin um durch wieder spazieren sauber kaputt fertig hoch heim entgegen nieder zurecht bereit bekannt dabei dazu davon fort".split(" ").sort((a, b) => b.length - a.length);
  const ctN = x => String(x || "").toLowerCase().normalize("NFC").replace(/ß/g, "ss").replace(/[«»"„“”]/g, " ");
  function gapCtx(gap) {
    const it = gap && (gap.closest("p,li") || gap.parentNode); if (!it) return null; let pre = "", post = "";
    const tw = document.createTreeWalker(it, NodeFilter.SHOW_TEXT); let t;
    while ((t = tw.nextNode())) { const el = t.parentElement; if (!el || gap.contains(t) || el.closest(".n,.hint,.sn,.emo,.sd-fx-fly")) continue;
      const og = el.closest(".gap"), d = og ? " | " : " " + t.data + " ";
      if (gap.compareDocumentPosition(t) & Node.DOCUMENT_POSITION_FOLLOWING) post += d; else pre += d }
    const cut = (s_, back) => { const parts = ctN(s_).split(/[.!?;:|]/); return back ? parts[parts.length - 1] : parts[0] };
    const tok = s_ => s_.split(/[^a-zäöüa-z0-9'’-]+/i).filter(Boolean);
    const P = tok(cut(pre, true)), Q = tok(cut(post, false)), Q2 = tok(ctN(post).split(/[,.!?;:|–—]/)[0]);
    return { pre: P, post: Q, end: Q2[Q2.length - 1] || "", near: new Set(P.slice(-3).concat(Q.slice(0, 3))) };      // end — последнее слово части предложения: там стоит отделяемая приставка
  }
  function ctxTrim(w, c) {          // выражение без слов, что уже стоят рядом с пропуском; отделяемая приставка, что уже стоит после, — тоже
    if (!c) return w; let A = ctN(w).split(/\s+/).filter(Boolean); if (A.length < 1) return w;
    if (A.length > 1) { const B = A.filter(x => !c.near.has(x)); if (B.length && B.length < A.length) A = B }
    A = A.map(x => { if (x.length < 6) return x; const p = SEPV.find(p_ => x.startsWith(p_) && x.length - p_.length >= 3); return p && c.end === p ? x.slice(p.length) : x });
    return A.join(" ");
  }
  function sameWord(w, f, c) {   // то же слово (выражение) в другой форме: каждое значимое слово выбранного есть в ответе (в своей форме)
    if (c) { const w2 = ctxTrim(w, c); if (w2 !== ctN(w).split(/\s+/).filter(Boolean).join(" ") && sameWord(w2, f)) return true }
    const tk = s => fNorm(s).replace(/[«»"„“”]/g, "").split(/\s+/).filter(Boolean), A = tk(w), B = tk(f); if (!A.length || !B.length) return false;
    const C = A.filter(x => !SW_STOP.has(x)), use = C.length ? C : A;
    if (use.every(x => B.some(y => tokSame(x, y)))) return true;
    const D = B.filter(y => !SW_STOP.has(y) && y.length >= 3);          // в пропуске — только часть выражения: «sich gut verstehen» → «versteht», «frei haben» → «frei»
    return D.length > 0 && D.length < use.length && D.every(y => use.some(x => tokSame(x, y)));
  }
  /* 18.12 (скриншот преподавателя, de86_U7 1.3: «ответ не проверяется»): строка ключа для пропуска — общая для всех проверок.
     1) пропусков столько же, сколько ответов — по порядку; 2) у пункта номер и один пропуск — по номеру; 3) у пропуска своя метка «(5)» (текст с подсказками) —
     по ней; отделяемый глагол разбит на два пропуска с одной меткой («(5) sehe … (5) an») — каждому своя часть ответа «sehe … an».
     Раньше в тексте, где пропусков на один больше, чем ответов, не проверялся ни один пропуск. */
  function gapKey(g, gap) {
    const E = window.siteLX && window.siteLX.ex(g.num); if (!E || !Array.isArray(E.a) || !gap) return null;
    const all = [...g.el.querySelectorAll(".gap.ia-w")], gi = all.indexOf(gap); if (gi < 0) return null;
    if (E.a.length === all.length) return E.a[gi] || null;
    const p = gap.closest("p,li"), n = p && parseInt(((p.querySelector(".n") || {}).textContent || ""), 10);
    if (p && n > 0 && p.querySelectorAll(".gap.ia-w").length === 1) return E.a[n - 1] || null;
    const lab = x => { let h = x.previousSibling, k = 0; while (h && k++ < 4) { if (h.nodeType === 1 && h.classList.contains("sn")) { const m = txt(h).match(/^\(?(\d+)\)?$/); return m ? +m[1] : 0 }
      if (h.nodeType === 1 && (h.classList.contains("gap") || h.matches("p,li,br"))) return 0; h = h.previousSibling } return 0 };
    const sn = lab(gap); if (!sn || !E.a[sn - 1]) return null;
    const same = all.filter(x => lab(x) === sn); if (same.length < 2) return E.a[sn - 1];
    const e = E.a[sn - 1], parts = String(e.a || "").split(/\s*(?:…|\.\.\.)\s*/).map(x => x.trim()).filter(Boolean);
    if (parts.length !== same.length) return null;
    return { a: parts[same.indexOf(gap)], alt: [], n: e.n };
  }
  function keyForm(g, gap) {
    const E = window.siteLX && window.siteLX.ex(g.num); if (!E || !Array.isArray(E.a)) return null;
    const one = s_ => String(s_ || "").split(/\s+\/\s+/)[0].trim(), e = gapKey(g, gap);
    return e ? one(e.a) : null;
  }
  function fixForms() {
    const g = G[cur]; if (!RG.on || !g) return; const bank = fxBankOf(g) || (bankEl && bankEl.isConnected ? bankEl : null); if (!bank) return;
    const words = [...bank.querySelectorAll(".ia-chip")].map(c => txt(c).trim());
    g.el.querySelectorAll(".gap.ia-w").forEach(gap => { if (gap._fx || document.activeElement === gap || !gap.classList.contains("ia-c") && !gap._ent) return; const t = txt(gap).trim(); if (!t || !words.some(w => w.toLowerCase() === t.toLowerCase())) return;
      const f = keyForm(g, gap); if (!f || f === t || !sameWord(t, f, gapCtx(gap))) { if (FX.on && FX.g === g) fxJudge(g, gap, Date.now() - FX.local < 3000); return }
      if (FX.on && FX.g === g && !RM) return fxMorph(g, gap, t, f);
      gap.textContent = f; gap.dispatchEvent(new Event("input", { bubbles: true })); if (FX.on && FX.g === g) fxJudge(g, gap, true) });
  }
  /* 15.12 (вечер, просьба преподавателя): ответ верный, но написан не так, как в ключе — маленькая буква (april → April), ss вместо ß, лишняя точка,
     другие кавычки или пробелы — по Enter (с 25.12 — только по Enter) текст становится формой из ключа. Неверный ответ не трогаем
     (ключ до сданной домашки не показываем). Исправление идёт как обычный ввод — его подхватывают сохранение и синхронизация урока (interact.py). */
  const cfN = s => String(s || "").normalize("NFC").toLowerCase().replace(/ß/g, "ss").replace(/[.,!?;:«»"„“”'’`´]/g, "").replace(/\s+/g, " ").trim();
  function keyRaw(g, gap) {
    const E = window.siteLX && window.siteLX.ex(g.num); if (!E || !Array.isArray(E.a)) return [];
    const e = gapKey(g, gap); if (!e) return []; const out = [];
    [e.a].concat(e.alt == null ? [] : e.alt).forEach(x => String(x || "").split(/\s+\/\s+|\(|\)/).forEach(y => { y = y.replace(/\s+/g, " ").trim().replace(/[.!?]+$/, ""); if (y) out.push(y) }));
    return out;
  }
  function caseFix(gap) {
    if (!gap || !gap.isConnected || gap._fx || document.activeElement === gap) return;
    const g = G.find(x => x.el && x.el.contains(gap)); if (!g) return; const t = txt(gap); if (!t) return;
    const K = keyRaw(g, gap); if (!K.length || t === K[0]) return;
    let k = K.find(x => cfN(x) === cfN(t));
    if (!k) { const t2 = ctxTrim(t, gapCtx(gap)); if (cfN(t2) !== cfN(t)) k = K.find(x => cfN(x) === cfN(t2)) }       // 18.12: «sich gut verstehen» + «sich gut» → «verstehen»
    else if (K[0] && k !== K[0] && cfN(ctxTrim(k, gapCtx(gap))) === cfN(K[0])) k = K[0];         // вариант ключа с теми же словами, что уже рядом, — форма без них
    if (!k || k === t) return;
    gap.textContent = k; gap.dispatchEvent(new Event("input", { bubbles: true }));
    if (FX.on && FX.g === g) fxJudge(g, gap, true);
  }
  document.addEventListener("focusout", e => { const gap = e.target.closest && e.target.closest(".gap.ia-w"); if (gap && gap._ent) setTimeout(() => caseFix(gap), 0) }, true);
  let ffT = 0; new MutationObserver(ms => { if (!RG.on) return; if (ms.some(m => { const t = m.target.nodeType === 3 ? m.target.parentElement : m.target; return t && t.closest && t.closest(".gap.ia-w") })) { clearTimeout(ffT); ffT = setTimeout(fixForms, 30) } })
    .observe(page, { subtree: true, childList: true, characterData: true });
  /* =================== 🎯 Сцена (13.12, прототип по просьбе преподавателя: «не кусок текста, а игра») ===================
     Упражнения «рамка слов + пропуски» в круге: в центре крупно один пункт; слова рамки — на дугах-орбитах под ним (слегка покачиваются);
     пункты — бусины на дуге над ним (верный — в инее, неверный — янтарный, текущий — крупный; нажать — перейти).
     Слово летит по дуге в пропуск и на глазах становится нужной формой из ключа: лишнее (артикль, старое окончание) тает, новое окончание
     печатается буква за буквой другим цветом (Mathematikerin → Mathematiker·innen). Верно — пункт вспыхивает, бусина замерзает и через секунду
     въезжает следующий (только у того, кто ответил; второй экран идёт следом по синхронизации кусков); неверно — пропуск вздрагивает и краснеет.
     Всё верно — по кругу проходит северное сияние, «Готово» зовёт. ☰ на ободке — все пункты списком (как раньше), ◎ — снова сцена (sd_fx). */
  const FX = { on: false, g: null, bank: null, ph: null, local: 0, aur: {} };
  const fxEl = document.createElement("div"); fxEl.className = "sd-fx"; fxEl.innerHTML = `<div class="sd-fx-beads"></div><div class="sd-fx-bank"></div>`;
  const FXT = { uk: { list: "Усі пункти списком", stage: "Сцена: по одному пункту", item: "Пункт" }, ru: { list: "Все пункты списком", stage: "Сцена: по одному пункту", item: "Пункт" } }[lang()];
  const fxPref = () => LSg("sd_fx") !== "0";
  const fxBankOf = g => g.el.querySelector(".box.ia-bank") || (FX.g === g && FX.bank ? FX.bank : null);
  const fxCan = (g, K) => !!(K && K.kind === "list" && K.U.length >= 2);       // 13.12: сцена — для всех упражнений-списков (пункты)
  const fxWant = (g, K) => fxPref() && fxCan(g, K);
  function keyEntry(g, gap) {               // строка ключа (check.json) для пропуска: по порядку пропусков, иначе по номеру пункта
    const E = window.siteLX && window.siteLX.ex(g.num); if (!E || !Array.isArray(E.a)) return null;
    return gapKey(g, gap);
  }
  function keyAll(g, gap) {
    const e = keyEntry(g, gap); if (!e) return null; const out = [];
    [e.a].concat(e.alt == null ? [] : e.alt).forEach(x => String(x || "").split(/\s+\/\s+|\(|\)/).forEach(y => { y = fNorm(y); if (y) out.push(y) }));
    return out.length ? out : null;
  }
  /* 22.12 (скриншот преподавателя, a2_5 1.10: «der Garage» — зелёный): артикль перед сравнением отбрасывался, и неверный род засчитывался.
     Слово вписано с артиклем, а в ключе у этого же слова артикль другой — это ошибка. Без артикля — как раньше; из рамки слов (артикль там словарный) — как раньше */
  const ART_ = /^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|eines)\s+(.+)$/i;
  function artBad(g, gap) {
    const m = txt(gap).trim().match(ART_), e = m && keyEntry(g, gap); if (!e || g.el.querySelector(".ia-bank,.box.bank")) return false;
    const w = sNorm(m[2]), V = [e.a].concat(e.alt == null ? [] : e.alt).flatMap(x => String(x || "").split(/\s+\/\s+|[()]/)).map(x => x.replace(/^\s*[а-яёіїєґ]+:\s*/i, "").trim().match(ART_)).filter(x => x && sNorm(x[2]) === w);
    return V.length > 0 && !V.some(x => x[1].toLowerCase() === m[1].toLowerCase());
  }
  const sNorm = x => fNorm(x).replace(/[«»"„“”'’–—-]/g, " ").replace(/\s+/g, " ").trim();
  const longKey = K => K.some(k => k.split(" ").length > 3);       // длинный ответ (фраза, перевод): «верно» — только при точном совпадении, иначе нейтрально
  /* 16.12 (просьба преподавателя): неполный ответ в пропуске части урока засчитывается. Ответ по ключу — выражение или предложение (3+ слова),
     вписано меньше слов (одно слово или пару букв), и всё вписанное — из ответа: слово целиком, его начало от 2 букв или слово с одной опечаткой (от 4 букв).
     По Enter в пропуске проявляется полный ответ (дописанное подсвечено, как у опечатки); до Enter пропуск нейтральный (25.12).
     Слово, которого в ответе нет, — как раньше (не засчитано). Короткие ответы (1–2 слова: формы, окончания, ins Kino) — строго, как раньше.
     Только части урока (lessons/<урок>/partN.html), не Архив и не доп. упражнения. Проверка — node tools/part_ok_test.js */
  const PART_PG = /\/lessons\/[^/]+\/part\d+\.html$/.test(location.pathname), PART_MIN = 3;
  const pN = s => String(s || "").toLowerCase().normalize("NFC").replace(/ß/g, "ss").replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue")
    .replace(/['’`´]/g, "").replace(/[^\p{L}\p{N}]+/gu, " ").trim().split(" ").filter(Boolean);
  const pLev1 = (a, b) => { if (Math.abs(a.length - b.length) > 1) return false; let i = 0; while (i < a.length && a[i] === b[i]) i++;
    return a.slice(i + 1) === b.slice(i + 1) || a.slice(i) === b.slice(i + 1) || a.slice(i + 1) === b.slice(i) };
  function partOf(t, k) {                   // t — вписанное, k — ответ ключа: верный кусок?
    const S = pN(t), W = pN(k); if (W.length < PART_MIN || !S.length || S.length >= W.length || S.join("").length < 2) return false;
    const used = W.map(() => false), fit = (s, w) => s === w ? 3 : s.length >= 2 && w.startsWith(s) ? 2 : s.length >= 4 && pLev1(s, w) ? 1 : 0;
    return S.every(s => { let bj = -1, bv = 0; W.forEach((w, j) => { if (!used[j]) { const v = fit(s, w); if (v > bv) { bv = v; bj = j } } }); if (bj < 0) return false; used[bj] = true; return true });
  }
  function partFull(g, gap, t) {            // полный ответ ключа, кусок которого вписан, или null
    if (!PART_PG || !t) return null; const e = keyEntry(g, gap); if (!e) return null; const A = [];
    [e.a].concat(e.alt == null ? [] : e.alt).forEach(x => String(x || "").split(/\s+\/\s+/).forEach(y => { y = y.replace(/\s*\([^)]*\)\s*/g, " ").replace(/\s+/g, " ").trim(); if (y && !/…|\.\.\./.test(y)) A.push(y) }));
    return A.find(a => partOf(t, a)) || null;
  }
  /* 17.12 (журнал be22 1.5): слово из рамки с «…» («Would you like…?») — то же, что ключ без «…» (как lxN в site.js); ключ с «…» — по-прежнему строго */
  /* 25.12 (просьба преподавателя: «ученик нажимает на лампочку — и ответ вписывается сам; вписывать только по Enter»): вписанное рукой и ещё не подтверждённое Enter
     сайт не дописывает, не склоняет и не исправляет. Кусок ответа и словарная форма до Enter — нейтрально ("fill"); ушёл к инструменту на ободке (_hold) — ошибки не показываем.
     Слово, положенное из рамки (ia-c), становится нужной формой сразу, как раньше. */
  const rawForm = (g, gap) => { if (!fxBankOf(g)) return false; const t = txt(gap).trim(), f = keyForm(g, gap); return !!(t && f && sameWord(t, f, gapCtx(gap))) };
  document.addEventListener("pointerdown", e => { const gap = document.activeElement; if (gap && gap.matches && gap.matches(".gap.ia-w")) gap._hold = !!(e.target.closest && e.target.closest(".sd-gm-rb") || popEl.contains(e.target)) }, true);
  document.addEventListener("focusin", e => { const gap = e.target.closest && e.target.closest(".gap.ia-w"); if (gap) gap._hold = gap._ent = false }, true);
  const fxState = (g, gap) => { const t = sNorm(txt(gap)); if (!t) return ""; const K = keyAll(g, gap); if (!K) return "fill"; const KK = K.map(sNorm), t2 = t.replace(/…|\.\.\./g, " ").replace(/\s+/g, " ").trim();
    if (artBad(g, gap)) return longKey(KK) ? "fill" : "bad";
    return KK.includes(t) || (t2 && KK.includes(t2)) ? "ok" : longKey(KK) || !gap.classList.contains("ia-c") && (gap._hold || partFull(g, gap, txt(gap)) || rawForm(g, gap)) ? "fill" : "bad" };
  function itemKey(g, it) {                 // ответ пункта из ключа: по номеру пункта, иначе по порядку
    const E = window.siteLX && window.siteLX.ex(g.num); if (!E || E.m === "open" || !Array.isArray(E.a)) return null;
    const n = parseInt(((it.querySelector(".n") || {}).textContent || ""), 10), U = (g.ckK && g.ckK.U) || [], e = n > 0 ? E.a[n - 1] : E.a[U.indexOf(it)];
    return e ? [e.a].concat(e.alt == null ? [] : e.alt).map(String) : null;
  }
  /* 17.12 (сбои: «нет ключа, а проверено»): в тексте с пропусками (1.3) пункт — абзац без номера, и itemKey брал ключ по номеру абзаца
     (абзацы без пропусков сдвигают номер, у абзаца с двумя пропусками — один ключ). Для журнала и «слуха» — ключи его пропусков (проверка их не меняется) */
  function gapKeys(g, it, all) {             // null — пункт не такой; [] — абзац текста без пропусков; all — с вариантами (alt)
    if (parseInt(((it.querySelector(".n") || {}).textContent || ""), 10) > 0 || it.querySelector(".ia-slot,.ia-build,.sd-pk,.ia-pick")) return null;
    const gs = [...it.querySelectorAll(".gap.ia-w")]; if (!gs.length) return it.closest(".reading") ? [] : null;
    return gs.flatMap(x => { const k = keyEntry(g, x); return !k ? [""] : all ? [k.a].concat(k.alt == null ? [] : k.alt).map(String) : [String(k.a)] });
  }
  function fxItem(g, it) {                  // "" | ok | bad | fill | part | seen
    const lt = ltPlan(g); if (lt && lt.U.includes(it)) return ltState(g, lt, lt.U.indexOf(it));
    const st = [];
    const pk = it.classList.contains("sd-pk") ? [it] : [...it.querySelectorAll(".sd-pk")];
    pk.forEach(p_ => st.push(p_.classList.contains("sd-pk-ok") ? "ok" : p_.classList.contains("sd-pk-bad") ? "bad" : ""));
    it.querySelectorAll(".gap.ia-w").forEach(x => st.push(fxState(g, x)));
    const sl = it.querySelectorAll(".ia-slot"); if (sl.length) { const on = it.querySelector(".ia-slot.ia-c"), K = itemKey(g, it);
      const lab = (on && (on.dataset.lab || txt(on)) || "").trim(), slotK = k => { k = k.trim(); const m = k.match(/^([①-⑳❶-❿])(?:\s|$)/); return m ? m[1] : k };     // 18.12: ключ «③ The lift is slow…» — это ③
      st.push(!on ? "" : !K ? "fill" : K.some(k => k.trim() === lab || slotK(k) === lab) ? "ok" : "bad") }
    it.querySelectorAll(".ia-build").forEach(b => st.push(bkState(g, it, b)));
    it.querySelectorAll("input:not([type=checkbox]):not([type=radio]),textarea").forEach(x => st.push(x.value.trim() ? "fill" : ""));
    if (!st.length) return it._seen ? "seen" : "";
    return st.every(x => x === "ok") ? "ok" : st.includes("bad") ? "bad" : st.every(Boolean) ? "fill" : st.some(Boolean) ? "part" : "";
  }
  /* 15.12 (просьба преподавателя): 🧩 кирпичики — реакция «верно / неверно». Раньше собранное сравнивалось с ключом как textContent строки,
     а кирпичики в ней стоят без пробелов («whereisthe light…») — верный ответ никогда не совпадал: ни зелёного, ни «колеса», ни перехода дальше,
     а Sprich-Kern ещё и зажигал таблички ошибки. Теперь: части — через пробел, знаки препинания прилипают; совпало с ключом (без регистра и знаков) — верно;
     не совпало — Sprich-Kern (sdcheck.js + разборщик parse.js) смотрит, не другой ли это верный порядок частей (Every evening my son sits…), пока он думает — нейтрально.
     Цвет строки (fx-ok / fx-wr) считается из самих кирпичиков — одинаков у преподавателя и ученика в видеоуроке и после перезагрузки. */
  const bkText = b => [...b.querySelectorAll(".ia-chip")].map(c => txt(c)).filter(Boolean).join(" ").replace(/\s+([,.!?;:…])/g, "$1").replace(/([¿¡„«])\s+/g, "$1");
  var BKP = null;
  function bkLoad() { return BKP || (BKP = Promise.all([["sdcheck.js?v=5", "sdCheck"], ["parse.js?v=2", "sdParse"]].map(([src, nm]) => new Promise(res => { if (window[nm]) return res(window[nm]);
    const sc = document.createElement("script"); sc.src = PBASE + src; sc.onload = () => res(window[nm] || null); sc.onerror = () => res(null); document.head.appendChild(sc) })))) }
  /* 18.12 (прогон be22 2.5): английские кирпичики «do | not», «they | are» и ключ «Don't …, They're …» — одно и то же; раньше верная сборка была «неверно» */
  const EN_C = [[/\bwon[’']t\b/gi, "will not"], [/\bcan[’']t\b/gi, "can not"], [/\bcannot\b/gi, "can not"], [/\bshan[’']t\b/gi, "shall not"], [/\b(\w+)n[’']t\b/gi, "$1 not"],
    [/\b(i)[’']m\b/gi, "$1 am"], [/\b(\w+)[’']re\b/gi, "$1 are"], [/\b(\w+)[’']ve\b/gi, "$1 have"], [/\b(\w+)[’']ll\b/gi, "$1 will"], [/\b(\w+)[’']d\b/gi, "$1 would"],
    [/\b(he|she|it|that|there|what|where|who|how|here|this)[’']s\b/gi, "$1 is"]];
  const enX = s_ => khTL() === "en" ? EN_C.reduce((a, [r, t]) => a.replace(r, t), String(s_ || "")) : String(s_ || "");
  function bkState(g, it, b) {                // "" | part | chk (Sprich-Kern думает) | fill (ключа нет) | ok | bad
    const left = b.parentNode && b.parentNode.querySelector(".ia-parts .ia-chip:not(.ia-used)"), t = bkText(b);
    if (!sNorm(t)) return ""; if (left) return "part";
    let K = itemKey(g, it); if (!K) return "fill";
    /* 23.12: «Вопрос к ответу» — вопросительное слово кнопками [Womit / Mit wem / …], остальное кирпичиками: ключ — целый вопрос, кирпичики сверяются без первого слова (слово проверяет pkPaint) */
    const po = [...it.querySelectorAll(".ia-pick .ia-opt")].map(o => txt(o).trim()).filter(Boolean);
    if (po.length) K = K.concat(K.flatMap(k => k.split(/\s+\/\s+/)).flatMap(k => po.filter(o => k.trim().toLowerCase().startsWith(o.toLowerCase() + " ")).map(o => k.trim().slice(o.length + 1))));
    // 17.12: кирпичик-знак («?», «!», «.») — только последним (раньше «hast Zeit du ? jetzt» засчитывалось: знаки при сравнении не видны)
    const cs = [...b.querySelectorAll(".ia-chip")].map(c => txt(c).trim()).filter(Boolean);
    if (cs.slice(0, -1).some(c => /^[?!.…]+$/.test(c))) return "bad";
    if (K.map(sNorm).includes(sNorm(t)) || K.map(k => sNorm(enX(k))).includes(sNorm(enX(t)))) return "ok";
    const C = b._bkC; if (C && C.t === t) return C.st;
    b._bkC = { t, st: "chk" };
    bkLoad().then(([CK, P]) => { let st = "bad";
      try { if (CK) { const r = CK.cmp(t, K, { tl: khTL() }); if (r && r.res === "ok" && !r.pend) st = "ok";
          else if (r && r.pend && P) return Promise.resolve(CK.order(r, P)).then(r2 => r2 && r2.res === "ok" ? "ok" : "bad") } } catch (e) { }
      return st }).catch(() => "bad").then(st => { if (!b._bkC || b._bkC.t !== t) return; b._bkC.st = st; bkPaint(); if (FX.on && FX.g === g) fxEval(g, true) });
    return "chk";
  }
  /* цвет и реакция для всех строк кирпичиков страницы (лист, круг, сцена). Реакция — только на смену состояния пункта (номер упражнения + пункта),
     поэтому перестройка упражнения слоем interact.py при синхронизации не даёт ложных «колёс»; в сцене реакцию делает fxEval */
  const BKS = new Map();
  function bkPaint() {
    page.querySelectorAll(".ia-build").forEach(b => { const ex = b.closest(".ex"), g = G.find(x => x.el === ex); if (!g) return;
      const it = b.closest("p,li") || b.parentNode, st = bkState(g, it, b), k = g.num + "|" + [...ex.querySelectorAll(".ia-build")].indexOf(b), was = BKS.get(k); BKS.set(k, st);
      b.classList.toggle("fx-ok", st === "ok"); b.classList.toggle("fx-wr", st === "bad");
      if (was === undefined || was === st || g !== G[cur] || (FX.on && FX.g === g)) return;
      if (st === "ok") { if (RG.on) cheer(); fxPulse(b, "fx-win", 1300); rimeOk(g, it) }
      else if (st === "bad") { fxPulse(b, "fx-shake", 600); oops(g, it) } });
  }
  let bkT = 0; new MutationObserver(ms => { if (!ms.some(m => m.target.closest && m.target.closest(".ia-build,.ia-parts"))) return; clearTimeout(bkT); bkT = setTimeout(bkPaint, 120) })
    .observe(page, { subtree: true, childList: true });
  setTimeout(bkPaint, 400);
  /* 15.12 (просьба преподавателя): «new (1) (квартира) [   ]» → «new [квартира]»: номер пропуска (.sn) убран, подсказка на родном языке (.hint) —
     полупрозрачным шрифтом внутри самой ячейки, пока ячейка пуста. Подсказки кириллицей (значение слова).
     29.12 (просьба преподавателя, Мини-ралли): начальная форма после номера — «(1) (anrufen) [   ]» → «[anrufen]» — тоже внутри; у второй части глагола номер убран, ячейка пустая.
     Длинная подсказка (> 26 знаков) — в две строки. «в скобках» и «после номера» в задании → «в прямоугольнике» (phTask; в печати — как в файле: там скобки и номера остаются).
     Номер и подсказку прячет CSS по data-ph у ячейки; слой interact.py при синхронизации перестраивает упражнение — phSet ставит data-ph заново. */
  function phSet() {
    page.querySelectorAll(".gap").forEach(gp => {
      if (gp.dataset.ph == null) { let h = gp.previousSibling; while (h && h.nodeType === 3 && !h.data.trim()) h = h.previousSibling;
        const t = h && h.nodeType === 1 && h.classList.contains("hint") ? txt(h).replace(/^\(\s*|\s*\)$/g, "").trim() : "";
        if (!t) return; const lat = /[a-zäöüß]/i.test(t), cyr = /[а-яёіїєґ]/i.test(t);
        if (lat) { let n = h.previousSibling; while (n && n.nodeType === 3 && !n.data.trim()) n = n.previousSibling; if (!n || n.nodeType !== 1 || !n.classList.contains("sn")) return }      // без номера латиница — это реплика или задание, не начальная форма
        else if (!cyr) return;
        const two = lat && t.length > 26; gp.dataset.ph = t; gp.classList.toggle("gm-ph2", two);
        gp.style.setProperty("--phw", (two ? Math.min(16, t.length * .27 + 3) : Math.min(16, t.length * (lat ? .52 : .62) + 1.6)).toFixed(2) + "em") }
      gp.classList.toggle("gm-phe", !txt(gp).trim());
    });
    phTask(false);
  }
  const PH_T = [[/из скобок/g, "из прямоугольника"], [/([Вв]) скобках/g, "$1 прямоугольнике"], [/([УуВв]) дужках/g, "$1 прямокутнику"], [/з дужок/g, "з прямокутника"],
    [/слов([оа]) после номера/g, "слов$1 в прямоугольнике"], [/После номера/g, "В прямоугольнике"], [/серым после номера/g, "серым в прямоугольнике"], [/Після номера/g, "У прямокутнику"],
    [/на две линейки с одним номером/g, "в два прямоугольника"], [/обе части под одним номером/g, "два прямоугольника"], [/ з тим самим номером/g, ""], [/\s*Записуй (?:форму|слово) з номером пропуску\./g, ""]];
  const phOrig = new WeakMap();
  function phTask(print) {
    page.querySelectorAll(".ex").forEach(ex => { if (!ex.querySelector(".gap[data-ph]") || [...ex.querySelectorAll(".hint")].some(h => !(h.nextElementSibling && h.nextElementSibling.matches(".gap[data-ph]")))) return;
      ex.querySelectorAll(".task").forEach(k => { const w = document.createTreeWalker(k, NodeFilter.SHOW_TEXT); let n;
        while ((n = w.nextNode())) { if (print) { if (phOrig.has(n)) n.data = phOrig.get(n); continue }
          const v = PH_T.reduce((a, [x, y]) => a.replace(x, y), n.data); if (v !== n.data) { phOrig.set(n, n.data); n.data = v } } }) });
  }
  addEventListener("beforeprint", () => { clearTimeout(phT); phTask(true) }); addEventListener("afterprint", () => phTask(false));
  let phT = 0; new MutationObserver(() => { clearTimeout(phT); phT = setTimeout(phSet, 60) }).observe(page, { subtree: true, childList: true, characterData: true });
  page.addEventListener("input", e => { const gp = e.target.closest && e.target.closest(".gap[data-ph]"); if (gp) gp.classList.toggle("gm-phe", !txt(gp).trim()) }, true);
  phSet();
  /* 15.12: сопоставления в круге — все пары страницы соединены верно (по ключу check.json) → «колесо» и через 1,6 с следующая страница (у обоих экранов:
     решение одно и то же, поэтому переход тоже; кто уже перешёл по синхронизации — у того ничего не происходит). Цвета пар не меняем.
     16.12 (вечер, просьба преподавателя): верно соединённая пара (по ключу) — зелёный ободок у обеих половинок (класс gm-mok, mtPaint);
     неверную не помечаем, пару разъединили — ободок уходит. В круге и на листе. */
  function mtPaint() {
    page.querySelectorAll(":scope>.ex").forEach(ex => { const m = ex.querySelector(".match"); if (!m) return;
      const g = G.find(x => x.el === ex), key = g && mKey(g), good = new Set();
      if (key) { const cells = [...m.children].filter(x => !/^(svg)$/i.test(x.tagName) && !x.classList.contains("sd-gm-thr") && !x.classList.contains("lx-lines")), L = [];
        for (let i = 0; i + 2 < cells.length; i += 3) L.push(cells[i]);
        const R_ = [...m.querySelectorAll(".ia-mr.ia-c")];
        L.forEach((l, i) => { if (!key[i] || !l.classList.contains("ia-c")) return; const c = l.style.getPropertyValue("--ia-bd"); if (!c) return;
          const r = R_.find(x => x.style.getPropertyValue("--ia-bd") === c); if (r && mtLetter(r) === key[i]) { good.add(l); good.add(r) } }) }
      m.querySelectorAll(".ia-ml,.ia-mr").forEach(x => { const on = good.has(x); if (x.classList.contains("gm-mok") !== on) x.classList.toggle("gm-mok", on) }) });
  }
  let mpT = 0; new MutationObserver(ms => { if (!ms.some(m => m.target.closest && m.target.closest(".match") && !(m.type === "attributes" && m.attributeName === "class" && m.oldValue != null && m.oldValue.replace(/\s*gm-mok/g, "") === String(m.target.className).replace(/\s*gm-mok/g, "")))) return;
    clearTimeout(mpT); mpT = setTimeout(() => { try { mtPaint() } catch (e) { } }, 200) })
    .observe(page, { subtree: true, attributes: true, attributeOldValue: true, attributeFilter: ["class", "style"], childList: true });
  setTimeout(() => { try { mtPaint() } catch (e) { } }, 1500);
  var mtT = 0;
  const mtLetter = c => ((c && c.querySelector(".n") || {}).textContent || "").trim().replace(/[.)]/g, "").toLowerCase();
  function mtEval() {
    const g = G[cur]; if (!RG.on || !g || !g.ckK || g.ckK.kind !== "match" || !g.cks || !g.cks[g.ck]) return;
    const key = mKey(g), m = g.el.querySelector(".match"); if (!key || !m) return; const U = g.ckK.U;
    /* строки берём из разметки заново: ответ собеседника приходит перестройкой упражнения, а g.ckK может ещё держать старые узлы */
    const cells = [...m.children].filter(x => !/^(svg)$/i.test(x.tagName) && !x.classList.contains("sd-gm-thr") && !x.classList.contains("lx-lines")), L = [];
    for (let i = 0; i + 2 < cells.length; i += 3) L.push(cells[i]);
    const R_ = [...m.querySelectorAll(".ia-mr.ia-c")], idx = g.cks[g.ck].map(r_ => U.indexOf(r_)).filter(i => i >= 0 && L[i] && txt(L[i]).trim()); if (!idx.length) return;
    { const V = [], W = L.map((l, i) => { if (!l || !l.classList.contains("ia-c") || !key[i]) return ""; const c = l.style.getPropertyValue("--ia-bd"), r = R_.find(x => x.style.getPropertyValue("--ia-bd") === c), t = r ? mtLetter(r) : ""; if (t && t === key[i]) V.push(i); return t && t !== key[i] ? i + t : "" }).filter(Boolean);
      if (g.mtW) W.forEach(w => { if (!g.mtW.includes(w)) try { document.dispatchEvent(new CustomEvent("sd:oops", { detail: { k: [((location.pathname.match(/part(\d+)/) || [])[1] || ""), g.num, "m", w].join("|") } })) } catch (e) { } }); V.forEach(i => { try { document.dispatchEvent(new CustomEvent("sd:good", { detail: { k: [((location.pathname.match(/part(\d+)/) || [])[1] || ""), g.num, "m", i].join("|") } })) } catch (e) { } }); g.mtW = W }      // 25.12: неверная пара — тоже ошибка для инея
    const ok = idx.every(i => { const l = L[i]; if (!l.classList.contains("ia-c")) return false;
      const c = l.style.getPropertyValue("--ia-bd"), r = R_.find(x => x.style.getPropertyValue("--ia-bd") === c); return !!r && mtLetter(r) === key[i] });
    g.mtOk = g.mtOk || {}; const was = g.mtOk[g.ck]; g.mtOk[g.ck] = ok; if (!ok || was !== false) return;      // уже было верно / первый взгляд (после перезагрузки) — без реакции
    cheer(); const k0 = g.ck; clearTimeout(mtT);
    if (AUTO && k0 < g.cks.length - 1) mtT = setTimeout(() => { if (G[cur] === g && g.ck === k0 && g.cks && g.mtOk[k0]) ckGo(k0 + 1) }, 1600);
  }
  let mtQ = 0; new MutationObserver(ms => { if (!RG.on || !ms.some(m => m.target.closest && m.target.closest(".match"))) return; clearTimeout(mtQ); mtQ = setTimeout(mtEval, 260) })
    .observe(page, { subtree: true, attributes: true, attributeFilter: ["class", "style"], childList: true });
  /* 16.12 (просьба преподавателя: «многие упражнения не переходят дальше после верного ответа, некоторые переходят»):
     автопереход для ВСЕХ упражнений с проверкой по ключу, у обоих экранов видеоурока.
     Раньше дальше шли только сцена (по одному пункту, fxEval) и страницы пар (mtEval); страница из нескольких пунктов, текст с пропусками (1.3, 1.6…)
     и последний пункт упражнения стояли, пока не нажмёшь «Готово».
     Теперь: страница решена верно (все поля её пунктов — «верно») → следующая нерешённая страница; всё упражнение решено → «Готово» само
     (отметка ✓ и следующее упражнение; в конце части — экран конца). Кто ответил — через 2,6 с (упражнение — 3,2 с), второй экран — на 1,2 с позже
     (обычно его уже перевела синхронизация — тогда ничего не делает). Уже решённое при входе (повторный заход) — без автоперехода.
     Свободные ответы (перевод, говорение, длинные фразы — «fill») автоматически не судятся: дальше — кнопкой. */
  /* 16.12 (вечер, просьба преподавателя: «слишком быстро переключает — не успеваю объяснить, почему такой перевод или структура»):
     упражнения, где пункт — целое предложение (перевод, «составь вопрос/реплику», мессенджер, «собери предложение» — длинное поле .gap.l
     или линейка .ia-build), сами дальше НЕ идут: ни на следующую страницу, ни на следующее упражнение, ни после ответа голосом.
     Верный ответ так же вспыхивает и сыплет снежинки; дальше — «→» / «Готово» (или Enter вне поля). Пары и короткие пропуски — как раньше. */
  /* 16.12 (вечер, 2-я просьба преподавателя на уроке Starter: «снова автоматические переходы мешают — после правильного ответа»):
     автопереход после верного ответа ВЫКЛЮЧЕН ВЕЗДЕ — пары, короткие пропуски, выбор, страницы, конец упражнения, ответ голосом.
     Верный ответ так же вспыхивает, сыплет снежинки, у пар — зелёный ободок; дальше — только «→» / «Готово» (или Enter вне поля).
     Позже в тот же вечер («отмени автопереходы вообще везде»): и чтение вслух 📖 страницу само не листает (rdFollow, «дочитал страницу»).
     Вернуть прежнее поведение — AUTO = true (тогда снова действует noAuto для упражнений-предложений). */
  const AUTO = false;
  function noAuto(el) { return !AUTO || !!(el && el.nodeType === 1 && (el.matches(".gap.l,.ia-build") || el.querySelector(".gap.l,.ia-build"))) }
  const AU = { t: 0, T: 0, k: "" };
  ["pointerdown", "keydown", "input"].forEach(ev => document.addEventListener(ev, e => { const g = G[cur]; if (ON && g && e.target && g.el.contains(e.target)) AU.t = Date.now() }, true));
  const auField = el => !!(el && el.querySelector && (el.classList.contains("sd-pk") || el.querySelector(".gap.ia-w,.ia-slot,.ia-build,.sd-pk")));
  function auUnits(g, ch) { return (ch || []).map(u => ukU(u)).filter(el => el && el.nodeType === 1 && auField(el)) }
  function auSolved(g, els) { if (!els.length) return null; for (const el of els) if (fxItem(g, el) !== "ok") return false; return true }
  function auMatch(g, rows) {               // пары: все эти левые строки соединены верно по ключу
    const key = mKey(g), m = g.el.querySelector(".match"); if (!key || !m) return null;
    const cells = [...m.children].filter(x => !/^(svg)$/i.test(x.tagName) && !x.classList.contains("sd-gm-thr") && !x.classList.contains("lx-lines")), L = [];
    for (let i = 0; i + 2 < cells.length; i += 3) L.push(cells[i]);
    const R_ = [...m.querySelectorAll(".ia-mr.ia-c")], idx = rows == null ? L.map((_, i) => i).filter(i => txt(L[i]).trim()) : rows; if (!idx.length) return null;
    return idx.every(i => { const l = L[i]; if (!l || !l.classList.contains("ia-c")) return false; const c = l.style.getPropertyValue("--ia-bd"), r = R_.find(x => x.style.getPropertyValue("--ia-bd") === c); return !!r && mtLetter(r) === key[i] });
  }
  function auEval() {
    const g = G[cur]; if (!ON || !g || busy || g.kind === "memo" || g.oral || noAuto(g.el)) return;
    const mine = Date.now() - AU.t < 8000, isM = !!(g.ckK && g.ckK.kind === "match") || !!g.el.querySelector(".match .ia-ml");
    let all, page = null;
    if (isM) { all = auMatch(g, null) }
    else { let all0 = [...g.el.querySelectorAll(".it > p, .it > li")]; if (!all0.some(auField)) all0 = [...g.el.querySelectorAll("p, li")].filter(auField);      // Ралли и тексты с пропусками — вне .it
      const P = g.cks && g.cks.length ? g.cks : [all0];
      const per = P.map(ch => auSolved(g, auUnits(g, ch))); if (per.every(x => x === null)) return;
      all = per.every(x => x !== false);
      if (!g.fx && g.cks && g.cks.length > 1) page = per[g.ck] }
    g.auW = g.auW || {}; const kA = "all", kP = "p" + (g.ck || 0), wasA = g.auW[kA], wasP = g.auW[kP]; g.auW[kA] = all; if (page !== null) g.auW[kP] = page;
    const k0 = g.ck || 0, n0 = cur, ns0 = NS;
    if (all && wasA === false && !S.done[cur]) {          // всё упражнение решено верно → «Готово» само: ✓ и СЛЕДУЮЩЕЕ по порядку (не назад к пропущенным и не к памятке); после последнего — экран конца у обоих
      clearTimeout(AU.T); AU.T = setTimeout(() => { if (cur !== n0 || G[cur] !== g || busy || (!mine && NS !== ns0)) return; fwdMark(); auNext(g) }, mine ? 3200 : 4400); return }
    if (page && wasP === false && g.cks && k0 < g.cks.length - 1 && !isM) {      // страница из нескольких пунктов решена → следующая нерешённая
      const P = g.cks; let n = P.findIndex((ch, j) => j > k0 && auSolved(g, auUnits(g, ch)) !== true); if (n < 0) n = P.findIndex(ch => auSolved(g, auUnits(g, ch)) === false); if (n < 0 || n === k0) return;
      cheer(); clearTimeout(AU.T); AU.T = setTimeout(() => { if (cur !== n0 || G[cur] !== g || g.ck !== k0 || busy || (!mine && NS !== ns0)) return; if (n > k0) fwdMark(); ckGo(n) }, mine ? 2600 : 3800) }
  }
  function auNext(g) {
    if (!S.done[cur]) { S.done[cur] = 1; save(); gmPush(); stamp(g.el); burst(bar.querySelector(".sd-gm-ok")); upd() }
    let nx = -1; for (let k = cur + 1; k < N; k++) if (G[k].kind !== "memo" && !S.done[k]) { nx = k; break }
    setTimeout(() => { if (G[cur] !== g || busy) return; if (nx < 0) endScreen(); else go(nx, 1) }, 420);
  }
  let auQ = 0; const auKick = () => { clearTimeout(auQ); auQ = setTimeout(() => { try { auEval() } catch (e) { window.__gmErr = "auEval: " + String(e && e.stack || e).slice(0, 300) } }, 320) };
  new MutationObserver(ms => { if (!ON || !G[cur] || !ms.some(m => m.target.closest && G[cur].el.contains(m.target))) return; auKick() })
    .observe(page, { subtree: true, attributes: true, attributeFilter: ["class", "style"], childList: true, characterData: true });
  document.addEventListener("ia:change", auKick); document.addEventListener("input", auKick, true);
  function fxOut() {
    if (FX.bank) { if (FX.ph && FX.ph.parentNode) FX.ph.replaceWith(FX.bank); else FX.bank.remove();
      FX.bank.classList.remove("sd-fx-bk"); FX.bank.style.removeProperty("--fxs"); FX.bank.querySelectorAll(".ia-chip").forEach(c => { c.style.left = c.style.top = ""; c.style.removeProperty("--fr"); c.style.removeProperty("--fd") }) }
    if (FX.g) FX.g.el.querySelectorAll(".fx-ok:not(.ia-build),.fx-wr:not(.ia-build),.fx-win").forEach(x => x.classList.remove("fx-ok", "fx-wr", "fx-win"));      // цвет кирпичиков — свой (bkPaint)
    FX.bank = FX.ph = FX.g = null; FX.on = false; fxEl.remove(); document.documentElement.classList.remove("fx-sel", "fx-bk");
    if (!(RG.on && G[cur] && G[cur].fx)) document.documentElement.classList.remove("fx");
  }
  function fxLayout(g) {
    if (!RG.on || !g || !g.fx || !g.cks) return fxOut();
    const nb = g.el.querySelector(".box.ia-bank"); if (FX.g !== g || (nb && nb !== FX.bank)) fxOut();
    if (!FX.bank) { const b = g.el.querySelector(".box.ia-bank"); if (b) { FX.ph = document.createComment("fx-bank"); b.before(FX.ph); FX.bank = b; b.classList.add("sd-fx-bk"); fxEl.lastChild.appendChild(b) } }
    FX.g = g; FX.on = true; if (!fxEl.parentNode) document.body.appendChild(fxEl); document.documentElement.classList.add("fx");
    document.documentElement.classList.toggle("fx-bk", !!FX.bank);
    const P = g.cks, it = P[g.ck] && P[g.ck][0];
    if (FX.ck && FX.ck.g === g && FX.ck.k !== g.ck && P[FX.ck.k]) P[FX.ck.k][0]._seen = true;      // ушли с пункта — «просмотрен» (для вопросов без проверки)
    if (it && !(FX.ck && FX.ck.g === g && FX.ck.k === g.ck)) fxReveal(it);
    FX.ck = { g, k: g.ck };
    fxEval(g, false); fxChips(g);
    /* 25.12: пункт въезжает «колесом» 0,6 с, и слова рамки раскладывались по сдвинутой фразе (наезжали друг на друга, пока что-нибудь не вызовет новую раскладку) — раскладываем ещё раз, когда он встал */
    clearTimeout(FX.setT); FX.setT = setTimeout(() => { if (!FX.on || FX.g !== g || !RG.on || rgBusy) return; const s = fxSent(g); if (!s) return; fxBeads(g); fxChips(g); if (g.bkBad) ringLater(30, true) }, 720);
  }
  function fxSent(g) {
    const B = [...g.el.querySelectorAll(".gm-lens")].filter(b => b.offsetParent).map(b => b.getBoundingClientRect()).filter(r => r.height);
    return B.length ? { top: Math.min(...B.map(r => r.top)), bottom: Math.max(...B.map(r => r.bottom)) } : null;
  }
  function fxBeads(g) {
    const box = fxEl.firstChild, P = g.cks, s = fxSent(g); if (!P || !s) { box.innerHTML = ""; return }
    const { cx, R } = RG, n = P.length, y = s.top - (g.tight ? 24 : 40), rb = R * 1.15, step = Math.min(34, Math.min(RG.Rx, 480) / Math.max(1, n - 1));     // пологая дуга над пунктом
    if (box.children.length !== n) box.innerHTML = P.map((_, k) => `<button type="button" class="sd-fx-bd" data-k="${k}" aria-label="${esc(FXT.item)} ${k + 1}"><i></i></button>`).join("");
    [...box.children].forEach((b, k) => { const a = (k - (n - 1) / 2) * step / rb; b.style.left = (cx + Math.sin(a) * rb).toFixed(1) + "px"; b.style.top = (y + (1 - Math.cos(a)) * rb).toFixed(1) + "px";
      const st = P[k][0]._fxs !== undefined ? P[k][0]._fxs : fxItem(g, P[k][0]); b.className = "sd-fx-bd" + (k === g.ck ? " cur" : "") + (st ? " s-" + st : ""); b.title = `${k + 1} / ${n}` });
  }
  function fxChips(g) {                    // слова — на концентрических дугах под пунктом, от середины к краям; не заходят на кнопки ободка и друг на друга
    const bank = FX.bank, s = fxSent(g); if (!bank || !s) return; const chips = [...bank.querySelectorAll(".ia-chip:not(.ia-used)")]; FX.chipSig = chips.map(c => c.textContent).join("|"); if (!chips.length) return;      /* 14.12: использованные слова исчезают — места больше оставшимся */
    const { cx, cy, R } = RG, Rx = RG.Rx, kx = Math.min(Rx / R, 1.2);
    const obst = [...document.querySelectorAll(".sd-gm-bar>button,.sd-gm-rimb button,.sd-gm-nav .sd-gm-b,.smn-tabs,.smn-tab")].filter(o => o.getClientRects().length).map(o => o.getBoundingClientRect()).filter(o => o.width);
    const inE = (x, y) => ((x - cx) / (Rx - 16)) ** 2 + ((y - cy) / (R - 16)) ** 2 <= 1;
    let best = null;
    for (const fs of [1.3, 1.18, 1.06, .96, .86, .78]) {
      bank.style.setProperty("--fxs", fs); const sz = chips.map(c => [c.offsetWidth, c.offsetHeight]), h = Math.max(...sz.map(x => x[1])), gp = 14 * fs, pos = [], placed = [];
      const hit = (L, T, W, H) => obst.some(o => L < o.right + 8 && L + W > o.left - 8 && T < o.bottom + 6 && T + H > o.top - 6) || placed.some(o => L < o.right + 6 && L + W > o.left - 6 && T < o.bottom + 4 && T + H > o.top - 4);
      /* орбиты — пологие дуги-«улыбки» (края приподняты до 22 px, слова чуть повёрнуты по дуге). Каждое слово — в первое свободное место:
         ряд за рядом сверху вниз, в ряду — от середины к краям попеременно; ни на кнопки ободка, ни на соседей, ни за круг */
      const top0 = s.bottom + 16, yb = cy + R - 24, rows = [], rise = dx => 22 * (dx / Rx) ** 2;
      for (let y0 = top0 + h / 2 + 30; y0 + h / 2 <= yb; y0 += h + 12 * fs) rows.push(y0);
      const rowL = rows.map(() => [0, 0]);          // занятая ширина ряда слева / справа от середины — следующее слово ставим вплотную снаружи
      for (let k = 0; k < chips.length; k++) {
        const w = sz[k][0]; let done = false;
        for (let ri = 0; ri < rows.length && !done; ri++) {
          const [l, r] = rowL[ri], sides = l === 0 && r === 0 ? [0] : (l <= r ? [-1, 1] : [1, -1]);
          for (const sd of sides) {
            const dx = sd === 0 ? 0 : sd < 0 ? -(l + gp + w / 2) : r + gp + w / 2, y0 = rows[ri], y = y0 - rise(dx);
            const L = cx + dx - w / 2, T = y - h / 2;
            if (T < top0 || ![[L, T], [L + w, T], [L, T + h], [L + w, T + h]].every(p_ => inE(p_[0], p_[1])) || hit(L, T, w, h)) continue;
            pos.push([k, L, T, -Math.atan(44 * dx / (Rx * Rx)) * DEG * 1.4]); placed.push({ left: L, top: T, right: L + w, bottom: T + h });
            if (sd === 0) rowL[ri] = [w / 2, w / 2]; else if (sd < 0) rowL[ri][0] = -dx + w / 2; else rowL[ri][1] = dx + w / 2;
            done = true; break;
          }
        }
      }
      if (pos.length === chips.length) {     // свободное место снизу — опустить орбиты к середине свободной зоны (если всё ещё влезает)
        const lo = Math.max(...pos.map(p_ => p_[2] + h)), sh = (yb - lo) * .4;
        if (sh > 6 && pos.every(([k, L, T]) => { const w = sz[k][0], T2 = T + sh; return [[L, T2], [L + w, T2], [L, T2 + h], [L + w, T2 + h]].every(p_ => inE(p_[0], p_[1])) && !obst.some(o => L < o.right + 8 && L + w > o.left - 8 && T2 < o.bottom + 6 && T2 + h > o.top - 6) }))
          pos.forEach(p_ => p_[2] += sh);
      }
      best = { fs, pos }; if (pos.length === chips.length) break;
    }
    bank.style.setProperty("--fxs", best.fs); g.bkBad = best.pos.length < chips.length;
    const at = new Map(best.pos.map(x => [x[0], x])); let spare = 0;
    chips.forEach((c, k) => { const p_ = at.get(k);
      if (p_) { c.style.left = p_[1].toFixed(1) + "px"; c.style.top = p_[2].toFixed(1) + "px"; c.style.setProperty("--fr", p_[3].toFixed(2) + "deg") }
      else { c.style.left = (cx - 60 + (spare % 3 - 1) * 130) + "px"; c.style.top = (cy + R - 90 - Math.floor(spare / 3) * 40) + "px"; c.style.setProperty("--fr", "0deg"); spare++ }
      c.style.setProperty("--fd", (-(k * 0.73) % 4.8).toFixed(2) + "s") });
  }
  function fxMorph(g, gap, from, to) {     // слово в пропуске становится нужной формой: лишнее тает, новое окончание печатается
    // 22.12: неизменная часть слова — fx-stay, НЕ fx-k: fx-k — нитка сочетания из слоя страницы (tools/fx_layer.py), он дорисовывал в пропуске метку «1.2»
    const tok = gap._fx = {}, wait = Math.max(0, (gap._fly || 0) - Date.now()) + 170;
    const m = from.match(/^((?:der|die|das|den|dem|des|ein|eine|einen|einem|einer)\s+)?(.*)$/i), art = m[1] || "", core = m[2], lo = x => x.toLowerCase();
    let p = 0; while (p < core.length && p < to.length && lo(core[p]) === lo(to[p])) p++;
    const alive = () => gap._fx === tok && gap.isConnected && !!gap.querySelector(".fx-stay");
    const bail = () => { if (gap._fx !== tok) return; gap._fx = null; setTimeout(fixForms, 0) };
    const fin = () => { gap._fx = null; if (txt(gap) !== to) gap.textContent = to; gap.dispatchEvent(new Event("input", { bubbles: true })); fxJudge(g, gap, true) };
    setTimeout(() => { if (gap._fx !== tok || !gap.isConnected || txt(gap) !== from) return bail();
      gap.innerHTML = (art ? `<span class="fx-o">${esc(art)}</span>` : "") + `<span class="fx-stay">${esc(core.slice(0, p))}</span>` + (core.slice(p) ? `<span class="fx-o">${esc(core.slice(p))}</span>` : "");
      setTimeout(() => { if (!alive()) return bail(); gap.querySelectorAll(".fx-o").forEach(x => x.classList.add("go"));
        setTimeout(() => { if (!alive()) return bail(); gap.querySelectorAll(".fx-o").forEach(x => x.remove()); const k_ = gap.querySelector(".fx-stay"); if (k_.textContent !== to.slice(0, p)) k_.textContent = to.slice(0, p);
          const tail = [...to.slice(p)]; let k = 0;
          const step = () => { if (!alive()) return bail(); if (k >= tail.length) return fin(); const sp = document.createElement("span"); sp.className = "fx-n"; sp.textContent = tail[k++]; gap.appendChild(sp); setTimeout(step, 60) };
          step() }, 240) }, 300) }, wait);
  }
  /* 13.12: дружественный ввод — Enter в пропуске: почти верное (опечатка, пропущенная буква) становится верным, исправленные буквы проявляются;
     далеко от ответа — пропуск вздрагивает, слово остаётся (ответ целиком не раскрываем); курсор — в следующий пропуск */
  function levMark(a, b) {                   // расстояние правки a→b и какие буквы b новые (вставка/замена; регистр не в счёт для совпадения)
    const A = [...a], B = [...b], n = A.length, m = B.length, D_ = [...Array(n + 1)].map(() => new Array(m + 1).fill(0)), lo = x => x.toLowerCase();
    for (let i = 0; i <= n; i++) D_[i][0] = i; for (let j = 0; j <= m; j++) D_[0][j] = j;
    for (let i = 1; i <= n; i++) for (let j = 1; j <= m; j++) D_[i][j] = Math.min(D_[i - 1][j] + 1, D_[i][j - 1] + 1, D_[i - 1][j - 1] + (lo(A[i - 1]) === lo(B[j - 1]) ? 0 : 1));
    const mark = new Array(m).fill(false); let i = n, j = m;
    while (j > 0) { if (i > 0 && D_[i][j] === D_[i - 1][j - 1] + (lo(A[i - 1]) === lo(B[j - 1]) ? 0 : 1)) { if (A[i - 1] !== B[j - 1]) mark[j - 1] = true; i--; j-- }
      else if (D_[i][j] === D_[i][j - 1] + 1) { mark[j - 1] = true; j-- } else i-- }
    return { d: D_[n][m], mark };
  }
  function fxFix(g, gap, f, mark) {
    const tok = gap._fx = {}, fin = () => { if (gap._fx !== tok) return; gap._fx = null; gap.textContent = f; gap.dispatchEvent(new Event("input", { bubbles: true })); gap.classList.add("fx-ok"); fxJudge(g, gap, true) };
    if (RM) return fin();
    let i = 0; gap.innerHTML = f.split(" ").map(w => `<span class="fx-w">${[...w].map(ch => { const k = i++; return `<span class="fx-c${mark[k] ? " fx-fix" : ""}" style="--i:${k}">${esc(ch)}</span>` }).join("")}</span>${(i++, "")}`).join(" "); glint();
    setTimeout(fin, 1400);
  }
  document.addEventListener("keydown", e => {
    if (e.key === "Enter" && FX.wait && Date.now() - (FX.waitAt || 0) > 250 && !(e.target.closest && e.target.closest(".gap.ia-w,input,textarea,[contenteditable],button,a"))) { e.preventDefault(); FX.wait(); return }
    if (e.key !== "Enter" || e.shiftKey || e.isComposing || !ON) return; const gap = e.target.closest && e.target.closest(".gap.ia-w"), g = G[cur]; if (!gap || !g || !g.el.contains(gap)) return;
    e.preventDefault(); e.stopPropagation();
    const next = () => { const all = [...g.el.querySelectorAll(".gap.ia-w")].filter(x => x.getClientRects().length && !x.closest(".gm-ck-off")), n = all[all.indexOf(gap) + 1]; if (n) n.focus(); else gap.blur() };
    const t = txt(gap).trim(), f0 = keyForm(g, gap); gap._ent = true; gap._hold = false;
    if (!t || !f0 || /…|\.\.\./.test(f0)) return next();
    const f = f0.replace(/\s*\([^)]*\)\s*/g, " ").replace(/\s+/g, " ").trim(), K = keyAll(g, gap) || [];
    if (artBad(g, gap) && !longKey(K.map(sNorm))) { gap.classList.remove("fx-ok"); gap.classList.add("fx-wr"); fxPulse(gap, "fx-shake", 600); oops(g, null, gap); return }      // 22.12: слово верное, артикль нет
    if (t === f || K.includes(fNorm(t))) { gap.classList.add("fx-ok"); cheer(); rimeOk(g, null, gap); return next() }
    if (rawForm(g, gap)) { fxFix(g, gap, f, levMark(t, f).mark); return next() }       // слово рамки в словарной форме: Enter ставит нужную
    const r = levMark(t, f), lim = Math.max(1, Math.round([...f].length * .4));
    if (t.length >= 2 && r.d <= lim) { fxFix(g, gap, f, r.mark); return next() }
    const pf = partFull(g, gap, t); if (pf) { gap._typed = false; fxFix(g, gap, pf, levMark(t, pf).mark); return next() }       // 16.12: верный кусок → полный ответ
    gap.classList.remove("fx-ok"); fxPulse(gap, "fx-shake", 600); oops(g, null, gap);
  }, true);
  document.addEventListener("input", e => { const gap = e.target.closest && e.target.closest(".gap.ia-w"); if (gap && e.isTrusted) gap._typed = true;
    if (gap && !gap._fx && !(FX.on && FX.g && FX.g.el.contains(gap))) gap.classList.remove("fx-ok", "fx-wr") }, true);
  /* 16.12 полный ответ проявлялся и при выходе из пропуска; с 25.12 — только по Enter (выше) */
  function fxJudge(g, gap, anim) { if (FX.on && FX.g === g) fxEval(g, anim, gap) }
  /* 14.12 (вечер): слово использовано / освободилось — орбиты перекладываются (без «прыжков» при простом выборе слова) */
  let fxChT = 0; new MutationObserver(() => { if (!FX.on || !FX.bank || !FX.g) return; clearTimeout(fxChT); fxChT = setTimeout(() => {
    if (!FX.on || !FX.bank || !FX.g) return; const sig = [...FX.bank.querySelectorAll(".ia-chip:not(.ia-used)")].map(c => c.textContent).join("|"); if (sig !== FX.chipSig) fxChips(FX.g) }, 160) })
    .observe(fxEl, { subtree: true, attributes: true, attributeFilter: ["class"], childList: true });
  const fxPulse = (el, cls, ms) => { if (!el || RM) return; el.classList.remove(cls); void el.offsetWidth; el.classList.add(cls); setTimeout(() => el.classList.remove(cls), ms) };
  /* состояние всех пунктов: переходы → анимация (верно — вспышка и снежинки, неверно — вздрагивает); пункт с курсором ввода ждёт выхода из поля */
  function fxEval(g, anim, gapNow) {
    if (!FX.on || FX.g !== g || !g.cks) return; const P = g.cks, ae = document.activeElement;
    g.el.querySelectorAll(".gap.ia-w").forEach(x => { if (x._fx || x._fly > Date.now() - 900 || (x === ae && x !== gapNow)) return; const st = fxState(g, x); x.classList.toggle("fx-ok", st === "ok"); x.classList.toggle("fx-wr", st === "bad") });
    P.forEach((ch, k) => { const it = ch[0];
      if (ae && ae !== gapNow && it.contains(ae) && ae.matches(".gap.ia-w,input,textarea,[contenteditable]")) return;
      if (it.querySelector(".gap.ia-w") && [...it.querySelectorAll(".gap.ia-w")].some(x => x._fx)) return;
      /* 15.12: прежнее состояние — и по номеру пункта (g.fxSt): ответ собеседника приходит перестройкой упражнения (новые узлы), и без этого
         у второго экрана не было ни вспышки, ни перехода дальше */
      g.fxSt = g.fxSt || []; const st = fxItem(g, it), was = it._fxs !== undefined ? it._fxs : g.fxSt[k]; it._fxs = st; g.fxSt[k] = st; if (st === was) return;
      if (!anim || was === undefined) return;
      if (st === "bad") { const b = it.querySelector(".gap.ia-w.fx-wr,.ia-slot.ia-c,.ia-build") || it; fxPulse(b.matches(".gap.ia-w") ? b : it, "fx-shake", 600); oops(g, it, b.matches(".gap.ia-w") ? b : null); chipBack(g, it) }
      if (st !== "ok") return;
      fxPulse(it, "fx-win", 1300); fxSnow(it); cheer(); rimeOk(g, it);
      if (P.every(c_ => c_[0]._fxs === "ok")) return fxAurora(g);
      if (k !== g.ck) return;
      /* 14.12 (вечер): верный ответ остаётся на экране ~2,6 с (было ~1 с); Enter ещё раз — дальше сразу.
         15.12 (просьба преподавателя): дальше идут ОБА экрана, а не только тот, кто ответил (у ученика бывает лист без круга — тогда у преподавателя
         пункт так и стоял решённым). Кто ответил — через 2,6 с, второй экран — на 0,9 с позже (обычно его уже перевела синхронизация: тот же пункт, ничего не происходит) */
      const mine = Date.now() - FX.local < 8000;
      const k0 = g.ck, adv = () => { clearTimeout(FX.waitT); FX.wait = null; if (G[cur] !== g || g.ck !== k0 || !FX.on) return;
        const Q = g.cks || P, sx = (c_, j) => c_[0]._fxs !== undefined ? c_[0]._fxs : (g.fxSt || [])[j];
        let n = Q.findIndex((c_, j) => j > k0 && sx(c_, j) !== "ok"); if (n < 0) n = Q.findIndex((c_, j) => sx(c_, j) !== "ok"); if (n >= 0) { FX.local = Date.now(); ckGo(n) } };
      clearTimeout(FX.waitT); FX.wait = mine ? adv : null; FX.waitAt = Date.now(); if (!noAuto(it)) FX.waitT = setTimeout(adv, mine ? 2600 : 3500);
    });
    fxBeads(g);
  }
  /* 18.12 (просьба преподавателя, de10_U7 1.5): неверное слово из рамки не «съедается» — через 1,4 с само возвращается в рамку (пропуск пустеет).
     Возвращает тот экран, где ответили (у второго придёт синхронизацией); слово, которое вписали руками, не трогаем. */
  function chipBack(g, it) {
    if (Date.now() - FX.local > 8000) return;
    it.querySelectorAll(".gap.ia-w").forEach(gp => { const w = txt(gp).trim(); if (!w || fxState(g, gp) !== "bad") return;
      setTimeout(() => { if (!gp.isConnected || txt(gp).trim() !== w || fxState(g, gp) !== "bad" || document.activeElement === gp) return;
        const bank = fxBankOf(g) || g.el.querySelector(".ia-bank"); if (!bank) return;
        if (!gp.classList.contains("ia-c")) return; const bg = gp.style.getPropertyValue("--ia-bg");      // пропуск, куда положили слово рамки (свой цвет пары)
        const c = [...bank.querySelectorAll(".ia-chip.ia-used")].find(x => txt(x).trim() === w && x.style.getPropertyValue("--ia-bg") === bg); if (!c) return;
        FX.local = Date.now(); c.click(); gp.classList.remove("fx-wr") }, 1400) });
  }
  function fxSnow(it) {                     // горсть снежинок из пункта
    if (RM) return; const r = it.getBoundingClientRect(), b = document.createElement("div"); b.className = "sd-fx-snow"; b.setAttribute("aria-hidden", "true");
    b.style.cssText = `left:${r.left + r.width / 2}px;top:${r.top + r.height / 2}px`;
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2 + Math.random() * .4, d = 60 + Math.random() * Math.min(160, r.width / 2), s_ = document.createElement("i"); s_.textContent = "❄";
      s_.style.cssText = `--dx:${(Math.cos(a) * d).toFixed(0)}px;--dy:${(Math.sin(a) * d * .55).toFixed(0)}px;--s:${(.6 + Math.random() * .7).toFixed(2)};animation-delay:${(Math.random() * .12).toFixed(2)}s`; b.appendChild(s_) }
    document.body.appendChild(b); setTimeout(() => b.remove(), 1500);
  }
  function fxReveal(it) {                   // переписка: реплики появляются по очереди, у собеседника — «печатает…»
    if (RM || it._rev) return; const M = [...it.querySelectorAll(":scope>.sd-gm-msg,:scope>.sd-gm-kw")]; if (M.length < 2) return; it._rev = 1;
    M.forEach((m, i) => { m.style.setProperty("--fxi", i); m.classList.add("fx-rv") }); setTimeout(() => M.forEach(m => m.classList.remove("fx-rv")), M.length * 750 + 900);
  }
  let fxMoT = 0; new MutationObserver(ms => { if (!FX.on || !FX.g) return; const el = FX.g.el;
    if (!ms.some(m => el.contains(m.target) && !(m.type === "attributes" && m.target.classList && /fx-|gm-ck/.test(m.target.className) && !/sd-pk|ia-c|ia-used/.test(m.target.className)))) return;
    clearTimeout(fxMoT); fxMoT = setTimeout(() => fxEval(FX.g, true), 140) }).observe(page, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ["class", "value"] });
  document.addEventListener("input", e => { if (FX.on && FX.g && e.target.matches && e.target.matches("input,textarea") && FX.g.el.contains(e.target)) { clearTimeout(fxMoT); fxMoT = setTimeout(() => fxEval(FX.g, true), 400) } }, true);
  function fxAurora(g) {
    if (RM || FX.aur[g.num]) return; FX.aur[g.num] = 1; const a = document.createElement("div"); a.className = "sd-fx-aur"; a.setAttribute("aria-hidden", "true");
    a.style.cssText = `left:${RG.cx - RG.Rx}px;top:${RG.cy - RG.R}px;width:${2 * RG.Rx}px;height:${2 * RG.R}px`; a.innerHTML = "<i></i>"; document.body.appendChild(a); setTimeout(() => a.remove(), 3200);
    const ok = bar.querySelector(".sd-gm-ok"); if (ok) { ok.classList.add("fx-call"); setTimeout(() => ok.classList.remove("fx-call"), 3200) }
  }
  fxEl.addEventListener("click", e => { const b = e.target.closest(".sd-fx-bd"); if (b) { FX.local = Date.now(); ckGo(+b.dataset.k) } });
  ["pointerdown", "keydown"].forEach(ev => document.addEventListener(ev, e => { if (FX.on && (fxEl.contains(e.target) || (FX.g && FX.g.el.contains(e.target)))) FX.local = Date.now() }, true));
  document.addEventListener("click", e => {            // слово летит по дуге из орбиты в пропуск
    if (!FX.on) return; setTimeout(() => document.documentElement.classList.toggle("fx-sel", !!fxEl.querySelector(".ia-chip.ia-sel")), 0);
    const gap = e.target.closest && e.target.closest(".gap.ia-w"); if (!gap || !FX.g || !FX.g.el.contains(gap)) return;
    const c = fxEl.querySelector(".ia-chip.ia-sel"); if (!c || RM) return;
    const r = c.getBoundingClientRect(), t = c.textContent, cs = getComputedStyle(c); gap._fly = Date.now() + 470; gap.classList.add("fx-hold");
    requestAnimationFrame(() => { const to = gap.getBoundingClientRect(), f = document.createElement("div"); f.className = "sd-fx-fly"; f.textContent = t;
      f.style.cssText = `left:${r.left}px;top:${r.top}px;font-size:${cs.fontSize};background:${cs.backgroundColor};border-color:${cs.borderTopColor}`; document.body.appendChild(f);
      const dx = to.left + to.width / 2 - (r.left + r.width / 2), dy = to.top + to.height / 2 - (r.top + r.height / 2);
      const an = f.animate([{ transform: "translate(0,0) scale(1)" }, { transform: `translate(${dx * .5}px,${dy * .5 - 80}px) scale(1.14) rotate(-4deg)`, offset: .5 }, { transform: `translate(${dx}px,${dy}px) scale(.92)`, opacity: .8 }], { duration: 460, easing: "cubic-bezier(.45,.05,.3,1)" });
      const end = () => { f.remove(); gap.classList.remove("fx-hold"); gap.classList.add("fx-land"); setTimeout(() => gap.classList.remove("fx-land"), 520) }; an.onfinish = end; an.oncancel = end });
  }, true);
  document.addEventListener("focusout", e => { const gap = e.target.closest && e.target.closest(".gap.ia-w"); if (FX.on && gap && FX.g && FX.g.el.contains(gap)) setTimeout(() => { if (!FX.g) return; fixForms(); if (!gap._fx && !(gap._fly > Date.now() - 600)) fxJudge(FX.g, gap, true) }, 60) });
  document.addEventListener("focusout", e => { if (FX.on && FX.g && e.target.matches && e.target.matches("input,textarea") && FX.g.el.contains(e.target)) setTimeout(() => FX.g && fxEval(FX.g, true), 60) });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !popEl.hidden && !popEl._keep) popHide() });
  document.addEventListener("pointerdown", e => { const g = G[cur]; if (!RG.on || !g || !g.el.contains(e.target)) return; const it = e.target.closest("p,li,.gm-mL,.sd-gm-fc"); if (it && g.el.contains(it)) lastIt = it }, true);
  document.addEventListener("focusin", e => { const g = G[cur]; if (!RG.on || !g || !g.el.contains(e.target)) return; const it = e.target.closest("p,li,.gm-mL"); if (it) lastIt = it }, true);
  function micGo(rb) {                     // 🎤 на ободке — пункт, с которым ученик работал последним (если он виден), иначе первый видимый без ответа
    const g = G[cur]; if (!g) return; const vis = b => !b.closest(".gm-ck-off") && b.closest(".gm-show");
    const all = [...g.el.querySelectorAll(".sd-va-b,.sd-gm-dmic")].filter(vis); if (!all.length) return;
    const near = lastIt && vis(lastIt) ? all.find(b => lastIt.contains(b) || b.closest("p,li") === lastIt) : null;
    const free = all.find(b => { const h = b.closest("p,li,div"); return h && !h.querySelector(".sd-va-r,.sd-va-s") });
    const b = near || free || all[0]; b.click(); rb.classList.add("on"); clearTimeout(rb._t); rb._t = setTimeout(() => rb.classList.remove("on"), 9000);
  }
  /* ---------- 💡 ключевые слова урока и новые слова упражнения (15.12) ---------- */
  const LESSON = /\/lessons\/[^/]+\/part\d+\.html$/.test(location.pathname);
  const LW_SKIP = "h2,.task,.hint,.n,.emo,.stars,.num,.lvl,script,style,.gap,textarea,input,select,.lk-stks,.lk-stkrow,.sd-va-b,.sd-va-r,.sd-va-s,.sd-va-x,.sd-gm-said,.ia-slot,.smn-layer,.lx-go,.lx-why,.lx-sc,.goal,.subt,.note,.sd-gm-head,.sd-gm-dh";
  const LW_STOP = {
    en: new Set(("a an the and or but so if then than as of to in on at by for with from up down out off into onto about over under after before again also too very not no yes " +
      "i you he she it we they me him her us them my your his its our their mine yours ours theirs this that these those there here what where when who whom whose which how why " +
      "is are am was were be been being do does did done have has had will would shall should can could may might must let lets ok okay oh hi hello bye please thanks yes " +
      "one two three four five six seven eight nine ten s t d ll re ve m").split(" ")),
    de: new Set(("der die das den dem des ein eine einen einem einer eines kein keine keinen keinem keiner und oder aber denn sondern doch ich du er sie es wir ihr mich dich sich uns euch " +
      "mir dir ihm ihn ihnen mein meine meinen meinem meiner dein deine deinen deinem deiner sein seine seinen seinem seiner ihre ihren ihrem ihrer unser unsere unseren unserem euer eure " +
      "ist sind bin bist seid war waren warst hat habe hast haben habt hatte wird werden wirst wurde nicht nein ja zu im in an am auf aus bei mit nach von vom zum zur für um über unter vor " +
      "hinter neben zwischen ins ans auch noch schon so wie was wer wen wem wo wann warum woher wohin dass wenn als ob da dort hier man nur sehr dann jetzt bitte danke hallo " +
      "bis ab seit durch gegen ohne bei mal viel viele mehr alle alles etwas nichts").split(" ")) };
  const LW_NUM = { en: /^(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|\w+teen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand)$/,
    de: /^(null|eins|zwei|drei|vier|fünf|fuenf|sechs|sieben|acht|neun|zehn|elf|zwölf|zwoelf|[a-zäöüß]+zehn|[a-zäöüß]*zig|[a-zäöüß]*ßig|[a-zäöüß]*hundert[a-zäöüß]*|[a-zäöüß]*tausend[a-zäöüß]*)$/ };
  /* слова текста (изучаемый язык): [{w, sent}] — без заданий на родном языке, номеров, ответов в пропусках */
  function lwToks(roots) {
    const out = [];
    roots.filter(Boolean).forEach(root => { const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: t => !/[A-Za-zÄÖÜäöüß]{2}/.test(t.data) || (t.parentElement && t.parentElement.closest(LW_SKIP)) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
      let t; while ((t = tw.nextNode())) { const host = t.parentElement && t.parentElement.closest("p,li,td,th,.ia-build,.ia-parts,.ia-bank,div"), sent = host ? txt(host).slice(0, 220) : t.data;
        (t.data.match(/[A-Za-zÄÖÜäöüß]+(?:['’][A-Za-z]+)?/g) || []).forEach(w => out.push({ w, sent })) } });
    return out;
  }
  const lwLow = (w, tl) => { let k = String(w).toLowerCase().replace(/’/g, "'"); if (tl === "en") { if (/n't$/.test(k)) return ""; k = k.replace(/'(s|re|ve|ll|d|m)$/, "") } return k };
  const lwStem = (k, tl) => tl === "en" ? k.replace(/(ies)$/, "y").replace(/(sses|ches|shes|xes)$/, m_ => m_.slice(0, -2)).replace(/(ing|ed|s)$/, "").replace(/(.)\1$/, "$1").replace(/e$/, "")
    : k.replace(/ß/g, "ss").replace(/(ungen|ung|en|em|er|es|st|te|ten|e|n|s|t)$/, "");
  var LWP = null;
  function lwPrevParts() {             // текст предыдущих частей урока (part1 … part(N−1)) — один раз
    if (LWP) return LWP; const m = location.pathname.match(/part(\d+)\.html$/), n = m ? +m[1] : 0, U = [];
    for (let k = 1; k < n; k++) U.push(location.pathname.replace(/part\d+\.html$/, "part" + k + ".html"));
    return LWP = Promise.all(U.map(u => fetch(u).then(r => r.ok ? r.text() : "").catch(() => ""))).then(H => H.map(h => { if (!h) return [];
      const d = new DOMParser().parseFromString(h, "text/html"), pg = d.querySelector(".page"); if (!pg) return []; pg.querySelectorAll(LW_SKIP + ",.chap,.sec,.foot,.lnav").forEach(x => x.remove());
      return (pg.textContent.match(/[A-Za-zÄÖÜäöüß]+(?:['’][A-Za-z]+)?/g) || []) }).flat());
  }
  /* новые слова упражнения: слова, которых не было ни в предыдущих частях, ни в предыдущих упражнениях этой части (с учётом форм: начальная форма — словарь
     Sprich-Kern, siteSX.trLook), кроме служебных, имён и ключевых слов (они — в списке сверху). Перевод — из ключей урока (второй ярус), иначе словарь сайта */
  function lwNew(g, I, tl) {
    const K = tl + "|" + cur; if (g.nwP && g.nwK === K) return g.nwP; g.nwK = K;
    return g.nwP = (async () => {
      const prevW = (await lwPrevParts()).concat(G.slice(0, g.i).flatMap(x => lwToks([x.el]).map(o => o.w)));
      const P = new Set(), PS = new Set(); prevW.forEach(w => { const k = lwLow(w, tl); if (k) { P.add(k); PS.add(lwStem(k, tl)) } });
      const seen = k => P.has(k) || PS.has(lwStem(k, tl));
      const toks = lwToks([g.el, fxBankOf(g), bankEl && g.el.contains(bankPh) ? bankEl : null]), out = [], have = new Set(), L = lang(), ST = LW_STOP[tl] || LW_STOP.de;
      const keyOf = t => (I.list || []).find(x => { try { return window.siteLkHit(t.w, x, t.sent) } catch (e) { return false } });
      for (const t of toks) {
        if (out.length >= 12) break; const k = lwLow(t.w, tl); if (!k || k.length < 3 || ST.has(k) || (LW_NUM[tl] || LW_NUM.de).test(k) || have.has(k) || seen(k) || /^[A-ZÄÖÜ]{2,}$/.test(t.w)) continue; have.add(k);
        const kx = keyOf(t); if (kx && kx.k !== "s") continue;
        let lem = "", tr = "";
        if (kx) { lem = window.siteLkShow(kx.w); tr = (kx.trs && kx.trs[L]) || kx.tr }
        else { const r = window.siteSX && window.siteSX.trLook ? await window.siteSX.trLook(t.w, tl, t.sent).catch(() => null) : null;
          if (!r || r.name || !r.tr) continue; lem = r.lem && !/[+/]/.test(r.lem) ? r.lem : t.w; const lk = lwLow(lem, tl);
          if (lk && (ST.has(lk) || seen(lk))) continue; tr = String(r.tr[L] || r.tr.ru || "").split(";")[0].replace(/\([^)]*\)/g, "").split(",")[0].trim(); /* главный смысл — словарь ставит его первым */ if (tr.length > 46) tr = tr.slice(0, 44) + "…" }
        if (!tr) continue; const lk = lem.toLowerCase(); if (out.some(o => o.lem.toLowerCase() === lk)) continue;
        out.push({ w: t.w, lem, tr });
      }
      return out;
    })();
  }
  async function lwFill(g, box, rb, pic) {
    if (!box) return; jr({ ev: "lamp", ex: g.num }); const I = window.siteLkInfo ? await window.siteLkInfo().catch(() => null) : null; if (!box.isConnected) return;
    const tl = (I && I.tl) || khTL(), L = lang(), keys = I && I.src === "lesson" ? I.list.filter(x => x.k !== "s") : [];
    const toks = lwToks([g.el, fxBankOf(g)]), inEx = x => toks.some(t => { try { return window.siteLkHit(t.w, x, t.sent) } catch (e) { return false } });
    const kh = keys.length ? `<b class="sd-gm-lwh">🔑 ${esc(RTX.kw)}</b><div class="sd-gm-lwk">${keys.map(x => [x, inEx(x)]).sort((a, b) => b[1] - a[1])
      .map(([x, on]) => `<button type="button" class="${on ? "on" : ""}" data-w="${esc(window.siteLkShow(x.w))}"><b lang="${tl}">${esc(window.siteLkShow(x.w))}</b> <span>${esc(String((x.trs && x.trs[L]) || x.tr || "").split(";")[0])}</span></button>`).join("")}</div>` : "";
    box.innerHTML = kh + `<b class="sd-gm-lwh">🆕 ${esc(RTX.nw)} <small>🧠 Sprich-Kern</small></b><div class="sd-gm-lwn"><i>${esc(RTX.nwLd)}</i></div>`;
    const re = () => { if (pic) picPlace(g, rb); else if (popEl._b === rb) popPlace(rb) }; re();
    box.onclick = e => { const b = e.target.closest("[data-w]"); if (b && window.siteSX && window.siteSX.playW) try { window.siteSX.playW(b.dataset.w, tl) } catch (x) { } };
    const N_ = I ? await lwNew(g, I, tl).catch(() => []) : []; if (!box.isConnected) return;
    box.querySelector(".sd-gm-lwn").innerHTML = N_.length ? N_.map(o => `<button type="button" data-w="${esc(o.lem)}"><b lang="${tl}">${esc(o.lem)}</b> <span>${esc(o.tr)}</span></button>`).join("") : `<i>${esc(RTX.nwNo)}</i>`;
    re();
  }
  /* 📖 есть, где есть что читать и проверять: текст, пропуски, выбор [A / B] или пункты с ключом (кирпичики, перевод, ответы с образцом); нет — у пар, правил и открытого говорения */
  function rdCan(g) {
    if (window.SD_NOSR) return false;                // 25.12: 📖 и ответы голосом — нет ни на уроке, ни в ДЗ (site.js, MICL)
    if (g.kind !== "ex" || (g.ckK && g.ckK.kind === "match") || g.el.querySelector(".match, img.collage")) return false;
    return true;                                     // текст, пропуски, выбор, пункты с ключом — проверка; говорение — наводящие слова (15.12)
  }
  /* ▭ стандартный вид (24.12): те же инструменты упражнения, что на ободке, — списком в правой колонке; номера упражнений — в левой. Рисует std.js (window.sdStdUI) */
  let stdT = 0;
  function stdTick() { clearTimeout(stdT); stdT = setTimeout(() => { if (window.sdStdUpd) window.sdStdUpd(); if (!STDON()) { if (window.sdStdUI) window.sdStdUI.off(); return }
    if (window.sdStdUI) { window.sdStdUI.draw(); upd(); rimSync() } else if (!stdTick.ld) { stdTick.ld = 1; const sc = document.createElement("script"); sc.src = PBASE + "std.js?v=2"; sc.onload = () => stdTick(); document.head.appendChild(sc) } }, 30) }
  function rimSync() {
    const STD = STDON(); if (!RG.on && !(STD && window.sdStdUI)) return; const g = G[cur]; if (!g) return; if (!STD && !rimB.parentNode) document.body.appendChild(rimB);
    const h = g.el.querySelector("h2,h3"), tp = ringEl.querySelector(".sd-gm-rtx textPath"); if (tp) tp.textContent = secShort(g);
    const hb = h ? [...h.querySelectorAll("button")].filter(b => !b.hidden) : [];
    if (rimFor !== h) { if (rimObs) rimObs.disconnect(); rimFor = h; if (h && window.MutationObserver) { rimObs = new MutationObserver(() => { clearTimeout(rimObs._t); rimObs._t = setTimeout(rimSync, 40) }); rimObs.observe(h, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ["class", "title", "disabled", "hidden"] }) } }
    const task = g.el.querySelector(".task:not(.sd-gm-msg)"), hints = (() => { const L = [...g.el.querySelectorAll(".box,.side:not(:empty),.lk-stks")].filter(x => txt(x).trim() && !(HWT && x.matches(".box.bank"))), seen = new Set();   // без повторов: вложенные и одинаковые — один раз
      return L.filter(x => !L.some(y => y !== x && y.contains(x))).filter(x => { const k = txt(x).replace(/\s+/g, " ").trim(); if (seen.has(k)) return false; seen.add(k); return true }) })(), fall = g.el.querySelector(".sd-gm-fall");
    const tools = [];
    const ttl = () => { if (!h) return ""; const k = h.cloneNode(true); k.querySelectorAll("button,.stars,.num,.gm-rim-x").forEach(x => x.remove());
      k.querySelectorAll("span:not([class])").forEach(x => { if (!/\p{L}/u.test(x.textContent)) x.remove() }); return txt(k).replace(/^[^\p{L}]+/u, "").trim() };
    const notes = [...g.el.querySelectorAll(".goal,.subt,.note,.tip,.intro,.meta,.lead,.sd-gm-dh,.sd-gm-fbar>span")].filter(x => txt(x).trim());       // пояснения внутри упражнения — тоже под ℹ️, не в круге
    if (!STD && (h || task || notes.length)) tools.push({ ico: "ℹ️", t: RTX.task, fn: rb => popShow(rb, `<b class="sd-gm-pt">${esc(ttl())}</b>${task ? `<p>${esc(txt(task))}</p>` : ""}` + notes.map(x => `<div class="sd-gm-ph">${x.innerHTML}</div>`).join("")) });
    if (INFO.length) tools.push({ ico: "🎯", t: RTX.goal, fn: rb => popShow(rb, INFO.map(x => `<div class="sd-gm-ph">${x.innerHTML}</div>`).join("")) });
    const bkR = !!(g.bkt && RG.on), bank = STD || bkR ? null : g.el.querySelector(".box.ia-bank");      // в стандартном виде рамка слов, условие и картинка — на листе
    const H2 = STD ? [] : (LESSON ? hints.filter(x => !x.matches(".lk-stks,.lk-stkrow")) : hints).map(x => { if (bkR ? !x.querySelector(".ia-bank") && !x.matches(".ia-bank") : !bank || !x.contains(bank)) return x.innerHTML; if (x.matches(".ia-bank")) return ""; const k = x.cloneNode(true); k.querySelectorAll(".box.ia-bank").forEach(b => b.remove()); return k.innerHTML }).filter(h_ => h_.replace(/<[^>]*>/g, "").trim());
    const pX = g.el.classList.contains("gm-picx") && RG.on, pics = pX || STD ? [] : g.els.flatMap(e => e.matches(".pic") ? [e] : [...e.querySelectorAll(".pic")]).filter(x => x.querySelector("img,svg"));
    let qH = "";      // 18.12: картинка — в круге, наводящие вопросы — под 💡 (первыми)
    if (pX) { const q = g.el.querySelector(".it"); if (q && txt(q).trim()) { const k = q.cloneNode(true);
      k.querySelectorAll(".ia-pick").forEach((pk, i) => { const s = document.createElement("span"); s.className = "sd-gm-pqs"; s.innerHTML = [...pk.querySelectorAll(".ia-opt")].map((o, j) => `<span class="sd-gm-pqo" role="button" tabindex="0" data-i="${i}" data-j="${j}">${esc(txt(o))}</span>`).join(""); pk.replaceWith(s) });   // 22.12: выбор «[A / B]» — рабочие кнопки и под 💡 (было «[ / ]»: кнопки вырезались)
      k.querySelectorAll("button,.sd-va-b,.sd-va-r,.sd-va-s,.sd-va-x,.sd-gm-dmic").forEach(x => x.remove()); qH = `<div class="sd-gm-ph sd-gm-picq">${k.innerHTML}</div>` } }     // картинка и внутри упражнения, и отдельным блоком перед ним     // картинка к заданию (описание картинки) — под 💡
    /* 15.12 (просьба преподавателя): под 💡 сверху — ключевые слова урока (Словарь коллажа, со своим переводом из ключей; слова этого упражнения выделены),
       ниже — новые слова этого упражнения, которых раньше в уроке не было (Sprich-Kern, lwNew); дальше — как было: картинка, рамка слов, подсказки упражнения.
       Стикеры (.lk-stks) — те же ключевые слова, второй раз не показываем. В уроке 💡 есть всегда. */
    if ((hints.length && !STD) || bank || pics.length || LESSON || qH) tools.push({ ico: "💡", t: RTX.hints, fn: rb => { popShow(rb, qH + (LESSON ? `<div class="sd-gm-lw"></div>` : "") + (pics.length ? `<div class="sd-gm-picslot"></div>` : "") + (bank ? `<div class="sd-gm-bankslot"></div>` : "") + H2.map(h_ => `<div class="sd-gm-ph">${h_}</div>`).join(""), pics.length ? 640 : 420);
      if (popEl.hidden) return; popEl._keep = true; picPick(g); if (LESSON) lwFill(g, popEl.querySelector(".sd-gm-lw"), rb, pics.length); const ps = popEl.querySelector(".sd-gm-picslot"); if (ps) pics.forEach(x => { const k = x.cloneNode(true); k.removeAttribute("style"); k.className = "sd-gm-pic"; ps.appendChild(k) });
      if (bank) bankIn(bank); if (pics.length) { picPlace(g, rb); popEl.querySelectorAll(".sd-gm-pic img").forEach(im => { if (!im.complete) im.onload = () => picPlace(g, rb) }) } } });
    /* 19.12 (просьба преподавателя): 🎤 «записать голос» и ☐ «пройдено» на ободке убраны */
    if (jrOn() && g.kind !== "memo") tools.push({ ico: "👍", t: JRT().rate, on: !!(JR && JR.rated.has(location.pathname + "|" + g.num)), fn: rb => jrRate(g, rb) });      // 16.12: оценка упражнения преподавателем — в «чёрный ящик»
    if (rdCan(g)) { const on = (RD.on && RD.g === g) || !!(RD.peer && RD.peer.on && RD.peer.n === g.num);
      tools.push({ ico: "📖", t: on ? RDT.stop : RDT.btn, on, fn: () => rdToggle(g) }) }      // 15.12: чтение вслух под присмотром Sprich-Kern
    const scb = [...page.querySelectorAll(":scope>.sc-bar")].find(b => b.dataset.ex === g.num), scc = scb && scb.querySelector(".sc-chk");
    if (scc) tools.push({ ico: "✔️", t: RTX.chk, fn: rb => {       // самопроверка ЕПД: результат и ключ — во всплывашке (второе нажатие закрывает)
      if (!popEl.hidden && (popEl._b === rb || popEl._key === (rb.title || "") + "|" + rb.textContent)) return popHide();
      if (!scc.disabled) scc.click(); const res = scb.querySelector(".sc-res"), key = scb.querySelector(".sc-key");
      popShow(rb, scc.disabled ? `<div class="sd-gm-ph">${esc(scc.textContent)}</div>` : (res && txt(res).trim() ? `<div class="sd-gm-ph"><b>${esc(txt(res))}</b></div>` : "") + (key ? `<div class="sd-gm-ph">${key.innerHTML}</div>` : ""), key ? 480 : 0) } });
    if (RG.on && fxCan(g, g.ckK)) tools.push({ ico: g.fx ? "☰" : "◎", t: g.fx ? FXT.list : FXT.stage, fn: () => { LSs("sd_fx", g.fx ? "0" : "1"); fxOut(); ckReset(g); g.pi = null; g.piMin = 0; ringFit(true); gmPush(true) } });
    if (fall) tools.push({ ico: "🔄", t: RTX.flip, fn: () => fall.click() });
    hb.filter(b => !b.classList.contains("mk-b") && !/^\s*🎤/.test(b.textContent || "")).forEach(b => tools.push({ ico: RIM_ICO(b), t: (b.title || b.textContent || "").trim(), on: b.classList.contains("on"), dis: b.disabled, fn: () => b.click() }));
    if (window.SdLay && IN_MEET && meetRole() === "t") tools.push(window.SdLay.tool(popShow));      // 25.12: 📐 раскладка у ученика (lay.js)
    if (window.SdPace) tools.push(window.SdPace.tool(popShow));      // 25.12: ⏱ подсказка времени — только у преподавателя в видеоуроке (pace.js)
    if (STD) return window.sdStdUI.tools(tools);
    rimB.innerHTML = ""; tools.forEach((o, i) => { const x = document.createElement("button"); x.type = "button"; x.className = "sd-gm-rb" + (o.on ? " on" : ""); x.textContent = o.ico; x.title = o.t; x.setAttribute("aria-label", o.t); x.disabled = !!o.dis; if ("lay" in o) x.dataset.lay = o.lay; if ("pace" in o) { x.dataset.pace = o.pace; x.dataset.pv = o.pv }
      const n1 = Math.max(1, tools.length - 1), p1 = 43 * DEG / ((RG.Rx || RG.R) + BAND / 2), a0 = Math.max(vidA() + 5, Math.min(34, Math.max(18, 82 - n1 * p1))), st = Math.max(5, Math.min(Math.max(6.6, p1), (82 - a0) / n1)), [px, py] = onRim(a0 + i * st);      /* 19.12: кнопки 40 px не налезают — тесно, начинаем выше (не выше 18° и окон видео) */ /* до «Доски» (90°) не доходим */ x.style.left = px + "px"; x.style.top = py + "px"; x.onclick = e => { e.stopPropagation(); o.fn(x) }; rimB.appendChild(x) });
  }
  /* ---------- пейзаж в видеоуроке: ёлочный лес, замёрзшая река; изредка — недолгий снег (раз в ~минуту, 12 с, ~26 снежинок, только transform) ---------- */
  const SCENE = !/[?&]scene=0\b/.test(location.search);        // 13.12: зимний пейзаж — везде (единый вид сайта), не только в видеоуроке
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
    try { document.documentElement.style.setProperty("--gm-scene", `url("data:image/svg+xml;charset=utf-8,${encodeURIComponent((window.sdSceneSvg || sceneSvg)())}")`) } catch (e) { return }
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
  /* 15.12: вид упражнения — от него зависит, какие ободки и куда поворачиваются (ring.js SDR.turn) */
  const exKind = g => !g || !g.el ? "def" : g.fx ? "scene" : g.el.querySelector(".sd-gm-fg") ? "cards" : g.el.querySelector(".match") ? "match" :
    g.el.querySelector(".ia-seg,.ia-pick,.sd-pk,.ia-slot") ? "pick" : g.el.querySelector(".gap") ? "gap" : g.el.querySelector(".reading") ? "text" : "def";
  function spin(deg, ev, g) {
    if (window.SDR && window.SDR.turn) window.SDR.turn(ev || (deg < 0 ? "pageb" : "page"), exKind(g || G[cur]));        // 15.12: ободки поворачиваются и остаются на месте
    else { rot += deg; ringEl.style.setProperty("--bzo", (rot * 4) + "px") }
    if (!RM && window.SDR && window.SDR.lens) window.SDR.lens(deg < -1 ? -1 : null) }      // 14.12: + «объектив» (ободки в разные стороны)      // вперёд — по часовой (контур эллипса идёт против часовой)
  /* 13.12: «колесо» отмечает верный ответ / переход: ободок поворачивается по часовой, по нему пробегает блик, снег на миг идёт гуще и быстрее */
  let cheerT = 0;
  function cheer() {
    if (!RG.on || RM || Date.now() - cheerT < 450) return; cheerT = Date.now(); spin(9, "ok"); glint(); snowRush(); khHint(2, []);
  }
  /* ---------- 15.12: Sprich-Kern подсказывает таблички на среднем ободке (kernhint.js → tips.js) ----------
     упражнение на экране — таблички его тем слегка подсвечены; ошибка — ободки дёргаются назад, таблички, которые могут подсказать, зажигаются;
     таблички под ошибку нет — kernhint.js сам отправляет запрос с примером (tools/tips_gaps.py) */
  var KHp = null, khCur = null, khAt = 0, khLast = "";          // var / function — render() может позвать khEx раньше, чем выполнится этот блок
  function khGet() { return KHp || (KHp = new Promise(res => { if (window.sdKernHint) return res(window.sdKernHint); const sc = document.createElement("script"); sc.src = PBASE + "kernhint.js?v=3";
    sc.onload = () => res(window.sdKernHint || null); sc.onerror = () => res(null); document.head.appendChild(sc) })) }
  function khTL() { try { return window.siteLX && window.siteLX.ready() ? window.siteLX.tl() : (window.sdTipsTL && window.sdTipsTL()) || "de" } catch (e) { return "de" } }
  function khLes() { return location.pathname.split("/").filter(Boolean).slice(-2).join("/") }
  function khHint(lv, ids, w) { try { if (window.sdTips && window.sdTips.hint) window.sdTips.hint(lv, ids, w); if (lv === 2 && ids && ids.length) jr({ ev: "tiplit", ex: String((G[cur] || {}).num || ""), ids: ids.slice(0, 4) }) } catch (e) { } }   // 17.12: tiplit — в журнал
  function khEx(g) {
    try { if (g && window.sdTips && window.sdTips.exStart) window.sdTips.exStart(g.num) } catch (e) { }      // 17.12: конец упражнения — таблички его ошибок краснеют
    khHint(2, []); khCur = g; if (!g || !g.el) return khHint(1, []);
    const h = g.el.querySelector("h2,h3"), E = window.siteLX && window.siteLX.ex(g.num), kg = (() => { try { return (window.siteLX && window.siteLX.kg && window.siteLX.kg()) || [] } catch (e) { return [] } })();
    const ctx = { tl: khTL(), num: g.num, E, kg, les: khLes(), title: h ? txt(h) : "", task: txt(g.el.querySelector(".task")), keys: E && Array.isArray(E.a) && E.m !== "open" ? E.a.slice(0, 3).map(x => String(x.a || "")).filter(s => s.split(" ").length > 2) : [] };
    khGet().then(K => K && K.ex(ctx)).then(r => { if (r && khCur === g) khHint(1, r.tips) }).catch(() => { });
  }
  function khEntry(g, it, gap) {                 // строка ключа пункта (ответ, тема пункта)
    const E = window.siteLX && window.siteLX.ex(g.num); if (!E || !Array.isArray(E.a) || E.m === "open") return null;
    if (gap) { const e = gapKey(g, gap); if (e) return e }
    const n = it ? parseInt(((it.querySelector(".n") || {}).textContent || ""), 10) : 0, U = (g.ckK && g.ckK.U) || [];
    return n > 0 ? E.a[n - 1] || null : it && U.indexOf(it) >= 0 ? E.a[U.indexOf(it)] || null : null;
  }
  function khSent(g, it, K1) {                   // предложение пункта с ответами ключа на месте пропусков / выбора
    if (!it) return K1 || ""; const c = it.cloneNode(true);
    const og = [...it.querySelectorAll(".gap.ia-w")], cg = [...c.querySelectorAll(".gap.ia-w")];
    cg.forEach((x, i) => { const f = keyForm(g, og[i]); x.textContent = " " + (f ? f.replace(/\s*\([^)]*\)\s*/g, " ") : txt(og[i])) + " " });
    c.querySelectorAll(".ia-pick,.ia-seg").forEach(x => x.replaceWith(document.createTextNode(" " + (K1 || "") + " ")));
    c.querySelectorAll(".n,.emo,.sn,.hint,.sd-va-b,.sd-va-x,button,.ia-brk,.ia-parts,.lk-fr").forEach(x => x.remove());
    const s = txt(c); return s.split(" ").length >= 2 ? s : K1 || "";
  }
  /* 25.12: ошибка — и для инея на внутреннем круге (rime.js): «часть · упражнение · пункт · что ответили» — одна и та же ошибка считается один раз */
  function rimeErr(g, it, gap) {
    try { const i = it || (gap && gap.closest("p,li")), on = i && (i.querySelector(".ia-opt.on") || i.querySelector(".ia-slot.ia-c")), b = i && i.querySelector(".ia-build"), w = i && i.querySelector(".gap.ia-w.fx-wr");
      const u = gap ? txt(gap) : on ? on.dataset.lab || txt(on) : b ? bkText(b) : w ? txt(w) : "", gs = gap ? [...g.el.querySelectorAll(".gap")].indexOf(gap) : -1, n = i ? [...g.el.querySelectorAll("p,li")].indexOf(i) : -1;
      document.dispatchEvent(new CustomEvent("sd:oops", { detail: { k: [((location.pathname.match(/part(\d+)/) || [])[1] || ""), g.num, n, gs, String(u).trim().toLowerCase().slice(0, 40)].join("|") } })) } catch (e) { }
  }
  /* 25.12 (16:20, преподаватель): верный ответ — иней тает, солнце светлее и желтее (rime.js, событие «sd:good»). Единица — пункт, а в тексте с пропусками — каждый пропуск; каждая считается один раз */
  function rimeOk(g, it, gap) {
    try { const i = it || (gap && gap.closest("p,li")); if (!g || !g.el || !i) return; const P = (location.pathname.match(/part(\d+)/) || [])[1] || "", all = [...g.el.querySelectorAll(".gap")], n = [...g.el.querySelectorAll("p,li")].indexOf(i);
      const gs = gap ? [gap] : [...i.querySelectorAll(".gap.ia-w")].filter(x => fxState(g, x) === "ok"), send = k => document.dispatchEvent(new CustomEvent("sd:good", { detail: { k: [P, g.num, n, k].join("|") } }));
      if (gs.length) gs.forEach(x => send(all.indexOf(x))); else send("i") } catch (e) { }
  }
  function oops(g, it, gap) {
    if (!g || !g.el) return; const now = Date.now(); jr({ ev: "oops", ex: g.num }); rimeErr(g, it, gap);
    const item = it || (gap && gap.closest("p,li")) || null, e = khEntry(g, item, gap); if (!e) { if (RG.on && now - khAt > 450) spin(-5, "bad"); khAt = now; return }
    let u = "", k = String(e.a || "").split(/\s+\/\s+/)[0].replace(/\s*\([^)]*\)\s*/g, " ").trim();
    if (gap) { u = txt(gap); const f = keyForm(g, gap); if (f) k = f.replace(/\s*\([^)]*\)\s*/g, " ").trim() }
    else if (item) { const on = item.querySelector(".ia-opt.on"), sl = item.querySelector(".ia-slot.ia-c"), b = item.querySelector(".ia-build"), inp = item.querySelector(".gap.ia-w.fx-wr");
      const ltd = g.el.querySelector("table.gm-lt td.lt-bad"); u = ltd ? txt(ltd) : on ? txt(on) : sl ? (sl.dataset.lab || txt(sl)) : b ? bkText(b) : inp ? txt(inp) : "";
      if (inp && !on && !sl && !b) { const f = keyForm(g, inp); if (f) k = f.replace(/\s*\([^)]*\)\s*/g, " ").trim(); gap = inp } }
    if (!u || !k) return; const sig = g.num + "|" + u + "|" + k; if (sig === khLast && now - khAt < 4000) return; khLast = sig;
    if (RG.on && now - khAt > 450) spin(-5, "bad"); khAt = now;
    const n = item ? parseInt(((item.querySelector(".n") || {}).textContent || ""), 10) || 0 : 0;
    const ctx = { tl: khTL(), u, k, s: khSent(g, item, k), ig: e.g || "", E: window.siteLX && window.siteLX.ex(g.num), num: g.num, item: n, les: khLes() };
    const paint = r => { if (r && khCur === g && !r.lexical) khHint(2, r.tips, r.words) }; ctx.cb = paint;
    khGet().then(K => K && K.err(ctx)).then(paint).catch(() => { });
  }
  /* 25.12 (преподаватель, скриншот 2.1: «ответ нужно вписать в правильное место в предложении»): «___ it's closed … [Because / When / If]» — выбранный вариант
     встаёт на место «___». Текст узла остаётся «___» (на нём держатся ключи, подписи, чтение), ответ рисует ::after из data-v. «am … will buy» — по частям в два пропуска */
  function blAll() {
    page.querySelectorAll(".ex .it p, .ex .it li").forEach(p => {
      const pk = p.querySelector(".ia-pick"); if (!pk) return;
      if (!p._bl) { p._bl = 1; if (p.querySelectorAll(".ia-pick").length !== 1) return;
        const w = document.createTreeWalker(p, 4), T_ = []; let t; while ((t = w.nextNode())) if (/_{3,}/.test(t.data) && !t.parentElement.closest(".ia-pick,.fx-prev,.sd-bl")) T_.push(t);
        T_.forEach(n => { let m; while ((m = /_{3,}/.exec(n.data))) { const a = n.splitText(m.index), z = a.splitText(m[0].length), s = document.createElement("span"); s.className = "sd-bl"; a.parentNode.insertBefore(s, a); s.appendChild(a); n = z } });
        if (T_.length) { p.classList.add("sd-blp"); p.style.setProperty("--blf", getComputedStyle(p).fontSize) } }
      if (!p.classList.contains("sd-blp")) return; const B = [...p.querySelectorAll(".sd-bl")], o = pk.querySelector(".ia-opt.on"), v = o ? txt(o).replace(/^[^\p{L}\d'’]+/u, "").trim() : "", V = B.length > 1 ? v.split(/\s*…\s*/) : [v], ok = !!v && V.length === B.length;
      B.forEach((b, i) => { const x = ok ? V[i] : ""; if ((b.dataset.v || "") !== x) { if (x) b.dataset.v = x; else delete b.dataset.v } }); p.classList.toggle("sd-blf", ok) }) }
  { let q = 0; const soon = () => { clearTimeout(q); q = setTimeout(blAll, 40) }; ["click", "keyup", "ia:change", "ia:ready", "gm:recv", "gm:ring"].forEach(e => document.addEventListener(e, soon, true)); setInterval(() => { if (!document.hidden) blAll() }, 700) }
  /* неверный выбор в списке и в сцене (site.js красит пункт sd-pk-bad) */
  new MutationObserver(ms => { if (!G[cur]) return; const m = ms.find(m => m.target.classList && m.target.classList.contains("sd-pk-bad") && !/\bsd-pk-bad\b/.test(m.oldValue || "") && G[cur].el.contains(m.target)); if (m) oops(G[cur], m.target) })
    .observe(page, { subtree: true, attributes: true, attributeFilter: ["class"], attributeOldValue: true });
  /* 25.12: был неверный вариант, нажали другой неверный — класс пункта не меняется, а ошибка новая (для инея) */
  new MutationObserver(ms => { if (!G[cur]) return; const S_ = new Set(); ms.forEach(m => { const o = m.target; if (o.classList && o.classList.contains("ia-opt") && o.classList.contains("on") && !/\bon\b/.test(m.oldValue || "") && G[cur].el.contains(o)) S_.add(o) });
    S_.forEach(o => setTimeout(() => { const it = o.closest(".sd-pk"); if (it && it.classList.contains("sd-pk-bad") && o.classList.contains("on") && G[cur]) rimeErr(G[cur], it) }, 350)) })
    .observe(page, { subtree: true, attributes: true, attributeFilter: ["class"], attributeOldValue: true });
  new MutationObserver(ms => { if (!G[cur]) return; ms.forEach(m => { const t = m.target; if (t.classList && t.classList.contains("sd-pk-ok") && !/\bsd-pk-ok\b/.test(m.oldValue || "") && G[cur].el.contains(t)) rimeOk(G[cur], t) }) })
    .observe(page, { subtree: true, attributes: true, attributeFilter: ["class"], attributeOldValue: true });
  function glint() { if (RM) return; const gl = ringEl.querySelector(".sd-gm-gl"); if (gl) { gl.classList.remove("go"); void gl.getBoundingClientRect(); gl.classList.add("go") } }
  /* верный выбор в списке (не сцена) — тоже отмечаем */
  new MutationObserver(ms => { if (!RG.on || !G[cur]) return; if (ms.some(m => m.target.classList && m.target.classList.contains("sd-pk-ok") && !/\bsd-pk-ok\b/.test(m.oldValue || "") && G[cur].el.contains(m.target))) cheer() })
    .observe(page, { subtree: true, attributes: true, attributeFilter: ["class"], attributeOldValue: true });
  function snowRush() {
    document.querySelectorAll(".sd-gm-snow i").forEach(f => (f.getAnimations ? f.getAnimations() : []).forEach(a => { try { a.updatePlaybackRate(2.4); setTimeout(() => a.updatePlaybackRate(1), 2400) } catch (e) { } }));
    const box = document.createElement("div"); box.className = "sd-gm-snow sd-gm-rush"; box.setAttribute("aria-hidden", "true");
    let h = ""; for (let i = 0; i < 30; i++) { const sz = 2.5 + Math.random() * 4.5; h += `<i style="left:${(Math.random() * 100).toFixed(1)}%;width:${sz.toFixed(1)}px;height:${sz.toFixed(1)}px;--dx:${(Math.random() * 60 - 10).toFixed(0)}px;animation-duration:${(2.8 + Math.random() * 1.8).toFixed(1)}s;animation-delay:${(Math.random() * .9).toFixed(2)}s;opacity:${(.6 + Math.random() * .35).toFixed(2)}"></i>` }
    box.innerHTML = h; document.body.appendChild(box); setTimeout(() => box.remove(), 6500);
  }
  function ringOff() {
    if (!RG.on) return; RG = { on: false }; window.sdRing = RG;
    const R_ = document.documentElement; R_.classList.remove("gm-ring"); ["--rl", "--rz", "--rx", "--ry", "--rsb"].forEach(k => R_.style.removeProperty(k));
    ringEl.remove(); navEl.remove(); ckEl.remove(); rimB.remove(); popHide(); fxOut(); sideOff(); document.documentElement.classList.remove("gm-scene");
    if (sceneDone) { sceneDone = false; clearTimeout(snowT) } document.querySelectorAll(".sd-gm-snow").forEach(x => x.remove());
    bar.querySelectorAll("button").forEach(b => { b.style.left = ""; b.style.top = "" });
    G.forEach(g => { g.el.querySelectorAll(".gm-ck-off,.gm-mL,.gm-mC,.gm-mR").forEach(x => x.classList.remove("gm-ck-off", "gm-mL", "gm-mC", "gm-mR")); g.el.querySelectorAll(".gm-lens").forEach(x => { x.classList.remove("gm-lens"); x.style.maxWidth = "" }); g.cks = null; ltPaint(g) });
    try { document.dispatchEvent(new CustomEvent("gm:ring", { detail: RG })) } catch (e) { }
  }
  /* блоки «линзы»: пункты, абзацы, пары, карточки — каждый получает ширину хорды круга на своей высоте */
  function lensBlocks(g) {
    const BT = !!g.bkt, out = [], skip = ".lk-fr,.lk-stks,.lk-stkrow,.box,.task,.pic,.side,.sd-gm-head,.dc-layer,h2,h3,.sd-gm-rec,script,style";
    const walk = box => [...box.children].forEach(c => { if ((c.matches(skip) && !(HWT && c.matches(".box.bank,.task")) && !(BT && c.matches(".side,.box.ia-bank"))) || c.offsetParent === null) return;      // 14.12: рамка слов теста ДЗ — в круге, мерится
      if (c.matches(".reading") && secShort(g) === RTX.speak && c.nextElementSibling && c.nextElementSibling.matches(".it") && c.nextElementSibling.querySelector(".n")) { c.classList.add("gm-sit"); out.push(c); return }
      if (c.matches(".it,.reading" + (BT ? ",.side" : "")) || (c.tagName === "DIV" && !c.className && c.children.length && ![...c.childNodes].some(n => n.nodeType === 3 && n.data.trim()))) walk(c); else out.push(c) });
    walk(g.el); return out;
  }
  /* 25.12: низ фразы над словами рамки — как можно ниже (крупнее шрифт), но так, чтобы ВСЕ слова поместились под ней: не поместились (fxChips, g.bkBad) — граница выше, потом окна видео меньше */
  const BKY = [.37, .31, .25, .19, .12], bkK = g => innerWidth + "x" + innerHeight + "|" + vidK(), bankY = g => BKY[g.bkY && g.bkY[0] === bkK(g) ? g.bkY[1] : 0];
  /* 25.12 (преподаватель: «шрифт стал мельче», 1.7): под окнами видео пункт вписывался только по середине остатка круга, низ упирался в узкую хорду, а место под окнами пустовало.
     Не вписался по середине — пробуем выше (up: 0 — середина, 1 — вплотную под бусинами) и только потом мельче */
  function lensFit(g, q, z) { return lensFitAt(g, q, z, 0) || !!(g && g.fx && !g.fxBank && vidK() >= 0) && (lensFitAt(g, q, z, .5) || lensFitAt(g, q, z, 1)) }
  function lensFitAt(g, q, z, up) {               // true — кусок вписан в круг (овал Rx = R·q) при zoom z
    const R_ = document.documentElement, { cx, cy, R } = RG, Ax = R * q, Ay = R, H = innerHeight, sb = document.querySelector(".sitebar .sb-dock");
    let ytop = Math.max(cy - R + 26, ringTop() ? ringTop() + 12 : 0), ybot = Math.min(cy + R - (g && g.cks ? 46 : 26), H - (sb ? sb.offsetHeight + 22 : 64));
    if (g && g.fx) { ytop = Math.max(ytop + (g.tight ? 34 : 50), cy - R * .62); if (g.fxBank) ybot = Math.min(ybot, cy + R * (vidK() >= 0 ? bankY(g) : .1)) }     // 14.12: окна в круге — пункт чуть ниже, орбиты уже     // сцена: над пунктом — бусины, под ним — орбиты слов
    const yAt = h => { const m = Math.max(ytop, (ytop + ybot) / 2 - h / 2); return m - (m - ytop) * up };
    const chord = y => { const k = (y - cy) / Ay; return Math.abs(k) >= 1 ? 0 : 2 * Ax * Math.sqrt(1 - k * k) }, pad = 26, W0 = Math.min(chord(cy) - 2 * pad, 1100);
    R_.style.setProperty("--rz", z.toFixed(4)); R_.style.setProperty("--rl", (W0 / z).toFixed(1) + "px"); R_.style.setProperty("--rx", ((cx - W0 / 2) / z).toFixed(2) + "px");
    const B = g ? lensBlocks(g) : []; B.forEach(b => { b.classList.add("gm-lens"); b.style.maxWidth = "" });
    let h = 0, y0 = ytop, minW = 1e9;
    for (let it = 0; it < 3; it++) {
      h = page.offsetHeight * z; y0 = yAt(h); R_.style.setProperty("--ry", (y0 / z).toFixed(2) + "px"); minW = 1e9;
      B.forEach(b => { const r = b.getBoundingClientRect(); if (!r.height) return; let far = Math.max(Math.abs(r.top - cy), Math.abs(r.bottom - cy));
        const w = chord(cy + far) - 2 * pad;
        minW = Math.min(minW, w); b.style.maxWidth = Math.max(170, w) / z + "px" });
    }
    h = page.offsetHeight * z; y0 = yAt(h); R_.style.setProperty("--ry", (y0 / z).toFixed(2) + "px");
    const wide = B.some(b => { const r = b.getBoundingClientRect(), mw = parseFloat(b.style.maxWidth) * z; if (!r.height) return false;     // таблица не сжимается — вылезла бы за круг
      const absK = b.querySelector(":scope>svg.sd-gm-thr,:scope>.lx-lines");          // слой ниток пар — absolute и не в счёт (раньше раздувал scrollWidth)
      return (absK ? [...b.children].some(x => x !== absK && getComputedStyle(x).position !== "absolute" && x.getBoundingClientRect().right > r.left + mw + 6) : b.scrollWidth * z > mw + 6) || [...b.querySelectorAll("table,img,.ia-build,.sd-gm-fc")].some(x => x.getBoundingClientRect().right > r.left + mw + 6) });
    /* 25.12: поверх карточек открыт тест «Вгадай!» — вписывается он (mind.js сам берёт размер), а не скрытые под ним карточки: раньше на ноутбуке с окнами видео круг из-за них пропадал */
    if (g && miOn()) return !(vidK() >= 0 && vidK() < vidL()) || cy + R * .9 - ringTop() >= 340;
    return y0 + h <= ybot + 1 && minW >= 230 && !wide && inLens(g, Ax, Ay);
  }
  /* 12.12: ничто не выходит за круг — проверяем углы всех видимых рамок, фонов и строк текста упражнения (а не только блоков) */
  function inLens(g, Ax, Ay) {
    if (!g) return true; const { cx, cy } = RG, m = 4, ok = (x, y) => ((x - cx) / (Ax - m)) ** 2 + ((y - cy) / (Ay - m)) ** 2 <= 1;
    for (const e of g.el.querySelectorAll(".gm-lens, .gm-lens *")) {
      if (e.closest("svg")) continue; const r = e.getBoundingClientRect(); if (r.width < 3 || r.height < 3) continue;
      if (ok(r.left, r.top) && ok(r.right, r.top) && ok(r.left, r.bottom) && ok(r.right, r.bottom)) continue;
      const cs = getComputedStyle(e); if (cs.visibility === "hidden" || cs.position === "absolute" && e.classList.contains("lx-lines")) continue;
      const seen = parseFloat(cs.borderTopWidth) > 0 && cs.borderTopStyle !== "none" || parseFloat(cs.borderLeftWidth) > 0 && cs.borderLeftStyle !== "none" || cs.backgroundColor !== "rgba(0, 0, 0, 0)" || cs.backgroundImage !== "none" || cs.boxShadow !== "none"
        || [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim()) || /^(IMG|CANVAS|INPUT|TEXTAREA|BUTTON)$/.test(e.tagName);
      if (seen) return false;
    }
    return true;
  }
  /* 22.12 (жалоба преподавателя, 1.9 с карточками-ответами: «карточки становятся маленькие и видеоокна вылезли»): подбор попадал на середину CSS-перехода —
     прежняя карточка ещё закрывалась, её текст был сжат в узкую полоску, круг решал «не вписывается», брал самый мелкий шрифт (и запоминал его, g.fxZ),
     уменьшал окна видео, а потом выносил их над кругом. Теперь на время замера идущие переходы упражнения стоят в конечном положении, после — идут дальше с того же места */
  function ringFit(force, keepPlan) {
    const g = G[cur], T = [];
    if (g && !rgBusy && window.CSSTransition) try { g.el.getAnimations({ subtree: true }).forEach(a => { if (!(a instanceof CSSTransition) || a.playState !== "running") return;
      const e = a.effect && a.effect.getComputedTiming().endTime, t = a.currentTime; if (!isFinite(e)) return; a.pause(); a.currentTime = e; T.push([a, t]) }) } catch (e) { }
    try { return ringFitDo(force, keepPlan) } finally { T.forEach(([a, t]) => { try { if (a.playState !== "idle") { a.currentTime = t || 0; a.play() } } catch (e) { } }) }
  }
  let rlxT = 0;
  function ringFitDo(force, keepPlan) {
    if (!ringWant()) { const was = RG.on; ringOff(); stdTick(); if (was && IN_MEET && ON) gmPush(true); return }      // 30.12: круг пропал (окно стало маленьким) — сказать собеседнику: моё деление больше не в счёт, а он пришлёт свой кусок
    if (window.sdStdUI) window.sdStdUI.off();
    if (rgBusy) return; const a = document.activeElement, g = G[cur]; if (g && g.mir) mirOff(g);
    if (!force && RG.on && a && a.isContentEditable && g && g.el.contains(a)) { rgPend = true; return }     // пока пишут — шрифт не прыгает; подгоним после
    rgBusy = true; rgPend = false;
    const R_ = document.documentElement, W = innerWidth, H = innerHeight, first = !RG.on; R_.classList.add("gm-ring");
    if (!ringEl.parentNode) document.body.insertBefore(ringEl, document.body.firstChild);
    if (!navEl.parentNode) document.body.appendChild(navEl); if (!ckEl.parentNode) document.body.appendChild(ckEl);
    BAND = Math.round(Math.max(64, Math.min(80, H * .085)));
    const Oy = Math.floor(H / 2) - 1, R = Oy - BAND, cx = Math.round(W / 2), cy = Math.round(H / 2), qMax = Math.max(1, Math.min(1.3, (W / 2 - 150 - BAND) / R));
    RG = Object.assign({}, RG, { on: true, cx, cy, R, Rx: R }); window.sdRing = RG;
    let pick = null;
    /* мерить без идущих анимаций (въезд карточки, поворот «колеса», появление реплик): на время замера их сдвиги/повороты гасим
       важным inline-стилем (анимация его не перебивает и не перезапускается), после замера — убираем */
    const TF = ["transform", "rotate", "translate", "scale"], AN = (() => { try { return g ? [...new Set(g.el.getAnimations({ subtree: true }).filter(a => { const t = a.effect && a.effect.getComputedTiming(); return t && isFinite(t.endTime) && a.playState !== "finished" && !(window.CSSTransition && a instanceof CSSTransition) }).map(a => a.effect.target).filter(Boolean))] : [] } catch (e) { return [] } })();
    const AT = AN.map(el => TF.map(k => [el.style.getPropertyValue(k), el.style.getPropertyPriority(k)]));
    AN.forEach(el => TF.forEach(k => el.style.setProperty(k, "none", "important")));
    if (g) {
      const whN = W + "x" + H + "|" + (window.sdRingInC || ""); if (g.whN && g.whN !== whN && g.vkPin !== W + "x" + H) { if (g.vk) g.vk = 0; g.vkRd = null } g.whN = whN;      // 30.12: другой размер браузера или окон видео — подбираем заново, с больших (первый замер бывает ещё со старыми размерами окон)
      const uk = ukU; let anchor = g.cks && g.cks[g.ck] ? uk(g.cks[g.ck][0]) : null; const ck0 = g.ck || 0;
      if (!keepPlan || g.ckK === undefined) { const pU = (g.ckK || g.ckPrev || {}).U, ai = pU && anchor ? pU.findIndex(u => uk(u) === anchor) : -1;
        g.ckK = ckSeen(g, ckUnits(g)); g.fx = fxWant(g, g.ckK); g.bkt = bkTxt(g); g.el.classList.toggle("gm-bkt", g.bkt); g.fxBank = !!(g.fx && fxBankOf(g)); g.ckO = ckOpts(g, g.ckK); g.ckPrev = null; g.fxZ = undefined;
        /* упражнение перестроено (правка собеседника, ↺): старые узлы отцепились — то же место ищем по номеру единицы */
        if (anchor && !g.ckK.U.some(u => uk(u) === anchor)) anchor = ai >= 0 && g.ckK.U[Math.min(ai, g.ckK.U.length - 1)] ? uk(g.ckK.U[Math.min(ai, g.ckK.U.length - 1)]) : null }
      R_.classList.toggle("fx", !!g.fx); R_.classList.toggle("gm-tight", g.tight === W + "x" + H);
      const O = g.ckO, pMin = Math.min(O.length - 1, g.piMin || 0), Qs = [1]      /* 13.12: круг не растягиваем в овал — всё лишнее на ободки */, Zs = g.fx ? [2, 1.88, 1.75, 1.6, 1.45, 1.32, 1.2, 1.1, 1, .92] : [1.6, 1.48, 1.34, 1.24, 1.14, 1.04, .95];      /* 14.12: шрифт крупнее, где есть место */      /* 13.12: где есть место — крупнее */
      if (g.ckK && g.ckK.kind === "match") Zs.splice(0, Zs.length, 1.6, 1.54, 1.48, 1.41, 1.34, 1.29, 1.24, 1.19, 1.14, 1.09, 1.04, .99, .95);      /* 29.12: у пар шаг мельче — не терять полступени */
      if (g.fx && g.layZ && g.layZ[2] !== ck0) g.layZ = null;      /* 25.12: в сцене «мельче» — только для того пункта, где не поместилось; ушли с него — снова крупно */
      if (!g.fx && g.layZ && g.layZ[0] === W + "x" + H) { const c = g.layZ[1]; Zs.splice(0, Zs.length, ...Zs.filter(z => z <= c)); if (!Zs.length) Zs.push(Math.max(.78, c)) }      /* 25.12: контролёр раскладки (lay.js) попросил мельче */
      /* 13.12: при смене деления остаёмся на том же месте упражнения (кусок с первой единицей текущего куска) и мерим именно его — раньше мерили один кусок, а показывали первый */
      const ckFor = P => { if (!P) return 0; if (!anchor) return Math.min(ck0, P.length - 1); const k = P.findIndex(ch => ch.some(u => uk(u) === anchor)); return k >= 0 ? k : 0 };
      const tryOne = (pi, q, z) => { if (!keepPlan || pi !== g.pi) { g.ck = ckFor(O[pi]); ckApply(g, 0, O[pi]) } RG.Rx = R * q; return lensFit(g, q, z) ? { pi, q, z } : null };
      /* 14.12 (вечер): в сцене у всех пунктов упражнения один и тот же шрифт — наибольший zoom, при котором вписывается КАЖДЫЙ пункт (раньше — свой у каждого пункта,
         и после длинного пункта короткие оставались мелкими) */
      const fzK = W + "x" + H + "|" + (g.layZ ? g.layZ[1] : "") + "|" + vidK() + "|" + (g.cks ? g.cks.length : 0);
      if (g.fx && O.length === 1 && O[0] && O[0].length > 1 && (g.fxZ === undefined || g.fxZk !== fzK)) { let best = Zs[0]; const zk = [];
        /* 25.12 (преподаватель: «мелкий шрифт»): один длинный пункт больше не делает мелкими все остальные. Общий шрифт — наибольший, при котором вписываются пункты «от 1,4»;
           длинный, которому нужно мельче, получает свой. Если таких не больше трети и каждый не мельче 1,1 — окна видео не уменьшаем (g.fxOk) */
        O[0].forEach((_, k) => { g.ck = k; ckApply(g, 0, O[0]); RG.Rx = R; zk[k] = Zs[Zs.length - 1]; for (const z of Zs) { if (z > best) continue; if (lensFit(g, 1, z)) { zk[k] = z; break } } if (zk[k] >= 1.4) best = zk[k] });
        const lowN = zk.filter(z => z < 1.4); if (lowN.length > O[0].length / 3) best = Math.min(best, Math.max(...lowN));
        g.fxZs = zk; g.fxOk = lowN.length <= O[0].length / 3 && Math.min(...zk) >= 1.1; g.fxZ = best; g.fxZk = fzK; g.ck = ckFor(O[0]); ckApply(g, 0, O[0]); g.pi = 0 }
      if (g.fx && g.fxZ) { const zf = Math.min(g.fxZ, (g.fxZs && g.fxZs[g.ck]) || g.fxZ, g.layZ && g.layZ[0] === W + "x" + H && g.layZ[2] === g.ck ? g.layZ[1] : 9); Zs.splice(0, Zs.length, ...Zs.filter(z => z <= zf)); if (!Zs.length) Zs.push(zf); rgZ = Math.min(rgZ || zf, zf); if (keepPlan && g.pi != null) rgZ = zf }
      /* 15.12: одно деление на всё упражнение — самое крупное, при котором вписывается КАЖДАЯ страница (раньше выбирали по текущей странице:
         «4 пары, потом по 1–2», а в видеоуроке у собеседника — другое деление и другая страница). У сопоставлений и шрифт один на все страницы */
      /* 29.12: у собеседника пары делятся мельче (piMin) — шрифт подбираем для ЭТОГО деления; раньше по 2 пары показывались шрифтом, рассчитанным на 4 */
      const WH = W + "x" + H, mMin = g.ckK && g.ckK.kind === "match" ? pMin : 0;
      const apK = (miOn() ? "t" : "") + W + "x" + H + "|" + (g.layZ ? g.layZ[1] : "") + "|" + vidK() + ":" + (vidC()[vidK()] || "") + "|" + O.length + "|" + (g.ckK ? g.ckK.U.length : 0) + "|" + mMin;
      if (!g.fx && O.length > 1 && g.apK !== apK) { g.apK = apK; g.apPi = O.length - 1; g.apZ = null;
        /* 29.12: у пар шрифт не мельче 1,14 (≈ 19 px), если есть чем заплатить. Порядок: окна видео меньше (пока не 1,24 ≈ 20 px) → 3 пары вместо 4 → мельче, до 1,04 (≈ 17 px) → и только потом по 2, если это даёт хотя бы +0,1 (17.12: «снова по 2, а не по 4») */
        const mt = !!(g.ckK && g.ckK.kind === "match"), vMore = vidK() >= 0 && vidK() < vidL() && g.vkPin !== WH, zOk = Math.min(Zs[0], vMore ? 1.24 : 1.14); let mB = null;
        /* 29.12: текст с рамкой слов — сначала деление, при котором шрифт крупный (≥ 1,24 ≈ 20 px, потом 1,14, 1,04), и только потом любое */
        const ix = O.map((_, i) => i).filter(i => i >= mMin), few = ix.filter(i => O[i] && O[i].length <= 4), PL = g.bkt ? [1.24, 1.14, 1.04].flatMap(m => few.map(i => [i, m])).concat(ix.map(i => [i, 1.04]), ix.map(i => [i, 0])) : ix.map(i => [i, 0]); if (g.bkt) g.el.style.removeProperty("--bkh");
        plans: for (const [pi, zLow] of PL) { const P = O[pi]; if (!P) continue; let zm = Zs[0], hm = 0;
          const ord = P.map((ch, k) => [k, ch.reduce((a, u) => a + txt(ukU(u)).length + (Array.isArray(u) ? txt(u[2]).length : 0), 0)]).sort((a, b) => b[1] - a[1]).map(x => x[0]);      // самые длинные страницы — первыми: неподходящее деление отсеивается сразу
          for (const k of ord) { g.ck = k; ckApply(g, 0, P); RG.Rx = R; let ok = false;
            for (const z of Zs) { if (z > zm || z < zLow) continue; if (lensFit(g, 1, z)) { zm = z; ok = true; break } }
            if (!ok) continue plans }
          if (g.bkt) { const rd = g.el.querySelector(".reading"), all = f => P.every((_, k) => { g.ck = k; ckApply(g, 0, P); RG.Rx = R; return f() }); let ok = false;      // рамка — на одном месте на всех страницах: высота текста — по самой длинной
            for (const z of Zs) { if (z > zm || z < zLow) continue; g.el.style.removeProperty("--bkh"); hm = 0; all(() => { lensFit(g, 1, z); hm = Math.max(hm, rd.offsetHeight); return true }); g.el.style.setProperty("--bkh", hm + "px"); if (all(() => lensFit(g, 1, z))) { zm = z; ok = true; break } }
            if (!ok) { g.el.style.removeProperty("--bkh"); continue plans } }
          if (mt && zm < zOk) { if (!mB || zm > mB.z + (P[0].length < 3 ? .09 : 0)) mB = { pi, z: zm }; if (vMore || O[pi + 1] && O[pi + 1][0].length < 3 && mB.z >= 1.04) break; continue }
          mB = null; g.apPi = pi; g.apZ = zm; break }
        if (mB) { g.apPi = mB.pi; g.apZ = mB.z }
        /* 17.12 (преподаватель: «снова по 2, а не по 4»): у пар число пар на странице важнее размера окон видео — если с этими окнами
           не влезает самое крупное деление (4 пары), сначала окна видео на ступень меньше, и только с самыми маленькими окнами — по 3 и по 2 */
        if (g.ckK && g.ckK.kind === "match" && (g.apPi > mMin || mB && vMore) && vidK() >= 0 && vidK() < vidL()) {
          AN.forEach((el, i) => TF.forEach((k, j) => { const [v, pr] = AT[i][j]; if (v) el.style.setProperty(k, v, pr); else el.style.removeProperty(k) }));
          g.vk = vidK() + 1; g.apK = null; rgBusy = false; return ringFit(true, false) }
        g.ck = ckFor(O[g.apPi]); ckApply(g, 0, O[g.apPi]); g.pi = null }
      /* 17.12 (жалоба преподавателя, de87_U10 ч.1, 1.3): текст с крупными окнами видео делился по одному предложению на страницу (бюджет ≤ 200 знаков) при самом крупном шрифте.
         Для текста кусок важнее размера окон: окна на ступень меньше, пока текст не встанет кусками (деление 0–1); не помогло и с самыми маленькими — вернуть прежние окна */
      if (!g.fx && (g.bkt ? (g.apZ || 0) < 1.24 : O.length > 2 && g.apPi >= 2) && g.el.querySelector(".reading") && vidK() >= 0) {      // 29.12: с рамкой слов — окна меньше, пока шрифт не станет крупным
        const V = g.vkRd && g.vkRd.k === WH ? g.vkRd : (g.vkRd = { k: WH, from: vidK(), done: false });
        const sc = g.bkt ? -(g.apZ || 0) * 100 + g.apPi : g.apPi; if (!V.best || sc < V.best.pi) V.best = { vk: vidK(), pi: sc };      // 22.12: не «вернуть самые большие окна», а окна, с которыми страниц меньше всего
        if (!V.done && vidK() < vidL()) { AN.forEach((el, i) => TF.forEach((k, j) => { const [v, pr] = AT[i][j]; if (v) el.style.setProperty(k, v, pr); else el.style.removeProperty(k) }));
          g.vk = vidK() + 1; rgBusy = false; return ringFit(true, false) }
        if (!V.done && vidK() !== V.best.vk) { V.done = true; AN.forEach((el, i) => TF.forEach((k, j) => { const [v, pr] = AT[i][j]; if (v) el.style.setProperty(k, v, pr); else el.style.removeProperty(k) }));
          g.vk = V.best.vk; rgBusy = false; return ringFit(true, false) }
      }
      const pAll = g.fx ? 0 : Math.min(O.length - 1, g.apPi || 0);
      if (g.ckK && (g.ckK.kind === "match" || g.ckK.bk) && g.apZ) { const zf = g.apZ; Zs.splice(0, Zs.length, ...Zs.filter(z => z <= zf)); if (!Zs.length) Zs.push(zf) }
      if (keepPlan && g.pi != null) pick = tryOne(g.pi, rgQ, rgZ) || null;
      /* 15.12: та же страница не влезла — сначала тот же план мельче шрифтом, и никогда не крупнее деление (иначе страница «уезжала» к другим пунктам) */
      if (!pick && keepPlan && g.pi != null) for (const z of Zs) { if (z >= rgZ) continue; pick = tryOne(g.pi, 1, z); if (pick) break }
      /* 14.12: с самыми крупными окнами видео — только если текст остаётся крупным; иначе окна на ступень меньше */
      /* 25.12 (преподаватель: «мелкий шрифт», 1.5): в сцене окна видео уменьшаются, пока текст не станет крупным (≈ 23 px), а не только с самых больших окон */
      const zMinV = vidK() >= 0 && vidK() < vidL() && g.vkPin !== W + "x" + H ? (g.fx ? (g.fxOk ? 0 : 1.4) : vidK() === 0 ? 1.14 : 0) : 0;
      const pS = Math.min(O.length - 1, Math.max(pMin, pAll, keepPlan && g.pi != null && !g.fx ? g.pi : 0));
      if (!pick) search: for (let pi = pS; pi < (zMinV ? Math.min(O.length, pS + (ckText_(g, g.ckK) ? 1 : 2)) : O.length); pi++) for (const q of Qs) for (const z of Zs) { if (z < zMinV) continue; pick = tryOne(pi, q, z); if (pick) break search }
      if (!pick && !(vidK() >= 0 && vidK() < vidC().length - 1)) { const pi = O.length - 1, q = Qs[Qs.length - 1]; for (const z of g.ckK && g.ckK.kind === "fc" ? [.86, .8, .74, .68, .62] /* 25.12: карточки коллажа — картинки: лучше чуть мельче, чем обычная страница вместо круга */ : [.86, .8]) { pick = tryOne(pi, q, z); if (pick) break } }
      if (!pick && vidK() >= 0 && vidK() < vidC().length - 1) {      /* 14.12: окна видео отняли место — окна поменьше (но в круге) и вписать ещё раз */
        AN.forEach((el, i) => TF.forEach((k, j) => { const [v, pr] = AT[i][j]; if (v) el.style.setProperty(k, v, pr); else el.style.removeProperty(k) }));
        g.vk = vidK() + 1; rgBusy = false; return ringFit(true, false);
      }
      if (!pick && vidK() >= 0 && g.fx && g.tight !== W + "x" + H) {      /* 25.12: низкий экран ноутбука — сначала убрать лишнее (полоска прошлой реплики, сцена), и только потом выносить окна из круга */
        AN.forEach((el, i) => TF.forEach((k, j) => { const [v, pr] = AT[i][j]; if (v) el.style.setProperty(k, v, pr); else el.style.removeProperty(k) }));
        g.tight = W + "x" + H; g.bkY = g.fxZk = null; g.fxZ = undefined; rgBusy = false; return ringFit(true, false);
      }
      if (!pick && vidK() >= 0) {          /* и с самыми маленькими окнами не вписалось — последнее средство: окна на полосу над кругом */
        AN.forEach((el, i) => TF.forEach((k, j) => { const [v, pr] = AT[i][j]; if (v) el.style.setProperty(k, v, pr); else el.style.removeProperty(k) }));
        g.vidOut = innerWidth + "x" + innerHeight; rgBusy = false; return ringFit(true, false);
      }
      if (!pick) {          /* 13.12: не вписывается и мельче 0,8 — не сжимаем до нечитаемого: это упражнение показываем обычной карточкой (круг вернётся на следующем) */
        AN.forEach((el, i) => TF.forEach((k, j) => { const [v, pr] = AT[i][j]; if (v) el.style.setProperty(k, v, pr); else el.style.removeProperty(k) }));
        g.noRing = innerWidth + "x" + innerHeight; rgBusy = false; RG.on = true; ringOff(); ckApply(g, 0, null); upd(); stdTick();
        /* 30.12 (преподаватель: «чтоб у ученика страничка показывалась так же, как у меня»): повторная попытка войти в круг (ниже) снимала «зеркало», и ученик видел всё упражнение вместо куска преподавателя */
        if (IN_MEET && peerSt && peerSt.cur === cur && !!peerSt.on === ON) mirSet(g, peerSt);
        /* 24.12: Safari — при загрузке части шрифт и стили ещё не готовы, замер врёт, и первое упражнение навсегда оставалось без круга: пробуем ещё 3 раза */
        if ((g.nrTry = (g.nrTry || 0) + 1) <= 3) setTimeout(() => { if (ON && G[cur] === g && g.noRing && !STDF()) { g.noRing = null; ringFit(true) } }, [350, 1200, 3000][g.nrTry - 1]);
        return;
      }
      /* 13.12: перебор мог оставить применённым другое деление — применяем выбранное всегда, когда оно не то */
      if (g.pi !== pick.pi || !keepPlan || g.cks !== O[pick.pi]) { g.ck = ckFor(O[pick.pi]); g.pi = pick.pi; ckApply(g, 0, O[pick.pi]); S.ck = S.ck || {}; S.ck[cur] = g.ck; save() }
      rgQ = pick.q; rgZ = pick.z; RG.Rx = R * pick.q; lensFit(g, pick.q, pick.z);
      /* 30.12: своё деление (own) — без оглядки на собеседника; изменилось в любую сторону — сообщить второму экрану */
      { const kO = [WH, window.sdRingInC || "", g.layZ ? g.layZ[1] : "", O.length, g.ckK ? g.ckK.U.length : 0].join("|"), mt = !!(g.ckK && g.ckK.kind === "match");
        g.own = g.fx ? 0 : pick.pi > pS ? pick.pi : mt && pMin > 0 ? (g.owK === kO ? g.ow : pAll > pMin ? pAll : 0) : keepPlan ? Math.max(pAll, Math.min(g.own || 0, pick.pi)) : pAll;
        if (!pMin) { g.owK = kO; g.ow = g.own } }      // у пар apPi считается уже с делением собеседника (mMin) — своё помним с замера без него, иначе два экрана держали бы друг друга на мелком
      const sg = g.pi + "/" + g.own; if ((g.piSent || "0/0") !== sg) { g.piSent = sg; gmPush(true) }
      /* 30.12: страница временно не вписалась (окна видео переставлялись, текст вырос) — раньше мелкое деление оставалось до ухода с упражнения. Один раз пробуем вернуть крупное */
      if (keepPlan && !g.fx && g.pi > Math.max(pAll, pMin) && g.rlx !== g.apK) { clearTimeout(rlxT); rlxT = setTimeout(() => { const a = document.activeElement;
        if (!ON || !RG.on || G[cur] !== g || busy || rgBusy || g.rlx === g.apK || a && a.isContentEditable && g.el.contains(a)) return; g.rlx = g.apK; ringFit(false) }, 900) }
    }
    AN.forEach((el, i) => TF.forEach((k, j) => { const [v, pr] = AT[i][j]; if (v) el.style.setProperty(k, v, pr); else el.style.removeProperty(k) }));
    const Rx = RG.Rx, Ox = Rx + BAND, O2x = Ox + Math.round(Math.max(150, Math.min(240, W / 2 - Ox - 20))), O2y = Oy + 200;
    const key = [Rx, R, O2x, O2y, Math.round(vidA())].join("|");      // окна видео сдвигают надпись раздела — перерисовать
    if (ringEl._R !== key) { ringEl._R = key; Object.assign(RG, { Rx, R }); const [b0, b1, b2] = ringArt(Rx, R, O2x, O2y); ringEl.children[0].innerHTML = b0; ringEl.children[1].innerHTML = b1; ringEl.children[2].innerHTML = b2 }
    ringEl.style.left = cx - O2x - 20 + "px"; ringEl.style.top = cy - O2y - 20 + "px"; ringEl.style.width = 2 * O2x + 40 + "px"; ringEl.style.height = 2 * O2y + 40 + "px";
    R_.style.setProperty("--rsb", "6px");      // лампочки страниц — на ободке (ckPlace)
    rgNat = page.offsetHeight; const was = RG; RG = { on: true, cx, cy, R, Rx, Ro: R + BAND, Rox: Ox, Ro2: O2y, Ro2x: O2x, top: ringTop(), z: rgZ, card: g ? g.el : null, fx: !!(g && g.fx), vin: vidIn(), vk: Math.max(0, vidK()) }; window.sdRing = RG;
    sideMenu(); navPaint(); barPlace(); paintCk(g); rimSync(); sceneOn(); fxLayout(g); if (g) seeWatch(g);
    if (g && g.fx && g.fxBank && g.bkBad && vidK() >= 0) { const k = bkK(g), i = g.bkY && g.bkY[0] === k ? g.bkY[1] : 0; let go = false;
      if (i < BKY.length - 1) { g.bkY = [k, i + 1]; go = true } else if (vidK() < vidC().length - 1) { g.vk = vidK() + 1; go = true } else if (g.tight !== W + "x" + H) { g.tight = W + "x" + H; g.bkY = null; go = true }
      if (go) { g.bkBad = false; g.fxZk = null; g.fxZ = undefined; rgBusy = false; return ringFit(true, false) } }
    if (g && !popEl.hidden && popEl._b && popEl.querySelector(".sd-gm-pic")) picPlace(g, popEl._b);       // картинка 💡 — заново по новому кругу / куску
    if (first || !was.card || was.card !== RG.card || was.Rx !== Rx || was.fx !== RG.fx || was.vin !== RG.vin || was.vk !== RG.vk) { try { document.dispatchEvent(new CustomEvent("gm:ring", { detail: RG })) } catch (e) { } if (IN_MEET) try { window.parent.sdMeetSize && window.parent.sdMeetSize() } catch (e) { } }
    rgBusy = false;
  }
  /* 13.12: страховка — содержимое не должно оставаться невидимым из-за анимации появления (её могли перезапускать замеры, синхронизация, фон):
     через 2,5 с всё видимое, но прозрачное, — довести анимацию до конца */
  let seeT = 0; function seeWatch(g) { clearTimeout(seeT); seeT = setTimeout(() => { if (G[cur] !== g) return;
    for (const e of g.el.querySelectorAll("*")) { if (!e.getClientRects().length || +getComputedStyle(e).opacity > .2) continue;
      (e.getAnimations ? e.getAnimations() : []).forEach(a => { const t = a.effect && a.effect.getComputedTiming(); if (t && isFinite(t.endTime)) try { a.finish() } catch (x) { } }) } }, 2500) }
  /* =================== 🧭 меню сайта — по бокам круга (13.12, этап 1 единого вида) ===================
     Разделы сайта уходят с нижней панели на обе стороны круга: слева — первая половина вкладок, справа — вторая и «Заметки / Доска / Войти»;
     каждая пилюля стоит у внешнего края ободка и вместе они повторяют его изгиб (нижние ближе к центру). Логотип — в левом верхнем углу.
     Места сбоку мало (узкий экран) — остаётся нижняя панель. Дошечки и заметки (mn.js) ставятся над меню (window.sdSideMenu). */
  const SIDE_T = ["transform", "rotate", "translate", "scale"];
  function sideOff() {
    const R_ = document.documentElement; window.sdOrbGeo = null; R_.classList.remove("sd-orb"); if (!R_.classList.contains("sd-side")) return; R_.classList.remove("sd-side"); window.sdSideMenu = null;
    document.querySelectorAll(".sitebar [data-gs]").forEach(e => { e.style.left = e.style.top = ""; e.removeAttribute("data-gs") });
    try { if (window.sdSideLay) window.sdSideLay(); window.dispatchEvent(new Event("resize")) } catch (e) { }       // вне круга меню раскладывает site.js
  }
  function sideMenu() {
    if (window.sdOrbLay && window.SDR && RG.on) { const was = document.documentElement.classList.contains("sd-orb"); window.sdOrbLay({ cx: RG.cx, cy: RG.cy, R: RG.R, band: BAND, top: IN_MEET && !vidIn() ? ringTop() : 0 });      // 13.12: меню сайта — иконками на внешнем ободке
      if (!was) { try { document.dispatchEvent(new CustomEvent("gm:ring", { detail: RG })) } catch (e) { } ringLater(40, true, true) } return }
    const R_ = document.documentElement, dock = document.querySelector(".sitebar .sb-dock"); if (!dock || !RG.on || IN_MEET) return sideOff();
    const tabs = [...dock.querySelectorAll(".sb-tabs>.sb-tab")], tools = [...dock.querySelectorAll(":scope>.sb-lang,:scope>.sb-mn,:scope>.sb-pad,:scope>.sb-acc")], brand = dock.querySelector(".sb-brand");
    if (tabs.length < 2) return sideOff();
    const wasOn = R_.classList.contains("sd-side"); R_.classList.add("sd-side");
    tabs.concat(tools).forEach(e => { if (!e.hasAttribute("data-gs")) e.setAttribute("data-gs", "m") });      // мерить — уже отдельными пилюлями
    const Ro = RG.R + BAND, Rox = RG.Rx + BAND, W = innerWidth, H = innerHeight, gap = 18;
    const nL = Math.ceil(tabs.length / 2), cols = { l: tabs.slice(0, nL).map(e => [e]), r: tabs.slice(nL).map(e => [e]) };
    const wOf = row => row.reduce((s_, e) => s_ + e.offsetWidth, 0) + (row.length - 1) * 8, maxW = Math.max(...cols.l.concat(cols.r).map(wOf));
    if (RG.cx - Rox - gap < maxW + 14) { if (wasOn) sideOff(); else R_.classList.remove("sd-side"); return }
    const step = Math.max(44, Math.min(54, (H * .46) / Math.max(cols.l.length, cols.r.length))), out = {};
    const obst = [...document.querySelectorAll(".sd-gm-bar>button,.sd-gm-rimb button,.sd-gm-nav .sd-gm-b,.smn-tab,.smn-tabs")].filter(o => o.getClientRects().length).map(o => o.getBoundingClientRect()).filter(o => o.width);
    const hit = (x, y, w, h) => obst.some(o => x < o.right + 10 && x + w > o.left - 10 && y < o.bottom + 6 && y + h > o.top - 6);
    ["l", "r"].forEach(sd => { const rows = cols[sd], hTot = (rows.length - 1) * step, y0 = Math.min(H - 30 - hTot, RG.cy + RG.R * .06); out[sd] = y0 - 26;
      rows.forEach((row, k) => { const y = y0 + k * step, dy = Math.min(Ro, Math.abs(y - RG.cy)), ex = Rox * Math.sqrt(1 - (dy / Ro) ** 2), w = wOf(row);
        let x = sd === "l" ? RG.cx - ex - gap - w : RG.cx + ex + gap; const h0 = row[0].offsetHeight || 40;
        for (let t = 0; t < 40 && hit(x, y - h0 / 2, w, h0); t++) x += sd === "l" ? -8 : 8;       // не на кнопки ободка («Пропустить», компас…)
        x = Math.max(10, Math.min(W - 10 - w, x));
        row.forEach(e => { e.setAttribute("data-gs", sd); e.style.left = Math.round(x) + "px"; e.style.top = Math.round(y - e.offsetHeight / 2) + "px"; x += e.offsetWidth + 8 }) }) });
    if (brand) { brand.setAttribute("data-gs", "b"); brand.style.left = "18px"; brand.style.top = "16px" }
    let tx = W - 18; [...tools].reverse().forEach(e => { e.setAttribute("data-gs", "t"); tx -= e.offsetWidth; e.style.left = Math.round(tx) + "px"; e.style.top = "16px"; tx -= 8 });     // Заметки · Доска · Войти — правый верхний угол
    window.sdSideMenu = out; if (!wasOn) { try { document.dispatchEvent(new CustomEvent("gm:ring", { detail: RG })) } catch (e) { } ringLater(40, true, true) }      // нижняя панель ушла — круг перемеряем по всей высоте
  }
  const ringLater = (ms, force, keep) => { clearTimeout(rgT); rgT = setTimeout(() => ringFit(force, keep), ms == null ? 80 : ms) };
  addEventListener("resize", () => ringLater(120, true));
  document.addEventListener("mt:top", () => ringLater(30, true, true));
  window.sdRingFit = () => ringLater(30, true);
  document.addEventListener("focusout", () => setTimeout(() => { if (rgPend) ringFit(false, true) }, 30));
  if (window.ResizeObserver) new ResizeObserver(() => { if (!RG.on || rgBusy) return; const h = page.offsetHeight;      // содержимое заметно выросло / уменьшилось — подогнать в том же делении
    if (Math.abs(h - rgNat) > Math.max(14, rgNat * .06)) ringLater(160, false, true) }).observe(page);
  window.sdRing = RG;
  /* ---------- прогресс упражнения: всё ли заполнено ---------- */
  function prog(g) {
    if (HWT && window.hwx) { const h = window.hwx.prog(g.el, g.els); if (h) return h }      // 23.12: тест ДЗ — «✓» только сделанному (раньше пустой тест доходил до «11/11, часть пройдена»)
    if (g.kind === "memo" || g.oral) return { have: 0, need: 0 };
    const ex = g.el; let have = 0, need = 0;
    const lt = ltPlan(g); if (lt) { need += lt.U.length; have += lt.ans.filter(a => ltOn(lt.cells[a])).length }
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
      ltPaint(g); const mi = miOn(), more = mi || !!(g.cks && g.ck < g.cks.length - 1) || ltMore(g), nxt = mi || ltMore(g) || !more && !full && !S.done[cur]; ok.disabled = false; ok.classList.toggle("more", (more && (RG.on || !!g.mir || ltMore(g))) || nxt); ok.classList.toggle("nx", nxt);
      ok.querySelector(".sd-gm-okt").textContent = S.done[cur] ? "✓ " + T.did : "✓ " + T.done;
      ok.querySelector(".sd-gm-okn").textContent = !full && p.need ? `${p.have}/${p.need}` : "";
      { const ttl = (more || nxt ? T.more : S.done[cur] ? T.did : T.done) + (p.need ? ` · ${p.have}/${p.need}` : ""); ok.title = ttl; ok.setAttribute("aria-label", ttl);
        ok.querySelector(".sd-gm-okr .fg").setAttribute("stroke-dasharray", `${(160.2 * (p.need ? Math.min(1, p.have / p.need) : 1)).toFixed(1)} 161`) }
      ok.classList.toggle("ready", full && !S.done[cur]);
      bar.querySelector(".sd-gm-prev").disabled = cur === 0 && !(g.cks && g.ck > 0) && !(g.ltk > 0) && miNav(-1, true) !== true; navPaint();
      const d = Object.keys(S.done).filter(k => S.done[k] && +k < N).length;
      bar.querySelector(".sd-gm-arc").setAttribute("stroke-dasharray", `${(176 * d / N).toFixed(1)} 176`);
      bar.querySelector(".sd-gm-cnt").textContent = `${d}/${N}`;
      if (memoG) bar.querySelector(".sd-gm-memob").hidden = G[cur] === memoG;
    }, 60);
  }
  ["input", "click", "pointerup", "keyup"].forEach(ev => page.addEventListener(ev, upd, true));
  document.addEventListener("ia:change", upd); document.addEventListener("hwx:change", () => { upd(); if (HWT && RG.on && G[cur] && G[cur].el.querySelector("#spgo")) ringFit(true) });      // запись готова — появился плеер: заново вписать в круг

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

  /* ---------- 🧭 круговое меню ----------
     16.12 (просьба преподавателя): переходы «Часть N →», «📄 Лист», «Страница урока», «Мои уроки» в центре — сразу и всегда.
     Раньше через 0,38 с после открытия фокус вставал на текущее упражнение, и центр переключался на его описание — переходы пропадали до ухода мыши.
     Теперь при наведении на упражнение меняется только верх центра (название), кнопки переходов остаются. */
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
        <span class="sd-gm-cd">✓ ${esc(T.of(d, N))}</span></div>
        <div class="sd-gm-chov" hidden></div>
        <span class="sd-gm-cb">${navNext ? `<a class="sd-gm-nx" href="${esc(navNext.getAttribute("href"))}">${esc(txt(navNext))}</a>` : ""}<button type="button" class="sd-gm-sheet">${esc(T.sheet)}</button></span>
        <span class="sd-gm-cb sd-gm-cb2"><a class="sd-gm-lnk" href="index.html">${esc(RTX.page)}</a><a class="sd-gm-lnk" href="../../index.html#mylessons">${esc(RTX.mine)}</a></span></div>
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
      b.addEventListener("mouseenter", show); b.addEventListener("focus", () => { if (b.matches(":focus-visible")) show() });      // 16.12: фокус при открытии меню не прячет переходы в центре b.addEventListener("mouseleave", hide); b.addEventListener("blur", hide);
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
    if (e.key === "ArrowRight" && !e.altKey) { if (miOn()) return void miFwd(); if (cur < N - 1 && fwdTry()) { fwdMark(); go(cur + 1, 1) } } else if (e.key === "ArrowLeft" && !e.altKey) { if (miOn()) return void miBack(); if (cur > 0) go(cur - 1, -1) }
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
    if (endBox) return; const sg = HWT && G.find(g => g.el.contains(document.getElementById("send"))), M_ = sg ? N - 1 : N;      // 23.12: карточка «Отправить» — не упражнение
    const d = G.filter(g => S.done[g.i] && g !== sg).length, all = d >= M_, miss = G.filter(g => !S.done[g.i] && g !== sg);
    /* 16.12 (просьба преподавателя): на странице домашки окно «Часть пройдена» само ничего не отправляло — ученики думали, что сдали.
       Теперь в окне есть «📤 Отправить преподавателю»: нажимает ту же кнопку #send страницы (подпись ником, проверка sid) и показывает её ответ здесь. */
    const hw = document.getElementById("send"), hwMsg = document.getElementById("msg");
    const hwDone = !!(hw && hw.disabled && hwMsg && /✓/.test(hwMsg.textContent));
    const b = document.createElement("div"); b.className = "sd-gm-end";
    b.innerHTML = `<div class="sd-gm-eb"></div><div class="sd-gm-ec" role="dialog"><div class="sd-gm-ee">${all ? "🎉" : "🧭"}</div>
      <h3>${esc(all ? (sg ? (hwDone ? T.hwOk : T.hwFin) : T.fin) : T.finSome(d, M_))}</h3><p>${esc(partName)}</p>${hw ? `<p class="sd-gm-ehw">${esc(hwDone ? T.hwOk : T.hwRemind)}</p>` : ""}<div class="sd-gm-ebt">
      ${hw ? `<button type="button" class="sd-gm-e6 main"${hwDone ? " disabled" : ""}>${esc(hwDone ? T.hwOk : T.hwSend)}</button>` : ""}
      ${!all ? `<button type="button" class="sd-gm-e1${hw ? "" : " main"}">${esc(T.toSkipped(miss.length))}</button>` : ""}
      ${navNext ? `<a class="sd-gm-e2${all && !hw ? " main" : ""}" href="${esc(navNext.getAttribute("href"))}">${esc(txt(navNext))}</a>` : ""}
      ${navHome ? `<a class="sd-gm-e3" href="${esc(navHome.getAttribute("href"))}">${esc(T.lessonPage)}</a>` : ""}
      <button type="button" class="sd-gm-e4">🧭 ${esc(T.menu)}</button>${all && !sg ? `<button type="button" class="sd-gm-e5">↺ ${esc(T.again)}</button>` : ""}</div></div>`;
    document.body.appendChild(b); endBox = b; requestAnimationFrame(() => b.classList.add("in")); if (all) rain();
    b.querySelector(".sd-gm-eb").onclick = endClose;
    const e1 = b.querySelector(".sd-gm-e1"); if (e1) e1.onclick = () => { endClose(); go(miss[0].i) };
    b.querySelector(".sd-gm-e4").onclick = () => { endClose(); setTimeout(menuOpen, 120) };
    const e5 = b.querySelector(".sd-gm-e5"); if (e5) e5.onclick = () => { S.done = {}; save(); gmPush(); endClose(); render(0); window.scrollTo(0, 0) };
    const e6 = b.querySelector(".sd-gm-e6"); if (e6 && !hwDone) e6.onclick = () => hwGo(b, e6);
  }
  function hwGo(b, btn) {
    const hw = document.getElementById("send"), msg = document.getElementById("msg"), fb = document.getElementById("fallback"), err = document.getElementById("err");
    const note = b.querySelector(".sd-gm-ehw"); if (!hw) return;
    const toSend = () => { endClose(); const g = G.find(x => x.el.contains(hw)); if (g && g.i !== cur) go(g.i); setTimeout(() => { try { hw.scrollIntoView({ block: "center" }) } catch (e) { } }, 300) };
    btn.disabled = true; btn.textContent = T.hwBusy; if (note) note.textContent = T.hwBusy;
    if (!hw.disabled) hw.click();
    const t0 = Date.now();
    (function look() {
      if (!document.body.contains(b)) return;                        // окно закрыли — отправка идёт дальше сама
      const m = (msg && msg.textContent || "").trim(), bad = fb && !fb.hidden;
      if (hw.disabled && /✓/.test(m)) { btn.textContent = T.hwOk; if (note) note.textContent = m; return }
      if (bad || (!hw.disabled && Date.now() - t0 > 600)) {           // ошибка, или страница не начала отправку (нет имени и т. п.)
        if (bad) { if (note) note.textContent = [fb.querySelector(".hint") ? fb.querySelector(".hint").textContent : "", err ? err.textContent : ""].filter(Boolean).join(" ");
          btn.textContent = T.hwToSend; btn.disabled = false; btn.onclick = toSend; return }
        if (m) { if (note) note.textContent = m; btn.textContent = T.hwToSend; btn.disabled = false; btn.onclick = toSend; return }
      }
      if (Date.now() - t0 > 45000) { btn.textContent = T.hwToSend; btn.disabled = false; btn.onclick = toSend; return }
      setTimeout(look, 300);
    })();
  }
  function endClose() { if (!endBox) return; const b = endBox; endBox = null; b.classList.remove("in"); setTimeout(() => b.remove(), RM ? 0 : 220) }

  /* =================== механики упражнений =================== */
  const content = ex => [...ex.children].find(c => c.tagName === "DIV" && !c.classList.contains("side") && !c.classList.contains("lk-stkrow")) || ex;
  function enhance(g) {
    try { blAll() } catch (e) { }                    // до замера круга: пропуски размечены, варианты — своей строкой
    if (g.kind === "memo") { memoAnim(g.el); return }
    const ex = g.el;
    if (!ex._gmObs) {                 // ↺ и изменения собеседника перестраивают упражнение (interact.py) — механики ставим заново
      /* 14.12: в круге — сразу, в том же кадре (наблюдатель срабатывает до отрисовки): раньше через 60+60 мс, и на кадр были видны все пункты упражнения */
      ex._gmObs = new MutationObserver(() => { clearTimeout(ex._gmT);
        if (ON && G[cur] === g && RG.on && !rgBusy && Date.now() - (ex._gmNow || 0) > 250) { ex._gmNow = Date.now(); try { mech(g); ckReset(g); ringFit(true, true) } catch (e) { } return }
        ex._gmT = setTimeout(() => { if (ON && G[cur] === g) { mech(g); if (RG.on) { ckReset(g); ringLater(60, true, true) } } }, 60) });
      ex._gmObs.observe(ex, { childList: true });
    }
    mech(g);
  }
  /* 18.12 (скриншот преподавателя, en28 1.3): знак после пропуска («tiny [kitten], and…») не отрывается от него на новую строку —
     пропуск (inline-block) со своей подсказкой и знаком препинания — в одной обёртке без переноса (.gm-nw); подсказка и пропуск остаются соседями (.hint + .gap) */
  function glue(ex) {
    ex.querySelectorAll(".gap").forEach(gp => {
      if (gp.parentElement && gp.parentElement.classList.contains("gm-nw")) return;
      let t = gp.nextSibling; while (t && t.nodeType === 1 && t.matches(".sd-va-b")) t = t.nextSibling;
      if (!t || t.nodeType !== 3) return; const m = /^[,.;:!?…)»“”"'’]+/.exec(t.data); if (!m) return;
      let s0 = gp; for (let p = gp.previousSibling; p; p = p.previousSibling) { if ((p.nodeType === 3 && !p.data.trim()) || (p.nodeType === 1 && p.matches(".hint,.sn"))) s0 = p; else break }
      const w = document.createElement("span"); w.className = "gm-nw"; gp.parentNode.insertBefore(w, s0);
      for (let x = s0; x && x !== t;) { const nx = x.nextSibling; w.appendChild(x); x = nx }
      t.data = t.data.slice(m[0].length); w.appendChild(document.createTextNode(m[0]));
    });
  }
  function mech(g) {
    const ex = g.el, n = g.num;
    try { glue(ex) } catch (e) { }
    g.bkt = bkTxt(g); ex.classList.toggle("gm-bkt", g.bkt);
    try {
      if (ex.querySelector("img.collage")) mCollage(g);
      if (ex.querySelector(".match")) mMatch(g);
      if (n === "1.3") mRead(g);
      if (ex.querySelector(".ia-bank")) mBank(g);
      if (n === "2.2") mDeck(g);
      if (ex.querySelector(".ia-build")) mBricks(g);
      if (n === "2.7" || n === "3.1" || qaOld(ex)) mChat(g);      // 23.12: «Вопрос к ответу» под любым номером (DTZ и Goethe A2 — 2.6)
      if (ex.querySelector(".pic img") || picX(g)) mPic(g);
      /* 12.12: «Запиши себе» убрано по просьбе преподавателя (mRec остаётся в коде, не вызывается) */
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
  function bands(prof, k, size, pair) {         // полосы «есть рисунок» между пустыми промежутками фона
    let mx = 0; prof.forEach(v => { if (v > mx) mx = v }); if (!mx) return null;
    const t = mx * .06; let runs = [], s = -1;
    prof.forEach((v, i) => { if (v > t) { if (s < 0) s = i } else if (s >= 0) { runs.push([s, i]); s = -1 } }); if (s >= 0) runs.push([s, prof.length]);
    runs = runs.filter(r => r[1] - r[0] > size * .012);
    /* 21.12 (ЕПД B2+ · урок 4): под рисунком две строки подписи (слово + «Pl.: …») — по 3 полосы на ряд, и промежуток «подпись → следующий ряд»
       был не шире, чем «рисунок → подпись». Склейка по самому узкому промежутку соединяла ряды, сетка не находилась, ровная нарезка резала карточки
       (в карточке — низ соседнего ряда, без своей подписи). Теперь: если высоких полос (рисунков) ровно k, низкие полосы (строки подписи, сколько бы их ни было)
       приклеиваются к своему рисунку — снизу, а если подписи стоят над рисунками, то сверху. */
    if (pair && runs.length > k) {
      const mL = Math.max(...runs.map(r => r[1] - r[0])), tall = runs.map(r => r[1] - r[0] > mL * .4);
      if (tall.filter(Boolean).length === k) {
        const out = [];
        if (tall[0]) runs.forEach((r, i) => { if (tall[i]) out.push(r.slice()); else out[out.length - 1][1] = r[1] });
        else { let st = null; runs.forEach((r, i) => { if (st === null) st = r[0]; if (tall[i]) { out.push([st, r[1]]); st = null } });
          if (st !== null && out.length) out[out.length - 1][1] = runs[runs.length - 1][1] }
        runs = out;
      }
    }
    /* 15.12: «картинка — подпись» чередуются (2k полос, каждая подпись заметно ниже картинки над ней) — подпись приклеивается к своей картинке,
       а не к следующей: промежутки там по 1–2 px, и склейка по самому узкому промежутку путала ряды (Goethe B2 · Kultur & Reisen) */
    if (pair && runs.length === 2 * k && runs.every((r, i) => i % 2 || r[1] - r[0] > (runs[i + 1][1] - runs[i + 1][0]) * 1.8))
      runs = runs.filter((r, i) => !(i % 2)).map((r, j) => [r[0], runs[2 * j + 1][1]]);
    while (runs.length > k) { let bi = 0, bg = 1e9; for (let i = 0; i < runs.length - 1; i++) { const gp = runs[i + 1][0] - runs[i][1]; if (gp < bg) { bg = gp; bi = i } } runs.splice(bi, 2, [runs[bi][0], runs[bi + 1][1]]) }
    if (runs.length !== k) return null;
    const len = runs.map(r => r[1] - r[0]), avg = len.reduce((a, b) => a + b, 0) / k; if (len.some(l => l < avg * .6 || l > avg * 1.5)) return null;
    return runs.map(r => [Math.max(0, r[0] - size * .004) / size, Math.min(size, r[1] + size * .004) / size]);
  }
  /* 15.12 (урок Goethe A2 · 3): генератор нарисовал над сеткой заголовок «Wortschatz: Feste und Feiern (5 × 3)» — он считался лишним рядом,
     сетка не находилась, ровная нарезка начиналась с заголовка, и в карточках первого ряда были куски надписи. Теперь заголовок над сеткой
     (первая полоса — низкая, не линия, выше четверти листа; за ней пустой промежуток и высокий ряд миниатюр) отбрасывается до поиска рядов и столбцов,
     ровная нарезка — тоже ниже него. */
  function headCut(rp, W, H) {
    let mx = 0; rp.forEach(v => { if (v > mx) mx = v }); if (!mx) return 0;
    const t = mx * .06, rr = []; let s = -1;
    rp.forEach((v, i) => { if (v > t) { if (s < 0) s = i } else if (s >= 0) { rr.push([s, i]); s = -1 } }); if (s >= 0) rr.push([s, rp.length]);
    const R = rr.filter(r => r[1] - r[0] > H * .012); if (R.length < 2) return 0;
    const [a, b] = R, ah = a[1] - a[0]; let dens = 0; for (let y = a[0]; y < a[1]; y++) dens += rp[y]; dens /= ah * W;
    return ah < H * .13 && dens < .5 && a[1] < H * .25 && b[1] - b[0] > H * .12 ? Math.round((a[1] + b[0]) / 2) : 0;
  }
  function detectGrid(im, cols, rows) {
    try {
      const W = 480, H = Math.max(1, Math.round(im.naturalHeight * W / im.naturalWidth)), c = document.createElement("canvas"); c.width = W; c.height = H;
      const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(im, 0, 0, W, H); const d = x.getImageData(0, 0, W, H).data;
      const br = [], bgc = [], bb = []; for (let i = 0; i < W; i += 4) [1, H - 2].forEach(y => { const o = (y * W + i) * 4; br.push(d[o]); bgc.push(d[o + 1]); bb.push(d[o + 2]) });
      for (let y = 0; y < H; y += 4) [1, W - 2].forEach(i => { const o = (y * W + i) * 4; br.push(d[o]); bgc.push(d[o + 1]); bb.push(d[o + 2]) });
      const med = a => a.sort((p, q) => p - q)[a.length >> 1], R = med(br), Gc = med(bgc), B = med(bb);
      const ink = (i, y) => { const o = (y * W + i) * 4; return Math.abs(d[o] - R) + Math.abs(d[o + 1] - Gc) + Math.abs(d[o + 2] - B) > 70 };
      const rp = new Float32Array(H); for (let y = 0; y < H; y++) for (let i = 0; i < W; i++) if (ink(i, y)) rp[y]++;
      const top = headCut(rp, W, H); for (let y = 0; y < top; y++) rp[y] = 0;
      const cp = new Float32Array(W); for (let y = top; y < H; y++) for (let i = 0; i < W; i++) if (ink(i, y)) cp[i]++;
      return { X: bands(cp, cols, W), Y: bands(rp, rows, H, true), top: top / H };
    } catch (e) { return null }
  }
  async function mCollage(g) {
    const ex = g.el, im = ex.querySelector("img.collage"), box = content(ex);
    if (ex.querySelector(".sd-gm-flip")) { if (ex._gmFlip) ex._gmFlip(); return }
    if (!im || ex._gmCol) return; ex._gmCol = 1;
    let words = colWords(await meta()); await imgReady(im); ex._gmCol = 0;
    if (!words.length) {      /* 13.12: нет списка слов в meta.json (ЕПД, MSA…) — слова из подписи коллажа (alt «Коллаж: w1, w2, …»), чтобы коллаж везде был карточками */
      const a = String(im.getAttribute("alt") || "").replace(/^[^:]*:\s*/, "");
      /* 21.12 (ЕПД B2+ · урок 4): в подписи коллажа стояли формы мн. ч. («der Abfall, Abfälle», «die Verpackung, -en», «der Verbraucher, - · die Verbraucherin»),
         запятые давали лишние «слова» («-en», «-», «Abfälle»): слов стало 23, рядов — 5 вместо 3, и каждая карточка резалась пополам.
         Обрывки мн. ч. и пометки («-en», «¨-e», «Pl.», «ohne Pl.») выбрасываем; если слов всё равно больше 15 (больше, чем клеток коллажа), подписи не верим —
         слова берутся из списка «На сайт» (meta.words2, ниже). */
      let L_ = a.split(/\s*[,;·]\s*/).map(x => x.trim()).filter(x => x && /^\p{L}/u.test(x) && !/^(Pl\.?|ohne Pl)/i.test(x));
      if (L_.length > 15) L_ = [];
      if (L_.length >= 4) words = L_.map(w => ({ w, tr: "", ex: "" }));
      /* 14.12: на обороте был пустой перевод — берём из meta.words2 (uk/ru).
         15.12 (просьба преподавателя): перевод слов — только из ключей урока, словарь сайта (siteSX.trLook) здесь больше не спрашиваем */
      if (words.length) { const M = await meta(), L = lang(), w2 = M && Array.isArray(M.words2) ? M.words2 : [];
        words.forEach(W => { const k = clean(W.w).toLowerCase(), o = w2.find(x => clean(x.w).toLowerCase() === k); if (o) W.tr = o[L] || o[M.lang || "ru"] || "" }) }
    }
    if (!words.length) {      /* 16.12 (урок «Am Flughafen · 13»): «Словарь коллажа» не попал в meta.words, а в подписи коллажа нет списка слов — коллаж оставался
                                 целой картинкой. Берём слова из списка «На сайт» (meta.words2: сначала 15 слов коллажа по порядку, потом второй ярус) без слов второго яруса */
      const M = await meta(), L = lang(), w2 = M && Array.isArray(M.words2) ? M.words2 : [];
      const sec = new Set((M && Array.isArray(M.words) ? M.words : []).filter(x => x.k === "s").map(x => clean(x.w).toLowerCase()));
      const L2 = w2.filter(x => x && x.w && !sec.has(clean(x.w).toLowerCase())).slice(0, 15);
      if (L2.length >= 4) words = L2.map(x => ({ w: x.w, tr: x[L] || x[(M && M.lang) || "ru"] || "", ex: "" }));
    }
    if (!words.length || ex.querySelector(".sd-gm-flip") || !im.naturalWidth) return;
    const cols = 5, rows = Math.ceil(words.length / cols), n = Math.min(words.length, cols * rows);
    const dg = detectGrid(im, cols, rows) || {}, t0 = dg.top || 0;      // 15.12: ровная нарезка — ниже заголовка над сеткой
    const gr = { X: dg.X || [...Array(cols)].map((_, i) => [i / cols, (i + 1) / cols]), Y: dg.Y || [...Array(rows)].map((_, i) => [t0 + i * (1 - t0) / rows, t0 + (i + 1) * (1 - t0) / rows]) };
    const wrap = document.createElement("div"); wrap.className = "sd-gm-flip"; wrap.style.setProperty("--gm-src", `url("${im.src}")`);
    let html = `<div class="sd-gm-fbar"><span>${esc(T.flipHint)}</span><button type="button" class="sd-gm-fall">🔄 ${esc(T.flipAll)}</button></div><div class="sd-gm-fg">`;
    for (let i = 0; i < n; i++) {
      const c = i % cols, r = Math.floor(i / cols), [x0, x1] = gr.X[c], [y0, y1] = gr.Y[r], w = x1 - x0, h = y1 - y0, W = words[i];
      const ar = (w * im.naturalWidth) / (h * im.naturalHeight);
      const bp = `${(w >= 1 ? 0 : x0 / (1 - w) * 100).toFixed(3)}% ${(h >= 1 ? 0 : y0 / (1 - h) * 100).toFixed(3)}%`, bs = `${(100 / w).toFixed(3)}% ${(100 / h).toFixed(3)}%`;
      html += `<button type="button" class="sd-gm-fc" style="--d:${i};aspect-ratio:${ar.toFixed(3)}" aria-pressed="false" aria-label="${esc(clean(W.w))}"><span class="sd-gm-fi">` +
        `<span class="sd-gm-ff" style="background-size:${bs};background-position:${bp}"></span>` +
        `<span class="sd-gm-fb"><b lang="de">${esc(W.w.replace(/\s*\(nur Plural\)/, "").replace(/\s+\/\S[^\/]*\//, "") /* 25.12: без транскрипции */)}</b><i>${esc(W.tr)}</i>${W.ex ? `<span lang="de">${esc(W.ex)}</span>` : ""}</span></span>` +
        `<span class="sd-gm-fcap" lang="de" aria-hidden="true">${esc(W.w.replace(/\s*\(nur Plural\)/, ""))}</span></button>`;
    }
    wrap.innerHTML = html + `</div>`;
    const host = im.closest(".it");      // 13.12: карточки — рядом с блоком коллажа (.it прячется), а не внутри него: в ЕПД .it — прямой ребёнок упражнения
    if (host && ex.contains(host)) host.after(wrap); else box.appendChild(wrap); ex.classList.add("gm-cards");
    const fs = [...wrap.querySelectorAll(".sd-gm-fc")], fstore = () => { S.flip = fs.map((b, i) => b.getAttribute("aria-pressed") === "true" ? i : -1).filter(i => i >= 0); save(); gmPush() };
    fs.forEach((b, i) => { b.setAttribute("aria-pressed", (S.flip || []).includes(i)); b.onclick = () => { b.setAttribute("aria-pressed", b.getAttribute("aria-pressed") !== "true"); fstore() } });
    wrap.querySelector(".sd-gm-fall").onclick = () => { const on = fs.some(b => b.getAttribute("aria-pressed") !== "true");
      fs.forEach((b, i) => setTimeout(() => b.setAttribute("aria-pressed", on), RM ? 0 : i * 45)); setTimeout(fstore, RM ? 0 : fs.length * 45 + 20) };
    ex._gmFlip = () => fs.forEach((b, i) => b.setAttribute("aria-pressed", (S.flip || []).includes(i)));
    try { if (window.sdMind && window.sdMind.build) window.sdMind.build() } catch (e) { }      // 25.12: тест — сразу с карточками, без кадра «обычной раскладки»
    if ((RG.on || miOn()) && G[cur] === g) { ckReset(g); ringFit(true) }          // ⭕ карточки появились позже (картинка грузится) — теперь делим на куски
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
        L.forEach(l => { const c = l.style.getPropertyValue("--ia-bd"), r = Rr.find(x => x.style.getPropertyValue("--ia-bd") === c); if (!r || !l.offsetParent || !r.offsetParent) return;
          const cb = l.nextElementSibling && l.nextElementSibling.classList.contains("cb") && getComputedStyle(l.nextElementSibling).visibility !== "hidden" ? l.nextElementSibling : l /* 15.12: квадратик в круге спрятан — нитка от самого варианта */, a = cb.getBoundingClientRect(), b = r.getBoundingClientRect(), x1 = a.right - R.left + 1, y1 = a.top + a.height / 2 - R.top, x2 = b.left - R.left + 2, y2 = b.top + b.height / 2 - R.top, k = txt(l).slice(0, 20) + ">" + txt(r).slice(0, 20), dx = Math.max(24, (x2 - x1) * .5);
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
    /* 17.12 (просьба преподавателя): зелёная подсветка верного варианта. Верность — по ключу check.json: site.js (pkPaint) ставит пункту sd-pk-ok / sd-pk-bad.
       Верно — карточка и кнопка зелёные, через 0,7 с карточка улетает; неверно — карточка красная и вздрагивает, нажатая кнопка красная, верная — зелёная,
       карточка остаётся, пока не нажат верный вариант. Ключа нет — как раньше: карточка сразу улетает. Неверно отвеченные пункты колода показывает снова. */
    const verdict = p => p.classList.contains("sd-pk-ok") ? "ok" : p.classList.contains("sd-pk-bad") ? "bad" : "";
    const solved = p => p.classList.contains("sd-pk") ? p.classList.contains("sd-pk-ok") : answered(p);
    const first = () => items.findIndex(p => !solved(p));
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
        `<div class="sd-gm-dbt"><button type="button" class="sd-gm-db l${on === 1 ? " on" : ""}">← ${esc(txt(opts[1]))}</button><span class="sd-gm-ddots">${items.map((q, j) => `<i class="${answered(q) ? "a" + (verdict(q) ? " " + verdict(q) : "") : ""}${j === i ? " c" : ""}"></i>`).join("")}</span><button type="button" class="sd-gm-db r${on === 0 ? " on" : ""}">${esc(txt(opts[0]))} →</button></div>`;
      dk.querySelector(".sd-gm-dh").textContent = T.swipe;           // span/p внутри .ex: служебная строка, без номера — пометкам не мешает
      const card = dk.querySelector(".sd-gm-dcard");
      const bL = dk.querySelector(".sd-gm-db.l"), bR = dk.querySelector(".sd-gm-db.r"), btnOf = j => j === 0 ? bR : bL;
      function paint() {                       // цвет карточки, кнопок и точки текущего пункта — из пометки site.js
        const v = verdict(p), on_ = opts.findIndex(o => o.classList.contains("on"));
        card.classList.toggle("ok", v === "ok"); card.classList.toggle("bad", v === "bad");
        [bR, bL].forEach((b, j) => { b.classList.toggle("ok", (v === "ok" && on_ === j) || (v === "bad" && on_ >= 0 && on_ !== j)); b.classList.toggle("bad", v === "bad" && on_ === j) });
        const dt = dk.querySelectorAll(".sd-gm-ddots i")[i]; if (dt) { dt.classList.toggle("a", on_ >= 0); dt.classList.toggle("ok", v === "ok"); dt.classList.toggle("bad", v === "bad") }
        return v;
      }
      let busy = false;
      function judge(j) {                      // после выбора: pkPaint (site.js) красит пункт в setTimeout 0 — ждём его
        busy = true;
        setTimeout(() => { busy = false; if (!card.isConnected) return; const v = paint();
          if (v === "bad") { card.style.transition = RM ? "none" : "transform .25s"; card.style.transform = ""; card.classList.remove("fx-shake"); void card.offsetWidth; if (!RM) card.classList.add("fx-shake"); upd(); return }
          if (v === "ok") { card.style.transition = RM ? "none" : "transform .25s"; card.style.transform = ""; setTimeout(() => { if (card.isConnected) fly(j === 0 ? 1 : -1) }, RM ? 300 : 700); return }
          fly(j === 0 ? 1 : -1) }, 60);
      }
      const answer = j => { if (busy) return; if (!opts[j].classList.contains("on")) opts[j].click(); judge(j) };
      function fly(dir) {
        card.style.transition = RM ? "none" : "transform .32s ease-in, opacity .32s"; card.style.transform = `translateX(${dir * 140}%) rotate(${dir * 18}deg)`; card.style.opacity = "0";
        setTimeout(() => { const nx = items.findIndex((q, j) => j > i && !solved(q)); dk._i = nx >= 0 ? nx : first(); if (dk._i < 0) dk._i = -1; show(); upd() }, RM ? 0 : 300);
      }
      paint();
      bL.onclick = () => answer(1); bR.onclick = () => answer(0);
      dk.querySelector(".sd-gm-dbt").insertBefore(vb, dk.querySelector(".sd-gm-db.r"));
      vb.onclick = () => { const d = vDescOf(p); if (!d) return; vRun(d, { out: dk.querySelector(".sd-gm-dh"), btn: vb }).then(r => { if (r && r.j >= 0) setTimeout(() => { if (card.isConnected && !busy) judge(r.j) }, 900) }) };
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
  /* 23.12 (преподаватель: «много ненужных знаков — и мало интерактива», dtz6 2.6): старая разметка «слова / слова → · — поле · — ответ» — тоже мессенджером, под любым номером;
     «→» и « / » в опорных словах скрыты (в тексте остаются — для печати и ключа) */
  const qaOld = ex => { const P = [...ex.querySelectorAll(".it>p")]; return P.length > 1 && P.every(p => p.querySelector(":scope>br") && p.querySelector(":scope>.gap.l") && /^\s*(?:\d+\.)?[^—]*→\s*—/.test(p.textContent.replace(/\s+/g, " "))) };
  const kwTidy = k => [...k.childNodes].forEach(nd => { if (nd.nodeType !== 3) return; const F = document.createDocumentFragment();
    nd.data.split(/(\s+\/\s+|\s*→\s*$)/).forEach(x => { if (!x) return; if (/^\s+\/\s+$|→/.test(x)) { const i = document.createElement("i"); i.className = "sd-gm-kx"; i.textContent = x; F.appendChild(i) } else F.appendChild(document.createTextNode(x)) }); nd.replaceWith(F) });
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
        else if (/→\s*$/.test(t)) { const k = document.createElement("span"); k.className = "sd-gm-kw"; l.forEach(nd => { if (nd !== num) k.appendChild(nd) }); kwTidy(k); out.appendChild(k) }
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

  /* --- 3.4 картинка: стоит неподвижно (28.12.2026, преподаватель: «сделай её статической»). Раньше «камера» ездила по ней (scale до 1,22), замер круга видел край картинки за кругом: окна видео уходили наверх, круг мигал — не возвращать движение --- */
  /* 18.12 (просьба преподавателя): «Расскажи по картинке» в говорении — в круге сразу картинка (вместо текста пунктов), наводящие вопросы — под 💡.
     Копия картинки — .gm-picin в начале упражнения (видна только в круге); пункты .it в круге скрыты (CSS gm-picx), в куски и линзу не идут. */
  const picX = g => !!g && g.kind !== "memo" && secShort(g) === RTX.speak && !/^3\.11$/.test(g.num) && g.els.some(e => (e.matches(".pic") ? e : e.querySelector(".pic")) && (e.matches(".pic") ? e : e.querySelector(".pic")).querySelector("img,svg"))
    && /🖼|картин|bild|picture/i.test(txt(g.el.querySelector("h2,h3") || g.el) + " " + txt(g.el.querySelector(".task") || g.el)) && !!g.el.querySelector(".it .n,.it p,.it li");
  function mPicX(g) {
    const ex = g.el; if (ex.querySelector(".gm-picin")) return;
    const src = g.els.map(e => e.matches(".pic") ? e : e.querySelector(".pic")).find(x => x && x.querySelector("img,svg")); if (!src) return;
    const k = document.createElement("div"); k.className = "gm-picin"; const im = src.querySelector("img,svg").cloneNode(true); im.removeAttribute("style"); k.appendChild(im);
    const it = ex.querySelector(".it"), host = it ? it.parentElement : content(ex); host.insertBefore(k, it && it.parentElement === host ? (src.parentElement === host ? src : it) : host.firstChild);
    ex.classList.add("gm-picx");
  }
  function mPic(g) {
    if (picX(g)) mPicX(g);
    g.el.querySelectorAll(".pic img,.gm-picin img").forEach(im => {
      if (im.parentElement.classList.contains("sd-gm-kb")) return;
      const w = document.createElement("span"); w.className = "sd-gm-kb"; im.parentElement.insertBefore(w, im); w.appendChild(im);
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
        const ag = khTL() === "en" ? ["not at all", "totally"] : ["gar nicht", "völlig"];      // 24.12: надписи — на изучаемом языке
        gg.innerHTML = `<span class="sd-gm-ge">${esc(ag[0])}</span><span class="sd-gm-gt"><span class="sd-gm-gf"></span>${opts.map((o, i) => `<button type="button" class="sd-gm-gs" data-j="${i}">${i + 1}</button>`).join("")}</span><span class="sd-gm-gb"></span><span class="sd-gm-ge">${esc(ag[1])}</span>`;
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
        `<span class="sd-sd-side">👉 ${esc(T.side)}: <b>${esc(mine === "pro" ? T.pro : T.con)}</b></span>`;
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
  let gmT = 0; var MYID = Math.random().toString(36).slice(2, 9);
  /* 30.12 (преподаватель, be24_U14 1.3: «текст делится по одному предложению на страницу»): раньше экраны запоминали САМОЕ мелкое деление за всё время (piMin только рос):
     окно ученика на секунду стало меньше — и текст до конца урока резался по абзацу у обоих, даже когда место вернулось. Теперь в состоянии — своё деление экрана СЕЙЧАС (cn).
     Преподаватель берёт самое мелкое из нужных ученикам, ученик — то, что показано у преподавателя (cp); места стало больше — страницы снова крупные. */
  function peerNeed(g, st) {
    const cp = +st.cp || 0; if (typeof st.cn !== "number") return cp > 0 ? Math.max(g.piMin || 0, cp) : g.piMin || 0;      // старая версия у собеседника
    if (ROLE !== "t") return st.rl === "t" ? (st.rg === 1 ? cp : 0) : g.piMin || 0;
    const D = g.nd || (g.nd = {}), now = Date.now(); D[String(st.id || "").slice(0, 12)] = [Math.max(0, Math.min(40, st.cn | 0)), now];
    Object.keys(D).forEach(k => { if (now - D[k][1] > 180000) delete D[k] }); return Math.max(0, ...Object.values(D).map(x => x[0]));
  }
  function gmPush(force) {
    if (!GAME_OK || (!force && Date.now() < QUIET)) return;
    /* 16.12: во время своей анимации смены упражнения (busy) не слать — номер перехода уже новый, а cur ещё старый: собеседник вернулся бы назад */
    clearTimeout(gmT); const fire = () => { if (busy) { gmT = setTimeout(fire, 120); return } try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { st: { pv: PV, ns: NS, on: ON, cur, ck: (G[cur] && G[cur].ck) || 0, cp: (G[cur] && G[cur].pi) || 0, cn: RG.on && G[cur] && !G[cur].fx ? G[cur].own || 0 : 0, rl: ROLE, id: MYID, au: unitAt(G[cur]), rg: RG.on ? 1 : 0, an: anchorNow(), pl: plOf(G[cur]), nu: G[cur] && G[cur].ckK ? G[cur].ckK.U.length : 0, mr: G[cur] && G[cur].mir ? 1 : 0, fx: G[cur] && G[cur].ckK && !G[cur].mir && RG.on && fxCan(G[cur], G[cur].ckK) ? (G[cur].fx ? 1 : 0) : -1, done: S.done, said: S.said, flip: S.flip || [], dk: S.dk || {}, t: Date.now() } } })) } catch (e) { window.__gmErr = String(e && e.stack || e).slice(0, 400) } }; gmT = setTimeout(fire, force ? 0 : 80);
  }
  /* 14.12: «где я в упражнении» для экрана БЕЗ круга (телефон, маленькое окно): номер пропуска (fg) и пункта p/li/tr (fp) — одинаковы на обоих экранах.
     Раньше такой экран слал только ck: 0 — у собеседника в круге страница возвращалась к первому пункту, а куда ученик ушёл, не было видно. */
  let anLast = null;
  const anList = g => [...g.el.querySelectorAll("p,li,tr")].filter(x => !x.closest(".sd-gm-pop,.lk-stks,.dc-layer"));
  function anchorOf(g, el) {
    if (Array.isArray(el)) el = el[0]; if (!g || !el || !el.nodeType || !g.el.contains(el)) return null;
    const gaps = [...g.el.querySelectorAll(".gap.ia-w")], gp = el.matches && el.matches(".gap.ia-w") ? el : (el.querySelector && el.querySelector(".gap.ia-w"));
    const it = el.closest && el.closest("p,li,tr"), ps = anList(g);
    return { fg: gp ? gaps.indexOf(gp) : -1, fp: it ? ps.indexOf(it) : (el.querySelector ? ps.indexOf(el.querySelector("p,li,tr")) : -1) };
  }
  function anchorEl(g, a) {
    if (!g || !a || typeof a !== "object") return null;
    if (Number.isInteger(a.fg) && a.fg >= 0) { const x = g.el.querySelectorAll(".gap.ia-w")[a.fg]; if (x) return x }
    if (Number.isInteger(a.fp) && a.fp >= 0) return anList(g)[a.fp] || null; return null;
  }
  function anchorNow() { const g = G[cur]; if (!g) return null;
    if (RG.on || (g.mir && g.cks)) return g.cks && g.cks[g.ck] ? anchorOf(g, g.cks[g.ck][0]) : null;
    return anLast && anLast.g === g ? anLast.a : null }
  ["focusin", "pointerdown"].forEach(ev => document.addEventListener(ev, e => { const g = G[cur]; if (!ON || RG.on || !g || !g.el.contains(e.target)) return;
    const t = e.target.closest(".gap.ia-w,p,li,tr"); if (!t || !g.el.contains(t)) return; const a = anchorOf(g, t); if (!a || (a.fg < 0 && a.fp < 0)) return;
    if (anLast && anLast.g === g && anLast.a.fg === a.fg && anLast.a.fp === a.fp) return; anLast = { g, a }; gmPush(true) }, true));
  /* 15.12 (просьба преподавателя: «ученик видел не то, что я»): экран БЕЗ круга (планшет или телефон «стоя», окно ниже 600 px) в видеоуроке
     показывал всё упражнение целиком, а у собеседника в круге — один пункт (сцена) или страницу из 2–3 пунктов. Теперь экран с кругом шлёт своё деление
     (pl — номера первых единиц кусков, nu — сколько единиц), и экран без круга показывает в карточке ровно тот же кусок; ‹ › и «Дальше» листают куски
     у обоих. Пары (match) и карточки — как раньше, целиком. Разметка не совпала (другое число единиц) — как раньше: прокрутка к пункту и подсветка. */
  function plOf(g) {
    if (!RG.on || !g || !g.cks || !g.ckK || g.ckK.kind === "fc") return null;
    const U = g.ckK.U, a = g.cks.map(ch => U.findIndex(u => ukU(u) === ukU(ch[0]))); return a.every(i => i >= 0) ? a : null;
  }
  function mirSet(g, st) {
    const pl = Array.isArray(st.pl) ? st.pl : null;
    if (!(IN_MEET && ON && !RG.on && st.rg === 1 && pl && pl.length >= 2 && pl.length <= 80)) return mirOff(g);
    const K = ckSeen(g, ckUnits(g)); if (!K || K.kind === "fc" || K.U.length !== +st.nu) return mirOff(g);
    if (pl[0] !== 0 || pl.some((x, i) => !Number.isInteger(x) || x >= K.U.length || (i && x <= pl[i - 1]))) return mirOff(g);
    const P = pl.map((a, i) => K.U.slice(a, i + 1 < pl.length ? pl[i + 1] : K.U.length)), au = Number.isInteger(st.au) && st.au >= 0 ? st.au : 0;
    let k = P.findIndex(ch => ch.some(u => ukU(u) === ukU(K.U[Math.min(au, K.U.length - 1)]))); if (k < 0) k = 0;
    g.mir = { P }; g.ckK = K; g.cks = P; g.ck = k; S.ck = S.ck || {}; S.ck[cur] = k; save(); mirApply(g); upd(); return true;
  }
  function mirApply(g) {
    if (!g.mir) return; document.documentElement.classList.add("gm-mir");
    g.el.querySelectorAll(".gm-ck-off").forEach(x => x.classList.remove("gm-ck-off"));
    if (g.ckK && g.ckK.kind === "match") { mChunk(g, g.ckK, g.mir.P, 0); const mm = g.el.querySelector(".match"); if (mm && mm._gmDraw) setTimeout(mm._gmDraw, 30) }      // 15.12: пары — те же 4 + 4, что у собеседника в круге
    else g.mir.P.forEach((ch, k) => ch.forEach(u => (Array.isArray(u) ? u : [u]).forEach(x => x && x.classList && x.classList.toggle("gm-ck-off", k !== g.ck))));
    let m = head.querySelector(".sd-gm-mp"); if (!m) { m = document.createElement("span"); m.className = "sd-gm-mp"; head.appendChild(m) }
    m.textContent = `${FXT.item} ${g.ck + 1} / ${g.mir.P.length}`; ltPaint(g);
  }
  function mirOff(g) {
    if (!g || !g.mir) return false; g.mir = null; g.el.querySelectorAll(".gm-ck-off").forEach(x => x.classList.remove("gm-ck-off")); g.el.querySelectorAll(".gm-mL,.gm-mC,.gm-mR").forEach(x => x.classList.remove("gm-mL", "gm-mC", "gm-mR"));
    if (!RG.on) g.cks = null; ltPaint(g); document.documentElement.classList.remove("gm-mir"); const m = head.querySelector(".sd-gm-mp"); if (m) m.remove(); upd(); return false;
  }
  const okMap = o => { const r = {}; if (o && typeof o === "object" && !Array.isArray(o)) Object.keys(o).slice(0, 200).forEach(k => { if (/^[\w.]{1,12}$/.test(k) && (typeof o[k] === "number" || o[k] === 1 || o[k] === true)) r[k] = o[k] }); return r };
  function applySt(st, ordered) {
    if (!st || typeof st !== "object" || !GAME_OK) return;
    if (!ordered && st.ns != null && Number.isFinite(+st.ns)) { const ns = +st.ns;      // 16.12: порядок переходов (см. NS)
      if (ns < NS) { gmPush(true); return }
      if (ns === NS && ROLE === "t" && Number.isInteger(st.cur) && st.cur !== cur && !!st.on === ON) { gmPush(true); return }
      if (ns > NS && fwdAhead(st)) fwdMark();      // 19.12: собеседник шагнул вперёд — мой «Далі» сразу за ним не перескочит ещё на шаг
      NS = ns }
    /* идёт своя анимация смены упражнения — применить после неё (раньше переход собеседника терялся); порядок уже проверен — второй раз не проверять */
    if (busy) { pendSt = st; clearTimeout(pendT); const wt = () => { if (busy) { pendT = setTimeout(wt, 90); return } const x = pendSt; pendSt = null; if (x) applySt(x, true) }; pendT = setTimeout(wt, 90); return }      // 16.12: идёт своя анимация смены упражнения — применить после неё (раньше переход собеседника терялся)
    QUIET = Date.now() + 700;
    if (JSON.stringify(Array.isArray(st.flip) ? st.flip : []) !== JSON.stringify(S.flip || []) || JSON.stringify(okMap(st.said)) !== JSON.stringify(S.said || {})) fwdAct();      // собеседник работает (карточки, 🎤)
    S.done = okMap(st.done); S.said = okMap(st.said); S.flip = Array.isArray(st.flip) ? st.flip.filter(x => Number.isInteger(x)).slice(0, 40) : []; S.dk = okMap(st.dk); save();
    const c = Number.isInteger(st.cur) && st.cur >= 0 && st.cur < N ? st.cur : cur;
    const ck = Number.isInteger(st.ck) && st.ck >= 0 && st.ck < 40 ? st.ck : 0; S.ck = S.ck || {}; S.ck[c] = ck; save();
    if (!!st.on !== ON) { cur = c; stAfter = st.on ? st : null; setMode(!!st.on, true) }
    else if (ON && c !== cur) { stAfter = st; NAV_R++; try { go(c) } finally { NAV_R-- } }      // упражнение сменится с анимацией — место и режим выровняем после неё (render)
    else alignSt(st);
  }
  function fwdAhead(st) {          // состояние собеседника — дальше моего места?
    const c = st.cur; if (!Number.isInteger(c) || !!st.on !== ON) return false; if (c !== cur) return c > cur;
    const g = G[cur], a = unitAt(g); if (Number.isInteger(st.au) && st.au >= 0 && a >= 0) return st.au > a;
    return (+st.ck || 0) > ((g && g.ck) || 0);
  }
  let stAfter = null;
  var peerSt = null;      // последнее состояние собеседника (var: ringFitDo может сработать раньше)
  function alignSt(st) {
    const ck = Number.isInteger(st.ck) && st.ck >= 0 && st.ck < 40 ? st.ck : 0;
    { if (ON && G[cur]) { mech(G[cur]); const g = G[cur], cp = +st.cp || 0, au = Number.isInteger(st.au) ? st.au : -1;
      /* сцена / список — как у собеседника (иначе один видит пункт, другой — три, и страницы «прыгают») */
      if (RG.on && g.ckK && (st.fx === 0 || st.fx === 1) && fxCan(g, g.ckK) && !!st.fx !== !!g.fx) { LSs("sd_fx", st.fx ? "1" : "0"); fxOut(); ckReset(g); g.pi = null; g.piMin = 0; ringFit(true) }
      if (!g.fx) { g.piMin = peerNeed(g, st);      // 15.12: запоминаем всегда — и после смены страницы деление не станет крупнее, чем нужно собеседнику
        if (RG.on && g.ckO) { const to = Math.min(g.ckO.length - 1, Math.max(g.own || 0, g.piMin)); if (to > (g.pi || 0)) ringFit(true); else if (to < (g.pi || 0)) ringFit(false) } }      // деление — по более мелкому из двух экранов; 30.12: у обоих снова есть место — крупнее (пока пишут — потом)
      let k2 = au >= 0 ? ckOfUnit(g, au) : -1; if (k2 < 0 && cp === (g.pi || 0) && st.rg !== 0) k2 = ck;
      if (st.rg === 0) { k2 = -1; const ae = anchorEl(g, st.an);      // у собеседника нет круга (телефон, маленькое окно) — идём к пункту, где он сейчас
        if (ae && g.cks) k2 = g.cks.findIndex(ch => ch.some(u => (Array.isArray(u) ? u : [u]).some(x => x && x.contains && x.contains(ae)))) }
      const mir = !RG.on && mirSet(g, st);
      if (!RG.on && !mir && st.rg === 1 && st.an) { const ae = anchorEl(G[cur], st.an), a = document.activeElement;      // у меня нет круга: показать пункт, который у собеседника в круге
        if (ae && !(a && G[cur].el.contains(a) && (a.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)))) { const it = ae.closest("p,li,tr") || ae;
          try { it.scrollIntoView({ block: "center", behavior: RM ? "auto" : "smooth" }) } catch (e) { } it.classList.remove("gm-peer"); void it.offsetWidth; it.classList.add("gm-peer"); setTimeout(() => it.classList.remove("gm-peer"), 1800) } }
      if (!mir && g.cks && k2 >= 0 && k2 !== g.ck) ckGo(k2, false);
      if (RG.on && !g.fx && g.cks && cp < (g.pi || 0)) gmPush(true);
      else if (RG.on && st.rg === 0 && !st.mr && Number.isInteger(st.cur) && st.cur === cur && plOf(g)) gmPush(true);      // 15.12: у собеседника нет круга и ещё нет моего деления — прислать      // у меня мельче — сообщить своё (force: «тишина» после приёма глушила ответ)
      upd(); if (MENU) { menuClose() } } }
  }
  /* версия собеседника: у него новее — перезагрузить свою страницу урока (один раз на версию; если пишут в поле — после выхода из поля);
     у ученика код ещё без номера версии (сам перезагрузиться не умеет), а я преподаватель в видеоуроке — попросить meet.js открыть ему ту же страницу заново (раз в 10 минут) */
  function pvSeen(raw) {
    if (!PV || !IN_MEET) return; const pv = +raw || 0;
    if (pv > PV) { let was = ""; try { was = sessionStorage.getItem("sd_pv_rl") || "" } catch (e) { } if (was === String(pv)) return;
      try { sessionStorage.setItem("sd_pv_rl", String(pv)) } catch (e) { }
      const go = () => { try { location.reload() } catch (e) { } }, a = document.activeElement;
      if (a && (a.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName))) a.addEventListener("blur", () => setTimeout(go, 300), { once: true }); else setTimeout(go, 400); return }
    if (raw == null && ROLE === "t") {      // старый код без номера версии (новый, если старее, перезагрузится сам)
      let was = 0; try { was = +sessionStorage.getItem("sd_pv_peer") || 0 } catch (e) { } if (Date.now() - was < 600000) return;
      try { sessionStorage.setItem("sd_pv_peer", String(Date.now())) } catch (e) { }
      try { window.parent.sdMeetReloadPeer && window.parent.sdMeetReloadPeer() } catch (e) { } }
  }
  document.addEventListener("gm:recv", e => {
    const m = e.detail || {}; if (m.role) ROLE = m.role; PEER = true;
    if (m.st) pvSeen(m.st.pv);
    if (m.q) { if (ROLE !== "t") gmPush(true); return }
    if (m.st) { peerSt = m.st && typeof m.st === "object" ? m.st : null; applySt(m.st) }
    if (m.va) vShowRemote(m.va);
    if (m.rd) rdRecv(m.rd);
    if (m.hv && typeof m.hv === "object") hvRecv(m.hv);
  });
  document.addEventListener("gm:link", e => { const r = e.detail && e.detail.role; if (r) ROLE = r; PEER = true; G.forEach(g => { g.nd = null });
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
  const ckGet = () => CKp || (CKp = vScript("sdcheck.js?v=5", "sdCheck"));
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
  /* =================== 📖 Чтение вслух под присмотром Sprich-Kern (15.12, просьба преподавателя) ===================
     📖 на ободке: распознавание речи браузера слушает непрерывно (SpeechRecognition, continuous; Chrome, Edge, Safari — сайту сервер не нужен),
     Sprich-Kern сопоставляет сказанное с текстом упражнения (rdSeq — слова текста, пропуски и выборы [A / B] по порядку; rdAlign — жадно вперёд с окном 9,
     после двух промахов — поиск пары слов по всему тексту: ученик вернулся или пропустил кусок). Где ученик читает — подсветка слова (CSS Highlight API,
     разметку не трогаем) и абзаца; страница круга листается сама. Сказал верное слово на месте пропуска — оно само вписывается (как Enter: буквы проявляются),
     сказал верный вариант [A / B] — он нажимается; неверное — не вписывается. Всё уходит собеседнику обычной синхронизацией (слой interact.py),
     а место чтения и «слушаю» — сообщением gm {rd}. Пока слушает — по внутреннему краю круга «изморозь» с бликом солнца (у обоих).
     В видеоуроке 📖 преподавателя включает чтение у ученика (слушается голос ученика). */
  var RD = { auto: false, autoFail: false, isAuto: false, on: false, g: null, seq: null, sr: null, base: [], pos: 0, anchor: 0, fills: new Set(), sentAt: 0, peer: null, peerAt: 0, map: [], prevI: [], mapAt: 0, shadow: false, sh: false, shAt: 0, shFail: false, flw: null };
  const RDT = { ru: { btn: "Читать вслух — Sprich-Kern слушает", stop: "Остановить чтение вслух", unsup: "Этот браузер не умеет слушать речь — открой урок в Chrome, Edge или Safari",
      mic: "Нет доступа к микрофону — разреши его в браузере", stu: "Sprich-Kern слушает ученика…", me: "Sprich-Kern слушает — читай вслух", sErr: "У ученика не включилось чтение вслух: ",
      deny: "Браузер не дал микрофон этой странице: нажмите значок слева от адреса → «Микрофон» → «Разрешить» и обновите страницу",
      svc: "Этот браузер не даёт распознавание речи — откройте урок в Google Chrome или Microsoft Edge", cap: "Микрофон не найден или занят другой программой",
      net: "Нет связи со службой распознавания речи браузера — проверьте интернет", off: "Ученик ещё не на связи — 📖 включится у ученика, когда он подключится" },
    uk: { btn: "Читати вголос — Sprich-Kern слухає", stop: "Зупинити читання вголос", unsup: "Цей браузер не вміє слухати мову — відкрий урок у Chrome, Edge чи Safari",
      mic: "Немає доступу до мікрофона — дозволь його в браузері", stu: "Sprich-Kern слухає учня…", me: "Sprich-Kern слухає — читай уголос", sErr: "В учня не ввімкнулося читання вголос: ",
      deny: "Браузер не дав мікрофон цій сторінці: натисніть значок ліворуч від адреси → «Мікрофон» → «Дозволити» й оновіть сторінку",
      svc: "Цей браузер не дає розпізнавання мовлення — відкрийте урок у Google Chrome або Microsoft Edge", cap: "Мікрофон не знайдено або він зайнятий іншою програмою",
      net: "Немає зв'язку зі службою розпізнавання мовлення браузера — перевірте інтернет", off: "Учень ще не на зв'язку — 📖 увімкнеться в учня, коли він під'єднається" } }[lang()];
  /* 15.12 (вечер): понятная причина вместо общего «нет доступа к микрофону» — по коду ошибки распознавания */
  const rdErrText = e => /^service-not-allowed$|^unsup$|language-not-supported/.test(e) ? RDT.svc : e === "not-allowed" ? RDT.deny : e === "audio-capture" ? RDT.cap : e === "network" ? RDT.net : RDT.mic;
  const RD_SKIP = ".sn,.hint,.n,.emo,.stars,.num,h2,h3,.task,button,script,style,.box,.pic,.side,.lk-stks,.lk-stkrow,.lk-fr,.sd-va-r,.sd-va-s,.sd-va-x,.goal,.subt,.note,.ia-parts,.ia-bank,svg,.sd-gm-head";
  const RD_NUM = { en: ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"], de: ["null", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn", "elf", "zwölf"] };
  const rdN = w => String(w || "").toLowerCase().normalize("NFC").replace(/[’'`´]/g, "").replace(/ß/g, "ss").replace(/[^a-z0-9äöüàâçéèêëîïôûùüÿñ-]+/g, "").replace(/^-+|-+$/g, "");
  const rdWords = s => String(s || "").split(/[\s—–]+/).map(rdN).filter(Boolean).map(w => /^\d{1,2}$/.test(w) && +w <= 12 ? (RD_NUM[khTL()] || RD_NUM.de)[+w] : w);
  function rdLev(a, b) { if (Math.abs(a.length - b.length) > 2) return 9; const d = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { let p = d[0]; d[0] = i;
    for (let j = 1; j <= b.length; j++) { const t = d[j]; d[j] = Math.min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] === b[j - 1] ? 0 : 1)); p = t } } return d[b.length] }
  const rdEq = (a, b) => !!a && !!b && (a === b || (Math.min(a.length, b.length) >= 4 && rdLev(a, b) <= 1) || (Math.min(a.length, b.length) >= 7 && rdLev(a, b) <= 2));
  /* 15.12 (вечер, 5): вписывать слово — только при точном совпадении (einen ≠ einem, sein ≠ mein); похожее лишь ведёт место чтения.
     В длинных словах (от 6 букв) прощается одна буква не в окончании (Kuhlschrank → Kühlschrank) */
  const rdEqS = (a, b) => !!a && !!b && (a === b || (Math.min(a.length, b.length) >= 6 && a.slice(-2) === b.slice(-2) && rdLev(a, b) <= 1));
  /* поправки 📖, которые выучил Sprich-Kern (вечерний разбор: что расслышал браузер ↔ что сказал ученик по Whisper и ключу); присылает преподаватель */
  function rdFixW(W) {
    if (!RD.map.length || !W.length) return W; const out = [];
    for (let i = 0; i < W.length;) { let hit = null;
      for (const [h, a] of RD.map) if (h.length && h.every((x, k) => W[i + k] === x)) { hit = [h, a]; break }
      if (hit) { out.push(...hit[1]); i += hit[0].length } else out.push(W[i++]) }
    return out;
  }
  /* текст упражнения по порядку: слова (узел, начало, конец), пропуски (варианты ответа из ключа), выборы [A / B] (варианты и верный) */
  function rdSeq(g) {
    const out = [], U = (g.ckK && g.ckK.U) || [], unitOf = el => U.findIndex(u => (Array.isArray(u) ? u : [u]).some(x => x && x.contains && x.contains(el)));
    const walk = nd => { for (const c of [...nd.childNodes]) {
      if (c.nodeType === 3) { const re = /[A-Za-zÄÖÜäöüßÀ-ÿ0-9]+(?:['’-][A-Za-zÄÖÜäöüßÀ-ÿ]+)*/g; let m; while ((m = re.exec(c.data))) { if (/[а-яёіїєґ]/i.test(m[0])) continue;
          const w = rdWords(m[0])[0]; if (w) out.push({ t: "w", n: c, a: m.index, b: m.index + m[0].length, w, u: -2 }) } continue }
      if (c.nodeType !== 1 || c.matches(RD_SKIP) || (c.closest && c.closest(".gm-phx"))) continue;
      if (c.matches(".gap.ia-w")) { const K = (keyAll(g, c) || []).concat(keyForm(g, c) ? [keyForm(g, c).replace(/\s*\([^)]*\)\s*/g, " ")] : []);
        const A = []; K.forEach(k => { const W = rdWords(k); if (W.length) { A.push(W); if (/^(a|an|the)$/.test(W[0]) && W.length > 1) A.push(W.slice(1)) } });
        out.push({ t: "g", el: c, A, f: (keyForm(g, c) || "").replace(/\s*\([^)]*\)\s*/g, " ").replace(/\s+/g, " ").trim(), u: -2 }); continue }
      if (c.matches(".ia-pick")) { const it = c.closest("p,li"), K = it ? (itemKey(g, it) || []).map(k => rdWords(k).join(" ")) : [];
        out.push({ t: "p", el: c, O: [...c.querySelectorAll(".ia-opt")].map(o => ({ el: o, W: rdWords(txt(o)), ok: K.includes(rdWords(txt(o)).join(" ")) })), u: -2 }); continue }
      walk(c) } };
    walk(g.el); out.forEach(t => { t.u = unitOf(t.n ? t.n.parentElement : t.el) }); return out;
  }
  const rdLive = () => RD.seq && RD.seq.every(t => (t.n || t.el).isConnected) ? RD.seq : (RD.seq = RD.g ? rdSeq(RD.g) : null);
  function rdMatch(t, H, i) {
    if (t.t === "w") return rdEq(t.w, H[i]) ? { n: 1 } : null;
    if (t.t === "g") { for (const A of t.A) if (A.every((a, k) => rdEqS(a, H[i + k]))) return { n: A.length, fill: true };
      for (const A of t.A) if (A.every((a, k) => rdEq(a, H[i + k]))) return { n: A.length };
      const C = rdWords(txt(t.el)); if (C.length && C.every((a, k) => rdEq(a, H[i + k]))) return { n: C.length }; return null }
    if (t.t === "p") { for (const o of t.O) if (o.W.length && o.W.every((a, k) => rdEqS(a, H[i + k]))) return { n: o.W.length, fill: o.ok, opt: o.el };
      for (const o of t.O) if (o.W.length && o.W.every((a, k) => rdEq(a, H[i + k]))) return { n: o.W.length }; return null }
    return null;
  }
  function rdAlign(seq, H, start, lim) {
    let pos = start, miss = 0; const fills = []; if (lim == null) lim = H.length;
    for (let i = 0; i < H.length;) {
      let hit = false;
      for (let j = pos; j < Math.min(seq.length, pos + 9); j++) { const m = rdMatch(seq[j], H, i); if (!m) continue;
        if (m.fill && i + m.n <= lim) fills.push({ t: seq[j], opt: m.opt }); pos = j + 1; i += m.n; hit = true; miss = 0; break }
      if (hit) continue; miss++;
      if (miss >= 2 && i >= 1) { const a = H[i - 1], b = H[i]; const j = seq.findIndex((t, k) => k + 1 < seq.length && t.t === "w" && seq[k + 1].t === "w" && rdEq(t.w, a) && rdEq(seq[k + 1].w, b));
        if (j >= 0) { pos = j + 2; miss = 0 } }
      i++;
    }
    return { pos, fills };
  }
  function rdHeard(H, lim) {
    const g = RD.g; if (!RD.on || RD.shadow || !g || G[cur] !== g) return;
    if (rdSpeak(g)) { hnFeed(g, H); return }      /* говорение: наводящие слова (💭), без ведения по тексту */
    if (kmOn()) return;                            /* 16.12: идёт 🧠 — вписывает и листает он (по ожидаемому тексту, точнее браузера) */
    const seq = rdLive(); if (!seq || !seq.length) return;
    const r = rdAlign(seq, H, RD.anchor, lim);
    r.fills.forEach(({ t, opt }) => { if (RD.fills.has(t.el)) return; RD.fills.add(t.el);
      if (t.t === "g") { const ae = document.activeElement; if (ae === t.el || !t.f) return; const now = rdWords(txt(t.el)).join(" ");
        if (t.A.some(A => A.join(" ") === now)) return; t.el.classList.remove("fx-ok", "fx-wr"); fxFix(g, t.el, t.f, [...t.f].map(() => true)); cheer() }
      else if (opt && !opt.classList.contains("on")) { opt.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true })); opt.click() } });
    if (r.pos !== RD.pos) { RD.pos = r.pos; rdPaint(g, r.pos); rdFollow(g, r.pos); rdSend() }
  }
  /* место чтения: прочитанное в абзаце — бледно, последнее слово — ярко */
  const HLS = window.CSS && window.CSS.highlights, HLOK = !!(HLS && window.Highlight);      // CSS здесь — своя функция стилей, поэтому window.CSS
  function rdPaint(g, pos) {
    page.querySelectorAll(".gm-rd-p").forEach(x => x.classList.remove("gm-rd-p")); if (HLOK) { HLS.delete("sd-rd"); HLS.delete("sd-rdd") }
    return;                                  /* 16.12 (просьба преподавателя): прочитанное больше не подсвечивается — что 📖 слушает, видно по мерцанию изморози */
    const seq = RD.g === g ? rdLive() : rdSeq(g); if (!seq || pos <= 0) return; const t = seq[Math.min(pos, seq.length) - 1]; if (!t) return;
    const host = (t.n ? t.n.parentElement : t.el).closest("p,li,td,.reading>div") || (t.n ? t.n.parentElement : t.el); host.classList.add("gm-rd-p");
    if (!HLOK) return;
    try { const r = new Range(); if (t.n) { r.setStart(t.n, t.a); r.setEnd(t.n, t.b) } else r.selectNode(t.el); HLS.set("sd-rd", new Highlight(r));
      const f = seq.find(x => (x.n ? x.n.parentElement : x.el).closest("p,li,td,.reading>div") === host), d = new Range();
      if (f && f !== t) { if (f.n) d.setStart(f.n, f.a); else d.setStartBefore(f.el); if (t.n) d.setEnd(t.n, t.a); else d.setEndBefore(t.el); HLS.set("sd-rdd", new Highlight(d)) } } catch (e) { }
  }
  function rdFollow(g, pos) {               // читает уже на другой странице круга — страница листается сама
    const seq = rdLive(), t = seq && seq[pos - 1]; if (!t || t.u < 0 || !g.cks || !g.ckK) return; const u = g.ckK.U[t.u]; if (!u) return;
    const k = g.cks.findIndex(ch => ch.some(x => ukU(x) === ukU(u)));
    /* 16.12: страница листается только вперёд и только когда место чтения уверенно там: 3 обновления подряд на новой странице */
    if (!AUTO || k < 0 || k <= g.ck) { RD.flw = null; return }      // 16.12: без автоперехода — страница не листается сама
    RD.flw = RD.flw && RD.flw.k === k ? { k, n: RD.flw.n + 1 } : { k, n: 1 };
    if (RD.flw.n >= 3) { RD.flw = null; ckGo(k) }
  }
  function rdSend(force) { const now = Date.now(); if (!force && now - RD.sentAt < 220) { clearTimeout(RD.sendT); RD.sendT = setTimeout(() => rdSend(true), 240); return } RD.sentAt = now;
    try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { rd: { on: RD.on && !RD.shadow ? 1 : 0, n: RD.g ? RD.g.num : "", i: RD.pos } } })) } catch (e) { } }
  function rdStart(g, auto, shadow) {
    if (window.SD_NOSR) return;
    if (shadow) {                            /* 16.12: «тень» — 📖 выключен, но браузер ученика тихо слушает: что он расслышал, сверяется вечером с 🧠 Whisper → поправки 📖. Ничего не вписывает и не показывает */
      if (!SRC) return; rdStop(true); RD.on = true; RD.shadow = true; RD.isAuto = true; RD.heardAny = false; RD.g = g; RD.seq = null; RD.base = []; RD.fills = new Set(); rdSession(); return }
    RD.shadow = false;
    if (!SRC) { rdToast(RDT.svc); rdSend(true); try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { rd: { err: "unsup" } } })) } catch (e) { } return }
    rdStop(true); RD.on = true; RD.isAuto = !!auto; RD.heardAny = false; RD.g = g; HN.aiUntil = 0; RD.seq = rdSeq(g); RD.base = []; RD.fills = new Set();
    const first = g.cks && g.cks[g.ck] && g.ckK ? RD.seq.findIndex(t => t.u >= 0 && g.cks[g.ck].some(x => ukU(x) === ukU(g.ckK.U[t.u]))) : 0;
    RD.anchor = Math.max(0, first); RD.pos = RD.anchor; rdSession(); frost(true); if (!auto) rdToast(RDT.me); rimSync(); rdSend(true);
    if (rdSpeak(g)) setTimeout(() => { if (RD.on && RD.g === g && G[cur] === g) hnFeed(g, [], true) }, 30);      /* 17.12: подсказки — сразу, ещё до первого слова (по вопросу пункта) */
  }
  function rdSession() {
    let r; try { r = new SRC() } catch (e) { return rdStop(false, "unsup") }
    const sid = RD.sid = (RD.sid || 0) + 1;
    r.lang = srLang(khTL()); r.continuous = true; r.interimResults = true; r.maxAlternatives = 1;
    let fin = "", tail = "", nf = 0; RD.prevI = [];
    r.onresult = e => { let f = "", it = ""; for (let i = 0; i < e.results.length; i++) { const x = e.results[i]; if (x.isFinal) f += " " + x[0].transcript; else it += " " + x[0].transcript }
      fin = f; tail = it; RD.heardAny = true;
      /* 17.12: говорение — сказанное сразу проступает во льду (и у преподавателя), ещё по черновику распознавания */
      if (RD.on && !RD.shadow && RD.g && G[cur] === RD.g && rdSpeak(RD.g)) { swFeed("s", sid, f + " " + it); if (!hnIsT()) hnHitLocal(f + " " + it) }
      /* 15.12 (вечер, 5): вписывается только «устоявшееся» — законченная фраза или черновые слова, не изменившиеся с прошлого раза;
         место чтения ведётся и по свежему черновику */
      const Wf = rdFixW(rdWords(f)), Wi = rdFixW(rdWords(it)); let k = 0; while (k < Wi.length && k < RD.prevI.length && Wi[k] === RD.prevI[k]) k++; RD.prevI = Wi;
      const H = RD.base.concat(Wf, Wi); rdHeard(H, RD.base.length + Wf.length + k);
      /* 15.12: законченная фраза — ещё и ответ на пункт целиком: кирпичики, перевод, пункт с ключом (как у 🧠 «слуха») */
      for (; nf < e.results.length && e.results[nf].isFinal; nf++) { const tx = e.results[nf][0].transcript; rdLog(tx, e.results[nf][0].confidence); const g = RD.g; if (!RD.on || RD.shadow || kmOn() || !g || G[cur] !== g) continue;
        const Hp = rdFixW(rdWords(tx)).filter(w => !HV_FILL.test(w)); if (Hp.length < 2) continue;
        const w = hvWhole(g, Hp); if (w.okIt && !w.okIt.querySelector(".sd-gm-hv")) hvOk(g, w.okIt, true) } };
    r.onerror = e => { if (/not-allowed|service-not-allowed|audio-capture|language-not-supported/.test(e.error || "") || (e.error === "network" && !RD.heardAny)) rdStop(false, e.error) };
    /* сессия браузера кончилась (пауза, минута речи) — недописанный хвост не теряется, слушание продолжается сразу */
    r.onend = () => { if (RD.sr !== r) return; RD.base = RD.base.concat(rdFixW(rdWords(fin)), rdFixW(rdWords(tail))).slice(-600); RD.prevI = [];
      if (tail.trim()) rdLog(tail, 0); if (RD.on) { if (RD.sr === r) rdSession() } };
    RD.sr = r; try { r.start() } catch (e) { setTimeout(() => { if (RD.on && RD.sr === r) { try { r.start() } catch (e2) { rdStop(false, "start") } } }, 250) }
  }
  /* что расслышал 📖 — преподавателю, а у него в дневник «слуха» (если 🧠 включён): вечером Sprich-Kern сравнивает с Whisper и ключом и учит поправки */
  function rdLog(tx, conf) { const t = String(tx || "").trim(); if (!t || !IN_MEET) return;
    try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { rd: { ft: t.slice(0, 400), c: +conf || 0, n: RD.g ? RD.g.num : "", at: Date.now() } } })) } catch (e) { } }
  window.sdRdMap = () => RD.map.map(([h, a]) => [h.join(" "), a.join(" ")]);
  function rdStop(quiet, err) {
    const was = RD.on, sh = RD.shadow; RD.on = false; RD.shadow = false; RD.flw = null; const r = RD.sr; RD.sr = null; if (r) try { r.abort() } catch (e) { }
    if (!was) return;
    if (sh) { if (err) RD.shFail = true; return } frost(false); if (err && RD.isAuto) RD.autoFail = true; if (err) { rdToast(rdErrText(err)); try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { rd: { err } } })) } catch (e) { } }
    if (!quiet) { page.querySelectorAll(".gm-rd-p").forEach(x => x.classList.remove("gm-rd-p")); if (HLOK) { HLS.delete("sd-rd"); HLS.delete("sd-rdd") } }
    rdSend(true); if (RG.on || STDON()) rimSync();
  }
  /* в видеоуроке у преподавателя 📖 всегда включает чтение у УЧЕНИКА (слушается его голос), а не свой микрофон */
  function meetRole() { try { const M = window.parent.sdMeet; return M && M.role || "" } catch (e) { return "" } }
  /* 18.12 (решение преподавателя): 📖 по умолчанию ВЫКЛЮЧЕН и «тени» нет — включается кнопкой 📖 у преподавателя (дальше — как раньше: само в каждом упражнении до выключения).
     15.12–17.12 было: 📖 по умолчанию включён у ученика в видеоуроке (компьютер с Chrome / Edge): в каждом упражнении, где он есть, слушание начинается само.
     Преподаватель выключает 📖 — до конца урока (RD.auto), включает — снова само. На телефоне и планшете — только кнопкой (распознавание мешает звонку). */
  function rdAutoTick() {
    if (!IN_MEET || (RD.on && !RD.shadow) || !SRC || meetRole() === "t" || ROLE === "t") return;
    try { const M = window.parent.sdMeet; if (!(M && M.live && M.verified)) { if (RD.shadow) rdStop(true); return } } catch (e) { return }
    try { if (matchMedia("(pointer: coarse)").matches) return } catch (e) { }
    const g = G[cur];
    if (RD.auto && !RD.autoFail && g && ON && rdCan(g)) { rdStart(g, true); return }
    /* 16.12: 📖 выключен — «тень», если у преподавателя идёт 🧠 (он присылает sh раз в 30 с) */
    const want = false && RD.sh && Date.now() - RD.shAt < 150e3 && !RD.shFail && !!g;      // 18.12: «тень» выключена (решение преподавателя)
    if (want && !RD.on) rdStart(g, true, true); else if (!want && RD.shadow) rdStop(true);
    if (RD.shadow && g) RD.g = g;
  }
  setInterval(() => { if (!rdRemoteOn()) return; let run = false; try { const H_ = window.parent.sdHear; run = !!(H_ && H_.st && H_.st().run) } catch (e) { }
    if (run) try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { rd: { sh: 1 } } })) } catch (e) { } }, 20000);
  setInterval(rdAutoTick, 3000);
  /* преподаватель: поправки 📖 этого ученика из модели Sprich-Kern (hear.js → /model) — ученику */
  async function rdMapSend() { let L = null; try { const H = window.parent.sdHear; L = H && H.rdMap ? await H.rdMap() : null } catch (e) { }
    if (!Array.isArray(L) || !L.length) { RD.mapAt = Date.now() - 4 * 60e3; return }
    try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { rd: { map: L.slice(0, 80) } } })) } catch (e) { } }
  function rdRemoteOn() { return IN_MEET && (ROLE === "t" || meetRole() === "t") }
  function rdToggle(g) {
    if (rdRemoteOn()) { let live = true; try { const M = window.parent.sdMeet; live = !!(M && M.live) } catch (e) { }
      if (!live) { rdToast(RDT.off); return } const on = !(RD.peer && RD.peer.on); RD.auto = on; try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { rd: { go: on ? 1 : 0, auto: on ? 1 : 0, n: g.num } } })) } catch (e) { } return }
    if (RD.on && RD.g === g) { RD.auto = false; rdStop() } else { RD.auto = true; rdStart(g) }
  }
  function rdRecv(m) {
    if (!m || typeof m !== "object") return;
    if (m.err) { if (ROLE === "t" || meetRole() === "t") rdToast(RDT.sErr + rdErrText(m.err)); return }
    if ("auto" in m) RD.auto = !!m.auto;
    if (m.sh === 1) { RD.sh = true; RD.shAt = Date.now(); return }
    if (Array.isArray(m.map)) { RD.map = m.map.filter(x => Array.isArray(x) && x.length >= 2).slice(0, 80).map(([h, a]) => [rdWords(h), rdWords(a)]).filter(([h, a]) => h.length && a.length && h.length <= 3 && a.length <= 3); return }
    if (typeof m.ft === "string") { hnHitCheck(m.ft); jr({ ev: "say", ex: String(m.n || ""), text: m.ft.slice(0, 400) }); try { const H = window.parent.sdHear; if (H && H.rdLog) H.rdLog({ text: m.ft.slice(0, 400), c: +m.c || 0, ex: String(m.n || ""), at: +m.at || Date.now() }) } catch (e) { } return }
    if (Array.isArray(m.hw)) { HN.remAt = Date.now(); HN.remN = m.n; if (G[cur] && G[cur].num === m.n && (m.src === "ai" || Date.now() > HN.aiUntil)) { if (m.src === "ai") HN.aiUntil = Date.now() + 5000; hnShow(m.hw.filter(x => x && typeof x.w === "string").slice(0, 6).map(x => ({ w: String(x.w).slice(0, 40), tr: String(x.tr || "").slice(0, 40), s: /^(ai|k|both)$/.test(x.s) ? x.s : "" })), m.src) } return }
    if (typeof m.hh === "string") { hnHitMark(m.hh); return }
    if (Array.isArray(m.sw)) { swRecv(m); return }
    if (typeof m.tx === "string") { const g = G[cur]; if (g && g.num === m.n) hnBrain(g, { n: m.n, tx: m.tx.slice(0, 600), it: String(m.it || "").slice(0, 300) }); return }
    if (m.go === 1 || m.go === 0) { const g = G[cur]; if (m.go === 1 && g && (!m.n || g.num === m.n)) rdStart(g); else if (m.go === 0) rdStop(); return }
    RD.peer = { on: !!m.on, n: m.n, i: +m.i || 0 };
    if (m.on && rdRemoteOn() && Date.now() - RD.mapAt > 5 * 60e3) { RD.mapAt = Date.now(); rdMapSend() }
    if (RD.on) return;                       // слушаю сам — место рисую своё
    frost(!!m.on, true); const g = G[cur];
    if (m.on && g && g.num === m.n) rdPaint(g, RD.peer.i); else rdPaint(g || G[0], 0);
    if (RG.on || STDON()) rimSync();
  }
  document.addEventListener("gm:recv", () => { RD.peerAt = Date.now() });
  /* «изморозь» по внутреннему краю круга, по ней скользит блик солнца; без круга — морозная кайма у карточки */
  const frEl = document.createElement("div"); frEl.className = "sd-gm-frost"; frEl.setAttribute("aria-hidden", "true");
  frEl.innerHTML = `<i class="fr-c"></i><i class="fr-s"></i>` + Array.from({ length: 16 }, (_, k) => `<b style="--a:${(k * 22.5 + (k % 3) * 7).toFixed(1)}deg;--d:${(k * .37 % 2.6).toFixed(2)}s;--z:${(.6 + (k * 7 % 5) / 10).toFixed(2)}"></b>`).join("");
  function frost(on, peer) {
    document.documentElement.classList.toggle("gm-rd", !!on); document.documentElement.classList.toggle("gm-rd-peer", !!(on && peer));
    if (!on) { frEl.classList.remove("on"); if (typeof hnShow === "function") hnShow([]); if (typeof swClear === "function") swClear(); return }
    if (!frEl.parentNode) ringEl.after(frEl); frPlace(); requestAnimationFrame(() => frEl.classList.add("on"));
  }
  function frPlace() { if (!RG.on) { frEl.style.display = "none"; return } frEl.style.display = "";
    const w = 2 * (RG.Rx || RG.R), h = 2 * RG.R, fw = Math.round(RG.R * .2); Object.assign(frEl.style, { left: RG.cx - w / 2 + "px", top: RG.cy - h / 2 + "px", width: w + "px", height: h + "px" }); frEl.style.setProperty("--fw", fw + "px");
    frEl.querySelectorAll("b").forEach((b, k) => { const a = (k * 22.5 + (k % 3) * 7) / DEG, rr = 1 - (fw * (.12 + (k % 4) * .07)) / RG.R;     // искры — в изморози, по кругу
      b.style.left = (w / 2 + Math.sin(a) * w / 2 * rr).toFixed(1) + "px"; b.style.top = (h / 2 - Math.cos(a) * h / 2 * rr).toFixed(1) + "px" }); hnPlace(); if (typeof swPlace === "function") swPlace() }
  document.addEventListener("gm:ring", () => { if (frEl.parentNode) frPlace() }); addEventListener("resize", () => { if (frEl.parentNode) setTimeout(frPlace, 120) });
  function rdToast(s) { let t = document.querySelector(".sd-gm-toast"); if (!t) { t = document.createElement("div"); t.className = "sd-gm-toast"; t.setAttribute("role", "status"); document.body.appendChild(t) }
    t.textContent = s; t.classList.add("on"); clearTimeout(t._t); t._t = setTimeout(() => t.classList.remove("on"), 3200) }
  /* =================== 💭 Наводящие слова при говорении (15.12, просьба преподавателя) ===================
     В упражнениях на говорение (ключа нет: рассказ, ответы о себе) 📖 не ведёт по тексту, а слушает, о чём рассказывает ученик:
     Sprich-Kern подбирает 5–6 слов, которые помогут продолжить мысль, — они проступают полупрозрачно под «изморозью» у края круга, с переводом, у обоих.
     1) Сразу, на странице (hnRules): слова урока (Словарь коллажа, второй ярус, рамка слов упражнения), которые в текстах урока стоят рядом
        со сказанным учеником и с вопросом пункта (совместная встречаемость в предложениях всех частей урока); сказанное — не повторяем.
     2) Если на Mac преподавателя работает «слух» — маленькая языковая модель там же (hear.py /hint, mlx-lm, бесплатно): по заданию, вопросу
        и сказанному угадывает, куда идёт мысль; перевод — из ключей урока или словаря сайта. Ответ модели держится 8 с поверх подсказок по правилам.
     Сказанное идёт к преподавателю ({rd: {tx}}) — у него и спрашивается модель; слова — обоим ({rd: {hw}}). */
  var HN = { g: null, words: [], src: "", aiAt: 0, aiUntil: 0, busy: false, sentAt: 0, sents: null, said: [],
    R: [], tsaid: [], tAt: 0, tv: null, tvOff: false, lastCtx: null, good: new Set(), goodL: [], shown: new Map(), st: { ai: [0, 0], k: [0, 0], both: [0, 0] }, wk: null, hitAt: new Map(), recent: new Map() };
  function rdSpeak(g) {
    if (!g || g.kind !== "ex") return false; if (g.oral) return true;
    if (g.el.querySelector(".gap, .ia-pick, .ia-parts, .reading")) return false;
    try { return !hvItems(g).some(it => (itemKey(g, it) || []).length) } catch (e) { return false }
  }
  const hnStem = w => lwStem(lwLow(w, khTL()), khTL());
  function hnSents() {                     // предложения всех частей урока (для «что с чем стоит рядом»)
    if (HN.sents) return HN.sents;
    const m = location.pathname.match(/part(\d+)\.html$/), U = [];
    for (let k = 1; k <= 3; k++) U.push(location.pathname.replace(/part\d+\.html$/, "part" + k + ".html"));
    return HN.sents = Promise.all(U.map(u => fetch(u).then(r => r.ok ? r.text() : "").catch(() => ""))).then(H => {
      const S = [];
      H.forEach(h => { if (!h) return; const d = new DOMParser().parseFromString(h, "text/html"), pg = d.querySelector(".page"); if (!pg) return;
        pg.querySelectorAll(LW_SKIP + ",.chap,.sec,.foot,.lnav").forEach(x => x.remove());
        pg.textContent.split(/[.!?;:\n]+/).forEach(s => { const W = (s.match(/[A-Za-zÄÖÜäöüß]+/g) || []).filter(w => w.length > 2).map(hnStem); if (W.length >= 2) S.push(new Set(W)) }) });
      return S }).catch(() => []);
  }
  async function hnRules(g, said, tw) {
    const I = window.siteLkInfo ? await window.siteLkInfo().catch(() => null) : null; if (!I || !I.list) return [];
    const L = lang(), tl = khTL(), ST = LW_STOP[tl] || LW_STOP.de, S = await hnSents();
    const content = W => W.map(w => lwLow(w, tl)).filter(k => k && k.length > 2 && !ST.has(k)).map(k => lwStem(k, tl));
    const its = hvItems(g), q = content((its.length ? its.map(txt).join(" ") : txt(g.el)).match(/[A-Za-zÄÖÜäöüß]+/g) || []);
    const s = content(said), sSet = new Set(s), recent = new Set(s.slice(-12));
    content(tw || []).forEach(x => { if (!q.includes(x)) q.push(x) });          /* 15.12 (вечер, 6): о чём спросил / заговорил преподаватель — тоже тема ответа */
    const bank = [...g.el.querySelectorAll(".box .ia-chip, .box b, .box li")].map(txt).filter(x => x && x.length < 40 && !/[а-яіїє]/i.test(x));
    const C = I.list.map(x => ({ w: window.siteLkShow(x.w), tr: String((x.trs && x.trs[L]) || x.tr || "").split(";")[0], k: x.k })).concat(bank.map(b => ({ w: b, tr: "", k: "b" })));
    const out = [];
    C.forEach(c => { const st = (c.w.match(/[A-Za-zÄÖÜäöüß]+/g) || []).filter(w => w.length > 2 && !ST.has(lwLow(w, tl))).map(hnStem); if (!st.length) return;
      if (st.some(x => sSet.has(x))) return;                                   // уже сказал
      let sc = 0; S.forEach(se => { if (!st.some(x => se.has(x))) return; let r = 0, qq = 0; se.forEach(x => { if (recent.has(x)) r++; else if (sSet.has(x)) r += .4; if (q.includes(x)) qq++ }); sc += r + qq * .5 });
      if (q.some(x => st.includes(x))) sc *= .6;                               // слово уже стоит в вопросе — ниже
      sc += c.k === "c" ? .3 : c.k === "b" ? .5 : .1;
      if (st.some(x => HN.good.has(x))) sc += .8;                              // слово уже помогало ученикам в этом задании (выучено вечером)
      out.push({ w: c.w, tr: c.tr, sc }) });
    out.sort((a, b) => b.sc - a.sc); return out.slice(0, 6).map(({ w, tr }) => ({ w, tr }));
  }
  async function hnTr(words) {             // перевод для слов модели: ключи урока → словарь сайта
    const I = window.siteLkInfo ? await window.siteLkInfo().catch(() => null) : null, L = lang(), tl = khTL();
    return Promise.all(words.slice(0, 6).map(async w => { const x = I && I.list && I.list.find(x => { try { return window.siteLkHit(w.split(" ").pop(), x, w) } catch (e) { return false } });
      if (x) return { w, tr: String((x.trs && x.trs[L]) || x.tr || "").split(";")[0] };
      let tr = ""; try { const r = await window.siteSX.trLook(w.split(" ").pop(), tl, w); tr = r && r.tr ? String(r.tr[L] || r.tr.ru || "").split(";")[0].split(",")[0] : "" } catch (e) { }
      return { w, tr } }));
  }
  const hnSend = m => { try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { rd: m } })) } catch (e) { } };
  async function hnFeed(g, H, force) {     // на устройстве, где слышно ученика (📖)
    /* 17.12: раньше — не чаще раза в 1,5 с, и у ученика свои слова только если от преподавателя 15 с ничего не было; теперь — раз в 0,4 с и сразу,
       а список преподавателя (с моделью) просто приходит поверх, как только готов */
    HN.g = g; HN.said = H.slice(-60); const now = Date.now(); if (!force && now - HN.sentAt < 400) { clearTimeout(HN.feedT); HN.feedT = setTimeout(() => { if (G[cur] === g && RD.on) hnFeed(g, HN.said) }, 420); return } HN.sentAt = now;
    const solo = meetRole() === "t" || !IN_MEET;
    if (force || (now > HN.aiUntil && (solo || now - HN.remAt > 2500 || HN.remN !== g.num))) { const R = await hnRules(g, HN.said); if (R.length && G[cur] === g) { hnShow(R, "k"); } }   // у ученика список преподавателя главнее, пока он свежий (2,5 с)
    const its = hvItems(g), ctx = { n: g.num, tx: HN.said.slice(-40).join(" "), it: (its.length ? its.map(txt).join(" / ") : "").replace(/\s+/g, " ").slice(0, 300) };
    if (solo) hnBrain(g, ctx); else hnSend(ctx);     // «мозг» подсказок — у преподавателя (его Mac): правила сайта + модель + речь преподавателя
  }
  async function hnAsk(g, c) {             // у преподавателя: «слух» на Mac → языковая модель
    let H_ = null; try { H_ = window.parent && window.parent.sdHear } catch (e) { } if (!H_ || !H_.hint || HN.busy || Date.now() - HN.aiAt < 1200 || !(c.tx || c.it || (HN.tsaid.length && Date.now() - HN.tAt < 40000))) return;      // 17.12: чаще (было 3,5 с) и уже по вопросу пункта — что понадобится дальше
    const sig = g.num + "|" + String(c.tx || "").split(/\s+/).slice(-12).join(" ") + "|" + HN.tsaid.concat(HN.tint || []).slice(-8).join(" ");
    if (sig === HN.aiSig) return; HN.aiSig = sig;                // 17.12: модель на Mac спрашиваем чаще, но только когда сказано что-то новое (Mac не греем зря)
    HN.busy = true; HN.aiAt = Date.now();
    try {
      const I = window.siteLkInfo ? await window.siteLkInfo().catch(() => null) : null;
      const lvl = ((location.pathname.match(/_(A1|A2|B1|B2|C1)_/) || [])[1]) || "A2";
      /* 15.12: модель любит длинные обороты («mit schöner Ausstattung») — просим короткие слова уровня урока, в основном из слов урока; лишнее отсекаем ниже */
      const r = await H_.hint({ l: khTL(), lvl, task: txt(g.el.querySelector("h2") || g.el).replace(/\s+/g, " ").slice(0, 300) +
          ` (Give ONE word or a two-word chunk per item — noun with article, verb, adjective. Only very common ${lvl} words; at least 4 items from the lesson words if they fit. No phrases, no sentences.)`,
        item: c.it || "", said: c.tx, words: I && I.list ? I.list.map(x => window.siteLkShow(x.w)).slice(0, 40) : [],
        tch: Date.now() - HN.tAt < 40000 ? HN.tsaid.concat(HN.tint || []).slice(-25).join(" ") : "", site: HN.R.map(x => x.w).slice(0, 6), good: HN.goodL.slice(0, 10) });
      const short = (r && r.words || []).map(w => String(w).replace(/[.!?"„“«»]/g, "").trim()).filter(w => w && w.split(/\s+/).length <= (/^(der|die|das|the|a|an|to)\s/i.test(w) ? 3 : 2) && !/^(mit|with|in|auf|an|und|and)\s/i.test(w));
      if (short.length < 4 && G[cur] === g) { const R = await hnRules(g, HN.said); R.forEach(x => { if (short.length < 6 && !short.some(w => w.toLowerCase() === x.w.toLowerCase())) short.push(x.w) }) }
      if (r && r.ok && short.length && G[cur] === g) { const W = await hnTr(short); HN.aiUntil = Date.now() + 5000; const M = hnMix(HN.R, W); hnShow(M, "ai"); hnSend({ hw: M, n: g.num, src: "ai" }) }
    } catch (e) { } finally { HN.busy = false }
  }
  /* показ: слова — в полосе изморози у края круга (под инеем), без круга — бледной строкой под карточкой */
  const hnEl = document.createElement("div"); hnEl.className = "fr-w"; frEl.prepend(hnEl);
  /* 16.12 (просьба преподавателя): слова не перерисовываются целиком при каждом обновлении (было — каждые 1,5 с, и старые исчезали сразу).
     Теперь у каждого слова своё место у края: слово стоит не меньше HN_MIN, за раз меняется не больше HN_SWAP слов и не чаще HN_STEP,
     уходит плавно (тает), новое проступает на освободившемся месте после него; ушедшее слово не возвращается HN_BACK (не «моргает» туда-сюда),
     одинаковые слова (с артиклем и без, из словаря и из рамки) — одно. Новое упражнение — прежние слова тают сразу. */
  /* 17.12 (просьба преподавателя: «клади сразу, устный ответ длится быстро»): слова меняются почти сразу — стоят не меньше 2,5 с, меняются по 3 за раз раз в 0,6 с;
     верх круга занят «сказанным» (сказанное во льду), поэтому подсказки — по бокам */
  const HN_MIN = 2500, HN_STEP = 600, HN_SWAP = 3, HN_BACK = 12000, HN_A = [-74, 74, -96, 96, -118, 118];   // по бокам у края: сверху «сказанное» и окна видео, снизу кнопки
  HN.slots = [null, null, null, null, null, null]; HN.gone = new Map(); HN.tgt = null; HN.lastSw = 0; HN.swT = 0; HN.ex = ""; HN.remAt = 0;
  function hnUniq(W) { const seen = new Set(), out = []; (W || []).forEach(x => { if (!x || !x.w) return; const k = hnKey(x.w) || String(x.w).toLowerCase(); if (seen.has(k)) return; seen.add(k); out.push(x) }); return out }
  function hnShow(W, src) {
    const ex = G[cur] ? String(G[cur].num) : "";
    W = hnUniq(W);
    if (!W.length || ex !== HN.ex) {                                           // круг погас или другое упражнение — всё тает сразу
      HN.slots.forEach((s, i) => { if (s) hnOut(i) }); HN.ex = ex; HN.lastSw = 0; HN.gone.clear();      // 17.12: новое упражнение — те же слова можно показать сразу
      if (!W.length) { HN.tgt = null; clearTimeout(HN.swT); HN.words = []; hnBar(); return }
    }
    HN.tgt = { W, src: src || "" }; hnApply();
  }
  function hnOut(i) { const s = HN.slots[i]; if (!s) return; HN.slots[i] = null; HN.gone.set(s.k, Date.now());
    const el = s.el; el.classList.remove("in"); el.classList.add("out"); setTimeout(() => el.remove(), 700) }
  function hnEl1(x, src, i, d) {
    const T = hnIsT(), el = document.createElement("span"), k = hnKey(x.w) || String(x.w).toLowerCase();
    el.className = "fr-h" + (T ? " s-" + (x.s || src || "k") : "") + (hnHitNow(x.w) ? " hit" : ""); el.dataset.k = hnKey(x.w);
    el.style.setProperty("--a", HN_A[i] + "deg"); el.style.setProperty("--d", d.toFixed(2) + "s");
    el.innerHTML = `<em lang="${khTL()}">${esc(x.w)}</em>${x.tr ? `<small>${esc(x.tr)}</small>` : ""}`;
    hnEl.appendChild(el); HN.slots[i] = { k, x, el, at: Date.now() };
    void el.offsetWidth; el.classList.add("in");                       // 17.12: сразу (раньше — через два кадра, в фоне браузер их задерживал)
  }
  function hnApply() {
    clearTimeout(HN.swT); const t = HN.tgt; if (!t) return;
    const now = Date.now(), wait = HN.lastSw + HN_STEP - now; if (wait > 0) { HN.swT = setTimeout(hnApply, wait); return }
    const T = hnIsT(), key = x => hnKey(x.w) || String(x.w).toLowerCase(), want = t.W.slice(0, 6), wantK = new Map(want.map(x => [key(x), x]));
    for (const [k, at] of HN.gone) if (now - at > HN_BACK) HN.gone.delete(k);
    HN.slots.forEach(s => { if (!s || !wantK.has(s.k)) return; const x = wantK.get(s.k);   // слово остаётся — обновить перевод и цвет, без новой анимации
      if ((x.tr || "") !== (s.x.tr || "")) { const sm = s.el.querySelector("small"); if (x.tr) { if (sm) sm.textContent = x.tr; else s.el.insertAdjacentHTML("beforeend", `<small>${esc(x.tr)}</small>`) } }
      s.x = Object.assign({}, x, { tr: x.tr || s.x.tr }); if (T) { s.el.classList.remove("s-ai", "s-k", "s-both"); s.el.classList.add("s-" + (x.s || t.src || "k")) } });
    const shown = new Set(HN.slots.filter(Boolean).map(s => s.k));
    const fresh = want.filter(x => !shown.has(key(x)) && (!HN.gone.has(key(x)) || hnHitNow(x.w)));
    const stale = HN.slots.map((s, i) => ({ s, i })).filter(o => o.s && !wantK.has(o.s.k) && !hnHitNow(o.s.x.w)).sort((a, b) => a.s.at - b.s.at);
    let n = 0, d = 0;
    HN.slots.forEach((s, i) => { if (s || !fresh.length) return; hnEl1(fresh.shift(), t.src, i, d); d += .08; n++ });          // пустые места — сразу (17.12: почти разом)
    const ripe = stale.filter(o => now - o.s.at >= HN_MIN);
    let sw = 0; ripe.forEach(o => { if (sw >= HN_SWAP) return;
      const said = now - (HN.hitAt.get(o.s.k) || 0) < 120000;                  // ученик сказал его сам — уходит, даже если заменить нечем
      if (!fresh.length && !said && HN.slots.filter(Boolean).length <= Math.max(want.length, 3)) return;
      hnOut(o.i); sw++; if (fresh.length) { hnEl1(fresh.shift(), t.src, o.i, .25 + d); d += .08 } });   // новое — как только старое начало таять
    if (n || sw) { HN.lastSw = now; hnPlace() }
    HN.words = HN.slots.filter(Boolean).map(s => s.x);
    if (T && (n || sw)) hnLogShow(HN.words, t.src);
    hnBar(); hnStat();
    const left = stale.filter(o => HN.slots[o.i] === o.s);                     // что ещё не по списку — дойти позже, плавно
    if (left.length || (fresh.length && HN.slots.some(s => !s))) {
      const nx = Math.max(HN_STEP, ...left.map(o => HN_MIN - (Date.now() - o.s.at)), 500); HN.swT = setTimeout(hnApply, nx) }
  }
  function hnPlace() {
    if (!frEl.parentNode || !RG.on) return; const w = parseFloat(frEl.style.width) || 0, h = parseFloat(frEl.style.height) || 0, fw = RG.R * .2;
    hnEl.querySelectorAll(".fr-h:not(.out)").forEach(s => { const a = parseFloat(s.style.getPropertyValue("--a")) / DEG, sn = Math.sin(a), cs = Math.cos(a);
      const sw = s.offsetWidth || 90, sh = s.offsetHeight || 34, pad = fw * .22;            // слово целиком внутри круга: отступ от края — на половину его ширины/высоты
      s.style.left = (w / 2 + sn * (w / 2 - pad - Math.abs(sn) * sw / 2)).toFixed(1) + "px"; s.style.top = (h / 2 - cs * (h / 2 - pad - Math.abs(cs) * sh / 2)).toFixed(1) + "px" });
  }
  function hnBar() {
    let b = document.querySelector(".sd-gm-hnbar"); const show = !RG.on && HN.words.length && document.documentElement.classList.contains("gm-rd");
    if (!show) { if (b) b.remove(); return }
    if (!b) { b = document.createElement("div"); b.className = "sd-gm-hnbar"; document.body.appendChild(b) }
    const T = hnIsT(); b.innerHTML = HN.words.map(x => `<span class="${T ? "s-" + (x.s || HN.src || "k") : ""}${hnHitNow(x.w) ? " hit" : ""}" data-k="${esc(hnKey(x.w))}"><b>${esc(x.w)}</b>${x.tr ? ` <small>${esc(x.tr)}</small>` : ""}</span>`).join("");
  }
  /* ---------- 15.12 (вечер, 6): «мозг» подсказок у преподавателя — правила сайта + модель Sprich-Kern + речь преподавателя;
     что из подсказанного ученик потом сказал сам (так видно, насколько хорошо учится модель) ---------- */
  const hnIsT = () => ROLE === "t" || meetRole() === "t";
  function hnKey(w) { const tl = khTL(), ST = LW_STOP[tl] || LW_STOP.de; return (String(w).match(/[A-Za-zÄÖÜäöüß]+/g) || []).filter(x => x.length > 2 && !ST.has(lwLow(x, tl))).map(hnStem).join(" ") }
  function hnMix(R, A) {                     // вместе: сначала то, что предложили и сайт, и модель; дальше — по очереди модель и сайт
    const out = [], seen = new Set(), Rk = new Map((R || []).map(x => [hnKey(x.w), x]));
    const add = (x, s) => { const k = hnKey(x.w); if (!k || seen.has(k)) return; seen.add(k); out.push({ w: x.w, tr: x.tr || (Rk.get(k) || {}).tr || "", s }) };
    (A || []).forEach(x => { if (Rk.has(hnKey(x.w))) add(x, "both") });
    for (let i = 0; i < 6; i++) { if (A && A[i]) add(A[i], "ai"); if (R && R[i]) add(R[i], "k") }
    return out.slice(0, 6);
  }
  async function hnBrain(g, c) {             // у преподавателя: что сказал ученик (📖) → правила (+ речь преподавателя, + выученное) → модель → вместе
    if (!g || G[cur] !== g) return; HN.g = g; HN.lastCtx = c; HN.said = String(c.tx || "").split(/\s+/).filter(Boolean).slice(-60); hnGood(g);
    const R = await hnRules(g, HN.said, Date.now() - HN.tAt < 40000 ? HN.tsaid.concat(HN.tint || []) : []); HN.R = R;
    if (R.length && G[cur] === g && Date.now() > HN.aiUntil) { const M = hnMix(R, []); hnShow(M, "k"); if (IN_MEET) hnSend({ hw: M, n: g.num, src: "k" }) }
    hnAsk(g, c);
  }
  async function hnGood(g) {                 // выученное вечером: слова, которые ученики потом говорили в этом задании
    try { const H_ = window.parent.sdHear; if (!H_ || !H_.hintGood) return; const L = await H_.hintGood(hnTask(g)); HN.goodL = L || []; HN.good = new Set(HN.goodL.map(hnKey).filter(Boolean)) } catch (e) { }
  }
  const hnTask = g => (location.pathname.split("/").slice(-2).join("/").replace(/_\d{4}-\d\d-\d\d/, "") + "|" + (g ? g.num : "")).slice(0, 120);
  function hnLogShow(W, src) {
    const g = G[cur], now = Date.now(); if (!g) return;
    (W || []).forEach(x => { const k = g.num + "|" + hnKey(x.w); if (!hnKey(x.w)) return; const o = HN.shown.get(k);
      if (o && now - o.at < 90000) { o.at = now; return }
      const s = x.s || src || "k"; HN.shown.set(k, { w: x.w, s, at: now, hit: false, ex: g.num }); (HN.st[s] || HN.st.k)[0]++;
      hnLog({ ev: "show", w: x.w, s, task: hnTask(g) }); jr({ ev: "hint", ex: g.num, w: x.w, s }) });
  }
  const hnHitNow = w => Date.now() - (HN.hitAt.get(hnKey(w)) || 0) < 5000;
  function hnHitCheck(text) {                // законченная фраза ученика: какие из недавно подсказанных слов он сказал сам
    if (!hnIsT()) return; const g = G[cur]; if (!g) return; const S = new Set((String(text).match(/[A-Za-zÄÖÜäöüß]+/g) || []).map(hnStem)), now = Date.now();
    HN.shown.forEach(o => { if (o.hit || o.ex !== g.num || now - o.at > 120000) return; const K = hnKey(o.w).split(" ").filter(Boolean);
      if (!K.length || !K.every(x => S.has(x))) return; o.hit = true; (HN.st[o.s] || HN.st.k)[1]++;
      hnLog({ ev: "hit", w: o.w, s: o.s, task: hnTask(g) }); jr({ ev: "hit", ex: g.num, w: o.w, s: o.s }); hnHitMark(o.w); hnSend({ hh: o.w }) });
    hnStat();
  }
  /* 17.12: у ученика подсказанное слово, которое он сейчас говорит, зеленеет сразу (не ждёт преподавателя) и не уходит, пока зелёное */
  function hnHitLocal(text) {
    const S = new Set((String(text).match(/[A-Za-zÄÖÜäöüß]+/g) || []).slice(-30).map(hnStem));
    HN.slots.forEach(o => { if (!o || hnHitNow(o.x.w)) return; const K = hnKey(o.x.w).split(" ").filter(Boolean); if (K.length && K.every(x => S.has(x))) hnHitMark(o.x.w) });
  }
  function hnHitMark(w) { const k = hnKey(w); HN.hitAt.set(k, Date.now());
    if (!HN.words.some(x => hnKey(x.w) === k) && HN.recent.has(k)) { hnShow([HN.recent.get(k)].concat(HN.words).slice(0, 6), HN.src); return } document.querySelectorAll(".sd-gm-frost .fr-h, .sd-gm-hnbar span").forEach(e => { if (e.dataset.k === k) { e.classList.remove("hit"); void e.offsetWidth; e.classList.add("hit") } }) }
  function hnLog(o) { try { const H_ = window.parent.sdHear; if (H_ && H_.hintLog) H_.hintLog(o) } catch (e) { } }
  function hnStat() {                        // у преподавателя: сколько подсказанного ученик сказал сам (за урок) и за 7 дней по вечернему разбору
    let b = document.querySelector(".sd-gm-hnst"); const S = HN.st, any = S.ai[0] + S.k[0] + S.both[0];
    if (!hnIsT() || !any) { if (b) b.remove(); return }
    if (!b) { b = document.createElement("div"); b.className = "sd-gm-hnst"; document.body.appendChild(b); try { const H_ = window.parent.sdHear; if (H_ && H_.hintStat) H_.hintStat().then(w => { HN.wk = w; hnStat() }) } catch (e) { } }
    const L = lang() === "uk" ? { ai: "модель", k: "сайт", both: "разом", t: "Підказки: скільки з показаних слів учень потім сказав сам (за урок)", w: "за 7 днів", me: "враховує й вашу мову" }
      : { ai: "модель", k: "сайт", both: "вместе", t: "Подсказки: сколько из показанных слов ученик потом сказал сам (за урок)", w: "за 7 дней", me: "учитывает и вашу речь" };
    const f = k => `<span class="s-${k}"><b>${L[k]}</b> ${S[k][1]}/${S[k][0]}</span>`, W = HN.wk, pc = a => a && a[0] ? Math.round(100 * a[1] / a[0]) + "%" : "—";
    b.innerHTML = `💭 ${f("both")}${f("ai")}${f("k")}${HN.tv ? ` <i title="${L.me}">🎙</i>` : ""}${W ? `<small>${L.w}: ${L.ai} ${pc(W.ai)} · ${L.k} ${pc(W.k)}</small>` : ""}`; b.title = L.t;
  }
  /* ---------- 17.12 (просьба преподавателя): «сказанное во льду» ----------
     В говорении (пока идёт 📖) слова, которые говорят ученик и преподаватель, проступают под изморозью СРАЗУ — по черновому распознаванию браузера,
     не дожидаясь конца фразы: дугой по верху круга, новое — справа, старое сдвигается влево, бледнеет и тает (30 с или когда не помещается).
     Ученик — синим, преподаватель — сиреневым курсивом. Служебные слова (артикли, предлоги, местоимения…) не показываются.
     Своё сказанное уходит собеседнику ({rd: {sw: [[номер, слово]…], who, sid, mx, f}}) не чаще 6 раз в секунду: у обоих одно и то же.
     Черновое слово, которое браузер потом исправил, меняется на месте; убранное — тает. */
  var SW = { t: new Map(), els: new Map(), ex: "", sendT: 0, sentAt: 0, q: null };
  const SW_N = 7, SW_LIFE = 30000, SW_A = 36;
  const swEl = document.createElement("div"); swEl.className = "fr-sw"; frEl.prepend(swEl);
  function swList(raw) {                    // сказанное → [номер в фразе, слово] только знаменательные
    const tl = khTL(), ST = LW_STOP[tl] || LW_STOP.de, out = [];
    String(raw || "").trim().split(/[\s—–]+/).forEach((w0, i) => { const w = w0.replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, ""); if (!w) return;
      const k = lwLow(w, tl); if (!k) return; const num = /^\d+$/.test(k); if (!num && (k.length < 3 || ST.has(k) || !/\p{L}/u.test(k))) return; out.push([i, w.slice(0, 28)]) });
    return out;
  }
  function swFeed(who, sid, raw) {
    const L_ = swList(raw), mx = String(raw || "").trim().split(/[\s—–]+/).filter(Boolean).length - 1, keep = L_.slice(-SW_N), f = keep.length ? keep[0][0] : mx + 1;
    swApply(who, sid, keep, mx, f);
    SW.q = { sw: keep, who, sid, mx, f, n: G[cur] ? G[cur].num : "" };
    if (!IN_MEET) return; const now = Date.now(), go = () => { SW.sentAt = Date.now(); const q = SW.q; SW.q = null; if (q) hnSend(q) };
    clearTimeout(SW.sendT); if (now - SW.sentAt >= 160) go(); else SW.sendT = setTimeout(go, 170);
  }
  function swApply(who, sid, keep, mx, f) {
    const now = Date.now(), pre = who + ":" + sid + ":", ex = G[cur] ? String(G[cur].num) : "";
    if (ex !== SW.ex) { SW.ex = ex; SW.t.clear() }                                         // другое упражнение — прежнее сказанное тает
    for (const [id, t] of SW.t) if (t.who === who && t.sid === sid && (t.i > mx || (t.i >= f && !keep.some(([i]) => i === t.i)))) SW.t.delete(id);   // черновое слово исчезло
    keep.forEach(([i, w]) => { const id = pre + i, t = SW.t.get(id); if (t) { if (t.w !== w) { t.w = w; t.ch = 1 } } else SW.t.set(id, { id, who, sid, i, w, at: now }) });
    swDraw();
  }
  function swRecv(m) {
    const g = G[cur]; if (m.n && g && String(g.num) !== String(m.n)) return; const who = m.who === "t" ? "t" : "s";
    const keep = m.sw.filter(x => Array.isArray(x) && x.length === 2 && typeof x[1] === "string").slice(0, SW_N).map(([i, w]) => [+i | 0, String(w).slice(0, 28)]);
    swApply(who, "r" + (+m.sid | 0), keep, +m.mx | 0, +m.f | 0);
  }
  function swClear() { SW.t.clear(); swDraw() }
  function swDraw() {
    const now = Date.now(), ex = G[cur] ? String(G[cur].num) : "";
    if (ex !== SW.ex) { SW.ex = ex; SW.t.clear() }
    for (const [id, t] of SW.t) if (now - t.at > SW_LIFE) SW.t.delete(id);
    const L_ = [...SW.t.values()].sort((a, b) => a.at - b.at || (a.who === b.who && a.sid === b.sid ? a.i - b.i : 0)).slice(-SW_N);
    const ids = new Set(L_.map(t => t.id));
    SW.els.forEach((el, id) => { if (ids.has(id)) return; SW.els.delete(id); el.classList.remove("in"); el.classList.add("out"); setTimeout(() => el.remove(), 520) });
    L_.forEach(t => { let el = SW.els.get(t.id);
      if (!el) { el = document.createElement("span"); el.className = "fr-t w-" + t.who; el.lang = khTL(); el.textContent = t.w; swEl.appendChild(el); SW.els.set(t.id, el); t.ch = 0;
        void el.offsetWidth; el.classList.add("in") }
      else if (t.ch) { el.textContent = t.w; t.ch = 0; el.classList.remove("ch"); void el.offsetWidth; el.classList.add("ch") } });
    SW.list = L_; swPlace();
    clearTimeout(SW.ageT); if (L_.length) SW.ageT = setTimeout(swDraw, 2000);
  }
  function swPlace() {
    if (!frEl.parentNode || !RG.on || !SW.list) return; const w = parseFloat(frEl.style.width) || 0, h = parseFloat(frEl.style.height) || 0; if (!w || !h) return;
    const fw = RG.R * .2, pad = fw * .2, L_ = SW.list, gap = 12, max = 2 * SW_A / DEG;
    const E = L_.map(t => { const el = SW.els.get(t.id); return { t, el, sw: el ? el.offsetWidth || 60 : 60, sh: el ? el.offsetHeight || 20 : 20 } });
    const rr = h / 2 - pad - 12;
    let tot = 0, from = E.length;                                                          // с нового — назад, сколько помещается в дугу
    for (let k = E.length - 1; k >= 0; k--) { const a = (E[k].sw + gap) / rr; if (tot + a > max && k < E.length - 1) break; tot += a; from = k }
    E.slice(0, from).forEach(o => { if (o.el && !o.el.classList.contains("out")) { SW.t.delete(o.t.id); SW.els.delete(o.t.id); o.el.classList.remove("in"); o.el.classList.add("out"); setTimeout(() => o.el.remove(), 520) } });
    let a = -tot / 2; const V = E.slice(from), n = V.length;
    V.forEach((o, k) => { const da = (o.sw + gap) / rr, c = a + da / 2; a += da; if (!o.el) return;
      const sn = Math.sin(c), cs = Math.cos(c), rx = w / 2 - pad - o.sh / 2, ry = h / 2 - pad - o.sh / 2;
      o.el.style.left = (w / 2 + sn * rx).toFixed(1) + "px"; o.el.style.top = (h / 2 - cs * ry).toFixed(1) + "px"; o.el.style.rotate = (c * DEG).toFixed(1) + "deg";
      o.el.style.setProperty("--o", (.9 * Math.pow(.86, n - 1 - k)).toFixed(2)) });
  }
  /* речь преподавателя в говорении — тоже подсказка «о чём речь» (его компьютер, распознавание браузера; только когда у ученика идёт 📖) */
  function tvTick() {
    const g = G[cur], want = IN_MEET && hnIsT() && !HN.tvOff && SRC && g && ON && rdSpeak(g) && RD.peer && RD.peer.on && RD.peer.n === g.num;
    if (want && !HN.tv) tvStart(); else if (!want && HN.tv) tvStop();
  }
  function tvStart() {
    let r; try { r = new SRC() } catch (e) { HN.tvOff = true; return }
    r.lang = srLang(khTL()); r.continuous = true; r.interimResults = true; r.maxAlternatives = 1; HN.tv = r; hnStat();
    const sid = HN.tvSid = (HN.tvSid || 0) + 1;
    r.onresult = e => {
      /* 17.12: речь преподавателя — сразу во льду у обоих (по черновику), и черновые слова сразу уточняют подсказки */
      let all = "", itw = ""; for (let i = 0; i < e.results.length; i++) { all += " " + e.results[i][0].transcript; if (!e.results[i].isFinal) itw += " " + e.results[i][0].transcript }
      swFeed("t", sid, all); HN.tint = itw.split(/\s+/).filter(Boolean).slice(-12);
      if (HN.tint.length && Date.now() - (HN.tintAt || 0) > 700) { HN.tintAt = Date.now(); HN.tAt = Date.now(); const g = G[cur]; if (g) hnBrain(g, HN.lastCtx && HN.lastCtx.n === g.num ? HN.lastCtx : { n: g.num, tx: "", it: (hvItems(g).map(txt).join(" / ") || "").replace(/\s+/g, " ").slice(0, 300) }) }
      for (let i = e.resultIndex; i < e.results.length; i++) if (e.results[i].isFinal) { const W = String(e.results[i][0].transcript).split(/\s+/).filter(Boolean);
      if (!W.length) continue; jr({ ev: "tsay", ex: (G[cur] || {}).num || "", text: W.join(" ").slice(0, 400) }); HN.tsaid = HN.tsaid.concat(W).slice(-30); HN.tAt = Date.now(); const g = G[cur]; if (g && HN.lastCtx && HN.lastCtx.n === g.num) hnBrain(g, HN.lastCtx);
      else if (g) hnBrain(g, { n: g.num, tx: "", it: (hvItems(g).map(txt).join(" / ") || "").replace(/\s+/g, " ").slice(0, 300) }) } };
    r.onerror = e => { if (/not-allowed|service-not-allowed|audio-capture|language-not-supported/.test(e.error || "")) { HN.tvOff = true; tvStop() } };
    r.onend = () => { if (HN.tv !== r) return; HN.tv = null; setTimeout(tvTick, 300) };
    try { r.start() } catch (e) { HN.tv = null }
  }
  function tvStop() { const r = HN.tv; HN.tv = null; if (r) try { r.abort() } catch (e) { } hnStat() }
  setInterval(tvTick, 2500);
  /* ---------- 16.12 (просьба преподавателя): «чёрный ящик» урока для Sprich-Kern — только у преподавателя в видеоуроке ----------
     Что было на экране (упражнение, пункт), ответы в пунктах (что вписано / выбрано / собрано, верно ли, кто — преподаватель или ученик, сколько раз неверно),
     помощь (💡, таблички Sprich-Kern, 💭 слова и «сказал сам»), что сказал ученик (📖) и преподаватель (браузер), оценка упражнения 👍 / 👎.
     Всё уходит в parent.sdBox (box.js) → «слух» на Mac (data/<день>/<ученик>.jrnl). Ученику ничего не показывается и не отправляется. */
  var JR = { sig: "", it: new Map(), bad: new Map(), localAt: 0, rated: new Set() };
  function jrOn() { try { return IN_MEET && hnIsT() && !!(window.parent && window.parent !== window && window.parent.sdBox && window.parent.sdBox.on()) } catch (e) { return false } }
  function jr(o) { if (!jrOn()) return; try { window.parent.sdBox.ev(Object.assign({ t: Date.now(), page: location.pathname.split("/").slice(-2).join("/") }, o)) } catch (e) { } }
  /* 17.12 (просьба преподавателя): 🐞 сбои упражнений у ОБЕИХ сторон видеоурока → журнал урока (ev "bug"): ошибка скрипта (k js),
     не загрузилась картинка / скрипт / стиль (k load), необработанный отказ промиса (k rej). У преподавателя — сразу в журнал (jr);
     у ученика — через meet.js (window.parent.sdMeetBug → канал звонка → журнал преподавателя). Не больше 30 разных за страницу.
     Разбирает задача «Sprich: сбои упражнений на уроках» (Mac kern, plan/bugs_*.md). Ученику ничего не показывается. */
  const BUG = { seen: new Set(), n: 0, last: "" }; try { window.__gmBug = BUG } catch (e) { }       // __gmBug — для аудита meet_bug_audit
  const bugSrc = s => String(s || "").replace(/^https?:\/\/[^/]+/, "").slice(0, 160);
  function bugRep(o) {
    if (!IN_MEET || BUG.n >= 30) return;
    try {
      const k = [o.k, o.m, o.src, o.ln].join("|"); if (BUG.seen.has(k)) return; BUG.seen.add(k); BUG.n++;
      const g = G[cur] || {}, b = Object.assign({ ev: "bug", side: hnIsT() ? "t" : "s", ex: String(g.num || ""), pv: PV, vw: innerWidth + "x" + innerHeight, ua: navigator.userAgent.slice(0, 120) }, o);
      BUG.last = b.side + (window.parent.sdMeetBug ? "+" : "-");
      if (b.side === "t") jr(b);
      else if (window.parent.sdMeetBug) window.parent.sdMeetBug(Object.assign({ t: Date.now(), page: location.pathname.split("/").slice(-2).join("/") }, b));
    } catch (e) { }
  }
  addEventListener("error", e => {
    const x = e.target;
    if (x && x !== window && x.tagName) bugRep({ k: "load", m: x.tagName.toLowerCase(), src: bugSrc(x.currentSrc || x.src || x.href) });
    else bugRep({ k: "js", m: String(e.message || "").slice(0, 200), src: bugSrc(e.filename), ln: (e.lineno || 0) + ":" + (e.colno || 0) });
  }, true);
  addEventListener("unhandledrejection", e => { const r = e.reason; bugRep({ k: "rej", m: String((r && (r.message || r)) || "").slice(0, 200), src: bugSrc(r && r.stack && (String(r.stack).match(/https?:\/\/\S+?\.js/) || [])[0]) }) });
  function JRT() { return lang() === "uk" ? { rate: "Оцінити вправу (для Sprich-Kern)", ok: "Вдала вправа", bad: "Невдала вправа", saved: "Оцінку збережено" }
    : { rate: "Оценить упражнение (для Sprich-Kern)", ok: "Удачное упражнение", bad: "Неудачное упражнение", saved: "Оценка сохранена" } }
  ["pointerdown", "keydown", "input"].forEach(e_ => document.addEventListener(e_, () => { JR.localAt = Date.now() }, true));
  function jrAns(it) {
    const A = [];
    it.querySelectorAll(".gap.ia-w").forEach(x => A.push(txt(x).trim()));
    const sl = it.querySelector(".ia-slot.ia-c"); if (sl) A.push((sl.dataset.lab || txt(sl)).trim());
    it.querySelectorAll(".sd-pk-ok,.sd-pk-bad").forEach(x => A.push(txt(x).trim()));
    it.querySelectorAll(".ia-build").forEach(b => A.push(bkText(b)));
    it.querySelectorAll("input:not([type=checkbox]):not([type=radio]),textarea").forEach(x => A.push(x.value.trim()));
    return A.join(" ‖ ").slice(0, 400);
  }
  function jrTick() {
    if (!jrOn()) return; const g = G[cur]; if (!g) return;
    if (JR.outl !== location.pathname) { JR.outl = location.pathname;          // состав страницы урока — чтобы видеть, до каких упражнений дошли
      jr({ ev: "outline", ex: G.map(x => ({ num: x.num, kind: x.kind, name: String(x.name || "").slice(0, 60), n: x.el ? [...x.el.querySelectorAll("p,li")].filter(y => y.querySelector(".gap.ia-w,.ia-slot,.ia-build,.sd-pk") && !y.parentNode.closest("p,li")).length : 0, oral: !!x.oral })) }) }
    const sig = location.pathname + "|" + cur + "|" + (g.ck || 0) + "|" + (FX.on ? 1 : 0);
    if (sig !== JR.sig) { JR.sig = sig; jr({ ev: "view", ex: g.num, kind: g.kind, name: String(g.name || "").slice(0, 80), ck: g.ck || 0, n: g.cks ? g.cks.length : 0, u: unitAt(g), scene: !!FX.on }) }
    if (g.kind !== "ex") return;
    const U = g.ckK && g.ckK.U ? g.ckK.U.map(ukU) : [...g.el.querySelectorAll("p,li")].filter(x => x.querySelector(".gap.ia-w,.ia-slot,.ia-build,.sd-pk") && !x.parentNode.closest("p,li"));
    U.forEach((it, i) => { if (!it || !it.isConnected) return; let st = "", a = "";
      try { st = fxItem(g, it); a = jrAns(it) } catch (e) { return }
      const k = location.pathname + "|" + g.num + "#" + i, was = JR.it.get(k), sg = st + "|" + a; if (was === sg) return; JR.it.set(k, sg);
      if (was === undefined && !a) return;                       // пустые пункты при первом взгляде — не событие
      if (st === "bad") JR.bad.set(k, (JR.bad.get(k) || 0) + 1);
      let key = ""; try { const GK = gapKeys(g, it), K = GK ? [GK.some(Boolean) ? GK.join(" ‖ ") : ""] : itemKey(g, it); key = K ? K[0] : "" } catch (e) { }
      jr({ ev: "ans", ex: g.num, i, st, a, key: String(key).slice(0, 200), bad: JR.bad.get(k) || 0, by: Date.now() - JR.localAt < 4000 ? "t" : "s" }) });
  }
  setInterval(jrTick, 1500);
  /* 25.12 (преподаватель: «урок ровно на час»): ⏱ на ободке — что успеть и что пропустить. Файл загружается только у преподавателя в видеоуроке, у ученика — никогда */
  document.addEventListener("sd:pace", () => { rimSync() });
  if (IN_MEET && /\/lessons\/[^/]+\/part\d\.html$/.test(location.pathname)) { let n = 0; const it = setInterval(() => {
    if (!(window.__gm.std && meetRole())) { if (++n > 60) clearInterval(it); return } clearInterval(it);
    if (meetRole() !== "t") return; const s = document.createElement("script"); s.src = PBASE + "pace.js?v=3"; document.body.appendChild(s) }, 1000) }
  /* 25.12: 📐 контролёр раскладки (lay.js) — на каждом экране; здесь — чем он управляет */
  window.__gm.lay = { on: () => ON && !busy && !rgBusy, busy: () => busy || rgBusy, card: () => G[cur] && G[cur].el, num: () => G[cur] ? String(G[cur].num || "") : "", page: () => (G[cur] && G[cur].ck) || 0,
    vid: () => { if (!RG.on || !vidIn() || vidK() < 0) return null; const [b, w] = vidC()[vidK()]; return { l: RG.cx - w / 2, r: RG.cx + w / 2, t: RG.cy - RG.R, b: b - 8 } },
    heal: (n, c) => { const g = G[cur]; if (!g || !RG.on) return ""; const WH = innerWidth + "x" + innerHeight, win = () => { if (vidK() >= 0 && vidK() < vidC().length - 1) { g.vk = vidK() + 1; return true } return false }, font = () => { g.layP = g.layZ || null; g.layZ = [WH, g.fx ? Math.min(rgZ, Math.max(1, rgZ * .9)) : Math.max(.78, rgZ * .9), g.ck || 0]; return true };
      let how = "fit"; if (n > 1) how = n % 2 === 0 ? (win() ? "win" : font() && "font") : (font(), "font"); g.apK = g.fxZk = null; g.fxZ = undefined; ringFit(true, how !== "fit"); return how },
    undo: () => { const g = G[cur]; if (!g || !RG.on) return; g.layZ = g.layP || null; g.apK = g.fxZk = null; g.fxZ = undefined; ringFit(true, true) },      // мельче не помогло — вернуть прежний шрифт
    /* 30.12 (преподаватель: «шрифт стал мельче почему-то»): мелкий шрифт раньше оставался, даже если место уже освободилось. small — похоже ли, что шрифт мельче, чем мог бы быть;
       grow — подобрать заново в том же делении и с теми же окнами; стало крупнее и ничего не налезло (chk) — оставить, иначе вернуть как было (всё за один кадр, без мигания) */
    small: () => { const g = G[cur]; if (!g || !RG.on || !g.cks) return false; const WH = innerWidth + "x" + innerHeight, a = document.activeElement; if (a && a !== document.body && g.el.contains(a) && (a.isContentEditable || /^(INPUT|TEXTAREA)$/.test(a.tagName))) return false;
      return !!(g.layZ && g.layZ[0] === WH) || rgZ < (g.fx ? 1.4 : 1.1) },
    grow: chk => { const g = G[cur]; if (!g || !RG.on || rgBusy || busy) return false; const K = ["layZ", "layP", "apK", "apPi", "apZ", "fxZ", "fxZk", "fxZs", "fxOk", "vk", "vkRd", "tight", "vidOut", "noRing", "bkY"], O = {}, z0 = rgZ, pi = g.pi, ck = g.ck; K.forEach(k => O[k] = g[k]);
      const lz = g.layZ; g.layZ = g.tight = null; g.fxZk = null; g.fxZ = undefined; if (lz) g.apK = null; if (!g.fx && !(g.ckK && (g.ckK.kind === "match" || g.ckK.bk))) rgZ = 9; ringFit(true, true);
      if (RG.on && rgZ > z0 * 1.05 && g.pi === pi && g.ck === ck && (g.vk || 0) === (O.vk || 0) && !g.vidOut === !O.vidOut && chk()) { g.grB = O; g.grZ = z0; return true }
      K.forEach(k => g[k] = O[k]); rgZ = z0; ringFit(true, true); return false },
    ungrow: () => { const g = G[cur]; if (!g || !g.grB || !RG.on) return; const O = g.grB; g.grB = null; Object.keys(O).forEach(k => g[k] = O[k]); if (!g.layZ) g.layZ = [innerWidth + "x" + innerHeight, g.grZ, g.ck || 0]; g.apK = g.fxZk = null; g.fxZ = undefined; ringFit(true, true) },
    cmd: k => { const g = G[cur]; if (!g) return; const WH = innerWidth + "x" + innerHeight; if (k === "fit") { g.layZ = g.vkPin = g.vidOut = g.noRing = null; g.vk = 0; g.vkRd = null } else if (k === "less") { g.vkPin = null; g.vk = Math.min(Math.max(0, vidC().length - 1), Math.max(0, vidK()) + 1) } else { g.vk = Math.max(0, vidK() - 1); g.vkPin = WH } g.apK = g.fxZk = null; g.fxZ = undefined; ringFit(true) } };
  ["lay.js?v=4", "rime.js?v=2"].forEach(f => { const s = document.createElement("script"); s.src = PBASE + f; s.async = true; document.body.appendChild(s) });      // rime.js — 25.12: иней от ошибок и снег от слов на ободке
  function jrRate(g, rb) {
    const L = JRT(); popShow(rb, `<div class="sd-gm-rate"><button type="button" data-v="1" title="${esc(L.ok)}">👍</button><button type="button" data-v="-1" title="${esc(L.bad)}">👎</button></div>`);
    if (popEl.hidden) return;
    popEl.querySelectorAll(".sd-gm-rate button").forEach(b => b.onclick = () => { jr({ ev: "rate", ex: g.num, v: +b.dataset.v }); JR.rated.add(location.pathname + "|" + g.num); popHide(); rdToast(L.saved); rimSync() });
  }
  window.__rd = { seq: g => rdSeq(g || G[cur]), heard: H => rdHeard(H.map(rdN)), st: () => RD, start: () => rdStart(G[cur]), stop: () => rdStop(), mapSend: () => rdMapSend(), hn: () => HN, ckEnd: t => ckEnd(G[cur], rdWords(t)), ckWords: () => ckWords(G[cur]), sw: () => ({ t: [...SW.t.values()], n: SW.els.size, list: (SW.list || []).map(x => x.w) }) };      // для проверки
  /* =================== 🧠 Sprich-Kern · Слух: ответ ученика голосом в видеоуроке (15.12, просьба преподавателя) ===================
     hear.js (Meet, у преподавателя) шлёт фразы ученика «слуху» на Mac (Whisper) и отдаёт результат сюда:
     sdHearCtx() — что на экране, когда ученик заговорил (упражнение, пункты текущего куска, ключи); sdHearRes(r, ctx) — что сделать со сказанным:
     1) пропуски и выборы [A / B] текущего куска — как при чтении вслух (rdAlign): верное слово встаёт само, верный вариант нажимается;
     2) кирпичики — сказал предложение по ключу → кирпичики встают по порядку; 3) пункт целиком совпал с ключом (перевод, говорение с ключом) — «✓ сказано».
     Верно — «колесо» и значок ✓ у пункта у обоих (gm {hv}); в сцене — дальше, как после верного ответа. Неверное ничем не отмечается
     (Whisper может ослышаться) — только записывается в дневник для вечернего разбора. Ответ — оценка для дневника: ok | bad (похоже на попытку ответа) | free. */
  const HV_FILL = /^(äh+m*|ähm+|öhm|ehm+|hm+|mhm|uh+m*|um+|er+m*|erm)$/;
  function hvItems(g) {
    let U = g.cks && g.cks[g.ck] ? g.cks[g.ck].flat() : null;
    if (!U) U = [...g.el.querySelectorAll(".it > p, .it > li, ol > li, ul > li")];
    return U.filter(x => x && x.nodeType === 1 && x.matches("p,li") && !x.closest(".box,.side,.task"));
  }
  const hvNum = it => ((it.querySelector(".n") || {}).textContent || "").trim().replace(/[.)]$/, "");
  window.sdHearCtx = () => {
    const g = G[cur]; if (!g) return null; const its = hvItems(g);
    return { page: location.pathname.split("/").slice(-2).join("/"), les: (location.pathname.match(/lessons\/([^/]+)/) || [])[1] || "", ex: g.num, kind: g.ckK ? g.ckK.kind : "",
      l: khTL(), task: txt(g.el.querySelector("h2") || g.el).replace(/\s+/g, " ").slice(0, 140), items: its.map(hvNum).filter(Boolean).slice(0, 12),
      key: its.flatMap(it => { const GK = gapKeys(g, it, 1); return GK ? GK.filter(Boolean) : itemKey(g, it) || [] }).slice(0, 12), mode: RG.on ? (g.fx ? "scene" : "ring") : (g.mir ? "mirror" : "sheet"), rtext: ckText(g) };
  };
  /* 16.12 (📖 по ожидаемому тексту): текст текущей страницы круга — подсказка Whisper (пропуски — «…», выбор — варианты через «/»; ключей нет) */
  function ckIn(g) { const its = hvItems(g); return t => { const el = t.n ? t.n.parentElement : t.el; return its.some(it => it.contains(el)) } }
  function ckText(g) {
    if (!g || g.kind !== "ex" || rdSpeak(g)) return ""; let out = [];
    try { rdSeq(g).filter(ckIn(g)).forEach(t => out.push(t.t === "w" ? t.n.data.slice(t.a, t.b) : t.t === "g" ? "…" : t.O.map(o => o.W.join(" ")).join(" / "))) } catch (e) { return "" }
    return out.join(" ").replace(/\s+/g, " ").slice(0, 700);
  }
  /* слова текущей страницы по порядку, как их прочтёт ученик: текст, ответы пропусков (ключ), верный вариант выбора */
  function ckWords(g) { const W = [];
    rdSeq(g).filter(ckIn(g)).forEach(t => { if (t.t === "w") W.push(t.w); else if (t.t === "g" && t.A[0]) W.push(...t.A[0]); else if (t.t === "p") { const o = t.O.find(o_ => o_.ok) || t.O[0]; if (o) W.push(...o.W) } });
    return W }
  /* дочитал ли ученик страницу: из 4 последних слов страницы в конце фразы прозвучали по порядку хотя бы 3 */
  function ckEnd(g, H) { const W = ckWords(g); if (W.length < 3) return false; const tail = W.slice(-4), Ht = H.slice(-12); let j = 0, m = 0;
    for (const w of tail) { const i = Ht.slice(j).findIndex(h => rdEq(w, h)); if (i >= 0) { m++; j += i + 1 } } return m >= Math.min(3, tail.length) }
  const kmOn = () => RD.sh && Date.now() - RD.shAt < 75e3;     // у преподавателя идёт 🧠 — вписывает и листает он, браузер ученика только «указатель»
  function hvSim(H, K) {                       // доля слов ключа, сказанных по порядку (с допуском на 1–2 буквы)
    let j = 0, m = 0; for (const k of K) { const i = H.slice(j).findIndex(h => rdEq(k, h)); if (i >= 0) { m++; j += i + 1 } } return K.length ? m / Math.max(K.length, H.length) : 0;
  }
  /* 18.12 (просьба преподавателя): вместо значка «✓🎤» у пункта — лёгкая изморозь по внутреннему краю круга (у обоих экранов: hvMark идёт и собеседнику).
     Изморозь нарастает от края бумаги внутрь (~1 с), держится и тает (~5 с всего). Без круга (телефон, лист) — иней по краю самого пункта.
     Метка .sd-gm-hv у пункта остаётся (невидимая): по ней урок знает, что пункт уже сказан. */
  let hvFr = null, hvFrT = 0;
  function hvFrost(it) {
    const R_ = window.sdRing;
    if (!R_ || !R_.on || !R_.R) { if (!it) return; it.classList.remove("sd-hv-ice"); void it.offsetWidth; it.classList.add("sd-hv-ice"); setTimeout(() => it.classList.remove("sd-hv-ice"), 4300); return }
    if (!hvFr) { hvFr = document.createElement("div"); hvFr.className = "sd-hv-frost"; hvFr.setAttribute("aria-hidden", "true"); document.body.appendChild(hvFr) }
    const rx = R_.Rx || R_.R, ry = R_.R;
    Object.assign(hvFr.style, { left: Math.round(R_.cx - rx) + "px", top: Math.round(R_.cy - ry) + "px", width: Math.round(2 * rx) + "px", height: Math.round(2 * ry) + "px" });
    hvFr.style.setProperty("--fw", Math.round(Math.max(26, ry * .13)) + "px");
    hvFr.classList.remove("on"); void hvFr.offsetWidth; hvFr.classList.add("on");
    clearTimeout(hvFrT); hvFrT = setTimeout(() => hvFr && hvFr.classList.remove("on"), 5400);
  }
  function hvMark(g, it, peer) {
    if (!it || it.querySelector(".sd-gm-hv")) return; const b = document.createElement("span"); b.className = "sd-gm-hv"; b.hidden = true;
    b.title = lang() === "ru" ? "Сказано верно" : "Сказано правильно"; it.appendChild(b); fxPulse(it, "fx-win", 1300); if (g === G[cur]) hvFrost(it);
    if (!peer) try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { hv: { ex: g.num, it: hvNum(it) } } })) } catch (e) { }
  }
  function hvBricks(it, key) {                 // кирпичики по порядку ключа (жадно, длинные куски первыми)
    const ch = [...it.querySelectorAll(".ia-parts .ia-chip:not(.ia-used)")]; if (!ch.length) return false;
    let rest = rdWords(key).join(" "); const out = [];
    while (rest) { const free = ch.filter(c => !out.includes(c)).sort((a, b) => txt(b).length - txt(a).length), c = free.find(c => { const t = rdWords(txt(c)).join(" "); return t && (rest === t || rest.startsWith(t + " ")) });
      if (!c) break; out.push(c); rest = rest.slice(rdWords(txt(c)).join(" ").length).trim() }
    ch.filter(c => !out.includes(c) && !rdWords(txt(c)).length).sort((a, b) => key.lastIndexOf(txt(a).trim()) - key.lastIndexOf(txt(b).trim())).forEach(c => out.push(c));   // «?», «.», «,» — по месту в ключе
    if (rest || out.length !== ch.length) return false;
    out.forEach((c, i) => setTimeout(() => { c.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true })); c.click() }, i * 140)); return true;
  }
  window.sdHearRes = (r, c0) => {
    const g = G[cur]; if (!g || !r) return { v: "none" };
    if (c0 && c0.ex && c0.ex !== g.num) return { v: "late", ex: c0.ex };
    const H = rdWords(r.fixed || r.text).filter(w => !HV_FILL.test(w)); if (!H.length) return { v: "none" };
    /* 16.12 (просьба преподавателя): обучение — от 🧠, он включён всегда: «сказал сам» для 💭, журнал урока; в говорении при 📖 — и контекст подсказок */
    try { hnHitCheck(r.fixed || r.text); jr({ ev: "hsay", ex: g.num, text: String(r.fixed || r.text).slice(0, 400) });
      if (rdSpeak(g) && RD.peer && RD.peer.on && RD.peer.n === g.num) { const W = String(r.fixed || r.text).split(/\s+/).filter(Boolean);
        const said = HN.said.concat(W).slice(-60), its = hvItems(g); hnBrain(g, { n: g.num, tx: said.join(" "), it: (its.length ? its.map(txt).join(" / ") : "").replace(/\s+/g, " ").slice(0, 300) }) } } catch (e) { }
    /* слово, которое этот ученик обычно говорит с ошибкой, а Whisper «причёсывает» (вечернее обучение, model.stu.sus), прозвучало неуверенно — сами не засчитываем */
    if (Array.isArray(r.sus) && r.sus.length && (r.words || []).some(w => r.sus.includes(rdN(w[0])) && +w[3] < .9)) return { v: "unsure", ex: g.num, said: (r.fixed || r.text).slice(0, 300) };
    const its = hvItems(g); let fills = 0, okIt = null, near = 0, keyed = false;
    // 1) пропуски и выборы текущего куска
    const inCk = t => { const el = t.n ? t.n.parentElement : t.el; return its.some(it => it.contains(el)) };
    const seq = rdSeq(g).filter(inCk);
    if (seq.length) { const a = rdAlign(seq, H, 0);
      a.fills.forEach(({ t, opt }) => {
        if (t.t === "g") { if (document.activeElement === t.el || !t.f || t.A.some(A => A.join(" ") === rdWords(txt(t.el)).join(" "))) return; t.el.classList.remove("fx-ok", "fx-wr"); fxFix(g, t.el, t.f, [...t.f].map(() => true)); fills++ }
        else if (opt && !opt.classList.contains("on")) { opt.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true })); opt.click(); fills++ } }) }
    // 2–3) пункт целиком
    const W_ = hvWhole(g, H, its); okIt = W_.okIt; near = W_.near; keyed = W_.keyed;
    const v = fills || okIt ? "ok" : keyed && near >= .34 ? "bad" : "free";
    /* 16.12: 📖 включён (у ученика) — дочитал страницу до конца → через 1,5 с аккуратно следующая страница (листает 🧠, не браузер) */
    if (AUTO && !rdSpeak(g) && RD.peer && RD.peer.on && RD.peer.n === g.num && g.cks && g.ck < g.cks.length - 1 && Date.now() - (RD.kTurn || 0) > 4000 && ckEnd(g, H)) {
      const k0 = g.ck; RD.kTurn = Date.now(); jr({ ev: "turn", ex: g.num, ck: k0 });
      setTimeout(() => { if (G[cur] === g && g.ck === k0) { FX.local = Date.now(); ckGo(k0 + 1) } }, 1500) }
    if (v === "ok") hvOk(g, okIt || its.find(x => seq.some(t => x.contains(t.n ? t.n.parentElement : t.el))), !!okIt);
    return { v, ex: g.num, item: okIt ? hvNum(okIt) : (its.length === 1 ? hvNum(its[0]) : ""), fill: fills, near: +near.toFixed(2), said: (r.fixed || r.text).slice(0, 300) };
  };
  /* пункт целиком совпал с ключом (кирпичики встают сами) — общее для 🧠 «слуха» и 📖 чтения вслух */
  function hvWhole(g, H, its) {
    let okIt = null, near = 0, keyed = false;
    for (const it of its || hvItems(g)) {
      const K = itemKey(g, it) || []; if (!K.length) continue; keyed = true;
      for (const k of K) { const kw = rdWords(k.replace(/\s*\([^)]*\)\s*/g, " ")), s = hvSim(H, kw); near = Math.max(near, s);
        if (s >= .999 || (kw.length >= 5 && s >= .86)) { okIt = it; if (it.querySelector(".ia-parts .ia-chip:not(.ia-used)")) hvBricks(it, k); break } }
      if (okIt) break;
    }
    return { okIt, near, keyed };
  }
  function hvOk(g, it, whole) {
    cheer(); if (it && (whole || !it.querySelector(".gap.ia-w,.ia-pick"))) hvMark(g, it);
    if (whole && g.fx && g.cks && RG.on && !noAuto(it)) { const k0 = g.ck; setTimeout(() => { if (G[cur] === g && g.ck === k0 && g.cks && k0 < g.cks.length - 1) ckGo(k0 + 1) }, 2600) }
  }
  function hvRecv(m) { const g = G.find(x => x.num === m.ex); if (!g) return; const it = [...g.el.querySelectorAll("p,li")].find(x => hvNum(x) === String(m.it)); if (it) { hvMark(g, it, true); if (g === G[cur]) cheer() } }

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
    const M = MREC(); let can = false, st = null; try { can = !window.SD_NOMIC && !!(M && M.can && M.can()); st = can && M.state ? M.state() : null } catch (e) { can = false }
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
    window.__gm.started = true;      // 14.12: site.js показывает страницу (заслон sd-boot), когда play.js запустился и собрал карточки / круг
    if (!GAME_OK) { ON = false; return }
    if (ON) setMode(true); else document.body.appendChild(pill);
    window.addEventListener("resize", () => { if (MENU) { menuClose() } });
    window.__gm.std = { G, S, N, cur: () => cur, go, part: partNo, partName, navHome, navNext, title: txt(page.querySelector(".chap h1") || page.querySelector(".chap")).replace(/^\d+\s*/, ""), sec: secShort, hwt: HWT, tick: stdTick, sheet: () => setMode(false) };
    addEventListener("sd-std", () => { stdTick(); setTimeout(() => ringFit(true), 40) }); addEventListener("resize", stdTick);
    window.__gm.go = go; window.__gm.next = miNext; window.__gm.ck = k => ckGo(k); window.__gm.upd = upd;
    window.__gm.mi = ex => { const g = G[cur]; upd(); if (!g || g.el !== ex) return; g.vidOut = g.noRing = g.apK = g.pi = null; g.vk = g.nrTry = 0; ringLater(20, true) };      /* 25.12: тест «Вгадай!» открылся / закрылся — круг и окна видео подбираются заново */
    window.__gm.groups = G; window.__gm.mode = setMode; window.__gm.menu = menuOpen;
    /* 18.12: для прогона урока перед занятием (tools/test/lesson_run.py) — те же функции проверки, что видит ученик */
    window.__gm.t = { ltPlan, artBad, sameWord, gapCtx, ctxTrim, keyEntry, keyForm, keyAll, fxState, fxItem, bkState, itemKey, bkText, enX, gapKey, hvFrost };
  }
  { let did = false; const s = () => { if (!did) { did = true; start(); vInit() } };
    if ((window.__ia && window.__ia.ready) || (!window.__iaLayer && document.readyState === "complete")) s();
    else { document.addEventListener("ia:ready", s); if (document.readyState === "complete") setTimeout(s, 400); else window.addEventListener("load", () => setTimeout(s, 50)) } }

  /* =================== стили =================== */
  function CSS() { return `@media screen{

/* ⭕ круг v4 (12.12 вечер): холодные спокойные цвета, гладкие края с тенью, иней; внутри — только компоненты упражнения */
html.gm-ring,html.gm-ring body{overflow:hidden!important;height:100%}
html.gm-ring body{background:radial-gradient(circle at 50% 42%,#F3F6FA 0,#E2E8F0 70%,#D6DEE8 100%) fixed!important}
.sd-gm-o{position:fixed;z-index:0;pointer-events:none}
.sd-gm-o1,.sd-gm-o2,.sd-gm-o3{position:absolute;inset:0}
.sd-gm-o svg{display:block}
.sd-gm-bz{stroke-dashoffset:var(--bzo,0);transition:stroke-dashoffset 1s cubic-bezier(.3,1.15,.5,1)}
.sd-gm-bz2{stroke-dashoffset:calc(var(--bzo,0px) * 1.6)}
.sd-gm-gl{opacity:0;stroke-dashoffset:265}
.sd-gm-gl.go{animation:sd-gm-gl 1.4s cubic-bezier(.3,.55,.35,1)}
@keyframes sd-gm-gl{0%{opacity:0;stroke-dashoffset:265}22%{opacity:.85}100%{opacity:0;stroke-dashoffset:520}}
html.gm-sw-l .sd-gm-o1,html.gm-sw-r .sd-gm-o1{animation:gm-ringpulse .8s ease}
@keyframes gm-ringpulse{35%{transform:scale(.992)}70%{transform:scale(1.004)}}
html.gm-ring .page{position:fixed!important;left:var(--rx)!important;top:var(--ry)!important;width:var(--rl)!important;max-width:none!important;margin:0!important;padding:0!important;min-height:0!important;zoom:var(--rz);
 background:none!important;box-shadow:none!important;border:0!important;z-index:2}
html.gm-ring .page>.chap,html.gm-ring .page .lk-stkrow,html.gm-ring .page .lk-stks,html.gm-ring .page .sd-gm-head,html.gm-ring .page .dc-layer,html.gm-ring .page>.pic,
html.gm-ring .page .gm-show h2,html.gm-ring .page .gm-show h3,html.gm-ring .page .gm-show .task:not(.sd-gm-msg),html.gm-ring .page .gm-show .pic,html.gm-ring .page .gm-show .box,html.gm-ring .page .gm-show .side,
html.gm-ring .page .gm-show .sd-va-b,html.gm-ring .page .gm-show .sd-gm-dmic,html.gm-ring .page .gm-show .sd-gm-fbar,html.gm-ring .page .gm-show .sd-gm-rec,html.gm-ring .page .gm-show .lx-ihint{display:none!important}
/* 29.12: текст с рамкой слов (g.bkt) — рамка под текстом */
html.gm-ring .page .gm-show.gm-bkt .side{display:block!important;margin:0 auto!important}
html.gm-ring .page .gm-show.gm-bkt .side>:not(.ia-bank){display:none!important}
html.gm-ring .page .gm-show.gm-bkt .box.ia-bank{display:flex!important;flex-wrap:wrap;justify-content:center;gap:5px 6px;background:none!important;border:0!important;border-top:1.5px solid #DCE4EE!important;border-radius:0!important;box-shadow:none!important;margin:10px auto 0!important;padding:12px 4px 7px!important;transform:none!important;overflow:visible!important}
html.gm .page .gm-bkt .box.ia-bank::before,html.gm .page .gm-bkt .box.ia-bank::after,html.gm-ring.gm-hwt .page .gm-show .box.bank::before,html.gm-ring.gm-hwt .page .gm-show .box.bank::after{display:none!important}
html.gm-ring .page .gm-show.gm-bkt .reading{min-height:var(--bkh,0)}
html.gm-ring .page .gm-show.gm-bkt .reading>p.hint,html:is(.gm-ring,.gm-mir) .gm-bkt .reading p:has(>.gm-sn):not(:has(>.gm-sn:not(.gm-ck-off))){display:none!important}
html.gm-ring .page .gm-show.gm-bkt .reading p{margin-top:0!important;margin-bottom:0!important;line-height:1.66!important}
html.gm .page .gm-bkt .gap.ia-w{min-width:5.2em}
@media(max-height:680px){html.gm-ring .page .gm-show.gm-bkt .reading p{line-height:1.5!important}html.gm-ring .page .gm-show.gm-bkt .box.ia-bank{margin-top:5px!important;padding:6px 2px 4px!important;gap:3px 5px}html.gm-ring .page .gm-bkt .ia-bank .ia-chip{line-height:1.45;padding:0 8px;font-size:14.5px}html.gm-ring .page .gm-bkt .gap.ia-w{min-width:4em}}
html.gm .page .gm-bkt .ia-bank .ia-chip{font-size:14.8px;margin:0;transform:none}
html.gm:not(.gm-ring) .page:has(.gm-bkt.gm-show){overflow:clip!important}
html.gm:not(.gm-ring) .page>.ex.gm-bkt.gm-show{display:block!important}
html.gm:not(.gm-ring) .page .gm-bkt.gm-show>.side{display:contents}
html.gm:not(.gm-ring) .page .gm-bkt.gm-show .box.ia-bank{position:sticky;bottom:calc(var(--bkb,96px) + env(safe-area-inset-bottom,0px));z-index:5;display:flex;flex-wrap:wrap;justify-content:center;gap:6px;margin:12px 0 14px!important;padding:9px 8px;background:rgba(255,255,255,.97)!important;border:1.5px solid #C9D6E4!important;border-radius:16px;box-shadow:0 -6px 18px -8px rgba(40,60,90,.28)!important;transform:none!important}
html.gm-ring.gm-hwt .page .gm-show div:has(>.box.bank){display:flex;flex-direction:column}
html.gm-ring.gm-hwt .page .gm-show div:has(>.box.bank)>.box.bank{order:1;margin:14px auto 0!important}
html.gm-ring.gm-hwt .page .gm-show div:has(>.box.bank)>.box.bank~p.it:has(button){order:2}
html.gm.gm-hwt:not(.gm-ring) .page:has(.gm-show .box.bank){overflow:clip!important}
html.gm.gm-hwt:not(.gm-ring) .page .gm-show div:has(>.box.bank){display:flex;flex-direction:column}
html.gm.gm-hwt:not(.gm-ring) .page .gm-show div:has(>.box.bank)>.box.bank{order:1;position:sticky;bottom:calc(var(--bkb,96px) + env(safe-area-inset-bottom,0px));z-index:5;margin:12px 0!important;padding:7px 6px!important;gap:4px!important;font-size:15px;line-height:1.35;background:rgba(255,255,255,.97)!important;box-shadow:0 -6px 18px -8px rgba(40,60,90,.28)!important;transform:none!important}
html.gm.gm-hwt:not(.gm-ring) .page .gm-show .box.bank::before,html.gm.gm-hwt:not(.gm-ring) .page .gm-show .box.bank::after{display:none!important}
html.gm.gm-hwt:not(.gm-ring) .page .gm-show div:has(>.box.bank)>.box.bank~p.it:has(button){order:2}
html.gm-ring.gm-hwt .page .gm-show .box.bank{display:flex!important;flex-wrap:wrap;justify-content:center;gap:6px;background:none!important;border:0!important;box-shadow:none!important;margin:0 auto 14px!important;max-width:620px}
html.gm-ring.gm-hwt .page .gm-show .task:not(.sd-gm-msg){display:block!important;text-align:center;font-size:14px;line-height:1.4;font-weight:600;color:#4A5876;margin:0 auto 10px!important;max-width:560px}
html.gm-ring.gm-hwt .page .gm-show .task .hwx-more{display:none}
html.gm-ring.gm-hwt .page .gm-show p.it:has(button){text-align:center;margin-top:16px!important}
html.gm-ring.gm-hwt .page .gm-show textarea{width:100%!important;box-sizing:border-box;max-height:30vh;display:block;margin-left:auto!important;margin-right:auto!important}
html.gm-ring.gm-hwt .page .gm-show .it:has(textarea){width:min(600px,100%)}
/* 26.12: низкий экран — поле письма ниже (внутри прокручивается), чтобы план и текст стояли вместе крупным шрифтом */
@media(max-height:860px){html.gm-ring.gm-hwt .page .gm-show textarea{height:clamp(84px,15vh,128px)!important;line-height:1.45}
html.gm-ring.gm-hwt .page .gm-show:has(textarea) .task:not(.sd-gm-msg){line-height:1.3;margin-bottom:6px!important}html.gm-ring.gm-hwt .page .gm-show:has(textarea) .it p{line-height:1.35;margin:3px 0}}
html.gm-ring .page>.ex.gm-card,html.gm-ring .page>.rule.gm-card{display:block!important;background:none!important;border:0!important;box-shadow:none!important;padding:0!important;margin:0!important}
html.gm-ring .page>.ex.gm-card>.lk-fr,html.gm-ring .page .reading>.lk-fr,html.gm-ring .page .reading::before,html.gm-ring .page .reading::after{display:none!important}
html.gm-ring .page .reading{margin:0!important;background:none!important;box-shadow:none!important;border:0!important;padding:0!important}
html.gm-ring .page .gm-show .it,html.gm-ring .page .gm-show .match,html.gm-ring .page .gm-show .reading{margin-left:auto!important;margin-right:auto!important}
html.gm-ring .page>.ex.gm-card *{scrollbar-width:none}
html.gm-ring .page>.ex.gm-card ::-webkit-scrollbar{display:none}
html.gm-ring .gm-lens{margin-left:auto!important;margin-right:auto!important;box-sizing:border-box}
html.gm-ring .page,html.gm-ring .page .gm-show{color:#22303F}
html.gm-ring .gm-ck-off,html.gm-mir .gm-ck-off{display:none!important}
/* 15.12: 💡 ключевые слова урока и новые слова упражнения */
.sd-gm-lw{margin:0 0 10px}
.sd-gm-lwh{display:block;margin:6px 0 5px;font-size:13px;color:#3B4A63}.sd-gm-lwh small{font-weight:500;color:#7A8AA3;font-size:11px;margin-left:4px}
.sd-gm-lwk,.sd-gm-lwn{display:flex;flex-wrap:wrap;gap:5px}
.sd-gm-lwk button,.sd-gm-lwn button{border:1px solid #DDE4EE;background:#F6F8FB;border-radius:9px;padding:3px 8px;font:inherit;font-size:13px;line-height:1.25;cursor:pointer;color:#1C2238;text-align:left}
.sd-gm-lwk button span,.sd-gm-lwn button span{color:#5A6B84}
.sd-gm-lwk button.on{background:#FFF4D6;border-color:#F0C86A;box-shadow:0 1px 0 #E9B949}
.sd-gm-lwn button{background:#EEF7F2;border-color:#CBE6D7}
.sd-gm-lwn i{font-size:12.5px;color:#7A8AA3}
.sd-gm-lwk button:hover,.sd-gm-lwn button:hover{filter:brightness(.97)}
.sd-gm-mp{margin-left:8px;padding:1px 9px;border-radius:999px;background:#E8EEF6;color:#3B4A63;font-size:.86em;font-weight:600}
html.gm-ring .match.gm-m{grid-auto-flow:row dense}
html.gm-ring .gm-show .match{margin-left:auto!important;margin-right:auto!important}
html.gm-ring .gm-show .match:not(:has(>.cb,>.cb1)){grid-template-columns:minmax(0,1fr) minmax(0,1.5fr)!important;column-gap:22px!important;width:auto!important}
html.gm-ring .gm-show .match:not(:has(>.cb,>.cb1)) p{white-space:normal!important}
html.gm-ring .gm-show .match:has(>.cb,>.cb1){grid-template-columns:minmax(min-content,max-content) 34px minmax(min-content,max-content)!important;justify-content:center}
html.gm-ring .page .ex.gm-show .match :is(.ia-ml,.ia-mr,.lx-ml,.lx-mr).gm-mok{box-shadow:inset 0 0 0 3px #2FA35A!important}      /* зелёная рамка — внутрь: снаружи её срезал край страницы у первой и последней строки */
/* 29.12: колонки — по тексту: короткие концы занимают свою ширину, остальное — длинным началам (раньше поровну: начала ломались на 2–3 строки рядом с пустой колонкой, и шрифт падал); слово не рвётся */
html.gm-ring .gm-show .match:has(>.cb,>.cb1)>:is(.gm-mL,.gm-mR,.ia-ml,.ia-mr){text-wrap:balance;overflow-wrap:normal!important;word-break:normal!important}
html.gm-ring .gm-show .match.lx-mline{grid-template-columns:minmax(min-content,max-content) 104px minmax(min-content,max-content)!important;justify-content:center}
/* ситуация (описание) отличается от вопросов и пунктов: курсив, своя подложка и полоска */
html.gm-ring .gm-show .reading.gm-sit{background:linear-gradient(180deg,rgba(226,236,247,.72),rgba(236,242,249,.55))!important;border:0!important;border-left:4px solid #8FA9C6!important;border-radius:4px 14px 14px 4px!important;
 padding:10px 18px!important;font-family:"Lora","Georgia",serif!important;font-style:italic;color:#34506F!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.8)}
html.gm-ring .gm-show .reading.gm-sit p{font-family:inherit!important;color:inherit!important}
html.gm-ring .gm-show .it .hint{font-family:"Lora","Georgia",serif;font-style:italic;color:#46617F;background:rgba(226,236,247,.6);border-radius:8px;padding:1px 8px}
html.gm-ring .match .gm-mL{grid-column:1}html.gm-ring .match .gm-mC{grid-column:2}html.gm-ring .match .gm-mR{grid-column:3;order:var(--mo,0)}
html.gm-mir .match .gm-mL{grid-column:1}html.gm-mir .match .gm-mC{grid-column:2}html.gm-mir .match .gm-mR{grid-column:3;order:var(--mo,0)}html.gm-mir .match.gm-m{grid-auto-flow:row dense}
/* 15.12: сопоставление в круге — без квадратиков посередине, без номеров и букв, без рамок у вариантов: пары соединяются нитками (буквы остаются в разметке — для ключа и печати) */
/* 15.12 (вечер): и «Половинки» (.gm-puz) — без рамок и «замочков»; экран без круга в видеоуроке (html.gm-mir) — так же, как у собеседника в круге */
:is(html.gm-ring,html.gm-mir) .match:is(.gm-m,.lx-mline)>:is(.cb,.cb1){visibility:hidden!important}
:is(html.gm-ring,html.gm-mir) .match:is(.gm-m,.lx-mline)>div>.n{display:none!important}
:is(html.gm-ring,html.gm-mir) .ex .match :is(.ia-ml,.ia-mr,.lx-ml,.lx-mr){border-color:transparent!important;border-style:solid!important;border-radius:12px!important;padding:3px 10px!important;margin:0!important;box-shadow:none}
:is(html.gm-ring,html.gm-mir) .ex .match>:is(.ia-ml,.ia-mr){align-self:center}
:is(html.gm-ring,html.gm-mir) .ex .match :is(.ia-ml,.ia-mr):hover{background:#EAF0F7}
:is(html.gm-ring,html.gm-mir) .ex .match :is(.ia-ml,.ia-mr).ia-c{background:color-mix(in srgb,var(--ia-bd,#7A93B5) 14%,transparent)}
:is(html.gm-ring,html.gm-mir) .ex .match :is(.ia-ml,.ia-mr).ia-sel{background:#E3ECF8;box-shadow:0 0 0 2px #4E78B0!important}
:is(html.gm-ring,html.gm-mir,html) .ex .match :is(.ia-ml,.ia-mr,.lx-ml,.lx-mr).gm-mok{box-shadow:0 0 0 3px #2FA35A!important;transition:box-shadow .2s}
:is(html.gm-ring,html.gm-mir) .gm-puz .match .ia-ml::after{display:none}
.gm-ck-in{animation:gm-ck .45s cubic-bezier(.2,.9,.3,1) both}
@keyframes gm-ck{from{opacity:0;transform:translateX(var(--ckd,26px))}}
.sd-gm-fcap{display:none!important}
html.gm-ring .sd-gm-flip{margin-top:0!important;margin-bottom:0!important}
html.gm-ring .sguide{display:none!important}
html.gm-ring.gm-hwt .sguide.open:has(.sg-bub.exp){display:flex!important;left:14px;right:auto;flex-direction:row-reverse;max-width:min(330px,30vw)}
html.gm-ring.gm-hwt .sguide.open:has(.sg-bub.exp) .sg-bub{border-radius:20px 20px 20px 6px}
@media(max-width:959px){html.gm-hwt.gm .sguide{bottom:86px}}
html.gm-ring .sd-gm-fg{display:flex!important;flex-wrap:wrap;justify-content:center;gap:14px;margin:0 auto}
html.gm-ring .sd-gm-fg>.sd-gm-fc{width:188px;flex:0 0 188px}
html.gm-ring .sd-gm-fb b{font-size:19px}html.gm-ring .sd-gm-fb i{font-size:15.5px}
/* ободок: номера, инструменты, кнопки */
.sd-gm-nav{position:fixed;left:0;top:0;width:0;height:0;z-index:840}
html:not(.gm-ring) .sd-gm-nav,html:not(.gm-ring) .sd-gm-ck,html:not(.gm-ring) .sd-gm-rimb,html:not(.gm-ring):not(.sd-std) .sd-gm-pop{display:none}
.sd-gm-b,.sd-gm-rb,html.gm-ring .sd-gm-bar>button{transition:transform .2s,box-shadow .25s,background .25s,color .25s,border-color .25s}
.sd-gm-b{position:fixed;transform:translate(-50%,-50%);width:40px;height:40px;padding:0;border-radius:50%;border:1px solid rgba(120,142,170,.45);white-space:nowrap;overflow:hidden;
 background:linear-gradient(#FFFFFF,#EEF2F7);color:#3D5068;font:600 12px/1 "Onest",system-ui,sans-serif;letter-spacing:0;cursor:pointer;
 box-shadow:0 1px 0 #fff inset,0 3px 8px -3px rgba(20,35,60,.35)}
.sd-gm-b.done{color:#1F6E5C;border-color:rgba(46,139,122,.55);background:linear-gradient(#F4FBF8,#E3F2EC)}
.sd-gm-b.cur{background:linear-gradient(#4C77A6,#2F5784);border-color:#24476E;color:#fff;box-shadow:0 0 0 2px rgba(90,140,200,.25),0 3px 8px -3px rgba(20,45,80,.55)}
.sd-gm-b:hover,.sd-gm-rb:hover:not(:disabled),html.gm-ring .sd-gm-bar>button:hover:not(:disabled){box-shadow:0 0 0 6px rgba(140,180,225,.35),0 0 22px 2px rgba(150,195,245,.6),0 3px 8px -3px rgba(20,35,60,.35)}
.sd-gm-b:hover{transform:translate(-50%,-50%) scale(1.1)}
.sd-gm-ck{position:fixed;left:0;top:0;width:0;height:0;z-index:850}
.sd-gm-ck[hidden]{display:none}
.sd-gm-ckw{position:fixed;left:0;top:0;pointer-events:none;overflow:visible}
.sd-gm-ckw path{fill:none;stroke:rgba(70,90,118,.6);stroke-width:1.6;stroke-linecap:round}
.sd-gm-ck button{position:fixed;width:20px;height:30px;padding:0;border:0;background:none;cursor:pointer;transform:translate(-50%,-50%) rotate(var(--rot,0deg));transition:transform .2s}
.sd-gm-ck button.sd-gm-pgn{width:auto;height:auto;padding:4px 14px;border-radius:14px;background:#2F6FDB;color:#fff;font:600 14px/1.35 system-ui,sans-serif;white-space:nowrap;transform:translate(-50%,-50%);box-shadow:0 3px 10px rgba(30,60,130,.25)}
.sd-gm-ck button.sd-gm-pgn:hover{transform:translate(-50%,-50%) scale(1.04)}.sd-gm-ck button.sd-gm-pgn.last{background:#E6ECF6;color:#4A5876;box-shadow:none;cursor:default;transform:translate(-50%,-50%)}
.sd-gm-ck button:hover{transform:translate(-50%,-50%) rotate(var(--rot,0deg)) scale(1.15)}
.sd-gm-ck svg{width:20px;height:30px;display:block;overflow:visible;transition:filter .35s}
.sd-gm-ck .b0{fill:#8794A6}
.sd-gm-ck .b1{fill:rgba(240,245,251,.92);stroke:#9AAEC6;stroke-width:1.2;transition:fill .35s,stroke .35s}
.sd-gm-ck .b2{fill:none;stroke:#A9B7C9;stroke-width:1;stroke-linejoin:round}
.sd-gm-ck .b3{fill:#fff;opacity:.75}
.sd-gm-ck button.lit .b1{fill:url(#sd-gm-bg);stroke:#E08A12}
.sd-gm-ck button.lit .b2{stroke:#FFF6D0}
.sd-gm-ck button.lit svg{filter:drop-shadow(0 0 3px rgba(255,186,60,.75)) drop-shadow(0 2px 5px rgba(255,170,40,.45))}
.sd-gm-ck button.on svg{filter:drop-shadow(0 0 5px rgba(255,200,70,.95)) drop-shadow(0 0 12px rgba(255,175,40,.7));animation:sd-gm-glow 2.4s ease-in-out infinite}
.sd-gm-ck button.pop svg{animation:sd-gm-lit .7s ease-out}
@keyframes sd-gm-glow{50%{filter:drop-shadow(0 0 7px rgba(255,210,90,1)) drop-shadow(0 0 16px rgba(255,180,50,.8))}}
@keyframes sd-gm-lit{0%{filter:brightness(2.2) drop-shadow(0 0 14px #FFD35A);transform:scale(1.35)}100%{transform:scale(1)}}
.sd-gm-wait{position:fixed;z-index:880;transform:translate(-50%,-100%);background:rgba(36,52,74,.92);color:#fff;font:600 13px/1 "Onest",system-ui,sans-serif;padding:6px 10px;border-radius:12px;pointer-events:none;animation:gm-pop .2s ease;white-space:nowrap}
.sd-gm-wait[hidden]{display:none}
html.gm-ring .sd-gm-bar>.sd-gm-ok.hold,.sd-gm-ok.hold{animation:sd-gm-hold .45s ease}
@keyframes sd-gm-hold{20%{translate:-6px 0}40%{translate:6px 0}60%{translate:-3px 0}80%{translate:3px 0}}
.sd-gm-o3 svg{display:block}
.sd-gm-rtx{font:600 13px/1 "Unbounded","Onest",system-ui,sans-serif;fill:#4A5F7A;letter-spacing:.16em;text-transform:uppercase}
.sd-gm-rimb{position:fixed;left:0;top:0;width:0;height:0;z-index:850}
.sd-gm-rb{position:fixed;transform:translate(-50%,-50%);width:40px;height:40px;border-radius:50%;border:1px solid rgba(120,142,170,.45);background:linear-gradient(#FFFFFF,#EDF1F6);color:#3D5068;
 font:600 16px/1 system-ui,sans-serif;cursor:pointer;box-shadow:0 1px 0 #fff inset,0 3px 8px -3px rgba(20,35,60,.35)}
.sd-gm-rb:hover:not(:disabled){transform:translate(-50%,-50%) scale(1.1)}
.sd-gm-rb.on{background:linear-gradient(#EAF6F1,#D5EDE3);color:#1F6E5C;border-color:rgba(46,139,122,.6)}
.sd-gm-rb:disabled{opacity:.45;cursor:default}
.sd-gm-pop{position:fixed;z-index:900;background:rgba(255,255,255,.97);border:1px solid #CFD9E5;border-radius:14px;box-shadow:0 18px 40px -14px rgba(20,35,60,.45);padding:14px 16px 12px;
 font:15px/1.5 "Onest",system-ui,sans-serif;color:#22303F;animation:gm-pop .22s ease}
.sd-gm-pop[hidden]{display:none}
@keyframes gm-pop{from{opacity:0;transform:translateY(6px) scale(.97)}}
.sd-gm-popx{position:absolute;right:8px;top:6px;border:0;background:none;font-size:15px;color:#6B7E96;cursor:pointer}
.sd-gm-pt{display:block;margin:0 22px 6px 0;font:600 15px/1.35 "Unbounded","Onest",sans-serif;color:#2F4A6B}
.sd-gm-popb p{margin:0 0 6px}
/* 🎯 сцена (13.12) */
html.fx .page .gm-show .it p.gm-lens:not(.gm-chat),html.fx .page .gm-show .it li.gm-lens{text-align:center!important;line-height:1.55!important;padding-left:0!important;text-indent:0!important}
/* 25.12: чат 1.5 и письмо 1.6 в круге — имя в строке с репликой, поля ровные: место уходит на шрифт */
html.fx .page .gm-show .it p.fx-msg.gm-lens:not(.gm-chat){padding:7px 16px 9px!important;margin-left:auto!important;margin-right:auto!important;line-height:1.45!important}
html.gm-tight .page .gm-show .fx-prev,html.gm-tight .page .gm-show .fx-scn{display:none!important}html.fx .page .gm-show .it p.fx-msg .who{display:inline;margin:0 .5em 0 0;font-size:.68em}html.fx .page .gm-show .it p.fx-msg .fx-prev{margin:0 0 5px;padding:4px 10px;font-size:.74em}
html.fx .page .gm-show .it p .n,html.fx .page .gm-show .it li .n{display:none!important}
html.fx .sd-gm-ck{display:none!important}
html.fx .page .gm-show .gap.ia-w{display:inline-block;min-width:4.4em;border-radius:12px;padding:0 10px;transition:background .25s,box-shadow .25s,color .25s}
html.fx .page .gm-show .gap.l.ia-w{display:block;width:min(100%,30em);margin:.35em auto 0;min-height:1.5em;text-align:left}
html.fx .page .gm-show .sd-gm-msg .gap.l.ia-w{width:100%}
html.fx .page .gm-show .gap.ia-w:empty{background:rgba(226,236,247,.6);box-shadow:inset 0 0 0 2px rgba(110,140,180,.42)}
html.fx-sel .page .gm-show .gap.ia-w:empty{animation:fxPulse 1.1s ease-in-out infinite}
@keyframes fxPulse{0%,100%{box-shadow:inset 0 0 0 2px rgba(109,127,216,.55),0 0 0 0 rgba(109,127,216,.0)}50%{box-shadow:inset 0 0 0 2px rgba(109,127,216,.95),0 0 0 6px rgba(109,127,216,.18)}}
html.fx .page .gm-show .gap.ia-w.fx-hold{color:transparent!important}
.gap.ia-w.fx-land{animation:fxLand .5s cubic-bezier(.3,1.6,.5,1)}
@keyframes fxLand{0%{scale:1.18}100%{scale:1}}
/* 13.12: пропуски — ячейки для ввода (в игре: круг и карточка); исправленные буквы проявляются */
html.gm .page .gm-show .gap{display:inline-block;min-width:4.6em;min-height:1.5em;height:auto!important;line-height:1.4;vertical-align:middle;border:1.5px solid #B4C3D6!important;border-radius:10px!important;background:#FFFFFF!important;
 box-shadow:inset 0 1px 2px rgba(30,50,80,.08)!important;padding:1px 10px!important;margin:1px 3px;font-family:"Onest",system-ui,sans-serif!important;font-size:1em!important;color:#1F3A5F!important;text-align:center;transition:border-color .2s,background .2s,box-shadow .2s}
html.gm .page .gm-show .gap.l{min-width:12em}html.gm .page .gm-show .gap.s{min-width:3em}
html.gm .page .gm-show .gap.ia-w:empty{background:#F6F9FC!important}
html.gm .page .gm-show .gap.ia-w:focus{outline:none;border-color:#4A6FA0!important;box-shadow:0 0 0 3px rgba(74,111,160,.2)!important;background:#FBFDFF!important}
html.gm .page .gm-show .gap.ia-w.ia-c{border-color:var(--ia-bd)!important;background:var(--ia-bg)!important}
html.gm .page .gm-show .gap.ia-w.fx-ok{border-color:#3CB08A!important;background:#EFFAF5!important;color:#1F6E4E!important}
html.gm .page .gm-show .gap.ia-w.fx-wr{border-color:#E07B6A!important;background:#FFF4F1!important;color:#A93E2C!important}
.gap.ia-w .fx-w{white-space:nowrap}.gap.ia-w .fx-c{display:inline-block}.gap.ia-w .fx-fix{color:#0B7A5C;background:rgba(60,190,140,.22);border-radius:3px;animation:fxFix .65s cubic-bezier(.2,.8,.3,1.3) both;animation-delay:calc(var(--i) * 45ms)}
@keyframes fxFix{from{opacity:0;transform:translateY(-9px) scale(1.7)}}
.gm-peer{animation:gmPeer 1.8s ease-out}@keyframes gmPeer{0%,40%{background:rgba(76,119,166,.16);box-shadow:0 0 0 6px rgba(76,119,166,.16)}100%{background:transparent;box-shadow:0 0 0 6px transparent}}
/* 13.12: каждый пункт — по центру круга (блок по своей ширине) */
html.gm-ring .gm-lens{width:fit-content!important}
html.fx .page .gm-show .gap.ia-w.fx-ok{color:#1F6E4E!important;background:rgba(63,163,120,.12)!important;box-shadow:inset 0 -2px 0 rgba(63,163,120,.55)!important}
html.fx .page .gm-show .gap.ia-w.fx-wr{color:#A93E2C!important;background:rgba(214,90,60,.10)!important;box-shadow:inset 0 -2px 0 rgba(214,90,60,.55)!important}
.gap.ia-w.fx-shake{animation:fxShake .5s}
/* 15.12: подсказка перевода — внутри пустой ячейки; номер и подсказка в скобках рядом — спрятаны */
@media screen{
.page .hint:has(+ .gap[data-ph]),.page .sn:has(+ .hint + .gap[data-ph]),.page .ex:has(.gap[data-ph]) .sn:has(+ .gap){display:none!important}
.page .gap[data-ph]{position:relative;min-width:max(4.6em,var(--phw,0em))!important}
.page .gap[data-ph].gm-phe::before{content:attr(data-ph);position:absolute;left:0;right:0;top:50%;transform:translateY(-50%);text-align:center;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
  font:italic 400 .8em/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;color:rgba(70,92,125,.42);pointer-events:none;padding:0 .3em}
.page .gap[data-ph].gm-phe:focus::before{color:rgba(70,92,125,.26)}
.page .gap[data-ph].gm-ph2{max-width:100%;min-height:2.5em!important}.page .gap[data-ph].gm-ph2.gm-phe::before{white-space:normal}
}
/* 15.12: 📖 чтение вслух — место чтения, «изморозь» по краю круга с бликом солнца */
.sd-gm-hv{display:none!important}
@property --fk{syntax:"<number>";inherits:false;initial-value:0}
.sd-hv-frost{position:fixed;z-index:60;pointer-events:none;border-radius:50%;opacity:0;--fw:40px;
  background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='200' height='200'%3E%3Cfilter id='a'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' seed='3'/%3E%3CfeColorMatrix values='0 0 0 0 .5 0 0 0 0 .68 0 0 0 0 .86 0 0 0 3.6 -1.72'/%3E%3C/filter%3E%3Cfilter id='b'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.025 .5' numOctaves='2' seed='9'/%3E%3CfeColorMatrix values='0 0 0 0 .56 0 0 0 0 .73 0 0 0 0 .9 0 0 0 3 -1.3'/%3E%3C/filter%3E%3Crect width='200' height='200' filter='url(%23a)'/%3E%3Cg transform='rotate(38 100 100)'%3E%3Crect x='-60' y='-60' width='320' height='320' filter='url(%23b)' opacity='.95'/%3E%3C/g%3E%3C/svg%3E") 0 0/200px 200px,radial-gradient(closest-side,rgba(205,226,245,0) 72%,rgba(196,221,243,.55) 94%,rgba(232,243,252,.9) 100%);
  -webkit-mask:radial-gradient(closest-side,transparent calc(100% - var(--fw) * var(--fk) - 1px),#000 calc(100% - 1px),transparent 100%);
  mask:radial-gradient(closest-side,transparent calc(100% - var(--fw) * var(--fk) - 1px),#000 calc(100% - 1px),transparent 100%);filter:drop-shadow(0 0 1px rgba(150,190,225,.6))}
.sd-hv-frost.on{animation:sdHvFr 5.4s cubic-bezier(.25,.7,.3,1) forwards}
@keyframes sdHvFr{0%{opacity:0;--fk:0}20%{opacity:1;--fk:1}62%{opacity:.95;--fk:1}100%{opacity:0;--fk:.55}}
.sd-hv-ice{animation:sdHvIce 4.3s ease-out}
@keyframes sdHvIce{0%{box-shadow:inset 0 0 0 0 rgba(170,205,235,0)}20%,60%{box-shadow:inset 0 0 0 1px rgba(160,198,232,.75),inset 0 0 16px 2px rgba(196,222,245,.95)}100%{box-shadow:inset 0 0 0 0 rgba(170,205,235,0)}}
@media (prefers-reduced-motion:reduce){.sd-hv-frost.on{animation-duration:3s}}
/* 16.12: прочитанное не подсвечивается; 📖 активен — изморозь круга мягко мерцает */
.sd-gm-frost.on .fr-c{animation:frIn 1.6s cubic-bezier(.2,.8,.2,1) both,frGlim 3.4s ease-in-out 1.6s infinite}
.sd-gm-frost.on::before{animation:frGlim2 3.4s ease-in-out 1.6s infinite}
@keyframes frGlim{0%,100%{opacity:.82;filter:brightness(1)}50%{opacity:1;filter:brightness(1.14) saturate(1.15)}}
@keyframes frGlim2{0%,100%{opacity:.75}50%{opacity:1}}
@property --fw{syntax:"<length>";inherits:true;initial-value:0px}
.sd-gm-frost{position:fixed;z-index:0;pointer-events:none;border-radius:50%;opacity:0;--fw0:0px;transition:opacity 1.1s ease;overflow:hidden}
.sd-gm-frost.on{opacity:1}
.sd-gm-frost .fr-c{position:absolute;inset:0;border-radius:50%;
  background:radial-gradient(closest-side,transparent calc(100% - var(--fw)),rgba(196,224,246,.22) calc(100% - var(--fw) * .72),rgba(186,218,244,.5) calc(100% - var(--fw) * .4),rgba(226,242,255,.9) calc(100% - 10px),#fff 100%);
  -webkit-mask:url("data:image/svg+xml;charset=utf-8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='f'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.045 .09' numOctaves='4' seed='3'/%3E%3CfeColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 2.6 -.55'/%3E%3C/filter%3E%3Crect width='180' height='180' filter='url(%23f)'/%3E%3C/svg%3E") 0 0/180px 180px,radial-gradient(closest-side,transparent calc(100% - var(--fw)),#000 calc(100% - var(--fw) * .3));
  -webkit-mask-composite:source-in;mask:url("data:image/svg+xml;charset=utf-8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='f'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.045 .09' numOctaves='4' seed='3'/%3E%3CfeColorMatrix values='0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 2.6 -.55'/%3E%3C/filter%3E%3Crect width='180' height='180' filter='url(%23f)'/%3E%3C/svg%3E") 0 0/180px 180px,radial-gradient(closest-side,transparent calc(100% - var(--fw)),#000 calc(100% - var(--fw) * .3));mask-composite:intersect;
  animation:frIn 1.6s cubic-bezier(.2,.8,.2,1) both}
.sd-gm-frost::before{content:"";position:absolute;inset:0;border-radius:50%;box-shadow:inset 0 0 calc(var(--fw) * .35) calc(var(--fw) * .08) rgba(206,230,250,.75),inset 0 0 0 2px rgba(255,255,255,.9)}
.sd-gm-frost .fr-s{position:absolute;inset:-2%;border-radius:50%;
  background:conic-gradient(from 0deg,transparent 0 292deg,rgba(255,248,214,.0) 296deg,rgba(255,250,226,.95) 312deg,rgba(255,255,255,.55) 318deg,transparent 334deg 360deg);filter:blur(3px);
  -webkit-mask:radial-gradient(closest-side,transparent calc(100% - var(--fw) * .5),#000 calc(100% - var(--fw) * .2));mask:radial-gradient(closest-side,transparent calc(100% - var(--fw) * .5),#000 calc(100% - var(--fw) * .2));
  animation:frSun 11s linear infinite;mix-blend-mode:screen}
.sd-gm-frost>b{position:absolute;width:10px;height:10px;margin:-5px}
.sd-gm-frost .fr-w{position:absolute;inset:0}
.sd-gm-frost .fr-h{position:absolute;translate:-50% -50%;display:flex;flex-direction:column;align-items:center;white-space:nowrap;opacity:0;filter:blur(5px);transition:opacity .35s ease,filter .35s ease;transition-delay:var(--d)}
.sd-gm-frost .fr-h.in{opacity:1;filter:blur(0)}
.sd-gm-frost .fr-h.out{opacity:0;filter:blur(6px);transition-duration:.55s;transition-delay:0s}
/* 17.12: «сказанное во льду» — слова ученика и преподавателя сразу, дугой по верху круга */
.sd-gm-frost .fr-sw{position:absolute;inset:0}
.sd-gm-frost .fr-t{position:absolute;translate:-50% -50%;white-space:nowrap;font:600 16px/1.1 "Onest",system-ui,sans-serif;letter-spacing:.01em;opacity:0;filter:blur(4px);scale:1.12;transition:opacity .22s ease,filter .22s ease,scale .3s cubic-bezier(.2,1.3,.4,1),left .35s ease,top .35s ease,rotate .35s ease;text-shadow:0 0 8px rgba(255,255,255,.95),0 0 2px #fff}
.sd-gm-frost .fr-t.in{opacity:var(--o,.8);filter:blur(0);scale:1}
.sd-gm-frost .fr-t.out{opacity:0;filter:blur(5px);transition-duration:.5s}
.sd-gm-frost .fr-t.w-s{color:rgba(20,78,150,1)}.sd-gm-frost .fr-t.w-t{color:rgba(104,58,176,1);font-style:italic}
.sd-gm-frost .fr-t.ch{animation:swCh .4s ease}@keyframes swCh{0%{filter:blur(3px)}100%{filter:blur(0)}}
.sd-gm-frost .fr-h em{font:600 17px/1.15 "Onest",system-ui,sans-serif;font-style:normal;color:rgba(28,58,104,.42);letter-spacing:.01em;text-shadow:0 0 8px rgba(255,255,255,.95)}
.sd-gm-frost .fr-h small{font:500 11.5px/1.2 "Onest",system-ui,sans-serif;color:rgba(60,84,120,.36);text-shadow:0 0 6px rgba(255,255,255,.95)}
.sd-gm-frost .fr-h.s-ai em{color:rgba(84,52,190,.5)}.sd-gm-frost .fr-h.s-both em{color:rgba(150,96,10,.55)}
.sd-gm-frost .fr-h.hit em,.sd-gm-hnbar span.hit b{color:rgba(22,128,70,.75);animation:hnHit 1.6s ease}
@keyframes hnHit{0%{text-shadow:0 0 0 rgba(40,200,110,0)}30%{text-shadow:0 0 14px rgba(40,200,110,.9),0 0 4px #fff}100%{text-shadow:0 0 8px rgba(255,255,255,.95)}}
.sd-gm-hnbar span.s-ai b{color:rgba(84,52,190,.75)}.sd-gm-hnbar span.s-both b{color:rgba(150,96,10,.8)}
.sd-gm-hnst{position:fixed;left:12px;bottom:12px;z-index:900;display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;max-width:min(520px,60vw);padding:6px 12px;border-radius:12px;
  background:rgba(255,255,255,.88);box-shadow:0 2px 10px rgba(30,50,90,.15);font:500 12.5px/1.3 "Onest",system-ui,sans-serif;color:#4A5672;pointer-events:auto}
.sd-gm-rate{display:flex;gap:14px;justify-content:center;padding:4px 6px}.sd-gm-rate button{font-size:30px;line-height:1;border:0;background:rgba(255,255,255,.7);border-radius:14px;padding:8px 14px;cursor:pointer;box-shadow:0 1px 4px rgba(30,50,90,.15)}
.sd-gm-rate button:hover{transform:scale(1.08)}
.sd-gm-hnst b{font-weight:600}.sd-gm-hnst .s-ai b{color:#5434BE}.sd-gm-hnst .s-both b{color:#96600A}.sd-gm-hnst .s-k b{color:#3C5478}.sd-gm-hnst small{flex-basis:100%;color:#8A93A8}.sd-gm-hnst i{font-style:normal}
html:not(.gm-rd) .sd-gm-hnst{display:none}@media print{.sd-gm-hnst{display:none!important}}
@keyframes frHin{from{opacity:0;filter:blur(4px)}to{opacity:1;filter:blur(0)}}
.sd-gm-hnbar{position:fixed;left:50%;bottom:74px;translate:-50% 0;z-index:900;display:flex;flex-wrap:wrap;justify-content:center;gap:6px 14px;max-width:min(680px,94vw);padding:8px 14px;border-radius:14px;
  background:rgba(232,242,252,.82);backdrop-filter:blur(6px);box-shadow:inset 0 0 12px rgba(200,225,248,.9);pointer-events:none;color:rgba(28,58,104,.75);font-size:14px}
.sd-gm-hnbar small{color:rgba(60,84,120,.6)}
.sd-gm-frost>b::before{content:"";position:absolute;inset:0;background:radial-gradient(circle,#fff 0 22%,rgba(255,255,255,.0) 60%);clip-path:polygon(50% 0,58% 42%,100% 50%,58% 58%,50% 100%,42% 58%,0 50%,42% 42%);
  scale:var(--z);animation:frTw 2.8s ease-in-out infinite;animation-delay:var(--d)}
@keyframes frIn{from{--fw:0px;opacity:0}to{opacity:1}}
@keyframes frSun{to{rotate:360deg}}
@keyframes frTw{0%,100%{opacity:0;scale:calc(var(--z) * .4)}45%{opacity:1;scale:calc(var(--z) * 1.25)}}
html.gm-rd:not(.gm-ring) .page .gm-card{box-shadow:inset 0 0 0 2px rgba(190,220,246,.9),inset 0 0 22px 6px rgba(214,234,250,.85)!important;animation:frCard 3.4s ease-in-out infinite}
@keyframes frCard{50%{box-shadow:inset 0 0 0 2px rgba(206,232,252,1),inset 0 0 30px 9px rgba(224,240,252,.95)}}
.sd-gm-toast{position:fixed;left:50%;top:18px;translate:-50% -12px;z-index:1200;max-width:min(520px,92vw);padding:9px 16px;border-radius:14px;background:rgba(28,34,56,.9);color:#fff;font-size:14px;
  box-shadow:0 10px 24px -8px rgba(28,34,56,.5);opacity:0;pointer-events:none;transition:opacity .25s,translate .25s}
.sd-gm-toast.on{opacity:1;translate:-50% 0}
@media (prefers-reduced-motion:reduce){.sd-gm-frost .fr-s,.sd-gm-frost>b::before,.sd-gm-frost.on::before{animation:none}.sd-gm-frost.on .fr-c{animation:frIn 1.6s both}}
/* 15.12: кирпичики — собрано верно / неверно (bkPaint) */
.page .ia-build.fx-ok,html.gm .gm-bricks .ia-build.fx-ok{border-bottom-color:#3FA378!important;background:rgba(63,163,120,.13)!important;box-shadow:0 0 0 2px rgba(63,163,120,.4);border-radius:8px}
.page .ia-build.fx-wr,html.gm .gm-bricks .ia-build.fx-wr{border-bottom-color:#D65A3C!important;background:rgba(214,90,60,.09)!important;box-shadow:0 0 0 2px rgba(214,90,60,.35);border-radius:8px}
.page .ia-build{position:relative}
.page .ia-build.fx-ok::after{content:"✓";position:absolute;right:-12px;top:-12px;width:24px;height:24px;border-radius:50%;background:#3FA378;color:#fff;font:700 14px/24px system-ui,sans-serif;text-align:center;box-shadow:0 2px 6px rgba(31,110,78,.35)}
.ia-build.fx-shake{animation:fxShake .5s}
.ia-build.fx-win{animation:bkWin 1.2s ease-out}
@keyframes bkWin{0%{box-shadow:0 0 0 2px rgba(63,163,120,.4)}30%{box-shadow:0 0 0 2px rgba(63,163,120,.4),0 0 26px 8px rgba(90,200,180,.55)}100%{box-shadow:0 0 0 2px rgba(63,163,120,.4)}}
@keyframes fxShake{0%,100%{translate:0}20%{translate:-7px}40%{translate:6px}60%{translate:-4px}80%{translate:3px}}
.fx-o{display:inline-block;max-width:14em;overflow:hidden;vertical-align:bottom;white-space:pre;transition:max-width .24s ease,opacity .24s ease}
.fx-o.go{max-width:0;opacity:0}
.fx-n{color:#5B4FD0;display:inline-block;white-space:pre;animation:fxType .28s cubic-bezier(.3,1.5,.5,1) both}
@keyframes fxType{0%{opacity:0;translate:0 -.5em;scale:1.4}100%{opacity:1;translate:0;scale:1}}
html.fx .page .gm-show .fx-win{animation:fxWin 1.2s ease-out}
@keyframes fxWin{0%{text-shadow:0 0 0 rgba(90,200,180,0)}30%{text-shadow:0 0 18px rgba(90,200,180,.75)}100%{text-shadow:0 0 0 rgba(90,200,180,0)}}
html.fx .page .gm-show .gm-ck-in{animation:fxWheel .62s cubic-bezier(.2,.8,.2,1) both!important;transform-origin:50% 320%}
@keyframes fxWheel{0%{opacity:0;rotate:var(--ckr,7deg)}100%{opacity:1;rotate:0deg}}
.sd-fx{position:fixed;inset:0;pointer-events:none;z-index:830}
.sd-fx .sd-fx-bk{position:static!important;display:block!important;border:0!important;background:none!important;padding:0!important;margin:0!important;box-shadow:none!important;font-size:calc(17px * var(--fxs,1))!important}
.sd-fx .sd-fx-bk .ia-chip{position:absolute!important;margin:0!important;pointer-events:auto;white-space:nowrap!important;max-width:none!important;line-height:2!important;padding:0 15px!important;font-size:1em!important;
 border:1.5px solid #B9C8DA;background:#fff;color:#22344C;border-radius:999px!important;box-shadow:0 7px 16px -9px rgba(27,42,68,.5),inset 0 1px 0 #fff;rotate:var(--fr,0deg);
 animation:fxBob 5.2s ease-in-out var(--fd,0s) infinite;transition:left .5s cubic-bezier(.3,.9,.3,1),top .5s cubic-bezier(.3,.9,.3,1),box-shadow .2s,opacity .3s,scale .2s}
.sd-fx .sd-fx-bk .ia-chip:hover{scale:1.07;box-shadow:0 10px 20px -9px rgba(27,42,68,.6),0 0 0 3px rgba(150,175,210,.35)}
.sd-fx .sd-fx-bk .ia-chip.ia-used{display:none!important}
.sd-fx .sd-fx-bk .ia-chip{transition:left .4s cubic-bezier(.3,.7,.3,1),top .4s cubic-bezier(.3,.7,.3,1)}
.sd-fx .sd-fx-bk .ia-chip.ia-sel{scale:1.12;animation-play-state:paused;box-shadow:0 0 0 3px #6D7FD8,0 12px 24px -8px rgba(80,90,200,.55)!important}
@keyframes fxBob{0%,100%{translate:0 0}50%{translate:0 -5px}}
.sd-fx-bd{position:absolute;pointer-events:auto;width:16px;height:16px;margin:-8px 0 0 -8px;border-radius:50%;border:0;padding:0;background:#D3DCE7;box-shadow:inset 0 1px 2px rgba(0,0,0,.14);cursor:pointer;
 transition:width .3s,height .3s,margin .3s,background .3s,box-shadow .3s;display:flex;align-items:center;justify-content:center}
.sd-fx-bd:hover{box-shadow:0 0 0 4px rgba(62,90,128,.18)}
.sd-fx-bd.s-part,.sd-fx-bd.s-fill{background:#A9B8CB}
.sd-fx-bd.s-seen{background:#E9F1F8;box-shadow:inset 0 0 0 2px #A9C3DA}
/* 🎧 лото по шагам */
html.gm .page .ex table.gm-lt{display:flex;flex-direction:column;align-items:center;gap:9px;width:100%;margin:8px auto 0!important;border:0}
.gm-lt tbody,.gm-lt tr{display:contents}.gm-lt+.ia-badge{display:none!important}
html.gm .page table.loto.gm-lt td{display:block;box-sizing:border-box;width:min(100%,21em);padding:8px 18px;border:1.5px solid #C3D0E3;border-radius:16px;background:#fff;color:#22344C;line-height:1.3;box-shadow:0 6px 16px -12px rgba(27,42,68,.55);
 transition:opacity .5s,transform .5s,filter .5s,background .25s,border-color .25s}
html.gm .page table.loto.gm-lt td:hover{border-color:#34507A;background:#F4F8FD}
html.gm .page table.loto.gm-lt td.lt-no{display:none}
html.gm .page table.loto.gm-lt.lt-wait td{opacity:0;transform:translateY(14px) scale(.94);transition:none}
html.gm .page table.loto.gm-lt.lt-in td:not(.lt-go){animation:ltIn .55s cubic-bezier(.2,.9,.3,1.2) backwards;animation-delay:calc(var(--i,0) * 130ms)}
html.gm .page table.loto.gm-lt td.lt-ok{background:#DDF3E4;border-color:#3A9550;box-shadow:0 0 0 3px rgba(58,149,80,.16)}
html.gm .page table.loto.gm-lt td.lt-bad{background:#FFF0DC;border-color:#D9822B;box-shadow:none;animation:fxShake .5s!important}
html.gm .page table.loto.gm-lt td.lt-go{opacity:0;transform:scale(.86);filter:blur(5px);pointer-events:none}
@keyframes ltIn{from{opacity:0;transform:translateY(18px) scale(.92)}}
.lt-ask{display:flex;align-items:center;justify-content:center;gap:10px;margin:10px auto 0;position:relative;min-height:1.7em}
.lt-ask b{flex:none;width:1.6em;height:1.6em;border-radius:50%;background:#7357F6;color:#fff;font:700 .62em/1.6em system-ui,sans-serif;text-align:center}
.lt-ask b,.lt-ask span{transition:opacity .4s}.lt-ask.wait b,.lt-ask.wait span{opacity:0;transition:none}
.lt-ask button{display:none}.lt-ask.wait button{position:absolute;inset:0;margin:auto;width:74px;height:44px;border:0;background:none;padding:0;display:flex;align-items:center;justify-content:center;gap:8px;cursor:pointer}
.lt-ask button i{width:9px;height:9px;border-radius:50%;background:#B9C6D8;animation:ltDot 1.5s ease-in-out infinite alternate}.lt-ask button i:nth-child(2){animation-delay:-.5s}.lt-ask button i:nth-child(3){animation-delay:-1s}
.lt-ask button:focus-visible{outline:2px solid #34507A;border-radius:14px}
@keyframes ltDot{from{opacity:.35}to{opacity:1}}
.page .it>p.lt-off{display:none!important}
@media print{.lt-ask{display:none!important}}
.sd-fx-snow{position:fixed;z-index:3700;pointer-events:none;width:0;height:0}
.sd-fx-snow i{position:absolute;left:-.5em;top:-.6em;font-style:normal;color:#8EC5DD;font-size:calc(17px * var(--s,1));text-shadow:0 0 6px #fff;animation:fxSn 1.25s cubic-bezier(.2,.7,.3,1) both}
@keyframes fxSn{0%{opacity:0;translate:0 0;scale:.3}15%{opacity:1}100%{opacity:0;translate:var(--dx) var(--dy);scale:1;rotate:140deg}}
html.fx .page .gm-show .fx-rv{animation:fxMsg .38s cubic-bezier(.2,.8,.3,1.2) calc(var(--fxi,0) * .75s + .15s) both}
@keyframes fxMsg{0%{opacity:0;translate:0 10px;scale:.94}100%{opacity:1;translate:0;scale:1}}
html.fx .page .gm-show .sd-gm-msg.them.fx-rv::after{content:"• • •";position:absolute;inset:0;border-radius:inherit;background:#fff;display:flex;align-items:center;padding-left:16px;color:#8A9BB0;font-size:18px;
 animation:fxDots .75s calc(var(--fxi,0) * .75s + .15s) both}
@keyframes fxDots{0%,78%{opacity:1}100%{opacity:0;visibility:hidden}}
.sd-fx-bd.s-bad{background:#EDB45E}
.sd-fx-bd.s-ok{background:radial-gradient(circle at 35% 30%,#fff,#D4EEF8 55%,#8EC5DD);box-shadow:0 0 0 1.5px #9CC9DD,0 0 10px rgba(140,200,230,.85);animation:fxFrost .7s ease-out}
.sd-fx-bd.s-ok i::before{content:"❄";font-style:normal;font-size:10px;line-height:1;color:#4F86A8}
.sd-fx-bd.cur{width:28px;height:28px;margin:-14px 0 0 -14px;box-shadow:0 0 0 4px rgba(62,90,128,.18),0 4px 10px -4px rgba(27,42,68,.5)}
.sd-fx-bd.cur:not(.s-ok){background:#3E5A80}
.sd-fx-bd.cur.s-ok i::before{font-size:15px}
@keyframes fxFrost{0%{scale:.6;filter:brightness(1.6)}60%{scale:1.25}100%{scale:1;filter:none}}
.sd-fx-fly{position:fixed;z-index:3800;pointer-events:none;padding:0 15px;line-height:2;border:1.5px solid #B9C8DA;border-radius:999px;color:#22344C;white-space:nowrap;font-family:var(--sd-font,"Golos Text",sans-serif);box-shadow:0 16px 28px -10px rgba(27,42,68,.55)}
.sd-fx-aur{position:fixed;z-index:825;pointer-events:none;border-radius:50%;overflow:hidden}
.sd-fx-aur i{position:absolute;inset:-25%;background:conic-gradient(from 0deg,transparent 0 12%,rgba(80,200,170,.30) 22%,rgba(120,140,240,.26) 33%,transparent 46% 62%,rgba(90,210,200,.26) 75%,rgba(170,140,240,.2) 84%,transparent 94%);filter:blur(22px);animation:fxAur 3.1s ease-out forwards}
@keyframes fxAur{0%{opacity:0;rotate:-50deg}25%{opacity:1}100%{opacity:0;rotate:160deg}}
html.gm-ring .sd-gm-bar>button.fx-call{animation:fxCall 1s ease-in-out 3}
@keyframes fxCall{0%,100%{box-shadow:0 0 0 0 rgba(63,163,91,0)}50%{box-shadow:0 0 0 10px rgba(63,163,91,.28),0 0 26px rgba(63,163,91,.5)}}
@media (prefers-reduced-motion:reduce){.sd-fx .sd-fx-bk .ia-chip{animation:none}}
.sd-gm-pic{margin:0 0 8px;text-align:center}.sd-gm-pic img,.sd-gm-pic svg{display:block;width:100%;height:auto;max-height:62vh;object-fit:contain;border-radius:10px}
.sd-gm-pop{max-height:calc(100vh - 20px);overflow:auto;cursor:grab}.sd-gm-pop.drag{cursor:grabbing;user-select:none}
.sd-gm-pic img{width:auto;max-width:100%;margin:0 auto}
.sd-gm-ph{background:#F4F7FB;border:1px solid #DCE4EE;border-radius:10px;padding:8px 10px;margin:6px 0}
.sd-gm-ph p{margin:2px 0}
.sd-gm-bankslot .box.ia-bank{display:flex!important;flex-wrap:wrap;gap:4px;margin:0 0 6px;padding:6px;background:#F4F7FB;border:1px solid #DCE4EE;border-radius:10px}
.sd-gm-bankslot .ia-chip{font-size:15px;cursor:pointer}
.sd-gm-bankslot .ia-chip.ia-sel{box-shadow:0 0 0 3px rgba(62,104,150,.35);border-color:#3E6896}
html.gm-ring .page .gm-show .ia-w{min-width:3.2em}
html.gm-ring .sd-gm-bar{display:contents!important}
html.gm-ring .sd-gm-bar>button{position:fixed!important;transform:translate(-50%,-50%)!important;z-index:850;margin:0!important}
html.gm-ring .sd-gm-bar>button[hidden],html.gm-ring .sd-gm-bar>.sd-gm-memob{display:none!important}
html.gm-ring .sd-gm-bar>.sd-gm-prev{width:40px;height:40px;border-radius:50%;padding:0;background:linear-gradient(#FFFFFF,#EDF1F6);border:1px solid rgba(120,142,170,.45);color:#3D5068;box-shadow:0 3px 8px -3px rgba(20,35,60,.35)}
html.gm-ring .sd-gm-bar>.sd-gm-skip{width:40px;height:40px;padding:0;display:grid;place-items:center;background:linear-gradient(#FFFFFF,#EDF1F6);border:1px solid rgba(120,142,170,.45);color:#3D5068;border-radius:50%;box-shadow:0 3px 8px -3px rgba(20,35,60,.35)}
.sd-gm-i,.sd-gm-okr{display:none}
.sd-gm-i{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
html.gm-ring .sd-gm-skip .sd-gm-i{display:block}
html.gm-ring .sd-gm-skt,html.gm-ring .sd-gm-ok .sd-gm-okt,html.gm-ring .sd-gm-ok .sd-gm-okn,html.gm-ring .sd-gm-ok .sd-gm-okm{display:none!important}
html.gm-ring .sd-gm-bar>.sd-gm-ok{width:40px;height:40px;padding:0!important;border-radius:50%!important;display:grid!important;place-items:center;gap:0}
html.gm-ring .sd-gm-ok .sd-gm-okr{display:block;position:absolute;inset:-4px;width:48px;height:48px;fill:none;stroke-width:4;overflow:visible}
html.gm-ring .sd-gm-ok .sd-gm-okr circle{stroke:rgba(255,255,255,.55)}
html.gm-ring .sd-gm-ok .sd-gm-okr circle.fg{stroke:#7FD1B3;stroke-linecap:round;transition:stroke-dasharray .4s}
html.gm-ring .sd-gm-ok .sd-gm-ic{display:block;width:20px;height:20px;stroke-width:2.6}
html.gm-ring .sd-gm-ok.more .sd-gm-ic{display:none}
html.gm-ring .sd-gm-ok.more .sd-gm-in{display:block;width:20px;height:20px;stroke-width:2.6}
html.gm-ring .sd-gm-bar>.sd-gm-cmp{width:40px;height:40px;background:#fff;border-radius:50%;box-shadow:0 3px 8px -3px rgba(20,35,60,.35)}
html.gm-ring .sd-gm-cmp svg{width:40px;height:40px}html.gm-ring .sd-gm-cnt{font-size:10px;right:-8px;bottom:-5px;padding:2px 4px}
html.gm-ring .sd-gm-bar>.sd-gm-ok{background:linear-gradient(#3F8E78,#2D6F5D)!important;border-color:#255E4F!important;color:#fff!important;box-shadow:0 3px 8px -3px rgba(20,70,55,.55)}
.sd-gm-okm{display:none}
.sd-gm-cb2{margin-top:6px}.sd-gm-lnk{font:600 13px/1 "Onest",system-ui,sans-serif;color:#2F5784;text-decoration:none;border:1px solid #C9D6E5;background:#fff;border-radius:16px;padding:7px 11px;white-space:nowrap}
.sd-gm-lnk:hover{background:#EEF3F9}
.sd-gm-ok.nx .sd-gm-okm{display:inline}
.sd-gm-ok.nx .sd-gm-okt,.sd-gm-ok.nx .sd-gm-okn{display:none}
html.gm-ring .sd-gm-ok.more{background:linear-gradient(#4C77A6,#2F5784)!important;border-color:#24476E!important}
html.gm-ring .sitebar{position:fixed!important;top:auto!important;bottom:var(--rsb,6px)!important;left:0;right:0;padding:0 14px!important;z-index:860}
html.gm-ring .sitebar .sb-dock{max-width:max-content}
html.gm-ring .sd-gm-pill{display:none}
html.gm-ring.gm-scene body{background:var(--gm-scene) center bottom/cover no-repeat fixed,#E4EEF6!important}
.sd-gm-snow{position:fixed;inset:0;pointer-events:none;z-index:1;overflow:hidden}
.sd-gm-snow i{position:absolute;top:-12px;border-radius:50%;background:#fff;box-shadow:0 0 3px rgba(255,255,255,.9);animation-name:sd-gm-fall;animation-timing-function:linear;animation-fill-mode:both;will-change:transform}
@keyframes sd-gm-fall{to{transform:translate(var(--dx,0),calc(100vh + 24px))}}
@media (prefers-reduced-motion:reduce){.sd-gm-snow{display:none}.sd-gm-bz{transition:none}.gm-ck-in,html.gm-sw-l .sd-gm-o1,html.gm-sw-r .sd-gm-o1{animation:none}}
.sd-gm-pill{position:fixed;left:50%;bottom:14px;transform:translateX(-50%);z-index:870;font:700 15px/1 var(--sd-font,"Golos Text",system-ui,sans-serif);padding:11px 20px;border-radius:24px;border:2px solid #E39A2D;background:#fff;color:#B4650B;box-shadow:0 8px 24px -10px rgba(120,70,0,.45);cursor:pointer}
.sd-gm-pill:hover{background:#FFF4DE}
html.gm-ring .page .gm-show .sd-gm-dh,html.gm-ring .page .gm-show .sd-gm-fbar>span,html.gm-ring .page .gm-show .goal,html.gm-ring .page .gm-show .subt,html.gm-ring .page .gm-show .note,html.gm-ring .page .gm-show .tip,html.gm-ring .page .gm-show .intro,html.gm-ring .page .gm-show .meta,html.gm-ring .page .gm-show .lead,
html.gm .page>.gm-x:not(.gm-show),html.gm .page>.sc-bar:not(.gm-show),html.gm .page>.subt,html.gm-ring .page>.sc-bar,html.gm .page>.ex:not(.gm-show),html.gm .page>.sec,html.gm .page>.lvl,html.gm .page>.rule:not(.gm-show),html.gm .page>.pic:not(.gm-show),html.gm .page>.dc-ground,html.gm .page>.lnav,html.gm .page>.foot,html.gm .page>.ex.lx-ghost{display:none!important}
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
.sd-gm-ebt button:disabled{opacity:.85;cursor:default}
.sd-gm-ehw{margin:-2px 0 12px;font-size:14px;line-height:1.35;color:#9A5B00;font-weight:600}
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
.sd-gm-ddots{display:flex;gap:4px}.sd-gm-ddots i{width:8px;height:8px;border-radius:50%;background:#EDE3CF}.sd-gm-ddots i.a{background:#E39A2D}.sd-gm-ddots i.a.ok{background:#3FA35B}.sd-gm-ddots i.a.bad{background:#D9577A}
.sd-gm-dcard{transition:border-color .2s,background-color .2s}.sd-gm-dcard.ok{border-color:#3FA35B;background:#E9F7EC}.sd-gm-dcard.bad{border-color:#D9577A;background:#FFF1F3}.sd-gm-dcard.fx-shake{animation:fxShake .5s}
.sd-gm-db.ok,.sd-gm-db.l.ok,.sd-gm-db.r.ok{border-color:#3FA35B;background:#E9F7EC;color:#22663A;box-shadow:0 0 0 3px rgba(63,163,91,.25)}.sd-gm-db.bad,.sd-gm-db.l.bad,.sd-gm-db.r.bad{border-color:#D9577A;background:#FFF1F3;color:#9A2342}.sd-gm-ddots i.c{outline:2px solid #7357F6;outline-offset:1px}
.sd-gm-dagain{font:600 14px var(--sd-font,inherit);border:1.5px solid #F2CF8E;background:#fff;color:#7A5200;border-radius:16px;padding:7px 14px;cursor:pointer;margin-top:8px}
@media (max-width:700px){html.gm .sd-gm-deck{margin-left:0}.sd-gm-dde{font-size:17px}}
/* 2.5 кирпичики */
html.gm .gm-bricks .ia-chip{--bc:#F6B73C;position:relative;background:var(--bc)!important;border:0!important;color:#2F2C28;font-weight:600;border-radius:6px;padding:3px 12px 2px;margin:9px 4px 6px;
 box-shadow:inset 0 -5px 0 rgba(0,0,0,.16),inset 0 2px 0 rgba(255,255,255,.5),0 6px 10px -6px rgba(60,40,0,.6);transform:perspective(400px) rotateX(10deg)}
html.gm .gm-bricks .ia-chip::before{content:"";position:absolute;left:8px;right:8px;top:-6px;height:7px;background:radial-gradient(circle at 6px 4px,var(--bc) 0 4px,transparent 4.5px) 0 0/16px 7px repeat-x;filter:brightness(.97);opacity:.95}
html.gm .gm-bricks .ia-build{min-height:2.6em;border-bottom:3px solid #C8B898;background:repeating-linear-gradient(90deg,rgba(242,207,142,.18) 0 18px,transparent 18px 36px);border-radius:4px 4px 0 0;padding:4px}
/* 25.12 (жалоба: «кирпичики и строка налезают друг на друга на ноутбуке»): кирпичики и линейка — отдельные блоки с постоянным зазором, а не слова в одной строке */
.page .gm-bricks .ia-parts{display:flex;flex-wrap:wrap;align-items:center}.page .gm-bricks .ia-parts:empty,.page .gm-bricks .ia-parts+br{display:none}.page .gm-bricks .ia-build{display:flex;width:fit-content;min-width:min(260px,100%);margin:.75em 0 .3em;box-sizing:border-box}
html.gm-ring .page .gm-show.gm-bricks .ia-parts,html.gm-ring .page .gm-show .gm-bricks .ia-parts,html.gm-ring .page .gm-bricks .ia-build{justify-content:center}html.gm-ring .page .gm-bricks .ia-build{margin-left:auto;margin-right:auto;min-width:min(17em,100%)}
html.gm .gm-bricks .ia-chip.gm-drop{animation:gm-brick .45s cubic-bezier(.3,1.5,.5,1)}
@keyframes gm-brick{0%{transform:perspective(400px) translateY(-24px) rotateX(40deg) rotate(-6deg);opacity:.4}100%{transform:perspective(400px) rotateX(10deg)}}
/* мессенджер */
html.gm .gm-chatx .it>p.gm-chat{display:flex;flex-direction:column;gap:6px;padding:10px 12px;margin:0 0 12px;border-radius:18px;background:linear-gradient(180deg,#F4F7FB,#EEF3F9);border:1.5px solid #DCE6F2}
.sd-gm-msg,.sd-gm-kw{display:block}
html.gm .gm-chat>.n{align-self:flex-start;font-size:12.5px;color:#857E73;min-width:0}html.gm .sd-gm-kw .n{min-width:0;margin-right:6px;font-weight:700}
html.gm .sd-gm-kw{align-self:center;font-size:13.5px;color:#5B4A2E;background:#FFF1D6;border:1.5px dashed #E3C37E;border-radius:12px;padding:2px 10px}
html.gm .sd-gm-kx{display:inline-block;overflow:hidden;width:14px;height:1em;vertical-align:middle;color:transparent!important;font-size:0}html.gm .sd-gm-kx:last-child{width:0}
html.gm .sd-gm-msg{position:relative;max-width:88%;padding:7px 12px;border-radius:16px;line-height:1.5;box-shadow:0 2px 0 rgba(0,0,0,.05)}
html.gm .sd-gm-msg.them{align-self:flex-start;background:#fff;border-radius:16px 16px 16px 4px;padding-right:38px}
html.gm .sd-gm-msg.me{align-self:flex-end;background:#DCF5D9;border-radius:16px 16px 4px 16px;min-width:min(320px,88%)}
html.gm .sd-gm-msg.me .gap{min-width:100%!important;display:block}
html.gm .sd-gm-msg .hint{display:block;font-size:13.5px}
.sd-gm-who{display:block;font-size:12px;font-weight:700;color:#3D86D6}.me .sd-gm-who{color:#2E8A4A}
.sd-gm-say{position:absolute;right:6px;top:6px;border:0;background:#EEF3F9;border-radius:50%;width:26px;height:26px;cursor:pointer;font-size:13px;line-height:26px;padding:0}
html:not(.gm) .sd-gm-say{display:none}
html:not(.gm) .sd-gm-msg,html:not(.gm) .sd-gm-kw{display:block}
/* 3.4 картинка */
.sd-gm-kb{display:block;overflow:hidden;border-radius:4px}
.gm-nw{white-space:nowrap}.gm-nw .gap{white-space:normal}
.gm-picin{display:none}html.gm-ring .page .gm-show.gm-picx .gm-picin{display:block;margin:0 auto;text-align:center}
html.gm-ring .page .gm-show.gm-picx .gm-picin img,html.gm-ring .page .gm-show.gm-picx .gm-picin svg{display:block;width:100%;height:auto;max-height:calc(var(--gmpx,560px) / var(--rz,1));object-fit:contain;border-radius:14px;margin:0 auto;box-shadow:0 14px 34px -18px rgba(27,42,68,.55)}
html.gm-ring .page .gm-show.gm-picx .it{display:none!important}
.sd-gm-picq{font-size:1.06em;line-height:1.5;margin-bottom:10px!important}.sd-gm-picq p{margin:2px 0}.sd-gm-pqs{display:flex;flex-wrap:wrap;gap:6px;margin:5px 0 2px}.sd-gm-pqo{display:inline-block;padding:4px 11px;border:1.5px solid #C3D0E3;border-radius:14px;background:#fff;color:#2C4566;font-weight:600;line-height:1.35;cursor:pointer;transition:background .15s,border-color .15s}.sd-gm-pqo:hover,.sd-gm-pqo:focus-visible{border-color:#7357F6}.sd-gm-pqo.on{background:#FFE6A8;border-color:#D99A00;color:#2F2C28}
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
.sd-sd-side{font-size:14px;color:#5B4A2E}.sd-gm-scales.win .sd-sd-side b{color:#3FA35B}
.sd-gm-said{display:none}html.gm .sd-gm-said{display:inline-block;margin-left:8px;font:600 12.5px var(--sd-font,inherit);border:1.5px solid #F2CF8E;background:#fff;color:#857E73;border-radius:12px;padding:2px 9px;cursor:pointer;vertical-align:1px}
html.gm .sd-gm-said.on{background:#3FA35B;border-color:#3FA35B;color:#fff}
@media (max-width:700px){html.gm .sd-gm-scales{margin-left:0}}
@media (max-width:520px){.sd-gm-ge{display:none}html.gm .sd-gm-gauge{max-width:100%}}
@media (prefers-reduced-motion:reduce){html.gm *{animation:none!important;transition:none!important}}
}
/* 🎤 ответ голосом */
.sd-bl{color:inherit;white-space:nowrap}.sd-bl[data-v]{display:inline-block;font-size:0;animation:sdBl .42s cubic-bezier(.2,.9,.3,1.2)}.sd-bl[data-v]::after{content:attr(data-v);font-size:var(--blf,1rem);font-weight:700;color:#5B41DB;border-bottom:2px solid rgba(115,87,246,.4)}
.sd-pk-ok .sd-bl[data-v]::after{color:#14614B;border-color:rgba(31,140,98,.5)}.sd-pk-bad .sd-bl[data-v]::after{color:#A93E2C;border-color:rgba(214,90,60,.5)}@keyframes sdBl{from{translate:0 8px}}
.page p.sd-blp>.ia-pick,.page li.sd-blp>.ia-pick{display:flex;width:fit-content;max-width:100%;margin-top:.5em}html.gm-ring .page .gm-show p.sd-blp>.ia-pick{margin-left:auto;margin-right:auto}.page .sd-blf.sd-pk-ok>.ia-pick{opacity:0;transition:opacity .35s .5s;pointer-events:none}
@media(prefers-reduced-motion:reduce){.sd-bl[data-v]{animation:none}}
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
