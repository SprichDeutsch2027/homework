// Проверка sdcheck.js (HANDOFF §75): node tools/sdcheck_test.js — ответы голосом на «Перевод-ловушку» de29 2.8 и ловушки на ложный ✓.
const path = require("path"), R = path.join(__dirname, "..");
const C = require(path.join(R, "sdcheck.js")), P0 = require(path.join(R, "parse.js")), { load } = require(path.join(__dirname, "kern", "run.js"));
const P = { analyze: (s, tl) => P0.analyze(s, tl, load) };
const K1 = ["Lena tanzt mit ihrem Opa, und Tim tanzt mit seiner Oma."], K2 = ["Am Sonntag fahre ich zu meiner Tante und gratuliere ihr."],
  K3 = ["Habt ihr eurem Onkel schon gratuliert und ihm Blumen geschenkt?"], K4 = ["Ich glaube, dass deine Cousine ihr Geschenk schon bekommen hat."];
const VY = "Вы уже поздравили своего дядю и подарили ему цветы?";
const CASES = [
  // [ответ, ключ, ожидание, задание (для «Вы»), голос?]
  ["Alena Tanz mit ihrem Opa und Tim mit seiner Oma", K1, "near"],                 // имя искажено распознаванием, tanzt → Tanz — только «почти»
  ["Lena tanzt mit ihrem Opa und Tim mit seiner Oma", K1, "ok"],                    // второй tanzt опущен — верно
  ["Lena tanzt mit seinem Opa und Tim mit seiner Oma", K1, "bad"],
  ["am Sonntag fahre ich zu meiner Tante und gratuliere ihr", K2, "ok"],
  ["ich fahre am Sonntag zu meiner Tante und gratuliere ihr", K2, "ok"],            // другой порядок — верно
  ["am Sonntag ich fahre zu meiner Tante und gratuliere ihr", K2, "bad"],           // V2 нарушено
  ["am Sonntag fahre ich zu meiner Tante und ihr gratuliere", K2, "bad"],
  ["am Sonntag fahre ich zu meiner Tante und gratuliere sie", K2, "bad"],
  ["haben Sie schon ihrem Onkel gratuliert und im Blumen geschenkt", K3, "ok", VY], // «Вы» → Sie, ihm = im на слух, schon — свободно
  ["habt ihr schon eurem Onkel gratuliert und ihm Blumen geschenkt", K3, "ok", VY],
  ["habt ihr euren Onkel schon gratuliert und ihm Blumen geschenkt", K3, "near", VY],
  ["habt ihr eurem Onkel gratuliert schon und ihm Blumen geschenkt", K3, "bad", VY],
  ["haben Sie Ihrem Onkel schon gratuliert und ihm Blumen geschenkt", K3, "bad", "Ты уже поздравил дядю?"],   // без «Вы» в задании Sie не принимается
  ["ich glaube deine Cousine hat ihr Geschenk schon bekommen", K4, "ok"],           // без dass — верно
  ["ich glaube dass deine Cousine hat ihr Geschenk schon bekommen", K4, "bad"],
  ["ich glaube deine Cousine ihr Geschenk schon bekommen hat", K4, "bad"],
  ["Ich glaube, dass deine Cousine ihr Geschenk schon bekommen hat.", K4, "ok", "", false],
  ["Am Sonntag fahre ich zu meiner Tante und gratuliere im.", K2, "bad", "", false], // набранный текст: im ≠ ihm
];
(async () => {
  let ok = 0;
  for (const [s, k, want, src, voice] of CASES) {
    const r = await C.order(C.cmp(s, k, { tl: "de", voice: voice !== false, src: src || "" }), P);
    const good = r.res === want; if (good) ok++;
    console.log(`${good ? "✓" : "✗"} ${want.padEnd(4)} ${r.res.padEnd(4)} ${s}  →  ${r.toks.map(t => t.st === "ok" ? t.o : `[${t.st}:${t.o}]`).join(" ")}`);
  }
  console.log(`\n${ok} / ${CASES.length}`); if (ok !== CASES.length) process.exit(1);
})();
