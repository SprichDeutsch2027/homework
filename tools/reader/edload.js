// Загрузка read.js + edit.js в node для проверок (без браузера)
const fs = require("fs"), path = require("path"), W = path.join(__dirname, "..", "..", "words");
module.exports = function (tl) {
  global.P = { tl }; global.L = "ru"; global.window = {};
  const src = fs.readFileSync(path.join(W, "read.js"), "utf8").split("/* ---------- список текстов")[0] + "\n" + fs.readFileSync(path.join(W, "edit.js"), "utf8");
  const names = ["tokenize", "rdAnalyse", "rdLook", "LVN", "edCtx", "edParse", "edTagSeq", "edOptions", "edReplace", "edApply", "edSimplify", "edSimplifyAll", "edIssues", "edSplit", "edActive", "edRead", "edGrammar", "edDiff", "edAgree", "edLev", "edSuggest", "edMisspelled", "edDocx", "edDetCells", "edInfo", "edMWE", "edMWEOpts", "edMWEFix"];
  const f = new Function(src + "\nreturn {" + names.join(",") + "}"); const E = f();
  const J = n => JSON.parse(fs.readFileSync(path.join(W, "data", "read", n), "utf8"));
  E.data = { dict: J(`${tl}.json`), tag: J(`tag_${tl}.json`), morph: J(`morph_${tl}.json`), simp: J(`simp_${tl}.json`), lex: J(`lex_${tl}.json`) };
  E.ctx = text => E.edCtx(text, E.data);
  return E;
};
