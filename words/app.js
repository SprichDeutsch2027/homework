/* Lern Wörter! / Learn Words — тренажёр слов курса «10 Stufen». Статическая страница: данные в data/, прогресс в localStorage. */
"use strict";
const CFG = {
  endpoint: "https://script.google.com/macros/s/AKfycbyZrV1bz35yxbLZMEaNNCXC7BvaMmYV6dFYiTEX8qKbhrqB3rgSpaUmAg2FnjohKwxO/exec",
  token: "61319aa1a62c", lang: "de-DE", v: 1
};
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
/* учётная запись сайта (site.js + Code.gs v8): ник учётной записи = профиль тренажёра, прогресс — в облаке учётной записи (wr_de / wr_en).
   Без входа всё как раньше: профиль по нику на этом устройстве + облако по нику. */
const ACC = () => { try { const a = JSON.parse(localStorage.getItem("sd_acc") || "null"); return a && a.nick && a.tok ? a : null } catch (e) { return null } };
async function accReq(o) {
  const a = ACC(); if (!a) return null;
  const r = await fetch(CFG.endpoint, { method: "POST", headers: { "Content-Type": "text/plain;charset=utf-8" }, body: JSON.stringify(Object.assign({ token: CFG.token, tok: a.tok }, o)) });
  return r.json();
}
async function accProfile(tl) {        // прогресс языка tl из учётной записи или null
  try { const r = await accReq({ type: "get", keys: ["wr_" + tl] }), s = r && r.ok && r.data && r.data["wr_" + tl]; if (!s) return null;
    const p = JSON.parse(s); return p && p.srs ? p : null } catch (e) { return null }
}
const app = () => $("#app");
const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const strip = s => String(s || "").replace(/<[^>]+>/g, "");
const today = () => Math.floor((Date.now() - new Date().getTimezoneOffset() * 6e4) / 864e5);
const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1));[a[i], a[j]] = [a[j], a[i]] } return a };
const pad = n => String(n).padStart(3, "0");
const normW = w => String(w).trim().toLowerCase().replace("(pl.)", "").trim().replace(/^(der|die|das|sich)\s+/, "");
const cmp = s => String(s).toLowerCase().replace(/ß/g, "ss").replace(/[.,!?;:„“"«»()]/g, "").replace(/\s+/g, " ").trim();

/* ---------- Тексты интерфейса ---------- */
const UI = {
  uk: {
    hello: "Привіт! Це словниковий тренажер: німецька або англійська — тема за темою.", tlang: "Що вчимо?", learnEn: "Вчити англійську", learnDe: "Вчити німецьку", who: "Як тебе звати?", lang: "Рідна мова", create: "Почати",
    profiles: "Хто вчиться?", newp: "Новий учень", choose: "Обери свого героя", chooseSub: "Ти проходиш теми курсу як цей герой: його друзі, його місто, його історія.",
    start: "З чого почати?", fromStart: "З теми 1", fromN: "З теми №", go: "Далі", map: "Карта", review: "Повторити", diary: "Щоденник", me: "Профіль",
    soon: "скоро", lock: "закрито", topic: "Тема", stufe: "Ступінь", startEp: "Почати епізод", cont: "Далі", check: "Перевірити", next: "Далі",
    steps: ["Вхід", "Знайомство", "Тренування", "Повторення", "Опиши сцену", "Підсумок"], diff: "Складність лексики в цій темі",
    keep: "далі так само", newWords: "нових слів", revWords: "на повторення", chest: "Скриня", chestTxt: n => `Ще ${n} слів теми — за них додатковий досвід.`,
    openChest: "Відкрити скриню", right: "Правильно!", wrong: "Не зовсім.", correct: "Правильна відповідь:", you: "Ти", tap: "показати переклад",
    type: "Напиши слово", know: "Я вже знаю це слово", found: "Знайдено", extra: "зайвих натискань", sceneCloud: "Знайди слова цієї теми (натискай)",
    sceneBuild: "Збери речення про сцену", sceneChoose: "Яке речення з цієї теми?", done: "Епізод пройдено!", score: "з першої спроби", xp: "досвіду",
    send: "Надіслати викладачу", sending: "Надсилаю…", sent: "Надіслано ✓", sendFail: "Не вдалося надіслати. Скопіюй звіт і надішли в месенджері.",
    toMap: "На карту", nextTopic: "Наступна тема", returned: n => `повернулося з теми ${n}`, due: n => `Чекають повторення: ${n}`,
    blocked: "Багато слів чекають повторення — спочатку повторимо, потім нова тема.", noDue: "Зараз нічого повторювати. Чудово!",
    reviewDone: "Повторення завершено", diaryEmpty: "Тут з’являться записи після кожного епізоду.", backup: "Резервна копія",
    exp: "Зберегти файл прогресу", imp: "Відновити з файлу", hw: "Імпорт з домашнього тесту", hwTxt: "Встав блок профілю з листа (рядки «Слова розминки з помилкою», «Слова на повторення»).",
    hwBtn: "Додати слова на повторення", hwOk: n => `Додано на повторення: ${n}`, remind: "Давно не зберігав копію прогресу. Збережи файл — так прогрес не загубиться.",
    friends: "Друзі", badges: "Нагороди", words: "Слова", learned: "вивчено", inSrs: "у повторенні", streak: "днів поспіль", topics: "тем пройдено",
    suggestEasy: "Два епізоди поспіль були важкими. Зробити легше?", suggestHard: "Два епізоди поспіль майже без помилок. Спробувати складніше?", yes: "Так", no: "Ні",
    fest: n => `Свято в кварталі: велике повторення тем ${n - 24}–${n}`, exam: s => `Іспит ступеня ${s}`, examPass: "Іспит складено!", examFail: "Ще трохи — потрібно 80 %. Спробуй ще раз.",
    switchHero: "Змінити героя", iam: "Я —", sexM: "він", sexF: "вона", sexNeed: "Обери: він чи вона.", switchUser: "Змінити учня", del: "Видалити профіль", delQ: "Видалити прогрес цього учня на цьому пристрої?",
    article: "Який артикль?", listen: "Послухай слово", def: "Тлумачення", odd: "Яке слово не з цієї теми?", newType: "Новий тип завдання",
    intro: "Знайомство зі словами", skipShow: "До тренування", empty: "Для цієї теми тексти ще пишуться.", hero: "Герой", place: "Місце",
    back: "Назад", lvl: "рівень слова", choosePlace: "Тема, з якої почати (як на уроці):", diffShort: { easy: "↓", hard: "↑", harder: "↑↑" },
    report: "Звіт", copy: "Скопіювати", copied: "Скопійовано", hwLink: "Слова з домашнього тесту додано на повторення.", ofTopic: "тема",
    nameNeed: "Напиши ім’я.", exists: "Такий учень уже є на цьому пристрої — відкриваю його профіль.",
    go: "Продовжити", goReview: "Повторити слова", goSoon: "Нові теми скоро", home: "Головна", more: "Ще",
    regT: "Реєстрація", regSub: "Вкажіть ім’я та e-mail. Викладач схвалить доступ — і на пошту прийде лист.",
    email: "E-mail", regBtn: "Надіслати заявку", haveAcc: "Вже зареєстровані? Увійти", loginT: "Вхід",
    loginSub: "Ім’я та e-mail — такі самі, як у заявці.", loginBtn: "Увійти", waitT: "Заявку надіслано ✓",
    waitTxt: "Коли викладач схвалить доступ, на пошту прийде лист. Тоді натисніть кнопку нижче.", check2: "Перевірити",
    notYet: "Ще не схвалено. Спробуйте трохи пізніше.", rejected: "Доступ не схвалено. Напишіть викладачеві.",
    net: "Немає зв’язку з сервером. Спробуйте ще раз.", oldServer: "Реєстрація ще не ввімкнена на сервері. Напишіть викладачеві.",
    notFound: "Заявку з таким іменем і e-mail не знайдено.", emailBad: "Перевірте e-mail.", change: "Змінити дані",
    sendingReg: "Надсилаю…", lvlWords: "слів вивчено", ofAll: "з 750",
    startT: "Почнімо!", startSub: "Введіть ім’я або нік. Під ним зберігається ваш прогрес — на будь-якому пристрої.", nick: "Ім’я або нік",
    contAs: "Продовжити як:", itsMe: "Так, це я", otherNick: "Ні, інший нік", synced: "Прогрес оновлено з іншого пристрою",
    found2: (n, d, x) => `Знайдено прогрес «${esc(n)}»: ${d} тем, ⭐ ${x}. Це ви?`
  },
  ru: {
    hello: "Привет! Это словарный тренажёр: немецкий или английский — тема за темой.", tlang: "Что учим?", learnEn: "Учить английский", learnDe: "Учить немецкий", who: "Как тебя зовут?", lang: "Родной язык", create: "Начать",
    profiles: "Кто учится?", newp: "Новый ученик", choose: "Выбери своего героя", chooseSub: "Ты проходишь темы курса как этот герой: его друзья, его город, его история.",
    start: "С чего начать?", fromStart: "С темы 1", fromN: "С темы №", go: "Дальше", map: "Карта", review: "Повторить", diary: "Дневник", me: "Профиль",
    soon: "скоро", lock: "закрыто", topic: "Тема", stufe: "Ступень", startEp: "Начать эпизод", cont: "Дальше", check: "Проверить", next: "Дальше",
    steps: ["Вход", "Знакомство", "Тренировка", "Повторение", "Опиши сцену", "Итог"], diff: "Сложность лексики в этой теме",
    keep: "дальше так же", newWords: "новых слов", revWords: "на повторение", chest: "Сундук", chestTxt: n => `Ещё ${n} слов темы — за них дополнительный опыт.`,
    openChest: "Открыть сундук", right: "Правильно!", wrong: "Не совсем.", correct: "Правильный ответ:", you: "Ты", tap: "показать перевод",
    type: "Напиши слово", know: "Я уже знаю это слово", found: "Найдено", extra: "лишних нажатий", sceneCloud: "Найди слова этой темы (нажимай)",
    sceneBuild: "Собери предложение о сцене", sceneChoose: "Какое предложение из этой темы?", done: "Эпизод пройден!", score: "с первой попытки", xp: "опыта",
    send: "Отправить преподавателю", sending: "Отправляю…", sent: "Отправлено ✓", sendFail: "Не удалось отправить. Скопируй отчёт и отправь в мессенджере.",
    toMap: "На карту", nextTopic: "Следующая тема", returned: n => `вернулось из темы ${n}`, due: n => `Ждут повторения: ${n}`,
    blocked: "Много слов ждут повторения — сначала повторим, потом новая тема.", noDue: "Сейчас нечего повторять. Отлично!",
    reviewDone: "Повторение завершено", diaryEmpty: "Здесь появятся записи после каждого эпизода.", backup: "Резервная копия",
    exp: "Сохранить файл прогресса", imp: "Восстановить из файла", hw: "Импорт из домашнего теста", hwTxt: "Вставь блок профиля из письма (строки «Слова разминки с ошибкой», «Слова на повторение»).",
    hwBtn: "Добавить слова на повторение", hwOk: n => `Добавлено на повторение: ${n}`, remind: "Давно не сохранял копию прогресса. Сохрани файл — так прогресс не потеряется.",
    friends: "Друзья", badges: "Награды", words: "Слова", learned: "выучено", inSrs: "в повторении", streak: "дней подряд", topics: "тем пройдено",
    suggestEasy: "Два эпизода подряд были трудными. Сделать легче?", suggestHard: "Два эпизода подряд почти без ошибок. Попробовать сложнее?", yes: "Да", no: "Нет",
    fest: n => `Праздник в квартале: большое повторение тем ${n - 24}–${n}`, exam: s => `Экзамен ступени ${s}`, examPass: "Экзамен сдан!", examFail: "Ещё немного — нужно 80 %. Попробуй ещё раз.",
    switchHero: "Сменить героя", iam: "Я —", sexM: "он", sexF: "она", sexNeed: "Выбери: он или она.", switchUser: "Сменить ученика", del: "Удалить профиль", delQ: "Удалить прогресс этого ученика на этом устройстве?",
    article: "Какой артикль?", listen: "Послушай слово", def: "Толкование", odd: "Какое слово не из этой темы?", newType: "Новый тип задания",
    intro: "Знакомство со словами", skipShow: "К тренировке", empty: "Для этой темы тексты ещё пишутся.", hero: "Герой", place: "Место",
    back: "Назад", lvl: "уровень слова", choosePlace: "Тема, с которой начать (как на уроке):", diffShort: { easy: "↓", hard: "↑", harder: "↑↑" },
    report: "Отчёт", copy: "Скопировать", copied: "Скопировано", hwLink: "Слова из домашнего теста добавлены на повторение.", ofTopic: "тема",
    nameNeed: "Напиши имя.", exists: "Такой ученик уже есть на этом устройстве — открываю его профиль.",
    go: "Продолжить", goReview: "Повторить слова", goSoon: "Новые темы скоро", home: "Главная", more: "Ещё",
    regT: "Регистрация", regSub: "Укажите имя и e-mail. Преподаватель одобрит доступ — и на почту придёт письмо.",
    email: "E-mail", regBtn: "Отправить заявку", haveAcc: "Уже зарегистрированы? Войти", loginT: "Вход",
    loginSub: "Имя и e-mail — такие же, как в заявке.", loginBtn: "Войти", waitT: "Заявка отправлена ✓",
    waitTxt: "Когда преподаватель одобрит доступ, на почту придёт письмо. Тогда нажмите кнопку ниже.", check2: "Проверить",
    notYet: "Ещё не одобрено. Попробуйте чуть позже.", rejected: "Доступ не одобрен. Напишите преподавателю.",
    net: "Нет связи с сервером. Попробуйте ещё раз.", oldServer: "Регистрация ещё не включена на сервере. Напишите преподавателю.",
    notFound: "Заявка с таким именем и e-mail не найдена.", emailBad: "Проверьте e-mail.", change: "Изменить данные",
    sendingReg: "Отправляю…", lvlWords: "слов выучено", ofAll: "из 750",
    startT: "Начнём!", startSub: "Введите имя или ник. Под ним сохраняется ваш прогресс — на любом устройстве.", nick: "Имя или ник",
    contAs: "Продолжить как:", itsMe: "Да, это я", otherNick: "Нет, другой ник", synced: "Прогресс обновлён с другого устройства",
    found2: (n, d, x) => `Найден прогресс «${esc(n)}»: ${d} тем, ⭐ ${x}. Это вы?`
  }
};
let L = (() => { try { return localStorage.getItem("wr_ui_l") === "ru" ? "ru" : "uk" } catch (e) { return "uk" } })(), U = UI[L];   // до входа — язык, выбранный в шапке
const SLANG = {   // надписи на экранах тренировки: одно-два слова, сленг
  uk: { go: "Го!", next: "▶", skip: "Скіп", newT: "Нове", done: "Тащиш!", de: "Шпрехаємо?", en: "Спікаємо?", ok: ["Ізі!", "Топ!", "Імба!", "Чітко!", "Вогонь!"], bad: ["Мимо 😅", "Крінж", "Не те", "Упс"], dog: ["Гав!", "Вуф!"], wuff: "Wuff! 🐾" },
  ru: { go: "Го!", next: "▶", skip: "Скип", newT: "Новое", done: "Тащишь!", de: "Шпрехаем?", en: "Спикаем?", ok: ["Изи!", "Топ!", "Имба!", "Чётко!", "Огонь!"], bad: ["Мимо 😅", "Кринж", "Не то", "Упс"], dog: ["Гав!", "Вуф!"], wuff: "Wuff! 🐾" } };
const SL = () => SLANG[L] || SLANG.uk;
let TL = "de", DR = "data/";              // изучаемый язык и папка его данных (data/ — немецкий, data_en/ — английский)
const TLS = { de: { flag: "🇩🇪", name: "Deutsch", brand: "Lern <b>Wörter!</b>", voice: "de-DE" }, en: { flag: "🇬🇧", name: "English", brand: "Learn <b>Words</b>", voice: "en-US" } };

/* ---------- Уровень ученика: 10 ступеней; стартовый — по самооценке (1–6), дальше растёт ---------- */
const LVQ = [
  { l: 1, uk: "Повний нуль", ru: "Полный ноль" }, { l: 2, uk: "Не повний нуль", ru: "Не полный ноль" },
  { l: 3, uk: "Трохи знаю", ru: "Немного знаю" }, { l: 4, uk: "Трохи краще, ніж «трохи»", ru: "Чуть лучше, чем немного" },
  { l: 4, uk: "Трохи розумію, але не говорю", ru: "Немного понимаю, но не говорю" }, { l: 5, uk: "Трохи говорю", ru: "Немного говорю" },
  { l: 6, uk: "Розумію і чудово говорю", ru: "Понимаю и отлично говорю" }];
const LVT = { uk: { q: "Твій рівень?", up: "Вище", dn: "Нижче" }, ru: { q: "Твой уровень?", up: "Выше", dn: "Ниже" } };
const lvl = () => Math.max(1, Math.min(10, (P && P.lvl) || 1));
function lvlProf(k) { const n = D.st.profiles.length; return Math.round((k - 1) * (n - 1) / 9) }
function clickSnd(up) { try { const a = new (window.AudioContext || window.webkitAudioContext)(), o = a.createOscillator(), g = a.createGain(); o.type = "square"; o.frequency.value = up ? 1800 : 1200; g.gain.setValueAtTime(.12, a.currentTime); g.gain.exponentialRampToValueAtTime(.001, a.currentTime + .05); o.connect(g); g.connect(a.destination); o.start(); o.stop(a.currentTime + .06); setTimeout(() => a.close(), 200) } catch (e) { } }
function lvSwitch() {
  const k = lvl(), t = LVT[L] || LVT.uk;
  return `<div class="lvsw"><div class="plate"><button class="rocker" id="lvR" aria-label="${t.up} / ${t.dn}" title="${t.up} / ${t.dn}"><span class="u">▲</span><span class="d">▼</span></button><i class="led"></i></div>
    <div class="lvv"><small>Lvl</small><b id="lvN">${k}</b><span class="dots">${Array.from({ length: 10 }, (_, i) => `<i class="${i < k ? "on" : ""}"></i>`).join("")}</span></div></div>`;
}
function bindLvSwitch() {
  const r = $("#lvR"); if (!r) return;
  r.onclick = e => {
    const b = r.getBoundingClientRect(), up = (e.clientY || b.top) < b.top + b.height / 2, sw = r.closest(".lvsw");
    const old = lvl(), nw = Math.max(1, Math.min(10, old + (up ? 1 : -1)));
    sw.classList.remove("u", "d", "flash"); void sw.offsetWidth; sw.classList.add(up ? "u" : "d", "flash"); clickSnd(up);
    if (nw === old) return;
    P.lvl = nw; P.up = 0; save(); cloudSave();
    $("#lvN").textContent = nw; $("#lvN").classList.remove("bump"); void $("#lvN").offsetWidth; $("#lvN").classList.add("bump");
    sw.querySelectorAll(".dots i").forEach((d, i) => d.classList.toggle("on", i < nw));
  };
}

/* ---------- Данные ---------- */
const D = { meta: null, heroes: null, st: null, topics: {}, lex: {}, index: null, fam: null, extra: { kanal: [], divan: [] } };
/* разделы грузятся по требованию (05.12): Грамматика (gram.js + tx.js + gramtx.js), Школа (+ school.js), редактор Чтива (edit.js).
   Версии файлов — в words/index.html (window.WR_LAZY); там же их и поднимать. */
const LAZY = { story: ["story"], gram: ["gram", "tx", "gramtx"], edit: ["edit"] }, lazyP = {};
function need(group) {
  const V = window.WR_LAZY || {};
  return Promise.all(LAZY[group].map(n => lazyP[n] || (lazyP[n] = new Promise((ok, no) => {
    const sc = document.createElement("script"); sc.src = `${n}.js?v=${V[n] || 1}`; sc.async = false;
    sc.onload = ok; sc.onerror = () => { delete lazyP[n]; no(new Error(n + ".js")) }; document.head.appendChild(sc) }))));
}
const needed = (group, f) => need(group).then(f, () => { app().innerHTML = head() + `<p class="mute">⚠️ ${esc(U.net || "…")} <button onclick="location.reload()">↻</button></p>` });
async function getJSON(p) { const r = await fetch(p); if (!r.ok) throw new Error(p + " " + r.status); return r.json() }
async function useLang(tl) {   // загрузить данные изучаемого языка
  if (D.tl === tl) return;
  const dr = tl === "en" ? "data_lx_en/" : "data_lx/";   // 11.12: темы тренажёра — темы уроков сайта (tools/lx_trainer_build.py); 750 тем (data/, data_en/) — только план лексики
  // всё сразу, а не по очереди (05.12): раньше было ~6 запросов друг за другом
  const opt = (u, d) => getJSON(u).catch(() => d);
  const stIds = Promise.resolve(new Set());   // серии сериала-RPG (7.12) привязаны к номерам 750 тем — в тренажёре из уроков их нет
  const [meta, st, fam0, extra0, gest, ev, locIds] = await Promise.all([getJSON(dr + "meta.json"), getJSON(dr + "stufen.json"),
    ...(/data_lx/.test(dr) ? [null, null, null] : [opt(dr + "family.json", null), opt(dr + "extra.json", null), opt(dr + "gesture.json", null)]),
    D.ev ? D.ev : opt("data/evening.json", undefined), D.locs ? D.locIds : []]);   // 3D-локации — тоже к номерам 750 тем
  const fam = fam0 && extra0 ? fam0 : null, extra = fam && extra0 ? extra0 : { kanal: [], divan: [] };
  if (!D.ev) D.ev = ev;
  if (!D.locs) { D.locs = {}; D.locIds = locIds || [] }
  // спрайты и реплики живой сцены (data/loc/sprites.json, data/dlg.json) больше не нужны — карточки простые
  TL = tl; DR = dr; CFG.lang = TLS[tl].voice; voLoad(tl); formsLoad(tl);
  Object.assign(D, { meta, st, fam, extra, gest, topics: {}, lex: {}, index: null, byId: {}, tl, storyIds: await stIds });
  meta.topics.forEach(t => D.byId[t.id] = t);
}
async function boot() {
  [D.heroes] = await Promise.all([getJSON("data/heroes.json"), useLang("de")]);
  window.addEventListener("hashchange", route); route(); cloudPull();
}
async function topic(id) {
  if (D.topics[id]) return D.topics[id];
  const t = await getJSON(`${DR}topics/T${pad(id)}.json`); D.topics[id] = t;
  if (TL === "en") t.words.forEach(w => { if (w.w) w.w = w.w.replace(/^to\s+/i, "") });   // глаголы без «to»
  t.words.forEach(w => { if (w.tr && w.first === id && !D.lex[w.k]) D.lex[w.k] = Object.assign({ t: id }, w) });
  const add = async (kind, fld) => { if (!D.fam || !(D.extra[kind] || []).includes(id)) return; try { const x = await getJSON(`${DR}${kind}/T${pad(id)}.json`); Object.entries(x).forEach(([k, v]) => { if (D.lex[k]) D.lex[k][fld] = v }) } catch (e) { } };
  await Promise.all([add("kanal", "kn"), add("divan", "dv")]);
  if (D.fam) { if (!D.hintIds) { try { D.hintIds = await getJSON(`${DR}hint/index.json`) } catch (e) { D.hintIds = [] } }
    if (D.hintIds.includes(id)) try { const h = await getJSON(`${DR}hint/T${pad(id)}.json`); Object.entries(h).forEach(([k, v]) => { if (D.lex[k]) D.lex[k].hint = v }) } catch (e) { } }
  if (D.locs && !(id in D.locs)) { if (!(D.locIds || []).includes(id)) D.locs[id] = null; else try { D.locs[id] = await getJSON(`data/loc/T${pad(id)}.json`) } catch (e) { D.locs[id] = null } }
  return t;
}
async function lexOf(t) { // загрузить темы, где у слов этой темы есть тексты
  const need = [...new Set(t.words.filter(w => w.first !== t.id).map(w => w.first))].filter(id => D.byId[id] && D.byId[id].ready);
  await Promise.all(need.map(topic));
}
const word = k => D.lex[k];
const hero = () => D.heroes.heroes.find(h => h.key === P.hero);
const chr = k => D.heroes.chars[k];
const isF = () => P && P.sex ? P.sex === "f" : !!(P && hero() && hero().g === "f");   // род ученика (с 7.12 — кнопка «я — он/она» вместо выбора героя)
const gform = s => String(s || "").replace(/\{([^}|]*)\|([^}]*)\}/g, (m, a, b) => isF() ? b : a);

/* ---------- Профиль ученика ---------- */
let P = null;
const PK = (n, tl) => ((tl || TL) === "en" ? "wr_en_" : "wr_") + n;      // прогресс отдельно по каждому изучаемому языку
const PLK = tl => (tl || TL) === "en" ? "wr_profiles_en" : "wr_profiles";
function profiles(tl) { try { return JSON.parse(localStorage.getItem(PLK(tl)) || "[]") } catch (e) { return [] } }
function saveProfiles(a, tl) { try { localStorage.setItem(PLK(tl), JSON.stringify(a)) } catch (e) { } }
function load(name, tl) { try { const p = JSON.parse(localStorage.getItem(PK(name, tl)) || "null"); if (p) p.tl = tl || TL; return p } catch (e) { return null } }
function save() { if (!P) return; try { localStorage.setItem(PK(P.name, P.tl), JSON.stringify(P)); localStorage.setItem("wr_cur", P.name); localStorage.setItem("wr_cur_tl", P.tl || "de") } catch (e) { toast("localStorage: " + e.message) } }
const cnick = (n, tl) => (tl || TL) === "en" ? "EN · " + n : n;           // ник в облаке: английский прогресс — отдельной строкой
function newProfile(name, l1, tl) {
  return { v: CFG.v, name, l1, tl: tl || "de", hero: null, start: 1, cur: 1, shift: 0, t: {}, srs: {}, def: {}, xp: 0, ep: 0, diary: [], badges: [], fr: {}, nt: {}, hw: [],
    days: [], streak: 0, scores: [], made: Date.now(), lastExport: Date.now(), sent: 0, log: [] };
}
/* названия языков — на языке интерфейса */
const LNAME = { uk: { uk: "Українська", ru: "Російська" }, ru: { uk: "Украинский", ru: "Русский" } };
/* язык интерфейса = родной язык ученика (uk или ru); его же показывает и меняет кнопка в шапке сайта */
function setUiLang(l) { L = l === "ru" ? "ru" : "uk"; U = UI[L]; document.documentElement.lang = L; try { localStorage.setItem("wr_ui_l", L) } catch (e) { } if (window.siteRefresh) window.siteRefresh() }
window.appSetLang = l => { if (P) { P.l1 = l === "ru" ? "ru" : "uk"; useProfile(P); save(); cloudSave() } else setUiLang(l); route() };
function useProfile(p) { P = p; L = P.l1 || "uk"; U = UI[L]; document.documentElement.lang = L; try { localStorage.setItem("wr_ui_l", L) } catch (e) { } if (window.siteRefresh) window.siteRefresh() }

/* ---------- Профиль сложности ---------- */
function profIdx(t) { const ps = D.st.profiles; let i = ps.findIndex(p => p.niveau === t.niveau); return i < 0 ? 0 : i }
function diffOf(tid) { const r = P.t[tid]; if (r && r.d) return r.d; const k = ["easy", "course", "hard", "harder"][Math.max(0, Math.min(3, 1 + (P.shift || 0)))]; return k }
function prof(t, dk) {
  const ps = D.st.profiles, sh = D.st.diff.find(d => d.key === dk).shift, base = P && P.lvl ? lvlProf(P.lvl) : profIdx(t), i = Math.max(0, Math.min(ps.length - 1, base + sh));
  const types = []; for (let j = 0; j <= i; j++) types.push(...ps[j].add);
  const p = Object.assign({}, ps[i], { i, types, dk });
  if (dk === "easy") { p.l1 = "always"; p.opts = Math.max(2, ps[Math.max(0, profIdx(t))].opts - 1) }
  if (dk === "hard" && p.l1 !== "dict" && p.l1 !== "def") p.l1 = "tap";
  return p;
}
const RANK = { de2l1: 1, img2de: 1, audio: 2, l12de: 2, article: 2, me: 3, spell: 3, odd: 3, def2de: 4, cloze: 4, mecloze: 5 };

/* ---------- Интервальное повторение ---------- */
function isDue(s) { if (!s || s.b < 1) return false; const B = D.st.box[s.b]; return (today() - s.d >= B.d) || (P.ep - s.e >= B.e) }
function overdue(s) { const B = D.st.box[s.b]; return Math.max(today() - s.d - B.d, (P.ep - s.e - B.e)) }
function dueList() { return Object.entries(P.srs).filter(([k, s]) => s.b < 5 && isDue(s)).map(([k]) => k) }
function grade(k, ok, t) {
  const s = P.srs[k] || (P.srs[k] = { t: (word(k) || {}).t || t, b: 0, d: today(), e: P.ep, n: 0, f: 0 });
  if (ok) { s.b = Math.min(5, s.b + 1); s.n++ } else { s.b = 1; s.f++ }
  s.d = today(); s.e = P.ep; one(k, ok);
}
/* 24.12: одна память на сайт — ответ в теме двигает срок слова и в тренажёре (brain.js), если слово там уже есть */
let oneL = [], oneT = 0; function one(k, ok) { const w = word(k); if (!w || !w.w || !window.SdBrain) return; oneL.push({ k: window.SdBrain.keyOf(w.w), ok: !!ok }); clearTimeout(oneT); oneT = setTimeout(() => { const L = oneL; oneL = []; window.SdBrain.feed(P && P.tl || "de", L) }, 2500) }
function learnNew(k, okAll, t) { one(k, okAll); const s = P.srs[k] || (P.srs[k] = { t: (word(k) || {}).t || t, b: 0, d: today(), e: P.ep, n: 0, f: 0 }); s.b = Math.max(s.b, 1); if (!okAll) s.b = 1; s.d = today(); s.e = P.ep; delete P.def[k] }

/* ---------- Варианты ответов ---------- */
function similar(a, b) { const x = cmp(a), y = cmp(b); return x === y || x.includes(y) || y.includes(x) }
function distractors(it, n, mode, pi) {
  const all = Object.values(D.lex).filter(c => c.k !== it.k && c.tr && !similar(c.tr[L], it.tr[L]) && cmp(c.w) !== cmp(it.w));
  let pool = all.filter(c => c.pos === it.pos);
  if (pool.length < n * 2) pool = all;
  const len = x => mode === "l1" ? x.tr[L].length : x.w.length, L0 = len(it);
  const pref = c => pi <= 2 ? (c.t !== it.t ? 0 : 6) : (c.t === it.t ? 0 : 4);
  pool = pool.map(c => [Math.abs(len(c) - L0) + pref(c) + Math.random() * 5, c]).sort((a, b) => a[0] - b[0]).map(x => x[1]);
  const out = []; for (const c of pool) { if (out.length >= n) break; if (out.some(o => similar(o.tr[L], c.tr[L]) || cmp(o.w) === cmp(c.w))) continue; out.push(c) }
  return out;
}
const artOf = w => (w.match(/^(der|die|das)\s/) || [])[1];
const bare = w => w.replace(/^(der|die|das)\s+/, "").replace(/\s*\(pl\.\)/, "");
const uParts = s => [...String(s).matchAll(/<u>(.*?)<\/u>/g)].map(m => m[1]);
const blank = s => String(s).replace(/<u>.*?<\/u>/g, "<b class='gap'>＿＿＿</b>");

/* ---------- Карточки ---------- */
function canType(type, it, p) {
  switch (type) {
    case "img2de": return !!it.img;
    case "article": return it.pos === "n" && !!artOf(it.w);
    case "spell": return bare(it.w).length >= 3 && bare(it.w).length <= 16;
    case "cloze": return !!it.ex && uParts(it.ex.de).length === 1 && uParts(it.ex.de)[0].length <= 24;
    case "mecloze": return !!it.me && uParts(it.me.de).length === 1 && uParts(it.me.de)[0].length <= 24;
    case "def2de": return !!it.def;
    case "me": return !!it.me;
    case "audio": return canSay;
    case "tv": return !!(it.kn && D.fam) && knPool(it).length >= 2;
    default: return true;
  }
}
function pickType(it, p, want, ep) {
  // want: "rec" — узнавание; "hard" — самый трудный разрешённый; "prod" — L1→DE; "me" — реплика
  const ok = t => p.types.includes(t) && canType(t, it, p);
  const hi = p.l1 === "def" || p.l1 === "dict";
  if (isLive(it)) return liveType(it, want);
  if (famOn() && it.img && D.locs && D.locs[it.t]) return "show";
  if (want === "rec") { if (D.ev && (gestOf(it) || (famOn() && it.img))) return Math.random() < .8 ? "show" : (canType("tv", it, p) ? "tv" : "show"); if (canType("tv", it, p) && Math.random() < .6) return "tv"; if (ok("img2de") && Math.random() < .5) return "img2de"; if (hi) return ok("def2de") ? "def2de" : (ok("me") ? "me" : "de2l1"); return "de2l1" }
  if (want === "prod") { if (hi) return ok("cloze") ? "cloze" : "me"; return ok("audio") && Math.random() < .3 ? "audio" : "l12de" }
  if (want === "me") { if (ok("mecloze") && Math.random() < .6) return "mecloze"; if (ok("me")) return "me"; return "l12de" }
  let c = p.types.filter(t => ok(t) && t !== "de2l1" && t !== "odd");
  if (ep) c = c.filter(t => !(ep.introUsed && (P.nt[t] || 0) < 5 && ep.introType !== t) || (P.nt[t] || 0) >= 5);
  if (!c.length) return "l12de";
  c.sort((a, b) => RANK[b] - RANK[a]);
  const top = c.slice(0, 3), t = top[Math.random() < .55 ? 0 : Math.floor(Math.random() * top.length)];
  if (ep && (P.nt[t] || 0) < 5) { if (ep.introUsed && ep.introType !== t) return c.find(x => (P.nt[x] || 0) >= 5) || "l12de"; ep.introUsed = true; ep.introType = t }
  return t;
}
function makeCard(type, it, p) {
  if (type === "lsay" || type === "lwrite" || type === "build" || type === "learn") return { type, k: it.k, it };
  const n = Math.max(2, p.opts) - 1, c = { type, k: it.k, it, subAfter: true };
  if (type === "de2l1") { c.q = `<span class="de">${esc(it.w)}</span>`; c.say = it.w; const ds = distractors(it, n, "l1", p.i); c.opts = shuffle([it, ...ds]).map(x => ({ label: x.tr[L], sub: x.w, ok: x.k === it.k })) }
  else if (type === "l12de" || type === "img2de" || type === "audio" || type === "def2de") {
    if (type === "l12de") c.q = `<span class="tr">${esc(it.tr[L])}</span>`;
    if (type === "img2de") c.q = `<img class="pic" src="${it.img}" alt="">`;
    if (type === "audio") { c.q = `<button class="say big" data-say="${esc(it.w)}">🔊 ${U.listen}</button>`; c.auto = it.w }
    if (type === "def2de") c.q = `<span class="sent">${esc(it.def)}</span>`;
    const ds = distractors(it, n, "de", p.i); c.opts = shuffle([it, ...ds]).map(x => ({ label: x.w, sub: type === "audio" ? "" : x.tr[L], ok: x.k === it.k, say: x.w }));
    c.subAfter = true;
  }
  else if (type === "show") {
    const ds = distractors(it, n, "de", p.i);
    c.opts = shuffle([it, ...ds]).map(x => ({ label: x.w, sub: x.tr[L], ok: x.k === it.k, x }));
  }
  else if (type === "tv") {
    const ds = shuffle(knPool(it)).slice(0, Math.max(2, Math.min(3, n)));
    c.q = tvScreen(it.kn, true); c.kind = F().tv; c.opts = shuffle([it, ...ds]).map(x => ({ label: x.w, sub: x.tr[L], ok: x.k === it.k, x }));
    c.onPick = (o, host) => { const scr = host.querySelector(".tvbox"); if (scr) { scr.outerHTML = tvScreen(o.x.kn, false, !o.ok); const nb = host.querySelector(".tvbox"); nb.classList.add("flick", o.ok ? "cheer" : "groan") } };
  }
  else if (type === "article") { const a = artOf(it.w); c.q = `<span class="de">${esc(bare(it.w))}</span>`; c.opts = ["der", "die", "das"].map(x => ({ label: x, ok: x === a })); c.say = bare(it.w) }
  else if (type === "me") { c.q = `<span class="sent">${U.you}: ${gform(blank(it.me.de))}</span>`; c.ctx = "me"; const ds = distractors(it, n, "de", p.i); c.opts = shuffle([it, ...ds]).map(x => ({ label: x.w, sub: x.tr[L], ok: x.k === it.k })); c.subAfter = true }
  else if (type === "cloze" || type === "mecloze") {
    const src = type === "cloze" ? it.ex : it.me, ans = uParts(src.de)[0];
    c.q = `<span class="sent">${type === "mecloze" ? U.you + ": " : ""}${gform(blank(src.de))}</span>`; c.input = ans; c.ctx = type === "cloze" ? "ex" : "me";
    c.hint = (p.l1 === "dict" ? "" : `<div class="tr">${esc(gform(src[L]))}</div>`) + `<small class="mute">${esc(ans[0])}…  (${esc(it.w)})</small>`;
  }
  else if (type === "spell") { const w = bare(it.w); c.q = `<span class="tr">${esc(it.tr[L])}</span>${artOf(it.w) ? ` <small class="mute">(${artOf(it.w)} …)</small>` : ""}`; c.spell = w }
  return c;
}
function makeOdd(t, p) {
  const own = shuffle(t.words.filter(w => word(w.k) && w.first === t.id)).slice(0, 3).map(w => word(w.k));
  const far = shuffle(Object.values(D.lex).filter(x => Math.abs(x.t - t.id) > 10)).slice(0, 1);
  if (own.length < 3 || !far.length) return null;
  return { type: "odd", k: null, it: far[0], q: U.odd, opts: shuffle([...own, far[0]]).map(x => ({ label: x.w, sub: x.tr[L], ok: x === far[0] })), subAfter: true };
}

/* ---------- Отрисовка карточки ---------- */
/* умная проверка ответов (smart.js): таблица форм слов тем — data/forms_<язык>.json */
const FORMS = {};
function formsLoad(tl) { if (FORMS[tl]) return; FORMS[tl] = { f: {} }; fetch(`data/forms_${tl}.json`).then(r => r.ok ? r.json() : null).then(j => { if (j) FORMS[tl] = j }).catch(() => { }) }
const smart = (ans, target, mode) => window.WRSmart ? WRSmart.diag(ans, target, { tl: TL, mode, forms: FORMS[TL], lex: D.lex, L }) : { ok: cmp(ans) === cmp(target), note: "" };
let canSay = !!(window.speechSynthesis && window.SpeechSynthesisUtterance) || typeof Audio !== "undefined";
const NOVOICE = true;   // 11.12: слова не озвучиваем, пока нет своего голосового движка (Sprich-Stimme)
function say(t, g) {
  if (!t || NOVOICE) return;
  const sp = () => {
    if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) return;
    try { const v = voBest(TL); shush(); const u = new SpeechSynthesisUtterance(strip(t)); u.lang = CFG.lang; if (v) u.voice = v; u.rate = .9; speechSynthesis.speak(u) } catch (e) { }
  };
  if (!voPlay(strip(t), TL, g, 1, null, sp)) sp();             /* запись нейросетевого голоса (voice.js), иначе голос браузера */
}
document.addEventListener("click", e => { const b = e.target.closest("[data-say]"); if (b) { e.preventDefault(); e.stopPropagation(); say(b.dataset.say) } }, true);
const sayBtn = t => canSay ? `<button class="say" data-say="${esc(strip(t))}" title="🔊">🔊</button>` : "";
const micB = t => window.micBtn ? micBtn(strip(t), TL) : "";   // 🎤 проверка произношения (pron.js)
function trShown(p) { return p.l1 === "always" || p.l1 === "after" }
function exampleHTML(it, p, which) {
  const src = which === "me" ? it.me : it.ex, pre = which === "me" ? `<b>${U.you}:</b> ` : "";
  if (!src || !src.de) return "";                     // тема базового уровня (7.12): у слова только перевод
  const tr = p.l1 === "dict" ? `<details><summary class="mute">${U.tap}</summary><div class="tr">${esc(gform(src[L]))}</div></details>`
    : (p.l1 === "tap" || p.l1 === "def") ? `<details><summary class="mute">${U.tap}</summary><div class="tr">${esc(gform(src[L]))}</div></details>` : `<div class="tr">${esc(gform(src[L]))}</div>`;
  return `<div>${pre}${gform(src.de)} ${sayBtn(gform(src.de))}${micB(gform(src.de))}</div>${tr}`;
}
function cardHTML(c, p, meta) {
  const nm = D.st.names[c.type], nw = !!nm && (P.nt[c.type] || 0) < 5 && c.type !== "de2l1" && c.type !== "l12de";
  let h = `<div class="card"><div class="kind">${nm ? nm[L] : c.kind || ""}${nw ? ` <span class="new">${U.newType}</span>` : ""}<span style="flex:1"></span>${meta || ""}</div>`;
  const gs = c.it && !["odd", "scene", "article"].includes(c.type) && gestOf(c.it);
  h += `<div class="q ${c.type === "me" || c.type === "cloze" || c.type === "mecloze" || c.type === "def2de" ? "sent" : ""}">${c.q} ${c.say ? sayBtn(c.say) : ""}</div>`;
  if (gs) h += `<div id="gestBox">${gestHTML(c.it)}</div>`;
  if (c.hint) h += `<div style="margin:-6px 0 10px">${c.hint}</div>`;
  if (c.opts) h += `<div class="opts">${c.opts.map((o, i) => `<button class="opt" data-i="${i}">${esc(o.label)}${o.sub && !c.subAfter ? `<small>${esc(o.sub)}</small>` : ""}</button>`).join("")}</div>`;
  if (c.input != null) h += `<div class="row"><input type="text" id="inp" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="${U.type}"><button class="main" id="chk">${U.check}</button></div>`;
  if (c.spell) h += `<div class="slot" id="slot"></div><div class="tiles" id="tiles">${shuffle([...c.spell]).map((ch, i) => `<button data-ch="${esc(ch)}">${ch === " " ? "␣" : esc(ch)}</button>`).join("")}</div><div class="row"><button id="bs">⌫</button><button class="main" id="chk">${U.check}</button></div>`;
  h += `<div id="fb"></div></div>`;
  return h;
}
function feedback(c, ok, p) {
  const it = c.it; if (!it) return "";
  let h = `<div class="fb"><div class="verdict ${ok ? "ok" : "bad"}">${ok ? U.right : U.wrong}</div>${c.diag && c.diag.note ? `<div class="diag">${c.diag.note}</div>` : ""}`;
  if (!ok) h += `<div>${U.correct} <b>${esc(c.input != null ? c.input : c.spell ? c.spell : it.w)}</b>${c.input != null && c.input !== it.w ? ` <small class="mute">(${esc(it.w)})</small>` : ""}</div>`;
  h += `<div style="margin:4px 0"><span class="de">${esc(it.w)}</span> ${sayBtn(it.w)}${micB(it.w)} — <span class="tr">${esc(it.tr[L])}</span></div>`;
  if (it.def && p.i >= 8) h += `<div class="mute"><small>${U.def}:</small> ${esc(it.def)}</div>`;
  if (c.type === "tv" && it.kn) h += `<div style="margin-top:6px">${knLine(it.kn)}</div>`;
  else h += `<div style="margin-top:6px">${exampleHTML(it, Object.assign({}, p, { l1: p.l1 === "always" || p.l1 === "after" ? "always" : p.l1 }), c.ctx === "me" ? "me" : "ex")}</div>`;
  return h + `</div>` + (it.dv && D.fam ? `<div id="sofa"></div>` : "");
}
/* Показ карточки; resolve({ok}) по первой попытке */
function runCard(host, c, p, meta) {
  return new Promise(res => {
    try { if (localStorage.getItem("wr_debug")) window.__card = c } catch (e) { }
    if (["show", "lsay", "lwrite", "build", "learn"].includes(c.type)) return runPlain(host, c, p, meta, res);   // простая карточка без сцены (05.12)
    host.innerHTML = cardHTML(c, p, meta); try { if (localStorage.getItem('wr_debug')) window.__card = c } catch (e) { }
    if (c.auto) setTimeout(() => say(c.auto), 250);
    if ($("#hintg")) $("#hintg").onclick = () => { c.hinted = true; $("#gestBox").innerHTML = gestHTML(c.it) };
    if (P.nt[c.type] == null) P.nt[c.type] = 0;
    const done = ok => {
      P.nt[c.type] = (P.nt[c.type] || 0) + 1; famAnswer(ok);
      $("#fb").innerHTML = feedback(c, ok, p) + `<div class="row" style="margin-top:10px"><button class="main" id="nx">${U.next}</button>${c.it && c.it.dv && D.fam ? `<button id="sofaB">🛋 ${F().sofa}</button>` : ""}</div>`;
      if (c.it) say(c.it.w);
      if ($("#sofaB")) $("#sofaB").onclick = () => { $("#sofaB").remove(); sofa($("#sofa"), c.it) };
      const nx = $("#nx"); nx.focus(); nx.onclick = () => res({ ok });
    };
    if (c.opts) $$(".opt").forEach(b => b.onclick = () => {
      if (host.dataset.answered) return; host.dataset.answered = 1;
      const o = c.opts[+b.dataset.i];
      $$(".opt").forEach((x, i) => { x.disabled = true; const oo = c.opts[i]; if (oo.ok) x.classList.add("ok"); if (c.subAfter && oo.sub) x.insertAdjacentHTML("beforeend", `<small>${esc(oo.sub)}</small>`) });
      if (!o.ok) b.classList.add("bad");
      if (c.onPick) c.onPick(o, host);
      done(o.ok);
    });
    if (c.input != null) {
      const inp = $("#inp"); inp.focus();
      const go = () => { if (host.dataset.answered || !inp.value.trim()) return; host.dataset.answered = 1; inp.disabled = true; $("#chk").disabled = true; c.diag = smart(inp.value, c.input, "form"); done(c.diag.ok) };
      $("#chk").onclick = go; inp.onkeydown = e => { if (e.key === "Enter") go() };
    }
    if (c.spell) {
      let s = ""; const slot = $("#slot"), used = [];
      $$("#tiles button").forEach(b => b.onclick = () => { if (b.disabled) return; s += b.dataset.ch; used.push(b); b.disabled = true; slot.textContent = s });
      $("#bs").onclick = () => { if (!used.length) return; const b = used.pop(); b.disabled = false; s = s.slice(0, -1); slot.textContent = s };
      $("#chk").onclick = () => { if (host.dataset.answered || !s) return; host.dataset.answered = 1; $$("#tiles button,#bs,#chk").forEach(b => b.disabled = true); done(s === c.spell) };
    }
    delete host.dataset.answered;
  });
}
/* Очередь карточек: первая попытка — в балл, ошибка возвращается в конце */
async function runDeck(host, cards, p, onEach) {
  const q = cards.slice(), first = new Map(); let i = 0;
  while (q.length) {
    const c = q.shift(); i++;
    const meta = `<small>${i <= cards.length ? i + "/" + cards.length : "↻ " + (q.length + 1)}</small>`;
    const r = await runCard(host, c, p, meta);
    if (!first.has(c)) { first.set(c, r.ok); onEach && onEach(c, r.ok) }
    if (!r.ok) { const again = c.opts ? Object.assign({}, c, { opts: shuffle(c.opts) }) : Object.assign({}, c); first.set(again, false); q.push(again) }
    save();
  }
  const res = cards.map(c => first.get(c));
  return { ok: res.filter(Boolean).length, all: cards.length, bad: cards.filter(c => first.get(c) === false).map(c => c.it && c.it.w).filter(Boolean) };
}

/* ---------- Семья на диване: каналы Lindenbrück, диалоги, свободный ответ ---------- */
const F = () => (D.fam && D.fam.ui[L]) || {};
const famImg = (who, emo) => `img/fam/${L}/${who}${emo ? "_" + emo : ""}.webp?v=3d3`;
const nick = who => ((D.fam.chars[who] || {}).nick || {})[L] || who;
function knPool(it) { return Object.values(D.lex).filter(x => x.kn && x.k !== it.k && !similar(x.tr[L], it.tr[L]) && cmp(x.w) !== cmp(it.w)).sort((a, b) => (a.t === it.t ? 0 : 1) - (b.t === it.t ? 0 : 1)).slice(0, 12) }
function knCap(kn) { const radio = kn.ch === "radio"; return `${(D.fam.channels || {})[kn.ch] || "📺"} ${esc(kn.cap)}` }
function tvScreen(kn, gap, wrong) {
  const radio = kn.ch === "radio" || kn.ch === "ratgeber" || kn.ch === "hoerspiel";
  return `<div class="tvbox ${radio ? "radio" : "tv"}"><div class="tvscr"><div class="tvch">${knCap(kn)}</div>
    <div class="tvsub">${gap ? blank(kn.de) : kn.de}</div><div class="tvtr">${esc(kn[L])}</div>${wrong ? `<div class="tvwrong">${F().wrongCh}</div>` : ""}</div>${radio ? `<div class="dial"><i></i></div>` : `<div class="knobs"><i></i><i></i></div>`}${famOn() ? `<div class="viewers">${FAM6.map((w, i) => `<img src="${famImg(w, "head")}" style="--i:${i}" alt="">`).join("")}</div>` : ""}</div>`;
}
function knLine(kn) { return `<div class="knline"><small class="mute">${knCap(kn)}</small><div>${kn.de} ${sayBtn(kn.de)}</div><div class="tr">${esc(kn[L])}</div></div>` }
function bubble(who, txt, emo, extra, delay) {
  const st = delay ? ` style="--d:${delay}s"` : "";
  return `<div class="bub ${emo ? "big" : ""}"${st}><img class="${emo ? "emo" : "ava"}" src="${famImg(who, emo || "head")}" alt=""><div class="btx"><b>${esc(nick(who))}</b><div>${esc(gform(txt))}</div>${extra || ""}</div></div>`;
}
const fill = (s, fix) => String(s).replace(/\{fix\}/g, fix || "");
let sofaN = 0;
function reaction(res, dv, tries) {
  const R = D.fam.react, rule = res.r || {}, fix = res.fix || rule.fix || "";
  let item;
  if (res.t !== "ok" && tries >= 2) item = R.again[sofaN % R.again.length];
  else if (rule.say) item = rule.say;
  else { const a = R[res.t] || R.miss; item = a[sofaN % a.length] }
  sofaN++;
  const okk = res.t === "ok", emo = okk ? "joy" : "told";
  let h = bubble(item.who, fill(item[L], fix), emo);
  if (item.then && sofaN % 3 === 1) h += bubble(item.then.who, fill(item.then[L], fix), okk ? "wow" : "facepalm", "", 0.9);
  return h;
}
function sofa(box, it) {
  const dv = it.dv, f = F(); if (!box || !dv) return;
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  box.innerHTML = `<div class="sofa"><div class="kind">🛋 ${f.sofaT} · <span class="de">${esc(it.w)}</span></div>
    ${dv.lines.map((x, i) => bubble(x.who, x[L], null, "", i*0.7)).join("")}${bubble(dv.ask.who, dv.ask[L], null, `<div class="frame"><small class="mute">${f.frame}:</small> <span class="de">${esc(dv.frame)}</span></div>`, dv.lines.length*0.7)}
    <div class="row ans"><input type="text" id="sfi" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="${f.answer}">
    ${SR ? `<button id="sfm" title="${f.mic}">🎤</button>` : ""}<button class="main" id="sfc">${f.check}</button></div>
    <p class="mute" id="sfn"></p><div id="sfr"></div><div class="row"><button class="ghost" id="sfs"><small>${f.sample}</small></button></div></div>`;
  const inp = $("#sfi"); let voice = false, tries = 0, solved = false;
  inp.oninput = () => { voice = false }; inp.focus();
  const go = () => {
    if (solved) return;
    const res = WRCheck.check(inp.value, dv.rules, { voice }); tries++;
    $("#sfr").innerHTML = reaction(res, dv, tries) + (res.t === "ok" ? sampleHTML(dv) : `<p class="mute">${f.tryAgain}</p>`);
    if (res.t === "ok") { solved = true; P.xp += 2; save(); say(inp.value) }
  };
  $("#sfc").onclick = go; inp.onkeydown = e => { if (e.key === "Enter") go() };
  $("#sfs").onclick = () => { const g = D.fam.react.giveup[0]; $("#sfr").innerHTML = bubble(g.who, g[L], "joy") + sampleHTML(dv); say(dv.sample.de) };
  if (SR && $("#sfm")) $("#sfm").onclick = () => {
    try {
      const r = new SR(); r.lang = CFG.lang; r.interimResults = false; r.maxAlternatives = 1;
      $("#sfn").textContent = f.listening; $("#sfm").classList.add("on");
      r.onresult = e => { inp.value = e.results[0][0].transcript; voice = true; $("#sfn").textContent = f.heard };
      r.onerror = () => { $("#sfn").textContent = f.noMic }; r.onend = () => { const m = $("#sfm"); if (m) m.classList.remove("on") };
      r.start();
    } catch (e) { $("#sfn").textContent = f.noMic }
  };
}
const FAM6 = ["vitya", "danya", "irina", "igor", "nika", "lyuda"], ADULT6 = FAM6;
const famOn = () => !!(D.fam && P && !P.famOff);
const pick = a => a[Math.floor(Math.random()*a.length)];
let streakN = 0;
function famAnswer(ok, quiet) {      // маленькая реакция семьи на каждый ответ + серии 3/5/10
  if (!famOn() || !D.fam.mini) return;
  streakN = ok ? streakN + 1 : 0;
  const M = D.fam.mini, s = { 3: "s3", 5: "s5", 10: "s10" }[streakN] || (streakN > 10 && streakN % 5 === 0 ? "s10" : null);
  if (s) confetti(streakN >= 10 ? 70 : 40);      // герои больше не выскакивают снизу (05.12) — только конфетти на сериях
}
function famPop(item, emo) {
  document.querySelectorAll(".fpop").forEach(x => x.remove());
  const d = document.createElement("div"); d.className = "fpop";
  d.innerHTML = `<div class="fbt">${esc(item.txt || gform(item[L]))}</div><img src="${famImg(item.who, emo)}" alt="">`;
  document.body.appendChild(d); setTimeout(() => d.classList.add("out"), 2300); setTimeout(() => d.remove(), 2800);
}
function confetti(n) {
  if (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const box = document.createElement("div"); box.className = "confetti";
  const cols = ["#f5a623", "#e2669a", "#46a58f", "#6c9bd2", "#fdd835", "#e8604c"];
  box.innerHTML = Array.from({ length: n }, () => `<i style="left:${Math.random()*100}%;background:${pick(cols)};--dx:${(Math.random()*2 - 1)*80}px;--r:${Math.random()*720 - 360}deg;animation-delay:${Math.random()*0.4}s;animation-duration:${1.6 + Math.random()*1.2}s"></i>`).join("");
  document.body.appendChild(box); setTimeout(() => box.remove(), 3400);
}
/* ---------- Сценка: семья показывает слово, рисунок рисуется мелками, варианты — от членов семьи ---------- */
const FG = { danya: "m", nika: "f", irina: "f", igor: "m", lyuda: "f", vitya: "m", malysh: "m" };
const gformG = (s, g) => String(s || "").replace(/\{([^}|]*)\|([^}]*)\}/g, (m, a, b) => g === "f" ? b : a);
const reduced = () => window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
function bubbleRaw(who, html, src, big, delay) {
  return `<div class="bub ${big ? "big" : ""}"${delay ? ` style="--d:${delay}s"` : ""}><img class="${big ? "emo" : "ava"}" src="${src || famImg(who, "head")}" alt=""><div class="btx"><b>${esc(nick(who))}</b><div>${html}</div></div></div>`;
}
function typeText(el, s, cps) {
  if (reduced()) { el.textContent = s; return }
  let i = 0; el.classList.add("typing");
  const tick = () => { if (!el.isConnected) return; el.textContent = s.slice(0, ++i); if (i < s.length) setTimeout(tick, cps || 38); else el.classList.remove("typing") };
  tick();
}
const svgCache = {};
const svgOf = src => svgCache[src] || (svgCache[src] = fetch(src.replace(/\.webp$/, ".svg")).then(r => r.ok ? r.text() : null).catch(() => null));
function drawPic(el, src, crayon, speed) {       // рисунок мелками появляется штрих за штрихом; мелок ездит по линии (speed: во сколько раз быстрее)
  return new Promise(async done => {
    if (!el) return done();
    const txt = await svgOf(src);
    if (!txt) { el.insertAdjacentHTML("afterbegin", `<img src="${src}" alt="">`); return done() }
    el.insertAdjacentHTML("afterbegin", txt);
    const svg = el.querySelector("svg"); if (!svg) return done(); svg.removeAttribute("width"); svg.removeAttribute("height");
    if (reduced() || !svg.animate) return done();
    const sp = speed || 1;
    const items = [...svg.querySelectorAll("path,circle,rect,ellipse,text")].filter(x => !x.closest("defs") && !x.closest("clipPath")).slice(2);
    const lens = items.map(e => { try { return e.getTotalLength ? e.getTotalLength() : 0 } catch (x) { return 0 } });
    const total = lens.reduce((a, b) => a + Math.min(b, 300) + 20, 0) || 1, T = 1300/sp; let t = 0; const plan = [];
    items.forEach((e, i) => {
      const Ln = lens[i], fl = e.getAttribute("fill"), st = e.getAttribute("stroke"), dur = Math.max(50/sp, (Math.min(Ln, 300) + 20)/total*T);
      if (st && st !== "none" && Ln > 0) {
        e.style.strokeDasharray = Ln; e.style.strokeDashoffset = Ln;
        e.animate([{ strokeDashoffset: Ln }, { strokeDashoffset: 0 }], { duration: dur, delay: t, fill: "forwards" });
        if (fl && fl !== "none") { e.style.fillOpacity = 0; e.animate([{ fillOpacity: 0 }, { fillOpacity: 1 }], { duration: 250/sp, delay: t + dur*0.6, fill: "forwards" }) }
        plan.push({ e, t0: t, dur, Ln, col: st });
      } else { e.style.opacity = 0; e.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 220/sp, delay: t, fill: "forwards" }) }
      t += dur*0.9;
    });
    const t0 = performance.now(), end = t + 200/sp; let k = 0;
    if (crayon) crayon.style.display = "block";
    const tick = now => {
      if (!el.isConnected) return done();
      const el_ = now - t0;
      while (k < plan.length - 1 && el_ > plan[k].t0 + plan[k].dur) k++;
      const it = plan[k];
      if (crayon && it) {
        const fr = Math.min(1, Math.max(0, (el_ - it.t0)/it.dur)), pt = it.e.getPointAtLength(it.Ln*fr), w = svg.clientWidth/200;
        crayon.style.transform = `translate(${pt.x*w}px,${pt.y*w}px) rotate(-38deg)`; crayon.style.setProperty("--c", it.col);
      }
      if (el_ < end) requestAnimationFrame(tick); else { if (crayon) crayon.style.display = "none"; done() }
    };
    requestAnimationFrame(tick);
  });
}
const EV = "img/fam/ev/";
const evBlobs = {};
async function evURL(name, fresh) {      // разовые сцены — новый blob-адрес, чтобы ролик начинался сначала
  if (!evBlobs[name]) evBlobs[name] = fetch(EV + name + ".webp?v=2").then(r => r.blob()).catch(() => null);
  const b = await evBlobs[name]; return b ? (fresh ? URL.createObjectURL(b) : (b.__u || (b.__u = URL.createObjectURL(b)))) : EV + name + ".webp?v=2";
}
function runShow(host, c, p, meta, res) {
  const sid = String(Math.random()); host.dataset.sid = sid;
  const Q = q => host.dataset.sid === sid ? host.querySelector(q) : null;
  const alive = () => host.isConnected && host.dataset.sid === sid;
  const it = c.it, f = F(), g = gestOf(it), E = D.ev, M = D.fam.mini;
  // кто говорит: вступление и три версии из разных мест комнаты, чтобы пузыри не наезжали друг на друга
  const zones = shuffle([["vitya", "danya"], ["irina", "igor"], ["lyuda", "nika"]]).map(z => shuffle(z));
  const props = c.opts.slice(0, 3).map((o, i) => ({ o, who: zones[i][0] }));
  const introWho = zones[Math.floor(Math.random()*3)][1];
  P.nt.show = (P.nt.show || 0) + 1;
  host.innerHTML = `<div class="card show"><div class="kind">${esc(f.tableT)}<span style="flex:1"></span>${meta || ""}</div>
    <div class="eve" id="eve" style="aspect-ratio:${E.w}/${E.h}"><img class="bg on" id="evbg" alt="">
      ${it.img ? `<div class="closeup" id="draw"><i class="crayon" id="crayon"></i></div>` : ""}
      ${g ? `<div class="gclip" id="gclip"><img src="${gestSrc(g.g)}" alt=""></div>` : ""}
      <div class="bubbles" id="bubbles"></div><span class="zoomhint">🔍</span></div><div id="fb"></div></div>`;
  const setBg = async (name, fresh) => { const u = await evURL(name, fresh); const bg = Q("#evbg"); if (bg) bg.src = u };
  ["done", "still", ...props.map(x => "talk_" + x.who), "talk_" + introWho, "cheer", "tv"].forEach(n => evURL(n));
  const pct = (xy, dy) => ({ x: xy[0]/E.w*100, y: (xy[1] + (dy || 0))/E.h*100 });
  const bubbleAt = (who, html, cls, extra) => {      // комиксовый пузырь над головой говорящего
    const h = who === "tv" ? pct(E.tv, 70) : pct(E.heads[who]); const bx = who === "tv" ? Math.min(66, Math.max(34, h.x)) : Math.min(78, Math.max(22, h.x));
    const d = document.createElement("div"); d.className = "cb " + (cls || ""); d.dataset.who = who;
    const ew = (Q("#eve") || {}).clientWidth || 360;
    d.style.left = bx + "%"; d.style.bottom = (100 - h.y + 3) + "%"; d.style.setProperty("--tx", ((h.x - bx)/100*ew) + "px");
    d.innerHTML = html + (extra || ""); const box = Q("#bubbles"); if (!box) return d;
    if (d.textContent.length > 46) d.classList.add("long");
    box.appendChild(d);
    const fit = () => {     // не вылезать за край кадра: если сверху не помещается — пузырь под головой, хвостик вверх
      if (d.offsetTop >= 2) return;
      d.classList.add("below"); d.style.bottom = ""; d.style.top = (h.y + (who === "tv" ? 0 : 4)) + "%";
      const over = d.offsetTop + d.offsetHeight - box.clientHeight + 2; if (over > 0) d.style.top = Math.max(2, d.offsetTop - over) + "px";
    };
    fit(); setTimeout(fit, 60); return d;
  };
  const clearB = keep => { const box = Q("#bubbles"); if (box) [...box.children].forEach(x => { if (!keep || !keep.includes(x)) { x.classList.add("gone"); setTimeout(() => x.remove(), 350) } }) };
  const line = (arr, who) => (arr.find(x => x.who === who) || pick(arr))[L];
  if (Q("#eve")) Q("#eve").onclick = e => { if (!e.target.closest(".cb")) zoomSheet(Q("#draw")) };
  let answered = false;
  const pickProp = (i, el) => {
    if (answered) return; answered = true; const x = props[i], ok = x.o.ok, right = props.find(y => y.o.ok);
    Q("#bubbles").querySelectorAll(".cb.prop").forEach(b => { b.classList.add(+b.dataset.i === i ? (ok ? "ok" : "bad") : (props[+b.dataset.i].o.ok ? "ok" : "dim")) });
    famAnswer(ok, true); say(it.w);
    setTimeout(() => {
      if (!alive()) return;
      clearB([...Q("#bubbles").querySelectorAll(".cb.ok")]);
      if (ok) { setBg("cheer"); bubbleAt(x.who, esc(line(M.ok, x.who)), "say") }
      else {
        setBg("oops_" + x.who); bubbleAt(x.who, esc(line(M.bad, x.who)), "say");
        setTimeout(() => { if (!alive()) return; setBg("talk_" + right.who); bubbleAt(right.who, esc(f.itIs.replace("{w}", it.w).replace("{tr}", it.tr[L])), "say") }, 1500);
      }
    }, 600);
    const tvT = ok ? 2300 : 3600;
    setTimeout(() => {                               // включается телевизор с цитатой
      if (!alive()) return; clearB(); setBg("tv", true);
      if (it.kn) { bubbleAt("tv", `<small>${knCap(it.kn)}</small><div class="de">${it.kn.de}</div><div class="tr">${esc(it.kn[L])}</div>`, "tvb"); setTimeout(() => say(it.kn.de), 500) }
      setTimeout(talk, it.kn ? 3200 : 800);
    }, tvT);
    const talk = () => {                             // семья обсуждает слово
      if (!alive()) return;
      const a = g && FAM6.includes(g.who) ? g.who : pick(ADULT6), b = pick(ADULT6.filter(w => w !== a));
      clearB(); setBg("talk_" + a);
      bubbleAt(a, `<div class="de">${gformG(it.ex.de, FG[a])}</div><div class="tr">${esc(gformG(it.ex[L], FG[a]))}</div>`, "say"); say(gformG(it.ex.de, FG[a]).replace(/<[^>]+>/g, ""), FG[a]);
      setTimeout(() => {
        if (!alive()) return; clearB(); setBg("talk_" + b);
        const me = gformG(it.me.de, FG[b]);
        bubbleAt(b, `<div class="de">${me}</div><div class="tr">${esc(gformG(it.me[L], FG[b]))}</div>`, "say"); say(me.replace(/<[^>]+>/g, ""), FG[b]);
        const fb = Q("#fb"); if (!fb) return;
        fb.innerHTML = `<div class="row" style="margin-top:12px"><button class="main" id="nx">${U.next}</button>${it.dv ? `<button id="sofaB">🛋 ${f.sofa}</button>` : ""}<button class="ghost" id="rp"><small>↻ ${esc(it.w)}</small></button></div><div id="sofa"></div>`;
        Q("#nx").onclick = () => res({ ok });
        Q("#rp").onclick = () => say(it.w);
        if (Q("#sofaB")) Q("#sofaB").onclick = () => { Q("#sofaB").remove(); sofa(Q("#sofa"), it) };
      }, 3600);
    };
  };
  const offer = () => {
    if (!alive()) return;
    setBg("talk_" + introWho);
    const ib = bubbleAt(introWho, esc(f.intro.replace("{tr}", it.tr[L])), "say intro");
    props.forEach((x, i) => setTimeout(() => {
      if (!alive()) return;
      if (i === 0) { ib.classList.add("gone"); setTimeout(() => ib.remove(), 350) }
      if (!answered) setBg("talk_" + x.who);
      const b = bubbleAt(x.who, `<span class="tw"></span>`, "prop"); b.dataset.i = i;
      if (answered) { b.querySelector(".tw").textContent = x.o.label; b.classList.add(x.o.ok ? "ok" : "dim"); return }
      typeText(b.querySelector(".tw"), x.o.label, 55); b.onclick = () => pickProp(i, b);
      if (i === props.length - 1) setTimeout(() => { if (!answered && alive()) setBg("still") }, 1800);
    }, 2200 + i*1500));
  };
  const finished = () => {
    if (!alive()) return;
    setBg("done", true);
    const cu = Q("#draw");
    if (cu) {   // лист с рисунком ложится на стол
      const q = E.sheet, cx = (q[0][0] + q[2][0])/2, cy = (q[0][1] + q[2][1])/2, tw = (q[1][0] - q[0][0])*1.5;
      Object.assign(cu.style, { left: (cx - tw/2)/E.w*100 + "%", top: (cy - tw*0.6)/E.h*100 + "%", width: tw/E.w*100 + "%" }); cu.classList.add("ontable");
    }
    setTimeout(() => { const gc = Q("#gclip"); if (gc) gc.classList.add("on") }, 900);
    setTimeout(offer, reduced() ? 100 : 1700);
  };
  if (reduced() || !it.img) { setBg("still"); if (it.img) drawPic(Q("#draw"), it.img).then(finished); else finished(); return }
  setBg("draw", true);
  setTimeout(() => drawPic(Q("#draw"), it.img, Q("#crayon")).then(finished), 300);
}
/* ---------- Отработка в месте действия темы: Малыш рисует (лист к себе), трое вокруг предлагают версии ---------- */
const locBlobs = {};
async function locURL(tid, name, fresh) {
  const key = tid + "/" + name, url = `img/loc/T${pad(tid)}/${name}.webp?v=1`;
  if (!locBlobs[key]) locBlobs[key] = fetch(url).then(r => r.ok ? r.blob() : null).catch(() => null);
  const b = await locBlobs[key]; return b ? (fresh ? URL.createObjectURL(b) : (b.__u || (b.__u = URL.createObjectURL(b)))) : url;
}
/* Отработка в локации — диалог: Малыш рисует и лепечет, взрослые спрашивают, узнают слово и по очереди предлагают перевод.
   Реплика уходит, у говорящего остаётся его вариант. Когда все три на экране, Малыш торопит: выбирай. Потом реакция, примеры, дальше — само. */
let SLOW = false;                                    // «Не спеши»: всё замирает, пока не отпустишь
const nap = (ms, ok, ff) => new Promise(r => { let left = reduced() ? Math.min(ms, 250) : ms;
  const step = () => { if (!ok()) return r(false); if (ff && ff()) return r(true); if (SLOW) return setTimeout(step, 200); if (left <= 0) return r(true); const d = Math.min(100, left); left -= d; setTimeout(step, d) }; step() });
const DLG = {
  ru: { what: ["Что рисуешь, малыш?", "Ого, что это у тебя?", "Покажи, что там?"], like: ["Похоже на «%»!", "По-моему, это «%».", "Это же «%»!"],
    o1: { de: "А по-немецки это будет «%»?", en: "А по-английски это будет «%»?" }, o2: ["Да нет, это точно «%»!", "Не-не, это «%»!"],
    o3: { f: "Я точно учила, что это «%»!", m: "Я точно учил, что это «%»!" }, dog: ["Гав! «%»! Гав!", "Вуф… «%»?", "Р-р-гав! «%»!"],
    urge: ["Ну? Ну-у! 👆", "Тыкни! Тык-тык! 👆", "Давай-давай! 👆", "Ты! Ты! Выбияй! 👆"], slow: "Не спеши", go: "Поехали", prev: "Предыдущее слово", next: "Следующее слово" },
  uk: { what: ["Що малюєш, малий?", "Ого, що це в тебе?", "Покажи, що там?"], like: ["Схоже на «%»!", "По-моєму, це «%».", "Це ж «%»!"],
    o1: { de: "А німецькою це буде «%»?", en: "А англійською це буде «%»?" }, o2: ["Та ні, це точно «%»!", "Не-не, це «%»!"],
    o3: { f: "Я точно вчила, що це «%»!", m: "Я точно вчив, що це «%»!" }, dog: ["Гав! «%»! Гав!", "Вуф… «%»?", "Р-р-гав! «%»!"],
    urge: ["Ну? Ну-у! 👆", "Тицяй! Тиць-тиць! 👆", "Давай-давай! 👆", "Ти! Ти! Обияй! 👆"], slow: "Не спіши", go: "Поїхали", prev: "Попереднє слово", next: "Наступне слово" } };
const DL = () => DLG[L] || DLG.uk, GEN = { rosa: "f", amir: "m" };
const clTr = t => String(t || "").replace(/\s*\([^)]*\)/g, "").replace(/[«»]/g, "").replace(/[?？]\s*$/, "").trim();   // перевод без скобок и кавычек
const fillQ = (tpl, x) => tpl.split("%").map(esc).join(`<b>${esc(x)}</b>`);
function baby(tr) {       // детский лепет: обрывки слова на родном
  const w = String(tr || "").toLowerCase().split(/[\s,(/-]+/).filter(Boolean)[0] || "ня", V = /[аеёиоуыэюяіїєaeiou]/;
  let i = 0; while (i < w.length - 1 && !V.test(w[i])) i++;
  const a = w.slice(0, i + 1); let j = i + 1; while (j < w.length - 1 && !V.test(w[j])) j++; const b = w.slice(i + 1, j + 1) || a;
  const A = a[0].toUpperCase() + a.slice(1), rude = /^(ка|пи|пу|ко|сс|ср|жо)$/;
  if (rude.test(a) || rude.test(b)) return pick([`${A}… ${A}! 🖍`, `Ата! ${a}… ня!`, `${A}-${A}! Ня!`]);
  return pick([`${A}-${a}! ${b}-${b}…`, `${A}… ${a}${b}! 🖍`, `${A}-${A}! Ня!`, `Ата… ${a}-${a}${b}!`]);
}
function slowBtnHTML() { return `<button class="ghost slow ${SLOW ? "on" : ""}" id="slow" title="${SLOW ? DL().go : DL().slow}">${SLOW ? "▶" : "⏸"}<span class="lbl"> ${SLOW ? DL().go : DL().slow}</span></button>` }
function bindSlow(onResume) { const b = $("#slow"); if (b) b.onclick = () => { SLOW = !SLOW; b.outerHTML = slowBtnHTML(); bindSlow(onResume); if (!SLOW && onResume) onResume() } }
/* ---------- Живая сцена (тема с локацией): Малыш рисует, вокруг меняются персонажи ----------
   Фон — комната с Малышом (клипы k_*), персонажи — отдельные спрайты той же камеры. Сцена живёт между карточками:
   кто-то уходит, кто-то приходит, звонит телефон и дверь, котик засыпает, щенок прибегает с игрушкой. */
const HUMANS = ["danya", "nika", "irina", "igor", "lyuda", "vitya", "rosa", "amir"], PETS = ["dog", "cat"];
let SCN = null, AUD = null;
const DX = () => (D.dlg && (D.dlg[L] || D.dlg.uk)) || null, PERS = w => ((D.dlg || {}).persona || {})[w] || "host";
const isPet = w => PETS.includes(w), PEEK = [-1.45, -1.85];   // заглянувший стоит в проёме, чуть в комнате
/* 24.12: koch (Frau Koch), sofia, maya — роли текстов тем, которых нет в heroes.json: их реплики звучали мужским голосом */
function gsex(w) { return (D.spr && D.spr[w] && D.spr[w].g) || (/^(rosa|nika|irina|lyuda|koch|sofia|maya)$/.test(w) ? "f" : "m") }
function linePool(key, who) { const x = DX()[key]; if (Array.isArray(x)) return x; const p = PERS(who); return [...(x["*"] || []), ...(x[p] || []), ...(x[p] || [])] }
function line(key, who, word) {
  const tpl = gformG(pick(linePool(key, who)).replace("{lang}", DX().lang[TL] || DX().lang.de), gsex(who));
  return word === undefined ? esc(tpl) : fillQ(tpl, word);
}
// звуки сцены — синтез, без файлов
function sfx(kind) {
  try {
    AUD = AUD || new (window.AudioContext || window.webkitAudioContext)(); const a = AUD, t0 = a.currentTime;
    const tone = (f0, f1, t, dur, type, vol) => { const o = a.createOscillator(), g = a.createGain(); o.type = type; o.frequency.setValueAtTime(f0, t0 + t); if (f1) o.frequency.exponentialRampToValueAtTime(f1, t0 + t + dur);
      g.gain.setValueAtTime(vol, t0 + t); g.gain.exponentialRampToValueAtTime(0.0008, t0 + t + dur); o.connect(g); g.connect(a.destination); o.start(t0 + t); o.stop(t0 + t + dur + 0.02) };
    if (kind === "bell") { tone(880, 0, 0, 0.9, "sine", .16); tone(660, 0, .45, 1.1, "sine", .16) }
    if (kind === "creak") { tone(150, 95, 0, .7, "sawtooth", .035); tone(230, 140, .05, .6, "triangle", .03) }
    if (kind === "ring") for (let k = 0; k < 6; k++) tone(k % 2 ? 1150 : 950, 0, k*.12, .11, "square", .035);
    if (kind === "squeak") { tone(900, 1700, 0, .12, "sine", .1); tone(900, 1700, .18, .12, "sine", .1) }
    if (kind === "pop") tone(500, 900, 0, .08, "sine", .06);
  } catch (e) { }
}
function locProj(E, p) {
  const c = E.cam, cp = Math.cos(c.pitch), sp = Math.sin(c.pitch), d = [0, -sp, -cp], r = [1, 0, 0];
  const u = [r[1]*d[2] - r[2]*d[1], r[2]*d[0] - r[0]*d[2], r[0]*d[1] - r[1]*d[0]], q = [p[0] - c.center[0], p[1] - c.center[1], p[2] - c.center[2]];
  const uu = q[0]*r[0] + q[1]*r[1] + q[2]*r[2], vv = q[0]*u[0] + q[1]*u[1] + q[2]*u[2];
  return [c.W/2 + uu/c.half*(c.H/2), c.H/2 - vv/c.half*(c.H/2)];
}
/* шапки Санты со 2 декабря по 7 января (как hatsOn в site.js; ?xmas=1 / 0) */
const HAT = (() => { const q = location.search.match(/[?&]xmas=([01])/); if (q) return q[1] === "1"; let md = "";
  try { md = new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Kyiv" }).format(new Date()).slice(5) } catch (e) { md = new Date().toISOString().slice(5, 10) } return md >= "12-02" || md <= "01-07" })();
const sprURL = (who, anim) => clipURL(`img/loc/${HAT && !/^(cat|dog|table)/.test(who) ? "sp_x" : "sp"}/${who}_${anim}.webp?v=1`);
const bgURL = (tid, name, fresh) => clipURL(`img/loc/T${pad(tid)}/${name}.webp?v=1`, fresh);

function newScene(tid) {
  const E = D.locs[tid], at = E.asset || tid, eve = document.createElement("div");
  eve.className = "eve live"; eve.style.aspectRatio = `${E.w}/${E.h}`;
  const db = E.door.box;
  const tz = 10 + Math.round(locProj(E, [0, 0, 0.55])[1]);
  eve.innerHTML = `<img class="bg on" data-k="A" alt="" ${E.room ? `src="img/loc/T${pad(at)}/room.webp?v=1"` : ""}><img class="bg" data-k="B" alt="">
    ${E.room ? `<img class="ktable" alt="" src="img/loc/sp/table.webp?v=1" style="z-index:${tz}">` : ""}
    <img class="door" alt="" src="img/loc/T${pad(at)}/door_0.webp?v=1" style="left:${db[0]/E.w*100}%;top:${db[1]/E.h*100}%;width:${(db[2] - db[0])/E.w*100}%">
    <div class="kidsheet" data-sheet></div><div class="actors"></div><div class="bubbles"></div>`;
  const S = { tid, at, E, eve, actors: {}, front: "A", busy: 0, tz };
  if (E.room) eve.querySelector("[data-sheet]").style.zIndex = tz + 1;
  for (let k = 0; k < E.door.n; k++) clipURL(`img/loc/T${pad(at)}/door_${k}.webp?v=1`);
  if (!E.room) ["k_draw", "k_done", "k_hold", "k_cheer"].forEach(n => bgURL(at, n));
  // стартовый состав: двое людей и один зверь
  const hs = shuffle(HUMANS.slice()); spawn(S, hs[0], "L"); spawn(S, hs[1], "R"); spawn(S, pick(PETS), "P");
  return S;
}
function sceneBg(S, name, fresh) {
  if (S.E.room) {                // рисующий — спрайт: рисует / держит лист / радуется
    const d = S.drawer; if (!d) return Promise.resolve(); const pet = isPet(d.who);
    animActor(d, name === "k_draw" ? "draw" : name === "k_cheer" ? (d.who === "malysh" || pet ? "cheer" : "hold") : (pet ? "sit" : "hold"), false);
    return Promise.resolve();
  }
  return bgURL(S.at, name, fresh).then(u => {
    const back = S.front === "A" ? "B" : "A", nb = S.eve.querySelector(`.bg[data-k="${back}"]`), fb = S.eve.querySelector(`.bg[data-k="${S.front}"]`);
    nb.onload = () => { nb.classList.add("on"); fb.classList.remove("on"); S.front = back }; nb.src = u;
  });
}
function slotXZ(S, slot) { const E = S.E; return slot === "D" ? [0, -0.75] : slot === "DP" ? [0.05, 0.66] : slot === "door" ? E.door.at : slot === "offR" ? [3.2, -0.5] : slot === "offP" ? [3.0, 0.75] : E.slots[slot] }
function placeActor(S, a, xz, ms) {
  const E = S.E, sp = D.spr[a.who], f = locProj(E, [xz[0], 0, xz[1]]);
  a.x = xz[0]; a.z = xz[1]; a.fx = f[0]; a.fy = f[1];
  a.el.style.transition = ms ? `left ${ms}ms linear, top ${ms}ms linear` : "none";
  a.el.style.left = (f[0] - sp.foot[0])/E.w*100 + "%"; a.el.style.top = (f[1] - sp.foot[1])/E.h*100 + "%";
  a.el.style.width = sp.w/E.w*100 + "%"; a.el.style.zIndex = 10 + Math.round(f[1]);
}
function animActor(a, anim, flip) {
  const sp = D.spr[a.who]; if (!sp.anim[anim]) anim = isPet(a.who) ? "sit" : "idle";
  a.anim = anim; if (flip !== undefined) a.el.classList.toggle("flip", !!flip);
  sprURL(a.who, anim).then(u => { if (a.anim === anim) a.img.src = u });
}
function restAnim(a) { return isPet(a.who) ? (a.sleep ? "sleep" : "sit") : "idle" }
function faceIn(a) { return a.slot === "R" || a.slot === "P" }   // справа смотрят влево, к Малышу
function spawn(S, who, slot) {
  const el = document.createElement("div"); el.className = "act" + (isPet(who) ? " pet" : ""); el.innerHTML = `<i class="shd"></i><img alt="">`;
  S.eve.querySelector(".actors").appendChild(el);
  const a = { who, slot, el, img: el.querySelector("img") }; S.actors[who] = a;
  placeActor(S, a, slotXZ(S, slot), 0); animActor(a, restAnim(a), faceIn(a)); return a;
}
function headXY(S, a) {
  const sp = D.spr[a.who], E = S.E, left = a.fx - sp.foot[0], top = a.fy - sp.foot[1];
  return [left + sp.head[0], top + sp.head[1]];
}
async function walk(S, a, pts, ok) {     // по точкам пола; анимация шага по направлению
  const spd = isPet(a.who) ? 2.1 : 1.4;
  for (const p of pts) {
    if (!ok()) return false;
    const dx = p[0] - a.x, dz = p[1] - a.z, dist = Math.hypot(dx, dz) || 0.01, ms = dist/spd*1000;
    const down = dz > -0.15, pet = isPet(a.who);
    animActor(a, pet ? (down ? (a.toy ? "toy" : "run") : "runup") : (down ? "wdown" : "wup"), down ? dx < 0 : dx > 0);
    placeActor(S, a, p, ms);
    await new Promise(r => setTimeout(r, ms));
  }
  return true;
}
async function doorAnim(S, open) {
  const img = S.eve.querySelector(".door"), n = S.E.door.n, seq = open ? [...Array(n).keys()] : [...Array(n).keys()].reverse();
  for (const k of seq) { img.src = await clipURL(`img/loc/T${pad(S.at)}/door_${k}.webp?v=1`); await new Promise(r => setTimeout(r, 90)) }
}
function fxAt(S, xy, text) {
  const E = S.E, d = document.createElement("div"); d.className = "fx"; d.textContent = text;
  d.style.left = xy[0]/E.w*100 + "%"; d.style.top = xy[1]/E.h*100 + "%"; S.eve.querySelector(".bubbles").appendChild(d);
  setTimeout(() => d.remove(), 1900);
}
const humansIn = S => Object.values(S.actors).filter(a => !isPet(a.who));
// рисующий за столиком: меняется с каждым новым блоком слов (Малыш чаще)
function setDrawer(S, who) {
  const old = S.drawer; if (old) { old.el.classList.add("bye"); setTimeout(() => old.el.remove(), 450) }
  if (S.actors[who]) { const a = S.actors[who]; a.el.classList.add("bye"); setTimeout(() => a.el.remove(), 450); delete S.actors[who] }
  const el = document.createElement("div"); el.className = "act drawer" + (isPet(who) ? " pet" : ""); el.innerHTML = `<i class="shd"></i><img alt="">`;
  S.eve.querySelector(".actors").appendChild(el);
  const a = { who, slot: isPet(who) ? "DP" : "D", el, img: el.querySelector("img") }; S.drawer = a;
  placeActor(S, a, slotXZ(S, a.slot), 0); animActor(a, "draw", false);
  const E = S.E, box = (c, hw, hh) => [locProj(E, [c[0] - hw, c[1] + hh, c[2]]), locProj(E, [c[0] + hw, c[1] - hh, c[2]])];
  S.held = who === "malysh" ? E.held : isPet(who) ? box([0.05, 0.8, 0.02], 0.22, 0.16) : box([0, 0.9, -0.38], 0.25, 0.18);
}
function pickDrawer(S) { const cur = S.drawer && S.drawer.who; return pick(["malysh", "malysh", "malysh", ...HUMANS, "dog", "cat"].filter(w => w !== cur)) }
const petIn = S => Object.values(S.actors).find(a => isPet(a.who));

// режимы карточки в сцене: show — выбор из трёх, lsay — сказать слово, lwrite — написать слово
const MODEL = { uk: { intro: "Знайомство", show: "Вибір", lsay: "Скажи", lwrite: "Напиши", build: "Збери", mix: "Мікс", draw: "Нове слово", pass: "Пас", again: "ще раз", block: "Нові слова", topic: "Наступна тема", blockN: "Блок", topicN: "Тема", mic: "🎤 Скажи", heard: "Чую:", noMic: "Мікрофон не працює — напиши" },
                ru: { intro: "Знакомство", show: "Выбор", lsay: "Скажи", lwrite: "Напиши", build: "Собери", mix: "Микс", draw: "Новое слово", pass: "Пас", again: "ещё раз", block: "Новые слова", topic: "Следующая тема", blockN: "Блок", topicN: "Тема", mic: "🎤 Скажи", heard: "Слышу:", noMic: "Микрофон не работает — напиши" } };
const ML = () => MODEL[L] || MODEL.uk;
let MICBAD = false;                 // микрофон запрещён или не работает — «Скажи» в миксе больше не предлагаем
const hasMic = () => !MICBAD && !!(window.SpeechRecognition || window.webkitSpeechRecognition);
/* пример со словом — плитками: слова предложения, ключевое (<u>…</u>) помечено */
function exToks(it) {
  const raw = gform(((it && it.ex) || {}).de || "").replace(/<u>/g, "\u0001").replace(/<\/u>/g, "\u0002").replace(/<[^>]+>/g, "").replace(/[„“”"«»]/g, "");
  let inU = false; const out = [];
  for (const w of raw.split(/\s+/).filter(Boolean)) { const st = w.includes("\u0001"), key = inU || st; if (st) inU = true; if (w.includes("\u0002")) inU = false; const x = w.replace(/[\u0001\u0002]/g, ""); if (x && x !== "–" && x !== "—" && x !== "-") out.push({ w: x, key }) }
  return out;
}
const canBuild = it => { const t = exToks(it); return t.length >= 3 && t.length <= 9 && t.some(x => x.key) };
const isLive = it => !!(it && it.img && famOn() && D.locs && D.locs[it.t] && D.locs[it.t].cam);
/* тип задания в живой теме: чередуем выбор, письмо, микрофон и сборку примера, не повторяя подряд */
let LAST_LT = null;
function liveType(it, want, done, last) {
  const all = ["show", "lwrite", "build", "lsay"].filter(t => (t !== "build" || canBuild(it)) && (t !== "lsay" || hasMic()));
  const prev = last !== undefined ? last : LAST_LT;
  let c;
  if (want === "rec") c = Math.random() < .6 ? ["show"] : all;
  else if (want === "any") c = all;
  else c = all.filter(t => t !== "show" && !(done && done.has(t)));
  c = c.filter(t => t !== prev); if (!c.length) c = all.filter(t => t !== prev); if (!c.length) c = all;
  const t = pick(c); if (last === undefined) LAST_LT = t; return t;
}
const normA = s => String(s || "").toLowerCase().replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss").replace(/[^a-z0-9а-яёіїєґ']+/g, " ").trim();
function lev(a, b) { const m = a.length, n = b.length, d = Array.from({ length: m + 1 }, (_, i) => [i, ...Array(n).fill(0)]); for (let j = 1; j <= n; j++) d[0][j] = j;
  for (let i = 1; i <= m; i++) for (let j = 1; j <= n; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); return d[m][n] }
function wordMatch(ans, w, voice) {        // «ok» | «near» (опечатка) | false
  const a = normA(ans).replace(/^to /, ""); if (!a) return false;
  const full = normA(w.replace(/\(.*?\)/g, "")), bare = full.replace(/^(der|die|das|the|to|a|an) /, "");
  for (const c of [full, bare]) { if (a === c) return "ok"; const tol = voice ? (c.length > 6 ? 2 : 1) : (c.length > 5 ? 1 : 0); if (tol && lev(a, c) <= tol) return voice ? "ok" : "near" }
  if (voice && (a.includes(bare) && bare.length > 3)) return "ok";
  return false;
}
const trParts = t => String(t || "").toLowerCase().replace(/\(.*?\)/g, " ").split(/[;,/]| или | або /).map(x => x.replace(/[?!.«»"]/g, "").trim()).filter(Boolean);
function synonymOf(ans, it, voice) {      // ответ — другое слово с тем же переводом (hi вместо hello)?
  const mine = new Set(trParts(it.tr[L])); if (!mine.size) return null;
  return Object.values(D.lex).find(x => x.k !== it.k && x.tr && trParts(x.tr[L]).some(p => mine.has(p)) && wordMatch(ans, x.w, voice) === "ok") || null;
}
function runLoc(host, c, p, meta, res) {
  const it = c.it, tid = it.t, mode = c.type, S0 = SCN && SCN.tid === tid && D.spr ? SCN : (SCN = newScene(tid)), S = S0, E = S.E, SLg = SL(), T = DL();
  const sid = String(Math.random()); host.dataset.sid = sid;
  const alive = () => host.isConnected && host.dataset.sid === sid && S.eve.isConnected;
  const kw = clTr(it.tr[L]);
  const be = CURE && CURE.t.id === tid ? CURE : null;
  host.innerHTML = blockBar(be) + `<div class="card show loc3 keep"><div class="qbar"><b class="qq" id="qq">&nbsp;</b><span class="cnt">${meta || ""}</span></div>
    <div id="evehost"></div><div class="ansrow" id="ans"></div>
    <div class="navrow">${slowBtnHTML()}<span style="flex:1"></span>${c.canDraw ? `<button class="drawb" id="dw">🖍 ${ML().draw}</button><span style="flex:1"></span>` : ""}<button class="main nxt" id="nx" title="${T.next}" aria-label="${T.next}">▶</button></div></div>`;
  host.querySelector("#evehost").replaceWith(S.eve); if (be) bindBlockBar(be);
  const Q = q => host.querySelector(q), box = S.eve.querySelector(".bubbles");
  [...box.children].forEach(x => x.remove());
  let answered = false, okRes = false, ff = false, leaving = false; const FF = () => ff;
  const wait = (ms, skip) => nap(ms, alive, skip ? FF : null);
  const bubble = (who, html, cls) => {
    const a = S.actors[who], xy = who === "malysh" ? (S.drawer ? headXY(S, S.drawer) : E.heads.malysh) : who === "@door" ? locProj(E, [PEEK[0], 1.9, PEEK[1]]) : headXY(S, a);
    const bx = Math.min(80, Math.max(20, xy[0]/E.w*100)), d = document.createElement("div");
    d.className = "cb soft " + (cls || "say") + (isPet(who) ? " dog" : ""); d.dataset.who = who;
    d.style.left = bx + "%"; d.style.bottom = (100 - xy[1]/E.h*100 + 2) + "%";
    d.style.setProperty("--tx", ((xy[0]/E.w*100 - bx)/100*(S.eve.clientWidth || 360)) + "px");
    d.innerHTML = html; box.appendChild(d);
    if (d.offsetTop < 2) { d.classList.add("below"); d.style.bottom = ""; d.style.top = (xy[1]/E.h*100 + 4) + "%" }
    return d;
  };
  const fade = x => { if (!x) return; x.classList.add("gone"); setTimeout(() => x.remove(), 450) };
  const clearB = all => [...box.children].forEach(x => { if (all || !x.classList.contains("chip")) fade(x) });
  const talk = async (who, html, ms, cls) => {
    if (!alive()) return null; clearB(); const a = S.actors[who];
    if (a) animActor(a, isPet(who) ? "bark" : "talk");
    const b = bubble(who, html, cls); if (!await wait(ms || 1500, true)) return b;
    if (a && S.actors[who]) animActor(a, restAnim(a)); return b;
  };
  // события сцены — почти без слов: звук, движение, короткий значок
  const freeSlot = () => ["L", "R"].find(s => !humansIn(S).some(a => a.slot === s));
  const leave = async a => {
    if (!a || !alive()) return; a.leaving = true;
    const out = a.slot === "L" ? "door" : a.slot === "P" ? "offP" : "offR";
    if (out === "door") { sfx("creak"); doorAnim(S, true) }
    await walk(S, a, out === "door" ? [S.E.door.at] : [slotXZ(S, out)], alive);
    if (out === "door") doorAnim(S, false);
    a.el.remove(); delete S.actors[a.who];
  };
  const enter = async (who, slot, how) => {
    if (!alive()) return; const fromDoor = slot === "L";
    if (fromDoor && how === "bell") { sfx("bell"); fxAt(S, locProj(E, [E.door.at[0] + 0.3, 2.3, E.door.at[1]]), DX().fx.bell); await wait(700) }
    const a = spawn(S, who, slot); a.toy = how === "toy";
    placeActor(S, a, slotXZ(S, fromDoor ? "door" : isPet(who) ? "offP" : "offR"), 0);
    if (fromDoor) { sfx("creak"); await doorAnim(S, true) }
    await walk(S, a, [slotXZ(S, slot)], alive);
    if (fromDoor) doorAnim(S, false);
    if (!alive()) return; a.toy = false; animActor(a, restAnim(a), faceIn(a));
    if (how === "toy") { sfx("squeak"); fxAt(S, headXY(S, a), DX().fx.squeak) }
    else if (!isPet(who)) { const b = bubble(who, "👋"); await wait(700); fade(b) }
  };
  const EVENTS = {
    swap: async () => { const hs = humansIn(S); if (!hs.length) return; const a = pick(hs), b = bubble(a.who, "👋"); await wait(500); fade(b); const slot = a.slot; await leave(a);
      await enter(pick(HUMANS.filter(w => !S.actors[w] && !(S.drawer && S.drawer.who === w) && w !== a.who)), slot, Math.random() < .5 ? "bell" : "") },
    phone: async () => { const hs = humansIn(S); if (hs.length < 2) return; const a = pick(hs); sfx("ring"); fxAt(S, headXY(S, a), DX().fx.ring); await wait(700);
      animActor(a, "phone"); const b = bubble(a.who, "📱 …"); await wait(1100); fade(b); const slot = a.slot; await leave(a);
      await enter(pick(HUMANS.filter(w => !S.actors[w] && !(S.drawer && S.drawer.who === w) && w !== a.who)), slot, "bell") },
    swap2: async () => { await EVENTS.phone(); if (humansIn(S).length) await EVENTS.swap(); else await enter(pick(HUMANS.filter(w => !S.actors[w] && !(S.drawer && S.drawer.who === w))), freeSlot() || "L", "bell") },
    petSwap: async () => { const pt = petIn(S); if (pt) await leave(pt); const nw = pt ? PETS.find(w => w !== pt.who) : pick(PETS.filter(w => !(S.drawer && S.drawer.who === w))); if (!nw || (S.drawer && S.drawer.who === nw)) return; await enter(nw, "P", nw === "dog" ? "toy" : "") },
    catNap: async () => { const pt = petIn(S); if (!pt || pt.who !== "cat" || pt.sleep) return; pt.sleep = true; animActor(pt, "sleep"); fxAt(S, headXY(S, pt), DX().fx.zzz) },
    wake: async () => { const pt = petIn(S); if (pt && pt.sleep) { pt.sleep = false; animActor(pt, "cheer"); sfx("pop"); await wait(600); animActor(pt, "sit") } },
  };
  const castChange = async () => {
    await EVENTS[pick(["swap", "swap", "phone", "petSwap", "swap2"])]();
    if (!alive()) return;
    while (humansIn(S).length < 2 && alive()) await enter(pick(HUMANS.filter(w => !S.actors[w] && !(S.drawer && S.drawer.who === w))), freeSlot() || "L", Math.random() < .5 ? "bell" : "");
    if (alive()) { S.due = false; S.cnt = 2 + (Math.random() < 0.5 ? 1 : 0) }
  };
  const randomEvent = async () => {
    const pt = petIn(S), opts = ["petSwap"];
    if (pt && pt.who === "cat" && !pt.sleep) opts.push("catNap", "catNap");
    if (pt && pt.sleep) opts.push("petSwap", "wake");
    await EVENTS[pick(opts)]();
  };
  const go = () => { if (leaving || !alive()) return; leaving = true; clearB(true); setTimeout(() => res({ ok: okRes }), 120) };
  let waiting = false, kick = null;
  Q("#nx").onclick = () => { if (waiting && kick) kick(); else if (answered) go(); else ff = true }; bindSlow();
  // 🖍 — «нарисовать новое слово»: есть через каждые 3 слова; недоделанное слово вернётся позже без оценки
  if (Q("#dw")) Q("#dw").onclick = () => { if (leaving || !alive()) return; leaving = true; clearB(true); res({ ok: okRes, draw: true, skipped: !answered }) };
  const sheet = S.eve.querySelector("[data-sheet]");
  const place = m => {
    const hr = S.held || E.held, q = E.table, a = hr[0], b = hr[1], tab = m === "table";
    const cx = tab ? (q[0][0] + q[2][0])/2 : (a[0] + b[0])/2, cy = tab ? (q[0][1] + q[2][1])/2 : (a[1] + b[1])/2 + 22, w = tab ? (q[1][0] - q[0][0])*1.25 : (b[0] - a[0])*1.7;
    Object.assign(sheet.style, { left: cx/E.w*100 + "%", top: cy/E.h*100 + "%", width: w/E.w*100 + "%" }); sheet.className = "kidsheet " + (tab ? "table" : "held");
  };
  const learn = mode === "learn";
  sheet.innerHTML = `<div class="pic"></div>`; const picBox = sheet.firstChild; place(learn ? "table" : "held"); sheet.onclick = () => { if (sheet.classList.contains("held")) zoomSheet(sheet) };
  const sentence = () => strip(gform((it.ex || {}).de || "")).replace(/[„“”"«»]/g, "");
  // общий финал — коротко: реакция, слово (или пример) вслух — и сразу дальше; ▶ пропускает
  const outro = async (ok, who) => {
    okRes = ok; famAnswer(ok, true);
    if (!await nap(200, alive)) return; clearB(true); ff = false;
    if (ok) { sceneBg(S, "k_cheer"); Object.values(S.actors).forEach(a => { if (a.sleep) a.sleep = false; animActor(a, "cheer") }); if (who && S.actors[who]) bubble(who, esc(isPet(who) ? pick(SLg.dog) : pick(SLg.ok))) }
    else {
      if (who && S.actors[who]) animActor(S.actors[who], "oops");
      const r = pick(humansIn(S).filter(a => a.who !== who)) || pick(humansIn(S)); if (r) { animActor(r, "talk"); bubble(r.who, `<span class="de">${esc(it.w)}!</span>`) } else bubble("malysh", `<span class="de">${esc(it.w)}!</span>`);
    }
    if (mode === "build") say(sentence()); else say(it.w);
    if (!await wait(ok ? 900 : 1900)) return; clearB(true);
    Object.values(S.actors).forEach(a => animActor(a, restAnim(a), faceIn(a))); sceneBg(S, "k_hold");
    S.cnt = (S.cnt === undefined ? 2 : S.cnt) - 1; if (S.cnt <= 0) S.due = true;       // каждые 2–3 слова — новый состав (меняется, пока ученик думает)
    if (alive() && !S.due && Math.random() < 0.2) randomEvent();
    /* 16.12 (просьба преподавателя: «отмени автопереходы вообще везде во всех упражнениях»): дальше — только ▶ (фокус на ней: Enter / пробел). */
    if (alive()) { const nb = Q("#nx"); if (nb) try { nb.focus({ preventScroll: true }) } catch (e) { } }
  };
  // ---------- выбор из трёх ----------
  // ровно три варианта, и правильный среди них всегда (вариантов в карточке бывает 4–5 на высоких уровнях)
  const okOpt = (c.opts || []).find(o => o.ok), props = okOpt ? shuffle([okOpt, ...shuffle((c.opts || []).filter(o => !o.ok)).slice(0, 2)]).map(o => ({ o })) : [];
  const chip = (k, at) => {
    const x = props[k], b = bubble(at, `<span>${esc(x.o.label)}</span>`, "prop chip"); b.dataset.i = k; b.onclick = () => pickProp(k);
    const others = [...box.querySelectorAll(".cb.chip")].filter(o => o !== b), hit = () => { const r = b.getBoundingClientRect(); return others.some(o => { const q = o.getBoundingClientRect(); return r.left < q.right && r.right > q.left && r.top < q.bottom && r.bottom > q.top }) };
    for (let n = 0; n < 6 && hit(); n++) { const t = b.offsetTop + (n % 2 ? -1 : 1)*(b.offsetHeight + 8)*(Math.floor(n/2) + 1); b.style.bottom = ""; b.style.top = Math.max(2, t) + "px" }
    if (answered) b.classList.add(x.o.ok ? "ok" : "dim"); x.at = at; sfx("pop");
  };
  const pickProp = async k => {
    if (answered) return; answered = true; ff = true; const x = props[k], ok = x.o.ok;
    box.querySelectorAll(".cb.chip").forEach(b => b.classList.add(+b.dataset.i === k ? (ok ? "ok" : "bad") : (props[+b.dataset.i].o.ok ? "ok" : "dim")));
    outro(ok, S.actors[x.who] ? x.who : null);
  };
  // ---------- сказать / написать ----------
  const ans = Q("#ans"); let tries = 0;
  const judge = (txt, voice, who) => {
    if (answered) return; tries++;
    const syn = synonymOf(txt, it, voice);
    if (syn) { answered = true; ff = true; ans.innerHTML = `<div class="heard ok"><b class="de">${esc(syn.w)}</b> ✓ <small>= <b class="de">${esc(it.w)}</b></small></div>`; outro(true, who); return }
    /* голос — по-старому (распознавание даёт строчные и без артиклей); письменный ответ — умная проверка: что именно не так */
    const r = voice ? { ok: !!wordMatch(txt, it.w, true), note: "" } : smart(txt, it.w, "word");
    const note = r.note ? `<div class="diag">${r.note}</div>` : "";
    if (r.ok) { answered = true; ff = true; ans.innerHTML = `<div class="heard ok">${r.kind && r.kind !== "exact" && !voice ? `<s>${esc(txt)}</s> → ` : ""}<b class="de">${esc(it.w)}</b> ✓</div>${note}`; outro(true, who); return }
    /* 25.12: не расслышал микрофон — это не ошибка ученика: два раза мимо → написать, счёт попыток с нуля */
    if (voice && tries >= 2) { tries = 0; return writeUI(who, `${ML().heard} «${txt}»`) }
    if (tries >= 2) { answered = true; ff = true; ans.innerHTML = `<div class="heard bad"><s>${esc(txt)}</s> → <b class="de">${esc(it.w)}</b></div>${note}`; outro(false, who); return }
    let h = ans.querySelector(".heard"); if (!h) { ans.insertAdjacentHTML("afterbegin", `<div class="heard"></div>`); h = ans.querySelector(".heard") }
    h.className = "heard bad"; h.innerHTML = `<s>${esc(txt)}</s> · ${note ? r.note : esc(pick(SLg.bad))} · ${esc(ML().again)}`;
    const a = S.actors[who]; if (a) { animActor(a, "oops"); setTimeout(() => { if (S.actors[who]) animActor(a, restAnim(a)) }, 900) }
  };
  const giveUp = who => {
    if (answered) return; answered = true; ff = true;
    ans.innerHTML = mode === "build" ? `<div class="bslot done bad">${buildLine()}</div>` : `<div class="heard bad"><b class="de">${esc(it.w)}</b></div>`; outro(false, who) };
  const writeUI = (who, note) => {
    ans.innerHTML = `${note ? `<div class="heard">${esc(note)}</div>` : ""}<div class="wrow"><input type="text" id="wi" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="✍️" lang="${TL === "en" ? "en" : "de"}"><button class="main" id="wk">✓</button><button class="ghost" id="wp">${ML().pass}</button></div>`;
    const inp = Q("#wi"); inp.focus({ preventScroll: true });
    const send = () => { const v = inp.value.trim(); if (!v) return; judge(v, false, who); if (!answered) { inp.value = ""; inp.focus({ preventScroll: true }) } };
    Q("#wk").onclick = send; inp.onkeydown = e => { if (e.key === "Enter") send() }; Q("#wp").onclick = () => giveUp(who);
  };
  const sayUI = who => {
    const SRc = window.SpeechRecognition || window.webkitSpeechRecognition; if (!SRc || MICBAD) return writeUI(who, ML().noMic);
    ans.innerHTML = `<div class="heard" id="hd">&nbsp;</div><div class="wrow"><button class="main mic" id="mc">${ML().mic}</button><button class="ghost" id="wp">${ML().pass}</button></div>`;
    Q("#wp").onclick = () => giveUp(who);
    Q("#mc").onclick = () => {
      try {
        const r = new SRc(); r.lang = CFG.lang; r.interimResults = false; r.maxAlternatives = 4; const mc = Q("#mc"); mc.classList.add("on");
        r.onresult = e => { const alts = [...e.results[0]].map(x => x.transcript); const best = alts.find(x => wordMatch(x, it.w, true)) || alts[0];
          const hd = Q("#hd"); if (hd) hd.innerHTML = `${ML().heard} <b>${esc(best)}</b>`; judge(best, true, who) };
        r.onerror = e => { if (e && (e.error === "not-allowed" || e.error === "service-not-allowed" || e.error === "audio-capture")) MICBAD = true; if (!answered) writeUI(who, ML().noMic) };
        r.onend = () => { const m = Q("#mc"); if (m) m.classList.remove("on") };
        r.start();
      } catch (e) { MICBAD = true; writeUI(who, ML().noMic) }
    };
  };
  // ---------- собери пример со словом: плитки из слов предложения, каждое нажатие проверяется сразу ----------
  const toks = mode === "build" ? exToks(it) : [];
  const buildLine = (upto) => toks.slice(0, upto == null ? toks.length : upto).map(x => `<span class="${x.key ? "key" : ""}">${esc(x.w)}</span>`).join(" ");
  const buildUI = who => {
    let order = toks.map((x, i) => i); for (let n = 0; n < 6 && order.every((v, i) => v === i); n++) order = shuffle(order);
    ans.innerHTML = `<div class="btr">${esc(strip(gform((it.ex || {})[L] || "")))}</div><div class="bslot" id="bs">&nbsp;</div>
      <div class="btiles" id="bt">${order.map(i => `<button data-i="${i}" class="${toks[i].key ? "key" : ""}" lang="${TL}">${esc(toks[i].w)}</button>`).join("")}</div>
      <div class="wrow brow"><span style="flex:1"></span><button class="ghost" id="wp">${ML().pass}</button></div>`;
    let pos = 0, errs = 0; const slot = Q("#bs");
    const done = ok => { answered = true; ff = true; slot.innerHTML = buildLine(); slot.classList.add("done", ok ? "ok" : "bad"); const bt = Q("#bt"); if (bt) bt.remove(); const br = ans.querySelector(".brow"); if (br) br.remove(); outro(ok, who) };
    Q("#wp").onclick = () => { if (!answered) done(false) };
    ans.querySelectorAll("#bt button").forEach(b => b.onclick = () => {
      if (answered) return; const x = toks[+b.dataset.i];
      if (cmp(x.w) === cmp(toks[pos].w)) { pos++; b.classList.add("used"); b.disabled = true; slot.innerHTML = buildLine(pos); sfx("pop"); if (pos >= toks.length) done(errs <= 1) }
      else { errs++; b.classList.remove("shake"); void b.offsetWidth; b.classList.add("shake"); const a = S.actors[who]; if (a) animActor(a, "oops"); if (errs >= 3) done(false) }
    });
  };
  const fill2 = () => { while (humansIn(S).length < 2) { const w = pick(HUMANS.filter(w => !S.actors[w] && !(S.drawer && S.drawer.who === w))), sl = freeSlot(); if (!w || !sl) break; spawn(S, w, sl) } };
  // ---------- ход сцены ----------
  (async () => {
    if (E.room && (!S.drawer || (!learn && S.blk !== (c.blk || 1)))) { S.blk = c.blk || 1; setDrawer(S, S.drawer ? pickDrawer(S) : pick(["malysh", "malysh", ...HUMANS, "dog", "cat"])) }
    Object.values(S.actors).forEach(a => { if (!a.leaving) { placeActor(S, a, slotXZ(S, a.slot), 0); animActor(a, restAnim(a), faceIn(a)) } });
    fill2();
    if (!alive()) return;
    const qq = Q("#qq");
    // ---------- новое слово: по кнопке 🖍 кто-то рисует (в 3 раза быстрее), взрослый называет слово, сверху — перевод ----------
    if (learn) {
      if (c.wait) {
        if (qq) { qq.textContent = "🖍 ?"; qq.classList.add("on") }
        waiting = true; ans.innerHTML = `<div class="wrow"><button class="main drawbig" id="dwb">🖍 ${ML().draw}</button></div>`;
        await new Promise(r => { kick = r; Q("#dwb").onclick = r }); waiting = false; ans.innerHTML = "";
        if (!alive()) return;
      }
      if (E.room && Math.random() < 0.5) { setDrawer(S, pickDrawer(S)); fill2() }
      sceneBg(S, "k_draw", true);
      const dw = S.drawer ? S.drawer.who : "malysh";
      bubble("malysh", esc(dw === "malysh" ? baby(it.tr[L]) : dw === "dog" ? "Гав? 🖍" : dw === "cat" ? (L === "uk" ? "Няв… 🖍" : "Мяу… 🖍") : "🖍"), "say kid");
      const drawing = it.img ? drawPic(picBox, it.img, null, 3) : Promise.resolve();
      await Promise.race([drawing, new Promise(r => { const w = () => (!alive() || ff) ? r() : setTimeout(w, 50); w() })]);
      if (!alive()) return;
      if (!picBox.querySelector("svg,img") && it.img) picBox.insertAdjacentHTML("beforeend", `<img src="${it.img}" alt="">`);
      picBox.getAnimations && picBox.getAnimations({ subtree: true }).forEach(a => { try { a.finish() } catch (e) { } });
      place("held"); sceneBg(S, "k_hold"); clearB(true); ff = false;
      const lead = pick(humansIn(S)), hint = it.hint && (it.hint[L] || it.hint.uk);
      if (lead) { animActor(lead, "talk"); bubble(lead.who, `<span class="de">${esc(it.w)}</span>`) } else bubble("malysh", `<span class="de">${esc(it.w)}</span>`);
      say(it.w, lead ? gsex(lead.who) : undefined);
      if (qq) { qq.textContent = kw; qq.classList.remove("on"); void qq.offsetWidth; qq.classList.add("on") }
      ans.innerHTML = `<div class="heard ok"><b class="de">${esc(it.w)}</b> = ${esc(kw)}</div>${hint ? `<div class="diag lhint">💡 ${esc(hint)}</div>` : ""}`;
      answered = true; okRes = true;
      if (!await wait(1700 + (hint ? Math.min(1600, hint.length*22) : 0))) return;
      if (lead && S.actors[lead.who]) animActor(lead, restAnim(lead), faceIn(lead));
      { const nb = Q("#nx"); if (nb) try { nb.focus({ preventScroll: true }) } catch (e) { } } return;      // 16.12: без автоперехода — дальше ▶
    }
    // ---------- отработка: рисунок уже в руках, задание — сразу ----------
    if (it.img) picBox.innerHTML = `<img src="${it.img}" alt="">`;
    sceneBg(S, "k_hold");
    const hs = shuffle(humansIn(S)), lead = hs[0];
    const bgCast = () => { if (S.due && alive()) setTimeout(() => { if (alive() && !answered) castChange() }, 600) };   // состав меняется, пока ученик думает
    if (mode === "lsay" || mode === "lwrite" || mode === "build") {
      // кто-то называет слово на родном (или, при «скажи», иногда ситуацию) — ученик говорит/пишет оригинал или собирает пример
      const sit = mode === "lsay" && it.hint && Math.random() < 0.4;
      if (qq) { qq.textContent = sit ? "🎤 ?" : mode === "build" ? "🧩 " + kw : kw; qq.classList.add("on") }
      clearB(true);
      if (lead) { animActor(lead, "talk"); bubble(lead.who, sit ? esc(it.hint[L] || it.hint.uk) : `${esc(kw)} ${mode === "lsay" ? "🎤" : mode === "build" ? "🧩" : "✍️"}`, "say");
        setTimeout(() => { if (alive() && S.actors[lead.who] && !answered) animActor(lead, "idle") }, 700) }
      (mode === "lsay" ? sayUI : mode === "build" ? buildUI : writeUI)(lead ? lead.who : null);
      bgCast();
      return;
    }
    // выбор из трёх: слово сверху, трое сразу предлагают по варианту
    if (qq) { qq.textContent = kw; qq.classList.add("on") }
    const pt = petIn(S), givers = shuffle([...humansIn(S).map(a => a.who), ...(pt && !pt.sleep ? [pt.who] : [])]).slice(0, 3);
    if (givers.length < 3) givers.push("malysh"); if (givers.length < 3) givers.push("@door");
    for (let k = 0; k < 3; k++) {
      if (answered || !alive()) break;
      const g = givers[k]; props[k].who = g;
      if (S.actors[g]) { const a = S.actors[g]; animActor(a, isPet(g) ? "bark" : "talk"); setTimeout(() => { if (S.actors[g]) animActor(a, restAnim(a)) }, 500) }
      chip(k, g);
      if (!await wait(110)) break;
    }
    if (answered || !alive()) return;
    if (!await wait(2600)) return;
    if (!answered) { const u = bubble("malysh", "👆", "say kid urge"); if (await wait(1500)) fade(u) }
  })();
}
/* ---------- Простая карточка (05.12): рисунок сразу, под ним — задание и варианты.
   Без сцены: никто не рисует, никто не входит и не выходит. Заменяет runLoc и runShow (их код остался, но не вызывается). ---------- */
function runPlain(host, c, p, meta, res) {
  const it = c.it, mode = c.type, kw = clTr((it.tr || {})[L]), SLg = SL(), T = DL();
  const be = CURE && CURE.t.id === it.t ? CURE : null;
  const sid = String(Math.random()); host.dataset.sid = sid;
  const alive = () => host.isConnected && host.dataset.sid === sid;
  const learn = mode === "learn";
  host.innerHTML = blockBar(be) + `<div class="card plain loc3 keep"><div class="qbar"><b class="qq" id="qq"></b><span class="cnt">${meta || ""}</span></div>
    ${it.img ? `<div class="ppic"><img src="${it.img}" alt="" decoding="async"></div>` : ""}
    <div class="ansrow" id="ans"></div>
    <div class="navrow"><span style="flex:1"></span>${c.canDraw ? `<button class="drawb" id="dw">🆕 ${ML().draw}</button><span style="flex:1"></span>` : ""}<button class="main nxt" id="nx" title="${T.next}" aria-label="${T.next}">▶</button></div></div>`;
  if (be) bindBlockBar(be);
  const Q = q => host.querySelector(q), qq = Q("#qq"), ans = Q("#ans");
  let answered = false, okRes = false, leaving = false, timer = null;
  const go = () => { if (leaving || !alive()) return; leaving = true; clearTimeout(timer); res({ ok: okRes }) };
  Q("#nx").onclick = () => { if (answered) go() };
  if (Q("#dw")) Q("#dw").onclick = () => { if (leaving || !alive()) return; leaving = true; clearTimeout(timer); res({ ok: okRes, draw: true, skipped: !answered }) };
  const sentence = () => strip(gform((it.ex || {}).de || "")).replace(/[„“”"«»]/g, "");
  // итог: слово вслух; дальше — ▶
  /* 16.12 (просьба преподавателя: «отмени автопереходы вообще везде во всех упражнениях»): дальше — только ▶ (фокус на ней: Enter / пробел). */
  const outro = ok => {
    okRes = ok; famAnswer(ok, true);
    say(mode === "build" ? sentence() : it.w);
    const nb = Q("#nx"); if (nb) try { nb.focus({ preventScroll: true }) } catch (e) { }
  };
  // ---------- новое слово: рисунок, слово, перевод и подсказка — сразу ----------
  if (learn) {
    const hint = it.hint && (it.hint[L] || it.hint.uk);
    qq.innerHTML = `<span class="de">${esc(it.w)}</span>`;
    ans.innerHTML = `<div class="heard ok"><b class="de">${esc(it.w)}</b> ${sayBtn(it.w)} = ${esc(kw)}</div>${hint ? `<div class="diag lhint">💡 ${esc(hint)}</div>` : ""}`;
    answered = true; okRes = true; say(it.w);
    return;
  }
  qq.textContent = mode === "build" ? "🧩 " + kw : kw;
  // ---------- выбор из трёх: правильный всегда среди них ----------
  if (mode === "show") {
    const okOpt = (c.opts || []).find(o => o.ok), props = okOpt ? shuffle([okOpt, ...shuffle((c.opts || []).filter(o => !o.ok)).slice(0, 2)]) : (c.opts || []);
    ans.innerHTML = `<div class="popts">${props.map((o, i) => `<button class="opt" data-i="${i}" lang="${TL}">${esc(o.label)}</button>`).join("")}</div>`;
    ans.querySelectorAll(".opt").forEach(b => b.onclick = () => {
      if (answered) return; answered = true; const o = props[+b.dataset.i];
      ans.querySelectorAll(".opt").forEach((x, i) => { x.disabled = true; const oo = props[i]; x.classList.add(oo.ok ? "ok" : x === b ? "bad" : "dim"); if (oo.sub) x.insertAdjacentHTML("beforeend", `<small>${esc(oo.sub)}</small>`) });
      outro(!!o.ok);
    });
    return;
  }
  // ---------- написать / сказать ----------
  let tries = 0;
  const judge = (txt, voice) => {
    if (answered) return; tries++;
    const syn = synonymOf(txt, it, voice);
    if (syn) { answered = true; ans.innerHTML = `<div class="heard ok"><b class="de">${esc(syn.w)}</b> ✓ <small>= <b class="de">${esc(it.w)}</b></small></div>`; outro(true); return }
    const r = voice ? { ok: !!wordMatch(txt, it.w, true), note: "" } : smart(txt, it.w, "word");
    const note = r.note ? `<div class="diag">${r.note}</div>` : "";
    if (r.ok) { answered = true; ans.innerHTML = `<div class="heard ok">${r.kind && r.kind !== "exact" && !voice ? `<s>${esc(txt)}</s> → ` : ""}<b class="de">${esc(it.w)}</b> ✓</div>${note}`; outro(true); return }
    if (voice && tries >= 2) { tries = 0; return writeUI(`${ML().heard} «${txt}»`) }
    if (tries >= 2) { answered = true; ans.innerHTML = `<div class="heard bad"><s>${esc(txt)}</s> → <b class="de">${esc(it.w)}</b></div>${note}`; outro(false); return }
    let h = ans.querySelector(".heard"); if (!h) { ans.insertAdjacentHTML("afterbegin", `<div class="heard"></div>`); h = ans.querySelector(".heard") }
    h.className = "heard bad"; h.innerHTML = `<s>${esc(txt)}</s> · ${note ? r.note : esc(pick(SLg.bad))} · ${esc(ML().again)}`;
  };
  const toks = mode === "build" ? exToks(it) : [];
  const buildLine = upto => toks.slice(0, upto == null ? toks.length : upto).map(x => `<span class="${x.key ? "key" : ""}">${esc(x.w)}</span>`).join(" ");
  const giveUp = () => {
    if (answered) return; answered = true;
    ans.innerHTML = mode === "build" ? `<div class="bslot done bad">${buildLine()}</div>` : `<div class="heard bad"><b class="de">${esc(it.w)}</b></div>`; outro(false) };
  const writeUI = note => {
    ans.innerHTML = `${note ? `<div class="heard">${esc(note)}</div>` : ""}<div class="wrow"><input type="text" id="wi" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" placeholder="✍️" lang="${TL === "en" ? "en" : "de"}"><button class="main" id="wk">✓</button><button class="ghost" id="wp">${ML().pass}</button></div>`;
    const inp = Q("#wi"); inp.focus({ preventScroll: true });
    const send = () => { const v = inp.value.trim(); if (!v) return; judge(v, false); if (!answered) { inp.value = ""; inp.focus({ preventScroll: true }) } };
    Q("#wk").onclick = send; inp.onkeydown = e => { if (e.key === "Enter") send() }; Q("#wp").onclick = giveUp;
  };
  const sayUI = () => {
    const SRc = window.SpeechRecognition || window.webkitSpeechRecognition; if (!SRc || MICBAD) return writeUI(ML().noMic);
    ans.innerHTML = `<div class="heard" id="hd">&nbsp;</div><div class="wrow"><button class="main mic" id="mc">${ML().mic}</button><button class="ghost" id="wp">${ML().pass}</button></div>`;
    Q("#wp").onclick = giveUp;
    Q("#mc").onclick = () => {
      try {
        const r = new SRc(); r.lang = CFG.lang; r.interimResults = false; r.maxAlternatives = 4; const mc = Q("#mc"); mc.classList.add("on");
        r.onresult = e => { const alts = [...e.results[0]].map(x => x.transcript); const best = alts.find(x => wordMatch(x, it.w, true)) || alts[0];
          const hd = Q("#hd"); if (hd) hd.innerHTML = `${ML().heard} <b>${esc(best)}</b>`; judge(best, true) };
        r.onerror = e => { if (e && (e.error === "not-allowed" || e.error === "service-not-allowed" || e.error === "audio-capture")) MICBAD = true; if (!answered && alive()) writeUI(ML().noMic) };
        r.onend = () => { const m = Q("#mc"); if (m) m.classList.remove("on") };
        r.start();
      } catch (e) { MICBAD = true; writeUI(ML().noMic) }
    };
  };
  // ---------- собери пример со словом: каждое нажатие проверяется сразу ----------
  const buildUI = () => {
    let order = toks.map((x, i) => i); for (let n = 0; n < 6 && order.every((v, i) => v === i); n++) order = shuffle(order);
    ans.innerHTML = `<div class="btr">${esc(strip(gform((it.ex || {})[L] || "")))}</div><div class="bslot" id="bs">&nbsp;</div>
      <div class="btiles" id="bt">${order.map(i => `<button data-i="${i}" class="${toks[i].key ? "key" : ""}" lang="${TL}">${esc(toks[i].w)}</button>`).join("")}</div>
      <div class="wrow brow"><span style="flex:1"></span><button class="ghost" id="wp">${ML().pass}</button></div>`;
    let pos = 0, errs = 0; const slot = Q("#bs");
    const done = ok => { answered = true; slot.innerHTML = buildLine(); slot.classList.add("done", ok ? "ok" : "bad"); const bt = Q("#bt"); if (bt) bt.remove(); const br = ans.querySelector(".brow"); if (br) br.remove(); outro(ok) };
    Q("#wp").onclick = () => { if (!answered) done(false) };
    ans.querySelectorAll("#bt button").forEach(b => b.onclick = () => {
      if (answered) return; const x = toks[+b.dataset.i];
      if (cmp(x.w) === cmp(toks[pos].w)) { pos++; b.classList.add("used"); b.disabled = true; slot.innerHTML = buildLine(pos); if (pos >= toks.length) done(errs <= 1) }
      else { errs++; if (errs >= 3) done(false) }
    });
  };
  (mode === "lsay" ? sayUI : mode === "build" && toks.length ? buildUI : () => writeUI())();
}
function zoomSheet(sheet) {      // клик по столу — рисунок крупно
  if (!sheet) return; const pic = sheet.querySelector("svg,img"); if (!pic) return;
  const d = document.createElement("div"); d.className = "zoombox"; d.innerHTML = `<div class="zp">${pic.outerHTML}</div>`;
  d.querySelectorAll("[style]").forEach(x => { x.style.strokeDashoffset = 0; x.style.opacity = ""; x.style.fillOpacity = "" });
  d.onclick = () => d.remove(); document.body.appendChild(d);
}
function gestOf(it) { return famOn() && D.gest && it && D.gest.map[it.k] ? { g: D.gest.map[it.k], who: D.gest.who[D.gest.map[it.k]] } : null }
const gestSrc = g => `img/fam/g/${g}.webp?v=2`;
function gestHTML(it) { const x = gestOf(it); return x ? `<div class="gest"><img src="${gestSrc(x.g)}" alt=""></div>` : "" }
function famCorner() {
  if (!famOn() || !D.fam.mini) return "";
  const it = D.fam.mini.home[today() % D.fam.mini.home.length];
  return `<div class="famcorner"><img src="${famImg(it.who, "act")}" alt=""><div class="btx"><div>${esc(SL().go)}</div></div></div>`;
}
function sampleHTML(dv) { return `<div class="fb"><small class="mute">${F().sampleT}:</small><div class="de">${esc(dv.sample.de)} ${sayBtn(dv.sample.de)}</div><div class="tr">${esc(dv.sample[L])}</div></div>` }

/* ---------- Маршруты ---------- */
function toast(t) { const d = document.createElement("div"); d.className = "toast"; d.textContent = t; document.body.appendChild(d); setTimeout(() => d.remove(), 3200) }
/* значки быстрого меню — линии 24×24, как в шапке сайта */
const QICO = { map: '<path d="M9 4 3.5 6v14L9 18l6 2 5.5-2V4L15 6z"/><path d="M9 4v14M15 6v14"/>', rev: '<path d="M20 11a8 8 0 0 0-14.5-4.5L4 8"/><path d="M4 3.5V8h4.5"/><path d="M4 13a8 8 0 0 0 14.5 4.5L20 16"/><path d="M20 20.5V16h-4.5"/>',
  read: '<path d="M3 5.5c3-1.3 6-1.3 9 .6 3-1.9 6-1.9 9-.6V19c-3-1.3-6-1.3-9 .6-3-1.9-6-1.9-9-.6z"/><path d="M12 6.1v13.5"/>', diary: '<rect x="5" y="3" width="14" height="18" rx="2.5"/><path d="M9 3v18M12.5 8h3.5M12.5 11.5h3.5"/>',
  me: '<circle cx="12" cy="8.5" r="4"/><path d="M4.5 20.5a7.5 7.5 0 0 1 15 0"/>' };
const qIco = k => `<svg viewBox="0 0 24 24" aria-hidden="true">${QICO[k]}</svg>`;
function head() {
  if (!P) return `<header class="top"><a class="brand" href="#/">${TLS[TL].brand}</a><span class="sp"></span><a class="chip" href="../">Sprich Deutsch</a></header>`;
  const sec = (location.hash.match(/^#\/(read|gram|goethe|tx)/) || [])[1], SN = { read: "📖 Чтиво", gram: L === "ru" ? "📐 Грамматика" : "📐 Граматика", goethe: "🎓 Goethe", tx: L === "ru" ? "📚 Тексты" : "📚 Тексти" };
  return `<header class="top">${sec ? "" : `<a class="brand" href="#/">${TLS[TL].brand}</a>`}<span class="sp"></span><a class="chip" href="#/me" title="${TLS[TL].name}">${TLS[TL].flag}</a><span class="chip">⭐ ${P.xp}</span>${P.streak > 1 ? `<span class="chip">🔥 ${P.streak}</span>` : ""}<a class="chip home" href="#/" title="${U.home}">⌂</a></header>`;
}
function route() {
  shush();
  const hsh = location.hash.replace(/^#/, "") || "/", [path, qs] = hsh.split("?"), parts = path.split("/").filter(Boolean);
  const q = new URLSearchParams(qs || "");
  const acc = ACC();
  if (acc && P && P.name !== acc.nick) P = null;                 // вошли под другим ником
  if (!P) { const ctl = localStorage.getItem("wr_cur_tl") || "de", cur = acc ? acc.nick : localStorage.getItem("wr_cur"), p = cur && load(cur, ctl); if (p) useProfile(p) }
  if (!acc && (parts[0] === "users" || parts[0] === "new")) { P = null; try { localStorage.removeItem("wr_cur") } catch (e) { } }
  if (parts[0] === "gram") return needed("gram", () => viewGram(parts));              // Грамматика и Гёте открыты и без профиля
  if (parts[0] === "goethe") return needed("gram", () => viewGoethe());
  if (parts[0] === "tx") {                                       // «Тексты» с 3.12 — в Грамматике: старые адреса ведут туда (viewTx остался в tx.js)
    const tl = (typeof P !== "undefined" && P && P.tl) || localStorage.getItem("wr_cur_tl") || "de";
    if (!parts[1]) { location.replace("#/gram"); return }
    return needed("gram", () => txGramHref(tl, +parts[1], parts[2]).then(h => location.replace(h || "#/gram"))) }
  if (parts[0] === "school") return location.replace("../archive.html");          // «Школа» удалена 11.12 — на её месте Архив упражнений
  if (!P) return viewStart();
  if (P.own && P.own.length) ownHydrate();
  if (D.tl !== (P.tl || "de")) { app().innerHTML = head() + `<p class="mute">…</p>`; return useLang(P.tl || "de").then(route) }
  if (inboxHas(P.tl || "de")) inboxImport().then(r => { if (!r || !(r.n + r.need)) return; toast(PKT().added(r.n + r.need));   // слова из корзинки сайта
    if (/^#?\/?(own\/pick)?$|^#\/(map)?$/.test(location.hash)) route() });
  if (q.get("review")) { importWords(q.get("review").split(",")); toast(U.hwLink); history.replaceState(null, "", "#/" + parts.join("/")) }
  if (!P.sex && P.hero && hero()) { P.sex = hero().g === "f" ? "f" : "m"; save() }   // старые профили: род — по герою
  if (!P.sex) return viewSex();
  if (!P.lx) { P.t750 = P.t; P.cur750 = P.cur; P.t = {}; P.cur = 1; P.lx = 1; save() }   // 11.12: тренажёр из уроков — номера тем другие
  if (parts[0] === "hero") { location.replace("#/"); return }
  if (parts[0] === "s") return needed("story", () => viewStory(+parts[1], q.get("h")));   // серия сериала-RPG
  if (parts[0] === "t") { if (D.storyIds && D.storyIds.has(+parts[1]) && !q.has("cards")) { location.replace("#/s/" + parts[1]); return } return viewTopic(+parts[1]) }
  if (parts[0] === "review") return viewReview(parts[1], +parts[2]);
  if (parts[0] === "diary") return viewDiary();
  if (parts[0] === "me") return viewMe();
  if (parts[0] === "map") return viewMap();
  if (parts[0] === "read") return needed("edit", () => viewRead(parts));
  if (parts[0] === "own" && parts[1] === "pick") return parts[2] === "go" ? viewOwn("pick") : viewPick();
  if (parts[0] === "own") return viewOwn();
  return viewHome();
}
function viewProfiles() {
  const ps = profiles();
  app().innerHTML = head() + `<h1>${U.hello}</h1>
  ${ps.length ? `<h2>${U.profiles}</h2><div class="row">${ps.map(n => `<button data-p="${esc(n)}">👤 ${esc(n)}</button>`).join("")}</div>` : ""}
  <div class="row" style="margin-top:14px"><a class="btn" href="#/new">＋ ${U.newp}</a></div>`;
  $$("[data-p]").forEach(b => b.onclick = () => { const p = load(b.dataset.p); if (p) { useProfile(p); save(); location.hash = "#/"; route() } });
}
function viewNew() {
  let l1 = L;
  const draw = () => { const v = $("#nm") ? $("#nm").value : "", T = UI[l1];
    app().innerHTML = head() + `<div class="box"><h1>Wortreise</h1><label>${T.who}<input type="text" id="nm" maxlength="40" autocomplete="off"></label>
  <p style="margin:12px 0 4px">${T.lang}</p><div class="row"><button data-l="uk" class="${l1 === "uk" ? "main" : ""}">${LNAME[l1].uk}</button><button data-l="ru" class="${l1 === "ru" ? "main" : ""}">${LNAME[l1].ru}</button></div>
  <p id="msg" class="mute"></p><button class="main" id="go">${T.create}</button></div>`; $("#nm").value = v;
    $$("[data-l]").forEach(b => b.onclick = () => { l1 = b.dataset.l; setUiLang(l1); draw() }); bind() };
  const bind = () => {
  $("#go").onclick = () => {
    const n = $("#nm").value.trim(); if (!n) { $("#msg").textContent = UI[l1].nameNeed; return }
    const ps = profiles(); let p = load(n);
    if (p) toast(UI[l1].exists); else { p = newProfile(n, l1); ps.push(n); saveProfiles(ps) }
    useProfile(p); save(); location.hash = "#/";
  }; };
  draw();
}
function viewSex() {                                    // профиль без рода (выбор героя убран 7.12): одна кнопка
  app().innerHTML = head() + `<div class="box form"><h1>👤 ${esc(P.name)}</h1><p class="lbl">${U.iam}</p><div class="seg">${[["m", U.sexM], ["f", U.sexF]].map(([k, n]) => `<button type="button" class="main" data-sx="${k}">${n}</button>`).join("")}</div></div>`;
  $$("[data-sx]").forEach(b => b.onclick = () => { P.sex = b.dataset.sx; save(); cloudSave(); route() });
}
const tStatus = id => { const r = P.t[id]; if (r && r.st === "done") return "done"; if (r && r.st === "skip") return "skip"; if (id === P.cur) return "cur"; return id < P.cur ? "open" : "lock" };
function viewMap() {
  if (D.meta && D.meta.lx) return viewMapLx();
  const st = +(sessionStorage.getItem("wr_stufe") || Math.ceil(P.cur / 75)), due = dueList().length, s0 = (st - 1) * 75;
  let h = head() + `<div class="tabs">${[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(n => `<button data-s="${n}" class="${n === st ? "on" : ""}">${U.stufe} ${n}</button>`).join("")}</div>`;
  const cur = D.byId[P.cur];
  if (pickCount()) h += `<a class="box owntile" href="#/own/pick">🧺 <b>${PKT().title}</b> <small class="mute">${pickCount()}</small></a>`;
  if ((P.own || []).filter(o => !o.need).length) h += `<a class="box owntile" href="#/own">⭐ <b>${RT().own}</b> <small class="mute">${P.own.filter(o => !o.need).length}</small></a>`;
  if (cur) h += `<div class="box"><div class="row"><div style="flex:1"><small class="mute">${U.topic} ${cur.id} · ${cur.niveau}</small><div class="de">${esc(cur.name)}</div></div>
   ${due > 60 ? `<a class="btn main" href="#/review">${U.review} (${due})</a>` : `<a class="btn main" href="#/t/${cur.id}">▶ ${U.startEp}</a>`}</div>${due > 60 ? `<p class="hint">${U.blocked}</p>` : due ? `<p class="mute" style="margin:8px 0 0">${U.due(due)} · <a href="#/review">${U.review}</a></p>` : ""}</div>`;
  for (let ch = 0; ch < 3; ch++) {
    const a = s0 + ch * 25 + 1, b = a + 24, hl = D.heroes.heroes[(a - 1) / 25 % 25 | 0];
    h += `<h2>${a}–${b}</h2><div class="grid">`;
    for (let id = a; id <= b; id++) {
      const t = D.byId[id], s = tStatus(id), r = P.t[id] || {};
      const cls = !t.ready ? "soon" : s === "lock" ? "lock" : s;
      const mark = s === "done" ? `✓${r.d && r.d !== "course" ? U.diffShort[r.d] : ""}` : s === "cur" ? "▶" : s === "lock" ? "🔒" : s === "skip" ? "·" : "";
      h += `<button class="tile ${cls}" data-t="${id}"><span class="st">${mark}${D.storyIds && D.storyIds.has(id) ? " 🎬" : ""}</span><span class="no">${id}</span><span>${esc(t.name.split(":")[0])}</span>${!t.ready ? `<small class="mute">${U.soon}</small>` : s === "done" && r.s != null ? `<small class="mute">${r.s}%</small>` : ""}</button>`;
    }
    const fd = P.t["f" + b];
    h += `<button class="tile fest ${tStatus(b) === "done" || P.t[b] ? "" : "lock"}" data-f="${b}"><span class="st">${fd ? "🎉" : "🎈"}</span><span class="no">🎪</span><span>${U.fest(b).split(":")[0]}</span></button>`;
    if (ch === 2) h += `<button class="tile fest ${P.t[b] && P.t[b].st === "done" ? "" : "lock"}" data-x="${st}"><span class="st">${P.t["x" + st] ? "🏅" : "📝"}</span><span class="no">🎓</span><span>${U.exam(st)}</span></button>`;
    h += `</div>`;
  }
  app().innerHTML = h;
  $$("[data-s]").forEach(b => b.onclick = () => { sessionStorage.setItem("wr_stufe", b.dataset.s); viewMap() });
  $$("[data-t]").forEach(b => b.onclick = () => { const id = +b.dataset.t, s = tStatus(id); if (!D.byId[id].ready) return toast(U.empty); if (s === "lock") return toast(U.lock); location.hash = "#/t/" + id });
  $$("[data-f]").forEach(b => b.onclick = () => { if (b.classList.contains("lock")) return toast(U.lock); location.hash = "#/review/fest/" + b.dataset.f });
  $$("[data-x]").forEach(b => b.onclick = () => { if (b.classList.contains("lock")) return toast(U.lock); location.hash = "#/review/exam/" + b.dataset.x });
  if (Date.now() - (P.lastExport || 0) > 7 * 864e5 && Object.keys(P.srs).length > 30) { P.lastExport = Date.now() - 5 * 864e5; save(); toast(U.remind) }
}

/* 11.12: карта тренажёра из уроков — темы по уровням (свой уровень первым), без замков, праздников и экзаменов; 🖼 — слова с картинкой */
function viewMapLx() {
  const want = (LV_WANT[lvl()] || ["A1"]).flatMap(x => x === "B2-C1" ? ["B2", "C1"] : [x]), by = {}, due = dueList().length;
  D.meta.topics.forEach(t => (by[t.level] = by[t.level] || []).push(t));
  const lvs = ["A1", "A2", "B1", "B2", "C1"].filter(v => by[v]).sort((a, b) => (want.includes(b) - want.includes(a)));
  let h = head();
  if (pickCount()) h += `<a class="box owntile" href="#/own/pick">🧺 <b>${PKT().title}</b> <small class="mute">${pickCount()}</small></a>`;
  if ((P.own || []).filter(o => !o.need).length) h += `<a class="box owntile" href="#/own">⭐ <b>${RT().own}</b> <small class="mute">${P.own.filter(o => !o.need).length}</small></a>`;
  if (due) h += `<p class="mute">${U.due(due)} · <a href="#/review">${U.review}</a></p>`;
  lvs.forEach(v => {
    h += `<h2>${v}</h2><div class="grid">` + by[v].map(t => { const r = P.t[t.id] || {}, dn = r.st === "done";
      return `<button class="tile ${dn ? "done" : ""}" data-t="${t.id}"><span class="st">${dn ? "✓" : ""}</span><span class="no">${t.img ? "🖼 " + t.img : t.n}</span><span>${esc(t.name)}</span></button>` }).join("") + `</div>`;
  });
  if (!lvs.length) h += `<p class="mute">…</p>`;
  app().innerHTML = h;
  $$("[data-t]").forEach(b => b.onclick = () => { location.hash = "#/t/" + b.dataset.t });
}
/* ---------- Эпизод ---------- */
function stepsBar(n) { return `<div class="steps">${U.steps.map((s, i) => `<i class="${i < n ? "done" : i === n ? "on" : ""}" title="${s}"></i>`).join("")}</div>` }
const FIRST_OF = { "A2": 51, "B1": 101, "B2-C1": 151, "Schrift": 101, "Haupt": 151, "Basis": 1, "A1": 1 };
function plan(t, dk) {
  const set = t.sets[dk] || t.sets.course, W = t.words, have = i => W[i] && word(W[i].k);
  const uniq = a => { const s = new Set(); return a.filter(i => have(i) && !s.has(W[i].k) && s.add(W[i].k)) };
  const core = uniq(set.core), quick = uniq(set.quick || []), chest = uniq(set.chest || []);
  const known = k => P.srs[k] && P.srs[k].b >= 1;
  const nw = core.filter(i => !known(W[i].k)).map(i => W[i].k), rv = core.filter(i => known(W[i].k)).map(i => W[i].k);
  const qk = quick.filter(i => !nw.includes(W[i].k)).map(i => W[i].k);
  const back = Object.entries(P.def).filter(([k, d]) => d.due <= t.id && word(k) && !known(k) && !nw.includes(k)).sort((a, b) => a[1].due - b[1].due).slice(0, 4).map(([k]) => k);
  return { nw, rv, qk, back, chest: chest.map(i => W[i].k).filter(k => !known(k) && !nw.includes(k)) };
}
const LV_ORDER = ["A1", "A2", "B1", "B2-C1"];
const LV_WANT = { 1: ["A1"], 2: ["A1"], 3: ["A1", "A2"], 4: ["A2"], 5: ["A2", "B1"], 6: ["B1"], 7: ["B1", "B2-C1"], 8: ["B2-C1"], 9: ["B2-C1"], 10: ["B2-C1"] };
const liveTopic = t => famOn() && D.locs && D.locs[t.id] && D.locs[t.id].cam;
function planLoc(t, skip) {       // слова темы под уровень ученика; за один раз — не больше 10 (до 3 из повторения)
  const want = LV_WANT[lvl()] || ["A1"], known = k => (P.srs[k] && P.srs[k].b >= 1) || (skip && skip.has(k));
  const rank = w => { const i = LV_ORDER.indexOf(w.lvl === "B2" || w.lvl === "C1" ? "B2-C1" : w.lvl); return i < 0 ? 9 : Math.min(...want.map(x => Math.abs(LV_ORDER.indexOf(x) - i))) };
  const fresh = t.words.filter(w => w.first === t.id && word(w.k) && w.lvl !== "Schrift" && !known(w.k)).sort((a, b) => rank(a) - rank(b) || a.n - b.n);
  const rv = dueList().filter(k => word(k)).slice(0, 3), nw = fresh.slice(0, 10 - rv.length).map(w => w.k);
  const lv0 = fresh.filter(w => rank(w) === 0).map(w => w.k);
  return { nw, rv, qk: [], back: [], chest: [], left: lv0.length, more: lv0.filter(k => !nw.includes(k)).length };
}
function reviewSet(t, p, extra, n) {
  const due = dueList().filter(k => word(k) && !extra.includes(k));
  const hw = P.hw.filter(k => due.includes(k));
  const od = due.filter(k => !hw.includes(k)).sort((a, b) => overdue(P.srs[b]) - overdue(P.srs[a]));
  const line = t ? od.filter(k => D.byId[P.srs[k].t] && D.byId[P.srs[k].t].line === t.line) : [];
  const order = [...hw, ...od.slice(0, Math.ceil(n * .6)), ...line, ...od];
  const out = [], seenT = {};
  for (const k of order) { if (out.length >= n) break; if (out.includes(k)) continue; const tt = P.srs[k].t; if ((seenT[tt] || 0) >= Math.max(3, n / 4)) continue; seenT[tt] = (seenT[tt] || 0) + 1; out.push(k) }
  for (const k of order) { if (out.length >= n) break; if (!out.includes(k)) out.push(k) }
  if (out.length < n) { const weak = Object.entries(P.srs).filter(([k, s]) => word(k) && !out.includes(k) && !extra.includes(k) && s.b < 5).sort((a, b) => a[1].b - b[1].b || a[1].d - b[1].d).map(([k]) => k); out.push(...weak.slice(0, Math.min(n - out.length, 3))) }
  return out;
}
async function ensureDueLoaded(keys) { const ids = [...new Set(keys.map(k => P.srs[k] && P.srs[k].t).filter(Boolean))].filter(id => D.byId[id] && D.byId[id].ready); await Promise.all(ids.map(topic)) }
async function viewTopic(id) {
  const m = D.byId[id]; if (!m || !m.ready) { location.hash = "#/map"; return toast(U.empty) }
  app().innerHTML = head() + `<p class="mute">…</p>`;
  const t = await topic(id); await lexOf(t); await ensureDueLoaded(Object.keys(P.srs));
  await preloadNeighbours(id);
  const E = { t, dk: diffOf(id), res: [], xp: 0, t0: Date.now(), introUsed: false, newOk: {} };
  intro(E);
}
async function preloadNeighbours(id) { // для неверных вариантов — соседние готовые темы
  const ready = D.meta.topics.filter(x => x.ready).map(x => x.id), near = ready.filter(x => x !== id).sort((a, b) => Math.abs(a - id) - Math.abs(b - id)).slice(0, 3);
  const far = ready.filter(x => Math.abs(x - id) > 10); if (far.length) near.push(far[Math.floor(Math.random() * far.length)]);
  await Promise.all(near.map(topic));
}
function intro(E) {
  const t = E.t, pl = plan(t, E.dk), loc = D.locs && D.locs[t.id];
  if (!famOn()) return introText(E);
  if (liveTopic(t)) {            // живая тема: картинка, «Го!» и режимы одним словом
    const M = ML(), modes = [["intro", "👀"], ["show", "👆"], ["lwrite", "✍️"], ["lsay", "🎤"], ["build", "🧩"]].filter(m => m[0] !== "lsay" || hasMic());
    app().innerHTML = head() + stepsBar(0) + `<div class="card start"><div class="eve" style="aspect-ratio:${loc.w}/${loc.h}">
      <img class="bg on" src="img/loc/T${pad(loc.asset || t.id)}/hello.webp?v=2" alt=""><span class="tnum">${t.id}</span></div>
      <button class="main big" id="go">${SL().go}</button>
      <div class="modes">${modes.map(([k, i]) => `<button data-m="${k}"><span>${i}</span>${M[k]}</button>`).join("")}</div><div id="txlink"></div></div>`;
    need("gram").then(() => { const el = $("#txlink"); if (el && window.txLinkInto) txLinkInto(el, t.id, TL, true) }).catch(() => { });
    const start = m => { E.mode = m; E.seq = m === "all" ? ["mix"] : [m]; E.si = 0; E.seen = E.seen || new Set(); E.plan = planLoc(t, E.seen); E.res = []; E.blk = 1; const b = blockInfo(E); E.bi = b; E.bi0 = b.cur; runStage(E) };
    $("#go").onclick = () => start("all"); $$("[data-m]").forEach(b => b.onclick = () => start(b.dataset.m));
    return;
  }
  app().innerHTML = head() + stepsBar(0) + `<div class="card start"><div class="eve" style="aspect-ratio:${loc ? loc.w + "/" + loc.h : "900/500"}">
      <img class="bg on" src="${loc ? `img/loc/T${pad(t.id)}/hello.webp?v=2` : `img/fam/${L}/scene.webp?v=3d`}" alt=""><span class="tnum">${t.id}</span></div>
    <button class="main big" id="go">${SL().go}</button>
    <details class="diffbox"><summary>⚙️</summary><div class="diff">${D.st.diff.map(d => `<button data-d="${d.key}" class="${d.key === E.dk ? "on" : ""}">${d[L]}</button>`).join("")}</div></details></div>`;
  $$("[data-d]").forEach(b => b.onclick = () => { E.dk = b.dataset.d; P.t[t.id] = Object.assign(P.t[t.id] || {}, { d: E.dk }); save(); intro(E) });
  $("#go").onclick = () => { E.plan = plan(t, E.dk); showStep(E) };
}
function introText(E) {
  const t = E.t, p = prof(t, E.dk), pl = plan(t, E.dk), ent = (t.entry || {})[P.hero] || {}, host = t.host;
  const hostC = host && chr(host.who), due = dueList().length;
  app().innerHTML = head() + stepsBar(0) + `<div class="box scene"><small class="mute">${U.topic} ${t.id} · ${U.stufe} ${t.stufe} · ${t.niveau}</small><h1>${esc(t.name)}</h1>
   <p>${esc(gform((t.scene || {})[L] || ""))}</p>${ent[L] ? `<p><b>${esc(chr(P.hero)[L])}:</b> ${esc(gform(ent[L]))}</p>` : ""}
   ${host ? `<div class="host"><b>${esc(hostC ? hostC[L] : host.who)}:</b> <span class="de">${host.de}</span> ${sayBtn(host.de)}<div class="tr">${esc(gform(host[L]))}</div></div>` : ""}</div>
   <div class="sticky"><button class="main big" id="go">▶ ${U.startEp}</button></div>`;
  $("#go").onclick = () => { if (host) say(host.de, voSex(host.who)); E.plan = plan(t, E.dk); showStep(E) };
}
/* Знакомство со словом: показывающий стоит перед рисунком спиной к нам, поворачивается и показывает слово;
   чуть позже справа выходит подсказчик и объясняет, где это слово нужно (без перевода и без самого слова) */
const clipBlobs = {};
async function clipURL(url, fresh) {
  if (!clipBlobs[url]) clipBlobs[url] = fetch(url).then(r => r.ok ? r.blob() : null).catch(() => null);
  const b = await clipBlobs[url]; return b ? (fresh ? URL.createObjectURL(b) : (b.__u || (b.__u = URL.createObjectURL(b)))) : url;
}
const HELPERS = ["danya", "nika", "irina", "igor", "lyuda", "vitya", "dog", "cat"];
const IV = "v=1", iClip = n => `img/fam/i/${n}.webp?${IV}`;
async function showStep(E) {
  const t = E.t, list = [...E.plan.nw, ...E.plan.back];
  if (!list.length) return trainStep(E);
  let i = 0;
  const TRL = { ru: ["%!", "Это %!", "= %"], uk: ["%!", "Це %!", "= %"] };     // перевод — коротко
  const draw = () => {        // 05.12: просто карточка — рисунок, слово, перевод, подсказка; без выходящих героев и анимаций смены
    const it = word(list[i]), hint = famOn() && it.hint && (it.hint[L] || it.hint.uk);
    app().innerHTML = head() + stepsBar(1) + blockBar(E.seq ? E : null) + `<div class="card plain loc3 keep"><div class="qbar"><b class="qq"><span class="de">${esc(it.w)}</span></b><span class="cnt"><small>${SL().newT} ${i + 1}/${list.length}</small></span></div>
      ${it.img ? `<div class="ppic"><img src="${it.img}" alt="" decoding="async"></div>` : ""}
      <div class="ansrow"><div class="heard ok"><b class="de">${esc(it.w)}</b> ${sayBtn(it.w)} = ${esc(clTr(it.tr[L]))}</div>${hint ? `<div class="diag lhint">💡 ${esc(hint)}</div>` : ""}</div>
      <div class="navrow"><button class="ghost nxt" id="pv" title="${DL().prev}" aria-label="${DL().prev}" ${i ? "" : "disabled"}>◀</button><span style="flex:1"></span>${slowBtnHTML()}<span style="flex:1"></span><button class="main nxt" id="nx" title="${DL().next}" aria-label="${DL().next}">▶</button></div></div>`;
    const card = $(".card.plain"); if (E.seq) bindBlockBar(E);
    const alive = () => card.isConnected;
    const nxt = list[i + 1] && word(list[i + 1]); if (nxt && nxt.img) new Image().src = nxt.img;
    let moving = false;
    const move = d => { if (moving || !alive()) return; moving = true; i += d; i < 0 ? (i = 0, draw()) : i < list.length ? draw() : (E.seq ? stageDone(E) : trainStep(E)) };
    $("#nx").onclick = () => move(1); $("#pv").onclick = () => { if (i > 0) move(-1) };
    bindSlow();
    say(it.w);
    try { $("#nx").focus({ preventScroll: true }) } catch (e) { }      // 16.12: знакомство само не листается (было 2,6 с) — только ▶ / ◀
  };
  draw();
}
/* ход живой темы: знакомство → выбор → написание → произношение; между ними — экран «дальше» с выбором блока/темы */
let CURE = null;                // текущий эпизод живой темы — для панели «блок N из M · новые слова · следующая тема»
function runStage(E) { CURE = E; const st = E.seq[E.si]; st === "intro" ? showStep(E) : st === "mix" ? mixStep(E) : trainStep(E) }
function blockInfo(E) {
  const t = E.t, want = LV_WANT[lvl()] || ["A1"], all = t.words.filter(w => w.first === t.id && word(w.k) && w.lvl !== "Schrift" && want.includes(w.lvl === "B2" || w.lvl === "C1" ? "B2-C1" : w.lvl)).length || t.words.length;
  const n = Math.max(1, Math.ceil(all/10)), left = planLoc(t).left, cur = Math.min(n, Math.max(1, Math.floor((all - left)/10) + 1));
  return { n, cur };
}
function nextReady(id) { const ids = D.meta.topics.filter(x => x.ready && x.id > id).map(x => x.id); return ids.length ? ids[0] : 0 }
function blockBar(E) {
  if (!E || !E.seq) return "";
  const M = ML(), b = E.bi || (E.bi = blockInfo(E)), nt = E.t.id ? nextReady(E.t.id) : 0, more = E.plan.more > 0;
  return `<div class="blkbar"><span class="blkn">${M.blockN} ${b.cur}/${b.n}</span><span style="flex:1"></span>
    ${more ? `<button class="ghost" data-nb>🔁 ${M.block}</button>` : ""}${nt ? `<button class="ghost" data-nt>⏭ ${M.topicN} ${nt}</button>` : ""}</div>`;
}
function bindBlockBar(E) {
  $$("[data-nb]").forEach(b => b.onclick = () => { E.bi = null; nextBlock(E) });
  $$("[data-nt]").forEach(b => b.onclick = () => nextTopic(E));
}
function nextBlock(E) { E.seen = E.seen || new Set(); [...E.plan.nw, ...E.plan.rv].forEach(k => E.seen.add(k)); E.plan = planLoc(E.t, E.seen); E.si = 0; E.newOk = {}; E.blk = (E.blk || 1) + 1; E.bi = null;
  const b = blockInfo(E); E.bi = { n: b.n, cur: Math.min(b.n, (E.bi0 || b.cur) + E.blk - 1) }; runStage(E) }
function nextTopic(E) { if (!E.t.id) { location.hash = "#/"; return } const id = nextReady(E.t.id) || E.t.id + 1; if (P.cur <= E.t.id) P.cur = id; save(); location.hash = D.byId[id] && D.byId[id].ready ? "#/t/" + id : "#/" }
function stageDone(E) {
  E.si++;
  if (E.si >= E.seq.length) return finish(E);
  const M = ML(), nx = E.seq[E.si], ico = { show: "👆", lwrite: "✍️", lsay: "🎤", build: "🧩", mix: "⚡" }[nx] || "▶", more = E.plan.more > 0;
  app().innerHTML = head() + stepsBar(2) + blockBar(E) + `<div class="card between"><div class="bigico">${ico}</div><button class="main big" id="go">${ico} ${M[nx]}</button>
    <div class="row2">${more ? `<button class="ghost" id="nb">🔁 ${M.block}</button>` : `<button class="ghost" id="nt">⏭ ${M.topic}</button>`}</div></div>`;
  let gone = false; const go = f => () => { if (gone) return; gone = true; f() };
  bindBlockBar(E); $("#go").onclick = go(() => runStage(E)); if ($("#nb")) $("#nb").onclick = go(() => nextBlock(E)); if ($("#nt")) $("#nt").onclick = go(() => nextTopic(E));
  try { $("#go").focus({ preventScroll: true }) } catch (e) { }      // 16.12: экран между этапами сам дальше не идёт (было 3,2 с) — только кнопкой
}
/* «Го!» — микс в темпе: задания чередуются (выбор из трёх, написать, сказать в микрофон, собрать пример со словом).
   Новые слова — по одному: после каждых 3 повторений появляется кнопка 🖍 «нарисовать слово»; рисуют его в 3 раза быстрее.
   Новое слово сразу же отрабатывается и потом ещё дважды другими заданиями; слова на повторение — по одному разу. */
async function mixStep(E) {
  const t = E.t, p = prof(t, E.dk), newQ = E.plan.nw.filter(k => word(k)), total = newQ.length;
  const pool = new Map(), bad = new Set(), need = x => x.nw ? 3 : 1;
  E.plan.rv.filter(k => word(k)).forEach(k => pool.set(k, { k, nw: false, ok: 0, tries: 0, next: 0, types: new Set(), graded: false }));
  let n = 0, since = 0, last = null, lastType = null, wantNew = false, okN = 0, allN = 0, drawn = 0;
  app().innerHTML = head() + stepsBar(2) + `<div id="host"></div>`;
  const host = $("#host");
  const meta = () => `<small>🆕 ${drawn}/${total}${allN ? ` · ✓ ${okN}/${allN}` : ""}</small>`;
  while (true) {
    const open = [...pool.values()].filter(x => x.ok < need(x));
    if (!open.length && !newQ.length) break;
    let cand = open.filter(x => x.k !== last);
    if (!cand.length && !newQ.length) {          // одно слово подряд не крутим: между его повторами — уже выученное в этом заходе
      const fill = [...pool.values()].filter(x => x.k !== last && x.ok >= need(x)).sort((a, b) => a.next - b.next);
      cand = fill.length ? fill.slice(0, 1) : open;
    }
    if (newQ.length && (wantNew || !cand.length)) {
      const k = newQ.shift(), it = word(k), auto = wantNew; wantNew = false;
      await runCard(host, { type: "learn", k, it, wait: !auto, blk: E.blk || 1 }, p, meta());
      drawn++; since = 0; last = null;
      pool.set(k, { k, nw: true, ok: 0, tries: 0, next: n, types: new Set(), graded: false, fresh: true });
      if (newQ.length && word(newQ[0]).img) new Image().src = word(newQ[0]).img;
      continue;
    }
    cand.sort((a, b) => (b.fresh ? 1 : 0) - (a.fresh ? 1 : 0) || a.next - b.next || a.ok - b.ok);
    const x = cand[0], it = word(x.k); x.fresh = false;
    const type = x.nw && x.tries === 0 ? "show" : liveType(it, x.nw ? "prod" : "any", x.types, lastType);
    const canDraw = newQ.length > 0 && since >= 3;
    if (newQ.length && since >= 2 && word(newQ[0]).img) new Image().src = word(newQ[0]).img;
    const r = await runCard(host, Object.assign(makeCard(type, it, p), { blk: E.blk || 1, canDraw }), p, meta());
    n++;
    if (r.draw) wantNew = true;
    if (r.skipped) { x.next = n + 1; continue }     // ушли рисовать, не ответив, — слово вернётся без оценки
    since++; allN++; x.tries++; lastType = type; last = x.k;
    if (r.ok) { okN++; x.ok++; x.types.add(type) } else bad.add(it.w);
    x.next = n + (r.ok ? 2 : 1);
    if (x.tries >= need(x) + 3) x.ok = need(x);       // не застревать на одном слове
    if (!x.graded) { x.graded = true; if (x.nw) { E.newOk[x.k] = r.ok; learnNew(x.k, r.ok, t.id) } else grade(x.k, r.ok, t.id) }
    save();
  }
  E.res.push({ step: "train", ok: okN, all: allN, bad: [...bad] });
  P.ep++; save(); return E.seq ? stageDone(E) : finish(E);
}
async function trainStep(E) {
  const t = E.t, p = prof(t, E.dk), list = [...E.plan.nw, ...E.plan.back];
  if (liveTopic(t)) {            // живая тема: одна карточка на слово, не больше 10 слов, режим — выбранный
    const keys = [...E.plan.nw, ...E.plan.rv].slice(0, 10), st = E.seq ? E.seq[E.si] : E.mode, type = ["lsay", "lwrite", "build"].includes(st) ? st : "show";
    app().innerHTML = head() + stepsBar(2) + `<div id="host"></div>`;
    if (keys.length) {
      const r = await runDeck($("#host"), shuffle(keys).map(k => Object.assign(makeCard(type === "build" && !canBuild(word(k)) ? "lwrite" : type, word(k), p), { blk: E.blk || 1 })), p, (c, ok) => {
        if (!c.k) return; if (E.plan.nw.includes(c.k)) E.newOk[c.k] = (E.newOk[c.k] !== false) && ok; else grade(c.k, ok, t.id) });
      E.res.push(Object.assign({ step: "train" }, r));
      E.plan.nw.forEach(k => learnNew(k, E.newOk[k] !== false, t.id));
    }
    P.ep++; save(); return E.seq ? stageDone(E) : finish(E);
  }
  app().innerHTML = head() + stepsBar(2) + `<div id="host"></div>`;
  if (list.length) {
    const a = shuffle(list).map(k => makeCard(pickType(word(k), p, "rec", E), word(k), p));
    const b = shuffle(list).map(k => makeCard(pickType(word(k), p, "hard", E), word(k), p));
    const cards = [...a.slice(0, Math.ceil(a.length / 2)), ...b.slice(0, Math.ceil(b.length / 2)), ...a.slice(Math.ceil(a.length / 2)), ...b.slice(Math.ceil(b.length / 2))];
    if (p.types.includes("odd")) { const o = makeOdd(t, p); if (o) cards.push(o) }
    const r = await runDeck($("#host"), cards, p, (c, ok) => { if (c.k) E.newOk[c.k] = (E.newOk[c.k] !== false) && ok });
    E.res.push(Object.assign({ step: "train" }, r));
    list.forEach(k => learnNew(k, E.newOk[k] !== false, t.id));
  }
  // невзятые слова уходят в отложенные
  const W = t.words, taken = new Set(list), inC = new Set((t.sets.course.core || []).map(i => W[i] && W[i].k));
  const later = (k, due) => { if (!word(k) || taken.has(k) || (P.srs[k] && P.srs[k].b >= 1)) return; const d = P.def[k]; if (!d || d.due > due) P.def[k] = { t: t.id, due } };
  if (E.dk === "easy") inC.forEach(k => later(k, t.id + 10));
  (t.deferred || []).forEach(i => { const w = W[i]; if (!w) return; later(w.k, Math.max(t.id + 10, FIRST_OF[w.lvl] || t.id + 10)) });
  P.ep++; const r = P.t[t.id] = Object.assign(P.t[t.id] || {}, { d: E.dk }); r.st = r.st === "done" ? "done" : "part"; save();
  reviewStep(E);
}
function reviewCards(keys, p) {
  return keys.map(k => { const s = P.srs[k] || { b: 1 }, it = word(k), want = s.b <= 1 ? "rec" : s.b === 2 ? "prod" : s.b === 4 ? "me" : "hard"; return makeCard(pickType(it, p, want, null), it, p) });
}
async function reviewStep(E) {
  const t = E.t, p = prof(t, E.dk), extra = [...E.plan.nw, ...E.plan.back];
  const keys = [...new Set([...E.plan.rv, ...E.plan.qk.slice(0, 8), ...reviewSet(t, p, extra.concat(E.plan.rv, E.plan.qk), p.review)])].filter(k => word(k));
  if (!keys.length) return sceneStep(E);
  app().innerHTML = head() + stepsBar(3) + `<div id="host"></div>`;
  const r = await runDeck($("#host"), reviewCards(keys, p), p, (c, ok) => { if (c.k) { grade(c.k, ok, t.id); if (ok) P.hw = P.hw.filter(x => x !== c.k) } });
  E.res.push(Object.assign({ step: "review" }, r));
  sceneStep(E);
}
async function sceneStep(E) {
  const t = E.t, p = prof(t, E.dk);
  if (famOn() && D.locs && D.locs[t.id]) return finish(E);
  const own = shuffle(t.words.filter(w => w.first === t.id && word(w.k) && word(w.k).ex && (P.srs[w.k] || {}).b >= 1).map(w => word(w.k)));
  if (!own.length && !t.scene) return finish(E);         // тема базового уровня: без примеров нет и сцены
  let far = shuffle(Object.values(D.lex).filter(x => Math.abs(x.t - t.id) > 8 && D.byId[x.t] && D.byId[x.t].line !== t.line));
  const easyFar = far.filter(x => ["A1", "A2", "Basis", "CORE"].includes(x.lvl)); if (p.i <= 3 && easyFar.length >= 8) far = easyFar;
  app().innerHTML = head() + stepsBar(4) + `<div id="host"></div>`;
  const host = $("#host");
  if (p.scene === "cloud" || !own.length) {
    const fit = own.slice(0, 7), bad = far.slice(0, Math.max(5, 12 - fit.length));
    if (!fit.length || !bad.length) return finish(E);
    const chips = shuffle([...fit.map(x => [x, 1]), ...bad.map(x => [x, 0])]);
    let found = 0, wrong = 0;
    host.innerHTML = `<div class="card"><div class="kind">${U.steps[4]}</div><p>${esc(gform((t.scene || {})[L] || ""))}</p><h3>${U.sceneCloud}</h3><div class="cloud">${chips.map(([x], i) => `<button data-i="${i}">${esc(x.w)}</button>`).join("")}</div><p class="mute" id="cnt"></p><div id="fb"></div></div>`;
    const upd = () => $("#cnt").textContent = `${U.found}: ${found}/${fit.length} · ${U.extra}: ${wrong}`; upd();
    await new Promise(res => $$(".cloud button").forEach(b => b.onclick = () => {
      if (b.disabled) return; const [x, ok] = chips[+b.dataset.i]; b.disabled = true; b.classList.add(ok ? "ok" : "bad"); b.insertAdjacentHTML("beforeend", `<small>${esc(x.tr[L])}</small>`); say(x.w);
      if (ok) { found++; $("#fb").innerHTML = `<div class="fb">${gform(x.ex.de)} ${sayBtn(gform(x.ex.de))}<div class="tr">${esc(gform(x.ex[L]))}</div></div>` } else wrong++;
      upd(); if (found === fit.length) { $("#fb").insertAdjacentHTML("beforeend", `<div class="row" style="margin-top:10px"><button class="main" id="nx">${U.next}</button></div>`); $("#nx").onclick = res }
    }));
    E.scene = { found, all: fit.length, wrong };
  } else if (p.scene === "build") {
    const cand = own.filter(x => { const n = strip(gform(x.ex.de)).split(/\s+/).length; return n >= 3 && n <= 12 });
    const x = cand[0] || own[0], words = strip(gform(x.ex.de)).split(/\s+/);
    let built = [];
    host.innerHTML = `<div class="card"><div class="kind">${U.steps[4]}</div><p class="mute">${esc(gform((t.scene || {})[L] || ""))}</p><h3>${U.sceneBuild}</h3>${p.l1 !== "dict" ? `<p class="tr">${esc(gform(x.ex[L]))}</p>` : ""}
     <div class="slot" id="slot"></div><div class="tiles" id="tiles">${shuffle(words.map((w, i) => [w, i])).map(([w, i]) => `<button data-w="${esc(w)}">${esc(w)}</button>`).join("")}</div><div class="row"><button id="bs">⌫</button><button class="main" id="chk">${U.check}</button></div><div id="fb"></div></div>`;
    const used = [];
    $$("#tiles button").forEach(b => b.onclick = () => { if (b.disabled) return; built.push(b.dataset.w); used.push(b); b.disabled = true; $("#slot").textContent = built.join(" ") });
    $("#bs").onclick = () => { if (!used.length) return; used.pop().disabled = false; built.pop(); $("#slot").textContent = built.join(" ") };
    await new Promise(res => $("#chk").onclick = () => {
      const ok = cmp(built.join(" ")) === cmp(words.join(" ")); $$("#tiles button,#bs,#chk").forEach(b => b.disabled = true);
      $("#fb").innerHTML = `<div class="fb"><div class="verdict ${ok ? "ok" : "bad"}">${ok ? U.right : U.wrong}</div>${gform(x.ex.de)} ${sayBtn(gform(x.ex.de))}<div class="tr">${esc(gform(x.ex[L]))}</div></div><div class="row" style="margin-top:10px"><button class="main" id="nx">${U.next}</button></div>`;
      say(gform(x.ex.de)); E.scene = { found: ok ? 1 : 0, all: 1, wrong: ok ? 0 : 1 }; $("#nx").onclick = res;
    });
  } else {
    const x = own[0], ds = far.slice(0, 2);
    const opts = shuffle([x, ...ds]).map(y => ({ label: strip(gform(y.ex.de)), ok: y === x }));
    const c = { type: "scene", it: x, q: `<span class="sent">${esc(gform((t.scene || {})[L] || t.name))}</span>`, opts };
    const r = await runCard(host, c, p, ""); E.scene = { found: r.ok ? 1 : 0, all: 1, wrong: r.ok ? 0 : 1 };
  }
  finish(E);
}
function streakUpd() { const d = today(); if (P.days[P.days.length - 1] === d) return; P.streak = (P.days[P.days.length - 1] === d - 1) ? P.streak + 1 : 1; P.days.push(d); P.days = P.days.slice(-60) }
function badge(id, txt) { if (!P.badges.find(b => b.id === id)) { P.badges.push({ id, txt, at: Date.now() }); toast("🏅 " + txt) } }
function checkBadges() {
  const done = Object.values(P.t).filter(r => r.st === "done").length, learned = Object.values(P.srs).filter(s => s.b >= 3).length;
  if (done >= 1) badge("first", L === "uk" ? "Перший епізод" : "Первый эпизод");
  [10, 25, 50, 75, 150, 300, 750].forEach(n => done >= n && badge("t" + n, `${n} ${U.topics}`));
  [100, 500, 1000, 2500, 5000].forEach(n => learned >= n && badge("w" + n, `${n} ${U.learned}`));
  [7, 30, 100].forEach(n => P.streak >= n && badge("s" + n, `🔥 ${n} ${U.streak}`));
}
function finish(E) {
  const t = E.t, dd = D.st.diff.find(d => d.key === E.dk), ok = E.res.reduce((a, r) => a + r.ok, 0), all = E.res.reduce((a, r) => a + r.all, 0);
  const pc = all ? Math.round(ok * 100 / all) : 100, xp = Math.round((ok * D.st.xp.card + (E.scene ? E.scene.found * D.st.xp.first : 0) + D.st.xp.episode) * dd.xp);
  P.xp += xp; streakUpd();
  if (window.sitePts) sitePts.add(`wr:${P.tl || "de"}:${t.id}:${Date.now().toString(36)}`, Math.min(30, ok + 3), t.name || "");   // ⭐ баллы сайта: верные карточки + 3 за эпизод
  const left = liveTopic(t) ? planLoc(t).left : 0;      // в живой теме остались слова твоего уровня — тема продолжается
  const r = P.t[t.id] = Object.assign(P.t[t.id] || {}, { st: left > 0 ? "part" : "done", d: E.dk, s: pc, at: Date.now(), x: (P.t[t.id] || {}).x ? P.t[t.id].x + xp : xp });
  if (!left && t.id >= P.cur) { P.cur = t.id + 1; while (P.t[P.cur] && P.t[P.cur].st === "done") P.cur++ }
  (t.cast || []).filter(k => k !== P.hero && chr(k)).forEach(k => P.fr[k] = (P.fr[k] || 0) + 1);
  const bad = [...new Set(E.res.flatMap(r => r.bad))];
  const ent = ((t.entry || {})[P.hero] || {})[L] || "";
  P.diary.unshift({ id: t.id, at: Date.now(), d: E.dk, s: pc, txt: gform(ent), nw: [...E.plan.nw, ...E.plan.back].map(k => word(k).w), bad });
  P.diary = P.diary.slice(0, 400);
  P.scores.push(pc); P.scores = P.scores.slice(-6);
  let lvUp = false; P.up = pc >= 85 ? (P.up || 0) + 1 : 0;
  if (P.up >= 3 && lvl() < 10) { P.lvl = lvl() + 1; P.up = 0; lvUp = true }
  P.log.push({ id: t.id, name: t.name, at: Date.now(), d: E.dk, s: pc, ok, all, nw: E.plan.nw.length + E.plan.back.length, bad, min: Math.round((Date.now() - E.t0) / 6e4), scene: E.scene });
  P.log = P.log.slice(-200);
  checkBadges(); save(); cloudSave();
  const s2 = P.scores.slice(-2), sug = lvUp ? null : s2.length === 2 && s2.every(x => x < 60) && lvl() > 1 ? "easy" : s2.length === 2 && s2.every(x => x > 95) && lvl() < 10 ? "up" : null;
  const nextId = t.id + 1, nx = D.byId[nextId];
  setTimeout(() => confetti(60), 200);
  const loc = D.locs && D.locs[t.id];
  if (famOn() && loc) {
    app().innerHTML = head() + stepsBar(5) + `<div class="card start"><div class="eve" style="aspect-ratio:${loc.w}/${loc.h}"><img class="bg on" src="img/loc/T${pad(loc.asset || t.id)}/cheer.webp?v=1" alt="">
      <div class="bubbles"><div class="cb say big" style="left:50%;top:6%">${esc(SL().done)}</div></div></div>
      <div class="chips"><span>${pc}%</span><span>+${xp} XP</span>${lvUp ? `<span class="lvup">⬆ Lvl ${lvl()}</span>` : ""}</div>${E.seq ? (() => { const M = ML(), more = (planLoc(t, new Set([...(E.seen || []), ...E.plan.nw, ...E.plan.rv])).more || 0) > 0, topicFirst = E.seq.length > 1 || !more;
        return `<button class="main big" id="${topicFirst ? "nt" : "nb"}">${topicFirst ? "⏭ " + M.topic : "🔁 " + M.block}</button>${more ? `<div class="row2"><button class="ghost" id="${topicFirst ? "nb" : "nt"}">${topicFirst ? "🔁 " + M.block : "⏭ " + M.topic}</button></div>` : ""}` })()
        : `<a class="btn main big" href="${nextAction().href}">${SL().next}</a>`}<div id="txlink"></div></div>`;
    need("gram").then(() => { const el = $("#txlink"); if (el && window.txLinkInto) txLinkInto(el, t.id, TL) }).catch(() => { });
    if ($("#nt")) $("#nt").onclick = () => nextTopic(E); if ($("#nb")) $("#nb").onclick = () => { if (E.mode === "all") E.seq = ["mix"]; nextBlock(E) };
    return;
  }
  app().innerHTML = head() + stepsBar(5) + `${famOn() ? `<div class="famrow">${FAM6.map((w, i) => `<img src="${famImg(w, "joy")}" style="--i:${i}" alt="">`).join("")}</div>` : ""}<div class="box"><h1>🎉 ${U.done}</h1><div class="stat"><div><b>${pc}%</b>${U.score}</div><div><b>+${xp}</b>${U.xp}</div>${lvUp ? `<div><b>⬆ ${lvl()}</b>Lvl</div>` : ""}<div><b>${E.plan.nw.length + E.plan.back.length}</b>${U.newWords}</div></div>
   ${ent ? `<p style="margin-top:12px">📔 ${esc(gform(ent))}</p>` : ""}${bad.length ? `<p class="mute">${U.wrong} ${bad.map(esc).join(", ")}</p>` : ""}</div>
   ${sug ? `<div class="box hint">${sug === "easy" ? U.suggestEasy : U.suggestHard} <button id="sgY">${U.yes}</button> <button id="sgN">${U.no}</button></div>` : ""}
   <a class="btn main big" href="${nextAction().href}">${U.next} ▶</a>
   ${E.plan.chest.length ? `<div class="box" style="margin-top:16px"><h3>🧰 ${U.chest}</h3><p>${U.chestTxt(E.plan.chest.length)}</p><button id="chest">${U.openChest}</button></div>` : ""}
   <div id="txlink"></div><p class="links"><a href="#/">${U.home}</a></p>`;
  need("gram").then(() => { const el = $("#txlink"); if (el && window.txLinkInto) txLinkInto(el, t.id, TL) }).catch(() => { });
  if ($("#sgY")) { $("#sgY").onclick = () => { P.lvl = Math.max(1, Math.min(10, lvl() + (sug === "easy" ? -1 : 1))); P.up = 0; P.scores = []; save(); $("#sgY").parentNode.remove() }; $("#sgN").onclick = () => { P.scores = []; save(); $("#sgN").parentNode.remove() } }
  if ($("#chest")) $("#chest").onclick = () => chestRun(E);

}
async function chestRun(E) {
  const t = E.t, p = prof(t, E.dk), list = E.plan.chest.slice(0, 12);
  app().innerHTML = head() + `<h2>🧰 ${U.chest}</h2><div id="host"></div>`;
  const host = $("#host");
  for (let i = 0; i < list.length; i++) {
    const it = word(list[i]);
    host.innerHTML = `<div class="card"><div class="kind">${U.chest} · ${i + 1}/${list.length}<span style="flex:1"></span><small class="mute">${it.lvl}</small></div>${it.img ? `<img class="pic" src="${it.img}" alt="">` : ""}<div class="q">${esc(it.w)} ${sayBtn(it.w)}</div><p class="tr" style="font-size:19px">${esc(it.tr[L])}</p><div class="fb">${exampleHTML(it, Object.assign({}, p, { l1: "always" }), "ex")}</div><div class="row" style="margin-top:10px"><button class="main" id="nx">${U.next}</button></div></div>`;
    say(it.w); await new Promise(r => $("#nx").onclick = r);
  }
  const r = await runDeck(host, shuffle(list).map(k => makeCard(pickType(word(k), p, "rec", null), word(k), p)), p, (c, ok) => { if (c.k) learnNew(c.k, ok, t.id) });
  const xp = Math.round(r.ok * D.st.xp.chest * D.st.diff.find(d => d.key === E.dk).xp); P.xp += xp; badge("chest", L === "uk" ? "Відкрита скриня" : "Открытый сундук"); save(); cloudSave();
  E.plan.chest = E.plan.chest.slice(12);
  host.innerHTML = `<div class="box"><h2>🧰 +${xp} ${U.xp}</h2><p>${r.ok}/${r.all} ${U.score}</p><a class="btn main big" href="${nextAction().href}">${U.next} ▶</a></div>`;
}

/* ---------- Повторение отдельно, праздник, экзамен ---------- */
async function viewReview(kind, n) {
  app().innerHTML = head() + `<p class="mute">…</p>`;
  const curT = lxNext() || D.byId[P.cur] || D.meta.topics[0], t = await topic(curT.ready ? curT.id : 1).catch(() => null);
  await ensureDueLoaded(Object.keys(P.srs));
  const p = prof(t || curT, diffOf(curT.id)); let keys, title, need = 0;
  if (kind === "fest") { title = U.fest(n); keys = shuffle(Object.keys(P.srs).filter(k => word(k) && P.srs[k].t > n - 25 && P.srs[k].t <= n)).slice(0, 30) }
  else if (kind === "exam") { title = U.exam(n); need = 80; keys = shuffle(Object.keys(P.srs).filter(k => word(k) && Math.ceil(P.srs[k].t / 75) === n)).slice(0, 40) }
  else { title = U.review; keys = reviewSet(t, p, [], Math.max(p.review, 20)) }
  if (!keys.length) { app().innerHTML = head() + `<div class="box"><h2>${title}</h2><p>${U.noDue}</p><a class="btn main big" href="#/">${U.home}</a></div>`; return }
  app().innerHTML = head() + `<h2>${title}</h2><div id="host"></div>`;
  const cards = kind === "exam" ? keys.map(k => makeCard(pickType(word(k), p, "hard", null), word(k), p)) : reviewCards(keys, p);
  const r = await runDeck($("#host"), cards, p, (c, ok) => { if (c.k) { grade(c.k, ok); if (ok) P.hw = P.hw.filter(x => x !== c.k) } });
  const pc = Math.round(r.ok * 100 / r.all), xp = r.ok * D.st.xp.review; P.xp += xp; streakUpd();
  let msg = "";
  if (kind === "fest") { P.t["f" + n] = { s: pc, at: Date.now() }; badge("f" + n, title.split(":")[0] + " " + n) }
  if (kind === "exam") { if (pc >= need) { P.t["x" + n] = { s: pc, at: Date.now() }; badge("x" + n, U.exam(n)); msg = U.examPass } else msg = U.examFail }
  P.log.push({ id: kind || "review", name: title, at: Date.now(), s: pc, ok: r.ok, all: r.all, bad: r.bad, nw: 0 }); P.log = P.log.slice(-200);
  checkBadges(); save(); cloudSave();
  $("#host").innerHTML = `<div class="box"><h2>${U.reviewDone}</h2><div class="stat"><div><b>${pc}%</b>${U.score}</div><div><b>+${xp}</b>${U.xp}</div></div>${msg ? `<p><b>${msg}</b></p>` : ""}${r.bad.length ? `<p class="mute">${U.wrong} ${r.bad.map(esc).join(", ")}</p>` : ""}
   <a class="btn main big" href="${nextAction().href}">${U.next} ▶</a></div>`;
}

/* ---------- Дневник и профиль ---------- */
function viewDiary() {
  app().innerHTML = head() + `<h1>📔 ${U.diary}</h1>` + (P.diary.length ? `<ul class="list">${P.diary.map(d => `<li><small class="mute">${new Date(d.at).toLocaleDateString()} · ${U.topic} ${d.id} · ${d.s}%${d.d && d.d !== "course" ? " " + U.diffShort[d.d] : ""}</small><div><b>${esc((D.byId[d.id] || {}).name || "")}</b></div>${d.txt ? `<div>${esc(d.txt)}</div>` : ""}<small class="mute">${(d.nw || []).map(esc).join(" · ")}</small></li>`).join("")}</ul>` : `<p class="mute">${U.diaryEmpty}</p>`);
}
function viewMe() {
  const s = Object.values(P.srs), done = Object.values(P.t).filter(r => r.st === "done").length;
  const fr = Object.entries(P.fr).sort((a, b) => b[1] - a[1]).slice(0, 12);
  app().innerHTML = head() + `<h1>👤 ${esc(P.name)}</h1><div class="stat"><div><b>${done}</b>${U.topics}</div><div><b>${s.filter(x => x.b >= 3).length}</b>${U.learned}</div><div><b>${s.length}</b>${U.inSrs}</div><div><b>${P.streak}</b>${U.streak}</div><div><b>${P.xp}</b>${U.xp}</div></div>
  ${fr.length ? `<h2>${U.friends}</h2><div>${fr.map(([k, n]) => `<div class="row" style="margin:4px 0"><span style="width:150px">${esc(chr(k)[L])}</span><div class="bar" style="flex:1"><i style="width:${Math.min(100, n * 5)}%"></i></div><small>${n}</small></div>`).join("")}</div>` : ""}
  ${P.badges.length ? `<h2>${U.badges}</h2><div>${P.badges.map(b => `<span class="badge">🏅 ${esc(b.txt)}</span>`).join("")}</div>` : ""}
  <h2>${U.hw}</h2><p class="mute">${U.hwTxt}</p><textarea id="hwt"></textarea><div class="row" style="margin-top:6px"><button id="hwb">${U.hwBtn}</button></div>
  <h2>${U.backup}</h2><div class="row"><button id="exp">💾 ${U.exp}</button><label class="btn">📂 ${U.imp}<input type="file" id="imp" accept=".json" hidden></label></div>
  <h2>⚙️</h2><div class="row"><button id="sex">${U.iam} ${isF() ? U.sexF : U.sexM}</button><button id="lang">${L === "uk" ? LNAME.uk.ru : LNAME.ru.uk}</button><button id="fam">🛋 ${F().famOn || ""}: ${famOn() ? F().on : F().off}</button><button id="tl">${TL === "en" ? "🇩🇪 " + U.learnDe : "🇬🇧 " + U.learnEn}</button><button id="usr">${U.switchUser}</button><button id="del">${U.del}</button></div>
  <p class="mute" style="margin-top:20px"><a href="../#hw">${L === "ru" ? "Домашние задания" : "Домашні завдання"}</a></p>`;
  $("#hwb").onclick = async () => { const n = await importHW($("#hwt").value); toast(U.hwOk(n)) };
  $("#exp").onclick = () => { const b = new Blob([JSON.stringify(P)], { type: "application/json" }), a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = `wortreise_${P.name.replace(/[^\p{L}\p{N}]+/gu, "_")}_${new Date().toISOString().slice(0, 10)}.json`; a.click(); P.lastExport = Date.now(); save() };
  $("#imp").onchange = e => { const f = e.target.files[0]; if (!f) return; const r = new FileReader(); r.onload = () => { try { const p = JSON.parse(r.result); if (!p.name || !p.srs) throw 0; const ps = profiles(); if (!ps.includes(p.name)) { ps.push(p.name); saveProfiles(ps) } useProfile(p); save(); toast("✓"); route() } catch (x) { toast("✗ JSON") } }; r.readAsText(f) };
  $("#lang").onclick = () => { P.l1 = L === "uk" ? "ru" : "uk"; useProfile(P); save(); viewMe() };
  $("#sex").onclick = () => { P.sex = isF() ? "m" : "f"; save(); cloudSave(); viewMe() };
  $("#usr").onclick = () => { if (ACC() && window.siteAcc) siteAcc.open(); else location.hash = "#/users" };
  if ($("#fam")) $("#fam").onclick = () => { P.famOff = !P.famOff; save(); viewMe() };
  $("#tl").onclick = async () => {
    const other = TL === "en" ? "de" : "en"; let p = load(P.name, other);
    if (!p && ACC()) { p = await accProfile(other); if (p) { p.name = P.name; p.tl = other; addProfile(P.name, other) } }
    if (!p) { p = newProfile(P.name, P.l1, other); p.hero = P.hero; p.sex = P.sex; const ps = profiles(other); if (!ps.includes(P.name)) { ps.push(P.name); saveProfiles(ps, other) } }
    useProfile(p); save(); cloudSave(true); location.hash = "#/"; route();
  };
  $("#del").onclick = () => { if (!confirm(U.delQ)) return; localStorage.removeItem(PK(P.name, P.tl)); saveProfiles(profiles(P.tl).filter(n => n !== P.name), P.tl); localStorage.removeItem("wr_cur"); P = null; location.hash = "#/"; route() };
}
async function importWords(ws) {
  if (!D.index) D.index = await getJSON(DR + "index.json");
  let n = 0;
  for (const w of ws) { const k = normW(decodeURIComponent(w)); const tid = D.index[k]; if (!tid || !D.byId[tid] || !D.byId[tid].ready) continue; const s = P.srs[k] || (P.srs[k] = { t: tid, b: 1, d: 0, e: -99, n: 0, f: 0 }); s.b = 1; s.d = 0; s.e = -99; if (!P.hw.includes(k)) P.hw.push(k); n++ }
  save(); return n;
}
function importHW(txt) {
  const ws = []; String(txt).split(/\n/).forEach(l => { const m = l.match(/(Слова (?:разминки с ошибкой|розминки з помилкою|на повторення|на повторение))\s*:\s*(.+)$/i); if (m && m[2].trim() !== "—") ws.push(...m[2].split(",").map(x => x.trim()).filter(Boolean)) });
  return importWords(ws);
}

/* ---------- Регистрация: заявка → одобрение преподавателем (письмо) → доступ ---------- */
function jsonp(u) {
  return new Promise((ok, no) => {
    const cb = "cb" + Math.random().toString(36).slice(2), s = document.createElement("script");
    const tm = setTimeout(() => { delete window[cb]; s.remove(); no(new Error("timeout")) }, 10000);
    window[cb] = r => { clearTimeout(tm); delete window[cb]; s.remove(); ok(r) };
    s.onerror = () => { clearTimeout(tm); delete window[cb]; s.remove(); no(new Error("net")) };
    s.src = u + (u.includes("?") ? "&" : "?") + "callback=" + cb; document.head.appendChild(s);
  });
}
const api = q => jsonp(CFG.endpoint + "?" + q);
function pending() { try { return JSON.parse(localStorage.getItem("wr_pending") || "null") } catch (e) { return null } }
function setPending(x) { try { x ? localStorage.setItem("wr_pending", JSON.stringify(x)) : localStorage.removeItem("wr_pending") } catch (e) { } }
const rid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 10);
function langBtns(l1) {
  return `<div class="seg">${[["uk", LNAME[l1].uk], ["ru", LNAME[l1].ru]].map(([k, n]) => `<button type="button" data-l="${k}" class="${k === l1 ? "on" : ""}">${n}</button>`).join("")}</div>`;
}
function bindLang(cb) { $$("[data-l]").forEach(b => b.onclick = () => { $$("[data-l]").forEach(x => x.classList.toggle("on", x === b)); cb(b.dataset.l) }) }
function welcome(l1) { return `<div class="welcome"><div class="logo">${TLS.de.brand} · ${TLS.en.brand}</div><p class="mute">${UI[l1 === "ru" ? "ru" : "uk"].hello}</p>${D.fam ? `<img class="famscene" src="img/fam/${l1 === "ru" ? "ru" : "uk"}/scene.webp?v=3d" alt="">` : ""}</div>` }

/* ---------- Вход по имени или нику; прогресс — на устройстве и в облаке (скрипт Google v7) ---------- */
const nickNorm = s => String(s || "").trim().replace(/\s+/g, " ").slice(0, 40);
function viewStart() {
  if (!localStorage.getItem("wr_ui_l")) viewStart.ask = 1;      // 24.12: родной язык спрашиваем, только если на сайте его ещё не выбрали
  let l1 = L || "uk", tl = localStorage.getItem("wr_cur_tl") || "de", lq = 0, sx = ""; const T = () => UI[l1];
  const acc = ACC();
  if (acc && viewStart.tried !== acc.nick) {             // вошли: прогресс из учётной записи (сначала текущий язык, потом второй)
    viewStart.tried = acc.nick; app().innerHTML = welcome(l1) + `<p class="mute" style="text-align:center">…</p>`;
    (async () => { for (const t of [tl, tl === "de" ? "en" : "de"]) { const p = await accProfile(t);
        if (p) { p.name = acc.nick; p.tl = t; addProfile(acc.nick, t); await useLang(t); useProfile(p); save(); route(); return } }
      viewStart() })();
    return;
  }
  const ps = acc ? [] : [...profiles("de").map(n => [n, "de"]), ...profiles("en").map(n => [n, "en"])];
  const open = async (p) => { await useLang(p.tl); useProfile(p); save(); location.hash = "#/"; route(); cloudPull() };
  const draw = () => {
    app().innerHTML = welcome(l1) + (ps.length ? `<div class="box form"><p class="lbl">${T().contAs}</p><div class="plist">${ps.map(([n, t]) => `<button class="main" data-p="${esc(n)}" data-ptl="${t}">▶ ${TLS[t].flag} ${esc(n)}</button>`).join("")}</div></div>` : "") +
     `<div class="box form"><h1>${ps.length ? T().newp : T().startT}</h1>${acc ? "" : `<p class="mute">${T().startSub}</p>`}
     ${acc ? `<p class="accnick">👤 <b>${esc(acc.nick)}</b></p><input type="hidden" id="nm" value="${esc(acc.nick)}">` : `<label>${T().nick}<input type="text" id="nm" maxlength="40" autocomplete="nickname" autocapitalize="words"></label>
     <p class="accgo"><button type="button" class="ghost" id="accgo">👤 ${l1 === "ru" ? "Войти или зарегистрироваться — прогресс сохранится на любом устройстве" : "Увійти або зареєструватися — прогрес збережеться на будь-якому пристрої"}</button></p>`}
     ${localStorage.getItem("wr_ui_l") && !viewStart.ask ? "" : `<p class="lbl">${T().lang}</p>${langBtns(l1)}`}
     <p class="lbl">${T().tlang}</p><div class="seg">${["de", "en"].map(k => `<button type="button" data-tl="${k}" class="${k === tl ? "on" : ""}">${TLS[k].flag} ${TLS[k].name}</button>`).join("")}</div>
     <p class="lbl">${T().iam}</p><div class="seg">${[["m", T().sexM], ["f", T().sexF]].map(([k, n]) => `<button type="button" data-sx="${k}" class="${k === sx ? "on" : ""}">${n}</button>`).join("")}</div>
     <p class="lbl">${(LVT[l1] || LVT.uk).q}</p><div class="lvq">${LVQ.map((o, i) => `<button type="button" data-lq="${i}" class="${i === lq ? "on" : ""}">${esc(o[l1] || o.uk)}</button>`).join("")}</div>
     <p id="msg" class="msg"></p><button class="main big" id="go">${T().create}</button></div>`;
    bindLang(k => { const v = $("#nm").value; l1 = k; setUiLang(k); draw(); $("#nm").value = v });
    if ($("#accgo")) $("#accgo").onclick = () => window.siteAcc && siteAcc.open("login");
    $$("[data-tl]").forEach(b => b.onclick = () => { tl = b.dataset.tl; $$("[data-tl]").forEach(x => x.classList.toggle("on", x === b)) });
    $$("[data-sx]").forEach(b => b.onclick = () => { sx = b.dataset.sx; $$("[data-sx]").forEach(x => x.classList.toggle("on", x === b)); $("#msg").textContent = "" });
    $$("[data-lq]").forEach(b => b.onclick = () => { lq = +b.dataset.lq; $$("[data-lq]").forEach(x => x.classList.toggle("on", x === b)) });
    $$("[data-p]").forEach(b => b.onclick = () => { const p = load(b.dataset.p, b.dataset.ptl); if (p) open(p) });
    $("#nm").onkeydown = e => { if (e.key === "Enter") $("#go").click() };
    $("#go").onclick = async () => {
      const n = acc ? acc.nick : nickNorm($("#nm").value), msg = $("#msg");
      if (!acc && window.siteNickTaken && window.siteNickTaken(n)) { msg.textContent = l1 === "ru" ? "Это ник преподавателя — выбери другой" : "Це нік викладача — обери інший"; return }      // 24.12: ник Slava — только у преподавателя, после входа
      if (!n) { msg.textContent = T().nameNeed; return }
      const local = load(n, tl);
      if (local) return open(local);
      if (!sx) { msg.textContent = T().sexNeed; return }
      $("#go").disabled = true; msg.textContent = "…";
      let srv = null; if (!acc) try { srv = await api("load=" + encodeURIComponent(cnick(n, tl))) } catch (e) { }
      $("#go").disabled = false; msg.textContent = "";
      if (srv && srv.v === 7 && srv.found) {
        let p = null; try { p = JSON.parse(srv.data) } catch (e) { }
        if (p && p.srs) {
          const done = Object.values(p.t || {}).filter(r => r.st === "done").length;
          msg.innerHTML = `<span class="found">${T().found2(n, done, p.xp || 0)}</span><span class="row" style="margin-top:8px;justify-content:center"><button class="main" id="yes">${T().itsMe}</button><button id="no">${T().otherNick}</button></span>`;
          $("#yes").onclick = async () => { p.name = n; p.tl = tl; if (!p.lvl) p.lvl = LVQ[lq].l; if (!p.sex && !p.hero) p.sex = sx; addProfile(n, tl); await useLang(tl); useProfile(p); save(); location.hash = "#/"; route() };
          $("#no").onclick = () => { msg.textContent = ""; $("#nm").value = ""; $("#nm").focus() };
          return;
        }
      }
      await useLang(tl);
      const p = newProfile(n, l1, tl); p.lvl = LVQ[lq].l; p.sex = sx; addProfile(n, tl); useProfile(p); save(); cloudSave(true); location.hash = "#/"; route();
    };
  };
  draw();
}
function addProfile(n, tl) { const ps = profiles(tl); if (!ps.includes(n)) { ps.push(n); saveProfiles(ps, tl) } }

let saveTimer = null, pulled = false;
function cloudSave(now) {   // после эпизода, повторения, выбора героя; без ожидания ответа
  if (!P) return; clearTimeout(saveTimer);
  const go = () => {
    P.upd = Date.now(); save();
    const done = Object.values(P.t).filter(r => r.st === "done").length, learned = Object.values(P.srs).filter(x => x.b >= 3).length;
    const stat = { cur: P.cur, done, learned, xp: P.xp, hero: P.hero || "", l1: P.l1 };
    if (ACC()) { accReq({ type: "put", key: "wr_" + (P.tl || "de"), data: JSON.stringify(P), stat }).catch(() => { }); return }   // вошли — в учётную запись
    const body = JSON.stringify({ token: CFG.token, type: "save", nick: cnick(P.name, P.tl), data: JSON.stringify(P), stat });
    try { fetch(CFG.endpoint, { method: "POST", mode: "no-cors", headers: { "Content-Type": "text/plain;charset=utf-8" }, body }).catch(() => { }) } catch (e) { }
  };
  now ? go() : (saveTimer = setTimeout(go, 1500));
}
async function cloudPull() {   // раз за сеанс: если в облаке прогресс новее (с другого устройства) — берём его
  if (pulled || !P) return; pulled = true;
  try {
    let p;
    if (ACC()) { p = await accProfile(P.tl || "de"); if (!p) return }
    else { const x = await api("load=" + encodeURIComponent(cnick(P.name, P.tl)));
      if (!x || x.v !== 7 || !x.found) return;
      p = JSON.parse(x.data) }
    if (p && p.srs && (p.upd || 0) > (P.upd || 0) + 1000) { p.name = P.name; useProfile(p); save(); toast(U.synced); route() }
  } catch (e) { }
}

/* ---------- Главная: одна кнопка ---------- */
/* 11.12: следующая тема — первая непройденная своего уровня (уровень ученика → A1 / A2 / B1 / B2-C1), иначе любая непройденная */
function lxNext() {
  if (!D.meta || !D.meta.lx) return D.byId[Math.min(750, P.cur)];
  const want = (LV_WANT[lvl()] || ["A1"]).flatMap(x => x === "B2-C1" ? ["B2", "C1"] : [x]), open = D.meta.topics.filter(t => !(P.t[t.id] && P.t[t.id].st === "done"));
  return open.find(t => want.includes(t.level)) || open[0] || null;
}
function nextAction() {
  const due = dueList().length, cur = lxNext();
  if (due > 60) return { href: "#/review", label: U.goReview, sub: U.due(due), ico: "🔁" };
  if (cur && cur.ready) return { href: "#/t/" + cur.id, label: U.go, sub: `${U.topic} ${cur.id} · ${cur.name}`, ico: "▶" };
  if (due > 0) return { href: "#/review", label: U.goReview, sub: U.due(due), ico: "🔁" };
  return { href: "#/", label: U.goSoon, sub: "", ico: "⏳", off: true };
}
function viewHome() {
  const a = nextAction(), done = Object.values(P.t).filter(r => r.st === "done").length, cur = lxNext(), NT = D.meta.topics.length;
  const learned = Object.values(P.srs).filter(x => x.b >= 3).length, due = dueList().length, pc = Math.round(done * 100 / Math.max(1, NT));
  app().innerHTML = head() + `<div class="homecard"><div class="avatar">${esc((P.name || "?").trim().charAt(0).toUpperCase())}</div><div><div class="hname">${esc(P.name)}</div><small class="mute">${cur ? `${U.topic} ${cur.id} · ${esc(cur.niveau)}` : ""}</small></div></div>
   <a class="btn main huge ${a.off ? "off" : ""}" href="${a.href}"><span class="ico">${a.ico}</span><span><b>${famOn() && !a.off ? SL().go : a.label}</b>${a.sub && !famOn() ? `<small>${esc(a.sub)}</small>` : ""}</span></a>
   <div class="progress"><div class="bar"><i style="width:${Math.max(2, pc)}%"></i></div><small class="mute">${done} / ${NT} · ${learned} ${U.lvlWords}</small></div>
   ${pickCount() ? `<a class="box owntile" href="#/own/pick">🧺 <b>${PKT().title}</b> <small class="mute">${pickCount()}</small></a>` : ""}${famCorner()}<nav class="quick"><a href="#/map">${qIco("map")}<span>${U.map}</span></a><a href="#/review">${qIco("rev")}<span>${U.review}${due ? ` (${due})` : ""}</span></a><a href="#/diary">${qIco("diary")}<span>${U.diary}</span></a><a href="#/me">${qIco("me")}<span>${U.me}</span></a></nav>${lvSwitch()}<p class="mute src">🔊 Kyutai Pocket TTS (CC BY 4.0) · Alba MacKenna, VCTK (CC BY 4.0) · 🎤 OpenAI Whisper (MIT), Transformers.js · 🧠 Gemma 3 (Gemma Terms of Use), MiniLM (Apache-2.0) · 📖 Wiktionary (CC BY-SA), OpenCorpora (CC BY-SA 3.0), VESUM (CC BY-NC-SA 4.0) · 🧩 Universal Dependencies: German GSD, German HDT, English EWT (CC BY-SA 4.0) · 🔁 Tatoeba (CC BY 2.0 FR), OPUS: OpenSubtitles, TED2020, QED, Apertium rus-ukr (GPL-2)</p>`;
  bindLvSwitch();
  if (Date.now() - (P.lastExport || 0) > 7 * 864e5 && Object.keys(P.srs).length > 30) { P.lastExport = Date.now() - 5 * 864e5; save(); toast(U.remind) }
}

boot().catch(e => { app().innerHTML = `<div class="box"><h2>⚠️</h2><p>${esc(e.message)}</p></div>` });
