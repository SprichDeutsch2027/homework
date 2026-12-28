/* «Грамматика» → 📚 «В тексте»: учебные тексты тем (бывший раздел «Тексты», data/tx/) как упражнение к теме грамматики.
   Текст показывается с пропусками на месте этой грамматики (разметка m[3] в строках текста):
   впиши форму (подсказка — начальная форма из словаря текста G) или выбери из трёх, если подсказка выдала бы ответ (am/um, a/an…).
   После проверки — объяснение Ники (gx текста), 🔊 и 🌐 по строкам, затем задания текста (gq).
   Маршруты: #/gram/<id>/tx (тексты с этой грамматикой), #/gram/<id>/tx/<текст>. Лучший результат — localStorage gram_tx_<язык>. */
const GTX_T = {
  uk: { chip: "У тексті", title: "Граматика в тексті", sub: "Короткі діалоги й розповіді — впиши пропущені форми", gaps: "пропусків", check: "Перевірити",
        again: "Ще раз", more: "📐 Ще завдання до тексту", back: "← До теми", next: "Наступний текст →", score: "Правильно", of: "з", tr: "🌐 Переклад",
        start: "Знайди в тексті місця з цією граматикою й заповни пропуски.", type: "впиши", pick: "вибери", none: "Текстів із цією граматикою поки немає.",
        ok: ["Так!", "Супер!", "Молодець!"], no: ["Майже!", "Подивись ще раз", "Нічого, розберемося"], fill: "Заповни всі пропуски 🙂", all: "Усі тексти", play: "▶ Послухати весь діалог", stop: "⏹ Стоп" },
  ru: { chip: "В тексте", title: "Грамматика в тексте", sub: "Короткие диалоги и рассказы — впиши пропущенные формы", gaps: "пропусков", check: "Проверить",
        again: "Ещё раз", more: "📐 Ещё задания к тексту", back: "← К теме", next: "Следующий текст →", score: "Правильно", of: "из", tr: "🌐 Перевод",
        start: "Найди в тексте места с этой грамматикой и заполни пропуски.", type: "впиши", pick: "выбери", none: "Текстов с этой грамматикой пока нет.",
        ok: ["Да!", "Супер!", "Молодец!"], no: ["Почти!", "Посмотри ещё раз", "Ничего, разберёмся"], fill: "Заполни все пропуски 🙂", all: "Все тексты", play: "▶ Послушать весь диалог", stop: "⏹ Стоп" } };
/* пауза между репликами диалога, мс (28.12, выбрал преподаватель на слух): обычно ≈ 0,65 с, переспрос и ответ на «или — или» быстрее, перед раздумьем дольше; ≈ 0,3 с уже дают тишина в самих записях и запуск следующей */
function gtxGap(a, b, tl) {
  const w = s => s.toLowerCase().match(/[\p{L}\d]+/gu) || [];
  if (a.w === b.w) return 200;
  if ((tl === "en" ? /^(h+m+|well|um|uh)(?!\p{L})/iu : /^(h+m+|na ja|tja|ähm)(?!\p{L})/iu).test(b.s)) return 600;
  const q = b.s.slice(0, 26).includes("?") ? w(b.s.split("?")[0]) : [], p = new Set(w(a.s));
  if (q.length && q.length <= 4 && q.every(t => p.has(t))) return 200;
  return /\?$/.test(a.s) && /\s(oder|or)\s/.test(a.s) ? 150 : 350;
}
const gtxT = () => GTX_T[grL()] || GTX_T.uk;
/* варианты для «выбери», если в текстах мало разных форм */
const GTX_EXTRA = {
  de: { zeit: ["am", "um", "im"], negation: ["nicht", "kein", "keine"], akkusativ: ["einen", "ein", "eine"], possessiv: ["mein", "meine", "dein", "deine", "ihr", "ihre", "Ihr", "Ihre"],
        artikel: ["der", "die", "das"], fragen: ["wie", "wo", "was", "wer"] },
  en: { time: ["on", "at", "in"], articles: ["a", "an", "the"], do: ["do", "does", "don't", "doesn't"], can: ["can", "can't"],
        possess: ["my", "your", "his", "her", "our"] } };
/* грамматика глагола: пропуск — «впиши форму», подсказка — инфинитив */
const GTX_VERB = { de: ["sein", "haben", "praesens", "imperativ", "modal", "vokalwechsel", "trennbar", "perfekt", "praeteritum"], en: ["tobe", "presentsimple", "past", "pastirr", "continuous"] };
/* частые сильные формы A1, которых нет в таблице форм */
const GTX_IRR = { fährst: "fahren", fährt: "fahren", sprich: "sprechen", sprichst: "sprechen", spricht: "sprechen", schau: "schauen", isst: "essen", liest: "lesen",
  nimmst: "nehmen", nimmt: "nehmen", gibst: "geben", gibt: "geben", siehst: "sehen", sieht: "sehen", weißt: "wissen", weiß: "wissen", läufst: "laufen", läuft: "laufen", schläfst: "schlafen", schläft: "schlafen" };
const GTX_SHORT = { "i'm": "i am", "you're": "you are", "he's": "he is", "she's": "she is", "it's": "it is", "we're": "we are", "they're": "they are",
  "don't": "do not", "doesn't": "does not", "isn't": "is not", "aren't": "are not", "can't": "cannot", "can not": "cannot" };
const GTX = { map: {} };
/* все тексты языка → { грамматика: [{tid, topic, x, n}] } и формы грамматики для вариантов */
async function gtxMap(tl) {
  if (GTX.map[tl]) return GTX.map[tl];
  const ix = await txIndex(tl), by = {}, forms = {};
  const topics = await Promise.all(ix.map(t => txTopic(tl, t.id)));
  topics.forEach((d, i) => { if (!d) return; d.texts.forEach(x => {
    const cnt = {};
    x.lines.forEach(ln => ln.m.forEach(m => { if (!m[3]) return; cnt[m[3]] = (cnt[m[3]] || 0) + 1;
      const f = ln.s.substr(m[0], m[1]); (forms[m[3]] = forms[m[3]] || new Set()).add(f.toLowerCase()) }));
    Object.keys(cnt).forEach(g => (by[g] = by[g] || []).push({ tid: x.id, topic: ix[i].id, x, n: cnt[g] }));
  }) });
  return (GTX.map[tl] = { by, forms });
}
const gtxBest = tl => { try { return JSON.parse(localStorage.getItem("gram_tx_" + tl) || "{}") } catch (e) { return {} } };
const gtxNorm = (s, tl) => { let x = String(s || "").toLowerCase().replace(/[’‘`´]/g, "'").replace(/[.,!?;:«»„“”"]/g, " ").replace(/\s+/g, " ").trim();
  if (tl === "de") x = x.replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss");
  else x = x.split(" ").map(w => GTX_SHORT[w] || w).join(" ").replace(/can not/g, "cannot"); return x };
/* таблица форм (data/forms_<язык>.json, её же грузит умная проверка) → инфинитив и все формы глагола */
async function gtxForms(tl) {
  if (GTX.forms && GTX.forms[tl]) return GTX.forms[tl];
  const j = await fetch(`data/forms_${tl}.json`).then(r => r.ok ? r.json() : { f: {} }).catch(() => ({ f: {} }));
  const inv = {}; Object.entries(j.f || {}).forEach(([f, L]) => L.forEach(l => { if (l[1] === "V" || l[1] === "X") (inv[l[0]] = inv[l[0]] || new Set()).add(f) }));
  GTX.forms = GTX.forms || {}; return (GTX.forms[tl] = { f: j.f || {}, inv });
}
const gtxCap = (w, like) => /^[A-ZÄÖÜ]/.test(like) ? w.charAt(0).toUpperCase() + w.slice(1) : w;

/* чип «📚 В тексте» на странице темы грамматики и значки на карточках списка */
async function gtxChip(id) {
  const tl = grTL(), m = await gtxMap(tl), L = m.by[id]; if (!L || !L.length) return;
  const hd = $(".grtopic .rdhead"); if (!hd || hd.querySelector(".gtxchip")) return;
  hd.insertAdjacentHTML("beforeend", `<a class="chip grdlink gtxchip" href="#/gram/${id}/tx">📚 ${gtxT().chip} · ${L.length}</a>`);
}
async function gtxBadges() {
  const tl = grTL(), m = await gtxMap(tl);
  $$(".grcard").forEach(a => { const id = (a.getAttribute("href") || "").split("/")[2], L = m.by[id];
    if (L && L.length && !a.querySelector(".grtxb")) a.insertAdjacentHTML("beforeend", `<i class="grtxb">📚 ${L.length}</i>`) });
}

async function viewGramTx(id, tid) {
  const T = gtxT(), tl = grTL(), lg = grL(), data = await grLoad(tl), t = data.find(z => z.id === id);
  if (!t) { location.hash = "#/gram"; return }
  const m = await gtxMap(tl), L = m.by[id] || [], best = gtxBest(tl);
  if (!tid) {
    app().innerHTML = grHead() + `<div class="gram"><div class="rdhead"><a href="#/gram/${id}" class="chip">←</a><b class="rdt">${esc(t.t)}</b><span class="lvb">${t.lv}</span></div>
      <h1>📚 ${T.title}</h1><p class="mute">${T.sub}</p>
      ${L.length ? `<div class="txlinks gtxlist">${L.map(o => { const b = best[o.tid + "_" + id];
        return `<a class="txcard" href="#/gram/${id}/tx/${o.tid}"><span class="txk">${o.x.kind === "dlg" ? "💬" : "📖"} ${o.n} ${T.gaps}</span><b>${esc(o.x.t)}</b><small>${esc(o.x[lg] || o.x.uk)}</small>${b ? `<i class="grok">✓ ${b[0]}/${b[1]}</i>` : ""}</a>` }).join("")}</div>`
        : `<p class="mute">${T.none}</p>`}</div>`;
    return;
  }
  const k = L.findIndex(o => o.tid === tid), o = L[k];
  if (!o) { location.hash = "#/gram/" + id + "/tx"; return }
  const x = o.x, dlg = x.kind === "dlg", sp = Object.keys(x.who || {}), col = ["#e8590c", "#1971c2", "#2b8a3e", "#9c36b5"], [A, B] = t.cast;
  const FM = await gtxForms(tl), isVerb = (GTX_VERB[tl] || []).includes(id), extra = (GTX_EXTRA[tl] || {})[id] || [];
  const pool = [...new Set([...extra.map(w => w.toLowerCase()), ...[...(m.forms[id] || [])].filter(f => !/\s/.test(f))])];
  /* пропуски: ответ, подсказка (начальная форма) или варианты */
  const gaps = [];
  /* инфинитив слова: слово темы, перекрывающее место (W), словарь текста (G), таблица форм, частые сильные глаголы, -st/-t/-e → -en */
  const verbOf = w => { const k2 = w.replace(/^[-'’]+|[-'’]+$/g, "").toLowerCase().replace(/’/g, "'");
    if (GTX_IRR[k2]) return GTX_IRR[k2];
    const v = (FM.f[k2] || []).find(l => l[1] === "V") || (FM.f[k2] || []).find(l => l[1] === "X"); if (v) return v[0];
    const g = x.G && x.G[k2]; if (g && gtxNorm(g[0], tl) !== gtxNorm(k2, tl)) return g[0];
    if (tl === "de" && /^[a-zäöüß]+(st|t|e)$/.test(k2) && k2.length > 3) return k2.replace(/(st|t|e)$/, "") + "en";
    return k2 };
  const wordLemma = (ln, a, n) => { const mm = ln.m.find(z => z[2] && z[0] < a + n && a < z[0] + z[1]), w = mm && x.W && x.W[mm[2]]; return w ? w.w.replace(/^(der|die|das|the) /i, "") : "" };
  const gapOf = (ln, a, n) => {
    let ans = ln.s.substr(a, n);
    if (isVerb) {
      const h = wordLemma(ln, a, n) || ans.split(/\s+/).map(verbOf).join(" ");
      if (gtxNorm(h, tl) !== gtxNorm(ans, tl)) return { a, n, ans, hint: h };
      const fs = [...(FM.inv[h.toLowerCase()] || [])].filter(f => gtxNorm(f, tl) !== gtxNorm(ans, tl) && !/^ge/.test(f) && f.length <= ans.length + 3);
      if (fs.length >= 2) return { a, n, ans, opts: shuffle([ans, ...shuffle(fs).slice(0, 2).map(f => gtxCap(f, ans))]) };
    }
    /* несколько слов (kommt nicht, doesn't come, wie ist): пропуск — только слово грамматики */
    const ws = ans.split(/\s+/);
    if (ws.length > 1) { const lw = ws.findIndex(w => extra.some(e => e.toLowerCase() === w.toLowerCase().replace(/[.,!?]$/, "")));
      if (lw >= 0) { const off = ans.indexOf(ws[lw], ws.slice(0, lw).join(" ").length); a += off; n = ws[lw].length; ans = ws[lw] } }
    const others = shuffle(pool.filter(p => gtxNorm(p, tl) !== gtxNorm(ans, tl) && !/\s/.test(p) === !/\s/.test(ans))).slice(0, 2);
    return { a, n, ans, opts: shuffle([ans, ...others.map(p => gtxCap(p, ans))]) };
  };
  const lineHTML = (ln, li) => {
    const out = []; let pos = 0;
    ln.m.filter(mm => mm[3] === id).sort((p, q) => p[0] - q[0]).forEach(([a0, n0]) => {
      const gp = gapOf(ln, a0, n0), { a, n, ans } = gp, h = gp.hint || "", gi = gaps.length, typed = !!gp.hint, opts = gp.opts || null;
      if (!typed && opts.length < 2) return;                 // вариантов не нашлось — место остаётся текстом
      gaps.push({ ans, hint: h, opts, li });
      out.push(esc(ln.s.slice(pos, a)));
      out.push(typed ? `<span class="gtxg"><input class="gtxin" data-g="${gi}" autocomplete="off" autocapitalize="off" spellcheck="false" style="width:${Math.max(3, ans.length + 1)}ch"><small>(${esc(h)})</small></span>`
        : `<span class="gtxg"><button class="gtxsel" data-g="${gi}">&nbsp;?&nbsp;</button></span>`);
      pos = a + n });
    out.push(esc(ln.s.slice(pos)));
    const optsRow = gaps.filter(g => g.li === li && g.opts).map(g => `<span class="gtxopts" data-for="${gaps.indexOf(g)}">${g.opts.map(p => `<button class="gro gtxo" data-g="${gaps.indexOf(g)}" data-v="${esc(p)}">${esc(p)}</button>`).join("")}</span>`).join("");
    return out.join("") + (optsRow ? `<span class="gtxrow">${optsRow}</span>` : "");
  };
  const lines = x.lines.map((ln, li) => {
    const html = lineHTML(ln, li), tr = esc(ln[lg] || ln.uk), say = `<button class="txlt gtxsay" data-l="${li}" hidden>🔊</button>`;
    if (!dlg) return `<p class="txl" data-l="${li}"><span class="txs">${html}</span><span class="gtxbt">${say}<button class="txlt" data-t="${li}" title="${T.tr}">🌐</button></span><span class="txtr">${tr}</span></p>`;
    const n = Math.max(0, sp.indexOf(ln.w));
    return `<div class="txl ${n % 2 ? "r" : "l"}" data-l="${li}"><span class="txav" style="background:${col[n % 4]}">${esc((x.who[ln.w] || "?").replace(/^(Herr|Frau|Mrs\.?|Mr\.?) /, "")[0])}</span>
      <div class="txbub"><b class="txn" style="color:${col[n % 4]}">${esc(x.who[ln.w] || "")}</b><div class="txs">${html}</div><div class="txtr">${tr}</div></div><span class="txbt">${say}<button class="txlt" data-t="${li}" title="${T.tr}">🌐</button></span></div>`;
  }).join("");
  const gx = x.gx && x.gx[id] ? x.gx[id][lg === "ru" ? 0 : 1] : "";
  app().innerHTML = grHead() + `<div class="gram txtext gtx"><div class="rdhead"><a href="#/gram/${id}/tx" class="chip">←</a><b class="rdt">${esc(x.t)}</b><span class="lvb">${esc(t.t)}</span></div>
    <div class="grstage txstage"><div class="grbubble l" id="gb">${esc(T.start)}</div><img class="grwho l" id="wa" src="${grSP(A, "talk")}" alt=""><img class="grwho r" id="wb" src="${grSP(B, "idle")}" alt=""></div>
    <div class="row txtools"><button class="tog" id="ttr">${T.tr}</button>${dlg ? `<button class="main" id="gplay" style="display:none">${T.play}</button>` : ""}</div>
    <div class="txbody ${dlg ? "dlg" : "story"}" id="txb">${lines}</div>${gdKeys(tl)}
    <div class="row gtxgo"><button class="main big" id="gchk">${T.check}</button></div><p class="grwhy" id="gw"></p><div id="gq"></div></div>`;
  const body = $("#txb"), wa = $("#wa"), wb = $("#wb"), gb = $("#gb");
  const pose = (n, st) => { (n ? wb : wa).src = grSP(n ? B : A, st); (n ? wa : wb).src = grSP(n ? A : B, "idle") };
  const say = li => { const ln = x.lines[li]; if (typeof txSay === "function") txSay(ln.s, tl, .82, 1, null, dlg && typeof voSex === "function" ? voSex(ln.w) : "f"); else grSpeak(ln.s, tl, .85) };
  /* перевод строки / всего текста */
  $$("[data-t]").forEach(b => b.onclick = () => { const l = b.closest(".txl"); l.classList.toggle("on") });
  $("#ttr").onclick = () => { body.classList.toggle("trall"); $("#ttr").classList.toggle("on") };
  /* «выбери»: кнопка-пропуск показывает варианты своей строки */
  $$(".gtxo").forEach(b => b.onclick = () => { const g = +b.dataset.g; if (gaps[g].done) return;
    $$(`.gtxo[data-g="${g}"]`).forEach(z => z.classList.toggle("on", z === b)); const s = $(`.gtxsel[data-g="${g}"]`); s.textContent = b.dataset.v; s.classList.add("set"); gaps[g].v = b.dataset.v });
  $$(".gtxsel").forEach(b => b.onclick = () => { const r = $(`.gtxopts[data-for="${b.dataset.g}"]`); if (r) r.scrollIntoView({ block: "nearest" }) });
  /* буквы ä ö ü ß — в последний выбранный пропуск */
  const ins = $$(".gtxin"); let last = ins[0] || null;
  ins.forEach((el, i) => { el.onfocus = () => { last = el; const kb = $("#gdkeys"); if (kb) kb.classList.add("on") };
    el.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); (ins[i + 1] || $("#gchk")).focus() } } });
  $$("[data-key]").forEach(b => { b.onmousedown = e => e.preventDefault(); b.onclick = () => { if (!last || last.disabled) return;
    const s = last.selectionStart ?? last.value.length; last.value = last.value.slice(0, s) + b.dataset.key + last.value.slice(last.selectionEnd ?? s); last.focus(); last.selectionStart = last.selectionEnd = s + 1 } });
  /* «Послушать весь диалог»: реплики подряд с живыми паузами; до проверки кнопки нет — запись выдала бы ответы */
  let run = 0; const gplay = $("#gplay"), sexOf = ln => typeof voSex === "function" ? voSex(ln.w) : "f";
  const stopAll = () => { if (!run) return; run = 0; if (typeof VO === "object") VO.el = null; if (typeof shush === "function") shush(); body.querySelectorAll(".txl.cur").forEach(e => e.classList.remove("cur")); if (gplay) { gplay.textContent = T.play; gplay.classList.remove("on") } };
  const playAll = () => {
    if (run) return stopAll();
    const my = run = Date.now(); gplay.textContent = T.stop; gplay.classList.add("on"); if (typeof VO === "object") VO.el = new Audio();
    const step = i => { if (run !== my) return; if (!document.body.contains(body) || i >= x.lines.length) return stopAll();
      const ln = x.lines[i], nx = x.lines[i + 1], el = body.querySelector(`.txl[data-l="${i}"]`);
      body.querySelectorAll(".txl.cur").forEach(e => e.classList.remove("cur")); if (el) { el.classList.add("cur"); el.scrollIntoView({ block: "nearest", behavior: "smooth" }) }
      if (nx && typeof voPre === "function") voPre(nx.s, tl, sexOf(nx));
      txSay(ln.s, tl, .82, 1, () => setTimeout(() => step(i + 1), nx ? gtxGap(ln, nx, tl) : 0), sexOf(ln)) };
    step(0) };
  if (gplay) { gplay.onclick = playAll; window.addEventListener("hashchange", stopAll, { once: true }) }
  $$(".gtxsay").forEach(b => b.onclick = () => { stopAll(); say(+b.dataset.l) });
  const pick = a => a[Math.floor(Math.random() * a.length)];
  $("#gchk").onclick = () => {
    ins.forEach(el => { gaps[+el.dataset.g].v = el.value });
    if (gaps.some(g => !String(g.v || "").trim())) { gb.textContent = T.fill; pose(1, "talk"); return }
    let sc = 0;
    gaps.forEach((g, gi) => { const ok = gtxNorm(g.v, tl) === gtxNorm(g.ans, tl); g.done = true; if (ok) sc++;
      const wrap = $(`[data-g="${gi}"]`).closest(".gtxg");
      wrap.innerHTML = ok ? `<b class="gtxok">${esc(g.ans)}</b>` : `<s class="gtxbad">${esc(g.v)}</s> <b class="gtxok">${esc(g.ans)}</b>`;
      const r = $(`.gtxopts[data-for="${gi}"]`); if (r) r.remove() });
    $$(".gtxrow").forEach(r => { if (!r.children.length) r.remove() });
    const kb = $("#gdkeys"); if (kb) kb.remove();
    $$(".gtxsay").forEach(b => b.hidden = false); if (gplay) gplay.style.display = "";
    const good = sc === gaps.length; pose(good ? 0 : 1, good ? "cheer" : "oops");
    gb.textContent = `${good ? pick(T.ok) : pick(T.no)} ${T.score}: ${sc} ${T.of} ${gaps.length}`;
    $("#gw").innerHTML = gx ? `📐 ${esc(gx)}` : "";
    const b2 = gtxBest(tl), key = x.id + "_" + id, prev = b2[key]; if (!prev || sc >= prev[0]) { b2[key] = [sc, gaps.length]; try { localStorage.setItem("gram_tx_" + tl, JSON.stringify(b2)) } catch (e) { } }
    const nx = L[k + 1];
    $(".gtxgo").innerHTML = `${x.gq && x.gq.length ? `<button class="main" id="gmore">${T.more} · ${x.gq.length}</button>` : ""}<button class="ghost" id="gagain">${T.again}</button>${nx ? `<a class="btn ghost" href="#/gram/${id}/tx/${nx.tid}">${T.next}</a>` : `<a class="btn ghost" href="#/gram/${id}/tx">${T.all}</a>`}<a class="btn ghost" href="#/gram/${id}">${T.back}</a>`;
    $("#gagain").onclick = () => { stopAll(); viewGramTx(id, tid) };
    if ($("#gmore")) $("#gmore").onclick = () => { stopAll(); $("#gmore").remove(); quiz(0, 0) };
  };
  /* задания текста (gq): выбор из трёх, как быстрый тест темы */
  const G = grT();
  const quiz = (q, sc) => {
    const box = $("#gq");
    if (q >= x.gq.length) { pose(0, "cheer"); gb.textContent = `${G.score}: ${sc} ${G.of} ${x.gq.length}${sc === x.gq.length ? " 🎉" : ""}`; box.innerHTML = ""; box.scrollIntoView({ block: "nearest" }); gb.scrollIntoView({ block: "center" }); return }
    const [s, opts, ok, wr, wu] = x.gq[q];
    box.innerHTML = `<div class="grq">${esc(s).replace("___", "<u>&nbsp;?&nbsp;</u>")}</div><div class="gropts">${opts.map((p, n) => `<button class="gro" data-n="${n}">${esc(p)}</button>`).join("")}</div><p class="grwhy" id="gqw"></p>`;
    box.scrollIntoView({ block: "nearest" });
    $$("#gq .gro").forEach(b => b.onclick = () => { stopAll(); const n = +b.dataset.n, good = n === ok;
      $$("#gq .gro").forEach(z => { z.disabled = true; if (+z.dataset.n === ok) z.classList.add("ok") }); if (!good) b.classList.add("no");
      pose(good ? 0 : 1, good ? "cheer" : "oops"); $("#gqw").textContent = lg === "ru" ? wr : wu; grSpeak(s.replace("___", opts[ok]), tl, .9, A);
      box.insertAdjacentHTML("beforeend", `<button class="main" id="gqn">${G.next} →</button>`); $("#gqn").onclick = () => quiz(q + 1, sc + (good ? 1 : 0)) });
  };
}
