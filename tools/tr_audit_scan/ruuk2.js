const fs = require("fs"), path = require("path"), R = require("path").join(__dirname, "..", "..");
const M = require(path.join(R, "morph.js")), K = require(path.join(R, "ruuk.js"));
const J = p => fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : null, MC = {};
const load = async (tl, f) => { const k = tl + "/" + f; if (!(k in MC)) MC[k] = J(path.join(R, "words/data/mo", tl, f + ".json")); return MC[k] };
const dload = async f => J(path.join(R, "words/data/ruuk", f + ".json"));
(async () => { const xs = JSON.parse(fs.readFileSync(process.argv[2], "utf8")), out = [];
  for (const s of xs) { try { const r = await K.translate(s, { M, load, dload }); out.push([r.uk, (r.unk || []).length]) } catch (e) { out.push([s, 9]) } }
  fs.writeFileSync(process.argv[3], JSON.stringify(out)) })();
