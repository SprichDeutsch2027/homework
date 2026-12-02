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
async function grLoad(tl) { if (typeof voLoad === "function") voLoad(tl); if (!GR.data[tl]) GR.data[tl] = await fetch(`data/gram/${tl}.json`, { cache: "no-cache" }).then(r => r.json()).catch(() => []); return GR.data[tl] }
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
  if (parts[1]) return parts[2] === "test" ? viewGramDrill(parts[1]) : viewGramTopic(parts[1]);
  const T = grT(), tl = grTL(), data = await grLoad(tl), done = grDone(), dbest = gdBest();
  const lv = [...new Set(data.map(t => t.lv))];
  app().innerHTML = grHead() + `<div class="gram">
    <div class="grhd"><div><h1>${T.title}</h1><p class="mute">${T.sub}</p></div>
      <div class="grlang"><button class="tog ${tl === "de" ? "on" : ""}" data-tl="de">🇩🇪</button><button class="tog ${tl === "en" ? "on" : ""}" data-tl="en">🇬🇧</button></div></div>
    ${lv.length > 1 ? `<nav class="grjump">${lv.map(l => `<button class="tog" data-lv="${l}">${l}</button>`).join("")}</nav>` : ""}
    ${lv.map(l => `<h3 class="grlv" id="lv-${l}">${l}</h3><div class="grlist">${data.filter(t => t.lv === l).map(t => `<a class="grcard" href="#/gram/${t.id}">
      <span class="grfaces"><img src="${grSP(t.cast[0], "idle")}" alt=""><img src="${grSP(t.cast[1], "idle")}" alt=""></span>
      <b>${esc(t.t)}</b><small>${esc(t[grL()] || t.uk)}</small>${done[t.id] !== undefined ? `<i class="grok">${T.done} ${done[t.id]}/5</i>` : ""}${dbest[t.id] ? `<i class="grdok">💪 ${dbest[t.id][0]}/${dbest[t.id][1]}</i>` : ""}</a>`).join("")}</div>`).join("")}</div>`;
  $$("[data-tl]").forEach(b => b.onclick = () => { GR.tl = b.dataset.tl; viewGram(["gram"]) });
  $$("[data-lv]").forEach(b => b.onclick = () => { const h = $("#lv-" + b.dataset.lv); if (h) h.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" }) });
}

/* ---------- Тренировка: большой тест темы, как домашний тест урока (впиши, выбери, найди ошибку, собери) ---------- */
const GDX = {
  uk: { drill: "Тренування", tasks: "завдань", s: ["Впиши правильну форму", "Обери варіант", "Знайди помилку: торкнись неправильного слова", "Склади речення: торкайся слів по порядку", "Чому помилка? Обери правило", "Куди вставити слово? Торкнись місця", "Що правильно?", "Познач усі правильні", "Відповідь у діалозі"], m: ["Перше", "Друге", "Обидва", "Жодне"], both: "обидва правильні", none: "обидва неправильні", ins: "вставити",
        go: "Перевірити", left: "без відповіді", fix: "Правильно", facets: "Грані правила", res: "Результат", quick: "Швидкий тест · 5", hint: "торкнись слова, щоб повернути його назад", nextD: "Тренування наступної теми →", toTopic: "← До теми", extra: "зайве слово", best: "найкраще" },
  ru: { drill: "Тренировка", tasks: "заданий", s: ["Впиши правильную форму", "Выбери вариант", "Найди ошибку: тапни неправильное слово", "Составь предложение: тапай слова по порядку", "Почему ошибка? Выбери правило", "Куда вставить слово? Тапни место", "Что правильно?", "Отметь все верные", "Ответ в диалоге"], m: ["Первое", "Второе", "Оба", "Ни одно"], both: "оба верны", none: "оба неверны", ins: "вставить",
        go: "Проверить", left: "без ответа", fix: "Правильно", facets: "Грани правила", res: "Результат", quick: "Быстрый тест · 5", hint: "тапни слово, чтобы вернуть его обратно", nextD: "Тренировка следующей темы →", toTopic: "← К теме", extra: "лишнее слово", best: "лучший" } };
const gdT = () => GDX[grL()] || GDX.uk;
const gdBest = () => { try { return JSON.parse(localStorage.getItem("gram_drill_" + grTL()) || "{}") } catch (e) { return {} } };
/* Тренировка на один раз: если заданий много — каждая грань хотя бы раз, грани с ошибками прошлого раза — ещё раз,
   всего 12–20 заданий (около половины «впиши», по четверти «найди ошибку» и «собери»); «Ещё раз» даёт новый набор */
const gdFacs = () => { try { return JSON.parse(localStorage.getItem("gram_fac_" + grTL()) || "{}") } catch (e) { return {} } };
function gdPick(t) {
  const all = t.drill, nF = (t.facets || []).length, LIM = Math.min(20, Math.max(12, nF + 5));
  if (all.length <= LIM) return all;
  const W = { g: .4, e: .2, o: .15, k: .08, m: .08, x: .06, d: .06 }, K = Object.keys(W).filter(k => all.some(d => d[0] === k));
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
/* «Куда вставить»: слова предложения и место; pos = номер слова, перед которым встаёт вставка (в конце — перед точкой) */
function gdKIns(s, w, pos) { const b = gdBody(s), e = gdEnd(s); b.splice(pos, 0, w); return b.join(" ") + e }
const gdNorm = s => String(s).toLowerCase().replace(/[’‘`´]/g, "'").replace(/ß/g, "ss").replace(/\s+/g, " ").replace(/[.!?,;]+$/, "").trim();
const gdShuf = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1));[a[i], a[j]] = [a[j], a[i]] } return a };
const gdTok = w => w.replace(/^[.,!?;:—–«»„“”"()]+|[.,!?;:—–«»„“”"()]+$/g, "");
const gdBody = s => s.replace(/[.!?]+$/, "").split(/\s+/);
const gdEnd = s => (s.match(/[.!?]+$/) || [""])[0];
/* задание g: варианты ответа через /, части двух пропусков — через … */
const gdAlts = a => a.split("/").map(x => x.split("…").map(y => y.trim()));
function gdFillG(s, parts) { parts.forEach(p => { s = s.replace("___", p) }); return s }
function gdSay(d) {
  if (d[0] === "g") return gdFillG(d[1], gdAlts(d[2])[0]).replace(/\s*→\s*/g, ". ");
  if (d[0] === "e") return d[1].split(/\s+/).map(w => gdTok(w) === d[2] ? (d[3] ? w.replace(d[2], d[3]) : "") : w).filter(Boolean).join(" ");
  if (d[0] === "o") return d[1] + " " + d[2];
  if (d[0] === "k") return gdKIns(d[1], d[2], d[3]);
  if (d[0] === "m") return d[3] === "1" ? d[1] : d[3] === "2" ? d[2] : d[3] === "12" ? d[1] + " " + d[2] : "";
  if (d[0] === "d") return (d[1] + " " + d[2][d[3]]).replace(/\{[^{}]*\|\|[^{}]*\}/g, "").replace(/\s*;\s*/g, " ").trim();
  return "";
}
/* клавиши с умлаутами: вставляют в последнее поле ввода (на телефоне с украинской раскладкой их нет) */
function gdKeys(tl) {
  if (tl !== "de") return "";
  return `<div class="gdkeys" id="gdkeys">${["ä", "ö", "ü", "ß", "Ä", "Ö", "Ü"].map(k => `<button type="button" data-key="${k}">${k}</button>`).join("")}</div>`;
}

async function viewGramDrill(id) {
  const T = grT(), D = gdT(), tl = grTL(), data = await grLoad(tl), k = data.findIndex(t => t.id === id), t = data[k];
  if (!t || !t.drill) { location.hash = "#/gram"; return }
  const lg = grL(), [A, B] = t.cast, F = t.facets || [];
  const DR = gdPick(t), by = k => DR.filter(d => d[0] === k), G = by("g"), E = by("e"), O = by("o"), KK = by("k"), M = by("m"), X = by("x"), DL = by("d"), Z = gdZ(t, E);
  const Q = t.quiz.map(q => { const o = gdShuf(q[1].map((x, n) => [x, n])); return [q[0], o.map(x => x[0]), o.findIndex(x => x[1] === q[2]), q[3], q[4]] });
  const total = G.length + Q.length + E.length + O.length + KK.length + M.length + X.length + DL.length + Z.length, best = gdBest()[id];
  const rule = f => F[f] ? `<b>${esc(F[f][0])}</b> — ${esc(lg === "ru" ? F[f][1] : F[f][2])}` : "";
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
  app().innerHTML = grHead() + `<div class="gram grdrill">
    <div class="rdhead"><a href="#/gram/${id}" class="chip">←</a><b class="rdt">${esc(t.t)}</b><span class="lvb">${t.lv}</span></div>
    <div class="gdintro"><span class="grfaces"><img src="${grSP(A, "wup")}" alt=""><img src="${grSP(B, "idle")}" alt=""></span>
      <div><b>💪 ${D.drill}</b><div class="mute small">${total} ${D.tasks}${best ? ` · ${D.best}: ${best[0]}/${best[1]}` : ""}</div>
      <div class="gdfch">${F.map(f => `<span>${esc(f[0])}</span>`).join("")}</div></div></div>
    ${sec(0, gHtml)}${sec(1, qHtml)}${sec(2, eHtml)}${sec(4, zHtml)}${sec(3, oHtml)}${sec(5, kHtml)}${sec(6, mHtml)}${sec(7, xHtml)}${sec(8, dHtml)}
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
    why($(`#ge${i} .gdw`), ok, `<s>${esc(d[2])}</s> → <b>${d[3] ? esc(d[3]) : D.extra}</b> · ${rule(d[4])} ${sayBtn(d)}`);
  });
  // почему ошибка: сразу
  const zShow = (i, j) => { const z = Z[i], ok = j === z.a; R.z[i] = ok;
    $$(`#gz${i} .gdo`).forEach(x => { x.disabled = true; if (+x.dataset.j === z.a) x.classList.add("ok"); else if (+x.dataset.j === j) x.classList.add("no") });
    $(`#gz${i}`).classList.add(ok ? "ok" : "no"); why($(`#gz${i} .gdw`), ok, `${j < 0 ? D.left + " · " : ""}<s>${esc(z.d[2])}</s> → <b>${z.d[3] ? esc(z.d[3]) : D.extra}</b> · ${rule(z.d[4])} ${sayBtn(z.d)}`) };
  $$(".gdo[data-z]").forEach(b => b.onclick = () => { const i = +b.dataset.z; if (R.z[i] === undefined) zShow(i, +b.dataset.j) });
  // куда вставить: сразу; верно — основное место или одно из других допустимых
  const kShow = (i, p) => { const d = KK[i], good = [d[3], ...(d[5] || [])], ok = good.includes(p); R.k[i] = ok;
    $$(`#gk${i} .gdk`).forEach(x => { x.disabled = true; if (+x.dataset.p === d[3]) { x.classList.add("ok"); x.textContent = d[2] } else if (+x.dataset.p === p) x.classList.add("no") });
    $(`#gk${i}`).classList.add(ok ? "ok" : "no"); why($(`#gk${i} .gdw`), ok, `${p < 0 ? D.left + " · " : ""}<b>${esc(gdKIns(d[1], d[2], d[3]))}</b> · ${rule(d[4])} ${sayBtn(d)}`) };
  $$(".gdk").forEach(b => b.onclick = () => { const i = +b.dataset.k; if (R.k[i] === undefined) kShow(i, +b.dataset.p) });
  // что правильно: сразу
  const mShow = (i, a) => { const d = M[i], ok = a === d[3]; R.m[i] = ok;
    $$(`#gm${i} .gdo`).forEach(x => { x.disabled = true; if (x.dataset.a === d[3]) x.classList.add("ok"); else if (x.dataset.a === a) x.classList.add("no") });
    $$(`#gm${i} .gdmline`).forEach((x, j) => x.classList.add(d[3].includes(String(j + 1)) ? "ok" : "no"));
    $(`#gm${i}`).classList.add(ok ? "ok" : "no"); why($(`#gm${i} .gdw`), ok, `${a === null ? D.left + " · " : ""}${d[3] === "12" ? D.both + " · " : d[3] === "0" ? D.none + " · " : ""}${rule(d[4])} ${gdSay(d) ? sayBtn(d) : ""}`) };
  $$(".gdo[data-m]").forEach(b => b.onclick = () => { const i = +b.dataset.m; if (R.m[i] === undefined) mShow(i, b.dataset.a) });
  // отметь все верные: переключатели, проверка по кнопке «Проверить»
  $$(".gdxo").forEach(b => b.onclick = () => { if (checked) return; const on = b.classList.toggle("on"); b.setAttribute("aria-pressed", on) });
  // ответ в диалоге: сразу
  const lShow = (i, j) => { const d = DL[i], ok = j === d[3]; R.l[i] = ok;
    $$(`#gl${i} .gdo`).forEach(x => { x.disabled = true; if (+x.dataset.j === d[3]) x.classList.add("ok"); else if (+x.dataset.j === j) x.classList.add("no") });
    $(`#gl${i}`).classList.add(ok ? "ok" : "no"); why($(`#gl${i} .gdw`), ok, `${j < 0 ? D.left + " · " : ""}${rule(d[4])} ${sayBtn(d)}`) };
  $$(".gdo[data-l]").forEach(b => b.onclick = () => { const i = +b.dataset.l; if (R.l[i] === undefined) lShow(i, +b.dataset.j) });
  // собери: слово из набора → в строку, из строки → обратно
  $$(".gdpool").forEach(p => p.onclick = e => { const w = e.target.closest(".gdw0"); if (!w || checked) return; $(`.gdbuilt[data-o="${p.dataset.o}"]`).appendChild(w) });
  $$(".gdbuilt").forEach(p => p.onclick = e => { const w = e.target.closest(".gdw0"); if (!w || checked) return; $(`.gdpool[data-o="${p.dataset.o}"]`).appendChild(w) });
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
      why($(`#gg${i} .gdw`), ok, `${ok ? "" : `${D.fix}: <b>${esc(alt[0].join(" … "))}</b>${alt.length > 1 ? ` <span class="mute">(${alt.slice(1).map(a => esc(a.join(" … "))).join(", ")})</span>` : ""} · `}${rule(d[4])} ${sayBtn(d)}`);
    });
    Q.forEach((q, i) => { if (R.q[i] === undefined) { $$(`#gq${i} .gdo`).forEach(x => { x.disabled = true; if (+x.dataset.j === q[2]) x.classList.add("ok") }); $(`#gq${i}`).classList.add("no"); why($(`#gq${i} .gdw`), false, `${D.left} · ${esc(lg === "ru" ? q[3] : q[4])}`); R.q[i] = false } if (R.q[i]) sc++ });
    E.forEach((d, i) => { if (R.e[i] === undefined) { $$(`#ge${i} .gdt`).forEach(x => { x.disabled = true; if (x.dataset.w === d[2]) x.classList.add("bad") }); $(`#ge${i}`).classList.add("no"); why($(`#ge${i} .gdw`), false, `${D.left} · <s>${esc(d[2])}</s> → <b>${d[3] ? esc(d[3]) : D.extra}</b> · ${rule(d[4])} ${sayBtn(d)}`); R.e[i] = false } mark(d[4], R.e[i]) });
    O.forEach((d, i) => {
      const got = $$(`.gdbuilt[data-o="${i}"] .gdw0`).map(x => x.textContent).join(" "), ok = [d[2], ...(d[4] || [])].some(a => gdNorm(a.replace(/[.!?]+$/, "")) === gdNorm(got)); mark(d[3], ok);
      $(`#go${i}`).classList.add(ok ? "ok" : "no"); $(`.gdpool[data-o="${i}"]`).remove();
      why($(`#go${i} .gdw`), ok, `${ok ? "" : `${D.fix}: <b>${esc(d[1] + " " + d[2])}</b> · `}${rule(d[3])} ${sayBtn(d)}`);
    });
    Z.forEach((z, i) => { if (R.z[i] === undefined) zShow(i, -1); mark(z.d[4], R.z[i]) });
    KK.forEach((d, i) => { if (R.k[i] === undefined) kShow(i, -1); mark(d[4], R.k[i]) });
    M.forEach((d, i) => { if (R.m[i] === undefined) mShow(i, null); mark(d[4], R.m[i]) });
    X.forEach((d, i) => {
      const on = $$(`#gx${i} .gdxo`).map(x => x.classList.contains("on")), ok = on.every((v, j) => v === d[3].includes(j)); mark(d[4], ok);
      $$(`#gx${i} .gdxo`).forEach((x, j) => { x.disabled = true; const good = d[3].includes(j); if (good) x.classList.add("ok"); else if (on[j]) x.classList.add("no") });
      $(`#gx${i}`).classList.add(ok ? "ok" : "no"); why($(`#gx${i} .gdw`), ok, `${ok ? "" : `${D.fix}: <b>${d[3].map(j => grX(esc(d[2][j]))).join(", ")}</b> · `}${rule(d[4])}`);
    });
    DL.forEach((d, i) => { if (R.l[i] === undefined) lShow(i, -1); mark(d[4], R.l[i]) });
    const kb = $("#gdkeys"); if (kb) kb.remove();
    const fa = gdFacs(); fa[id] = fs; try { localStorage.setItem("gram_fac_" + tl, JSON.stringify(fa)) } catch (e) { }
    const b = gdBest(); if (!b[id] || sc > b[id][0]) { b[id] = [sc, total]; try { localStorage.setItem("gram_drill_" + tl, JSON.stringify(b)) } catch (e) { } }
    const nx = data[k + 1], pc = sc / total;
    $("#gdgo").remove();
    $("#gdres").innerHTML = `<div class="gdres"><div class="gdhead"><img src="${grSP(pc >= .7 ? A : B, pc >= .7 ? "cheer" : "oops")}" alt=""><div><div class="mute small">${D.res}</div><b class="gdsc">${sc} ${T.of} ${total}${sc === total ? " 🎉" : ""}</b></div></div>
      ${F.length ? `<h3>${D.facets}</h3><div class="gdfacets">${F.map((f, i) => { const [a, c] = fs[i], cls = !c ? "" : a === c ? "ok" : a === 0 ? "no" : "mid"; return `<div class="gdf ${cls}"><span class="gdfs">${a}/${c}</span><div><b>${esc(f[0])}</b><div class="small">${esc(lg === "ru" ? f[1] : f[2])}</div></div></div>` }).join("")}</div>` : ""}
      <div class="row"><button class="ghost" id="gdre">${T.again}</button><a class="btn ghost" href="#/gram/${id}">${D.toTopic}</a>${nx ? `<a class="main btn" href="#/gram/${nx.id}/test">${D.nextD}</a>` : ""}</div></div>`;
    $("#gdre").onclick = () => { window.scrollTo(0, 0); viewGramDrill(id) };
    $("#gdres").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
  };
}

async function viewGramTopic(id) {
  const T = grT(), tl = grTL(), data = await grLoad(tl), k = data.findIndex(t => t.id === id), t = data[k];
  if (!t) { location.hash = "#/gram"; return }
  const lg = grL(), [A, B] = t.cast;
  app().innerHTML = grHead() + `<div class="gram grtopic"><div class="rdhead"><a href="#/gram" class="chip">←</a><b class="rdt">${esc(t.t)}</b><span class="lvb">${t.lv}</span>${t.drill ? `<a class="chip grdlink" href="#/gram/${id}/test">💪 ${gdT().drill}</a>` : ""}</div>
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
    pose(0, "cheer"); im(1).src = grSP(B, sc >= 4 ? "cheer" : "idle");
    $("#gb").className = "grbubble l"; $("#gb").innerHTML = `${T.score}: ${sc} ${T.of} ${t.quiz.length}${sc === 5 ? " 🎉" : ""}`;
    const nx = data[k + 1];
    $("#gq").innerHTML = `<div class="row"><button class="ghost" id="gr">${T.again}</button><a class="btn ghost" href="#/gram">${T.back}</a>${t.drill ? `<a class="main btn" href="#/gram/${id}/test">💪 ${gdT().drill}</a>` : ""}${nx ? `<a class="btn ghost" href="#/gram/${nx.id}">${T.nextT}</a>` : ""}</div>`;
    $("#gr").onclick = () => viewGramTopic(id);
  };
  $(".grstage").onclick = show; $("#gtap").onclick = show; show();
}

/* «Гёте»: раздел готовится — персонаж объясняет, что здесь будет и чем заняться сейчас */
function viewGoethe() {
  const lg = grL(), ru = lg === "ru";
  app().innerHTML = grHead() + `<div class="gram"><div class="grhd"><div><h1>Goethe</h1><p class="mute">${ru ? "Уроки подготовки к экзаменам" : "Уроки підготовки до іспитів"}</p></div></div>
    <div class="grstage small"><div class="grbubble l">${ru ? "Я Игорь. Здесь уроки подготовки к экзаменам — открывай свой урок." : "Я Ігор. Тут уроки підготовки до іспитів — відкривай свій урок."}</div>
      <img class="grwho l" src="img/loc/sp/igor_talk.webp" alt=""><img class="grwho r" src="img/loc/sp/nika_idle.webp" alt=""></div>
    <div id="gdtz"></div></div>`;
  goetheLessons(ru);
}

/* «Гёте»: уроки курса DTZ B1 (и другие экзаменационные) — из lessons.json (sec: "goethe"; кладёт tools/lesson_publish.py) */
function goetheLessons(ru) {
  const box = document.getElementById("gdtz"); if (!box) return;
  fetch("../lessons.json", { cache: "no-cache" }).then(r => r.ok ? r.json() : []).then(ls => {
    ls = ls.filter(l => l.sec === "goethe" || /^dtz/i.test(l.slug || "")); if (!ls.length || !document.body.contains(box)) return;
    const T = ru ? { h: "DTZ B1 — уроки подготовки", s: "Lesen, Hören, Schreiben и Sprechen в формате экзамена", p: "Часть", hw: "Домашка" }
                 : { h: "DTZ B1 — уроки підготовки", s: "Lesen, Hören, Schreiben і Sprechen у форматі іспиту", p: "Частина", hw: "Домашка" };
    const chip = "display:inline-block;padding:4px 12px;margin:4px 6px 0 0;border:1.5px solid var(--acc);border-radius:14px;color:var(--acc);text-decoration:none;font-weight:600;font-size:14px;background:#fff";
    box.innerHTML = `<div style="margin:12px 0 4px"><b style="font-size:19px">🎯 ${T.h}</b><div class="mute small">${T.s}</div></div>` + ls.map(l => {
      const u = "../lessons/" + encodeURIComponent(l.slug) + "/";
      return `<div style="background:#fff;border:1px solid #E2E5EE;border-left:6px solid var(--acc);border-radius:14px;padding:10px 14px;margin:8px 0">
        <a href="${u}" style="color:inherit;text-decoration:none"><b>${esc(l.title)}</b><div class="mute small">${esc([l.stufe, l.date_h].filter(Boolean).join(" · "))}</div></a>
        <div>${[1, 2, 3].filter(k => l["part" + k]).map(k => `<a style="${chip}" href="${u}part${k}.html">${T.p} ${k}</a>`).join("")}${l.hw ? `<a style="${chip};background:var(--acc);color:#fff" href="${esc(l.hw)}">${T.hw}</a>` : ""}</div></div>`;
    }).join("");
    const b = document.querySelector(".grstage .grbubble");
    if (b) b.textContent = ru ? "Я Игорь. Здесь уроки подготовки к экзамену DTZ B1: каждый — с Lesen, Hören, Schreiben и Sprechen в формате экзамена и домашним тестом."
                              : "Я Ігор. Тут уроки підготовки до іспиту DTZ B1: кожен — з Lesen, Hören, Schreiben і Sprechen у форматі іспиту та домашнім тестом.";
  }).catch(() => { });
}
