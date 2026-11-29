/* «Чтиво» · редактор: разбор частей речи, грамматика формы, безопасное упрощение (с согласованием), трудные конструкции,
   простые переделки предложений, орфография, читаемость, «было/стало», экспорт. Без ИИ — свои модели и словари:
   tag_*.json (перцептрон на Universal Dependencies), morph_*.json (Викисловарь / lemminflect), simp_*.json (WordNet, OpenThesaurus),
   spell/*.aff|dic (Hunspell, nspell). Сборка данных: tools/reader/{tagger,morph,simplify,levels}.py. Проверка: node tools/reader/test_edit.js */
const ED = { tag: {}, morph: {}, simp: {}, spell: {} };
const edGet = async (k, url) => { if (!(url in ED[k])) ED[k][url] = fetch(url).then(r => r.ok ? r.json() : null).catch(() => null); return ED[k][url] };
const edTL = () => (typeof P !== "undefined" && P && P.tl) || "de";
const edLoad = tl => Promise.all([edGet("tag", `data/read/tag_${tl}.json`), edGet("morph", `data/read/morph_${tl}.json`), edGet("simp", `data/read/simp_${tl}.json`)]);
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
    for (const [li, pos, code] of (morph.f[lw] || []).slice(0, 4)) {
      const lem = dict.L[li][0];
      if (pos === "N") {
        const cs = morph.cells.filter((c, k) => code & (1 << k)).map(c => { const [a, b] = c.split("."); return `${g[a]} ${g[b]}` });
        const n = morph.n[lem]; lines.push(`${lem} — ${g.N}${n ? ` (${n[0].split("/").map(x => g[x === "N" ? "Nn" : x]).join(", ")}${n[1] ? `; ${g.pl} ${n[1]}` : ""})` : ""}: ${cs.join(" · ")}`);
      } else if (pos === "V") {
        const v = morph.v[lem]; lines.push(`${lem} — ${g.V}: ${code.split("|").map(edCell).join(" · ")}${v ? ` · ${v[0] ? g.aux + " " + v[0] : ""}${v[1] ? " · " + g.sep : ""}${v[2] ? " · " + v[2].split("/").map(x => g[{ transitive: "tr", intransitive: "intr", reflexive: "refl" }[x]]).join(", ") : ""}` : ""}`);
      } else lines.push(`${lem} — ${g.A}: ${code.split("/").map(x => g[x] || x).join(", ")}`);
    }
  } else {
    for (const [lem, pos, tags] of (morph.f[lw] || []).slice(0, 3)) lines.push(`${lem} — ${g[{ N: "NOUN", V: "VERB", A: "ADJ", X: "AUX" }[pos] || pos] || pos}: ${tags.split("|").map(t => g[t] || t).join(" · ")}`);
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
  if (!groups) { const ks = Object.keys(ent); if (ks.length === 1 && !t) groups = ent[ks[0]]; else return null }
  const words = new Set(sent.map(k => toks[k].toLowerCase()));
  let best = 0, bestSc = -1, second = 0;
  groups.forEach((gr, k) => { const sig = (gr[gr.length - 1].sig || "").split(" "); const sc = sig.filter(x => x && x.length > 3 && words.has(x)).length;
    if (sc > bestSc) { second = Math.max(second, bestSc); bestSc = sc; best = k } else second = Math.max(second, sc) });
  const nsyn = ent[up + "#"] || 1;                          // сколько значений у слова: многозначное меняем сами только по контексту
  const sure = (groups.length === 1 && nsyn <= 2) || (bestSc >= 2 && second === 0) || (bestSc >= 1 && second === 0 && nsyn <= 3);
  const alts = []; groups.forEach((gr, k) => gr.slice(0, -1).forEach(a => alts.push({ s: a[0], lem: a[1], lv: a[2], g: a[3], cells: a[4], best: k === best })));
  // то же значение? — переводы исходного слова и замены (ru/uk) пересекаются
  const e0 = (ctx.an[i] && ctx.an[i].e) || null, sk = edSepLemma(ctx, i), src = sk ? (dict.L[dict.F[sk[0].toLowerCase()]] || e0) : e0;
  for (const a of alts) { const r = dict.F[a.lem.toLowerCase()], e1 = r !== undefined ? dict.L[r] : null; a.tr = !!(src && e1 && edSameMeaning(src, e1)) }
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
  return t0 === t1 || (t0 === "NOUN" && t1 === "PROPN");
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
  for (const f in dict.F) { if (f[0] !== lw[0] && f[1] !== lw[1]) continue; const d = edLev(lw, f, 2); if (d <= 2) out.set(f, d*100000 + dict.F[f]) }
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
  return Object.assign(p, { an, dict: d.dict, morph: d.morph, simp: d.simp, tagModel: d.tag, sent: [] });
}

/* ====================== интерфейс редактора ====================== */
const ETX = {
  ru: { tab1: "📖 Чтение", tab2: "✏️ Редактор", target: "Упростить до", go: "🪄 Упростить", undo: "↶", redo: "↷", edit: "✏️ Править", done: "Готово", diff: "⇄ Было / стало",
        acceptAll: "✔ Принять всё", rejectAll: "✖ Вернуть исходник", txt: "⬇ .txt", docx: "⬇ .docx", read: "Читаемость", asl: "слов в предложении", above: "слов выше уровня",
        none: "Простых замен не нашлось — посмотри подсказки (оранжевые) и трудные места ⚠.", nDone: "Заменено слов", back: "↩ Вернуть как было", own: "Своё слово…", spell: "Орфография: может быть",
        sugg: "Варианты замены", hard: "Трудное место", split: "✂ Разбить на два", active: "↻ Сделать активным", noRule: "Правило не подходит — поправь вручную.", checking: "Проверяю орфографию…",
        issue: { long: "Длинное предложение", passive: "Пассив (действие без того, кто делает)", konj: "Сослагательное наклонение", sub: "Много придаточных", part: "Причастный оборот" },
        tip: { long: "Разбей на два-три коротких.", passive: "Скажи, кто делает: актив читается легче.", konj: "Если можно — скажи прямо, без «бы».", sub: "Вынеси придаточное в отдельное предложение.", part: "Замени оборот придаточным или отдельной фразой." },
        legend: "зелёное — уже заменено · оранжевое — можно заменить (≈ — то же значение по словарю) · красное — проверь написание · ⚠ — трудная фраза", gram: "Грамматика", sure: "Заменить", check: "проверь согласование" },
  uk: { tab1: "📖 Читання", tab2: "✏️ Редактор", target: "Спростити до", go: "🪄 Спростити", undo: "↶", redo: "↷", edit: "✏️ Правити", done: "Готово", diff: "⇄ Було / стало",
        acceptAll: "✔ Прийняти все", rejectAll: "✖ Повернути оригінал", txt: "⬇ .txt", docx: "⬇ .docx", read: "Читабельність", asl: "слів у реченні", above: "слів вище рівня",
        none: "Простих замін не знайшлося — глянь підказки (помаранчеві) і важкі місця ⚠.", nDone: "Замінено слів", back: "↩ Повернути як було", own: "Своє слово…", spell: "Орфографія: можливо",
        sugg: "Варіанти заміни", hard: "Важке місце", split: "✂ Розбити на два", active: "↻ Зробити активним", noRule: "Правило не підходить — виправ вручну.", checking: "Перевіряю орфографію…",
        issue: { long: "Довге речення", passive: "Пасив (дія без того, хто її робить)", konj: "Умовний спосіб", sub: "Багато підрядних", part: "Дієприкметниковий зворот" },
        tip: { long: "Розбий на два-три коротких.", passive: "Скажи, хто робить: актив читається легше.", konj: "Якщо можна — скажи прямо, без «б».", sub: "Винеси підрядне в окреме речення.", part: "Заміни зворот підрядним чи окремою фразою." },
        legend: "зелене — уже замінено · помаранчеве — можна замінити (≈ — те саме значення за словником) · червоне — перевір написання · ⚠ — важка фраза", gram: "Граматика", sure: "Замінити", check: "перевір узгодження" } };
const ET = () => ETX[L] || ETX.uk;
const EDS = {};                                   // undo/redo по документам (в памяти вкладки)

async function viewEdit(id) {
  const T = RT(), E = ET(), ds = docsLoad(), d = ds.find(x => x.id === id); if (!d) { location.hash = "#/read"; return }
  if (d.orig == null) { d.orig = d.text; docsSave(ds) }
  const st = EDS[id] = EDS[id] || { undo: [], redo: [], target: d.target || (LVN.indexOf(userCefr()) < 2 ? "A2" : "B1"), mode: "edit" };
  app().innerHTML = head() + `<p class="mute">${T.load}</p>`;
  const tl = edTL(), [dict, [tag, morph, simp]] = await Promise.all([rdDict(), edLoad(tl)]);
  const data = { dict, tag, morph, simp };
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
      if (chgOf(i)) cls.push("chg");
      else if (a.lv && above(a.lv, me)) { ctx.sent = ctx.sents[k] || []; if (edOptions(ctx, i)) cls.push("sug"); else cls.push("up") }
      if (sp && !chgOf(i) && edMisspelled(ctx, sp, i)) cls.push("spl");
      if (issues[k] && issues[k].length) cls.push("hs");
      return `<span class="${cls.join(" ")}" data-i="${i}">${esc(t)}</span>${lastOf.has(i) && issues[k] && issues[k].length ? `<button class="hsi" data-s="${k}" title="${esc(issues[k].map(x => E.issue[x]).join(", "))}">⚠</button>` : ""}`;
    }).join("");
  }
  const lvBtns = ["A2", "B1", "B2"].map(l => `<button class="seg ${me === l ? "on" : ""}" data-t="${l}">${l}</button>`).join("");
  app().innerHTML = head() + `<div class="rdhead"><a href="#/read/${id}" class="chip">←</a><b class="rdt">${esc(d.title)}</b></div>
    <div class="row rdtabs"><a class="tog" href="#/read/${id}">${E.tab1}</a><span class="tog on">${E.tab2}</span></div>
    <div class="edbar"><span class="mute">${E.target}</span>${lvBtns}<button class="main" id="eg">${E.go}</button>
      <button class="ghost" id="eu" ${st.undo.length ? "" : "disabled"}>${E.undo}</button><button class="ghost" id="er" ${st.redo.length ? "" : "disabled"}>${E.redo}</button></div>
    <div class="edbar"><button class="tog ${st.mode === "text" ? "on" : ""}" id="et">${E.edit}</button><button class="tog ${st.mode === "diff" ? "on" : ""}" id="ed">${E.diff}</button>
      ${d.text !== d.orig ? `<button class="ghost" id="ea">${E.acceptAll}</button><button class="ghost" id="ex">${E.rejectAll}</button>` : ""}
      <span style="flex:1"></span><button class="ghost" id="e1">${E.txt}</button><button class="ghost" id="e2">${E.docx}</button></div>
    <div class="edstat"><span>${E.read}: <b>${r0.score}</b>${d.text !== d.orig ? ` → <b class="${r1.score >= r0.score ? "good" : "bad"}">${r1.score}</b>` : ""}/100</span>
      <span>Ø ${r1.asl} ${E.asl}</span><span>${Math.round(ctx0.an.filter(a => a && a.lv && above(a.lv, me)).length*100/(ctx0.an.filter(a => a && a.lv).length || 1))}%${d.text !== d.orig ? ` → <b>${Math.round(aboveN*100/allN)}%</b>` : ""} ${E.above} ${me}</span></div>
    ${st.mode === "text" ? `<textarea id="etx" class="edta">${esc(d.text)}</textarea><button class="main big" id="es">${E.done}</button>`
      : `<div class="rdtext edtext ${st.mode}" id="erx">${html}</div><p class="mute small">${E.legend}</p>`}
    <div class="wpop" id="wpop"></div><p class="mute src">Universal Dependencies · WordNet · OpenThesaurus · Wiktionary · Hunspell (LibreOffice) · CEFR-J</p>`;
  const commit = (text, msg) => { if (text === d.text) { if (msg) toast(msg); return } st.undo.push(d.text); st.redo = []; d.text = text; d.target = st.target; docsSave(ds); if (msg) toast(msg); viewEdit(id) };
  $$(".seg[data-t]").forEach(b => b.onclick = () => { st.target = b.dataset.t; d.target = st.target; docsSave(ds); viewEdit(id) });
  $("#eg").onclick = () => { const r = edSimplify(ctx, st.target); r.n ? commit(r.text, `${E.nDone}: ${r.n}`) : toast(E.none) };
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
    const sk = edSepLemma(ctx, i);
    const gram = edGrammar(morph, dict, w, ctx.tag[i], { sepKey: sk ? w.toLowerCase() + "|" + ctx.toks[sk[2]].toLowerCase() : null });
    const e0 = a.e, tr = e0 ? ((L === "ru" ? e0[2] || e0[3] : e0[3] || e0[2]) || e0[4]) : "";
    const alts = o ? o.alts.map((x, n) => { const f = edReplace(ctx, i, x, o); return f ? `<button class="alt ${x.tr ? "best" : ""}" data-n="${n}">${x.tr ? "≈ " : ""}${esc(f[i] || x.s)} <small class="lvb lv-${x.lv}">${x.lv}</small></button>` : `<button class="alt warn" disabled title="${E.check}">${esc(x.s === "*" ? x.lem : x.s)} <small>${x.lv}</small></button>` }).join("") : "";
    const spl = sp && sp_.classList.contains("spl") ? edSuggest(dict, sp, w) : [];
    pop.innerHTML = `<div class="wcard"><button class="x" id="wx">✕</button><div><b class="de">${esc(w)}</b> ${a.lv ? `<span class="lvb lv-${a.lv}">${T.lvl[a.lv]}</span>` : ""} ${tr ? `<span class="wtr">— ${esc(tr)}</span>` : ""}</div>
      ${gram.length ? `<div class="gram"><small class="mute">${E.gram}</small>${gram.map(g => `<div>${esc(g)}</div>`).join("")}</div>` : ""}
      ${c ? `<p class="mute">«${esc(c.del.trim() || "—")}» → «${esc(c.ins.trim() || "—")}»</p><button class="ghost" id="wb">${E.back}</button>` : ""}
      ${spl.length ? `<p class="mute">${E.spell}:</p><div class="alts">${spl.map(s => `<button class="alt sp">${esc(s)}</button>`).join("")}</div>` : ""}
      ${alts ? `<p class="mute">${E.sugg}:</p><div class="alts">${alts}</div>` : ""}
      <div class="row" style="margin-top:8px"><input id="wo" placeholder="${E.own}" style="flex:1"><button class="ghost" id="wok">✓</button></div></div>`;
    pop.classList.add("on"); $("#wx").onclick = close;
    if ($("#wb")) $("#wb").onclick = () => { close(); commit(d.text.slice(0, c.a) + c.del + d.text.slice(c.b)) };
    $$(".alt[data-n]").forEach(b => b.onclick = () => { const x = o.alts[+b.dataset.n], f = edReplace(ctx, i, x, o); if (f) { close(); commit(edApply(ctx.toks, f)) } });
    $$(".alt.sp").forEach(b => b.onclick = () => { close(); commit(edApply(ctx.toks, { [i]: b.textContent })) });
    $("#wok").onclick = () => { const v = $("#wo").value.trim(); if (v) { close(); commit(edApply(ctx.toks, { [i]: v })) } };
  };
}
