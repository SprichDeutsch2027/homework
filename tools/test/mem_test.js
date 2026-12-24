/* Память (mem.js) против эталона py-fsrs 6.3.4: node tools/test/mem_test.js эталон.json
   Эталон — tools/test/mem_ref.py (pip install fsrs): истории оценок и пауз, s и d после каждого шага. */
"use strict";
const fs = require("fs"), M = require("../../mem.js"), ref = JSON.parse(fs.readFileSync(process.argv[2], "utf8")); let bad = 0, n = 0; const ck = (c, m) => { if (!c) { bad++; if (bad < 9) console.log("✗", m) } };
for (const h of ref) { let s = 0, d = 0; h.forEach(([el, g, rs, rd], i) => { if (!i) { s = M.W[g - 1]; d = Math.min(10, Math.max(1, M._.d0(g))) } else { s = el < 1 ? M._.shortS(s, g) : M._.nextS(s, d, M.R(el, s), g); d = M._.nextD(d, g) } n++; ck(Math.abs(s - rs) < 1e-6 * Math.max(1, rs) && Math.abs(d - rd) < 1e-6, `s ${s} / ${rs}, d ${d} / ${rd}`) }) }
console.log("шагов сверено:", n, "расхождений:", bad);
/* правила сайта */
const T = new Date(2026, 11, 24, 21, 0).getTime(), D = M.DAY, S = { goal: {} };
let r = { b: 0, due: 0, ok: 0, bad: 0 }; M.review(S, r, 3, T); ck(new Date(r.due).getHours() === 4 && M.dayN(r.due) - M.dayN(T) === 1 && r.b === 4, "новое слово — утром следующего дня");
let r2 = { b: 0 }; M.review(S, r2, 3, new Date(2026, 11, 25, 1, 0).getTime()); ck(new Date(r2.due).getDate() === 25, "учил в час ночи — утром того же числа");
let t = T, L = []; for (let i = 0; i < 6; i++) { t = r.due + 5 * 36e5; const x = M.review(S, r, 3, t); L.push(x.n) } ck(L.every((x, i) => !i || x > L[i - 1] || x === 365), "сроки растут " + L); console.log("  сроки «вспомнил» подряд, дней:", L.join(" "));
{ let a = { b: 0 }; M.review(S, a, 3, T); const x = M.peek(S, a, 3, a.due + 36e5), y = M.peek(S, a, 3, a.due + 36e5, { choice: 1 }); ck(y.s < x.s && y.s > a.s, 'выбор из готовых крепит слабее'); ck(x.n <= 3, 'второй срок не дольше трёх дней: ' + x.n) }
const b0 = r.s; M.review(S, r, 1, r.due); ck(r.s < b0 / 3 && r.b === 4, "ошибка: завтра снова");
const old = { b: 6, due: T + 5 * D, t: T - 2 * D, ok: 4, bad: 1 }, g = M.get(old, T); ck(Math.abs(g.s - 7) < .1, "старое слово: устойчивость — его срок " + g.s); ck(M.recall(S, old, T) > .9, "старое слово сейчас помнит");
ck(M.peek({ goal: { date: "2027-01-10" } }, { s: 60, d: 4, lt: T - 50 * D, b: 8, n: 5 }, 3, T).n <= 16, "до экзамена слово успевает вернуться");
const q = {}; for (let i = 0; i < 20; i++) M.grade(q, "type", true, 3000 + i % 3 * 200, { len: 6 }); ck(M.grade(q, "type", true, 1300, { len: 6 }) === 4 && M.grade(q, "type", true, 9000, { len: 6 }) === 2 && M.grade(q, "type", true, 3100, { len: 6 }) === 3 && M.grade(q, "type", false, 100) === 1, "оценка по скорости"); for (let i = 0; i < 20; i++) M.grade(q, "mean", true, 2500); ck(M.grade(q, "mean", true, 500, { choice: 1 }) === 3, "выбор из готовых — не «сразу»");
for (const f of [.5, 1, 2]) { const S1 = { ml: [] }; let sd = 7; const rnd = () => (sd = sd * 16807 % 2147483647) / 2147483647; for (let i = 0; i < 300; i++) { const x = .6 + rnd() * 1.6; S1.ml.push([Math.round(x * 100), rnd() < M.R(x / f, 1) ? 1 : 0]) } M.tune(S1); console.log("  память ученика ×" + f + " → найдено ×" + S1.mf); ck(Math.abs(Math.log(S1.mf / f)) < .45, "личный множитель " + f + " → " + S1.mf) }
console.log(bad ? "ПЛОХО: " + bad : "✓ всё"); process.exit(bad ? 1 : 0);
