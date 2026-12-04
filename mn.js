/* Sprich Deutsch · 📌 Помітки на полях уроку (04.12.2026) — HANDOFF.md, раздел 46.
   Подключает site.js на частях урока (lessons/<адрес>/part*.html) → window.siteMN.
   Помітка прив'язана до рядка або вправи сторінки: a = {i — вправа (дитина .page), j — рядок у ній (p, li, tr; −1 — вся вправа), h — відбиток тексту, q — початок рядка}.
   Широкий екран — картки на правому полі (сторінка трохи зсувається вліво, якщо поля мало), вузький — значки 📌 біля рядка і вікно поверх.
   Рядки мовою уроку (de / en — з адреси та meta.json) перекладаються на мову сторінки: window.siteTr із site.js (той самий переклад, що в Блокноті).
   Збереження: localStorage sd_mn:<сторінка> — учень; sd_mn:<сторінка>|t — викладач без учня (заготовки, їх отримує кожен учень),
   sd_mn:<сторінка>|<учень> — викладач з цим учнем (n:<нік> або d:<пристрій>). Учень із входом — ще й у Нотатках (ключ notes, id mn_<id>, поле mn).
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
  /* мова уроку: en / be (Business English) у назві теки — англійська; інакше німецька; meta.json уточнює */
  let TL = /^(en|be)\d/i.test(ADDR) || /english/i.test(ADDR) ? "en" : "de", META = null;
  fetch(BASE + LESSON + "meta.json", { cache: "no-cache" }).then(r => r.ok ? r.json() : null).then(m => { META = m; if (m && /english/i.test((m.stufe || "") + " " + (m.title || ""))) TL = "en" }).catch(() => { });

  const T = {
    uk: { btn: "Помітки", title: "Помітки на полях", add: "＋ Нова помітка", pick: "Клацни там, де писати помітку — біля рядка чи на вправі (Esc — скасувати)", drag: "Потягни, щоб перенести", plus: "Помітка до цього рядка",
      ph: "Помітка… Рядки мовою уроку перекладу сам", save: "Зберегти", cancel: "Скасувати", edit: "Змінити", del: "Видалити", more: "＋ Ще помітка",
      me: "Я", teacher: "Викладач", student: "Учень", hide: "🙈 Сховати помітки", show: "👁 Показати помітки",
      file: "⬇ Зберегти на комп'ютер", share: "📤 Переслати", shareAny: "📱 Поділитися…", copy: "📋 Копіювати", mail: "✉️ Пошта", copied: "✓ Скопійовано", noCopy: "Не вдалося скопіювати",
      inNotes: "✓ Зберігаються в Нотатках — на будь-якому пристрої", allNotes: "Усі нотатки →", login: "Увійди — і помітки збережуться в Нотатках на будь-якому пристрої. Без входу — лише на цьому пристрої.", loginB: "Увійти",
      alone: "Коли викладач відкриє цей урок, помітки з'єднаються самі.", hostAlone: "Учня ще немає. Помітки, які ви зробите зараз, він побачить, коли відкриє цей урок.",
      withT: "🟢 Разом з викладачем", withS: n => `🟢 Разом з: ${n}`, link: "⏳ З'єднуюся з викладачем…", verifying: "⏳ Перевіряю, що це викладач…", waitOk: "⏳ Викладач зараз пустить…",
      fake: "Це не викладач — помітки не з'єднано.", other: "Помітки цього уроку з'єднані в іншій вкладці.", notMine: "З'єднуватися з учнем можна з вашого комп'ютера — того, де ведете Sprich Meet.",
      meetWait: "Помітки з'єднаються, щойно почнеться відеоурок.", knock: n => n ? `Урок відкрив(ла) «${n}». З'єднати помітки?` : "Урок відкрив учень. З'єднати помітки?", letIn: "Пустити", no: "Ні",
      joined: n => n ? `«${n}» на уроці — помітки разом` : "Учень на уроці — помітки разом", left: "Учень вийшов з уроку", linked: "Викладач на уроці — помітки разом",
      none: "Поки порожньо. Наведи на рядок — праворуч з'явиться ＋.", noneTouch: "Поки порожньо. Натисни «＋ Нова помітка» і торкнись рядка.",
      n: n => `${n} ${n % 10 === 1 && n % 100 !== 11 ? "помітка" : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? "помітки" : "поміток"}`,
      head: "📌 Помітки до уроку", part: "Частина", whole: "до всієї вправи", long: "Задовго: до 2000 знаків", fileName: "Помітки", saved: "✓ Файл збережено", sure: "Точно?" },
    ru: { btn: "Пометки", title: "Пометки на полях", add: "＋ Новая пометка", pick: "Щёлкни там, где писать пометку — у строки или на упражнении (Esc — отмена)", drag: "Потяни, чтобы перенести", plus: "Пометка к этой строке",
      ph: "Пометка… Строки на языке урока переведу сам", save: "Сохранить", cancel: "Отмена", edit: "Изменить", del: "Удалить", more: "＋ Ещё пометка",
      me: "Я", teacher: "Преподаватель", student: "Ученик", hide: "🙈 Скрыть пометки", show: "👁 Показать пометки",
      file: "⬇ Сохранить на компьютер", share: "📤 Переслать", shareAny: "📱 Поделиться…", copy: "📋 Копировать", mail: "✉️ Почта", copied: "✓ Скопировано", noCopy: "Не удалось скопировать",
      inNotes: "✓ Сохраняются в Заметках — на любом устройстве", allNotes: "Все заметки →", login: "Войди — и пометки сохранятся в Заметках на любом устройстве. Без входа — только на этом устройстве.", loginB: "Войти",
      alone: "Когда преподаватель откроет этот урок, пометки соединятся сами.", hostAlone: "Ученика ещё нет. Пометки, сделанные сейчас, он увидит, когда откроет этот урок.",
      withT: "🟢 Вместе с преподавателем", withS: n => `🟢 Вместе с: ${n}`, link: "⏳ Соединяюсь с преподавателем…", verifying: "⏳ Проверяю, что это преподаватель…", waitOk: "⏳ Преподаватель сейчас впустит…",
      fake: "Это не преподаватель — пометки не соединены.", other: "Пометки этого урока соединены в другой вкладке.", notMine: "Соединяться с учеником можно с вашего компьютера — того, где ведёте Sprich Meet.",
      meetWait: "Пометки соединятся, как только начнётся видеоурок.", knock: n => n ? `Урок открыл(а) «${n}». Соединить пометки?` : "Урок открыл ученик. Соединить пометки?", letIn: "Впустить", no: "Нет",
      joined: n => n ? `«${n}» на уроке — пометки вместе` : "Ученик на уроке — пометки вместе", left: "Ученик вышел из урока", linked: "Преподаватель на уроке — пометки вместе",
      none: "Пока пусто. Наведи на строку — справа появится ＋.", noneTouch: "Пока пусто. Нажми «＋ Новая пометка» и коснись строки.",
      n: n => `${n} ${n % 10 === 1 && n % 100 !== 11 ? "пометка" : n % 10 >= 2 && n % 10 <= 4 && (n % 100 < 10 || n % 100 >= 20) ? "пометки" : "пометок"}`,
      head: "📌 Пометки к уроку", part: "Часть", whole: "ко всему упражнению", long: "Слишком длинно: до 2000 знаков", fileName: "Пометки", saved: "✓ Файл сохранён", sure: "Точно?" } };
  const t = () => T[L()] || T.uk;
  const FINE = () => matchMedia("(pointer:fine)").matches;
  const hhmm = ms => { try { return new Date(ms).toLocaleTimeString(L() === "ru" ? "ru-RU" : "uk-UA", { hour: "2-digit", minute: "2-digit" }) } catch (e) { return "" } };
  const dmy = ms => { try { return new Date(ms).toLocaleDateString(L() === "ru" ? "ru-RU" : "uk-UA") } catch (e) { return "" } };

  /* ---------- сховище ---------- */
  let ROLE = "s";                                         // "t" — викладач, "s" — учень (і будь-хто без ролі)
  const KEY = (p, sk) => "sd_mn:" + p + (sk ? "|" + sk : "");
  const load = k => { const o = jp(LS(k), null); return o && Array.isArray(o.items) ? o : { items: [] } };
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
  const view = () => itemsOf(viewKeys());
  const mine = it => ROLE === "t" ? it.by === "t" : it.by === "s" && (it.dev === DEV || (!!NICK() && it.who === NICK()));
  const whoOf = it => it.by === "t" ? (ROLE === "t" ? t().me : t().teacher) : mine(it) ? t().me : (it.who || t().student);
  const nid = () => Date.now().toString(36) + rnd(5);

  function addNote(a, text) {
    const it = { id: nid(), by: ROLE, dev: ROLE === "t" ? "t" : DEV, who: ROLE === "t" ? "" : NICK(), a, t: clip(text, MAXT), at: Date.now() };
    const ks = ROLE === "t" ? (linkedKeys().length ? linkedKeys().map(k => KEY(PAGE, k)) : [KEY(PAGE, "t")]) : [KEY(PAGE)];
    ks.forEach(k => mergeInto(k, [it])); send({ op: "up", p: PAGE, it }); changed(PAGE);
    return it;
  }
  function touch(id, f) {                                  // змінити помітку в усіх сховищах сторінки, де вона є
    let out = null;
    allKeys(PAGE).forEach(k => { const o = load(k), x = o.items.find(y => y.id === id); if (!x) return; f(x); x.ed = Date.now(); store(k, o); out = x });
    if (out) { send({ op: "up", p: PAGE, it: out }); changed(PAGE) }
  }
  const editNote = (id, text) => touch(id, x => { x.t = clip(text, MAXT) });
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
  function trLine(line) {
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
  function fillTr(box, text) {
    if (!box) return; const id = (box._n = (box._n || 0) + 1);
    trOf(text).then(r => { if (box._n !== id || !box.isConnected) return;
      box.innerHTML = r.map(([s, x]) => `<div>${r.length > 1 ? `<i>${esc(s)}</i> ` : ""}${esc(x)}</div>`).join(""); relayout() });
  }

  /* ---------- малювання ---------- */
  /* мелок: фільтр для неровних кольорових ліній карток (як малюнки уроку) */
  const CRAYON = `<svg class="smn-defs" width="0" height="0" aria-hidden="true" focusable="false"><filter id="smn-crayon" x="-10%" y="-10%" width="120%" height="120%">
    <feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="7" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="3.2" result="d"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.4 1.25" result="g"/><feComposite in="d" in2="g" operator="in"/></filter></svg>`;
  const layer = document.createElement("div"); layer.className = "smn-layer"; layer.setAttribute("aria-label", T.uk.title);
  const plus = document.createElement("button"); plus.type = "button"; plus.className = "smn-plus"; plus.textContent = "＋";
  let hidden = LS("sd_mn_hide") === "1", draft = null, wide = false, pickOn = false, popP = null, popA = null, sureId = "", sureT = 0;
  function card(it) {
    const tt = t(), m = mine(it), del = m || ROLE === "t", ed = m;
    if (sureId === it.id) return `<div class="smn-c ${it.by === "t" ? "bt" : "bs"}" data-id="${esc(it.id)}"><div class="smn-t">${esc(tt.del)}?</div><div class="smn-row"><button class="smn-b" data-mn="nosure">${esc(tt.cancel)}</button><button class="smn-b dan" data-mn="del">${esc(tt.sure)}</button></div></div>`;
    if (draft && draft.id === it.id) return edBox(it.t, it.by);
    return `<div class="smn-c ${it.by === "t" ? "bt" : "bs"}${m ? " mine" : ""}" data-id="${esc(it.id)}" tabindex="0">
      <div class="smn-h"${m ? ` title="${esc(tt.drag)}"` : ""}><b>${esc(whoOf(it))}</b><small>${hhmm(it.at)}</small><span class="smn-sp"></span>${ed ? `<button type="button" data-mn="edit" title="${esc(tt.edit)}" aria-label="${esc(tt.edit)}">✏️</button>` : ""}${del ? `<button type="button" data-mn="ask" title="${esc(tt.del)}" aria-label="${esc(tt.del)}">🗑</button>` : ""}</div>
      <div class="smn-t" lang="${foreign(it.t).length ? TL : ""}">${esc(it.t)}</div><div class="smn-tr" data-tr="${esc(it.id)}"></div></div>`;
  }
  const edBox = (v, by) => `<div class="smn-c smn-ed ${(by || ROLE) === "t" ? "bt" : "bs"}"><textarea maxlength="${MAXT}" placeholder="${esc(t().ph)}" aria-label="${esc(t().ph)}">${esc(v || "")}</textarea>
    <div class="smn-tr smn-live"></div><div class="smn-row"><button type="button" class="smn-b" data-mn="cancel">${esc(t().cancel)}</button><button type="button" class="smn-b pri" data-mn="save">${esc(t().save)}</button></div></div>`;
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
  function shift() {                                       // місце праворуч: якщо поля мало — сторінка трохи вліво
    const margin = view().some(x => !isFree(x.a)) || (draft && !isFree(draft.a));   // вільні помітки лежать на вправі — сторінку не зсуваємо
    const W = R.clientWidth, on = active() && margin && W >= 1000 && (W - 940) / 2 < 250;
    if (on) { const mr = 290, nat = (W - 940) / 2; R.style.setProperty("--mn-ml", Math.max(14, Math.min(nat, W - 940 - mr)) + "px"); R.style.setProperty("--mn-mr", mr + "px") }
    R.classList.toggle("sd-mn-shift", on);
  }
  let rT = 0;
  const relayout = () => { cancelAnimationFrame(rT); rT = requestAnimationFrame(layout) };
  function render() {
    badge();
    if (!active()) { layer.innerHTML = ""; R.classList.remove("sd-mn-shift", "sd-mn-wide"); if (popP) popRefresh(); return }
    shift();
    const p = PG(), r = p.getBoundingClientRect(), W = R.clientWidth;
    wide = W - r.right >= 230; R.classList.toggle("sd-mn-wide", wide);
    const g = groups(); let h = "";
    if (wide) {
      g.forEach((L_, el) => { const k = anchorKey(el); h += `<div class="smn-g" data-k="${esc(k)}">${L_.map(card).join("")}${draft && !draft.id && draftEl() === el ? edBox("", ROLE) : ""}</div>` });
    } else {
      g.forEach((L_, el) => { if (!L_.length) return; const tb = L_.some(x => x.by === "t"); h += `<button type="button" class="smn-pin${tb ? " bt" : ""}" data-k="${esc(anchorKey(el))}" aria-label="📌 ${esc(t().n(L_.length))}">📌${L_.length > 1 ? L_.length : ""}</button>` });
    }
    h += freeHtml();
    layer.innerHTML = CRAYON + h; layer._g = g;
    layer.querySelectorAll("[data-tr]").forEach(b => { const it = view().find(x => x.id === b.dataset.tr); if (it) fillTr(b, it.t) });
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

  /* ---------- редагування ---------- */
  function wireEd(root) {
    const ta = root.querySelector(".smn-ed textarea"); if (!ta) return;
    const box = ta.closest(".smn-ed"), live = box.querySelector(".smn-live");
    const grow = () => { ta.style.height = "auto"; ta.style.height = Math.min(ta.scrollHeight + 2, innerHeight * .4) + "px"; relayout() };
    let lt = 0; ta.oninput = () => { if (draft) draft.v = ta.value; grow(); clearTimeout(lt); lt = setTimeout(() => fillTr(live, ta.value), 600) };
    ta.onkeydown = e => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); saveDraft(ta.value) } else if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); cancelDraft() } };
    if (draft && draft.v != null && ta.value !== draft.v) ta.value = draft.v;
    grow(); if (ta.value) fillTr(live, ta.value);
    setTimeout(() => { if (ta.isConnected && document.activeElement !== ta) { ta.focus({ preventScroll: !wide ? false : true }); ta.setSelectionRange(ta.value.length, ta.value.length) } }, 30);
  }
  function startDraft(a, id) { draft = { a, id: id || null, v: id ? (view().find(x => x.id === id) || {}).t : "" }; pickOff(); render() }
  function cancelDraft() { draft = null; render(); if (popP && !(popA && (layer._g || new Map()).get(popA))) popClose() }
  function saveDraft(v) {
    v = String(v || "").trim(); const d = draft; if (!d) return;
    if (v.length > MAXT) { toast(t().long); return }
    draft = null;
    if (d.id) { const it = view().find(x => x.id === d.id); if (v && it && it.t !== v) editNote(d.id, v); else render() }
    else if (v) addNote(d.a, v); else render();
  }
  function act(b) {
    const a = b.dataset.mn, c = b.closest("[data-id]"), id = c && c.dataset.id;
    if (a === "save") return saveDraft(b.closest(".smn-ed").querySelector("textarea").value);
    if (a === "cancel") return cancelDraft();
    if (a === "edit" && id) { const it = view().find(x => x.id === id); if (it) startDraft(it.a, id); return }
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
  function popBind() { if (!popP) return; const c = popP.card.querySelector(".sd-pop-in"); c.querySelectorAll("[data-tr]").forEach(b => { const it = view().find(x => x.id === b.dataset.tr); if (it) fillTr(b, it.t) }); wireEd(c) }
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
      ${n ? `<button type="button" class="smn-b" data-m="hide">${esc(hidden ? tt.show : tt.hide)}</button>` : `<div class="smn-st">${esc(FINE() ? tt.none : tt.noneTouch)}</div>`}
      <div class="smn-mr"><button type="button" class="smn-b" data-m="file">${esc(tt.file)}</button><button type="button" class="smn-b" data-m="share">${esc(tt.share)}</button></div>
      <div class="smn-shr" hidden></div>
      ${ROLE === "t" ? "" : acc ? `<div class="smn-st ok">${esc(tt.inNotes)} <a href="${BASE}notes.html">${esc(tt.allNotes)}</a></div>` : `<div class="smn-st">${esc(tt.login)}</div><button type="button" class="smn-b" data-m="login">${esc(tt.loginB)}</button>`}
      <div class="smn-msg" role="status"></div></div>`;
  }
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
      if (k === "hide") { hidden = !hidden; LS("sd_mn_hide", hidden ? "1" : null); render(); return menuRefresh() }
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
      const keys = ROLE === "t" ? allKeys(p) : [KEY(p)], items = itemsOf(keys).sort((x, y) => x.a.i - y.a.i || x.a.j - y.a.j || x.at - y.at);
      if (!items.length) continue;
      out.push(`— ${partName(p)} —`); let last = "";
      for (const it of items) {
        const g = it.a.i + ":" + it.a.j; if (g !== last) { last = g; out.push(it.a.q ? `«${it.a.q}${it.a.q.length >= 90 ? "…" : ""}»` : `(${tt.whole})`) }
        const tr = await trOf(it.t, 9000);
        out.push(`  • ${whoOf(it)} (${hhmm(it.at)}): ${it.t.replace(/\n/g, "\n    ")}`); tr.forEach(([s, x]) => out.push(`    → ${tr.length > 1 ? s + " — " : ""}${x}`));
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
    for (const p of pages) for (const it of load(KEY(p)).items) { const tr = it.x ? [] : await trOf(it.t, 3000); upd.push([p, it, tr.map(x => x[1]).join(" · ")]) }
    const ti = {}; for (const p of pages) { const les = p.replace(/[^/]*$/, ""); if (!(les in ti)) ti[les] = await titleOf(les) }
    const src = p => (ti[p.replace(/[^/]*$/, "")] + " · " + partName(p)).slice(0, 90);
    return await window.siteNotes.push(o => upd.forEach(([p, it, tr]) => {
      const id = "mn_" + it.id, cur = o.items.find(n => n.id === id);
      if (it.x) { if (cur) o.items = o.items.filter(n => n.id !== id); if (!o.del.includes(id)) o.del.push(id); return }
      if (o.del.includes(id)) return;
      const n = { id, t: it.t, at: it.at, src: src(p), url: p, mn: { p, a: it.a, by: it.by, dev: it.dev, who: it.who }, q: it.a.q, tr };
      if (it.ed) n.ed = it.ed;
      if (!cur) o.items.push(n); else if (stamp(it) >= stamp(cur) && (cur.t !== n.t || cur.tr !== n.tr || !cur.mn)) Object.assign(cur, n);
    })).then(r => r !== false).catch(() => false);
  }
  function fromNotes() {                                   // зміни з розділу Нотатки (правка, видалення) → помітки сторінки
    if (ROLE !== "s" || !window.siteNotes) return; const o = window.siteNotes.get(); let ch = false;
    const mine_ = o.items.filter(n => n.mn && n.mn.p && n.mn.p.startsWith(LESSON));
    const byP = {}; mine_.forEach(n => { (byP[n.mn.p] = byP[n.mn.p] || []).push({ id: n.id.slice(3), by: n.mn.by, dev: n.mn.dev, who: n.mn.who, a: n.mn.a, t: n.t, at: n.at, ed: n.ed }) });
    Object.keys(byP).forEach(p => { if (mergeInto(KEY(p), byP[p]).ch) ch = true });
    (o.del || []).filter(id => /^mn_/.test(id)).forEach(id => { lessonPages().forEach(p => { const st = load(KEY(p)), x = st.items.find(y => y.id === id.slice(3));
      if (x && !x.x) { x.x = 1; x.ed = Date.now(); store(KEY(p), st); ch = true; send({ op: "up", p, it: x }) } }) });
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
  }
  const skeyOf = (dev, who) => who ? "n:" + who.toLowerCase().replace(/[^\wа-яёіїєґ.-]/gi, "_").slice(0, 30) : dev ? "d:" + dev : "";
  function recv(m, l) {
    if (!m || typeof m !== "object" || typeof m.p !== "string" || m.p.length > 200 || !/^lessons\/[\w.-]+\/[\w.-]*$/.test(m.p)) return;
    let k = KEY(m.p), allow = null;
    if (ROLE === "t") {
      const dev = clip(m.dev, 20).replace(/[^\w-]/g, ""), who = clip(m.who, 30);
      const sk = dev || who ? skeyOf(dev, who) : "";
      if (sk && sk !== l.skey) { l.skey = sk; l.who = who; l.dev = dev; if (l.id === "meet") SS("sd_mn_mskey", JSON.stringify({ sk, who, dev })); if (m.p === PAGE) render(); menuRefresh() }
      if (!l.skey) return; k = KEY(m.p, l.skey);
      const ownT = new Set(itemsOf(allKeys(m.p), true).filter(x => x.by === "t").map(x => x.id));
      allow = x => x.by === "s" || ownT.has(x.id);                                 // від учня — лише його помітки (і відлуння наших)
    }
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
  function meetLink(on) {
    const B = bus(); if (!B) return;
    const r = B.role && B.role(); if (r === "t" && ROLE !== "t") { ROLE = "t"; render() }
    const was = NET.links.get("meet");
    if (on && !was) { const r0 = ROLE === "t" ? jp(SS("sd_mn_mskey"), {}) : {};
      const l = { id: "meet", ok: true, skey: r0.sk || "", who: r0.who || "", dev: r0.dev || "", send: m => B.send(m) }; NET.links.set("meet", l); sendAll(l, PAGE); if (!SS("sd_mn_mtold")) { SS("sd_mn_mtold", "1"); toast(ROLE === "t" ? t().joined(l.who) : t().linked) } }
    else if (!on && was) { NET.links.delete("meet") }
    else return;
    render(); menuRefresh();
  }
  function inbox() {                                       // що прийшло, поки рамка була на іншій сторінці
    const q = jp(LS("sd_mn_inbox"), []); if (!q.length) return; LS("sd_mn_inbox", null);
    const r0 = jp(SS("sd_mn_mskey"), {}), l = NET.links.get("meet") || { id: "meet", ok: false, skey: r0.sk || "", send: () => { } };
    q.forEach(m => recv(m, l));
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

  /* ---------- старт ---------- */
  window.siteMN = {
    menu, link: on => meetLink(!!on), recv: m => { try { m = JSON.parse(JSON.stringify(m)) } catch (e) { return } const l = NET.links.get("meet"); if (l) recv(m, l); else { const q = jp(LS("sd_mn_inbox"), []); q.push(m); LS("sd_mn_inbox", JSON.stringify(q.slice(-200))) } },
    view, add: (el, s) => { const a = anchorOf(el); return a ? addNote(a, s) : null }, export: exportText, role: () => ROLE,
    /* Sprich Meet (04.12): після відеоуроку — зберегти помітки уроку(ів) учня: файл або профіль («Нотатки») */
    saveFile: async lessons => { const L_ = (lessons && lessons.length ? lessons : [LESSON]); const parts = []; for (const les of L_) parts.push(await exportText(les));
      download(parts.join("\n"), L_[0].replace(/^lessons\//, "").replace(/\/$/, "")); return true },
    saveProfile: async lessons => { if (!NICK() || !window.siteNotes) return false; (lessons && lessons.length ? lessons : [LESSON]).forEach(les => lessonPages(les).forEach(p => mirP.add(p)));
      clearTimeout(mirT); return await doMirror() }, net: () => ({ mode: NET.mode, st: NET.st, links: [...NET.links.values()].filter(l => l.ok).map(l => l.who || l.skey || l.id) })
  };
  const css = document.createElement("link"); css.rel = "stylesheet"; css.href = BASE + "mn.css?v=2"; document.head.appendChild(css);
  document.body.appendChild(layer); document.body.appendChild(plus);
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
