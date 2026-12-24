/* 👤 Кабинет ученика (24.12, просьба преподавателя): всё личное — под значком ученика, разделами в одном окне поверх любой страницы.
   Прогресс (баллы, рейтинг, слова, уроки) · Мои уроки · Мой запас · Корзинка · Заметки · Блокнот · Язык и вид · Выйти.
   Открывает site.js (cabOpen → window.sdCab.open(раздел)). Данные — те же, что у страниц: siteAcc, siteNotes, sitePts, localStorage sd_wd_*, sd_voc_*, sd_lp.
   Без входа видны Блокнот, Корзинка этого устройства, Язык и вид; остальное — после входа. */
(function () {
  "use strict";
  if (window.sdCab) return;
  const me = document.currentScript, BASE = me && me.src ? me.src.replace(/cab\.js(\?.*)?$/, "") : "/homework/";
  const LS = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v) } catch (e) { return null } };
  const jp = (s, d) => { try { const v = JSON.parse(s); return v == null ? d : v } catch (e) { return d } };
  const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const ru = () => (window.siteLang ? window.siteLang() : LS("wr_ui_l")) === "ru";
  const pl = (n, a, b, c) => { const x = n % 10, y = n % 100; return x === 1 && y !== 11 ? a : x >= 2 && x <= 4 && (y < 12 || y > 14) ? b : c };
  const T = () => ru() ? { cab: "Мой кабинет", guest: "Гость", close: "Закрыть", s: { in: "Вход", stat: "Прогресс", less: "Мои уроки", voc: "Мой запас", basket: "Корзинка", notes: "Заметки", pad: "Блокнот", set: "Язык и вид", out: "Выйти" },
    pts: "баллов", wk: n => `за неделю: ${n}`, rank: (r, n) => `${r}-е место из ${n}`, words: "Слова за две недели", wToday: "новых слов сегодня", wDue: "ждут повторения", wAll: "слов в работе", streak: "дней подряд", lsn: "уроков пройдено", hwN: "домашек сдано",
    noW: "Здесь появится график, когда начнёшь учить слова в «Слова-спринт».", sprint: "⚡ Учить слова", board: "Рейтинг", boardAll: "Весь рейтинг", hide: "Не показывать меня в рейтинге", mine: "Открыть «Уроки»", noL: "Пока нет пройденных уроков. После урока с преподавателем он появится здесь.", noH: "Домашка ещё не сдана", hwOk: "Домашка сдана",
    vocE: "Проверка займёт около пяти минут и покажет, сколько слов ты понимаешь и сколько можешь сказать.", vocP: "понимаю", vocA: "могу сказать", vocT: d => `Последняя проверка: ${d}`, vocB: "Открыть «Мой запас»", vocGo: "Проверить свой запас", de: "Немецкий", en: "Английский",
    bkN: "Здесь пока пусто. Дважды нажми на любое немецкое слово на сайте, и оно окажется в Корзинке.", bkAll: n => `Открыть всю Корзинку (${n})`, bkL: "Последние слова", bkLoc: "Слова на этом устройстве. Войди, чтобы они сохранились.", find: "Найти в заметках", ntNew: "Новая заметка…", add: "Добавить", ntAll: "Открыть все заметки", ntN: "Заметок пока нет.", ntNo: "Ничего не нашлось.", added: "Заметка сохранена", err: "Не удалось сохранить. Проверь интернет и попробуй ещё раз.",
    padP: "Пиши здесь или вставь скопированное. Перевод появится под полем.", padSave: "Сохранить в Заметки", padPin: "Закрепить на странице", padClr: "Очистить", padIns: "Вставить выделенное", padD: "Черновик хранится на этом устройстве", padOk: "Сохранено в Заметках", padE: "Сначала что-нибудь напиши", ch: n => `${n} из 5000 знаков`,
    lang: "Язык сайта", uk: "Українська", rus: "Русский", langF: "Этот урок останется на языке, на котором его сделали. Остальные страницы откроются на выбранном.", view: "Вид на компьютере", ring: "Круг", ringD: "Задание в середине, инструменты на ободке", std: "Стандартный", stdD: "Задание листом, инструменты по бокам",
    why: "Войди, и уроки, слова, заметки и баллы сохранятся на любом устройстве.", login: "Войти", reg: "Зарегистрироваться", outQ: "Выйти из аккаунта на этом устройстве? Уроки, Корзинка и заметки пропадут с экрана до следующего входа.", outY: "Да, выйти", outN: "Остаться", needIn: "Войди, чтобы увидеть этот раздел." }
    : { cab: "Мій кабінет", guest: "Гість", close: "Закрити", s: { in: "Вхід", stat: "Прогрес", less: "Мої уроки", voc: "Мій запас", basket: "Кошик", notes: "Нотатки", pad: "Блокнот", set: "Мова й вигляд", out: "Вийти" },
    pts: "балів", wk: n => `за тиждень: ${n}`, rank: (r, n) => `${r}-е місце з ${n}`, words: "Слова за два тижні", wToday: "нових слів сьогодні", wDue: "чекають повторення", wAll: "слів у роботі", streak: "днів поспіль", lsn: "уроків пройдено", hwN: "домашок здано",
    noW: "Тут з'явиться графік, коли почнеш вчити слова у «Слова-спринт».", sprint: "⚡ Вчити слова", board: "Рейтинг", boardAll: "Увесь рейтинг", hide: "Не показувати мене в рейтингу", mine: "Відкрити «Уроки»", noL: "Поки немає пройдених уроків. Після уроку з викладачем він з'явиться тут.", noH: "Домашку ще не здано", hwOk: "Домашку здано",
    vocE: "Перевірка триває близько п'яти хвилин і покаже, скільки слів ти розумієш і скільки можеш сказати.", vocP: "розумію", vocA: "можу сказати", vocT: d => `Остання перевірка: ${d}`, vocB: "Відкрити «Мій запас»", vocGo: "Перевірити свій запас", de: "Німецька", en: "Англійська",
    bkN: "Тут поки порожньо. Двічі натисни на будь-яке німецьке слово на сайті, і воно опиниться в Кошику.", bkAll: n => `Відкрити весь Кошик (${n})`, bkL: "Останні слова", bkLoc: "Слова на цьому пристрої. Увійди, щоб вони збереглися.", find: "Знайти в нотатках", ntNew: "Нова нотатка…", add: "Додати", ntAll: "Відкрити всі нотатки", ntN: "Нотаток поки немає.", ntNo: "Нічого не знайшлося.", added: "Нотатку збережено", err: "Не вдалося зберегти. Перевір інтернет і спробуй ще раз.",
    padP: "Пиши тут або встав скопійоване. Переклад з'явиться під полем.", padSave: "Зберегти в Нотатки", padPin: "Закріпити на сторінці", padClr: "Очистити", padIns: "Вставити виділене", padD: "Чернетка зберігається на цьому пристрої", padOk: "Збережено в Нотатках", padE: "Спершу щось напиши", ch: n => `${n} з 5000 знаків`,
    lang: "Мова сайту", uk: "Українська", rus: "Русский", langF: "Цей урок лишиться мовою, якою його зробили. Інші сторінки відкриються обраною.", view: "Вигляд на комп'ютері", ring: "Коло", ringD: "Завдання посередині, інструменти на обідку", std: "Стандартний", stdD: "Завдання аркушем, інструменти з боків",
    why: "Увійди, і уроки, слова, нотатки й бали збережуться на будь-якому пристрої.", login: "Увійти", reg: "Зареєструватися", outQ: "Вийти з акаунта на цьому пристрої? Уроки, Кошик і нотатки зникнуть з екрана до наступного входу.", outY: "Так, вийти", outN: "Залишитися", needIn: "Увійди, щоб побачити цей розділ." };
  const ICO = { in: "user", stat: "stats", less: "hw", voc: "voc", basket: "basket", notes: "notes", pad: "pad", set: "globe" };
  const svg = k => { try { return window.siteIcon(k).replace(/ filter="[^"]*"/, "") } catch (e) { return "" } };

  const st = document.createElement("style"); st.textContent = `
.cab{position:fixed;inset:0;z-index:1990;display:grid;place-items:center;padding:16px;background:rgba(28,40,62,.42);font:16px/1.45 "Onest",system-ui,sans-serif;color:#1C2A40}
.cab[hidden]{display:none}.cab *{box-sizing:border-box}
.cab-w{position:relative;width:min(960px,100%);height:min(680px,calc(100dvh - 32px));display:grid;grid-template-columns:226px minmax(0,1fr);background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 30px 80px -30px rgba(15,28,52,.7)}
.cab-n{background:#EEF3F8;padding:18px 12px 12px;display:flex;flex-direction:column;gap:2px;overflow-y:auto;scrollbar-width:none}.cab-n::-webkit-scrollbar{display:none}
.cab-u{display:flex;align-items:center;gap:10px;padding:0 6px 14px;min-width:0}.cab-u span{flex:none;width:42px;height:42px;border-radius:50%;display:grid;place-items:center;background:#137A67;color:#fff;font-weight:700;font-size:18px}
.cab-u b{display:block;font-size:17px;line-height:1.2;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.cab-u small{color:#4F617A;font-size:13.5px}
.cab-n button{display:flex;align-items:center;gap:10px;width:100%;min-height:44px;padding:0 10px;border:0;border-radius:12px;background:none;color:#2C4059;font:600 15.5px/1.2 "Onest",system-ui,sans-serif;text-align:left;cursor:pointer}
.cab-n button svg{flex:none;width:21px;height:21px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.cab-n button em{margin-left:auto;font-style:normal;font-size:13.5px;font-weight:600;color:#4F617A;font-variant-numeric:tabular-nums}
.cab-n button:hover{background:#E0E8F1}.cab-n button.on{background:#34507A;color:#fff}.cab-n button.on em{color:#DCE6F2}
.cab-n .out{margin-top:auto;color:#A72B3E}
.cab-b{overflow-y:auto;overscroll-behavior:contain;padding:22px 26px 28px}
.cab-b h2{margin:0 44px 16px 0;font:700 24px/1.2 "Onest",system-ui,sans-serif;color:#22344C}.cab-b h3{margin:24px 0 8px;font:650 16px/1.3 "Onest",system-ui,sans-serif;color:#22344C}
.cab-b p{margin:0 0 12px;max-width:60ch}.cab-m{color:#4F617A;font-size:14.5px}
.cab-x{position:absolute;right:14px;top:14px;width:42px;height:42px;border-radius:50%;border:1px solid #D5DEE9;background:#fff;color:#3D5068;font-size:17px;cursor:pointer;z-index:2}.cab-x:hover{background:#EEF3F8}
.cab-go{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:46px;padding:8px 18px;border-radius:13px;border:1px solid #34507A;background:#34507A;color:#fff;font:650 15.5px/1.2 "Onest",system-ui,sans-serif;text-decoration:none;cursor:pointer}
.cab-go:hover{background:#2A4266}.cab-go.g{background:#fff;color:#2C4566;border-color:#C6D2E0}.cab-go.g:hover{background:#EEF3F8}.cab-go:disabled{opacity:.6}
.cab-r{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:14px}
.cab-top{display:flex;align-items:baseline;flex-wrap:wrap;gap:4px 14px;padding-bottom:16px;border-bottom:1px solid #E1E8F0}.cab-top b{font-size:44px;line-height:1;font-weight:700;color:#22344C}.cab-top span{font-size:17px}.cab-top small{color:#4F617A;font-size:15px}
.cab-k{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px 18px;margin:18px 0 0;padding:0;list-style:none}.cab-k b{display:block;font-size:26px;line-height:1.15;font-weight:700}.cab-k span{color:#4F617A;font-size:14.5px}
.cab-ch{display:grid;grid-template-columns:repeat(14,1fr);gap:5px;height:128px;align-items:end;margin-top:6px}.cab-ch div{display:flex;flex-direction:column;justify-content:flex-end;height:100%;text-align:center;font-size:12.5px;color:#4F617A;font-variant-numeric:tabular-nums}.cab-ch i{display:block;min-height:3px;border-radius:5px 5px 2px 2px;background:#C3D0DF}.cab-ch .v i{background:#34507A}.cab-ch .t{font-weight:700;color:#22344C}.cab-ch u{text-decoration:none;height:18px}
.cab-l{list-style:none;margin:0;padding:0}.cab-l li{display:flex;align-items:baseline;justify-content:space-between;gap:14px;padding:11px 0;border-top:1px solid #E1E8F0}.cab-l li:first-child{border-top:0}.cab-l a{color:#22344C;font-weight:600;text-decoration:none}.cab-l a:hover{text-decoration:underline}.cab-l small{flex:none;color:#4F617A;font-size:14px;text-align:right}.cab-l .ok{color:#1F6E5C;font-weight:600}
.cab-l p{margin:0;white-space:pre-wrap;overflow-wrap:anywhere;max-width:none}
.cab textarea,.cab input[type=search]{width:100%;padding:12px 14px;border:1px solid #C6D2E0;border-radius:13px;background:#F8FAFC;font:16.5px/1.5 "Onest",system-ui,sans-serif;color:#1C2A40;resize:vertical}.cab input[type=search]{height:46px;padding:0 14px}
.cab textarea:focus,.cab input:focus{outline:2px solid #34507A;outline-offset:0;border-color:transparent;background:#fff}
.cab .snp-tr{margin-top:10px;max-height:none}.cab-msg{min-height:22px;margin:10px 0 0!important;font-weight:600;color:#1F6E5C;font-size:14.5px}.cab-msg.bad{color:#A72B3E}
.cab-o{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px}.cab-o button{padding:14px 16px;min-height:52px;border:1.5px solid #C6D2E0;border-radius:14px;background:#fff;color:#1C2A40;font:600 16px/1.3 "Onest",system-ui,sans-serif;text-align:left;cursor:pointer}.cab-o button small{display:block;margin-top:3px;font-weight:400;font-size:14px;color:#4F617A}.cab-o button:hover{border-color:#34507A}.cab-o button.on{border-color:#34507A;background:#EAF0F7;box-shadow:inset 0 0 0 1px #34507A}
.cab .spt-tab td{border-top:1px solid #E1E8F0}.cab .spt-tab :is(th,td){font-family:"Onest",system-ui,sans-serif!important}.cab label.h{display:flex;gap:8px;align-items:center;margin-top:12px;font-size:14.5px;color:#4F617A;cursor:pointer}
.cab :is(button,a):focus-visible{outline:2px solid #34507A;outline-offset:2px}
.cab-in{max-width:400px}.cab-in .sacc-card{width:auto;max-height:none;padding:0;box-shadow:none;border-radius:0;overflow:visible;background:none}.cab-in :is(.sacc-x,.sacc-card h2){display:none}.cab-in .sacc-go{background:#34507A;box-shadow:none}.cab-in .sacc-sw{margin-left:0;color:#2C4566;font-size:15px}
html.cab-on{overflow:hidden}
@media(max-width:720px){.cab{padding:0}.cab-k{grid-template-columns:1fr 1fr}.cab-w{width:100%;height:100dvh;border-radius:0;grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr)}
 .cab-n{flex-direction:row;flex-wrap:nowrap;overflow-x:auto;overflow-y:hidden;padding:64px 10px 8px;gap:4px}.cab-u{position:absolute;left:14px;top:10px;padding:0;right:70px}.cab-u span{width:40px;height:40px}
 .cab-n button{width:auto;flex:none;padding:0 13px}.cab-n button em,.cab-n .out{display:none}.cab-x{top:9px;right:12px}.cab-b{padding:18px 16px 40px}.cab-b h2{margin-right:0;font-size:22px}.cab-ph{display:flex!important}}
.cab-ph{display:none}
@media print{.cab{display:none!important}}`;
  document.head.appendChild(st);

  const box = document.createElement("div"); box.className = "cab"; box.hidden = true; box.dataset.nobk = "1"; let cur = "", back = null, ntQ = "";
  const C = () => window.siteCab || {}, acc = () => window.siteAcc && window.siteAcc.get();
  const num = n => Math.round(+n || 0).toLocaleString(ru() ? "ru-RU" : "uk-UA");
  const day = t => { const d = new Date(t); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}` };
  function words() {                    // «Слова-спринт», оба языка: слова в работе, ждут повторения, новые по дням
    const o = { all: 0, due: 0, day: {} }, now = Date.now();
    ["de", "en"].forEach(l => { const S = jp(LS("sd_wd_" + l), null); if (!S) return; for (const k in S.w || {}) { const r = S.w[k]; if (r && r.b > 0) { o.all++; if (r.due <= now) o.due++ } } for (const k in S.day || {}) o.day[k] = (o.day[k] || 0) + (+S.day[k] || 0) });
    let n = 0, d = now; if (!o.day[day(d)]) d -= 864e5; while (o.day[day(d)] > 0) { n++; d -= 864e5 } o.streak = n; const B = window.SdBrain, M = ["de", "en"].map(l => B && B.sum(l, 30)).filter(x => x && x.n); if (M.length) o.mem = M.reduce((a, x) => ({ n: a.n + x.n, now: a.now + x.now, later: a.later + x.later }), { n: 0, now: 0, later: 0 }); o.today = o.day[day(now)] || 0; return o;
  }
  const lessons = () => Object.values((window.siteAcc && window.siteAcc.lessons()) || {}).sort((a, b) => (b.at || 0) - (a.at || 0));
  function visited() { const P = jp(LS("sd_lp"), {}) || {}, H = P.H || {}; return Object.entries(P.L || {}).map(([slug, l]) => ({ slug, t: l.t || slug, lv: l.lv || "", at: Math.max(l.at || 0, (H[l.hw] || {}).at || 0), hw: l.hw, d: (H[l.hw] || {}).d })).sort((a, b) => b.at - a.at) }
  const basket = () => { const a = jp(LS("sd_saved"), []), b = jp(LS("sd_basket"), []); return (Array.isArray(b) ? b : []).concat(Array.isArray(a) ? a : []) };
  const notes = () => window.siteNotes ? window.siteNotes.get().items : [];
  const trOf = o => { const t = o.tr; return !t ? "" : typeof t === "string" ? t : (ru() ? t.ru : t.uk) || t.uk || t.ru || "" };

  const V = {
in: () => `<h2>${T().s.in}</h2><div class="cab-in"></div>`,
    stat: () => { const t = T(), P = jp(LS("sd_pts"), {}) || {}, s = P.srv, W = words(), L = visited(), hw = lessons().length, D = [...Array(14)].map((_, i) => { const d = Date.now() - (13 - i) * 864e5; return { d: new Date(d).getDate(), n: W.day[day(d)] || 0, now: i === 13 } }), mx = Math.max(1, ...D.map(x => x.n));
      return `<h2>${t.s.stat}</h2><div class="cab-top"><b>${num(window.sitePts ? window.sitePts.total() : 0)}</b><span>${t.pts}</span><small>${s ? [s.rank ? t.rank(s.rank, s.n) : "", t.wk(s.wk || 0)].filter(Boolean).join(", ") : ""}</small></div>
        <ul class="cab-k">${[[L.length, t.lsn], [hw, t.hwN], [W.all, t.wAll], [W.today, t.wToday], [W.due, t.wDue], [W.streak, t.streak]].map(([n, x]) => `<li><b>${num(n)}</b><span>${x}</span></li>`).join("")}</ul>
        <h3>${t.words}</h3>${D.some(x => x.n) ? `<div class="cab-ch">${D.map(x => `<div class="${x.n ? "v" : ""}${x.now ? " t" : ""}"><u>${x.n || ""}</u><i style="height:${x.n ? Math.max(6, Math.round(x.n / mx * 78)) : 3}px"></i>${x.d}</div>`).join("")}</div>` : `<p class="cab-m">${t.noW}</p>`}
        ${W.mem ? `<h3>🌌 ${ru() ? "Память" : "Пам'ять"}</h3><ul class="cab-k"><li><b>≈ ${num(W.mem.now)}</b><span>${ru() ? `вспомнишь сейчас из ${num(W.mem.n)}` : `згадаєш зараз із ${num(W.mem.n)}`}</span></li><li><b>≈ ${num(W.mem.later)}</b><span>${ru() ? "останется через месяц без повторений" : "лишиться через місяць без повторень"}</span></li></ul>` : ""}
        <div class="cab-r"><a class="cab-go" href="${BASE}sprint.html">${t.sprint}</a>${(() => { const E = Object.values((jp(LS("sd_naht"), {}) || {}).e || {}).filter(x => x && (x.n || 0) < 3); return E.length ? `<a class="cab-go g" href="${BASE}naht.html">🏺 ${ru() ? "Мои ошибки" : "Мої помилки"} (${E.length})</a>` : "" })()}</div>
        <h3>${t.board}</h3><div class="spt-board"></div><label class="h"><input type="checkbox" data-a="hide"${s && s.hide ? " checked" : ""}> ${t.hide}</label>` },
    less: () => { const t = T(), D = {}; lessons().forEach(x => { if (x.file) D[x.file] = x }); const L = visited(), used = new Set(L.map(x => x.hw).filter(Boolean)), rest = lessons().filter(x => !used.has(x.file));
      const row = (href, ttl, sub, ok) => `<li><a href="${esc(href)}">${esc(ttl)}</a><small class="${ok ? "ok" : ""}">${esc(sub)}</small></li>`;
      return `<h2>${t.s.less}</h2>${L.length || rest.length ? `<ul class="cab-l">${L.map(x => row(BASE + "lessons/" + encodeURIComponent(x.slug) + "/", x.t, x.d || D[x.hw] ? `${t.hwOk}${(D[x.hw] || {}).score ? ": " + D[x.hw].score : ""}` : t.noH, x.d || D[x.hw])).join("")}${rest.map(x => row(BASE + (x.file || ""), x.title || x.id, [t.hwOk, x.score].filter(Boolean).join(": "), 1)).join("")}</ul>` : `<p>${t.noL}</p>`}
        <div class="cab-r"><a class="cab-go" href="${BASE}index.html#hw">${t.mine}</a></div>` },
    voc: () => { const t = T(); const R = ["de", "en"].map(l => { const S = jp(LS("sd_voc_" + l), null), g = S && (S.log || []).slice(-1)[0]; return g ? { l, g } : null }).filter(Boolean);
      return `<h2>${t.s.voc}</h2>${R.length ? R.map(({ l, g }) => `<h3>${t[l]}</h3><ul class="cab-k" style="margin-top:4px"><li><b>${num(g.P)}</b><span>${t.vocP}</span></li><li><b>${num(g.A)}</b><span>${t.vocA}</span></li></ul><p class="cab-m" style="margin-top:8px">${t.vocT(new Date(g.t).toLocaleDateString(ru() ? "ru-RU" : "uk-UA", { day: "numeric", month: "long" }))}</p>`).join("") : `<p>${t.vocE}</p>`}
        <div class="cab-r"><a class="cab-go" href="${BASE}wortschatz.html">${R.length ? t.vocB : t.vocGo}</a></div>` },
    basket: () => { const t = T(), B = basket(), last = B.slice().sort((a, b) => (b.at || 0) - (a.at || 0)).slice(0, 12);
      return `<h2>${t.s.basket}</h2>${B.length ? `${acc() ? "" : `<p class="cab-m">${t.bkLoc}</p>`}<h3 style="margin-top:0">${t.bkL}</h3><ul class="cab-l">${last.map(o => `<li><b lang="${esc(o.tl || "de")}">${esc(o.lem || o.w)}</b><small>${esc(trOf(o).split(";")[0])}</small></li>`).join("")}</ul>` : `<p>${t.bkN}</p>`}
        <div class="cab-r"><a class="cab-go" href="${BASE}basket.html">${t.bkAll(B.length)}</a><a class="cab-go g" href="${BASE}sprint.html">${t.sprint}</a></div>` },
    notes: () => { const t = T(), N = notes();
      return `<h2>${t.s.notes}</h2><textarea rows="2" maxlength="5000" data-f="nt" placeholder="${t.ntNew}"></textarea><div class="cab-r" style="margin-top:8px"><button class="cab-go" data-a="ntadd">${t.add}</button><a class="cab-go g" href="${BASE}notes.html">${t.ntAll}</a></div><p class="cab-msg" role="status"></p>
        ${N.length > 5 ? `<input type="search" data-f="q" placeholder="${t.find}" value="${esc(ntQ)}">` : ""}<ul class="cab-l cab-nl"></ul>` },
    pad: () => { const t = T(), v = LS("sd_pad") || "", sel = C().padSel ? C().padSel() : ""; V.pad.sel = sel || "";
      return `<h2>${t.s.pad}</h2><textarea rows="9" maxlength="5000" data-f="pad" spellcheck="true" placeholder="${t.padP}">${esc(v)}</textarea><div class="snp-tr" aria-live="polite" hidden></div>
        <div class="cab-r"><button class="cab-go" data-a="padsave">${t.padSave}</button>${sel ? `<button class="cab-go g" data-a="padins">${t.padIns}</button>` : ""}<button class="cab-go g" data-a="padpin">${t.padPin}</button><button class="cab-go g" data-a="padclr">${t.padClr}</button></div><p class="cab-msg" role="status"></p><p class="cab-m" data-f="padn">${v.length ? t.ch(v.length) : t.padD}</p>` },
    set: () => { const t = T(), l = LS("wr_ui_l") === "ru" ? "ru" : "uk", std = !!(window.sdStd && window.sdStd());
      return `<h2>${t.s.set}</h2><h3 style="margin-top:0">${t.lang}</h3><div class="cab-o"><button data-a="lang" data-v="uk" lang="uk" class="${l === "uk" ? "on" : ""}" aria-pressed="${l === "uk"}">${t.uk}</button><button data-a="lang" data-v="ru" lang="ru" class="${l === "ru" ? "on" : ""}" aria-pressed="${l === "ru"}">${t.rus}</button></div>
        ${C().langFixed && C().langFixed() ? `<p class="cab-m" style="margin-top:10px">${t.langF}</p>` : ""}
        ${innerWidth >= 900 ? `<h3>${t.view}</h3><div class="cab-o"><button data-a="view" data-v="0" class="${std ? "" : "on"}" aria-pressed="${!std}">${t.ring}<small>${t.ringD}</small></button><button data-a="view" data-v="1" class="${std ? "on" : ""}" aria-pressed="${std}">${t.std}<small>${t.stdD}</small></button></div>` : ""}
        ${acc() ? `<div class="cab-r cab-ph" style="margin-top:28px"><button class="cab-go g" data-a="out">${t.s.out}</button></div>` : ""}` },
    out: () => { const t = T(); return `<h2>${t.s.out}</h2><p>${t.outQ}</p><div class="cab-r"><button class="cab-go" data-a="stay">${t.outN}</button><button class="cab-go g" data-a="outy">${t.outY}</button></div>` }
  };
  function ntList() {
    const ul = box.querySelector(".cab-nl"); if (!ul) return; const t = T(), q = ntQ.trim().toLowerCase(), N = notes().slice().reverse().filter(n => !q || String(n.t).toLowerCase().includes(q));
    ul.innerHTML = N.slice(0, 40).map(n => `<li><p>${esc(String(n.t).slice(0, 400))}</p><small>${new Date(n.at).toLocaleDateString(ru() ? "ru-RU" : "uk-UA", { day: "numeric", month: "short" })}</small></li>`).join("") || `<li><p class="cab-m">${q ? t.ntNo : t.ntN}</p></li>`;
  }
  function draw() {
    const t = T(), a = acc(), wc = words(), cnt = { basket: basket().length, notes: notes().length, less: visited().length || lessons().length };
    const S = a ? ["stat", "less", "voc", "basket", "notes", "pad", "set"] : ["in", "pad", "basket", "voc", "set"]; if (cur !== "out" && !S.includes(cur)) cur = S[0];
    if (!box.firstChild) box.innerHTML = `<div class="cab-w" role="dialog" aria-modal="true"><nav class="cab-n"></nav><div class="cab-b"></div><button class="cab-x" type="button">✕</button></div>`;
    box.firstChild.setAttribute("aria-label", t.cab); const x = box.querySelector(".cab-x"); x.title = t.close; x.setAttribute("aria-label", t.close);
    const nav = box.querySelector(".cab-n"), sx = nav.scrollLeft;
    nav.innerHTML = `<div class="cab-u"><span>${esc(a ? a.nick.slice(0, 1).toUpperCase() : "?")}</span><div style="min-width:0"><b>${esc(a ? a.nick : t.guest)}</b><small>${t.cab}</small></div></div>` +
      S.map(k => `<button type="button" data-s="${k}" class="${k === cur ? "on" : ""}"${k === cur ? ' aria-current="true"' : ""}>${svg(ICO[k])}<span>${t.s[k]}</span>${cnt[k] ? `<em>${cnt[k]}</em>` : ""}</button>`).join("") + (a ? `<button type="button" class="out${cur === "out" ? " on" : ""}" data-s="out">${t.s.out}</button>` : "");
    nav.scrollLeft = sx; const on = nav.querySelector(".on"); if (on && innerWidth <= 720) on.scrollIntoView({ block: "nearest", inline: "center" });
    const b = box.querySelector(".cab-b"); b.innerHTML = V[cur](); b.scrollTop = 0;
    if (cur === "stat" && window.sitePts) window.sitePts.board(b.querySelector(".spt-board"), true);
    if (cur === "notes") ntList();
    if (cur === "in" && C().login) C().login(b.querySelector(".cab-in"));
    if (cur === "pad") { const ta = b.querySelector("[data-f=pad]"); if (ta.value.trim() && C().padTr) C().padTr(ta, b.querySelector(".snp-tr")); if (matchMedia("(pointer:fine)").matches) { ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length) } }
  }
  const say = (m, bad) => { const e = box.querySelector(".cab-msg"); if (e) { e.textContent = m; e.classList.toggle("bad", !!bad) } };
  function close() { box.hidden = true; document.documentElement.classList.remove("cab-on"); if (back && back.isConnected) try { back.focus({ preventScroll: true }) } catch (e) { } }
  const padSync = ta => { LS("sd_pad", ta.value); const n = box.querySelector("[data-f=padn]"), t = T(); if (n) n.textContent = ta.value.length ? t.ch(ta.value.length) : t.padD };
  box.addEventListener("input", e => { const f = e.target.dataset && e.target.dataset.f; if (f === "pad") { say(""); padSync(e.target); if (C().padTr) C().padTr(e.target, box.querySelector(".snp-tr")) } if (f === "q") { ntQ = e.target.value; ntList() } });
  box.addEventListener("change", async e => { if (!e.target.matches || !e.target.matches("[data-a=hide]")) return; const h = e.target.checked, a = acc(); if (!a) return;
    const r = await window.siteAcc.call({ type: "ptsopt", tok: a.tok, hide: h }).catch(() => null); if (r && r.ok) { const o = jp(LS("sd_pts"), {}) || {}; o.srv = Object.assign(o.srv || {}, { hide: h }); LS("sd_pts", JSON.stringify(o)); window.sitePts.board(box.querySelector(".spt-board"), true) } else e.target.checked = !h });
  let dBg = false; box.addEventListener("pointerdown", e => { dBg = e.target === box });
  box.addEventListener("click", async e => {
    if (dBg && e.target === box) return close(); const t = T();
    if (e.target.closest(".cab-x")) return close();
    const s = e.target.closest("[data-s]"); if (s) { cur = s.dataset.s; return draw() }
    const b = e.target.closest("button[data-a]"); if (!b) return; const a = b.dataset.a, ta = box.querySelector("textarea");
    if (a === "login" || a === "reg") { close(); return window.siteAcc.open(a) }
    if (a === "out") { cur = "out"; return draw() } if (a === "stay") { cur = "stat"; return draw() } if (a === "outy") return window.siteAcc.logout();
    if (a === "view") { window.sdStdSet(b.dataset.v === "1"); return draw() }
    if (a === "lang") { const v = b.dataset.v; if ((LS("wr_ui_l") === "ru" ? "ru" : "uk") === v) return; if (C().langFixed()) { LS("wr_ui_l", v); return draw() } try { sessionStorage.setItem("sd_cab", "set") } catch (x) { } C().langSet(v); setTimeout(() => { if (!box.hidden) { try { sessionStorage.removeItem("sd_cab") } catch (x) { } draw() } }, 60); return }
    if (a === "ntadd") { const v = ta.value.trim(); if (!v) return say(t.padE, 1); b.disabled = true; const ok = await window.siteNotes.add(v); b.disabled = false; if (!ok) return say(t.err, 1); draw(); return say(t.added) }
    if (a === "padclr") { ta.value = ""; padSync(ta); box.querySelector(".snp-tr").hidden = true; return ta.focus() }
    if (a === "padins") { ta.value = (ta.value.trim() ? ta.value.replace(/\s+$/, "") + "\n\n" : "") + V.pad.sel; b.remove(); padSync(ta); if (C().padTr) C().padTr(ta, box.querySelector(".snp-tr")); return ta.focus() }
    if (a === "padpin") { close(); return C().padPin() }
    if (a === "padsave") { const v = ta.value.trim(); if (!v) return say(t.padE, 1); if (!acc()) { close(); return window.siteAcc.open("login") }
      b.disabled = true; const ok = await window.siteNotes.add(v); b.disabled = false; if (!ok) return say(t.err, 1); LS("sd_pad", ""); draw(); return say(t.padOk) }
  });
  document.addEventListener("keydown", e => { if (box.hidden) return; if (e.key === "Escape") { e.stopPropagation(); return close() }
    if (e.key === "Tab") { const F = [...box.querySelectorAll("button,a[href],input,textarea")].filter(x => x.offsetParent && !x.disabled), i = F.indexOf(document.activeElement); if (!F.length) return;
      if (e.shiftKey ? i <= 0 : i === F.length - 1) { e.preventDefault(); F[e.shiftKey ? F.length - 1 : 0].focus() } } }, true);
  addEventListener("sd-acc-data", () => { if (!box.hidden && ["stat", "less", "basket", "voc"].includes(cur)) draw() });
  addEventListener("sd-pts", () => { const e = box.querySelector(".cab-top b"); if (!box.hidden && e && window.sitePts) e.textContent = num(window.sitePts.total()) });
  addEventListener("sd-notes", () => { if (!box.hidden && cur === "notes") ntList() });
  window.sdCab = { open(s) { back = document.activeElement; if (s) cur = s; else if (cur === "out") cur = ""; if (!box.parentNode) document.body.appendChild(box); box.hidden = false; document.documentElement.classList.add("cab-on"); draw(); if (cur !== "pad" && cur !== "in") box.querySelector(".cab-x").focus({ preventScroll: true });
    if (acc() && window.siteAcc.sync) window.siteAcc.sync().catch(() => { }) }, close };
})();
