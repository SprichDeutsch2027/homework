/* Sprich Deutsch · общая шапка сайта и персонаж-помощник.
   Подключается одной строкой на любой странице сайта: <script src="(путь к корню)/site.js" defer></script>
   Шапка с разделами — одна и та же везде; меняется только то, что под ней.
   Помощник — персонаж из наших анимаций в углу экрана: коротко объясняет, что делать в этом разделе
   (первый раз — сам, потом — по нажатию на персонажа). */
(function () {
  if (window.__siteHeader) return; window.__siteHeader = true;
  /* 14.12 (ночь): без вспышки старого дизайна. Заслон в <head> (tools/sd_boot.py; новые страницы — его вставляет sw.js) прячет страницу,
     пока новый вид не собран: site.css и fonts.css загружены, круг страницы готов (ring.js / play.js). Тогда — window.sdShow(). Не дольше 1,8 с. */
  /* 25.12 (13:39, преподаватель: «микрофон убрать во время видеозанятий, для самостоятельных упражнений дома можем оставить»).
     MICL — что с микрофоном на странице:
       "off" — на видеоуроке (страница в рамке meet.html на любой глубине или звонок идёт в другой вкладке: localStorage sd_meet_live) и на страницах самого урока (lessons/…: они открыты на занятии и без нашего звонка);
       "rec" — домашнее задание: только запись своего ответа в «Говорении»; ответы голосом не вписываются (за них оценка, а распознавание иногда ошибается);
       "on"  — ⚡ «Слова», 💬 разговор, «Тексты», тренажёр: говорить можно, ошибка распознавания ошибкой ученика не считается.
     MIC = false — убрать везде. Звонок (meet.html) сюда не входит: site.js там не подключён */
  const MIC = true;
  const callLive = () => { try { return Date.now() - (+localStorage.getItem("sd_meet_live") || 0) < 90000 } catch (e) { return false } };
  const inCall = () => { try { for (let w = window; w.parent !== w;) { w = w.parent; if (/\/meet\.html$/.test(w.location.pathname)) return true } } catch (e) { } return callLive() };
  const MICL = !MIC || /\/lessons\//.test(location.pathname) || inCall() ? "off" : /\/words\/|\/(sprint|talk|retell|wortschatz|lesen)\.html$/.test(location.pathname) ? "on" : "rec";
  if (MICL !== "on") { window.SD_NOSR = 1; document.documentElement.classList.add("sd-nosr");
    ["SpeechRecognition", "webkitSpeechRecognition"].forEach(k => { try { Object.defineProperty(window, k, { value: undefined, configurable: true, writable: true }) } catch (e) { try { window[k] = undefined } catch (e2) { } } });
    const s = document.createElement("style"); s.textContent = ".sd-va-b,.sd-va-x>.sd-va-b,.sd-gm-dmic,.sd-gm-rec,.sd-rec-b,.pmic,.txmic,#sfm,.fx-st .mic,.fx-re .mic,.sd-nomic .hwx-rec{display:none!important}"; document.head.appendChild(s) }
  if (MICL === "off") { window.SD_NOMIC = 1; document.documentElement.classList.add("sd-nomic");
    /* значок 🎤 в заголовках «Говорение» → 🗣️ (в страницах и новых тестах он остаётся в разметке) */
    const ico = () => document.querySelectorAll(".sec,.ex h2>span,.sh-h").forEach(e => { [...e.childNodes].forEach(n => { if (n.nodeType === 3 && n.data.includes("🎤")) n.data = n.data.replace(/🎤/g, "🗣️") }) });
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ico); ico() }
  if (MICL === "on") { const SR = window.SpeechRecognition || window.webkitSpeechRecognition, P = SR && SR.prototype;
    /* звонок начался, пока упражнение открыто, — слушание обрывается и не включается; распознавания нет (сеть, язык) — упражнение сразу идёт путём «написать» */
    if (P && P.start && !P.sdW) { const go = P.start, act = new Set(); let dead = false; P.sdW = 1;
      const no = r => setTimeout(() => { const e = new Event("error"); e.error = "service-not-allowed"; r.dispatchEvent(e); r.dispatchEvent(new Event("end")) }, 0);
      let mute = 0;                                          // служба молчит (ни слова, ни конца за 15 с) — обрываем; два раза подряд — дальше без микрофона
      P.start = function () { if (!this.addEventListener) return go.call(this); if (dead || callLive()) return no(this);
        if (!this.sdL) { this.sdL = 1; const got = () => { clearTimeout(this.sdT); mute = 0 }; ["result", "speechstart", "nomatch"].forEach(k => this.addEventListener(k, got));
          this.addEventListener("error", e => { if (/^(network|language-not-supported)$/.test(e.error || "")) dead = true }); this.addEventListener("end", () => { clearTimeout(this.sdT); act.delete(this) }) }
        act.add(this); clearTimeout(this.sdT); this.sdT = setTimeout(() => { if (++mute > 1) dead = true; try { this.abort() } catch (x) { } }, 15000); return go.call(this) };
      addEventListener("storage", e => { if (e.key === "sd_meet_live" && callLive()) act.forEach(r => { try { r.abort() } catch (x) { } }) }) } }
  const HOLD = new Set(["init"]); let sdShown = false;
  const sdShowNow = () => { if (sdShown) return; sdShown = true; try { if (window.sdShow) window.sdShow() } catch (e) { } };
  const hold = k => { if (!sdShown) HOLD.add(k) };
  const rel = k => { if (!HOLD.delete(k) || HOLD.size) return; sdShowNow() };
  setTimeout(() => rel("init"), 0); setTimeout(sdShowNow, 1800);
  const me = document.currentScript || [...document.scripts].find(s => /\/site\.js(\?|$)/.test(s.src));
  const BASE = me ? me.src.replace(/site\.js(\?.*)?$/, "") : "/homework/";
  /* страница внутри всплывающего окна сайта (?embed=1 в рамке): без шапки, помощника и украшений — только содержимое */
  const EMBED = /[?&]embed=1\b/.test(location.search) && window.parent !== window;
  if (EMBED) document.documentElement.classList.add("sd-embed");
  /* страница открыта в рамке видеоурока (meet.html): ничего лишнего — без снега, ёлки, гирлянды, помощника, героев со словами и напоминаний (05.12) */
  const IN_MEET = (() => { try { return window.parent !== window && /\/meet\.html$/.test(window.parent.location.pathname) } catch (e) { return false } })();
  if (IN_MEET) document.documentElement.classList.add("sd-inmeet");
  const IN_TRAINER = /\/words\//.test(location.pathname);            // тренажёр: герои не приходят и не уходят (05.12)
  /* установленное приложение (PWA, §64): открыто со значка на экране, без строки адреса */
  const APP = (() => { try { return matchMedia("(display-mode: standalone)").matches || matchMedia("(display-mode: fullscreen)").matches || navigator.standalone === true } catch (e) { return false } })();
  if (APP) document.documentElement.classList.add("sd-app");
  const LS = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v) } catch (e) { return null } };
  const lang = () => { const dl = document.documentElement.lang;                      // тесты ДЗ — на своём языке страницы
    if (!/\/words\//.test(location.pathname) && (dl === "ru" || dl === "uk") && (/\/lessons\//.test(location.pathname) || !/\/((index|stats|basket|notes|retell|archive|sprint|wortschatz|naht)\.html)?$/.test(location.pathname))) return dl;   // тест ДЗ — на языке теста
    return LS("wr_ui_l") === "ru" ? "ru" : "uk" };
  const T = {
    uk: { langC: "УКР", langS: "Мова: українська", langT: "Мова інтерфейсу: українська. Змінити на російську", stats: "Нас багато", meet: "Відеоурок", cab: "Мій кабінет", basket: "Кошик", voc: "Мій запас", retell: "Мої тексти", notes: "Нотатки", pad: "Блокнот", mn: "Помітки на полях", train: "Тренажер", sprint: "Слова", tx: "Тексти", read: "Чтиво", arch: "Архів", goethe: "Іспити", gram: "Граматика", hw: "Уроки", hide: "Сховати", more: "Ще підказка", drill: "💪 Потренуватися" },
    ru: { langC: "РУС", langS: "Язык: русский", langT: "Язык интерфейса: русский. Сменить на украинский", stats: "Нас много", meet: "Видеоурок", cab: "Мой кабинет", basket: "Корзинка", voc: "Мой запас", retell: "Мои тексты", notes: "Заметки", pad: "Блокнот", mn: "Пометки на полях", train: "Тренажёр", sprint: "Слова", tx: "Тексты", read: "Чтиво", arch: "Архив", goethe: "Экзамены", gram: "Грамматика", hw: "Уроки", hide: "Скрыть", more: "Ещё подсказка", drill: "💪 Потренироваться" } };
  /* 24.12 (просьба преподавателя): в меню — только то, чем пользуются каждый день. Корзинка, Заметки, Блокнот, язык, статистика и баллы — разделы кабинета
     (значок ученика, cab.js); Архив — кнопкой в «Уроках»; «Экзамены» и «Нас много» убраны; «Видеоурок» — только у преподавателя (HOST), ученик заходит по ссылке */
  /* 24.12 (преподаватель: «убрать иконку обычный тренажёр, развивать молнию»): вместо Тренажёра — ⚡ «Слова» (sprint.html); страницы words/ живут по ссылке оттуда */
  const SEC = [["sprint", "sprint.html"], ["hw", "index.html#hw"], ["voc", "wortschatz.html"], ["retell", "retell.html"], ["meet", "meet.html"]];
  const SEC_ON = { train: "sprint", arch: "hw", goethe: "hw" };                              // страница без своей вкладки — какая вкладка подсвечена
  const HOST = "slava";                                                    // ник преподавателя: занят, новую запись с ним завести нельзя
  const isHost = () => { try { const a = JSON.parse(localStorage.getItem("sd_acc") || "null"), n = a && a.tok ? String(a.nick || "").trim().toLowerCase() : ""; return !!n && (n === HOST || localStorage.getItem("sd_ist_" + n) === "1") } catch (e) { return false } };
  window.siteHost = isHost;
  /* похожие написания ника преподавателя (sIava, slаva с кириллицей, slava., Slava 1) — тоже заняты; имя «Слава» кириллицей — обычный ник */
  const nickTaken = n => { n = String(n || "").toLowerCase(); if (!/[a-z]/.test(n)) return false;
    return n.replace(/[асеорхуіѕ]/g, c => ({ "а": "a", "с": "c", "е": "e", "о": "o", "р": "p", "х": "x", "у": "y", "і": "i", "ѕ": "s" })[c]).replace(/[^a-z0-9]/g, "").replace(/^s[li1]ava\d*$/, HOST) === HOST };
  window.siteNickTaken = nickTaken;
  /* ▮ 30.12.2026 (преподаватель: «круга больше не будет нигде»): вместо круга и «стандартного вида» — один вид: ровные полосы по левому и правому краю окна
     (рисунок — ring.js SDR.rails), между ними содержимое. Полосы стоят при любом размере текста и окон видео; уже 760 px (телефон, сильное увеличение браузера) — телефонный вид.
     html.sd-std — «без круга» для страниц сайта (ruOk / arRingOk = нет); упражнения раскладывает play.js (html.sd-flat). Прежний выбор sd_std больше ни на что не влияет. */
  const FINE = () => { try { return matchMedia("(pointer:fine)").matches } catch (e) { return true } };
  const railOk = () => !EMBED && innerWidth >= 760 && innerHeight >= (FINE() ? 300 : 430) && !(window.matchMedia && matchMedia("print").matches);
  const stdFlag = () => true;
  function stdUpd() { const R_ = document.documentElement, on = railOk();
    if (R_.classList.contains("sd-std") !== on) R_.classList.toggle("sd-std", on); window.sdStdOn = on; return on }
  window.sdRailOk = railOk; window.sdStdUpd = stdUpd; stdUpd();
  addEventListener("resize", stdUpd);
  /* цвет раздела = цвет уровня A1…C2; значки — линии 24×24 */
  const COL = { sprint: "#B86A00", train: "#0E9F78", tx: "#0B8FD0", read: "#B87500", arch: "#B87500", goethe: "#E8641B", gram: "#DC3F5B", hw: "#7357F6", meet: "#2F6BD8", basket: "#0F8B8D", voc: "#1F7A4D", retell: "#0B8FD0", notes: "#C2367F", stats: "#1C2238" };
  const ICO = {
    sprint: '<path d="M13.5 2.5 5 13.5h6l-1.5 8L19 10h-6.2z"/>',
    train: '<rect x="3" y="7" width="13" height="14" rx="2.5"/><path d="M8 3.5h10.5A2.5 2.5 0 0 1 21 6v11"/><path d="M7 12.5h5M7 16h3"/>',
    tx: '<path d="M4 6a2.5 2.5 0 0 1 2.5-2.5h11A2.5 2.5 0 0 1 20 6v8a2.5 2.5 0 0 1-2.5 2.5H10L5.5 20.5v-4A1.5 1.5 0 0 1 4 15z"/><path d="M8 8.5h8M8 12h5"/>',
    read: '<path d="M3 5.5c3-1.3 6-1.3 9 .6 3-1.9 6-1.9 9-.6V19c-3-1.3-6-1.3-9 .6-3-1.9-6-1.9-9-.6z"/><path d="M12 6.1v13.5"/>',
    arch: '<rect x="3" y="4" width="18" height="5" rx="1.5"/><path d="M5 9v10.5A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.5-1.5V9"/><path d="M10 13h4"/>',
    goethe: '<circle cx="12" cy="9" r="5.5"/><path d="M8.6 13.4 7.2 21l4.8-2.6 4.8 2.6-1.4-7.6"/>',
    gram: '<rect x="3.5" y="3.5" width="7" height="7" rx="1.8"/><rect x="13.5" y="3.5" width="7" height="7" rx="1.8"/><rect x="3.5" y="13.5" width="7" height="7" rx="1.8"/><path d="M17 13.5v7M13.5 17h7"/>',
    hw: '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/><path d="m9 9.6 1.8 1.8 3.6-3.7"/>',
    meet: '<rect x="2.5" y="6.5" width="13" height="11" rx="2.5"/><path d="m15.5 10.5 6-3.5v10l-6-3.5"/>',
    basket: '<path d="M3.5 9.5h17l-1.6 9.2a2 2 0 0 1-2 1.8H7.1a2 2 0 0 1-2-1.8z"/><path d="m8 9.5 3-6M16 9.5l-3-6M9.5 13.5v3.5M14.5 13.5v3.5"/>',
    voc: '<path d="M12 2.8 7.4 8.6h2.2L5.6 13.6h2.6L4 18.8h16l-4.2-5.2h2.6l-4-5h2.2z"/><path d="M12 18.8v3"/>',
    notes: '<path d="M6.5 3.5h11A2.5 2.5 0 0 1 20 6v12.5a2.5 2.5 0 0 1-2.5 2.5h-11A2.5 2.5 0 0 1 4 18.5V6a2.5 2.5 0 0 1 2.5-2.5z"/><path d="M8.5 9h7M8.5 12.5h7M8.5 16h4"/><path d="M8 1.8v3.4M12 1.8v3.4M16 1.8v3.4"/>',
    retell: '<path d="M5 3.5h9.5L19 8v6"/><path d="M14.5 3.5V8H19"/><path d="M5 3.5v16h6.5"/><path d="M8 9h4M8 12.5h7"/><path d="M14 16h6.5v4h-2.6L16 21.8V20H14z"/>',
    pad: '<path d="M4.5 19.5 5.6 15 15.8 4.8a2.1 2.1 0 0 1 3 3L8.6 18z"/><path d="m13.8 6.8 3 3"/><path d="M4 21.5h7"/>',
    mn: '<path d="M5 4.5h14v10.2L14.2 19.5H5z"/><path d="M14 19.4v-4.9h4.9"/><path d="M8.5 9h7M8.5 12.4h4"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5c1.2-3.8 4-5.6 7.5-5.6s6.3 1.8 7.5 5.6"/>',
    stats: '<path d="M3.5 20.5h17"/><path d="M6.5 17v-5M11 17V6.5M15.5 17v-7.5M20 17v-3"/>',
    std: '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M8.5 4.5v15M15.5 4.5v15"/>', ring: '<circle cx="12" cy="12" r="8.8"/><circle cx="12" cy="12" r="4.8"/>',
    globe: '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17"/><path d="M12 3.5c2.4 2.3 3.6 5.2 3.6 8.5s-1.2 6.2-3.6 8.5c-2.4-2.3-3.6-5.2-3.6-8.5S9.6 5.8 12 3.5z"/>' };
  /* значки нарисованы мелком: фильтр #sd-cri (дрожь линии + зерно воска) из crDefs() */
  const svg = k => `<svg viewBox="0 0 24 24" aria-hidden="true"><g filter="url(#sd-cri)">${ICO[k]}</g></svg>`;
  /* 14.12: логотип — круг урока в миниатюре (ободок, бумага, синяя кнопка на ободке); то же — значок вкладки (img/app/logo-small.svg) и значки приложения (img/app/) */
  const LOGO = `<svg class="sb-logo" viewBox="0 0 32 32" aria-hidden="true"><defs><linearGradient id="sd-lgb" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="#E9EEF5"/><stop offset=".55" stop-color="#B9C7D8"/><stop offset="1" stop-color="#7E93AF"/></linearGradient>` +
    `<radialGradient id="sd-lgp" cx="50%" cy="40%" r="60%"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#E4EBF3"/></radialGradient></defs>` +
    `<circle cx="16" cy="16" r="15.2" fill="url(#sd-lgb)" stroke="#4F6587" stroke-width="1.3"/><circle cx="16" cy="16" r="12.4" fill="none" stroke="#6E83A3" stroke-width=".9"/>` +
    `<circle cx="16" cy="16" r="9.3" fill="url(#sd-lgp)" stroke="#7C90AE" stroke-width="1.1"/><circle cx="8.3" cy="8.3" r="3.6" fill="#FFFFFF"/><circle cx="8.3" cy="8.3" r="2.9" fill="#34507A"/></svg>`;
  /* 14.12: значок вкладки — на всех страницах с site.js (части уроков, тесты ДЗ и др. своих <link rel="icon"> не имели) */
  try { const hd = document.head; if (hd && !hd.querySelector('link[data-sd-ico]')) { hd.querySelectorAll('link[rel~="icon"]').forEach(l => l.remove());
    [["icon", "image/svg+xml", "img/app/logo-small.svg?v=1", "any"], ["icon", "image/png", "img/app/favicon-32.png?v=2", "32x32"]].forEach(([r, t, h, z]) => {
      const l = document.createElement("link"); l.rel = r; l.type = t; l.href = BASE + h; l.sizes = z; l.dataset.sdIco = 1; hd.appendChild(l) });
    if (!hd.querySelector('link[rel="apple-touch-icon"]')) { const l = document.createElement("link"); l.rel = "apple-touch-icon"; l.href = BASE + "img/app/apple-touch-icon.png?v=2"; hd.appendChild(l) } } } catch (e) { }

  /* ================= Мелки: шапка, значки, заголовки и каракули на полях — как будто рисует ребёнок =================
     #sd-cr — для рисунков в пикселях (обводки, кружки, каракули), #sd-cri — для значков 24×24, #sd-crl — для логотипа.
     Линия: плавная «волна» руки + мелкая дрожь; кружок не замыкается ровно — конец заходит за начало. */
  const KID = ["#0E9F78", "#0B8FD0", "#E0A100", "#E8641B", "#DC3F5B", "#7357F6"];
  let crS = 7; const crR = () => (crS = (crS * 16807) % 2147483647) / 2147483647, crJ = a => (crR() - .5) * 2 * a;
  const crF = (id, f, sc, g) => `<filter id="${id}" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency="${f}" numOctaves="2" seed="3" result="n"/>` +
    `<feDisplacementMap in="SourceGraphic" in2="n" scale="${sc}" xChannelSelector="R" yChannelSelector="G" result="d"/><feTurbulence type="fractalNoise" baseFrequency="${g}" numOctaves="1" seed="9" result="g"/>` +
    `<feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -1.9 0 0 0 1.62" result="ga"/><feComposite in="d" in2="ga" operator="in"/></filter>`;
  function crDefs() {
    if (document.getElementById("sd-crdefs")) return;
    const d = document.createElement("div"); d.id = "sd-crdefs"; d.setAttribute("aria-hidden", "true");
    d.innerHTML = `<svg width="0" height="0" style="position:absolute;width:0;height:0;overflow:hidden"><defs>${crF("sd-cr", .45, 1.5, 1.05)}${crF("sd-cri", .4, .9, .95)}${crF("sd-crl", .5, 1, 1.1)}` +
      `<linearGradient id="sd-rb" x1="0" x2="1" y1="0" y2="0">${KID.map((c, i) => `<stop offset="${i / 5}" stop-color="${c}"/>`).join("")}</linearGradient></defs></svg>`;
    document.body.appendChild(d) }
  const crP = pts => "M" + pts.map(p => p[0].toFixed(1) + " " + p[1].toFixed(1)).join("L");
  /* точка на контуре скруглённого прямоугольника (длина s от верхнего левого края) и внешняя нормаль */
  function rrAt(x, y, w, h, r, s) {
    const a = w - 2 * r, b = h - 2 * r, q = Math.PI * r / 2, seg = [a, q, b, q, a, q, b, q];
    let i = 0; s = ((s % (2 * a + 2 * b + 4 * q)) + (2 * a + 2 * b + 4 * q)) % (2 * a + 2 * b + 4 * q); while (i < 7 && s > seg[i]) { s -= seg[i]; i++ }
    const arc = (cx, cy, a0) => { const t = a0 + (r ? s / r : 0); return [cx + r * Math.cos(t), cy + r * Math.sin(t), Math.cos(t), Math.sin(t)] };
    switch (i) {
      case 0: return [x + r + s, y, 0, -1]; case 1: return arc(x + w - r, y + r, -Math.PI / 2);
      case 2: return [x + w, y + r + s, 1, 0]; case 3: return arc(x + w - r, y + h - r, 0);
      case 4: return [x + w - r - s, y + h, 0, 1]; case 5: return arc(x + r, y + h - r, Math.PI / 2);
      case 6: return [x, y + h - r - s, -1, 0]; default: return arc(x + r, y + r, Math.PI) } }
  /* обвести «рукой»: a — размах волны, ov — насколько конец заходит за начало, grow — конец уходит наружу */
  function crLoop(x, y, w, h, r, o = {}) {
    const a = o.a ?? 1.2, ov = o.ov ?? .07, grow = o.grow ?? 2.5, st = o.st ?? crR();
    r = Math.min(r, h / 2, w / 2); const L = 2 * (w + h - 4 * r) + 2 * Math.PI * r, n = Math.max(28, Math.round(L / 8));
    const p1 = crR() * 6.28, p2 = crR() * 6.28, k = 2 + Math.floor(crR() * 2), pts = [];
    for (let i = 0; i <= n * (1 + ov); i++) { const [px, py, nx, ny] = rrAt(x, y, w, h, r, (st + i / n) * L);
      const off = a * (Math.sin(p1 + k * 6.283 * i / n) * .8 + Math.sin(p2 + 9 * 6.283 * i / n) * .3) + crJ(a * .2) + grow * Math.max(0, i / n - .85) / .15 * (i > n ? 1 : .3);
      pts.push([px + nx * off, py + ny * off]) }
    return crP(pts) }
  function crLine(x1, y1, x2, y2, a = 1) { const n = Math.max(3, Math.round(Math.hypot(x2 - x1, y2 - y1) / 10)), p = crR() * 6.28, pts = [];
    for (let i = 0; i <= n; i++) { const t = i / n, o = a * Math.sin(p + t * 5) + crJ(a * .3), dx = (y2 - y1), dy = -(x2 - x1), l = Math.hypot(dx, dy) || 1;
      pts.push([x1 + (x2 - x1) * t + dx / l * o, y1 + (y2 - y1) * t + dy / l * o]) } return crP(pts) }
  /* штриховка мелком (диагональ), обрезается по форме clip */
  function crHatch(w, h, gap) { let p = ""; for (let k = -h; k < w + h; k += gap + crJ(gap * .25)) p += crLine(k, h + 2, k + h * .9, -2, .6) + " "; return p }
  const crSvg = (w, h, body, cls) => `<svg class="${cls}" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" style="width:${w}px;height:${h}px" aria-hidden="true">${body}</svg>`;
  /* шапка: обводка панели и кружок вокруг открытого раздела */
  function crBar() {
    const dock = bar.querySelector(".sb-dock"); if (!dock) return;
    dock.querySelectorAll(":scope>.cr-dock,.cr-on").forEach(e => e.remove());
    const W = dock.offsetWidth, H = dock.offsetHeight; if (!W) return;
    crS = 11; dock.insertAdjacentHTML("afterbegin", crSvg(W + 8, H + 8, `<path d="${crLoop(4, 4, W, H, H / 2, { a: 1.1, ov: .05, grow: 2, st: .62 })}" fill="none" stroke="#4A5374" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" filter="url(#sd-cr)"/>`, "cr-dock"));
    const on = dock.querySelector(".sb-tab.on"); if (!on || !on.offsetWidth) return;
    const w = on.offsetWidth + 10, h = on.offsetHeight + 4, k = on.dataset.k, col = k === "stats" ? "url(#sd-rb)" : COL[k] || "#1C2238";
    crS = 3 + (k || "").length * 7;
    const id = "sd-onclip-" + k, x = 6, y = 6;
    on.insertAdjacentHTML("afterbegin", crSvg(w + 12, h + 12,
      `<defs><clipPath id="${id}"><rect x="${x + 3}" y="${y + 3}" width="${w - 6}" height="${h - 6}" rx="${(h - 6) / 2}"/></clipPath></defs>` +
      `<g clip-path="url(#${id})"><path d="${crHatch(w + 12, h + 12, 4.2)}" fill="none" stroke="${col}" stroke-width="2" stroke-linecap="round" opacity=".34" filter="url(#sd-cr)"/></g>` +
      `<path d="${crLoop(x, y, w, h, h / 2, { a: 1.6, ov: .14, grow: 3.5, st: .7 + crR() * .2 })}" fill="none" stroke="${col}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" filter="url(#sd-cr)"/>`, "cr-on"));
  }
  /* заголовки-радуги: каждая буква — своим мелком ([data-cr=rb]) */
  function crRainbow() {
    document.querySelectorAll("[data-cr=rb]").forEach(e => {
      if (e.querySelector(".crl")) return; e.setAttribute("aria-label", e.textContent.replace(/\s+/g, " ").trim());
      let i = Math.floor((e.textContent.length * 7) % 6); const walk = n => { [...n.childNodes].forEach(c => {
        if (c.nodeType === 3) { const f = document.createDocumentFragment();
          [...c.textContent].forEach(ch => { if (/\s/.test(ch)) { f.appendChild(document.createTextNode(ch)); return }
            const s = document.createElement("span"); s.className = "crl"; s.setAttribute("aria-hidden", "true"); s.style.color = KID[i++ % 6]; s.style.setProperty("--r", crJ(6).toFixed(1)); s.textContent = ch; f.appendChild(s) });
          c.replaceWith(f) } else if (c.nodeType === 1 && !/^(BR|SVG|IMG)$/.test(c.tagName)) walk(c) }) };
      walk(e) }) }
  /* каракули на полях: звёздочки, солнышко, спираль, сердечко, цветок, облачко, «Hallo!» — только на широком экране, по бокам от страницы */
  const DOOD = {
    star: (s) => { const p = []; for (let i = 0; i <= 11; i++) { const r = i % 2 ? s * .2 : s * .48, t = -Math.PI / 2 + i * Math.PI / 5; p.push([s / 2 + r * Math.cos(t) + crJ(1.5), s / 2 + r * Math.sin(t) + crJ(1.5)]) } return [crP(p)] },
    sun: (s) => { const c = s / 2, r = s * .2, out = [crLoop(c - r, c - r, 2 * r, 2 * r, r, { a: 1, ov: .12 })];
      for (let i = 0; i < 9; i++) { const t = i * 6.283 / 9 + crJ(.12); out.push(crLine(c + Math.cos(t) * r * 1.55, c + Math.sin(t) * r * 1.55, c + Math.cos(t) * s * .47, c + Math.sin(t) * s * .47, .5)) } return out },
    spiral: (s) => { const p = []; for (let t = 0; t < 6.283 * 2.6; t += .25) { const r = 2 + t * s * .027; p.push([s / 2 + r * Math.cos(t) + crJ(.6), s / 2 + r * Math.sin(t) + crJ(.6)]) } return [crP(p)] },
    heart: (s) => { const p = []; for (let t = 0; t <= 6.5; t += .18) { const x = 16 * Math.sin(t) ** 3, y = -(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t)); p.push([s / 2 + x * s / 36 + crJ(.7), s / 2 + y * s / 36 + crJ(.7)]) } return [crP(p)] },
    flower: (s) => { const c = s / 2, out = []; for (let i = 0; i < 5; i++) { const t = i * 6.283 / 5, px = c + Math.cos(t) * s * .2, py = c * .8 + Math.sin(t) * s * .2, r = s * .13; out.push(crLoop(px - r, py - r, 2 * r, 2 * r, r, { a: .7, ov: .1, grow: 1 })) }
      out.push(crLine(c, c * .8 + s * .12, c + crJ(4), s * .98, .9)); return out },
    cloud: (s) => { const p = []; for (let t = 0; t <= 6.6; t += .14) { const r = s * (.3 + .09 * Math.abs(Math.sin(t * 2.5))); p.push([s / 2 + r * Math.cos(t) * 1.3, s / 2 + r * Math.sin(t) * .8 + crJ(.6)]) } return [crP(p)] },
    wave: (s) => { const p = []; for (let x = 0; x <= s; x += 4) p.push([x, s / 2 + Math.sin(x / s * 12.5) * s * .12 + crJ(.8)]); return [crP(p)] } };
  /* зимние каракули (в сезон Рождества — вместо солнышка, цветка и волны): снежинка, ёлочная игрушка, леденец-тросточка */
  Object.assign(DOOD, {
    flake: (s) => { const c = s / 2, out = []; for (let i = 0; i < 6; i++) { const t = i * Math.PI / 3 + crJ(.05), ex = c + Math.cos(t) * s * .46, ey = c + Math.sin(t) * s * .46;
      out.push(crLine(c, c, ex, ey, .4)); const mx = c + Math.cos(t) * s * .3, my = c + Math.sin(t) * s * .3;
      for (const d of [-.6, .6]) out.push(crLine(mx, my, mx + Math.cos(t + d) * s * .12, my + Math.sin(t + d) * s * .12, .2)) } return out },
    ball: (s) => { const c = s / 2, r = s * .32; return [crLoop(c - r, c - r + s * .08, 2 * r, 2 * r, r, { a: .8, ov: .1 }), crLine(c - s * .08, c - r + s * .06, c + s * .08, c - r + s * .06, .2),
      crLine(c, c - r + s * .04, c, s * .06, .2), crLine(c - r * .8, c + s * .08, c + r * .8, c + s * .02, .6)] },
    cane: (s) => { const p = []; for (let t = Math.PI; t <= Math.PI * 2.05; t += .2) p.push([s * .5 + Math.cos(t) * s * .16, s * .26 + Math.sin(t) * s * .16]);
      p.push([s * .66, s * .95]); const out = [crP(p)]; for (let y = .4; y < .9; y += .16) out.push(crLine(s * .6, s * y, s * .72, s * (y + .08), .2)); return out } });
  const XDOOD = ["flake", "ball", "cane"];
  const DTXT = ["Hallo!", "ä ö ü", "ABC", "Hi!", "1 2 3", "ß"];
  function crDoodles() {
    let box = document.querySelector(".sd-doodles");
    const W = innerWidth, H = innerHeight, mx = (W - 1100) / 2;
    if (mx < 70 || document.documentElement.classList.contains("sd-shell") || !/\bsd-(kid|lkid)\b/.test(document.documentElement.className) || !/^(hub|hw|train|arch|gram|goethe|stats|basket|retell|notes)$/.test(document.documentElement.dataset.sec || "")) { if (box) box.remove(); return }
    if (!box) { box = document.createElement("div"); box.className = "sd-doodles"; box.setAttribute("aria-hidden", "true"); document.body.prepend(box);
      const R = document.documentElement, bg = getComputedStyle(document.body).backgroundColor;        // рисунки лежат под страницей: фон — у html
      if (bg && !/rgba\(0, 0, 0, 0\)|transparent/.test(bg)) { R.style.backgroundColor = bg; document.body.style.background = "transparent" } }
    crS = 29; const kinds = Object.keys(DOOD).filter(k => xmasOn() ? !/^(sun|flower|wave)$/.test(k) : !XDOOD.includes(k)); let out = "", n = 0;
    for (const side of [0, 1]) for (let y = 110; y < H - 60; y += 150 + crR() * 70) {
      const s = Math.min(mx - 24, 52 + crR() * 26), x = side ? W - mx + 12 + crR() * Math.max(0, mx - s - 24) : 12 + crR() * Math.max(0, mx - s - 24), col = KID[(n * 5 + side) % 6], rot = crJ(16);
      if (s < 34 || (!side && y > H - 240 && document.querySelector(".sx-fir"))) continue;   // слева внизу — ёлка
      if (n % 4 === 3) out += `<text x="${x}" y="${y + s * .6}" transform="rotate(${rot} ${x + s / 2} ${y + s / 2})" font-family="Shantell Kid, Caveat, cursive" font-weight="700" font-size="${Math.round(s * .42)}" fill="${col}" filter="url(#sd-cr)">${DTXT[(n >> 2) % DTXT.length]}</text>`;
      else out += `<g transform="translate(${x.toFixed(0)} ${y.toFixed(0)}) rotate(${rot.toFixed(1)} ${s / 2} ${s / 2})">${DOOD[kinds[(n + side * 3) % kinds.length]](s).map(d => `<path d="${d}"/>`).join("")}</g>`.replace("<g ", `<g fill="none" stroke="${col}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" filter="url(#sd-cr)" `);
      n++ }
    box.innerHTML = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">${out}</svg>` }
  let crRO = null, crRz = 0;

  /* =================== 🏔 Единая оболочка сайта (13.12, этап 2 единого вида) ===================
     На всех страницах (кроме встроенных в рамку): зимний пейзаж фоном (тот же, что в круге урока), холодная палитра, белая дымка под содержимым;
     меню разделов — пилюлями по обе стороны экрана, по дуге большого круга (середина дальше от центра, края ближе); логотип — слева вверху,
     «Заметки · Доска · Войти · язык» — справа вверху. Узкий / низкий экран — меню как было. В круге урока меню раскладывает play.js (вдоль ободка). */
  function sceneSvg() {
      let sd = 7; const r = () => (sd = sd * 16807 % 2147483647) / 2147483647, f1 = v => v.toFixed(1);
      /* 14.12 (вечер): фон — зимний лес за окном: несколько планов узких елей, туман между ними, снег; всё чуть размыто (глубина резкости), спокойные холодные тона */
      const tree = (x, b, h, w) => { const n = 3 + Math.floor(h / 22), L = [], R = [], t = b - h;
        for (let i = 1; i <= n; i++) { const k = i / n, yy = t + h * k * .96, ww = w / 2 * Math.pow(k, .85) * (1 + (r() - .5) * .3);
          L.push(`${f1(x - ww)} ${f1(yy)}`, `${f1(x - ww * .45)} ${f1(yy - h * .035)}`); R.push(`${f1(x + ww * .45)} ${f1(yy - h * .035)}`, `${f1(x + ww)} ${f1(yy)}`) }
        return `M${f1(x)} ${f1(t)}L${R.join("L")}L${f1(x + w * .06)} ${f1(b + 6)}L${f1(x - w * .06)} ${f1(b + 6)}L${L.reverse().join("L")}Z` };
      const base = (x, y0, amp, ph) => y0 + Math.sin(x / 260 + ph) * amp + Math.sin(x / 97 + ph * 2) * amp * .35;
      const layer = (y0, amp, ph, hMin, hMax, wMin, wMax, gMin, gMax, band, skip) => { let d = "";
        if (band) { d += `M-60 ${f1(base(-60, y0, amp, ph) - band)}`; for (let x = -40; x <= 1660; x += 20) d += `L${x} ${f1(base(x, y0, amp, ph) - band)}`; d += `L1660 ${f1(base(1660, y0, amp, ph) + 12)}`; for (let x = 1660; x >= -60; x -= 20) d += `L${x} ${f1(base(x, y0, amp, ph) + 12)}`; d += "Z" }
        for (let x = -60; x < 1660; x += gMin + r() * (gMax - gMin)) { if (skip && skip(x)) continue; const tall = r() < .14 ? 1.35 : 1;
          d += tree(x, base(x, y0, amp, ph) + r() * 6, (hMin + r() * (hMax - hMin)) * tall, wMin + r() * (wMax - wMin)) }
        return d };
      const snow = (y0, amp, ph) => { let d = `M-60 900L-60 ${f1(base(-60, y0, amp, ph))}`; for (let x = -40; x <= 1660; x += 20) d += `L${x} ${f1(base(x, y0, amp, ph))}`; return d + "L1660 900Z" };
      const L1 = layer(456, 8, .4, 20, 44, 12, 18, 6, 11, 10), L2 = layer(508, 12, 2.1, 34, 72, 16, 24, 9, 17, 14),
        L3 = layer(574, 14, 4, 66, 128, 24, 36, 15, 30, 5, x => x > 600 && x < 1000 && r() < .7),
        L4 = layer(668, 16, 1.3, 170, 290, 46, 66, 30, 58, 0, x => x > 330 && x < 1270);
      return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMax slice"><defs>
        <linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A9BBCB"/><stop offset=".38" stop-color="#CBD7E1"/><stop offset=".54" stop-color="#E6ECF1"/><stop offset="1" stop-color="#F3F6F8"/></linearGradient>
        <radialGradient id="hz" cx="70%" cy="34%" r="34%"><stop offset="0" stop-color="#FCF7EE" stop-opacity=".8"/><stop offset="1" stop-color="#FCF7EE" stop-opacity="0"/></radialGradient>
        <linearGradient id="fg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EEF2F6" stop-opacity="0"/><stop offset=".7" stop-color="#EEF2F6" stop-opacity=".85"/><stop offset="1" stop-color="#EEF2F6" stop-opacity="0"/></linearGradient>
        <linearGradient id="sn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9EEF3"/><stop offset=".25" stop-color="#F4F7F9"/><stop offset="1" stop-color="#FBFCFD"/></linearGradient>
        <radialGradient id="vg" cx="50%" cy="46%" r="72%"><stop offset=".6" stop-color="#FFFFFF" stop-opacity="0"/><stop offset="1" stop-color="#FFFFFF" stop-opacity=".5"/></radialGradient>
        <filter id="b1" x="-2%" y="-30%" width="104%" height="160%"><feGaussianBlur stdDeviation="2.6"/></filter>
        <filter id="b2" x="-2%" y="-30%" width="104%" height="160%"><feGaussianBlur stdDeviation="2"/></filter>
        <filter id="b3" x="-2%" y="-30%" width="104%" height="160%"><feGaussianBlur stdDeviation="1.6"/></filter>
        <filter id="b4" x="-10%" y="-20%" width="120%" height="140%"><feGaussianBlur stdDeviation="12"/></filter>
        <filter id="b5" x="-4%" y="-20%" width="108%" height="140%"><feGaussianBlur stdDeviation="3.4"/></filter></defs>
        <rect width="1600" height="900" fill="url(#sk)"/><rect width="1600" height="900" fill="url(#hz)"/>
        <path d="${L1}" fill="#B6C4D1" filter="url(#b1)"/><rect x="-60" y="436" width="1720" height="64" fill="url(#fg)"/>
        <path d="${snow(462, 8, .4)}" fill="url(#sn)" filter="url(#b1)"/>
        <path d="${L2}" fill="#9DAEBE" filter="url(#b2)"/><rect x="-60" y="486" width="1720" height="76" fill="url(#fg)" opacity=".8"/>
        <path d="${snow(515, 12, 2.1)}" fill="url(#sn)" filter="url(#b2)"/>
        <path d="${L3}" fill="#8297AA" filter="url(#b3)"/><rect x="-60" y="540" width="1720" height="90" fill="url(#fg)" opacity=".5"/>
        <path d="${snow(582, 14, 4)}" fill="url(#sn)" filter="url(#b3)"/>
        <path d="${L4}" fill="#687D91" opacity=".8" filter="url(#b5)"/>
        <path d="${snow(676, 16, 1.3)}" fill="#F7F9FB" filter="url(#b5)"/>
        <path d="M-60 760C180 730 360 770 560 790C700 804 820 800 900 780V900H-60Z" fill="#DCE4EC" opacity=".55" filter="url(#b4)"/>
        <path d="M760 820C980 790 1200 800 1380 770C1480 754 1560 760 1660 770V900H760Z" fill="#DCE4EC" opacity=".5" filter="url(#b4)"/>
        <rect width="1600" height="900" fill="url(#vg)"/></svg>`;
  }
  window.sdSceneSvg = sceneSvg;
  function shellOn() {
    if (EMBED) return; const R = document.documentElement; if (R.classList.contains("sd-shell")) return; R.classList.add("sd-shell");
    try { R.style.setProperty("--sd-scene", `url("data:image/svg+xml;charset=utf-8,${encodeURIComponent(sceneSvg())}")`) } catch (e) { }
  }
  function sideOff() {
    const R_ = document.documentElement; R_.classList.remove("sd-orb"); if (!R_.classList.contains("sd-side")) return; R_.classList.remove("sd-side");
    bar.querySelectorAll("[data-gs]").forEach(e => { e.style.left = e.style.top = ""; e.removeAttribute("data-gs") }); R_.style.removeProperty("--sd-sl"); window.sdSideMenu = null;
    try { fitBar(); crBar() } catch (e) { }
  }
  /* ⭕ 13.12: на страницах в круге меню сайта — иконками на внешнем ободке (ring.js SDR.orb): разделы — слева и справа, инструменты (язык, вход,
     блокнот, пометки) — справа вверху; подпись — при наведении, наружу. Геометрию даёт хозяин круга (play.js / ruDraw) — window.sdOrbLay(g) */
  function orbLay(g) {
    const R_ = document.documentElement, dock = bar.querySelector(".sb-dock"); window.sdOrbGeo = g || null;
    tipsLay(g && dock && window.SDR && !EMBED && (R_.classList.contains("gm-ring") || (IN_TRAINER && /^#\/(t\/|review|gram\/[^/]+|own\/pick\/go)/.test(location.hash))) ? g : null);      // 24.12: только на упражнениях (уроки, тесты, тренировки) — в меню и списках они не нужны; 15.12: средний ободок — таблицы-подсказки (tips.js)
    if (!g || !dock || !window.SDR || EMBED) { R_.classList.remove("sd-orb"); return sideOff() }      // 13.12: и в Видеоуроке — меню иконками на внешнем ободке (ниже окон видео)
    const tabs = [...dock.querySelectorAll(".sb-tabs>.sb-tab")], brand = dock.querySelector(".sb-brand"),
      tools = [...dock.querySelectorAll(":scope>.sb-lang,:scope>.sb-mn,:scope>.sb-pad,:scope>.sb-acc,:scope>.sb-std")].filter(e => !(e.classList.contains("sb-mn") && R_.classList.contains("gm-ring")));      // 19.12: у колі «Помітки» — під ✎ (mn.js, полотно)
    const o = window.SDR.orb(g.R, g.band), H = innerHeight, D = 57.2958;
    const tmin = Math.max(Math.acos(Math.min(1, (g.cy - 34) / o.rm)) * D + 3, g.top > 0 ? Math.acos(Math.max(-1, Math.min(1, (g.cy - g.top - 28) / o.rm))) * D + 3 : 0), tmax = 180 - (Math.acos(Math.min(1, (H - g.cy - 34) / o.rm)) * D + 3);
    R_.classList.add("sd-side", "sd-orb"); R_.style.removeProperty("--sd-sl");
    const put = (e, deg, sd) => { const a = deg / D; e.setAttribute("data-gs", sd); e.style.left = Math.round(g.cx + Math.sin(a) * o.rm) + "px"; e.style.top = Math.round(g.cy - Math.cos(a) * o.rm) + "px" };
    const nL = Math.ceil(tabs.length / 2), L = tabs.slice(0, nL), Rt = tabs.slice(nL), step = Math.min(17, (tmax - tmin) / Math.max(1, tools.length + Rt.length));
    L.forEach((e, i) => put(e, -(90 + (i - (L.length - 1) / 2) * step), "ol"));
    const rs = tools.concat(Rt), r0 = Math.max(tmin, 90 - (rs.length - 1) / 2 * step - (tools.length && Rt.length ? step * .3 : 0));
    tools.forEach((e, i) => put(e, r0 + i * step, "ot")); Rt.forEach((e, i) => put(e, r0 + (tools.length + .6 + i) * step, "or"));
    if (brand) { brand.setAttribute("data-gs", "b"); brand.style.left = "18px"; brand.style.top = "16px" }
    window.sdSideMenu = null;
  }
  window.sdOrbLay = orbLay;
  /* 📋 15.12: таблицы-подсказки A1–A2 на среднем ободке — изучаемого языка страницы (урок — по ключу урока, Архив — ?tl=, тренажёр — профиль) */
  window.sdTipsTL = () => { try { if (LX && LX.C && /^(de|en)$/.test(LX.C.tl)) return LX.C.tl } catch (e) { }
    const q = (location.search.match(/[?&]tl=(de|en)\b/) || [])[1]; return q || pageTL("") };
  let tipsP = null;
  window.sdTipsLay = g => tipsLay(g);
  function tipsLay(g) { if (!g && window.sdStdOn && window.sdStdGeo) g = window.sdStdGeo; if (window.sdTips) return window.sdTips.lay(g); if (!g) return;
    if (!tipsP) tipsP = new Promise(res => { const s = document.createElement("script"); s.src = BASE + "tips.js?v=9"; s.onload = s.onerror = res; document.body.appendChild(s) });
    tipsP.then(() => window.sdTips && window.sdTips.lay(window.sdOrbGeo || window.sdStdGeo || null)) }
  /* ▮ 30.12: меню сайта и таблицы-подсказки — на боковых полосах. full — полосы упражнения (урок, тест, тренировка): + таблицы и номера / инструменты */
  /* 30.12 (просьба преподавателя): всё, что открывается значком полосы, — одна «ледяная» панель: выезжает из-под полосы напротив значка, лежит НАД упражнением
     (ничего не сдвигает) и через 10 с сама уходит обратно. Пока на панели мышь или в ней пишут — не уходит; касание начинает 10 с заново.
     Вид — site.css .sd-dw. open(el, "l" | "r", close) — показать; ghost(el) — уезжающая копия (сам el можно сразу убрать). */
  const DW_MS = 10000, dwOpen = new Map(), dwRM = () => matchMedia("(prefers-reduced-motion:reduce)").matches;
  function dwStop(el) { const o = dwOpen.get(el); if (!o) return; clearTimeout(o.t); dwOpen.delete(el) }
  window.sdDrawer = {
    ms: DW_MS,
    skin(el, side) { el.dataset.dw = side; el.classList.add("sd-dw"); if (!el.querySelector(":scope>.sd-dw-t")) { const b = document.createElement("i"); b.className = "sd-dw-t"; b.setAttribute("aria-hidden", "true"); el.appendChild(b) } },      // до расчёта места: шрифт и отступы панели уже свои
    open(el, side, close) {
      [...dwOpen].forEach(([e, o]) => { if (e !== el && o.side === side) o.close() }); dwStop(el);
      const o = { side, close, t: 0 }, run = () => { clearTimeout(o.t); el.classList.remove("hold"); const b = el.querySelector(":scope>.sd-dw-t"); if (b) { b.style.animation = "none"; void b.offsetWidth; b.style.animation = "" }
        o.t = setTimeout(() => { if (dwOpen.get(el) !== o) return; if (el.querySelector("input:focus,textarea:focus,[contenteditable]:focus")) return run(); close() }, window.sdDrawer.ms) }, hold = () => { clearTimeout(o.t); el.classList.add("hold") };
      dwOpen.set(el, o); window.sdDrawer.skin(el, side); el.classList.remove("dw-in"); if (!dwRM()) { void el.offsetWidth; el.classList.add("dw-in") }
      el.onpointerenter = e => { if (e.pointerType === "mouse" && dwOpen.get(el) === o) hold() }; el.onpointerleave = e => { if (e.pointerType === "mouse" && dwOpen.get(el) === o) run() };
      el.onpointerup = e => { if (e.pointerType !== "mouse" && dwOpen.get(el) === o) run() }; el.onscroll = () => { if (dwOpen.get(el) === o && !el.classList.contains("hold")) run() }; run();
    },
    ghost(el) { dwStop(el); if (!el.isConnected || !el.offsetWidth || dwRM()) return; const y = el.scrollTop, g = el.cloneNode(true); g.classList.remove("dw-in"); g.classList.add("dw-out"); g.setAttribute("aria-hidden", "true"); g.removeAttribute("role"); g.querySelectorAll("[id]").forEach(x => { if (!x.closest("svg")) x.removeAttribute("id") });
      document.body.appendChild(g); g.scrollTop = y; setTimeout(() => g.remove(), 340) }
  };
  let sdrP = null;
  const needSDR = () => window.SDR && window.SDR.rails ? Promise.resolve() : sdrP || (sdrP = new Promise(res => { const s = document.createElement("script"); s.src = BASE + "ring.js?v=8"; s.onload = s.onerror = res; document.head.appendChild(s) }));
  const railFull = () => !!window.sdRailFull || (IN_TRAINER && /^#\/(t\/|review|gram\/[^/]+|own\/pick\/go)/.test(location.hash));
  function railLay() {
    const R_ = document.documentElement, dock = bar.querySelector(".sb-dock"); if (!dock) return; if (!railOk()) return railOff();
    if (!(window.SDR && window.SDR.rails)) { needSDR().then(() => { if (window.SDR && window.SDR.rails) railLay() }); return }
    window.sdOrbGeo = null; const full = railFull(), g = window.SDR.rails({ full }), H = innerHeight; R_.classList.add("sd-side", "sd-orb"); R_.style.removeProperty("--sd-sl"); window.sdSideMenu = null;
    const tabs = [...dock.querySelectorAll(".sb-tabs>.sb-tab")], brand = dock.querySelector(".sb-brand"), tools = [...dock.querySelectorAll(":scope>.sb-lang,:scope>.sb-mn,:scope>.sb-pad,:scope>.sb-acc")].filter(e => !(e.classList.contains("sb-mn") && R_.classList.contains("sd-flat")));
    const put = (e, x, y, k) => { if (e.getAttribute("data-gs") !== k) e.setAttribute("data-gs", k); e.style.left = typeof x === "string" ? x : Math.round(x) + "px"; e.style.top = Math.round(y) + "px" }, XR = `calc(100% - ${g.d.x / 2}px)`;      // справа — от края самой полосы: полоса прокрутки окна место не сдвигает (30.12)
    const nL = Math.ceil(tabs.length / 2), L = tabs.slice(0, nL), Rt = tabs.slice(nL), ic = g.d.ic, col = (A, x, k, top) => { const st = Math.min(ic + 14, (H - top - 40) / Math.max(1, A.length)), y0 = Math.max(top + 20, H / 2 - (A.length - 1) / 2 * st); A.forEach((e, i) => put(e, x, y0 + i * st, k)) };
    const y1 = 10 + ic / 2; if (brand) put(brand, g.xl, y1, "ob"); col(L, g.xl, "ol", y1 + ic); tools.forEach((e, i) => put(e, XR, y1 + i * (ic + 10), "ot")); col(Rt, XR, "or", y1 + tools.length * (ic + 10));
    window.sdStdGeo = full ? { std: { l: g.l.querySelector(".sd-rl-m"), r: g.r.querySelector(".sd-rl-m") } } : null; if (full) tipsLay(window.sdStdGeo); else if (window.sdTips) window.sdTips.lay(null);
  }
  function railOff() { if (window.SDR && window.SDR.rails && window.sdRailGeo) window.SDR.rails(null); if (window.sdStdGeo) { window.sdStdGeo = null; if (window.sdTips) window.sdTips.lay(null) } }
  window.sdRailLay = railLay; addEventListener("hashchange", () => { if (railOk()) setTimeout(railLay, 30) });
  function sideLay() {
    const R_ = document.documentElement, dock = bar.querySelector(".sb-dock"); if (!dock) return;
    if (stdUpd()) return railLay();
    railOff();
    if (window.sdOrbGeo) return orbLay(window.sdOrbGeo);
    if (R_.classList.contains("gm-ring")) return;                                     // в круге урока — play.js
    const W = innerWidth, H = innerHeight, tabs = [...dock.querySelectorAll(".sb-tabs>.sb-tab")], brand = dock.querySelector(".sb-brand"),
      tools = [...dock.querySelectorAll(":scope>.sb-lang,:scope>.sb-mn,:scope>.sb-pad,:scope>.sb-acc,:scope>.sb-std")];
    if (EMBED || IN_MEET || W < 1180 || H < 560 || tabs.length < 2) return sideOff();
    R_.classList.add("sd-side"); tabs.concat(tools).forEach(e => { if (!e.hasAttribute("data-gs")) e.setAttribute("data-gs", "m") });
    const nL = Math.ceil(tabs.length / 2), cols = { l: tabs.slice(0, nL), r: tabs.slice(nL) }, wMax = Math.max(...tabs.map(e => e.offsetWidth)), edge = 22;
    if (!(wMax > 40 && wMax < W / 4)) { clearTimeout(sideLay._t); sideLay._t = setTimeout(sideLay, 250); return }      // стили site.css / шрифт ещё не готовы — позже
    const cx = W / 2, cy = H / 2 + 20, Rv = W / 2 - edge - wMax, step = Math.max(46, Math.min(58, (H * .52) / Math.max(cols.l.length, cols.r.length))), out = {};
    ["l", "r"].forEach(sd => { const n = cols[sd].length; out[sd] = cy - (n - 1) / 2 * step - 30;
      cols[sd].forEach((e, k) => { const y = cy + (k - (n - 1) / 2) * step, dy = Math.min(Rv - 1, Math.abs(y - cy)), dx = Math.sqrt(Rv * Rv - dy * dy), w = e.offsetWidth;
        const x = sd === "l" ? cx - dx - w : cx + dx; e.setAttribute("data-gs", sd); e.style.left = Math.round(x) + "px"; e.style.top = Math.round(y - e.offsetHeight / 2) + "px" }) });
    if (brand) { brand.setAttribute("data-gs", "b"); brand.style.left = "18px"; brand.style.top = "16px" }
    let tx = W - 18; [...tools].reverse().forEach(e => { e.setAttribute("data-gs", "t"); tx -= e.offsetWidth; e.style.left = Math.round(tx) + "px"; e.style.top = "16px"; tx -= 8 });
    R_.style.setProperty("--sd-sl", (wMax + edge + 30) + "px"); window.sdSideMenu = null;
  }
  window.sdSideLay = sideLay;
  addEventListener("load", () => { sideLay(); setTimeout(sideLay, 600) });
  function crInit() {
    crDefs();
    if (!crRO && window.ResizeObserver) { crRO = new ResizeObserver(() => crBar()); }
    const dock = bar.querySelector(".sb-dock"); if (crRO && dock) { crRO.disconnect(); crRO.observe(dock); const on = dock.querySelector(".sb-tab.on"); if (on) crRO.observe(on) }
    shellOn(); fitBar(); crBar(); crRainbow(); crDoodles(); sideLay() }
  /* вкладки не должны наезжать на логотип: если не помещаются — по шагам ужимаем шапку
     (1 — без надписи «Sprich Deutsch», 2 — уже отступы, 3 — подписи только у открытого раздела) */
  function fitBar() {
    const d = bar.querySelector(".sb-dock"), t = d && d.querySelector(".sb-tabs"); if (!t || !t.firstElementChild) return;
    for (let f = 0; f <= 3; f++) { d.dataset.fit = f;
      const a = t.firstElementChild.getBoundingClientRect().left, br = d.querySelector(".sb-brand"), lim = Math.max(t.getBoundingClientRect().left, br ? br.getBoundingClientRect().right : 0);
      if (a >= lim - 1) break }
  }
  addEventListener("resize", () => { fitBar(); sideLay(); clearTimeout(crRz); crRz = setTimeout(crDoodles, 250) });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { fitBar(); crBar(); crDoodles(); sideLay() });
  if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener("loadingdone", () => { fitBar(); crBar() });   // шрифт шапки догрузился — вкладки стали шире
  /* где мы: раздел и «место» внутри него (для подсказки) */
  function where() {
    const p = location.pathname, h = location.hash.replace(/^#\/?/, "");
    if (/\/words\//.test(p)) {
      const a = h.split(/[/?]/).filter(Boolean);
      if (a[0] === "read") return { sec: "train", key: !a[1] ? "read" : a[1] === "new" ? "read-new" : a[2] === "edit" ? "read-edit" : a[2] === "words" ? "read-words" : a[2] === "sent" ? "read-sent" : "read-doc" };
      if (a[0] === "tx") return { sec: "train", key: a[2] ? "tx-text" : "tx" };   // «Тексты» скрыты из шапки (3.12): ссылка «Текст к теме» — из Тренажёра
      if (a[0] === "gram") return { sec: "arch", key: a[1] ? null : "gram" };      // 13.12: темы «Грамматики» — часть Архива
      if (a[0] === "goethe") return { sec: "goethe", key: "goethe" };
      if (a[0] === "t" || a[0] === "review") return { sec: "train", key: null };          // в уроке свои персонажи
      if (a[0] === "own") return { sec: "train", key: a[1] === "pick" ? "pick" : "own" };
      if (a[0] === "map") return { sec: "train", key: "map" };
      return { sec: "train", key: "train" };
    }
    if (/\/stats\.html$/.test(p)) return { sec: "stats", key: null };
    if (/\/meet\.html$/.test(p)) return { sec: "meet", key: null };              // Sprich Meet (04.12): site.js там не подключён, но пусть будет
    if (/\/basket\.html$/.test(p)) return { sec: "basket", key: "basket" };
    if (/\/naht\.html$/.test(p)) return { sec: "basket", key: "naht" };          // 24.12: ✨ «Золоті шви» — свои ошибки по графику
    if (/\/talk\.html$/.test(p)) return { sec: "hw", key: "talk" };              // 24.12: 💬 разговор с героем урока
    if (/\/lesen\.html$/.test(p)) return { sec: "hw", key: "lesen" };             // 23.12: 📚 «Читай далі» — текст после урока
    if (/\/wortschatz\.html$/.test(p)) return { sec: "voc", key: "voc" };          // 23.12: 🎄 «Мій запас слів» — шкала и проверка
    if (/\/sprint\.html$/.test(p)) return { sec: "sprint", key: "sprint" };           // 18.12: ⚡ Слова-спринт
    if (/\/archive\.html$/.test(p)) return { sec: "arch", key: "arch" };          // Архив упражнений (11.12, вместо «Школы»)
    if (/\/notes\.html$/.test(p)) return { sec: "notes", key: "notes" };          // на странице свои герои
    if (/\/retell\.html$/.test(p)) return { sec: "retell", key: "retell" };       // 14.12: «Перекази» — свои тексты, слова из них → Корзинка
    if (/\/lessons\//.test(p)) return { sec: /\/lessons\/(dtz|epd|msa|rsa|gb2t|goethe)/i.test(p) ? "goethe" : "hw", key: /\/lessons\/[^/]+\/(index\.html)?$/.test(p) ? "lesson" : "lpart" };   // уроки: страница урока и его части
    if (/\/(index\.html)?$/.test(p) || p.endsWith("/homework")) return { sec: location.hash === "#hw" ? "hw" : "", key: location.hash === "#hw" ? "hw" : "hub" };
    return { sec: "hw", key: "test" };
  }
  /* персонаж раздела и его реплики (коротко, по-человечески) */
  const WHO = { notes: "irina", basket: "lyuda", naht: "lyuda", retell: "rosa", train: "lyuda", tx: "rosa", read: "irina", arch: "irina", goethe: "igor", gram: "nika", hw: "vitya", hub: "danya" };
  const TIPS = {
    uk: {
      hub: ["Привіт! Я Даня. Збоку — усі розділи, звідки завгодно можна перейти в будь-який.", "Почни з Тренажера: слова теми — з малюнками й озвучкою.", "Двічі клацни чи торкнись будь-якого німецького слова на сайті — воно ляже в кошик унизу, а звідти — у тренажер."],
      train: ["Я Люда. Тут вчимо слова тем: знайомство, вибір з трьох, «скажи», «напиши».", "Одна велика кнопка — і йдемо далі. Рівень можна підкрутити перемикачем."],
      map: ["Це карта тем. Зелене — пройдено, далі — наступна тема."],
      own: ["Тут твої слова з Чтива й фрази з текстів — тренуються так само, як слова тем."],
      voc: ["Це ялинка твоїх слів: лампочки — розумієш, кульки — можеш сказати. Торкнись гілки — побачиш рівень.", "Перевіряй раз на місяць: слова щоразу інші, а результат лишається в «Моїх перевірках»."],
      retell: ["Я Роза. Тут твої тексти: встав або завантаж свій — і торкнись незнайомого слова: воно ляже в Кошик з перекладом.", "Текстом можна поділитися посиланням — учень відкриє його й збере слова сам."],
      notes: ["Тут твої нотатки з Блокнота — він у твоєму кабінеті, під значком з ніком.", "Можна писати самому або вставити скопійоване. Нотатки бачиш тільки ти — після входу, на будь-якому пристрої."],
      naht: ["Кінцуґі: тріснуту чашку склеюють золотом — і вона стає красивішою. Так і з помилками.", "Кожна помилка приходить тричі: завтра, через 3 дні й через тиждень."],
      basket: ["Це твій Кошик: у кожного слова — рівень, синоніми, антоніми й приклади з перекладом.", "Згрупуй слова за темами чи рівнем і натисни «Учи тут і зараз» — потренуємо групу просто тут."],
      pick: ["Тут слова, які ти зібрав подвійним дотиком на сторінках сайту.", "Немає перекладу? Впиши його сам — і слово піде в тренування."],
      read: ["Я Ірина. Встав будь-який текст або сфотографуй сторінку — розкладу слова за рівнями.", "Збережені тексти лежать тут, відкривай будь-коли."],
      "read-new": ["Встав текст або натисни 📷 — я вирівняю фото й прочитаю.", "Після фото перевір текст: камера іноді помиляється."],
      "read-doc": ["Кольори — рівні слів: зелений A1 … фіолетовий C2. Торкнись слова — переклад, граматика, синоніми.", "🔤 Підрядник підпише важкі слова, ▶ прочитає вголос. Виділи кілька слів — і фраза полетить у тренажер."],
      "read-edit": ["Редактор: натисни рівень (A1, A2…) — одразу заміню важкі слова простішими, з артиклями й закінченнями.", "Помаранчеві — можна замінити вручну, ⚠ — важке речення: розбити або зробити активним."],
      "read-words": ["Усі слова тексту за рівнями. ↓ — простіший синонім, ↑ — складніший.", "«✓ Знаю» — і слово більше не підсвічується."],
      "read-sent": ["По одному реченню: оригінал, простіше, дослівно, вирази.", "Стрілками ◀ ▶ — далі; «Нові слова → у тренажер» — все нове з речення."],
      arch: ["Я Ірина. Тут архів вправ з уроків: обери тему слів — і граматику з того самого уроку.", "Можна й навпаки: обери тему граматики — зберу вправи з усіх уроків. Кожну вправу — «Перевірити».", "Уся граматика тепер тут: у режимі 🧩 — пояснення героїв, тренування, іспити рівнів і таблиці правил."],
      goethe: ["Я Ігор. Тут підготовка до іспитів: Goethe, DTZ, MSA, RSA, ЕПД — відкривай свій урок."],
      tx: ["Я Роза. Тут короткі тексти до тем: діалог і розповідь — читати легко навіть з нуля.", "Обери тему: спершу текст, потім розбір, питання й тести. Слова з тексту можна одразу вчити в тренажері."],
      "tx-text": ["Торкнись будь-якого слова — хтось із нас пояснить переклад і форму. 🌐 — переклад речення, ▶ — прочитаю вголос.", "Двічі торкнись слова — і воно ляже в кошик унизу.", "Унизу — 🎭 розбір слів і граматики, потім ❓ питання, 🔤 слова і 📐 граматика."],
      gram: ["Я Ніка. Тут наші герої розбирають граматику — по-людськи, з прикладами.", "Обери тему: спершу розмова, потім 5 швидких завдань."],
      hw: ["Я Вітя. Тут твої уроки: дві частини й домашнє завдання. Обирай свій — найновіші зверху."],
      lesson: ["Це сторінка уроку: Частина 1, Частина 2 і домашнє завдання.", "Кнопка «🔗 Копіювати» — щоб надіслати сторінку собі або іншим.", "Незнайоме слово? Двічі торкнись його — воно ляже в кошик унизу."],
      lpart: ["Працюй на сторінці уроку — усі розділи сайту на панелі з розділами, якщо треба повторити слова чи граматику.", "Незнайоме слово? Двічі торкнись його — воно ляже в кошик унизу, а потім у тренажер."],
      test: ["Роби тест спокійно: відповіді перевіряються одразу.", "Збоку — всі розділи сайту, якщо захочеш повторити слова."] },
    ru: {
      hub: ["Привет! Я Даня. Сбоку — все разделы, из любого места можно перейти в любой.", "Начни с Тренажёра: слова темы — с картинками и озвучкой.", "Дважды кликни или тапни любое немецкое слово на сайте — оно ляжет в корзинку внизу, а оттуда — в тренажёр."],
      train: ["Я Люда. Здесь учим слова тем: знакомство, выбор из трёх, «скажи», «напиши».", "Одна большая кнопка — и идём дальше. Уровень можно подкрутить переключателем."],
      map: ["Это карта тем. Зелёное — пройдено, дальше — следующая тема."],
      own: ["Здесь твои слова из Чтива и фразы из текстов — тренируются так же, как слова тем."],
      voc: ["Это ёлка твоих слов: лампочки — понимаешь, шары — можешь сказать. Тапни ветку — увидишь уровень.", "Проверяй раз в месяц: слова каждый раз другие, а результат остаётся в «Моих проверках»."],
      retell: ["Я Роза. Здесь твои тексты: вставь или загрузи свой — и тапни незнакомое слово: оно ляжет в Корзинку с переводом.", "Текстом можно поделиться ссылкой — ученик откроет его и соберёт слова сам."],
      notes: ["Здесь твои заметки из Блокнота — он в твоём кабинете, под значком с ником.", "Можно писать самому или вставить скопированное. Заметки видишь только ты — после входа, на любом устройстве."],
      naht: ["Кинцуги: треснувшую чашку склеивают золотом — и она становится красивее. Так и с ошибками.", "Каждая ошибка приходит трижды: завтра, через 3 дня и через неделю."],
      basket: ["Это твоя Корзинка: у каждого слова — уровень, синонимы, антонимы и примеры с переводом.", "Сгруппируй слова по темам или уровню и нажми «Учи здесь и сейчас» — потренируем группу прямо тут."],
      pick: ["Здесь слова, которые ты собрал двойным тапом на страницах сайта.", "Нет перевода? Впиши его сам — и слово пойдёт в тренировку."],
      read: ["Я Ирина. Вставь любой текст или сфоткай страницу — разложу слова по уровням.", "Сохранённые тексты лежат здесь, открывай когда угодно."],
      "read-new": ["Вставь текст или нажми 📷 — я выровняю фото и прочитаю.", "После фото проверь текст: камера иногда ошибается."],
      "read-doc": ["Цвета — уровни слов: зелёный A1 … фиолетовый C2. Тапни слово — перевод, грамматика, синонимы.", "🔤 Подстрочник подпишет трудные слова, ▶ прочитает вслух. Выдели несколько слов — и фраза улетит в тренажёр."],
      "read-edit": ["Редактор: нажми уровень (A1, A2…) — сразу заменю трудные слова попроще, с артиклями и окончаниями.", "Оранжевые — можно заменить вручную, ⚠ — трудная фраза: разбить или сделать активной."],
      "read-words": ["Все слова текста по уровням. ↓ — синоним попроще, ↑ — посложнее.", "«✓ Знаю» — и слово больше не подсвечивается."],
      "read-sent": ["По одному предложению: оригинал, проще, дословно, выражения.", "Стрелками ◀ ▶ — дальше; «Новые слова → в тренажёр» — всё новое из предложения."],
      arch: ["Я Ирина. Здесь архив упражнений из уроков: выбери тему слов — и грамматику из того же урока.", "Можно и наоборот: выбери тему грамматики — соберу упражнения из всех уроков. Каждое упражнение — «Проверить».", "Вся грамматика теперь здесь: в режиме 🧩 — объяснения героев, тренировки, экзамены уровней и таблицы правил."],
      goethe: ["Я Игорь. Здесь подготовка к экзаменам: Goethe, DTZ, MSA, RSA, ЕПД — открывай свой урок."],
      tx: ["Я Роза. Здесь короткие тексты к темам: диалог и рассказ — читать легко даже с нуля.", "Выбери тему: сначала текст, потом разбор, вопросы и тесты. Слова из текста можно сразу учить в тренажёре."],
      "tx-text": ["Тапни любое слово — кто-то из нас объяснит перевод и форму. 🌐 — перевод фразы, ▶ — прочитаю вслух.", "Дважды тапни слово — и оно ляжет в корзинку внизу.", "Внизу — 🎭 разбор слов и грамматики, потом ❓ вопросы, 🔤 слова и 📐 грамматика."],
      gram: ["Я Ника. Здесь наши герои разбирают грамматику — по-человечески, с примерами.", "Выбери тему: сначала разговор, потом 5 быстрых заданий."],
      hw: ["Я Витя. Здесь твои уроки: две части и домашнее задание. Выбирай свой — новые сверху."],
      lesson: ["Это страница урока: Часть 1, Часть 2 и домашнее задание.", "Кнопка «🔗 Копировать» — чтобы отправить страницу себе или другим.", "Незнакомое слово? Дважды тапни его — оно ляжет в корзинку внизу."],
      lpart: ["Работай на странице урока — все разделы сайта на панели с разделами, если нужно повторить слова или грамматику.", "Незнакомое слово? Дважды тапни его — оно ляжет в корзинку внизу, а потом в тренажёр."],
      test: ["Делай тест спокойно: ответы проверяются сразу.", "Сбоку — все разделы сайта, если захочешь повторить слова."] } };

  [BASE + "fonts/fonts.css?v=2", BASE + "site.css?v=66"].forEach((h, i) => { const l = document.createElement("link"); l.rel = "stylesheet"; l.href = h; hold("css" + i);
    l.onload = () => { fitBar(); crBar(); rel("css" + i) }; l.onerror = () => rel("css" + i); document.head.appendChild(l) });   // шапку меряем, когда стили уже на месте
  const bar = document.createElement("nav"); bar.className = "sitebar"; document.body.prepend(bar);
  const g = document.createElement("div"); g.className = "sguide"; document.body.appendChild(g);
  let tipN = 0, lastKey = null;
  const accBtn = () => { const a = (() => { try { return JSON.parse(localStorage.getItem("sd_acc") || "null") } catch (e) { return null } })(), t = lang() === "ru" ? "Войти" : "Увійти";
    return a && a.nick ? `<button class="sb-acc on" type="button" title="${escH(a.nick)}" aria-label="${escH(a.nick)}"><span>${escH(a.nick.slice(0, 1).toUpperCase())}</span><b>${escH(a.nick)}</b></button>`
      : `<button class="sb-acc" type="button" title="${t}" aria-label="${t}">${svg("user")}<b>${t}</b></button>` };
  /* ⚡ 18.12 (просьба преподавателя): «Слова-спринт» (sprint.html) — кнопка на панели и на ободке круга у каждого урока; светится, пока есть что повторить
     или не набрана дневная норма новых слов; число — сколько слов ждут сейчас. На странице урока ведёт к словам этого урока (?l=<адрес>). */
  function wdCount() {
    let n = 0, any = false; const now = Date.now(), d = new Date(), dk = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
    ["de", "en"].forEach(l => { let S = null; try { S = JSON.parse(localStorage.getItem("sd_wd_" + l) || "null") } catch (e) { } if (!S || !S.w) return; any = true;
      for (const k in S.w) { const r = S.w[k]; if (r && r.b > 0 && r.due <= now) n++ } const F = S.fg && S.fg.w || {}; for (const k in F) if (F[k] && F[k].b > 0 && F[k].due <= now) n++;
      if (l === (localStorage.getItem("sd_wd_tl") || "de")) { const per = (S.go3 || {}).per || 10;      /* 27.12: столько же новых, сколько на входе «Слов» */ n += Math.max(0, per - ((S.day || {})[dk] || 0)) } });
    return { n, any };
  }
  const wdNum = () => { const c = wdCount(); return c.n > 0 ? `<i class="sb-n">${c.n > 99 ? "99+" : c.n}</i>` : "" };      // число на вкладке «⚡ Слова»
  /* 27.12 (преподаватель: «объедини две иконки — тренажёр и пульсирующую иконку интенсива»): отдельной ⚡ больше нет. Вкладка «Слова» одна:
     на странице урока ведёт к словам этого урока, светится, пока есть что учить или повторить */
  const wdGo = () => { const c = wdCount(), w = where(), m = location.pathname.match(/\/lessons\/([^/]+)\//); return { glow: !(w.sec === "sprint") && (c.n > 0 || !c.any && /^(lesson|lpart)$/.test(w.key)), q: m && /^(lesson|lpart)$/.test(w.key) ? "?l=" + encodeURIComponent(m[1]) : "" } };
  addEventListener("sd-wd", () => { wdTab() });
  const wdTab = () => { const b = bar.querySelector('.sb-tab[data-k="sprint"]'); if (b) { const n = b.querySelector(".sb-n"); if (n) n.remove(); b.insertAdjacentHTML("beforeend", wdNum()); b.classList.toggle("glow", wdGo().glow) } };
  addEventListener("storage", e => { if (e.key && e.key.startsWith("sd_wd_")) { wdTab() } });
  /* 24.12: 🏺 «Золоті шви» — лента на главной, в Кошику и в спринте: сколько своих ошибок ждёт сегодня (sd_naht, mind.js). Ничего не ждёт — ленты нет */
  function nahtBar() {
    if (EMBED || !/^(hub|hw|basket|sprint)$/.test(where().key || "")) return; let d = null; try { d = JSON.parse(localStorage.getItem("sd_naht") || "null") } catch (e) { }
    const L = Object.values(d && d.e || {}).filter(x => x && (x.n || 0) < 3 && x.due <= Date.now()), old = document.querySelector(".sd-nahtb"); if (old) old.remove(); if (!L.length) return;
    const at = document.getElementById("mylessons") || document.querySelector("main > .sub") || document.querySelector("main > h1"); if (!at) return; const ru_ = lang() === "ru", n = L.length, m = n % 100 > 10 && n % 100 < 15 ? 5 : n % 10, w = ru_ ? (m === 1 ? "тарелка ждёт" : m > 1 && m < 5 ? "тарелки ждут" : "тарелок ждут") : (m === 1 ? "тарілка чекає" : m > 1 && m < 5 ? "тарілки чекають" : "тарілок чекають");
    const a = document.createElement("a"); a.className = "sd-nahtb"; a.href = BASE + "naht.html"; a.innerHTML = `<svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="29" fill="#fff" stroke="#BFD0E6" stroke-width="2"/><circle cx="32" cy="32" r="18" fill="none" stroke="#5B86BD" stroke-width="2" stroke-dasharray="3 4"/><path class="g" d="M5 25l13 6 7-9 9 13 11-6 14 9" fill="none" stroke="#E0A21B" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg><span><b>${n} ${w} золотого шва</b><small>${ru_ ? "твои ошибки из тестов, 2 минуты" : "твої помилки з тестів, 2 хвилини"}</small></span><i>→</i>`;
    if (at.id === "mylessons") at.before(a); else at.after(a);
  }
  addEventListener("storage", e => { if (e.key === "sd_naht") nahtBar() }); addEventListener("pageshow", () => nahtBar()); addEventListener("hashchange", () => nahtBar());
  function drawBar() {
    const w = where(), t = T[lang()];
    bar.innerHTML = `<div class="sb-dock"><a class="sb-brand" href="${BASE}" aria-label="Sprich Deutsch">${LOGO}<b>Sprich<br>Deutsch</b></a><div class="sb-tabs">${SEC.filter(([k]) => k !== "meet" || isHost()).map(([k, href]) =>
      `<a class="sb-tab${(SEC_ON[w.sec] || w.sec) === k ? " on" : ""}${k === "sprint" && !EMBED && wdGo().glow ? " glow" : ""}" data-k="${k}" style="--c:${COL[k]}" href="${BASE}${href}${k === "sprint" ? wdGo().q : ""}"${k === "meet" ? ' target="_top"' : ""} title="${t[k]}"${w.sec === k ? ' aria-current="page"' : ""}>${svg(k)}<span>${t[k]}</span>${k === "sprint" ? wdNum() : ""}</a>`).join("")}</div>${w.key === "lpart" && !EMBED ? `<button class="sb-mn" type="button" title="${t.mn}" aria-label="${t.mn}">${svg("mn")}</button>` : ""}${accBtn()}</div>`;
    const ab = bar.querySelector(".sb-acc"); if (ab) { ab.onpointerdown = () => { try { padGrab = String(getSelection() || "").trim() } catch (e) { } }; ab.onclick = () => cabOpen() }
    const mb = bar.querySelector(".sb-mn"); if (mb) mb.onclick = () => { if (window.siteMN) window.siteMN.menu(mb) };      // 📌 помітки на полях уроку (mn.js, §46)
    const R = document.documentElement; R.dataset.sec = w.sec || "hub"; R.style.setProperty("--c-sec", COL[w.sec] || "#1C2238");
    /* страницы сайта: значки [data-ico] и подписи на втором языке [data-ru] */
    document.querySelectorAll("[data-ico]").forEach(e => { if (!e.firstChild) e.innerHTML = svg(e.dataset.ico) });
    document.querySelectorAll("[data-ru]").forEach(e => { if (e.dataset.uk === undefined) e.dataset.uk = e.innerHTML; e.innerHTML = lang() === "ru" ? e.dataset.ru : e.dataset.uk });
    document.querySelectorAll("[data-ru-aria]").forEach(e => { if (e.dataset.ukAria === undefined) e.dataset.ukAria = e.getAttribute("aria-label") || ""; e.setAttribute("aria-label", lang() === "ru" ? e.dataset.ruAria : e.dataset.ukAria) });
    if (!/^(test|lesson|lpart)$/.test(w.key)) R.lang = lang();
    R.classList.toggle("sd-kid", !/^(test|lpart)$/.test(w.key));      // заголовки мелком — на страницах сайта; тесты и части урока оформляют навыки
    crInit();
    window.dispatchEvent(new CustomEvent("sd-bar"));
  }
  window.siteIcon = svg; window.siteColor = COL; window.siteLang = () => lang();
  function drawGuide(open) {
    if (exOn && open === undefined) return;            // объяснение ошибки или напоминание о домашке — не перебиваем
    if (IN_MEET && !open) { g.innerHTML = ""; g.classList.remove("open"); return }    // во время видеоурока помощника в углу нет            // объяснение ошибки или напоминание о домашке — не перебиваем
    const w = where(); if (!w.key || (w.key === "hw" && document.querySelector(".hwstage"))) { g.innerHTML = ""; return }
    const tips = TIPS[lang()][w.key] || [], who = WHO[w.key.split("-")[0]] || WHO[w.sec] || "danya", t = T[lang()];
    if (!tips.length) { g.innerHTML = ""; return }
    if (w.key !== lastKey) { tipN = 0; lastKey = w.key }
    const seen = (LS("sg_seen") || "").split(",");
    if (open === undefined) open = w.key !== "test" && !window.sdStdOn && !seen.includes(w.key);      /* 30.12: на компьютере подсказка открывается только по нажатию — не ложится на содержимое */      // 23.12: в тесте подсказка сама не открывается — на телефоне закрывала задание
    if (open && !seen.includes(w.key)) LS("sg_seen", seen.concat(w.key).filter(Boolean).join(","));
    const img = BASE + `words/img/loc/sp/${who}_${open ? "talk" : "idle"}.webp`;
    g.innerHTML = `${open ? `<div class="sg-bub"><button class="sg-x" title="${t.hide}">✕</button>${tips[tipN % tips.length]}${tips.length > 1 ? `<button class="sg-more">${t.more}</button>` : ""}</div>` : ""}<img class="sg-who" src="${img}" alt="" draggable="false">`;
    g.classList.toggle("open", !!open);
    g.querySelector(".sg-who").onclick = () => drawGuide(!g.classList.contains("open"));
    const x = g.querySelector(".sg-x"); if (x) x.onclick = () => drawGuide(false);
    const m = g.querySelector(".sg-more"); if (m) m.onclick = () => { tipN++; drawGuide(true) };
  }
  /* ---- Уроки: сцена с героями над списком уроков ---- */
  const SP = (who, st) => BASE + `words/img/loc/sp/${who}_${st}.webp`;
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const HW = {
    uk: [["vitya", "Привіт! Я Вітя. Тут уроки: дві частини й домашнє завдання."], ["lyuda", "Знайди свій урок — він зверху, найсвіжіші перші."],
         ["vitya", "Відповіді перевіряються одразу, а результат летить викладачеві."], ["lyuda", "Помилився? Не страшно — червоне можна виправити."],
         ["vitya", "Перед тестом можна повторити слова в Тренажері 🧭"], ["lyuda", "Ми будемо поруч і підбадьорювати 💪"]],
    ru: [["vitya", "Привет! Я Витя. Здесь уроки: две части и домашнее задание."], ["lyuda", "Найди свой урок — он вверху, самые свежие первые."],
         ["vitya", "Ответы проверяются сразу, а результат улетает преподавателю."], ["lyuda", "Ошибся? Не страшно — красное можно исправить."],
         ["vitya", "Перед тестом можно повторить слова в Тренажёре 🧭"], ["lyuda", "Мы будем рядом и подбадривать 💪"]] };
  function hwStage() {
    const h = document.getElementById("hw"); if (!h || document.querySelector(".hwstage")) return;
    const st = document.createElement("div"); st.className = "hwstage";
    st.innerHTML = `<div class="hw-bub" id="hwb"></div><img class="hw-who l" id="hwa" alt="" draggable="false"><img class="hw-who r" id="hwc" alt="" draggable="false">`;
    (document.getElementById("mylessons") || h).after(st);              // 📌 «Мои уроки» — сразу под заголовком, сцена — под ними
    let i = 0, timer;
    const show = () => { const lines = HW[lang()], [who, txt] = lines[i % lines.length], left = who === "vitya";
      st.querySelector("#hwa").src = SP("vitya", left ? (i % 3 === 0 ? "wup" : "talk") : "idle");
      st.querySelector("#hwc").src = SP("lyuda", left ? "idle" : (i % 3 === 1 ? "wup" : "talk"));
      const b = st.querySelector("#hwb"); b.className = "hw-bub " + (left ? "l" : "r"); b.textContent = txt; b.style.animation = "none"; b.offsetHeight; b.style.animation = "";
      i++; clearTimeout(timer); timer = setTimeout(show, 5200) };
    st.onclick = show; show();
    document.querySelectorAll("#list a.t").forEach(a => a.addEventListener("click", () => { clearTimeout(timer);
      st.querySelector("#hwa").src = SP("vitya", "cheer"); st.querySelector("#hwc").src = SP("lyuda", "cheer");
      st.querySelector("#hwb").textContent = lang() === "ru" ? "Вперёд! Удачи! 🍀" : "Вперед! Успіху! 🍀" }));
  }
  /* ---- тест ДЗ: помощник радуется верным ответам и подбадривает при ошибках ---- */
  const RE = {
    uk: { ok: ["Так! ✓", "Чудово!", "Є!", "Молодець!", "Супер!"], bad: ["Нічого — подивись ще раз 🙂", "Майже! Підказка поруч", "Помилка — це теж навчання"],
          many: n => `${n} правильно — так тримати!`, mix: (o, b) => `✓ ${o} · ✗ ${b} — виправ червоне, і буде ідеально`, all: n => `Усі ${n} правильно! 🎉` },
    ru: { ok: ["Да! ✓", "Отлично!", "Есть!", "Молодец!", "Супер!"], bad: ["Ничего — посмотри ещё раз 🙂", "Почти! Подсказка рядом", "Ошибка — это тоже учёба"],
          many: n => `${n} правильно — так держать!`, mix: (o, b) => `✓ ${o} · ✗ ${b} — исправь красное, и будет идеально`, all: n => `Все ${n} правильно! 🎉` } };
  /* ---- тест ДЗ: персонаж коротко объясняет ошибку (страница теста вызывает window.siteExplain) ----
     list: [{who: "nika"|"lyuda"|"vitya", title, why, more: {href, label}}]; объяснения идут по очереди, «Далі» — следующее;
     если more ведёт на тему Грамматики (#/gram/<id>) — рядом вторая ссылка на её Тренировку (#/gram/<id>/test) */
  let exQ = [], exOn = false;
  const escH = s => String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  function exShow(L) {
    if (!exQ.length) { exOn = false; drawGuide(false); return }
    exOn = true; const x = exQ[0], n = exQ.length - 1, who = x.who || "vitya";
    g.innerHTML = `<div class="sg-bub exp"><button class="sg-x" title="${T[lang()].hide}">✕</button>${x.title ? `<div class="sg-eh">${escH(x.title)}</div>` : ""}<div>${escH(x.why)}</div>` +
      (x.more ? `<a class="sg-link" href="${escH(x.more.href)}" target="_blank" rel="noopener">${escH(x.more.label)} →</a>` : "") +
      (x.more && /#\/gram\/[\w-]+$/.test(x.more.href) ? `<a class="sg-link" href="${escH(x.more.href)}/test" target="_blank" rel="noopener">${T[lang()].drill} →</a>` : "") +
      `<button class="sg-more">${n ? `${escH(L.next)} (${n})` : escH(L.ok)}</button></div><img class="sg-who jump" src="${SP(who, "talk")}" alt="" draggable="false">`;
    g.classList.add("open");
    g.querySelector(".sg-more").onclick = () => { exQ.shift(); exShow(L) };
    g.querySelector(".sg-x").onclick = () => { exQ = []; exShow(L) };
    g.querySelector(".sg-who").onclick = () => { exQ.shift(); exShow(L) };
  }
  window.siteExplain = (list, L) => { list = (list || []).filter(x => x && x.why); if (!list.length) return;
    const was = exQ.length; exQ = exQ.concat(list); if (!was) exShow(L || { next: "→", ok: "OK" }) };
  function testReact() {
    let ok = 0, bad = 0, t = null, back = null;
    const say = () => { t = null; if (exOn || (window.hwxQuiet && window.hwxQuiet())) { ok = bad = 0; return } if (!ok && !bad) return;
      const r = RE[lang()], who = WHO.hw, txt = bad && ok > bad && ok + bad >= 3 ? r.mix(ok, bad) : bad ? pick(r.bad) : ok >= 3 ? (ok >= 6 ? r.all(ok) : r.many(ok)) : pick(r.ok);
      g.innerHTML = `<div class="sg-bub react">${txt}</div><img class="sg-who jump" src="${SP(who, bad && ok <= bad ? "oops" : "cheer")}" alt="" draggable="false">`;
      g.classList.add("open"); g.querySelector(".sg-who").onclick = () => drawGuide(true);
      ok = bad = 0; clearTimeout(back); back = setTimeout(() => { if (!exOn) drawGuide(false) }, 3600) };
    const seen = new WeakSet();
    const note = el => { if (!el.classList || g.contains(el) || bar.contains(el) || seen.has(el)) return;
      const o = el.classList.contains("ok"), b = el.classList.contains("bad"); if (!o && !b) return; seen.add(el); o ? ok++ : bad++; if (!t) t = setTimeout(say, 250) };
    new MutationObserver(ms => ms.forEach(m => {
      if (m.type === "attributes") { const el = m.target; if (!(el.classList.contains("ok") || el.classList.contains("bad"))) seen.delete(el); else note(el) }
      else m.addedNodes.forEach(n => { if (n.nodeType === 1) { note(n); n.querySelectorAll && n.querySelectorAll(".ok,.bad").forEach(note) } })
    })).observe(document.body, { subtree: true, childList: true, attributes: true, attributeFilter: ["class"] });
  }
  /* ---- «Нас много»: счётчик посещений (Abacus — открытый бесплатный счётчик; уходят только числа, без имён и cookies) ----
     people — новые браузеры за всё время; visits — заходы (сеанс); u-ГГГГ-ММ-ДД — люди за день; s-<раздел>-ГГГГ-ММ — заходы в раздел за месяц. */
  const NS = "sprichdeutsch2027", ABA = "https://abacus.jasoncameron.dev";
  const kyivDay = (d = new Date()) => { try { return new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Kyiv" }).format(d) } catch (e) { return d.toISOString().slice(0, 10) } };
  window.siteStats = { NS, ABA, kyivDay };
  function countVisit() {
    if (EMBED) return;
    if (!/github\.io$/.test(location.hostname)) return;                // локальные проверки не считаем
    const SS = (k, v) => { try { if (v === undefined) return sessionStorage.getItem(k); sessionStorage.setItem(k, v) } catch (e) { return "1" } };
    const hit = k => { try { fetch(`${ABA}/hit/${NS}/${k}`, { mode: "cors" }).catch(() => { }) } catch (e) { } };
    const day = kyivDay(), sec = where().sec;
    if (!LS("sd_seen")) { LS("sd_seen", day); hit("people") }
    if (LS("sd_day") !== day) { LS("sd_day", day); hit("u-" + day) }
    if (!SS("sd_vis")) { SS("sd_vis", "1"); hit("visits") }
    if (sec && !SS("sd_s_" + sec)) { SS("sd_s_" + sec, "1"); hit(`s-${sec}-${day.slice(0, 7)}`) }
    if (APP && !SS("sd_appv")) { SS("sd_appv", "1"); hit("app-" + day.slice(0, 7)) }          // 📲 заход из установленного приложения (§64)
  }
  /* ---- Рождество: гирлянда на шапке, лёгкий снег, ёлка в углу (качается от ветра, в снегу, с гирляндой) ----
     Включается само с 30 ноября по 7 января включительно (дата по Киеву); ?xmas=1 / ?xmas=0 в адресе — проверить вне сезона.
     Рисунки не ловят нажатия и не закрывают кнопки; при «уменьшить движение» снег не идёт; при печати всё скрыто. */
  function xmasOn() { const q = location.search.match(/[?&]xmas=([01])/); if (q) return q[1] === "1";
    const md = kyivDay().slice(5); return md >= "11-30" || md <= "01-07" }
  const XC = ["#E5484D", "#F5B83D", "#2E9E6B", "#3D7BE0", "#F07CC0"];
  function xmasBar() {
    if (!xmasOn() || IN_MEET) return; const d = bar.querySelector(".sb-dock"); if (!d || d.querySelector(".sx-garland")) return;
    let b = ""; for (let s = 0; s < 4; s++) for (const t of [.2, .5, .8]) { const i = s * 3 + [.2, .5, .8].indexOf(t);
      b += `<i style="left:${(s + t) * 25}%;top:${1 + 10 * Math.sin(Math.PI * t)}px;--b:${XC[i % XC.length]};animation-delay:${(i * 0.37) % 2.2}s"></i>` }
    const gl = document.createElement("div"); gl.className = "sx-garland"; gl.setAttribute("aria-hidden", "true");
    gl.innerHTML = `<svg viewBox="0 0 100 14" preserveAspectRatio="none"><path d="M0 2Q12.5 22 25 2T50 2T75 2T100 2" fill="none" stroke="#2F4A3A" stroke-width="1.4" vector-effect="non-scaling-stroke"/></svg>${b}`;
    d.appendChild(gl) }
  /* ёлка мелком (3.12): ярусы качаются, как от ветра (каждый следующий — чуть сильнее), на ветках снег, гирлянда мигает, звезда мерцает */
  function firSvg() {
    crS = 41; const T = [[60, 66, 128, 52, 34], [60, 40, 98, 40, 26], [60, 16, 66, 28, 18]];   // ярус: x вершины, y вершины, y низа, полуширина низа, полуширина «ступеньки»
    const tier = ([x, y, b, w, s], i) => { const m = y + (b - y) * .55;
      const d = `M${x} ${y}L${x + s} ${m}L${x + s - 7} ${m + 1}L${x + w} ${b}L${x - w} ${b}L${x - s + 7} ${m + 1}L${x - s} ${m}Z`;
      const id = "sx-tc" + i, snow = [];
      for (let k = -w + 2; k < w - 6; k += 6.5 + crR() * 2.5) snow.push(`M${x + k} ${b - 1}q4 ${-4.5 - crR() * 2} 8.5 0q-4.2 ${5 + crR() * 2.5} -8.5 0z`);
      snow.push(`M${x} ${y - 1}L${x + 11} ${y + 15}q-3 4 -6 1q-2.5 4 -5 0q-2.5 4 -5 0q-3 3 -6 -1z`);
      for (const sg of [-1, 1]) snow.push(`M${x + sg * (s - 12)} ${m}q${sg * 6} -4 ${sg * 13} 1q${-sg * 6} 5 ${-sg * 13} -1z`);
      return `<defs><clipPath id="${id}"><path d="${d}"/></clipPath></defs><path d="${d}" fill="${["#2E8B57", "#2F9660", "#34A267"][i]}" stroke="#1F6B43" stroke-width="1.6" stroke-linejoin="round" filter="url(#sd-cr)"/>` +
        `<g clip-path="url(#${id})"><path d="M${x} ${y - 4}L${x + w + 4} ${b + 4}H${x}Z" fill="#1F6B43" opacity=".28"/><path d="${crHatch(120, 160, 5)}" fill="none" stroke="#7CCB8F" stroke-width="1.3" opacity=".35"/></g>` +
        `<path d="${snow.join("")}" fill="#fff" stroke="#BFD3E6" stroke-width=".7" filter="url(#sd-cri)"/>` };
    const glr = (x1, y1, cx, cy, x2, y2, n, o) => { let b = ""; for (let i = 0; i < n; i++) { const t = (i + .5) / n, u = 1 - t, px = u * u * x1 + 2 * u * t * cx + t * t * x2, py = u * u * y1 + 2 * u * t * cy + t * t * y2;
        b += `<circle class="sx-bulb" cx="${px.toFixed(1)}" cy="${(py + 2.6).toFixed(1)}" r="2.8" style="--b:${XC[(i + o) % XC.length]};animation-delay:${((i + o) * .43) % 2.4}s"/>` }
      return `<path d="M${x1} ${y1}Q${cx} ${cy} ${x2} ${y2}" fill="none" stroke="#3B4A3F" stroke-width="1" opacity=".8"/>${b}` };
    return `<svg viewBox="0 0 120 160" aria-hidden="true">` +
      `<path d="M54 126h12v18h-12z" fill="#8C6A4A" stroke="#5E4530" stroke-width="1.2" filter="url(#sd-cr)"/>` +
      `<path d="M4 152q18-16 56-16t56 16q-56 10-112 0z" fill="#fff" stroke="#BFD3E6" stroke-width="1.1" filter="url(#sd-cri)"/>` +
      `<g class="sw1">${tier(T[0], 0)}${glr(26, 104, 62, 122, 100, 106, 6, 0)}` +
        `<g class="sw2">${tier(T[1], 1)}${glr(34, 78, 60, 92, 88, 76, 5, 2)}` +
          `<g class="sw3">${tier(T[2], 2)}${glr(44, 50, 60, 60, 76, 48, 3, 4)}` +
            `<path class="sx-star" d="M60 2l2.6 5.4 5.9.8-4.3 4.1 1 5.9L60 15.4l-5.2 2.8 1-5.9-4.3-4.1 5.9-.8z" fill="#F5B83D" stroke="#C98A12" stroke-width="1" filter="url(#sd-cri)"/>` +
      `</g></g></g><path d="M22 147l1.5 .5M88 143l1.5 .4M40 150l1 .3" stroke="#BFD3E6" stroke-width="1.4" stroke-linecap="round"/></svg>` }
  function xmas() {
    if (!xmasOn() || IN_MEET || document.querySelector(".sx-fir")) return;
    document.documentElement.classList.add("sd-xmas");
    crDefs(); const fir = document.createElement("div"); fir.className = "sx-fir"; fir.setAttribute("aria-hidden", "true"); fir.innerHTML = firSvg();
    document.body.appendChild(fir);
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const cv = document.createElement("canvas"); cv.className = "sx-snow"; cv.setAttribute("aria-hidden", "true"); document.body.appendChild(cv);
    const cx = cv.getContext("2d"); let W, H, F = [];
    const size = () => { const r = devicePixelRatio || 1; W = innerWidth; H = innerHeight; cv.width = W * r; cv.height = H * r; cx.setTransform(r, 0, 0, r, 0, 0);
      const n = Math.round(Math.min(70, W / 16)); while (F.length < n) F.push({ x: Math.random() * W, y: Math.random() * H, r: 1 + Math.random() * 2.4, v: .3 + Math.random() * .7, w: Math.random() * 6.28 }); F.length = n };
    size(); addEventListener("resize", size);
    const step = () => { if (!document.hidden) { cx.clearRect(0, 0, W, H);
      for (const f of F) { f.y += f.v; f.w += .012; f.x += Math.sin(f.w) * .35; if (f.y > H + 4) { f.y = -4; f.x = Math.random() * W }
        cx.beginPath(); cx.arc(f.x, f.y, f.r, 0, 6.283); cx.fillStyle = `rgba(150,180,206,${.35 + f.r / 7})`; cx.fill() } }
      requestAnimationFrame(step) };
    requestAnimationFrame(step) }
  /* ---- список слов → 📋 копировать (в любой документ) и PDF (печать → «Сохранить как PDF»). Корзинка и «Мои слова» тренажёра (window.siteWordsExport) ---- */
  const EXT = {
    uk: { copy: "Копіювати", copied: "✓ Скопійовано — встав у будь-який документ", noCopy: "Не вдалося скопіювати", pdf: "Завантажити PDF", prn: "Друк",
          saved: "✓ PDF збережено — шукай у «Завантаженнях»", making: "Готую PDF…", noPdf: "Не вдалося зробити PDF — спробуй «Друк»", page: "с.",
          title: "Мої слова", w: "Слово", tr: "Переклад", ex: "Приклад", hint: "У вікні друку обери «Зберегти як PDF»" },
    ru: { copy: "Копировать", copied: "✓ Скопировано — вставь в любой документ", noCopy: "Не удалось скопировать", pdf: "Скачать PDF", prn: "Печать",
          saved: "✓ PDF сохранён — ищи в «Загрузках»", making: "Готовлю PDF…", noPdf: "Не удалось сделать PDF — попробуй «Печать»", page: "стр.",
          title: "Мои слова", w: "Слово", tr: "Перевод", ex: "Пример", hint: "В окне печати выбери «Сохранить как PDF»" } };
  const today = () => { try { return new Date().toLocaleDateString(lang() === "ru" ? "ru-RU" : "uk-UA") } catch (e) { return kyivDay() } };
  /* rows: [{w, tr?, ex?}] → текст: «слово — перевод», пример строкой ниже */
  function wordsText(title, rows) {
    return `${title} · ${today()}\n\n` + rows.map(r => `${r.w}${r.tr ? " — " + r.tr : ""}${r.ex ? "\n    " + r.ex : ""}`).join("\n") + "\n";
  }
  async function copyText(s) {
    try { await navigator.clipboard.writeText(s); return true } catch (e) { }
    try { const ta = document.createElement("textarea"); ta.value = s; ta.setAttribute("readonly", ""); ta.style.cssText = "position:fixed;left:-9999px;top:0";
      document.body.appendChild(ta); ta.select(); ta.setSelectionRange(0, s.length); const ok = document.execCommand("copy"); ta.remove(); return ok } catch (e) { return false }
  }
  /* печатный лист: на время печати видна только таблица слов; имя файла PDF = заголовок вкладки */
  function printWords(title, rows) {
    const t = EXT[lang()], hasTr = rows.some(r => r.tr), hasEx = rows.some(r => r.ex);
    let box = document.getElementById("sd-print"); if (!box) { box = document.createElement("div"); box.id = "sd-print"; document.body.appendChild(box) }
    box.innerHTML = `<h1>${escH(title)}</h1><p class="sdp-meta">${today()} · ${rows.length} · Sprich Deutsch</p>
      <table><thead><tr><th>№</th><th>${t.w}</th>${hasTr ? `<th>${t.tr}</th>` : ""}${hasEx ? `<th>${t.ex}</th>` : ""}</tr></thead><tbody>${rows.map((r, i) =>
      `<tr><td>${i + 1}</td><td class="sdp-w" lang="${r.tl || "de"}">${escH(r.w)}</td>${hasTr ? `<td>${escH(r.tr || "")}</td>` : ""}${hasEx ? `<td class="sdp-ex" lang="${r.tl || "de"}">${escH(r.ex || "")}</td>` : ""}</tr>`).join("")}</tbody></table>`;
    const R = document.documentElement, was = document.title;
    R.classList.add("sd-printing"); document.title = `${title} ${kyivDay()}`;
    const done = () => { R.classList.remove("sd-printing"); document.title = was; removeEventListener("afterprint", done) };
    addEventListener("afterprint", done); setTimeout(() => { try { print() } catch (e) { } setTimeout(() => { if (R.classList.contains("sd-printing") && !matchMedia("print").matches) done() }, 60000) }, 60);
  }
  /* настоящий файл PDF → сразу в «Загрузки» (jsPDF + шрифт Onest с кириллицей и умлаутами; грузятся только по нажатию) */
  let pdfLib = null;
  const loadPdfLib = () => pdfLib || (pdfLib = new Promise((res, rej) => { if (window.jspdf) return res(window.jspdf);
    const sc = document.createElement("script"); sc.src = BASE + "lib/jspdf/jspdf.umd.min.js"; sc.onload = () => res(window.jspdf); sc.onerror = () => { pdfLib = null; rej(new Error("jspdf")) }; document.head.appendChild(sc) }));
  const b64 = buf => { const a = new Uint8Array(buf); let s = ""; for (let i = 0; i < a.length; i += 0x8000) s += String.fromCharCode.apply(null, a.subarray(i, i + 0x8000)); return btoa(s) };
  const font = n => fetch(BASE + `fonts/pdf/Onest-${n}.ttf`).then(r => { if (!r.ok) throw new Error("font"); return r.arrayBuffer() });
  async function savePdf(title, rows) {
    const t = EXT[lang()], [lib, reg, bold] = await Promise.all([loadPdfLib(), font("Regular"), font("Bold")]);
    const doc = new lib.jsPDF({ unit: "mm", format: "a4" });
    doc.addFileToVFS("Onest-Regular.ttf", b64(reg)); doc.addFont("Onest-Regular.ttf", "Onest", "normal");
    doc.addFileToVFS("Onest-Bold.ttf", b64(bold)); doc.addFont("Onest-Bold.ttf", "Onest", "bold");
    doc.setProperties({ title: `${title} ${today()}`, creator: "Sprich Deutsch" });
    const M = 16, PW = 210, PH = 297, hasTr = rows.some(r => r.tr), hasEx = rows.some(r => r.ex), INK = [28, 34, 56], MUTE = [99, 106, 130], LINE = [226, 229, 238];
    const cols = [{ k: "n", h: "№", w: 9 }], rest = PW - 2 * M - 9;
    if (hasTr && hasEx) cols.push({ k: "w", h: t.w, w: 44 }, { k: "tr", h: t.tr, w: 50 }, { k: "ex", h: t.ex, w: rest - 94 });
    else if (hasTr) cols.push({ k: "w", h: t.w, w: 70 }, { k: "tr", h: t.tr, w: rest - 70 });
    else if (hasEx) cols.push({ k: "w", h: t.w, w: 56 }, { k: "ex", h: t.ex, w: rest - 56 });
    else cols.push({ k: "w", h: t.w, w: rest });
    let y = M, pg = 1;
    const head = () => { doc.setFont("Onest", "normal"); doc.setFontSize(9); doc.setTextColor(...MUTE); let x = M;
      cols.forEach(c => { doc.text(c.h, x + 1, y + 4); x += c.w }); y += 6.5; doc.setDrawColor(...INK); doc.setLineWidth(.45); doc.line(M, y, PW - M, y); y += 1 };
    const foot = () => { doc.setFont("Onest", "normal"); doc.setFontSize(8); doc.setTextColor(...MUTE); doc.text(`Sprich Deutsch · ${t.page} ${pg}`, PW - M, PH - 8, { align: "right" }) };
    doc.setFont("Onest", "bold"); doc.setFontSize(20); doc.setTextColor(...INK); doc.text(title, M, y + 7); y += 12;
    doc.setFont("Onest", "normal"); doc.setFontSize(9); doc.setTextColor(...MUTE); doc.text(`${today()} · ${rows.length}`, M, y); y += 8;
    head();
    rows.forEach((r, i) => {
      doc.setFontSize(11);
      const cell = c => { const v = c.k === "n" ? String(i + 1) : String(r[c.k] || ""); doc.setFont("Onest", c.k === "w" ? "bold" : "normal"); return doc.splitTextToSize(v, c.w - 2.5) };
      const L = cols.map(cell), h = Math.max(...L.map(l => l.length)) * 4.9 + 3.6;
      if (y + h > PH - M - 6) { foot(); doc.addPage(); pg++; y = M; head() }
      let x = M;
      cols.forEach((c, j) => { doc.setFont("Onest", c.k === "w" ? "bold" : "normal"); doc.setTextColor(...(c.k === "n" || c.k === "ex" ? MUTE : INK)); doc.text(L[j], x + 1, y + 5.4); x += c.w });
      y += h; doc.setDrawColor(...LINE); doc.setLineWidth(.2); doc.line(M, y, PW - M, y);
    });
    foot();
    doc.save(`${title} ${kyivDay()}.pdf`);
  }
  window.siteWordsExport = { text: wordsText, copy: copyText, print: printWords, pdf: savePdf, L: () => EXT[lang()] };
  /* ---- 🧺 Корзинка слов: двойной клик / двойной тап по немецкому или английскому слову на любой странице сайта ----
     1) рядом со словом — перевод (начальная форма, перевод на языке интерфейса, 🔊); 2) слово закрашено красным мелком —
     и это слово дальше закрашивается на всех страницах (sd_marks); 3) слово само ложится в корзинку внизу (sd_basket);
     4) по бокам страницы (если есть место) — напоминалки «слово — перевод» из закрашенных слов; ✓ — «знаю», убрать;
     5) уход со страницы (ссылка сайта, другой раздел тренажёра) — окно: что сделать со словами этой страницы
        (оставить в Корзинке, скачать PDF, скопировать, распечатать). Закрытие вкладки / перезагрузка — стандартный вопрос браузера,
        а окно со словами покажется при следующем заходе на сайт. Кириллицу и поля ввода не трогаем. */
  const BK = {
    uk: { title: "Кошик", how: "Двічі торкнись слова — і воно тут", send: "✓ У тренажер", clear: "Очистити", del: "Прибрати", fold: "Згорнути", open: "Розгорнути",
          keep: "Залишити в кошику", kept: n => `✓ У Кошику: ${n}`, openB: "Відкрити →",
          sent: n => `✓ У тренажері: ${n}`, sentWait: "✓ Слова чекають у тренажері", login: "Увійди в тренажер під своїм ніком — слова підтягнуться самі.",
          go: "Вчити →", have: "вже в кошику", other: "англійські — у профілі з англійською", full: "Кошик повний (60)",
          noTr: "перекладу поки немає", noKey: "цього слова немає в ключах уроку", name: "ім'я чи назва", part: "складне слово:", sep: "дієслово з відокремлюваною частиною",
          say: "Послухати", unmark: "Стерти позначку", rem: "Повторюємо", know: "Знаю — прибрати", forms: "📋 Усі форми", formsT: "Форми слова", close: "Закрити", guess: "слова немає в словнику — форми за правилами, можуть бути неточні",
          askT: n => `Слова з цієї сторінки: ${n}`, askPrev: n => `Слова з минулої сторінки: ${n}`, askQ: "Що з ними зробити?",
          keepL: "Залишити в Кошику", pdfL: "Зберегти на комп'ютер (PDF)", copyL: "Скопіювати", prnL: "Роздрукувати",
          later: "Вирішу потім", done: "Готово", goOn: "Далі →", kept2: "✓ У Кошику", saved2: "✓ Збережено", copied2: "✓ Скопійовано", printed2: "✓ Надруковано" },
    ru: { title: "Корзинка", how: "Дважды тапни слово — и оно здесь", send: "✓ В тренажёр", clear: "Очистить", del: "Убрать", fold: "Свернуть", open: "Развернуть",
          keep: "Оставить в корзине", kept: n => `✓ В Корзинке: ${n}`, openB: "Открыть →",
          sent: n => `✓ В тренажёре: ${n}`, sentWait: "✓ Слова ждут в тренажёре", login: "Войди в тренажёр под своим ником — слова подтянутся сами.",
          go: "Учить →", have: "уже в корзинке", other: "английские — в профиле с английским", full: "Корзинка полна (60)",
          noTr: "перевода пока нет", noKey: "этого слова нет в ключах урока", name: "имя или название", part: "сложное слово:", sep: "глагол с отделяемой частью",
          say: "Послушать", unmark: "Стереть пометку", forms: "📋 Все формы", formsT: "Формы слова", close: "Закрыть", guess: "слова нет в словаре — формы по правилам, могут быть неточны", rem: "Повторяем", know: "Знаю — убрать",
          askT: n => `Слова с этой страницы: ${n}`, askPrev: n => `Слова с прошлой страницы: ${n}`, askQ: "Что с ними сделать?",
          keepL: "Оставить в Корзинке", pdfL: "Сохранить на компьютер (PDF)", copyL: "Скопировать", prnL: "Распечатать",
          later: "Решу потом", done: "Готово", goOn: "Дальше →", kept2: "✓ В Корзинке", saved2: "✓ Сохранено", copied2: "✓ Скопировано", printed2: "✓ Напечатано" } };
  const CPY = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="8.5" y="8.5" width="11.5" height="12.5" rx="2.5"/><path d="M15.5 8.5V6A2.5 2.5 0 0 0 13 3.5H6.5A2.5 2.5 0 0 0 4 6v8.5A2.5 2.5 0 0 0 6.5 17h2"/></svg>';
  const DL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v11m-4.5-4.5L12 15l4.5-4.5M5 19.5h14"/></svg>';
  const PRN = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 8.5V4h10v4.5"/><rect x="3.5" y="8.5" width="17" height="8" rx="2"/><path d="M7 14h10v6H7z"/></svg>';
  const BMAX = 60, MMAX = 300, LET = /[A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ'’-]/;
  const jget = k => { try { return JSON.parse(LS(k) || "[]") || [] } catch (e) { return [] } };
  const jset = (k, a) => LS(k, JSON.stringify(a));
  const same = (a, b) => a.tl === b.tl && a.w.toLowerCase() === b.w.toLowerCase();
  /* 22.12: «der Vertrag» и «Vertrag» — одно слово (свои слова, слова урока и заметок приходят с артиклем) */
  const bkKey = w => String(w || "").toLowerCase().replace(/\s+/g, " ").trim().replace(/^(der|die|das|the|a|an|to)\s+/, "");
  const same2 = (a, b) => a.tl === b.tl && (bkKey(a.w) === bkKey(b.w) || !!b.lem && bkKey(a.w) === bkKey(b.lem));
  const bk = document.createElement("div"); bk.className = "sbk"; bk.setAttribute("role", "region");
  const pad = document.createElement("div"); pad.className = "sbk-pad";
  let bkMsg = null, bkMsgT = null;
  /* «страница» — адрес, а в тренажёре ещё и раздел (#/tx/3/3a) — уход из раздела тоже уход со страницы */
  const PGID = Math.random().toString(36).slice(2, 9);
  const pageKey = () => location.pathname + (/\/words\//.test(location.pathname) ? location.hash.split("?")[0] : "");
  let curPage = pageKey();
  /* язык слова: тренажёр знает сам, уроки и тесты — по имени файла (de…/en…), иначе по буквам */
  /* 14.12: язык слова задаёт блок с data-sdtl (свои тексты в «Переказах»: немецкий или английский) */
  function nodeTL(n) { try { const e = n && (n.nodeType === 1 ? n : n.parentElement), c = e && e.closest("[data-sdtl]"); return c && /^(de|en)$/.test(c.dataset.sdtl) ? c.dataset.sdtl : "" } catch (e) { return "" } }
  function pageTL(w) {
    if (/[äöüßÄÖÜ]/.test(w)) return "de";
    try { if (/\/words\//.test(location.pathname)) {
      if (/^#\/tx/.test(location.hash) && typeof txTL === "function") return txTL();
      if (typeof P !== "undefined" && P && P.tl) return P.tl;
      return LS("wr_cur_tl") || "de" } } catch (e) { }
    const p = decodeURIComponent(location.pathname);
    if (/\/(en|be)\d|\/en_|\/english/i.test(p)) return "en";   // 17.12: be… — Business English
    if (/\/de\d|\/de_|\/dtz/i.test(p)) return "de";
    return document.documentElement.lang === "en" ? "en" : "de";
  }
  /* слово под точкой (x, y): позиция курсора в тексте → расширяем до границ слова → проверяем, что точка правда на нём */
  function wordAt(x, y) {
    let node, off;
    if (document.caretPositionFromPoint) { const c = document.caretPositionFromPoint(x, y); if (!c) return null; node = c.offsetNode; off = c.offset }
    else if (document.caretRangeFromPoint) { const r = document.caretRangeFromPoint(x, y); if (!r) return null; node = r.startContainer; off = r.startOffset }
    if (!node || node.nodeType !== 3) return null;
    const s = node.data; let a = off, b = off;
    while (a > 0 && LET.test(s[a - 1])) a--;
    while (b < s.length && LET.test(s[b])) b++;
    while (a < b && /['’-]/.test(s[a])) a++;
    while (b > a && /['’-]/.test(s[b - 1])) b--;
    const w = s.slice(a, b);
    if (w.length < 2 || !/[A-Za-zÄÖÜäöüß]/.test(w)) return null;
    if (/[Ѐ-ӿ]/.test(s.slice(Math.max(0, a - 1), b + 1))) return null;
    const rg = document.createRange(); rg.setStart(node, a); rg.setEnd(node, b);
    const hit = [...rg.getClientRects()].some(r => x >= r.left - 4 && x <= r.right + 4 && y >= r.top - 4 && y <= r.bottom + 4);
    if (!hit) return null;
    return { w, node, a, rg, rect: rg.getBoundingClientRect() };
  }
  /* 15.12: слово под точкой внутри элемента по рамкам самих слов (Range), а не по курсору — так находятся слова в кнопках,
     кирпичиках, плитках, карточках (там caretPositionFromPoint часто ничего не даёт) */
  function wordIn(x, y, root) {
    if (!root) return null; const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let nd;
    while ((nd = tw.nextNode())) {
      const s = nd.data, re = /[A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ][A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ'’-]*/g; let m;
      while ((m = re.exec(s))) {
        let a = m.index, b = a + m[0].length; while (b > a && /['’-]/.test(s[b - 1])) b--; const w = s.slice(a, b);
        if (w.length < 2 || /[Ѐ-ӿ]/.test(s.slice(Math.max(0, a - 1), b + 1))) continue;
        const rg = document.createRange(); rg.setStart(nd, a); rg.setEnd(nd, b);
        if ([...rg.getClientRects()].some(r => x >= r.left - 3 && x <= r.right + 3 && y >= r.top - 3 && y <= r.bottom + 3)) return { w, node: nd, a, rg, rect: rg.getBoundingClientRect() };
      }
    }
    return null;
  }
  /* предложение вокруг слова — пример для карточки (только латиница, до 160 знаков) и контекст для перевода */
  function sentenceOf(node, w) {
    let el = node.parentElement;
    while (el && el !== document.body && getComputedStyle(el).display === "inline") el = el.parentElement;
    const txt = ((el && el.innerText) || node.data || "").replace(/\s+/g, " ").trim().slice(0, 3000);
    const s = txt.split(/(?<=[.!?…])\s+/).find(x => new RegExp(`(^|[^A-Za-zÄÖÜäöüß])${w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}([^A-Za-zÄÖÜäöüß]|$)`).test(x)) || "";
    const c = s.replace(/^[^A-Za-zÄÖÜäöüß„“"«(¿¡]+/, "").trim();      // без «1.🏠» в начале
    return !c || /[Ѐ-ӿ]/.test(c) || c.split(" ").length < 2 ? "" : c.slice(0, 160);
  }
  /*TR{ перевод слова — словарь words/data/tr2 (tools/tr_build.py): форма → номер леммы → [лемма, ru, uk]; с учётом предложения:
     Sie / sie, Essen / essen, «es gibt», отделяемые приставки (fängt … an → anfangen), сложные слова (Wohnungssuche ≈ квартира + поиск).
     Проверка — node tools/tr_test.js. */
  const TRB = 1024, TRD = "words/data/tr2/";
  const trH = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0 } return h };
  const trC = {};
  /* 22.12: файл словаря не загрузился (сеть) — trFail растёт: такое «перевода нет» не запоминаем навсегда, спросим ещё раз */
  let trFail = 0;
  const trGet = (tl, f) => trC[tl + f] || (trC[tl + f] = fetch(BASE + TRD + tl + "/" + f + ".json?v=10").then(r => { if (r.ok) return r.json(); if (r.status === 404) return {}; throw 0 }).catch(() => { trFail++; delete trC[tl + f]; return {} }));
  /* значение в словаре: номер леммы; [сущ., другое] — по большой букве; [сущ. или -1, прилагательное, глагол] — причастие: глагол, если рядом haben / sein / werden */
  const AUX = /(^|[^a-zäöüß])(habe|hast|hat|haben|habt|hatte|hattest|hatten|hättest|hätte|hätten|bin|bist|ist|sind|seid|war|warst|waren|wäre|wird|wirst|werden|wurde|wurden|worden)([^a-zäöüß]|$)/i;
  const trId = async (tl, k, noun, sent) => { const v = (await trGet(tl, "f" + (trH(k) % TRB).toString(16).padStart(3, "0")))[k];
    if (v === undefined) return null; if (!Array.isArray(v)) return v;
    if (noun && v[0] >= 0) return v[0]; return v.length > 2 && sent && AUX.test(sent) ? v[2] : v[1] };
  const trEnt = async (tl, id) => id === null ? null : (await trGet(tl, "l" + (id >> 9)))[id] || null;
  const SEPV = new Set("ab an auf aus bei dabei dar davon dazu durch ein empor entgegen entlang fest fort frei her heran herauf heraus herein herum herunter hervor heim hin hinauf hinaus hinein hinzu hoch kennen los mit nach nieder statt teil vor voran voraus vorbei vorüber weg weiter wieder zu zurecht zurück zusammen".split(" "));
  const TOK = /[A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+(?:['’-][A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+)*|[.,;:!?…–—]/g;
  const isP = t => /^[.,;:!?…–—]$/.test(t || "");
  const firstM = s => String(s || "").replace(/\([^)]*\)/g, "").split(/[,;]/)[0].trim();
  const VERB = /^[a-zäöüß]+(en|ern|eln)$/;
  async function trLook(w, tl, sent) {
    const k = w.toLowerCase().replace(/’/g, "'"), T = sent ? sent.match(TOK) || [] : [], at = T.indexOf(w);
    const start = at <= 0 || /^[.!?…:–—]$/.test(T[at - 1]), prev = (T[at - 1] || "").toLowerCase(), next = (T[at + 1] || "").toLowerCase();
    const up = /^[A-ZÄÖÜ]/.test(w), noun = tl === "en" ? up && !start : up && (!start || !/^(sie|du|ihr|wir|ich|er|es|man)$/.test(next));     // 15.12: в английском большая буква в начале предложения — не существительное («It» ≠ IT)
    const R = (e, x) => e ? Object.assign({ lem: e[0], tr: { ru: e[1] || "", uk: e[2] || "" }, z: e[3] || 0 }, x || {}) : null;
    if (tl === "de" && at >= 0) {
      if (w === "Sie" && !start) return { lem: "Sie", tr: { ru: "Вы (вежливо)", uk: "Ви (ввічливо)" } };
      if (/^Ihr(e[nmrs]?)?$/.test(w) && !start) return { lem: "Ihr", tr: { ru: "Ваш", uk: "Ваш" } };
      if (w === "Ihnen" && !start) return { lem: "Ihnen", tr: { ru: "Вам", uk: "Вам" } };
      if (/^(gibt|gab|gäbe|geben)$/.test(k) && (prev === "es" || next === "es")) return { lem: "es gibt", tr: { ru: "есть, имеется", uk: "є, існує" } };
    }
    let id = await trId(tl, k, noun, sent);
    const start2 = at <= 0 || /^[.!?…]$/.test(T[at - 1]);          // 15.12: после «:» и «–» идут списки и заголовки — большая буква там значит существительное
    if (id !== null && noun && start) { const e0 = await trEnt(tl, id);
      if (e0 && e0[0].toLowerCase() !== k && start2) { const o = await trId(tl, k, false, sent), eo = o !== null ? await trEnt(tl, o) : null; if (o !== null && eo && /^[a-zäöüß]/.test(eo[0]) && !/^[a-zäöüß]+st$/.test(next) && !/^(ist|sind|war|waren|hat|haben|wird|werden|kann|können|muss|müssen)$/.test(next)) id = o }     // «Tage arbeitest du?» — Tag
      else if (tl === "de" && (start2 || isP(T[at + 1]))) {      // «Erna: Gut!» — тоже не существительное                     // 15.12: в начале предложения большая буква ничего не говорит: «Gut!», «Bitte nimm…», «Es tut…» — не существительные
        const o = await trId(tl, k, false, sent);
        if (o !== null && o !== id && !/^(ist|sind|war|waren|hat|hatte|haben|wird|wurde|kann|muss|soll|darf|macht|kostet|beginnt|dauert|gibt|fängt|steht|liegt|bringt|braucht)$/.test(next)) {
          const e1 = await trEnt(tl, o), verb = e1 && /^[a-zäöüß]+(en|ern|eln)$/.test(e1[0]);       // «Kleid,» — не kleiden, «Tage arbeitest» — не tagen
          if (e1 && !verb && /^[a-zäöüß]/.test(e1[0]) && (isP(T[at + 1]) || !T[at + 1] || /^[a-zäöüß]+$/.test(T[at + 1] || "") && !/^(der|die|das|des|dem|den)$/.test(next))) id = o } } }
    if (id === null && tl === "en") {
      const c = k.replace(/'(s|d|ll|re|ve|m)$/, ""); if (c !== k) id = await trId(tl, c);
      for (const [re, to] of [[/ies$/, "y"], [/ied$/, "y"], [/(.)\1(ed|ing)$/, "$1"], [/(ed|ing)$/, "e"], [/(ed|ing|es|s)$/, ""]]) { if (id !== null) break; if (re.test(k)) id = await trId(tl, k.replace(re, to)) }
    }
    if (id === null && tl === "de") {
      for (const v of [k.replace(/ss/g, "ß"), k.replace(/ß/g, "ss")]) if (id === null && v !== k) id = await trId(tl, v, noun);
      for (const e of ["en", "em", "er", "es", "e"]) if (id === null && k.length > e.length + 3 && k.endsWith(e)) id = await trId(tl, k.slice(0, -e.length), noun);
    }
    if (id === null && tl === "de" && !up) {                       // глагол с приставкой, которой нет в словаре: weiterlernen ≈ дальше + учить
      for (const p of [...SEPV].sort((a, b) => b.length - a.length)) { if (!k.startsWith(p) || k.length - p.length < 4) continue;
        const v = await trEnt(tl, await trId(tl, k.slice(p.length))); if (!v || !VERB.test(v[0])) continue;
        const pe = await trEnt(tl, await trId(tl, p));
        return { lem: `${p} + ${v[0]}`, part: 1, tr: { ru: `≈ ${pe ? firstM(pe[1]) + " + " : ""}${firstM(v[1])}`, uk: v[2] ? `≈ ${pe && pe[2] ? firstM(pe[2]) + " + " : ""}${firstM(v[2])}` : "" } } }
    }
    if (id === null && tl === "de" && k.length > 6) {            // сложное слово: самая длинная знакомая последняя часть + первая часть
      const I = []; for (let i = 3; i <= k.length - 3; i++) I.push(i);
      const H = await Promise.all(I.map(i => trId(tl, k.slice(i), true)));
      let head = null, best = null;
      for (let n = 0; n < I.length; n++) { if (H[n] === null) continue;
        const i = I[n], m = k.slice(0, i); if (head === null) head = H[n];
        let mid = null; for (const v of [m, m.replace(/(s|es|n|en|e|er)$/, ""), m + "e", m + "en"]) if (mid === null && v.length >= 3) mid = await trId(tl, v, true);
        if (mid === null) continue;
        const a = await trEnt(tl, mid), b = await trEnt(tl, H[n]); if (!a || !b) continue;
        const sc = Math.min(a[3] || 0, b[3] || 0) + (b[0].length > 3 ? 2 : 0); if (!best || sc > best.sc) best = { sc, a, b } }
      if (best) { const { a, b } = best; return { lem: `${a[0]} + ${b[0]}`, part: 1, tr: { ru: `≈ ${firstM(a[1])} + ${firstM(b[1])}`, uk: a[2] && b[2] ? `≈ ${firstM(a[2])} + ${firstM(b[2])}` : "" } } }
      if (head !== null) { const b = await trEnt(tl, head); if (b) return { lem: "", part: 1, tr: { ru: b[1] ? "≈ " + b[1] : "", uk: b[2] ? "≈ " + b[2] : "" } } }
    }
    if (id === null) return up && !start ? { lem: "", name: 1, tr: { ru: "", uk: "" } } : null;
    const e = await trEnt(tl, id); if (!e) return null;
    if (up && !start && /^[a-zäöüß]/.test(e[0]) && (e[3] || 0) < 50 && !/^(Sie|Ihr|Ihnen|Ihre[mnrs]?)$/.test(w)) return { lem: "", name: 1, tr: { ru: "", uk: "" } };   // 15.12: «Tim», «Jonas» — имя, не «чувства» и не «ион»
    if (tl === "en" && up && start && /^[a-z]/.test(e[0]) && ((e[3] || 0) < 42 || T[at + 1] === ":")) return { lem: "", name: 1, tr: { ru: "", uk: "" } };     // «Tom:», «Ben is tall» — имя
    if (/^[A-ZÄÖÜ]{2,}$/.test(w) && /^[a-zäöüß]/.test(e[0])) return { lem: "", name: 1, tr: { ru: "", uk: "" } };     // «II», «BE» — сокращение
    if (tl === "en" && at >= 0) {                                 // фразовый глагол: gave up, look it up
      for (let j = at + 1; j <= at + 3 && j < T.length && !isP(T[j]); j++) { const p = T[j].toLowerCase();
        if (!/^(up|out|off|on|in|down|back|away|over|around|through|after|into|along|about|forward|apart)$/.test(p)) continue;
        const x = await trEnt(tl, await trId(tl, `${e[0].split(" / ").pop()} ${p}`)); if (x) return R(x, { sep: `${w} … ${T[j]}` }); break }
    }
    if (tl === "de" && at >= 0) {                                 // отделяемая приставка в конце части предложения
      let j = at + 1; while (j < T.length && !isP(T[j])) j++;
      const last = (T[j - 1] || "").toLowerCase();
      if (j - 1 > at && SEPV.has(last) && VERB.test(e[0])) { const c = last + e[0], x = await trEnt(tl, await trId(tl, c));
        if (x && x[0].toLowerCase() === c) return R(x, { sep: `${w} … ${T[j - 1]}` }) }
      if (SEPV.has(k) && (at === T.length - 1 || isP(T[at + 1]))) {  // нажали саму приставку: ищем глагол раньше в этой части
        let s = Math.max(0, at - 1); while (s > 0 && !isP(T[s - 1])) s--;
        for (let q = s; q < at; q++) { const t = T[q]; if (!t || isP(t) || (/^[A-ZÄÖÜ]/.test(t) && q !== s)) continue;
          const v = await trEnt(tl, await trId(tl, t.toLowerCase())); if (!v || !VERB.test(v[0])) continue;
          const c = k + v[0], x = await trEnt(tl, await trId(tl, c)); if (x && x[0].toLowerCase() === c) return R(x, { sep: `${t} … ${w}` }) }
      }
    }
    if (tl === "de" && start) {                                   // 15.12: в начале предложения (или без предложения) Leben / leben, Essen / essen не различить — перевод обоих: «жизнь · жить»
      const v = (await trGet(tl, "f" + (trH(k) % TRB).toString(16).padStart(3, "0")))[k];
      if (Array.isArray(v) && v.length === 2 && v[0] >= 0 && v[1] >= 0 && v.includes(id)) {
        const o = await trEnt(tl, v[0] === id ? v[1] : v[0]), one = s => String(s || "").split(";")[0].trim();
        if (o && o[0].toLowerCase() === e[0].toLowerCase() && o[0] !== e[0] && VERB.test(e[0] === e[0].toLowerCase() ? e[0] : o[0]) && one(o[1]) && one(o[1]) !== one(e[1]))
          return R(e, { tr: { ru: `${one(e[1])} · ${one(o[1])}`, uk: e[2] && o[2] ? `${one(e[2])} · ${one(o[2])}` : e[2] || "" } }) }
    }
    return R(e);
  }
  /*}TR*/
  /* озвучка слова: запись словаря (words/audio/<язык>/lex, хеш как voH в voice.js), иначе — голос браузера */
  function voH(str) { let h1 = 0xdeadbeef, h2 = 0x41c6ce57; for (let i = 0; i < str.length; i++) { const c = str.charCodeAt(i); h1 = Math.imul(h1 ^ c, 2654435761); h2 = Math.imul(h2 ^ c, 1597334677) }
    h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909); h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909);
    return (4294967296 * (2097151 & h2) + (h1 >>> 0)).toString(36) }
  function speakW(w, l) { try { speechSynthesis.cancel(); const vs = speechSynthesis.getVoices().filter(v => v.lang.toLowerCase().startsWith(l));
      const sc = v => (/natural|neural|online/i.test(v.name) ? 50 : 0) + (/premium|enhanced/i.test(v.name) ? 40 : 0) + (/google/i.test(v.name) ? 30 : 0) - (/espeak|compact|fred|albert/i.test(v.name) ? 60 : 0);
      const u = new SpeechSynthesisUtterance(w); u.lang = l === "en" ? "en-US" : "de-DE"; const v = vs.sort((a, b) => sc(b) - sc(a))[0]; if (v) u.voice = v; u.rate = .9; speechSynthesis.speak(u) } catch (e) { } }
  /* 23.12: общий проигрыватель say.js (запись с артиклем, запись словаря, лучший голос) — грузим в спокойный момент; пока его нет, работает прежний путь ниже */
  addEventListener("load", () => setTimeout(() => { if (window.SiteSay) return; const s = document.createElement("script"); s.src = BASE + "say.js?v=9"; s.async = true; document.head.appendChild(s) }, 2500));
  function playW(w, l) { if (window.SiteSay) return window.SiteSay.say(w, { tl: l }); const k = w.toLowerCase().replace(/\s+/g, " ").trim(), a = new Audio(`${BASE}words/audio/${l}/lex/${voH(k)}.mp3`);
    let ok = false; a.onplaying = () => ok = true; a.onerror = () => { if (!ok) speakW(w, l) }; a.play().catch(() => { if (!ok) speakW(w, l) }) }
  const TRV = 5;        // версия словаря перевода: слова с меткой старше проверяются заново (25.12: исправлено 1000 частых слов и слов с ß)
  /* 22.12: слова Корзинки, у которых нет перевода на языке ученика, — ищем заново (раньше пустой перевод оставался навсегда). own — перевод вписал сам ученик */
  async function bkRepair() {
    const L = jget("sd_saved"), fresh = L.filter(o => o && o.w && !o.own && !o.me && !o.k && o.tv !== TRV), need = fresh.filter(o => !(o.tr && o.tr.uk && o.tr.ru)); if (!fresh.length) return 0;
    /* 22.12: неверные украинские переводы словаря исправлены по курсу (Kaution «стан» → «застава») — правим их и в сохранённых словах */
    let OLD = null; if (fresh.some(o => o.tl === "de" && o.tr && o.tr.uk)) { const r0 = await fetch(BASE + TRD + "de/old.json?v=3").catch(() => null); if (!r0) return 0; OLD = r0.ok ? await r0.json().catch(() => null) : null }
    const wrong = OLD ? await Promise.all(fresh.filter(o => o.tl === "de" && o.tr && o.tr.uk && [o.lem, o.w].some(k => k && OLD[k] && OLD[k][0] === o.tr.uk)).map(async o => [o, await trLook(o.lem || o.w, "de", "").catch(() => null)])) : [];
    let n = 0; const got = await Promise.all(need.slice(0, 300).map(async o => { const f0 = trFail, r = await trLook(o.w, o.tl, o.ex).catch(() => null); return [o, r, trFail !== f0] }));
    const now = jget("sd_saved");
    got.forEach(([o, r, bad]) => { const x = now.find(y => same(y, o)); if (!x || x.own || bad) return; x.tv = TRV; n++;
      if (r && r.tr) { x.tr = { ru: (x.tr && x.tr.ru) || r.tr.ru || "", uk: (x.tr && x.tr.uk) || r.tr.uk || "" }; if (!x.lem && r.lem) x.lem = r.lem } });
    wrong.forEach(([o, r]) => { const x = now.find(y => same(y, o)); if (x && !x.own && r && r.tr && r.tr.uk) { x.tr = { ru: r.tr.ru || x.tr.ru, uk: r.tr.uk }; n++ } });
    now.forEach(x => { if (x && !x.own && x.tr && x.tr.uk && x.tr.ru && fresh.some(o => same(o, x))) x.tv = TRV });
    jset("sd_saved", now); if (n && accGet()) accPut("basket", now);
    return n;
  }
  window.siteBkRepair = bkRepair;
  async function bkTr(it) {          // дописать перевод слову в корзинке (по ключу слова — корзинку могли поменять, пока ждали)
    if (it.tr && it.v === TRV) return it; const f0 = trFail, r = await trLook(it.w, it.tl, it.ex).catch(() => null);
    if (trFail !== f0 && !(r && r.tr && r.tr[lang()])) return it;           // 22.12: словарь не загрузился — в другой раз
    const l = jget("sd_basket"), o = l.find(x => same(x, it));
    const v = it.own ? { v: TRV } : r ? { tr: r.tr, lem: r.lem || "", v: TRV } : { tr: { ru: "", uk: "" }, v: TRV };
    Object.assign(it, v); if (o) { Object.assign(o, v); jset("sd_basket", l); bkDraw() }
    return it;
  }
  const bkRow = o => { const tr = o.tr ? o.tr[lang()] || "" : "", lem = o.lem && o.lem.toLowerCase() !== o.w.toLowerCase() ? o.lem : "";
    return { w: lem ? `${o.w} (${lem})` : o.w, tr, ex: o.ex, tl: o.tl } };

  /* ---- 🖍 пометки мелком: рисуем поверх страницы, сам текст не трогаем ----
     17.12 (просьба преподавателя): мелок мягче; каждое слово на странице — своим цветом; пометки только на своей странице —
     при переходе на другую страницу (другой адрес, раздел тренажёра) стираются сами. Пометки страницы — sessionStorage sd_pm {pg, l:[{k, tl, c}]};
     общий список sd_marks (для напоминалок по бокам) остаётся как был. */
  const mkGet = () => jget("sd_marks"), mkSet = a => { jset("sd_marks", a.slice(-MMAX)); mkDirty() };
  const MKC = ["#F2777A", "#F2B84B", "#5CC796", "#64A8EE", "#AE8CF0", "#EE86BE", "#7FC8C8"];     // мягкие мелки: коралл, янтарь, мята, небо, сирень, роза, бирюза
  const pmGet = () => { try { const o = JSON.parse(sessionStorage.getItem("sd_pm") || "null"); return o && o.pg === curPage && Array.isArray(o.l) ? o.l : [] } catch (e) { return [] } };
  const pmSet = l => { try { sessionStorage.setItem("sd_pm", JSON.stringify({ pg: curPage, l })) } catch (e) { } mkDirty() };
  function pmAdd(k, tl) { const l = pmGet(); if (l.some(m => m.k === k && m.tl === tl)) return;
    const used = new Set(l.map(m => m.c)); let c = 0; while (used.has(c) && c < MKC.length) c++; if (c >= MKC.length) c = l.length % MKC.length;
    l.push({ k, tl, c }); pmSet(l) }
  const pmDel = (k, tl) => pmSet(pmGet().filter(m => !(m.k === k && m.tl === tl)));
  const mkLayer = document.createElement("div"); mkLayer.className = "smk-layer"; mkLayer.setAttribute("aria-hidden", "true");
  const SKIPT = "script,style,noscript,textarea,input,select,option,svg,canvas,.sitebar,.sguide,.sbk,.sbk-fly,.snp,.smk-layer,.srm,.stt,.sask,.sacc,#sd-print,.smn-layer,.smn-plus,.smn-toast,.smn-knocks";
  let mkT = null, mkSig = "";
  const mkDirty = () => { clearTimeout(mkT); mkT = setTimeout(mkDraw, 120) };
  /* 18.12 (скриншоты преподавателя: янтарное и голубое пятно мелка в круге без слова под ним): мелок только на тексте, который видно —
     не на спрятанных карточках круга (прозрачность, visibility, другой слайд) и не там, где слово закрыто другим слоем; пока на странице есть пометки,
     слой перерисовывается и после анимаций круга (раньше — только при изменении страницы, и пятно оставалось там, где слово было в середине анимации). */
  function mkSeen(el, vis) {
    if (!el) return false; if (vis.has(el)) return vis.get(el); let ok = true;
    for (let x = el, i = 0; x && x !== document.body && i < 14; x = x.parentElement, i++) { const cs = getComputedStyle(x);
      if (cs.visibility === "hidden" || cs.display === "none" || +cs.opacity < .25 || x.hidden) { ok = false; break } }
    vis.set(el, ok); return ok;
  }
  function mkTop(el, r) {           // слово на экране — сверху ли оно (не закрыто ли другим слоем)
    const x = r.left + r.width / 2, y = r.top + r.height / 2; if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) return true;
    const h = document.elementFromPoint(x, y); return !!h && (h === el || el.contains(h) || h.contains(el));
  }
  function mkDraw() {
    const vis = new Map(), out = [], seenN = {};
    const marks = pmGet(), set = new Map(); marks.forEach(m => { if (!set.has(m.k)) set.set(m.k, m) });
    const old = mkLayer.children.length; let html = "", n = 0;
    if (set.size && document.body) {
      const re = new RegExp(`(^|[^A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ'’-])(${[...set.keys()].sort((a, b) => b.length - a.length).map(k => k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})(?![A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ])`, "gi");
      const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode: t => !/[A-Za-z]/.test(t.data) || (t.parentElement && t.parentElement.closest(SKIPT)) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
      const sx = scrollX, sy = scrollY; let t, nodes = 0;
      while ((t = tw.nextNode()) && nodes++ < 6000 && n < 400) {
        re.lastIndex = 0; let m;
        while ((m = re.exec(t.data)) && n < 400) {
          const a = m.index + m[1].length, rg = document.createRange(); rg.setStart(t, a); rg.setEnd(t, a + m[2].length);
          if (!mkSeen(t.parentElement, vis)) continue;
          for (const r of rg.getClientRects()) { if (r.width < 2 || r.height < 2 || !mkTop(t.parentElement, r)) continue;
            const rot = ((a * 7 + n * 13) % 5 - 2) * .6;
            const mk = set.get(m[2].toLowerCase()), col = MKC[(mk ? mk.c : 0) % MKC.length];
            const id = m[2].toLowerCase() + "#" + (seenN[m[2].toLowerCase()] = (seenN[m[2].toLowerCase()] || 0) + 1);
            out.push({ id, st: `background:${col};left:${(r.left + sx - 3).toFixed(0)}px;top:${(r.top + sy + r.height * .08).toFixed(0)}px;width:${(r.width + 6).toFixed(0)}px;height:${(r.height * .9).toFixed(0)}px;transform:rotate(${rot}deg)` });
            html += id + out[out.length - 1].st; n++ }
        }
      }
    }
    if (html === mkSig) return; mkSig = html;
    /* 18.12: пятна не пересоздаются — двигаются на место слова; «рисуется» (анимация smkIn) только новое */
    const have = new Map([...mkLayer.children].map(e => [e.dataset.id, e]));
    out.forEach(o => { let e = have.get(o.id); if (e) { have.delete(o.id); if (e.getAttribute("style") !== o.st) e.setAttribute("style", o.st) }
      else { e = document.createElement("i"); e.dataset.id = o.id; e.setAttribute("style", o.st); mkLayer.appendChild(e) } });
    have.forEach(e => e.remove());
  }
  function mkAdd(it, r) {
    const k = it.w.toLowerCase(), L = mkGet(), o = L.find(m => m.k === k && m.tl === it.tl);
    if (o) { o.n = (o.n || 1) + 1; o.at = Date.now(); if (r) Object.assign(o, { lem: r.lem || o.lem, tr: r.tr || o.tr }) }
    else L.push({ k, w: it.w, tl: it.tl, lem: r ? r.lem || "" : "", tr: r ? r.tr : { ru: "", uk: "" }, n: 1, at: Date.now(), seen: 0 });
    mkSet(L); pmAdd(k, it.tl); rmDraw();
  }
  function mkDel(k, tl) { pmDel(k, tl); mkSet(mkGet().filter(m => !(m.k === k && m.tl === tl))); rmDraw() }

  /* ---- перевод рядом со словом ---- */
  const tip = document.createElement("div"); tip.className = "stt"; tip.hidden = true; tip.setAttribute("role", "status");
  let tipT = null;
  function tipShow(it, r, rect) {
    const t = BK[lang()], L = lang(), tr = r && r.tr ? r.tr[L] : "", lem = r && r.lem && r.lem.toLowerCase() !== it.w.toLowerCase() ? r.lem : "";
    tip.innerHTML = `<div class="stt-w" lang="${it.tl}"><b>${escH(it.w)}</b>${lem ? ` <span>→ ${escH(lem)}</span>` : ""}<button class="stt-say" type="button" title="${t.say}" aria-label="${t.say}">🔊</button></div>
      ${r && r.sep ? `<small class="stt-n">${escH(r.sep)} · ${t.sep}</small>` : ""}${r && r.part && lem ? `<small class="stt-n">${t.part} ${escH(r.lem)}</small>` : ""}
      <div class="stt-tr">${tr ? escH(tr) : `<i>${r && r.nokey ? t.noKey : r && r.name ? t.name : t.noTr}</i>`}</div>
      <div class="stt-g" hidden></div>
      <button class="stt-x" type="button" title="${t.unmark}" aria-label="${t.unmark}">✕</button>`;
    tip.hidden = false; tip.style.visibility = "hidden";
    const W = tip.offsetWidth, H = tip.offsetHeight, x = Math.max(8, Math.min(innerWidth - W - 8, rect.left + rect.width / 2 - W / 2)),
      y = rect.top - H - 10 > 64 ? rect.top - H - 10 : rect.bottom + 10;
    tip.style.left = x + "px"; tip.style.top = y + "px"; tip.style.visibility = "";
    tip.querySelector(".stt-say").onclick = () => playW(lem && !(r && r.part) ? (r.lem === "es gibt" ? "es gibt" : lem) : it.w, it.tl);
    tip.querySelector(".stt-x").onclick = () => { mkDel(it.w.toLowerCase(), it.tl); const l = jget("sd_basket").filter(o => !same(o, it)); jset("sd_basket", l); bkDraw(); tipHide() };
    clearTimeout(tipT); tipT = setTimeout(tipHide, 7000);
    if (!(r && r.name)) moTip(it, r);
  }
  /* ---- морфология (morph.js, words/data/mo): «Dat. мн. — das Kind, die Kinder» в подсказке и таблица всех форм ---- */
  let moP = null; const moC = {};
  const moGet = () => moP || (moP = new Promise(res => { const sc = document.createElement("script"); sc.src = BASE + "morph.js?v=3";
    sc.onload = async () => { try { window.sdMorph.model.de = await (await fetch(BASE + "words/data/mo/de/model.json")).json() } catch (e) { } res(window.sdMorph || null) };
    sc.onerror = () => res(null); document.head.appendChild(sc) }));
  /* ---- пакеты словарей для переводчика (23.12, tools/pack_build.py): одно предложение требовало ≈250 мелких файлов по очереди; теперь — по одному файлу на язык.
     Пакет ждёт только переводчик (pkLoad); подсказка к одному слову берёт мелкий файл, если пакета ещё нет. Экономия трафика, очень медленная сеть, пакет не пришёл за 15 с — мелкие файлы. */
  const PKV = {"mo-de":"6dfa0e14","mo-en":"c3bc784c","mo-ru":"59a11133","mo-uk":"3d0d4d3e","ruuk":"9d6a0037","kt-de":"85949385","kt-en":"bdbf00b4"};
  const pkP = {}, pkD = {};
  const pkOff = () => { const c = navigator.connection; return !!c && (c.saveData || /2g/.test(c.effectiveType || "")) };
  const pkGet = n => pkD[n] || !PKV[n] || pkOff() ? Promise.resolve(pkD[n] || null) : pkP[n] || (pkP[n] = new Promise(res => { setTimeout(res, 15000, null);
    fetch(`${BASE}words/data/pack/${n}.json?v=${PKV[n]}`).then(r => r.ok ? r.json() : null).catch(() => null).then(o => { if (o) pkD[n] = o; res(o) }) }));
  const pkAt = (n, b) => { const o = pkD[n]; return o ? o[b] || o[/^[a-z][0-9a-f]{2,3}$/.test(b) ? b[0] : ""] || null : undefined };
  const pkLoad = async (n, b, one) => { await pkGet(n); const o = pkAt(n, b); return o === undefined ? one() : o };
  const moLoad = (tl, b) => { const o = pkAt("mo-" + tl, b); return o !== undefined ? Promise.resolve(o) : moC[tl + b] || (moC[tl + b] = fetch(`${BASE}words/data/mo/${tl}/${b}.json`).then(x => x.ok ? x.json() : null).catch(() => null)) };
  const moKey = (M, a, tl) => {        // коротко: главные формы слова
    const c = a.para.c, sp = v => a.sep && v && v.startsWith(a.sep) ? v.slice(a.sep.length) + " " + a.sep : v;
    if (tl === "en") return a.pos === "N" ? `${c.sg} · ${c.pl}` : a.pos === "V" ? `${c.inf} · ${c.past} · ${c.pp}` : a.pos === "A" ? `${c.pos} · ${c.cmp} · ${c.sup}` : a.l;
    if (a.pos === "N") return `${M.ART[a.g]} ${c.nomS}${c.nomP ? `, die ${c.nomP}` : ""}`;
    if (a.pos === "V") return `${c.inf} · ${sp(c["pres.indicative.ts"])} · ${sp(c["past.indicative.ts"])} · ${/s/.test(a.aux) && !/h/.test(a.aux) ? "ist" : "hat"} ${c.pt2}`;
    if (a.pos === "A") return [c.pred, c.cmp, c.sup].filter(Boolean).join(" · ");
    return a.l;
  };
  async function moTip(it, r) {
    if (!/^(de|en)$/.test(it.tl) || /\s/.test(it.w)) return;
    const M = await moGet(); if (!M || tip.hidden) return;
    const A = await M.analyze(it.tl, it.w, moLoad, r && r.lem && !r.part ? r.lem.replace(/^(der|die|das|to) /i, "") : "").catch(() => []);
    const a = A.find(x => x.cells.length); const box = tip.querySelector(".stt-g"); if (!a || !box || tip.hidden) return;
    const L = lang(), t = BK[L], cells = a.pos === "A" ? a.cells.filter(k => !/\.strong\./.test(k)).concat(a.cells.filter(k => /\.strong\./.test(k))) : a.cells;
    const lab = [...new Set(cells.slice(0, 3).map(k => M.label(it.tl, a.pos, k, L)))].filter(Boolean).join("; ");
    box.innerHTML = `${lab ? `<span>${escH(lab)}</span>` : ""}<b lang="${it.tl}">${escH(moKey(M, a, it.tl))}</b><button type="button" class="stt-f">${t.forms}</button>`;
    box.hidden = false; box.querySelector(".stt-f").onclick = () => { tipHide(); moOpen(M, a, it) };
    clearTimeout(tipT); tipT = setTimeout(tipHide, 9000);
  }
  function moTable(M, a, tl, w) {
    const c = a.para.c, L = lang(), f = w.toLowerCase(), hit = v => v && v.toLowerCase() === f ? ' class="on"' : "";
    const sp = v => a.sep && v && v.startsWith(a.sep) ? v.slice(a.sep.length) + " " + a.sep : v;
    const td = v => `<td${hit(v) || (a.sep && v && (v.toLowerCase() === a.sep + f || v.toLowerCase() === f + " " + a.sep) ? ' class="on"' : "")}>${escH(v || "—")}</td>`;
    const lb = k => escH(M.label(tl, a.pos, k, L));
    if (tl === "en") {
      const rows = a.pos === "N" ? [["sg", c.sg], ["pl", c.pl]] : a.pos === "V" ? [["inf", c.inf], ["s", c.s], ["past", c.past], ["pp", c.pp], ["ing", c.ing]] : [["pos", c.pos], ["cmp", c.cmp], ["sup", c.sup]];
      return `<table class="smo-t">${rows.map(([k, v]) => `<tr><th>${k === "pos" ? "" : lb(k === "pl" ? "pl" : k)}</th>${td(v)}</tr>`).join("")}</table>`;
    }
    if (a.pos === "N") { const AS = { m: ["der", "des", "dem", "den"], f: ["die", "der", "der", "die"], n: ["das", "des", "dem", "das"] }[a.g] || ["", "", "", ""], AP = ["die", "der", "den", "die"];
      return `<table class="smo-t"><tr><th></th><th>${lb("nomS").split(" ")[1]}</th><th>${lb("nomP").split(" ")[1]}</th></tr>${["nom", "gen", "dat", "acc"].map((k, i) => `<tr><th>${lb(k + "S").split(" ")[0]}</th><td${hit(c[k + "S"])}><small>${AS[i]}</small> ${escH(c[k + "S"])}</td><td${hit(c[k + "P"])}>${c[k + "P"] ? `<small>${AP[i]}</small> ${escH(c[k + "P"])}` : "—"}</td></tr>`).join("")}</table>`; }
    if (a.pos === "V") { const P = ["fs", "ss", "ts", "fp", "sp", "tp"], who = ["ich", "du", "er/sie/es", "wir", "ihr", "sie/Sie"];
      const col = (t, m) => P.map(p => sp(c[`${t}.${m}.${p}`]));
      const pres = col("pres", "indicative"), past = col("past", "indicative"), k2 = col("past", "subjunctive-ii"), aux = /s/.test(a.aux) && !/h/.test(a.aux) ? ["bin", "bist", "ist", "sind", "seid", "sind"] : ["habe", "hast", "hat", "haben", "habt", "haben"];
      return `<table class="smo-t smo-v"><tr><th></th><th>Präsens</th><th>Präteritum</th><th>Perfekt</th><th>Konj. II</th></tr>${P.map((p, i) => `<tr><th>${who[i]}</th>${td(pres[i])}${td(past[i])}<td>${aux[i]} ${escH(c.pt2)}</td>${td(k2[i])}</tr>`).join("")}</table>
        <p class="smo-n">${lb("imp.s")}: <b${hit(c["imp.s"])}>${escH(c["imp.s"])}!</b> · ${lb("imp.p")}: <b>${escH(c["imp.p"])}!</b> · Partizip I: <b>${escH(c.pt1)}</b> · Partizip II: <b${hit(c.pt2)}>${escH(c.pt2)}</b> · <b>${escH(c.zu)}</b></p>`; }
    if (a.pos === "A") { const G = ["m", "f", "n", "pl"], AR = { weak: ["der", "die", "das", "die"], mixed: ["ein", "eine", "ein", "keine"], strong: ["", "", "", ""] };
      const d = ["pos", "com", "sup"].find(d => a.cells.some(k => k.startsWith(d + "."))) || "pos";
      return ["weak", "mixed", "strong"].map(dc => `<table class="smo-t smo-a"><caption>${lb(dc)}</caption><tr><th></th>${G.map(g => `<th>${escH((L === "ru" ? { m: "муж.", f: "жен.", n: "ср.", pl: "мн." } : { m: "чол.", f: "жін.", n: "сер.", pl: "мн." })[g])}</th>`).join("")}</tr>${["nom", "gen", "dat", "acc"].map(k => `<tr><th>${escH(M.label("de", "N", k + "S", L).split(" ")[0])}</th>${G.map((g, i) => td(c[`${d}.${dc}.${k}.${g}`])).join("")}</tr>`).join("")}</table>`).join(""); }
    return "";
  }
  let moBox = null;
  function moOpen(M, a, it) {
    const t = BK[lang()];
    if (!moBox) { moBox = document.createElement("div"); moBox.className = "smo"; moBox.setAttribute("data-nobk", ""); document.body.appendChild(moBox);
      moBox.addEventListener("click", e => { if (e.target === moBox || e.target.closest(".smo-x")) moBox.hidden = true });
      addEventListener("keydown", e => { if (e.key === "Escape" && moBox && !moBox.hidden) moBox.hidden = true }) }
    moBox.innerHTML = `<div class="smo-in" role="dialog" aria-label="${t.formsT}"><button class="smo-x" type="button" aria-label="${t.close}">✕</button>
      <p class="smo-h" lang="${it.tl}"><b>${escH(moKey(M, a, it.tl))}</b></p>${moTable(M, a, it.tl, it.w)}${a.para.guess ? `<p class="smo-n dim">${t.guess}</p>` : ""}</div>`;
    moBox.hidden = false;
  }
  const tipHide = () => { tip.hidden = true; clearTimeout(tipT) };

  /* ---- напоминалки по бокам ---- */
  const rmL = document.createElement("aside"), rmR = document.createElement("aside");
  rmL.className = "srm srm-l"; rmR.className = "srm srm-r";
  let rmTimer = null, rmSig = "", rmOrd = [], rmOn = new Set(), rmHtml = ["", ""];
  function rmSpace() {        // свободное место слева и справа от текста страницы
    let lo = innerWidth, hi = 0, n = 0;
    const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode: t => t.data.trim().length < 2 || (t.parentElement && t.parentElement.closest(SKIPT + ",.sx-snow")) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
    let t; while ((t = tw.nextNode()) && n < 1500) {
      const el = t.parentElement; if (!el || el.closest("[hidden]")) continue; const cs = getComputedStyle(el); if (cs.position === "fixed" || cs.visibility === "hidden") continue;
      const rg = document.createRange(); rg.selectNodeContents(t); const r = rg.getBoundingClientRect(); n++;
      if (!r.width || r.bottom < 0 || r.top > innerHeight) continue;
      lo = Math.min(lo, r.left); hi = Math.max(hi, r.right) }
    const vis = [...document.querySelectorAll("img,video,canvas.scene,.card,main>section")].slice(0, 200);
    for (const e of vis) { const r = e.getBoundingClientRect(); if (r.width && r.bottom > 0 && r.top < innerHeight && r.width < innerWidth * .95) { lo = Math.min(lo, r.left); hi = Math.max(hi, r.right) } }
    return { l: lo - 24, r: innerWidth - hi - 24 };
  }
  function rmDraw() {
    clearTimeout(rmTimer); rmTimer = setTimeout(() => {
      const t = BK[lang()], L = lang(), marks = mkGet().filter(m => m.tr && m.tr[L]);
      const sig = curPage + "|" + L + "|" + marks.map(m => m.k + m.tl).join(",");
      if (sig !== rmSig) {                 // слова или страница поменялись: заново решаем, какие слова показать (сначала те, что есть на странице)
        const first = !rmSig || rmSig.split("|")[0] !== curPage; rmSig = sig;
        const txt = (document.body.innerText || "").toLowerCase(); rmOn = new Set();
        marks.forEach(m => { if (new RegExp(`(^|[^a-zäöüß])${m.k.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}([^a-zäöüß]|$)`).test(txt)) rmOn.add(m.k) });
        rmOrd = marks.slice().sort((a, b) => (rmOn.has(b.k) - rmOn.has(a.k)) || ((a.seen || 0) - (b.seen || 0)) || (b.at - a.at));
        if (first) { const top = new Set(rmOrd.slice(0, 14).map(m => m.k)), all = mkGet(); all.forEach(m => { if (top.has(m.k)) m.seen = Date.now() }); jset("sd_marks", all) }
      }
      const sp = rmOrd.length ? rmSpace() : { l: 0, r: 0 }, wl = Math.min(220, sp.l), wr = Math.min(220, sp.r);
      const fit = Math.max(0, Math.floor((innerHeight - 230) / 66)), nl = wl >= 130 ? fit : 0, nr = wr >= 130 ? fit : 0;
      const card = m => `<div class="srm-c${rmOn.has(m.k) ? " on" : ""}" lang="${m.tl}"><b>${escH(m.lem && !/[+/]/.test(m.lem) ? m.lem : m.w)}</b><span>${escH(firstM2(m.tr[L]))}</span><button type="button" data-k="${escH(m.k)}" data-tl="${m.tl}" title="${t.know}" aria-label="${t.know}">✓</button></div>`;
      const A = rmOrd.slice(0, nl), B = rmOrd.slice(nl, nl + nr);
      const hl = A.length ? `<p>${t.rem}</p>` + A.map(card).join("") : "", hr = B.length ? (A.length ? "" : `<p>${t.rem}</p>`) + B.map(card).join("") : "";
      rmL.style.width = Math.max(130, wl) + "px"; rmR.style.width = Math.max(130, wr) + "px";
      if (hl !== rmHtml[0]) { rmL.innerHTML = hl; rmHtml[0] = hl } if (hr !== rmHtml[1]) { rmR.innerHTML = hr; rmHtml[1] = hr }
      rmL.hidden = !A.length; rmR.hidden = !B.length;
      [rmL, rmR].forEach(x => x.querySelectorAll("[data-k]").forEach(y => y.onclick = () => mkDel(y.dataset.k, y.dataset.tl)));
    }, 250);
  }
  const firstM2 = s => { const a = String(s || "").split(";")[0]; return a.length > 42 ? a.slice(0, 40) + "…" : a };

  /* ---- добавить слово ---- */
  async function bkAdd(h) {
    const t = BK[lang()], ex = sentenceOf(h.node, h.w), it = { w: h.w, tl: nodeTL(h.node) || pageTL(h.w), ex, at: Date.now(), pg: curPage, pid: PGID, ask: 1 };
    let full = "";
    try { const el = h.node.parentElement && h.node.parentElement.closest("p,li,td,div,section,article") ; full = el ? (el.innerText || "").replace(/\s+/g, " ") : "" } catch (e) { }
    const ctx = (full.split(/(?<=[.!?…])\s+/).find(s => s.includes(h.w)) || ex || "").slice(0, 400);
    /* 15.12 (просьба преподавателя): слово из упражнения урока — перевод только из ключей урока (lkOwnTr); слова нет в ключах — без перевода
       (в Корзинке его потом переведёт словарь сайта — это уже не подсказка к упражнению) */
    const inLes = where().key === "lpart" && h.node.parentElement && h.node.parentElement.closest(".ex,.page");
    /* 15.12 (вечер, просьба преподавателя): слова нет в ключах урока — сразу перевод из общего словаря сайта (plant в уроке en9_U9 был без перевода) */
    const r = (inLes ? await lkOwnTr(h.w, it.tl, ctx).catch(() => null) : null) || await trLook(h.w, it.tl, ctx).catch(() => null);
    tipShow(it, r, h.rg.getBoundingClientRect());
    mkAdd(it, r && !r.nokey ? r : null);
    const list = jget("sd_basket"), was = list.findIndex(o => same(o, it));
    if (was >= 0) { list[was].ask = 1; list[was].pg = curPage; list[was].pid = PGID;
      if (r && r.tr && (r.tr.ru || r.tr.uk) && !(list[was].tr && (list[was].tr.ru || list[was].tr.uk))) Object.assign(list[was], { tr: r.tr, lem: r.lem || "", v: TRV });     // 15.12: слово уже было в корзинке без перевода — дописываем сразу
      jset("sd_basket", list); bkDraw(); const c = bk.querySelector(`.sbk-chip[data-i="${was}"]`); if (c) { c.classList.remove("blink"); c.offsetWidth; c.classList.add("blink") } return }
    if (list.length >= BMAX) { bkSay(t.full); return }
    Object.assign(it, r && !r.nokey ? { tr: r.tr, lem: r.lem || "", v: TRV } : { tr: { ru: "", uk: "" }, v: (r && r.nokey) || trFail ? 1 : TRV });
    list.push(it); jset("sd_basket", list); bkDraw();
    fly(it.w, h.rect);
  }
  function fly(w, r) {          // слово «перелетает» в корзинку
    const to = bk.querySelector(".sbk-chip:last-of-type") || bk;
    const f = document.createElement("span"); f.className = "sbk-fly"; f.textContent = w; document.body.appendChild(f);
    const tr = to.getBoundingClientRect(), dx = tr.left - r.left, dy = tr.top - r.top;
    f.style.left = r.left + "px"; f.style.top = r.top + "px";
    if (f.animate && !matchMedia("(prefers-reduced-motion: reduce)").matches)
      f.animate([{ transform: "translate(0,0) scale(1.15)", opacity: 1 }, { transform: `translate(${dx}px,${dy}px) scale(.8)`, opacity: .2 }], { duration: 520, easing: "cubic-bezier(.4,.1,.3,1)" }).onfinish = () => f.remove();
    else f.remove();
  }
  const bkFold = v => { try { v ? sessionStorage.setItem("sd_bk_fold", "1") : sessionStorage.removeItem("sd_bk_fold") } catch (e) { } };
  const bkFolded = () => { try { return !!sessionStorage.getItem("sd_bk_fold") } catch (e) { return false } };
  function bkSay(m, link) { bkMsg = { m, link }; clearTimeout(bkMsgT); bkMsgT = setTimeout(() => { bkMsg = null; bkDraw() }, link ? 9000 : 3500); bkDraw() }
  function bkDraw() {
    const t = BK[lang()], list = jget("sd_basket"), mixed = new Set(list.map(o => o.tl)).size > 1;
    if (!list.length && !bkMsg) { bk.hidden = true; pad.style.height = "0"; return }
    bk.hidden = false; bk.setAttribute("aria-label", t.title);
    const fold = bkFolded() && list.length;
    bk.classList.toggle("fold", !!fold);
    bk.innerHTML = fold
      ? `<button class="sbk-pill" type="button" title="${t.open}">🧺 <b>${list.length}</b></button>`
      : `<div class="sbk-top"><b>🧺 ${t.title}</b>${list.length ? `<small>${list.length}</small>` : ""}<span class="sbk-sp"></span>${list.length ? `<button class="sbk-fold" type="button" title="${t.fold}" aria-label="${t.fold}">▾</button>` : ""}</div>` +
        (list.length ? `<div class="sbk-chips">${list.map((o, i) => `<span class="sbk-chip" data-i="${i}" lang="${o.tl}"${o.tr && o.tr[lang()] ? ` title="${escH(o.tr[lang()])}"` : ""}>${escH(o.w)}${o.tr && o.tr[lang()] ? `<small>${escH(firstM(o.tr[lang()]))}</small>` : ""}${mixed ? `<i>${o.tl.toUpperCase()}</i>` : ""}<button type="button" data-x="${i}" title="${t.del}" aria-label="${t.del}: ${escH(o.w)}">✕</button></span>`).join("")}</div>
        <div class="sbk-act"><button class="sbk-keep" type="button">${svg("basket")}${t.keep}</button><button class="sbk-send" type="button">${t.send}</button><span class="sbk-tools"><button class="sbk-ico" data-a="copy" type="button" title="${EXT[lang()].copy}" aria-label="${EXT[lang()].copy}">${CPY}</button><button class="sbk-ico" data-a="pdf" type="button" title="${EXT[lang()].pdf}" aria-label="${EXT[lang()].pdf}">${DL}PDF</button><button class="sbk-ico" data-a="prn" type="button" title="${EXT[lang()].prn}" aria-label="${EXT[lang()].prn}">${PRN}</button><button class="sbk-clr" type="button">${t.clear}</button></span></div>` : "") +
        (bkMsg ? `<div class="sbk-msg">${escH(bkMsg.m)}${bkMsg.link ? ` <a href="${bkMsg.link === "basket" ? BASE + "basket.html" : BASE + "words/#/own/pick"}">${bkMsg.link === "basket" ? t.openB : t.go}</a>` : ""}</div>` : "");
    const q = s => bk.querySelector(s);
    if (q(".sbk-pill")) q(".sbk-pill").onclick = () => { bkFold(false); bkDraw() };
    if (q(".sbk-fold")) q(".sbk-fold").onclick = () => { bkFold(true); bkDraw() };
    bk.querySelectorAll("[data-x]").forEach(b => b.onclick = () => { const l = jget("sd_basket"); l.splice(+b.dataset.x, 1); jset("sd_basket", l); bkDraw() });
    if (q(".sbk-clr")) q(".sbk-clr").onclick = () => { jset("sd_basket", []); bkMsg = null; bkDraw() };
    if (q(".sbk-send")) q(".sbk-send").onclick = bkSend;
    if (q(".sbk-keep")) q(".sbk-keep").onclick = () => bkKeep();
    const rows = async () => { const l = jget("sd_basket"); await Promise.all(l.filter(o => !o.tr || o.v !== TRV).map(bkTr)); return jget("sd_basket").map(bkRow) };
    if (q('[data-a="copy"]')) q('[data-a="copy"]').onclick = async () => { const e = EXT[lang()]; bkSay(await copyText(wordsText(e.title, await rows())) ? e.copied : e.noCopy) };
    if (q('[data-a="pdf"]')) q('[data-a="pdf"]').onclick = async () => { const e = EXT[lang()]; bkSay(e.making);
      try { await savePdf(e.title, await rows()); bkSay(e.saved) } catch (x) { bkSay(e.noPdf) } };
    if (q('[data-a="prn"]')) q('[data-a="prn"]').onclick = async () => printWords(EXT[lang()].title, await rows());
    requestAnimationFrame(() => { pad.style.height = bk.hidden ? "0" : (bk.offsetHeight + 24) + "px" });
  }
  /* «Оставить в корзине»: слова — в Корзинку вошедшего ученика (облако); без входа — сначала вход, потом сохраняем сами.
     only — оставить только эти слова (из окна при уходе со страницы); вернёт true, если сохранили */
  async function bkKeep(only) {
    const t = BK[lang()];
    if (!accGet()) { try { sessionStorage.setItem("sd_keep", only ? JSON.stringify(only.map(o => o.w.toLowerCase() + "|" + o.tl)) : "1") } catch (e) { } accOpen("login", AT[lang()].needKeep); return false }
    try { sessionStorage.removeItem("sd_keep") } catch (e) { }
    let list = jget("sd_basket"); if (!list.length) return false;
    await Promise.all(list.filter(o => !o.tr).map(bkTr)); list = jget("sd_basket");
    const take = only ? list.filter(o => only.some(x => same(x, o))) : list;
    const sv = saved();
    take.forEach(o => { if (!sv.some(x => same(x, o))) sv.push({ w: o.w, lem: o.lem || "", tr: o.tr || { ru: "", uk: "" }, ex: o.ex || "", tl: o.tl, at: Date.now(), src: document.title.slice(0, 80) }) });
    jset("sd_saved", sv); jset("sd_basket", list.filter(o => !take.includes(o))); accPut("basket", sv);
    if (!only) bkSay(t.kept(sv.length), "basket"); else bkDraw();
    window.dispatchEvent(new CustomEvent("sd-acc-data")); return true;
  }
  async function bkSend() {
    const t = BK[lang()], list = jget("sd_basket"); if (!list.length) return;
    const box = jget("wr_inbox"); list.forEach(o => { if (!box.some(b => same(b, o))) box.push(o) }); jset("wr_inbox", box); jset("sd_basket", []);
    let msg = t.sentWait, link = true;
    try { if (typeof P !== "undefined" && P && typeof inboxImport === "function") {
      const r = await inboxImport(); if (r) { msg = t.sent(r.n + r.need); if (list.some(o => o.tl !== (P.tl || "de"))) msg += " · " + t.other }
      if (/^#\/own\/pick/.test(location.hash)) window.dispatchEvent(new HashChangeEvent("hashchange")) } } catch (e) { }
    if (msg === t.sentWait && !LS("wr_cur")) msg += ". " + t.login;
    bkSay(msg, link);
  }

  /* 17.12 (просьба преподавателя): слова из пометок и доски урока — сами, без вопросов, в Корзинку и в тренажёр (mn.js, когда пометка «сложилась» в значок).
     Вошёл — в Корзинку учётной записи (облако, страница «Корзинка»); без входа — в корзинку внизу без окна «что сделать со словами» (ask: 0).
     И всегда — во «входящие» тренажёра (wr_inbox): тренажёр заберёт их сам при следующем входе. Возвращает, сколько слов новых. */
  const bkAutoAdd = window.siteBkAuto = async (words, src, max) => {
    const W = (words || []).filter(o => o && typeof o.w === "string" && o.w.trim() && (o.tl === "de" || o.tl === "en")).slice(0, max || 12).map(o => ({ w: o.w.trim().slice(0, 80), tl: o.tl, ex: String(o.ex || "").slice(0, 300), tr: o.tr && (o.tr.ru || o.tr.uk) ? { ru: o.tr.ru || "", uk: o.tr.uk || "" } : null, lem: "", k: o.k || "" }));
    if (!W.length) return 0;
    /* 22.12: слово с артиклем — переводим само слово; выражение — предложением (siteTr), а не по первому слову; недостающий язык дописываем */
    await Promise.all(W.map(async o => { const b = o.w.replace(/^(der|die|das|sich|the|a|an|to)\s+/i, ""), L_ = lang(); if (o.tr && o.tr.ru && o.tr.uk) { if (!/\s/.test(b) && b !== o.w) o.lem = b; return }
      if (!/\s/.test(b)) { let r = await trLook(b, o.tl, o.ex || b).catch(() => null); if (r && r.part) { const X = await bkxLoad(); r = X ? await X.trOf(o.w, o.tl, "", true).catch(() => null) : null } if (r && r.tr && !r.name) { o.tr = { ru: (o.tr && o.tr.ru) || r.tr.ru || "", uk: (o.tr && o.tr.uk) || r.tr.uk || "" }; o.lem = r.lem && !/[+/]|\s/.test(r.lem) ? r.lem : "" } if (b !== o.w && !o.lem) o.lem = b }
      else if (!(o.tr && o.tr[L_])) { const X = await bkxLoad(), r = X && await X.trOf(o.w, o.tl, "", true).catch(() => null); if (r) o.tr = { ru: (o.tr && o.tr.ru) || r.tr.ru || "", uk: (o.tr && o.tr.uk) || r.tr.uk || "" } } }));
    const at = Date.now(), mk = o => Object.assign({ w: o.w, lem: o.lem || "", tr: o.tr || { ru: "", uk: "" }, ex: o.ex, tl: o.tl, at, src: String(src || document.title).slice(0, 80) }, o.k ? { k: o.k } : null);
    let n = 0;
    if (accGet()) n = bkPut(W.map(mk));
    else { const l = jget("sd_basket"); W.forEach(o => { if (l.length < BMAX && !l.some(x => same2(o, x))) { l.push(Object.assign(mk(o), { pg: curPage, pid: PGID, ask: 0, v: TRV })); n++ } }); if (n) { jset("sd_basket", l); bkFold(true); bkDraw() } }      // свёрнутой «🧺 N» — не закрывает урок
    const box = jget("wr_inbox"); let m = 0; W.forEach(o => { if (!box.some(b => same(b, o))) { box.push(mk(o)); m++ } }); if (m) jset("wr_inbox", box);
    return Math.max(n, m);
  };

  /* 22.12: изменения «Корзинки» учётной записи. Сразу — на устройстве; через 0,8 с одной пачкой — в облако: берём облачный список, повторяем на нём те же
     изменения и записываем. Так слова, добавленные в это время на другом устройстве, не пропадают. siteBkAt — когда список меняли здесь (accSync и basket.html не затирают новее) */
  let bkQ = [], bkQT = 0, bkBusy = Promise.resolve();
  function bkPush(change) {
    const l = saved(), r = change(l); jset("sd_saved", l); window.siteBkAt = Date.now(); window.dispatchEvent(new CustomEvent("sd-acc-data"));
    if (accGet()) { bkQ.push(change); clearTimeout(bkQT); bkQT = setTimeout(() => { bkBusy = bkBusy.then(bkFlush).catch(() => { }) }, 800) }
    return r;
  }
  async function bkFlush() {
    if (!bkQ.length) return; const Q = bkQ; bkQ = [];
    const d = Date.now() - (putAt.basket || 0) < 6000 ? null : await accData(["basket"]).catch(() => null), b = d && jparse(d.basket, null);      // только что записали сами — облако ещё может отдать старое
    if (Array.isArray(b)) { Q.concat(bkQ).forEach(f => f(b)); jset("sd_saved", b) }
    window.siteBkAt = Date.now(); await accPut("basket", saved()); window.dispatchEvent(new CustomEvent("sd-acc-data"));
  }
  function bkPut(items) { return bkPush(l => { let n = 0; items.forEach(o => { if (!l.some(x => same2(o, x))) { l.push(Object.assign({}, o)); n++ } }); return n }) }
  window.siteBkCore = { BASE, esc: escH, LS, lang: () => lang(), key: bkKey, trLook: (w, tl, s) => trLook(w, tl, s), morph: () => moGet(), moLoad, isT: () => mkIsT(),
    has: o => (accGet() ? saved() : jget("sd_basket")).some(x => same2(o, x)), auto: (w, s, m) => bkAutoAdd(w, s, m), say: (m, l) => bkSay(m, l),
    put: async items => { if (accGet()) return bkPut(items); const l = jget("sd_basket"); let n = 0; items.forEach(o => { if (l.length < BMAX && !l.some(x => same2(o, x))) { l.push(Object.assign({}, o, { pg: curPage, pid: PGID, ask: 0, v: TRV })); n++ } }); jset("sd_basket", l); bkDraw(); return n },
    drop: items => { const no = x => !items.some(o => same2(o, x)), f = l => { const k = l.filter(no); l.splice(0, l.length, ...k) }; if (accGet()) bkPush(f); const l = jget("sd_basket"), k = l.filter(no); if (k.length < l.length) { jset("sd_basket", k); bkDraw() }      // 28.12: 1.12 «Какие слова оставляем» — снятое слово
      const b = jget("wr_inbox"), bb = b.filter(no); if (bb.length < b.length) jset("wr_inbox", bb) },
    patch: async m => { const f = l => l.forEach(x => { const u = x.q && m.get(x.q); if (typeof u === "function") u(x); else if (u) for (const k in u) if (u[k] !== undefined) x[k] = u[k] }); if (accGet()) bkPush(f); else { const l = jget("sd_basket"); f(l); jset("sd_basket", l); bkDraw() } } };
  let bkxP = null;
  const bkxLoad = window.siteBkxLoad = () => bkxP || (bkxP = new Promise(res => { const s = document.createElement("script"); s.src = BASE + "bkx.js?v=8"; s.onload = () => res(window.siteBkx || null); s.onerror = () => { bkxP = null; res(null) }; document.head.appendChild(s) }));
  /* после видеоурока: слова урока и заметки преподавателя → Корзинка (bkx.js: sweep). Во время звонка — нет; sd_vl пишет meet.js только у ученика */
  const bkSweep = () => { if (inMeetCall() || !LS("sd_vl") || LS("sd_vl") === "{}") return; bkxLoad().then(X => X && X.sweep()).catch(() => { }) };
  addEventListener("storage", e => { if (e.key === "sd_vl" && !document.hidden) setTimeout(bkSweep, 1500) });

  /* ---- окно «что сделать со словами» при уходе со страницы ---- */
  const ask = document.createElement("div"); ask.className = "sask"; ask.hidden = true; ask.setAttribute("role", "dialog"); ask.setAttribute("aria-modal", "true");
  let askGo = null;
  /* открытые вкладки отмечаются раз в 4 с (sd_bk_alive; в фоне браузер может реже — считаем живой 90 с): слова ещё открытой вкладки другая вкладка не трогает */
  const alive = () => { try { return JSON.parse(LS("sd_bk_alive") || "{}") || {} } catch (e) { return {} } };
  const beat = gone => { const a = alive(), now = Date.now(); for (const k in a) if (now - a[k] > 120000) delete a[k]; if (gone) delete a[PGID]; else a[PGID] = now; LS("sd_bk_alive", JSON.stringify(a)) };
  const askList = mine => { const a = alive(), now = Date.now();
    return jget("sd_basket").filter(o => o.ask && (mine ? o.pid === PGID && o.pg === curPage : !(o.pid === PGID && o.pg === curPage) && (o.pid === PGID || !(a[o.pid] && now - a[o.pid] < 90000)))) };
  function askClear(words, drop) {      // решено: больше не спрашиваем; drop — убрать из корзинки (сохранили / скопировали / напечатали)
    const l = jget("sd_basket"); l.forEach(o => { if (words.some(w => same(w, o))) o.ask = 0 });
    jset("sd_basket", drop ? l.filter(o => !words.some(w => same(w, o))) : l); bkDraw();
  }
  function askOpen(words, prev, go) {
    if (!words.length) { if (go) go(); return }
    const t = BK[lang()], e = EXT[lang()], L = lang(); askGo = go || null; let did = false;
    const rows = () => words.map(bkRow);
    ask.innerHTML = `<div class="sask-box"><h3>${prev ? t.askPrev(words.length) : t.askT(words.length)}</h3>
      <ul class="sask-w">${words.map(o => `<li lang="${o.tl}"><b>${escH(o.w)}</b>${o.lem && o.lem.toLowerCase() !== o.w.toLowerCase() && !o.lem.includes("+") ? `<small>${escH(o.lem)}</small>` : ""}<span>${escH((o.tr && o.tr[L]) || "—")}</span></li>`).join("")}</ul>
      <p class="sask-q">${t.askQ}</p>
      <div class="sask-b"><button type="button" data-k="keep" class="main">${svg("basket")}${t.keepL}</button><button type="button" data-k="pdf">${DL}${t.pdfL}</button>
        <button type="button" data-k="copy">${CPY}${t.copyL}</button><button type="button" data-k="prn">${PRN}${t.prnL}</button></div>
      <p class="sask-msg" aria-live="polite"></p>
      <div class="sask-end"><button type="button" data-k="later">${t.later}</button><button type="button" data-k="done" class="go">${go ? t.goOn : t.done}</button></div></div>`;
    ask.hidden = false; document.documentElement.classList.add("sd-asking");
    const msg = m => ask.querySelector(".sask-msg").textContent = m, mark = (k, s) => { const b = ask.querySelector(`[data-k=${k}]`); b.classList.add("ok"); b.lastChild.textContent = s };
    ask.querySelector("[data-k=keep]").onclick = async () => { const ok = await bkKeep(words); if (ok) { did = true; mark("keep", t.kept2) } else askHide() };
    ask.querySelector("[data-k=pdf]").onclick = async () => { msg(e.making); try { await savePdf(e.title, rows()); did = true; mark("pdf", t.saved2); msg(e.saved) } catch (x) { msg(e.noPdf) } };
    ask.querySelector("[data-k=copy]").onclick = async () => { if (await copyText(wordsText(e.title, rows()))) { did = true; mark("copy", t.copied2); msg(e.copied) } else msg(e.noCopy) };
    ask.querySelector("[data-k=prn]").onclick = () => { askHide(true); printWords(e.title, rows()); askClear(words, true); const g = askGo; askGo = null; if (g) addEventListener("afterprint", () => g(), { once: true }) };
    ask.querySelector("[data-k=later]").onclick = () => { askClear(words, false); askHide() };
    ask.querySelector("[data-k=done]").onclick = () => { askClear(words, did); askHide() };
    ask.onclick = ev => { if (ev.target === ask) { askClear(words, false); askHide() } };
    setTimeout(() => { const b = ask.querySelector("[data-k=keep]"); if (b) b.focus() }, 30);
  }
  function askHide(keepGo) { ask.hidden = true; document.documentElement.classList.remove("sd-asking"); const g = askGo; askGo = null; if (g && !keepGo) g() }
  /* ссылка на другую страницу сайта: сначала окно со словами этой страницы */
  function askOnLink(ev) {
    if (ev.defaultPrevented || ev.button || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    const a = ev.target.closest && ev.target.closest("a[href]"); if (!a || a.target === "_blank" || a.hasAttribute("download")) return;
    let u; try { u = new URL(a.href, location.href) } catch (e) { return }
    if (u.origin !== location.origin) return;
    if (u.pathname === location.pathname && (!/\/words\//.test(u.pathname) || u.hash.split("?")[0] === location.hash.split("?")[0])) return;
    if (/\/words\//.test(u.pathname) && u.pathname === location.pathname) return;      // раздел тренажёра — спросим после перехода (hashchange)
    const words = askList(true); if (!words.length) return;
    ev.preventDefault(); askOpen(words, false, () => { leaving = true; location.href = u.href });
  }
  let leaving = false;
  /* 30.12 (просьба преподавателя): вопроса браузера «Покинуть страницу?» на сайте больше нет — ни в видеоуроке, ни без него (из-за «Отмены» ученик не переходил за преподавателем).
     Слова остаются в Корзинке; о них спросит окно «Слова с прошлой страницы» при следующем заходе, а в видеоуроке — после звонка (prevAsk). */
  function onRoute() {        // тренажёр: смена раздела = другая страница
    const k = pageKey(); if (k === curPage) return; const was = curPage; curPage = k;
    const words = jget("sd_basket").filter(o => o.ask && o.pid === PGID && o.pg === was);
    mkDirty(); rmDraw(); if (words.length) setTimeout(() => askOpen(words, true), 400);
  }

  /* двойной клик (мышь) и двойной тап (палец) */
  let lastTap = null, lastPick = 0;
  const skip = el => !el || !el.closest || el.closest("input,textarea,select,[contenteditable=''],[contenteditable=true],[data-nobk],.sitebar,.sguide,.sbk,.sbk-fly,.snp,.stt,.srm,.sask,.sacc,.toast,svg,canvas") || el.isContentEditable;
  /* 15.12 (просьба преподавателя): на уроке в Корзинку — любое слово, и в кирпичиках, плитках, вариантах, карточках:
     - двойной щелчок / тап: первый щелчок по кирпичику уже унёс его в строку — слово берём из запомненного нажатия (DOWN);
     - долгое нажатие (~0,55 с, без сдвига) на слове — сразу в Корзинку, а кирпичик не двигается (щелчок после него гасится). */
  const WEL = ".ia-chip,.ia-opt,.ia-slot,.lx-tile,.lx-ml,.lx-mr,.lx-tag,.sd-pk,.sd-gm-fc,.sd-gm-dcard,.sd-gm-msg,.sd-gm-bankslot,.ia-bank,.ia-parts,.ia-build,.match>div,button,label,[role=button]";
  let DOWN = null, PREV = null;
  const chipPick = () => PREV && Date.now() - PREV.t < 800 && PREV.chip ? PREV.h : null;     // двойное нажатие на кирпичик: слово первого нажатия
  const hitAt = (x, y, el) => wordAt(x, y) || (el && el.closest ? wordIn(x, y, el.closest(WEL) || el) : null);
  function pickAt(x, y, el, h0) {
    if (skip(el) || Date.now() - lastPick < 600) return false;
    const h = h0 || hitAt(x, y, el); if (!h) return false;
    lastPick = Date.now();
    try { const s = getSelection(); if (s && String(s).trim() === h.w) s.removeAllRanges() } catch (e) { }
    bkAdd(h); return true;
  }
  function bkInit() {
    document.body.appendChild(pad); document.body.appendChild(bk); document.body.appendChild(mkLayer); document.body.appendChild(tip);
    document.body.appendChild(rmL); document.body.appendChild(rmR); document.body.appendChild(ask); rmL.hidden = rmR.hidden = true; bkDraw();
    jget("sd_basket").filter(o => !o.tr || o.v !== TRV).forEach(o => bkTr(o));
    let k = null; try { k = sessionStorage.getItem("sd_keep") } catch (e) { }
    if (k && accGet() && jget("sd_basket").length) setTimeout(() => { let only = null; try { only = JSON.parse(k) } catch (e) { }
      bkKeep(Array.isArray(only) ? jget("sd_basket").filter(o => only.includes(o.w.toLowerCase() + "|" + o.tl)) : undefined) }, 300);
    document.addEventListener("dblclick", e => pickAt(e.clientX, e.clientY, e.target, chipPick()));
    window.siteBkPick = (x, y, el) => pickAt(x, y, el);          // 14.12: «Перекази» — слово в Кошик одним дотиком
    document.addEventListener("touchend", e => {
      if (e.touches.length || e.changedTouches.length !== 1) { lastTap = null; return }
      const p = e.changedTouches[0], now = Date.now();
      if (lastTap && now - lastTap.t < 380 && Math.hypot(p.clientX - lastTap.x, p.clientY - lastTap.y) < 30) { lastTap = null; pickAt(p.clientX, p.clientY, e.target, chipPick()) }
      else lastTap = { t: now, x: p.clientX, y: p.clientY };
    }, { passive: true });
    document.addEventListener("touchmove", () => { lastTap = null }, { passive: true });
    /* 15.12: запоминаем слово под первым нажатием (кирпичик после щелчка уезжает) + долгое нажатие */
    let lp = null, lpDone = 0;
    document.addEventListener("pointerdown", e => {
      if (e.button || skip(e.target)) { DOWN = null; return }
      const h = hitAt(e.clientX, e.clientY, e.target); PREV = DOWN;
      DOWN = h ? { t: Date.now(), x: e.clientX, y: e.clientY, h, chip: !!(e.target.closest && e.target.closest(WEL)) } : null;
      if (PREV && PREV.chip && Date.now() - PREV.t < 450 && Math.hypot(e.clientX - PREV.x, e.clientY - PREV.y) < 14) { pickAt(e.clientX, e.clientY, e.target, PREV.h); PREV = null }      // двойное нажатие на кирпичик (dblclick не приходит: кирпичик уехал)
      if (lp) clearTimeout(lp.tm); lp = null;
      if (h && e.target.closest && e.target.closest(".page,.ex,.sd-gm,.lx,.tx-read,.gr-pg,main")) {
        lp = { x: e.clientX, y: e.clientY, tm: setTimeout(() => { if (lp && pickAt(lp.x, lp.y, e.target, h)) { lpDone = Date.now(); try { navigator.vibrate && navigator.vibrate(15) } catch (x) { } } lp = null }, 550) };
      }
    }, true);
    const lpStop = e => { if (lp && (e.type !== "pointermove" || Math.hypot(e.clientX - lp.x, e.clientY - lp.y) > 8)) { clearTimeout(lp.tm); lp = null } };
    ["pointermove", "pointerup", "pointercancel"].forEach(t => document.addEventListener(t, lpStop, true));
    document.addEventListener("click", e => { if (Date.now() - lpDone < 800) { e.preventDefault(); e.stopPropagation(); lpDone = 0 } }, true);      // кирпичик после долгого нажатия не двигается
    document.addEventListener("contextmenu", e => { if (Date.now() - lpDone < 800) e.preventDefault() }, true);
    document.addEventListener("pointerdown", e => { if (!tip.hidden && !tip.contains(e.target)) tipHide() }, true);
    addEventListener("storage", e => { if (e.key === "sd_basket") bkDraw(); if (e.key === "sd_marks") { mkDirty(); rmDraw() } });     // другая вкладка
    document.addEventListener("click", askOnLink, true);
    beat(); setInterval(() => beat(), 4000); addEventListener("pagehide", () => beat(true));
    document.addEventListener("visibilitychange", () => { if (!document.hidden) beat() });
    addEventListener("hashchange", onRoute);
    addEventListener("keydown", e => { if (e.key === "Escape") { if (!ask.hidden) ask.querySelector("[data-k=later]").click(); else tipHide() } });
    /* пометки и напоминалки следят за страницей: перестроилась, прокрутили внутри блока, поменялся размер */
    let mo = null; try { mo = new MutationObserver(ms => { if (ms.some(m => !(m.target.closest && m.target.closest(".smk-layer,.srm,.stt,.sbk,.sask,.sx-snow")))) { mkDirty(); rmDraw() } });
      mo.observe(document.body, { childList: true, subtree: true, characterData: true }) } catch (e) { }
    addEventListener("resize", () => { mkDirty(); rmDraw() });
    addEventListener("scroll", () => { if (pmGet().length) mkDirty() }, { passive: true });
    setInterval(() => { if (!document.hidden && pmGet().length) mkDirty() }, 900);     // 18.12: круг двигается анимациями — пятна догоняют слово
    document.addEventListener("scroll", e => { if (e.target !== document) mkDirty() }, true);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { mkDirty(); rmDraw() });
    addEventListener("load", () => { mkDirty(); rmDraw() });
    mkDirty(); rmDraw();
    /* слова, о которых не спросили на прошлой странице (закрыли вкладку, перезагрузили, ушли «назад») */
    const prevAsk = () => { if (inMeetCall()) return void setTimeout(prevAsk, 15000); const prev = askList(false); if (prev.length && ask.hidden) askOpen(prev, true) };      // 30.12: идёт видеоурок — спросим после него
    setTimeout(prevAsk, 900);
  }

  /* ---- 🎅 шапки Санты героям: со 2 декабря по 7 января (по Киеву) картинки words/img/loc/sp/<герой>_… → sp_x/ (tools/art/hats.py) ----
     ?xmas=1 / ?xmas=0 — проверить вне сезона. Тренажёр (app.js) берёт героев через свой кэш — там та же проверка (HAT). Кошка и собака — без шапок. */
  function hatsOn() { const q = location.search.match(/[?&]xmas=([01])/); if (q) return q[1] === "1"; const md = kyivDay().slice(5); return md >= "12-02" || md <= "01-07" }
  const HATRE = /(\/img\/loc\/)sp(\/(?:amir|danya|igor|irina|lyuda|nika|rosa|vitya|malysh)_)/;
  function hats() {
    if (!hatsOn()) return; window.siteHat = true;
    const fix = img => { const s = img.getAttribute("src"); if (s && HATRE.test(s)) img.setAttribute("src", s.replace(HATRE, "$1sp_x$2")) };
    document.querySelectorAll("img").forEach(fix);
    new MutationObserver(ms => ms.forEach(m => { if (m.type === "attributes") fix(m.target); else m.addedNodes.forEach(n => { if (n.nodeType !== 1) return; if (n.tagName === "IMG") fix(n); else n.querySelectorAll && n.querySelectorAll("img").forEach(fix) }) }))
      .observe(document.documentElement, { subtree: true, childList: true, attributes: true, attributeFilter: ["src"] });
  }
  /* ---- 🧩 выделенное предложение → Структура · Варианты · Тренировка (sx.js грузится при первом выделении) ----
     SX_API — адрес своего языкового сервера (tools/api/worker.js); пусто — только готовые разборы и разбор по правилам. */
  const SX_API = "https://sprich-api.crwtg8whw4.workers.dev/";
  window.siteSX = { lang: () => lang(), esc: escH, BASE, trLook: (w, tl, s) => trLook(w, tl, s), speakW, playW, pageTL, where, api: () => window.SX_API || SX_API, morph: () => moGet(), moLoad, pkGet, pkLoad, trGet: (tl, f) => trGet(tl, f) };
  let sxLoad = null;
  /* в рамке Sprich Meet во время звонка выделение — это мелок у обоих (meet.js), а не «Структура» (04.12) */
  const inMeetCall = () => { try { return window.parent !== window && !!(window.parent.sdMeetHL && window.parent.sdMeetHL()) } catch (e) { return false } };
  window.siteInMeetCall = inMeetCall;
  document.addEventListener("selectionchange", () => {
    if (sxLoad || inMeetCall()) return; const s = String(getSelection() || ""); if ((s.match(/[A-Za-zÄÖÜäöüß]{2,}/g) || []).length < 2) return;
    sxLoad = document.createElement("script"); sxLoad.src = BASE + "sx.js?v=18"; document.head.appendChild(sxLoad);
  });
  /* ---- 👋 герой приходит со словом ----
     На частях урока (3.12) — раз в 3 минуты (первый раз — через минуту), и только КЛЮЧЕВЫЕ слова темы урока:
       1) meta.json урока, поле words — Словарь коллажа и второго яруса из «Ключей 1» (кладёт tools/lesson_publish.py);
       2) иначе — тема тренажёра с тем же номером и названием: слова «ядра» набора по уровню урока (easy · course · hard · harder);
       3) иначе (урок не из курса) — как на других страницах: слово, которое ученик только что видел.
     Подача — по уровню урока: Starter/A1 — слово пишется по буквам, крупный перевод и пример с переводом; A2 — перевод, пример по-немецки;
     B1 — справка (формы), пример, перевод под кнопкой; B2+ — то же и «составь свой пример». Чем ниже уровень, тем дольше герой ждёт.
     Герой заходит сбоку (слева, справа, иногда снизу) и уходит в другую сторону (обратно, вниз или через низ экрана на другую сторону);
     в сезон — в рождественском: шапка, ёлочная игрушка в руке, облачко-открытка с остролистом. На других страницах — раз в 4–5 минут, как раньше.
     Общий отсчёт на все страницы — localStorage sd_fig_at; показанные слова урока — sd_lkw_<урок>. Проверка: siteFig() в консоли. */
  const FIG = { who: ["danya", "lyuda", "vitya", "nika", "igor", "irina", "rosa", "amir"] };
  const STOP = /^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|und|oder|aber|denn|nicht|kein|keine|ich|du|er|sie|es|wir|ihr|mich|mir|dich|dir|sich|uns|euch|ist|sind|bin|bist|war|hat|haben|habe|wird|werden|mit|von|für|auf|aus|bei|nach|zum|zur|vom|beim|im|am|in|an|zu|um|wie|was|wer|wo|wann|warum|auch|noch|schon|nur|sehr|dann|hier|dort|the|and|but|you|your|they|their|this|that|with|from|have|has|was|were|are|will|would|what|when|where|which|there|here|about|into|very|just)$/i;
  let lastBlock = null, lastBlockAt = 0, lastAct = Date.now(), figBusy = false; const figOpen = Date.now();
  const blockOf = el => el && el.closest && el.closest("section,article,li,fieldset,form,.card,.task,.q,.ex,[class*=task],[class*=item],p,div");
  ["pointerdown", "keydown", "input", "scroll"].forEach(ev => addEventListener(ev, e => { lastAct = Date.now(); if (ev !== "scroll") { const b = blockOf(e.target); if (b && !b.closest(".sitebar,.sbk,.sguide,.sfig,.sxp,.sask")) { lastBlock = b; lastBlockAt = Date.now() } } }, { passive: true, capture: true }));
  /* --- правила подсказок (3.12) ---
     ГЕРОЙ СО СЛОВОМ на частях урока: слово берётся из ТЕКСТА упражнения, которое ученик сейчас смотрит (пункты, текст, сопоставление, рамка слов;
     не из заголовка, условия задания, подсказок на родном языке и пояснений справа). Упражнение — то, где ученик последние 1,5 минуты отвечал,
     если оно на экране, иначе то, которое больше всего видно. Слово подходит, если оно (1) из слов урока (Словарь коллажа и второго яруса,
     meta.json) или (2) той же темы (группа wk.t, как у слов урока / у слов всех упражнений урока) и уровня ученика (уровень урока или на ступень ниже).
     Сначала — слова урока. Слово не повторяется НИКОГДА (по начальной форме): показанные — sd_lkw_<урок>, на других страницах — sd_figw.
     Нет нового подходящего слова в этом упражнении — герой не приходит и ждёт, пока ученик дойдёт до другого.
     ПОМОЩНИК в правом нижнем углу: между приходами героя иногда вспоминает уже показанное слово — без перевода, а синонимом или антонимом
     (выбирает сам, случайно; синоним — только если его перевод совпадает с переводом слова: словарь синонимов смешивает значения).
     Каждое слово — один раз (sd_lks_<урок> / sd_lks). Проверка: siteFig() и siteSyn() в консоли. */
  const lkShow = s => String(s || "").replace(/\/[^/]*\//g, " ").replace(/\([^)]*\)/g, " ").replace(/^\s*(der|die|das|the|a|an|to)\s+/i, "").replace(/^\s*sich\s+/i, "").replace(/\s+/g, " ").trim();
  const lkKey = s => lkShow(s).toLowerCase();
  const wkC = {};
  const wkGet = (tl, k) => { const b = (trH(k) % 1024).toString(16).padStart(3, "0"), f = tl + b;
    return (wkC[f] = wkC[f] || fetch(`${BASE}words/data/wk/${tl}/w${b}.json`).then(r => r.ok ? r.json() : {}).catch(() => { delete wkC[f]; return {} })).then(d => d[k] || null) };
  const LVN = { A1: 1, A2: 2, B1: 3, B2: 4, C1: 5, C2: 6 };
  const visH = e => { const r = e.getBoundingClientRect(); return Math.max(0, Math.min(r.bottom, innerHeight) - Math.max(r.top, 0)) };
  function curEx() {                       // упражнение, которое ученик сейчас смотрит
    const exs = [...document.querySelectorAll(".ex")]; if (!exs.length) return null;
    const lb = lastBlock && document.contains(lastBlock) && lastBlock.closest(".ex");
    if (lb && Date.now() - lastBlockAt < 90000 && visH(lb) > 60) return lb;
    const y = innerHeight * .3, at = exs.find(e => { const r = e.getBoundingClientRect(); return r.top <= y && r.bottom >= y && visH(e) > 60 });
    if (at) return at;                     // упражнение на линии чтения (верхняя треть экрана), иначе — больше всего видное
    let best = null, bv = 80; for (const e of exs) { const v = visH(e); if (v > bv) { bv = v; best = e } } return best;
  }
  const EXSKIP = "h2,.task,.hint,.gl,.n,.emo,.sn,.stars,.num,.lvl,.lx-go,.lx-why,.lx-sc,script,style,textarea,input,select,.sitebar,.sguide,.sbk,.sfig,.sxp,.sxb,.smn-layer";
  async function exWords(ex, tl) {         // слова текста упражнения: [{w, sent, n, k (начальная форма), lem, tr}] по частоте
    const toks = new Map(), tw = document.createTreeWalker(ex, NodeFilter.SHOW_TEXT, { acceptNode: t => !/[A-Za-z]{3}/.test(t.data) || (t.parentElement && t.parentElement.closest(EXSKIP)) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
    let t; while ((t = tw.nextNode())) for (const w of (t.data.match(/[A-Za-zÄÖÜäöüß][a-zäöüß]{2,}(?:-[A-Za-zÄÖÜäöüß]+)?/g) || [])) {
      if (STOP.test(w)) continue; const o = toks.get(w); if (o) o.n++; else toks.set(w, { w, sent: sentenceOf(t, w), n: 1 }) }
    const out = [], byK = new Map();
    for (const o of [...toks.values()].sort((a, b) => b.n - a.n).slice(0, 70)) {
      const r = await trLook(o.w, tl, o.sent).catch(() => null); if (!r || r.name || r.part || !r.tr) continue;
      const lem = r.lem && !/[+/]/.test(r.lem) ? r.lem : o.w, k = lkKey(lem);
      const was = byK.get(k); if (was) { was.n += o.n; continue }
      const x = Object.assign(o, { k, lem: lkShow(lem), tr: r.tr, z: r.z || 0 }); byK.set(k, x); out.push(x) }
    return out;
  }
  const exMemo = new WeakMap();
  const exCands = (ex, tl) => { const sig = ex.innerText.length + ":" + tl, m = exMemo.get(ex); if (m && m.sig === sig) return m.p;
    const p = exWords(ex, tl); exMemo.set(ex, { sig, p }); return p };
  const seenGet = key => { try { return (JSON.parse(LS(key) || "[]") || []).map(s => typeof s === "string" ? s : s.w || "").filter(Boolean) } catch (e) { return [] } };
  const seenAdd = (key, s) => { const a = seenGet(key).filter(x => x !== s); a.push(s); LS(key, JSON.stringify(a.slice(-500))) };
  function seenWords() {
    const out = new Map(), add = (txt, w8) => { for (const w of (txt.match(/[A-Za-zÄÖÜäöüß][a-zäöüß]{3,}(?:-[A-Za-zÄÖÜäöüß]+)?/g) || [])) { if (STOP.test(w)) continue; out.set(w, (out.get(w) || 0) + w8) } };
    if (lastBlock && document.contains(lastBlock)) add((lastBlock.innerText || "").slice(0, 2000), 3);
    const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode: t => !/[A-Za-z]{4}/.test(t.data) || (t.parentElement && t.parentElement.closest("script,style,textarea,input,.sitebar,.sguide,.sbk,.sfig,.sxp,.sxb,.srm,.stt,.sask,.sacc,.snp,#sd-print,.smn-layer,.smn-toast,.smn-knocks")) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
    let t, n = 0; while ((t = tw.nextNode()) && n++ < 3000) { const r = t.parentElement.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight && r.width) add(t.data, 1) }
    return [...out.entries()].sort((a, b) => b[1] - a[1]).map(x => x[0]);
  }
  async function figWord() {                // другие страницы: слово, которое ученик только что видел (в упражнении — из его текста); без повторов
    const marked = new Set(mkGet().map(m => m.k)), ex = curEx(), seen = new Set(seenGet("sd_figw").map(s => s.toLowerCase()));
    const cand = (ex ? (await exCands(ex, pageTL(ex.innerText))).map(o => o.w) : seenWords()).filter(w => !marked.has(w.toLowerCase())).slice(0, 40);
    for (const w of shuf(cand.slice(0, 14)).concat(cand.slice(14))) {
      if (/[Ѐ-ӿ]/.test(w)) continue; const tl = pageTL(w), r = await trLook(w, tl, "").catch(() => null);
      if (!r || r.name || r.part || !r.tr || !r.tr[lang()] || (r.z && r.z >= 60)) continue;
      const lem = r.lem && r.lem.toLowerCase() !== w.toLowerCase() && !/[+/]/.test(r.lem) ? r.lem : "", sk = tl + "|" + lkShow(lem || w);
      if (seen.has(sk.toLowerCase())) continue;
      seenAdd("sd_figw", sk);
      return { w, tl, f: lem, tr: firstM2(r.tr[lang()]), ex: "", ext: "" };
    }
    return null;
  }
  const shuf = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]] } return a };
  /* --- слова урока --- */
  const LVR = { STARTER: 0, A1: 1, A2: 2, "A2-B1": 2.5, B1: 3, B2: 4, C1: 5, C2: 6 };
  const lvRank = s => { const m = String(s || "").toUpperCase().match(/STARTER|A2-B1|[ABC][12]/); return m ? LVR[m[0]] : 2 };
  const jfetch = async u => { try { const r = await fetch(u); return r.ok ? await r.json() : null } catch (e) { return null } };
  let lkData = null;
  function lkWords() {
    if (lkData) return lkData;
    return lkData = (async () => {
      const m = await jfetch(location.pathname.replace(/[^/]*$/, "") + "meta.json"); if (!m) return null;
      const L = m.lang === "ru" || m.lang === "uk" ? m.lang : lang(), rank = lvRank(m.level || m.stufe), slug = m.slug || location.pathname.split("/").slice(-2)[0];
      const tl = /^(en|be|gb)/i.test(m.id || slug) ? "en" : "de", pick = t => t == null ? "" : typeof t === "string" ? t : (t[L] || "");
      const clean = s => escH(String(s || "").replace(/<(?!\/?u>)[^>]*>/g, "")).replace(/&lt;(\/?)u&gt;/g, "<$1u>");
      /* 15.12: слова из ключей урока — meta.words (Словарь коллажа и второго яруса, перевод на языке урока) + meta.words2 (uk и ru, «На сайт») */
      const w2 = Array.isArray(m.words2) ? m.words2 : [], w2f = w => w2.find(o => lkKey(o.w) === lkKey(w)), L0 = m.lang === "ru" || m.lang === "uk" ? m.lang : "";
      const trs = (w, t) => { const o = w2f(w), T = { ru: "", uk: "" }; if (o) { T.ru = o.ru || ""; T.uk = o.uk || "" } if (t) { if (L0) T[L0] = T[L0] || t; else { T.ru = T.ru || t; T.uk = T.uk || t } } return T };
      if (Array.isArray(m.words) && m.words.length) {
        const list = m.words.map(x => { const T = trs(x.w, pick(x.tr)); return { w: x.w, f: x.f || "", k: x.k || "", tr: T[lang()] || pick(x.tr), trs: T, ex: x.ex || "", ext: pick(x.ext) } }).filter(x => x.w && x.tr);
        w2.forEach(o => { if (o.w && !list.some(x => lkKey(x.w) === lkKey(o.w))) { const T = trs(o.w, ""); if (T[lang()]) list.push({ w: o.w, f: "", tr: T[lang()], trs: T, ex: "", ext: "" }) } });
        return { rank, tl, slug, src: "lesson", list };
      }
      if (w2.length) return { rank, tl, slug, src: "lesson", list: w2.map(o => { const T = trs(o.w, ""); return { w: o.w, f: "", tr: T[lang()], trs: T, ex: "", ext: "" } }).filter(x => x.w && x.tr) };
      const none = { rank, tl, slug, src: "", list: [] };                       // урок не из курса: слова — с экрана, подача — по уровню урока
      const id = String(m.id || slug).match(/^(de|en)(\d+)/i); if (!id) return none;
      const dir = BASE + (id[1].toLowerCase() === "en" ? "words/data_en/" : "words/data/") + "topics/", file = n => `${dir}T${String(n).padStart(3, "0")}.json`;
      const T = await jfetch(file(+id[2])); if (!T || !T.words) return none;
      const norm = s => String(s || "").toLowerCase().replace(/[^a-zäöüß0-9]+/g, " ").trim();
      if (norm(String(m.title || "").split(" · ")[0]) !== norm(T.name)) return none;     // в тренажёре та же тема, что у урока
      const d = rank - lvRank(T.level), set = d < -.5 ? "easy" : d <= .5 ? "course" : d <= 1.5 ? "hard" : "harder";
      const S = (T.sets && (T.sets[set] || T.sets.course)) || {}, byN = new Map(T.words.map(w => [w.n, w])), out = [], firsts = {};
      for (const n of (S.core || []).concat((S.core || []).length < 8 ? S.quick || [] : [])) { const w = byN.get(n); if (w && !out.includes(w)) out.push(w) }
      for (const w of out) if (!w.tr && w.first && w.first !== T.id) {      // слово-повтор: перевод — в теме, где оно появилось
        const F = firsts[w.first] || (firsts[w.first] = await jfetch(file(w.first))), o = F && F.words && F.words.find(x => x.k === w.k);
        if (o) { w.tr = o.tr; w.ex = w.ex || o.ex } }
      return { rank, tl, slug, src: "topic", list: out.filter(w => w.tr && pick(w.tr)).map(w => ({ w: w.w, f: "", tr: pick(w.tr), ex: w.ex ? clean(w.ex.de || w.ex.en) : "", ext: w.ex ? pick(w.ex) : "", html: 1 })) };
    })();
  }
  const lkInfo = async () => {             // урок: язык, уровень, слова урока с ключами, группы темы
    const D = await lkWords().catch(() => null), slug = (D && D.slug) || location.pathname.split("/").slice(-2)[0];
    const I = D || { rank: 2, tl: pageTL(document.body.innerText.slice(0, 3000)), slug, list: [] };
    if (!I.groups) I.groups = (async () => {
      const cnt = {}, add = async (tl, k) => { const e = await wkGet(tl, k); if (e && e.t) cnt[e.t] = (cnt[e.t] || 0) + 1 };
      if (I.list.length) for (const x of I.list) await add(I.tl, lkKey(x.w));
      else { const all = new Map(); for (const ex of document.querySelectorAll(".ex")) for (const o of await exCands(ex, I.tl)) all.set(o.k, (all.get(o.k) || 0) + o.n);
        for (const [k] of [...all.entries()].sort((a, b) => b[1] - a[1]).slice(0, 80)) await add(I.tl, k) }
      const top = Object.entries(cnt).sort((a, b) => b[1] - a[1]), best = top.length ? top[0][1] : 0;
      return new Set(top.filter(([, n], i) => i < 3 && n >= Math.max(2, best / 3)).map(([g]) => g));
    })();
    return I;
  };
  async function lkPick() {
    const I = await lkInfo(), ex = curEx(); if (!ex) return null;
    const key = "sd_lkw_" + I.slug, seen = new Set(seenGet(key).map(lkKey)), cands = (await exCands(ex, I.tl)).filter(o => !seen.has(o.k));
    if (!cands.length) return null;
    const ks = new Set(cands.map(o => o.k)), ws = new Set(cands.map(o => o.w.toLowerCase()));
    /* 1) слова урока, которые есть в тексте упражнения (выражение из нескольких слов — если все его слова там есть) */
    const inEx = x => { const k = lkKey(x.w); if (seen.has(k)) return false; const p = k.split(" ").filter(s => s.length > 2);
      return ks.has(k) || ws.has(k) || (p.length > 1 && p.every(s => ks.has(s) || ws.has(s))) };
    const A = I.list.filter(inEx);
    if (A.length) { const x = A[Math.floor(Math.random() * Math.min(3, A.length))]; seenAdd(key, lkShow(x.w)); return Object.assign({ tl: I.tl, rank: I.rank }, x) }
    /* 2) слово той же темы и уровня ученика */
    const G = await I.groups, hi = Math.max(1, Math.round(I.rank)), lo = Math.max(1, hi - 1), B = [];
    for (const o of cands) { if (!o.tr[lang()] || (o.z && o.z >= 60)) continue;
      const e = await wkGet(I.tl, o.k), v = e && LVN[e.v]; if (!v || v < lo || v > hi || (G.size && !G.has(e.t))) continue;
      B.push(o); if (B.length >= 3) break }
    if (!B.length) return null;
    const o = B[Math.floor(Math.random() * B.length)]; seenAdd(key, o.lem);
    return { tl: I.tl, rank: I.rank, w: o.lem, f: "", tr: firstM2(o.tr[lang()]), ex: "", ext: "" };      // пример — свой (figEx), не из текста
  }
  /* --- помощник: синоним или антоним к уже показанному слову (без перевода) --- */
  const GS = { uk: { s: "Синонім", a: "Антонім" }, ru: { s: "Синоним", a: "Антоним" } };
  const GSTOP = /^(что|чтобы|который|которая|свой|себя|очень|быть|этот|такой|когда|щоб|який|яка|своє|себе|дуже|бути|цей|такий|коли|кого|чего|чого|кому|кем|ким)$/;
  const stems = s => new Set(String(s || "").toLowerCase().replace(/\([^)]*\)/g, " ").split(/[^a-zа-яёіїєґ’'-]+/).filter(x => x.length >= 4 && !GSTOP.test(x)).map(x => x.slice(0, 5)));
  const near = (a, b) => { const A = stems(a); for (const x of stems(b)) if (A.has(x)) return true; return false };
  async function gsPick() {
    const lk = where().key === "lpart", I = lk ? await lkInfo() : null;
    const hinted = lk ? seenGet("sd_lkw_" + I.slug).map(w => [I.tl, lkShow(w)]) : seenGet("sd_figw").map(s => s.split("|")).filter(a => a.length === 2);
    const saidK = lk ? "sd_lks_" + I.slug : "sd_lks", said = new Set(seenGet(saidK)), hi = I ? Math.max(1, Math.round(I.rank)) : 3;
    let list = hinted.filter(([tl, w]) => w && !said.has(tl + "|" + w.toLowerCase()));
    if (Date.now() - (+(LS("sd_fig_at") || 0)) < 60000) list = list.slice(0, -1);      // только что подсказанное — не сразу
    for (const [tl, w] of shuf(list).slice(0, 12)) {
      const e = await wkGet(tl, w.toLowerCase()); if (!e || (!e.s && !e.a)) continue;
      const lv = o => LVN[o[3]] || 9, fit = a => { const ok = a.filter(o => lv(o) <= hi + 1); return ok.length ? ok : a.filter(o => lv(o) <= hi + 2) };
      let S = [];
      if (e.s && e.s.length) { const own = I && I.list.find(x => lkKey(x.w) === w.toLowerCase()), r = own ? null : await trLook(w, tl, "").catch(() => null);
        const tr = own ? { ru: own.tr, uk: own.tr } : r && r.tr; if (tr) S = fit(e.s.filter(o => o[0].toLowerCase() !== w.toLowerCase() && (near(o[1], tr.ru) || near(o[2], tr.uk)))) }
      const A = e.a ? fit(e.a.filter(o => o[0].toLowerCase() !== w.toLowerCase())) : [];
      const types = [S.length && "s", A.length && "a"].filter(Boolean); if (!types.length) continue;
      const type = types[Math.floor(Math.random() * types.length)], arr = type === "s" ? S : A;
      return { w, tl, type, o: arr[Math.floor(Math.random() * Math.min(3, arr.length))][0], saidK };
    }
    return null;
  }
  function gsShow(x) {
    const t = GS[lang()], w = where(), who = WHO[(w.key || "").split("-")[0]] || WHO[w.sec] || "danya";
    seenAdd(x.saidK, x.tl + "|" + x.w.toLowerCase()); LS("sd_gs_at", String(Date.now()));
    g.innerHTML = `<div class="sg-bub syn"><button class="sg-x" title="${T[lang()].hide}">✕</button><i class="sg-sl">${x.type === "s" ? t.s : t.a}</i>` +
      `<span class="sg-pair ${x.type}" lang="${x.tl}"><b>${escH(x.w)}</b><em>${x.type === "s" ? "≈" : "↔"}</em><b>${escH(x.o)}</b></span></div>` +
      `<img class="sg-who jump" src="${SP(who, "talk")}" alt="" draggable="false">`;
    g.classList.add("open");
    g.querySelectorAll(".sg-pair b").forEach(b => b.onclick = () => playW(b.textContent, x.tl));
    const bub = g.querySelector(".sg-bub.syn"), end = () => { clearInterval(tm); if (bub.isConnected) drawGuide(false) };
    g.querySelector(".sg-x").onclick = end; g.querySelector(".sg-who").onclick = end;
    let left = 12000; const tm = setInterval(() => { if (!bub.isConnected) return clearInterval(tm); if (g.matches(":hover")) return; left -= 500; if (left <= 0) end() }, 500);
  }
  async function gsTry(force) {             // уроки — через ≥ 75 с после героя, не чаще раза в 2,5 минуты
    const w = where(); if (!w.key || !(TIPS[lang()][w.key] || []).length || exOn || figBusy || document.hidden || !ask.hidden) return false;
    if (w.key === "hw" && document.querySelector(".hwstage")) return false;
    const now = Date.now();
    if (!force && (now - lastAct > 120000 || now - (+(LS("sd_fig_at") || 0)) < 75000 || now - (+(LS("sd_gs_at") || 0)) < 150000 || g.querySelector(".sg-bub.react,.sg-bub.exp,.sg-bub.syn"))) return false;
    const x = await gsPick(); if (!x || figBusy || exOn) return false;
    gsShow(x); return true;
  }
  /* --- облачко по уровню --- */
  const FT = { uk: { a1: "Слово уроку ✨", a2: "Пам’ятаєш?", ex: "💬 приклад" }, ru: { a1: "Слово урока ✨", a2: "Помнишь?", ex: "💬 пример" } };
  /* пример героя — СВОЙ, не из текста страницы: пример урока (meta.json) или темы тренажёра, если его нет на странице, иначе — из словаря words/data/wk */
  const exNorm = s => String(s || "").replace(/<[^>]*>/g, " ").replace(/&[a-z]+;/g, " ").toLowerCase().replace(/[^a-zäöüß0-9]+/g, " ").trim();
  const exMark = (ex, w) => {               // подчеркнуть слово в примере словаря (по основе: geh- → geht, Bahnhof → Bahnhofs)
    const k = lkKey(w); if (!k || / /.test(k)) return escH(ex);
    const st = k.length > 4 ? k.replace(/(en|n|e)$/, "") : k;
    return escH(ex).replace(/[A-Za-zÄÖÜäöüß]+/g, m => m.toLowerCase().startsWith(st) && m.length <= k.length + 4 ? `<u>${m}</u>` : m) };
  async function figEx(x) {
    const page = " " + exNorm(document.body.innerText) + " ", onPage = s => { const n = exNorm(s); return n.split(" ").length >= 2 && page.includes(" " + n + " ") };
    if (x.ex && !onPage(x.ex)) return x;
    x.ex = ""; x.ext = ""; x.html = 0;
    const e = await wkGet(x.tl, lkKey(x.w)).catch(() => null), L = lang() === "ru" ? 1 : 2;
    const A = (e && e.e || []).filter(a => a && a[0] && a[0].length <= 90 && !onPage(a[0]));
    const a = A.find(a => a[L]) || A[0];
    if (a) { x.ex = exMark(a[0], x.w); x.ext = a[L] || ""; x.html = 1 }
    return x;
  }
  const FTL = { de: { b1: "Erinnerst du dich?", b2: "Benutz es heute!", own: "✍️ Bilde einen eigenen Satz!" }, en: { b1: "Remember this one?", b2: "Use it today!", own: "✍️ Make your own sentence!" } };
  function figCard(x) {                    // сначала слово и перевод; пример — по нажатию «💬 приклад»
    const r = x.rank ?? 2, t = FT[lang()], tg = FTL[x.tl] || FTL.de, ex = x.ex ? (x.html ? x.ex : escH(x.ex)) : "";
    const word = r <= 2.5 ? `<b class="sf-w sf-type" lang="${x.tl}" style="--n:${[...x.w].length}">${[...x.w].map((c, i) => `<span style="--i:${i}">${escH(c)}</span>`).join("")}</b>` : `<b class="sf-w" lang="${x.tl}">${escH(x.w)}</b>`;
    const forms = x.f && r >= 2 ? `<small class="sf-f" lang="${x.tl}">${escH(x.f)}</small>` : "";
    const head = r <= 1.5 ? `<i class="sf-h">${t.a1}</i>` : r <= 2.5 ? `<i class="sf-h">${t.a2}</i>` : `<i class="sf-h" lang="${x.tl}">${r >= 4 ? tg.b2 : tg.b1}</i>`;
    const exb = ex ? `<button type="button" class="sf-show">${t.ex}</button><span class="sf-exw" hidden><span class="sf-ex" lang="${x.tl}">${ex}</span>` +
      `${x.ext && r <= 1.5 ? `<span class="sf-ext">${escH(x.ext)}</span>` : ""}${r >= 4 ? `<span class="sf-own" lang="${x.tl}">${tg.own}</span>` : ""}</span>` : "";
    return `${head}${word}${forms}<span class="sf-tr${r <= 1.5 ? " big" : ""}">${escH(x.tr)}</span>${exb}`;
  }
  /* ёлочная игрушка в руке героя (рука в кадре talk — 86 % ширины, 58 % высоты рисунка) */
  const ORN = `<svg class="sf-orn" viewBox="0 0 24 40" aria-hidden="true"><path d="M12 0v11" stroke="#7A6A4A" stroke-width="1.2"/><rect x="8.5" y="10" width="7" height="5" rx="1.2" fill="#D9B44A"/>` +
    `<circle cx="12" cy="26" r="11" fill="#E5484D"/><path d="M2.5 23q9.5 5 19 0M2.4 29q9.6 5 19.2 0" stroke="#fff" stroke-width="1.6" fill="none" opacity=".85"/><circle cx="8" cy="21" r="2.6" fill="#fff" opacity=".55"/></svg>`;
  const HOLLY = `<svg class="sf-holly" viewBox="0 0 40 26" aria-hidden="true"><path d="M20 14C14 4 6 6 2 3c3 6 1 10 6 13 4 2 8 0 12-2z" fill="#2E8B57"/><path d="M20 14c6-10 14-8 18-11-3 6-1 10-6 13-4 2-8 0-12-2z" fill="#26774A"/>` +
    `<circle cx="17" cy="16" r="3.6" fill="#D7263D"/><circle cx="23.5" cy="16.5" r="3.6" fill="#E5484D"/><circle cx="20" cy="11.5" r="3.4" fill="#C81E33"/></svg>`;
  function figWalk(el, from, to, ms, hop) {     // шаги: вперёд с подскоком и покачиванием
    if (!el.animate) return { finished: Promise.resolve() };
    const n = Math.max(4, Math.round(ms / 170)), k = [];
    for (let i = 0; i <= n; i++) { const t = i / n, x = from[0] + (to[0] - from[0]) * t, y = from[1] + (to[1] - from[1]) * t - (hop && i % 2 && i < n ? 9 : 0);
      k.push({ transform: `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) rotate(${i === n ? 0 : i % 2 ? 3 : -3}deg)` }) }
    return el.animate(k, { duration: ms, easing: "linear", fill: "forwards" });
  }
  async function figVisit(force) {
    const lk = where().key === "lpart";
    if (figBusy || document.hidden || (!force && Date.now() - lastAct > (lk ? 600000 : 120000)) || !ask.hidden || document.querySelector(".sxp:not([hidden]),.sacc:not([hidden]) .sacc-card") || document.documentElement.classList.contains("sd-printing")) return false;
    if (!force && Date.now() - (+(LS("sd_gs_at") || 0)) < 30000) return false;            // помощник только что говорил — не перебиваем
    const x = lk ? await lkPick() : await figWord();      // на уроке — только по правилам урока (нет подходящего нового слова — не приходим)
    if (!x || figBusy) return false;
    await figEx(x).catch(() => { x.ex = "" }); if (figBusy) return false;
    figBusy = true; LS("sd_fig_at", String(Date.now())); if (g.classList.contains("open")) drawGuide(false);     // подсказку помощника сворачиваем — не спорят
    const xm = hatsOn(), sp = xm ? "sp_x" : "sp", who = FIG.who[Math.floor(Math.random() * FIG.who.length)], src = f => `${BASE}words/img/loc/${sp}/${who}_${f}.webp`;
    const narrow = innerWidth < 640, side = Math.random() < .5 ? "L" : "R", low = narrow || Math.random() < .4;      // низко — у нижнего края, там можно уйти «через» экран
    const f = document.createElement("div"); f.className = `sfig lk ${side}${low ? " low" : ""}${xm ? " xm" : ""}`; f.setAttribute("role", "status");
    if (!low) f.style.top = (22 + Math.random() * 30).toFixed(0) + "vh";
    const r = x.rank ?? 2;
    f.innerHTML = `<div class="sfig-h"><img src="${src("idle")}" alt="" draggable="false">${xm ? ORN : ""}</div>` +
      `<div class="sfig-b${xm ? " card" : ""}" data-r="${r <= 1.5 ? 1 : r <= 2.5 ? 2 : 3}">${xm ? HOLLY : ""}${figCard(x)}<button type="button" class="sf-x" aria-label="✕">✕</button></div>`;
    document.body.appendChild(f);
    const img = f.querySelector("img"), b = f.querySelector(".sfig-b"), still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    ["cheer", "talk"].forEach(k => { const i = new Image(); i.src = src(k) });
    const off = side === "L" ? -1 : 1, W = f.offsetWidth + 40, fromBelow = low && !narrow && Math.random() < .3;
    const start = fromBelow ? [0, f.offsetHeight + 30] : [off * W, 0];
    f.classList.toggle("flip", side === "R"); f.style.opacity = "1";
    if (still) f.classList.add("in"); else await figWalk(f, start, [0, 0], fromBelow ? 900 : 1500, !fromBelow).finished;
    img.src = src("cheer"); await new Promise(res => setTimeout(res, 700)); img.src = src("talk"); f.classList.add("in", "talk");
    const say = () => playW(x.w.replace(/\s*\(.*?\)\s*/g, " ").trim(), x.tl);
    b.querySelector(".sf-w").onclick = say;
    const sh = b.querySelector(".sf-show"); if (sh) sh.onclick = () => { sh.remove(); b.querySelector(".sf-exw").hidden = false; left = Math.max(left, 0) + 6000 };
    let left = r <= 1.5 ? 15000 : r <= 2.5 ? 13000 : 11000; if (!lk) left = 9000;
    const bye = async () => {
      if (!f.isConnected || f.classList.contains("out")) return; f.classList.add("out"); f.classList.remove("in", "talk"); clearInterval(tick);
      img.src = src("idle"); await new Promise(res => setTimeout(res, 380));
      const ways = low ? ["back", "down", "across"] : ["back", "back", "down"], way = still ? "fade" : ways[Math.floor(Math.random() * ways.length)];
      if (way === "fade") { f.style.transition = "opacity .5s"; f.style.opacity = "0"; await new Promise(res => setTimeout(res, 520)) }
      else if (way === "down") await figWalk(f, [0, 0], [0, innerHeight * .2 + f.offsetHeight], 800, false).finished;
      else { const dir = way === "across" ? -off : off; f.classList.toggle("flip", dir < 0);
        const dist = way === "across" ? innerWidth + W : W; await figWalk(f, [0, 0], [dir * dist, 0], way === "across" ? 3600 : 1400, true).finished }
      f.remove(); figBusy = false };
    b.querySelector(".sf-x").onclick = bye;
    const tick = setInterval(() => { if (f.matches(":hover") || f.contains(document.activeElement)) return; left -= 500; if (left <= 0) bye() }, 500);
    return true;
  }
  function figInit() {
    window.siteFig = () => figVisit(true); window.siteSyn = () => gsTry(true);       // только для проверки в консоли
    return;                                             // 12.12: преподаватель попросил убрать человечков, подсказывающих слова (герой со словом и помощник с синонимами)
    if (EMBED || IN_MEET || IN_TRAINER) return;        // уроки: раз в 3 минуты (первый раз — через минуту после открытия); другие страницы — раз в 4–5 минут
    const tick = async () => { const lk = where().key === "lpart", last = +(LS("sd_fig_at") || 0);
      if (lk) { if (Date.now() - Math.max(last, figOpen - 120000) >= 180000) await figVisit() }
      else { const gap = 240000 + (last % 60000); if (!last) LS("sd_fig_at", String(Date.now() - 150000)); else if (Date.now() - last >= gap) await figVisit() }
      await gsTry().catch(() => false);
      setTimeout(tick, lk ? 10000 : 20000) };
    setTimeout(tick, 10000);
    window.siteFig = () => figVisit(true);            // для проверки: siteFig()
    window.siteSyn = () => gsTry(true);               // для проверки: siteSyn()
  }
  /* ---- ✏️ Блокнот и 📝 Заметки ----
     Блокнот — небольшое поле под шапкой (кнопка-карандаш в шапке): писать самому или вставить скопированное; выделенный на странице текст — кнопкой «Вставить выделенное».
     Черновик живёт на устройстве (localStorage sd_pad) и не пропадает при переходе между страницами; открытый блокнот остаётся открытым (sessionStorage sd_pad_open).
     «Сохранить в Заметки» — только с входом: заметки ученика — ключ notes учётной записи (Code.gs v9), копия — localStorage sd_notes.
     Формат: {items:[{id, t, at, ed, src, url}], del:[id…]}; при записи сначала сливаем с облаком (по id, новее — по ed; удалённые — в del), чтобы два устройства не затирали друг друга. */
  const NT = {
    uk: { title: "Блокнот", ph: "Пиши тут або встав скопійоване…", save: "Зберегти в Нотатки", saved: "✓ Збережено в Нотатках", all: "Усі нотатки →", clear: "Очистити", sel: "Вставити виділене",
          close: "Згорнути", chars: n => `${n} зн.`, long: "Задовго: до 5000 знаків", empty: "Спершу щось напиши", err: "Не вдалося зберегти — спробуй ще раз", draft: "Чернетка зберігається на цьому пристрої" },
    ru: { title: "Блокнот", ph: "Пиши здесь или вставь скопированное…", save: "Сохранить в Заметки", saved: "✓ Сохранено в Заметках", all: "Все заметки →", clear: "Очистить", sel: "Вставить выделенное",
          close: "Свернуть", chars: n => `${n} зн.`, long: "Слишком длинно: до 5000 знаков", empty: "Сначала что-нибудь напиши", err: "Не удалось сохранить — попробуй ещё раз", draft: "Черновик хранится на этом устройстве" } };
  const NMAX = 5000, NLIM = 1000;
  const ntGet = () => { try { const o = JSON.parse(localStorage.getItem("sd_notes") || "null"); return o && Array.isArray(o.items) ? { items: o.items, del: o.del || [] } : { items: [], del: [] } } catch (e) { return { items: [], del: [] } } };
  const ntSet = o => { LS("sd_notes", JSON.stringify(o)); window.dispatchEvent(new CustomEvent("sd-notes")) };
  function ntMerge(a, b) {
    if (!b || !Array.isArray(b.items)) return a;
    const del = [...new Set([...(a.del || []), ...(b.del || [])])].slice(-500), m = {};
    [...a.items, ...b.items].forEach(n => { if (n && n.id && !del.includes(n.id) && (!m[n.id] || (n.ed || n.at) > (m[n.id].ed || m[n.id].at))) m[n.id] = n });
    return { items: Object.values(m).sort((x, y) => x.at - y.at).slice(-NLIM), del };
  }
  async function ntPush(change) {          // изменить список и записать в облако (сначала подтянув облако)
    let cur = ntGet(); change(cur); ntSet(cur);
    const d = await accData(["notes"]).catch(() => null);
    if (d && d.notes) { cur = ntMerge(ntGet(), jparse(d.notes, null)); ntSet(cur) }
    return accPut("notes", ntGet());
  }
  const ntId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
  const pageRef = () => ({ src: (document.querySelector("h1") ? document.querySelector("h1").textContent : document.title).replace(/\s+/g, " ").trim().slice(0, 90),
    url: location.pathname.replace(/^.*?\/homework\//, "").replace(/^\//, "") + location.hash });
  const ntAdd = (t, ref) => ntPush(o => { const r = ref || pageRef(); o.items.push({ id: ntId(), t, at: Date.now(), src: r.src, url: r.url }) });
  const ntEdit = (id, t) => ntPush(o => { const n = o.items.find(x => x.id === id); if (n) { n.t = t; n.ed = Date.now() } });
  const ntDel = id => ntPush(o => { o.items = o.items.filter(x => x.id !== id); o.del.push(id) });
  window.siteNotes = { get: ntGet, add: ntAdd, edit: ntEdit, del: ntDel, merge: ntMerge, set: ntSet, max: NMAX, push: ntPush,
    pull: async () => { const d = await accData(["notes"]).catch(() => null); if (d && d.notes) ntSet(ntMerge(ntGet(), jparse(d.notes, null))); return ntGet() } };

  const npad = document.createElement("div"); npad.className = "snp"; npad.hidden = true; npad.setAttribute("role", "dialog");
  let padSel = "", padGrab = "", padMsg = null;
  const padOpen = () => { try { return !!sessionStorage.getItem("sd_pad_open") } catch (e) { return false } };
  const padBtn = () => { const t = T[lang()], has = !!(LS("sd_pad") || "").trim();
    return `<button class="sb-pad${padOpen() ? " on" : ""}${has ? " has" : ""}" type="button" title="${t.pad}" aria-label="${t.pad}" aria-expanded="${padOpen()}">${svg("pad")}</button>` };
  function padToggle(v) {
    v = v === undefined ? !padOpen() : v;
    try { v ? sessionStorage.setItem("sd_pad_open", "1") : sessionStorage.removeItem("sd_pad_open") } catch (e) { }
    if (v) { let g = padGrab; padGrab = ""; try { g = g || String(getSelection() || "").trim() } catch (e) { } padSel = npad.contains(document.activeElement) ? "" : g.slice(0, NMAX) }
    padDraw(v); const b = bar.querySelector(".sb-pad"); if (b) { b.classList.toggle("on", v); b.setAttribute("aria-expanded", v) }
  }
  function padSay(m, link) { padMsg = { m, link }; const e = npad.querySelector(".snp-msg"); if (e) e.innerHTML = escH(m) + (link ? ` <a href="${BASE}notes.html">${NT[lang()].all}</a>` : "") }
  function padDraw(focus) {
    const t = NT[lang()], open = padOpen(); npad.hidden = !open; if (!open) return;
    const v = LS("sd_pad") || "";
    npad.setAttribute("aria-label", t.title);
    npad.innerHTML = `<div class="snp-top"><b>${svg("pad")} ${t.title}</b><span class="snp-sp"></span><a class="snp-all" href="${BASE}notes.html">${T[lang()].notes}</a><button class="snp-x" type="button" title="${t.close}" aria-label="${t.close}">▴</button></div>
      <textarea class="snp-ta" rows="5" maxlength="${NMAX}" placeholder="${t.ph}" spellcheck="true">${escH(v)}</textarea>
      <div class="snp-tr" aria-live="polite" hidden></div>
      <div class="snp-act"><small class="snp-n">${v.length ? t.chars(v.length) : t.draft}</small><span class="snp-sp"></span>${padSel ? `<button class="snp-sel" type="button">${t.sel}</button>` : ""}<button class="snp-clr" type="button">${t.clear}</button><button class="snp-go" type="button">${t.save}</button></div>
      <div class="snp-msg" role="status"></div>`;
    if (padMsg) padSay(padMsg.m, padMsg.link);
    const ta = npad.querySelector(".snp-ta"), n = npad.querySelector(".snp-n"), q = s => npad.querySelector(s);
    const sync = () => { LS("sd_pad", ta.value); n.textContent = ta.value.length ? t.chars(ta.value.length) : t.draft; const b = bar.querySelector(".sb-pad"); if (b) b.classList.toggle("has", !!ta.value.trim());
      ta.style.height = "auto"; ta.style.height = Math.min(ta.scrollHeight + 2, innerHeight * .45) + "px" };
    ta.oninput = () => { padMsg = null; q(".snp-msg").textContent = ""; sync(); padTr(ta, q(".snp-tr")) };
    ta.onkeydown = e => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); padSave() } if (e.key === "Escape") padToggle(false) };
    q(".snp-x").onclick = () => padToggle(false);
    q(".snp-clr").onclick = () => { ta.value = ""; sync(); ta.focus() };
    if (q(".snp-sel")) q(".snp-sel").onclick = () => { ta.value = (ta.value.trim() ? ta.value.replace(/\s+$/, "") + "\n\n" : "") + padSel; padSel = ""; q(".snp-sel").remove(); sync(); ta.focus() };
    q(".snp-go").onclick = padSave;
    sync(); if (v.trim()) padTr(ta, q(".snp-tr")); if (focus && matchMedia("(pointer:fine)").matches) { ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length) }
  }
  /* ---- 🔤 Блокнот: перевод на родной язык (3.12) ----
     Пишешь строку по-немецки или по-английски — под полем сразу перевод: слово — свой словарь сайта (tr2: начальная форма + перевод, trLook),
     фраза и предложение — готовый разбор сайта → переводчик браузера → память переводов Sprich-Kern → свой языковой сервер (sx.js, sxTranslate);
     не нашлось — по словам из словаря. Строки с кириллицей (уже с переводом) пропускаем. «＋» дописывает перевод в строку: «Haus — дом». */
  const PTR = { uk: { h: "Переклад", all: "＋ Дописати всі", add: "Дописати переклад у рядок", wait: "шукаю…", none: "—", by: { sx: "розбір сайту", br: "перекладач браузера", tm: "пам'ять перекладів", kt: "правила Sprich-Kern", api: "мовний сервер", w: "по словах" } },
                ru: { h: "Перевод", all: "＋ Дописать все", add: "Дописать перевод в строку", wait: "ищу…", none: "—", by: { sx: "разбор сайта", br: "переводчик браузера", tm: "память переводов", kt: "правила Sprich-Kern", api: "языковой сервер", w: "по словам" } } };
  const ptC = new Map(); let ptT = 0, ptN = 0, sxP = null;
  const sxReady = () => sxP || (sxP = new Promise(res => { if (window.sxTranslate) return res(true);
    if (!sxLoad) { sxLoad = document.createElement("script"); sxLoad.src = BASE + "sx.js?v=18"; document.head.appendChild(sxLoad) }
    let n = 0; const t = setInterval(() => { if (window.sxTranslate || ++n > 80) { clearInterval(t); res(!!window.sxTranslate) } }, 100) }));
  function ptTL(s) {
    const de = (s.match(/[äöüßÄÖÜ]|\b(der|die|das|und|ist|ich|nicht|ein|eine|mit|auf|wir|du|sie|zu|den|dem|bin|habe|hat|sind|auch|wie|was|mein|kein)\b/gi) || []).length,
      en = (s.match(/\b(the|and|is|are|you|of|to|with|my|it's|i'm|what|this|that|have|has|was|were|not|a|an|in|on|for|be|do|does)\b/gi) || []).length;
    return de > en ? "de" : en > de ? "en" : pageTL(s);
  }
  async function ptOne(line, tl0) {
    const tl = tl0 || ptTL(line), k = tl + "|" + line; if (ptC.has(k)) return ptC.get(k);
    const p = (async () => {
      const ws = line.match(/[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß'’-]*/g) || [], l = lang();
      if (ws.length === 1 || (ws.length === 2 && /^(der|die|das|ein|eine|to|a|an|the|sich)$/i.test(ws[0]))) {
        const w = ws[ws.length - 1]; let r = await trLook(w, tl, line).catch(() => null);
        if (!(r && r.tr && r.tr[l]) && !tl0 && !/[äöüßÄÖÜ]/.test(w)) { const o = await ptOne(line, tl === "de" ? "en" : "de"); if (o) return o }
        if (r && r.tr && r.tr[l]) { const lem = r.lem && !/[+/]/.test(r.lem) ? r.lem : w; return { tl, src: lem.toLowerCase() !== line.toLowerCase().replace(/^(der|die|das|ein|eine|to|a|an|the|sich)\s+/i, "") ? `${line} → ${lem}` : line, x: r.tr[l].split(";").slice(0, 2).join("; "), how: "" } }
      }
      if (tl === "en" && ws.length <= 3) { const r = await trLook(ws[0], tl, line).catch(() => null);        // фразовый глагол: give up, gave … up
        if (r && r.lem && /\s/.test(r.lem) && r.tr && r.tr[l]) return { tl, src: `${line} → ${r.lem}`, x: r.tr[l].split(";").slice(0, 2).join("; "), how: "" } }
      if (await sxReady()) { const r = await window.sxTranslate(line, tl).catch(() => null); if (r) return { tl, src: line, x: r.x, how: r.how } }
      const g = []; let hit = 0;
      for (const w of ws.slice(0, 12)) { if (/^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|the|a|an)$/i.test(w)) continue; const r = await trLook(w, tl, line).catch(() => null);
        if (r && r.tr && r.tr[l] && !r.name) { hit++; g.push(firstM2(r.tr[l]).replace(/\s*\(.*?\)/g, "").split(",")[0].trim()) } }
      if (!tl0 && !/[äöüßÄÖÜ]/.test(line) && hit < Math.ceil(ws.length / 2)) { const o = await ptOne(line, tl === "de" ? "en" : "de"); if (o) return o }   // язык угадан неверно — пробуем другой
      return g.length ? { tl, src: line, x: g.join(" · "), how: "w" } : null;
    })();
    ptC.set(k, p); return p;
  }
  /* 23.12: заранее загрузить словари переводчика (спокойный момент, не экономия трафика и не мобильная сеть) */
  window.siteTrWarm = tl => { const c = navigator.connection || {}; if (pkOff() || c.type === "cellular") return; sxReady().then(ok => { if (ok && window.sxWarm) window.sxWarm(tl) }) };
  window.siteTr = (s, tl) => ptOne(String(s || "").trim(), tl === "en" ? "en" : tl === "de" ? "de" : undefined);   // 📌 помітки на полях (mn.js): переклад рядка мовою уроку
  function padTr(ta, box) {
    clearTimeout(ptT); ptT = setTimeout(async () => {
      const t = PTR[lang()], n = ++ptN;
      const lines = ta.value.split("\n").map((s, i) => ({ s: s.trim(), i })).filter(o => /[A-Za-zÄÖÜäöüß]{2}/.test(o.s) && !/[А-Яа-яЁёІіЇїЄєҐґ]/.test(o.s) && o.s.length <= 400).slice(-6);
      if (!lines.length) { box.hidden = true; box.innerHTML = ""; return }
      box.hidden = false;
      box.innerHTML = `<div class="snp-trh"><b>🔤 ${t.h}</b><span class="snp-sp"></span>${lines.length > 1 ? `<button type="button" class="snp-tra">${t.all}</button>` : ""}</div>` +
        lines.map((o, j) => `<div class="snp-tri" data-j="${j}"><span class="snp-trs" lang="${ptTL(o.s)}">${escH(o.s)}</span><span class="snp-trx">${t.wait}</span></div>`).join("");
      const res = await Promise.all(lines.map(o => ptOne(o.s).catch(() => null))); if (n !== ptN) return;
      res.forEach((r, j) => { const row = box.querySelector(`[data-j="${j}"]`); if (!row) return;
        if (!r) { row.querySelector(".snp-trx").textContent = t.none; return }
        row.querySelector(".snp-trs").textContent = r.src;
        row.querySelector(".snp-trx").innerHTML = `${escH(r.x)}${r.how ? ` <small>· ${t.by[r.how]}</small>` : ""}`;
        row.insertAdjacentHTML("beforeend", `<button type="button" class="snp-tradd" title="${t.add}" aria-label="${t.add}">＋</button>`);
        row.querySelector(".snp-tradd").onclick = () => ptIns(ta, [[lines[j], r]]) });
      const all = box.querySelector(".snp-tra"); if (all) all.onclick = () => ptIns(ta, lines.map((o, j) => [o, res[j]]).filter(x => x[1]));
    }, 650);
  }
  function ptIns(ta, pairs) {
    const L = ta.value.split("\n");
    pairs.forEach(([o, r]) => { if (L[o.i] !== undefined && !/[А-Яа-яЁёІіЇїЄєҐґ]/.test(L[o.i])) L[o.i] = L[o.i].replace(/\s+$/, "") + " — " + r.x });
    ta.value = L.join("\n"); ta.dispatchEvent(new Event("input"));
  }
  async function padSave() {
    const t = NT[lang()], v = (LS("sd_pad") || "").trim();
    if (!v) { padSay(t.empty); return } if (v.length > NMAX) { padSay(t.long); return }
    if (!accGet()) { try { sessionStorage.setItem("sd_padsave", JSON.stringify(pageRef())) } catch (e) { } accOpen("login", AT[lang()].needNote); return }
    let ref = null; try { ref = JSON.parse(sessionStorage.getItem("sd_padsave") || "null"); sessionStorage.removeItem("sd_padsave") } catch (e) { }
    const go = npad.querySelector(".snp-go"); if (go) go.disabled = true;
    const ok = await ntAdd(v, ref || undefined);
    if (go) go.disabled = false;
    if (!ok) { padSay(t.err); return }
    LS("sd_pad", ""); padMsg = { m: t.saved, link: true }; padDraw(false);
    const b = bar.querySelector(".sb-pad"); if (b) b.classList.remove("has");
  }
  function padInit() {
    try { const c = sessionStorage.getItem("sd_cab"); if (c) { sessionStorage.removeItem("sd_cab"); setTimeout(() => cabOpen(c), 300) } } catch (e) { }      // сменили язык в кабинете — после перезагрузки он снова открыт
    document.body.appendChild(npad); padDraw(false);
    let w = null; try { w = sessionStorage.getItem("sd_padsave") } catch (e) { }
    if (w && accGet() && (LS("sd_pad") || "").trim()) { padToggle(true); setTimeout(padSave, 300) }       // вошёл ради сохранения — сохраняем сами
    addEventListener("storage", e => { if (e.key === "sd_pad" && padOpen()) { const ta = npad.querySelector(".snp-ta"); if (ta && document.activeElement !== ta) padDraw(false) } });
  }

  /* ---- 👤 Учётная запись: ник + пароль (Code.gs v8). Вход по желанию: без него всё работает на этом устройстве.
     С входом в облаке хранятся прогресс тренажёра, «Корзинка», пройденные уроки и черновики домашек.
     localStorage sd_acc = {nick, tok}; window.siteAcc — API для тренажёра, корзинки и тестов. ---- */
  const ACC_EP = "https://script.google.com/macros/s/AKfycbyZrV1bz35yxbLZMEaNNCXC7BvaMmYV6dFYiTEX8qKbhrqB3rgSpaUmAg2FnjohKwxO/exec", ACC_TK = "61319aa1a62c";
  const AT = {
    uk: { btn: "Увійти", login: "Вхід", reg: "Реєстрація", nick: "Нік", pass: "Пароль", pass2: "Пароль ще раз", go: "Увійти", make: "Зареєструватися",
          toReg: "Немає облікового запису? Зареєструватися", toLogin: "Вже є обліковий запис? Увійти", why: "Увійди — і прогрес, слова в Кошику й домашки збережуться на будь-якому пристрої.",
          note: "Пароль зберігається зашифрованим. Забув пароль — напиши викладачу.", out: "Вийти з акаунта", outQ: "Вийти з акаунта на цьому пристрої? Уроки, Кошик і нотатки зникнуть з екрана до наступного входу.", outYes: "Так, вийти", stay: "Ні, залишитися", hi: n => `Привіт, ${n}!`, me: "Мій прогрес",
          lessons: "Пройдені уроки (надіслано домашку)", noLessons: "Поки немає — надішли домашку уроку, і він з'явиться тут.", basket: "Кошик", train: "Тренажер", words: "слів",
          wait: "Зачекай…", close: "Закрити", same: "Паролі не збігаються",
          err: { nick: "Нік: 2–30 літер або цифр", pass: "Пароль: щонайменше 6 символів", taken: "Цей нік уже зайнятий — увійди або обери інший", host: "Це нік викладача — обери інший", nouser: "Такого ніка немає — зареєструйся",
                 wrong: "Неправильний пароль", soon: "Вхід запрацює зовсім скоро — сервер оновлюється. Спробуй пізніше.", locked: "Забагато спроб — зачекай 15 хвилин", session: "Вхід застарів — увійди ще раз", net: "Немає зв'язку із сервером — спробуй пізніше" },
          needKeep: "Увійди, щоб слова залишилися у твоєму Кошику", needNote: "Увійди, щоб нотатка збереглася в Нотатках" },
    ru: { btn: "Войти", login: "Вход", reg: "Регистрация", nick: "Ник", pass: "Пароль", pass2: "Пароль ещё раз", go: "Войти", make: "Зарегистрироваться",
          toReg: "Нет учётной записи? Зарегистрироваться", toLogin: "Уже есть учётная запись? Войти", why: "Войди — и прогресс, слова в Корзинке и домашки сохранятся на любом устройстве.",
          note: "Пароль хранится зашифрованным. Забыл пароль — напиши преподавателю.", out: "Выйти из аккаунта", outQ: "Выйти из аккаунта на этом устройстве? Уроки, Корзинка и заметки пропадут с экрана до следующего входа.", outYes: "Да, выйти", stay: "Нет, остаться", hi: n => `Привет, ${n}!`, me: "Мой прогресс",
          lessons: "Пройденные уроки (отправлена домашка)", noLessons: "Пока нет — отправь домашку урока, и он появится здесь.", basket: "Корзинка", train: "Тренажёр", words: "слов",
          wait: "Подожди…", close: "Закрыть", same: "Пароли не совпадают",
          err: { nick: "Ник: 2–30 букв или цифр", pass: "Пароль: минимум 6 символов", taken: "Этот ник уже занят — войди или выбери другой", host: "Это ник преподавателя — выбери другой", nouser: "Такого ника нет — зарегистрируйся",
                 wrong: "Неверный пароль", soon: "Вход заработает совсем скоро — сервер обновляется. Попробуй позже.", locked: "Слишком много попыток — подожди 15 минут", session: "Вход устарел — войди ещё раз", net: "Нет связи с сервером — попробуй позже" },
          needKeep: "Войди, чтобы слова остались в твоей Корзинке", needNote: "Войди, чтобы заметка сохранилась в Заметках" } };
  const accGet = () => { try { const a = JSON.parse(LS("sd_acc") || "null"); return a && a.nick && a.tok ? a : null } catch (e) { return null } };
  /* 05.12: копії Заметок і помітки уроків на пристрої належать тому, хто увійшов (sd_own). Інший нік або вихід не через «Вийти» —
     стираємо їх, щоб чужі помітки, дошка й AI-нотатки уроку не показувалися іншій людині (гість → вхід — лишаються: вхід після уроку) */
  (function ownCheck() { try { const a = accGet(), n = a ? String(a.nick).toLowerCase() : "", o = localStorage.getItem("sd_own") || "";
    if (o && o !== n) { ["sd_notes", "sd_pad", "sd_mn_inbox", "sd_rt"].forEach(k => localStorage.removeItem(k)); Object.keys(localStorage).filter(k => k.startsWith("sd_mn:") && !k.includes("|")).forEach(k => localStorage.removeItem(k)) }
    if (n) localStorage.setItem("sd_own", n); else localStorage.removeItem("sd_own");
    if (n) Object.keys(localStorage).filter(k => k.startsWith("sd_keepw:" + n + ":")).forEach(k => { const t = k.slice(("sd_keepw:" + n + ":").length); if (!localStorage.getItem(t)) localStorage.setItem(t, localStorage.getItem(k)); localStorage.removeItem(k) }) } catch (e) { } })();      // отложенная память этого ученика — обратно
  /* сервер с учётными записями (Code.gs v8)? Старый v7 принял бы вход за результат теста — поэтому сначала спрашиваем версию */
  let accVer = null;
  /* 04.12: у запросов к серверу есть предел ожидания — зависший запрос больше не вешает вход («Подожди…» навсегда), а даёт ошибку сети и повтор */
  const fetchT = (u, o, ms) => { const ac = new AbortController(), tm = setTimeout(() => ac.abort(), ms || 25000);
    return fetch(u, Object.assign({}, o || {}, { signal: ac.signal })).finally(() => clearTimeout(tm)) };
  const accReady = () => accVer || (accVer = fetchT(ACC_EP + "?v=1", null, 15000).then(r => r.json()).then(j => { const ok = !!(j && j.v >= 8); if (!ok) accVer = null; return ok }).catch(() => { accVer = null; return false }));
  async function accCall(o) {
    const r = await fetchT(ACC_EP, { method: "POST", headers: { "Content-Type": "text/plain;charset=utf-8" }, body: JSON.stringify(Object.assign({ token: ACC_TK }, o)) });
    const t = await r.text(); try { return JSON.parse(t) } catch (e) { throw new Error("net") }
  }
  /* данные учётной записи: ключи wr_de, wr_en, basket, lessons, hw_<id>; значения — строки (JSON) */
  async function accData(keys) {
    const a = accGet(); if (!a) return null;
    const r = await accCall({ type: "get", tok: a.tok, keys });
    if (!r.ok) { if (r.err === "session") sessLost(); return null }
    return r.data || {};
  }
  const putQ = {}, putAt = {};
  function accPut(key, val, extra) {          // запись без ожидания; подряд идущие записи одного ключа склеиваются
    const a = accGet(); if (!a) return Promise.resolve(false);
    const body = typeof val === "string" ? val : JSON.stringify(val);
    clearTimeout(putQ[key]); putAt[key] = Date.now(); if (key === "basket") window.siteBkAt = Date.now();
    return new Promise(res => { putQ[key] = setTimeout(() => accCall(Object.assign({ type: "put", tok: a.tok, key, data: body }, extra || {}))
      .then(r => { if (r && r.err === "session") sessLost(); res(!!(r && r.ok)) }).catch(() => res(false)), 400) });
  }
  const jparse = (s, d) => { try { return s ? JSON.parse(s) : d } catch (e) { return d } };
  const saved = () => jget("sd_saved");                 // «Корзинка» вошедшего ученика (копия облака)
  const lessonsDone = () => jparse(LS("sd_lessons"), {}) || {};
  /* 15.12: «Пройденные уроки» — слияние, а не замена. Раньше устройство со старой копией (вкладка на компьютере открыта до сдачи с iPad)
     затирало облачный список целиком, а домашка, сданная без входа, в список не попадала вовсе. Теперь: облако ∪ устройство по id (новее — по at),
     одна домашка (file) — одна запись; сданные домашки из 📌 sd_lp (H[file].d — сдана, и без входа) дописываются в список. */
  function lsOne(x, y) { const n = (y.at || 0) > (x.at || 0), o = Object.assign({}, n ? x : y, n ? y : x);
    o.full = !(x.full === false && y.full === false); return o }          // full: нет поля = сдана до 3.12, считаем целой
  function lsMerge(a, b) {
    const o = Object.assign({}, a || {});
    for (const k in b || {}) { const y = b[k]; if (!y || typeof y !== "object") continue; o[k] = o[k] ? lsOne(o[k], y) : y }
    const byF = {};
    for (const k of Object.keys(o)) { const f = o[k] && o[k].file; if (!f) continue; const j = byF[f]; if (j === undefined) { byF[f] = k; continue }
      const keep = /^f:/.test(j) ? k : j, drop = keep === k ? j : k;      // настоящий id теста важнее «f:<файл>» из sd_lp
      o[keep] = Object.assign(lsOne(o[j], o[k]), { id: o[keep].id || keep }); delete o[drop]; byF[f] = keep }
    return o;
  }
  const lsSig = o => Object.keys(o || {}).sort().map(k => k + ":" + ((o[k] || {}).at || 0) + ":" + (o[k] || {}).full).join("|");
  async function lsFill(L) {                     // домашки, сданные на этом или другом устройстве (sd_lp), которых нет в списке
    const lp = lpGet(), have = new Set(Object.values(L).map(x => x && x.file).filter(Boolean));
    const miss = Object.entries(lp.H).filter(([f, h]) => f && h && h.d && !have.has(f)); if (!miss.length) return L;
    const tl = {}; Object.values(lp.L).forEach(x => { if (x && x.hw && x.t) tl[x.hw] = x.t });
    if (miss.some(([f]) => !tl[f])) { const J = await jfetch(BASE + "lessons.json");
      (Array.isArray(J) ? J : []).forEach(x => { if (x && x.hw && x.title) { const f = lpBase(x.hw); if (!tl[f]) tl[f] = x.title } }) }
    const o = Object.assign({}, L), loc = lang() === "ru" ? "ru-RU" : "uk-UA";
    miss.forEach(([f, h]) => { const at = h.at || Date.now();
      o["f:" + f] = { id: "f:" + f, file: f, full: !!h.full, title: tl[f] || f.replace(/\.html$/, ""), score: h.d === "✓" ? "" : h.d, date: new Date(at).toLocaleDateString(loc), at } });
    return o;
  }
  /* сдача домашки: сразу (без склейки 400 мс — на iPad вкладку закрывают сразу после «Отправить») берём облачный список, сливаем, пишем.
     Не вышло (сеть) — не беда: локальная копия и sd_lp сольются при следующем заходе (accSync). */
  async function lsPush(L) {
    const a = accGet(); if (!a) return;
    const d = await accData(["lessons"]).catch(() => null); if (!d) return;
    const m = lsMerge(jparse(d.lessons, {}) || {}, L); LS("sd_lessons", JSON.stringify(m));
    await fetchT(ACC_EP, { method: "POST", keepalive: true, headers: { "Content-Type": "text/plain;charset=utf-8" },
      body: JSON.stringify({ token: ACC_TK, type: "put", tok: a.tok, key: "lessons", data: JSON.stringify(m) }) }).catch(() => { });
  }
  async function accSync() {                             // при загрузке страницы (не чаще раза в минуту): корзинка и уроки из облака
    const a = accGet(); if (!a) return;
    let t0 = 0; try { t0 = +sessionStorage.getItem("sd_acc_sync") || 0 } catch (e) { }
    if (Date.now() - t0 < 60000) { lpReady(); return }          // слито меньше минуты назад в этом сеансе
    try { sessionStorage.setItem("sd_acc_sync", String(Date.now())) } catch (e) { }
    const tb = Date.now(), d = await accData(["basket", "lessons", "notes", "lx_sd_progress"]).catch(() => null); if (!d) return;
    const lp = jparse(d.lx_sd_progress, null); if (lp) { const m = lpMerge(lpGet(), lp); LS("sd_lp", JSON.stringify(m)); const ch = JSON.stringify(m) !== JSON.stringify(lpMerge(lp, { L: {}, H: {} })); if (ch) accPut("lx_sd_progress", m); lpReady(ch) } else { const has = Object.keys(lpGet().L).length + Object.keys(lpGet().H).length; if (has) accPut("lx_sd_progress", lpGet()); lpReady(!!has) }
    const b = jparse(d.basket, null), l = jparse(d.lessons, null);
    if (b && !(window.siteBkAt >= tb)) jset("sd_saved", b);
    if (d.notes) ntSet(ntMerge(ntGet(), jparse(d.notes, null)));
    { let m = lsMerge(l || {}, lessonsDone()); m = await lsFill(m).catch(() => m);      // 15.12: слияние + сданные домашки из sd_lp
      LS("sd_lessons", JSON.stringify(m)); if (lsSig(m) !== lsSig(l || {})) accPut("lessons", m) }
    window.dispatchEvent(new CustomEvent("sd-acc-data"));
  }
  /* 18.12: ответ «session» мог быть случайным — переспрашиваем сервер через 1,5 с и выходим, только если вход правда недействителен */
  let sessChk = null;
  function sessLost() {
    if (sessChk) return sessChk;
    return sessChk = new Promise(res => setTimeout(res, 1500)).then(async () => { const a = accGet(); if (!a) return;
      const r = await accCall({ type: "me", tok: a.tok }).catch(() => null); if (r && r.err === "session" && accGet() && accGet().tok === a.tok) accDrop(true) })
      .finally(() => { sessChk = null });
  }
  /* выход: на этом устройстве не остаётся ничего от ученика (общий компьютер в классе) */
  async function accDrop(expired) {
    const a = accGet();
    /* 24.12: память слов оставалась на общем устройстве и вливалась в облако следующего ученика. Теперь: сохранить в своё облако и убрать; не вышло (нет сети, вход истёк) — отложить под своим ником до его следующего входа */
    if (a) { const nk = String(a.nick).toLowerCase(); const slow = p => Promise.race([p, new Promise(r => setTimeout(() => r(null), 5000))]);
      await Promise.all(["de", "en"].map(async l => { const k = "sd_wd_" + l, v = LS(k), V = jparse(v, null); if (!V) return; let ok = false; if (!expired) try { const g = await slow(accCall({ type: "get", tok: a.tok, keys: ["lx_wd_" + l] })); if (g && g.ok) { const C = jparse((g.data || {})["lx_wd_" + l], null) || {}, O = (C.at || 0) > (V.at || 0) ? Object.assign({}, V, C) : Object.assign({}, C, V); O.w = Object.assign({}, C.w); for (const w in V.w || {}) if (!O.w[w] || (V.w[w].t || 0) >= (O.w[w].t || 0)) O.w[w] = V.w[w]; if ((V.fg && V.fg.w) || (C.fg && C.fg.w)) { const p = V.fg || {}, q = C.fg || {}, f = O.fg = Object.assign({}, q, p); f.w = Object.assign({}, q.w); for (const w in p.w || {}) if (!f.w[w] || (p.w[w].t || 0) >= (f.w[w].t || 0)) f.w[w] = p.w[w]; f.sp = Math.max(p.sp || 0, q.sp || 0) } const d = await slow(accCall({ type: "put", tok: a.tok, key: "lx_wd_" + l, data: JSON.stringify(O) })); ok = !!(d && d.ok) } } catch (e) { }
        if (!ok) LS("sd_keepw:" + nk + ":" + k, v); localStorage.removeItem(k) })); ["sd_bk_de", "sd_bk_en"].forEach(k => localStorage.removeItem(k)); Object.keys(localStorage).filter(k => /^sd_(read|talk)_|^sd_(path|brh|hwr|gl)$/.test(k)).forEach(k => localStorage.removeItem(k)) }
    if (a && !expired) accCall({ type: "logout", tok: a.tok }).catch(() => { });
    try {
      const nick = a && a.nick, hw = jget("sd_hwkeys");
      ["sd_acc", "sd_basket", "sd_saved", "sd_lessons", "sd_lp", "sd_hwkeys", "wr_inbox", "sd_keep", "sd_notes", "sd_pad", "sd_rt", "sd_naht", "sd_pick", "fx1own"].forEach(k => localStorage.removeItem(k));
      hw.forEach(k => localStorage.removeItem(k));
      if (nick) { ["wr_" + nick, "wr_en_" + nick].forEach(k => localStorage.removeItem(k));
        Object.keys(localStorage).filter(k => k.startsWith(`wr_docs_${nick}_`) || k.startsWith("sd_hwat_") || k.startsWith("sd_lx_") || k.startsWith("sd_voc_") || k.startsWith("sd_mi:") || k.startsWith("sd_mn:") || k === "sd_mn_ok" || k === "sd_mn_inbox").forEach(k => localStorage.removeItem(k));
        localStorage.removeItem("sd_pts");
        if (localStorage.getItem("wr_cur") === nick) localStorage.removeItem("wr_cur") }
      sessionStorage.removeItem("sd_acc_sync");
    } catch (e) { }
    window.sdLeaving = true; location.reload();
  }
  /* 👤 24.12: кабинет — разделы ученика в одном окне (cab.js): прогресс и баллы, уроки, запас, корзинка, заметки, блокнот, язык и вид */
  let cabP = null;
  function cabOpen(sec) {
    if (padGrab) { padSel = padGrab.slice(0, NMAX); padGrab = "" }
    if (!cabP) cabP = new Promise((res, no) => { const s = document.createElement("script"); s.src = BASE + "cab.js?v=3"; s.onload = () => { const go = () => res(window.sdCab), b = document.createElement("script"); if (window.SdBrain) return window.SdBrain.mem().then(go, go); b.src = BASE + "brain.js?v=4"; b.onload = () => window.SdBrain.mem().then(go, go); b.onerror = go; document.body.appendChild(b) }; s.onerror = () => { cabP = null; s.remove(); no() }; document.body.appendChild(s) });
    cabP.then(c => c.open(sec)).catch(() => accOpen("", "", true));
  }
  function langSet(nl) { LS("wr_ui_l", nl); if (window.appSetLang) window.appSetLang(nl); else { window.sdLeaving = true; location.reload() } }      // язык интерфейса = родной язык ученика
  window.siteCab = { open: cabOpen, langSet, langFixed: () => /^(test|lesson|lpart)$/.test(where().key), host: isHost, wd: () => wdCount(),
    padSel: () => { const v = padSel; padSel = ""; return v }, padPin: () => padToggle(true), login: (el, mode) => accOpen(mode || "login", "", false, el), padTr: (ta, box) => padTr(ta, box), svg };
  /* окно входа / регистрации / кабинета */
  const mod = document.createElement("div"); mod.className = "sacc"; mod.hidden = true; let accDraft = "";
  function accOpen(mode, why, old, host) {                       // host — вход внутри кабинета (cab.js), а не отдельным окном
    const t = AT[lang()], a = accGet(); mode = a ? "me" : mode || "login";
    if (mode === "me" && !old) return cabOpen();                                    // вошедшему — кабинет (cab.js); прежнее окно — запасное
    const M = host || mod;
    if (!host) { if (!mod.parentNode) document.body.appendChild(mod); mod.hidden = false; document.documentElement.classList.add("sacc-on") }
    if (mode === "me") {
      const L = lessonsDone(), ls = Object.values(L).sort((x, y) => (y.at || 0) - (x.at || 0)), sv = saved().length;
      M.innerHTML = `<div class="sacc-card" role="dialog" aria-modal="true" aria-label="${t.me}"><button class="sacc-x" type="button" aria-label="${t.close}">✕</button>
        <div class="sacc-who"><span class="sacc-av">${escH(a.nick.slice(0, 1).toUpperCase())}</span><div><b>${escH(t.hi(a.nick))}</b><small>${t.me}</small></div></div>
        <div class="spt-cab"><div class="spt-num"><b>⭐ ${ptsShow()}</b><small>${(() => { const s = ptsGet().srv, pt = PTT[lang()]; return s && s.rank ? pt.rank(s.rank, s.n) + " · " + pt.wk(s.wk || 0) : pt.pts })()}</small></div>
          <a class="spt-open" href="${BASE}stats.html#top">${PTT[lang()].open}</a></div><div class="spt-board short"></div>
          <label class="spt-hide"><input type="checkbox"${(ptsGet().srv || {}).hide ? " checked" : ""}> ${PTT[lang()].hide}</label>
        <div class="sacc-links"><a href="${BASE}basket.html">🧺 ${t.basket} <b>${sv}</b></a><a href="${BASE}notes.html">${svg("notes")} ${T[lang()].notes} <b>${ntGet().items.length}</b></a></div>
        <h3>${t.lessons}</h3>${ls.length ? `<ul class="sacc-ls">${ls.map(x => `<li><a href="${BASE}${escH(x.file || "")}">${escH(x.title || x.id)}</a><small>${escH([x.score, x.date].filter(Boolean).join(" · "))}</small></li>`).join("")}</ul>` : `<p class="sacc-mute">${t.noLessons}</p>`}
        <button class="sacc-out" type="button">${t.out}</button></div>`;
      M.querySelector(".sacc-out").onclick = e => {      // 18.12: «Вийти» путали с «закрыть» — сначала спрашиваем
        const b = e.currentTarget, box = document.createElement("div"); box.className = "sacc-outq";
        box.innerHTML = `<p>${t.outQ}</p><button class="sacc-go" type="button" data-a="stay">${t.stay}</button><button class="sacc-out" type="button" data-a="out">${t.outYes}</button>`;
        box.onclick = ev => { const x = ev.target.closest("[data-a]"); if (!x) return; if (x.dataset.a === "out") accDrop(false); else { box.replaceWith(b); close() } };
        b.replaceWith(box); box.querySelector("[data-a=stay]").focus() };
      ptsBoard(M.querySelector(".spt-board"), true);
      M.querySelector(".spt-hide input").onchange = async e => { const h = e.target.checked; if (!(await ptsReady())) return;
        const r = await accCall({ type: "ptsopt", tok: a.tok, hide: h }).catch(() => null); if (r && r.ok) { const o = ptsGet(); o.srv = Object.assign(o.srv || {}, { hide: h }); ptsSet(o); ptsBoard(M.querySelector(".spt-board"), true) } };
    } else {
      const reg = mode === "reg";
      M.innerHTML = `<div class="sacc-card" role="dialog" aria-modal="true" aria-label="${reg ? t.reg : t.login}"><button class="sacc-x" type="button" aria-label="${t.close}">✕</button>
        <h2>${reg ? t.reg : t.login}</h2><p class="sacc-mute">${escH(why || t.why)}</p>
        <form class="sacc-f" autocomplete="on"><label>${t.nick}<input name="username" autocomplete="username" maxlength="30" required autocapitalize="none" spellcheck="false"></label>
        <label>${t.pass}<input name="password" type="password" autocomplete="${reg ? "new-password" : "current-password"}" minlength="6" maxlength="100" required></label>
        ${reg ? `<label>${t.pass2}<input name="password2" type="password" autocomplete="new-password" minlength="6" maxlength="100" required></label>` : ""}
        <p class="sacc-err" role="alert"></p><button class="sacc-go" type="submit">${reg ? t.make : t.go}</button></form>
        <button class="sacc-sw" type="button">${reg ? t.toLogin : t.toReg}</button><p class="sacc-mute sacc-note">${t.note}</p></div>`;
      const f = M.querySelector("form"), err = M.querySelector(".sacc-err"), go = M.querySelector(".sacc-go");
      if (accDraft) f.username.value = accDraft;                    // ник, набранный до переключения «вход ↔ регистрация» (пароль не храним)
      f.username.oninput = () => { accDraft = f.username.value };
      M.querySelector(".sacc-sw").onclick = () => accOpen(reg ? "login" : "reg", why, false, host);
      f.onsubmit = async e => { e.preventDefault(); err.textContent = "";
        const nick = f.username.value.trim().replace(/\s+/g, " "), pass = f.password.value;
        if (!/^[A-Za-zÀ-ÿĀ-žА-Яа-яЁёІіЇїЄєҐґ0-9 ._-]{2,30}$/.test(nick)) { err.textContent = t.err.nick; return }
        if (pass.length < 6) { err.textContent = t.err.pass; return }
        if (reg && nickTaken(nick)) { err.textContent = t.err.host; return }
        if (reg && pass !== f.password2.value) { err.textContent = t.same; return }
        go.disabled = true; go.textContent = t.wait;
        let r = null;
        if (!(await accReady())) r = { ok: false, err: accVer ? "soon" : "net" };
        else try { r = await accCall({ type: reg ? "reg" : "login", nick, pass }) } catch (x) { r = { ok: false, err: "net" } }
        if (!r || !r.ok) { go.disabled = false; go.textContent = reg ? t.make : t.go; err.textContent = t.err[r && r.err] || t.err.net; return }
        LS("sd_acc", JSON.stringify({ nick: r.nick, tok: r.tok }));
        try { sessionStorage.removeItem("sd_acc_sync") } catch (x) { }
        await Promise.race([accSync().catch(() => { }), new Promise(res => setTimeout(res, 8000))]);   // данные подтянутся и после перезагрузки
        window.sdLeaving = true; location.reload() };
      setTimeout(() => { const i = f.username; if (i && matchMedia("(pointer:fine)").matches) i.focus() }, 50);
    }
    /* закрыть (07.12): вход и регистрацию — только ✕ (и Esc на пустой форме): промах пальцем мимо карточки, выделение текста в поле
       «до края» или клавиатура телефона не закрывают окно и не стирают набранное. Кабинет — и по фону, но только если и нажали, и отпустили на фоне. */
    if (host) return;
    const close = () => { mod.hidden = true; document.documentElement.classList.remove("sacc-on") };
    M.querySelector(".sacc-x").onclick = close;
    let downBg = false;
    mod.onpointerdown = e => { downBg = e.target === mod };
    mod.onclick = e => { if (mode === "me" && downBg && e.target === mod) close(); downBg = false };
    mod.onkeydown = e => { if (e.key !== "Escape") return; const f = M.querySelector("form");
      if (f && [...f.elements].some(x => x.value && x.type !== "submit")) return; close() };
  }
  window.siteAcc = { get: accGet, nick: () => (accGet() || {}).nick || "", call: accCall, data: accData, put: accPut, open: accOpen, logout: () => accDrop(false),
    saved, lessons: lessonsDone, sync: accSync };
  /* ---- домашка в несколько заходов: черновик теста (localStorage C.id, C.id_*) ↔ облако hw_<id>; отправка теста → урок пройден ---- */
  /* вошёл — имя в тесте не спрашиваем: поле «Ім'я» заполняется ником и прячется, на его месте — плашка; отправка подписана ником (выше, в fetch) */
  function hwWho(a) {
    const inp = document.getElementById("who"); if (!inp || !a || !a.nick) return;
    inp.value = a.nick; inp.readOnly = true; ["input", "change"].forEach(t => inp.dispatchEvent(new Event(t, { bubbles: true })));
    inp.hidden = true; if (inp.parentElement.querySelector(".sd-who")) return;
    const T = { uk: ["Результат буде підписано іменем облікового запису"], ru: ["Результат будет подписан именем учётной записи"] }[lang()];
    inp.insertAdjacentHTML("afterend", `<span class="sd-who">✓ ${escH(a.nick)} <small>${T[0]}</small></span>`);
  }
  function hwSync() {
    /* настройки теста (const C={…, "id": "de82_U5", …, "endpoint": "…"}) лежат внутри блока скрипта — читаем их из текста страницы */
    let C0 = null;
    for (const sc of document.scripts) { const t = sc.textContent; if (!t || t.length < 50) continue; const i = t.indexOf("const C={"); if (i < 0) continue;
      const head = t.slice(i, i + 4000), id = (head.match(/"id":\s*"([^"]+)"/) || [])[1], ep = (t.match(/"endpoint":\s*"([^"]+)"/) || [])[1];
      if (id && ep) { C0 = { id, endpoint: ep }; break } }
    if (!C0 || !/^[A-Za-z0-9_-]{1,60}$/.test(C0.id)) return;
    const a = accGet(), id = C0.id, key = "hw_" + id, file = decodeURIComponent(location.pathname.split("/").pop() || "");
    const own = k => new RegExp(`(^|_)${id}(_|$)`).test(k);           // de82_U5, de82_U5_wp, dtz_dtz_U1…
    const mine = () => Object.keys(localStorage).filter(own);
    const snap = () => { const o = {}; mine().forEach(k => o[k] = localStorage.getItem(k)); return o };
    /* отправка теста: ник учётной записи — в таблицу результатов, урок — в «пройденные» */
    const of = window.fetch;
    window.fetch = function (u, o) {
      try { if (String(u) === C0.endpoint && o && typeof o.body === "string" && o.body.includes('"sid"')) {
        const p = JSON.parse(o.body), ac = accGet();
        const sc = ["v1", "v2", "g1", "g2"].map(k => p[k]).filter(Boolean).join(" · ");
        /* «вся домашка»: каждый раздел проверен (счёт «N/M», не «не проверено»), каждое письменное задание — от 3 слов */
        const full = ["v1", "v2", "g1", "g2"].every(k => p[k] == null || /^\d+\s*\/\s*\d+$/.test(String(p[k]).trim())) &&
          Object.keys(p).filter(k => /^t\d+$/.test(k)).every(k => String(p[k] || "").trim().split(/\s+/).filter(Boolean).length >= 3);
        lpHwDone(file, sc, full);                                                         // 📌 домашка сдана — и без входа
        if (ac) { p.acc_tok = ac.tok; if (ac.nick) p.name = ac.nick; o = Object.assign({}, o, { body: JSON.stringify(p) });     // результат — под ником учётной записи
          const L = lessonsDone();
          L[id] = { id, file, full, title: p.lesson || document.title, score: sc, date: new Date().toLocaleDateString(lang() === "ru" ? "ru-RU" : "uk-UA"), at: Date.now() };
          LS("sd_lessons", JSON.stringify(L)); lsPush(L).catch(() => { }) }
        const right = ["v1", "v2", "g1", "g2"].map(k => +(String(p[k] || "").match(/^(\d+)\s*\//) || [0, 0])[1]).reduce((x, y) => x + y, 0);
        ptsAdd("hw:" + id, 5 + right, p.lesson || document.title) }      // ⭐ домашний тест: 5 + верные ответы (раз на тест)
      } catch (e) { }
      return of.apply(this, [u, o]);
    };
    hwWho(a); lpHw(file, () => mine().length > 0);
    if (!a) return;
    const hk = jget("sd_hwkeys"); let last = JSON.stringify(snap());
    const remember = () => { const ks = jget("sd_hwkeys"); mine().forEach(k => { if (!ks.includes(k)) ks.push(k) }); jset("sd_hwkeys", ks) };
    accData([key]).then(d => {
      const cl = d && jparse(d[key], null), atL = +(LS("sd_hwat_" + id) || 0);
      if (cl && cl.at > atL && JSON.stringify(cl.v) !== last) {          // в облаке новее (другое устройство) — берём и перечитываем страницу
        let once = false; try { once = sessionStorage.getItem("sd_hwre_" + id) === String(cl.at) } catch (e) { }
        if (!once) { Object.entries(cl.v || {}).forEach(([k, v]) => { if (own(k)) localStorage.setItem(k, v) });
          LS("sd_hwat_" + id, String(cl.at)); remember(); try { sessionStorage.setItem("sd_hwre_" + id, String(cl.at)) } catch (e) { } window.sdLeaving = true; location.reload(); return }
      }
      if (!cl && mine().length) { const at = Date.now(); LS("sd_hwat_" + id, String(at)); accPut(key, { at, v: snap() }); remember() }
    }).catch(() => { });
    setInterval(() => { const s = JSON.stringify(snap()); if (s === last) return; last = s;
      const at = Date.now(); LS("sd_hwat_" + id, String(at)); accPut(key, { at, v: JSON.parse(s) }); remember() }, 4000);
    addEventListener("pagehide", () => { const s = JSON.stringify(snap()); if (s !== last) { const at = Date.now(); LS("sd_hwat_" + id, String(at));
      try { navigator.sendBeacon(ACC_EP, new Blob([JSON.stringify({ token: ACC_TK, type: "put", tok: a.tok, key, data: JSON.stringify({ at, v: JSON.parse(s) }) })], { type: "text/plain;charset=utf-8" })) } catch (e) { } } });
    void hk;
  }
  /* ---- 🖍 Урок мелками (3.12): части урока (страница навыка: .page с .chap) — не строгий лист, а тетрадь, раскрашенная мелками.
     Задания обведены рукой (каждое своим мелком), номера заштрихованы, коллаж и картинки «приклеены» скотчем, подсказки — стикеры, текст — на тетрадных линейках.
     Оформление навыка не трогаем — site.js надевает поверх html.sd-lkid; при печати всё как было. */
  let lkT = 0;
  function lkOn() { return /^(lpart|test)$/.test(where().key) && !!document.querySelector(".page>.chap") }     // части урока и тесты ДЗ (тот же макет навыка)
  function lkid() {
    if (!lkOn()) return; document.documentElement.classList.add("sd-lkid"); crDefs();
    document.querySelectorAll(".page img.collage,.page .pic img").forEach((im, i) => { if (im.parentElement.classList.contains("lk-photo")) return;
      const s = document.createElement("span"); s.className = "lk-photo"; s.style.setProperty("--rt", (i % 2 ? .45 : -.55) + "deg"); im.replaceWith(s); s.appendChild(im);
      s.insertAdjacentHTML("beforeend", '<i class="lk-tape a" aria-hidden="true"></i><i class="lk-tape b" aria-hidden="true"></i>') });
    document.querySelectorAll(".page .cb").forEach((c, i) => c.style.setProperty("--rt", [-4, 3, -2, 5][i % 4] + "deg"));
    const pg = document.querySelector(".page"); lkFrames();
    if (window.ResizeObserver && pg) { const ro = new ResizeObserver(() => { clearTimeout(lkT); lkT = setTimeout(lkFrames, 220) }); ro.observe(pg);
      document.querySelectorAll(".page>.ex,.page .reading").forEach(e => ro.observe(e)) }     // тест растёт (шаги, ответы) — рамка перерисовывается
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(lkFrames);
    document.querySelectorAll(".page img").forEach(im => { if (!im.complete) im.addEventListener("load", () => { clearTimeout(lkT); lkT = setTimeout(lkFrames, 220) }, { once: true }) });
  }
  function lkFrames() {             // 12.12: рамка не пересоздаётся, пока в упражнении пишут — иначе текст «мигал» при каждой букве
    document.querySelectorAll(".page>.ex:not(.lx-float),.page .reading").forEach((e, i) => {
      if (e.closest(".arx-ex") || !document.documentElement.classList.contains("sd-lkid")) return;      // 12.12: в Архиве рамка не нужна (была пустым квадратом над текстом)
      const fr = e.querySelectorAll(":scope>.lk-fr"), W = e.offsetWidth, H = e.offsetHeight; if (!W || !H) return;
      fr.forEach((x, k) => { if (k) x.remove() }); const old = fr[0], b = e._lkB;
      const setSz = sv => { sv.setAttribute("width", W + 12); sv.setAttribute("height", H + 12); sv.style.width = W + 12 + "px"; sv.style.height = H + 12 + "px" };
      if (old && b && Math.abs(W - b[0]) < 1.5 && Math.abs(H - b[1]) < 1.5 && Math.abs(old.clientWidth - W - 12) < 1.5) return;   // размер тот же — ничего не трогаем
      if (old && b && Math.abs(W - b[0]) < 90 && Math.abs(H - b[1]) < 90) {        // чуть выросло (ответ, перенос строки) — та же линия, растянута
        old.setAttribute("preserveAspectRatio", "none"); const ph = old.querySelector("path"); if (ph) ph.setAttribute("vector-effect", "non-scaling-stroke"); setSz(old); return }
      const rd = e.classList.contains("reading"); crS = 17 + i * 13;
      const html = crSvg(W + 12, H + 12, `<path d="${crLoop(6, 6, W, H, rd ? 8 : 24, { a: rd ? .9 : 1.4, ov: .07, grow: 3, st: crR() })}" fill="none" stroke="${rd ? "#B9A37A" : KID[i % 6]}" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round" opacity="${rd ? .75 : .62}" filter="url(#sd-cr)"/>`, "lk-fr");
      e._lkB = [W, H];
      if (!old) { e.insertAdjacentHTML("afterbegin", html); return }
      const tp = document.createElement("template"); tp.innerHTML = html; const nv = tp.content.firstElementChild;     // на месте: без удаления узла
      old.removeAttribute("preserveAspectRatio"); old.setAttribute("viewBox", nv.getAttribute("viewBox")); setSz(old);
      const p0 = old.querySelector("path"), p1 = nv.querySelector("path"); if (p0 && p1) { p0.removeAttribute("vector-effect"); [...p1.attributes].forEach(a => p0.setAttribute(a.name, a.value)) } else old.replaceWith(nv);
    });
  }
  /* ---- ⭐ Баллы и рейтинг (3.12) ----
     За что: упражнение урока онлайн — 1 за верный пункт (+2, если всё верно; открытые — 1 за пункт, где написано ≥ 3 слов), только первая проверка;
     домашний тест отправлен — 5 + верные ответы 1.1, 1.2, 2.1, 2.2; Грамматика — тренировка / бліц / быстрый тест: верные ответы (по теме и виду — раз в день);
     Тренажёр — верные карточки эпизода + 3 за эпизод. Одно событие — один ключ (`lx:<урок>:<№>`, `hw:<id>`, `gram:<язык>:<тема>:<вид>:<день>`, `wr:…`), повтор не считается.
     Хранение: localStorage sd_pts {tot, ev:{ключ: баллы}, q:[ещё не отправленные], srv:{tot, wk, rank, n}}; вошёл — события уходят на сервер (Code.gs v12: type "pts"),
     сервер сам проверяет (≤ 40 за событие, ≤ 600 в день, повторный ключ — 0) и считает рейтинг (type "top", GET ?top=1). Без входа баллы копятся на устройстве и уйдут после входа.
     Видно: ⭐ на кнопке учётной записи, в кабинете (баллы, место, неделя, «Рейтинг») и на странице «Нас много» — 🏆 Рейтинг (ники, баллы всего и за неделю).
     В рейтинге можно не участвовать — переключатель в кабинете (type "ptsopt"). */
  const PTT = {
    uk: { pts: "бали", pl: n => `${n} ⭐`, rank: (r, n) => `${r}-е місце з ${n}`, wk: n => `за тиждень: ${n}`, board: "🏆 Рейтинг", all: "Усі бали", week: "Тиждень", you: "ти",
          none: "Поки порожньо — виконуй вправи уроків, тести й тренування, і тут з'являться перші бали.", hide: "Не показувати мене в рейтингу", soon: "Рейтинг запрацює після оновлення сервера.",
          how: "Бали: вправа уроку онлайн — 1 за правильну відповідь (+2, якщо все правильно), домашній тест — 5 + правильні відповіді, Граматика й Тренажер — правильні відповіді.", toast: n => `+${n} ⭐ бали`, open: "Відкрити рейтинг →" },
    ru: { pts: "баллы", pl: n => `${n} ⭐`, rank: (r, n) => `${r}-е место из ${n}`, wk: n => `за неделю: ${n}`, board: "🏆 Рейтинг", all: "Все баллы", week: "Неделя", you: "ты",
          none: "Пока пусто — выполняй упражнения уроков, тесты и тренировки, и здесь появятся первые баллы.", hide: "Не показывать меня в рейтинге", soon: "Рейтинг заработает после обновления сервера.",
          how: "Баллы: упражнение урока онлайн — 1 за верный ответ (+2, если всё верно), домашний тест — 5 + верные ответы, Грамматика и Тренажёр — верные ответы.", toast: n => `+${n} ⭐ баллы`, open: "Открыть рейтинг →" } };
  const ptsGet = () => { const o = jparse(LS("sd_pts"), null) || {}; return { tot: o.tot || 0, ev: o.ev || {}, q: o.q || [], srv: o.srv || null } };
  const ptsSet = o => { const ks = Object.keys(o.ev); if (ks.length > 4000) ks.slice(0, ks.length - 4000).forEach(k => delete o.ev[k]); LS("sd_pts", JSON.stringify(o)) };
  const ptsShow = () => { const o = ptsGet(); return o.srv ? o.srv.tot + o.q.reduce((s, e) => s + e.p, 0) : o.tot };
  let accV = 0;
  const ptsReady = async () => { if (!accV) { try { const j = await (await fetch(ACC_EP + "?v=1")).json(); accV = (j && j.v) || -1 } catch (e) { accV = -1 } } return accV >= 12 };
  function ptsAdd(k, p, label) {
    p = Math.max(0, Math.min(40, Math.round(+p || 0))); if (!p || !k) return 0;
    const o = ptsGet(); if (o.ev[k] != null) return 0;
    o.ev[k] = p; o.tot += p; o.q.push({ k: String(k).slice(0, 120), p, l: String(label || "").slice(0, 80) }); ptsSet(o);
    ptsToast(p); ptsBadge(); ptsFlush(); return p;
  }
  let ptsBusy = false;
  async function ptsFlush() {
    const a = accGet(); if (!a || ptsBusy) return; if (!(await ptsReady())) return;
    let o = ptsGet(); if (!o.q.length && o.srv && Date.now() - (o.srv.at || 0) < 6e5) return;
    ptsBusy = true; const send = o.q.slice(0, 60);
    try { const r = await accCall({ type: "pts", tok: a.tok, ev: send });
      if (r && r.ok) { o = ptsGet(); const sent = new Set(send.map(e => e.k)); o.q = o.q.filter(e => !sent.has(e.k)); o.srv = { tot: r.tot, wk: r.wk, rank: r.rank, n: r.n, hide: !!r.hide, at: Date.now() }; ptsSet(o); ptsBadge() }
      else if (r && r.err === "session") sessLost() } catch (e) { }
    ptsBusy = false; if (ptsGet().q.length) setTimeout(ptsFlush, 4000);
  }
  function ptsBadge() {
    window.dispatchEvent(new CustomEvent("sd-pts"));      // 24.12: баллы — в кабинете (cab.js), а не на кнопке в меню: там они закрывали букву ника
  }
  function ptsToast(p) {
    const e = document.createElement("div"); e.className = "spt-toast"; e.setAttribute("role", "status"); e.textContent = PTT[lang()].toast(p); document.body.appendChild(e);
    setTimeout(() => e.classList.add("on"), 20); setTimeout(() => { e.classList.remove("on"); setTimeout(() => e.remove(), 400) }, 2200);
  }
  /* таблица рейтинга: на странице «Нас много» и в кабинете */
  async function ptsBoard(el, short) {
    const t = PTT[lang()], a = accGet();
    el.innerHTML = `<p class="spt-mute">…</p>`;
    if (!(await ptsReady())) { el.innerHTML = `<p class="spt-mute">${t.soon}</p>`; return }
    let r = null; try { r = a ? await accCall({ type: "top", tok: a.tok }) : await (await fetch(ACC_EP + "?top=1")).json() } catch (e) { }
    const top = (r && r.top) || [], me = r && r.me;
    if (!top.length) { el.innerHTML = `<p class="spt-mute">${t.none}</p><p class="spt-mute small">${t.how}</p>`; return }
    const rows = (short ? top.slice(0, 5) : top).map((x, i) => `<tr class="${a && x.n === a.nick ? "me" : ""}"><td>${i < 3 ? ["🥇", "🥈", "🥉"][i] : i + 1}</td><td>${escH(x.n)}${a && x.n === a.nick ? ` <small>(${t.you})</small>` : ""}</td><td>${x.p}</td><td>${x.w || 0}</td></tr>`).join("");
    el.innerHTML = `<table class="spt-tab"><thead><tr><th>#</th><th></th><th>${t.all}</th><th>${t.week}</th></tr></thead><tbody>${rows}</tbody></table>` +
      (me && me.rank > (short ? 5 : top.length) ? `<p class="spt-me">${escH(a.nick)}: ${t.pl(me.p)} · ${t.rank(me.rank, me.n)}</p>` : "") + (short ? "" : `<p class="spt-mute small">${t.how}</p>`);
  }
  function ptsInit() {
    window.sitePts = { add: ptsAdd, total: ptsShow, board: ptsBoard, flush: ptsFlush };
    ptsBadge(); if (accGet()) ptsFlush();
    if (where().sec === "stats") { const m = document.querySelector("main"), s = document.createElement("section"); s.className = "sheet spt-sheet";
      s.innerHTML = `<h2>${PTT[lang()].board}</h2><div class="spt-board"></div>`; const after = m && m.querySelector(".nums, .num") ? m.querySelector(".num").parentElement : null;
      if (after && after.nextSibling) m.insertBefore(s, after.nextSibling); else if (m) m.appendChild(s); ptsBoard(s.querySelector(".spt-board")) }
  }
  /* ---- ✏️ Упражнения урока онлайн (3.12) ----
     Часть урока + check.json рядом (tools/lesson_check.py из «Ключей 1/2»; ответы зашифрованы XOR по адресу урока — от подглядывания).
     Вошедший ученик: у каждого упражнения с ответами кнопка «✏️ Онлайн» → пропуски становятся полями, [A / B] — кнопками выбора, квадраты — буквами;
     «Проверить» — верно / неверно, правильный ответ и пояснение из ключа; у длинных ответов — «Мой вариант тоже верный» (переводы бывают разными).
     Открытые упражнения (разминка, монолог, говорение) — пишешь и сравниваешь с образцом. Баллы — за первую проверку (sitePts).
     Панели «📚 Грамматика задания» сбоку больше нет (убрана 03.12 — лишняя).
     Ответы ученика — localStorage sd_lx_<урок> и облако lx_<урок> (Code.gs v12). Без входа — кнопка открывает вход. */
  const LXT = {
    uk: { go: "✏️ Онлайн", goT: "Виконати як тест прямо тут", need: "Увійди, щоб виконувати вправи уроку онлайн і перевіряти відповіді", check: "Перевірити", again: "Ще раз", cmp: "👀 Порівняти зі зразком",
          done: "✓ Готово", mine: "Мій варіант теж правильний", right: "Правильно:", sample: "Зразок:", ok: n => `Правильно ${n}`, pts: n => `+${n} ⭐`, empty: n => `Порожніх полів: ${n} — натисни ще раз, щоб перевірити`,
          gram: "📚 Граматика завдання", facets: "Грані правила", rule: "Правило", drill: "💪 Тренування", blitz: "⚡ Бліц", here: "У цьому завданні", case: "велика / мала літера", typo: "майже — описка", write: "Напиши відповідь…", saved: "збережено",
          close: "Закрити", next: "Далі →", res: (a, n) => `Правильно ${a} з ${n}`, bsub: "60 секунд: правильно чи з помилкою?", bstart: "Почати", bok: "Правильно ✓", bno: "Помилка ✗",
          key: "Ключ", keyT: "Відповіді до вправи — після домашки", keyNeed: "Увійди: ключі до вправ відкриваються зареєстрованим учням після домашки",
          lockT: "🔒 Ключі відкриються після домашки", lockP: "Відповіді та зразки до вправ цього уроку відкриються, щойно ти здаси домашку — усі розділи.", lockGo: "📝 До домашки",
          lockNo: "Домашку до цього уроку ще не опубліковано.", lockPart: "Домашку здано не повністю — доробиш усі розділи, і ключі відкриються.", lockShort: "🔒 відповіді — після домашки",
          xLock: "🔒 Додаткові вправи відкриються після домашки", xNeed: "Увійди — додаткові вправи відкриваються зареєстрованим учням після домашки", xP: "Додаткові вправи відкриються, щойно ти здаси домашку до цього уроку — усі розділи.",
          miss: "Помилки", none: "Без помилок! 🎉", bright: "речення правильне", bwrong: "тут помилка", table: "Шпаргалка", load: "Завантажую…", ent: "Перевірити",
          alt: "так теж правильно", altO: "інший порядок слів — теж правильно", fix: "Виправ:", miss1: "пропущено", extra: "зайве", order: "порядок слів" },
    ru: { go: "✏️ Онлайн", goT: "Выполнить как тест прямо здесь", need: "Войди, чтобы выполнять упражнения урока онлайн и проверять ответы", check: "Проверить", again: "Ещё раз", cmp: "👀 Сравнить с образцом",
          done: "✓ Готово", mine: "Мой вариант тоже верный", right: "Правильно:", sample: "Образец:", ok: n => `Верно ${n}`, pts: n => `+${n} ⭐`, empty: n => `Пустых полей: ${n} — нажми ещё раз, чтобы проверить`,
          gram: "📚 Грамматика задания", facets: "Грани правила", rule: "Правило", drill: "💪 Тренировка", blitz: "⚡ Блиц", here: "В этом задании", case: "большая / маленькая буква", typo: "почти — опечатка", write: "Напиши ответ…", saved: "сохранено",
          close: "Закрыть", next: "Дальше →", res: (a, n) => `Верно ${a} из ${n}`, bsub: "60 секунд: верно или с ошибкой?", bstart: "Начать", bok: "Верно ✓", bno: "Ошибка ✗",
          key: "Ключ", keyT: "Ответы к упражнению — после домашки", keyNeed: "Войди: ключи к упражнениям открываются зарегистрированным ученикам после домашки",
          lockT: "🔒 Ключи откроются после домашки", lockP: "Ответы и образцы к упражнениям этого урока откроются, как только ты сдашь домашку — все разделы.", lockGo: "📝 К домашке",
          lockNo: "Домашку к этому уроку ещё не опубликовали.", lockPart: "Домашка сдана не полностью — доделай все разделы, и ключи откроются.", lockShort: "🔒 ответы — после домашки",
          xLock: "🔒 Дополнительные упражнения откроются после домашки", xNeed: "Войди — дополнительные упражнения открываются зарегистрированным ученикам после домашки", xP: "Дополнительные упражнения откроются, как только ты сдашь домашку к этому уроку — все разделы.",
          miss: "Ошибки", none: "Без ошибок! 🎉", bright: "предложение верное", bwrong: "здесь ошибка", table: "Шпаргалка", load: "Загружаю…", ent: "Проверить",
          alt: "так тоже верно", altO: "другой порядок слов — тоже верно", fix: "Исправь:", miss1: "пропущено", extra: "лишнее", order: "порядок слов" } };
  const lxN = s => String(s || "").normalize("NFC").replace(/[„“”"«»‚‘]/g, "").replace(/[’`´]/g, "'").replace(/…|\.\.\./g, " ").replace(/\s+([,.!?;:])/g, "$1")
    .replace(/\s+/g, " ").trim().replace(/[.!?]+$/, "").trim();
  const lev = (a, b) => { if (Math.abs(a.length - b.length) > 2) return 9; const d = [...Array(b.length + 1).keys()];
    for (let i = 1; i <= a.length; i++) { let p = d[0]; d[0] = i; for (let j = 1; j <= b.length; j++) { const t = d[j]; d[j] = Math.min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] === b[j - 1] ? 0 : 1)); p = t } } return d[b.length] };
  function lxCmp(v, ans) {
    const a = lxN(v); if (!a) return "empty";
    const B = ans.filter(Boolean).map(lxN), ss = s => s.replace(/ß/g, "ss").replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue");
    if (B.includes(a) || B.some(b => ss(b) === ss(a) && /ss|ae|oe|ue/.test(a))) return "ok";
    if (B.some(b => b.toLowerCase() === a.toLowerCase())) return "case";
    if (B.some(b => b.length >= 6 && lev(a.toLowerCase(), b.toLowerCase()) === 1)) return "typo";
    return "bad";
  }
  function lxDec(d, slug) {           // XOR с потоком xorshift32 от FNV-1a(«sprich|<адрес>») — как keystream() в tools/lesson_check.py
    let x = 2166136261 >>> 0; for (const c of new TextEncoder().encode("sprich|" + slug)) x = Math.imul(x ^ c, 16777619) >>> 0;
    const b = Uint8Array.from(atob(d), c => c.charCodeAt(0));
    for (let i = 0; i < b.length; i++) { x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0; b[i] ^= x & 255 }
    return JSON.parse(new TextDecoder().decode(b));
  }
  let LX = null;
  async function lxInit() {
    if (document.querySelector(".page>.chap")) setTimeout(() => lxCkGet(), 1500);
    if (where().key !== "lpart" || !document.querySelector(".page>.chap")) return;
    const dir = location.pathname.replace(/[^/]*$/, ""), slug = dir.split("/").filter(Boolean).pop();
    const M = await jfetch(dir + "meta.json"); if (!M || !M.check) return;          // ответы есть только у уроков с check.json (meta.check)
    const raw = await jfetch(dir + "check.json"); if (!raw || !raw.d) return;
    let C; try { C = lxDec(raw.d, slug) } catch (e) { return }
    LX = { C, slug, st: jparse(LS("sd_lx_" + slug), {}) || {}, hw: M.hw ? lpBase(M.hw) : "", hwUrl: M.hw || "" };
    try { lxCollage() } catch (e) { }
    const a = accGet(); if (a) accData(["lx_" + slug]).then(d => { const cl = d && jparse(d["lx_" + slug], null);
      if (cl) { let ch = false; for (const k in cl) if (!LX.st[k] || (cl[k].at || 0) > (LX.st[k].at || 0)) { LX.st[k] = cl[k]; ch = true }
        if (ch) { LS("sd_lx_" + slug, JSON.stringify(LX.st)); document.querySelectorAll(".lx-on").forEach(ex => lxOpen(ex, true)); lxMarks() } } }).catch(() => { });
    document.querySelectorAll(".page>.ex").forEach(ex => {
      const num = ((ex.querySelector("h2 .num") || {}).textContent || "").trim(), E = C.ex[num]; if (!E) return;
      ex.dataset.lx = num;   // панель «Грамматика задания» убрана 03.12 по решению преподавателя (lxGram больше не вызывается)
      if (!E.a || (!E.a.length && E.m !== "open")) return;
      const h = ex.querySelector("h2"), t = LXT[lang()];
      // «✏️ Онлайн» (копия упражнения для выполнения на сайте) убрана 07.12 по решению преподавателя: у упражнений урока остаётся только «🔑 Ключ»
      h.insertAdjacentHTML("beforeend", `<button type="button" class="lx-key" title="${t.keyT}" aria-haspopup="dialog">${lxUnlocked() ? "🔑" : "🔒"} ${t.key}</button>`);
      h.querySelector(".lx-key").onclick = e => { if (!accGet()) return accOpen("login", t.keyNeed); lxKeys(ex, e.currentTarget) };
    });
    try { pkInit() } catch (e) { }
    try { document.dispatchEvent(new CustomEvent("lx:ready")) } catch (e) { }       // 12.12: 🎤 ответ голосом (play.js) берёт ключи отсюда
  }
  /* 12.12: ключи урока для 🎤 «Ответить голосом» (play.js, HANDOFF §72) — правило то же, что у «🔑 Ключ»: ответ и пояснение — после сданной домашки
     (или преподавателю), до неё — только ✓ / ✗ */
  window.siteLX = { ex: n => LX && LX.C && LX.C.ex ? LX.C.ex[n] || null : null, tl: () => (LX && LX.C && LX.C.tl) || "de", ready: () => !!LX, kg: () => (LX && LX.C && LX.C.kg) || [],
    unlocked: () => lxUnlocked(), teacher: () => mkIsT().catch(() => false), cmp: (v, a) => lxCmp(v, a), norm: s => lxN(s) };
  /* ---- ✅ Выбор [A / B] (12.12, просьба преподавателя): верный вариант — предложение зелёное, второй вариант пропадает;
     неверный — предложение красное, оба варианта остаются, пока ученик не нажмёт верный. Цвет считается из того, что нажато (класс .on слоя interact.py),
     поэтому одинаков у преподавателя и ученика во время видеоурока и переживает перестройку упражнения (↺, изменения собеседника).
     Ключ — check.json (как у 🔑 Ключ); до сданной домашки ответ не показывается, только зелёный / красный. */
  const pkV = s => String(s || "").toLowerCase().normalize("NFC").replace(/ß/g, "ss").replace(/[„“”"«»‚‘’'`´.,!?;:…()\[\]\-–—→]/g, " ").replace(/\s+/g, " ").trim();
  function pkKeys(ex, count) {                     // ответы по пунктам; «да · 2. нет» (два пункта в одной строке ключа) раскладываются
    const E = LX && LX.C && LX.C.ex && LX.C.ex[ex.dataset.lx]; if (!E || !Array.isArray(E.a) || !E.a.length) return null;
    let A = E.a.map(x => ({ a: String(x.a || ""), alt: x.alt || [] }));
    if (A.length < count && A.some(x => /\s·\s\d+\.\s/.test(x.a))) { const r = []; A.forEach(x => x.a.split(/\s·\s(?=\d+\.\s)/).forEach(y => r.push({ a: y.replace(/^\d+\.\s*/, ""), alt: [] }))); A = r }
    return A;
  }
  function pkRight(p, pk, k) {                     // номер верного варианта или -1, если по ключу не понять
    const opts = [...pk.querySelectorAll(".ia-opt")], O = opts.map(o => pkV(o.textContent)); if (opts.length < 2 || O.every((o, i) => o === String(i + 1))) return -1;
    const ans = []; [k.a].concat(k.alt).forEach(x => String(x || "").split(/\s+\/\s+/).forEach(y => { y = pkV(y.replace(/\([^)]*\)/g, "").replace(/\s\+R\b.*$/, "").replace(/⬆.*$/, "")); if (y) ans.push(y) }));
    if (!ans.length) return -1;
    /* 23.12 (преподаватель: «нет подсветки зелёной, когда правильный ответ», dtz6 1.7): варианты с буквами «a. … / b. … / c. …», а ключ — буква («b», «c ≈ …», «b — …») */
    const LT = opts.map(o => ((o.textContent || "").match(/^\s*([a-h])[.)]\s/i) || [])[1]).map(x => x && x.toLowerCase());
    if (LT.every(Boolean) && new Set(LT).size === LT.length) { const m = String(k.a || "").match(/^\s*([a-h])\s*(?:$|[.)≈—–:])/i), j = m ? LT.indexOf(m[1].toLowerCase()) : -1; if (j >= 0) return j }
    let hit = O.map((o, i) => ans.includes(o) ? i : -1).filter(i => i >= 0); if (hit.length === 1) return hit[0];
    const cl = p.cloneNode(true); cl.querySelectorAll(".n,button:not(.ia-opt),.lk-fr,.hint").forEach(x => x.remove());      // ключ — целое предложение
    const pc = cl.querySelector(".ia-pick"), whole = O.map((_, i) => { pc.textContent = opts[i].textContent; return pkV(cl.textContent) });
    hit = whole.map((w, i) => ans.includes(w) ? i : -1).filter(i => i >= 0); if (hit.length === 1) return hit[0];
    const has = (a, o) => (" " + a + " ").includes(" " + o + " ");
    hit = O.map((o, i) => ans.some(a => has(a, o)) && !O.some((q, j) => j !== i && q !== o && !has(o, q) && ans.some(a => has(a, q))) ? i : -1).filter(i => i >= 0);
    return hit.length === 1 ? hit[0] : -1;
  }
  function pkPaint(ex) {
    const it = ex.querySelector(".it"); if (!it) return;
    const ps = [...it.querySelectorAll(":scope>p")].filter(p => p.querySelector(".n")), K = pkKeys(ex, ps.length); if (!K) return;
    /* 24.12: .ex[data-late] — цвет только после ответа на все пункты (перемешанные темы: повторение блока); гирлянду итога рисует mind.js */
    if (ex.hasAttribute("data-late") && ps.some(p => p.querySelectorAll(".ia-pick").length === 1 && !p.querySelector(".ia-opt.on"))) { ps.forEach(p => { p.classList.remove("sd-pk-ok", "sd-pk-bad"); p.querySelectorAll(".sd-pk-solved").forEach(x => x.classList.remove("sd-pk-solved")) }); return }
    ps.forEach((p, i) => {
      const pk = p.querySelectorAll(".ia-pick"), num = parseInt((p.querySelector(".n") || {}).textContent, 10), k = K[(num > 0 ? num : i + 1) - 1];
      if (pk.length !== 1 || !k) return; const r = pkRight(p, pk[0], k); if (r < 0) return;
      const opts = [...pk[0].querySelectorAll(".ia-opt")], on = opts.findIndex(o => o.classList.contains("on"));
      p.classList.toggle("sd-pk-ok", on === r); p.classList.toggle("sd-pk-bad", on >= 0 && on !== r); p.classList.add("sd-pk");
      if (on === r && !pk[0].classList.contains("sd-pk-solved")) pk[0].style.setProperty("--pkfs", getComputedStyle(pk[0]).fontSize);
      pk[0].classList.toggle("sd-pk-solved", on === r);
    });
  }
  /* 14.12 (вечер): выбор [A / B] — без квадратных скобок и косой черты: варианты — сегментами одной «капсулы» (site.css .ia-seg); текст скобок остаётся в <i> (для печати и ключа) */
  function pkSeg(root) {
    (root || document).querySelectorAll(".ia-pick:not(.ia-seg)").forEach(w => { [...w.childNodes].forEach(n => { if (n.nodeType === 3 && /^\s*[\[\]]\s*$/.test(n.data)) { const i = document.createElement("i"); i.className = "ia-brk"; i.textContent = n.data; n.replaceWith(i) } }); w.classList.add("ia-seg") });
  }
  function pkSegInit() { const pg = document.querySelector(".page"); if (!pg) return; pkSeg(pg);
    try { let t = 0; new MutationObserver(ms => { if (!ms.some(m => [...m.addedNodes].some(n => n.nodeType === 1 && (n.matches(".ia-pick") || n.querySelector && n.querySelector(".ia-pick:not(.ia-seg)"))))) return; clearTimeout(t); t = setTimeout(() => pkSeg(pg), 0) }).observe(pg, { childList: true, subtree: true }) } catch (e) { }
    document.addEventListener("ia:ready", () => pkSeg(pg)) }
  function pkInit() {
    pkSegInit();
    document.querySelectorAll(".page>.ex[data-lx]").forEach(ex => {
      if (!ex.querySelector(".it .ia-pick")) return; const go = () => { clearTimeout(ex._pkT); ex._pkT = setTimeout(() => pkPaint(ex), 0) };
      ex.addEventListener("click", e => { if (e.target.closest(".ia-opt")) go() });
      try { new MutationObserver(ms => { if (ms.some(m => m.type === "childList" ? [...m.addedNodes].some(n => n.nodeType === 1 && !/lk-fr|lk-stk/.test(n.getAttribute("class") || "")) : m.target.classList && m.target.classList.contains("ia-opt"))) go() })
        .observe(ex, { childList: true, subtree: true, attributes: true, attributeFilter: ["class"] }) } catch (e) { }
      go();
    });
    document.addEventListener("ia:ready", () => document.querySelectorAll(".page>.ex[data-lx]").forEach(pkPaint));
  }
  /* панель «Грамматика задания» */
  function lxGram(ex, E) {
    const ids = [...new Set((E.gram || []).concat(E.a ? E.a.map(i => i.g).filter(Boolean) : []))].filter(g => LX.C.G && LX.C.G[g]); if (!ids.length) return;
    const t = LXT[lang()], l = lang(), b = (k, g, txt, c) => `<button type="button" class="lx-gb${c ? " " + c : ""}" data-gp="${k}" data-g="${g}" aria-haspopup="dialog">${txt}</button>`;
    const html = `<div class="lx-gram" data-ex="${escH(ex.dataset.lx)}"><b class="lx-gh">${t.gram}</b>` + ids.map(g => { const G = LX.C.G[g];
      return `<div class="lx-gt">${b("rule", g, escH(G[l] || G.t), "lx-gn")} <small>${escH(G.t)} · ${G.lv}</small>` +
        (G.f && G.f.length ? `<div>${b("facets", g, `▸ ${t.facets} · ${G.f.length}`, "lx-fs")}</div>` : "") +
        `<div class="lx-gl">${b("rule", g, "📖 " + t.rule)}${b("drill", g, t.drill)}${b("blitz", g, t.blitz)}</div></div>` }).join("") +
      (E.fac ? b("here", "", "▸ " + t.here, "lx-fac") : "") + `</div>`;
    const side = ex.querySelector(":scope>.side");
    if (side) side.insertAdjacentHTML("beforeend", html); else ex.insertAdjacentHTML("beforeend", html);
  }
  /* пункты упражнения на странице: номер → поля (пропуски), выбор [A / B], квадраты сопоставления */
  function lxSlots(ex) {
    const body = ex.querySelector("h2").nextElementSibling, S = {};
    const add = (k, el) => (S[k] = S[k] || { gaps: [], p: null }).gaps.push(el);
    if (ex.querySelector(".match")) { ex.querySelectorAll(".match .cb").forEach((c, i) => add(i + 1, c)); return S }
    const rd = body.querySelector(".reading");
    if (rd && rd.querySelector(".sn")) { let k = 0; rd.querySelectorAll(".sn,.gap").forEach(e => { if (e.classList.contains("sn")) k = parseInt(e.textContent.replace(/\D/g, "")) || k; else if (k) add(k, e) }); return S }
    body.querySelectorAll(".it p, .it li").forEach(p => { const n = p.querySelector(".n"); const k = n ? parseInt(n.textContent) : 0; if (!k) return;
      S[k] = S[k] || { gaps: [], p }; S[k].p = p; p.querySelectorAll(".gap").forEach(g => S[k].gaps.push(g)) });
    if (!Object.keys(S).length) { const gs = body.querySelectorAll(".it .gap"); if (gs.length) S[1] = { gaps: [...gs], p: null, all: true } }
    return S;
  }
  function lxInput(g, exp, ph) {
    const long = g.classList.contains("l") || (exp || "").split(" ").length > 3, i = document.createElement(long ? "textarea" : "input");
    i.className = "lx-in" + (long ? " l" : g.classList.contains("s") ? " s" : ""); if (long) i.rows = 1; else i.type = "text";
    i.setAttribute("spellcheck", "false"); i.setAttribute("autocomplete", "off"); i.setAttribute("autocapitalize", "off"); i.placeholder = ph || "";
    if (!long && exp) i.style.width = Math.max(5, Math.min(22, exp.length + 3)) + "ch";
    if (long) i.addEventListener("input", () => { i.style.height = "auto"; i.style.height = i.scrollHeight + 2 + "px" });
    g.replaceWith(i); i._gap = g; return i;
  }
  function lxOpen(ex, quiet) {
    if (ex.classList.contains("lx-on")) { if (quiet) lxRestore(ex); return }
    const num = ex.dataset.lx, E = LX.C.ex[num], t = LXT[lang()], S = lxSlots(ex), F = [];
    ex.classList.add("lx-on"); const btn = ex.querySelector(".lx-go"); if (btn) btn.hidden = true;
    if (E.m === "match") Object.keys(S).forEach(k => { const c = S[k].gaps[0], i = document.createElement("input"); i.className = "lx-in cb1"; i.maxLength = 1; i.setAttribute("autocomplete", "off");
      c.replaceWith(i); i._gap = c; F.push({ k: +k, el: [i], a: E.a[k - 1] }) });
    else if (E.m === "text" || (E.m === "open" && Object.keys(S).length === 1 && S[1] && S[1].all)) {
      const gs = S[1] ? S[1].gaps : []; const ta = document.createElement("textarea"); ta.className = "lx-in l big"; ta.rows = 5; ta.placeholder = t.write;
      if (gs.length) { gs[0].replaceWith(ta); gs.slice(1).forEach(g => g.hidden = true); ta._gap = gs[0]; ta._rest = gs.slice(1) } else ex.querySelector("h2").nextElementSibling.appendChild(ta);
      F.push({ k: 1, el: [ta], a: E.a[0] || null, whole: true });
    } else {
      const keys = Object.keys(S).map(Number).sort((a, b) => a - b);
      if (E.m === "open" && !keys.length) { const ta = document.createElement("textarea"); ta.className = "lx-in l big"; ta.rows = 4; ta.placeholder = t.write; ex.querySelector("h2").nextElementSibling.appendChild(ta); F.push({ k: 1, el: [ta], a: null, whole: true }) }
      keys.forEach(k => { const s = S[k], a = E.m === "open" ? (E.a.length === keys.length ? E.a[k - 1] : null) : E.a[k - 1]; if (E.m !== "open" && !a) return;
        const parts = a && /…/.test(a.a) && s.gaps.length >= 2 ? a.a.split(/\s*…\s*/) : null, el = [];
        const br = !s.gaps.length && s.p && E.m !== "open" ? [...s.p.childNodes].find(n => n.nodeType === 3 && /\[[^\]]*\/[^\]]*\]/.test(n.data)) : null;
        const bp = E.m === "items" && !br && s.p && s.gaps.length <= 1 && a && a.a && a.a.split(" ").length >= 3 ? lxBrickParts(s.p) : null;
        if (bp) { el.push(lxBrick(ex, s.p, bp, s.gaps[0])); F.push({ k, el, a, p: s.p, brick: true }); return }
        if (br) {                       // [Nächsten / Letzten] → кнопки
          const m = br.data.match(/\[([^\]]*\/[^\]]*)\]/), opts = m[1].split(/\s*\/\s*/), wrap = document.createElement("span"); wrap.className = "lx-pick";
          wrap.innerHTML = opts.map(o => `<button type="button" class="lx-opt">${escH(o.trim())}</button>`).join("<i>/</i>");
          const after = br.splitText(m.index); after.data = after.data.slice(m[0].length); br.parentNode.insertBefore(wrap, after); wrap._txt = m[0];
          wrap.querySelectorAll(".lx-opt").forEach(b => b.onclick = () => { if (wrap.classList.contains("done")) return; wrap.querySelectorAll(".lx-opt").forEach(x => x.classList.toggle("on", x === b)); lxSave(ex) });
          el.push(wrap);
        } else if (s.gaps.length) {
          s.gaps.forEach((g, j) => { if (parts && j < parts.length) el.push(lxInput(g, parts[j])); else if (!parts && j === 0) el.push(lxInput(g, a && a.a, E.m === "open" ? t.write : "")); else g.hidden = true });
        } else if (s.p) { const g = document.createElement("span"); g.className = "gap l"; s.p.appendChild(document.createTextNode(" ")); s.p.appendChild(g); el.push(lxInput(g, a && a.a, t.write)) }
        if (el.length) F.push({ k, el, a, parts, p: s.p });
      });
    }
    ex._lx = F;
    if (E.m === "match") lxMatch(ex, F);
    const bar = document.createElement("div"); bar.className = "lx-bar";
    bar.innerHTML = E.m === "open" || E.m === "text" ? `<button type="button" class="lx-chk">${E.a && E.a.length ? t.cmp : t.done}</button><button type="button" class="lx-re">${t.again}</button><span class="lx-sc" role="status"></span>`
      : `<button type="button" class="lx-chk">${t.check}</button><button type="button" class="lx-re">${t.again}</button><span class="lx-sc" role="status"></span>`;
    (ex.querySelector(":scope>div:not(.side):not(.lk-fr):not(.lx-gram)") || ex).appendChild(bar);
    bar.querySelector(".lx-chk").onclick = () => lxCheck(ex);
    bar.querySelector(".lx-re").onclick = () => { delete LX.st[num].r; delete LX.st[num].v; lxStore(); lxClose(ex); lxOpen(ex) };
    ex.addEventListener("input", () => lxSave(ex));
    lxRestore(ex);
    if (!quiet) { const f = ex.querySelector(".lx-in,.lx-opt"); if (f && matchMedia("(pointer:fine)").matches) f.focus() }
  }
  function lxClose(ex) {      // вернуть страницу как была
    (ex._lx || []).forEach(f => f.el.forEach(e => { if (e.classList.contains("lx-pick")) e.replaceWith(document.createTextNode(e._txt)); else if (e._gap) { e.replaceWith(e._gap); (e._rest || []).forEach(g => g.hidden = false) } else e.remove() }));
    ex.querySelectorAll(".gap[hidden]").forEach(g => g.hidden = false);
    ex.querySelectorAll(".lx-bk,.lx-lines,.lx-ihint").forEach(e => e.remove()); ex.querySelectorAll(".lx-bksrc").forEach(e => e.replaceWith(...e.childNodes));
    ex.querySelectorAll(".lx-ml,.lx-mr").forEach(c => { c.classList.remove("lx-ml", "lx-mr", "on", "linked"); ["tabindex", "role", "data-mi", "data-mj"].forEach(a => c.removeAttribute(a)) });
    ex.querySelectorAll(".lx-mline").forEach(m => m.classList.remove("lx-mline")); if (ex._mlRo) ex._mlRo.disconnect(); ex._mlDraw = ex._mlRo = null;
    ex.querySelectorAll(".lx-bar,.lx-fix,.lx-mine,.lx-smp,.lx-lock").forEach(e => e.remove()); ex.classList.remove("lx-on", "lx-checked"); ex._lx = null;
    const b = ex.querySelector(".lx-go"); if (b) b.hidden = false;
  }
  const lxVal = e => e.classList.contains("lx-pick") ? ((e.querySelector(".lx-opt.on") || {}).textContent || "") : e.value;
  function lxStore() { LS("sd_lx_" + LX.slug, JSON.stringify(LX.st)); if (accGet() && !LX.arch) accPut("lx_" + LX.slug, LX.st) }
  let lxT = 0;
  function lxSave(ex) {
    const num = ex.dataset.lx, s = LX.st[num] = LX.st[num] || {}; s.v = (ex._lx || []).map(f => f.el.map(lxVal)); s.at = Date.now();
    clearTimeout(lxT); lxT = setTimeout(lxStore, 1200);
  }
  function lxRestore(ex) {
    const s = LX.st[ex.dataset.lx]; if (!s || !s.v || !ex._lx) return;
    ex._lx.forEach((f, i) => (s.v[i] || []).forEach((v, j) => { const e = f.el[j]; if (!e) return;
      if (e.classList.contains("lx-pick")) e.querySelectorAll(".lx-opt").forEach(b => b.classList.toggle("on", b.textContent === v)); else e.value = v; if (e.tagName === "TEXTAREA") e.dispatchEvent(new Event("input")) }));
    ex.querySelectorAll(".lx-bk").forEach(w => w._sync && w._sync()); if (ex._mlDraw) ex._mlDraw();
    if (s.r) lxCheck(ex, true);
  }
  /* 12.12 (HANDOFF §76): сначала — как раньше, ответы из ключа урока (a + alt); если ответ-предложение с ними не совпал — Sprich-Kern (sdcheck.js, как у 🎤):
     равноценные варианты ключа (Вы → ihr / Sie, без dass, второй одинаковый глагол можно опустить), порядок слов — разборщик parse.js; ошибки — по словам, подсказка — только там. */
  const lxScript = (src, name) => new Promise(res => { if (window[name]) return res(window[name]);
    const sc = document.createElement("script"); sc.src = BASE + src; sc.onload = () => res(window[name] || null); sc.onerror = () => res(null); document.head.appendChild(sc) });
  let lxCkP = null, lxPrP = null;
  const lxCkGet = () => lxCkP || (lxCkP = lxScript("sdcheck.js?v=5", "sdCheck")), lxPrGet = () => lxPrP || (lxPrP = lxScript("parse.js?v=2", "sdParse"));
  const lxAns = a => { const o = []; a.forEach(x => String(x || "").split(/\s+\/\s+/).forEach(y => { y = y.replace(/\([^)]*\)/g, "").replace(/\s\+R\b.*$/, "").replace(/⬆.*$/, "").trim(); if (y) o.push(y) })); return o };
  const lxSrc = f => { const p = f.p; if (!p) return ""; let s = ""; for (const nd of p.childNodes) { if (nd.nodeType === 1 && (nd.tagName === "BR" || nd.matches(".lx-in,textarea,input"))) break; s += nd.textContent || "" } return s };
  async function lxPrep(ex) {
    ex._ck = {}; const E = LX && LX.C.ex[ex.dataset.lx]; if (!E || E.m === "open" || E.m === "text") return;
    const C = await Promise.race([lxCkGet(), new Promise(z => setTimeout(z, 3000))]); if (!C) return;
    const jobs = [];
    (ex._lx || []).forEach((f, i) => {
      if (f.parts || f.brick || !f.a || !f.a.a || f.el.some(e => e.classList.contains("lx-pick"))) return;
      const alts = [f.a.a].concat(f.a.alt || []), A = lxAns(alts); if (!A.length || A[0].split(/\s+/).length < 3) return;
      const v = f.el.map(lxVal).join(" ").trim(), r0 = v ? lxCmp(v, alts) : "empty"; if (r0 !== "bad" && r0 !== "typo") return;   // ключ урока принял — Sprich-Kern не нужен
      const r = C.cmp(v, A, { tl: LX.C.tl || "de", voice: false, src: lxSrc(f) }); if (r.res === "open") return;
      if (r0 === "typo" && !r.toks.some(x => x.st === "near" && x.why === "end")) return;           // настоящая опечатка — как раньше; окончание — это грамматика, не опечатка
      ex._ck[i] = r; if (r.pend) jobs.push(lxPrGet().then(P => C.order(r, P)).then(q => { ex._ck[i] = q }).catch(() => { }));
    });
    await Promise.all(jobs);
  }
  const lxNoteFits = (n, r) => { const N = String(n).toLowerCase().match(/[a-zäöüß]{2,}/g) || [], W = [];
    (r.fixes || []).forEach(f => { if (f.from) W.push(f.from); if (f.to) W.push(f.to) }); (r.toks || []).forEach(x => { if (x.st === "mv") W.push(x.o) });
    return W.map(w => w.toLowerCase()).some(w => N.some(z => z === w || (z.length >= 3 && w.startsWith(z)) || (w.length >= 3 && z.startsWith(w)))) };
  function lxCkHtml(r, U, f, t) {
    let h = `<span class="lx-ck">${window.sdCheck.html(r, escH)}</span>`;
    if (U) { const fx = (r.fixes || []).slice(0, 4).map(x => x.why === "miss" ? `<b>＋ ${escH(x.to)}</b> <i>(${t.miss1})</i>` : x.why === "extra" ? `<s>${escH(x.from)}</s> <i>(${t.extra})</i>` : `${escH(x.from)} → <b>${escH(x.to)}</b>`);
      if ((r.toks || []).some(x => x.st === "mv")) fx.push(`<i>${t.order}</i>`);
      if (fx.length) h += ` <span class="lx-ckf">${t.fix} ${fx.join(" · ")}</span>`;
      h += ` <span class="lx-ckr"><b>${t.right}</b> <span lang="${LX.C.tl}">${escH(r.best || f.a.a)}</span></span>`;
      if (f.a.n && lxNoteFits(f.a.n, r)) h += ` <i>${escH(f.a.n)}</i>` }
    return h;
  }
  let lxRun = 0;
  async function lxCheck(ex, replay) {
    const my = ++lxRun; ex._ckRun = my;
    try { await lxPrep(ex) } catch (e) { ex._ck = {} }
    if (ex._ckRun !== my || !ex._lx) return;
    lxCheck0(ex, replay);
  }
  function lxCheck0(ex, replay) {
    const num = ex.dataset.lx, E = LX.C.ex[num], t = LXT[lang()], F = ex._lx || [], s = LX.st[num] = LX.st[num] || {}, U = LX.arch ? !!E.u : lxUnlocked();
    ex.querySelectorAll(".lx-fix,.lx-mine,.lx-smp,.lx-lock").forEach(e => e.remove());
    const lockNote = () => { if (!U && !LX.arch) ex.querySelector(".lx-bar").insertAdjacentHTML("afterend", lxLockHtml(true)) };
    const sc = ex.querySelector(".lx-sc");
    if (E.m === "open" || E.m === "text") {
      let pts = 0;
      F.forEach(f => { const v = f.el.map(lxVal).join(" ").trim(); if (v.split(/\s+/).length >= 3) pts++;
        if (U && f.a && f.a.a) f.el[f.el.length - 1].insertAdjacentHTML("afterend", `<div class="lx-smp"><b>${t.sample}</b> <span lang="${LX.C.tl}">${escH(f.a.a)}</span></div>`) });
      if (U && E.a && E.a.length && !F.some(f => f.a)) ex.querySelector(".lx-bar").insertAdjacentHTML("beforebegin", `<div class="lx-smp"><b>${t.sample}</b> ${E.a.map(a => `<span lang="${LX.C.tl}">${escH(a.a)}</span>`).join("<br>")}</div>`);
      if (E.m === "text") pts = F.some(f => f.el.map(lxVal).join(" ").split(/\s+/).length >= 8) ? 4 : 0;
      ex.classList.add("lx-checked"); if (!replay) { s.r = 1; lxSave(ex); lxStore(); if (pts && !s.p) { s.p = Math.min(pts, 8); lxStore(); ptsAdd(`lx:${LX.slug}:${num}`, s.p, document.title) } }
      sc.textContent = s.p ? t.pts(s.p) : ""; lockNote(); lxRefresh(); return;
    }
    const empty = F.filter(f => f.el.some(e => !lxVal(e).trim())).length;
    if (!replay && empty && !ex._warned) { ex._warned = 1; sc.textContent = t.empty(empty); return } ex._warned = 0;
    let ok = 0;
    F.forEach((f, i) => {
      const exp = f.parts ? f.parts : [f.a.a], alts = f.parts ? null : [f.a.a].concat(f.a.alt || []);
      let res = "ok";
      if (f.parts) f.el.forEach((e, j) => { const r = lxCmp(lxVal(e), [exp[j]]); e.classList.toggle("ok", r !== "bad" && r !== "empty"); e.classList.toggle("bad", r === "bad" || r === "empty"); if (r === "bad" || r === "empty") res = "bad"; else if (r !== "ok" && res === "ok") res = r });
      else { const v = f.el.map(lxVal).join(" … "); res = f.brick ? lxBkCmp(v, alts) : lxCmp(v, alts); if (f.el.length > 1 && res === "bad") res = lxCmp(f.el.map(lxVal).join(" "), alts);
        const ck = (res === "bad" || res === "typo") && ex._ck ? ex._ck[i] : null;
        if (ck && res === "typo") res = "bad";                                                      // «опечатка» в окончании (euren → eurem) — ошибка, отмечается жёлтым
        else if (ck && ck.res === "ok") res = "alt";
        else if (ck && ck.res === "near" && ck.toks.every(x => x.st === "ok" || (x.st === "near" && x.why === "typo")) && !(ck.miss || []).length) res = "typo";
        if (ck) f._ck = ck; else f._ck = null;
        if ((s.mine || []).includes(i) && res === "bad") res = "mine";
        f.el.forEach(e => { e.classList.toggle("ok", res !== "bad" && res !== "empty"); e.classList.toggle("bad", res === "bad" || res === "empty");
          if (e.classList.contains("lx-pick")) e.querySelectorAll(".lx-opt").forEach(o => { const good = alts.some(x => lxN(x) === lxN(o.textContent)); o.classList.toggle("right", good && (U || o.classList.contains("on"))); o.classList.toggle("wrong", o.classList.contains("on") && !good) }) }) }
      if (res !== "bad" && res !== "empty") ok++;
      const last = f.el[f.el.length - 1], g = f.a.g && LX.C.G && LX.C.G[f.a.g];
      const ckR = !f.parts && f._ck;
      const why = res === "alt" ? `${ckR && ckR.order === 1 ? t.altO : t.alt}` + (U && ckR && ckR.best && lxN(ckR.best) !== lxN(f.a.a) ? `: <span lang="${LX.C.tl}">${escH(ckR.best)}</span>` : "") :
        ckR && res === "bad" ? lxCkHtml(ckR, U, f, t) + (g ? ` <button type="button" class="lx-gb lx-fixg" data-gp="drill" data-g="${f.a.g}" aria-haspopup="dialog">💪 ${escH(g[lang()] || g.t)}</button>` : "") :
        !U ? (res === "case" ? t.case : res === "typo" ? t.typo : "") + (g && (res === "bad" || res === "empty") ? ` <button type="button" class="lx-gb lx-fixg" data-gp="drill" data-g="${f.a.g}" aria-haspopup="dialog">💪 ${escH(g[lang()] || g.t)}</button>` : "") :
        (res === "bad" || res === "empty" ? `<b>${t.right}</b> <span lang="${LX.C.tl}">${escH(f.parts ? f.a.a : f.a.a)}</span>` : res === "case" ? t.case : res === "typo" ? `${t.typo}: <span lang="${LX.C.tl}">${escH(f.a.a)}</span>` : "") +
        (f.a.n && res !== "ok" && res !== "mine" ? ` <i>${escH(f.a.n)}</i>` : "") + (g && (res === "bad" || res === "empty") ? ` <button type="button" class="lx-gb lx-fixg" data-gp="drill" data-g="${f.a.g}" aria-haspopup="dialog">💪 ${escH(g[lang()] || g.t)}</button>` : "");
      const at = f.p && !(last.tagName === "TEXTAREA") ? f.p.lastChild : last;          // пояснение — в конце пункта, не посреди предложения
      if (why) at.after(Object.assign(document.createElement("span"), { className: "lx-fix f-" + res, innerHTML: why }));
      if (res === "bad" && f.a.a.split(" ").length >= 4) { const b = document.createElement("button"); b.type = "button"; b.className = "lx-mine"; b.textContent = t.mine;
        b.onclick = () => { s.mine = [...new Set((s.mine || []).concat(i))]; lxStore(); lxCheck(ex, true) }; (why ? at.nextSibling : at).after(b) }
    });
    ex.querySelectorAll(".lx-pick").forEach(w => w.classList.add("done"));
    ex.classList.add("lx-checked");
    if (!replay) { s.r = 1; s.ok = ok; s.n = F.length; lxSave(ex); if (s.p == null) { s.p = ok + (ok === F.length && F.length >= 3 ? 2 : 0); lxStore(); if (s.p) ptsAdd(`lx:${LX.slug}:${num}`, s.p, document.title) } else lxStore() }
    ex.querySelectorAll(".lx-bk").forEach(w => w._mark && w._mark()); if (ex._mlDraw) ex._mlDraw();
    sc.textContent = `${t.ok(`${ok} / ${F.length}`)}${s.p ? " · " + t.pts(s.p) : ""}`; lockNote(); lxRefresh();
  }

  /* ---- 📦 Архив упражнений (11.12, вместо «Школы», просьба преподавателя): упражнения выложенных уроков с проверкой.
     Данные — archive/index.json и archive/x/<урок>.json (tools/archive_build.py), ответы — check.json урока (lxDec).
     «За темой слів»: тема → лексика урока и грамматика того же урока (в ней слова этой темы); «За граматикою»: тема Грамматики → упражнения всех уроков.
     Проверка — та же, что «✏️ Онлайн» (lxOpen / lxCheck, LX.arch): верный ответ видно у уроков старше 14 дней, у новых — только ✓ / ✗. ---- */
  const ART = {
    uk: { de: "🇩🇪 Німецька", en: "🇬🇧 Англійська", all: "Усі", th: "🔤 За темою слів", gr: "🧩 За граматикою", lead: "Вправи з уроків з перевіркою. Обери тему слів — і граматику з того самого уроку, або одразу тему граматики.",
          lex: "Слова", gall: "Уся граматика уроку", back: "← Назад", more: "Показати ще", ex: n => `${n} впр.`, lsn: n => n === 1 ? "1 урок" : `${n} уроки`, load: "Завантажую…", none: "Тут поки порожньо — вправи з’являться, щойно вийдуть уроки цього рівня.",
          from: "з уроку", wl: "Слова теми", fail: "Не вдалося завантажити архів — онови сторінку.", gsub: "граматика уроку", pick: "Що тренуємо?", nolev: "без рівня",
          rl: "📌 Таблиці правил", rlead: "Таблиці з «📌 Правило уроку»: обери тему граматики або знайди її за назвою.", find: "Пошук: тема граматики або назва таблиці…",
          tb: n => `${n} табл.`, rules: "📌 Таблиці правила", other: "Інші таблиці", exs: n => `🧩 Вправи на цю тему (${n})`, nofind: "Нічого не знайдено — спробуй іншу назву.",
          open: "відкрити урок", rnone: "Таблиць правил тут поки немає — вони з’являються з уроками, де правило дано таблицями." },
    ru: { de: "🇩🇪 Немецкий", en: "🇬🇧 Английский", all: "Все", th: "🔤 По теме слов", gr: "🧩 По грамматике", lead: "Упражнения из уроков с проверкой. Выбери тему слов — и грамматику из того же урока, или сразу тему грамматики.",
          lex: "Слова", gall: "Вся грамматика урока", back: "← Назад", more: "Показать ещё", ex: n => `${n} упр.`, lsn: n => n === 1 ? "1 урок" : `${n} урока`, load: "Загружаю…", none: "Здесь пока пусто — упражнения появятся, как только выйдут уроки этого уровня.",
          from: "из урока", wl: "Слова темы", fail: "Не удалось загрузить архив — обнови страницу.", gsub: "грамматика урока", pick: "Что тренируем?", nolev: "без уровня",
          rl: "📌 Таблицы правил", rlead: "Таблицы из «📌 Правило урока»: выбери тему грамматики или найди её по названию.", find: "Поиск: тема грамматики или название таблицы…",
          tb: n => `${n} табл.`, rules: "📌 Таблицы правила", other: "Другие таблицы", exs: n => `🧩 Упражнения на эту тему (${n})`, nofind: "Ничего не найдено — попробуй другое название.",
          open: "открыть урок", rnone: "Таблиц правил здесь пока нет — они появляются с уроками, где правило дано таблицами." } };
  const AR_LV = ["Starter", "A1", "A2", "B1", "B2", "C1", "C2"];
  const arLv = l => { const m = String(l.lv || l.st || "").match(/Starter|[ABC][12]/i); return m ? (m[0].length > 2 ? "Starter" : m[0].toUpperCase()) : "" };
  let AR = null;
  async function arInit() {
    if (where().key !== "arch") return;
    const root = document.getElementById("arx"); if (!root) return;
    root.innerHTML = `<p class="arx-wait">${ART[lang()].load}</p>`;
    const [I, R0, GT] = await Promise.all([jfetch("archive/index.json"), jfetch("archive/rules.json"), jfetch("archive/gram.json")]);
    if (!I || !I.L) { root.innerHTML = `<p class="arx-wait">${ART[lang()].fail}</p>`; return }
    const R = R0 && R0.L ? R0 : { L: [], G: {} };                       // 📌 таблицы правил уроков (tools/archive_build.py → archive/rules.json)
    const tls = [...new Set(I.L.map(l => l.tl).concat(R.L.map(l => l.tl)))], m0 = LS("sd_ar_m");
    AR = { I, R, tls, tl: tls.includes(LS("sd_ar_tl")) ? LS("sd_ar_tl") : tls[0], lv: LS("sd_ar_lv") || "", m: ["gr", "rl"].includes(m0) ? m0 : "th", sel: null, k: "lex", n: 8, X: {}, C: {}, req: 0, q: "", GT: GT || {}, pg: 0 };
    const U = new URLSearchParams(location.search), X = U.get("x");
    if (tls.includes(U.get("tl"))) AR.tl = U.get("tl"); if (U.has("lv")) AR.lv = U.get("lv") || "";
    LX = { C: { tl: AR.tl, ex: {}, G: {} }, slug: "arch", st: jparse(LS("sd_lx_arch"), {}) || {}, arch: true, hw: "", hwUrl: "" };
    if (X) return arSet(X, +U.get("o") || 0);
    try { const ss = JSON.parse(sessionStorage.getItem("sd_ar_sel") || "null"); if (ss && ss.tl === AR.tl) { AR.sel = ss.sel || null; AR.pg = ss.pg || 0; if (ss.m) AR.m = ss.m } } catch (e) { }
    root.onclick = arClick;
    root.oninput = ev => { if (!ev.target.classList.contains("arx-find")) return; AR.q = ev.target.value; arGrid() };
    const go = () => { arShow(); addEventListener("resize", () => { clearTimeout(arShow._t); arShow._t = setTimeout(arShow, 120) }) };
    hold("ring"); const go1 = () => { try { go() } finally { rel("ring") } };      // 14.12: страницу показываем, когда круг собран
    if (window.SDR) go1(); else { const r = document.createElement("script"); r.src = BASE + "ring.js?v=8"; r.onload = r.onerror = go1; document.body.appendChild(r) }
  }
  function arLessons() { return AR.I.L.filter(l => l.tl === AR.tl && (!AR.lv || arLv(l) === AR.lv)) }
  /* ---- 📌 Таблицы правил (12.12, просьба преподавателя): памятки-таблицы «📌 Правило урока» всех навыков (div.rule, table.rt) — по теме грамматики.
     Вкладка «📌 Таблицы правил» (поиск по названию темы и подписи таблицы), таблицы над упражнениями темы грамматики и чип «📌» у темы слов. ---- */
  const arG = () => Object.assign({}, (AR.R.G || {})[AR.tl] || {}, (AR.I.G || {})[AR.tl] || {});
  function arRules(f) {                                                   // [[урок, памятка]] текущего языка и уровня, новые сверху
    const out = []; AR.R.L.filter(l => l.tl === AR.tl && (!AR.lv || arLv(l) === AR.lv)).forEach(l => l.R.forEach(r => { if (!f || f(l, r)) out.push([l, r]) }));
    return out.sort((a, b) => (b[0].d || "").localeCompare(a[0].d || ""));
  }
  function arRulesHtml(P) {
    const t = ART[lang()];
    return P.map(([L, r]) => `<p class="arx-src"><b lang="${AR.tl}">${escH(L.th)}</b> · ${escH(arLv(L) || "")} · ${escH((L.d || "").split("-").reverse().join("."))} · ` +
      `<a href="lessons/${encodeURIComponent(L.s)}/part${r.p}.html">${t.open} →</a></p><div class="arx-rule" lang="${escH(L.l1 || "ru")}">${r.h}</div>`).join("");
  }
  const arNorm = s => String(s || "").toLowerCase().replace(/ё/g, "е").replace(/[äöüß]/g, c => ({ ä: "a", ö: "o", ü: "u", ß: "ss" })[c]);
  function arGrid() {                                                     // сетка тем «🧩 По грамматике» / «📌 Таблицы правил» с поиском
    const box = document.getElementById("arxg"); if (!box) return;
    const t = ART[lang()], l = lang(), G = arG(), Ls = arLessons(), q = arNorm(AR.q).trim(), cnt = {}, tb = {}, caps = {};
    if (AR.m === "gr") { Ls.forEach(x => x.x.forEach(e => { if (e[1] === "gram") e[3].forEach(g => cnt[g] = (cnt[g] || 0) + 1) })); arGTopics().forEach(o => { if (!(o.id in cnt)) cnt[o.id] = 0; if (!G[o.id]) G[o.id] = { ru: o.name, uk: o.name, t: o.t, lv: o.lv } }) }
    arRules().forEach(([, r]) => (r.g.length ? r.g : ["_"]).forEach(g => { tb[g] = (tb[g] || 0) + r.n; (caps[g] = caps[g] || []).push(...r.c) }));
    const src = AR.m === "gr" ? cnt : tb;
    const hit = g => !q || (g === "_" ? arNorm(t.other) : arNorm([G[g][l], G[g].t, g].join(" "))).includes(q) || (caps[g] || []).some(c => arNorm(c).includes(q));
    const ids = Object.keys(src).filter(g => (g === "_" || G[g]) && hit(g)).sort((a, b) => (a === "_") - (b === "_") || AR_LV.indexOf((G[a] || {}).lv) - AR_LV.indexOf((G[b] || {}).lv) || String((G[a] || {})[l]).localeCompare(String((G[b] || {})[l])));
    box.innerHTML = ids.length ? `<div class="arx-grid">${ids.map(g => g === "_"
      ? `<button type="button" class="arx-card" data-rg="_"><b>📌 ${t.other}</b><small>${t.tb(tb._)}</small><span class="arx-gs">${escH([...new Set(caps._)].slice(0, 3).join(" · "))}</span></button>`
      : `<button type="button" class="arx-card" data-${AR.m === "gr" ? "g" : "rg"}="${g}"><b>${escH(G[g][l] || G[g].t)}</b><small><span lang="${AR.tl}">${escH(G[g].t)}</span> · ${G[g].lv || ""} · ${AR.m === "gr" ? t.ex(cnt[g]) : t.tb(tb[g])}</small>` +
        (AR.m === "gr" && tb[g] ? `<span class="arx-gs">📌 ${t.tb(tb[g])}</span>` : AR.m === "rl" && caps[g] ? `<span class="arx-gs" lang="${AR.tl}">${escH([...new Set(caps[g])].slice(0, 3).join(" · "))}</span>` : "") + `</button>`).join("")}</div>`
      : `<p class="arx-wait">${q ? t.nofind : AR.m === "rl" ? t.rnone : t.none}</p>`;
  }
  function arDraw() {
    const t = ART[lang()], l = lang(), G = AR.I.G[AR.tl] || {}, root = document.getElementById("arx"), Ls = arLessons();
    const lvs = AR_LV.filter(v => AR.I.L.concat(AR.R.L).some(x => x.tl === AR.tl && arLv(x) === v));
    let h = `<p class="arx-lead">${AR.m === "rl" ? t.rlead : t.lead}</p><div class="arx-bar">` +
      (AR.tls.length > 1 ? `<div class="arx-row">${AR.tls.map(x => `<button type="button" class="arx-c${x === AR.tl ? " on" : ""}" data-tl="${x}">${t[x] || x}</button>`).join("")}</div>` : "") +
      `<div class="arx-row">${[""].concat(lvs).map(v => `<button type="button" class="arx-c${v === AR.lv ? " on" : ""}" data-lv="${v}">${v || t.all}</button>`).join("")}</div>` +
      `<div class="arx-row arx-tabs">${["th", "gr", "rl"].map(m => `<button type="button" class="arx-t${m === AR.m ? " on" : ""}" data-m="${m}">${t[m]}</button>`).join("")}</div></div>`;
    if (AR.sel) h += arSelHead(Ls, G, t, l) + `<div class="arx-list" id="arxl"></div>`;
    else if (AR.m === "th") {
      const by = {}; Ls.forEach(x => (by[x.th] = by[x.th] || []).push(x));
      const th = Object.keys(by).sort((a, b) => AR_LV.indexOf(arLv(by[a][0])) - AR_LV.indexOf(arLv(by[b][0])) || a.localeCompare(b, "de"));
      h += th.length ? `<div class="arx-grid">${th.map(k => { const xs = by[k], nl = xs.reduce((a, x) => a + x.x.filter(e => e[1] === "lex").length, 0),
        gs = [...new Set(xs.flatMap(x => x.kg.concat(x.x.filter(e => e[1] === "gram").flatMap(e => e[3]))))].filter(g => G[g]).slice(0, 3);
        return `<button type="button" class="arx-card" data-th="${escH(k)}"><b lang="${AR.tl}">${escH(k)}</b><small>${[arLv(xs[0]) || t.nolev, t.lsn(xs.length), t.ex(nl) + " · " + t.lex.toLowerCase()].join(" · ")}</small>` +
          (gs.length ? `<span class="arx-gs">🧩 ${gs.map(g => escH(G[g][l] || G[g].t)).join(" · ")}</span>` : "") + `</button>` }).join("")}</div>` : `<p class="arx-wait">${t.none}</p>`;
    } else h += `<input type="search" class="arx-find" placeholder="${escH(t.find)}" value="${escH(AR.q)}" autocomplete="off"><div id="arxg"></div>`;
    root.innerHTML = h;
    if (AR.sel) arList(); else if (AR.m !== "th") arGrid();
  }
  function arSelHead(Ls, G, t, l) {
    if (AR.sel.rg) {                                                      // 📌 тема таблиц: заголовок и переход к упражнениям той же темы
      const g = AR.sel.rg, GG = arG(), nx = g === "_" ? 0 : Ls.reduce((a, x) => a + x.x.filter(e => e[1] === "gram" && e[3].includes(g)).length, 0);
      return `<div class="arx-sel"><button type="button" class="arx-back">${t.back}</button><h2>📌 ${g === "_" ? t.other : `${escH((GG[g] || {})[l] || g)} <small lang="${AR.tl}">${escH((GG[g] || {}).t || "")}</small>`}</h2>` +
        (nx ? `<div class="arx-row"><button type="button" class="arx-c" data-g="${g}">${t.exs(nx)}</button></div>` : "") + `</div>`;
    }
    if (AR.sel.g) { const o = arGTopics(true).find(x => x.id === AR.sel.g) || { name: AR.sel.g, t: "" }, k = ARK[lang()];
      return `<div class="arx-sel"><button type="button" class="arx-back">${t.back}</button><h2>🧩 ${escH(o.name)} <small lang="${AR.tl}">${escH(o.t || "")}</small></h2>` +
        (o.hero || o.d ? `<div class="arx-row">${o.hero ? `<a class="arx-c" href="words/#/gram/${encodeURIComponent(o.id)}">${k.hero}</a>` : ""}${o.d ? `<a class="arx-c" href="words/#/gram/${encodeURIComponent(o.id)}/test">${k.drill}</a>` : ""}</div>` : "") + `</div>` }
    const xs = Ls.filter(x => x.th === AR.sel.th), nl = xs.reduce((a, x) => a + x.x.filter(e => e[1] === "lex").length, 0), gc = {};
    xs.forEach(x => x.x.forEach(e => { if (e[1] === "gram") (e[3].length ? e[3] : ["_"]).forEach(g => gc[g] = (gc[g] || 0) + 1) }));
    const ng = xs.reduce((a, x) => a + x.x.filter(e => e[1] === "gram").length, 0), ws = [...new Set(xs.flatMap(x => x.w))].slice(0, 24);
    const chip = (k, txt, n) => `<button type="button" class="arx-c${AR.k === k ? " on" : ""}" data-k="${escH(k)}">${txt} <small>${n}</small></button>`;
    return `<div class="arx-sel"><button type="button" class="arx-back">${t.back}</button><h2 lang="${AR.tl}">🔤 ${escH(AR.sel.th)}</h2>` +
      (ws.length ? `<p class="arx-ws"><b>${t.wl}:</b> <span lang="${AR.tl}">${ws.map(escH).join(" · ")}</span></p>` : "") +
      `<p class="arx-q">${t.pick}</p><div class="arx-row">${chip("lex", "🔤 " + t.lex, nl)}` +
      Object.keys(gc).filter(g => g !== "_" && G[g]).map(g => chip("g:" + g, "🧩 " + escH(G[g][l] || G[g].t), gc[g])).join("") + (ng ? chip("gall", "🧩 " + t.gall, ng) : "") +
      ((n => n ? chip("rl", t.rules, n) : "")(arRules((L2) => L2.th === AR.sel.th).reduce((a, [, r]) => a + r.n, 0))) + `</div></div>`;
  }
  function arPicked() {
    const Ls = arLessons(), out = [];
    if (AR.sel.g) Ls.forEach(x => x.x.forEach(e => { if (e[1] === "gram" && e[3].includes(AR.sel.g)) out.push([x, e]) }));
    else Ls.filter(x => x.th === AR.sel.th).forEach(x => x.x.forEach(e => {
      if (AR.k === "lex" ? e[1] === "lex" : AR.k === "gall" ? e[1] === "gram" : e[1] === "gram" && e[3].includes(AR.k.slice(2))) out.push([x, e]) }));
    return out.sort((a, b) => (b[0].d || "").localeCompare(a[0].d || ""));
  }
  async function arList() {
    const box = document.getElementById("arxl"); if (!box) return;
    const t = ART[lang()];
    if (AR.sel.rg || (AR.sel.th && AR.k === "rl")) {                     // 📌 только таблицы: тема грамматики или урок(и) темы слов
      const RP = AR.sel.rg ? arRules((L2, r) => AR.sel.rg === "_" ? !r.g.length : r.g.includes(AR.sel.rg)) : arRules(L2 => L2.th === AR.sel.th);
      box.innerHTML = RP.length ? arRulesHtml(RP) : `<p class="arx-wait">${t.rnone}</p>`; return;
    }
    const P = arPicked(), show = P.slice(0, AR.n), my = ++AR.req;
    box.innerHTML = `<p class="arx-wait">${t.load}</p>`;
    const need = [...new Set(show.map(p => p[0].s))];
    await Promise.all(need.map(async s => {
      if (!AR.X[s]) AR.X[s] = await jfetch("archive/x/" + encodeURIComponent(s) + ".json");
      if (!AR.C[s]) { const raw = await jfetch("lessons/" + encodeURIComponent(s) + "/check.json"); try { AR.C[s] = raw && raw.d ? lxDec(raw.d, s) : null } catch (e) { AR.C[s] = null } }
    }));
    if (my !== AR.req) return;
    LX.C.tl = AR.tl; box.innerHTML = "";
    if (AR.sel.g) {                                                       // 📌 таблицы правила этой темы — над упражнениями, свёрнуты
      const RP = arRules((L2, r) => r.g.includes(AR.sel.g));
      if (RP.length) box.insertAdjacentHTML("beforeend", `<details class="arx-rd"><summary>${t.rules} · ${t.tb(RP.reduce((a, [, r]) => a + r.n, 0))}</summary>${arRulesHtml(RP)}</details>`);
    }
    let i = 0;
    show.forEach(([L, e]) => {
      const X = AR.X[L.s], C = AR.C[L.s], E = C && C.ex[e[0]], html = X && X.ex[e[0]]; if (!E || !html) return;
      const id = L.s + "|" + e[0], old = Date.now() - new Date((L.d || "2000-01-01") + "T12:00:00").getTime() > 14 * 864e5;
      LX.C.ex[id] = Object.assign({}, E, { u: old }); Object.assign(LX.C.G, C.G || {});
      const tp = document.createElement("template"); tp.innerHTML = html.trim(); const ex = tp.content.firstElementChild; if (!ex) return;
      ex.dataset.lx = id; ex.classList.add("arx-ex"); ex.setAttribute("lang", L.l1 || "ru");
      const n = ex.querySelector("h2 .num"); if (n) n.textContent = ++i;
      const src = document.createElement("p"); src.className = "arx-src";
      src.innerHTML = `${AR.sel.g ? `<b lang="${AR.tl}">${escH(L.th)}</b> · ` : ""}${t.from}: ${escH(arLv(L) || "")} · ${escH((L.d || "").split("-").reverse().join("."))}`;
      box.appendChild(src); box.appendChild(ex);
      try { lxOpen(ex, true) } catch (err) { }
    });
    if (!box.children.length) box.innerHTML = `<p class="arx-wait">${t.none}</p>`;
    if (P.length > AR.n) box.insertAdjacentHTML("beforeend", `<p class="arx-morew"><button type="button" class="arx-more">${t.more} (${P.length - AR.n})</button></p>`);
    lxRefresh();
  }
  function arClick(ev) {
    const b = ev.target.closest("button"); if (!b || !AR || b.closest(".ex")) return;
    const d = b.dataset;
    if (d.tl) { AR.tl = d.tl; LS("sd_ar_tl", d.tl); AR.lv = ""; LS("sd_ar_lv", ""); AR.sel = null }
    else if (d.lv !== undefined) { AR.lv = d.lv; LS("sd_ar_lv", d.lv); AR.sel = null }
    else if (d.m) { AR.m = d.m; LS("sd_ar_m", d.m); AR.sel = null }
    else if (d.th) { AR.sel = { th: d.th }; AR.k = "lex"; AR.n = 8 }
    else if (d.g) { if (AR.m === "rl") { AR.m = "gr"; LS("sd_ar_m", "gr") } AR.sel = { g: d.g }; AR.n = 8 }
    else if (d.rg) AR.sel = { rg: d.rg };
    else if (d.k) { AR.k = d.k; AR.n = 8 }
    else if (b.classList.contains("arx-back")) AR.sel = null;
    else if (b.classList.contains("arx-more")) { AR.n += 8; return arList() }
    else return;
    arKeep(); arDraw(); if (d.th || d.g || d.rg) scrollTo({ top: 0, behavior: "smooth" });
  }

  /* ===== 📦 Архив в круге (13.12, этап 2 единого вида). Раздел «Грамматика» влит в Архив: в режиме «🧩 Грамматика» — все темы
     (объяснение героев 📘, тренировка 💪, упражнения из уроков, 📌 таблицы), экзамены уровней и сравнения тем.
     Большой экран: внутри круга — только карточки страницами без прокрутки; режимы, язык, уровень, поиск, «назад», листание — на ободке.
     Карточка → выбор внутри круга → подборка (archive.html?x=…): упражнения страницей урока, её ведёт play.js (круг, сцена, 🎤, ключи).
     Небольшой экран — прежний список (arDraw). Рисунок ободка — ring.js (SDR.art), тот же, что у уроков. ===== */
  const ARK = {
    uk: { arch: "Архів", th: "Теми слів", gr: "Граматика", rl: "Таблиці правил", search: "Пошук", back: "Назад", info: "Що тут", prev: "Попередня сторінка", next: "Наступна сторінка",
          lang: "Мова", hero: "📘 Пояснення героїв", drill: "💪 Тренування", exl: "🧩 Вправи з уроків", tbl: "📌 Таблиці правила", exam: l => `🎓 Іспит рівня ${l}`, vs: "Порівняння тем",
          lexw: "🔤 Слова теми", gall: "🧩 Уся граматика уроків", setT: "Підбірка", more: "Наступні вправи", tasks: n => `${n} завд.`, glead: "Теми граматики: пояснення героїв, тренування, вправи з уроків і таблиці правил. Обери тему або знайди її пошуком.",
          setLead: (n, m) => `📦 Підбірка з Архіву: ${n} ${n === 1 ? "вправа" : n < 5 ? "вправи" : "вправ"} з ${m} ${m === 1 ? "уроку" : "уроків"}.`, words: "Слова" },
    ru: { arch: "Архив", th: "Темы слов", gr: "Грамматика", rl: "Таблицы правил", search: "Поиск", back: "Назад", info: "Что здесь", prev: "Предыдущая страница", next: "Следующая страница",
          lang: "Язык", hero: "📘 Объяснение героев", drill: "💪 Тренировка", exl: "🧩 Упражнения из уроков", tbl: "📌 Таблицы правила", exam: l => `🎓 Экзамен уровня ${l}`, vs: "Сравнение тем",
          lexw: "🔤 Слова темы", gall: "🧩 Вся грамматика уроков", setT: "Подборка", more: "Следующие упражнения", tasks: n => `${n} зад.`, glead: "Темы грамматики: объяснение героев, тренировка, упражнения из уроков и таблицы правил. Выбери тему или найди её поиском.",
          setLead: (n, m) => `📦 Подборка из Архива: ${n} ${n === 1 ? "упражнение" : n < 5 ? "упражнения" : "упражнений"} из ${m} ${m === 1 ? "урока" : "уроков"}.`, words: "Слова" } };
  const escA = s => escH(s).replace(/"/g, "&quot;");
  const arKeep = () => { try { sessionStorage.setItem("sd_ar_sel", JSON.stringify({ tl: AR.tl, sel: AR.sel, pg: AR.pg, m: AR.m })) } catch (e) { } };
  /* темы грамматики: из уроков архива и из «Грамматики» (archive/gram.json); all — без фильтра уровня */
  function arGTopics(all) {
    const l = lang(), G = arG(), GT = (AR.GT && AR.GT[AR.tl]) || [], Ls = arLessons(), cnt = {}, tb = {}, by = {};
    Ls.forEach(x => x.x.forEach(e => { if (e[1] === "gram") e[3].forEach(g => cnt[g] = (cnt[g] || 0) + 1) }));
    arRules().forEach(([, r]) => r.g.forEach(g => tb[g] = (tb[g] || 0) + r.n));
    GT.forEach(t => by[t.id] = t);
    const ids = [...new Set(Object.keys(G).concat(GT.filter(t => !t.vs).map(t => t.id)))];
    return ids.map(id => { const a = G[id] || {}, b = by[id] || {}; return { id, name: a[l] || b[l] || a.t || b.t || id, t: a.t || b.t || "", lv: a.lv || b.lv || "", ex: cnt[id] || 0, tb: tb[id] || 0, hero: !!by[id], d: b.d || 0 } })
      .filter(o => all || !AR.lv || o.lv === AR.lv || o.ex || o.tb);
  }
  const arLvSort = (a, b) => AR_LV.indexOf(a.lv) - AR_LV.indexOf(b.lv) || String(a.name).localeCompare(String(b.name));
  /* карточки текущего вида: {a: th | g | x | href, v, ttl, sub, chip, tl (заголовок на языке курса)} */
  function arItems() {
    const t = ART[lang()], k = ARK[lang()], l = lang(), q = arNorm(AR.q).trim(), G = arG(), Ls = arLessons();
    const hit = (...xs) => !q || xs.some(x => arNorm(x).includes(q));
    if (AR.sel) return arSelItems();
    if (AR.m === "th") {
      const by = {}; Ls.forEach(x => (by[x.th] = by[x.th] || []).push(x));
      return Object.keys(by).sort((a, b) => AR_LV.indexOf(arLv(by[a][0])) - AR_LV.indexOf(arLv(by[b][0])) || a.localeCompare(b, "de")).map(th => {
        const xs = by[th], nl = xs.reduce((a, x) => a + x.x.filter(e => e[1] === "lex").length, 0),
          gs = [...new Set(xs.flatMap(x => x.kg.concat(x.x.filter(e => e[1] === "gram").flatMap(e => e[3]))))].filter(g => G[g]);
        return { a: "th", v: th, ttl: th, tl: 1, sub: [arLv(xs[0]) || t.nolev, t.lsn(xs.length), t.ex(nl)].join(" · "), chip: gs.length ? "🧩 " + gs.slice(0, 2).map(g => G[g][l] || G[g].t).join(" · ") : "",
          q: [th, ...xs.flatMap(x => x.w), ...gs.map(g => [G[g][l], G[g].t].join(" "))] } }).filter(o => hit(...o.q));
    }
    if (AR.m === "gr") {
      const out = arGTopics().filter(o => hit(o.name, o.t, o.id)).sort(arLvSort).map(o => ({ a: "g", v: o.id, ttl: o.name, sub: [o.lv, o.t].filter(Boolean).join(" · "),
        chip: [o.hero ? "📘" : "", o.d ? "💪" : "", o.ex ? t.ex(o.ex) : "", o.tb ? t.tb(o.tb) : ""].filter(Boolean).join(" · ") }));
      const GT = (AR.GT && AR.GT[AR.tl]) || [];
      [...new Set(GT.filter(x => !x.vs && x.d).map(x => x.lv))].filter(v => (!AR.lv || v === AR.lv) && GT.filter(x => !x.vs && x.d && x.lv === v).length > 2 && hit(k.exam(v)))
        .forEach(v => out.push({ a: "href", v: "words/#/gram/exam-" + v, ttl: k.exam(v), sub: k.tasks(GT.filter(x => !x.vs && x.lv === v).reduce((a, x) => a + x.d, 0)) }));
      GT.filter(x => x.vs && (!AR.lv || x.lv === AR.lv) && hit(x[l], x.t, k.vs)).forEach(x => out.push({ a: "href", v: "words/#/gram/" + x.id, ttl: "⚖️ " + (x[l] || x.t), sub: [x.lv, k.vs].join(" · "), chip: x.t }));
      return out;
    }
    const tb = {}, caps = {}; arRules().forEach(([, r]) => (r.g.length ? r.g : ["_"]).forEach(g => { tb[g] = (tb[g] || 0) + r.n; (caps[g] = caps[g] || []).push(...r.c) }));
    return Object.keys(tb).filter(g => g === "_" || G[g]).map(g => g === "_" ? { a: "x", v: "rg~_", ttl: "📌 " + t.other, sub: t.tb(tb._), chip: [...new Set(caps._)].slice(0, 2).join(" · "), lv: "Z" }
      : { a: "x", v: "rg~" + g, ttl: G[g][l] || G[g].t, sub: [G[g].lv, t.tb(tb[g])].filter(Boolean).join(" · "), chip: [...new Set(caps[g])].slice(0, 2).join(" · "), lv: G[g].lv, name: G[g][l] || G[g].t })
      .filter(o => hit(o.ttl, o.chip, ...(caps[o.v.slice(3)] || []))).sort((a, b) => (a.lv === "Z") - (b.lv === "Z") || arLvSort(a, b));
  }
  function arSelItems() {
    const t = ART[lang()], k = ARK[lang()], l = lang(), G = arG(), Ls = arLessons(), out = [];
    if (AR.sel.th) {
      const th = AR.sel.th, xs = Ls.filter(x => x.th === th), gc = {};
      const nl = xs.reduce((a, x) => a + x.x.filter(e => e[1] === "lex").length, 0), ng = xs.reduce((a, x) => a + x.x.filter(e => e[1] === "gram").length, 0);
      xs.forEach(x => x.x.forEach(e => { if (e[1] === "gram") e[3].forEach(g => gc[g] = (gc[g] || 0) + 1) }));
      const nr = arRules(L2 => L2.th === th).reduce((a, [, r]) => a + r.n, 0);
      if (nl) out.push({ a: "x", v: `th~${th}~lex`, ttl: k.lexw, sub: t.ex(nl), chip: [...new Set(xs.flatMap(x => x.w))].slice(0, 4).join(" · "), tlc: 1 });
      Object.keys(gc).filter(g => G[g]).forEach(g => out.push({ a: "x", v: `th~${th}~g:${g}`, ttl: "🧩 " + (G[g][l] || G[g].t), sub: t.ex(gc[g]), chip: G[g].t, tlc: 1 }));
      if (ng && Object.keys(gc).length !== 1) out.push({ a: "x", v: `th~${th}~gall`, ttl: k.gall, sub: t.ex(ng) });
      if (nr) out.push({ a: "x", v: `th~${th}~rl`, ttl: k.tbl, sub: t.tb(nr) });
    } else if (AR.sel.g) {
      const o = arGTopics(true).find(x => x.id === AR.sel.g); if (!o) return out; const id = encodeURIComponent(o.id);
      if (o.hero) out.push({ a: "href", v: `words/#/gram/${id}`, ttl: k.hero, sub: o.t, tlc: 1 });
      if (o.d) out.push({ a: "href", v: `words/#/gram/${id}/test`, ttl: k.drill, sub: k.tasks(o.d) });
      if (o.ex) out.push({ a: "x", v: `g~${o.id}`, ttl: k.exl, sub: t.ex(o.ex) });
      if (o.tb) out.push({ a: "x", v: `rg~${o.id}`, ttl: k.tbl, sub: t.tb(o.tb) });
    }
    return out;
  }
  const arSelName = () => { if (!AR.sel) return ""; if (AR.sel.th) return AR.sel.th; const o = arGTopics(true).find(x => x.id === AR.sel.g); return o ? o.name : AR.sel.g };
  /* ===== ⭕ Страница в круге (13.12, общий модуль): Архив, главная, «Уроки», страница урока.
     Внутри круга — только пункты-карточки, страницами без прокрутки (ряды по хорде круга); название — надписью на ободке,
     пояснения — под ℹ️, переключатели — кнопками на ободке, поиск — 🔍 (поле встаёт на ободок сверху), назад — ←, листание — ‹ стр. › внизу,
     колесо мыши и ← → тоже листают. Рисунок ободка — ring.js (SDR.art), тот же, что у уроков.
     ruShow(spec): spec() → { label, items: [{ttl, sub, chip, tl, tlc, href, act, links: [{t, href, cls, title}]}], rim: [{deg, ico, t, on, dis, wide, fn}],
       info: html, search: { q, ph, set(q) }, back: fn, none: текст, ch: высота карточки (×) } ===== */
  const RU = { el: null, key: "", rot: 0, pg: 0, find: false, spec: null, items: [], rim: [], pgKey: "" };
  const ruOk = () => !EMBED && !stdFlag() && innerWidth >= 960 && innerHeight >= 600 && !!window.SDR;
  function ruOff() { lensOff(); if (IN_MEET && window.sdRing && window.sdRing.ru) window.sdRing = { on: false }; if (!RU.el) return; RU.el.remove(); RU.el = null; RU.key = ""; document.documentElement.classList.remove("ar-ring"); document.removeEventListener("keydown", ruKey); window.sdOrbGeo = null; orbLay(null); sideLay() }
  function ruGeo() {
    const W = innerWidth, H = innerHeight, band = window.SDR ? window.SDR.bandFor(H) : 72, Oy = Math.floor(H / 2) - 1, R = Oy - band, cx = Math.round(W / 2), cy = Math.round(H / 2);
    const sl = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--sd-sl")) || 210;
    const q = 1, Rx = R,      /* 13.12: всегда ровный круг */ Ox = Rx + band, O2x = Ox + Math.round(Math.max(150, Math.min(240, W / 2 - Ox - 20))), O2y = Oy + 200;
    return { W, H, band, R, Rx, cx, cy, Oy, Ox, O2x, O2y };
  }
  const ruOn = (g, deg, k) => { const a = deg / 57.2958, kk = k == null ? .5 : k; return [g.cx + Math.sin(a) * (g.Rx + g.band * kk), g.cy - Math.cos(a) * (g.R + g.band * kk)] };
  function ruSlots(g, m, chk, cwk) {             // места карточек: ряды по хорде круга; мало карточек — ближние к середине ряды, блок по центру
    const s = Math.max(.86, Math.min(1.22, g.R / 360)), CW = Math.round(236 * (cwk || 1) * s), CH = Math.round(94 * (chk || 1) * s), GX = Math.round(14 * s), GY = Math.round(14 * s), A = g.Rx - 26, B = g.R - 26;
    const nR = Math.max(1, Math.floor((2 * B + GY) / (CH + GY))), tot = nR * (CH + GY) - GY, y0 = g.cy - tot / 2, rows = [], vT = ruVidTop();
    for (let i = 0; i < nR; i++) { const top = y0 + i * (CH + GY), far = Math.max(Math.abs(top - g.cy), Math.abs(top + CH - g.cy)), ch = far >= B || top < vT ? 0 : 2 * A * Math.sqrt(1 - (far / B) ** 2);
      rows.push({ i, top, n: Math.min(4, Math.max(0, Math.floor((ch + GX) / (CW + GX)))) }) }
    const per = rows.reduce((a, r) => a + r.n, 0);
    if (m === 0) return { rows: [], CW, CH, GX, per, s };
    if (m != null && m < per) {
      const pick = [], by = rows.filter(r => r.n).sort((a, b) => Math.abs(a.top + CH / 2 - g.cy) - Math.abs(b.top + CH / 2 - g.cy)); let cap = 0;
      for (const r of by) { if (cap >= m) break; pick.push(r); cap += r.n }
      pick.sort((a, b) => a.top - b.top); const sh = g.cy - (pick[0].top + pick[pick.length - 1].top + CH) / 2; pick.forEach(r => r.top += sh);
      return { rows: pick, CW, CH, GX, per, s };
    }
    return { rows: rows.filter(r => r.n), CW, CH, GX, per, s };
  }
  /* 14.12: в видеоуроке окна видео — внутри круга, вверху (meet.js читает window.sdRing); карточки — только ниже окон (второй по величине вариант окон) */
  const ruVidTop = () => { if (!IN_MEET || typeof window.sdRingInC !== "string" || !window.sdRingInC) return 0; const C = window.sdRingInC.split(",").map(x => +x.split(":")[0]).filter(x => x > 0); return C.length ? C[Math.min(1, C.length - 1)] + 8 : 0 };
  if (IN_MEET) document.addEventListener("mt:top", () => { if (RU.el) { RU.key = ""; ruDraw(0) } });
  /* значок пункта: свой (it.glyph) → домашка — домик → номер части / урока / темы / работы → эмодзи в начале названия → номер по порядку.
     Метка в углу: экзамен (DTZ, MSA…) или уровень; 📌 — «мой урок» */
  function ruGlyph(it, i) {
    if (it.glyph) return it.glyph;
    const tx = String(it.ttl || "").trim(), sub = String(it.sub || ""), emo = (tx.match(/^(\p{Extended_Pictographic}|\p{Regional_Indicator}{2})️?/u) || [])[0], pin = emo === "📌" || /\barr-my\b/.test(it.cls || "");
    const ex = it.ty || (tx.match(/(?<![\p{L}])(DTZ|MSA|RSA|ЕПД|Interview)(?![\p{L}])/u) || [])[1] || (/\bGoethe\b/.test(tx) ? "Goethe" : "");
    const lv = (String(it.lv || "").match(/^(Starter|[ABC][12])/) || sub.match(/^(Starter|[ABC][12])\b/) || tx.match(/\b(Starter|[ABC][12])\+?$/) || [])[1] || "";
    const bd = ex ? (ex === "Goethe" && lv ? "G " + lv : ex) : lv === "Starter" ? "St" : lv;
    if (/\barr-hw\b/.test(it.cls || "") || /^(домашн|homework|hausaufgabe)/i.test(tx)) return { svg: "home", hw: 1, bd: "" };
    const n = (tx.match(/(?:^|[\s·])(?:урок|частина|часть|lesson|part|übungsarbeit|lektion|interview|тема|topic)\s*(\d{1,3})\b/iu) || [])[1] || (String(it.no || "").match(/\d+/) || [])[0];
    if (it.dt) return { t: it.dt, bd, pin, dt: 1 };      // 24.12: в списках уроков — дата: номера уроков у разных учеников повторяются
    if (n) return { t: n, bd, pin };
    if (emo && !pin) return { t: emo.replace(/️/g, ""), emo: 1, bd };
    return { t: String(i + 1), bd, pin };
  }
  function ruCap() {                         // подпись выбранного значка: название (и строка пояснения) под рядами
    const c = RU.el && RU.el.querySelector(".arr-cap"), it = RU.items && RU.items[RU.sel]; if (!c) return;
    if (!it) { c.innerHTML = ""; return }
    if (it.html) { c.innerHTML = it.html; return }
    const tl = (it.ttl || "").replace(/^(\p{Extended_Pictographic}|\p{Regional_Indicator}{2})️?\s*/u, "");
    c.innerHTML = `<b${it.tl ? ` lang="${escA(it.tl)}"` : ""}>${escH(tl)}</b>${it.sub ? `<small>${escH(it.sub)}</small>` : ""}` + (it.href || it.act || (it.links || [])[0] ? `<button type="button" class="arr-open">${escH(!it.href && !it.act ? it.links[0].t : lang() === "ru" ? "Открыть" : "Відкрити")} →</button>` : "") +
      ((it.href || it.act) && (it.links || []).length ? `<div class="arr-lk arr-lkc">${it.links.map(L => `<a href="${escA(L.href || "")}" class="${escA(L.cls || "")}"${L.title ? ` title="${escA(L.title)}"` : ""}>${escH(L.t === "🔗" ? "🔗 " + (lang() === "ru" ? "Копировать ссылку" : "Копіювати посилання") : L.t === "⚡" ? (lang() === "ru" ? "⚡ Слова" : "⚡ Слова") : L.t)}</a>`).join("")}</div>` : "");      // части урока и домашка — словами под названием (на ободке их цифры налезали на номера уроков и «›»); выбранное открывается и из середины круга, а не только вторым нажатием на значок
    c.classList.remove("go"); void c.offsetWidth; c.classList.add("go");
  }
  function ruShow(spec, pgKey) { RU.spec = spec; if (pgKey !== undefined && pgKey !== RU.pgKey) { RU.pgKey = pgKey; RU.pg = 0 } ruDraw(0) }
  function ruDraw(dir) {
    if (!RU.spec) return; const sp = RU.spec(), g = ruGeo(), t = ART[lang()], k = ARK[lang()], R_ = document.documentElement;
    if (!RU.el) {
      const el = document.createElement("div"); el.className = "arr"; el.innerHTML = `<div class="arr-art"><div class="sd-gm-o1"></div><div class="sd-gm-o2"></div><svg class="arr-lab"></svg></div><div class="arr-in" role="list"></div><div class="arr-rim"></div><div class="arr-pop" hidden></div>`;
      document.body.appendChild(el); RU.el = el; R_.classList.add("ar-ring");
      el.addEventListener("click", ruClick);
      { const inn = el.querySelector(".arr-in"); let ht = 0;
        inn.addEventListener("pointerdown", e => { RU.touch = e.pointerType === "touch" || e.pointerType === "pen" });
        inn.addEventListener("pointerover", e => { if (e.pointerType !== "mouse") return; const c = e.target.closest(".arr-card"); clearTimeout(ht); if (c) ht = setTimeout(() => ruSel(+c.dataset.i), 230) });
        inn.addEventListener("pointerout", e => { if (!e.relatedTarget || !e.relatedTarget.closest || !e.relatedTarget.closest(".arr-card")) clearTimeout(ht) });
        inn.addEventListener("focusin", e => { const c = e.target.closest(".arr-card"); if (c) ruSel(+c.dataset.i) }) }
      el.querySelector(".arr-in").addEventListener("wheel", e => { if (Math.abs(e.deltaY) < 8 || Date.now() - (RU.wt || 0) < 450) return; RU.wt = Date.now(); ruPage(e.deltaY > 0 ? 1 : -1) }, { passive: true });
      document.addEventListener("keydown", ruKey);
    }
    const el = RU.el, art = el.querySelector(".arr-art"), key = [g.W, g.H, g.Rx, g.R].join("|");
    if (RU.key !== key) { RU.key = key; const [b0, b1] = window.SDR.art(g.Rx, g.R, g.O2x, g.O2y, g.band); art.children[0].innerHTML = b0; art.children[1].innerHTML = b1;
      Object.assign(art.style, { left: g.cx - g.O2x - 20 + "px", top: g.cy - g.O2y - 20 + "px", width: 2 * g.O2x + 40 + "px", height: 2 * g.O2y + 40 + "px" }) }
    const W_ = 2 * g.O2x + 40, H_ = 2 * g.O2y + 40, c = W_ / 2, d = H_ / 2, ax = g.Rx + g.band / 2 + 5, ay = g.R + g.band / 2 + 5, P = a => [(c + Math.sin(a / 57.2958) * ax).toFixed(1), (d - Math.cos(a / 57.2958) * ay).toFixed(1)];
    const [x0, y0] = P(-38), [x1, y1] = P(38), lab = el.querySelector(".arr-lab"), ttl = String(sp.label || ""); lab.setAttribute("width", W_); lab.setAttribute("height", H_); lab.setAttribute("viewBox", `0 0 ${W_} ${H_}`);
    lab.innerHTML = `<path id="arr-lp" d="M${x0} ${y0}A${ax.toFixed(1)} ${ay.toFixed(1)} 0 0 1 ${x1} ${y1}" fill="none"/><text class="sd-gm-rtx"><textPath href="#arr-lp" startOffset="50%" text-anchor="middle">${escH(ttl.length > 44 ? ttl.slice(0, 43) + "…" : ttl)}</textPath></text>`;
    lab.style.visibility = RU.find ? "hidden" : "";
    /* карточки */
    /* 16.12: оглавление — значками на ободке, на ближней к центру дорожке (там же, где ← ℹ️ 🔍), внизу по дуге; в круге значков нет — только подпись выбранного (ruCap).
       Место на дуге — между кнопками сторон (с запасом под подробности выбранного слева, ruCl); не влезли — страницами: ‹ значки › 1/N */
    const IC = !sp.cards && !sp.lens, chT = Math.min(1, sp.ch || 1) * .74, items = sp.items || [], box = el.querySelector(".arr-in");
    const B = (sp.rim || []).slice();
    if (sp.back) B.push({ deg: -44, ico: "←", t: k.back, fn: sp.back });
    if (sp.info) B.push({ deg: 44, ico: "ℹ️", t: k.info, info: 1 });
    if (sp.search) B.push({ deg: 54, ico: "🔍", t: k.search, on: !!sp.search.q, find: 1 });
    let per, np, S, show, h = "", j = 0, TL = null;
    if (IC) {
      const rm = g.R + g.band / 2, D2R = 57.2958, st = 48 / rm * D2R, cs = 56 / rm * D2R;
      const hd = b => { const x = ruIco(b); return ((x.lab || x.wide ? Math.max(36, [...String(x.ico)].length * 7 + 24) : 40) / 2 + 3) / rm * D2R };
      let aR = 96, aL = 104; B.forEach(b => { if (Math.abs(b.deg) >= 175) return; const e = Math.abs(b.deg) + hd(b); if (b.deg > 0) aR = Math.max(aR, e); else aL = Math.max(aL, e) });
      const ncl = Math.min(2, Math.max(0, ...items.slice(0, 80).map(it => (it.sub || it.chip ? 1 : 0) + (it.links || []).length)));      // запас слева под 2 значка подробностей; больше — уходят направо (ruRimPaint)
      const uR = 180 - aR - 1.5, uL = 180 - aL - 1.5 - ncl * cs, nS = Math.max(4, Math.floor((uR + uL) / st));
      per = items.length <= nS ? nS : Math.max(1, nS - 3); np = Math.max(1, Math.ceil(items.length / per));
      RU.pg = Math.max(0, Math.min(np - 1, RU.pg || 0)); RU.np = np; show = items.slice(RU.pg * per, RU.pg * per + per);
      const m = show.length + (np > 1 ? 3 : 0), W = m * st, c0 = Math.max(-uR + W / 2, Math.min(uL - W / 2, 0)), U = q => { let d = 180 + c0 + W / 2 - st * (q + .5); if (d > 180) d -= 360; return d };
      TL = { U, off: np > 1 ? 1 : 0, st };
    } else {
      const S0 = ruSlots(g, null, chT, sp.cw); per = Math.max(1, S0.per); np = sp.lens ? lensPages(sp.lens, g) : Math.max(1, Math.ceil(items.length / per)); RU.pg = Math.max(0, Math.min(np - 1, RU.pg || 0)); RU.np = np;
      show = items.slice(RU.pg * per, RU.pg * per + per); S = ruSlots(g, show.length, chT, sp.cw);
    }
    if (!(RU.sel >= RU.pg * per && RU.sel < RU.pg * per + show.length) || RU.selKey !== RU.pgKey + "|" + items.length) { RU.sel = show.length ? RU.pg * per : -1; RU.selKey = RU.pgKey + "|" + items.length }
    if (IC) { const D = 42;
      show.forEach((it, q) => { const i = RU.pg * per + q, gl = ruGlyph(it, i), tip = [it.ttl, it.sub].filter(Boolean).join(" · "), deg = TL.U(q + TL.off), [x, y] = ruOn(g, deg);
        B.push({ deg, pg: 1, ghost: 1 });
        h += `<button type="button" class="arr-card arr-ic${it.cls ? " " + it.cls : ""}${gl.hw ? " arr-hw" : ""}${i === RU.sel ? " sel" : ""}" role="listitem" data-i="${i}" title="${escA(tip)}" aria-label="${escA(tip)}" style="left:${Math.round(x - D / 2)}px;top:${Math.round(y - D / 2)}px;width:${D}px;height:${D}px;--ard:${(q * .03).toFixed(3)}s">` +
          `<i class="arr-g${gl.emo ? " emo" : gl.svg ? " svg" : ""}${gl.dt ? " dt" : gl.t && [...gl.t].length > 2 ? " l3" : ""}" aria-hidden="true">${gl.svg ? `<svg viewBox="0 0 24 24">${RIM_SVG[gl.svg] || RIM_SVG.dot}</svg>` : escH(gl.t)}</i>` +
          (gl.bd ? `<em class="arr-bd" aria-hidden="true">${escH(gl.bd)}</em>` : "") + (gl.pin ? `<em class="arr-pin" aria-hidden="true">📌</em>` : "") + `</button>` });
      if (show.length) { const s = Math.max(.86, Math.min(1.22, g.R / 360)), cw = Math.round(Math.min(560, g.Rx * 1.3)); h += `<div class="arr-cap" style="left:${Math.round(g.cx - cw / 2)}px;top:${Math.round(g.cy - 34 * s)}px;width:${cw}px;--arz:${s.toFixed(3)}" aria-live="polite"></div>` }
      if (np > 1) B.push({ deg: TL.U(0), ico: "‹", t: k.prev, pg: -1, dis: RU.pg === 0 }, { deg: TL.U(show.length + 1), ico: "›", t: k.next, pg: 1, dis: RU.pg >= np - 1 }, { deg: TL.U(show.length + 2), ico: `${RU.pg + 1}/${np}`, lab: 1, pg: 2 });
    }
    if (!IC) S.rows.forEach(r => { const n = Math.min(r.n, show.length - j); if (n <= 0) return; const w = n * S.CW + (n - 1) * S.GX, xa = g.cx - w / 2;
      /* 14.12 (вечер): внутри круга — только название карточки; подзаголовок, дата, уровень, части урока, домашка, 🔗 — иконками на ободке (ruCl) для выбранной карточки */
      for (let q = 0; q < n; q++, j++) { const it = show[j], i = RU.pg * per + j;
        h += `<button type="button" class="arr-card${it.cls ? " " + it.cls : ""}${i === RU.sel ? " sel" : ""}" role="listitem" data-i="${i}" style="left:${Math.round(xa + q * (S.CW + S.GX))}px;top:${Math.round(r.top)}px;width:${S.CW}px;height:${S.CH}px;--arz:${S.s.toFixed(3)};--ard:${(j * .035).toFixed(3)}s">` +
          `<b${it.tl ? ` lang="${escA(it.tl)}"` : ""}>${escH(it.ttl)}</b></button>` } });
    if (sp.lens) { h = ""; lensShowPage(sp.lens, RU.pg); lensFitApp(sp.lens, g) } else { lensOff(); if (!items.length) h = `<p class="arr-none" style="left:${g.cx - 180}px;top:${g.cy - 30}px">${escH(sp.none || t.none)}</p>`;
    }
    if (sp.note && !sp.lens) { const s = Math.max(.86, Math.min(1.22, g.R / 360)), w = Math.round(g.Rx * 1.16), vT = ruVidTop();
      h += `<a class="arr-note" href="${escA(sp.note.href)}" style="left:${Math.round(g.cx - w / 2)}px;top:${Math.round(Math.max(g.cy - g.R * .62, vT ? vT + 4 : 0))}px;width:${w}px;--arz:${s.toFixed(3)}"><span>${escH(sp.note.t)}</span></a>` }      // 24.12: несданная домашка — строкой в «Уроках»
    box.className = "arr-in" + (dir ? " arr-go" + (dir > 0 ? "n" : "p") : ""); box.innerHTML = h; RU.items = items; ruCap();
    /* ободок */
    RU.g = g; RU.sp = sp;
    if (!IC && np > 1) B.push({ deg: -158, ico: "‹", t: k.prev, pg: -1, dis: RU.pg === 0 }, { deg: 180, ico: `${RU.pg + 1} / ${np}`, lab: 1 }, { deg: 158, ico: "›", t: k.next, pg: 1, dis: RU.pg >= np - 1 });
    RU.base = B; ruRimPaint();
    if (RU.find && sp.search) { const f = el.querySelector(".arr-find"); if (f && document.activeElement !== f) { f.focus(); f.setSelectionRange(f.value.length, f.value.length) }
      f.oninput = () => { sp.search.set(f.value); RU.pg = 0; clearTimeout(RU.ft); RU.ft = setTimeout(() => ruDraw(0), 160) } }
    if (dir) { if (window.SDR && window.SDR.turn) window.SDR.turn(dir > 0 ? "page" : "pageb", "list"); else { RU.rot += dir * 9; art.children[1].style.setProperty("--bzo", RU.rot * 4 + "px") } if (window.SDR && window.SDR.lens) window.SDR.lens(dir); const gl = art.querySelector(".sd-gm-gl"); if (gl) { gl.classList.remove("go"); void gl.getBoundingClientRect(); gl.classList.add("go") } }
    orbLay({ cx: g.cx, cy: g.cy, R: g.R, band: g.band });
    if (IN_MEET) { const was = window.sdRing; window.sdRing = { on: true, ru: 1, cx: g.cx, cy: g.cy, R: g.R, Rx: g.Rx, Ro: g.R + g.band, vin: true, vk: 1 };
      if (!was || !was.on || was.R !== g.R || was.cx !== g.cx) try { document.dispatchEvent(new CustomEvent("gm:ring", { detail: window.sdRing })) } catch (e) { } }
    if (sp.after) sp.after();
  }
  /* 14.12 (вечер): кнопки ободка — без слов. Слово на кнопке → значок (RIM_SVG), подпись со словами → только цифры (слова — в подсказке) или значок ⓘ */
  function ruIco(b) {
    if (b.svg) return b;
    const tx = String(b.ico == null ? "" : b.ico).trim(), Lt = LRT[lang()], At = ART[lang()];
    if (!tx) return b;
    const allW = [Lt.all, At.all, "Усі", "Все", "Alle", "All"];
    if (allW.includes(tx)) return Object.assign({}, b, { svg: "all", ico: "", t: b.t || tx, wide: 0 });
    if (tx === "Starter") return Object.assign({}, b, { ico: "St", t: b.t || tx });
    const words = tx.match(/[\p{L}]{3,}/gu) || [];
    if (!words.length || /^(Lvl|DTZ|MSA|RSA|ЕПД)(?![\p{L}])/u.test(tx) || /^(Goethe)$/.test(tx)) return b;
    const num = tx.match(/[\d…][\d\s.,:\/…]*/), emo = [...tx].find(c => /\p{Extended_Pictographic}/u.test(c)), tip = [b.t, tx].filter(Boolean).filter((x, i, a) => a.indexOf(x) === i).join(" · ");
    if (b.lab) return Object.assign({}, b, num && num[0].replace(/[\s.,:]+$/, "") ? { ico: (emo ? emo + " " : "") + num[0].trim(), t: tip } : emo ? { ico: emo, t: tip, wide: 0 } : { svg: "info", ico: "", t: tip, wide: 0, lab: 0, tip: 1 });
    return Object.assign({}, b, emo ? { ico: emo, wide: 0, t: b.t || tx } : { svg: "dot", ico: "", wide: 0, t: b.t || tx });
  }
  const RIM_SVG = {
    all: '<rect x="4" y="4" width="6.5" height="6.5" rx="1.6"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.6"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.6"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.6"/>',
    info: '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5.5"/><circle cx="12" cy="7.8" r=".6" fill="currentColor"/>',
    card: '<rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M7.5 10h9M7.5 13.8h5.5"/>',
    link: '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1.2 1.2"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1.2-1.2"/>',
    home: '<path d="M4 11.2 12 4.5l8 6.7"/><path d="M6.2 9.5v9.5h11.6V9.5"/><path d="m9.4 14.3 1.9 1.9 3.4-3.6"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M4.5 20.5c1.2-3.8 4-5.6 7.5-5.6s6.3 1.8 7.5 5.6"/>',
    dot: '<circle cx="12" cy="12" r="3"/>',
    globe: '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17"/><path d="M12 3.5c2.4 2.3 3.6 5.2 3.6 8.5s-1.2 6.2-3.6 8.5c-2.4-2.3-3.6-5.2-3.6-8.5S9.6 5.8 12 3.5z"/>' };
  window.sdRimSvg = RIM_SVG;
  const rimSvgH = k => `<svg class="arr-ico" viewBox="0 0 24 24" aria-hidden="true">${RIM_SVG[k] || RIM_SVG.dot}</svg>`;
  /* ссылки выбранной карточки → значки: часть урока — её номер, домашка — домик, 🔗 — цепочка, вход — человечек */
  function ruClIco(L) {
    const tx = String(L.t || "").trim(), n = tx.match(/\d+/);
    if (tx === "🔗" || /копі|копир|copy/i.test(L.title || "")) return { svg: "link" };
    if (/\bhw\b/.test(L.cls || "") || /домаш|homework|hausauf|^дз$/i.test(tx)) return { svg: "home" };
    if (n) return { ico: n[0] };
    if (/увій|войти|вход|login|sign/i.test(tx)) return { svg: "user" };
    const emo = [...tx].find(c => /\p{Extended_Pictographic}/u.test(c)); return emo ? { ico: emo } : { svg: "dot" };
  }
  function ruCl() {                   // кластер выбранной карточки: слева внизу ободка, от −112° вниз
    const it = RU.items && RU.items[RU.sel]; if (!it) return [];
    const out = [], k = ARK[lang()]; let d = -112;
    if (it.sub || it.chip) out.push({ deg: d, svg: "card", t: [it.ttl, it.sub, it.chip].filter(Boolean).join(" · "), cinfo: 1, cl: 1 });
    if (!RU.el.querySelector(".arr-cap")) (it.links || []).forEach(L => { d -= 1; const ic = ruClIco(L); out.push(Object.assign({ deg: d, t: L.title || (L.t && !/^🔗$/.test(L.t) ? it.ttl + " · " + String(L.t).replace(/^✓\s*/, "") : it.ttl), href: L.href, ok: /\bok\b/.test(L.cls || ""), nx: /\bnx\b/.test(L.cls || ""), hwk: /\bhw\b/.test(L.cls || ""), cl: 1 }, ic)) });
    out.forEach((b, i) => b.deg = -112 - i * 1);      // раскладка — общая «не налезает» ниже
    return out;
  }
  function ruSel(i, quiet) {
    if (i === RU.sel || !RU.el) return; RU.sel = i;
    RU.el.querySelectorAll(".arr-card").forEach(c => c.classList.toggle("sel", +c.dataset.i === i));
    ruCap(); if (!quiet) ruRimPaint(true);
  }
  function ruRimPaint(flash) {
    const el = RU.el, g = RU.g, sp = RU.sp; if (!el || !g || !sp) return; const t = ART[lang()];
    const B = RU.base.concat(ruCl()).map(b => Object.assign({}, ruIco(b)));
    /* ничего на ободке не налезает: по каждой стороне — от верха вниз, налезающее сдвигаем дальше по дуге (ширину подписи оцениваем по длине текста) */
    { const rm = g.R + g.band / 2, half = b => ((b.lab || b.wide ? Math.max(36, [...String(b.ico)].length * 7 + 24) : 38) / 2 + 3) / rm * 57.2958;
      [1, -1].forEach(sd => { const S = B.filter(b => !b.cl && b.deg * sd > 0 && Math.abs(b.deg) < 180 && !b.pg).sort((x, y) => Math.abs(x.deg) - Math.abs(y.deg)), F = B.filter(b => b.deg * sd > 0 && b.pg); let last = null;
        S.forEach(b => { if (last) { const need = Math.abs(last.deg) + half(last) + half(b); if (Math.abs(b.deg) < need) b.deg = sd * need }
          F.forEach(f => { if (Math.abs(Math.abs(b.deg) - Math.abs(f.deg)) < half(f) + half(b)) b.deg = sd * (Math.abs(f.deg) - half(f) - half(b)) });      // листание внизу — неподвижно: налезающее встаёт перед ним
          last = b }) });
      /* 14.12 (вечер): подробности выбранной карточки — одним рядом в свободном месте слева внизу (между кнопками стороны и листанием); не влезли — остаток справа внизу */
      const C = B.filter(b => b.cl);
      if (C.length) { const room = sd => { const S = B.filter(b => !b.cl && b.deg * sd > 0 && Math.abs(b.deg) < 175 && !b.pg && !(b.lab && Math.abs(b.deg) >= 175)), P = B.filter(b => b.deg * sd > 0 && b.pg);
          const a = Math.max(sd < 0 ? 104 : 96, ...S.map(b => Math.abs(b.deg) + half(b))), z = P.length ? Math.min(...P.map(f => Math.abs(f.deg) - half(f))) : 168; return [a, z] };
        const cs = 56 / rm * 57.2958, put = (L, sd, a0) => L.forEach((b, i) => { b.deg = sd * (a0 + cs * (i + .5)) });      // шаг 56 px: по диагонали значки не налезают и рамками
        const [a1, z1] = room(-1), need = L => L.length * cs; let k = C.length;
        while (k > 0 && need(C.slice(0, k)) > z1 - a1 + .5) k--;
        const A = C.slice(0, k), Rr = C.slice(k); put(A, -1, Math.max(a1, Math.min(112 - cs / 2, z1 - need(A))));
        if (Rr.length) { const [a2, z2] = room(1); put(Rr, 1, Math.max(a2, z2 - need(Rr))) } } }
    RU.rim = B;
    const fe = el.querySelector(".arr-find"), fq = fe && document.activeElement === fe;
    const cl = B.filter(b => b.cl), clArc = cl.length ? (() => { const a0 = Math.max(...cl.map(b => b.deg)) + 3.2, a1 = Math.min(...cl.map(b => b.deg)) - 3.2, rr = g.R + g.band * .5, P = a => [g.cx + Math.sin(a / 57.2958) * (g.Rx + g.band * .5), g.cy - Math.cos(a / 57.2958) * rr];
      const [x0, y0] = P(a0), [x1, y1] = P(a1); return `<svg class="arr-clarc${flash ? " go" : ""}" width="${g.W}" height="${g.H}" aria-hidden="true"><path d="M${x0.toFixed(1)} ${y0.toFixed(1)}A${(g.Rx + g.band * .5).toFixed(1)} ${rr.toFixed(1)} 0 0 0 ${x1.toFixed(1)} ${y1.toFixed(1)}"/></svg>` })() : "";
    el.querySelector(".arr-rim").innerHTML = clArc + B.map((b, i) => { if (b.ghost) return ""; const [x, y] = ruOn(g, b.deg), st = `left:${x.toFixed(0)}px;top:${y.toFixed(0)}px`, inner = b.svg ? rimSvgH(b.svg) : escH(b.ico);
      if (b.lab) return `<span class="arr-rb arr-pgl${b.step !== undefined ? " arr-st " + b.step : ""}${b.t ? " arr-tip" : ""}"${b.t ? ` title="${escA(b.t)}"` : ""} style="${st}">${inner}</span>`;
      const cls = `arr-rb${b.wide ? " wide" : ""}${b.on ? " on" : ""}${b.main ? " main" : ""}${b.svg ? " ico" : ""}${b.cl ? " arr-cl" + (flash ? " go" : "") : ""}${b.ok ? " ok" : ""}${b.nx ? " nx" : ""}${b.hwk ? " hwk" : ""}`;
      if (b.href) return `<a class="${cls}" href="${escA(b.href)}" data-b="${i}" title="${escA(b.t || "")}" aria-label="${escA(b.t || b.ico || "")}" style="${st};--cld:${(cl.indexOf(b) * .05).toFixed(2)}s">${inner}</a>`;
      return `<button type="button" class="${cls}" data-b="${i}"${b.pg ? ` data-pg="${b.pg}"` : ""}${b.m ? ` data-m="${escA(b.m)}"` : ""} title="${escA(b.t || "")}" aria-label="${escA(b.t || b.ico || "")}"${b.dis ? " disabled" : ""} style="${st}${b.cl ? `;--cld:${(cl.indexOf(b) * .05).toFixed(2)}s` : ""}">${inner}</button>` }).join("") +
      (RU.find && sp.search ? (() => { const [x, y] = ruOn(g, 0); return `<input type="search" class="arr-find" placeholder="${escA(sp.search.ph || t.find)}" value="${escA(sp.search.q || "")}" autocomplete="off" style="left:${x.toFixed(0)}px;top:${y.toFixed(0)}px;width:${Math.round(Math.min(420, g.Rx * .9))}px">` })() : "");
    if (fq) { const f = el.querySelector(".arr-find"); if (f) { f.focus(); f.setSelectionRange(f.value.length, f.value.length); f.oninput = () => { sp.search.set(f.value); RU.pg = 0; clearTimeout(RU.ft); RU.ft = setTimeout(() => ruDraw(0), 160) } } }
    const pop = el.querySelector(".arr-pop"); if (pop && !pop.hidden && pop._cl) pop.hidden = true;
  }
  function ruPage(d) { if (!RU.el) return; const np = Math.max(1, RU.np || 1), p = Math.max(0, Math.min(np - 1, RU.pg + d)); if (p === RU.pg) return; RU.pg = p; ruDraw(d) }
  function ruKey(e) { if (!RU.el) return; const sp = RU.spec && RU.spec();
    if (e.target.closest && e.target.closest("input,textarea,[contenteditable]")) { if (e.key === "Escape" && RU.find) { RU.find = false; ruDraw(0) } return }
    if (e.key === "ArrowRight" || e.key === "PageDown") ruPage(1); else if (e.key === "ArrowLeft" || e.key === "PageUp") ruPage(-1); else if (e.key === "Escape" && sp && sp.back) sp.back() }
  function ruClick(e) {
    const pop = RU.el.querySelector(".arr-pop");
    if (e.target.closest(".arr-pop")) { if (e.target.closest(".arr-popx")) pop.hidden = true; return }
    if (e.target.closest(".arr-lk a,.arr-note,.bp-ring a")) return;                        // ссылка внутри карточки (часть урока, домашка) — сама
    if (e.target.closest(".arr-open")) { const it = RU.items[RU.sel]; if (!it) return; pop.hidden = true; if (it.act) return it.act(); if (it.href) { location.href = it.href; return }
      const h = ((it.links || [])[0] || {}).href || ""; if (/^#px/.test(h)) { const el_ = LR.px[+h.slice(3)]; if (el_) el_.click() } else if (h) location.href = h; return }
    const c = e.target.closest(".arr-card");
    if (c) { const i = +c.dataset.i, it = RU.items[i]; if (!it) return; pop.hidden = true;
      if (RU.touch && i !== RU.sel && ((it.links || []).length || c.classList.contains("arr-ic"))) { RU.touch = false; ruSel(i); return }      // сенсорный экран: первое касание — подробности на ободке, второе — открыть
      RU.touch = false; if (it.act) return it.act(); if (it.href) location.href = it.href; return }
    const b = e.target.closest(".arr-rb"); if (!b || b.disabled) return; const o = RU.rim[+b.dataset.b]; if (!o) return; const sp = RU.spec();
    if (o.href) { if (/^#px/.test(o.href)) { e.preventDefault(); const el_ = LR.px[+o.href.slice(3)]; if (el_) el_.click() } return }
    if (o.cinfo || o.tip) { if (!pop.hidden && pop._b === o.t) { pop.hidden = true; pop._b = ""; return } const it = RU.items[RU.sel] || {};
      pop.innerHTML = `<button type="button" class="arr-popx" aria-label="✕">✕</button>` + (o.cinfo ? `<p><b${it.tl ? ` lang="${escA(it.tl)}"` : ""}>${escH(it.ttl || "")}</b></p>${it.sub ? `<p>${escH(it.sub)}</p>` : ""}${it.chip ? `<p class="arr-popc"${it.tlc ? ` lang="${escA(it.tlc)}"` : ""}>${escH(it.chip)}</p>` : ""}` : `<p>${escH(o.t || "")}</p>`);
      pop.hidden = false; pop._cl = !!o.cinfo; pop._b = o.t; const r = b.getBoundingClientRect(); pop.style.left = Math.max(10, Math.min(innerWidth - 330, r.left < innerWidth / 2 ? r.right + 12 : r.left - 322)) + "px"; pop.style.top = Math.max(10, Math.min(innerHeight - 160, r.top - 10)) + "px"; return }
    if (o.info) { if (!pop.hidden) { pop.hidden = true; return } pop.innerHTML = `<button type="button" class="arr-popx" aria-label="✕">✕</button>${sp.info}`; pop.hidden = false;
      const r = b.getBoundingClientRect(); pop.style.left = Math.min(innerWidth - 330, r.right + 12) + "px"; pop.style.top = Math.max(10, r.top - 10) + "px"; return }
    pop.hidden = true;
    if (o.find) { RU.find = !RU.find; if (!RU.find && sp.search.q) { sp.search.set(""); RU.pg = 0 } return ruDraw(0) }
    if (o.pg) return ruPage(o.pg);
    if (o.fn) o.fn();
  }
  /* --- Архив на общем модуле --- */
  const arRingOk = ruOk;
  function arRingOff() { ruOff() }
  function arSpec() {
    const t = ART[lang()], k = ARK[lang()];
    const lvs = AR_LV.filter(v => AR.I.L.concat(AR.R.L).some(x => x.tl === AR.tl && arLv(x) === v) || (AR.m === "gr" && ((AR.GT || {})[AR.tl] || []).some(x => x.lv === v)));
    const re = d => { RU.pg = 0; arKeep(); ruDraw(d || 0) };
    const rim = [];
    [["th", "🔤"], ["gr", "🧩"], ["rl", "📌"]].forEach(([m, ico], i) => rim.push({ deg: -64 - i * 11, ico, t: k[m], m, on: AR.m === m && !AR.sel, fn: () => { AR.m = m; LS("sd_ar_m", m); AR.sel = null; AR.q = ""; RU.find = false; re() } }));
    if (AR.tls.length > 1) { const nt = AR.tl === "en" ? "de" : "en"; rim.push({ deg: -64 - 3 * 11 - 4, ico: AR.tl === "en" ? "🇬🇧" : "🇩🇪", t: k.lang + ": " + (t[nt] || ""), fn: () => { AR.tl = nt; LS("sd_ar_tl", nt); AR.lv = ""; LS("sd_ar_lv", ""); AR.sel = null; LX.C.tl = AR.tl; re() } }) }
    [""].concat(lvs).forEach((v, i) => rim.push({ deg: 66 + i * 10, ico: v || t.all, t: v || t.all, on: (AR.lv || "") === v, wide: 1, fn: () => { AR.lv = v; LS("sd_ar_lv", v); if (AR.sel && AR.sel.th && !arLessons().some(x => x.th === AR.sel.th)) AR.sel = null; re() } }));
    let info = `<p>${escH(AR.m === "rl" ? t.rlead : AR.m === "gr" ? k.glead : t.lead)}</p>`;
    if (AR.sel && AR.sel.th) { const ws = [...new Set(arLessons().filter(x => x.th === AR.sel.th).flatMap(x => x.w))].slice(0, 30); if (ws.length) info = `<p><b>${escH(t.wl)}:</b> <span lang="${AR.tl}">${ws.map(escH).join(" · ")}</span></p>` }
    const items = arItems().map(it => Object.assign({}, it, { tl: it.tl ? AR.tl : "", tlc: it.tlc ? AR.tl : "", href: it.a === "href" ? it.v : "",
      act: it.a === "th" ? () => { AR.sel = { th: it.v }; re(1) } : it.a === "g" ? () => { AR.sel = { g: it.v }; re(1) } : it.a === "x" ? () => arGo(it.v) : () => { arKeep(); location.href = it.v } }));
    return { label: [k.arch, AR.sel ? arSelName() : k[AR.m]].join(" · "), items, rim, info, none: AR.q ? t.nofind : AR.m === "rl" ? t.rnone : t.none,
      search: { q: AR.q, ph: t.find, set: q => { AR.q = q } }, back: AR.sel ? () => { AR.sel = null; re(-1) } : () => { location.href = BASE + "index.html#hw" }, after: () => { AR.pg = RU.pg; arKeep() } };
  }
  function arShow() { if (!AR || new URLSearchParams(location.search).get("x")) return; if (arRingOk()) arRingDraw(0); else { arRingOff(); arDraw() } }
  function arRingDraw(dir) { if (RU.spec !== arSpec) { RU.spec = arSpec; RU.pg = AR.pg || 0 } ruDraw(dir) }
  function arGo(x) { arKeep(); location.href = `archive.html?x=${encodeURIComponent(x)}&tl=${AR.tl}${AR.lv ? "&lv=" + encodeURIComponent(AR.lv) : ""}` }
  /* ===== ⭕ Главная, «Уроки» и страница урока в круге (13.12, этап 3): данные и разметку страниц не трогаем — читаем их пункты
     (карточки разделов, «Мои уроки», уроки, части урока) и показываем карточками в круге; заголовки, подзаголовки, пояснения — на ободке и под ℹ️,
     группы, уровни, поиск, «назад» — кнопками на ободке. Изменилась страница (уроки пришли, вход) — круг перерисовывается. ===== */
  const LRT = { uk: { home: "Sprich Deutsch", hw: "Уроки", lv: "Рівень", all: "Усі", find: "Пошук: назва уроку або теми…", none: "Тут поки порожньо.", copy: "🔗", copyT: "Копіювати посилання" },
                ru: { home: "Sprich Deutsch", hw: "Уроки", lv: "Уровень", all: "Все", find: "Поиск: название урока или темы…", none: "Здесь пока пусто.", copy: "🔗", copyT: "Копировать ссылку" } };
  const LR = { q: "", lv: (() => { try { return sessionStorage.getItem("sd_lr_lv") || "" } catch (e) { return "" } })(), px: [] };
  const lrTxt = e => (e ? e.textContent || "" : "").replace(/\s+/g, " ").trim();
  const lrPx = el => { LR.px.push(el); return "#px" + (LR.px.length - 1) };          // ссылка-посредник: нажатие уходит настоящему элементу страницы
  const lrDt = (h, s) => { const m = String(h || "").match(/\d{4}-(\d{2})-(\d{2})/), q = !m && String(s || "").match(/(\d{2})\.(\d{2})\.\d{4}/); return m ? m[2] + "." + m[1] : q ? q[1] + "." + q[2] : "" };      // дата урока: 23.12
  function lrMy() {                          // «📌 Мои уроки» (index.html): продолжить с того же места
    return [...document.querySelectorAll("#mylessons .myl")].map(m => { const a = m.querySelector(".lt");
      return { ttl: "📌 " + lrTxt(a && a.querySelector("b")), sub: lrTxt(a && a.querySelector("small")), href: a && a.getAttribute("href"), dt: lrDt(a && a.getAttribute("href")), cls: "arr-my",
        links: [...m.querySelectorAll(".mypath li")].map(li => { const x = li.querySelector("a"); return { t: (/ok/.test(li.className) ? "✓ " : "") + lrTxt(x && x.querySelector("b")), href: x && x.getAttribute("href"), cls: /next/.test(li.className) ? "nx" : /ok/.test(li.className) ? "ok" : "" } }) } });
  }
  function lrLsn(scope) {                     // уроки (.lsn) с уровнем из заголовков h4.llv
    const out = []; let lv = "";
    [...document.querySelectorAll(scope)].forEach(box => box.querySelectorAll("h4.llv,.lsn").forEach(e => {
      if (e.matches("h4")) { lv = lrTxt(e); return }
      const a = e.querySelector(".lt"), dn = e.querySelector(".ldone");
      out.push({ ttl: lrTxt(a && a.querySelector("b")), sub: lrTxt(a && a.querySelector("small")), chip: dn ? lrTxt(dn) : "", href: a && a.getAttribute("href"), dt: lrDt(a && a.getAttribute("href"), lrTxt(a && a.querySelector("small"))), lv, cls: e.classList.contains("ok") ? "arr-ok" : "",
        links: [...e.querySelectorAll(".lchips a")].map(x => ({ t: lrTxt(x), href: x.getAttribute("href"), cls: x.classList.contains("hwc") ? "hw" : "" })) }) }));
    return out;
  }
  function lrHub() {
    const L = LRT[lang()], hero = document.querySelector(".hero"), many = document.querySelector(".hero .many:not([hidden])");
    LR.px = []; const items = lrMy(), pt = window.SdBrain && window.SdBrain.ring && window.SdBrain.ring(); if (pt) items.unshift(pt);      // 24.12: 🏮 «Стежка дня» — первой
    const none = document.querySelector("#mylessons .mynone"); if (none) { const b = none.querySelector("button"); items.push({ ttl: lrTxt(none).replace(lrTxt(b), "").trim() || lrTxt(none), sub: "", links: b ? [{ t: lrTxt(b), href: lrPx(b) }] : [] }) }
    lrLsn("#mylessons").forEach(x => items.push(x));
    const ICO = { train: "🧠", sprint: "⚡", lvls: "🏔", hw: "📚", retell: "🗣", voc: "🎄", wd: "⚡" };
    document.querySelectorAll(".secs .sec").forEach(a => items.push({ ttl: (ICO[(a.querySelector("[data-ico]") || {}).dataset ? a.querySelector("[data-ico]").dataset.ico : ""] || "") + " " + lrTxt(a.querySelector("b")), sub: lrTxt(a.querySelector("small")), href: a.getAttribute("href"),
      act: a.getAttribute("href") === "#hw" ? () => { location.hash = "#hw" } : null }));
    return { label: L.home, items, ch: 1.2, info: `<p>${escH(lrTxt(hero && hero.querySelector("p")))}</p>` + (many ? `<p><a href="${escA(many.getAttribute("href"))}">${escH(lrTxt(many))}</a></p>` : "") };
  }
  function lrHw() {
    const L = LRT[lang()]; LR.px = [];
    const tabs = [...document.querySelectorAll(".lgtabs [data-g]")], rim = [];
    tabs.forEach((b, i) => { const tx = lrTxt(b), f = [...tx][0]; rim.push({ deg: -64 - i * 11, ico: /\p{Extended_Pictographic}|\p{Regional_Indicator}/u.test(f) ? tx.split(" ")[0] : L.all, t: tx, on: b.classList.contains("on"), m: "g" + i, fn: () => { b.click(); RU.pg = 0; setTimeout(() => ruDraw(0), 30) } }) });
    let items = lrMy();
    const none = document.querySelector("#mylessons .mynone"); if (none) { const b = none.querySelector("button"); items.push({ ttl: lrTxt(none).replace(lrTxt(b), "").trim() || lrTxt(none), links: b ? [{ t: lrTxt(b), href: lrPx(b) }] : [] }) }
    const ls = lrLsn("#mylessons,#lessons"), lvs = [...new Set(ls.map(x => x.lv).filter(Boolean))];
    if (LR.lv && !lvs.includes(LR.lv)) LR.lv = "";
    const q = arNorm(LR.q).trim();
    items = items.concat(ls.filter(x => !LR.lv || x.lv === LR.lv)).filter(x => !q || arNorm([x.ttl, x.sub].join(" ")).includes(q));
    if (lvs.length > 1) [""].concat(lvs).forEach((v, i) => rim.push({ deg: 66 + i * 10, ico: !v ? L.all : /^(Starter|[ABC][12])$/.test(v) ? (v === "Starter" ? "St" : v) : "?", t: v ? L.lv + " " + v : L.all, on: LR.lv === v, wide: 1, fn: () => { LR.lv = v; try { sessionStorage.setItem("sd_lr_lv", v) } catch (e) { } RU.pg = 0; ruDraw(0) } }));
    const h = document.querySelector(".hwhead"), ar = document.querySelector(".hwarch");
    const ng = document.querySelector(".hwnag a");
    if (ar) rim.push({ deg: -54, ico: "📦", t: lrTxt(ar), fn: () => { location.href = ar.getAttribute("href") } });      // 24.12: Архив упражнений — отсюда, а не из меню
    return { label: lrTxt(h && h.querySelector("h2")) || L.hw, items, rim, ch: 1.4, cw: .88, info: `<p>${escH(lrTxt(h && h.querySelector("span")))}</p>`, none: L.none, note: ng ? { t: lrTxt(ng), href: ng.getAttribute("href") } : null,
      search: { q: LR.q, ph: L.find, set: v => { LR.q = v } }, back: () => { location.hash = "" } };
  }
  function lrLesson() {
    const L = LRT[lang()], main = document.querySelector("main"); LR.px = [];
    const items = [...main.querySelectorAll(".part")].map(p => { const a = p.querySelector("a.go"), cp = p.querySelector(".cp");
      return { ttl: (/📚/.test(lrTxt(p.querySelector(".n"))) ? "📚 " : "") + (lrTxt(a && a.querySelector(".tx b")) || lrTxt(a)), sub: lrTxt(a && a.querySelector(".tx small")), href: a && a.getAttribute("href"), cls: p.classList.contains("hw") ? "arr-hw" : "",
        links: cp ? [{ t: L.copy, href: lrPx(cp), title: L.copyT }] : [] } });
    const cr = main.querySelector(".crumb a"), meta = main.querySelector(".meta");
    return { label: lrTxt(main.querySelector("h1")), items, ch: 1.15, info: `<p><b>${escH(lrTxt(main.querySelector("h1")))}</b></p>${meta ? `<p>${escH(lrTxt(meta))}</p>` : ""}`,
      back: cr ? () => { location.href = cr.getAttribute("href") } : null };
  }
  function lrGoethe() {                       // 🎓 «Экзамены» (words/#/goethe, gram.js goetheLessons)
    const L = LRT[lang()], ru = lang() === "ru", app = document.getElementById("app") || document; LR.px = [];
    const TY = [["dtz", "DTZ"], ["epd", "ЕПД"], ["msa", "MSA"], ["rsa", "RSA"], ["goethe|gb2t", "Goethe"]], ty = sl => (TY.find(([re]) => new RegExp("^(" + re + ")", "i").test(sl)) || [, "Goethe"])[1];
    const all = [...app.querySelectorAll(".gx-l")].map(c => { const a = c.querySelector("a"), sl = c.dataset.slug || "";
      return { ttl: lrTxt(a && a.querySelector("b")), sub: lrTxt(a && a.querySelector(".mute")), href: a && a.getAttribute("href"), ty: ty(sl), links: [...c.querySelectorAll(":scope>div>a")].map(x => ({ t: lrTxt(x), href: x.getAttribute("href"), cls: /Домашка/.test(lrTxt(x)) ? "hw" : "" })) } });
    const tys = TY.map(x => x[1]).filter(v => all.some(x => x.ty === v)); if (LR.ex && !tys.includes(LR.ex)) LR.ex = "";
    const rim = tys.length > 1 ? [""].concat(tys).map((v, i) => ({ deg: -64 - i * 11, ico: v || L.all, t: v || L.all, wide: 1, on: (LR.ex || "") === v, fn: () => { LR.ex = v; RU.pg = 0; ruDraw(0) } })) : [];
    const h = app.querySelector(".grhd"), gh = app.querySelector(".gx-h");
    return { label: lrTxt(h && h.querySelector("h1")) || (ru ? "Экзамены" : "Іспити"), items: all.filter(x => !LR.ex || x.ty === LR.ex), rim, ch: 1.4, cw: .88, none: L.none,
      info: `<p>${escH(lrTxt(h && h.querySelector("p")))}</p>${gh ? `<p>${escH(lrTxt(gh))}</p>` : ""}` };
  }
  /* ===== Корзинка, Заметки, «Нас много» в круге (13.12, итерация C): страница — линзой; заголовок — надписью на ободке; подзаголовок, примечания — под ℹ️;
     цифры («Нас много») — подписями на ободке; панели инструментов (#bar, #bar2: язык, группировка, действия) — кнопками на ободке ===== */
  function lrPageSpec() {
    const m = document.querySelector("main"); LR.px = []; const rim = [], mv = el => { if (el) el.classList.add("ru-mv"); return el };
    const h1 = m.querySelector("h1"), label = lrTxt(h1); mv(h1);
    const notes = [...m.querySelectorAll(":scope>p.sub,:scope>p.note,.sheet>p.hint")].filter(x => lrTxt(x)); notes.forEach(mv);
    [...m.querySelectorAll(".nums .num")].forEach((n, i) => { mv(n.closest(".nums")); rim.push({ deg: -118 - i * 14, ico: lrTxt(n.querySelector("b")) + " " + lrTxt(n.querySelector("span")), t: "", lab: 1, wide: 1 }) });
    let dr = 62, dl = -62;
    ["#bar", "#bar2"].forEach(sel => { const bar = m.querySelector(sel); if (!bar || bar.hidden || !lrTxt(bar)) return; mv(bar);
      bar.querySelectorAll("button,select,a").forEach(b => { if (b.tagName === "SELECT") return; const tx = lrTxt(b); if (!tx) return;
        const r = sel === "#bar"; rim.push({ deg: r ? dl : dr, ico: [...tx].length > 14 ? [...tx].slice(0, 13).join("") + "…" : tx, t: b.title || tx, wide: [...tx].length > 2 ? 1 : 0, on: b.classList.contains("on"), dis: !!b.disabled, fn: () => { b.click(); setTimeout(() => ruDraw(0), 60) } });
        if (r) dl -= 11; else dr += 11 }) });
    if (![...m.children].some(c => !c.classList.contains("ru-mv") && (lrTxt(c) || c.querySelector("img,input,textarea,canvas,svg")))) notes.forEach(x => x.classList.remove("ru-mv"));
    return { label, lens: m, rim, items: [], info: notes.filter(x => x.classList.contains("ru-mv")).map(x => `<p>${x.innerHTML}</p>`).join("") };
  }
  function lrPages() {
    if (EMBED || !document.querySelector("main")) return; const m = document.querySelector("main");
    const show = () => { if (ruOk()) ruShow(lrPageSpec, "page"); else { lensOff(); ruOff() } };
    const go = () => { try { show() } catch (e) { } addEventListener("resize", () => { clearTimeout(go._t); go._t = setTimeout(show, 120) });
      new MutationObserver(ms => { if (ms.every(x => x.type === "attributes" && x.attributeName === "class" && /ru-mv|ru-lens-el|ru-lp-/.test(x.target.className || ""))) return; clearTimeout(go._m); go._m = setTimeout(() => { if (RU.el) ruDraw(0) }, 120) })
        .observe(m, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ["class", "hidden"] }) };
    hold("ring"); const go1 = () => { try { go() } finally { rel("ring") } };      // 14.12: страницу показываем, когда круг собран
    if (window.SDR) go1(); else { const r = document.createElement("script"); r.src = BASE + "ring.js?v=8"; r.onload = r.onerror = go1; document.body.appendChild(r) }
  }
  function lrInit() {
    const k = where().key;
    if (k === "retell" || where().sec === "stats") return lrPages();      // 24.12: Корзинка и Заметки — обычной страницей: в круге текст становился мельче 12 px
    if (k === "goethe" || /\/words\//.test(location.pathname)) return lrWords();
    if (!["hub", "hw", "lesson"].includes(k) || EMBED) return;
    const spec = () => k === "lesson" ? lrLesson() : location.hash === "#hw" ? lrHw() : lrHub();
    const show = () => { if (ruOk()) ruShow(spec, (k === "lesson" ? "l" : location.hash) + "|" + LR.lv); else ruOff() };
    const go = () => { try { show() } catch (e) { } addEventListener("resize", () => { clearTimeout(go._t); go._t = setTimeout(show, 120) }); addEventListener("hashchange", () => { RU.pg = 0; RU.find = false; show() });
      ["mylessons", "lessons", "path"].forEach(id => { const el = document.getElementById(id); if (el) new MutationObserver(() => { clearTimeout(go._m); go._m = setTimeout(() => { if (RU.el) ruDraw(0) }, 120) }).observe(el, { childList: true, subtree: true }) }) };
    hold("ring"); const go1 = () => { try { go() } finally { rel("ring") } };      // 14.12: страницу показываем, когда круг собран
    if (window.SDR) go1(); else { const r = document.createElement("script"); r.src = BASE + "ring.js?v=8"; r.onload = r.onerror = go1; document.body.appendChild(r) }
  }
  /* ===== 🧠 Тренажёр в круге (13.12, итерация B). Одностраничное приложение words/: на каждом экране — круг.
     Карта тем и «Экзамены» — карточками; остальные экраны (главная тренажёра, тема, эпизод: знакомство / выбор / «скажи» / «напиши», профиль, Чтиво…) —
     «линзой»: содержимое экрана вписано в круг и масштабируется, а всё служебное уходит на ободок:
       шапка (флаг-профиль, ⭐ опыт, ⌂) — справа сверху; быстрые переходы (карта, повторить, дневник, профиль) — слева сверху; шаги эпизода — точками слева;
       ◀ ⏸ ▶ (navrow) — внизу; счётчик «Новое 1/10», прогресс — подписью внизу справа; уровень ▲ N ▼ — справа; заголовок и тема — надписью на ободке;
       источники и подзаголовки — под ℹ️. Элементы страницы не переносим — прячем (ru-mv) и нажимаем через посредников. ===== */
  const WQ = { map: "🗺", review: "🔁", diary: "📔", me: "👤", read: "📖", own: "🧺" };
  function lrWordsSpec() {
    const app = document.getElementById("app"); LR.px = []; const rim = [], L = LRT[lang()], ru = lang() === "ru";
    const mv = el => { if (el) el.classList.add("ru-mv"); return el };
    const pxb = (el, deg, ico, t, extra) => rim.push(Object.assign({ deg, ico, t: t || "", dis: !!el.disabled, on: el.classList.contains("on"), fn: () => el.click() }, extra || {}));
    /* шапка */
    const hd = app.querySelector("header.top"); let deg = 58;
    if (hd) { mv(hd); hd.querySelectorAll("a.chip,button.chip,span.chip").forEach(c => { if (c.closest(".sp")) return; const tx = lrTxt(c); if (!tx) return;
      if (c.tagName === "SPAN") rim.push({ deg, ico: tx, t: c.title || tx, lab: 1, wide: 1 }); else pxb(c, deg, tx, c.title || tx, { wide: [...tx].length > 2 ? 1 : 0 }); deg += 10 }) }
    /* быстрые переходы */
    const qk = [...app.querySelectorAll("nav.quick a")]; qk.forEach((a, i) => { mv(a.closest("nav.quick")); const k = ((a.getAttribute("href") || "").match(/#\/(\w+)/) || [])[1] || "";
      pxb(a, -50 - i * 10, WQ[k] || "•", lrTxt(a)) });
    /* шаги эпизода */
    const st = app.querySelector(".steps"); if (st) { mv(st); [...st.children].forEach((d, i) => rim.push({ deg: -104 - i * 7, ico: d.classList.contains("done") ? "✓" : d.classList.contains("on") ? "●" : "○", t: d.title || "", lab: 1, step: d.classList.contains("on") ? "on" : d.classList.contains("done") ? "done" : "" })) }
    /* ◀ ⏸ ▶ */
    const nr = app.querySelector(".navrow"); if (nr && nr.getClientRects) { const bs = [...nr.querySelectorAll("button")]; if (bs.length) { mv(nr);
      const A = bs.length === 1 ? [158] : bs.length === 2 ? [-158, 158] : bs.length === 3 ? [-158, 180, 158] : bs.map((_, i) => -160 + i * (320 / (bs.length - 1)));
      bs.forEach((b, i) => { const k = b.cloneNode(true); k.querySelectorAll(".lbl").forEach(x => x.remove()); pxb(b, A[i], lrTxt(k) || lrTxt(b), b.title || lrTxt(b), { main: b.classList.contains("main") }) }) } }
    /* строка-заголовок экранов Грамматики и Чтива (.rdhead): ← — на ободок, название — надписью, уровень и переходы (💪 ⚡ 📚) — кнопками на ободке */
    let rdT = ""; const rd = app.querySelector(".rdhead"); if (rd) { mv(rd); rdT = lrTxt(rd.querySelector(".rdt"));
      [...rd.querySelectorAll("a.chip,button.chip")].forEach((c, i) => { const tx = lrTxt(c); if (tx === "←") pxb(c, -44, "←", ru ? "Назад" : "Назад"); else pxb(c, 92 + i * 12, [...tx][0] === "💪" || [...tx][0] === "⚡" || [...tx][0] === "📚" ? tx.split(" ")[0] : tx, tx) });
      const lv = rd.querySelector(".lvb"); if (lv) rim.push({ deg: 128, ico: lrTxt(lv), t: "", lab: 1, wide: 1 }) }
    /* приветствие тренажёра (логотип и подзаголовок) — надписью и под ℹ️; подсказки «тапни, чтобы дальше» — подписью на ободке */
    const wl = app.querySelector(".welcome"); if (wl) { const lg = wl.querySelector(".logo"); if (lg) mv(lg); const wp = wl.querySelector("p.mute"); if (wp) { mv(wp); wp.classList.add("ru-note") } }
    app.querySelectorAll(".box.form>p.mute").forEach(x => { mv(x); x.classList.add("ru-note") });
    app.querySelectorAll(".grtap").forEach(x => { if (!lrTxt(x)) return; mv(x); rim.push({ deg: 150, ico: lrTxt(x), t: "", lab: 1, wide: 1 }) });
    /* цифры профиля (.stat) — подписями на ободке слева внизу */
    app.querySelectorAll(".stat").forEach(st_ => { mv(st_); [...st_.children].forEach((d, i) => rim.push({ deg: -118 - i * 13, ico: lrTxt(d.querySelector("b")) + " " + lrTxt(d).replace(lrTxt(d.querySelector("b")), "").trim(), t: "", lab: 1, wide: 1 })) });
    /* «Дальше» вне ряда ◀ ⏸ ▶ (после ответа) — на ободок справа внизу */
    if (!nr) [...app.querySelectorAll("#nx,button.nx,#go.next")].filter(b => !b.closest(".ru-mv")).slice(0, 1).forEach(b => { b.classList.add("ru-mv"); pxb(b, 158, "▶", lrTxt(b) || b.title, { main: 1 }) });
    /* карточка задания: вопрос задания — надписью на ободке, счётчик и «новый тип» — подписями */
    let kindT = ""; const kd = app.querySelector(".card .kind"); if (kd) { const k2 = kd.cloneNode(true); k2.querySelectorAll("small,.new").forEach(x => x.remove()); kindT = lrTxt(k2);
      const kc = kd.querySelector("small"), kn = kd.querySelector(".new"); if (kc && lrTxt(kc)) rim.push({ deg: 128, ico: lrTxt(kc), t: "", lab: 1, wide: 1 }); if (kn) rim.push({ deg: 140, ico: "✨ " + lrTxt(kn), t: "", lab: 1, wide: 1 }); mv(kd) }
    /* уровень ▲ N ▼ */
    const sw = app.querySelector(".lvsw"); if (sw) { mv(sw); const r = sw.querySelector("#lvR"), n = lrTxt(sw.querySelector("#lvN"));
      const hit = up => { const b = r.getBoundingClientRect(); r.dispatchEvent(new MouseEvent("click", { bubbles: true, clientY: b.height ? (up ? b.top + 1 : b.bottom - 1) : (up ? -1 : 1) })); setTimeout(() => ruDraw(0), 60) };
      rim.push({ deg: 92, ico: "▲", t: r.title, fn: () => hit(1) }, { deg: 102, ico: "Lvl " + n, t: "", lab: 1, wide: 1 }, { deg: 112, ico: "▼", t: r.title, fn: () => hit(0) }) }
    /* подписи внизу справа: счётчик, прогресс */
    const cnt = [...app.querySelectorAll(".qbar .cnt,.progress small")].filter(x => lrTxt(x)); cnt.forEach((c, i) => { mv(c.closest(".progress") || c); rim.push({ deg: 128 + i * 12, ico: lrTxt(c), t: "", lab: 1, wide: 1 }) });
    /* заголовок, тема, карточка ученика — надписью; подзаголовки и источники — под ℹ️ */
    const h1 = app.querySelector("h1"), sc = h1 && h1.closest(".box.scene"), sm = sc && sc.querySelector(":scope>small.mute"), hc = app.querySelector(".homecard");
    let label = ""; if (h1) { label = lrTxt(h1); mv(h1); if (sm) { label += " · " + lrTxt(sm); mv(sm) } }
    if (hc) { mv(hc); label = [lrTxt(hc.querySelector(".hname")), lrTxt(hc.querySelector("small"))].filter(Boolean).join(" · ") }
    const notes = [...app.querySelectorAll(":scope>p.mute,:scope>.mute.src,p.src,.ru-note")].filter(x => lrTxt(x)); notes.forEach(mv);
    if (sc && !lrTxt(sc).replace(lrTxt(h1), "").replace(lrTxt(sm), "").trim()) mv(sc);
    if (![...app.children].some(c => !c.classList.contains("ru-mv") && (lrTxt(c) || c.querySelector("img,input,textarea,button,canvas,svg")))) notes.forEach(x => x.classList.remove("ru-mv"));      // экран из одной строки-пояснения — она и есть пункт
    return { label: label || rdT || kindT || "Lern Wörter!", lens: app, rim, items: [], info: notes.filter(x => x.classList.contains("ru-mv")).length ? notes.filter(x => x.classList.contains("ru-mv")).map(x => `<p>${x.innerHTML}</p>`).join("") : "" };
  }
  function lrMap() {                          // 🗺 карта тем — карточками; уровни — на ободке
    const app = document.getElementById("app"), L = LRT[lang()]; LR.px = []; const items = [], lvs = []; let lv = "";
    app.querySelectorAll("h2,.tile").forEach(e => { if (e.matches("h2")) { lv = lrTxt(e); lvs.push(lv); return }
      const sp = e.querySelectorAll("span"), name = lrTxt(sp[sp.length - 1]), no = lrTxt(e.querySelector(".no"));
      items.push({ ttl: name, tl: "de", sub: [lv, no].filter(Boolean).join(" · "), lv, no, cls: /done|ok/.test(e.className) ? "arr-ok" : /cur|now|next/.test(e.className) ? "arr-my" : "", act: () => e.click() }) });
    if (LR.mlv && !lvs.includes(LR.mlv)) LR.mlv = "";
    const rim = lvs.length > 1 ? [""].concat(lvs).map((v, i) => ({ deg: 66 + i * 10, ico: v || L.all, t: v || L.all, wide: 1, on: (LR.mlv || "") === v, fn: () => { LR.mlv = v; RU.pg = 0; ruDraw(0) } })) : [];
    const home = app.querySelector("header.top a.home"); if (home) rim.push({ deg: -44, ico: "⌂", t: home.title || "", fn: () => home.click() });
    return { label: "Lern Wörter! · " + (lang() === "ru" ? "Карта тем" : "Карта тем"), items: items.filter(x => !LR.mlv || x.lv === LR.mlv), rim, none: L.none };
  }
  function lrWords() {                        // тренажёр — одностраничное приложение: круг на каждом экране (карточки или линза)
    if (EMBED) return; let obs = null;
    const kind = () => where().key === "goethe" ? "goethe" : /^#\/map/.test(location.hash) ? "map" : "lens";
    const show = () => { if (!ruOk()) { lensOff(); ruOff(); return } const k = kind();
      if (k === "goethe") { lensOff(); if (document.querySelector("#app .gx-l")) ruShow(lrGoethe, "goethe"); return }
      if (k === "map") { lensOff(); if (document.querySelector("#app .tile")) ruShow(lrMap, "map"); return }
      ruShow(lrWordsSpec, "lens:" + location.hash.split("?")[0]) };
    const watch = () => { const app = document.getElementById("app"); if (!app || obs) return;
      obs = new MutationObserver(ms => { if (ms.every(m => m.type === "attributes" && m.attributeName === "class" && m.target.classList && /ru-mv|ru-lens-el|ru-lp-/.test(m.target.className))) return;
        if (RU.el && ruOk() && ms.some(m => m.type === "childList" && m.target === app)) return reShow();      // 14.12: новый экран — в круг до первого кадра, без «голого» экрана
        clearTimeout(watch._t); watch._t = setTimeout(show, 90) });
      obs.observe(app, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ["class", "disabled"] }) };
    /* 14.12: экран тренажёра сменился — прячем его (html.sd-rehold), перестраиваем круг в ближайшем кадре и показываем уже в круге */
    const reShow = () => { const R_ = document.documentElement; R_.classList.add("sd-rehold"); clearTimeout(watch._t); cancelAnimationFrame(reShow._f);
      reShow._f = requestAnimationFrame(() => { try { show() } catch (e) { } R_.classList.remove("sd-rehold"); if (obs) obs.takeRecords() }) };
    const go = () => { watch(); try { show() } catch (e) { } addEventListener("hashchange", () => { RU.pg = 0; RU.find = false; setTimeout(show, 60) }); addEventListener("resize", () => { clearTimeout(go._t); go._t = setTimeout(show, 120) }) };
    hold("ring"); const go1 = () => { try { go() } finally { rel("ring") } };      // 14.12: страницу показываем, когда круг собран
    if (window.SDR) go1(); else { const r = document.createElement("script"); r.src = BASE + "ring.js?v=8"; r.onload = r.onerror = go1; document.body.appendChild(r) }
  }
  /* линза: экран приложения вписан в круг — ширину подбираем так, чтобы при наибольшем масштабе углы были внутри круга */
  function lensOff() { const R_ = document.documentElement; document.querySelectorAll(".ru-lp-off,.ru-lp-hid").forEach(x => x.classList.remove("ru-lp-off", "ru-lp-hid")); if (!R_.classList.contains("ru-lens")) return; R_.classList.remove("ru-lens"); document.querySelectorAll(".ru-lens-el").forEach(a => { a.classList.remove("ru-lens-el"); ["left", "top", "width", "zoom"].forEach(k => a.style.removeProperty(k)) }) }
  /* длинный список в линзе (корзинка, заметки…): пункты-«li» — страницами, чтобы шрифт не мельчал; листание — ‹ › на ободке */
  function lensUnits(el) { const L = [...el.querySelectorAll("li")].filter(li => !li.parentElement.closest("li") && !li.closest(".ru-mv")); return L.length >= 4 ? L : null }
  function lensPages(el, g) {
    const U = lensUnits(el); el._lp = null; if (!U) return 1;
    document.documentElement.classList.add("ru-lens"); el.classList.add("ru-lens-el");      // 14.12: при первом рисовании main ещё display:none (ar-ring без ru-lens) — высота 0, листания не было
    U.forEach(u => u.classList.remove("ru-lp-off")); el.querySelectorAll(".ru-lp-hid").forEach(x => x.classList.remove("ru-lp-hid"));
    const Rr = g.R - 18, w = Math.min(820, Math.round(Rr * 1.42)), z0 = .9; el.style.zoom = 1; el.style.width = w + "px";
    const hs = U.map(u => u.getBoundingClientRect().height + 8), tot = el.scrollHeight, hd = l => { const p = l && l.previousElementSibling; return p && !p.matches("ul,ol") ? p.getBoundingClientRect().height + 14 : 0 };
    const hMax = 2 * Math.sqrt(Math.max(0, Rr * Rr - (w * z0 / 2) ** 2)) / z0, bud = Math.max(120, hMax - 30);
    if (tot <= hMax) return 1;
    /* страница: пункты подряд, пока помещаются; новый список (группа) — плюс высота его заголовка */
    const P = []; let cur = [], s_ = 0, pl = null; U.forEach((u, i) => { const l = u.parentElement, add = hs[i] + (l !== pl || !cur.length ? hd(l) : 0);
      if (cur.length && s_ + add > bud) { P.push(cur); cur = []; s_ = 0; pl = null } const add2 = hs[i] + (l !== pl ? hd(l) : 0); cur.push(u); s_ += add2; pl = l }); if (cur.length) P.push(cur);
    el._lp = { U, P }; return P.length;
  }
  function lensShowPage(el, pg) {
    const L = el._lp; if (!L) return; const on = new Set(L.P[Math.max(0, Math.min(L.P.length - 1, pg))] || []);
    L.U.forEach(u => u.classList.toggle("ru-lp-off", !on.has(u)));
    el.querySelectorAll("ul,ol").forEach(l => { const vis = [...l.children].some(c => c.tagName === "LI" && !c.classList.contains("ru-lp-off")), hasU = L.U.some(u => u.parentElement === l); if (!hasU) return;
      l.classList.toggle("ru-lp-hid", !vis); let p = l.previousElementSibling; if (p && !p.matches("ul,ol") && !L.U.some(u => p.contains(u))) p.classList.toggle("ru-lp-hid", !vis);
      const par = l.parentElement; if (par && par !== el && [...par.children].every(c => c === l || c === p || !lrTxt(c) || c.classList.contains("ru-lp-hid"))) par.classList.toggle("ru-lp-hid", !vis) });
  }
  function lensFitApp(el, g) {
    const R_ = document.documentElement; R_.classList.add("ru-lens"); el.classList.add("ru-lens-el"); const Rr = g.R - 18; let best = null;
    el.style.zoom = 1;
    for (const k of [1.72, 1.56, 1.42, 1.28]) { const w = Math.min(820, Math.round(Rr * k)); el.style.width = w + "px"; const h = el.scrollHeight || 1;
      const z = Math.min(1.18, Rr / Math.sqrt((w / 2) ** 2 + (h / 2) ** 2)); if (!best || z > best.z + .01) best = { w, h, z } }
    const { w, h, z } = best; el.style.width = w + "px"; el.style.zoom = z.toFixed(4);
    el.style.left = ((g.cx - w * z / 2) / z).toFixed(1) + "px"; el.style.top = ((g.cy - h * z / 2) / z).toFixed(1) + "px";
  }
  /* ссылки-посредники в карточках (вход, «🔗 Копировать») — нажимают настоящую кнопку страницы */
  document.addEventListener("click", e => { const a = e.target.closest && e.target.closest('.arr-lk a[href^="#px"]'); if (!a) return; e.preventDefault(); e.stopPropagation(); const el = LR.px[+a.getAttribute("href").slice(3)]; if (el) el.click() }, true);

  /* ---- подборка: упражнения выбранного — страницей урока (play.js) ---- */
  async function arSet(x, o) {
    const t = ART[lang()], k = ARK[lang()], l = lang(), G = arG(), Ls = arLessons(), page = document.querySelector(".page.arx"), [ty, a1, a2] = x.split("~");
    let P = [], RP = [], title = "";
    if (ty === "th") { const xs = Ls.filter(L => L.th === a1); title = a1;
      if (a2 === "rl") RP = arRules(L2 => L2.th === a1);
      else xs.forEach(L => L.x.forEach(e => { if (a2 === "lex" ? e[1] === "lex" : a2 === "gall" ? e[1] === "gram" : e[1] === "gram" && e[3].includes(String(a2 || "").slice(2))) P.push([L, e]) }));
      title += " · " + (a2 === "lex" ? k.words : a2 === "rl" ? k.tbl.replace(/^📌\s*/, "") : a2 === "gall" ? k.gr : ((G[String(a2).slice(2)] || {})[l] || k.gr)) }
    else if (ty === "g" || ty === "rg") { const o2 = arGTopics(true).find(z => z.id === a1); title = a1 === "_" ? t.other : o2 ? o2.name : a1;
      RP = arRules((L2, r) => a1 === "_" ? !r.g.length : r.g.includes(a1));
      if (ty === "g") Ls.forEach(L => L.x.forEach(e => { if (e[1] === "gram" && e[3].includes(a1)) P.push([L, e]) })) }
    P.sort((a, b) => (b[0].d || "").localeCompare(a[0].d || ""));
    const N = 12, show = P.slice(o, o + N);
    await Promise.all([...new Set(show.map(p => p[0].s))].map(async s_ => {
      if (!AR.X[s_]) AR.X[s_] = await jfetch("archive/x/" + encodeURIComponent(s_) + ".json");
      if (!AR.C[s_]) { const raw = await jfetch("lessons/" + encodeURIComponent(s_) + "/check.json"); try { AR.C[s_] = raw && raw.d ? lxDec(raw.d, s_) : null } catch (e) { AR.C[s_] = null } } }));
    document.title = "📦 " + title + " · Sprich";
    let h = `<div class="chap"><h1 lang="${AR.tl}">📦 ${escH(title)}</h1></div>`;
    const src = new Set(show.map(p => p[0].s));
    h += `<p class="lead">${escH(k.setLead(show.length, src.size))}</p>`;
    (ty === "th" && a2 === "rl" || ty === "rg" || ty === "g" ? RP.slice(0, 6) : []).forEach(([L, r]) => {
      h += `<div class="sec">📌 ${escH((r.c && r.c[0]) || k.tbl)}</div><div class="rule" lang="${escA(L.l1 || "ru")}">${r.h}<p class="note">${escH(L.th)} · ${escH(arLv(L) || "")} · ${escH((L.d || "").split("-").reverse().join("."))}</p></div>` });
    if (show.length) h += `<div class="sec">${escH(k.arch + " · " + title)}</div>`;
    page.innerHTML = h; page.classList.add("arx-set");
    let i = 0;
    show.forEach(([L, e]) => {
      const X = AR.X[L.s], C = AR.C[L.s], E = C && C.ex[e[0]], html = X && X.ex[e[0]]; if (!html) return;
      const tp = document.createElement("template"); tp.innerHTML = html.trim(); const ex = tp.content.firstElementChild; if (!ex) return;
      const num = (String(e[0]).split(".")[0] || "1") + "." + (++i), n = ex.querySelector("h2 .num"); if (n) n.textContent = num;
      ex.setAttribute("lang", L.l1 || "ru"); ex.dataset.arSrc = L.s + "|" + e[0];
      const body = ex.querySelector(":scope>div:not(.side)") || ex; const nt = document.createElement("p"); nt.className = "note";
      nt.textContent = `📦 ${t.from}: ${L.th} · ${arLv(L) || ""} · ${(L.d || "").split("-").reverse().join(".")}`; body.appendChild(nt);
      if (E) { const old = Date.now() - new Date((L.d || "2000-01-01") + "T12:00:00").getTime() > 14 * 864e5; LX.C.ex[num] = Object.assign({}, E, { u: old }); Object.assign(LX.C.G, C.G || {}) }
      page.appendChild(ex);
    });
    if (!page.querySelector(".ex,.rule")) { page.insertAdjacentHTML("beforeend", `<p class="arx-wait">${escH(t.none)}</p>`); return }
    const more = P.length > o + N, qs = o2 => `archive.html?x=${encodeURIComponent(x)}&tl=${AR.tl}${AR.lv ? "&lv=" + encodeURIComponent(AR.lv) : ""}${o2 ? "&o=" + o2 : ""}`;
    page.insertAdjacentHTML("beforeend", `<div class="lnav"><a href="archive.html">← ${escH(k.arch)}</a>${more ? `<a class="next" href="${qs(o + N)}">${escH(k.more)} →</a>` : ""}</div>`);
    LX.C.tl = AR.tl; LX.slug = "arch";
    const css = document.createElement("link"); css.rel = "stylesheet"; css.href = BASE + "ia-layer.css?v=1"; document.head.appendChild(css);
    window.sdGmForce = true;
    const ia = document.createElement("script"); ia.src = BASE + "ia-layer.js?v=3"; ia.async = false; document.body.appendChild(ia);
    gmLoad();
  }

  /* ---- ✓ «Пройдено на уроке» (11.12, просьба преподавателя): преподаватель отмечает упражнения во время урока (видит и нажимает только он:
     act students → ok). Отметки — Code.gs v22 (лист «Пройдено», tools/report/gs/v22_report.js); по ним воскресный отчёт и урок-повторение
     (tools/review_lesson.py). Без сервера v22 отметки копятся на устройстве (sd_mk_<урок>) и уходят, когда он появится. ---- */
  const MKT = { uk: { mark: "☐ пройдено", done: "пройдено", tip: "Позначити: вправу пройдено на уроці (бачите тільки ви)", old: "Відмітки збережено на пристрої — сервер сайту ще не оновлено (потрібен Code.gs v22)" },
                ru: { mark: "☐ пройдено", done: "пройдено", tip: "Отметить: упражнение пройдено на уроке (видите только вы)", old: "Отметки сохранены на устройстве — сервер сайта ещё не обновлён (нужен Code.gs v22)" } };
  async function mkIsT() {
    const a = accGet(); if (!a) return false; const ck = "sd_ist_" + String(a.nick || "").toLowerCase(), c = LS(ck); if (c !== null) return c === "1";
    try { const r = await accCall({ type: "meet", act: "students", tok: a.tok }); LS(ck, r && r.ok ? "1" : "0"); return !!(r && r.ok) } catch (e) { return false }
  }
  async function mkInit() {
    if (where().key !== "lpart" || !(await mkIsT())) return;
    const slug = location.pathname.replace(/[^/]*$/, "").split("/").filter(Boolean).pop(), a = accGet(), K = "sd_mk_" + slug, Q = "sd_mkq_" + slug;
    let on = new Set(jparse(LS(K), []) || []), warned = false;
    const send = async (n, v) => { try { const r = await accCall({ type: "mark", act: "set", tok: a.tok, slug, ex: n, on: v ? 1 : 0 }); if (r && r.ok) return true } catch (e) { }
      const q = jparse(LS(Q), {}) || {}; q[n] = v ? 1 : 0; LS(Q, JSON.stringify(q));
      if (!warned) { warned = true; const t = document.createElement("div"); t.className = "spt-toast"; t.textContent = MKT[lang()].old; document.body.appendChild(t); setTimeout(() => t.remove(), 5000) } return false };
    const draw = () => document.querySelectorAll(".page>.ex").forEach(ex => {
      const h = ex.querySelector("h2"), n = ((h && h.querySelector(".num")) || {}).textContent; if (!h || !n || !n.trim()) return; const num = n.trim();
      let b = h.querySelector(".mk-b");
      if (!b) { b = document.createElement("button"); b.type = "button"; b.className = "mk-b"; h.appendChild(b);
        b.onclick = e => { e.stopPropagation(); const v = !on.has(num); v ? on.add(num) : on.delete(num); LS(K, JSON.stringify([...on])); draw(); send(num, v) } }
      const v = on.has(num); b.classList.toggle("on", v); b.textContent = v ? "✓ " + MKT[lang()].done : MKT[lang()].mark; b.title = MKT[lang()].tip; ex.classList.toggle("mk-done", v) });
    draw();
    const q = jparse(LS(Q), null); if (q) { LS(Q, JSON.stringify({})); for (const n in q) await send(n, !!q[n]) }
    try { const r = await accCall({ type: "mark", act: "get", tok: a.tok, slug }); if (r && r.ok && Array.isArray(r.ex)) { r.ex.forEach(n => on.add(n)); LS(K, JSON.stringify([...on])); draw() } } catch (e) { }
  }
  function lxMarks() { const t = LXT[lang()]; document.querySelectorAll(".lx-go").forEach(b => { const ex = b.closest("[data-lx]"), s = ex && LX && LX.st[ex.dataset.lx]; b.textContent = t.go + (s && s.r ? " ✓" : "") }) }
  /* ---- Интерактив упражнений урока (05.12, просьба преподавателя «это же не скан учебника»):
     сопоставление — линиями (нажми слева, потом справа, или протяни линию; буква в квадрате ставится сама);
     «Собери предложение» (части через « / ») — кирпичиками: тянешь или нажимаешь, они встают в том порядке, как их кладёшь;
     коллаж — клик по клетке отмечает её и показывает пример употребления из «Словаря коллажа» (ключи 1 → check.json, поле col; перевод примера — после домашки).
     Ответы хранятся как раньше: буква в поле .cb1, предложение — в скрытом поле .lx-bkv; проверка, баллы и ключи — прежние (lxCheck). */
  const LXI = {
    uk: { mhint: "Натисни ліворуч, потім праворуч — або протягни лінію", bhint: "Тягни або натискай шматочки — вони стануть у тому порядку, як ти їх кладеш",
          ph: "Клади шматочки сюди…", col: "👆 Натисни на малюнок — приклад уживання слова", lock: "🔒 переклад — після домашки", say: "Послухати" },
    ru: { mhint: "Нажми слева, потом справа — или протяни линию", bhint: "Тяни или нажимай кусочки — они встанут в том порядке, как ты их кладёшь",
          ph: "Клади кусочки сюда…", col: "👆 Нажми на картинку — пример употребления слова", lock: "🔒 перевод — после домашки", say: "Послушать" } };
  /* сопоставление линиями */
  function lxMatch(ex, F) {
    const m = ex.querySelector(".match"); if (!m || m.classList.contains("lx-mline")) return;
    const cells = [...m.children], Lc = [], Rc = [];
    for (let i = 0; i + 2 < cells.length; i += 3) { Lc.push(cells[i]); Rc.push(cells[i + 2]) }
    const ins = F.map(f => f.el[0]), letter = c => ((c.querySelector(".n") || {}).textContent || "").trim().replace(/[.)]/g, "").toLowerCase();
    m.classList.add("lx-mline"); m.insertAdjacentHTML("beforebegin", `<p class="lx-ihint">${LXI[lang()].mhint}</p>`);
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg"); svg.setAttribute("class", "lx-lines"); svg.setAttribute("aria-hidden", "true"); m.prepend(svg);
    Lc.forEach((c, i) => { c.classList.add("lx-ml"); c.dataset.mi = i; c.tabIndex = 0; c.setAttribute("role", "button") });
    Rc.forEach((c, j) => { c.classList.add("lx-mr"); c.dataset.mj = j; c.tabIndex = 0; c.setAttribute("role", "button") });
    let sel = null, tmp = null;
    const busy = () => ex.classList.contains("lx-checked");
    const link = (i, j) => { const lt = letter(Rc[j]), was = (ins[i].value || "").trim().toLowerCase() === lt;
      ins.forEach((x, k) => { if (k !== i && (x.value || "").trim().toLowerCase() === lt) x.value = "" }); ins[i].value = was ? "" : lt; sel = null; lxSave(ex); draw() };
    const tap = c => { if (busy()) return;
      const side = c.classList.contains("lx-ml") ? "l" : "r", k = +(side === "l" ? c.dataset.mi : c.dataset.mj);
      if (sel && sel.side !== side) { side === "l" ? link(k, sel.k) : link(sel.k, k); return }
      sel = sel && sel.side === side && sel.k === k ? null : { side, k }; draw() };
    const xy = (el, end) => { const r = el.getBoundingClientRect(), b = m.getBoundingClientRect(); return [end === "l" ? r.right - b.left + 3 : r.left - b.left - 3, r.top - b.top + Math.min(r.height / 2, 15)] };
    const path = (a, b) => { const dx = Math.max(24, (b[0] - a[0]) / 2); return `M${a[0]} ${a[1]} C${a[0] + dx} ${a[1]} ${b[0] - dx} ${b[1]} ${b[0]} ${b[1]}` };
    function draw() {
      const W = m.scrollWidth, H = m.scrollHeight; svg.setAttribute("width", W); svg.setAttribute("height", H); svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
      let s = "";
      ins.forEach((x, i) => { const v = (x.value || "").trim().toLowerCase(), j = Rc.findIndex(c => letter(c) === v); if (!v || j < 0 || !Lc[i]) return;
        const cbx = Lc[i].nextElementSibling, a = xy(cbx && (cbx.classList.contains("cb") || cbx.classList.contains("cb1")) && getComputedStyle(cbx).visibility !== "hidden" ? (cbx.matches("input") ? cbx : cbx.querySelector("input,.lx-in") || cbx) : Lc[i], "l"), b = xy(Rc[j], "r"), col = x.classList.contains("bad") ? "#C0573E" : x.classList.contains("ok") ? "#4E9A5B" : KID[i % 6];
        s += `<path d="${path(a, b)}" fill="none" stroke="${col}" stroke-width="3" stroke-linecap="round" opacity=".85"${x.classList.contains("bad") ? ' stroke-dasharray="7 6"' : ""}/>` +
             `<circle cx="${a[0]}" cy="${a[1]}" r="5" fill="${col}"/><circle cx="${b[0]}" cy="${b[1]}" r="5" fill="${col}"/>` });
      if (tmp) s += `<path d="M${tmp[0][0]} ${tmp[0][1]} L${tmp[1][0]} ${tmp[1][1]}" stroke="#857E73" stroke-width="2.5" stroke-dasharray="5 5" fill="none"/>`;
      svg.innerHTML = s;
      Lc.concat(Rc).forEach(c => { const side = c.classList.contains("lx-ml") ? "l" : "r", k = +(side === "l" ? c.dataset.mi : c.dataset.mj);
        c.classList.toggle("on", !!sel && sel.side === side && sel.k === k);
        c.classList.toggle("linked", side === "l" ? !!(ins[k].value || "").trim() : ins.some(x => (x.value || "").trim().toLowerCase() === letter(c))) });
    }
    let st = null;
    m.addEventListener("pointerdown", e => { const c = e.target.closest(".lx-ml,.lx-mr"); if (!c || busy() || e.button) return; st = { c, x: e.clientX, y: e.clientY, mv: false } });
    m.addEventListener("pointermove", e => { if (!st) return; if (!st.mv && Math.hypot(e.clientX - st.x, e.clientY - st.y) < 7) return;
      if (!st.mv) { st.mv = true; try { m.setPointerCapture(e.pointerId) } catch (er) { } }
      const b = m.getBoundingClientRect(); tmp = [xy(st.c, st.c.classList.contains("lx-ml") ? "l" : "r"), [e.clientX - b.left, e.clientY - b.top]]; draw(); e.preventDefault() });
    const up = e => { if (!st) return; const s0 = st; st = null; tmp = null;
      if (!s0.mv) { tap(s0.c); return }
      const t = (document.elementFromPoint(e.clientX, e.clientY) || { closest: () => null }).closest(".lx-ml,.lx-mr");
      if (t && t.closest(".match") === m && t.classList.contains("lx-ml") !== s0.c.classList.contains("lx-ml")) {
        const l = s0.c.classList.contains("lx-ml") ? s0.c : t, r = l === s0.c ? t : s0.c; link(+l.dataset.mi, +r.dataset.mj) } else draw() };
    m.addEventListener("pointerup", up); m.addEventListener("pointercancel", () => { st = null; tmp = null; draw() });
    m.addEventListener("keydown", e => { const c = e.target.closest(".lx-ml,.lx-mr"); if (c && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); tap(c) } });
    ins.forEach(x => x.addEventListener("input", () => draw()));
    if (window.ResizeObserver) { const ro = new ResizeObserver(() => draw()); ro.observe(m); ex._mlRo = ro }
    ex._mlDraw = draw; draw();
  }
  /* «Собери предложение»: части пункта через « / » → кирпичики */
  function lxBrickParts(p) {
    let t = ""; for (const n of p.childNodes) { if (n.nodeType === 1 && n.tagName === "BR") break;
      if (n.nodeType === 1 && (n.classList.contains("n") || n.classList.contains("emo") || n.classList.contains("gap"))) continue; t += n.textContent }
    if (/[\[\]→]/.test(t)) return null;
    const parts = t.split(/\s+\/\s+/).map(s => s.trim()).filter(Boolean); return parts.length >= 3 ? parts : null;
  }
  const bkTok = s => String(s || "").toLowerCase().replace(/[„“”"«»]/g, "").replace(/([,.!?;:])/g, " $1 ").split(/\s+/).filter(Boolean);
  function bkSentence(parts) { let s = parts.join(" ").replace(/\s+([,.!?;:])/g, "$1").trim(); return s ? s[0].toUpperCase() + s.slice(1) : "" }
  const EN_C2 = [[/\bwon[’']t\b/gi, "will not"], [/\bcan[’']t\b/gi, "can not"], [/\bcannot\b/gi, "can not"], [/\b(\w+)n[’']t\b/gi, "$1 not"], [/\b(i)[’']m\b/gi, "$1 am"],
    [/\b(\w+)[’']re\b/gi, "$1 are"], [/\b(\w+)[’']ve\b/gi, "$1 have"], [/\b(\w+)[’']ll\b/gi, "$1 will"], [/\b(he|she|it|that|there|what|where|who|how|here|this)[’']s\b/gi, "$1 is"]];
  function lxBkCmp(v, alts) {             // 18.12: в английском «do not» = «don't», «they are» = «they're» (кирпичики и ключ пишут по-разному)
    if (LX && LX.C && LX.C.tl === "en") { const x = s_ => EN_C2.reduce((a, [r, t_]) => a.replace(r, t_), String(s_ || "")); v = x(v); alts = alts.map(x) }
    const n = x => lxN(x).replace(/[,;:]/g, " ").replace(/\s+/g, " ").trim(), lo = x => x ? x[0].toLowerCase() + x.slice(1) : x, a = lo(n(v)); if (!a) return "empty";
    return alts.filter(Boolean).some(b => lo(n(b)) === a) ? "ok" : "bad";
  }
  function lxBrick(ex, p, parts, gap) {
    const t = LXI[lang()], src = document.createElement("span"); src.className = "lx-bksrc";
    const nodes = []; for (const n of [...p.childNodes]) { if (n.nodeType === 1 && n.tagName === "BR") break;
      if (n.nodeType === 1 && (n.classList.contains("n") || n.classList.contains("emo"))) continue; nodes.push(n) }
    if (nodes.length) { nodes[0].before(src); nodes.forEach(n => src.appendChild(n)) }
    const inp = document.createElement("input"); inp.type = "text"; inp.className = "lx-in lx-bkv"; inp.tabIndex = -1; inp.setAttribute("aria-hidden", "true");
    if (gap) { gap.replaceWith(inp); inp._gap = gap } else p.appendChild(inp);
    const w = document.createElement("div"); w.className = "lx-bk";
    w.innerHTML = `<div class="lx-bk-ans" data-ph="${escH(t.ph)}"></div><div class="lx-bk-bank">${parts.map((s, i) => `<span class="lx-tile" data-i="${i}" tabindex="0" role="button" lang="${LX.C.tl}">${escH(s)}</span>`).join("")}</div>`;
    inp.after(w);
    const ans = w.querySelector(".lx-bk-ans"), bank = w.querySelector(".lx-bk-bank"), busy = () => ex.classList.contains("lx-checked");
    const put = () => { inp.value = bkSentence([...ans.querySelectorAll(".lx-tile")].map(x => x.textContent)); lxSave(ex) };
    const home = tile => { const i = +tile.dataset.i, after = [...bank.querySelectorAll(".lx-tile")].find(x => +x.dataset.i > i); after ? after.before(tile) : bank.appendChild(tile) };
    const tap = tile => { if (busy()) return; if (tile.parentElement === bank) ans.appendChild(tile); else home(tile); put() };
    let st = null, ghost = null, ph = null;
    const spot = (zone, x, y) => { const ts = [...zone.querySelectorAll(".lx-tile:not(.lx-hold)")];
      for (const c of ts) { const r = c.getBoundingClientRect(); if (y < r.top - 4) return c; if (y <= r.bottom + 4 && x < r.left + r.width / 2) return c } return null };
    w.addEventListener("pointerdown", e => { const tile = e.target.closest(".lx-tile"); if (!tile || busy() || e.button) return; st = { tile, x: e.clientX, y: e.clientY, mv: false } });
    w.addEventListener("pointermove", e => { if (!st) return;
      if (!st.mv) { if (Math.hypot(e.clientX - st.x, e.clientY - st.y) < 6) return; st.mv = true; try { w.setPointerCapture(e.pointerId) } catch (er) { }
        const r = st.tile.getBoundingClientRect(); st.dx = e.clientX - r.left; st.dy = e.clientY - r.top;
        ghost = st.tile.cloneNode(true); ghost.className = "lx-tile lx-flying"; document.body.appendChild(ghost); st.tile.classList.add("lx-hold");
        ph = document.createElement("span"); ph.className = "lx-ph"; ph.style.width = r.width + "px" }
      e.preventDefault(); ghost.style.left = e.clientX - st.dx + "px"; ghost.style.top = e.clientY - st.dy + "px";
      const el = document.elementFromPoint(e.clientX, e.clientY), zone = el && el.closest(".lx-bk-ans,.lx-bk-bank");
      if (zone && zone.closest(".lx-bk") === w) { const b = spot(zone, e.clientX, e.clientY); b ? b.before(ph) : zone.appendChild(ph) } else if (ph.parentNode) ph.remove() });
    const up = () => { if (!st) return; const s0 = st; st = null;
      if (!s0.mv) { tap(s0.tile); return }
      if (ghost) ghost.remove(); ghost = null; s0.tile.classList.remove("lx-hold");
      if (ph && ph.parentNode) { if (ph.parentNode === bank) { ph.remove(); home(s0.tile) } else ph.replaceWith(s0.tile) } ph = null; put() };
    w.addEventListener("pointerup", up); w.addEventListener("pointercancel", () => { if (ghost) ghost.remove(); ghost = null; if (ph) ph.remove(); ph = null; if (st) st.tile.classList.remove("lx-hold"); st = null });
    w.addEventListener("keydown", e => { const tile = e.target.closest(".lx-tile"); if (!tile || busy()) return;
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); tap(tile); return }
      if (tile.parentElement === ans && (e.key === "ArrowLeft" || e.key === "ArrowRight")) { e.preventDefault();
        const sib = e.key === "ArrowLeft" ? tile.previousElementSibling : tile.nextElementSibling; if (sib) { e.key === "ArrowLeft" ? sib.before(tile) : sib.after(tile); tile.focus(); put() } } });
    w._sync = () => {                         // восстановить порядок кирпичиков по сохранённому предложению
      [...ans.querySelectorAll(".lx-tile")].forEach(home);
      const v = bkTok(inp.value), pool = [...bank.querySelectorAll(".lx-tile")].map(x => ({ x, t: bkTok(x.textContent) })).sort((a, b) => b.t.length - a.t.length);
      let i = 0; while (i < v.length) { const k = pool.findIndex(q => q.t.length && q.t.every((s, j) => v[i + j] === s));
        if (k < 0) { i++; continue } ans.appendChild(pool[k].x); i += pool[k].t.length; pool.splice(k, 1) } };
    w._mark = () => { w.classList.toggle("ok", inp.classList.contains("ok")); w.classList.toggle("bad", inp.classList.contains("bad")) };
    if (!ex.querySelector(".lx-ihint.bk")) (ex.querySelector(".it") || p).insertAdjacentHTML("beforebegin", `<p class="lx-ihint bk">${t.bhint}</p>`);
    return inp;
  }
  /* коллаж: клик по клетке → пример употребления из «Словаря коллажа» */
  function lxCollage() {
    const col = LX && LX.C && LX.C.col, im = document.querySelector(".page img.collage"); if (!col || !col.length || !im || im._lxc) return; im._lxc = 1;
    const n = col.length, cols = LX.C.cg ? LX.C.cg[0] : 5, rows = LX.C.cg ? LX.C.cg[1] : Math.ceil(n / cols), t = LXI[lang()], tl = LX.C.tl || "de";
    const box = im.parentElement; if (getComputedStyle(box).position === "static") box.style.position = "relative";
    const mk = document.createElement("i"); mk.className = "lx-cmark"; mk.hidden = true; box.appendChild(mk);
    im.classList.add("lx-cimg"); im.title = t.col; (box.closest(".it") || box).insertAdjacentHTML("afterend", `<p class="lx-ihint col">${t.col}</p>`);
    const clean = w => String(w || "").split(/[,/(]/)[0].replace(/\s+/g, " ").trim();
    im.addEventListener("click", e => {
      const r = im.getBoundingClientRect(), c = Math.min(cols - 1, Math.floor((e.clientX - r.left) / r.width * cols)), rw = Math.min(rows - 1, Math.floor((e.clientY - r.top) / r.height * rows)), i = rw * cols + c, W = col[i];
      if (!W) return;
      const cw = im.offsetWidth / cols, chh = im.offsetHeight / rows;
      Object.assign(mk.style, { left: im.offsetLeft + c * cw + "px", top: im.offsetTop + rw * chh + "px", width: cw + "px", height: chh + "px" }); mk.hidden = false;
      const U = lxUnlocked(), sw = clean(W.w);
      const html = `<div class="lx-cpop"><p class="lx-cw"><b lang="${tl}">${escH(W.w)}</b> <button type="button" class="lx-say" data-s="${escH(sw)}" title="${t.say}">🔊</button></p>` +
        (W.x ? `<p class="lx-cx"><span lang="${tl}">${escH(W.x)}</span> <button type="button" class="lx-say" data-s="${escH(W.x)}" title="${t.say}">🔊</button></p>` : "") +
        (W.xt ? (U ? `<p class="lx-ct">${escH(W.xt)}</p>` : `<p class="lx-ct lock">${t.lock}</p>`) : "") + `</div>`;
      const P = popOpen({ html, anchor: mk, label: sw, onClose: () => { mk.hidden = true } });
      P.card.querySelectorAll(".lx-say").forEach(b => b.onclick = ev => { ev.stopPropagation(); speakW(b.dataset.s, tl) });
      speakW(sw, tl);
    });
  }
  /* «✏️ Онлайн» — упражнение всплывает окном поверх страницы; на месте остаётся его копия, страница не сдвигается */
  function lxPop(ex) {
    if (ex.classList.contains("lx-float")) return;
    const ghost = ex.cloneNode(true); ghost.classList.add("lx-ghost"); ghost.removeAttribute("data-lx"); ghost.setAttribute("aria-hidden", "true"); ghost.inert = true;
    ex.before(ghost); ex.classList.add("lx-float");
    popOpen({ el: ex, label: ((ex.querySelector("h2") || {}).textContent || "").replace(LXT[lang()].go, "").trim(), onClose: () => {
      if (LX.st[ex.dataset.lx]) { clearTimeout(lxT); lxStore() }
      lxClose(ex); ex.classList.remove("lx-float"); ghost.remove(); lxMarks(); lxRefresh() } });
    lxOpen(ex); ex.scrollTop = 0;
  }
  /* ---- Всплывающие окна (3.12): «Грамматика задания» и «✏️ Онлайн» открываются поверх текста, без перехода на другую страницу.
     popOpen({html, anchor} — маленькое окно рядом с кнопкой (на телефоне — снизу листком) | {el} — сам элемент становится окном).
     Закрыть: ✕, Esc, нажатие мимо окна. Окна могут лежать друг на друге (правило поверх упражнения). */
  const POP = [];
  function popOpen(o) {
    const t = LXT[lang()], z = 3000 + POP.length * 10, back = document.createElement("div");
    back.className = "sd-pop-back"; back.style.zIndex = z; document.body.appendChild(back);
    let card = o.el;
    if (!card) { card = document.createElement("div"); card.className = "sd-pop " + (o.kind === "frame" ? "sd-pop-frame" : "sd-pop-tip"); card.innerHTML = `<div class="sd-pop-in"></div>`; document.body.appendChild(card) }
    else card.classList.add("sd-pop", "sd-pop-ex");
    card.insertAdjacentHTML("afterbegin", `<button type="button" class="sd-pop-x" aria-label="${t.close}" title="${t.close}">✕</button>`);
    card.style.zIndex = z + 1; card.setAttribute("role", "dialog"); card.setAttribute("aria-modal", "true"); if (o.label) card.setAttribute("aria-label", o.label); card.tabIndex = -1;
    const P = { card, back, o, prev: document.activeElement, r: o.anchor ? o.anchor.getBoundingClientRect() : null };
    POP.push(P); document.documentElement.classList.add("sd-pop-on");
    back.onclick = () => popClose(P); card.querySelector(":scope>.sd-pop-x").onclick = () => popClose(P);
    if (o.html != null) popSet(P, o.html);
    requestAnimationFrame(() => { back.classList.add("in"); card.classList.add("in") });
    card.focus({ preventScroll: true });
    return P;
  }
  window.sitePop = { open: o => popOpen(o), set: (P, h) => popSet(P, h), close: P => popClose(P) };     // 📌 помітки на полях (mn.js)
  function popSet(P, html) { P.card.querySelector(".sd-pop-in").innerHTML = html; popPlace(P) }
  function popPlace(P) {
    const c = P.card, r = P.r; if (P.o.el || P.o.kind === "frame") return;
    if (innerWidth < 640 || !r) { c.classList.add("sheet"); c.style.left = c.style.top = ""; return }
    c.classList.remove("sheet");
    const w = c.offsetWidth, h = c.offsetHeight, H = innerHeight;
    let x = r.left - w - 14, y = r.top - 14;                       // слева от кнопки — поверх текста упражнения
    if (x < 10) { x = Math.max(10, Math.min(innerWidth - w - 10, r.left + r.width / 2 - w / 2)); y = r.bottom + h + 18 < H ? r.bottom + 8 : r.top - h - 8 }
    c.style.left = Math.round(x) + "px"; c.style.top = Math.round(Math.max(10, Math.min(H - h - 10, y))) + "px";
  }
  function popClose(P) {
    while (POP.includes(P)) {
      const q = POP.pop(); q.back.remove(); if (q.timer) clearInterval(q.timer);
      const x = q.card.querySelector(":scope>.sd-pop-x"); if (x) x.remove();
      if (q.o.el) { q.card.classList.remove("sd-pop", "sd-pop-ex", "in"); ["role", "aria-modal", "aria-label", "tabindex"].forEach(a => q.card.removeAttribute(a)); q.card.style.zIndex = "" } else q.card.remove();
      if (q.o.onClose) q.o.onClose();
      if (q.prev && q.prev.isConnected && q.prev.focus) q.prev.focus({ preventScroll: true });
    }
    if (!POP.length) document.documentElement.classList.remove("sd-pop-on");
  }
  document.addEventListener("keydown", e => {
    const P = POP[POP.length - 1]; if (!P) return;
    if (e.key === "Escape") { e.preventDefault(); return popClose(P) }
    if (e.key === "Tab") { const f = [...P.card.querySelectorAll("button,input,textarea,select,a[href],[tabindex]:not([tabindex='-1'])")].filter(x => !x.disabled && x.offsetParent !== null);
      if (!f.length) return; if (e.shiftKey && (document.activeElement === f[0] || !P.card.contains(document.activeElement))) { e.preventDefault(); f[f.length - 1].focus() }
      else if (!e.shiftKey && (document.activeElement === f[f.length - 1] || !P.card.contains(document.activeElement))) { e.preventDefault(); f[0].focus() } return }
    if (P.key && !/^(INPUT|TEXTAREA)$/.test((e.target || {}).tagName || "")) P.key(e);
  });
  addEventListener("resize", () => POP.forEach(popPlace));
  /* ---- 📚 Грамматика задания во всплывающем окне: правило (шпаргалка), грани, «в этом задании», 💪 мини-тренировка (6 заданий), ⚡ бліц 60 с ----
     Данные темы — words/data/gram/<язык>.json (те же, что в разделе Грамматика). Баллы — как в Грамматике: gram:<язык>:<тема>:mini|blitz:<день>. */
  const GD = {};
  const grLoadTl = tl => { if (!GD[tl]) GD[tl] = jfetch(BASE + "words/data/gram/" + tl + ".json"); return GD[tl].then(d => d || []) };
  /* язык темы: в части урока — из ключа урока; иначе — язык тренажёра; если такой темы там нет — другой язык */
  async function grFind(g, tl) {
    const first = tl || (LX && LX.C.tl) || LS("wr_cur_tl") || "de", order = [first, first === "en" ? "de" : "en"];
    for (const l of order) { const D = (await grLoadTl(l)).find(x => x.id === g); if (D) return [D, l] }
    return [null, first];
  }
  const gX = s => String(s == null ? "" : s).replace(/\{([^{}]*)\|\|([^{}]*)\}/g, (m, r, u) => lang() === "ru" ? r : u);
  const gShuf = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1));[a[i], a[j]] = [a[j], a[i]] } return a };
  const gTok = w => w.replace(/^[.,!?;:—–«»„“”"()]+|[.,!?;:—–«»„“”"()]+$/g, "");
  const gDay = () => new Date().toISOString().slice(0, 10);
  document.addEventListener("click", e => { const b = e.target.closest && e.target.closest("[data-gp]"); if (!b) return; e.preventDefault(); grPop(b.dataset.gp, b.dataset.g, b, b.dataset.tl) });
  async function grPop(kind, g, anchor, tl) {
    const t = LXT[lang()], l = lang(), top = POP[POP.length - 1];
    let P = top && top.gram ? top : null;
    if (!P) { P = popOpen({ html: "", anchor, label: t.gram }); P.gram = true }
    if (P.timer) { clearInterval(P.timer); P.timer = 0 } P.key = null; P.run = null;
    if (kind === "here") { const w = anchor.closest(".lx-gram"), E = w && LX && LX.C.ex[w.dataset.ex]; return popSet(P, `<div class="sd-gp-h"><b>${t.here}</b></div><p class="sd-gp-p">${escH(E && E.fac || "")}</p>`) }
    const G0 = (LX && LX.C.G || {})[g];
    if (G0) popSet(P, `<div class="sd-gp-h"><b>${escH(G0[l] || G0.t || "")}</b></div><p class="sd-gp-p mute">${t.load}</p>`); else popSet(P, `<p class="sd-gp-p mute">${t.load}</p>`);
    const [D, gl] = await grFind(g, tl); if (!POP.includes(P)) return;
    const G = D ? { t: D.t, lv: D.lv, uk: D.uk, ru: D.ru, f: D.facets } : G0 || {}; P.tl = gl;
    const head = `<div class="sd-gp-h"><b>${escH(G[l] || G.t || "")}</b><small lang="${gl}">${escH(G.t || "")}${G.lv ? " · " + G.lv : ""}</small></div>`;
    const facets = F => `<ul class="sd-gp-f">${(F || []).map(f => `<li><b lang="${gl}">${escH(f[0])}</b> — ${escH(l === "ru" ? f[1] : f[2])}</li>`).join("")}</ul>`;
    const nav = cur => `<div class="sd-gp-nav">${[["rule", "📖 " + t.rule], ["drill", t.drill], ["blitz", t.blitz]].filter(x => x[0] !== cur && (x[0] === "rule" || D)).map(([k, s]) => `<button type="button" class="sd-gp-b" data-gp="${k}" data-g="${g}" data-tl="${gl}">${s}</button>`).join("")}</div>`;
    if (kind === "facets" || !D) return popSet(P, head + facets(G.f) + (D ? nav("facets") : ""));
    if (kind === "rule") return popSet(P, head + (D.table && D.table.length ? `<table class="sd-gp-t" lang="${gl}">${D.table.map(r => `<tr>${r.map(c => `<td>${escH(gX(c))}</td>`).join("")}</tr>`).join("")}</table>` : facets(D.facets)) + nav("rule"));
    if (kind === "drill") return grMini(P, D, head, nav);
    if (kind === "blitz") return grBlitz(P, D, head, nav);
  }
  function grMini(P, D, head, nav) {
    const t = LXT[lang()], l = lang(), tl = P.tl, F = D.facets || [];
    const W = gShuf((D.drill || []).filter(d => d[0] === "g" && d[1].split("___").length === 2 && !/[→—]/.test(d[1]) && !/[…—]/.test(d[2]))).slice(0, 3)
      .map(d => ({ s: gX(d[1]), h: gX(d[3] || ""), alts: d[2].split("/").map(x => x.trim()), f: d[4] }));
    const Q = gShuf(D.quiz || []).slice(0, 6 - W.length).map(q => ({ s: gX(q[0]), o: gShuf(q[1].map(gX)), alts: [gX(q[1][q[2]])], why: l === "ru" ? q[3] : q[4] }));
    const items = gShuf(W.concat(Q)); let i = 0, ok = 0;
    const rule = it => it.why ? escH(it.why) : F[it.f] ? `<b lang="${tl}">${escH(F[it.f][0])}</b> — ${escH(l === "ru" ? F[it.f][1] : F[it.f][2])}` : "";
    const step = () => {
      if (i >= items.length) {
        const p = ok ? ptsAdd(`gram:${tl}:${D.id}:mini:${gDay()}`, ok, D.t) : 0;
        return popSet(P, head + `<div class="sd-md-res"><b>${t.res(ok, items.length)}</b>${p ? ` <span>${t.pts(p)}</span>` : ""}</div>` +
          `<div class="sd-gp-nav"><button type="button" class="sd-gp-b on" data-gp="drill" data-g="${D.id}" data-tl="${tl}">↻ ${t.again}</button></div>` + nav("drill").replace('class="sd-gp-nav"', 'class="sd-gp-nav sub"'));
      }
      const it = items[i], gap = `<span class="sd-md-gap">${it.o ? "?" : ""}</span>`, s = escH(it.s).replace("___", it.o ? gap : `<input class="sd-md-in" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="${i + 1}">`);
      popSet(P, head + `<div class="sd-md"><div class="sd-md-top"><span>${t.drill} · ${i + 1} / ${items.length}</span><i style="--p:${Math.round(i / items.length * 100)}%"></i></div>
        <p class="sd-md-s" lang="${tl}">${s}${it.h ? ` <span class="sd-md-h">(${escH(it.h)})</span>` : ""}</p>` +
        (it.o ? `<div class="sd-md-o" lang="${tl}">${it.o.map(o => `<button type="button" class="sd-md-ob">${escH(o)}</button>`).join("")}</div>`
          : (tl === "de" ? `<div class="sd-md-k">${["ä", "ö", "ü", "ß"].map(k => `<button type="button" tabindex="-1">${k}</button>`).join("")}</div>` : "") + `<button type="button" class="sd-gp-b on sd-md-chk">${t.ent}</button>`) +
        `<div class="sd-md-w" role="status"></div></div>`);
      const c = P.card, w = c.querySelector(".sd-md-w"), inp = c.querySelector(".sd-md-in");
      const done = (v, btn) => {
        if (c.querySelector(".sd-md").classList.contains("done")) return;
        const r = lxCmp(v, it.alts), good = r === "ok" || r === "case" || r === "typo"; if (good) ok++;
        c.querySelector(".sd-md").classList.add("done", good ? "ok" : "no");
        if (inp) { inp.readOnly = true; inp.classList.add(good ? "ok" : "bad") }
        c.querySelectorAll(".sd-md-ob").forEach(b => { b.disabled = true; if (lxN(b.textContent) === lxN(it.alts[0])) b.classList.add("right"); else if (b === btn) b.classList.add("wrong") });
        const full = escH(it.s.replace("___", it.alts[0]));
        w.innerHTML = good ? `✓ ${r === "typo" ? `${t.typo}: <b lang="${tl}">${escH(it.alts[0])}</b>` : ""}` : `✗ <b lang="${tl}">${full}</b><br><small>${rule(it)}</small>`;
        const chk = c.querySelector(".sd-md-chk"); if (chk) chk.remove(); const kb = c.querySelector(".sd-md-k"); if (kb) kb.remove();
        w.insertAdjacentHTML("beforeend", `<div><button type="button" class="sd-gp-b on sd-md-next">${t.next}</button></div>`);
        const nx = w.querySelector(".sd-md-next"); nx.onclick = () => { i++; step() }; nx.focus({ preventScroll: true }); popPlace(P);
      };
      c.querySelectorAll(".sd-md-ob").forEach(b => b.onclick = () => done(b.textContent, b));
      if (inp) {
        inp.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); if (inp.readOnly) { i++; step() } else if (inp.value.trim()) done(inp.value) } };
        c.querySelector(".sd-md-chk").onclick = () => inp.value.trim() ? done(inp.value) : inp.focus();
        c.querySelectorAll(".sd-md-k button").forEach(b => b.onclick = () => { if (inp.readOnly) return; const a = inp.selectionStart ?? inp.value.length, z = inp.selectionEnd ?? a;
          inp.value = inp.value.slice(0, a) + b.textContent + inp.value.slice(z); inp.focus(); inp.setSelectionRange(a + 1, a + 1) });
        inp.style.width = Math.max(4, Math.min(18, Math.max(...it.alts.map(a => a.length)) + 2)) + "ch";
        if (matchMedia("(pointer:fine)").matches) inp.focus({ preventScroll: true });
      }
    };
    step();
  }
  function grBlitz(P, D, head, nav) {
    const t = LXT[lang()], l = lang(), tl = P.tl;
    const fixE = d => { const out = []; d[1].split(/\s+/).forEach(w => { if (gTok(w) !== d[2]) return out.push(w); if (d[3]) return out.push(w.replace(d[2], d[3]));
      const tail = w.slice(w.indexOf(d[2]) + d[2].length); if (tail && out.length) out[out.length - 1] += tail }); return out.join(" ") };
    const pool = [], seen = new Set(), add = (s, good, fix) => { s = gX(s).replace(/\s+/g, " ").trim(); if (!s || seen.has(s) || /___|…|→/.test(s)) return; seen.add(s); pool.push({ s, good, fix: fix ? gX(fix) : "" }) };
    (D.drill || []).forEach(d => { if (d[0] === "e") { add(d[1], false, fixE(d)); add(fixE(d), true) }
      if (d[0] === "m") { add(d[1], d[3].includes("1"), d[3] === "2" ? d[2] : ""); add(d[2], d[3].includes("2"), d[3] === "1" ? d[1] : "") } });
    (D.quiz || []).forEach(q => { const good = q[0].replace("___", q[1][q[2]]); add(good, true); const bad = q[1].filter((o, k) => k !== q[2]); if (bad.length) add(q[0].replace("___", bad[Math.floor(Math.random() * bad.length)]), false, good) });
    const list = gShuf(pool);
    popSet(P, head + `<p class="sd-gp-p">⚡ ${t.bsub}</p><div class="sd-gp-nav"><button type="button" class="sd-gp-b on sd-bz-go">${t.bstart}</button></div>`);
    P.card.querySelector(".sd-bz-go").focus({ preventScroll: true });
    P.card.querySelector(".sd-bz-go").onclick = () => {
      let i = 0, sc = 0, n = 0, busy = false; const end = Date.now() + 60000, miss = [], run = P.run = {};
      const finish = () => { if (P.run !== run) return; P.run = null; clearInterval(P.timer); P.timer = 0; P.key = null;
        const p = sc ? ptsAdd(`gram:${tl}:${D.id}:blitz:${gDay()}`, sc, D.t) : 0;
        popSet(P, head + `<div class="sd-md-res"><b>${t.res(sc, n)}</b>${p ? ` <span>${t.pts(p)}</span>` : ""}</div>` +
          (miss.length ? `<ul class="sd-bz-miss" lang="${tl}">${miss.slice(0, 5).map(m => `<li><s>${escH(m.s)}</s> <small lang="${l}">${m.good ? t.bright : t.bwrong}</small>${m.fix ? `<br>→ <b>${escH(m.fix)}</b>` : ""}</li>`).join("")}</ul>` : `<p class="sd-gp-p">${t.none}</p>`) +
          `<div class="sd-gp-nav"><button type="button" class="sd-gp-b on" data-gp="blitz" data-g="${D.id}" data-tl="${tl}">↻ ${t.again}</button></div>` + nav("blitz").replace('class="sd-gp-nav"', 'class="sd-gp-nav sub"')) };
      const show = () => {
        if (Date.now() >= end || i >= list.length) return finish();
        const it = list[i];
        popSet(P, head + `<div class="sd-bz"><div class="sd-bz-t"><i></i></div><p class="sd-bz-s" lang="${tl}">${escH(it.s)}</p>
          <div class="sd-bz-b"><button type="button" class="ok" data-a="1">${t.bok}</button><button type="button" class="no" data-a="0">${t.bno}</button></div><small>${sc} / ${n}</small></div>`);
        const ans = a => { if (busy) return; busy = true; const good = (a === "1") === it.good; n++; if (good) sc++; else miss.push(it);
          const c = P.card.querySelector(".sd-bz"); if (c) c.classList.add(good ? "ok" : "no"); setTimeout(() => { busy = false; i++; if (POP.includes(P) && P.run === run) show() }, good ? 250 : 650) };
        P.card.querySelectorAll(".sd-bz-b button").forEach(b => b.onclick = () => ans(b.dataset.a));
        P.key = e => { if (e.key === "ArrowLeft" || e.key === "1") ans("1"); if (e.key === "ArrowRight" || e.key === "0") ans("0") };
        tick();
      };
      const tick = () => { const b = P.card.querySelector(".sd-bz-t i"); if (b) b.style.width = Math.max(0, (end - Date.now()) / 600) + "%"; if (Date.now() >= end && !busy) finish() };
      P.timer = setInterval(tick, 200); show();
    };
  }
  /* ---- Правило сайта (3.12): дополнительные ссылки никогда не уводят со страницы — то, на что они ведут, открывается окном поверх.
     Тема Грамматики — коротким окном (grPop), любая другая страница сайта — в окне-рамке (?embed=1: без шапки и помощника).
     Переходом остаются только навигация: шапка, главная и ссылки на главной, ход урока (.lnav, a.go, a.next, части одного урока), «← назад»,
     переходы внутри одного раздела тренажёра, ссылки с data-nav. Чужие сайты — в новой вкладке (страница остаётся). */
  const NAVSEL = ".sitebar,.lnav,a.go,a.next,[data-nav]";
  const spaSec = h => { const a = String(h || "").replace(/^#\/?/, "").split(/[/?]/).filter(Boolean)[0] || ""; return /^(gram|tx|goethe|read)$/.test(a) ? a : "train" };
  document.addEventListener("click", e => {
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    const a = e.target.closest && e.target.closest("a[href]"); if (!a || a.hasAttribute("download")) return;
    const raw = a.getAttribute("href") || ""; if (!raw || (raw[0] === "#" && !/^#\//.test(raw))) return;         // якорь на этой же странице
    let u; try { u = new URL(raw, location.href) } catch (x) { return }
    if (!/^https?:$/.test(u.protocol)) return;
    const site = new URL(BASE, location.href);
    if (u.origin !== site.origin || !u.pathname.startsWith(site.pathname)) { a.target = "_blank"; a.rel = "noopener"; return }
    const samePage = u.pathname === location.pathname && u.search.replace(/[?&]embed=1/, "") === location.search.replace(/[?&]embed=1/, "");
    if (EMBED) { if (!samePage) { e.preventDefault(); u.searchParams.set("embed", "1"); location.href = u.href } return }   // в окне — остаёмся в окне
    if (a.closest(NAVSEL) || /^\s*←/.test(a.textContent)) return;
    const rel = u.pathname.slice(site.pathname.length), here = location.pathname.slice(site.pathname.length);
    if (/^(index\.html)?$/.test(rel) || /^(index\.html)?$/.test(here)) return;                                    // главная и её меню
    if (samePage && !/^#\//.test(u.hash)) return;
    if (/^lessons\//.test(rel) && u.pathname.replace(/[^/]*$/, "") === location.pathname.replace(/[^/]*$/, "")) return;   // части одного урока
    const isW = /^words\/(index\.html)?$/.test(rel), h = u.hash.replace(/^#\/?/, "");
    if (isW && !h) return;                                                                                            // главная тренажёра
    if (isW && samePage && spaSec(u.hash) === spaSec(location.hash)) return;                                         // ход внутри раздела
    e.preventDefault();
    const m = isW && h.match(/^gram\/([\w-]+)(?:\/(test|blitz))?\/?$/);
    if (m && !/^(exam|vs)-/.test(m[1])) return grPop(m[2] === "test" ? "drill" : m[2] || "rule", m[1], a);
    framePop(u, a);
  });
  function framePop(u, a) {
    u = new URL(u.href); u.searchParams.set("embed", "1");
    const name = (a.textContent || "").replace(/\s+/g, " ").replace(/[→↗]/g, "").trim().slice(0, 80);
    popOpen({ kind: "frame", label: name, html: `<iframe class="sd-pop-if" src="${escH(u.href)}" title="${escH(name)}"></iframe>` });
  }
  /* ---- 📌 Прогресс ученика по урокам (3.12) ----
     sd_lp = { L: {<урок>: {t, at, hw, n, p:{1:мс,2:мс,3:мс}, x:{1:[проверено,всего]}}}, H: {<файл домашки>: {at, ms, s:начата, d:сдана}} }.
     Время на части урока — только когда вкладка видна и ученик что-то делал последние 10 минут (шаг 10 с). Вошедший — копия в облаке (ключ lx_sd_progress — его пропускает Code.gs v12; слияние по максимуму).
     Главная → «Уроки»: вверху «Мої уроки» (index.html), под ними — остальные. Домашка не сдана, а на уроке ≥15+15 мин или ≥20 мин на части —
     при каждом заходе на сайт (раз за сеанс) помощник напоминает и даёт ссылку на домашку. */
  const lpGet = () => { const o = jparse(LS("sd_lp"), null) || {}; return { L: o.L || {}, H: o.H || {} } };
  let lpPutT = 0;
  /* в облако — только после того, как на этой странице слили облачную копию (accSync → lpReady): иначе новое устройство затёрло бы прогресс с других устройств (10.12) */
  let lpPulled = false, lpDirty = false;
  const lpSet = (o, cloud) => { LS("sd_lp", JSON.stringify(o)); if (!accGet()) return; if (!lpPulled) { lpDirty = true; return }
    if (cloud || Date.now() - lpPutT > 60000) { lpPutT = Date.now(); accPut("lx_sd_progress", o) } };
  function lpReady(pushed) { lpPulled = true; if (lpDirty && !pushed) { lpPutT = Date.now(); accPut("lx_sd_progress", lpGet()) } lpDirty = false }
  function lpMerge(a, b) {
    if (!b) return a; const o = { L: Object.assign({}, a.L), H: Object.assign({}, a.H) };
    for (const k in b.L || {}) { const x = o.L[k], y = b.L[k]; if (!x) { o.L[k] = y; continue }
      const p = Object.assign({}, x.p); for (const i in y.p || {}) p[i] = Math.max(p[i] || 0, y.p[i] || 0);
      const xx = Object.assign({}, x.x); for (const i in y.x || {}) if (!xx[i] || (y.x[i][0] || 0) > (xx[i][0] || 0)) xx[i] = y.x[i];
      o.L[k] = Object.assign({}, x, y.at > x.at ? y : {}, { p, x: xx, at: Math.max(x.at || 0, y.at || 0) }) }
    for (const k in b.H || {}) { const x = o.H[k], y = b.H[k]; o.H[k] = !x ? y : { at: Math.max(x.at || 0, y.at || 0), ms: Math.max(x.ms || 0, y.ms || 0), s: x.s || y.s, d: x.d || y.d, full: x.full || y.full } }
    return o;
  }
  const lpBase = u => decodeURIComponent(String(u || "").split("#")[0].split("?")[0].split("/").pop());
  const lpTick = fn => { let ms = 0; setInterval(() => { if (document.visibilityState !== "visible" || Date.now() - lastAct > 600000) return; ms += 10000; fn(10000) }, 10000);
    addEventListener("pagehide", () => { const o = lpGet(); lpSet(o, true) }) };
  async function lpTrack() {
    if (EMBED) return; const w = where();
    if (w.key === "lpart" || w.key === "lesson") {
      const dir = location.pathname.replace(/[^/]*$/, ""), slug = decodeURIComponent(dir.split("/").filter(Boolean).pop() || ""), part = +((location.pathname.match(/part(\d)\.html$/) || [])[1] || 0);
      const M = await jfetch(dir + "meta.json") || {};
      const touch = () => { const o = lpGet(), L = o.L[slug] = o.L[slug] || { p: {}, x: {} };
        L.t = M.title || L.t || document.title; L.hw = M.hw ? lpBase(M.hw) : L.hw || ""; L.n = M.nparts || L.n || 2; L.lv = M.stufe || M.level || L.lv || ""; L.at = Date.now(); L.p = L.p || {}; L.x = L.x || {};
        if (part && LX && LX.slug === slug) { const tot = document.querySelectorAll(".lx-go").length, dn = Object.values(LX.st).filter(s => s && s.r).length; if (tot) L.x[part] = [Math.min(dn, tot), tot] }
        return o };
      lpSet(touch(), true);
      if (part) lpTick(d => { const o = touch(); o.L[slug].p[part] = (o.L[slug].p[part] || 0) + d; lpSet(o) });
    }
  }
  function lpHw(file, started) {                // страница домашки: время и «начата»
    if (EMBED || !file) return;
    const up = (d, s) => { const o = lpGet(), H = o.H[file] = o.H[file] || {}; H.at = Date.now(); H.ms = (H.ms || 0) + (d || 0); if (s) H.s = 1; return o };
    lpSet(up(0, started()), true); lpTick(d => lpSet(up(d, started())));
  }
  function lpHwDone(file, score, full) { const o = lpGet(), H = o.H[file] = o.H[file] || {}; H.d = score || "✓"; H.s = 1; H.at = Date.now(); if (full) H.full = 1; lpSet(o, true) }
  /* домашка урока сдана целиком (все разделы): sd_lessons (учётная запись; старые записи без поля full — сданы до 3.12, считаем целыми) или sd_lp */
  function hwFull(f) { if (!f) return false; const L = Object.values(lessonsDone()).find(x => x && x.file === f); if (L && L.full !== false) return true; const H = lpGet().H[f]; return !!(H && H.full) }
  /* домашки, о которых пора напомнить: не сдана и урок «отсидели» */
  function lpOwed() {
    const o = lpGet();
    return Object.entries(o.L).filter(([k, L]) => { if (!L.hw || hwFull(L.hw)) return false;          // сдана не вся домашка — тоже напоминаем
      const m = i => (L.p && L.p[i] || 0) / 60000, mx = Math.max(m(1), m(2), m(3));
      return (m(1) >= 15 && m(2) >= 15) || mx >= 20 }).sort((a, b) => (b[1].at || 0) - (a[1].at || 0));
  }
  /* 24.12 (просьба преподавателя): напоминание о домашке — не облачко поверх страницы, а строка вверху «Уроков» (в круге — .arr-note) и точка на «Уроках» в меню */
  const NAG = { uk: { t: n => `Домашку не здано: ${n}`, more: n => `і ще ${n}`, dot: "Є нездана домашка" }, ru: { t: n => `Домашка не сдана: ${n}`, more: n => `и ещё ${n}`, dot: "Есть несданная домашка" } };
  function lpNag() {
    if (EMBED || IN_MEET || isHost()) return; const list = lpOwed(), t = NAG[lang()], tab = bar.querySelector('.sb-tab[data-k="hw"]'), old = document.querySelector(".hwnag"), hh = document.getElementById("hw");
    if (tab) { let d = tab.querySelector(".sb-dot"); if (!list.length) { if (d) d.remove() } else if (!d) { d = document.createElement("i"); d.className = "sb-dot"; d.title = t.dot; tab.appendChild(d) } }
    if (!hh) return; const L = list[0] && list[0][1], ttl = L ? t.t(String(L.t || "").split(" · ")[0]) + (list.length > 1 ? `, ${t.more(list.length - 1)}` : "") : "";
    if (old && old.dataset.t === ttl) return; if (old) old.remove();
    if (L) { const e = document.createElement("p"); e.className = "hwnag"; e.dataset.t = ttl; e.innerHTML = `<a href="${BASE}${encodeURIComponent(L.hw)}"><span>${escH(ttl)}</span></a>`; hh.after(e) }
    if (RU.el && !document.documentElement.classList.contains("gm-ring") && location.hash === "#hw") ruDraw(0);
  }
  addEventListener("sd-bar", () => { try { lpNag() } catch (e) { } }); addEventListener("sd-acc-data", () => { try { lpNag() } catch (e) { } }); addEventListener("pageshow", () => { try { lpNag() } catch (e) { } });
  /* ---- 🔑 Ключи к упражнениям и доп. упражнения (3.12): зарегистрированному ученику — после того, как сдана вся домашка урока (hwFull).
     До этого онлайн-проверка показывает только ✓ / ✗ и счёт (без правильных ответов, пояснений из ключа и образцов).
     Грамматика задания (правило, грани, «в этом задании») и стикеры со словами — всем и всегда. Защита — от подглядывания, не от взлома (ключ на клиенте). */
  function lxUnlocked() { return !!(accGet() && LX && LX.hw && hwFull(LX.hw)) }
  function lxLockHtml(short) {
    const t = LXT[lang()], H = LX && LX.hw ? lpGet().H[LX.hw] : null, part = H && H.d && !H.full;
    const go = LX && LX.hwUrl ? `<a class="lx-lgo" data-nav href="${escH(LX.hwUrl)}">${t.lockGo} →</a>` : "";
    return short ? `<div class="lx-lock">${t.lockShort}${go ? " · " + go : ""}</div>`
      : `<div class="sd-gp-h"><b>${t.lockT}</b></div><p class="sd-gp-p">${!LX || !LX.hw ? t.lockNo : part ? t.lockPart : t.lockP}</p>${go ? `<div class="sd-gp-nav">${go.replace('class="lx-lgo"', 'class="sd-gp-b on"')}</div>` : ""}`;
  }
  function lxKeys(ex, btn) {
    const t = LXT[lang()], E = LX.C.ex[ex.dataset.lx], tl = LX.C.tl;
    if (!lxUnlocked()) return popOpen({ html: lxLockHtml(), anchor: btn, label: t.lockT });
    const hc = ex.querySelector("h2").cloneNode(true); hc.querySelectorAll("button").forEach(b => b.remove()); const h = [...hc.childNodes].map(n => n.textContent.trim()).filter(Boolean).join(" ");
    const items = (E.a || []).map(a => `<li><span lang="${tl}">${escH(a.a)}</span>${a.alt && a.alt.length ? ` <small>· ${a.alt.map(escH).join(" · ")}</small>` : ""}${a.n ? `<br><i>${escH(a.n)}</i>` : ""}</li>`).join("");
    popOpen({ html: `<div class="sd-gp-h"><b>🔑 ${escH(h)}</b><small>${E.m === "open" || E.m === "text" ? t.sample.replace(":", "") : t.key}</small></div><ol class="sd-key">${items}</ol>`, anchor: btn, label: t.key });
  }
  function lxKeyMarks() { document.querySelectorAll(".lx-key").forEach(b => { b.textContent = (lxUnlocked() ? "🔑 " : "🔒 ") + LXT[lang()].key }) }
  addEventListener("sd-acc-data", () => { if (LX) { lxKeyMarks(); document.querySelectorAll(".lx-checked").forEach(ex => lxCheck(ex, true)) } xLock() });
  /* доп. упражнения урока (meta.extra → extraN.html): на странице урока карточка «+» и сама страница — под замком до сданной домашки */
  async function xLock() {
    if (EMBED) return; const w = where(); if (w.key !== "lesson" && !(w.key === "lpart" && /\/extra\d*\.html$/.test(location.pathname))) return;
    const dir = location.pathname.replace(/[^/]*$/, ""), M = await jfetch(dir + "meta.json"); if (!M || !(M.extra || []).length) return;
    /* страница с "open": true в meta.extra (lesson_publish.py --extra-open) — без замка, всем */
    const me = M.extra.find(x => location.pathname.endsWith("/" + x.file));
    if (w.key !== "lesson" && me && me.open) { document.documentElement.classList.remove("x-locked-page"); const c0 = document.querySelector(".x-cover"); if (c0) c0.remove(); return }
    const t = LXT[lang()], hw = M.hw ? lpBase(M.hw) : "", open = !!(accGet() && hw && hwFull(hw));
    const box = `<div class="x-lock"><b>${t.xLock}</b><p>${accGet() ? (M.hw ? t.xP : t.lockNo) : t.xNeed}</p>${!accGet() ? `<button type="button" class="sd-gp-b on x-in">${lang() === "ru" ? "Войти" : "Увійти"}</button>` : M.hw ? `<a class="sd-gp-b on" data-nav href="${escH(M.hw)}">${t.lockGo} →</a>` : ""}</div>`;
    if (w.key === "lesson") {
      M.extra.filter(x => !x.open).forEach(x => document.querySelectorAll(`a[href$="${x.file}"]`).forEach(a => { const card = a.closest(".card,.part,li,div") || a;
        card.classList.toggle("x-locked", !open);
        if (!open && !a.dataset.xl) { a.dataset.xl = 1; a.addEventListener("click", e => { if (card.classList.contains("x-locked")) { e.preventDefault(); e.stopPropagation(); const P = popOpen({ html: box, anchor: a, label: t.xLock }); const b = P.card.querySelector(".x-in"); if (b) b.onclick = () => { popClose(P); accOpen("login", t.xNeed) } } }, true) } }));
    } else {
      document.documentElement.classList.toggle("x-locked-page", !open);
      let c = document.querySelector(".x-cover"); if (open) { if (c) c.remove(); return }
      if (!c) { c = document.createElement("div"); c.className = "x-cover"; document.body.appendChild(c) }
      c.innerHTML = box; const b = c.querySelector(".x-in"); if (b) b.onclick = () => accOpen("login", t.xNeed);
    }
  }
  /* ---- 🏷 Стикеры со словами упражнения (3.12): сбоку у каждого упражнения части урока — до 4 слов с переводом, всем и всегда.
     Сначала слова урока (meta.words / тема тренажёра), потом слова уровня урока (wkGet); слова из [вариантов] и упражнения на сами слова (1.1, 1.2, сопоставление) — без стикеров. */
  function lkStickers() {
    if (EMBED || where().key !== "lpart" || !document.querySelector(".page>.ex")) return;
    const io = new IntersectionObserver(es => es.forEach(en => { if (!en.isIntersecting) return; io.unobserve(en.target); lkStick(en.target).catch(() => { }) }), { rootMargin: "400px 0px" });
    document.querySelectorAll(".page>.ex").forEach(ex => { const n = ((ex.querySelector("h2 .num") || {}).textContent || "").trim();
      if (/^1\.[12]$/.test(n) || ex.querySelector(".match,.cb") || ex.classList.contains("lx-ghost")) return; io.observe(ex) });
  }
  /* 15.12 (просьба преподавателя): перевод слов в подсказках к упражнению — только из ключей урока (meta.words / meta.words2);
     словарь сайта переводом не служит — он лишь подсказывает начальную форму слова из текста (fährt → fahren), чтобы найти его в ключах */
  const lkForms = x => { const F = new Set([lkKey(x.w)]); String(x.f || "").split(/[,;]/).forEach(f => { const k = lkKey(f.replace(/^\s*(ist|hat|sind|haben|has|have|was|were)\s+/i, "")); if (k) F.add(k) }); F.delete(""); return F };
  function lkHit(t, x, sent) {
    t = String(t || "").toLowerCase(); const S = String(sent || "").toLowerCase();
    for (const f of lkForms(x)) { const p = f.split(" ").filter(q => q.length > 1);
      if (p.length > 1) { if (p.includes(t) && p.every(q => q.length < 4 || S.includes(q.slice(0, Math.max(3, q.length - 2))))) return true; continue }
      if (t === f) return true; const st = f.replace(/(en|n|e|s)$/, ""); if (st.length >= 4 && t.startsWith(st) && t.length - st.length <= 3) return true }
    return false;
  }
  async function lkOwnTr(w, tl, sent) {
    const I = await lkInfo().catch(() => null); if (!I || I.src !== "lesson" || !I.list.length) return null;
    let x = I.list.find(y => lkHit(w, y, sent));
    if (!x) { const r = await trLook(w, tl, sent).catch(() => null), lem = r && r.lem && !/[+/]/.test(r.lem) ? lkKey(r.lem) : ""; if (lem) x = I.list.find(y => lkForms(y).has(lem)) }
    return x ? { lem: lkShow(x.w), tr: x.trs || { ru: x.tr, uk: x.tr } } : null;
  }
  window.siteLkTr = (w, tl, sent) => lkOwnTr(w, tl || pageTL(w), sent); window.siteLkStick = ex => lkStick(ex);
  /* 15.12: 💡 в круге (play.js) — ключевые слова урока и «новые слова» упражнения: слова урока (k: c — коллаж, s — второй ярус), поиск слова по формам, вид слова */
  window.siteLkInfo = () => lkInfo(); window.siteLkHit = (t, x, sent) => lkHit(t, x, sent); window.siteLkShow = s => lkShow(s);      // проверка: перевод слова / стикеры упражнения
  async function lkStick(ex) {
    if (ex.querySelector(".lk-stks")) return;
    const I = await lkInfo(); if (!I || I.src !== "lesson" || !I.list.length) return;           // 15.12: нет слов в ключах урока — нет стикеров
    const cands = await exCands(ex, I.tl);
    const txt = ex.innerText, opts = new Set(((txt.match(/\[[^\]]*\]/g) || []).join(" ").match(/[A-Za-zÄÖÜäöüß]{2,}/g) || []).map(w => w.toLowerCase()));
    const pick = [], have = new Set(), add = (w, tr) => { const k = lkKey(w); if (!tr || have.has(k) || pick.length >= 4) return; have.add(k); pick.push({ w: lkShow(w).trim(), tr: firstM2(tr) }) };
    const free = cands.filter(o => !opts.has(o.w.toLowerCase()) && !opts.has(o.k)), ks = new Set(free.map(o => o.k)), ws = new Set(free.map(o => o.w.toLowerCase()));
    const raw = [], tw = document.createTreeWalker(ex, NodeFilter.SHOW_TEXT, { acceptNode: t => t.parentElement && t.parentElement.closest(EXSKIP + ",.lk-stks") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT });
    let tn; while ((tn = tw.nextNode())) (tn.data.match(/[A-Za-zÄÖÜäöüß][a-zäöüß]{2,}/g) || []).forEach(w => { if (!opts.has(w.toLowerCase())) raw.push(w) });
    const body = raw.join(" ");
    for (const x of I.list) { if (pick.length >= 4) break; const k = lkKey(x.w); if (ks.has(k) || ws.has(k) || raw.some(t => lkHit(t, x, body))) add(x.w, (x.trs && x.trs[lang()]) || x.tr) }
    if (!pick.length) return;
    const html = `<div class="lk-stks">${pick.map((x, i) => `<button type="button" class="lk-stk" style="--rt:${[-2.2, 1.6, -1, 2.4][i]}deg" title="🔊"><b lang="${I.tl}">${escH(x.w)}</b><span>${escH(x.tr)}</span></button>`).join("")}</div>`;
    let side = ex.querySelector(":scope>.side");
    if (!side) { ex.insertAdjacentHTML("beforeend", `<div class="lk-stkrow"></div>`); side = ex.querySelector(":scope>.lk-stkrow") }
    side.insertAdjacentHTML("afterbegin", html);
    side.querySelectorAll(".lk-stk").forEach(b => b.onclick = () => playW(b.querySelector("b").textContent, I.tl));
    lxRefresh();
  }
  function lxRefresh() { clearTimeout(lkT); lkT = setTimeout(lkFrames, 150) }
  function refresh() { drawBar(); xmasBar(); drawGuide(); countVisit(); bkDraw(); if (AR) arDraw() }
  window.addEventListener("hashchange", refresh);
  window.siteRefresh = refresh;                // приложение вызывает после смены языка
  if (IN_MEET) { }                                                      // во время видеоурока — без реакций героя и сцены над уроками
  else if (/^(test|lpart)$/.test(where().key)) setTimeout(testReact, 1500);   // сохранённые ответы при загрузке — не реакция
  else hwStage();
  bkInit(); lkid(); hold("arch"); arInit().catch(() => { }).then(() => rel("arch")); lrInit(); try { pkSegInit() } catch (e) { } mkInit().catch(() => { }); lxInit().catch(() => { }).then(() => { lpTrack(); lkStickers() }).catch(() => { }); xLock().catch(() => { }); lpNag(); refresh(); xmas(); hats(); figInit(); hwSync(); padInit(); ptsInit(); accSync().catch(() => { }).then(() => setTimeout(bkSweep, 600));
  /* 📌 помітки на полях уроку і їх синхронізація викладач ↔ учень — окремий файл, лише на частинах уроку (HANDOFF §46) */
  /* ---- 📲 Приложение (PWA, 07.12; HANDOFF §64) ----
     Манифест и значки: на главных страницах они стоят в <head>, а на уроках и тестах ДЗ (их делают навыки) — добавляются отсюда.
     На главной — карточка «Установить»: Android и компьютер (Chrome, Edge) — системное окно установки (beforeinstallprompt);
     iPhone/iPad — кнопка открывает пошаговую подсказку (ниже, §64а). В установленном приложении карточки нет, на <html> — класс sd-app.
     ✕ прячет карточку на 30 дней (localStorage sd_app_x). Счётчики Abacus: app-ГГГГ-ММ — заходы из приложения, app-install — установки. */
  if (!EMBED && !IN_MEET && !document.head.querySelector('link[rel="manifest"]')) {
    const H = document.head, add = (tag, at) => { const e = document.createElement(tag); for (const k in at) e.setAttribute(k, at[k]); H.appendChild(e) };
    add("link", { rel: "manifest", href: BASE + "manifest.webmanifest" });
    if (!H.querySelector('link[rel~="icon"]')) add("link", { rel: "icon", type: "image/png", sizes: "32x32", href: BASE + "img/app/favicon-32.png" });
    if (!H.querySelector('link[rel="apple-touch-icon"]')) add("link", { rel: "apple-touch-icon", href: BASE + "img/app/apple-touch-icon.png" });
    add("meta", { name: "mobile-web-app-capable", content: "yes" }); add("meta", { name: "apple-mobile-web-app-capable", content: "yes" });
    add("meta", { name: "apple-mobile-web-app-title", content: "Sprich" });
    if (!H.querySelector('meta[name="theme-color"]')) add("meta", { name: "theme-color", content: "#F4F5F9" });
  }
  /* 📲 Кнопка «Установить» на всех телефонах и планшетах (07.12, HANDOFF §64а).
     Android (Chrome, Edge, Samsung…) — системное окно установки по одному нажатию (beforeinstallprompt).
     iPhone/iPad — Apple не даёт сайту открыть установку, поэтому кнопка открывает пошаговую подсказку со стрелкой туда, где у Safari кнопка:
     Safari 26+ на iPhone — «•••» у адреса (внизу справа), раньше — «Поделиться» внизу посередине, iPad — вверху справа, Chrome на iOS — в строке адреса.
     Другие браузеры и встроенные (Telegram, Instagram…) — «открой в Safari» + копировать ссылку; на Android во встроенном браузере — «Открыть в Chrome» (intent).
     Android без системного окна (окно ещё не пришло, Firefox, Samsung) — подсказка про меню браузера. Значок в карточке нажимается так же, как кнопка. */
  const UA = navigator.userAgent;
  const IOS = /iP(hone|ad|od)/.test(UA) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  const IPAD = IOS && !/iPhone|iPod/.test(UA);
  const AND = /Android/i.test(UA);
  const MOBILE = IOS || AND || /Mobi|Tablet/i.test(UA);
  const INAPP = /FBAN|FBAV|FB_IAB|Instagram|Line\/|MicroMessenger|Telegram|TikTok|musical_ly|Bytedance|Snapchat|Twitter|LinkedInApp|Viber|GSA\//i.test(UA) || (AND && /; wv\)/.test(UA));
  const IBR = !IOS ? "" : INAPP ? "inapp" : /CriOS/.test(UA) ? "chrome" : /FxiOS|EdgiOS|OPiOS|OPT\/|YaBrowser|DuckDuckGo|Brave|Focus/.test(UA) ? "other" : "safari";
  const SAFV = +((UA.match(/Version\/(\d+)/) || [])[1] || 0);
  const SHARE = '<svg class="sd-share" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12M7.5 7.5 12 3l4.5 4.5"/><path d="M8 10.5H6.5A1.5 1.5 0 0 0 5 12v7.5A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.5-1.5V12a1.5 1.5 0 0 0-1.5-1.5H16"/></svg>';
  const DOTS = '<span class="sd-kbd">•••</span>', KEB = '<span class="sd-kbd">⋮</span>', BURG = '<span class="sd-kbd">≡</span>';
  const APPT = {
    uk: { t: "Sprich на телефоні", s: "Значок на екрані, повний екран, відкриті теми працюють і без інтернету.", b: "📲 Встановити",
          x: "Сховати", ok: "Готово! Шукай значок Sprich на екрані 🎉", h: "Встановити Sprich", got: "Зрозуміло", copy: "📋 Копіювати посилання", copied: "Скопійовано ✓",
          s26: [`Натисни ${DOTS} поруч з адресою сайту (унизу праворуч).`, `Обери ${SHARE} «Поширити».`, `Прокрути вниз і натисни <b>«На початковий екран»</b>.`, `Натисни <b>«Додати»</b>. Якщо є перемикач про вебпрограму — залиш його увімкненим.`],
          sOld: [`Натисни ${SHARE} <b>«Поширити»</b> унизу посередині.`, `Прокрути вниз і натисни <b>«На початковий екран»</b>.`, `Натисни <b>«Додати»</b> вгорі праворуч.`],
          sPad: [`Натисни ${SHARE} <b>«Поширити»</b> вгорі праворуч.`, `Обери <b>«На початковий екран»</b>.`, `Натисни <b>«Додати»</b>.`],
          sCri: [`Натисни ${SHARE} у рядку адреси вгорі праворуч.`, `Обери <b>«На початковий екран»</b>.`, `Натисни <b>«Додати»</b>.`],
          noSaf: "Немає такого пункту? Значить, сайт відкрито не в Safari — відкрий його в Safari.",
          other: ["Встановити можна лише з Safari.", "Скопіюй посилання, відкрий Safari і встав його в рядок адреси.", "Потім натисни «Встановити» ще раз."],
          inapp: [`Ти зараз у браузері всередині застосунку (Telegram, Instagram…). Звідси встановити не вийде.`, `Натисни ${DOTS} або ${SHARE} у цьому вікні й обери <b>«Відкрити в Safari»</b> (або в браузері).`, "Або скопіюй посилання й встав його в Safari."],
          aInapp: ["Ти зараз у браузері всередині застосунку — звідси встановити не вийде.", "Натисни «Відкрити в Chrome» і там — «Встановити»."], chrome: "Відкрити в Chrome",
          aMenu: [`Відкрий меню браузера: ${KEB} вгорі праворуч (у Samsung Internet — ${BURG} унизу).`, `Обери <b>«Встановити додаток»</b> або <b>«Додати на головний екран»</b>.`, `Підтверди — значок Sprich з'явиться на екрані.`] },
    ru: { t: "Sprich на телефоне", s: "Значок на экране, полный экран, открытые темы работают и без интернета.", b: "📲 Установить",
          x: "Скрыть", ok: "Готово! Ищи значок Sprich на экране 🎉", h: "Установить Sprich", got: "Понятно", copy: "📋 Копировать ссылку", copied: "Скопировано ✓",
          s26: [`Нажми ${DOTS} рядом с адресом сайта (внизу справа).`, `Выбери ${SHARE} «Поделиться».`, `Прокрути вниз и нажми <b>«На экран „Домой“»</b>.`, `Нажми <b>«Добавить»</b>. Если есть переключатель про веб-приложение — оставь его включённым.`],
          sOld: [`Нажми ${SHARE} <b>«Поделиться»</b> внизу посередине.`, `Прокрути вниз и нажми <b>«На экран „Домой“»</b>.`, `Нажми <b>«Добавить»</b> вверху справа.`],
          sPad: [`Нажми ${SHARE} <b>«Поделиться»</b> вверху справа.`, `Выбери <b>«На экран „Домой“»</b>.`, `Нажми <b>«Добавить»</b>.`],
          sCri: [`Нажми ${SHARE} в строке адреса вверху справа.`, `Выбери <b>«На экран „Домой“»</b>.`, `Нажми <b>«Добавить»</b>.`],
          noSaf: "Нет такого пункта? Значит, сайт открыт не в Safari — открой его в Safari.",
          other: ["Установить можно только из Safari.", "Скопируй ссылку, открой Safari и вставь её в строку адреса.", "Потом нажми «Установить» ещё раз."],
          inapp: [`Ты сейчас в браузере внутри приложения (Telegram, Instagram…). Отсюда установить не получится.`, `Нажми ${DOTS} или ${SHARE} в этом окне и выбери <b>«Открыть в Safari»</b> (или в браузере).`, "Или скопируй ссылку и вставь её в Safari."],
          aInapp: ["Ты сейчас в браузере внутри приложения — отсюда установить не получится.", "Нажми «Открыть в Chrome» и там — «Установить»."], chrome: "Открыть в Chrome",
          aMenu: [`Открой меню браузера: ${KEB} вверху справа (в Samsung Internet — ${BURG} внизу).`, `Выбери <b>«Установить приложение»</b> или <b>«Добавить на главный экран»</b>.`, `Подтверди — значок Sprich появится на экране.`] } };
  let bip = null, appDone = false;
  addEventListener("beforeinstallprompt", e => { e.preventDefault(); bip = e; appCard() });
  addEventListener("appinstalled", () => { bip = null; appDone = true; appCard(); const s = document.querySelector(".sd-ish"); if (s) s.remove();
    if (/github\.io$/.test(location.hostname)) fetch(`${ABA}/hit/${NS}/app-install`, { mode: "cors" }).catch(() => { }) });
  function appGuide() {                                          // пошаговая подсказка (iPhone/iPad всегда; Android — когда системного окна нет)
    const t = APPT[lang()], old = document.querySelector(".sd-ish"); if (old) old.remove();
    let steps, at = "", foot = "", btn = "";
    if (IOS) {
      if (IBR === "safari") { steps = IPAD ? t.sPad : SAFV >= 26 ? t.s26 : t.sOld; at = IPAD ? "tr" : SAFV >= 26 ? "br" : "bc"; foot = t.noSaf }
      else if (IBR === "chrome") { steps = t.sCri; at = "tr" }
      else { steps = IBR === "inapp" ? t.inapp : t.other; btn = `<button class="sd-pb sd-icopy" type="button">${t.copy}</button>` }
    } else if (AND && INAPP) {
      steps = t.aInapp;
      btn = `<a class="sd-ai sd-ichrome" href="intent://${location.host}${location.pathname}${location.search}#Intent;scheme=https;package=com.android.chrome;end">${t.chrome}</a><button class="sd-pb sd-icopy" type="button">${t.copy}</button>`;
    } else { steps = t.aMenu; at = /SamsungBrowser/.test(UA) ? "br" : "tr" }
    const s = document.createElement("div"); s.className = "sd-ish" + (at ? " at-" + at : "");
    s.innerHTML = `<div class="sd-icard" role="dialog" aria-modal="true" aria-label="${t.h}"><div class="sd-ihead"><img src="${BASE}img/app/icon-192.png" alt="" width="40" height="40"><b>${t.h}</b>` +
      `<button class="sd-ax" type="button" aria-label="${t.x}">✕</button></div><ol class="sd-isteps">${steps.map(x => `<li>${x}</li>`).join("")}</ol>` +
      (foot ? `<p class="sd-ifoot">${foot}</p>` : "") + `<div class="sd-irow">${btn}<button class="sd-ai sd-igot" type="button">${t.got}</button></div></div>` +
      (at ? `<div class="sd-iarrow" aria-hidden="true"><svg viewBox="0 0 40 56"><path d="M20 4v44M8 36l12 14 12-14"/></svg></div>` : "");
    const close = () => s.remove();
    s.addEventListener("click", e => { if (e.target === s) close() });
    s.querySelector(".sd-ax").onclick = close; s.querySelector(".sd-igot").onclick = close;
    const cb = s.querySelector(".sd-icopy"); if (cb) cb.onclick = async () => { const u = location.href.split("#")[0];
      let ok = false; try { await navigator.clipboard.writeText(u); ok = true } catch (e) { }
      if (!ok) { const ta = document.createElement("textarea"); ta.value = u; ta.style.cssText = "position:fixed;opacity:0"; document.body.appendChild(ta); ta.select(); try { ok = document.execCommand("copy") } catch (e) { } ta.remove() }
      if (ok) { cb.textContent = t.copied; setTimeout(() => { cb.textContent = t.copy }, 2000) } };
    document.body.appendChild(s); s.querySelector(".sd-igot").focus({ preventScroll: true });
    const esc = e => { if (e.key === "Escape") { close(); removeEventListener("keydown", esc) } }; addEventListener("keydown", esc);
  }
  async function appInstall() {
    if (!bip && AND && !INAPP) for (let i = 0; i < 12 && !bip; i++) await new Promise(r => setTimeout(r, 100));   // Chrome на Android присылает окно установки не сразу — ждём до 1,2 с
    const p = bip;
    if (p) { bip = null; try { p.prompt(); const r = await p.userChoice; if (r && r.outcome === "accepted") appDone = true } catch (e) { } appCard(); return }
    appGuide();
  }
  window.siteAppInstall = appInstall;                            // для других страниц/кнопок: window.siteAppInstall()
  function appCard() {
    const hero = document.querySelector(".hero > div"); if (!hero || APP || EMBED || IN_MEET) return;
    let c = document.querySelector(".sd-appcard:not(.sd-pushcard)");
    const hid = +(LS("sd_app_x") || 0) > Date.now() - 30 * 864e5;
    if ((!bip && !MOBILE && !appDone) || (hid && !appDone)) { if (c) c.remove(); return }
    const t = APPT[lang()];
    if (!c) { c = document.createElement("div"); c.className = "sd-appcard"; hero.insertBefore(c, hero.querySelector(".sd-pushcard")) }
    c.innerHTML = `<img src="${BASE}img/app/icon-192.png" alt="" width="48" height="48"${appDone ? "" : ` class="sd-aimg" role="button" tabindex="-1"`}><div class="sd-at"><b>${t.t}</b><small>${appDone ? t.ok : t.s}</small></div>` +
      (appDone ? "" : `<button class="sd-ai" type="button">${t.b}</button><button class="sd-ax" type="button" title="${t.x}" aria-label="${t.x}">✕</button>`);
    const ib = c.querySelector(".sd-ai"); if (ib) ib.onclick = appInstall;
    const im = c.querySelector(".sd-aimg"); if (im) im.onclick = appInstall;
    const xb = c.querySelector(".sd-ax"); if (xb) xb.onclick = () => { LS("sd_app_x", String(Date.now())); c.remove() };
  }
  window.addEventListener("sd-bar", appCard);                    // смена языка УКР/РУС — перерисовать подпись
  appCard();                                                     // телефоны: карточка с кнопкой сразу (на iPhone beforeinstallprompt не бывает)

  /* ---- 🔔 Напоминания (push, 07.12; HANDOFF §65) ----
     Карточка на главной (под «Установить»): включить, выбрать час, проверить, выключить. Подписка браузера (PushManager, ключ VAPID сервера
     GET ?pushkey=1 → {pk}) уходит на Code.gs v21 (POST type: push, act: sub) — лист «Push». Раз в час сервер шлёт пустой push тем, у кого настал их час
     и кто сегодня не заходил; текст сочиняет sw.js из push-state.json (кэш sd-shell-1): домашка, слова Корзинки на повторение, иначе — тренажёр.
     sd_push = {id, h, pk}; при каждом сеансе — act: seen (сервер знает, что ученик заходил, и его часовой пояс). iPhone — только в установленном приложении. */
  const PUSHT = {
    uk: { t: "🔔 Нагадування", s: "Раз на день нагадаю про домашку й слова на повторення. Якщо ти вже займався — не турбую.", on: "Увімкнути", at: "о",
          onS: h => `Щодня о ${h}:00, якщо сьогодні ти ще не займався.`, off: "Вимкнути", test: "Перевірити", sent: "Надіслано — глянь на сповіщення 👀",
          wait: "Зачекай хвилину й спробуй ще.", denied: "Сповіщення для сайту заборонені в налаштуваннях браузера — дозволь їх там.", fail: "Не вийшло. Спробуй пізніше.", busy: "Хвилинку…" },
    ru: { t: "🔔 Напоминания", s: "Раз в день напомню о домашке и словах на повторение. Если ты уже занимался — не беспокою.", on: "Включить", at: "в",
          onS: h => `Каждый день в ${h}:00, если сегодня ты ещё не занимался.`, off: "Выключить", test: "Проверить", sent: "Отправлено — посмотри на уведомления 👀",
          wait: "Подожди минуту и попробуй ещё.", denied: "Уведомления для сайта запрещены в настройках браузера — разреши их там.", fail: "Не получилось. Попробуй позже.", busy: "Минутку…" } };
  const PUSH_OK = !EMBED && !IN_MEET && "serviceWorker" in navigator && "PushManager" in window && "Notification" in window;
  const pushGet = () => jparse(LS("sd_push"), null);
  const pushSet = o => { if (o) LS("sd_push", JSON.stringify(o)); else try { localStorage.removeItem("sd_push") } catch (e) { } };
  const u8 = b64 => { const s = atob(b64.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((b64.length + 3) % 4)); return Uint8Array.from(s, c => c.charCodeAt(0)) };
  async function pushKey() {
    const c = jparse(LS("sd_pushpk"), null); if (c && c.pk && Date.now() - c.at < 864e5) return c.pk;
    try { const j = await (await fetchT(ACC_EP + "?pushkey=1", null, 15000)).json(); if (j && j.pk) { LS("sd_pushpk", JSON.stringify({ pk: j.pk, at: Date.now() })); return j.pk } } catch (e) { }
    return c && c.pk || null;
  }
  /* что сказать в уведомлении — sw.js читает это из кэша, когда приходит push */
  async function pushState() {
    try {
      const now = Date.now();
      let due = 0, g = ""; ["de", "en"].forEach(l => { const S = jparse(LS("sd_wd_" + l), null); let n = 0; for (const k in S && S.w || {}) if (S.w[k].b > 0 && S.w[k].due <= now + 432e5) n++; if (n > due) { due = n; g = l } });      // 24.12: слова считает одна память (mem.js); + 12 ч — напоминание приходит без захода на сайт
      const ow = typeof lpOwed === "function" ? lpOwed()[0] : null;
      const hw = ow ? { t: String(ow[1].t || "").split(" · ")[0].slice(0, 80), url: BASE + encodeURIComponent(ow[1].hw) } : null;
      /* 24.12: слова Грозы, Розморозки и Кузни — сроки (sd_wd_<язык>: w и fg.w); сколько пора, sw.js считает в момент напоминания */
      const wd = []; ["de", "en"].forEach(l => { const o = jparse(LS("sd_wd_" + l), null) || {}; [o.w, o.fg && o.fg.w].forEach(m => { for (const k in m || {}) if (m[k] && m[k].b > 0 && m[k].due) wd.push(m[k].due) }) }); wd.sort((a, b) => a - b);
      const c = await caches.open("sd-shell-1");
      await c.put(BASE + "push-state.json", new Response(JSON.stringify({ l1: lang(), due, g, hw, at: now, wd: wd.slice(0, 400) }), { headers: { "Content-Type": "application/json" } }));
    } catch (e) { }
  }
  window.addEventListener("sd-wd", () => { const o = pushGet(); if (o && o.id) pushState() });
  async function pushSub(h, pk) {
    const reg = await navigator.serviceWorker.ready;
    let sub = await reg.pushManager.getSubscription();
    const old = pushGet();
    if (sub && old && old.pk && old.pk !== pk) { try { await sub.unsubscribe() } catch (e) { } sub = null }   // сервер сменил ключ — подписаться заново
    if (!sub) sub = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: u8(pk) });
    const a = accGet();
    const r = await accCall({ type: "push", act: "sub", sub: sub.toJSON(), hour: h, tz: new Date().getTimezoneOffset(), lang: lang(), tok: a ? a.tok : "" });
    if (!r || !r.ok) throw new Error(r && r.err || "net");
    pushSet({ id: r.id, h, pk }); pushState(); return r.id;
  }
  async function pushOff() {
    const o = pushGet(); pushSet(null);
    try { const reg = await navigator.serviceWorker.ready, sub = await reg.pushManager.getSubscription(); if (sub) await sub.unsubscribe() } catch (e) { }
    if (o && o.id) accCall({ type: "push", act: "off", id: o.id }).catch(() => { });
  }
  /* раз за сеанс: «я был на сайте» + час и часовой пояс; подписка пропала — восстановить */
  async function pushSeen() {
    const o = pushGet(); if (!PUSH_OK || !o || !o.id) return; pushState();
    try { if (sessionStorage.getItem("sd_push_seen")) return; sessionStorage.setItem("sd_push_seen", "1") } catch (e) { }
    try {
      const pk = await pushKey(); if (!pk) return;
      const reg = await navigator.serviceWorker.ready, sub = await reg.pushManager.getSubscription();
      if (Notification.permission !== "granted") { if (Notification.permission === "denied") pushSet(null); return }
      if (!sub || o.pk !== pk) { await pushSub(o.h, pk); return }
      const r = await accCall({ type: "push", act: "seen", id: o.id, hour: o.h, tz: new Date().getTimezoneOffset() });
      if (r && r.ok && r.on === false) await pushSub(o.h, pk);
    } catch (e) { }
  }
  async function pushCard(msg) {
    const hero = document.querySelector(".hero > div"); if (!hero || !PUSH_OK) return;
    if (IOS && !APP) return;                                     // на iPhone push есть только в установленном приложении — там и покажем
    const pk = await pushKey(); if (!pk) return;                 // сервер ещё без v21
    const t = PUSHT[lang()], o = pushGet(), on = !!(o && o.id && Notification.permission === "granted");
    let c = document.querySelector(".sd-pushcard");
    if (!c) { c = document.createElement("div"); c.className = "sd-appcard sd-pushcard"; const ac = hero.querySelector(".sd-appcard:not(.sd-pushcard)"); hero.insertBefore(c, ac ? ac.nextSibling : null) }
    const h = o && o.h != null ? o.h : 19, opts = [8, 12, 16, 18, 19, 20, 21].map(x => `<option value="${x}"${x === h ? " selected" : ""}>${x}:00</option>`).join("");
    const den = Notification.permission === "denied";
    c.innerHTML = `<div class="sd-pbell" aria-hidden="true">🔔</div><div class="sd-at"><b>${t.t.replace(/^🔔\s*/, "")}</b><small>${msg ? escH(msg) : den ? t.denied : on ? t.onS(h) : t.s}</small></div>` +
      (den ? "" : `<div class="sd-prow">${on ? "" : `<button class="sd-ai sd-pon" type="button">${t.on}</button>`}<label class="sd-ph">${t.at} <select aria-label="${t.at}">${opts}</select></label>` +
        (on ? `<button class="sd-pb sd-ptest" type="button">${t.test}</button><button class="sd-pb sd-poff" type="button">${t.off}</button>` : "") + `</div>`);
    const sel = c.querySelector("select"), busy = b => c.querySelectorAll("button,select").forEach(x => x.disabled = b);
    const go = async h2 => { busy(true); const sm = c.querySelector("small"); if (sm) sm.textContent = t.busy;
      try {
        if (Notification.permission !== "granted") { const p = await Notification.requestPermission(); if (p !== "granted") { pushCard(p === "denied" ? t.denied : ""); return } }
        await pushSub(h2, pk); pushCard();
      } catch (e) { pushCard(t.fail) } };
    const pon = c.querySelector(".sd-pon"); if (pon) pon.onclick = () => go(+sel.value);
    if (sel) sel.onchange = () => { if (on) go(+sel.value) };
    const pt = c.querySelector(".sd-ptest"); if (pt) pt.onclick = async () => { busy(true);
      const r = await accCall({ type: "push", act: "test", id: pushGet().id }).catch(() => null);
      if (r && r.err === "gone") { pushSet(null); return pushCard(t.fail) }
      pushCard(r && r.ok ? t.sent : r && r.err === "wait" ? t.wait : t.fail) };
    const pf = c.querySelector(".sd-poff"); if (pf) pf.onclick = async () => { busy(true); await pushOff(); pushCard() };
  }
  window.addEventListener("sd-bar", () => { if (document.querySelector(".sd-pushcard")) pushCard() });
  window.addEventListener("sd-acc-data", pushState);
  pushCard(); pushSeen();
  /* ⚡ service worker (05.12): повторные заходы — из кэша браузера, данные обновляются в фоне (sw.js в корне; HANDOFF §56) */
  if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost")) {
    const reg = () => navigator.serviceWorker.register(BASE + "sw.js", { scope: BASE }).catch(() => { });
    document.readyState === "complete" ? setTimeout(reg, 1500) : addEventListener("load", () => setTimeout(reg, 1500), { once: true }) }
  if (where().key === "lpart" && !EMBED && document.querySelector(".page")) { const s = document.createElement("script"); s.src = BASE + "mn.js?v=31"; s.defer = true; document.body.appendChild(s) }
  /* самопроверка ЕПД (.sc-bar, 13.12): после «Проверить» кнопка становится «Скрыть ответы» — повторное нажатие прячет ключ (раньше ответы раскрывались и не закрывались) */
  document.addEventListener("click", e => {
    const c = e.target.closest && e.target.closest(".sc-chk"); if (!c || c.disabled) return; const bar = c.closest(".sc-bar"), k = bar && bar.querySelector(".sc-key");
    if (k && !k.hidden) { k.hidden = true; if (c.dataset.scT) { c.textContent = c.dataset.scT; delete c.dataset.scT } e.stopImmediatePropagation(); e.preventDefault(); return }
    setTimeout(() => { const k2 = bar && bar.querySelector(".sc-key"); if (k2 && !k2.hidden && !c.dataset.scT) { c.dataset.scT = c.textContent; c.textContent = lang() === "uk" ? "Сховати відповіді" : "Скрыть ответы" } }, 0);
  }, true);
  /* 🎮 игровой режим и 🎤 ответ голосом (play.js, HANDOFF §71–72) — на всех частях уроков (17.12: и до 12.12 — весь сайт в одном виде; раньше — только с даты 12.12 в адресе) */
  if (where().key === "lpart" && !EMBED && document.querySelector(".page>.chap") && !window.__gm) gmLoad();
  /* 14.12: тест домашнего задания — тоже в круге (по одному заданию; «Перед началом» и «Отправить» — свои карточки) */
  /* 23.12: удобства теста (hwx.js): ответы не пропадают, «что осталось» перед отправкой, ä ö ü ß — до круга, чтобы play.js мерил уже восстановленные ответы */
  /* 24.12: mind.js — «Вгадай!», «Три дублі», «Вухо», «сомневаюсь», «Золоті шви» (уроки и тесты с датой от 25.12). В тесте — раньше hwx.js: ответы 2.2 сначала выбирают, потом проверяют */
  if ((where().key === "test" || where().key === "lpart") && !EMBED && document.querySelector(".page")) { const s = document.createElement("script"); s.src = BASE + "mind.js?v=14"; s.async = false; document.body.appendChild(s) }
  /* 30.12: 🎬 motor.js — таймер в заданиях по говорению, на частях уроков всех курсов */
  if (where().key === "lpart" && !EMBED && document.querySelector(".page")) { const s = document.createElement("script"); s.src = BASE + "motor.js?v=2"; s.async = false; document.body.appendChild(s) }
  /* 24.12: 🏮 brain.js — одна память на весь сайт: тест ДЗ, «Читай далі», темы → память слов; «Стежка дня» ведёт дальше */
  if (!EMBED && !IN_MEET && !window.SdBrain && (/^(test|naht|talk|lesen)$/.test(where().key || "") || /\/words\//.test(location.pathname))) { const s = document.createElement("script"); s.src = BASE + "brain.js?v=4"; s.async = false; document.body.appendChild(s) }
  if (where().key === "test" && !EMBED && document.querySelector(".page")) { const s = document.createElement("script"); s.src = BASE + "hwx.js?v=7"; s.async = false; document.body.appendChild(s) }
  if (where().key === "test" && !EMBED && document.querySelector(".page>.chap") && document.querySelector(".page>.ex") && !window.__gm) gmLoad();
  /* ⭕ круг: ring.js (рисунок ободка, общий) — раньше play.js; порядок держим async=false */
  function gmLoad() { if (window.__gmLoaded) return; window.__gmLoaded = 1;
    /* 14.12: страницу показываем, когда play.js разложил урок по карточкам и (на большом экране) собрал круг — событие gm:ring; не дольше 0,9 с после play.js */
    hold("gm"); let ringed = false; document.addEventListener("gm:ring", () => { ringed = true; rel("gm") }, { once: true });
    ["ring.js?v=8", "play.js?v=107"].forEach((f, i) => { const s = document.createElement("script"); s.src = BASE + f; s.async = false;
      if (i) s.onload = s.onerror = () => { const t0 = Date.now(), R_ = document.documentElement;
        const chk = () => { if (ringed) return; const g = window.__gm;
          if (g && !g.started && Date.now() - t0 < 1500) return requestAnimationFrame(chk);      // play.js ждёт слой упражнений (ia:ready) или load
          if (R_.classList.contains("gm") && railOk()) setTimeout(() => rel("gm"), 900); else rel("gm") };
        chk() };
      document.body.appendChild(s) }) }
})();

/* 23.12.2026: шкала результата в тесте ДЗ (как в тестах к учебникам): от 80 % — 🙂, от 60 % — 😐, ниже — 🙁 «повтори».
   Ставится рядом со счётом раздела (.score#s-v1 …, homework-test-builder) после проверки; в отчёт не идёт, ответы не трогает. */
(() => {
  const run = () => {
    const S = document.querySelectorAll('.score[id^="s-"]'); if (!S.length) return;
    const uk = (document.documentElement.lang || "").slice(0, 2) !== "ru";
    const T = uk ? ["🙂 чудово", "😐 непогано", "🙁 повтори це"] : ["🙂 отлично", "😐 неплохо", "🙁 повтори это"], C = [["#DDF6EA", "#16795A"], ["#FFF1CC", "#8A5200"], ["#FDE3E3", "#A83232"]];
    const paint = e => {
      const m = /(\d+)\D+(\d+)/.exec(e.textContent || ""); let b = e.nextElementSibling; if (!(b && b.classList.contains("sd-lvl"))) b = null;
      if (!m || !+m[2]) { if (b) b.remove(); return }
      const r = +m[1] / +m[2], i = r >= .8 ? 0 : r >= .6 ? 1 : 2;
      if (!b) { b = document.createElement("span"); b.className = "sd-lvl"; b.style.cssText = "display:inline-block;margin-left:8px;padding:3px 12px;border-radius:999px;font-weight:600;font-size:14px"; e.after(b) }
      b.style.background = C[i][0]; b.style.color = C[i][1]; const t = T[i] + " · " + Math.round(100 * r) + " %"; if (b.textContent !== t) b.textContent = t;
    };
    S.forEach(e => { paint(e); new MutationObserver(() => paint(e)).observe(e, { childList: true, characterData: true, subtree: true }) });
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", run); else run();
})();

/* 🎧 «Заготовка» записи (25.12.2026): урок и тест выходят раньше, чем GitHub озвучит их новым голосом (tools/lesson_tts.py, lesson-voice.yml).
   Внутри такого mp3 — тишина и текст (метка «sdv0:»). Пока записи нет, текст читает голос браузера — на любом плеере страницы (части урока, тест). */
(() => {
  const P = window.HTMLMediaElement && HTMLMediaElement.prototype; if (!P || !window.speechSynthesis || P.__sdv) return; P.__sdv = 1;
  const pl = P.play, pa = P.pause, C = new Map(); let cur = null, n = 0;
  const text = s => { if (!s || !/^data:audio\//.test(s) || s.length > 40000) return null; if (C.has(s)) return C.get(s); let r = null;
    try { const m = /sdv0:([A-Za-z0-9+\/=]+)/.exec(atob(s.slice(s.indexOf(",") + 1))); if (m) r = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(m[1]), c => c.charCodeAt(0)))) } catch (e) { } C.set(s, r); return r };
  P.play = function () {
    const d = text(this.getAttribute("src")); if (cur && cur !== this) { cur = null; speechSynthesis.cancel() } if (!d) return pl.apply(this, arguments);
    const me = ++n, el = this, L = d.i.lines, tl = d.l === "en" ? "en" : "de", V = speechSynthesis.getVoices().filter(v => v.lang.toLowerCase().startsWith(tl)); cur = el; speechSynthesis.cancel(); let i = 0;
    const F = /anna|katja|petra|helena|marlene|samantha|ava|allison|jenny|aria|zira|female/i, M = /markus|conrad|killian|stefan|yannick|alex|guy|david|tom|daniel|male/i;
    const next = () => { if (me !== n || cur !== el) return; if (i >= L.length) { cur = null; el.dispatchEvent(new Event("ended")); return }
      const x = L[i++], m = /^m/.test(x.sp || "f"), u = new SpeechSynthesisUtterance(x.t); u.lang = tl === "en" ? "en-US" : "de-DE"; const v = V.find(v => (m ? M : F).test(v.name) && !(m && /female/i.test(v.name))) || V[0]; if (v) u.voice = v; u.rate = (el.playbackRate || 1) * .95; u.onend = u.onerror = () => setTimeout(next, 350); speechSynthesis.speak(u) };
    next(); return Promise.resolve() };
  P.pause = function () { if (cur === this) { cur = null; n++; speechSynthesis.cancel() } return pa.apply(this, arguments) };
})();

/* 🔈 Громкость записей (25.12.2026, просьба преподавателя: «во всех заданиях озвучки — ползунок громкости, для всех записей»).
   Одно значение на весь сайт и на каждом устройстве своё (localStorage sd_vol, 0…1): запись урока и теста, экзаменационные плееры, слова, «Читай далі», «Розмова», голос браузера.
   Ползунок .sd-vol встаёт рядом с кнопкой записи (PLACE); где плеера на экране нет (слова в тренажёрах, «Розмова») — та же шкала на 4 с появляется внизу слева, когда звучит запись.
   Не <input>: круг (play.js) считает поля ввода ответами. Голоса видеозвонка (srcObject) и плеер своей записи (controls) не трогаем.
   iPhone / iPad: сайту нельзя менять громкость записей (volume только для чтения) — ползунка нет, громкость кнопками телефона. */
(() => {
  const P = window.HTMLMediaElement && HTMLMediaElement.prototype; if (!P || P.__sdvol) return; P.__sdvol = 1;
  let can = false; try { const a = new Audio(); a.volume = .5; can = Math.abs(a.volume - .5) < .01 } catch (e) { } if (!can) return;
  const KEY = "sd_vol", rd = () => { try { const v = parseFloat(localStorage.getItem(KEY)); return v >= 0 && v <= 1 ? v : 1 } catch (e) { return 1 } }; let V = rd(), back = V || 1; const LIVE = new Set(), H = document.documentElement;
  const UK = (H.lang || "uk").slice(0, 2) !== "ru", NAME = UK ? "Гучність записів" : "Громкость записей", loud = () => Math.pow(V, 1.6);      // слух логарифмический: середина шкалы звучит как «вдвое тише»
  const own = el => !el.srcObject && !el.controls, put = el => { try { if (own(el)) el.volume = loud() } catch (e) { } };
  const pl = P.play; P.play = function () { if (own(this)) { put(this); if (![...LIVE].some(r => r.deref ? r.deref() === this : r === this)) LIVE.add(window.WeakRef ? new WeakRef(this) : this); if (!/^data:audio\/wav;base64,UklGRiQAAABX/.test(this.getAttribute("src") || "")) setTimeout(pill, 60) } return pl.apply(this, arguments) };
  const SP = window.SpeechSynthesis && SpeechSynthesis.prototype; if (SP && SP.speak) { const sp = SP.speak; SP.speak = function (u) { try { if (u && u.volume > 0) { u.volume = loud(); setTimeout(pill, 60) } } catch (e) { } return sp.call(this, u) } }
  const show = () => { H.style.setProperty("--sdv", V); H.classList.toggle("sd-v0", !V); document.querySelectorAll(".sd-vol").forEach(b => { b.setAttribute("aria-valuenow", Math.round(V * 100)); b.title = NAME + ": " + Math.round(V * 100) + " %" }) };
  const set = (v, keep) => { V = Math.max(0, Math.min(1, Math.round(v * 100) / 100)); if (V) back = V; LIVE.forEach(r => { const el = r.deref ? r.deref() : r; if (el) put(el); else LIVE.delete(r) }); show(); if (keep) try { localStorage.setItem(KEY, V) } catch (e) { } };
  addEventListener("storage", e => { if (e.key === KEY) { V = rd(); set(V) } });
  const ICO = c => `url("data:image/svg+xml,${encodeURIComponent(`<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='${c}' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><path d='M4 9.5v5h3.5L12 18.5v-13L7.5 9.5z' fill='${c}'/>`)}`;
  const on = ICO("#5B4A2E") + encodeURIComponent("<path d='M15.5 9a4.2 4.2 0 0 1 0 6M18.2 6.5a8 8 0 0 1 0 11'/></svg>") + '")', off = ICO("#B8563F") + encodeURIComponent("<path d='m16 9.5 5 5M21 9.5l-5 5'/></svg>") + '")';
  const st = document.createElement("style"); st.textContent = `.sd-vol{--w:66px;position:relative;display:inline-block;flex:none;box-sizing:border-box;width:calc(var(--w) + 38px);height:30px;vertical-align:middle;margin:0 2px 0 4px;cursor:pointer;touch-action:none;user-select:none;-webkit-user-select:none;border-radius:999px;outline:none;font-size:0;line-height:0}
.sd-vol:before{content:"";position:absolute;left:3px;top:5px;width:20px;height:20px;background:${on} center/contain no-repeat}html.sd-v0 .sd-vol:before{background-image:${off}}
.sd-vol i{position:absolute;left:28px;width:var(--w);top:12px;height:6px;border-radius:4px;background:linear-gradient(90deg,#E39A2D calc(var(--sdv,1)*100%),#E4DACA 0)}
.sd-vol b{position:absolute;left:calc(28px + var(--sdv,1)*(var(--w) - 14px));top:8px;width:14px;height:14px;border-radius:50%;background:#fff;border:2px solid #E39A2D;box-sizing:border-box;box-shadow:0 1px 4px rgba(60,40,10,.3)}
.sd-vol:hover b,.sd-vol:focus-visible b{box-shadow:0 0 0 5px rgba(227,154,45,.24)}.sd-vol:focus-visible{box-shadow:0 0 0 2px #E39A2D}
.sd-volp{position:fixed;left:14px;bottom:14px;z-index:99990;padding:5px 9px 5px 5px;background:#FFFBF2;border:1px solid #EBD9B4;border-radius:999px;box-shadow:0 8px 24px -8px rgba(40,30,10,.4);opacity:0;pointer-events:none;translate:0 10px;transition:opacity .25s,translate .25s}.sd-volp.on{opacity:1;pointer-events:auto;translate:0 0}
@media(pointer:coarse){.sd-vol{--w:84px}}html.gm-ring .hl .sd-vol{--w:36px;margin:0}html.gm-ring .hl .hl-r:has(.sd-vol){gap:7px}@media print{.sd-vol,.sd-volp{display:none!important}}`; document.head.appendChild(st);
  const mk = () => { const b = document.createElement("span"); b.className = "sd-vol"; b.setAttribute("role", "slider"); b.tabIndex = 0; b.setAttribute("aria-label", NAME); b.setAttribute("aria-valuemin", 0); b.setAttribute("aria-valuemax", 100); b.innerHTML = "<i></i><b></b>"; return b };
  /* где стоит: метка записи в уроке · плееры DTZ и Goethe A2 · ЕПД · 1.3 домашнего теста · «Читай далі» */
  const PLACE = [[".au-w", b => b], [".player", b => b], [".hp-row", b => b]];
  function place() {
    let n = 0; const add = (h, f) => { if (h.querySelector(":scope>.sd-vol")) return; f(mk()); n++ };
    PLACE.forEach(([s]) => document.querySelectorAll(s).forEach(h => add(h, v => { const a = s === ".player" && h.querySelector(":scope>.pc"); a ? a.after(v) : h.appendChild(v) })));
    document.querySelectorAll(".aub.slow").forEach(b => { const x = b.nextElementSibling; if (!(x && x.classList.contains("sd-vol"))) { b.after(mk()); n++ } });
    if (/lesen\.html$/.test(location.pathname)) { const b = document.getElementById("slow"); if (b && !(b.nextElementSibling && b.nextElementSibling.classList.contains("sd-vol"))) { b.after(mk()); n++ } }
    if (n) show();
  }
  let pT = 0; const soon = () => { clearTimeout(pT); pT = setTimeout(place, 120) };
  let box = null, bT = 0; const seen = b => { if (box && box.contains(b)) return false; const r = b.getBoundingClientRect(); return r.width > 0 && r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth && (!b.checkVisibility || b.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true })) };
  function pill() { if (!document.body) return; if ([...document.querySelectorAll(".sd-vol")].some(seen)) return; if (!box) { box = document.createElement("div"); box.className = "sd-volp"; box.appendChild(mk()); document.body.appendChild(box); show(); ["pointerenter", "focusin"].forEach(e => box.addEventListener(e, () => clearTimeout(bT))); ["pointerleave", "focusout"].forEach(e => box.addEventListener(e, hide)) }
    requestAnimationFrame(() => box.classList.add("on")); hide() }
  function hide() { clearTimeout(bT); bT = setTimeout(() => box.classList.remove("on"), 4000) }
  /* касания — раньше круга и плееров страницы (window, capture): стрелки и нажатия не листают урок */
  let dr = null; const at = e => { const r = dr.getBoundingClientRect(), k = r.width / dr.offsetWidth || 1, w = dr.querySelector("i").offsetWidth; return ((e.clientX - r.left) / k - 28 - 7) / (w - 14) }, mine = e => e.target && e.target.closest && e.target.closest(".sd-vol"), eat = e => { e.preventDefault(); e.stopPropagation() };
  addEventListener("pointerdown", e => { const b = mine(e); if (!b) return; eat(e); dr = b; if (at(e) < -.12) { set(V ? 0 : back, true); dr = null; return } try { b.setPointerCapture(e.pointerId) } catch (x) { } set(at(e)) }, true);
  addEventListener("pointermove", e => { if (dr) { e.stopPropagation(); set(at(e)) } }, true);
  ["pointerup", "pointercancel"].forEach(n => addEventListener(n, e => { if (dr) { e.stopPropagation(); dr = null; set(V, true) } }, true));
  ["click", "mousedown", "touchstart"].forEach(n => addEventListener(n, e => { if (mine(e)) { e.stopPropagation(); if (n === "click") e.preventDefault() } }, true));
  addEventListener("keydown", e => { if (!mine(e)) return; const d = { ArrowRight: .05, ArrowUp: .05, ArrowLeft: -.05, ArrowDown: -.05, PageUp: .2, PageDown: -.2 }[e.key]; if (d) { eat(e); set(V + d, true) } else if (e.key === "Home" || e.key === "End") { eat(e); set(e.key === "End" ? 1 : 0, true) } else if (e.key === "Enter" || e.key === " ") { eat(e); set(V ? 0 : back, true) } }, true);
  const go = () => { show(); place(); new MutationObserver(ms => { if (ms.some(m => [...m.addedNodes].some(x => x.nodeType === 1 && !x.classList.contains("sd-vol")))) soon() }).observe(document.body, { childList: true, subtree: true }) };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
  window.sdVol = { get: () => V, set: v => set(v, true) };
})();
