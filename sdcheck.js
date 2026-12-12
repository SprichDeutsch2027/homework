/* Sprich-Kern · проверка ответа-предложения (HANDOFF §75, 12.12.2026).
   Не «вся фраза верна / неверна», а по словам: где именно ошибка, и только там подсказка.
     sdCheck.cmp(said, answers, opt) → { res, toks, miss, fixes, best, vars, pend }   (синхронно)
       said — ответ ученика (распознанный голос или набранный текст); answers — варианты из ключа;
       opt = { tl: "de"|"en", voice: true (голос: на слух одинаковые слова и имена не считаются ошибкой), src: задание на родном языке (для «Вы» → Sie / ihr) }
       res: "ok" | "near" (только окончания / опечатки / порядок слов) | "bad";
       toks: слова ученика [{o, st: "ok"|"near"|"bad"|"x"(лишнее)|"mv"(не на месте), why}]; miss: [{after: индекс слова ученика, o: пропущенное слово}];
       fixes: [{from, to}] — что исправить (только в местах ошибок); best: ближайший верный вариант; pend — нужна проверка порядка (order()).
     await sdCheck.order(r, P) → тот же r: порядок слов проверен разборщиком Sprich-Kern (parse.js, P = sdParse) — «каркас» глаголов и союзов на тех же местах,
       остальные части предложения просто переставлены → верно. Без P — только перестановка наречий (schon, auch, heute…) внутри той же части предложения.
     sdCheck.variants(answer, opt) → [{s, why}] — сам ключ и равноценные переводы по правилам:
       DE: «Вы» → ihr ↔ Sie (habt ihr eurem → haben Sie Ihrem); glauben / denken / meinen / hoffen / finden / sagen + dass ↔ без dass (порядок глагола меняется);
           «A tanzt mit X, und B tanzt mit Y» → «…, und B mit Y» (второй одинаковый глагол можно опустить).
   Работает в браузере (window.sdCheck) и в Node (require). Проверка — node tools/sdcheck_test.js. */
(function (root) {
  "use strict";
  const K = {};
  const UML = s => s.replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue");
  const nw = s => UML(String(s || "").toLowerCase().normalize("NFC").replace(/ß/g, "ss").replace(/['’]/g, ""));
  const CYR = "а-яёіїєґ";
  const FILL = new Set(["aeh", "aehm", "hm", "hmm", "em", "eh", "oeh", "uh", "um", "erm"]);
  /* на слух одинаковые — распознаватель речи их не различает */
  const HOMO = {
    de: { ihm: "im", ihn: "in", dass: "das", seid: "seit", isst: "ist", mann: "man", meer: "mehr", wahr: "war", wider: "wieder", fiel: "viel", leere: "lehre", rat: "rad", lied: "lid",
      eins: "1", zwei: "2", drei: "3", vier: "4", fuenf: "5", sechs: "6", sieben: "7", acht: "8", neun: "9", zehn: "10", elf: "11", zwoelf: "12", zwanzig: "20", hundert: "100" },
    en: { two: "to", too: "to", their: "there", theyre: "there", its: "it's", youre: "your", here: "hear", no: "know", write: "right", four: "for", buy: "by", bye: "by", one: "1", won: "1",
      eight: "8", ate: "8", whose: "who's", weather: "whether", were: "we're", wear: "where", new: "knew", sea: "see", hour: "our", son: "sun", meet: "meat" } };
  const hc = (w, tl) => { const H = HOMO[tl] || HOMO.de; return H[w] || w };
  /* слова-«каркас», которые не бывают именами (с большой буквы в начале фразы) */
  const FUNC = new Set(("ich du er sie es wir ihr man am im zum zur beim vom ins ans der die das dem den des ein eine einem einen einer eines mein meine meinem meinen meiner sein seine seinem seinen seiner " +
    "dein deine deinem deinen deiner unser unsere euer eure ihre ihrem ihren ihrer haben habt hat hast habe sind seid ist bin bist war waren wann wo wie was wer warum woher wohin heute morgen gestern " +
    "jetzt dann hier da dort am auch schon noch nicht kein keine bitte ja nein und aber oder denn weil dass wenn als ob mit nach bei von zu aus in an auf fuer um gegen ohne durch " +
    "i you he she it we they the a an my your his her our their this that is are was were do does did can will have has").split(" "));
  const DET = /^(der|die|das|dem|den|des|ein|eine|einem|einen|einer|eines|kein|keine|keinem|keinen|keiner|mein\w*|dein\w*|sein\w*|ihr\w*|unser\w*|euer|eur\w*|dies\w*|jede\w*|welch\w*|the|a|an|my|your|his|her|our|their)$/i;
  const ADV = new Set(("schon auch noch heute morgen gestern jetzt oft immer gern gerne nie wirklich bitte dann hier da dort bald wieder sofort spaeter vielleicht leider natuerlich " +
    "zusammen allein manchmal abends morgens jeden tag already also still today tomorrow yesterday now often always never really please then here there soon again together sometimes").split(" "));
  const CONJ = new Set(["und", "aber", "oder", "denn", "sondern", "dass", "weil", "wenn", "als", "ob", "obwohl", "damit", "and", "but", "or", "because", "that", "if", "when"]);
  const PRON = /^(ich|du|er|sie|es|wir|ihr|man|Sie)$/;
  const SAYV = /^(glaub|denk|mein|hoff|find|sag|dacht|weiss|wuss|erzaehl|schreib|fuerchte|vermut|ahne)/;

  function tok(s) {
    const out = [], re = /[\p{L}\p{N}]+(?:['’][\p{L}]+)*(?:-[\p{L}\p{N}]+)*/gu; let m;
    while ((m = re.exec(String(s || "")))) { const w = nw(m[0]); if (FILL.has(w)) continue; out.push({ o: m[0], w, at: m.index, end: m.index + m[0].length }) }
    return out;
  }
  function lev(a, b) { const d = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { let p = d[0]; d[0] = i;
    for (let j = 1; j <= b.length; j++) { const t = d[j]; d[j] = Math.min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] === b[j - 1] ? 0 : 1)); p = t } } return d[b.length] }
  /* имя: с большой буквы, не служебное слово, перед ним нет артикля */
  const isName = (T, i) => { const t = T[i]; return /^\p{Lu}/u.test(t.o) && !FUNC.has(t.w) && !(i > 0 && DET.test(T[i - 1].o)) && t.w.length >= 3 };

  /* одно слово ключа (k) против слова ученика (s) */
  function wsim(T, ki, s, o) {
    const k = T[ki], a = k.w, b = s.w;
    if (a === b) return { c: 0, st: "ok" };
    if (o.voice && hc(a, o.tl) === hc(b, o.tl)) return { c: 0, st: "ok", why: "homo" };
    if (o.voice && isName(T, ki) && Math.min(a.length, b.length) >= 3 && Math.abs(a.length - b.length) <= 2 && (b.endsWith(a) || a.endsWith(b) || lev(a, b) <= 1)) return { c: .05, st: "ok", why: "name" };
    let p = 0; while (p < a.length && p < b.length && a[p] === b[p]) p++;
    const ta = a.length - p, tb = b.length - p;
    if (p >= 3 && p >= Math.min(a.length, b.length) - 1 && ta <= 3 && tb <= 3) return { c: .35, st: "near", why: "end" };
    if (Math.min(a.length, b.length) >= 5 && lev(a, b) <= 1) return { c: .4, st: "near", why: "typo" };
    return { c: 1, st: "bad" };
  }

  /* выравнивание слов ученика (S) с вариантом (T) */
  function align(S, T, o) {
    const n = S.length, m = T.length, D = [], B = [];
    for (let i = 0; i <= n; i++) { D.push(new Array(m + 1).fill(0)); B.push(new Array(m + 1).fill(null)) }
    for (let i = 1; i <= n; i++) { D[i][0] = i; B[i][0] = "x" }
    for (let j = 1; j <= m; j++) { D[0][j] = j; B[0][j] = "g" }
    for (let i = 1; i <= n; i++) for (let j = 1; j <= m; j++) {
      const w = wsim(T, j - 1, S[i - 1], o), a = D[i - 1][j - 1] + w.c, x = D[i - 1][j] + 1, g = D[i][j - 1] + 1;
      if (a <= x && a <= g) { D[i][j] = a; B[i][j] = w } else if (x <= g) { D[i][j] = x; B[i][j] = "x" } else { D[i][j] = g; B[i][j] = "g" }
    }
    const ops = []; let i = n, j = m;
    while (i > 0 || j > 0) { const b = B[i][j];
      if (b === "x") { ops.push({ t: "x", s: i - 1 }); i-- } else if (b === "g") { ops.push({ t: "g", k: j - 1 }); j-- }
      else { ops.push({ t: "m", s: i - 1, k: j - 1, st: b.st, why: b.why }); i--; j-- } }
    ops.reverse();
    /* лишнее слово + пропущенное то же слово = слово не на своём месте */
    const xs = ops.filter(x => x.t === "x" || (x.t === "m" && x.st === "bad")), gs = ops.filter(x => x.t === "g" || (x.t === "m" && x.st === "bad"));
    for (const x of xs) { if (x.mv) continue; const sw = hc(S[x.s].w, o.tl);
      const g = gs.find(y => !y.mv && y !== x && hc(T[y.k].w, o.tl) === sw); if (!g) continue;
      x.mv = g.mv = 1; x.to = g.k; g.from = x.s }
    let cost = 0, bad = 0, near = 0, mv = 0;
    for (const x of ops) {
      if (x.mv) { mv++; cost += .3; continue }
      if (x.t === "m") { if (x.st === "bad") { bad++; cost += 1 } else if (x.st === "near") { near++; cost += .35 } }
      else { bad++; cost += 1 }
    }
    return { ops, cost, bad, near, mv };
  }

  /* ---------- равноценные переводы по правилам ---------- */
  const titleAt0 = s => s ? s[0].toUpperCase() + s.slice(1) : s;
  const RE_VY = new RegExp(`(^|[^${CYR}])(вы|вас|вам|вами|ваш\\S*|ви|ваш\\S*)(?![${CYR}])`, "i");
  const P2 = { habt: "haben", seid: "sind", wart: "waren", hattet: "hatten", werdet: "werden", wisst: "wissen", koennt: "können", wollt: "wollen", muesst: "müssen", duerft: "dürfen",
    sollt: "sollen", moegt: "mögen", tut: "tun", moechtet: "möchten", wuerdet: "würden", kommt: "kommen", geht: "gehen", fahrt: "fahren", esst: "essen", lest: "lesen", seht: "sehen", gebt: "geben", nehmt: "nehmen" };
  const P3 = {}; Object.keys(P2).forEach(k => { P3[nw(P2[k])] = k.replace(/ae/g, "ä").replace(/oe/g, "ö").replace(/ue/g, "ü") });
  const v2to3 = w => { const n = nw(w); if (P2[n]) return P2[n]; if (/[^aeiou]et$/.test(n)) return w.slice(0, -2) + "en"; if (/(el|er)t$/.test(n)) return w.slice(0, -1) + "n"; if (/t$/.test(n)) return w.slice(0, -1) + "en"; return null };
  const v3to2 = w => { const n = nw(w); if (P3[n]) return P3[n]; if (/(d|t)en$/.test(n)) return w.slice(0, -2) + "et"; if (/(el|er)n$/.test(n)) return w.slice(0, -1) + "t"; if (/en$/.test(n)) return w.slice(0, -2) + "t"; return null };
  const POSS = { euer: "Ihr", eure: "Ihre", eurem: "Ihrem", euren: "Ihren", eurer: "Ihrer", eures: "Ihres" };
  const POSS2 = {}; Object.keys(POSS).forEach(k => POSS2[POSS[k]] = k);
  function rebuild(s, T, rep) { let out = "", at = 0; T.forEach((t, i) => { out += s.slice(at, t.at) + (i in rep ? rep[i] : t.o); at = t.end }); return (out + s.slice(at)).replace(/\s{2,}/g, " ").replace(/\s+([,.!?])/g, "$1") }
  /* «Вы» → ihr ↔ Sie */
  function vyVars(s) {
    const T = tok(s), out = [];
    const near2 = i => [i - 1, i + 1].filter(j => j >= 0 && j < T.length && /^\p{Ll}/u.test(T[j].o) && /t$/.test(T[j].w) && !FUNC.has(T[j].w) || (j >= 0 && j < T.length && /^(habt|seid|wart|hattet|werdet)$/.test(T[j].w)));
    const ihr = T.map((t, i) => t.w === "ihr" && t.o !== "Ihr" || (t.o === "Ihr" && i === 0) ? i : -1).filter(i => i >= 0 && near2(i).length);
    const has2 = ihr.length || T.some(t => POSS[t.w] || t.w === "euch");
    if (has2) {                                                    // ihr → Sie
      const base = {}; let bad = false;
      ihr.forEach(i => { base[i] = "Sie"; near2(i).forEach(j => { const v = v2to3(T[j].o); if (v) base[j] = j === 0 ? titleAt0(v) : v; else bad = true }) });
      T.forEach((t, i) => { if (POSS[t.w]) base[i] = POSS[t.w] });
      if (!bad) { const eu = T.map((t, i) => t.w === "euch" ? i : -1).filter(i => i >= 0);
        if (!eu.length) out.push({ s: rebuild(s, T, base), why: "sie" });
        else ["Ihnen", "Sie", "sich"].forEach(x => { const r = Object.assign({}, base); eu.forEach(i => r[i] = x); out.push({ s: rebuild(s, T, r), why: "sie" }) }) }
    }
    const sie = T.map((t, i) => t.o === "Sie" && i > 0 || (i === 0 && t.o === "Sie" && T[1] && /^\p{Ll}/u.test(T[1].o) && /en$/.test(T[1].w)) ? i : -1).filter(i => i >= 0);
    const sieV = i => [i - 1, i + 1].filter(j => j >= 0 && j < T.length && /^\p{Ll}/u.test(T[j].o) && (/en$/.test(T[j].w) || /^(sind|waren|hatten)$/.test(T[j].w)) && !FUNC.has(T[j].w) || (j >= 0 && j < T.length && j === 0 && /^(haben|sind|waren|hatten|werden|koennen|wollen|muessen|duerfen|sollen|moechten)$/.test(T[j].w)));
    const sie2 = sie.filter(i => sieV(i).length);
    if (sie2.length || T.some(t => POSS2[t.o])) {                  // Sie → ihr
      const r = {}; let bad = false;
      sie2.forEach(i => { r[i] = i === 0 ? "Ihr" : "ihr"; sieV(i).forEach(j => { const v = j === 0 && T[j].w === "sind" ? "Seid" : T[j].w === "sind" ? "seid" : v3to2(T[j].o); if (v) r[j] = j === 0 ? titleAt0(v) : v; else bad = true }) });
      T.forEach((t, i) => { if (POSS2[t.o] && i > 0) r[i] = POSS2[t.o]; if (t.o === "Ihnen") r[i] = "euch" });
      if (!bad && Object.keys(r).length) out.push({ s: rebuild(s, T, r), why: "ihr" });
    }
    return out;
  }
  /* glauben, dass … ↔ glauben, … (без dass — глагол на второе место) */
  function subjLen(W) { if (!W.length) return 0; if (PRON.test(W[0]) || (/^\p{Lu}/u.test(W[0]) && !DET.test(W[0]))) return 1;
    for (let i = 1; i < Math.min(W.length, 5); i++) if (/^\p{Lu}/u.test(W[i])) return i + 1; return 0 }
  function dassVars(s) {
    const out = [];
    const m = /(\b[\p{L}]+),?\s+dass\s+([^,.;!?]+)/u.exec(s);
    if (m && SAYV.test(nw(m[1]))) { const W = m[2].trim().split(/\s+/), k = subjLen(W);
      if (k && W.length >= k + 2) { const v = W[W.length - 1], cl = W.slice(0, k).concat(v, W.slice(k, -1)).join(" ");
        out.push({ s: s.slice(0, m.index) + m[1] + ", " + cl + s.slice(m.index + m[0].length), why: "nodass" }) } }
    const n = /(\b[\p{L}]+),\s+([^,.;!?]+)/u.exec(s);
    if (n && SAYV.test(nw(n[1])) && !/^(dass|ob|wenn|weil|als|wie|was|wer|wo|wann|warum|welch\w*)\s/i.test(n[2])) { const W = n[2].trim().split(/\s+/), k = subjLen(W);
      if (k && W.length >= k + 2 && /^\p{Ll}/u.test(W[k])) { const cl = W.slice(0, k).concat(W.slice(k + 1), W[k]).join(" ");
        out.push({ s: s.slice(0, n.index) + n[1] + ", dass " + cl + s.slice(n.index + n[0].length), why: "dass" }) } }
    return out;
  }
  /* «A tanzt mit X, und B tanzt mit Y» → «…, und B mit Y» */
  function gapVars(s) {
    const T = tok(s), out = [];
    T.forEach((t, i) => { if (!/^(und|aber|oder|sondern|and|but|or)$/.test(t.w)) return;
      for (let L = 1; L <= 2; L++) { const j = i + 1 + L; if (j >= T.length - 1) continue;
        if (L === 2 && !DET.test(T[i + 1].o)) continue; if (L === 1 && !(PRON.test(T[i + 1].o) || /^\p{Lu}/u.test(T[i + 1].o))) continue;
        const v = T[j]; if (!/^\p{Ll}/u.test(v.o) || FUNC.has(v.w) || ADV.has(v.w)) continue;
        const before = T.slice(0, i).findIndex(x => x.w === v.w); if (before < 1 || before > 3) continue;
        const r = {}; r[j] = ""; out.push({ s: rebuild(s, T, r), why: "gap" }) } });
    return out;
  }
  K.variants = function (ans, o) {
    o = o || {}; const tl = o.tl || "de", out = [], seen = new Set();
    const add = (s, why) => { const k = tok(s).map(t => t.w).join(" "); if (!k || seen.has(k)) return; seen.add(k); out.push({ s, why }) };
    (Array.isArray(ans) ? ans : [ans]).forEach(a => add(String(a || "").trim(), "key"));
    if (tl === "de") {
      const vy = !!(o.src && RE_VY.test(o.src));
      for (let pass = 0; pass < 3; pass++) out.slice().forEach(v => {
        if (out.length > 24) return;
        if (vy) vyVars(v.s).forEach(x => add(x.s, v.why === "key" ? x.why : v.why + "+" + x.why));
        dassVars(v.s).concat(gapVars(v.s)).forEach(x => add(x.s, v.why === "key" ? x.why : v.why + "+" + x.why));
      });
    }
    return out;
  };

  /* ---------- сравнение ---------- */
  /* те же слова, другой порядок: на месте — самая длинная общая цепочка, остальные «не на месте» */
  function reorder(S, T, o) {
    const a = S.map(t => hc(t.w, o.tl)), b = T.map(t => hc(t.w, o.tl)), n = a.length, m = b.length, L = [];
    for (let i = 0; i <= n; i++) L.push(new Array(m + 1).fill(0));
    for (let i = n - 1; i >= 0; i--) for (let j = m - 1; j >= 0; j--) L[i][j] = a[i] === b[j] ? L[i + 1][j + 1] + 1 : Math.max(L[i + 1][j], L[i][j + 1]);
    const keep = new Set(), map = {}, used = new Set(); let i = 0, j = 0;
    while (i < n && j < m) { if (a[i] === b[j]) { keep.add(i); map[i] = j; used.add(j); i++; j++ } else if (L[i + 1][j] >= L[i][j + 1]) i++; else j++ }
    for (let x = 0; x < n; x++) if (!keep.has(x)) { const y = b.findIndex((w, k) => w === a[x] && !used.has(k)); map[x] = y; used.add(y) }
    const ops = S.map((t, x) => keep.has(x) ? { t: "m", s: x, k: map[x], st: "ok" } : { t: "m", s: x, k: map[x], st: "ok", mv: 1 });
    const mv = n - keep.size; return { ops, cost: .3 * mv, bad: 0, near: 0, mv, map };
  }
  const mapOf = A => { if (A.map) return A.map; const m = {}; A.ops.forEach(x => { if (x.t === "m" && !x.mv && x.st !== "bad") m[x.s] = x.k; else if (x.mv && x.s !== undefined && x.to !== undefined) m[x.s] = x.to }); return m };
  K.cmp = function (said, answers, o) {
    o = Object.assign({ tl: "de" }, o || {});
    const S = tok(said), V = K.variants(answers, o);
    if (!V.length) return { res: "open", toks: S.map(t => ({ o: t.o, st: "ok" })), miss: [], fixes: [], best: "" };
    if (!S.length) return { res: "bad", toks: [], miss: [], fixes: [], best: V[0].s, vars: V };
    const bag = W => W.map(t => hc(t.w, o.tl)).sort().join(" "), seq = W => W.map(t => hc(t.w, o.tl)).join(" ");
    let B = null;
    V.forEach((v, vi) => { const T = tok(v.s), A = bag(S) === bag(T) && seq(S) !== seq(T) ? reorder(S, T, o) : align(S, T, o);
      A.T = T; A.v = v; A.vi = vi; if (!B || A.cost < B.cost - 1e-9) B = A });
    const T = B.T, toks = S.map(t => ({ o: t.o, st: "ok" })), miss = [], fixes = [];
    let lastS = -1;
    B.ops.forEach(x => {
      if (x.t === "m") { lastS = x.s; const st = x.mv ? "mv" : x.st; toks[x.s].st = st; if (x.why) toks[x.s].why = x.why;
        if (!x.mv && (st === "near" || st === "bad")) fixes.push({ from: S[x.s].o, to: T[x.k].o, why: x.why || (st === "bad" ? "word" : "") }) }
      else if (x.t === "x") { lastS = x.s; toks[x.s].st = x.mv ? "mv" : "x"; if (!x.mv) fixes.push({ from: S[x.s].o, to: "", why: "extra" }) }
      else if (!x.mv) { miss.push({ after: lastS, o: T[x.k].o }); fixes.push({ from: "", to: T[x.k].o, why: "miss" }) }
    });
    const res = B.bad ? "bad" : B.near || B.mv ? "near" : "ok";
    const r = { res, toks, miss, fixes, best: B.v.s, why: B.v.why, vars: V, cost: B.cost };
    if (!B.bad && B.mv) { r.pend = 1; Object.defineProperty(r, "_B", { value: B }); Object.defineProperty(r, "_S", { value: S }); Object.defineProperty(r, "_o", { value: o });
      Object.defineProperty(r, "_map", { value: mapOf(B) }) }
    return r;
  };

  /* порядок слов: ответ — та же фраза, но части переставлены. Каркас (спрягаемый глагол, вторая часть сказуемого, союзы) — на тех же местах */
  function advOnly(r) {                                            // без разборщика: переставлены только наречия и внутри той же части предложения
    const S = r._S, T = r._B.T, M = r._map, seg = (W, i) => W.slice(0, i).filter(t => CONJ.has(t.w)).length;
    const mv = r.toks.map((t, i) => t.st === "mv" ? i : -1).filter(i => i >= 0);
    const segEnd = (W, i) => i === W.length - 1 || CONJ.has(W[i + 1].w), segStart = (W, i) => i === 0 || CONJ.has(W[i - 1].w);
    return mv.length > 0 && mv.every(i => ADV.has(S[i].w) && M[i] !== undefined && M[i] >= 0 && seg(S, i) === seg(T, M[i]) && !segEnd(S, i) && (!segStart(S, i) || segStart(T, M[i])));
  }
  K.order = async function (r, P) {
    if (!r || !r.pend) return r;
    const S = r._S, o = r._o, T = r._B.T, M = r._map;
    let good = false, kern = false;
    if (P && P.analyze) try {
      const end = (/[?!]\s*$/.exec(r.best) || ["."])[0].trim();
      const sS = S.map((t, i) => M[i] !== undefined && M[i] >= 0 ? T[M[i]].o : t.o).join(" ").replace(/^./, c => c.toUpperCase()) + end, sT = T.map(t => t.o).join(" ") + end;
      const [a, b] = await Promise.all([P.analyze(sS, o.tl), P.analyze(sT, o.tl)]);
      if (a && b && a.ch && b.ch) { kern = true;
        const bl = x => x.ch.filter(c => c.r !== "P").map(c => ({ r: c.r, t: tok(c.t).map(z => hc(z.w, o.tl)).join(" ") }));
        const X = bl(a), Y = bl(b), sk = c => /^[VEKB]$/.test(c.r) || CONJ.has(c.t);
        if (X.length === Y.length && X.every((c, i) => sk(c) === sk(Y[i]) && (!sk(c) || c.t === Y[i].t))) {
          const ms = L => L.filter(c => !sk(c)).map(c => c.t).sort().join("|"); good = ms(X) === ms(Y);
        }
      }
    } catch (e) { good = false; kern = false }
    if (!good) good = advOnly(r);                                 // наречие (schon, auch, heute…) внутри той же части — место свободное; разборщик тут бывает строже, чем нужно
    const q = Object.assign({}, r, { pend: 0, toks: r.toks.map(t => Object.assign({}, t)) });
    if (good) { q.toks.forEach(t => { if (t.st === "mv") { t.st = "ok"; t.why = "order" } }); q.order = 1; q.res = q.toks.some(t => t.st === "near") ? "near" : "ok" }
    else { q.res = kern ? "bad" : "near"; q.order = -1 }               // разборщик видит, что сдвинут глагол или союз, — это ошибка порядка
    return q;
  };

  /* слова ученика → html: ошибки красным, почти — жёлтым, не на месте — пунктиром; пропуск — «‸» */
  K.html = function (r, esc) {
    esc = esc || (s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]));
    const mis = {}; (r.miss || []).forEach(m => (mis[m.after] = mis[m.after] || []).push(m.o));
    const cap = (ws) => `<span class="sd-ck-t miss" title="${esc(ws.join(" "))}">‸</span>`;
    let h = mis[-1] ? cap(mis[-1]) + " " : "";
    (r.toks || []).forEach((t, i) => { h += (i ? " " : "") + (t.st === "ok" ? esc(t.o) : `<span class="sd-ck-t ${t.st}">${esc(t.o)}</span>`); if (mis[i]) h += " " + cap(mis[i]) });
    return h;
  };

  if (typeof module !== "undefined" && module.exports) module.exports = K; else root.sdCheck = K;
})(typeof window !== "undefined" ? window : globalThis);
