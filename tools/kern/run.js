// Sprich-Kern · разборщик для экзамена (tools/kern/exam.js kern): parse.js с весами с диска (words/data/kern или KERN=папка).
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..", "..");
const P = require(path.join(R, "parse.js"));
const DIR = process.env.KERN || path.join(R, "words/data/kern");
const load = async (t, f) => { const p = path.join(DIR, t, f); if (!fs.existsSync(p)) return null; const b = fs.readFileSync(p); return f.endsWith(".json") ? JSON.parse(b) : b.buffer.slice(b.byteOffset, b.byteOffset + b.length) };
exports.parser = () => (s, tl) => P.analyze(s, tl, load);
exports.load = load; exports.P = P;
