/* Sprich Deutsch · выделенное предложение → 🧩 Структура · 🔀 Варианты · 💪 Тренировка.
   Подключает site.js (по первому выделению), помощники — window.siteSX из site.js.
   Источники разбора по очереди:
     1) готовый разбор предложений сайта — words/data/sx/<язык>/sXX.json (tools/sx_build.py; разборы делает навык урока / tools/sx/INSTRUCTIONS.md);
     2) свой языковой сервер (SX_API в site.js, tools/api/worker.js) — если адрес задан;
     3) свой разборщик Sprich-Kern (parse.js + words/data/kern, HANDOFF 28): нейросеть, обученная на UD, + правила полей → блоки; признаки и темы — kernFacts;
        если отвечает языковой сервер — от него перевод, варианты и упражнения, а блоки остаются наши;
     4) разбор по правилам здесь же (sxRules), если parse.js не загрузился: спрягаемый глагол и его место, рамка, придаточное, вопрос, повелительное, инверсия, nicht, TeKaMoLo;
        темы Грамматики по признакам; варианты — перестановка (инверсия) и вопрос; перевод — встроенный переводчик Chrome, если он есть.
   Тренировка: собрать это предложение из блоков → упражнения разбора → задания банка Грамматики (words/data/gram) по найденным темам. */
(() => {
  const X = window.siteSX; if (!X || window.sxReady) return; window.sxReady = true;
  const L = () => X.lang(), esc = X.esc, BASE = X.BASE;
  const T = {
    uk: { st: "Структура", va: "Варіанти", tr: "Тренування", close: "Закрити", say: "Послухати", lv: "Рівень", gram: "Граматика тут:",
          r: { K: "зв'язка", W: "питальне слово", S: "хто / що", V: "дієслово", E: "друга частина дієслова", O: "кого / що", T: "коли", C: "чому", M: "як", L: "де / куди", N: "заперечення", B: "сполучник", X: "", P: "" },
          simple: "Простіше", complex: "Складніше", other: "Інакше", noTr: "Переклад тут недоступний", trBy: "переклад браузера", trTM: "з пам'яті перекладів", trTMn: "≈ за схожим реченням", trTMp: "з пам'яті перекладів, по частинах", trKT: "переклад за правилами Sprich-Kern — може бути неточним", auto: "Розбір за правилами — може бути неточним", kern: "Автоматичний розбір (Sprich-Kern) — може бути неточним", kv: "Варіанти з поясненням — Sprich-Kern (кожен перевірено повторним розбором)",
          frag: "Це речення — завдання з пропуском. Спершу виконай його 🙂", err: "Це речення з завдання «знайди помилку» — розбір не показуємо, щоб не підказати відповідь 🙂",
          build: "Склади це речення", form: "Обери правильну форму слова", build2: "Склади речення", gap: "Встав пропущене", pick: "Обери правильне", err2: "Знайди помилку — торкнись неправильного слова", ord: "Розстав по порядку",
          check: "Перевірити", next: "Далі →", ok: ["Так!", "Правильно!", "Чудово!"], bad: "Правильно:", undo: "↶", more: "Ще вправи на цю тему →", done: n => `Готово! Правильно з першої спроби: ${n}`,
          op: { inv: "Інший порядок слів", yn: "Питання «так / ні»", wq: "Питання з питальним словом", ans: "Відповідь", neg: "Заперечення", pos: "Без заперечення", perf: "Perfekt", praet: "Präteritum",
                praes: "Теперішній час", pres: "Present Simple", past: "Past Simple", fut: "Майбутній час", cont: "Present Continuous", modal: "З модальним дієсловом", dass: "Підрядне речення", ob: "Непряме питання",
                wind: "Непряме питання", think: "Підрядне речення", know: "Непряме питання", denn: "Сполучник denn", deshalb: "Сполучник deshalb", pass: "Пасив", simple: "Простіше", sie: "Звертання на «Ви»", du: "Звертання на «ти»", impq: "Ввічливе прохання" },
          again: "Ще раз", noVar: "Варіантів для цього речення поки немає", pos: n => `${n}-ше місце`, sub: "підрядне речення", test: "На сторінці тесту — без перекладу",
          flag: "⚑ Тут помилка", flagQ: "Що не так? (можна коротко)", flagOk: "✓ Дякуємо! Виправимо",
          wait: "⏳ Уточнюю розбір на мовному сервері…", api: "Розбір від мовного сервера — якщо щось не так, натисни ⚑" },
    ru: { st: "Структура", va: "Варианты", tr: "Тренировка", close: "Закрыть", say: "Послушать", lv: "Уровень", gram: "Грамматика здесь:",
          r: { K: "связка", W: "вопросительное слово", S: "кто / что", V: "глагол", E: "вторая часть глагола", O: "кого / что", T: "когда", C: "почему", M: "как", L: "где / куда", N: "отрицание", B: "союз", X: "", P: "" },
          simple: "Проще", complex: "Сложнее", other: "Иначе", noTr: "Перевод здесь недоступен", trBy: "перевод браузера", trTM: "из памяти переводов", trTMn: "≈ по похожему предложению", trTMp: "из памяти переводов, по частям", trKT: "перевод по правилам Sprich-Kern — может быть неточным", auto: "Разбор по правилам — может быть неточным", kern: "Автоматический разбор (Sprich-Kern) — может быть неточным", kv: "Варианты с пояснением — Sprich-Kern (каждый проверен повторным разбором)",
          frag: "Это предложение — задание с пропуском. Сначала выполни его 🙂", err: "Это предложение из задания «найди ошибку» — разбор не показываем, чтобы не подсказать ответ 🙂",
          build: "Собери это предложение", form: "Выбери правильную форму слова", build2: "Собери предложение", gap: "Вставь пропущенное", pick: "Выбери правильное", err2: "Найди ошибку — нажми на неправильное слово", ord: "Расставь по порядку",
          check: "Проверить", next: "Дальше →", ok: ["Да!", "Верно!", "Отлично!"], bad: "Правильно:", undo: "↶", more: "Ещё упражнения на эту тему →", done: n => `Готово! Верно с первой попытки: ${n}`,
          op: { inv: "Другой порядок слов", yn: "Вопрос «да / нет»", wq: "Вопрос с вопросительным словом", ans: "Ответ", neg: "Отрицание", pos: "Без отрицания", perf: "Perfekt", praet: "Präteritum",
                praes: "Настоящее время", pres: "Present Simple", past: "Past Simple", fut: "Будущее время", cont: "Present Continuous", modal: "С модальным глаголом", dass: "Придаточное предложение", ob: "Косвенный вопрос",
                wind: "Косвенный вопрос", think: "Придаточное предложение", know: "Косвенный вопрос", denn: "Союз denn", deshalb: "Союз deshalb", pass: "Пассив", simple: "Проще", sie: "Обращение на «Вы»", du: "Обращение на «ты»", impq: "Вежливая просьба" },
          again: "Ещё раз", noVar: "Вариантов для этого предложения пока нет", pos: n => `${n}-е место`, sub: "придаточное предложение", test: "На странице теста — без перевода",
          flag: "⚑ Здесь ошибка", flagQ: "Что не так? (можно коротко)", flagOk: "✓ Спасибо! Исправим",
          wait: "⏳ Уточняю разбор на языковом сервере…", api: "Разбор от языкового сервера — если что-то не так, нажми ⚑" } };
  const t = () => T[L()];
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const shuf = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]] } return a };
  const trH = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0 } return h };
  const sxKey = s => s.toLowerCase().replace(/’/g, "'").replace(/[^0-9a-zäöüßà-ÿ']+/g, " ").replace(/\s+/g, " ").trim();
  const LAT = /[A-Za-zÄÖÜäöüß]/, CYR = /[Ѐ-ӿ]/;
  const isTest = () => X.where().key === "test";

  /* ---------- данные ---------- */
  const C = {};
  const getJ = u => C[u] || (C[u] = fetch(BASE + u).then(r => r.ok ? r.json() : null).catch(() => { delete C[u]; return null }));
  async function ready(s, tl) {
    const k = sxKey(s), f = await getJ(`words/data/sx/${tl}/s${(trH(k) % 256).toString(16).padStart(2, "0")}.json`);
    return f && f[k] || null;
  }
  async function fromApi(s, tl) {
    const api = X.api(); if (!api) return null;
    const ck = "sx_api_" + tl + "_" + trH(sxKey(s)).toString(36);
    try { const c = sessionStorage.getItem(ck) || localStorage.getItem(ck); if (c) return JSON.parse(c) } catch (e) { }
    const ac = new AbortController(), to = setTimeout(() => ac.abort(), 70000);
    try { const r = await fetch(api, { method: "POST", headers: { "Content-Type": "text/plain" }, body: JSON.stringify({ type: "sx", s, tl }), signal: ac.signal });
      clearTimeout(to); if (!r.ok) return null; const o = await r.json(); if (!o || !o.ch) return null; o.api = 1;
      try { localStorage.setItem(ck, JSON.stringify(o)) } catch (e) { } return o } catch (e) { return null }
  }

  /* ---------- разбор по правилам ---------- */
  const W = {
    de: { pron: /^(ich|du|er|sie|es|wir|ihr|man|jemand|niemand|das|dies|alles|nichts)$/i, art: /^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|eines|kein|keine|keinen|keinem|keiner|mein|meine|meinen|meinem|meiner|dein|deine|deinen|deinem|sein|seine|seinen|seinem|ihr|ihre|ihren|ihrem|ihrer|unser|unsere|unseren|euer|eure|dieser|diese|diesen|diesem|jeder|jede|jeden|jedem|alle|viele|zwei|drei|vier|fünf)$/i,
          conj: /^(und|aber|oder|denn|sondern)$/i, sub: /^(weil|dass|wenn|ob|als|obwohl|damit|bevor|nachdem|während|seit|seitdem|bis|falls|sodass|sobald|solange|indem|ohne|um|statt)$/i,
          wq: /^(wer|wen|wem|wessen|was|wo|wohin|woher|wann|warum|wieso|weshalb|wie|welche[rsnm]?|womit|wofür|worüber|worauf)$/i,
          modal: /^(kann|kannst|können|könnt|muss|musst|müssen|müsst|will|willst|wollen|wollt|soll|sollst|sollen|sollt|darf|darfst|dürfen|dürft|mag|möchte|möchtest|möchten|möchtet|konnte|musste|wollte|sollte|durfte|konnten|mussten|wollten|sollten|könnte|könntest|könnten)$/i,
          aux_h: /^(habe|hast|hat|haben|habt|hatte|hattest|hatten|hattet|hätte|hätten|hättest)$/i, aux_s: /^(bin|bist|ist|sind|seid|war|warst|waren|wart|wäre|wären)$/i,
          aux_w: /^(werde|wirst|wird|werden|werdet|wurde|wurdest|wurden|würde|würdest|würden|würdet)$/i,
          neg: /^nicht$/i, time: /^(heute|morgen|gestern|jetzt|dann|danach|bald|immer|oft|nie|manchmal|selten|schon|noch|früher|später|abends|morgens|nachts|mittags|montags|sonntags|täglich|sofort|zuerst|endlich|gerade|wieder|jeden|jede|nächste[nsm]?|letzte[nsm]?|diese[nsm]?)$/i,
          tnoun: /^(Uhr|Tag|Tage|Woche|Wochenende|Monat|Jahr|Jahren|Abend|Morgen|Mittag|Nacht|Montag|Dienstag|Mittwoch|Donnerstag|Freitag|Samstag|Sonntag|Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember|Sommer|Winter|Herbst|Frühling|Minuten|Stunde|Stunden|Mal)$/,
          prep: /^(in|im|ins|an|am|ans|auf|aus|bei|beim|mit|nach|von|vom|zu|zum|zur|für|fürs|über|unter|vor|hinter|neben|zwischen|durch|gegen|ohne|um|ab|seit|bis|wegen|trotz|während|gegenüber)$/i,
          tprep: /^(um|seit|bis|ab|während)$/i, lprep: /^(in|im|ins|an|am|ans|auf|aus|bei|beim|nach|zu|zum|zur|hinter|neben|zwischen|über|unter|vor)$/i, cprep: /^(wegen|trotz)$/i,
          manner: /^(gern|gerne|schnell|langsam|gut|schlecht|allein|zusammen|leise|laut|genau|richtig|falsch|sehr|lieber|zu Fuß)$/i,
          sep: /^(ab|an|auf|aus|bei|ein|fest|fort|her|herein|heraus|herunter|hin|hinaus|los|mit|nach|vor|vorbei|weg|weiter|zu|zurück|zusammen)$/i },
    en: { pron: /^(i|you|he|she|it|we|they|this|that|there|everybody|somebody|nobody)$/i, art: /^(the|a|an|my|your|his|her|its|our|their|this|that|these|those|some|any|every|no|two|three|many|much)$/i,
          conj: /^(and|but|or|so)$/i, sub: /^(because|that|if|when|while|although|before|after|until|since|unless|who|which|whose|where)$/i,
          wq: /^(who|whom|what|where|when|why|how|which|whose)$/i, aux: /^(do|does|did|don't|doesn't|didn't|am|is|are|was|were|isn't|aren't|wasn't|weren't|have|has|had|haven't|hasn't|will|won't|would|can|can't|could|should|must|may|might|shall)$/i,
          modal: /^(can|can't|could|should|must|may|might|will|won't|would|shall)$/i, neg: /^(not|n't)$/i,
          time: /^(today|tomorrow|yesterday|now|then|soon|always|often|never|sometimes|usually|already|yet|still|later|tonight|every|next|last)$/i,
          tnoun: /^(morning|evening|night|day|week|weekend|month|year|monday|tuesday|wednesday|thursday|friday|saturday|sunday|o'clock|minutes|hours|summer|winter)$/i,
          prep: /^(in|on|at|to|from|with|for|of|by|about|into|onto|under|over|near|next|behind|between|after|before|during|without|through|around)$/i,
          tprep: /^(during|until|since)$/i, lprep: /^(in|on|at|to|from|into|under|over|near|behind|between|through|around)$/i, cprep: /^(because)$/i,
          manner: /^(quickly|slowly|well|badly|alone|together|carefully|really|very|loudly|quietly)$/i } };
  const TOK = /[A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ0-9]+(?:['’-][A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+)*|[.,;:!?…–—„“"«»()]/g;
  const isP = s => /^[.,;:!?…–—„“"«»()]$/.test(s);
  const VERB = /^[a-zäöüß]+(en|ern|eln|n)$/;
  async function lem(w, tl, s) { const r = await X.trLook(w, tl, s).catch(() => null); return r ? r.lem || "" : "" }
  async function sxRules(s, tl) {
    const R = W[tl], toks = s.match(TOK) || [], n = toks.length;
    const L0 = await Promise.all(toks.map(w => isP(w) ? "" : lem(w, tl, s)));
    const kind = []; // V — личная форма; I — инфинитив/причастие; P — отделяемая приставка
    let wordN = 0;
    toks.forEach((w, i) => {
      const lw = w.toLowerCase(), lm = L0[i].split(" ")[0];
      if (isP(w)) { kind[i] = "p"; return }
      const first = wordN++ === 0, prevArt = i && R.art.test(toks[i - 1]) && !/^(sein|ihr)$/i.test(toks[i - 1]);
      if (tl === "de") {
        if (R.modal.test(w) || R.aux_h.test(w) || R.aux_s.test(w) || R.aux_w.test(w)) { kind[i] = "V"; return }
        if (prevArt || (/^[A-ZÄÖÜ]/.test(w) && !first)) { kind[i] = "n"; return }
        if (VERB.test(lm) && !R.pron.test(w) && !R.art.test(w) && !R.prep.test(w) && !R.conj.test(w) && !R.sub.test(w)) {
          kind[i] = (/^zu$/i.test(toks[i - 1] || "") || lw === lm.toLowerCase() || /^ge.+(t|en)$/.test(lw) || /^(be|ver|er|ent|zer|ge|über|unter)\w+(t)$/.test(lw) && lw !== lm) ? "I?" : "V"; return }
      } else {
        if (R.aux.test(w)) { kind[i] = "V"; return }
        if (/^[a-z]/.test(w) && lm && /^[a-z]+$/.test(lm) && !R.art.test(w) && !R.prep.test(w) && !R.pron.test(w) && !R.conj.test(w) && !R.sub.test(w) && !R.wq.test(w) && !R.time.test(w) && !R.manner.test(w)
            && (/(ed|ing|s)$/.test(lw) || i && (R.pron.test(toks[i - 1]) || R.aux.test(toks[i - 1]) || /^to$/i.test(toks[i - 1]))) && !(i && R.art.test(toks[i - 1]))) { kind[i] = "V?"; return }
      }
      kind[i] = "w";
    });
    /* части предложения: границы — запятая/точка с запятой, союз */
    const clauses = []; let cur = { a: 0, sub: false };
    toks.forEach((w, i) => {
      if (/^[,;:–—]$/.test(w) || (i > 0 && R.conj.test(w) && i - cur.a > 1)) { cur.b = i; clauses.push(cur); cur = { a: /^[,;:–—]$/.test(w) ? i + 1 : i, sub: false } }
    });
    cur.b = toks.length; clauses.push(cur);
    clauses.forEach(c => { const f = toks[c.a] || ""; c.sub = R.sub.test(f) && !(tl === "de" && /^(um|ohne|statt)$/i.test(f) && toks.slice(c.a, c.b).some(x => /^zu$/i.test(x)) === false && false)
      || (c.a > 0 && tl === "de" && /^(der|die|das|den|dem|deren|dessen|denen|wo|was|wer|wie|wann|warum)$/i.test(f) && toks[c.a - 1] === ",")
      || (c.a > 0 && tl === "en" && /^(who|which|that|where|when)$/i.test(f) && toks[c.a - 1] === ",") });
    const ch = [], gr = new Set(), facts = [];
    const role = (seg, at) => {        // роль группы слов
      const a = seg[0], la = a.toLowerCase(), all = seg.join(" ");
      if (R.wq.test(a) && at === 0) return "W";
      if (R.neg.test(a) && seg.length === 1) return "N";
      if (seg.length <= 2 && R.pron.test(a) && !/^(das|this|that)$/i.test(a)) return "S";
      if (R.cprep && R.cprep.test(a)) return "C";
      if (R.time.test(a) || seg.some(x => R.tnoun.test(x)) || (R.tprep.test(a))) return "T";
      if (R.prep.test(a) && R.lprep.test(a)) return "L";
      if (R.manner.test(all) || (seg.length === 1 && /^(gern|gerne|allein|zusammen|well|alone|together)$/i.test(a))) return "M";
      return "O";
    };
    for (const c of clauses) {
      let i = c.a; const end = c.b, sub = c.sub;
      if (i < end && R.conj.test(toks[i])) { ch.push({ t: toks[i], r: "K" }); i++ }
      if (sub && i < end) { ch.push({ t: toks[i], r: "B", c: 1 }); i++ }
      const idx = []; for (let j = i; j < end; j++) idx.push(j);
      const fin = idx.filter(j => kind[j] === "V" || kind[j] === "V?");
      // спрягаемый глагол: в главном — первый, в придаточном (нем.) — последний
      let v = -1;
      if (tl === "de") v = sub ? (fin.length ? fin[fin.length - 1] : -1) : (fin.length ? fin[0] : -1);
      else v = fin.length ? fin[0] : -1;
      // вторая часть: инфинитив/причастие/приставка в конце (нем.) или основной глагол после вспомогательного (англ.)
      const E = new Set();
      if (tl === "de") {
        let j = (end > i && isP(toks[end - 1])) ? end - 2 : end - 1;
        if (sub && v === j) j--;
        while (j > v && j >= i && (kind[j] === "I?" || (kind[j] === "V" && j !== v) || (W.de.sep.test(toks[j]) && j === end - 1 - (isP(toks[end - 1]) ? 1 : 0) && !sub) || /^zu$/i.test(toks[j]) && kind[j + 1] === "I?")) { E.add(j); j-- }
        if (sub) for (let k = v - 1; k > i && kind[k] === "I?"; k--) E.add(k);
      } else if (v >= 0) {
        for (let j = v + 1; j < end; j++) { if (kind[j] === "V?" || (kind[j] === "V" && W.en.aux.test(toks[j]) && /^(been|be)$/i.test(toks[j]))) { E.add(j); if (kind[j] === "V?") break } else if (!R.pron.test(toks[j]) && !R.neg.test(toks[j]) && !/^(also|just|often|always|never|really)$/i.test(toks[j])) break }
      }
      // группы слов
      let seg = [], segAt = 0, pos = 0, sawV = false;
      const flush = () => { if (!seg.length) return; const r = role(seg, pos); ch.push(Object.assign({ t: seg.join(" "), r }, sub ? { c: 1 } : {})); pos++; seg = [] };
      for (let j = i; j < end; j++) {
        const w = toks[j];
        if (j === v) { flush(); ch.push(Object.assign({ t: w, r: "V" }, sub ? { c: 1 } : {})); pos++; sawV = true; continue }
        if (E.has(j)) { flush(); const last = ch[ch.length - 1]; if (last && last.r === "E" && !!last.c === sub) last.t += " " + w; else ch.push(Object.assign({ t: w, r: "E" }, sub ? { c: 1 } : {})); continue }
        if (isP(w)) { flush(); ch.push({ t: w, r: "P" }); continue }
        const startNew = !seg.length ? false : (R.prep.test(w) && !/^(zu)$/i.test(seg[seg.length - 1])) || R.neg.test(w) || (R.time.test(w) && !R.art.test(seg[seg.length - 1])) ||
          (R.pron.test(w) && !R.art.test(seg[seg.length - 1]) && !R.prep.test(seg[seg.length - 1])) || (R.art.test(w) && !R.prep.test(seg[seg.length - 1]) && !R.art.test(seg[seg.length - 1]) && !/^(zu|um)$/i.test(seg[seg.length - 1])) ||
          (R.neg.test(seg[seg.length - 1])) || (R.wq.test(seg[0]) && seg.length >= 1 && !R.prep.test(seg[0]) && pos === 0 && !/^(welche|which|what|how)/i.test(seg[0]));
        if (startNew) flush();
        seg.push(w);
      }
      flush();
      if (tl === "de") {
        const vt = v >= 0 ? toks[v] : "";
        const e = [...E].map(j => toks[j]);
        if (sub) { facts.push(["sub", toks[c.a], vt]); gr.add(/^(der|die|das|den|dem|deren|dessen|denen)$/i.test(toks[c.a]) ? "relativ" : /^(wenn|als)$/i.test(toks[c.a]) ? "wenn_als" : /^(ob|wo|was|wer|wie|wann|warum)$/i.test(toks[c.a]) ? "indirekt" : "weil") }
        else if (v >= 0) {
          const before = ch.filter(x => !x.c && x.r !== "K" && x.r !== "P");
          const vi = before.findIndex(x => x.r === "V");
          if (vi === 0) facts.push([s.trim().endsWith("?") ? "q1" : /!$/.test(s.trim()) || /^(Sie|wir)$/.test(toks[v + 1] || "") && !s.trim().endsWith("?") ? "imp" : "q1", vt]);
          else facts.push(["v2", vt, before[0] ? before[0].t : "", before[0] ? before[0].r : ""]);
          if (vi === 0 && s.trim().endsWith("?")) gr.add("fragen"); if (vi > 0 && before[0] && before[0].r === "W") gr.add("fragen");
          if (vi === 0 && /!$/.test(s.trim())) gr.add("imperativ");
        }
        if (v >= 0 && e.length) {
          if (R.modal.test(vt)) { facts.push(["modal", vt, e.join(" ")]); gr.add(/^(könnte|könntest|könnten)$/i.test(vt) ? "konj2" : "modal") }
          else if (R.aux_h.test(vt) || R.aux_s.test(vt)) { facts.push(["perf", vt, e.join(" ")]); gr.add(/^(hatte|hattest|hatten|war|warst|waren)$/i.test(vt) ? "plusquam" : /^(hätte|wäre)/i.test(vt) ? "konj2_verg" : "perfekt") }
          else if (R.aux_w.test(vt)) { const part = e.some(x => /^ge|t$/.test(x) && !/en$/.test(x) || /^ge.+en$/.test(x)); facts.push([part ? "pass" : /^würd/i.test(vt) ? "konj2" : "fut", vt, e.join(" ")]); gr.add(part ? "passiv" : /^würd/i.test(vt) ? "konj2" : "futur") }
          else if (e.length === 1 && W.de.sep.test(e[0])) { facts.push(["sep", vt, e[0]]); gr.add("trennbar") }
          else if (e.some(x => /^zu$/i.test(x))) { facts.push(["zu", vt, e.join(" ")]); gr.add("zu_inf") }
        }
        if (toks.slice(c.a, c.b).some(x => /^nicht$/i.test(x))) { facts.push(["nicht"]); gr.add("negation") }
        if (toks.slice(c.a, c.b).some(x => /^kein(e|en|em|er)?$/i.test(x))) gr.add("negation");
      } else {
        const vt = v >= 0 ? toks[v] : ""; const e = [...E].map(j => toks[j]);
        if (sub) { facts.push(["esub", toks[c.a]]); gr.add(/^(who|which|that|where|whose)$/i.test(toks[c.a]) && toks[c.a - 1] === "," || /^(who|which|whose)$/i.test(toks[c.a]) ? "relative" : /^if$/i.test(toks[c.a]) ? "cond1" : "presentsimple") }
        else if (v >= 0) {
          const before = ch.filter(x => !x.c && x.r !== "K" && x.r !== "P"), vi = before.findIndex(x => x.r === "V");
          if (vi === 0 || (before[0] && before[0].r === "W" && vi === 1 && W.en.aux.test(vt))) facts.push(["eq", vt, e.join(" ")]); else facts.push(["svo", vt, before[0] ? before[0].t : ""]);
          if (/^(do|does|did|don't|doesn't|didn't)$/i.test(vt)) gr.add("do");
          else if (/^(can|can't|could)$/i.test(vt)) gr.add("can");
          else if (/^(must|should)$/i.test(vt)) gr.add("obligation");
          else if (/^(will|won't)$/i.test(vt)) gr.add("future");
          else if (/^(have|has|haven't|hasn't)$/i.test(vt) && e.some(x => /(ed|en|wn|ne)$/.test(x))) gr.add("presperf");
          else if (/^(am|is|are|was|were)$/i.test(vt) && e.some(x => /ing$/.test(x))) gr.add(/^(was|were)$/i.test(vt) ? "pastcont" : "continuous");
          else if (/^(am|is|are|was|were)$/i.test(vt) && e.some(x => /(ed|en)$/.test(x))) gr.add("passive");
          else if (/^(am|is|are|was|were|isn't|aren't)$/i.test(vt)) gr.add("tobe");
          else if (/ed$/.test(vt)) gr.add("past"); else gr.add("presentsimple");
        }
      }
    }
    if (tl === "de" && /\b(dem|der|einem|einer|mit|bei|von|zu|zum|zur|aus|nach|seit)\b/i.test(s) && gr.size < 3) gr.add("dativ");
    if (tl === "de" && /\b(den|einen|keinen|meinen|deinen|für|durch|ohne|gegen)\b/i.test(s) && gr.size < 3) gr.add("akkusativ");
    if (tl === "de" && /\b\w+er\s+als\b/i.test(s)) gr.add("komparativ");
    if (tl === "en" && /\b\w+er\s+than\b/i.test(s)) gr.add("compare");
    if (tl === "en" && /^there\s+(is|are)/i.test(s)) gr.add("thereis");
    if (!gr.size) gr.add(tl === "de" ? "praesens" : "presentsimple");
    return { s, ch, gr: [...gr].slice(0, 4), facts, rule: 1 };
  }
  /* ---------- свой разборщик (parse.js): блоки → признаки для объяснений и темы Грамматики ---------- */
  let kP = null, gP = null;
  const script = (src, name) => new Promise(res => { if (window[name]) return res(window[name]);
    const sc = document.createElement("script"); sc.src = BASE + src; sc.onload = () => res(window[name] || null); sc.onerror = () => res(null); document.head.appendChild(sc) });
  const kernGet = () => kP || (kP = script("parse.js?v=2", "sdParse"));
  const gramGet = () => gP || (gP = script("kerngr.js?v=1", "sdGram"));       // темы Грамматики по разбору (шаг 4, HANDOFF 30)
  let vP = null;
  const varGet = () => vP || (vP = script("kernvar.js?v=1", "sdVar"));        // варианты: преобразования разбора с проверкой обратным разбором (шаг 5, HANDOFF 31)
  /* свои варианты для предложения: a — разбор parse.js (если уже есть) */
  async function kernVars(s, tl, a) {
    const [P, G, Vr] = await Promise.all([kernGet(), gramGet(), varGet()]); if (!P || !Vr) return [];
    a = a || await P.analyze(s, tl).catch(() => null); if (!a || !a.p) return [];
    const M = X.morph ? await X.morph() : null; if (!M || !X.moLoad) return [];
    try { return await Vr.pick(a, tl, { M, load: X.moLoad, P, G }, 5) } catch (e) { return [] }
  }
  async function sxKern(s, tl) {
    const [P, G] = await Promise.all([kernGet(), gramGet()]); if (!P) return null;
    const a = await P.analyze(s, tl).catch(() => null); if (!a || !a.ch || !a.ch.some(c => c.r === "V")) return null;
    const { facts, gr } = kernFacts(a.ch, s, tl);
    const out = { s, ch: a.ch, gr, facts, rule: 1, kern: 1 }; Object.defineProperty(out, "_a", { value: a });
    if (G && a.p) try {
      const M = X.morph ? await X.morph() : null, T = await G.topics(a, tl, M && X.moLoad ? { M, load: X.moLoad } : null);
      out.gr = T.gr; out.gwhy = T.why;
    } catch (e) { }
    return out;
  }
  function kernFacts(CH, s, tl) {
    const R = W[tl], facts = [], gr = new Set(), st = s.trim();
    // части: связка K, смена «придаточное / главное», запятая между двумя глаголами
    const parts = []; let cur = [];
    const push = () => { if (cur.length) parts.push(cur); cur = [] };
    CH.forEach((c, i) => {
      if (c.r === "K") { push(); return }
      if (cur.length && !!cur[cur.length - 1].c !== !!c.c) push();
      if (c.r === "P") { if (/^[,;:–—]$/.test(c.t) && cur.some(x => x.r === "V") && CH.slice(i + 1).some(x => x.r === "V" && !!x.c === !!c.c)) push(); return }
      cur.push(c) });
    push();
    for (const cl of parts) {
      const sub = !!cl[0].c, vi = cl.findIndex(x => x.r === "V"), vt = vi >= 0 ? cl[vi].t : "", e = cl.filter(x => x.r === "E").map(x => x.t), b = cl.find(x => x.r === "B");
      const txt = cl.map(x => x.t).join(" ");
      if (tl === "de") {
        if (sub) { facts.push(["sub", b ? b.t : cl[0].t, vt]); const bw = (b ? b.t : "").split(" ").pop();
          gr.add(/^(der|die|das|den|dem|deren|dessen|denen|welche[rsnm]?)$/i.test(bw) ? "relativ" : /^(wenn|als)$/i.test(bw) ? "wenn_als" : /^(ob|wo|was|wer|wie|wann|warum|welche[rsnm]?)$/i.test(bw) ? "indirekt" : "weil") }
        else if (vi >= 0) {
          if (vi === 0) { const q = /\?$/.test(st); facts.push([q ? "q1" : "imp", vt]); gr.add(q ? "fragen" : "imperativ") }
          else { facts.push(["v2", vt, cl[0].t, cl[0].r]); if (cl[0].r === "W") gr.add("fragen") }
        }
        if (vi >= 0 && e.length) {
          const et = e.join(" "), first = !sub && vi === 0;
          if (R.modal.test(vt)) { facts.push(["modal", vt, et, first]); gr.add(/^(könnte|könntest|könnten)$/i.test(vt) ? "konj2" : "modal") }
          else if (R.aux_h.test(vt) || R.aux_s.test(vt)) { facts.push(["perf", vt, et, first]); gr.add(/^(hatte|hattest|hatten|war|warst|waren)$/i.test(vt) ? "plusquam" : /^(hätte|wäre)/i.test(vt) ? "konj2_verg" : "perfekt") }
          else if (R.aux_w.test(vt)) { const part = e.some(x => /(^ge\S*(t|en)$)|(\S+(iert)$)/.test(x.split(" ").pop()) && !/en$/.test(x) || /^ge.+en$/.test(x.split(" ").pop()));
            facts.push([part ? "pass" : /^würd/i.test(vt) ? "konj2" : "fut", vt, et, first]); gr.add(part ? "passiv" : /^würd/i.test(vt) ? "konj2" : "futur") }
          else if (e.length === 1 && W.de.sep.test(e[0])) { facts.push(["sep", vt, e[0]]); gr.add("trennbar") }
          else if (e.some(x => /(^|\s)zu\s/i.test(x))) { facts.push(["zu", vt, et]); gr.add("zu_inf") }
        }
        if (/(^|\s)nicht(\s|$)/i.test(txt)) { facts.push(["nicht"]); gr.add("negation") }
        if (/(^|\s)kein(e|en|em|er)?(\s|$)/i.test(txt)) gr.add("negation");
      } else {
        if (sub) { const bw = b ? b.t : cl[0].t; facts.push(["esub", bw]); gr.add(/^(who|which|that|where|whose)$/i.test(bw) ? "relative" : /^if$/i.test(bw) ? "cond1" : "presentsimple") }
        else if (vi >= 0) {
          if (vi === 0 || (cl[0].r === "W" && vi === 1 && R.aux.test(vt.split(/['’]/)[0] || vt))) facts.push(["eq", vt, e.join(" ")]); else facts.push(["svo", vt, cl[0].t]);
          const v0 = vt.toLowerCase(), es = e.join(" ");
          if (/^(do|does|did)(n['’]t)?$/.test(v0)) gr.add("do");
          else if (/^(can|can['’]t|could|cannot)$/.test(v0)) gr.add("can");
          else if (/^(must|should)$/.test(v0)) gr.add("obligation");
          else if (/^(will|won['’]t)$/.test(v0) || /['’]ll$/.test(v0)) gr.add("future");
          else if (/^(have|has|haven['’]t|hasn['’]t)$/.test(v0) && /(ed|en|wn|ne)$/.test(es)) gr.add("presperf");
          else if (/^(am|is|are|was|were)$|['’](m|s|re)$/.test(v0) && /ing$/.test(es)) gr.add(/^(was|were)$/.test(v0) ? "pastcont" : "continuous");
          else if (/^(am|is|are|was|were)$/.test(v0) && /(ed|en)$/.test(es)) gr.add("passive");
          else if (/^(am|is|are|was|were|isn['’]t|aren['’]t)$|['’](m|s|re)$/.test(v0)) gr.add("tobe");
          else if (/ed$/.test(v0)) gr.add("past"); else gr.add("presentsimple");
        }
      }
    }
    if (tl === "de" && /\b(dem|der|einem|einer|mit|bei|von|zu|zum|zur|aus|nach|seit)\b/i.test(s) && gr.size < 3) gr.add("dativ");
    if (tl === "de" && /\b(den|einen|keinen|meinen|deinen|für|durch|ohne|gegen)\b/i.test(s) && gr.size < 3) gr.add("akkusativ");
    if (tl === "de" && /\b\w+er\s+als\b/i.test(s)) gr.add("komparativ");
    if (tl === "en" && /\b\w+er\s+than\b/i.test(s)) gr.add("compare");
    if (tl === "en" && /^there(\s+(is|are)|['’]s)/i.test(s)) gr.add("thereis");
    if (!gr.size) gr.add(tl === "de" ? "praesens" : "presentsimple");
    return { facts, gr: [...gr].slice(0, 4) };
  }
  /* объяснения по найденным признакам (ru / uk) */
  const q = x => `«${x}»`;
  function why(a, tl) {
    const R = { ru: [], uk: [] }, add = (ru, uk) => { if (R.ru.length < 4) { R.ru.push(ru); R.uk.push(uk) } };
    for (const f of a.facts || []) {
      const [k, x, y, z] = f;
      if (k === "v2") {
        add(`Спрягаемый глагол ${q(x)} — на 2-м месте: так в каждом немецком повествовательном предложении.`, `Відмінюване дієслово ${q(x)} — на 2-му місці: так у кожному німецькому розповідному реченні.`);
        if (z && z !== "S" && z !== "W") add(`В начале стоит ${q(y)}, а не подлежащее, — поэтому подлежащее идёт сразу после глагола (инверсия).`, `На початку стоїть ${q(y)}, а не підмет, — тому підмет іде одразу після дієслова (інверсія).`);
        if (z === "W") add(`Вопросительное слово ${q(y)} — первое, глагол — второй.`, `Питальне слово ${q(y)} — перше, дієслово — друге.`);
      }
      if (k === "q1") add(`Вопрос без вопросительного слова: глагол ${q(x)} — на 1-м месте.`, `Питання без питального слова: дієслово ${q(x)} — на 1-му місці.`);
      if (k === "imp") add(`Повелительное наклонение (просьба, указание): глагол ${q(x)} — первый.`, `Наказовий спосіб (прохання, вказівка): дієслово ${q(x)} — перше.`);
      const p2 = z ? ["первым", "першим"] : ["на 2-м месте", "на 2-му місці"];
      if (k === "modal") add(`Модальный глагол ${q(x)} — ${p2[0]}, а инфинитив ${q(y)} — в самом конце. Это «рамка».`, `Модальне дієслово ${q(x)} — ${p2[1]}, а інфінітив ${q(y)} — у самому кінці. Це «рамка».`);
      if (k === "perf") add(`Прошедшее время: ${q(x)} — ${p2[0]}, причастие ${q(y)} — в конце (рамка).`, `Минулий час: ${q(x)} — ${p2[1]}, дієприкметник ${q(y)} — у кінці (рамка).`);
      if (k === "sep") add(`Отделяемая приставка ${q(y)} уходит в самый конец: ${q(x + " … " + y)}.`, `Відокремлюваний префікс ${q(y)} іде в самий кінець: ${q(x + " … " + y)}.`);
      if (k === "fut") add(`Будущее время: ${q(x)} — ${p2[0]}, инфинитив ${q(y)} — в конце.`, `Майбутній час: ${q(x)} — ${p2[1]}, інфінітив ${q(y)} — у кінці.`);
      if (k === "konj2") add(`«Бы»: ${q(x)} — ${p2[0]}, инфинитив ${q(y)} — в конце.`, `«Би»: ${q(x)} — ${p2[1]}, інфінітив ${q(y)} — у кінці.`);
      if (k === "pass") add(`Пассив: ${q(x)} — ${p2[0]}, причастие ${q(y)} — в конце.`, `Пасив: ${q(x)} — ${p2[1]}, дієприкметник ${q(y)} — у кінці.`);
      if (k === "zu") add(`Конструкция с «zu»: ${q(y)} стоит в конце.`, `Конструкція з «zu»: ${q(y)} стоїть у кінці.`);
      if (k === "sub") add(`После ${q(x)} начинается придаточное: глагол ${q(y)} уходит в его конец.`, `Після ${q(x)} починається підрядне речення: дієслово ${q(y)} іде в його кінець.`);
      if (k === "nicht") add(`«nicht» стоит перед тем, что отрицает, или в конце — перед второй частью глагола.`, `«nicht» стоїть перед тим, що заперечує, або в кінці — перед другою частиною дієслова.`);
      if (k === "svo") add(`Обычный порядок: кто → глагол ${q(x)} → что / где / когда.`, `Звичайний порядок: хто → дієслово ${q(x)} → що / де / коли.`);
      if (k === "eq") add(`В вопросе вспомогательный глагол ${q(x)} стоит перед подлежащим${y ? `, основной глагол ${q(y)} — после него` : ""}.`, `У питанні допоміжне дієслово ${q(x)} стоїть перед підметом${y ? `, основне дієслово ${q(y)} — після нього` : ""}.`);
      if (k === "esub") add(`${q(x)} начинает вторую часть предложения; порядок в ней обычный: кто → глагол.`, `${q(x)} починає другу частину речення; порядок у ній звичайний: хто → дієслово.`);
    }
    const mf = (a.ch || []).filter(c => !c.c && "TCML".includes(c.r));
    if (tl === "de" && new Set(mf.map(c => c.r)).size >= 2) add("Обстоятельства идут по правилу «когда — почему — как — где» (TeKaMoLo).", "Обставини йдуть за правилом «коли — чому — як — де» (TeKaMoLo).");
    return R;
  }
  /* порядок слов (why) + объяснения по темам Грамматики (kerngr.js): 2–3 строки о порядке, дальше — темы; всего до 6 */
  function whyAll(a, tl) {
    const R = why(a, tl), G = a.gwhy; if (!G) return R;
    const out = { ru: [], uk: [] }, nW = Math.max(2, 6 - G.ru.length);
    for (const l of ["ru", "uk"]) { const seen = new Set(); out[l] = [...R[l].slice(0, Math.min(nW, 3)), ...G[l]].filter(x => !seen.has(x) && seen.add(x)).slice(0, 6) }
    return out;
  }
  /* варианты по правилам: перестановка (инверсия) и вопрос «да/нет» */
  function ruleVars(a, tl) {
    const ch = a.ch.filter(c => c.r !== "P"), end = (a.s.trim().match(/[.!?]$/) || ["."])[0];
    if (ch.some(c => c.c) || ch.some(c => c.r === "K") || end !== ".") return [];
    const vi = ch.findIndex(c => c.r === "V"); if (vi < 1) return [];
    const low = c => (c.r === "S" && /^(Ich|Du|Er|Sie|Es|Wir|Ihr|Man|I)$/.test(c.t)) ? (c.t === "I" || c.t === "Sie" ? c.t : c.t.toLowerCase()) : (tl === "en" && c.t !== "I" ? c.t[0].toLowerCase() + c.t.slice(1) : c.t);
    const cap = x => x[0].toUpperCase() + x.slice(1), out = [];
    if (tl === "de") {
      const mv = ch.findIndex((c, i) => i > vi && (c.r === "T" || c.r === "L")), pre = ch.slice(0, vi);
      if (mv > 0 && pre.length === 1) { const rest = ch.filter((c, i) => i > vi && i !== mv); out.push({ k: "other", s: cap([ch[mv].t, ch[vi].t, low(pre[0]), ...rest.map(c => c.t)].join(" ")) + "." }) }
      if (pre.length === 1 && pre[0].r === "S") out.push({ k: "other", s: cap([ch[vi].t, low(pre[0]), ...ch.slice(vi + 1).map(c => c.t)].join(" ")) + "?" });
    } else {
      const pre = ch.slice(0, vi), v = ch[vi];
      if (pre.length === 1 && W.en.aux.test(v.t)) out.push({ k: "other", s: cap([v.t, low(pre[0]), ...ch.slice(vi + 1).map(c => c.t)].join(" ")) + "?" });
    }
    return out.slice(0, 2);
  }
  /* перевод из памяти переводов Sprich-Kern (tm.js, шаг 6, HANDOFF 32): данные — отдельный сайт SX_TM (тома + запросы Range) */
  let tmP = null;
  const tmGet = () => tmP || (tmP = script("tm.js?v=2", "sdTM"));
  const TMB = () => window.SX_TM || "https://sprichdeutsch2027.github.io/tm/";
  let tmEnv = null, ruP = null;
  /* 23.12: переводчику — словари пакетами (site.js pkLoad); warm(tl) заранее и параллельно тянет всё, что нужно переводу: скрипты, веса разбора, пакеты */
  const moP = (tl, f) => X.pkLoad("mo-" + tl, f, () => X.moLoad(tl, f)), ruGet = () => ruP || (ruP = script("ruuk.js?v=1", "sdRuUk"));
  const pkUk = () => { ruGet(); ["mo-ru", "mo-uk", "ruuk"].forEach(X.pkGet) };
  function ktWarm(tl) { tmGet(); ktGet(); if (X.morph) X.morph().catch(() => { }); ["mo-" + tl, "kt-" + tl, "mo-ru"].forEach(X.pkGet); if (L() === "uk") pkUk();
    return kernGet().then(P => P && P.load && P.loader ? P.load(tl, P.loader) : null).catch(() => null) }
  /* слова предложения: формы (f…) все сразу, потом их леммы (l…) — переводчик найдёт их уже загруженными */
  const trWarm = (text, tl) => [...new Set((text.match(/[A-Za-zÄÖÜäöüßÀ-ÿ'’-]+/g) || []).map(w => w.toLowerCase().replace(/’/g, "'")))].forEach(async w => {
    const d = await X.trGet(tl, "f" + (trH(w) % 1024).toString(16).padStart(3, "0")), v = d && Object.prototype.hasOwnProperty.call(d, w) ? d[w] : null; if (v !== null) [].concat(v).forEach(i => i >= 0 && X.trGet(tl, "l" + (i >> 9))) });
  async function tmenv() {
    if (tmEnv) return tmEnv;
    const M = X.morph ? await X.morph().catch(() => null) : null;
    tmEnv = { M, mload: X.moLoad, tr: (w, tl, s) => X.trLook(w, tl, s),
      load: (tl, f) => fetch(TMB() + (tl ? tl + "/" : "") + f + ".json").then(r => r.ok ? r.json() : null).catch(() => null),
      bin: async (tl, f, a, b) => { const h = a === undefined ? {} : { headers: { Range: `bytes=${a}-${b - 1}` } };
        const r = await fetch(TMB() + tl + "/" + f, h).catch(() => null); if (!r || !r.ok) return null;
        const buf = await r.arrayBuffer(); return r.status === 200 && a !== undefined && buf.byteLength > b - a ? buf.slice(a, b) : buf } };
    // украинский, которого нет в памяти, — из русского по правилам (ruuk.js, Sprich-Kern шаг 6б)
    tmEnv.ruuk = async ru => { pkUk(); const K = await ruGet(); if (!K || !M) return null;
      const r = await K.translate(ru, { M, load: moP, dload: f => X.pkLoad("ruuk", f, () => getJ("words/data/ruuk/" + f + ".json")) }); return r && r.uk };
    if (typeof DecompressionStream === "undefined") tmEnv.off = true;
    return tmEnv;
  }
  window.siteRuUk = async ru => { const e = await tmenv().catch(() => null); return e && e.ruuk ? e.ruuk(ru).catch(() => null) : null };      // 22.12: ❄ Розморозка — украинский примера из живого русского перевода
  const tmC = {};
  async function tmtr(text, tl) {
    const k = tl + "|" + text; if (k in tmC) return tmC[k];
    return tmC[k] = (async () => { const TM = await tmGet(); if (!TM) return null; const env = await tmenv(); if (env.off) return null;
      const r = await TM.translate(text, tl, env, [L()], { exact: true }).catch(() => null); return r && r[L()] ? { x: r[L()], how: r.how } : null })();
  }
  /* перевод по правилам Sprich-Kern (kerntr.js, шаг 7, HANDOFF 38): разбор parse.js → русский порядок, падежи, время → формы morph.js;
     слова — tr2 + выбор по корпусам (words/data/kerntr), имена — из памяти переводов; украинский — ruuk.js */
  let ktP = null; const ktGet = () => ktP || (ktP = script("kerntr.js?v=4", "sdKernTr"));
  const ktC = {};
  async function kttr(text, tl) {
    const k = L() + "|" + tl + "|" + text; if (k in ktC) return ktC[k];
    if (String(text).split(/\s+/).filter(w => /\p{L}/u.test(w)).length > 8) return ktC[k] = null;
    ktWarm(tl); trWarm(text, tl);
    return ktC[k] = (async () => { const [P, K] = await Promise.all([kernGet(), ktGet()]); if (!P || !K) return null;
      const M = X.morph ? await X.morph().catch(() => null) : null; if (!M || !X.moLoad) return null;
      const TM = await tmGet().catch(() => null), te = TM ? await tmenv().catch(() => null) : null;
      const env = { P, M, load: moP, tload: (t, f) => X.trGet(t, f), kload: (t, f) => X.pkLoad("kt-" + t, f, () => getJ("words/data/kerntr/" + t + "/" + f + ".json")),
        name: TM && te && !te.off ? (t, w) => TM.name(te, t, w) : null };
      if (L() === "uk" && te && te.ruuk) env.ruuk = te.ruuk;
      // ручная проверка (HANDOFF 41–43): до 5 слов — 80–87 % верных, 6–8 слов — 75 % (сессия 4, dev seed 97); длиннее — ниже; показываем до 8 слов и без незнакомых слов
      const r = await K.translate(text, tl, env).catch(() => null); if (!r || !r.ru || r.unk.length) return null;
      const x = L() === "uk" ? r.uk : r.ru; return x ? { x } : null })();
  }
  /* перевод для «Структуры» и «Варіантів»: переводчик браузера (Chrome), где его нет (Firefox, Safari, телефоны) — точное совпадение
     из памяти переводов (ручная проверка 03.12: верно ≈ 70 %), затем перевод по правилам Sprich-Kern */
  async function anytr(text, tl) {
    const tt = t(), b = await btr(text, tl); if (b) return `${b} · ${tt.trBy}`;
    const m = await tmtr(text, tl);
    if (m) return `${m.x} · ${m.how === "near" ? tt.trTMn : m.how === "parts" ? tt.trTMp : tt.trTM}`;
    const k = await kttr(text, tl).catch(() => null);
    return k ? `${k.x} · ${tt.trKT}` : "";
  }
  /* перевод: встроенный переводчик Chrome (Translator API), если есть */
  let trP = {};
  async function btr(text, tl) {
    const to = L();
    try { if (!("Translator" in self)) return "";
      const key = tl + to, o = { sourceLanguage: tl, targetLanguage: to }, cap = (p, ms) => Promise.race([Promise.resolve(p).catch(() => null), new Promise(x => setTimeout(x, ms, null))]);
      /* 23.12: языкового пакета ещё нет — качаем в фоне (Chrome разрешает только по нажатию), а этот перевод делает движок сайта; Chrome молчит — тоже не ждём */
      if (!trP[key]) { trP[key] = { at: Date.now(), t: null }; const me = trP[key]; me.p = (async () => { const av = await Translator.availability(o); if (av === "unavailable") return null; me.need = av !== "available"; if (me.need && !(navigator.userActivation && navigator.userActivation.isActive)) { delete trP[key]; return null } return me.t = await Translator.create(o) })().catch(() => { if (trP[key] === me) delete trP[key]; return null }) }
      const S = trP[key], tr = S.t || (S.need || Date.now() - S.at > 2500 ? null : await cap(S.p, 2500)); if (!tr) return ""; return await cap(tr.translate(text), 6000) || "" } catch (e) { return "" }
  }

  /* ---------- панель ---------- */
  const bar = document.createElement("div"); bar.className = "sxb"; bar.hidden = true; bar.setAttribute("role", "toolbar");
  const pan = document.createElement("div"); pan.className = "sxp"; pan.hidden = true; pan.setAttribute("role", "dialog"); pan.setAttribute("data-nobk", "");
  document.body.appendChild(bar); document.body.appendChild(pan);
  let cur = null;     // {s, tl, rect}
  function sentenceAround(sel) {      // выделение → целое предложение (или несколько коротких, если выделили больше)
    const rg = sel.getRangeAt(0), raw = String(sel).replace(/\s+/g, " ").trim();
    let el = rg.commonAncestorContainer; if (el.nodeType === 3) el = el.parentElement;
    while (el && el !== document.body && getComputedStyle(el).display === "inline") el = el.parentElement;
    const txt = ((el && el.innerText) || "").replace(/\s+/g, " ");
    const parts = txt.split(/(?<=[.!?…])\s+(?=[A-ZÄÖÜ„"«(¿¡])/);
    const head = raw.slice(0, 40), hit = parts.find(p => p.includes(head)) || parts.find(p => head.includes(p.slice(0, 20))) || raw;
    let s = (hit.length > raw.length * .6 || raw.length < 6 ? hit : raw).replace(/^[^A-Za-zÄÖÜäöüß„"«(¿¡]+/, "").replace(/^[a-e][.)]\s*/, "").trim();
    if (s.length > 260) s = raw;
    return s;
  }
  function showBar(rect) {
    const tt = t(), test = isTest();
    /* 22.12 (просьба преподавателя): выделили два слова и больше — вопрос «Додати в Кошик?»; «Так» → выражения из выделенного (bkx.js) */
    const ru = X.lang() === "ru"; bar.classList.add("q2"); if (cur && cur.tl === "de") setTimeout(bkWarm, 60);
    bar.innerHTML = `<div class="sxb-q"><span>🧺 ${ru ? "Добавить в Корзинку?" : "Додати в Кошик?"}</span><button data-sx="bk" class="yes">${ru ? "Да" : "Так"}</button><button data-sx="no">${ru ? "Нет" : "Ні"}</button></div><button data-sx="st">🧩 ${tt.st}</button>${test ? "" : `<button data-sx="va">🔀 ${tt.va}</button>`}<button data-sx="tr">💪 ${tt.tr}</button>`;
    bar.hidden = false; bar.style.visibility = "hidden";
    const touch = matchMedia("(pointer:coarse)").matches, w = bar.offsetWidth, h = bar.offsetHeight;
    let x = Math.max(8, Math.min(innerWidth - w - 8, rect.left + rect.width / 2 - w / 2)), y = touch ? rect.bottom + 12 : rect.top - h - 10;
    if (y < 70) y = rect.bottom + 10; if (y + h > innerHeight - 8) y = Math.max(70, rect.top - h - 10);
    bar.style.left = x + "px"; bar.style.top = y + "px"; bar.style.visibility = "";
    bar.querySelectorAll("[data-sx]").forEach(b => b.onmousedown = e => e.preventDefault());
    bar.querySelectorAll("[data-sx]").forEach(b => b.onclick = () => b.dataset.sx === "no" ? hideBar() : b.dataset.sx === "bk" ? bkAsk() : open(b.dataset.sx));
  }
  let warm = 0;
  function bkWarm() { if (warm || !window.siteBkxLoad) return; warm = 1; window.siteBkxLoad(); ktWarm(cur && cur.tl || "de") }      // 22.12: словари переводчика грузим, пока человек читает вопрос
  function bkAsk() { const c = cur; hideBar(); if (!c || !window.siteBkxLoad) return; window.siteBkxLoad().then(B => { if (B) B.phrases({ raw: c.raw, s: c.s, tl: c.tl }) }) }
  const hideBar = () => { bar.hidden = true };
  function onSel() {
    if (!pan.hidden) return;
    if (window.siteInMeetCall && window.siteInMeetCall()) return hideBar();       // во время звонка Sprich Meet выделение — мелок (meet.js)
    const sel = getSelection(); if (!sel || sel.isCollapsed || !sel.rangeCount) return hideBar();
    const raw = String(sel).trim(), words = raw.match(/[A-Za-zÄÖÜäöüß']+/g) || [];
    if (words.length < 2 || (raw.match(CYR) || []).length > raw.length * .3) return hideBar();
    let n = sel.anchorNode; n = n && (n.nodeType === 3 ? n.parentElement : n);
    if (!n || n.closest("input,textarea,select,[contenteditable],.sitebar,.sguide,.sbk,.stt,.srm,.sask,.sacc,.snp,.sxp,.sxb,.sbq,.sfig")) return hideBar();
    const s = sentenceAround(sel); if (!LAT.test(s) || (s.match(CYR) || []).length > 3) return hideBar();
    const r = sel.getRangeAt(0).getBoundingClientRect(); if (!r.width && !r.height) return hideBar();
    cur = { s, raw, tl: X.pageTL(s), rect: r }; showBar(r);
  }
  let selT = null;
  document.addEventListener("selectionchange", () => { clearTimeout(selT); selT = setTimeout(onSel, matchMedia("(pointer:coarse)").matches ? 450 : 220) });
  document.addEventListener("mousedown", e => { if (!bar.contains(e.target)) hideBar() }, true);
  addEventListener("scroll", () => { if (!bar.hidden) hideBar() }, { passive: true });
  addEventListener("keydown", e => { if (e.key === "Escape") { if (!pan.hidden) close(); hideBar() } });

  let A = null, tab = "st";
  async function open(which) {
    hideBar(); tab = which; nextA = null; const { s, tl } = cur; const tt = t();
    pan.hidden = false; pan.innerHTML = `<div class="sxp-in"><p class="sxp-s" lang="${tl}">${esc(s)}</p><p class="sxp-load">…</p></div>`; place();
    A = await ready(s, tl);
    if (A && A.x) { pan.innerHTML = `<div class="sxp-in">${head(s, tl)}<p class="sxp-note">${A.x === "err" ? tt.err : tt.frag}</p></div>`; bindHead(); return }
    let ask = false;
    if (!A) { A = (await sxKern(s, tl).catch(() => null)) || await sxRules(s, tl); A.why = whyAll(A, tl); A.var = ruleVars(A, tl); ask = !!X.api(); A.wait = ask }
    A.tl = tl; draw();
    if (A.kern) moreVars(A, s, tl);
    if (!ask) return;
    const mine = A, R = await fromApi(s, tl);          // разбор по правилам виден сразу, ответ сервера заменяет его
    if (A !== mine) return;
    mine.wait = false;
    if (R && mine.kern) { R.ch = mine.ch; R.kern = 1; if (mine.gwhy) { R.gr = mine.gr; R.why = mine.why } }   // блоки, темы и объяснения — свои (сервер в разборе ошибается чаще), остальное — от сервера
    if (R) { R.tl = tl; R.s = R.s || s; R.kvDone = mine.kvDone; if (mine.kv) mergeVars(R, mine.kv); if (tab === "tr" && !pan.hidden) { nextA = R; return } A = R }
    if (!pan.hidden) draw();
  }
  let nextA = null;
  /* свои варианты (kernvar.js): для разобранного Sprich-Kern — вместо вариантов по правилам; к эталону — добавляем после его вариантов */
  function mergeVars(T, kv) {
    T.kv = kv; const base = (T.var || []).filter(v => !v.op), add = (a, b) => a.concat(b.filter(v => !a.some(x => x.s === v.s)));
    if (T.api) T.var = (kv.length >= 2 ? add(kv, base) : add(base, kv)).slice(0, 6);      // ответ сервера: свои варианты первыми
    else if (T.kern || T.rule) T.var = kv.slice(0, 5);                                    // вместо вариантов по правилам
    else T.var = add(base, kv).slice(0, 6);                                               // эталон: его варианты (с переводом), потом свои
  }
  function moreVars(A0, s, tl) {
    if (A0.kvDone || isTest()) return; A0.kvDone = 1;
    kernVars(s, tl, A0._a).then(kv => {
      if (!kv || !kv.length) return; mergeVars(A0, kv);
      if (A && A !== A0 && A.s === A0.s && !A.kv) { A.kvDone = 1; mergeVars(A, kv) }   // ответ сервера пришёл раньше
      if (A && A.s === A0.s && tab === "va" && !pan.hidden) draw();
    }).catch(() => { });
  }
  function place() {
    const narrow = innerWidth < 640; pan.classList.toggle("sheet", narrow);
    if (narrow) { pan.style.left = pan.style.top = ""; return }
    const r = cur.rect, w = Math.min(600, innerWidth - 24); pan.style.width = w + "px";
    const x = Math.max(12, Math.min(innerWidth - w - 12, r.left + r.width / 2 - w / 2)); let y = r.bottom + 12;
    if (y + 360 > innerHeight) y = Math.max(76, r.top - 12 - Math.min(innerHeight * .7, 520));
    pan.style.left = x + "px"; pan.style.top = y + "px";
  }
  function head(s, tl) {
    const tt = t();
    return `<div class="sxp-h"><button class="sxp-say" data-say title="${tt.say}" aria-label="${tt.say}">🔊</button><p class="sxp-s" lang="${tl}">${esc(s)}</p>
      <button class="sxp-x" data-x title="${tt.close}" aria-label="${tt.close}">✕</button></div>`;
  }
  function bindHead() {
    const x = pan.querySelector("[data-x]"); if (x) x.onclick = close;
    const sy = pan.querySelector("[data-say]"); if (sy) sy.onclick = () => X.speakW(cur.s, cur.tl);
  }
  function close() { pan.hidden = true; pan.innerHTML = ""; A = null; nextA = null }
  const RC = { K: "#7357F6", W: "#C2367F", S: "#0B8FD0", V: "#DC3F5B", E: "#DC3F5B", O: "#0E9F78", T: "#B87500", C: "#8A5A00", M: "#E8641B", L: "#0F8B8D", N: "#1C2238", B: "#7357F6", X: "#636A82", P: "#636A82" };
  async function draw() {
    const tt = t(), tl = A.tl, l1 = L(), test = isTest();
    const tabs = `<div class="sxp-tabs">${[["st", "🧩 " + tt.st], ...(test ? [] : [["va", "🔀 " + tt.va]]), ["tr", "💪 " + tt.tr]].map(([k, n]) => `<button class="${tab === k ? "on" : ""}" data-tab="${k}">${n}</button>`).join("")}</div>`;
    let body = "";
    if (tab === "st") {
      let n = 0;
      const blocks = (A.ch || []).filter(c => c.r !== "P").map((c, i, arr) => { const main = !c.c; if (c.r === "K") n = 0; else if (main) n++;
        const openSub = c.c && (!arr[i - 1] || !arr[i - 1].c), closeSub = c.c && (!arr[i + 1] || !arr[i + 1].c);
        return `${openSub ? `<span class="sxc-sub"><small>${tt.sub}</small>` : ""}<span class="sxc" style="--c:${RC[c.r] || "#636A82"}"><b lang="${tl}">${esc(c.t)}</b><small>${tt.r[c.r] || ""}${main && c.r === "V" ? ` · ${tt.pos(n)}` : ""}</small></span>${closeSub ? "</span>" : ""}` }).join("");
      const tr = A.tr && A.tr[l1];
      body = `<div class="sxc-row">${blocks}</div>
        ${test ? `<p class="sxp-note small">${tt.test}</p>` : tr ? `<p class="sxp-tr">${esc(tr)}</p>` : `<p class="sxp-tr dim" data-btr></p>`}
        <ul class="sxp-why">${((A.why && A.why[l1]) || []).map(w => `<li>${esc(w)}</li>`).join("")}</ul>
        ${A.gr && A.gr.length ? `<p class="sxp-gr">${tt.gram} ${A.gr.map(g => `<a href="${BASE}words/#/gram/${g}" target="_blank" rel="noopener">${esc(gramTitle(g, tl))}</a>`).join("")}</p>` : ""}
        ${A.lv ? `<span class="sxp-lv">${tt.lv} ${A.lv}</span>` : ""}${A.wait ? `<p class="sxp-note small sxp-wait">${tt.wait}</p>` : A.api ? `<p class="sxp-note small">${tt.api}</p>` : A.kern ? `<p class="sxp-note small">${tt.kern}</p>` : A.rule ? `<p class="sxp-note small">${tt.auto}</p>` : ""}`;
    }
    if (tab === "va") {
      if (!A.kvDone && !A.x) moreVars(A, A.s || cur.s, tl);
      const V = A.var || [];
      const vl = v => v.op && tt.op[v.op] ? (v.op === "perf" && tl === "en" ? "Present Perfect" : v.op === "fut" && tl === "en" ? "Future (will)" : tt.op[v.op]) : tt[v.k] || tt.other;
      body = V.length ? `<ul class="sxp-var">${V.map((v, i) => `<li><span class="sxv-k ${v.k}">${esc(vl(v))}</span><button class="sxp-say" data-vs="${i}" title="${tt.say}">🔊</button><b lang="${tl}">${esc(v.s)}</b>${v[l1] ? `<small>${esc(v[l1])}</small>` : `<small class="dim" data-vtr="${i}"></small>`}${v.why && v.why[l1] && v.why[l1][0] ? `<small class="sxv-w">${esc(v.why[l1][0])}</small>` : ""}</li>`).join("")}</ul>${V.some(v => v.op) ? `<p class="sxp-note small">${tt.kv}</p>` : ""}` : `<p class="sxp-note">${tt.noVar}</p>`;
    }
    if (tab === "tr") body = `<div class="sxt" id="sxt"></div>`;
    pan.innerHTML = `<div class="sxp-in">${head(A.s, tl)}${tabs}<div class="sxp-b">${body}</div>${X.api() && tab !== "tr" ? `<p class="sxp-flag"><button data-flag>${tt.flag}</button></p>` : ""}</div>`;
    bindHead(); place();
    const fl = pan.querySelector("[data-flag]");
    if (fl) fl.onclick = () => { const note = prompt(tt.flagQ, ""); if (note === null) return;
      fetch(X.api(), { method: "POST", headers: { "Content-Type": "text/plain" }, body: JSON.stringify({ type: "flag", s: A.s, tl, part: tab, note, src: location.pathname + location.hash }) }).catch(() => { });
      fl.parentNode.textContent = tt.flagOk };
    pan.querySelectorAll("[data-tab]").forEach(b => b.onclick = () => { tab = b.dataset.tab; if (nextA) { A = nextA; nextA = null } draw() });
    pan.querySelectorAll("[data-vs]").forEach(b => b.onclick = () => X.speakW(A.var[+b.dataset.vs].s, tl));
    if (tab === "st" && pan.querySelector("[data-btr]")) anytr(A.s, tl).then(x => { const e = pan.querySelector("[data-btr]"); if (e) e.textContent = x || tt.noTr });
    if (tab === "va") pan.querySelectorAll("[data-vtr]").forEach(e => anytr(A.var[+e.dataset.vtr].s, tl).then(x => { e.textContent = x || "" }));
    if (tab === "tr") train();
  }
  /* ---------- темы и задания банка Грамматики ---------- */
  let G = {};
  const gram = tl => G[tl] || (G[tl] = fetch(BASE + `words/data/gram/${tl}.json`).then(r => r.ok ? r.json() : []).catch(() => []));
  const GT = {}; gram("de").then(d => d.forEach(x => GT["de" + x.id] = x.t)); gram("en").then(d => d.forEach(x => GT["en" + x.id] = x.t));
  const gramTitle = (id, tl) => GT[tl + id] || id;
  const plain = s => String(s || "").replace(/\{([^|}]*)\|\|([^}]*)\}/g, (m, ru, uk) => L() === "ru" ? ru : uk);

  /* ---------- 💪 тренировка ---------- */
  /* «Обери правильну форму»: слово речення → пропуск + начальная форма в скобках, неверные варианты — другие формы того же слова (morph.js) */
  async function formQs(tl) {
    if (!X.morph) return [];
    const M = await X.morph(); if (!M) return [];
    const toks = (A.s.match(/[A-Za-zÄÖÜäöüß]+/g) || []).filter((w, i) => w.length > 2 && !(tl === "de" && /^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|eines|und|oder|aber|nicht|ich|du|er|sie|es|wir|ihr|mit|von|für|auf|aus|bei|nach|zu|im|am|um)$/i.test(w)) && !(tl === "en" && /^(the|and|but|not|you|she|they|with|for|from|that|this)$/i.test(w)));
    const out = [], used = new Set();
    for (const w of shuf(toks)) {
      if (out.length >= 2) break; if (used.has(w.toLowerCase())) continue;
      const r = await X.trLook(w, tl, A.s).catch(() => null); if (r && r.name) continue;
      const hint = r && r.lem && !r.part ? r.lem.replace(/^(der|die|das|to) /i, "") : "";
      const an = (await M.analyze(tl, w, X.moLoad, hint).catch(() => [])).find(x => x.cells.length && x.pos !== (tl === "de" && /^[a-zäöüß]/.test(w) && !/^[A-ZÄÖÜ]/.test(w) ? "N" : "-"));
      if (!an) continue;
      const lw = w.toLowerCase(), sep = an.sep || "", cut = v => { v = String(v || ""); return sep && v.startsWith(sep) && !lw.startsWith(sep) ? v.slice(sep.length) : v.replace(new RegExp(" " + sep + "$"), "") };
      const fam = an.cells[0].split(".").slice(0, an.pos === "V" ? 2 : an.pos === "A" ? 1 : 0).join(".");   // глагол — то же время, другие лица; прил. — та же степень
      const pool = [...new Set(Object.entries(an.para.c).filter(([k, v]) => typeof v === "string" && !/^(aux|inf|zu|pt1)$/.test(k) && !/\s/.test(cut(v)) && (tl === "en" || an.pos === "N" || k.startsWith(fam) || (an.pos === "A" && (k === "pred" || k === "cmp")))).map(([, v]) => cut(v)))]
        .filter(v => v && v.toLowerCase() !== lw);
      if (pool.length < 2) continue;
      const cap = x => /^[A-ZÄÖÜ]/.test(w) ? x[0].toUpperCase() + x.slice(1) : x;
      const o = shuf([w, ...shuf(pool).slice(0, 3).map(cap)]);
      const q = A.s.replace(new RegExp(`(^|[^A-Za-zÄÖÜäöüß])${w}(?![A-Za-zÄÖÜäöüß])`), `$1___`) + `  (${an.pos === "N" && tl === "de" ? an.para.c.nomS : an.l})`;
      used.add(lw); out.push({ k: "pick", title: t().form, q, o, a: o.indexOf(w), tr: A.tr && A.tr[L()] });
    }
    return out;
  }
  async function train() {
    const tt = t(), tl = A.tl, box = pan.querySelector("#sxt"); if (!box) return;
    const Q = [];
    const chs = (A.ch || []).filter(c => c.r !== "P"), endP = (A.s.trim().match(/[.!?]$/) || ["."])[0];
    if (chs.length >= 3 && chs.length <= 10) Q.push({ k: "order", title: tt.build, w: chs.map(c => c.t), a: chs.map(c => c.t).join(" ") + endP, tr: A.tr && A.tr[L()] });
    for (const q of await formQs(tl).catch(() => [])) Q.push(q);
    (A.ex || []).forEach(e => Q.push(e.t === "order" ? { k: "order", title: tt.build2, w: e.w, a: e.a, tr: e[L()] } : e.t === "gap" ? { k: "gap", title: tt.gap, q: e.q, a: e.a, tr: e[L()] } : { k: "pick", title: tt.pick, q: e.q, o: e.o, a: e.a, tr: e[L()] }));
    const data = await gram(tl);
    for (const id of (A.gr || []).slice(0, 2)) {
      const tp = data.find(x => x.id === id); if (!tp) continue;
      const g = shuf(tp.drill.filter(d => d[0] === "g")).slice(0, 2), o = shuf(tp.drill.filter(d => d[0] === "o")).slice(0, 1), e = shuf(tp.drill.filter(d => d[0] === "e")).slice(0, 1), qz = shuf(tp.quiz || []).slice(0, 1);
      g.forEach(d => Q.push({ k: "gap", title: tt.gap, q: plain(d[1]), a: d[2].split("/")[0], alts: d[2].split("/"), hint: d[3] && d[3] !== "—" ? d[3] : "", gid: id }));
      qz.forEach(d => Q.push({ k: "pick", title: tt.pick, q: plain(d[0]), o: d[1].map(plain), a: d[2], tr: L() === "ru" ? d[3] : d[4], gid: id }));
      o.forEach(d => { const words = d[2].replace(/[.!?]+$/, "").split(/\s+/); Q.push({ k: "order", title: tt.ord, pre: d[1], w: words, a: d[1] + " " + d[2], gid: id }) });
      e.forEach(d => Q.push({ k: "err", title: tt.err2, q: plain(d[1]), bad: d[2], fix: d[3], gid: id }));
    }
    let i = 0, firstOk = 0;
    const done = () => { const g = (A.gr || [])[0];
      box.innerHTML = `<p class="sxt-done">🎉 ${tt.done(firstOk)} / ${Q.length}</p><div class="sxt-nav"><button data-again>${tt.again}</button>${g ? `<a class="go" href="${BASE}words/#/gram/${g}/test" target="_blank" rel="noopener">${tt.more}</a>` : ""}</div>`;
      box.querySelector("[data-again]").onclick = () => train() };
    const show = () => {
      if (i >= Q.length) return done();
      const x = Q[i]; let tries = 0;
      const dots = `<div class="sxt-dots">${Q.map((_, j) => `<i class="${j < i ? "on" : j === i ? "cur" : ""}"></i>`).join("")}</div>`;
      const fin = (ok, right) => { const fb = box.querySelector(".sxt-fb"); fb.className = "sxt-fb " + (ok ? "good" : "bad");
        fb.innerHTML = ok ? pick(tt.ok) + (x.tr ? ` <span>${esc(x.tr)}</span>` : "") : `${tt.bad} <b lang="${tl}">${esc(right)}</b>${x.tr ? ` <span>${esc(x.tr)}</span>` : ""}`;
        if (ok && tries === 0) firstOk++;
        box.querySelectorAll(".sxt-o button,.sxt-in input,[data-chk],.sxt-w button").forEach(b => b.disabled = true);
        const nx = box.querySelector("[data-next]"); nx.hidden = false; nx.focus() };
      if (x.k === "order") {
        const pool = shuf(x.w.map((w, j) => ({ w, j }))); let got = [];
        if (pool.every((p, j) => p.j === j) && pool.length > 1) pool.reverse();
        box.innerHTML = `${dots}<p class="sxt-t">${x.title}</p>${x.tr ? `<p class="sxt-h">${esc(x.tr)}</p>` : ""}<div class="sxt-line" lang="${tl}">${x.pre ? `<span class="pre">${esc(x.pre)}</span>` : ""}<span class="sxt-got"></span></div>
          <div class="sxt-w" lang="${tl}">${pool.map((p, k) => `<button data-k="${k}">${esc(p.w)}</button>`).join("")}</div><p class="sxt-fb"></p>
          <div class="sxt-nav"><button data-undo>${tt.undo}</button><button class="go" data-next hidden>${tt.next}</button></div>`;
        const redraw = () => { box.querySelector(".sxt-got").innerHTML = got.map(k => `<span>${esc(pool[k].w)}</span>`).join(" ");
          box.querySelectorAll(".sxt-w button").forEach(b => b.classList.toggle("used", got.includes(+b.dataset.k))) };
        const norm = s => s.toLowerCase().replace(/[.,!?;:„“"«»]/g, "").replace(/\s+/g, " ").trim();
        box.querySelectorAll(".sxt-w button").forEach(b => b.onclick = () => { const k = +b.dataset.k; if (got.includes(k)) return; got.push(k); redraw();
          if (got.length === pool.length) { const say = (x.pre ? x.pre + " " : "") + got.map(k => pool[k].w).join(" "); const ok = norm(say) === norm(x.a);
            if (!ok) { tries++; if (tries < 2) { const fb = box.querySelector(".sxt-fb"); fb.className = "sxt-fb bad"; fb.textContent = "↶ " + (L() === "ru" ? "Почти — попробуй ещё раз" : "Майже — спробуй ще раз"); setTimeout(() => { got = []; redraw(); fb.textContent = "" }, 900); return } }
            fin(ok, x.a); if (ok) X.speakW(x.a, tl) } });
        box.querySelector("[data-undo]").onclick = () => { got.pop(); redraw() };
      }
      if (x.k === "gap") {
        box.innerHTML = `${dots}<p class="sxt-t">${x.title}</p><p class="sxt-q" lang="${tl}">${esc(x.q).replace(/___/g, "<u>___</u>")}</p>${x.hint ? `<p class="sxt-h">(${esc(x.hint)})</p>` : ""}
          <div class="sxt-in"><input lang="${tl}" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="${/…/.test(x.a) ? "… …" : ""}"><button class="go" data-chk>${tt.check}</button></div>
          ${tl === "de" ? `<div class="sxt-k">${["ä", "ö", "ü", "ß"].map(c => `<button data-c="${c}">${c}</button>`).join("")}</div>` : ""}<p class="sxt-fb"></p><div class="sxt-nav"><button class="go" data-next hidden>${tt.next}</button></div>`;
        const inp = box.querySelector("input"); setTimeout(() => inp.focus(), 30);
        const nz = s => s.toLowerCase().replace(/[…]/g, " ").replace(/[.,!?]/g, "").replace(/\s+/g, " ").trim();
        const chk = () => { if (!inp.value.trim()) return; const ok = (x.alts || [x.a]).some(a => nz(a) === nz(inp.value)); if (!ok && tries === 0) { tries++; inp.classList.add("bad"); setTimeout(() => inp.classList.remove("bad"), 700); return } fin(ok, x.a) };
        box.querySelector("[data-chk]").onclick = chk; inp.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); const nx = box.querySelector("[data-next]"); if (nx.hidden) chk(); else nx.click() } };
        box.querySelectorAll("[data-c]").forEach(b => b.onclick = () => { inp.value += b.dataset.c; inp.focus() });
      }
      if (x.k === "pick") {
        box.innerHTML = `${dots}<p class="sxt-t">${x.title}</p><p class="sxt-q" lang="${tl}">${esc(x.q).replace(/___/g, "<u>___</u>")}</p><div class="sxt-o" lang="${tl}">${x.o.map((o, k) => `<button data-o="${k}">${esc(o)}</button>`).join("")}</div>
          <p class="sxt-fb"></p><div class="sxt-nav"><button class="go" data-next hidden>${tt.next}</button></div>`;
        box.querySelectorAll("[data-o]").forEach(b => b.onclick = () => { const k = +b.dataset.o, ok = k === x.a; b.classList.add(ok ? "good" : "bad"); box.querySelector(`[data-o="${x.a}"]`).classList.add("good"); fin(ok, x.o[x.a]) });
      }
      if (x.k === "err") {
        const ws = x.q.split(/\s+/);
        box.innerHTML = `${dots}<p class="sxt-t">${x.title}</p><div class="sxt-o row" lang="${tl}">${ws.map((w, k) => `<button data-w="${k}">${esc(w)}</button>`).join("")}</div><p class="sxt-fb"></p><div class="sxt-nav"><button class="go" data-next hidden>${tt.next}</button></div>`;
        const clean = w => w.replace(/^[.,!?;:„“"«»()]+|[.,!?;:„“"«»()]+$/g, "");
        box.querySelectorAll("[data-w]").forEach(b => b.onclick = () => { const ok = clean(b.textContent) === x.bad; b.classList.add(ok ? "good" : "bad");
          box.querySelectorAll("[data-w]").forEach(c => { if (clean(c.textContent) === x.bad) c.classList.add("good") });
          fin(ok, x.fix ? `${x.bad} → ${x.fix}` : `${x.bad} → —`) });
      }
      box.querySelector("[data-next]").onclick = () => { i++; show() };
    };
    if (!Q.length) { box.innerHTML = `<p class="sxp-note">—</p>`; return }
    show();
  }
  addEventListener("resize", () => { if (!pan.hidden && cur) place() });
  /* перевод фразы или предложения для Блокнота (site.js, 3.12): готовый разбор сайта → переводчик браузера → память переводов (точное совпадение)
     → свой языковой сервер (разбор с переводом). Ответ: {x, how: "sx" | "br" | "tm" | "api"} или null */
  window.sxWarm = tl => ktWarm(tl === "en" ? "en" : "de");
  window.sxTranslate = async (text, tl) => {
    const s = String(text || "").trim(); if (!s) return null; const l = L();
    const r = await ready(s, tl).catch(() => null) || await ready(s.replace(/[.!?]*$/, "."), tl).catch(() => null); if (r && r.tr && r.tr[l]) return { x: r.tr[l], how: "sx" };
    /* переводчик Chrome отвечает сразу или молчит до 2,5 с — словари сайта начинаем грузить, не дожидаясь его */
    const go = () => { if (s.split(/\s+/).length <= 8) { ktWarm(tl); trWarm(s, tl) } }, wt = setTimeout(go, 250), b = await btr(s, tl); clearTimeout(wt); if (b) return { x: b, how: "br" };
    go();
    const m = await tmtr(s, tl); if (m) return { x: m.x, how: "tm" };
    const kt = await kttr(/[.!?]$/.test(s) ? s : s + ".", tl).catch(() => null); if (kt && s.split(/\s+/).length >= 2) return { x: kt.x, how: "kt" };
    if (s.split(/\s+/).length >= 2) { const o = await fromApi(/[.!?]$/.test(s) ? s : s + (/^(wer|was|wo|wann|wie|warum|welche|who|what|where|when|why|how|which|do|does|did|is|are|can)\b/i.test(s) ? "?" : "."), tl).catch(() => null);
      if (o && o.tr && o.tr[l]) return { x: o.tr[l], how: "api" } }
    return null;
  };
  window.sxOpenFor = (s, tl, rect, which) => { cur = { s, tl, rect: rect || { left: innerWidth / 2, top: 120, bottom: 140, width: 0 } }; open(which || "st") };
  onSel();
})();
