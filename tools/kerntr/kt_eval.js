// Sprich-Kern, шаг 7: проверка перевода DE / EN → RU по правилам (kerntr.js) в Node.
//   node tools/kerntr/kt_eval.js try "Am Wochenende fahre ich nach Berlin." [--tl de|en]   — один перевод (с разбором: --dbg)
//   node tools/kerntr/kt_eval.js run --src sx [--tl de|en] [--part dev|test] [--out файл.json] [--lv A1,A2]  — замер: chrF с эталоном ru (и uk, --uk)
//        sx — переводы эталонов и их вариантов (tools/sx), делятся пополам по хешу исходного предложения; tato — Tatoeba (/tmp/kt/tato_<tl>.tsv, kt_tato.py)
//   node tools/kerntr/kt_eval.js sample файл.json 100 [--seed N]                — случайные переводы для ручной оценки (поле ok: 1 / 0)
//   node tools/kerntr/kt_eval.js score файл_оценок.json                          — итог ручной оценки
//   node tools/kerntr/kt_eval.js cases [файл.tsv]                                — контрольные переводы (tools/kerntr/kt_cases.tsv: язык, предложение, нужный перевод)
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..", "..");
const M = require(path.join(R, "morph.js")), K = require(path.join(R, "kerntr.js")), run = require(path.join(R, "tools/kern/run.js"));
M.model.de = JSON.parse(fs.readFileSync(path.join(R, "words/data/mo/de/model.json"), "utf8"));
if (fs.existsSync(path.join(R, "words/data/mo/en/model.json"))) M.model.en = JSON.parse(fs.readFileSync(path.join(R, "words/data/mo/en/model.json"), "utf8"));
const J = p => fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : null;
const MC = {}; const load = async (tl, f) => { const k = tl + "/" + f; if (!(k in MC)) MC[k] = J(path.join(R, "words/data/mo", tl, f + ".json")); return MC[k] };
const TC = {}; const tload = async (tl, f) => { const k = tl + "/" + f; if (!(k in TC)) TC[k] = J(path.join(R, "words/data/tr2", tl, f + ".json")); return TC[k] };
let ruukEnv = null;
const KCc = {}; const kload = async (tl, f) => { const k = tl + "/" + f; if (!(k in KCc)) KCc[k] = process.env.NOCORP ? {} : J(path.join(R, "words/data/kerntr", tl, f + ".json")); return KCc[k] };
const TMD = process.env.TM || path.join(R, "..", "tm"), NM = {};
const name = async (tl, w) => { if (!NM[tl]) { const m = J(path.join(TMD, tl, "meta.json")); NM[tl] = { n: m ? m.nn : 0, c: {} } } const X = NM[tl]; if (!X.n) return null; const fh = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0 } return h >>> 0 };
  const b = "n" + (fh(w) % X.n).toString(16).padStart(2, "0"); if (!(b in X.c)) X.c[b] = J(path.join(TMD, tl, b + ".json")) || {}; return X.c[b][w] || null };
const env = { M, load, tload, kload, name, P: run.P, pload: run.load };
if (process.argv.includes("--uk")) { const RU = require(path.join(R, "ruuk.js")); env.ruuk = async ru => (await RU.translate(ru, { M, load, dload: async f => J(path.join(R, "words/data/ruuk", f + ".json")) })).uk }
exports.env = env;
// --tm: сначала память переводов (точное совпадение, как на сайте), потом правила
let tmTr = null;
if (process.argv.includes("--tm")) { const TMm = require(path.join(R, "tm.js")), zlib = require("zlib"), FD = {};
  const tenv = { load: async (tl, f) => J(path.join(TMD, tl, f + ".json")), gunzip: u8 => zlib.gunzipSync(Buffer.from(u8)).toString("utf8"), M, mload: load,
    bin: async (tl, f, a, b) => { const p = path.join(TMD, tl, f); if (!fs.existsSync(p)) return null; if (a === undefined) { const x = fs.readFileSync(p); return x.buffer.slice(x.byteOffset, x.byteOffset + x.length) }
      const fd = FD[p] || (FD[p] = fs.openSync(p, "r")), buf = Buffer.alloc(b - a); fs.readSync(fd, buf, 0, b - a, a); return buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.length) } };
  if (env.ruuk) tenv.ruuk = env.ruuk;
  tmTr = async (s, tl) => { const r = await TMm.translate(s, tl, tenv, ["ru", "uk"], { exact: true }).catch(() => null); return r && r.ru ? { ru: r.ru, uk: r.uk, unk: [], how: "tm" } : null } }
const args = process.argv.slice(2), opt = k => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : null };
let seed = +(opt("--seed") || 1); const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648 };
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]] } return a };
const fnv = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0 } return h >>> 0 };
function sources(src, tl, part, lv) {
  const out = [];
  if (src === "sx") { for (const t of tl ? [tl] : ["de", "en"]) for (const x of J(path.join(R, "tools/sx", `sx_${t}.json`))) { if (x.skip || !x.s) continue; if (lv && !lv.includes(x.lv)) continue;
      const p = fnv(x.s) % 2 ? "test" : "dev"; if (part && p !== part) continue;
      const items = [{ s: x.s, ru: (x.tr || {}).ru, uk: (x.tr || {}).uk }].concat((x.var || []).map(v => ({ s: v.s, ru: v.ru, uk: v.uk })));
      for (const it of items) if (it.s && it.ru) out.push({ tl: t, s: it.s, ref: it.ru, refu: it.uk, lv: x.lv }) } }
  else if (src === "tato") { for (const t of tl ? [tl] : ["de", "en"]) { const f = `/tmp/kt/tato_${t}.tsv`; if (!fs.existsSync(f)) continue;
      for (const line of fs.readFileSync(f, "utf8").split("\n")) { const p = line.split("\t"); if (p.length < 4) continue; if (part && p[0] !== part) continue; out.push({ tl: t, s: p[1], ref: p[2], refu: p[3] || "" }) } } }
  const seen = new Set(); return out.filter(x => !seen.has(x.tl + x.s) && seen.add(x.tl + x.s));
}
function chrf(h, r) {
  const ng = (s, n) => { const c = new Map(); s = s.toLowerCase().replace(/ё/g, "е").replace(/\s+/g, " "); for (let i = 0; i + n <= s.length; i++) { const g = s.slice(i, i + n); c.set(g, (c.get(g) || 0) + 1) } return c };
  let P = 0, Rr = 0, k = 0;
  for (let n = 1; n <= 6; n++) { const a = ng(h, n), b = ng(r, n); let m = 0, ta = 0, tb = 0; for (const [g, c] of a) { ta += c; m += Math.min(c, b.get(g) || 0) } for (const c of b.values()) tb += c;
    if (!ta || !tb) continue; P += m / ta; Rr += m / tb; k++ }
  if (!k) return 0; P /= k; Rr /= k; return P + Rr ? 100 * 5 * P * Rr / (4 * P + Rr) : 0;
}
exports.chrf = chrf;
const key = s => s.toLowerCase().replace(/ё/g, "е").replace(/[^а-яієїґ'0-9 ]/g, " ").replace(/\s+/g, " ").trim();
(async () => {
  const cmd = args[0];
  if (cmd === "try") { const tl = opt("--tl") || null;
    for (const s of args.slice(1).filter((x, i, A) => !/^--/.test(x) && !/^--/.test(A[i - 1] || ""))) { const t = tl || (/[äöüß]|\b(ich|du|ist|und|der|die|das|nicht|mit|ein|eine)\b/i.test(s) ? "de" : "en");
      if (args.includes("--dbg")) { const a = await run.P.analyze(K._.pre(s, t), t, run.load); for (const w of a.p.w) console.log(" ", w.i, w.f, w.up, w.xp, w.h, w.rel, JSON.stringify(w.ft)) }
      const r = await K.translate(s, t, env); console.log(s, "→", r.ru, r.uk ? " | " + r.uk : "", r.unk.length ? "  [?" + r.unk.join(", ") + "]" : "") } return }
  if (cmd === "run") {
    const lv = opt("--lv") ? opt("--lv").split(",") : null;
    const S = sources(opt("--src") || "sx", opt("--tl"), opt("--part"), lv), all = []; let c = 0, cu = 0, ex = 0, unk = 0, err = 0, t0 = Date.now(); const byL = {};
    let ntm = 0;
    for (const x of S) { let r; try { r = (tmTr && await tmTr(x.s, x.tl)) || await K.translate(x.s, x.tl, env); if (r.how === "tm") ntm++ } catch (e) { err++; r = { ru: "", unk: [], err: String(e.stack || e).slice(0, 300) }; if (args.includes("--err")) console.log(x.s, r.err) }
      const f = chrf(r.ru, x.ref); c += f; if (key(r.ru) === key(x.ref)) ex++; if (r.unk.length) unk++;
      const L = x.lv || "-"; (byL[L] = byL[L] || [0, 0])[0] += f; byL[L][1]++;
      let fu = null; if (r.uk && x.refu) { fu = chrf(r.uk, x.refu); cu += fu }
      all.push({ tl: x.tl, lv: x.lv, s: x.s, how: r.how, ru: r.ru, ref: x.ref, uk: r.uk || undefined, refu: x.refu || undefined, chrf: +f.toFixed(1), chrfu: fu == null ? undefined : +fu.toFixed(1), unk: r.unk.length ? r.unk : undefined, err: r.err }) }
    const n = S.length, p = v => (100 * v / n).toFixed(1) + " %";
    console.log(`${opt("--src") || "sx"} ${opt("--tl") || "de+en"} ${opt("--part") || "все"}: ${n} предл. | chrF ru ${(c / n).toFixed(1)}${env.ruuk ? " | chrF uk " + (cu / n).toFixed(1) : ""} | совпало ${p(ex)} | с незнакомыми ${p(unk)} | ошибок ${err} | ${((Date.now() - t0) / n).toFixed(1)} мс/предл.${tmTr ? " | из памяти " + p(ntm) : ""}`);
    console.log("  по уровням: " + Object.keys(byL).sort().map(k => `${k} ${(byL[k][0] / byL[k][1]).toFixed(1)} (${byL[k][1]})`).join(", "));
    if (opt("--out")) fs.writeFileSync(opt("--out"), JSON.stringify(all, null, 1));
    return }
  if (cmd === "sample") { const A = J(args[1]), n = +(args[2] || 100); const S = shuffle(A.filter(x => !opt("--lv") || opt("--lv").split(",").includes(x.lv)).slice()).slice(0, n).map(x => ({ tl: x.tl, lv: x.lv, s: x.s, ru: x.ru, uk: x.uk, ref: x.ref, ok: null }));
    fs.writeFileSync(opt("--to") || args[1].replace(/\.json$/, "_sample.json"), JSON.stringify(S, null, 1)); console.log(S.length); return }
  if (cmd === "score") { const A = J(args[1]).filter(x => x.ok != null); const ok = A.filter(x => x.ok).length; const by = {}; for (const x of A) { const k = x.tl + " " + (x.lv || ""); (by[k] = by[k] || [0, 0])[1]++; if (x.ok) by[k][0]++ }
    console.log(`понятно и верно: ${ok} / ${A.length} = ${(100 * ok / A.length).toFixed(1)} %  |  ` + Object.keys(by).sort().map(k => `${k}: ${by[k][0]}/${by[k][1]}`).join(", ")); return }
  if (cmd === "cases") { const f = args[1] && !/^--/.test(args[1]) ? args[1] : path.join(__dirname, "kt_cases.tsv"); let ok = 0, n = 0;
    for (const line of fs.readFileSync(f, "utf8").split("\n")) { if (!line.trim() || line[0] === "#") continue; const [t, s, want] = line.split("\t"); n++;
      const r = await K.translate(s, t, env); if (r.ru === want) ok++; else console.log("✗", t, s, "\n    есть:  ", r.ru, "\n    нужно: ", want) }
    console.log(`контрольные: ${ok} / ${n}`); return }
  console.log("try | run | sample | score | cases");
})();
