// Проверка морфологии: node tools/mo_test.js [corpus.json]
//  1) контрольные случаи (форма → лемма + клетка); 2) замер по текстам сайта: у скольких слов найдена форма в парадигме.
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..");
const M = require(path.join(R, "morph.js")); M.model.de = JSON.parse(fs.readFileSync(path.join(R, "words/data/mo/de/model.json")));
const C = {}; const load = async (tl, b) => { const p = path.join(R, `words/data/mo/${tl}/${b}.json`); return C[tl + b] || (C[tl + b] = fs.existsSync(p) ? JSON.parse(fs.readFileSync(p)) : null) };
const src = fs.readFileSync(path.join(R, "site.js"), "utf8"), code = src.slice(src.indexOf("/*TR{"), src.indexOf("/*}TR*/"));
const fetch = async u => { const p = path.join(R, u.replace(/^\/homework\//, "")); return fs.existsSync(p) ? { ok: true, json: async () => JSON.parse(fs.readFileSync(p, "utf8")) } : { ok: false } };
const trLook = new Function("BASE", "fetch", code + "\nreturn trLook;")("/homework/", fetch);
const CASES = [
  ["de", "Kindern", "Wir spielen mit den Kindern.", "Kind", "datP"], ["de", "Häuser", "Die Häuser sind alt.", "Haus", "nomP"],
  ["de", "Jungen", "Ich sehe den Jungen.", "Junge", "accS"], ["de", "Namen", "Wie ist dein Namen?", "Name", "datS"],
  ["de", "fängt", "Der Film fängt um acht an.", "anfangen", "pres.indicative.ts"], ["de", "ging", "Er ging nach Hause.", "gehen", "past.indicative.ts"],
  ["de", "gegangen", "Wir sind gegangen.", "gehen", "pt2"], ["de", "hätte", "Ich hätte gern einen Kaffee.", "haben", "past.subjunctive-ii.fs"],
  ["de", "seid", "Ihr seid toll.", "sein", "pres.indicative.sp"], ["de", "arbeitest", "Du arbeitest viel.", "arbeiten", "pres.indicative.ss"],
  ["de", "hohen", "Der Preis ist zu hoch, die hohen Preise.", "hoch", "pos.weak.nom.pl"], ["de", "größer", "Das Zimmer ist größer.", "groß", "cmp"],
  ["de", "besten", "Das ist der beste Film, mit den besten Freunden.", "gut", "sup.weak.dat.pl"], ["de", "studiert", "Sie hat Medizin studiert.", "studieren", "pt2"],
  ["en", "children", "The children play.", "child", "pl"], ["en", "went", "She went home.", "go", "past"], ["en", "written", "I have written it.", "write", "pp"],
  ["en", "stopped", "The bus stopped.", "stop", "past"], ["en", "better", "This is better.", "good", "cmp"], ["en", "studies", "She studies law.", "study", "s"],
  ["en", "running", "He is running.", "run", "ing"], ["en", "happiest", "The happiest day.", "happy", "sup"], ["en", "mice", "Two mice.", "mouse", "pl"] ];
const analyzeIn = async (tl, w, s) => { const r = await trLook(w, tl, s).catch(() => null); const hint = r && r.lem && !r.part ? r.lem.replace(/^(der|die|das|to) /i, "") : "";
  return { r, A: await M.analyze(tl, w, load, hint) } };
(async () => {
  let ok = 0;
  for (const [tl, w, s, l, cell] of CASES) { const { A } = await analyzeIn(tl, w, s); const a = A.find(x => x.l.toLowerCase() === l.toLowerCase() && x.cells.includes(cell));
    if (a) ok++; else console.log("✗", w, "→", A.slice(0, 2).map(x => x.l + " " + x.cells.slice(0, 3).join(",")).join(" | ") || "—", " ждали", l, cell) }
  console.log(`контрольные: ${ok}/${CASES.length}`);
  const cf = process.argv[2]; if (!cf) return;
  const CORP = JSON.parse(fs.readFileSync(cf)); const CLOSED = { de: /^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|eines|kein\w*|mein\w*|dein\w*|sein|seine\w*|ihr\w*|unser\w*|euer|eure\w*|dies\w*|jede\w*|welch\w*|ich|du|er|sie|es|wir|ihr|man|mich|dich|sich|uns|euch|mir|dir|ihm|ihnen|und|oder|aber|denn|sondern|weil|dass|wenn|ob|als|wie|was|wer|wo|wann|warum|nicht|auch|noch|schon|nur|sehr|so|ja|nein|doch|mal|in|im|an|am|auf|aus|bei|mit|nach|von|vom|zu|zum|zur|für|um|über|unter|vor|hinter|neben|zwischen|durch|gegen|ohne|seit|bis|ab|hier|da|dort|heute|morgen|gestern|jetzt|dann|immer|oft|gern|gerne|bitte|danke|hallo|etwas|nichts|alles|viel|viele|mehr|man)$/i,
    en: /^(the|a|an|and|or|but|i|you|he|she|it|we|they|me|him|her|us|them|my|your|his|its|our|their|this|that|these|those|to|of|in|on|at|for|with|from|by|about|as|not|no|yes|so|very|too|also|just|then|there|here|what|who|where|when|why|how|if|because|do|does|did|is|are|was|were|be|am|has|have|had|can|will|would|should|could|must|may|might)$/i };
  for (const tl of ["de", "en"]) { let n = 0, hit = 0; const miss = {};
    for (const [s] of (CORP[tl] || []).slice(0, 1500)) for (const w of s.match(/[A-Za-zÄÖÜäöüß]+/g) || []) { if (w.length < 3 || CLOSED[tl].test(w)) continue;
      const { r, A } = await analyzeIn(tl, w, s); if (r && r.name) continue; n++; if (A.some(x => x.cells.length)) hit++; else miss[w] = (miss[w] || 0) + 1 }
    console.log(`${tl}: знаменательных слов ${n}, форма найдена в парадигме ${(100 * hit / n).toFixed(1)} %; не нашлось: ${Object.entries(miss).sort((a, b) => b[1] - a[1]).slice(0, 25).map(x => x[0]).join(", ")}`) }
})();
