// Sprich-Kern, шаг 6б: все начальные формы русской морфологии сайта (words/data/mo/ru) → /tmp/ruuk/ru_lemmas.txt (лемма \t частота) — для ruuk_dict.py
const fs = require("fs"), path = require("path"), D = path.join(__dirname, "../../words/data/mo/ru");
const meta = JSON.parse(fs.readFileSync(path.join(D, "meta.json"))), P = {};
for (const f of fs.readdirSync(D)) if (/^p..\.json$/.test(f)) Object.assign(P, JSON.parse(fs.readFileSync(path.join(D, f))));
const out = new Map();
for (const f of fs.readdirSync(D)) if (/^s...\.json$/.test(f)) { const S = JSON.parse(fs.readFileSync(path.join(D, f)));
  for (const [key, v0] of Object.entries(S)) { let v = v0; if (!Array.isArray(v) || typeof v[1] === "string") v = [v];
    for (const r of v) { const pid = Math.floor((Array.isArray(r) ? r[0] : r) / 20), z = (Array.isArray(r) ? r[0] : r) % 20 / 2, stem = Array.isArray(r) ? r[1] : key;
      const para = P[pid]; if (!para) continue; const c = para[0]; const l = ((meta.pre[c[2] || 0] || "") + stem + c[0]).toLowerCase().replace(/ё/g, "е");
      if (!out.has(l) || out.get(l) < z) out.set(l, z) } } }
fs.writeFileSync("/tmp/ruuk/ru_lemmas.txt", [...out].map(([l, z]) => l + "\t" + z).join("\n"));
console.log(out.size);
