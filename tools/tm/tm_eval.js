// Sprich-Kern, шаг 6: проверка памяти переводов (tm.js) в Node — данные с диска.
//   node tools/tm/tm_eval.js try "Am Wochenende fährt Lena nach Berlin." de   — перевод одного предложения (и откуда)
//   node tools/tm/tm_eval.js run [--src sx|wk|var] [--tl de|en] [--out файл.json]  — замер: доля предложений с точным / почти точным / по частям
//   node tools/tm/tm_eval.js sample файл.json 100 [--seed N]                — случайные переводы для ручной оценки (поле ok: 1 / 0)
//   node tools/tm/tm_eval.js score файл_оценок.json                           — итог ручной оценки
// TM=папка — данные памяти не из words/data/tm.
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..", "..");
const T = require(path.join(R, "tm.js")), M = require(path.join(R, "morph.js"));
const TMD = process.env.TM || "/tmp/tm/out";
const J = p => fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : null;
const zlib = require("zlib");
const load = async (tl, f) => J(path.join(TMD, tl, f + ".json"));
const FD = {};
const bin = async (tl, f, a, b) => { const p = path.join(TMD, tl, f); if (!fs.existsSync(p)) return null;
  if (a === undefined) { const x = fs.readFileSync(p); return x.buffer.slice(x.byteOffset, x.byteOffset + x.length) }
  const fd = FD[p] || (FD[p] = fs.openSync(p, "r")), buf = Buffer.alloc(b - a); fs.readSync(fd, buf, 0, b - a, a); return buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.length) };
const gunzip = u8 => zlib.gunzipSync(Buffer.from(u8)).toString("utf8");
const mload = async (tl, f) => J(path.join(R, "words/data/mo", tl, f + ".json"));
const site = fs.readFileSync(path.join(R, "site.js"), "utf8"), code = site.slice(site.indexOf("/*TR{"), site.indexOf("/*}TR*/"));
const fetch = async u => { const p = path.join(R, u.replace(/^\/homework\//, "")); return fs.existsSync(p) ? { ok: true, json: async () => JSON.parse(fs.readFileSync(p, "utf8")) } : { ok: false } };
const trLook = new Function("BASE", "fetch", code + "\nreturn trLook;")("/homework/", fetch);
const env = { load, bin, gunzip, M, mload, tr: (w, tl, s) => trLook(w, tl, s) };
// украинский из русского по правилам (ruuk.js, шаг 6б), если в памяти его нет; NORUUK=1 — без него (как до 6б)
if (!process.env.NORUUK) { const RK = require(path.join(R, "ruuk.js")); env.ruuk = async ru => (await RK.translate(ru, { M, load: mload, dload: async f => J(path.join(R, "words/data/ruuk", f + ".json")) })).uk }
exports.env = env;
const args = process.argv.slice(2), opt = k => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : null };
let seed = +(opt("--seed") || 1); const rnd = () => { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648 };
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]] } return a };

function sources(src, tl) {
  if (src === "sx") return J(path.join(R, "tools/sx", `sx_${tl}.json`)).filter(x => !x.skip && x.s).map(x => ({ s: x.s, ref: x.tr || {}, lv: x.lv }));
  if (src === "var") { const out = []; for (const x of J(path.join(R, "tools/sx", `sx_${tl}.json`))) if (!x.skip && x.var) for (const v of x.var) out.push({ s: v.s, ref: { ru: v.ru, uk: v.uk }, lv: x.lv }); return out }
  throw new Error("--src sx | var");
}
// chrF (символьные 1–6-граммы, β = 2) — грубое сходство с эталонным переводом
function chrf(h, r) {
  const ng = (s, n) => { const c = new Map(); s = s.toLowerCase().replace(/\s+/g, " "); for (let i = 0; i + n <= s.length; i++) { const g = s.slice(i, i + n); c.set(g, (c.get(g) || 0) + 1) } return c };
  let P = 0, Rr = 0, k = 0;
  for (let n = 1; n <= 6; n++) { const a = ng(h, n), b = ng(r, n); let m = 0, ta = 0, tb = 0; for (const v of a.values()) ta += v; for (const v of b.values()) tb += v;
    for (const [g, v] of a) m += Math.min(v, b.get(g) || 0); if (ta && tb) { P += m / ta; Rr += m / tb; k++ } }
  if (!k) return 0; P /= k; Rr /= k; return P + Rr ? (5 * P * Rr) / (4 * P + Rr) : 0;
}
(async () => {
  const cmd = args[0];
  if (cmd === "try") { const t0 = Date.now(); const r = await T.translate(args[1], args[2] || "de", env); console.log(JSON.stringify(r, null, 1), Date.now() - t0, "мс"); return }
  if (cmd === "find") { const r = await T.find(args[1], args[2] || "de", env); console.log(r.slice(0, 10)); return }
  if (cmd === "run") {
    const src = opt("--src") || "sx", tls = opt("--tl") ? [opt("--tl")] : ["de", "en"], all = [];
    for (const tl of tls) {
      const S = sources(src, tl), st = { n: 0, exact: 0, near: 0, parts: 0, none: 0, ru: 0, uk: 0, chrf: { ru: [], uk: [] } };
      for (const x of S) { st.n++;
        const r = await T.translate(x.s, tl, env, null, { exact: !!process.env.EXACT }).catch(e => { console.error(x.s, e); return null });
        const how = r ? r.how : "none"; st[how]++;
        if (r && r.ru) st.ru++; if (r && r.uk) st.uk++;
        for (const l of ["ru", "uk"]) if (r && r[l] && x.ref[l]) st.chrf[l].push(chrf(r[l], x.ref[l]));
        all.push({ tl, s: x.s, lv: x.lv, how, ru: r && r.ru || "", uk: r && r.uk || "", ref: x.ref, from: r && r.from || null }) }
      const p = v => (100 * v / st.n).toFixed(1) + " %", avg = a => a.length ? (100 * a.reduce((x, y) => x + y, 0) / a.length).toFixed(1) : "—";
      console.log(`${tl} (${src}, ${st.n}): точно ${p(st.exact)} · почти точно ${p(st.near)} · по частям ${p(st.parts)} · нет ${p(st.none)}`
        + ` | точно + почти ${p(st.exact + st.near)} | с частями ${p(st.exact + st.near + st.parts)} | есть ru ${p(st.ru)}, uk ${p(st.uk)} | chrF с эталоном ru ${avg(st.chrf.ru)}, uk ${avg(st.chrf.uk)}`);
    }
    if (opt("--out")) fs.writeFileSync(opt("--out"), JSON.stringify(all, null, 0));
    return;
  }
  if (cmd === "sample") {
    const A = J(args[1]).filter(x => x.how !== "none"), n = +(args[2] || 100);
    const S = shuffle(A.slice()).slice(0, n).map(x => ({ tl: x.tl, s: x.s, how: x.how, ru: x.ru, uk: x.uk, ref: x.ref, from: x.from, ok: null }));
    const out = args[1].replace(/\.json$/, "") + "_sample.json"; fs.writeFileSync(out, JSON.stringify(S, null, 1)); console.log(out, S.length); return;
  }
  if (cmd === "score") {
    const A = J(args[1]); const by = {};
    for (const x of A) { if (x.ok === null || x.ok === undefined) continue; for (const k of ["all", x.tl, x.how]) { by[k] = by[k] || [0, 0]; by[k][0] += x.ok ? 1 : 0; by[k][1]++ } }
    for (const [k, [a, b]] of Object.entries(by)) console.log(k, `${a} / ${b} = ${(100 * a / b).toFixed(1)} %`);
    return;
  }
  console.log("try | find | run | sample | score");
})();
