/* Sprich-Kern · свой разборщик предложений DE/EN (шаг 3 плана «свой языковой движок»; HANDOFF, раздел 28).
   Маленькая нейросеть (BiLSTM 2×128 + biaffine), обученная нами на Universal Dependencies (tools/kern/train.py):
   для каждого слова — часть речи (UPOS), тег (STTS для немецкого, PTB для английского), главное слово и тип связи (nsubj, obj, aux, compound:prt…).
   Веса — words/data/kern/<de|en>/model.bin (8 бит, tools/kern/export.py) + meta.json (словарь, метки). Считается в браузере, без библиотек.
   В браузере — window.sdParse, в Node — require("./parse.js").
     sdParse.tokenize(s, tl)          → токены [{t, a, b, w: [слова UD]}] (zum → zu dem, don't → do n't)
     await sdParse.parse(s, tl, load) → {tl, toks, w: [{i, f, tok, up, xp, h, rel, p, ft}]}   i с 1; h — номер главного слова (0 — корень); p — уверенность в h;
                                        ft — признаки слова (шаг 4): {Case, Number, Gender, Person, Tense, Mood, VerbForm, Degree} как в UD
     sdParse.fields(разбор)           → блоки курса [{t, r, c}] — роли как в words/data/sx (K W S V E O T C M L N B X P), c: 1 — придаточное
     await sdParse.analyze(s, tl, load) → {s, ch, p} — разбор + блоки («Lena: …» — имя говорящего отдельно)
     load(tl, имя) → Promise<ArrayBuffer | object> — загрузчик файлов (в браузере по умолчанию fetch от BASE).
   Экзамен — node tools/kern/exam.js kern (995 эталонов words/data/sx), UD — node tools/kern/ud_eval.js. */
(function (root) {
  "use strict";
  const P = {};
  /* ---------- хеш и признаки слова — как в train.py ---------- */
  const fnv = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0 } return h };
  const PUN = new Set(".,;:!?…–—-\"'„“”«»()[]/");
  function affixes(w, HB) {
    w = w.toLowerCase(); const n = [...w].length, ch = [...w], out = n <= 3 ? ["w:" + w] : [];
    for (const k of [1, 2, 3]) if (n > k) out.push("<" + ch.slice(0, k).join(""));
    for (const k of [1, 2, 3, 4]) if (n > k) out.push(ch.slice(n - k).join("") + ">");
    if (!out.length) out.push("w:" + w);
    return out.map(x => fnv(x) % HB);
  }
  const isUp = c => c !== c.toLowerCase() && c === c.toUpperCase();
  function shape(w, i) {
    let s = 0; const c0 = w[0] || "";
    if (isUp(c0)) s |= 1;
    if ([...w].length > 1 && w === w.toUpperCase() && w !== w.toLowerCase()) s |= 2;
    if (/\d/.test(w)) s |= 4;
    if ([...w].every(c => PUN.has(c))) s |= 8;
    if (i === 1) s |= 16;
    return s;
  }
  /* ---------- токены ---------- */
  const DE_MWT = { im: "in dem", am: "an dem", zum: "zu dem", zur: "zu der", vom: "von dem", beim: "bei dem", ins: "in das", "fürs": "für das", ans: "an das",
    "übers": "über das", aufs: "auf das", ums: "um das", unterm: "unter dem", durchs: "durch das", vorm: "vor dem", unters: "unter das", hinters: "hinter das", vors: "vor das", hinterm: "hinter dem", "überm": "über dem" };
  const ABBR = /^(z\.\s?B\.|d\.\s?h\.|u\.\s?a\.|usw\.|bzw\.|ca\.|Dr\.|Fr\.|Hr\.|Nr\.|Str\.|St\.|Mr\.|Mrs\.|Ms\.|etc\.|e\.g\.|i\.e\.|vs\.|a\.m\.|p\.m\.|U\.S\.)/;
  const TOK = /\.{2,}|-{2,}|\*{2,}|[\w-]+\.(?:com|de|org|net|at|ch)\b|\d+(?:[.,:]\d+)*(?:-?[A-Za-zÄÖÜäöüß]+)?|[A-Za-zÀ-ÖØ-öø-ÿĀ-ž]+(?:[-'’][A-Za-zÀ-ÖØ-öø-ÿĀ-ž]+)*(?:\.(?!\.))?|\S/gu;
  P.tokenize = function (s, tl) {
    const out = []; let m; TOK.lastIndex = 0;
    while ((m = TOK.exec(s))) {
      let t = m[0], a = m.index;
      const ab = ABBR.exec(s.slice(a));
      if (ab && ab.index === 0 && ab[0].length >= t.length) { t = ab[0]; TOK.lastIndex = a + t.length; out.push({ t, a, b: a + t.length, w: [t] }); continue }
      if (/[^.]/.test(t) && t.length > 1 && t.endsWith(".") && !/^[A-Z]\.$/.test(t) || /^[A-Z]\.$/.test(t) && !/^\s+[A-Z]/.test(s.slice(a + 2))) {   // точка — отдельно, кроме сокращений и инициалов «M. Anderson»
        t = t.slice(0, -1); TOK.lastIndex = a + t.length }
      if (tl === "de" && /^\d+$/.test(t) && /^\.\s+([a-zäöüß]|(Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)\b)/.test(s.slice(a + t.length))) { t += "."; TOK.lastIndex = a + t.length }   // порядковое: am 3. mai
      out.push({ t, a, b: a + t.length, w: split(t, tl) });
    }
    return out;
  };
  function split(t, tl) {
    const lo = t.toLowerCase().replace(/’/g, "'");
    if (tl === "de") { const d = DE_MWT[lo]; if (d) { const p = d.split(" "); if (isUp(t[0])) p[0] = p[0][0].toUpperCase() + p[0].slice(1); return p } return [t] }
    if (lo === "cannot") return [t.slice(0, 3), t.slice(3)];
    if (/^(gonna|wanna|gotta)$/.test(lo)) return [t.slice(0, 3), t.slice(3)];
    if (/[A-Za-z]-[A-Za-z]/.test(t)) return t.split(/(-)/).flatMap(x => x ? split(x, tl) : []);   // англ. wheel-chair → wheel - chair (как в EWT)
    let m = /^(.+?)(n['’]t)$/i.exec(t); if (m) { let a = m[1], b = m[2]; if (/^(ca|wo|sha)$/i.test(a)) return [a, b]; return [a, b] }
    m = /^(.+?)(['’](?:s|re|m|ll|ve|d))$/i.exec(t); if (m) return [m[1], m[2]];
    return [t];
  }
  /* ---------- веса ---------- */
  const MODELS = {};
  function readBin(buf) {
    const dv = new DataView(buf), hl = dv.getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, hl))), base = 4 + hl, T = {};
    for (const [k, [kind, shp, off]] of Object.entries(H)) {
      const n = shp.reduce((a, b) => a * b, 1), o = base + off;
      if (kind === "f32") T[k] = { s: shp, d: new Float32Array(buf.slice(o, o + 4 * n)) };
      else { const R = shp[0], C = n / R, sc = new Float32Array(buf.slice(o, o + 4 * R)), q = new Int8Array(buf, o + 4 * R, n), d = new Float32Array(n);
        for (let r = 0; r < R; r++) { const f = sc[r], ro = r * C; for (let c = 0; c < C; c++) d[ro + c] = q[ro + c] * f }
        T[k] = { s: shp, d } }
    }
    return T;
  }
  P.load = async function (tl, load) {
    if (MODELS[tl]) return MODELS[tl];
    return (MODELS[tl] = (async () => {
      const [meta, buf] = await Promise.all([load(tl, "meta.json"), load(tl, "model.bin")]);
      if (!meta || !buf) { delete MODELS[tl]; return null }
      const W = readBin(buf), wid = new Map(meta.words.map((w, i) => [w, i]));
      return { meta, W, wid, HB: meta.HB, dims: meta.dims };
    })());
  };
  /* ---------- сеть ---------- */
  const sig = x => 1 / (1 + Math.exp(-x));
  function lin(T, x, out, outOff) {             // out = W x + b; W [R, C]
    const W = T.w.d, b = T.b ? T.b.d : null, R = T.w.s[0], C = T.w.s[1];
    for (let r = 0; r < R; r++) { let s = b ? b[r] : 0; const o = r * C; for (let c = 0; c < C; c++) s += W[o + c] * x[c]; out[outOff + r] = s }
  }
  function lstmDir(M, layer, rev, X, n, I, H, out, outOff) {   // X: n × I → out[t][outOff..outOff+H]
    const sfx = `_l${layer}${rev ? "_reverse" : ""}`, Wi = M.W["lstm.weight_ih" + sfx].d, Wh = M.W["lstm.weight_hh" + sfx].d,
      bi = M.W["lstm.bias_ih" + sfx].d, bh = M.W["lstm.bias_hh" + sfx].d, G = 4 * H;
    const h = new Float32Array(H), c = new Float32Array(H), g = new Float32Array(G);
    for (let k = 0; k < n; k++) {
      const t = rev ? n - 1 - k : k, xo = t * I;
      for (let r = 0; r < G; r++) { let s = bi[r] + bh[r]; const oi = r * I, oh = r * H;
        for (let j = 0; j < I; j++) s += Wi[oi + j] * X[xo + j];
        for (let j = 0; j < H; j++) s += Wh[oh + j] * h[j];
        g[r] = s }
      for (let j = 0; j < H; j++) { const i_ = sig(g[j]), f_ = sig(g[H + j]), g_ = Math.tanh(g[2 * H + j]), o_ = sig(g[3 * H + j]);
        c[j] = f_ * c[j] + i_ * g_; h[j] = o_ * Math.tanh(c[j]); out[t * 2 * H + outOff + j] = h[j] }
    }
  }
  function run(M, words) {
    const [DW, DH, DS, HID, ARC, LAB] = M.dims, n = words.length + 1, I = DW + DH + DS, X = new Float32Array(n * I), W = M.W;
    const ew = W["ew.weight"].d, eh = W["eh.weight"].d, es = W["es.weight"].d;
    for (let t = 0; t < n; t++) {
      const w = t ? words[t - 1] : null, xo = t * I;
      const id = t ? (M.wid.get(w.toLowerCase()) ?? 2) : 1;
      for (let j = 0; j < DW; j++) X[xo + j] = ew[id * DW + j];
      const hs = t ? affixes(w, M.HB) : [fnv("<root>") % M.HB];
      for (const k of hs) for (let j = 0; j < DH; j++) X[xo + DW + j] += eh[k * DH + j] / hs.length;
      const sh = t ? shape(w, t) : 32;
      for (let j = 0; j < DS; j++) X[xo + DW + DH + j] = es[sh * DS + j];
    }
    const O1 = new Float32Array(n * 2 * HID), O2 = new Float32Array(n * 2 * HID);
    lstmDir(M, 0, false, X, n, I, HID, O1, 0); lstmDir(M, 0, true, X, n, I, HID, O1, HID);
    lstmDir(M, 1, false, O1, n, 2 * HID, HID, O2, 0); lstmDir(M, 1, true, O1, n, 2 * HID, HID, O2, HID);
    const H2 = 2 * HID, row = t => O2.subarray(t * H2, t * H2 + H2), relu = a => { for (let i = 0; i < a.length; i++) if (a[i] < 0) a[i] = 0; return a };
    const L = k => ({ w: W[k + ".weight"], b: W[k + ".bias"] });
    const nu = W["upos.weight"].s[0], nx = W["xpos.weight"].s[0], up = [], xp = [];
    const dep = [], hd = [], ld = [], lh = [], fe = [], nf = W["feat.weight"] ? W["feat.weight"].s[0] : 0;
    for (let t = 0; t < n; t++) {
      const o = row(t);
      if (nf) { const f = new Float32Array(nf); lin(L("feat"), o, f, 0); fe.push(f) }
      const u = new Float32Array(nu); lin(L("upos"), o, u, 0); up.push(u);
      const x = new Float32Array(nx); lin(L("xpos"), o, x, 0); xp.push(x);
      const a = new Float32Array(ARC); lin(L("ad"), o, a, 0); dep.push(relu(a));
      const b = new Float32Array(ARC); lin(L("ah"), o, b, 0); hd.push(relu(b));
      const c = new Float32Array(LAB); lin(L("ld"), o, c, 0); ld.push(relu(c));
      const d = new Float32Array(LAB); lin(L("lh"), o, d, 0); lh.push(relu(d));
    }
    const Wa = W.Warc.d, ba = W.barc.d, S = [];       // S[i][j]: слово i зависит от j
    const hW = hd.map(h => { const v = new Float32Array(ARC); for (let d = 0; d < ARC; d++) { let s = 0; for (let e = 0; e < ARC; e++) s += Wa[d * ARC + e] * h[e]; v[d] = s } return v });
    const hb = hd.map(h => { let s = 0; for (let e = 0; e < ARC; e++) s += h[e] * ba[e]; return s });
    for (let i = 0; i < n; i++) { const r = new Float64Array(n); for (let j = 0; j < n; j++) { let s = hb[j]; const v = hW[j]; for (let d = 0; d < ARC; d++) s += dep[i][d] * v[d]; r[j] = s } S.push(r) }
    return { up, xp, S, ld, lh, fe, n };
  }
  /* ---------- дерево: лучшее остовное дерево (Чу — Лю — Эдмондс), у корня одно слово ---------- */
  function logsm(r, skip) { let m = -Infinity; for (let j = 0; j < r.length; j++) if (j !== skip && r[j] > m) m = r[j]; let z = 0; for (let j = 0; j < r.length; j++) if (j !== skip) z += Math.exp(r[j] - m); const lz = m + Math.log(z); return Array.from(r, (x, j) => j === skip ? -Infinity : x - lz) }
  function cle(sc, n) {                                // sc[i][j] — оценка связи j → i; возвращает heads[i]
    const heads = new Array(n).fill(-1);
    for (let i = 1; i < n; i++) { let b = -1, bv = -Infinity; for (let j = 0; j < n; j++) if (j !== i && sc[i][j] > bv) { bv = sc[i][j]; b = j } heads[i] = b }
    // ищем цикл
    const vis = new Array(n).fill(-1);
    for (let s = 1; s < n; s++) {
      let v = s; const path = [];
      while (v > 0 && vis[v] === -1) { vis[v] = s; path.push(v); v = heads[v] }
      if (v > 0 && vis[v] === s) {                     // цикл через v
        const cyc = [v]; for (let u = heads[v]; u !== v; u = heads[u]) cyc.push(u);
        const inC = new Set(cyc), map = [], back = []; let m = 0;
        for (let i = 0; i < n; i++) if (!inC.has(i)) { map[i] = m; back[m] = i; m++ }
        const cN = m; back[cN] = -1; const N = m + 1;
        const cs = cyc.reduce((a, u) => a + sc[u][heads[u]], 0);
        const s2 = Array.from({ length: N }, () => new Array(N).fill(-Infinity)), bestIn = new Array(N), bestOut = new Array(N);
        for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
          if (i === j || sc[i][j] === -Infinity) continue;
          const iC = inC.has(i), jC = inC.has(j);
          if (iC && jC) continue;
          if (!iC && !jC) { if (sc[i][j] > s2[map[i]][map[j]]) s2[map[i]][map[j]] = sc[i][j] ; continue }
          if (iC) { const v2 = sc[i][j] - sc[i][heads[i]] + cs; if (v2 > s2[cN][map[j]]) { s2[cN][map[j]] = v2; bestIn[map[j]] = i } }
          else { if (sc[i][j] > s2[map[i]][cN]) { s2[map[i]][cN] = sc[i][j]; bestOut[map[i]] = j } }
        }
        const h2 = cle(s2, N), res = heads.slice();
        for (let k = 1; k < N; k++) { if (k === cN) continue; const i = back[k]; res[i] = h2[k] === cN ? bestOut[k] : back[h2[k]] }
        const ent = bestIn[h2[cN]], hj = back[h2[cN]]; res[ent] = hj;   // в цикл входим через ent
        for (const u of cyc) if (u !== ent) res[u] = heads[u];
        return res;
      }
    }
    return heads;
  }
  function tree(S, n) {
    const sc = S.map((r, i) => logsm(r, i)); sc[0] = new Array(n).fill(-Infinity);
    let h = cle(sc, n);
    for (let k = 0; k < 3; k++) {                       // у корня — одно слово
      const R = []; for (let i = 1; i < n; i++) if (h[i] === 0) R.push(i);
      if (R.length <= 1) break;
      const keep = R.reduce((a, b) => sc[b][0] > sc[a][0] ? b : a);
      for (const i of R) if (i !== keep) sc[i][0] = -Infinity;
      h = cle(sc, n);
    }
    return { h, sc };
  }
  /* ---------- разбор ---------- */
  P.parse = async function (s, tl, load) {
    load = load || P.loader;
    const M = await P.load(tl, load); if (!M) return null;
    const toks = P.tokenize(s, tl), words = [], tokOf = [];
    toks.forEach((t, k) => t.w.forEach(w => { words.push(w); tokOf.push(k) }));
    if (!words.length) return { tl, toks, w: [] };
    const r = run(M, words), { h, sc } = tree(r.S, r.n), meta = M.meta, W = M.W;
    const Wl = W.Wlab.d, nl = meta.labels.length, LAB = M.dims[5], Ul = W["Ulab.weight"].d, Ub = W["Ulab.bias"].d;
    const am = a => { let b = 0; for (let i = 1; i < a.length; i++) if (a[i] > a[b]) b = i; return b };
    const out = [];
    for (let i = 1; i < r.n; i++) {
      const d = r.ld[i], e = r.lh[h[i]], cat = new Float32Array(2 * LAB); cat.set(d, 0); cat.set(e, LAB);
      let best = -1, bv = -Infinity;
      for (let l = 0; l < nl; l++) { let s2 = Ub[l]; const o = l * LAB * LAB;
        for (let a = 0; a < LAB; a++) { if (!d[a]) continue; let t = 0; const oa = o + a * LAB; for (let b = 0; b < LAB; b++) t += Wl[oa + b] * e[b]; s2 += d[a] * t }
        const ou = l * 2 * LAB; for (let k = 0; k < 2 * LAB; k++) s2 += Ul[ou + k] * cat[k];
        if (s2 > bv) { bv = s2; best = l } }
      const o = { i, f: words[i - 1], tok: tokOf[i - 1], up: meta.upos[am(r.up[i])], xp: meta.xpos[am(r.xp[i])], h: h[i], rel: meta.labels[best], p: +Math.exp(sc[i][h[i]]).toFixed(3) };
      if (r.fe.length && meta.feats) { const ft = {}, z = r.fe[i]; let off = 0;          // признаки слова: падеж, число, род, лицо, время, наклонение…
        for (const [k, vs] of meta.feats) { let b = 0; for (let j = 1; j < vs.length; j++) if (z[off + j] > z[off + b]) b = j; if (b) ft[k] = vs[b]; off += vs.length }
        o.ft = ft }
      out.push(o);
    }
    return { tl, toks, w: out };
  };
  /* ================= ПОЛЯ: дерево UD → блоки курса (роли как в words/data/sx: K W S V E O T C M L N B X P, c — придаточное) =================
     Предложение = главное слово (root) + части-предложения: придаточные (advcl, ccomp, acl:relcl… с союзом или относительным словом — c: 1),
     сочинённые (conj с глаголом / после запятой), parataxis. В каждой части: спрягаемый глагол (V), остальные части глагола (E: инфинитив,
     Partizip II, отделяемая приставка, zu), а каждое прямое зависимое главного слова со своим поддеревом — один блок; роль — по типу связи
     и словарям ниже (когда / почему / как / где). Именная часть при sein (Das ist «ein Notfall») — блок O или обстоятельство. */
  const LX = {
    de: {
      tAdv: "heute morgen gestern übermorgen vorgestern jetzt nun dann danach davor bald oft öfter immer nie niemals manchmal selten schon bereits später früher sofort gleich zuerst erst endlich gerade wieder täglich wöchentlich abends morgens nachts mittags vormittags nachmittags montags dienstags mittwochs donnerstags freitags samstags sonntags wochentags damals heutzutage zuletzt anfangs inzwischen mittlerweile vorher nachher seitdem tagsüber zunächst schließlich irgendwann jederzeit meistens rechtzeitig spät",
      tNoun: "uhr tag tage tagen woche wochen wochenende monat monate monaten jahr jahre jahren abend abende morgen vormittag nachmittag mittag nacht nächte montag dienstag mittwoch donnerstag freitag samstag sonntag januar februar märz april mai juni juli august september oktober november dezember sommer winter herbst frühling frühjahr minute minuten stunde stunden sekunde sekunden mal silvester weihnachten ostern feierabend ende anfang moment zeit zeiten ferien semester saison mittagspause pause jahrhundert zukunft vergangenheit uhrzeit datum hauptsaison nebensaison reise fest feste festen feiertag feiertage geburtstag",
      tPrep: "seit bis ab während binnen innerhalb",
      cAdv: "wegen aufgrund dank trotz",
      lAdv: "hier dort da drin draußen drinnen oben unten links rechts vorne vorn hinten überall irgendwo nirgends nirgendwo woanders nebenan daheim unterwegs raus rein hierher dorthin dahin hierhin herum online geradeaus heim",
      lPrep: "in an auf bei zu nach aus von über unter vor hinter neben zwischen gegenüber durch entlang um",
      mPrep: "mit ohne per",
      mAdv: "gern gerne lieber liebsten schnell langsam gut besser schlecht allein zusammen gemeinsam leise laut genau richtig falsch einmal zweimal dreimal kaum total extra wirklich lange schön selbst plötzlich anders ähnlich bequem pünktlich herzhaft fleißig ganz viel wenig",
      xAdv: "ja nein doch bitte leider auch aber noch nur mehr eigentlich sowieso naja oh ach hallo danke vielleicht natürlich hoffentlich übrigens also mal eben halt wohl denn etwa sogar deshalb deswegen darum daher trotzdem außerdem ruhig zum_glück okay ok tja",
      neg: "nicht", lang: "deutsch englisch ukrainisch russisch französisch spanisch italienisch polnisch türkisch arabisch",
      deg: "sehr zu so ganz ziemlich nur noch etwas viel total extrem besonders gar recht echt fast",
      mod: "sehr zu so ganz ziemlich lieber schön weit direkt gleich erst halb kurz genau besonders recht viel fast etwa ungefähr wie wieviel",
      wh: /^(PWS|PWAV|PWAT)$/, rel: /^(PRELS|PRELAT)$/,
      whW: "wer wen wem wessen was wo wohin woher wann warum wieso weshalb weswegen wie wieviel wofür womit worüber worauf wozu welche welcher welches welchen welchem",
      prt: "ab an auf aus bei ein fest fort her hin los mit nach vor weg weiter zu zurück zusammen hoch runter rauf raus rein rüber vorbei heim kennen statt teil frei kaputt sauber herunter heraus herein hinaus hinein hinauf herauf voran voraus vorüber entgegen",
      notNom: "mich mir dich dir ihn ihm uns euch ihnen sich einander",
      nomPron: "ich du er sie es wir ihr man",
      seinF: "bin bist ist sind seid war warst waren wart wäre wären wärst gewesen sein"
    },
    en: {
      tAdv: "today tomorrow yesterday now then soon later already still tonight always often sometimes usually early late recently ago yet again first finally once twice daily weekly nowadays meanwhile afterwards before after",
      tNoun: "morning mornings evening evenings night nights afternoon afternoons day days week weeks weekend weekends month months year years monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december summer winter autumn fall spring o'clock minute minutes hour hours second seconds time times noon midnight christmas holiday holidays moment",
      tPrep: "during until since till",
      cAdv: "because",
      lAdv: "here there home abroad outside inside upstairs downstairs everywhere somewhere anywhere nowhere away online downtown nearby",
      lPrep: "in on at to from into onto under over near behind between through around across along inside outside next opposite",
      mPrep: "with without by",
      mAdv: "well together alone fast hard slowly quickly carefully better worse alike like loudly quietly easily",
      xAdv: "too just please sorry also really maybe perhaps of_course yes no oh hi hello thanks okay ok almost even anyway actually so",
      neg: "not n't never", lang: "english german ukrainian russian french spanish",
      deg: "very too so quite really pretty rather extremely only just almost much",
      mod: "very too so quite pretty rather extremely right just almost much more less how",
      wh: /^(WP|WRB|WDT|WP\$)$/, rel: /^(WP|WDT|WP\$)$/,
      whW: "who whom whose what where when why how which",
      prt: "up down out off in on away back over along around together",
      notNom: "me him us them myself yourself himself herself ourselves themselves",
      nomPron: "i you he she it we they",
      seinF: "am is are was were be been being"
    }
  };
  for (const tl in LX) for (const k in LX[tl]) if (typeof LX[tl][k] === "string") LX[tl][k] = new Set(LX[tl][k].split(" ").map(x => x.replace(/_/g, " ")));
  const SUBREL = /^(advcl|ccomp|csubj|acl)/, CLREL = /^(root|advcl|ccomp|csubj|acl|parataxis|conj)/;
  const NPREL = /^(det|amod|nmod|case|nummod|compound|flat|fixed|appos|clf|goeswith|det:poss)/;
  P.fields = function (p) {
    const tl = p.tl, w = p.w, n = w.length, X = LX[tl], lo = x => x.f.toLowerCase();
    const kids = Array.from({ length: n + 1 }, () => []); w.forEach(x => kids[x.h].push(x.i));
    const W = i => w[i - 1];
    const PUNCT = x => x.up === "PUNCT" || /^[.,;:!?…–—\-"„“”«»()]+$/.test(x.f);
    const fin = x => tl === "de" ? /(FIN|IMP)$/.test(x.xp) : /^(VBZ|VBP|VBD|MD)$/.test(x.xp);
    const verbal = x => x.up === "VERB" || x.up === "AUX";
    const has = (i, re) => kids[i].some(k => re.test(W(k).rel));
    /* части предложения */
    const isClause = i => {
      const x = W(i), r = x.rel;
      if (r === "root") return true;
      if (!CLREL.test(r)) return false;
      const pred = verbal(x) || has(i, /^(cop|nsubj|aux|expl)/);
      if (r === "conj") {
        if (has(i, /^nsubj/) && kids[i].some(k => k < i && W(k).f === ",")) return true;
        const par = W(x.h); if (!par || !clause.has(x.h) && !isClause(x.h)) return false;
        if (pred && verbal(x)) return true;
        const comma = kids[i].some(k => k < i && PUNCT(W(k)) && W(k).f === ",");
        return pred || comma && kids[i].some(k => k < i && W(k).rel === "cc");
      }
      return pred || r === "parataxis";
    };
    const clause = new Set(); for (let i = 1; i <= n; i++) if (isClause(i)) clause.add(i);
    const owner = new Array(n + 1).fill(0);               // слово → главное слово своей части
    const own = (i, c) => { owner[i] = c; for (const k of kids[i]) if (!clause.has(k)) own(k, c) };
    for (const c of clause) own(c, c);
    const sub = {}, order = [...clause].sort((a, b) => a - b);
    const subOf = c => { if (c in sub) return sub[c]; const x = W(c);
      let s = false;
      if (SUBREL.test(x.rel)) {
        const words = []; for (let i = 1; i <= n; i++) if (owner[i] === c) words.push(i);
        const first = words.find(i => !PUNCT(W(i)));
        s = has(c, /^mark/) || (first && (X.rel.test(W(first).xp) || X.wh.test(W(first).xp) || W(first).up === "ADP" && words.some(i => i > first && i < first + 3 && (X.rel.test(W(i).xp) || X.wh.test(W(i).xp)))))
          || tl === "de" && x.rel === "acl:relcl";
      } else if (x.rel === "conj" && clause.has(x.h)) s = subOf(owner[x.h] || x.h);
      return (sub[c] = !!s) };
    const chunkOf = new Array(n + 1).fill(-1), CH = [];
    const mk = (r, c, words) => { const id = CH.length; CH.push({ r, c: c ? 1 : 0, words }); for (const i of words) chunkOf[i] = id; return id };
    const STRAY = /^(nsubj|csubj|cop|aux|expl|mark|punct)/;
    const glued = i => { const t = p.toks[W(i).tok], a = p.toks[W(i).tok - 1], b = p.toks[W(i).tok + 1]; if (t.w.length > 1) return true; return /^[-–\/@.]$/.test(t.t) && a && b && a.b === t.a && b.a === t.b };
    const subtree = (i, c) => { const out = [i]; for (const k of kids[i]) if (owner[k] === c && !clause.has(k) && (glued(k) || !STRAY.test(W(k).rel) && !PUNCT(W(k)))) out.push(...subtree(k, c)); return out };
    function role(ws, head) {                  // когда / почему / как / где / прочее
      ws = ws.slice().sort((a, b) => a - b);
      const F = ws.map(i => lo(W(i))), txt = F.join(" "), h = W(head), hl = lo(h);
      const prep = ws.map(W).find(x => x.rel === "case" && x.h === head) || (W(ws[0]).rel === "case" ? W(ws[0]) : null), pl = prep ? lo(prep).replace(/^(im|ins)$/, "in").replace(/^(am|ans)$/, "an").replace(/^(zum|zur)$/, "zu").replace(/^beim$/, "bei").replace(/^vom$/, "von") : "";
      if (X.neg.has(hl) && ws.length === 1) return tl === "en" && hl === "never" ? "T" : "N";
      if (X.xAdv.has(txt) || X.xAdv.has(F[0]) && ws.length === 1) return "X";
      if (tl === "de" && /^(zum glück|zu dem glück|laut .*|vor allem|in diesem fall|(zu|für) (jedem|jeder|jede|jedes) .*)$/.test(txt)) return "X";
      if (tl === "en" && /^(of course|by the way|at least)$/.test(txt)) return "X";
      if (tl === "en" && /^(on time|in time)$/.test(txt) || tl === "de" && /^(pünktlich|rechtzeitig)$/.test(txt)) return "M";
      if (X.cAdv.has(pl) || X.cAdv.has(F[0]) || tl === "de" && /^(vor lauter|aus (angst|liebe|spaß|neugier|versehen))/.test(txt) || tl === "en" && /^because of/.test(txt)) return "C";
      const tn = F.some(f => X.tNoun.has(f));
      if (X.tAdv.has(F[0]) && !prep || X.tAdv.has(hl) && !prep) return "T";
      if (tn && (!prep || !X.mPrep.has(pl))) return "T";
      if (prep && X.tPrep.has(pl)) return /^(bis|ab)$/.test(pl) && !tn && h.up === "PROPN" ? "L" : "T";
      if (tl === "de" && pl === "um" && ws.some(i => W(i).up === "NUM" || /^halb$/.test(lo(W(i))))) return "T";
      if (tl === "de" && /^(nach|vor)$/.test(pl) && h.up === "NOUN" && ws.some(i => W(i).rel === "det") && !/^(haus|hause)$/.test(hl)) return pl === "nach" ? "T" : "L";
      const numw = ws.some(i => W(i).up === "NUM" || /^(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|half|quarter|noon|midnight|eins|zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|halb|viertel)$/.test(lo(W(i))));
      if (tl === "en" && /^(at|until|till|by|after|before|from)$/.test(pl) && numw) return "T";
      if (tl === "de" && /^(um|bis|ab|gegen)$/.test(pl) && numw) return "T";
      if (tl === "en" && /^(after|before)$/.test(pl)) return "T";
      if (X.lAdv.has(txt) || X.lAdv.has(hl) && !prep || tl === "de" && /^(zu hause|nach hause|zu haus)$/.test(txt) || tl === "en" && /^(at home|back home)$/.test(txt)) return "L";
      if (prep && X.mPrep.has(pl)) return "M";
      if (prep && (pl === "auf" || pl === "in") && X.lang.has(hl)) return "M";
      if (prep && X.lPrep.has(pl)) return tl === "de" && /^(von|über)$/.test(pl) && h.up !== "PROPN" ? "O" : "L";
      if (prep) return tl === "de" && pl === "für" || tl === "en" && /^(for|about|of)$/.test(pl) ? "O" : "M";
      if (/^(NOUN|PROPN|PRON)$/.test(h.up) && !prep && !X.tAdv.has(hl) && !X.mAdv.has(hl)) return "O";
      if (X.mAdv.has(hl) || X.mAdv.has(F[F.length - 1])) return "M";
      if (h.up === "ADV" || h.up === "ADJ" || /^(ADJD|ADV|RB|RBR|RBS)$/.test(h.xp)) return "M";
      if (h.up === "PART") return "X";
      return "O";
    }
    for (const c of order) {
      const s = subOf(c), x = W(c);
      // глагольная часть: главное слово + глагол-дополнение без своего подлежащего (want to go, Let's meet, versucht zu lernen)
      const heads = [c];
      for (let q = 0; q < heads.length; q++) for (const k of kids[heads[q]]) if (owner[k] === c && W(k).rel === "xcomp" && verbal(W(k)) && verbal(W(heads[q])) && !has(k, /^nsubj/)) heads.push(k);
      const ks = heads.flatMap(h => kids[h].filter(k => owner[k] === c && !heads.includes(k)));
      for (let i = 1; i <= n; i++) if (owner[i] === c && !heads.includes(i) && !ks.includes(i) && (STRAY.test(W(i).rel) || PUNCT(W(i))) && !glued(i)) ks.push(i);   // подвешены не туда — всё равно уровень предложения
      const vc = [];
      for (const h of heads) if (verbal(W(h))) vc.push(h);
      for (const k of ks) { const y = W(k), hv = verbal(W(y.h)); if (/^(aux|cop)/.test(y.rel) || y.rel === "compound:prt" && (tl === "en" || X.prt.has(lo(y))) || y.rel === "mark" && (y.xp === "PTKZU" || tl === "en" && y.xp === "TO" && hv)) vc.push(k) }
      const finite = vc.filter(i => fin(W(i)) && W(i).rel !== "compound:prt");
      let V = finite.length ? (s && tl === "de" ? Math.max(...finite) : Math.min(...finite)) : -1;
      if (V < 0 && !s) { const ax = vc.filter(i => /^aux/.test(W(i).rel) && W(i).xp !== "TO").sort((a, b) => a - b); if (ax.length && ax[0] < c) V = ax[0] }   // Don't forget!
      if (V < 0 && verbal(x) && !s && !vc.some(i => W(i).xp === "PTKZU" || W(i).xp === "TO" && W(i).h === c)) V = c;
      if (V > 0) mk("V", s, [V]);
      let E = vc.filter(i => i !== V);
      if (V > 0 && X.seinF.has(lo(W(V))) && /^(aux:pass|cop)$/.test(W(V).rel) && E.length === 1 && E[0] === c && (tl === "de" ? /^(VVPP|ADJD|ADJA)$/.test(x.xp) : /^(VBN|JJ)$/.test(x.xp)) && kids[c].every(k => owner[k] !== c || !/^(obl:agent|obj)$/.test(W(k).rel) && !(tl === "de" && /^(von|vom)$/i.test(W(k).f)))) {
        E = []; const pw = [c, ...kids[c].filter(k => owner[k] === c && W(k).rel === "advmod" && k === c - 1 && X.deg.has(lo(W(k))))]; mk("O", s, pw) }
      // «zu» + инфинитив — один блок E; отделяемая приставка — отдельно
      const eMain = E.filter(i => W(i).rel !== "compound:prt" || E.includes(i - 1) && i - 1 !== V).sort((a, b) => a - b), ePrt = E.filter(i => !eMain.includes(i));
      if (eMain.length) {                                    // подряд стоящие части — один блок
        let run = [eMain[0]]; for (let k = 1; k <= eMain.length; k++) { if (k < eMain.length && eMain[k] === eMain[k - 1] + 1) run.push(eMain[k]); else { mk("E", s, run); run = [eMain[k]] } } }
      for (const i of ePrt) mk("E", s, [i]);
      const pred = !verbal(x);                              // именная часть (при sein) — сама по себе блок
      if (pred) {
        const pw = [c];
        for (const k of ks) { const y = W(k);
          if (NPREL.test(y.rel) || y.rel === "conj" && !clause.has(k) || y.rel === "cc" && kids[c].some(j => j > k && W(j).rel === "conj" && !clause.has(j)) ||
              y.rel === "advmod" && k < c && X.deg.has(lo(y)) && !kids[c].some(j => j > k && j < c && !NPREL.test(W(j).rel) && W(j).rel !== "advmod"))
            pw.push(...subtree(k, c)) }
        const cop = ks.find(k => /^cop/.test(W(k).rel));
        if (cop && !ks.some(k => /^nsubj/.test(W(k).rel))) {
          const far = kids[c].filter(k => pw.includes(k) && W(k).rel === "nmod" && kids[k].some(j => W(j).rel === "case") && (k < cop) !== (c < cop));
          for (const k of far) { const pp = subtree(k, c); for (const i of pp) pw.splice(pw.indexOf(i), 1); mk(role(pp, k), s, pp) }
          if (far.length && /^(NOUN|PROPN|PRON)$/.test(x.up)) { mk("S", s, pw.slice()); pw.length = 0 }
          else if (/^(NOUN|PROPN)$/.test(x.up) && ks.some(k => W(k).rel === "advmod" && (X.wh.test(W(k).xp) || X.whW.has(lo(W(k)))) && k < cop)) { mk("S", s, pw.slice()); pw.length = 0 }
        }
        const r0 = !pw.length ? "" : W(Math.min(...pw)).up === "ADP" || x.up === "ADV" || X.lAdv.has(lo(x)) ? role(pw, c) : "O";
        if (pw.length)
        mk(r0 === "M" && (x.up === "ADJ" || /^(ADJD|JJ|JJR|JJS)$/.test(x.xp)) ? "O" : r0, s, pw);
      }
      for (const k of ks.sort((a, b) => a - b)) {
        if (chunkOf[k] >= 0 || vc.includes(k)) continue;
        const y = W(k), r = y.rel, ws = subtree(k, c).filter(i => chunkOf[i] < 0);
        if (!ws.length) continue;
        if (PUNCT(y) && !glued(k)) { mk("P", 0, ws); continue }
        let R;
        const there = tl === "en" && ks.some(j => W(j).rel === "expl");
        if (/^(nsubj|csubj)/.test(r) && there) R = "O";
        else if (/^(nsubj|expl|csubj)/.test(r)) R = "S";
        else if (/^(obj|iobj|obl:arg|ccomp|xcomp)/.test(r)) R = r === "xcomp" && y.up === "ADV" ? role(ws, k) : "O";
        else if (r === "mark") R = "B";
        else if (r === "cc") R = ks.filter(j => !PUNCT(W(j)) && !/^(discourse|intj|vocative)/.test(W(j).rel) && W(j).up !== "INTJ").every(j => j >= k) ? "K" : "X";
        else if (tl === "en" && lo(y) === "so" && r === "advmod" && ks.filter(j => !PUNCT(W(j))).every(j => j >= k) && w.some(x => x.f === "," && x.i === k - 1)) R = "K";
        else if (/^(discourse|vocative|dislocated|reparandum|list|dep|intj)/.test(r) || y.up === "INTJ") R = "X";
        else if (/^(obl|advmod|nmod|npadvmod|advcl|acl|appos|nummod|amod|det)/.test(r)) R = role(ws, k);
        else R = "O";
        if (R === "M" && y.up === "ADJ" && V > 0 && /^(wird|werden|wirst|werdet|wurde|wurden|würde|bleibt|bleiben|bleibst|blieb|becomes|become|became|stays|stay|remains|gets|got|get|seems|looks)$/i.test(W(V).f) && !ks.some(j => j !== k && W(j).up === "ADJ" && W(j).rel === "xcomp")) R = "O";
        if (tl === "en" && ws.length === 1 && /^(in|out|up|down|off|on|along|away|back|over|around|together)$/.test(lo(y)) && /^(ADP|ADV|PART)$/.test(y.up) && k > c) R = "E";
        if (R === "O" && /^(obj|obl|nmod)/.test(r) && /^(minuten|stunden|tage|wochen|monate|jahre|sekunden|minutes|hours|days|weeks|months|years)$/.test(lo(y)) && ws.some(i => W(i).up === "NUM" || /^(paar|ein|einige|wenige|couple|few)$/.test(lo(W(i)))) && !ws.some(i => W(i).up === "ADP")) R = "T";
        if (R === "O" && /^(obj|obl)/.test(r) && ws.some(i => X.tNoun.has(lo(W(i)))) && !ws.some(i => W(i).up === "ADP") && /^(jeden|jede|jedes|diesen|diese|dieses|nächsten|nächste|nächstes|letzten|letzte|letztes|den ganzen|die ganze|das ganze|ganzen|every|next|last|this|all)\b/.test(ws.slice().sort((a, b) => a - b).map(i => lo(W(i))).join(" "))) R = "T";
        mk(R, s, ws);
      }
      // подлежащее: mich / uns — не подлежащее; два подлежащих (Dieses Brot backe ich) — второе-местоимение главное; übermorgen — когда
      const subs = CH.filter(ch => ch.r === "S" && ch.words.every(i => owner[i] === c));
      for (const ch of subs) { const ws = ch.words, l0 = lo(W(ws[0]));
        if (ws.length === 1 && (X.notNom.has(l0) || tl === "de" && W(ws[0]).xp === "PRF")) ch.r = "O";
        else if (ws.length === 1 && X.tAdv.has(l0)) ch.r = "T" }
      const subs2 = CH.filter(ch => ch.r === "S" && ch.words.every(i => owner[i] === c));
      if (subs2.length === 2 && tl === "de") {
        const acc = subs2.find(ch => /^(einen|keinen|meinen|deinen|seinen|ihren|unseren|euren|diesen|jeden|welchen|nichts|etwas|alles)$/.test(lo(W(Math.min(...ch.words)))));
        if (acc) { acc.r = "O"; subs2.splice(subs2.indexOf(acc), 1) } }
      if (subs2.length === 2) { const pr = subs2.find(ch => ch.words.length === 1 && X.nomPron.has(lo(W(ch.words[0])))), ot = subs2.find(ch => ch !== pr);
        const comma = pr && ot && w.some(x => x.f === "," && x.i > Math.min(...ot.words) && x.i < Math.min(...pr.words));
        if (pr && ot && !comma && !(tl === "de" && /^(du|ihr)$/.test(lo(W(pr.words[0]))) && V > 0 && Math.min(...ot.words) < V && Math.min(...pr.words) < V)) ot.r = "O" }
      // приставка в самом конце, которую сеть приняла за наречие: Der Computer fährt sehr langsam hoch.
      if (tl === "de" && V > 0 && !s && !E.length && !X.seinF.has(lo(W(V)))) {
        const last = [...CH].reverse().find(ch => ch.words.every(i => owner[i] === c) && ch.r !== "P" && Math.min(...ch.words) > V);
        if (last && last.words.length === 1 && X.prt.has(lo(W(last.words[0]))) && /^(ADV|ADP|PART)$/.test(W(last.words[0]).up) && kids[last.words[0]].length === 0 && last.r !== "E") last.r = "E" }
      // относительное / вопросительное слово
      const mine = CH.map((ch, id) => ({ ch, id, a: Math.min(...ch.words) })).filter(o => o.ch.words.every(i => owner[i] === c) && o.ch.r !== "P").sort((a, b) => a.a - b.a);
      if (mine.length) {
        const f = mine[0].ch;
        const isWh = f.words.some(i => X.wh.test(W(i).xp) || X.rel.test(W(i).xp)) || X.whW.has(lo(W(Math.min(...f.words))));
        if (s && !mine.some(o => o.ch.r === "B") && isWh) f.r = "B";
        else if (!s && isWh && f.r !== "K" && f.r !== "B" && !(tl === "en" && f.r === "S" && !(V > 0 && X.seinF.has(lo(W(V)))))) f.r = "W";
        else if (!s && f.r === "K" && mine[1] && mine[1].ch.words.some(i => X.wh.test(W(i).xp)) && mine[1].ch.r !== "V") mine[1].ch.r = "W";
      }
    }
    for (let i = 1; i <= n; i++) if (chunkOf[i] < 0) mk(PUNCT(W(i)) ? "P" : "X", 0, [i]);
    for (const ch of CH.slice()) {                                   // «immer Zucker»: наречие времени при имени — отдельный блок
      if (!/^[OS]$/.test(ch.r) || ch.words.length < 2) continue;
      const ws = ch.words.slice().sort((a, b) => a - b), f = W(ws[0]);
      if (f.up === "ADV" && X.tAdv.has(lo(f)) && ws.includes(f.h) && /^(NOUN|PROPN|PRON)$/.test(W(f.h).up)) { ch.words.splice(ch.words.indexOf(ws[0]), 1); mk("T", ch.c, [ws[0]]) }
    }
    const vAt = c => { const v = CH.find(ch => ch.r === "V" && owner[ch.words[0]] === c); return v ? v.words[0] : 0 };
    for (const ch of CH.slice()) {                                   // предложная группа после имени — отдельный блок (Geld · am Geldautomaten; photos · of drinks)
      if (!/^[OSMT]$/.test(ch.r) || ch.words.length < 3) continue;
      const ws = () => ch.words.slice().sort((a, b) => a - b), h = ch.words.find(i => !ch.words.includes(W(i).h));
      if (!h || !/^(NOUN|PROPN|ADJ)$/.test(W(h).up)) continue;
      const v = vAt(owner[h]); if (ch.r === "S" && !(v && h > v)) continue;
      for (const k of kids[h].filter(k => k > h && ch.words.includes(k) && W(k).rel === "nmod" && kids[k].some(j => W(j).rel === "case" && j < k)).sort((a, b) => b - a)) {
        const pp = ch.words.filter(i => { let j = i; while (j && j !== k && j !== h) j = W(j).h; return j === k });
        const all = ws(); if (Math.max(...pp) !== all[all.length - 1] || Math.min(...pp) <= h) continue;
        const pl = lo(W(kids[k].find(j => W(j).rel === "case")));
        if (tl === "de" && /^(von|vom)$/.test(pl) || pp.length + 1 >= ch.words.length) continue;
        for (const i of pp) ch.words.splice(ch.words.indexOf(i), 1); mk(role(pp, k), ch.c, pp)
      }
    }
    for (const ch of CH.slice()) {                                   // разорванный блок → куски; кусок без главного слова — своя роль
      if (ch.r === "P" || ch.words.length < 2) continue;
      const ws = ch.words.slice().sort((a, b) => a - b), runs = [[ws[0]]];
      for (let k = 1; k < ws.length; k++) { const gap = []; for (let i = ws[k - 1] + 1; i < ws[k]; i++) gap.push(i);
        if (!gap.length) runs[runs.length - 1].push(ws[k]); else runs.push([ws[k]]) }
      if (runs.length < 2) continue;
      const top = r => r.find(i => !r.includes(W(i).h)) || r[0];
      const main = runs.find(r => r.some(i => !ws.includes(W(i).h))) || runs[0];
      for (const r of runs) { if (r === main) continue; for (const i of r) ch.words.splice(ch.words.indexOf(i), 1); const t = top(r);
        mk(/^[VEBK]$/.test(ch.r) ? ch.r : role(r, t), ch.c, r) }
    }
    for (const ch of CH) {
      if (ch.r === "P" || ch.words.length !== 1) continue; const l = lo(W(ch.words[0]));
      if (tl === "de" && l === "bitte" && !w.some(x => lo(x) === "um")) { ch.r = "X"; ch.c = 0 }
      else if (ch.words[0] === 1 && W(1).up === "PROPN" && W(2) && W(2).f === "," && n > 4 && ch.r !== "S") ch.r = "X";      // обращение: Finn, what's …
      else if (/^[MOSLT]$/.test(ch.r) && /^(ja|nein|okay|ok|hallo|danke|tschüss|oh|ach|naja|yes|no|hi|hello|thanks|oh|sorry|please)$/.test(l)) ch.r = "X";
      else if (/^[OSMX]$/.test(ch.r) && X.tAdv.has(l) && W(ch.words[0]).up === "ADV" && !X.xAdv.has(l)) ch.r = "T";
      else if (/^[OS]$/.test(ch.r) && X.lAdv.has(l) && W(ch.words[0]).up === "ADV") ch.r = "L";
    }
    /* блоки по токенам: токен идёт в блок своего первого слова; подряд идущие токены одного блока — вместе */
    const out = [], tokCh = [];
    p.toks.forEach((t, k) => { const ws = w.filter(x => x.tok === k), v = ws.find(x => CH[chunkOf[x.i]] && CH[chunkOf[x.i]].r === "V");
      tokCh[k] = v ? chunkOf[v.i] : ws.length ? chunkOf[ws[0].i] : -1 });
    for (let k = 0; k + 1 < p.toks.length; k++) {           // «more slowly», «sehr gut»: слово степени + следующее прилагательное / наречие
      const a = CH[tokCh[k]], b = CH[tokCh[k + 1]];
      if (a && b && a !== b && a.r === "B" && !a.c && a.words.length === 1 && b.words.includes(W(a.words[0]).h)) { tokCh[k] = tokCh[k + 1]; continue }
      if (!a || !b || a === b || a.words.length !== 1 || a.r === "N" || a.r === "V" || b.r === "V" || b.r === "P" || b.r === "E") continue;
      const aw = lo(W(a.words[0])), bf = W(Math.min(...b.words));
      if ((X.deg.has(aw) || /^(more|less|mehr|weniger)$/.test(aw)) && /^[MO]$/.test(b.r) && b.words.some(i => /^(ADJ|ADV)$/.test(W(i).up)) ||
          X.mod.has(aw) && (/^(ADJ|ADV|NUM)$/.test(bf.up) || bf.rel === "case" && /^(direkt|gleich|genau|kurz|right|just)$/.test(aw) || aw === "halb" || aw === "erst" && X.tAdv.has(lo(bf))) ||
          tl === "de" && aw === "noch" && /^(kein|ein)/.test(lo(bf)) && b.r === "O") {
        if (a.r === "W" || X.whW.has(aw) && k === 0) b.r = "W";
        if (aw === "halb") b.r = "T";
        tokCh[k] = tokCh[k + 1] }
    }
    p.toks.forEach((t, k) => {                              // кавычки — к своему блоку
      if (!/^[„“”"«»‚‘]$/.test(t.t)) return;
      const open = k + 1 < p.toks.length && (k === 0 || p.toks[k + 1].a === t.b) && !(k > 0 && p.toks[k - 1].b === t.a);
      const j = open ? k + 1 : k - 1; if (j >= 0 && j < p.toks.length && CH[tokCh[j]] && CH[tokCh[j]].r !== "P") tokCh[k] = tokCh[j] });
    for (let k = 0; k < p.toks.length; k++) if (p.toks[k].t === "(") {
      let e = k + 1; while (e < p.toks.length && p.toks[e].t !== ")" && e - k < 12) e++;
      if (e < p.toks.length && p.toks[e].t === ")" && e > k + 1) { const id = mk("X", 0, []); for (let j = k; j <= e; j++) tokCh[j] = id; k = e }
    }
    let prev = -2;
    p.toks.forEach((t, k) => {
      const id = tokCh[k], ch = CH[id] || { r: "X", c: 0 };
      if (ch.r === "P" || id !== prev || !out.length) { const o = Object.assign({ t: t.t, r: ch.r }, ch.c ? { c: 1 } : {}); Object.defineProperty(o, "k", { value: [k], writable: true }); out.push(o) }
      else { const o = out[out.length - 1]; o.t += (t.a > p.toks[k - 1].b ? " " : "") + t.t; o.k.push(k) }
      prev = ch.r === "P" ? -3 : id;
    });
    return out;
  };
  /* разбор + блоки; «Lena: …» (имя говорящего) — отдельно */
  P.analyze = async function (s, tl, load) {
    const m = /^([A-ZÄÖÜ][\wäöüß]+(?: [A-ZÄÖÜ][\wäöüß]+)?)\s*:\s+(.+)$/u.exec(s);
    if (m && !/^(Achtung|Hinweis|Note|Tipp|Beispiel|Example)$/.test(m[1])) {
      const r = await P.analyze(m[2], tl, load); if (!r) return null;
      return { s, ch: [{ t: m[1], r: "X" }, { t: ":", r: "P" }, ...r.ch], p: r.p, off: m[0].length - m[2].length };
    }
    const p = await P.parse(s, tl, load); if (!p) return null;
    return { s, ch: P.fields(p), p };
  };
  P.loader = null;
  if (typeof window !== "undefined") {
    const BASE = (window.siteSX && window.siteSX.BASE) || (location.pathname.match(/^\/[^/]+\//) || ["/"])[0];
    P.loader = (tl, f) => fetch(`${BASE}words/data/kern/${tl}/${f}`).then(r => r.ok ? (f.endsWith(".json") ? r.json() : r.arrayBuffer()) : null).catch(() => null);
  }
  if (typeof module !== "undefined" && module.exports) module.exports = P; else root.sdParse = P;
})(typeof self !== "undefined" ? self : this);
