// Sprich-Kern · экзамен разборщика: сравнивает разбор предложения с 995 эталонами (tools/sx/sx_<de|en>.json, поле ch).
//   node tools/kern/exam.js rules        — нынешний разбор по правилам из sx.js (sxRules)
//   node tools/kern/exam.js kern         — свой разборщик (tools/kern/run.js → parse.js) + темы Грамматики (kerngr.js)
//   ключи: --tl de|en  --part dev|test|all (по умолчанию all; эталоны делятся пополам по хешу предложения:
//          dev — на нём настраиваем правила, test — отложенная половина, на неё не смотрим)  --bad N — показать N ошибок  --json файл
// Сравнение — по буквам (без пробелов), поэтому не зависит от токенизации:
//   «роль слова» — у каждого слова (не знак препинания) роль его блока, с пометкой придаточного (c); считаем и без c;
//   «блоки» — блок совпал, если совпали границы и роль (знаки препинания не считаются); F1 по блокам;
//   «предложение целиком» — все блоки совпали.
const fs = require("fs"), path = require("path"), R = path.join(__dirname, "..", "..");
const args = process.argv.slice(2), opt = k => { const i = args.indexOf("--" + k); return i >= 0 ? args[i + 1] : null };
const WHO = args[0] || "rules", TLS = opt("tl") ? [opt("tl")] : ["de", "en"], PART = opt("part") || "all", NBAD = +(opt("bad") || 0);
const trH = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0 } return h };
const part = s => trH(s) % 2 ? "test" : "dev";

function load(tl) { return JSON.parse(fs.readFileSync(path.join(R, "tools/sx/sx_" + tl + ".json"), "utf8")).filter(x => x.ch && !x.skip && (PART === "all" || part(x.s) === PART)) }

/* блоки → разметка по буквам: [{a, b, r, c}] — a..b в строке без пробелов */
function spans(s, ch) {
  const z = s.replace(/\s+/g, ""); let at = 0; const out = [];
  for (const c of ch) { const t = String(c.t || "").replace(/\s+/g, ""); if (!t) continue;
    const i = z.indexOf(t, at); if (i < 0) return null; out.push({ a: i, b: i + t.length, r: c.r, c: c.c ? 1 : 0 }); at = i + t.length }
  return out;
}
const WORD = /[A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ0-9]+(?:['’-][A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ0-9]+)*/g;
function words(s) { const z = s.replace(/\s+/g, ""), out = []; let m; WORD.lastIndex = 0;
  // слова — по исходной строке, позиция — в строке без пробелов
  let k = 0; const map = []; for (let i = 0; i < s.length; i++) if (!/\s/.test(s[i])) map[i] = k++;
  while ((m = WORD.exec(s))) out.push({ w: m[0], a: map[m.index] }); return out }
const roleAt = (sp, a) => { for (const x of sp) if (a >= x.a && a < x.b) return x; return null };

async function main() {
  let parse;
  if (WHO === "rules") parse = await rulesParser();
  else { const kp = require(path.join(__dirname, "run.js")).parser(), G = require(path.join(R, "kerngr.js")), env = require(path.join(__dirname, "gr_cands.js")).env();
    parse = async (s, tl) => { const a = await kp(s, tl); if (a && a.p) a.gr = (await G.topics(a, tl, env)).gr; return a } }
  const tot = {};
  for (const tl of TLS) {
    const S = load(tl), st = { g1: 0, gp: 0, gg: 0, gm: 0, n: 0, w: 0, wr: 0, wrc: 0, gb: 0, pb: 0, mb: 0, full: 0, err: 0, lv: {}, conf: {}, bad: [] };
    for (const x of S) {
      let p = null; try { p = await parse(x.s, tl) } catch (e) { p = null }
      const g = spans(x.s, x.ch), q = p && p.ch ? spans(x.s, p.ch) : null;
      const lv = x.lv || "?", L = st.lv[lv] || (st.lv[lv] = { n: 0, w: 0, wr: 0, gb: 0, pb: 0, mb: 0, full: 0 });
      st.n++; L.n++;
      const W = words(x.s);
      const G = g.filter(b => b.r !== "P"), Q = (q || []).filter(b => b.r !== "P");
      st.gb += G.length; L.gb += G.length; st.pb += Q.length; L.pb += Q.length;
      if (p && p.gr && x.gr) { const G = new Set(x.gr); st.gp += p.gr.length; st.gg += x.gr.length; st.gm += p.gr.filter(g => G.has(g)).length; if (p.gr[0] === x.gr[0]) st.g1++ }
      if (!q) { st.err++; st.w += W.length; L.w += W.length; continue }
      let ok = 0, okc = 0;
      for (const w of W) { const a = roleAt(g, w.a), b = roleAt(q, w.a); if (!a) continue;
        if (b && a.r === b.r) ok++; if (b && a.r === b.r && a.c === b.c) okc++;
        const k = a.r + ">" + (b ? b.r : "-"); st.conf[k] = (st.conf[k] || 0) + 1 }
      st.w += W.length; L.w += W.length; st.wr += ok; L.wr += ok; st.wrc += okc;
      const key = b => b.a + ":" + b.b + ":" + b.r, GK = new Set(G.map(key));
      const m = Q.filter(b => GK.has(key(b))).length; st.mb += m; L.mb += m;
      if (m === G.length && Q.length === G.length) { st.full++; L.full++ }
      else if (st.bad.length < 400) st.bad.push({ s: x.s, lv, g: x.ch.filter(c => c.r !== "P").map(c => c.t + "/" + c.r + (c.c ? "'" : "")).join(" · "), p: (p.ch || []).filter(c => c.r !== "P").map(c => c.t + "/" + c.r + (c.c ? "'" : "")).join(" · ") });
    }
    const pc = (a, b) => b ? (100 * a / b).toFixed(1) : "—", f1 = (m, g, p) => g + p ? (200 * m / (g + p)).toFixed(1) : "—";
    console.log(`\n${WHO} · ${tl.toUpperCase()} · ${PART}: ${st.n} предложений${st.err ? `, без разбора ${st.err}` : ""}`);
    console.log(`  роль слова: ${pc(st.wr, st.w)} %  (с пометкой придаточного ${pc(st.wrc, st.w)} %)`);
    console.log(`  блоки (границы + роль), F1: ${f1(st.mb, st.gb, st.pb)} %   точность ${pc(st.mb, st.pb)} / полнота ${pc(st.mb, st.gb)}`);
    console.log(`  предложение целиком верно: ${pc(st.full, st.n)} %`);
    if (st.gp) console.log(`  темы Грамматики: F1 ${f1(st.gm, st.gg, st.gp)} % (точность ${pc(st.gm, st.gp)} / полнота ${pc(st.gm, st.gg)}), главная тема совпала ${pc(st.g1, st.n)} %`);
    const AB = ["A1", "A2", "B1"].map(k => st.lv[k]).filter(Boolean), sum = f => AB.reduce((a, L) => a + L[f], 0);
    console.log(`  A1–B1: роль слова ${pc(sum("wr"), sum("w"))} %, блоки F1 ${f1(sum("mb"), sum("gb"), sum("pb"))} %, целиком ${pc(sum("full"), sum("n"))} %`);
    for (const [k, L] of Object.entries(st.lv).sort()) console.log(`    ${k}: ${L.n} — роль ${pc(L.wr, L.w)} %, блоки ${f1(L.mb, L.gb, L.pb)} %, целиком ${pc(L.full, L.n)} %`);
    const conf = Object.entries(st.conf).filter(([k]) => k[0] !== k[2]).sort((a, b) => b[1] - a[1]).slice(0, 12);
    console.log("  частые путаницы (эталон>наш): " + conf.map(([k, v]) => k + " " + v).join(", "));
    for (const b of st.bad.slice(0, NBAD)) console.log(`  ✗ [${b.lv}] ${b.s}\n      эталон: ${b.g}\n      наш:    ${b.p}`);
    tot[tl] = { n: st.n, role: +pc(st.wr, st.w), rolec: +pc(st.wrc, st.w), blocks: +f1(st.mb, st.gb, st.pb), full: +pc(st.full, st.n),
      gram: st.gp ? +f1(st.gm, st.gg, st.gp) : null, ab: { role: +pc(sum("wr"), sum("w")), blocks: +f1(sum("mb"), sum("gb"), sum("pb")), full: +pc(sum("full"), sum("n")) } };
  }
  if (opt("json")) fs.writeFileSync(opt("json"), JSON.stringify(tot, null, 1));
}

/* код из sx.js (между «разбор по правилам» и «объяснения»): sxRules, kernFacts */
function sxCode(name, X) {
  const sx = fs.readFileSync(path.join(R, "sx.js"), "utf8"), a = sx.indexOf("/* ---------- разбор по правилам"), b = sx.indexOf("/* объяснения по найденным");
  return new Function("X", "BASE", "document", "window", sx.slice(a, b) + "\nreturn " + name + ";")(X || {}, "/homework/", null, {});
}
/* нынешний разбор по правилам: код sxRules берём прямо из sx.js, перевод слов — trLook из site.js со словарём с диска */
async function rulesParser() {
  const fetch = async u => { const p = path.join(R, u.replace(/^\/homework\//, "")); return fs.existsSync(p) ? { ok: true, json: async () => JSON.parse(fs.readFileSync(p, "utf8")) } : { ok: false } };
  const site = fs.readFileSync(path.join(R, "site.js"), "utf8"), trCode = site.slice(site.indexOf("/*TR{"), site.indexOf("/*}TR*/"));
  const trLook = new Function("BASE", "fetch", trCode + "\nreturn trLook;")("/homework/", fetch);
  const sx = fs.readFileSync(path.join(R, "sx.js"), "utf8"), a = sx.indexOf("/* ---------- разбор по правилам"), b = sx.indexOf("/* объяснения по найденным");
  return new Function("X", sx.slice(a, b) + "\nreturn sxRules;")({ trLook });
}
if (require.main === module) main();
module.exports = { spans, words, part };
