#!/usr/bin/env node
/* Пакетный перевод RU → UK по правилам (ruuk.js): stdin — JSON-массив строк, stdout — JSON-массив переводов (тот же порядок).
   Зовёт tools/lx_trainer_build.py (переводы слов и примеров тренажёра, если урок был на русском). */
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..", "..");
const M = require(path.join(R, "morph.js")), K = require(path.join(R, "ruuk.js"));
const J = p => fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : null, MC = {};
const load = async (tl, f) => { const k = tl + "/" + f; if (!(k in MC)) MC[k] = J(path.join(R, "words/data/mo", tl, f + ".json")); return MC[k] };
const dload = async f => J(path.join(R, "words/data/ruuk", f + ".json"));
(async () => {
  const xs = JSON.parse(fs.readFileSync(0, "utf8")), out = [];
  for (const s of xs) { try { out.push(s ? (await K.translate(s, { M, load, dload })).uk : s) } catch (e) { out.push(s) } }
  process.stdout.write(JSON.stringify(out));
})();
