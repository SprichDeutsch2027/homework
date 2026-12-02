/* Sprich-Kern · морфология DE/EN (шаг 1 плана «свой языковой движок»).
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
