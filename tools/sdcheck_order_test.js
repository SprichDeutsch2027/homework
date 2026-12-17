/* 17.12: проверка порядка слов (sdcheck.js, topo): верные другие порядки — «ok», неверные — «bad».
   Случаи — tools/sdcheck_order_cases.json: [ожидание, ответ ученика (кирпичики без знаков), [ключ], язык]. Запуск: node tools/sdcheck_order_test.js
   «hast du Zeit jetzt» — разговорный порядок: проверка его не засчитывает (строже, чем можно), так и записано. */
const path = require("path"), fs = require("fs"), R = path.join(__dirname, "..");
const C = require(path.join(R, "sdcheck.js")), P = require(path.join(R, "parse.js"));
P.loader = (tl, f) => { const b = fs.readFileSync(path.join(R, "words/data/kern", tl, f)); return Promise.resolve(f.endsWith(".json") ? JSON.parse(b) : b.buffer.slice(b.byteOffset, b.byteOffset + b.length)) };
const T = JSON.parse(fs.readFileSync(path.join(__dirname, "sdcheck_order_cases.json")));
(async () => { let ok = 0;
  for (const [exp, t, K, tl] of T) { let st = "bad"; const r = C.cmp(t, K, { tl: tl || "de" });
    if (r && r.res === "ok" && !r.pend) st = "ok"; else if (r && r.pend) { const q = await C.order(r, P); st = q && q.res === "ok" ? "ok" : "bad" }
    if (st === exp) ok++; else console.log("✗", exp, st, " ", t, " ⟵ ", K[0]) }
  console.log(ok + " / " + T.length) })();
