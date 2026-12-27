/* 🏮 «Вжито» (27.12.2026): всё, что ученик сам написал или сказал в любой игре, зажигает фонари слов (prod.js).
   window.SdUsed: init({S, tl, save}) · add(предложение, {k: ключ слова, own: свой текст, voice}) → [ключи] · voice() — только что услышан голос.
   Голос узнаём сами: распознавание речи обёрнуто, любой ответ микрофона за последние 4 с считается сказанным вслух.
   own — что ученик произвёл сам: в нём засчитываем все знакомые слова («Ich hole das Paket ab» работает и на abholen, и на das Paket). Вписал одно слово в готовое предложение — засчитано только оно (k). */
(function (root) {
  "use strict";
  let C = null, VT = 0, IX = null, IK = ""; const SR0 = root.SpeechRecognition || root.webkitSpeechRecognition;
  if (SR0 && !root.SdSRw) { const W = function () { const r = new SR0(); r.addEventListener("result", () => { VT = Date.now() }); return r }; W.prototype = SR0.prototype; root.SdSRw = 1; try { root.SpeechRecognition = W } catch (e) { } try { root.webkitSpeechRecognition = W } catch (e) { } }
  const voice = () => Date.now() - VT < 4000, core = w => String(w).replace(/\s*\(.*?\)/g, "").replace(/^(der|die|das|ein|eine|sich|to|the|an?)\s+/i, "").trim();
  const DN = ["", "e", "en", "n", "s", "es", "er", "ern"], DV = ["", "e", "en", "n", "t", "et", "st", "est", "te", "ten", "test", "tet", "ete", "eten", "es", "er", "em"], EV = ["", "s", "es", "ed", "d", "ing"];
  /* совпадает ли слово предложения t (first — стоит первым) со словарным c; c — без артикля, в исходном регистре */
  function same(t, c, tl, first) {
    const T = t.toLowerCase(), k = c.toLowerCase(); if (T === k) return tl !== "de" || first || /^\p{Lu}/u.test(c) === /^\p{Lu}/u.test(t); if (k.length < 4) return k.length === 3 && tl === "de" && !/^\p{Lu}/u.test(c) && T.startsWith(k) && ["e", "en", "er", "es", "em"].includes(T.slice(3));
    if (tl === "en") { const s = k.endsWith("e") ? k.slice(0, -1) : k, y = k.endsWith("y") ? k.slice(0, -1) : ""; return T.startsWith(k) && (EV.includes(T.slice(k.length)) || [k.slice(-1) + "ed", k.slice(-1) + "ing"].includes(T.slice(k.length))) || k.endsWith("e") && (T === s + "ing" || T === s + "ed") || y && (T === y + "ies" || T === y + "ied") }
    const N = /^\p{Lu}/u.test(c); if (N) return /^\p{Lu}/u.test(t) && T.startsWith(k.replace(/e$/, "")) && DN.includes(T.slice(k.length)) && T.length >= k.length || N && /^\p{Lu}/u.test(t) && k.endsWith("e") && T === k + "n";
    if (/^\p{Lu}/u.test(t) && !first) return false; const s = /en$/.test(k) ? k.slice(0, -2) : /n$/.test(k) ? k.slice(0, -1) : /e$/.test(k) ? k.slice(0, -1) : k; if (s.length < 3) return false; if (T.startsWith(s) && DV.includes(T.slice(s.length))) return true; return T.startsWith("ge") && T.slice(2).startsWith(s) && ["t", "et", "en"].includes(T.slice(2 + s.length)) }
  /* отделяемая приставка: «Ich hole dich ab» → abholen */
  const PRE = /^(zurück|herunter|runter|vorbei|statt|teil|fest|nach|hin|her|los|weg|auf|aus|ein|mit|vor|bei|ab|an|zu)(\p{Ll}{4,}n)$/u, split = (c, T) => { const m = PRE.exec(c); return !!m && T.slice(1).some(t => t.toLowerCase() === m[1]) && T.some((t, i) => same(t, m[2], "de", !i)) };
  const SM = new Set("sich mich dich uns euch mir dir der die das den dem des ein eine einen einem einer jemand jemanden jemandem etwas to the a an be your yourself someone something".split(" "));
  const toks = s => String(s).match(/[\p{L}]+(?:['’-]\p{L}+)*/gu) || [];
  function index() { const W = C.S().w, id = C.tl() + Object.keys(W).length; if (IX && IK === id) return IX; IK = id; IX = Object.keys(W).filter(k => W[k] && W[k].b > 0).map(k => { const w = C.word ? C.word(k) || k : k, c = core(w); return { k, c, p: toks(c) } }).filter(x => x.p.length); return IX }
  function scan(s) { const T = toks(s), tl = C.tl(), out = []; if (!T.length) return out; for (const x of index()) { if (x.p.length === 1) { if (x.c.length > 2 && (T.some((t, i) => same(t, x.c, tl, !i)) || tl === "de" && split(x.c, T))) out.push(x.k) } else { const P = x.p.filter(w => w.length > 3 && !SM.has(w.toLowerCase())); if (P.length && (P.length > 1 || x.p.length < 4) && P.every(w => T.some((t, i) => same(t, w, tl, !i)))) out.push(x.k) } if (out.length > 11) break } return out }
  /* есть ли в предложении это слово в любой форме (без придирок к большой букве) */
  function has(s, w) { const tl = C.tl(), T = toks(s), c = core(w), p = toks(c).filter(x => !SM.has(x.toLowerCase())), U = x => x[0].toUpperCase() + x.slice(1), one = x => T.some((t, i) => same(t, x, tl, !i) || same(U(t), x, tl, 1) || same(t.toLowerCase(), x, tl, 1)); if (!p.length) return s.toLowerCase().includes(c.toLowerCase()); if (p.length === 1) return one(p[0]) || tl === "de" && split(p[0], T); const P = p.filter(x => x.length > 3); return (P.length ? P : p).every(one) }
  const ctx = s => String(s).toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();
  function add(s, o) { if (!C || !s || !root.SdProd) return []; o = o || {}; const W = C.S().w, v = o.voice === undefined ? voice() : !!o.voice, now = Date.now(), own = o.own === undefined ? o.k ? "" : s : o.own, K = new Set(own ? scan(own) : []); if (o.k) { let k = o.k; if (!W[k]) { const q = core(k).toLowerCase(), z = index().find(y => y.c.toLowerCase() === q); k = z ? z.k : "" } if (k) K.add(k) } const up = []; for (const k of K) { const r = W[k]; if (!r) continue; const a = root.SdProd.lamps(r), b = root.SdProd.add(r, { now, ctx: ctx(s), voice: v }); r.t = now; if (b > a) up.push(k) } if (K.size && C.save) C.save(); return up }
  /* сбой учёта не должен останавливать игру */
  const safe = (s, o) => { try { return add(s, o) } catch (e) { console.warn("used:", e && e.message); return [] } };
  root.SdUsed = { init: c => { C = c; IX = null }, add: safe, voice, has, ctx, _: { same, scan, core } };
  if (typeof module !== "undefined" && module.exports) module.exports = root.SdUsed;
})(typeof window !== "undefined" ? window : globalThis);
