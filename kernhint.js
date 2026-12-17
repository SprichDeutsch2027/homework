/* Sprich-Kern · подсказки к упражнению и к ошибке (15.12, просьба преподавателя).
   1) Упражнение на экране → какие темы грамматики в нём работают (ключ урока check.json: gram, g пунктов, грани; иначе — название и грани по словам;
      иначе — разбор ответов ключа kerngr.js) → на среднем ободке (tips.js) слегка подсвечиваются таблички этих тем (k1).
   2) Ошибка ученика → сравнение его ответа с ответом ключа по словам: что именно не так (артикль, падеж, окончание глагола, порядок слов, предлог…)
      + тема пункта из ключа + темы разбора Sprich-Kern (kerngr.js), чьи «доказательства» — как раз неверные слова → таблички, которые могут
      подсказать, зажигаются (k2), а в открытой табличке отмечены клетки с этими словами.
   3) Ошибка грамматическая, а таблички под неё нет (тема B1+, тема без таблицы или правило не распознано) — Sprich-Kern сам отправляет
      запрос с примером из упражнения на свой сервер (tools/api/worker.js, POST {type: "flag", part: "tips"}; список — GET ?flags=<FLAG_KEY>,
      удобно — python3 tools/tips_gaps.py): по нему достраиваются таблицы (tools/tips_build.py). Один и тот же пробел — один раз на браузер, не больше 25 в день.
   Вызывает play.js (урок в круге): window.sdKernHint.ex(ctx) и .err(ctx). Без ключа урока работает по тексту упражнения. */
(function () {
  "use strict";
  if (window.sdKernHint) return;
  const me = document.currentScript, BASE = me && me.src ? me.src.replace(/kernhint\.js(\?.*)?$/, "") : "/homework/";
  const lo = s => String(s || "").toLowerCase().normalize("NFC");
  const set = s => new Set(s.split(" "));
  const TOK = /[A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+(?:['’][A-Za-z]+)?|\d+/g;
  const toks = s => (String(s || "").replace(/’/g, "'").match(TOK) || []);
  const uniq = a => [...new Set(a.filter(Boolean))];

  /* ================= немецкий ================= */
  const DE = {
    artD: set("der die das den dem des"), artI: set("ein eine einen einem einer eines"), kein: set("kein keine keinen keinem keiner keines"),
    pron: set("ich mich mir du dich dir er ihn ihm sie ihr es wir uns euch ihnen"), refl: set("sich"),
    pA: set("für durch gegen ohne um entlang"), pD: set("aus bei mit nach seit von zu gegenüber außer ab"), pW: set("in an auf über unter vor hinter neben zwischen"),
    contr: set("im ins am ans zum zur vom beim aufs"), pG: set("wegen trotz während statt innerhalb außerhalb"),
    sein: set("bin bist ist sind seid sein war warst waren wart gewesen wäre wären"), haben: set("habe hast hat haben habt hatte hattest hatten hattet gehabt hätte hätten"),
    werden: set("werde wirst wird werden werdet wurde wurdest wurden wurdet geworden worden würde würden"),
    modal: set("kann kannst können könnt konnte konntest konnten konntet könnte könnten muss musst müssen müsst musste musstest mussten müsste will willst wollen wollt wollte wollten soll sollst sollen sollt sollte sollten darf darfst dürfen dürft durfte durften mag magst mögen mögt mochte mochten möchte möchtest möchten möchtet"),
    time: set("uhr halb viertel morgens abends mittags nachts montag dienstag mittwoch donnerstag freitag samstag sonntag januar februar märz april mai juni juli august september oktober november dezember frühling sommer herbst winter wochenende"),
    tPrep: set("um am im"),
    sub: set("weil dass ob wenn als obwohl damit bevor nachdem während bis seitdem sobald falls"), konn: set("denn deshalb deswegen darum trotzdem sonst außerdem also sondern"),
    sep: set("ab an auf aus bei ein fest fort her hin los mit nach vor weg weiter zu zurück zusammen vorbei heim teil fern"),
    hinher: /^(hin|her)(ein|aus|auf|unter|über|um|ab)?$|^(wo|da)?hin$/,
    num: /^(null|eins|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|\w*zehn|\w*zig|\w*ßig|hundert|tausend|(erst|zweit|dritt|viert|fünft|sechst|siebt|acht|neunt|zehnt|elft|zwölft|\w+zehnt|\w+zigst|\w+ßigst|hundertst)e[nmrs]?|\d+\.?)$/,
    poss: /^(mein|dein|sein|ihr|unser|euer|eur)(e|en|em|er|es)?$/
  };
  const ORD = /^(erst|zweit|dritt|viert|fünft|sechst|sieb(en)?t|acht|neunt|zehnt|elft|zwölft|\w+zehnt|\w+zigst|\w+ßigst|hundertst|tausendst)e[nmrs]?$/;   // 15.12: порядковые (am zehnten Mai)
  const isArt = w => DE.artD.has(w) || DE.artI.has(w) || DE.kein.has(w);
  const isPrep = w => DE.pA.has(w) || DE.pD.has(w) || DE.pW.has(w) || DE.contr.has(w) || DE.pG.has(w);
  const isAux = w => DE.sein.has(w) || DE.haben.has(w) || DE.werden.has(w);
  const stem = (a, b) => { let i = 0; while (i < a.length && i < b.length && a[i] === b[i]) i++; return i };
  const lev = (a, b) => { const d = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { let p = d[0]; d[0] = i;
    for (let j = 1; j <= b.length; j++) { const t = d[j]; d[j] = Math.min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] === b[j - 1] ? 0 : 1)); p = t } } return d[b.length] };
  const deUml = s => s.replace(/ä/g, "a").replace(/ö/g, "o").replace(/ü/g, "u").replace(/äu/g, "au");
  /* одна пара «у ученика — в ключе» (слово может отсутствовать: "") → темы {g, t?: предпочтительные таблички}; prev / next — соседи в ключе */
  function clsDE(A, B, prevK, nextK, keyCase) {
    const a = lo(A), b = lo(B), r = [], add = (g, t) => r.push({ g, t });
    if (ORD.test(b) || (ORD.test(a) && /^\d|^(\w+zehn|\w+zig|\w+ßig)/.test(b))) { add("zahlen", ["g-zahlen"]); if (DE.time.has(nextK)) add("zeit", ["tage"]); return r }
    if (isArt(a) || isArt(b)) {
      if ((DE.kein.has(a) || DE.kein.has(b)) && (a === "nicht" || b === "nicht" || !isArt(a) || !isArt(b))) add("negation");
      if (DE.artD.has(a) || DE.artD.has(b)) add("artikel", ["art"]);
      if (DE.artI.has(a) || DE.artI.has(b) || DE.kein.has(a) || DE.kein.has(b)) add("akkusativ", ["ein"]);
      const dat = /^(dem|einem|keinem|einer|keiner)$/.test(b) || (b === "der" && isPrep(prevK));
      if (dat) add("dativ", ["g-dativ"]); else if (/^(den|einen|keinen)$/.test(b) || /^(den|einen|keinen)$/.test(a)) add("akkusativ", ["g-akkusativ"]);
      if (isPrep(prevK) && DE.pW.has(prevK)) add("wechselpraep", ["g-wechselpraep"]);
      return r;
    }
    if (a === "nicht" || b === "nicht") { add("negation"); return r }
    if (DE.poss.test(a) && DE.poss.test(b) && (a !== "sein" || b !== "sein")) { add("possessiv"); if (/(en|em|er)$/.test(b)) add(/em$|er$/.test(b) && isPrep(prevK) ? "dativ" : "akkusativ"); return r }
    if (a === "sich" || b === "sich") { add("reflexiv", ["g-reflexiv"]); if (DE.pron.has(a) || DE.pron.has(b)) add("pronomen", ["pron"]); return r }
    if (DE.pron.has(a) && DE.pron.has(b)) { add("pronomen", ["pron"]); return r }
    if (isPrep(a) || isPrep(b)) {
      if (DE.tPrep.has(a) || DE.tPrep.has(b) || DE.time.has(nextK) || /^\d+$/.test(nextK)) { add("zeit", DE.time.has(nextK) && /uhr|halb|viertel/.test(nextK) ? ["uhr", "g-zeit"] : ["g-zeit", "tage"]); return r }
      add("wechselpraep", ["prep"]); if (DE.pW.has(a) || DE.pW.has(b) || /^(im|ins|am|ans)$/.test(a + "|" + b)) add("wechselpraep", ["g-wechselpraep"]);
      if (DE.pD.has(b) || DE.pD.has(a)) add("dativ", ["g-dativ"]); return r;
    }
    if (DE.modal.has(a) || DE.modal.has(b)) { add("modal", ["modal"]); return r }
    if (isAux(a) || isAux(b)) {
      add("sein", ["verbs"]);
      if ((DE.sein.has(a) && DE.haben.has(b)) || (DE.haben.has(a) && DE.sein.has(b))) add("perfekt", ["g-perfekt"]);
      if (/^(war|warst|waren|hatte|hattest|hatten)$/.test(b)) add("war_hatte", ["g-war_hatte"]);
      return r;
    }
    if (DE.time.has(a) || DE.time.has(b)) { add("zeit", /uhr|halb|viertel/.test(a + b) ? ["uhr"] : ["tage"]); return r }
    if ((a && DE.num.test(a) && b && DE.num.test(b))) { add("zahlen"); return r }
    if (DE.hinher.test(a) || DE.hinher.test(b)) { add("hin_her"); return r }
    if (DE.sub.has(a) || DE.sub.has(b)) { add("weil"); return r }
    if (DE.konn.has(a) || DE.konn.has(b)) { add("konnektoren"); return r }
    if (!a || !b) { if (DE.sep.has(a) || DE.sep.has(b)) add("trennbar"); return r }
    /* одно слово, разные формы (близкое написание, одна и та же основа) */
    const fold = x => deUml(x).replace(/ie/g, "e").replace(/i/g, "e"), part = w => /^ge\w{2,}(t|en)$/.test(w) || [...DE.sep].some(p => w.startsWith(p + "ge") && /(t|en)$/.test(w));
    if (part(b) && (part(a) || stem(a, b) >= 3)) { add("perfekt", ["g-perfekt"]); return r }
    if (a[0] !== b[0] || lev(fold(a), fold(b)) > Math.max(2, Math.round(Math.max(a.length, b.length) * .4))) return r;      // другое слово — словарная ошибка
    const st = stem(a, b), noun = keyCase && /^[A-ZÄÖÜ]/.test(B);
    if (part(b) || part(a)) { add("perfekt", ["g-perfekt"]); return r }
    if (noun) { add("plural", ["g-plural"]); if (/n$/.test(b) && isPrep(prevK)) add("dativ"); return r }
    if (/(er|ere[nmrs]?|st|ste[nmrs]?|sten)$/.test(b) && deUml(b).startsWith(deUml(a).replace(/e$/, "")) && b.length > a.length) { add("komparativ", ["g-komparativ"]); return r }
    if ((fold(a) !== a || fold(b) !== b) && lev(fold(a), fold(b)) < lev(a, b) && lev(fold(a), fold(b)) <= 2) { add("vokalwechsel", ["g-vokalwechsel"]); return r }      // смена гласной: fahrst → fährst, nehmt → nimmt
    const endA = a.slice(st), endB = b.slice(st), base = w => w.replace(/(em|en|er|es|e)$/, "");
    if (base(a) === base(b) && (isArt(prevK) || DE.poss.test(prevK) || isPrep(prevK) || DE.num.test(prevK) || /^(sehr|so|zu|ganz)$/.test(prevK))) { add(DE.artD.has(prevK) ? "adj_der" : "adj_ein", ["g-adj_ein"]); return r }
    if (/^(e|st|t|en|et|est|n|)$/.test(endA) && /^(e|st|t|en|et|est|n|)$/.test(endB) && (/^(ich|du|er|sie|es|wir|ihr|man)$/.test(prevK) || /^(ich|du|er|sie|es|wir|ihr|man)$/.test(nextK) || /^(st|t|et)$/.test(endB))) { add("praesens", ["g-praesens"]); return r }
    r.gramLike = true; return r;
  }
  /* ================= английский ================= */
  const EN = {
    art: set("a an the"), pron: set("i me you he him she her it we us they them"), poss: set("my your his her its our their mine yours hers ours theirs"),
    be: set("am is are was were be been being 'm 's 're"), do: set("do does did don't doesn't didn't"), have: set("have has had haven't hasn't"),
    fut: set("will won't going 'll shall"), can: set("can can't cannot could couldn't"), perm: set("may might allowed"),
    prepT: set("at on in"), pPlace: set("under next behind between near above below opposite into onto through"), time: set("monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december morning evening afternoon night weekend o'clock christmas summer winter spring autumn"),
    quant: set("some any much many few little lot lots"), freq: set("always usually often sometimes never rarely seldom normally"), too: set("too enough"),
    make: set("make makes made making do does did doing done"),
    irr: set("went gone saw seen came took taken got made had did done gave given found knew known thought told became left felt brought began begun kept held wrote written stood heard meant met ran paid sat spoke spoken read grew grown lost fell fallen sent built understood drew broke broken spent cut bought wore worn chose chosen ate eaten drank drunk slept woke swam sang flew flown forgot forgotten caught taught sold won threw put shut hurt rode hung fed fought")
  };
  function clsEN(A, B, prevK, nextK) {
    const a = lo(A), b = lo(B), r = [], add = (g, t) => r.push({ g, t });
    if (EN.art.has(a) || EN.art.has(b)) { add("articles", ["g-articles"]); return r }
    if (EN.poss.has(a) || EN.poss.has(b) || /'s$/.test(a + "|" + b)) { add("possess", ["g-possess"]); if (EN.pron.has(a) || EN.pron.has(b)) add("pronouns", ["pron"]); return r }
    if (EN.pron.has(a) && EN.pron.has(b)) { add("pronouns", ["pron"]); return r }
    if (EN.be.has(a) || EN.be.has(b)) { add("tobe", ["verbs"]); if (/^(was|were)$/.test(a) || /^(was|were)$/.test(b)) add("past", ["g-past"]); if (/ing$/.test(nextK)) add("continuous", ["g-continuous"]); return r }
    if (EN.do.has(a) || EN.do.has(b)) { add("do", ["g-do"]); return r }
    if (EN.have.has(a) || EN.have.has(b)) { add("presperf", ["g-presperf"]); return r }
    if (EN.fut.has(a) || EN.fut.has(b)) { add("future", ["g-future"]); return r }
    if (EN.can.has(a) || EN.can.has(b)) { add("can", ["g-can"]); return r }
    if (EN.perm.has(a) || EN.perm.has(b)) { add("permission", ["g-permission"]); return r }
    if (a === "there" || b === "there") { add("thereis", ["g-thereis"]); return r }
    if (EN.prepT.has(a) || EN.prepT.has(b) || EN.pPlace.has(a) || EN.pPlace.has(b)) { const tm = EN.time.has(nextK) || /^\d/.test(nextK); add(tm ? "time" : "place", [tm ? "g-time" : "g-place"]); return r }
    if (EN.quant.has(a) || EN.quant.has(b)) { add("quant", ["g-quant"]); return r }
    if (EN.freq.has(a) || EN.freq.has(b)) { add("freq", ["g-freq"]); return r }
    if (EN.too.has(a) || EN.too.has(b)) { add("too_enough", ["g-too_enough"]); return r }
    if (a === "more" || b === "more" || a === "most" || b === "most" || a === "than" || b === "than") { add("compare", ["g-compare"]); return r }
    if (a && b && EN.make.has(a) && EN.make.has(b) && a[0] !== b[0]) { add("make_do", ["g-make_do"]); return r }
    if (!a || !b) return r;
    if (EN.irr.has(b) || EN.irr.has(a)) { add("pastirr", ["irr", "g-past"]); return r }
    if ((stem(a, b) < 3 && !b.startsWith(a) && !a.startsWith(b)) || lev(a, b) > Math.max(2, Math.round(Math.max(a.length, b.length) * .4))) return r;
    if (/ing$/.test(b) !== /ing$/.test(a)) { add("continuous", ["g-continuous"]); return r }
    if (/ed$/.test(b) !== /ed$/.test(a)) { add("past", ["g-past"]); return r }
    if (/ly$/.test(b) !== /ly$/.test(a)) { add("adverbs", ["g-adverbs"]); return r }
    if (/(er|est)$/.test(b) && b.length > a.length) { add("compare", ["g-compare"]); return r }
    if (/s$/.test(b) !== /s$/.test(a)) {
      if (EN.art.has(prevK) || EN.quant.has(prevK) || /^(two|three|four|five|six|ten|these|those|my|your|his|her|our|their|\d+)$/.test(prevK)) { add("plurals", ["g-plurals"]); return r }
      add("presentsimple", ["g-presentsimple"]); return r;
    }
    r.gramLike = true; return r;
  }
  /* ================= сравнение ответа с ключом ================= */
  function align(U, K) {                    // LCS по словам → пары [a, b, iK] (замена), [a, "", -1] (лишнее), ["", b, iK] (не хватает)
    const u = U.map(lo), k = K.map(lo), n = u.length, m = k.length, L = [...Array(n + 1)].map(() => new Array(m + 1).fill(0));
    for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) L[i][j] = u[i] === k[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    const out = []; let i = 0, j = 0, du = [], dk = [];
    const flush = () => { const z = Math.max(du.length, dk.length); for (let q = 0; q < z; q++) out.push([du[q] != null ? U[du[q]] : "", dk[q] != null ? K[dk[q]] : "", dk[q] != null ? dk[q] : -1]); du = []; dk = [] };
    while (i < n || j < m) {
      if (i < n && j < m && u[i] === k[j]) { flush(); i++; j++ }
      else if (j < m && (i >= n || L[i][j + 1] >= L[i + 1][j])) dk.push(j++);
      else du.push(i++);
    }
    flush(); return out;
  }
  const KW = {
    de: [[/futur|werden \+/i, "futur"], [/perfekt|haben und sein|haben і sein|haben и sein/i, "perfekt"], [/präteritum|praeteritum/i, "praeteritum"], [/konjunktiv ii|würde|hätte|wäre/i, "konj2"],
      [/passiv/i, "passiv"], [/relativ|относительн|відносн/i, "relativ"], [/\bweil\b|\bdass\b|\bob\b|придаточн|підрядн/i, "weil"], [/\bwenn\b|\bals\b/i, "wenn_als"], [/trennbar|отделяем|відокремлюв/i, "trennbar"],
      [/modal|können|müssen|dürfen|модальн/i, "modal"], [/imperativ|повелит|наказов/i, "imperativ"], [/reflexiv|\bsich\b|возвратн|зворотн/i, "reflexiv"], [/dativ|давальн|дательн/i, "dativ"], [/akkusativ|знахідн|винительн/i, "akkusativ"],
      [/komparativ|superlativ|сравнит|порівн/i, "komparativ"], [/wechselpräp|wohin|wo\?/i, "wechselpraep"], [/possessiv|притяжат|присвійн/i, "possessiv"], [/plural|множеств|множин/i, "plural"],
      [/negation|\bnicht\b|\bkein|отрицан|заперечен/i, "negation"], [/präsens|praesens|спряжен|дієвідмін/i, "praesens"], [/artikel|артикл/i, "artikel"], [/uhrzeit|\buhr\b|котор\w+ час|котра година/i, "zeit"],
      [/personalpron|местоимен|займенник/i, "pronomen"], [/zahl|числ/i, "zahlen"], [/wortstellung|порядок слов/i, "wortstellung"], [/adjektiv|прилагат|прикметник/i, "adj_ein"]],
    en: [[/\bcan\b|can't/i, "can"], [/there is|there are/i, "thereis"], [/present perfect/i, "presperf"], [/past continuous/i, "pastcont"], [/irregular/i, "pastirr"], [/past simple|\bdid\b|-ed/i, "past"],
      [/going to|\bwill\b/i, "future"], [/continuous|-ing/i, "continuous"], [/present simple|\bdoes\b/i, "presentsimple"], [/\bdo\b|\bdoes\b/i, "do"], [/to be|\bam\b|\bis\b|\bare\b/i, "tobe"],
      [/compar|-er|most/i, "compare"], [/some|any|much|many/i, "quant"], [/always|never|usually|often/i, "freq"], [/in \/ on|next to|место|місце/i, "place"], [/at \/ on \/ in|время|час/i, "time"],
      [/артикл|\ba \/ an\b|\bthe\b/i, "articles"], [/множеств|множин|plural/i, "plurals"], [/'s|possess|притяжат|присвійн/i, "possess"], [/pronoun|местоимен|займенник/i, "pronouns"], [/adverb|наречи|прислівник/i, "adverbs"]]
  };
  const kwGram = (text, tl) => uniq((KW[tl] || []).filter(([rx]) => rx.test(text || "")).map(x => x[1]));

  /* таблички: тема → id табличек (по полю g; предпочтительные t — если такие есть) */
  async function tipsOf(tl) { try { if (window.sdTips && window.sdTips.data) return await window.sdTips.data(tl) } catch (e) { } return fetch(BASE + "words/data/tips/" + tl + ".json?v=1").then(r => r.ok ? r.json() : []).catch(() => []) }
  function toTips(list, hits) {
    const ids = new Set(list.map(x => x.id)), out = [], miss = [];
    hits.forEach(h => { const pref = (h.t || []).filter(t => ids.has(t)), byG = list.filter(x => x.g === h.g).map(x => x.id);
      const got = pref.length ? pref : byG; if (got.length) got.forEach(t => { if (!out.includes(t)) out.push(t) }); else if (!miss.includes(h.g)) miss.push(h.g) });
    return { tips: out, miss };
  }

  /* ================= Sprich-Kern: разбор (parse.js + kerngr.js) — грузится только когда нужен ================= */
  const script = (src, name) => new Promise(res => { if (window[name]) return res(window[name]); const sc = document.createElement("script"); sc.src = BASE + src; sc.onload = () => res(window[name] || null); sc.onerror = () => res(null); document.head.appendChild(sc) });
  let KP = null;
  const kern = () => KP || (KP = Promise.all([script("parse.js?v=2", "sdParse"), script("kerngr.js?v=1", "sdGram")]).then(([P, G]) => P && G ? { P, G } : null).catch(() => null));
  const evWords = ev => { const out = []; const walk = v => { if (typeof v === "string") toks(v).forEach(w => out.push(lo(w))); else if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v === "object") Object.values(v).forEach(walk) }; walk(ev); return out };
  async function kernTopics(s, tl, ms) {
    const K = await Promise.race([kern(), new Promise(r => setTimeout(() => r(null), ms || 4000))]); if (!K || !s) return null;
    try { const a = await K.P.analyze(s, tl); if (!a || !a.p) return null; const X = window.siteSX, M = X && X.morph ? await X.morph().catch(() => null) : null;
      return await K.G.topics(a, tl, M && X.moLoad ? { M, load: X.moLoad } : null) } catch (e) { return null }
  }

  /* ================= упражнение ================= */
  const exMemo = new Map();
  async function ex(c) {                     // c = {tl, num, E (ключ упражнения или null), kg, title, task, text, keys: [ответы]}
    const tl = c.tl === "en" ? "en" : "de", k = tl + "|" + (c.les || "") + "|" + c.num + "|" + (c.title || "");
    if (exMemo.has(k)) return exMemo.get(k);
    const p = (async () => {
      const E = c.E || {}; let G = uniq([].concat(E.gram || [], (E.a || []).map(x => x.g)));
      if (!G.length) G = kwGram([E.fac, c.title, c.task].join(" "), tl);
      if (!G.length && c.keys && c.keys.length && !/^[01]\./.test(c.num || "")) {             // нет темы в ключе и в названии — что видит разбор в ответах ключа (не в разминке и словах: там грамматика не главная)
        await new Promise(r => window.requestIdleCallback ? requestIdleCallback(() => r(), { timeout: 2500 }) : setTimeout(r, 400));
        const cnt = {}; for (const s of c.keys.slice(0, 3)) { const T = await kernTopics(s, tl, 6000); (T && T.gr || []).slice(0, 2).forEach((g, i) => cnt[g] = (cnt[g] || 0) + (2 - i)) }
        G = Object.entries(cnt).sort((a, b) => b[1] - a[1]).map(x => x[0]).slice(0, 2);
      }
      if (!G.length && c.kg) G = c.kg.slice(0, 1);
      const list = await tipsOf(tl), r = toTips(list, G.map(g => ({ g })));
      return { gram: G, tips: r.tips.slice(0, 4) };
    })();
    exMemo.set(k, p); return p;
  }

  /* ================= ошибка ================= */
  async function err(c) {                    // c = {tl, u (ответ ученика), k (ответ ключа), s (предложение с ответом ключа), ig (тема пункта), E, num, item, les, cb}
    const tl = c.tl === "en" ? "en" : "de", U = toks(c.u), K = toks(c.k), none = { tips: [], gram: [], miss: [], words: [], lexical: true };
    if (!K.length) return none;
    const pairs = align(U, K).filter(p => lo(p[0]) !== lo(p[1])), S = toks(c.s || c.k), SK = S.map(lo);
    const at = (w, d) => { const i = SK.indexOf(lo(w)); return i >= 0 ? SK[i + d] || "" : "" };
    let hits = [], gramLike = false, words = [];
    const sameBag = U.length === K.length && U.map(lo).sort().join(" ") === K.map(lo).sort().join(" ") && lo(c.u) !== lo(c.k);
    if (sameBag) {                                         // те же слова, другой порядок
      gramLike = true; const ks = K.map(lo);
      if (tl === "de") { if (ks.some(w => DE.sub.has(w))) hits.push({ g: "weil", t: ["g-weil"] }); else if (DE.sep.has(ks[ks.length - 1])) hits.push({ g: "trennbar", t: ["g-trennbar"] }); else hits.push({ g: "wortstellung", t: ["g-wortstellung"] }) }
      else hits.push({ g: /^(what|where|when|who|why|how|which|do|does|did|is|are|can)$/.test(ks[0]) ? "questions" : "word_order" });
      words = K.slice(0, 3);
    } else for (const [a, b, ik] of pairs) {
      const prevK = ik > 0 ? lo(K[ik - 1]) : at(b, -1) || (S.length > K.length ? at(K[0] || "", -1) : ""), nextK = ik >= 0 && ik + 1 < K.length ? lo(K[ik + 1]) : at(b, 1);
      const r = tl === "de" ? clsDE(a, b, prevK, nextK, true) : clsEN(a, b, prevK, nextK);
      if (r.length) { hits = hits.concat(r); words.push(b || a) } else if (r.gramLike) { gramLike = true; words.push(b || a) }
    }
    if (c.ig) hits.unshift({ g: c.ig });
    const exG = uniq([].concat((c.E && c.E.gram) || [])), lexical = !hits.length && !gramLike;      // другое слово — словарная ошибка, не грамматика: таблички и запрос не нужны
    if (lexical) return none;
    words = uniq(words.concat(pairs.map(p => p[1]))).slice(0, 6);
    const list = await tipsOf(tl);
    const fin = H => { const own = toTips(list, H), ctx = toTips(list, exG.map(g => ({ g })));       // сначала таблички самой ошибки, потом — тем упражнения
      return { tips: uniq(own.tips.concat(ctx.tips)).slice(0, 4), own: own.tips, gram: uniq(H.map(h => h.g)), miss: own.miss, words, lexical: false } };
    const quick = fin(hits);
    /* Sprich-Kern: темы разбора предложения ключа, чьи слова-«доказательства» — как раз неверные слова (разбор грузится не сразу — ответ приходит вторым) */
    const deep = (async () => {
      let H = hits;
      if (c.kern !== false && pairs.length && c.s) {
        const T = await kernTopics(c.s, tl, 5000), bad = new Set(pairs.map(p => lo(p[1])).filter(Boolean));
        if (T && T.cand) for (const [g, o] of Object.entries(T.cand)) { if (g[0] === "_" || !o) continue; if (evWords(o.ev).some(w => bad.has(w)) && !H.some(h => h.g === g)) H = H.concat({ g, kern: 1 }) }
      }
      const r = fin(H), ruleMiss = r.miss.filter(g => hits.some(h => h.g === g)), partial = U.length * 3 < K.length;     // ответ — обрывок (собери предложение) — не запрос
      if (!partial && (!r.own.length || ruleMiss.length)) report({ tl, why: r.own.length ? "no-table" : r.gram.length ? "no-table" : "no-topic", g: r.own.length ? ruleMiss : r.miss.length ? r.miss : r.gram.length ? r.gram : exG,
        u: c.u, k: c.k, s: c.s, num: c.num, item: c.item, les: c.les, d: pairs.slice(0, 4).map(p => [p[0], p[1]]) });
      return r;
    })();
    if (c.cb) { deep.then(r => { if (r.tips.join() !== quick.tips.join()) c.cb(r) }).catch(() => { }); return quick }
    return deep;
  }

  /* ================= запрос «нет таблички» ================= */
  const LS = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v) } catch (e) { return null } };
  const h32 = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0 } return h.toString(36) };
  const cut = (s, n) => String(s || "").replace(/\s+/g, " ").trim().slice(0, n);
  const SENT = new Set();
  /* 17.12 (просьба преподавателя): пробел «нет таблички» — ещё и в журнал урока на Mac (ev "tipgap", только у преподавателя в видеоуроке; box.js сам проверяет роль) —
     по нему ежедневная задача «таблицы-подсказки» дописывает таблицы среднего ободка. */
  const kbox = o => { try { const b = window.parent !== window && window.parent.sdBox; if (b && b.on && b.on()) b.ev(Object.assign({ t: Date.now(), page: location.pathname.split("/").slice(-2).join("/") }, o)) } catch (e) { } };
  function report(o) {
    kbox({ ev: "tipgap", w: o.why, g: (o.g || []).slice(0, 6), u: cut(o.u, 80), k: cut(o.k, 80), ex: o.num || "", i: o.item || 0, d: (o.d || []).slice(0, 4).map(p => [cut(p[0], 30), cut(p[1], 30)]) });
    const api = window.siteSX && window.siteSX.api && window.siteSX.api(); if (!api || !o.k) return;
    const key = h32([o.tl, lo(o.k), lo(o.u)].join("|")), sent = (LS("sd_kh_sent") || "").split(",").filter(Boolean);
    if (SENT.has(key) || sent.includes(key)) return; SENT.add(key);
    const day = new Date().toISOString().slice(0, 10), dc = (LS("sd_kh_day") || "").split("|"), n = dc[0] === day ? +dc[1] || 0 : 0; if (n >= 25) return;
    LS("sd_kh_sent", sent.concat(key).slice(-400).join(",")); LS("sd_kh_day", day + "|" + (n + 1));
    const note = JSON.stringify({ w: o.why, g: o.g || [], u: cut(o.u, 80), k: cut(o.k, 80), ex: o.num || "", i: o.item || 0, les: cut(o.les, 60), d: (o.d || []).map(p => [cut(p[0], 30), cut(p[1], 30)]) }).slice(0, 495);
    try { fetch(api, { method: "POST", headers: { "Content-Type": "text/plain" }, body: JSON.stringify({ type: "flag", part: "tips", tl: o.tl, s: cut(o.s || o.k, 290), note, src: cut(location.pathname, 190) }), keepalive: true }).catch(() => { }) } catch (e) { }
  }

  window.sdKernHint = { ex, err, _: { align, clsDE, clsEN, kwGram, toTips, report } };
})();
