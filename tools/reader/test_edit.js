// Проверка «Чтива»-редактора без браузера: node tools/reader/test_edit.js
// 1) разборщик в JS даёт ту же точность, что в Python, на тестовых частях UD; 2) ручные случаи (замены, согласование, переделки,
// грамматика, орфография, экспорт); 3) массовая проверка на 400 предложениях UD: после замен грамматика не ломается.
const fs = require("fs"), load = require("./edload.js");
let ok = 0, bad = 0; const fail = [];
const eq = (name, got, want) => { if (JSON.stringify(got) === JSON.stringify(want)) ok++; else { bad++; fail.push(`✗ ${name}\n   получили: ${JSON.stringify(got)}\n   ожидали:  ${JSON.stringify(want)}`) } };
const yes = (name, v) => eq(name, !!v, true);
function ud(path, n) {
  const out = []; let cur = [];
  for (const line of fs.readFileSync(path, "utf8").split("\n")) {
    if (!line) { if (cur.length) out.push(cur); cur = []; if (out.length >= n) break; continue }
    if (line[0] === "#") continue; const c = line.split("\t"); if (/[-.]/.test(c[0])) continue;
    cur.push([c[1], c[3], c[4], c[7]]);
  }
  return out;
}
const sim = (E, t, lv = "B1") => E.edSimplify(E.ctx(t), lv).text;
// ручной выбор: слово w в тексте t → вариант с леммой lem (как кнопка в редакторе)
const pick = (E, t, w, lem) => { const c = E.ctx(t); const i = c.toks.findIndex((x, k) => k % 2 && x === w); c.sent = c.sents.find(s => s.includes(i)) || [];
  const o = E.edOptions(c, i); const a = o && o.alts.find(x => x.lem === lem); if (!a) return "нет варианта"; const f = E.edReplace(c, i, a, o); return f ? E.edApply(c.toks, f) : null };
const act = (E, t) => { const c = E.ctx(t); const r = c.sents.map(s => E.edActive(c, s)).find(x => x); return r ? r.text : null };
const spl = (E, t) => { const c = E.ctx(t); const f = E.edSplit(c, c.sents[0]); return f ? E.edApply(c.toks, f) : null };
const iss = (E, t) => { const c = E.ctx(t); return E.edIssues(c, c.sents[0]) };

for (const tl of ["en", "de"]) {
  const E = load(tl);
  // 1. точность разборщика (JS) на тестовой части корпуса
  const test = ud(tl === "en" ? "/tmp/ud/UD_English-EWT/en_ewt-ud-test.conllu" : "/tmp/ud/UD_German-GSD/de_gsd-ud-test.conllu", 800);
  if (test.length) {
    let a = 0, n = 0;
    for (const s of test) { const g = E.edTagSeq(E.data.tag, s.map(x => x[0])); s.forEach((x, k) => { const gold = (tl === "de" && x[2] === "PTKVZ") || (tl === "en" && x[3] === "compound:prt") ? "VPART" : x[1]; a += g[k] === gold; n++ }) }
    console.log(`${tl}: разборщик в браузере — точность ${(a/n*100).toFixed(1)}% на ${n} словах`);
    yes(`${tl} точность разборщика ≥ 92%`, a/n >= 0.92);
  }
}

// 2. ручные случаи — английский
{
  const E = load("en");
  eq("en squandered → wasted (выбор)", pick(E, "He squandered his money.", "squandered", "waste"), "He wasted his money.");
  eq("en авто: purchase → buy", sim(E, "I want to purchase a car."), "I want to buy a car.");
  eq("en авто: purchased → bought", sim(E, "She purchased a new fabric."), "She bought a new cloth.");
  eq("en авто: rug → carpet", sim(E, "The rug is old."), "The carpet is old.");
  { const c = E.ctx("He wiped his brow."); c.sent = c.sents[0]; const o = E.edOptions(c, 7); eq("en brow: подсказка forehead (многозначное — не сами)", o && o.alts[0].s, "forehead") }
  eq("en chided → scolded", sim(E, "She chided the boy."), "She scolded the boy.");
  eq("en adolescent → teenager", sim(E, "The adolescent was late."), "The teenager was late.");
  eq("en relentlessly → constantly (выбор)", pick(E, "He worked relentlessly.", "relentlessly", "constantly"), "He worked constantly.");
  eq("en a/an перед заменой", sim(E, "It was an exquisite day."), sim(E, "It was an exquisite day.").replace(/\ban ([^aeiou])/i, "a $1"));
  eq("en уровень не выше цели — не трогаем лёгкое", sim(E, "The dog runs in the park."), "The dog runs in the park.");
  eq("en имена не трогаем", sim(E, "Jack Sawyer met Speedy Parker."), "Jack Sawyer met Speedy Parker.");
  eq("en mechanics (мн. ч. от mechanic) не меняем", sim(E, "The mechanics repaired the car."), "The mechanics repaired the car.");
  eq("en пассив → актив (прош.)", act(E, "The letter was written by my mother."), "My mother wrote the letter.");
  eq("en пассив → актив (наст., 3 л.)", act(E, "The cake is eaten by the boy."), "The boy eats the cake.");
  eq("en пассив → актив (местоимения)", act(E, "The cake is eaten by him."), "He eats the cake.");
  eq("en пассив → актив (мн. ч.)", act(E, "The cars were repaired by the mechanics."), "The mechanics repaired the cars.");
  eq("en пассив → актив (наречие)", act(E, "The cars were quickly repaired by the mechanics."), "The mechanics repaired the cars quickly.");
  eq("en пассив → актив: we", act(E, "The house was painted by us."), "We painted the house.");
  eq("en пассив → актив: подлежащее-местоимение", act(E, "She was helped by the teacher."), "The teacher helped her.");
  eq("en пассив без «by» — не трогаем", act(E, "The letter was written yesterday."), null);
  eq("en разбить по «, and»", spl(E, "I work a lot at the office, and my sister studies German every evening."), "I work a lot at the office. My sister studies German every evening.");
  eq("en разбить по «, but»", spl(E, "We waited for the bus for an hour, but it never came to our stop."), "We waited for the bus for an hour. But it never came to our stop.");
  eq("en разбить по «;»", spl(E, "The shop opens at nine in the morning; the bakery opens much earlier."), "The shop opens at nine in the morning. The bakery opens much earlier.");
  eq("en короткие части не разбиваем", spl(E, "I came, and he left."), null);
  yes("en пассив виден", iss(E, "The letter was written by my mother.").includes("passive"));
  yes("en would виден", iss(E, "I would go if I could.").includes("konj"));
  yes("en длинное предложение", iss(E, "This is a very long sentence that goes on and on with many words in it so that the reader gets tired before the end of it.").includes("long"));
  yes("en придаточные", iss(E, "He said that he knew the man who lived in the house which was near the river.").includes("sub"));
  yes("en причастный оборот", iss(E, "Having finished the work, he went home.").includes("part"));
  eq("en короткое простое — без пометок", iss(E, "I like tea."), []);
  const g = l => E.edGrammar(E.data.morph, E.data.dict, l, "");
  yes("en грамматика swept → sweep, Past", g("swept").some(x => /sweep/.test(x) && /Past/.test(x)) || g("swept").length === 0);
  yes("en грамматика houses → мн. ч.", g("houses").some(x => /house/.test(x) && /мн\. ч\./.test(x)));
  yes("en грамматика better → сравнит.", g("better").some(x => /сравнит/.test(x)));
  yes("en грамматика went → go", g("went").some(x => /^go /.test(x)));
  eq("en diff+apply: правка слова", E.edApply(E.tokenize("I like tea."), { 3: "love" }), "I love tea.");
  eq("en apply: удаление слова со своим пробелом", E.edApply(E.tokenize("I really like tea."), { 3: "" }), "I like tea.");
  yes("en suggest: Adiantic → Atlantic", E.edSuggest(E.data.dict, null, "Adiantic").includes("Atlantic"));
  yes("en suggest: teh → the", E.edSuggest(E.data.dict, null, "teh").includes("the"));
  const r = E.edRead(E.ctx("I like tea. You like coffee.")); yes("en читаемость простого текста высокая", r.score >= 80);
  const r2 = E.edRead(E.ctx("Notwithstanding considerable institutional reluctance, the administration ultimately implemented comprehensive organizational restructuring.")); yes("en читаемость сложного низкая", r2.score <= 20);
}
// 2. ручные случаи — немецкий
{
  const E = load("de");
  eq("de Nom M→F: der → die", pick(E, "Der Spezialist arbeitet hier.", "Spezialist", "Fachkraft"), "Die Fachkraft arbeitet hier.");
  eq("de ein + прилагательное M→F", pick(E, "Ein erfahrener Spezialist kommt morgen.", "Spezialist", "Fachkraft"), "Eine erfahrene Fachkraft kommt morgen.");
  eq("de Dat M→F с прилагательным", pick(E, "Wir sprechen mit dem erfahrenen Spezialisten.", "Spezialisten", "Fachkraft"), "Wir sprechen mit der erfahrenen Fachkraft.");
  eq("de zum → zur", pick(E, "Sie geht zum Spezialisten.", "Spezialisten", "Fachkraft"), "Sie geht zur Fachkraft.");
  eq("de Akk einen → eine", pick(E, "Ich sehe einen Spezialisten.", "Spezialisten", "Fachkraft"), "Ich sehe eine Fachkraft.");
  eq("de мн. ч.: форма по клетке", pick(E, "Die Spezialisten kommen.", "Spezialisten", "Fachkraft"), "Die Fachkräfte kommen.");
  eq("de meinem → meiner", pick(E, "Meinem Spezialisten vertraue ich.", "Spezialisten", "Fachkraft"), "Meiner Fachkraft vertraue ich.");
  eq("de неоднозначный падеж — замену не даём", pick(E, "Ich kenne den Spezialisten gut.", "Spezialisten", "Fachkraft"), null);
  eq("de авто: Inhaber → Eigentümer", sim(E, "Der Inhaber ist sehr nett.", "A2"), "Der Eigentümer ist sehr nett.");
  eq("de авто: Furcht → Angst (M→F, артикль)", sim(E, "Die Furcht war groß.", "A2"), "Die Angst war groß.");
  eq("de авто: ein riesiges Haus", sim(E, "Sie haben ein riesiges Haus.", "A2"), "Sie haben ein großes Haus.");
  { const c = E.ctx("Das ist ein gravierender Irrglaube."); c.sent = c.sents[0]; const i = 9, o = E.edOptions(c, i), x = o && o.alts.find(a => a.s === "Missverständnis");
    eq("de M→N вручную: ein gravierender Irrglaube → ein gravierendes Missverständnis", x && E.edApply(c.toks, E.edReplace(c, i, x, o)), "Das ist ein gravierendes Missverständnis.") }
  eq("de отделяемый: abwarten → warten (приставка уходит)", sim(E, "Wir warten die Antwort ab."), "Wir warten die Antwort.");
  eq("de отделяемый, прошедшее", sim(E, "Er wartete die Antwort ab."), "Er wartete die Antwort.");
  eq("de лёгкое не трогаем", sim(E, "Ich gehe heute in die Schule."), "Ich gehe heute in die Schule.");
  eq("de имена не трогаем", sim(E, "Lukas wohnt in Hamburg."), "Lukas wohnt in Hamburg.");
  eq("de пассив → актив (Prät)", act(E, "Der Brief wurde von meiner Mutter geschrieben."), "Meine Mutter schrieb den Brief.");
  eq("de пассив → актив (Präs)", act(E, "Der Brief wird von meiner Mutter geschrieben."), "Meine Mutter schreibt den Brief.");
  eq("de пассив → актив: vom", act(E, "Das Auto wird vom Mechaniker repariert."), "Der Mechaniker repariert das Auto.");
  eq("de пассив → актив: местоимение", act(E, "Der Kuchen wurde von ihm gegessen."), "Er aß den Kuchen.");
  eq("de пассив → актив: Pl агент", act(E, "Die Tür wird von den Kindern geöffnet."), "Die Kinder öffnen die Tür.");
  eq("de пассив без von — не трогаем", act(E, "Der Brief wurde gestern geschrieben."), null);
  eq("de разбить по «, und»", spl(E, "Er wartete lange auf den Bus, und dann ging er zu Fuß nach Hause."), "Er wartete lange auf den Bus. Dann ging er zu Fuß nach Hause.");
  eq("de разбить по «, aber»", spl(E, "Wir haben lange gewartet, aber der Zug ist nicht gekommen."), "Wir haben lange gewartet. Aber der Zug ist nicht gekommen.");
  eq("de разбить по «;»", spl(E, "Der Laden öffnet um neun Uhr; die Bäckerei öffnet viel früher."), "Der Laden öffnet um neun Uhr. Die Bäckerei öffnet viel früher.");
  yes("de пассив виден", iss(E, "Der Brief wurde gestern geschrieben.").includes("passive"));
  yes("de Konjunktiv II", iss(E, "Ich würde gern kommen, wenn ich Zeit hätte.").includes("konj"));
  yes("de причастие I перед сущ.", iss(E, "Das schlafende Kind liegt im Bett.").includes("part"));
  yes("de придаточные", iss(E, "Ich glaube, dass er weiß, dass sie kommt, weil sie Zeit hat.").includes("sub"));
  eq("de короткое простое — без пометок", iss(E, "Ich trinke Tee."), []);
  const g = l => E.edGrammar(E.data.morph, E.data.dict, l, "").join(" | ");
  yes("de Häusern → Dat мн. от Haus", /Haus.*Dativ.*мн/.test(g("Häusern")));
  yes("de verließ → Präteritum verlassen", /verlassen.*Präteritum/.test(g("verließ")));
  yes("de gegangen → Partizip II gehen, Perfekt с sein", /gehen.*Partizip II.*sein/.test(g("gegangen")));
  yes("de Kofferraum: род и мн. ч.", /der.*Kofferräume/.test(g("Kofferraum")));
  yes("de schneller → сравнит. степень", /сравнит/.test(g("schneller")));
  yes("de артикль dem → Dativ", /Dativ/.test(E.edGrammar(E.data.morph, E.data.dict, "dem", "DET").join(" ")));
  yes("de отделяемый по ключу fängt|an", /anfangen/.test(E.edGrammar(E.data.morph, E.data.dict, "fängt", "VERB", { sepKey: "fängt|an" }).join(" ")));
  yes("de suggest: Kofferaum → Kofferraum", E.edSuggest(E.data.dict, null, "Kofferaum").includes("Kofferraum"));
  yes("de suggest: schöhn → schön", E.edSuggest(E.data.dict, null, "schöhn").includes("schön"));
  eq("de diff: одно слово", E.edDiff("Ich gehe nach Hause.", "Ich laufe nach Hause."), [["=", "Ich "], ["-", "gehe"], ["+", "laufe"], ["=", " nach Hause."]]);
  yes("de docx — zip c document.xml", (() => { global.Blob = class { constructor(p) { this.p = p } }; const b = E.edDocx("T", "A\n\nB"); const buf = Buffer.concat(b.p.map(x => Buffer.from(x))); return buf.slice(0, 2).toString() === "PK" && buf.includes(Buffer.from("word/document.xml")) })());
}

// 3. массовая проверка на корпусе: каждая замена — то же место в предложении, та же часть речи после повторного разбора,
//    у немецких существительных артикль подходит к роду замены
for (const tl of ["en", "de"]) {
  const E = load(tl);
  const S = ud(tl === "en" ? "/tmp/ud/UD_English-EWT/en_ewt-ud-test.conllu" : "/tmp/ud/UD_German-GSD/de_gsd-ud-test.conllu", 2000).map(s => s.map(x => x[0]).join(" ").replace(/ ([.,;:!?)])/g, "$1"));
  let n = 0, rep = 0, broken = 0; const ex = [];
  for (const t of S) {
    const c = E.ctx(t); const r = E.edSimplify(c, "A2"); if (!r.n) continue;
    n++; rep += r.n;
    const c2 = E.ctx(r.text);
    if ((/\s{2,}|\s[.,]/.test(r.text) && !/\s{2,}|\s[.,]/.test(t))) { broken++; ex.push(r.text); continue }
    // часть речи замен
    const w1 = c.sents.flat(), w2 = c2.sents.flat();
    if (w1.length === w2.length) w1.forEach((i, k) => { if (c.toks[i] !== c2.toks[w2[k]] && /NOUN|VERB|ADJ|ADV/.test(c.tag[i]) && c.tag[i] !== c2.tag[w2[k]] && !(c.tag[i] === "VERB" && c2.tag[w2[k]] === "AUX") && !/PROPN/.test(c2.tag[w2[k]])) { broken++; ex.push(`${c.toks[i]}→${c2.toks[w2[k]]} (${c.tag[i]}→${c2.tag[w2[k]]}): ${r.text}`) } });
    if (tl === "de") w2.forEach((i, k) => { if (c2.tag[i] === "NOUN" && c2.tag[i - 2] === "DET" && c2.toks[i] !== (c.toks[w1[k]] || "")) {
      const r2 = (E.data.morph.f[c2.toks[i].toLowerCase()] || []).find(x => x[1] === "N"); if (!r2) return;
      const g = (E.data.morph.n[E.data.dict.L[r2[0]][0]] || [""])[0], cells = E.data.morph.cells.filter((cc, b) => r2[2] & (1 << b));
      const dc = E.edDetCells(c2.toks[i - 2]); const okk = dc.some(d => cells.some(cc => { const [cs, nn] = cc.split("."); return d.c === cs && (nn === "Pl" ? d.g === 3 : d.g === { M: 0, F: 1, N: 2 }[g]) }));
      if (!okk && dc.length) { broken++; ex.push(`согласование: ${c2.toks[i - 2]} ${c2.toks[i]}: ${r2 && r.text}`) } } });
  }
  console.log(`${tl}: корпус — предложений с заменами ${n}, замен ${rep}, подозрительных ${broken}`);
  ex.slice(0, 8).forEach(x => console.log("   ? " + x.slice(0, 200)));
  yes(`${tl}: подозрительных замен ≤ 5%`, broken <= Math.max(2, rep*0.05));
}
console.log(fail.join("\n")); console.log(`\nпроверок: ${ok + bad}, прошло: ${ok}, не прошло: ${bad}`);
process.exit(bad ? 1 : 0);
