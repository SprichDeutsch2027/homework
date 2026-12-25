/* Проверка произношения 🎤: ученик говорит слово или фразу, распознавание (Whisper) работает прямо в его браузере
   (pron-worker.js), запись никуда не уходит. Оценка по словам: зелёное — звучит верно, жёлтое — почти, красное — не узнано;
   подсказка, какой звук поправить (по буквам, которые не совпали). Чистая логика — WRPron.score (работает и в node: tools/pron_test.js).
   micBtn(текст, язык) — кнопка 🎤 рядом с 🔊. */
(function (root) {
  "use strict";
  const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const low = s => String(s || "").toLowerCase().replace(/’/g, "'");
  const norm = s => low(s).replace(/ß/g, "ss").replace(/[^\p{L}\p{N}]/gu, "");
  const fold = s => norm(s).replace(/ä/g, "a").replace(/ö/g, "o").replace(/ü/g, "u");
  function levM(a, b) {
    const m = a.length, n = b.length, d = Array.from({ length: m + 1 }, (_, i) => [i, ...Array(n).fill(0)]);
    for (let j = 1; j <= n; j++) d[0][j] = j;
    for (let i = 1; i <= m; i++) for (let j = 1; j <= n; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return d;
  }
  const sim = (a, b) => { if (b.includes("~")) { const [o, c] = b.split("~"); if (a.startsWith(o)) return 1; b = c }
    return !a.length && !b.length ? 1 : 1 - levM(a, b)[a.length][b.length] / Math.max(a.length, b.length) };

  /* числа, которые Whisper пишет цифрами, — словами */
  const NUM = {
    de: n => { const o = ["null", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn", "elf", "zwölf", "dreizehn", "vierzehn", "fünfzehn", "sechzehn", "siebzehn", "achtzehn", "neunzehn"], t = ["", "", "zwanzig", "dreißig", "vierzig", "fünfzig", "sechzig", "siebzig", "achtzig", "neunzig"];
      if (n < 20) return o[n]; if (n === 100) return "hundert"; return n % 10 ? (n % 10 === 1 ? "ein" : o[n % 10]) + "und" + t[n / 10 | 0] : t[n / 10] },
    en: n => { const o = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"], t = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"];
      if (n < 20) return o[n]; if (n === 100) return "onehundred"; return t[n / 10 | 0] + (n % 10 ? o[n % 10] : "") }
  };
  const ORD = {
    de: n => n === 1 ? "erst" : n === 3 ? "dritt" : n === 7 ? "siebt" : n === 8 ? "acht" : norm(NUM.de(n)) + (n < 20 ? "t" : "st"),
    en: n => { const x = { 1: "first", 2: "second", 3: "third", 5: "fifth", 8: "eighth", 9: "ninth", 12: "twelfth" };
      if (x[n]) return x[n]; if (n > 20 && n % 10 && x[n % 10]) return norm(NUM.en(n - n % 10)) + x[n % 10];
      const c = norm(NUM.en(n)); return c.endsWith("y") ? c.slice(0, -1) + "ieth" : c + "th" }
  };
  function hypWords(hyp, tl) {
    const out = [];
    String(hyp || "").replace(/(\d+)[:.](\d\d)\b/g, "$1 $2").replace(/\b([1-9]|1\d|2[0-4])([0-5]\d)\b/g, "$1 $2").split(/\s+/).forEach((w, i, all) => {
      const od = tl === "de" ? i < all.length - 1 && w.match(/^(\d+)\.$/) : w.match(/^(\d+)(st|nd|rd|th)\b/i);   // порядковые: 1. → erst…, 1st → first
      if (od && +od[1] <= 100 && NUM[tl]) { out.push(ORD[tl](+od[1]) + "~" + norm(NUM[tl](+od[1]))); return }
      if (/^\d+\.?$/.test(w) && +w.replace(".", "") <= 100 && NUM[tl]) w = w.replace(".", "");
      if (/^\d+$/.test(w) && +w <= 100 && NUM[tl]) { out.push(norm(NUM[tl](+w))); return }
      out.push(norm(w));
    });
    return out.filter(Boolean);
  }

  /* выравнивание слов эталона и услышанного: 1:1, слово = два услышанных (Wedness Day), два слова = одно услышанное */
  function align(T, H) {
    const n = T.length, m = H.length, S = Array.from({ length: n + 1 }, () => Array(m + 1).fill(-1)), B = Array.from({ length: n + 1 }, () => Array(m + 1).fill(null));
    S[0][0] = 0;
    const up = (i, j, v, b) => { if (v > S[i][j] + 1e-9) { S[i][j] = v; B[i][j] = b } };
    for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) {
      const s = S[i][j]; if (s < 0) continue;
      if (i < n) up(i + 1, j, s, [i, j, "dt"]);
      if (j < m) up(i, j + 1, s, [i, j, "dh"]);
      if (i < n && j < m) up(i + 1, j + 1, s + sim(T[i], H[j]), [i, j, "m"]);
      if (i < n && j + 1 < m) up(i + 1, j + 2, s + sim(T[i], H[j] + H[j + 1]) - .05, [i, j, "m2"]);
      if (i + 1 < n && j < m) up(i + 2, j + 1, s + 2 * sim(T[i] + T[i + 1], H[j]) - .1, [i, j, "t2"]);
    }
    const res = T.map(() => ({ h: "", s: 0 }));
    let i = n, j = m;
    while (i > 0 || j > 0) {
      const b = B[i][j]; if (!b) break;
      const [pi, pj, k] = b;
      if (k === "m") res[pi] = { h: H[pj], s: sim(T[pi], H[pj]) };
      else if (k === "m2") res[pi] = { h: H[pj] + H[pj + 1], s: sim(T[pi], H[pj] + H[pj + 1]) };
      else if (k === "t2") { const v = sim(T[pi] + T[pi + 1], H[pj]); res[pi] = { h: H[pj], s: v, part: 1 }; res[pi + 1] = { h: H[pj], s: v, part: 2 } }
      i = pi; j = pj;
    }
    return res;
  }

  /* подсказки по звукам: шаблон в слове эталона, задевающий несовпавшие буквы */
  const HINTS = {
    de: [
      [/ü/, { uk: "<b>ü</b> — скажи «і», а губи — трубочкою, як для «у»", ru: "<b>ü</b> — скажи «и», а губы — трубочкой, как для «у»" }],
      [/ö/, { uk: "<b>ö</b> — скажи «е», а губи округли, як для «о»", ru: "<b>ö</b> — скажи «э», а губы округли, как для «о»" }],
      [/ä/, { uk: "<b>ä</b> — відкрите «е», як у слові «це»", ru: "<b>ä</b> — открытое «э», как в слове «это»" }],
      [/äu|eu/, { uk: "<b>eu, äu</b> = «ой»", ru: "<b>eu, äu</b> = «ой»" }],
      [/ei|ai/, { uk: "<b>ei</b> = «ай»", ru: "<b>ei</b> = «ай»" }],
      [/ie/, { uk: "<b>ie</b> — довге «і»", ru: "<b>ie</b> — долгое «и»" }],
      [/sch/, { uk: "<b>sch</b> = «ш»", ru: "<b>sch</b> = «ш»" }],
      [/(?:^|[aou]|au)ch/, { uk: "<b>ch</b> після a, o, u — глибоке «х» у горлі (Bach)", ru: "<b>ch</b> после a, o, u — глубокое «х» в горле (Bach)" }, "ach"],
      [/ch/, { uk: "<b>ch</b> після i, e — м'яке «хь», як шипіння з усмішкою (ich)", ru: "<b>ch</b> после i, e — мягкое «хь», как шипение с улыбкой (ich)" }],
      [/^s[pt]/, { uk: "<b>sp, st</b> на початку слова = «шп», «шт»", ru: "<b>sp, st</b> в начале слова = «шп», «шт»" }],
      [/^s[aeiouäöü]/, { uk: "<b>s</b> перед голосною — дзвінке «з»", ru: "<b>s</b> перед гласной — звонкое «з»" }],
      [/z|tz/, { uk: "<b>z</b> = «ц»", ru: "<b>z</b> = «ц»" }],
      [/ß/, { uk: "<b>ß</b> = «с»", ru: "<b>ß</b> = «с»" }],
      [/w/, { uk: "<b>w</b> = «в»", ru: "<b>w</b> = «в»" }],
      [/v/, { uk: "<b>v</b> = «ф» (Vater)", ru: "<b>v</b> = «ф» (Vater)" }],
      [/j/, { uk: "<b>j</b> = «й»", ru: "<b>j</b> = «й»" }],
      [/[aeiouäöü]h/, { uk: "<b>h</b> після голосної не чути — голосна довга", ru: "<b>h</b> после гласной не слышно — гласная долгая" }],
      [/^h/, { uk: "<b>h</b> — легкий видих, не «г»", ru: "<b>h</b> — лёгкий выдох, не «х»" }],
      [/er$/, { uk: "<b>-er</b> у кінці ≈ коротке «а»", ru: "<b>-er</b> в конце ≈ короткое «а»" }],
      [/[bdg]$/, { uk: "<b>b, d, g</b> у кінці — глухо: п, т, к", ru: "<b>b, d, g</b> в конце — глухо: п, т, к" }],
      [/r/, { uk: "<b>r</b> — легке горлове «р», не розкочуй", ru: "<b>r</b> — лёгкое горловое «р», не раскатывай" }]
    ],
    en: [
      [/th/, { uk: "<b>th</b> — кінчик язика між зубами", ru: "<b>th</b> — кончик языка между зубами" }],
      [/^wh|w/, { uk: "<b>w</b> — губи трубочкою: «уа», не «в»", ru: "<b>w</b> — губы трубочкой: «уа», не «в»" }],
      [/v/, { uk: "<b>v</b> — верхні зуби на нижній губі", ru: "<b>v</b> — верхние зубы на нижней губе" }],
      [/ng$/, { uk: "<b>ng</b> — носовий звук, без «г» у кінці", ru: "<b>ng</b> — носовой звук, без «г» в конце" }],
      [/ee|ea|ie/, { uk: "<b>ee, ea</b> — довге «і»", ru: "<b>ee, ea</b> — долгое «и»" }],
      [/^h/, { uk: "<b>h</b> — легкий видих, не «г»", ru: "<b>h</b> — лёгкий выдох, не «х»" }],
      [/r/, { uk: "<b>r</b> — язик загнутий назад, не торкається піднебіння", ru: "<b>r</b> — язык загнут назад, не касается нёба" }],
      [/[^aeiou]a[^aeiouwyr]/, { uk: "<b>a</b> як у cat — широке «е», рот відкритий", ru: "<b>a</b> как в cat — широкое «э», рот открыт" }],
      [/[dgzvb]e?$/, { uk: "дзвінкий звук у кінці не оглушуй (d, g, z, v)", ru: "звонкий звук в конце не оглушай (d, g, z, v)" }],
      [/i/, { uk: "<b>i</b> — коротке, між «і» та «и»", ru: "<b>i</b> — короткое, между «и» и «ы»" }]
    ]
  };
  // какие буквы эталона услышаны иначе: выравнивание, где гласная↔согласная дороже (иначе Mittwoch/mitwasch выравнивается криво)
  const isV = c => /[aeiouyäöü]/.test(c);
  function badPos(t, h) {
    if (!h) return t.split("").map(() => true);
    const m = h.length, n = t.length, d = Array.from({ length: m + 1 }, (_, i) => [i, ...Array(n).fill(0)]);
    const sc = (x, y) => x === y ? 0 : isV(x) === isV(y) ? 1 : 1.6;
    for (let j = 1; j <= n; j++) d[0][j] = j;
    for (let i = 1; i <= m; i++) for (let j = 1; j <= n; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + sc(h[i - 1], t[j - 1]));
    const mark = Array(n).fill(false); let i = m, j = n;
    while (i > 0 || j > 0) {
      if (i > 0 && j > 0 && Math.abs(d[i][j] - d[i - 1][j - 1] - sc(h[i - 1], t[j - 1])) < 1e-9) { if (h[i - 1] !== t[j - 1]) mark[j - 1] = true; i--; j-- }
      else if (j > 0 && Math.abs(d[i][j] - d[i][j - 1] - 1) < 1e-9) { mark[j - 1] = true; j-- }
      else { mark[Math.min(j, n - 1)] = true; i-- }
    }
    return mark;
  }
  function hintFor(word, heard, tl, L) {
    const t = low(word).replace(/[^\p{L}]/gu, ""), h = low(heard).replace(/[^\p{L}]/gu, ""), bad = badPos(t, h), all = bad.every(Boolean);
    for (const [re, txt] of HINTS[tl] || []) {
      const g = new RegExp(re.source, "g"); let m;
      while ((m = g.exec(t))) {
        let a = m.index, b = m.index + m[0].length;
        if (re.source.startsWith("(?:^|[aou]|au)ch")) a = b - 2;   // ach: важны сами буквы ch
        if (!all && bad.slice(a, b).some(Boolean)) return txt[L] || txt.uk;
        if (m[0] === "") g.lastIndex++;
      }
    }
    if (all) for (const [re, txt] of HINTS[tl] || []) if (re.test(t)) return txt[L] || txt.uk;
    return "";
  }

  /* типичные ошибки носителя украинского/русского: эталон → «ошибочное» написание; Whisper сравнивает, на что запись похожа больше */
  const VARS = {
    de: [[/ü/g, "u", "ü"], [/ö/g, "o", "ö"], [/ä/g, "a", "ä"], [/(^|[^st])z/g, "$1s", "z|tz"], [/([ie])ch/g, "$1sch", "ch"], [/([aou])ch/g, "$1sch", "(?:^|[aou]|au)ch"]],
    en: [[/th/g, "s", "th", "-"], [/th/g, "t", "th", "-"], [/th/g, "z", "th", "+"], [/th/g, "d", "th", "+"], [/^wh?/g, "v", "^wh|w"], [/v/g, "w", "v"]]
  };
  // th звонкое (this, mother) → ошибки z/d; глухое (think, three) → s/t
  const thVoiced = w => /^(the|this|that|these|those|they|them|their|theirs|there|then|than|though|thus|themselves)$/.test(w) || /[aeiou]th(er|e|ing)?s?$/.test(w) && !/(teeth|tooth|both|death|earth|month|mouth|truth|youth|path|bath|health|wealth|math)$/.test(w);
  const hintTxt = (tl, src, L) => { const h = (HINTS[tl] || []).find(([re]) => re.source === src); return h ? h[1][L] || h[1].uk : "" };
  function variants(target, tl) {
    const chunks = String(target).trim().split(/\s+/).filter(Boolean), out = [];
    chunks.forEach((c, k) => (VARS[tl] || []).forEach(([re, to, h, vc]) => {
      const lw = c.toLowerCase(), v = lw.replace(re, to); if (v === lw) return;
      if (vc && (vc === "+") !== thVoiced(lw.replace(/[^\p{L}]/gu, ""))) return;
      out.push({ k, w: c[0] !== lw[0] ? v[0].toUpperCase() + v.slice(1) : v, h });
    }));
    return out.slice(0, 10);
  }

  /* оценка: target — эталон, hyp — что услышал Whisper, res = {tot: log-вероятность каждого куска эталона, vt: разница «ошибка − эталон» для variants()} */
  const TH = { g: -2, y: -6, sy: .7, vr: -1, vy: -3 };
  function score(target, hyp, res, tl, L) {
    res = res || {};
    const chunks = String(target).trim().split(/\s+/).filter(Boolean);
    const idx = [], T = [];
    chunks.forEach((c, k) => { const n = norm(c); if (n) { idx.push(k); T.push(n) } });
    const H = hypWords(hyp, tl), al = align(T, H), vs = variants(target, tl);
    const words = chunks.map(c => ({ w: c, st: "" }));
    let pts = 0; const hints = [];
    T.forEach((t, k) => {
      const a = al[k], ck = idx[k], lp = res.tot ? res.tot[ck] : -99, ex = a.s >= .999;
      let st = ex || lp >= TH.g ? "g" : (lp >= TH.y || a.s >= TH.sy) ? "y" : "r", hint = "";
      vs.forEach((v, i) => {
        if (v.k !== ck || !res.vt || res.vt[i] == null) return;
        const d = res.vt[i];
        if (d >= TH.vr || (d >= TH.vy && a.h && sim(a.h, norm(v.w)) >= .5 && sim(a.h, norm(v.w)) > a.s + .1)) { st = "r"; hint = hint || hintTxt(tl, v.h, L) }
        else if (d >= TH.vy) { if (st === "g") st = "y"; hint = hint || hintTxt(tl, v.h, L) }
      });
      words[ck] = Object.assign(words[ck], { st, h: a.h, lp, s: +a.s.toFixed(2) });
      pts += st === "g" ? 1 : st === "y" ? .5 : 0;
      if (st !== "g") { const x = hint || hintFor(chunks[ck], a.h.split("~")[0], tl, L); if (x && !hints.includes(x)) hints.push(x) }
    });
    const pct = T.length ? Math.round(100 * pts / T.length) : 0;
    return { words, pct, hints: hints.slice(0, 2), heard: String(hyp || "").trim(), empty: !H.length };
  }

  const API = { score, variants, norm, hypWords, align, hintFor, TH };
  if (typeof module !== "undefined" && module.exports) module.exports = API;
  root.WRPron = API;
  if (typeof document === "undefined") return;

  /* ---------- интерфейс ---------- */
  const UIX = {
    uk: { say: "Скажи вголос", talk: "Говори…", load: "Завантаження розпізнавання (один раз)", check: "Перевіряю…", heard: "Почуто", noMic: "Немає доступу до мікрофона", noSpeech: "Не чути — спробуй ще", unsup: "У цьому браузері не працює — спробуй Chrome або Safari", great: "Чудово!", good: "Майже!", more: "Ще раз", me: "Я", priv: "Запис не виходить з твого пристрою", err: "Не вдалося — спробуй ще" },
    ru: { say: "Скажи вслух", talk: "Говори…", load: "Загрузка распознавания (один раз)", check: "Проверяю…", heard: "Услышано", noMic: "Нет доступа к микрофону", noSpeech: "Не слышно — попробуй ещё", unsup: "В этом браузере не работает — попробуй Chrome или Safari", great: "Отлично!", good: "Почти!", more: "Ещё раз", me: "Я", priv: "Запись не покидает твоё устройство", err: "Не получилось — попробуй ещё" }
  };
  const lang = () => { try { return L === "ru" ? "ru" : "uk" } catch (e) { return "uk" } };
  const tx = () => UIX[lang()];
  const curTL = () => { try { return TL } catch (e) { return "de" } };
  const can = !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia && window.WebAssembly && window.Worker && (window.AudioContext || window.webkitAudioContext));
  root.micBtn = (t, tl) => can && !window.SD_NOMIC && t ? `<button class="pmic" data-mic="${esc(String(t).replace(/<[^>]+>/g, ""))}" data-ml="${tl || curTL()}" title="🎤">🎤</button>` : "";

  let W = null, wid = 0, ready = false, prog = null; const wait = {};
  function worker() {
    if (W) return W;
    try { W = new Worker("pron-worker.js?v=1", { type: "module" }) } catch (e) { W = null; return null }
    W.onmessage = ({ data }) => {
      if (data.type === "progress") { prog = data; if (S.onprog) S.onprog() }
      else if (data.type === "ready") { ready = true; if (S.onprog) S.onprog() }
      else if (data.type === "res" && wait[data.id]) { wait[data.id](data); delete wait[data.id] }
      else if (data.type === "error") { for (const k in wait) { wait[k]({ err: data.msg }); delete wait[k] } W = null }
    };
    W.onerror = () => { for (const k in wait) { wait[k]({ err: "worker" }); delete wait[k] } W = null };
    W.postMessage({ type: "load" });
    return W;
  }

  API.preload = () => !!worker(); API.ready = () => ready;
  const S = { el: null, rec: null, buf: null, sr: 16000, onprog: null };
  function sheet(text, tl) {
    close();
    const el = document.createElement("div"); el.className = "prs";
    el.innerHTML = `<div class="prc"><button class="prx" aria-label="✕">✕</button>
      <div class="prt" lang="${tl}">${esc(text)}</div><div class="prw"></div>
      <div class="prb"><button class="prmic">🎤</button></div><div class="prst mute"></div>
      <div class="prr"></div><div class="prp mute"><small>🔒 ${tx().priv}</small></div></div>`;
    document.body.appendChild(el); S.el = el; S.text = text; S.tl = tl;
    el.addEventListener("click", e => {
      if (e.target === el || e.target.closest(".prx")) { close(); return }
      if (e.target.closest(".prmic")) { S.rec ? stopRec() : start(); return }
      if (e.target.closest(".prme")) { playMe(); return }
      if (e.target.closest(".prsay")) { sample(); return }
    });
    requestAnimationFrame(() => el.classList.add("on"));
  }
  function close() { stopRec(true); if (S.el) S.el.remove(); S.el = null; S.onprog = null }
  const status = h => { if (S.el) S.el.querySelector(".prst").innerHTML = h || "" };
  function sample() { try { if (window.say && S.tl === curTL()) { say(S.text); return } } catch (e) { }
    if (window.voPlay && voPlay(S.text, S.tl, "f", 1, null, () => { })) return;
    try { const u = new SpeechSynthesisUtterance(S.text); u.lang = S.tl === "en" ? "en-US" : "de-DE"; speechSynthesis.speak(u) } catch (e) { } }

  async function start() {
    if (!S.el) return;
    if (window.shush) shush();
    S.el.querySelector(".prr").innerHTML = ""; S.el.querySelector(".prt").innerHTML = esc(S.text);
    if (!worker()) { status(tx().unsup); return }
    let stream;
    try { stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: false, autoGainControl: true, channelCount: 1 } }) }
    catch (e) { status(tx().noMic); return }
    const AC = window.AudioContext || window.webkitAudioContext, ac = new AC();
    if (ac.state === "suspended") try { await ac.resume() } catch (e) { }
    const src = ac.createMediaStreamSource(stream), pr = ac.createScriptProcessor(4096, 1, 1), mute = ac.createGain(); mute.gain.value = 0;
    const r = { ac, stream, src, pr, mute, parts: [], t0: performance.now(), floor: 0, nf: 0, sp: false, lastLoud: 0,
      max: Math.min(10, Math.max(3, 1.5 + .12 * S.text.length)) * 1000 };
    S.rec = r;
    pr.onaudioprocess = e => {
      if (S.rec !== r) return;
      const x = e.inputBuffer.getChannelData(0); r.parts.push(new Float32Array(x));
      let s = 0; for (let i = 0; i < x.length; i++) s += x[i] * x[i]; const rms = Math.sqrt(s / x.length), now = performance.now() - r.t0;
      if (now < 300) { r.floor = (r.floor * r.nf + rms) / (++r.nf); return }
      const th = Math.max(.015, r.floor * 3);
      if (rms > th) { r.sp = true; r.lastLoud = now }
      S.el && S.el.querySelector(".prmic").style.setProperty("--lv", Math.min(1, rms * 12).toFixed(2));
      if ((r.sp && now - r.lastLoud > 900) || now > r.max || (!r.sp && now > 5000)) stopRec();
    };
    src.connect(pr); pr.connect(mute); mute.connect(ac.destination);
    S.el.classList.add("rec"); status(`<b>${tx().talk}</b>`);
  }
  async function stopRec(cancel) {
    const r = S.rec; if (!r) return; S.rec = null;
    try { r.pr.disconnect(); r.src.disconnect(); r.mute.disconnect() } catch (e) { }
    r.stream.getTracks().forEach(t => t.stop());
    if (S.el) S.el.classList.remove("rec");
    const sr = r.ac.sampleRate; try { r.ac.close() } catch (e) { }
    if (cancel || !S.el) return;
    if (!r.sp) { status(tx().noSpeech); return }
    let n = 0; r.parts.forEach(p => n += p.length);
    const all = new Float32Array(n); let o = 0; r.parts.forEach(p => { all.set(p, o); o += p.length });
    const audio = trim(await resample(all, sr));
    S.buf = audio;
    status(`<span class="prspin"></span> ${tx().check}`);
    S.onprog = () => { if (!ready && prog && prog.total) status(`<span class="prspin"></span> ${tx().load}: ${Math.round(100 * prog.loaded / prog.total)}% · ${Math.round(prog.total / 1048576)} MB`) ; else if (ready) status(`<span class="prspin"></span> ${tx().check}`) };
    S.onprog();
    const chunks = S.text.trim().split(/\s+/), id = ++wid, text = S.text, tl = S.tl, vars = variants(text, tl).map(v => [v.k, v.w]);
    const t0 = performance.now();
    const res = await new Promise(ok => { wait[id] = ok; const w = worker(); if (!w) ok({ err: "worker" }); else w.postMessage({ type: "run", id, audio, lang: tl, chunks, vars }) });
    if (!S.el || S.text !== text) return;
    S.onprog = null; API.last = { ms: Math.round(performance.now() - t0), parts: res.ms, ready, hyp: res.hyp, tot: res.tot, vt: res.vt };
    if (res.err) { status(tx().err); console.warn("pron:", res.err); return }
    show(score(text, res.hyp, res, tl, lang()));
  }
  async function resample(x, sr) {
    if (sr === 16000) return x;
    const OAC = window.OfflineAudioContext || window.webkitOfflineAudioContext;
    const len = Math.ceil(x.length * 16000 / sr), oc = new OAC(1, len, 16000), b = oc.createBuffer(1, x.length, sr);
    b.getChannelData(0).set(x); const s = oc.createBufferSource(); s.buffer = b; s.connect(oc.destination); s.start();
    return (await oc.startRendering()).getChannelData(0).slice();
  }
  function trim(x) {
    const f = 320, e = []; for (let i = 0; i < x.length; i += f) { let s = 0; for (let k = i; k < Math.min(x.length, i + f); k++) s += x[k] * x[k]; e.push(Math.sqrt(s / f)) }
    const mx = Math.max(...e, 1e-6), th = mx * .08; let a = e.findIndex(v => v > th), b = e.length - 1 - [...e].reverse().findIndex(v => v > th);
    if (a < 0) return x; a = Math.max(0, a - 10); b = Math.min(e.length, b + 12);
    const y = x.slice(a * f, b * f); let pk = 0; for (const v of y) pk = Math.max(pk, Math.abs(v));
    if (pk > 0 && pk < .5) { const g = .7 / pk; for (let i = 0; i < y.length; i++) y[i] *= g }
    return y;
  }
  function playMe() {
    if (!S.buf) return;
    const AC = window.AudioContext || window.webkitAudioContext, ac = new AC(), b = ac.createBuffer(1, S.buf.length, 16000);
    b.getChannelData(0).set(S.buf); const s = ac.createBufferSource(); s.buffer = b; s.connect(ac.destination); s.onended = () => ac.close(); s.start();
  }
  function show(r) {
    if (!S.el) return;
    status("");
    S.el.querySelector(".prt").innerHTML = r.words.map(w => w.st ? `<span class="pw ${w.st}">${esc(w.w)}</span>` : esc(w.w)).join(" ");
    const T = tx(), v = r.empty ? T.noSpeech : r.pct >= 85 ? T.great : r.pct >= 50 ? T.good : T.more;
    S.el.querySelector(".prr").innerHTML = `<div class="prsc"><div class="prbar"><i style="--p:${r.pct}%"></i></div><b>${r.pct}%</b> <span>${v}</span></div>
      ${r.hints.map(h => `<div class="prh">💡 ${h}</div>`).join("")}
      ${r.heard ? `<div class="mute prhd"><small>${T.heard}: «${esc(r.heard)}»</small></div>` : ""}
      <div class="row prbtn"><button class="prme">▶ ${T.me}</button><button class="prsay">🔊</button></div>`;
    S.el.querySelector(".prmic").textContent = "🎤";
    if (window.WRPronHook) try { window.WRPronHook(S.text, S.tl, r) } catch (e) { }
  }
  document.addEventListener("click", e => {
    const b = e.target.closest("[data-mic]"); if (!b) return;
    e.preventDefault(); e.stopPropagation();
    sheet(b.dataset.mic, b.dataset.ml || curTL()); start();
  }, true);
  document.addEventListener("keydown", e => { if (e.key === "Escape" && S.el) close() });
})(typeof window !== "undefined" ? window : globalThis);
