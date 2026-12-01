/* «Чтиво» · редактор: разбор частей речи, грамматика формы, безопасное упрощение (с согласованием), трудные конструкции,
   простые переделки предложений, орфография, читаемость, «было/стало», экспорт. Без ИИ — свои модели и словари:
   tag_*.json (перцептрон на Universal Dependencies), morph_*.json (Викисловарь / lemminflect), simp_*.json (WordNet, OpenThesaurus),
   spell/*.aff|dic (Hunspell, nspell). Сборка данных: tools/reader/{tagger,morph,simplify,levels}.py. Проверка: node tools/reader/test_edit.js */
const ED = { tag: {}, morph: {}, simp: {}, spell: {}, lex: {}, mwe: {} };
const edGet = async (k, url) => { if (!(url in ED[k])) ED[k][url] = fetch(url).then(r => r.ok ? r.json() : null).catch(() => null); return ED[k][url] };
const edTL = () => (typeof P !== "undefined" && P && P.tl) || "de";
const edLoad = tl => Promise.all([edGet("tag", `data/read/tag_${tl}.json`), edGet("morph", `data/read/morph_${tl}.json`), edGet("simp", `data/read/simp_${tl}.json`), edGet("lex", `data/read/lex_${tl}.json`)]);
const LT = "A-Za-zÄÖÜäöüßÀ-ÿ";
const isW = s => new RegExp(`[${LT}]`).test(s);

/* ---------- разбор частей речи (тот же набор признаков, что в tools/reader/tagger.py) ---------- */
function edShape(w) { return w.replace(/[A-ZÄÖÜ]/g, "X").replace(/[a-zäöüß]/g, "x").replace(/\d/g, "d").replace(/(.)\1{2,}/g, "$1$1") }
function edFeats(ws, i, p1, p2) {
  const w = ws[i], lw = w.toLowerCase(), n1 = i + 1 < ws.length ? ws[i + 1].toLowerCase() : "</s>", m1 = i ? ws[i - 1].toLowerCase() : "<s>", n2 = i + 2 < ws.length ? ws[i + 2].toLowerCase() : "</s>";
  return ["b", "w" + lw, "s3" + lw.slice(-3), "s2" + lw.slice(-2), "s4" + lw.slice(-4), "p1" + lw.slice(0, 1), "sh" + edShape(w).slice(0, 6),
    "c" + (/^[A-ZÄÖÜ]/.test(w) ? "1" : "0") + (i === 0 ? "1" : "0"), "t" + p1, "tt" + p2 + "|" + p1, "m" + m1, "ms" + m1.slice(-3), "n" + n1, "ns" + n1.slice(-3), "n2" + n2.slice(-3)];
}
function edTagSeq(model, ws) {
  if (!model.W) { model.W = {}; for (const k in model.w) model.W[k] = model.w[k].split(" ").map(x => { const [t, v] = x.split(":"); return [+t, +v] }) }
  const out = []; let p1 = "<s>", p2 = "<s>"; const nt = model.tags.length;
  for (let i = 0; i < ws.length; i++) {
    const sc = new Float64Array(nt);
    for (const f of edFeats(ws, i, p1, p2)) { const r = model.W[f]; if (r) for (const [t, v] of r) sc[t] += v }
    let b = 0; for (let t = 1; t < nt; t++) if (sc[t] > sc[b] || (sc[t] === sc[b] && model.tags[t] > model.tags[b])) b = t;
    const g = model.tags[b]; out.push(g); p2 = p1; p1 = g;
  }
  return out;
}
/* текст → токены (как tokenize в read.js: чётные — промежутки, нечётные — слова), предложения, теги слов */
function edParse(text, model) {
  const toks = tokenize(text), sents = []; let cur = [];
  const abbr = /^(z|B|d|h|u|a|Dr|Mr|Mrs|Ms|Nr|St|bzw|usw|ca|vgl|etc|evtl|Prof|Hr|Fr|e|i|g)$/;
  for (let i = 1; i < toks.length; i += 2) {
    cur.push(i); const sep = toks[i + 1] || "";
    const end = /\n\s*\n/.test(sep) || (/[.!?…]/.test(sep) && (i + 2 >= toks.length || /^[A-ZÄÖÜ"“„«(]/.test((sep.replace(/^[^\s]*\s+/, "") || "") + (toks[i + 2] || ""))) && !(abbr.test(toks[i]) && /^\./.test(sep)));
    if (end || i + 2 >= toks.length) { sents.push(cur); cur = [] }
  }
  const tag = new Array(toks.length).fill("");
  if (model) for (const s of sents) {                       // в разборщик — слова и знаки препинания (как в корпусе UD)
    const seq = [], map = [];
    s.forEach((i, k) => { seq.push(toks[i]); map.push(i); const sep = toks[i + 1] || ""; for (const ch of sep) if (/[^\s]/.test(ch)) { seq.push(ch); map.push(-1) } });
    edTagSeq(model, seq).forEach((t, k) => { if (map[k] >= 0) tag[map[k]] = t });
  }
  return { toks, sents, tag };
}

/* ---------- грамматика формы ---------- */
const ART = { def: { Nom: ["der", "die", "das", "die"], Akk: ["den", "die", "das", "die"], Dat: ["dem", "der", "dem", "den"], Gen: ["des", "der", "des", "der"] },
  ein: { Nom: ["", "e", "", "e"], Akk: ["en", "e", "", "e"], Dat: ["em", "er", "em", "en"], Gen: ["es", "er", "es", "er"] },
  dies: { Nom: ["er", "e", "es", "e"], Akk: ["en", "e", "es", "e"], Dat: ["em", "er", "em", "en"], Gen: ["es", "er", "es", "er"] } };
const ADJE = { weak: { Nom: ["e", "e", "e", "en"], Akk: ["en", "e", "e", "en"], Dat: ["en", "en", "en", "en"], Gen: ["en", "en", "en", "en"] },
  mixed: { Nom: ["er", "e", "es", "en"], Akk: ["en", "e", "es", "en"], Dat: ["en", "en", "en", "en"], Gen: ["en", "en", "en", "en"] },
  strong: { Nom: ["er", "e", "es", "e"], Akk: ["en", "e", "es", "e"], Dat: ["em", "er", "em", "en"], Gen: ["en", "er", "en", "er"] } };
const GI = { M: 0, F: 1, N: 2, Pl: 3 }, CASES = ["Nom", "Akk", "Dat", "Gen"];
const EINS = /^(ein|kein|mein|dein|sein|ihr|unser|euer|Ihr)$/i, DIES = /^(dies|jen|jed|welch|manch|solch)$/i;
const FUSE = { im: ["in", "Dat", "MN"], am: ["an", "Dat", "MN"], zum: ["zu", "Dat", "MN"], vom: ["von", "Dat", "MN"], beim: ["bei", "Dat", "MN"], zur: ["zu", "Dat", "F"], ins: ["in", "Akk", "N"], ans: ["an", "Akk", "N"] };
const FUSE_BACK = { "in|Dat": "im", "an|Dat": "am", "zu|Dat": "zum", "von|Dat": "vom", "bei|Dat": "beim", "in|Akk": "ins", "an|Akk": "ans" };
/* артикль/местоимение-определитель → [{тип, падеж, род}] */
function edDetCells(w) {
  const lw = w.toLowerCase(), out = [];
  for (const c of CASES) ART.def[c].forEach((f, g) => { if (f === lw) out.push({ k: "def", c, g }) });
  const m = lw.match(/^(ein|kein|mein|dein|sein|ihr|unser|unsr|euer|eur)(|e|en|em|er|es)$/);
  if (m) for (const c of CASES) ART.ein[c].forEach((f, g) => { if (f === m[2] && !(g === 3 && m[1] === "ein")) out.push({ k: "ein", c, g, stem: w.slice(0, w.length - m[2].length) }) });
  const d = lw.match(/^(dies|jen|jed|welch|manch|solch)(e|en|em|er|es)$/);
  if (d) for (const c of CASES) ART.dies[c].forEach((f, g) => { if (f === d[2]) out.push({ k: "dies", c, g, stem: w.slice(0, w.length - d[2].length) }) });
  return out;
}
const edCap = (src, w) => /^[A-ZÄÖÜ]/.test(src) ? w[0].toUpperCase() + w.slice(1) : w;
function edDetForm(cell, c, g) { return cell.k === "def" ? ART.def[c][g] : cell.stem + (cell.k === "ein" ? ART.ein : ART.dies)[c][g] }

/* разбор формы по тапу: строки «что это за форма» */
const GL = {
  ru: { N: "сущ.", V: "глагол", A: "прил.", X: "вспом. глагол", Nom: "Nominativ (им.)", Akk: "Akkusativ (вин.)", Dat: "Dativ (дат.)", Gen: "Genitiv (род.)", Sg: "ед. ч.", Pl: "мн. ч.",
        M: "der · муж. р.", F: "die · жен. р.", Nn: "das · ср. р.", pl: "мн. ч.", Inf: "инфинитив", Part2: "Partizip II (причастие)", "Präs": "Präsens (наст.)", "Prät": "Präteritum (прош.)", Konj2: "Konjunktiv II (условн.)",
        Pos: "положит. степень", Komp: "сравнит. степень", Sup: "превосх. степень", aux: "Perfekt с", sep: "отделяемая приставка", tr: "переходный", intr: "непереходный", refl: "возвратный (sich)",
        NN: "ед. ч.", NNS: "мн. ч.", VB: "инфинитив / наст.", VBP: "наст. (I/you/we/they)", VBZ: "наст., 3-е л. ед. ч. (he/she/it)", VBD: "Past Simple (прош.)", VBN: "Past Participle (3-я форма)", VBG: "-ing форма",
        JJ: "прил.", JJR: "сравнит. степень", JJS: "превосх. степень", RB: "наречие", RBR: "сравнит. степень", RBS: "превосх. степень", of: "от", person: "л.", NOUN: "сущ.", VERB: "глагол", ADJ: "прил.", ADV: "наречие", PRON: "местоимение", DET: "артикль / определитель", ADP: "предлог", AUX: "вспом. глагол", CCONJ: "союз", SCONJ: "подчинит. союз", PART: "частица", PROPN: "имя собств.", NUM: "числит.", VPART: "отделяемая приставка / частица", INTJ: "междометие", PUNCT: "знак", X: "—", SYM: "символ" },
  uk: { N: "імен.", V: "дієслово", A: "прикм.", X: "доп. дієслово", Nom: "Nominativ (наз.)", Akk: "Akkusativ (знах.)", Dat: "Dativ (дав.)", Gen: "Genitiv (род.)", Sg: "одн.", Pl: "мн.",
        M: "der · чол. р.", F: "die · жін. р.", Nn: "das · сер. р.", pl: "мн.", Inf: "інфінітив", Part2: "Partizip II (дієприкм.)", "Präs": "Präsens (теп.)", "Prät": "Präteritum (мин.)", Konj2: "Konjunktiv II (умовн.)",
        Pos: "звич. ступінь", Komp: "вищий ступінь", Sup: "найвищий ступінь", aux: "Perfekt з", sep: "відокремлюваний префікс", tr: "перехідне", intr: "неперехідне", refl: "зворотне (sich)",
        NN: "одн.", NNS: "мн.", VB: "інфінітив / теп.", VBP: "теп. (I/you/we/they)", VBZ: "теп., 3-тя ос. одн. (he/she/it)", VBD: "Past Simple (мин.)", VBN: "Past Participle (3-тя форма)", VBG: "-ing форма",
        JJ: "прикм.", JJR: "вищий ступінь", JJS: "найвищий ступінь", RB: "прислівник", RBR: "вищий ступінь", RBS: "найвищий ступінь", of: "від", person: "ос.", NOUN: "імен.", VERB: "дієслово", ADJ: "прикм.", ADV: "прислівник", PRON: "займенник", DET: "артикль / означник", ADP: "прийменник", AUX: "доп. дієслово", CCONJ: "сполучник", SCONJ: "підрядний сполучник", PART: "частка", PROPN: "власна назва", NUM: "числівник", VPART: "відокремлюваний префікс / частка", INTJ: "вигук", PUNCT: "знак", X: "—", SYM: "символ" } };
const gl = () => GL[(typeof L !== "undefined" && L) || "uk"] || GL.uk;
function edGrammar(morph, dict, w, tag, ctx) {
  const g = gl(), lw = w.toLowerCase(), lines = [];
  if (edTL() === "de") {
    const dc = edDetCells(w);
    if (dc.length && (tag === "DET" || tag === "PRON")) lines.push(`${g.DET}: ` + [...new Set(dc.map(x => `${g[x.c]} ${x.g === 3 ? g.Pl : ["M", "F", "Nn"].map(k => g[k].split(" ·")[0])[x.g]}`))].join(" / "));
    if (ctx && ctx.sepKey && morph.s[ctx.sepKey]) { const [li, c] = morph.s[ctx.sepKey]; lines.push(`${dict.L[li][0]} — ${g.V}, ${g.sep}: ${edCell(c)}`) }
    const L1 = UPL[tag], rd0 = morph.f[lw] || [], rd = L1 && rd0.some(r => r[1] === L1) ? rd0.filter(r => r[1] === L1) : rd0;
    for (const [li, pos, code] of rd.slice(0, 4)) {
      const lem = dict.L[li][0];
      if (pos === "N") {
        const cs = morph.cells.filter((c, k) => code & (1 << k)).map(c => { const [a, b] = c.split("."); return `${g[a]} ${g[b]}` });
        const n = morph.n[lem]; lines.push(`${lem} — ${g.N}${n ? ` (${n[0].split("/").map(x => g[x === "N" ? "Nn" : x]).join(", ")}${n[1] ? `; ${g.pl} ${n[1]}` : ""})` : ""}: ${cs.join(" · ")}`);
      } else if (pos === "V") {
        const v = morph.v[lem]; lines.push(`${lem} — ${g.V}: ${code.split("|").map(edCell).join(" · ")}${v ? ` · ${v[0] ? g.aux + " " + v[0] : ""}${v[1] ? " · " + g.sep : ""}${v[2] ? " · " + v[2].split("/").map(x => g[{ transitive: "tr", intransitive: "intr", reflexive: "refl" }[x]]).join(", ") : ""}` : ""}`);
      } else lines.push(`${lem} — ${g.A}: ${code.split("/").map(x => g[x] || x).join(", ")}`);
    }
  } else {
    const L0 = UPL[tag], rs0 = morph.f[lw] || [], rs = L0 && rs0.some(r => r[1] === L0) ? rs0.filter(r => r[1] === L0) : rs0;      // сначала — та часть речи, что в предложении
    for (const [lem, pos, tags] of rs.slice(0, 3)) lines.push(`${lem} — ${g[{ N: "NOUN", V: "VERB", A: "ADJ", X: "AUX" }[pos] || pos] || pos}: ${tags.split("|").map(t => g[t] || t).join(" · ")}`);
  }
  if (!lines.length && tag) lines.push(g[tag] || tag);
  return lines;
}
function edCell(c) { const g = gl(); const m = c.match(/^(Präs|Prät|Konj2)\.(.+)$/); if (!m) return g[c] || c; return `${g[m[1]]} ${m[2].replace("Sg", " " + g.Sg).replace("1/3", "1/3 " + g.person + "").replace(/^(\d)/, "$1 " + g.person)}` }

/* ---------- упрощение ---------- */
/* варианты для слова i: [{alt:[{s, lem, lv, g}], sure, note, drop:[индексы токенов], fix:{индекс: строка}}] */
function edOptions(ctx, i) {
  const { toks, tag, simp, morph, dict, sent } = ctx, w = toks[i], lw = w.toLowerCase(), t = tag[i], de = edTL() === "de";
  if (!simp) return null;
  let ent = simp[lw], drop = [], key = null;
  if (de && (t === "VERB" || t === "AUX")) {                // отделяемый глагол: «fing … an»
    const pi = sent.find(k => k > i && tag[k] === "VPART");
    if (pi !== undefined) { key = lw + "|" + toks[pi].toLowerCase(); ent = simp["+"] && simp["+"][key]; drop = [pi] }
  }
  if (!ent) return null;
  const up = t === "PROPN" ? "NOUN" : t === "AUX" ? "VERB" : t;
  let groups = ent[up];
  if (!groups && /^(ADJ|ADV)$/.test(up)) groups = ent[up === "ADJ" ? "ADV" : "ADJ"];       // «häufig» бывает и ADJ, и ADV
  if (!groups) { const ks = Object.keys(ent).filter(k => !k.endsWith("#")); if (ks.length === 1 && !t) groups = ent[ks[0]]; else return null }
  // ручной словарь простых замен (tools/reader/easy.py): уверенная замена; mid — не в начале предложения (jedoch → aber)
  const cur = groups.findIndex(gr => { const g = gr[gr.length - 1]; return g.c && !(g.mid && sent[0] === i) });
  groups = groups.filter(gr => !gr[gr.length - 1].c || groups.indexOf(gr) === cur);
  const words = new Set(sent.map(k => toks[k].toLowerCase()));
  let best = 0, bestSc = -1, second = 0;
  groups.forEach((gr, k) => { const sig = (gr[gr.length - 1].sig || "").split(" "); const sc = sig.filter(x => x && x.length > 3 && words.has(x)).length;
    if (sc > bestSc) { second = Math.max(second, bestSc); bestSc = sc; best = k } else second = Math.max(second, sc) });
  const ci = groups.findIndex(gr => gr[gr.length - 1].c); if (ci >= 0) best = ci;
  const nsyn = ent[up + "#"] || 1;                          // сколько значений у слова: многозначное меняем сами только по контексту
  const sure = ci >= 0 || (groups.length === 1 && nsyn <= 2) || (bestSc >= 2 && second === 0) || (bestSc >= 1 && second === 0 && nsyn <= 3);
  // форма, которая зависит от вспомогательного глагола раньше в предложении: «hat begrenzt» → «hat …-Part2», «has purchased» → «has bought»
  // de: Partizip, если раньше есть haben/sein/werden и слово стоит в конце части предложения; en: если прямо перед ним have/be (через наречие)
  const AUXW = /^(hat|habe|hast|haben|habt|hatte|hatten|hattest|ist|bin|bist|sind|seid|war|waren|warst|wird|werden|wirst|werdet|wurde|wurden|worden|has|have|had|having|is|are|was|were|been|be|being|am|'s|'ve|'d)$/i;
  const auxB = de ? sent.some(k => k < i && AUXW.test(toks[k])) && (/[.,;:!?)„“"]/.test(toks[i + 1] || ".") || /^(und|oder|aber|worden|werden|wird|wurde|wurden|sein|haben|ist|hat)$/i.test(toks[i + 2] || ""))
    : AUXW.test(toks[i - 2] || "") || (tag[i - 2] === "ADV" && AUXW.test(toks[i - 4] || ""));
  // «significantly improve» → не «a lot improve»: наречие из нескольких слов не ставим перед глаголом
  const preV = up === "ADV" && !(/[.,;:!?)]/.test(toks[i + 1] || ".") || !toks[i + 2] || /(er|more|less|better|worse)$/i.test(toks[i + 2]) || tag[i - 2] === "VERB");
  const alts = []; groups.forEach((gr, k) => gr.slice(0, -1).filter(a => !(preV && / /.test(a[0]))).forEach(a => alts.push({ s: a[5] && a[5].aux && auxB ? a[5].aux : a[0], lem: a[1], lv: a[2], g: a[3], cells: a[4], best: k === best, cur: k === ci })));
  // то же значение? — переводы исходного слова и замены (ru/uk) пересекаются
  const e0 = (ctx.an[i] && ctx.an[i].e) || null, sk = edSepLemma(ctx, i), src = sk ? (dict.L[dict.F[sk[0].toLowerCase()]] || e0) : e0;
  for (const a of alts) { const r = dict.F[a.lem.toLowerCase()], e1 = r !== undefined ? dict.L[r] : null; a.tr = a.cur || !!(src && e1 && edSameMeaning(src, e1)) }
  alts.sort((a, b) => (b.tr - a.tr) || (b.best - a.best) || (LVN.indexOf(a.lv) - LVN.indexOf(b.lv)));
  return { alts, sure: sure && alts.some(a => a.tr), drop, key };
}
/* переводы двух слов (ru и uk) имеют общее слово (по основе) — значит, скорее всего, то же значение */
const TRSTOP = /^(быть|бути|делать|робити|иметь|мати|который|що|что|это|це|очень|дуже|себя|себе|кто|хто)$/;
function edSameMeaning(a, b) {
  const ws = e => new Set([e[2], e[3]].join(",").toLowerCase().split(/[,;/()\s]+/).filter(w => w.length > 2 && !TRSTOP.test(w)).map(w => w.length > 5 ? w.slice(0, 5) : w));
  const A = ws(a), B = ws(b); for (const x of A) if (B.has(x)) return true; return false;
}
/* немецкое согласование при замене существительного другим родом: артикль и прилагательные перед ним */
function edAgree(ctx, i, alt) {
  const { toks, tag, morph, dict } = ctx, fix = {};
  if (!alt.g) return { ok: true, fix };
  const ow = toks[i].toLowerCase(), r = (morph.f[ow] || []).find(x => x[1] === "N"); if (!r) return { ok: false, fix };
  const og = (morph.n[dict.L[r[0]][0]] || [""])[0];
  if (!og || og.includes("/")) return { ok: false, fix };
  let cells = morph.cells.filter((c, k) => r[2] & (1 << k)).map(c => c.split("."));
  const need = alt.s === "*" || og !== alt.g;
  if (!need) return { ok: true, fix };
  // группа перед существительным: прилагательные, наречия при них, числительные, определитель, предлог со слиянием
  const np = []; let k = i - 2;
  const isF = k => !!FUSE[toks[k].toLowerCase()];
  while (k > 0 && np.length < 5 && (/^(ADJ|ADV|NUM|DET|PRON|ADP)$/.test(tag[k]) || isF(k)) && !/[.,;:!?]/.test(toks[k + 1])) { np.unshift(k); if (/^(DET|ADP)$/.test(tag[k]) || isF(k)) break; k -= 2 }
  let det = np.find(k => !isF(k) && (tag[k] === "DET" || edDetCells(toks[k]).length)), adp = np.find(k => tag[k] === "ADP" || isF(k)), adjs = np.filter(k => tag[k] === "ADJ");
  if (det === undefined && k > 0 && tag[k] === "ADP" && !isF(k)) adp = undefined;
  let cand = cells.map(([c, n]) => c + "." + n), dcell = null;
  const gOf = n => n === "Pl" ? 3 : GI[og];
  if (det !== undefined) {
    const dc = edDetCells(toks[det]); cand = cand.filter(cn => { const [c, n] = cn.split("."); return dc.some(x => x.c === c && x.g === gOf(n)) });
    dcell = dc[0];
  } else if (adp !== undefined && FUSE[toks[adp].toLowerCase()]) { const f = FUSE[toks[adp].toLowerCase()]; cand = cand.filter(cn => cn === f[1] + ".Sg") }
  else return { ok: false, fix };                                 // без артикля падеж не определить надёжно
  const typ = det === undefined ? "weak" : dcell && dcell.k === "ein" ? "mixed" : "weak";
  if (adjs.length) cand = cand.filter(cn => { const [c, n] = cn.split("."); return adjs.every(a => toks[a].toLowerCase().endsWith(ADJE[typ][c][gOf(n)])) });
  if (!cand.length) return { ok: false, fix };
  if (cand.length > 1) {                                           // несколько клеток: годится, только если правки во всех одинаковы
    const rs = cand.map(cn => JSON.stringify(edAgreeCell(ctx, cn, og, alt, det, adp, adjs, typ, dcell)));
    return rs.every(x => x === rs[0]) && rs[0] !== "null" ? { ok: true, fix: JSON.parse(rs[0]) } : { ok: false, fix };
  }
  const r1 = edAgreeCell(ctx, cand[0], og, alt, det, adp, adjs, typ, dcell);
  return r1 ? { ok: true, fix: r1 } : { ok: false, fix };
}
function edAgreeCell(ctx, cn, og, alt, det, adp, adjs, typ, dcell) {
  const { toks } = ctx, fix = {};
  const [c, num] = cn.split(".");
  if (alt.s === "*") { const f = alt.cells && alt.cells[cn]; if (!f) return null; fix.form = f }
  if (num === "Pl" || og === alt.g) return fix;
  const G0 = GI[og], G1 = GI[alt.g];
  if (det !== undefined) dcell = edDetCells(toks[det]).find(x => x.c === c && x.g === G0) || dcell;
  if (det !== undefined && dcell) fix[det] = edCap(toks[det], edDetForm(dcell, c, G1));
  if (adp !== undefined && FUSE[toks[adp].toLowerCase()]) {                  // im/am/zum…: «zum Bahnhof» → «zur Haltestelle»
    const [p] = FUSE[toks[adp].toLowerCase()], fused = G1 !== 1 ? FUSE_BACK[p + "|" + c] : (p === "zu" && c === "Dat" ? "zur" : null);
    fix[adp] = edCap(toks[adp], fused && (c === "Dat" || G1 === 2) ? fused : `${p} ${ART.def[c][G1]}`);
  } else if (adp !== undefined && det !== undefined && c === "Dat" && G1 !== 1 && FUSE_BACK[toks[adp].toLowerCase() + "|Dat"] && ART.def.Dat[G1] === fix[det]?.toLowerCase()) {
    fix[adp] = edCap(toks[adp], FUSE_BACK[toks[adp].toLowerCase() + "|Dat"]); fix[det] = "";            // in der Gaststätte → im Restaurant
  }
  for (const a of adjs) { const e0 = ADJE[typ][c][G0], e1 = ADJE[typ][c][G1], aw = toks[a]; fix[a] = aw.slice(0, aw.length - e0.length) + e1 }
  return fix;
}
/* английский артикль a/an перед новой формой */
function edAn(ctx, i, s) {
  const { toks } = ctx; let k = i - 2; while (k > 0 && ctx.tag[k] === "ADJ") return {};
  if (k > 0 && /^an?$/i.test(toks[k]) && !/[.,;]/.test(toks[k + 1])) { const v = /^[aeiou]/i.test(s) && !/^(uni|use|usu|eu|one|once)/i.test(s) || /^(hour|honest|honou?r)/i.test(s); return { [k]: (toks[k][0] === "A" ? "A" : "a") + (v ? "n" : "") } }
  return {};
}
/* одна замена → правки токенов {индекс: строка}; null — если безопасно не получается */
function edReplace(ctx, i, alt, opt) {
  const { toks } = ctx; const fix = {};
  fix[i] = edCap(toks[i], alt.s);
  if (edTL() === "de" && /^[A-ZÄÖÜ]/.test(toks[i]) && ctx.tag[i] === "NOUN") fix[i] = alt.s[0].toUpperCase() + alt.s.slice(1);
  for (const d of (opt.drop || [])) { fix[d] = ""; }
  if (edTL() === "de") { const a = edAgree(ctx, i, alt); if (!a.ok) return null; if (a.fix.form) { fix[i] = a.fix.form; delete a.fix.form } Object.assign(fix, a.fix) }
  else Object.assign(fix, edAn(ctx, i, alt.s));
  return fix;
}
/* применить правки к токенам → текст (пустая строка — слово удаляется вместе с пробелом перед ним) */
function edApply(toks, fix) {
  const t = toks.slice();
  for (const k in fix) {
    const i = +k; t[i] = fix[k];
    const nx = k in fix && (i + 1) in fix ? fix[i + 1] : toks[i + 1];
    if (fix[k] === "" && i % 2 === 1 && t[i - 1] !== undefined && nx) t[i - 1] = t[i - 1].replace(/\s+$/, "");
  }
  return t.join("");
}
/* отделяемый глагол целиком: [лемма, уровень] или null */
function edSepLemma(ctx, i) {
  const { toks, tag, morph, dict } = ctx; if (edTL() !== "de" || !/VERB|AUX/.test(tag[i]) || !morph || !morph.s) return null;
  const s = ctx.sents.find(x => x.includes(i)) || [], pi = s.find(k => k > i && tag[k] === "VPART"); if (pi === undefined) return null;
  const r = morph.s[toks[i].toLowerCase() + "|" + toks[pi].toLowerCase()] || ((morph.f[toks[pi].toLowerCase() + toks[i].toLowerCase()] || [])[0]);
  if (!r) return null; const e = dict.L[r[0]]; return e ? [e[0], e[1], pi] : null;
}
/* самопроверка: после замены разборщик видит на этом месте ту же часть речи (иначе — не та форма или не то значение) */
function edVerify(ctx, s, i, f) {
  if (!ctx.tagModel) return true;
  const a = s[0], b = s[s.length - 1], piece = ctx.toks.slice(a, b + 1).map((t, k) => (a + k) in f ? f[a + k] : t).join("");
  const p = edParse(piece, ctx.tagModel), words = p.toks.map((t, k) => k % 2 ? k : -1).filter(k => k > 0);
  const kept = s.filter(k => f[k] !== ""), pos = kept.indexOf(i); if (pos < 0 || words.length !== kept.length) return true;
  const t0 = ctx.tag[i] === "AUX" ? "VERB" : ctx.tag[i], t1 = p.tag[words[pos]] === "AUX" ? "VERB" : p.tag[words[pos]];
  return t0 === t1 || (t0 === "NOUN" && t1 === "PROPN") || (/^(ADJ|ADV)$/.test(t0) && /^(ADJ|ADV)$/.test(t1)) || (/CONJ$/.test(t0) && /CONJ$/.test(t1));
}
/* весь текст: уверенные замены слов выше целевого уровня */
function edSimplify(ctx, target) {
  let fix = {}, n = 0, used = new Set();
  for (const s of ctx.sents) {
    ctx.sent = s;
    for (const i of s) {
      if (used.has(i)) continue;
      let a = ctx.an[i]; if (!a || !a.lv) continue;
      const sk = edSepLemma(ctx, i); if (sk) a = { lv: sk[1] };                  // «warten … ab» — уровень у abwarten
      if (!(LVN.indexOf(a.lv) > LVN.indexOf(target))) continue;
      const o = edOptions(ctx, i); if (!o || !o.sure) continue;
      const bests = o.alts.filter(x => x.tr), lo = x => LVN.indexOf(x.lv);
      const alt = bests.find(x => lo(x) <= LVN.indexOf(target)) || bests.find(x => lo(x) < LVN.indexOf(a.lv)); if (!alt) continue;
      const f = edReplace(ctx, i, alt, o); if (!f || Object.keys(f).some(k => used.has(+k) && +k !== i)) continue;
      if (!edVerify(ctx, s, i, f)) continue;
      Object.assign(fix, f); Object.keys(f).forEach(k => used.add(+k)); n++;
    }
  }
  return { text: edApply(ctx.toks, fix), n, fix };
}

/* «Упростить до …» целиком: замены слов, связки в начале предложения (However, → But), для A1–A2 — ещё пассив → актив и деление длинных предложений */
const EASY_START = { en: { however: "But", nevertheless: "But", nonetheless: "But", moreover: "Also", furthermore: "Also", additionally: "Also", therefore: "So", consequently: "So", thus: "So", hence: "So", subsequently: "Then", afterwards: "Then" } };
function edSimplifyAll(text, data, target) {
  const out = { n: 0, conn: 0, act: 0, split: 0 };
  let ctx = edCtx(text, data); const r = edSimplify(ctx, target); out.n = r.n; text = r.text;
  const ST = EASY_START[edTL()];
  if (ST && LVN.indexOf(target) <= 2) {
    ctx = edCtx(text, data); const fix = {};
    for (const s of ctx.sents) { const i = s[0], w = (ctx.toks[i] || "").toLowerCase(); if (ST[w] && /^,\s*$/.test(ctx.toks[i + 1] || "")) { fix[i] = ST[w]; fix[i + 1] = " "; out.conn++ } }
    if (out.conn) text = edApply(ctx.toks, fix);
  }
  if (LVN.indexOf(target) <= 1) {
    for (let guard = 0; guard < 30; guard++) {                  // пассив → актив, по одному предложению
      ctx = edCtx(text, data); let done = false;
      for (const s of ctx.sents) { if (!edIssues(ctx, s).includes("passive")) continue; const a = edActive(ctx, s); if (a && a.text !== text) { text = a.text; out.act++; done = true; break } }
      if (!done) break;
    }
    ctx = edCtx(text, data); const fix = {};
    for (const s of ctx.sents) { const f = edSplit(ctx, s); if (f) { Object.assign(fix, f); out.split++ } }
    if (out.split) text = edApply(ctx.toks, fix);
  }
  out.text = text; return out;
}

/* ---------- 🧠 ИИ: пересказ трудных предложений (ai-worker.js) ----------
   Генератор пишет простой вариант, критик в воркере проверяет смысл, числа, отрицания и имена, здесь — уровни слов по словарю:
   в варианте должно быть меньше слов выше цели, и почти все слова — из словаря нужного языка. Не прошло — предложение остаётся. */
const AI = { w: null, ready: false, id: 0, pend: {}, run: null, data: null, target: "A2", prog: null };
function aiWorker() {
  if (AI.w) return AI.w;
  try { AI.w = new Worker("ai-worker.js?v=2", { type: "module" }) } catch (e) { return null }
  AI.w.onmessage = ({ data: m }) => {
    if (m.type === "progress") { AI.prog = m; aiBar() }
    else if (m.type === "ready") { AI.ready = true; AI.device = m.device; aiBar() }
    else if (m.type === "error") { AI.w = null; for (const k in AI.pend) { AI.pend[k](null); delete AI.pend[k] } AI.err = m.msg; console.warn("ai:", m.msg) }
    else if (m.type === "cand") AI.w.postMessage({ type: "verdict", id: m.id, k: m.k, ok: aiLevelOk(AI.pend[m.id] && AI.pend[m.id].src, m.cand) });
    else if (m.type === "try") console.debug("ai try", m.k, m.why.join(","), m.sim, m.cand);
    else if (m.type === "done" && AI.pend[m.id]) { const f = AI.pend[m.id]; delete AI.pend[m.id]; f(m.text) }
  };
  AI.w.onerror = e => { console.warn("ai worker", e.message); AI.w = null; for (const k in AI.pend) { AI.pend[k](null); delete AI.pend[k] } };
  AI.w.postMessage({ type: "load" });
  return AI.w;
}
const aiHard = ctx => ctx.an.filter(a => a && a.lv && LVN.indexOf(a.lv) > LVN.indexOf(AI.target)).length;
function aiLevelOk(src, cand) {
  if (!src || !cand) return false;
  const c0 = edCtx(src, AI.data), c1 = edCtx(cand, AI.data);
  const n = c1.toks.filter((t, i) => i % 2 && /\p{L}/u.test(t)).length, known = c1.an.filter(a => a && a.lv).length;
  if (n && known / n < 0.6) return false;                                   // не тот язык или выдуманные слова
  const h0 = aiHard(c0), h1 = aiHard(c1), w0 = c0.toks.filter((t, i) => i % 2).length, w1 = c1.toks.filter((t, i) => i % 2).length;
  return h1 < h0 || h1 === 0 || (h1 <= h0 && w1 <= w0 * 0.8);            // меньше трудных слов — или те же, но заметно короче
}
function aiKeep(ctx, s) {                                                     // имена: с большой буквы не в начале, а в немецком — ещё и не из словаря
  const de = edTL() === "de";
  return s.slice(1).filter(i => /^\p{Lu}/u.test(ctx.toks[i]) && (!de || !(ctx.an[i] && ctx.an[i].lv))).map(i => ctx.toks[i]);
}
function aiBar(text) {
  let b = document.getElementById("aibar");
  if (!AI.run) { if (b) b.remove(); return }
  if (!b) { b = document.createElement("div"); b.id = "aibar"; b.className = "aibar"; document.body.appendChild(b) }
  const E = AI.run.E, r = AI.run;
  const pct = !AI.ready && AI.prog && AI.prog.total ? Math.round(100 * AI.prog.loaded / AI.prog.total) : null;
  const line = pct !== null ? `${E.aiLoad}: ${pct}% · ${Math.round(AI.prog.total / 1048576)} МБ` : !AI.ready ? `${E.aiLoad}…` : `${E.aiWork} ${r.i}/${r.n}`;
  const p = pct !== null ? pct : AI.ready && r.n ? Math.round(100 * r.i / r.n) : 5;
  b.innerHTML = `<div class="aibl"><span class="prspin"></span> ${line}</div><div class="aibp"><i style="width:${p}%"></i></div><button class="ghost" id="aistop">${E.aiStop}</button>`;
  b.querySelector("#aistop").onclick = () => { r.stop = true; b.querySelector(".aibl").textContent = "…" };
}
function aiStart(d, data, target, commit, E) {
  if (AI.run) return;
  if (!(window.Worker && window.WebAssembly)) { toast(E.aiCant); return }
  let ok = false; try { ok = localStorage.getItem("ai_ok") === "1" } catch (e) { }
  if (ok) return aiRun(d, data, target, commit, E);
  const m = document.createElement("div"); m.className = "prs on";
  m.innerHTML = `<div class="prc"><div class="prt" style="font-size:40px">🧠</div><p>${E.aiAsk}</p><div class="row prbtn"><button class="main" id="aiy">${E.aiYes}</button><button class="ghost" id="ain">${E.aiNo}</button></div></div>`;
  document.body.appendChild(m);
  m.querySelector("#ain").onclick = () => m.remove();
  m.querySelector("#aiy").onclick = () => { m.remove(); try { localStorage.setItem("ai_ok", "1") } catch (e) { } aiRun(d, data, target, commit, E) };
}
async function aiRun(d, data, target, commit, E) {
  AI.data = data; AI.target = target;
  const ctx = edCtx(d.text, data);
  const todo = ctx.sents.filter(s => s.some(i => ctx.an[i] && ctx.an[i].lv && LVN.indexOf(ctx.an[i].lv) > LVN.indexOf(target)));
  if (!todo.length) { toast(E.aiNone.replace("{lv}", target)); return }
  if (!aiWorker()) { toast(E.aiCant); return }
  const run = AI.run = { E, i: 0, n: todo.length, stop: false }; aiBar();
  let text = d.text, done = 0, kept = 0;
  for (const s of todo) {
    if (run.stop) break;
    const end = (ctx.toks[s[s.length - 1] + 1] || "").match(/^[.!?…:;]+/);
    const src = ctx.toks.slice(s[0], s[s.length - 1] + 1).join("") + (end ? end[0] : "");
    const id = ++AI.id;
    const out = await new Promise(res => { AI.pend[id] = res; AI.pend[id].src = src; AI.w ? AI.w.postMessage({ type: "rewrite", id, text: src, tl: edTL(), target, keep: aiKeep(ctx, s) }) : res(null) });
    if (!AI.w && AI.err) break;
    run.i++;
    if (out && text.includes(src)) { text = text.replace(src, /[.!?…]$/.test(out) ? out : out + "."); done++ } else kept++;
    aiBar();
  }
  const err = !AI.w && AI.err;
  AI.run = null; aiBar();
  commit(text, err && !done ? E.aiErr : E.aiDone.replace("{a}", done).replace("{b}", kept + (run.n - run.i)));
}

/* ---------- предложения: трудные места и простые переделки ---------- */
const PRON_EN = { i: "me", he: "him", she: "her", we: "us", they: "them", me: "I", him: "he", her: "she", us: "we", them: "they", you: "you", it: "it" };
const PRON_DE_AKK = { ich: "mich", du: "dich", er: "ihn", sie: "sie", es: "es", wir: "uns", ihr: "euch" };
const PRON_DE_NOM = { mir: ["ich", "1Sg"], dir: ["du", "2Sg"], ihm: ["er", "3Sg"], ihr: ["sie", "3Sg"], uns: ["wir", "1Pl"], euch: ["ihr", "2Pl"], ihnen: ["sie", "3Pl"] };
const KONJ2 = /^(würde|würdest|würden|würdet|hätte|hättest|hätten|hättet|wäre|wärst|wären|wärt|käme|gäbe|ginge|müsste|könnte|dürfte|möchte)n?$/i;
function edIssues(ctx, s) {
  const { toks, tag } = ctx, de = edTL() === "de", ws = s.map(i => toks[i].toLowerCase()), out = [];
  if (s.length > (de ? 20 : 22)) out.push("long");
  const aux = de ? /^(wird|werden|wurde|wurden|wirst|werdet|worden)$/ : /^(is|are|was|were|be|been|being|am)$/;
  const pp = i => de ? (ctx.morph.f[toks[i].toLowerCase()] || []).some(r => r[1] === "V" && /Part2/.test(r[2])) : (ctx.morph.f[toks[i].toLowerCase()] || []).some(r => /VBN|VBD/.test(r[2]));
  const ai = s.findIndex(i => aux.test(toks[i].toLowerCase()));
  if (ai >= 0 && s.slice(ai + 1).some(i => pp(i) && /VERB|ADJ|AUX/.test(tag[i]))) out.push("passive");
  if (de ? s.some(i => KONJ2.test(toks[i])) : ws.includes("would")) out.push("konj");
  const sub = s.filter(i => tag[i] === "SCONJ" || (de && tag[i] === "PRON" && /^(der|die|das|dem|den|deren|dessen|welche[rsnm]?)$/i.test(toks[i]) && /,\s*$/.test(toks[i - 1] || ""))).length
    + (de ? 0 : s.filter(i => /^(which|who|whom|whose)$/i.test(toks[i]) && tag[i] !== "SCONJ").length);
  if (sub >= 2) out.push("sub");
  if (de ? s.some(i => tag[i] === "ADJ" && /end(e|en|em|er|es)?$/i.test(toks[i]) && tag[i + 2] === "NOUN") : (/^(VERB|AUX)$/.test(tag[s[0]]) && /ing$|ed$/i.test(toks[s[0]]) && s.some(i => /,/.test(toks[i + 1] || "")))) out.push("part");
  return out;
}
/* разбить: «; » и «, und/aber/and/but » между двумя частями со сказуемым */
function edSplit(ctx, s) {
  const { toks, tag } = ctx, de = edTL() === "de", fix = {};
  const hasV = (a, b) => s.filter(i => i >= a && i <= b).some(i => /VERB|AUX/.test(tag[i]));
  let last = s[0], changed = false;
  for (const i of s) {
    const sep = toks[i + 1] || "", nx = i + 2, w = (toks[nx] || "").toLowerCase();
    if (!s.includes(nx)) continue;
    const conj = /^,\s*$/.test(sep) && (de ? /^(und|aber|denn|doch)$/ : /^(and|but|so)$/).test(w);
    if ((/;\s*$/.test(sep) || conj) && s.indexOf(i) - s.indexOf(last) >= 3 && s.length - s.indexOf(nx) >= 4 && hasV(last, i) && hasV(nx, s[s.length - 1])) {
      fix[i + 1] = ". ";
      if (conj && /^(und|and)$/.test(w)) { fix[nx] = ""; fix[nx + 1] = ""; const n2 = nx + 2; fix[n2] = (toks[n2][0] || "").toUpperCase() + toks[n2].slice(1) }
      else fix[nx] = toks[nx][0].toUpperCase() + toks[nx].slice(1);
      last = nx; changed = true;
    }
  }
  return changed ? fix : null;
}
function edVerbForm(ctx, lemIdx, code) {          // de: лемма → форма по клетке (Präs.3Sg, Prät.1/3Sg, Inf)
  const f = ctx.morph.f; ctx.vcache = ctx.vcache || {};
  const key = lemIdx + "|" + code; if (key in ctx.vcache) return ctx.vcache[key];
  let res = null; for (const k in f) { if (f[k].some(r => r[0] === lemIdx && r[1] === "V" && r[2].split("|").includes(code))) { res = k; break } }
  return ctx.vcache[key] = res;
}
function edNounForm(ctx, lemIdx, cell) {         // de: лемма → форма существительного в клетке «Nom.Pl»
  const f = ctx.morph.f, bit = 1 << ctx.morph.cells.indexOf(cell); ctx.vcache = ctx.vcache || {}; const key = "n" + lemIdx + "|" + cell; if (key in ctx.vcache) return ctx.vcache[key];
  let res = null; for (const k in f) { if (f[k].some(r => r[0] === lemIdx && r[1] === "N" && (r[2] & bit))) { res = k; break } }
  if (res) res = ctx.dict.L[lemIdx][0][0] + res.slice(1);
  return ctx.vcache[key] = res;
}
function edEnForm(ctx, lem, tagWant) {
  const f = ctx.morph.f; ctx.vcache = ctx.vcache || {}; const key = lem + "|" + tagWant; if (key in ctx.vcache) return ctx.vcache[key];
  let res = null; for (const k in f) { if (f[k].some(r => r[0] === lem && r[1] === "V" && r[2].split("|").includes(tagWant))) { res = k; break } }
  return ctx.vcache[key] = res;
}
/* пассив → актив в простейшем случае: «[A] wird/wurde (наречия) von [B] (наречия) Partizip II.» / «[A] is/was … by [B].» */
function edActive(ctx, s) {
  const { toks, tag, morph, dict } = ctx, de = edTL() === "de", W = s.map(i => toks[i]);
  const auxRe = de ? /^(wird|werden|wurde|wurden)$/i : /^(is|are|was|were)$/i;
  const ai = s.findIndex(i => auxRe.test(toks[i])); if (ai < 1) return null;
  const subj = s.slice(0, ai); if (subj.length > 4 || !subj.every(i => /DET|ADJ|NOUN|PROPN|PRON|NUM/.test(tag[i]))) return null;
  const vonI = s.findIndex((i, k) => k > ai && (de ? /^(von|vom)$/i : /^by$/i).test(toks[i])); if (vonI < 0) return null;
  let pI = de ? s.length - 1 : s.findIndex((i, k) => k > ai && tag[i] !== "ADV");
  const advs1 = de ? s.slice(ai + 1, vonI) : s.slice(ai + 1, pI); if (pI < 0 || !advs1.every(i => tag[i] === "ADV")) return null;
  if (de) { if (!/[.!]\s*$/.test(toks[s[pI] + 1] || ".")) return null }
  const part = s[pI]; if (de ? vonI >= pI : vonI !== pI + 1) return null;
  const agent = de ? s.slice(vonI + 1, pI) : s.slice(vonI + 1); if (!agent.length || agent.length > 4 || !agent.every(i => /DET|ADJ|NOUN|PROPN|PRON|NUM/.test(tag[i]))) return null;
  if (s.some((i, k) => k < s.length - 1 && /[,;:]/.test(toks[i + 1] || ""))) return null;
  const past = de ? /^wurde/i.test(toks[s[ai]]) : /^(was|were)$/i.test(toks[s[ai]]);
  const tail = (toks[s[s.length - 1] + 1] || ".").trim() || ".";
  let A, V, O;
  if (de) {
    const pr = (morph.f[toks[part].toLowerCase()] || []).find(r => r[1] === "V" && /Part2/.test(r[2])); if (!pr) return null;
    if ((morph.v[dict.L[pr[0]][0]] || [])[1]) return null;                // отделяемые не трогаем
    // агент: Dativ → Nominativ
    let person = "3Sg"; const aw = agent.map(i => toks[i]);
    if (agent.length === 1 && tag[agent[0]] === "PRON") { const p = PRON_DE_NOM[aw[0].toLowerCase()]; if (!p) return null; A = [edCap(toks[s[0]], p[0])]; person = p[1] }
    else {
      const vom = /^vom$/i.test(toks[s[vonI]]);
      A = aw.map((w, k) => { const i = agent[k];
        if (tag[i] === "DET") { const dc = edDetCells(w).filter(x => x.c === "Dat"); if (!dc.length) return null; const d = dc[0]; if (d.g === 3) person = "3Pl"; return edDetForm(d, "Nom", d.g) }
        if (tag[i] === "NOUN") { const r = (morph.f[w.toLowerCase()] || []).find(x => x[1] === "N"); if (!r) return w;
          const pl = agent.some(j => tag[j] === "DET" && edDetCells(toks[j]).some(x => x.c === "Dat" && x.g === 3)) || ((r[2] & 0xF0) && !(r[2] & 0x0F));
          if (pl) person = "3Pl"; return (r[2] & (1 << (pl ? 4 : 0))) ? w : (edNounForm(ctx, r[0], pl ? "Nom.Pl" : "Nom.Sg") || w) }
        if (tag[i] === "ADJ") return w.replace(/(en|em|er)$/, "") + "e";
        return w });
      if (vom) A.unshift("der");
      if (A.includes(null)) return null;
      if (A.some((w, k) => tag[agent[k]] === "ADJ")) return null;          // окончания прилагательных — слишком много вариантов
      A[0] = A[0][0].toUpperCase() + A[0].slice(1);
    }
    const code = (past ? "Prät.1/3Sg" : person === "1Sg" ? "Präs.1Sg" : person === "2Sg" ? "Präs.2Sg" : "Präs.3Sg");
    let vf = person === "3Pl" || person === "1Pl" ? (past ? (edVerbForm(ctx, pr[0], "Prät.1/3Sg") || "") + "n" : edVerbForm(ctx, pr[0], "Inf")) : edVerbForm(ctx, pr[0], code);
    if (!vf) return null; if (past && /(3Pl|1Pl)/.test(person) && !/en$/.test(vf)) vf = vf.replace(/n$/, "") + (vf.endsWith("e") ? "n" : "en"); if (past && person === "1Sg") vf = edVerbForm(ctx, pr[0], "Prät.1/3Sg");
    V = [vf];
    // подлежащее → Akkusativ
    O = subj.map((i, k) => { const w = toks[i];
      if (tag[i] === "PRON") return PRON_DE_AKK[w.toLowerCase()] || null;
      if (tag[i] === "DET") { const dc = edDetCells(w).filter(x => x.c === "Nom"); if (!dc.length) return null; return edDetForm(dc[0], "Akk", dc[0].g) }
      if (tag[i] === "ADJ") return null;
      if (tag[i] === "NOUN") { const r = (morph.f[w.toLowerCase()] || []).find(x => x[1] === "N"); if (!r) return w; if (r[2] & ((1 << 3) | (1 << 7))) return w;
        return edNounForm(ctx, r[0], r[2] & 0xF0 ? "Akk.Pl" : "Akk.Sg") }
      return w });
    if (O.includes(null)) return null;
    if (tag[subj[0]] !== "PROPN" && tag[subj[0]] !== "NOUN") O[0] = O[0].toLowerCase();
  } else {
    const pr = (morph.f[toks[part].toLowerCase()] || []).find(r => r[1] === "V" && /VBN|VBD/.test(r[2])); if (!pr) return null;
    const aw = agent.map(i => toks[i]); let pl = false;
    if (agent.length === 1 && tag[agent[0]] === "PRON") { const p = PRON_EN[aw[0].toLowerCase()]; if (!p) return null; A = [p === "i" ? "I" : p]; pl = /^(we|they|you|I)$/i.test(p) }
    else { A = aw.slice(); pl = agent.some(i => (morph.f[toks[i].toLowerCase()] || []).some(r => r[1] === "N" && r[2] === "NNS")) }
    A[0] = A[0][0].toUpperCase() + A[0].slice(1);
    const vf = edEnForm(ctx, pr[0], past ? "VBD" : pl ? "VBP" : "VBZ"); if (!vf) return null; V = [vf];
    O = subj.map(i => tag[i] === "PRON" ? (PRON_EN[toks[i].toLowerCase()] || null) : toks[i]); if (O.includes(null)) return null;
    if (!/PROPN/.test(tag[subj[0]]) && O[0] !== "I") O[0] = O[0].toLowerCase();
  }
  const adv = advs1.map(i => toks[i]).concat(de ? s.slice(vonI + 1 + agent.length, pI).map(i => toks[i]) : []);
  const words = [...A, ...V, ...(de ? adv : []), ...O, ...(de ? [] : adv)].filter(Boolean);
  const before = toks.slice(0, s[0]).join(""), after = toks.slice(s[s.length - 1] + 2).join("");
  return { text: before + words.join(" ") + (/[.!?]/.test(tail[0]) ? tail[0] : ".") + ((toks[s[s.length - 1] + 1] || "").replace(/^[.!?…]+/, "")) + after };
}

/* ---------- читаемость ---------- */
function edSyll(w) { const m = w.toLowerCase().replace(/e$/, edTL() === "en" ? "" : "e").match(/[aeiouyäöü]+/g); return Math.max(1, m ? m.length : 1) }
function edRead(ctx) {
  const words = ctx.sents.flat().map(i => ctx.toks[i]), S = Math.max(1, ctx.sents.length), W = Math.max(1, words.length), syl = words.reduce((a, w) => a + edSyll(w), 0);
  const asl = W/S, asw = syl/W, score = edTL() === "en" ? 206.835 - 1.015*asl - 84.6*asw : 180 - asl - 58.5*asw;
  return { asl: Math.round(asl*10)/10, score: Math.round(Math.max(0, Math.min(100, score))) };
}

/* ---------- орфография ---------- */
async function edSpell(tl) {
  if (ED.spell[tl]) return ED.spell[tl];
  return ED.spell[tl] = (async () => {
    if (!window.nspell) await new Promise((ok, no) => { const s = document.createElement("script"); s.src = "lib/nspell.min.js"; s.onload = ok; s.onerror = no; document.head.appendChild(s) });
    const [aff, dic] = await Promise.all([fetch(`data/spell/${tl}.aff`).then(r => r.text()), fetch(`data/spell/${tl}.dic`).then(r => r.text())]);
    return window.nspell(aff, dic);
  })().catch(() => null);
}
function edLev(a, b, max) {
  if (Math.abs(a.length - b.length) > max) return max + 1;
  let p = Array.from({ length: b.length + 1 }, (_, k) => k);
  let pp = null;                                                // + перестановка соседних букв (teh → the) — одна ошибка
  for (let i = 1; i <= a.length; i++) { const c = [i]; let mn = i; for (let j = 1; j <= b.length; j++) { c[j] = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); if (pp && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) c[j] = Math.min(c[j], pp[j - 2] + 1); mn = Math.min(mn, c[j]) } if (mn > max) return max + 1; pp = p; p = c }
  return p[b.length];
}
function edSuggest(dict, sp, w) {             // свои формы словаря (по частоте) + Hunspell
  const lw = w.toLowerCase(), out = new Map();
  const srt = x => [...x].sort().join(""), sw = srt(lw);
  for (const f in dict.F) { if (f[0] !== lw[0] && f[1] !== lw[1]) continue; const d = edLev(lw, f, 2);
    if (d <= 2) { const e = dict.L[dict.F[f]]; out.set(f, (d - (srt(f) === sw ? 0.5 : 0))*1e6 + LVN.indexOf(e[1])*1e5 + (dict.F[f] % 1e5)) } }
  let r = [...out].sort((a, b) => a[1] - b[1]).slice(0, 5).map(x => edCap(w, x[0]));
  if (sp) try { r = r.concat(sp.suggest(w).slice(0, 4)) } catch (e) { }
  return [...new Set(r)].slice(0, 6);
}
function edMisspelled(ctx, sp, i) {
  const w = ctx.toks[i], a = ctx.an[i]; if (!sp || w.length < 3 || /\d/.test(w)) return false;
  if (a && a.e) return false;
  let bad = false; try { bad = !sp.correct(w) && !sp.correct(w.toLowerCase()) && !sp.correct(w[0].toUpperCase() + w.slice(1)) } catch (e) { }
  if (!bad) return false;
  if (/^[A-ZÄÖÜ]/.test(w) && !(ctx.sents.some(s => s[0] === i))) {      // с большой буквы посреди фразы — скорее имя; ошибка, только если есть очень похожее слово
    const lw = w.toLowerCase(); for (const f in ctx.dict.F) if (f.length > 3 && Math.abs(f.length - lw.length) <= 1 && f[0] === lw[0] && edLev(lw, f, 1) <= 1) return true;
    return false;
  }
  return true;
}

/* ---------- «было / стало»: разница по словам (Майерс) ---------- */
function edDiff(a, b) {
  const A = a.split(/(\s+)/), B = b.split(/(\s+)/), n = A.length, m = B.length, max = n + m, v = { 1: 0 }, trace = [];
  outer: for (let d = 0; d <= max; d++) {
    trace.push({ ...v });
    for (let k = -d; k <= d; k += 2) {
      let x = (k === -d || (k !== d && v[k - 1] < v[k + 1])) ? v[k + 1] : v[k - 1] + 1, y = x - k;
      while (x < n && y < m && A[x] === B[y]) { x++; y++ }
      v[k] = x; if (x >= n && y >= m) break outer;
    }
    if (d > 4000) return [["-", a], ["+", b]];
  }
  const ops = []; let x = n, y = m;
  for (let d = trace.length - 1; d >= 0; d--) {
    const vv = trace[d], k = x - y, pk = (k === -d || (k !== d && vv[k - 1] < vv[k + 1])) ? k + 1 : k - 1, px = vv[pk] ?? 0, py = px - pk;
    while (x > px && y > py) { ops.push(["=", A[x - 1]]); x--; y-- }
    if (d > 0) { if (x === px) ops.push(["+", B[y - 1]]); else ops.push(["-", A[x - 1]]) }
    x = px; y = py;
  }
  const res = []; ops.reverse().forEach(([o, s]) => { const l = res[res.length - 1]; if (l && l[0] === o) l[1] += s; else res.push([o, s]) });
  return res;
}

/* ---------- экспорт: .txt и .docx (свой маленький zip без сжатия) ---------- */
function edDownload(name, blob) { const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = name; document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove() }, 500) }
const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0 } return t })();
function edZip(files) {
  const enc = new TextEncoder(), parts = [], cen = []; let off = 0;
  for (const [name, str] of files) {
    const nb = enc.encode(name), db = enc.encode(str); let c = 0xFFFFFFFF; for (const b of db) c = CRC[(c ^ b) & 255] ^ (c >>> 8); c = (c ^ 0xFFFFFFFF) >>> 0;
    const h = new DataView(new ArrayBuffer(30)); h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint32(14, c, true); h.setUint32(18, db.length, true); h.setUint32(22, db.length, true); h.setUint16(26, nb.length, true);
    parts.push(new Uint8Array(h.buffer), nb, db);
    const e = new DataView(new ArrayBuffer(46)); e.setUint32(0, 0x02014b50, true); e.setUint16(4, 20, true); e.setUint16(6, 20, true); e.setUint32(16, c, true); e.setUint32(20, db.length, true); e.setUint32(24, db.length, true); e.setUint16(28, nb.length, true); e.setUint32(42, off, true);
    cen.push(new Uint8Array(e.buffer), nb); off += 30 + nb.length + db.length;
  }
  const cs = cen.reduce((a, b) => a + b.length, 0), end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true); end.setUint16(8, files.length, true); end.setUint16(10, files.length, true); end.setUint32(12, cs, true); end.setUint32(16, off, true);
  return new Blob([...parts, ...cen, new Uint8Array(end.buffer)], { type: "application/vnd.openxmlformats-officedocument.wordprocessingml.document" });
}
function edDocx(title, text) {
  const x = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  const paras = [`<w:p><w:pPr><w:pStyle w:val="Title"/></w:pPr><w:r><w:t xml:space="preserve">${x(title)}</w:t></w:r></w:p>`]
    .concat(text.split(/\n\s*\n/).map(p => `<w:p><w:r><w:rPr><w:sz w:val="24"/></w:rPr><w:t xml:space="preserve">${x(p.replace(/\s*\n\s*/g, " "))}</w:t></w:r></w:p>`));
  return edZip([
    ["[Content_Types].xml", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>`],
    ["_rels/.rels", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>`],
    ["word/document.xml", `<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>${paras.join("")}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134"/></w:sectPr></w:body></w:document>`]]);
}

/* контекст разбора текста: токены, предложения, теги, уровни (rdAnalyse из read.js) */
function edCtx(text, d) {
  const p = edParse(text, d.tag), out = rdAnalyse(d.dict, text).out, an = new Array(p.toks.length).fill(null); let k = 0;
  p.toks.forEach((t, i) => { if (t) an[i] = out[k++] });
  const ctx = Object.assign(p, { an, dict: d.dict, morph: d.morph, simp: d.simp, lex: d.lex, tagModel: d.tag, sent: [] });
  // уровень и перевод — по части речи из разбора (saw: глагол → see A1, сущ. → «пила»; Essen / essen)
  if (d.morph && d.tag) ctx.toks.forEach((t, i) => { if (i % 2 && an[i] && an[i].lv !== "") { const f = edInfo(ctx, i); if (f && f.lv) { an[i] = Object.assign({}, an[i], { lv: f.lv, e: [f.lemma, f.lv, f.ru, f.uk, f.en, (an[i].e || [])[5] || ""], pos: f.pos, info: f }) } } });
  ctx.mwe = d.lex ? edMWE(ctx) : [];
  return ctx;
}

/* ====================== интерфейс редактора ====================== */
const ETX = {
  ru: { tab1: "📖 Чтение", tab2: "✏️ Редактор", target: "Упростить до", go: "🪄 Упростить", undo: "↶", redo: "↷", edit: "✏️ Править", done: "Готово", diff: "⇄ Было / стало",
        acceptAll: "✔ Принять всё", rejectAll: "✖ Вернуть исходник", txt: "⬇ .txt", docx: "⬇ .docx", read: "Читаемость", asl: "слов в предложении", above: "слов выше уровня",
        none: "Надёжной простой замены нет ещё для {n} слов выше {lv} — нажми на выделенное слово: перевод и варианты. ⚠ — как упростить предложение.", noneEasy: "Текст уже на уровне {lv} — менять нечего.", nConn: "связки", nSplit: "разбито предложений", nAct: "пассив → актив",
        ai: "🧠 Пересказать", aiAsk: "Предложения пересказывает ИИ прямо в вашем браузере — текст никуда не отправляется. В первый раз нужно загрузить ≈1 ГБ (потом — из кэша). Лучше по Wi-Fi и на компьютере.", aiYes: "Загрузить и пересказать", aiNo: "Отмена",
        aiLoad: "Загружаю ИИ", aiWork: "🧠 Пересказываю", aiStop: "Остановить", aiDone: "Пересказано предложений: {a} · оставлено как было: {b}", aiNone: "Трудных предложений выше {lv} нет.", aiErr: "ИИ не запустился в этом браузере — попробуйте Chrome на компьютере.", aiCant: "В этом браузере ИИ не работает.", nDone: "Заменено слов", back: "↩ Вернуть как было", own: "Своё слово…", spell: "Орфография: может быть",
        sugg: "Варианты замены", hard: "Трудное место", split: "✂ Разбить на два", active: "↻ Сделать активным", noRule: "Правило не подходит — поправь вручную.", checking: "Проверяю орфографию…",
        issue: { long: "Длинное предложение", passive: "Пассив (действие без того, кто делает)", konj: "Сослагательное наклонение", sub: "Много придаточных", part: "Причастный оборот" },
        tip: { long: "Разбей на два-три коротких.", passive: "Скажи, кто делает: актив читается легче.", konj: "Если можно — скажи прямо, без «бы».", sub: "Вынеси придаточное в отдельное предложение.", part: "Замени оборот придаточным или отдельной фразой." },
        legend: "зелёное — уже заменено · оранжевое — можно заменить (≈ — то же значение по словарю) · красное — проверь написание · ⚠ — трудная фраза", gram: "Грамматика", sure: "Заменить", check: "проверь согласование",
        words: "📚 Слова по уровням", allLv: "🎨 Все уровни", noColor: "○ Без цвета", expr: "Выражения", syn: "Синонимы", lower: "проще", higher: "сложнее", allToTrain: "Все → в тренажёр",
        times: "раз", parts: "в тексте", exprT: "Выражение", oneWord: "Одним словом", allL: "Все", colors: "🎨 Цвета уровней", toLv: "на уровень",
        gloss: "🔤 Подстрочник", aloud: "▶ Вслух", stop: "■ Стоп", bySent: "🧩 По предложениям", sent: "Предложение", slow: "🐢", simpler: "Проще", literal: "Дословно",
        known: "✓ Знаю", unknown: "Не знаю", learn: "🎓 Учить", newW: "＋ Новые слова → в тренажёр", phrase: "＋ Фраза → в тренажёр", trIn: "перевод (можно поправить)", saveB: "Сохранить",
        knownN: "знакомых", none2: "Новых слов нет 👍", hint: "Выдели мышкой или пальцем несколько слов — их можно сразу добавить в тренажёр как фразу." },
  uk: { tab1: "📖 Читання", tab2: "✏️ Редактор", target: "Спростити до", go: "🪄 Спростити", undo: "↶", redo: "↷", edit: "✏️ Правити", done: "Готово", diff: "⇄ Було / стало",
        acceptAll: "✔ Прийняти все", rejectAll: "✖ Повернути оригінал", txt: "⬇ .txt", docx: "⬇ .docx", read: "Читабельність", asl: "слів у реченні", above: "слів вище рівня",
        none: "Надійної простої заміни немає ще для {n} слів вище {lv} — натисни на виділене слово: переклад і варіанти. ⚠ — як спростити речення.", noneEasy: "Текст уже на рівні {lv} — змінювати нічого.", nConn: "зв'язки", nSplit: "розбито речень", nAct: "пасив → актив",
        ai: "🧠 Переказати", aiAsk: "Речення переказує ШІ прямо у вашому браузері — текст нікуди не надсилається. Першого разу треба завантажити ≈1 ГБ (далі — з кешу). Краще через Wi-Fi і на комп'ютері.", aiYes: "Завантажити й переказати", aiNo: "Скасувати",
        aiLoad: "Завантажую ШІ", aiWork: "🧠 Переказую", aiStop: "Зупинити", aiDone: "Переказано речень: {a} · залишено як було: {b}", aiNone: "Важких речень вище {lv} немає.", aiErr: "ШІ не запустився в цьому браузері — спробуйте Chrome на комп'ютері.", aiCant: "У цьому браузері ШІ не працює.", nDone: "Замінено слів", back: "↩ Повернути як було", own: "Своє слово…", spell: "Орфографія: можливо",
        sugg: "Варіанти заміни", hard: "Важке місце", split: "✂ Розбити на два", active: "↻ Зробити активним", noRule: "Правило не підходить — виправ вручну.", checking: "Перевіряю орфографію…",
        issue: { long: "Довге речення", passive: "Пасив (дія без того, хто її робить)", konj: "Умовний спосіб", sub: "Багато підрядних", part: "Дієприкметниковий зворот" },
        tip: { long: "Розбий на два-три коротких.", passive: "Скажи, хто робить: актив читається легше.", konj: "Якщо можна — скажи прямо, без «б».", sub: "Винеси підрядне в окреме речення.", part: "Заміни зворот підрядним чи окремою фразою." },
        legend: "зелене — уже замінено · помаранчеве — можна замінити (≈ — те саме значення за словником) · червоне — перевір написання · ⚠ — важка фраза", gram: "Граматика", sure: "Замінити", check: "перевір узгодження",
        words: "📚 Слова за рівнями", allLv: "🎨 Усі рівні", noColor: "○ Без кольору", expr: "Вирази", syn: "Синоніми", lower: "простіше", higher: "складніше", allToTrain: "Усі → у тренажер",
        times: "раз", parts: "у тексті", exprT: "Вираз", oneWord: "Одним словом", allL: "Усі", colors: "🎨 Кольори рівнів", toLv: "на рівень",
        gloss: "🔤 Підрядник", aloud: "▶ Уголос", stop: "■ Стоп", bySent: "🧩 По реченнях", sent: "Речення", slow: "🐢", simpler: "Простіше", literal: "Дослівно",
        known: "✓ Знаю", unknown: "Не знаю", learn: "🎓 Вчити", newW: "＋ Нові слова → у тренажер", phrase: "＋ Фраза → у тренажер", trIn: "переклад (можна виправити)", saveB: "Зберегти",
        knownN: "знайомих", none2: "Нових слів немає 👍", hint: "Виділи мишкою чи пальцем кілька слів — їх можна одразу додати в тренажер як фразу." } };
const ET = () => ETX[L] || ETX.uk;
const EDS = {};                                   // undo/redo по документам (в памяти вкладки)

async function viewEdit(id) {
  const T = RT(), E = ET(), ds = docsLoad(), d = ds.find(x => x.id === id); if (!d) { location.hash = "#/read"; return }
  if (d.orig == null) { d.orig = d.text; docsSave(ds) }
  const st = EDS[id] = EDS[id] || { undo: [], redo: [], target: d.target || (LVN.indexOf(userCefr()) < 2 ? "A2" : "B1"), mode: "edit" };
  app().innerHTML = head() + `<p class="mute">${T.load}</p>`;
  const tl = edTL(), [dict, [tag, morph, simp, lex]] = await Promise.all([rdDict(), edLoad(tl)]);
  const data = { dict, tag, morph, simp, lex };
  const ctx = edCtx(d.text, data), ctx0 = edCtx(d.orig, data), me = st.target;
  const sp = ED.spell[tl] && await ED.spell[tl];
  // изменения относительно исходника → какие токены «зелёные» и что было
  const ops = edDiff(d.orig, d.text), chg = []; let pos = 0;
  for (let k = 0; k < ops.length; k++) {
    const [o, s] = ops[k];
    if (o === "=") { pos += s.length; continue }
    let del = "", ins = "", a = pos; while (k < ops.length && ops[k][0] !== "=") { if (ops[k][0] === "-") del += ops[k][1]; else { ins += ops[k][1]; pos += ops[k][1].length } k++ } k--;
    chg.push({ a, b: pos, del, ins });
  }
  const offs = []; { let o = 0; ctx.toks.forEach((t, i) => { offs[i] = o; o += t.length }) }
  const chgOf = i => chg.find(c => offs[i] < c.b && offs[i] + ctx.toks[i].length > c.a);
  const r0 = edRead(ctx0), r1 = edRead(ctx), aboveN = ctx.an.filter(a => a && a.lv && above(a.lv, me)).length, allN = ctx.an.filter(a => a && a.lv).length || 1;
  const issues = ctx.sents.map(s => edIssues(ctx, s));
  let html = "";
  if (st.mode === "diff") html = edDiff(d.orig, d.text).map(([o, s]) => o === "=" ? esc(s) : o === "-" ? `<del>${esc(s)}</del>` : `<ins>${esc(s)}</ins>`).join("").replace(/\n/g, "<br>");
  else {
    const sentOf = []; ctx.sents.forEach((s, k) => s.forEach(i => sentOf[i] = k));
    const lastOf = new Set(ctx.sents.map(s => s[s.length - 1]));
    html = ctx.toks.map((t, i) => {
      if (i % 2 === 0) return esc(t).replace(/\n/g, "<br>");
      const a = ctx.an[i] || {}, cls = ["ew"], k = sentOf[i];
      if (a.lv) cls.push("lv-" + a.lv); if (ctx.mwe.some(m => m.idx.includes(i))) cls.push("mw");
      if (chgOf(i)) cls.push("chg");
      else if (a.lv && above(a.lv, me)) { ctx.sent = ctx.sents[k] || []; if (edOptions(ctx, i)) cls.push("sug"); else cls.push("up") }
      if (sp && !chgOf(i) && edMisspelled(ctx, sp, i)) cls.push("spl");
      if (issues[k] && issues[k].length) cls.push("hs");
      return `<span class="${cls.join(" ")}" data-i="${i}">${esc(t)}</span>${lastOf.has(i) && issues[k] && issues[k].length ? `<button class="hsi" data-s="${k}" title="${esc(issues[k].map(x => E.issue[x]).join(", "))}">⚠</button>` : ""}`;
    }).join("");
  }
  const lvBtns = ["A1", "A2", "B1", "B2", "C1"].map(l => `<button class="seg ${me === l ? "on" : ""}" data-t="${l}">${l}</button>`).join("");
  app().innerHTML = head() + `<div class="rdhead"><a href="#/read/${id}" class="chip">←</a><b class="rdt">${esc(d.title)}</b></div>
    <div class="row rdtabs"><a class="tog" href="#/read/${id}">${E.tab1}</a><span class="tog on">${E.tab2}</span></div>
    <div class="edbar"><span class="mute">${E.target}</span>${lvBtns}<button class="main" id="eg">${E.go}</button><button class="tog" id="eai">${E.ai}</button>
      <button class="ghost" id="eu" ${st.undo.length ? "" : "disabled"}>${E.undo}</button><button class="ghost" id="er" ${st.redo.length ? "" : "disabled"}>${E.redo}</button></div>
    <div class="edbar"><button class="tog ${st.mode === "text" ? "on" : ""}" id="et">${E.edit}</button><button class="tog ${st.mode === "diff" ? "on" : ""}" id="ed">${E.diff}</button>
      ${d.text !== d.orig ? `<button class="ghost" id="ea">${E.acceptAll}</button><button class="ghost" id="ex">${E.rejectAll}</button>` : ""}
      <span style="flex:1"></span><button class="ghost" id="e1">${E.txt}</button><button class="ghost" id="e2">${E.docx}</button></div>
    <div class="edstat"><span>${E.read}: <b>${r0.score}</b>${d.text !== d.orig ? ` → <b class="${r1.score >= r0.score ? "good" : "bad"}">${r1.score}</b>` : ""}/100</span>
      <span>Ø ${r1.asl} ${E.asl}</span><span>${Math.round(ctx0.an.filter(a => a && a.lv && above(a.lv, me)).length*100/(ctx0.an.filter(a => a && a.lv).length || 1))}%${d.text !== d.orig ? ` → <b>${Math.round(aboveN*100/allN)}%</b>` : ""} ${E.above} ${me}</span></div>
    ${st.mode === "text" ? `<textarea id="etx" class="edta">${esc(d.text)}</textarea><button class="main big" id="es">${E.done}</button>`
      : `<div class="rdtext edtext ${st.mode} ${st.colors === false ? "" : "colors"}" id="erx">${html}</div><p class="mute small">${E.legend} · <a href="#" id="ecol">${E.colors}</a></p>`}
    <div class="wpop" id="wpop"></div><p class="mute src">Universal Dependencies · WordNet · OpenThesaurus · Wiktionary · Hunspell (LibreOffice) · CEFR-J</p>`;
  const commit = (text, msg) => { if (text === d.text) { if (msg) toast(msg); return } st.undo.push(d.text); st.redo = []; d.text = text; d.target = st.target; docsSave(ds); if (msg) toast(msg); viewEdit(id) };
  // уровень = сразу «упростить до него» (раньше нужно было ещё нажать «Упростить», и выбор после нажатия ничего не менял)
  $$(".seg[data-t]").forEach(b => b.onclick = () => { st.target = b.dataset.t; d.target = st.target; docsSave(ds); simplify() });
  const simplify = () => {
    const ctx = edCtx(d.text, data);
    const r = edSimplifyAll(d.text, data, st.target), parts = [r.n && `${E.nDone}: ${r.n}`, r.conn && `${E.nConn}: ${r.conn}`, r.act && `${E.nAct}: ${r.act}`, r.split && `${E.nSplit}: ${r.split}`].filter(Boolean);
    if (parts.length) { commit(r.text, parts.join(" · ")); return }
    const left = ctx.an.filter(a => a && a.lv && above(a.lv, st.target)).length;
    toast(left ? E.none.replace("{n}", left).replace("{lv}", st.target) : E.noneEasy.replace("{lv}", st.target));
    if (!parts.length) viewEdit(id);
  };
  $("#eg").onclick = simplify;
  $("#eai").onclick = () => aiStart(d, data, st.target, (text, msg) => { if (text !== d.text) { st.undo.push(d.text); st.redo = []; d.text = text; d.target = st.target; docsSave(ds) } viewEdit(id); if (msg) toast(msg) }, E);
  $("#eu").onclick = () => { if (!st.undo.length) return; st.redo.push(d.text); d.text = st.undo.pop(); docsSave(ds); viewEdit(id) };
  $("#er").onclick = () => { if (!st.redo.length) return; st.undo.push(d.text); d.text = st.redo.pop(); docsSave(ds); viewEdit(id) };
  $("#et").onclick = () => { st.mode = st.mode === "text" ? "edit" : "text"; viewEdit(id) };
  $("#ed").onclick = () => { st.mode = st.mode === "diff" ? "edit" : "diff"; viewEdit(id) };
  if ($("#es")) $("#es").onclick = () => { st.mode = "edit"; commit($("#etx").value) };
  if ($("#ea")) $("#ea").onclick = () => { d.orig = d.text; docsSave(ds); viewEdit(id) };
  if ($("#ex")) $("#ex").onclick = () => commit(d.orig);
  $("#e1").onclick = () => edDownload((d.title || "text").slice(0, 40) + ".txt", new Blob([d.text], { type: "text/plain;charset=utf-8" }));
  $("#e2").onclick = () => edDownload((d.title || "text").slice(0, 40) + ".docx", edDocx(d.title || "", d.text));
  if (!sp && st.mode === "edit") { const n = $(".edstat"); n.insertAdjacentHTML("beforeend", `<span class="mute" id="esp">${E.checking}</span>`); edSpell(tl).then(s => { if (s && location.hash.endsWith(id + "/edit")) viewEdit(id); else if ($("#esp")) $("#esp").remove() }) }
  if ($("#ecol")) $("#ecol").onclick = ev => { ev.preventDefault(); st.colors = st.colors === false; viewEdit(id) };
  const pop = $("#wpop"), close = () => pop.classList.remove("on");
  const box = $("#erx"); if (!box || st.mode !== "edit") return;
  box.onclick = e => {
    const hb = e.target.closest(".hsi");
    if (hb) {                                                         // трудное предложение
      const k = +hb.dataset.s, s = ctx.sents[k], is = issues[k];
      const fs = edSplit(ctx, s), ac = is.includes("passive") ? edActive(ctx, s) : null;
      pop.innerHTML = `<div class="wcard"><button class="x" id="wx">✕</button><b>⚠ ${E.hard}</b>${is.map(x => `<p><b>${E.issue[x]}</b> — <span class="mute">${E.tip[x]}</span></p>`).join("")}
        <div class="row">${fs ? `<button class="main" id="hs1">${E.split}</button>` : ""}${ac ? `<button class="main" id="hs2">${E.active}</button>` : ""}${!fs && !ac ? `<span class="mute">${E.noRule}</span>` : ""}</div>
        ${ac ? `<p class="mute small">→ ${esc(ac.text.slice(offs[s[0]], offs[s[0]] + 160))}</p>` : ""}</div>`;
      pop.classList.add("on"); $("#wx").onclick = close;
      if ($("#hs1")) $("#hs1").onclick = () => { close(); commit(edApply(ctx.toks, fs)) };
      if ($("#hs2")) $("#hs2").onclick = () => { close(); commit(ac.text) };
      return;
    }
    const sp_ = e.target.closest(".ew"); if (!sp_) return;
    const i = +sp_.dataset.i, w = ctx.toks[i], a = ctx.an[i] || {}, c = chgOf(i), k = ctx.sents.findIndex(s => s.includes(i));
    ctx.sent = ctx.sents[k] || []; const o = edOptions(ctx, i);
    say(w);
    const m = ctx.mwe.find(m => m.idx.includes(i)), mo = m ? edMWEOpts(ctx, m) : [];
    const byLv = {}; (o ? o.alts : []).forEach((x, n) => { const f = edReplace(ctx, i, x, o); (byLv[x.lv] = byLv[x.lv] || []).push(f ? `<button class="alt ${x.tr ? "best" : ""}" data-n="${n}">${x.tr ? "≈ " : ""}${esc(f[i] || x.s)}</button>` : `<button class="alt warn" disabled title="${E.check}">${esc(x.s === "*" ? x.lem : x.s)}</button>`) });
    const alts = LVN.filter(l => byLv[l]).map(l => `<div class="altrow"><span class="lvb lv-${l}">${E.toLv} ${l}</span>${byLv[l].join("")}</div>`).join("");
    const spl = sp && sp_.classList.contains("spl") ? edSuggest(dict, sp, w) : [];
    pop.innerHTML = `<div class="wcard"><button class="x" id="wx">✕</button>${edWordCard(ctx, i)}
      ${mo.length ? `<p class="mute">${E.exprT} → ${E.oneWord}:</p><div class="alts">${mo.map((x, n) => `<button class="alt best" data-m="${n}">${esc(x.s)} <small class="lvb lv-${x.lv}">${x.lv}</small></button>`).join("")}</div>` : ""}
      ${c ? `<p class="mute">«${esc(c.del.trim() || "—")}» → «${esc(c.ins.trim() || "—")}»</p><button class="ghost" id="wb">${E.back}</button>` : ""}
      ${spl.length ? `<p class="mute">${E.spell}:</p><div class="alts">${spl.map(s => `<button class="alt sp">${esc(s)}</button>`).join("")}</div>` : ""}
      ${alts ? `<p class="mute">${E.sugg}:</p>${alts}` : ""}
      <div class="row" style="margin-top:8px"><input id="wo" placeholder="${E.own}" style="flex:1"><button class="ghost" id="wok">✓</button></div></div>`;
    $$(".alt[data-m]").forEach(b => b.onclick = () => { close(); commit(edApply(ctx.toks, mo[+b.dataset.m].fix)) });
    pop.classList.add("on"); $("#wx").onclick = close;
    if ($("#wb")) $("#wb").onclick = () => { close(); commit(d.text.slice(0, c.a) + c.del + d.text.slice(c.b)) };
    $$(".alt[data-n]").forEach(b => b.onclick = () => { const x = o.alts[+b.dataset.n], f = edReplace(ctx, i, x, o); if (f) { close(); commit(edApply(ctx.toks, f)) } });
    $$(".alt.sp").forEach(b => b.onclick = () => { close(); commit(edApply(ctx.toks, { [i]: b.textContent })) });
    $("#wok").onclick = () => { const v = $("#wo").value.trim(); if (v) { close(); commit(edApply(ctx.toks, { [i]: v })) } };
  };
}


/* ---------- слово по части речи ---------- */
function edLI(dict) { if (!dict.LI) { dict.LI = {}; dict.L.forEach((r, k) => { if (!(r[0] in dict.LI)) dict.LI[r[0]] = k }) } return dict.LI }
const UPL = { NOUN: "N", PROPN: "N", VERB: "V", AUX: "V", ADJ: "A", ADV: "A" };
function edInfo(ctx, i) {
  const { toks, tag, morph, dict, lex } = ctx, w = toks[i], lw = w.toLowerCase(), t = tag[i], de = edTL() === "de", LI = edLI(dict);
  const up = t === "PROPN" ? "NOUN" : t === "AUX" ? "VERB" : t, letter = UPL[t];
  let lemma = null; const sk = edSepLemma(ctx, i); if (sk) lemma = sk[0];
  if (!letter) {                                                  // служебные слова: лемма = форма, перевод — по части речи
    const pe = lex && lex.P && lex.P[lw] && lex.P[lw][up]; if (!pe) return null;
    const k = dict.F[lw], e = k === undefined ? null : dict.L[k];
    return { lemma: w === "I" ? "I" : lw, pos: up, ru: pe[0], uk: pe[1], en: e ? e[4] : "", lv: pe[2] };
  }
  if (!lemma && morph && letter) {
    const rs = (morph.f[lw] || []).filter(r => r[1] === letter || (letter === "V" && r[1] === "X"));
    const lems = [...new Set(rs.map(r => de ? (dict.L[r[0]] || [])[0] : r[0]).filter(Boolean))];
    const lvOf = l => { const k = LI[l] ?? dict.F[l.toLowerCase()]; return k === undefined ? 9 : LVN.indexOf(dict.L[k][1]) };
    lemma = lems.sort((a, b) => lvOf(a) - lvOf(b))[0] || null;
  }
  if (!lemma) return null;
  const pe = lex && lex.P && lex.P[lemma] && lex.P[lemma][up];
  const k = LI[lemma] ?? dict.F[lemma.toLowerCase()], e = k === undefined ? null : dict.L[k];
  if (!e && !pe) return null;
  return { lemma, pos: up, ru: pe ? pe[0] : e[2], uk: pe ? pe[1] : e[3], en: e ? e[4] : "", lv: pe ? pe[2] : e[1], sep: !!sk };
}

/* ---------- устойчивые выражения, в том числе с разрывом (turn … off, nimmt … in Kauf, make up his mind) ---------- */
const POSS = /^(my|your|his|her|its|our|their|one's|mein|dein|sein|ihr|unser|euer|ihre?)(e|en|em|er|es)?$/i;
const REFL = /^(myself|yourself|himself|herself|itself|ourselves|yourselves|themselves|oneself|mich|dich|sich|uns|euch|mir|dir)$/i;
const PHW = /^(someone|somebody|something|sb|sth|jemand|jemanden|jemandem|jemandes|etwas|etw\.?)$/i;
function edMWEIndex(ctx) {
  const tl = edTL(); if (ED.mwe[tl]) return ED.mwe[tl];
  const { lex, morph, dict } = ctx, by = new Map(), pats = [], de = tl === "de";
  const isV = w => (morph.f[w] || []).some(r => r[1] === "V" && (de ? (dict.L[r[0]] || [])[0] === w : r[0] === w) && (de ? /Inf/.test(r[2]) : /VB\b|VB$|VB\|/.test(r[2] + "|")));
  lex.X.forEach((x, id) => {
    const ws = x[0].split(" ").map(w => w.toLowerCase()); if (ws.length < 2) return;
    if (!de && !(x[1] || x[2])) return;                                  // en: только выражения с переводом
    let v = null, vpos = -1;
    if (!de && isV(ws[0])) { v = ws[0]; vpos = 0 } else if (de && isV(ws[ws.length - 1])) { v = ws[ws.length - 1]; vpos = ws.length - 1 }
    const seq = ws.map((w, k) => k === vpos ? null : PHW.test(w) ? { t: "PH" } : w === "sich" || w === "oneself" ? { t: "R" } : /^(one's|seinen|seine|seinem|seiner)$/.test(w) ? { t: "PO" } : { t: "L", w }).filter(Boolean);
    while (seq.length && seq[0].t !== "L") seq.shift();
    if (!seq.length || (!v && seq.filter(x => x.t === "L").length < 2)) return;
    const p = { id, v, seq, refl: ws.includes("sich") || ws.includes("oneself") }; pats.push(p);
    const a = seq[0].w; if (!by.has(a)) by.set(a, []); by.get(a).push(p);
  });
  return ED.mwe[tl] = { by, pats };
}
function edMWE(ctx) {
  if (!ctx.lex || !ctx.lex.X || !ctx.morph) return [];
  const { toks, tag, morph, dict, lex } = ctx, de = edTL() === "de", ix = edMWEIndex(ctx), res = [], used = new Set();
  const vLem = i => (morph.f[toks[i].toLowerCase()] || []).filter(r => r[1] === "V" || r[1] === "X").map(r => de ? (dict.L[r[0]] || [])[0] : r[0]);
  for (const s of ctx.sents) {
    const W = s.map(i => toks[i].toLowerCase()), found = [];
    // клауза: до запятой/точки с запятой
    const cl = []; let c = 0; s.forEach((i, k) => { cl[k] = c; if (/[,;:]/.test(toks[i + 1] || "")) c++ });
    for (let p = 0; p < s.length; p++) {
      for (const pt of (ix.by.get(W[p]) || [])) {
        let q = p, ok = true, idx = [];
        for (let j = 0; j < pt.seq.length && ok; j++) {
          const it = pt.seq[j];
          if (it.t === "L") { if (W[q] === it.w) { idx.push(s[q]); q++ } else ok = false }
          else if (it.t === "PO") { if (POSS.test(W[q] || "")) { idx.push(s[q]); q++ } else ok = false }
          else if (it.t === "R") { if (REFL.test(W[q] || "")) { idx.push(s[q]); q++ } else if (!de) ok = false }
          else { const nx = pt.seq[j + 1]; if (!nx) { q++; continue } let g = 1; while (g <= 4 && W[q + g] !== nx.w) g++; if (g > 4) ok = false; else q += g }
        }
        if (!ok) continue;
        let vi = -1;
        if (pt.v) {
          if (de) { for (let k = 0; k < s.length; k++) if (cl[k] === cl[p] && !idx.includes(s[k]) && vLem(s[k]).includes(pt.v)) { vi = k; break } }
          else for (let k = p - 1; k >= Math.max(0, p - 5); k--) { if (vLem(s[k]).includes(pt.v)) { vi = k; break } if (cl[k] !== cl[p]) break }
          if (vi < 0) continue;
          if (!de && p - vi > 1 && pt.seq.length === 1 && !/VPART|ADV/.test(tag[s[p]])) continue;     // частица после дополнения — не предлог
          idx.unshift(s[vi]);
        }
        if (de && pt.refl && !s.some((i, k) => cl[k] === cl[p] && REFL.test(W[k]))) continue;
        found.push({ x: lex.X[pt.id], idx, v: vi >= 0 ? s[vi] : null, gap: vi >= 0 && Math.abs(p - vi) > 1 });
      }
    }
    found.sort((a, b) => b.idx.length - a.idx.length || (a.x[3] < b.x[3] ? -1 : 1));
    for (const f of found) { if (f.idx.some(i => used.has(i))) continue; f.idx.forEach(i => used.add(i)); res.push(f) }
  }
  return res;
}
/* замена выражения одним словом: глагол — в той же форме, остальные слова выражения уходят */
function edMWEOpts(ctx, m) {
  const X = ctx.simp && ctx.simp.X; if (!X || !m.v) return [];
  const e = m.x[0], de = edTL() === "de";
  const cs = X[e] || X[e.replace(/^(etwas|jemanden) /, "")] || X[e.replace(/^(to )/, "")] || [];
  if (de && /\bsich\b/.test(e)) return [];
  return cs.map(([c, lv]) => { const f = edMWEFix(ctx, m, c); return f ? { s: f[m.v], lem: c, lv, fix: f } : null }).filter(Boolean);
}
function edMWEFix(ctx, m, cand) {
  const { toks, morph, dict } = ctx, de = edTL() === "de", vw = toks[m.v].toLowerCase(), fix = {};
  if (de) {
    const LI = edLI(dict), ci = LI[cand]; if (ci === undefined) return null;
    const vl = m.x[0].split(" ").pop(), r = (morph.f[vw] || []).find(r => r[1] === "V" && (dict.L[r[0]] || [])[0] === vl); if (!r) return null;
    const codes = r[2].split("|"), forms = new Set(codes.map(c => edVerbForm(ctx, ci, c)));
    if (forms.size !== 1 || forms.has(null)) return null;
    fix[m.v] = edCap(toks[m.v], [...forms][0]);
  } else {
    const rs = (morph.f[vw] || []).filter(r => r[1] === "V"), tags = [...new Set(rs.flatMap(r => r[2].split("|")))];
    let tg = tags.length === 1 ? tags[0] : null;
    if (!tg) {                                                // put / set / cut: время — по соседям
      const pv = (toks[m.v - 2] || "").toLowerCase(), pv2 = (toks[m.v - 4] || "").toLowerCase();
      tg = /^(to|will|would|can|could|should|must|may|might|do|does|did|let|n't)$/.test(pv) ? "VB" : /^(has|have|had|been|be|is|are|was|were|being)$/.test(pv) || /^(has|have|had)$/.test(pv2) ? "VBN" : tags.includes("VBD") ? "VBD" : tags[0];
    }
    const f = edEnForm(ctx, cand, tg) || (tg === "VB" || tg === "VBP" ? cand : null); if (!f) return null;
    fix[m.v] = edCap(toks[m.v], f);
  }
  m.idx.forEach(i => { if (i !== m.v) fix[i] = "" });
  return fix;
}


/* ---------- карточка слова (чтение и редактор): выражение, часть речи, перевод, грамматика, синонимы всех уровней ---------- */
function edSyn(ctx, lemma, pos) {
  const { lex, dict } = ctx, LI = edLI(dict), out = new Map();
  for (const [w, lv] of ((lex && lex.S && (lex.S[lemma + "|" + pos] || lex.S[lemma + "|" + (pos === "ADV" ? "ADJ" : pos)])) || [])) out.set(w, lv);
  return [...out].map(([w, lv]) => { const k = LI[w] ?? dict.F[w.toLowerCase()], e = k === undefined ? null : dict.L[k]; return { w, lv: e ? e[1] : lv, tr: e ? ((L === "ru" ? e[2] || e[3] : e[3] || e[2]) || e[4] || "").split(",")[0] : "" } })
    .sort((a, b) => LVN.indexOf(a.lv) - LVN.indexOf(b.lv));
}
function edWordCard(ctx, i, o = {}) {
  const T = RT(), E = ET(), g = gl(), a = ctx.an[i] || {}, w = ctx.toks[i], f = a.info || {}, e = a.e;
  let h = "";
  const m = ctx.mwe.find(m => m.idx.includes(i));
  if (m) { const tr = (L === "ru" ? m.x[1] || m.x[2] : m.x[2] || m.x[1]);
    h += `<div class="mwcard"><small class="mute">${E.exprT}${m.gap ? " ↔" : ""}</small><div><b class="de">${esc(m.x[0])}</b> <span class="lvb lv-${m.x[3]}">${m.x[3]}</span></div>
      <div class="wtr">${esc(tr || m.x[4] || "")}</div>${tr && m.x[4] && tl0() === "en" ? `<div class="mute small">${esc(m.x[4])}</div>` : ""}<div class="mute small">${E.parts}: ${m.idx.map(k => esc(ctx.toks[k])).join(" … ")}</div>
      ${o.own ? (o.own.has(m.x[0]) ? `<small class="mute">✓ ${T.added}</small>` : `<button class="ghost" id="wxadd">＋ ${T.toTrain.replace(/^＋\s*/, "")}</button>`) : ""}</div>` }
  if (!e) return h + `<b class="de">${esc(w)}</b><p class="mute">${T.noTr}</p>`;
  const [lem, lv, ru, uk, en, simp0] = e, tr = (L === "ru" ? ru || uk : uk || ru) || en, pos = a.pos || ctx.tag[i];
  const sk = edSepLemma(ctx, i), gram = edGrammar(ctx.morph, ctx.dict, w, ctx.tag[i], { sepKey: sk ? w.toLowerCase() + "|" + ctx.toks[sk[2]].toLowerCase() : null });
  const syn = edSyn(ctx, lem, pos === "PROPN" ? "NOUN" : pos === "AUX" ? "VERB" : pos), L0 = LVN.indexOf(lv);
  h += `<div><b class="de">${esc(lem)}</b> <span class="lvb lv-${lv}">${T.lvl[lv] || lv}</span> <small class="mute">${esc(g[pos] || pos || "")}</small>${a.part ? ` <small class="mute">(${T.part})</small>` : ""}</div>
    <div class="wtr">${esc(tr || T.noTr)}</div>
    ${gram.length ? `<div class="gram"><small class="mute">${E.gram}</small>${gram.map(x => `<div>${esc(x)}</div>`).join("")}</div>` : ""}
    ${syn.length ? `<div class="syn"><small class="mute">${E.syn}</small><div>${syn.map(x => `<span class="sy lv-${x.lv}" title="${esc(x.tr)}">${LVN.indexOf(x.lv) < L0 ? "↓" : LVN.indexOf(x.lv) > L0 ? "↑" : "="} ${esc(x.w)} <small>${x.lv}</small></span>`).join("")}</div></div>` : (simp0 ? `<div class="mute">${T.easier}: <b class="de">${esc(simp0)}</b></div>` : "")}
    ${o.own ? `<div class="row" style="margin-top:8px">${sayBtn(lem)}<button class="tog ${edKnown().has(lem) ? "on" : ""}" id="wkn">${E.known}</button><span style="flex:1"></span>${o.own.has(lem) ? `<span class="mute">✓ ${T.added}</span>` : `<button class="main" id="wadd">${T.toTrain}</button>`}</div>` : ""}`;
  return h;
}
const tl0 = () => edTL();

/* ---------- «Слова по уровням»: каждое слово текста — по уровням, с переводом и синонимами любого уровня ---------- */
async function viewWords(id, only) {
  const T = RT(), E = ET(), g = gl(), ds = docsLoad(), d = ds.find(x => x.id === id); if (!d) { location.hash = "#/read"; return }
  app().innerHTML = head() + `<p class="mute">${T.load}</p>`;
  const tl = edTL(), dict = await rdDict(), [tag, morph, simp, lex] = await edLoad(tl);
  const ctx = edCtx(d.text, { dict, tag, morph, simp, lex }), byK = new Map();
  ctx.toks.forEach((t, i) => { if (!(i % 2)) return; const a = ctx.an[i]; if (!a || !a.lv || !a.e) return;
    const pos = a.pos || ctx.tag[i], k = a.e[0] + "|" + pos; if (!byK.has(k)) byK.set(k, { i, lem: a.e[0], pos, lv: a.lv, e: a.e, n: 0 }); byK.get(k).n++ });
  const items = [...byK.values()], own = new Set((P.own || []).map(o => o.lemma)), kn = edKnown();
  const tab = only || "all", lvs = [...LVN, "x"].filter(l => items.some(x => x.lv === l));
  const row = x => { const tr = (L === "ru" ? x.e[2] || x.e[3] : x.e[3] || x.e[2]) || x.e[4] || "", syn = edSyn(ctx, x.lem, x.pos === "PROPN" ? "NOUN" : x.pos === "AUX" ? "VERB" : x.pos), L0 = LVN.indexOf(x.lv);
    ctx.sent = ctx.sents.find(s => s.includes(x.i)) || []; const op = edOptions(ctx, x.i); const low = op ? op.alts.map(a => ({ w: a.lem, lv: a.lv })) : [];
    const all = new Map(); low.concat(syn).forEach(s => { if (s.w !== x.lem && !all.has(s.w)) all.set(s.w, s.lv) });
    const chips = [...all].sort((a, b) => LVN.indexOf(a[1]) - LVN.indexOf(b[1])).map(([w, lv]) => `<span class="sy lv-${lv}">${LVN.indexOf(lv) < L0 ? "↓" : LVN.indexOf(lv) > L0 ? "↑" : "="} ${esc(w)} <small>${lv}</small></span>`).join("");
    return `<div class="wl lv-${x.lv}"><div class="wlh"><b class="de">${esc(x.lem)}</b> <small class="mute">${esc(g[x.pos] || x.pos)}</small>${x.n > 1 ? ` <small class="mute">×${x.n}</small>` : ""}<span style="flex:1"></span>
      <button class="tog wk ${kn.has(x.lem) ? "on" : ""}" data-l="${esc(x.lem)}">${E.known}</button>${own.has(x.lem) ? `<small class="mute">✓</small>` : `<button class="ghost wa" data-k="${esc(x.lem + "|" + x.pos)}">＋</button>`}</div><div class="wtr">${esc(tr)}</div>${chips ? `<div class="syn">${chips}</div>` : ""}</div>` };
  let body = "";
  if (tab === "X") body = ctx.mwe.length ? ctx.mwe.map(m => { const tr = (L === "ru" ? m.x[1] || m.x[2] : m.x[2] || m.x[1]), op = edMWEOpts(ctx, m);
      return `<div class="wl lv-${m.x[3]}"><div class="wlh"><b class="de">${esc(m.x[0])}</b> <span class="lvb lv-${m.x[3]}">${m.x[3]}</span></div><div class="wtr">${esc(tr || m.x[4] || "")}</div>
        <div class="mute small">${E.parts}: ${m.idx.map(k => esc(ctx.toks[k])).join(" … ")}</div>${op.length ? `<div class="syn">${op.map(o => `<span class="sy lv-${o.lv}">↓ ${esc(o.lem)} <small>${o.lv}</small></span>`).join("")}</div>` : ""}</div>` }).join("") : `<p class="mute">—</p>`;
  else for (const l of lvs) { if (tab !== "all" && tab !== l) continue; const xs = items.filter(x => x.lv === l).sort((a, b) => a.lem.localeCompare(b.lem));
    body += `<h3 class="wlhd lv-${l}">${T.lvl[l]} · ${xs.length} <button class="ghost wall" data-l="${l}">${E.allToTrain}</button></h3>` + xs.map(row).join("") }
  app().innerHTML = head() + `<div class="rdhead"><a href="#/read/${id}" class="chip">←</a><b class="rdt">${esc(d.title)}</b></div>
    <div class="row rdtabs"><a class="tog" href="#/read/${id}">${E.tab1}</a><a class="tog" href="#/read/${id}/edit">${E.tab2}</a><span class="tog on">${E.words}</span></div>
    <div class="lvtabs"><a class="tog ${tab === "all" ? "on" : ""}" href="#/read/${id}/words">${E.allL}</a>${lvs.map(l => `<a class="tog lvt lv-${l} ${tab === l ? "on" : ""}" href="#/read/${id}/words/${l}">${T.lvl[l]} ${items.filter(x => x.lv === l).length}</a>`).join("")}
      ${ctx.mwe.length ? `<a class="tog mwchip ${tab === "X" ? "on" : ""}" href="#/read/${id}/words/X">${E.expr} ${ctx.mwe.length}</a>` : ""}</div>
    <p class="mute small">↓ ${E.lower} · ↑ ${E.higher}</p><div class="wlist">${body}</div>`;
  const sentenceOf = i => { const s = ctx.sents.find(s => s.includes(i)) || [i]; return ctx.toks.slice(s[0], s[s.length - 1] + 2).join("").trim().slice(0, 160) };
  $$(".wa").forEach(b => b.onclick = () => { const x = byK.get(b.dataset.k); if (x && ownAdd(x.e, sentenceOf(x.i))) { b.outerHTML = `<small class="mute">✓</small>`; toast("＋1 · " + T.own) } });
  $$(".wk").forEach(b => b.onclick = () => { edSetKnown(b.dataset.l, b.classList.toggle("on")) });
  $$(".wall").forEach(b => b.onclick = () => { let n = 0; items.filter(x => x.lv === b.dataset.l && !kn.has(x.lem)).forEach(x => { if ((x.e[2] || x.e[3]) && ownAdd(x.e, sentenceOf(x.i))) n++ }); toast(`＋${n} · ${T.own}`); viewWords(id, only) });
}


/* ====================== учебные инструменты «Чтива» ====================== */
/* «Знаю»: личный список знакомых слов (по языку) — их не подсвечиваем, не подписываем и не отправляем в тренажёр */
function edKnown() { P.known = P.known || {}; const tl = edTL(); P.known[tl] = P.known[tl] || []; return new Set(P.known[tl]) }
function edSetKnown(lem, on) { const tl = edTL(), k = edKnown(); on ? k.add(lem) : k.delete(lem); P.known[tl] = [...k]; save(); if (typeof cloudSave === "function") cloudSave() }
/* короткий перевод слова для подстрочника и «дословно» (первый вариант, без скобок) */
function edGloss(ctx, i) {
  const m = ctx.mwe.find(m => m.idx.includes(i));
  if (m) { if (m.idx[0] !== i) return "↔"; const t = (L === "ru" ? m.x[1] || m.x[2] : m.x[2] || m.x[1]) || m.x[4] || ""; return t.split(/[,;]/)[0].replace(/\s*\(.*?\)/g, "").trim() }
  const a = ctx.an[i]; if (!a || !a.e) return "";
  return ((L === "ru" ? a.e[2] || a.e[3] : a.e[3] || a.e[2]) || a.e[4] || "").split(/[,;]/)[0].replace(/\s*\(.*?\)/g, "").trim();
}
/* чтение вслух по предложениям с подсветкой */
const EDV = { run: false };
function edSpeak(text, rate, end) {
  if (!edSpeak.nov && voPlay(text, edTL(), "f", (rate || .9) < .8 ? .75 : 1, end, () => { edSpeak.nov = 1; edSpeak(text, rate, end); edSpeak.nov = 0 })) return;
  if (!window.speechSynthesis) { end && end(); return }
  try { const tl = edTL(), v = voBest(tl);
    const u = new SpeechSynthesisUtterance(text); u.lang = tl === "en" ? "en-US" : "de-DE"; if (v) u.voice = v; u.rate = rate || .9; u.onend = u.onerror = () => end && end(); speechSynthesis.speak(u) } catch (e) { end && end() }
}
function edAloud(ctx, root, from, btn) {
  const E = ET(); if (EDV.run) { EDV.run = false; shush(); return }
  EDV.run = true; if (btn) btn.textContent = E.stop;
  const step = k => {
    $$(".rd-now").forEach(x => x.classList.remove("rd-now"));
    if (!EDV.run || k >= ctx.sents.length) { EDV.run = false; if (btn) btn.textContent = E.aloud; return }
    const s = ctx.sents[k]; s.forEach(i => { const el = root.querySelector(`[data-i="${i}"]`); if (el) el.classList.add("rd-now") });
    const el0 = root.querySelector(`[data-i="${s[0]}"]`); if (el0) el0.scrollIntoView({ block: "center", behavior: "smooth" });
    edSpeak(ctx.toks.slice(s[0], s[s.length - 1] + 1).join(""), .9, () => step(k + 1));
  };
  shush(); step(from || 0);
}
/* выделенный кусок текста → фраза в тренажёр (перевод — из подстрочника, ученик может поправить) */
function edPhraseAdd(ctx, root, pop, onDone) {
  const E = ET(), T = RT(), sel = window.getSelection(); if (!sel || sel.isCollapsed) return false;
  const ids = [...root.querySelectorAll("[data-i]")].filter(el => sel.containsNode(el, true)).map(el => +el.dataset.i).filter(i => i % 2).sort((a, b) => a - b);
  if (ids.length < 2 || ids.length > 12) return false;
  const phrase = ctx.toks.slice(ids[0], ids[ids.length - 1] + 1).join("").replace(/\s+/g, " ").trim(), gl = ids.filter(i => !/DET|PUNCT/.test(ctx.tag[i])).map(i => edGloss(ctx, i)).filter(x => x && x !== "↔").join(" ");
  const lv = ids.map(i => (ctx.an[i] || {}).lv).filter(l => LVN.includes(l)).sort((a, b) => LVN.indexOf(b) - LVN.indexOf(a))[0] || "B1";
  const s = ctx.sents.find(s => s.includes(ids[0])) || ids, sent = ctx.toks.slice(s[0], s[s.length - 1] + 2).join("").trim().slice(0, 160);
  pop.innerHTML = `<div class="wcard"><button class="x" id="wx">✕</button><b class="de">${esc(phrase)}</b> <span class="lvb lv-${lv}">${lv}</span>
    <p class="mute small">${E.trIn}</p><input id="phtr" value="${esc(gl)}" style="width:100%"><div class="row" style="margin-top:8px">${sayBtn(phrase)}<span style="flex:1"></span><button class="main" id="phok">${E.saveB}</button></div></div>`;
  pop.classList.add("on"); $("#wx").onclick = () => pop.classList.remove("on");
  $("#phok").onclick = () => { const tr = $("#phtr").value.trim(); ownAdd([phrase, lv, tr, tr, ""], sent); pop.classList.remove("on"); toast("＋1 · " + T.own); sel.removeAllRanges(); onDone && onDone() };
  return true;
}
/* подстрочник: перевод над словом (незнакомые и выше уровня — или все) */
function edRuby(ctx, i, html, me, known) {
  const a = ctx.an[i]; if (!a || !a.e || known.has(a.e[0]) || !(a.lv && above(a.lv, me) || ctx.mwe.some(m => m.idx[0] === i))) return html;
  const g = edGloss(ctx, i); return g && g !== "↔" ? `<ruby>${html}<rt>${esc(g)}</rt></ruby>` : html;
}

/* ---------- «По предложениям»: одно предложение — оригинал, проще, дословно, выражения, трудные места ---------- */
async function viewSent(id, k) {
  const T = RT(), E = ET(), ds = docsLoad(), d = ds.find(x => x.id === id); if (!d) { location.hash = "#/read"; return }
  if (!$(".sentv")) app().innerHTML = head() + `<p class="mute">${T.load}</p>`;
  const tl = edTL(), dict = await rdDict(), [tag, morph, simp, lex] = await edLoad(tl), me = userCefr(), known = edKnown();
  const ctx = edCtx(d.text, { dict, tag, morph, simp, lex }), N = ctx.sents.length; k = Math.max(0, Math.min(N - 1, +k || 0)); d.pos = k; docsSave(ds);
  const s = ctx.sents[k], a = s[0], b = s[s.length - 1], own = new Set((P.own || []).map(o => o.lemma));
  const words = s.map(i => { const x = ctx.an[i] || {}, cls = ["rw"]; if (x.lv && !(x.e && known.has(x.e[0]))) cls.push("lv-" + x.lv); if (ctx.mwe.some(m => m.idx.includes(i))) cls.push("mw"); return [i, `<span class="${cls.join(" ")}" data-i="${i}">${esc(ctx.toks[i])}</span>`] });
  const orig = ctx.toks.slice(a, b + 2).map((t, n) => (a + n) % 2 ? (words.find(w => w[0] === a + n) || [0, esc(t)])[1] : esc(t)).join("");
  // проще: замены редактора внутри предложения + переделки (разбить, актив)
  const r = simp ? edSimplify(ctx, me) : { fix: {} }, fx = {}; Object.keys(r.fix).forEach(i => { if (+i >= a && +i <= b + 1) fx[i] = r.fix[i] });
  const sub = [""].concat(ctx.toks.slice(a, b + 2)), inS = f => { const o = {}; for (const i in f) if (+i >= a - 1 && +i <= b + 1) o[+i - a + 1] = f[i]; return edApply(sub, o).trim() };   // только это предложение
  const full = ctx.toks.join(""), off = ctx.toks.slice(0, a).join("").length, slen = ctx.toks.slice(a, b + 2).join("").length;
  const simpT = inS(fx);
  const is = edIssues(ctx, s), act = is.includes("passive") ? edActive(ctx, s) : null, spl = edSplit(ctx, s);
  const alt = []; if (act) alt.push(act.text.slice(off, off + slen + act.text.length - full.length).trim()); if (spl) alt.push(inS(spl));
  for (const m of ctx.mwe.filter(m => m.idx.some(i => s.includes(i)))) { const op = edMWEOpts(ctx, m).sort((x, y) => LVN.indexOf(x.lv) - LVN.indexOf(y.lv))[0];   // выражение → одним словом
    if (op) alt.push(inS(Object.assign({}, fx, op.fix))) }
  const lit = s.map(i => `<span class="lit"><b>${esc(ctx.toks[i])}</b><small>${esc(edGloss(ctx, i)) || "·"}</small></span>`).join("");
  const mws = ctx.mwe.filter(m => m.idx.some(i => s.includes(i)));
  const news = s.filter(i => { const x = ctx.an[i]; return x && x.e && x.lv && above(x.lv, me) && !known.has(x.e[0]) && !own.has(x.e[0]) && (x.e[2] || x.e[3]) });
  const textOf = ctx.toks.slice(a, b + 1).join("");
  app().innerHTML = head() + `<div class="sentv"><div class="rdhead"><a href="#/read/${id}" class="chip">←</a><b class="rdt">${E.sent} ${k + 1} / ${N}</b></div>
    <div class="row navrow"><button class="ghost" id="sp" ${k ? "" : "disabled"}>◀</button><button class="ghost" id="s1">🔊</button><button class="ghost" id="s2">${E.slow}</button><button class="ghost" id="sn" ${k < N - 1 ? "" : "disabled"}>▶</button></div>
    <div class="rdtext v-all sbig" id="rtx">${orig}</div>
    ${simpT.trim() !== textOf.trim() || alt.length ? `<div class="sbox"><small class="mute">🪄 ${E.simpler}</small>${simpT.trim() !== textOf.trim() ? `<div>${esc(simpT)}</div>` : ""}${alt.map(x => `<div>${esc(x)}</div>`).join("")}</div>` : ""}
    <div class="sbox"><small class="mute">${E.literal}</small><div class="lits">${lit}</div></div>
    ${mws.length ? `<div class="sbox"><small class="mute">${E.expr}</small>${mws.map(m => `<div><b class="de">${esc(m.x[0])}</b> — ${esc((L === "ru" ? m.x[1] || m.x[2] : m.x[2] || m.x[1]) || m.x[4] || "")} <small class="mute">(${m.idx.map(i => esc(ctx.toks[i])).join(" … ")})</small></div>`).join("")}</div>` : ""}
    ${is.length ? `<div class="sbox"><small class="mute">⚠</small>${is.map(x => `<div><b>${E.issue[x]}</b> — <span class="mute">${E.tip[x]}</span></div>`).join("")}</div>` : ""}
    <button class="main big" id="snew" ${news.length ? "" : "disabled"}>${news.length ? E.newW + " · " + news.length : E.none2}</button>
    <p class="mute small">${E.hint}</p><div class="wpop" id="wpop"></div></div>`;
  const go = n => { location.hash = `#/read/${id}/sent/${n}` };
  $("#sp").onclick = () => go(k - 1); $("#sn").onclick = () => go(k + 1);
  $("#s1").onclick = () => { shush(); edSpeak(textOf, .95) }; $("#s2").onclick = () => { shush(); edSpeak(textOf, .6) };
  const sentence = textOf.trim().slice(0, 160);
  $("#snew").onclick = () => { let n = 0; news.forEach(i => { if (ownAdd(ctx.an[i].e, sentence)) n++ }); toast(`＋${n} · ${T.own}`); viewSent(id, k) };
  document.onkeydown = e => { if (!location.hash.includes("/sent/")) { document.onkeydown = null; return } if (e.key === "ArrowRight" && k < N - 1) go(k + 1); if (e.key === "ArrowLeft" && k) go(k - 1) };
  edCardBind(ctx, $("#rtx"), $("#wpop"), own, () => viewSent(id, k));
}
/* общий обработчик: тап по слову → карточка; выделение нескольких слов → фраза в тренажёр */
function edCardBind(ctx, root, pop, own, refresh) {
  const T = RT();
  root.onmouseup = root.ontouchend = () => setTimeout(() => edPhraseAdd(ctx, root, pop, refresh), 30);
  root.onclick = e => {
    if (window.getSelection && !window.getSelection().isCollapsed) return;
    const sp = e.target.closest(".rw"); if (!sp) return; const i = +sp.dataset.i;
    $$(".rw.sel").forEach(x => x.classList.remove("sel")); sp.classList.add("sel"); say(ctx.toks[i]);
    const m = ctx.mwe.find(m => m.idx.includes(i)); if (m) m.idx.forEach(k => { const el = root.querySelector(`.rw[data-i="${k}"]`); if (el) el.classList.add("sel") });
    pop.innerHTML = `<div class="wcard"><button class="x" id="wx">✕</button>${edWordCard(ctx, i, { own })}</div>`;
    pop.classList.add("on"); $("#wx").onclick = () => { pop.classList.remove("on"); $$(".rw.sel").forEach(x => x.classList.remove("sel")) };
    const a = ctx.an[i], s = ctx.sents.find(s => s.includes(i)) || [i], sent = ctx.toks.slice(s[0], s[s.length - 1] + 2).join("").trim().slice(0, 160);
    if ($("#wadd")) $("#wadd").onclick = () => { if (a && a.e && ownAdd(a.e, sent)) { own.add(a.e[0]); $("#wadd").outerHTML = `<span class="mute">✓ ${T.added}</span>` } };
    if ($("#wxadd")) $("#wxadd").onclick = () => { const x = m.x; if (ownAdd([x[0], x[3], x[1] || x[4], x[2] || x[1] || x[4], x[4]], sent)) { own.add(x[0]); $("#wxadd").outerHTML = `<small class="mute">✓ ${T.added}</small>` } };
    if ($("#wkn")) $("#wkn").onclick = () => { const on = $("#wkn").classList.toggle("on"); edSetKnown(a.e[0], on); sp.classList.toggle("kn", on) };
  };
}
