// Переводчик на пакетах (words/data/pack) = переводчик на мелких файлах: node tools/test/pack_test.js [сколько предложений на язык]
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..", "..");
const M = require(R + "/morph.js"), K = require(R + "/kerntr.js"), RU = require(R + "/ruuk.js"), run = require(R + "/tools/kern/run.js");
const J = p => fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : null, memo = f => { const c = {}; return async (...a) => { const k = a.join("/"); return k in c ? c[k] : c[k] = f(...a) } };
M.model.de = J(R + "/words/data/mo/de/model.json");
const small = { mo: memo((t, f) => J(`${R}/words/data/mo/${t}/${f}.json`)), kt: memo((t, f) => J(`${R}/words/data/kerntr/${t}/${f}.json`)), ru: memo(f => J(`${R}/words/data/ruuk/${f}.json`)) };
const pk = memo(n => J(`${R}/words/data/pack/${n}.json`)), at = async (n, b) => { const o = await pk(n); return o[b] || o[/^[a-z][0-9a-f]{2,3}$/.test(b) ? b[0] : ""] || null };      // как pkAt в site.js
const pack = { mo: (t, f) => at("mo-" + t, f), kt: (t, f) => at("kt-" + t, f), ru: f => at("ruuk", f) };
const which = process.argv[3], N = +(process.argv[2] || 250);
if (which) (async () => {      // отдельный процесс на каждый набор: у модулей свои кэши
  const S = which === "pack" ? pack : small, env = { M, load: S.mo, tload: memo((t, f) => J(`${R}/words/data/tr2/${t}/${f}.json`)), kload: S.kt, name: null, P: run.P, pload: run.load, ruuk: async ru => (await RU.translate(ru, { M, load: S.mo, dload: S.ru })).uk }, out = [];
  for (const tl of ["de", "en"]) { const L = J(`${R}/tools/sx/sx_${tl}.json`).filter(x => x.s && !x.skip && x.s.split(/\s+/).length <= 8).slice(0, N); for (const x of L) { const r = await K.translate(x.s, tl, env).catch(e => ({ err: String(e) })); out.push([x.s, r && r.ru, r && r.uk, r && r.err]) } }
  fs.writeFileSync(process.argv[4], JSON.stringify(out)) })();
else { const cp = require("child_process"), F = {}; for (const w of ["small", "pack"]) { const f = `/tmp/pack_${w}.json`, t = Date.now(); cp.execFileSync("node", [__filename, N, w, f], { stdio: "inherit" }); F[w] = J(f); console.log(w, F[w].length, "предложений,", Date.now() - t, "мс") }
  const d = F.small.map((x, i) => [x, F.pack[i]]).filter(([a, b]) => JSON.stringify(a) !== JSON.stringify(b)); d.slice(0, 5).forEach(x => console.log("✗", JSON.stringify(x))); console.log("с переводом:", F.pack.filter(x => x[1]).length, "ошибок:", F.pack.filter(x => x[3]).length, d.length ? `РАСХОЖДЕНИЙ ${d.length}` : "расхождений нет"); process.exit(d.length ? 1 : 0) }
