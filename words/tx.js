/* «Тексты»: короткие учебные диалоги и рассказы к темам тренажёра — для тех, кто начинает с нуля или читает понемногу.
   К каждому тексту: 🎭 разбор (персонажи объясняют слова темы и грамматику), ❓ вопросы по тексту, 🔤 тест на слова, 📐 тест на грамматику.
   Тап по любому слову — персонаж объясняет: перевод, форма, рисунок и пример из темы; место грамматики объясняет Ника.
   Данные — data/tx/{de,en}/T###.json (собирает tools/tx_build.py из tools/tx_texts.py). Маршруты: #/tx, #/tx/<тема>, #/tx/<тема>/<текст>.
   Работает и без профиля (язык — переключателем); с профилем — слова можно добавить в тренажёр. */
const TXX = {
  uk: { title: "Тексти", sub: "Короткі діалоги й розповіді до тем — прості, з питаннями й тестами", dlg: "💬 Діалог", story: "📖 Розповідь", topic: "Тема",
        play: "▶ Слухати", stop: "⏸ Стоп", tr: "🌐 Переклад", hlW: "🔤 Слова", hlG: "📐 Граматика", hint: "Торкнись будь-якого слова — пояснимо 👆",
        sT: "🎭 Розбір", sQ: "❓ Питання", sW: "🔤 Слова", sG: "📐 Граматика", next: "Далі", again: "Ще раз", score: "Правильно", of: "з",
        ok: ["Так!", "Точно!", "Супер!", "Є!", "Молодець!"], no: ["Ой…", "Майже!", "Не зовсім", "Ще раз подивись"], back: "← Тексти", nextTx: "Наступний текст →",
        learnT: "🧭 Вчити слова теми", gramT: "Уся тема", toTrain: "＋ У тренажер", added: "✓ у тренажері", wordOf: "слово теми", form: "у тексті",
        rf: { de: [["richtig", "правда"], ["falsch", "неправда"]], en: [["true", "правда"], ["false", "неправда"]] },
        trainLink: "📚 Текст до теми — вправа з граматики", allDone: "Готово! Усі завдання до тексту пройдено 🎉", what: "Що означає?", fill: "Яке слово пропущено?",
        tourW: "Слова теми в цьому тексті", tourG: "А тепер граматика", tourEnd: "Тепер перевіримо — питання до тексту →", line: "У тексті:", go: "Почати →",
        steps: "Після читання", empty: "Текстів до цієї теми поки немає." },
  ru: { title: "Тексты", sub: "Короткие диалоги и рассказы к темам — простые, с вопросами и тестами", dlg: "💬 Диалог", story: "📖 Рассказ", topic: "Тема",
        play: "▶ Слушать", stop: "⏸ Стоп", tr: "🌐 Перевод", hlW: "🔤 Слова", hlG: "📐 Грамматика", hint: "Тапни любое слово — объясним 👆",
        sT: "🎭 Разбор", sQ: "❓ Вопросы", sW: "🔤 Слова", sG: "📐 Грамматика", next: "Дальше", again: "Ещё раз", score: "Правильно", of: "из",
        ok: ["Да!", "Точно!", "Супер!", "Есть!", "Молодец!"], no: ["Ой…", "Почти!", "Не совсем", "Посмотри ещё раз"], back: "← Тексты", nextTx: "Следующий текст →",
        learnT: "🧭 Учить слова темы", gramT: "Вся тема", toTrain: "＋ В тренажёр", added: "✓ в тренажёре", wordOf: "слово темы", form: "в тексте",
        rf: { de: [["richtig", "правда"], ["falsch", "неправда"]], en: [["true", "правда"], ["false", "неправда"]] },
        trainLink: "📚 Текст к теме — упражнение по грамматике", allDone: "Готово! Все задания к тексту пройдены 🎉", what: "Что значит?", fill: "Какое слово пропущено?",
        tourW: "Слова темы в этом тексте", tourG: "А теперь грамматика", tourEnd: "Теперь проверим — вопросы к тексту →", line: "В тексте:", go: "Начать →",
        steps: "После чтения", empty: "Текстов к этой теме пока нет." } };
const TX = { idx: {}, data: {}, tl: null };
const txL = () => grL();
const txT = () => TXX[txL()] || TXX.uk;
const txTL = () => TX.tl || (typeof P !== "undefined" && P && P.tl) || localStorage.getItem("wr_cur_tl") || "de";
const txHelpers = ["danya", "irina", "lyuda", "vitya", "igor", "rosa", "amir"];
const txHelper = k => txHelpers[[...String(k)].reduce((a, c) => (a * 31 + c.charCodeAt(0)) >>> 0, 7) % txHelpers.length];
const txU = s => esc(s).replace(/&lt;(\/?)u&gt;/g, "<$1u>");
const txDone = tl => { try { return JSON.parse(localStorage.getItem("tx_done_" + tl) || "{}") } catch (e) { return {} } };
const txSave = (tl, id, st, sc, n) => { const d = txDone(tl), r = d[id] = d[id] || {}; r[st] = Math.max(sc, r[st] || 0); r[st + "n"] = n; try { localStorage.setItem("tx_done_" + tl, JSON.stringify(d)) } catch (e) { } };
const txCanTrain = tl => typeof P !== "undefined" && P && (P.tl || "de") === tl;
async function txIndex(tl) { if (!TX.idx[tl]) TX.idx[tl] = await fetch(`data/tx/${tl}/index.json`, { cache: "no-cache" }).then(r => r.json()).catch(() => []); return TX.idx[tl] }
async function txTopic(tl, id) { if (typeof voLoad === "function") voLoad(tl); const k = tl + id; if (!TX.data[k]) TX.data[k] = await fetch(`data/tx/${tl}/T${pad(id)}.json`, { cache: "no-cache" }).then(r => r.json()).catch(() => null); return TX.data[k] }
/* адрес упражнения в Грамматике для текста (или первого текста темы): грамматика с наибольшим числом мест в тексте */
async function txGramHref(tl, id, tid) {
  const d = await txTopic(tl, id); if (!d || !d.texts.length) return "";
  const x = d.texts.find(t => t.id === tid) || d.texts[0], cnt = {};
  x.lines.forEach(ln => ln.m.forEach(m => { if (m[3]) cnt[m[3]] = (cnt[m[3]] || 0) + 1 }));
  const g = Object.keys(cnt).sort((a, b) => cnt[b] - cnt[a])[0];
  return g ? `#/gram/${g}/tx/${x.id}` : "#/gram";
}
/* ссылка «Тексты к теме» в конце тренировки слов */
window.txLinkInto = async (el, id, tl, small) => {
  if (!el) return; const ix = await txIndex(tl || txTL()), t = ix.find(x => x.id === id); if (!t) return;
  /* с 3.12 тексты живут в Грамматике (gramtx.js): ссылка ведёт к упражнению «В тексте» по главной грамматике первого текста темы */
  const href = await txGramHref(tl || txTL(), id); if (!href) return;
  el.innerHTML = `<a class="btn ghost ${small ? "" : "big"} txgo" href="${href}">${txT().trainLink}</a>`;
  el.querySelector("a").onclick = () => { TX.tl = tl || TX.tl; if (typeof GR === "object") GR.tl = tl || GR.tl };
};
function txSay(text, tl, rate, pitch, onend, g) {
  if (g !== "-" && voPlay(text, tl, g, rate > .8 ? 1 : .85, onend, () => txSay(text, tl, rate, pitch, onend, "-"))) return;
  if (!window.speechSynthesis) { if (onend) onend(); return }
  try { const v = voBest(tl);
    const u = new SpeechSynthesisUtterance(text); u.lang = tl === "en" ? "en-US" : "de-DE"; if (v) u.voice = v; u.rate = rate || .85; u.pitch = pitch || 1;
    if (onend) { u.onend = onend; u.onerror = onend } speechSynthesis.speak(u) } catch (e) { if (onend) onend() }
}

async function viewTx(parts) {
  if (parts[2]) return viewTxText(+parts[1], parts[2]);
  const T = txT(), tl = txTL(), lg = txL(), ix = await txIndex(tl), done = txDone(tl), focus = +parts[1] || 0;
  const mark = id => { const r = done[id] || {}, n = ["q", "w", "g"].filter(s => r[s + "n"]).length; return n === 3 ? `<i class="grok">✓</i>` : n ? `<i class="grok part">${n}/3</i>` : "" };
  app().innerHTML = grHead() + `<div class="gram txlist">
    <div class="grhd"><div><h1>${T.title}</h1><p class="mute">${T.sub}</p></div>
      <div class="grlang"><button class="tog ${tl === "de" ? "on" : ""}" data-tl="de">🇩🇪</button><button class="tog ${tl === "en" ? "on" : ""}" data-tl="en">🇬🇧</button></div></div>
    ${ix.length ? ix.map(t => `<div class="txtopic ${focus === t.id ? "focus" : ""}" id="txt-${t.id}">
      <div class="txth"><img src="img/loc/T${pad(t.id)}/hello.webp?v=2" alt="" loading="lazy" onerror="this.remove()"><div><small>${T.topic} ${t.id}</small><b>${esc(t.name)}</b></div></div>
      <div class="txlinks">${t.texts.map(x => `<a class="txcard" href="#/tx/${t.id}/${x.id}"><span class="txk">${x.kind === "dlg" ? T.dlg : T.story}</span><b>${esc(x.t)}</b><small>${esc(x[lg] || x.uk)}</small>${mark(x.id)}</a>`).join("")}</div></div>`).join("")
      : `<p class="mute">${T.empty}</p>`}</div>`;
  $$("[data-tl]").forEach(b => b.onclick = () => { TX.tl = b.dataset.tl; viewTx(["tx"]) });
  if (focus && $("#txt-" + focus)) $("#txt-" + focus).scrollIntoView({ block: "center" });
}

function txLineHTML(x, ln, li) {
  const out = []; let pos = 0;
  const plain = s => s.split(/([A-Za-zÄÖÜäöüßÀ-ÿı’'-]+)/).map((p, i) => {
    if (!(i % 2)) return esc(p);
    const f = p.replace(/^[-'’]+|[-'’]+$/g, "").toLowerCase().replace(/’/g, "'");
    return x.G[f] ? `<span class="tz" data-f="${esc(f)}" data-l="${li}">${esc(p)}</span>` : esc(p) }).join("");
  ln.m.forEach(([a, n, k, g], mi) => { out.push(plain(ln.s.slice(pos, a))); out.push(`<span class="tm${k ? " tw" : ""}${g ? " tg" : ""}" data-l="${li}" data-m="${mi}">${esc(ln.s.substr(a, n))}</span>`); pos = a + n });
  out.push(plain(ln.s.slice(pos)));
  return out.join("");
}

async function viewTxText(id, tid) {
  const T = txT(), tl = txTL(), lg = txL(), d = await txTopic(tl, id), x = d && d.texts.find(t => t.id === tid);
  if (!x) { location.hash = "#/tx"; return }
  const k = d.texts.indexOf(x), ix = await txIndex(tl), nextT = d.texts[k + 1] ? `#/tx/${id}/${d.texts[k + 1].id}` : (() => { const n = ix[ix.findIndex(t => t.id === id) + 1]; return n ? `#/tx/${n.id}/${n.texts[0].id}` : "" })();
  const sp = Object.keys(x.who), col = ["#e8590c", "#1971c2", "#2b8a3e", "#9c36b5"], dlg = x.kind === "dlg";
  const lines = x.lines.map((ln, li) => {
    const html = txLineHTML(x, ln, li), tr = esc(ln[lg] || ln.uk);
    const mic = window.micBtn ? micBtn(ln.s, tl).replace('class="pmic"', 'class="pmic txmic"') : "";
    if (!dlg) return `<p class="txl" data-l="${li}"><span class="txs">${html}</span><button class="txlt" data-t="${li}" title="${T.tr}">🌐</button>${mic}<span class="txtr">${tr}</span></p>`;
    const n = Math.max(0, sp.indexOf(ln.w));
    return `<div class="txl ${n % 2 ? "r" : "l"}" data-l="${li}"><span class="txav" style="background:${col[n % 4]}">${esc((x.who[ln.w] || "?").replace(/^(Herr|Frau|Mrs\.?|Mr\.?) /, "")[0])}</span>
      <div class="txbub"><b class="txn" style="color:${col[n % 4]}">${esc(x.who[ln.w] || "")}</b><div class="txs">${html}</div><div class="txtr">${tr}</div></div><span class="txbt"><button class="txlt" data-t="${li}" title="${T.tr}">🌐</button>${mic}</span></div>`;
  }).join("");
  const done = (txDone(tl)[x.id]) || {}, badge = st => done[st + "n"] ? `<i>${done[st]}/${done[st + "n"]}</i>` : "";
  app().innerHTML = grHead() + `<div class="gram txtext"><div class="rdhead"><a href="#/tx/${id}" class="chip">←</a><b class="rdt">${esc(x.t)}</b><span class="lvb">${x.lv}</span></div>
    <div class="txpic"><img src="img/loc/T${pad(id)}/hello.webp?v=2" alt="" onerror="this.parentNode.remove()"><span>${dlg ? T.dlg : T.story} · ${T.topic} ${id}</span></div>
    <div class="row txtools"><button class="main" id="tplay">${T.play}</button><button class="tog" id="ttr">${T.tr}</button><button class="tog on" id="thw">${T.hlW}</button><button class="tog" id="thg">${T.hlG}</button></div>
    <div class="txbody ${dlg ? "dlg" : "story"} hw" id="txb">${lines}</div>
    <p class="mute small txhint">${T.hint}</p>
    <h3 class="txsh3">${T.steps}</h3>
    <div class="txsteps"><button data-s="t">${T.sT}</button><button data-s="q">${T.sQ}${badge("q")}</button><button data-s="w">${T.sW}${badge("w")}</button><button data-s="g">${T.sG}${badge("g")}</button></div>
    <div id="txq"></div></div><div class="txsheet" id="txsh"></div>`;
  const body = $("#txb"), sh = $("#txsh");
  /* ---- чтение вслух ---- */
  let playing = false;
  const stopPlay = () => { playing = false; shush(); $$(".txl.cur").forEach(e => e.classList.remove("cur")); $("#tplay").textContent = T.play };
  $("#tplay").onclick = () => {
    if (playing) return stopPlay();
    playing = true; $("#tplay").textContent = T.stop; shush();
    const step = i => { if (!playing || !document.body.contains(body)) return; $$(".txl.cur").forEach(e => e.classList.remove("cur"));
      if (i >= x.lines.length) return stopPlay();
      const el = body.querySelector(`.txl[data-l="${i}"]`); el.classList.add("cur"); el.scrollIntoView({ block: "nearest", behavior: "smooth" });
      const n = Math.max(0, sp.indexOf(x.lines[i].w)); txSay(x.lines[i].s, tl, .82, dlg ? [1, 1.25, .8, 1.12][n % 4] : 1, () => setTimeout(() => step(i + 1), 250), dlg ? voSex(x.lines[i].w) : "f") };
    step(0);
  };
  $("#ttr").onclick = () => { $("#ttr").classList.toggle("on"); body.classList.toggle("trall") };
  $("#thw").onclick = () => { $("#thw").classList.toggle("on"); body.classList.toggle("hw") };
  $("#thg").onclick = () => { $("#thg").classList.toggle("on"); body.classList.toggle("hg") };
  /* ---- объяснения по тапу ---- */
  const close = () => { sh.classList.remove("open"); $$(".tsel").forEach(e => e.classList.remove("tsel")) };
  const card = (who, html) => `<div class="txcd"><img class="txwho" src="${grSP(who, "talk")}" alt=""><div class="txbb">${html}</div></div>`;
  const wordCard = (form, w, li) => {
    const canT = txCanTrain(tl);
    return card(txHelper(w.w), `<div class="txw"><b>${esc(form)}</b><button class="say" data-say="${esc(form)}">🔊</button></div>
      ${cmp(form) !== cmp(w.w) ? `<div class="txlem">→ ${esc(w.w)}</div>` : ""}<div class="txtr1">${esc(w.tr[lg] || w.tr.uk)}</div>
      ${w.img ? `<img class="txwpic" src="${w.img}" alt="" onerror="this.remove()">` : ""}
      ${w.ex && w.ex.s ? `<div class="txex"><span>${txU(w.ex.s)}</span><small>${esc(w.ex[lg] || w.ex.uk)}</small></div>` : ""}
      <div class="row txrow"><span class="chip">${T.wordOf} ${w.t} · ${esc(w.lvl)}</span>${canT ? `<a class="btn ghost" href="#/t/${w.t}">${T.learnT}</a>` : ""}</div>`) };
  const gramCard = g => card("nika", `<div class="txw"><b>📐 ${esc(x.gt[g] || g)}</b></div><div class="txgx">${esc(x.gx[g][lg === "ru" ? 0 : 1])}</div>
      <a class="btn ghost txgl" href="#/gram/${g}" data-g="${g}">${T.gramT} →</a>`);
  const glossCard = (form, f, li) => { const [lem, ru, uk, addable] = x.G[f], canT = txCanTrain(tl) && lem && addable && typeof ownAdd === "function", has = canT && (P.own || []).some(o => o.lemma === lem);
    return card(txHelper(f), `<div class="txw"><b>${esc(form)}</b><button class="say" data-say="${esc(form)}">🔊</button></div>
      ${lem && cmp(lem) !== cmp(form) ? `<div class="txlem">→ ${esc(lem)}</div>` : ""}<div class="txtr1">${esc(lg === "ru" ? ru : uk)}</div>
      ${canT ? `<div class="row txrow"><button class="ghost" id="txadd" ${has ? "disabled" : ""}>${has ? T.added : T.toTrain}</button></div>` : ""}`) };
  body.onclick = e => {
    const lt = e.target.closest(".txlt"); if (lt) { lt.closest(".txl").classList.toggle("on"); return }
    const el = e.target.closest(".tm,.tz"); if (!el) return;
    $$(".tsel").forEach(e => e.classList.remove("tsel")); el.classList.add("tsel");
    const li = +el.dataset.l, ln = x.lines[li], form = el.textContent; let html = "";
    if (el.classList.contains("tm")) { const [, , k, g] = ln.m[+el.dataset.m]; if (k) html += wordCard(form, x.W[k], li); if (g) html += gramCard(g) }
    else html = glossCard(form, el.dataset.f, li);
    sh.innerHTML = `<button class="txx" aria-label="✕">✕</button>${html}`; sh.classList.add("open");
    txSay(form, tl, .8);
    sh.querySelector(".txx").onclick = close;
    sh.querySelectorAll("[data-say]").forEach(b => b.onclick = () => txSay(b.dataset.say, tl, .7));
    sh.querySelectorAll(".txgl").forEach(a => a.onclick = () => { GR.tl = tl });
    const add = sh.querySelector("#txadd");
    if (add) add.onclick = () => { const [lem, ru, uk] = x.G[el.dataset.f]; if (ownAdd([lem, "A1", ru, uk, ""], ln.s)) { add.textContent = T.added; add.disabled = true; toast("＋ " + lem) } };
  };
  document.addEventListener("click", function off(e) { if (!document.body.contains(sh)) return document.removeEventListener("click", off);
    if (sh.classList.contains("open") && !sh.contains(e.target) && !e.target.closest(".tm,.tz")) close() });
  /* ---- после чтения: разбор и три теста ---- */
  const box = $("#txq");
  const marks = []; x.lines.forEach((ln, li) => ln.m.forEach((m, mi) => { if (m[2]) marks.push({ li, mi, k: m[2], form: ln.s.substr(m[0], m[1]) }) }));
  const uniq = []; marks.forEach(m => { if (!uniq.some(u => u.k === m.k)) uniq.push(m) });
  const lineWith = (li, mi) => { const ln = x.lines[li]; return `<div class="txex"><span>${ln.m.map(() => 0).length ? (() => { let o = "", p = 0;
      ln.m.forEach(([a, n], j) => { o += esc(ln.s.slice(p, a)) + (mi.includes(j) ? `<mark>${esc(ln.s.substr(a, n))}</mark>` : esc(ln.s.substr(a, n))); p = a + n }); return o + esc(ln.s.slice(p)) })() : esc(ln.s)}</span><small>${esc(ln[lg] || ln.uk)}</small></div>` };
  const stages = ["t", "q", "w", "g"];
  const run = st => {
    stopPlay(); close(); $$(".txsteps button").forEach(b => b.classList.toggle("on", b.dataset.s === st));
    const after = (sc, n) => { if (st !== "t") { txSave(tl, x.id, st, sc, n); const b = $(`.txsteps [data-s="${st}"]`); if (b) b.innerHTML = { q: T.sQ, w: T.sW, g: T.sG }[st] + `<i>${Math.max(sc, (txDone(tl)[x.id] || {})[st] || 0)}/${n}</i>` }
      const nx = stages[stages.indexOf(st) + 1], d = txDone(tl)[x.id] || {}, all = ["q", "w", "g"].every(s => d[s + "n"]);
      if (nx && !(all && st !== "t")) return run(nx);
      if (typeof confetti === "function" && all) confetti(50);
      const gs = Object.keys(x.gx), canT = txCanTrain(tl);
      box.innerHTML = `<div class="grstage small txstage"><div class="grbubble l">${T.allDone}</div><img class="grwho l" src="${grSP("nika", "cheer")}" alt=""><img class="grwho r" src="${grSP(txHelper(x.id), "cheer")}" alt=""></div>
        <div class="txfin">${gs.map(g => `<a class="btn ghost" href="#/gram/${g}" data-g="${g}">📐 ${esc(x.gt[g] || g)}</a>`).join("")}
        ${canT ? `<a class="btn ghost" href="#/t/${id}">${T.learnT}</a>` : ""}<button class="ghost" id="txre">${T.again}</button>${nextT ? `<a class="main btn" href="${nextT}">${T.nextTx}</a>` : `<a class="main btn" href="#/tx">${T.back}</a>`}</div>`;
      box.querySelectorAll("[data-g]").forEach(a => a.onclick = () => { GR.tl = tl });
      $("#txre").onclick = () => run("t");
      box.scrollIntoView({ block: "start", behavior: "smooth" });
    };
    if (st === "t") return txTour(box, x, tl, lg, uniq, lineWith, () => after(0, 0));
    let items, cast;
    if (st === "q") { cast = ["igor", "danya"];
      items = x.q.map(([s, o, ok, ru, uk]) => o ? txShuf({ q: esc(s), tr: lg === "ru" ? ru : uk, opts: o.map(esc), ok, say: s })
        : { q: esc(s), tr: lg === "ru" ? ru : uk, opts: T.rf[tl].map(([a, b]) => `${a} <small>${b}</small>`), ok, say: s }) }
    else if (st === "w") { cast = ["lyuda", "vitya"];
      const pool = shuffle(uniq).slice(0, 6), trs = Object.values(x.W).map(w => w.tr[lg] || w.tr.uk), forms = uniq.map(m => m.form);
      items = pool.map((m, i) => { const w = x.W[m.k], tr = w.tr[lg] || w.tr.uk, ln = x.lines[m.li], a = ln.m[m.mi][0], n = ln.m[m.mi][1];
        if (i % 2 === 0) return txShuf({ q: `<span class="txqsm">${T.what}</span><b>${esc(m.form)}</b>`, tr: "", opts: [tr, ...shuffle(trs.filter(t => t !== tr)).slice(0, 2)].map(esc), ok: 0, say: m.form,
          why: (w.img ? `<img class="txqimg" src="${w.img}" alt="">` : "") + `<b>${esc(m.form)}</b> — ${esc(tr)}` });
        return txShuf({ q: `<span class="txqsm">${T.fill}</span>${esc(ln.s.slice(0, a))}<u>&nbsp;?&nbsp;</u>${esc(ln.s.slice(a + n))}`, tr: ln[lg] || ln.uk,
          opts: [m.form, ...shuffle(forms.filter(f => cmp(f) !== cmp(m.form))).slice(0, 2)].map(esc), ok: 0, say: ln.s }) }) }
    else { cast = ["nika", "irina"];
      items = x.gq.map(([s, o, ok, ru, uk]) => txShuf({ q: esc(s).replace("___", "<u>&nbsp;?&nbsp;</u>"), tr: "", opts: o.map(esc), ok, why: esc(lg === "ru" ? ru : uk), say: s.replace("___", o[ok]) })) }
    txQuiz(box, cast, items, tl, after);
    box.scrollIntoView({ block: "start", behavior: "smooth" });
  };
  $$(".txsteps button").forEach(b => b.onclick = () => run(b.dataset.s));
}
function txShuf(it) { const o = it.opts.map((h, i) => [h, i]), s = shuffle(o); return Object.assign(it, { opts: s.map(a => a[0]), ok: s.findIndex(a => a[1] === it.ok) }) }

/* персонажи по очереди объясняют слова темы из текста, потом Ника — грамматику */
function txTour(box, x, tl, lg, uniq, lineWith, done) {
  const T = txT(), gs = Object.keys(x.gx);
  const slides = [...uniq.map(m => ({ t: "w", m })), ...gs.map(g => ({ t: "g", g }))];
  box.innerHTML = `<div class="grstage txtour" id="tst"><div class="grbubble l" id="tbb"></div><img class="grwho l" id="tw1" alt=""><img class="txtpic" id="tpic" alt="" hidden><img class="grwho r" id="tw2" alt="" hidden></div>
    <div id="tln"></div><div class="navrow txnav"><button class="ghost nxt" id="tpv">◀</button><span class="mute" id="tnum"></span><button class="main nxt" id="tnx">▶</button></div>`;
  let i = 0;
  const show = () => {
    if (i >= slides.length) return done();
    const s = slides[i], bb = $("#tbb"); $("#tnum").textContent = `${i + 1} / ${slides.length}`; $("#tpv").disabled = !i;
    bb.style.animation = "none"; bb.offsetHeight; bb.style.animation = "";
    if (s.t === "w") { const w = x.W[s.m.k], who = txHelper(w.w);
      $("#tw1").src = grSP(who, "talk"); $("#tw2").hidden = true;
      if (w.img) { $("#tpic").src = w.img; $("#tpic").hidden = false } else $("#tpic").hidden = true;
      bb.innerHTML = `${i === 0 ? `<small class="mute">${T.tourW}</small><br>` : ""}<b>${esc(s.m.form)}</b> — ${esc(w.tr[lg] || w.tr.uk)}${cmp(s.m.form) !== cmp(w.w) ? `<br><small class="mute">→ ${esc(w.w)}</small>` : ""}`;
      $("#tln").innerHTML = `<p class="mute small">${T.line}</p>` + lineWith(s.m.li, [s.m.mi]) + `<div class="row txrow"><button class="ghost" id="tsay">🔊</button></div>`;
      txSay(s.m.form, tl, .8); $("#tsay").onclick = () => txSay(x.lines[s.m.li].s, tl, .8);
    } else { const g = s.g;
      $("#tw1").src = grSP("nika", "talk"); $("#tw2").src = grSP("irina", "idle"); $("#tw2").hidden = false; $("#tpic").hidden = true;
      bb.innerHTML = `${slides[i - 1] && slides[i - 1].t === "w" || i === 0 ? `<small class="mute">${T.tourG}</small><br>` : ""}<b>📐 ${esc(x.gt[g] || g)}</b><br>${esc(x.gx[g][lg === "ru" ? 0 : 1])}`;
      const spots = []; x.lines.forEach((ln, li) => { const mi = ln.m.map((m, j) => m[3] === g ? j : -1).filter(j => j >= 0); if (mi.length) spots.push(lineWith(li, mi)) });
      $("#tln").innerHTML = `<p class="mute small">${T.line}</p>` + spots.slice(0, 4).join("") + `<div class="row txrow"><a class="btn ghost" href="#/gram/${g}" id="tgl">${T.gramT} →</a></div>`;
      $("#tgl").onclick = () => { GR.tl = tl };
    }
    $("#tnx").textContent = i === slides.length - 1 ? T.tourEnd : "▶"; $("#tnx").classList.toggle("wide", i === slides.length - 1);
  };
  $("#tnx").onclick = () => { i++; show() }; $("#tpv").onclick = () => { if (i) { i--; show() } };
  $("#tst").onclick = e => { if (!e.target.closest("button,a")) { i++; show() } };
  show();
}

/* один тест: двое персонажей на сцене, вопрос, варианты; верно — радуются, ошибка — огорчаются и объясняют */
function txQuiz(box, cast, items, tl, onEnd) {
  const T = txT(), [A, B] = cast, pick1 = a => a[Math.floor(Math.random() * a.length)];
  box.innerHTML = `<div class="grstage small txstage"><div class="grbubble r" id="qb"></div><img class="grwho l" id="qa" src="${grSP(A, "idle")}" alt=""><img class="grwho r" id="qc" src="${grSP(B, "talk")}" alt=""></div><div id="qx"></div>`;
  const pose = (a, b) => { $("#qa").src = grSP(A, a); $("#qc").src = grSP(B, b) };
  const step = (q, sc) => {
    if (q >= items.length) {
      pose(sc >= items.length - 1 ? "cheer" : "idle", sc >= items.length - 1 ? "cheer" : "talk");
      $("#qb").className = "grbubble l"; $("#qb").innerHTML = `${T.score}: ${sc} ${T.of} ${items.length}${sc === items.length ? " 🎉" : ""}`;
      $("#qx").innerHTML = `<div class="row txrow"><button class="ghost" id="qre">${T.again}</button><button class="main" id="qnx">${T.next} →</button></div>`;
      $("#qre").onclick = () => txQuiz(box, cast, items.map(txReshuf), tl, onEnd); $("#qnx").onclick = () => onEnd(sc, items.length);
      return;
    }
    const it = items[q]; pose("idle", "talk"); $("#qb").className = "grbubble r"; $("#qb").innerHTML = `${q + 1} / ${items.length}`;
    $("#qx").innerHTML = `<div class="grq txqq">${it.q}</div>${it.tr ? `<div class="txqtr"><button class="ghost small" id="qtr">🌐</button><span hidden id="qtt">${esc(it.tr)}</span></div>` : ""}
      <div class="gropts">${it.opts.map((o, n) => `<button class="gro" data-n="${n}">${o}</button>`).join("")}</div><div class="grwhy" id="qw"></div>`;
    if ($("#qtr")) $("#qtr").onclick = () => { $("#qtt").hidden = !$("#qtt").hidden };
    $$(".gro").forEach(b => b.onclick = () => {
      const n = +b.dataset.n, good = n === it.ok; $$(".gro").forEach(x => { x.disabled = true; if (+x.dataset.n === it.ok) x.classList.add("ok") }); if (!good) b.classList.add("no");
      pose(good ? "cheer" : "idle", good ? "cheer" : "oops"); $("#qb").className = "grbubble " + (good ? "l" : "r"); $("#qb").innerHTML = good ? pick1(T.ok) : pick1(T.no);
      $("#qw").innerHTML = (it.why || "") + (it.tr && !it.why ? `<small>${esc(it.tr)}</small>` : ""); if ($("#qtt")) $("#qtt").hidden = false;
      if (it.say) txSay(it.say, tl, .85);
      $("#qx").insertAdjacentHTML("beforeend", `<div class="row txrow"><button class="main" id="qn">${T.next} →</button></div>`); $("#qn").onclick = () => step(q + 1, sc + (good ? 1 : 0));
    });
  };
  step(0, 0);
}
function txReshuf(it) { const o = it.opts.map((h, i) => [h, i]), s = shuffle(o); return Object.assign({}, it, { opts: s.map(a => a[0]), ok: s.findIndex(a => a[1] === it.ok) }) }
