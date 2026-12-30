/* Sprich Deutsch · 📌 Помітки на полях уроку (04.12.2026) — HANDOFF.md, раздел 46.
   Подключает site.js на частях урока (lessons/<адрес>/part*.html) → window.siteMN.
   Помітка прив'язана до рядка або вправи сторінки: a = {i — вправа (дитина .page), j — рядок у ній (p, li, tr; −1 — вся вправа), h — відбиток тексту, q — початок рядка}.
   Широкий екран — картки на правому полі (сторінка трохи зсувається вліво, якщо поля мало), вузький — значки 📌 біля рядка і вікно поверх.
   Рядки мовою уроку (de / en — з адреси та meta.json) перекладаються на мову сторінки: window.siteTr із site.js (той самий переклад, що в Блокноті).
   Збереження: localStorage sd_mn:<сторінка> — учень; sd_mn:<сторінка>|t — викладач без учня (заготовки, їх отримує кожен учень),
   sd_mn:<сторінка>|<учень> — викладач з цим учнем (n:<нік> або d:<пристрій>). Учень із входом — ще й у Нотатках (ключ notes, id mn_<id>, поле mn).
   05.12: у Нотатки йдуть і записи дошки (w:1), і AI-нотатки (w:2) — з місцем, маркером і відповіддю AI; на іншому пристрої урок показує їх там само.
   Сховище учня належить тому, хто увійшов (sd_mn_own, у site.js — sd_own); у викладача в Meet — ключ цього дзвінка (m:<…> → n:<нік>), заготовки |t — лише без учня.
   Без входу — «⬇ Зберегти на комп'ютер» (.txt усього уроку) і «📤 Переслати».
   Разом із викладачем:
   · у Sprich Meet (сайт у рамці meet.html) — канал дзвінка: window.parent.sdMeetBus {ok, role, send}; meet.js викликає siteMN.link(true/false) і siteMN.recv(m);
     поки рамка не на частині уроку — повідомлення чекають у localStorage sd_mn_inbox;
   · без відео — PeerJS напряму (сервер зв'язку 0.peerjs.com, як у Meet): викладач (учётка MEET_HOST + свій комп'ютер із ключем Sprich Meet) — пір
     sprichdeutsch-ln-<урок>-t; учень сам дзвонить йому (немає — пробує раз на 8 с, потім раз на 20 с); викладач один раз натискає «Пустити»
     (пристрій пам'ятається 6 год — sd_mn_ok), учень перевіряє підпис викладача ключем MEET_KEY (GET ?ln=1, Code.gs v18). TURN — з ?ln=1, коли викладач «на уроці» (act lnlive).
   Повідомлення: {op: "all"|"up"|"hi"|"chal"|"sig"|"ok", p: сторінка, items|it, dev, who, re}. */
(function () {
  "use strict";
  if (window.siteMN) return;
  const me = document.currentScript;
  const BASE = me ? me.src.replace(/mn\.js(\?.*)?$/, "") : location.origin + "/homework/";
  const BP = new URL(BASE, location.href).pathname;
  const LS = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v) } catch (e) { return null } };
  const SS = (k, v) => { try { if (v === undefined) return sessionStorage.getItem(k); if (v === null) sessionStorage.removeItem(k); else sessionStorage.setItem(k, v) } catch (e) { return null } };
  const jp = (s, d) => { try { const v = JSON.parse(s); return v == null ? d : v } catch (e) { return d } };
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const L = () => window.siteLang ? window.siteLang() : (LS("wr_ui_l") === "ru" ? "ru" : "uk");
  const R = document.documentElement;
  const PAGE = location.pathname.startsWith(BP) ? location.pathname.slice(BP.length).replace(/index\.html$/, "") : location.pathname.replace(/^\//, "");
  const LESSON = PAGE.replace(/[^/]*$/, "");
  const ADDR = LESSON.replace(/^lessons\//, "").replace(/\/$/, "");
  const EP = "https://script.google.com/macros/s/AKfycbyZrV1bz35yxbLZMEaNNCXC7BvaMmYV6dFYiTEX8qKbhrqB3rgSpaUmAg2FnjohKwxO/exec";
  const MAXT = 2000, MAXN = 300;
  const fnv = s => { let h = 2166136261; for (const ch of String(s)) { h ^= ch.codePointAt(0); h = Math.imul(h, 16777619) >>> 0 } return h.toString(36) };
  const rnd = n => { const a = new Uint8Array(n); crypto.getRandomValues(a); return [...a].map(x => "abcdefghjkmnpqrstuvwxyz23456789"[x % 31]).join("") };
  let DEV = LS("sd_mn_me"); if (!/^[a-z0-9]{8}$/.test(DEV || "")) { DEV = rnd(8); LS("sd_mn_me", DEV) }
  const NICK = () => (window.siteAcc && window.siteAcc.nick()) || "";
  /* 05.12: сховище учня (sd_mn:<сторінка> без «|») належить тому, хто зараз увійшов (sd_mn_own). Увійшов інший нік або вийшли з акаунта —
     стираємо, щоб чужі помітки, дошка й AI-нотатки не показувалися іншій людині; гість → вхід — помітки переходять до цього акаунта (вхід після уроку, §53). */
  (function ownGuard() {
    const n = NICK().toLowerCase(), o = LS("sd_mn_own") || "";
    if (o && o !== n) { try { Object.keys(localStorage).filter(k => k.startsWith("sd_mn:") && !k.includes("|")).forEach(k => localStorage.removeItem(k)) } catch (e) { } LS("sd_mn_inbox", null) }
    LS("sd_mn_own", n || null);
  })();
  /* мова уроку: en / be (Business English) у назві теки — англійська; інакше німецька; meta.json уточнює */
  let TL = /^(en|be)\d/i.test(ADDR) || /english/i.test(ADDR) ? "en" : "de", META = null;
  fetch(BASE + LESSON + "meta.json", { cache: "no-cache" }).then(r => r.ok ? r.json() : null).then(m => { META = m; if (m && /english/i.test((m.stufe || "") + " " + (m.title || ""))) TL = "en" }).catch(() => { });

  const T = {
    uk: { btn: "Помітки", title: "Помітки на полях", add: "＋ Нова помітка", pick: "Клацни там, де писати помітку — біля рядка чи на вправі (Esc — скасувати)", drag: "Потягни, щоб перенести", plus: "Помітка до цього рядка",
      ph: "Помітка… Рядки мовою уроку перекладу сам", save: "Зберегти", cancel: "Скасувати", edit: "Змінити", del: "Видалити", more: "＋ Ще помітка",
      me: "Я", teacher: "Викладач", student: "Учень", hide: "🙈 Сховати помітки", show: "👁 Показати помітки",
      file: "⬇ Зберегти на комп'ютер", share: "📤 Переслати", shareAny: "📱 Поділитися…", copy: "📋 Копіювати", mail: "✉️ Пошта", copied: "✓ Скопійовано", noCopy: "Не вдалося скопіювати",
      inNotes: "✓ Помітки, дошка й AI-нотатки зберігаються в профілі (Нотатки) — на будь-якому пристрої", allNotes: "Усі нотатки →", login: "Увійди — і помітки, записи дошки й AI-нотатки збережуться в профілі на будь-якому пристрої. Без входу — лише на цьому пристрої.", loginB: "Увійти",
      tpl: n => `Заготовки цього уроку: ${n} — їх побачить кожен учень, який з'єднається з вами`, tplDel: "🧹 Прибрати заготовки", tplGone: "✓ Заготовки прибрано",
      alone: "Коли викладач відкриє цей урок, помітки з'єднаються самі.", hostAlone: "Учня ще немає. Помітки, які ви зробите зараз, він побачить, коли відкриє цей урок.",
      withT: "🟢 Разом з викладачем", withS: n => `🟢 Разом з: ${n}`, link: "⏳ З'єднуюся з викладачем…", verifying: "⏳ Перевіряю, що це викладач…", waitOk: "⏳ Викладач зараз пустить…",
      fake: "Це не викладач — помітки не з'єднано.", other: "Помітки цього уроку з'єднані в іншій вкладці.", notMine: "З'єднуватися з учнем можна з вашого комп'ютера — того, де ведете Sprich Meet.",
      meetWait: "Помітки з'єднаються, щойно почнеться відеоурок.", knock: n => n ? `Урок відкрив(ла) «${n}». З'єднати помітки?` : "Урок відкрив учень. З'єднати помітки?", letIn: "Пустити", no: "Ні",
      joined: n => n ? `«${n}» на уроці — помітки разом` : "Учень на уроці — помітки разом", left: "Учень вийшов з уроку", linked: "Викладач на уроці — помітки разом",
      none: "Поки порожньо. Наведи на рядок — праворуч з'явиться ＋.", noneTouch: "Поки порожньо. Натисни «＋ Нова помітка» і торкнись рядка.",
      n: n => `${n} ${n % 10 === 1 && n % 100 !== 11 ? "помітка" : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? "помітки" : "поміток"}`,
      head: "📌 Помітки до уроку", part: "Частина", whole: "до всієї вправи", long: "Задовго: до 2000 знаків", fileName: "Помітки", saved: "✓ Файл збережено", sure: "Точно?",
      trEdit: "Виправити переклад", trLbl: "Переклад", trPh: "Переклад — можна виправити", trAuto: "Повернути автоматичний переклад", color: "Колір",
      bd: "Дошка", bdOpen: "Написати на дошці — співрозмовник бачить одразу", bdClose: "Закрити без збереження", bdSave: "Зберегти (Enter)",
      bdPhT: "Пиши — учень бачить одразу", bdPhS: "Пиши — викладач бачить одразу", bdHint: "Enter — зберегти · Shift+Enter — новий рядок · Esc — закрити",
      bdWrites: w => `${w} пише…`, bdEdit: "Клацни — змінити, потягни — перенести", bdMenu: "🧑‍🏫 Дошка до вправи", bdHead: "🧑‍🏫 Дошка", bdDel: "Стерти", bdMark: "Маркер", bdEx: "Дошка до вправи",
      aiOpen: "✨ AI-переклад (Gemini): бачите обоє, користуєтеся лише ви", aiMenu: "✨ AI-переклад", aiPh: "Слово або вираз…", aiHint: "Enter — залишити на сторінці · Esc — закрити",
      aiWait: "✨ Gemini думає…", aiAsks: w => `${w} питає AI…`, aiSave: "Залишити на сторінці (Enter)", aiKey: "Ключ Gemini",
      aiConnect: "Підключіть Gemini свого Google-акаунта (один раз)", aiStep1: "Відкрийте", aiStep2: "Увійдіть своїм Google-акаунтом і натисніть «Create API key».", aiStep3: "Скопіюйте ключ і вставте сюди:",
      aiKeySave: "Зберегти й перевірити", aiKeyDel: "Видалити ключ", aiKeyNote: "Ключ зберігається лише на цьому комп'ютері й учню не передається.", aiCheck: "Перевіряю ключ…",
      aiBad: "Ключ не підійшов — перевірте, що скопіювали його повністю", aiLimit: "Gemini просить зачекати (ліміт запитів) — спробуйте за хвилину", aiNet: "Браузер не достукався до Gemini — перевірте інтернет; блокувальник реклами може заважати",
      aiSlow: "Gemini не встиг відповісти за хвилину — спробуйте ще раз",
      aiParse: "Gemini відповів незрозуміло — натисніть Enter ще раз", aiErr: "Gemini не відповів — спробуйте ще раз",
      hw: "ДЗ", hwOpen: "✍ Перевірка ДЗ: встав текст учня, виділи помилку — впиши правильно", hwMenu: "✍ Перевірка ДЗ", hwHead: "✍ Перевірка ДЗ", hwPh: "Встав або набери текст учня…",
      hwGo: "Перевіряти →", hwGoHint: "Ctrl+Enter — перевіряти · Esc — згорнути", hwHint: "Виділи помилку → впиши правильно → Enter. Порожньо — лише червоним. Клацни на позначку — змінити.",
      hwFix: "Правильно…", hwFixOk: "Виправити (Enter)", hwFixDel: "Прибрати позначку", hwEditT: "Змінити текст учня", hwMin: "Згорнути (Esc) — продовжиш потім", hwSave: "Зберегти перевірку на сторінці",
      hwN: n => `${n} ${n % 10 === 1 && n % 100 !== 11 ? "помилка" : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? "помилки" : "помилок"}`, hwNone: "без помилок",
      hwDraft: "Перевірка ДЗ згорнута — натисни, щоб продовжити", hwChecks: w => `${w} перевіряє ДЗ…`, hwSure: "Стерти всю перевірку? Натисни ✕ ще раз", hwFree: "Потягни за верхню планку — дошка залишиться там, де відпустиш" },
    ru: { btn: "Пометки", title: "Пометки на полях", add: "＋ Новая пометка", pick: "Щёлкни там, где писать пометку — у строки или на упражнении (Esc — отмена)", drag: "Потяни, чтобы перенести", plus: "Пометка к этой строке",
      ph: "Пометка… Строки на языке урока переведу сам", save: "Сохранить", cancel: "Отмена", edit: "Изменить", del: "Удалить", more: "＋ Ещё пометка",
      me: "Я", teacher: "Преподаватель", student: "Ученик", hide: "🙈 Скрыть пометки", show: "👁 Показать пометки",
      file: "⬇ Сохранить на компьютер", share: "📤 Переслать", shareAny: "📱 Поделиться…", copy: "📋 Копировать", mail: "✉️ Почта", copied: "✓ Скопировано", noCopy: "Не удалось скопировать",
      inNotes: "✓ Пометки, доска и AI-заметки сохраняются в профиле (Заметки) — на любом устройстве", allNotes: "Все заметки →", login: "Войди — и пометки, записи доски и AI-заметки сохранятся в профиле на любом устройстве. Без входа — только на этом устройстве.", loginB: "Войти",
      tpl: n => `Заготовки этого урока: ${n} — их увидит каждый ученик, который соединится с вами`, tplDel: "🧹 Убрать заготовки", tplGone: "✓ Заготовки убраны",
      alone: "Когда преподаватель откроет этот урок, пометки соединятся сами.", hostAlone: "Ученика ещё нет. Пометки, сделанные сейчас, он увидит, когда откроет этот урок.",
      withT: "🟢 Вместе с преподавателем", withS: n => `🟢 Вместе с: ${n}`, link: "⏳ Соединяюсь с преподавателем…", verifying: "⏳ Проверяю, что это преподаватель…", waitOk: "⏳ Преподаватель сейчас впустит…",
      fake: "Это не преподаватель — пометки не соединены.", other: "Пометки этого урока соединены в другой вкладке.", notMine: "Соединяться с учеником можно с вашего компьютера — того, где ведёте Sprich Meet.",
      meetWait: "Пометки соединятся, как только начнётся видеоурок.", knock: n => n ? `Урок открыл(а) «${n}». Соединить пометки?` : "Урок открыл ученик. Соединить пометки?", letIn: "Впустить", no: "Нет",
      joined: n => n ? `«${n}» на уроке — пометки вместе` : "Ученик на уроке — пометки вместе", left: "Ученик вышел из урока", linked: "Преподаватель на уроке — пометки вместе",
      none: "Пока пусто. Наведи на строку — справа появится ＋.", noneTouch: "Пока пусто. Нажми «＋ Новая пометка» и коснись строки.",
      n: n => `${n} ${n % 10 === 1 && n % 100 !== 11 ? "пометка" : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? "пометки" : "пометок"}`,
      head: "📌 Пометки к уроку", part: "Часть", whole: "ко всему упражнению", long: "Слишком длинно: до 2000 знаков", fileName: "Пометки", saved: "✓ Файл сохранён", sure: "Точно?",
      trEdit: "Исправить перевод", trLbl: "Перевод", trPh: "Перевод — можно исправить", trAuto: "Вернуть автоматический перевод", color: "Цвет",
      bd: "Доска", bdOpen: "Написать на доске — собеседник видит сразу", bdClose: "Закрыть без сохранения", bdSave: "Сохранить (Enter)",
      bdPhT: "Пиши — ученик видит сразу", bdPhS: "Пиши — преподаватель видит сразу", bdHint: "Enter — сохранить · Shift+Enter — новая строка · Esc — закрыть",
      bdWrites: w => `${w} пишет…`, bdEdit: "Щёлкни — изменить, потяни — перенести", bdMenu: "🧑‍🏫 Доска к упражнению", bdHead: "🧑‍🏫 Доска", bdDel: "Стереть", bdMark: "Маркер", bdEx: "Доска к упражнению",
      aiOpen: "✨ AI-перевод (Gemini): видите оба, пользуетесь только вы", aiMenu: "✨ AI-перевод", aiPh: "Слово или выражение…", aiHint: "Enter — оставить на странице · Esc — закрыть",
      aiWait: "✨ Gemini думает…", aiAsks: w => `${w} спрашивает AI…`, aiSave: "Оставить на странице (Enter)", aiKey: "Ключ Gemini",
      aiConnect: "Подключите Gemini своего Google-аккаунта (один раз)", aiStep1: "Откройте", aiStep2: "Войдите своим Google-аккаунтом и нажмите «Create API key».", aiStep3: "Скопируйте ключ и вставьте сюда:",
      aiKeySave: "Сохранить и проверить", aiKeyDel: "Удалить ключ", aiKeyNote: "Ключ хранится только на этом компьютере и ученику не передаётся.", aiCheck: "Проверяю ключ…",
      aiBad: "Ключ не подошёл — проверьте, что скопировали его целиком", aiLimit: "Gemini просит подождать (лимит запросов) — попробуйте через минуту", aiNet: "Браузер не достучался до Gemini — проверьте интернет; блокировщик рекламы может мешать",
      aiSlow: "Gemini не успел ответить за минуту — попробуйте ещё раз",
      aiParse: "Gemini ответил непонятно — нажмите Enter ещё раз", aiErr: "Gemini не ответил — попробуйте ещё раз",
      hw: "ДЗ", hwOpen: "✍ Проверка ДЗ: вставь текст ученика, выдели ошибку — впиши правильно", hwMenu: "✍ Проверка ДЗ", hwHead: "✍ Проверка ДЗ", hwPh: "Вставь или набери текст ученика…",
      hwGo: "Проверять →", hwGoHint: "Ctrl+Enter — проверять · Esc — свернуть", hwHint: "Выдели ошибку → впиши правильно → Enter. Пусто — только красным. Щёлкни на пометку — изменить.",
      hwFix: "Правильно…", hwFixOk: "Исправить (Enter)", hwFixDel: "Убрать пометку", hwEditT: "Изменить текст ученика", hwMin: "Свернуть (Esc) — продолжишь потом", hwSave: "Сохранить проверку на странице",
      hwN: n => `${n} ${n % 10 === 1 && n % 100 !== 11 ? "ошибка" : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? "ошибки" : "ошибок"}`, hwNone: "без ошибок",
      hwDraft: "Проверка ДЗ свёрнута — нажми, чтобы продолжить", hwChecks: w => `${w} проверяет ДЗ…`, hwSure: "Стереть всю проверку? Нажми ✕ ещё раз", hwFree: "Потяни за верхнюю планку — доска останется там, где отпустишь" } };
  const t = () => T[L()] || T.uk;
  const FINE = () => matchMedia("(pointer:fine)").matches;
  const hhmm = ms => { try { return new Date(ms).toLocaleTimeString(L() === "ru" ? "ru-RU" : "uk-UA", { hour: "2-digit", minute: "2-digit" }) } catch (e) { return "" } };
  const dmy = ms => { try { return new Date(ms).toLocaleDateString(L() === "ru" ? "ru-RU" : "uk-UA") } catch (e) { return "" } };

  /* ---------- сховище ---------- */
  let ROLE = "s";                                         // "t" — викладач, "s" — учень (і будь-хто без ролі)
  const KEY = (p, sk) => "sd_mn:" + p + (sk ? "|" + sk : "");
  const AIL = new Map();                                  // 18.12: строка (исходная и исправленная) → перевод, проверенный ИИ
  const ailK = s_ => String(s_ || "").toLowerCase().replace(/\s+/g, " ").trim();
  const aiLearn = it => { if (it && it.v && Array.isArray(it.v.l)) it.v.l.forEach(e => { if (e && e.w && (e.uk || e.ru)) { AIL.set(ailK(e.w), e); if (e.s) AIL.set(ailK(e.s), e) } }) };
  const load = k => { const o = jp(LS(k), null); if (o && Array.isArray(o.items)) { o.items.forEach(aiLearn); return o } return { items: [] } };
  const store = (k, o) => { o.items = o.items.slice(-MAXN); LS(k, JSON.stringify(o)) };
  const stamp = it => it.ed || it.at || 0;
  const clip = (s, n) => String(s == null ? "" : s).slice(0, n);
  function clean(it) {                                    // чужі дані — лише відомі поля потрібної форми
    if (!it || typeof it !== "object" || !/^[\w-]{4,40}$/.test(it.id || "")) return null;
    const a = it.a && typeof it.a === "object" ? it.a : {};
    const o = { id: it.id, by: it.by === "t" ? "t" : "s", dev: clip(it.dev, 20).replace(/[^\w-]/g, ""), who: clip(it.who, 30), t: clip(it.t, MAXT),
      at: +it.at || Date.now(), a: { i: Math.max(0, Math.min(999, +a.i | 0)), j: Math.max(-1, Math.min(999, a.j == null ? -1 : +a.j | 0)), h: clip(a.h, 12).replace(/[^a-z0-9]/g, ""), q: clip(a.q, 100) } };
    if (+it.ed) o.ed = +it.ed; if (it.x) o.x = 1;
    if (a.x != null && a.y != null && isFinite(+a.x) && isFinite(+a.y)) { o.a.x = Math.round(Math.max(-600, Math.min(1600, +a.x))); o.a.y = Math.round(Math.max(-400, Math.min(6000, +a.y))) }   // 04.12: место, где написали (от левого верхнего угла строки)
    /* 05.12: c — колір помітки (0…7) або маркера дошки; r — переклад, виправлений вручну; w — запис на дошці вправи (px, py — місце в тисячних частках дошки) */
    if (it.c != null && isFinite(+it.c)) o.c = Math.max(0, Math.min(7, +it.c | 0));
    /* 18.12: v — проверка ИИ (✨ Gemini у преподавателя): h — отпечаток проверенного текста, l — строки {s исходное, w исправленное, uk, ru, n — что исправлено}, keep — правку текста отменили; v0 — текст до правки ИИ */
    if (it.v && typeof it.v === "object" && Array.isArray(it.v.l)) { const l = it.v.l.slice(0, 8).map(e => ({ s: clip(e && e.s, 160), w: clip(e && e.w, 160), uk: clip(e && e.uk, 200), ru: clip(e && e.ru, 200), n: clip(e && e.n, 160) })).filter(e => e.w);
      o.v = { h: clip(it.v.h, 16), at: +it.v.at || 0, l }; if (it.v.keep) o.v.keep = 1 }
    if (typeof it.v0 === "string" && it.v0) o.v0 = clip(it.v0, MAXT);
    if (typeof it.r === "string" && it.r.trim()) o.r = clip(it.r, 600);
    if (it.w) { o.w = it.w === 2 ? 2 : 1; o.px = Math.max(0, Math.min(980, +it.px | 0)); o.py = Math.max(0, Math.min(980, +it.py | 0)) }
    if (o.w === 2 && it.ai) { const r = aiClean(it.ai); if (r) o.ai = r; else o.w = 1 }   // 05.12: ✨ AI-нотатка (переклад і 2 приклади)
    if (o.w === 1 && it.ex) { const r = aiClean(it.ex); if (r) o.ex = r }                  // 19.12: 💬 пояснення з полотна (переклад мовою учня, приклад, множина)
    if (it.w === 3 && it.hw) { const h = hwClean(it.hw); if (h) { o.w = 3; o.hw = h } }   // 14.12: ✍ перевірка ДЗ (текст учня + позначки)
    if (o.w && it.rp && typeof it.rp === "object" && isFinite(+it.rp.x) && isFinite(+it.rp.y))         // 14.12: місце дошки біля круга (покладена вручну)
      o.rp = { x: Math.round(Math.max(-4000, Math.min(4000, +it.rp.x))), y: Math.round(Math.max(-4000, Math.min(4000, +it.rp.y))) };
    return o;
  }
  /* злити список b у сховище k: новіше (ed / at) перемагає; повертає {ch — у нас змінилося, lack — у них чогось немає} */
  function mergeInto(k, b, allow) {
    const o = load(k), m = new Map(o.items.map(x => [x.id, x])); let ch = false;
    (b || []).forEach(x0 => { const x = clean(x0); if (!x || (allow && !allow(x, m.get(x.id)))) return; const c = m.get(x.id);
      if (!c || stamp(x) > stamp(c)) { m.set(x.id, x); ch = true } });
    const ids = new Map((b || []).map(x => [x && x.id, x]));
    const lack = [...m.values()].some(x => { const y = ids.get(x.id); return !y || stamp(y) < stamp(x) });
    if (ch) { o.items = [...m.values()].sort((x, y) => x.at - y.at); store(k, o) }
    return { ch, lack };
  }
  const NET = { mode: "", st: "", links: new Map(), peer: null, conn: null, ice: null, other: 0, pend: [], q: [], gone: {} };
  const linkedKeys = () => [...NET.links.values()].filter(l => l.ok && l.skey).map(l => l.skey);
  /* що бачить ця сторінка: учень — своє сховище; викладач — заготовки + сховища учнів, які зараз на уроці */
  function viewKeys(p) { p = p || PAGE; return ROLE === "t" ? [KEY(p, "t"), ...linkedKeys().map(k => KEY(p, k))] : [KEY(p)] }
  function itemsOf(keys, withDel) {
    const m = new Map(); keys.forEach(k => load(k).items.forEach(x => { const c = m.get(x.id); if (!c || stamp(x) > stamp(c)) m.set(x.id, x) }));
    return [...m.values()].filter(x => withDel || !x.x).sort((x, y) => x.at - y.at);
  }
  const view = () => itemsOf(viewKeys()).filter(x => !x.w);           // помітки на полях
  const bview = () => itemsOf(viewKeys()).filter(x => x.w);           // записи на дошках вправ
  const mine = it => ROLE === "t" ? it.by === "t" : it.by === "s" && (it.dev === DEV || (!!NICK() && it.who === NICK()));
  const whoOf = it => it.by === "t" ? (ROLE === "t" ? t().me : t().teacher) : mine(it) ? t().me : (it.who || t().student);
  const nid = () => Date.now().toString(36) + rnd(5);

  function addNote(a, text, extra) {
    const it = Object.assign({ id: nid(), by: ROLE, dev: ROLE === "t" ? "t" : DEV, who: ROLE === "t" ? "" : NICK(), a, t: clip(text, MAXT), at: Date.now() }, extra || {});
    if (it.r == null || it.r === "") delete it.r;
    const ks = ROLE === "t" ? (linkedKeys().length ? linkedKeys().map(k => KEY(PAGE, k)) : [KEY(PAGE, "t")]) : [KEY(PAGE)];
    ks.forEach(k => mergeInto(k, [it])); send({ op: "up", p: PAGE, it }); changed(PAGE);
    return it;
  }
  function touch(id, f) {                                  // змінити помітку в усіх сховищах сторінки, де вона є
    let out = null;
    allKeys(PAGE).forEach(k => { const o = load(k), x = o.items.find(y => y.id === id); if (!x) return; f(x); x.ed = Date.now(); store(k, o); out = x });
    if (out) { send({ op: "up", p: PAGE, it: out }); changed(PAGE) }
  }
  const editNote = (id, text, extra) => touch(id, x => { x.t = clip(text, MAXT); if (extra) Object.keys(extra).forEach(k => { if (extra[k] == null || extra[k] === "") delete x[k]; else x[k] = extra[k] }) });
  const delNote = id => touch(id, x => { x.x = 1 });
  function allKeys(p) { const pre = "sd_mn:" + p; const out = []; try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k === pre || k.startsWith(pre + "|")) out.push(k) } } catch (e) { } return out }
  function lessonPages(les) {                              // сторінки цього (або вказаного) уроку, де є помітки
    les = les || LESSON; const s = new Set(); try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k.startsWith("sd_mn:" + les)) s.add(k.slice(6).split("|")[0]) } } catch (e) { }
    if (les === LESSON) s.add(PAGE); return [...s].sort();
  }

  /* ---------- прив'язка до тексту ---------- */
  const PG = () => document.querySelector(".page");
  const INNER = "p,li,tr,.match>div:not(.cb)";
  const OWN = /^(lk-|sd-|lx-|dc-|smn)/;
  const txt = e => (e ? e.textContent || "" : "").replace(/\s+/g, " ").trim();
  const hkey = s => fnv(s.toLowerCase().replace(/[^a-zäöüßа-яёіїєґ0-9]/g, "").slice(0, 40));
  function TOP() { const p = PG(); return p ? [...p.children].filter(e => !/^(SCRIPT|STYLE|TEMPLATE|svg)$/i.test(e.tagName) && ![...e.classList].some(c => OWN.test(c))) : [] }
  const innerOf = top => [...top.querySelectorAll(INNER)].filter(x => !x.closest(".smn-layer,.sd-pop,.lx-gram") && txt(x).length >= 2 && !x.querySelector("p,li"));
  function anchorOf(el) {
    const p = PG(); if (!p || !el || !p.contains(el) || el === p) return null;
    let top = el; while (top && top.parentElement !== p) top = top.parentElement;
    const tops = TOP(), i = tops.indexOf(top); if (i < 0) return null;
    const inn = el.closest(INNER); let j = -1, tg = top;
    if (inn && inn !== top && top.contains(inn)) { const l = innerOf(top), k = l.indexOf(inn); if (k >= 0) { j = k; tg = inn } }
    return { i, j, h: hkey(txt(tg)), q: txt(tg).slice(0, 90) };
  }
  function resolve(a, tops) {
    tops = tops || TOP(); if (!tops.length) return null;
    const ok = e => e && hkey(txt(e)) === a.h, top = tops[a.i];
    if (a.j < 0) return ok(top) ? top : tops.find(ok) || top || tops[tops.length - 1];
    const e = top && innerOf(top)[a.j]; if (ok(e)) return e;
    for (const x of tops) { const f = innerOf(x).find(ok); if (f) return f }
    return e || top || tops[tops.length - 1];
  }

  /* ---------- переклад рядків мовою уроку ---------- */
  const TRC = new Map();
  /* готові переклади пам'ятаємо на пристрої (sd_mn_tr, до 400 рядків): файл, «Переслати» і Нотатки — одразу з перекладом */
  const TRD = jp(LS("sd_mn_tr"), {}); let trdT = 0;
  const trdPut = (k, v) => { if (!v) return; TRD[k] = v; clearTimeout(trdT); trdT = setTimeout(() => { const ks = Object.keys(TRD); ks.slice(0, Math.max(0, ks.length - 400)).forEach(x => delete TRD[x]); LS("sd_mn_tr", JSON.stringify(TRD)) }, 800) };
  const foreign = s => String(s).split("\n").map(x => x.trim()).filter(x => /[A-Za-zÄÖÜäöüß]{2}/.test(x) && !/[А-Яа-яЁёІіЇїЄєҐґ]/.test(x) && x.length <= 400).slice(0, 6);
  const within = (p, ms) => Promise.race([p, new Promise(r => setTimeout(() => r(null), ms))]);
  const tr1 = (s, ms) => window.siteTr ? within(window.siteTr(s, TL).catch(() => null), ms) : Promise.resolve(null);
  /* 05.12: переклад, виправлений вручну (Mutter — «мама», а не «гайка»), пам'ятаємо на пристрої: sd_mn_fix, до 600 рядків; він важливіший за автоматичний */
  const FIX = jp(LS("sd_mn_fix"), {});
  const fixK = line => L() + "|" + TL + "|" + String(line).trim().toLowerCase();
  function fixSave(text, r) {                              // рядки помітки ↔ рядки перекладу (якщо їх стільки ж)
    const ls = foreign(text), rs = String(r || "").split("\n").map(x => x.replace(/^\s*(→|->)\s*/, "").trim()).filter(Boolean);
    if (!ls.length || ls.length !== rs.length) return;
    ls.forEach((s, i) => { FIX[fixK(s)] = rs[i]; TRC.delete(L() + "|" + TL + "|" + s) });
    const ks = Object.keys(FIX); ks.slice(0, Math.max(0, ks.length - 600)).forEach(x => delete FIX[x]); LS("sd_mn_fix", JSON.stringify(FIX));
  }
  const rLines = it => String(it.r || "").split("\n").map(x => x.replace(/^\s*(→|->)\s*/, "").trim()).filter(Boolean);
  function trLine(line) {
    if (FIX[fixK(line)]) return Promise.resolve(FIX[fixK(line)]);
    { const e = AIL.get(ailK(line)); const v = e && (e[L()] || e.uk || e.ru); if (v) return Promise.resolve(v) }      // 18.12: проверено ИИ — важнее автоматического
    const k = L() + "|" + TL + "|" + line; if (TRC.has(k)) return TRC.get(k);
    if (TRD[k]) { const v = Promise.resolve(TRD[k]); TRC.set(k, v);
      if (TRD[k].startsWith("≈")) tr1(line, 20000).then(r => { if (r && r.x) trdPut(k, String(r.x)) });   // по словах — спробуємо ще раз цілим реченням на наступний раз
      return v }
    const p = (async () => {
      const r = await tr1(line, 7000); if (r && r.x) return String(r.x);
      /* переклад речення не відповів (перекладач браузера ще вантажиться чи його немає) — по словах зі словника сайту */
      const ws = (line.match(/[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß'’-]*/g) || []).filter(w => !/^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|the|a|an)$/i.test(w)).slice(0, 12);
      if (ws.length < 2) return "";
      const g = await Promise.all(ws.map(w => tr1(w, 3000).then(x => x && x.x ? String(x.x).split(/[;,]/)[0].replace(/\s*\(.*?\)/g, "").trim() : "")));
      return g.filter(Boolean).length >= Math.ceil(ws.length / 2) ? "≈ " + g.filter(Boolean).join(" · ") : "";
    })().catch(() => "").then(x => { trdPut(k, x); return x });
    TRC.set(k, p); return p;
  }
  async function trOf(text, ms) {
    const ls = foreign(text); if (!ls.length) return [];
    const all = Promise.all(ls.map(trLine)), res = ms ? await Promise.race([all, new Promise(r => setTimeout(() => r(null), ms))]) : await all;
    return (res || []).map((x, i) => x ? [ls[i], x] : null).filter(Boolean);
  }
  function fillTr(box, text, it) {
    if (!box) return; const id = (box._n = (box._n || 0) + 1);
    if (it && it.r) { box.innerHTML = rLines(it).map(x => `<div>${esc(x)}</div>`).join(""); box.classList.add("fix"); relayout(); return }
    box.classList.remove("fix");
    trOf(text).then(r => { if (box._n !== id || !box.isConnected) return;
      box.innerHTML = r.map(([s, x]) => `<div>${r.length > 1 ? `<i>${esc(s)}</i> ` : ""}${esc(x)}</div>`).join(""); relayout() });
  }
  /* переклад для поля «Переклад» у редакторі: тільки переклад, рядок на рядок */
  const trPlain = text => trOf(text).then(r => r.map(([s, x]) => x).join("\n"));

  /* ---------- малювання ---------- */
  /* мелок: фільтр для неровних кольорових ліній карток (як малюнки уроку) */
  const CRAYON = `<svg class="smn-defs" width="0" height="0" aria-hidden="true" focusable="false"><filter id="smn-crayon" x="-10%" y="-10%" width="120%" height="120%">
    <feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="7" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="3.2" result="d"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.4 1.25" result="g"/><feComposite in="d" in2="g" operator="in"/></filter></svg>`;
  const layer = document.createElement("div"); layer.className = "smn-layer"; layer.setAttribute("aria-label", T.uk.title);
  const plus = document.createElement("button"); plus.type = "button"; plus.className = "smn-plus"; plus.textContent = "＋";
  let hidden = LS("sd_mn_hide") === "1", draft = null, wide = false, pickOn = false, popP = null, popA = null, sureId = "", sureT = 0;
  /* 05.12: у кожної помітки свій колір (фон і чорнило; c — вибраний, інакше — за id) і своя округла форма */
  const NCOL = 8, colOf = it => it && it.c != null ? it.c : (parseInt(fnv((it && it.id) || "x"), 36) || 0) % NCOL;
  function shapeOf(id) {
    const h = parseInt(fnv(id + "~"), 36) || 0, v = k => 34 + ((h >>> (k * 3)) % 7) * 3;   // 34…52 px — округлі кути, у кожної трохи інакші
    return `${v(0)}px ${v(1)}px ${v(2)}px ${v(3)}px / ${v(4)}px ${v(5)}px ${v(6)}px ${v(7)}px`;
  }
  const canTr = it => mine(it) || ROLE === "t";
  const aiUndo = id => touch(id, x => { if (x.v0) { x.t = x.v0; delete x.v0 } x.v = Object.assign({}, x.v || { l: [] }, { h: vh(x.t), keep: 1 }) });
  function aiNote(it) {                                   // ✨ что исправил ИИ (+ ↩ вернуть, у преподавателя)
    if (it) return "";                                    // 19.12 (просьба преподавателя): правка ИИ — незаметно, без строки «✨ …» и ↩
    const ns = it.v && it.v.l ? it.v.l.filter(e => e.n).map(e => e.n) : []; if (!ns.length && !it.v0) return "";
    const tt = L() === "ru" ? { t: "Проверено ИИ", u: "Вернуть, как было написано" } : { t: "Перевірено ШІ", u: "Повернути, як було написано" };
    return `<div class="smn-ai" title="${esc(tt.t)}">✨ ${esc(ns.join(" · ") || tt.t)}${it.v0 && ROLE === "t" ? ` <button type="button" data-mn="aiundo" title="${esc(tt.u)}" aria-label="${esc(tt.u)}">↩</button>` : ""}</div>`;
  }
  function card(it) {
    const tt = t(), m = mine(it), del = m || ROLE === "t", ed = m, k = ` k${colOf(it)}`, sh = ` style="--shape:${shapeOf(it.id)}"`;
    if (sureId === it.id) return `<div class="smn-c${k} ${it.by === "t" ? "bt" : "bs"}" data-id="${esc(it.id)}"${sh}><div class="smn-t">${esc(tt.del)}?</div><div class="smn-row"><button class="smn-b" data-mn="nosure">${esc(tt.cancel)}</button><button class="smn-b dan" data-mn="del">${esc(tt.sure)}</button></div></div>`;
    if (draft && draft.id === it.id) return edBox(it.t, it.by, it);
    const trEd = canTr(it) && foreign(it.t).length ? ` data-mn="tred" role="button" tabindex="0" title="${esc(tt.trEdit)}"` : "";
    return `<div class="smn-c${k} ${it.by === "t" ? "bt" : "bs"}${m ? " mine" : ""}" data-id="${esc(it.id)}" tabindex="0"${sh}>
      <div class="smn-h"${m ? ` title="${esc(tt.drag)}"` : ""}><b>${esc(whoOf(it))}</b><small>${hhmm(it.at)}</small><span class="smn-sp"></span>${ed ? `<button type="button" data-mn="edit" title="${esc(tt.edit)}" aria-label="${esc(tt.edit)}">✏️</button>` : ""}${del ? `<button type="button" data-mn="ask" title="${esc(tt.del)}" aria-label="${esc(tt.del)}">🗑</button>` : ""}</div>
      <div class="smn-t" lang="${foreign(it.t).length ? TL : ""}">${esc(it.t)}</div><div class="smn-tr${trEd ? " can" : ""}" data-tr="${esc(it.id)}"${trEd}></div>${aiNote(it)}</div>`;
  }
  function edBox(v, by, it) {
    const tt = t(), c = draft && draft.c != null ? draft.c : colOf(it || { id: (draft && draft.nid) || "new" }), id0 = (it && it.id) || (draft && draft.nid) || "new";
    const dots = Array.from({ length: NCOL }, (_, i) => `<button type="button" class="smn-dot k${i}${i === c ? " on" : ""}" data-mn="col" data-c="${i}" aria-label="${esc(tt.color)} ${i + 1}" aria-pressed="${i === c}"></button>`).join("");
    return `<div class="smn-c smn-ed k${c} ${(by || ROLE) === "t" ? "bt" : "bs"}" style="--shape:${shapeOf(id0)}"><textarea maxlength="${MAXT}" placeholder="${esc(tt.ph)}" aria-label="${esc(tt.ph)}">${esc(v || "")}</textarea>
    <label class="smn-trl" hidden><span>${esc(tt.trLbl)}</span><button type="button" class="smn-trx" data-mn="trauto" title="${esc(tt.trAuto)}" aria-label="${esc(tt.trAuto)}" hidden>↺</button>
      <textarea class="smn-tri" rows="1" maxlength="600" placeholder="${esc(tt.trPh)}" aria-label="${esc(tt.trLbl)}"></textarea></label>
    <div class="smn-cols" role="group" aria-label="${esc(tt.color)}">${dots}</div>
    <div class="smn-row"><button type="button" class="smn-b" data-mn="cancel">${esc(tt.cancel)}</button><button type="button" class="smn-b pri" data-mn="save">${esc(tt.save)}</button></div></div>`;
  }
  const isFree = a => !!a && a.x != null && a.y != null;
  function groups() {                                      // помітки за місцем: Map(елемент → [помітки]); вільні (a.x/a.y) — окремо, layer._f
    const tops = TOP(), g = new Map(), f = [];
    view().forEach(it => { const el = resolve(it.a, tops); if (!el || !el.getClientRects().length) return;
      if (isFree(it.a)) { f.push({ it, el }); return }
      if (!g.has(el)) g.set(el, []); g.get(el).push(it) });
    if (draft && !draft.id && !isFree(draft.a)) { const el = resolve(draft.a, tops); if (el && !g.has(el)) g.set(el, []) }
    layer._f = f;
    return g;
  }
  const tilt = id => (((parseInt(fnv(id), 36) || 0) % 7) - 3) * .45;          // трохи навскіс — як від руки
  function freeHtml() {                                    // вільні помітки: там, де написали (трохи заходять на вправу)
    let h = (layer._f || []).map(({ it }) => `<div class="smn-g smn-free" data-f="${esc(it.id)}" style="--tilt:${tilt(it.id)}deg">${card(it)}</div>`).join("");
    if (draft && !draft.id && isFree(draft.a)) h += `<div class="smn-g smn-free" data-f="_new">${edBox("", ROLE)}</div>`;
    return h;
  }
  const active = () => !hidden && !!PG() && (view().length > 0 || !!draft || NET.links.size > 0);
  function shift() {                                       // місце праворуч: якщо поля мало — сторінка трохи вліво (дошка — поверх вправи, сторінку не зсуває)
    const margin = active() && (view().some(x => !isFree(x.a)) || (draft && !isFree(draft.a)));   // вільні помітки лежать на вправі — сторінку не зсуваємо
    const W = R.clientWidth, P = 940, nat = (W - P) / 2;
    let ml = nat, mr = nat, on = margin && W >= 1000 && nat < 250;
    if (on) { mr = 290; ml = Math.max(14, Math.min(nat, W - P - mr)) }
    if (on) { R.style.setProperty("--mn-ml", ml + "px"); R.style.setProperty("--mn-mr", mr + "px") }
    R.classList.toggle("sd-mn-shift", on);
  }
  let rT = 0;
  const relayout = () => { cancelAnimationFrame(rT); rT = requestAnimationFrame(() => { layout(); bdPos() }) };
  function render() {
    try { if (ROLE === "t") { clearTimeout(VET.rq); VET.rq = setTimeout(() => { try { vetQueue(itemsOf(allKeys(PAGE), false)) } catch (e) { } }, 600) } } catch (e) { }      // 18.12: ✨ проверка ИИ новых и изменённых заметок
    badge();
    shift(); bdRender();
    if (!active()) { layer.innerHTML = ""; R.classList.remove("sd-mn-wide"); if (popP) popRefresh(); return }
    const p = PG(), r = p.getBoundingClientRect(), W = R.clientWidth;
    wide = W - r.right >= 230 || !!RING(); R.classList.toggle("sd-mn-wide", wide);          // ⭕ в круге — карточками на внешнем круге (ringPos)
    const g = groups(); let h = "";
    if (wide) {
      g.forEach((L_, el) => { const k = anchorKey(el); h += `<div class="smn-g" data-k="${esc(k)}">${L_.map(card).join("")}${draft && !draft.id && draftEl() === el ? edBox("", ROLE) : ""}</div>` });
    } else {
      g.forEach((L_, el) => { if (!L_.length) return; const tb = L_.some(x => x.by === "t"); h += `<button type="button" class="smn-pin${tb ? " bt" : ""}" data-k="${esc(anchorKey(el))}" aria-label="📌 ${esc(t().n(L_.length))}">📌${L_.length > 1 ? L_.length : ""}</button>` });
    }
    h += freeHtml();
    layer.innerHTML = CRAYON + h; layer._g = g;
    layer.querySelectorAll("[data-tr]").forEach(b => { const it = view().find(x => x.id === b.dataset.tr); if (it) fillTr(b, it.t, it) });
    wireEd(layer);
    layout();
    if (popP) popRefresh();
    if (!wide && draft && !popP && !isFree(draft.id ? (view().find(x => x.id === draft.id) || {}).a : draft.a)) { const el = draft.id ? resolve((view().find(x => x.id === draft.id) || {}).a || draft.a) : draftEl(); if (el) popOpenFor(el) }
  }
  const akMap = new WeakMap(); let akN = 0;
  const anchorKey = el => { if (!akMap.has(el)) akMap.set(el, "g" + (++akN)); return akMap.get(el) };
  const draftEl = () => draft ? resolve(draft.a) : null;
  function layoutFree(sx, sy) {
    const DW = R.scrollWidth;
    layer.querySelectorAll(".smn-free").forEach(b => {
      const id = b.dataset.f, ent = id === "_new" ? (draft && { a: draft.a, el: draftEl() }) : (layer._f || []).map(x => ({ a: x.it.a, el: x.el, id: x.it.id })).find(x => x.id === id);
      if (!ent || !ent.el) return; const er = ent.el.getBoundingClientRect(), w = 240;
      let x = er.left + sx + ent.a.x, y = er.top + sy + ent.a.y; x = Math.max(4, Math.min(DW - w - 6, x));
      Object.assign(b.style, { left: x + "px", top: y + "px", width: w + "px" });
    });
  }
  function layout() {
    const p = PG(); if (!p || !layer._g) return;
    const o = layer.getBoundingClientRect(), r = p.getBoundingClientRect(), sx = -o.left, sy = -o.top, W = R.clientWidth;
    layoutFree(sx, sy);
    { const rg = RING(); if (rg && !bdL.hidden) return ringPos(rg); if (rg) { layer.querySelectorAll(".smn-ln").forEach(x => x.remove()); return } }
    icDraw(null);
    if (wide) {
      const left = r.right + sx + 16, w = Math.min(300, W - r.right - 30); let last = -1e9;
      const rows = [...layer._g.keys()].map(el => ({ el, y: el.getBoundingClientRect().top + sy, box: layer.querySelector(`.smn-g[data-k="${anchorKey(el)}"]`) })).filter(x => x.box).sort((a, b) => a.y - b.y);
      layer.querySelectorAll(".smn-ln").forEach(x => x.remove());
      rows.forEach(o => { const y = Math.max(o.y - 4, last + 10); Object.assign(o.box.style, { left: left + "px", top: y + "px", width: w + "px" }); last = y + o.box.offsetHeight;
        const ln = document.createElement("i"); ln.className = "smn-ln" + (o.box.querySelector(".bt") ? " bt" : ""); Object.assign(ln.style, { left: (r.right + sx + 2) + "px", top: (o.y + 9) + "px", width: Math.max(8, left - r.right - sx - 2) + "px" }); layer.appendChild(ln) });
    } else {
      layer.querySelectorAll(".smn-pin").forEach(b => { const el = [...layer._g.keys()].find(e => anchorKey(e) === b.dataset.k); if (!el) return; const er = el.getBoundingClientRect();
        b.style.left = (Math.min(er.right, r.right) + sx - 30) + "px"; b.style.top = (er.top + sy - 8) + "px" });
    }
  }
  function badge() {
    const b = document.querySelector(".sb-mn"); if (!b) return; const n = view().length, live = NET.links.size > 0 && [...NET.links.values()].some(l => l.ok);
    b.dataset.n = n ? String(n > 99 ? "99+" : n) : ""; b.classList.toggle("live", live); b.classList.toggle("off", hidden);
    const tt = t(), lb = tt.btn + (n ? " · " + n : "") + (live ? " · 🟢" : ""); b.title = lb; b.setAttribute("aria-label", lb);
  }

  /* ---------- 🧑‍🏫 Міні-дошка поверх вправи (05.12, v2 — за побажанням викладача) ----------
     Язичок «Дошка» — біля правого краю поточної вправи. Натиснули — праворуч угорі видимої частини вправи з'являється невелика
     біла напівпрозора дошка (трохи більша за помітку) поверх вправи; текст сторінки не зсувається. Шрифт — Shantell, невеликий.
     Поки пишеш, співрозмовник бачить кожну літеру (повідомлення op "live" — не зберігається; серцебиття раз на 5 с, без нього привид зникає за 15 с).
     Enter — дошка зберігається: запис w:1 (a — вправа + a.x/a.y — місце від її лівого верхнього кута; px/py — те саме в тисячних, для старого mn.js),
     і лишається на сторінці іграшковою шкільною дошечкою. Без автоперекладу (на відміну від поміток). Shift+Enter — новий рядок, Esc / ✕ — закрити без збереження.
     Свою дошечку можна перетягти куди завгодно (і до іншої вправи) або клацнути — змінити; ✕ — стерти (викладач — будь-яку).
     Записи старої великої дошки (px/py без a.x) лягають на те саме місце вправи. */
  const MARK = ["#1C2238", "#1F5FD1", "#D2353F", "#12875A", "#8A3FD1"];
  const BW = () => Math.max(220, Math.min(300, R.clientWidth - 24));
  const HWW = () => Math.max(240, Math.min(440, R.clientWidth - 24));                 // 14.12: ✍ перевірка ДЗ
  const BD = { ed: null, el: null, ta: null, drag: null, lT: 0, gh: new Map(), col: Math.max(0, Math.min(MARK.length - 1, +LS("sd_mn_bdc") || 0)) };
  const bdL = document.createElement("div"); bdL.className = "smn-layer smn-bdl";
  /* 14.12 (вечер): в круге язычки — круглыми значками на ободке (без слов, подпись — в подсказке): svg .smn-bdi видно только в круге (mn.css) */
  const BDI = { b: '<rect x="3.5" y="4.5" width="17" height="11.5" rx="1.8"/><path d="M12 16v3.5M8.5 20h7M7 8.5h6M7 11.8h4"/>',
    ai: '<path d="M10 3.5l1.6 4.6 4.6 1.6-4.6 1.6L10 16l-1.6-4.7-4.6-1.6 4.6-1.6z"/><path d="M17.5 13.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z"/>',
    hw: '<path d="M4.5 19.5l1-4L15.8 5.2a2 2 0 0 1 2.9 2.9L8.5 18.4z"/><path d="M13.8 7.2l2.9 2.9"/><path d="M13.5 19.5l2 2 4-4.3"/>',
    /* 19.12: ✎ одна кнопка в круге (полотно), опции полотна — ✍ ДЗ, 💬 пояснение, ☰ все пометки */
    pen: '<path d="M5 19l1.1-4.3L16 4.8a2.1 2.1 0 0 1 3 3L9.1 17.7z"/><path d="M14.3 6.6l3 3"/><path d="M5 19l4.1-1.3"/>',
    ex: '<path d="M3.8 5.5h10v6.8H8.6l-3.2 2.8v-2.8H3.8z"/><path d="M15.8 9.2h4.4v6.6h-1.4v2.6l-3-2.6h-4.6v-1.9"/><path d="M6.6 9.1h4.4"/>',
    mn: '<path d="M5.5 7h13M5.5 12h13M5.5 17h8.5"/>' };
  const bdi = k => `<svg class="smn-bdi" viewBox="0 0 24 24" aria-hidden="true">${BDI[k]}</svg>`;
  bdL.innerHTML = `<button type="button" class="smn-bdt">${bdi("b")}<span class="smn-bdtw" aria-hidden="true"></span><span class="smn-bdtl"></span></button><div class="smn-wbs"></div>`;
  const bTab = bdL.querySelector(".smn-bdt"), bWrap = bdL.querySelector(".smn-wbs");
  const EXS = () => { const l = TOP().filter(e => e.classList.contains("ex")); return l.length ? l : TOP().filter(e => e.offsetHeight > 80) };
  function curEx() {                                       // вправа посередині екрана (або найближча до середини)
    const l = EXS(); if (!l.length) return null; const mid = innerHeight * .42; let best = null, bd = 1e9;
    l.forEach(e => { const r = e.getBoundingClientRect(); if (!r.height) return; const d = r.top > mid ? r.top - mid : r.bottom < mid ? mid - r.bottom : 0; if (d < bd) { bd = d; best = e } });
    return best;
  }
  const exOf = n => { const p = PG(); if (!p || !n || !p.contains(n) || n === p) return null; let x = n; while (x && x.parentElement !== p) x = x.parentElement; return x && TOP().includes(x) ? x : null };
  const canDelB = it => mine(it) || ROLE === "t";
  const mkOf = it => MARK[it && it.c != null && it.c < MARK.length ? it.c : 0];
  const ci = (v, lo, hi) => Math.round(Math.max(lo, Math.min(hi, +v || 0)));
  /* місце дошечки: a.x/a.y — від лівого верхнього кута вправи; старі записи — px/py у тисячних частках колишньої великої дошки */
  function bdXY(it) {
    const el = resolve(it.a); if (!el || !el.isConnected || !el.getClientRects().length) return null; const er = el.getBoundingClientRect();
    return { el, er, x: it.a.x != null ? it.a.x : (it.px || 0) / 1000 * er.width, y: it.a.y != null ? it.a.y : (it.py || 0) / 1000 * Math.max(er.height, 380) };
  }
  function bdSpot(it, w) {
    const p = bdXY(it); if (!p) return null; const o = bdL.getBoundingClientRect(); w = w || BW();
    return { left: Math.max(4, Math.min(R.scrollWidth - w - 6, p.er.left - o.left + p.x)), top: Math.max(4, p.er.top - o.top + p.y) };
  }
  const bdPx = a => { const el = resolve(a), r = el && el.getBoundingClientRect(); if (!r || !r.width) return { px: 0, py: 0 };
    return { px: ci(a.x / r.width * 1000, 0, 980), py: ci(a.y / Math.max(r.height, 380) * 1000, 0, 980) } };
  function wbHtml(it, ghost) {
    if (it.ai || it.k === "ai") return aiHtml(it, ghost);
    if (it.hw || it.k === "hw") return hwHtml(it, ghost);
    if (ghost && it.k === "pen" && RING()) return penGhost(it);
    const tt = t(), m = !ghost && mine(it), del = !ghost && canDelB(it);
    return `<div class="smn-wb${ghost ? " ghost" : ""}${m ? " mine" : ""}" data-id="${esc(it.id)}" style="--mk:${mkOf(it)};--tilt:${ghost ? 0 : (tilt(it.id) * .5).toFixed(2)}deg"${m ? ` title="${esc(tt.bdEdit)}"` : ""}>
      <div class="smn-wbh"><b>${esc(ghost ? tt.bdWrites(whoOf(it)) : whoOf(it))}</b>${ghost ? "" : `<small>${hhmm(it.at)}</small>`}<span class="smn-sp"></span>${del ? `<button type="button" data-b="del" title="${esc(tt.bdDel)}" aria-label="${esc(tt.bdDel)}">✕</button>` : ""}</div>
      <div class="smn-wbt" lang="${foreign(it.t).length ? TL : ""}">${esc(it.t)}${ghost ? `<i class="smn-caret" aria-hidden="true"></i>` : ""}</div>${it.ex || (ghost && it.ai) ? `<div class="smn-air">${aiResHtml(it.ex || it.ai, "", "")}</div>` : ""}</div>`;
  }
  function bdRender() {
    const tt = t(), p = PG(); bdL.hidden = !p; if (!p) return;
    bTab.hidden = !EXS().length; bTab.querySelector(".smn-bdtl").textContent = tt.bd; bTab.title = tt.bdOpen; bTab.setAttribute("aria-label", tt.bdOpen);
    aTab.hidden = bTab.hidden || ROLE !== "t"; aiDot(); aTab.setAttribute("aria-label", tt.aiOpen);
    const hk = hwHas(); hTab.hidden = aTab.hidden; hTab.querySelector(".smn-bdtl").textContent = tt.hw; hTab.classList.toggle("has", hk);
    { const inR = !!RING(); if (inR) bTab.hidden = aTab.hidden = hTab.hidden = true; pTab.hidden = !inR || !EXS().length;      // 19.12: у колі — один ✎ (полотно)
      pTab.classList.toggle("has", hk && ROLE === "t"); const pt_ = hk && ROLE === "t" ? tt.hwDraft : PT().open; pTab.title = pt_; pTab.setAttribute("aria-label", pt_); pTab.classList.toggle("on", !!(BD.ed && BD.ed.k === "pen")) }
    { const ht = hk ? tt.hwDraft : tt.hwOpen; hTab.title = ht; hTab.setAttribute("aria-label", ht) }
    const edId = BD.ed && BD.ed.id, gh = [...BD.gh.values()].filter(g => g.p === PAGE);
    const its = hidden ? [] : bview().filter(x => x.id !== edId && !BD.gh.has(x.id));
    if (!BD.drag) bWrap.innerHTML = its.map(it => wbHtml(it)).join("") + gh.map(g => wbHtml(g, true)).join("");
    bdEd(); bdPos();
  }
  /* ⭕ 12.12 (v2): упражнение в круге (play.js, window.sdRing: R — бумага, Ro — внешнее кольцо). Язычки «Доска» и «AI» — на кольце справа (3 часа);
     новая дошечка открывается сбоку от кольца (где свободнее); сохранённые дошечки и ✨ AI пристраиваются снаружи кольца по его дуге — справа и слева по очереди
     (место a.x/a.y не меняется: в листе они там же, где были). Новое упражнение — дошечки «прилетают» заново. */
  function RING() { const r = window.sdRing; return r && r.on && r.card && r.card.isConnected ? r : null }
  const ringX = (rg, y, r) => { const k = (y - rg.cy) / r; return Math.abs(k) >= 1 ? 0 : r * Math.sqrt(1 - k * k) };
  let ringCard = null;
  /* 14.12: язычки «Дошка», «AI», «ДЗ» — стовпчиком, посередині на висоті yc */
  function tabsAt(x, yc, edge) {
    const L_ = [bTab, aTab, hTab, pTab].filter(b => !b.hidden), hs = L_.map(b => b.offsetHeight || 60), tot = hs.reduce((a, b) => a + b, 0) + 8 * (L_.length - 1);
    let y = yc - tot / 2; L_.forEach((b, i) => { b.style.opacity = ""; Object.assign(b.style, { left: x + "px", top: y + "px" }); b.classList.toggle("edge", !!edge); y += hs[i] + 8 });
  }
  /* 14.12 («відкріпити дошку»): у крузі дошку можна покласти куди завгодно — rp = місце лівого верхнього кута від центру круга
     в тисячних частках півосей зовнішнього кільця (x — Rox, y — Ro), тож на іншому екрані вона ляже туди ж відносно круга */
  const rpOf = (x, y, rg) => ({ x: ci((x - rg.cx) / (rg.Rox || rg.Ro || rg.R) * 1000, -4000, 4000), y: ci((y - rg.cy) / (rg.Ro || rg.R) * 1000, -4000, 4000) });
  function rpPlace(el, rp, rg) {
    const o = bdL.getBoundingClientRect(), w = el.offsetWidth || 240, h = Math.min(el.offsetHeight || 80, innerHeight * .6);
    const x = Math.max(4, Math.min(R.clientWidth - w - 4, rg.cx + rp.x / 1000 * (rg.Rox || rg.Ro || rg.R))), y = Math.max(4, Math.min(innerHeight - h - 4, rg.cy + rp.y / 1000 * (rg.Ro || rg.R)));
    Object.assign(el.style, { left: (x - o.left) + "px", top: (y - o.top) + "px" });
  }
  /* поклали дошку, на якій пишемо: у крузі — вільне місце (і наступна нова відкриється там же), на аркуші — до вправи під кутом */
  function edDrop(el, x, y) {
    const ed = BD.ed; if (!ed) return; const rg = RING();
    if (rg) { ed.rp = rpOf(x, y, rg); ed.rpD = true; LS("sd_mn_rp_" + (ed.k || "b"), JSON.stringify(ed.rp)) } else ed.a = dropAnchor(el, x, y, ed.a);
    bdPos(); liveSend();
  }
  const rpLast = k => { const v = jp(LS("sd_mn_rp_" + k), null); return v && isFinite(+v.x) && isFinite(+v.y) ? { x: +v.x, y: +v.y } : null };
  /* ▮ 30.12: между боковыми полосами. ✎ — на правой полосе; полотно, где пишут, — посередине; написанное уходит словами за стекло (flatWords).
     Остальные дошечки (проверка ДЗ, ✨) и «живые» чужие — у правого края, под окнами видео. Карточки уже написанного не раскладываются: они за стеклом */
  function flatPos(rg) {
    const GE = window.sdRailGeo, n = GE ? GE.d.n : 48, o = bdL.getBoundingClientRect(), W = rg.x1 - rg.x0, y0 = rg.yc + 8, ic = GE ? GE.d.ic : 28; tabsAt((rg.xr || rg.x1) + n / 2 - ic / 2, innerHeight - 10 - ic / 2 - 2 * (ic + 8), false);
    let y = y0; const side = (el, w, L) => { el.style.width = w + "px"; Object.assign(el.style, { left: (rg.x1 - w - 14 - L.left) + "px", top: (y - L.top) + "px" }); y += (el.offsetHeight || 80) + 10 };
    bWrap.querySelectorAll(".smn-wb").forEach(b => { if (b.classList.contains("drag")) return; const gh = b.classList.contains("ghost"), it = gh ? BD.gh.get(b.dataset.id) : bview().find(x => x.id === b.dataset.id), mine_ = !!it && resolve(it.a) === rg.card;
      b.hidden = !mine_ || (!gh && it.w !== 3 && foldOk(it)); if (b.hidden) return;
      if (b.classList.contains("smn-pg")) return penPlace(b, rg); if (it.rp) return rpPlace(b, it.rp, rg); side(b, b.classList.contains("smn-hw") ? Math.min(440, W - 40) : Math.min(260, W - 40), o) });
    if (layer._g) { layer.querySelectorAll(".smn-ln").forEach(x => x.remove()); const lo = layer.getBoundingClientRect();
      layer._g.forEach((L_, el) => { const box = layer.querySelector(`.smn-g[data-k="${anchorKey(el)}"]`); if (!box) return; const ed = !!draft && (draft.id ? L_.some(x => x.id === draft.id) : draftEl() === el), vis = ed && rg.card.contains(el);
        box.querySelectorAll(".smn-c[data-id]").forEach(c => c.classList.toggle("smn-fold", !(draft && draft.id === c.dataset.id))); box.style.display = vis ? "" : "none"; if (vis) side(box, Math.min(260, W - 40), lo) }) }
    if (BD.el && BD.ed && BD.ed.k === "pen") penPlace(BD.el, rg);
    else if (BD.el && BD.ed && !BD.el.classList.contains("drag")) { if (BD.ed.rp) rpPlace(BD.el, BD.ed.rp, rg); else side(BD.el, BD.ed.k === "hw" ? Math.min(560, W - 40) : 260, o) }
    icDraw(rg);
  }
  function ringPos(rg) { if (rg.flat) return flatPos(rg);                // v3 (12.12): дошечки, ✨ AI и 📌 пометки — карточками на полупрозрачном внешнем круге (sdRing.Ro … Ro2), центром на его средней линии
    const W = R.clientWidth, H = innerHeight, Ro = rg.Ro || rg.R + 58, Ro2 = rg.Ro2 || Ro + 220, Rm2 = (Ro + Ro2) / 2, Rox = rg.Rox || Ro, Ro2x = rg.Ro2x || Ro2, Rmx = (Rox + Ro2x) / 2,   // v4: овал — своя полуось по x
      sw = Math.round(Math.max(170, Math.min(240, Ro2x - Rox - 14)));
    const top0 = Math.max(rg.cy - Rm2 * .62, (rg.top || 0) > 30 ? rg.top + 8 : 8), bot = H - 64;
    const tw = bTab.offsetWidth || 30, tx = rg.cx + (rg.Rx || rg.R) + Math.max(2, ((Ro - rg.R) - tw) / 2);
    tabsAt(tx, rg.cy + 6, false);
    const hwW = Math.round(Math.max(sw, Math.min(440, rg.cx - Rox - 16)));          // 14.12: ✍ перевірка ДЗ — ширша (текст учня)
    const its = [...bWrap.querySelectorAll(".smn-wb")].filter(b => !b.classList.contains("drag")).map(b => { const id = b.dataset.id, gh = b.classList.contains("ghost"),
      it = gh ? BD.gh.get(id) : bview().find(x => x.id === id), el = it && resolve(it.a); return { b, it, gh, mine: el === rg.card, at: (it && it.at) || 0, L: bdL, rp: it && it.rp } });
    its.forEach(x => { x.b.hidden = !x.mine || (!x.gh && (folded(x.it) || rimIn(x.it))); if (!x.b.hidden) x.b.style.width = (x.b.classList.contains("smn-hw") ? hwW : sw) + "px" });   // 17.12: через минуту — значком на призрачном круге
    const notes = [];
    if (layer._g) layer.querySelectorAll(".smn-ln").forEach(x => x.remove());
    if (layer._g) layer._g.forEach((L_, el) => { const box = layer.querySelector(`.smn-g[data-k="${anchorKey(el)}"]`); if (!box) return;
      box.querySelectorAll(".smn-c[data-id]").forEach(c => { const it = L_.find(x => x.id === c.dataset.id); c.classList.toggle("smn-fold", !!it && (folded(it) || rimIn(it))) });   // 17.12; 18.12 — и свежая: надписью по краю круга
      L_ = L_.filter(x => !folded(x) && !rimIn(x));
      const vis = rg.card.contains(el) && el.getClientRects().length > 0 && (L_.length || (draft && !draft.id && draftEl() === el)); box.style.display = vis ? "" : "none";
      if (vis) { box.style.width = sw + "px"; notes.push({ b: box, at: Math.min(...L_.map(x => x.at || 9e15), draft && !draft.id && draftEl() === el ? Date.now() : 9e15), L: layer }) } });
    const fresh = ringCard !== rg.card; ringCard = rg.card;
    const on = its.filter(x => x.mine && !x.gh && !x.rp && !x.b.hidden).concat(notes).sort((a, b) => a.at - b.at), col = { r: top0, l: top0 };
    its.filter(x => x.mine && !x.gh && x.rp && !x.b.hidden).forEach(x => rpPlace(x.b, x.rp, rg));                // 14.12: поклали вручну — лежить там, де поклали
    let n = 0; const place = (x, side) => { const b = x.b, h = b.offsetHeight || 80, o = x.L.getBoundingClientRect(); let y = col[side];
      const botS = sd => Math.min(bot, window.sdSideMenu && window.sdSideMenu[sd] ? window.sdSideMenu[sd] - 10 : 1e9);     // 13.12: снизу по бокам — меню сайта
      if (y + h > botS(side) && col[side === "r" ? "l" : "r"] + h <= botS(side === "r" ? "l" : "r")) { side = side === "r" ? "l" : "r"; y = col[side] }
      const yc = y + h / 2, dy = Math.min(Rm2, Math.abs(yc - rg.cy)), ext = Rmx * Math.sqrt(1 - (dy / Rm2) * (dy / Rm2));
      let left = side === "r" ? rg.cx + ext - sw / 2 : rg.cx - ext - sw / 2; left = Math.max(6, Math.min(W - sw - 6, left));
      if (side === "r") left = Math.max(left, rg.cx + Rox + 8); else left = Math.min(left, rg.cx - Rox - 8 - sw);
      Object.assign(b.style, { left: (left - o.left) + "px", top: (y - o.top) + "px" }); b.style.setProperty("--ox", (side === "r" ? -40 : 40) + "px"); col[side] = y + h + 12; return side };
    on.forEach((x, i) => { place(x, n++ % 2 ? "l" : "r"); if (fresh) { x.b.classList.remove("smn-orb"); void x.b.offsetWidth; x.b.style.setProperty("--od", (i * 70) + "ms"); x.b.classList.add("smn-orb") } });
    /* новая / изменяемая дошечка и «живая» чужая — на внешнем круге сбоку, посередине; сторона — где меньше карточек */
    const fr = col.r <= col.l ? "r" : "l", ob = bdL.getBoundingClientRect(), fx = fr === "r" ? Math.min(W - sw - 6, Math.max(rg.cx + Rox + 8, rg.cx + Rmx - sw / 2)) : Math.max(6, Math.min(rg.cx - Rox - 8 - sw, rg.cx - Rmx - sw / 2)), fy = rg.cy - 90;
    its.filter(x => x.mine && x.gh).forEach((x, i) => x.b.classList.contains("smn-pg") && !(BD.ed && BD.ed.k === "pen") ? penPlace(x.b, rg) : x.rp ? rpPlace(x.b, x.rp, rg) : Object.assign(x.b.style, { left: (fx - ob.left) + "px", top: (fy + 20 + i * 30 - ob.top) + "px" }));
    if (BD.el && BD.ed && BD.ed.k === "pen") penPlace(BD.el, rg);
    else if (BD.el && BD.ed && !BD.el.classList.contains("drag")) {
      const hw = BD.ed.k === "hw", w = hw ? hwW : Math.max(sw, 220); BD.el.style.width = w + "px";
      if (BD.ed.rp) rpPlace(BD.el, BD.ed.rp, rg);
      else { const x = hw ? (fr === "r" ? Math.min(W - w - 6, rg.cx + Rox + 8) : Math.max(6, rg.cx - Rox - 8 - w)) : fx, h = BD.el.offsetHeight || 200;
        Object.assign(BD.el.style, { left: (x - ob.left) + "px", top: (Math.max(8, Math.min(fy, H - h - 12)) - ob.top) + "px" }) } }
    icDraw(rg);
  }
  document.addEventListener("gm:ring", () => { try { render() } catch (e) { bdPos() } });
  function bdPos() {
    if (bdL.hidden) return; const W = R.clientWidth; { const rg = RING(); if (rg) { [bTab, aTab, hTab].forEach(b => b.classList.toggle("off", !!BD.ed)); pTab.classList.toggle("off", !!BD.ed && BD.ed.k !== "pen"); return ringPos(rg) } }
    /* язичок: біля правого краю вправи, посередині її видимої частини */
    const ex = curEx(); [bTab, aTab, hTab].forEach(b => b.classList.toggle("off", !!BD.ed));
    if (ex) { const er = ex.getBoundingClientRect(), pr = PG().getBoundingClientRect(), top = Math.max(er.top, 64), bot = Math.min(er.bottom, innerHeight - 10);
      if (bot - top < 40) [bTab, aTab, hTab].forEach(b => b.style.opacity = "0");
      else { const w = bTab.offsetWidth || 30, x = Math.min(W - w, Math.max(er.right + 2, pr.right - w - 2)); tabsAt(x, (top + bot) / 2, x >= W - w) } }
    bWrap.querySelectorAll(".smn-wb").forEach(b => { if (b.classList.contains("drag")) return;
      const id = b.dataset.id, it = b.classList.contains("ghost") ? BD.gh.get(id) : bview().find(x => x.id === id), hw = b.classList.contains("smn-hw"), s = it && bdSpot(it, hw ? HWW() : BW());
      b.hidden = !s; if (s) Object.assign(b.style, { left: s.left + "px", top: s.top + "px", width: (hw ? HWW() : BW()) + "px" }) });
    if (BD.el && BD.ed && !BD.el.classList.contains("drag")) { const ww = BD.ed.k === "hw" ? HWW() : BW(), s = bdSpot(BD.ed, ww); if (s) Object.assign(BD.el.style, { left: s.left + "px", top: s.top + "px", width: ww + "px" }) }
  }
  /* дошка, на якій зараз пишемо */
  function bdEd() {
    const ed = BD.ed;
    if (!ed) { if (BD.el) { BD.el.remove(); BD.el = BD.ta = null } return }
    if (BD.el && BD.el._ed === ed) { BD.el.style.setProperty("--mk", MARK[ed.c] || MARK[0]); return }
    if (BD.el) BD.el.remove();
    if (ed.k === "ai") return aiEd(ed);
    if (ed.k === "hw") return hwEd(ed);
    if (ed.k === "pen") return penEd(ed);
    const tt = t(), el = BD.el = document.createElement("div"); el._ed = ed; el.className = "smn-wb smn-wbe"; el.style.setProperty("--mk", MARK[ed.c] || MARK[0]);
    el.setAttribute("role", "group"); el.setAttribute("aria-label", tt.bdEx);
    el.innerHTML = `<div class="smn-wbh smn-wbbar" title="${esc(tt.drag)}"><span class="smn-bdmk" role="group" aria-label="${esc(tt.bdMark)}">${MARK.map((c, i) =>
      `<button type="button" class="smn-mk${i === ed.c ? " on" : ""}" data-c="${i}" style="--mk:${c}" aria-label="${esc(tt.bdMark)} ${i + 1}" aria-pressed="${i === ed.c}"></button>`).join("")}</span><span class="smn-sp"></span>
      <button type="button" class="smn-wbok" data-e="ok" title="${esc(tt.bdSave)}" aria-label="${esc(tt.bdSave)}">✓</button><button type="button" data-e="x" title="${esc(tt.bdClose)}" aria-label="${esc(tt.bdClose)}">✕</button></div>
      <textarea class="smn-wbta" rows="3" maxlength="${MAXT}" spellcheck="false" placeholder="${esc(ROLE === "t" ? tt.bdPhT : tt.bdPhS)}" aria-label="${esc(tt.bd)}"></textarea>
      <div class="smn-wbhint">${esc(tt.bdHint)}</div>`;
    const ta = BD.ta = el.querySelector("textarea"); ta.value = ed.v || "";
    const grow = () => { ta.style.height = "auto"; ta.style.height = Math.min(ta.scrollHeight + 2, innerHeight * .5) + "px" };
    ta.oninput = () => { ed.v = ta.value; grow(); liveSend() };
    ta.onkeydown = e => { e.stopPropagation();
      if (e.key === "Escape") { e.preventDefault(); bdCancel() }
      else if (e.key === "Enter" && !e.shiftKey && !e.isComposing && e.keyCode !== 229) { e.preventDefault(); bdSave() } };
    el.addEventListener("mousedown", e => { if (e.target.closest("button")) e.preventDefault() });          // фокус лишається в тексті
    el.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return;
      if (b.dataset.e === "ok") return bdSave(); if (b.dataset.e === "x") return bdCancel();
      if (b.dataset.c != null) { ed.c = +b.dataset.c; BD.col = ed.c; LS("sd_mn_bdc", ed.c ? String(ed.c) : null); el.style.setProperty("--mk", MARK[ed.c]);
        el.querySelectorAll(".smn-mk").forEach(x => { const on = +x.dataset.c === ed.c; x.classList.toggle("on", on); x.setAttribute("aria-pressed", on) }); ta.focus(); liveSend() } });
    /* перетягнути дошку, на якій пишемо, — за верхню планку */
    const bar = el.querySelector(".smn-wbbar");
    bar.addEventListener("pointerdown", e => { if (e.button || e.target.closest("button")) return; e.preventDefault(); const r = el.getBoundingClientRect();
      BD.edrag = { dx: e.clientX - r.left, dy: e.clientY - r.top, pid: e.pointerId }; el.classList.add("drag"); try { bar.setPointerCapture(e.pointerId) } catch (x) { } });
    bar.addEventListener("pointermove", e => { const D = BD.edrag; if (!D || e.pointerId !== D.pid) return; const o = bdL.getBoundingClientRect();
      el.style.left = (e.clientX - D.dx - o.left) + "px"; el.style.top = (e.clientY - D.dy - o.top) + "px" });
    const up = e => { const D = BD.edrag; if (!D || e.pointerId !== D.pid) return; BD.edrag = null; el.classList.remove("drag");
      edDrop(el, e.clientX - D.dx, e.clientY - D.dy); ta.focus({ preventScroll: true }) };
    bar.addEventListener("pointerup", up); bar.addEventListener("pointercancel", up);
    bdL.appendChild(el); grow();
    setTimeout(() => { if (BD.ta === ta) { ta.focus({ preventScroll: true }); ta.setSelectionRange(ta.value.length, ta.value.length) } }, 30);
  }
  /* куди поклали дошку: вправа під її лівим верхнім кутом (або колишня) + місце від кута вправи */
  function dropAnchor(el, cx, cy, a0) {
    const pe = el.style.pointerEvents; el.style.pointerEvents = "none";
    const ex = exOf(document.elementFromPoint(Math.max(1, cx + 14), Math.max(1, cy + 14))); el.style.pointerEvents = pe;
    const el0 = resolve(a0), tg = ex || el0; if (!tg) return a0;
    const a = (ex && ex !== el0 && anchorOf(ex)) || Object.assign({}, a0), r = tg.getBoundingClientRect();
    a.x = ci(cx - r.left, -600, 1600); a.y = ci(cy - r.top, -400, 6000); return a;
  }
  function bdAway() { if (!BD.ed) return; if (BD.ed.k === "hw") hwMin(); else bdSave() }      // 14.12: перевірку ДЗ не зберігаємо мимохідь — згортаємо
  function bdNew(ex) {
    ex = ex || curEx(); if (!ex) return; bdAway();
    const a = anchorOf(ex); if (!a) return; const er = ex.getBoundingClientRect(), w = BW();
    a.x = ci(er.width - w - 12, 0, 1600); a.y = ci(Math.max(er.top, 70) - er.top + 10, 0, Math.max(0, er.height - 90));   // праворуч угорі видимої частини вправи
    if (hidden) { hidden = false; LS("sd_mn_hide", null) }
    BD.ed = { id: null, nid: nid(), a, c: BD.col, v: "", rp: rpLast("b") }; bdRender(); liveSend(true);
  }
  function bdOpen(it) {
    if (it.ai) return aiOpen(it); if (it.hw) return hwOpen(it);
    if (RING()) return penOpen(it);                                                  // 19.12: у колі — на полотні
    bdAway(); const p = bdXY(it); if (!p) return;
    const a = Object.assign({}, it.a, { x: Math.round(p.x), y: Math.round(p.y) }), c = it.c != null ? it.c : 0;
    BD.ed = { id: it.id, nid: it.id, a, c, v: it.t, t0: it.t, c0: c, a0: JSON.stringify(it.a), rp: it.rp || null, rpD: !!it.rp, rp0: JSON.stringify(it.rp || null) }; bdRender(); liveSend(true);
  }
  function bdSave() {
    if (BD.ed && BD.ed.k === "ai") return aiSave();
    if (BD.ed && BD.ed.k === "hw") return hwSave();
    if (BD.ed && BD.ed.k === "pen") return penSave();
    const ed = BD.ed; if (!ed) return; BD.ed = null; const v = String(ed.v || "").replace(/\s+$/, "").replace(/^\n+/, "");
    if (ed.id) {
      if (!v.trim()) delNote(ed.id);
      else if (v !== ed.t0 || ed.c !== ed.c0 || JSON.stringify(ed.a) !== ed.a0 || rpCh(ed)) touch(ed.id, x => { x.t = clip(v, MAXT); x.c = ed.c; x.a = ed.a; Object.assign(x, bdPx(ed.a)); rpSet(x, ed) });
      else bdRender();
    } else if (v.trim()) addNote(ed.a, v, Object.assign({ id: ed.nid, w: 1, c: ed.c }, bdPx(ed.a), ed.rpD && ed.rp ? { rp: ed.rp } : {}));
    else bdRender();
    liveEnd(ed);
  }
  const rpCh = ed => !!ed.rpD && JSON.stringify(ed.rp || null) !== (ed.rp0 || "null");
  const rpSet = (x, ed) => { if (ed.rpD && ed.rp) x.rp = ed.rp };
  function bdCancel() { const ed = BD.ed; if (!ed) return; BD.ed = null; bdRender(); liveEnd(ed) }
  /* живий текст: співрозмовник бачить, що пишемо (не зберігається) */
  function liveMsg(ed, end) {
    const m = { op: "live", p: PAGE, lv: end ? { id: ed.nid, end: 1 } : ed.k === "ai" ? { id: ed.nid, by: ROLE, k: "ai", a: ed.a, t: aiNorm(ed.q), st: ed.st || "", ai: ed.res && ed.resQ === aiNorm(ed.q) ? ed.res : null }
      : ed.k === "hw" ? { id: ed.nid, by: ROLE, k: "hw", a: ed.a, t: "", hw: { s: ed.s || "", m: ed.m || [] }, rp: ed.rpD ? ed.rp : null }
      : ed.k === "pen" ? { id: ed.nid, by: ROLE, k: "pen", a: ed.a, c: ed.c || 0, t: clip(ed.v || "", MAXT), x: ed.x ? 1 : 0, st: ed.x ? ed.st || "" : "", ai: ed.x && ed.res && ed.resQ === aiNorm(ed.v) ? ed.res : null }
      : { id: ed.nid, by: ROLE, a: ed.a, c: ed.c, t: clip(ed.v || "", MAXT), rp: ed.rpD ? ed.rp : null } };
    if (ROLE === "s") { m.dev = DEV; m.who = NICK() } return m;
  }
  function liveSend(now) {
    if (!BD.ed || !NET.links.size) return; if (now) { clearTimeout(BD.lT); BD.lT = 0; return send(liveMsg(BD.ed)) }
    if (BD.lT) return; BD.lT = setTimeout(() => { BD.lT = 0; if (BD.ed) send(liveMsg(BD.ed)) }, 80);
  }
  function liveEnd(ed) { clearTimeout(BD.lT); BD.lT = 0; send(liveMsg(ed, true)) }
  setInterval(() => { if (BD.ed && NET.links.size) send(liveMsg(BD.ed)) }, 5000);
  function liveRecv(m) {
    const v = m.lv; if (!v || typeof v !== "object" || !/^[\w-]{4,40}$/.test(v.id || "")) return;
    if (v.end) { if (BD.gh.delete(v.id) && m.p === PAGE) bdRender(); return }
    const it = clean({ id: v.id, by: v.by, dev: m.dev, who: m.who, a: v.a, t: v.t, c: v.c, at: Date.now(), w: 1, rp: v.rp });
    if (!it || it.a.x == null) return; it.p = m.p; it.seen = Date.now();
    if (v.k === "hw") { if (it.by !== "t") return; it.k = "hw"; it.hw = hwClean(v.hw) || { s: "", m: [] };                      // 14.12: ✍ перевірка ДЗ — лише викладач
      const had2 = BD.gh.has(v.id); BD.gh.set(v.id, it); if (m.p !== PAGE) return;
      const b2 = had2 && [...bWrap.querySelectorAll(".smn-wb.ghost")].find(x => x.dataset.id === v.id);
      if (!b2) return bdRender(); b2.querySelector(".smn-hwbody").innerHTML = hwBody(it.hw, true); b2.querySelector(".smn-hwn").textContent = hwCount(it.hw); return bdPos() }
    if (v.k === "pen") { it.k = "pen"; it.x = v.x ? 1 : 0; it.ai = v.x && v.ai ? aiClean(v.ai) : null; it.st = v.st === "wait" ? "wait" : "";      // 19.12: полотно
      const had3 = BD.gh.has(v.id); BD.gh.set(v.id, it); if (m.p !== PAGE) return;
      const b3 = had3 && [...bWrap.querySelectorAll(".smn-wb.ghost")].find(x => x.dataset.id === v.id);
      if (!b3 || !b3.classList.contains("smn-pg") !== !RING()) return bdRender();
      const t3 = b3.querySelector(".smn-pgt,.smn-wbt"); if (t3) { t3.textContent = it.t; t3.insertAdjacentHTML("beforeend", `<i class="smn-caret" aria-hidden="true"></i>`) }
      const x3 = b3.querySelector(".smn-pex"); if (x3) x3.innerHTML = it.x ? penExHtml(it.ai, it.st, true, true) : "";
      else if (it.ai) { let a3 = b3.querySelector(".smn-air"); if (!a3) { a3 = document.createElement("div"); a3.className = "smn-air"; b3.appendChild(a3) } a3.innerHTML = aiResHtml(it.ai, "", "") }
      return bdPos() }
    if (v.k === "ai") { if (it.by !== "t") return; it.k = "ai"; it.ai = aiClean(v.ai); it.st = ["wait", "err"].includes(v.st) ? v.st : "";       // AI — лише викладач
      BD.gh.set(v.id, it); if (m.p === PAGE) bdRender(); return }
    const had = BD.gh.has(v.id); BD.gh.set(v.id, it); if (m.p !== PAGE) return;
    const b = had && [...bWrap.querySelectorAll(".smn-wb.ghost")].find(x => x.dataset.id === v.id);
    if (!b) return bdRender();                                                     // уже на дошці — лише текст, колір і місце (без перемальовування)
    const tx = b.querySelector(".smn-wbt"); tx.textContent = it.t; tx.insertAdjacentHTML("beforeend", `<i class="smn-caret" aria-hidden="true"></i>`);
    b.style.setProperty("--mk", mkOf(it)); bdPos();
  }
  setInterval(() => { let ch = false; BD.gh.forEach((g, k) => { if (Date.now() - g.seen > 15000) { BD.gh.delete(k); ch = true } }); if (ch) bdRender() }, 3000);
  bTab.onclick = () => bdNew();
  /* збережені дошечки: ✕ — стерти; свою — потягнути (перенести) або клацнути (змінити) */
  bWrap.addEventListener("pointerdown", e => {
    if (e.button) return; const b = e.target.closest(".smn-wb"); if (!b || b.classList.contains("ghost")) return;
    const del = e.target.closest('[data-b="del"]'); if (del) { e.preventDefault(); delNote(b.dataset.id); return }
    const it = bview().find(x => x.id === b.dataset.id); if (!it || !mine(it)) return; e.preventDefault();
    const r = b.getBoundingClientRect(); BD.drag = { it, el: b, dx: e.clientX - r.left, dy: e.clientY - r.top, x0: e.clientX, y0: e.clientY, moved: false, pid: e.pointerId };
    try { b.setPointerCapture(e.pointerId) } catch (x) { }
  });
  bWrap.addEventListener("pointermove", e => {
    const D = BD.drag; if (!D || e.pointerId !== D.pid) return;                                   // 14.12: и в круге — куда положили, там и лежит
    if (!D.moved && Math.hypot(e.clientX - D.x0, e.clientY - D.y0) < 5) return; D.moved = true; D.el.classList.add("drag");
    const o = bdL.getBoundingClientRect(); D.el.style.left = (e.clientX - D.dx - o.left) + "px"; D.el.style.top = (e.clientY - D.dy - o.top) + "px";
  });
  const bdUp = e => {
    const D = BD.drag; if (!D || e.pointerId !== D.pid) return; BD.drag = null;
    if (!D.moved) return e.type === "pointerup" ? bdOpen(D.it) : undefined;
    const rg = RING(); if (rg) { const rp = rpOf(e.clientX - D.dx, e.clientY - D.dy, rg); D.el.classList.remove("drag"); return touch(D.it.id, x => { x.rp = rp }) }
    const a = dropAnchor(D.el, e.clientX - D.dx, e.clientY - D.dy, D.it.a); D.el.classList.remove("drag");
    touch(D.it.id, x => { x.a = a; Object.assign(x, bdPx(a)) });
  };
  bWrap.addEventListener("pointerup", bdUp); bWrap.addEventListener("pointercancel", bdUp);
  let bsT = 0;
  addEventListener("scroll", () => { cancelAnimationFrame(bsT); bsT = requestAnimationFrame(bdPos) }, { passive: true });

  /* ---------- ✨ AI-дошка: переклад слова чи виразу через Gemini (05.12) ----------
     Язичок «AI» — під язичком «Дошка», лише у викладача (учень AI не користується, але бачить усе: що викладач питає, відповідь і збережені AI-нотатки).
     Gemini — ключ API Google-акаунта викладача (aistudio.google.com/apikey), лежить лише на його комп'ютері: localStorage sd_ai_key; учню не передається.
     Запит — після паузи в наборі (0,8 с) або Enter: слово / вираз мовою уроку (або мовою учня) → словникова форма, переклад мовою учня, 2 приклади вжитку з перекладом.
     Enter, коли відповідь уже є, — AI-нотатка лишається на сторінці (запис w:2, ai {q, w, tr, ex:[{s,t}×2]}; t — те саме простим текстом: файл і старий mn.js).
     Її можна перетягти куди завгодно (як дошечку); клацнути — змінити; ✕ — стерти. Готові відповіді — localStorage sd_ai_cache (до 300). */
  /* 05.12: спершу швидкі «lite»-моделі (переклад і 2 приклади їм під силу, відповідь у кілька разів швидша), потім звичайні Flash; робоча — sd_ai_m2 */
  /* 19.12: список по ai.google.dev/gemini-api/docs/models — lite 3.5 и 3.1 стабильные, 2.5 выведены; несуществующая модель (404) просто пропускается */
  const AIM = ["gemini-flash-lite-latest", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-flash-latest", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash", "gemini-2.5-flash-lite"];
  const AIC = jp(LS("sd_ai_cache"), {});
  /* 18.12: метка на язычке ✨ AI (только у преподавателя) — работает ли ИИ-проверка заметок и доски на этом компьютере:
     серая «!» — ключа Gemini нет (проверки нет), красная — ключ не принят / лимит / нет связи, зелёная — проверка работает (последний ответ ИИ пришёл) */
  const AIST = { st: "", why: "" };
  function aiDot(st, why) {
    if (st !== undefined) { AIST.st = st; AIST.why = why || "" }
    const key = !!LS("sd_ai_key"), s_ = !key ? "nokey" : AIST.st, ru_ = L() === "ru", tt = t();
    const msg = s_ === "nokey" ? (ru_ ? "Ключ Gemini не введён — ✨ проверка заметок и доски выключена. Нажмите и введите ключ (⚙)." : "Ключ Gemini не введено — ✨ перевірка нотаток і дошки вимкнена. Натисніть і введіть ключ (⚙).")
      : s_ === "err" ? (ru_ ? "✨ Проверка заметок не работает: " : "✨ Перевірка нотаток не працює: ") + AIST.why
      : s_ === "ok" ? (ru_ ? "✨ ИИ проверяет заметки и доску" : "✨ ШІ перевіряє нотатки й дошку") : (ru_ ? "✨ Ключ Gemini есть — проверка заметок включена" : "✨ Ключ Gemini є — перевірка нотаток увімкнена");
    aTab.dataset.st = s_ || "on"; aTab.title = tt.aiOpen + " · " + msg;
    document.querySelectorAll('.smn-po[data-o="ex"]').forEach(b => { b.dataset.st = s_ || "on"; b.title = PT().ex + " · " + msg });
  }
  const aTab = document.createElement("button"); aTab.type = "button"; aTab.className = "smn-bdt smn-ait"; aTab.innerHTML = `${bdi("ai")}<span class="smn-aiz" aria-hidden="true">✨</span><span class="smn-bdtl">AI</span>`;
  bdL.insertBefore(aTab, bWrap);
  const L1 = () => { const m = META && META.lang, h = (document.documentElement.lang || "").slice(0, 2); return m === "uk" || m === "ru" ? m : h === "uk" || h === "ru" ? h : L() };
  const LNG = { de: "German", en: "English", uk: "Ukrainian", ru: "Russian" };
  const aiNorm = s => String(s || "").replace(/\s+/g, " ").trim().slice(0, 120);
  const aiKeyOf = q => TL + "|" + L1() + "|" + q.toLowerCase();
  function aiClean(o) {                                    // відповідь Gemini / чужі дані — лише відомі поля
    if (!o || typeof o !== "object") return null; const s = (v, n) => clip(typeof v === "string" ? v : "", n).trim();
    const ex = (Array.isArray(o.ex) ? o.ex : []).slice(0, 2).map(e => ({ s: s(e && e.s, 240), t: s(e && e.t, 240) })).filter(e => e.s);
    const r = { q: s(o.q, 120), w: s(o.w, 120), tr: s(o.tr, 200), ex }; { const pl = s(o.pl, 80); if (pl && pl !== "-") r.pl = pl } return r.w || r.tr ? r : null;
  }
  const aiText = r => [`${r.w}${r.tr ? " — " + r.tr : ""}`, ...r.ex.map((e, i) => `${i + 1}) ${e.s}${e.t ? " — " + e.t : ""}`)].join("\n");
  function aiPrompt(q) {
    const tl = LNG[TL], l1 = LNG[L1()] || "Ukrainian", ctx = BD.ed && resolve(BD.ed.a) ? txt(resolve(BD.ed.a)).slice(0, 400) : "";
    return `You help a ${tl} teacher whose students are native ${l1} speakers. Translate the word or expression below.
The input is in ${tl} or in ${l1}. Return ONLY JSON: {"w": "...", "tr": "...", "ex": [{"s": "...", "t": "..."}, {"s": "...", "t": "..."}]}
- "w": the ${tl} word or expression in dictionary form${TL === "de" ? " (nouns with article and plural, e.g. \"der Termin, -e\"; verbs in the infinitive; reflexive verbs with \"sich\")" : " (verbs as \"to ...\", phrasal verbs complete)"}. If the input is in ${l1}, give its ${tl} equivalent.
- "tr": the ${l1} translation: 1–3 most common meanings, comma separated, short. Write only in ${l1}${l1 === "Ukrainian" ? " (never Russian)" : ""}.
- "ex": exactly 2 short, natural ${tl} example sentences (A2–B1) that use "w", the most typical uses first; "t" is the ${l1} translation of each sentence.
${ctx ? `Lesson exercise (only to choose the right meaning): """${ctx}"""\n` : ""}Input: """${q}"""`;
  }
  const gemini = q => gemJSON(aiPrompt(q), aiClean);
  /* 19.12: JSON из ответа Gemini — целиком; иначе первый уравновешенный {…} или […] (модель иногда дописывает второй объект или текст).
     Массив вместо объекта → {l: массив}; объект без «l», но с одним списком → этот список как «l» (ИИ-проверка ждёт {"l": [...]}) */
  function aiJSON(s, loose) {
    let o = null; s = String(s || "").trim();
    if (!loose) { try { o = JSON.parse(s) } catch (e) { } }
    else { const i = s.search(/[\[{]/); if (i < 0) return null; let d = 0, q = false, b = false;
      for (let k = i; k < s.length; k++) { const ch = s[k];
        if (q) { if (b) b = false; else if (ch === "\\") b = true; else if (ch === '"') q = false; continue }
        if (ch === '"') q = true; else if (ch === "{" || ch === "[") d++; else if (ch === "}" || ch === "]") { if (!--d) { try { o = JSON.parse(s.slice(i, k + 1)) } catch (e) { } break } } } }
    if (Array.isArray(o)) return { l: o };
    if (o && typeof o === "object" && !Array.isArray(o.l) && !o.w && !o.tr) { const a = Object.values(o).filter(Array.isArray); if (a.length === 1) o = { ...o, l: a[0] } }
    return o;
  }
  async function gemJSON(P, cleanF) {
    const key = LS("sd_ai_key"); if (!key) { const e = new Error("nokey"); e.code = "nokey"; throw e }
    const ms = [...new Set([LS("sd_ai_m2"), ...AIM].filter(Boolean))]; let last = null;
    const ask = async (m, think) => {                        // think — просимо модель думати якнайменше (швидше); не приймає — без цього
      const ac = new AbortController(), tm = setTimeout(() => ac.abort(), 60000), gc = { responseMimeType: "application/json" };
      if (think) gc.thinkingConfig = /gemini-2\./.test(m) ? { thinkingBudget: 0 } : { thinkingLevel: /lite/.test(m) ? "minimal" : "low" };
      try { const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${m}:generateContent`, { method: "POST", signal: ac.signal,
          headers: { "Content-Type": "application/json", "x-goog-api-key": key },
          body: JSON.stringify({ contents: [{ role: "user", parts: [{ text: P }] }], generationConfig: gc }) });
        return { r, j: await r.json().catch(() => null) } }
      catch (e) { const x = new Error((e && e.name) + ": " + (e && e.message)); x.code = e && e.name === "AbortError" ? "slow" : "net"; throw x }
      finally { clearTimeout(tm) }
    };
    for (const m of ms) {
      const nt = LS("sd_ai_nt") === m;                                                 // ця модель не приймає thinkingConfig — одразу без нього
      let { r, j } = await ask(m, !nt);
      const msg0 = (j && j.error && j.error.message) || "";
      if (!nt && r.status === 400 && /think/i.test(msg0)) { ({ r, j } = await ask(m, false)); if (r.ok) LS("sd_ai_nt", m) }
      if (r.status === 404) { last = 404; continue }                                   // такої моделі вже немає — наступна
      if (!r.ok) { const msg = (j && j.error && j.error.message) || ""; const e = new Error(r.status + " " + msg);
        e.code = r.status === 429 ? "limit" : (r.status === 400 && /api.?key/i.test(msg)) || r.status === 401 || r.status === 403 ? "key" : "err"; throw e }
      const c0 = j && j.candidates && j.candidates[0], fin = (c0 && c0.finishReason) || (j && j.promptFeedback && j.promptFeedback.blockReason) || "";
      const s = ((c0 && c0.content && c0.content.parts) || []).filter(p => !p.thought).map(p => p.text || "").join("").replace(/^\s*```(?:json)?|```\s*$/g, "");
      const res = cleanF(aiJSON(s)) || cleanF(aiJSON(s, 1));
      if (res) { if (LS("sd_ai_m2") !== m) LS("sd_ai_m2", m); return res }
      /* 19.12: ответ пришёл (ключ рабочий), но разобрать нельзя — пробуем следующую модель, а в подсказку метки — причину */
      try { console.warn("✨ Gemini", m, fin, s.slice(0, 600)) } catch (x) { }
      last = "parse: " + m + (fin && fin !== "STOP" ? " " + fin : "") + (s ? " · " + s.replace(/\s+/g, " ").slice(0, 60) : " · пусто");
      if (LS("sd_ai_m2") === m) LS("sd_ai_m2", null);
    }
    const e = new Error(typeof last === "string" ? last : "model " + last); e.code = typeof last === "string" ? "parse" : "err"; throw e;
  }
  /* ---------- ✨ 18.12: ИИ проверяет заметки и доску (просьба преподавателя: «автоматический перевод лагает или не находит перевода») ----------
     На компьютере преподавателя с ключом Gemini (тот же, что у ✨ AI-нотаток): каждая строка заметки или доски на языке урока — слово, выражение
     или «слово — перевод» — уходит лёгкой модели (lite). Она исправляет ошибку в самом слове (опечатка, большая буква, артикль, sich, предлог),
     даёт перевод на украинский и русский и коротко пишет, что исправлено. Перевод ИИ показывается вместо автоматического у обоих (поле v синхронизируется),
     исправленное слово заменяет написанное в заметке преподавателя (↩ — вернуть как было), заметки ученика не переписываются — только перевод.
     Слова с переводом ИИ идут в «⚡ Слова-спринт» (sprint.html) без автоматического словаря. */
  const VET = { q: new Set(), busy: false, t: 0, off: 0 };
  const vetOn = () => ROLE === "t" && !!LS("sd_ai_key") && Date.now() > VET.off;
  const vh = s_ => fnv(String(s_ || "").trim());
  const CYRX = /[А-Яа-яЁёІіЇїЄєҐґ]/, LATX = /[A-Za-zÄÖÜäöüß]{2}/;
  function vetLines(text) {
    return String(text || "").split("\n").map(x => x.trim().replace(/^[-–—•*·\d.)\s]+(?=[A-Za-zÄÖÜäöüß])/, "")).filter(Boolean).map(x => {
      const m = x.match(/^([^А-Яа-яЁёІіЇїЄєҐґ]*?[A-Za-zÄÖÜäöüß][^А-Яа-яЁёІіЇїЄєҐґ]*?)\s+[—–=:-]\s+([А-Яа-яЁёІіЇїЄєҐґ'’(].*)$/);
      if (m) return { f: m[1].trim(), tr: m[2].trim() };
      return LATX.test(x) && !CYRX.test(x) && x.length <= 160 ? { f: x, tr: "" } : null }).filter(Boolean).slice(0, 8);
  }
  function vetQueue(items) {
    if (!vetOn()) return;
    (items || []).forEach(it => { if (!it || it.x || it.w === 2 || it.w === 3 || !it.t) return; if (it.v && it.v.h === vh(it.t)) return; if (!vetLines(it.t).length) return; VET.q.add(it.id) });
    if (VET.q.size) { clearTimeout(VET.t); VET.t = setTimeout(vetRun, 1500) }
  }
  const vetClean = o => o && Array.isArray(o.l) ? o : null;
  function vetPrompt(ls) {
    const tl = LNG[TL] || "German", l1 = LNG[L1()] || "Ukrainian";
    return `You check vocabulary notes that a ${tl} teacher wrote on the lesson board for adult students whose native language is ${l1}.
Each numbered line is a ${tl} word or expression, sometimes with the teacher's translation after "→".
Return ONLY JSON: {"l": [{"i": 1, "w": "...", "uk": "...", "ru": "...", "fix": "...", "trbad": false, "k": []}, ...]} — one object per line, same numbers.
- "w": the same ${tl} word or expression, corrected ONLY if it contains a mistake: spelling, umlaut, capital letters${TL === "de" ? ", wrong or missing article or gender of a noun (a single noun always with der/die/das), missing \"sich\", wrong preposition or case after it" : ", wrong verb form or spelling (British or American spelling is fine)"}. Keep the teacher's wording, word order and form when it is correct. Never translate it, never add comments or brackets to it.
- "uk": a short natural Ukrainian translation as in a good dictionary (1–3 meanings, comma separated). Only Ukrainian, never Russian words.
- "ru": the same translation in Russian.
- "fix": "" if the line was correct; otherwise 2–6 words in ${l1} saying what was corrected (e.g. "артикль: die", "опечатка", "з великої літери").
- "trbad": true only if the teacher's own translation is wrong for this word or expression.
- "k": [] for a word or a short expression. Only for a line of 7 or more words (a sentence): 1–5 expressions from it worth learning, in dictionary form, each {"w": "...", "uk": "...", "ru": "..."}.
Lines:
${ls.map((x, i) => `${i + 1}. ${x.f}${x.tr ? " → " + x.tr : ""}`).join("\n")}`;
  }
  const vlev = (a, b) => { a = a.toLowerCase(); b = b.toLowerCase(); const d = Array.from({ length: a.length + 1 }, (_, i) => [i]); for (let j = 1; j <= b.length; j++) d[0][j] = j;
    for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); return d[a.length][b.length] };
  const vArt = s_ => s_.replace(/^(der|die|das|sich|to|the|a|an)\s+/i, "").replace(/\s+sich$/i, "");
  const vSmall = (a, b) => { const x = vArt(a), y = vArt(b); return vlev(x, y) <= Math.max(2, Math.round(Math.max(x.length, y.length) * .34)) };   // правка, а не другое слово
  async function vetRun() {
    if (VET.busy) return; VET.busy = true;
    try {
      for (const id of [...VET.q]) {
        VET.q.delete(id); if (!vetOn()) break;
        const it = itemsOf(allKeys(PAGE), true).find(x => x.id === id); if (!it || it.x) continue;
        const ls = vetLines(it.t); if (!ls.length) continue; const h0 = vh(it.t);
        let o = null; try { o = await gemJSON(vetPrompt(ls), vetClean); aiDot("ok") }
        catch (e) { if (e.code === "key" || e.code === "nokey" || e.code === "limit") VET.off = Date.now() + 10 * 60e3; aiDot(e.code === "nokey" ? "" : "err", aiWhy(e)); continue }
        const l = ls.map((x, i) => { const r = o.l.find(y => +y.i === i + 1) || o.l[i] || {}, w = String(r.w || x.f).replace(/\s+/g, " ").trim().slice(0, 160);
          return { s: x.f, w, uk: String(r.uk || "").trim().slice(0, 200), ru: String(r.ru || "").trim().slice(0, 200), n: String(r.fix || "").trim().slice(0, 160), tr: x.tr, bad: !!r.trbad,
            k: (Array.isArray(r.k) ? r.k : []).filter(y => y && typeof y.w === "string" && y.w.trim()).slice(0, 5).map(y => ({ w: y.w.trim().slice(0, 80), uk: String(y.uk || "").trim().slice(0, 120), ru: String(y.ru || "").trim().slice(0, 120) })) } });
        touch(id, x => {
          if (vh(x.t) !== h0) return; const keep = !!(x.v && x.v.keep);                                    // пока ИИ думал, заметку изменили — проверим заново
          let t2 = x.t;
          if (x.by === "t" && !keep) l.forEach(e => {
            if (e.w && e.w !== e.s && vSmall(e.w, e.s)) t2 = t2.replace(e.s, e.w);
            if (e.tr && e.bad) { const nt = L1() === "ru" ? e.ru : e.uk; if (nt) t2 = t2.replace(e.tr, nt) } });
          if (t2 !== x.t) { if (!x.v0) x.v0 = x.t; x.t = clip(t2, MAXT) }
          x.v = { h: vh(x.t), at: Date.now(), l: l.map(e => ({ s: e.s, w: vSmall(e.w, e.s) ? e.w : e.s, uk: e.uk, ru: e.ru, n: e.n, ...(e.k.length ? { k: e.k } : {}) })) }; if (keep) x.v.keep = 1;
          aiLearn(x);
        });
      }
    } finally { VET.busy = false; if (VET.q.size) { clearTimeout(VET.t); VET.t = setTimeout(vetRun, 800) } }
  }
  const aiWhy = e => { const tt = t(), m = { key: tt.aiBad, limit: tt.aiLimit, net: tt.aiNet, slow: tt.aiSlow, parse: tt.aiParse }[e && e.code] || tt.aiErr;
    const d = e && e.message && !["parse", "nokey"].includes(e.message) ? String(e.message).slice(0, 160) : ""; return d ? m + " (" + d + ")" : m };
  function aiResHtml(r, st, err) {
    const tt = t();
    if (st === "wait") return `<div class="smn-aiwait">${esc(tt.aiWait)}</div>`;
    if (st === "err") return `<div class="smn-aierr">${esc(err || tt.aiErr)}</div>`;
    if (!r) return "";
    return `<div class="smn-aiw" lang="${TL}">${esc(r.w)}</div>${r.tr ? `<div class="smn-aitr">→ ${esc(r.tr)}</div>` : ""}${r.pl ? `<div class="smn-aitr">${esc(PT().pl)} <span lang="${TL}">${esc(r.pl)}</span></div>` : ""}
      ${r.ex.length ? `<ol class="smn-aiex">${r.ex.map(e => `<li><span lang="${TL}">${esc(e.s)}</span>${e.t ? `<i>${esc(e.t)}</i>` : ""}</li>`).join("")}</ol>` : ""}`;
  }
  /* збережена AI-нотатка і те, що викладач зараз питає (у учня — «привид») */
  function aiHtml(it, ghost) {
    const tt = t(), m = !ghost && mine(it), del = !ghost && canDelB(it), r = it.ai;
    return `<div class="smn-wb smn-ai${ghost ? " ghost" : ""}${m ? " mine" : ""}" data-id="${esc(it.id)}" style="--tilt:${ghost ? 0 : (tilt(it.id) * .4).toFixed(2)}deg"${m ? ` title="${esc(tt.bdEdit)}"` : ""}>
      <div class="smn-wbh"><b class="smn-aib">✨ AI</b>${ghost ? `<span class="smn-aiwho">${esc(tt.aiAsks(whoOf(it)))}</span>` : `<small>${hhmm(it.at)}</small>`}<span class="smn-sp"></span>${del ? `<button type="button" data-b="del" title="${esc(tt.bdDel)}" aria-label="${esc(tt.bdDel)}">✕</button>` : ""}</div>
      ${ghost ? `<div class="smn-aiq0" lang="${TL}">${esc(it.t || "")}<i class="smn-caret" aria-hidden="true"></i></div>` : ""}
      <div class="smn-air">${aiResHtml(r, ghost ? it.st : "", ghost && it.st === "err" ? tt.aiErr : "")}</div></div>`;
  }
  function aiNew(ex) {
    if (ROLE !== "t") return; ex = ex || curEx(); if (!ex) return; bdAway();
    const a = anchorOf(ex); if (!a) return; const er = ex.getBoundingClientRect(), w = BW();
    a.x = ci(er.width - w - 12, 0, 1600); a.y = ci(Math.max(er.top, 70) - er.top + 10, 0, Math.max(0, er.height - 90));
    if (hidden) { hidden = false; LS("sd_mn_hide", null) }
    BD.ed = { k: "ai", id: null, nid: nid(), a, q: "", res: null, resQ: "", st: "", n: 0, rp: rpLast("ai") }; bdRender(); liveSend(true);
  }
  function aiOpen(it) {
    if (ROLE !== "t") return; bdAway(); const p = bdXY(it); if (!p) return;
    const a = Object.assign({}, it.a, { x: Math.round(p.x), y: Math.round(p.y) }), q = it.ai.q || it.ai.w;
    BD.ed = { k: "ai", id: it.id, nid: it.id, a, q, res: it.ai, resQ: aiNorm(q), st: "ok", n: 0, a0: JSON.stringify(it.a), rp: it.rp || null, rpD: !!it.rp, rp0: JSON.stringify(it.rp || null) }; bdRender(); liveSend(true);
  }
  function aiAsk(ed, thenSave) {
    const q = aiNorm(ed.q); if (q.length < 2) return;
    if (ed.resQ === q && ed.res) { if (thenSave) bdSave(); return }
    if (ed.st === "wait" && ed.pq === q) { if (thenSave) ed.ts = true; return }        // уже питаємо — збережемо, щойно прийде відповідь
    const k = aiKeyOf(q), n = ++ed.n; ed.pq = q; ed.ts = !!thenSave;
    const done = (res, st, err) => { if (BD.ed !== ed || ed.n !== n) return; ed.pq = ""; ed.st = st; ed.err = err || ""; if (res) { ed.res = res; ed.resQ = q } aiShow(ed); liveSend(true);
      if (res && ed.ts && aiNorm(ed.q) === q) bdSave() };
    if (AIC[k]) return done(Object.assign({}, AIC[k], { q }), "ok");
    ed.st = "wait"; ed.res = null; aiShow(ed); liveSend(true);
    gemini(q).then(res => { res.q = q; AIC[k] = res; const ks = Object.keys(AIC); ks.slice(0, Math.max(0, ks.length - 300)).forEach(x => delete AIC[x]); LS("sd_ai_cache", JSON.stringify(AIC)); done(res, "ok") })
      .catch(e => { const tt = t(); if (e.code === "nokey") { if (BD.ed === ed) aiKeyShow(true); return }
        done(null, "err", aiWhy(e)) });
  }
  function aiShow(ed) { const el = BD.el; if (!el || el._ed !== ed) return; const b = el.querySelector(".smn-air"); if (b) b.innerHTML = aiResHtml(ed.res, ed.st, ed.err); bdPos() }
  function aiKeyShow(on) {
    const el = BD.el; if (!el) return; const k = el.querySelector(".smn-aik"), q = el.querySelector(".smn-aiq");
    k.hidden = !on; q.hidden = on; el.querySelector(".smn-air").hidden = on; el.querySelector(".smn-wbhint").hidden = on;
    el.querySelector('[data-e="kdel"]').hidden = !LS("sd_ai_key");
    setTimeout(() => { const f = on ? k.querySelector("input") : q.querySelector("input"); if (f) f.focus({ preventScroll: true }) }, 30);
  }
  function aiEd(ed) {
    const tt = t(), el = BD.el = document.createElement("div"); el._ed = ed; el.className = "smn-wb smn-wbe smn-ai"; el.setAttribute("role", "group"); el.setAttribute("aria-label", tt.aiOpen);
    el.innerHTML = `<div class="smn-wbh smn-wbbar" title="${esc(tt.drag)}"><b class="smn-aib">✨ AI · Gemini</b><span class="smn-sp"></span>
      <button type="button" data-e="key" title="${esc(tt.aiKey)}" aria-label="${esc(tt.aiKey)}">⚙</button><button type="button" class="smn-wbok" data-e="ok" title="${esc(tt.aiSave)}" aria-label="${esc(tt.aiSave)}">✓</button><button type="button" data-e="x" title="${esc(tt.bdClose)}" aria-label="${esc(tt.bdClose)}">✕</button></div>
      <div class="smn-aiq"><input type="text" class="smn-aii" maxlength="120" spellcheck="false" autocomplete="off" placeholder="${esc(tt.aiPh)}" aria-label="${esc(tt.aiPh)}"></div>
      <div class="smn-air" aria-live="polite"></div><div class="smn-wbhint">${esc(tt.aiHint)}</div>
      <div class="smn-aik" hidden><b>${esc(tt.aiConnect)}</b><ol><li>${esc(tt.aiStep1)} <a href="https://aistudio.google.com/apikey" target="_blank" rel="noopener">aistudio.google.com/apikey</a></li><li>${esc(tt.aiStep2)}</li><li>${esc(tt.aiStep3)}</li></ol>
        <input type="password" class="smn-aikey" placeholder="AIza… / AQ.…" autocomplete="off" spellcheck="false" aria-label="${esc(tt.aiKey)}">
        <div class="smn-row"><button type="button" class="smn-b" data-e="kdel">${esc(tt.aiKeyDel)}</button><button type="button" class="smn-b pri" data-e="ksave">${esc(tt.aiKeySave)}</button></div>
        <div class="smn-aimsg" role="status"></div><small>${esc(tt.aiKeyNote)}</small></div>`;
    const inp = el.querySelector(".smn-aii"), kin = el.querySelector(".smn-aikey"), msg = el.querySelector(".smn-aimsg"); inp.value = ed.q || "";
    let pt = 0;
    inp.oninput = () => { ed.q = inp.value; liveSend(); clearTimeout(pt); const q = aiNorm(ed.q);
      if (q !== ed.resQ && ed.st !== "wait") { ed.st = ""; aiShow(ed) } if (q.length >= 2) pt = setTimeout(() => { if (BD.ed === ed) aiAsk(ed) }, 550) };
    inp.onkeydown = e => { e.stopPropagation(); if (e.key === "Escape") { e.preventDefault(); bdCancel() } else if (e.key === "Enter" && !e.isComposing && e.keyCode !== 229) { e.preventDefault(); clearTimeout(pt); aiAsk(ed, true) } };
    kin.onkeydown = e => { e.stopPropagation(); if (e.key === "Enter") { e.preventDefault(); el.querySelector('[data-e="ksave"]').click() } else if (e.key === "Escape") { e.preventDefault(); if (LS("sd_ai_key")) aiKeyShow(false); else bdCancel() } };
    el.addEventListener("mousedown", e => { if (e.target.closest(".smn-wbbar button")) e.preventDefault() });
    el.addEventListener("click", async e => { const b = e.target.closest("button"); if (!b) return; const k = b.dataset.e;
      if (k === "ok") { clearTimeout(pt); return aiAsk(ed, true) } if (k === "x") return bdCancel();
      if (k === "key") return aiKeyShow(el.querySelector(".smn-aik").hidden);
      if (k === "kdel") { LS("sd_ai_key", null); LS("sd_ai_m2", null); kin.value = ""; msg.textContent = ""; aiDot(""); return aiKeyShow(true) }
      if (k === "ksave") { const v = kin.value.trim(); if (!/^[\w.~+/=-]{20,300}$/.test(v)) { msg.textContent = t().aiBad; return }
        const old = LS("sd_ai_key"); LS("sd_ai_key", v); b.disabled = true; msg.textContent = t().aiCheck;
        try { await gemini("Haus"); kin.value = ""; msg.textContent = ""; aiKeyShow(false); VET.off = 0; aiDot("ok"); render(); if (aiNorm(ed.q).length >= 2) aiAsk(ed) }
        catch (x) { if (x.code === "key") { if (old) LS("sd_ai_key", old); else LS("sd_ai_key", null) }
          msg.textContent = aiWhy(x) }
        b.disabled = false } });
    const bar = el.querySelector(".smn-wbbar");                                       // перетягнути за верхню планку
    bar.addEventListener("pointerdown", e => { if (e.button || e.target.closest("button")) return; e.preventDefault(); const r = el.getBoundingClientRect();
      BD.edrag = { dx: e.clientX - r.left, dy: e.clientY - r.top, pid: e.pointerId }; el.classList.add("drag"); try { bar.setPointerCapture(e.pointerId) } catch (x) { } });
    bar.addEventListener("pointermove", e => { const D = BD.edrag; if (!D || e.pointerId !== D.pid) return; const o = bdL.getBoundingClientRect();
      el.style.left = (e.clientX - D.dx - o.left) + "px"; el.style.top = (e.clientY - D.dy - o.top) + "px" });
    const up = e => { const D = BD.edrag; if (!D || e.pointerId !== D.pid) return; BD.edrag = null; el.classList.remove("drag");
      edDrop(el, e.clientX - D.dx, e.clientY - D.dy); inp.focus({ preventScroll: true }) };
    bar.addEventListener("pointerup", up); bar.addEventListener("pointercancel", up);
    bdL.appendChild(el); aiShow(ed);
    if (!LS("sd_ai_key")) aiKeyShow(true);
    else setTimeout(() => { if (BD.el === el) { inp.focus({ preventScroll: true }); inp.setSelectionRange(inp.value.length, inp.value.length) } }, 30);
  }
  function aiSave() {
    const ed = BD.ed; if (!ed) return; const q = aiNorm(ed.q);
    if (!q) return bdCancel();
    if (!ed.res || ed.resQ !== q) return aiAsk(ed, true);                            // відповіді ще немає — спершу спитати
    BD.ed = null; const ai = Object.assign({}, ed.res, { q }), ext = bdPx(ed.a);
    if (ed.id) touch(ed.id, x => { x.t = clip(aiText(ai), MAXT); x.ai = ai; x.a = ed.a; Object.assign(x, ext); rpSet(x, ed) });
    else addNote(ed.a, aiText(ai), Object.assign({ id: ed.nid, w: 2, ai }, ext, ed.rpD && ed.rp ? { rp: ed.rp } : {}));
    liveEnd(ed);
  }
  aTab.onclick = () => aiNew();

  /* ---------- ✍ Перевірка ДЗ (14.12, за побажанням викладача) ----------
     Язичок «ДЗ» — під «Дошка» й «AI» (на ободку круга або біля вправи), лише у викладача; учень бачить, як викладач перевіряє, і збережену перевірку.
     Вставити (набрати) текст учня → «Перевіряти →» → виділити помилку мишею → біля виділеного поле «Правильно…» → Enter:
     помилка — червоним і закреслено, поруч — правильний варіант зеленим «від руки» зі стрілочкою; порожньо + Enter — лише червоним хвилькою (хай знайде сам).
     Клацнути позначку — змінити або 🗑 прибрати; виділити поверх старих позначок — вони замінюються. ✏️ — змінити текст (позначки переїжджають за своїми словами).
     «–» / Esc — згорнути в язичок (червона крапка; чернетка — BD.hwKeep і localStorage sd_mn_hwd:<сторінка>, не губиться й після перезавантаження),
     ✓ — зберегти на сторінці: запис w:3, hw {s — текст, m — [[від, до, «правильно»], …]}; t — те саме простим текстом «[помилка → правильно]» (файл, Нотатки, старий mn.js).
     Як усі дошки — тягнеться за верхню планку куди завгодно і лежить там, де поклали (rp). */
  const HWMAX = 6000;
  const hTab = document.createElement("button"); hTab.type = "button"; hTab.className = "smn-bdt smn-hwtab"; hTab.innerHTML = `${bdi("hw")}<span class="smn-hwz" aria-hidden="true">✍</span><span class="smn-bdtl">ДЗ</span>`;
  bdL.insertBefore(hTab, bWrap);
  function hwClean(o) {
    if (!o || typeof o !== "object" || typeof o.s !== "string") return null; const s = o.s.slice(0, HWMAX); if (!s.trim()) return null;
    let last = 0; const m = (Array.isArray(o.m) ? o.m : []).map(x => Array.isArray(x) && isFinite(+x[0]) && isFinite(+x[1]) ? [Math.round(+x[0]), Math.round(+x[1]), clip(typeof x[2] === "string" ? x[2] : "", 300)] : null)
      .filter(x => x && x[0] >= 0 && x[1] > x[0] && x[1] <= s.length).sort((a, b) => a[0] - b[0]).filter(x => { if (x[0] < last) return false; last = x[1]; return true }).slice(0, 400);
    return { s, m };
  }
  const hwText = h => { let o = 0, out = "✍ "; h.m.forEach(([a, b, r]) => { out += h.s.slice(o, a) + (r ? `[${h.s.slice(a, b)} → ${r}]` : `[${h.s.slice(a, b)} ✗]`); o = b }); return clip(out + h.s.slice(o), MAXT) };
  const hwCount = h => !h || !String(h.s || "").trim() ? "" : h.m.length ? t().hwN(h.m.length) : t().hwNone;
  const HWD = () => "sd_mn_hwd:" + PAGE;
  const hwHas = () => !!BD.hwKeep || (ROLE === "t" && !!LS(HWD()));
  const hwKeepLS = ed => LS(HWD(), JSON.stringify({ id: ed.id, nid: ed.nid, a: ed.a, s: ed.s || "", s0: ed.s0, m: ed.m || [], mode: ed.mode, rp: ed.rp, rpD: !!ed.rpD, rp0: ed.rp0 }));
  function hwLoadLS() {
    const o = jp(LS(HWD()), null); if (!o || typeof o !== "object" || !o.a || typeof o.s !== "string" || !/^[\w-]{4,40}$/.test(o.nid || "")) return null;
    return { k: "hw", id: o.id || null, nid: o.nid, a: o.a, s: o.s.slice(0, HWMAX), s0: typeof o.s0 === "string" ? o.s0 : o.s, m: (hwClean({ s: o.s, m: o.m }) || { m: [] }).m, mode: o.mode === "chk" ? "chk" : "txt",
      rp: o.rp && isFinite(+o.rp.x) ? o.rp : null, rpD: !!o.rpD, rp0: o.rp0 };
  }
  const ARW = `<svg class="smn-hwa" viewBox="0 0 22 14" aria-hidden="true"><path d="M2 11 C6 3 12 2 19 7"/><path d="M13.6 7.3 L19.4 7.4 L17.3 2.2"/></svg>`;
  /* текст із позначками; pend — виділене зараз (ще без «правильно»): старі позначки під ним не показуємо — їх замінить нова */
  function hwBody(h, ro, pend) {
    const s = h.s || "", seg = (a, b) => b > a ? `<span data-o="${a}">${esc(s.slice(a, b))}</span>` : "";
    let ms = (h.m || []).map((x, i) => ({ a: x[0], b: x[1], r: x[2], i }));
    if (pend && pend.i < 0) { ms = ms.filter(x => x.b <= pend.a || x.a >= pend.b); ms.push({ a: pend.a, b: pend.b, p: 1 }); ms.sort((x, y) => x.a - y.a) }
    let o = 0, out = "";
    ms.forEach(x => { out += seg(o, x.a);
      out += x.p ? `<span class="smn-hwp">${seg(x.a, x.b)}</span>`
        : `<span class="smn-hwx${x.r ? "" : " solo"}${pend && pend.i === x.i ? " on" : ""}" data-m="${x.i}">${seg(x.a, x.b)}</span>${x.r ? `<span class="smn-hwf" data-m="${x.i}">${ARW}<b>${esc(x.r)}</b></span>` : ""}`;
      o = x.b });
    return out + seg(o, s.length);
  }
  /* місце в тексті учня для точки виділення (вузол, зсув): лише шматки з data-o; «правильно» — не текст учня */
  function hwPos(root, node, off) {
    const L_ = [...root.querySelectorAll("[data-o]")], r = document.createRange();
    for (const e of L_) { const tn = e.firstChild; if (!tn) continue; const o = +e.dataset.o; r.setStart(tn, 0); r.setEnd(tn, tn.length);
      let c; try { c = r.comparePoint(node, off) } catch (x) { return null }
      if (c < 0) return o; if (c === 0) return node === tn ? o + off : o }
    return -1;
  }
  function hwSel(ed, body) {
    const sel = getSelection(); if (!sel || sel.isCollapsed || !sel.rangeCount) return false; const g = sel.getRangeAt(0);
    if (!body.contains(g.startContainer) || !body.contains(g.endContainer)) return false;
    const s = ed.s || "", fx = v => v == null ? null : v < 0 ? s.length : v;
    let a = fx(hwPos(body, g.startContainer, g.startOffset)), b = fx(hwPos(body, g.endContainer, g.endOffset)); if (a == null || b == null) return false;
    if (b < a) [a, b] = [b, a];
    while (a < b && /\s/.test(s[a])) a++; while (b > a && /\s/.test(s[b - 1])) b--;
    if (b <= a) return false;
    sel.removeAllRanges(); ed.pend = { a, b, i: -1, v: "" }; hwDraw(ed); return true;
  }
  function hwPop(ed) {
    const el = BD.el; if (!el || el._ed !== ed) return; const pop = el.querySelector(".smn-hwpop"), inp = pop.querySelector("input");
    if (!ed.pend || ed.mode !== "chk") { pop.hidden = true; return }
    pop.hidden = false; pop.querySelector('[data-e="pdel"]').hidden = ed.pend.i < 0; inp.value = ed.pend.v || "";
    const tg = el.querySelector(".smn-hwp, .smn-hwx.on"), er = el.getBoundingClientRect(), r = (tg || el.querySelector(".smn-hwbody")).getBoundingClientRect(), pw = Math.min(280, er.width - 16);
    pop.style.width = pw + "px"; pop.style.left = Math.max(8, Math.min(er.width - pw - 8, r.left - er.left - 6)) + "px"; pop.style.top = (r.bottom - er.top + 9) + "px";
    pop.style.setProperty("--px", Math.max(12, Math.min(pw - 24, r.left - er.left - parseFloat(pop.style.left) + 6)) + "px");
    setTimeout(() => { if (BD.el === el && !pop.hidden) { inp.focus({ preventScroll: true }); inp.select() } }, 20);
  }
  function hwDraw(ed) {
    const el = BD.el; if (!el || el._ed !== ed) return; const tt = t(), chk = ed.mode === "chk", body = el.querySelector(".smn-hwbody");
    el.querySelector(".smn-hwta").hidden = chk; el.querySelector(".smn-hwgo").hidden = chk; body.hidden = !chk;
    if (chk) { const sc = body.scrollTop; body.innerHTML = hwBody(ed, false, ed.pend); body.scrollTop = sc }
    el.querySelector(".smn-hwn").textContent = chk ? hwCount(ed) : "";
    el.querySelector('[data-e="txt"]').hidden = !chk;
    el.querySelector(".smn-wbhint").textContent = ed.sure ? tt.hwSure : chk ? tt.hwHint : tt.hwGoHint;
    hwPop(ed); bdPos();
  }
  /* текст змінили — позначки шукають свої слова поруч зі старим місцем */
  function hwRemap(m, s0, s) {
    if (s0 === s) return m; const out = []; let from = 0;
    m.forEach(([a, b, r]) => { const w = s0.slice(a, b); let best = -1, bd = 1e9, k = s.indexOf(w, from);
      while (k >= 0) { const d = Math.abs(k - a); if (d < bd) { bd = d; best = k } else break; k = s.indexOf(w, k + 1) }
      if (best >= 0) { out.push([best, best + w.length, r]); from = best + w.length } });
    return out;
  }
  function hwGo(ed) { ed.s = clip(ed.s || "", HWMAX); ed.m = hwRemap(ed.m || [], ed.s0 != null ? ed.s0 : ed.s, ed.s); ed.s0 = ed.s; if (!ed.s.trim()) return false; ed.mode = "chk"; ed.pend = null; return true }
  function hwFix(ed, r) {
    const p = ed.pend; if (!p) return; r = clip(String(r || "").replace(/\s+/g, " ").trim(), 300);
    if (p.i >= 0 && ed.m[p.i]) ed.m[p.i][2] = r;
    else { ed.m = ed.m.filter(x => x[1] <= p.a || x[0] >= p.b); ed.m.push([p.a, p.b, r]); ed.m.sort((x, y) => x[0] - y[0]) }
    ed.pend = null; hwDraw(ed); hwKeepLS(ed); liveSend();
  }
  function hwEd(ed) {
    const tt = t(), el = BD.el = document.createElement("div"); el._ed = ed; el.className = "smn-wb smn-wbe smn-hw"; el.setAttribute("role", "group"); el.setAttribute("aria-label", tt.hwHead);
    el.innerHTML = `<div class="smn-wbh smn-wbbar" title="${esc(tt.hwFree)}"><b class="smn-hwb">${esc(tt.hwHead)}</b><span class="smn-hwn"></span><span class="smn-sp"></span>
      <button type="button" data-e="txt" title="${esc(tt.hwEditT)}" aria-label="${esc(tt.hwEditT)}">✏️</button><button type="button" class="smn-hwmin" data-e="min" title="${esc(tt.hwMin)}" aria-label="${esc(tt.hwMin)}">–</button>
      <button type="button" class="smn-wbok" data-e="ok" title="${esc(tt.hwSave)}" aria-label="${esc(tt.hwSave)}">✓</button><button type="button" data-e="x" title="${esc(tt.bdClose)}" aria-label="${esc(tt.bdClose)}">✕</button></div>
      <textarea class="smn-hwta" rows="7" maxlength="${HWMAX}" spellcheck="false" lang="${TL}" placeholder="${esc(tt.hwPh)}" aria-label="${esc(tt.hwPh)}"></textarea>
      <div class="smn-hwgo"><button type="button" class="smn-b pri" data-e="go">${esc(tt.hwGo)}</button></div>
      <div class="smn-hwbody" lang="${TL}" hidden></div><div class="smn-wbhint"></div>
      <div class="smn-hwpop" hidden><input type="text" maxlength="300" spellcheck="false" autocomplete="off" lang="${TL}" placeholder="${esc(tt.hwFix)}" aria-label="${esc(tt.hwFix)}"><button type="button" class="smn-hwok" data-e="pok" title="${esc(tt.hwFixOk)}" aria-label="${esc(tt.hwFixOk)}">✓</button><button type="button" data-e="pdel" title="${esc(tt.hwFixDel)}" aria-label="${esc(tt.hwFixDel)}">🗑</button></div>`;
    const ta = el.querySelector(".smn-hwta"), body = el.querySelector(".smn-hwbody"), pop = el.querySelector(".smn-hwpop"), inp = pop.querySelector("input");
    ta.value = ed.s || "";
    ta.oninput = () => { ed.s = ta.value; ed.sure = 0; hwKeepLS(ed); liveSend() };
    ta.onkeydown = e => { e.stopPropagation(); if (e.key === "Escape") { e.preventDefault(); hwMin() } else if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); el.querySelector('[data-e="go"]').click() } };
    inp.oninput = () => { if (ed.pend) ed.pend.v = inp.value };
    inp.onkeydown = e => { e.stopPropagation();
      if (e.key === "Escape") { e.preventDefault(); ed.pend = null; hwDraw(ed) }
      else if (e.key === "Enter" && !e.isComposing && e.keyCode !== 229) { e.preventDefault(); hwFix(ed, inp.value) } };
    const pick = () => setTimeout(() => { if (BD.ed === ed && ed.mode === "chk") hwSel(ed, body) }, 0);
    body.addEventListener("mouseup", pick); body.addEventListener("touchend", pick); body.addEventListener("keyup", pick);
    body.addEventListener("click", e => { const sel = getSelection(); if (sel && !sel.isCollapsed) return; const x = e.target.closest("[data-m]"); if (!x) { if (ed.pend) { ed.pend = null; hwDraw(ed) } return }
      const i = +x.dataset.m, m = ed.m[i]; if (!m) return; ed.pend = { a: m[0], b: m[1], i, v: m[2] }; hwDraw(ed) });
    el.addEventListener("mousedown", e => { if (e.target.closest(".smn-wbbar button,.smn-hwpop button")) e.preventDefault() });
    el.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; const k = b.dataset.e;
      if (k !== "x" && ed.sure) { ed.sure = 0; hwDraw(ed) }
      if (k === "go") { ed.s = ta.value; if (!hwGo(ed)) { ta.focus(); return } hwDraw(ed); hwKeepLS(ed); liveSend(); return }
      if (k === "txt") { ed.mode = "txt"; ed.pend = null; ta.value = ed.s || ""; hwDraw(ed); hwKeepLS(ed); setTimeout(() => ta.focus({ preventScroll: true }), 20); return }
      if (k === "min") return hwMin();
      if (k === "ok") return hwSave();
      if (k === "x") { if (!ed.id && (ed.s || "").trim() && !ed.sure) { ed.sure = 1; hwDraw(ed); clearTimeout(ed.sT); ed.sT = setTimeout(() => { if (ed.sure) { ed.sure = 0; hwDraw(ed) } }, 3500); return }
        return hwDrop(ed) }
      if (k === "pok") return hwFix(ed, inp.value);
      if (k === "pdel") { const p = ed.pend; if (p && p.i >= 0) { ed.m.splice(p.i, 1); ed.pend = null; hwDraw(ed); hwKeepLS(ed); liveSend() } } });
    const bar = el.querySelector(".smn-wbbar");                                        // перетягнути за верхню планку — лежить, де відпустили
    bar.addEventListener("pointerdown", e => { if (e.button || e.target.closest("button")) return; e.preventDefault(); const r = el.getBoundingClientRect();
      BD.edrag = { dx: e.clientX - r.left, dy: e.clientY - r.top, pid: e.pointerId }; el.classList.add("drag"); pop.hidden = true; try { bar.setPointerCapture(e.pointerId) } catch (x) { } });
    bar.addEventListener("pointermove", e => { const D = BD.edrag; if (!D || e.pointerId !== D.pid) return; const o = bdL.getBoundingClientRect();
      el.style.left = (e.clientX - D.dx - o.left) + "px"; el.style.top = (e.clientY - D.dy - o.top) + "px" });
    const up = e => { const D = BD.edrag; if (!D || e.pointerId !== D.pid) return; BD.edrag = null; el.classList.remove("drag");
      edDrop(el, e.clientX - D.dx, e.clientY - D.dy); hwKeepLS(ed); hwPop(ed) };
    bar.addEventListener("pointerup", up); bar.addEventListener("pointercancel", up);
    bdL.appendChild(el); hwDraw(ed);
    if (ed.mode !== "chk") setTimeout(() => { if (BD.el === el) ta.focus({ preventScroll: true }) }, 30);
  }
  function hwNew(ex) {
    if (ROLE !== "t") return; if (BD.ed && BD.ed.k === "hw") return;
    const keep = BD.hwKeep || hwLoadLS();
    if (keep) { bdAway(); BD.hwKeep = null; if (hidden) { hidden = false; LS("sd_mn_hide", null) } BD.ed = keep; bdRender(); liveSend(true); return }
    ex = ex || curEx(); if (!ex) return; bdAway();
    const a = anchorOf(ex); if (!a) return; const er = ex.getBoundingClientRect(), w = HWW();
    a.x = ci(er.width - w - 12, 0, 1600); a.y = ci(Math.max(er.top, 70) - er.top + 10, 0, Math.max(0, er.height - 90));
    if (hidden) { hidden = false; LS("sd_mn_hide", null) }
    BD.ed = { k: "hw", id: null, nid: nid(), a, s: "", s0: "", m: [], mode: "txt", rp: rpLast("hw") }; bdRender(); liveSend(true);
  }
  function hwOpen(it) {
    if (ROLE !== "t" || !it.hw) return; bdAway(); BD.hwKeep = null; LS(HWD(), null); const p = bdXY(it); if (!p) return;
    const a = Object.assign({}, it.a, { x: Math.round(p.x), y: Math.round(p.y) });
    BD.ed = { k: "hw", id: it.id, nid: it.id, a, s: it.hw.s, s0: it.hw.s, m: it.hw.m.map(x => x.slice()), mode: "chk", rp: it.rp || null, rpD: !!it.rp, rp0: JSON.stringify(it.rp || null) };
    bdRender(); liveSend(true);
  }
  function hwMin() {                                       // згорнути в язичок — чернетка лишається
    const ed = BD.ed; if (!ed || ed.k !== "hw") return; ed.pend = null; ed.sure = 0; BD.ed = null;
    if ((ed.s || "").trim() || ed.id) { BD.hwKeep = ed; hwKeepLS(ed) } else LS(HWD(), null);
    bdRender(); liveEnd(ed);
  }
  function hwDrop(ed) { if (BD.ed === ed) BD.ed = null; BD.hwKeep = null; LS(HWD(), null); bdRender(); liveEnd(ed) }
  function hwSave() {
    const ed = BD.ed; if (!ed || ed.k !== "hw") return; if (ed.mode !== "chk") { if (BD.el && BD.el._ed === ed) ed.s = BD.el.querySelector(".smn-hwta").value; hwGo(ed) }
    const h = hwClean({ s: ed.s, m: ed.m }); if (!h) return hwDrop(ed);
    const rg = RING(); if (rg && rg.card && resolve(ed.a) !== rg.card) { const a2 = anchorOf(rg.card); if (a2) { a2.x = ed.a.x || 0; a2.y = ed.a.y || 0; ed.a = a2 } }   // у крузі — до вправи, яка зараз у колі
    BD.ed = null; BD.hwKeep = null; LS(HWD(), null); const ext = bdPx(ed.a), tx = hwText(h);
    if (ed.id) touch(ed.id, x => { x.t = tx; x.w = 3; x.hw = h; x.a = ed.a; Object.assign(x, ext); rpSet(x, ed) });
    else addNote(ed.a, tx, Object.assign({ id: ed.nid, w: 3, hw: h }, ext, ed.rpD && ed.rp ? { rp: ed.rp } : {}));
    liveEnd(ed);
  }
  /* збережена перевірка (у учня — і «привид», поки викладач перевіряє) */
  function hwHtml(it, ghost) {
    const tt = t(), m = !ghost && mine(it), del = !ghost && canDelB(it), h = it.hw || { s: "", m: [] };
    return `<div class="smn-wb smn-hw${ghost ? " ghost" : ""}${m ? " mine" : ""}" data-id="${esc(it.id)}" style="--tilt:${ghost ? 0 : (tilt(it.id) * .25).toFixed(2)}deg"${m ? ` title="${esc(tt.bdEdit)}"` : ""}>
      <div class="smn-wbh"><b class="smn-hwb">${esc(ghost ? tt.hwChecks(whoOf(it)) : tt.hwHead)}</b><span class="smn-hwn">${esc(hwCount(h))}</span>${ghost ? "" : `<small>${hhmm(it.at)}</small>`}<span class="smn-sp"></span>${del ? `<button type="button" data-b="del" title="${esc(tt.bdDel)}" aria-label="${esc(tt.bdDel)}">✕</button>` : ""}</div>
      <div class="smn-hwbody" lang="${TL}">${hwBody(h, true)}</div></div>`;
  }
  hTab.onclick = () => hwNew();

  /* ---------- ✎ Полотно (19.12, просьба преподавателя) ----------
     У колі замість «Дошка», «AI», «ДЗ» і «Помітки» — один олівець ✎ на ободку. Натиснули — у нижній частині кола, поверх тексту вправи,
     з'являється напівпрозоре полотно (як найзовнішнє коло), пишемо рукописним шрифтом з легкою обводкою; співрозмовник бачить кожну літеру (op "live", k "pen").
     По боках полотна — опції: ✍ перевірка ДЗ (як раніше), 💬 пояснення (лише викладач: переклад мовою учня, приклад, множина — Gemini; без ключа — переклад сайту),
     ☰ усі помітки (меню: файл, переслати, сховати). Enter — написане «відлітає» вбік і лягає написом на ободок зовнішнього кола (по боках, не згори й знизу),
     без картинок і без перекладу; наведення — збільшено лише написане. Запис — w:1 (як дошка) + ex — пояснення, якщо воно було. Esc / ✕ — закрити без збереження. */
  const PT = () => L() === "ru"
    ? { open: "Написать — собеседник видит сразу", ph: "Пиши…", hint: "Enter — слово уходит за стекло · Shift+Enter — новая строка · Esc — закрыть", hw: "✍ Проверка ДЗ",
        ex: "💬 Пояснение: перевод для ученика, пример и мн. число", menu: "Все пометки урока", close: "Закрыть (Esc)", pl: "мн. ч.:", key: "⚙ ключ Gemini — для примера и мн. числа", wait: "…", err: "пояснение не пришло — напиши ещё букву" }
    : { open: "Написати — співрозмовник бачить одразу", ph: "Пиши…", hint: "Enter — слово уходит за стекло · Shift+Enter — новий рядок · Esc — закрити", hw: "✍ Перевірка ДЗ",
        ex: "💬 Пояснення: переклад для учня, приклад і множина", menu: "Усі помітки уроку", close: "Закрити (Esc)", pl: "мн.:", key: "⚙ ключ Gemini — для прикладу й множини", wait: "…", err: "пояснення не прийшло — допиши ще літеру" };
  const pTab = document.createElement("button"); pTab.type = "button"; pTab.className = "smn-bdt smn-pentab"; pTab.hidden = true;
  pTab.innerHTML = `${bdi("pen")}<span class="smn-bdtl">✎</span>`; bdL.insertBefore(pTab, bWrap);
  pTab.onclick = () => { if (BD.ed && BD.ed.k === "pen") return penSave(); penNew() };
  /* місце полотна: нижня частина паперу кола, обрізана по колу (clip-path), верхній край — хорда трохи нижче центру */
  function penGeo(rg) {
    const Rx = (rg.Rx || rg.R) - 4, Ry = rg.R - 4, top = Math.round(rg.cy + rg.R * .14), h = Math.round(rg.cy + Ry - top);
    return { Rx, Ry, top, h, left: Math.round(rg.cx - Rx), w: Math.round(2 * Rx), cy: rg.cy, half: dy => Rx * Math.sqrt(Math.max(0, 1 - (dy / Ry) * (dy / Ry))) };
  }
  function penPlace(el, rg) {
    if (rg.flat) { const o = bdL.getBoundingClientRect(), w = Math.round(Math.min(780, rg.x1 - rg.x0 - 32)), col = el.querySelector(".smn-pcol"); el.style.setProperty("--cw", (w - 120) + "px"); el.style.width = w + "px";
      const nb = Math.max(1, ...["l", "r"].map(sd => el.querySelectorAll(`.smn-po[data-s="${sd}"]`).length)), h = Math.round(Math.max(34 + nb * 46, Math.min(rg.y1 - rg.yc - 16, (col ? col.scrollHeight : 80) + 40)));
      Object.assign(el.style, { left: (rg.cx - w / 2 - o.left) + "px", top: (Math.max(rg.yc + 6, rg.yc + (rg.y1 - rg.yc - h) / 2) - o.top) + "px", height: h + "px" });
      el.querySelectorAll(".smn-po").forEach(b => { b.style.left = (b.dataset.s === "r" ? w - 32 : 32) + "px"; b.style.top = (36 + (+b.dataset.i || 0) * 46) + "px" }); return }
    const o = bdL.getBoundingClientRect(), G = penGeo(rg);
    /* 19.12 (вечір): шрифт більший — колонка ширша; не влазить пояснення — полотно піднімається (не вище 0,3 R над центром) */
    { const cw = Math.round(Math.max(240, Math.min(700, G.Rx * 1.36))), col = el.querySelector(".smn-pcol"); el.style.setProperty("--cw", cw + "px");
      const ch = col ? col.scrollHeight : 80, yb = G.cy + G.Ry * Math.sqrt(Math.max(0, 1 - ((cw / 2 + 14) / G.Rx) ** 2));
      const top = Math.round(Math.max(G.cy - G.Ry * .3, Math.min(G.top, yb - 18 - ch))); if (top !== G.top) { G.top = top; G.h = Math.round(G.cy + G.Ry - top) } }
    const ccy = G.cy - G.top;
    Object.assign(el.style, { left: (G.left - o.left) + "px", top: (G.top - o.top) + "px", width: G.w + "px", height: G.h + "px" });
    el.style.setProperty("--rx", G.Rx + "px"); el.style.setProperty("--ry", G.Ry + "px"); el.style.setProperty("--ccy", ccy + "px");
    el.querySelectorAll(".smn-po").forEach(b => { const y = 36 + (+b.dataset.i || 0) * 50, x = G.half(G.top - G.cy + y) - 34;
      b.style.left = (G.Rx + (b.dataset.s === "r" ? x : -x)) + "px"; b.style.top = y + "px" });
  }
  function penAnchor() {
    const rg = RING(), ex = rg && rg.card ? rg.card : curEx(); const a = ex && anchorOf(ex); if (!a) return null;
    const er = ex.getBoundingClientRect(); a.x = ci(er.width / 2 - 120, 0, 1600); a.y = ci(Math.max(er.top, 70) - er.top + 10, 0, Math.max(0, er.height - 90)); return a;
  }
  function penNew() {
    bdAway(); const a = penAnchor(); if (!a) return;
    if (hidden) { hidden = false; LS("sd_mn_hide", null) }
    BD.ed = { k: "pen", id: null, nid: nid(), a, c: ROLE === "t" ? 2 : 4, v: "", x: ROLE === "t" && LS("sd_mn_pex") === "1", res: null, resQ: "", st: "", n: 0 }; bdRender(); liveSend(true);
  }
  function penOpen(it) {
    bdAway(); const p = bdXY(it); const a = Object.assign({}, it.a, p ? { x: Math.round(p.x), y: Math.round(p.y) } : {});
    const ex = it.ex || null;
    BD.ed = { k: "pen", id: it.id, nid: it.id, a, c: it.c || 0, v: it.t, t0: it.t, x: !!ex && ROLE === "t", res: ex, resQ: ex ? aiNorm(ex.q || it.t) : "", st: ex ? "ok" : "", n: 0 }; bdRender(); liveSend(true);
  }
  const PINK = ["#0B6A4F", "#A3203A", "#0F5A9C", "#6E4E00", "#4A2DB5", "#9C3F0A", "#0A5F69", "#85197A"];      // = --ink k0…k7 (mn.css): той самий колір, що й напис на ободку
  function penPrompt(q) {
    const tl = LNG[TL], l1 = LNG[L1()] || "Ukrainian", rg = RING(), ctx = rg && rg.card ? txt(rg.card).slice(0, 400) : "";
    return `You help a ${tl} teacher whose student is a native ${l1} speaker. The teacher wrote the word or expression below during a lesson.
Return ONLY JSON: {"w": "...", "tr": "...", "pl": "...", "ex": [{"s": "...", "t": "..."}]}
- "w": the ${tl} word or expression in dictionary form${TL === "de" ? " (nouns with article, e.g. \"der Termin\"; verbs in the infinitive; reflexive verbs with \"sich\")" : " (verbs as \"to ...\", phrasal verbs complete)"}. If the input is in ${l1}, give its ${tl} equivalent.
- "tr": the ${l1} translation: 1–3 most common meanings, comma separated, short. Write only in ${l1}${l1 === "Ukrainian" ? " (never Russian)" : ""}.
- "pl": if "w" is a noun — its plural${TL === "de" ? " with article (e.g. \"die Termine\"; \"-\" if there is no plural)" : ""}; otherwise "".
- "ex": exactly 1 short, natural ${tl} example sentence (A2–B1) that uses "w"; "t" is its ${l1} translation.
${ctx ? `Lesson exercise (only to choose the right meaning): """${ctx}"""\n` : ""}Input: """${q}"""`;
  }
  function penAsk(ed) {
    clearTimeout(ed.pt); const q = aiNorm(ed.v);
    if (q.length < 2 || q.length > 80) { ed.st = ""; return penShow(ed) }
    if (ed.resQ === q && ed.res) { ed.st = "ok"; return penShow(ed) }
    const n = ++ed.n, k = "pen|" + aiKeyOf(q);
    const done = (res, st) => { if (BD.ed !== ed || ed.n !== n) return; ed.st = st; if (res) { ed.res = res; ed.resQ = q } penShow(ed); liveSend(true) };
    if (AIC[k]) return done(Object.assign({}, AIC[k], { q }), "ok");
    const own = () => within(trLine(q), 8000).then(tr => { tr = String(tr || "").replace(/^≈\s*/, "").trim(); done(tr ? { q, w: q, tr, ex: [] } : null, tr ? "ok" : "err") }).catch(() => done(null, "err"));
    ed.st = "wait"; penShow(ed); liveSend(true);
    if (!LS("sd_ai_key") || VET.off > Date.now()) return own();                       // без ключа (чи ІІ на паузі) — переклад сайту
    gemJSON(penPrompt(q), aiClean).then(res => { res.q = q; AIC[k] = res; const ks = Object.keys(AIC); ks.slice(0, Math.max(0, ks.length - 300)).forEach(x => delete AIC[x]); LS("sd_ai_cache", JSON.stringify(AIC)); aiDot("ok"); done(res, "ok") })
      .catch(() => own());
  }
  function penExHtml(r, st, fresh, ghost) {
    const P = PT(), nokey = !ghost && ROLE === "t" && !LS("sd_ai_key");
    if (!r) return st === "wait" ? `<div class="smn-pxw">${P.wait}</div>` : st === "err" && !ghost ? `<div class="smn-pxw">${esc(P.err)}</div>` : nokey ? `<button type="button" class="smn-pxk" data-o="key">${esc(P.key)}</button>` : "";
    const e = r.ex && r.ex[0];
    return `<div class="smn-px${fresh ? "" : " old"}"><div class="smn-pxt"><span lang="${TL}">${esc(r.w || r.q)}</span>${r.tr ? ` <b class="smn-pxtr">— ${esc(r.tr)}</b>` : ""}</div>${r.pl ? `<div class="smn-pxp">${esc(P.pl)} <span lang="${TL}">${esc(r.pl)}</span></div>` : ""}`
      + `${e ? `<div class="smn-pxe" lang="${TL}">${esc(e.s)}</div>${e.t ? `<div class="smn-pxet">${esc(e.t)}</div>` : ""}` : ""}</div>${nokey ? `<button type="button" class="smn-pxk" data-o="key">${esc(P.key)}</button>` : ""}`;
  }
  function penShow(ed) {
    const el = BD.el; if (!el || el._ed !== ed) return; const x = el.querySelector(".smn-pex"), q = aiNorm(ed.v);
    x.innerHTML = ed.x && q.length >= 2 ? penExHtml(ed.res && (ed.resQ === q || ed.st === "wait") ? ed.res : null, ed.st, ed.resQ === q) : "";
    const b = el.querySelector('.smn-po[data-o="ex"]'); if (b) { b.classList.toggle("on", !!ed.x); b.setAttribute("aria-pressed", ed.x ? "true" : "false") }
    { const rg = RING(); if (rg) penPlace(el, rg) }
  }
  function penGhost(it) {
    return `<div class="smn-wb ghost smn-pg" data-id="${esc(it.id)}" style="--pk:${PINK[it.c] || PINK[it.by === "t" ? 2 : 4]}"><div class="smn-pcol"><div class="smn-pgt" lang="${foreign(it.t).length ? TL : ""}">${esc(it.t)}<i class="smn-caret" aria-hidden="true"></i></div>
      <div class="smn-pex">${it.x ? penExHtml(it.ai, it.st, true, true) : ""}</div></div></div>`;
  }
  function penEd(ed) {
    const P = PT(), el = BD.el = document.createElement("div"); el._ed = ed; el.className = "smn-wb smn-wbe smn-pen"; el.setAttribute("role", "group"); el.setAttribute("aria-label", P.open);
    el.style.setProperty("--pk", PINK[ed.c] || PINK[2]);
    const ops = { l: [], r: [] };
    if (ROLE === "t") { ops.l.push(["hw", P.hw, bdi("hw")]); ops.r.push(["ex", P.ex, bdi("ex")]) }
    ops.l.push(["mn", P.menu, bdi("mn")]); ops.r.push(["x", P.close, "✕"]);
    el.innerHTML = `<div class="smn-pcol"><textarea class="smn-pta" rows="1" maxlength="${MAXT}" spellcheck="false" placeholder="${esc(P.ph)}" aria-label="${esc(P.open)}" title="${esc(P.hint)}"></textarea><div class="smn-pex" aria-live="polite"></div></div>`
      + ["l", "r"].map(sd => ops[sd].map(([k, tl, ic], i) => `<button type="button" class="smn-po${k === "hw" && hwHas() ? " has" : ""}" data-o="${k}" data-s="${sd}" data-i="${i}" title="${esc(tl)}" aria-label="${esc(tl)}"${k === "ex" ? ` aria-pressed="${ed.x ? "true" : "false"}"` : ""}>${ic}</button>`).join("")).join("");
    const ta = BD.ta = el.querySelector("textarea"); ta.value = ed.v || "";
    const grow = () => { ta.style.height = "auto"; ta.style.height = Math.min(ta.scrollHeight + 2, 200) + "px"; const rg = RING(); if (rg && el.isConnected) penPlace(el, rg) };
    ta.oninput = () => { ed.v = ta.value; grow(); liveSend(); if (ed.x) { clearTimeout(ed.pt); penShow(ed); ed.pt = setTimeout(() => { if (BD.ed === ed) penAsk(ed) }, 550) } };
    ta.onkeydown = e => { e.stopPropagation();
      if (e.key === "Escape") { e.preventDefault(); bdCancel() }
      else if (e.key === "Enter" && !e.shiftKey && !e.isComposing && e.keyCode !== 229) { e.preventDefault(); penSave() } };
    el.addEventListener("mousedown", e => { if (e.target.closest("button")) e.preventDefault() });
    el.addEventListener("click", e => { const b = e.target.closest("button[data-o]"); if (!b) return; const k = b.dataset.o;
      if (k === "x") return bdCancel();
      if (k === "mn") return menu(b);
      if (k === "hw") { bdAway(); return hwNew() }
      if (k === "key") { bdAway(); return aiNew() }
      if (k === "ex") { ed.x = !ed.x; LS("sd_mn_pex", ed.x ? "1" : null); penShow(ed); if (ed.x) penAsk(ed); liveSend(true); ta.focus({ preventScroll: true }) } });
    bdL.appendChild(el); grow(); penShow(ed); aiDot();
    { const rg = RING(); if (rg) penPlace(el, rg) }
    if (ed.x && aiNorm(ed.v).length >= 2 && !(ed.res && ed.resQ === aiNorm(ed.v))) penAsk(ed);
    setTimeout(() => { if (BD.ta === ta) { ta.focus({ preventScroll: true }); ta.setSelectionRange(ta.value.length, ta.value.length) } }, 30);
  }
  function penSave() {
    const ed = BD.ed; if (!ed || ed.k !== "pen") return; const v = String(ed.v || "").replace(/\s+$/, "").replace(/^\n+/, ""), q = aiNorm(v);
    const ex = ed.x && ed.res && ed.resQ === q ? Object.assign({}, ed.res, { q }) : null;
    const fly = v.trim() && RING() && BD.el ? flyFrom(BD.el.querySelector(".smn-pta"), v) : null;
    BD.ed = null; let id = null;
    if (ed.id) { if (!v.trim()) delNote(ed.id); else { id = ed.id; touch(ed.id, x => { x.t = clip(v, MAXT); if (ex) x.ex = ex; else if (aiNorm(x.t) !== aiNorm(ed.t0)) delete x.ex }) } }
    else if (v.trim()) { id = ed.nid; try { icPrev.add(id) } catch (e) { } addNote(ed.a, v, Object.assign({ id: ed.nid, w: 1, c: ed.c || 0 }, bdPx(ed.a), ex ? { ex } : {})) }
    else bdRender();
    liveEnd(ed);
    if (fly) { if (id) setTimeout(() => flyTo(id, fly), 20); else fly.remove() }
  }
  /* «відлітає» вбік: копія написаного з полотна летить до свого місця на ободку і повертається, як там лежить напис (праворуч — униз, ліворуч — угору) */
  function flyFrom(ta, v) {
    if (!ta) return null; const r = ta.getBoundingClientRect(), f = document.createElement("div"); f.className = "smn-fly"; f.style.color = getComputedStyle(ta).color; f.textContent = v.replace(/\s*\n+\s*/g, " · ");
    document.body.appendChild(f); const w = Math.min(f.offsetWidth, innerWidth - 20); Object.assign(f.style, { left: (r.left + r.width / 2 - w / 2) + "px", top: r.top + "px", maxWidth: w + "px" }); return f;
  }
  function flyTo(id, f) {
    try { icLast = ""; icDraw(RING()) } catch (e) { }
    const g = rimSvg.querySelector(`.smn-rg[data-id="${CSS.escape(id)}"]`), RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!g || !f.animate || RM) { f.remove(); return }
    const t = g.getBoundingClientRect(), r = f.getBoundingClientRect(), rg = RING(), cap = g.classList.contains("in"), right = rg ? t.left + t.width / 2 > rg.cx : true, rot = cap || rg && rg.flat ? 0 : right ? 90 : -90;
    const dx = t.left + t.width / 2 - (r.left + r.width / 2), dy = t.top + t.height / 2 - (r.top + r.height / 2), k = Math.max(.35, Math.min(1, Math.max(t.width, t.height) / Math.max(60, r.width)));
    g.classList.remove("pop"); g.style.opacity = "0";
    f.animate([{ transform: "none", opacity: 1 }, { transform: `translate(${dx * .5}px,${dy * .5}px) rotate(${rot * .45}deg) scale(${(1 + k) / 2})`, opacity: .6, offset: .5 },
      { transform: `translate(${dx}px,${dy}px) rotate(${rot}deg) scale(${k})`, opacity: .15 }], { duration: cap ? 900 : 760, easing: "cubic-bezier(.4,.05,.25,1)" })
      .onfinish = () => { f.remove(); g.style.opacity = ""; void g.getBoundingClientRect(); g.classList.add("pop") };
    setTimeout(() => { if (f.isConnected) { f.remove(); g.style.opacity = "" } }, 1600);
  }

  /* ---------- редагування ---------- */
  function wireEd(root) {
    const ta = root.querySelector(".smn-ed textarea:not(.smn-tri)"); if (!ta) return;
    const box = ta.closest(".smn-ed"), lab = box.querySelector(".smn-trl"), ti = box.querySelector(".smn-tri"), rx = box.querySelector(".smn-trx");
    const grow = (x, k) => { x.style.height = "auto"; x.style.height = Math.min(x.scrollHeight + 2, innerHeight * (k || .4)) + "px"; relayout() };
    /* поле «Переклад»: поки його не чіпали — там автоматичний переклад; виправили — зберігаємо як свій (поле r) */
    let n = 0;
    const showTr = () => { const has = foreign(ta.value).length > 0 || !!(draft && draft.rT && draft.r); if (lab.hidden === has) { lab.hidden = !has; relayout() } rx.hidden = !(draft && draft.rT) };
    const autoTr = () => { showTr(); if (!draft || draft.rT) return; const id = ++n, v = ta.value;
      if (!foreign(v).length) { ti.value = ""; draft.auto = ""; return }
      ti.classList.add("wait"); trPlain(v).then(x => { if (id !== n || !draft || draft.rT || !ti.isConnected) return; ti.classList.remove("wait"); ti.value = x; draft.auto = x; grow(ti, .25) }) };
    let lt = 0; ta.oninput = () => { if (draft) draft.v = ta.value; grow(ta); showTr(); clearTimeout(lt); lt = setTimeout(autoTr, 600) };
    ti.oninput = () => { if (!draft) return; draft.rT = true; draft.r = ti.value; ti.classList.remove("wait"); showTr(); grow(ti, .25) };
    const keys = e => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); saveDraft(ta.value) } else if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); cancelDraft() } };
    ta.onkeydown = keys; ti.onkeydown = keys;
    box._auto = () => { if (draft) { draft.rT = false; draft.r = null } autoTr(); ti.focus() };
    if (draft && draft.v != null && ta.value !== draft.v) ta.value = draft.v;
    if (draft && draft.rT) { ti.value = draft.r || ""; showTr() } else autoTr();
    grow(ta); grow(ti, .25);
    const f = draft && draft.ft ? ti : ta; if (draft) draft.ft = false;
    setTimeout(() => { if (f.isConnected && document.activeElement !== f) { if (f === ti) lab.hidden = false; f.focus({ preventScroll: !wide ? false : true }); f.setSelectionRange(f.value.length, f.value.length) } }, 30);
  }
  function startDraft(a, id, ft) {
    const it = id ? view().find(x => x.id === id) || {} : {};
    draft = { a, id: id || null, nid: id ? null : nid(), v: id ? it.t : "", c: it.c != null ? it.c : null, rT: !!it.r, r: it.r || null, ft: !!ft }; pickOff(); render() }
  function cancelDraft() { draft = null; render(); if (popP && !(popA && (layer._g || new Map()).get(popA))) popClose() }
  function saveDraft(v) {
    v = String(v || "").trim(); const d = draft; if (!d) return;
    if (v.length > MAXT) { toast(t().long); return }
    draft = null;
    let r = d.rT ? String(d.r || "").trim() : "";
    if (r && d.auto != null && r === String(d.auto).trim()) r = "";            // не міняли автоматичний — свого перекладу немає
    if (r && v) fixSave(v, r);
    if (d.id) { const it = view().find(x => x.id === d.id), ex = { r: r || null }; if (d.c != null) ex.c = d.c;
      if (v && it && (it.t !== v || (it.r || "") !== r || (d.c != null && d.c !== it.c))) editNote(d.id, v, ex); else render() }
    else if (v) addNote(d.a, v, Object.assign({ id: d.nid || nid() }, d.c != null ? { c: d.c } : {}, r ? { r } : {})); else render();
  }
  function act(b) {
    const a = b.dataset.mn, c = b.closest("[data-id]"), id = c && c.dataset.id;
    if (a === "save") return saveDraft(b.closest(".smn-ed").querySelector("textarea").value);
    if (a === "aiundo" && id) return aiUndo(id);
    if (a === "cancel") return cancelDraft();
    if (a === "edit" && id) { const it = view().find(x => x.id === id); if (it) startDraft(it.a, id); return }
    if (a === "tred" && id) { const it = view().find(x => x.id === id); if (it && canTr(it)) startDraft(it.a, id, true); return }
    if (a === "trauto") { const bx = b.closest(".smn-ed"); if (bx && bx._auto) bx._auto(); return }
    if (a === "col" && draft) { const c = +b.dataset.c, bx = b.closest(".smn-ed"); draft.c = c;            // без перемалювання — фокус і текст лишаються
      if (bx) { bx.className = bx.className.replace(/\bk\d\b/, "k" + c); bx.querySelectorAll(".smn-dot").forEach(x => { const on = +x.dataset.c === c; x.classList.toggle("on", on); x.setAttribute("aria-pressed", on) }) }
      const ta = bx && bx.querySelector("textarea"); if (ta) ta.focus(); return }
    if (a === "ask" && id) { sureId = id; clearTimeout(sureT); sureT = setTimeout(() => { sureId = ""; render() }, 4000); return render() }
    if (a === "nosure") { sureId = ""; return render() }
    if (a === "del" && id) { sureId = ""; delNote(id); return }
    if (a === "more" && popA) return startDraft(anchorOf(popA) || { i: 0, j: -1, h: "", q: "" });
  }
  layer.addEventListener("click", e => {
    const b = e.target.closest("[data-mn]"); if (b) { e.preventDefault(); return act(b) }
    const pin = e.target.closest(".smn-pin"); if (pin) { const el = [...(layer._g || new Map()).keys()].find(x => anchorKey(x) === pin.dataset.k); if (el) popOpenFor(el, pin) }
  });
  /* перетягнути свою помітку (за заголовок) — залишається там, де відпустили */
  let drag = null;
  layer.addEventListener("pointerdown", e => {
    const hd = e.target.closest(".smn-h"); if (!hd || e.target.closest("button") || e.button) return;
    const c = hd.closest(".smn-c[data-id]"), id = c && c.dataset.id, it = id && view().find(x => x.id === id); if (!it || !mine(it)) return;
    const box = c.closest(".smn-g"), el = resolve(it.a); if (!box || !el) return;
    const br = box.getBoundingClientRect();
    drag = { id, it, el, box, dx: e.clientX - br.left, dy: e.clientY - br.top, x0: e.clientX, y0: e.clientY, moved: false, pid: e.pointerId };
    try { hd.setPointerCapture(e.pointerId) } catch (x) { } e.preventDefault();
  });
  layer.addEventListener("pointermove", e => {
    if (!drag || e.pointerId !== drag.pid) return;
    if (!drag.moved && Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) < 5) return;
    if (!drag.moved) { drag.moved = true; if (!drag.box.classList.contains("smn-free")) { const w = drag.box.offsetWidth; drag.box.classList.add("smn-free"); drag.box.style.width = Math.min(w, 240) + "px" } drag.box.classList.add("smn-drag") }
    const o = layer.getBoundingClientRect(); drag.box.style.left = (e.clientX - drag.dx - o.left) + "px"; drag.box.style.top = (e.clientY - drag.dy - o.top) + "px";
  });
  const dragEnd = e => {
    if (!drag || e.pointerId !== drag.pid) return; const D = drag; drag = null; if (!D.moved) return;
    const er = D.el.getBoundingClientRect(), x = Math.round(e.clientX - D.dx - er.left), y = Math.round(e.clientY - D.dy - er.top);
    const el2 = targetOf(document.elementFromPoint(e.clientX - D.dx + 10, e.clientY - D.dy + 10)) || D.el;   // перенесли до іншого рядка — прив'язуємо до нього
    const a2 = el2 !== D.el && anchorOf(el2);
    touch(D.id, it => { if (a2) { const r2 = el2.getBoundingClientRect(); it.a = Object.assign(a2, { x: Math.round(e.clientX - D.dx - r2.left), y: Math.round(e.clientY - D.dy - r2.top) }) } else it.a = Object.assign({}, it.a, { x, y }) });
  };
  layer.addEventListener("pointerup", dragEnd); layer.addEventListener("pointercancel", dragEnd);
  layer.addEventListener("mouseover", e => { const g = e.target.closest(".smn-g"); hl(g ? [...(layer._g || new Map()).keys()].find(x => anchorKey(x) === g.dataset.k) : null) });
  layer.addEventListener("mouseleave", () => hl(null));
  layer.addEventListener("keydown", e => { const b = e.target.closest && e.target.closest('[data-mn="tred"]'); if (b && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); act(b) } });
  let hlEl = null; function hl(el) { if (hlEl === el) return; if (hlEl) hlEl.classList.remove("smn-hl"); hlEl = el; if (el) el.classList.add("smn-hl") }

  /* вузький екран: помітки рядка — у вікні сайту (popOpen із site.js) */
  function popHtml() {
    const g = layer._g || groups(), L_ = (popA && g.get(popA)) || [], q = popA ? txt(popA).slice(0, 90) : "";
    const ed = draft && (!draft.id ? draftEl() === popA : L_.some(x => x.id === draft.id));
    return `<div class="smn-pop"><div class="smn-q">📌 ${esc(q)}${q.length >= 90 ? "…" : ""}</div>${L_.map(card).join("")}${ed && !draft.id ? edBox("", ROLE) : ""}${ed ? "" : `<button type="button" class="smn-b" data-mn="more">${esc(t().more)}</button>`}</div>`;
  }
  function popOpenFor(el, from) {
    if (!window.sitePop) return; if (popP) popClose();
    popA = el; const anc = from || el;
    popP = window.sitePop.open({ anchor: anc, label: t().title, html: popHtml(), onClose: () => { popP = null; popA = null; if (draft) { draft = null; render() } } });
    const c = popP.card; c.classList.add("smn-pc");
    c.addEventListener("click", e => { const b = e.target.closest("[data-mn]"); if (b) { e.preventDefault(); act(b) } });
    popBind();
  }
  function popBind() { if (!popP) return; const c = popP.card.querySelector(".sd-pop-in"); c.querySelectorAll("[data-tr]").forEach(b => { const it = view().find(x => x.id === b.dataset.tr); if (it) fillTr(b, it.t, it) }); wireEd(c) }
  function popRefresh() { if (!popP || !popA) return; if (!popA.isConnected) return popClose(); window.sitePop.set(popP, popHtml()); popBind() }
  function popClose() { if (popP && window.sitePop) { const P = popP; popP = null; window.sitePop.close(P) } popA = null }

  /* «＋» праворуч від рядка під курсором (миша) */
  let plusT = 0, plusEl = null;
  function plusAt(el) {
    const p = PG(); if (!el || !p || hidden || draft || pickOn) { plus.classList.remove("on"); plusEl = null; return }
    const r = p.getBoundingClientRect(), er = el.getBoundingClientRect(); if (R.clientWidth - r.right < 34) { plus.classList.remove("on"); return }
    const o = layer.getBoundingClientRect(); plusEl = el; plus.style.left = (r.right - o.left + 5) + "px"; plus.style.top = (er.top - o.top - 2) + "px"; plus.classList.add("on"); plus.title = t().plus; plus.setAttribute("aria-label", t().plus);
  }
  const targetOf = n => { const p = PG(); if (!p || !n || !n.closest || !p.contains(n) || n.closest("input,textarea,select,button,a,.sd-pop,.lx-float,.smn-layer")) return null;
    const inn = n.closest(INNER); if (inn && p.contains(inn) && innerOf((() => { let x = inn; while (x.parentElement !== p) x = x.parentElement; return x })()).includes(inn)) return inn;
    let x = n; while (x && x.parentElement !== p) x = x.parentElement; return x && TOP().includes(x) ? x : null };
  document.addEventListener("pointermove", e => {
    if (e.pointerType !== "mouse") return; if (e.target === plus) { clearTimeout(plusT); return }
    const el = targetOf(e.target); if (el) { clearTimeout(plusT); if (el !== plusEl) plusAt(el) } else { clearTimeout(plusT); plusT = setTimeout(() => plusAt(null), 500) } }, { passive: true });
  plus.addEventListener("click", () => { const el = plusEl, a = el && anchorOf(el); plusAt(null);
    if (a) { const er = el.getBoundingClientRect(), pr = PG().getBoundingClientRect(); a.x = Math.round(Math.min(er.width, pr.right - er.left) - 70); a.y = -6; startDraft(a) } });

  /* «＋ Нова помітка» → торкнутися рядка */
  function pickStart() { pickOn = true; R.classList.add("sd-mn-pick"); toast(t().pick, 6000) }
  function pickOff() { if (!pickOn) return; pickOn = false; R.classList.remove("sd-mn-pick"); toastOff() }
  document.addEventListener("click", e => {
    if (!pickOn) return; const el = targetOf(e.target) || (PG() && PG().contains(e.target) ? null : undefined);
    if (el === undefined) { if (!e.target.closest(".sitebar,.sd-pop,.smn-toast")) pickOff(); return }
    e.preventDefault(); e.stopPropagation(); if (!el) return; const a = anchorOf(el);
    if (a) { const er = el.getBoundingClientRect(); a.x = Math.round(e.clientX - er.left - 12); a.y = Math.round(e.clientY - er.top - 14);   // помітка — саме там, де клацнули
      if (hidden) { hidden = false; LS("sd_mn_hide", null) } startDraft(a) }
  }, true);
  document.addEventListener("keydown", e => { if (e.key === "Escape" && pickOn) pickOff() });

  /* ---------- повідомлення ---------- */
  let toastT = 0;
  function toast(s, ms) { let e = document.querySelector(".smn-toast"); if (!e) { e = document.createElement("div"); e.className = "smn-toast"; e.setAttribute("role", "status"); document.body.appendChild(e) }
    e.textContent = s; e.hidden = false; clearTimeout(toastT); toastT = setTimeout(toastOff, ms || 3500) }
  function toastOff() { const e = document.querySelector(".smn-toast"); if (e) e.hidden = true }

  /* ---------- меню (кнопка 📌 у шапці) ---------- */
  function status() {
    const tt = t(), live = [...NET.links.values()].filter(l => l.ok);
    if (ROLE === "t") { if (live.length) return tt.withS(live.map(l => l.who || tt.student).join(", ")); if (NET.st === "other") return tt.other; if (NET.st === "notmine") return tt.notMine; if (NET.mode === "meet") return tt.meetWait; return tt.hostAlone }
    if (live.length) return tt.withT;
    return { link: tt.link, verifying: tt.verifying, waitok: tt.waitOk, fake: tt.fake }[NET.st] || (NET.mode === "meet" ? tt.meetWait : tt.alone);
  }
  function menuHtml() {
    const tt = t(), n = view().length, acc = !!NICK();
    return `<div class="smn-m"><b class="smn-mt">📌 ${esc(tt.title)}${n ? ` · ${esc(tt.n(n))}` : ""}</b><div class="smn-st">${esc(status())}</div>
      <button type="button" class="smn-b pri" data-m="add">${esc(tt.add)}</button>
      ${EXS().length ? `<button type="button" class="smn-b" data-m="bd">${esc(tt.bdMenu)}</button>` : ""}${EXS().length && ROLE === "t" ? `<button type="button" class="smn-b" data-m="ai">${esc(tt.aiMenu)}</button><button type="button" class="smn-b" data-m="hw">${esc(tt.hwMenu)}</button>` : ""}
      ${n ? `<button type="button" class="smn-b" data-m="hide">${esc(hidden ? tt.show : tt.hide)}</button>` : `<div class="smn-st">${esc(FINE() ? tt.none : tt.noneTouch)}</div>`}
      <div class="smn-mr"><button type="button" class="smn-b" data-m="file">${esc(tt.file)}</button><button type="button" class="smn-b" data-m="share">${esc(tt.share)}</button></div>
      <div class="smn-shr" hidden></div>
      ${ROLE === "t" && tplN() ? `<div class="smn-st">${esc(tt.tpl(tplN()))}</div><button type="button" class="smn-b" data-m="tpl">${esc(sureId === "tpl" ? tt.sure : tt.tplDel)}</button>` : ""}
      ${ROLE === "t" ? "" : acc ? `<div class="smn-st ok">${esc(tt.inNotes)} <a href="${BASE}notes.html">${esc(tt.allNotes)}</a></div>` : `<div class="smn-st">${esc(tt.login)}</div><button type="button" class="smn-b" data-m="login">${esc(tt.loginB)}</button>`}
      <div class="smn-msg" role="status"></div></div>`;
  }
  const tplN = () => lessonPages().reduce((n, p) => n + itemsOf([KEY(p, "t")]).length, 0);   // заготовки викладача на всіх сторінках уроку
  let menuP = null;
  function menu(btn) {
    if (!window.sitePop) return; if (menuP) { const P = menuP; menuP = null; window.sitePop.close(P); return }
    menuP = window.sitePop.open({ anchor: btn, label: t().title, html: menuHtml(), onClose: () => { menuP = null } });
    menuP.card.classList.add("smn-pc"); menuBind();
  }
  function menuRefresh() { if (menuP) { window.sitePop.set(menuP, menuHtml()); menuBind() } }
  function menuBind() {
    const c = menuP.card, say = s => { const m = c.querySelector(".smn-msg"); if (m) m.textContent = s };
    c.querySelectorAll("[data-m]").forEach(b => b.onclick = async () => {
      const k = b.dataset.m;
      if (k === "add") { const P = menuP; menuP = null; window.sitePop.close(P); if (hidden) { hidden = false; LS("sd_mn_hide", null); render() } return pickStart() }
      if (k === "bd") { const P = menuP; menuP = null; window.sitePop.close(P); return bdNew() }
      if (k === "ai") { const P = menuP; menuP = null; window.sitePop.close(P); return aiNew() }
      if (k === "hw") { const P = menuP; menuP = null; window.sitePop.close(P); return hwNew() }
      if (k === "hide") { hidden = !hidden; LS("sd_mn_hide", hidden ? "1" : null); render(); return menuRefresh() }
      if (k === "tpl") {                                    // 05.12: прибрати заготовки уроку (sd_mn:<сторінка>|t) — без «видалено», у кого вони вже є, у тих лишаються
        if (sureId !== "tpl") { sureId = "tpl"; clearTimeout(sureT); sureT = setTimeout(() => { if (sureId === "tpl") { sureId = ""; menuRefresh() } }, 3500); return menuRefresh() }
        sureId = ""; lessonPages().forEach(p => LS(KEY(p, "t"), null)); render(); menuRefresh(); return say(t().tplGone) }
      if (k === "login") { const P = menuP; menuP = null; window.sitePop.close(P); return window.siteAcc && window.siteAcc.open("login") }
      if (k === "file") { b.disabled = true; const tx = await exportText(); download(tx); b.disabled = false; return say(t().saved) }
      if (k === "share") { const box = c.querySelector(".smn-shr"), tt = t(); box.hidden = false; box.innerHTML = `<i>…</i>`;
        const tx = await exportText(), url = location.origin + BP + LESSON, short = tx.length > 1700 ? tx.slice(0, 1700) + "…" : tx;
        box.innerHTML = `${navigator.share ? `<button type="button" class="smn-b" data-s="any">${esc(tt.shareAny)}</button>` : ""}<button type="button" class="smn-b" data-s="copy">${esc(tt.copy)}</button>
          <a class="smn-b" href="mailto:?subject=${encodeURIComponent(tt.head.replace(/^\S+\s/, "") + " · " + lessonTitle())}&body=${encodeURIComponent(short)}">${esc(tt.mail)}</a>
          <a class="smn-b" target="_blank" rel="noopener" href="https://t.me/share/url?url=${encodeURIComponent(url)}&text=${encodeURIComponent(short)}">Telegram</a>
          <a class="smn-b" target="_blank" rel="noopener" href="https://wa.me/?text=${encodeURIComponent(short)}">WhatsApp</a>`;
        box.querySelectorAll("[data-s]").forEach(x => x.onclick = async () => {
          if (x.dataset.s === "any") { try { await navigator.share({ title: tt.head.replace(/^\S+\s/, ""), text: tx }) } catch (e) { } return }
          say(await copy(tx) ? tt.copied : tt.noCopy) });
      }
    });
  }
  async function copy(s) { try { await navigator.clipboard.writeText(s); return true } catch (e) {
    const ta = document.createElement("textarea"); ta.value = s; ta.style.cssText = "position:fixed;opacity:0"; document.body.appendChild(ta); ta.select();
    let ok = false; try { ok = document.execCommand("copy") } catch (x) { } ta.remove(); return ok } }
  const lessonTitle = () => ((META && META.title) || (document.querySelector("h1") || {}).textContent || document.title || "").replace(/\s+/g, " ").trim();
  const partName = p => { const m = /part(\d+)\.html$/.exec(p); return m ? `${t().part} ${m[1]}` : p.replace(/^.*\//, "") };

  /* ---------- файл і «Переслати»: усі сторінки цього уроку ---------- */
  const metaC = {};                                        // meta.json інших уроків (для Sprich Meet: учень міг бути на кількох)
  const metaOf = les => les === LESSON ? Promise.resolve(META) : metaC[les] || (metaC[les] = fetch(BASE + les + "meta.json", { cache: "no-cache" }).then(r => r.ok ? r.json() : null).catch(() => null));
  const titleOf = async les => les === LESSON ? lessonTitle() : (((await metaOf(les)) || {}).title || les.replace(/^lessons\//, "").replace(/\/$/, ""));
  async function exportText(les) {
    les = les || LESSON; const tt = t(), mt = await metaOf(les);
    const out = [tt.head, (await titleOf(les)) + (mt && mt.level ? " · " + mt.level : ""), location.origin + BP + les, dmy(Date.now()), ""];
    for (const p of lessonPages(les)) {
      const keys = ROLE === "t" ? allKeys(p) : [KEY(p)], all = itemsOf(keys).sort((x, y) => x.a.i - y.a.i || x.a.j - y.a.j || x.at - y.at);
      const items = all.filter(x => !x.w), board = all.filter(x => x.w).sort((x, y) => x.a.i - y.a.i || x.py - y.py || x.px - y.px);
      if (!all.length) continue;
      out.push(`— ${partName(p)} —`); let last = "";
      for (const it of items) {
        const g = it.a.i + ":" + it.a.j; if (g !== last) { last = g; out.push(it.a.q ? `«${it.a.q}${it.a.q.length >= 90 ? "…" : ""}»` : `(${tt.whole})`) }
        const tr = it.r ? rLines(it).map(x => ["", x]) : await trOf(it.t, 9000);
        out.push(`  • ${whoOf(it)} (${hhmm(it.at)}): ${it.t.replace(/\n/g, "\n    ")}`); tr.forEach(([s, x]) => out.push(`    → ${tr.length > 1 && s ? s + " — " : ""}${x}`));
      }
      last = "";
      for (const it of board) {                            // 05.12: дошка вправи
        if (String(it.a.i) !== last) { last = String(it.a.i); out.push(`${tt.bdHead} · «${(it.a.q || "").slice(0, 60)}${(it.a.q || "").length > 60 ? "…" : ""}»`) }
        out.push("  " + it.t.replace(/\n/g, "\n  "));
      }
      out.push("");
    }
    return out.join("\n").replace(/\n{3,}/g, "\n\n") + "\n";
  }
  function download(s, addr) {
    const b = new Blob([s], { type: "text/plain;charset=utf-8" }), a = document.createElement("a");
    a.href = URL.createObjectURL(b); a.download = `${t().fileName} ${addr || ADDR || "urok"} ${new Date().toISOString().slice(0, 10)}.txt`;
    document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove() }, 800);
  }

  /* ---------- Нотатки учня (з входом): помітки — записи mn_<id> ключа notes ---------- */
  let mirT = 0; const mirP = new Set();
  function mirror(p) { if (ROLE !== "s" || !NICK() || !window.siteNotes || !window.siteNotes.push) return; mirP.add(p || PAGE); clearTimeout(mirT); mirT = setTimeout(doMirror, 2500) }
  async function doMirror() {
    if (ROLE !== "s" || !NICK()) return; const pages = [...mirP]; mirP.clear(); const upd = [];
    /* 05.12: у профіль ідуть і записи 🧑‍🏫 дошки (w:1), і ✨ AI-нотатки (w:2) — з місцем, кольором і відповіддю AI, щоб на уроці вони стали там само */
    for (const p of pages) for (const it of load(KEY(p)).items) { const tr = it.x || it.w ? [] : it.r ? rLines(it).map(x => ["", x]) : await trOf(it.t, 3000); upd.push([p, it, tr.map(x => x[1]).join(" · ")]) }
    const ti = {}; for (const p of pages) { const les = p.replace(/[^/]*$/, ""); if (!(les in ti)) ti[les] = await titleOf(les) }
    const src = p => (ti[p.replace(/[^/]*$/, "")] + " · " + partName(p)).slice(0, 90);
    return await window.siteNotes.push(o => upd.forEach(([p, it, tr]) => {
      const id = "mn_" + it.id, cur = o.items.find(n => n.id === id);
      if (it.x) { if (cur) o.items = o.items.filter(n => n.id !== id); if (!o.del.includes(id)) o.del.push(id); return }
      if (o.del.includes(id)) return;
      const n = { id, t: it.t, at: it.at, src: src(p), url: p, q: it.a.q, tr,
        mn: Object.assign({ p, a: it.a, by: it.by, dev: it.dev, who: it.who }, it.c != null ? { c: it.c } : {}, it.r ? { r: it.r } : {},
          it.w ? { w: it.w, px: it.px || 0, py: it.py || 0 } : {}, it.ai ? { ai: it.ai } : {}, it.hw ? { hw: it.hw } : {}, it.rp ? { rp: it.rp } : {}) };
      if (it.ed) n.ed = it.ed;
      if (!cur) o.items.push(n); else if (stamp(it) >= stamp(cur) && (cur.t !== n.t || cur.tr !== n.tr || JSON.stringify(cur.mn) !== JSON.stringify(n.mn))) Object.assign(cur, n);
    })).then(r => r !== false).catch(() => false);
  }
  function fromNotes() {                                   // зміни з розділу Нотатки (правка, видалення) → помітки сторінки
    if (ROLE !== "s" || !window.siteNotes) return; const o = window.siteNotes.get(); let ch = false;
    const mine_ = o.items.filter(n => n.mn && n.mn.p && n.mn.p.startsWith(LESSON));
    const byP = {}; mine_.forEach(n => { (byP[n.mn.p] = byP[n.mn.p] || []).push({ id: n.id.slice(3), by: n.mn.by, dev: n.mn.dev, who: n.mn.who, a: n.mn.a, t: n.t, at: n.at, ed: n.ed, c: n.mn.c, r: n.mn.r,
      w: n.mn.w, px: n.mn.px, py: n.mn.py, ai: n.mn.ai, hw: n.mn.hw, rp: n.mn.rp }) });
    Object.keys(byP).forEach(p => { if (mergeInto(KEY(p), byP[p]).ch) ch = true });
    /* видалив у Нотатках — зникає й з уроку; викладачеві йде лише видалення своїх (учнівських) записів, його власні в нього лишаються */
    (o.del || []).filter(id => /^mn_/.test(id)).forEach(id => { lessonPages().forEach(p => { const st = load(KEY(p)), x = st.items.find(y => y.id === id.slice(3));
      if (x && !x.x) { x.x = 1; x.ed = Date.now(); store(KEY(p), st); ch = true; if (x.by === "s") send({ op: "up", p, it: x }) } }) });
    if (ch) render();
  }

  /* ---------- зміни → показ, збереження, учню / викладачу ---------- */
  function changed(p) { if (p === PAGE) render(); else badge(); mirror(p); menuRefresh() }
  function send(m) {
    if (ROLE === "s") { m.dev = DEV; m.who = NICK() }
    NET.links.forEach(l => { if (l.ok) l.send(m) });
  }
  function sendAll(l, p, re) {
    const items = ROLE === "t" ? itemsOf([KEY(p, "t")].concat(l.skey ? [KEY(p, l.skey)] : []), true) : itemsOf([KEY(p)], true);
    const m = { op: "all", p, items, re: re ? 1 : 0 }; if (ROLE === "s") { m.dev = DEV; m.who = NICK() }
    l.send(m);
    if (BD.ed) l.send(liveMsg(BD.ed));
    if (!re) iaLink(l);
  }
  /* 07.12: інтерактив сторінки уроку (interact.py навичок уроку, window.__ia v2) — разом із викладачем: пари, вибір, рамка слів, кирпичики, лото.
     Зміна → {op: "ia", p, x: {вправа: {s, d}}}; щойно зв'язок є — викладач питає {op: "ia", q: 1}, учень віддає все {op: "ia", full}.
     Усе цілком приймає лише викладач (два учні не затирають один одного); у викладача з учнем — без запису в його браузер (mem). */
  const IA = () => window.__ia && window.__ia.v >= 2 && window.__ia.ready ? window.__ia : null;
  function iaMsg(m) { m.p = PAGE; if (ROLE === "s") { m.dev = DEV; m.who = NICK() } return m }
  function iaLink(l) { if (l && l.ok) try { document.dispatchEvent(new CustomEvent("gm:link", { detail: { role: ROLE } })) } catch (e) { }
    const ia = IA(); if (!ia || !l || !l.ok) return;
    if (ROLE === "t") l.send(iaMsg({ op: "ia", q: 1 })); else l.send(iaMsg({ op: "ia", full: ia.full() })) }
  function iaRecv(m, l) {
    const ia = IA(); if (!ia || m.p !== PAGE) return;
    if (m.q) { if (ROLE !== "t") l.send(iaMsg({ op: "ia", full: ia.full() })); return }
    if (m.full && typeof m.full === "object") { if (ROLE === "t") { ia.mem(true); ia.setAll(m.full) } return }
    if (m.x && typeof m.x === "object") { if (ROLE === "t") ia.mem(true); ia.patch(m.x); try { document.dispatchEvent(new CustomEvent("ia:peer")) } catch (e) { } }      // 19.12: собеседник отвечает — play.js снимает ограничение «Далі»
  }
  document.addEventListener("ia:change", e => { const x = e.detail && e.detail.x; if (x && NET.links.size) send({ op: "ia", p: PAGE, x }) });
  document.addEventListener("ia:ready", () => NET.links.forEach(l => iaLink(l)));
  /* 12.12: 🎮 игровой режим и 🎤 ответ голосом (play.js, HANDOFF §71–72) — тем же каналом: {op: "gm", st | va | q}.
     play.js шлёт событие document «gm:send» {…}, получает «gm:recv» {…, role}; при связи — «gm:link» {role} (преподаватель спрашивает состояние ученика). */
  document.addEventListener("gm:send", e => { const d = e.detail; if (d && typeof d === "object" && NET.links.size) send(Object.assign({ op: "gm", p: PAGE }, d)) });
  function gmRecv(m) { if (m.p !== PAGE) return; try { document.dispatchEvent(new CustomEvent("gm:recv", { detail: Object.assign({}, m, { role: ROLE }) })) } catch (e) { } }
  const skeyOf = (dev, who) => who ? "n:" + who.toLowerCase().replace(/[^\wа-яёіїєґ.-]/gi, "_").slice(0, 30) : dev ? "d:" + dev : "";
  function recv(m, l) {
    if (!m || typeof m !== "object" || typeof m.p !== "string" || m.p.length > 200 || !/^lessons\/[\w.-]+\/[\w.-]*$/.test(m.p)) return;
    let k = KEY(m.p), allow = null;
    if (ROLE === "t") {
      const dev = clip(m.dev, 20).replace(/[^\w-]/g, ""), who = clip(m.who, 30);
      const sk = dev || who ? skeyOf(dev, who) : "";
      if (sk && sk !== l.skey) { if (/^m:/.test(l.skey || "")) adopt(l.skey, sk);
        l.skey = sk; l.who = who; l.dev = dev; if (l.id === "meet") SS("sd_mn_mskey", JSON.stringify({ sk, who, dev, cid: l.cid || "" })); if (m.p === PAGE) render(); menuRefresh() }
      if (!l.skey) return; k = KEY(m.p, l.skey);
      const ownT = new Set(itemsOf(allKeys(m.p), true).filter(x => x.by === "t").map(x => x.id));
      allow = x => x.by === "s" || ownT.has(x.id);                                 // від учня — лише його помітки (і відлуння наших)
    }
    if (m.op === "live") return liveRecv(m);
    if (m.op === "ia") return iaRecv(m, l);
    if (m.op === "gm") return gmRecv(m);                                       // 05.12: дошка — те, що співрозмовник пише зараз
    if (m.op === "up") mergeInto(k, [m.it], allow);
    else if (m.op === "all") {
      const before = JSON.stringify(load(k).items.map(x => x.id + stamp(x)));
      mergeInto(k, m.items, allow);
      const mineNow = ROLE === "t" ? itemsOf([KEY(m.p, "t"), k], true) : itemsOf([k], true), theirs = new Map((m.items || []).map(x => [x && x.id, x]));
      if (!m.re && mineNow.some(x => { const y = theirs.get(x.id); return !y || stamp(y) < stamp(x) })) sendAll(l, m.p, true);
      if (before === JSON.stringify(load(k).items.map(x => x.id + stamp(x)))) return;
    } else return;
    changed(m.p);
  }

  /* ---------- 1) у Sprich Meet: канал дзвінка ---------- */
  const bus = () => { try { return window.parent !== window && window.parent.sdMeetBus ? window.parent.sdMeetBus : null } catch (e) { return null } };
  /* 05.12: учень дзвінка у викладача — лише з цього самого дзвінка (cid: кімната + учень, meet.js ?v=17); інакше тимчасовий ключ дзвінка m:<…>,
     а не заготовки |t і не учень з попереднього уроку в цій вкладці. Щойно учень назвався — помітки з m:<…> переходять до нього (adopt). */
  function meetKey() {
    const B = bus(); let cid = ""; try { cid = B && B.cid ? String(B.cid() || "").slice(0, 200) : "" } catch (e) { }
    const r0 = jp(SS("sd_mn_mskey"), {});
    if (cid && r0.cid === cid && r0.sk) return { sk: r0.sk, who: r0.who || "", dev: r0.dev || "", cid };
    return { sk: "m:" + fnv("call|" + (cid || DEV + Date.now())), who: "", dev: "", cid };
  }
  function adopt(from, to) {
    let ks = []; try { ks = Object.keys(localStorage).filter(k => k.startsWith("sd_mn:") && k.endsWith("|" + from)) } catch (e) { }
    ks.forEach(k => { const p = k.slice(6, k.length - from.length - 1); mergeInto(KEY(p, to), load(k).items); LS(k, null) });
  }
  function meetLink(on) {
    const B = bus(); if (!B) return;
    const r = B.role && B.role(); if (r === "t" && ROLE !== "t") { ROLE = "t"; render() }
    const was = NET.links.get("meet");
    if (on && !was) { const r0 = ROLE === "t" ? meetKey() : {};
      const l = { id: "meet", ok: true, skey: r0.sk || "", who: r0.who || "", dev: r0.dev || "", cid: r0.cid || "", send: m => B.send(m) }; NET.links.set("meet", l); sendAll(l, PAGE); if (!SS("sd_mn_mtold")) { SS("sd_mn_mtold", "1"); toast(ROLE === "t" ? t().joined(l.who) : t().linked) } }
    else if (!on && was) { NET.links.delete("meet") }
    else return;
    render(); menuRefresh();
  }
  function inbox() {                                       // що прийшло, поки рамка була на іншій сторінці
    const q = jp(LS("sd_mn_inbox"), []); if (!q.length) return; LS("sd_mn_inbox", null);
    const r0 = ROLE === "t" ? meetKey() : {}, l = NET.links.get("meet") || { id: "meet", ok: false, skey: r0.sk || "", cid: r0.cid || "", send: () => { } };
    q.forEach(m => { if (m && m.op !== "live") recv(m, l) });
  }

  /* ---------- 2) без відео: PeerJS напряму ---------- */
  const PFX = "sprichdeutsch-ln-", TID = () => PFX + fnv("sprich|" + LESSON) + "-t";
  const STUN = [{ urls: ["stun:stun.cloudflare.com:3478", "stun:stun.l.google.com:19302"] }];
  function peerOpts() {
    const o = { config: { iceServers: NET.ice || STUN }, debug: 0 }, srv = LS("sd_meet_srv");      // sd_meet_srv — лише для перевірки (свій сервер PeerJS host:port)
    if (srv && /^[\w.-]+:\d+$/.test(srv)) { const [h, p] = srv.split(":"); Object.assign(o, { host: h, port: +p, path: "/", secure: location.protocol === "https:" && !/^(localhost|127\.)/.test(h) }) }
    return o;
  }
  let pjs = null;
  const loadPeer = () => pjs || (pjs = new Promise((res, rej) => { if (window.Peer) return res(); const s = document.createElement("script"); s.src = BASE + "lib/peerjs/peerjs.min.js?v=1.5.5";
    s.onload = () => window.Peer ? res() : rej(new Error("peer")); s.onerror = () => { pjs = null; rej(new Error("peer")) }; document.head.appendChild(s) }));
  const enc = s => new TextEncoder().encode(s), b64 = buf => btoa(String.fromCharCode(...new Uint8Array(buf))), unb64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
  const fpOf = d => { const m = d && d.sdp && d.sdp.match(/a=fingerprint:\S+ ([0-9A-Fa-f:]+)/); return m ? m[1].toUpperCase() : "" };
  const setIce = ice => { if (!Array.isArray(ice) || !ice.length) return; NET.ice = STUN.concat(ice); try { if (NET.peer) NET.peer.options.config = Object.assign({}, NET.peer.options.config, { iceServers: NET.ice }) } catch (e) { } };
  async function getJ(q, ms) { const ac = new AbortController(), tm = setTimeout(() => ac.abort(), ms || 8000); try { return await (await fetch(EP + q, { signal: ac.signal })).json() } finally { clearTimeout(tm) } }
  async function lnInfo() {                               // ключ компьютера викладача і TURN (Code.gs v18); старий сервер — {status: pending}
    const c = jp(SS("sd_mn_ln"), null); if (c && c.exp > Date.now()) return c;
    const r = await getJ("?ln=1").catch(() => null), o = { key: r && r.key && r.key.x ? r.key : null, ice: r && r.ice || null, exp: Date.now() + (r ? 1800e3 : 60e3) };
    SS("sd_mn_ln", JSON.stringify(o)); return o;
  }
  /* викладач = учётка MEET_HOST на своєму комп'ютері (ключ у IndexedDB «sprich-meet», як у meet.js) */
  function idb(mode, fn) { return new Promise((res, rej) => { const r = indexedDB.open("sprich-meet", 1);
    r.onupgradeneeded = () => r.result.createObjectStore("k"); r.onerror = () => rej(r.error);
    r.onsuccess = () => { const tx = r.result.transaction("k", mode), q = fn(tx.objectStore("k")); q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error) } }) }
  async function devKey() {
    let k = await idb("readonly", st => st.get("host")).catch(() => null); if (k && k.priv && k.jwk) return k;
    const kp = await crypto.subtle.generateKey({ name: "ECDSA", namedCurve: "P-256" }, false, ["sign", "verify"]), j = await crypto.subtle.exportKey("jwk", kp.publicKey);
    k = { priv: kp.privateKey, jwk: { kty: "EC", crv: "P-256", x: j.x, y: j.y } }; await idb("readwrite", st => st.put(k, "host")); return k;
  }
  async function hostCheck() {                            // "t" — викладач на своєму комп'ютері, "x" — викладач на чужому, "" — ні
    const A = window.siteAcc, a = A && A.get(); if (!a) return "";
    const c = jp(SS("sd_mn_host"), null); if (c && c.n === a.nick) return c.r;
    let r = "";
    try { const h = await A.call({ type: "meet", act: "host", tok: a.tok, code: "x" });
      if (h && h.ok) { const k = await devKey(); if (SS("sd_meet_mine") === k.jwk.x) r = "t";
        else { const q = await A.call({ type: "meet", act: "key", tok: a.tok, jwk: k.jwk }); r = q && q.ok && q.mine ? "t" : "x"; if (r === "t") SS("sd_meet_mine", k.jwk.x) } } }
    catch (e) { return "" }
    SS("sd_mn_host", JSON.stringify({ n: a.nick, r })); return r;
  }
  const okDevs = () => { const o = jp(LS("sd_mn_ok"), {}), now = Date.now(); Object.keys(o).forEach(k => { if (!(o[k] > now)) delete o[k] }); return o };
  const allowDev = d => { const o = okDevs(); o[d] = Date.now() + 6 * 3600e3; LS("sd_mn_ok", JSON.stringify(o)) };
  let hb = 0;
  async function beat() {                                  // викладач «на уроці» — сервер видає учням TURN (v18); відповідь — TURN і для нас
    clearTimeout(hb); hb = setTimeout(beat, 5 * 60e3); if (document.hidden) return;
    const A = window.siteAcc, a = A && A.get(); if (!a) return;
    const r = await A.call({ type: "meet", act: "lnlive", tok: a.tok }).catch(() => null); if (r && r.ok) setIce(r.ice);
  }
  async function hostStart() {
    NET.mode = "peer"; await loadPeer();
    if (NET.peer) try { NET.peer.destroy() } catch (e) { }
    const p = NET.peer = new window.Peer(TID(), peerOpts());
    p.on("open", () => { NET.other = 0; if (NET.st === "other") { NET.st = ""; menuRefresh() } });
    p.on("connection", d => hostConn(d));
    p.on("disconnected", () => setTimeout(() => { try { if (p === NET.peer && p.disconnected && !p.destroyed) p.reconnect() } catch (e) { } }, 2000));
    p.on("error", e => { if (p !== NET.peer) return; const ty = e && e.type;
      if (ty === "unavailable-id") { NET.other++; if (NET.other > 4) { NET.st = "other"; menuRefresh() } try { p.destroy() } catch (x) { } NET.peer = null; setTimeout(hostStart, NET.other > 4 ? 8000 : 2500); return }
      if (/network|server-error|socket-error|socket-closed/.test(ty || "")) { try { p.destroy() } catch (x) { } NET.peer = null; setTimeout(hostStart, 5000) } });
  }
  function hostConn(d) {
    const l = { id: d.peer + ":" + d.connectionId, d, ok: false, dev: "", who: "", skey: "", send: m => { try { if (d.open) d.send(m) } catch (e) { } } };
    d.on("data", m => {
      if (!m || typeof m !== "object") return;
      if (m.op === "chal") return hostSign(l, String(m.n || "").slice(0, 64));
      if (m.op === "hi") { if (l.dev) return; l.dev = clip(m.dev, 20).replace(/[^\w-]/g, "") || "x"; l.who = clip(m.who, 30); l.skey = skeyOf(l.dev, l.who);
        return okDevs()[l.dev] ? admit(l) : knock(l) }
      if (l.ok) recv(m, l);
    });
    d.on("close", () => { knockDrop(l); if (NET.links.get(l.id) === l) { NET.links.delete(l.id); NET.gone[l.dev] = Date.now(); render(); menuRefresh();
      setTimeout(() => { if (![...NET.links.values()].some(o => o.dev === l.dev)) toast(t().left) }, 6000) } });
    d.on("error", () => { });
  }
  async function hostSign(l, n, tries) {
    const fd = fpOf(l.d.peerConnection && l.d.peerConnection.localDescription);
    if (!fd) { if ((tries || 0) < 20) setTimeout(() => hostSign(l, n, (tries || 0) + 1), 400); return }
    try { const k = await devKey(), s = await crypto.subtle.sign({ name: "ECDSA", hash: "SHA-256" }, k.priv, enc(["ln", LESSON, n, fd].join("|"))); l.send({ op: "sig", n, fd, s: b64(s) }) } catch (e) { }
  }
  function admit(l) {
    knockDrop(l); allowDev(l.dev); l.ok = true;
    NET.links.forEach((o, k) => { if (o !== l && o.dev === l.dev) { NET.links.delete(k); try { o.d.close() } catch (e) { } } });   // той самий пристрій перепідключився
    NET.links.set(l.id, l); l.send({ op: "ok" }); sendAll(l, PAGE); if (!(Date.now() - (NET.gone[l.dev] || 0) < 10000)) toast(t().joined(l.who)); render(); menuRefresh();
  }
  function knock(l) {
    NET.pend.push(l); const k = document.createElement("div"); k.className = "smn-knock"; k.dataset.id = l.id; k.setAttribute("role", "alertdialog");
    k.innerHTML = `<span>📌 ${esc(t().knock(l.who))}</span><div class="smn-row"><button type="button" class="smn-b pri" data-k="1">${esc(t().letIn)}</button><button type="button" class="smn-b" data-k="0">${esc(t().no)}</button></div>`;
    let box = document.querySelector(".smn-knocks"); if (!box) { box = document.createElement("div"); box.className = "smn-knocks"; document.body.appendChild(box) } box.appendChild(k);
    k.onclick = e => { const b = e.target.closest("[data-k]"); if (!b) return; if (b.dataset.k === "1") admit(l); else { knockDrop(l); try { l.send({ op: "no" }); setTimeout(() => l.d.close(), 300) } catch (x) { } } };
  }
  function knockDrop(l) { NET.pend = NET.pend.filter(x => x !== l); document.querySelectorAll(".smn-knock").forEach(k => { if (k.dataset.id === l.id) k.remove() }) }

  /* учень: дзвонить викладачу цього уроку; немає — пробує ще (8 с перші 3 хв, потім 20 с; вкладка схована — чекає) */
  const T0 = Date.now(); let pt = 0;
  const gap = () => Date.now() - T0 < 180e3 ? 8000 : 20000;
  async function studStart() {
    NET.mode = "peer"; await loadPeer();
    if (NET.peer) try { NET.peer.destroy() } catch (e) { }
    const p = NET.peer = new window.Peer(PFX + fnv("sprich|" + LESSON) + "-s-" + DEV + rnd(3), peerOpts());
    p.on("open", () => probe());
    p.on("disconnected", () => setTimeout(() => { try { if (p === NET.peer && p.disconnected && !p.destroyed) p.reconnect() } catch (e) { } }, 2000));
    p.on("error", e => { if (p !== NET.peer) return; const ty = e && e.type;
      if (ty === "peer-unavailable") { dropConn(); if (NET.st !== "fake") NET.st = ""; menuRefresh(); clearTimeout(pt); pt = setTimeout(probe, gap()); return }
      if (/network|server-error|socket-error|socket-closed|unavailable-id/.test(ty || "")) { dropConn(); try { p.destroy() } catch (x) { } NET.peer = null; setTimeout(studStart, 6000) } });
  }
  function dropConn() { const c = NET.conn; NET.conn = null; if (c) try { c.close() } catch (e) { } if (NET.links.delete("t")) { render(); menuRefresh() } }
  function probe() {
    clearTimeout(pt); const p = NET.peer; if (!p || p.destroyed) return;
    if (p.disconnected || document.hidden || NET.st === "fake") { pt = setTimeout(probe, 4000); return }
    if (NET.conn) return;
    const d = NET.conn = p.connect(TID(), { reliable: true }); if (!d) { pt = setTimeout(probe, gap()); return }
    const s = { d, ok: false, ver: false, n: "", q: [] }; d._s = s;
    d.on("open", () => studOpen(d));
    d.on("data", m => studData(d, m));
    d.on("close", () => { if (NET.conn !== d) return; NET.conn = null; const was = NET.links.delete("t"); if (NET.st !== "fake") NET.st = ""; render(); menuRefresh(); clearTimeout(pt); pt = setTimeout(probe, was ? 1500 : gap()) });
    d.on("error", () => { });
    pt = setTimeout(async () => { if (NET.conn !== d || d.open) return;            // викладач є, а з'єднання не встановлюється — пробуємо через TURN
      const i = await lnInfo().catch(() => null); if (i && i.ice) setIce(i.ice); dropConn(); probe() }, 14000);
  }
  async function studOpen(d) {
    if (NET.conn !== d) return; clearTimeout(pt); const s = d._s; NET.st = "verifying"; menuRefresh();
    try { d.send({ op: "hi", dev: DEV, who: NICK() }) } catch (e) { }
    const i = await lnInfo().catch(() => ({})); if (i && i.ice) setIce(i.ice);
    s.key = i && i.key ? await crypto.subtle.importKey("jwk", Object.assign({ ext: true }, i.key), { name: "ECDSA", namedCurve: "P-256" }, false, ["verify"]).catch(() => null) : null;
    if (!s.key) return studTrusted(d);                     // ключа на сервері немає (старий Code.gs) — перевіряти нічим, як у Meet
    s.n = rnd(16); try { d.send({ op: "chal", n: s.n }) } catch (e) { }
    s.vt = setTimeout(() => { if (!s.ver) studFake(d) }, 15000);
  }
  async function studData(d, m) {
    const s = d._s; if (NET.conn !== d || !m || typeof m !== "object") return;
    if (m.op === "sig") { if (!s.n || m.n !== s.n || s.ver) return; let ok = false;
      try { ok = m.fd === fpOf(d.peerConnection.remoteDescription) && await crypto.subtle.verify({ name: "ECDSA", hash: "SHA-256" }, s.key, unb64(m.s), enc(["ln", LESSON, m.n, m.fd].join("|"))) } catch (e) { ok = false }
      return ok ? studTrusted(d) : studFake(d) }
    if (m.op === "no") { NET.st = "alone"; dropConn(); clearTimeout(pt); pt = setTimeout(probe, 600e3); return menuRefresh() }
    if (!s.ver) { if (s.q.length < 60) s.q.push(m); return }
    if (m.op === "ok") return studOk(d);
    const l = NET.links.get("t"); if (l) recv(m, l);
  }
  function studTrusted(d) { const s = d._s; clearTimeout(s.vt); s.ver = true; NET.st = "waitok"; menuRefresh(); const q = s.q; s.q = []; q.forEach(m => studData(d, m)) }
  function studOk(d) {
    const s = d._s; if (s.ok) return; s.ok = true; NET.st = "";
    const l = { id: "t", ok: true, skey: "", send: m => { try { if (d.open) d.send(m) } catch (e) { } } }; NET.links.set("t", l);
    sendAll(l, PAGE); toast(t().linked); render(); menuRefresh();
  }
  function studFake(d) { NET.st = "fake"; dropConn(); toast(t().fake, 6000); menuRefresh(); clearTimeout(pt); pt = setTimeout(() => { NET.st = ""; probe() }, 120e3) }
  document.addEventListener("visibilitychange", () => { if (!document.hidden && NET.mode === "peer" && ROLE === "s" && !NET.conn) { clearTimeout(pt); probe() } if (!document.hidden && ROLE === "t" && NET.mode === "peer") beat() });
  addEventListener("pagehide", () => { try { NET.links.forEach(l => l.d && l.d.close()); if (NET.peer) NET.peer.destroy() } catch (e) { } });

  async function netStart() {
    if (bus()) { NET.mode = "meet"; const B = bus(); if (B.role && B.role() === "t") ROLE = "t"; inbox(); render(); if (B.ok()) meetLink(true); return }
    if (!window.RTCPeerConnection) return;
    const h = await hostCheck();
    if (h === "t") { ROLE = "t"; render(); beat(); return hostStart().catch(() => { }) }
    if (h === "x") { ROLE = "t"; NET.st = "notmine"; render(); return }
    studStart().catch(() => { });
  }

  /* =================== 🧊 17.12 (просьба преподавателя): помітки й дошка вкладаються у значки на зовнішньому примарному колі ===================
     У крузі (play.js) помітка, запис дошки чи ✨ AI через хвилину після останньої правки акуратно «складається» в круглий значок на зовнішньому
     напівпрозорому колі (між меню сайту й краєм екрана). У значку — картинка-емодзі, що коротко показує, про що підказка (своя емодзі в тексті →
     слово уроку з емодзі пункту → тема: відмінок, час, множина, ціна, їжа… → перша літера), під ним — головне слово; маленька позначка — що це (📌, 🧑‍🏫, ✨).
     Значки лишаються в уроці (усі частини уроку; інші вправи й частини — блідіше): викладач бачить їх лише разом із тим самим учнем
     (сховище sd_mn:<сторінка>|<учень>), учень — у своєму (і в профілі, якщо увійшов). Наведення — підказка повністю з перекладом;
     натиск — розгорнути картку ще на хвилину (інша вправа — перейти до неї). Перевірка ДЗ (w:3) не складається.
     В учня слова підказки (рядки мовою уроку: «Wort — переклад», короткі вирази, слова уроку з речень) самі, без питань ідуть у Кошик і в тренажер
     (site.js window.siteBkAuto) — один раз на помітку (sd_mn_bk). */
  const FOLD = 60000, IC_FROM = Date.parse("2026-12-17T00:00:00+02:00");
  const UNF = new Map();                                   // id → до якого часу розгорнута (натиснули значок)
  const foldOk = it => !!it && !it.x && it.w !== 3 && !!(String(it.t || "").trim() || it.ai);
  const foldAt = it => (it.ed || it.at || 0) + FOLD;
  /* 19.12 (вечір, просьба преподавателя): після Enter — напівпрозорим написом угорі внутрішнього кола (між верхнім краєм вікон відео й верхом кола, не на ободку);
     через хвилину — на ободок зовнішнього кола (по боках). Не влазить угорі — одразу на ободок (CAPOUT) */
  const CAPOUT = new Set();
  const folded = it => foldOk(it) && (Date.now() >= foldAt(it) || CAPOUT.has(it.id)) && !((UNF.get(it.id) || 0) > Date.now()) && !(draft && draft.id === it.id) && !(BD.ed && BD.ed.id === it.id) && !BD.gh.has(it.id);
  /* 18.12 (просьба преподавателя): свежая помітка / запис дошки (ще не минула хвилина, не редагується, не розгорнута) — не карткою, а написом
     м'яким («трохи розмитим») рукописним шрифтом по краю внутрішнього кола; через хвилину — тим самим шрифтом по ободку зовнішнього кола (замість значка) і лишається там. */
  const rimIn = it => foldOk(it) && !folded(it) && !((UNF.get(it.id) || 0) > Date.now()) && !(draft && draft.id === it.id) && !(BD.ed && BD.ed.id === it.id) && !BD.gh.has(it.id);
  const icL = document.createElement("div"); icL.className = "smn-icl"; icL.setAttribute("aria-label", "📌");
  const icPop = document.createElement("div"); icPop.className = "smn-icpop"; icPop.hidden = true; icPop.setAttribute("role", "tooltip");
  const IT = () => L() === "ru" ? { note: "Пометка", board: "Доска", ai: "AI", open: "Нажми — развернуть", go: "Нажми — к упражнению", part: n => `Часть ${n}`, ex: n => `упр. ${n}`,
      bk: n => `🧺 +${n} — в Корзинку и тренажёр` }
    : { note: "Помітка", board: "Дошка", ai: "AI", open: "Натисни — розгорнути", go: "Натисни — до вправи", part: n => `Частина ${n}`, ex: n => `впр. ${n}`, bk: n => `🧺 +${n} — у Кошик і тренажер` };
  /* картинка підказки: емодзі */
  const EMO_RE = /\p{Extended_Pictographic}(?:\uFE0F|\u200D\p{Extended_Pictographic}|[\u{1F3FB}-\u{1F3FF}])*/u;
  const KW = [
    [/akkusativ|accusative|винит|знахідн/, "🎯"], [/dativ|dative|дател|давальн/, "🎁"], [/genitiv|genitive|родител|родов/, "🔗"], [/nominativ|nominative|именит|називн/, "🧍"],
    [/kasus|падеж|відмінок|відмінк/, "🧩"], [/artikel|article|артикл/, "🏷️"],
    [/plusquam|past perfect|perfekt|present perfect|partizip/, "⏮️"], [/präteritum|prateritum|past simple|прошедш|минул/, "📜"], [/futur|future|будущ|майбутн/, "🔮"],
    [/präsens|prasens|present simple|настоящ|теперішн/, "▶️"], [/konjunktiv|conditional|würde|would|условн|умовн/, "💭"], [/imperativ|imperative|повелит|наказов/, "📣"],
    [/passiv|passive|пассив|пасив/, "🔄"], [/modal|können|müssen|dürfen|sollen|wollen|модальн/, "🔑"], [/trennbar|phrasal|отделяем|відокремлюв|приставк|префікс/, "✂️"],
    [/reflexiv|reflexive|возвратн|зворотн|\bsich\b/, "🪞"], [/plural|множеств|множин|мн\. ?ч/, "👥"],
    [/komparativ|superlativ|comparative|superlative|сравнит|порівнян|превосход|найвищ/, "📏"], [/negation|отрицан|заперечен|\bnicht\b|\bkein/, "🚫"],
    [/wortstellung|word order|порядок слов|порядок/, "🔀"], [/nebensatz|придаточн|підрядн|\bweil\b|\bdass\b|\bbecause\b/, "🧷"], [/präposition|preposition|предлог|прийменник/, "📍"],
    [/adjektiv|adjective|прилагат|прикметник|endung|окончан|закінчен/, "🎨"], [/pronomen|pronoun|местоим|займенник/, "👉"],
    [/aussprache|pronunciation|произнош|вимов|ударени|наголос/, "🗣️"], [/schreib|spelling|орфограф|правопис|с большой|з великої/, "✍️"], [/frage|question|вопрос|питанн/, "❓"],
    [/fehler|mistake|ошибк|помилк|\bfalsch\b|wrong/, "⚠️"], [/regel|rule|правил/, "📐"], [/beispiel|example|пример|приклад|z\. ?b\./, "💡"],
    [/synonym|синоним|синонім/, "🔁"], [/antonym|антоним|антонім|gegenteil|opposite/, "↔️"], [/redewendung|idiom|выражени|вираз|фразеол/, "💬"],
    [/uhr\b|uhrzeit|o'clock|время|годин|часу/, "🕒"], [/datum|monat|wochentag|\bdate\b|month|weekday|дата|месяц|місяц|день недел|день тижн/, "📅"],
    [/zahl|number|числ|цифр/, "🔢"], [/preis|euro|geld|price|money|cost|цена|цін|деньг|грош|€|\$/, "💶"],
    [/kaffee|coffee|\btee\b|\btea\b|getränk|drink|напит|напо/, "☕"], [/essen|lebensmittel|food|kochen|cook|еда|їжа|блюд|страв/, "🍽️"],
    [/wohnung|zimmer|haus\b|miete|home|house|apartment|room|квартир|комнат|кімнат|дом\b|будинок/, "🏠"], [/arbeit|beruf|büro|\bjob\b|work|office|работ|робот|офіс|офис/, "💼"],
    [/arzt|krank|schmerz|apotheke|doctor|ill|pain|врач|лікар|боль|біль|аптек/, "🩺"], [/schule|kurs|lernen|school|learn|lesson|учеб|навчан|урок/, "📚"],
    [/reise|urlaub|travel|trip|holiday|путеше|подорож|отпуск|відпуст/, "🧳"], [/bahn|\bzug\b|bus\b|train|ticket|поезд|потяг|билет|квиток/, "🚆"],
    [/wetter|regen|sonne|weather|rain|погод|дожд|дощ/, "🌦️"], [/familie|family|семь|сім'|родствен|родич/, "👨‍👩‍👧"],
    [/einkauf|kaufen|laden|supermarkt|shop|buy|покуп|магазин|купит|купува/, "🛒"], [/telefon|anruf|phone|call|звон|дзвін|дзвон/, "📞"],
    [/brief|e-?mail|\bmail\b|letter|письм|лист\b/, "✉️"], [/auto\b|verkehr|\bcar\b|traffic|машин|авто/, "🚗"], [/freund|friend|друг|друз/, "🤝"],
    [/gefühl|feeling|emotion|чувств|почутт|емоці|эмоци/, "💛"], [/sport|fußball|football|спорт/, "⚽"], [/musik|music|музык|музик/, "🎵"],
    [/kleid|kleidung|hose|clothes|shirt|одежд|одяг/, "👕"], [/tier|hund|katze|animal|\bdog\b|\bcat\b|животн|тварин/, "🐾"],
    [/stadt|straße|city|street|город|місто|вулиц|улиц/, "🏙️"], [/übersetz|translat|перевод|переклад/, "🌐"], [/verb|глагол|дієсл/, "⚙️"]
  ];
  const LKE = new Map(); let lkeAt = 0;                    // слово уроку → емодзі пункту, де воно стоїть
  async function lkEmoji() {
    if (Date.now() - lkeAt < 60000) return LKE; lkeAt = Date.now();
    try { const I = window.siteLkInfo ? await window.siteLkInfo().catch(() => null) : null; if (!I || !I.list) return LKE;
      document.querySelectorAll(".page .emo").forEach(e => { const it = e.closest("p,li,tr,.match>div"); if (!it) return; const em = (e.textContent.match(EMO_RE) || [])[0]; if (!em) return; const s = txt(it);
        I.list.forEach(x => { const w = String(window.siteLkShow ? window.siteLkShow(x.w) : x.w); const k = w.toLowerCase(); if (LKE.has(k)) return;
          try { if ((s.match(/[A-Za-zÄÖÜäöüß'’-]+/g) || []).some(t => window.siteLkHit && window.siteLkHit(t, x, s))) LKE.set(k, em) } catch (er) { } }) }) } catch (e) { }
    return LKE;
  }
  const STOPW = /^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|eines|und|oder|aber|mit|von|zu|zum|zur|im|in|an|am|auf|für|ist|sind|bin|bist|hat|habe|haben|ich|du|er|sie|es|wir|ihr|nicht|the|a|an|and|or|of|to|in|on|at|is|are|be|it|i|you|he|she|we|they|for|with|not)$/i;
  const LAT = /[A-Za-zÄÖÜäöüß]/, CYR = /[А-Яа-яЁёІіЇїЄєҐґ]/;
  const GLAB = /^(akkusativ|dativ|genitiv|nominativ|kasus|perfekt|präteritum|plusquamperfekt|futur|präsens|plural|singular|artikel|verb|verben|nomen|adjektiv|adverb|präposition|präpositionen|konjunktiv|imperativ|passiv|infinitiv|partizip|komparativ|superlativ|negation|regel|beispiel|achtung|tipp|grammar|vocabulary|example|rule|note|past|present|future|tense|noun|adjective|preposition)$/i;
  /* одиниці підказки: «Wort — переклад» (пари), короткі рядки мовою уроку (до 4 слів), у довших реченнях — слова уроку і (нім.) іменники */
  function icUnits(it) {
    const out = [], seen = new Set(), add = (w, tr, ex) => { w = String(w || "").replace(/^[\s•·\-–—*:,;.!?"„“«»()]+|[\s•·\-–—*:,;.!?"„“«»()]+$/g, "").trim(); if (!w || w.length > 48 || !LAT.test(w) || CYR.test(w)) return;
      const k = w.toLowerCase(); if (seen.has(k)) return; seen.add(k); out.push({ w, tr: tr || "", ex: ex || "" }) };
    const text = it.ai && it.ai.q ? it.ai.q + (it.ai.tr ? " — " + it.ai.tr : "") + "\n" + String(it.t || "") : String(it.t || "");
    text.split("\n").map(x => x.trim()).filter(Boolean).forEach(line => {
      const m = line.match(/^(.*?)\s*(?:—|–|->|→|=|:|\s-\s)\s*(.+)$/);
      if (m && LAT.test(m[1]) && !CYR.test(m[1]) && CYR.test(m[2])) { add(m[1], m[2].replace(/[.;]+$/, "")); return }
      if (m && LAT.test(m[2]) && !CYR.test(m[2]) && CYR.test(m[1])) { add(m[2], m[1].replace(/[.;]+$/, "")); return }
      if (CYR.test(line) || !LAT.test(line)) return;
      const long = (line.match(/[A-Za-zÄÖÜäöüß'’-]+/g) || []).length > 6;                // довге речення — не різати комами, а брати з нього слова
      (long ? [line.replace(/^\s*[A-Za-zÄÖÜäöü]+\s*:\s*/, "")] : line.split(/\s*[:;,|/]\s*|\s+(?:—|–|->|→|=)\s+/)).map(x => x.trim()).filter(x => LAT.test(x)).forEach(ch => {      // «Akkusativ: den Schlüssel, die Tür» → кусками
        const ws = ch.match(/[A-Za-zÄÖÜäöüß'’-]+/g) || [];
        if (ws.length === 1 && GLAB.test(ws[0])) return;                                  // назва правила — не слово для тренажера
        if (ws.length <= 4) { add(ch, "", line); return }
        ws.forEach((w, i) => { if (STOPW.test(w) || w.length < 3) return;
          const art = i > 0 && /^(der|die|das)$/i.test(ws[i - 1]) ? ws[i - 1].toLowerCase() + " " : "";
          if (TL === "de" && i > 0 && /^[A-ZÄÖÜ]/.test(w)) add(art + w, "", line) }) });
    });
    return out.slice(0, 6);
  }
  const ART = /^(der|die|das|den|dem|des|ein|eine|einen|einem|the|a|an|to)\s+/i;
  function icPickSync(it) {                                 // одразу: своя емодзі в тексті → тема (KW) → перша літера; підпис — головне слово
    const raw = it.ai && it.ai.q ? it.ai.q + " " + (it.t || "") : String(it.t || ""), U = icUnits(it);
    const cap = ((U[0] && U[0].w) || (raw.match(/[\p{L}][\p{L}'’-]*/u) || [""])[0]).replace(ART, "").split(/\s+/).slice(0, 2).join(" ");
    const own = (raw.match(EMO_RE) || [])[0] || "", f = own ? null : KW.find(([re]) => re.test(raw.toLowerCase()));
    return { e: own || (f ? f[1] : ""), w: cap.slice(0, 18), own: !!own, U };
  }
  async function icPick(it) {                               // + слово уроку з емодзі пункту (важливіше за тему)
    const v = icPickSync(it); if (v.own) return { e: v.e, w: v.w };
    const M = await lkEmoji();
    for (const u of v.U) { const k = u.w.toLowerCase().replace(ART, ""); for (const [w, em] of M) if (w.replace(ART, "") === k) return { e: em, w: v.w } }
    return { e: v.e, w: v.w };
  }
  const ICC = new Map();                                    // id|ed → картинка
  function icOf(it) { const k = it.id + "|" + (it.ed || it.at); if (ICC.has(k)) return ICC.get(k); const s0 = icPickSync(it), v = { e: s0.e, w: s0.w }; ICC.set(k, v);
    if (!s0.own) icPick(it).then(r => { if (r.e === v.e && r.w === v.w) return; Object.assign(v, r); clearTimeout(icT); icT = setTimeout(() => icDraw(RING()), 30) }).catch(() => { }); return v }
  let icT = 0, icLast = "", icFold = new Set(), icOpen = "", icPin = false, icHideT = 0;
  const partOf = p => +((String(p).match(/part(\d+)\.html$/) || [])[1] || 0);
  function exNum(it, p) { if (p !== PAGE) return ""; const el = resolve(it.a); const ex = el && el.closest && el.closest(".ex"); const n = ex && ex.querySelector("h2 .num"); return n ? txt(n) : "" }
  /* місця значків: середня лінія зовнішнього примарного кола (між меню сайту — SDR.orb(...).ro — і краєм кола Ro2), праворуч і ліворуч, згори вниз */
  function icSlots(rg) {
    const W = R.clientWidth, H = innerHeight, band = Math.max(40, (rg.Ro || rg.R + 78) - rg.R), o = window.SDR && window.SDR.orb ? window.SDR.orb(rg.R, band) : { ro: rg.R + band + 116 };
    const dx = (rg.Rx || rg.R) - rg.R, gi = o.ro + 4, b = (gi + (rg.Ro2 || gi + 80)) / 2, a = (gi + dx + (rg.Ro2x || rg.Ro2 || gi + 80)) / 2, step = 58, S = { r: [], l: [] };
    const free = (x, y) => x > 26 && x < W - 26 && y > 70 && y < H - 58 && !(x < 150 && y < 80) && !(x < 560 && y > H - 64);
    ["r", "l"].forEach(sd => { let last = null;
      for (let th = 12; th <= 168; th += .5) { const A = th / 57.2958 * (sd === "r" ? 1 : -1), x = rg.cx + a * Math.sin(A), y = rg.cy - b * Math.cos(A);
        if (!free(x, y)) continue; if (last && Math.hypot(x - last[0], y - last[1]) < step) continue; last = [x, y]; S[sd].push(last) } });
    const out = []; for (let i = 0; i < Math.max(S.r.length, S.l.length); i++) { if (S.r[i]) out.push(S.r[i]); if (S.l[i]) out.push(S.l[i]) }
    return out;
  }
  function icList(rg) {
    const L_ = [];
    lessonPages().forEach(p => itemsOf(viewKeys(p)).forEach(it => { if (!foldOk(it)) return;
      if (p === PAGE) { const el = resolve(it.a), here = !!(el && rg && rg.card && rg.card.contains(el));
        if (here && !folded(it)) return; L_.push({ it, p, cur: here }) }
      else L_.push({ it, p, cur: false }) }));
    return L_.sort((x, y) => x.it.at - y.it.at);
  }
  /* 18.12: напис по дузі. SVG: шлях-дуга еліпса + textPath; θ — кут від верху за годинниковою стрілкою (x = cx + a·sinθ, y = cy − b·cosθ) */
  const SVGNS = "http://www.w3.org/2000/svg", DEG = Math.PI / 180;
  const rimSvg = document.createElementNS(SVGNS, "svg"); rimSvg.setAttribute("class", "smn-rim"); rimSvg.setAttribute("aria-hidden", "false");
  const rimDefs = document.createElementNS(SVGNS, "defs"); rimSvg.appendChild(rimDefs);
  const rimMeas = document.createElementNS(SVGNS, "text"); rimMeas.setAttribute("class", "smn-rt smn-rtm"); rimSvg.appendChild(rimMeas);
  /* 19.12: на ободку — лише написане: без значка-картинки й без перекладу */
  const rimRaw = it => it.ai && it.ai.q ? it.ai.q : String(it.t || "");
  /* 25.12 (просьба преподавателя): напис — більший, з мерехтливим святковим ободком навколо літер; переклад повільно з'являється й зникає:
     угорі, над вікнами відео, — рядком під словом (є місце) або замість нього; на ободку — інколи замість слова, по одному, не частіше разу на 16 с.
     rimPair — слово окремо від перекладу, якщо написали «Wort — переклад»; rimTr — переклад: свій / ✨ / пояснення з полотна, інакше перекладач сайту (з запасом у RTR) */
  const RTR = new Map(), rimLine = s => String(s || "").replace(/\s*\n+\s*/g, " · ").replace(/\s+/g, " ").replace(/^≈\s*/, "").trim();
  function rimPair(it) {
    const s0 = rimLine(rimRaw(it)), m = /\n/.test(rimRaw(it).trim()) ? null : s0.match(/^(.*?)\s*(?:—|–|->|→|=|\s-\s)\s*(.+)$/);
    if (m && LAT.test(m[1]) && !CYR.test(m[1]) && CYR.test(m[2])) return { w: m[1], tr: m[2] };
    if (m && LAT.test(m[2]) && !CYR.test(m[2]) && CYR.test(m[1])) return { w: m[2], tr: m[1] };
    return { w: s0, tr: "" };
  }
  const rimTxt = it => rimPair(it).w;
  function rimTr(it) {
    const x = it.ex || it.ai, vl = it.v && Array.isArray(it.v.l) && it.v.l.length === 1 ? it.v.l[0] : null, own = it.r ? rLines(it).join(" · ") : (x && x.tr) || rimPair(it).tr || (vl && (vl[L()] || vl.uk || vl.ru)); if (own) return rimLine(own);
    const w = rimTxt(it), k0 = w.toLowerCase().replace(ART, ""), mw = META && (META.words2 || []).concat(META.words || []).find(o => o && o.w && String(o.w).toLowerCase().replace(ART, "") === k0), mt = mw && (mw[L()] || mw.tr); if (mt) return rimLine(mt);      // слово уроку — переклад з уроку
    if (!LAT.test(w) || CYR.test(w) || w.length > 90) return "";
    if (RTR.has(w)) return RTR.get(w); RTR.set(w, "");
    trOf(w).then(r => { const raw = (r || []).map(y => y[1]).join(" · "), t = rimLine(raw); if (!t || /≈|\s\+\s/.test(raw) || t.toLowerCase() === w.toLowerCase()) return; RTR.set(w, t); clearTimeout(icT); icT = setTimeout(() => icDraw(RING()), 60) }).catch(() => { });
    return "";
  }
  const RML = new Map();                                    // текст|клас → довжина в px (шрифт довантажився — переміряти)
  if (document.fonts) { document.fonts.addEventListener && document.fonts.addEventListener("loadingdone", () => { RML.clear(); icLast = ""; try { icDraw(RING()) } catch (e) { } });
    document.fonts.load && document.fonts.load('30px "SD Caveat"', "Aa Яя Üü").then(() => { RML.clear(); icLast = ""; try { icDraw(RING()) } catch (e) { } }).catch(() => { }) }
  function rimLen(t, fs) { const k = t; let w = RML.get(k); if (!w) { rimMeas.textContent = t;                      // довжина міряється один раз (шрифт 40 px), далі — пропорційно
      try { w = rimMeas.getComputedTextLength() } catch (e) { } if (!w) return t.length * fs * .43; if (RML.size > 400) RML.clear(); RML.set(k, w) } return w * fs / 40 }
  function rimFit(t, fs, max) {                             // обрізати до max px з «…»
    if (rimLen(t, fs) <= max) return t; let lo = 1, hi = t.length;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (rimLen(t.slice(0, m).trimEnd() + "…", fs) <= max) lo = m; else hi = m - 1 }
    return t.slice(0, lo).trimEnd() + "…";
  }
  /* переклад на місці max px: трохи дрібніше, якщо довший; ще довший — «…» */
  function rimTrFit(t, fs, max) { const l = rimLen(t, fs), k = Math.max(.72, Math.min(1, max / Math.max(1, l))); return { t: rimFit(t, fs * k, max), fs: Math.round(fs * k * 10) / 10 } }
  const ePt = (cx, cy, a, b, th) => [cx + a * Math.sin(th * DEG), cy - b * Math.cos(th * DEG)];
  const eDs = (a, b, th) => Math.hypot(a * Math.cos(th * DEG), b * Math.sin(th * DEG)) * DEG;      // px на 1° дуги
  function arcD(cx, cy, a, b, t0, t1) {                     // від t0 до t1 (t1 > t0 — за годинниковою, інакше — проти)
    const p0 = ePt(cx, cy, a, b, t0), p1 = ePt(cx, cy, a, b, t1), big = Math.abs(t1 - t0) > 180 ? 1 : 0, sw = t1 > t0 ? 1 : 0;
    return `M${p0[0].toFixed(1)} ${p0[1].toFixed(1)}A${a.toFixed(1)} ${b.toFixed(1)} 0 ${big} ${sw} ${p1[0].toFixed(1)} ${p1[1].toFixed(1)}`;
  }
  function arcLen(a, b, t0, t1) { let L_ = 0; const st = t1 > t0 ? .5 : -.5; for (let th = t0; st > 0 ? th < t1 : th > t1; th += st) L_ += eDs(a, b, th) * .5; return L_ }
  function arcTo(a, b, t0, len, dir) { let L_ = 0, th = t0; while (L_ < len && Math.abs(th - t0) < 360) { L_ += eDs(a, b, th) * .5; th += dir * .5 } return th }
  /* 19.12 (вечір): свіжі — угорі внутрішнього кола, дугою (читається зліва направо): між верхом паперу кола і верхнім краєм вікон відео
     (у Sprich Meet вікна стоять у колі вгорі) або, без відео, верхом вмісту вправи. Ряди — від краю кола всередину, кожен ряд — по центру. */
  function vidTops(rg) {                                    // вікна відео (meet.html — батьківська сторінка), у координатах цієї сторінки
    try { const P = window.parent, fe = window.frameElement; if (!fe || P === window) return [];
      const fr = fe.getBoundingClientRect();
      return [...P.document.querySelectorAll(".mt-them,.mt-me")].filter(e => e.getClientRects().length && P.getComputedStyle(e).visibility !== "hidden")
        .map(e => { const r = e.getBoundingClientRect(); return { l: r.left - fr.left, r: r.right - fr.left, t: r.top - fr.top, b: r.bottom - fr.top } })
        .filter(r => r.r - r.l > 40 && r.b > rg.cy - rg.R + 14 && r.t < rg.cy && r.r > rg.cx - (rg.Rx || rg.R) && r.l < rg.cx + (rg.Rx || rg.R)) } catch (e) { return [] }
  }
  let ctC = { k: "", v: 0, at: 0 };
  function contentTop(rg) {                                 // верх видимого вмісту вправи в колі
    const k = innerWidth + "x" + innerHeight + "|" + rg.cy + "|" + rg.R + "|" + (rg.card ? rg.card.childElementCount + ":" + (rg.card.textContent || "").length : "");
    if (ctC.k === k && Date.now() - ctC.at < 1500) return ctC.v;
    let top = 1e9; const y0 = rg.cy - rg.R + 6, xs = (rg.Rx || rg.R) * .92;
    if (rg.card) { let n = 0; for (const e of rg.card.querySelectorAll("img,svg,canvas,video,input,textarea,button,p,li,td,th,span,b,i,em,strong,label,h2,h3,h4,div")) {
      if (++n > 1500) break; if (e.closest(".smn-layer,.smn-icl,svg svg")) continue; const r = e.getBoundingClientRect(); if (r.height < 4 || r.width < 4 || r.bottom < y0 || r.top >= top) continue;
      if (r.right < rg.cx - xs || r.left > rg.cx + xs) continue;
      if (!/^(IMG|SVG|CANVAS|VIDEO|INPUT|TEXTAREA|BUTTON)$/i.test(e.tagName) && ![...e.childNodes].some(c => c.nodeType === 3 && c.data.trim()) && !e.classList.contains("gap")) continue;
      const cs = getComputedStyle(e); if (cs.visibility === "hidden" || +cs.opacity === 0 || cs.display === "none") continue; top = r.top } }
    ctC = { k, v: top, at: Date.now() }; return top;
  }
  function rimInner(rg) {
    const out = []; CAPOUT.clear(); if (!rg.card) return out;
    const L_ = itemsOf(viewKeys(PAGE)).filter(it => { if (!(foldOk(it) && Date.now() < foldAt(it) && !((UNF.get(it.id) || 0) > Date.now()) && !(draft && draft.id === it.id) && !(BD.ed && BD.ed.id === it.id) && !BD.gh.has(it.id))) return false;
      const el = resolve(it.a); return !!(el && rg.card.contains(el)) }).sort((x, y) => x.at - y.at);
    if (!L_.length) return out;
    const V = vidTops(rg), yLim = Math.min(contentTop(rg) - 6, rg.cy - rg.R * .2);
    /* місце рядка вільне: вище за вміст вправи і не на вікнах відео (h — пів висоти літер) */
    const free = (a, b, th, h) => { const [x, y] = ePt(rg.cx, rg.cy, a, b, th); return y + h <= yLim && !V.some(r => x > r.l - 10 && x < r.r + 10 && y + h > r.t - 3 && y - h < r.b + 3) };
    const Rx = rg.Rx || rg.R, F0 = rg.R > 350 ? 37 : 33, X = L_.slice().reverse().map(it => ({ it, t0: rimTxt(it), tr: rimTr(it) }));
    const half = (a, b, h, max) => { let Th = 0; while (Th < max && free(a, b, Th + .5, h) && free(a, b, -Th - .5, h)) Th += .5; return Th - 1 };
    /* 25.12: спочатку — великий шрифт і рядок перекладу під кожним рядком слів; не влазить — без рядків перекладу (він з'являється замість слова); ще ні — дрібніше */
    const lay = (fs, sub, all) => {
      const rows = [], ts = Math.round(fs * .7); let pos = 7 + fs * .56;
      for (let k = 0; k < 5; k++) { const a = Rx - pos, b = rg.R - pos; if (!free(a, b, 0, fs * .44)) break;
        let Th = half(a, b, fs * .44, 66), p2 = 0; if (Th < 7) { pos += fs * .5; continue }
        if (sub) { p2 = pos + fs * .5 + ts * .52; const T2 = free(Rx - p2 > 0 ? Rx - p2 : 1, rg.R - p2, 0, ts * .44) ? half(Rx - p2, rg.R - p2, ts * .44, 66) : 0; if (T2 >= Th * .6 && T2 >= 9) Th = Math.min(Th, T2 + 2); else p2 = 0 }
        rows.push({ a, b, Th, p2, ts, len: arcLen(a, b, -Th, Th), its: [], used: 0 }); pos = p2 ? p2 + ts * .5 + fs * .54 : pos + fs * 1.02 }
      const rest = []; if (!rows.length) return all ? { rows, rest: X } : null;
      for (const x of X) { let ok = false;                  // найновіші — точно вгорі
        for (const r of rows) { const t = rimFit(x.t0, fs, Math.min(r.len - 14, 620)); if (t.length < 2 || (t !== x.t0 && !all)) continue;
          const lw = rimLen(t, fs), w = (x.tr ? Math.max(lw, Math.min(lw * 1.45, rimLen(x.tr, r.p2 ? ts : fs * .86))) : lw) + fs * .8;
          if (r.used + w <= r.len) { r.its.push({ it: x.it, t, w, tr: x.tr }); r.used += w; ok = true; break } }
        if (!ok) { if (!all) return null; rest.push(x) } }
      return { rows, rest, fs };
    };
    const P = lay(F0, true) || lay(F0, false) || lay(F0 * .86, false) || lay(F0 * .74, false, true);
    P.rest.forEach(x => CAPOUT.add(x.it.id));               // старші, що не влазять, — одразу на ободок
    P.rows.forEach(r => { r.its.sort((x, y) => x.it.at - y.it.at); let th = arcTo(r.a, r.b, -r.Th, (r.len - r.used) / 2, 1);
      r.its.forEach(x => { const t1 = arcTo(r.a, r.b, th, x.w, 1), q = x.tr ? rimTrFit(x.tr, r.p2 ? r.ts : P.fs * .86, x.w - 8) : null, a2 = Rx - r.p2, b2 = rg.R - r.p2;
        out.push({ it: x.it, t: x.t, d: arcD(rg.cx, rg.cy, r.a, r.b, th, t1), cls: "in", cur: true, fs: P.fs, tr: q ? q.t : "", tfs: q ? q.fs : 0, d2: q && r.p2 ? arcD(rg.cx, rg.cy, a2, b2, th - 3, t1 + 3) : "" }); th = t1 }) });
    return out;
  }
  /* складені (і з інших вправ / частин) — по ободку зовнішнього кола: середня лінія між меню сайту й краєм примарного кола; праворуч, потім ліворуч, згори вниз */
  function rimOuter(rg) {
    const W = R.clientWidth, H = innerHeight, band = Math.max(40, (rg.Ro || rg.R + 78) - rg.R), o = window.SDR && window.SDR.orb ? window.SDR.orb(rg.R, band) : { ro: rg.R + band + 116 };
    const dx = (rg.Rx || rg.R) - rg.R, gi = o.ro + 4, b = (gi + (rg.Ro2 || gi + 80)) / 2, a = (gi + dx + (rg.Ro2x || rg.Ro2 || gi + 80)) / 2;
    /* 19.12 (просьба преподавателя): лише по боках (35…145° праворуч і ліворуч) — верх і низ кола на ноутбуці часто за краєм екрана;
       не влазить у середню лінію — ще ряд ближче до центру й ряд ззовні (у межах примарного кола) */
    const bw = ((rg.Ro2 || gi + 80) - gi) / 2, H8 = 74;
    const free = (th, A, B) => { const [x, y] = ePt(rg.cx, rg.cy, A, B, th); return x > 20 && x < W - 20 && y > H8 && y < H - 60 && !(x < 160 && y < 84) && !(x < 560 && y > H - 66) };
    const all = icList(rg).map(x => ({ x, t0: rimTxt(x.it), tr: rimTr(x.it) }));
    /* 25.12: шрифт — найбільший, з яким усі слова ще вміщаються (29 → 19 px); рядів — три, якщо коло досить широке */
    const place = (fs, L_, must) => {
      const off = Math.max(0, Math.min(fs * 1.42, bw - fs * .6)), rows = [0].concat(off >= fs * 1.1 ? [-off, off] : []).map(k => ({ a: a + k, b: b + k })), segs = [];      // вільні проміжки: праворуч 35…145°, ліворуч −35…−145° (згори вниз), ряд за рядом
      rows.forEach(rw => [[35, 145, .5], [-35, -145, -.5]].forEach(([f, t, st]) => { let s0 = null; for (let th = f; st > 0 ? th <= t : th >= t; th += st) { const ok = free(th, rw.a, rw.b);
        if (ok && s0 === null) s0 = th; if ((!ok || th === t) && s0 !== null) { const e = ok ? th : th - st; if (Math.abs(e - s0) > 6) segs.push([s0, e, rw.a, rw.b]); s0 = null } } }));
      const out = []; let si = 0, th = segs.length ? segs[0][0] : 0;
      for (const { x, t0, tr } of L_) { let placed = false;
        while (si < segs.length && !placed) { const [s0, e0, a, b] = segs[si], dir = e0 > s0 ? 1 : -1; if (Math.abs(th - s0) > 0 && (dir > 0 ? th < s0 : th > s0)) th = s0;
          const room = arcLen(a, b, th, e0), full = rimLen(t0, fs), t = rimFit(t0, fs, Math.min(room - 10, 600)), lw = rimLen(t, fs), w = (tr ? Math.max(lw, Math.min(lw * 1.3, rimLen(tr, fs * .9))) : lw) + fs * 1.05;
          if (room >= Math.min(170, full + fs) && t.length > 1) { const t1 = arcTo(a, b, th, Math.min(w, room), dir);
            /* праворуч шлях за годинниковою (згори вниз), ліворуч — знизу вгору (теж за годинниковою): верх літер — назовні */
            const d = dir > 0 ? arcD(rg.cx, rg.cy, a, b, th, t1) : arcD(rg.cx, rg.cy, a, b, t1, th), q = tr ? rimTrFit(tr, fs * .92, Math.min(w, room) - 6) : null;
            out.push({ it: x.it, t, d, cls: "out", cur: x.cur || x.p === PAGE && exNum(x.it, x.p) === icCurNum(), p: x.p, fs, tr: q ? q.t : "", tfs: q ? q.fs : 0, d2: "" }); th = t1; placed = true }
          else { si++; th = si < segs.length ? segs[si][0] : th } }
        if (!placed) return null }
      return out;
    };
    for (const fs of [29, 26, 23, 20, 19]) { const r = place(fs, all); if (r) return r }
    let L_ = all; for (let i = 0; i < 40 && L_.length; i++) { L_ = L_.slice(1); const r = place(19, L_); if (r) return r }      // не влазить — найстаріший іде (він є в Нотатках і на сторінці)
    return [];
  }
  /* ▮ 30.12 (преподаватель: «то, что я пишу на доске, — посередине, а запись уходит как будто за фон окна… и слегка маячит»): слова урока — за стеклом, среди ёлок и снега:
     бледно, крупным рукописным, чуть покачиваются; свежие (минуту) — ярче. Место у слова постоянное: сначала по бокам, потом посередине; мест не хватает — новое встаёт на место самого старого */
  function flatWords(rg) {
    const L_ = icList(rg), here = itemsOf(viewKeys(PAGE)).filter(it => rimIn(it) && !L_.some(x => x.it.id === it.id)).map(it => ({ it, p: PAGE, cur: true })), all = L_.concat(here).sort((a, b) => a.it.at - b.it.at);
    /* место — только свободное: сбоку от окон видео и от упражнения (их рамки — OB). Свободного нет — слово уходит глубже (under): еле видно под текстом */
    const W = rg.x1 - rg.x0, F0 = Math.max(21, Math.min(34, W * .029)), rh = Math.max(44, F0 * 1.9), y0 = 14, rows = Math.max(2, Math.floor((rg.y1 - y0 - 14) / rh)), OB = [], add = (l, t, r, b) => OB.push([l - 14, t - 8, r + 14, b + 8]), vw = +window.sdRingTopW || 0;
    if (rg.y0 > 20 && vw) add(rg.cx - vw / 2, 0, rg.cx + vw / 2, rg.y0); if (rg.yc - rg.y0 > 20) add(rg.cx - 220, rg.y0, rg.cx + 220, rg.yc);
    { const q = [...rg.card.querySelectorAll(".gm-lens,.mi-st,.sd-mot-in")].concat([...document.querySelectorAll(".page>.sd-fx-bank .ia-chip")]); (q.length ? q : [rg.card]).forEach(e => { const r = e.getBoundingClientRect(); if (r.width > 4 && r.height > 4 && r.bottom > rg.yc && r.top < rg.y1) add(r.left, Math.max(rg.yc, r.top), r.right, Math.min(rg.y1, r.bottom)) }) }
    if (BD.el) { const r = BD.el.getBoundingClientRect(); add(r.left, r.top, r.right, r.bottom) }
    const out = [], hit = (l, t, r, b, X) => X.some(o => l < o[2] && r > o[0] && t < o[3] && b > o[1]), put = [];
    all.slice().reverse().forEach((x, n) => { const id = x.it.id, q = hash01(id), t0 = rimTxt(x.it), full = rimLen(t0, F0), tr = rimTr(x.it); let best = null, under = false; const want = WPOS.get(id);
      for (const k of [1, .8, .64]) { const fs = F0 * k, w = Math.min(rimLen(t0, fs), W * .34) + 18, h = fs * 1.25, C = [];
        for (let r = 0; r < rows; r++) { const y = y0 + rh * (r + .5); C.push([rg.x0 + 24 + w / 2, y], [rg.x1 - 24 - w / 2, y], [rg.x0 + 14 + w / 2 + W * .1, y], [rg.x1 - 14 - w / 2 - W * .1, y]) }
        const ok = c => !hit(c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2, OB) && !hit(c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2, put);
        const d = c => want ? Math.hypot(c[0] - want[0], c[1] - want[1]) : Math.abs(c[1] - (rg.yc + (rg.y1 - rg.yc) * (.25 + q * .5))) + (c[0] > rg.cx === q > .5 ? 0 : 60);
        const L = C.filter(ok).sort((a, b) => d(a) - d(b)); if (L.length) { best = [L[0][0], L[0][1], fs, w, h]; break } }
      if (!best) { if (n > 14) return; const fs = F0 * .9; under = true; best = [rg.x0 + W * (.15 + q * .7), rg.yc + (rg.y1 - rg.yc) * (.1 + hash01(id + "y") * .8), fs, Math.min(full, W * .34) + 18, 0] }
      else { put.push([best[0] - best[3] / 2, best[1] - best[4] / 2, best[0] + best[3] / 2, best[1] + best[4] / 2]); WPOS.set(id, [best[0], best[1]]) }
      const fs = Math.round(best[2] * 10) / 10, mw = best[3], f = tr ? rimTrFit(tr, fs * .92, mw + 10) : null;
      out.push({ it: x.it, p: x.p, cur: x.cur || x.p === PAGE && exNum(x.it, x.p) === icCurNum(), t: rimFit(t0, fs, mw), d: `M${(-mw / 2 - 40).toFixed(0)} 0H${(mw / 2 + 40).toFixed(0)}`, cls: "out", fs, tr: f ? f.t : "", tfs: f ? f.fs : 0, d2: "", under, xy: [Math.round(best[0]), Math.round(best[1]), ((hash01(id + "r") - .5) * 6).toFixed(1)], fr: Date.now() < foldAt(x.it) }) });
    return out;
  }
  const WPOS = new Map();
  /* 30.12 (преподаватель: «ещё тусклее, как будто вдалеке… со временем должны растекаться, как растаявший снег»): первую минуту слово чёткое, потом тает —
     столбиками стекает вниз и расплывается (MELT_N ступеней по ≈ 20 с, ≈ 5 минут), остаётся едва заметный след; нажатие на него показывает слово, как раньше.
     Фильтры неподвижные, меняются раз на ступень — во время звонка ничего не перерисовывается каждый кадр */
  const MELT_N = 12, MELT_0 = 60000, MELT_T = 260000, meltK = at => Math.max(0, Math.min(MELT_N, Math.ceil((Date.now() - at - MELT_0) / MELT_T * MELT_N))), meltDefs = document.createElementNS(SVGNS, "defs");
  meltDefs.innerHTML = Array.from({ length: MELT_N }, (_, i) => { const t = (i + 1) / MELT_N, s = 8 + 105 * t, f = k => `<feDisplacementMap in="SourceGraphic" in2="m" scale="${(s * k).toFixed(1)}" xChannelSelector="R" yChannelSelector="G" result="d${k * 10}"/>`;
    return `<filter id="smn-ml${i + 1}" x="-12%" y="-20%" width="124%" height="260%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".05 .004" numOctaves="2" seed="7" result="n"/>
      <feComponentTransfer in="n" result="m"><feFuncR type="table" tableValues=".5 .5"/><feFuncG type="linear" slope="1.7" intercept="-.6"/><feFuncB type="table" tableValues="0 0"/><feFuncA type="table" tableValues="1 1"/></feComponentTransfer>
      ${f(1)}${f(.7)}${f(.4)}<feMerge><feMergeNode in="d10"/><feMergeNode in="d7"/><feMergeNode in="d4"/></feMerge><feGaussianBlur stdDeviation="${(.5 + 2.6 * t).toFixed(2)} ${(.5 + 4 * t).toFixed(2)}"/></filter>` }).join("");
  function meltSet(g) { const fl = !!(RING() || {}).flat, k = fl ? meltK(+g.dataset.at || 0) : 0; if (g._mk === k) return; g._mk = k; g.classList.toggle("melt", k > 0); if (k) { g.setAttribute("filter", `url(#smn-ml${k})`); g.style.setProperty("--mo", (1 - .62 * k / MELT_N).toFixed(2)) } else { g.removeAttribute("filter"); g.style.removeProperty("--mo") } }
  setInterval(() => { if (!document.hidden && rimSvg.isConnected) rimSvg.querySelectorAll(".smn-rg").forEach(meltSet) }, 5000);
  /* упражнение сменилось, выросло или его пролистали — слова за стеклом сразу отходят с занятого места */
  { let sg = ""; setInterval(() => { if (document.hidden || !rimSvg.isConnected || !rimSvg.querySelector(".smn-rg")) return; const rg = RING(); if (!rg || !rg.flat || hidden) return;
      const q = [...rg.card.querySelectorAll(".gm-lens,.mi-st")].map(e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom].map(v => Math.round(v / 6)).join() }).join("|") + rg.y0 + "/" + (window.sdRingTopW || 0); if (q !== sg) { sg = q; icDraw(rg) } }, 350) }
  function icDraw(rg) {
    if (!icL.isConnected) { document.body.appendChild(icL); document.body.appendChild(icPop) }
    if (!rimSvg.isConnected) icL.appendChild(rimSvg);
    if (!rg || hidden) { [...rimSvg.querySelectorAll(".smn-rg")].forEach(x => x.remove()); rimDefs.innerHTML = ""; icLast = ""; icHide(true); rimSnow(0); return }
    const P = rg.flat ? flatWords(rg) : rimInner(rg).concat(rimOuter(rg)), tt = IT();
    rimSnow(P.filter(x => x.cls === "out").length);
    const sig = P.map(x => x.it.id + "|" + x.cls + "|" + x.t + "|" + x.tr + "|" + x.d + "|" + x.fs + "|" + (x.cur ? 1 : 0) + (x.xy ? x.xy.join() + (x.fr ? 1 : 0) + (x.under ? "u" : "") : "")).join(";") + "|" + innerWidth + "x" + innerHeight;
    if (sig === icLast) return; icLast = sig;
    const have = new Map([...rimSvg.querySelectorAll(".smn-rg")].map(g => [g.dataset.id, g])); rimDefs.innerHTML = "";
    P.forEach((x, i) => { const it = x.it, pid = "smn-rp-" + i, kind = it.w === 2 || it.ai ? "ai" : it.w ? "board" : "note";
      const path = document.createElementNS(SVGNS, "path"); path.id = pid; path.setAttribute("d", x.d); rimDefs.appendChild(path);
      if (x.d2) { const p2 = document.createElementNS(SVGNS, "path"); p2.id = pid + "t"; p2.setAttribute("d", x.d2); rimDefs.appendChild(p2) }
      let g = have.get(it.id); have.delete(it.id); const was = g && g.dataset.c;
      /* шари: сяйво → мерехтливий ободок (золото / червоне) → слово з білою кромкою; окремо — переклад; зірочка біля слова */
      if (!g) { g = document.createElementNS(SVGNS, "g"); g.dataset.id = it.id;
        [["hg", "w"], ["hb", "w"], ["hf", "w"], ["hg", "t"], ["hf", "t"]].forEach(([c, k]) => { const tx = document.createElementNS(SVGNS, "text"), tp = document.createElementNS(SVGNS, "textPath"); tx.setAttribute("class", c + " " + k); tx.appendChild(tp); g.appendChild(tx); if (c + k !== "hfw") tx.setAttribute("aria-hidden", "true") });
        const st = document.createElementNS(SVGNS, "path"); st.setAttribute("class", "hs"); st.setAttribute("d", "M0-9Q1.2-1.2 9 0Q1.2 1.2 0 9Q-1.2 1.2-9 0Q-1.2-1.2 0-9Z"); const sg = document.createElementNS(SVGNS, "g"); sg.appendChild(st); g.appendChild(sg); rimSvg.appendChild(g) }
      g.dataset.p = x.p || PAGE; g.dataset.c = x.cls; g.dataset.tr = x.tr ? "1" : ""; g.dataset.at = String(it.ed || it.at || 0);
      const on = g.classList.contains("tron") && x.tr && was === x.cls;
      g.setAttribute("class", `smn-rg smn-rt k${colOf(it)} ${it.by === "t" ? "bt" : "bs"} ${x.cls} ${x.cur ? "cur" : "far"}${x.d2 ? " sub" : ""}${on ? " tron" : ""}${x.fr ? " fresh" : ""}${x.under ? " under" : ""} g${Math.floor(hash01(it.id) * 4)}`);
      if (x.xy) g.style.transform = `translate(${x.xy[0]}px,${x.xy[1]}px) rotate(${x.xy[2]}deg)`; else g.style.transform = "";
      g.style.setProperty("--fs", x.fs + "px"); g.style.setProperty("--tfs", (x.tfs || x.fs) + "px");
      g.querySelectorAll("text").forEach(tx => { const tr = tx.classList.contains("t"), tp = tx.firstChild, h = "#" + pid + (tr && x.d2 ? "t" : ""), v = tr ? x.tr : x.t; if (tp.getAttribute("href") !== h) tp.setAttribute("href", h); tp.setAttribute("startOffset", "50%"); if (tp.textContent !== v) tp.textContent = v;
        tx.setAttribute("lang", tr ? L1() : LAT.test(v) && !CYR.test(v) ? TL : "") });
      { try { const mid = path.getTotalLength ? path : null, half = rimLen(x.t, x.fs) / 2 + x.fs * .2, p0 = mid.getPointAtLength(Math.min(mid.getTotalLength(), mid.getTotalLength() / 2 + half)), p1 = mid.getPointAtLength(mid.getTotalLength() / 2), dx = rg.flat ? 0 : rg.cx - p0.x, dy = rg.flat ? 1 : rg.cy - p0.y, l = Math.hypot(dx, dy) || 1, up = -x.fs * .3;
          g.lastChild.setAttribute("transform", `translate(${(p0.x + dx / l * up).toFixed(1)} ${(p0.y + dy / l * up).toFixed(1)}) scale(${(x.fs / 34).toFixed(2)})`) } catch (e) { } }
      if (!meltDefs.isConnected) rimSvg.prepend(meltDefs); g._mk = -1; meltSet(g);
      g.setAttribute("tabindex", "0"); g.setAttribute("role", "button"); g.setAttribute("aria-label", x.t.slice(0, 120));
      if (was !== x.cls || icFold.has(it.id)) { icFold.delete(it.id); g.classList.remove("pop"); void g.getBoundingClientRect(); g.classList.add("pop") } });
    have.forEach(g => g.remove());
  }
  const hash01 = t => { let h = 7; t = String(t); for (let i = 0; i < t.length; i++) h = (h * 31 + t.charCodeAt(i)) >>> 0; return h % 1000 / 1000 };
  /* скільки слів лежить на крайньому ободку — rime.js засніжує його */
  function rimSnow(n) { if (window.__mnRim === n) return; window.__mnRim = n; try { document.dispatchEvent(new CustomEvent("mn:rim", { detail: { n } })) } catch (e) { } }
  { let tw = 0; if (!matchMedia("(prefers-reduced-motion: reduce)").matches) setInterval(() => { if (!document.hidden && rimSvg.isConnected && rimSvg.querySelector(".smn-rg")) rimSvg.dataset.tw = tw = (tw + 1) % 4 }, 700) }      // мерехтіння ободка літер — фазами, як гірлянда
  /* переклад: угорі — кожне слово у своєму ритмі (перший раз через 3,5 с, видно 8 с, потім 10 с перерви); на ободку — одне слово за раз, кожні 16 с на 7,5 с */
  let rtOut = "", rtAt = 0, rtI = 0;
  setInterval(() => { if (document.hidden || !rimSvg.isConnected) return; const now = Date.now(), G_ = [...rimSvg.querySelectorAll(".smn-rg")]; if (!G_.length) return;
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) { G_.forEach(g => g.classList.toggle("tron", g.classList.contains("sub") && !!g.dataset.tr)); return }
    const O = G_.filter(g => g.dataset.c === "out" && g.dataset.tr);
    if (!O.length) rtAt = now - 8000; if (rtOut && now - rtAt > 7500) rtOut = ""; if (!rtOut && O.length && now - rtAt > 16000) { rtI = (rtI + 1) % O.length; rtOut = O[rtI].dataset.id; rtAt = now }
    G_.forEach(g => { const inn = g.dataset.c === "in", age = now - +g.dataset.at - 3500, on = !!g.dataset.tr && g.dataset.id !== icOpen && (inn ? age > 0 && age % 18000 < 8000 : g.dataset.id === rtOut); if (g.classList.contains("tron") !== on) g.classList.toggle("tron", on) }) }, 1000);
  const icCurNum = () => { const rg = RING(); const n = rg && rg.card && rg.card.querySelector && rg.card.querySelector("h2 .num"); return n ? txt(n) : "" };
  function icFind(id) { for (const p of lessonPages()) { const it = itemsOf(viewKeys(p)).find(x => x.id === id); if (it) return { it, p } } return null }
  function icShow(b, pin) {
    const f = icFind(b.dataset.id); if (!f) return; clearTimeout(icHideT); icOpen = f.it.id; icPin = !!pin;
    const it = f.it, tt = IT(), n = exNum(it, f.p), part = partOf(f.p), where = [f.p !== PAGE && part ? tt.part(part) : "", n ? tt.ex(n) : ""].filter(Boolean).join(" · ");
    const here = f.p === PAGE && (() => { const el = resolve(it.a), rg = RING(); return !!(el && rg && rg.card && rg.card.contains(el)) })();
    const big = !!b.closest(".smn-rg");                     // 19.12: напис на ободку — збільшено лише написане, без «хто, коли», перекладу й підказок
    icPop.classList.toggle("smn-icbig", big);
    if (big) { const s0 = rimRaw(it); icPop.style.setProperty("--pk", PINK[colOf(it)] || PINK[2]);      // 19.12 (вечір): написане + переклад
      const ex = it.ex || it.ai, trx = ex && ex.tr ? `${esc(ex.tr)}${ex.pl ? `<div class="smn-bigpl">${esc(PT().pl)} <span lang="${TL}">${esc(ex.pl)}</span></div>` : ""}` : "";
      icPop.innerHTML = `<div class="smn-big" lang="${foreign(s0).length ? TL : ""}">${esc(s0)}</div><div class="smn-bigtr">${trx}</div>`;
      if (!trx) fillTr(icPop.querySelector(".smn-bigtr"), s0, it) }
    else {
    const body = it.ai ? `<div class="smn-icq" lang="${TL}">${esc(it.ai.q || it.t || "")}</div>${aiResHtml(it.ai, "", "")}` : `<div class="smn-t" lang="${foreign(it.t).length ? TL : ""}">${esc(it.t)}</div><div class="smn-tr" data-tr="${esc(it.id)}"></div>${aiNote(it)}`;
    icPop.innerHTML = `<div class="smn-iph"><b>${esc(whoOf(it))}</b><small>${hhmm(it.at)}${where ? " · " + esc(where) : ""}</small></div>${body}${f.p === PAGE ? `<div class="smn-ipf">${esc(here ? tt.open : tt.go)}</div>` : ""}`;
    if (!it.ai) fillTr(icPop.querySelector(".smn-tr"), it.t, it); }
    icPop.hidden = false; const r = b.getBoundingClientRect(), W = R.clientWidth, H = innerHeight, w = Math.min(big ? 460 : 320, W - 20); icPop.style.width = big ? "auto" : w + "px"; icPop.style.maxWidth = w + "px";
    const h = icPop.offsetHeight, pw = icPop.offsetWidth || w, left = r.left + r.width / 2 < W / 2 ? r.right + 10 : r.left - pw - 10;
    Object.assign(icPop.style, { left: Math.max(8, Math.min(W - pw - 8, left)) + "px", top: Math.max(8, Math.min(H - h - 8, r.top + r.height / 2 - h / 2)) + "px" });
  }
  function icHide(now) { clearTimeout(icHideT); const go = () => { icPop.hidden = true; icOpen = ""; icPin = false }; if (now) go(); else icHideT = setTimeout(() => { if (!icPin) go() }, 260) }
  icL.addEventListener("pointerover", e => { const b = e.target.closest(".smn-ic,.smn-rg"); if (b && !icPin) icShow(b) });
  icL.addEventListener("pointerout", e => { const b = e.target.closest(".smn-ic,.smn-rg"); if (b && !(e.relatedTarget && (b.contains(e.relatedTarget) || icPop.contains(e.relatedTarget)))) icHide() });
  icPop.addEventListener("click", e => { const b = e.target.closest('[data-mn="aiundo"]'); if (!b || !icOpen) return; e.preventDefault(); e.stopPropagation(); const id = icOpen; icHide(true); aiUndo(id) }, true);   // 18.12: ↩ во всплывашке заметки на ободке
  icPop.addEventListener("pointerenter", () => clearTimeout(icHideT)); icPop.addEventListener("pointerleave", () => icHide());
  icL.addEventListener("focusin", e => { const b = e.target.closest(".smn-ic,.smn-rg"); if (b) icShow(b) }); icL.addEventListener("focusout", () => icHide());
  icL.addEventListener("click", e => {
    const b = e.target.closest(".smn-ic,.smn-rg"); if (!b) return; const f = icFind(b.dataset.id); if (!f) return;
    if (f.p !== PAGE) { icShow(b, true); return }
    const el = resolve(f.it.a), rg = RING();
    if (rg && rg.card && el && rg.card.contains(el) && f.it.w === 1 && !f.it.ai && !f.it.hw && mine(f.it)) { icHide(true); return penOpen(f.it) }      // 19.12: своє — знову на полотно
    if (el && rg && rg.card && !rg.card.contains(el)) { try { const G_ = window.__gm && window.__gm.groups, i = G_ ? G_.findIndex(g => g && g.el && (g.el === el || g.el.contains(el))) : -1; if (i >= 0) window.__gm.go(i) } catch (er) { } }
    if (rg && rg.flat) return icShow(b, true);                                          // за стеклом — всплывашкой: на упражнение карточки не ложатся
    UNF.set(f.it.id, Date.now() + FOLD); icHide(true); icLast = ""; setTimeout(render, 60); setTimeout(() => icDraw(RING()), 400);
  });
  /* слова лежат под упражнением: нажатие по пустому месту стекла передаём слову под ним */
  document.addEventListener("click", e => { const rg = RING(); if (!rg || !rg.flat || e.defaultPrevented || !e.target.closest || !e.target.closest(".page") || e.target.closest("button,a,input,textarea,select,label,img,.gap,[contenteditable],.ia-chip,.ia-opt,.ia-w,.sd-fx-bank,table,.match")) return;
    if (String(getSelection() || "").trim()) return; if ([...e.target.childNodes].some(c => c.nodeType === 3 && c.data.trim()) || /^(B|I|EM|SPAN|STRONG)$/.test(e.target.tagName)) return;
    const g = [...rimSvg.querySelectorAll(".smn-rg")].find(q => { const r = (q.querySelector(".hf.w") || q).getBoundingClientRect(); return e.clientX > r.left - 6 && e.clientX < r.right + 6 && e.clientY > r.top - 4 && e.clientY < r.bottom + 4 }); if (g) g.dispatchEvent(new MouseEvent("click", { bubbles: true })) });
  document.addEventListener("pointerdown", e => { if (icPin && !icPop.contains(e.target) && !icL.contains(e.target)) icHide(true) }, true);
  /* раз на 2 с: що вже пора скласти — картка «злітає» у свій значок; в учня — слова підказки в Кошик і тренажер */
  const BKD = new Set(jp(LS("sd_mn_bk"), []));
  /* 22.12: разбор пометки — общий с «словами видеоурока» (bkx.js: units): AI-нотатка, слова, проверенные Gemini (v.l), «слово — перевод», выражения из длинных предложений */
  async function bkAuto() {
    if (ROLE !== "s" || !window.siteBkAuto || !window.siteBkxLoad) return; const now = Date.now(), todo = [];
    lessonPages().forEach(p => itemsOf(viewKeys(p)).forEach(it => { if (foldOk(it) && (it.at || 0) >= IC_FROM && now >= foldAt(it) && !BKD.has(it.id) && !(draft && draft.id === it.id)) todo.push(it) }));
    if (!todo.length || bkAuto.on) return; bkAuto.on = 1; let n = 0;
    try { const X = await window.siteBkxLoad(); if (!X) return; jp(LS("sd_mn_bk"), []).forEach(id => BKD.add(id));
      for (const it of todo) { if (BKD.has(it.id)) continue; BKD.add(it.id);
        const W = (await X.units(it, TL).catch(() => [])).map(u => Object.assign(u, { k: "note" }));
        if (W.length) n += await window.siteBkAuto(W, (META && META.title) || document.title, 20).catch(() => 0) || 0 } } finally { bkAuto.on = 0 }
    LS("sd_mn_bk", JSON.stringify([...BKD].slice(-600)));
    if (n) toast(IT().bk(n), 3500);
  }
  function icTick() {
    const rg = RING();
    if (rg && !hidden) {
      const now = new Set(); lessonPages().forEach(p => { if (p === PAGE) itemsOf(viewKeys(p)).forEach(it => { if (folded(it)) now.add(it.id) }) });
      const fresh = [...now].filter(id => !icPrev.has(id)); icPrev = now;
      if (fresh.length && icInit) {
        const ghosts = fresh.map(id => { const c = layer.querySelector(`.smn-c[data-id="${id}"]`) || bWrap.querySelector(`.smn-wb[data-id="${id}"]`);
          if (!c || !c.getClientRects().length || c.closest("[style*='display: none']") || c.hidden) return null; const r = c.getBoundingClientRect(), g = c.cloneNode(true);
          g.classList.add("smn-flyc"); Object.assign(g.style, { position: "fixed", left: r.left + "px", top: r.top + "px", width: r.width + "px", height: r.height + "px", margin: 0 }); document.body.appendChild(g); return { id, g, r } }).filter(Boolean);
        fresh.forEach(id => { if (!rimSvg.querySelector(`.smn-rg[data-id="${CSS.escape(id)}"]`)) icFold.add(id) }); icLast = ""; render(); icDraw(RING());
        ghosts.forEach(({ id, g, r }) => { const b = icL.querySelector(`.smn-ic[data-id="${id}"]`); if (!b || !g.animate || matchMedia("(prefers-reduced-motion: reduce)").matches) { g.remove(); return }
          const t = b.getBoundingClientRect(), dx = t.left + t.width / 2 - (r.left + r.width / 2), dy = t.top + t.height / 2 - (r.top + r.height / 2), k = Math.max(.08, t.width / Math.max(r.width, r.height));
          b.style.opacity = "0";
          g.animate([{ transform: "none", opacity: 1, borderRadius: "18px" }, { transform: `translate(${dx * .55}px,${dy * .55}px) scale(${Math.max(k, .45)})`, opacity: .9, offset: .55 }, { transform: `translate(${dx}px,${dy}px) scale(${k})`, opacity: .15, borderRadius: "50%" }],
            { duration: 820, easing: "cubic-bezier(.45,.05,.3,1)" }).onfinish = () => { g.remove(); b.style.opacity = ""; b.classList.remove("pop"); void b.offsetWidth; b.classList.add("pop") } });
      } else if (fresh.length) icInit = true;
      icInit = true;
      if (!fresh.length) icDraw(rg);
    } else icDraw(null);
    bkAuto().catch(() => { });
  }
  let icPrev = new Set(), icInit = false;
  window.__mnIc = { pick: it => icPick(it), units: it => icUnits(it), list: () => icList(RING()).map(x => x.it.id), unf: UNF };      // для проверки (tools/test/meet_ice_audit.py)
  setInterval(icTick, 2000); setTimeout(icTick, 900);

  /* ---------- старт ---------- */
  window.siteMN = {
    menu, link: on => meetLink(!!on), recv: m => { try { m = JSON.parse(JSON.stringify(m)) } catch (e) { return } const l = NET.links.get("meet"); if (l) recv(m, l); else if (m && m.op !== "live" && m.op !== "gm") { const q = jp(LS("sd_mn_inbox"), []); q.push(m); LS("sd_mn_inbox", JSON.stringify(q.slice(-200))) } },
    view, add: (el, s) => { const a = anchorOf(el); return a ? addNote(a, s) : null }, export: exportText, role: () => ROLE,
    _vet: { lines: vetLines, items: () => itemsOf(allKeys(PAGE), true), tr: l => trLine(l), st: () => [aTab.dataset.st, aTab.title] },      // 18.12: проверка ✨ ИИ-контроля (в консоли)      // 18.12: для проверки ✨ ИИ-контроля
    /* Sprich Meet (04.12): після відеоуроку — зберегти помітки уроку(ів) учня: файл або профіль («Нотатки») */
    saveFile: async lessons => { const L_ = (lessons && lessons.length ? lessons : [LESSON]); const parts = []; for (const les of L_) parts.push(await exportText(les));
      download(parts.join("\n"), L_[0].replace(/^lessons\//, "").replace(/\/$/, "")); return true },
    saveProfile: async lessons => { if (!NICK() || !window.siteNotes) return false; (lessons && lessons.length ? lessons : [LESSON]).forEach(les => lessonPages(les).forEach(p => mirP.add(p)));
      clearTimeout(mirT); return await doMirror() }, net: () => ({ mode: NET.mode, st: NET.st, links: [...NET.links.values()].filter(l => l.ok).map(l => l.who || l.skey || l.id) })
  };
  const css = document.createElement("link"); css.rel = "stylesheet"; css.href = BASE + "mn.css?v=17"; document.head.appendChild(css);
  document.body.appendChild(layer); document.body.appendChild(plus); document.body.appendChild(bdL);
  css.onload = () => render();
  const ro = window.ResizeObserver ? new ResizeObserver(relayout) : null; if (ro && PG()) ro.observe(PG());
  addEventListener("resize", () => { clearTimeout(rT); rT = setTimeout(render, 120) });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(relayout);
  addEventListener("sd-bar", badge);
  addEventListener("storage", e => { if (e.key && e.key.startsWith("sd_mn:" + PAGE)) render(); if (e.key === "sd_notes") fromNotes() });
  addEventListener("sd-notes", () => setTimeout(fromNotes, 0));
  addEventListener("sd-acc-data", () => { fromNotes(); lessonPages().forEach(mirror) });
  render();
  if (NICK()) { fromNotes(); setTimeout(() => lessonPages().forEach(mirror), 4000) }
  netStart().catch(() => { });
})();
