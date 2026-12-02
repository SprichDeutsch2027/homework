// Sprich-Kern · шаг 4: темы-кандидаты для всех 995 эталонов → JSON (для tools/kern/gr_tune.py и разбора ошибок).
//   node tools/kern/gr_cands.js [файл.json]   (KERN=папка весов — как у exam.js)
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..", "..");
const { parser } = require(path.join(__dirname, "run.js"));
const trH = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0 } return h }, part = s => trH(s) % 2 ? "test" : "dev";   // как в exam.js
const G = require(path.join(R, "kerngr.js"));
const env = exports.env = () => { const M = require(path.join(R, "morph.js")), C = {};
  M.model.de = JSON.parse(fs.readFileSync(path.join(R, "words/data/mo/de/model.json"), "utf8"));
  const load = async (tl, b) => { const k = tl + b; if (!(k in C)) { const p = path.join(R, "words/data/mo", tl, b + ".json"); C[k] = fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : null } return C[k] };
  return { M, load } };
if (require.main === module) (async () => {
  const kp = parser(), E = env(), out = [];
  for (const tl of ["de", "en"]) {
    const S = JSON.parse(fs.readFileSync(path.join(R, "tools/sx/sx_" + tl + ".json"), "utf8")).filter(x => x.ch && !x.skip);
    for (const x of S) { const a = await kp(x.s, tl).catch(() => null); let d = { C: {}, facts: [] };
      if (a && a.p) d = await G.detect(a, tl, E);
      out.push({ tl, s: x.s, lv: x.lv, part: part(x.s), gr: x.gr, c: Object.fromEntries(Object.entries(d.C).map(([k, v]) => [k, v.w])) }) } }
  fs.writeFileSync(process.argv[2] || "/tmp/kern/gr_cands.json", JSON.stringify(out)); console.log(out.length, "предложений");
})();
