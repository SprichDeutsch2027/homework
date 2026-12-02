/* Сборка морфологии Sprich-Kern: node tools/mo_build.js /home/claude/mo
   Вход: gold_de.json, gold_en.json (tools/mo_prep_de.py, tools/mo_prep_en.py — таблицы форм Викисловаря для лемм словаря сайта).
   1) учит модель окончаний (какой род/мн.ч./формы у слов с таким концом) — на 90 % слов, проверяет на 10 % (догадка для незнакомых слов);
   2) переучивает на всех словах и пишет words/data/mo/<de|en>/model.json;
   3) для каждого слова пишет только то, что модель и правила не угадали (m00..mff.json);
   4) проверяет: развёртывание записей = таблицы Викисловаря (отчёт в tools/mo_report.txt). */
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, ".."), M = require(path.join(ROOT, "morph.js"));
const SRC = process.argv[2] || "/home/claude/mo";
const trH = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0 } return h };
const REP = [];
const log = (...a) => { const s = a.join(" "); console.log(s); REP.push(s) };

/* ---------- модель окончаний ---------- */
function train(items, maxN = 7, minCnt = 2) {          // items: [слово, [поля]] → {окончание: поля}, только где ответ меняется
  const cnt = {};
  for (const [w, y] of items) { const L = w.toLowerCase(), key = JSON.stringify(y);
    for (let n = 0; n <= Math.min(maxN, L.length); n++) { const s = L.slice(L.length - n); (cnt[s] = cnt[s] || {})[key] = (cnt[s][key] || 0) + 1 } }
  const best = s => { const c = cnt[s]; let b = null, bn = 0, tot = 0; for (const k in c) { tot += c[k]; if (c[k] > bn) { bn = c[k]; b = k } } return [b, bn, tot] };
  const S = {}, keys = Object.keys(cnt).sort((a, b) => a.length - b.length);
  for (const s of keys) {
    const [b, , tot] = best(s); if (tot < minCnt && s !== "") continue;
    let p = s.slice(1), par = null; while (true) { if (S[p] !== undefined) { par = S[p]; break } if (!p) break; p = p.slice(1) }
    if (s === "" || JSON.stringify(par) !== b) S[s] = JSON.parse(b);
  }
  return S;
}
function evalModel(S, items, pos, tl) {
  const save = M.model[tl]; M.model[tl] = Object.assign({}, save, { [pos]: S });
  let ok = 0; for (const [w, y] of items) if (JSON.stringify(M.predict(tl, pos, w)) === JSON.stringify(y)) ok++;
  M.model[tl] = save; return ok / items.length;
}
const split = items => { const tr = [], te = []; items.forEach((x, i) => (trH(x[0]) % 10 === 0 ? te : tr).push(x)); return [tr, te] };

/* ================= DE ================= */
const G = JSON.parse(fs.readFileSync(path.join(SRC, "gold_de.json")));
const first = a => a && a.length ? a[0] : null;
// существительные: [род, код род.п., код мн.ч.]
const genPref = a => { if (!a || !a.length) return null; const es = a.find(x => /es$/.test(x) && a.includes(x.slice(0, -2) + "s")); return es || a[0] };   // des Freundes, а не des Freunds
for (const o of Object.values(G.noun)) if (o.c.genS) { const g = genPref(o.c.genS); o.c.genS = [g, ...o.c.genS.filter(x => x !== g)] }
const NI = Object.entries(G.noun).map(([w, o]) => [w, [o.g, M.code(w, first(o.c.genS) || w), o.c.nomP ? M.code(w, first(o.c.nomP)) : "-"]]);
// глаголы: [p2, p3, прет., конъюнктив II, прич. II, вспом.] — коды от основы без отделяемой приставки
const VI = [], VREC = {};
for (const [w, o] of Object.entries(G.verb)) {
  const p = o.parts, f = k => first(p[k]); const sep = M.deSplit(w, f("p3")), base = w.slice(sep.length);
  const cut = x => x ? x.trim().split(/\s+/)[0] : null;
  const pp = f("pp"), ppB = pp && sep && pp.startsWith(sep) ? pp.slice(sep.length) : pp;
  const aux = (p.aux || []).includes("sein") ? ((p.aux || []).includes("haben") ? "hs" : "s") : "h";
  const y = [cut(f("p2")), cut(f("p3")), cut(f("prt")), cut(f("k2")) || cut(f("prt"))].map(x => x ? M.code(base, x) : "").concat([ppB ? M.ppCode(base, ppB) : "", aux]);
  if (ppB && M.deVerb(base, {}).pt2 === ppB) y[4] = "";            // Partizip II по правилу (ge- + основа + -t) — модели запоминать не нужно
  VI.push([base, y]); VREC[w] = { sep, base, y, p1: cut(f("p1")), imp: cut(f("imp")) };
}
// прилагательные: [код сравн., код основы превосх.]
const AI = Object.entries(G.adj).map(([w, o]) => { const d = o.deg; const sup = d.superlative && d.superlative.replace(/^am\s+/, "").replace(/en$/, "");
  return [w, [d.comparative ? M.code(w, d.comparative) : "-", sup ? M.code(w, sup) : "-"]] });

const model = {};
for (const [pos, items, name] of [["N", NI, "сущ. (род + род.п. + мн.ч. вместе)"], ["V", VI, "глаголы (5 основных форм + вспом.)"], ["A", AI, "прил. (степени)"]]) {
  const [tr, te] = split(items); const S = train(tr);
  log(`DE модель ${name}: угадано целиком на отложенных 10 % — ${(100 * evalModel(S, te, pos, "de")).toFixed(1)} % (${te.length} слов)`);
  if (pos === "N") { M.model.de = { N: S }; let g = 0, pl = 0; for (const [w, y] of te) { const pr = M.predict("de", "N", w); if (pr[0] === y[0]) g++; if (pr[2] === y[2]) pl++ } M.model.de = null;
    log(`   из них род: ${(100 * g / te.length).toFixed(1)} %, множественное: ${(100 * pl / te.length).toFixed(1)} %`) }
  if (pos === "V") { M.model.de = { V: S }; const ok = [0, 0, 0, 0, 0, 0]; for (const [w, y] of te) { const pr = M.predict("de", "V", w) || []; y.forEach((v, i) => { if (pr[i] === v) ok[i]++ }) } M.model.de = null;
    log("   по полям: " + ["du", "er", "Präteritum", "Konj. II", "Partizip II", "haben/sein"].map((n, i) => `${n} ${(100 * ok[i] / te.length).toFixed(0)} %`).join(", ")) }
  model[pos] = train(items);
}
M.model.de = model;
const DIR = path.join(ROOT, "words/data/mo/de"); fs.mkdirSync(DIR, { recursive: true });
fs.writeFileSync(path.join(DIR, "model.json"), JSON.stringify(model));
log(`DE модель: ${Object.values(model).reduce((a, s) => a + Object.keys(s).length, 0)} окончаний, ${(fs.statSync(path.join(DIR, "model.json")).size / 1024).toFixed(0)} КБ`);

// записи + проверка
const SH = {}, put = (k, r) => { const b = "m" + (trH(k) % 256).toString(16).padStart(2, "0"); ((SH[b] = SH[b] || Object.create(null))[k] = SH[b][k] || []).push(r) };
const st = {}; const tick = (k, ok) => { st[k] = st[k] || [0, 0]; st[k][0]++; if (ok) st[k][1]++ };
const trim = r => { while (r.length > 1 && (r[r.length - 1] === "" || r[r.length - 1] == null || (typeof r[r.length - 1] === "object" && !Object.keys(r[r.length - 1]).length))) r.pop(); return r };
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
let nOv = 0;
for (const [w, y] of NI) {
  const pr = M.predict("de", "N", w); const r = ["N", y[0] === pr[0] ? "" : y[0], y[1] === pr[1] ? "" : y[1], y[2] === pr[2] ? "" : y[2]];
  const C = G.noun[w].c, P = M.expand("de", w.toLowerCase(), r), o = {};
  for (const k of M.CELLS_N) if (C[k] && !C[k].includes(P.c[k])) o[k] = C[k][0];
  if (Object.keys(o).length) { r[4] = o; nOv++ }
  const P2 = M.expand("de", w.toLowerCase(), trim(r.slice())); for (const k of M.CELLS_N) if (C[k]) tick("N", C[k].includes(P2.c[k]));
  put(w.toLowerCase(), trim(r));
}
for (const [w, v] of Object.entries(VREC)) {
  const pr = M.predict("de", "V", v.base) || [];
  const r = ["V", v.sep, "", ...v.y.slice(0, 4).map((c, i) => c === pr[i] ? "" : c), "", v.y[4] === pr[4] ? "" : v.y[4], v.y[5] === pr[5] ? "" : v.y[5]];
  // r: [V, sep, p1, p2, p3, prt, k2, imp, pp, aux]
  let P = M.expand("de", w, r);
  if (v.p1 && P.c["pres.indicative.fs"] !== v.sep + v.p1 && !(G.verb[w].t["pres.indicative.fs"] || []).includes(P.c["pres.indicative.fs"])) r[2] = M.code(v.base, v.p1);
  const impT = G.verb[w].t["imp.s"] || []; if (v.imp && !impT.includes(P.c["imp.s"]) && !(v.imp + (v.sep ? " " + v.sep : "") === P.c["imp.s"])) r[7] = M.code(v.base, v.imp);
  P = M.expand("de", w, r); const o = {};
  for (const [k, vals] of Object.entries(G.verb[w].t)) if (P.c[k] !== undefined && !vals.includes(P.c[k])) o[k] = vals[0];
  if (Object.keys(o).length) { r[10] = o; nOv++ }
  const P2 = M.expand("de", w, trim(r.slice())); for (const [k, vals] of Object.entries(G.verb[w].t)) if (P2.c[k] !== undefined) tick("V", vals.includes(P2.c[k]));
  put(w, trim(r));
}
for (const [w, y] of AI) {
  const pr = M.predict("de", "A", w); const r = ["A", y[0] === pr[0] ? "" : y[0], y[1] === pr[1] ? "" : y[1]];
  let P = M.expand("de", w, r);
  const T = G.adj[w].t; const att = (T["pos.strong.nom.f"] || [])[0];     // «hohe», «dunkle» — основа для окончаний
  if (att && P.c["pos.strong.nom.f"] !== att && /e$/.test(att)) { r[3] = M.code(w, att.slice(0, -1)); P = M.expand("de", w, r) }
  const o = {}; for (const [k, vals] of Object.entries(T)) if (P.c[k] !== undefined && !vals.includes(P.c[k])) o[k] = vals[0];
  if (Object.keys(o).length) { r[4] = o; nOv++ }
  const P2 = M.expand("de", w, trim(r.slice())); for (const [k, vals] of Object.entries(T)) if (P2.c[k] !== undefined) tick("A", vals.includes(P2.c[k]));
  put(w, trim(r));
}
for (const f of fs.readdirSync(DIR)) if (/^m[0-9a-f]{2}\.json$/.test(f)) fs.unlinkSync(path.join(DIR, f));
let bytes = 0; for (const [b, d] of Object.entries(SH)) { const s = JSON.stringify(d); bytes += s.length; fs.writeFileSync(path.join(DIR, b + ".json"), s) }
for (const [k, [n, ok]] of Object.entries(st)) log(`DE проверка ${k}: ${n} форм, совпало с Викисловарем ${(100 * ok / n).toFixed(2)} %`);
log(`DE записей: ${NI.length} сущ., ${VI.length} гл., ${AI.length} прил.; с поправками ${nOv}; ${(bytes / 1024 / 1024).toFixed(2)} МБ в ${Object.keys(SH).length} файлах`);

/* ================= EN ================= */
const E = JSON.parse(fs.readFileSync(path.join(SRC, "gold_en.json")));
const DIRE = path.join(ROOT, "words/data/mo/en"); fs.mkdirSync(DIRE, { recursive: true });
for (const f of fs.readdirSync(DIRE)) if (/^m[0-9a-f]{2}\.json$/.test(f)) fs.unlinkSync(path.join(DIRE, f));
const SE = {}, putE = (k, r) => { const b = "m" + (trH(k) % 256).toString(16).padStart(2, "0"); ((SE[b] = SE[b] || Object.create(null))[k] = SE[b][k] || []).push(r) };
const ste = {}; const ticke = (k, ok) => { ste[k] = ste[k] || [0, 0]; ste[k][0]++; if (ok) ste[k][1]++ };
const good = a => (a || []).filter(x => x && x !== "-");
for (const [w, o] of Object.entries(E.noun)) { const pl = good(o.pl); const r = ["N"];
  if (o.unc && !pl.length) r[1] = "-"; else if (pl.length && pl[0] !== M.enPlural(w)) r[1] = M.code(w, pl[0]);
  if (pl.length) ticke("N", pl.includes(M.expand("en", w, r).c.pl)); putE(w, r) }
for (const [w, o] of Object.entries(E.verb)) { const r = ["V"], T0 = M.enVerb(w);
  const want = { s: good(o.s), past: good(o.past), pp: good(o.pp), ing: good(o.ing) };
  [["s", 1], ["past", 2], ["pp", 3], ["ing", 4]].forEach(([k, i]) => { if (want[k].length && want[k][0] !== T0[k]) r[i] = M.code(w, want[k][0]) });
  if (!r[3] && r[2] && want.pp.length && !want.pp.includes(M.decode(w, r[2]))) r[3] = M.code(w, want.pp[0]);
  if (r[2] && !r[3] && want.pp.length && want.pp.includes(T0.pp) && T0.pp !== M.decode(w, r[2])) r[3] = M.code(w, T0.pp);
  for (let i = 1; i < r.length; i++) if (r[i] === undefined) r[i] = "";
  const T = M.expand("en", w, r).c; for (const k in want) if (want[k].length) ticke("V", want[k].includes(T[k])); putE(w, r) }
for (const [w, o] of Object.entries(E.adj)) { const r = ["A"], T0 = M.enAdj(w), c = good(o.cmp), s = good(o.sup);
  if (c.length && c[0] !== T0.cmp) r[1] = M.code(w, c[0]); if (s.length && s[0] !== T0.sup) r[2] = M.code(w, s[0]);
  for (let i = 1; i < r.length; i++) if (r[i] === undefined) r[i] = "";
  const T = M.expand("en", w, r).c; if (c.length) ticke("A", c.includes(T.cmp)); if (s.length) ticke("A", s.includes(T.sup)); putE(w, r) }
let be = 0; for (const [b, d] of Object.entries(SE)) { const s = JSON.stringify(d); be += s.length; fs.writeFileSync(path.join(DIRE, b + ".json"), s) }
for (const [k, [n, ok]] of Object.entries(ste)) log(`EN проверка ${k}: ${n} форм, совпало ${(100 * ok / n).toFixed(2)} %`);
log(`EN записей: ${Object.keys(E.noun).length} сущ., ${Object.keys(E.verb).length} гл., ${Object.keys(E.adj).length} прил.; ${(be / 1024 / 1024).toFixed(2)} МБ`);
/* обратный указатель неправильных форм: форма → леммы, если лемму нельзя получить, отрезав окончание (went → go, ging → gehen, Häuser → Haus) */
for (const [tl, SHX, cands, dir] of [["de", SH, M.deCands, DIR], ["en", SE, M.enCands, DIRE]]) {
  const IRR = Object.create(null); let n = 0;
  for (const d of Object.values(SHX)) for (const [k, recs] of Object.entries(d)) for (const r of recs) {
    const P = M.expand(tl, k, r); if (!P) continue;
    for (const [cell, v0] of Object.entries(P.c)) { if (typeof v0 !== "string" || /^(aux|inf)$/.test(cell)) continue;
      let v = v0.toLowerCase(); v = v.replace(/^am /, "").replace(/^(more|most) .*/, "");
      if (!v || /\s/.test(v) || cands(v).includes(k)) continue;
      const L = (IRR[v] = IRR[v] || []); if (!L.includes(k)) { L.push(k); n++ } } }
  const B = Object.create(null); for (const [f, L] of Object.entries(IRR)) { const b = "i" + (trH(f) % 64).toString(16).padStart(2, "0"); (B[b] = B[b] || Object.create(null))[f] = L.join(" ") }
  for (const f of fs.readdirSync(dir)) if (/^i[0-9a-f]{2}\.json$/.test(f)) fs.unlinkSync(path.join(dir, f));
  let by = 0; for (const [b, d] of Object.entries(B)) { const s = JSON.stringify(d); by += s.length; fs.writeFileSync(path.join(dir, b + ".json"), s) }
  log(`${tl.toUpperCase()} неправильных форм в обратном указателе: ${Object.keys(IRR).length} (${(by / 1024).toFixed(0)} КБ)`);
}
fs.writeFileSync(path.join(__dirname, "mo_report.txt"), REP.join("\n") + "\n");
