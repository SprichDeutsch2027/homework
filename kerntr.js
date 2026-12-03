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
      if (want === "N") a = pick(x => x.pos === "NOUN" && gset(x).has("nomn")) || pick(x => x.pos === "ADJF" && gset(x).has("plur") && gset(x).has("nomn")) || pick(x => x.pos === "NOUN");
      else if (want === "V") a = pick(x => x.pos === "INFN");
      else if (want === "A") a = pick(x => x.pos === "ADJF" && gset(x).has("nomn") && gset(x).has("masc")) || pick(x => x.pos === "ADJF") || pick(x => x.pos === "PRTF");
      else if (want === "D") a = pick(x => x.pos === "ADVB") || pick(x => x.pos === "PRED") || pick(x => x.pos === "ADJS" && gset(x).has("neut")) || pick(x => x.pos === "COMP");
      if (!a) a = A[0];
      if (!a) return { l: word, pos: "X", unk: 1 };
      const g = gset(a), P = { NOUN: "N", INFN: "V", VERB: "V", ADJF: "A", PRTF: "A", ADVB: "D", PRED: "D", COMP: "D", ADJS: "S", NPRO: "P", NUMR: "M", PREP: "R", CONJ: "C", PRCL: "Q", INTJ: "I" }[a.pos] || "X";
      const o = { l: a.l, pos: P, form: word };
      if (P === "N") { o.g = g.has("femn") ? "femn" : g.has("neut") ? "neut" : "masc"; o.anim = g.has("anim"); o.pl = g.has("Pltm") || (a.pos === "NOUN" && g.has("plur") && N(a.l) !== N(word) && !/^(люди|дети)$/.test(N(word)));
        o.fix = g.has("Fixd"); o.name = g.has("Name") || g.has("Surn") || g.has("Geox"); if (a.pos === "ADJF") { o.adjN = 1; o.pl = g.has("plur") } }
      if (P === "V") { o.asp = g.has("perf") ? "perf" : "impf"; o.tran = g.has("tran") }
      if (P === "D" && a.pos !== "ADVB") o.l = word;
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
    let c = CASE[cas] || cas;
    if (c === "loc2") c = LOC2.has(N(I.l)) ? "loc2" : "loct";
    if (I.adjN) { const f = await infl(env, I.l, `${c} ${num === "plur" ? "plur" : I.g + " sing"}${c === "accs" && I.anim ? " anim" : ""}`); return f || I.form }
    let f = await infl(env, I.l, `${c} ${num === "plur" ? "plur" : "sing"}`);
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
    const A = await ana(env, l); const a = A.find(x => x.pos === "ADJF" || x.pos === "PRTF") || A.find(x => x.pos === "NUMR" || x.pos === "NPRO");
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
    inside: ["внутри", "gen"], outside: ["снаружи", "gen"], above: ["над", "ins"], below: ["под", "ins"], along: ["вдоль", "gen"], except: ["кроме", "gen"], per: ["в", "acc"], than: ["чем", "nom"] };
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
  const numClass = n => { n = Math.abs(n); const d = n % 10, t = n % 100; return t >= 11 && t <= 14 ? 5 : d === 1 ? 1 : d >= 2 && d <= 4 ? 2 : 5 };

  /* LEX — перевод, когда первое значение tr2 не годится для перевода предложения (лемма в нижнем регистре → русская лемма; по части речи: {V:…, N:…}) */
  const LEX = { de: {
      haben: "иметь", sein: "быть", werden: "становиться", machen: "делать", gehen: "идти", kommen: "приходить", fahren: "ехать", sehen: "видеть", heißen: "называться",
      brauchen: "нуждаться", finden: "находить", nehmen: "брать", lernen: "учить", wohnen: "жить", arbeiten: "работать", spielen: "играть", kaufen: "покупать", essen: "есть", trinken: "пить",
      gut: { A: "хороший", D: "хорошо" }, schlecht: { A: "плохой", D: "плохо" }, schön: { A: "красивый", D: "красиво" }, gern: { D: "охотно" }, lieber: { D: "лучше" }, morgen: { D: "завтра", N: "утро" },
      heute: "сегодня", gestern: "вчера", jetzt: "сейчас", hier: "здесь", dort: "там", da: { D: "там" }, dann: "потом", schon: "уже", noch: "ещё", auch: "тоже", nur: "только", sehr: "очень",
      immer: "всегда", oft: "часто", nie: "никогда", manchmal: "иногда", wieder: "снова", zusammen: "вместе", bald: "скоро", leider: "к сожалению", vielleicht: "может быть", bitte: "пожалуйста",
      ja: "да", nein: "нет", also: "итак", denn: { D: "" }, mal: { D: "" }, doch: { D: "же" }, eigentlich: "вообще-то", wirklich: "действительно", ganz: { D: "совсем", A: "весь" },
      viel: { D: "много", A: "много" }, mehr: { D: "больше" }, wenig: { D: "мало" }, zu: { D: "слишком" }, so: { D: "так" }, wie: { D: "как" }, wo: "где", wann: "когда", warum: "почему",
      woher: "откуда", wohin: "куда", wieso: "почему", weshalb: "почему", welcher: "какой", gerade: { D: "как раз" }, endlich: "наконец", zuerst: "сначала", danach: "после этого",
      früh: { D: "рано", A: "ранний" }, spät: { D: "поздно", A: "поздний" }, lange: "долго", schnell: { D: "быстро", A: "быстрый" }, langsam: { D: "медленно", A: "медленный" },
      Haus: "дом", Hause: "дом", Mann: "мужчина", Frau: "женщина", Kind: "ребёнок", Leute: "люди", Uhr: "час", Jahr: "год", Tag: "день", Woche: "неделя", Monat: "месяц", Zeit: "время",
      Arbeit: "работа", Wochenende: "выходные", Termin: "встреча", Geld: "деньги", Essen: "еда", Spaß: "удовольствие", Zug: "поезд", Platz: "место", Stunde: "час", Minute: "минута",
      anrufen: "звонить", aufstehen: "вставать", einkaufen: "делать покупки", mitkommen: "пойти вместе", ankommen: "прибывать", abholen: "забирать", aufräumen: "убирать",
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
      vorne: "впереди", hinten: "сзади", weit: { D: "далеко", A: "далёкий" }, nah: { D: "близко" }, dort: "там", hier: "здесь" },
    en: {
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
      ticket: "билет", party: "вечеринка", trip: "поездка", lot: { N: "много" } } };

  // ================= разбор → русский =================
  const kids = (W, i) => W.filter(x => x.h === i);
  const isFin = (w, tl) => tl === "de" ? /FIN$/.test(w.xp) : /^(VBZ|VBP|VBD|MD)$/.test(w.xp);
  const cap1 = s => s ? s[0].toUpperCase() + s.slice(1) : s;
  const span = (W, i) => { const out = [i]; for (const k of kids(W, i)) out.push(...span(W, k.i)); return out.sort((a, b) => a - b) };

  /* лемма исходного языка и русское слово для узла */
  async function srcLex(env, C, w) {
    if (w._lex !== undefined) return w._lex;
    const tl = C.tl; let e = await trForm(env, tl, w.f, w.up);
    if (!e && (w.up === "VERB" || w.up === "AUX" || w.up === "ADJ" || w.up === "NOUN")) { try { const R = await env.M.analyze(tl, w.f, env.load); const r = R.find(x => x.cells.length && (w.up === "NOUN" ? x.pos === "N" : w.up === "ADJ" ? x.pos === "A" : x.pos === "V")) || R.find(x => x.cells.length);
        if (r) e = await trForm(env, tl, r.l, w.up) } catch (er) { } }
    if (!e && tl === "de" && (w.up === "NOUN" || w.up === "PROPN" && w.i !== C.first)) e = await compound(env, w.f);
    w._lex = e ? { lem: e[0], gl: e[1] || "", glu: e[2] || "", id: e.id } : null; return w._lex;
  }
  async function compound(env, f) {         // сложное слово: последняя знакомая часть (Bonusheft → тетрадь)
    if (/-/.test(f)) { const t = f.split("-").pop(); const e = await trForm(env, "de", t, "NOUN"); if (e && e[1]) return [f, e[1], e[2], 0] }
    const k = lo(f); for (let i = 3; i <= k.length - 3; i++) { const e = await trForm(env, "de", k.slice(i), "NOUN"); if (e && e[1] && /^[A-ZÄÖÜ]/.test(e[0])) return [f, e[1], e[2], 0] } return null }
  /* выбор русского слова нужной части речи: таблица LEX → первое подходящее значение tr2 */
  async function ruWord(env, C, w, want, lemOver, srcLem) {
    let L = null; const tl = C.tl;
    if (srcLem) { const e = await trForm(env, tl, srcLem, want === "A" ? "ADJ" : want === "V" ? "VERB" : "NOUN"); if (e) L = { lem: e[0], gl: e[1] || "", id: e.id } }
    if (lemOver) { const e = await trForm(env, tl, lemOver, "VERB"); L = e ? { lem: e[0], gl: e[1] || "", id: e.id } : null; if (!L || !LEX[tl][lemOver] && !gloss(L.gl).length) { if (LEX[tl][lemOver]) L = { lem: lemOver, gl: "" }; else L = null } }
    if (!L) L = await srcLex(env, C, w);
    if (srcLem && L) { for (const k of [L.lem, lo(L.lem)]) { const x = LEX[tl][k]; if (x === undefined || x === "") continue; const v = typeof x === "string" ? x : x[want]; if (v) return Object.assign({}, await ruInfo(env, v, want), { src: L.lem }) } }
    const keys = []; if (L) keys.push(L.lem, lo(L.lem)); keys.push(w.f, lo(w.f));
    for (const k of keys) { const x = LEX[tl][k]; if (x === undefined || x === "") continue; const v = typeof x === "string" ? x : x[want]; if (v === undefined) continue; if (v === "") return { l: "", pos: "X", empty: 1 };
      const I = await ruInfo(env, v, want); return Object.assign({}, I, { src: L && L.lem }) }
    if (!L) return null;
    let G = gloss(L.gl); if (!G.length && L.gl) G = [L.gl.replace(/\([^)]*\)/g, "").trim()];
    const okPos = I => I && !I.unk && (I.pos === want || want === "D" && I.pos === "S" || want === "N" && I.adjN);
    // кандидаты: корпус (Dice, ×2 — если есть в толковании) + толкование tr2
    const cand = [], X = await corp(env, tl, L.id);
    if (X) for (const [r, d, g, c] of X) { if (!g && (c < 10 || d < 40)) continue; const I = await ruInfo(env, r, want); if (!okPos(I)) continue; cand.push({ I, sc: d * (g ? 2 : 1), d }) }
    for (let j = 0; j < Math.min(5, G.length); j++) { const I = await ruInfo(env, G[j], want); if (!okPos(I)) continue; if (cand.some(x => N(x.I.l) === N(I.l))) { const x = cand.find(x => N(x.I.l) === N(I.l)); if (G[j].split(" ").length > 1) x.I = I; continue } cand.push({ I, sc: j === 0 && !cand.length ? 15 : 5 - j, d: 0 }) }
    if (want === "V" && C.reflW === w) for (const x of cand) if (/(ся|сь)$/.test(x.I.l)) x.sc *= 3; else x.sc *= .5;
    if (want === "N" && w.ft && w.ft.Gender && tl === "de") for (const x of cand) if (x.I.anim && x.I.g !== "neut" && (w.ft.Gender === "Masc" && x.I.g === "femn" || w.ft.Gender === "Fem" && x.I.g === "masc" && /(in|innen)$/.test(lo(w.f)))) x.sc *= .3;
    cand.sort((a, b) => b.sc - a.sc);
    let best = cand.length ? cand[0].I : null;
    if (best && best.pos === "V" && best.asp === "perf") { const rel = x => x.I.l.slice(0, 4) === best.l.slice(0, 4) || PERF[x.I.l] === best.l;
      let im = cand.find(x => x.I.asp === "impf" && x.sc >= cand[0].sc * .2 && x.I.l !== best.l && rel(x));
      if (!im) for (const t of [best.l.replace(/ить(ся)?$/, "ать$1"), best.l.replace(/ить(ся)?$/, "ять$1"), best.l.replace(/ать(ся)?$/, "ывать$1"), best.l.replace(/ить(ся)?$/, "ивать$1")]) { if (t === best.l) continue; const I = await ruInfo(env, t, "V"); if (I.pos === "V" && I.asp === "impf" && !I.unk && N(I.l) === N(t)) { im = { I }; break } }
      if (im) best = Object.assign({}, im.I, { perf: best.l }) }
    if (!best) for (const g of G.slice(0, 5)) { const I = await ruInfo(env, g, want); if (!I || I.unk) continue; best = I; break }
    return best ? Object.assign({}, best, { src: L.lem }) : null;
  }

  /* ---------- именная группа ---------- */
  async function np(env, C, n, cas, ctx) {
    ctx = ctx || {}; const tl = C.tl, W = C.W, ks = kids(W, n.i), f = lo(n.f);
    // местоимения
    if (tl === "de" && /^(PDS)$/.test(n.xp) && /^(der|die|den|dem|denen)$/.test(f)) { const p = n.ft.Number === "Plur" || f === "denen" ? "они" : f === "die" ? "она" : "он"; return pronForm(p, cas, ctx.prep) }
    if (n.up === "PRON" || (n.up === "DET" && !ks.some(k => k.up === "NOUN") && (tl === "de" ? own(DE.pron, f) : EN.pron[f]))) {
      if (tl === "de" && /^PREL/.test(n.xp)) return relWord(env, C, n, cas);
      if (tl === "de" && /^(PRF)$/.test(n.xp)) return pronForm("себя", cas, ctx.prep);
      let p = (tl === "de" ? DE.pron : EN.pron)[f];
      if (tl === "de" && f === "sie" && n.f === "Sie" && (n.i !== C.first || (n.ft.Person === "2"))) p = "Вы";
      if (tl === "de" && /^(sie)$/.test(f) && n.ft.Number === "Plur") p = n.f === "Sie" && C.polite ? "Вы" : "они";
      if (tl === "de" && f === "ihr" && n.ft.Case === "Dat") p = "она";
      if (tl === "de" && f === "ihnen") p = n.f === "Ihnen" ? "Вы" : "они";
      if (tl === "de" && f === "es") p = ctx.subj ? "это" : "это";
      if (tl === "en" && f === "it") p = "это";
      if (tl === "en" && f === "you") p = C.youPl ? "вы" : "ты";
      if (tl === "en" && f === "that" && ctx.rel) return relWord(env, C, n, cas);
      if (p === "man") return "";
      if (p === "один") return adjForm(env, "один", { cas, g: "masc", num: "sing" });
      if (p === "оба") return "оба";
      if (p && C.q && /^(что-то|кто-то)$/.test(p)) return pronForm(p, cas, ctx.prep).replace(/-то$/, "-нибудь");
      if (p) return pronForm(p, cas, ctx.prep);
    }
    if (tl === "en" && /^(little|lot|bit)$/.test(f) && ks.some(x => /^a$/i.test(x.f))) return f === "lot" ? "много" : "немного";
    if (n.up === "NUM" && !ks.some(k => k.up === "NOUN")) return numWord(n, tl) != null ? String(numWord(n, tl) === +n.f ? n.f : RUNUM[numWord(n, tl)] || n.f) : n.f;
    // существительное (или прилагательное в роли существительного)
    let I;
    if (tl === "de" && /^(Frau|Herr|Herrn)$/.test(n.f) && ks.some(k => k.up === "PROPN" && (/^(flat|appos|nmod|compound)/.test(k.rel)))) { const k = ks.find(k => k.up === "PROPN"); const J = await nameInfo(env, C, k); return (n.f === "Frau" ? "госпожа" : (await nounForm(env, await ruInfo(env, "господин", "N"), cas, "sing"))) + " " + (J.translit ? J.form : J.pos === "N" ? cap1(n.f === "Frau" ? J.l : await nounForm(env, J, cas, "sing")) : J.form || k.f) }
    if (tl === "de" && n.up === "PROPN" && ks.some(k => /^(Frau|Herr|Herrn)$/.test(k.f))) { const k = ks.find(k => /^(Frau|Herr|Herrn)$/.test(k.f)); const J = await nameInfo(env, C, n); return (k.f === "Frau" ? "госпожа" : await nounForm(env, await ruInfo(env, "господин", "N"), cas, "sing")) + " " + (J.translit ? J.form : J.pos === "N" ? cap1(k.f === "Frau" ? J.l : await nounForm(env, J, cas, "sing")) : J.form || n.f) }
    const L0 = await srcLex(env, C, n);
    const common = n.up === "PROPN" && L0 && /^[A-ZÄÖÜ]/.test(L0.lem) && /^[а-яё]/.test(gloss(L0.gl)[0] || "") && ks.some(k => k.rel === "det");
    if ((n.up === "PROPN" && !common) || tl === "de" && n.up === "NOUN" && !L0) I = await nameInfo(env, C, n);
    else I = await ruWord(env, C, n, n.up === "ADJ" ? "A" : "N");
    if (!I) { C.unk.push(n.f); I = { l: n.f, pos: "X", form: n.f } }
    if (tl === "de" && /^(Mann|Frau|Männer|Frauen)$/.test(n.f) && ks.some(k => k.xp === "PPOSAT")) I = await ruInfo(env, /^M/.test(n.f) ? "муж" : "жена", "N");
    if (tl === "en" && /^(husband|wife)$/.test(f)) I = await ruInfo(env, f === "husband" ? "муж" : "жена", "N");
    let num = await nNum(env, C, n);
    if (I.pl) num = "plur";
    let neg = false, pre = [], post = [], qty = null, ofCase = null;
    // зависимые
    for (const k of ks) {
      const kf = lo(k.f), rel = k.rel.split(":")[0];
      if (rel === "case" || rel === "punct" || rel === "cc" || rel === "mark") continue;
      if (rel === "det" || (rel === "nmod" && k.xp === "PRP$") || rel === "nmod:poss") {
        if (tl === "de") {
          if (/^PPOSAT$/.test(k.xp) || /^(mein|dein|sein|ihr|unser|euer)/i.test(kf) && k.up === "DET" && k.xp !== "ART") { pre.push({ poss: possOwner(C, k), w: k }); continue }
          if (/^kein/.test(kf)) { neg = true; continue }
          if (/^(dies|jen)/.test(kf)) { pre.push({ adj: /^jen/.test(kf) ? "тот" : "этот" }); continue }
          if (/^jed/.test(kf)) { pre.push({ adj: "каждый" }); continue }
          if (/^all/.test(kf)) { pre.push({ adj: "весь" }); num = num; continue }
          if (/^(welch)/.test(kf)) { pre.push({ adj: "какой" }); continue }
          if (/^(viel|mehrer|einig|wenig|manch)/.test(kf)) { qty = { w: /^viel/.test(kf) ? "много" : /^wenig/.test(kf) ? "мало" : /^manch/.test(kf) ? null : "несколько" }; if (!qty.w) pre.push({ adj: "некоторый" }); continue }
          if (/^(beid)/.test(kf)) { pre.push({ adj: "оба" }); continue }
          if (/^(ander)/.test(kf)) { pre.push({ adj: "другой" }); continue }
          if (/^(solch)/.test(kf)) { pre.push({ adj: "такой" }); continue }
          if (/^(was)$/.test(kf)) { pre.push({ adj: "какой" }); continue }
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
          if (/^(many|much)$/.test(kf)) { qty = { w: "много" }; continue }
          if (/^(another|other)$/.test(kf)) { pre.push({ adj: "другой" }); continue }
          if (/^(both)$/.test(kf)) { pre.push({ adj: "оба" }); continue }
          continue }
      }
      if (rel === "nummod" || (rel === "det" && k.up === "NUM")) { const v = numWord(k, tl); qty = { n: v != null ? v : null, w: v != null && /^\d/.test(k.f) ? k.f : v != null ? RUNUM[v] : k.f }; if (v === 1) { qty = null; pre.push({ adj: "один" }) } continue }
      if (rel === "amod" || (rel === "advmod" && k.up === "ADJ")) {
        if (tl === "en" && /^(many|much|few|several)$/.test(kf)) { qty = { w: kf === "few" ? "мало" : kf === "several" ? "несколько" : "много" }; continue }
        if (tl === "de" && /^(viel|wenig|mehrer|einig)/.test(kf)) { qty = { w: /^viel/.test(kf) ? "много" : /^wenig/.test(kf) ? "мало" : "несколько" }; continue }
        if (k.up === "NUM" || /^ADJ/.test(k.xp) && numWord(k, tl) != null) { const v = numWord(k, tl); qty = { n: v, w: RUNUM[v] || k.f }; continue }
        const A = await ruWord(env, C, k, "A"); if (A && A.pos === "A") pre.push({ adj: A.l, sub: await advDeps(env, C, k) }); else if (A) pre.push({ raw: A.l }); else C.unk.push(k.f); continue }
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
      if (rel === "compound") { const A = await ruWord(env, C, k, "N"); if (A) post.push(await nounForm(env, A, "gen", "sing")); continue }
      if (rel === "acl") { const rc = await clause(env, C, k, { rel: { I, num, n } }); if (rc) post.push(", " + rc.text + (C.lastComma(k) ? "," : "")); continue }
      if (rel === "conj") continue;
      if (rel === "advmod") { if (ctx.pred) continue; const A = await ruWord(env, C, k, "D"); if (A && A.l) pre.unshift({ raw: A.l }); continue }
      if (rel === "nmod" || rel === "obl") continue;
    }
    // форма существительного
    let head;
    const g = I.g || "masc", anim = !!I.anim;
    let nc = cas, nn = num;
    if (neg && ctx.negGen) nc = "gen";
    if (qty) {
      if (qty.w === "много" || qty.w === "мало" || qty.w === "несколько") { pre.unshift({ raw: qty.w }); if (/^(nom|acc)$/.test(nc)) { nc = "gen"; nn = qty.w === "несколько" ? "plur" : num } else nn = "plur" }
      else if (qty.n != null) { const k = numClass(qty.n);
        let qw = qty.w; if (qty.n === 2 && g === "femn" && !/^\d/.test(qw)) qw = "две";
        if (/^(nom|acc)$/.test(nc)) { if (k === 2) { nc = "gen"; nn = "sing" } else if (k === 5) { nc = "gen"; nn = "plur" } else nn = "sing" }
        else { nn = "plur"; if (!/^\d/.test(qw) && qty.n < 5) qw = (await infl(env, qty.n === 2 ? "два" : qty.n === 3 ? "три" : "четыре", CASE[nc])) || qw }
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
    }
    // имя из нескольких слов: Frau Berg, Anna Müller
    const flat = ks.filter(k => (/^flat/.test(k.rel) || k.rel === "compound" && k.up === "PROPN") && !k._used);
    let fl = ""; for (const k of flat) { const J = await nameInfo(env, C, k); fl += " " + (J.translit ? J.form : J.pos === "N" ? cap1(await nounForm(env, J, nc, "sing")) : J.form || k.f) }
    let s = [...outPre, head + fl, ...post].join(" ").replace(/ ,/g, ",").replace(/\s+/g, " ").trim();
    // однородные: A und B
    const cj = ks.filter(k => k.rel === "conj" && k.up !== "VERB");
    for (const k of cj) { const cc = kids(W, k.i).find(x => x.rel === "cc"); const cw = cc ? ccWord(cc, tl) : ","; s += (cw === "," ? ", " : " " + cw + " ") + await np(env, C, k, cas, ctx) }
    if (neg) C.negNP = true;
    return s;
  }
  /* число существительного: формы morph.js (Schläger — и ед., и мн.) + артикль; при сомнении — признак сети */
  async function nNum(env, C, n) {
    if (n._num) return n._num; const tl = C.tl; let r = n.ft.Number === "Plur" ? "plur" : "sing";
    if (tl === "en") r = /^NNP?S$/.test(n.xp) ? "plur" : "sing";
    else if (n.up === "NOUN") { try { const L = await srcLex(env, C, n); const R = await env.M.analyze("de", n.f, env.load, L ? L.lem : undefined); const c = [].concat(...R.filter(x => x.pos === "N").map(x => x.cells));
        const S = c.some(x => /S$/.test(x)), P = c.some(x => /P$/.test(x)); const d = kids(C.W, n.i).find(x => x.rel === "det");
        if (S && !P) r = "sing"; else if (P && !S) r = "plur"; else if (S && P) { if (d && /^(ein|eine|einen|einem|einer|eines|jede[nmrs]?|diese[mrs]|dieses)$/i.test(d.f)) r = "sing"; else if (d && /^(die|den|der|meine|deine|seine|ihre|unsere|eure|keine|diese|alle|viele)$/i.test(d.f) && n.ft.Number === "Plur") r = "plur"; else if (kids(C.W, n.i).some(x => x.rel === "nummod" && numWord(x, tl) > 1)) r = "plur"; else if (!d && !kids(C.W, n.i).some(x => x.rel === "nmod:poss")) r = "plur"; else r = n.ft.Number === "Plur" && !(d && /^(meinen|deinen|seinen|ihren|unseren|euren|keinen|einen|den)$/i.test(d.f) && c.includes("accS")) ? "plur" : "sing" } } catch (e) { } }
    n._num = r; return r }
  const numWord = (k, tl) => { const f = lo(k.f); if (/^\d+$/.test(f)) return +f; if (own(NUMS[tl], f)) return NUMS[tl][f]; return null };
  const ccWord = (cc, tl) => ({ und: "и", oder: "или", aber: "но", sondern: "а", sowie: "а также", and: "и", or: "или", but: "но", "&": "и" })[lo(cc.f)] || "и";
  function possOwner(C, k) { const f = lo(k.f).replace(/(e|er|en|em|es|s)$/, "").replace(/^unser$/, "unser"); const b = f.replace(/^(mein|dein|sein|ihr|unser|eur|euer).*$/, "$1");
    if (b === "ihr") return /^Ihr/.test(k.f) ? "Вы" : k.ft.Number === "Plur" && false ? "они" : (k.ft.Person === "3" && C.ihrPl ? "они" : "она"); return DE.poss[b] || "он" }
  async function possForm(env, C, owner, h, ctx) {
    // свой — если владелец = подлежащее (кроме 3 лица разных людей)
    const subj = C.cl && C.cl.subjP;
    if (subj && subj === owner && !ctx.subj) return adjForm(env, "свой", h);
    const cl = C.cl; if (cl && !ctx.subj && cl.sPer === 3 && /^(он|она|оно|они)$/.test(owner) && !/^(Вы)$/.test(subj || "") && (owner === "он" && cl.sNum === "sing" && cl.sG !== "femn" || owner === "она" && (cl.sNum === "sing" && cl.sG === "femn" || cl.sNum === "plur"))) return adjForm(env, "свой", h);
    const p = POSS[owner]; if (!p) return owner;
    if (/^(его|её|их)$/.test(p)) return p;
    const f = await adjForm(env, p.toLowerCase(), h); return owner === "Вы" ? cap1(f) : f;
  }
  async function nameInfo(env, C, n) {
    if (!env.name && C.env) env = C.env;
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
    o = o.replace(/(.)х$/, "$1").replace(/ах(?=[бвгдклмнпрстфц])/g, "а").replace(/ех(?=[бвгдклмнпрстфц])/g, "е").replace(/л$/, "ль").replace(/л(?=[бвгдкмнпрстфхцчш])/g, "ль");
    return o ? cap1(o) : w }
  function nameDecl(f, g, cas) {           // несклоняемое по словарю имя: Финн → Финна, Лена → Лену
    if (!/^[А-ЯЁ]/.test(f) || cas === "nom") return f;
    if (g === "femn") { if (!/[ая]$/.test(f)) return f; const st = f.slice(0, -1), soft = /я$/.test(f) || /[гкхжчшщ]$/.test(st); return st + { gen: soft ? "и" : "ы", dat: "е", acc: /я$/.test(f) ? "ю" : "у", ins: /я$/.test(f) ? "ей" : "ой", loc: "е", loc2: "е" }[cas] }
    if (/[бвгджзклмнпрстфхцчшщ]$/.test(f)) return f + { gen: "а", dat: "у", acc: "а", ins: /[жчшщц]$/.test(f) ? "ем" : "ом", loc: "е", loc2: "е" }[cas];
    if (/ь$/.test(f)) return f.slice(0, -1) + { gen: "я", dat: "ю", acc: "я", ins: "ем", loc: "е", loc2: "е" }[cas];
    return f }
  async function relWord(env, C, n, cas) {     // der / die / das (относительное) → который
    const R = C.relHead; if (!R) return pronForm("кто", cas);
    return adjForm(env, "который", { cas, g: R.I.g || "masc", num: R.num, anim: R.I.anim });
  }
  async function advDeps(env, C, k) { const a = kids(C.W, k.i).filter(x => x.rel === "advmod"); const o = []; for (const x of a) { const A = await ruWord(env, C, x, "D"); if (A && A.l) o.push(A.l) } return o.join(" ") }

  /* ---------- предложная группа ---------- */
  async function pp(env, C, n, pctx) {
    pctx = pctx || {};
    if (C.tl === "en" && lo(n.f) === "time" && kids(C.W, n.i).some(x => x.rel === "case" && lo(x.f) === "on")) return "вовремя";
    const tl = C.tl, W = C.W, c = kids(W, n.i).filter(x => x.rel === "case"), f = lo(n.f);
    if (!c.length) return np(env, C, n, n.ft.Case === "Dat" ? "dat" : n.ft.Case === "Gen" ? "gen" : "acc");
    const P = c.map(x => lo(x.f)).filter(x => !/^(dem|der|den|das|des|the)$/.test(x)), p = P[0] || "";
    let dc = (n.ft.Case || (c[0].ft && c[0].ft.Case) || "").toLowerCase(); dc = dc === "acc" ? "acc" : dc === "dat" ? "dat" : dc === "gen" ? "gen" : "";
    // устойчивые
    if (tl === "de") {
      if (/^(hause)$/.test(f)) return p === "nach" ? "домой" : p === "zu" ? "дома" : p === "von" ? "из дома" : "дом";
      if (p === "um" && /^uhr$/.test(f)) return "в " + await np(env, C, n, "acc");
    } else {
      if (f === "home") return p === "at" ? "дома" : "домой";
      if (p === "by" && /^(bus|car|train|plane|bike|taxi|tram|metro|subway|boat)$/.test(f)) { const I = await ruWord(env, C, n, "N"); return "на " + await nounForm(env, I, "loc", "sing") }
    }
    const I = await ruWord(env, C, n, "N"); const rl = I ? N(I.l) : "";
    // время: am Montag, im Januar, am Abend, im Sommer
    if (I && I.pos === "N") {
      const det = kids(W, n.i).filter(x => x.rel === "det" || x.rel === "amod" || x.rel === "nummod");
      if (DAYS.has(rl) && /^(an|on|am)$/.test(p) && !det.some(x => x.rel === "amod")) return "в " + await nounForm(env, I, "acc", n.ft.Number === "Plur" || /S$/.test(n.xp) ? "plur" : "sing");
      if (own(PARTDAY, rl) && /^(an|in|am|im|during|in)$/.test(p) && !det.some(x => x.rel === "amod" || /^(dies|this|that|jen)/i.test(x.f))) return PARTDAY[rl];
      if (rl === "выходные" && /^(an|am|über|at|on|over)$/.test(p)) return "на выходных";
      if (MONTHS.has(rl) && /^(in|im)$/.test(p)) return "в " + await nounForm(env, I, "loc", "sing");
    }
    if (/^(als|than)$/.test(p) && C.cmp !== undefined) { return ", чем " + await np(env, C, n, "nom") }
    let R;
    if (tl === "de") {
      R = PREP_DE[p + "|" + dc] || PREP_DE[p];
      if (p === "nach" && I && I.pos === "N" && !I.name && !kids(W, n.i).some(x => x.up === "PROPN")) R = n.up === "PROPN" ? ["в", "acc"] : ["после", "gen"];
      if (p === "nach" && n.up === "PROPN") R = ["в", "acc"];
      if (p === "zu" && I && !I.anim) R = [NA.has(rl) ? "на" : "в", "acc"];
      if (p === "zu" && I && I.anim) R = ["к", "dat"];
      if (p === "bei" && I && !I.anim && !I.name) R = [NA.has(rl) ? "на" : "в", "loc2"];
      if (p === "an" && dc === "acc" && I && !I.anim) R = [NA.has(rl) || /^(стол|окно|доска|стена|море|озеро)$/.test(rl) ? "к" : "в", rl === "море" || rl === "озеро" ? "dat" : "dat"];
      if (p === "an" && dc === "dat" && I && /^(стол|окно|дверь|касса|стойка)$/.test(rl)) R = ["у", "gen"];
      if (p === "an" && dc !== "acc" && I && /^(конец|начало|середина|день|вечер|утро)$/.test(rl)) R = ["в", rl === "день" || rl === "вечер" || rl === "утро" ? "acc" : "loc2"];
      if (p === "nach" && /^(rechts|links|oben|unten|vorne|hinten)$/i.test(n.f)) return { rechts: "направо", links: "налево", oben: "наверх", unten: "вниз", vorne: "вперёд", hinten: "назад" }[lo(n.f)];
      if (p === "mit" && I && /^(автобус|поезд|машина|такси|велосипед|самолет|метро|трамвай|электричка|мотоцикл|корабль|лодка|автомобиль)$/.test(rl)) R = ["на", "loc2"];
      if (p === "von" && I && I.anim) R = ["от", "gen"];
      if (p === "von" && I && !I.anim && !I.name) R = [NA.has(rl) ? "с" : "из", "gen"];
      if (p === "auf" && /^(englisch|deutsch|russisch|ukrainisch|französisch|spanisch|italienisch)$/i.test(n.f)) return "на " + (await adjForm(env, (await ruWord(env, C, n, "A") || {}).l || "немецкий", { cas: "loc", g: "masc", num: "sing" }));
      if (p === "seit" && W.some(x => /^(schon|bereits)$/i.test(x.f))) C.seitU = 1;
      if (p === "seit" && kids(W, n.i).some(x => x.rel === "nummod" || /^(ein|zwei|drei|vier|fünf|viele|einig|mehrer|lange)/i.test(x.f)) || p === "seit" && /^(jahr|monat|woche|tag|stunde|minute)/i.test(f)) R = ["уже", "acc"];
      if (p === "vor" && /^(jahr|monat|woche|tag|stunde|minute|zeit)/i.test(f)) { const t = await np(env, C, n, "acc"); return t + " назад" }
      if (p === "in" && dc === "dat" && /^(jahr|monat|woche|tag|stunde|minute)/i.test(f) && kids(W, n.i).some(x => x.rel === "nummod" || /^(ein|zwei|drei|vier|fünf)/i.test(x.f))) R = ["через", "acc"];
      if ((p === "in" || p === "an" || p === "auf") && dc === "dat" && R && I && I.pos === "N" && !(p === "an" && /^(конец|начало|середина|день|вечер|утро|стол|окно|дверь|касса|стойка)$/.test(rl))) R = [p === "in" ? (NA.has(rl) ? "на" : "в") : p === "auf" ? "на" : (NA.has(rl) ? "на" : R[0]), R[1]];
      if (p === "in" && dc === "acc" && I && NA.has(rl)) R = ["на", "acc"];
      if (p === "über" && !dc) R = ["о", "loc"];
      if (p === "für" && /^(woche|tag|monat|jahr|stunde|minute)/i.test(f)) R = ["на", "acc"];
    } else {
      R = PREP_EN[p];
      if (p === "to" && I && I.anim) R = ["к", "dat"];
      if ((p === "to" || p === "into") && I && NA.has(rl)) R = ["на", "acc"];
      if ((p === "in" || p === "at") && I && NA.has(rl)) R = ["на", "loc2"];
      if (p === "at" && I && I.anim) R = ["у", "gen"];
      if (p === "from" && I && I.anim) R = ["от", "gen"];
      if (p === "from" && I && NA.has(rl)) R = ["с", "gen"];
      if (p === "in" && /^(year|month|week|day|hour|minute)s?$/.test(f) && kids(W, n.i).some(x => x.rel === "nummod" || /^(a|an)$/.test(lo(x.f)))) R = ["через", "acc"];
      if (p === "for" && /^(year|month|week|day|hour|minute)s?$/.test(f)) { return await np(env, C, n, "acc") }
      if (p === "at" && /^\d/.test(n.f)) R = ["в", "acc"];
      if (p === "on" && /^(monday|tuesday|wednesday|thursday|friday|saturday|sunday)s?$/i.test(n.f)) R = ["в", "acc"];
    }
    if (!R) R = ["", "acc"];
    if (R[0] === "уже" && C.seitU) R = ["", R[1]];
    const body = await np(env, C, n, R[1], { prep: R[0], pred: pctx.pred });
    let pr = R[0];
    if (pr === "с" && /^(с|з|ш|ж)[^аеёиоуыэюяaeiou]/i.test(body)) pr = "со"; if (pr === "в" && /^(в|ф)[^аеёиоуыэюя]/i.test(body)) pr = "во"; if (pr === "к" && /^(к|г)[^аеёиоуыэюя]/i.test(body)) pr = "ко";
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
      const auxL = []; for (const a of aux) auxL.push({ w: a, l: await lemOf(a) });
      const prt = ks.find(k => k.rel === "compound:prt");
      let main = h, mainLem = h.up === "VERB" || h.up === "AUX" ? await lemOf(h) : null;
      if (prt && mainLem) { const full = lo(prt.f) + mainLem.replace(/^.*\|/, ""); const e = await trVal(env, tl, full); if (e !== undefined) { mainLem = full; h._lexP = full } }
      if (tl === "en" && prt && mainLem) { const ph = mainLem + " " + lo(prt.f); const e = await trVal(env, tl, ph); if (e !== undefined) { mainLem = ph; h._lexP = ph } }
      let isPred = !!cop || (h.up !== "VERB" && h.up !== "AUX");
      // время / наклонение / залог
      let tense = "pres", modal = null, pass = false, cond = false, fut = false, perf = false, imp = false;
      let finLem = fin ? (fin === h ? mainLem : await lemOf(fin)) : null;
      const ftT = fin && fin.ft.Tense, ftM = fin && fin.ft.Mood;
      if (tl === "de") {
        for (const a of auxL) { if (/^VM/.test(a.w.xp) || /^(können|müssen|wollen|sollen|dürfen|mögen|möchten)$/.test(a.l)) modal = a; if (a.w.rel === "aux:pass" && a.l !== "sein") pass = true;
          if (a.l === "werden" && !pass) { if ((/^VVPP$/.test(h.xp) || (await deCells(env, C, h)).includes("pt2") && !(await deCells(env, C, h)).some(x => /^pres|inf/.test(x))) && !modal) pass = true; else fut = true }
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
        if (!fin && h.i === C.first && /en$/.test(lo(h.f)) && has("nsubj").some(s => s.f === "Sie" && s.i === h.i + 1) && !C.q) imp = true;
        { const own0 = new Set([h.i]); for (const k of ks) if (!/^(advcl|ccomp|csubj|parataxis|punct|discourse|vocative)$/.test(k.rel.split(":")[0])) for (const j of span(W, k.i)) own0.add(j); for (const a of aux) own0.add(a.i);
          const st = Math.min(...own0); const vf0 = fin || h; if (vf0.i === st && st !== C.first && !C.q && /en$/.test(lo(vf0.f)) && has("nsubj").some(s => s.f === "Sie" && s.i === vf0.i + 1)) imp = true }
        // sein + Partizip II без движения — состояние: «ist geschlossen» → «закрыто»
        if (perf && auxL.some(a => a.l === "sein") && !auxL.some(a => a.l === "haben")) { const R = await deVerbAux(env, C, h); if (R === "h") { C.stative = h } }
        if (perf) tense = "past";
        if (fut) tense = "fut";
        if (ks.some(k => k.rel === "mark" && /^(damit)$/i.test(k.f)) && has("nsubj").length) { tense = "past"; C.chtoby = h }
        if (C.stative === h) { isPred = true; perf = false; tense = (await pastForm(env, C, fin || h)) && fin ? "past" : "pres"; if (fin && /^(ist|bin|bist|sind|seid)$/.test(lo(fin.f))) tense = "pres"; h._adjP = 1 }
      } else {
        for (const a of auxL) { if (a.w.xp === "MD" || /^(can|could|must|should|will|would|may|might|shall)$/.test(a.l)) modal = a; if (a.w.rel === "aux:pass") pass = true;
          if (/^(have|has|had)$/.test(lo(a.w.f)) && /VBN$/.test(h.xp)) perf = true }
        if (modal && /^(will|shall)$/.test(lo(modal.w.f))) { fut = true; modal = null }
        if (modal && /^('ll)$/.test(lo(modal.w.f))) { fut = true; modal = null }
        if (modal && lo(modal.w.f) === "would") { cond = true; modal = null }
        const gt = aux.find(a => lo(a.f) === "going") || null;
        if (fin && /^(VBD)$/.test(fin.xp)) tense = "past";
        if (perf) tense = "past";
        if (fut) tense = "fut";
        if (h.xp === "VB" && !fin && !aux.length && h.i === C.first && !has("nsubj").length) imp = true;
        if (h.xp === "VB" && aux.some(a => lo(a.f) === "do" && a.i === C.first) && !has("nsubj").length) imp = true;
        if (/^(let)$/.test(lo(h.f)) && h.i === C.first) imp = true;
      }
      // отрицание
      const negW = ks.find(k => (k.rel === "advmod" || k.rel === "neg") && (tl === "de" ? lo(k.f) === "nicht" : /^(not|n't|never)$/.test(lo(k.f))));
      let neg = !!negW; const never = negW && lo(negW.f) === "never";
      // подлежащее
      const subj = has("nsubj")[0] || has("expl").find(x => x.rel === "expl" && false) || null;
      let sP = null, sNum = "sing", sPer = 3, sG = "masc", sText = "", man = false, sAnimI = null;
      if (isPred && (h.up === "ADJ" || h.up === "ADV") && ks.find(k => /^(mir|dir|ihm|uns|euch|ihnen)$/.test(lo(k.f)) && (/^nsubj/.test(k.rel) || /^(obl|iobj|obj)/.test(k.rel)))) { const d = ks.find(k => /^(mir|dir|ihm|uns|euch|ihnen)$/.test(lo(k.f))); cl.dat = d; }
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
        }
        cl.subjP = sP;
      }
      if (tl === "de" && !subj && h.ft.Person === "2" && fin && /st$/.test(lo(fin.f))) { sP = "ты"; sPer = 2 }
      if (!subj && opt.inh) { sPer = opt.inh.sPer; sNum = opt.inh.sNum; sG = opt.inh.sG; sP = opt.inh.sP; if (opt.inh.imp && !fin) imp = true; cl.subjP = sP }
      if (imp && tl === "de") { const c = await deCells(env, C, fin || h); if (c.includes("imp.p") && !c.includes("imp.s")) h._impP = 1 }
      if (imp) { const iv = fin || h; sPer = 2; sNum = subj && (subj.f === "Sie" || lo(subj.f) === "ihr") || (tl === "de" && /(t|en)$/.test(lo(iv.f)) && !/^(sei|komm)/i.test(iv.f) && !/st$/.test(lo(iv.f)) && (iv.xp !== "VVIMP" || /[^aeiou]t$/.test(lo(iv.f)) && iv.ft.Number === "Plur" || /^(lest|kommt|macht|geht|seid|nehmt|gebt|schaut|hört|schreibt|sagt|esst|trinkt)$/i.test(iv.f))) ? "plur" : "sing"; if (tl === "de" && fin && /^(lass|lasst|lassen)$/i.test(fin.f)) sNum = "plur";
        if (h._impP) sNum = "plur";
        cl.subjP = sNum === "plur" ? (subj && subj.f === "Sie" || C.polite ? "Вы" : "вы") : "ты" }
      if (tl === "en" && imp) sNum = C.youPl ? "plur" : "sing";
      cl.sPer = sPer; cl.sNum = sNum; cl.sG = sG;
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
        if (tl === "de" && /^(haben|hat|habe)$/.test(vlem) && !perf) special = "have";
        if (tl === "en" && vlem === "have" && !aux.some(a => /^(to)$/.test(lo(a.f))) && !kids(W, h.i).some(k => k.rel === "xcomp")) special = "have";
        if (tl === "de" && vlem === "geben" && ks.some(k => k.rel === "expl" || (k.rel === "nsubj" && lo(k.f) === "es"))) special = "exist";
        if (tl === "de" && /^(heißen)$/.test(vlem)) special = "name";
        if (tl === "de" && /^(brauchen)$/.test(vlem) && has("obj").length) special = "need";
        if (tl === "en" && /^(need)$/.test(vlem) && has("obj").length) special = "need";
        if (tl === "en" && /^(like)$/.test(vlem) && has("obj").length && !has("xcomp").length) special = "like";
        if (tl === "de" && /^(gefallen|schmecken)$/.test(vlem)) special = "like0";
        if (tl === "de" && /^(mögen)$/.test(vlem) && !/^möcht/i.test(h.f) && has("obj").length) special = "like";
        if (special === "have") { const o = has("obj")[0]; const ol = o ? lo(((await srcLex(env, C, o)) || {}).lem || o.f) : ""; if (/^(hunger|durst|angst|recht|glück|lust|fieber|kopfschmerzen|bauchschmerzen|schmerzen|hungry|thirsty)$/.test(ol)) special = "have:" + ol;
          if (tl === "de" && gern && /^(hätte|hätten|hättest)$/i.test((fin || h).f)) special = "wish" }
        if (tl === "de" && /^(stimmen)$/.test(vlem) && !has("obj").length) special = "true";
        if (/^(regnen|schneien|rain|snow)$/.test(vlem)) special = "weather";
        if (tl === "de" && vlem === "gehen" && ks.some(k => /^nsubj/.test(k.rel) && lo(k.f) === "es")) special = "geht";
        if (tl === "de" && /^(werden)$/.test(vlem) && !aux.length) special = "become";
        if (ks.some(k => (k.rel === "expl:pv" || /^(obj|expl)/.test(k.rel) && k.xp === "PRF") || tl === "de" && k.rel === "obj" && /^(mich|dich|uns|euch)$/.test(k.f) && reflOf(sP, k.f))) C.reflW = h;
        VL = /^möcht/i.test(h.f) ? await ruInfo(env, "хотеть", "V") : await ruWord(env, C, h, "V", h._lexP || null);
        if (C.reflW === h && VL && VL.pos === "V" && !/(ся|сь)$/.test(VL.l)) { const R2 = await ruInfo(env, VL.l + (/[аеиоуыэюя]$/.test(VL.l) ? "сь" : "ся"), "V"); const R3 = R2.pos === "V" ? R2 : await ruInfo(env, VL.l + "ся", "V"); if (R3.pos === "V" && !R3.unk) VL = Object.assign({}, R3, { perf: VL.perf ? VL.perf + "ся" : undefined }) }
        if (tl === "de" && /^(können)$/.test(vlem) && has("obj").length && !aux.length) VL = await ruInfo(env, "знать", "V");
        if (/^(scheinen|shine)$/.test(vlem) && has("nsubj").some(k => /^(sonne|sun|mond|moon)$/i.test(k.f))) VL = await ruInfo(env, "светить", "V");
        if (tl === "de" && /^(lieber)$/i.test((ks.find(k => k.rel === "advmod" && /^lieber$/i.test(k.f)) || {}).f || "")) C.lieber = h;
        if (imp && /kommen$/.test(vlem) && ks.some(k => /^(her|hierher|herein|rein)$/i.test(k.f) || prt && /^(her|herein)$/i.test(prt.f))) { VL = await ruInfo(env, "идти", "V"); C.here = h }
        if (tl === "de" && /^(kommen)$/.test(vlem) && ks.some(k => /^spät$/i.test(k.f) || kids(W, k.i).some(x => /^spät$/i.test(x.f)) && /^zu$/i.test(k.f))) { VL = await ruInfo(env, "опаздывать", "V"); C.late = h }
        if (VL && VL.pos !== "V") { const V2 = await ruInfo(env, VL.l, "V"); if (V2 && V2.pos === "V") VL = V2 }
      }
      if (tl === "en" && special === null && !isPred && h.i && lo(h.f) === "there") special = null;
      // there is / are
      const thereE = tl === "en" && ks.find(k => k.rel === "expl" && lo(k.f) === "there");
      if (thereE) special = "exist";
      // зависимые
      for (const k of ks) {
        const r = k.rel, r0 = r.split(":")[0];
        if (k === negW || k === prt || k === cop || /^aux/.test(r) || r === "punct" || k === gern) continue;
        if (isPred && /^(NOUN|PROPN|PRON|ADJ|NUM)$/.test(h.up) && /^(acl|amod|det|nmod|nummod|appos|flat|compound|case)$/.test(r0) && !(r0 === "nmod" && false)) continue;
        if (/^nsubj/.test(r) && kids(W, k.i).some(x => x.rel === "case" && /^(als|than|wie|as)$/i.test(x.f))) { parts.push({ i: k.i, role: "A", t: await pp(env, C, k) }); continue }
        if (cl.dat === k) { parts.push({ i: k.i, role: "I", t: pronForm(k.f === "Ihnen" && k.i !== C.first ? "Вы" : DE.pron[lo(k.f)] || "он", "dat") }); continue }
        if (r0 === "advmod" && /^(später|früher|danach|vorher|later|earlier|ago)$/i.test(k.f)) { const t = ks.find(x => x.i === k.i - 1 && /^(obl|nmod|obj)/.test(x.rel) && TIMEN.test(x.f.replace(/n$/, "").replace(/s$/, "")) || x.i === k.i - 1 && /^(Minuten|Stunden|Tage|Wochen|Monate|Jahre|minutes|hours|days|weeks|months|years)$/i.test(x.f));
          if (t) { C.done.add(t.i); const q = await np(env, C, t, "acc"); parts.push({ i: t.i, role: "D", t: /^(später|danach|later)$/i.test(k.f) ? "через " + q : q + " назад" }); continue } }
        if (C.done.has(k.i)) continue;
        if (/^(obl|nmod|obj)/.test(r0) && ks.some(x => x.i === k.i + 1 && /^(später|früher|danach|vorher|later|earlier|ago)$/i.test(x.f))) continue;
        if (r0 === "nsubj") { if (man || (sP === "это" && special === "exist")) continue;
          if (isPred && tl === "de" && lo(k.f) === "es" && (h.up === "ADJ" || h.up === "ADV")) { cl.impers = 1; continue }
          if (isPred && tl === "en" && lo(k.f) === "it" && (h.up === "ADJ") && /^(cold|warm|hot|windy|sunny|cloudy|late|early|dark|light|nice|interesting|boring|difficult|easy|important|possible|necessary|good|bad|great|fun)$/i.test(h.f)) { cl.impers = 1; continue }
          if (special === "name") { parts.push({ i: k.i, role: "S", t: k.up === "PRON" ? pronForm(sP || "он", "acc") : await np(env, C, k, "acc") }); continue }
          if (special === "have") { let t = k.up === "PRON" ? "у " + pronForm(sP || "он", "gen", true) : "у " + await np(env, C, k, "gen", { prep: "у" }); if (C.q) t = t.replace(/-то$/, "-нибудь"); parts.push({ i: k.i, role: "S", t }); continue }
          if (special === "need") { parts.push({ i: k.i, role: "S", t: k.up === "PRON" ? pronForm(sP || "он", "dat") : await np(env, C, k, "dat") }); continue }
          if (special === "like") { parts.push({ i: k.i, role: "S", t: k.up === "PRON" ? pronForm(sP || "он", "dat") : await np(env, C, k, "dat") }); continue }
          if (special === "exist" && (lo(k.f) === "es")) continue;
          if (pass && r === "nsubj:pass" && !(tl === "de" && !auxL.some(a => a.l === "werden"))) { objs.push(k); parts.push({ i: k.i, role: "O", t: await np(env, C, k, "acc"), pass: 1 }); continue }
          if (imp && !(tl === "de" && k.f === "Sie" && false)) continue;
          parts.push({ i: k.i, role: "S", t: await np(env, C, k, "nom", { subj: 1 }), rel: isRelW(k, tl) }); continue }
        if (r0 === "expl") continue;
        if (tl === "de" && (r === "obj" || r === "iobj" || r0 === "obl" && !kids(W, k.i).some(x => x.rel === "case")) && /^(mir|dir|ihm|ihnen|Ihnen|euch|uns)$/.test(k.f) && (k.ft.Case === "Dat" || /^(mir|dir|ihm|ihnen|Ihnen)$/.test(k.f))) { if (/^(mir|dir|uns|euch)$/.test(k.f) && reflOf(sP, k.f)) { C.refl = 1; continue } parts.push({ i: k.i, role: "I", t: await np(env, C, k, "dat") }); continue }
        if (tl === "de" && (r === "obj" || r0 === "expl") && /^PRF$/.test(k.xp) || tl === "de" && r === "obj" && /^(mich|dich|uns|euch)$/.test(k.f) && reflOf(sP, k.f)) { C.refl = 1; continue }
        if (r === "obj" || r === "dobj") { objs.push(k);
          let c = "acc";
          if (special === "have" || special === "exist" || special === "need") c = (neg || C.negNP && false || hasKein(W, k, tl)) ? "gen" : "nom";
          if (special === "like") c = "nom";
          if (special === "name") { parts.push({ i: k.i, role: "O", t: (await nameInfo(env, C, k)).form || k.f }); continue }
          if (neg && !special && VL && VL.l === "иметь") c = "gen";
          if (VL && GOVV[VL.l]) c = GOVV[VL.l];
          if (tl === "de" && c === "acc" && (k.ft.Case === "Dat" || kids(W, k.i).some(x => x.rel === "det" && /^(dem|einem|meinem|deinem|seinem|ihrem|unserem|eurem|diesem|keinem)$/i.test(x.f))) && !special) { parts.push({ i: k.i, role: "I", t: await np(env, C, k, "dat") }); continue }
          if (VL && /^(говорить|разговаривать)$/.test(VL.l) && /^(deutsch|englisch|russisch|ukrainisch|französisch|spanisch|italienisch|polnisch|türkisch|arabisch|chinesisch|japanisch|german|english|russian|ukrainian|french|spanish|italian|polish|turkish|arabic|chinese|japanese)$/i.test(k.f)) { parts.push({ i: k.i, role: "O", t: LANGADV[lo(k.f)] }); continue }
          if (VL && /^(говорить|разговаривать)$/.test(VL.l) && /^(sprache|sprachen|language|languages)$/i.test(k.f)) { parts.push({ i: k.i, role: "O", t: "на " + await np(env, C, k, "loc") }); continue }
          if (VL && /^(играть|сыграть)$/.test(VL.l)) { const I = await ruWord(env, C, k, "N"); const rl = I ? N(I.l) : ""; if (SPORT.has(rl)) { parts.push({ i: k.i, role: "O", t: "в " + await np(env, C, k, "acc") }); continue } if (INSTR.has(rl)) { parts.push({ i: k.i, role: "O", t: "на " + await np(env, C, k, "loc") }); continue } }
          if (TIMEN.test(k.f) && kids(W, k.i).some(x => /^(jed|letzt|nächst|dies|ganz|every|last|next|this|all)/i.test(x.f))) { parts.push({ i: k.i, role: "D", t: await timeNP(env, C, k) }); continue }
          parts.push({ i: k.i, role: "O", t: await np(env, C, k, c, { negGen: special === "have" || special === "exist" || special === "need" }) }); continue }
        if (r === "iobj" || (r0 === "obj" && k.ft.Case === "Dat")) { parts.push({ i: k.i, role: "I", t: await np(env, C, k, "dat") }); continue }
        if (r0 === "obl" || r0 === "nmod") {
          if (tl === "de" && /^(PROAV|PAV)$/.test(k.xp)) { const A = await ruWord(env, C, k, "D"); parts.push({ i: k.i, role: "A", t: A && A.l || "" }); continue }
          const hasCase = kids(W, k.i).some(x => x.rel === "case");
          if (!hasCase && (k.ft.Case === "Acc" || tl === "en" && /^NN/.test(k.xp) || TIMEN.test(k.f) || DAYRE.test(k.f))) { parts.push({ i: k.i, role: TIMEN.test(k.f) ? "D" : "T", t: await timeNP(env, C, k) }); continue }
          if (!hasCase && k.ft.Case === "Dat") { parts.push({ i: k.i, role: "I", t: await np(env, C, k, "dat") }); continue }
          parts.push({ i: k.i, role: "A", t: await pp(env, C, k) }); continue }
        if (C.late === h && (/^(spät|zu)$/i.test(k.f))) continue;
        if (C.lieber === h && /^lieber$/i.test(k.f)) continue;
        if (isPred && (h.up === "ADJ") && r0 === "advmod" && k.i === h.i - 1 && /^(sehr|so|zu|ganz|ziemlich|etwas|total|echt|richtig|wirklich|besonders|extrem|very|so|too|quite|rather|really|pretty|extremely)$/i.test(k.f)) continue;
        if (k.i === C.first && INTJ.test(k.f) && r0 !== "nsubj" && r0 !== "obj" && ks.length > 1) { const t = await adverb(env, C, Object.assign({}, k, { rel: "discourse" })); if (t) { parts.push({ i: k.i, role: "M", t }); continue } }
        if (r0 === "advmod" && /^(aber|jedoch|but|however)$/i.test(k.f) && k.i !== C.first) { parts.push({ i: k.i, role: "C", t: "но" }); continue }
        if (r0 === "advmod" || r0 === "discourse") { const t = await adverb(env, C, k); if (t !== null) parts.push({ i: k.i, role: k.up === "ADV" || k.up === "PART" || k.up === "ADJ" ? "D" : "A", t }); continue }
        if (r0 === "mark") { parts.push({ i: k.i, role: "M", t: await markWord(env, C, k, h) }); continue }
        if (r0 === "cc") { parts.push({ i: k.i, role: "C", t: ccWord(k, tl) }); continue }
        if (r0 === "xcomp" || r0 === "ccomp" || r0 === "csubj") {
          if (r0 === "xcomp" && (k.up === "ADJ" || k.up === "NOUN") && !kids(W, k.i).some(x => x.rel === "cop" || x.rel === "mark")) { const A = await ruWord(env, C, k, k.up === "ADJ" ? "D" : "N"); parts.push({ i: k.i, role: "A", t: A ? (A.pos === "N" ? await nounForm(env, A, "ins", "sing") : A.l) : k.f }); continue }
          const sub = await clause(env, C, k, { inf: r0 === "xcomp" }); if (sub) parts.push({ i: k.i, role: r0 === "xcomp" ? "X" : "Z", t: sub.text, comma: sub.comma }); continue }
        if (r0 === "advcl" || r0 === "acl" || r0 === "parataxis") { const sub = await clause(env, C, k, {}); if (sub) parts.push({ i: k.i, role: "Z", t: sub.text, comma: 1 }); continue }
        if (r0 === "conj") { const sub = k.up === "VERB" || k.up === "AUX" || kids(W, k.i).some(x => x.rel === "cop" || x.rel === "nsubj") ? await clause(env, C, k, { conj: 1, inh: { sPer, sNum, sG, sP, tense, imp } }) : null;
          if (sub) parts.push({ i: k.i, role: "J", t: sub.text, comma: sub.comma }); else parts.push({ i: k.i, role: "A", t: await np(env, C, k, "nom") }); continue }
        if (r0 === "vocative") { parts.push({ i: k.i, role: "V0", t: (await np(env, C, k, "nom")) }); continue }
        if (r0 === "obl" || r0 === "dep" || r0 === "appos") continue;
        if (r0 === "det" || r0 === "amod" || r0 === "nmod" || r0 === "case" || r0 === "nummod" || r0 === "flat" || r0 === "compound" || r0 === "acl") continue;
      }
      // отрицание без nicht: kein, nichts, niemand, nie
      const habit = ks.some(k => HABIT.test(k.f) || kids(W, k.i).some(x => HABIT.test(x.f)));
      if (!neg && special !== "have" && special !== "exist" && (objs.some(o => hasKein(W, o, tl)) || ks.some(k => /^(nichts|niemand|niemanden|niemandem|nie|niemals|nirgends|nirgendwo|nothing|nobody|never|nowhere)$/i.test(k.f)) || (subj && hasKein(W, subj, tl)) || (isPred && hasKein(W, h, tl)))) neg = true;
      const request = C.q && !ks.some(k => /^(PWAV|PWS|WRB|WP)$/.test(k.xp)) && sPer === 2 && tense === "pres" && !modal && ks.some(k => /^(bitte|please)$/i.test(k.f));
      if (request) tense = "fut";
      // вид: совершенный — прошедшее / будущее / после модального / просьба, если не «обычно, часто»
      if (VL && VL.pos === "V" && !habit && (PERF[VL.l] || VL.perf) && !gern && !/^(sprechen|reden|speak|talk)$/.test(vlem)) { const want = !neg && ((tense === "past" && !cond) || tense === "fut" || modal || imp && !/^(приходить|приезжать|заходить|садиться|идти|ехать)$/.test(VL.l)); if (want && !(tense === "pres" && !modal && !imp)) { const P2 = await ruInfo(env, PERF[VL.l] || VL.perf, "V"); if (P2 && P2.pos === "V") VL = Object.assign({}, P2, { tail: VL.tail }) } }
      // сказуемое
      let V = "";
      const mf = { per: sPer, num: sNum, g: sG, tense, cond, imp };
      if (sP === "Вы") mf.num = "plur";
      if (man) { mf.per = 3; mf.num = "plur" }
      const WQ = /^(wo|wer|was|wie|wann|woher|wohin|welche[rsmn]?|where|what|who|how|when|which|whose)$/i;
      let age = null;
      if (isPred) { const nm = h.up === "NUM" || numWord(h, tl) != null ? h : /^(alt|old)$/i.test(h.f) ? kids(W, h.i).map(k => k.up === "NUM" ? k : kids(W, k.i).find(x => x.up === "NUM")).find(Boolean) : /^(jahre|years)$/i.test(h.f) ? kids(W, h.i).find(x => x.up === "NUM") : null;
        if (nm && subj && !/^(it|es|das|this|that|dies)$/i.test(subj.f) && (subj.up === "PRON" || subj.up === "PROPN" || (await objGender(env, C, subj)) && (await ruWord(env, C, subj, "N") || {}).anim)) { const v = numWord(nm, tl); if (v != null) age = { v, w: /^\d/.test(nm.f) ? nm.f : RUNUM[v] || nm.f } } }
      if (age) { const k = numClass(age.v); const S0 = parts.find(p => p.role === "S"); if (S0) S0.t = subj.up === "PRON" ? pronForm(sP || "он", "dat") : await np(env, C, subj, "dat");
        parts.forEach(p => { if (p.role !== "S" && p.role !== "M" && p.role !== "C" && p.role !== "D" && p.role !== "A" || /\d|лет|год|старый|один|два|три|пять|десят|дцать|сорок|сто/.test(p.t) && p.role !== "S") p.role = "skip" });
        parts.push({ i: h.i, role: "V", t: (tense === "past" ? (k === 1 ? "был " : "было ") : "") + age.w + " " + (k === 1 ? "год" : k === 2 ? "года" : "лет") }); neg = false; isPred = "age" }
      if (isPred === true) {
        // именное сказуемое: sein + сущ. / прил. / предлог
        const pr = await predicate(env, C, h, { sG, sNum: sP === "Вы" ? "plur" : sNum, sP, tense, past: tense === "past" });
        if (/^(hier|da|here)$/i.test(h.f) && subj && subj.i > h.i && tense === "pres" && !C.q && !neg) { pr.nom = "вот"; cl.vot = 1 }
        const be = tense === "past" ? await infl(env, "быть", sNum === "plur" || sP === "Вы" ? "past plur" : `past ${pr.g || sG} sing`) : tense === "fut" ? await infl(env, "быть", `${sPer}per ${sP === "Вы" ? "plur" : sNum} futr`) : "";
        let mod = "";
        if (modal) { const mo = await modalWord(env, C, modal, mf, neg); mod = mo; neg = false }
        if (special === "become" || (tl === "de" && auxL.some(a => a.l === "werden") && !fut)) { const st = await verbForm(env, await ruInfo(env, "становиться", "V"), mf); V = (neg ? "не " : "") + st.v + " " + pr.ins; neg = false }
        else if (modal) V = mod + " быть " + pr.ins;
        else if (tense === "pres" && !cond) V = (neg ? "не " : "") + pr.nom;
        else V = (neg ? "не " : "") + (be || "") + (cond ? " бы" : "") + " " + (tense === "pres" && !cond ? pr.nom : tense === "fut" ? pr.ins : pr.past);
        neg = false;
        parts.push({ i: h.i, role: "V", t: V.trim(), pred: 1, wq: WQ.test(h.f) || cl.vot || h.up === "PRON" && /^(PWS|WP)$/.test(h.xp) });
      } else if (!isPred) {
        let vf;
        if (special === "have") { const o = objs[0];
          if (neg || hasKein(W, o, tl)) vf = tense === "past" ? "не было" : tense === "fut" ? "не будет" : "нет";
          else { const og = o ? await objGender(env, C, o) : { g: "masc", num: "sing" }; vf = tense === "past" ? await infl(env, "быть", og.num === "plur" ? "past plur" : `past ${og.g} sing`) : tense === "fut" ? await infl(env, "быть", `3per ${og.num} futr`) : (o && !kids(W, o.i).some(x => x.rel === "amod" || x.rel === "nummod") ? "есть" : "") }
          if (modal) vf = "";
          neg = false; C.negNP = false }
        else if (special === "exist") { const o = objs[0] || thereSubj(W, ks);
          if (neg || (o && hasKein(W, o, tl))) vf = tense === "past" ? "не было" : "нет";
          else { const og = o ? await objGender(env, C, o) : { g: "masc", num: "sing" }; vf = tense === "past" ? await infl(env, "быть", og.num === "plur" ? "past plur" : `past ${og.g} sing`) : "есть" }
          if (tl === "en" && o && !objs.length) { parts.push({ i: o.i, role: "O", t: await np(env, C, o, neg || hasKein(W, o, tl) ? "gen" : "nom") }); parts.forEach(p => { if (p.role === "S" && p.i === o.i) p.role = "skip" }) }
          neg = false }
        else if (special === "name") { vf = tense === "past" ? "звали" : "зовут" }
        else if (special === "geht") { const d = ks.find(k => /^(mir|dir|ihm|ihr|uns|euch|ihnen)$/.test(lo(k.f)) && k.rel !== "nsubj"), wie = ks.find(k => /^wie$/i.test(k.f));
          const adv = ks.filter(k => k.rel === "advmod" && !/^(wie|nicht|es)$/i.test(k.f));
          const who = d ? "у " + pronForm((d.f === "Ihnen" ? "Вы" : DE.pron[lo(d.f)] === "она" && lo(d.f) === "ihr" ? "она" : DE.pron[lo(d.f)] || "он"), "gen", true) : "";
          parts.length = 0; let a = []; for (const k of adv) { const t = await adverb(env, C, k); if (t) a.push(t) }
          if (wie) parts.push({ i: 0, role: "M", t: "как" + (who ? " " + who : "") + " дела" }); else if (neg) parts.push({ i: 0, role: "M", t: (who ? who + " " : "") + "не получается" });
          else parts.push({ i: 0, role: "M", t: (who ? who + " всё " : "") + (a.length ? a.join(" ") : "нормально") }); vf = ""; neg = false }
        else if (special === "weather") { const sn = /^(schneien|snow)$/.test(vlem); vf = (tense === "past" ? "шёл " : tense === "fut" ? "будет идти " : "идёт ") + (sn ? "снег" : "дождь"); parts.forEach(p => { if (p.role === "S") p.role = "skip" }) }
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
          else if (opt.inf || (tl === "de" && (h.xp === "VVINF" || h.xp === "VVIZU" || h.xp === "VAINF") && !fin) || (tl === "en" && (h.xp === "VB" || h.xp === "VBG") && !fin && !imp && !aux.length)) vf = (L.l || L.form) + (L.tail ? " " + L.tail : "");
          else vf = (await verbForm(env, L, mf)).v;
        }
        if (C.here === h) vf += " сюда";
        if (vf) parts.push({ i: h.i, role: "V", t: (neg ? (never ? "никогда не " : "не ") : "") + vf });
      }
      // порядок: союз / W-слово / обстоятельство в начале → подлежащее → глагол → остальное (как в исходном)
      parts.sort((a, b) => a.i - b.i);
      for (const p of parts) if (!p.rel && p.i && W.some(w => span(W, p.i).includes(w.i) && isRelW(w, tl))) p.rel = true;
      const out = [], pi = x => parts.indexOf(x);
      const M = parts.filter(p => p.role === "M" || p.role === "C");
      const S = parts.find(p => p.role === "S"), Vp = parts.find(p => p.role === "V");
      // короткие наречия после глагола — перед глаголом (я вчера не пил; я часто играю)
      const vi0 = fin ? fin.i : h.i;
      const preV = parts.filter(p => p.role === "D" && p.i > vi0 && /^(тоже|также|уже|ещё|всегда|часто|никогда|иногда|только|обычно|сегодня|завтра|вчера|скоро|сейчас|теперь|наконец|опять|снова|редко|давно|уже не|ещё не|почти|сразу|вообще|действительно|правда|очень)$/.test(p.t));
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
      P.push(...M.map(p => p.t));
      if (special === "like0" || special === "need" || special === "like" || cl.dat) { const I = parts.filter(p => p.role === "I"); front = front.filter(p => !I.includes(p)); P.push(...I.map(p => p.t)); for (const p of I) { const j = tail.indexOf(p); if (j >= 0) tail.splice(j, 1) } }
      P.push(...front.filter(p => p.role !== "Z").map(p => p.t));
      if (special === "exist" && tl === "de") { /* es gibt: обстоятельство, есть, что */ }
      if (Vp && (Vp.wq || cl.vot)) { P.push(...preV.map(p => p.t)); P.push(Vp.t); if (S && !(pass && S.role === "O")) P.push(S.t) }
      else {
      if (S && !(pass && S.role === "O")) P.push(S.t);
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
  const MEAS = /^(scheibe|scheiben|tasse|tassen|glas|gläser|flasche|flaschen|stück|kilo|liter|packung|dose|becher|teller|portion|kiste|tüte|cup|glass|bottle|piece|slice|kilo|litre|liter|box|bag|plate|can|packet)$/i;
  const LANGADV = { deutsch: "по-немецки", german: "по-немецки", englisch: "по-английски", english: "по-английски", russisch: "по-русски", russian: "по-русски", ukrainisch: "по-украински", ukrainian: "по-украински",
    französisch: "по-французски", french: "по-французски", spanisch: "по-испански", spanish: "по-испански", italienisch: "по-итальянски", italian: "по-итальянски", polnisch: "по-польски", polish: "по-польски",
    türkisch: "по-турецки", turkish: "по-турецки", arabisch: "по-арабски", arabic: "по-арабски", chinesisch: "по-китайски", chinese: "по-китайски", japanisch: "по-японски", japanese: "по-японски" };
  const SPORT = new Set("футбол теннис баскетбол волейбол хоккей гандбол гольф шахматы карты бадминтон игра лото домино бильярд боулинг регби".split(" "));
  const INSTR = new Set("гитара пианино фортепиано скрипка флейта барабан саксофон труба виолончель аккордеон орган синтезатор".split(" "));
  const DAYRE = /^(montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag|monday|tuesday|wednesday|thursday|friday|saturday|sunday)s?$/i;
  const TIMEN = /^(tag|tage|woche|monat|jahr|abend|morgen|wochenende|mal|stunde|minute|nacht|day|week|month|year|evening|morning|weekend|time|night|hour)$/i;
  const SHORTP = new Set("больной рад готовый должный занятый свободный уверенный согласный правый счастливый довольный нужный похожий женатый замужний голодный сытый способный известный открытый закрытый виноватый".split(" "));
  /* вид: несовершенный → совершенный (для прошедшего, будущего и после модальных) */
  const PERF = { "делать": "сделать", "покупать": "купить", "давать": "дать", "брать": "взять", "говорить": "сказать", "звонить": "позвонить", "писать": "написать", "читать": "прочитать",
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
    "звать": "позвать", "ждать": "подождать", "смотреть": "посмотреть", "слушать": "послушать", "думать": "подумать", "искать": "найти", "кончаться": "кончиться", "начинаться": "начаться" };
  const HABIT = /^(immer|oft|manchmal|jeden|jede|jedes|meistens|normalerweise|täglich|selten|nie|always|often|sometimes|usually|every|never|rarely|regularly)$/i;
  const GOVV = { "принадлежать": "dat", "нравиться": "nom", "помогать": "dat", "помочь": "dat", "звонить": "dat", "позвонить": "dat", "отвечать": "dat", "ответить": "dat", "советовать": "dat", "благодарить": "acc", "верить": "dat",
    "мешать": "dat", "доверять": "dat", "учиться": "dat", "радоваться": "dat", "пользоваться": "ins", "заниматься": "ins", "интересоваться": "ins", "бояться": "gen", "ждать": "acc", "хотеть": "acc", "играть": "acc" };
  const isRelW = (k, tl) => tl === "de" ? /^PREL/.test(k.xp) || /^(PWAV|PWS)$/.test(k.xp) : /^(WDT|WP|WRB)$/.test(k.xp);
  const reflOf = (sP, f) => ({ я: /^(mich|mir)$/, ты: /^(dich|dir)$/, мы: /^uns$/, вы: /^euch$/ })[sP] ? ({ я: /^(mich|mir)$/, ты: /^(dich|dir)$/, мы: /^uns$/, вы: /^euch$/ })[sP].test(f) : false;
  const hasKein = (W, o, tl) => !!o && kids(W, o.i).some(k => (k.rel === "det" || k.rel === "advmod") && (tl === "de" ? /^kein/.test(lo(k.f)) : /^(no)$/.test(lo(k.f))));
  const thereSubj = (W, ks) => ks.find(k => /^nsubj/.test(k.rel)) || null;
  async function objGender(env, C, o) { if (o.up === "PRON") { const p = (C.tl === "de" ? DE.pron : EN.pron)[lo(o.f)]; const P = PERS[p] || [3, "sing", "masc"]; return { g: P[2] || "masc", num: P[1] } }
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
    if (h.up === "ADJ" || h.up === "VERB" && (/PP$/.test(h.xp) || h._adjP) || h.up === "ADV" && /^ADJD$/.test(h.xp)) {
      let A = await ruWord(env, C, h, "A");
      if (h._adjP && (!A || A.pos !== "A")) { const e = await trForm(env, C.tl, h.f, "ADJ"); if (e) { const g = gloss(e[1]); for (const x of g) { const I = await ruInfo(env, x, "A"); if (I.pos === "A") { A = I; break } } } }
      if (h._adjP && A && A.pos === "A" && /(ный|тый)$/.test(A.l)) { const sh = await shortAdj(env, A.l, s.sP === "Вы" ? "masc" : s.sG, s.sP === "Вы" ? "plur" : s.sNum); return { nom: sh, ins: sh, past: sh } } const ad = "";
      if (!A) { C.unk.push(h.f); return { nom: h.f, ins: h.f, past: h.f } }
      { const cf = await cmpForm(env, C, h); if (cf) { C.cmp = 1; return { nom: cf, ins: cf, past: cf, g: "neut" } } }
      if (C.cl && C.cl.dat) { const D = await ruWord(env, C, h, "D"); const d = D && (D.pos === "D" || D.pos === "S") ? D.l : (await shortAdj(env, A.l, "neut", "sing")); return { nom: (ad ? ad + " " : "") + d, ins: d, past: d, g: "neut" } }
      if (s.sP === "это" || C.cl && C.cl.impers) { const D = await ruWord(env, C, h, "D"); const d = D && (D.pos === "D" || D.pos === "S") ? D.l : (await shortAdj(env, A.l, "neut", "sing")); return { nom: (ad ? ad + " " : "") + d, ins: d, past: d, g: "neut" } }
      if (A.pos !== "A") return { nom: A.l, ins: A.l, past: A.l };
      const g = s.sP === "Вы" ? "plur" : s.sG, num = s.sNum;
      const deg = []; for (const k of kids(W, h.i).filter(k => k.rel === "advmod" && /^(sehr|so|zu|ganz|ziemlich|etwas|total|echt|richtig|wirklich|besonders|extrem|very|so|too|quite|rather|really|pretty|extremely)$/i.test(k.f) && k.i === h.i - 1)) { C.done.add(k.i); const t = await adverb(env, C, k); if (t) deg.push(t) }
      const dg = deg.length ? deg.join(" ") + " " : "";
      if (SHORTP.has(A.l)) { const sh = dg + await shortAdj(env, A.l, g === "plur" ? "masc" : g, num); return { nom: sh, ins: sh, past: sh } }
      const nom = await adjForm(env, A.l, { cas: "nom", g, num }), ins = await adjForm(env, A.l, { cas: "ins", g, num });
      const add = "";
      return { nom: dg + nom + add, ins: dg + ins + add, past: dg + nom + add };
    }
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
    { const cf = await cmpForm(env, C, k); if (cf) { C.cmp = 1; return cf } }
    const f = lo(k.f), tl = C.tl;
    if (tl === "de" && f === "nicht") return null;
    if (tl === "de" && /^(gern|gerne)$/.test(f)) return null;
    if (tl === "en" && /^(not|n't)$/.test(f)) return null;
    if (tl === "en" && f === "where" && C.W.some(x => lo(x.f) === "from" && !kids(C.W, x.i).length && x.i > k.i)) { C.fromW = 1; return "откуда" }
    if (tl === "en" && /^(little|lot|bit)$/.test(f) && kids(C.W, k.i).some(x => /^a$/i.test(x.f))) return f === "lot" ? "много" : "немного";
    if (tl === "en" && f === "where" && C.W.some(x => lo(x.f) === "to" && !kids(C.W, x.i).length && x.i > k.i)) return "куда";
    if (k.rel === "discourse" || INTJ.test(k.f) && k.i === C.first) { const D = { ja: "да", nein: "нет", oh: "о", ach: "ах", hallo: "привет", hey: "эй", tja: "ну", na: "ну", okay: "хорошо", ok: "хорошо", danke: "спасибо", yes: "да", no: "нет", hello: "привет", hi: "привет", well: "ну", wow: "ого", thanks: "спасибо" }[f]; if (D) { C.intj = 1; return D + "," } }
    if (tl === "de" && /^(ja|doch|mal|denn|halt|eben|wohl)$/.test(f) && k.up !== "INTJ") return f === "doch" ? "" : "";
    if (tl === "de" && f === "ja" && k.i !== C.first) return "";
    const hd = C.W.find(x => x.i === k.h);
    const nx = C.W.find(x => x.i === k.i + 1);
    if (/^(richtig|echt|total|voll|wirklich|really|so)$/.test(f) && (hd && /^(ADJ|ADV)$/.test(hd.up) && hd.i > k.i || nx && /^(ADJ|ADV)$/.test(nx.up) && /^(ADJD|ADV|JJ|RB)$/.test(nx.xp))) return f === "so" ? "так" : "очень";
    if (/^(ziemlich|pretty|quite|rather)$/.test(f)) return "довольно";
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
    if (dets.some(d => /^(nächst|next)/.test(d))) { const I = await ruWord(env, C, k, "N"); if (I && I.pos === "N") { const g = I.g; return (g === "femn" ? "на следующей " : "в следующем ") + await nounForm(env, I, "loc", "sing") } }
    if (dets.some(d => /^(letzt|last)/.test(d))) { const I = await ruWord(env, C, k, "N"); if (I && I.pos === "N") { const g = I.g; return (g === "femn" ? "на прошлой " : "в прошлом ") + await nounForm(env, I, "loc", "sing") } }
    if (dets.some(d => /^(dies|this)/.test(d))) { const I = await ruWord(env, C, k, "N"); if (I && I.pos === "N") { const g = I.g; if (own(PARTDAY, N(I.l))) return (g === "femn" ? "этой " : "этим ") + await nounForm(env, I, "ins", "sing"); return (g === "femn" ? "на этой " : "в этом ") + await nounForm(env, I, "loc", "sing") } }
    const I = await ruWord(env, C, k, "N"); if (I && own(PARTDAY, N(I.l)) && !dets.length) return PARTDAY[N(I.l)];
    if (I && DAYS.has(N(I.l))) return "в " + await np(env, C, k, "acc");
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

  const INTJ = /^(ja|nein|oh|ach|hallo|hey|tja|na|okay|ok|danke|yes|no|oh|hello|hi|well|wow|thanks)$/i;
  /* поправки разбора: артикль / притяжательное / прилагательное, приклеенное к глаголу, — к следующему существительному */
  function fixTree(W, tl) {
    const byI = i => W.find(x => x.i === i);
    for (const w of W) { if (tl === "de" && /^VV(FIN|IMP|INF|PP|IZU)$/.test(w.xp) && !/^(VERB|AUX)$/.test(w.up)) w.up = "VERB"; if (w.up === "VERB" && /^(ADJD|ADJA)$/.test(w.xp)) w.up = "ADJ"; if (tl === "de" && w.up === "VERB" && /^(VV|VA)/.test(w.xp) === false && /^ADV$/.test(w.xp)) w.up = "ADV" }
    // зависимые служебных слов (cop, aux, case, det, mark) — к их главному слову
    for (let n = 0; n < 3; n++) for (const w of W) { const hd = byI(w.h); if (hd && /^(cop|aux|aux:pass|case|det|mark|cc)$/.test(hd.rel) && w.rel !== "punct" || hd && /^(cop|aux)/.test(hd.rel) && w.rel === "punct") w.h = hd.h }
    if (tl === "de") for (let j = 0; j < W.length - 1; j++) { const w = W[j]; if (/^(mein|dein|sein|ihr|unser|euer|eure|der|die|das|den|dem|des|ein|eine|einen|einem|einer|kein|keine|keinen|keinem|keiner|diese|dieser|diesen|diesem|dieses)(e|en|em|er|es)?$/i.test(w.f) && w.xp === "NE" && W[j + 1].up === "NOUN") { w.xp = /^(der|die|das|den|dem|des|ein)/i.test(w.f) ? "ART" : "PPOSAT"; w.up = "DET"; w.h = W[j + 1].i; w.rel = "det" } }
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
    // «Wie oft …?», «Wie viel …?», «Wie lange …?»: wie — при наречии / прилагательном
    for (let j = 0; j < W.length - 1; j++) { const w = W[j], nx = W[j + 1]; if (/^(wie|how)$/i.test(w.f) && /^(ADV|ADJ)$/.test(nx.up) && /^(oft|lange|viel|viele|weit|spät|alt|groß|teuer|schnell|often|long|much|many|far|old|big|fast|late)$/i.test(nx.f)) { w.h = nx.i; w.rel = "advmod"; w.up = "ADV"; w.xp = tl === "de" ? "PWAV" : "WRB" } }
    // «Clara, dir ist kalt»: имя + запятая в начале — обращение
    { const f0 = W[0], f1 = W[1]; if (f0 && f1 && f0.up === "PROPN" && f1.f === "," && W.some(x => x !== f0 && /^nsubj/.test(x.rel) && x.h === f0.h)) f0.rel = "vocative" }
    // «Nein, der ist …»: междометие — не главное слово
    for (const R of W.filter(x => x.h === 0 && INTJ.test(x.f))) { const c = W.find(x => x.h === R.i && x.i > R.i && (W.some(y => y.h === x.i && /^(cop|aux|nsubj)/.test(y.rel)) || /^(VERB|AUX)$/.test(x.up)));
      if (!c) continue; c.h = 0; c.rel = "root"; for (const y of W) if (y.h === R.i && y !== c && y.i > R.i) y.h = c.i; R.h = c.i; R.rel = "discourse" }
    // «Dein Mitbewohner ist allein»: имя — сказуемое без подлежащего, после связки — наречие / прилагательное
    for (const R of W.filter(x => x.h === 0 && /^(NOUN|PROPN|PRON)$/.test(x.up))) { const c = W.find(x => x.h === R.i && x.rel === "cop"); if (!c || c.i < R.i === false) continue;
      if (W.some(x => x.h === R.i && /^nsubj/.test(x.rel))) continue; const x = W.find(y => y.h === R.i && y.i > c.i && /^(ADJ|ADV)$/.test(y.up) && /^(advmod|amod|xcomp|obl)$/.test(y.rel)); if (!x) continue;
      x.h = 0; x.rel = "root"; R.h = x.i; R.rel = "nsubj"; for (const y of W) if (y.h === R.i && (y.i > c.i || y === c || y.rel === "punct")) y.h = x.i }
    const DET = tl === "de" ? /^(ART|PPOSAT|PIAT|PDAT|PIDAT|PWAT|ADJA)$/ : /^(DT|PRP\$|JJ|JJR|JJS|CD|WDT|WP\$)$/;
    for (let j = 0; j < W.length; j++) { const w = W[j]; if (!DET.test(w.xp)) continue; const hd = W.find(x => x.i === w.h); if (hd && /^(NOUN|PROPN)$/.test(hd.up)) continue;
      let k = j + 1; while (k < W.length && (DET.test(W[k].xp) || W[k].up === "ADV" && /^(sehr|so|zu|ganz|very|so|too|really)$/i.test(W[k].f))) k++;
      const n = W[k]; if (!n || !/^(NOUN|PROPN)$/.test(n.up) || w.h === n.i) continue;
      if (W.some(x => x.h === w.i)) continue;
      w.h = n.i; w.rel = /^(ADJA|JJ|JJR|JJS)$/.test(w.xp) ? "amod" : /^CD$/.test(w.xp) ? "nummod" : "det" }
  }

  /* устойчивые фразы (целиком, без знаков; нижний регистр) */
  const PHRASE = { de: { "wie spät ist es": "Который час?", "wie viel uhr ist es": "Сколько времени?", "wie geht's": "Как дела?", "wie gehts": "Как дела?", "einen guten rutsch": "С наступающим Новым годом!",
      "guten rutsch": "С наступающим Новым годом!", "guten appetit": "Приятного аппетита!", "alles gute": "Всего хорошего!", "alles gute zum geburtstag": "С днём рождения!", "frohe weihnachten": "Счастливого Рождества!",
      "gute nacht": "Спокойной ночи!", "guten morgen": "Доброе утро!", "guten tag": "Добрый день!", "guten abend": "Добрый вечер!", "auf wiedersehen": "До свидания!", "tschüss": "Пока!", "bis bald": "До скорого!",
      "bis morgen": "До завтра!", "danke schön": "Большое спасибо!", "vielen dank": "Большое спасибо!", "bitte schön": "Пожалуйста!", "kein problem": "Без проблем!", "wie bitte": "Простите?", "entschuldigung": "Извините!",
      "es tut mir leid": "Мне жаль.", "tut mir leid": "Мне жаль.", "macht nichts": "Ничего страшного.", "das macht nichts": "Ничего страшного.", "ist das okay": "Это нормально?", "das ist okay": "Это нормально.",
      "wie heißt du": "Как тебя зовут?", "wie heißen sie": "Как Вас зовут?", "wie alt bist du": "Сколько тебе лет?", "wie alt sind sie": "Сколько Вам лет?", "woher kommst du": "Откуда ты?", "woher kommen sie": "Откуда Вы?",
      "was ist los": "Что случилось?", "was kostet das": "Сколько это стоит?", "wie viel kostet das": "Сколько это стоит?", "viel spaß": "Удачи и хорошо провести время!", "viel glück": "Удачи!", "gute besserung": "Выздоравливай!",
      "herzlichen glückwunsch": "Поздравляю!", "prost": "Будем здоровы!", "keine ahnung": "Понятия не имею.", "na klar": "Конечно!", "klar": "Конечно!", "stimmt": "Верно.", "das stimmt": "Это верно.", "genau": "Точно.",
      "ich weiß nicht": "Я не знаю.", "schönes wochenende": "Хороших выходных!", "gute reise": "Счастливого пути!", "willkommen": "Добро пожаловать!", "herzlich willkommen": "Добро пожаловать!" },
    en: { "what time is it": "Который час?", "how are you": "Как дела?", "how are you doing": "Как дела?", "what's your name": "Как тебя зовут?", "what is your name": "Как тебя зовут?", "how old are you": "Сколько тебе лет?",
      "where are you from": "Откуда ты?", "nice to meet you": "Приятно познакомиться!", "thank you": "Спасибо!", "thanks a lot": "Большое спасибо!", "you're welcome": "Пожалуйста!", "excuse me": "Извините!",
      "i'm sorry": "Мне жаль.", "sorry": "Извините!", "good morning": "Доброе утро!", "good night": "Спокойной ночи!", "good evening": "Добрый вечер!", "goodbye": "До свидания!", "see you": "Увидимся!",
      "see you later": "Увидимся позже!", "see you tomorrow": "До завтра!", "happy birthday": "С днём рождения!", "merry christmas": "Счастливого Рождества!", "happy new year": "С Новым годом!", "good luck": "Удачи!",
      "never mind": "Ничего страшного.", "no problem": "Без проблем!", "how much is it": "Сколько это стоит?", "how much does it cost": "Сколько это стоит?", "i don't know": "Я не знаю.", "of course": "Конечно!",
      "what's up": "Как дела?", "what's wrong": "Что случилось?", "what happened": "Что случилось?", "enjoy your meal": "Приятного аппетита!", "have a nice day": "Хорошего дня!", "get well soon": "Выздоравливай!" } };

  /* ---------- предложение ---------- */
  T.translate = async function (s, tl, env) {
    env = Object.assign({ M: root.sdMorph, P: root.sdParse }, env || {});
    const all = String(s || "").trim(); if (!all) return { ru: "", unk: [] };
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
    const a = await env.P.analyze(src, tl, env.pload);
    const W = a.p.w; fixTree(W, tl);
    const C = { tl, W, unk: [], first: (W.find(w => w.up !== "PUNCT") || {}).i, excl: /!\s*$/.test(src), q: /\?\s*$/.test(src) };
    C.done = new Set();
    if (W.some(w => w.ft.Degree === "Cmp" || /^(JJR|RBR)$/.test(w.xp) || /^(more|less|mehr|weniger)$/i.test(w.f) || /^(als|than)$/i.test(w.f) && W.some(x => /er$/i.test(x.f) && /^(ADJ|ADV)$/.test(x.up)))) C.cmp = 1;
    C.polite = tl === "de" && W.some(w => w.f === "Sie" && w.i !== C.first || /^(Ihr|Ihre|Ihren|Ihnen|Ihrem|Ihrer)$/.test(w.f));
    C.youPl = false;
    C.lastComma = k => false; C.lastCommaI = i => { const sp = span(W, i); const last = sp[sp.length - 1]; const nx = W.find(w => w.i === last + 1); return nx && nx.f === "," && W.some(w => w.i > last + 1 && w.up !== "PUNCT") };
    C.lastComma = k => C.lastCommaI(k.i);
    // говорящий: «Lena: …»
    const roots = W.filter(w => w.h === 0);
    const parts = [];
    for (const r of roots) { const cl = await clause(env, C, r, {}); if (cl && cl.text) parts.push(cl.text) }
    let ru = parts.join(" ").replace(/\s+([,.!?])/g, "$1").replace(/,+/g, ",").replace(/\s+/g, " ").trim();
    ru = ru.replace(/^,\s*/, "").replace(/,\s*$/, "");
    const end = (src.match(/[.!?…]+$/) || ["."])[0];
    ru = cap1(ru) + end;
    // украинский
    let uk = null; if (env.ruuk) uk = await env.ruuk(ru).catch(() => null);
    const n = W.filter(w => w.up !== "PUNCT").length;
    const conf = Math.max(0, 1 - C.unk.length / Math.max(1, n) * 2);
    return { ru, uk, unk: C.unk, conf, how: "rule" };
  }
  T.clear = () => { AC.clear(); IC.clear(); LC.clear() };
  T._ = { gloss, ruInfo, trForm, translit };
  if (typeof module !== "undefined" && module.exports) module.exports = T; else root.sdKernTr = T;
})(typeof window !== "undefined" ? window : globalThis);
