// Проверки умной проверки ответов: node tools/smart_test.js
const S = require("../words/smart.js"), fs = require("fs"), path = require("path");
const F = { de: JSON.parse(fs.readFileSync(path.join(__dirname, "../words/data/forms_de.json"))), en: JSON.parse(fs.readFileSync(path.join(__dirname, "../words/data/forms_en.json"))) };
const lex = { a: { w: "teuer", tr: { ru: "дорогой", uk: "дорогий" } }, b: { w: "billig", tr: { ru: "дешёвый", uk: "дешевий" } }, c: { w: "der Montag", tr: { ru: "понедельник", uk: "понеділок" } },
  d: { w: "der Dienstag", tr: { ru: "вторник", uk: "вівторок" } }, e: { w: "expensive", tr: { ru: "дорогой", uk: "дорогий" } }, f: { w: "cheap", tr: { ru: "дешёвый", uk: "дешевий" } } };
// [ответ, эталон, язык, режим, ожидаемый kind, ok]
const C = [
  ["der Montag", "der Montag", "de", "word", "exact", true],
  ["der montag", "der Montag", "de", "word", "case", true],
  ["Montag", "der Montag", "de", "word", "needArt", true],
  ["die Montag", "der Montag", "de", "word", "article", false],
  ["das Montag", "der Montag", "de", "word", "article", false],
  ["der Dienstag", "der Montag", "de", "word", "other", false],
  ["billig", "teuer", "de", "word", "other", false],
  ["puenktlich", "pünktlich", "de", "word", "uml", true],
  ["punktlich", "pünktlich", "de", "word", "umlMiss", false],
  ["die Muenze", "die Münze", "de", "word", "uml", true],
  ["die Munze", "die Münze", "de", "word", "umlMiss", false],
  ["strasse", "Straße", "de", "word", "uml", true],
  ["verabreden", "sich verabreden", "de", "word", "sich", true],
  ["spricht", "sprechen", "de", "word", "lemma", true],
  ["kostet", "kosten", "de", "word", "lemma", true],
  ["kosten", "kostet", "de", "form", "form", false],
  ["koste", "kostet", "de", "form", "form", false],
  ["sprechen", "spricht", "de", "form", "form", false],
  ["spricht", "sprechen", "de", "form", "form", false],
  ["gesprochen", "spricht", "de", "form", "form", false],
  ["klein", "kleinen", "de", "form", "adj", false],
  ["kleine", "kleinen", "de", "form", "adj", false],
  ["Vergleichen", "vergleicht", "de", "form", "form", false],
  ["pünktlik", "pünktlich", "de", "word", "typo", true],
  ["Kalendr", "der Kalender", "de", "word", "typo", true],
  ["der Kalendr", "der Kalender", "de", "word", "typo", true],
  ["Kln", "der Kalender", "de", "word", "wrong", false],
  ["Wochenende", "Wochenende", "de", "form", "exact", true],
  ["wochenende", "Wochenende", "de", "form", "case", true],
  ["expensive", "expensive", "en", "word", "exact", true],
  ["Expensive", "expensive", "en", "word", "case", true],
  ["cheap", "expensive", "en", "word", "other", false],
  ["cost", "to cost", "en", "word", "needArt", true],
  ["costs", "to cost", "en", "word", "lemma", true],
  ["cost", "costs", "en", "form", "form", false],
  ["spend", "spent", "en", "form", "form", false],
  ["expensiv", "expensive", "en", "word", "typo", true],
  ["calender", "calendar", "en", "word", "typo", true],
];
let bad = 0;
for (const [a, t, tl, mode, kind, ok] of C) {
  const r = S.diag(a, t, { tl, mode, forms: F[tl], lex, L: "ru" });
  const pass = r.kind === kind && r.ok === ok;
  if (!pass) bad++;
  console.log(pass ? "✓" : "✗", JSON.stringify(a), "→", JSON.stringify(t), mode, "|", r.kind, r.ok, "|", r.note.replace(/<[^>]+>/g, ""));
}
const u = S.diag("die Montag", "der Montag", { tl: "de", mode: "word", forms: F.de, lex, L: "uk" });
if (!/артикль/.test(u.note)) { bad++; console.log("✗ uk-сообщение", u.note) }
console.log(bad ? `ОШИБОК: ${bad}` : `все ${C.length + 1} проверок пройдены`);
process.exit(bad ? 1 : 0);
