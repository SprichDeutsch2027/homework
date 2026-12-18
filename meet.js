/* Sprich Meet — видеоурок прямо на сайте (03.12.2026).
   meet.html            — кабинет преподавателя (вход учётной записью сайта с ником MEET_HOST в Code.gs v14): комнаты, новая комната, ссылка для ученика.
   meet.html#<код>      — комната. Комнаты хранит сервер; преподаватель ли это — проверяет сервер по входу (act host), остальные — ученики.
                          Ссылка на комнату, которой нет на сервере, — «посилання недійсне»; TURN выдаётся только для существующей комнаты.
   Видео и звук идут напрямую между двумя браузерами (WebRTC). Чтобы браузеры нашли друг друга — свой сервер Sprich Signal (адрес — от Code.gs v15)
   и запасной бесплатный сервер PeerJS (0.peerjs.com);
   STUN — Cloudflare и Google; TURN (если прямой путь закрыт сетью) — от Code.gs v13 (GET ?turn=1 → ключи Cloudflare), без него — только STUN.
   Преподаватель — пир «sprichdeutsch-meet-<код>-t», ученик — «…-s-<случайно>» и сам звонит преподавателю (при обрыве — перезванивает).
   Сайт открыт в рамке #mt-site: по нему можно ходить, звонок не рвётся. По каналу данных: ученик сообщает, какая у него страница,
   преподаватель может открыть ученику свою («📍») или сам перейти на страницу ученика («👁»).
   Имя ученика никогда не попадает в адрес: подпись комнаты хранится только у преподавателя. */
(function () {
  "use strict";
  const LS = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v) } catch (e) { return null } };
  const SS = (k, v) => { try { if (v === undefined) return sessionStorage.getItem(k); sessionStorage.setItem(k, v) } catch (e) { return null } };
  const jp = (s, d) => { try { return JSON.parse(s) ?? d } catch (e) { return d } };
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const $ = (s, r) => (r || document).querySelector(s);
  const lang = () => LS("wr_ui_l") === "ru" ? "ru" : "uk";
  /* Журнал связи (16.12): последние события соединения — открылся/закрылся сервер знакомства, ошибки, переподключения, звонок, статус.
     В окошке качества (SD/HD) — номер версии и «Скопировать журнал»: если что-то не так, преподаватель присылает его — видно, что было. */
  const MVER = ((document.currentScript && /[?&]v=(\d+)/.exec(document.currentScript.src || "")) || [])[1] || "?";
  window.sdMeetLog = () => MLOG.join("\n");                         // журнал связи — и из консоли браузера
  const MLOG = (() => { try { const a = JSON.parse(sessionStorage.getItem("sd_meet_log") || "[]"); return Array.isArray(a) ? a.slice(-300) : [] } catch (e) { return [] } })();
  let mlogT = 0;
  function mlog(s) { const d = new Date(); MLOG.push(`${d.toTimeString().slice(0, 8)} ${s}`); if (MLOG.length > 400) MLOG.splice(0, MLOG.length - 400);
    clearTimeout(mlogT); mlogT = setTimeout(() => { try { sessionStorage.setItem("sd_meet_log", JSON.stringify(MLOG.slice(-300))) } catch (e) { } }, 500) }
  mlog(`— страница, v${MVER}, ${navigator.userAgent.replace(/^Mozilla\/5\.0 /, "").slice(0, 90)}`);
  const BASE = location.pathname.replace(/[^/]*$/, "");                          // /homework/
  const EP = "https://script.google.com/macros/s/AKfycbyZrV1bz35yxbLZMEaNNCXC7BvaMmYV6dFYiTEX8qKbhrqB3rgSpaUmAg2FnjohKwxO/exec";
  const PFX = "sprichdeutsch-meet-";
  const ABC = "abcdefghjkmnpqrstuvwxyz23456789";
  const newCode = () => { const a = new Uint32Array(8); crypto.getRandomValues(a); return [...a].map(x => ABC[x % ABC.length]).join("") };
  const PHONE = () => innerWidth < 700;
  const VR = .75;                                                   // 15.12: форма окон видео (высота / ширина) — одна для всех

  const T = {
    uk: {
      title: "Sprich Meet", lead: "Відеоурок просто на сайті: учень бачить вас і урок в одному вікні — і з телефона теж.",
      sched: "📅 Розклад уроків", plan: "📅 Запланувати урок", planDate: "День", planTime: "Час", planDur: "Тривалість", minS: "хв", planWho: "Учень", noAcc: "— учень без акаунта на сайті —", planLb: "Ім'я чи примітка (бачите тільки ви)", planPast: "Цей час уже минув — оберіть інший.", planErr: "Не вдалося запланувати — спробуйте ще раз.", planOk: "Урок заплановано — посилання скопійовано", planOk2: "Урок заплановано", planHow: "Кожен урок — окрема кімната зі своїм посиланням. Посилання діє тільки від 30 хвилин до початку до години після кінця уроку (або до «Завершити урок»). Учень з акаунтом побачить урок на цій сторінці.", today: "Сьогодні", tomorrow: "Завтра", noAccS: "без акаунта", schedEmpty: "Поки нічого не заплановано.", slotBusy: "урок заплановано", mineT: "Ваш урок", joinNow: "▶ Увійти в урок", visT: "Відеоуроки", visLead: "Тут розклад відеоуроків. Посилання на урок надсилає викладач. Якщо у вас є акаунт на сайті і викладач записав вас на урок — він з'явиться тут, і зайти можна одним дотиком.", loginAny: "Увійти", yourLessons: "Ваші уроки", noMine: "Вас поки не записано на урок.", schedFor: "Урок {t}", soonT: "Урок ще не почався", planOld: "Сервер сайту ще не оновлено (потрібен Code.gs v20) — розклад запрацює після оновлення.", soonLead: "Урок {t}. Кімната відкриється о {o} — за 30 хвилин до початку.", soonHow: "Цю сторінку можна не закривати: коли прийде час, урок відкриється сам.", opensAt: "відкриється о {o}", roomsFree: "Кімнати без часу", planned: "Заплановані уроки", rooms: "Мої кімнати", newRoom: "＋ Нова кімната", forWho: "Для кого (бачите тільки ви)", start: "Почати", copy: "🔗 Посилання", del: "Видалити кімнату",
      delQ: "Видалити кімнату? Старе посилання учня перестане працювати.", room: "Кімната", noLabel: "Без підпису",
      haveCode: "Є код від викладача?", code: "Код", enter: "Увійти", badCode: "Код — 6–12 латинських літер і цифр",
      leadOut: "Тут викладач створює кімнати для відеоуроків. Учень заходить за посиланням, яке надіслав викладач.", loginT: "Увійти як викладач",
      loginHow: "Увійдіть через кнопку входу вгорі сайту", checking: "Перевіряємо…", invalid: "Посилання недійсне",
      invalidHow: "Такої кімнати немає. Попроси у викладача нове посилання.", netErr: "Немає зв'язку із сайтом — перевір інтернет",
      notHost: "Акаунт «{n}» не може створювати кімнати. Якщо ти учень — відкрий посилання, яке надіслав викладач.",
      relogin: "Вхід застарів — увійдіть ще раз.", noNew: "Не вдалося створити кімнату — спробуйте ще раз.",
      once: "На один урок — після уроку посилання перестане діяти", myRooms: "До моїх кімнат", onceTill: "Одноразова · діє до {t}", onceGone: "Кімнату видалено — посилання більше не діє.",
      knock: "Ще хтось хоче увійти в урок з іншого пристрою.",
      verifying: "Перевіряємо, що це викладач…", fake: "Це не викладач — з'єднання розірвано.", fakeHow: "Хтось намагався видати себе за викладача. Напиши викладачу.",
      notMine: "Вести уроки можна лише з вашого комп'ютера, а цей пристрій не зареєстрований. Відкрийте кабінет на своєму комп'ютері.",
      notMineHow: "Змінили комп'ютер або очистили браузер? Видаліть властивість MEET_KEY у налаштуваннях скрипта — і відкрийте кабінет на новому комп'ютері.", letIn: "Пустити", noIn: "Ні", denied: "Викладач не пустив цей пристрій в урок.",
      tRoom: "Кімната", tLead: "Надішліть учневі це посилання. Воно постійне — можна користуватися щоразу.",
      share: "📤 Надіслати", copied: "Посилання скопійовано", startLesson: "Почати урок",
      sTitle: "Урок з викладачем", sLead: "Натисни кнопку — увімкнуться камера й мікрофон, і ти побачиш викладача просто тут, поверх уроку.",
      join: "Увійти в урок", note: "Браузер запитає дозвіл на камеру й мікрофон — натисни «Дозволити».",
      teacher: "Викладач", student: "Учень", you: "Ви",
      waitS: "Чекаємо на викладача…", waitT: "Чекаємо на учня…", connecting: "З'єднуємо…", lost: "Зв'язок перервався — відновлюємо…",
      noSrv: "Немає зв'язку із сервером — перевір інтернет", weak: "Слабкий зв'язок", camOff: "Камеру вимкнено", weakMe: "У вас слабкий інтернет", weakMe2: "У вас слабкий інтернет · лише звук", weakS: "Слабкий зв'язок з боку учня", weakT: "Слабкий зв'язок з боку викладача", paused: "Відео на паузі — слабкий інтернет, звук іде",
      busy: "Ця кімната вже відкрита в іншій вкладці чи на іншому пристрої. Закрийте її там і спробуйте ще.",
      mic: "Мікрофон", cam: "Камера", flip: "Інша камера", size: "Розмір вікна", mini: "Згорнути", q: "Якість зображення", qEco: "Економ", qStd: "Звичайна", qHd: "HD", qHow: "Одна на двох: змінюється і у вас, і у співрозмовника. Якщо інтернет не встигає, якість знижується сама (↓) і повертається, коли зв'язок покращиться; звук завжди важливіший за відео.", qSend: "Відправляю", qAuto: "авто ↓{n}", qPause: "відео на паузі", pronT: "Звук", pron: "🗣 Режим вимови: без шумозаглушення — чути ü, ö, ch, s/z як є", pronHow: "Вмикається у вас і в учня. Краще в тихій кімнаті: фоновий шум теж буде чути.", pronOn: "Викладач увімкнув режим вимови", pronOff: "Режим вимови вимкнено",
      dev: "Камера, мікрофон, вигляд", spk: "Динамік", lvl: "Скажіть щось — смужка має рухатися.", micMuted: "Мікрофон вимкнено кнопкою внизу.", testSnd: "🔊 Перевірити звук",
      view: "Вигляд", split: "Два вікна поруч: викладач ліворуч, учень праворуч", short: "Низьке вікно", mnN: "📌 Помітки й дошка з уроку: {n}", mnAccHow: "Збережіть їх у свій профіль — вони будуть на цьому уроці й у «Нотатках» на будь-якому пристрої.", mnFileHow: "Збережіть їх на комп'ютер, щоб не загубити: зараз вони є тільки в цьому браузері.", mnAcc: "💾 Зберегти в профіль", mnFile: "⬇ Зберегти на комп'ютер", mnOr: "Є акаунт на сайті?", mnLogin: "Увійти", mnOkAcc: "✓ Збережено в профілі: відкриєш урок — усе на своїх місцях; і в «Нотатках»", mnOkFile: "✓ Файл збережено", mnErr: "Не вдалося зберегти — спробуйте ще раз", mnAsk: "Зберегти помітки з уроку, перш ніж закрити?", mnSaveClose: "Зберегти й закрити", mnNoClose: "Закрити без збереження", mnPill: "📌 Зберегти помітки з уроку", mnWait: "Зберігаю…", side: "Обабіч вправи: викладач ліворуч, учень праворуч — текст не закривають", sideNo: "Замало місця, щоб вікна стали обабіч тексту, — вигляд звичайний", fold: "Згорнути кнопки", unfold: "Розгорнути кнопки", pgFold: "Згорнути", pgOpen: "Розгорнути", devN: "Пристрій {n}", noDev: "Не знайдено",
      qGet: "Отримую", qFps: "к/с", qKb: "кбіт/с", qRtt: "затримка", qMs: "мс", qDirect: "напряму", qRelay: "через сервер-посередник", qWeak: "Зв'язок слабкий — спробуйте «Економ».", qWait: "Ще немає з'єднання.", logCopy: "Скопіювати журнал зв'язку", logCopied: "Журнал скопійовано — вставте його в чат", upd: "Є нова версія відеоуроку — оновіть сторінку, коли буде зручно", updBtn: "Оновити", qSet: "Якість: {q}", end: "Завершити урок",
      send: "📍 Показати учню, де я", follow: "👁 Перейти до учня", stOn: "Учень зараз:", sent: "Учень бачить те саме місце",
      opened: "Викладач показав тобі місце на сторінці", lead: "Вести учня за собою (він бачить те саме місце)",
      hlDel: "✕ Стерти", hlAll: "Стерти все на сторінці", sendLink: "🔗 Посилання для учня",
      ended: "Урок завершено", endedBy: "Викладач завершив урок", endedByS: "Учень вийшов з уроку", back: "Повернутися в урок", close: "Закрити",
      deny: "Немає доступу до камери й мікрофона", denyHow: ["Натисни 🔒 або ⓘ ліворуч від адреси сайту.", "Дозволь «Камера» і «Мікрофон».", "Натисни «Спробувати ще»."],
      noCamMic: "Не знайшли ні камери, ні мікрофона. Перевір, чи їх не зайняла інша програма.", retry: "Спробувати ще",
      oldBr: "Цей браузер не вміє відеодзвінки. Відкрий посилання в Chrome або Safari (не всередині Telegram, Instagram чи Viber).",
      sound: "🔊 Увімкнути звук", leaveQ: "Урок ще йде. Вийти?", invite: "Урок · Sprich Deutsch",
      two: "👥 Два учні — в урок можуть зайти двоє учнів (кожен зі свого пристрою), і вони бачать і чують одне одного", twoS: "👥 два учні", student2: "Учень 2", mate: "Другий учень" },
    ru: {
      title: "Sprich Meet", lead: "Видеоурок прямо на сайте: ученик видит вас и урок в одном окне — и с телефона тоже.",
      sched: "📅 Расписание уроков", plan: "📅 Запланировать урок", planDate: "День", planTime: "Время", planDur: "Длительность", minS: "мин", planWho: "Ученик", noAcc: "— ученик без аккаунта на сайте —", planLb: "Имя или пометка (видите только вы)", planPast: "Это время уже прошло — выберите другое.", planErr: "Не удалось запланировать — попробуйте ещё раз.", planOk: "Урок запланирован — ссылка скопирована", planOk2: "Урок запланирован", planHow: "Каждый урок — отдельная комната со своей ссылкой. Ссылка работает только от 30 минут до начала до часа после конца урока (или до «Завершить урок»). Ученик с аккаунтом увидит урок на этой странице.", today: "Сегодня", tomorrow: "Завтра", noAccS: "без аккаунта", schedEmpty: "Пока ничего не запланировано.", slotBusy: "урок запланирован", mineT: "Ваш урок", joinNow: "▶ Войти в урок", visT: "Видеоуроки", visLead: "Здесь расписание видеоуроков. Ссылку на урок присылает преподаватель. Если у вас есть аккаунт на сайте и преподаватель записал вас на урок — он появится здесь, и войти можно одним касанием.", loginAny: "Войти", yourLessons: "Ваши уроки", noMine: "Вас пока не записали на урок.", schedFor: "Урок {t}", soonT: "Урок ещё не начался", planOld: "Сервер сайта ещё не обновлён (нужен Code.gs v20) — расписание заработает после обновления.", soonLead: "Урок {t}. Комната откроется в {o} — за 30 минут до начала.", soonHow: "Эту страницу можно не закрывать: когда придёт время, урок откроется сам.", opensAt: "откроется в {o}", roomsFree: "Комнаты без времени", planned: "Запланированные уроки", rooms: "Мои комнаты", newRoom: "＋ Новая комната", forWho: "Для кого (видите только вы)", start: "Начать", copy: "🔗 Ссылка", del: "Удалить комнату",
      delQ: "Удалить комнату? Старая ссылка ученика перестанет работать.", room: "Комната", noLabel: "Без подписи",
      haveCode: "Есть код от преподавателя?", code: "Код", enter: "Войти", badCode: "Код — 6–12 латинских букв и цифр",
      leadOut: "Здесь преподаватель создаёт комнаты для видеоуроков. Ученик заходит по ссылке, которую прислал преподаватель.", loginT: "Войти как преподаватель",
      loginHow: "Войдите через кнопку входа вверху сайта", checking: "Проверяем…", invalid: "Ссылка недействительна",
      invalidHow: "Такой комнаты нет. Попроси у преподавателя новую ссылку.", netErr: "Нет связи с сайтом — проверь интернет",
      notHost: "Аккаунт «{n}» не может создавать комнаты. Если ты ученик — открой ссылку, которую прислал преподаватель.",
      relogin: "Вход устарел — войдите ещё раз.", noNew: "Не удалось создать комнату — попробуйте ещё раз.",
      once: "На один урок — после урока ссылка перестанет работать", myRooms: "К моим комнатам", onceTill: "Одноразовая · действует до {t}", onceGone: "Комната удалена — ссылка больше не работает.",
      knock: "Кто-то ещё хочет войти в урок с другого устройства.",
      verifying: "Проверяем, что это преподаватель…", fake: "Это не преподаватель — соединение разорвано.", fakeHow: "Кто-то пытался выдать себя за преподавателя. Напиши преподавателю.",
      notMine: "Вести уроки можно только с вашего компьютера, а это устройство не зарегистрировано. Откройте кабинет на своём компьютере.",
      notMineHow: "Сменили компьютер или очистили браузер? Удалите свойство MEET_KEY в настройках скрипта — и откройте кабинет на новом компьютере.", letIn: "Пустить", noIn: "Нет", denied: "Преподаватель не пустил это устройство в урок.",
      tRoom: "Комната", tLead: "Отправьте ученику эту ссылку. Она постоянная — можно пользоваться каждый раз.",
      share: "📤 Отправить", copied: "Ссылка скопирована", startLesson: "Начать урок",
      sTitle: "Урок с преподавателем", sLead: "Нажми кнопку — включатся камера и микрофон, и ты увидишь преподавателя прямо здесь, поверх урока.",
      join: "Войти в урок", note: "Браузер спросит разрешение на камеру и микрофон — нажми «Разрешить».",
      teacher: "Преподаватель", student: "Ученик", you: "Вы",
      waitS: "Ждём преподавателя…", waitT: "Ждём ученика…", connecting: "Соединяем…", lost: "Связь прервалась — восстанавливаем…",
      noSrv: "Нет связи с сервером — проверь интернет", weak: "Слабая связь", camOff: "Камера выключена", weakMe: "У вас слабый интернет", weakMe2: "У вас слабый интернет · только звук", weakS: "Слабая связь со стороны ученика", weakT: "Слабая связь со стороны преподавателя", paused: "Видео на паузе — слабый интернет, звук идёт",
      busy: "Эта комната уже открыта в другой вкладке или на другом устройстве. Закройте её там и попробуйте ещё раз.",
      mic: "Микрофон", cam: "Камера", flip: "Другая камера", size: "Размер окна", mini: "Свернуть", q: "Качество изображения", qEco: "Эконом", qStd: "Обычное", qHd: "HD", qHow: "Одно на двоих: меняется и у вас, и у собеседника. Если интернет не успевает, качество снижается само (↓) и возвращается, когда связь улучшится; звук всегда важнее видео.", qSend: "Отправляю", qAuto: "авто ↓{n}", qPause: "видео на паузе", pronT: "Звук", pron: "🗣 Режим произношения: без шумоподавления — слышно ü, ö, ch, s/z как есть", pronHow: "Включается у вас и у ученика. Лучше в тихой комнате: фоновый шум тоже будет слышен.", pronOn: "Преподаватель включил режим произношения", pronOff: "Режим произношения выключен",
      dev: "Камера, микрофон, вид", spk: "Динамик", lvl: "Скажите что-нибудь — полоска должна двигаться.", micMuted: "Микрофон выключен кнопкой внизу.", testSnd: "🔊 Проверить звук",
      view: "Вид", split: "Два окна рядом: преподаватель слева, ученик справа", short: "Низкое окно", mnN: "📌 Пометки и доска с урока: {n}", mnAccHow: "Сохраните их в свой профиль — они будут на этом уроке и в «Заметках» на любом устройстве.", mnFileHow: "Сохраните их на компьютер, чтобы не потерять: сейчас они есть только в этом браузере.", mnAcc: "💾 Сохранить в профиль", mnFile: "⬇ Сохранить на компьютер", mnOr: "Есть аккаунт на сайте?", mnLogin: "Войти", mnOkAcc: "✓ Сохранено в профиле: откроешь урок — всё на своих местах; и в «Заметках»", mnOkFile: "✓ Файл сохранён", mnErr: "Не удалось сохранить — попробуйте ещё раз", mnAsk: "Сохранить пометки с урока, прежде чем закрыть?", mnSaveClose: "Сохранить и закрыть", mnNoClose: "Закрыть без сохранения", mnPill: "📌 Сохранить пометки с урока", mnWait: "Сохраняю…", side: "По бокам упражнения: преподаватель слева, ученик справа — текст не закрывают", sideNo: "Мало места, чтобы окна встали по бокам текста, — вид обычный", fold: "Свернуть кнопки", unfold: "Развернуть кнопки", pgFold: "Свернуть", pgOpen: "Развернуть", devN: "Устройство {n}", noDev: "Не найдено",
      qGet: "Получаю", qFps: "к/с", qKb: "кбит/с", qRtt: "задержка", qMs: "мс", qDirect: "напрямую", qRelay: "через сервер-посредник", qWeak: "Связь слабая — попробуйте «Эконом».", qWait: "Ещё нет соединения.", logCopy: "Скопировать журнал связи", logCopied: "Журнал скопирован — вставьте его в чат", upd: "Есть новая версия видеоурока — обновите страницу, когда будет удобно", updBtn: "Обновить", qSet: "Качество: {q}", end: "Завершить урок",
      send: "📍 Показать ученику, где я", follow: "👁 Перейти к ученику", stOn: "Ученик сейчас:", sent: "Ученик видит то же место",
      opened: "Преподаватель показал тебе место на странице", lead: "Вести ученика за собой (он видит то же место)",
      hlDel: "✕ Стереть", hlAll: "Стереть всё на странице", sendLink: "🔗 Ссылка для ученика",
      ended: "Урок завершён", endedBy: "Преподаватель завершил урок", endedByS: "Ученик вышел из урока", back: "Вернуться в урок", close: "Закрыть",
      deny: "Нет доступа к камере и микрофону", denyHow: ["Нажми 🔒 или ⓘ слева от адреса сайта.", "Разреши «Камера» и «Микрофон».", "Нажми «Попробовать ещё»."],
      noCamMic: "Не нашли ни камеры, ни микрофона. Проверь, не заняты ли они другой программой.", retry: "Попробовать ещё",
      oldBr: "Этот браузер не умеет видеозвонки. Открой ссылку в Chrome или Safari (не внутри Telegram, Instagram или Viber).",
      sound: "🔊 Включить звук", leaveQ: "Урок ещё идёт. Выйти?", invite: "Урок · Sprich Deutsch",
      two: "👥 Два ученика — в урок могут войти двое учеников (каждый со своего устройства), и они видят и слышат друг друга", twoS: "👥 два ученика", student2: "Ученик 2", mate: "Второй ученик" } };
  const t = k => T[lang()][k];
  const ICO = {
    dev: '<path d="M4 6h9M17 6h3M4 12h3M11 12h9M4 18h11M19 18h1"/><circle cx="15" cy="6" r="2"/><circle cx="9" cy="12" r="2"/><circle cx="17" cy="18" r="2"/>',
    mic: '<path d="M12 3a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3z"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/>',
    micOff: '<path d="M9 9v3a3 3 0 0 0 5.1 2.1M15 10.5V6a3 3 0 0 0-5.7-1.3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 10.9 4.8M18.4 13.2a6.5 6.5 0 0 0 .1-1.7M12 18v3M3.5 3.5l17 17"/>',
    cam: '<rect x="2.5" y="6.5" width="13" height="11" rx="2.5"/><path d="m15.5 10.5 6-3.5v10l-6-3.5"/>',
    camOff: '<path d="M15.5 13v2a2.5 2.5 0 0 1-2.5 2.5H5A2.5 2.5 0 0 1 2.5 15V9A2.5 2.5 0 0 1 5 6.5h1.5M10.5 6.5H13A2.5 2.5 0 0 1 15.5 9v.5l6-3.5v10M3 3l18 18"/>',
    flip: '<path d="M4 8.5A2.5 2.5 0 0 1 6.5 6h1.8l1.4-2h4.6l1.4 2h1.8A2.5 2.5 0 0 1 20 8.5v9a2.5 2.5 0 0 1-2.5 2.5h-11A2.5 2.5 0 0 1 4 17.5z"/><path d="M9 12.5a3 3 0 0 1 5.2-2M15 13a3 3 0 0 1-5.2 2"/><path d="M14.6 8.6v2h-2M9.4 17v-2h2"/>',
    size: '<path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7"/>',
    mini: '<path d="M5 12h14"/>',
    up: '<path d="m6 15 6-6 6 6"/>', down: '<path d="m6 9 6 6 6-6"/>',
    more: '<circle cx="5" cy="12" r="1.4" fill="currentColor"/><circle cx="12" cy="12" r="1.4" fill="currentColor"/><circle cx="19" cy="12" r="1.4" fill="currentColor"/>',
    end: '<path d="M3.5 14.5c5-4.8 12-4.8 17 0l-2.3 2.6-3.4-1.4v-2.5c-1.9-.6-3.7-.6-5.6 0v2.5l-3.4 1.4z" fill="currentColor"/>' };
  const ico = k => `<svg viewBox="0 0 24 24" aria-hidden="true">${ICO[k]}</svg>`;

  const ui = $("#mt-ui"), frame = $("#mt-site");
  const S = { code: "", role: "", srv: "", peers: null, kinds: [], via: "p", peer: null, call: null, conn: null, local: null, mic: true, cam: true, facing: "user", live: false, ended: false,
    rMic: true, rCam: true, sPage: null, dialT: 0, watchT: 0, statT: 0, discAt: 0, busyN: 0, ice: null, wake: null, size: "", pos: null, cams: 0,
    two: false, B: null, rel: {}, mate: null };
  /* 👥 два ученика (05.12): комната на двоих — отметка только на компьютере преподавателя (localStorage sd_meet_two — список кодов), серверу она не нужна.
     Ученик 1 — как раньше (S.call / S.conn), ученик 2 — S.B {call, conn, live, rMic, rCam}. Каждый звонит преподавателю и проверяет его подпись.
     Друг друга ученики видят через преподавателя: он пересылает каждому видео и звук другого отдельным звонком (metadata {rel: 1}). */
  const twoList = () => jp(LS("sd_meet_two"), []);
  const twoGet = c => twoList().includes(c);
  const twoSet = (c, on) => { const a = twoList().filter(x => x !== c); if (on) a.push(c); LS("sd_meet_two", JSON.stringify(a.slice(-200))) };

  /* ---------- комнаты преподавателя: хранит сервер (Code.gs v14), создаёт только учётная запись из MEET_HOST ---------- */
  const TK = "61319aa1a62c";
  const acc = () => { const a = jp(LS("sd_acc"), null); return a && a.nick && a.tok ? a : null };
  async function api(o, ms) {                                        // POST на Code.gs, как site.js (text/plain — без лишних проверок браузера)
    const ac = new AbortController(), tm = setTimeout(() => ac.abort(), ms || 25000);   // 04.12: зависший запрос больше не держит «Проверяем…» навсегда
    try { const r = await fetch(EP, { method: "POST", headers: { "Content-Type": "text/plain;charset=utf-8" }, body: JSON.stringify(Object.assign({ token: TK }, o)), signal: ac.signal });
      return await r.json() } finally { clearTimeout(tm) }
  }
  function slowBtn(n) {                                              // сервер Google молчит дольше 8 с — кнопка «Попробовать ещё» (то же, что перезагрузка страницы)
    return setTimeout(() => { if (n !== routeN || S.live || S.peer) return; const c = $(".mt-card", ui); if (!c || c.querySelector(".mt-big")) return;
      const b = document.createElement("button"); b.className = "mt-big"; b.textContent = t("retry"); b.onclick = () => route(); c.appendChild(b) }, 8000);
  }
  async function getJ(q) { const ac = new AbortController(), tm = setTimeout(() => ac.abort(), 15000); try { return await (await fetch(EP + q, { signal: ac.signal })).json() } finally { clearTimeout(tm) } }
  let ROOMS = [];
  const hhmm = ms => new Date(ms).toLocaleTimeString(lang() === "ru" ? "ru-RU" : "uk-UA", { hour: "2-digit", minute: "2-digit" });
  const roomOf = c => ROOMS.find(x => x.c === c) || null;

  /* ---------- компьютер преподавателя (Code.gs v16) ----------
     Браузер преподавателя один раз создаёт пару ключей ECDSA P-256: закрытый — в IndexedDB, его нельзя вынуть (extractable: false),
     открытый — на сервер (MEET_KEY, записывается только первый). Ученик в начале урока шлёт случайное число, преподаватель подписывает
     «код|число|отпечаток DTLS видео|отпечаток DTLS канала данных» — ученик проверяет подпись открытым ключом с сервера и что отпечатки — его собеседника.
     Пока проверки нет, ученик ничего не отправляет (камера и микрофон выключены) и не видит/не слышит собеседника. */
  const enc = s => new TextEncoder().encode(s);
  const b64 = buf => btoa(String.fromCharCode(...new Uint8Array(buf)));
  const unb64 = s => Uint8Array.from(atob(s), ch => ch.charCodeAt(0));
  const fpOf = d => { const m = d && d.sdp && d.sdp.match(/a=fingerprint:\S+ ([0-9A-Fa-f:]+)/); return m ? m[1].toUpperCase() : "" };
  function idb(mode, fn) { return new Promise((res, rej) => { const r = indexedDB.open("sprich-meet", 1);
    r.onupgradeneeded = () => r.result.createObjectStore("k"); r.onerror = () => rej(r.error);
    r.onsuccess = () => { const tx = r.result.transaction("k", mode), q = fn(tx.objectStore("k")); q.onsuccess = () => res(q.result); q.onerror = () => rej(q.error) } }) }
  async function devKey() {
    let k = await idb("readonly", st => st.get("host")).catch(() => null);
    if (k && k.priv && k.jwk) return k;
    const kp = await crypto.subtle.generateKey({ name: "ECDSA", namedCurve: "P-256" }, false, ["sign", "verify"]);
    const j = await crypto.subtle.exportKey("jwk", kp.publicKey);
    k = { priv: kp.privateKey, jwk: { kty: "EC", crv: "P-256", x: j.x, y: j.y } };
    await idb("readwrite", st => st.put(k, "host"));
    return k;
  }
  async function deviceMine() {                                     // этот компьютер — тот, что записан на сервере?
    // 16.12: отметка «мой компьютер» — постоянная (localStorage, раньше — до закрытия вкладки): страница не ждёт сервер,
    // а проверка идёт в фоне — если на сервере записан другой компьютер (сменили MEET_KEY), отметка снимается. Защиту урока это не меняет:
    // ученик всё равно проверяет подпись преподавателя ключом с сервера.
    const k = await devKey(), tok = acc().tok;
    const ask = () => api({ type: "meet", act: "key", tok, jwk: k.jwk });
    if (LS("sd_meet_mine") === k.jwk.x) { ask().then(r => { if (r && r.ok && !r.mine) LS("sd_meet_mine", null) }).catch(() => { }); return true }
    const r = await ask();
    if (r && r.ok && r.mine) { LS("sd_meet_mine", k.jwk.x); return true }
    return false;
  }
  const notMineCard = () => card(`<h1><i>!</i>${esc(t("title"))}</h1><p class="mt-lead">${esc(t("notMine"))}</p><p class="mt-note">${esc(t("notMineHow"))}</p>`);
  const roomUrl = c => location.origin + BASE + "meet.html#" + c;
  const roomLabel = c => { const r = ROOMS.find(x => x.c === c); return r && r.lb ? r.lb : t("room") + " " + c.slice(0, 4).toUpperCase() };

  /* ---------- сайт в рамке ---------- */
  function okPath(u) { try { const x = new URL(u, location.href); return x.origin === location.origin && x.pathname.startsWith(BASE) && !/\/meet\.html$/.test(x.pathname) ? x : null } catch (e) { return null } }
  const framePath = () => { try { const l = frame.contentWindow.location; return l.pathname + l.search + l.hash } catch (e) { return "" } };
  const frameTitle = () => { try { return frame.contentDocument.title || "" } catch (e) { return "" } };
  function frameGo(u) { const x = okPath(u); if (!x) return; try { frame.contentWindow.location.href = x.href } catch (e) { frame.src = x.href } }
  let lastPg = "";
  function pgTick() {
    const p = framePath(); if (!p || p === "about:blank") return;
    if (S.live && S.role === "s") mnSeen(p);
    if (p !== lastPg) { lastPg = p; SS("sd_meet_page", p); if (S.role === "s" && S.verified) send({ t: "pg", u: p, ti: frameTitle(), pos: posGet() }); if (S.role === "t" && S.lead) leadNow() }
  }
  frame.addEventListener("load", () => { lastPg = ""; pgTick(); setTimeout(pgTick, 600); frameHook() });   // заголовок страницы появляется чуть позже

  /* ---------- место на странице (04.12): «📍 Показати учню, де я», «👁 Перейти до учня», «Вести учня за собою» ----------
     Якорь: элемент под верхом окна (путь индексов от body + отпечаток текста) и доля его высоты; запасной — доля всей прокрутки. */
  const TOPPAD = 96;
  const fdoc = () => { try { return frame.contentDocument } catch (e) { return null } };
  const fwin = () => { try { return frame.contentWindow } catch (e) { return null } };
  const fnv = s => { let h = 2166136261; for (const ch of String(s)) { h ^= ch.codePointAt(0); h = Math.imul(h, 16777619) >>> 0 } return h.toString(36) };
  const txtOf = e => (e && e.textContent || "").replace(/\s+/g, " ").trim().slice(0, 80);
  const NOTMINE = ".sitebar,.sguide,.smn-layer,.mt-hlL,.mt-hlB,.sd-pop,.sbk,.stt";
  const posRoot = d => d.querySelector(".page") || d.querySelector("main") || d.body;   // путь — от содержимого страницы (шапку и плашки сайт вставляет по-разному)
  function pathOf(el, root) { const p = []; while (el && el !== root) { const par = el.parentElement; if (!par) return null; p.unshift([...par.children].indexOf(el)); el = par } return el === root ? p : null }
  function byPath(p, root) { let el = root; for (const i of p || []) { el = el && el.children[i]; if (!el) return null } return el }
  function posGet() {
    const d = fdoc(), w = fwin(); if (!d || !w || !d.body) return null;
    const max = Math.max(1, d.documentElement.scrollHeight - w.innerHeight), out = { r: +(w.scrollY / max).toFixed(4) };
    let el = null;
    for (const y of [TOPPAD, TOPPAD + 50, w.innerHeight * .4]) for (const x of [w.innerWidth / 2, w.innerWidth * .3, w.innerWidth * .7]) {
      if (el) break; const e = d.elementFromPoint(x, y); if (e && e !== d.body && e !== d.documentElement && !(e.closest && e.closest(NOTMINE))) el = e }
    const inl = e => /^inline/.test((w.getComputedStyle(e) || {}).display || "");     // берём строку-блок (абзац, пункт), а не всю вправу — так точнее при другой ширине
    while (el && el.parentElement && el.parentElement !== d.body && (inl(el) || el.getBoundingClientRect().height < 16)) el = el.parentElement;
    const root = posRoot(d);
    if (el && root.contains(el)) { const r = el.getBoundingClientRect(), p = pathOf(el, root); if (p) { out.p = p; out.g = el.tagName; out.f = +((TOPPAD - r.top) / Math.max(1, r.height)).toFixed(4); out.h = fnv(txtOf(el)) } }
    return out;
  }
  function posSet(pos, smooth) {
    const d = fdoc(), w = fwin(); if (!pos || !d || !w || !d.body) return;
    const root = posRoot(d); let y = null, el = pos.p ? byPath(pos.p, root) : null;
    if (el && pos.h && fnv(txtOf(el)) !== pos.h) el = null;
    if (!el && pos.h && /^[A-Z0-9]{1,10}$/.test(pos.g || "")) el = [...root.getElementsByTagName(pos.g)].find(e => fnv(txtOf(e)) === pos.h) || null;   // разметка чуть другая — ищем по тексту
    /* не нашли — по доле прокрутки */
    if (el) { const r = el.getBoundingClientRect(); y = w.scrollY + r.top + (+pos.f || 0) * r.height - TOPPAD }
    if (y == null) y = (+pos.r || 0) * Math.max(0, d.documentElement.scrollHeight - w.innerHeight);
    w.scrollTo({ top: Math.max(0, Math.round(y)), behavior: smooth ? "smooth" : "auto" });
  }
  const samePage = u => { const a = okPath(u), b = okPath(framePath()); return !!(a && b && a.pathname + a.search + a.hash === b.pathname + b.search + b.hash) };
  function goPos(u, pos, smooth) {                                    // открыть страницу (если другая) и прокрутить к месту
    if (samePage(u)) return posSet(pos, smooth);
    S.pendPos = { u, pos }; frameGo(u);
  }
  function pendApply() { const P = S.pendPos; if (!P || !samePage(P.u)) return; S.pendPos = null; posSet(P.pos); setTimeout(() => posSet(P.pos), 700); setTimeout(() => posSet(P.pos), 1600) }
  let scrT = 0, scrLast = 0;
  function onFScroll() {                                              // ученик сообщает своё место; преподаватель в режиме «вести» — ведёт
    clearTimeout(scrT); const wait = S.role === "t" && S.lead ? 250 : 700;
    scrT = setTimeout(() => { if (!S.live) return; const p = framePath(), pos = posGet();
      if (S.role === "s" && S.verified) send({ t: "pos", u: p, pos });
      if (S.role === "t" && S.lead) send({ t: "go", u: p, pos, lead: 1 }) }, Date.now() - scrLast > 1000 ? 120 : wait); scrLast = Date.now();
  }
  window.sdMeetPos = { get: () => posGet(), set: (p, sm) => posSet(p, sm) };   // для проверки
  const leadNow = () => { const p = framePath(); if (p && S.live) send({ t: "go", u: p, pos: posGet(), lead: 1 }) };
  /* 17.12 (просьба преподавателя): начало видеоурока — ученик сразу видит страницу и место преподавателя, без «📍 Показать ученику».
     Срабатывает на первое «pg» ученика по каждому соединению (ученик шлёт его, только убедившись, что на связи преподаватель) —
     и в начале урока, и после переподключения. Главная сайта у преподавателя — показывать нечего, ученика не трогаем.
     Та же страница — только место, тихо (lead); другая — открыть и сказать ученику «Преподаватель показал тебе место». */
  const isHome = p => { const x = okPath(p); return !x || x.pathname === BASE || x.pathname === BASE + "index.html" };
  function autoShow(d, su, n) {
    if (S.role !== "t" || !d || d._shown || S.ended) return; const p = framePath(), fd = fdoc();
    if (!p || p[0] !== "/" || !fd || fd.readyState === "loading") { if ((n || 0) < 10) setTimeout(() => autoShow(d, su, (n || 0) + 1), 800); return }   // своя страница ещё грузится
    if (isHome(p)) return; d._shown = 1;
    const same = (() => { const a = okPath(su || ""), b = okPath(p); return !!(a && b && a.pathname + a.search + a.hash === b.pathname + b.search + b.hash) })();
    sendTo(d, same ? { t: "go", u: p, pos: posGet(), lead: 1 } : { t: "go", u: p, pos: posGet() });
    mlog("ученику — моя страница" + (same ? " (уже там)" : "")); if (!same) toast(t("sent"));
  }
  /* 15.12: у ученика старая версия урока (выложили новую во время звонка) — открыть ему ту же страницу заново (play.js pvSeen); метка sdr — чтобы его старый meet.js
     счёл страницу другой и перезагрузил рамку; новая страница метку сразу убирает */
  window.sdMeetReloadPeer = () => { if (S.role !== "t" || !S.live) return; const x = okPath(framePath()); if (!x) return;
    x.searchParams.set("sdr", String(Date.now())); send({ t: "go", u: x.pathname + x.search + x.hash, pos: posGet(), lead: 1 }) };

  /* ---------- выделение текста во время звонка — мелком у обоих (04.12) ----------
     Выделил текст в рамке → вместо окна «Структура» (sx.js) это место закрашивается мелком (у преподавателя — оранжевым, у ученика — зелёным)
     и то же видит собеседник. Якорь — цитата с 32 знаками до и после (разметка у двоих может немного отличаться).
     Нажатие на закрашенное — «✕ Стерти» / «Стерти все на сторінці». Сообщения: {t:"hl", h:{id, u, q, pre, suf, by}}, {t:"hlx", id | all, u}. */
  const HL = new Map();
  const hlOn = () => !!(S.live && !S.ended && (S.role === "t" || S.verified));
  window.sdMeetHL = hlOn;                                              // site.js / sx.js в рамке: во время звонка окно «Структура» не показывать
  const pageKey = u => { const x = okPath(u || framePath()); return x ? x.pathname + x.search : "" };
  function textIndex(d) {
    const parts = [], tw = d.createTreeWalker(d.body, NodeFilter.SHOW_TEXT, { acceptNode: n => {
      const p = n.parentElement; if (!p || /^(SCRIPT|STYLE|NOSCRIPT|TEXTAREA|OPTION)$/.test(p.tagName) || p.closest(NOTMINE)) return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT } });
    let s = "", n; while ((n = tw.nextNode())) { parts.push([n, s.length]); s += n.nodeValue }
    return { s, parts };
  }
  function nodeOff(ix, node, off) {                                    // (узел, смещение) диапазона → место в общей строке
    if (node.nodeType !== 3) { const kids = node.childNodes; const ref = kids[off] || null;
      if (ref) { for (const [n, at] of ix.parts) if (ref === n || ref.contains(n)) return at } else { let last = null; for (const [n, at] of ix.parts) if (node.contains(n)) last = at + n.nodeValue.length; if (last != null) return last }
      for (const [n, at] of ix.parts) if (node.compareDocumentPosition(n) & 4) return at; return ix.s.length }
    for (const [n, at] of ix.parts) if (n === node) return at + off;
    return -1;
  }
  function quoteOf(d, range) {
    const ix = textIndex(d), a = nodeOff(ix, range.startContainer, range.startOffset), b = nodeOff(ix, range.endContainer, range.endOffset);
    if (a < 0 || b <= a) return null;
    return { q: ix.s.slice(a, b).slice(0, 1500), pre: ix.s.slice(Math.max(0, a - 32), a), suf: ix.s.slice(b, b + 32) };
  }
  function rangeOf(d, h) {
    const ix = textIndex(d); let best = -1, bs = -1, i = -1;
    while ((i = ix.s.indexOf(h.q, i + 1)) >= 0) { let sc = 0;
      for (let k = 1; k <= h.pre.length && ix.s[i - k] === h.pre[h.pre.length - k]; k++) sc++;
      for (let k = 0; k < h.suf.length && ix.s[i + h.q.length + k] === h.suf[k]; k++) sc++;
      if (sc > bs) { bs = sc; best = i } }
    if (best < 0) return null;
    const at = off => { for (let k = ix.parts.length - 1; k >= 0; k--) { const [n, st] = ix.parts[k]; if (st <= off) return [n, Math.min(off - st, n.nodeValue.length)] } return null };
    const A = at(best), B = at(best + h.q.length); if (!A || !B) return null;
    try { const r = d.createRange(); r.setStart(A[0], A[1]); r.setEnd(B[0], B[1]); return r } catch (e) { return null }
  }
  function frameHook() {                                               // каждая новая страница в рамке: стили, слой, обработчики
    const d = fdoc(), w = fwin(); if (!d || !d.body || d._mtHook) return; d._mtHook = 1;
    const st = d.createElement("style"); st.textContent = `.mt-hlL{position:absolute;left:0;top:0;width:0;height:0;z-index:4000;pointer-events:none}
      .mt-hlL svg{position:absolute;left:0;top:0;overflow:visible;mix-blend-mode:multiply}
      .mt-hlB{position:absolute;z-index:6000;display:flex;gap:6px;padding:6px;border-radius:12px;background:#fff;box-shadow:0 10px 26px -10px rgba(28,34,56,.55);font:600 13px/1.2 Onest,system-ui,sans-serif}
      .mt-hlB button{border:1.5px solid #E2E5EE;background:#fff;border-radius:999px;padding:5px 10px;font:inherit;color:#1C2238;cursor:pointer}
      .mt-hlB button:hover{border-color:#7357F6}`;
    d.head.appendChild(st);
    d.addEventListener("mouseup", e => setTimeout(() => hlMake(e), 10));
    d.addEventListener("touchend", e => setTimeout(() => hlMake(e), 350), { passive: true });
    d.addEventListener("click", hlClick, true);
    w.addEventListener("scroll", onFScroll, { passive: true });
    w.addEventListener("resize", () => hlDraw());
    let hh = 0; const iv = setInterval(() => { if (fdoc() !== d) return clearInterval(iv); const nh = d.documentElement.scrollHeight; if (nh !== hh) { hh = nh; hlDraw() } }, 1000);
    if (d.fonts && d.fonts.ready) d.fonts.ready.then(() => hlDraw());
    pendApply(); setTimeout(hlDraw, 300);
  }
  function hlMake(e) {
    if (!hlOn()) return; const d = fdoc(), w = fwin(); if (!d || !w) return;
    const sel = w.getSelection(); if (!sel || sel.isCollapsed || !sel.rangeCount) return;
    const r = sel.getRangeAt(0), el = r.commonAncestorContainer.nodeType === 1 ? r.commonAncestorContainer : r.commonAncestorContainer.parentElement;
    if (!el || el.closest("input,textarea,select,[contenteditable],.sitebar,.sguide,.sd-pop,.smn-layer,.mt-hlB") || (d.activeElement && /^(INPUT|TEXTAREA)$/.test(d.activeElement.tagName))) return;
    if (!sel.toString().trim()) return;
    const q = quoteOf(d, r); if (!q || !q.q.trim()) return;
    const h = Object.assign({ id: Date.now().toString(36) + newCode().slice(0, 4), u: pageKey(), by: S.role }, q);
    HL.set(h.id, h); sel.removeAllRanges(); hlDraw(); send({ t: "hl", h });
  }
  function hlRecv(h) {
    if (!h || typeof h !== "object" || !/^[\w-]{4,30}$/.test(h.id || "") || typeof h.q !== "string") return;
    HL.set(h.id, { id: h.id, u: String(h.u || "").slice(0, 300), q: h.q.slice(0, 1500), pre: String(h.pre || "").slice(0, 40), suf: String(h.suf || "").slice(0, 40), by: h.by === "t" ? "t" : "s" });
    hlDraw();
  }
  function hlDel(id, all, tell) {
    const u = pageKey(); if (all) { [...HL.values()].forEach(h => { if (h.u === u) HL.delete(h.id) }) } else HL.delete(id);
    hlDraw(); if (tell) send({ t: "hlx", id: all ? "" : id, all: all ? 1 : 0, u });
  }
  const rnd = seed => () => { seed = (seed * 1103515245 + 12345) >>> 0; return (seed >>> 8) / 16777216 };
  function crayonPath(x, y, w, h, R) {                                // неровный прямоугольник «мелком»
    const pts = [], step = 10, jit = () => (R() - .5) * 2.4;
    for (let a = 0; a <= w; a += step) pts.push([x + Math.min(a, w), y + jit() - 1]);
    pts.push([x + w + 2 + jit(), y + h / 2]);
    for (let a = w; a >= 0; a -= step) pts.push([x + Math.max(a, 0), y + h + jit() + 1]);
    pts.push([x - 2 + jit(), y + h / 2]);
    return "M" + pts.map(p => p[0].toFixed(1) + " " + p[1].toFixed(1)).join("L") + "Z";
  }
  function hlDraw() {
    const d = fdoc(), w = fwin(); if (!d || !d.body) return;
    let L = d.querySelector(".mt-hlL"); if (!L) { L = d.createElement("div"); L.className = "mt-hlL"; d.body.appendChild(L) }
    const u = pageKey(), list = [...HL.values()].filter(h => h.u === u); L._rects = [];
    if (!list.length) { L.innerHTML = ""; return }
    const W = d.documentElement.scrollWidth, H = d.documentElement.scrollHeight, sx = w.scrollX, sy = w.scrollY;
    let paths = "";
    list.forEach(h => { const r = rangeOf(d, h); if (!r) return; const R = rnd(parseInt(fnv(h.id), 36) || 7), col = h.by === "t" ? "#FFAE1F" : "#4FD18A";
      const rs = [...r.getClientRects()].filter(x => x.width > 1 && x.height > 3);
      rs.forEach(x => { const X = x.left + sx, Y = x.top + sy; L._rects.push({ id: h.id, x: X, y: Y, w: x.width, h: x.height });
        paths += `<path d="${crayonPath(X, Y + 1, x.width, x.height - 2, R)}" fill="${col}" fill-opacity=".8" filter="url(#mt-crayon)"/>` }) });
    L.innerHTML = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" aria-hidden="true"><defs><filter id="mt-crayon" x="-5%" y="-20%" width="110%" height="140%">
      <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="3" result="d"/>
      <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.2 1.45" result="g"/><feComposite in="d" in2="g" operator="in"/></filter></defs>${paths}</svg>`;
  }
  function hlClick(e) {
    const d = fdoc(), w = fwin(); if (!d) return; const old = d.querySelector(".mt-hlB");
    if (old && old.contains(e.target)) { const b = e.target.closest("[data-h]"); if (b) { e.preventDefault(); e.stopPropagation(); hlDel(b.dataset.h === "*" ? "" : b.dataset.h, b.dataset.h === "*", true); old.remove() } return }
    if (old) old.remove();
    const sel = w.getSelection(); if (sel && !sel.isCollapsed) return;
    if (e.target.closest && e.target.closest("a,button,input,textarea,select,label,[onclick]")) return;
    const L = d.querySelector(".mt-hlL"); if (!L || !L._rects) return;
    const X = e.clientX + w.scrollX, Y = e.clientY + w.scrollY, hit = L._rects.find(r => X >= r.x - 2 && X <= r.x + r.w + 2 && Y >= r.y - 2 && Y <= r.y + r.h + 2); if (!hit) return;
    const b = d.createElement("div"); b.className = "mt-hlB"; b.style.left = (X - 20) + "px"; b.style.top = (Y + 14) + "px";
    b.innerHTML = `<button type="button" data-h="${hit.id}">${esc(t("hlDel"))}</button><button type="button" data-h="*">${esc(t("hlAll"))}</button>`;
    d.body.appendChild(b); setTimeout(() => { if (b.isConnected) b.remove() }, 5000);
  }
  setInterval(pgTick, 1000);
  frame.src = (okPath(SS("sd_meet_page") || "") || { href: BASE + "index.html" }).href;

  /* ---------- маршрут ---------- */
  let routeN = 0;
  async function route() {
    const c = location.hash.replace(/^#\/?/, "").toLowerCase().trim(), n = ++routeN;
    if (S.live || S.peer) return;                                   // уже в звонке — смена адреса не мешает
    if (!c) return home();
    if (!/^[a-z0-9]{6,12}$/.test(c)) return home(t("badCode"));
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || !window.RTCPeerConnection || !window.Peer) return card(`<h1><i>✕</i>${esc(t("title"))}</h1><p class="mt-lead">${esc(t("oldBr"))}</p>`);
    card(`<h1><i>▶</i>${esc(t("title"))}</h1><p class="mt-lead">${esc(t("checking"))}</p>`);
    S.code = c; S.role = "s"; const slow = slowBtn(n);
    try {
      const a = acc();
      if (a) { const r = await api({ type: "meet", act: "host", tok: a.tok, code: c }); if (n !== routeN) return;
        if (r && r.ok) { ROOMS = r.rooms || []; if (r.host) { if (!(await deviceMine())) return n === routeN && notMineCard(); if (n !== routeN) return; S.role = "t"; S.srv = r.srv || ""; return prejoin() } } }
      const g = await getJ("?room=" + encodeURIComponent(c)); if (n !== routeN) return;
      if (g && !g.room && g.at) return soon(g, n);                  // Code.gs v20: урок по расписанию, комната ещё не открылась
      if (!g || !g.room) return card(`<h1><i>!</i>${esc(t("invalid"))}</h1><p class="mt-lead">${esc(t("invalidHow"))}</p>`);
      S.srv = g.srv || "";                                          // Code.gs v17: адрес своего сервера связи Sprich Signal (нет — только общий)
      S.hostKey = g.key && g.key.x ? await crypto.subtle.importKey("jwk", Object.assign({ ext: true }, g.key), { name: "ECDSA", namedCurve: "P-256" }, false, ["verify"]) : null;
      prejoin();
    } catch (e) { if (n !== routeN) return; netErr(route) } finally { clearTimeout(slow) }
  }
  addEventListener("hashchange", route);
  function netErr(again) { card(`<h1><i>!</i>${esc(t("netErr"))}</h1><button class="mt-big" data-a="r">${esc(t("retry"))}</button>`).onclick = e => { if (e.target.closest("[data-a]")) again() } }

  function card(html, cls) { ui.innerHTML = `<div class="mt-back${cls ? " " + cls : ""}"><div class="mt-card" role="dialog" aria-modal="true">${html}</div></div>`; const c = $(".mt-card", ui); ringCard(c); return c }
  /* ⭕ 13.12: окна Видеоурока (вход, кабинет, конец урока, ошибка) — в круге, как весь сайт: внутри — кнопки и поля, заголовок — надписью на ободке,
     пояснения — под ℹ️ на ободке, ✕ — на ободке; рисунок ободка — ring.js (SDR.art) */
  function ringCard(c) {
    if (!c || !window.SDR) return; const back = c.parentElement; let busy = false;
    const fit = () => { if (busy || !back.isConnected) return; busy = true; try {
      const W = innerWidth, H = innerHeight; if (W < 760 || H < 520) { back.classList.remove("ring"); c.style.cssText = ""; busy = false; return }
      back.classList.add("ring"); const band = SDR.bandFor(H), R = Math.round(Math.min(H / 2 - band - 6, W / 2 - band - 110, 360)), cx = W / 2, cy = H / 2, O2 = R + band + 160;
      let art = back.querySelector(".mt-rart"); if (!art) { art = document.createElement("div"); art.className = "mt-rart"; art.innerHTML = "<div></div><div></div><svg class=\"mt-rlab\"></svg><div class=\"mt-rrim\"></div><div class=\"mt-rpop\" hidden></div>"; back.insertBefore(art, c) }
      const key = [W, H].join("|"); if (art._k !== key) { art._k = key; const [b0, b1] = SDR.art(R, R, O2, O2, band); art.children[0].innerHTML = b0; art.children[1].innerHTML = b1 }
      Object.assign(art.children[0].style, { left: cx - O2 - 20 + "px", top: cy - O2 - 20 + "px" }); Object.assign(art.children[1].style, { left: cx - O2 - 20 + "px", top: cy - O2 - 20 + "px" });
      /* заголовок — надписью; пояснения — под ℹ️; ✕ — на ободок */
      const h1 = c.querySelector(":scope>h1"), ttl = h1 ? (h1.textContent || "").replace(/^\s*\S\s*/u, m => /\p{L}/u.test(m) ? m : "").trim() : ""; if (h1) h1.classList.add("mt-rmv");
      const notes = [...c.querySelectorAll(":scope>p,:scope>small")].filter(x => (x.textContent || "").trim() && !x.querySelector("input,button,a,select,textarea,label") && !/err|warn|mt-st/.test(x.className)); notes.forEach(x => x.classList.add("mt-rmv"));
      const ax = R + band / 2 + 5, P = d => [(cx + Math.sin(d / 57.3) * ax).toFixed(1), (cy - Math.cos(d / 57.3) * ax).toFixed(1)], [x0, y0] = P(-38), [x1, y1] = P(38), lab = art.querySelector(".mt-rlab");
      lab.innerHTML = `<path id="mt-rlp" d="M${x0} ${y0}A${ax} ${ax} 0 0 1 ${x1} ${y1}" fill="none"/><text class="mt-rtx"><textPath href="#mt-rlp" startOffset="50%" text-anchor="middle">${esc(ttl.length > 40 ? ttl.slice(0, 39) + "…" : ttl)}</textPath></text>`;
      const rim = art.querySelector(".mt-rrim"), on = (d, k) => { const a = d / 57.3, r = R + band * (k == null ? .5 : k); return [cx + Math.sin(a) * r, cy - Math.cos(a) * r] }, xb = c.querySelector(":scope>.mt-x,:scope>[data-a=close],:scope>.mt-close");
      let h = ""; if (notes.length) { const [x, y] = on(44); h += `<button type="button" class="mt-rb" data-r="info" style="left:${x.toFixed(0)}px;top:${y.toFixed(0)}px" title="ℹ️">ℹ️</button>` }
      if (xb) { xb.classList.add("mt-rmv"); const [x, y] = on(-44); h += `<button type="button" class="mt-rb" data-r="x" style="left:${x.toFixed(0)}px;top:${y.toFixed(0)}px" title="${esc(xb.title || "✕")}">✕</button>` }
      rim.innerHTML = h; rim.onclick = e => { const b = e.target.closest(".mt-rb"); if (!b) return; const pop = art.querySelector(".mt-rpop");
        if (b.dataset.r === "x") return xb.click();
        if (!pop.hidden) { pop.hidden = true; return } pop.innerHTML = notes.map(x => `<p>${x.innerHTML}</p>`).join(""); pop.hidden = false; const r = b.getBoundingClientRect(); pop.style.left = Math.min(W - 330, r.right + 12) + "px"; pop.style.top = Math.max(10, r.top - 10) + "px" };
      /* карточка вписана в круг: ширина — та, при которой масштаб наибольший, углы — внутри круга */
      const Rr = R - 16; let best = null; c.style.zoom = 1;
      for (const k of [1.6, 1.45, 1.3, 1.15]) { const w = Math.round(Rr * k); c.style.width = w + "px"; const hh = c.scrollHeight; const z = Math.min(1.12, Rr / Math.sqrt((w / 2) ** 2 + (hh / 2) ** 2)); if (!best || z > best.z + .01) best = { w, hh, z } }
      c.style.width = best.w + "px"; c.style.zoom = best.z.toFixed(4); c.style.left = ((cx - best.w * best.z / 2) / best.z).toFixed(1) + "px"; c.style.top = ((cy - best.hh * best.z / 2) / best.z).toFixed(1) + "px";
    } catch (e) { } busy = false };
    requestAnimationFrame(fit); new MutationObserver(() => { clearTimeout(fit._t); fit._t = setTimeout(fit, 60) }).observe(c, { childList: true, subtree: true, characterData: true });
    addEventListener("resize", () => { clearTimeout(fit._r); fit._r = setTimeout(fit, 120) });
  }
  function toast(s, ms) { let e = $(".mt-toast"); if (!e) { e = document.createElement("div"); e.className = "mt-toast"; document.body.appendChild(e) }
    e.textContent = s; e.classList.add("on"); clearTimeout(e._t); e._t = setTimeout(() => e.classList.remove("on"), ms || 2600) }
  async function copyLink(c, quiet) {                                // quiet — без тоста; true/false — скопировалось ли
    const u = roomUrl(c); let ok = true;
    try { await navigator.clipboard.writeText(u) } catch (e) { const a = document.createElement("textarea"); a.value = u; document.body.appendChild(a); a.select(); try { ok = document.execCommand("copy") } catch (x) { ok = false } a.remove() }
    if (!quiet) toast(t("copied")); return ok;
  }
  function shareLink(c) { if (navigator.share) navigator.share({ title: t("invite"), text: t("invite"), url: roomUrl(c) }).catch(() => { }); else copyLink(c) }

  /* ---------- кабинет преподавателя ---------- */
  const codeBox = () => `<h2>${esc(t("haveCode"))}</h2>
      <div class="mt-row"><input id="mt-code" maxlength="12" placeholder="${esc(t("code"))}" autocomplete="off" autocapitalize="off" spellcheck="false"><button class="mt-btn" data-a="enter">${esc(t("enter"))}</button></div>`;
  function enterCode() {
    const c2 = ($("#mt-code").value || "").toLowerCase().replace(/^.*#/, "").replace(/[^a-z0-9]/g, "");
    if (!/^[a-z0-9]{6,12}$/.test(c2)) return toast(t("badCode"));
    location.hash = c2;
  }
  function loginOpen() {                                             // вход — окном сайта в рамке (site.js), наша карточка на это время прячется
    ui.innerHTML = "";
    try { frame.contentWindow.siteAcc.open() } catch (e) { toast(t("loginHow")) }
  }
  /* ---------- расписание видеоуроков (04.12, Code.gs v20) ----------
     Урок = отдельная комната с временем: t — начало (мс), m — минут, who — ник ученика (если у него есть аккаунт). Ссылка у каждого урока своя;
     после «Завершить урок» комната удаляется, иначе сервер сам забывает её через 3 часа после конца. Ученики видят на этой странице только время уроков
     (GET ?sched=1 — без кодов, подписей и ников); ученик с аккаунтом — ещё и свои уроки со ссылкой (act: mine). */
  const LOC = () => lang() === "ru" ? "ru-RU" : "uk-UA";
  const dayKey = ms => { const d = new Date(ms); return d.getFullYear() + "-" + d.getMonth() + "-" + d.getDate() };
  function dayName(ms) {
    const s = new Date(ms).toLocaleDateString(LOC(), { weekday: "long", day: "numeric", month: "long" }), k = dayKey(ms), now = Date.now();
    const pre = k === dayKey(now) ? t("today") : k === dayKey(now + 86400e3) ? t("tomorrow") : ""; return (pre ? pre + ", " : "") + s;
  }
  const span = x => hhmm(x.t) + "–" + hhmm(x.t + (x.m || 60) * 60000);
  const whenStr = x => dayName(x.t) + ", " + span(x);
  function byDay(list, row) {                                         // список уроков по дням: заголовок дня + строки
    let h = "", last = ""; list.slice().sort((a, b) => a.t - b.t).forEach(x => { const k = dayKey(x.t); if (k !== last) { if (last) h += "</ul>"; last = k; h += `<h3 class="mt-day">${esc(dayName(x.t))}</h3><ul class="mt-rooms mt-sl">` } h += row(x) });
    return h ? h + "</ul>" : "";
  }
  const pad2 = n => String(n).padStart(2, "0");
  const dateVal = ms => { const d = new Date(ms); return d.getFullYear() + "-" + pad2(d.getMonth() + 1) + "-" + pad2(d.getDate()) };
  let STUDENTS = null;
  async function students(tok) { if (STUDENTS) return STUDENTS; try { const r = await api({ type: "meet", act: "students", tok }); if (r && r.ok) STUDENTS = r.students || [] } catch (e) { } return STUDENTS || [] }
  async function slotsPub() { try { const r = await getJ("?sched=1"); return r && Array.isArray(r.slots) ? r.slots : [] } catch (e) { return [] } }

  async function home(err, hiCode) {
    const a = acc(), n = ++routeN;
    const wire = el => { el.onclick = e => { const b = e.target.closest("[data-a]"); if (!b) return; const li = b.closest("li"), c = li && li.dataset.c;
        if (b.dataset.a === "go") { api({ type: "meet", act: "touch", tok: acc().tok, code: c }).catch(() => { }); location.hash = c }
        else if (b.dataset.a === "copy") copyLink(c);
        else if (b.dataset.a === "del") { if (confirm(t("delQ"))) { b.disabled = true; api({ type: "meet", act: "del", tok: acc().tok, code: c }).then(() => home()).catch(() => netErr(home)) } }
        else if (b.dataset.a === "new") { b.disabled = true; const two = !!($("#mt-two") && $("#mt-two").checked); (LS("sd_meet_once", $("#mt-once").checked ? "1" : "0"), api({ type: "meet", act: "new", tok: acc().tok, lb: $("#mt-lb").value, once: $("#mt-once").checked })).then(r => { if (r && r.ok) { ROOMS = r.rooms; twoSet(r.code, two); location.hash = r.code } else home(t("noNew")) }).catch(() => netErr(home)) }
        else if (b.dataset.a === "plan") plan(b);
        else if (b.dataset.a === "enter") enterCode();
        else if (b.dataset.a === "join") location.hash = b.dataset.c;
        else if (b.dataset.a === "login") loginOpen(); };
      const ci = $("#mt-code"); if (ci) ci.onkeydown = e => { if (e.key === "Enter") enterCode() };
      const li = $("#mt-lb"); if (li) li.onkeydown = e => { if (e.key === "Enter") el.querySelector('[data-a="new"]').click() };
      const w = $("#mt-pw"); if (w) w.onchange = () => { const lb = $("#mt-pl"); if (lb && !lb.value && w.value) lb.placeholder = w.value };
      return el };
    if (!a) { const sl = await slotsPub(); if (n !== routeN) return; return wire(visitor(sl, null, err)) }
    card(`<h1><i>▶</i>${esc(t("title"))}</h1><p class="mt-lead">${esc(t("checking"))}</p>`);
    // 16.12: на компьютере, где этот аккаунт уже входил преподавателем (sd_meet_host), три запроса — комнаты, «мой компьютер», ученики — идут одновременно
    const wasHost = LS("sd_meet_host") === a.nick;
    const pMine = wasHost ? deviceMine().catch(() => false) : null, pSt = wasHost ? students(a.tok) : null;
    let r; try { r = await api({ type: "meet", act: "list", tok: a.tok }) } catch (e) { if (n === routeN) netErr(home); return }
    if (n !== routeN) return;
    if (r && r.err === "session") return wire(card(`<h1><i>▶</i>${esc(t("title"))}</h1><p class="mt-lead">${esc(t("relogin"))}</p><button class="mt-big" data-a="login">${esc(t("loginT"))}</button>${codeBox()}`));
    if (!r || !r.ok) {                                                // ученик с аккаунтом: расписание + свои уроки
      if (wasHost) LS("sd_meet_host", null);
      const [sl, m] = await Promise.all([slotsPub(), api({ type: "meet", act: "mine", tok: a.tok }).catch(() => null)]); if (n !== routeN) return;
      return wire(visitor(sl, m && m.ok ? m.rooms || [] : [], err));
    }
    ROOMS = r.rooms || []; LS("sd_meet_host", a.nick);
    const [mine, st] = await Promise.all([pMine || deviceMine().catch(() => false), pSt || students(a.tok)]); if (n !== routeN) return;
    if (!mine) return notMineCard();
    const P = ROOMS.filter(x => x.t), R = ROOMS.filter(x => !x.t).sort((x, y) => (y.at || 0) - (x.at || 0));
    const lt = LS("sd_meet_lt") || "15:00", lm = LS("sd_meet_lm") || "60", dflt = Date.now() + 86400e3;
    const el = wire(card(`<h1><i>▶</i>${esc(t("title"))}</h1><p class="mt-lead">${esc(t("lead"))}</p>
      <h2>${esc(t("sched"))}</h2>
      <div class="mt-plan"><label>${esc(t("planDate"))}<input type="date" id="mt-pd" value="${dateVal(dflt)}" min="${dateVal(Date.now())}"></label>
        <label>${esc(t("planTime"))}<input type="time" id="mt-pt" value="${esc(lt)}" step="300"></label>
        <label>${esc(t("planDur"))}<select id="mt-pm">${[30, 45, 60, 90, 120].map(v => `<option value="${v}"${String(v) === lm ? " selected" : ""}>${v} ${esc(t("minS"))}</option>`).join("")}</select></label>
        <label class="w">${esc(t("planWho"))}<select id="mt-pw"><option value="">${esc(t("noAcc"))}</option>${st.map(x => `<option value="${esc(x.n)}">${esc(x.n)}</option>`).join("")}</select></label>
        <label class="w">${esc(t("planLb"))}<input id="mt-pl" maxlength="40" autocomplete="off"></label>
        <label class="w mt-chk"><input type="checkbox" id="mt-p2"> ${esc(t("two"))}</label></div>
      <button class="mt-big" data-a="plan">${esc(t("plan"))}</button><p class="mt-note">${esc(t("planHow"))}</p>
      ${P.length ? `<h2>${esc(t("planned"))}</h2>` + byDay(P, x => `<li data-c="${x.c}"${x.c === hiCode ? ' class="hi"' : ""}><b>${esc(span(x))} · ${esc(x.lb || x.who || t("noLabel"))}<small>${[x.who ? (x.lb && x.lb !== x.who ? "👤 " + esc(x.who) : "👤") : esc(t("noAccS")), x.t - OPEN_BEFORE > Date.now() ? "🔒 " + esc(t("opensAt").replace("{o}", hhmm(x.t - OPEN_BEFORE))) : "", twoGet(x.c) ? esc(t("twoS")) : ""].filter(Boolean).join(" · ")}</small></b>
        <button class="mt-btn pri" data-a="go">${esc(t("start"))}</button><button class="mt-btn" data-a="copy">${esc(t("copy"))}</button>
        <button class="mt-btn del" data-a="del" title="${esc(t("del"))}" aria-label="${esc(t("del"))}">✕</button></li>`) : ""}
      ${err ? `<p class="mt-note mt-err">${esc(err)}</p>` : ""}
      ${R.length ? `<h2>${esc(t("roomsFree"))}</h2><ul class="mt-rooms">${R.map(x => `<li data-c="${x.c}"><b>${esc(x.lb || t("noLabel"))}<small>${x.exp ? "⏱ " + esc(t("onceTill").replace("{t}", hhmm(x.exp))) : x.c}${twoGet(x.c) ? " · " + esc(t("twoS")) : ""}</small></b>
        <button class="mt-btn pri" data-a="go">${esc(t("start"))}</button><button class="mt-btn" data-a="copy">${esc(t("copy"))}</button>
        <button class="mt-btn del" data-a="del" title="${esc(t("del"))}" aria-label="${esc(t("del"))}">✕</button></li>`).join("")}</ul>` : ""}
      <h2>${esc(t("newRoom").replace(/^＋\s*/, ""))}</h2>
      <div class="mt-row"><input id="mt-lb" maxlength="40" placeholder="${esc(t("forWho"))}" autocomplete="off"><button class="mt-btn pri" data-a="new">${esc(t("newRoom"))}</button></div>
      <p class="mt-note"><label><input type="checkbox" id="mt-once"${LS("sd_meet_once") === "0" ? "" : " checked"}> ${esc(t("once"))}</label></p>
      <p class="mt-note"><label><input type="checkbox" id="mt-two"> ${esc(t("two"))}</label></p>`));
    const hi = hiCode && el.querySelector(`li[data-c="${hiCode}"]`); if (hi) hi.scrollIntoView({ block: "center" });
  }
  async function plan(b) {
    const d = $("#mt-pd").value, tm = $("#mt-pt").value, m = +$("#mt-pm").value || 60, who = $("#mt-pw").value, lb = $("#mt-pl").value.trim(), two = !!($("#mt-p2") && $("#mt-p2").checked);
    const [Y, M, D] = d.split("-").map(Number), [h, mi] = tm.split(":").map(Number);
    const when = new Date(Y, (M || 1) - 1, D || 1, h || 0, mi || 0).getTime();
    if (!d || !tm || !(when > Date.now() - 600000)) return toast(t("planPast"));
    LS("sd_meet_lt", tm); LS("sd_meet_lm", String(m)); b.disabled = true;
    let ver = null; try { ver = await getJ("?v=1") } catch (e) { }          // старый сервер (до v20) время не понимает и сделал бы вечную комнату
    if (!ver || !(ver.v >= 20)) { b.disabled = false; return toast(t(ver ? "planOld" : "planErr")) }
    let r; try { r = await api({ type: "meet", act: "new", tok: acc().tok, lb: lb || who, when, m, who }) } catch (e) { r = null }
    if (!r || !r.ok) { b.disabled = false; return toast(r && r.err === "when" ? t("planPast") : t("planErr")) }
    ROOMS = r.rooms || ROOMS; twoSet(r.code, two); const ok = await copyLink(r.code, true); toast(t(ok === false ? "planOk2" : "planOk")); home("", r.code);
  }
  function visitor(slots, mine, err) {                               // страница для ученика и гостя: время уроков; свои (со входом) — со ссылкой
    const my = new Set((mine || []).map(x => x.t + ":" + x.c));
    const M = (mine || []).filter(x => x.t);
    const rest = slots.filter(x => !M.some(y => y.t === x.t && (y.m || 60) === (x.m || 60)));
    return card(`<h1><i>▶</i>${esc(t("visT"))}</h1><p class="mt-lead">${esc(t("visLead"))}</p>
      ${mine ? `<h2>${esc(t("yourLessons"))}</h2>${M.length ? byDay(M, x => `<li class="mine"><b>${esc(span(x))} · ${esc(t("mineT"))}${x.t - OPEN_BEFORE > Date.now() ? `<small>🔒 ${esc(t("opensAt").replace("{o}", hhmm(x.t - OPEN_BEFORE)))}</small>` : ""}</b><button class="mt-btn pri" data-a="join" data-c="${x.c}">${esc(t("joinNow"))}</button></li>`) : `<p>${esc(t("noMine"))}</p>`}`
        : `<button class="mt-big" data-a="login">${esc(t("loginAny"))}</button>`}
      <h2>${esc(t("sched"))}</h2>${rest.length || M.length ? byDay(rest.concat(M.map(x => Object.assign({ me: 1 }, x))), x => `<li class="${x.me ? "mine" : "busy"}"><b>${esc(span(x))}</b><small>${esc(x.me ? t("mineT") : t("slotBusy"))}</small></li>`) : `<p>${esc(t("schedEmpty"))}</p>`}
      ${codeBox()}${err ? `<p class="mt-note mt-err">${esc(err)}</p>` : ""}`);
  }

  const OPEN_BEFORE = 30 * 60000;                                     // комната урока по расписанию открывается за 30 минут (Code.gs v20)
  function soon(g, n) {                                              // «урок ещё не начался»: ждём и сами открываем комнату
    const x = { t: g.at, m: g.m || 60 }, o = g.at - OPEN_BEFORE;
    card(`<h1><i>⏰</i>${esc(t("soonT"))}</h1><p class="mt-lead">${esc(t("soonLead").replace("{t}", whenStr(x).replace(/^./, c => c.toLowerCase())).replace("{o}", hhmm(o)))}</p><p class="mt-note">${esc(t("soonHow"))}</p>
      <div class="mt-row" style="justify-content:center;margin-top:10px"><button class="mt-btn" data-a="sched">← ${esc(t("visT"))}</button></div>`).onclick = e => {
      if (e.target.closest('[data-a="sched"]')) { history.replaceState(null, "", BASE + "meet.html"); home() } };
    const wait = Math.max(5000, Math.min(o - Date.now() + 3000, 10 * 60000));   // не дольше 10 минут — потом ещё раз спросить сервер
    setTimeout(() => { if (n === routeN && !S.live && !S.peer) route() }, wait);
  }

  /* ---------- перед входом ---------- */
  function prejoin(msg) {
    const T_ = S.role === "t";
    const el = card(T_ ? `<button class="mt-close" data-a="home" aria-label="${esc(t("close"))}">✕</button><h1><i>▶</i>${esc(roomLabel(S.code))}</h1>
        <p>${esc(roomOf(S.code) && roomOf(S.code).t ? t("schedFor").replace("{t}", whenStr(roomOf(S.code)).replace(/^./, c => c.toLowerCase())) : roomOf(S.code) && roomOf(S.code).exp ? t("onceTill").replace("{t}", hhmm(roomOf(S.code).exp)) : t("tLead"))}</p><div class="mt-link"><code>${esc(roomUrl(S.code))}</code></div>
        <div class="mt-row" style="margin-top:8px"><button class="mt-btn" data-a="copy">${esc(t("copy"))}</button>${navigator.share ? `<button class="mt-btn" data-a="share">${esc(t("share"))}</button>` : ""}</div>
        <p class="mt-note"><label><input type="checkbox" id="mt-two2"${twoGet(S.code) ? " checked" : ""}> ${esc(t("two"))}</label></p>
        <button class="mt-big" data-a="join">${esc(t("startLesson"))}</button>${msg || `<p class="mt-note">${esc(t("note"))}</p>`}`
      : `<h1><i>▶</i>${esc(t("sTitle"))}</h1><p class="mt-lead">${esc(t("sLead"))}</p>
        <button class="mt-big" data-a="join">${esc(t("join"))}</button>${msg || `<p class="mt-note">${esc(t("note"))}</p>`}`);
    const t2 = $("#mt-two2", el); if (t2) t2.onchange = () => twoSet(S.code, t2.checked);
    el.onclick = e => { const b = e.target.closest("[data-a]"); if (!b) return;
      if (b.dataset.a === "join") { b.disabled = true; join() }
      else if (b.dataset.a === "copy") copyLink(S.code);
      else if (b.dataset.a === "share") shareLink(S.code);
      else if (b.dataset.a === "home") { history.replaceState(null, "", BASE + "meet.html"); home() } };
  }

  /* ---------- камера и микрофон ---------- */
  /* Качество изображения (04.12): одно на двоих — выбор уходит собеседнику ({t:"q"}), и оба отправляют видео в этом качестве.
     eco — слабый мобильный интернет, std — как было (640×480, 24 к/с, 700 кбит/с), hd — хороший интернет и камера. */
  const QL = { eco: { w: 320, h: 240, fps: 15, br: 250000, b: "LD" }, std: { w: 640, h: 480, fps: 24, br: 700000, b: "SD" }, hd: { w: 1280, h: 720, fps: 30, br: 1800000, b: "HD" } };
  const qNow = () => QL[S.q] ? S.q : (S.q = QL[LS("sd_meet_q")] ? LS("sd_meet_q") : "std");
  const QN = q => t({ eco: "qEco", std: "qStd", hd: "qHd" }[q]);
  const VID = f => { const L = QL[qNow()], id = LS("sd_meet_camid");   // выбранная в ⚙ камера (sd_meet_camid) — по deviceId, иначе по стороне (передняя/задняя)
    return Object.assign(id && f === "user" ? { deviceId: { ideal: id } } : { facingMode: f }, { width: { ideal: L.w }, height: { ideal: L.h }, frameRate: { ideal: L.fps, max: Math.max(L.fps, 24) } }) };
  const AUD0 = { echoCancellation: true, noiseSuppression: true, autoGainControl: true };
  /* 🗣 режим произношения (05.12): шумоподавление и автоусиление «съедают» шипящие и фрикативные (s/z, sch, ch, f/v) и сглаживают ü/ö —
     для урока языка их выключаем (эхоподавление остаётся). Включает преподаватель в ⚙, у ученика включается по каналу данных ({t:"pron"}). */
  const AUDP = { echoCancellation: true, noiseSuppression: false, autoGainControl: false };
  const AUDx = () => S.pron ? AUDP : AUD0;
  const AUDc = () => { const id = LS("sd_meet_micid"); return id ? Object.assign({ deviceId: { ideal: id } }, AUDx()) : AUDx() };   // выбранный в ⚙ микрофон
  async function getMedia() {
    try { return await navigator.mediaDevices.getUserMedia({ audio: AUDc(), video: VID(S.facing) }) }
    catch (e) {
      if (e && (e.name === "NotAllowedError" || e.name === "SecurityError")) throw e;
      try { const s = await navigator.mediaDevices.getUserMedia({ audio: AUDc() }); S.cam = false; return s }          // нет камеры — хотя бы звук
      catch (e2) { try { const s = await navigator.mediaDevices.getUserMedia({ video: VID(S.facing) }); S.mic = false; return s } catch (e3) { throw e } }
    }
  }
  async function countCams() { try { S.cams = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === "videoinput").length } catch (e) { S.cams = 0 } }

  /* ---------- голос не рвётся (16.12) ----------
     sdpVoice — правка описания звонка (PeerJS sdpTransform, у обоих: и в call, и в answer): у Opus включено восстановление потерянных
     кусочков (useinbandfec=1), DTX выключен, а дублирование звука RED (red/48000/2, Chrome, Edge, Safari) ставится первым — каждый
     пакет несёт копию предыдущего, и потеря одного пакета не слышна. Браузер без RED его просто не предложит — останется Opus с FEC.
     Подпись преподавателя (отпечаток DTLS) не трогаем: меняются только строки звука. */
  function sdpVoice(sdp) {
    try {
      if (typeof sdp !== "string") return sdp;
      const L = sdp.split("\r\n"), opus = new Set(), red = new Set(); let au = false;
      L.forEach(l => { if (/^m=/.test(l)) au = /^m=audio /.test(l); if (!au) return;
        let m = l.match(/^a=rtpmap:(\d+) opus\/48000/i); if (m) opus.add(m[1]); m = l.match(/^a=rtpmap:(\d+) red\/48000/i); if (m) red.add(m[1]) });
      if (!opus.size) return sdp;
      const noRed = LS("sd_meet_nored") === "1";                     // только для проверки: без RED
      let first = true; au = false;
      const out = L.map(l => {
        if (/^m=/.test(l)) { au = /^m=audio /.test(l);
          if (au && first && red.size && !noRed) { first = false; const p = l.split(" "), pt = p.slice(3); return p.slice(0, 3).concat(pt.filter(x => red.has(x)), pt.filter(x => !red.has(x))).join(" ") }
          if (au) first = false; return l }
        if (!au) return l;
        const m = l.match(/^a=fmtp:(\d+) (.*)$/); if (!m || !opus.has(m[1])) return l;
        let f = m[2].split(";").map(x => x.trim()).filter(x => x && !/^(useinbandfec|usedtx)=/i.test(x));
        f.push("useinbandfec=1", "usedtx=0"); return "a=fmtp:" + m[1] + " " + f.join(";") });
      return out.join("\r\n");
    } catch (e) { return sdp }
  }
  const VO = { sdpTransform: sdpVoice };
  /* 🎥 16.12 (жалоба преподавателя: у ученика окно «Викладач» пустое): ученик без камеры (нет, занята, запрещена) звонил только со звуком —
     в описании звонка не было строки видео, и преподаватель не мог прислать своё изображение. Теперь звонящий всегда просит видео собеседника. */
  const VOC = { sdpTransform: sdpVoice, constraints: { offerToReceiveAudio: true, offerToReceiveVideo: true } };

  /* ---------- серверы для соединения ---------- */
  const STUN = [{ urls: ["stun:stun.cloudflare.com:3478", "stun:stun.l.google.com:19302"] }];
  /* TURN (Code.gs v19): пароль на 2 часа, свой на каждый вход. Ученику выдаётся, только пока преподаватель в комнате (он шлёт act: live раз в 4 минуты),
     поэтому ученик, пришедший раньше, спрашивает ещё раз перед звонком (refreshIce). Преподаватель получает пароль в ответе на live. */
  const hasTurn = ice => Array.isArray(ice) && ice.some(x => [].concat(x.urls || []).some(u => /^turns?:/.test(u)));
  const iceKey = () => "sd_meet_ice_" + S.code;
  /* Пароль TURN живёт 2 часа: помним его 60 минут и обновляем заранее (refreshIce) — переподключение на втором часу урока получит свежий,
     а звонок через TURN не останется со старым паролем. S.iceExp — когда пора обновить. */
  function iceKeep(ice) { const exp = Date.now() + 60 * 60e3; SS(iceKey(), JSON.stringify({ ice, exp })); S.iceExp = exp; return ice }
  async function iceServers() {
    const c = jp(SS(iceKey()), null); if (c && c.exp > Date.now()) { S.iceExp = c.exp; return c.ice }
    if (S.role === "t" && acc()) {                                   // преподаватель: «я в комнате» + пароль
      try { const r = await api({ type: "meet", act: "live", tok: acc().tok, code: S.code });
        if (r && r.ok) return Array.isArray(r.ice) && r.ice.length ? iceKeep(STUN.concat(r.ice)) : STUN } catch (e) { }
    }
    try {
      const ac = new AbortController(), tm = setTimeout(() => ac.abort(), 5000);
      const r = await (await fetch(EP + "?turn=1&room=" + encodeURIComponent(S.code), { signal: ac.signal })).json(); clearTimeout(tm);
      if (r && Array.isArray(r.ice) && r.ice.length) return iceKeep(STUN.concat(r.ice));
    } catch (e) { }
    return STUN;
  }
  function liveBeat(off) {                                           // преподаватель: раз в 4 минуты «я ещё в комнате»; off — урок закончен
    const a = acc(); if (S.role !== "t" || !a || !S.code) return;
    api(off ? { type: "meet", act: "live", tok: a.tok, code: S.code, off: true } : { type: "meet", act: "live", tok: a.tok, code: S.code, ice: false }).catch(() => { });
  }
  setInterval(() => { if (S.role === "t" && S.peers && !S.ended) liveBeat() }, 4 * 60e3);
  setInterval(() => { if (S.peers && !S.ended) refreshIce() }, 15000);   // ученик без TURN — получить его заранее; у всех — свежий пароль раз в час
  async function refreshIce() {                                      // ученик без TURN: преподаватель мог появиться — спросить ещё раз (не чаще раза в 12 с); пароль устарел — новый
    const old = hasTurn(S.ice) && Date.now() > (S.iceExp || 0);
    if (!(old || (S.role === "s" && !hasTurn(S.ice))) || S.iceBusy || Date.now() - (S.iceAt || 0) < 12000) return;
    S.iceBusy = true; S.iceAt = Date.now();
    try { const ice = await iceServers(); if (hasTurn(ice)) { S.ice = ice; Object.values(S.peers || {}).forEach(p => { try { p.options.config.iceServers = ice } catch (e) { } }) } }
    finally { S.iceBusy = false }
  }
  /* Два сервера знакомства: «o» — свой (Sprich Signal на компьютере преподавателя, адрес даёт Code.gs v15 вместе с комнатой),
     «p» — общий 0.peerjs.com. Преподаватель ждёт на обоих сразу; ученик звонит через свой, не нашёл там преподавателя — через общий, и так по очереди.
     Своего нет (выключен, давно молчит) — всё как раньше, только общий. */
  function peerOpts(k) {
    const o = { config: { iceServers: S.ice || STUN }, debug: 1 };
    if (k !== "o") { const t = LS("sd_meet_pub"); if (t && /^[\w.-]+:\d+$/.test(t)) { const [h, p] = t.split(":"); Object.assign(o, { host: h, port: +p, path: "/", secure: false }) } return o }   // sd_meet_pub — только для проверки: подмена общего сервера
    const srv = LS("sd_meet_srv") || S.srv || "";                    // sd_meet_srv — только для проверки: «host:port» или адрес
    if (!srv) return null;
    let u; try { u = new URL(/^https?:\/\//.test(srv) ? srv : (location.protocol === "https:" && !/^(localhost|127\.)/.test(srv) ? "https://" : "http://") + srv) } catch (e) { return null }
    return Object.assign(o, { host: u.hostname, port: +u.port || (u.protocol === "https:" ? 443 : 80), path: "/", secure: u.protocol === "https:" });
  }

  /* ---------- вход в звонок ---------- */
  async function join() {
    S.ended = false; S.busyN = 0; S.failN = 0; S.relay = false; S.two = S.role === "t" && twoGet(S.code); S.B = null; S.rel = {}; S.mate = null;
    S.pron = S.role === "t" && LS("sd_meet_pron") === "1"; S.rPz = false;   // 🗣 режим произношения: у преподавателя — как в прошлый раз, ученику его включит преподаватель
    try { S.local = await getMedia() }
    catch (e) {
      const deny = e && (e.name === "NotAllowedError" || e.name === "SecurityError");
      return prejoin(deny ? `<p class="mt-note mt-err"><b>${esc(t("deny"))}</b></p><ol class="mt-steps">${t("denyHow").map(s => `<li>${esc(s)}</li>`).join("")}</ol>`
        : `<p class="mt-note mt-err">${esc(t("noCamMic"))}</p>`);
    }
    countCams();
    S.verified = false; S.chal = ""; sendOn(S.role !== "s");          // ученик ничего не передаёт, пока не убедится, что на связи преподаватель
    S.ice = await iceServers();
    ui.innerHTML = ""; dock(); setLocal();
    wakeOn();
    start();
  }
  const TID = () => PFX + S.code + "-t";
  function start() {
    if (S.ended) return;
    let me = LS("sd_meet_me"); if (!/^[a-z0-9]{6}$/.test(me || "")) { me = newCode().slice(0, 6); LS("sd_meet_me", me) }   // устройство ученика — постоянный номер
    S.id = S.role === "t" ? TID() : PFX + S.code + "-s-" + me;
    S.peers = {}; S.kinds = peerOpts("o") ? ["o", "p"] : ["p"]; S.via = S.kinds[0]; S.oFail = 0;
    S.kinds.forEach(mkPeer);
    status(S.role === "t" ? "waitT" : "connecting");
  }
  const openPeers = () => (S.kinds || []).map(k => S.peers && S.peers[k]).filter(p => p && p.open && !p.destroyed);
  function mkPeer(k) {
    if (S.ended || !S.peers || (S.peers[k] && !S.peers[k].destroyed)) return;
    const opts = peerOpts(k); if (!opts) return;
    const p = S.peers[k] = new window.Peer(S.id, opts);
    if (!S.peer || S.peer.destroyed) S.peer = p;
    const mine = () => S.peers && S.peers[k] === p && !S.ended;
    const drop = (ms) => { if (S.peers[k] === p) delete S.peers[k]; retire(p); if (S.peer === p) S.peer = openPeers()[0] || Object.values(S.peers)[0] || null;
      if (ms) setTimeout(() => { if (S.peers && !S.ended) mkPeer(k) }, ms) };
    mlog(`${k}: новое подключение (${k === "o" ? (opts.host || "") : "0.peerjs.com"})`);
    p.on("open", () => { if (!mine()) return; mlog(`${k}: открыт`); S.busyN = 0; if (k === "o") S.oFail = 0;
      if (S.role !== "s") { if (!S.live) status("waitT"); return }
      if (S.live) return;
      if (k === S.via) { clearTimeout(S.fbT); dial(); return }
      const v = S.peers[S.via]; if (v && v.open) return;              // уже звоним через свой
      clearTimeout(S.fbT);                                            // свой ещё не ответил — ждём его 4 с, потом через этот
      S.fbT = setTimeout(() => { const w = S.peers && S.peers[S.via]; if (!S.live && !S.ended && !(w && w.open) && mine()) { S.via = k; dial() } }, 4000) });
    p.on("call", c => { if (S.role === "t") return incoming("call", c);
      if (c.peer === TID() && c.metadata && c.metadata.rel && !S.ended) {   // 👥 видео второго ученика от преподавателя — только после проверки подписи
        if (S.verified) return mateCall(c); if (S.matePend) try { S.matePend.close() } catch (e) { } S.matePend = c; return }
      c.close() });
    p.on("connection", d => { if (S.role !== "t") return; incoming("conn", d) });
    p.on("disconnected", () => { if (mine() && !p.destroyed) { mlog(`${k}: отключён`); setTimeout(() => { try { if (mine() && p.disconnected && !p.destroyed) { mlog(`${k}: переподключаю`); p.reconnect() } } catch (e) { } }, 2000) } });
    p.on("error", e => {
      if (!mine()) return; const ty = e && e.type; mlog(`${k}: ошибка ${ty || "?"}${e && e.message ? " — " + String(e.message).slice(0, 60) : ""}`);
      if (ty === "peer-unavailable") {                               // через этот сервер преподавателя нет — в следующий раз через другой
        if (S.role !== "s") return;
        if (!S.live) status("waitS");
        const other = S.kinds.find(x => x !== k && S.peers[x] && S.peers[x].open);
        if (other) S.via = other;
        clearTimeout(S.dialT); S.dialT = setTimeout(dial, other ? 1500 : 3000); return }
      if (ty === "unavailable-id") {                                 // прежняя вкладка преподавателя ещё «держит» комнату — подождём
        if (++S.busyN > 6) { stopPeer(); return card(`<h1><i>!</i>${esc(roomLabel(S.code))}</h1><p class="mt-lead">${esc(t("busy"))}</p><button class="mt-big" data-a="r">${esc(t("retry"))}</button>`).onclick = e2 => { if (e2.target.closest("[data-a]")) { ui.innerHTML = ""; dock(); setLocal(); S.busyN = 0; start() } } }
        drop(2500); return }
      if (/network|server-error|socket-error|socket-closed/.test(ty || "")) {
        if (k === "o" && ++S.oFail > 3) { drop(0); S.kinds = S.kinds.filter(x => x !== "o"); S.via = "p"; mkPeer("p"); srvRefresh(); if (S.role === "s" && !S.live) dial(); return }   // свой сервер молчит — дальше только общий (и спросить его новый адрес)
        if (!(ty !== "server-error" && p._lastServerId && !p.destroyed)) drop(k === "o" ? 6000 : 4000);   // 16.12: соединение уже было — PeerJS сам отключился;
                                                                     // переподключимся тем же номером и токеном («disconnected» выше): с новым токеном общий сервер говорит «номер занят», пока помнит старое
        if (S.via === k) { const o2 = openPeers()[0]; if (o2) S.via = S.kinds.find(x => S.peers[x] === o2) }
        if (!openPeers().length && !S.live) status("noSrv");
        if (S.role === "s" && !S.live && openPeers().length) { clearTimeout(S.dialT); S.dialT = setTimeout(dial, 500) }
        return }
    });
  }
  /* В урок входит одно устройство ученика — то, что пришло первым (номер — sessionStorage sd_meet_lock_<код>). Другое устройство —
     только если преподаватель нажмёт «Пустити»; «Ні» — устройству приходит deny, и оно больше не звонит. */
  const takeCall = c => { if (S.call && S.call !== c) { const o = S.call; S.call = null; try { o.close() } catch (e) { } } S.call = c; c.answer(S.local, VO); wireCall(c); warn(""); if (!S.live) status("connecting") };
  const takeConn = d => { if (S.conn && S.conn !== d) { const o = S.conn; S.conn = null; try { o.close() } catch (e) { } } S.conn = d; wireConn(d) };
  const denyX = x => { try { if (x.type === "data" || x.send) { const go = () => { try { x.send({ t: "deny" }) } catch (e) { } setTimeout(() => { try { x.close() } catch (e) { } }, 400) }; x.open ? go() : x.on("open", go) } else x.close() } catch (e) { } };
  S.deny = new Set();
  function incoming(kind, x) {
    const LK = "sd_meet_lock_" + S.code; let lock = SS(LK);
    if (!lock) { lock = x.peer; SS(LK, lock) }
    if (x.peer === lock) return kind === "call" ? takeCall(x) : takeConn(x);
    if (S.deny.has(x.peer)) return denyX(x);
    if (S.two) {                                                      // 👥 комната на двоих: второе устройство — второй ученик (sd_meet_lock2_<код>)
      const LK2 = "sd_meet_lock2_" + S.code; let l2 = SS(LK2); if (!l2) { l2 = x.peer; SS(LK2, l2) }
      if (x.peer === l2) return kind === "call" ? takeCall2(x) : takeConn2(x) }
    if (!S.pend || S.pend.peer !== x.peer) { if (S.pend) { S.pend.call && denyX(S.pend.call); S.pend.conn && denyX(S.pend.conn) } S.pend = { peer: x.peer } }
    S.pend[kind] = x; knock();
  }
  function knock() {
    const d = $(".mt-dock"); if (!d || d.querySelector(".mt-knock")) return;
    const k = document.createElement("div"); k.className = "mt-wait mt-knock";
    k.innerHTML = `<span>${esc(t("knock"))}</span><div class="mt-row"><button class="mt-btn pri" data-k="1">${esc(t("letIn"))}</button><button class="mt-btn" data-k="0">${esc(t("noIn"))}</button></div>`;
    d.appendChild(k); place();
    k.onclick = e => { const b = e.target.closest("[data-k]"); if (!b) return; const P = S.pend; S.pend = null; k.remove(); if (!P) return;
      if (b.dataset.k === "1") {
        if (S.two && S.live && !(S.B && S.B.live)) { SS("sd_meet_lock2_" + S.code, P.peer); if (P.conn) takeConn2(P.conn); if (P.call) takeCall2(P.call) }   // 👥 место второго ученика свободно
        else { SS("sd_meet_lock_" + S.code, P.peer); if (P.conn) takeConn(P.conn); if (P.call) takeCall(P.call) } }
      else { S.deny.add(P.peer); P.call && denyX(P.call); P.conn && denyX(P.conn) } };
  }
  /* Запасной путь (16.12): прямое соединение дважды подряд не поднялось (или рвалось в первые 20 с) — следующие звонки ученика
     только через TURN (iceTransportPolicy "relay"; у Cloudflare есть и TCP/TLS на порту 443 — проходит там, где UDP режут). Через TURN тоже
     дважды не вышло — снова все пути. Так до конца урока; преподавателю ничего менять не нужно. */
  function relayPick() {
    if ((S.failN || 0) >= 2 && hasTurn(S.ice)) { S.relay = !S.relay; S.failN = 0 }
    if (!hasTurn(S.ice)) S.relay = false;
    const pol = S.relay ? "relay" : "all";
    Object.values(S.peers || {}).forEach(p => { try { p.options.config.iceTransportPolicy = pol } catch (e) { } });
  }
  /* Новое соединение с сервером знакомства (тот же номер — сервер узнаёт по токену; звонки PeerJS это не трогает). Старое после смены сети
     «висит»: браузер узнаёт о его смерти не скоро, и звонок через него уходит в пустоту. Не чаще раза в 5 с. */
  function sigRefresh(force) {
    if (!S.peers || S.ended || (!force && Date.now() - (S.sigAt || 0) < 5000)) return; S.sigAt = Date.now(); mlog("знакомство: новое соединение (" + (force ? "сменилась сеть" : "тишина/обрыв") + ")");
    Object.values(S.peers).forEach(p => { try { if (p.destroyed) return; if (!p.disconnected) p.disconnect(); p.reconnect() } catch (e) { } });
  }
  /* Сторож соединения со знакомством (16.12; всем, раз в 0,4 с):
     • сервер принял новое соединение, но «OPEN» не прислал — так и PeerJS, и Sprich Signal делают, когда ещё помнят наш номер по старому
       соединению (после смены сети они не знают, что оно умерло): сам номер и токен прежние, сервер уже шлёт нам сообщения — считаем открытым через 0,8 с
       (как делает сам PeerJS на «OPEN»). Без этого после смены сети ученик ждал бы «открытия» вечно.
     • соединение не устанавливается (после обрыва TCP повторяет попытку через 1, 3, 7 с…) — новая попытка через 2,5 с, потом 3,25 и дальше каждые 4 с. */
  setInterval(() => {
    if (!S.peers || S.ended) return; const now = Date.now();
    if (!openPeers().length) { if (!S.noPeerAt) S.noPeerAt = now; else if (now - S.noPeerAt > 10000) { S.noPeerAt = now; heal() } } else S.noPeerAt = 0;
    Object.entries(S.peers).forEach(([k, p]) => { try {
      if (p && p.open && !p.destroyed && !p.disconnected) { p._ws0 = p._ws1 = 0; p._wsN = 0; if (k === "o") probe(p, now); return }   // проверка — только свой сервер: общий 0.peerjs.com рвёт соединение на любое нестандартное сообщение
      if (!p || p.destroyed || p.disconnected) { if (p) { p._ws0 = p._ws1 = 0; p._prAt = p._prOk = 0 } return }
      p._prAt = p._prOk = 0;
      const w = p.socket && p.socket._socket, rs = w ? w.readyState : -1;
      if (rs === 1) { p._ws0 = 0; if (!p._ws1) p._ws1 = now; else if (now - p._ws1 > 800 && p.id) { p._ws1 = 0; mlog(`${k}: «OPEN» не пришёл — считаю открытым`); p._lastServerId = p.id; p._open = true; p.emit("open", p.id) } }
      else { p._ws1 = 0; if (!p._ws0) p._ws0 = now; else if (now - p._ws0 > Math.min(4000, 2500 + 750 * (p._wsN || 0))) { p._ws0 = 0; p._wsN = (p._wsN || 0) + 1; mlog(`${k}: не соединяется — новая попытка`); p.disconnect(); p.reconnect() } }
    } catch (e) { } });
  }, 400);
  /* Слышит ли нас сервер знакомства (16.12): после смены сети сервер мог запомнить не то соединение — мы шлём, а нам ничего не приходит
     (звонок ученика не доходит / ответ преподавателя теряется). Раз в 3 с (и сразу после открытия) шлём себе пустой LEAVE через сервер:
     PeerJS на LEAVE от самого себя ничего не делает, а мы видим, что он вернулся. Не вернулся за 1,5 с — соединение заново.
     ТОЛЬКО свой сервер (Sprich Signal): общий 0.peerjs.com на любое сообщение не по протоколу звонка (LEAVE себе или чужому, EXPIRE, CANDIDATE себе)
     сразу закрывает соединение — проверено на живом сервере 16.12; на нём «глухоту» лечат повторный звонок и обновление при тишине. */
  function probe(p, now) {
    if (!p._prL && p.socket) { p._prL = true; p.socket.on("message", m => { if (m && m.type === "LEAVE" && m.src && m.src === p.id) { p._prAt = 0; p._prOk = Date.now() } }) }
    if (p._prAt) { if (now - p._prAt > 1500) { p._prAt = p._prOk = 0; mlog("o: сервер не ответил на проверку — соединение заново"); p.disconnect(); p.reconnect() } return }
    if (now - (p._prOk || 0) > (p._prOk ? 3000 : 300)) { p._prAt = now; p.socket.send({ type: "LEAVE", dst: p.id }) }
  }
  /* Самовосстановление (16.12): 10 с нет ни одного сервера знакомства — то, что раньше лечилось только перезагрузкой страницы:
     спросить свежий адрес своего сервера (туннель мог смениться), вернуть общий в список, переподключить всех тем же номером и токеном,
     пропавших — создать заново. Повторяется каждые 10 с, пока не откроется хоть один. */
  function heal() {
    if (!S.peers || S.ended) return; mlog("нет связи со знакомством 10 с — восстанавливаю");
    srvRefresh(true);
    if (!S.kinds.includes("p")) S.kinds.push("p");
    S.kinds.forEach(k => { const p = S.peers[k];
      try { if (!p || p.destroyed) { delete S.peers[k]; mkPeer(k) } else if (!p.open) { if (!p.disconnected) p.disconnect(); p.reconnect() } } catch (e) { } });
  }
  /* Свежий адрес своего сервера (16.12): Sprich Signal меняет адрес туннеля при перезапуске (и сам, если проверка адреса не прошла),
     а страница узнавала его только при входе в комнату. Теперь — каждые 5 минут, если свой сервер не открыт, и когда он перестал отвечать.
     Преподаватель — act: host (только чтение), ученик — GET ?room=. Новый адрес — свой сервер снова первым. */
  async function srvRefresh(force) {
    if (!S.peers || S.ended || S.srvBusy || (!force && Date.now() - (S.srvAt || 0) < 20000)) return;
    S.srvBusy = true; S.srvAt = Date.now();
    try {
      let srv = null;
      if (S.role === "t") { const a = acc(); if (a) { const r = await api({ type: "meet", act: "host", tok: a.tok, code: S.code }); if (r && r.ok) srv = r.srv || "" } }
      else { const g = await getJ("?room=" + encodeURIComponent(S.code)); if (g && g.room) srv = g.srv || "" }
      if (srv === null || !S.peers || S.ended || LS("sd_meet_srv")) return;
      const o = S.peers.o;
      if (srv && (srv !== S.srv || !o || o.destroyed || !S.kinds.includes("o"))) {
        if (srv !== S.srv) mlog("свой сервер: новый адрес " + srv.replace(/^https?:\/\//, ""));
        S.srv = srv; if (o) { delete S.peers.o; retire(o) }
        S.kinds = ["o"].concat(S.kinds.filter(x => x !== "o")); S.oFail = 0; mkPeer("o");
      } else if (!srv && S.srv) mlog("свой сервер: выключен");
    } catch (e) { } finally { S.srvBusy = false }
  }
  setInterval(() => { if (S.peers && !S.ended && !(S.peers.o && S.peers.o.open)) srvRefresh() }, 5 * 60e3);
  /* Новая версия видеоурока (16.12): GitHub отдаёт meet.html с разрешением хранить его 10 минут, и, открыв комнату по ссылке, можно получить
     старую версию. Раз в 3 минуты сверяем номер meet.js на сайте со своим; новее — плашка «обновите страницу» (сама страница не перезагружается). */
  async function updCheck() {
    if (MVER === "?" || $(".mt-upd")) return;
    try { const h = await (await fetch(BASE + "meet.html?ts=" + Date.now(), { cache: "no-store" })).text(), m = /meet\.js\?v=(\d+)/.exec(h);
      if (!m || +m[1] <= +MVER) return; mlog(`есть новая версия v${m[1]}`);
      const b = document.createElement("div"); b.className = "mt-upd"; b.innerHTML = `<span>${esc(t("upd"))}</span><button class="mt-btn pri">${esc(t("updBtn"))}</button><button class="mt-btn" aria-label="✕">✕</button>`;
      b.onclick = e => { const x = e.target.closest("button"); if (!x) return; if (x.classList.contains("pri")) location.reload(); else b.remove() };
      document.body.appendChild(b) } catch (e) { }
  }
  setInterval(updCheck, 3 * 60e3); setTimeout(updCheck, 20000);
  /* 16.12: сервер знакомства пропал — его объект PeerJS убирали целиком (destroy), а с ним закрывались и все звонки, начатые через него,
     хотя видео и звук идут напрямую и сервер им не нужен: сбой знакомства рвал урок. Теперь объект, через который идёт звонок или канал урока,
     только отключается от сервера (disconnect) и ждёт в S.retired, пока звонок не закончится; остальные — destroy, как раньше. */
  const usesPeer = p => [S.call, S.conn, S.B && S.B.call, S.B && S.B.conn, S.mate, S.rel && S.rel.a, S.rel && S.rel.b].some(c => c && c.provider === p);
  function retire(p) {
    if (!p || p.destroyed) return;
    if (usesPeer(p)) { try { if (!p.disconnected) p.disconnect() } catch (e) { } (S.retired = S.retired || []).includes(p) || S.retired.push(p); mlog("знакомство убрано, звонок через него идёт дальше") }
    else try { p.destroy() } catch (e) { }
  }
  function retiredSweep() { if (!S.retired) return; S.retired = S.retired.filter(p => { if (p.destroyed) return false; if (usesPeer(p)) return true; try { p.destroy() } catch (e) { } return false }) }
  setInterval(retiredSweep, 5000);
  function stopPeer() { const a = S.peers; S.peers = null; S.peer = null; clearTimeout(S.fbT); if (a) Object.values(a).forEach(p => { try { p.destroy() } catch (e) { } });
    (S.retired || []).forEach(p => { try { p.destroy() } catch (e) { } }); S.retired = [] }
  function dial() {
    clearTimeout(S.dialT);
    if (S.ended || S.role !== "s" || !S.peers) return;
    refreshIce();
    const P = (S.peers[S.via] && S.peers[S.via].open && !S.peers[S.via].destroyed) ? S.peers[S.via] : openPeers()[0];
    if (!P) { const re = Object.values(S.peers).some(p => p && !p.destroyed && !p.open && !p.disconnected);   // сервер как раз переподключается — проверим скоро
      S.dialT = setTimeout(dial, re ? 300 : 2000); return }
    S.via = S.kinds.find(x => S.peers[x] === P) || S.via;
    if (S.call && S.live) return;
    if (S.call && Date.now() - (S.dialAt || 0) < 4000 && S.call.provider && S.call.provider.open && !S.call.provider.disconnected) {   // дозвон уже идёт — не начинать заново
      S.dialT = setTimeout(dial, 4000 - (Date.now() - S.dialAt)); return }
    if (S.call) { const o = S.call; S.call = null; try { o.close() } catch (e) { } }
    if (S.conn) { const o = S.conn; S.conn = null; try { o.close() } catch (e) { } }
    relayPick(); S.dialAt = Date.now(); mlog(`звоню через ${S.via}${S.relay ? " (только TURN)" : ""}`);
    const c = S.call = P.call(TID(), S.local, VOC); if (!c) { S.dialT = setTimeout(dial, 3000); return }
    wireCall(c);
    S.conn = P.connect(TID(), { reliable: true }); if (S.conn) { S.conn._at = Date.now(); wireConn(S.conn) }
    S.dialT = setTimeout(() => { if (S.call === c && !(c.peerConnection && okState(c.peerConnection))) { if (navigator.onLine !== false) S.failN = (S.failN || 0) + 1;   // не соединилось за 15 с — заново
      if (S.live) { S.failCnt = true; lost(undefined, "nolink15"); S.failCnt = false } else dial() } }, 15000);                    // (S.live ставит уже приход описания видео, а путь мог так и не подняться)
  }

  /* ---------- звонок ---------- */
  function wireCall(c) {
    c.on("stream", rs => { if (S.call !== c) return; const v = $(".mt-rem video");
      if (S.role === "s" && !S.verified) { v.muted = true; v.style.visibility = "hidden" }               // до проверки — ни звука, ни картинки
      const sk = LS("sd_meet_spk"); if (sk && v.setSinkId && v.sinkId !== sk) v.setSinkId(sk).catch(() => { });
      v.classList.remove("mt-stale"); clearTimeout(S.staleT);
      if (v.srcObject !== rs) { v.srcObject = rs; play(v) } live(true); tagUpd(); if (stKey === "connecting") status(""); tryVerify(); relayUpd() });
    c.on("close", () => { if (S.call === c) lost(undefined, "close") });
    c.on("error", () => { if (S.call === c) lost(undefined, "error") });
    clearInterval(S.watchT); S.discAt = 0;
    S.watchT = setInterval(() => {                                   // PeerJS не всегда сообщает об обрыве — следим за соединением сами
      if (S.call !== c) return; const pc = c.peerConnection; if (!pc) return;
      const st = pc.connectionState || pc.iceConnectionState;
      if (st === "connected" || st === "completed") { S.discAt = 0; if (!S.live && c.remoteStream) live(true); if (stKey === "connecting" && S.live) status("");
        const w = $(".mt-warn"); if (w && !w.hidden && w.textContent === t("lost") && !c._rxOff) warn("") }
      else if (st === "failed" || st === "closed") lost(undefined, "ice_" + st);
      else if (st === "disconnected") { if (!S.discAt) S.discAt = Date.now(); else if (Date.now() - S.discAt > 7000) lost(undefined, "ice_disc7"); if (S.live) warn(t("lost")) }
      rxWatch(c); if (S.role === "s") dataWatch(c);
      if (S.role === "s" && !S.live && !pc.remoteDescription && S.dialAt && Date.now() - S.dialAt > Math.min(6000, 2000 + 1000 * (S.reoN || 0))) {   // ответа нет 2 с (обычно < 1 с):
        S.reoN = (S.reoN || 0) + 1; S.dialAt = 0; S.call = null; try { c.close() } catch (e) { }          // предложение ушло в «висящее» соединение — ещё раз (ждём 2, 3, 4… 6 с)
        if (S.conn) { const d = S.conn; S.conn = null; try { d.close() } catch (e) { } } dial() }
    }, 500);
    setTimeout(() => capBitrate(c), 3000);
  }
  /* Сторож пакетов (16.12, у ученика): звук идёт без пауз (DTX выключен) — около 50 пакетов в секунду даже при выключенном микрофоне
     (выключенный трек шлёт тишину). Смотрим дважды в секунду: пакеты от преподавателя были, а 2 с не приходит ни одного — путь умер (сеть пропала тихо, iPhone не сообщает
     о смене сети): перезвон сразу, не дожидаясь, пока браузер объявит «disconnected» и пройдут ещё 7 с. */
  async function rxCount(c) {
    try { const r = await c.peerConnection.getStats(); let n = 0; r.forEach(x => { if (x.type === "inbound-rtp") n += x.packetsReceived || 0 }); return n } catch (e) { return -1 }
  }
  /* Канал урока (страница, мелок, часы, пометки) — отдельное соединение. Умер, а видео живо — через 3 с открываем новый (не чаще раза в 6 с).
     Новый канал «непроверенный» (_unv): пока преподаватель не подпишет вызов заново, по нему ничего не принимаем и не шлём, кроме проверки. */
  function dataWatch(c) {
    if (!S.live || !S.verified || S.ended || S.call !== c || !okState(c.peerConnection)) return;
    const d = S.conn, now = Date.now();
    if (d && (d.open || now - (d._at || 0) < 8000)) { if (d.open) S.dataOkAt = now; return }
    if (now - (S.dataOkAt || now) < 3000 || now - (S.dataAt || 0) < 6000) return;
    const P = c.provider; if (!P || !P.open || P.destroyed) return sigRefresh();
    S.dataAt = now; if (d) { S.conn = null; try { d.close() } catch (e) { } }
    const n = S.conn = P.connect(TID(), { reliable: true }); if (!n) return; n._at = now; n._unv = true; wireConn(n);
  }
  function reVerify(d) {
    if (!S.hostKey) { d._unv = false; return }
    const a = new Uint8Array(16); crypto.getRandomValues(a); S.chal = [...a].map(x => x.toString(16).padStart(2, "0")).join("");
    sendTo(d, { t: "chal", n: S.chal });
    setTimeout(() => { if (S.conn === d && d._unv) { S.conn = null; try { d.close() } catch (e) { } } }, 10000);   // молчит — закроем, dataWatch откроет ещё раз
  }
  async function rxWatch(c) {
    if (c._rxBusy) return; c._rxBusy = true; const n = await rxCount(c); c._rxBusy = false;
    if (n < 0 || (S.call !== c && !(S.B && S.B.call === c))) return; const now = Date.now();
    if (n > (c._rx || 0)) { if (c._rxG) { c._rxG = 0; if (S.call === c) send({ t: "rxg", ms: now - c._rxAt }) }   // 19.12: пауза прошла сама — в журнал (ev rx_gap)
      c._rx = n; c._rxAt = now; if (c._rxOff) { c._rxOff = false; if (S.call === c) warn("") } return }
    if (c._rx > 0 && now - c._rxAt > (+LS("sd_meet_rxms") || (S.role === "s" ? 2000 : 1200))) {   // sd_meet_rxms — только для проверки; преподаватель — раньше:
                                                                     // новое соединение со знакомством звонок не трогает, а пришедшее в эти доли секунды сервер придержит
      /* 19.12 (контроль связи 18.12: 13 из 13 перезвонов ученика — «2 с без пакетов» при живом ICE, у преподавателя приём шёл; каждый — 2–10 с тишины):
         ученик на 2 с только готовит новое соединение, перезванивает — если пакетов нет 4 с (sd_meet_rxms2 — для проверки) */
      if (S.role === "s") { if (now - c._rxAt > (+LS("sd_meet_rxms2") || 4000)) { c._rx = 0; c._rxG = 0; sigRefresh(); lost(true, "rx") } else if (!c._rxG) { c._rxG = 1; sigRefresh() } }
      else if (!c._rxOff) { c._rxOff = true; sigRefresh(); if (S.call === c) warn(t("lost")) } }   // преподаватель: ученик замолчал — готовим новое соединение, он перезвонит
  }

  /* Автоподстройка (05.12): у каждого исходящего звонка свой уровень c._ad.lv — по тому, как его принимает собеседник (remote-inbound-rtp:
     потери, задержка; оценка канала availableOutgoingBitrate). Потолок — выбранное качество; 0 — полностью, 1–3 — меньше бит/с, размер и кадры,
     4 — видео на паузе, звук идёт. Вниз — после 2 плохих замеров подряд (4 с), вверх — после 10 хороших (20 с; с 3 и 4 — после 5, 10 с). Так слабый интернет одного
     собеседника не портит звонок остальным, а звук не рвётся. Звук всегда с высоким приоритетом. Пересылка видео между учениками — не выше «Эконома». */
  const AD = [{ b: 1, s: 1, f: 1 }, { b: .6, s: 1, f: 1 }, { b: .35, s: 1.5, f: .8 }, { b: .18, s: 2, f: .6 }, { b: 0, s: 2, f: .6 }];
  const isRel = c => !!(c && c._src);
  const ceilOf = c => isRel(c) ? QL.eco : QL[qNow()];
  function scaleFor(tr, L, k) {                                      // во сколько раз уменьшить кадр: к высоте L.h / k, но не ниже 120 строк
    let h = 0; try { h = (tr.getSettings() || {}).height || 0 } catch (e) { }
    if (!h) return 1; return Math.max(1, +(h / Math.max(120, L.h / k)).toFixed(2));
  }
  /* Память ступени (16.12): переподключились — начинаем не с полного качества (оно только что не шло), а на ступень выше последней,
     и поднимаемся сами, если стало лучше. Помним 10 минут, по собеседнику (c.peer), в sessionStorage — и после перезагрузки страницы.
     Свой интернет явно слабый (navigator.connection: 2g/3g, «экономия трафика», < 1 Мбит/с) — сразу со ступени 2. */
  const adMem = () => jp(SS("sd_meet_ad_" + S.code), {});
  function adSave(c) { if (!c || !c.peer || !c._ad || isRel(c)) return; const m = adMem(); m[c.peer] = { lv: c._ad.lv, at: Date.now() }; SS("sd_meet_ad_" + S.code, JSON.stringify(m)) }
  function netGuess() { try { const n = navigator.connection; if (!n) return 0; if (n.saveData || /(^|-)(2g|3g)$/.test(n.effectiveType || "")) return 2; if (n.downlink && n.downlink < 1) return 1 } catch (e) { } return 0 }
  function adOf(c) {
    if (c._ad) return c._ad;
    const r = adMem()[c.peer], mem = r && Date.now() - r.at < 10 * 60e3 ? Math.max(0, Math.min(3, r.lv - 1)) : 0;
    return (c._ad = { lv: isRel(c) ? 0 : Math.max(mem, netGuess()), bad: 0, good: 0, t0: Date.now() });
  }
  function capBitrate(c) {
    try { const pc = c.peerConnection; if (!pc) return; const L = ceilOf(c), lv = AD[Math.min(adOf(c).lv, AD.length - 1)];
      pc.getSenders().forEach(s => { if (!s.track) return; const p = s.getParameters(); if (!p.encodings || !p.encodings.length) p.encodings = [{}]; const e = p.encodings[0];
        if (s.track.kind === "audio") { e.priority = "high"; e.networkPriority = "high"; if (S.pron) e.maxBitrate = 64000; else delete e.maxBitrate }
        else if (!lv.b) e.active = false;
        else { e.active = true; e.maxBitrate = Math.max(100000, Math.round(L.br * lv.b)); e.maxFramerate = Math.max(8, Math.round(L.fps * lv.f)); e.scaleResolutionDownBy = scaleFor(s.track, L, lv.s) }
        s.setParameters(p).catch(() => { }) }) } catch (e) { }
  }
  const outCalls = () => [S.call, S.B && S.B.call, S.rel && S.rel.a, S.rel && S.rel.b].filter(c => c && c.peerConnection && S.local);
  const okState = pc => /^(connected|completed)$/.test(pc.connectionState || pc.iceConnectionState || "");
  async function adaptOne(c) {
    const pc = c.peerConnection; if (!okState(pc)) return; let r; try { r = await pc.getStats() } catch (e) { return }
    const ad = adOf(c);
    let fl = -1, rtt = 0, aob = 0, selId = "", rl = 0, ps = 0, hasRI = false; const outP = {};
    r.forEach(x => { if (x.type === "remote-inbound-rtp") { hasRI = true; rl += Math.max(0, x.packetsLost || 0); if (x.localId) outP[x.localId] = 1; if (x.roundTripTime) rtt = Math.max(rtt, x.roundTripTime) }
      if (x.type === "transport" && x.selectedCandidatePairId) selId = x.selectedCandidatePairId });
    r.forEach(x => { if (x.type === "candidate-pair" && ((selId && x.id === selId) || (!selId && x.nominated && x.state === "succeeded"))) { aob = x.availableOutgoingBitrate || 0; if (!rtt && x.currentRoundTripTime) rtt = x.currentRoundTripTime }
      if (x.type === "outbound-rtp" && outP[x.id]) ps += x.packetsSent || 0 });
    /* 18.12: потери — по пакетам с прошлого замера (2 с), звук и видео вместе; максимум fractionLost по потокам давал ложные 50 % (контроль связи 17.12) */
    const pv = ad.pk; ad.pk = { rl, ps };
    if (hasRI && pv && ps - pv.ps >= 30) fl = Math.min(1, Math.max(0, rl - pv.rl) / (ps - pv.ps));
    ad.fl = fl; ad.rtt = rtt;
    if (fl < 0) return;
    const warm = Date.now() - ad.t0 < 15000;                          // первые 15 с канал только разгоняется — вниз только при явных потерях
    const want = Math.round(ceilOf(c).br * AD[Math.min(ad.lv, 3)].b);
    const bad = warm ? (fl > .12 || rtt > .8) : (fl > .05 || rtt > .45 || (ad.lv < 4 && aob > 0 && aob < want * .5)), good = !warm && fl < .02 && rtt < .3;
    if (warm && !bad) return;
    const was = ad.lv;
    if (bad) { ad.good = 0; ad.bad++; if ((ad.lv < 3 && ad.bad >= 2) || (ad.lv === 3 && ad.bad >= 5)) { ad.lv++; ad.bad = 0 } }
    else if (good) { ad.bad = 0; ad.good++; if (ad.lv > 0 && ad.good >= (ad.lv >= 3 ? 5 : 10)) { ad.lv--; ad.good = 0 } }   // с паузы и нижней ступени — через 10 с, выше — через 20 с
    else { ad.bad = 0; ad.good = 0 }
    if (ad.lv !== was) { capBitrate(c); adSave(c); qUpd(); if ((ad.lv === 4) !== (was === 4) && !isRel(c)) sendState() }
  }
  setInterval(() => { if (!S.ended) outCalls().forEach(adaptOne) }, 2000);
  const lvOf = c => (c && c._ad && c._ad.lv) || 0;
  const myLv = () => Math.max(lvOf(S.call), lvOf(S.B && S.B.call));
  /* ---------- 👥 второй ученик и пересылка видео между учениками (05.12) ---------- */
  const sendersOf = f => [S.call, S.B && S.B.call].filter(c => c && c.peerConnection).map(c => c.peerConnection.getSenders().find(f)).filter(Boolean);   // свои камера и микрофон — во всех звонках с учениками
  const capAll = () => outCalls().forEach(capBitrate);
  function twoShow(stream) {                                         // маленькое окно в углу: у преподавателя — ученик 2, у ученика — другой ученик
    const w = $(".mt-two"); if (!w) return; const v = w.querySelector("video");
    if (!stream) { w.hidden = true; v.srcObject = null; return }
    const sk = LS("sd_meet_spk"); if (sk && v.setSinkId && v.sinkId !== sk) v.setSinkId(sk).catch(() => { });
    if (v.srcObject !== stream) { v.srcObject = stream; play(v) } w.hidden = false; tag2Upd();
  }
  function tag2Upd() { const e = $(".mt-two .mt-tag2"); if (e) e.textContent = S.role === "t" ? t("student2") + (S.B && !S.B.rMic ? " 🔇" : "") : t("mate") }
  const slotB = () => S.B || (S.B = { call: null, conn: null, live: false, rMic: true, rCam: true, watchT: 0, discAt: 0 });
  function takeCall2(c) { const B = slotB(); if (B.call && B.call !== c) { const o = B.call; B.call = null; try { o.close() } catch (e) { } } B.call = c; c.answer(S.local, VO); wireCall2(c) }
  function takeConn2(d) {
    const B = slotB(); if (B.conn && B.conn !== d) { const o = B.conn; B.conn = null; try { o.close() } catch (e) { } } B.conn = d;
    d.on("open", () => { if (B.conn === d) sendTo(d, { t: "st", mic: S.mic, cam: S.cam }) });
    d.on("data", m => { if (B.conn === d) onMsg2(m) }); d.on("close", () => { if (B.conn === d) B.conn = null }); d.on("error", () => { });
  }
  function wireCall2(c) {
    const B = S.B;
    c.on("stream", rs => { if (B.call !== c) return; B.live = true; ckSent = 0; twoShow(rs); relayUpd() });
    c.on("close", () => { if (B.call === c) lost2() }); c.on("error", () => { if (B.call === c) lost2() });
    clearInterval(B.watchT); B.discAt = 0;
    B.watchT = setInterval(() => {
      if (B.call !== c) return clearInterval(B.watchT); const pc = c.peerConnection; if (!pc) return; const st = pc.connectionState || pc.iceConnectionState;
      if (st === "connected" || st === "completed") B.discAt = 0; else if (st === "failed" || st === "closed") lost2();
      else if (st === "disconnected") { if (!B.discAt) B.discAt = Date.now(); else if (Date.now() - B.discAt > 7000) lost2() }
      rxWatch(c) }, 1000);
    setTimeout(() => capBitrate(c), 3000);
  }
  function lost2(all) {
    const B = S.B; if (!B) return; clearInterval(B.watchT); if (!all && B.call) sigRefresh();
    const c = B.call; B.call = null; if (c) try { c.close() } catch (e) { }
    const d = B.conn; B.conn = null; if (d) try { d.close() } catch (e) { }
    B.live = false; B.rMic = true; B.rCam = true; if (S.role === "t") twoShow(null); if (!all) relayUpd();
  }
  function onMsg2(m) {                                               // сообщения второго ученика (у преподавателя)
    const B = S.B; if (!m || typeof m !== "object" || !B) return;
    if (m.t === "chal") return signChal(String(m.n || "").slice(0, 64), 0, B);
    if (m.t === "st") { B.rMic = m.mic !== false; B.rCam = m.cam !== false; tag2Upd() }
    else if (m.t === "clk") clkRecv(m)
    else if (m.t === "pg") autoShow(B.conn, String(m.u || ""))         // 17.12: второй ученик в начале урока — тоже на страницу преподавателя
    else if (m.t === "qreq") { sendTo(B.conn, { t: "q", q: qNow() }); if (S.pron) sendTo(B.conn, { t: "pron", on: true }) }
    else if (m.t === "hl" || m.t === "hlx" || m.t === "mn") {         // мелок и пометки — себе и первому ученику
      sendTo(S.conn, m);
      if (m.t === "hl") hlRecv(m.h);
      else if (m.t === "mn") mnTell("recv", m.m);
      else if (m.all) { const u = String(m.u || ""); [...HL.values()].forEach(h => { if (h.u === u) HL.delete(h.id) }); hlDraw() } else hlDel(String(m.id || ""), false, false) }
    else if (m.t === "bye") { if (!m.soft) toast(t("endedByS")); lost2() }
  }
  /* пересылка: «a» — первому ученику видео и звук второго, «b» — второму видео и звук первого (отдельный звонок от преподавателя, metadata {rel: 1}) */
  function relayStop(k) { (k ? [k] : ["a", "b"]).forEach(x => { const c = S.rel[x]; if (c) { S.rel[x] = null; try { c.close() } catch (e) { } } }) }
  function relay1(k, to, rs) {
    const cur = S.rel[k];
    if (cur && cur.peer === to.peer && cur._src === rs && (cur.open || Date.now() - cur._at < 10000)) return;   // уже идёт (или ещё соединяется)
    relayStop(k);
    const prov = to.provider; if (!prov || prov.destroyed || !prov.open) return;
    let c = null; try { c = prov.call(to.peer, rs, { metadata: { rel: 1 }, sdpTransform: sdpVoice }) } catch (e) { c = null }
    if (!c) return; c._src = rs; c._at = Date.now(); S.rel[k] = c;
    c.on("close", () => { if (S.rel[k] === c) S.rel[k] = null }); c.on("error", () => { if (S.rel[k] === c) S.rel[k] = null });
    setTimeout(() => capBitrate(c), 3000);
  }
  function relayUpd() {
    if (S.role !== "t" || S.ended) return;
    const a = S.live && S.call && S.call.remoteStream, b = S.B && S.B.live && S.B.call && S.B.call.remoteStream;
    if (!a || !b) return relayStop();
    relay1("a", S.call, b); relay1("b", S.B.call, a);
  }
  setInterval(() => { if (S.role !== "t" || !S.two || S.ended) return;
    ["a", "b"].forEach(k => { const c = S.rel[k], pc = c && c.peerConnection; if (pc && /failed|closed/.test(pc.connectionState || "")) relayStop(k) }); relayUpd() }, 3000);
  function mateCall(c) {                                             // ученик: видео другого ученика (от преподавателя)
    if (S.mate && S.mate !== c) { try { S.mate.close() } catch (e) { } } S.mate = c;
    const off = () => { if (S.mate === c) { S.mate = null; twoShow(null) } };
    c.on("stream", rs => { if (S.mate === c) twoShow(rs) }); c.on("close", off); c.on("error", off);
    c.answer(undefined, VO);                                         // сами ничего не шлём — только смотрим
  }
  function mateOff() { const p = S.matePend; S.matePend = null; if (p) try { p.close() } catch (e) { }
    const c = S.mate; S.mate = null; if (c) try { c.close() } catch (e) { } if (S.role === "s") twoShow(null) }
  function applyQ(q, tell) {                                         // сменить качество: камера + потолок отправки; tell — сообщить собеседнику
    if (!QL[q]) return; S.q = q; LS("sd_meet_q", q); const L = QL[q];
    const vt = S.local && S.local.getVideoTracks()[0];
    const cw = vt && vt.getSettings ? (vt.getSettings() || {}).width || 0 : 0;
    if (S.reBusy || (vt && cw && cw < L.w * 0.9 && vt.readyState === "live")) reCam();   // крупнее, чем сейчас: камеру открываем заново (на ходу многие камеры не увеличивают)
    else if (vt && vt.applyConstraints) vt.applyConstraints({ width: { ideal: L.w }, height: { ideal: L.h }, frameRate: { ideal: L.fps, max: Math.max(L.fps, 24) } }).catch(() => reCam());   // мельче — на ходу
    capAll();
    if (tell) send({ t: "q", q }); qUpd();
  }
  async function reCam() {                                           // по очереди: два переоткрытия камеры одновременно путают дорожки
    if (S.reBusy) { S.rePend = true; return }
    S.reBusy = true; try { await reCam1() } finally { S.reBusy = false; if (S.rePend) { S.rePend = false; reCam() } }
  }
  async function reCam1() {                                          // камера не дала нужный размер «на ходу» (часто для HD) — открыть её заново в этом качестве
    const old = S.local && S.local.getVideoTracks()[0]; if (!old) return;
    old.stop();                                                      // сначала отпустить: пока камера занята, браузер отдаёт её в старом размере
    let ns; try { ns = await navigator.mediaDevices.getUserMedia({ video: VID(S.facing) }) }
    catch (e) { try { ns = await navigator.mediaDevices.getUserMedia({ video: { facingMode: S.facing } }) } catch (e2) { return } }
    const nt = ns.getVideoTracks()[0]; if (!nt) return; nt.enabled = S.cam && canSend();
    S.local.removeTrack(old); S.local.addTrack(nt);
    try { for (const snd of sendersOf(x => x.track === old || x.track === null || (x.track && x.track.kind === "video"))) await snd.replaceTrack(nt).catch(() => { }) } catch (e) { }
    const v = $(".mt-me video"); if (v) { v.srcObject = null; v.srcObject = S.local; v.play().catch(() => { }) } setLocal();
    capAll();
  }
  function qUpd() {
    const d = $(".mt-dock"); if (!d) return; const b = d.querySelector('[data-a="q"]'); if (b) b.textContent = QL[qNow()].b + (myLv() ? "↓" : "");
    d.querySelectorAll(".mt-qm [data-q]").forEach(x => x.classList.toggle("on", x.dataset.q === S.q));
  }
  let qPrev = null, qPrevO = null;
  async function qStats() {                                          // что реально приходит: размер, кадры, скорость, задержка, путь
    const el = $(".mt-qs"); if (!el || el.closest("[hidden]")) return;
    const pc = S.call && S.call.peerConnection;
    if (!pc || !S.live) { el.textContent = t("qWait"); return }
    let r; try { r = await pc.getStats() } catch (e) { return }
    let inb = null, pair = null, selId = "", cands = {};
    r.forEach(x => { if (x.type === "inbound-rtp" && (x.kind || x.mediaType) === "video") inb = x;
      if (x.type === "transport" && x.selectedCandidatePairId) selId = x.selectedCandidatePairId;
      if (x.type === "local-candidate" || x.type === "remote-candidate") cands[x.id] = x });
    r.forEach(x => { if (x.type === "candidate-pair" && ((selId && x.id === selId) || (!selId && x.nominated && x.state === "succeeded"))) pair = x });
    const now = Date.now(), lines = [];
    if (inb) {
      let kb = 0, loss = 0;
      if (qPrev && qPrev.id === inb.id && now > qPrev.at) { kb = Math.round((inb.bytesReceived - qPrev.bytes) * 8 / (now - qPrev.at));
        const dl = (inb.packetsLost || 0) - qPrev.lost, dr = (inb.packetsReceived || 0) - qPrev.recv; loss = dl > 0 ? dl / (dl + Math.max(dr, 0)) : 0 }
      qPrev = { id: inb.id, at: now, bytes: inb.bytesReceived || 0, lost: inb.packetsLost || 0, recv: inb.packetsReceived || 0, loss };
      lines.push(`${t("qGet")}: ${inb.frameWidth || "?"}×${inb.frameHeight || "?"} · ${Math.round(inb.framesPerSecond || 0)} ${t("qFps")}${kb > 0 ? ` · ${kb} ${t("qKb")}` : ""}`);
    }
    let outb = null; r.forEach(x => { if (x.type === "outbound-rtp" && (x.kind || x.mediaType) === "video") outb = x });
    if (outb) { let kb = 0; if (qPrevO && qPrevO.id === outb.id && now > qPrevO.at) kb = Math.round((outb.bytesSent - qPrevO.bytes) * 8 / (now - qPrevO.at));
      qPrevO = { id: outb.id, at: now, bytes: outb.bytesSent || 0 }; const lv = lvOf(S.call);
      lines.push(`${t("qSend")}: ${lv >= 4 ? t("qPause") : `${outb.frameWidth || "?"}×${outb.frameHeight || "?"} · ${Math.round(outb.framesPerSecond || 0)} ${t("qFps")}${kb > 0 ? ` · ${kb} ${t("qKb")}` : ""}`}${lv ? ` · ${t("qAuto").replace("{n}", lv)}` : ""}`) }
    let rtt = 0;
    if (pair) { rtt = Math.round((pair.currentRoundTripTime || 0) * 1000); const lc = cands[pair.localCandidateId] || {}, rc = cands[pair.remoteCandidateId] || {};
      lines.push(`${rtt ? `${t("qRtt")} ${rtt} ${t("qMs")} · ` : ""}${lc.candidateType === "relay" || rc.candidateType === "relay" ? t("qRelay") : t("qDirect")}`) }
    if ((qPrev && qPrev.loss > 0.05) || rtt > 400) { if (S.q !== "eco") lines.push(t("qWeak")) }
    if (S.role === "t" && NM.me) { lines.push(`🩺 ${nt("qMe")}: ${netFmt(NM.me)}`); if (NM.peer && Date.now() - NM.peerAt < 15000) lines.push(`🩺 ${nt("qS")}: ${netFmt(NM.peer)}`) }
    if (S.role === "t" && NM.why.length) lines.push("⚠ " + NM.why.map(k => nt("w_" + k)).join(" · "));
    el.textContent = lines.join("\n") || t("qWait");
  }
  setInterval(() => {                                                // ученик после проверки преподавателя спрашивает его качество (раньше сообщения не принимаются)
    if (S.role === "s" && S.verified && S.conn && S.conn.open && S.qConn !== S.conn) { S.qConn = S.conn; send({ t: "qreq" }) }
    qStats();
  }, 1500);
  /* ученик: собеседник — точно преподаватель? */
  const canSend = () => S.role !== "s" || !!S.verified;
  function sendOn(on) { if (!S.local) return; S.local.getAudioTracks().forEach(x => x.enabled = on && S.mic); S.local.getVideoTracks().forEach(x => x.enabled = on && S.cam) }
  function tryVerify() {
    if (S.role !== "s" || S.verified || S.chal || !S.call || !S.call.remoteStream || !S.conn || !S.conn.open) return;
    if (!S.hostKey) return trusted();                                  // ключа на сервере ещё нет — проверять нечем
    const a = new Uint8Array(16); crypto.getRandomValues(a); S.chal = [...a].map(x => x.toString(16).padStart(2, "0")).join("");
    send({ t: "chal", n: S.chal }); status("verifying");
    clearTimeout(S.verT); S.verT = setTimeout(() => { if (!S.verified) fake() }, 15000);
  }
  async function checkSig(m) {
    if (S.role !== "s" || !S.chal || m.n !== S.chal) return;
    let ok = false;
    try { ok = m.fm === fpOf(S.call.peerConnection.remoteDescription) && m.fd === fpOf(S.conn.peerConnection.remoteDescription) &&
      await crypto.subtle.verify({ name: "ECDSA", hash: "SHA-256" }, S.hostKey, unb64(m.s), enc([S.code, m.n, m.fm, m.fd].join("|"))) } catch (e) { ok = false }
    if (ok && S.conn && S.conn._unv) { S.conn._unv = false; S.chal = ""; sendState(); lastPg = ""; pgTick(); clkSend(); return }   // канал урока открыт заново — проверен
    ok ? trusted() : fake();
  }
  function trusted() {
    clearTimeout(S.verT); S.verified = true; sendOn(true); status(""); sendState();
    const v = $(".mt-rem video"); if (v) { v.muted = false; v.style.visibility = ""; play(v) }
    lastPg = ""; pgTick(); tagUpd();
    if (S.matePend) { const c = S.matePend; S.matePend = null; mateCall(c) }
    clkSend();                                                       // ⏱ своё время урока — преподавателю (берётся большее)
  }
  function fake() { S.chal = ""; over(t("fake"), t("fakeHow")) }
  async function signChal(n, tries, X) {                             // преподаватель подписывает вызов своим закрытым ключом; X — ученик (S — первый, S.B — второй)
    X = X || S;
    const fm = fpOf(X.call && X.call.peerConnection && X.call.peerConnection.localDescription), fd = fpOf(X.conn && X.conn.peerConnection && X.conn.peerConnection.localDescription);
    if (!fm || !fd) { if ((tries || 0) < 20) setTimeout(() => signChal(n, (tries || 0) + 1, X), 500); return }
    try { const k = await devKey(); const sig = await crypto.subtle.sign({ name: "ECDSA", hash: "SHA-256" }, k.priv, enc([S.code, n, fm, fd].join("|")));
      sendTo(X.conn, { t: "sig", n, fm, fd, s: b64(sig) }) } catch (e) { }
  }
  function live(on) {
    if (on && !S.live) { mlog("звонок: на связи"); S.live = true; S.liveAt = Date.now(); S.reoN = 0; ckSent = 0; status(S.role === "s" && !S.verified ? "verifying" : ""); sendState(); statsOn(); $(".mt-dock").classList.add("on"); tryVerify() }
    if (!on) { S.live = false; clearInterval(S.statT); if (REC && REC.cur) recStop(); if (REC) recS(false) }
    dot();
  }
  function lost(fast, why) {                                         // fast — путь точно умер (смена сети, нет пакетов): перезвон сразу, без 1,5 с
    if (S.ended) return; mlog("звонок прервался" + (fast === true ? " (путь умер)" : "") + (why ? " · " + why : "")); netLost(why);   // why (18.12) — что сработало: в журнал (ev drop / drop_s)
    if (S.role === "s" && S.live && !S.failCnt) { if (Date.now() - (S.liveAt || 0) < 20000) S.failN = (S.failN || 0) + 1; else S.failN = 0 }   // рвётся сразу — считаем неудачей
    const c = S.call; S.call = null; if (c) try { c.close() } catch (e) { }
    if (S.conn) { const d = S.conn; S.conn = null; try { d.close() } catch (e) { } }
    clearInterval(S.watchT); live(false); const v = $(".mt-rem video");
    if (v && v.srcObject) { v.classList.add("mt-stale"); clearTimeout(S.staleT); S.staleT = setTimeout(() => { if (!S.live && v.classList.contains("mt-stale")) { v.srcObject = null; v.classList.remove("mt-stale") } }, 12000) }
    if (S.role === "s") { S.verified = false; S.chal = ""; clearTimeout(S.verT); sendOn(false) }
    S.rCam = true; S.rMic = true; S.rPz = false; tagUpd(); relayUpd(); mateOff();
    status(S.role === "s" ? "lost" : "waitT"); if (S.role === "t") { warn(""); sigRefresh() }   // преподаватель: ученик сейчас перезвонит — пусть звонок дойдёт
    if (S.role === "s") { clearTimeout(S.dialT); if (fast === true) dial(); else S.dialT = setTimeout(dial, 1500) }
  }
  function play(v) { const p = v.play(); if (p && p.catch) p.catch(() => soundBtn(v)) }
  function soundBtn(v) {                                             // браузер не дал включить звук сам — одна кнопка
    if ($(".mt-sound")) return; const b = document.createElement("button"); b.className = "mt-btn pri mt-sound"; b.textContent = t("sound");
    b.onclick = () => { v.play().catch(() => { }); b.remove() }; document.body.appendChild(b);
  }

  /* ---------- канал данных ---------- */
  function wireConn(d) {
    d.on("open", () => { if (S.conn !== d) return; if (d._unv) return reVerify(d); sendState(); if (S.role === "s") { if (S.verified) { lastPg = ""; pgTick() } else tryVerify() } });
    d.on("data", m => { if (S.conn !== d) return; if (d._unv && !(m && m.t === "sig")) return; onMsg(m) });
    d.on("close", () => { if (S.conn === d) S.conn = null });
    d.on("error", () => { });
  }
  function sendTo(d, m) { try { if (d && d.open && !(d._unv && !(m && m.t === "chal"))) d.send(m) } catch (e) { } }
  function send(m) { sendTo(S.conn, m); if (S.role === "t" && S.B) sendTo(S.B.conn, m) }        // преподаватель говорит сразу обоим ученикам
  const sendState = () => { sendTo(S.conn, { t: "st", mic: S.mic, cam: S.cam, pz: lvOf(S.call) >= 4 });       // pz — моё видео на паузе (слабый интернет)
    if (S.role === "t" && S.B) sendTo(S.B.conn, { t: "st", mic: S.mic, cam: S.cam, pz: lvOf(S.B.call) >= 4 }) };
  function onMsg(m) {
    if (!m || typeof m !== "object") return;
    if (m.t === "chal" && S.role === "t") return signChal(String(m.n || "").slice(0, 64));
    if (m.t === "sig") return checkSig(m);
    if (S.role === "s" && !S.verified && m.t !== "deny" && m.t !== "bye") return;      // пока не проверили — ничего не слушаем
    if (m.t === "st") { S.rMic = m.mic !== false; S.rCam = m.cam !== false; S.rPz = !!m.pz; tagUpd() }
    else if (m.t === "q") { if (QL[m.q] && m.q !== qNow()) { applyQ(m.q, false); toast(t("qSet").replace("{q}", QN(m.q))) } }
    else if (m.t === "qreq" && S.role === "t") { send({ t: "q", q: qNow() }); if (S.pron) send({ t: "pron", on: true }) }
    else if (m.t === "pron" && S.role === "s") { if (!!m.on !== !!S.pron) { pronApply(!!m.on); toast(t(m.on ? "pronOn" : "pronOff")) } }
    else if (m.t === "pg" && S.role === "t") { S.sPage = { u: String(m.u || ""), ti: String(m.ti || "").slice(0, 120), pos: m.pos || null }; pgUpd(); autoShow(S.conn, S.sPage.u); boxEv({ ev: "spg", u: S.sPage.u.slice(0, 160) }) }      // 17.12: на какой странице ученик — для поиска расхождений (задача «сбои упражнений»)
    else if (m.t === "bug" && S.role === "t") boxEv(bugClean(m.d, "s"))      // 17.12: 🐞 сбой у ученика
    else if (m.t === "rec" && S.role === "s") recS(!!m.on)                // 🎙 преподаватель записывает голос ученика
    else if (m.t === "clk") clkRecv(m)                               // ⏱ часы урока
    else if (m.t === "net" && S.role === "t") { const n = netClean(m.n); if (n) { NM.peer = n; NM.peerAt = Date.now() } }      // 🩺 замеры связи ученика
    else if (m.t === "netd" && S.role === "t") { const d = m.d && typeof m.d === "object" ? m.d : {}; boxEv({ ev: "drop_s", ago: Math.round((Date.now() - (+d.at || Date.now())) / 1000), st: String(d.st || "").slice(0, 16), on: d.on !== false, nev: d.ev && typeof d.ev === "object" ? { ty: String(d.ev.ty || "").slice(0, 12), ago: Math.round((Date.now() - (+d.ev.at || 0)) / 1000) } : null, me: netClean(d.me),
      cause: String(d.cause || "").slice(0, 16), ice: String(d.ice || "").slice(0, 16), rxs: isFinite(+d.rxs) ? Math.max(-1, Math.min(3600, +d.rxs)) : -1 }) }
    else if (m.t === "rxg" && S.role === "t") boxEv({ ev: "rx_gap", ms: Math.max(0, Math.min(60000, Math.round(+m.ms) || 0)) })   // 19.12: у ученика 2–4 с не было пакетов, но связь вернулась сама
    else if (m.t === "pos" && S.role === "t") { if (S.sPage && m.u) { S.sPage.u = String(m.u); S.sPage.pos = m.pos || null } }
    else if (m.t === "go" && S.role === "s") { const x = okPath(m.u); if (x) { goPos(x.pathname + x.search + x.hash, m.pos, true); if (!m.lead) toast(t("opened")) } }
    if (S.role === "t" && S.B && /^(hl|hlx|mn)$/.test(m.t)) sendTo(S.B.conn, m);       // 👥 мелок и пометки первого ученика — второму
    if (m.t === "hl") hlRecv(m.h);
    else if (m.t === "hlx") { if (m.all) { const u = String(m.u || ""); [...HL.values()].forEach(h => { if (h.u === u) HL.delete(h.id) }); hlDraw() } else hlDel(String(m.id || ""), false, false) }
    else if (m.t === "mn") mnTell("recv", m.m);                     // 📌 помітки на полях уроку → site.js у рамці (mn.js)
    else if (m.t === "deny" && S.role === "s") return over(t("denied"));
    else if (m.t === "bye") {                                       // soft — страница просто перезагрузилась, человек сейчас вернётся
      if (S.role === "s" && !m.soft) { clkClear(); return over(t("endedBy")) }
      if (S.role === "t" && !m.soft) toast(t("endedByS"));
      lost(undefined, m.soft ? "bye_soft" : "bye");
    }
  }

  /* ---------- 📌 помітки на полях уроку (mn.js у рамці, HANDOFF §46) ----------
     Сторінка уроку в рамці шле свої помітки через window.parent.sdMeetBus — тим самим каналом даних, після перевірки викладача.
     Що прийшло від співрозмовника — віддаємо рамці (siteMN.recv); якщо рамка зараз не на частині уроку — у чергу localStorage sd_mn_inbox. */
  const mnOk = () => !!(S.conn && S.conn.open && S.live && canSend() && !S.ended);
  /* 05.12: cid — у викладача пам'ять «хто учень» лише в межах цього дзвінка (mn.js meetKey): кімната + номер учня */
  window.sdMeetBus = { ok: mnOk, role: () => S.role, cid: () => S.code ? S.code + "|" + ((S.call && S.call.peer) || "") : "", send: m => { if (!mnOk() || !m || typeof m !== "object") return; let c; try { c = JSON.parse(JSON.stringify(m)) } catch (e) { return } send({ t: "mn", m: c }) } };   // копія в цьому вікні: упаковувач PeerJS не приймає об'єкти з рамки
  function mnTell(k, v) {                                         // op "ia" (інтерактив сторінки, 07.12) у чергу не йде — лише для відкритої сторінки
    let w = null; try { w = frame.contentWindow && frame.contentWindow.siteMN } catch (e) { }
    if (w && w[k]) { try { w[k](v) } catch (e) { } return }
    if (k === "recv" && v && typeof v === "object" && v.op !== "live" && v.op !== "ia" && v.op !== "gm") { const q = jp(LS("sd_mn_inbox"), []); q.push(v); LS("sd_mn_inbox", JSON.stringify(q.slice(-200))) }
  }
  let mnWas = null;
  setInterval(() => { const v = mnOk(); let has = false; try { has = !!(frame.contentWindow && frame.contentWindow.siteMN) } catch (e) { }
    if (has && v !== mnWas) { mnWas = v; mnTell("link", v) } else if (!has) mnWas = null }, 700);

  /* ---------- окно звонка ---------- */
  function dock() {
    const T_ = S.role === "t", d = document.createElement("div"); d.className = "mt-dock";
    d.innerHTML = `<div class="mt-rem"><div class="mt-them"><video playsinline autoplay></video>
        <div class="mt-ph"><div class="mt-ava">${(T_ ? t("student") : t("teacher")).slice(0, 1)}</div><div class="mt-spin"></div><div class="mt-stx"></div></div>
        <span class="mt-tag"></span><span class="mt-warn" hidden></span><span class="mt-dot"></span>
        <div class="mt-two" hidden><video playsinline autoplay></video><span class="mt-tag2"></span></div></div>
        <div class="mt-me"><video playsinline autoplay muted></video><div class="mt-off" hidden>${ico("camOff")}</div><span class="mt-metag">${esc(t("you"))}</span></div></div>
      <div class="mt-bar">
        <button data-a="fold" class="fold" title="${esc(t("fold"))}" aria-label="${esc(t("fold"))}" aria-expanded="true">${ico("up")}</button>
        <button data-a="mic" title="${esc(t("mic"))}" aria-label="${esc(t("mic"))}">${ico("mic")}</button>
        <button data-a="cam" title="${esc(t("cam"))}" aria-label="${esc(t("cam"))}">${ico("cam")}</button>
        <button data-a="flip" title="${esc(t("flip"))}" aria-label="${esc(t("flip"))}" hidden>${ico("flip")}</button>
        <button data-a="q" class="q" title="${esc(t("q"))}" aria-label="${esc(t("q"))}">${QL[qNow()].b}</button>
        <button data-a="dev" title="${esc(t("dev"))}" aria-label="${esc(t("dev"))}">${ico("dev")}</button>
        <button data-a="size" title="${esc(t("size"))}" aria-label="${esc(t("size"))}">${ico("size")}</button>
        <button data-a="mini" title="${esc(t("mini"))}" aria-label="${esc(t("mini"))}">${ico("mini")}</button>
        <button data-a="end" class="end" title="${esc(t("end"))}" aria-label="${esc(t("end"))}">${ico("end")}</button></div>
      <div class="mt-qm" hidden><b>${esc(t("q"))}</b><div class="mt-row">${["eco", "std", "hd"].map(q => `<button class="mt-btn" data-q="${q}">${esc(QN(q))}</button>`).join("")}</div>
        <div class="mt-qs"></div><small>${esc(t("qHow"))}</small><div class="mt-qv"><button class="mt-btn" data-a="mlog">📋 ${esc(t("logCopy"))}</button><small>v${esc(MVER)}</small></div></div>
      <div class="mt-qm mt-dv" hidden></div>
      ${T_ ? `<div class="mt-wait" hidden><span></span><br><button class="mt-btn" data-a="link">${esc(t("sendLink"))}</button></div>
      <div class="mt-pg" hidden><button class="mt-fold" data-a="pgfold" title="${esc(t("pgFold"))}" aria-label="${esc(t("pgFold"))}">${ico("up")}</button><button class="mt-pgc" data-a="pgfold" title="${esc(t("pgOpen"))}" aria-label="${esc(t("pgOpen"))}">📍 ${esc(t("student"))}${ico("down")}</button><span>${esc(t("stOn"))}</span><b></b><div class="mt-row"><button class="mt-btn" data-a="send">${esc(t("send"))}</button><button class="mt-btn" data-a="follow">${esc(t("follow"))}</button></div>
        <label class="mt-lead"><input type="checkbox" data-a="lead"${S.lead ? " checked" : ""}> ${esc(t("lead"))}</label></div>`
        : `<div class="mt-wait" hidden><span></span></div>`}`;
    ui.appendChild(d); clkMake(d);
    d.classList.toggle("split", LS("sd_meet_split") === "1"); d.classList.toggle("short", LS("sd_meet_short") === "1"); d.classList.toggle("meL", T_);   // вид из ⚙
    const pgE = $(".mt-pg", d); if (pgE) pgE.classList.toggle("fold", LS("sd_meet_fpg") === "1");   // свёрнутые панели (04.12)
    d.classList.toggle("hid", LS("sd_meet_hid") !== "0"); uiWire(d);                                  // 12.12: кнопки и надписи спрятаны под видео — по щелчку по видео
    S.size = LS("sd_meet_size") || (PHONE() ? "s" : "m"); sizeUpd();
    S.pos = jp(LS("sd_meet_pos"), null); place();
    d.querySelector(".mt-bar").onclick = e => { const b = e.target.closest("[data-a]"); if (b) act(b.dataset.a) };
    d.querySelectorAll(".mt-wait,.mt-pg").forEach(x => x.onclick = e => { const b = e.target.closest("[data-a]"); if (b) act(b.dataset.a) });
    $(".mt-rem video", d).addEventListener("loadedmetadata", sizeUpd);
    $(".mt-rem video", d).addEventListener("resize", sizeUpd);
    d.querySelector(".mt-qm").onclick = e => { const b = e.target.closest("[data-q]"); if (b) return applyQ(b.dataset.q, true); const m = e.target.closest('[data-a="mlog"]'); if (m) act("mlog") };
    dragOn(d); tagUpd(); btnUpd(); qUpd();
    if (T_) $(".mt-pg b", d).onclick = () => act("follow");
  }
  async function camGain() {                                         // при входе камеры не было, теперь включают: взять её и перезвонить, чтобы видео пошло
    let s; try { s = await navigator.mediaDevices.getUserMedia({ video: VID(S.facing) }) } catch (e) { S.cam = false; btnUpd(); toast(t("noCamMic")); return }
    const nt = s.getVideoTracks()[0]; if (!nt) return; nt.enabled = S.cam && canSend(); S.local.addTrack(nt); countCams();
    const v = $(".mt-me video"); if (v) { v.srcObject = null; v.srcObject = S.local; v.play().catch(() => { }) } setLocal(); btnUpd(); sendState();
    if (S.call) { S.failCnt = true; lost(S.role === "s" ? true : undefined, "cam"); S.failCnt = false }
  }
  function act(a) {
    if (a === "mic") { S.mic = !S.mic; S.local.getAudioTracks().forEach(x => x.enabled = S.mic && canSend()); btnUpd(); sendState() }
    else if (a === "cam") { S.cam = !S.cam; if (S.cam && S.local && !S.local.getVideoTracks().length) { btnUpd(); camGain(); return }
      S.local.getVideoTracks().forEach(x => x.enabled = S.cam && canSend()); btnUpd(); sendState(); setLocal() }
    else if (a === "flip") flip();
    else if (a === "size") { S.size = { s: "m", m: "l", l: "s" }[S.size] || "m"; LS("sd_meet_size", S.size); sizeUpd() }
    else if (a === "mini") { $(".mt-dock").classList.add("mini"); sizeUpd(); place() }
    else if (a === "fold") uiShow(false, true)
    else if (a === "pgfold") { const e = $(".mt-pg"); if (!e) return; const f = !e.classList.contains("fold"); e.classList.toggle("fold", f); LS("sd_meet_fpg", f ? "1" : "0"); place() }
    else if (a === "mlog") { const txt = MLOG.join("\n"), ok = () => toast(t("logCopied"));
      try { navigator.clipboard.writeText(txt).then(ok, () => { prompt("", txt) }) } catch (x) { prompt("", txt) } }
    else if (a === "q") { const m = $(".mt-qm"); m.hidden = !m.hidden; qPrev = null; qPrevO = null; qUpd(); qStats(); place() }
    else if (a === "dev") dvToggle();
    else if (a === "end") hangup();
    else if (a === "link") copyLink(S.code);
    else if (a === "send") { const p = framePath(); if (p) { send({ t: "go", u: p, pos: posGet() }); toast(t("sent")) } }
    else if (a === "follow") { if (S.sPage && S.sPage.u) goPos(S.sPage.u, S.sPage.pos, true) }
    else if (a === "lead") { const c = $(".mt-lead input"); S.lead = !!(c && c.checked); if (S.lead) leadNow() }
  }
  /* ---------- ⚙ камера, микрофон, динамик, вид ---------- */
  let dvMeter = null;
  function dvStop() { if (dvMeter) { cancelAnimationFrame(dvMeter.raf); try { dvMeter.ctx.close() } catch (e) { } try { dvMeter.tr && dvMeter.tr.stop() } catch (e) { } dvMeter = null } }   // копию дорожки — тоже остановить: иначе микрофон остаётся занят старыми настройками
  function dvToggle() { const m = $(".mt-dv"); if (!m) return; if (!m.hidden) { m.hidden = true; dvStop(); return place() } m.hidden = false; dvDraw() }
  async function dvDraw() {
    const m = $(".mt-dv"); if (!m || m.hidden) return; dvStop();
    let list = []; try { list = await navigator.mediaDevices.enumerateDevices() } catch (e) { }
    const at = S.local && S.local.getAudioTracks()[0], vt = S.local && S.local.getVideoTracks()[0];
    const cur = tr => (tr && tr.getSettings && tr.getSettings().deviceId) || "";
    const opts = (kind, now) => { const a = list.filter(x => x.kind === kind); if (!a.length) return `<option>${esc(t("noDev"))}</option>`;
      return a.map((x, i) => `<option value="${esc(x.deviceId)}"${x.deviceId === now ? " selected" : ""}>${esc(x.label || t("devN").replace("{n}", i + 1))}</option>`).join("") };
    const sinkOk = "setSinkId" in HTMLMediaElement.prototype && list.some(x => x.kind === "audiooutput");
    const v = $(".mt-rem video"), sink = (v && v.sinkId) || LS("sd_meet_spk") || "";
    m.innerHTML = `<b>${esc(t("dev"))}</b>
      <label class="mt-dvl">🎤 ${esc(t("mic"))}<select data-d="mic">${opts("audioinput", cur(at))}</select></label>
      <div class="mt-lvl"><i></i></div><small class="mt-lvh">${esc(S.mic ? t("lvl") : t("micMuted"))}</small>
      <label class="mt-dvl">📷 ${esc(t("cam"))}<select data-d="cam">${opts("videoinput", cur(vt))}</select></label>
      ${sinkOk ? `<label class="mt-dvl">🔈 ${esc(t("spk"))}<select data-d="spk">${opts("audiooutput", sink || "default")}</select></label>` : ""}
      <button class="mt-btn" data-d="beep">${esc(t("testSnd"))}</button>
      <b class="mt-dvv">${esc(t("view"))}</b>
      <label class="mt-dvc"><input type="checkbox" data-d="split"${LS("sd_meet_split") === "1" ? " checked" : ""}> ${esc(t("split"))}</label>
      ${PHONE() ? "" : `<label class="mt-dvc"><input type="checkbox" data-d="side"${LS("sd_meet_side") === "1" ? " checked" : ""}> ${esc(t("side"))}</label>`}
      <label class="mt-dvc"><input type="checkbox" data-d="short"${LS("sd_meet_short") === "1" ? " checked" : ""}> ${esc(t("short"))}</label>
      ${S.role === "t" ? `<b class="mt-dvv">${esc(t("pronT"))}</b><label class="mt-dvc"><input type="checkbox" data-d="pron"${S.pron ? " checked" : ""}> ${esc(t("pron"))}</label><small class="mt-lvh">${esc(t("pronHow"))}</small>` : ""}
      ${S.role === "t" && window.sdHear ? window.sdHear.panel() : ""}`;
    if (S.role === "t" && window.sdHear) window.sdHear.status();
    m.onchange = e => { const x = e.target, k = x.dataset.d;
      if (k === "mic") swapMic(x.value); else if (k === "cam") swapCam(x.value);
      else if (k === "hear") { if (window.sdHear) window.sdHear.set(x.checked) }       // 15.12: 🧠 Sprich-Kern слушает ученика (hear.js)
      else if (k === "pron") { LS("sd_meet_pron", x.checked ? "1" : "0"); pronApply(x.checked); send({ t: "pron", on: x.checked }) }
      else if (k === "spk") { LS("sd_meet_spk", x.value); document.querySelectorAll(".mt-rem video").forEach(rv => { if (rv.setSinkId && !rv.muted) rv.setSinkId(x.value).catch(() => { }) }) }
      else if (k === "split" || k === "short" || k === "side") { LS("sd_meet_" + k, x.checked ? "1" : "0"); if (k !== "side") $(".mt-dock").classList.toggle(k, x.checked);
        const other = { split: "side", side: "split" }[k];                 // «два окна рядом» и «по бокам упражнения» — что-то одно
        if (other && x.checked) { LS("sd_meet_" + other, "0"); if (other === "split") $(".mt-dock").classList.remove("split"); const o = m.querySelector(`[data-d="${other}"]`); if (o) o.checked = false }
        sizeUpd(); if (k === "side" && x.checked && !$(".mt-dock").classList.contains("side")) toast(t("sideNo")) } };
    m.onclick = e => { if (e.target.closest('[data-d="beep"]')) beep() };
    meter(at); place();
  }
  function meter(at) {                                                 // уровень микрофона — со своей копии дорожки (даже когда звук собеседнику ещё не идёт)
    const bar = $(".mt-lvl i"); if (!bar || !at || !window.AudioContext) return;
    try { const tr = at.clone(), ctx = new AudioContext(), src = ctx.createMediaStreamSource(new MediaStream([tr])), an = ctx.createAnalyser(); an.fftSize = 512; src.connect(an);
      const buf = new Uint8Array(an.fftSize); dvMeter = { ctx, raf: 0, tr };
      const tick = () => { if (!dvMeter) return; an.getByteTimeDomainData(buf); let pk = 0; for (const b of buf) pk = Math.max(pk, Math.abs(b - 128));
        bar.style.width = Math.min(100, Math.round(pk / 128 * 160)) + "%"; bar.classList.toggle("on", S.mic); dvMeter.raf = requestAnimationFrame(tick) };
      tick() } catch (e) { }
  }
  function beep() {
    try { const ctx = new AudioContext(), sink = LS("sd_meet_spk"); if (sink && ctx.setSinkId) ctx.setSinkId(sink).catch(() => { });
      const o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.value = 660; g.gain.value = .15; o.connect(g); g.connect(ctx.destination);
      o.start(); g.gain.setValueAtTime(.15, ctx.currentTime); g.gain.exponentialRampToValueAtTime(.001, ctx.currentTime + .6); o.stop(ctx.currentTime + .65);
      setTimeout(() => ctx.close(), 900) } catch (e) { }
  }
  async function pronApply(on) {                                      // 🗣 тот же микрофон заново — с шумоподавлением или без
    S.pron = !!on; const old = S.local && S.local.getAudioTracks()[0]; if (!old) return;
    let id = ""; try { id = (old.getSettings() || {}).deviceId || "" } catch (e) { }
    await swapMic(id, true);
  }
  async function swapMic(id, same) {                                 // same — тот же микрофон с другой обработкой: Chrome не откроет его второй раз
    if (same) { dvStop(); const o = S.local && S.local.getAudioTracks()[0]; if (o) o.stop() }   // с другими настройками, пока занят старой дорожкой
    let ns; try { ns = await navigator.mediaDevices.getUserMedia({ audio: id ? Object.assign({ deviceId: { exact: id } }, AUDx()) : AUDx() }) } catch (e) { return toast(t("noCamMic")) }
    const nt = ns.getAudioTracks()[0], old = S.local.getAudioTracks()[0]; if (!nt) return; nt.enabled = S.mic && canSend(); if (id) LS("sd_meet_micid", id);
    if (old) { S.local.removeTrack(old); old.stop() } S.local.addTrack(nt);
    try { for (const snd of sendersOf(x => x.track === old || (x.track && x.track.kind === "audio"))) await snd.replaceTrack(nt).catch(() => { }) } catch (e) { }
    capAll(); btnUpd(); dvDraw();
  }
  async function swapCam(id) {
    LS("sd_meet_camid", id); S.facing = "user";
    const old = S.local.getVideoTracks()[0]; if (old) old.stop();         // сначала отпустить старую камеру
    let ns; try { ns = await navigator.mediaDevices.getUserMedia({ video: Object.assign(VID("user"), { deviceId: { exact: id } }) }) } catch (e) { toast(t("noCamMic")); return dvDraw() }
    const nt = ns.getVideoTracks()[0]; if (!nt) return; nt.enabled = S.cam && canSend();
    if (old) S.local.removeTrack(old); S.local.addTrack(nt);
    try { for (const snd of sendersOf(x => x.track === old || x.track === null || (x.track && x.track.kind === "video"))) await snd.replaceTrack(nt).catch(() => { }) } catch (e) { }
    const v = $(".mt-me video"); if (v) { v.srcObject = null; v.srcObject = S.local; v.play().catch(() => { }) }
    setLocal(); capAll(); dvDraw();
  }
  function btnUpd() {
    const d = $(".mt-dock"); if (!d) return; const b = k => d.querySelector(`[data-a="${k}"]`);
    b("mic").innerHTML = ico(S.mic ? "mic" : "micOff"); b("mic").classList.toggle("off", !S.mic); b("mic").setAttribute("aria-pressed", String(!S.mic));
    b("cam").innerHTML = ico(S.cam ? "cam" : "camOff"); b("cam").classList.toggle("off", !S.cam); b("cam").setAttribute("aria-pressed", String(!S.cam));
    b("flip").hidden = !(S.cams > 1 && S.cam && PHONE());
    b("cam").disabled = false; b("mic").disabled = !S.local.getAudioTracks().length;
    foldUpd();
  }
  function foldUpd() {                                                 // 12.12: ˄ прячет всё под видео; спрятано и выключен микрофон — красная точка на своём видео
    const d = $(".mt-dock"); if (!d) return; d.classList.toggle("micoff", !S.mic); const b = d.querySelector('[data-a="fold"]'); if (!b) return;
    b.innerHTML = ico("up"); b.title = t("fold"); b.setAttribute("aria-label", b.title); b.setAttribute("aria-expanded", "true");
  }
  /* ---------- 12.12: всё, кроме видео, — под видео; появляется по щелчку по видео, прячется само через 8 с (пока открыто меню — нет) ---------- */
  let uiT = 0;
  function uiShow(on, user) {
    const d = $(".mt-dock"); if (!d) return; clearTimeout(uiT);
    if (user) LS("sd_meet_hid", on && !d.classList.contains("hid") ? "0" : null);
    d.classList.toggle("reveal", !!on); if (on) uiLater(); place();
  }
  function uiLater() { clearTimeout(uiT); uiT = setTimeout(() => { const d = $(".mt-dock"); if (!d) return;
    if ([...d.querySelectorAll(".mt-qm")].some(m => !m.hidden) || d.matches(":hover") || d.contains(document.activeElement) && document.activeElement !== document.body) return uiLater();
    d.classList.remove("reveal"); place() }, 8000) }
  function uiToggle() { const d = $(".mt-dock"); if (d) uiShow(!d.classList.contains("reveal")) }
  function uiWire(d) {
    d.addEventListener("click", e => { if (!d.classList.contains("side")) return; if (e.target.closest(".mt-clk,button,a,input,video::-webkit-media-controls")) return;
      if (e.target.closest(".mt-them,.mt-me")) uiToggle() });
    d.addEventListener("pointermove", () => { if (d.classList.contains("reveal")) uiLater() }, { passive: true });
  }
  function setLocal() {
    const me = $(".mt-me"); if (!me) return; const v = me.querySelector("video");
    if (v.srcObject !== S.local) { v.srcObject = S.local; v.play().catch(() => { }) }
    me.classList.toggle("mirror", S.facing === "user");
    me.querySelector(".mt-off").hidden = S.cam && S.local.getVideoTracks().length > 0;
    btnUpd();
  }
  async function flip() {
    const f = S.facing === "user" ? "environment" : "user"; LS("sd_meet_camid", null);
    let s; try { s = await navigator.mediaDevices.getUserMedia({ video: Object.assign(VID(f), { facingMode: { exact: f } }) }) } catch (e) { try { s = await navigator.mediaDevices.getUserMedia({ video: VID(f) }) } catch (e2) { return } }
    const nt = s.getVideoTracks()[0]; if (!nt) return; nt.enabled = S.cam && canSend();
    S.local.getVideoTracks().forEach(x => { x.stop(); S.local.removeTrack(x) }); S.local.addTrack(nt); S.facing = f;
    try { for (const snd of sendersOf(x => x.track === null || (x.track && x.track.kind === "video"))) await snd.replaceTrack(nt).catch(() => { }) } catch (e) { }
    const v = $(".mt-me video"); v.srcObject = null; v.srcObject = S.local; v.play().catch(() => { }); setLocal();
  }
  async function refreshCam() {                                      // iPhone: после ухода в другое приложение камера может «умереть» — берём заново
    const vt = S.local && S.local.getVideoTracks()[0];
    if (!vt || vt.readyState !== "ended" || !S.cam) return;
    try { const s = await navigator.mediaDevices.getUserMedia({ video: VID(S.facing) }), nt = s.getVideoTracks()[0]; nt.enabled = S.cam && canSend();
      S.local.removeTrack(vt); S.local.addTrack(nt);
      for (const snd of sendersOf(x => x.track === vt || (x.track && x.track.kind === "video"))) await snd.replaceTrack(nt).catch(() => { });
      setLocal() } catch (e) { }
  }
  function tagUpd() {
    const d = $(".mt-dock"); if (!d) return; const T_ = S.role === "t";
    d.querySelector(".mt-tag").textContent = (T_ ? t("student") : t("teacher") + (S.verified ? " ✓" : "")) + (S.rMic ? "" : " 🔇");
    const rv = d.querySelector(".mt-them > video"), hasV = !!(rv && rv.srcObject && rv.srcObject.getVideoTracks && rv.srcObject.getVideoTracks().length);
    d.querySelector(".mt-ph").hidden = S.live && S.rCam && !S.rPz && canSend() && hasV;          // видео не пришло — не пустое окно, а буква и подпись
    const stx = d.querySelector(".mt-stx"); if (S.live && (!S.rCam || S.rPz || !hasV)) { stx.textContent = t(S.rCam && hasV ? "paused" : "camOff"); d.querySelector(".mt-spin").hidden = true }
  }
  let stKey = "";
  function status(k) {
    if (k !== stKey) mlog("статус: " + (k || "—")); stKey = k; const d = $(".mt-dock"); if (!d) return;
    const txt = k ? t(k) : "";
    d.querySelector(".mt-stx").textContent = txt; d.querySelector(".mt-spin").hidden = !k || k === "waitT";
    const w = d.querySelector(".mt-wait"); if (w) { w.hidden = !(k === "waitT" || k === "waitS" || k === "noSrv"); w.querySelector("span").textContent = txt }
    tagUpd(); dot();
  }
  function warn(s) { const w = $(".mt-warn"); if (w) { w.textContent = s; w.hidden = !s } dot() }
  function dot() { const e = $(".mt-dot"); if (e) e.classList.toggle("bad", !S.live || !$(".mt-warn").hidden) }
  function pgUpd() {
    const e = $(".mt-pg"); if (!e) return; e.hidden = !(S.live && S.sPage);
    if (S.sPage) { e.querySelector("b").textContent = S.sPage.ti || S.sPage.u.replace(BASE, "/"); e.querySelector("b").title = S.sPage.u }
  }
  function sizeUpd() {
    const d = $(".mt-dock"); if (!d) return; if (sideUpd(d)) return; const v = $(".mt-rem video", d);
    const W = { s: PHONE() ? 118 : 160, m: PHONE() ? 170 : 300, l: Math.min(innerWidth - 24, PHONE() ? innerWidth - 24 : 720) }[S.size] || 160;
    let r = VR;          // 15.12: окна одной формы (4 : 3) на любом устройстве — камера телефона «стоя» больше не вытягивает окно (лишнее обрезается, object-fit: cover)
    const split = d.classList.contains("split"); let w1 = W;
    if (split) { const cap = innerWidth - 24; if (W * 2 + 6 > cap) w1 = Math.floor((cap - 6) / 2) }   // два окна рядом: каждое шириной W
    if (d.classList.contains("short")) r = Math.min(r, .56);            // низкое окно: 16 : 9, лишнее обрезается
    let H = w1 * r; const maxH = innerHeight - 140; if (H > maxH) H = maxH;
    d.style.setProperty("--w", (split ? w1 * 2 + 6 : W) + "px"); d.style.setProperty("--h", Math.round(H) + "px");
    setTimeout(place, 220);
  }
  function place() {
    const d = $(".mt-dock"); if (!d || d.classList.contains("side")) return; const r = d.getBoundingClientRect(), h = r.height || 200;
    const w = d.classList.contains("mini") ? 66 : (parseFloat(d.style.getPropertyValue("--w")) || r.width || 120);   // ширина «после анимации», а не посреди неё
    let x, y; if (S.pos) { x = S.pos.x * innerWidth; y = S.pos.y * innerHeight } else { x = innerWidth - w - 10; y = PHONE() ? 68 : 84 }
    x = Math.max(6, Math.min(innerWidth - w - 6, x)); y = Math.max(6, Math.min(innerHeight - Math.min(h, innerHeight - 12) - 6, y));
    /* кнопки шире окна (телефон): у правого края выступают влево, у левого — вправо */
    const L = x + w / 2 < innerWidth / 2; d.classList.toggle("L", L);
    const bw = Math.max(...[...d.children].map(c => c.offsetWidth || 0)), extra = Math.max(0, bw - w);
    if (!L && x - extra < 6) x = 6 + extra; if (L && x + w + extra > innerWidth - 6) x = innerWidth - 6 - w - extra;
    d.style.left = x + "px"; d.style.top = y + "px";
  }
  addEventListener("resize", () => { sizeUpd(); place() });
  /* ---------- вид «обабіч вправи» (04.12): викладач ліворуч від тексту, учень праворуч, угорі сторінки; текст не закривають ----------
     Поле сторінки (.page уроку чи тесту) широке — вікна стають у поля; вузьке — сторінка трохи звужується (поля .page ширшають) рівно настільки, щоб вікна влізли.
     Інші сторінки сайту не звужуються: вікна стають у вільні поля (не вужчі за 120 px). Кнопки й плашки — стовпчиком під правим вікном. */
  const SIDE_W = { s: 170, m: 230, l: 310 }, SGAP = 12, TMIN = 520;
  const sideWant = () => LS("sd_meet_side") === "1" && !PHONE();
  function sideFrame(M) {                                              // у рамці: html.mt-side + ширші поля .page (M — px з кожного боку; null — прибрати)
    const d = fdoc(); if (!d || !d.documentElement) return; const R = d.documentElement;
    if (M == null) { R.classList.remove("mt-side"); return }
    let st = d.getElementById("mt-side-css"); if (!st && d.head) { st = d.createElement("style"); st.id = "mt-side-css"; d.head.appendChild(st) }
    const css = M > 0 ? `html.mt-side.mt-side .page{margin-left:${M}px!important;margin-right:${M}px!important}` : "";
    if (st && st.textContent !== css) st.textContent = css; R.classList.add("mt-side");
  }
  function sideCalc() {
    const d = fdoc(), w0 = SIDE_W[S.size] || SIDE_W.m; if (!d || !d.body) return null;
    const W = d.documentElement.clientWidth || innerWidth; let w = w0, M = 0, tl, tr;
    const pg = d.querySelector(".page");
    if (pg) {
      const cs = d.defaultView.getComputedStyle(pg), mw = parseFloat(cs.maxWidth) || W, pl = parseFloat(cs.paddingLeft) || 0, pr = parseFloat(cs.paddingRight) || 0, pad = Math.min(pl, pr);
      const nat = Math.max(0, (W - Math.min(mw, W)) / 2);              // поле без нашого зсуву (.page — по центру, margin auto)
      if (nat + pad - 2 * SGAP >= w) { tl = nat + pl; tr = W - nat - pr }
      else { w = Math.min(w0, Math.floor((W - TMIN - 4 * SGAP) / 2)); if (w < 120) return null;
        M = Math.max(0, w + 2 * SGAP - pad); tl = M + pl; tr = W - M - pr }
    } else {
      let a = Infinity, b = -Infinity; const root = d.querySelector("main") || d.body;
      [...root.querySelectorAll("p,li,h1,h2,h3,h4,td,label,input,textarea,img,svg,canvas,button")].slice(0, 400).forEach(e => {
        if (e.closest(NOTMINE)) return; const r = e.getBoundingClientRect(); if (r.width < 4 || r.height < 4) return; a = Math.min(a, r.left); b = Math.max(b, r.right) });
      if (!isFinite(a)) { a = W / 2 - 300; b = W / 2 + 300 }
      w = Math.max(120, Math.min(w0, Math.floor(Math.min(a, W - b) - 2 * SGAP))); if (W - 2 * (w + 2 * SGAP) < 300) return null; tl = a; tr = b;
    }
    const sb = d.querySelector(".sitebar .sb-dock") || d.querySelector(".sitebar");
    const y = Math.round(Math.max(SGAP, sb ? sb.getBoundingClientRect().bottom + 10 : SGAP));
    return { w: Math.round(w), M: Math.round(M), y, Lx: Math.round(Math.max(SGAP, tl - SGAP - w)), Rx: Math.round(Math.min(W - w - SGAP, tr + SGAP)) };
  }
  /* 15.12 (просьба преподавателя): окна преподавателя и ученика всегда одинаковые — одна форма 4 : 3 (высота = 3/4 ширины), какой бы ни была камера
     (ноутбук 16 : 9, телефон или планшет «стоя» 3 : 4); видео заполняет окно (object-fit: cover), лишнее по краям обрезается. Раньше высота окна шла за камерой собеседника. */
  const vr = () => VR;
  /* ⭕ 12.12: частина уроку в режимі «круг» (play.js, window.sdRing у рамці) — вікна стають угорі кола, на його «плечах»: викладач ліворуч, учень праворуч */
  const ringGeo = () => { try { const r = frame.contentWindow && frame.contentWindow.sdRing; return r && r.on && r.R > 100 ? r : null } catch (e) { return null } };
  /* v2 (12.12): два небольших окна рядом вверху посередине (размер — кнопкой «размер» / двойным касанием: s / m / l), круг урока — ниже них:
     высота полосы видео уходит в рамку (window.sdRingTop + событие «mt:top»), и play.js опускает круг, чтобы видео не закрывало упражнение. */
  const RING_W = { s: 200, m: 260, l: 330 };          // 13.12: окна видео в полтора-два раза больше (преподаватель) — круг раздвигает надпись раздела и кнопки ободка
  function ringUpd(d, rg) {
    sideFrame(null); d.classList.add("side", "ring");
    const T_ = S.role === "t", W = innerWidth, gap = 10;
    const rT = vr($(".mt-rem video", d), 3 / 4), rM = vr($(".mt-me video", d), 3 / 4), rL = T_ ? rM : rT, rR = T_ ? rT : rM;
    let w = RING_W[S.size] || RING_W.m; const hOf = (r, ww) => Math.round(Math.min(ww * r, innerHeight * .3));
    while (w > 110 && 2 * w + gap > W - 40) w -= 10;
    let fr = { left: 0, top: 0 }; try { fr = frame.getBoundingClientRect() } catch (e) { }
    /* 13.12: сцена (по одному пункту в середине круга) — окна рядом в верхней части круга, целиком внутри ободка;
       не влезают своим размером — уменьшаем, пока нижний край выше середины верхней половины круга.
       В рамку уходят оба варианта: sdRingTop (полоса над кругом) и sdRingInTop (низ окон внутри круга) — play.js берёт нужный по режиму упражнения */
    /* 14.12: окна — всегда внутри круга, вверху (любое упражнение, не только сцена) и крупнее: варианты от больших к меньшим
       (нижний край — не ниже cy − f·R); play.js берёт самый крупный, с которым упражнение вписывается (sdRing.vk), и сообщает номер */
    const IC = [];
    { const m = 12, Ai = rg.Rx - m, Bi = rg.R - m, cx = fr.left + rg.cx, cy = fr.top + rg.cy, hIn = (r, ww) => Math.round(Math.min(ww * r, innerHeight * .3)), wMax = Math.round(w * 1.3);
      for (const f of [.04, .14, .26, .38]) for (let ww = wMax; ww >= 120; ww -= 6) { const k = (ww + gap / 2) / Ai; if (k >= .96) continue;
        const yT = Math.round(cy - Bi * Math.sqrt(1 - k * k) + 6), hL = hIn(rL, ww), hR = hIn(rR, ww);
        if (yT + Math.max(hL, hR) <= cy - rg.R * f) { if (!IC.length || IC[IC.length - 1].w - ww >= 12) IC.push({ w: ww, y: yT, mid: cx, hL, hR }); break } } }
    const inn = IC.length ? IC[Math.max(0, Math.min(IC.length - 1, +rg.vk || 0))] : null;
    const out = { w, y: 8, mid: W / 2, hL: hOf(rL, w), hR: hOf(rR, w) }, P = rg.vin !== false && inn ? inn : out;
    const lx = Math.round(P.mid - P.w - gap / 2), rx = Math.round(P.mid + gap / 2);
    const L_ = { x: lx, y: P.y, h: P.hL }, R_ = { x: rx, y: P.y, h: P.hR }, me = T_ ? L_ : R_, th = T_ ? R_ : L_, band = P.y + Math.max(P.hL, P.hR) + 8;
    const v = { "--w": P.w + "px", "--cw": (2 * P.w + gap) + "px", "--tx": th.x + "px", "--ty": th.y + "px", "--th": th.h + "px", "--mx": me.x + "px", "--my": me.y + "px", "--mh": me.h + "px", "--sx": lx + "px", "--sy": (band) + "px" };
    for (const k in v) if (d.style.getPropertyValue(k) !== v[k]) d.style.setProperty(k, v[k]);
    d.classList.toggle("in", P === inn);
    try { const fw = frame.contentWindow, oT = Math.round(out.y + Math.max(out.hL, out.hR) + 8 - fr.top), iT = inn ? Math.round(inn.y + Math.max(inn.hL, inn.hR) + 8 - fr.top) : 0, oW = 2 * out.w + gap, iW = inn ? 2 * inn.w + gap : 0;
      const iC = IC.map(c => Math.round(c.y + Math.max(c.hL, c.hR) + 8 - fr.top) + ":" + (2 * c.w + gap)).join(",");
      if (fw && (fw.sdRingTop !== oT || fw.sdRingTopW !== oW || (fw.sdRingInTop || 0) !== iT || (fw.sdRingInW || 0) !== iW || (fw.sdRingInC || "") !== iC)) { fw.sdRingTop = oT; fw.sdRingTopW = oW; fw.sdRingInTop = iT; fw.sdRingInW = iW; fw.sdRingInC = iC; fw.document.dispatchEvent(new CustomEvent("mt:top")) } } catch (e) { }
    return true;
  }
  function sideUpd(d) {                                                // true — вигляд «обабіч» увімкнено і розставлено
    const rg = !d.classList.contains("mini") && !PHONE() ? ringGeo() : null; if (rg) return ringUpd(d, rg);
    d.classList.remove("ring");
    const g = sideWant() && !d.classList.contains("mini") ? sideCalc() : null;
    if (!g) { if (d.classList.contains("side")) { d.classList.remove("side"); sideFrame(null); setTimeout(place, 30) } else sideFrame(null); return false }
    sideFrame(g.M); d.classList.add("side");
    const short = d.classList.contains("short"), capH = Math.max(120, Math.round(innerHeight * .46));
    const hOf = r => Math.min(capH, Math.round(g.w * (short ? Math.min(r, .56) : r)));
    const T_ = S.role === "t", hT = hOf(vr($(".mt-rem video", d), T_ ? 3 / 4 : 3 / 4)), hM = hOf(vr($(".mt-me video", d), 3 / 4));
    const meX = T_ ? g.Lx : g.Rx, thX = T_ ? g.Rx : g.Lx, hR = T_ ? hT : hM;     // викладач завжди ліворуч, учень праворуч
    const v = { "--w": g.w + "px", "--tx": thX + "px", "--ty": g.y + "px", "--th": hT + "px", "--mx": meX + "px", "--my": g.y + "px", "--mh": hM + "px", "--sx": g.Rx + "px", "--sy": (g.y + hR + 8) + "px" };
    for (const k in v) if (d.style.getPropertyValue(k) !== v[k]) d.style.setProperty(k, v[k]);
    return true;
  }
  setInterval(() => { const d = $(".mt-dock"); if (d && (sideWant() || d.classList.contains("side") || ringGeo())) sizeUpd() }, 1000);
  window.sdMeetSize = () => { const d = $(".mt-dock"); if (d) sizeUpd() };           // 14.12: круг в рамке сменил размер окон (sdRing.vk) — сразу   // сторінка в рамці змінилася, відео змінило розмір
  frame.addEventListener("load", () => { setTimeout(() => { const d = $(".mt-dock"); if (d) sizeUpd() }, 60);
    try { frame.contentDocument.addEventListener("gm:ring", () => { const d = $(".mt-dock"); if (d) sizeUpd() }) } catch (e) { } });
  function dragOn(d) {
    const rem = d.querySelector(".mt-rem"); let st = null, lastTap = 0;
    rem.addEventListener("pointerdown", e => { if (e.button || d.classList.contains("side")) return; const r = d.getBoundingClientRect(); st = { x: e.clientX, y: e.clientY, l: r.left, t: r.top, moved: false, id: e.pointerId };
      try { rem.setPointerCapture(e.pointerId) } catch (x) { } });
    rem.addEventListener("pointermove", e => { if (!st || e.pointerId !== st.id) return; const dx = e.clientX - st.x, dy = e.clientY - st.y;
      if (!st.moved && Math.hypot(dx, dy) < 6) return; if (!st.moved) { st.moved = true; d.classList.add("drag"); document.body.classList.add("mt-drag") }
      d.style.left = (st.l + dx) + "px"; d.style.top = (st.t + dy) + "px" });
    const up = e => { if (!st || e.pointerId !== st.id) return; const moved = st.moved; st = null; d.classList.remove("drag"); document.body.classList.remove("mt-drag");
      if (moved) { const r = d.getBoundingClientRect(); S.pos = { x: r.left / innerWidth, y: r.top / innerHeight }; LS("sd_meet_pos", JSON.stringify(S.pos)); place(); return }
      if (d.classList.contains("mini")) { d.classList.remove("mini"); sizeUpd(); return }        // кружок — развернуть
      if (e.target.closest && e.target.closest(".mt-clk")) return;
      const now = Date.now(); if (now - lastTap < 350) { act("size"); lastTap = 0; return } lastTap = now; uiToggle() };   // касание — кнопки; двойное — размер
    rem.addEventListener("pointerup", up); rem.addEventListener("pointercancel", up);
  }

  /* ---------- качество связи ---------- */
  /* Надпись о слабой связи (05.12): «у вас» — когда собеседник плохо принимает моё (своя автоподстройка опустилась на 2+ ступени или потери > 8 %),
     «со стороны ученика / преподавателя» — когда плохо приходит ко мне. Появляется после 2 плохих замеров подряд (6 с), исчезает после 2 хороших. */
  function statsOn() {
    clearInterval(S.statT); let prev = null, badN = 0, okN = 0;
    S.statT = setInterval(async () => {
      const c = S.call, pc = c && c.peerConnection; if (!pc || !S.live) return;
      try { const rep = await pc.getStats(); let rtt = 0, lostN = 0, recv = 0;
        rep.forEach(s => { if (s.type === "candidate-pair" && s.state === "succeeded" && s.nominated && s.currentRoundTripTime != null) rtt = s.currentRoundTripTime;
          if (s.type === "inbound-rtp" && !s.isRemote) { lostN += s.packetsLost || 0; recv += s.packetsReceived || 0 } });
        let loss = 0; if (prev) { const dl = lostN - prev.l, dr = recv - prev.r; loss = dl + dr > 0 ? dl / (dl + dr) : 0 } prev = { l: lostN, r: recv };
        if (S.discAt) return;
        const ad = c._ad || {}, outBad = (ad.lv || 0) >= 2 || (ad.fl || 0) > .08, inBad = loss > .08;
        const msg = (ad.lv || 0) >= 4 ? t("weakMe2") : outBad && !inBad ? t("weakMe") : inBad && !outBad ? t(S.role === "t" ? "weakS" : "weakT") : (outBad || inBad || rtt > .6) ? t("weak") : "";
        if (msg) { okN = 0; if (++badN >= 2) warn(msg) } else { badN = 0; if (++okN >= 2) warn("") } } catch (e) { }
    }, 3000);
  }

  /* ---------- 🩺 проверка интернета у обоих во время урока (17.12, просьба преподавателя) ----------
     Раз в 5 с каждый браузер меряет свою сторону звонка (getStats + navigator.connection): задержка, потери в обе стороны, скорость приёма и отправки,
     сколько браузер может отправить (availableOutgoingBitrate), «додуманный» звук, зависания видео, чем ограничено сжатие видео
     (qualityLimitationReason: bandwidth — интернет, cpu — компьютер перегружен), путь (напрямую / через посредника), тип сети, свёрнута ли вкладка.
     Ученик шлёт свои цифры преподавателю ({t: "net", n}); преподаватель сводит обе стороны в диагноз — чья сторона и что сделать:
     подсказка всплывает на 9 с (одна причина — не чаще раза в 3 мин), цифры обеих сторон и диагноз — в окошке качества (SD/HD);
     в «чёрный ящик» урока (box.js → «слух» на Mac) — ev "net" раз в 30 с и при смене диагноза, ev "drop" при обрыве (что было перед ним),
     ev "drop_s" — что было у ученика перед обрывом (он присылает после перезвона: был ли офлайн, сменилась ли сеть).
     ev "rx_gap" {ms} (19.12) — у ученика 2–4 с не было пакетов, но связь вернулась без перезвона.
     Ученику — только своя подсказка на его языке (слабый интернет на отправку, устройство перегружено). Само снижение качества — как раньше (adaptOne). */
  const NT = {
    uk: { qS: "Учень", qMe: "Ви", up: "↑", dn: "↓", relay: "через посередника", bg: "вкладку згорнуто",
      "w_s:gone": "від учня 15+ с нічого не приходить — у нього пропадає інтернет", "w_s:up": "інтернет учня погано відправляє", "w_s:net": "слабка мережа в учня",
      "w_s:cpu": "пристрій учня перевантажений", "w_s:bg": "в учня згорнуто вкладку уроку", "w_t:up": "ваш інтернет погано відправляє", "w_t:cpu": "ваш комп'ютер перевантажений",
      "w_both": "погано в обидва боки", "w_rtt": "велика затримка",
      "tip_s:gone": "🩺 Від учня нічого не приходить — у нього пропадає інтернет. Якщо не повернеться за пів хвилини — хай перезайде за посиланням.",
      "tip_s:up": "🩺 Слабкий інтернет у учня (відправлення). Попросіть: ближче до Wi‑Fi або мобільний інтернет, закрити інші вкладки й завантаження. Якість уже знижено автоматично.",
      "tip_s:net": "🩺 Слабка мережа в учня. Попросіть: ближче до роутера або інша мережа; закрити інші вкладки й відео.",
      "tip_s:cpu": "🩺 Пристрій учня перевантажений — хай закриє інші програми й вкладки.",
      "tip_s:bg": "🩺 В учня згорнуто вкладку уроку — відео в нього гальмує. Хай повернеться на вкладку.",
      "tip_t:up": "🩺 Ваш інтернет погано відправляє. Зупиніть завантаження й синхронізацію (iCloud, Dropbox), ближче до роутера або кабель.",
      "tip_t:cpu": "🩺 Ваш Mac перевантажений — відео стискається гірше. Закрийте зайві програми й вкладки (Музика, месенджери).",
      "tip_both": "🩺 Погано в обидва боки — ймовірно, інтернет в одного з вас. Спробуйте «Економ».",
      "tip_rtt": "🩺 Велика затримка зв'язку. Якщо заважає — «Економ» або перезайти.",
      "my_up": "🩺 Твій інтернет погано відправляє: підійди ближче до Wi‑Fi або увімкни мобільний інтернет, закрий інші вкладки.",
      "my_cpu": "🩺 Пристрій перевантажений — закрий інші програми й вкладки." },
    ru: { qS: "Ученик", qMe: "Вы", up: "↑", dn: "↓", relay: "через посредника", bg: "вкладка свёрнута",
      "w_s:gone": "от ученика 15+ с ничего не приходит — у него пропадает интернет", "w_s:up": "интернет ученика плохо отправляет", "w_s:net": "слабая сеть у ученика",
      "w_s:cpu": "устройство ученика перегружено", "w_s:bg": "у ученика свёрнута вкладка урока", "w_t:up": "ваш интернет плохо отправляет", "w_t:cpu": "ваш компьютер перегружен",
      "w_both": "плохо в обе стороны", "w_rtt": "большая задержка",
      "tip_s:gone": "🩺 От ученика ничего не приходит — у него пропадает интернет. Если не вернётся за полминуты — пусть перезайдёт по ссылке.",
      "tip_s:up": "🩺 Слабый интернет у ученика (отправка). Попросите: ближе к Wi‑Fi или мобильный интернет, закрыть другие вкладки и загрузки. Качество уже снижено автоматически.",
      "tip_s:net": "🩺 Слабая сеть у ученика. Попросите: ближе к роутеру или другая сеть; закрыть другие вкладки и видео.",
      "tip_s:cpu": "🩺 Устройство ученика перегружено — пусть закроет другие программы и вкладки.",
      "tip_s:bg": "🩺 У ученика свёрнута вкладка урока — видео у него тормозит. Пусть вернётся на вкладку.",
      "tip_t:up": "🩺 Ваш интернет плохо отправляет. Остановите загрузки и синхронизацию (iCloud, Dropbox), ближе к роутеру или кабель.",
      "tip_t:cpu": "🩺 Ваш Mac перегружен — видео сжимается хуже. Закройте лишние программы и вкладки (Музыка, мессенджеры).",
      "tip_both": "🩺 Плохо в обе стороны — вероятно, интернет у одного из вас. Попробуйте «Эконом».",
      "tip_rtt": "🩺 Большая задержка связи. Если мешает — «Эконом» или перезайти.",
      "my_up": "🩺 Твой интернет плохо отправляет: подойди ближе к Wi‑Fi или включи мобильный интернет, закрой другие вкладки.",
      "my_cpu": "🩺 Устройство перегружено — закрой другие программы и вкладки." } };
  const nt = k => (NT[lang()] || NT.uk)[k] || k;
  const NM = { prev: null, me: null, peer: null, peerAt: 0, why: [], whyN: {}, logAt: 0, logWhy: "", tipAt: {}, drop: null, netEv: null };
  const NK = { r: 1, li: 1, lo: 1, ki: 1, ko: 1, ab: 1, j: 1, fz: 1, cc: 1, lv: 1, dl: 1, p: 1, h: 1, off: 1 };
  function netClean(n) {                                             // от ученика — только известные поля, числа и короткие строки
    if (!n || typeof n !== "object") return null; const o = {};
    for (const k in NK) if (typeof n[k] === "number" && isFinite(n[k])) o[k] = Math.max(-1, Math.min(1e6, Math.round(n[k] * 100) / 100));
    ["q", "et", "ty", "pr"].forEach(k => { if (typeof n[k] === "string") o[k] = n[k].slice(0, 12) }); return o;
  }
  async function netSnap(c) {
    const pc = c && c.peerConnection; if (!pc || !okState(pc)) return null;
    let r; try { r = await pc.getStats() } catch (e) { return null }
    let selId = "", pair = null, rtt = 0, rl = 0, ps = 0, hasRI = false, recv = 0, lost = 0, bIn = 0, bOut = 0, jit = 0, fz = 0, conc = 0, tot = 0, qlr = ""; const cands = {}, outP = {};
    r.forEach(x => {
      if (x.type === "transport" && x.selectedCandidatePairId) selId = x.selectedCandidatePairId;
      if (x.type === "local-candidate" || x.type === "remote-candidate") cands[x.id] = x;
      if (x.type === "remote-inbound-rtp") { hasRI = true; rl += Math.max(0, x.packetsLost || 0); if (x.localId) outP[x.localId] = 1; if (x.roundTripTime) rtt = Math.max(rtt, x.roundTripTime) }
      if (x.type === "inbound-rtp") { recv += x.packetsReceived || 0; lost += Math.max(0, x.packetsLost || 0); bIn += x.bytesReceived || 0;
        if ((x.kind || x.mediaType) === "audio") { jit = Math.max(jit, x.jitter || 0); conc += x.concealedSamples || 0; tot += x.totalSamplesReceived || 0 } else fz += x.freezeCount || 0 }
      if (x.type === "outbound-rtp") { bOut += x.bytesSent || 0; if ((x.kind || x.mediaType) === "video" && x.qualityLimitationReason && x.qualityLimitationReason !== "none") qlr = x.qualityLimitationReason } });
    r.forEach(x => { if (x.type === "candidate-pair" && ((selId && x.id === selId) || (!selId && x.nominated && x.state === "succeeded"))) pair = x;
      if (x.type === "outbound-rtp" && outP[x.id]) ps += x.packetsSent || 0 });
    const now = Date.now(), p = NM.prev && NM.prev.cid === c.connectionId ? NM.prev : null;
    NM.prev = { cid: c.connectionId, at: now, recv, lost, bIn, bOut, fz, conc, tot, rl, ps };
    /* 18.12 (контроль связи 17.12): потери у собеседника — по пакетам за 5 с (Δ потерянных / Δ отправленных, звук и видео вместе), а не максимум fractionLost
       по потокам: тот «скакал» на потоке с горсткой пакетов — 34 из 71 замеров «потерь ≥ 8 %» были ровно 50 %, у ученика при этом без зависаний и додуманного звука. */
    const dps = p ? ps - (p.ps || 0) : 0, fl = !hasRI || dps < 50 ? -1 : Math.min(1, Math.max(0, rl - (p.rl || 0)) / dps);
    if (!p || now - p.at < 1000) return null;                        // первый замер звонка — только отсчёт
    const dt = (now - p.at) / 1000, dr = recv - p.recv, dl = lost - p.lost;
    const n = { r: Math.round(1000 * ((pair && pair.currentRoundTripTime) || rtt || 0)), li: dl > 0 ? Math.round(100 * dl / (dl + Math.max(dr, 0))) : 0, lo: fl < 0 ? -1 : Math.round(100 * fl),
      ki: Math.max(0, Math.round((bIn - p.bIn) * 8 / dt / 1000)), ko: Math.max(0, Math.round((bOut - p.bOut) * 8 / dt / 1000)),
      ab: pair && pair.availableOutgoingBitrate ? Math.round(pair.availableOutgoingBitrate / 1000) : 0, j: Math.round(jit * 1000), fz: Math.max(0, fz - p.fz),
      cc: tot - p.tot > 0 ? Math.round(100 * Math.max(0, conc - p.conc) / (tot - p.tot)) : 0, q: qlr, lv: lvOf(c) };
    if (pair) { const lc = cands[pair.localCandidateId] || {}, rc = cands[pair.remoteCandidateId] || {}; if (lc.candidateType === "relay" || rc.candidateType === "relay") n.p = 1;
      if (lc.candidateType === "relay" && lc.relayProtocol) n.pr = String(lc.relayProtocol) }   // 18.12: до посредника — udp / tcp / tls
    try { const nc = navigator.connection; if (nc) { if (nc.effectiveType) n.et = nc.effectiveType; if (nc.type) n.ty = nc.type; if (nc.downlink) n.dl = nc.downlink } } catch (e) { }
    if (document.visibilityState === "hidden") n.h = 1; if (!navigator.onLine) n.off = 1;
    return n;
  }
  const slowNet = n => !!n && (/(^|-)(2g|3g)$/.test(n.et || "") || (n.dl > 0 && n.dl < 1));
  function netWhy(me, s, sAge) {                                     // у преподавателя: чья сторона виновата
    const w = []; if (!me) return w;
    if (sAge > 15) w.push("s:gone");
    /* 18.12: «ваш интернет» по потерям — только если у ученика это видно (додуманный звук > 5 %, зависания видео) или замеров ученика нет */
    const tLo = me.lo > 8 && (!s || s.cc > 5 || s.fz > 0);
    const sUp = me.li > 8 || (s && s.lo > 8) || (s && s.ab > 0 && s.ab < 250 && s.lv >= 2), tUp = tLo || (s && s.li > 8) || (me.ab > 0 && me.ab < 250 && me.lv >= 2);
    if (sUp && tUp) w.push(slowNet(s) ? "s:net" : slowNet(me) ? "t:up" : "both");
    else if (sUp) w.push(slowNet(s) ? "s:net" : "s:up");
    else if (tUp) w.push("t:up");
    else if (slowNet(s)) w.push("s:net");
    if (me.q === "cpu") w.push("t:cpu");
    if (s && s.q === "cpu") w.push("s:cpu");
    if (s && s.h) w.push("s:bg");
    if (!w.length && Math.max(me.r, (s && s.r) || 0) > 600) w.push("rtt");
    return w;
  }
  function tip(k, txt) {                                             // подсказка — после двух замеров подряд (10 с) и не чаще раза в 3 мин на одну причину
    const now = Date.now(); if (now - (NM.tipAt[k] || 0) < 180000) return; NM.tipAt[k] = now; toast(txt, 9000); mlog("🩺 " + k);
  }
  const boxEv = o => { try { if (window.sdBox && S.role === "t") window.sdBox.ev(Object.assign({ t: Date.now() }, o)) } catch (e) { } };   // ev сам проверяет: включено, «слух» отвечает
  /* 17.12 (просьба преподавателя): 🐞 сбои на уроке у обеих сторон → журнал урока (ev "bug"; у ученика — по каналу звонка, {t: "bug"}).
     Источники: страница урока в рамке (play.js bugRep → window.sdMeetBug) и сам видеоурок (ошибки скриптов meet.html). Не больше 60 за звонок. */
  const BUGN = { n: 0, seen: new Set() };
  function bugClean(d, side) {
    const o = { ev: "bug", side, t: +d.t || Date.now() }; if (!d || typeof d !== "object") return o;
    ["k", "m", "src", "ln", "ex", "page", "vw", "ua"].forEach(k => { if (d[k] != null) o[k] = String(d[k]).slice(0, k === "m" ? 200 : 160) });
    if (d.pv != null) o.pv = +d.pv || 0; return o;
  }
  window.sdMeetBug = d => { try {
    if (!d || typeof d !== "object" || BUGN.n >= 60) return; BUGN.n++;
    d = JSON.parse(JSON.stringify(d));                                // объект из рамки урока (другое окно) — в обычный, иначе канал звонка его не упакует
    if (S.role === "t") boxEv(bugClean(d, "t")); else if (S.role === "s" && S.verified) send({ t: "bug", d: bugClean(d, "s") });
  } catch (e) { } };
  addEventListener("error", e => { try {
    const x = e.target, k = x && x !== window && x.tagName ? "load|" + (x.src || x.href || "") : "js|" + e.message + "|" + e.lineno;
    if (BUGN.seen.has(k) || BUGN.seen.size > 30) return; BUGN.seen.add(k);
    window.sdMeetBug(x && x !== window && x.tagName ? { k: "load", m: x.tagName.toLowerCase(), src: String(x.src || x.href || "").replace(/^https?:\/\/[^/]+/, ""), page: "meet" }
      : { k: "js", m: String(e.message || ""), src: String(e.filename || "").replace(/^https?:\/\/[^/]+/, ""), ln: (e.lineno || 0) + ":" + (e.colno || 0), page: "meet", vw: innerWidth + "x" + innerHeight });
  } catch (er) { } }, true);
  window.sdMeetNet = NM;                                             // для проверки
  async function netTick() {
    if (S.ended || !S.live || !S.call) return;
    const n = await netSnap(S.call); if (!n || !S.live) return; NM.me = n;
    NM.ccH = (NM.ccH || []).concat([[n.cc, NM.peer && NM.peerAt && Date.now() - NM.peerAt < 15000 ? NM.peer.cc : -1]]).slice(-3);
    if (S.role === "s") {
      if (!S.verified) return;
      send({ t: "net", n });
      if (NM.drop) { send({ t: "netd", d: NM.drop }); NM.drop = null }
      const mine = (n.lo > 8 || (n.ab > 0 && n.ab < 250 && n.lv >= 2) || slowNet(n)) ? "my_up" : n.q === "cpu" ? "my_cpu" : "";
      NM.whyN = mine ? { [mine]: (NM.whyN[mine] || 0) + 1 } : {};
      if (mine && NM.whyN[mine] >= 2) tip(mine, nt(mine));
      return;
    }
    const sAge = NM.peerAt ? (Date.now() - NM.peerAt) / 1000 : (Date.now() - (S.liveAt || 0)) / 1000 > 30 ? 99 : 0;
    const s = sAge <= 15 ? NM.peer : null, why = netWhy(n, s, NM.peerAt ? sAge : 0);
    NM.hist = (NM.hist || []).concat([why]).slice(-3); NM.why = why;     // подсказка — если причина была в 2 из 3 последних замеров (15 с): потери скачут
    why.forEach(k => { if (NM.hist.filter(w => w.includes(k)).length >= 2) tip(k, nt("tip_" + k)) });
    const key = why.join(","), now = Date.now();
    if (!NM.peerAt && now - (S.liveAt || 0) < 25000) return;        // первые секунды звонка: ждём замеров ученика (старая страница ученика их не шлёт — тогда пишем без них)
    if (now - NM.logAt >= 30000 || key !== NM.logWhy) { NM.logAt = now; NM.logWhy = key; boxEv({ ev: "net", me: n, s, sa: Math.round(sAge), why }) }
  }
  setInterval(netTick, 5000);
  /* 18.12 (контроль связи 17.12: 17 обрывов, ни у одного нет причины в журнале): в ev "drop" / "drop_s" — что сработало (cause: close / error —
     PeerJS закрыл звонок, ice_failed / ice_closed / ice_disc7 — браузер объявил путь мёртвым, rx — 2 с нет пакетов (ученик), nolink15, net_chg…, bye…, cam),
     ice — состояние ICE, rxs — сколько секунд перед этим не было входящих пакетов, cch — «додуманный» звук [мой, ученика] в последних замерах. */
  function netLost(why) {                                            // звонок прервался: что было перед этим
    const c = S.call, pc = c && c.peerConnection, st = pc ? (pc.connectionState || pc.iceConnectionState || "") : "";
    const sAge = NM.peerAt ? Math.round((Date.now() - NM.peerAt) / 1000) : -1;
    const x = { cause: why || "", ice: pc ? String(pc.iceConnectionState || "") : "", rxs: c && c._rxAt ? Math.round((Date.now() - c._rxAt) / 100) / 10 : -1, cch: (NM.ccH || []).slice(-3) };
    if (S.role === "t") boxEv(Object.assign({ ev: "drop", st, on: navigator.onLine, sa: sAge, why: NM.why, me: NM.me, s: NM.peer }, x));
    else NM.drop = Object.assign({ at: Date.now(), st, on: navigator.onLine, ev: NM.netEv && Date.now() - NM.netEv.at < 60000 ? NM.netEv : null, me: NM.me }, x);
    NM.prev = null; NM.peerAt = 0; NM.peer = null; NM.whyN = {}; NM.hist = []; NM.ccH = [];
  }
  function netFmt(n) {
    if (!n) return ""; const a = [`${n.r} ${t("qMs")}`];
    if (n.li > 0 || n.lo > 0) a.push(`${nt("dn")}${Math.max(0, n.li)}% ${nt("up")}${Math.max(0, n.lo)}%`);
    a.push(`${nt("dn")}${n.ki} ${nt("up")}${n.ko} ${t("qKb")}`); if (n.et || n.ty) a.push([n.ty, n.et].filter(Boolean).join("/"));
    if (n.p) a.push(nt("relay")); if (n.h) a.push(nt("bg")); if (n.q === "cpu") a.push("CPU"); return a.join(" · ");
  }

  /* ---------- ⏱ часы урока мелом (07.12, по просьбе преподавателя) ----------
     Под видео — электронные часы, нарисованные мелом: чистое время урока — только пока собеседники на связи (у ученика — после проверки преподавателя).
     Вышел и вернулся, перезагрузил страницу, оборвалась связь — время на паузе и потом копится дальше. За 5 минут до конца урока минуты красные,
     в конце — салют (один раз). Длительность — из расписания комнаты (Code.gs v20, поле m), иначе 60 минут.
     Хранение — localStorage sd_meet_clk_<код> {id, ms, last, lm, fw}. Новый отсчёт: «Завершить урок», перерыв дольше CLK_GAP,
     у преподавателя — двойной щелчок по часам. Главный — преподаватель: раз в 5 с шлёт {t: "clk", id, ms, lm, fw};
     ученик берёт его урок (id), а в том же уроке оба берут большее из двух времён. */
  Object.assign(T.uk, { clk: "Чистий час уроку — лише поки ви на зв'язку", clkLeft: "До кінця: {m} хв", clkOver: "Час уроку минув",
    clkPause: "Пауза: зараз немає зв'язку", clkHint: "Двічі клацніть — почати відлік заново", clkReset: "Почати відлік часу уроку з нуля?", clkDone: "🎆 {m} хв уроку!" });
  Object.assign(T.ru, { clk: "Чистое время урока — только пока вы на связи", clkLeft: "До конца: {m} мин", clkOver: "Время урока вышло",
    clkPause: "Пауза: сейчас нет связи", clkHint: "Дважды щёлкните — начать отсчёт заново", clkReset: "Начать отсчёт времени урока с нуля?", clkDone: "🎆 {m} мин урока!" });
  const CLK_GAP = 30 * 60e3, CLK_RED = 5 * 60;
  const clkKey = () => "sd_meet_clk_" + S.code;
  let CK = null, ckPrev = 0, ckSent = 0, ckSaved = 0, ckShown = "";
  try { for (let i = localStorage.length - 1; i >= 0; i--) { const k = localStorage.key(i);      // старые уроки (дольше 2 дней) — убрать
    if (k && k.startsWith("sd_meet_clk_") && Date.now() - (jp(localStorage.getItem(k), {}).last || 0) > 2 * 864e5) localStorage.removeItem(k) } } catch (e) { }
  const clkNew = () => ({ code: S.code, id: S.role === "t" ? newCode() : "", ms: 0, last: 0, lm: 60, fw: false });
  function clkLoad() {
    if (CK && CK.code === S.code) return CK;
    const o = jp(LS(clkKey()), null);
    CK = o && o.id && Date.now() - (o.last || 0) < CLK_GAP ? { code: S.code, id: String(o.id), ms: +o.ms || 0, last: +o.last || 0, lm: +o.lm || 60, fw: !!o.fw } : clkNew();
    return CK;
  }
  function clkSave() { if (CK && S.code) { ckSaved = Date.now(); LS(clkKey(), JSON.stringify({ id: CK.id, ms: Math.round(CK.ms), last: CK.last, lm: CK.lm, fw: CK.fw ? 1 : 0 })) } }
  function clkClear() { if (S.code) LS(clkKey(), null); CK = null; ckPrev = 0; ckShown = "" }
  function clkLm() { const r = roomOf(S.code); return r && +r.m >= 10 ? +r.m : 60 }
  const onAir = () => !!S.code && !S.ended && (S.role === "t" ? !!(S.live || (S.B && S.B.live)) : !!(S.live && S.verified));
  const clkMsg = () => ({ t: "clk", id: CK.id, ms: Math.round(CK.ms), lm: CK.lm, fw: CK.fw ? 1 : 0 });
  function clkSend() { if (CK && CK.id && CK.code === S.code) { ckSent = Date.now(); send(clkMsg()) } }
  function clkRecv(m) {
    if (!S.code) return; const c = clkLoad(), id = String(m.id || "").slice(0, 16), ms = +m.ms;
    if (!/^[a-z0-9]{4,16}$/.test(id) || !isFinite(ms) || ms < 0 || ms > 12 * 3600e3) return;
    if (S.role === "s") {                                              // ученик: урок — как у преподавателя
      if (id !== c.id) { c.id = id; c.ms = ms; c.fw = !!m.fw } else if (ms > c.ms) c.ms = ms;
      if (+m.lm >= 10 && +m.lm <= 240) c.lm = +m.lm;
      if (!c.last) c.last = Date.now(); clkSave();
    } else if (id === c.id && ms > c.ms && ms - c.ms < 10 * 60e3) { c.ms = ms; clkSave() }    // преподаватель: тот же урок у ученика ушёл чуть вперёд
    clkDraw();
  }
  function clkTick() {
    if (!S.code || !$(".mt-clk")) { ckPrev = 0; return }
    const c = clkLoad(), now = Date.now(), on = onAir();
    if (on) {
      if (!ckPrev && c.last && now - c.last > CLK_GAP) { CK = clkNew(); return clkTick() }   // долгий перерыв в той же вкладке — новый урок
      if (!c.id && S.role === "t") c.id = newCode();
      if (ckPrev) c.ms += Math.min(now - ckPrev, 90e3);                // вкладка в фоне тикает реже — время всё равно идёт; сон компьютера — не больше 1,5 мин
      ckPrev = now; c.last = now; if (S.role === "t") c.lm = clkLm();
      if (now - ckSaved > 1000) clkSave();
      if (S.role === "t" && now - ckSent > 5000) clkSend();
      if (!c.fw && c.ms >= c.lm * 60e3) { c.fw = true; clkSave(); if (S.role === "t") clkSend(); fireworks(c.lm) }
    } else if (ckPrev) { ckPrev = 0; clkSave() }
    clkDraw();
  }
  setInterval(clkTick, 250);
  /* ⏰ 12.12 (просьба преподавателя): вместо электронных цифр — настольный будильник, нарисованный мелками, в верхнем углу видео преподавателя.
     На круглом циферблате — только минуты (60 делений, 15 / 30 / 45 / 60); цветной сектор — сколько минут урока ОСТАЛОСЬ, он тает в реальном времени
     (край сектора ползёт к 12, как у «Time Timer»). За 5 минут до конца сектор красный, после конца — стрелка мигает. Нажатие — подсказка «осталось / прошло»;
     у преподавателя двойной щелчок — начать отсчёт заново (как раньше). Счёт времени, хранение и синхронизация — прежние (выше). */
  Object.assign(T.uk, { clkTap: (l, p) => `Лишилось ${l} хв · минуло ${p}` }); Object.assign(T.ru, { clkTap: (l, p) => `Осталось ${l} мин · прошло ${p}` });
  function crayLine(pts, R, a) { let d = ""; pts.forEach((p, i) => { d += (i ? " L" : "M") + (p[0] + (R() - .5) * a).toFixed(2) + " " + (p[1] + (R() - .5) * a).toFixed(2) }); return d }
  function crayCirc(cx, cy, r, R, a, n) { const pts = []; const ph = R() * 6.28; for (let i = 0; i <= n + 3; i++) { const t = i / n * 6.2832 + ph, rr = r + Math.sin(t * 3 + ph) * a * .6; pts.push([cx + Math.cos(t) * rr, cy + Math.sin(t) * rr]) } return crayLine(pts, R, a * .7) }
  function clkSvg() {                                                   // viewBox 0 0 100 112: колокольчики, молоточек, корпус, ножки; циферблат 0–60 минут
    const R = rnd(2024), CX = 50, CY = 60, RB = 38;
    let ticks = ""; for (let m = 0; m < 60; m++) { const t = m / 60 * 6.2832 - 1.5708, big = m % 5 === 0, r1 = big ? 27.5 : 30.5, r2 = 33;
      ticks += `<path d="${crayLine([[CX + Math.cos(t) * r1, CY + Math.sin(t) * r1], [CX + Math.cos(t) * r2, CY + Math.sin(t) * r2]], R, .5)}" stroke-width="${big ? 2.1 : 1.05}" opacity="${big ? .9 : .55}"/>` }
    const num = [[60, 0], [15, 1], [30, 2], [45, 3]].map(([n, k]) => { const t = k / 4 * 6.2832 - 1.5708, r = 20; return `<text x="${(CX + Math.cos(t) * r).toFixed(1)}" y="${(CY + Math.sin(t) * r + 3.6).toFixed(1)}">${n}</text>` }).join("");
    const bellF = (x, rot) => `<path transform="rotate(${rot} ${x} 22)" d="M${x - 12} 26 Q${x - 11} 9 ${x} 8 Q${x + 11} 9 ${x + 12} 26 Z" class="bl"/>`;
    const bell = (x, rot) => `<path transform="rotate(${rot} ${x} 22)" d="${crayLine([[x - 12, 26], [x - 11, 14], [x - 5, 8.5], [x, 8], [x + 5, 8.5], [x + 11, 14], [x + 12, 26], [x - 12, 26]], R, .9)}" class="ol" stroke-width="2.2"/>`;
    return `<svg viewBox="-2 -2 104 116" aria-hidden="true" focusable="false"><defs>
      <filter id="mt-cray" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="5" result="n"/>
        <feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" xChannelSelector="R" yChannelSelector="G" result="d"/><feTurbulence type="fractalNoise" baseFrequency="1.7" numOctaves="1" seed="11" result="g"/>
        <feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -1.1 0 0 0 1.5" result="ga"/><feComposite in="d" in2="ga" operator="in"/></filter>
      <pattern id="mt-hatch" width="3.2" height="3.2" patternUnits="userSpaceOnUse" patternTransform="rotate(38)"><rect width="3.2" height="3.2" class="hb"/><line x1="0" y1="0" x2="0" y2="3.2" class="hl"/></pattern></defs>
      <g stroke="none">${bellF(24, -24)}${bellF(76, 24)}<circle cx="${CX}" cy="${CY}" r="${RB}" class="bd"/><circle cx="${CX}" cy="${CY}" r="34.5" class="fc"/><path class="sec0" d=""/></g>
      <g filter="url(#mt-cray)" fill="none" stroke-linecap="round" stroke-linejoin="round">
        ${bell(24, -24)}${bell(76, 24)}
        <path d="${crayLine([[38, 16], [50, 12.5], [62, 16]], R, .6)}" class="ol" stroke-width="2.2"/><path d="${crayLine([[50, 12.5], [50, 21]], R, .4)}" class="ol" stroke-width="2.4"/>
        <path d="${crayLine([[31, 92], [24, 106]], R, .6)}" class="ol" stroke-width="3.4"/><path d="${crayLine([[69, 92], [76, 106]], R, .6)}" class="ol" stroke-width="3.4"/>
        <path d="${crayCirc(CX, CY, RB, R, 1.3, 40)}" class="ol" stroke-width="3"/>
        <path d="${crayCirc(CX, CY, 34.5, R, .8, 36)}" class="ol2" stroke-width="1.2"/>
        <path class="sec" d=""/><path class="sec2" d=""/>
        <g class="tk">${ticks}</g><g class="nm">${num}</g>
        <path class="hd" d="M${CX} ${CY} L${CX} ${CY - 31}" stroke-width="2.6"/><circle cx="${CX}" cy="${CY}" r="2.8" class="kn"/>
      </g></svg><span class="mt-clkb" hidden></span>`;
  }
  const secPath = (f, r) => {                                           // 12.12: сектор от стрелки ПО часовой стрелке до 12 — тает по часовой (край ползёт вправо от 12)
    const CX = 50, CY = 60; if (f <= 0) return ""; if (f >= .9999) return `M${CX} ${CY - r} A${r} ${r} 0 1 1 ${CX - .01} ${CY - r} Z`;
    const t = (1 - f) * 6.2832 - 1.5708, x = CX + Math.cos(t) * r, y = CY + Math.sin(t) * r; return `M${CX} ${CY} L${x.toFixed(2)} ${y.toFixed(2)} A${r} ${r} 0 ${f > .5 ? 1 : 0} 1 ${CX} ${CY - r} Z` };
  function clkHome() {                                                  // видео преподавателя: у преподавателя — своё окно, у ученика — окно собеседника
    const d = $(".mt-dock"); if (!d) return null; const tb = $(S.role === "t" ? ".mt-me" : ".mt-them", d);
    return tb && tb.offsetWidth > 40 && getComputedStyle(tb).display !== "none" ? tb : $(".mt-rem", d);
  }
  function clkDraw() {
    const el = $(".mt-clk"); if (!el) return; const c = CK || clkLoad(), on = onAir();
    const home = clkHome(); if (home && el.parentElement !== home) home.appendChild(el);
    el.classList.toggle("sm", !!home && home.offsetWidth < 150); el.classList.toggle("nn", !!home && home.offsetWidth < 236);   // маленькие часы — без цифр
    const sec = c.ms / 1000, s = Math.floor(sec), lim = c.lm * 60, left = Math.max(0, lim - sec), red = s >= lim - CLK_RED, over = s >= lim;
    const f = Math.min(1, left / 3600), key = [Math.floor(f * 2000), on, red, over, c.lm, lang()].join("|");
    if (key !== ckShown) { ckShown = key;
      ["sec", "sec0", "sec2"].forEach(k => el.querySelector("." + k).setAttribute("d", secPath(f, 33.6)));
      const t = (1 - f) * 360; el.querySelector(".hd").setAttribute("transform", `rotate(${t.toFixed(2)} 50 60)`);
      el.classList.toggle("on", on); el.classList.toggle("red", red && !over); el.classList.toggle("over", over);
      const lm = Math.ceil(left / 60), pm = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`, tip = [t_("clk"), on ? (over ? t_("clkOver") : t_("clkLeft").replace("{m}", lm)) : t_("clkPause")];
      if (S.role === "t") tip.push(t_("clkHint")); el.title = tip.join("\n"); el.setAttribute("aria-label", `${pm} · ${tip[1]}`);
      const bb = el.querySelector(".mt-clkb"); if (!bb.hidden) bb.textContent = over ? t_("clkOver") : t_("clkTap")(lm, pm);
    }
  }
  const t_ = k => t(k);
  function clkMake(d) {                                                 // в верхнем углу видео преподавателя
    const el = document.createElement("div"); el.className = "mt-clk"; el.setAttribute("role", "timer"); el.innerHTML = clkSvg();
    (clkHome() || d.querySelector(".mt-rem")).appendChild(el); ckShown = ""; clkDraw();
    let bT = 0; el.addEventListener("pointerdown", e => e.stopPropagation());       // не тащить окно и не показывать кнопки
    el.addEventListener("click", e => { e.stopPropagation(); const bb = el.querySelector(".mt-clkb"); bb.hidden = !bb.hidden; ckShown = ""; clkDraw(); clearTimeout(bT); if (!bb.hidden) bT = setTimeout(() => { bb.hidden = true }, 3500) });
    el.addEventListener("dblclick", e => { e.stopPropagation(); if (S.role !== "t" || !confirm(t("clkReset"))) return; clkClear(); CK = clkNew(); CK.lm = clkLm(); CK.last = Date.now(); clkSave(); clkSend(); clkDraw() });
  }
  /* салют мелом: ракеты снизу, вспышки цветами разделов сайта (видны и на светлом фоне); ~6 с, поверх сайта, не мешает щёлкать */
  function fireworks(min) {
    const el = $(".mt-clk"); if (el) { el.classList.remove("boom"); void el.offsetWidth; el.classList.add("boom") }
    toast(t("clkDone").replace("{m}", min));
    if ($(".mt-fw")) return; const cv = document.createElement("canvas"); cv.className = "mt-fw"; document.body.appendChild(cv);
    const dpr = Math.min(2, devicePixelRatio || 1), W = innerWidth, H = innerHeight; cv.width = W * dpr; cv.height = H * dpr;
    const g = cv.getContext("2d"); g.scale(dpr, dpr); g.lineCap = "round";
    const COL = ["#F2A900", "#0E9F78", "#0B8FD0", "#E8641B", "#DC3F5B", "#7357F6", "#E0457B"], K = Math.max(.6, Math.min(1.3, Math.min(W, H) / 700));
    const calm = matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches, N = calm ? 2 : 9;
    const rk = [], pt = []; for (let i = 0; i < N; i++) rk.push({ at: i * 430 + Math.random() * 220, x: W * (.12 + .76 * Math.random()), ty: H * (.12 + .34 * Math.random()), c: COL[i % COL.length], c2: COL[(i + 3) % COL.length] });
    const t0 = performance.now(); let last = t0;
    const step = now => {
      const dt = Math.min(.05, (now - last) / 1000), el_ = now - t0; last = now; g.clearRect(0, 0, W, H);
      rk.forEach(r => { if (r.done || el_ < r.at) return; const k = Math.min(1, (el_ - r.at) / 750), y = H + 10 - (H + 10 - r.ty) * (1 - Math.pow(1 - k, 2.2));
        g.globalAlpha = .9; g.strokeStyle = r.c; g.lineWidth = 2.8; g.beginPath(); g.moveTo(r.x + (Math.random() - .5), y + 26 * K); g.lineTo(r.x, y); g.stroke();
        if (k >= 1) { r.done = true; const n = Math.round((calm ? 30 : 64) * (.85 + Math.random() * .3)), sp = (170 + Math.random() * 130) * K;
          for (let j = 0; j < n; j++) { const a = j / n * Math.PI * 2 + Math.random() * .2, v = sp * (.55 + Math.random() * .5);
            pt.push({ x: r.x, y: r.ty, vx: Math.cos(a) * v, vy: Math.sin(a) * v, c: Math.random() < .3 ? r.c2 : r.c, life: 1, dec: .5 + Math.random() * .35 }) } } });
      for (let i = pt.length - 1; i >= 0; i--) { const p = pt[i]; p.vy += 170 * K * dt; const f = Math.pow(.985, dt * 60); p.vx *= f; p.vy *= f;
        p.x += p.vx * dt; p.y += p.vy * dt; p.life -= p.dec * dt; if (p.life <= 0) { pt.splice(i, 1); continue }
        g.globalAlpha = Math.min(1, p.life * 1.4); g.strokeStyle = p.c; g.lineWidth = 3.2; g.beginPath();
        g.moveTo(p.x - p.vx * .045 + (Math.random() - .5) * .8, p.y - p.vy * .045 + (Math.random() - .5) * .8); g.lineTo(p.x, p.y); g.stroke();
        if (Math.random() < .3) { g.fillStyle = p.c; g.fillRect(p.x + (Math.random() - .5) * 6, p.y + (Math.random() - .5) * 6, 1.4, 1.4) } }   // меловая пыль
      if (rk.every(r => r.done) && !pt.length) return cv.remove();
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }
  window.sdMeetClock = { get: () => CK && Object.assign({}, CK), air: onAir, boom: m => fireworks(m || 60), set: ms => { clkLoad(); CK.ms = +ms || 0; ckShown = ""; clkDraw() } };   // для проверки

  /* ---------- 🎙 запись голоса ученика к упражнениям на говорение (12.12, HANDOFF §73) ----------
     Только преподаватель и только во время звонка: кнопка «⏺ Записать» у упражнения на говорение (play.js в рамке → window.sdMeetRec).
     Пишется звук ученика (двое учеников — оба, смешанно), без звука преподавателя; ученику пометки нет (12.12: преподаватель предупреждает сам).
     Каждая запись сразу ложится в IndexedDB (sd_meet_rec), в конце звонка всё уходит одним письмом (или несколькими, если больше ~12 МБ)
     через Code.gs v23 {type: "rec"} на почту владельца скрипта; не ушло — остаётся и уходит при следующем открытии Meet, плюс «⬇ Скачать». */
  var REC = { cur: null, mem: [], n: 0, sending: false, state: "", err: "", boot: Date.now() };
  const RT = {
    uk: { rec: "Запис", noSnd: "Звуку учня немає — запис не почато", noRec: "Цей браузер не вміє записувати звук", sOn: "🔴 Викладач записує твій голос — для розбору помилок", stop: "Зупинити запис",
          blk: n => `🎙 Записи голосу учня: ${n}`, send: "Надсилаю на пошту…", sent: "✓ Надіслано вам на пошту", old: "Не надіслано: сервер сайту ще не оновлено (Code.gs v23). Записи збережено на цьому комп'ютері — підуть самі, щойно сервер оновиться.",
          err: "Не надіслано — записи збережено на цьому комп'ютері й підуть, коли відкриєте Meet наступного разу.", retry: "Надіслати ще раз", dl: "⬇ Завантажити файли", saved: n => `🎙 Записано: ${n}` },
    ru: { rec: "Запись", noSnd: "Звука ученика нет — запись не начата", noRec: "Этот браузер не умеет записывать звук", sOn: "🔴 Преподаватель записывает твой голос — для разбора ошибок", stop: "Остановить запись",
          blk: n => `🎙 Записи голоса ученика: ${n}`, send: "Отправляю на почту…", sent: "✓ Отправлено вам на почту", old: "Не отправлено: сервер сайта ещё не обновлён (Code.gs v23). Записи сохранены на этом компьютере — уйдут сами, как только сервер обновится.",
          err: "Не отправлено — записи сохранены на этом компьютере и уйдут, когда откроете Meet в следующий раз.", retry: "Отправить ещё раз", dl: "⬇ Скачать файлы", saved: n => `🎙 Записано: ${n}` } };
  const rt = (k, ...a) => { const v = (RT[lang()] || RT.uk)[k]; return typeof v === "function" ? v(...a) : v };
  const recDb = () => new Promise((ok, no) => { if (!window.indexedDB) return no("idb"); const r = indexedDB.open("sd_meet_rec", 1);
    r.onupgradeneeded = () => r.result.createObjectStore("rec", { keyPath: "id" }); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error) });
  async function recTx(mode, fn) { const db = await recDb(); return new Promise((ok, no) => { const tx = db.transaction("rec", mode), q = fn(tx.objectStore("rec")); let v;
    if (q) q.onsuccess = () => { v = q.result }; tx.oncomplete = () => { db.close(); ok(v) }; tx.onerror = () => { db.close(); no(tx.error) } }) }
  const recPut = r => recTx("readwrite", s => s.put(r)), recDel = id => recTx("readwrite", s => s.delete(id));
  const recAll = async () => { let a = []; try { a = (await recTx("readonly", s => s.getAll())) || [] } catch (e) { } return a.concat(REC.mem) };
  const stuWho = () => { const m = jp(SS("sd_mn_mskey"), null); return (m && m.who) || "" };
  function recStream() {
    const ss = [S.call && S.call.remoteStream, S.B && S.B.live && S.B.call && S.B.call.remoteStream].filter(Boolean);
    const tr = [].concat(...ss.map(s => s.getAudioTracks())).filter(x => x.readyState === "live"); if (!tr.length) return null;
    if (tr.length === 1) return { st: new MediaStream(tr) };
    try { const ac = new (window.AudioContext || window.webkitAudioContext)(), d = ac.createMediaStreamDestination(); tr.forEach(x => ac.createMediaStreamSource(new MediaStream([x])).connect(d)); return { st: d.stream, ac } }
    catch (e) { return { st: new MediaStream([tr[0]]) } }
  }
  const cl = (s, n) => String(s == null ? "" : s).replace(/[\u0000-\u001f]/g, " ").slice(0, n);
  function recStart(o) {
    if (S.role !== "t" || !S.live || S.ended) return false;
    recStop();
    if (!window.MediaRecorder) { toast(rt("noRec")); return false }
    const s = recStream(); if (!s) { toast(rt("noSnd")); return false }
    const mime = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4", "audio/ogg;codecs=opus"].find(m => { try { return MediaRecorder.isTypeSupported(m) } catch (e) { return false } }) || "";
    let mr; try { mr = new MediaRecorder(s.st, mime ? { mimeType: mime, audioBitsPerSecond: 32000 } : undefined) } catch (e) { toast(rt("noRec")); return false }
    const c = { mr, ch: [], ac: s.ac, t0: Date.now(), info: { ex: cl(o && o.ex, 12), name: cl(o && o.name, 80), les: cl(o && o.les, 80), title: cl(o && o.title, 120), page: cl(o && o.page, 160) } };
    mr.ondataavailable = e => { if (e.data && e.data.size) c.ch.push(e.data) };
    mr.onstop = () => recSave(c);
    try { mr.start(1000) } catch (e) { toast(rt("noRec")); return false }
    REC.cur = c; recPill(); return true;
  }
  function recStop() {
    const c = REC.cur; if (!c) return; REC.cur = null;
    try { if (c.mr.state !== "inactive") c.mr.stop(); else recSave(c) } catch (e) { recSave(c) }
    recPill();
  }
  async function recSave(c) {
    if (c.saved) return; c.saved = 1; try { if (c.ac) c.ac.close() } catch (e) { }
    const sec = Math.round((Date.now() - c.t0) / 1000); if (!c.ch.length || sec < 1) return;
    const type = (c.mr.mimeType || "audio/webm").split(";")[0], ext = /mp4/.test(type) ? "m4a" : /ogg/.test(type) ? "ogg" : "webm";
    const r = Object.assign({ id: c.t0.toString(36) + Math.random().toString(36).slice(2, 6), at: c.t0, sec, type, ext, blob: new Blob(c.ch, { type }), who: stuWho(), room: S.code || "" }, c.info);
    try { await recPut(r) } catch (e) { REC.mem.push(r) }
    REC.n++; recPill(); if (REC.after) { REC.after = false; recSendAll() }
  }
  function recFile(r) {
    const d = new Date(r.at), p2 = x => String(x).padStart(2, "0");
    const les = (r.les || "").replace(/_\d{4}-\d{2}-\d{2}$/, ""), nm = (r.name || "").replace(/[^\p{L}\p{N}]+/gu, "-").replace(/^-|-$/g, "").slice(0, 40);
    return [r.who, les, r.ex, nm, `${d.getFullYear()}-${p2(d.getMonth() + 1)}-${p2(d.getDate())}`, `${p2(d.getHours())}-${p2(d.getMinutes())}`].filter(Boolean).join("_").replace(/[^\p{L}\p{N}._-]/gu, "") + "." + r.ext;
  }
  const recB64 = blob => new Promise((ok, no) => { const fr = new FileReader(); fr.onload = () => ok(String(fr.result).split(",")[1] || ""); fr.onerror = () => no(fr.error); fr.readAsDataURL(blob) });
  async function recSendAll(onlyOld) {
    const a = acc(); if (REC.sending || !a || S.role !== "t") return;
    let all = (await recAll()).filter(r => !onlyOld || r.at < REC.boot); if (!all.length) return;
    REC.sending = true; REC.state = "send"; recEnd();
    all.sort((x, y) => x.at - y.at);
    const bt = []; let b = [], sz = 0; all.forEach(r => { if (b.length && sz + r.blob.size > 12e6) { bt.push(b); b = []; sz = 0 } b.push(r); sz += r.blob.size }); if (b.length) bt.push(b);
    let ok = true, err = "";
    for (let i = 0; i < bt.length; i++) {
      let items; try { items = await Promise.all(bt[i].map(async r => ({ file: recFile(r), mime: r.type, b64: await recB64(r.blob), ex: r.ex, name: r.name, title: r.title, les: r.les, at: r.at, sec: r.sec, who: r.who, room: r.room }))) } catch (e) { ok = false; err = "read"; break }
      let res = null; try { res = await api({ type: "rec", tok: a.tok, part: bt.length > 1 ? `${i + 1}/${bt.length}` : "", items }, 180000) } catch (e) { res = null }
      if (res && res.ok) { for (const r of bt[i]) { try { await recDel(r.id) } catch (e) { } REC.mem = REC.mem.filter(x => x !== r) } }
      else { ok = false; err = (res && res.err) || "net"; break }
    }
    REC.sending = false; REC.state = ok ? "sent" : /^(type|act|unknown|bad|nojson)$/.test(err) || (err !== "net" && err !== "read" && err !== "host") ? "old" : "err"; REC.err = err; recEnd();
  }
  async function recDownload() { const all = await recAll(); all.forEach((r, i) => setTimeout(() => { const x = document.createElement("a"); x.href = URL.createObjectURL(r.blob); x.download = recFile(r);
    document.body.appendChild(x); x.click(); setTimeout(() => { URL.revokeObjectURL(x.href); x.remove() }, 2000) }, i * 400)) }
  function recPill() {                                                  // у преподавателя — «● REC 3.6 · 0:42 ⏹» и число записей
    let p = $(".mt-recpill"); const c = REC.cur;
    if (S.role !== "t" || (!c && !REC.n) || S.ended) { if (p) p.remove(); return }
    if (!p) { p = document.createElement("button"); p.type = "button"; p.className = "mt-recpill"; document.body.appendChild(p); p.onclick = () => { if (REC.cur) recStop() } }
    p.classList.toggle("on", !!c); p.title = c ? rt("stop") : "";
    p.textContent = c ? `● REC ${c.info.ex || ""} · ${Math.floor((Date.now() - c.t0) / 60000)}:${String(Math.floor((Date.now() - c.t0) / 1000) % 60).padStart(2, "0")} ⏹` : rt("saved", REC.n);
  }
  setInterval(() => { if (REC.cur) recPill() }, 1000);
  function recS(on) {                                                   // у ученика — пометка, что его голос записывают
    let p = $(".mt-recs"); if (!on) { if (p) p.remove(); return }
    if (!p) { p = document.createElement("div"); p.className = "mt-recs"; document.body.appendChild(p) } p.textContent = rt("sOn");
  }
  function recBlock() {
    if (S.role !== "t" || (!REC.n && !REC.state)) return "";
    const st = REC.state, msg = st === "send" ? rt("send") : st === "sent" ? rt("sent") : st === "old" ? rt("old") : st === "err" ? rt("err") : "";
    return `<div class="mt-mn mt-recblk"><b>${esc(rt("blk", REC.n))}</b>${msg ? `<p>${esc(msg)}</p>` : ""}${st === "old" || st === "err" ? `<div class="mt-row" style="justify-content:center;gap:8px"><button class="mt-btn" data-a="recretry">${esc(rt("retry"))}</button><button class="mt-btn" data-a="recdl">${esc(rt("dl"))}</button></div>` : ""}</div>`;
  }
  function recEnd() { const e = $(".mt-recblk"); if (e) e.outerHTML = recBlock(); else if (S.ended && S.endMsg && $(".mt-card")) endCard() }
  window.sdMeetRec = {
    can: () => S.role === "t" && !!S.live && !S.ended,
    state: () => ({ on: !!REC.cur, ex: REC.cur ? REC.cur.info.ex : "", page: REC.cur ? REC.cur.info.page : "", sec: REC.cur ? Math.round((Date.now() - REC.cur.t0) / 1000) : 0, n: REC.n }),
    toggle: o => { if (REC.cur && o && REC.cur.info.ex === String(o.ex || "") && REC.cur.info.page === String(o.page || "")) { recStop(); return false } return recStart(o) },
    stop: recStop, send: () => recSendAll(), list: () => recAll()
  };
  setTimeout(() => { if (S.role !== "s") recSendAll(true).catch(() => { }) }, 8000);   // записи прошлых звонков, которые не ушли

  /* ---------- конец урока ---------- */
  function hangup() {
    clkClear();
    if (S.role === "t") { if (REC.cur) { REC.after = true; recStop() } else setTimeout(() => recSendAll(), 300) }   // 🎙 записи ученика — письмом в конце звонка
    send({ t: "bye" }); liveBeat(true);
    const r = S.role === "t" && roomOf(S.code), a = acc();
    if (r && r.exp && a) { api({ type: "meet", act: "del", tok: a.tok, code: S.code }).catch(() => { }); ROOMS = ROOMS.filter(x => x.c !== S.code); return setTimeout(() => over(t("ended"), t("onceGone")), 150) }
    setTimeout(() => over(t("ended")), 150);
  }
  function over(msg, note) {
    HL.clear(); try { hlDraw() } catch (e) { } sideFrame(null);
    S.ended = true; clearTimeout(S.dialT); clearInterval(S.watchT); live(false);
    const c = S.call; S.call = null; if (c) try { c.close() } catch (e) { }
    const d = S.conn; S.conn = null; if (d) try { d.close() } catch (e) { }
    lost2(true); relayStop(); mateOff();
    stopPeer(); if (S.local) S.local.getTracks().forEach(x => x.stop()); S.local = null; wakeOff();
    const sb = $(".mt-sound"); if (sb) sb.remove();
    S.endMsg = msg; S.endNote = note || ""; endCard();
  }
  function endCard(hi) {                                              // карточка «Урок завершено»; у ученика — ещё и «сохранить пометки с урока»
    const msg = S.endMsg, note = S.endNote; if (!msg) return; const pl = $(".mt-savepill"); if (pl) pl.remove();
    const gone = !!note, denied = msg === t("denied");                   // комната удалена / устройство не пустили — назад в урок нельзя
    /* 05.12: учень з акаунтом — помітки, дошка й AI-нотатки з уроку зберігаються в профіль самі, без кнопки (не вдалося — кнопка лишається) */
    const auto = S.role === "s" && acc() && mnUnsaved() && S.mnAuto !== mnInfo().sig;
    const el = card(`<h1><i>${denied ? "!" : "✓"}</i>${esc(msg)}</h1>${note ? `<p class="mt-lead">${esc(note)}</p>` : ""}
      ${mnBlock(hi, auto)}${recBlock()}
      ${gone && S.role === "t" ? `<button class="mt-big" data-a="rooms">${esc(t("myRooms"))}</button>` : gone || denied ? "" : `<button class="mt-big${mnHas() ? " sec" : ""}" data-a="back">${esc(t("back"))}</button>`}
      <div class="mt-row" style="justify-content:center;margin-top:6px"><button class="mt-btn" data-a="close">${esc(t("close"))}</button></div>`);
    el.onclick = e => { const b = e.target.closest("[data-a]"); if (!b) return;
      if (b.dataset.a === "back") { ui.innerHTML = ""; S.live = false; S.mic = true; S.cam = true; S.endMsg = ""; prejoin() }
      else if (b.dataset.a === "rooms") { S.live = false; S.mic = true; S.cam = true; S.endMsg = ""; history.replaceState(null, "", BASE + "meet.html"); home() }
      else if (b.dataset.a === "close") { if (mnUnsaved()) return mnAskClose(); leave() }
      else if (b.dataset.a === "mnsave") mnSave(b, false)
      else if (b.dataset.a === "recretry") recSendAll()
      else if (b.dataset.a === "recdl") recDownload()
      else if (b.dataset.a === "mnlogin") { S.mnLogin = true; loginOpen(); pillUpd() } };
    if (auto) { S.mnAuto = mnInfo().sig; setTimeout(() => mnSave(null, false), 900) }   // пауза: рамка після кінця дзвінка встигає заспокоїтися
  }
  function leave() { S.mnLeave = true; const p = framePath(); location.href = p && okPath(p) ? p : BASE }

  /* ---------- пометки с урока (04.12): ученик после видеоурока сохраняет их — в профиль («Заметки»), если вошёл, иначе файлом на компьютер ----------
     Уроки, где ученик был во время звонка, — sessionStorage sd_meet_les; пометки — localStorage sd_mn:<страница> (их ведёт mn.js в рамке);
     что уже сохранено — отпечаток sd_meet_mnok (число + последняя правка). Закрыть, не сохранив, — сначала вопрос; вкладку — вопрос браузера, остался — карточка. */
  S.les = new Set(jp(SS("sd_meet_les"), []));
  function mnSeen(p) { const m = /^(lessons\/[^/]+\/)part\d+\.html$/.exec((p || "").split(/[?#]/)[0].slice(BASE.length)); if (!m) return; SS("sd_meet_lpg", p.split("#")[0]);
    if (!S.les.has(m[1])) { S.les.add(m[1]); SS("sd_meet_les", JSON.stringify([...S.les])) } }
  function mnInfo() {
    let n = 0, last = 0; try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (!k.startsWith("sd_mn:") || k.includes("|")) continue;
      if (![...S.les].some(l => k.startsWith("sd_mn:" + l))) continue;
      (jp(localStorage.getItem(k), {}).items || []).forEach(it => { if (!it || it.x || !String(it.t || "").trim()) return; n++; last = Math.max(last, it.ed || it.at || 0) }) } } catch (e) { }
    return { n, sig: n + ":" + last };
  }
  const mnHas = () => S.role === "s" && S.endMsg !== t("denied") && S.endMsg !== t("fake") && mnInfo().n > 0;
  const mnUnsaved = () => mnHas() && mnInfo().sig !== SS("sd_meet_mnok");
  function mnBlock(hi, auto) {
    if (!mnHas()) return ""; const n = mnInfo().n, a = acc(), done = !mnUnsaved();
    if (auto && !done) return `<div class="mt-mn${hi ? " hi" : ""}"><b>${esc(t("mnN").replace("{n}", n))}</b><p class="mt-mnwait">${esc(t("mnWait"))}</p></div>`;
    return `<div class="mt-mn${hi ? " hi" : ""}"><b>${esc(t("mnN").replace("{n}", n))}</b>
      ${done ? `<p class="mt-mnok">${esc(t(a ? "mnOkAcc" : "mnOkFile"))}</p>` : `<p>${esc(t(a ? "mnAccHow" : "mnFileHow"))}</p>
      <button class="mt-big" data-a="mnsave">${esc(t(a ? "mnAcc" : "mnFile"))}</button>
      ${a ? "" : `<p class="mt-mnor">${esc(t("mnOr"))} <button class="mt-btn" data-a="mnlogin">${esc(t("mnLogin"))}</button></p>`}`}</div>`;
  }
  async function mnApi() {                                            // window.siteMN рамки; рамка не на уроке — открываем последнюю страницу урока
    const has = () => { const w = fwin(); return w && w.siteMN && w.siteMN.export ? w.siteMN : null };
    if (has()) return has(); const lp = SS("sd_meet_lpg"); if (lp) frameGo(lp);
    for (let i = 0; i < 60; i++) { await new Promise(r => setTimeout(r, 200)); if (has()) return has() } return null;
  }
  function fileOut(txt, les) {                                        // запасной путь: mn.js в рамке ещё старый (без saveFile)
    const b = new Blob([txt], { type: "text/plain;charset=utf-8" }), x = document.createElement("a"); x.href = URL.createObjectURL(b);
    x.download = `${lang() === "ru" ? "Пометки" : "Помітки"} ${(les || "").replace(/^lessons\//, "").replace(/\/$/, "") || "urok"} ${new Date().toISOString().slice(0, 10)}.txt`;
    document.body.appendChild(x); x.click(); setTimeout(() => { URL.revokeObjectURL(x.href); x.remove() }, 1000);
  }
  async function mnSave(btn, close) {
    const lab = btn ? btn.textContent : ""; if (btn) { btn.disabled = true; btn.textContent = t("mnWait") }
    const L_ = [...S.les], sig = mnInfo().sig; let ok = false;
    try { const api = await mnApi();
      if (api && acc()) ok = api.saveProfile ? !!(await Promise.race([api.saveProfile(L_), new Promise(r => setTimeout(() => r(false), 40000))])) : false;   // рамка пішла зі сторінки — не висіти
      else if (api) { if (api.saveFile) await api.saveFile(L_); else { const parts = []; for (const l of L_) parts.push(await api.export(l)); fileOut(parts.join("\n"), L_[0]) } ok = true }
    } catch (e) { ok = false }
    if (!ok) { if (btn) { btn.disabled = false; btn.textContent = lab } else if ($(".mt-card") && S.endMsg) endCard(); return toast(t("mnErr")) }
    SS("sd_meet_mnok", sig); toast(t(acc() ? "mnOkAcc" : "mnOkFile")); pillUpd();
    if (close) return setTimeout(leave, 700);
    if ($(".mt-card")) endCard();
  }
  function mnAskClose() {
    const el = card(`<h1><i>📌</i>${esc(t("mnAsk"))}</h1><p class="mt-lead">${esc(t("mnN").replace("{n}", mnInfo().n))}</p><p>${esc(t(acc() ? "mnAccHow" : "mnFileHow"))}</p>
      <button class="mt-big" data-a="mnsaveclose">${esc(t("mnSaveClose"))}</button>
      <div class="mt-row" style="justify-content:center;margin-top:6px"><button class="mt-btn" data-a="closeany">${esc(t("mnNoClose"))}</button></div>`);
    el.onclick = e => { const b = e.target.closest("[data-a]"); if (!b) return; if (b.dataset.a === "mnsaveclose") mnSave(b, true); else leave() };
  }
  function pillUpd() {                                                // карточку закрыли (вход на сайт) — кнопка внизу, чтобы вернуться к сохранению
    let p = $(".mt-savepill"); const want = S.ended && !!S.endMsg && !$(".mt-back") && mnUnsaved();
    if (!want) { if (p) p.remove(); return } if (p) return;
    p = document.createElement("button"); p.className = "mt-savepill"; p.type = "button"; p.textContent = t("mnPill"); p.onclick = () => { p.remove(); endCard(true) }; document.body.appendChild(p);
  }
  setInterval(pillUpd, 1000);
  addEventListener("beforeunload", e => { if (S.live && !S.ended) { e.preventDefault(); e.returnValue = t("leaveQ"); return t("leaveQ") }
    if (!S.mnLeave && S.ended && mnUnsaved()) { e.preventDefault(); e.returnValue = t("mnAsk"); setTimeout(() => endCard(true), 400); return t("mnAsk") } });   // остался на странице — карточка с сохранением
  addEventListener("pagehide", () => { if (S.live) send({ t: "bye", soft: true }); stopPeer() });

  /* ---------- экран не гаснет во время урока ---------- */
  async function wakeOn() { try { if (navigator.wakeLock && !S.wake && !S.ended) { S.wake = await navigator.wakeLock.request("screen"); S.wake.addEventListener("release", () => S.wake = null) } } catch (e) { } }
  function wakeOff() { try { if (S.wake) S.wake.release() } catch (e) { } S.wake = null }
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && S.local && !S.ended) { wakeOn(); refreshCam(); const v = $(".mt-rem video"); if (v && v.srcObject && v.paused) v.play().catch(() => { }) } });

  /* ---------- сменилась сеть (16.12) ----------
     Ученик перешёл с Wi-Fi на мобильный интернет (или интернет вернулся). Старое соединение с сервером знакомства умерло, но браузер узнаёт
     об этом не скоро (дозвон через него ушёл бы в пустоту) — сразу открываем новое с тем же номером (сервер узнаёт нас по токену).
     Ученик через 0,6 с смотрит, приходят ли пакеты звонка: приходят — путь жив, ничего не трогаем; нет — перезвон сразу (lost(true)).
     navigator.connection.change срабатывает и от изменения скорости — реагируем, только если сменился тип сети. */
  let netType = (navigator.connection && navigator.connection.type) || "";
  function netChanged(ev) {
    if (ev && ev.type === "change") { const ty = (navigator.connection && navigator.connection.type) || ""; if (!ty || ty === netType) return; netType = ty }
    mlog("сеть: " + (ev && ev.type === "change" ? "сменилась (" + netType + ")" : "снова есть")); NM.netEv = { at: Date.now(), ty: ev && ev.type === "change" ? netType : "online" };
    if (S.ended || !S.local || !S.peers) return;
    sigRefresh(true);
    if (S.role !== "s") return;
    const c = S.call; clearTimeout(S.netT);
    if (!c || !S.live) { if (c) lost(true, "net_chg"); else dial(); return }    // ещё не на связи — дозваниваемся заново через новое соединение
    rxCount(c).then(n0 => { S.netT = setTimeout(async () => {
      if (S.ended || S.call !== c) return;
      const n1 = await rxCount(c), pc = c.peerConnection;
      if (S.call === c && (n1 <= n0 || !pc || /^(failed|closed|disconnected)$/.test(pc.connectionState || pc.iceConnectionState || ""))) lost(true, "net_chg_rx") }, 600) });
  }
  addEventListener("online", netChanged);
  try { if (navigator.connection && navigator.connection.addEventListener) navigator.connection.addEventListener("change", netChanged) } catch (e) { }

  /* язык сайта сменили в рамке (кнопка УКР/РУС) — подписи окна звонка тоже */
  addEventListener("storage", e => { if (e.key === "sd_acc" && S.ended && S.endMsg && S.role === "s") { S.mnLogin = false; return setTimeout(() => endCard(true), 300) }   // ученик вошёл после урока — «сохранить в профиль»
    if (e.key === "sd_acc" && !S.peer && !S.live) route() });   // вошли/вышли в рамке — кабинет обновляется
  addEventListener("storage", e => { if (e.key === "wr_ui_l" && $(".mt-dock")) { const d = $(".mt-dock"); d.remove(); dock(); setLocal(); status(stKey); pgUpd(); if (S.live) { $(".mt-dock").classList.add("on"); $(".mt-rem video").srcObject = S.call && S.call.remoteStream; play($(".mt-rem video")) }
    const two = S.role === "t" ? S.B && S.B.live && S.B.call && S.B.call.remoteStream : S.mate && S.mate.remoteStream; if (two) twoShow(two) } });

  window.sdMeet = S;                                                 // для проверки
  window.sdMeetRoom = () => { const r = roomOf(S.code) || {}; return { code: S.code || "", lb: r.lb || "", who: r.who || "" } };     // 15.12: hear.js — чей это урок
  route();
})();
