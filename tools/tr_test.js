// Проверка перевода слов корзинки: берёт код trLook прямо из site.js (между /*TR{ и /*}TR*/) и словарь words/data/tr2 с диска.
//   node tools/tr_test.js                 — контрольные случаи
//   node tools/tr_test.js corpus.json     — ещё и замер по текстам: {"de": [[предложение, источник], …], "en": […]}
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..");
const src = fs.readFileSync(path.join(R, "site.js"), "utf8"), code = src.slice(src.indexOf("/*TR{"), src.indexOf("/*}TR*/"));
const fetch = async u => { const p = path.join(R, u.replace(/^\/homework\//, "").split("?")[0]); return fs.existsSync(p) ? { ok: true, json: async () => JSON.parse(fs.readFileSync(p, "utf8")) } : { ok: false } };
const trLook = new Function("BASE", "fetch", code + "\nreturn trLook;")("/homework/", fetch);
const CASES = [
  ["heißt", "de", "Wie heißt du?", "heißen", "называться"],
  ["Grüße", "de", "Viele Grüße aus Berlin.", "Gruß", "привет"],
  ["größer", "de", "Das Zimmer ist größer.", "groß", "больш"],
  ["fängt", "de", "Der Film fängt um acht Uhr an.", "anfangen", "начина"],
  ["an", "de", "Der Film fängt um acht Uhr an.", "anfangen", "начина"],
  ["kaufe", "de", "Ich kaufe heute Brot ein.", "einkaufen", "покуп"],
  ["Sie", "de", "Können Sie mir helfen?", "Sie", "Вы"],
  ["sie", "de", "Ich glaube, sie kommt morgen.", "sie", "она"],
  ["Essen", "de", "Das Essen ist fertig.", "Essen", "ед"],
  ["essen", "de", "Wir essen um zwölf.", "essen", "есть"],
  ["gibt", "de", "Hier gibt es ein Café.", "es gibt", "есть"],
  ["Wohnungssuche", "de", "Die Wohnungssuche ist schwer.", "Wohnung + Suche", "квартира"],
  ["würde", "de", "Ich würde gern kommen.", "werden", "бы"],
  ["Spaß", "de", "Das macht Spaß.", "Spaß", "удовольств"],
  ["Lisa", "de", "Heute kommt Lisa zu Besuch.", "", ""],
  ["lade", "de", "Ich lade die App herunter.", "herunterladen", "скач"],
  ["sage", "de", "Wenn du es löst, sage ich es dir.", "sagen", "говорить"],
  ["Ansagen", "de", "Sie hören Ansagen und Gespräche.", "Ansage", "объявлен"],
  ["Morgen", "de", "Guten Morgen!", "Morgen", "утро"],
  ["morgen", "de", "Ich komme morgen.", "morgen", "завтра"],
  ["weiterlernen", "de", "Sie möchten allein weiterlernen.", "weiter + lernen", "дальше"],
  ["pro", "de", "15 Euro pro Stunde.", "pro", "в час"],
  ["gefragt", "de", "Die Frau, die ich gefragt habe, war nett.", "fragen", "спраш"],
  ["So", "de", "So druckt er auch.", "so", "так"],
  ["Fall", "de", "Kreuzen Sie in diesem Fall X an.", "Fall", "случай"],
  ["soll", "de", "Was soll Sami machen?", "sollen", "следует"],
  ["beschlossen", "de", "Die Regierung hat neue Maßnahmen beschlossen.", "beschließen", "реш"],
  ["Wegen", "de", "Wegen des Streiks fielen Züge aus.", "wegen", "из-за"],
  ["Bundesamtes", "de", "Nach Angaben des Bundesamtes.", "Bund + Amt", "федеральный + ведомство"],
  ["been", "en", "She has been here.", "be", "быть"],
  ["gave", "en", "She gave up smoking.", "give up", ""],
  ["went", "en", "She went home.", "go", "идти"],
  ["doesn't", "en", "He doesn't know.", "do not", "не"],
  ["children", "en", "The children play outside.", "child", "реб"],
];
(async () => {
  let bad = 0;
  for (const [w, tl, s, lem, ru] of CASES) {
    const r = await trLook(w, tl, s), ok = r && (lem === "" ? r.name : r.lem === lem && r.tr.ru.includes(ru) && (tl !== "de" || r.tr.uk !== undefined));
    if (!ok) bad++;
    console.log(ok ? "✓" : "✗", w.padEnd(14), "→", r ? `${r.lem} | ${r.tr.ru} | ${r.tr.uk}${r.sep ? " | " + r.sep : ""}${r.name ? " | имя" : ""}` : "—");
  }
  console.log(bad ? `не прошло: ${bad} из ${CASES.length}` : `все ${CASES.length} прошли`);
  const cf = process.argv[2]; if (!cf) process.exit(bad ? 1 : 0);
  const C = JSON.parse(fs.readFileSync(cf, "utf8")), TOK = /[A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+(?:['’-][A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+)*/g, out = {};
  for (const tl of ["de", "en"]) {
    const st = { tr: 0, part: 0, name: 0, none: 0, noUk: 0 }, miss = {}, all = []; let n = 0;
    for (const [s] of C[tl] || []) for (const w of s.match(TOK) || []) {
      if (w.length < 2) continue; n++;
      const r = await trLook(w, tl, s);
      if (!r) { st.none++; miss[w] = (miss[w] || 0) + 1 } else if (r.name) st.name++; else if (r.part) st.part++; else st.tr++;
      if (r && !r.name && !r.tr.uk) st.noUk++;
      all.push([w, s, r]);
    }
    const p = x => (100 * x / n).toFixed(1) + "%";
    console.log(`\n${tl}: слов ${n} · перевод ${p(st.tr)} · сложное слово по частям ${p(st.part)} · имя/название ${p(st.name)} · не найдено ${p(st.none)} · без украинского ${p(st.noUk)}`);
    console.log("  не найдено:", Object.entries(miss).sort((a, b) => b[1] - a[1]).slice(0, 40).map(([w, c]) => `${w}×${c}`).join(", "));
    out[tl] = all;
  }
  fs.writeFileSync("/tmp/tr_eval.json", JSON.stringify(out));
})();
