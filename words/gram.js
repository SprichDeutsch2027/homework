/* «Грамматика»: типичные темы обсуждают наши персонажи (спрайты из анимаций тренажёра), потом — 5 быстрых заданий.
   Данные — data/gram/{de,en}.json (собирает tools/gram_build.py). Маршруты: #/gram, #/gram/<id>, #/gram/<id>/test (тренировка).
   Работает и без профиля: язык темы — немецкий/английский переключателем. */
const GRX = {
  uk: { title: "Граматика", sub: "Наші герої пояснюють — ти перевіряєш себе", next: "Далі", check: "Перевіримо? →", again: "Ще раз", back: "← До тем", nextT: "Наступна тема →",
        ok: ["Так!", "Точно!", "Супер!", "Є!"], no: ["Ой…", "Майже!", "Не зовсім"], score: "Правильно", of: "з", done: "✓", table: "Шпаргалка", lv: "рівень", tap: "торкнись, щоб далі" },
  ru: { title: "Грамматика", sub: "Наши герои объясняют — ты проверяешь себя", next: "Дальше", check: "Проверим? →", again: "Ещё раз", back: "← К темам", nextT: "Следующая тема →",
        ok: ["Да!", "Точно!", "Супер!", "Есть!"], no: ["Ой…", "Почти!", "Не совсем"], score: "Правильно", of: "из", done: "✓", table: "Шпаргалка", lv: "уровень", tap: "тапни, чтобы дальше" } };
const GR = { data: {}, tl: null };
const grL = () => (typeof P !== "undefined" && P && P.l1) || (localStorage.getItem("wr_ui_l") === "ru" ? "ru" : "uk");
const grT = () => GRX[grL()] || GRX.uk;
const grTL = () => GR.tl || (typeof P !== "undefined" && P && P.tl) || localStorage.getItem("wr_cur_tl") || "de";
const grSP = (who, st) => `img/loc/sp/${who}_${who === "malysh" ? ({ talk: "hold", oops: "idle", wup: "cheer" }[st] || st) : st}.webp`;
/* {ru||uk} в таблицах и заданиях: показываем только язык ученика */
const grX = s => String(s).replace(/\{([^{}]*)\|\|([^{}]*)\}/g, (m, r, u) => grL() === "ru" ? r : u);
const grMark = s => esc(s).replace(/\*([^*]+)\*/g, "<mark>$1</mark>");
const grDone = () => { try { return JSON.parse(localStorage.getItem("gram_done_" + grTL()) || "{}") } catch (e) { return {} } };
async function grLoadVs(tl) { const key = tl + "_vs"; if (!GR.data[key]) GR.data[key] = await fetch(`data/gram/${tl}_vs.json`).then(r => r.ok ? r.json() : []).catch(() => []); return GR.data[key] }
async function grLoad(tl) { if (typeof voLoad === "function") voLoad(tl); if (!GR.data[tl]) GR.data[tl] = await fetch(`data/gram/${tl}.json`).then(r => r.json()).catch(() => []); return GR.data[tl] }
/* озвучка: сначала запись нейросетевым голосом (voice.js, по полу персонажа), если её нет — голос браузера */
const GR_SEX = { irina: "f", nika: "f", lyuda: "f", rosa: "f", danya: "m", igor: "m", vitya: "m", amir: "m", malysh: "m" };
function grSpeak(text, tl, rate, who) {
  const t = String(text || "").replace(/\*/g, "");
  if (who !== "-" && typeof voPlay === "function" && voPlay(t, tl, GR_SEX[who] || "f", (rate || .9) < .8 ? .85 : 1, null, () => grSpeak(text, tl, rate, "-"))) return;
  if (!window.speechSynthesis) return;
  try { speechSynthesis.cancel(); const v = voBest(tl);
    const u = new SpeechSynthesisUtterance(text.replace(/\*/g, "")); u.lang = tl === "en" ? "en-US" : "de-DE"; if (v) u.voice = v; u.rate = rate || .9; speechSynthesis.speak(u) } catch (e) { }
}
/* фраза задания с верным ответом: «stehe … auf» заполняет оба пропуска, подсказка «(aufstehen)» не читается (как tools/voice/collect.py full) */
function grFull(s, ans) {
  const parts = (s.match(/___/g) || []).length > 1 ? ans.split("…").map(x => x.trim()) : [ans];
  parts.forEach(p => { s = s.replace("___", p === "—" ? "" : p) });
  return s.replace(/\{[^{}]*\|\|[^{}]*\}/g, "").replace(/\([^)]*\)/g, "").replace(/[«»]/g, "").replace(/\s*→\s*/g, ". ").replace(/\s+/g, " ").replace(/\s+([.,!?])/g, "$1").replace(/([.!?])\./g, "$1").trim();
}
function grHead() { return typeof head === "function" && typeof P !== "undefined" && P ? head() : "" }

async function viewGram(parts) {
  if (parts[1] && parts[1].startsWith("exam-")) return viewGramExam(parts[1].slice(5));
  if (parts[1] && parts[1].startsWith("vs-")) return viewGramVs(parts[1]);
  if (parts[1] && parts[2] === "tx") return viewGramTx(parts[1], parts[3]);
  if (parts[1]) return parts[2] === "test" ? viewGramDrill(parts[1]) : parts[2] === "blitz" ? viewGramBlitz(parts[1]) : viewGramTopic(parts[1]);
  /* 13.12: список тем «Грамматики» — теперь в 📦 Архиве (режим «🧩 Грамматика»): туда и уходим; темы, тренировки и экзамены остаются здесь */
  if (!/[?&]list=1\b/.test(location.search)) { try { localStorage.setItem("sd_ar_m", "gr"); localStorage.setItem("sd_ar_tl", grTL()); const o = JSON.parse(sessionStorage.getItem("sd_ar_sel") || "null");
    sessionStorage.setItem("sd_ar_sel", JSON.stringify(o && o.m === "gr" && o.tl === grTL() ? o : { tl: grTL(), sel: null, pg: 0, m: "gr" })) } catch (e) { } location.replace("../archive.html"); return }
  const T = grT(), tl = grTL(), data = await grLoad(tl), vs = await grLoadVs(tl), done = grDone(), dbest = gdBest();
  const lv = [...new Set(data.map(t => t.lv))];
  app().innerHTML = grHead() + `<div class="gram">
    <div class="grhd"><div><h1>${T.title}</h1><p class="mute">${T.sub}</p></div>
      <div class="grlang"><button class="tog ${tl === "de" ? "on" : ""}" data-tl="de">🇩🇪</button><button class="tog ${tl === "en" ? "on" : ""}" data-tl="en">🇬🇧</button></div></div>
    ${lv.length > 1 ? `<nav class="grjump">${lv.map(l => `<button class="tog" data-lv="${l}">${l}</button>`).join("")}</nav>` : ""}
    ${lv.map(l => `<h3 class="grlv" id="lv-${l}">${l}</h3><div class="grmore">${data.filter(t => t.lv === l && t.drill).length > 2 ? `<a class="chip grexam" href="#/gram/exam-${l}">🎓 ${gdT().exam} ${l}${dbest["exam-" + l] ? ` · ${dbest["exam-" + l][0]}/${dbest["exam-" + l][1]}` : ""}</a>` : ""}${vs.filter(v => v.lv === l).map(v => `<a class="chip grvs" href="#/gram/${v.id}" title="${esc(v[grL()] || v.uk)}">⚖️ ${esc(v.t)}${dbest[v.id] ? ` · ${dbest[v.id][0]}/${dbest[v.id][1]}` : ""}</a>`).join("")}</div><div class="grlist">${data.filter(t => t.lv === l).map(t => `<a class="grcard" href="#/gram/${t.id}">
      <span class="grfaces"><img src="${grSP(t.cast[0], "idle")}" alt=""><img src="${grSP(t.cast[1], "idle")}" alt=""></span>
      <b>${esc(t.t)}</b><small>${esc(t[grL()] || t.uk)}</small>${done[t.id] !== undefined ? `<i class="grok">${T.done} ${done[t.id]}/5</i>` : ""}${dbest[t.id] ? `<i class="grdok">💪 ${dbest[t.id][0]}/${dbest[t.id][1]}</i>` : ""}</a>`).join("")}</div>`).join("")}</div>`;
  $$("[data-tl]").forEach(b => b.onclick = () => { GR.tl = b.dataset.tl; viewGram(["gram"]) });
  if (typeof gtxBadges === "function") gtxBadges();
  $$("[data-lv]").forEach(b => b.onclick = () => { const h = $("#lv-" + b.dataset.lv); if (h) h.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" }) });
}

/* Экзамен уровня: задания всех тем уровня в одном наборе; «грань» = тема, правило задания — его грань в теме (d.r) */
const GR_EXAM_TYPES = "gekmxdowsq";
async function viewGramExam(lv) {
  const tl = grTL(), data = await grLoad(tl), D = gdT(), tops = data.filter(t => t.lv === lv && t.drill);
  if (tops.length < 3) { location.hash = "#/gram"; return }
  const drill = [];
  tops.forEach((tp, i) => tp.drill.forEach(d => { if (!GR_EXAM_TYPES.includes(d[0])) return; const c = d.slice(), fi = d[0] === "o" ? 3 : 4; c.r = (tp.facets || [])[d[fi]]; c[fi] = i; drill.push(c) }));
  const casts = [["nika", "igor"], ["irina", "danya"], ["lyuda", "vitya"], ["rosa", "amir"], ["nika", "amir"], ["irina", "igor"]];
  viewGramDrill("exam-" + lv, { id: "exam-" + lv, lv, t: `${D.exam} ${lv}`, head: `🎓 ${D.exam} ${lv} · <span class="mute small">${D.examSub}</span>`, cast: casts[["A1", "A2", "B1", "B2", "C1", "C2"].indexOf(lv) % casts.length],
    facets: tops.map(tp => [tp.t, tp.ru, tp.uk]), ids: tops.map(tp => tp.id), drill, lim: Math.min(40, Math.max(24, tops.length * 2)),
    quiz: gdShuf(tops).slice(0, 5).map(tp => tp.quiz[Math.floor(Math.random() * tp.quiz.length)]) });
}
/* «Сравни»: похожие правила рядом (data/gram/<язык>_vs.json, собирает tools/gram_build.py из tools/gram_vs.py) */
async function viewGramVs(id) {
  const tl = grTL(), vs = await grLoadVs(tl), v = vs.find(x => x.id === id), D = gdT();
  if (!v) { location.hash = "#/gram"; return }
  viewGramDrill(id, Object.assign({}, v, { head: `⚖️ ${D.vs} · <span class="mute small">${esc(v[grL()] || v.uk)}</span>`, lim: Math.min(24, v.drill.length) }));
}

/* ---------- Тренировка: большой тест темы, как домашний тест урока (впиши, выбери, найди ошибку, собери) ---------- */
const GDX = {
  uk: { drill: "Тренування", tasks: "завдань", s: ["Впиши правильну форму", "Обери варіант", "Знайди помилку: торкнись неправильного слова", "Склади речення: торкайся слів по порядку", "Чому помилка? Обери правило", "Куди вставити слово? Торкнись місця", "Що правильно?", "Познач усі правильні", "Відповідь у діалозі", "Розклади по кошиках", "З'єднай пари", "Перебудуй речення", "Переклади", "Текст із пропусками", "Послухай і впиши", "Заповни таблицю", "Що було спочатку? Торкайся подій по порядку", "Ланцюжок: змінюй речення крок за кроком"], m: ["Перше", "Друге", "Обидва", "Жодне"], both: "обидва правильні", topics: "Теми", exam: "Іспит рівня", examSub: "завдання з усіх тем рівня впереміш", vs: "Порівняй", vsSub: "схожі правила поруч — обери, яке тут", blitz: "Бліц", bsub: "60 секунд: правильно чи з помилкою?", bok: "Правильно ✓", bno: "Помилка ✗", bstart: "Почати", bmiss: "Помилки", bnone: "Без помилок!", bwas: "було", bright: "правильне речення", bwrong: "тут помилка", pick: "обери…", type: "напиши речення", listen: "▶ Послухати", none: "обидва неправильні", ins: "вставити",
        go: "Перевірити", left: "без відповіді", fix: "Правильно", facets: "Грані правила", res: "Результат", quick: "Швидкий тест · 5", hint: "торкнись слова, щоб повернути його назад", nextD: "Тренування наступної теми →", toTopic: "← До теми", extra: "зайве слово", best: "найкраще" },
  ru: { drill: "Тренировка", tasks: "заданий", s: ["Впиши правильную форму", "Выбери вариант", "Найди ошибку: тапни неправильное слово", "Составь предложение: тапай слова по порядку", "Почему ошибка? Выбери правило", "Куда вставить слово? Тапни место", "Что правильно?", "Отметь все верные", "Ответ в диалоге", "Разложи по корзинам", "Соедини пары", "Перестрой предложение", "Переведи", "Текст с пропусками", "Послушай и впиши", "Заполни таблицу", "Что было сначала? Тапай события по порядку", "Цепочка: меняй предложение шаг за шагом"], m: ["Первое", "Второе", "Оба", "Ни одно"], both: "оба верны", topics: "Темы", exam: "Экзамен уровня", examSub: "задания из всех тем уровня вперемешку", vs: "Сравни", vsSub: "похожие правила рядом — выбери, какое здесь", blitz: "Блиц", bsub: "60 секунд: верно или с ошибкой?", bok: "Верно ✓", bno: "Ошибка ✗", bstart: "Начать", bmiss: "Ошибки", bnone: "Без ошибок!", bwas: "было", bright: "верное предложение", bwrong: "здесь ошибка", pick: "выбери…", type: "напиши предложение", listen: "▶ Послушать", none: "оба неверны", ins: "вставить",
        go: "Проверить", left: "без ответа", fix: "Правильно", facets: "Грани правила", res: "Результат", quick: "Быстрый тест · 5", hint: "тапни слово, чтобы вернуть его обратно", nextD: "Тренировка следующей темы →", toTopic: "← К теме", extra: "лишнее слово", best: "лучший" } };
const gdT = () => GDX[grL()] || GDX.uk;
const gdBest = () => { try { return JSON.parse(localStorage.getItem("gram_drill_" + grTL()) || "{}") } catch (e) { return {} } };
/* Тренировка на один раз: если заданий много — каждая грань хотя бы раз, грани с ошибками прошлого раза — ещё раз,
   всего 12–20 заданий (около половины «впиши», по четверти «найди ошибку» и «собери»); «Ещё раз» даёт новый набор */
const gdFacs = () => { try { return JSON.parse(localStorage.getItem("gram_fac_" + grTL()) || "{}") } catch (e) { return {} } };
function gdPick(t) {
  const all = t.drill, nF = (t.facets || []).length, LIM = t.lim || Math.min(20, Math.max(12, nF + 5));
  if (all.length <= LIM) return all;
  const W = { g: .34, e: .17, o: .12, k: .06, m: .06, x: .05, d: .05, s: .04, q: .04, t: .06, u: .06, l: .04, p: .04, w: .04, f: .04 }, K = Object.keys(W).filter(k => all.some(d => d[0] === k));
  const sw = K.reduce((a, k) => a + W[k], 0), want = {}; K.forEach(k => { want[k] = Math.max(1, Math.round(LIM * W[k] / sw)) });
  const fac = d => d[0] === "o" ? d[3] : d[4], last = gdFacs()[t.id] || [], pool = gdShuf(all.map((d, i) => i)), pick = new Set();
  const cnt = k => [...pick].filter(i => all[i][0] === k).length;
  const take = ok => { for (const i of pool) { if (pick.size >= LIM) return false; if (!pick.has(i) && ok(all[i])) { pick.add(i); return true } } return false };
  for (let f = 0; f < nF && pick.size < LIM; f++) {
    const ks = K.slice().sort((a, b) => cnt(a) / want[a] - cnt(b) / want[b]);
    for (const k of ks) if (take(d => fac(d) === f && d[0] === k)) break;
  }
  last.forEach((r, f) => { if (r && r[1] && r[0] < r[1]) take(d => fac(d) === f) });
  for (const k of K) while (pick.size < LIM && cnt(k) < want[k] && take(d => d[0] === k));
  while (pick.size < LIM && take(() => true));
  return gdShuf([...pick]).map(i => all[i]);
}
/* «Почему ошибка?»: из заданий «найди ошибку», которых нет в этом наборе, — до 2; варианты — верная грань и две другие */
function gdZ(t, used) {
  const F = t.facets || []; if (F.length < 3) return [];
  return gdShuf(t.drill.filter(d => d[0] === "e" && !used.includes(d))).slice(0, 2).map(d => {
    const o = gdShuf([d[4], ...gdShuf(F.map((f, i) => i).filter(i => i !== d[4])).slice(0, 2)]);
    return { d, o, a: o.indexOf(d[4]) };
  });
}
function gdH(t, used) {
  if (!window.speechSynthesis && typeof voPlay !== "function") return [];
  return gdShuf(t.drill.filter(d => d[0] === "g" && !used.includes(d) && d[1].split("___").length === 2 && !/[→—]/.test(d[1]))).slice(0, 1);
}
/* «Куда вставить»: слова предложения и место; pos = номер слова, перед которым встаёт вставка (в конце — перед точкой) */
function gdKIns(s, w, pos) { const b = gdBody(s), e = gdEnd(s); b.splice(pos, 0, w); return b.join(" ") + e }
const gdNorm = s => String(s).toLowerCase().replace(/[’‘`´]/g, "'").replace(/ß/g, "ss").replace(/\s+/g, " ").replace(/[.!?,;]+$/, "").trim();
const gdNormS = (s, tl) => { let x = gdNorm(s).replace(/[’‘`´]/g, "'").replace(/[.,!?;:—–«»„“”"()…→]/g, " ").replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue");
  if (tl === "en") x = x.replace(/\bcan't\b/g, "cannot").replace(/\bwon't\b/g, "will not").replace(/\bshan't\b/g, "shall not").replace(/n't\b/g, " not").replace(/\bcannot\b/g, "can not").replace(/'m\b/g, " am").replace(/'re\b/g, " are").replace(/'ll\b/g, " will").replace(/'ve\b/g, " have");
  return x.replace(/\s+/g, " ").trim() };
const gdShuf = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1));[a[i], a[j]] = [a[j], a[i]] } return a };
const gdTok = w => w.replace(/^[.,!?;:—–«»„“”"()]+|[.,!?;:—–«»„“”"()]+$/g, "");
const gdBody = s => s.replace(/[.!?]+$/, "").split(/\s+/);
const gdEnd = s => (s.match(/[.!?]+$/) || [""])[0];
/* задание g: варианты ответа через /, части двух пропусков — через … */
const gdAlts = a => a.split("/").map(x => x.split("…").map(y => y.trim()));
function gdFillG(s, parts) { parts.forEach(p => { s = s.replace("___", p) }); return s }
function gdSay(d) {
  if (d[0] === "g") return gdFillG(d[1], gdAlts(d[2])[0]).replace(/\s*→\s*/g, ". ");
  if (d[0] === "e") { const out = [];   // лишнее слово убираем, а его знак (точку, «!», запятую) отдаём предыдущему слову
    d[1].split(/\s+/).forEach(w => { if (gdTok(w) !== d[2]) return out.push(w); if (d[3]) return out.push(w.replace(d[2], d[3])); const tail = w.slice(w.indexOf(d[2]) + d[2].length); if (tail && out.length) out[out.length - 1] += tail });
    return out.join(" ") }
  if (d[0] === "o") return d[1] + " " + d[2];
  if (d[0] === "k") return gdKIns(d[1], d[2], d[3]);
  if (d[0] === "m") return d[3] === "1" ? d[1] : d[3] === "2" ? d[2] : d[3] === "12" ? d[1] + " " + d[2] : "";
  if (d[0] === "t") return d[3][0];
  if (d[0] === "u") return d[2][0];
  if (d[0] === "w") return d[1];
  if (d[0] === "f") return d[2][d[2].length - 1][1][0];   // цепочка: последний шаг
  if (d[0] === "l") return gdFillG(d[1].replace(/___\s*\([^()]*\)/g, "___"), d[2].map(a => a.split("/")[0]));   // подсказка в скобках не звучит
  if (d[0] === "d") return (d[1] + " " + d[2][d[3]]).replace(/\{[^{}]*\|\|[^{}]*\}/g, "").replace(/\s*;\s*/g, " ").trim();
  return "";
}
/* клавиши с умлаутами: вставляют в последнее поле ввода (на телефоне с украинской раскладкой их нет) */
function gdKeys(tl) {
  if (tl !== "de") return "";
  return `<div class="gdkeys" id="gdkeys">${["ä", "ö", "ü", "ß", "Ä", "Ö", "Ü"].map(k => `<button type="button" data-key="${k}">${k}</button>`).join("")}</div>`;
}

async function viewGramDrill(id, syn) {   // syn — собранная тема: экзамен уровня или «Сравни» (см. viewGramExam, viewGramVs)
  const T = grT(), D = gdT(), tl = grTL(), data = await grLoad(tl), k = syn ? -1 : data.findIndex(t => t.id === id), t = syn || data[k];
  if (!t || !t.drill) { location.hash = "#/gram"; return }
  const lg = grL(), [A, B] = t.cast, F = t.facets || [];
  const DR = gdPick(t), by = k => DR.filter(d => d[0] === k), G = by("g"), E = by("e"), O = by("o"), KK = by("k"), M = by("m"), X = by("x"), DL = by("d"), S = by("s"), QQ = by("q"), TT = by("t"), U = by("u"), L = by("l"), WW = by("w"), FF = by("f"), Z = gdZ(t, E), H = gdH(t, G);
  const Q = t.quiz.map(q => { const o = gdShuf(q[1].map((x, n) => [x, n])); return [q[0], o.map(x => x[0]), o.findIndex(x => x[1] === q[2]), q[3], q[4]] });
  const total = G.length + Q.length + E.length + O.length + KK.length + M.length + X.length + DL.length + Z.length + S.length + QQ.length + TT.length + U.length + L.reduce((a, d) => a + d[2].length, 0) + H.length + WW.length + FF.reduce((a, d) => a + d[2].length, 0) + by("p").reduce((a, d) => a + d[2].length, 0), best = gdBest()[id];
  const rule = (f, d) => d && d.r ? `<b>${esc(d.r[0])}</b> — ${esc(lg === "ru" ? d.r[1] : d.r[2])} <span class="mute">· ${esc(F[f] ? F[f][0] : "")}</span>` : F[f] ? `<b>${esc(F[f][0])}</b> — ${esc(lg === "ru" ? F[f][1] : F[f][2])}` : "";
  let n = 0; const num = () => `<span class="gdn">${++n}</span>`;
  let si = 0; const sec = (i, html) => html ? `<section class="gdsec"><h3><span class="gdsi">${++si}</span>${D.s[i]}</h3>${html}</section>` : "";
  const gHtml = G.map((d, i) => {
    const w = Math.max(...gdAlts(d[2]).map(a => Math.max(...a.map(p => p.length))));
    const s = esc(d[1]).split("___").map((x, j, a) => x + (j < a.length - 1 ? `<input class="gdin" data-g="${i}" data-p="${j}" style="width:${Math.max(3, w + 1.5)}ch" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" aria-label="${i + 1}">` : "")).join("");
    return `<div class="gdi" id="gg${i}">${num()}<div class="gdb"><p class="gds">${s}${d[3] ? ` <span class="gdh">(${esc(d[3])})</span>` : ""}</p><div class="gdw"></div></div></div>`;
  }).join("");
  const qHtml = Q.map((q, i) => `<div class="gdi" id="gq${i}">${num()}<div class="gdb"><p class="gds">${grX(esc(q[0])).replace("___", '<u class="gdgap">&nbsp;?&nbsp;</u>')}</p>
      <div class="gdopts">${q[1].map((o, j) => `<button class="gdo" data-q="${i}" data-j="${j}">${grX(esc(o))}</button>`).join("")}</div><div class="gdw"></div></div></div>`).join("");
  const eHtml = E.map((d, i) => `<div class="gdi" id="ge${i}">${num()}<div class="gdb"><p class="gds gdtoks">${d[1].split(/\s+/).map((w, j) => `<button class="gdt" data-e="${i}" data-w="${esc(gdTok(w))}">${esc(w)}</button>`).join("")}</p><div class="gdw"></div></div></div>`).join("");
  const oHtml = O.map((d, i) => `<div class="gdi" id="go${i}">${num()}<div class="gdb"><p class="gds gdline"><span class="gdpre">${esc(d[1])}</span><span class="gdbuilt" data-o="${i}"></span><span class="gdend">${esc(gdEnd(d[2]))}</span></p>
      <div class="gdpool" data-o="${i}">${gdShuf(gdBody(d[2])).map(w => `<button class="gdw0">${esc(w)}</button>`).join("")}</div><div class="gdw"></div></div></div>`).join("");
  const zHtml = Z.map((z, i) => `<div class="gdi" id="gz${i}">${num()}<div class="gdb"><p class="gds">${z.d[1].split(/\s+/).map(w => gdTok(w) === z.d[2] ? `<span class="gdzbad">${esc(w)}</span>` : esc(w)).join(" ")}</p>
      <div class="gdopts">${z.o.map((f, j) => `<button class="gdo" data-z="${i}" data-j="${j}">${esc(F[f][0])}</button>`).join("")}</div><div class="gdw"></div></div></div>`).join("");
  const kHtml = KK.map((d, i) => { const b = gdBody(d[1]), slot = p => `<button class="gdk" data-k="${i}" data-p="${p}" aria-label="${D.ins} ${p + 1}"></button>`;
    return `<div class="gdi" id="gk${i}">${num()}<div class="gdb"><p class="gds gdkline"><span class="gdkw">${esc(d[2])}</span> → ${b.slice(0, -1).map((w, j) => slot(j) + `<span class="gdkt">${esc(w)}</span>`).join("")}<span class="gdkend">${slot(b.length - 1)}<span class="gdkt">${esc(b[b.length - 1])}</span>${slot(b.length)}${esc(gdEnd(d[1]))}</span></p><div class="gdw"></div></div></div>` }).join("");
  const mHtml = M.map((d, i) => `<div class="gdi" id="gm${i}">${num()}<div class="gdb"><p class="gds gdmline"><span class="gdmn">1</span>${esc(d[1])}</p><p class="gds gdmline"><span class="gdmn">2</span>${esc(d[2])}</p>
      <div class="gdopts">${["1", "2", "12", "0"].map((a, j) => `<button class="gdo" data-m="${i}" data-a="${a}">${D.m[j]}</button>`).join("")}</div><div class="gdw"></div></div></div>`).join("");
  const xHtml = X.map((d, i) => `<div class="gdi" id="gx${i}">${num()}<div class="gdb"><p class="gds">${grX(esc(d[1]))}</p>
      <div class="gdopts">${d[2].map((o, j) => `<button class="gdo gdxo" data-x="${i}" data-j="${j}" aria-pressed="false">${grX(esc(o))}</button>`).join("")}</div><div class="gdw"></div></div></div>`).join("");
  const dHtml = DL.map((d, i) => `<div class="gdi" id="gl${i}">${num()}<div class="gdb"><p class="gds gddl">— ${grX(esc(d[1]))}</p>
      <div class="gdopts">${d[2].map((o, j) => `<button class="gdo" data-l="${i}" data-j="${j}">— ${grX(esc(o))}</button>`).join("")}</div><div class="gdw"></div></div></div>`).join("");
  const field = (id, w) => `<input class="gdin" id="${id}" style="width:${w}" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false">`;
  const sHtml = S.map((d, i) => `<div class="gdi" id="gs${i}">${num()}<div class="gdb"><div class="gdsrows">${d[2].map((w, j) => `<div class="gdsrow"><b class="gdsw">${grX(esc(w[0]))}</b><span class="gdsb">${d[1].map((b, k) => `<button class="gdo gdso" data-s="${i}" data-j="${j}" data-k="${k}">${grX(esc(b))}</button>`).join("")}</span></div>`).join("")}</div><div class="gdw"></div></div></div>`).join("");
  const qHtml2 = QQ.map((d, i) => { const opts = gdShuf(d[2].map((r, k) => k));
    return `<div class="gdi" id="gp${i}">${num()}<div class="gdb">${d[1].map((l, j) => `<div class="gdqrow"><span class="gdql">${grX(esc(l))}</span><select class="gdqs" data-p="${i}" data-j="${j}"><option value="">${D.pick}</option>${opts.map(k => `<option value="${k}">${grX(esc(d[2][k]))}</option>`).join("")}</select></div>`).join("")}<div class="gdw"></div></div></div>` }).join("");
  const tHtml = TT.map((d, i) => `<div class="gdi" id="gt${i}">${num()}<div class="gdb"><p class="gds">${esc(d[1])}</p><p class="gdtask">→ ${grX(esc(d[2]))}</p>${field("ti" + i, "100%")}<div class="gdw"></div></div></div>`).join("");
  const uHtml = U.map((d, i) => `<div class="gdi" id="gu${i}">${num()}<div class="gdb"><p class="gds gdul">${grX(esc(d[1]))}</p>${field("ui" + i, "100%")}<div class="gdw"></div></div></div>`).join("");
  const lHtml = L.map((d, i) => { const w = Math.max(...d[2].map(a => a.length)); let j = 0;
    return `<div class="gdi" id="gL${i}">${num()}<div class="gdb"><p class="gds gdltext">${esc(d[1]).replace(/___/g, () => field(`L${i}_${j++}`, Math.max(4, w + 1.5) + "ch"))}</p><div class="gdw"></div></div></div>` }).join("");
  const P = by("p");
  const pHtml = P.map((d, i) => { const w = Math.max(...d[2].map(r => r[1].split("/")[0].length));
    return `<div class="gdi" id="gP${i}">${num()}<div class="gdb"><p class="gdptitle">${grX(esc(d[1]))}</p><table class="gdptab">${d[2].map((r, j) => `<tr><td>${grX(esc(r[0]))}</td><td>${field(`P${i}_${j}`, Math.max(5, w + 2) + "ch")}</td></tr>`).join("")}</table><div class="gdw"></div></div></div>` }).join("");
  const hHtml = H.map((d, i) => { const w = Math.max(...gdAlts(d[2]).map(a => a[0].length));
    return `<div class="gdi" id="gh${i}">${num()}<div class="gdb"><button class="ghost gdlisten" data-h="${i}">${D.listen}</button><p class="gds">${esc(d[1]).replace("___", field("hi" + i, Math.max(4, w + 1.5) + "ch"))}</p><div class="gdw"></div></div></div>` }).join("");
  const wHtml = WW.map((d, i) => `<div class="gdi" id="gw${i}">${num()}<div class="gdb"><p class="gds">${esc(d[1])}</p>
      <ol class="gdwline" data-w="${i}"></ol><div class="gdwpool" data-w="${i}">${gdShuf(d[2].map((e, j) => j)).map(j => `<button class="gdwe" data-j="${j}">${grX(esc(d[2][j]))}</button>`).join("")}</div><div class="gdw"></div></div></div>`).join("");
  const fHtml = FF.map((d, i) => `<div class="gdi" id="gf${i}">${num()}<div class="gdb"><p class="gds">${esc(d[1])}</p>${d[2].map((st, j) => `<p class="gdtask">${j + 1}. → ${grX(esc(st[0]))}</p>${field(`F${i}_${j}`, "100%")}`).join("")}<div class="gdw"></div></div></div>`).join("");
  app().innerHTML = grHead() + `<div class="gram grdrill">
    <div class="rdhead"><a href="${syn ? "#/gram" : "#/gram/" + id}" class="chip">←</a><b class="rdt">${esc(t.t)}</b><span class="lvb">${t.lv}</span></div>
    <div class="gdintro"><span class="grfaces"><img src="${grSP(A, "wup")}" alt=""><img src="${grSP(B, "idle")}" alt=""></span>
      <div><b>${syn ? syn.head : "💪 " + D.drill}</b> ${syn ? "" : `<a class="chip gdblink" href="#/gram/${id}/blitz">⚡ ${D.blitz}</a>`}<div class="mute small">${total} ${D.tasks}${best ? ` · ${D.best}: ${best[0]}/${best[1]}` : ""}</div>
      <div class="gdfch">${F.map((f, i) => syn && syn.ids ? `<a href="#/gram/${syn.ids[i]}">${esc(f[0])}</a>` : `<span>${esc(f[0])}</span>`).join("")}</div></div></div>
    ${syn && syn.table ? `<details class="gdvstab"><summary>${T.table}</summary><table class="grtab">${syn.table.map(r => `<tr>${r.map(c => `<td>${grX(esc(c))}</td>`).join("")}</tr>`).join("")}</table></details>` : ""}
    ${sec(0, gHtml)}${sec(1, qHtml)}${sec(2, eHtml)}${sec(4, zHtml)}${sec(3, oHtml)}${sec(5, kHtml)}${sec(6, mHtml)}${sec(7, xHtml)}${sec(8, dHtml)}${sec(9, sHtml)}${sec(10, qHtml2)}${sec(15, pHtml)}${sec(14, hHtml)}${sec(13, lHtml)}${sec(16, wHtml)}${sec(11, tHtml)}${sec(17, fHtml)}${sec(12, uHtml)}
    <div class="gdfoot"><button class="main big" id="gdgo">${D.go}</button></div><div id="gdres"></div>${gdKeys(tl)}</div>`;
  const R = { q: {}, e: {}, z: {}, k: {}, m: {}, l: {} }; let checked = false;
  const sayBtn = d => `<button class="say gdsay" data-gsay="${esc(typeof d === "string" ? d : gdSay(d))}" aria-label="🔊">🔊</button>`;
  const why = (box, ok, html) => { box.classList.add(ok ? "ok" : "no"); box.innerHTML = html };
  // выбор: ответ сразу, как в домашнем тесте
  $$(".gdo[data-q]").forEach(b => b.onclick = () => {
    const i = +b.dataset.q, j = +b.dataset.j, q = Q[i], ok = j === q[2]; if (R.q[i] !== undefined) return; R.q[i] = ok;
    $$(`#gq${i} .gdo`).forEach(x => { x.disabled = true; if (+x.dataset.j === q[2]) x.classList.add("ok") }); if (!ok) b.classList.add("no");
    $(`#gq${i}`).classList.add(ok ? "ok" : "no");
    why($(`#gq${i} .gdw`), ok, `${esc(lg === "ru" ? q[3] : q[4])} ${sayBtn(grFull(q[0], t.quiz[i][1][t.quiz[i][2]]))}`);
  });
  // найди ошибку: тоже сразу
  $$(".gdt").forEach(b => b.onclick = () => {
    const i = +b.dataset.e, d = E[i], ok = b.dataset.w === d[2]; if (R.e[i] !== undefined) return; R.e[i] = ok;
    $$(`#ge${i} .gdt`).forEach(x => { x.disabled = true; if (x.dataset.w === d[2]) x.classList.add("bad") }); if (!ok) b.classList.add("miss");
    $(`#ge${i}`).classList.add(ok ? "ok" : "no");
    why($(`#ge${i} .gdw`), ok, `<s>${esc(d[2])}</s> → <b>${d[3] ? esc(d[3]) : D.extra}</b> · ${rule(d[4], d)} ${sayBtn(d)}`);
  });
  // почему ошибка: сразу
  const zShow = (i, j) => { const z = Z[i], ok = j === z.a; R.z[i] = ok;
    $$(`#gz${i} .gdo`).forEach(x => { x.disabled = true; if (+x.dataset.j === z.a) x.classList.add("ok"); else if (+x.dataset.j === j) x.classList.add("no") });
    $(`#gz${i}`).classList.add(ok ? "ok" : "no"); why($(`#gz${i} .gdw`), ok, `${j < 0 ? D.left + " · " : ""}<s>${esc(z.d[2])}</s> → <b>${z.d[3] ? esc(z.d[3]) : D.extra}</b> · ${rule(z.d[4], z.d)} ${sayBtn(z.d)}`) };
  $$(".gdo[data-z]").forEach(b => b.onclick = () => { const i = +b.dataset.z; if (R.z[i] === undefined) zShow(i, +b.dataset.j) });
  // куда вставить: сразу; верно — основное место или одно из других допустимых
  const kShow = (i, p) => { const d = KK[i], good = [d[3], ...(d[5] || [])], ok = good.includes(p); R.k[i] = ok;
    $$(`#gk${i} .gdk`).forEach(x => { x.disabled = true; if (+x.dataset.p === d[3]) { x.classList.add("ok"); x.textContent = d[2] } else if (+x.dataset.p === p) x.classList.add("no") });
    $(`#gk${i}`).classList.add(ok ? "ok" : "no"); why($(`#gk${i} .gdw`), ok, `${p < 0 ? D.left + " · " : ""}<b>${esc(gdKIns(d[1], d[2], d[3]))}</b> · ${rule(d[4], d)} ${sayBtn(d)}`) };
  $$(".gdk").forEach(b => b.onclick = () => { const i = +b.dataset.k; if (R.k[i] === undefined) kShow(i, +b.dataset.p) });
  // что правильно: сразу
  const mShow = (i, a) => { const d = M[i], ok = a === d[3]; R.m[i] = ok;
    $$(`#gm${i} .gdo`).forEach(x => { x.disabled = true; if (x.dataset.a === d[3]) x.classList.add("ok"); else if (x.dataset.a === a) x.classList.add("no") });
    $$(`#gm${i} .gdmline`).forEach((x, j) => x.classList.add(d[3].includes(String(j + 1)) ? "ok" : "no"));
    $(`#gm${i}`).classList.add(ok ? "ok" : "no"); why($(`#gm${i} .gdw`), ok, `${a === null ? D.left + " · " : ""}${d[3] === "12" ? D.both + " · " : d[3] === "0" ? D.none + " · " : ""}${rule(d[4], d)} ${gdSay(d) ? sayBtn(d) : ""}`) };
  $$(".gdo[data-m]").forEach(b => b.onclick = () => { const i = +b.dataset.m; if (R.m[i] === undefined) mShow(i, b.dataset.a) });
  // корзины: в каждой строке — одна выбранная корзина
  $$(".gdso").forEach(b => b.onclick = () => { if (checked) return; $$(`.gdso[data-s="${b.dataset.s}"][data-j="${b.dataset.j}"]`).forEach(x => x.classList.toggle("on", x === b)) });
  $$(".gdlisten").forEach(b => b.onclick = () => grSpeak(gdSay(H[+b.dataset.h]), tl, .9, A));
  // отметь все верные: переключатели, проверка по кнопке «Проверить»
  $$(".gdxo").forEach(b => b.onclick = () => { if (checked) return; const on = b.classList.toggle("on"); b.setAttribute("aria-pressed", on) });
  // ответ в диалоге: сразу
  const lShow = (i, j) => { const d = DL[i], ok = j === d[3]; R.l[i] = ok;
    $$(`#gl${i} .gdo`).forEach(x => { x.disabled = true; if (+x.dataset.j === d[3]) x.classList.add("ok"); else if (+x.dataset.j === j) x.classList.add("no") });
    $(`#gl${i}`).classList.add(ok ? "ok" : "no"); why($(`#gl${i} .gdw`), ok, `${j < 0 ? D.left + " · " : ""}${rule(d[4], d)} ${sayBtn(d)}`) };
  $$(".gdo[data-l]").forEach(b => b.onclick = () => { const i = +b.dataset.l; if (R.l[i] === undefined) lShow(i, +b.dataset.j) });
  // собери: слово из набора → в строку, из строки → обратно
  $$(".gdpool").forEach(p => p.onclick = e => { const w = e.target.closest(".gdw0"); if (!w || checked) return; $(`.gdbuilt[data-o="${p.dataset.o}"]`).appendChild(w) });
  $$(".gdbuilt").forEach(p => p.onclick = e => { const w = e.target.closest(".gdw0"); if (!w || checked) return; $(`.gdpool[data-o="${p.dataset.o}"]`).appendChild(w) });
  // шкала времени: событие из набора → в список по порядку, из списка → обратно
  $$(".gdwpool").forEach(p => p.onclick = e => { const w = e.target.closest(".gdwe"); if (!w || checked) return; const li = document.createElement("li"); li.appendChild(w); $(`.gdwline[data-w="${p.dataset.w}"]`).appendChild(li) });
  $$(".gdwline").forEach(p => p.onclick = e => { const w = e.target.closest(".gdwe"); if (!w || checked) return; const li = w.parentNode; $(`.gdwpool[data-w="${p.dataset.w}"]`).appendChild(w); li.remove() });
  // поля ввода: Enter — к следующему; клавиши умлаутов вставляют в последнее поле
  let last = null; const ins = $$(".gdin");
  ins.forEach((x, i) => { x.onfocus = () => { last = x; const kb = $("#gdkeys"); if (kb) kb.classList.add("on") }; x.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); (ins[i + 1] || $("#gdgo")).focus() } } });
  $$("[data-key]").forEach(b => { b.onmousedown = e => e.preventDefault(); b.onclick = () => { if (!last || last.disabled) return; const s = last.selectionStart ?? last.value.length; last.value = last.value.slice(0, s) + b.dataset.key + last.value.slice(last.selectionEnd ?? s); last.focus(); last.setSelectionRange(s + 1, s + 1) } });
  $(".grdrill").onclick = e => { const s = e.target.closest("[data-gsay]"); if (s) grSpeak(s.dataset.gsay, tl, .9, A) };
  $("#gdgo").onclick = () => {
    if (checked) return; checked = true; const fs = F.map(() => [0, 0]); let sc = 0;
    const mark = (f, ok) => { if (fs[f]) { fs[f][1]++; if (ok) fs[f][0]++ } if (ok) sc++ };
    G.forEach((d, i) => {
      const inp = $$(`#gg${i} .gdin`), got = inp.map(x => gdNorm(x.value)), alt = gdAlts(d[2]);
      const ok = alt.some(a => a.every((p, j) => gdNorm(p) === got[j])); mark(d[4], ok);
      inp.forEach(x => { x.disabled = true; x.classList.add(ok ? "ok" : "no") }); $(`#gg${i}`).classList.add(ok ? "ok" : "no");
      why($(`#gg${i} .gdw`), ok, `${ok ? "" : `${D.fix}: <b>${esc(alt[0].join(" … "))}</b>${alt.length > 1 ? ` <span class="mute">(${alt.slice(1).map(a => esc(a.join(" … "))).join(", ")})</span>` : ""} · `}${rule(d[4], d)} ${sayBtn(d)}`);
    });
    Q.forEach((q, i) => { if (R.q[i] === undefined) { $$(`#gq${i} .gdo`).forEach(x => { x.disabled = true; if (+x.dataset.j === q[2]) x.classList.add("ok") }); $(`#gq${i}`).classList.add("no"); why($(`#gq${i} .gdw`), false, `${D.left} · ${esc(lg === "ru" ? q[3] : q[4])}`); R.q[i] = false } if (R.q[i]) sc++ });
    E.forEach((d, i) => { if (R.e[i] === undefined) { $$(`#ge${i} .gdt`).forEach(x => { x.disabled = true; if (x.dataset.w === d[2]) x.classList.add("bad") }); $(`#ge${i}`).classList.add("no"); why($(`#ge${i} .gdw`), false, `${D.left} · <s>${esc(d[2])}</s> → <b>${d[3] ? esc(d[3]) : D.extra}</b> · ${rule(d[4], d)} ${sayBtn(d)}`); R.e[i] = false } mark(d[4], R.e[i]) });
    O.forEach((d, i) => {
      const got = $$(`.gdbuilt[data-o="${i}"] .gdw0`).map(x => x.textContent).join(" "), ok = [d[2], ...(d[4] || [])].some(a => gdNorm(a.replace(/[.!?]+$/, "")) === gdNorm(got)); mark(d[3], ok);
      $(`#go${i}`).classList.add(ok ? "ok" : "no"); $(`.gdpool[data-o="${i}"]`).remove();
      why($(`#go${i} .gdw`), ok, `${ok ? "" : `${D.fix}: <b>${esc(d[1] + " " + d[2])}</b> · `}${rule(d[3], d)} ${sayBtn(d)}`);
    });
    Z.forEach((z, i) => { if (R.z[i] === undefined) zShow(i, -1); mark(z.d[4], R.z[i]) });
    KK.forEach((d, i) => { if (R.k[i] === undefined) kShow(i, -1); mark(d[4], R.k[i]) });
    M.forEach((d, i) => { if (R.m[i] === undefined) mShow(i, null); mark(d[4], R.m[i]) });
    X.forEach((d, i) => {
      const on = $$(`#gx${i} .gdxo`).map(x => x.classList.contains("on")), ok = on.every((v, j) => v === d[3].includes(j)); mark(d[4], ok);
      $$(`#gx${i} .gdxo`).forEach((x, j) => { x.disabled = true; const good = d[3].includes(j); if (good) x.classList.add("ok"); else if (on[j]) x.classList.add("no") });
      $(`#gx${i}`).classList.add(ok ? "ok" : "no"); why($(`#gx${i} .gdw`), ok, `${ok ? "" : `${D.fix}: <b>${d[3].map(j => grX(esc(d[2][j]))).join(", ")}</b> · `}${rule(d[4], d)}`);
    });
    DL.forEach((d, i) => { if (R.l[i] === undefined) lShow(i, -1); mark(d[4], R.l[i]) });
    S.forEach((d, i) => {
      let ok = true;
      d[2].forEach((w, j) => { const on = $(`.gdso.on[data-s="${i}"][data-j="${j}"]`), got = on ? +on.dataset.k : -1; if (got !== w[1]) ok = false;
        $$(`.gdso[data-s="${i}"][data-j="${j}"]`).forEach(x => { x.disabled = true; if (+x.dataset.k === w[1]) x.classList.add("ok"); else if (+x.dataset.k === got) x.classList.add("no") }) });
      mark(d[4], ok); $(`#gs${i}`).classList.add(ok ? "ok" : "no"); why($(`#gs${i} .gdw`), ok, rule(d[4], d));
    });
    QQ.forEach((d, i) => {
      let ok = true;
      $$(`.gdqs[data-p="${i}"]`).forEach(x => { const j = +x.dataset.j, good = x.value !== "" && +x.value === j; if (!good) ok = false; x.disabled = true; x.classList.add(good ? "ok" : "no");
        if (!good) x.insertAdjacentHTML("afterend", `<span class="gdqfix">→ ${grX(esc(d[2][j]))}</span>`) });
      mark(d[4], ok); $(`#gp${i}`).classList.add(ok ? "ok" : "no"); why($(`#gp${i} .gdw`), ok, rule(d[4], d));
    });
    const whole = (box, inp, refs, f, d) => { const ok = refs.some(r => gdNormS(r, tl) === gdNormS(inp.value, tl)); mark(f, ok); inp.disabled = true; inp.classList.add(ok ? "ok" : "no"); box.classList.add(ok ? "ok" : "no");
      why($(".gdw", box), ok, `${ok ? "" : `${inp.value.trim() ? "" : D.left + " · "}${D.fix}: <b>${esc(refs[0])}</b>${refs.length > 1 ? ` <span class="mute">(${refs.slice(1).map(esc).join(" · ")})</span>` : ""} · `}${rule(f, d)} ${sayBtn(d)}`) };
    TT.forEach((d, i) => whole($(`#gt${i}`), $(`#ti${i}`), d[3], d[4], d));
    U.forEach((d, i) => whole($(`#gu${i}`), $(`#ui${i}`), d[2], d[4], d));
    L.forEach((d, i) => {
      let all = true;
      d[2].forEach((a, j) => { const inp = $(`#L${i}_${j}`), ok = a.split("/").some(x => gdNorm(x) === gdNorm(inp.value)); mark(d[4], ok); if (!ok) all = false;
        inp.disabled = true; inp.classList.add(ok ? "ok" : "no"); if (!ok) inp.insertAdjacentHTML("afterend", `<sup class="gdlfix">${esc(a.split("/")[0])}</sup>`) });
      $(`#gL${i}`).classList.add(all ? "ok" : "no"); why($(`#gL${i} .gdw`), all, `${rule(d[4], d)} ${sayBtn(d)}`);
    });
    P.forEach((d, i) => {
      let all = true;
      d[2].forEach((r, j) => { const inp = $(`#P${i}_${j}`), ok = r[1].split("/").some(x => gdNorm(x) === gdNorm(inp.value)); mark(d[4], ok); if (!ok) all = false;
        inp.disabled = true; inp.classList.add(ok ? "ok" : "no"); if (!ok) inp.insertAdjacentHTML("afterend", ` <span class="gdqfix">${esc(r[1].split("/")[0])}</span>`) });
      $(`#gP${i}`).classList.add(all ? "ok" : "no"); why($(`#gP${i} .gdw`), all, rule(d[4], d));
    });
    WW.forEach((d, i) => {
      const got = $$(`.gdwline[data-w="${i}"] .gdwe`).map(x => +x.dataset.j), ok = got.length === d[2].length && got.every((j, k) => j === k); mark(d[4], ok);
      $(`.gdwpool[data-w="${i}"]`).remove(); $(`#gw${i}`).classList.add(ok ? "ok" : "no");
      why($(`#gw${i} .gdw`), ok, `${ok ? "" : `${D.fix}: <b>${d[2].map(e => grX(esc(e))).join(" → ")}</b> · `}${rule(d[4], d)} ${sayBtn(d)}`);
    });
    FF.forEach((d, i) => {
      let all = true;
      d[2].forEach((st, j) => { const inp = $(`#F${i}_${j}`), ok = st[1].some(r => gdNormS(r, tl) === gdNormS(inp.value, tl)); mark(d[4], ok); if (!ok) all = false;
        inp.disabled = true; inp.classList.add(ok ? "ok" : "no"); if (!ok) inp.insertAdjacentHTML("afterend", `<div class="gdffix">${esc(st[1][0])}</div>`) });
      $(`#gf${i}`).classList.add(all ? "ok" : "no"); why($(`#gf${i} .gdw`), all, `${rule(d[4], d)} ${sayBtn(d)}`);
    });
    H.forEach((d, i) => {
      const inp = $(`#hi${i}`), alt = gdAlts(d[2]), ok = alt.some(a => gdNorm(a[0]) === gdNorm(inp.value)); mark(d[4], ok);
      inp.disabled = true; inp.classList.add(ok ? "ok" : "no"); $(`#gh${i}`).classList.add(ok ? "ok" : "no");
      why($(`#gh${i} .gdw`), ok, `${ok ? "" : `${D.fix}: <b>${esc(alt[0][0])}</b> · `}${rule(d[4], d)} ${sayBtn(d)}`);
    });
    const kb = $("#gdkeys"); if (kb) kb.remove();
    const fa = gdFacs(); fa[id] = fs; try { localStorage.setItem("gram_fac_" + tl, JSON.stringify(fa)) } catch (e) { }
    const b = gdBest(); if (!b[id] || sc > b[id][0]) { b[id] = [sc, total]; try { localStorage.setItem("gram_drill_" + tl, JSON.stringify(b)) } catch (e) { } }
    if (window.sitePts) sitePts.add(`gram:${tl}:${id}:drill:${new Date().toISOString().slice(0, 10)}`, sc, t.t);       // ⭐ баллы сайта: верные ответы, раз в день на тему
    const nx = syn ? null : data[k + 1], pc = sc / total;
    $("#gdgo").remove();
    $("#gdres").innerHTML = `<div class="gdres"><div class="gdhead"><img src="${grSP(pc >= .7 ? A : B, pc >= .7 ? "cheer" : "oops")}" alt=""><div><div class="mute small">${D.res}</div><b class="gdsc">${sc} ${T.of} ${total}${sc === total ? " 🎉" : ""}</b></div></div>
      ${F.length ? `<h3>${syn && syn.ids ? D.topics : D.facets}</h3><div class="gdfacets">${F.map((f, i) => { const [a, c] = fs[i], cls = !c ? "" : a === c ? "ok" : a === 0 ? "no" : "mid"; return `<div class="gdf ${cls}"><span class="gdfs">${a}/${c}</span><div><b>${esc(f[0])}</b><div class="small">${esc(lg === "ru" ? f[1] : f[2])}</div>${syn && syn.ids ? `<a class="gdflink" href="#/gram/${syn.ids[i]}/test">💪 ${D.drill} →</a>` : ""}</div></div>` }).join("")}</div>` : ""}
      <div class="row"><button class="ghost" id="gdre">${T.again}</button><a class="btn ghost" href="${syn ? "#/gram" : "#/gram/" + id}">${syn ? T.back : D.toTopic}</a>${nx ? `<a class="main btn" href="#/gram/${nx.id}/test">${D.nextD}</a>` : ""}</div></div>`;
    $("#gdre").onclick = () => { window.scrollTo(0, 0); syn ? viewGram(["gram", id]) : viewGramDrill(id) };
    $("#gdres").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
  };
}

async function viewGramTopic(id) {
  const T = grT(), tl = grTL(), data = await grLoad(tl), k = data.findIndex(t => t.id === id), t = data[k];
  if (!t) { location.hash = "#/gram"; return }
  const lg = grL(), [A, B] = t.cast;
  app().innerHTML = grHead() + `<div class="gram grtopic"><div class="rdhead"><a href="#/gram" class="chip">←</a><b class="rdt">${esc(t.t)}</b><span class="lvb">${t.lv}</span>${t.drill ? `<a class="chip grdlink" href="#/gram/${id}/test">💪 ${gdT().drill}</a><a class="chip grdlink" href="#/gram/${id}/blitz">⚡ ${gdT().blitz}</a>` : ""}</div>
    <div class="grstage"><div class="grbubble" id="gb"></div>
      <img class="grwho l" id="wa" src="${grSP(A, "idle")}" alt=""><img class="grwho r" id="wb" src="${grSP(B, "idle")}" alt=""></div>
    <div id="gx"></div><p class="mute small grtap" id="gtap">${T.tap}</p><div id="gq"></div></div>`;
  const who = n => n ? B : A, im = n => $(n ? "#wb" : "#wa");
  const pose = (n, st) => { im(n).src = grSP(who(n), st); im(1 - n).src = grSP(who(1 - n), "idle") };
  let i = 0;
  const show = () => {
    if (i >= t.lines.length) return table();
    const [n, ru, uk, ex] = t.lines[i]; pose(n, "talk");
    const gb = $("#gb"); gb.className = "grbubble " + (n ? "r" : "l"); gb.innerHTML = esc(lg === "ru" ? ru : uk); gb.style.animation = "none"; gb.offsetHeight; gb.style.animation = "";
    $("#gx").innerHTML = ex ? `<div class="grex"><span>${grMark(ex)}</span><button class="say" id="gsay">🔊</button></div>` : "";
    if (ex) { grSpeak(ex, tl, .9, who(n)); $("#gsay").onclick = e => { e.stopPropagation(); grSpeak(ex, tl, .75, who(n)) } }
    i++;
  };
  const table = () => {
    pose(0, "wup"); $("#gb").className = "grbubble l"; $("#gb").innerHTML = "📋 " + T.table; $("#gtap").remove();
    $("#gx").innerHTML = `<table class="grtab">${t.table.map(r => `<tr>${r.map(c => `<td>${grX(esc(c))}</td>`).join("")}</tr>`).join("")}</table><div class="row grgo"><button class="ghost big" id="gch">${gdT().quick}</button>${t.drill ? `<a class="main btn big" href="#/gram/${id}/test">💪 ${gdT().drill} · ${t.drill.length + t.quiz.length}</a>` : ""}</div>`;
    $(".grstage").onclick = null; $("#gch").onclick = () => quiz(0, 0);
  };
  const quiz = (q, sc) => {
    if (q >= t.quiz.length) return finish(sc);
    const [s, opts, ok, wr, wu] = t.quiz[q];
    pose(1, "idle"); $("#gb").className = "grbubble r"; $("#gb").innerHTML = `${q + 1} / ${t.quiz.length}`;
    $("#gx").innerHTML = ""; $("#gq").innerHTML = `<div class="grq">${grX(esc(s)).replace("___", "<u>&nbsp;?&nbsp;</u>")}</div><div class="gropts">${opts.map((o, n) => `<button class="gro" data-n="${n}">${grX(esc(o))}</button>`).join("")}</div><p class="grwhy" id="gw"></p>`;
    $$(".gro").forEach(b => b.onclick = () => {
      const n = +b.dataset.n, good = n === ok; $$(".gro").forEach(x => { x.disabled = true; if (+x.dataset.n === ok) x.classList.add("ok") }); if (!good) b.classList.add("no");
      pose(good ? 0 : 1, good ? "cheer" : "oops"); const pick = a => a[Math.floor(Math.random()*a.length)];
      $("#gb").className = "grbubble " + (good ? "l" : "r"); $("#gb").innerHTML = (good ? pick(T.ok) : pick(T.no));
      $("#gw").innerHTML = `${esc(lg === "ru" ? wr : wu)}`; grSpeak(grFull(s, opts[ok]), tl, .9, A);
      $("#gq").insertAdjacentHTML("beforeend", `<button class="main" id="gn">${T.next} →</button>`); $("#gn").onclick = () => quiz(q + 1, sc + (good ? 1 : 0));
    });
  };
  const finish = sc => {
    const d = grDone(); d[t.id] = Math.max(sc, d[t.id] || 0); try { localStorage.setItem("gram_done_" + tl, JSON.stringify(d)) } catch (e) { }
    if (window.sitePts) sitePts.add(`gram:${tl}:${t.id}:quick:${new Date().toISOString().slice(0, 10)}`, sc, t.t);
    pose(0, "cheer"); im(1).src = grSP(B, sc >= 4 ? "cheer" : "idle");
    $("#gb").className = "grbubble l"; $("#gb").innerHTML = `${T.score}: ${sc} ${T.of} ${t.quiz.length}${sc === 5 ? " 🎉" : ""}`;
    const nx = data[k + 1];
    $("#gq").innerHTML = `<div class="row"><button class="ghost" id="gr">${T.again}</button><a class="btn ghost" href="#/gram">${T.back}</a>${t.drill ? `<a class="main btn" href="#/gram/${id}/test">💪 ${gdT().drill}</a>` : ""}${nx ? `<a class="btn ghost" href="#/gram/${nx.id}">${T.nextT}</a>` : ""}</div>`;
    $("#gr").onclick = () => viewGramTopic(id);
  };
  $(".grstage").onclick = show; $("#gtap").onclick = show; show();
  if (typeof gtxChip === "function") gtxChip(id);
}

/* «Гёте»: раздел готовится — персонаж объясняет, что здесь будет и чем заняться сейчас */
function viewGoethe() {
  const lg = grL(), ru = lg === "ru";
  app().innerHTML = grHead() + `<div class="gram"><div class="grhd"><div><h1>${ru ? "Экзамены" : "Іспити"}</h1><p class="mute">${ru ? "Goethe · DTZ · MSA · RSA · ЕПД — уроки подготовки" : "Goethe · DTZ · MSA · RSA · ЕПД — уроки підготовки"}</p></div></div>
    <div class="grstage small"><div class="grbubble l">${ru ? "Я Игорь. Здесь уроки подготовки к экзаменам — открывай свой урок." : "Я Ігор. Тут уроки підготовки до іспитів — відкривай свій урок."}</div>
      <img class="grwho l" src="img/loc/sp/igor_talk.webp" alt=""><img class="grwho r" src="img/loc/sp/nika_idle.webp" alt=""></div>
    <div id="gdtz"></div></div>`;
  goetheLessons(ru);
}

/* «Гёте»: уроки курса DTZ B1 (и другие экзаменационные) — из lessons.json (sec: "goethe"; кладёт tools/lesson_publish.py) */
function goetheLessons(ru) {
  const box = document.getElementById("gdtz"); if (!box) return;
  fetch("../lessons.json", { cache: "no-cache" }).then(r => r.ok ? r.json() : []).then(ls => {
    ls = ls.filter(l => l.sec === "goethe" || /^(dtz|epd|msa|rsa|gb2t|goethe)/i.test(l.slug || "")); if (!ls.length || !document.body.contains(box)) return;
    const T = ru ? { h: "Уроки подготовки к экзаменам", s: "Lesen, Hören, Schreiben и Sprechen в формате экзамена", p: "Часть", hw: "Домашка" }
                 : { h: "Уроки підготовки до іспитів", s: "Lesen, Hören, Schreiben і Sprechen у форматі іспиту", p: "Частина", hw: "Домашка" };
    const chip = "display:inline-block;padding:4px 12px;margin:4px 6px 0 0;border:1.5px solid var(--acc);border-radius:14px;color:var(--acc);text-decoration:none;font-weight:600;font-size:14px;background:#fff";
    box.innerHTML = `<div class="gx-h" style="margin:12px 0 4px"><b style="font-size:19px">🎯 ${T.h}</b><div class="mute small">${T.s}</div></div>` + ls.map(l => {
      const u = "../lessons/" + encodeURIComponent(l.slug) + "/";
      return `<div class="gx-l" data-slug="${esc(l.slug)}" style="background:#fff;border:1px solid #E2E5EE;border-left:6px solid var(--acc);border-radius:14px;padding:10px 14px;margin:8px 0">
        <a href="${u}" style="color:inherit;text-decoration:none"><b>${esc(l.title)}</b><div class="mute small">${esc([l.stufe, l.date_h].filter(Boolean).join(" · "))}</div></a>
        <div>${[1, 2, 3].filter(k => l["part" + k]).map(k => `<a style="${chip}" href="${u}part${k}.html">${T.p} ${k}</a>`).join("")}${l.hw ? `<a style="${chip};background:var(--acc);color:#fff" href="${esc(l.hw)}">${T.hw}</a>` : ""}</div></div>`;
    }).join("");
    const b = document.querySelector(".grstage .grbubble");
    if (b) b.textContent = ru ? "Я Игорь. Здесь уроки подготовки к экзаменам — Goethe, DTZ, MSA, RSA, ЕПД: каждый в формате экзамена и с домашним тестом."
                              : "Я Ігор. Тут уроки підготовки до іспитів — Goethe, DTZ, MSA, RSA, ЕПД: кожен у форматі іспиту та з домашнім тестом.";
  }).catch(() => { });
}

/* ---------- ⚡ Блиц: 60 секунд «верно / ошибка»; предложения — из заданий «найди ошибку» (до и после исправления), «что правильно» и быстрого теста ---------- */
const gbBest = () => { try { return JSON.parse(localStorage.getItem("gram_blitz_" + grTL()) || "{}") } catch (e) { return {} } };
function gbPool(t) {
  const out = [], seen = new Set(), add = (s, ok, f, fix) => { s = grX(String(s)).replace(/\s+/g, " ").trim(); if (!s || seen.has(s) || /___|…|→/.test(s)) return; seen.add(s); out.push({ s, ok, f, fix }) };
  t.drill.forEach(d => {
    if (d[0] === "e") { add(d[1], false, d[4], gdSay(d)); add(gdSay(d), true, d[4]) }
    if (d[0] === "m") { add(d[1], d[3].includes("1"), d[4], d[3] === "2" ? d[2] : ""); add(d[2], d[3].includes("2"), d[4], d[3] === "1" ? d[1] : "") }
  });
  t.quiz.forEach(q => { const good = q[0].replace("___", q[1][q[2]]); add(good, true, -1); const bad = q[1].filter((o, k) => k !== q[2]); if (bad.length) add(q[0].replace("___", bad[Math.floor(Math.random() * bad.length)]), false, -1, good) });
  return gdShuf(out);
}
async function viewGramBlitz(id) {
  const T = grT(), D = gdT(), tl = grTL(), data = await grLoad(tl), t = data.find(x => x.id === id);
  if (!t || !t.drill) { location.hash = "#/gram"; return }
  const lg = grL(), [A, B] = t.cast, F = t.facets || [], best = gbBest()[id];
  const rule = f => F[f] ? `<b>${esc(F[f][0])}</b> — ${esc(lg === "ru" ? F[f][1] : F[f][2])}` : "";
  app().innerHTML = grHead() + `<div class="gram gbz"><div class="rdhead"><a href="#/gram/${id}/test" class="chip">←</a><b class="rdt">${esc(t.t)}</b><span class="lvb">${t.lv}</span></div>
    <div class="gdintro"><span class="grfaces"><img src="${grSP(A, "wup")}" alt=""><img src="${grSP(B, "idle")}" alt=""></span><div><b>⚡ ${D.blitz}</b><div class="mute small">${D.bsub}${best ? ` · ${D.best}: ${best}` : ""}</div></div></div>
    <div id="gbx"><button class="main big" id="gbgo">${D.bstart}</button></div></div>`;
  $("#gbgo").onclick = () => {
    const pool = gbPool(t); let i = 0, sc = 0, n = 0, end = Date.now() + 60000, timer = null, busy = false; const miss = [];
    const box = $("#gbx");
    const finish = () => {
      clearInterval(timer); document.onkeydown = null;
      const b = gbBest(); if (!b[id] || sc > b[id]) { b[id] = sc; try { localStorage.setItem("gram_blitz_" + tl, JSON.stringify(b)) } catch (e) { } }
      if (window.sitePts) sitePts.add(`gram:${tl}:${id}:blitz:${new Date().toISOString().slice(0, 10)}`, sc, t.t);
      box.innerHTML = `<div class="gdres"><div class="gdhead"><img src="${grSP(sc >= n * .8 ? A : B, sc >= n * .8 ? "cheer" : "oops")}" alt=""><div><div class="mute small">${D.res}</div><b class="gdsc">${sc} ${T.of} ${n}</b></div></div>
        <h3>${D.bmiss}</h3>${miss.length ? `<div class="gdfacets">${miss.map(m => `<div class="gdf no"><span class="gdfs">${m.ok ? "✓" : "✗"}</span><div><b>${esc(m.s)}</b><div class="small">${m.ok ? D.bright : D.bwrong}${m.fix ? ` → <b>${esc(m.fix)}</b>` : ""}${m.f >= 0 ? ` · ${rule(m.f)}` : ""}</div></div></div>`).join("")}</div>` : `<p>${D.bnone} 🎉</p>`}
        <div class="row"><button class="ghost" id="gbre">${T.again}</button><a class="btn ghost" href="#/gram/${id}/test">💪 ${D.drill}</a><a class="btn ghost" href="#/gram/${id}">${D.toTopic}</a></div></div>`;
      $("#gbre").onclick = () => viewGramBlitz(id);
    };
    const show = () => {
      if (Date.now() >= end || i >= pool.length) return finish();
      const it = pool[i];
      box.innerHTML = `<div class="gbcard"><div class="gbtime"><i id="gbbar"></i></div><p class="gbs">${esc(it.s)}</p>
        <div class="gbbtns"><button class="gbb gbok" data-a="1">${D.bok}</button><button class="gbb gbno" data-a="0">${D.bno}</button></div><div class="mute small">${sc} / ${n}</div></div>`;
      const ans = a => { if (busy) return; busy = true; const ok = (a === "1") === it.ok; n++; if (ok) sc++; else miss.push(it);
        const c = $(".gbcard"); if (c) c.classList.add(ok ? "ok" : "no"); setTimeout(() => { busy = false; i++; show() }, ok ? 250 : 650) };
      $$(".gbb").forEach(b => b.onclick = () => ans(b.dataset.a));
      document.onkeydown = e => { if (!$(".gbcard")) { document.onkeydown = null; return } if (e.key === "ArrowLeft" || e.key === "1") ans("1"); if (e.key === "ArrowRight" || e.key === "0") ans("0") };
    };
    timer = setInterval(() => { const bar = $("#gbbar"); if (bar) bar.style.width = Math.max(0, (end - Date.now()) / 600) + "%"; if (Date.now() >= end && !busy) finish() }, 200);
    show();
  };
}
