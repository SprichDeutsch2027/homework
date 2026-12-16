/* Проверка «неполный ответ засчитывается» (play.js, partOf, 16.12): node tools/part_ok_test.js
   Берёт функции прямо из play.js — без копии логики. */
"use strict";
const fs = require("fs"), path = require("path");
const src = fs.readFileSync(path.join(__dirname, "..", "play.js"), "utf8");
const a = src.indexOf("const PART_PG ="), b = src.indexOf("  function partFull(");
if (a < 0 || b < 0) { console.error("не нашёл partOf в play.js"); process.exit(1) }
const location = { pathname: "/homework/lessons/x/part1.html" };
const partOf = new Function("location", src.slice(a, b) + "\nreturn partOf;")(location);

const OK = [
  ["Kino", "Ich gehe heute ins Kino"],
  ["Ki", "Ich gehe heute ins Kino"],
  ["gehe Kino", "Ich gehe heute ins Kino"],
  ["kino heute", "Ich gehe heute ins Kino."],          // порядок не важен, регистр и точка тоже
  ["Wohnung", "Die Wohnung ist groß"],
  ["gross", "Die Wohnung ist groß"],                   // ß = ss
  ["Mädchen", "Das Maedchen spielt draußen"],
  ["Wohnug", "Die Wohnung ist groß"],                  // одна опечатка (пропущена буква)
  ["I wa", "I want to go home"],
  ["home", "I want to go home"],
  ["Ich gehe ins", "Ich gehe heute ins Kino"],
];
const BAD = [
  ["Haus", "Ich gehe heute ins Kino"],                  // слова нет в ответе
  ["Kino Haus", "Ich gehe heute ins Kino"],             // одно слово лишнее
  ["K", "Ich gehe heute ins Kino"],                     // одна буква
  ["Kino", "ins Kino"],                                 // короткий ответ (2 слова) — строго
  ["gehst", "gehst"],                                   // одно слово — строго
  ["Ich gehe heute ins Theater", "Ich gehe heute ins Kino"],  // полный ответ с ошибкой — не «кусок»
  ["Kino Kino", "Ich gehe heute ins Kino"],             // одно слово ответа — один раз
  ["", "Ich gehe heute ins Kino"],
];
let bad = 0;
OK.forEach(([t, k]) => { if (!partOf(t, k)) { bad++; console.log("✗ должно засчитаться:", JSON.stringify(t), "←", k) } });
BAD.forEach(([t, k]) => { if (partOf(t, k)) { bad++; console.log("✗ не должно засчитаться:", JSON.stringify(t), "←", k) } });
console.log(bad ? `ошибок: ${bad}` : `всё верно: ${OK.length + BAD.length} проверок`);
process.exit(bad ? 1 : 0);
