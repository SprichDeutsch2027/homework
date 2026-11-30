// Проверка логики оценки произношения (words/pron.js) без модели: node tools/pron_test.js
// tools/pron_cal.json — записанные ответы Whisper (pron-worker.js) на клипы Pocket TTS: верное произношение (ok) и типичные ошибки (bad).
const P = require("../words/pron.js"), R = require("./pron_cal.json");
let fail = 0; const eq = (a, b, m) => { if (JSON.stringify(a) !== JSON.stringify(b)) { fail++; console.log("FAIL", m, JSON.stringify(a), "≠", JSON.stringify(b)) } };
eq(P.variants("pünktlich", "de").map(v => v.w), ["punktlich", "pünktlisch"], "варианты de");
eq(P.variants("think the weather", "en").map(v => v.w), ["sink", "tink", "ze", "de", "weazer", "weader", "veather"], "варианты en (th глухое/звонкое)");
eq(P.hypWords("I have 330 at 3:30", "en"), ["i", "have", "three", "thirty", "at", "three", "thirty"], "числа en");
eq(P.hypWords("um 3 Uhr, 21", "de"), ["um", "drei", "uhr", "einundzwanzig"], "числа de");
eq(/ch<\/b> після a, o, u/.test(P.hintFor("Mittwoch", "mitwasch", "de", "uk")), true, "подсказка ach");
eq(/th/.test(P.hintFor("think", "sync", "en", "ru")), true, "подсказка th");
const ok = [], bad = [];
for (const r of R) { const s = P.score(r.tgt, r.hyp, r, r.tl, "uk"); (r.kind === "ok" ? ok : bad).push(s.pct) }
const avg = ok.reduce((a, b) => a + b, 0) / ok.length, flagged = bad.filter(x => x < 100).length;
console.log(`верно произнесённое: в среднем ${avg.toFixed(0)}%; ошибки замечены: ${flagged}/${bad.length}`);
if (avg < 85) { fail++; console.log("FAIL: верное произношение оценивается слишком строго") }
if (flagged < 20) { fail++; console.log("FAIL: ошибки замечаются реже") }
const s = P.score("pünktlich", "Punktlich.", R.find(r => r.spk === "punktlich"), "de", "ru");
eq([s.words[0].st, /ü/.test(s.hints[0])], ["r", true], "punktlich → красное + подсказка ü");
console.log(fail ? `${fail} ошибок` : "все проверки пройдены"); process.exit(fail ? 1 : 0);
