// Проверка морфологии русского и украинского (morph.js, words/data/mo/<ru|uk>):
//   node tools/mo_test_slav.js                     — контрольные случаи
//   node tools/mo_test_slav.js ru /tmp/mo_check_ru.json /tmp/ud/UD_Russian-SynTagRus/ru_syntagrus-ud-test.conllu
//   node tools/mo_test_slav.js uk /tmp/mo_check_uk.json /tmp/ud/UD_Ukrainian-IU/uk_iu-ud-test.conllu
// 1) таблицы словаря: 3000 случайных слов — все формы с признаками; 2) незнакомые слова (нет в данных сайта) — догадка начальной формы;
// 3) украинские деепричастия по правилу; 4) живые тексты UD: форма известна, начальная форма и признаки среди вариантов, первый вариант,
// 5) обратно: начальная форма + признаки UD → форма (то, что нужно переводу).
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..");
const M = require(path.join(R, "morph.js"));
const C = {}; const load = async (tl, b) => { const k = tl + b; if (k in C) return C[k]; const p = path.join(R, `words/data/mo/${tl}/${b}.json`); return C[k] = fs.existsSync(p) ? JSON.parse(fs.readFileSync(p)) : null };
const N = M.skN, pct = (a, b) => (100 * a / Math.max(1, b)).toFixed(1) + " %";
const CASES = [
  ["ru", "книгами", "книга", "ablt plur"], ["ru", "людей", "человек", "gent plur"], ["ru", "мне", "я", "datv"], ["ru", "прочту", "прочесть", "1per futr"],
  ["ru", "читающий", "читать", "PRTF pres"], ["ru", "прочитав", "прочитать", "GRND"], ["ru", "лучше", "хороший", "COMP"], ["ru", "елки", "ёлка", "gent"],
  ["ru", "кого-нибудь", "кто-нибудь", "gent"], ["ru", "пятью", "пять", "ablt"], ["ru", "шла", "идти", "femn past"], ["ru", "дочерью", "дочь", "ablt"],
  ["uk", "книжками", "книжка", "ablt plur"], ["uk", "людей", "людина", "gent plur"], ["uk", "мені", "я", "datv"], ["uk", "читатиму", "читати", "1per futr"],
  ["uk", "читаючи", "читати", "GRND"], ["uk", "продавши", "продати", "GRND"], ["uk", "умившись", "умитися", "GRND"], ["uk", "п’ятьма", "п'ять", "ablt"],
  ["uk", "кращого", "кращий", "gent"], ["uk", "йшла", "йти", "femn past"], ["uk", "є", "бути", "pres"], ["uk", "донькою", "донька", "ablt"] ];
const INF = [["ru", "книга", "ablt plur", "книгами"], ["ru", "новый", { case: "acc", gen: "f", num: "sg" }, "новую"], ["ru", "читать", "femn past", "читала"],
  ["ru", "человек", "gent plur", "людей"], ["ru", "идти", "masc past", "шёл"], ["uk", "читати", "1per sing futr", "читатиму"], ["uk", "новий", "femn ablt", "новою"],
  ["uk", "людина", "plur gent", "людей"], ["uk", "читати", "GRND pres", "читаючи"], ["uk", "мати", "3per sing pres", "має"]];

// UD → граммемы OpenCorpora (какие допустимы)
const UDG = { Case: { Nom: ["nomn"], Gen: ["gent", "gen1", "gen2"], Par: ["gen2", "gent"], Dat: ["datv"], Acc: ["accs", "acc2"], Ins: ["ablt"], Loc: ["loct", "loc1", "loc2"], Voc: ["voct", "nomn"] },
  Number: { Sing: ["sing"], Plur: ["plur"] }, Gender: { Masc: ["masc", "ms-f"], Fem: ["femn", "ms-f"], Neut: ["neut"] }, Person: { 1: ["1per"], 2: ["2per"], 3: ["3per"] },
  Tense: { Past: ["past"], Pres: ["pres"], Fut: ["futr"] } };
const CAT = { Case: ["nomn", "gent", "gen1", "gen2", "datv", "accs", "acc2", "ablt", "loct", "loc1", "loc2", "voct"], Number: ["sing", "plur"], Gender: ["masc", "femn", "neut", "ms-f"],
  Person: ["1per", "2per", "3per"], Tense: ["past", "pres", "futr"] };
const featsOk = (gr, F) => Object.keys(UDG).every(k => !F[k] || !UDG[k][F[k]] || !CAT[k].some(g => gr.has(g)) || UDG[k][F[k]].some(g => gr.has(g)));
// разница соглашений UD и словарей (начальная форма): считаем совпадением
const SAME = { ru: { "то": "тот", "все": "весь", "деньги": "деньга", "во": "в", "ко": "к", "со": "с", "об": "о", "обо": "о", "подо": "под", "надо": "над", "передо": "перед", "ото": "от", "изо": "из", "должен": "должный" },
  uk: { "його": "він", "її": "вона", "їх": "вони" } };
const lemOk = (tl, a, gold, pos) => { const L = N(a.l), G = N(gold); if (L === G || (SAME[tl][G] || "") === L) return true;
  if (pos === "ADV" && a.pos === "COMP") return true;        // чаще: UD — «часто», словарь — «частый»
  return false };
// UD → что просить у skInflect
const wantOf = (pos, F) => { const w = [];
  if (pos === "VERB" || pos === "AUX") { if (F.VerbForm === "Inf") w.push("INFN"); else if (F.VerbForm === "Conv") w.push("GRND"); else if (F.VerbForm === "Part") w.push(F.Variant === "Short" ? "PRTS" : "PRTF"); else w.push("VERB");
    if (F.Mood === "Imp") w.push("impr"); if (F.Voice === "Pass" && F.VerbForm === "Part") w.push("pssv") }
  else if (pos === "ADJ") w.push(F.Degree === "Cmp" ? "COMP" : F.Variant === "Short" ? "ADJS" : "ADJF");
  else if (pos === "NOUN") w.push("NOUN");
  for (const k of ["Case", "Number", "Gender", "Person", "Tense"]) if (F[k] && UDG[k][F[k]] && !(k === "Gender" && F.Number === "Plur") && !(k === "Tense" && F.VerbForm === "Part" && F.Voice !== "Pass" && false)) w.push(UDG[k][F[k]][0]);
  if (F.Degree === "Sup" && pos === "ADJ") w.push("Supr");
  if (F.Case === "Acc" && F.Animacy && pos === "ADJ") w.push(F.Animacy === "Anim" ? "anim" : "inan");
  return w };

(async () => {
  let ok = 0;
  for (const [tl, w, l, g] of CASES) { const A = await M.skAnalyze(tl, w, load); const a = A.find(x => N(x.l) === N(l) && g.split(" ").every(t => x.gr.has(t) || x.tag.includes(t)));
    if (a) ok++; else console.log("✗", tl, w, "→", A.slice(0, 3).map(x => x.l + " " + x.tag).join(" | ") || "—", " ждали", l, g) }
  for (const [tl, l, w, f] of INF) { const r = await M.skInflect(tl, l, w, load); if (r === f) ok++; else console.log("✗", tl, l, JSON.stringify(w), "→", r, " ждали", f) }
  console.log(`контрольные: ${ok}/${CASES.length + INF.length}`);
  const [tl, chk, ...ud] = process.argv.slice(2); if (!tl) return;

  if (chk) { const K = JSON.parse(fs.readFileSync(chk));
    // 1) таблицы
    let t = 0, tf = 0, tot = 0;
    for (const [lemma, forms] of K.tables) { const X = await M.skLexeme(tl, lemma, load); const want = new Set(forms.map(([f, g]) => f + "|" + g));
      const got = X.some(x => { const s = new Set(x.forms.filter(f => !/^GRND/.test(f.tag) || tl === "ru").map(f => f.f + "|" + f.t0)); return s.size === want.size && [...want].every(k => s.has(k)) });
      if (got) t++; tot += forms.length; const all = new Set(X.flatMap(x => x.forms.map(f => f.f + "|" + f.t0))); tf += forms.filter(([f, g]) => all.has(f + "|" + g)).length }
    console.log(`${tl} таблицы словаря: слов ${K.tables.length}, полностью совпали ${pct(t, K.tables.length)}; форм ${tot}, совпали ${pct(tf, tot)}`);
    // 2) незнакомые слова
    let gl = 0, gt = 0, gk = 0;
    for (const [f, lemma, tag] of K.oov) { const A = await M.skAnalyze(tl, f, load); if (!A.length) continue; gk++;
      if (N(A[0].l) === N(lemma)) gl++; if (N(A[0].l) === N(lemma) && A[0].tag.split(/[ ,]/)[0] === tag.split(/[ ,]/)[0]) gt++ }
    console.log(`${tl} незнакомые редкие слова (${K.oov.length}): есть догадка ${pct(gk, K.oov.length)}, начальная форма верна ${pct(gl, K.oov.length)}, и часть речи ${pct(gt, K.oov.length)}`);
    // 3) деепричастия (uk)
    if (K.grnd.length) { let a = 0, s = 0; const smp = []; for (const x of K.grnd) if ((await M.skLexeme(tl, x[0], load)).length) smp.push(x);
      for (const [v, g] of smp) { const A = await M.skAnalyze(tl, g, load); if (A.some(x => N(x.l) === N(v) && x.pos === "GRND")) a++;
        const X = await M.skLexeme(tl, v, load); if (X.some(x => x.forms.some(f => N(f.f) === N(g) && /^GRND/.test(f.tag)))) s++ }
      console.log(`${tl} деепричастия по правилу (${smp.length} — у глаголов, которые есть в данных): разбор → глагол ${pct(a, smp.length)}, глагол → деепричастие ${pct(s, smp.length)}`) }
  }

  // 4) переводы предложений сайта (words/data/sx: tr и варианты) — есть ли у каждого слова форма в словаре
  { let n = 0, k = 0; const miss = {};
    const walk = o => { if (!o || typeof o !== "object") return; if (o.tr && typeof o.tr[tl] === "string") for (const w of o.tr[tl].match(/[а-яёіїєґ'’ʼ-]+/gi) || []) { if (/^-|-$/.test(w)) continue; S.push(w) } for (const v of Object.values(o)) walk(v) };
    const S = []; for (const d of ["de", "en"]) { const dir = path.join(R, "words/data/sx", d); if (fs.existsSync(dir)) for (const f of fs.readdirSync(dir)) walk(JSON.parse(fs.readFileSync(path.join(dir, f)))) }
    for (const w of S) { const A = (await M.skAnalyze(tl, w, load)).filter(a => !a.guess); n++; if (A.length) k++; else miss[w] = (miss[w] || 0) + 1 }
    console.log(`${tl} переводы предложений сайта: слов ${n}, форма в словаре ${pct(k, n)}; не нашлось: ${Object.keys(miss).slice(0, 25).join(", ")}`) }

  // 5–6) тексты UD
  for (const file of ud) {
    const toks = [];
    for (const line of fs.readFileSync(file, "utf8").split("\n")) { if (!line || line[0] === "#") continue; const c = line.split("\t"); if (/[-.]/.test(c[0])) continue;
      if (/^(PUNCT|SYM|NUM|X)$/.test(c[3]) || /\.$/.test(c[2]) || !/^[а-яёіїєґ'’ʼ-]+$/i.test(c[1]) || /^-|-$/.test(c[1])) continue;
      const F = {}; if (c[5] !== "_") for (const kv of c[5].split("|")) { const [k, v] = kv.split("="); F[k] = v }
      toks.push({ w: c[1], l: c[2], pos: c[3], F }) }
    const S = { all: [0, 0, 0, 0, 0, 0], name: [0, 0, 0, 0, 0, 0] }, miss = {}, inf = [0, 0, 0], infMiss = {};
    for (const t of toks) { const A = await M.skAnalyze(tl, t.w, load), D = A.filter(a => !a.guess), s = S[t.pos === "PROPN" ? "name" : "all"];
      s[0]++; if (D.length) s[1]++;
      const L = A.filter(a => lemOk(tl, a, t.l, t.pos)); if (L.length) s[2]++; else { const k = t.w.toLowerCase() + " (" + t.l + ")"; if (t.pos !== "PROPN") miss[k] = (miss[k] || 0) + 1 }
      if (L.some(a => featsOk(a.gr, t.F))) s[3]++;
      if (A.length && lemOk(tl, A[0], t.l, t.pos)) s[4]++;
      if (A.length && lemOk(tl, A[0], t.l, t.pos) && featsOk(A[0].gr, t.F)) s[5]++;
      const fixed = A.some(a => /^(PRED|PRCL|CONJ|ADVB|INTJ|PREP)$/.test(a.pos) && N(a.l) === N(t.w));      // можно, бы, нет — не изменяются
      if (/^(NOUN|ADJ|VERB|AUX)$/.test(t.pos) && !(t.pos === "ADJ" && t.F.VerbForm) && !fixed) { const w = wantOf(t.pos, t.F); inf[0]++;
        const lem = SAME[tl][N(t.l)] || t.l, X = await M.skLexeme(tl, lem, load);
        const r = await M.skInflect(tl, lem, w.join(" "), load);
        if (r && N(r) === N(t.w)) inf[1]++; else { const k = `${t.l} ${w.join(",")} → ${r} (в тексте ${t.w.toLowerCase()})`; infMiss[k] = (infMiss[k] || 0) + 1 }
        const alt = { gent: ["gen1"], loct: ["loc1"], accs: ["acc1"] };
        if (X.some(x => x.forms.some(f => N(f.f) === N(t.w) && w.filter(g => !/^(NOUN|VERB|ADJF|ADJS|INFN|GRND|PRTF|PRTS|COMP)$/.test(g)).every(g => f.gr.has(g) || (alt[g] || []).some(y => f.gr.has(y)))))) inf[2]++ } }
    const row = (n, s) => console.log(`  ${n}: слов ${s[0]} · форма в словаре ${pct(s[1], s[0])} · верная начальная форма среди вариантов ${pct(s[2], s[0])} · и признаки ${pct(s[3], s[0])} · первый вариант: начальная форма ${pct(s[4], s[0])}, с признаками ${pct(s[5], s[0])}`);
    console.log(`${tl} · ${path.basename(file)}`); row("без имён", S.all); row("имена", S.name);
    console.log(`  обратно (начальная форма + признаки → форма, сущ./прил./глаголы ${inf[0]}): первая форма = текст ${pct(inf[1], inf[0])}, текст среди форм с этими признаками ${pct(inf[2], inf[0])}`);
    console.log("  чаще всего не нашлось:", Object.entries(miss).sort((a, b) => b[1] - a[1]).slice(0, 30).map(x => x[0] + "×" + x[1]).join(", "));
    console.log("  обратно, ошибки:", Object.entries(infMiss).sort((a, b) => b[1] - a[1]).slice(0, 25).map(x => x[0] + "×" + x[1]).join("; "));
  }
})();
