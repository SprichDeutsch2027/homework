/* Sprich-Kern · морфология DE/EN (шаг 1 плана «свой языковой движок»); RU/UK — раздел «РУССКИЙ И УКРАИНСКИЙ» ниже (HANDOFF, раздел 26).
   Правила склонения и спряжения + маленькие записи для каждого слова (что неправильное).
   В браузере — window.sdMorph, в Node — require("./morph.js").
   Записи: words/data/mo/<de|en>/m<00..ff>.json, ключ — лемма в нижнем регистре (trH % 256), значение — массив записей:
     DE  ["N", род m|f|n, род.п. ед., мн.ч., {клетка: форма}]          — коды форм: «сколько букв убрать с конца» + «что дописать», "-" — нет формы
         ["V", приставка, p1, p2, p3, прет., конъюнктив II, повел., прич. II, вспом. h|s|hs, {клетка: форма}]
         ["A", сравн., превосх., основа для окончаний, {клетка: форма}]
     EN  ["N", мн.ч.] ["V", -s, past, pp, -ing] ["A", сравн., превосх.]   — пусто: по правилам
   Клетки: сущ. nomS genS datS accS nomP genP datP accP; глагол pres|past . indicative|subjunctive-i|subjunctive-ii . fs ss ts fp sp tp,
   imp.s imp.p pt1 pt2 zu; прил. pos|com|sup . strong|weak|mixed . nom|gen|dat|acc . m|f|n|pl, pred (краткая), cmp, sup. */
(function (root) {
  "use strict";
  const M = {};
  // ---------- коды «убрать k букв, дописать s» ----------
  M.code = (a, b) => { if (b == null) return "-"; let i = 0; while (i < a.length && i < b.length && a[i] === b[i]) i++; const k = a.length - i; return (k ? k : "") + b.slice(i) || "0" };
  M.ppCode = (base, pp) => pp.startsWith("ge") && !base.startsWith("ge") ? "g" + M.code(base, pp.slice(2)) : M.code(base, pp);
  M.ppDecode = (base, c) => c[0] === "g" && /^g(\d|[^a-zäöüß])/.test(c) || c === "g0" ? "ge" + M.decode(base, c.slice(1)) : M.decode(base, c);
  M.decode = (a, c) => { if (c == null || c === "") return null; if (c === "-") return null; if (c === "0") return a; const m = /^(\d*)(.*)$/.exec(c); const k = m[1] ? +m[1] : 0; return a.slice(0, a.length - k) + m[2] };

  // ================= НЕМЕЦКИЙ =================
  const CELLS_N = ["nomS", "genS", "datS", "accS", "nomP", "genP", "datP", "accP"];
  M.CELLS_N = CELLS_N;
  /* существительное: род, род.п. ед., им.п. мн. → 8 форм */
  M.deNoun = (l, g, gen, pl) => {
    const c = { nomS: l, genS: gen || l, datS: l, accS: l };
    const weak = g === "m" && gen && /e?n$/.test(gen) && !/s$/.test(gen) && gen !== l;   // n-Deklination: der Junge, des Jungen
    if (weak) { c.datS = gen; c.accS = gen }
    if (g === "m" && /ns$/.test(gen || "") && gen.length > l.length) { c.datS = gen.slice(0, -1); c.accS = gen.slice(0, -1) }   // der Name, des Namens, dem Namen
    if (pl) { c.nomP = pl; c.genP = pl; c.accP = pl; c.datP = /(e|er|el)$/.test(pl) ? pl + "n" : pl }
    return c;
  };
  /* догадка для незнакомого существительного (нет в словаре) */
  M.deGuessNoun = l => {
    const L = l.toLowerCase(); let g = "m", pl;
    if (/(ung|heit|keit|schaft|ion|tät|ik|ie|ei|ur|enz|anz)$/.test(L)) g = "f";
    else if (/(chen|lein|ment|um|tum|nis)$/.test(L)) g = "n";
    else if (/e$/.test(L)) g = "f";
    if (/(ung|heit|keit|schaft|ion|tät|ik|ur|enz|anz|ei)$/.test(L)) pl = l + "en";
    else if (/(ie|e)$/.test(L)) pl = l + "n";
    else if (/(chen|lein|er|el)$/.test(L)) pl = l;
    else if (/nis$/.test(L)) pl = l + "se";
    else if (/(um)$/.test(L)) pl = l.slice(0, -2) + "en";
    else if (/[aiouy]$/.test(L)) pl = l + "s";
    else pl = l + "e";
    const gen = g === "f" ? l : /(s|ß|x|z)$/.test(L) ? l + "es" : l + "s";
    return { g, gen, pl, guess: 1 };
  };

  const stemOf = inf => /en$/.test(inf) ? inf.slice(0, -2) : /n$/.test(inf) ? inf.slice(0, -1) : inf;
  const needE = st => /[dt]$/.test(st) || (/[mn]$/.test(st) && /[^aeiouäöüylrmnh]$|ch$/.test(st.slice(0, -1)) && !/(lm|rm|ln|rn|mm|nn|hm|hn)$/.test(st) || /chn$|chm$|ffn$|gn$|tm$|dm$|dn$|tn$|pn$/.test(st) && !/(lm|rm|ln|rn)$/.test(st));
  const sib = st => /(s|ß|z|x)$/.test(st);
  M.deSplit = (inf, p3) => {        // «fängt an» → приставка an
    const t = (p3 || "").trim().split(/\s+/);
    if (t.length > 1) { const sep = t.slice(1).join(""); if (inf.startsWith(sep) && inf.length > sep.length + 2) return sep }
    return "";
  };
  /* глагол: инфинитив + основные формы → таблица (без приставки в главном предложении; формы как в придаточном: anfängt) */
  M.deVerb = (inf, P) => {
    P = P || {}; const sep = P.sep || "", base = sep ? inf.slice(sep.length) : inf, st = stemOf(base);
    const cut = f => f ? f.trim().split(/\s+/)[0] : f;
    const eln = /eln$/.test(base), ern = /ern$/.test(base);
    const weak = { p1: eln ? st.slice(0, -2) + "le" : st + "e", p2: st + (needE(st) ? "est" : sib(st) ? "t" : "st"), p3: st + (needE(st) ? "et" : "t"),
      prt: st + (needE(st) ? "ete" : "te") };
    const p1 = cut(P.p1) || weak.p1, p2 = cut(P.p2) || weak.p2, p3 = cut(P.p3) || weak.p3, prt = cut(P.prt) || weak.prt;
    const k2 = cut(P.k2) || prt, sein = base === "sein";
    const T = {};
    const pre = x => sep + x;
    const ihr = sein ? "seid" : st + (needE(st) && !eln && !ern ? "et" : "t");
    const pres = [p1, p2, p3, base === "sein" ? "sind" : base, ihr, base === "sein" ? "sind" : base];
    const k1 = sein ? ["sei", "seiest", "sei", "seien", "seiet", "seien"] : eln || ern ? [st + "e", st + "st", st + "e", base, st + "t", base] : [st + "e", st + "est", st + "e", base, st + "et", base];
    const prtE = /e$/.test(prt), prtD = /[dt]$/.test(prt) && !prtE;
    const past = [prt, prt + (prtE ? "st" : sib(prt) || prtD ? "est" : "st"), prt, prt + (prtE ? "n" : "en"), prt + (prtE ? "t" : prtD ? "et" : "t"), prt + (prtE ? "n" : "en")];
    const k2E = /e$/.test(k2);
    const kon2 = [k2, k2 + (k2E ? "st" : "est"), k2, k2 + (k2E ? "n" : "en"), k2 + (k2E ? "t" : "et"), k2 + (k2E ? "n" : "en")];
    const PN = ["fs", "ss", "ts", "fp", "sp", "tp"];
    PN.forEach((pn, i) => { T["pres.indicative." + pn] = pre(pres[i]); T["pres.subjunctive-i." + pn] = pre(k1[i]); T["past.indicative." + pn] = pre(past[i]); T["past.subjunctive-ii." + pn] = pre(kon2[i]) });
    T["imp.s"] = (cut(P.imp) || (/(e|ss)$/.test(p2.slice(0, -2)) ? st : /i/.test(p3) && !/i/.test(st) && /[^e]$/.test(st) ? p3.replace(/e?t$/, "") : needE(st) ? st + "e" : st)) + (sep ? " " + sep : "");
    T["imp.p"] = ihr + (sep ? " " + sep : "");
    T.pt1 = inf + "d"; T.pt2 = P.pp || (sep + (/^(be|ge|er|ver|zer|ent|emp|miss)/.test(base) || /ieren$/.test(base) ? "" : "ge") + st + (needE(st) ? "et" : "t"));
    T.zu = sep + "zu" + base;
    T.inf = inf; T.aux = P.aux || "h";
    return T;
  };
  /* прилагательное: положит., сравн., превосх. → все окончания */
  const ADJ_END = {
    strong: { nom: ["er", "e", "es", "e"], gen: ["en", "er", "en", "er"], dat: ["em", "er", "em", "en"], acc: ["en", "e", "es", "e"] },
    weak: { nom: ["e", "e", "e", "en"], gen: ["en", "en", "en", "en"], dat: ["en", "en", "en", "en"], acc: ["en", "e", "e", "en"] },
    mixed: { nom: ["er", "e", "es", "en"], gen: ["en", "en", "en", "en"], dat: ["en", "en", "en", "en"], acc: ["en", "e", "es", "en"] } };
  M.deAttr = pos => pos === "hoch" ? "hoh" : /[^e]el$/.test(pos) ? pos.slice(0, -2) + "l" : /(au|eu|äu)er$/.test(pos) ? pos.slice(0, -2) + "r" : /e$/.test(pos) ? pos.slice(0, -1) : pos;
  M.deAdj = (pos, cmp, sup, att) => {
    const T = { pred: pos }; const stems = { pos: att || M.deAttr(pos) };
    if (cmp) { stems.com = cmp; T.cmp = cmp }
    if (sup) { stems.sup = sup.replace(/^am\s+/, "").replace(/en$/, ""); T.sup = sup }
    for (const d in stems) for (const dc in ADJ_END) for (const c in ADJ_END[dc]) ["m", "f", "n", "pl"].forEach((gn, i) => { const e = ADJ_END[dc][c][i]; T[`${d}.${dc}.${c}.${gn}`] = stems[d] + (/e$/.test(stems[d]) ? e.replace(/^e/, "") : e) });
    return T;
  };
  M.deGuessAdj = pos => ({ cmp: M.deAttr(pos) + "er", sup: "am " + pos + (/(d|t|s|ß|x|z|sch)$/.test(pos) && !/(end|isch)$/.test(pos) ? "esten" : "sten") });
  M.deGuessVerb = inf => ({});

  // ================= АНГЛИЙСКИЙ =================
  const V = "aeiou";
  const cvc = w => /[^aeiou][aeiou][^aeiouwxy]$/.test(w) && !/[aeiou]{2}[^aeiou]$/.test(w);
  const short1 = w => (w.match(/[aeiouy]+/g) || []).length === 1;
  M.enPlural = w => /(s|x|z|ch|sh)$/.test(w) ? w + "es" : /[^aeiou]y$/.test(w) ? w.slice(0, -1) + "ies" : w + "s";
  M.en3 = w => /(s|x|z|ch|sh|o)$/.test(w) && !/oo$/.test(w) ? w + "es" : /[^aeiou]y$/.test(w) ? w.slice(0, -1) + "ies" : w + "s";
  M.enEd = w => /e$/.test(w) ? w + "d" : /[^aeiou]y$/.test(w) ? w.slice(0, -1) + "ied" : cvc(w) && short1(w) ? w + w.slice(-1) + "ed" : /c$/.test(w) && short1(w) ? w + "ked" : w + "ed";
  M.enIng = w => /ie$/.test(w) ? w.slice(0, -2) + "ying" : /[^aeiouy]e$/.test(w) && !/(ee|ye|oe)$/.test(w) && w.length > 2 ? w.slice(0, -1) + "ing" : cvc(w) && short1(w) ? w + w.slice(-1) + "ing" : w + "ing";
  M.enCmp = w => { const syl = (w.match(/[aeiouy]+/g) || []).length;
    if (syl === 1 || (syl === 2 && /y$/.test(w)) || /(er|ow|le)$/.test(w) && syl === 2) {
      const b = /e$/.test(w) ? w.slice(0, -1) : /[^aeiou]y$/.test(w) ? w.slice(0, -1) + "i" : cvc(w) && syl === 1 ? w + w.slice(-1) : w;
      return [b + (/e$/.test(w) ? "er" : "er"), b + "est"] }
    return ["more " + w, "most " + w] };
  M.enNoun = (w, r) => ({ sg: w, pl: r && r[1] !== undefined ? M.decode(w, r[1]) : M.enPlural(w) });
  M.enVerb = (w, r) => { r = r || []; const be = w === "be";
    const T = { inf: w, s: r[1] ? M.decode(w, r[1]) : M.en3(w), past: r[2] ? M.decode(w, r[2]) : M.enEd(w), ing: r[4] ? M.decode(w, r[4]) : M.enIng(w) };
    T.pp = r[3] ? M.decode(w, r[3]) : r[2] ? T.past : M.enEd(w);
    if (be) Object.assign(T, { s: "is", past: "was", pp: "been", ing: "being", am: "am", are: "are", were: "were" });
    return T };
  M.enAdj = (w, r) => { const d = M.enCmp(w); return { pos: w, cmp: r && r[1] ? M.decode(w, r[1]) : d[0], sup: r && r[2] ? M.decode(w, r[2]) : d[1] } };

  // ================= ПАРАДИГМА ПО ЗАПИСИ =================
  /* модель окончаний (обучена на словаре: tools/mo_build.js): для незнакомого слова и для пустых полей записи.
     S[часть речи] = {окончание слова: [поле1, поле2, …]} — берётся самое длинное совпавшее окончание. */
  M.model = { de: null, en: null };
  M.predict = (tl, pos, l) => {
    const S = M.model[tl] && M.model[tl][pos]; if (!S) return null; const L = l.toLowerCase();
    for (let n = Math.min(7, L.length); n >= 0; n--) { const v = S[L.slice(L.length - n)]; if (v) return v }
    return null;
  };
  const ov = (T, o) => { if (o) for (const k in o) T[k] = o[k]; return T };
  const pick = (r, i, pr, j) => r && r[i] != null && r[i] !== "" ? r[i] : pr ? pr[j] : null;
  M.expand = (tl, l, r) => {
    if (tl === "en") {
      if (r[0] === "N") return { pos: "N", c: M.enNoun(l, r) };
      if (r[0] === "V") return { pos: "V", c: M.enVerb(l, r) };
      if (r[0] === "A") return { pos: "A", c: M.enAdj(l, r) };
      return null;
    }
    if (r[0] === "N") {
      l = l[0].toUpperCase() + l.slice(1); const pr = M.predict("de", "N", l) || ["m", "s", "e"];
      const g = pick(r, 1, pr, 0), gc = pick(r, 2, pr, 1), pc = pick(r, 3, pr, 2);
      const c = M.deNoun(l, g, M.decode(l, gc), pc === "-" ? null : M.decode(l, pc));
      return { pos: "N", l, g, c: ov(c, r[4]), guess: !r.length || r.guess };
    }
    if (r[0] === "V") {
      const sep = r[1] || "", base = l.slice(sep.length), pr = M.predict("de", "V", base) || [];
      const d = (i, j) => { const c = pick(r, i, pr, j); return c ? M.decode(base, c) : null };
      const P = { sep, p1: d(2, -1), p2: d(3, 0), p3: d(4, 1), prt: d(5, 2), k2: d(6, 3), imp: d(7, -1), pp: null, aux: pick(r, 9, pr, 5) || "h" };
      const ppc = pick(r, 8, pr, 4); if (ppc) P.pp = sep + M.ppDecode(base, ppc);
      return { pos: "V", l, sep, aux: P.aux, c: ov(M.deVerb(l, P), r[10]) };
    }
    if (r[0] === "A") {
      const pr = M.predict("de", "A", l) || ["er", "st"];
      const cc = pick(r, 1, pr, 0), sc = pick(r, 2, pr, 1);
      const c = M.deAdj(l, cc === "-" ? null : M.decode(l, cc), sc === "-" ? null : "am " + M.decode(l, sc) + "en", r[3] ? M.decode(l, r[3]) : null);
      return { pos: "A", l, c: ov(c, r[4]) };
    }
    return null;
  };
  M.guess = (tl, l, pos) => M.expand(tl, l, Object.assign([pos], { guess: 1 }));

  // ================= АНАЛИЗ =================
  // какие клетки парадигмы совпадают с формой (без учёта регистра у немецких сущ. в начале предложения)
  M.match = (para, form) => {
    const f = form.toLowerCase(), out = [], sep = para.sep || "";
    for (const k in para.c) { if (k === "aux") continue; let v = para.c[k]; if (typeof v !== "string") continue; v = v.toLowerCase();
      if (v === f) { out.push(k); continue }
      if (sep && /^(pres|past|imp)/.test(k)) { const w = v.startsWith(sep) ? v.slice(sep.length) : v.endsWith(" " + sep) ? v.slice(0, -sep.length - 1) : null; if (w === f) out.push(k) } }
    return out;
  };
  /* разбор формы: [{l, pos, g?, sep?, cells:[…]}]; load(tl, "m3f") → объект корзины (Promise); hint — лемма из словаря перевода */
  M.shard = k => "m" + (M.trH(k) % 256).toString(16).padStart(2, "0");
  M.trH = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0 } return h };
  M.records = async (tl, lemma, load) => { const k = lemma.toLowerCase(), d = await load(tl, M.shard(k)); return d && Object.prototype.hasOwnProperty.call(d, k) ? d[k] : null };
  M.irrShard = f => "i" + (M.trH(f) % 64).toString(16).padStart(2, "0");
  M.analyze = async (tl, form, load, hint) => {
    const lf = form.toLowerCase(), irrD = await load(tl, M.irrShard(lf)), irr = irrD && Object.prototype.hasOwnProperty.call(irrD, lf) ? irrD[lf].split(" ") : [];
    const cands = [...new Set([...irr, ...(hint ? [hint.toLowerCase()] : []), ...(tl === "en" ? M.enCands(form) : M.deCands(form))])], out = [];
    for (const k of cands) { const R = await M.records(tl, k, load); if (!R) continue;
      for (const r of R) { const P = M.expand(tl, k, r); if (!P) continue; const cells = M.match(P, form);
        if (cells.length || k === (hint || "").toLowerCase()) out.push({ l: P.l || k, pos: P.pos, g: P.g, sep: P.sep, aux: P.aux, cells, para: P }) } }
    // сначала то, что совпало по форме; существительное — если слово с большой буквы
    const cap = /^[A-ZÄÖÜ]/.test(form);
    const ir = x => irr.includes(x.l.toLowerCase()) ? 1 : 0;
    const hi = x => hint && x.l.toLowerCase() === hint.toLowerCase() ? 1 : 0;      // лемма из словаря перевода знает контекст (fängt … an → anfangen)
    out.sort((a, b) => (b.cells.length > 0) - (a.cells.length > 0) || hi(b) - hi(a) || ir(b) - ir(a) || (tl === "de" ? ((b.pos === "N") === cap) - ((a.pos === "N") === cap) : 0));
    return out;
  };
  // кандидаты-леммы для формы, если словаря перевода под рукой нет (отрезаем окончания)
  M.deCands = w => {
    const l = w.toLowerCase(), c = new Set([l]);
    const add = x => { if (x && x.length > 1) c.add(x) };
    for (const e of ["e", "en", "n", "s", "es", "er", "ern", "em", "st", "t", "et", "te", "ten", "test", "tet", "tes", "ste", "sten", "ster", "stem", "stes"]) if (l.endsWith(e)) { const s = l.slice(0, -e.length); add(s); add(s + "en"); add(s + "n"); add(s.replace(/[äöü](?=[^äöü]*$)/, m => ({ ä: "a", ö: "o", ü: "u" })[m])) }
    const pp = /^(.*?)ge(.+?)(e?t|en)$/.exec(l); if (pp) { add(pp[1] + pp[2] + "en"); add(pp[1] + pp[2] + "n") }
    if (/zu/.test(l)) add(l.replace(/^(.+?)zu(.+)$/, "$1$2"));
    return [...c];
  };
  M.enCands = w => {
    const l = w.toLowerCase(), c = new Set([l]); const add = x => { if (x && x.length > 1) c.add(x) };
    if (/ies$/.test(l)) add(l.slice(0, -3) + "y"); if (/es$/.test(l)) add(l.slice(0, -2)); if (/s$/.test(l)) add(l.slice(0, -1));
    if (/ied$/.test(l)) add(l.slice(0, -3) + "y"); if (/ed$/.test(l)) { add(l.slice(0, -2)); add(l.slice(0, -1)); if (/(.)\1ed$/.test(l)) add(l.slice(0, -3)) }
    if (/ing$/.test(l)) { add(l.slice(0, -3)); add(l.slice(0, -3) + "e"); if (/(.)\1ing$/.test(l)) add(l.slice(0, -4)); if (/ying$/.test(l)) add(l.slice(0, -4) + "ie") }
    if (/ier$|iest$/.test(l)) add(l.replace(/i(er|est)$/, "y")); if (/er$/.test(l)) { add(l.slice(0, -2)); add(l.slice(0, -1)) } if (/est$/.test(l)) { add(l.slice(0, -3)); add(l.slice(0, -2)) }
    return [...c];
  };

  // ================= РУССКИЙ И УКРАИНСКИЙ (этап 1: формы для согласования в переводе и объяснениях) =================
  /* Данные words/data/mo/<ru|uk>/ (tools/mo_slav.py, словари OpenCorpora и VESUM через pymorphy3):
       meta.json — теги OpenCorpora, приставки парадигм (по-, наи- / най-…), окончания;
       s000..s1ff.json — основа → номер парадигмы × 20 + частотность (zipf × 2) (или [это число, основа с ё]);
       p00..p3f.json — парадигма → клетки [окончание, тег, приставка]; клетка 0 — начальная форма; guess.json — догадка по концу слова.
     Форма = приставка + основа + окончание. Разбор: отрезаем каждое возможное окончание и ищем основу. */
  M.skN = s => s.toLowerCase().replace(/ё/g, "е").replace(/[’ʼ‘`´]/g, "'");
  const skC = {};
  M.skMeta = (tl, load) => skC[tl] || (skC[tl] = Promise.resolve(load(tl, "meta")).then(m => { if (m) { m.uk = tl === "uk"; m.sufSet = new Set(m.suf.split("|")); m.G = m.tags.map(t => new Set(t.split(/[ ,]/))) } return m }));
  const hex = (n, w) => n.toString(16).padStart(w, "0");
  M.skPara = async (tl, pid, load, meta) => { const sh = await load(tl, "p" + hex(pid % (meta.np || 64), 2)); return sh && sh[pid] };
  M.skStems = async (tl, key, load, meta) => {
    const sh = await load(tl, "s" + hex(M.trH(key) % (meta.ns || 512), 3)); if (!sh || !Object.prototype.hasOwnProperty.call(sh, key)) return [];
    let v = sh[key];                // число · [число, основа с ё] · список из таких
    if (!Array.isArray(v) || typeof v[1] === "string") v = [v];
    return v.map(r => Array.isArray(r) ? { pid: Math.floor(r[0] / 20), z: r[0] % 20 / 2, stem: r[1] } : { pid: Math.floor(r / 20), z: r % 20 / 2, stem: key });
  };
  const skCell = (meta, para, stem, i) => { const c = para[i]; return (meta.pre[c[2] || 0] || "") + stem + c[0] };
  // тег клетки; в украинском словаре у инфинитива бывает потерян признак infn (бути: «VERB,impf rv_datv») — клетка 0 глагола всегда инфинитив
  //  и единственное число не пишется (рік: «masc,gent») — дописываем sing, если у формы есть падеж, лицо или род, но нет plur
  const UKSG = /(nomn|gent|datv|accs|ablt|loct|voct|1per|2per|3per|masc|femn|neut)/;
  const skTag = (meta, para, i) => { const t = para[i][1]; if (!meta.uk) return [meta.tags[t], meta.G[t]];
    let tag = meta.tags[t], add = [];
    if (i === 0 && /^VERB/.test(tag) && !meta.G[t].has("infn")) add.push("infn");
    if (i === 0 && /^(NOUN|ADJF|NPRO|NUMR)/.test(tag) && !["nomn", "gent", "datv", "accs", "ablt", "loct", "voct"].some(c => meta.G[t].has(c))) add.push("nomn");   // начальная форма — им. п. (в данных без падежа)
    if (!meta.G[t].has("plur") && !meta.G[t].has("infn") && UKSG.test(tag) && !/Pltm/.test(tag)) add.push("sing");
    return add.length ? [tag + "," + add.join(","), new Set([...meta.G[t], ...add])] : [tag, meta.G[t]] };
  const skMk = (meta, para, rec, i, extra) => { const [tag, gr] = skTag(meta, para, i), l = skCell(meta, para, rec.stem, 0);
    return Object.assign({ l, f: skCell(meta, para, rec.stem, i), tag, pos: tag.split(/[ ,]/)[0], gr, z: rec.z, pid: rec.pid, i, stem: rec.stem }, extra || {}) };
  /* словарный разбор (без правил и догадки) */
  M.skDict = async (tl, form, load) => {
    const meta = await M.skMeta(tl, load); if (!meta) return [];
    const f = M.skN(form), out = [];
    for (let pi = 0; pi < meta.pre.length; pi++) { const pre = meta.pre[pi]; if (pi && !f.startsWith(pre)) continue; const body = f.slice(pre.length);
      for (let k = 0; k <= Math.min(meta.maxs, body.length); k++) { const suf = body.slice(body.length - k); if (!meta.sufSet.has(suf)) continue;
        for (const rec of await M.skStems(tl, body.slice(0, body.length - k), load, meta)) { const para = await M.skPara(tl, rec.pid, load, meta); if (!para) continue;
          for (let i = 0; i < para.length; i++) if ((para[i][2] || 0) === pi && M.skN(para[i][0]) === suf) out.push(skMk(meta, para, rec, i)) } } }
    return out;
  };
  /* украинские деепричастия — по правилу от глагола (в словаре они отдельными словами): читають → читаючи, продав → продавши, умився → умившись */
  const ukGrnd = async (f, load) => {
    const m = /^(.+?)(чи|ши)(сь)?$/.exec(f); if (!m) return [];
    const refl = !!m[3], v = m[2] === "чи" ? m[1] + "ть" + (refl ? "ся" : "") : m[1] + (refl ? "ся" : "");
    const need = m[2] === "чи" ? ["plur", "3per"] : ["masc", "past"];
    return (await M.skDict("uk", v, load)).filter(a => a.pos === "VERB" && need.every(g => a.gr.has(g)) && (m[2] === "ши" || a.gr.has("pres") || a.gr.has("futr")))
      .map(a => Object.assign({}, a, { f, tag: "GRND," + (a.gr.has("perf") ? "perf" : "impf") + (m[2] === "чи" ? " pres" : " past"), pos: "GRND", gr: new Set(["GRND", a.gr.has("perf") ? "perf" : "impf", m[2] === "чи" ? "pres" : "past"]), rule: "grnd" }));
  };
  M.ukGerunds = forms => {          // формы глагола → его деепричастия
    const out = new Set();
    for (const x of forms) { const g = x.gr;
      if (g.has("VERB") && g.has("plur") && g.has("3per") && g.has("pres")) { const m = /^(.+)ть(ся)?$/.exec(x.f); if (m) out.add(m[1] + "чи" + (m[2] ? "сь" : "")) }
      if (g.has("VERB") && g.has("masc") && g.has("past")) { const m = /^(.+?)(ся)?$/.exec(x.f); out.add(m[1] + "ши" + (m[2] ? "сь" : "")) } }
    return [...out];
  };
  /* догадка для слова, которого нет в словаре: самый длинный известный конец формы → парадигма и клетка */
  M.skGuess = async (tl, form, load) => {
    const meta = await M.skMeta(tl, load), G = meta && await load(tl, "guess"); if (!G) return [];
    const f = M.skN(form);
    for (let L = Math.min(5, f.length - 1); L >= 2; L--) { const g = G[f.slice(-L)]; if (!g) continue;
      const para = await M.skPara(tl, g[0], load, meta); if (!para) continue; const c = para[g[1]], suf = M.skN(c[0]), pre = meta.pre[c[2] || 0] || "";
      if (!f.endsWith(suf) || !f.startsWith(pre) || f.length - suf.length - pre.length < 2) continue;
      return [skMk(meta, para, { pid: g[0], z: 0, stem: f.slice(pre.length, f.length - suf.length) }, g[1], { guess: g[2] })] }
    return [];
  };
  /* разбор формы: [{l начальная форма, f, tag, pos, gr (граммемы), z, guess?}] — сначала частые слова */
  M.skAnalyze = async (tl, form, load) => {
    const f = M.skN(form).trim(); if (!f) return [];
    let out = await M.skDict(tl, f, load);
    const meta = await M.skMeta(tl, load), ex = meta && meta.ext && Object.prototype.hasOwnProperty.call(meta.ext, f) ? meta.ext[f] : null;
    if (ex) for (const t of ex.split("|")) out.push({ l: f, f, tag: t, pos: t, gr: new Set([t]), z: 5, i: 0, ext: 1 });     // неизменяемые слова, которых нет в словаре (ще, вже, теж)
    if (tl === "uk" && /(чи|ши)(сь)?$/.test(f)) out = out.concat(await ukGrnd(f, load));
    if (!out.length && f.includes("-")) {       // кто-нибудь, будь-що — словарь знает многие; иначе разбираем последнюю часть
      const parts = f.split("-"), head = parts.slice(0, -1).join("-") + "-";
      out = (await M.skAnalyze(tl, parts[parts.length - 1], load)).map(a => Object.assign({}, a, { l: head + a.l, f: head + a.f, part: 1 }));
    }
    if (!out.length) out = await M.skGuess(tl, f, load);
    const yo = /ё/.test(form.toLowerCase());
    const seen = new Set();
    return out.filter(a => { const k = a.l + "|" + a.tag + "|" + a.f; if (seen.has(k)) return false; seen.add(k); return true })
      .sort((a, b) => (b.z - a.z) || ((yo && /ё/.test(b.f)) - (yo && /ё/.test(a.f))) || (a.i - b.i));
  };
  /* все формы слова: [{l, pos, tag (лексемы), forms:[{f, tag, gr}]}] */
  M.skLexeme = async (tl, lemma, load) => {
    const meta = await M.skMeta(tl, load); if (!meta) return [];
    const L = M.skN(lemma), out = [], seen = new Set();
    for (const a of await M.skDict(tl, L, load)) { if (a.i !== 0 || M.skN(a.l) !== L) continue; const key = a.pid + "|" + a.stem; if (seen.has(key)) continue; seen.add(key);
      const para = await M.skPara(tl, a.pid, load, meta);
      const forms = para.map((c, i) => { const [tag, gr] = skTag(meta, para, i); return { f: skCell(meta, para, a.stem, i), tag, gr, t0: meta.tags[c[1]] } });
      if (tl === "uk" && (a.pos === "INFN" || a.pos === "VERB")) for (const g of M.ukGerunds(forms)) forms.push({ f: g, tag: /чи(сь)?$/.test(g) ? "GRND pres" : "GRND past", gr: new Set(["GRND", /чи(сь)?$/.test(g) ? "pres" : "past"]) });
      out.push({ l: a.l, pos: a.pos, tag: a.tag, z: a.z, forms }) }
    return out.sort((a, b) => b.z - a.z);
  };
  /* обратно: начальная форма + признаки → форма. want — граммемы OpenCorpora («ablt plur», «femn past», «1per sing futr»)
     или объект {case: "ins", num: "pl", gen: "f", per: 1, tense: "past", pos: "NOUN"}. Возвращает самую обычную форму (без «V-…», устаревших, ошибочных) или null. */
  const SKW = { anim: { y: "anim", n: "inan", 1: "anim", 0: "inan" }, case: { nom: "nomn", gen: "gent", dat: "datv", acc: "accs", ins: "ablt", loc: "loct", voc: "voct" }, num: { sg: "sing", pl: "plur" }, gen: { m: "masc", f: "femn", n: "neut" },
    per: { 1: "1per", 2: "2per", 3: "3per" }, tense: { past: "past", pres: "pres", fut: "futr" } };
  M.skWant = w => typeof w === "string" ? w.split(/[ ,]+/).filter(Boolean) : Object.entries(w).filter(([k]) => k !== "pos").map(([k, v]) => (SKW[k] || {})[v] || v);
  const SKCAT = [["anim", "inan"], ["sing", "plur"], ["masc", "femn", "neut", "ms-f"]];
  M.skInflect = async (tl, lemma, want, load, all) => {
    const W = M.skWant(want), pos = typeof want === "object" && want.pos, alt = { gent: ["gen1"], loct: ["loc1"], accs: ["acc1"] };
    // признак есть у формы, или эта категория у формы вообще не различается (укр. ед. ч. не пишется; одушевлённость важна только в вин. п.)
    const has = (gr, g) => gr.has(g) || gr.has(g.toLowerCase()) || (alt[g] || []).some(x => gr.has(x)) || SKCAT.some(c => c.includes(g) && !c.some(x => gr.has(x)));
    const odd = t => /V-|Infr|Arch|Erro|Dist|Slng|Litr|Abbr|alt|Cmp2/.test(t);
    for (const lx of await M.skLexeme(tl, lemma, load)) { if (pos && lx.pos !== pos && !(pos === "VERB" && lx.pos === "INFN")) continue;
      let ok = lx.forms.filter(x => W.every(g => has(x.gr, g))); if (!ok.length) continue;
      // вин. п. м. р. у прилагательных: неодуш. = им. п., одуш. = род. п. (в украинских тегах одушевлённость потеряна)
      const an = W.includes("anim") ? "gent" : W.includes("inan") ? "nomn" : null;
      if (an && W.includes("accs") && new Set(ok.map(x => x.f)).size > 1) { const same = lx.forms.filter(x => x.gr.has(an) && [...x.gr].filter(g => /^(masc|femn|neut|plur|sing)$/.test(g)).every(g => ok[0].gr.has(g))).map(x => x.f);
        const k = ok.filter(x => same.includes(x.f)); if (k.length) ok = k }
      const fs = new Set(ok.map(x => x.f));
      const score = x => (odd(x.tag) ? -10 : 0) + (tl === "uk" ? (/сь$/.test(x.f) && fs.has(x.f.slice(0, -2) + "ся") ? -2 : 0)     // відбулася, не відбулась
        + (x.gr.has("infn") && /ть(ся|сь)?$/.test(x.f) ? -2 : 0)                                       // бути, не буть
        + (x.gr.has("loct") && /(ові|еві|єві)$/.test(x.f) ? -1 : 0)                                    // у році, не у рокові
        + (/м(ся|сь)?$/.test(x.f) && [...fs].some(y => y !== x.f && /мо(ся|сь)?$/.test(y)) ? -1 : 0) : 0);   // будемо, не будем
      ok.sort((a, b) => score(b) - score(a));
      return all ? [...new Set(ok.map(x => x.f))] : ok[0].f }
    return null;
  };
  /* подпись признаков на родном языке ученика: «твор. п., мн. ч.» / «оруд. в., мн.» */
  const SKL = {
    ru: { NOUN: "сущ.", ADJF: "прил.", ADJS: "кратк. прил.", COMP: "сравн. ст.", VERB: "глагол", INFN: "инфинитив", PRTF: "причастие", PRTS: "кратк. причастие", GRND: "деепричастие", NUMR: "числит.", ADVB: "нареч.", NPRO: "местоим.", PREP: "предлог", CONJ: "союз", PRCL: "частица",
      nomn: "им. п.", gent: "род. п.", gen1: "род. п.", gen2: "род. п. (2)", datv: "дат. п.", accs: "вин. п.", acc2: "вин. п. (2)", ablt: "твор. п.", loct: "предл. п.", loc1: "предл. п.", loc2: "местн. п.", voct: "зват.",
      sing: "ед. ч.", plur: "мн. ч.", masc: "м. р.", femn: "ж. р.", neut: "ср. р.", "1per": "1 л.", "2per": "2 л.", "3per": "3 л.", past: "прош.", pres: "наст.", futr: "буд.", impr: "повел.", perf: "сов. в.", impf: "несов. в.", pssv: "страд.", actv: "действ.", Supr: "превосх." },
    uk: { NOUN: "ім.", ADJF: "прикм.", ADJS: "коротк. прикм.", COMP: "вищ. ст.", VERB: "дієслово", INFN: "інфінітив", PRTF: "дієприкм.", PRTS: "коротк. дієприкм.", GRND: "дієприсл.", NUMR: "числ.", ADVB: "присл.", NPRO: "займ.", PREP: "прийм.", CONJ: "спол.", PRCL: "част.",
      nomn: "наз. в.", gent: "род. в.", gen1: "род. в.", gen2: "род. в. (2)", datv: "дав. в.", accs: "знах. в.", acc2: "знах. в. (2)", ablt: "оруд. в.", loct: "місц. в.", loc1: "місц. в.", loc2: "місц. в. (2)", voct: "клич. в.",
      sing: "одн.", plur: "мн.", masc: "ч. р.", femn: "ж. р.", neut: "с. р.", "1per": "1 ос.", "2per": "2 ос.", "3per": "3 ос.", past: "мин.", pres: "теп.", futr: "майб.", impr: "наказ.", perf: "док.", impf: "недок.", pssv: "пас.", actv: "акт.", Supr: "найвищ." } };
  M.skLabel = (tag, lang) => { const L = SKL[lang] || SKL.uk; return tag.split(/[ ,]/).map(g => L[g]).filter(Boolean).join(", ") };

  // ================= ПОДПИСИ ДЛЯ УЧЕНИКА =================
  const LBL = {
    uk: { nom: "Nom.", gen: "Gen.", dat: "Dat.", acc: "Akk.", S: "одн.", P: "мн.", m: "чол.", f: "жін.", n: "сер.", pl: "мн.",
      pres: "Präsens", past: "Präteritum", indicative: "", "subjunctive-i": "Konj. I", "subjunctive-ii": "Konj. II", fs: "ich", ss: "du", ts: "er/sie/es", fp: "wir", sp: "ihr", tp: "sie/Sie",
      imp: "наказовий", pt1: "Partizip I", pt2: "Partizip II", zu: "zu + Infinitiv", inf: "Infinitiv", strong: "без артикля", weak: "після der/die/das", mixed: "після ein/kein/mein",
      pos: "", com: "вищий ступінь", sup: "найвищий ступінь", pred: "коротка форма", cmp: "вищий ступінь", s: "he/she/it", ing: "-ing", pp: "Past Participle", plN: "множина", sg: "однина" },
    ru: { nom: "Nom.", gen: "Gen.", dat: "Dat.", acc: "Akk.", S: "ед.", P: "мн.", m: "муж.", f: "жен.", n: "ср.", pl: "мн.",
      pres: "Präsens", past: "Präteritum", indicative: "", "subjunctive-i": "Konj. I", "subjunctive-ii": "Konj. II", fs: "ich", ss: "du", ts: "er/sie/es", fp: "wir", sp: "ihr", tp: "sie/Sie",
      imp: "повелительное", pt1: "Partizip I", pt2: "Partizip II", zu: "zu + Infinitiv", inf: "Infinitiv", strong: "без артикля", weak: "после der/die/das", mixed: "после ein/kein/mein",
      pos: "", com: "сравнительная степень", sup: "превосходная степень", pred: "краткая форма", cmp: "сравнительная степень", s: "he/she/it", ing: "-ing", pp: "Past Participle", plN: "множественное", sg: "единственное" } };
  M.label = (tl, pos, cell, lang) => {
    const L = LBL[lang] || LBL.uk;
    if (tl === "en") return pos === "N" ? (cell === "pl" ? L.plN : L.sg) : pos === "V" ? ({ inf: "infinitive", s: "Present Simple (he/she/it)", past: "Past Simple", pp: "Past Participle (3-я форма)".replace("3-я", lang === "ru" ? "3-я" : "3-тя"), ing: "-ing (Continuous)" })[cell] || cell : L[cell] || cell;
    if (pos === "N") return `${L[cell.slice(0, 3)]} ${L[cell.slice(3)]}`;
    if (pos === "V") { if (/^(pres|past)\./.test(cell)) { const [t, m, p] = cell.split("."); return [L[p], L[t], L[m]].filter(Boolean).join(" · ") } if (/^imp/.test(cell)) return L.imp + (cell === "imp.s" ? " (du)" : " (ihr)"); return L[cell] || cell }
    if (pos === "A") { if (cell.includes(".")) { const [d, dc, c, g] = cell.split("."); return [L[d], L[c], L[g], L[dc]].filter(Boolean).join(" · ") } return L[cell] || cell }
    return cell;
  };
  M.ART = { m: "der", f: "die", n: "das" };

  if (typeof module !== "undefined" && module.exports) module.exports = M; else root.sdMorph = M;
})(typeof window !== "undefined" ? window : this);
