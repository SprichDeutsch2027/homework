// Sprich-Kern · проверка parse.js (то, что работает в браузере, с 8-битными весами) на тестовых частях UD.
//   node tools/kern/ud_eval.js de /tmp/ud/UD_German-GSD/de_gsd-ud-test.conllu [/tmp/ud/UD_German-HDT/de_hdt-ud-test.conllu] [--max 2000]
// Текст предложения берём из «# text» и режем своим токенизатором; слова сопоставляем с эталоном по порядку (если число слов не совпало — предложение считаем отдельно).
// Печатает UPOS, XPOS, UAS, LAS (без знаков препинания и со знаками), долю предложений с той же токенизацией и скорость;
// если у весов есть выход «признаки слова» (шаг 4) — точность каждого признака (у всех слов: «нет признака» тоже ответ; в HDT Mood и Tense не считаем — размечены не так).
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..", "..");
const P = require(path.join(R, "parse.js"));
const args = process.argv.slice(2), tl = args[0], mi = args.indexOf("--max"), MAX = mi >= 0 ? +args[mi + 1] : 1e9;
const files = args.slice(1).filter((a, i, A) => !a.startsWith("--") && A[i - 1] !== "--max");
const DIR = process.env.KERN || path.join(R, "words/data/kern");
const load = async (t, f) => { const p = path.join(DIR, t, f); if (!fs.existsSync(p)) return null; const b = fs.readFileSync(p); return f.endsWith(".json") ? JSON.parse(b) : b.buffer.slice(b.byteOffset, b.byteOffset + b.length) };
(async () => {
  for (const f of files) {
    const S = []; let cur = null;
    for (const l of fs.readFileSync(f, "utf8").split("\n")) {
      if (l.startsWith("# text = ")) cur = { text: l.slice(9), w: [] };
      else if (/^\d+\t/.test(l) && cur) { const c = l.split("\t"); const ft = {}; if (c[5] !== "_") for (const kv of c[5].split("|")) { const [k, v] = kv.split("="); ft[k] = v } cur.w.push({ f: c[1], up: c[3], xp: c[4], h: +c[6], rel: c[7], ft }) }
      else if (!l.trim() && cur) { S.push(cur); cur = null }
    }
    let n = 0, same = 0, w = 0, up = 0, xp = 0, ua = 0, la = 0, wn = 0, uan = 0, lan = 0; const t0 = Date.now(), FT = {}, skip = /HDT/.test(f) ? ["Mood", "Tense"] : [];
    for (const s of S.slice(0, MAX)) {
      n++; const p = await P.parse(s.text, tl, load);
      if (!p || p.w.length !== s.w.length) continue; same++;
      p.w.forEach((x, i) => { const g = s.w[i], rel = g.rel; w++;
        if (x.up === g.up) up++; if (x.xp === g.xp) xp++;
        const relOk = x.rel === rel || x.rel === rel.split(":")[0];
        if (x.h === g.h) { ua++; if (relOk) la++ }
        if (g.up !== "PUNCT") { wn++; if (x.h === g.h) { uan++; if (relOk) lan++ } }
        if (x.ft) for (const k of ["Case", "Number", "Gender", "Person", "Tense", "Mood", "VerbForm", "Degree"]) { if (skip.includes(k)) continue;
          const F = FT[k] || (FT[k] = [0, 0, 0, 0]); F[0]++; if ((x.ft[k] || "_") === (g.ft[k] || "_")) F[1]++; if (g.ft[k]) { F[2]++; if (x.ft[k] === g.ft[k]) F[3]++ } } });
    }
    const pc = (a, b) => (100 * a / b).toFixed(2);
    console.log(`${path.basename(f)}: ${n} предл., токенизация совпала ${pc(same, n)} % · UPOS ${pc(up, w)} · XPOS ${pc(xp, w)} · UAS ${pc(ua, w)} · LAS ${pc(la, w)} · без знаков: UAS ${pc(uan, wn)} LAS ${pc(lan, wn)} · ${((Date.now() - t0) / n).toFixed(1)} мс/предл.`);
    if (Object.keys(FT).length) console.log("   признаки (все слова / слова, у которых признак есть): " + Object.entries(FT).map(([k, F]) => `${k} ${pc(F[1], F[0])} / ${pc(F[3], F[2])}`).join(" · "));
  }
})();
