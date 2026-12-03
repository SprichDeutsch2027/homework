// Sprich-Kern, шаг 6б: проверка перевода RU → UK (ruuk.js) в Node.
//   node tools/ruuk/ruuk_eval.js try "У меня нет времени."                    — один перевод
//   node tools/ruuk/ruuk_eval.js run --src sx|tato [--part dev|test] [--out файл.json]   — замер: chrF и «совпало с эталоном» (без учёта регистра и знаков)
//        sx — переводы ru / uk 995 эталонов и их вариантов (tools/sx), делятся пополам по хешу; tato — Tatoeba ru-uk (/tmp/ruuk/pairs.tsv, ruuk_corpus.py)
//   node tools/ruuk/ruuk_eval.js sample файл.json 100 [--seed N]               — случайные переводы для ручной оценки (поле ok: 1 / 0)
//   node tools/ruuk/ruuk_eval.js score файл_оценок.json                         — итог ручной оценки
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..", "..");
const M = require(path.join(R, "morph.js")), K = require(path.join(R, "ruuk.js"));
const J = p => fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : null;
const MC = {};
const load = async (tl, f) => { const k = tl + "/" + f; if (!(k in MC)) MC[k] = J(path.join(R, "words/data/mo", tl, f + ".json")); return MC[k] };
const dload = async f => J(path.join(R, "words/data/ruuk", f + ".json"));
const env = { M, load, dload };
exports.env = env;
const args = process.argv.slice(2), opt = k => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : null };
let seed = +(opt("--seed") || 1); const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648 };
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]] } return a };
const fnv = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0 } return h >>> 0 };

function sources(src, part) {
  const out = [];
  if (src === "sx") { for (const tl of ["de", "en"]) for (const x of J(path.join(R, "tools/sx", `sx_${tl}.json`))) { if (x.skip || !x.s) continue;
      const items = [x.tr || {}].concat((x.var || []).map(v => ({ ru: v.ru, uk: v.uk })));
      for (const t of items) if (t.ru && t.uk) { const p = fnv(t.ru) % 2 ? "test" : "dev"; if (!part || p === part) out.push({ ru: t.ru, ref: t.uk }) } } }
  else if (src === "tato") { for (const line of fs.readFileSync("/tmp/ruuk/pairs.tsv", "utf8").split("\n")) { const p = line.split("\t"); if (p[0] !== "tato") continue;
      if (part ? p[1] === part : p[1] !== "train") out.push({ ru: p[2], ref: p[3] }) } }
  else throw new Error("--src sx | tato");
  const seen = new Set(); return out.filter(x => !seen.has(x.ru) && seen.add(x.ru));
}
function chrf(h, r) {
  const ng = (s, n) => { const c = new Map(); s = s.toLowerCase().replace(/ё/g, "е").replace(/\s+/g, " "); for (let i = 0; i + n <= s.length; i++) { const g = s.slice(i, i + n); c.set(g, (c.get(g) || 0) + 1) } return c };
  let P = 0, Rr = 0, k = 0;
  for (let n = 1; n <= 6; n++) { const a = ng(h, n), b = ng(r, n); let m = 0, ta = 0, tb = 0; for (const [g, c] of a) { ta += c; m += Math.min(c, b.get(g) || 0) } for (const c of b.values()) tb += c;
    if (!ta || !tb) continue; P += m / ta; Rr += m / tb; k++ }
  if (!k) return 0; P /= k; Rr /= k; return P + Rr ? 100 * 5 * P * Rr / (4 * P + Rr) : 0;
}
const key = s => s.toLowerCase().replace(/ё/g, "е").replace(/[’ʼ]/g, "'").replace(/[^а-яієїґ'0-9 ]/g, " ").replace(/\s+/g, " ").trim();

(async () => {
  const cmd = args[0];
  if (cmd === "try") { for (const s of args.slice(1)) { const r = await K.translate(s, env); console.log(s, "→", r.uk, r.unk.length ? "  [?" + r.unk.join(", ") + "]" : "") } return }
  if (cmd === "run") {
    const S = sources(opt("--src") || "sx", opt("--part")), all = []; let c = 0, c0 = 0, ex = 0, ex0 = 0, unk = 0, t0 = Date.now();
    for (const x of S) { const r = await K.translate(x.ru, env); const f = chrf(r.uk, x.ref), f0 = chrf(x.ru, x.ref); c += f; c0 += f0;
      if (key(r.uk) === key(x.ref)) ex++; if (key(x.ru) === key(x.ref)) ex0++; if (r.unk.length) unk++;
      all.push({ ru: x.ru, uk: r.uk, ref: x.ref, chrf: +f.toFixed(1), unk: r.unk }) }
    const n = S.length, p = v => (100 * v / n).toFixed(1) + " %";
    console.log(`${opt("--src") || "sx"} ${opt("--part") || "все"}: ${n} предл. | chrF ${(c / n).toFixed(1)} (копия ru — ${(c0 / n).toFixed(1)}) | совпало с эталоном ${p(ex)} (копия — ${p(ex0)}) | с незнакомыми словами ${p(unk)} | ${((Date.now() - t0) / n).toFixed(1)} мс/предл.`);
    if (opt("--out")) fs.writeFileSync(opt("--out"), JSON.stringify(all, null, 1));
    return }
  if (cmd === "sample") { const A = J(args[1]), n = +(args[2] || 100); const S = shuffle(A.slice()).slice(0, n).map(x => ({ ru: x.ru, uk: x.uk, ref: x.ref, ok: null }));
    fs.writeFileSync(opt("--to") || args[1].replace(/\.json$/, "_sample.json"), JSON.stringify(S, null, 1)); console.log(S.length); return }
  if (cmd === "score") { const A = J(args[1]).filter(x => x.ok != null); const ok = A.filter(x => x.ok).length; console.log(`можно показать: ${ok} / ${A.length} = ${(100 * ok / A.length).toFixed(1)} %`); return }
  console.log("try | run | sample | score");
})();
