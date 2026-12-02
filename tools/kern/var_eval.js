// Sprich-Kern · шаг 5: генератор вариантов (kernvar.js) — проверка и замер.
//   node tools/kern/var_eval.js try "Satz." [de|en]           — варианты одного предложения (с причинами отказа проверки)
//   node tools/kern/var_eval.js demo                            — контрольные предложения
//   node tools/kern/var_eval.js run [N] [--src tatoeba|sx] [--out файл.json] [--seed 1]
//        N предложений на язык (Tatoeba A1–B1 из words/data/wk, не из эталонов; или эталоны tools/sx) → покрытие, проход проверки,
//        файл со всеми вариантами для ручной оценки (поле ok: 1 / 0 ставит проверяющий)
//   node tools/kern/var_eval.js sample файл.json 100 [--seed 7] — случайная выборка показанных вариантов (как в «Варіантах») для ручной оценки
//   node tools/kern/var_eval.js score файл.json                 — итог ручной оценки (доля ok)
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..", "..");
const { parser, load: pload, P } = require(path.join(__dirname, "run.js"));
const G = require(path.join(R, "kerngr.js")), Vr = require(path.join(R, "kernvar.js"));
const M = require(path.join(R, "morph.js")), C = {};
M.model.de = JSON.parse(fs.readFileSync(path.join(R, "words/data/mo/de/model.json"), "utf8"));
const enm = path.join(R, "words/data/mo/en/model.json"); if (fs.existsSync(enm)) M.model.en = JSON.parse(fs.readFileSync(enm, "utf8"));
const load = async (tl, b) => { const k = tl + b; if (!(k in C)) { const p = path.join(R, "words/data/mo", tl, b + ".json"); C[k] = fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : null } return C[k] };
const env = (x) => Object.assign({ M, load, P, pload, G }, x || {});
const kp = parser();
let seed = 1; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d };

async function show(s, tl, all) {
  const a = await kp(s, tl); if (!a) { console.log("  (нет разбора)"); return [] }
  const vs = await Vr.variants(a, tl, env({ debug: 1, keepBad: all }));
  console.log(s); for (const v of vs) console.log(`  ${v.bad ? "✗" : "✓"} ${v.op.padEnd(7)} ${v.s}${v.bad ? "   [" + v.chk + "]" : ""}`);
  return vs;
}
const DEMO = { de: ["Am Wochenende fahre ich mit dem Bus nach Berlin.", "Morgen fängt der Kurs um acht Uhr an.", "Ich trinke jeden Morgen Kaffee.", "Er hat gestern das Buch gelesen.", "Kannst du mir bitte helfen?",
  "Wann beginnt der Deutschkurs?", "Wenn es regnet, bleiben wir zu Hause.", "Ich bleibe heute zu Hause, weil ich krank bin.", "Der Lehrer erklärt die Grammatik.", "Das ist ein kleiner Eingriff.",
  "Wir kaufen einen neuen Tisch.", "Vergiss dein Bonusheft nicht!", "Nehmen Sie bitte Platz!", "Meine Schwester wohnt in Hamburg.", "Ich möchte einen Termin vereinbaren.", "Die Kinder spielen im Garten.",
  "Hast du heute Zeit?", "Ich habe keine Zeit.", "Er kommt nicht mit.", "Sie arbeitet als Ärztin in einem Krankenhaus."],
  en: ["I go to school by bus every day.", "She works in a hospital.", "They watched a film yesterday.", "Do you like coffee?", "Where do you live?", "I didn't go to school yesterday because I was sick.",
  "The teacher explains the grammar.", "He is very tired today.", "Can you help me?", "We are going to the cinema tonight.", "My brother plays football on Saturdays.", "I can't swim.", "Tomorrow I will visit my grandmother."] };

// Tatoeba A1–B1 из words/data/wk (примеры у слов этого уровня), не из эталонов
function tatoeba(tl, n) {
  const sx = new Set(JSON.parse(fs.readFileSync(path.join(R, "tools/sx/sx_" + tl + ".json"), "utf8")).map(x => x.s));
  const dir = path.join(R, "words/data/wk", tl), pool = [], seen = new Set();
  for (const f of fs.readdirSync(dir).sort()) { const d = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8"));
    for (const k in d) { const x = d[k]; if (!/^(A1|A2|B1)$/.test(x.v || "")) continue;
      for (const e of x.e || []) { const s = e[0]; if (!s || seen.has(s) || sx.has(s)) continue; seen.add(s); const nw = s.split(/\s+/).length;
        if (nw < 3 || nw > 14 || /["„“”«»]/.test(s) || !/[.?!]$/.test(s)) continue; pool.push({ s, lv: x.v, ru: e[1], uk: e[2] }) } } }
  for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]] }
  return pool.slice(0, n);
}
function etalons(tl, n) { const S = JSON.parse(fs.readFileSync(path.join(R, "tools/sx/sx_" + tl + ".json"), "utf8")).filter(x => x.ch && !x.skip && !x.x);
  for (let i = S.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [S[i], S[j]] = [S[j], S[i]] } return S.slice(0, n).map(x => ({ s: x.s, lv: x.lv, var: x.var })) }

(async () => {
  const cmd = process.argv[2];
  if (cmd === "try") { await show(process.argv[3], process.argv[4] || "de", 1); return }
  if (cmd === "demo") { for (const tl of ["de", "en"]) for (const s of DEMO[tl]) await show(s, tl, 1); return }
  if (cmd === "run") {
    seed = +arg("--seed", 1); const N = +(process.argv[3] || 200), src = arg("--src", "tatoeba"), outF = arg("--out", "/tmp/kern/var_run.json");
    const res = []; const T0 = Date.now();
    for (const tl of ["de", "en"]) {
      const S = src === "sx" ? etalons(tl, N) : tatoeba(tl, N); const st = { n: 0, any: 0, two: 0, gen: 0, pass: 0, shown: 0, ops: {}, bad: {} };
      for (const x of S) { const a = await kp(x.s, tl); st.n++; if (!a) continue;
        const all = await Vr.variants(a, tl, env({ keepBad: 1, debug: 1 })), good = all.filter(v => !v.bad), pk = await Vr.pick(a, tl, env(), 5);
        st.gen += all.length; st.pass += good.length; st.shown += pk.length; if (good.length) st.any++; if (good.length >= 2) st.two++;
        for (const v of all) { const o = st.ops[v.op] = st.ops[v.op] || [0, 0]; o[0]++; if (!v.bad) o[1]++; else st.bad[v.chk] = (st.bad[v.chk] || 0) + 1 }
        res.push({ tl, s: x.s, lv: x.lv, v: all.map(v => ({ op: v.op, s: v.s, bad: v.bad ? v.chk : undefined, shown: pk.some(p => p.s === v.s) ? 1 : undefined })) }) }
      const p = x => (100 * x).toFixed(1) + " %";
      console.log(`${tl}: ${st.n} предложений · есть вариант ${p(st.any / st.n)} · ≥ 2 варианта ${p(st.two / st.n)} · создано ${st.gen}, прошли проверку ${st.pass} (${p(st.pass / st.gen)}) · показано в среднем ${(st.shown / st.n).toFixed(1)}`);
      console.log("   по преобразованиям (создано / прошло):", Object.entries(st.ops).map(([k, v]) => `${k} ${v[1]}/${v[0]}`).join(" · "));
      console.log("   отказы проверки:", JSON.stringify(st.bad));
    }
    fs.mkdirSync(path.dirname(outF), { recursive: true }); fs.writeFileSync(outF, JSON.stringify(res, null, 1)); console.log("→", outF, ((Date.now() - T0) / 1000).toFixed(0) + " с"); return }
  if (cmd === "sample") {
    seed = +arg("--seed", 7); const d = JSON.parse(fs.readFileSync(process.argv[3], "utf8")), n = +(process.argv[4] || 100);
    const pool = []; d.forEach(x => x.v.filter(v => v.shown).forEach(v => pool.push({ tl: x.tl, src: x.s, op: v.op, s: v.s })));
    for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]] }
    const out = pool.slice(0, n); const f = process.argv[3].replace(/\.json$/, "") + "_sample.json"; fs.writeFileSync(f, JSON.stringify(out, null, 1));
    out.forEach((x, i) => console.log(`${String(i + 1).padStart(3)} [${x.tl} ${x.op}] ${x.src}\n      → ${x.s}`)); console.log("→", f); return }
  if (cmd === "score") { const d = JSON.parse(fs.readFileSync(process.argv[3], "utf8")); const r = d.filter(x => x.ok !== undefined), ok = r.filter(x => x.ok);
    console.log(`оценено ${r.length}, можно показать ${ok.length} (${(100 * ok.length / r.length).toFixed(1)} %)`);
    for (const tl of ["de", "en"]) { const t = r.filter(x => x.tl === tl); if (t.length) console.log(`  ${tl}: ${t.filter(x => x.ok).length} / ${t.length}`) }
    r.filter(x => !x.ok).forEach(x => console.log(`  ✗ [${x.tl} ${x.op}] ${x.s}${x.note ? "  — " + x.note : ""}`)); return }
  console.log("команды: try · demo · run · sample · score");
})();
