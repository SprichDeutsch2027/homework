/* Sprich Deutsch · общая шапка сайта и персонаж-помощник.
   Подключается одной строкой на любой странице сайта: <script src="(путь к корню)/site.js" defer></script>
   Шапка с разделами — одна и та же везде; меняется только то, что под ней.
   Помощник — персонаж из наших анимаций в углу экрана: коротко объясняет, что делать в этом разделе
   (первый раз — сам, потом — по нажатию на персонажа). */
(function () {
  if (window.__siteHeader) return; window.__siteHeader = true;
  const me = document.currentScript || [...document.scripts].find(s => /\/site\.js(\?|$)/.test(s.src));
  const BASE = me ? me.src.replace(/site\.js(\?.*)?$/, "") : "/homework/";
  const LS = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v) } catch (e) { return null } };
  const lang = () => { const dl = document.documentElement.lang;                      // тесты ДЗ — на своём языке страницы
    if (!/\/words\//.test(location.pathname) && (dl === "ru" || dl === "uk") && !/\/(index\.html)?$/.test(location.pathname)) return dl;
    return LS("wr_ui_l") === "ru" ? "ru" : "uk" };
  const T = {
    uk: { train: "Тренажер", tx: "Тексти", read: "Чтиво", goethe: "Ґете", gram: "Граматика", hw: "Домашка", hide: "Сховати", more: "Ще підказка" },
    ru: { train: "Тренажёр", tx: "Тексты", read: "Чтиво", goethe: "Гёте", gram: "Грамматика", hw: "Домашка", hide: "Скрыть", more: "Ещё подсказка" } };
  const SEC = [["train", "🧭", "words/#/"], ["tx", "📚", "words/#/tx"], ["read", "📖", "words/#/read"], ["goethe", "🎓", "words/#/goethe"], ["gram", "📐", "words/#/gram"], ["hw", "📝", "index.html#hw"]];
  /* где мы: раздел и «место» внутри него (для подсказки) */
  function where() {
    const p = location.pathname, h = location.hash.replace(/^#\/?/, "");
    if (/\/words\//.test(p)) {
      const a = h.split(/[/?]/).filter(Boolean);
      if (a[0] === "read") return { sec: "read", key: !a[1] ? "read" : a[1] === "new" ? "read-new" : a[2] === "edit" ? "read-edit" : a[2] === "words" ? "read-words" : a[2] === "sent" ? "read-sent" : "read-doc" };
      if (a[0] === "tx") return { sec: "tx", key: a[2] ? "tx-text" : "tx" };
      if (a[0] === "gram") return { sec: "gram", key: a[1] ? null : "gram" };
      if (a[0] === "goethe") return { sec: "goethe", key: "goethe" };
      if (a[0] === "t" || a[0] === "review") return { sec: "train", key: null };          // в уроке свои персонажи
      if (a[0] === "own") return { sec: "train", key: "own" };
      if (a[0] === "map") return { sec: "train", key: "map" };
      return { sec: "train", key: "train" };
    }
    if (/\/(index\.html)?$/.test(p) || p.endsWith("/homework")) return { sec: location.hash === "#hw" ? "hw" : "", key: location.hash === "#hw" ? "hw" : "hub" };
    return { sec: "hw", key: "test" };
  }
  /* персонаж раздела и его реплики (коротко, по-человечески) */
  const WHO = { train: "lyuda", tx: "rosa", read: "irina", goethe: "igor", gram: "nika", hw: "vitya", hub: "danya" };
  const TIPS = {
    uk: {
      hub: ["Привіт! Я Даня. Нагорі — усі розділи, звідки завгодно можна перейти в будь-який.", "Почни з Тренажера: слова теми — з малюнками й озвучкою."],
      train: ["Я Люда. Тут вчимо слова тем: знайомство, вибір з трьох, «скажи», «напиши».", "Одна велика кнопка — і йдемо далі. Рівень можна підкрутити перемикачем."],
      map: ["Це карта тем. Зелене — пройдено, далі — наступна тема."],
      own: ["Тут твої слова з Чтива й фрази з текстів — тренуються так само, як слова тем."],
      read: ["Я Ірина. Встав будь-який текст або сфотографуй сторінку — розкладу слова за рівнями.", "Збережені тексти лежать тут, відкривай будь-коли."],
      "read-new": ["Встав текст або натисни 📷 — я вирівняю фото й прочитаю.", "Після фото перевір текст: камера іноді помиляється."],
      "read-doc": ["Кольори — рівні слів: зелений A1 … фіолетовий C2. Торкнись слова — переклад, граматика, синоніми.", "🔤 Підрядник підпише важкі слова, ▶ прочитає вголос. Виділи кілька слів — і фраза полетить у тренажер."],
      "read-edit": ["Редактор: обери рівень і тисни 🪄 — заміню важкі слова простішими, з артиклями й закінченнями.", "Помаранчеві — можна замінити вручну, ⚠ — важке речення: розбити або зробити активним."],
      "read-words": ["Усі слова тексту за рівнями. ↓ — простіший синонім, ↑ — складніший.", "«✓ Знаю» — і слово більше не підсвічується."],
      "read-sent": ["По одному реченню: оригінал, простіше, дослівно, вирази.", "Стрілками ◀ ▶ — далі; «Нові слова → у тренажер» — все нове з речення."],
      goethe: ["Я Ігор. Тут будуть тренування до іспитів Goethe A1–C1 — за темами курсу.", "Поки готуємо — читай у Чтиві й розбирай Граматику: це саме те, що треба на іспиті."],
      tx: ["Я Роза. Тут короткі тексти до тем: діалог і розповідь — читати легко навіть з нуля.", "Обери тему: спершу текст, потім розбір, питання й тести. Слова з тексту можна одразу вчити в тренажері."],
      "tx-text": ["Торкнись будь-якого слова — хтось із нас пояснить переклад і форму. 🌐 — переклад речення, ▶ — прочитаю вголос.", "Унизу — 🎭 розбір слів і граматики, потім ❓ питання, 🔤 слова і 📐 граматика."],
      gram: ["Я Ніка. Тут наші герої розбирають граматику — по-людськи, з прикладами.", "Обери тему: спершу розмова, потім 5 швидких завдань."],
      hw: ["Я Вітя. Тут домашні тести до уроків. Обирай свій урок."],
      test: ["Роби тест спокійно: відповіді перевіряються одразу.", "Нагорі — всі розділи сайту, якщо захочеш повторити слова."] },
    ru: {
      hub: ["Привет! Я Даня. Наверху — все разделы, из любого места можно перейти в любой.", "Начни с Тренажёра: слова темы — с картинками и озвучкой."],
      train: ["Я Люда. Здесь учим слова тем: знакомство, выбор из трёх, «скажи», «напиши».", "Одна большая кнопка — и идём дальше. Уровень можно подкрутить переключателем."],
      map: ["Это карта тем. Зелёное — пройдено, дальше — следующая тема."],
      own: ["Здесь твои слова из Чтива и фразы из текстов — тренируются так же, как слова тем."],
      read: ["Я Ирина. Вставь любой текст или сфоткай страницу — разложу слова по уровням.", "Сохранённые тексты лежат здесь, открывай когда угодно."],
      "read-new": ["Вставь текст или нажми 📷 — я выровняю фото и прочитаю.", "После фото проверь текст: камера иногда ошибается."],
      "read-doc": ["Цвета — уровни слов: зелёный A1 … фиолетовый C2. Тапни слово — перевод, грамматика, синонимы.", "🔤 Подстрочник подпишет трудные слова, ▶ прочитает вслух. Выдели несколько слов — и фраза улетит в тренажёр."],
      "read-edit": ["Редактор: выбери уровень и жми 🪄 — заменю трудные слова попроще, с артиклями и окончаниями.", "Оранжевые — можно заменить вручную, ⚠ — трудная фраза: разбить или сделать активной."],
      "read-words": ["Все слова текста по уровням. ↓ — синоним попроще, ↑ — посложнее.", "«✓ Знаю» — и слово больше не подсвечивается."],
      "read-sent": ["По одному предложению: оригинал, проще, дословно, выражения.", "Стрелками ◀ ▶ — дальше; «Новые слова → в тренажёр» — всё новое из предложения."],
      goethe: ["Я Игорь. Здесь будут тренировки к экзаменам Goethe A1–C1 — по темам курса.", "Пока готовим — читай в Чтиве и разбирай Грамматику: это как раз то, что нужно на экзамене."],
      tx: ["Я Роза. Здесь короткие тексты к темам: диалог и рассказ — читать легко даже с нуля.", "Выбери тему: сначала текст, потом разбор, вопросы и тесты. Слова из текста можно сразу учить в тренажёре."],
      "tx-text": ["Тапни любое слово — кто-то из нас объяснит перевод и форму. 🌐 — перевод фразы, ▶ — прочитаю вслух.", "Внизу — 🎭 разбор слов и грамматики, потом ❓ вопросы, 🔤 слова и 📐 грамматика."],
      gram: ["Я Ника. Здесь наши герои разбирают грамматику — по-человечески, с примерами.", "Выбери тему: сначала разговор, потом 5 быстрых заданий."],
      hw: ["Я Витя. Здесь домашние тесты к урокам. Выбирай свой урок."],
      test: ["Делай тест спокойно: ответы проверяются сразу.", "Наверху — все разделы сайта, если захочешь повторить слова."] } };

  const css = document.createElement("link"); css.rel = "stylesheet"; css.href = BASE + "site.css?v=2"; document.head.appendChild(css);
  const bar = document.createElement("nav"); bar.className = "sitebar"; document.body.prepend(bar);
  const g = document.createElement("div"); g.className = "sguide"; document.body.appendChild(g);
  let tipN = 0, lastKey = null;
  function drawBar() {
    const w = where(), t = T[lang()];
    bar.innerHTML = `<a class="sb-brand" href="${BASE}">Sprich Deutsch</a><div class="sb-tabs">${SEC.map(([k, ic, href]) => `<a class="sb-tab${w.sec === k ? " on" : ""}" href="${BASE}${href}"><span>${ic}</span>${t[k]}</a>`).join("")}</div>`;
  }
  function drawGuide(open) {
    const w = where(); if (!w.key) { g.innerHTML = ""; return }
    const tips = TIPS[lang()][w.key] || [], who = WHO[w.key.split("-")[0]] || WHO[w.sec] || "danya", t = T[lang()];
    if (!tips.length) { g.innerHTML = ""; return }
    if (w.key !== lastKey) { tipN = 0; lastKey = w.key }
    const seen = (LS("sg_seen") || "").split(",");
    if (open === undefined) open = !seen.includes(w.key);
    if (open && !seen.includes(w.key)) LS("sg_seen", seen.concat(w.key).filter(Boolean).join(","));
    const img = BASE + `words/img/loc/sp/${who}_${open ? "talk" : "idle"}.webp`;
    g.innerHTML = `${open ? `<div class="sg-bub"><button class="sg-x" title="${t.hide}">✕</button>${tips[tipN % tips.length]}${tips.length > 1 ? `<button class="sg-more">${t.more} →</button>` : ""}</div>` : ""}<img class="sg-who" src="${img}" alt="" draggable="false">`;
    g.classList.toggle("open", !!open);
    g.querySelector(".sg-who").onclick = () => drawGuide(!g.classList.contains("open"));
    const x = g.querySelector(".sg-x"); if (x) x.onclick = () => drawGuide(false);
    const m = g.querySelector(".sg-more"); if (m) m.onclick = () => { tipN++; drawGuide(true) };
  }
  function refresh() { drawBar(); drawGuide() }
  window.addEventListener("hashchange", refresh);
  window.siteRefresh = refresh;                // приложение вызывает после смены языка
  refresh();
})();
