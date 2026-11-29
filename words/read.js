/* «Чтиво»: свой текст (вставить или сфотографировать) → уровни слов A1–C2, перевод одним словом, проще синоним,
   подсветка трудных слов и фраз, слова — в «Свой вокабуляр» тренажёра. Без ИИ: словари Викисловаря + частотность (data/read/*.json).
   Тексты хранятся на этом устройстве: localStorage wr_docs_<ник>_<язык>. */
const RD = {
  ru: { title: "Чтиво", add: "Новый текст", paste: "Вставь текст", photo: "📷 Фото", ok: "Разобрать", save: "Сохранить", hard: "Сложное", phrases: "Тяжёлые фразы",
        addAll: "Сложные → в тренажёр", added: "в тренажёре", toTrain: "＋ В тренажёр", easier: "проще", noTr: "нет в словаре", part: "часть слова",
        empty: "Пока пусто. Вставь кусок книги или статьи.", del: "Удалить текст?", reading: "Читаю фото…", own: "Свой вокабуляр", words: "слов", mine: "по силам",
        load: "Загружаю словарь…", lvl: { A1: "A1", A2: "A2", B1: "B1", B2: "B2", C1: "C1", C2: "C2+", x: "?" } },
  uk: { title: "Чтиво", add: "Новий текст", paste: "Встав текст", photo: "📷 Фото", ok: "Розібрати", save: "Зберегти", hard: "Складне", phrases: "Важкі фрази",
        addAll: "Складні → у тренажер", added: "у тренажері", toTrain: "＋ У тренажер", easier: "простіше", noTr: "немає в словнику", part: "частина слова",
        empty: "Поки порожньо. Встав шматок книжки чи статті.", del: "Видалити текст?", reading: "Читаю фото…", own: "Свій вокабуляр", words: "слів", mine: "під силу",
        load: "Завантажую словник…", lvl: { A1: "A1", A2: "A2", B1: "B1", B2: "B2", C1: "C1", C2: "C2+", x: "?" } } };
const RT = () => RD[L] || RD.uk;
const LVN = ["A1", "A2", "B1", "B2", "C1", "C2"];
const userCefr = () => ["A1", "A1", "A2", "A2", "B1", "B1", "B2", "B2", "C1", "C1"][lvl() - 1] || "A1";
const docKey = () => `wr_docs_${P.name}_${P.tl || "de"}`;
const docsLoad = () => { try { return JSON.parse(localStorage.getItem(docKey()) || "[]") } catch (e) { return [] } };
const docsSave = ds => { try { localStorage.setItem(docKey(), JSON.stringify(ds)) } catch (e) { toast("localStorage: " + e.message) } };
async function rdDict() {
  D.rd = D.rd || {}; const tl = P.tl || "de";
  if (!D.rd[tl]) D.rd[tl] = getJSON(`data/read/${tl}.json`).catch(() => ({ L: [], F: {} }));
  return D.rd[tl];
}
function rdLook(dict, raw) {        // форма → [лемма, уровень, ru, uk, en, проще]; немецкие сложные слова — по самой длинной знакомой части
  const w = raw.toLowerCase(); let i = dict.F[w];
  if (i !== undefined) return { e: dict.L[i] };
  if ((P.tl || "de") === "de" && w.length > 7) for (let k = 3; k <= w.length - 4; k++) { const j = dict.F[w.slice(k)]; if (j !== undefined) return { e: dict.L[j], part: true } }
  return { e: null };
}
const tokenize = text => text.split(/([A-Za-zÄÖÜäöüßÀ-ÿ’'-]+)/);
function rdAnalyse(dict, text) {
  const toks = tokenize(text), out = [], cnt = { A1: 0, A2: 0, B1: 0, B2: 0, C1: 0, C2: 0, x: 0 };
  for (let n = 0; n < toks.length; n++) {
    const t = toks[n]; if (!t) continue;
    if (n % 2 === 0) { out.push({ s: t }); continue }
    const r = rdLook(dict, t.replace(/^[-']+|[-']+$/g, "")), lv = r.e ? r.e[1] : "x"; cnt[lv]++;
    out.push({ s: t, e: r.e, part: r.part, lv });
  }
  return { out, cnt };
}
const above = (lv, me) => lv === "x" ? false : LVN.indexOf(lv) > LVN.indexOf(me);

/* ---------- список текстов ---------- */
function viewRead(parts) {
  if (parts[1] === "new") return viewReadNew();
  if (parts[1]) return viewDoc(parts[1]);
  const T = RT(), ds = docsLoad();
  app().innerHTML = head() + `<h1>📖 ${T.title}</h1>
    <a class="btn main big" href="#/read/new">＋ ${T.add}</a>
    ${(P.own || []).length ? `<a class="btn" style="margin-top:10px" href="#/own">⭐ ${T.own} (${P.own.length})</a>` : ""}
    <div class="docs">${ds.length ? ds.map(d => `<a class="doc" href="#/read/${d.id}"><b>${esc(d.title)}</b><small class="mute">${new Date(d.at).toLocaleDateString()} · ${d.n || 0} ${T.words}${d.easy != null ? ` · ${d.easy}% ${T.mine}` : ""}</small></a>`).join("") : `<p class="mute">${T.empty}</p>`}</div>
    <p class="mute src">Wiktionary (CC BY-SA 4.0) · kaikki.org · wordfreq</p>`;
}
function viewReadNew() {
  const T = RT();
  app().innerHTML = head() + `<h1>📖 ${T.add}</h1><textarea id="rt" rows="10" placeholder="${T.paste}" lang="${P.tl || "de"}"></textarea>
    <div class="row" style="margin-top:10px"><label class="btn" for="rf">${T.photo}</label><input type="file" id="rf" accept="image/*" capture="environment" hidden>
    <span style="flex:1"></span><button class="main big" id="rok">${T.ok}</button></div><p class="mute" id="rmsg"></p>`;
  $("#rf").onchange = async e => {
    const f = e.target.files[0]; if (!f) return; const msg = $("#rmsg"); msg.textContent = T.reading;
    try {
      if (!window.Tesseract) await new Promise((ok, no) => { const s = document.createElement("script"); s.src = "https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js"; s.onload = ok; s.onerror = no; document.head.appendChild(s) });
      const r = await Tesseract.recognize(f, (P.tl || "de") === "en" ? "eng" : "deu", { logger: m => { if (m.status === "recognizing text") msg.textContent = `${T.reading} ${Math.round(m.progress*100)}%` } });
      const ta = $("#rt"); ta.value = (ta.value ? ta.value + "\n\n" : "") + r.data.text.replace(/-\n(\w)/g, "$1").replace(/([^\n])\n([^\n])/g, "$1 $2"); msg.textContent = "";
    } catch (err) { msg.textContent = "⚠️ " + (err && err.message || err) }
  };
  $("#rok").onclick = () => {
    const text = $("#rt").value.trim(); if (!text) return;
    const ds = docsLoad(), id = Date.now().toString(36), title = text.split(/\s+/).slice(0, 6).join(" ") + (text.split(/\s+/).length > 6 ? "…" : "");
    ds.unshift({ id, title, text, at: Date.now() }); docsSave(ds); location.hash = "#/read/" + id;
  };
}
/* ---------- разбор текста ---------- */
async function viewDoc(id) {
  const T = RT(), ds = docsLoad(), d = ds.find(x => x.id === id); if (!d) { location.hash = "#/read"; return }
  app().innerHTML = head() + `<p class="mute">${T.load}</p>`;
  const dict = await rdDict(), me = userCefr(), { out, cnt } = rdAnalyse(dict, d.text);
  const all = Object.values(cnt).reduce((a, b) => a + b, 0) || 1, easy = Math.round(LVN.filter(l => !above(l, me)).reduce((a, l) => a + cnt[l], 0)*100/all);
  if (d.n !== all || d.easy !== easy) { d.n = all; d.easy = easy; docsSave(ds) }
  // тяжёлые фразы: предложения, где больше всего слов выше уровня
  const sents = []; let cur = { a: 0, h: 0, from: 0 };
  out.forEach((t, i) => { if (t.e !== undefined || t.lv) { cur.a++; if (above(t.lv, me)) cur.h++ } if (/[.!?…]\s*$/.test(t.s) || i === out.length - 1) { cur.to = i; sents.push(cur); cur = { a: 0, h: 0, from: i + 1 } } });
  const thr = sents.map(s => s.a ? s.h/s.a : 0).sort((a, b) => b - a)[Math.floor(sents.length*0.25)] || 1;
  const heavy = new Set(); sents.forEach(s => { if (s.a >= 4 && s.h/s.a >= Math.max(thr, 0.25)) for (let i = s.from; i <= s.to; i++) heavy.add(i) });
  const own = new Set((P.own || []).map(o => o.lemma));
  const html = out.map((t, i) => t.lv ? `<span class="rw lv-${t.lv}${above(t.lv, me) ? " up" : ""}${t.e && own.has(t.e[0]) ? " mine" : ""}${heavy.has(i) ? " hv" : ""}" data-i="${i}">${esc(t.s)}</span>` : `<span class="${heavy.has(i) ? "hv" : ""}">${esc(t.s).replace(/\n/g, "<br>")}</span>`).join("");
  const bar = [...LVN, "x"].map(l => cnt[l] ? `<i class="lv-${l}" style="flex:${cnt[l]}" title="${T.lvl[l]} · ${cnt[l]}"></i>` : "").join("");
  app().innerHTML = head() + `<div class="rdhead"><a href="#/read" class="chip">←</a><b class="rdt" contenteditable="true" id="dt">${esc(d.title)}</b><button class="ghost" id="ddel">🗑</button></div>
    <div class="lvbar">${bar}</div><div class="lvleg">${[...LVN, "x"].map(l => `<span class="lv-${l}">${T.lvl[l]} ${cnt[l]}</span>`).join("")}<b>${easy}% ${T.mine}</b></div>
    <div class="row rdtools"><button class="tog on" id="tg1">✨ ${T.hard}</button><button class="tog" id="tg2">🔥 ${T.phrases}</button><span style="flex:1"></span><button class="ghost" id="addall">${T.addAll}</button></div>
    <div class="rdtext hard" id="rtx">${html}</div><div class="wpop" id="wpop"></div>`;
  $("#dt").onblur = () => { d.title = $("#dt").textContent.trim() || d.title; docsSave(ds) };
  $("#ddel").onclick = () => { if (confirm(T.del)) { docsSave(ds.filter(x => x.id !== id)); location.hash = "#/read" } };
  $("#tg1").onclick = () => { $("#tg1").classList.toggle("on"); $("#rtx").classList.toggle("hard") };
  $("#tg2").onclick = () => { $("#tg2").classList.toggle("on"); $("#rtx").classList.toggle("heavy") };
  const sentenceOf = i => { let a = i, b = i; while (a > 0 && !/[.!?…]\s*$/.test(out[a - 1].s)) a--; while (b < out.length - 1 && !/[.!?…]\s*$/.test(out[b].s)) b++; return out.slice(a, b + 1).map(x => x.s).join("").trim().slice(0, 160) };
  const addWord = (t, i) => { if (!t.e) return false; const ok = ownAdd(t.e, sentenceOf(i)); return ok };
  $("#addall").onclick = () => { let n = 0; out.forEach((t, i) => { if (t.lv && above(t.lv, me) && t.e && (t.e[2] || t.e[3]) && n < 40 && addWord(t, i)) n++ }); toast(`＋${n} · ${T.own}`); viewDoc(id) };
  $("#rtx").onclick = e => {
    const sp = e.target.closest(".rw"); if (!sp) return; const i = +sp.dataset.i, t = out[i], pop = $("#wpop");
    $$(".rw.sel").forEach(x => x.classList.remove("sel")); sp.classList.add("sel"); say(t.s);
    if (!t.e) { pop.innerHTML = `<div class="wcard"><b class="de">${esc(t.s)}</b><p class="mute">${T.noTr}</p></div>`; pop.classList.add("on"); return }
    const [lem, lv, ru, uk, en, simp] = t.e, tr = (L === "ru" ? ru || uk : uk || ru) || en;
    pop.innerHTML = `<div class="wcard"><button class="x" id="wx">✕</button><div><b class="de">${esc(lem)}</b> <span class="lvb lv-${lv}">${T.lvl[lv]}</span>${t.part ? ` <small class="mute">(${T.part})</small>` : ""}</div>
      <div class="wtr">${esc(tr || T.noTr)}</div>${simp ? `<div class="mute">${T.easier}: <b class="de">${esc(simp)}</b></div>` : ""}
      <div class="row" style="margin-top:8px">${sayBtn(lem)}<span style="flex:1"></span>${own.has(lem) ? `<span class="mute">✓ ${T.added}</span>` : `<button class="main" id="wadd">${T.toTrain}</button>`}</div></div>`;
    pop.classList.add("on"); $("#wx").onclick = () => pop.classList.remove("on");
    if ($("#wadd")) $("#wadd").onclick = () => { if (addWord(t, i)) { own.add(lem); $$(`.rw`).forEach(x => { const o = out[+x.dataset.i]; if (o.e && o.e[0] === lem) x.classList.add("mine") }); $("#wadd").outerHTML = `<span class="mute">✓ ${T.added}</span>` } };
  };
}
/* ---------- «Свой вокабуляр» ---------- */
const CEFR2LV = { A1: "A1", A2: "A2", B1: "B1", B2: "B2-C1", C1: "B2-C1", C2: "B2-C1" };
function ownAdd(e, sentence) {
  const [lem, lv, ru, uk, en] = e; P.own = P.own || [];
  if (P.own.some(o => o.lemma === lem)) return false;
  P.own.push({ lemma: lem, lv, tr: { ru: ru || uk || en, uk: uk || ru || en }, ex: sentence || "", at: Date.now() }); save(); cloudSave(); ownHydrate(); return true;
}
function ownHydrate() {          // свои слова → в общий словарь тренажёра; картинка — от самого похожего нарисованного слова
  if (!P || !P.own) return;
  const pool = Object.values(D.lex).filter(x => x.img && x.t > 0);
  P.own.forEach((o, n) => {
    const same = Object.values(D.lex).find(x => x.t > 0 && cmp(x.w).replace(/^(der|die|das|the|to) /, "") === cmp(o.lemma));
    const k = same ? same.k : "own:" + o.lemma; o.k = k;
    if (same) return;
    const mine = new Set(trParts(o.tr[L])), pic = pool.find(x => trParts(x.tr[L]).some(p => mine.has(p)));
    D.lex[k] = { k, w: o.lemma, tr: o.tr, lvl: CEFR2LV[o.lv] || "B1", t: 0, first: 0, n: n, img: pic ? pic.img : "img/own.webp", ex: { de: o.ex || "", uk: "", ru: "" }, me: { de: "", uk: "", ru: "" } };
  });
}
async function viewOwn() {
  if (!(P.own || []).length) { location.hash = "#/read"; return }
  app().innerHTML = head() + `<p class="mute">…</p>`;
  await topic(1).catch(() => null); ownHydrate();
  if (D.locs && D.locs[1] && !D.locs[0]) D.locs[0] = Object.assign({}, D.locs[1], { asset: 1 });
  const words = P.own.map((o, n) => Object.assign({}, word(o.k), { n, first: 0 }));
  const t = { id: 0, name: RT().own, niveau: "A1.1", stufe: 1, line: 0, words, sets: { course: { core: [], chest: [] } }, cast: [] };
  const E = { t, dk: "course", res: [], xp: 0, t0: Date.now(), introUsed: false, newOk: {} };
  intro(E);
}
