// Проверка Code.gs v22 без Google: node tools/report/test/v22_test.js <хранилище сайта>
const fs = require("fs"), path = require("path"), R = process.argv[2] || path.join(__dirname, "..", "..", "..");
const src = fs.readFileSync(path.join(R, "tools/report/gs/v22_report.js"), "utf8");
function sheet(rows) { return { rows, getLastRow() { return this.rows.length }, getRange(r, c, nr, nc) { const me = this; return {
  getValues() { return me.rows.slice(r - 1, r - 1 + (nr || 1)).map(x => x.slice(c - 1, c - 1 + (nc || 1)).concat(Array(Math.max(0, (nc || 1) - x.length)).fill(""))) },
  setValues(v) { v.forEach((row, i) => { me.rows[r - 1 + i] = me.rows[r - 1 + i] || []; row.forEach((x, j) => me.rows[r - 1 + i][c - 1 + j] = x) }) } } },
  appendRow(x) { this.rows.push(x) }, setFrozenRows() { } } }
const sheets = { "Результати": sheet([["Дата", "Ім'я", "Урок"],
  [new Date(), "Feodor", "урок 5 · Farben & Dinge um mich herum"], [new Date(), "Kirill", "урок 11 · Weekend Plans"]]) };
const mails = [];
const G = { book_: () => ({ getSheetByName: n => sheets[n], insertSheet: n => (sheets[n] = sheet([])) }),
  accNickByTok_: t => t === "T" ? "Teacher" : t === "S" ? "Feodor" : "", accKey_: n => String(n).toLowerCase(),
  PropertiesService: { getScriptProperties: () => ({ getProperty: k => k === "MEET_HOST" ? "teacher" : "" }) },
  LockService: { getScriptLock: () => ({ waitLock() { }, releaseLock() { } }) },
  UrlFetchApp: { fetch: u => ({ getContentText: () => fs.readFileSync(path.join(R, u.replace(/^https:\/\/[^/]+\/homework\//, "").split("?")[0]), "utf8") }) },
  MailApp: { sendEmail: (...a) => mails.push(a.length > 1 ? { to: a[0], subject: a[1], body: a[2] } : a[0]) }, Session: { getEffectiveUser: () => ({ getEmail: () => "t@x" }) },
  Utilities: { formatDate: () => "13.12.2026", newBlob: (s, t, n) => ({ s, n }) }, turnUse_: () => ({ ok: true, day: 0.4, month: 12, cap: 20, rooms: [] }),
  ScriptApp: { getProjectTriggers: () => [] } };
const f = new Function(...Object.keys(G), src + "; return { mark_, weeklyReport, turnDaily };")(...Object.values(G));
let ok = 0, bad = 0; const t = (c, m) => { c ? ok++ : (bad++, console.log("✗", m)) };
t(f.mark_({ act: "set", tok: "S", slug: "de8_U5_A1_2026-12-11", ex: "1.2", on: 1 }).err === "host", "ученик не может отмечать");
t(f.mark_({ act: "set", tok: "T", slug: "de8_U5_A1_2026-12-11", ex: "1.2", on: 1 }).ok, "преподаватель отмечает");
f.mark_({ act: "set", tok: "T", slug: "de8_U5_A1_2026-12-11", ex: "2.1", on: 1 }); f.mark_({ act: "set", tok: "T", slug: "de8_U5_A1_2026-12-11", ex: "2.1", on: 0 });
f.mark_({ act: "set", tok: "T", slug: "de8_U5_A1_2026-12-11", ex: "3.3", on: 1 });
const g = f.mark_({ act: "get", tok: "T", slug: "de8_U5_A1_2026-12-11" });
t(g.ok && g.ex.join() === "1.2,3.3", "get: " + JSON.stringify(g));
t(sheets["Пройдено"].rows.length === 4, "строка на упражнение, повтор — та же строка");
t(f.mark_({ act: "set", tok: "T", slug: "../x", ex: "1" }).err === "slug", "чужой адрес");
f.weeklyReport(); const m = mails[0];
t(m && /Feodor/.test(m.body) && /не пройдено/.test(m.body), "отчёт: Feodor с непройденными");
t(m && /Kirill/.test(m.body) && /отметок «пройдено» нет/.test(m.body), "отчёт: у Kirill нет отметок");
t(m && /--src "de8_U5_A1_2026-12-11:/.test(m.attachments[0].s) && !/de8_U5_A1_2026-12-11:[^"]*\b1\.2\b/.test(m.attachments[0].s), "файл .md: источники без пройденного 1.2");
f.turnDaily(); t(mails.length === 2 && /0.4 ГБ/.test(mails[1].subject), "TURN письмом");
console.log(`v22: ${ok} ✓, ${bad} ✗`); if (process.env.SHOW) console.log(m.body, "\n----\n", m.attachments[0].s);
process.exit(bad ? 1 : 0);
