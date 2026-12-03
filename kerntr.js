/* Sprich-Kern, шаг 7: перевод DE / EN → RU по правилам (перенос по разбору), украинский — через ruuk.js. Без сети и без чужого ИИ.
   В браузере — window.sdKernTr, в Node — require.
   await sdKernTr.translate("Am Wochenende fahre ich nach Berlin.", "de", env) → {ru: "На выходных я еду в Берлин.", uk, conf, unk: [незнакомые слова], how: "rule"}
   env = {P: sdParse, pload — веса parse.js, M: sdMorph, load — morph.js (words/data/mo/<de|en|ru|uk>), tload(tl, f) — словарь tr2 (words/data/tr2/<de|en>/f.json),
          ruuk(ru) → uk (необязательно)}
   Как работает: разбор parse.js (дерево UD + признаки) → для каждой части предложения: подлежащее, глагольная группа (время, модальный, пассив, отрицание),
   дополнения и обстоятельства → русский порядок (подлежащее перед глаголом, вопросительное слово первым, придаточное: союз + подлежащее + глагол)
   → слово: лемма и перевод по словарю tr2 (+ таблица LEX) → падеж из роли (подлежащее — им., дополнение — вин. / дат., предлог → предлог + падеж: mit + Dat → с + твор.)
   → формы morph.js (ru): согласование прилагательного и «который» с русским существительным, глагол — лицо / число / род подлежащего, прошедшее, будущее, повелительное.
   Особые случаи: haben → «у меня есть / нет», es gibt / there is → «есть / нет», kein → «нет / не», sein / be в настоящем не переводится, man → безличное,
   gern → «люблю + инф.», gefallen / like → «нравиться», пассив → неопределённо-личное («напитки приносят»), heißen → «меня зовут», brauchen / need → «мне нужен». */
(function (root) {
  "use strict";
  const T = {};
  const lo = s => String(s || "").toLowerCase();
  const own = (o, k) => o && Object.prototype.hasOwnProperty.call(o, k);
  const trH = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0 } return h >>> 0 };
  const N = s => lo(s).replace(/ё/g, "е");

  // ================= словарь tr2 =================
  const TC = new Map();
  const tget = (env, tl, f) => { const k = tl + "/" + f; if (!TC.has(k)) TC.set(k, Promise.resolve(env.tload(tl, f)).then(x => x || {}).catch(() => ({}))); return TC.get(k) };
  async function trVal(env, tl, k) { const d = await tget(env, tl, "f" + (trH(k) % 1024).toString(16).padStart(3, "0")); return own(d, k) ? d[k] : undefined }
  async function trEnt(env, tl, id) { if (id == null || id < 0) return null; const d = await tget(env, tl, "l" + (id >> 9)); const e = d && d[id]; return e ? Object.assign(e.slice(), { id }) : null }
  /* корпусный выбор (tools/kerntr/kt_lex.py): номер леммы tr2 → [[ru, Dice × 1000, в толковании, совместно], …] */
  const KC = new Map();
  async function corp(env, tl, id) { if (id == null || !env.kload) return null; const f = "x" + (id % 64).toString(16).padStart(2, "0"), k = tl + f;
    if (!KC.has(k)) KC.set(k, Promise.resolve(env.kload(tl, f)).then(x => x || {}).catch(() => ({}))); const d = await KC.get(k); return d[id] || null }
  /* значение по соседу (tools/kerntr/kt_ctx.py): номер леммы → {номер леммы-соседа: [ru, совместно]}; сосед — главное слово или зависимое в разборе */
  async function ctxBucket(env, tl, id) { if (id == null || !env.kload) return null; const f = "c" + (id % 64).toString(16).padStart(2, "0"), k = tl + f;
    if (!KC.has(k)) KC.set(k, Promise.resolve(env.kload(tl, f)).then(x => x || {}).catch(() => ({}))); const d = await KC.get(k); return d[id] || null }
  async function ctxPick(env, C, w, L) {
    if (!L || L.id == null || !C.W || !/^(NOUN|VERB|ADJ)$/.test(w.up)) return null; const X = await ctxBucket(env, C.tl, L.id); if (!X) return null;
    const rel = C.W.filter(x => x !== w && (x.i === w.h || x.h === w.i || w.rel === "conj" && x.i === (C.W.find(y => y.i === w.h) || {}).h) && /^(NOUN|PROPN|VERB|ADJ|ADV|AUX)$/.test(x.up));
    let best = null; for (const x of rel) { const Lx = await srcLex(env, C, x); if (!Lx || Lx.id == null) continue; const v = X[Lx.id]; if (v && (!best || v[1] > best[1])) best = v }
    return best ? best[0] : null }
  /* форма → запись [лемма, ru, uk, частота]; up — часть речи по разбору (сущ. / причастие-глагол / прилагательное) */
  async function trForm(env, tl, form, up) {
    const k = lo(form).replace(/’/g, "'"); let v = await trVal(env, tl, k);
    if (v === undefined && tl === "de") for (const x of [k.replace(/ss/g, "ß"), k.replace(/ß/g, "ss")]) if (v === undefined && x !== k) v = await trVal(env, tl, x);
    if (v === undefined) return null;
    if (!Array.isArray(v)) return trEnt(env, tl, v);
    let id;
    if (up === "NOUN" || up === "PROPN") id = v[0] >= 0 ? v[0] : v[1];
    else if (v.length > 2) id = up === "VERB" || up === "AUX" ? v[2] : up === "ADJ" ? v[1] : v[2];
    else id = v[1];
    return trEnt(env, tl, id);
  }
  /* варианты перевода из толкования: «идти, ходить; (о делах) получаться» → [идти, ходить, получаться] */
  const gloss = g => String(g || "").replace(/\([^)]*\)/g, " ").replace(/«[^»]*»/g, " ").replace(/\[[^\]]*\]/g, " ").split(/[;,/]/)
    .map(x => x.replace(/\s+/g, " ").trim().replace(/^(-|—|–)\s*/, "")).filter(x => x && !/[a-zäöüß…=+]|^-|-$/i.test(x) && x.split(" ").length <= 3);

  // ================= морфология (ru) =================
  const AC = new Map(), IC = new Map(), LC = new Map();
  const ana = (env, w) => { const k = N(w); if (!AC.has(k)) AC.set(k, env.M.skAnalyze("ru", k, env.load).catch(() => [])); return AC.get(k) };
  const infl = (env, l, want) => { const k = l + "|" + want; if (!IC.has(k)) IC.set(k, env.M.skInflect("ru", l, want, env.load).catch(() => null)); return IC.get(k) };
  const gset = a => a.gr || new Set(String(a.tag || "").split(/[ ,]/));
  /* русское слово → {l, pos: N|V|A|D|X, g, anim, pl (только мн.), fix (не склоняется), asp, tran, w (слова фразы)} */
  async function ruInfo(env, word, want) {
    const key = word + "|" + want; if (LC.has(key)) return LC.get(key);
    const p = (async () => {
      const ws = word.split(" ");
      if (ws.length > 1) {                              // фраза: «телефонный звонок», «к сожалению», «быть должным»
        if (want === "N") { const f0 = await ruInfo(env, ws[0], "A"), n0 = await ruInfo(env, ws[0], "N");
          if (n0.pos === "N" && f0.pos !== "A" && N(n0.l) === N(ws[0])) { const t = ws.slice(1).join(" "); return Object.assign({}, n0, { tailN: t }) }
          const h = await ruInfo(env, ws[ws.length - 1], "N"); if (h && h.pos === "N") { if (f0.pos !== "A") return h; return Object.assign({}, h, { phr: ws.slice(0, -1), l: h.l }) } }
        if (want === "V") { const h = await ruInfo(env, ws[0], "V"); if (h && h.pos === "V") return Object.assign({}, h, { tail: ws.slice(1).join(" ") }) }
        return { l: word, pos: "X", fixed: 1 } }
      const A = (await ana(env, word)).filter(a => !/Infr|Arch|Erro|Dist|Slng/.test(a.tag));
      const pick = (f) => A.find(f);
      let a;
      if (want === "N") a = pick(x => x.pos === "NOUN" && gset(x).has("nomn") && N(x.l) === N(word) && gset(x).has("inan")) || pick(x => x.pos === "NOUN" && gset(x).has("nomn") && N(x.l) === N(word)) || pick(x => x.pos === "NOUN" && gset(x).has("nomn") && gset(x).has("inan") && !/V-/.test(x.tag) && A.some(y => y.l === x.l && gset(y).has("anim"))) || pick(x => x.pos === "NOUN" && gset(x).has("nomn") && !/V-/.test(x.tag)) || pick(x => x.pos === "NOUN" && gset(x).has("nomn")) || pick(x => x.pos === "ADJF" && gset(x).has("plur") && gset(x).has("nomn")) || pick(x => x.pos === "NOUN");
      else if (want === "V") a = pick(x => x.pos === "INFN");
      else if (want === "A") a = pick(x => x.pos === "ADJF" && N(x.l) === N(word)) || pick(x => x.pos === "ADJF" && gset(x).has("nomn") && gset(x).has("masc")) || pick(x => x.pos === "ADJF") || pick(x => x.pos === "PRTF");
      else if (want === "D") a = pick(x => x.pos === "ADVB") || pick(x => x.pos === "PRED") || pick(x => x.pos === "ADJS" && gset(x).has("neut")) || pick(x => x.pos === "COMP");
      if (!a) a = A[0];
      if (!a) return { l: word, pos: "X", unk: 1 };
      // несловарное слово на гласную (капучино, латте, эспрессо) — несклоняемое существительное
      if (want === "N" && a.guess && a.pos !== "NOUN" && /[оеиую]$/.test(N(word)) && !/[ыи]е$|ие$|ое$/.test(N(word))) return { l: word, pos: "N", form: word, g: /(кофе|виски)$/.test(N(word)) ? "masc" : "neut", anim: false, fix: true };
      const g = gset(a), P = { NOUN: "N", INFN: "V", VERB: "V", ADJF: "A", PRTF: "A", ADVB: "D", PRED: "D", COMP: "D", ADJS: "S", NPRO: "P", NUMR: "M", PREP: "R", CONJ: "C", PRCL: "Q", INTJ: "I" }[a.pos] || "X";
      const o = { l: a.l, pos: P, form: word }; if (a.guess) o.guess = 1;
      if (P === "N") { o.g = g.has("femn") ? "femn" : g.has("neut") ? "neut" : "masc"; o.anim = g.has("anim"); o.pl = g.has("Pltm") || (a.pos === "NOUN" && g.has("plur") && N(a.l) !== N(word) && !/^(люди|дети)$/.test(N(word)));
        o.fix = g.has("Fixd"); o.name = g.has("Name") || g.has("Surn") || g.has("Geox"); if (a.pos === "ADJF") { o.adjN = 1; o.pl = g.has("plur") } }
      if (P === "V") { o.asp = g.has("perf") ? "perf" : "impf"; o.tran = g.has("tran") }
      if (P === "D" && a.pos !== "ADVB") o.l = word;
      if (a.pos === "PRTF" && want === "A" && N(word) !== N(a.l)) { o.prtf = a.l; o.l = word }
      return o })();
    LC.set(key, p); return p;
  }
  const CASE = { nom: "nomn", gen: "gent", dat: "datv", acc: "accs", ins: "ablt", loc: "loct", loc2: "loc2" };
  const LOC2 = new Set("лес сад пол берег шкаф угол мост порт аэропорт снег год глаз нос рот лед край крым бал ряд плен дым мех бок верх низ луг пруд час цвет шарф".split(" "));
  /* существительное в падеже и числе */
  async function nounForm(env, I, cas, num) {
    if (I.pos !== "N") return I.form || I.l;
    if (I.fix) return I.l;
    if (I.pl) num = "plur";
    if (SINGONLY.has(N(I.l))) num = "sing";
    let c = CASE[cas] || cas;
    if (c === "loc2") c = LOC2.has(N(I.l)) ? "loc2" : "loct";
    if (I.adjN) { const f = await infl(env, I.l, `${c} ${num === "plur" ? "plur" : I.g + " sing"}${c === "accs" && I.anim ? " anim" : ""}`); return f || I.form }
    let f = c === "accs" && I.anim === false ? await infl(env, I.l, `accs ${num === "plur" ? "plur" : "sing"} inan`) : null;
    if (!f) f = await infl(env, I.l, `${c} ${num === "plur" ? "plur" : "sing"}`);
    if (!f && c === "loc2") f = await infl(env, I.l, `loct ${num === "plur" ? "plur" : "sing"}`);
    if (!f) f = await infl(env, I.l, `${c} ${num === "plur" ? "sing" : "plur"}`);
    if (!f) return I.form || I.l;
    if (I.phr) { const pre = []; for (const w of I.phr) pre.push(await adjForm(env, w, { g: I.g, num, cas, anim: I.anim })); return pre.join(" ") + " " + f }
    return I.tailN ? f + " " + I.tailN : f;
  }
  /* прилагательное / местоимение-прилагательное, согласованное с существительным */
  async function adjForm(env, l, h) {
    const c = CASE[h.cas] || h.cas || "nomn", cc = c === "loc2" ? "loct" : c;
    const want = `${cc} ${h.num === "plur" ? "plur" : h.g + " sing"}${cc === "accs" && (h.num === "plur" || h.g === "masc") ? (h.anim ? " anim" : " inan") : ""}`;
    const A = await ana(env, l); const a = A.find(x => x.pos === "ADJF" && N(x.l) === N(l)) || A.find(x => x.pos === "ADJF" || x.pos === "PRTF") || A.find(x => x.pos === "NUMR" || x.pos === "NPRO");
    if (!a) return l;
    return (await infl(env, a.l, want)) || l;
  }
  /* глагол: {tense: pres|past|fut, per, num, g, imp, cond} */
  async function verbForm(env, I, f) {
    if (I.pos !== "V") return { v: I.form || I.l };
    const l = I.l, tail = I.tail ? " " + I.tail : "";
    if (f.inf) return { v: l + tail };
    if (f.imp) return { v: ((await infl(env, l, `impr ${f.num === "plur" ? "plur" : "sing"} excl`)) || (await infl(env, l, `impr ${f.num === "plur" ? "plur" : "sing"}`)) || l) + tail };
    if (f.tense === "past" || f.cond) { const v = (await infl(env, l, f.num === "plur" ? "past plur" : `past ${f.g || "masc"} sing`)) || l; return { v: v + (f.cond ? " бы" : "") + tail } }
    if (f.tense === "fut") { if (I.asp === "perf") return { v: ((await infl(env, l, `${f.per}per ${f.num} futr`)) || l) + tail };
      const b = await infl(env, "быть", `${f.per}per ${f.num} futr`); return { v: b + " " + l + tail } }
    const t = I.asp === "perf" ? "futr" : "pres";
    return { v: ((await infl(env, l, `${f.per}per ${f.num} ${t}`)) || l) + tail };
  }
  async function shortAdj(env, l, g, num) { const A = await ana(env, l); const a = A.find(x => x.pos === "ADJF" || x.pos === "ADJS" || x.pos === "PRTF"); if (!a) return l;
    return (await infl(env, a.l, num === "plur" ? "ADJS plur" : `ADJS ${g || "masc"} sing`)) || (await infl(env, a.l, num === "plur" ? "PRTS plur" : `PRTS ${g || "masc"} sing`)) || l }

  // ================= таблицы =================
  const PRON = {   // русские личные местоимения: им., род., дат., вин., твор., предл.; после предлога — н-
    "я": ["я", "меня", "мне", "меня", "мной", "мне"], "ты": ["ты", "тебя", "тебе", "тебя", "тобой", "тебе"], "он": ["он", "его", "ему", "его", "им", "нём"],
    "она": ["она", "её", "ей", "её", "ей", "ней"], "оно": ["оно", "его", "ему", "его", "им", "нём"], "мы": ["мы", "нас", "нам", "нас", "нами", "нас"],
    "вы": ["вы", "вас", "вам", "вас", "вами", "вас"], "Вы": ["Вы", "Вас", "Вам", "Вас", "Вами", "Вас"], "они": ["они", "их", "им", "их", "ими", "них"],
    "себя": ["себя", "себя", "себе", "себя", "собой", "себе"], "это": ["это", "этого", "этому", "это", "этим", "этом"], "что": ["что", "чего", "чему", "что", "чем", "чём"],
    "кто": ["кто", "кого", "кому", "кого", "кем", "ком"], "всё": ["всё", "всего", "всему", "всё", "всем", "всём"], "все": ["все", "всех", "всем", "всех", "всеми", "всех"],
    "что-то": ["что-то", "чего-то", "чему-то", "что-то", "чем-то", "чём-то"], "кто-то": ["кто-то", "кого-то", "кому-то", "кого-то", "кем-то", "ком-то"],
    "ничего": ["ничто", "ничего", "ничему", "ничего", "ничем", "нём"], "никто": ["никто", "никого", "никому", "никого", "никем", "ком"], "тот": ["тот", "того", "тому", "того", "тем", "том"] };
  const CI = { nom: 0, gen: 1, dat: 2, acc: 3, ins: 4, loc: 5, loc2: 5 };
  const pronForm = (p, cas, prep) => { const F = PRON[p]; if (!F) return p; let f = F[CI[cas] || 0]; if (prep && /^(его|ему|им|её|ей|их|ими)$/.test(f) && /^(он|она|оно|они)$/.test(p)) f = "н" + f.replace(/^е/, "е"); if (prep && f === "нее") f = "неё"; return f };
  const PERS = { "я": [1, "sing"], "ты": [2, "sing"], "он": [3, "sing", "masc"], "она": [3, "sing", "femn"], "оно": [3, "sing", "neut"], "мы": [1, "plur"], "вы": [2, "plur"], "Вы": [2, "plur"], "они": [3, "plur"], "это": [3, "sing", "neut"], "кто": [3, "sing", "masc"], "что": [3, "sing", "neut"], "всё": [3, "sing", "neut"], "все": [3, "plur"], "никто": [3, "sing", "masc"], "ничего": [3, "sing", "neut"], "кто-то": [3, "sing", "masc"], "что-то": [3, "sing", "neut"] };
  const POSS = { "я": "мой", "ты": "твой", "мы": "наш", "вы": "ваш", "Вы": "Ваш", "он": "его", "она": "её", "оно": "его", "они": "их" };

  // --- немецкий ---
  const DE = {
    pron: { ich: "я", mich: "я", mir: "я", du: "ты", dich: "ты", dir: "ты", er: "он", ihn: "он", ihm: "он", es: "оно", wir: "мы", uns: "мы", ihr: "вы", euch: "вы",
      sie: "она", ihnen: "они", man: "man", sich: "себя", das: "это", dies: "это", dieses: "это", was: "что", wer: "кто", wen: "кто", wem: "кто", wessen: "кто", alles: "всё", alle: "все",
      etwas: "что-то", nichts: "ничего", jemand: "кто-то", jemanden: "кто-то", jemandem: "кто-то", niemand: "никто", niemanden: "никто", niemandem: "никто", einer: "один", eine: "одна", eins: "одно", beide: "оба" },
    poss: { mein: "я", dein: "ты", sein: "он", ihr: "она", unser: "мы", euer: "вы", eur: "вы" },
    caseOf: { Nom: "nom", Acc: "acc", Dat: "dat", Gen: "gen" },
    modal: { können: "мочь", müssen: "должен", sollen: "должен", wollen: "хотеть", mögen: "хотеть", möchten: "хотеть", dürfen: "мочь" },
    neg: /^(nicht)$/i,
  };
  /* предлог + падеж DE → [русский предлог, падеж]; null — особый случай в коде */
  const PREP_DE = {
    "in|dat": ["в", "loc2"], "in|acc": ["в", "acc"], "an|dat": ["на", "loc2"], "an|acc": ["к", "dat"], "auf|dat": ["на", "loc2"], "auf|acc": ["на", "acc"],
    "mit": ["с", "ins"], "nach": ["в", "acc"], "zu": ["к", "dat"], "von": ["от", "gen"], "aus": ["из", "gen"], "bei": ["у", "gen"], "für": ["для", "gen"], "ohne": ["без", "gen"],
    "um": ["в", "acc"], "über|dat": ["над", "ins"], "über|acc": ["о", "loc"], "unter|dat": ["под", "ins"], "unter|acc": ["под", "acc"], "vor|dat": ["перед", "ins"], "vor|acc": ["перед", "ins"],
    "hinter": ["за", "ins"], "neben": ["рядом с", "ins"], "zwischen": ["между", "ins"], "gegen": ["против", "gen"], "seit": ["с", "gen"], "durch": ["через", "acc"], "während": ["во время", "gen"],
    "wegen": ["из-за", "gen"], "bis": ["до", "gen"], "ab": ["с", "gen"], "gegenüber": ["напротив", "gen"], "außer": ["кроме", "gen"], "trotz": ["несмотря на", "acc"], "statt": ["вместо", "gen"],
    "anstatt": ["вместо", "gen"], "innerhalb": ["в течение", "gen"], "außerhalb": ["за пределами", "gen"], "entlang": ["вдоль", "gen"], "dank": ["благодаря", "dat"], "per": ["по", "dat"],
    "pro": ["в", "acc"], "laut": ["по", "dat"], "je": ["на", "acc"], "als": ["как", "nom"], "wie": ["как", "nom"], "gegen|time": ["около", "gen"], "um|herum": ["вокруг", "gen"] };
  // --- английский ---
  const EN = {
    pron: { i: "я", me: "я", you: "ты", he: "он", him: "он", she: "она", her: "она", it: "оно", we: "мы", us: "мы", they: "они", them: "они", myself: "себя", yourself: "себя", himself: "себя", herself: "себя",
      themselves: "себя", ourselves: "себя", this: "это", that: "это", what: "что", who: "кто", whom: "кто", everything: "всё", everyone: "все", everybody: "все", all: "все",
      something: "что-то", nothing: "ничего", someone: "кто-то", somebody: "кто-то", nobody: "никто", anything: "что-нибудь", anyone: "кто-нибудь", one: "один", both: "оба", these: "это", those: "те" },
    poss: { my: "я", your: "ты", his: "он", her: "она", its: "оно", our: "мы", their: "они" },
  };
  const PREP_EN = { in: ["в", "loc2"], on: ["на", "loc2"], at: ["в", "loc2"], to: ["в", "acc"], into: ["в", "acc"], from: ["из", "gen"], with: ["с", "ins"], for: ["для", "gen"], about: ["о", "loc"],
    by: ["у", "gen"], of: ["", "gen"], after: ["после", "gen"], before: ["до", "gen"], without: ["без", "gen"], near: ["около", "gen"], under: ["под", "ins"], over: ["над", "ins"],
    between: ["между", "ins"], during: ["во время", "gen"], until: ["до", "gen"], till: ["до", "gen"], since: ["с", "gen"], through: ["через", "acc"], across: ["через", "acc"], behind: ["за", "ins"],
    against: ["против", "gen"], like: ["как", "nom"], as: ["как", "nom"], around: ["вокруг", "gen"], among: ["среди", "gen"], toward: ["к", "dat"], towards: ["к", "dat"], next: ["рядом с", "ins"],
    inside: ["внутри", "gen"], outside: ["у", "gen"], above: ["над", "ins"], below: ["под", "ins"], along: ["вдоль", "gen"], except: ["кроме", "gen"], per: ["в", "acc"], than: ["чем", "nom"] };
  /* «на», а не «в»: на работе, на почте, на вокзале… */
  const NA = new Set(("работа почта вокзал кухня улица концерт урок площадь остановка рынок море юг север запад восток этаж лекция вечеринка выставка стадион фабрика завод курс курсы " +
    "озеро пляж балкон станция экзамен встреча собрание праздник свадьба каникулы выходные неделя родина дача спектакль семинар конференция занятие экскурсия велосипед машина автобус " +
    "поезд самолет такси метро трамвай корабль лодка мотоцикл гора остров берег карта сайт экран фотография фото картинка страница бумага стол стул диван кровать пол стена окно дверь " +
    "полка крыша поле луг рисунок день рождения обед ужин завтрак тренировка фестиваль ярмарка вечер танцы перерыв пенсия больничный прием консультация собеседование почта парковка " +
    "автостоянка рецепция улица проспект бульвар пляж каток корт").split(" "));
  const NA_ACC_VERB = new Set("ехать поехать идти пойти ходить ездить приходить прийти приезжать приехать".split(" "));
  /* дни, месяцы, времена года, части суток — «в понедельник», «в январе», «летом», «вечером» */
  const DAYS = new Set("понедельник вторник среда четверг пятница суббота воскресенье".split(" "));
  const MONTHS = new Set("январь февраль март апрель май июнь июль август сентябрь октябрь ноябрь декабрь".split(" "));
  const PARTDAY = { "утро": "утром", "вечер": "вечером", "ночь": "ночью", "день": "днём", "лето": "летом", "зима": "зимой", "весна": "весной", "осень": "осенью", "полдень": "в полдень", "обед": "в обед", "полночь": "в полночь", "утра": "утром" };
  const NUMS = { de: { null: 0, eins: 1, ein: 1, eine: 1, zwei: 2, drei: 3, vier: 4, fünf: 5, sechs: 6, sieben: 7, acht: 8, neun: 9, zehn: 10, elf: 11, zwölf: 12, dreizehn: 13, vierzehn: 14, fünfzehn: 15, sechzehn: 16, siebzehn: 17, achtzehn: 18, neunzehn: 19, zwanzig: 20, dreißig: 30, vierzig: 40, fünfzig: 50, sechzig: 60, siebzig: 70, achtzig: 80, neunzig: 90, hundert: 100, tausend: 1000 },
    en: { zero: 0, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12, thirteen: 13, fourteen: 14, fifteen: 15, sixteen: 16, seventeen: 17, eighteen: 18, nineteen: 19, twenty: 20, thirty: 30, forty: 40, fifty: 50, sixty: 60, seventy: 70, eighty: 80, ninety: 90, hundred: 100, thousand: 1000 } };
  const RUNUM = { 0: "ноль", 1: "один", 2: "два", 3: "три", 4: "четыре", 5: "пять", 6: "шесть", 7: "семь", 8: "восемь", 9: "девять", 10: "десять", 11: "одиннадцать", 12: "двенадцать", 13: "тринадцать", 14: "четырнадцать", 15: "пятнадцать", 16: "шестнадцать", 17: "семнадцать", 18: "восемнадцать", 19: "девятнадцать", 20: "двадцать", 30: "тридцать", 40: "сорок", 50: "пятьдесят", 60: "шестьдесят", 70: "семьдесят", 80: "восемьдесят", 90: "девяносто", 100: "сто", 1000: "тысяча" };
  const SINGONLY = new Set("спорт еда информация мебель одежда обувь посуда молоко сахар мясо масло соль музыка погода почта связь интернет".split(" "));
  const COUNTRY = { Kyjiw: "Киев", Kiew: "Киев", Kyiv: "Киев", Charkiw: "Харьков", Odessa: "Одесса", Lwiw: "Львов", Syrien: "Сирия", Ukraine: "Украина", Türkei: "Турция", Polen: "Польша", Russland: "Россия", Afghanistan: "Афганистан", Irak: "Ирак", Iran: "Иран", Rumänien: "Румыния",
    Bulgarien: "Болгария", Italien: "Италия", Spanien: "Испания", Frankreich: "Франция", Griechenland: "Греция", Kroatien: "Хорватия", Serbien: "Сербия", Ungarn: "Венгрия", Österreich: "Австрия",
    Schweiz: "Швейцария", Deutschland: "Германия", England: "Англия", Amerika: "Америка", Kanada: "Канада", China: "Китай", Japan: "Япония", Indien: "Индия", Vietnam: "Вьетнам", Eritrea: "Эритрея",
    Marokko: "Марокко", Tunesien: "Тунис", Ägypten: "Египет", Georgien: "Грузия", Armenien: "Армения", Moldau: "Молдова", Kasachstan: "Казахстан", Brasilien: "Бразилия", Mexiko: "Мексика",
    Portugal: "Португалия", Niederlande: "Нидерланды", Belgien: "Бельгия", Dänemark: "Дания", Schweden: "Швеция", Norwegen: "Норвегия", Finnland: "Финляндия", Tschechien: "Чехия",
    Slowakei: "Словакия", Albanien: "Албания", Libanon: "Ливан", Pakistan: "Пакистан", Europa: "Европа", Afrika: "Африка", Asien: "Азия", Australien: "Австралия",
    Syria: "Сирия", Turkey: "Турция", Poland: "Польша", Russia: "Россия", Germany: "Германия", France: "Франция", Spain: "Испания", Italy: "Италия", Canada: "Канада", Japan_: "", Ukraine_: "" };
  const ALT = [["д", "жать"], ["т", "чать"], ["з", "жать"], ["с", "шать"], ["ст", "щать"], ["в", "влять"], ["б", "блять"], ["п", "плять"], ["м", "млять"], ["д", "ждать"]];
  const ORDG = { 1: "первого", 2: "второго", 3: "третьего", 4: "четвёртого", 5: "пятого", 6: "шестого", 7: "седьмого", 8: "восьмого", 9: "девятого", 10: "десятого", 11: "одиннадцатого", 12: "двенадцатого" };
  const numClass = n => { n = Math.abs(n); const d = n % 10, t = n % 100; return t >= 11 && t <= 14 ? 5 : d === 1 ? 1 : d >= 2 && d <= 4 ? 2 : 5 };

  /* LEX — перевод, когда первое значение tr2 не годится для перевода предложения (лемма в нижнем регистре → русская лемма; по части речи: {V:…, N:…}) */
  const LEX = { de: {
      Mathe: "математика", mathe: "математика", berichten: "рассказывать", Erfahrung: "опыт", Zeitzone: "часовой пояс", Wohnungsnot: "нехватка жилья", montags: "по понедельникам", dienstags: "по вторникам", mittwochs: "по средам", donnerstags: "по четвергам", freitags: "по пятницам", samstags: "по субботам", sonntags: "по воскресеньям", Geldautomat: "банкомат", Weihnachtsmarkt: "рождественская ярмарка", Wohnort: "место жительства", Kondition: "выносливость", Dom: "собор", Einbahnstraße: "улица с односторонним движением", Wunschliste: "список желаний", Mietspiegel: "таблица арендных цен",
      ausfallen: "отменяться", großziehen: "растить", Touristenfalle: "ловушка для туристов", Passkontrolle: "паспортный контроль", Jackentasche: "карман куртки", Hauptsaison: "высокий сезон", Nebensaison: "низкий сезон", Telefonnummer: "номер телефона", Handynummer: "номер телефона", Rezeption: "ресепшен", Parken: "парковка", parken: "парковаться", einholen: "запрашивать",
      haben: "иметь", sein: "быть", werden: "становиться", machen: "делать", gehen: "идти", kommen: "приходить", fahren: "ехать", sehen: "видеть", heißen: "называться",
      brauchen: "нуждаться", finden: "находить", nehmen: "брать", lernen: "учить", wohnen: "жить", arbeiten: "работать", spielen: "играть", kaufen: "покупать", essen: "есть", trinken: "пить",
      gut: { A: "хороший", D: "хорошо" }, person: { N: "человек" }, wagen: { N: "машина" }, umzugswagen: { N: "фургон" }, wichteln: { N: "обмен подарками" }, hochfahren: "загружаться", einspringen: "заменять", unauffällig: { A: "нормальный" }, verwitwet: { A: "овдовевший" }, hell: { D: "светло" }, dunkel: { D: "темно" }, schlecht: { A: "плохой", D: "плохо" }, schön: { A: "красивый", D: "красиво" }, gern: { D: "охотно" }, lieber: { D: "лучше" }, morgen: { D: "завтра", N: "утро" },
      heute: "сегодня", gestern: "вчера", jetzt: "сейчас", hier: "здесь", dort: "там", da: { D: "там" }, dann: "потом", schon: "уже", noch: "ещё", auch: "тоже", nur: "только", sehr: "очень",
      immer: "всегда", oft: "часто", nie: "никогда", manchmal: "иногда", wieder: "снова", zusammen: "вместе", bald: "скоро", leider: "к сожалению", vielleicht: "может быть", bitte: "пожалуйста",
      ja: "да", nein: "нет", also: "итак", denn: { D: "" }, mal: { D: "" }, doch: { D: "же" }, eigentlich: "вообще-то", wirklich: "действительно", ganz: { D: "совсем", A: "весь" },
      viel: { D: "много", A: "много" }, mehr: { D: "больше" }, wenig: { D: "мало" }, zu: { D: "слишком" }, so: { D: "так" }, wie: { D: "как" }, wo: "где", wann: "когда", warum: "почему",
      woher: "откуда", wohin: "куда", wieso: "почему", weshalb: "почему", welcher: "какой", gerade: { D: "как раз" }, endlich: "наконец", zuerst: "сначала", danach: "после этого",
      früh: { D: "рано", A: "ранний" }, spät: { D: "поздно", A: "поздний" }, lange: "долго", schnell: { D: "быстро", A: "быстрый" }, langsam: { D: "медленно", A: "медленный" },
      Haus: "дом", Hause: "дом", Mann: "мужчина", Frau: "женщина", Kind: "ребёнок", Leute: "люди", Uhr: "час", Jahr: "год", Tag: "день", Woche: "неделя", Monat: "месяц", Zeit: "время",
      Arbeit: "работа", Wochenende: "выходные", Termin: "встреча", Geld: "деньги", Essen: "еда", Spaß: "удовольствие", Zug: "поезд", Platz: "место", Stunde: "час", Minute: "минута",
      anrufen: "звонить", aufstehen: "вставать", einkaufen: "покупать", mitkommen: "пойти вместе", ankommen: "прибывать", abholen: "забирать", aufräumen: "убирать",
      gefallen: "нравиться", schmecken: "нравиться", gehören: "принадлежать", helfen: "помогать", danken: "благодарить", antworten: "отвечать", glauben: "верить", fragen: "спрашивать",
      warten: "ждать", denken: "думать", wissen: "знать", kennen: "знать", sagen: "говорить", sprechen: "говорить", erzählen: "рассказывать", zeigen: "показывать", geben: "давать",
      bringen: "приносить", tragen: "носить", legen: "класть", stellen: "ставить", setzen: "сажать", liegen: "лежать", stehen: "стоять", sitzen: "сидеть", bleiben: "оставаться",
      besuchen: "навещать", treffen: "встречать", suchen: "искать", bezahlen: "платить", zahlen: "платить", kosten: "стоить", schlafen: "спать", laufen: "бегать", reisen: "путешествовать",
      fliegen: "летать", schwimmen: "плавать", tanzen: "танцевать", singen: "петь", lesen: "читать", schreiben: "писать", hören: "слушать", kochen: "готовить", backen: "печь", putzen: "убирать",
      waschen: "мыть", öffnen: "открывать", schließen: "закрывать", beginnen: "начинаться", anfangen: "начинать", aufhören: "прекращать", enden: "заканчиваться", dauern: "длиться",
      verstehen: "понимать", vergessen: "забывать", erinnern: "напоминать", bestellen: "заказывать", buchen: "бронировать", mieten: "снимать", ziehen: "тянуть", umziehen: "переезжать",
      studieren: "учиться", unterrichten: "преподавать", feiern: "праздновать", einladen: "приглашать", freuen: "радоваться", fühlen: "чувствовать", leben: "жить", lieben: "любить", mögen: "любить",
      möchten: "хотеть", wollen: "хотеть", können: "мочь", müssen: "должен", dürfen: "мочь", sollen: "должен", tun: "делать", lassen: "оставлять", stimmen: "быть верным", passen: "подходить",
      funktionieren: "работать", klappen: "получаться", regnen: "идти дождю", schneien: "идти снегу", zeichnen: "рисовать", malen: "рисовать", fernsehen: "смотреть телевизор",
      ausgehen: "выходить", aussehen: "выглядеть", benutzen: "пользоваться", brauchen_: "", empfehlen: "советовать", entscheiden: "решать", erklären: "объяснять", gewinnen: "выигрывать",
      holen: "приносить", kennenlernen: "знакомиться", mitbringen: "приносить", mitnehmen: "брать с собой", parken: "парковаться", probieren: "пробовать", rauchen: "курить",
      sammeln: "собирать", schicken: "отправлять", schenken: "дарить", steigen: "подниматься", einsteigen: "садиться", aussteigen: "выходить", umsteigen: "пересаживаться", üben: "упражняться",
      vorbereiten: "готовить", wandern: "ходить в походы", wechseln: "менять", wiederholen: "повторять", ziehen_: "",
      "E-Mail": "письмо", einmal: "один раз", allein: { D: "сам", A: "один" }, aufpassen: "внимательно слушать", okay: { D: "нормально", A: "нормальный" }, ok: { D: "нормально" },
      "Stand-by": "режим ожидания", online: "онлайн", Handy: "телефон", Deutsch: "немецкий", Englisch: "английский", Russisch: "русский", Ukrainisch: "украинский", Französisch: "французский",
      Spanisch: "испанский", Italienisch: "итальянский", Arabisch: "арабский", Türkisch: "турецкий", Polnisch: "польский", später: { D: "позже" }, regnen_: "", aber: { D: "но" },
      treffen: "встречать", kennen: "знать", Aufgabe: "задание", Text: "текст", Kurs: "курс", Termin: "встреча", Platz: "место", Hilfe: "помощь", Ordnung: "порядок",
      fertig: { A: "готовый", D: "готово" }, klar: { D: "ясно", A: "ясный" }, genau: { D: "точно" }, natürlich: { D: "конечно" }, sicher: { D: "конечно", A: "уверенный" }, normalerweise: "обычно",
      meistens: "чаще всего", trotzdem: "всё равно", deshalb: "поэтому", deswegen: "поэтому", darum: "поэтому", dann: "потом", jetzt: "сейчас", heute: "сегодня", gleich: { D: "сейчас" }, sofort: "сразу",
      irgendwann: "когда-нибудь", überall: "везде", nirgends: "нигде", draußen: "на улице", drinnen: "внутри", oben: "наверху", unten: "внизу", links: "слева", rechts: "справа", geradeaus: "прямо",
      vorne: "впереди", hinten: "сзади", weit: { D: "далеко", A: "далёкий" }, nah: { D: "близко" }, dort: "там", hier: "здесь",
      Montag: "понедельник", Dienstag: "вторник", Mittwoch: "среда", Donnerstag: "четверг", Freitag: "пятница", Samstag: "суббота", Sonnabend: "суббота", Sonntag: "воскресенье",
      Oma: "бабушка", Opa: "дедушка", Mama: "мама", Papa: "папа", Quark: "творог", Band: { N: "группа" }, Zugabe: "бис", Empfang: "связь", PC: "компьютер", Silvester: "Новый год",
      Raclette: "раклет", ankreuzen: "отмечать", einloggen: "входить", ausloggen: "выходить", benötigen: "нуждаться", geschieden: { A: "разведённый" }, weg: { D: "" }, führen: "вести",
      klingeln: "звонить", danke: "спасибо", erst: { D: "сначала" }, Cousine: "двоюродная сестра", Cousin: "двоюродный брат", müde: { A: "усталый" }, gelten: "действовать", Nachmittag: "день", Vormittag: "утро", Abkürzung: "короткий путь", Flugmodus: "режим полёта", WLAN: "вай-фай", Ehemann: "муж", Ehefrau: "жена", zugreifen: "угощаться", Kopfhörer: "наушники", getrennt: { D: "раздельно", A: "раздельный" }, Wohngegend: "район", Notfallkontakt: "экстренный контакт", Serienmarathon: "марафон сериалов", Matte: "коврик", Yogamatte: "коврик для йоги", zusammenrollen: "сворачивать", neustarten: "перезагружать", Zeugnis: "аттестат", Verspätung: "опоздание", Mutter: "мама", Vater: "папа", zusammenleben: "жить вместе", zusammenarbeiten: "работать вместе", zurückkommen: "возвращаться", mitkommen: "пойти вместе" },
    en: {
      grandma: "бабушка", granny: "бабушка", gran: "бабушка", nana: "бабушка", grandmother: "бабушка", grandfather: "дедушка", grandad: "дедушка", granddad: "дедушка", aunt: "тётя", auntie: "тётя", uncle: "дядя", mom: "мама", mum: "мама", mommy: "мама", dad: "папа", daddy: "папа",
      counter: "стойка", worker: "работник", workers: "работник", cinema: "кинотеатр", "hang out": "отдыхать", "rush hour": "час пик", "count in": "рассчитывать", stiff: { A: "затёкший" },
      "get along": "ладить", wifi: "Wi-Fi", refill: "добавка", tonight: { D: "сегодня вечером", N: "сегодняшний вечер" }, tap: "нажимать", receipt: "чек", "come from": "быть родом из",
      be: "быть", have: "иметь", do: "делать", go: "идти", get: "получать", take: "брать", make: "делать", come: "приходить", see: "видеть", know: "знать", think: "думать", want: "хотеть",
      like: "любить", love: "любить", need: "нуждаться", say: "говорить", tell: "говорить", speak: "говорить", talk: "разговаривать", work: { V: "работать", N: "работа" },
      look: "смотреть", watch: "смотреть", play: "играть", live: "жить", give: "давать", find: "находить", buy: "покупать", eat: "есть", drink: "пить", read: "читать", write: "писать",
      call: "звонить", leave: "уходить", start: "начинать", begin: "начинать", stay: "оставаться", wait: "ждать", help: "помогать", ask: "спрашивать", answer: "отвечать", meet: "встречать",
      visit: "навещать", travel: "путешествовать", cook: "готовить", clean: "убирать", wash: "мыть", open: "открывать", close: "закрывать", sleep: "спать", run: "бегать", walk: "гулять",
      sit: "сидеть", stand: "стоять", bring: "приносить", put: "класть", use: "использовать", try: "пробовать", feel: "чувствовать", hear: "слышать", listen: "слушать", learn: "учить",
      study: "учиться", teach: "преподавать", pay: "платить", cost: "стоить", spend: "тратить", send: "отправлять", show: "показывать", understand: "понимать", forget: "забывать",
      remember: "помнить", book: { V: "бронировать", N: "книга" }, order: { V: "заказывать", N: "заказ" }, rent: "снимать", move: "переезжать", wear: "носить", carry: "нести", lose: "терять",
      win: "выигрывать", finish: "заканчивать", stop: "останавливаться", happen: "происходить", become: "становиться", seem: "казаться", keep: "держать", let: "позволять", turn: "поворачивать",
      home: { N: "дом", D: "домой" }, here: "здесь", there: "там", now: "сейчас", today: "сегодня", tomorrow: "завтра", yesterday: "вчера", always: "всегда", often: "часто", usually: "обычно",
      sometimes: "иногда", never: "никогда", already: "уже", still: "всё ещё", also: "тоже", too: { D: "тоже" }, very: "очень", really: "действительно", only: "только", just: { D: "просто" },
      again: "снова", together: "вместе", soon: "скоро", then: "потом", maybe: "может быть", please: "пожалуйста", yes: "да", no: "нет", well: { D: "хорошо" }, good: { A: "хороший", D: "хорошо" },
      bad: { A: "плохой", D: "плохо" }, nice: { A: "приятный", D: "приятно" }, fast: { A: "быстрый", D: "быстро" }, late: { A: "поздний", D: "поздно" }, early: { A: "ранний", D: "рано" },
      where: "где", when: "когда", why: "почему", how: "как", which: "какой", much: { D: "много" }, many: "много", more: "больше", time: "время", people: "люди", man: "мужчина",
      woman: "женщина", child: "ребёнок", day: "день", week: "неделя", year: "год", month: "месяц", hour: "час", minute: "минута", morning: "утро", evening: "вечер", night: "ночь",
      weekend: "выходные", money: "деньги", job: "работа", friend: "друг", room: "комната", house: "дом", car: "машина", train: "поезд", bus: "автобус", food: "еда", water: "вода",
      ticket: "билет", party: "вечеринка", trip: "поездка", lot: { N: "много" },
      motherinlaw: "свекровь", fatherinlaw: "свёкор", sisterinlaw: "невестка", brotherinlaw: "зять", soninlaw: "зять", daughterinlaw: "невестка", grandad: "дедушка", granddad: "дедушка",
      grandpa: "дедушка", father: "отец", mother: "мама", English: "английский", German: "немецкий", Russian: "русский", Ukrainian: "украинский", French: "французский", Spanish: "испанский", Monday: "понедельник", Tuesday: "вторник", Wednesday: "среда", Thursday: "четверг", Friday: "пятница", Saturday: "суббота", Sunday: "воскресенье", grandma: "бабушка", granny: "бабушка", mum: "мама", mom: "мама", dad: "папа", favorite: { A: "любимый" }, favourite: { A: "любимый" }, cook: { V: "готовить", N: "повар" } } };

  // ================= разбор → русский =================
  const kids = (W, i) => W.filter(x => x.h === i);
  const isFin = (w, tl) => tl === "de" ? /FIN$/.test(w.xp) : /^(VBZ|VBP|VBD|MD)$/.test(w.xp);
  const cap1 = s => s ? s[0].toUpperCase() + s.slice(1) : s;
  const span = (W, i) => { const out = [i]; for (const k of kids(W, i)) out.push(...span(W, k.i)); return out.sort((a, b) => a - b) };

  /* лемма исходного языка и русское слово для узла */
  async function srcLex(env, C, w) {
    if (w._lex !== undefined) return w._lex;
    const tl = C.tl; let e = await trForm(env, tl, w.f, w.up);
    if (tl === "de" && w.i === C.first && /^[A-ZÄÖÜ]/.test(w.f) && /^(ADJ|ADV|VERB|AUX|DET|PRON)$/.test(w.up)) { const e2 = await trForm(env, tl, lo(w.f), w.up); if (e2) e = e2 }
    if (!e && (w.up === "VERB" || w.up === "AUX" || w.up === "ADJ" || w.up === "NOUN")) { try { const R = await env.M.analyze(tl, w.f, env.load); const r = R.find(x => x.cells.length && (w.up === "NOUN" ? x.pos === "N" : w.up === "ADJ" ? x.pos === "A" : x.pos === "V")) || R.find(x => x.cells.length);
        if (r) e = await trForm(env, tl, r.l, w.up) } catch (er) { } }
    if ((!e || !e[1] && /^[A-ZÄÖÜ]/.test(e[0]) || /^lieblings/i.test(w.f)) && tl === "de" && (w.up === "NOUN" || w.up === "PROPN" && w.i !== C.first)) { const c = await compound(env, w.f); if (c) e = e ? Object.assign(c, { id: e.id }) : c }
    w._lex = e ? { lem: e[0], gl: e[1] || "", glu: e[2] || "", id: e.id } : null; return w._lex;
  }
  const PAVM = { damit: "с этим", dabei: "при этом", darüber: "об этом", davon: "об этом", daran: "об этом", darauf: "на это", dafür: "для этого", dazu: "к этому", dagegen: "против этого", darin: "в этом", daraus: "из этого", dadurch: "благодаря этому", danach: "после этого", davor: "перед этим", darum: "поэтому", deswegen: "поэтому", deshalb: "поэтому", trotzdem: "всё равно" };
  const KINT = { tante: "тётя", onkel: "дядя", oma: "бабушка", opa: "дедушка", aunt: "тётя", auntie: "тётя", uncle: "дядя", grandma: "бабушка", granny: "бабушка", grandpa: "дедушка", grandad: "дедушка" };
  const LANGG = { deutsch: "немецкого", englisch: "английского", sprach: "", französisch: "французского", spanisch: "испанского", italienisch: "итальянского", russisch: "русского", ukrainisch: "украинского" };
  // сложное слово: первая часть → прилагательное (Sanitärbereich → санитарная зона), последняя часть, где первое значение tr2 не годится (Speicherplatz → место)
  const CPRE = { sanitär: "санитарный", wohn: "жилой", notfall: "экстренный", not: "экстренный", text: "текстовый", sprach: "голосовой", falsch: "неправильный", end: "финальный", haupt: "главный",
    kinder: "детский", schul: "школьный", stadt: "городской", winter: "зимний", sommer: "летний", abend: "вечерний", morgen: "утренний", wochen: "недельный", monats: "месячный", jahres: "годовой",
    sport: "спортивный", musik: "музыкальный", familien: "семейный", fami: "семейный", geburtstags: "праздничный", hoch: "высокий", klein: "маленький", groß: "большой", privat: "частный", eltern: "родительский" };
  const CLAST = { platz: "место", plätze: "место", bereich: "зона", parken: "парковка", spurt: "рывок", nachricht: "сообщение", nachrichten: "сообщение", kontakt: "контакт", gegend: "район" };
  async function compound(env, f) {
    if (/(straße|strasse|gasse|allee)$/i.test(f) && !/^(einbahn|haupt|neben|land|bundes|seiten|dorf|stadt|wohn)/i.test(f)) return null;         // сложное слово: последняя знакомая часть (Bonusheft → тетрадь); Deutschkurs → курс немецкого; Lieblingscafé → любимое кафе
    { const m = lo(f).match(/^lieblings(.{3,})$/); if (m) { const e = await trForm(env, "de", m[1], "NOUN"); if (e && e[1]) { const g = gloss(e[1])[0] || e[1]; return [f, "любимый " + g, e[2], 0] } } }
    { const m = lo(f).match(/^(deutsch|englisch|französisch|spanisch|italienisch|russisch|ukrainisch)(.{3,})$/); if (m) { const e = await trForm(env, "de", m[2], "NOUN"); if (e && e[1]) { const g = gloss(e[1])[0] || e[1]; return [f, g + " " + LANGG[m[1]], e[2], 0] } } }
    { const k = lo(f); for (let i = k.length - 3; i >= 3; i--) { const a = k.slice(0, i).replace(/s$/, ""), b = k.slice(i); if (!own(CPRE, a) && !own(CPRE, k.slice(0, i))) continue; const ad = CPRE[a] || CPRE[k.slice(0, i)];
        let g = own(CLAST, b) ? CLAST[b] : null; if (!g) { const e = await trForm(env, "de", b, "NOUN"); if (e && e[1] && /^[A-ZÄÖÜ]/.test(e[0])) g = gloss(e[1])[0] } if (g) return [f, ad + " " + g, "", 0] } }
    { const k = lo(f); for (let i = 3; i <= k.length - 4; i++) if (own(CLAST, k.slice(i))) return [f, CLAST[k.slice(i)], "", 0] }
    if (/-/.test(f)) { const t = f.split("-").pop(); const e = await trForm(env, "de", t, "NOUN"); if (e && e[1]) return [f, e[1], e[2], 0] }
    const k = lo(f); for (let i = 3; i <= k.length - 3; i++) { const e = await trForm(env, "de", k.slice(i), "NOUN"); if (e && e[1] && /^[A-ZÄÖÜ]/.test(e[0])) return [f, e[1], e[2], 0] } return null }
  /* выбор русского слова нужной части речи: таблица LEX → первое подходящее значение tr2 */
  async function ruWord(env, C, w, want, lemOver, srcLem) {
    let L = null; const tl = C.tl;
    if (srcLem) { const e = await trForm(env, tl, srcLem, want === "A" ? "ADJ" : want === "V" ? "VERB" : "NOUN"); if (e) L = { lem: e[0], gl: e[1] || "", id: e.id } }
    if (lemOver) { const e = await trForm(env, tl, lemOver, "VERB"); L = e ? { lem: e[0], gl: e[1] || "", id: e.id } : null; if (!L || !LEX[tl][lemOver] && !gloss(L.gl).length) { if (LEX[tl][lemOver]) L = { lem: lemOver, gl: "" }; else L = null } }
    if (!L) L = await srcLex(env, C, w);
    if (srcLem && L) { for (const k of [L.lem, lo(L.lem)]) { const x = LEX[tl][k]; if (x === undefined || x === "") continue; const v = typeof x === "string" ? x : x[want]; if (v) return Object.assign({}, await ruInfo(env, v, want), { src: L.lem }) } }
    { const sn0 = L && SENSE[tl][L.lem]; for (const sn of sn0 ? (Array.isArray(sn0[0]) ? sn0 : [sn0]) : []) if (want === sn[2] && C.W.some(x => x !== w && sn[0].test(x.f))) { const I = await ruInfo(env, sn[1], want); if (I && !I.unk) return Object.assign({}, I, { src: L.lem }) } }
    let cxI = null; if (L && !lemOver) { const cx = await ctxPick(env, C, w, L); if (cx) { const I = await ruInfo(env, cx, want); if (I && !I.unk && (I.pos === want || want === "D" && I.pos === "S")) cxI = I } }
    const keys = []; if (cxI) keys.length = 0; else if (L) keys.push(L.lem, lo(L.lem)); keys.push(w.f, lo(w.f));
    for (const k of cxI ? [] : keys) { const x = LEX[tl][k]; if (x === undefined || x === "") continue; const v = typeof x === "string" ? x : x[want]; if (v === undefined) continue; if (v === "") return { l: "", pos: "X", empty: 1 };
      const I = await ruInfo(env, v, want); return Object.assign({}, I, { src: L && L.lem }) }
    if (!L) return null;
    let G = gloss(L.gl); if (!G.length && L.gl) G = [L.gl.replace(/\([^)]*\)/g, "").trim()];
    const okPos = I => I && !I.unk && (I.pos === want || want === "D" && I.pos === "S" || want === "N" && I.adjN);
    // кандидаты: корпус (Dice, ×2 — если есть в толковании) + толкование tr2
    const cand = [], X = await corp(env, tl, L.id);
    if (X) for (const [r, d, g, c] of X) { if (!g && (c < 10 || d < 40)) continue; const I = await ruInfo(env, r, want); if (!okPos(I)) continue; cand.push({ I, sc: d * (g ? 2 : 1), d }) }
    for (let j = 0; j < Math.min(5, G.length); j++) { const I = await ruInfo(env, G[j], want); if (!okPos(I)) continue;
      // корпус лемматизирован pymorphy: «математика» → «математик»; значение из толкования — настоящая лемма
      if (want === "N" && !G[j].includes(" ") && N(I.l) === N(G[j])) { const al = (await ana(env, G[j])).map(a => N(a.l)); const x = cand.find(x => N(x.I.l) !== N(I.l) && al.includes(N(x.I.l)) && x.I.anim !== I.anim); if (x) { x.I = I; continue } }
      if (cand.some(x => N(x.I.l) === N(I.l))) { const x = cand.find(x => N(x.I.l) === N(I.l)); if (G[j].split(" ").length > 1) x.I = I; continue } cand.push({ I, sc: j === 0 && !cand.length ? 15 : 5 - j, d: 0 }) }
    if (want === "V" && C.reflW === w) for (const x of cand) if (/(ся|сь)$/.test(x.I.l)) x.sc *= 3; else x.sc *= .5;
    if (want === "N" && w.ft && w.ft.Gender && tl === "de") for (const x of cand) if (x.I.anim && x.I.g !== "neut" && (w.ft.Gender === "Masc" && x.I.g === "femn" || w.ft.Gender === "Fem" && x.I.g === "masc" && /(in|innen)$/.test(lo(w.f)))) x.sc *= .3;
    { const I = cxI; if (I && okPos(I)) { const c0 = cand.find(x => N(x.I.l) === N(I.l)); if (c0) c0.sc += 1e6; else cand.push({ I, sc: 1e6, d: 0 }) } }
    cand.sort((a, b) => b.sc - a.sc);
    let best = cand.length ? cand[0].I : null;
    if (best && best.pos === "V" && best.asp === "perf") { const rel = x => x.I.l.slice(0, 4) === best.l.slice(0, 4) || PERF[x.I.l] === best.l;
      let im = cand.find(x => x.I.asp === "impf" && x.sc >= cand[0].sc * .2 && x.I.l !== best.l && rel(x));
      if (!im) for (const t of [best.l.replace(/ить(ся)?$/, "ать$1"), best.l.replace(/ить(ся)?$/, "ять$1"), best.l.replace(/ать(ся)?$/, "ывать$1"), best.l.replace(/ить(ся)?$/, "ивать$1"), ...ALT.map(([a, b]) => best.l.replace(new RegExp(a + "ить(ся)?$"), b + "$1")), ...cand.filter(x => x.I.asp === "impf").map(x => x.I.l).filter(x => best.l.endsWith(x) && best.l.length - x.length <= 3)]) { if (t === best.l) continue; const I = await ruInfo(env, t, "V"); if (I.pos === "V" && I.asp === "impf" && !I.unk && !I.guess && N(I.l) === N(t)) { im = { I }; break } }
      if (im) best = Object.assign({}, im.I, { perf: best.l }) }
    if (!best) for (const g of G.slice(0, 5)) { const I = await ruInfo(env, g, want); if (!I || I.unk) continue; best = I; break }
    // Lehrerin, Rentnerin → учительница, пенсионерка: женский род от мужского
    if (best && want === "N" && tl === "de" && best.pos === "N" && best.anim && best.g === "masc" && /(in|innen)$/.test(lo(w.f)) && (w.ft.Gender === "Fem" || /innen$/.test(lo(w.f)) || await (async () => { try { return (await env.M.analyze("de", w.f, env.load)).some(r => r.pos === "N" && r.g === "f") } catch (e) { return false } })())) {
      const b = best.l; for (const t of [b + "ка", b + "ница", b.replace(/ец$/, "ица"), b.replace(/ь$/, "ница"), b.replace(/ик$/, "ица"), b.replace(/ник$/, "ница"), b.replace(/ер$/, "ерша")]) { if (t === b) continue;
        const I = await ruInfo(env, t, "N"); if (I.pos === "N" && !I.guess && I.g === "femn" && I.anim && N(I.l) === N(t)) { best = I; break } } }
    return best ? Object.assign({}, best, { src: L.lem }) : null;
  }

  /* ---------- именная группа ---------- */
  async function np(env, C, n, cas, ctx) {
    ctx = ctx || {}; const tl = C.tl, W = C.W, ks = kids(W, n.i), f = lo(n.f);
    // местоимения
    if (tl === "de" && /^(PDS)$/.test(n.xp) && /^(der|die|den|dem|denen)$/.test(f)) { const p = n.ft.Number === "Plur" || f === "denen" ? "они" : f === "die" ? "она" : "он"; return pronForm(p, cas, ctx.prep) }
    if (tl === "de" && n.up === "NOUN" && /es$/.test(n.f) && ks.some(k => /^(etwas|nichts|viel|wenig)$/i.test(k.f))) { const q = ks.find(k => /^(etwas|nichts|viel|wenig)$/i.test(k.f)); const A = await ruWord(env, C, Object.assign({}, n, { f: lo(n.f).replace(/es$/, ""), up: "ADJ", _lex: undefined }), "A");
      if (A && A.pos === "A") { const qq = lo(q.f); if (qq === "etwas") return (C.q ? "что-нибудь " : "что-то ") + await adjForm(env, A.l, { cas: cas === "acc" ? "nom" : cas, g: "neut", num: "sing" }); if (qq === "nichts") { C.negNP = true; return "ничего " + await adjForm(env, A.l, { cas: "gen", g: "neut", num: "sing" }) } return (qq === "viel" ? "много " : "мало ") + await adjForm(env, A.l, { cas: "gen", g: "neut", num: "sing" }) } }
    if (tl === "de" && /^(welche|welches)$/.test(f) && n.xp === "PIS" && !ks.length && n.i !== C.first) return /^(nom|acc)$/.test(cas) ? "несколько" : "нескольких";
    if (n.up === "PRON" || (n.up === "DET" && !ks.some(k => k.up === "NOUN") && (tl === "de" ? own(DE.pron, f) : EN.pron[f]))) {
      if (tl === "de" && /^PREL/.test(n.xp)) return relWord(env, C, n, cas);
      if (tl === "de" && /^(PRF)$/.test(n.xp)) return pronForm("себя", cas, ctx.prep);
      let p = (tl === "de" ? DE.pron : EN.pron)[f];
      if (tl === "de" && f === "sie" && n.f === "Sie" && (n.i !== C.first || (n.ft.Person === "2"))) p = "Вы";
      if (tl === "de" && /^(sie)$/.test(f) && n.ft.Number === "Plur") p = n.f === "Sie" && (C.polite || n.i === C.first && !C.they) ? "Вы" : "они";
      if (tl === "de" && f === "ihr" && n.ft.Case === "Dat") p = "она";
      if (tl === "de" && f === "ihnen") p = n.f === "Ihnen" ? "Вы" : "они";
      if (tl === "de" && f === "es") p = ctx.subj ? "это" : "это";
      if (ctx.subj && C.cl && C.cl.anaphP && /^(er|sie|es|it)$/.test(f)) p = C.cl.anaphP;
      else if (ctx.subj && C.cl && tl === "de" && f === "sie" && /^(она|они|Вы)$/.test(C.cl.subjP || "")) p = C.cl.subjP;
      else if (!ctx.subj && /^(ihn|ihm|es|it)$/.test(f) && !ctx.prep) { const a = await anaph(env, C, n); if (a) p = a }
      if (tl === "en" && f === "it") p = "это";
      if (ctx.subj && /^(es|it)$/.test(f) && p === "это") { const hd = C.W.find(x => x.i === n.h); if (hd && (hd.up === "ADJ" || hd.up === "VERB" && /^(VVPP|VBN)$/.test(hd.xp)) && C.W.some(x => x.h === hd.i && x.rel === "cop")) p = "оно" }
      if (tl === "en" && f === "you") p = C.youPl ? "вы" : "ты";
      if (tl === "en" && f === "that" && ctx.rel) return relWord(env, C, n, cas);
      if (tl === "en" && /^(who|whom|which)$/.test(f) && (ctx.rel || (C.W.find(x => x.i === n.h) || {}).rel === "acl:relcl")) return relWord(env, C, n, cas);
      if (p === "man") return "";
      if (p === "один") return adjForm(env, "один", { cas, g: "masc", num: "sing" });
      if (p === "оба") return "оба";
      let pm = ""; if (p && !ctx.noNmod && /^(wer|who|jemand|niemand|anyone|someone|somebody|anybody|nobody|everyone|everybody|alle|keiner|einer|jeder|viele|einige|none|all|many|some|each|one|was|what|nichts|nothing|etwas|something)$/i.test(n.f)) for (const k of ks.filter(k => /^(nmod|obl)/.test(k.rel) && k.rel !== "nmod:poss" && k.i > n.i && kids(W, k.i).some(x => x.rel === "case"))) { pm += " " + await pp(env, C, k); C.done.add(k.i) }
      if (p && C.q && /^(что-то|кто-то)$/.test(p)) return pronForm(p, cas, ctx.prep).replace(/-то$/, "-нибудь") + pm;
      if (p) return pronForm(p, cas, ctx.prep) + pm;
    }
    if (tl === "en" && /^(little|lot|bit)$/.test(f) && ks.some(x => /^a$/i.test(x.f))) return f === "lot" ? "много" : "немного";
    if (tl === "en" && f === "other" && ks.some(x => /^each$/i.test(x.f)) && !ks.some(x => x.rel === "case")) return "друг " + ({ dat: "другу", ins: "другом", loc: "друге" }[cas] || "друга");
    if (tl === "de" && /^(halb)$/i.test(n.f) && ks.some(k => numWord(k, tl) != null) || tl === "de" && numWord(n, tl) != null && ks.some(k => /^halb$/i.test(k.f))) { const k = numWord(n, tl) != null ? n : ks.find(k => numWord(k, tl) != null); const v = numWord(k, tl); if (ORDG[v]) { C.halb = 1; return (ks.some(x => x.rel === "case") || ctx.prep ? "" : "в ") + "половине " + ORDG[v] } }
    if (/^([A-ZÄÖÜ]|[A-Z]\d+|\d+[a-z]?)$/.test(n.f) && !ks.length) return n.f;
    if (n.up === "NUM" && !ks.some(k => k.up === "NOUN")) return numWord(n, tl) != null ? String(numWord(n, tl) === +n.f ? n.f : RUNUM[numWord(n, tl)] || n.f) : n.f;
    // существительное (или прилагательное в роли существительного)
    let I;
    if (tl === "de" && /^(Frau|Herr|Herrn)$/.test(n.f) && ks.some(k => k.up === "PROPN" && (/^(flat|appos|nmod|compound)/.test(k.rel)))) { const k = ks.find(k => k.up === "PROPN"); const J = await nameInfo(env, C, k); return (await nounForm(env, await ruInfo(env, n.f === "Frau" ? "госпожа" : "господин", "N"), cas, "sing")) + " " + (J.translit ? (n.f === "Frau" ? J.form : nameDecl(J.form, "masc", cas)) : J.pos === "N" ? cap1(n.f === "Frau" ? J.l : await nounForm(env, J, cas, "sing")) : J.form || k.f) }
    if (tl === "de" && n.up === "PROPN" && ks.some(k => /^(Frau|Herr|Herrn)$/.test(k.f))) { const k = ks.find(k => /^(Frau|Herr|Herrn)$/.test(k.f)); const J = await nameInfo(env, C, n); return (await nounForm(env, await ruInfo(env, k.f === "Frau" ? "госпожа" : "господин", "N"), cas, "sing")) + " " + (J.translit ? (k.f === "Frau" ? J.form : nameDecl(J.form, "masc", cas)) : J.pos === "N" ? cap1(k.f === "Frau" ? J.l : await nounForm(env, J, cas, "sing")) : J.form || n.f) }
    { const tk = ks.find(k => k.rel === "flat:title"); if (tk && /^(PROPN|NOUN)$/.test(n.up)) { const TI = await ruInfo(env, KINT[lo(tk.f)], "N"); const J = await nameInfo(env, C, n); const g = TI.g || "femn";
        const nm = J.translit ? nameDecl(J.form, g, cas) : J.pos === "N" ? cap1(await nounForm(env, J, cas, "sing")) : J.form || n.f; let o = (await nounForm(env, TI, cas, "sing")) + " " + nm; n._cjDone = 1;
        for (const k of ks.filter(k => k.rel === "conj" && k.up !== "VERB")) { const cc = kids(W, k.i).find(x => x.rel === "cc"); const cw = cc ? ccWord(cc, tl) : ","; o += (cw === "," ? ", " : " " + cw + " ") + await np(env, C, k, cas, ctx) } return o } }
    if (n.up === "PROPN" && KINT[lo(n.f)] && !ks.some(k => /^(flat|compound)/.test(k.rel))) { n.up = "NOUN"; n._kin = 1 }
    const L0 = await srcLex(env, C, n);
    let common = n.up === "PROPN" && L0 && /^[A-ZÄÖÜ]/.test(L0.lem) && /^[а-яё]/.test(gloss(L0.gl)[0] || "") && ks.some(k => k.rel === "det" && /^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|the|a|an)$/i.test(k.f));
    // «Kleid, Rock, Anzug» (разбор: имя) — нарицательное, если в словаре оно нарицательное и это не известное имя
    if (!common && tl === "de" && n.up === "PROPN" && L0 && L0.lem === n.f && !ks.some(k => k.rel === "case") && /^[а-яё]/.test(gloss(L0.gl)[0] || "") && !ks.some(k => /^(flat|compound)/.test(k.rel)) && !/^(flat|compound)/.test(n.rel) && !(n.h && /^(Frau|Herr|Herrn)$/.test((W.find(x => x.i === n.h) || {}).f || "")) && n.i !== C.first) {
      const r = env.name ? await env.name(tl, n.f).catch(() => null) : null; if (!r) common = true }
    if (tl === "en" && n.up === "NOUN" && /^[A-Z]/.test(n.f) && n.i !== C.first && env.name && await env.name("en", n.f).catch(() => null)) n.up = "PROPN";
    if ((n.up === "PROPN" && !common) || tl === "de" && n.up === "NOUN" && !L0 || tl === "de" && n.up === "NOUN" && L0 && /^[А-ЯЁ]/.test(gloss(L0.gl)[0] || "") && !ks.some(k => k.rel === "det")) I = await nameInfo(env, C, n);
    else I = await ruWord(env, C, n, n.up === "ADJ" ? "A" : "N");
    if (!I) { C.unk.push(n.f); I = { l: n.f, pos: "X", form: n.f } }
    if (tl === "de" && /^(Silvester)$/.test(n.f)) return { nom: "Новый год", acc: "Новый год", gen: "Нового года", dat: "Новому году", ins: "Новым годом", loc: "Новом году", loc2: "Новом году" }[cas] || "Новый год";
    if (tl === "de" && /^(Rutsch)$/.test(n.f)) return cas === "gen" ? "счастливого Нового года" : "счастливый Новый год";
    if (tl === "de" && /^(Mann|Frau|Männer|Frauen)$/.test(n.f) && ks.some(k => k.xp === "PPOSAT")) I = await ruInfo(env, /^M/.test(n.f) ? "муж" : "жена", "N");
    if (tl === "en" && /^(husband|wife)$/.test(f)) I = await ruInfo(env, f === "husband" ? "муж" : "жена", "N");
    let num = await nNum(env, C, n);
    if (I.pl) num = "plur";
    let neg = false, pre = [], post = [], qty = null, ofCase = null;
    // зависимые
    for (const k of ks) {
      const kf = lo(k.f), rel = k.rel.split(":")[0];
      if (rel === "case" || rel === "punct" || rel === "cc" || rel === "mark") continue;
      if (k._gen && k.i === n.i + 1) { post.push(await np(env, C, k, "gen")); continue }
      if (tl === "en" && k.rel === "nmod:poss" && /^(NOUN|PROPN)$/.test(k.up)) { post.push(await np(env, C, k, "gen")); continue }
      if ((rel === "advmod" || rel === "det" || rel === "amod") && /^(etwas|bisschen)$/i.test(k.f) && k.i < n.i && n.up === "NOUN" && !W.some(x => x.i > k.i && x.i < n.i && !/^(ADJ|DET)$/.test(x.up) || x.i > k.i && x.i < n.i && x.xp === "ART")) { qty = { w: "немного" }; continue }
      if ((rel === "advmod" || rel === "det" || rel === "amod") && /^(mehr|weniger|more|less|fewer)$/i.test(k.f) && k.i < n.i) { qty = { w: /^(mehr|more)$/i.test(k.f) ? "больше" : "меньше" }; continue }
      if (rel === "det" || (rel === "nmod" && k.xp === "PRP$") || rel === "nmod:poss") {
        if (tl === "de") {
          if (/^(welch)/.test(kf)) { pre.push({ adj: "какой" }); continue }
          if (/^PPOSAT$/.test(k.xp) && /^(mein|dein|sein|ihr|unser|euer|eur)/i.test(kf) || /^(mein|dein|sein|ihr|unser|euer)/i.test(kf) && k.up === "DET" && k.xp !== "ART") { pre.push({ poss: possOwner(C, k), w: k }); continue }
          if (/^kein/.test(kf)) { neg = true; continue }
          if (/^(dies|jen)/.test(kf)) { pre.push({ adj: /^jen/.test(kf) ? "тот" : "этот" }); continue }
          if (/^jed/.test(kf)) { pre.push({ adj: "каждый" }); continue }
          if (/^all/.test(kf)) { pre.push({ adj: "весь" }); num = num; continue }
          if (/^(welch)/.test(kf)) { pre.push({ adj: "какой" }); continue }
          if (/^(etwas|bisschen)$/.test(kf) && k.i < n.i) { qty = { w: "немного" }; continue }
          if (/^(viel|mehrer|einig|wenig|manch)/.test(kf)) { qty = { w: k._wq ? "сколько" : /^viel/.test(kf) && W.some(x => x.i === k.i - 1 && /^zu$/i.test(x.f)) ? "слишком много" : /^viel/.test(kf) ? "много" : /^wenig/.test(kf) && W.some(x => x.i === k.i - 1 && /^zu$/i.test(x.f)) ? "слишком мало" : /^wenig/.test(kf) ? "мало" : /^manch/.test(kf) ? null : "несколько" }; if (!qty.w) pre.push({ adj: "некоторый" }); continue }
          if (/^(beid)/.test(kf)) { pre.push({ adj: "оба" }); continue }
          if (/^(ander)/.test(kf)) { pre.push({ adj: "другой" }); continue }
          if (/^(solch)/.test(kf)) { pre.push({ adj: "такой" }); continue }
          if (/^(was)$/.test(kf)) { pre.push({ adj: "какой" }); continue }
          if (/^(ein|eine|einen|einem|einer|eines)$/.test(kf) && (W.some(x => x.h === k.i && /^(nur|bloß|genau)$/i.test(x.f)) || W.some(x => x.i === k.i - 1 && /^(nur|bloß|genau)$/i.test(x.f)))) { pre.push({ adj: "один" }); continue }
          continue;                                    // der / ein — артикль не переводится
        } else {
          if (EN.poss[kf] && kf !== "her" || kf === "her" && k.xp === "PRP$") { pre.push({ poss: EN.poss[kf], w: k }); continue }
          if (/^(no)$/.test(kf)) { neg = true; continue }
          if (/^(this|these)$/.test(kf)) { pre.push({ adj: "этот" }); continue }
          if (/^(that|those)$/.test(kf)) { pre.push({ adj: "тот" }); continue }
          if (/^(every|each)$/.test(kf)) { pre.push({ adj: "каждый" }); continue }
          if (/^(all)$/.test(kf)) { pre.push({ adj: "весь" }); continue }
          if (/^(which|what)$/.test(kf)) { pre.push({ adj: "какой" }); continue }
          if (/^(some|several|a few)$/.test(kf)) { if (num === "plur") qty = { w: "несколько" }; continue }
          if (/^(many|much)$/.test(kf)) { qty = { w: k._wq ? "сколько" : "много" }; continue }
          if (/^(another|other)$/.test(kf)) { pre.push({ adj: "другой" }); continue }
          if (/^(both)$/.test(kf)) { pre.push({ adj: "оба" }); continue }
          continue }
      }
      if (rel === "nummod" || (rel === "det" && k.up === "NUM")) { const v = numWord(k, tl); qty = { n: v != null ? v : null, w: v != null && /^\d/.test(k.f) ? k.f : v != null ? RUNUM[v] : k.f }; if (v === 1) { qty = null; pre.push({ adj: "один" }) } { const ad = await advDeps(env, C, k); if (ad) pre.unshift({ raw: ad }) } continue }
      if (rel === "amod" && tl === "en" && kf === "free" && !/^(time|seat|table|room|day|days|evening|weekend|hand|hands|place)$/i.test(n.f)) { pre.push({ adj: "бесплатный" }); continue }
      if (rel === "amod" || (rel === "advmod" && k.up === "ADJ")) {
        if (tl === "en" && /^(many|much|few|several)$/.test(kf)) { qty = { w: k._wq ? "сколько" : kf === "few" ? "мало" : kf === "several" ? "несколько" : "много" }; continue }
        if (tl === "de" && /^(viel|wenig|mehrer|einig)/.test(kf)) { qty = { w: k._wq ? "сколько" : /^viel/.test(kf) && W.some(x => x.i === k.i - 1 && /^zu$/i.test(x.f)) ? "слишком много" : /^viel/.test(kf) ? "много" : /^wenig/.test(kf) && W.some(x => x.i === k.i - 1 && /^zu$/i.test(x.f)) ? "слишком мало" : /^wenig/.test(kf) ? "мало" : "несколько" }; continue }
        if (k.up === "NUM" || /^ADJ/.test(k.xp) && numWord(k, tl) != null) { const v = numWord(k, tl); qty = { n: v, w: RUNUM[v] || k.f }; continue }
        if (/^(lang|lange|langen|langer|langes|langem|long)$/.test(kf)) { pre.push({ adj: /^(zeit|reise|pause|wartezeit|weg|leben|gespräch|tag|tage|woche|wochen|nacht|winter|sommer|urlaub|fahrt|flug|time|trip|journey|day|days|week|weeks|night|winter|holiday|flight|life|wait|conversation|career)$/i.test(n.f) ? "долгий" : "длинный", sub: await advDeps(env, C, k) }); continue }
        const A = await ruWord(env, C, k, "A"); const cjA = kids(W, k.i).filter(x => x.rel === "conj" && x.up === "ADJ");
        if (A && A.pos === "A" && cjA.length) { const L = [A.l]; for (const x of cjA) { const B = await ruWord(env, C, x, "A"); if (B && B.pos === "A") L.push((kids(W, x.i).find(y => y.rel === "cc") ? ccWord(kids(W, x.i).find(y => y.rel === "cc"), tl) : "и") + "|" + B.l) } pre.push({ adjs: L }); continue }
        if (A && A.pos === "A") pre.push({ adj: A.l, sub: await advDeps(env, C, k) }); else if (A) pre.push({ raw: A.l }); else C.unk.push(k.f); continue }
      if (rel === "nmod" || rel === "obl") {
        const c = kids(W, k.i).find(x => x.rel === "case");
        if (!c && (k.ft.Case === "Gen" || tl === "de" && /^(des|der|eines|einer|meines|meiner|deines|seines|ihres|unseres)$/i.test((kids(W, k.i).find(x => x.rel === "det") || {}).f || "")) && rel === "nmod") { post.push(await np(env, C, k, "gen")); continue }
        if (c && (lo(c.f) === "von" || lo(c.f) === "of")) { post.push(await np(env, C, k, "gen")); continue }
        if (k.up === "PROPN" && !c && tl === "de") { post.push(await np(env, C, k, "gen")); continue }
        post.push(await pp(env, C, k)); continue }
      if ((rel === "appos" || rel === "flat" || rel === "nmod" || rel === "compound") && k.i === n.i + 1 && MEAS.test(n.f) && /^(NOUN)$/.test(k.up)) { post.push(await np(env, C, k, "gen")); continue }
      if (rel === "appos") { post.push((post.length ? "" : ",") + " " + await np(env, C, k, cas)); continue }
      if (rel === "flat" && n.up === "NOUN" && k.up === "PROPN" && k.i > n.i && !/^(Frau|Herr|Herrn)$/.test(n.f)) { post.push(await np(env, C, k, "gen")); k._used = 1; continue }
      if (rel === "flat" || rel === "compound" && k.up === "PROPN") { continue }
      if (rel === "compound" && tl === "en" && /^(number|call|book|bill|charger|case)$/.test(f) && /^(phone|telephone|mobile|cell)$/.test(kf)) { post.unshift("телефона"); continue }
      if (rel === "compound" && tl === "en" && LEX.en[kf] && LEX.en[kf].A) { pre.push({ adj: LEX.en[kf].A }); continue }
      if (rel === "compound" && tl === "en" && NADJ[kf]) { pre.push({ adj: NADJ[kf] }); continue }
      if (rel === "compound") { const A = await ruWord(env, C, k, "N"); if (A) post.push(await nounForm(env, A, "gen", "sing")); continue }
      if (rel === "acl") { const rc = await clause(env, C, k, { rel: { I, num, n } }); if (rc) post.push(", " + rc.text + (C.lastComma(k) ? "," : "")); continue }
      if (rel === "conj") continue;
      if (rel === "advmod" && /^(zu)$/i.test(kf) && W.some(x => x.i === k.i + 1 && /^(viel|viele|vielen)$/i.test(x.f))) continue;
      if (rel === "advmod" && /^(auch|nur|sogar|bloß|only|even|also|gleich|direkt|genau|right|just|hier|dort|da|here|there|oben|unten|draußen|drinnen)$/i.test(kf) && ks.some(x => x.rel === "case" && x.i > k.i)) continue;
      if (rel === "advmod") { if (ctx.pred) continue; const A = await ruWord(env, C, k, "D"); if (A && A.l) pre.unshift({ raw: A.l }); continue }
      if (rel === "nmod" || rel === "obl") continue;
    }
    // форма существительного
    let head;
    const g = I.g || "masc", anim = !!I.anim;
    let nc = cas, nn = num;
    if (neg && ctx.negGen) nc = "gen";
    if (qty) {
      if (qty.w === "много" && nc === "nom" && ctx.subj && num === "plur" && I.anim && !I.pl && !C.W.some(x => x._esInv) && n.i > n.h && !C.W.some(k => /^(viele|many)$/i.test(k.f) && C.W.some(x => x.i === k.i - 1 && /^(sehr|so|zu|wie|very|so|too|how)$/i.test(x.f)))) { pre.unshift({ raw: "многие" }); nn = "plur" }
      else if (qty.w === "много" || qty.w === "мало" || qty.w === "несколько" || qty.w === "сколько" || qty.w === "больше" || qty.w === "меньше" || qty.w === "немного" || qty.w === "слишком много" || qty.w === "слишком мало") { let qw = qty.w; if (!/^(nom|acc)$/.test(nc)) { const cc = nc === "loc2" ? "loc" : nc, OB = { "много": { gen: "многих", dat: "многим", ins: "многими", loc: "многих" }, "несколько": { gen: "нескольких", dat: "нескольким", ins: "несколькими", loc: "нескольких" }, "сколько": { gen: "скольких", dat: "скольким", ins: "сколькими", loc: "скольких" } };
          if (OB[qw] && OB[qw][cc]) qw = OB[qw][cc]; if (nc === "loc2") nc = "loc" } pre.unshift({ raw: qw }); if (/^(nom|acc)$/.test(nc)) { nc = "gen"; nn = qty.w === "несколько" ? "plur" : num } else nn = "plur"; if (qty.w === "сколько") C.q = C.q || 1 }
      else if (qty.n != null) { const k = numClass(qty.n);
        let qw = qty.w; if (qty.n === 2 && g === "femn" && !/^\d/.test(qw)) qw = "две";
        if (/^(nom|acc)$/.test(nc)) { if (k === 2) { nc = "gen"; nn = "sing" } else if (k === 5) { nc = "gen"; nn = "plur" } else nn = "sing" }
        else { nn = "plur"; if (!/^\d/.test(qw) && qty.n < 5) qw = (await infl(env, qty.n === 2 ? "два" : qty.n === 3 ? "три" : "четыре", CASE[nc === "loc2" ? "loc" : nc])) || qw; if (nc === "loc2") nc = "loc" }
        pre.push({ raw: qw }) }
    }
    if (I.pos === "N" && N(I.l) === "год" && nc === "gen" && nn === "plur" && qty) { I = Object.assign({}, I, { leto: 1 }) }
    if (I.leto) head = "лет"; else if (I.pos === "N" || I.adjN) head = await nounForm(env, I, nc, nn);
    else if (I.pos === "A") head = await adjForm(env, I.l, { cas: nc, g: "masc", num: nn, anim });
    else head = I.form || I.l;
    if (I.name && I.pos === "N" && !I.fix) head = cap1(head);
    if (I.translit) head = nameDecl(I.form, I.g || (/[aeе]$/i.test(n.f) ? "femn" : "masc"), nc);
    const hg = { cas: nc === "gen" && cas !== "gen" && !neg ? nc : nc, g, num: nn, anim };
    const outPre = [];
    for (const p of pre) {
      if (p.raw) outPre.push(p.raw);
      else if (p.adj) { const qa = qty && qty.n != null && numClass(qty.n) === 2 && /^(nom|acc)$/.test(cas) ? Object.assign({}, hg, { num: "plur", cas: g === "femn" ? "nom" : "gen" }) : hg; outPre.push((p.sub ? p.sub + " " : "") + await adjForm(env, p.adj, qa)) }
      else if (p.poss) outPre.push(await possForm(env, C, p.poss, hg, ctx));
      else if (p.adjs) { const o = []; for (const a of p.adjs) { const [cw, l] = a.includes("|") ? a.split("|") : ["", a]; o.push((cw ? cw + " " : "") + await adjForm(env, l, hg)) } outPre.push(o.join(" ")) }
    }
    // имя из нескольких слов: Frau Berg, Anna Müller
    const flat = ks.filter(k => (/^flat/.test(k.rel) || k.rel === "compound" && k.up === "PROPN") && !k._used);
    let fl = ""; for (const k of flat) { const J = await nameInfo(env, C, k); fl += " " + (J.translit ? J.form : J.pos === "N" ? cap1(await nounForm(env, J, nc, "sing")) : J.form || k.f) }
    let s = [...outPre, head + fl, ...post].join(" ").replace(/ ,/g, ",").replace(/\s+/g, " ").trim();
    // однородные: A und B
    const cj = ks.filter(k => k.rel === "conj" && k.up !== "VERB" && !kids(W, k.i).some(x => /^(cop|nsubj|aux)/.test(x.rel))); n._cjDone = 1;
    for (const k of cj) { const cc = kids(W, k.i).find(x => x.rel === "cc"); const cw = cc ? ccWord(cc, tl) : ","; s += (cw === "," ? ", " : " " + cw + " ") + await np(env, C, k, cas, ctx) }
    if (neg) C.negNP = true;
    return s;
  }
  /* число существительного: формы morph.js (Schläger — и ед., и мн.) + артикль; при сомнении — признак сети */
  /* «Die Kommode ist alt, aber sie ist schön» → «он» (комод): местоимение 3 лица — по роду русского слова, на которое ссылается */
  async function anaph(env, C, n) {
    const f = lo(n.f), tl = C.tl, W = C.W;
    const gw = tl === "de" ? { er: "Masc", ihn: "Masc", ihm: "Masc", sie: "Fem", es: "Neut" }[f] : /^(it)$/.test(f) ? "*" : null; if (!gw) return null;
    if (tl === "de" && f === "sie" && n.ft.Number === "Plur") return null;
    const hdOf = w => { let v = w; while (v && !/^(VERB|AUX|ADJ)$/.test(v.up) && v.h) v = W.find(y => y.i === v.h); return v ? v.i : 0 }, hn = hdOf(n);
    for (let j = W.indexOf(n) - 1; j >= 0; j--) { const x = W[j]; if (x.up !== "NOUN" || !/^(nsubj|obj)/.test(x.rel) || hdOf(x) === hn) continue;
      let xg = x.ft.Gender; if (gw !== "*" && tl === "de") { try { const R = (await env.M.analyze("de", x.f, env.load)).find(r => r.pos === "N"); if (R && R.g) xg = { m: "Masc", f: "Fem", n: "Neut" }[R.g] || xg } catch (e) { } }
      if (gw !== "*" && xg !== gw) continue;
      const I = await ruWord(env, C, x, "N"); if (!I || I.pos !== "N" && !I.adjN) continue; if (I.anim) return null;
      const pl = I.pl || (await nNum(env, C, x)) === "plur"; if (pl) return tl === "en" ? "они" : null;
      return { masc: "он", femn: "она", neut: "оно" }[I.g || "masc"] }
    return null }
  async function nNum(env, C, n) {
    if (n._num) return n._num; const tl = C.tl; let r = n.ft.Number === "Plur" ? "plur" : "sing";
    if (tl === "de" && /^[A-ZÄÖÜ][a-zäöüß]*(parken|rauchen|lernen|schwimmen|laufen|radfahren|autofahren|einkaufen|kochen|lesen|schreiben|tanzen|singen|wandern|wichteln)$/.test(n.f) || /^(Wichteln)$/.test(n.f)) { n._num = "sing"; return "sing" }
    if (tl === "en") r = /^NNP?S$/.test(n.xp) ? "plur" : "sing";
    else if (n.up === "NOUN") { try { const L = await srcLex(env, C, n); const R = await env.M.analyze("de", n.f, env.load, L ? L.lem : undefined); const c = [].concat(...R.filter(x => x.pos === "N").map(x => x.cells));
        const S = c.some(x => /S$/.test(x)), P = c.some(x => /P$/.test(x)); const d = kids(C.W, n.i).find(x => x.rel === "det");
        const cpN = kids(C.W, n.i).find(x => x.rel === "cop");
        if (S && !P) r = "sing"; else if (P && !S) r = "plur"; else if (S && P && cpN && !kids(C.W, n.i).some(x => x.rel === "det" || x.rel === "case")) r = /^(sind|seid|waren|wart)$/i.test(cpN.f) ? "plur" : "sing"; else if (S && P) { if (d && /^(ein|eine|einen|einem|einer|eines|jede[nmrs]?|diese[mrs]|dieses)$/i.test(d.f)) r = "sing"; else if (d && /^(die|den|der|meine|deine|seine|ihre|unsere|eure|keine|diese|alle|viele)$/i.test(d.f) && n.ft.Number === "Plur") r = "plur"; else if (kids(C.W, n.i).some(x => x.rel === "nummod" && numWord(x, tl) > 1)) r = "plur"; else if (!d && !kids(C.W, n.i).some(x => x.rel === "nmod:poss")) { const dk = kids(C.W, n.i).find(x => /^(det|nmod:poss)/.test(x.rel) || /^(PPOSAT|PDAT|PIAT)$/.test(x.xp));
          const vh = /^nsubj/.test(n.rel) && C.W.find(x => x.i === n.h); const vf = vh && ([vh, ...kids(C.W, vh.i).filter(x => /^(aux|cop)/.test(x.rel))].find(x => isFin(x, "de")));
          r = dk ? (n.ft.Number === "Plur" ? "plur" : "sing") : /^(zucker|kuchen|pfeffer|speck|kaviar|puder|honig|teig|zunder|ärger|fieber|wetter|essen|leben|wissen|schwimmen|lesen|schreiben|wasser|wein|bier|saft|käse|kaffee|tee|reis|öl|salz|brot|fleisch|obst|gemüse|geld|eis|papier|holz|silvester|polyester|fernsehen|theater|kino)$/i.test(n.f) ? "sing"
            : vf ? (/^(sind|haben|waren|hatten|werden|wurden|können|müssen|sollen|wollen|dürfen)$/i.test(vf.f) || /en$/i.test(vf.f) && !/^(ist|hat)$/i.test(vf.f) ? "plur" : "sing") : "plur" } else r = n.ft.Number === "Plur" && !(d && /^(meinen|deinen|seinen|ihren|unseren|euren|keinen|einen|den)$/i.test(d.f) && c.includes("accS")) ? "plur" : "sing" } } catch (e) { } }
    n._num = r; return r }
  const numWord = (k, tl) => { const f = lo(k.f); if (/^\d+$/.test(f)) return +f; if (own(NUMS[tl], f)) return NUMS[tl][f]; return null };
  const ccWord = (cc, tl) => ({ und: "и", oder: "или", aber: "но", sondern: "а", sowie: "а также", denn: "потому что", and: "и", or: "или", but: "но", "&": "и" })[lo(cc.f)] || "и";
  function possOwner(C, k) { if (/^unser/i.test(k.f)) return "мы"; if (/^eu(e)?r/i.test(k.f)) return "вы"; const f = lo(k.f).replace(/(e|er|en|em|es|s)$/, "").replace(/^unser$/, "unser"); const b = f.replace(/^(mein|dein|sein|ihr|unser|eur|euer).*$/, "$1");
    if (b === "ihr") return /^Ihr/.test(k.f) && (C.polite || k.i !== C.first) ? "Вы" : k.ft.Number === "Plur" && false ? "они" : (k.ft.Person === "3" && C.ihrPl ? "они" : "она"); return DE.poss[b] || "он" }
  async function possForm(env, C, owner, h, ctx) {
    // свой — если владелец = подлежащее (кроме 3 лица разных людей)
    const subj = C.cl && C.cl.subjP;
    if (C.cl && C.cl.noSvoj) { const p = POSS[owner]; if (!p) return owner; if (/^(его|её|их)$/.test(p)) return p; const f = await adjForm(env, p.toLowerCase(), h); return owner === "Вы" ? cap1(f) : f }
    if (subj && subj === owner && !ctx.subj && h.cas !== "nom") return adjForm(env, "свой", h);
    const cl = C.cl; if (cl && !ctx.subj && !ctx.pred && h.cas !== "nom" && cl.sPer === 3 && /^(он|она|оно|они)$/.test(owner) && !/^(Вы)$/.test(subj || "") && (owner === "он" && cl.sNum === "sing" && cl.sG !== "femn" || owner === "она" && (cl.sNum === "sing" && cl.sG === "femn" || cl.sNum === "plur"))) return adjForm(env, "свой", h);
    const p = POSS[owner]; if (!p) return owner;
    if (/^(его|её|их)$/.test(p)) return p;
    const f = await adjForm(env, p.toLowerCase(), h); return owner === "Вы" ? cap1(f) : f;
  }
  async function nameInfo(env, C, n) {
    if (!env.name && C.env) env = C.env;
    { const x = LEX[C.tl][n.f] || COUNTRY[n.f]; if (typeof x === "string" && x) { const I = await ruInfo(env, x, "N"); return /^[А-ЯЁ]/.test(x) ? Object.assign({}, I, { name: 1 }) : I } }
    let L = await srcLex(env, C, n);
    if (!L && C.tl === "de" && /s$/.test(n.f) && n.f.length > 3) { const e = await trForm(env, "de", n.f.slice(0, -1), "PROPN"); if (e) { L = { lem: e[0], gl: e[1] || "", id: e.id }; n._gen = 1 } }
    if (L && L.gl) { const g = gloss(L.gl)[0]; if (g && /^[А-ЯЁ]/.test(g)) { const A = (await ana(env, g)).filter(a => a.pos === "NOUN" && gset(a).has("nomn"));
        const a = A.find(x => gset(x).has("Name") || gset(x).has("Surn") || gset(x).has("Geox") || gset(x).has("Orgn"));
        if (a) { const G = gset(a); return { l: a.l, pos: "N", g: G.has("femn") ? "femn" : G.has("neut") ? "neut" : "masc", anim: G.has("anim"), pl: G.has("Pltm"), fix: G.has("Fixd"), name: 1, form: g } }
        if (A[0]) return { l: g, pos: "X", form: g, translit: 1, g: /[ая]$/.test(g) ? "femn" : "masc", name: 1 } } }
    // имена и места из памяти переводов (tm.js: Tom → Том, Japan → Япония)
    if (env.name && /^[A-ZÄÖÜ]/.test(n.f)) { const r = await env.name(C.tl, n.f).catch(() => null); if (r && r[0]) { const g = r[0];
        const A = (await ana(env, g)).filter(a => a.pos === "NOUN" && gset(a).has("nomn") && gset(a).has("Geox"));
        if (A[0]) { const G = gset(A[0]); return { l: A[0].l, pos: "N", g: G.has("femn") ? "femn" : G.has("neut") ? "neut" : "masc", anim: G.has("anim"), fix: G.has("Fixd"), name: 1, form: g } }
        return { l: g, pos: "X", form: g, translit: 1, g: r[2] === "f" ? "femn" : "masc", name: 1 } } }
    const t = translit(n.f, C.tl); const A = (await ana(env, t)).find(a => a.pos === "NOUN" && gset(a).has("nomn") && (gset(a).has("Name") || gset(a).has("Surn") || gset(a).has("Geox")));
    if (A) return { l: A.l, pos: "N", g: gset(A).has("femn") ? "femn" : "masc", anim: gset(A).has("anim"), name: 1, form: t };
    return { l: t, pos: "X", form: t, translit: 1, g: /(a|e|ie|y)$/i.test(n.f) && !/^(Uwe|Ole|Kai)$/.test(n.f) ? "femn" : "masc", name: 1 };
  }
  const TRL = [["tsch", "ч"], ["sch", "ш"], ["ch", "х"], ["sh", "ш"], ["ph", "ф"], ["th", "т"], ["ck", "к"], ["qu", "кв"], ["ie", "и"], ["ei", "ай"], ["eu", "ой"], ["äu", "ой"], ["au", "ау"],
    ["ja", "я"], ["ju", "ю"], ["je", "е"], ["jo", "йо"], ["ß", "сс"], ["tz", "ц"], ["x", "кс"], ["z", "ц"], ["ä", "е"], ["ö", "ё"], ["ü", "ю"], ["y", "и"], ["a", "а"], ["b", "б"], ["c", "к"], ["d", "д"],
    ["e", "е"], ["f", "ф"], ["g", "г"], ["h", "х"], ["i", "и"], ["j", "й"], ["k", "к"], ["l", "л"], ["m", "м"], ["n", "н"], ["o", "о"], ["p", "п"], ["r", "р"], ["s", "с"], ["t", "т"], ["u", "у"], ["v", "в"], ["w", "в"]];
  function translit(w, tl) {
    if (tl === "en") { let x = lo(w).replace(/ia$/, "ия").replace(/ya$/, "йя").replace(/(?<=[aeiou])y/g, "й").replace(/(?<=[aeiou])s(?=[aeiou])/g, "z").replace(/ee|ea/g, "и").replace(/oo/g, "у").replace(/sh/g, "ш").replace(/ch/g, "ч").replace(/th/g, "т").replace(/ph/g, "ф").replace(/ck/g, "к").replace(/^j/, "дж").replace(/j/g, "дж").replace(/^y/, "й");
      const B = { a: "а", b: "б", c: "к", d: "д", e: "е", f: "ф", g: "г", h: "х", i: "и", k: "к", l: "л", m: "м", n: "н", o: "о", p: "п", q: "к", r: "р", s: "с", t: "т", u: "у", v: "в", w: "у", x: "кс", y: "и", z: "з" };
      x = x.replace(/[a-z]/g, c => B[c] || c).replace(/ийя$/, "ия").replace(/ййя$/, "йя").replace(/е$/, "") || x; return cap1(x.replace(/(.)\1/g, "$1")) }             // как T.translit в tm.js: Johann → Йохан, Lehmann → Леман; нем. st- / sp- → шт- / шп-
    let x = lo(w).replace(/^y(?=[aeiouäöü])/, "j"); if (tl === "de") x = x.replace(/^st/, "scht").replace(/^sp/, "schp").replace(/(?<=[aeiouäöü])s(?=[aeiouäöü])/g, "z").replace(/^s(?=[aeiouäöü])/, "z").replace(/z/g, tl === "de" ? "z" : "z");
    let o = "", i = 0; const Z = tl === "de" ? [["z", "ц"]] : [["z", "з"]];
    while (i < x.length) { const r = (x[i] === "z" ? Z : TRL).find(([a]) => x.startsWith(a, i)) || TRL.find(([a]) => x.startsWith(a, i)); if (r) { o += r[1]; i += r[0].length } else i++ }
    if (tl === "de") o = o.replace(/(?<=[аеиоуюяё])ц(?=[аеиоуюяё])/g, "з").replace(/^ц(?=[аеиоуюяё])/, "з");
    if (/[aeiouäöü]h$/i.test(w)) o = o.replace(/(.)х$/, "$1"); o = o.replace(/ах(?=[бвгдклмнпрстфц])/g, "а").replace(/ех(?=[бвгдклмнпрстфц])/g, "е").replace(/л$/, "ль").replace(/л(?=[бвгдкмнпрстфхцчш])/g, "ль");
    return o ? cap1(o) : w }
  function nameDecl(f, g, cas) {           // несклоняемое по словарю имя: Финн → Финна, Лена → Лену
    if (!/^[А-ЯЁ]/.test(f) || cas === "nom") return f;
    if (g === "femn") { if (!/[ая]$/.test(f)) return f; const st = f.slice(0, -1), soft = /я$/.test(f) || /[гкхжчшщ]$/.test(st); return st + { gen: soft ? "и" : "ы", dat: "е", acc: /я$/.test(f) ? "ю" : "у", ins: /я$/.test(f) ? "ей" : "ой", loc: "е", loc2: "е" }[cas] }
    if (/[бвгджзклмнпрстфхцчшщ]$/.test(f)) return f + { gen: "а", dat: "у", acc: "а", ins: /[жчшщц]$/.test(f) ? "ем" : "ом", loc: "е", loc2: "е" }[cas];
    if (/ь$/.test(f)) return f.slice(0, -1) + { gen: "я", dat: "ю", acc: "я", ins: "ем", loc: "е", loc2: "е" }[cas];
    return f }
  async function relWord(env, C, n, cas) {     // der / die / das (относительное) → который
    if (/^(was|what)$/i.test(n.f)) return pronForm("что", cas);
    const R = C.relHead; if (!R) return pronForm("кто", cas);
    return adjForm(env, "который", { cas, g: R.I.g || "masc", num: R.num, anim: R.I.anim });
  }
  async function advDeps(env, C, k) { const a = kids(C.W, k.i).filter(x => x.rel === "advmod"); const o = []; for (const x of a) { const A = await ruWord(env, C, x, "D"); if (A && A.l) o.push(A.l) } return o.join(" ") }

  /* ---------- предложная группа ---------- */
  async function pp(env, C, n, pctx) {
    let t = await pp0(env, C, n, pctx); if (typeof t !== "string") return t;
    { const cs = kids(C.W, n.i).find(x => x.rel === "case"); const fo = kids(C.W, n.i).find(x => x.rel === "advmod" && /^(nur|only|bloß|sogar|even|auch)$/i.test(x.f) && cs && x.i < cs.i);
      if (fo) { const w = /^(nur|only|bloß)$/i.test(fo.f) ? "только" : /^(sogar|even)$/i.test(fo.f) ? "даже" : "и"; C.done.add(fo.i); if (!new RegExp("(^|\\s)" + w + "\\s").test(t)) t = w + " " + t }
      const fh = kids(C.W, n.i).find(x => x.rel === "advmod" && /^(hier|dort|da|here|there|oben|unten|draußen|drinnen)$/i.test(x.f) && cs && x.i < cs.i); if (fh) { C.done.add(fh.i); const A = await ruWord(env, C, fh, "D"); if (A && A.l) t = A.l + ", " + t }
      const fg = kids(C.W, n.i).find(x => x.rel === "advmod" && /^(gleich|direkt|genau|right|just|directly)$/i.test(x.f) && cs && x.i < cs.i); if (fg) { C.done.add(fg.i); t = (/^(genau|just)$/i.test(fg.f) ? "прямо" : /^(right|direkt|directly)$/i.test(fg.f) ? "прямо" : "сразу") + " " + t } }
    if (n._cjDone) return t;
    let o = t;
    for (const k of kids(C.W, n.i).filter(k => k.rel === "conj" && k.up !== "VERB" && !kids(C.W, k.i).some(x => /^(cop|nsubj|aux)/.test(x.rel)))) { const cc = kids(C.W, k.i).find(x => x.rel === "cc"); const cw = cc ? ccWord(cc, C.tl) : ","; o += (cw === "," ? ", " : " " + cw + " ") + (kids(C.W, k.i).some(x => x.rel === "case") ? await pp(env, C, k, pctx) : await np(env, C, k, "acc")) }
    return o }
  async function pp0(env, C, n, pctx) {
    pctx = pctx || {};
    if (C.tl === "en" && lo(n.f) === "time" && kids(C.W, n.i).some(x => x.rel === "case" && lo(x.f) === "on")) return "вовремя";
    const tl = C.tl, W = C.W, c = kids(W, n.i).filter(x => x.rel === "case"), f = lo(n.f);
    if (/^(mal|time)$/.test(f) && kids(W, n.i).some(x => /^(nächst|next|letzt|last|erst|first)/i.test(x.f))) return timeNP(env, C, n);
    const hdW = W.find(x => x.i === n.h) || {}, hdF = lo(hdW.f || "");
    if (tl === "en" && f === "other" && kids(W, n.i).some(x => /^each$/i.test(x.f))) { const p = lo((c[0] || {}).f || ""); const R = PREP_EN[p] || ["", "acc"]; const F = { gen: "друга", acc: "друга", dat: "другу", ins: "другом", loc: "друге", loc2: "друге" };
      const tlk = /^(talk|talked|talking|talks|speak|speaks|spoke|chat|chatted|chats)$/.test(hdF); const pr = p === "with" || tlk ? "с" : p === "to" ? "" : p === "about" ? "о" : p === "for" ? "для" : p === "of" ? "" : R[0]; const cs = p === "with" || tlk ? "ins" : p === "to" ? "dat" : p === "about" ? "loc" : p === "for" || p === "of" ? "gen" : R[1]; return "друг " + (pr ? pr + " " : "") + (F[cs] || "друга") }
    if (c.length && /^(für|for)$/i.test(c[0].f) && (/^(be)?zahl|^(dank|bedank|entschuldig|pay|paid|thank|sorr|apolog|bußgeld|strafe|geld|dank)/.test(hdF) || /^(danke|thanks|thank)$/i.test(hdF))) { const b = await np(env, C, n, "acc", { prep: "за" }); return "за " + b }
    if (tl === "en" && c.length && /^with$/i.test(c[0].f) && /^(cash)$/.test(f)) return "наличными";
    if (tl === "de" && c.length && /^zu$/i.test(c[0].f) && /^(sag|sagt|sagst|sagen|sagte|gesagt)/.test(hdF) && (n.up === "PRON" || n.up === "PROPN")) return np(env, C, n, "dat");
    if (tl === "de" && c.length && /^(an|am)$/i.test(c[0].f) && /sten$/i.test(n.f) && /^(ADJ|ADV)$/.test(n.up)) { const cf = /^(liebsten)$/i.test(n.f) ? "больше" : await cmpForm(env, C, Object.assign({}, n, { ft: Object.assign({}, n.ft, { Degree: "Cmp" }) })); if (cf) return cf + " всего" }
    if (tl === "en" && f === "hour" && kids(W, n.i).some(x => /^rush$/i.test(x.f))) return "в час пик";
    if (tl === "en" && c.length && /^for$/i.test(c[0].f) && /^(work|works|worked)$/.test(hdF) && W.some(x => x.h === hdW.i && /^nsubj/.test(x.rel) && SENSE.en.work[0].test(x.f))) return np(env, C, n, "dat");
    if (tl === "en" && c.length && /^to$/i.test(c[0].f) && /^(talk|talked|talking|talks|speak|speaks|spoke|speaking|chat|chatted|chatting|chats)$/.test(hdF)) { const b = await np(env, C, n, "ins", { prep: "с" }); return (/^(с|з|ш|ж)[^аеёиоуыэюя]/i.test(b) ? "со " : "с ") + b }
    if (tl === "en" && c.length && /^with$/i.test(c[0].f) && /^(card|credit card)$/.test(f)) return "картой";
    if (!c.length) return np(env, C, n, n.ft.Case === "Dat" ? "dat" : n.ft.Case === "Gen" ? "gen" : "acc");
    const P = c.map(x => lo(x.f)).filter(x => !/^(dem|der|den|das|des|the)$/.test(x)), p = P[0] || "";
    let dc = (n.ft.Case || (c[0].ft && c[0].ft.Case) || "").toLowerCase(); dc = dc === "acc" ? "acc" : dc === "dat" ? "dat" : dc === "gen" ? "gen" : "";
    // устойчивые
    if (tl === "de") {
      if (/^(hause)$/.test(f)) return p === "nach" ? "домой" : p === "zu" ? "дома" : p === "von" ? "из дома" : "дом";
      if (p === "um" && /^uhr$/.test(f)) return "в " + await np(env, C, n, "acc");
    } else {
      if (f === "home" && /^(in|at)$/.test(p)) { const ps = kids(W, n.i).find(x => x.xp === "PRP$" || x.rel === "nmod:poss"); if (ps && EN.poss[lo(ps.f)]) return "у " + pronForm(EN.poss[lo(ps.f)] === "ты" && C.youPl ? "вы" : EN.poss[lo(ps.f)], "gen", true) + " дома" }
      if (f === "home") return p === "at" || /^(stay|be|work|sit|live)$/.test(lo((C.W.find(x => x.i === n.h) || {}).f || "").replace(/(ed|s|ing)$/, "").replace(/^stai$/, "stay")) ? "дома" : "домой";
      if (p === "by" && /^(bus|car|train|plane|bike|taxi|tram|metro|subway|boat)$/.test(f)) { const I = await ruWord(env, C, n, "N"); return "на " + await nounForm(env, I, "loc", "sing") }
    }
    if (tl === "en" && p === "on" && /^(monday|tuesday|wednesday|thursday|friday|saturday|sunday)s$/i.test(n.f)) { const D = await ruInfo(env, LEX.en[cap1(f.replace(/s$/, ""))], "N"); let t = "по " + await nounForm(env, D, "dat", "plur"); n._cjDone = 1;
        for (const k of kids(W, n.i).filter(k => k.rel === "conj")) { const D2 = LEX.en[cap1(lo(k.f).replace(/s$/, ""))]; if (D2) t += " и " + await nounForm(env, await ruInfo(env, D2, "N"), "dat", "plur") } return t }
    const I = await ruWord(env, C, n, "N"); const rl = I ? N(I.l) : "";
    // время: am Montag, im Januar, am Abend, im Sommer
    if (I && I.pos === "N") {
      const det = kids(W, n.i).filter(x => x.rel === "det" || x.rel === "amod" || x.rel === "nummod");
      if (DAYS.has(rl) && /^(an|on|am)$/.test(p) && !det.some(x => x.rel === "amod")) return "в " + await nounForm(env, I, "acc", n.ft.Number === "Plur" || /S$/.test(n.xp) ? "plur" : "sing");
      if (rl === "день" && /^(an|am)$/.test(p) && W.some(x => /^(oft|mal|einmal|zweimal|dreimal|stunden|stunde|minuten|viel|wenig|wie)$/i.test(x.f))) return "в день";
      if (own(PARTDAY, rl) && /^(an|in|am|im|during|in)$/.test(p) && !det.some(x => x.rel === "amod" || /^(dies|this|that|jen)/i.test(x.f))) return PARTDAY[rl];
      if (rl === "выходные" && /^(an|am|über|at|on|over)$/.test(p)) return "на выходных";
      if (MONTHS.has(rl) && /^(in|im)$/.test(p)) return "в " + await nounForm(env, I, "loc", "sing");
    }
    if (/^(als|than)$/.test(p) && C.cmp !== undefined) { return ", чем " + await np(env, C, n, "nom") }
    if (/^(als|as)$/.test(p) && !C.cmp && I && I.pos === "N" && /^(NOUN)$/.test(n.up)) return np(env, C, n, "ins");
    if (tl === "en" && p === "for" && /^(free)$/.test(f)) return "бесплатно";
    if (tl === "en" && p === "in" && /^(cash)$/.test(f)) return "наличными";
    if (tl === "en" && p === "by" && /^(card|credit card)$/.test(f)) return "картой";
    if (tl === "en" && p === "at" && /^(place|house|home)$/.test(f)) { const ps = kids(W, n.i).find(x => x.xp === "PRP$" || x.rel === "nmod:poss"); if (ps && EN.poss[lo(ps.f)]) return "у " + pronForm(EN.poss[lo(ps.f)] === "ты" && C.youPl ? "вы" : EN.poss[lo(ps.f)], "gen", true) }
    if (C.late && tl === "en" && p === "for") return /^(dinner|lunch|breakfast|supper)$/.test(f) ? "к " + await np(env, C, n, "dat") : "на " + await np(env, C, n, "acc");
    if (tl === "de" && /^silvester$/i.test(n.f) && /^(an|zu|über)$/.test(p)) return "на Новый год";
    if (tl === "de" && /^dienst$/i.test(n.f) && /^(in|im)$/.test(p)) { let t = "на дежурстве"; for (const k of kids(W, n.i).filter(k => /^(nmod|obl)/.test(k.rel) && kids(W, k.i).some(x => x.rel === "case"))) { C.done.add(k.i); t = await pp(env, C, k) + " " + t } return t }
    if (tl === "de" && /^glück$/i.test(n.f) && /^(zu|zum)$/.test(p)) return "к счастью";
    if (tl === "de" && /^(lernen|essen|schlafen|arbeiten|spielen|lesen|schreiben|kochen|einkaufen|trinken|feiern|tanzen|schwimmen)$/i.test(n.f) && /^(zu|zum)$/.test(p) && /^[A-ZÄÖÜ]/.test(n.f)) { const V = await ruWord(env, C, Object.assign({}, n, { up: "VERB", _lex: undefined }), "V"); if (V && V.pos === "V") return ", чтобы " + (/^(учить)$/.test(V.l) ? "учиться" : V.l) }
    if (n.up === "NUM" && /^(1[89]\d\d|20\d\d)$/.test(n.f) && /^(in|im|seit|since|bis|until|ab|from)$/.test(p)) return (/^(seit|since|ab|from)$/.test(p) ? "с " + n.f + " года" : /^(bis|until)$/.test(p) ? "до " + n.f + " года" : "в " + n.f + " году");
    let R;
    if (tl === "de") {
      R = PREP_DE[p + "|" + dc] || PREP_DE[p];
      if (p === "nach" && I && I.pos === "N" && !I.name && !kids(W, n.i).some(x => x.up === "PROPN")) R = n.up === "PROPN" ? ["в", "acc"] : ["после", "gen"];
      if (p === "nach" && n.up === "PROPN") R = ["в", "acc"];
      if (p === "zu" && I && !I.anim) R = [NA.has(rl) ? "на" : "в", "acc"];
      if (p === "zu" && I && !I.anim && !I.name && hdW.up && !/^(geh|ging|gegangen|fahr|fuhr|gefahren|komm|kam|gekommen|lauf|lief|flieg|flog|bring|brach|gebracht|einlad|lad|eingeladen|muss|müss|will|woll|soll|kann|könn|möcht|darf|dürf|eil|renn|ritt|reis|zieh|führ|schick|wander|spazier|beeil)/.test(hdF) && hdW.up !== "NOUN" && !/^(hause|arzt|ende)$/.test(f) && !NA.has(rl) && !/^(праздник|вечеринка|день|свадьба|концерт|завтрак|обед|ужин|встреча|рождество|пасха|фестиваль|экскурсия|прогулка|отпуск|каникулы|урок|курс|экзамен)$/.test(rl)) R = ["к", "dat"];
      if (p === "zu" && I && I.anim) R = ["к", "dat"];
      if (p === "zu" && n.up === "PRON") R = ["к", "dat"];
      if (p === "bei" && I && !I.anim && !I.name && n.up !== "PRON") R = [NA.has(rl) ? "на" : "в", "loc2"];
      if (p === "an" && dc === "acc" && I && !I.anim) R = [NA.has(rl) || /^(стол|окно|доска|стена|море|озеро)$/.test(rl) ? "к" : "в", rl === "море" || rl === "озеро" ? "dat" : "dat"];
      if (p === "an" && dc === "dat" && I && /^(стол|окно|дверь|касса|стойка|прилавок|ресепшн|ресепшен|рецепция|собор|церковь|ратуша|памятник|ворота|фонтан|вход|выход|кассa)$/.test(rl)) R = ["у", "gen"];
      if (p === "an" && dc !== "acc" && I && /^(конец|начало|середина|день|вечер|утро)$/.test(rl)) R = ["в", rl === "день" || rl === "вечер" || rl === "утро" ? "acc" : "loc2"];
      if (p === "nach" && /^(rechts|links|oben|unten|vorne|hinten)$/i.test(n.f)) return { rechts: "направо", links: "налево", oben: "наверх", unten: "вниз", vorne: "вперёд", hinten: "назад" }[lo(n.f)];
      if (p === "mit" && I && /^(автобус|поезд|машина|такси|велосипед|самолет|метро|трамвай|электричка|мотоцикл|корабль|лодка|автомобиль)$/.test(rl)) R = ["на", "loc2"];
      if (p === "von" && I && I.anim) R = ["от", "gen"];
      if (p === "nach" && /^(jahr|monat|woche|tag|stunde|minute)/i.test(f) && kids(W, n.i).some(x => x.rel === "nummod" || /^(ein|einem|einer|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|einige|einigen|wenigen)$/i.test(x.f))) R = ["через", "acc"];
      if (p === "an" && dc === "dat" && I && /^(банкомат|автомат)$/.test(rl)) R = ["в", "loc2"];
      if (p === "von" && I && !I.anim && !I.name) R = [NA.has(rl) ? "с" : "из", "gen"];
      if (p === "auf" && /^(englisch|deutsch|russisch|ukrainisch|französisch|spanisch|italienisch)$/i.test(n.f)) { let t = "на " + (await adjForm(env, (await ruWord(env, C, n, "A") || {}).l || "немецкий", { cas: "loc", g: "masc", num: "sing" })); for (const x of kids(W, n.i).filter(x => /^nmod/.test(x.rel))) t += " " + await pp(env, C, x); return t }
      if (p === "seit" && /^(gestern|heute|vorgestern|morgen)$/.test(f)) return { gestern: "со вчерашнего дня", heute: "с сегодняшнего дня", vorgestern: "с позавчерашнего дня", morgen: "с завтрашнего дня" }[f];
      if (p === "seit" && W.some(x => /^(schon|bereits)$/i.test(x.f))) C.seitU = 1;
      if (p === "seit" && kids(W, n.i).some(x => x.rel === "nummod" || /^(ein|zwei|drei|vier|fünf|viele|einig|mehrer|lange)/i.test(x.f)) || p === "seit" && /^(jahr|monat|woche|tag|stunde|minute)/i.test(f)) R = ["уже", "acc"];
      if (p === "vor" && /^(jahr|monat|woche|tag|stunde|minute|zeit)/i.test(f)) { const t = await np(env, C, n, "acc"); return t + " назад" }
      if (p === "in" && dc === "dat" && /^(jahr|monat|woche|tag|stunde|minute)/i.test(f) && kids(W, n.i).some(x => x.rel === "nummod" || /^(ein|zwei|drei|vier|fünf)/i.test(x.f))) R = ["через", "acc"];
      if (p === "in" && I && /^(автобус|поезд|машина|такси|самолет|метро|трамвай|электричка|корабль|лодка|автомобиль)$/.test(rl)) R = ["в", dc === "acc" ? "acc" : "loc2"];
      else if ((p === "in" || p === "an" || p === "auf") && dc === "dat" && R && I && I.pos === "N" && !(p === "an" && /^(конец|начало|середина|день|вечер|утро|стол|окно|дверь|касса|стойка|прилавок|ресепшн|ресепшен|рецепция|собор|церковь|ратуша|памятник|ворота|фонтан|вход|выход)$/.test(rl))) R = [p === "in" ? (NA.has(rl) ? "на" : "в") : p === "auf" ? "на" : (NA.has(rl) ? "на" : /^(университет|школа|институт|академия|гимназия|колледж|консерватория|вуз|училище|больница|клиника)$/.test(rl) ? "в" : R[0]), R[1]];
      if (p === "in" && I && rl === "гора" && /^(Berge|Bergen)$/.test(n.f)) R = ["в", dc === "acc" ? "acc" : "loc2"];
      else if (p === "in" && dc === "acc" && I && NA.has(rl) && !/^(автобус|поезд|машина|такси|самолет|метро|трамвай|электричка|корабль|лодка|автомобиль)$/.test(rl)) R = ["на", "acc"];
      if (p === "über" && !dc) R = ["о", "loc"];
      if (p === "für" && /^(woche|tag|monat|jahr|stunde|minute)/i.test(f)) R = ["на", "acc"];
    } else {
      R = PREP_EN[p];
      if (p === "to" && I && I.anim) R = ["к", "dat"];
      if ((p === "to" || p === "into") && I && NA.has(rl)) R = ["на", "acc"];
      if ((p === "in" || p === "at") && I && NA.has(rl)) R = ["на", "loc2"];
      if (p === "at" && I && I.anim) R = ["у", "gen"];
      if (p === "at" && I && /^(counter|desk|table|door|window|bar|reception|checkout|till|gate|entrance|wall|fence|bed|stove|sink)$/.test(f) && !/^(door)$/.test(f) === true) R = ["у", "gen"];
      if (p === "at" && /^(door)$/.test(f)) R = ["у", "gen"];
      if (p === "on" && I && /^(автобус|поезд|машина|такси|самолет|метро|трамвай|электричка|корабль|лодка|автомобиль|паром)$/.test(rl)) R = ["в", "loc2"];
      if (p === "from" && I && I.anim) R = ["от", "gen"];
      if (p === "from" && I && NA.has(rl)) R = ["с", "gen"];
      if (p === "in" && /^(year|month|week|day|hour|minute)s?$/.test(f) && kids(W, n.i).some(x => x.rel === "nummod" || /^(a|an)$/.test(lo(x.f)))) R = ["через", "acc"];
      if (p === "for" && /^(year|month|week|day|hour|minute)s?$/.test(f)) { return await np(env, C, n, "acc") }
      if (p === "at" && /^\d/.test(n.f)) R = ["в", "acc"];
      if (p === "on" && /^(monday|tuesday|wednesday|thursday|friday|saturday|sunday)s?$/i.test(n.f)) R = ["в", "acc"];
      if (p === "on" && /^(count|counting|counted|rely|relies|relied|depend|depends|depended)$/.test(hdF)) R = ["на", "acc"];
      if (p === "for" && /^(party|picnic|dinner|lunch|breakfast|trip|holiday|holidays|vacation|weekend|meeting|concert|wedding|birthday|barbecue|bbq|game|match|tour|excursion|interview|appointment|course|class|lesson|exam|test)$/.test(f)) R = ["на", "acc"];
    }
    if (tl === "de" && p === "von" && n.up === "PRON") R = ["от", "gen"];
    if (!R) R = ["", "acc"];
    if (R[0] === "уже" && C.seitU) R = ["", R[1]];
    const body = await np(env, C, n, R[1], { prep: R[0], pred: pctx.pred });
    let pr = R[0];
    if (pr === "с" && /^(с|з|ш|ж)[^аеёиоуыэюяaeiou]/i.test(body)) pr = "со"; if (pr === "в" && (/^(в|ф)[^аеёиоуыэюя]/i.test(body) || /^(многих|многом|множестве)(\s|$)/.test(body))) pr = "во"; if (pr === "к" && /^(к|г)[^аеёиоуыэюя]/i.test(body)) pr = "ко";
    if (pr === "о" && /^[аеиоуэ]/i.test(body)) pr = "об"; if (pr === "о" && /^(мне)$/.test(body)) pr = "обо";
    return (pr ? pr + " " : "") + body;
  }

  /* ---------- часть предложения ---------- */
  const PUNCT = /^[.,;:!?…–—"„“”()]$/;
  async function clause(env, C, h, opt) {
    opt = opt || {}; const tl = C.tl, W = C.W;
    const ks = kids(W, h.i);
    const prevCl = C.cl, prevRel = C.relHead; const cl = { subjP: null }; C.cl = cl; if (opt.rel) C.relHead = opt.rel;
    try {
      const has = r => ks.filter(k => k.rel === r || k.rel.split(":")[0] === r);
      // глагольная группа
      const aux = ks.filter(k => /^aux/.test(k.rel)), cop = ks.find(k => k.rel === "cop");
      let verbs = [h, ...aux, ...(cop ? [cop] : [])];
      const fin = verbs.find(v => isFin(v, tl)) || null;
      const lemOf = async v => { if (v._lem !== undefined) return v._lem; const L = await srcLex(env, C, v); v._lem = L ? lo(L.lem) : lo(v.f); return v._lem };
      const auxL = []; for (const a of aux) auxL.push({ w: a, l: tl === "en" && /^ca$/i.test(a.f) ? "can" : tl === "en" && /^wo$/i.test(a.f) ? "will" : await lemOf(a) });
      const prt = ks.find(k => k.rel === "compound:prt");
      let main = h, mainLem = h.up === "VERB" || h.up === "AUX" ? await lemOf(h) : null;
      if (prt && mainLem) { const full = lo(prt.f) + mainLem.replace(/^.*\|/, ""); const e = await trVal(env, tl, full); if (e !== undefined || LEX[tl][full]) { mainLem = full; h._lexP = full } }
      if (tl === "en" && prt && mainLem) { const ph = mainLem + " " + lo(prt.f); const e = await trVal(env, tl, ph); if (e !== undefined || LEX[tl][ph]) { mainLem = ph; h._lexP = ph } }
      let isPred = !!cop || (h.up !== "VERB" && h.up !== "AUX"); const vlem0 = mainLem || "";
      if (isPred && tl === "en" && /^(late)$/i.test(h.f) && ks.some(k => /^nsubj/.test(k.rel) && !/^(it)$/i.test(k.f)) || tl === "en" && ks.some(k => /^(late)$/i.test(k.f) && k.rel === "advmod")) C.late = h;
      // время / наклонение / залог
      let tense = "pres", modal = null, pass = false, cond = false, fut = false, perf = false, imp = false;
      let finLem = fin ? (fin === h ? mainLem : await lemOf(fin)) : null;
      const ftT = fin && fin.ft.Tense, ftM = fin && fin.ft.Mood;
      if (tl === "de") {
        for (const a of auxL) { if (/^VM/.test(a.w.xp) || /^(können|müssen|wollen|sollen|dürfen|mögen|möchten)$/.test(a.l)) modal = a; if (a.w.rel === "aux:pass" && a.l !== "sein") pass = true;
          if (a.l === "werden" && !pass) { if ((/^VVPP$/.test(h.xp) || (await deCells(env, C, h)).includes("pt2") && !(await deCells(env, C, h)).some(x => /^pres|inf/.test(x))) && !modal && !(ks.some(k => k.rel === "obj" && k.up !== "PRON" || /^(das|es|ihn|sie|dich|mich|euch|uns)$/i.test(k.f) && k.rel === "obj") && (await deCells(env, C, h)).some(x => /^inf/.test(x)))) pass = true; else fut = true }
          if ((a.l === "haben" || a.l === "sein") && (/PP$/.test(h.xp) || (await deCells(env, C, h)).includes("pt2"))) perf = true }
        if (fin) { const fv = lo(fin.f);
          if (/^(würde|würdest|würden|würdet|hätte|hättest|hätten|hättet|wäre|wärst|wären|wärt|könnte|könntest|könnten|müsste|müssten|sollte|solltest|sollten|dürfte|möchte|möchtest|möchten|möchtet)$/.test(fv)) cond = !/^(möchte|möchtest|möchten|möchtet|sollte|solltest|sollten)$/.test(fv);
          if (/^(würde|würdest|würden|würdet)$/.test(fv)) { fut = false; cond = true }
          if (!cond && await pastForm(env, C, fin)) tense = "past";
          if (/^(war|warst|waren|wart|hatte|hattest|hatten|hattet|wurde|wurden|wurdest|konnte|konnten|konntest|musste|mussten|musstest|wollte|wollten|wolltest|durfte|durften|sollte|sollten|mochte)$/.test(fv)) tense = "past";
          if (/^(sollte|solltest|sollten)$/.test(fv)) { tense = "pres"; cond = false; C.should = 1 }
          if (/^möcht/.test(fv)) { tense = "pres"; cond = false }
          if (ftM === "Imp" || fin.xp === "VVIMP" || (fin === verbs[0] && fin.i === C.first && C.excl && !has("nsubj").length)) imp = true;
          if (fin.i === C.first && /^(VVFIN|VAFIN|VVINF|VVIMP)$/.test(fin.xp) && has("nsubj").some(s => s.f === "Sie" && s.i === fin.i + 1) && !C.q && /en$/.test(lo(fin.f))) imp = true;
        }
        if (h.xp === "VVIMP" || h.ft.Mood === "Imp" && !has("nsubj").length) imp = true;
        { const vf1 = fin || h; const b = W.find(x => x.i === C.first); if (b && /^bitte$/i.test(b.f) && vf1.i === b.i + 1 && (has("nsubj").some(s => s.f === "Sie" && s.i === vf1.i + 1) || !has("nsubj").length && C.excl) && !C.q) imp = true }
        if (!fin && h.i === C.first && /en$/.test(lo(h.f)) && has("nsubj").some(s => s.f === "Sie" && s.i === h.i + 1) && !C.q) imp = true;
        { const own0 = new Set([h.i]); for (const k of ks) if (!/^(advcl|ccomp|csubj|parataxis|punct|discourse|vocative)$/.test(k.rel.split(":")[0])) for (const j of span(W, k.i)) own0.add(j); for (const a of aux) own0.add(a.i);
          const st = Math.min(...own0); const vf0 = fin || h; if (vf0.i === st && st !== C.first && !C.q && /en$/.test(lo(vf0.f)) && has("nsubj").some(s => s.f === "Sie" && s.i === vf0.i + 1)) imp = true }
        // sein + Partizip II без движения — состояние: «ist geschlossen» → «закрыто»
        if (perf && auxL.some(a => a.l === "sein") && /^(geschieden|verheiratet|verlobt|geschlossen|geöffnet|ausgebucht|besetzt|reserviert|ausverkauft|angeschlossen|eingeschaltet|ausgeschaltet|gebucht|bezahlt|erledigt|kaputtgegangen|verwitwet|gestrichen|abgesagt|storniert)$/i.test(h.f) && !auxL.some(a => a.l === "haben")) C.stative = h;
        else if (perf && auxL.some(a => a.l === "sein") && !auxL.some(a => a.l === "haben")) { const R = await deVerbAux(env, C, h); if (R === "h") { C.stative = h } }
        if (perf) tense = "past";
        if (fut) tense = "fut";
        if (/^geboren$/i.test(h.f) && auxL.some(a => /^(sein|werden)$/.test(a.l))) { C.born = h; pass = false; perf = true; fut = false; tense = "past"; C.stative = null }
        if (ks.some(k => k.rel === "mark" && /^(damit)$/i.test(k.f)) && has("nsubj").length) { tense = "past"; C.chtoby = h }
        if (C.stative === h) { isPred = true; perf = false; tense = (await pastForm(env, C, fin || h)) && fin ? "past" : "pres"; if (fin && /^(ist|bin|bist|sind|seid)$/.test(lo(fin.f))) tense = "pres"; h._adjP = 1 }
      } else {
        for (const a of auxL) { if (a.w.xp === "MD" || /^(can|could|must|should|will|would|may|might|shall)$/.test(a.l)) modal = a; if (a.w.rel === "aux:pass") pass = true;
          if (/^(have|has|had)$/.test(lo(a.w.f)) && /VBN$/.test(h.xp)) perf = true }
        if (modal && (/^(will|shall)$/.test(lo(modal.w.f)) || modal.l === "will")) { fut = true; modal = null }
        if (modal && /^('ll)$/.test(lo(modal.w.f))) { fut = true; modal = null }
        if (modal && lo(modal.w.f) === "would") { cond = true; modal = null }
        const gt = aux.find(a => lo(a.f) === "going") || null;
        if (fin && /^(VBD)$/.test(fin.xp)) tense = "past";
        if (perf) tense = "past";
        if (/^born$/i.test(h.f) && pass) { C.born = h; pass = false; tense = "past" }
        if (perf && fin && /^(have|has|'ve|'s)$/i.test(fin.f) && !/^(been)$/i.test(h.f) && ks.some(k => /^obl/.test(k.rel) && kids(W, k.i).some(x => x.rel === "case" && (/^since$/i.test(x.f) || /^for$/i.test(x.f) && TIMEN.test(lo(k.f).replace(/s$/, "")))))) { perf = false; tense = "pres"; C.since = h }   // «have lived here since 2015» → «живём с 2015 года»
        if (fut) tense = "fut";
        if (pass && !ks.some(k => kids(W, k.i).some(x => x.rel === "case" && lo(x.f) === "by")) && auxL.some(a => a.l === "be" || /^(is|are|am|was|were|'s|'re)$/i.test(a.w.f)) && !auxL.some(a => /^(being|been)$/i.test(a.w.f))) {
          const A = await ruWord(env, C, h, "A"); if (A && A.pos === "A" && /(нный|тый)$/.test(A.l)) { C.stative = h; pass = false; isPred = true; h._adjP = 1 } }
        if (h.xp === "VB" && !fin && !aux.length && (h.i === C.first || W.filter(x => x.i < h.i).every(x => x.up === "PUNCT" || x.rel === "discourse" || x.rel === "vocative" || /^please$/i.test(x.f))) && !has("nsubj").length) imp = true;
        if (h.xp === "VB" && aux.some(a => lo(a.f) === "do" && a.i === C.first) && !has("nsubj").length) imp = true;
        if (/^(let)$/.test(lo(h.f)) && h.i === C.first) imp = true;
        if (/^(let)$/.test(lo(h.f)) && ks.some(k => k.rel === "obj" && /^('s|us)$/i.test(k.f))) { const x = ks.find(k => k.rel === "xcomp"); if (x) { const sub = await clause(env, C, x, { lets: 1, inh: { sPer: 1, sNum: "plur", sG: "masc", sP: "мы" } }); return { text: "давай " + sub.text, comma: 1 } } }
      }
      // отрицание
      const negW = ks.find(k => (k.rel === "advmod" || k.rel === "neg") && (tl === "de" ? lo(k.f) === "nicht" : /^(not|n't|never)$/.test(lo(k.f))));
      let neg = !!negW; const never = negW && lo(negW.f) === "never";
      // «kein Geld mehr», «nicht mehr» → «больше нет / больше не»
      const moreW = ks.find(k => k.rel === "advmod" && (tl === "de" ? /^mehr$/i.test(k.f) : /^(anymore|longer)$/i.test(k.f)) && (negW || ks.some(o => hasKein(W, o, tl)) || tl === "en" && ks.some(x => /^(not|n't|no)$/i.test(x.f)))) || (negW && kids(W, negW.i).find(x => /^mehr$/i.test(x.f)));
      if (moreW) C.done.add(moreW.i);
      // «nicht einmal», «not even» → «даже не»
      const evenW = negW && W.find(x => (tl === "de" ? /^einmal$/i.test(x.f) && x.i === negW.i + 1 : /^even$/i.test(x.f) && Math.abs(x.i - negW.i) === 1)); if (evenW) C.done.add(evenW.i);
      // подлежащее
      const subj = has("nsubj")[0] || has("expl").find(x => x.rel === "expl" && false) || null;
      let sP = null, sNum = "sing", sPer = 3, sG = "masc", sText = "", man = false, sAnimI = null;
      if (isPred && (h.up === "ADJ" || h.up === "ADV") && ks.find(k => /^(mir|dir|ihm|uns|euch|ihnen)$/.test(lo(k.f)) && (/^nsubj/.test(k.rel) || /^(obl|iobj|obj)/.test(k.rel))) && !ks.some(k => /^nsubj/.test(k.rel) && !/^(es|mir|dir|ihm|uns|euch|ihnen)$/i.test(k.f))) { const d = ks.find(k => /^(mir|dir|ihm|uns|euch|ihnen)$/.test(lo(k.f))); cl.dat = d; }
      if (subj && cl.dat === subj) { /* «Mir ist kalt»: не подлежащее */ }
      if (subj && cl.dat !== subj) {
        const sf = lo(subj.f);
        if (tl === "de" && sf === "man") man = true;
        if (tl === "en" && sf === "one" && subj.up === "PRON") man = true;
        if (subj.up === "PRON" || (tl === "en" && subj.up === "DET" && EN.pron[sf])) {
          let p = (tl === "de" ? DE.pron : EN.pron)[sf];
          if (tl === "de" && sf === "sie") { const pl = fin && (/^(sind|haben|waren|hatten|können|müssen|werden|wollen|möchten|dürfen|sollen|wurden|konnten|mussten|wollten|möchten)$/.test(lo(fin.f)) || /(en|n)$/.test(lo(fin.f)) && !/^(ist|hat|war|kann|muss|will|darf|soll|wird|mag)$/.test(lo(fin.f)));
            p = subj.f === "Sie" && (pl || !fin) ? (C.they ? "они" : "Вы") : pl ? "они" : "она" }
          if (tl === "de" && sf === "ihr") p = "вы";
          if (tl === "de" && subj.xp === "PDS" && /^(der|die|das|dem|den)$/.test(sf)) { const a = await anaph(env, C, subj); p = a || (sf === "das" ? "это" : sf === "der" ? "он" : subj.ft.Number === "Plur" || fin && /^(sind|haben|waren|hatten)$/i.test(fin.f) ? "они" : "она") }
          if (/^(er|sie|es|it)$/.test(sf) && !(isPred && /^(NOUN|PROPN|PRON)$/.test(h.up)) && !(sf === "sie" && /^(они|Вы)$/.test(p || "")) && !(/^(es|it)$/.test(sf) && !(isPred || /^(haben|have)$/.test(vlem0)))) { const a = await anaph(env, C, subj); if (a) { p = a; cl.anaphP = a } }
          if (tl === "en" && sf === "you") p = C.youPl ? "вы" : "ты";
          if (p && C.q && /^(что-то|кто-то)$/.test(p)) C.nibud = 1;
          if (p && PERS[p]) { sP = p; [sPer, sNum, sG] = [PERS[p][0], PERS[p][1], PERS[p][2] || "masc"] }
          if (/^PREL/.test(subj.xp) || tl === "en" && /^(who|that|which)$/.test(sf) && opt.rel) { const R = C.relHead; if (R) { sPer = 3; sNum = R.num; sG = R.I.g || "masc"; sP = "который" } }
          if (p === "это" && tl === "de" && /^(sind|waren)$/.test(lo((fin || {}).f || ""))) { sNum = "plur" }
        } else {
          sAnimI = subj;
          sNum = (await nNum(env, C, subj)) === "plur" || kids(W, subj.i).some(k => k.rel === "conj") ? "plur" : "sing";
          if (kids(W, subj.i).some(k => k.rel === "conj")) { const cj = [subj, ...kids(W, subj.i).filter(k => k.rel === "conj")].map(x => lo(x.f)); if (cj.some(x => /^(ich|i)$/.test(x))) { sPer = 1; sP = "мы" } else if (cj.some(x => /^(du)$/.test(x))) { sPer = 2; sP = "вы" } }
          const I = subj.up === "PROPN" ? await nameInfo(env, C, subj) : await ruWord(env, C, subj, "N"); if (I) { sG = I.g || "masc"; if (I.pl) sNum = "plur" }
          if (subj.up === "PROPN" && I && I.translit) sG = /a$/.test(lo(subj.f)) ? "femn" : "masc";
          if (kids(W, subj.i).some(x => /^(det|amod)$/.test(x.rel) && /^(viel|viele|vielen|wenige|einige|mehrere|many|several|few)$/i.test(x.f) || x._wq) && !(kids(W, subj.i).some(x => /^(viele|many)$/i.test(x.f) && !W.some(y => y.i === x.i - 1 && /^(sehr|so|zu|wie|very|so|too|how)$/i.test(y.f))) && !W.some(x => x._esInv) && subj.i > subj.h && sAnimI && (await ruWord(env, C, subj, "N") || {}).anim)) { sNum = "sing"; sG = "neut" }
        }
        cl.subjP = sP;
      }
      if (tl === "de" && !subj && h.ft.Person === "2" && fin && /st$/.test(lo(fin.f))) { sP = "ты"; sPer = 2 }
      if (opt.inh && opt.inh.tense === "past" && tl === "de" && /^VVPP$/.test(h.xp) && !aux.length) tense = "past";
      if (!subj && opt.inh) { sPer = opt.inh.sPer; sNum = opt.inh.sNum; sG = opt.inh.sG; sP = opt.inh.sP; if (opt.inh.imp && !fin) imp = true; cl.subjP = sP }
      if (opt.lets) { tense = "fut"; opt.inf = false }
      if (imp && tl === "de") { const c = await deCells(env, C, fin || h); if (c.includes("imp.p") && !c.includes("imp.s")) h._impP = 1 }
      if (imp) { const iv = fin || h; sPer = 2; sNum = subj && (subj.f === "Sie" || lo(subj.f) === "ihr") || (tl === "de" && /(t|en)$/.test(lo(iv.f)) && !/^(sei|komm)/i.test(iv.f) && !/st$/.test(lo(iv.f)) && (iv.xp !== "VVIMP" || /[^aeiou]t$/.test(lo(iv.f)) && iv.ft.Number === "Plur" || /^(lest|kommt|macht|geht|seid|nehmt|gebt|schaut|hört|schreibt|sagt|esst|trinkt)$/i.test(iv.f))) ? "plur" : "sing"; if (tl === "de" && fin && /^(lass|lasst|lassen)$/i.test(fin.f)) sNum = "plur";
        if (h._impP) sNum = "plur";
        cl.subjP = sNum === "plur" ? (subj && subj.f === "Sie" || C.polite ? "Вы" : "вы") : "ты" }
      if (tl === "en" && imp) sNum = C.youPl ? "plur" : "sing";
      cl.sPer = sPer; cl.sNum = sNum; cl.sG = sG;
      if (isPred && (h.up === "ADJ" || h.up === "ADV") && ks.some(k => /^expl/.test(k.rel) && /^(es|it)$/i.test(k.f))) cl.impers = 1;
      // составные части (в порядке исходного предложения)
      const parts = [];            // {i, role, t}
      const objs = [];
      let cas0 = "acc";
      // gern → любить
      const gern = tl === "de" ? ks.find(k => k.rel === "advmod" && /^(gern|gerne)$/.test(lo(k.f))) : null;
      // глагол (лексема)
      let VL = null, special = null;
      const vlem = mainLem || "";
      if (!isPred) {
        if (tl === "de" && /^(haben|hat|habe)$/.test(vlem) && !perf && !has("obj").some(o => own(VO.de, "haben|" + o.f) && VO.de["haben|" + o.f])) special = "have";
        if (tl === "en" && vlem === "have" && !aux.some(a => /^(to)$/.test(lo(a.f))) && !kids(W, h.i).some(k => k.rel === "xcomp") && !has("obj").some(o => /^(breakfast|lunch|dinner|shower)$/i.test(o.f))) special = "have";
        if (tl === "de" && vlem === "geben" && ks.some(k => k.rel === "expl" || (k.rel === "nsubj" && lo(k.f) === "es"))) special = "exist";
        if (tl === "de" && /^(heißen)$/.test(vlem)) special = "name";
        if (tl === "en" && /^(call)$/.test(vlem) && pass && !has("obl").length) { special = "name"; pass = false }
        if (tl === "de" && /^(brauchen|benötigen)$/.test(vlem) && has("obj").length) special = "need";
        if (tl === "en" && /^(need)$/.test(vlem) && has("obj").length) special = "need";
        if (tl === "en" && /^(like)$/.test(vlem) && has("obj").length && !has("xcomp").length) special = "like";
        if (tl === "de" && /^(gefallen|schmecken)$/.test(vlem)) special = "like0";
        if (tl === "de" && vlem === "schmecken" && !ks.some(k => /^(mir|dir|ihm|ihr|uns|euch|ihnen|Ihnen)$/.test(k.f)) && ks.some(k => /^(gut|lecker|super|toll|prima|schlecht|nicht)$/i.test(k.f))) special = "tasty";
        if (tl === "de" && /^(mögen)$/.test(vlem) && !/^möcht/i.test(h.f) && has("obj").length) special = "like";
        if (special === "have") { const o = has("obj")[0]; const ol = o ? lo(((await srcLex(env, C, o)) || {}).lem || o.f) : ""; if (/^(hunger|durst|angst|recht|glück|lust|fieber|kopfschmerzen|bauchschmerzen|schmerzen|hungry|thirsty)$/.test(ol)) special = "have:" + ol;
          if (tl === "de" && gern && /^(hätte|hätten|hättest)$/i.test((fin || h).f)) special = "wish" }
        if (tl === "de" && /^(stimmen)$/.test(vlem) && !has("obj").length) special = "true";
        if (tl === "de" && /^(haben)$/.test(vlem) && /^(geschlossen|geöffnet|offen|zu|auf)$/i.test(h.f) || tl === "de" && /^(geschlossen|geöffnet)$/i.test(h.f) && auxL.some(a => a.l === "haben") && !has("obj").length) { C.stative = h; isPred = true; perf = false; tense = "pres"; h._adjP = 1; h.up = "ADJ" }
        if (tl === "de" && /^(tun)$/.test(vlem) && ks.some(k => /^(leid|weh)$/i.test(k.f))) special = ks.some(k => /^leid$/i.test(k.f)) ? "sorry" : "hurt";
        if (tl === "en" && vlem === "hurt" && !has("obj").some(o => !/^(lot|bit)$/i.test(o.f)) && has("nsubj").some(k => k.up === "NOUN")) special = "hurt";
        if (/^(regnen|schneien|rain|snow)$/.test(vlem)) special = "weather";
        if (tl === "de" && vlem === "gehen" && ks.some(k => /^nsubj/.test(k.rel) && lo(k.f) === "es")) special = "geht";
        if (tl === "de" && vlem === "gehen" && !ks.some(k => /^obl/.test(k.rel) || k.rel === "compound:prt") && ks.some(k => /^nsubj/.test(k.rel) && /^(internet|handy|telefon|computer|drucker|wlan|heizung|licht|fernseher|laptop|tablet|router|aufzug|lift|kühlschrank|uhr|app|automat|kasse|karte|maschine|waschmaschine|tür)$/i.test(k.f))) C.works = h;
        if (tl === "de" && /^(werden)$/.test(vlem) && !aux.length) special = "become";
        if (ks.some(k => (k.rel === "expl:pv" || /^(obj|expl)/.test(k.rel) && k.xp === "PRF") || tl === "de" && k.rel === "obj" && /^(mich|dich|uns|euch)$/.test(k.f) && reflOf(sP, k.f))) C.reflW = h;
        VL = /^möcht/i.test(h.f) ? await ruInfo(env, "хотеть", "V") : C.works === h ? await ruInfo(env, "работать", "V") : await ruWord(env, C, h, "V", h._lexP || null);
        if (C.reflW === h && VL && VL.pos === "V" && !/(ся|сь)$/.test(VL.l)) { const R2 = await ruInfo(env, VL.l + (/[аеиоуыэюя]$/.test(VL.l) ? "сь" : "ся"), "V"); const R3 = R2.pos === "V" ? R2 : await ruInfo(env, VL.l + "ся", "V"); if (R3.pos === "V" && !R3.unk && !R3.guess) VL = Object.assign({}, R3, { perf: VL.perf ? VL.perf + "ся" : undefined }) }
        if (tl === "de" && /^(können)$/.test(vlem) && has("obj").length && !aux.length) VL = await ruInfo(env, "знать", "V");
        if (/^(scheinen|shine)$/.test(vlem) && has("nsubj").some(k => /^(sonne|sun|mond|moon)$/i.test(k.f))) VL = await ruInfo(env, "светить", "V");
        if (tl === "de" && /^(lieber)$/i.test((ks.find(k => k.rel === "advmod" && /^lieber$/i.test(k.f)) || {}).f || "")) C.lieber = h;
        if (imp && /kommen$/.test(vlem) && ks.some(k => /^(her|hierher|herein|rein)$/i.test(k.f) || prt && /^(her|herein)$/i.test(prt.f))) { VL = await ruInfo(env, "идти", "V"); C.here = h }
        if (tl === "en" && /^(have|has|had)$/i.test(h.f) && ks.some(k => k.rel === "xcomp" && kids(W, k.i).some(x => x.rel === "mark" && lo(x.f) === "to"))) C.haveTo = h;
        if (tl === "de" && /^(kommen)$/.test(vlem) && ks.some(k => /^spät$/i.test(k.f) || kids(W, k.i).some(x => /^spät$/i.test(x.f)) && /^zu$/i.test(k.f))) { VL = await ruInfo(env, "опаздывать", "V"); C.late = h }
        // глагол + дополнение (VO): Sport machen → заниматься спортом, Film sehen → смотреть фильм
        if (VL && !special) for (const o of ks.filter(k => /^(obj|obl)/.test(k.rel))) { const L = await srcLex(env, C, o); const ol = L ? L.lem : o.f; const cs = kids(W, o.i).find(x => x.rel === "case");
          const key = vlem + "|" + (cs ? lo(cs.f) : ol), key2 = vlem + "|" + lo(ol), x = own(VO[tl], key) ? VO[tl][key] : own(VO[tl], key2) && !cs ? VO[tl][key2] : null;
          if (!x) continue; const R2 = await ruInfo(env, x[0], "V"); if (R2.pos !== "V") continue; VL = Object.assign({}, R2, { perf: PERF[x[0]] }); C.vo = { k: o, cas: x[1], prep: x[2] || "" }; break }
        if (VL && tl === "de" && /^kommen$/.test(vlem) && subj && ks.some(k => /^obl/.test(k.rel) && /^(haus|zimmer|gebäude|laden|geschäft|büro|supermarkt|bad|badezimmer|küche|bus|zug|auto|taxi|kino|wasser)$/i.test(k.f) && kids(W, k.i).some(x => x.rel === "case" && /^aus$/i.test(x.f)))) VL = await ruInfo(env, "выходить", "V");
        if (VL && tl === "en" && /^look$/.test(vlem) && ks.some(k => k.rel === "xcomp" && k.up === "ADJ")) VL = await ruInfo(env, "выглядеть", "V");
        if (VL && tl === "de" && /^kommen$/.test(vlem) && subj && subj.up === "NOUN" && (ks.some(k => /^(woher)$/i.test(k.f)) || ks.some(k => /^obl/.test(k.rel) && kids(W, k.i).some(x => x.rel === "case" && /^aus$/i.test(x.f)) && !COUNTRY[k.f] && k.up !== "PROPN"))) { const SI = await ruWord(env, C, subj, "N"); if (SI && !SI.anim) VL = await ruInfo(env, "происходить", "V") }
        if (VL && VL.l === "учить" && !has("obj").some(o => !TIMEN.test(o.f)) && !has("ccomp").length && !has("xcomp").length) VL = await ruInfo(env, "учиться", "V");
        if (VL && VL.l === "встречать" && !has("obj").some(o => !(TIMEN.test(o.f) || DAYRE.test(o.f))) && C.reflW !== h) { const R2 = await ruInfo(env, "встречаться", "V"); if (R2.pos === "V") VL = Object.assign({}, R2, { perf: "встретиться" }) }
        if (/^(finden|find)$/.test(vlem) && has("obj").length && ks.some(k => /^(advmod|xcomp)$/.test(k.rel) && k.up === "ADJ")) { VL = await ruInfo(env, "считать", "V"); C.findAdj = h }
        if (tl === "de" && /^(nehmen)$/.test(vlem) && has("obj").some(o => /^(bus|zug|taxi|u-bahn|s-bahn|straßenbahn|bahn|fahrrad|auto|flugzeug|tram)$/i.test(o.f))) { VL = await ruInfo(env, "ехать", "V"); C.takeBus = h }
        if (C.born === h) VL = await ruInfo(env, "родиться", "V");
        if (tl === "de" && /^(umziehen|anziehen|ausziehen)$/.test(vlem) && C.reflW === h && !has("obj").some(o => !/^(mich|dich|sich|uns|euch)$/i.test(o.f))) VL = Object.assign({}, await ruInfo(env, vlem === "umziehen" ? "переодеваться" : vlem === "anziehen" ? "одеваться" : "раздеваться", "V"), { perf: vlem === "umziehen" ? "переодеться" : vlem === "anziehen" ? "одеться" : "раздеться" });
        if (tl === "en" && vlem === "get" && has("obj").some(o => FOODRE.test(o.f))) VL = Object.assign({}, await ruInfo(env, "брать", "V"), { perf: "взять" });
        if (VL && VL.pos !== "V") { const V2 = await ruInfo(env, VL.l, "V"); if (V2 && V2.pos === "V") VL = V2 }
      }
      if (tl === "en" && special === null && !isPred && h.i && lo(h.f) === "there") special = null;
      // there is / are
      const thereE = tl === "en" && ks.find(k => k.rel === "expl" && lo(k.f) === "there");
      if (thereE) special = "exist";
      if (/^(need|like|like0)$/.test(special || "")) cl.noSvoj = 1;
      // зависимые
      for (const k of ks) {
        const r = k.rel, r0 = r.split(":")[0];
        if (k === prt && !h._lexP && /^(zusammen|zurück|weg|weiter|mit|vorbei|hin|her|los|fest|nach|vor|wieder|heim|together|back|away|out|up|down|off|on|over)$/i.test(k.f) && !(tl === "en" && mainLem)) { const A = await ruWord(env, C, k, "D"); if (A && A.l) parts.push({ i: k.i, role: "D", t: A.l }); continue }
        if (k === negW || k === prt || k === cop || /^aux/.test(r) || r === "punct" || r === "fixed" || k === gern) continue;
        if (isPred && /^(NOUN|PROPN|PRON|ADJ|NUM)$/.test(h.up) && /^(acl|amod|det|nmod|nummod|appos|flat|compound|case)$/.test(r0) && !(r0 === "nmod" && false)) continue;
        if (/^nsubj/.test(r) && kids(W, k.i).some(x => x.rel === "case" && /^(als|than|wie|as)$/i.test(x.f))) { parts.push({ i: k.i, role: "A", t: await pp(env, C, k) }); continue }
        if (cl.dat === k) { parts.push({ i: k.i, role: "I", t: pronForm(k.f === "Ihnen" && k.i !== C.first ? "Вы" : DE.pron[lo(k.f)] || "он", "dat") }); continue }
        if (r0 === "advmod" && /^(später|früher|danach|vorher|later|earlier|ago)$/i.test(k.f)) { const t = ks.find(x => x.i === k.i - 1 && /^(obl|nmod|obj)/.test(x.rel) && TIMEN.test(x.f.replace(/n$/, "").replace(/s$/, "")) || x.i === k.i - 1 && /^(Minuten|Stunden|Tage|Wochen|Monate|Jahre|minutes|hours|days|weeks|months|years)$/i.test(x.f));
          if (t) { C.done.add(t.i); const q = await np(env, C, t, "acc"); parts.push({ i: t.i, role: "D", t: /^(später|danach|later)$/i.test(k.f) ? "через " + q : q + " назад" }); continue } }
        if (C.done.has(k.i)) continue;
        if (k._datPoss) { parts.push({ i: k.i, role: "D", t: "у " + pronForm(DE.pron[lo(k.f)] || "я", "gen", true) }); continue }
        if (k.up === "NUM" && /^(1[89]\d\d|20\d\d)$/.test(k.f) && !kids(W, k.i).length && /^(obl|nummod|obj|advmod)$/.test(r0) && !isPred) { parts.push({ i: k.i, role: "D", t: "в " + k.f + " году" }); continue }   // «1990 geboren» → «в 1990 году»
        if (isPred && (h.ft.Degree === "Cmp" || /^(JJR)$/.test(h.xp) || C.cmp || tl === "de" && h.up === "ADJ" && /[^e]er$/i.test(h.f)) && /^(obl|nmod|obj|advmod)/.test(r) && k.up === "NOUN" && k.i < h.i && !kids(W, k.i).some(x => x.rel === "case") && kids(W, k.i).some(x => x.rel === "nummod")) continue;
        if (/^(obl|nmod|obj)/.test(r0) && k.up !== "PRON" && ks.some(x => x.i === k.i + 1 && /^(später|früher|danach|vorher|later|earlier|ago)$/i.test(x.f))) continue;
        if (r0 === "nsubj") { if (man || (sP === "это" && special === "exist")) continue;
          if (isPred && tl === "de" && lo(k.f) === "es" && (h.up === "ADJ" || h.up === "ADV") && (IMPADJ.test(h.f) || cl.dat || h.up === "ADV" && !/ADJD/.test(h.xp) || h.ft.Degree === "Cmp" || /^(billiger|teurer|schneller|einfacher|leichter|besser|schlechter|später|früher|wärmer|kälter|lauter|leiser|ruhiger|schöner|günstiger)$/i.test(h.f))) { cl.impers = 1; continue }
          if (isPred && tl === "en" && lo(k.f) === "it" && (h.up === "ADJ") && IMPADJ.test(h.f)) { cl.impers = 1; continue }
          if (special === "name") { parts.push({ i: k.i, role: "S", t: k.up === "PRON" ? pronForm(sP || "он", "acc") : await np(env, C, k, "acc") }); continue }
          if (special === "have") { let t = k.up === "PRON" ? "у " + pronForm(sP || "он", "gen", true) : "у " + await np(env, C, k, "gen", { prep: "у" }); if (C.q) t = t.replace(/-то$/, "-нибудь"); parts.push({ i: k.i, role: "S", t }); continue }
          if (special === "need") { parts.push({ i: k.i, role: "S", t: k.up === "PRON" && !kids(W, k.i).some(x => /^nmod/.test(x.rel)) ? pronForm(sP || "он", "dat") : await np(env, C, k, "dat") }); continue }
          if (special === "like") { parts.push({ i: k.i, role: "S", t: k.up === "PRON" ? pronForm(sP || "он", "dat") : await np(env, C, k, "dat") }); continue }
          if (special === "exist" && (lo(k.f) === "es")) continue;
          if (pass && r === "nsubj:pass" && !(tl === "de" && !auxL.some(a => a.l === "werden"))) { objs.push(k); parts.push({ i: k.i, role: "O", t: await np(env, C, k, "acc"), pass: 1 }); continue }
          if (imp && !(tl === "de" && k.f === "Sie" && false)) continue;
          parts.push({ i: k.i, role: "S", t: await np(env, C, k, "nom", { subj: 1 }), rel: isRelW(k, tl) }); continue }
        if (r0 === "expl") continue;
        if (tl === "de" && (r === "obj" || r === "iobj" || r0 === "obl" && !kids(W, k.i).some(x => x.rel === "case")) && /^(mir|dir|ihm|ihnen|Ihnen|euch|uns)$/.test(k.f) && (k.ft.Case === "Dat" || /^(mir|dir|ihm|ihnen|Ihnen)$/.test(k.f))) { if (/^(mir|dir|uns|euch)$/.test(k.f) && reflOf(sP, k.f)) { C.refl = 1; continue } parts.push({ i: k.i, role: "I", t: await np(env, C, k, "dat") }); continue }
        if (tl === "de" && (r === "obj" || r0 === "expl") && /^PRF$/.test(k.xp) || tl === "de" && r === "obj" && /^(mich|dich|uns|euch)$/.test(k.f) && reflOf(sP, k.f)) { C.refl = 1; continue }
        if (C.findAdj === h && /^(advmod|xcomp)$/.test(r) && k.up === "ADJ") { const o = has("obj")[0]; const og = o ? await objGender(env, C, o) : { g: "neut", num: "sing" }; const A = await ruWord(env, C, k, "A");
          if (A && A.pos === "A") { parts.push({ i: k.i, role: "A", t: (await advDeps(env, C, k) + " " + await adjForm(env, A.l, { cas: "ins", g: o && /^(das|es|it|this|that)$/i.test(o.f) ? "neut" : og.g, num: og.num })).trim() }); continue } }
        if (C.takeBus === h && r === "obj") { const I = await ruWord(env, C, k, "N"); if (I) { parts.push({ i: k.i, role: "A", t: "на " + await nounForm(env, I, "loc", "sing") }); continue } }
        if (C.vo && C.vo.k === k) { if (C.vo.cas) parts.push({ i: k.i, role: "O", t: (C.vo.prep ? C.vo.prep + " " : "") + await np(env, C, k, C.vo.cas, { prep: C.vo.prep }) }); continue }
        if ((r === "obj" || r === "dobj") && tl === "de" && /^(kein|keine|keinen|keins|keines)$/i.test(k.f) && /^(PIS|PIAT)$/.test(k.xp) && !kids(W, k.i).length) { neg = true; if (special !== "have") parts.push({ i: k.i, role: "O", t: "ни одного" }); continue }
        if ((r === "obj" || r === "dobj") && TIMEN.test(k.f) && kids(W, k.i).some(x => /^(jed|letzt|nächst|dies|ganz|every|last|next|this|all)/i.test(x.f))) { parts.push({ i: k.i, role: "D", t: await timeNP(env, C, k) }); continue }
        if (r === "obj" || r === "dobj") { objs.push(k);
          let c = "acc";
          if (special === "have" || special === "exist" || special === "need") c = (neg || C.negNP && false || hasKein(W, k, tl)) && special !== "need" ? "gen" : "nom";
          if (special === "like") c = "nom";
          if (special === "name") { parts.push({ i: k.i, role: "O", t: (await nameInfo(env, C, k)).form || k.f }); continue }
          if (neg && !special && VL && VL.l === "иметь") c = "gen";
          if (VL && GOVV[VL.l]) c = GOVV[VL.l];
          if (tl === "de" && c === "acc" && (k.ft.Case === "Dat" || kids(W, k.i).some(x => x.rel === "det" && /^(dem|einem|meinem|deinem|seinem|ihrem|unserem|eurem|diesem|keinem)$/i.test(x.f))) && !special) { parts.push({ i: k.i, role: "I", t: await np(env, C, k, "dat") }); continue }
          if (VL && /^(говорить|разговаривать)$/.test(VL.l) && /^(deutsch|englisch|russisch|ukrainisch|französisch|spanisch|italienisch|polnisch|türkisch|arabisch|chinesisch|japanisch|german|english|russian|ukrainian|french|spanish|italian|polish|turkish|arabic|chinese|japanese)$/i.test(k.f)) { const pre = []; for (const x of kids(W, k.i).filter(x => x.rel === "advmod")) { const t = await adverb(env, C, x); if (t) pre.push(t) } let t = LANGADV[lo(k.f)];
            for (const c of kids(W, k.i).filter(x => x.rel === "conj" && LANGADV[lo(x.f)])) { const cc = kids(W, c.i).find(x => x.rel === "cc"); t += (cc ? " " + ccWord(cc, tl) + " " : ", ") + LANGADV[lo(c.f)]; C.done.add(c.i) }
            parts.push({ i: k.i, role: "O", t: (pre.length ? pre.join(" ") + " " : "") + t }); continue }
          if (VL && /^(говорить|разговаривать)$/.test(VL.l) && /^(sprache|sprachen|language|languages)$/i.test(k.f)) { parts.push({ i: k.i, role: "O", t: "на " + await np(env, C, k, "loc") }); continue }
          if (VL && /^(играть|сыграть)$/.test(VL.l)) { const I = await ruWord(env, C, k, "N"); const rl = I ? N(I.l) : ""; if (SPORT.has(rl)) { parts.push({ i: k.i, role: "O", t: "в " + await np(env, C, k, "acc") }); continue } if (INSTR.has(rl)) { parts.push({ i: k.i, role: "O", t: "на " + await np(env, C, k, "loc") }); continue } }
          if (TIMEN.test(k.f) && kids(W, k.i).some(x => /^(jed|letzt|nächst|dies|ganz|every|last|next|this|all)/i.test(x.f) || DAYRE.test(x.f)) || DAYRE.test(k.f)) { parts.push({ i: k.i, role: "D", t: await timeNP(env, C, k) }); continue }
          parts.push({ i: k.i, role: "O", t: await np(env, C, k, c, { negGen: special === "have" || special === "exist" }) }); continue }
        if (r === "iobj" || (r0 === "obj" && k.ft.Case === "Dat")) { parts.push({ i: k.i, role: "I", t: await np(env, C, k, "dat") }); continue }
        if (r0 === "obl" || r0 === "nmod") {
          if (tl === "de" && /^(PROAV|PAV)$/.test(k.xp) && own(PAVM, lo(k.f))) { const v = lo(k.f) === "dabei" && /^(haben|hat|hast|habe|hatte|hatten)$/i.test(h.f) ? "с собой" : PAVM[lo(k.f)]; parts.push({ i: k.i, role: "A", t: v }); continue }
          if (tl === "de" && /^(PROAV|PAV)$/.test(k.xp)) { const A = await ruWord(env, C, k, "D"); parts.push({ i: k.i, role: "A", t: A && A.l || "" }); continue }
          const hasCase = kids(W, k.i).some(x => x.rel === "case");
          if (!hasCase && (k.ft.Case === "Acc" || tl === "en" && /^NN/.test(k.xp) || TIMEN.test(k.f) || DAYRE.test(k.f))) { parts.push({ i: k.i, role: TIMEN.test(k.f) ? "D" : "T", t: await timeNP(env, C, k) }); continue }
          if (!hasCase && k.ft.Case === "Dat") { parts.push({ i: k.i, role: "I", t: await np(env, C, k, "dat") }); continue }
          parts.push({ i: k.i, role: "A", t: await pp(env, C, k) }); continue }
        if (C.late === h && (/^(spät|zu)$/i.test(k.f))) { for (const x of kids(W, k.i).filter(x => x.rel === "advmod" && !/^(zu|so|sehr)$/i.test(x.f))) { const t = await adverb(env, C, x); if (t) parts.push({ i: x.i, role: "D", t }) } continue }
        if (C.lieber === h && /^lieber$/i.test(k.f)) continue;
        if (isPred && (h.up === "ADJ") && r0 === "advmod" && k.i === h.i - 1 && /^(sehr|so|zu|ganz|ziemlich|etwas|total|echt|richtig|wirklich|besonders|extrem|schön|very|so|too|quite|rather|really|pretty|extremely)$/i.test(k.f)) continue;
        if (k.i === C.first && INTJ.test(k.f) && r0 !== "nsubj" && r0 !== "obj" && ks.length > 1) { const t = await adverb(env, C, Object.assign({}, k, { rel: "discourse" })); if (t) { parts.push({ i: k.i, role: "M", t }); continue } }
        if (r0 === "advmod" && /^(aber|jedoch|but|however)$/i.test(k.f) && k.i !== C.first) { parts.push({ i: k.i, role: "C", t: "но" }); continue }
        if (r0 === "advmod" || r0 === "discourse") { const t = await adverb(env, C, k); if (t !== null) parts.push({ i: k.i, role: k.up === "ADV" || k.up === "PART" || k.up === "ADJ" ? "D" : "A", t }); continue }
        if (r0 === "mark") { parts.push({ i: k.i, role: "M", t: await markWord(env, C, k, h) }); continue }
        if (r0 === "cc") { parts.push({ i: k.i, role: "C", t: ccWord(k, tl) }); continue }
        if (r0 === "xcomp" || r0 === "ccomp" || r0 === "csubj") {
          if ((r0 === "xcomp" || r0 === "advmod" && k.xp === "ADJD" && prt && /^aus$/i.test(prt.f)) && k.up === "ADJ" && /^(look|looks|looked|seem|seems|seemed|appear|appears|aussehen|scheinen|wirken|sehen|siehst|sieht|sehe|seht|sah|scheint|wirkt)$/i.test(h.f) && !kids(W, k.i).some(x => x.rel === "cop" || x.rel === "mark")) {
            const g = sP === "Вы" ? "masc" : sG, num = sP === "Вы" ? "plur" : sNum; const L = []; for (const x of [k, ...kids(W, k.i).filter(x => x.rel === "conj" && x.up === "ADJ")]) { const A = await ruWord(env, C, x, "A"); if (!A || A.pos !== "A") continue; const cc = kids(W, x.i).find(y => y.rel === "cc"); L.push((x !== k ? (cc ? ccWord(cc, tl) : ",") + " " : "") + await adjForm(env, A.l, { cas: "ins", g, num })) }
            if (L.length) { parts.push({ i: k.i, role: "A", t: L.join(" ").replace(/ ,/g, ",") }); continue } }
          if (r0 === "xcomp" && (k.up === "ADJ" || k.up === "NOUN") && !kids(W, k.i).some(x => x.rel === "cop" || x.rel === "mark")) { const A = await ruWord(env, C, k, k.up === "ADJ" ? "D" : "N"); parts.push({ i: k.i, role: "A", t: A ? (A.pos === "N" ? await nounForm(env, A, "ins", "sing") : A.l) : k.f }); continue }
          const sub = await clause(env, C, k, { inf: r0 === "xcomp" }); if (sub) parts.push({ i: k.i, role: r0 === "xcomp" ? "X" : "Z", t: sub.text, comma: sub.comma }); continue }
        if (r0 === "parataxis" && /^(NOUN|PROPN)$/.test(k.up) && !kids(W, k.i).some(x => /^(cop|nsubj|aux|case)/.test(x.rel))) { const pc = W.find(x => x.i === k.i - 1); const sep = pc && /^[:–—-]$/.test(pc.f) ? ": " : pc && pc.f === "," ? ", " : ""; parts.push({ i: k.i, role: sep ? "A" : "O", t: sep + await np(env, C, k, "acc") }); continue }
        if (r0 === "advcl" || r0 === "acl" || r0 === "parataxis") { const sub = await clause(env, C, k, {}); if (sub) parts.push({ i: k.i, role: "Z", t: sub.text, comma: 1 }); continue }
        if (r0 === "conj") { const sub = k.up === "VERB" || k.up === "AUX" || kids(W, k.i).some(x => x.rel === "cop" || x.rel === "nsubj") ? await clause(env, C, k, { conj: 1, inh: { sPer, sNum, sG, sP, tense, imp } }) : null;
          if (sub) { parts.push({ i: k.i, role: "J", t: sub.text, comma: sub.comma }); continue }
          const cc = kids(W, k.i).find(x => x.rel === "cc"), cm = W.some(x => x.i === (cc || k).i - 1 && x.f === ","), cw = cc ? ccWord(cc, tl) : "";
          let t; if (isPred && k.up === "ADJ" && (h.up === "ADJ" || h.up === "ADV")) { const pr2 = await predicate(env, C, k, { sG, sNum: sP === "Вы" ? "plur" : sNum, sP, tense }); t = tense === "pres" ? pr2.nom : pr2.past } else t = await np(env, C, k, "nom");
          parts.push({ i: k.i, role: "A", t: (cm ? ", " : "") + (cw ? cw + " " : "") + t }); continue }
        if (r0 === "vocative") { parts.push({ i: k.i, role: "V0", t: (await np(env, C, k, "nom")) }); continue }
        if (r0 === "obl" || r0 === "dep" || r0 === "appos") continue;
        if (r0 === "det" || r0 === "amod" || r0 === "nmod" || r0 === "case" || r0 === "nummod" || r0 === "flat" || r0 === "compound" || r0 === "acl") continue;
      }
      // отрицание без nicht: kein, nichts, niemand, nie
      const habit = ks.some(k => HABIT.test(k.f) || kids(W, k.i).some(x => HABIT.test(x.f)));
      if (!neg && special !== "have" && special !== "exist" && (objs.some(o => hasKein(W, o, tl)) || ks.some(k => /^(nichts|niemand|niemanden|niemandem|nie|niemals|nirgends|nirgendwo|nothing|nobody|never|nowhere)$/i.test(k.f)) || (subj && hasKein(W, subj, tl)) || (isPred && hasKein(W, h, tl)))) neg = true;
      const request = C.q && !ks.some(k => /^(PWAV|PWS|WRB|WP)$/.test(k.xp)) && sPer === 2 && tense === "pres" && !modal && ks.some(k => /^(bitte|please)$/i.test(k.f));
      if (request) tense = "fut";
      // ходить / ездить — повторяющееся движение
      if (VL && habit && tense !== "fut" && /^(идти|ехать)$/.test(VL.l)) VL = await ruInfo(env, VL.l === "идти" ? "ходить" : "ездить", "V");
      // вид: совершенный — прошедшее / будущее / после модального / просьба, если не «обычно, часто»
      if (VL && /^(есть|пить)$/.test(VL.l) && !objs.length && !ks.some(k => /^obj/.test(k.rel) || /^(etwas|was|nichts|alles|something|anything|nothing)$/i.test(k.f))) VL = Object.assign({}, VL, { perf: undefined, noPerf: 1 });
      if (VL && VL.pos === "V" && !habit && !VL.noPerf && (PERF[VL.l] || VL.perf) && !gern && !/^(sprechen|reden|speak|talk)$/.test(vlem)) { const want = (!neg || evenW && tense === "past" || tense === "fut" && !modal || modal && /^(können|can|could)$/.test(modal.l) || tense === "past" && W.some(x => /^(noch|yet)$/i.test(x.f))) && ((tense === "past" && !cond) || tense === "fut" || modal || imp && !/^(приходить|приезжать|заходить|садиться|идти|ехать|угощаться|входить|проходить)$/.test(VL.l) || ks.some(k => k.rel === "mark" && /^(um|damit)$/i.test(k.f))); const perfPres = tense === "pres" && !modal && !imp && !neg && !cond && /^(брать|приносить|находить|забирать)$/.test(VL.l) && (sPer === 1 || C.q && sPer === 2 && VL.l !== "находить" || C.q && /^(wo|where)$/i.test((W[0] || {}).f || "")) && !(C.q && /^(wie|how)$/i.test((W[0] || {}).f || ""));
        const purp = ks.some(k => k.rel === "mark" && /^(um|damit)$/i.test(k.f));
        if (want && (!(tense === "pres" && !modal && !imp) || purp) || perfPres) { const P2 = await ruInfo(env, PERF[VL.l] || VL.perf, "V"); if (P2 && P2.pos === "V") VL = Object.assign({}, P2, { tail: VL.tail }) } }
      if (VL && tense === "past" && !habit && neg && !modal && /^(идти|ехать)$/.test(VL.l)) VL = Object.assign({}, await ruInfo(env, VL.l === "идти" ? "пойти" : "поехать", "V"), { tail: VL.tail });   // «I did not go» → «Я не пошёл»
      // сказуемое
      let V = "";
      const mf = { per: sPer, num: sNum, g: sG, tense, cond, imp };
      if (sP === "Вы") mf.num = "plur";
      if (man) { mf.per = 3; mf.num = "plur"; mf.man = 1 }
      const WQ = /^(wo|wer|was|wie|wann|woher|wohin|welche[rsmn]?|where|what|who|how|when|which|whose)$/i;
      let age = null;
      if (isPred) { const nm = h.up === "NUM" || numWord(h, tl) != null ? h : /^(alt|old)$/i.test(h.f) ? kids(W, h.i).map(k => k.up === "NUM" ? k : kids(W, k.i).find(x => x.up === "NUM")).find(Boolean) : /^(jahre|years)$/i.test(h.f) ? kids(W, h.i).find(x => x.up === "NUM") : null;
        if (nm && subj && !/^(it|es|das|this|that|dies)$/i.test(subj.f) && (subj.up === "PRON" || subj.up === "PROPN" || (await objGender(env, C, subj)) && (await ruWord(env, C, subj, "N") || {}).anim)) { const v = numWord(nm, tl); if (v != null) age = { v, w: /^\d/.test(nm.f) ? nm.f : RUNUM[v] || nm.f } } }
      if (age) { const k = numClass(age.v); const S0 = parts.find(p => p.role === "S"); if (S0) S0.t = subj.up === "PRON" ? pronForm(sP || "он", "dat") : await np(env, C, subj, "dat");
        parts.forEach(p => { if (p.role !== "S" && p.role !== "M" && p.role !== "C" && p.role !== "D" && p.role !== "A" || /\d|лет|год|старый|один|два|три|пять|десят|дцать|сорок|сто/.test(p.t) && p.role !== "S") p.role = "skip" });
        parts.push({ i: h.i, role: "V", t: (tense === "past" ? (k === 1 ? "был " : "было ") : "") + age.w + " " + (k === 1 ? "год" : k === 2 ? "года" : "лет") }); neg = false; isPred = "age" }
      if (isPred === true && tl === "en" && /^(late)$/i.test(h.f) && subj && !/^(it)$/i.test(subj.f)) { C.late = h; const v = await verbForm(env, await ruInfo(env, "опаздывать", "V"), mf); parts.push({ i: h.i, role: "V", t: (neg ? "не " : "") + v.v }); neg = false; isPred = "late" }
      if (isPred === true) {
        // именное сказуемое: sein + сущ. / прил. / предлог
        C.sDash = !!subj && /^(NOUN|PROPN|PRON|DET|NUM)$/.test(subj.up) && !(tl === "de" && subj.up === "NOUN" && /^[a-zäöü]/.test(((await srcLex(env, C, subj)) || { lem: "X" }).lem)) && !/^(rechts|links|oben|unten|hier|dort|da|heute|morgen|gestern|übermorgen)$/i.test(subj.f) && !neg && tense === "pres" && !modal && /^(NOUN|PROPN)$/.test(h.up) && !kids(W, h.i).some(x => x.rel === "case") && !/^(PWS|WP)$/.test(subj.xp);
        const pr = await predicate(env, C, h, { sG, sNum: sP === "Вы" ? "plur" : sNum, sP, tense, past: tense === "past" }); C.sDash = false;
        if (/^(hier|da|here)$/i.test(h.f) && subj && subj.i > h.i && tense === "pres" && !C.q && !neg) { pr.nom = "вот"; cl.vot = 1 }
        if (tl === "de" && tense === "pres" && !neg && !modal && !C.q && subj && subj.up === "NOUN" && subj.i > h.i && cop && cop.i < subj.i && kids(W, h.i).some(x => x.rel === "case" && !/^(von|aus)$/i.test(x.f)) && /^(NOUN|PROPN)$/.test(h.up) && h.i < cop.i) { cl.locInv = 1 }
        if (!subj && /^(NOUN|PROPN)$/.test(h.up) && tense === "pres" && !C.q && !neg && cop && ks.some(k => /^(hier|da|here)$/i.test(k.f) && k.i === C.first && k.i < cop.i)) { const hp = parts.find(p => /^(hier|da|here)$/i.test((W.find(w => w.i === p.i) || {}).f || "")); if (hp) { hp.t = "вот"; cl.vot = 1 } }
        const be = pr.verb ? "" : tense === "past" ? await infl(env, "быть", sNum === "plur" || sP === "Вы" ? "past plur" : `past ${pr.g || sG} sing`) : tense === "fut" ? await infl(env, "быть", `${sPer}per ${sP === "Вы" ? "plur" : sNum} futr`) : "";
        let mod = "";
        if (modal) { const mo = await modalWord(env, C, modal, mf, neg); mod = mo; neg = false }
        if (special === "become" || (tl === "de" && auxL.some(a => a.l === "werden") && !fut)) { const st = await verbForm(env, await ruInfo(env, "становиться", "V"), mf); V = (neg ? "не " : "") + st.v + " " + pr.ins; neg = false }
        else if (modal) V = mod + " быть " + pr.ins;
        else if (tense === "pres" && !cond && neg && /^(here|there|hier|da|dort|home)$/i.test(h.f) && subj) { const S0 = parts.find(p => p.role === "S"); if (S0) S0.t = subj.up === "PRON" ? pronForm(sP || "он", "gen") : await np(env, C, subj, "gen"); V = (evenW ? "даже " : "") + pr.nom + (moreW ? " больше нет" : " нет") }
        else if (tense === "pres" && !cond) V = (neg ? (evenW ? "даже не " : moreW ? "уже не " : "не ") : "") + pr.nom;
        else V = (neg ? "не " : "") + (be || "") + (cond ? " бы" : "") + " " + (tense === "pres" && !cond ? pr.nom : tense === "fut" ? pr.ins : pr.past);
        neg = false;
        parts.push({ i: h.i, role: "V", t: V.trim(), pred: 1, wq: WQ.test(h.f) || cl.vot || h._wq || h.up === "PRON" && /^(PWS|WP)$/.test(h.xp) });
      } else if (!isPred) {
        let vf;
        if (special === "have" && !subj && sP && !parts.some(p => p.role === "S")) parts.push({ i: h.i - 0.5, role: "S", t: "у " + pronForm(sP, "gen", true) });
        if (special === "have") { const o = objs[0];
          if (neg || o && hasKein(W, o, tl)) vf = tense === "past" ? "не было" : tense === "fut" ? "не будет" : "нет";
          else { const og = o ? await objGender(env, C, o) : { g: "masc", num: "sing" }; vf = tense === "past" ? await infl(env, "быть", og.num === "plur" ? "past plur" : `past ${og.g} sing`) : tense === "fut" ? await infl(env, "быть", `3per ${og.num} futr`) : (o && !kids(W, o.i).some(x => x.rel === "amod" || x.rel === "nummod" || x._wq || /^(viel|viele|vielen|wenig|wenige|mehr|weniger|einige|mehrere|much|many|more|less|few)$/i.test(x.f)) && !EVENT.test(o.f) && !SPORT.has(N(((await ruWord(env, C, o, "N")) || {}).l || "")) ? "есть" : "") }
          if (modal) vf = "";
          neg = false; C.negNP = false }
        else if (special === "exist") { const o = objs[0] || thereSubj(W, ks);
          if (neg || (o && hasKein(W, o, tl))) vf = tense === "past" ? "не было" : "нет";
          else { const og = o ? await objGender(env, C, o) : { g: "masc", num: "sing" }; vf = tense === "past" ? await infl(env, "быть", og.num === "plur" ? "past plur" : `past ${og.g} sing`) : "есть" }
          if (tl === "en" && o && !objs.length) { parts.push({ i: o.i, role: "O", t: await np(env, C, o, neg || hasKein(W, o, tl) ? "gen" : "nom") }); parts.forEach(p => { if (p.role === "S" && p.i === o.i) p.role = "skip" }) }
          neg = false }
        else if (special === "name") { vf = tense === "past" ? "звали" : "зовут" }
        else if (special === "geht") { const d = ks.find(k => /^(mir|dir|ihm|ihr|uns|euch|ihnen)$/.test(lo(k.f)) && (k.rel !== "nsubj" || k.ft.Case === "Dat")), wie = ks.find(k => /^wie$/i.test(k.f));
          const adv = ks.filter(k => /^(advmod|obl)/.test(k.rel) && k !== d && !/^(wie|nicht|es|danke|mir|dir|ihm|ihr|uns|euch|ihnen)$/i.test(k.f)), dk = ks.find(k => /^danke$/i.test(k.f));
          const pre = []; for (const k of adv.filter(k => !/^(gut|schlecht|super|toll|prima|besser|schlechter|nicht so gut|okay|ok|so|sehr|ganz|richtig|echt|wirklich|total|ziemlich|wunderbar|fantastisch|ausgezeichnet|hervorragend|bestens|blendend)$/i.test(k.f))) { const t = k.rel === "obl" ? await pp(env, C, k) : await adverb(env, C, k); if (t) pre.push(t); C.done.add(k.i) }
          const who = d ? "у " + pronForm((d.f === "Ihnen" ? "Вы" : DE.pron[lo(d.f)] === "она" && lo(d.f) === "ihr" ? "она" : DE.pron[lo(d.f)] || "он"), "gen", true) : "";
          parts.length = 0; let a = []; for (const k of adv) { const t = await adverb(env, C, k); if (t) a.push(t) }
          a = a.filter(x => !pre.includes(x)); const pf = pre.length ? (/^к сожалению$/.test(pre[0]) ? pre[0] + ", " + pre.slice(1).join(" ") : pre.join(" ")) + " " : "";
          if (wie) parts.push({ i: 0, role: "M", t: "как" + (who ? " " + who : "") + " дела" }); else if (neg) parts.push({ i: 0, role: "M", t: pf + (who ? who + " " : "") + "не получается" });
          else parts.push({ i: 0, role: "M", t: pf + (who ? who + " всё " : "") + (a.length ? a.join(" ") : "нормально") + (dk ? ", спасибо" : "") }); vf = ""; neg = false }
        else if (special === "weather") { const sn = /^(schneien|snow)$/.test(vlem); vf = (tense === "past" ? "шёл " : tense === "fut" ? "будет идти " : "идёт ") + (sn ? "снег" : "дождь"); parts.forEach(p => { if (p.role === "S") p.role = "skip" }) }
        else if (special === "sorry" || special === "hurt") { const d = ks.find(k => /^(mir|dir|ihm|ihr|uns|euch|ihnen)$/i.test(k.f)); const who = d ? (d.f === "Ihnen" ? "Вы" : lo(d.f) === "ihr" && d.ft.Case === "Dat" ? "она" : DE.pron[lo(d.f)] || "он") : null;
          const sn = subj && !/^(es|das)$/i.test(subj.f) ? subj : null; parts.forEach(p => { if (p.role === "S" || (d && p.i === d.i) || /^(leid|weh|das|es)$/i.test((W.find(w => w.i === p.i) || {}).f || "")) p.role = "skip" });
          if (special === "sorry") { if (who) parts.push({ i: 0.1, role: "I", t: pronForm(who, "dat") }); vf = (tense === "past" ? "было " : "") + "жаль"; if (sn) parts.push({ i: sn.i, role: "O", t: await np(env, C, sn, "acc") }) }
          else { if (sn) { let who2 = who; const ps = !who && kids(W, sn.i).find(x => x.xp === "PPOSAT" || x.xp === "PRP$" || x.rel === "nmod:poss" && x.up === "PRON"); if (ps) who2 = tl === "de" ? possOwner(C, ps) : EN.poss[lo(ps.f)] === "ты" && C.youPl ? "вы" : EN.poss[lo(ps.f)];
              if (who2) parts.push({ i: 0.1, role: "I", t: "у " + pronForm(who2, "gen", true) }); const og = await objGender(env, C, sn); vf = tense === "past" ? (og.num === "plur" ? "болели" : { masc: "болел", femn: "болела", neut: "болело" }[og.g] || "болел") : og.num === "plur" ? "болят" : "болит";
              for (const p of parts) { const w = W.find(x => x.i === p.i); if (w && /^(lot|much|sehr|so)$/i.test(w.f) && p.role !== "skip") { p.role = "skip"; vf = (/^so$/i.test(w.f) ? "так сильно " : "сильно ") + vf } }
              let st = await np(env, C, sn, "nom"); if (ps) st = st.replace(/^(мой|моя|моё|мои|твой|твоя|твоё|твои|его|её|их|наш|наша|наше|наши|ваш|ваша|ваше|ваши|Ваш|Ваша|Ваше|Ваши|свой|своя|своё|свои)\s+/, ""); parts.push({ i: 99, role: "O", t: st }) }
            else { if (who) parts.push({ i: 0.1, role: "I", t: pronForm(who, "dat") }); vf = (tense === "past" ? "было " : "") + "больно" } }
          if (special === "sorry") cl.dat = d || true; neg = neg }
        else if (special === "tasty") { const bad = ks.some(k => /^(schlecht)$/i.test(k.f)) || neg; const deg = ks.find(k => k.rel === "advmod" && /^(sehr|so|wirklich|echt|total)$/i.test(k.f) || kids(W, k.i).some(x => /^(sehr|so)$/i.test(x.f)) && /^(gut|lecker)$/i.test(k.f));
          parts.forEach(p => { if (p.role === "D" || p.role === "A") { const w = W.find(x => x.i === p.i); if (w && /^(gut|lecker|super|toll|prima|schlecht|nicht|sehr|so)$/i.test(w.f)) p.role = "skip" } });
          const sv = deg ? (ks.some(k => /^sehr$/i.test(k.f) || kids(W, k.i).some(x => /^sehr$/i.test(x.f))) ? "очень " : "так ") : ""; vf = sv + await adjForm(env, bad ? "невкусный" : "вкусный", { cas: "nom", g: sG, num: sNum }); if (tense === "past") vf = (await infl(env, "быть", sNum === "plur" ? "past plur" : `past ${sG} sing`)) + " " + vf; neg = false }
        else if (special === "true") { vf = tense === "past" ? "было верно" : "верно"; parts.forEach(p => { if (p.role === "S" && /^(это|оно)$/.test(p.t)) p.t = "это" }) }
        else if (special === "wish") { const sp = parts.find(p => p.role === "S"); vf = (await verbForm(env, await ruInfo(env, "хотеть", "V"), Object.assign({}, mf, { tense: "past", cond: true }))).v; if (sp && /^у /.test(sp.t)) sp.t = sp.t.replace(/^у (н(?=[еи]))?/, "").replace(/^меня$/, "я").replace(/^тебя$/, "ты").replace(/^него$/, "он").replace(/^неё$/, "она").replace(/^нас$/, "мы").replace(/^вас$/, "вы").replace(/^Вас$/, "Вы").replace(/^них$/, "они"); parts.forEach(p => { if (p.role === "O") p.t = p.gen || p.t }) }
        else if (/^have:/.test(special || "")) { const o = objs[0], w = special.slice(5), sp = parts.find(p => p.role === "S");
          const subjN = sp ? sp.t.replace(/^у н?/, "").replace(/^(е|и)/, m => m) : "";
          const nomS = sP ? (sP === "Вы" ? "Вы" : sP) : (sAnimI ? await np(env, C, sAnimI, "nom") : "");
          const datS = sP ? pronForm(sP, "dat") : (sAnimI ? await np(env, C, sAnimI, "dat") : "");
          parts.forEach(p => { if (p.role === "O" && p.i === o.i) p.role = "skip" });
          const ng = neg || hasKein(W, o, tl);
          const vp = async (l, form) => (await verbForm(env, await ruInfo(env, l, "V"), Object.assign({}, mf, form || {}))).v;
          let t;
          if (/^(hunger|hungry)$/.test(w)) t = [nomS, (ng ? "не " : "") + await shortAdj(env, "голодный", sG, sP === "Вы" ? "plur" : sNum) + (tense === "past" ? "" : "")];
          else if (/^(durst|thirsty)$/.test(w)) t = [nomS, (ng ? "не " : "") + await vp("хотеть") + " пить"];
          else if (w === "angst") { const vo = kids(W, o.i).find(k => /^(obl|nmod)/.test(k.rel)); t = [nomS, (ng ? "не " : "") + await vp("бояться") + (vo ? " " + await np(env, C, vo, "gen") : "")] }
          else if (w === "recht") t = [nomS, (ng ? "не " : "") + await shortAdj(env, "правый", sG, sP === "Вы" ? "plur" : sNum)];
          else if (w === "glück") t = [datS, (ng ? "не " : "") + "повезло"];
          else if (w === "lust") t = [datS, (ng ? "не " : "") + (tense === "past" ? "хотелось" : "хочется")];
          else if (w === "fieber") t = ["у " + pronForm(sP || "он", "gen", true), ng ? "нет температуры" : "температура"];
          else if (/schmerzen$/.test(w)) t = ["у " + pronForm(sP || "он", "gen", true), "болит " + (w === "kopfschmerzen" ? "голова" : w === "bauchschmerzen" ? "живот" : "")];
          else t = null;
          if (t) { if (sp) sp.t = t[0]; vf = t[1]; neg = false } else vf = "есть" }
        else if (special === "need") { const o = objs[0]; const og = o ? await objGender(env, C, o) : { g: "masc", num: "sing" }; vf = await shortAdj(env, "нужный", og.g, og.num); if (tense === "past") vf += " " + (await infl(env, "быть", og.num === "plur" ? "past plur" : `past ${og.g} sing`)); }
        else if (special === "like" || special === "like0") { const o = special === "like" ? objs[0] : subj; const og = o ? await objGender(env, C, o) : { g: "masc", num: "sing" };
          if (special === "like0") { /* gefallen: подлежащее остаётся, глагол по нему */ }
          const L = await ruInfo(env, "нравиться", "V"); vf = (await verbForm(env, L, special === "like" ? { per: 3, num: og.num, g: og.g, tense, cond } : mf)).v }
        else {
          let L = VL; if (!L) { C.unk.push(h.f); L = { l: h.f, pos: "X", form: h.f } }
          if (pass) { mf.per = 3; mf.num = "plur"; if (sP && sP !== "это") { /* пассив с местоимением: его приносят */ } }
          if (gern && !modal && cond) { const lv = await verbForm(env, await ruInfo(env, "хотеть", "V"), Object.assign({}, mf, { tense: "past", cond: true })); const P2 = /^(sprechen|reden|speak|talk)$/.test(vlem) ? (L.l === "говорить" ? "поговорить" : null) : PERF[L.l] || L.perf; vf = lv.v + " " + (P2 || L.l || L.form) }
          else if (gern && !modal) { const lv = await verbForm(env, await ruInfo(env, "любить", "V"), mf); vf = lv.v + " " + (L.l || L.form) }
          else if (C.lieber === h && !modal) { const lv = await verbForm(env, await ruInfo(env, "любить", "V"), mf); vf = "больше " + lv.v + " " + (L.l || L.form) }
          else if (modal) { const mo = await modalWord(env, C, modal, mf, false); vf = mo + " " + (L.l || L.form) + (L.tail ? " " + L.tail : "") }
          else if (C.haveTo === h) { vf = await shortAdj(env, "должный", sG, sP === "Вы" ? "plur" : sNum); if (tense === "past") vf += " " + await infl(env, "быть", sNum === "plur" ? "past plur" : `past ${sG} sing`); if (tense === "fut") vf = (await infl(env, "быть", `${sPer}per ${sNum} futr`)) + " " + "должен" }
          else if (opt.inf || (tl === "de" && (h.xp === "VVINF" || h.xp === "VVIZU" || h.xp === "VAINF") && !fin) || (tl === "en" && (h.xp === "VB" || h.xp === "VBG") && !fin && !imp && !aux.length && !opt.lets)) vf = (L.l || L.form) + (L.tail ? " " + L.tail : "");
          else vf = (await verbForm(env, L, mf)).v;
        }
        if (/^(kommen|come)$/.test(vlem) && tense === "pres" && !modal && !imp && !aux.length && ks.some(k => /^obl/.test(k.rel) && (k.up === "PROPN" || COUNTRY[k.f]) && kids(W, k.i).some(x => x.rel === "case" && /^(aus|from)$/i.test(x.f)))) vf = neg ? "не" : "";
        if (C.here === h) vf += " сюда";
        if (moreW && !neg && /^(нет|не )/.test(vf)) vf = "больше " + vf;
        if (VL && VL.l === "быть" && vf === "есть" && tense === "pres" && !special && !modal && !neg && has("nsubj").some(k => k.up === "NOUN")) vf = "";   // «Heute ist die Premiere …» → «Сегодня премьера …»
        if (vf) parts.push({ i: h.i, role: "V", t: (neg ? (never ? "никогда не " : evenW ? "даже не " : moreW ? "больше не " : "не ") : "") + vf });
      }
      // порядок: союз / W-слово / обстоятельство в начале → подлежащее → глагол → остальное (как в исходном)
      parts.sort((a, b) => a.i - b.i);
      for (const p of parts) if (!p.rel && p.i && W.some(w => span(W, p.i).includes(w.i) && isRelW(w, tl))) p.rel = true;
      const out = [], pi = x => parts.indexOf(x);
      const M = parts.filter(p => p.role === "M" || p.role === "C");
      const S = parts.find(p => p.role === "S"), Vp = parts.find(p => p.role === "V");
      // короткие наречия после глагола — перед глаголом (я вчера не пил; я часто играю)
      const vi0 = fin ? fin.i : h.i;
      const preV = parts.filter(p => p.role === "D" && p.i > vi0 && (/^(тоже|также|уже|ещё|всегда|часто|никогда|иногда|только|обычно|сегодня|завтра|вчера|скоро|сейчас|теперь|наконец|опять|снова|редко|давно|уже не|ещё не|почти|сразу|вообще|действительно|правда|очень|сегодня вечером|завтра утром|всё ещё)$/.test(p.t) || !imp && /^(хорошо|плохо|быстро|медленно|много|мало|громко|тихо)$/.test(p.t)));
      const rest = parts.filter(p => p !== S && p !== Vp && !M.includes(p) && p.role !== "skip" && !preV.includes(p));
      // что стоит перед глаголом в исходном (Vorfeld) и вопросительное слово
      const vi = Vp ? Vp.i : h.i;
      const fv = fin ? fin.i : vi;
      const wq = rest.filter(p => p.i < fv && /^(что|кто|где|когда|почему|как|куда|откуда|сколько|какой|какая|какое|какие|кого|кому|чем|чего|зачем)/.test(N(p.t).replace(/^(в|на|с|к|из|у|о|для|от|до)\s+/, "")));
      let front = rest.filter(p => p.i < fv && !(p.role === "J"));
      if (tl === "en" && S && S.i < fv) { const mid = front.filter(p => p.i > S.i && p.role !== "Z"); front = front.filter(p => !mid.includes(p)); preV.unshift(...mid) }
      if (opt.inf) front = [];
      const subCl = M.some(p => p.role === "M") || opt.rel || (tl === "de" && fin && fin === verbs[verbs.length - 1] && false);
      if (subCl || opt.rel) { const relP = rest.filter(p => p.rel || /^(который|которая|которое|которые|которого|которой|которому|которым|котором|которую|которых|которыми|где|куда|откуда|когда|как|что|кто|почему|сколько|какой)/.test(N(p.t).replace(/^(в|на|с|к|из|у|о|для|от|до|по|за|под|над)\s+/, ""))).filter(p => p.i < fv);
        front = relP.slice(0, 1) }
      if (Vp && !S && front.length && tl === "de" && !subCl) { /* без подлежащего: как есть */ }
      let tail = rest.filter(p => !front.includes(p) && !preV.includes(p));
      // в русском дополнение-местоимение и короткое время — после глагола как есть; обстоятельства времени из «середины» — перед глаголом
      if (subCl) { const tm = tail.filter(p => p.role === "D" && p.i < fv && /^(сегодня|завтра|вчера|сейчас|уже|ещё|всегда|часто|никогда|иногда|только|обычно|тоже|также|снова|скоро|потом)$/.test(p.t)); preV.push(...tm); tail = tail.filter(p => !tm.includes(p)) }
      // «Da kommt der Bus» → «Вот идёт автобус»
      if (tl === "de" && !Vp?.pred && front.length === 1 && front[0].role === "D" && /^(da|hier)$/i.test((W.find(w => w.i === front[0].i) || {}).f || "") && (S && S.i > fv || Vp && Vp.pred && !S) && !C.q && tense === "pres") { front[0].t = "вот"; cl.vot = 1; if (Vp && VL && /^(приходить|прибывать)$/.test(VL.l)) Vp.t = Vp.t.replace(/^приход|^прибыва/, "ид").replace(/идит$/, "идёт").replace(/идят$/, "идут") }
      { const bi = parts.find(p => p.t === "пожалуйста"); if (bi && Vp) { for (const A of [front, tail, preV]) { const j = A.indexOf(bi); if (j >= 0) A.splice(j, 1) } Vp.t += tail.length ? ", пожалуйста," : ", пожалуйста" } }
      const P = [];
      const V0 = parts.filter(p => p.role === "V0"); for (const p of V0) { const j = front.indexOf(p); if (j >= 0) front.splice(j, 1); const k = tail.indexOf(p); if (k >= 0) tail.splice(k, 1) }
      P.push(...V0.map(p => p.t + ","));
      const liQ = M.some(p => p.t === "ли") && Vp; P.push(...M.filter(p => !(liQ && p.t === "ли")).map(p => p.t));
      if (special === "like0" || special === "need" || special === "like" || cl.dat) { const I = parts.filter(p => p.role === "I"); front = front.filter(p => !I.includes(p)); P.push(...I.map(p => p.t)); for (const p of I) { const j = tail.indexOf(p); if (j >= 0) tail.splice(j, 1) } }
      const sFirst = S && front.length && /^(кто|что)$/.test(S.t) && S.i < Math.min(...front.map(p => p.i)) && !C.q === !C.q && !front.some(p => wq.includes(p)); if (sFirst) P.push(S.t);   // «…, wer am Freitag Dienst hat» → «кто в пятницу дежурит»
      P.push(...front.filter(p => p.role !== "Z").map(p => p.t));
      if (special === "exist" && tl === "de") { /* es gibt: обстоятельство, есть, что */ }
      if (isPred === true) { const ip = tail.filter(p => p.role === "I" && /^(мне|тебе|ему|ей|нам|вам|Вам|им)$/.test(p.t)); if (ip.length) { tail = tail.filter(p => !ip.includes(p)); preV.unshift(...ip) } }
      const wInv = C.q && !subCl && Vp && !Vp.pred && S && subj && /^(NOUN|PROPN)$/.test(subj.up) && front.some(p => wq.includes(p) && /^(где|когда|куда|откуда|сколько|как|почему|зачем|что|кого|кому|чем)(\s|$)/.test(N(p.t))) && !tail.some(p => /^(O|I|X)$/.test(p.role)) && !preV.length;
      const esInv = ks.some(k => k._esInv) && S && !C.q;
      // «Diese Show lieben viele Zuschauer», «Im Büro hängt der Kalender» → «Это шоу любят многие зрители», «В офисе висит календарь»: подлежащее-существительное в конце остаётся в конце
      const sInv = tl === "de" && !C.q && !subCl && !opt.rel && Vp && !Vp.pred && S && subj && /^(NOUN|PROPN)$/.test(subj.up) && subj.i > fv && front.length && !tail.some(p => p.role !== "Z") && !preV.length && !M.length && !imp && !special;
      if (liQ) { const sT = S && !(pass && S.role === "O") ? S.t : null;
        if (preV.length) { P.push(preV[0].t + " ли"); if (sT) P.push(sT); P.push(...preV.slice(1).map(p => p.t)); P.push(Vp.t) }
        else { const vw = Vp.t.split(" "), k0 = /^(не|больше)$/.test(vw[0]) && vw.length > 1 ? 2 : 1; P.push(vw.slice(0, k0).join(" ") + " ли"); if (sT) P.push(sT); if (vw.length > k0) P.push(vw.slice(k0).join(" ")) } }
      else if (Vp && (Vp.wq || cl.vot || wInv || esInv || sInv || cl.locInv)) { P.push(...preV.map(p => p.t)); P.push(Vp.t); if (S && !(pass && S.role === "O")) P.push(S.t) }
      else {
      if (S && !(pass && S.role === "O") && !sFirst) P.push(S.t);
      P.push(...preV.map(p => p.t));
      if (Vp) P.push(Vp.t);
      }
      for (const p of tail) P.push((p.comma && p.role === "Z" ? ", " : p.role === "J" ? (p.comma ? ", " : "") : "") + p.t + (p.role === "Z" && C.lastCommaI(p.i) ? "," : ""));
      const zFront = front.filter(p => p.role === "Z");
      let text = P.filter(x => x !== "" && x != null).join(" ").replace(/ ,/g, ",").replace(/\s+/g, " ").trim();
      if (zFront.length) text = zFront.map(p => p.t).join(", ") + ", " + text;
      return { text, comma: !opt.inf };
    } finally { C.cl = prevCl; C.relHead = prevRel }
  }
  const MEAS = /^(schicht|scheibe|scheiben|tasse|tassen|glas|gläser|flasche|flaschen|stück|kilo|liter|packung|dose|becher|teller|portion|kiste|tüte|cup|glass|bottle|piece|slice|kilo|litre|liter|box|bag|plate|can|packet)$/i;
  const LANGADV = { deutsch: "по-немецки", german: "по-немецки", englisch: "по-английски", english: "по-английски", russisch: "по-русски", russian: "по-русски", ukrainisch: "по-украински", ukrainian: "по-украински",
    französisch: "по-французски", french: "по-французски", spanisch: "по-испански", spanish: "по-испански", italienisch: "по-итальянски", italian: "по-итальянски", polnisch: "по-польски", polish: "по-польски",
    türkisch: "по-турецки", turkish: "по-турецки", arabisch: "по-арабски", arabic: "по-арабски", chinesisch: "по-китайски", chinese: "по-китайски", japanisch: "по-японски", japanese: "по-японски" };
  /* глагол + дополнение → [русский глагол, падеж (null — дополнение не переводится), предлог] */
  const VO = { de: { "machen|Sport": ["заниматься", "ins"], "machen|Yoga": ["заниматься", "ins"], "treiben|Sport": ["заниматься", "ins"], "machen|Kurs": ["проходить", "acc"],
      "machen|Deutschkurs": ["проходить", "acc"], "machen|Sprachkurs": ["проходить", "acc"], "machen|Integrationskurs": ["проходить", "acc"], "machen|Urlaub": ["отдыхать", null],
      "machen|Prüfung": ["сдавать", "acc"], "machen|Test": ["писать", "acc"], "machen|Ausbildung": ["учиться", null], "machen|Praktikum": ["проходить", "acc"], "machen|Spaziergang": ["гулять", null],
      "sehen|Film": ["смотреть", "acc"], "sehen|Serie": ["смотреть", "acc"], "sehen|Fernsehen": ["смотреть", "acc"], "sehen|Nachrichten": ["смотреть", "acc"], "sehen|Fußball": ["смотреть", "acc"],
      "besuchen|Kurs": ["ходить", "acc", "на"], "besuchen|Deutschkurs": ["ходить", "acc", "на"], "besuchen|Sprachkurs": ["ходить", "acc", "на"], "besuchen|Schule": ["ходить", "acc", "в"], "besuchen|Unterricht": ["ходить", "acc", "на"],
      "besuchen|Kindergarten": ["ходить", "acc", "в"], "besuchen|Universität": ["учиться", "loc", "в"], "halten|von": ["думать", "loc", "о"], "putzen|Zahn": ["чистить", "acc"], "nehmen|Platz": ["садиться", null],
      "fahren|Fahrrad": ["ездить", "loc", "на"], "fahren|Rad": ["ездить", "loc", "на"], "fahren|Auto": ["водить", "acc"], "spielen|Rolle": ["играть", "acc"],
      "haben|Zeit": null, "machen|Hausaufgabe": ["делать", "acc"], "machen|Frühstück": ["готовить", "acc"], "machen|Essen": ["готовить", "acc"], "machen|Kaffee": ["варить", "acc"], "machen|Tee": ["заваривать", "acc"],
      "machen|Musik": ["заниматься", "ins"], "machen|Party": ["устраивать", "acc"], "machen|Feier": ["устраивать", "acc"], "machen|Termin": ["записываться", "acc", "на"], "machen|Licht": ["включать", "acc"], "vorbereiten|auf": ["готовиться", "dat", "к"], "bestehen|Prüfung": ["сдавать", "acc"], "üben|Deutsch": ["заниматься", "ins"], "üben|Englisch": ["заниматься", "ins"], "mitbringen|Hund": ["брать с собой", "acc"], "bringen|Hund": ["приводить", "acc"],
      "fragen|nach": ["спрашивать", "acc", "про"], "machen|Schluss": ["расстаться", null], "abheben|Geld": ["снимать", "acc"], "aussehen|wie": ["выглядеть", "nom", "как"],
      "anmelden|für": ["записываться", "acc", "на"], "anmelden|zu": ["записываться", "acc", "на"], "fahren|Ski": ["кататься на лыжах", null], "bestehen|Test": ["сдавать", "acc"], "bestehen|Examen": ["сдавать", "acc"], "freuen|auf": ["ждать", "gen", "с нетерпением"], "warten|auf": ["ждать", "acc"],
      "denken|an": ["думать", "loc", "о"], "sprechen|über": ["говорить", "loc", "о"], "erzählen|von": ["рассказывать", "loc", "о"], "träumen|von": ["мечтать", "loc", "о"], "interessieren|für": ["интересоваться", "ins"],
      "kümmern|um": ["заботиться", "loc", "о"], "achten|auf": ["следить", "ins", "за"], "aufpassen|auf": ["присматривать", "ins", "за"], "bewerben|um": ["подавать заявку", "acc", "на"], "teilnehmen|an": ["участвовать", "loc", "в"], "klingeln|bei": ["звонить в дверь", "dat"], "haben|Dienst": ["дежурить", null], "einspringen|für": ["заменять", "acc"], "machen|Wichteln": ["устраивать", "acc"], "bezahlen|bar": ["платить", null, "наличными"], "zahlen|bar": ["платить", null, "наличными"] },
    en: { "take|photo": ["фотографировать", null], "take|picture": ["фотографировать", null], "have|breakfast": ["завтракать", null], "have|lunch": ["обедать", null], "have|dinner": ["ужинать", null],
      "do|sport": ["заниматься", "ins"], "do|sports": ["заниматься", "ins"], "do|yoga": ["заниматься", "ins"], "take|course": ["проходить", "acc"], "take|exam": ["сдавать", "acc"], "take|test": ["сдавать", "acc"],
      "make|coffee": ["варить", "acc"], "make|tea": ["заваривать", "acc"], "make|dinner": ["готовить", "acc"], "make|breakfast": ["готовить", "acc"], "make|lunch": ["готовить", "acc"], "make|appointment": ["записываться", "acc", "на"],
      "take|shower": ["принимать", "acc"], "bring|dog": ["брать с собой", "acc"], "bring|friend": ["приводить", "acc"], "ride|bike": ["кататься", "loc", "на"], "ride|bicycle": ["кататься", "loc", "на"], "watch|tv": ["смотреть", "acc"], "go|shopping": ["ходить", null], "pay|cash": ["платить", "ins"], "see|film": ["смотреть", "acc"], "see|movie": ["смотреть", "acc"], "watch|film": ["смотреть", "acc"], "watch|movie": ["смотреть", "acc"], "pay|card": ["платить", "ins"], "bump|into": ["налететь", "acc", "на"], "run|into": ["столкнуться", "ins", "с"],
      "shake|hand": ["пожать", "acc"], "board|train": ["садиться", "acc", "в"], "board|bus": ["садиться", "acc", "в"], "board|plane": ["садиться", "acc", "в"], "catch|bus": ["успеть", "acc", "на"], "catch|train": ["успеть", "acc", "на"],
      "miss|bus": ["опоздать", "acc", "на"], "miss|train": ["опоздать", "acc", "на"], "do|math": ["заниматься", "ins"], "do|homework": ["делать", "acc"], "do|laundry": ["стирать", null], "do|dish": ["мыть посуду", null] } };
  // «Es ist + прил.» / «It is + прил.» без лица: Холодно, Поздно; остальное — «Оно большое»
  const IMPADJ = /^(kalt|kälter|warm|wärmer|heiß|kühl|spät|früh|dunkel|hell|laut|leise|ruhig|schön|toll|super|langweilig|interessant|schwierig|schwer|leicht|einfach|wichtig|möglich|unmöglich|nötig|notwendig|gut|besser|schlecht|klar|egal|windig|sonnig|bewölkt|neblig|nass|schwül|gemütlich|lustig|traurig|schade|zu spät|cold|colder|warm|hot|cool|late|early|dark|light|loud|quiet|nice|interesting|boring|difficult|hard|easy|important|possible|impossible|necessary|good|better|bad|great|fun|windy|sunny|cloudy|foggy|rainy|wet|humid|cozy|sad|clear|fine|okay|ok|weit|far|nah|near|close|sicher|safe|dangerous|gefährlich|normal|praktisch|bequem|comfortable|convenient|warm genug)$/i;
  // английское существительное-определение → прилагательное: paper bag → бумажный пакет
  const NADJ = { paper: "бумажный", plastic: "пластиковый", glass: "стеклянный", wood: "деревянный", wooden: "деревянный", metal: "металлический", kitchen: "кухонный", school: "школьный", city: "городской",
    phone: "телефонный", bank: "банковский", credit: "кредитный", winter: "зимний", summer: "летний", spring: "весенний", autumn: "осенний", sport: "спортивный", sports: "спортивный", computer: "компьютерный",
    fruit: "фруктовый", vegetable: "овощной", chocolate: "шоколадный", apple: "яблочный", orange: "апельсиновый", tomato: "томатный", cotton: "хлопковый", leather: "кожаный", family: "семейный",
    office: "офисный", music: "музыкальный", birthday: "праздничный", christmas: "рождественский", evening: "вечерний", morning: "утренний", night: "ночной", weekend: "выходной", train: "железнодорожный",
    bus: "автобусный", car: "автомобильный", street: "уличный", house: "домашний", home: "домашний", water: "водный", coffee: "кофейный", tea: "чайный", milk: "молочный", meat: "мясной", fish: "рыбный",
    cheese: "сырный", gold: "золотой", silver: "серебряный", baby: "детский", children: "детский", kids: "детский", student: "студенческий", language: "языковой", english: "английский", german: "немецкий",
    gas: "газовый", oil: "масляный", news: "новостной", tourist: "туристический", travel: "туристический", hospital: "больничный", wedding: "свадебный", holiday: "праздничный", university: "университетский" };
  // значение по любому слову предложения: лемма → [слова-признаки, перевод, часть речи]
  const SENSE = { de: { "Tasche": [/^(hände|hand|hose|hosen|jacke|jacken|mantel|stecken|steckt|hosentasche)$/i, "карман", "N"], "holen": [/^(geldautomat|geldautomaten|automat|automaten|bankautomat)$/i, "снимать", "V"], "waschen": [/^(pullover|pulli|hemd|hemden|wäsche|kleidung|jeans|hose|hosen|t-shirt|kleid|socken|jacke|bluse|handtuch|handtücher|bettwäsche|sachen)$/i, "стирать", "V"],
      "besuchen": [/^(klasse|schule|kurs|kurse|unterricht|kindergarten|kita|universität|uni|gymnasium|seminar|vorlesung|deutschkurs|sprachkurs|integrationskurs|grundschule)$/i, "посещать", "V"],
      "Flug": [/^(fällt|fiel|ausfallen|ausgefallen|verspätung|gestrichen|annulliert|landet|startet|flugnummer|buchen|gebucht|storniert|verspätet|abflug)$/i, "рейс", "N"],
      "Stück": [/^(premiere|theater|bühne|schauspieler|schauspielerin|aufführung|vorstellung|regisseur|theaterstück|publikum|zuschauer)$/i, "спектакль", "N"],
      "Band": [/^(musik|konzert|konzerts|spielt|spielen|singt|sänger|sängerin|lied|lieder|album|gitarre|festival|hören|höre|hört|tour|fans)$/i, "группа", "N"],
      "Leinwand": [/^(kino|film|filme|films|beamer|projektor|saal|sehen|sieht)$/i, "экран", "N"], "Benachrichtigung": [/./, "уведомление", "N"], "Empfang": [/^(hotel|rezeption|gast|gäste|zimmer|melden|schlüssel)$/i, "стойка регистрации", "N"],
      "laufen": [[/^(drucker|kopierer|maschine|computer|laptop|server|motor|heizung|klimaanlage|kühlschrank|fernseher|radio|computer|pc|rechner|gerät|system)$/i, "работать", "V"], [/^(update|updates|film|filme|serie|sendung|programm|waschmaschine|computer|motor|heizung|kurs|vertrag)$/i, "идти", "V"]], "Dienst": [/^(hat|haben|hast|habe|freitag|montag|dienstag|mittwoch|donnerstag|samstag|sonntag|nacht|heute|morgen|wochenende)$/i, "дежурство", "N"] },
    en: { work: [/^(friday|monday|tuesday|wednesday|thursday|saturday|sunday|tomorrow|today|tonight|time|date|day|that|this|it|weekend|morning|afternoon|evening)$/i, "подходить", "V"],
      band: [/^(music|concert|plays|play|sings|singer|song|songs|album|guitar|festival|listen|tour|fans)$/i, "группа", "N"], screen: [/^(cinema|movie|movies|film|projector)$/i, "экран", "N"],
      notification: [/./, "уведомление", "N"], reception: [/^(hotel|room|guest|guests|key|desk)$/i, "стойка регистрации", "N"], play: [/^(theater|theatre|stage|actor|actors|actress|premiere|audience)$/i, "спектакль", "N"] } };
  const FOODRE = /^(cappuccino|coffee|tea|latte|espresso|water|juice|beer|wine|cola|soda|sandwich|salad|pizza|burger|soup|cake|muffin|croissant|bagel|donut|ice-cream|icecream|smoothie|milkshake|meal|menu|breakfast|lunch|dinner|snack|drink|cup|glass|bottle|piece|slice)$/i;
  const NAT = { ukrain: ["украинец", "украинка", "украинцы"], deutsch: ["немец", "немка", "немцы"], german: ["немец", "немка", "немцы"], russ: ["русский", "русская", "русские"], polnisch: ["поляк", "полька", "поляки"], polish: ["поляк", "полька", "поляки"],
    englisch: ["англичанин", "англичанка", "англичане"], english: ["англичанин", "англичанка", "англичане"], british: ["британец", "британка", "британцы"], amerikanisch: ["американец", "американка", "американцы"], american: ["американец", "американка", "американцы"],
    französisch: ["француз", "француженка", "французы"], french: ["француз", "француженка", "французы"], italienisch: ["итальянец", "итальянка", "итальянцы"], italian: ["итальянец", "итальянка", "итальянцы"],
    spanisch: ["испанец", "испанка", "испанцы"], spanish: ["испанец", "испанка", "испанцы"], türkisch: ["турок", "турчанка", "турки"], turkish: ["турок", "турчанка", "турки"], syrisch: ["сириец", "сирийка", "сирийцы"], syrian: ["сириец", "сирийка", "сирийцы"],
    österreichisch: ["австриец", "австрийка", "австрийцы"], austrian: ["австриец", "австрийка", "австрийцы"], schweizerisch: ["швейцарец", "швейцарка", "швейцарцы"], swiss: ["швейцарец", "швейцарка", "швейцарцы"],
    chinesisch: ["китаец", "китаянка", "китайцы"], chinese: ["китаец", "китаянка", "китайцы"], japanisch: ["японец", "японка", "японцы"], japanese: ["японец", "японка", "японцы"], canadian: ["канадец", "канадка", "канадцы"], kanadisch: ["канадец", "канадка", "канадцы"] };
  const EVENT = /^(verspätung|unterricht|schule|training|kurs|deutschkurs|sprachkurs|termin|arzttermin|prüfung|test|urlaub|ferien|besuch|geburtstag|party|feier|dienst|schicht|frühdienst|spätdienst|nachtdienst|probe|konzert|besprechung|meeting|class|lesson|meeting|appointment|exam|test|practice|training|holiday|holidays|vacation|birthday|party|shift|school|lunch|dinner|breakfast|fieber)$/i;
  const SPORT = new Set("футбол теннис баскетбол волейбол хоккей гандбол гольф шахматы карты бадминтон игра лото домино бильярд боулинг регби".split(" "));
  const INSTR = new Set("гитара пианино фортепиано скрипка флейта барабан саксофон труба виолончель аккордеон орган синтезатор".split(" "));
  const DAYRE = /^(montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag|monday|tuesday|wednesday|thursday|friday|saturday|sunday)s?$/i;
  const TIMEN = /^(tag|tage|woche|monat|jahr|abend|morgen|wochenende|mal|stunde|minute|nacht|day|week|month|year|evening|morning|weekend|time|night|hour)$/i;
  const SHORTP = new Set("действительный нужный необходимый должный рад больной рад готовый должный занятый свободный уверенный согласный правый счастливый довольный нужный похожий женатый замужний голодный сытый способный известный открытый закрытый виноватый".split(" "));
  /* вид: несовершенный → совершенный (для прошедшего, будущего и после модальных) */
  const PERF = { "заменять": "заменить", "дежурить": "подежурить", "делать": "сделать", "покупать": "купить", "давать": "дать", "брать": "взять", "говорить": "сказать", "звонить": "позвонить", "писать": "написать", "читать": "прочитать",
    "видеть": "увидеть", "приходить": "прийти", "приезжать": "приехать", "забывать": "забыть", "помогать": "помочь", "готовить": "приготовить", "показывать": "показать", "приносить": "принести",
    "отвечать": "ответить", "спрашивать": "спросить", "находить": "найти", "получать": "получить", "открывать": "открыть", "закрывать": "закрыть", "начинать": "начать", "заканчивать": "закончить",
    "заказывать": "заказать", "бронировать": "забронировать", "платить": "заплатить", "отправлять": "отправить", "посылать": "послать", "встречать": "встретить", "навещать": "навестить",
    "понимать": "понять", "решать": "решить", "объяснять": "объяснить", "рассказывать": "рассказать", "приглашать": "пригласить", "дарить": "подарить", "мыть": "помыть", "убирать": "убрать",
    "пить": "выпить", "есть": "съесть", "учить": "выучить", "терять": "потерять", "выигрывать": "выиграть", "проигрывать": "проиграть", "менять": "поменять", "переезжать": "переехать",
    "оставлять": "оставить", "ставить": "поставить", "класть": "положить", "вставать": "встать", "просыпаться": "проснуться", "одеваться": "одеться", "снимать": "снять", "надевать": "надеть",
    "продавать": "продать", "строить": "построить", "рисовать": "нарисовать", "фотографировать": "сфотографировать", "пробовать": "попробовать", "советовать": "посоветовать", "выбирать": "выбрать",
    "приходиться": "прийтись", "становиться": "стать", "возвращаться": "вернуться", "садиться": "сесть", "ложиться": "лечь", "уходить": "уйти", "уезжать": "уехать", "выходить": "выйти",
    "входить": "войти", "приносить_": "", "получаться": "получиться", "забирать": "забрать", "повторять": "повторить", "проверять": "проверить", "исправлять": "исправить", "сдавать": "сдать",
    "прибывать": "прибыть", "опаздывать": "опоздать", "успевать": "успеть", "знакомиться": "познакомиться", "договариваться": "договориться", "сообщать": "сообщить", "ремонтировать": "отремонтировать",
    "звать": "позвать", "ждать": "подождать", "смотреть": "посмотреть", "слушать": "послушать", "думать": "подумать", "искать": "найти", "кончаться": "кончиться", "начинаться": "начаться", "идти": "пойти", "ехать": "поехать", "встречаться": "встретиться",
    "отмечать": "отметить", "включать": "включить", "выключать": "выключить", "заряжать": "зарядить", "пересаживаться": "пересесть", "нажимать": "нажать", "вставлять": "вставить", "заполнять": "заполнить",
    "подписывать": "подписать", "записывать": "записать", "записываться": "записаться", "регистрироваться": "зарегистрироваться", "переводить": "перевести", "называть": "назвать", "подключать": "подключить",
    "чинить": "починить", "сохранять": "сохранить", "удалять": "удалить", "загружать": "загрузить", "скачивать": "скачать", "устанавливать": "установить", "отменять": "отменить", "переносить": "перенести",
    "предлагать": "предложить", "извиняться": "извиниться", "благодарить": "поблагодарить", "стирать": "постирать", "гладить": "погладить", "варить": "сварить", "жарить": "пожарить", "резать": "порезать",
    "вешать": "повесить", "будить": "разбудить", "кормить": "накормить", "умываться": "умыться", "завтракать": "позавтракать", "обедать": "пообедать", "ужинать": "поужинать", "обменивать": "обменять",
    "тратить": "потратить", "вспоминать": "вспомнить", "узнавать": "узнать", "проходить": "пройти", "сдавать_": "", "заваривать": "заварить", "устраивать": "устроить", "отдыхать": "отдохнуть",
    "фотографировать_": "", "сидеть_": "", "доставать": "достать", "получать_": "", "уставать": "устать", "передавать": "передать", "посылать_": "", "надевать_": "", "собирать": "собрать",
    "приготовлять": "приготовить", "бросать": "бросить", "ловить": "поймать", "бронировать_": "", "открываться": "открыться", "закрываться": "закрыться", "убираться": "убраться", "одалживать": "одолжить", "оставаться": "остаться", "готовиться": "подготовиться", "сворачивать": "свернуть", "перезагружать": "перезагрузить", "угощаться": "угоститься" };
  const HABIT = /^(immer|oft|manchmal|jeden|jede|jedes|meistens|normalerweise|täglich|selten|nie|always|often|sometimes|usually|every|never|rarely|regularly)$/i;
  const GOVV = { "принадлежать": "dat", "нравиться": "nom", "помогать": "dat", "помочь": "dat", "звонить": "dat", "позвонить": "dat", "отвечать": "dat", "ответить": "dat", "советовать": "dat", "благодарить": "acc", "верить": "dat",
    "мешать": "dat", "доверять": "dat", "учиться": "dat", "радоваться": "dat", "пользоваться": "ins", "заниматься": "ins", "интересоваться": "ins", "бояться": "gen", "желать": "gen", "пожелать": "gen", "ждать": "acc", "хотеть": "acc", "играть": "acc" };
  const isRelW = (k, tl) => tl === "de" ? /^PREL/.test(k.xp) || /^(PWAV|PWS)$/.test(k.xp) : /^(WDT|WP|WRB)$/.test(k.xp);
  const reflOf = (sP, f) => ({ я: /^(mich|mir)$/, ты: /^(dich|dir)$/, мы: /^uns$/, вы: /^euch$/ })[sP] ? ({ я: /^(mich|mir)$/, ты: /^(dich|dir)$/, мы: /^uns$/, вы: /^euch$/ })[sP].test(f) : false;
  const hasKein = (W, o, tl) => !!o && kids(W, o.i).some(k => (k.rel === "det" || k.rel === "advmod") && (tl === "de" ? /^(kein|nichts$)/.test(lo(k.f)) : /^(no)$/.test(lo(k.f))));
  const thereSubj = (W, ks) => ks.find(k => /^nsubj/.test(k.rel)) || null;
  async function objGender(env, C, o) { if (o.up === "PRON") { const p = (C.tl === "de" ? DE.pron : EN.pron)[lo(o.f)]; const P = PERS[p] || [3, "sing", "masc"]; return { g: P[2] || "masc", num: o.ft.Number === "Plur" || kids(C.W, o.i).some(k => /^(alle|all|beide|both)$/i.test(k.f)) ? "plur" : P[1] } }
    const I = o.up === "PROPN" ? await nameInfo(env, C, o) : await ruWord(env, C, o, "N"); const pl = o.ft.Number === "Plur" || C.tl === "en" && /S$/.test(o.xp) || (I && I.pl) || kids(C.W, o.i).some(k => k.rel === "nummod" && numWord(k, C.tl) > 1);
    return { g: I && I.g || "masc", num: pl ? "plur" : "sing" } }
  async function deCells(env, C, w) {      // клетки формы глагола по morph.js: pres.indicative.fs, past…, pt2, imp.s…
    if (w._cells) return w._cells; const L = await srcLex(env, C, w); let cells = [];
    try { const R = await env.M.analyze("de", w.f, env.load, L ? lo(L.lem) : undefined); for (const r of R) if (r.pos === "V") cells.push(...r.cells) } catch (e) { }
    w._cells = cells; return cells }
  async function deVerbAux(env, C, w) { const L = await srcLex(env, C, w); try { const R = await env.M.analyze("de", w.f, env.load, L ? lo(L.lem) : undefined); const r = R.find(x => x.pos === "V"); return r ? r.aux : null } catch (e) { return null } }
  async function pastForm(env, C, fin) { if (C.tl !== "de") return /VBD/.test(fin.xp); const c = await deCells(env, C, fin); return c.length ? c.every(x => /^past/.test(x)) : fin.ft.Tense === "Past" }
  async function modalWord(env, C, m, f, neg) {
    const l = m.l, tl = C.tl, ml = lo(m.w.f);
    let ru, V;
    const past = f.tense === "past";
    if (tl === "de" && f.man) { const pb = past ? " было" : ""; if (/^(können|dürfen)$/.test(l)) return neg ? "нельзя" + pb : "можно" + pb; if (/^(müssen|sollen)$/.test(l)) return (neg ? "не " : "") + "нужно" + pb }
    if (tl === "de") {
      if (/^(müssen|sollen)$/.test(l) || C.should && /^soll/.test(ml)) { const s = await shortAdj(env, "должный", f.g, f.num); return (neg ? "не " : "") + s + (past ? " " + await infl(env, "быть", f.num === "plur" ? "past plur" : `past ${f.g} sing`) : "") + (C.should && /^sollte/.test(ml) ? " бы" : "") }
      if (l === "dürfen" && neg) return "нельзя";
      if (/^(möchten|mögen)$/.test(l) || /^möcht/.test(ml)) { V = await ruInfo(env, "хотеть", "V"); const v = await verbForm(env, V, f); return (neg ? "не " : "") + v.v }
      ru = DE.modal[l] || "мочь";
    } else {
      if (/^(must|should|have)$/.test(ml) || ml === "ought") { const s = await shortAdj(env, "должный", f.g, f.num); return (neg ? "не " : "") + s + (ml === "should" ? "" : "") }
      ru = /^(can|could)$/.test(ml) ? "мочь" : /^(may|might)$/.test(ml) ? "мочь" : "мочь";
      if (ml === "could" && !past) { f = Object.assign({}, f, { tense: "past", cond: !past }) }
    }
    V = await ruInfo(env, ru, "V"); const v = await verbForm(env, V, f); return (neg ? "не " : "") + v.v;
  }
  async function predicate(env, C, h, s) {     // именная часть: nom (настоящее), ins (после «быть», «стать»), past
    const tl = C.tl, W = C.W;
    { const sj = W.find(x => x.h === h.i && /^nsubj/.test(x.rel)); const sf = sj ? lo(sj.f) : "";
      const gN = s.sP === "Вы" ? "plur" : s.sNum, gG = s.sP === "Вы" ? "masc" : s.sG, sh = async l => shortAdj(env, l, gG, gN);
      if (/^(voll|full)$/i.test(h.f)) { const dev = /^(handy|telefon|speicher|festplatte|akku|phone|memory)$/.test(sf), pl = /^(alles|platz|tisch|café|cafe|restaurant|hotel|everything|seat|table)$/.test(sf) || W.some(x => /^(hier|dort|da|here|there)$/i.test(x.f));
        const t = dev ? await sh("заполненный") : pl ? (sf === "alles" || sf === "everything" ? "занято" : await sh("занятый")) : null; if (t) return { nom: t, ins: t, past: t } }
      if (/^(allein|alleine|alone)$/i.test(h.f)) { const t = gN === "plur" ? "одни" : gG === "femn" ? "одна" : gG === "neut" ? "одно" : "один"; return { nom: t, ins: t, past: t } }
      if (/^(getrennt)$/i.test(h.f)) return { nom: "не вместе", ins: "не вместе", past: "не вместе" };
      if (/^(neu|new)$/i.test(h.f) && /^(was|what)$/.test(sf)) return { nom: "нового", ins: "нового", past: "нового" };
      if (/^(verwitwet|widowed)$/i.test(h.f)) { const t = gN === "plur" ? "вдовцы" : gG === "femn" ? "вдова" : "вдовец"; return { nom: t, ins: t, past: t } }
      if (/^(gestrichen|abgesagt|storniert|cancelled|canceled)$/i.test(h.f)) { const t = await sh("отменённый"); return { nom: t, ins: t, past: t, verb: 1 } }
      if (/^(afraid|scared)$/i.test(h.f)) { const of = kids(W, h.i).find(k => /^(obl|nmod|xcomp|advcl)/.test(k.rel) && kids(W, k.i).some(x => x.rel === "case" && /^of$/i.test(x.f)) || /^(obl|nmod)/.test(k.rel) && kids(W, k.i).some(x => x.rel === "case" && /^of$/i.test(x.f)));
        const per = s.sP === "я" ? 1 : s.sP === "ты" ? 2 : s.sP === "мы" ? 1 : s.sP === "вы" || s.sP === "Вы" ? 2 : 3; const vb = async t => (await verbForm(env, await ruInfo(env, "бояться", "V"), { per, num: gN, g: gG, tense: t })).v;
        const o = of ? (C.done.add(of.i), " " + await np(env, C, of, "gen")) : ""; const pr = await vb("pres") + o, ps = await vb("past") + o; return { nom: pr, ins: pr, past: ps, verb: 1 } }
      if (/^(ok|okay|o\.k\.)$/i.test(h.f)) { const fr = kids(W, h.i).filter(k => /^(nmod|obl)/.test(k.rel) && kids(W, k.i).some(x => x.rel === "case")); if (!fr.length) return { nom: "в порядке", ins: "в порядке", past: "в порядке" };
        let t = "нормально"; for (const k of fr) { C.done.add(k.i); t += " " + await pp(env, C, k) } return { nom: t, ins: t, past: t } }
      if (/^(dead|leer|flat)$/i.test(h.f) && /^(handy|telefon|akku|batterie|phone|battery|laptop|tablet|smartphone)$/.test(sf)) { const t = await sh("разряженный"); return { nom: t, ins: t, past: t } }
      if (/^(zu|auf)$/i.test(h.f) && h.up !== "VERB" && sf && !/^(es|das|it)$/.test(sf)) { const t = await sh(/^zu$/i.test(h.f) ? "закрытый" : "открытый"); return { nom: t, ins: t, past: t } }
      { const nk = Object.keys(NAT).find(k => lo(h.f).startsWith(k)); const person = /^(я|ты|он|она|мы|вы|Вы|они)$/.test(s.sP || "") || sj && /^(PROPN)$/.test(sj.up) || sj && sj.up === "NOUN" && (await ruWord(env, C, sj, "N") || {}).anim;
        if (nk && h.up === "ADJ" && person && !kids(W, h.i).some(x => x.rel === "advmod")) { const t = NAT[nk][gN === "plur" ? 2 : gG === "femn" ? 1 : 0]; return { nom: t, ins: await nounForm(env, await ruInfo(env, t, "N"), "ins", gN === "plur" ? "plur" : "sing"), past: t } } }
      if (/^(durstig|thirsty)$/i.test(h.f)) { const v = (await verbForm(env, await ruInfo(env, "хотеть", "V"), { per: s.sP === "я" ? 1 : s.sP === "ты" ? 2 : 3, num: gN, g: gG, tense: s.tense === "past" ? "past" : "pres" })).v + " пить"; return { nom: v, ins: v, past: v } }
      if (/^(hungrig|hungry)$/i.test(h.f)) { const t = await sh("голодный"); return { nom: t, ins: t, past: t } }
      if (/^(gratis|kostenlos|umsonst|free)$/i.test(h.f) && (/^(что|это|всё)$/.test(s.sP || "") || /^(was|das|alles|es|what|that|everything|it)$/.test(sf))) return { nom: "бесплатно", ins: "бесплатно", past: "бесплатно" };
      if (/^(gratis|kostenlos|umsonst|free)$/i.test(h.f)) { const t = await adjForm(env, "бесплатный", { cas: "nom", g: gG === "plur" ? "masc" : gG, num: gN }); return { nom: t, ins: await adjForm(env, "бесплатный", { cas: "ins", g: gG, num: gN }), past: t } }
      if (/^(kaputt|broken)$/i.test(h.f)) { const t = await sh("сломанный"); return { nom: t, ins: t, past: t } }
      if (/^(offen|open)$/i.test(h.f)) { const t = await sh("открытый"); return { nom: t, ins: t, past: t } } }
    if (tl === "de" && /sten$/i.test(h.f) && /^(ADJ|ADV)$/.test(h.up) && kids(W, h.i).some(x => x.rel === "case" && /^(an|am)$/i.test(x.f))) { const cf = /^(liebsten)$/i.test(h.f) ? "больше" : await cmpForm(env, C, Object.assign({}, h, { ft: Object.assign({}, h.ft, { Degree: "Cmp" }) })); if (cf) { const t = cf + " всего"; return { nom: t, ins: t, past: t } } }
    if (/^(weit|nah|far|near|close)$/i.test(h.f) && h.up === "ADJ") { const deg = []; for (const k of kids(W, h.i).filter(k => k.rel === "advmod")) { C.done.add(k.i); const t = await adverb(env, C, k); if (t) deg.push(t) } const t = (deg.length ? deg.join(" ") + " " : "") + (/^(weit|far)$/i.test(h.f) ? "далеко" : "близко"); return { nom: t, ins: t, past: t } }
    if (h.up === "ADJ" || h.up === "VERB" && (/PP$/.test(h.xp) || h._adjP) || h.up === "ADV" && /^ADJD$/.test(h.xp)) {
      let A = await ruWord(env, C, h, "A");
      if (h._adjP && (!A || A.pos !== "A")) { const e = await trForm(env, C.tl, h.f, "ADJ"); if (e) { const g = gloss(e[1]); for (const x of g) { const I = await ruInfo(env, x, "A"); if (I.pos === "A") { A = I; break } } } }
      if (h._adjP && A && A.pos === "A" && /(ный|тый)$/.test(A.l)) { const sh = await shortAdj(env, A.l, s.sP === "Вы" ? "masc" : s.sG, s.sP === "Вы" ? "plur" : s.sNum); return { nom: sh, ins: sh, past: sh } } const ad = "";
      if (!A) { C.unk.push(h.f); return { nom: h.f, ins: h.f, past: h.f } }
      { const cf = await cmpForm(env, C, h); if (cf) { C.cmp = 1; let by = "";   // «fünf Jahre älter» → «на пять лет старше»
          for (const k of kids(W, h.i).filter(k => /^(obl|nmod|obj|advmod)/.test(k.rel) && k.up === "NOUN" && !kids(W, k.i).some(x => x.rel === "case") && kids(W, k.i).some(x => x.rel === "nummod") && k.i < h.i)) { C.done.add(k.i); by = "на " + await np(env, C, k, "acc") + " " }
          return { nom: by + cf, ins: by + cf, past: by + cf, g: "neut" } } }
      const deg = []; for (const k of kids(W, h.i).filter(k => k.rel === "advmod" && /^(weniger|less|mehr|more)$/i.test(k.f) && k.i === h.i - 1)) { C.done.add(k.i); C.cmp = 1; deg.push(/^(weniger|less)$/i.test(k.f) ? "менее" : "более") }
      for (const k of kids(W, h.i).filter(k => k.rel === "advmod" && /^(sehr|so|zu|ganz|ziemlich|etwas|total|echt|richtig|wirklich|besonders|extrem|schön|very|so|too|quite|rather|really|pretty|extremely)$/i.test(k.f) && k.i === h.i - 1)) { C.done.add(k.i); const t = await adverb(env, C, k); if (t) deg.push(t) }
      const dg = deg.length ? deg.join(" ") + " " : "";
      if (C.cl && C.cl.dat) { const D = await ruWord(env, C, h, "D"); const d = D && (D.pos === "D" || D.pos === "S") ? D.l : (await shortAdj(env, A.l, "neut", "sing")); return { nom: dg + d, ins: dg + d, past: dg + d, g: "neut" } }
      if (s.sP === "это" || C.cl && C.cl.impers) { const D = await ruWord(env, C, h, "D"); const d = D && (D.pos === "D" || D.pos === "S") ? D.l : (await shortAdj(env, A.l, "neut", "sing")); return { nom: dg + d, ins: dg + d, past: dg + d, g: "neut" } }
      if (A.pos !== "A") return { nom: A.l, ins: A.l, past: A.l };
      const g = s.sP === "Вы" ? "plur" : s.sG, num = s.sNum;
      if (A.l === "усталый" || A.l === "уставший") { const v = await verbForm(env, await ruInfo(env, "устать", "V"), { tense: "past", g: g === "plur" ? "masc" : g, num }); const t = dg + v.v; return { nom: t, ins: t, past: t, verb: s.tense === "past" ? 1 : 0 } }
      if (SHORTP.has(A.l)) { const sh = dg + await shortAdj(env, A.l, g === "plur" ? "masc" : g, num); return { nom: sh, ins: sh, past: sh } }
      const nom = await adjForm(env, A.l, { cas: "nom", g, num }), ins = await adjForm(env, A.l, { cas: "ins", g, num });
      const add = "";
      return { nom: dg + nom + add, ins: dg + ins + add, past: dg + nom + add };
    }
    if (/^(an|aus|on|off)$/i.test(h.f) && h.up !== "VERB") { const on = /^(an|on)$/i.test(h.f); const t = await shortAdj(env, on ? "включённый" : "выключенный", s.sP === "Вы" ? "masc" : s.sG, s.sP === "Вы" ? "plur" : s.sNum); return { nom: t, ins: t, past: t } }
    if (/^(was|what)$/i.test(h.f) && h.up === "PRON") { const sj = W.find(x => x.h === h.i && /^nsubj/.test(x.rel)); if (sj && sj.up === "NOUN" && !/^(das|es|this|that|it)$/i.test(sj.f) && !W.some(y => y.h === sj.i && y.rel === "case")) { const I = await ruWord(env, C, sj, "N"); if (I && I.pos === "N" && !I.anim) { const t = await adjForm(env, "какой", { cas: "nom", g: I.g || "masc", num: s.sNum || "sing" }); return { nom: t, ins: t, past: t } } } }
    if (h._wq) { const pl = s.sNum === "plur"; return { nom: pl ? "сколько стоят" : "сколько стоит", ins: pl ? "сколько стоят" : "сколько стоит", past: pl ? "сколько стоили" : "сколько стоило" } }
    if (h.up === "ADV" || h.up === "ADP") { const t = await adverb(env, C, h, { pred: 1 }); return { nom: t || h.f, ins: t || h.f, past: t || h.f } }
    // существительное / местоимение / предложная группа
    const hasCase = kids(W, h.i).some(k => k.rel === "case");
    if (hasCase) { const t = await pp(env, C, h, { pred: 1 }); return { nom: t, ins: t, past: t } }
    const nom = await np(env, C, h, "nom", { pred: 1 }), ins = await np(env, C, h, "ins", { pred: 1 });
    const I = h.up === "NOUN" ? await ruWord(env, C, h, "N") : null;
    return { nom: (C.sDash && !/^(я|ты|он|она|оно|мы|вы|они|это)$/i.test(s.sP || "") ? "— " : "") + nom, ins, past: ins, g: I && I.g };
  }
  async function cmpForm(env, C, w) {        // сравнительная степень: kälter → холоднее, better → лучше
    const tl = C.tl; let cmp = w.ft && w.ft.Degree === "Cmp" || tl === "en" && /^(JJR|RBR)$/.test(w.xp);
    if (!cmp && /er$/.test(lo(w.f))) { try { const R = await env.M.analyze(tl, w.f, env.load); cmp = R.some(x => x.pos === "A" && x.cells.some(c => /^com|^cmp$/.test(c))) } catch (e) { } }
    if (!cmp && kids(C.W, w.i).some(x => /^(more|mehr)$/i.test(x.f) && x.i < w.i)) { cmp = true; w._more = 1 }
    if (!cmp) return null;
    let base = null; if (!w._more) try { const R = await env.M.analyze(tl, w.f, env.load); const r = R.find(x => x.pos === "A"); if (r) base = r.l } catch (e) { }
    if (tl === "en" && /ly$/.test(lo(w.f))) base = lo(w.f).replace(/ily$/, "y").replace(/ly$/, "");
    const L = base ? await ruWord(env, C, w, "A", null, base) : await ruWord(env, C, w, "A"); if (!L || L.pos !== "A") return null;
    const f = COMPX[L.l] || await infl(env, L.l, "COMP"); return f || L.l.replace(/(ый|ий|ой)$/, "ее") }
  const COMPX = { "высокий": "выше", "хороший": "лучше", "плохой": "хуже", "большой": "больше", "маленький": "меньше", "низкий": "ниже", "долгий": "дольше", "далекий": "дальше", "далёкий": "дальше",
    "близкий": "ближе", "дорогой": "дороже", "молодой": "моложе", "старый": "старше", "ранний": "раньше", "поздний": "позже", "короткий": "короче", "громкий": "громче", "тихий": "тише", "легкий": "легче",
    "лёгкий": "легче", "широкий": "шире", "узкий": "уже", "простой": "проще", "частый": "чаще", "редкий": "реже", "сладкий": "слаще", "жаркий": "жарче", "мягкий": "мягче", "глубокий": "глубже",
    "чистый": "чище", "богатый": "богаче", "толстый": "толще", "твердый": "твёрже", "крепкий": "крепче", "много": "больше", "мало": "меньше", "хорошо": "лучше", "плохо": "хуже", "рано": "раньше", "поздно": "позже" };
  async function adverb(env, C, k, actx) {
    actx = actx || {};
    if (!actx.noCj) { const cj = kids(C.W, k.i).filter(x => x.rel === "conj" && /^(ADV|ADJ)$/.test(x.up) && x.i - k.i <= 3 && kids(C.W, x.i).some(y => y.rel === "cc") && kids(C.W, x.i).every(y => /^(cc|punct)$/.test(y.rel))); if (cj.length) { let t = await adverb(env, C, k, Object.assign({}, actx, { noCj: 1 })); for (const x of cj) { const cc = kids(C.W, x.i).find(y => y.rel === "cc"); C.done.add(x.i); const u = await adverb(env, C, x, { noCj: 1 }); if (u) t = (t || "") + " " + (cc ? ccWord(cc, C.tl) : "и") + " " + u } return t } }
    { const hd0 = C.W.find(x => x.i === k.h); if (/^(weniger|less|mehr|more)$/i.test(k.f) && hd0 && hd0.up === "ADJ" && hd0.i === k.i + 1 && C.W.some(x => x.h === hd0.i && x.rel === "cop")) return "" }
    if (/^(später|früher|later|earlier)$/i.test(k.f) && !kids(C.W, k.i).length && !C.W.some(x => /^(als|than)$/i.test(x.f))) return /^(später|later)$/i.test(k.f) ? "позже" : "раньше";
    { const cf = await cmpForm(env, C, k); if (cf) { C.cmp = 1; return cf } }
    const f = lo(k.f), tl = C.tl;
    if (k._wq) return "сколько";
    if (tl === "en" && f === "home") { const hv = C.W.find(x => x.i === k.h); if (hv && /^(stay|stayed|stays|staying|be|is|am|are|was|were|work|works|worked|sit|sits|live|lives|lived)$/i.test(hv.f) || C.W.some(x => /^(stay|stayed|stays|is|am|are|was|were)$/i.test(x.f) && x.i === k.i - 1)) return "дома" }
    if (/^(weg|away)$/i.test(k.f) && C.W.some(x => /^(weit|far)$/i.test(x.f))) return "";
    if (/^(selbst|selber|myself|yourself|himself|herself|ourselves|themselves)$/.test(f) && k.rel === "advmod" && C.cl) { const c = C.cl; return c.sNum === "plur" || c.subjP === "Вы" ? "сами" : c.sG === "femn" ? "сама" : c.sG === "neut" ? "само" : "сам" }
    if (f === "erst") { const nx = C.W.find(x => x.i === k.i + 1); if (nx && (/^(seit|um|ab|nach|morgen|übermorgen|heute|gestern|nächst|jetzt|in|am|im|mit|vor|wenn|als)/i.test(nx.f) || nx.up === "NUM")) return "только" }
    { const cs = kids(C.W, k.i).find(x => x.rel === "case" && /^(seit|ab|bis)$/i.test(x.f)); if (cs && /^(gestern|heute|vorgestern|morgen|jetzt)$/i.test(k.f)) return { seit: { gestern: "со вчерашнего дня", heute: "с сегодняшнего дня", vorgestern: "с позавчерашнего дня", jetzt: "с этих пор" }, ab: { heute: "с сегодняшнего дня", morgen: "с завтрашнего дня", jetzt: "с этого момента" }, bis: { morgen: "до завтра", heute: "до сегодняшнего дня", jetzt: "до сих пор" } }[lo(cs.f)][f] || null }
    if (tl === "de" && f === "nicht") return null;
    if (tl === "de" && /^(gern|gerne)$/.test(f)) return null;
    if (tl === "en" && /^(not|n't)$/.test(f)) return null;
    if (tl === "en" && f === "where" && C.W.some(x => lo(x.f) === "from" && !kids(C.W, x.i).length && x.i > k.i)) { C.fromW = 1; return "откуда" }
    if (tl === "en" && /^(little|lot|bit)$/.test(f) && kids(C.W, k.i).some(x => /^a$/i.test(x.f))) return f === "lot" ? "много" : "немного";
    if (tl === "en" && f === "where" && C.W.some(x => lo(x.f) === "to" && !kids(C.W, x.i).length && x.i > k.i)) return "куда";
    if (k.rel === "discourse" || INTJ.test(k.f) && k.i === C.first) { const D = { ja: "да", nein: "нет", oh: "о", ach: "ах", hallo: "привет", hey: "эй", tja: "ну", na: "ну", okay: "хорошо", ok: "хорошо", danke: "спасибо", yes: "да", no: "нет", hello: "привет", hi: "привет", well: "ну", wow: "ого", thanks: "спасибо", entschuldigung: "извините", sorry: "извините", verzeihung: "простите", excuse: "извините" }[f]; if (D) { C.intj = 1; return D + "," } }
    if (tl === "de" && /^(ja|doch|mal|denn|halt|eben|wohl)$/.test(f) && k.up !== "INTJ") return f === "doch" ? "" : "";
    if (tl === "de" && f === "ja" && k.i !== C.first) return "";
    const hd = C.W.find(x => x.i === k.h);
    const nx = C.W.find(x => x.i === k.i + 1);
    if (/^(richtig|echt|total|voll|wirklich|really|so)$/.test(f) && (hd && /^(ADJ|ADV)$/.test(hd.up) && hd.i > k.i || nx && /^(ADJ|ADV)$/.test(nx.up) && /^(ADJD|ADV|JJ|RB)$/.test(nx.xp))) return f === "so" ? "так" : "очень";
    if (/^(ziemlich|pretty|quite|rather)$/.test(f)) return "довольно";
    if (/^(weniger|less)$/.test(f) && hd && hd.up === "ADJ" && hd.i === k.i + 1) return "";
    if (tl === "de" && f === "dann" && hd && hd.xp === "VVIMP") return "тогда";
    if (tl === "de" && f === "dafür" && C.W.some(x => (x.i === k.i - 1 && (x.f === "," || /^(aber|und)$/i.test(x.f))))) return "зато";
    if (tl === "de" && /^(PROAV|PAV)$/.test(k.xp) && own(PAVM, f) && !/^(darum|deswegen|deshalb|trotzdem|danach)$/.test(f)) return f === "dabei" && hd && /^(haben|hat|hast|habe|hatte|hatten)$/i.test(hd.f) ? "с собой" : PAVM[f];
    if (tl === "de" && /^(heiß|kalt|warm)$/.test(f) && hd && /^(wasch|gewaschen|wäsch|spül|gespült)/i.test(hd.f)) return { heiß: "в горячей воде", kalt: "в холодной воде", warm: "в тёплой воде" }[f];
    if (/^(allein|alleine|alone)$/.test(f) && hd && /^(VERB)$/.test(hd.up) && !/^(wohn|leb|bleib|sitz|reis|fahr|geh|lieg|steh|warte|live|stay|sit|travel|go|went|walk|wait|feel|fühl)/i.test(hd.f)) { const cl = C.cl || {}; return cl.sP === "Вы" || cl.sNum === "plur" ? "сами" : cl.sG === "femn" ? "сама" : "сам" }
    if (/^(allein|alleine|alone)$/.test(f)) { const cl = C.cl || {}; return cl.sP === "Вы" || cl.sNum === "plur" ? "одни" : cl.sG === "femn" ? "одна" : "один" }
    if (tl === "de" && f === "gleich" && nx && (nx.up === "ADP" || /^(da|hier|dort|links|rechts|neben|nebenan|um|danach|morgen|heute|nach)$/i.test(nx.f))) return "сразу";
    if (tl === "en" && f === "right" && nx && /^(now|away|here|there|after|before|next)$/i.test(nx.f)) return "прямо";
    if (/^(schön)$/.test(f) && C.W.some(x => x.i === k.i - 1 && /^bitte$/i.test(x.f))) return "";
    if (/^(schön)$/.test(f) && (hd && hd.up === "ADJ" && hd.i > k.i || nx && nx.up === "ADJ" && nx.i === k.i + 1)) return "приятно";
    if (/^(too|zu)$/.test(f) && nx && /^(ADJ|ADV)$/.test(nx.up) && nx.i === k.i + 1) return "слишком";
    const sub = actx.pred ? [] : kids(C.W, k.i).filter(x => x.rel === "advmod" && !/^(more|mehr)$/i.test(x.f) || x.rel === "advmod" && /^(more|mehr)$/i.test(x.f) && !k._more); let pre = ""; for (const x of sub) { const A = await adverb(env, C, x); if (A) pre += A + " " }
    const nm = actx.pred ? [] : kids(C.W, k.i).filter(x => x.rel === "obl" || x.rel === "nmod"); let post = ""; for (const x of nm) post += " " + await pp(env, C, x);
    const A = await ruWord(env, C, k, "D");
    if (!A) { if (/^[A-ZÄÖÜ]/.test(k.f) && k.i !== C.first) return k.f; C.unk.push(k.f); return k.f }
    if (A.empty) return "";
    let t = A.pos === "A" ? (await shortAdj(env, A.l, "neut", "sing")) : A.l;
    return (pre + t + post).trim();
  }
  async function timeNP(env, C, k) {      // jeden Tag → каждый день; nächste Woche → на следующей неделе
    const f = lo(k.f), dets = kids(C.W, k.i).map(x => lo(x.f));
    if (/^(mal|time)$/.test(f) && dets.some(d => /^(nächst|next|letzt|last|dies|this|erst|first)/.test(d))) { const d = dets.find(d => /^(nächst|next|letzt|last|dies|this|erst|first)/.test(d)); return "в " + (/^(nächst|next)/.test(d) ? "следующий" : /^(letzt|last)/.test(d) ? "прошлый" : /^(erst|first)/.test(d) ? "первый" : "этот") + " раз" }
    if (dets.some(d => /^(nächst|next)/.test(d))) { const I = await ruWord(env, C, k, "N"); if (I && I.pos === "N") { const g = I.g; return (g === "femn" ? "на следующей " : "в следующем ") + (await nounForm(env, I, "loc2", "sing") || await nounForm(env, I, "loc", "sing")) } }
    if (dets.some(d => /^(letzt|last)/.test(d))) { const I = await ruWord(env, C, k, "N"); if (I && I.pos === "N") { const g = I.g; return (g === "femn" ? "на прошлой " : "в прошлом ") + (await nounForm(env, I, "loc2", "sing") || await nounForm(env, I, "loc", "sing")) } }
    if (dets.some(d => /^(dies|this)/.test(d))) { const I = await ruWord(env, C, k, "N"); if (I && I.pos === "N") { const g = I.g; if (own(PARTDAY, N(I.l))) return /^(утро|вечер|день)$/.test(N(I.l)) ? "сегодня " + PARTDAY[N(I.l)] : (g === "femn" ? "этой " : "этим ") + await nounForm(env, I, "ins", "sing"); return (g === "femn" ? "на этой " : "в этом ") + (await nounForm(env, I, "loc2", "sing") || await nounForm(env, I, "loc", "sing")) } }
    const I = await ruWord(env, C, k, "N");
    { const d = kids(C.W, k.i).find(x => DAYRE.test(x.f)); if (d && I && own(PARTDAY, N(I.l))) { const D = await ruWord(env, C, d, "N"); if (D) return "в " + await nounForm(env, D, "acc", "sing") + " " + PARTDAY[N(I.l)] } }
    if (I && own(PARTDAY, N(I.l)) && !dets.length) return PARTDAY[N(I.l)];
    if (I && DAYS.has(N(I.l))) return (dets.some(d => /^(jed|every|each)/.test(d)) ? "" : "в ") + await np(env, C, k, "acc");
    return np(env, C, k, "acc");
  }
  async function markWord(env, C, k, h) {
    const f = lo(k.f);
    const M = { dass: "что", weil: "потому что", wenn: "если", als: "когда", ob: "ли", obwohl: "хотя", damit: "чтобы", bevor: "перед тем как", nachdem: "после того как", während: "пока", bis: "пока не",
      seit: "с тех пор как", seitdem: "с тех пор как", sodass: "так что", um: "чтобы", ohne: "не", zu: "", falls: "если", da: "так как", wie: "как", "so dass": "так что",
      that: "что", because: "потому что", if: "если", when: "когда", while: "пока", although: "хотя", before: "перед тем как", after: "после того как", until: "пока не", since: "так как", so: "так что", whether: "ли", as: "так как", than: "чем", to: "" };
    if (f === "wenn" && C.past) return "когда";
    if (f === "zu" || f === "to") return "";
    return own(M, f) ? M[f] : f;
  }

  const INTJ = /^(ja|nein|oh|ach|hallo|hey|tja|na|okay|ok|danke|yes|no|oh|hello|hi|well|wow|thanks|entschuldigung|verzeihung|sorry)$/i;
  /* поправки разбора: артикль / притяжательное / прилагательное, приклеенное к глаголу, — к следующему существительному */
  function fixTree(W, tl) {
    const byI = i => W.find(x => x.i === i);
    for (const w of W) { const nx = byI(w.i + 1); if (nx && KINT[lo(w.f)] && tl === "de" && own(LEX.de, nx.f) && /^flat/.test(nx.rel) && nx.h === w.i) { const v = byI(w.h); let vv = v; while (vv && !/^(VERB|AUX)$/.test(vv.up)) vv = byI(vv.h); if (vv) { nx.h = vv.i; nx.rel = "obj"; nx.up = "NOUN" } continue }
      if (!nx || !KINT[lo(w.f)] || !/^[A-ZÄÖÜ]/.test(nx.f) || nx.up !== "PROPN" && !(nx.up === "NOUN" && tl === "de" && !/^(Oma|Opa|Tante|Onkel)$/.test(nx.f) && false)) continue;
      if (nx.h === w.i) { nx.h = w.h; nx.rel = w.rel; for (const y of W) if (y.h === w.i && y !== nx) y.h = nx.i } w.h = nx.i; w.rel = "flat:title"; w.up = "NOUN" }
    for (const w of W) { if (tl === "de" && /^VV(FIN|IMP|INF|PP|IZU)$/.test(w.xp) && !/^(VERB|AUX)$/.test(w.up)) w.up = "VERB"; if (w.up === "VERB" && /^(ADJD|ADJA|JJ|JJR)$/.test(w.xp)) w.up = "ADJ"; if (tl === "de" && w.up === "VERB" && /^(VV|VA)/.test(w.xp) === false && /^ADV$/.test(w.xp)) w.up = "ADV" }
    if (tl === "de") for (const w of W) { const nx = W.find(x => x.i === w.i + 1); if (/^(euer|eure|euren|eurem|eurer|eures)$/i.test(w.f) && w.up !== "DET" && nx && /^(NOUN|PROPN)$/.test(nx.up)) { w.up = "DET"; w.xp = "PPOSAT"; w.rel = "det"; w.h = nx.i; if (nx.up === "PROPN" && /^NE$/.test(nx.xp) && !COUNTRY[nx.f]) nx.up = "NOUN" } }
    if (tl === "de") for (const w of W) if (w.up === "PROPN" && (w.xp === "NN" || W.some(x => x.h === w.i && x.rel === "det" && x.xp === "ART") && !W.some(x => x.h === w.i && /^flat/.test(x.rel)) && !COUNTRY[w.f])) w.up = "NOUN";
    // два подлежащих у одного глагола: «die du suchst», «Drei Sprachen spricht Sofia» — подлежащее то, что согласуется с глаголом; другое — дополнение
    for (const v of W) { const S = W.filter(x => x.h === v.i && x.rel === "nsubj"); if (S.length !== 2) continue;
      const vf = [v, ...W.filter(x => x.h === v.i && /^aux/.test(x.rel))].find(x => isFin(x, tl)) || v, vs = lo(vf.f);
      const vPl = tl === "de" ? /(en|n)$/.test(vs) && !/^(ist|hat|war|kann|muss|will|darf|soll|wird|mag|weiß)$/.test(vs) || /^(sind|seid)$/.test(vs) : /^(are|were|have|do)$/.test(vs) || vf.xp === "VBP";
      const v2 = tl === "de" && /st$/.test(vs), v1 = tl === "de" && /e$/.test(vs) && !vPl;
      const agree = x => { const f = lo(x.f); if (x.xp === "PRELS" || /^(PRELS|WDT|WP)$/.test(x.xp)) return 0;
        if (v2) return /^(du)$/.test(f) ? 3 : 0; if (v1) return /^(ich)$/.test(f) ? 3 : 0;
        if (x.up === "PRON" && /^PPER|PRP/.test(x.xp)) return (vPl ? /^(wir|sie|ihr|we|they|you)$/i.test(f) : /^(er|sie|es|he|she|it)$/.test(f)) ? 3 : 0;
        const pl = x.ft.Number === "Plur" || W.some(y => y.h === x.i && y.rel === "conj"); return pl === vPl ? 2 : 0 };
      if (S.some(x => x.i === (W[0] || {}).i && (W[1] || {}).f === ",")) continue;
      const es = S.find(x => tl === "de" && lo(x.f) === "es"); if (es && /^(gibt|gab|gäbe|geben|gegeben)$/i.test(vf.f)) { for (const x of S) if (x !== es) x.rel = "obj"; continue }
      if (es && es.i === (W[0] || {}).i && v.i > es.i) { es.rel = "expl"; es._esInv = 1; continue } if (es) { es.rel = "obj"; continue }
      const [a, b] = S; const sa = agree(a), sb = agree(b); if (sa === sb) continue; const o = sa > sb ? b : a; o.rel = "obj" }
    // подлежащее и дополнение по числу глагола: «Diese Show lieben viele Zuschauer» — подлежащее «Zuschauer»
    if (tl === "de") for (const v of W) { const S = W.filter(x => x.h === v.i && x.rel === "nsubj"), O = W.filter(x => x.h === v.i && x.rel === "obj"); if (S.length !== 1 || O.length !== 1) continue;
      const [a] = S, [b] = O; if (a.up !== "NOUN" || b.up !== "NOUN" || a.ft.Case === "Nom" && b.ft.Case === "Acc" && W.some(x => x.h === b.i && x.rel === "det" && /^(den|einen|keinen|meinen|deinen|seinen|ihren|unseren|diesen)$/i.test(x.f))) continue;
      const vfx = [v, ...W.filter(x => x.h === v.i && /^aux/.test(x.rel))].find(x => isFin(x, tl)); if (!vfx) continue; const vs = lo(vfx.f);
      const vPl = /(en|n)$/.test(vs) && !/^(ist|hat|war|kann|muss|will|darf|soll|wird|mag|weiß)$/.test(vs), pl = x => x.ft.Number === "Plur" || W.some(y => y.h === x.i && y.rel === "conj");
      if (pl(a) !== vPl && pl(b) === vPl && b.i > vfx.i) { a.rel = "obj"; b.rel = "nsubj" } }
    if (tl === "de") { const r = W.find(x => x.h === 0); if (r) for (const w of W) { const hd = byI(w.h); if (w.rel === "advmod" && /^(heute|morgen|gestern|jetzt|dann|bald|übermorgen)$/i.test(w.f) && hd && hd.up === "NOUN" && hd !== r && /^(nmod|obl)/.test(hd.rel) && w.i < hd.i - 1) { w.h = r.i } } }
    if (tl === "en") for (const w of W) if (/^(tonight|today|tomorrow|yesterday)$/i.test(w.f) && /^(obj|obl|obl:tmod|obl:npmod|nmod:tmod)$/.test(w.rel) && !W.some(x => x.h === w.i)) { w.up = "ADV"; w.rel = "advmod" }
    if (tl === "en") { const r = W.find(x => x.h === 0); if (r && r.up === "NOUN" && /^VB[ZDP]$/.test(r.xp)) { r.up = "VERB"; for (const x of W) if (x.h === r.i && x.rel === "compound" && x.up === "NOUN") x.rel = "nsubj" } }   // «My neck hurts»
    if (tl === "de") for (const w of W) { const nx = W.find(x => x.i === w.i + 1); if (w.up === "DET" && /^(nsubj|obj|iobj)$/.test(w.rel) && nx && nx.up === "NOUN" && nx.h === w.h && /^(mein|dein|sein|ihr|unser|euer|eu)/i.test(w.f)) { w.rel = "det"; w.h = nx.i; w.xp = "PPOSAT" } }
    if (tl === "en") { const r = W.find(x => x.h === 0), f0 = W.find(x => x.up !== "PUNCT");
      // «Shake hands with him»: глагол в начале, приклеенный к существительному, — сказуемое
      if (r && r.up === "NOUN" && f0 && f0.h === r.i && f0.xp === "VB" && /^(compound|amod)$/.test(f0.rel)) { f0.h = 0; f0.rel = "root"; r.h = f0.i; r.rel = "obj"; for (const x of W) if (x.h === r.i && /^(nmod|obl)/.test(x.rel) && x.i > r.i) { x.h = f0.i; x.rel = "obl" } }
      // «get along», «get on» (ладить) — частица глагола
      for (const x of W) { const v = W.find(y => y.i === x.i - 1); if (v && v.up === "VERB" && x.h === v.i && x.rel === "advmod" && /^(along)$/i.test(x.f)) x.rel = "compound:prt" }
      // «he does math»: do — сказуемое, если нет другого глагола
      { const r = W.find(x => x.h === 0); const d = r && W.find(x => x.h === r.i && /^aux/.test(x.rel) && /^(do|does|did)$/i.test(x.f)); if (r && d && /^(NOUN|PROPN)$/.test(r.up) && !W.some(x => x.h === r.i && x.rel === "cop")) {
        d.h = 0; d.rel = "root"; d.up = "VERB"; r.h = d.i; r.rel = "obj"; for (const x of W) if (x !== r && x.h === r.i && (/^(nsubj|obl|advmod|punct|advcl|aux|mark|cc|discourse|vocative)/.test(x.rel) || /^nmod/.test(x.rel) && W.some(y => y.h === x.i && y.rel === "case" && /^(with|on|at|in|for|after|before)$/i.test(y.f)))) { x.h = d.i; if (/^nmod/.test(x.rel)) x.rel = "obl" } } }
      // «each other»: other — главное, each — при нём
      for (const x of W) { const nx = W.find(y => y.i === x.i + 1); if (/^each$/i.test(x.f) && nx && /^other$/i.test(nx.f)) { if (x.h !== nx.i) { nx.h = x.h === nx.i ? nx.h : x.h; nx.rel = x.rel; for (const y of W) if (y.h === x.i) y.h = nx.i } nx.up = "NOUN"; nx.xp = "NN"; x.h = nx.i; x.rel = "det" } }
      // «outside the cinema»: outside / inside / near перед существительным — предлог
      for (const x of W) { if (!/^(outside|inside|near|behind|opposite)$/i.test(x.f) || x.rel === "case") continue; let j = x.i + 1, nx = W.find(y => y.i === j); while (nx && /^(DET|ADJ|NUM)$/.test(nx.up)) { j++; nx = W.find(y => y.i === j) } if (!nx || !/^(NOUN|PROPN)$/.test(nx.up)) continue;
        if (nx.h === x.i) { nx.h = x.h; nx.rel = x.rel === "advmod" ? "obl" : x.rel } for (const y of W) if (y.h === x.i && y !== nx) y.h = nx.i; x.up = "ADP"; x.xp = "IN"; x.h = nx.i; x.rel = "case" }
      // «Who takes sugar?»: дополнение, размеченное как xcomp
      for (const x of W) { const v = W.find(y => y.i === x.h); if (x.rel === "xcomp" && x.up === "ADJ" && v && /^(take|takes|took|taking|want|wants|need|needs|have|has|like|likes)$/i.test(v.f) && !W.some(y => y.h === x.i)) { x.up = "NOUN"; x.rel = "obj" } }
      // «talking to café workers»: слово с é после to — не глагол
      for (const x of W) { const pv = W.find(y => y.i === x.i - 1), nx = W.find(y => y.i === x.i + 1); if (x.up === "VERB" && /[éèêàç]/.test(x.f) && pv && /^to$/i.test(pv.f) && nx && nx.up === "NOUN") { x.up = "NOUN"; x.xp = "NN"; if (x.h !== nx.i) { nx.h = x.h; nx.rel = "obl" } for (const y of W) if (y.h === x.i && y !== nx) y.h = nx.i; x.h = nx.i; x.rel = "compound"; pv.up = "ADP"; pv.xp = "IN"; pv.h = nx.i; pv.rel = "case" } }
      // «speak slower»: сравнительная степень наречия после глагола
      for (const x of W) { const v = W.filter(y => y.i < x.i && y.up === "VERB" && x.i - y.i <= 3).pop(); if (/^(slower|faster|louder|quieter|clearer)$/i.test(x.f) && v && x.up !== "ADV") { for (const y of W) if (y.h === x.i) y.h = v.i; x.h = v.i; x.rel = "advmod"; x.up = "ADV"; x.xp = "RBR"; x.ft = { Degree: "Cmp" } } }
      // «do you know who that is?»: who — сказуемое придаточного
      for (const x of W) { if (!/^(who|what)$/i.test(x.f) || x.rel !== "obj") continue; const sj = W.find(y => y.h === x.i && /^nsubj/.test(y.rel)), cp = W.find(y => y.h === x.i && y.rel === "cop"); if (sj && cp) x.rel = "ccomp" }
      // «right now»: right — при now
      for (const x of W) { const nx = W.find(y => y.i === x.i + 1); if (/^right$/i.test(x.f) && nx && /^(now|away|here|there)$/i.test(nx.f)) { x.up = "ADV"; x.rel = "advmod"; x.h = nx.i; x.xp = "RB" } }
      // «Excuse me, …», «Sorry, …» — вводное
      { const f0 = W[0], f1 = W[1], f2 = W[2]; if (f0 && /^(sorry|excuse)$/i.test(f0.f) && (f1 && f1.f === "," || f2 && f2.f === "," && /^me$/i.test(f1.f)) && f0.h !== 0) { f0.rel = "discourse"; f0.up = "INTJ"; f0._ex = 1 } } }
    if (tl === "de") {
      // «Dann schreib mir später»: глагол-основа без подлежащего — повелительное
      { const r = W.find(x => x.h === 0); if (r && r.up === "VERB" && !W.some(x => x.h === r.i && /^nsubj/.test(x.rel)) && /^(schreib|komm|geh|mach|sag|frag|hör|schau|nimm|gib|hilf|ruf|bring|zeig|wart|kauf|trink|iss|setz|bleib|lern|denk|vergiss|sieh|lies|stell|leg|öffne|schließ|erzähl|sprich|antworte|meld|melde|schick|hol|bezahl|zahl|probier|versuch|ruh|ruhe|warte|fahr|lauf|koch|spiel|such|nimm|lass|pass|bitte)$/i.test(r.f)) { r.xp = "VVIMP"; r.ft = Object.assign({}, r.ft, { Mood: "Imp", VerbForm: "Fin" }) } }
      // «kälter als heute»: als перед словом без глагола — предлог сравнения
      for (const x of W) { const hd = byI(x.h); if (/^als$/i.test(x.f) && x.xp === "KOKOM" && x.rel === "mark" && hd && /^(ADV|NOUN|PROPN|PRON)$/.test(hd.up) && !W.some(y => y.h === hd.i && /^(cop|nsubj|aux)/.test(y.rel))) { x.rel = "case"; x.up = "ADP"; if (/^(advcl|advmod)$/.test(hd.rel)) hd.rel = "obl" } }
      // «…, wann Olena und Sami zusammen lernen»: «инфинитив» с подлежащим — личная форма
      for (const v of W) if (v.xp === "VVINF" && W.some(x => x.h === v.i && /^nsubj/.test(x.rel) && (/^(NOUN|PROPN)$/.test(x.up) || /^(wir|sie)$/i.test(x.f))) && !W.some(x => x.h === v.i && (/^aux/.test(x.rel) || /^zu$/i.test(x.f))) && W.some(x => x.h === v.i && (x.rel === "mark" || /^(PWAV|PWS)$/.test(x.xp)))) { v.xp = "VVFIN"; v.ft = Object.assign({}, v.ft, { VerbForm: "Fin", Mood: "Ind", Number: "Plur", Person: "3" }) }
      // «… fährt langsam hoch»: hoch при fahren — отделяемая приставка
      for (const x of W) { const v = byI(x.h); if (/^hoch$/i.test(x.f) && v && /^(fährt|fahre|fährst|fahren|fuhr)$/i.test(v.f) && !W.some(y => y.h === x.i) && x.i > v.i) { x.rel = "compound:prt"; x.xp = "PTKVZ" } }
      // «Du hilfst ihr oft»: ihr при другом подлежащем — дательный «ей»
      for (const x of W) { if (x.f !== "ihr" || x.up !== "PRON") continue; const v = byI(x.h); if (v && W.some(y => y.h === v.i && y !== x && /^nsubj/.test(y.rel))) { x.ft = Object.assign({}, x.ft, { Case: "Dat" }); if (/^nsubj/.test(x.rel)) x.rel = "iobj" } }
      // «Du siehst aus wie …»: aus при sehen — отделяемая приставка
      for (const x of W) { const v = byI(x.h); if (/^aus$/i.test(x.f) && v && /^(sieht|siehst|sehe|sehen|seht|sah|sahst|sahen|saht)$/i.test(v.f) && !W.some(y => y.h === x.i) && x.i > v.i) { x.rel = "compound:prt"; x.up = "ADP"; x.xp = "PTKVZ" } }
      // «Entschuldigung, …» — вводное
      { const f0 = W[0], f1 = W[1]; if (f0 && f1 && /^(entschuldigung|sorry|verzeihung)$/i.test(f0.f) && f1.f === ",") { const r = W.find(x => x.h === 0); if (r && r !== f0) { f0.h = r.i; f0.rel = "discourse"; f0.up = "INTJ" } } }
      // «Am Freitag essen alle Pizza»: «alle» при глаголе во мн. ч. и существительном в ед. ч. — подлежащее
      for (const v of W) { const S = W.filter(x => x.h === v.i && x.rel === "nsubj"); if (S.length !== 1 || S[0].up !== "NOUN" || S[0].ft.Number === "Plur" || S[0].i < v.i) continue; const a = W.find(x => x.h === S[0].i && /^(alle|beide)$/i.test(x.f) && x.i === S[0].i - 1); if (!a) continue;
        const vf = [v, ...W.filter(x => x.h === v.i && /^aux/.test(x.rel))].find(x => isFin(x, tl)) || v; if (!/(en|n)$/.test(lo(vf.f)) || /^(ist|hat)$/.test(lo(vf.f))) continue;
        if (/(en|er|e|s|n)$/.test(lo(S[0].f)) && !/^(pizza|suppe|torte|milch|musik)$/i.test(S[0].f)) continue;
        a.h = v.i; a.rel = "nsubj"; a.up = "PRON"; a.xp = "PIS"; S[0].rel = "obj" }
      // «oder weckt dich Musik?»: местоимение в вин. / дат. п. не подлежащее; существительное-дополнение — подлежащее
      for (const v of W) { if (W.some(x => x.h === v.i && /^nsubj/.test(x.rel)) || !isFin(v, tl)) continue; const pr = W.find(x => x.h === v.i && /^(obj|iobj|obl)/.test(x.rel) && /^(mich|dich|uns|euch|ihn|mir|dir|ihm)$/i.test(x.f)); if (!pr) continue;
        const nn = W.find(x => x.h === v.i && /^(obj|obl)/.test(x.rel) && /^(NOUN|PROPN)$/.test(x.up) && !W.some(y => y.h === x.i && y.rel === "case") && x.i > pr.i); if (nn && /t$/.test(lo(v.f))) nn.rel = "nsubj" }
      // «Könnten Sie uns … einen Kontakt geben?»: uns / euch при дополнении-существительном — дательный
      for (const v of W) { const pr = W.find(x => x.h === v.i && /^(obj|obl:arg|obl)$/.test(x.rel) && /^(uns|euch)$/i.test(x.f)); if (!pr) continue; if (W.some(x => x.h === v.i && x.rel === "obj" && x !== pr && /^(NOUN|PROPN)$/.test(x.up))) { pr.rel = "iobj"; pr.ft = Object.assign({}, pr.ft, { Case: "Dat" }) } }
      // «…, wissen Sie, wo der Eingang ist?»: придаточное с W-словом, рассыпанное по главному глаголу, — собрать
      { const r = W.find(x => x.h === 0); const last = W.filter(x => x.up !== "PUNCT").pop();
        for (let j = 1; r && last && j < W.length - 2; j++) { const c = W[j - 1], q = W[j]; if (c.f !== "," || !/^(PWAV|PWS)$/.test(q.xp) || q.h !== r.i || q.i <= r.i) continue;
          const z = last; if (!/^(AUX|VERB)$/.test(z.up) || z.i <= q.i + 1) break; const Y = z.rel === "cop" ? byI(z.h) : z; if (!Y || Y.i < q.i || Y === r || !(Y.h === r.i || Y.h === 0)) break;
          if (z.rel === "cop") { q.h = r.i; q.rel = "ccomp"; Y.h = q.i; Y.rel = "nsubj"; z.h = q.i; for (const y of W) if (y.i > q.i && y.i < z.i && y.h === r.i && y !== Y) y.h = q.i }
          else { Y.h = r.i; Y.rel = "ccomp"; q.h = Y.i; q.rel = "advmod"; for (const y of W) if (y.i > q.i && y.i < z.i && y.h === r.i) y.h = Y.i }
          c.h = q.rel === "ccomp" ? q.i : Y.i; break } }
      // «Dein Mitbewohner ist an den Feiertagen allein»: связка у обстоятельства, прилагательное / наречие после него — сказуемое, существительное в начале — подлежащее
      for (const R of W.filter(x => x.h === 0 && x.up === "NOUN")) { if (W.some(x => x.h === R.i && x.rel === "cop")) continue; const X = W.find(x => x.h === R.i && /^(nmod|obl)/.test(x.rel) && W.some(y => y.h === x.i && y.rel === "cop") && x.i > R.i); if (!X) continue;
        const Y = W.filter(y => y.h === X.i && /^(advmod|amod)$/.test(y.rel) && /^(ADJ|ADV)$/.test(y.up) && y.i > X.i).pop(); if (!Y) continue;
        Y.h = 0; Y.rel = "root"; R.h = Y.i; R.rel = "nsubj"; X.h = Y.i; X.rel = "obl"; for (const y of W) if ((y.h === X.i && (y.rel === "cop" || y.rel === "punct")) || (y.h === R.i && y.rel === "punct")) y.h = Y.i;
        for (const y of W) if (y.h === R.i && y.rel === "nsubj" && y.up === "DET") { y.rel = "det"; y.xp = "PPOSAT" } }
      // «An den Feiertagen ist dein Mitbewohner allein»: сказуемое — прилагательное / наречие в конце, а не обстоятельство
      for (const R of W.filter(x => x.h === 0 && x.up === "NOUN" && W.some(y => y.h === x.i && y.rel === "case"))) { const cp = W.find(x => x.h === R.i && x.rel === "cop"), sj = W.find(x => x.h === R.i && /^nsubj/.test(x.rel)); if (!cp || !sj) continue;
        const last = W.filter(x => x.up !== "PUNCT").pop(); if (!last || last.h !== R.i && last.h !== sj.i || !/^(advmod|amod|xcomp)$/.test(last.rel) || !/^(ADJ|ADV)$/.test(last.up) || last.i < sj.i || last.i < cp.i) continue;
        last.h = 0; last.rel = "root"; R.h = last.i; R.rel = "obl"; for (const y of W) if (y.h === R.i && (y === cp || y === sj || y.rel === "punct")) y.h = last.i }
      // «Was ist deine Telefonnummer?»: was — сказуемое
      for (const R of W.filter(x => x.h === 0 && x.up === "NOUN")) { const q = !W.some(y => y.h === R.i && (y.rel === "case" || y.up === "ADJ")) && W.find(x => x.h === R.i && /^nsubj/.test(x.rel) && x.xp === "PWS" && /^was$/i.test(x.f) && x.i < R.i); const cp = W.find(x => (x.h === R.i || q && x.h === q.i) && x.rel === "cop"); if (!q || !cp) continue;
        q.h = 0; q.rel = "root"; R.h = q.i; R.rel = "nsubj"; cp.h = q.i; for (const y of W) if (y.h === R.i && y.rel === "punct") y.h = q.i }
      // «Im Wohnzimmer ist ein Sofa»: сказуемое — место, подлежащее — существительное после связки
      for (const R of W.filter(x => x.h === 0 && x.up === "NOUN")) { const cp = W.find(x => x.h === R.i && x.rel === "cop"); if (!cp || cp.i > R.i || W.some(x => x.h === R.i && /^nsubj/.test(x.rel))) continue;
        const o = W.find(x => x.h === R.i && /^(nmod|obl)/.test(x.rel) && x.i < R.i && W.some(y => y.h === x.i && y.rel === "case" && /^(in|im|auf|an|am|neben|hinter|vor|unter|über|zwischen|bei|beim)$/i.test(y.f))); if (!o) continue;
        o.h = 0; o.rel = "root"; R.h = o.i; R.rel = "nsubj"; cp.h = o.i; for (const y of W) if (y.h === R.i && (y.rel === "punct" || /^(advmod)$/.test(y.rel) && y.i < cp.i)) y.h = o.i }
      // «Der Bereich ist gleich hinter der Rezeption»: gleich — не сказуемое
      for (const R of W.filter(x => x.h === 0 && /^gleich$/i.test(x.f))) { const o = W.find(x => x.h === R.i && /^(obl|nmod)/.test(x.rel) && W.some(y => y.h === x.i && y.rel === "case") && x.i > R.i); if (!o || !W.some(x => (x.h === R.i || x.h === o.i) && x.rel === "cop")) continue;
        o.h = 0; o.rel = "root"; R.h = o.i; R.rel = "advmod"; R.up = "ADV"; for (const y of W) if (y.h === R.i) y.h = o.i } }
    if (tl === "de") for (const v of W) { const S = W.filter(x => x.h === v.i && x.rel === "nsubj"), O = W.filter(x => x.h === v.i && x.rel === "obj");   // «Jeden Sonntag kocht mein Stiefvater»: время — не подлежащее
      if (S.length === 1 && O.length === 1 && (TIMEN.test(S[0].f) || DAYRE.test(S[0].f)) && W.some(x => x.h === S[0].i && /^(jeden|jede|jedes|diesen|nächsten|letzten|ganzen)$/i.test(x.f)) && O[0].up !== "PRON") { S[0].rel = "obl"; O[0].rel = "nsubj" } }
    if (tl === "de") for (const w of W) if (w.xp === "ART" && /^(obj|nsubj|iobj)$/.test(w.rel) && !W.some(x => x.h === w.i && x.rel !== "punct") && (byI(w.h) || {}).h === 0 && !W.some(x => x.i < w.i && x.f === ",")) { w.up = "PRON"; w.xp = "PDS" }   // «Brauchen wir die alle?»
    if (tl === "de") for (const w of W) { const hd = byI(w.h); if (w.up === "PROPN" && /^flat/.test(w.rel) && hd && hd.up === "NOUN" && MEAS.test(hd.f) && hd.i === w.i - 1 && !W.some(x => x.h === w.i)) { w.up = "NOUN"; w.rel = "nmod"; w._gen = 1 } }   // «Schicht Milchschaum»
    if (tl === "de") for (const w of W) { const nx = byI(w.i + 1); if (/^zu$/i.test(w.f) && w.xp === "PTKA" && nx && /^(wenig|wenige|wenigen|viel|viele|vielen)$/i.test(nx.f)) { const n0 = byI(w.h); w.up = "ADV"; w.rel = "advmod"; w.h = nx.i; if (n0 && n0.rel === "obl" && !W.some(x => x.h === n0.i && x.rel === "case")) n0.rel = "obj" } }   // «zu wenige»
    if (tl === "de") { const r = W.find(x => x.h === 0); if (r && r.i === (W[0] || {}).i && /^(NOUN|PROPN)$/.test(r.up) && /^(erzähl|schreib|lies|komm|geh|mach|sag|frag|hör|schau|nimm|gib|hilf|ruf|wiederhol|sprich|bring|zeig|wart|kauf|trink|iss|setz|bleib|lern|üb|denk|vergiss|ergänz|ordne|markier|kreuz|füll|beschreib|vergleich|sieh|antworte|erkläre|erklär|lies|stell|leg|öffne|schließ|probier|versuch|ruf|besuch|koch|bestell)e?$/i.test(r.f) && !W.some(x => x.h === r.i && x.rel === "det")) {
      r.up = "VERB"; r.xp = "VVIMP"; r.ft = { Mood: "Imp", VerbForm: "Fin" }; for (const x of W) if (x.h === r.i && /^nmod/.test(x.rel)) x.rel = "obl";
      for (const x of W) if (x.h === r.i && x.rel === "acl:relcl") { const st = Math.min(x.i, ...W.filter(y => y.h === x.i).map(y => y.i)); const nn = W.filter(y => y.up === "NOUN" && y.i < st).pop(); if (nn) x.h = nn.i } } }   // «Erzähl von einer Person!»
    if (tl === "de") { const r = W.find(x => x.h === 0);   // «Mir sind die Finger kalt» → «У меня пальцы холодные»
      if (r && r.up === "ADJ" && W.some(x => x.h === r.i && x.rel === "cop") && W.some(x => x.h === r.i && /^nsubj/.test(x.rel) && x.up === "NOUN")) for (const x of W) if (x.h === r.i && /^(mir|dir|ihm|uns|euch)$/i.test(x.f) && !/^nsubj/.test(x.rel)) x._datPoss = 1 }
    if (tl === "de") { const r = W.find(x => x.h === 0);   // «Nein, der ist von Paul»: «Nein» — не сказуемое
      if (r && INTJ.test(r.f) && W.some(x => x.h === r.i && x.rel === "cop")) { const pr = W.filter(x => x.h === r.i && /^(obl|nmod|advmod|xcomp|obj)$/.test(x.rel) && x.i > r.i).pop();
        if (pr) { pr.h = 0; pr.rel = "root"; r.h = pr.i; r.rel = "discourse"; r.up = "INTJ"; for (const x of W) if (x !== pr && x.h === r.i && !(x.rel === "punct" && x.i === r.i + 1)) x.h = pr.i } } }
    // зависимые служебных слов (cop, aux, case, det, mark) — к их главному слову
    for (let n = 0; n < 3; n++) for (const w of W) { const hd = byI(w.h); if (hd && /^(cop|aux|aux:pass|case|det|mark|cc)$/.test(hd.rel) && w.rel !== "punct" || hd && /^(cop|aux)/.test(hd.rel) && w.rel === "punct") w.h = hd.h }
    if (tl === "de") for (let j = 0; j < W.length - 1; j++) { const w = W[j]; if (/^(mein|dein|sein|ihr|unser|euer|eure|der|die|das|den|dem|des|ein|eine|einen|einem|einer|kein|keine|keinen|keinem|keiner|diese|dieser|diesen|diesem|dieses)(e|en|em|er|es)?$/i.test(w.f) && w.xp === "NE" && W[j + 1].up === "NOUN") { w.xp = /^(der|die|das|den|dem|des|ein)/i.test(w.f) ? "ART" : "PPOSAT"; w.up = "DET"; w.h = W[j + 1].i; w.rel = "det" } }
    // «Was ist im Café gratis?»: связка и подлежащее, приклеенные к обстоятельству, — к прилагательному-сказуемому
    for (const X of W.filter(x => /^(obl|nmod)/.test(x.rel) && W.some(y => y.h === x.i && y.rel === "case") && W.some(y => y.h === x.i && y.rel === "cop"))) { const H = byI(X.h); if (!H || !/^(ADJ|ADV)$/.test(H.up) || W.some(y => y.h === H.i && y.rel === "cop")) continue;
      for (const y of W) if (y.h === X.i && (y.rel === "cop" || /^nsubj/.test(y.rel))) y.h = H.i }
    // «Was ist das?»: связка — главное слово → сказуемое — вопросительное слово или имя после связки
    for (const R of W.filter(x => x.h === 0 && x.up === "AUX" && /^(ist|bin|bist|sind|seid|war|warst|waren|wart|is|are|am|was|were|'s|'re|'m)$/i.test(x.f))) {
 const ch = W.filter(x => x.h === R.i && /^(nsubj|obj|obl|xcomp|advmod|attr)/.test(x.rel) && x.up !== "PUNCT");
      if (ch.length === 1 && W.some(y => y.h === ch[0].i && /^nsubj/.test(y.rel))) { const P = ch[0]; P.h = 0; P.rel = "root"; R.h = P.i; R.rel = "cop"; for (const y of W) if (y.h === R.i && y !== P) y.h = P.i; continue }
      if (ch.length < 2) continue;
      const P = ch.find(x => /^(PWS|PWAV|WP|WRB|WDT)$/.test(x.xp)) || ch.find(x => x.i > R.i && !/^nsubj/.test(x.rel)) || ch.filter(x => x.i > R.i).pop(); if (!P) continue;
      P.h = 0; P.rel = "root"; R.h = P.i; R.rel = "cop"; for (const y of W) if (y.h === R.i && y !== P) { y.h = P.i; if (y.rel === "obj" && y.up !== "PUNCT") y.rel = "nsubj" } }
    // «meine Freundin und ich gehen»: местоимение-сочинённое, приклеенное к глаголу, — к подлежащему
    for (const w of W) { if (w.rel !== "conj" || !/^(PRON|NOUN|PROPN)$/.test(w.up)) continue; const hd = byI(w.h); if (!hd || !/^(VERB|AUX)$/.test(hd.up)) continue; const sb = W.find(x => x.h === hd.i && /^nsubj/.test(x.rel) && x.i < w.i);
      if (sb && W.some(x => x.h === w.i && x.rel === "cc" || x.i === w.i - 1 && /^(und|and|oder|or)$/i.test(x.f))) { w.h = sb.i; const cc = W.find(x => x.i === w.i - 1 && /^(und|and|oder|or)$/i.test(x.f)); if (cc) { cc.h = w.i; cc.rel = "cc" } } }
    // «Wie viel kostet …?», «Wie viele Kinder …?»: viel — вопросительное «сколько»
    for (let j = 0; j < W.length - 1; j++) { const w = W[j], nx = W[j + 1]; if (!/^(wie|how)$/i.test(w.f) || !/^(viel|viele|vielen|much|many)$/i.test(nx.f)) continue;
      nx._wq = 1; w.h = nx.i; w.rel = "fixed"; w.up = "ADV";
      { const hd = W.find(x => x.i === nx.h); if (nx.rel === "nsubj" && hd && hd.h === 0 && /^(NOUN|PROPN|PRON)$/.test(hd.up) && W.some(x => x.rel === "cop" && (x.h === nx.i || x.h === hd.i))) {
        nx.h = 0; nx.rel = "root"; nx.up = "ADV"; hd.h = nx.i; hd.rel = "nsubj"; for (const y of W) if (y.rel === "cop" && (y.h === nx.i || y.h === hd.i) || y.rel === "punct" && y.h === hd.i) y.h = nx.i; continue } }
      const hd = W.find(x => x.i === nx.h); if (/^(nsubj|obj)/.test(nx.rel) && hd && (W.some(x => x !== nx && x.h === hd.i && /^nsubj/.test(x.rel)) || /^(kosten|kostet|kostete|cost|costs|is|ist)$/i.test(hd.f))) { nx.rel = "advmod"; nx.up = "ADV"; nx.xp = tl === "de" ? "PWAV" : "WRB" } }
    // «Ich lade dich ein»: mich / dich / uns / euch — возвратное только при своём подлежащем
    if (tl === "de") for (const w of W) { if (!/^(mich|dich|uns|euch|mir|dir)$/i.test(w.f) || !(w.xp === "PRF" || /^expl/.test(w.rel))) continue; const sb = W.find(x => x.h === w.h && /^nsubj/.test(x.rel)), vh = byI(w.h); const sbf = sb ? lo(sb.f) : vh && (vh.xp === "VVIMP" || vh.ft && vh.ft.Mood === "Imp") ? "du" : null; if (!sbf) continue;
      const ok = { mich: "ich", mir: "ich", dich: "du", dir: "du", uns: "wir", euch: "ihr" }[lo(w.f)] === sbf; if (!ok) { w.xp = "PPER"; w.rel = /^(mir|dir)$/i.test(w.f) ? "iobj" : "obj" } }
    // «Was kostet …?» → «Сколько стоит …?»
    for (const w of W) { if (!/^(was|what)$/i.test(w.f)) continue; const hd = W.find(x => x.i === w.h); if (hd && /^(kosten|kostet|kosten|kostete|kosteten|cost|costs)$/i.test(hd.f)) { w._wq = 1; w.rel = "advmod"; w.up = "ADV" } }
    // «Ich bin neu im Kurs»: сказуемое — прилагательное, а не существительное с предлогом
    for (const R of W.filter(x => W.some(y => y.h === x.i && y.rel === "cop") && /^(NOUN|PROPN)$/.test(x.up) && W.some(y => y.h === x.i && y.rel === "case"))) {
      const A = W.find(y => y.h === R.i && y.up === "ADJ" && /^(advmod|amod|xcomp)$/.test(y.rel) && y.i < R.i && !W.some(z => z.i > y.i && z.i < R.i && z.up === "ADP") === false); if (!A || W.some(y => y.h === R.i && y.rel === "det" && y.i < A.i)) continue;
      A.h = R.h; A.rel = R.rel; R.h = A.i; R.rel = "obl"; for (const y of W) if (y.h === R.i && /^(cop|nsubj|cc|punct|advmod|aux|mark)/.test(y.rel) && y !== A && !(y.rel === "punct" && y.i > R.i)) y.h = A.i }
    // «am Mittwoch Fußball»: существительное-приложение к обстоятельству с предлогом — дополнение глагола
    if (tl === "de") for (const w of W.filter(x => x.rel === "appos" && x.up === "NOUN" && !W.some(y => y.h === x.i && /^(case)$/.test(y.rel)) && (W.find(y => y.i === Math.min(x.i, ...W.filter(z => z.h === x.i).map(z => z.i)) - 1) || {}).f !== "," && !W.some(z => z.h === x.i && z.f === "," && z.i < x.i))) { let hd = W.find(x => x.i === w.h); if (!hd || !W.some(y => y.h === hd.i && y.rel === "case") || !(DAYRE.test(hd.f) || TIMEN.test(hd.f) || true)) continue;
      let v = hd; while (v && !/^(VERB|AUX)$/.test(v.up)) v = W.find(x => x.i === v.h); if (v && !W.some(y => y.h === v.i && y.rel === "obj")) { w.h = v.i; w.rel = "obj" } }
    // «Dennis kennt sie …»: имя с ролью «обстоятельство» при глаголе — дополнение
    if (tl === "de") for (const w of W.filter(x => x.rel === "advmod" && /^(PROPN|NOUN)$/.test(x.up))) { const v = W.find(x => x.i === w.h); if (v && /^(VERB)$/.test(v.up) && !W.some(y => y.h === v.i && y.rel === "obj")) w.rel = "obj" }
    // «weit weg»: главное — weit
    for (const R of W.filter(x => x.h === 0 && /^(weg)$/i.test(x.f))) { const w = W.find(x => x.h === R.i && /^(weit)$/i.test(x.f)); if (!w) continue; w.h = 0; w.rel = "root"; R.h = w.i; R.rel = "fixed"; for (const y of W) if (y.h === R.i) y.h = w.i }
    // «Bitte sprecht langsam!»: глагол с тегом прилагательного после bitte — повелительное
    if (tl === "de") { const b = W[0], v = W[1]; if (b && v && /^bitte$/i.test(b.f) && v.h === 0 && /^(ADJD|ADJA|NN|ADV)$/.test(v.xp) && /(t|en|e)$/.test(lo(v.f)) && !/(ig|ich|isch|bar|sam|lich|los)$/.test(lo(v.f))) { v.up = "VERB"; v.xp = "VVIMP"; for (const y of W) if (y.h === v.i && y.up === "ADJ") y.rel = "advmod" } }
    // «halb acht»: halb — при числе
    if (tl === "de") for (let j = 0; j < W.length - 1; j++) { const w = W[j], nx = W[j + 1]; if (/^halb$/i.test(w.f) && nx.up === "NUM") { w.h = nx.i; w.rel = "advmod" } }
    // «Wie oft …?», «Wie viel …?», «Wie lange …?»: wie — при наречии / прилагательном
    for (let j = 0; j < W.length - 1; j++) { const w = W[j], nx = W[j + 1]; if (/^(wie|how)$/i.test(w.f) && !nx._wq && /^(ADV|ADJ)$/.test(nx.up) && /^(oft|lange|viel|viele|weit|spät|alt|groß|teuer|schnell|often|long|much|many|far|old|big|fast|late)$/i.test(nx.f)) { w.h = nx.i; w.rel = "advmod"; w.up = "ADV"; w.xp = tl === "de" ? "PWAV" : "WRB" } }
    // «Clara, dir ist kalt»: имя + запятая в начале — обращение
    { const f0 = W[0], f1 = W[1]; if (f0 && f1 && f0.up === "PROPN" && f1.f === "," && W.some(x => x !== f0 && /^nsubj/.test(x.rel) && x.h === f0.h)) f0.rel = "vocative" }
    // «Nein, der ist …»: междометие — не главное слово
    for (const R of W.filter(x => x.h === 0 && INTJ.test(x.f))) { const c = W.find(x => x.h === R.i && x.i > R.i && (W.some(y => y.h === x.i && /^(cop|aux|nsubj)/.test(y.rel)) || /^(VERB|AUX)$/.test(x.up)));
      if (!c) continue; c.h = 0; c.rel = "root"; for (const y of W) if (y.h === R.i && y !== c && y.i > R.i) y.h = c.i; R.h = c.i; R.rel = "discourse" }
    // «Dein Mitbewohner ist allein»: имя — сказуемое без подлежащего, после связки — наречие / прилагательное
    for (const R of W.filter(x => x.h === 0 && /^(NOUN|PROPN|PRON)$/.test(x.up))) { const c = W.find(x => x.h === R.i && x.rel === "cop"); if (!c || c.i < R.i === false) continue;
      if (W.some(x => x.h === R.i && /^nsubj/.test(x.rel))) continue; const x = W.find(y => y.h === R.i && y.i > c.i && /^(ADJ|ADV)$/.test(y.up) && /^(advmod|amod|xcomp|obl)$/.test(y.rel) && !(y.rel === "amod" && y.i < R.i)); if (!x) continue;
      x.h = 0; x.rel = "root"; R.h = x.i; R.rel = "nsubj"; for (const y of W) if (y.h === R.i && (y.i > c.i || y === c || y.rel === "punct")) y.h = x.i }
    const DET = tl === "de" ? /^(ART|PPOSAT|PIAT|PDAT|PIDAT|PWAT|ADJA)$/ : /^(DT|PRP\$|JJ|JJR|JJS|CD|WDT|WP\$)$/;
    for (let j = 0; j < W.length; j++) { const w = W[j]; if (!DET.test(w.xp)) continue; const hd = W.find(x => x.i === w.h); if (hd && /^(NOUN|PROPN)$/.test(hd.up)) continue;
      let k = j + 1; while (k < W.length && (DET.test(W[k].xp) || W[k].up === "ADV" && /^(sehr|so|zu|ganz|very|so|too|really)$/i.test(W[k].f))) k++;
      const n = W[k]; if (!n || !/^(NOUN|PROPN)$/.test(n.up) || w.h === n.i) continue;
      if (W.some(x => x.h === w.i)) continue;
      w.h = n.i; w.rel = /^(ADJA|JJ|JJR|JJS)$/.test(w.xp) ? "amod" : /^CD$/.test(w.xp) ? "nummod" : "det" }
  }

  /* устойчивые фразы (целиком, без знаков; нижний регистр) */
  const PHRASE = { de: { "wie spät ist es": "Который час?", "alles in ordnung": "Всё в порядке.", "was ist neu": "Что нового?", "was gibt's neues": "Что нового?", "was gibt es neues": "Что нового?", "viel glück": "Удачи!", "ich wünsche dir viel glück": "Желаю тебе удачи!", "ich wünsche ihnen viel glück": "Желаю Вам удачи!", "ich wünsche euch viel glück": "Желаю вам удачи!", "viel spaß": "Хорошо провести время!", "ich wünsche dir viel spaß": "Желаю тебе хорошо провести время!", "ist alles in ordnung": "Всё в порядке?", "wie viel uhr ist es": "Сколько времени?", "wie geht's": "Как дела?", "wie gehts": "Как дела?", "einen guten rutsch": "С наступающим Новым годом!",
      "guten rutsch": "С наступающим Новым годом!", "guten appetit": "Приятного аппетита!", "alles gute": "Всего хорошего!", "alles gute zum geburtstag": "С днём рождения!", "frohe weihnachten": "Счастливого Рождества!",
      "gute nacht": "Спокойной ночи!", "guten morgen": "Доброе утро!", "guten tag": "Добрый день!", "guten abend": "Добрый вечер!", "auf wiedersehen": "До свидания!", "tschüss": "Пока!", "bis bald": "До скорого!",
      "bis morgen": "До завтра!", "danke schön": "Большое спасибо!", "vielen dank": "Большое спасибо!", "bitte schön": "Пожалуйста!", "kein problem": "Без проблем!", "wie bitte": "Простите?", "entschuldigung": "Извините!",
      "es tut mir leid": "Мне жаль.", "tut mir leid": "Мне жаль.", "macht nichts": "Ничего страшного.", "das macht nichts": "Ничего страшного.", "ist das okay": "Это нормально?", "das ist okay": "Это нормально.",
      "wie heißt du": "Как тебя зовут?", "wie heißen sie": "Как Вас зовут?", "wie alt bist du": "Сколько тебе лет?", "wie alt sind sie": "Сколько Вам лет?", "woher kommst du": "Откуда ты?", "woher kommen sie": "Откуда Вы?",
      "was ist los": "Что случилось?", "was kostet das": "Сколько это стоит?", "wie viel kostet das": "Сколько это стоит?", "viel spaß": "Удачи и хорошо провести время!", "viel glück": "Удачи!", "gute besserung": "Выздоравливай!",
      "herzlichen glückwunsch": "Поздравляю!", "prost": "Будем здоровы!", "keine ahnung": "Понятия не имею.", "na klar": "Конечно!", "klar": "Конечно!", "stimmt": "Верно.", "das stimmt": "Это верно.", "genau": "Точно.",
      "ich weiß nicht": "Я не знаю.", "schönes wochenende": "Хороших выходных!", "gute reise": "Счастливого пути!", "willkommen": "Добро пожаловать!", "herzlich willkommen": "Добро пожаловать!" },
    en: { "it's a pleasure to meet you": "Очень приятно познакомиться!", "it's a pleasure to meet you too": "Мне тоже очень приятно познакомиться!", "it is a pleasure to meet you": "Очень приятно познакомиться!", "the pleasure is mine": "Мне тоже очень приятно!",
      "what time is it": "Который час?", "how are you": "Как дела?", "how are you doing": "Как дела?", "what's your name": "Как тебя зовут?", "what is your name": "Как тебя зовут?", "how old are you": "Сколько тебе лет?",
      "where are you from": "Откуда ты?", "nice to meet you": "Приятно познакомиться!", "pleased to meet you": "Рад познакомиться!", "pleased to meet you too": "Тоже рад познакомиться!", "nice to meet you as well": "Мне тоже приятно познакомиться!", "good to see you": "Рад тебя видеть!", "see you soon": "До скорого!", "talk to you soon": "Скоро поговорим!", "see you later": "До встречи!", "see you tomorrow": "До завтра!", "have a nice day": "Хорошего дня!", "have a good day": "Хорошего дня!", "have a nice weekend": "Хороших выходных!", "enjoy your meal": "Приятного аппетита!", "for here or to go": "Здесь или с собой?", "to go please": "С собой, пожалуйста.", "for here please": "Здесь, пожалуйста.", "thank you": "Спасибо!", "thanks a lot": "Большое спасибо!", "you're welcome": "Пожалуйста!", "excuse me": "Извините!",
      "i'm sorry": "Мне жаль.", "sorry": "Извините!", "good morning": "Доброе утро!", "good night": "Спокойной ночи!", "good evening": "Добрый вечер!", "goodbye": "До свидания!", "see you": "Увидимся!",
      "see you later": "Увидимся позже!", "see you tomorrow": "До завтра!", "happy birthday": "С днём рождения!", "merry christmas": "Счастливого Рождества!", "happy new year": "С Новым годом!", "good luck": "Удачи!",
      "never mind": "Ничего страшного.", "no problem": "Без проблем!", "how much is it": "Сколько это стоит?", "how much does it cost": "Сколько это стоит?", "i don't know": "Я не знаю.", "of course": "Конечно!",
      "what's up": "Как дела?", "what's wrong": "Что случилось?", "what happened": "Что случилось?", "enjoy your meal": "Приятного аппетита!", "have a nice day": "Хорошего дня!", "get well soon": "Выздоравливай!", "nice to meet you too": "Мне тоже приятно познакомиться!", "again please": "Ещё раз, пожалуйста?", "once again please": "Ещё раз, пожалуйста?" } };

  const TAIL = { de: [[/,\s*(okay|ok)\s*\?\s*$/i, ", ладно?"], [/,\s*oder\s*\?\s*$/i, ", да?"], [/,\s*nicht wahr\s*\?\s*$/i, ", не так ли?"], [/,\s*danke der nachfrage\s*[.!]?\s*$/i, ", спасибо, что спросили."], [/,\s*gell\s*\?\s*$/i, ", да?"]],
    en: [[/,\s*(okay|ok)\s*\?\s*$/i, ", ладно?"], [/,\s*right\s*\?\s*$/i, ", да?"], [/,\s*thanks for asking\s*[.!]?\s*$/i, ", спасибо, что спросили."]] };
  /* перед разбором: geht's → geht es, mother-in-law → motherinlaw */
  function pre(s, tl) {
    if (tl === "de") s = s.replace(/\b(geht|gibt|klappt|ist|war|wird|macht|regnet)['’]s\b/gi, "$1 es");
    if (tl === "en") s = s.replace(/\bhow much (it|this|that) (is|was)\b/gi, "how much $1 costs").replace(/\b(a little|a bit) (slower|faster|louder|quieter|more slowly)\b/gi, "$2").replace(/\bmore slowly\b/gi, "slower");
    if (tl === "en") s = s.replace(/\b(I|you|we|they)'ve got\b/gi, "$1 have").replace(/\b(he|she|it)'s got\b/gi, "$1 has").replace(/\b(have|has) got\b/gi, "$1").replace(/\ba ([a-z]+ )?([a-z]+) of (mine|yours|his|hers|ours|theirs)\b/gi, (m, a, b, p) => ({ mine: "my", yours: "your", his: "his", hers: "her", ours: "our", theirs: "their" }[p.toLowerCase()]) + " " + (a || "") + b);
    if (tl === "en") s = s.replace(/^excuse me,\s*/i, "Sorry, ").replace(/\bcount (me|us|him|her|them) in\b/gi, "count on $1");
    if (tl === "en") s = s.replace(/\b(mother|father|sister|brother|son|daughter)-in-law\b/gi, "$1inlaw").replace(/\bWi-?Fi\b/gi, "wifi").replace(/\bthan (I|you|he|she|it|we|they) (am|is|are|was|were)\b/gi, "than $1").replace(/\b(is|are|was) out of (battery|power)\b/gi, "$1 dead");
    return s }
  /* ---------- предложение ---------- */
  T.translate = async function (s, tl, env) {
    env = Object.assign({ M: root.sdMorph, P: root.sdParse }, env || {});
    const all = String(s || "").trim(); if (!all) return { ru: "", unk: [] };
    // цитата в кавычках — как есть: «Good afternoon»
    const QQ = []; const all1 = all.replace(/[“„"«]([^“”„"«»]{1,40})[”“"»]/g, (m, q) => { if (!/[A-Za-zÄÖÜäöüß]/.test(q) || q.split(/\s+/).length > 5) return m; QQ.push(q); return String(7790 + QQ.length) });
    if (QQ.length) { const r = await T.translate(all1, tl, env); const fix = t => t && t.replace(/779(\d)/g, (m, d) => "«" + (QQ[+d - 1] || m) + "»"); return Object.assign({}, r, { ru: fix(r.ru), uk: fix(r.uk) }) }
    // «Berichten Sie: Was …?» — две части через двоеточие
    { const m = all.match(/^([^:]{3,40}):\s+([A-ZÄÖÜ][^:]{5,})$/); if (m && m[1].split(/\s+/).length <= 4 && /[?!.]$/.test(m[2])) { const a = await one(m[1] + "!", tl, env), b = await T.translate(m[2], tl, env); const ru = a.ru.replace(/[.!?]+$/, "") + ": " + b.ru.charAt(0).toLowerCase() + b.ru.slice(1); let uk = null; if (env.ruuk) uk = await env.ruuk(ru).catch(() => null); return { ru, uk, unk: a.unk.concat(b.unk), conf: Math.min(a.conf || 0, b.conf || 0), how: "rule" } } }
    const SS = all.match(/[^.!?…]+(?:[.!?…]+["»“”)]*|$)/g).map(x => x.trim()).filter(Boolean);
    if (SS.length > 1 && SS.every(x => x.split(/\s+/).length >= 2)) { const R = []; for (const x of SS) R.push(await one(x, tl, env)); const ru = R.map(r => r.ru).join(" "); let uk = null;
      if (env.ruuk) uk = R.every(r => r.uk) ? R.map(r => r.uk).join(" ") : await env.ruuk(ru).catch(() => null);
      return { ru, uk, unk: [].concat(...R.map(r => r.unk)), conf: Math.min(...R.map(r => r.conf)), how: "rule" } }
    return one(all, tl, env);
  };
  async function one(s, tl, env) {
    const src = String(s || "").trim(); if (!src) return { ru: "", unk: [] };
    const pk = lo(src).replace(/[’]/g, "'").replace(/[.!?,;:„“"»«]+/g, " ").replace(/\s+/g, " ").trim();
    if (own(PHRASE[tl], pk)) { const ru = PHRASE[tl][pk].replace(/[.!?]$/, "") + ((src.match(/[.!?]+$/) || [""])[0] || PHRASE[tl][pk].slice(-1)); let uk = null; if (env.ruuk) uk = await env.ruuk(ru).catch(() => null); return { ru, uk, unk: [], conf: 1, how: "phrase" } }
    // хвост-оборот: «…, okay?» → «…, ладно?»; «…, danke der Nachfrage» → «…, спасибо, что спросили»
    for (const [re, ru0] of TAIL[tl]) { const m = src.match(re); if (!m || m.index < 6) continue; const r = await one(src.slice(0, m.index).trim() + (/\?/.test(m[0]) ? "?" : "."), tl, env); const ru = r.ru.replace(/[.!?]+$/, "") + ru0;
      return { ru, uk: env.ruuk ? await env.ruuk(ru).catch(() => null) : null, unk: r.unk, conf: r.conf, how: r.how } }
    // «I'm afraid (that) …» / «Leider …» в начале: «Боюсь, …»
    { const m = tl === "en" && src.match(/^(I'm|I am) afraid,?\s+(?:that\s+)?(.{6,})$/i); if (m && !/^(of)\b/i.test(m[2])) { const r = await one(m[2], tl, env); const ru = "Боюсь, " + r.ru[0].toLowerCase() + r.ru.slice(1); return { ru, uk: env.ruuk ? await env.ruuk(ru).catch(() => null) : null, unk: r.unk, conf: r.conf, how: r.how } } }
    // «will / won't be able to» → «смогу / не смогу»
    if (tl === "en" && /\b(will|won't|'ll|will not) be able to\b/i.test(src)) { const m = src.match(/^(.*?)\b(will|won't|'ll|will not) be able to\s+(.+)$/i); if (m) { const neg = /n't|not/i.test(m[2]); const r = await one((m[1] + (neg ? "can't " : "can ") + m[3]).replace(/\s+/g, " "), tl, env);
        const ru = r.ru.replace(/(не )?(могу|можешь|может|можем|можете|могут) ([а-яё]+)/, (x, n, v, inf) => (n || "") + ({ "могу": "смогу", "можешь": "сможешь", "может": "сможет", "можем": "сможем", "можете": "сможете", "могут": "смогут" })[v] + " " + (PERF[inf] || inf)); return { ru, uk: env.ruuk ? await env.ruuk(ru).catch(() => null) : null, unk: r.unk, conf: r.conf, how: r.how } } }
    // готовые обороты с местоимением: «Er hat viel zu tun» → «У него много дел»; «Where do you come from?» → «Откуда ты родом?»
    { const U = { ich: "меня", du: "тебя", er: "него", sie: "неё", wir: "нас", ihr: "вас", i: "меня", you: "тебя", he: "него", she: "неё", we: "нас", they: "них" }, Nm = { you: "ты", he: "он", she: "она", we: "мы", they: "они", i: "я" };
      let m = pk.match(/^(ich|du|er|sie|wir|ihr) (habe|hast|hat|haben|habt|hatte|hattest|hatten|hattet) (heute |jetzt |gerade |noch |immer |morgen |so |sehr )?(viel|so viel|sehr viel|nichts|wenig|genug) zu tun$/);
      if (m) { const who = m[1] === "sie" && /^(haben|hatten)$/.test(m[2]) ? (/^Sie/.test(src) ? "Вас" : "них") : U[m[1]], pst = /^hatt/.test(m[2]), adv = { "heute ": "сегодня ", "jetzt ": "сейчас ", "gerade ": "сейчас ", "noch ": "ещё ", "immer ": "всегда ", "morgen ": "завтра ", "so ": "", "sehr ": "" }[m[3] || ""] || "";
        const q = /nichts/.test(m[4]) ? (pst ? "не было дел" : "нет дел") : /wenig/.test(m[4]) ? (pst ? "было мало дел" : "мало дел") : /genug/.test(m[4]) ? (pst ? "было достаточно дел" : "достаточно дел") : /so viel/.test(m[4]) ? (pst ? "было так много дел" : "так много дел") : (pst ? "было много дел" : "много дел");
        const ru = cap1(adv + "у " + who + " " + q) + ((src.match(/[.!?]+$/) || ["."])[0]); return { ru, uk: env.ruuk ? await env.ruuk(ru).catch(() => null) : null, unk: [], conf: 1, how: "rule" } }
      m = pk.match(/^(and |so )?(i'd|i would) like you to meet ([a-z]+)$/);
      if (m) { const nm0 = src.match(/meet\s+([A-Z][a-z]+)/); const w = nm0 ? nm0[1] : m[3]; const r = env.name ? await env.name("en", w).catch(() => null) : null; const ru = "Познакомься, это " + ((r && (r.ru || r[0])) || translit(w, "en")) + "."; return { ru, uk: env.ruuk ? await env.ruuk(ru).catch(() => null) : null, unk: [], conf: 1, how: "rule" } }
      m = pk.match(/^(i|you|he|she|we|they) (have|has|had|often have|always have|sometimes have) (a )?(headache|headaches|toothache|stomachache|stomach ache|backache|earache|sore throat)( in the morning| in the evening| today| now| again)?$/);
      if (m) { const bp = { headache: "голова", headaches: "голова", toothache: "зуб", stomachache: "живот", "stomach ache": "живот", backache: "спина", earache: "ухо", "sore throat": "горло" }[m[4]]; const tm = { " in the morning": "по утрам ", " in the evening": "по вечерам ", " today": "сегодня ", " now": "сейчас ", " again": "опять " }[m[5] || ""] || "";
        const ru = cap1(tm + "у " + U[m[1]] + " " + (m[2] === "had" ? "болел" + (bp === "голова" || bp === "спина" ? "а" : bp === "ухо" || bp === "горло" ? "о" : "") : (/often/.test(m[2]) ? "часто " : /always/.test(m[2]) ? "всегда " : /sometimes/.test(m[2]) ? "иногда " : "") + "болит") + " " + bp) + ((src.match(/[.!?]+$/) || ["."])[0]); return { ru, uk: env.ruuk ? await env.ruuk(ru).catch(() => null) : null, unk: [], conf: 1, how: "rule" } }
      m = pk.match(/^(i|you|we|they|he|she) (have|has|had|have got|'ve got|'ve|'s got) a stiff (neck|back)( this morning| today| now)?$/) || (pk.match(/^(this morning|today|now) (i|you|we|they|he|she) (have|has|had) a stiff (neck|back)$/) || []).slice(0).reduce((a, x, i, A) => i ? a : [A[0], A[2], A[3], A[4], " " + A[1]], null);
      if (m) { const ru = cap1((m[4] ? { " this morning": "сегодня утром ", " today": "сегодня ", " now": "сейчас " }[m[4]] : "") + "у " + U[m[1]] + (m[3] === "neck" ? " затекла шея" : " затекла спина")) + ((src.match(/[.!?]+$/) || ["."])[0]); return { ru, uk: env.ruuk ? await env.ruuk(ru).catch(() => null) : null, unk: [], conf: 1, how: "rule" } }
      m = pk.match(/^(i|you|we|they|he|she) (have|has|had) (a lot|lots|so much|too much|nothing|much) to do( today| now)?$/);
      if (m) { const pst = m[2] === "had", q = m[3] === "nothing" ? (pst ? "не было дел" : "нет дел") : /so much/.test(m[3]) ? "так много дел" : /too much/.test(m[3]) ? "слишком много дел" : "много дел";
        const ru = cap1((m[4] ? (m[4] === " today" ? "сегодня " : "сейчас ") : "") + "у " + U[m[1]] + " " + (pst && !/^не/.test(q) ? "было " : "") + q) + ((src.match(/[.!?]+$/) || ["."])[0]); return { ru, uk: env.ruuk ? await env.ruuk(ru).catch(() => null) : null, unk: [], conf: 1, how: "rule" } }
      m = pk.match(/^where (do|does|are|is) (you|he|she|they|we|i|your [a-z]+|[a-z]+) (come from|from)$/);
      if (m && (Nm[m[2]] || !/ /.test(m[2]) && /^[A-Z]/.test(src.split(/\s+/)[2] || ""))) { const w = Nm[m[2]] || null; let who = w;
        if (!who) { const nm = env.name ? await env.name("en", src.split(/\s+/)[2].replace(/[^A-Za-z]/g, "")).catch(() => null) : null; who = nm && (nm.ru || nm[0]) || translit(src.split(/\s+/)[2].replace(/[^A-Za-z]/g, ""), "en") }
        const ru = "Откуда " + who + (m[3] === "come from" ? " родом" : "") + "?"; return { ru, uk: env.ruuk ? await env.ruuk(ru).catch(() => null) : null, unk: [], conf: 1, how: "rule" } } }
    // время на часах: «Viertel nach sieben» / «quarter past seven» → число-знак 7771 … (после перевода — «четверть восьмого»)
    const TK = []; let src1 = src.replace(tl === "de" ? /\b(Viertel nach|Viertel vor)\s+([a-zäöüß]+|\d{1,2})\b/gi : /\b(?:a\s+)?(quarter past|quarter to|half past)\s+([a-z]+|\d{1,2})\b/gi, (m, kind, num) => {
      const v = /^\d+$/.test(num) ? +num : NUMS[tl][lo(num)]; if (!v || v > 12) return m; const nx = v % 12 + 1, k = lo(kind);
      const t = /nach|past/.test(k) && !/half/.test(k) ? ["четверть " + ORDG[nx], "в четверть " + ORDG[nx]] : /half/.test(k) ? ["половина " + ORDG[nx], "в половине " + ORDG[nx]] : ["без четверти " + RUNUM[v], "без четверти " + RUNUM[v]];
      TK.push(t); return String(7770 + TK.length) });
    if (TK.length && /^(es ist|it's|it is)\s+777\d[.!?]?$/i.test(src1.trim())) { const ru = "Сейчас " + TK[0][0] + (src.match(/[.!?]+$/) || ["."])[0]; return { ru, uk: env.ruuk ? await env.ruuk(ru).catch(() => null) : null, unk: [], conf: 1, how: "rule" } }
    const src2 = pre(src1, tl);
    const a = await env.P.analyze(src2, tl, env.pload);
    const W = a.p.w; fixTree(W, tl);
    const C = { tl, W, unk: [], first: (W.find(w => w.up !== "PUNCT") || {}).i, excl: /!\s*$/.test(src), q: /\?\s*$/.test(src) };
    C.done = new Set();
    if (W.some(w => w.ft.Degree === "Cmp" || /^(JJR|RBR)$/.test(w.xp) || /^(more|less|mehr|weniger)$/i.test(w.f) || /^(als|than)$/i.test(w.f) && W.some(x => /er$/i.test(x.f) && /^(ADJ|ADV)$/.test(x.up)))) C.cmp = 1;
    C.polite = tl === "de" && W.some(w => w.f === "Sie" && w.i !== C.first || /^(Ihr|Ihre|Ihren|Ihnen|Ihrem|Ihrer)$/.test(w.f) && !(w.i === C.first && w.up === "DET" && !W.some(x => x.f === "Sie") && W.some(x => /^nsubj/.test(x.rel) && /^(NOUN|PROPN)$/.test(x.up) && x.h !== w.h && x.i !== w.h)));
    C.youPl = false;
    if (tl === "de" && !C.polite && W.some(w => w.f === "Sie" && w.i === C.first) && W.some(w => w.f === "sie" && /^nsubj/.test(w.rel))) C.they = 1;
    C.lastComma = k => false; C.lastCommaI = i => { const sp = span(W, i).filter(j => (W.find(w => w.i === j) || {}).up !== "PUNCT"); const last = sp[sp.length - 1]; const nx = W.find(w => w.i === last + 1); return nx && nx.f === "," && W.some(w => w.i > last + 1 && w.up !== "PUNCT") };
    C.lastComma = k => C.lastCommaI(k.i);
    // говорящий: «Lena: …»
    const roots = W.filter(w => w.h === 0);
    const parts = [];
    for (const r of roots) { const cl = await clause(env, C, r, {}); if (cl && cl.text) parts.push(cl.text) }
    let ru = parts.join(" ").replace(/\s+([,.!?:;])/g, "$1").replace(/,+/g, ",").replace(/\s+/g, " ").trim();
    ru = ru.replace(/^,\s*/, "").replace(/,\s*$/, "");
    // ко мне, со мной, во вторник; повтор слова («кофе кофе без кофеина»)
    ru = ru.replace(/(^|\s)к (мне|мною|всему|всем|многим|врачу)(?=[\s,.!?]|$)/gi, (m, a, b) => a + (/^(мне|мною|всему|всем|многим)$/i.test(b) ? "ко " : "к ") + b).replace(/(^|\s)с (мной|мною|многими|всеми)(?=[\s,.!?]|$)/gi, "$1со $2")
      .replace(/(^|\s)в (вторник|мне|все)(?=[\s,.!?]|$)/gi, "$1во $2").replace(/(^|\s)о (мне|всём|всем)(?=[\s,.!?]|$)/gi, "$1обо $2")
      .replace(/(^|\s)(много|мало|многие) (очень|так|слишком)(?=\s)/gi, (m, a, q, d) => a + d + " " + (q === "многие" ? "много" : q))
      .replace(/(^|\s)([а-яё]{3,}) \2(?=[\s,.!?]|$)/gi, (m, a, w) => /^(очень|много|долго|снова|тук|да|нет)$/i.test(w) ? m : a + w);
    const end = (src.match(/[.!?…]+$/) || ["."])[0];
    ru = cap1(ru) + end; for (let j = 1; j <= TK.length; j++) ru = ru.replace(new RegExp("(^|\\s)(в|во)\\s+" + (7770 + j)), "$1" + TK[j - 1][1]).replace(String(7770 + j), TK[j - 1][0]); ru = cap1(ru);
    // украинский
    let uk = null; if (env.ruuk) uk = await env.ruuk(ru).catch(() => null);
    const n = W.filter(w => w.up !== "PUNCT").length;
    const conf = Math.max(0, 1 - C.unk.length / Math.max(1, n) * 2);
    return { ru, uk, unk: C.unk, conf, how: "rule" };
  }
  T.clear = () => { AC.clear(); IC.clear(); LC.clear() };
  T._ = { gloss, ruInfo, trForm, translit, pre, fixTree };
  if (typeof module !== "undefined" && module.exports) module.exports = T; else root.sdKernTr = T;
})(typeof window !== "undefined" ? window : globalThis);
