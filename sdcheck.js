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

  function tok(s, tl) {                // 17.12: «um» — немецкое слово (zieht sich um, um acht), паузой-«эээ» оно только в английском
    const out = [], re = /[\p{L}\p{N}]+(?:['’][\p{L}]+)*(?:-[\p{L}\p{N}]+)*/gu; let m;
    while ((m = re.exec(String(s || "")))) { const w = nw(m[0]); if (FILL.has(w) && !(w === "um" && tl !== "en")) continue; out.push({ o: m[0], w, at: m.index, end: m.index + m[0].length }) }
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
    const add = (s, why) => { const k = tok(s, tl).map(t => t.w).join(" "); if (!k || seen.has(k)) return; seen.add(k); out.push({ s, why }) };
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
    const S = tok(said, o.tl), V = K.variants(answers, o);
    if (!V.length) return { res: "open", toks: S.map(t => ({ o: t.o, st: "ok" })), miss: [], fixes: [], best: "" };
    if (!S.length) return { res: "bad", toks: [], miss: [], fixes: [], best: V[0].s, vars: V };
    const bag = W => W.map(t => hc(t.w, o.tl)).sort().join(" "), seq = W => W.map(t => hc(t.w, o.tl)).join(" ");
    let B = null;
    V.forEach((v, vi) => { const T = tok(v.s, o.tl), A = bag(S) === bag(T) && seq(S) !== seq(T) ? reorder(S, T, o) : align(S, T, o);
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
  /* 17.12: наречие, переставленное без разборщика, не переходит через nicht / kein и не встаёт перед коротким местоимением («ich kann heute ihn …») */
  function advSafe(r, Y) {
    const S = r._S, M = r._map, T = r._B.T, neg = w => /^(nicht|kein\w*|nie|niemals|not|never)$/.test(w);
    // спрягаемый глагол — на том же месте, что в ключе (иначе «hat Oma leider kein Geld», «ich oft verliere Schlüssel»)
    const V = Y && Y.find(c => c.r === "V" && !c.c);
    if (V) { const vT = T.findIndex(z => z.w === V.w.split(" ")[0]), vS = S.findIndex(z => z.w === V.w.split(" ")[0]); if (vT < 0 || vS !== vT) return false }
    // частица (schon, noch, doch…) не уходит в самый конец, если в ключе она стояла не там
    const lastS = S.length - 1, lastT = T.length - 1;
    if (S[lastS] && PART.has(S[lastS].w) && !(T[lastT] && T[lastT].w === S[lastS].w)) return false;
    return r.toks.every((t, i) => { if (t.st !== "mv") return true;
      const k = M[i]; if (k === undefined || k < 0) return false;
      const nS = S.findIndex(z => neg(z.w)), nT = T.findIndex(z => neg(z.w));
      if (nS >= 0 && nT >= 0 && (i < nS) !== (k < nT)) return false;
      const nx = S[i + 1]; if (nx && PRON1.has(nx.w) && !(T[k + 1] && T[k + 1].w === nx.w)) return false;
      return true });
  }
  function advOnly(r) {                                            // без разборщика: переставлены только наречия и внутри той же части предложения
    const S = r._S, T = r._B.T, M = r._map, seg = (W, i) => W.slice(0, i).filter(t => CONJ.has(t.w)).length;
    const mv = r.toks.map((t, i) => t.st === "mv" ? i : -1).filter(i => i >= 0);
    const segEnd = (W, i) => i === W.length - 1 || CONJ.has(W[i + 1].w), segStart = (W, i) => i === 0 || CONJ.has(W[i - 1].w);
    return mv.length > 0 && mv.every(i => ADV.has(S[i].w) && M[i] !== undefined && M[i] >= 0 && seg(S, i) === seg(T, M[i]) && !segEnd(S, i) && (!segStart(S, i) || segStart(T, M[i])));
  }
  /* 17.12 (просьба преподавателя: «учитывались все возможные варианты»). Другой верный порядок частей, которого нет в ключе.
     X, Y — части предложения ученика и ключа от разборщика ({r: роль, t: слова, c: 1 — придаточное}). Верно, если:
     — те же части с теми же ролями (подлежащее осталось подлежащим: «Lena lädt Paul» ≠ «Paul lädt Lena»);
     — придаточное (weil, wenn, dass…) целиком и без изменений — в начале или в конце;
     DE: спрягаемый глагол — второй: перед ним одна часть (не nicht, не частица, не возвратное местоимение, не вторая часть сказуемого) или придаточное;
         вторые части сказуемого (an, anrufen, gegeben) — в конце, в том же порядке; середина — в порядке ключа, а бывшая первая часть ключа
         встаёт в середину перед nicht и не раньше коротких местоимений (Heute dusche ich nicht → Ich dusche heute nicht);
     EN: порядок ключа, только придаточное или слово времени (today, on Monday) — из начала в конец или наоборот. */
  const PRON1 = new Set("ich du er sie es wir ihr man mich dich ihn uns euch mir dir ihm ihnen sich i you he she it we they me him her us them".split(" "));
  const PART = new Set("schon noch doch ja mal eben halt wohl denn auch nur leider sehr".split(" "));      // не уходят в конец
  const FOC = new Set("auch nur sogar erst fast gar selbst even only just".split(" "));        // частицы, которые держатся за следующую часть
  const REFL = { ich: ["mich", "mir"], du: ["dich", "dir"], wir: ["uns"], ihr: ["euch"] };
  function topo(X, Y, tl, end) {
    const key = c => c.r + ":" + c.t, bag = L => L.map(key).sort().join("|");
    // определение в родительном падеже или с von — вместе со своим существительным («die Schwester meiner Freundin», «das Schloss des Königs»):
    // разборщик иногда делит их на две части, и тогда «die Schwester … meiner Freundin» проходило бы как перестановка
    const GEN = /^(des|der|eines|einer|meines|meiner|deines|deiner|seines|seiner|ihres|ihrer|unseres|unserer|eures|eurer|dieses|dieser|von|vom) /;
    const glue = L => L.reduce((A, c) => { const p = A[A.length - 1];
      if (p && tl !== "en" && /^[SO]$/.test(p.r) && p.c === c.c && !PRON1.has(p.w) && /^[SOLX]$/.test(c.r) && GEN.test(c.w)) A[A.length - 1] = { r: p.r, t: p.t + " " + c.t, w: p.w + " " + c.w, c: p.c, cb: p.cb };
      else A.push(c); return A }, []);
    X = glue(X); Y = glue(Y);
    if (X.length !== Y.length || bag(X) !== bag(Y)) return null;                       // разборщик поделил по-разному — решает advOnly
    // 24.12 (de89_U12 2.5: «…, sonst ich verpasse …», «…, trotzdem Jana geht …» проходили как «верно»): два главных через запятую без союза
    // (sonst, trotzdem, deshalb, dann…) — каждое по своим правилам; раньше второе считалось серединой первого и глагол в нём мог стоять где угодно
    const mainAt = L => { for (let i = 1; i < L.length; i++) { if (!L[i].cb || L[i].c) continue;
        const b = L.slice(i), j = b.findIndex((c, k) => k > 0 && c.cb), b1 = j < 0 ? b : b.slice(0, j);
        if (L.slice(0, i).some(c => c.r === "V" && !c.c) && b1.some(c => c.r === "V" && !c.c)) return i }
      return -1 };
    const cy = tl !== "en" ? mainAt(Y) : -1;
    if (cy > 0) { let cx = mainAt(X);
      if (cx < 0 && X.length === Y.length && bag(X.slice(0, cy)) === bag(Y.slice(0, cy))) cx = cy;
      if (cx < 0) return false;
      const same = (A, B) => A.map(key).join("|") === B.map(key).join("|");
      const ok1 = same(X.slice(0, cx), Y.slice(0, cy)) || topo(X.slice(0, cx), Y.slice(0, cy), tl, ".");
      const ok2 = same(X.slice(cx), Y.slice(cy)) || topo(X.slice(cx), Y.slice(cy), tl, end);
      return !!(ok1 && ok2) }
    // два главных (und, aber, oder): первое — по этим правилам, всё начиная с союза — как в ключе («… und gratuliere ihr», «…, aber sehr hilfsbereit»)
    const ky = Y.findIndex(c => c.r === "K" && !c.c);
    if (ky >= 0) { const kx = X.findIndex(c => c.r === "K" && !c.c);
      if (kx < 0 || X.slice(kx).map(key).join("|") !== Y.slice(ky).map(key).join("|")) return false;
      if (X.slice(0, kx).map(key).join("|") === Y.slice(0, ky).map(key).join("|")) return true;
      return topo(X.slice(0, kx), Y.slice(0, ky), tl, /[?]/.test(end || "") ? "?" : ".") }
    const split = L => { const s = L.map((c, i) => c.c ? i : -1).filter(i => i >= 0);
      if (!s.length) return { sub: [], main: L, at: 0 };
      if (s[s.length - 1] - s[0] + 1 !== s.length) return null;                        // придаточное разорвано
      if (s[0] !== 0 && s[s.length - 1] !== L.length - 1) return null;                 // придаточное — только в начале или в конце
      return { sub: L.slice(s[0], s[s.length - 1] + 1), main: L.filter(c => !c.c), at: s[0] === 0 ? -1 : 1 } };
    const x = split(X), y = split(Y); if (!x || !y) return false;
    if (x.sub.map(key).join("|") !== y.sub.map(key).join("|")) return false;
    if (tl === "en") {
      if (/[?!]/.test(end || "")) return false;                                          // английский вопрос / просьба — только порядок ключа
      if (Y.some(c => c.r === "V" && /^(is|are|was|were|am|be|s|re|m)$/.test(c.w)) && !x.sub.length) return false;
      const strip = L => { const m = L.slice(); if (m.length > 2 && m[0].r === "T") m.push(m.shift()); return m.map(key).join("|") };
      return strip(x.main) === strip(y.main) || x.main.map(key).join("|") === y.main.map(key).join("|");
    }
    const vi = L => L.findIndex(c => c.r === "V");
    const yv = vi(y.main), xv = vi(x.main); if (yv < 0 || xv < 0 || key(x.main[xv]) !== key(y.main[yv])) return false;
    // сколько частей перед глаголом: 1 — повествовательное (V2), 0 — вопрос «да / нет» и повелительное (глагол первый), W — вопрос со словом (Wann rufst du …)
    const pre = y.at === -1 ? 0 : yv;
    if (pre > 1) return false;
    const wq = pre === 1 && (y.main[0].r === "W" || /[?]/.test(end || ""));         // вопрос со словом: первая часть (Wann, Mit welchem Bus) — на месте
    if (x.at !== y.at && (pre !== 1 || wq)) return false;                                  // придаточное двигается только в повествовательном
    if (x.at === -1 ? xv !== 0 : xv !== pre) return false;
    if (wq && key(x.main[0]) !== key(y.main[0])) return false;
    if (pre === 0 && y.at !== -1 && xv !== 0) return false;
    // вторая часть сказуемого в конце: E, второй глагол — и одно слово в конце ключа (schön, warm, gefahren, um), если это не наречие и не местоимение
    const tail = L => { let k = L.length; while (k > 0 && (L[k - 1].r === "E" || (L[k - 1].r === "V" && k - 1 > vi(L)))) k--; return k };
    let ye = tail(y.main); const lastW = ye > yv + 1 ? y.main[ye - 1] : null;
    if (lastW && lastW.w.split(" ").length === 1 && /^\p{Ll}/u.test(lastW.w) && !ADV.has(lastW.t) && !PRON1.has(lastW.w) && !/^(nicht|kein\w*)$/.test(lastW.w) && !FOC.has(lastW.w)) ye--;
    else if (lastW && /(^| )(als|wie) /.test(lastW.w)) ye--;
    else if (lastW && /^(zum|zur|nach|ins|ans|aufs|in den|in die|an den|an die|auf den|auf die) /.test(lastW.w + " ") && ye - 1 > yv + 1) ye--;
    const xe = x.main.length - (y.main.length - ye);
    if (xe < 0 || x.main.slice(xe).map(key).join("|") !== y.main.slice(ye).map(key).join("|")) return false;   // вторые части сказуемого — в конце, как в ключе
    if (x.main.slice(0, xe).some(c => c.r === "E") || y.main.slice(0, ye).some(c => c.r === "E")) return false;
    const F = x.at === -1 || pre === 0 ? null : x.main[0], v0 = y.at === -1 || pre === 0 ? null : y.main[0];
    if (wq && F) { /* вопросительное слово на месте */ }
    const S = y.main.find(c => c.r === "S"), sp = S ? S.w : "";
    const bad1 = c => c.r === "N" || c.r === "V" || c.r === "E" || (c.w.split(" ").length === 1 && FOC.has(c.w)) || /\b(nicht|kein\w*|nie|niemals)\b/.test(c.w) ||
      c.w === "sich" || (REFL[sp] || []).includes(c.w) || (c.w === "es" && c.r === "O");          // es-дополнение первым не встаёт («Es hat Sabine … geschenkt»)
    if (F && key(F) !== (v0 ? key(v0) : "") && bad1(F)) return false;
    const MY = y.main.slice(yv + 1, ye), MX = x.main.slice(xv + 1, xe);
    const isN = c => c.r === "N" || /\b(nicht|kein\w*|nie|niemals)\b/.test(c.w), pr = c => c.w.split(" ").length === 1 && PRON1.has(c.w);
    if (F && v0 && key(F) !== key(v0)) { const nY = MY.findIndex(isN), fY = MY.findIndex(c => key(c) === key(F)); if (nY >= 0 && fY > nY) return false }   // «nicht am Montag» — не вперёд
    const want = (v0 && (!F || key(F) !== key(v0)) ? [v0] : []).concat(MY.filter(c => !F || key(c) !== key(F) || (v0 && key(F) === key(v0))));
    if (F && v0 && key(F) === key(v0)) { /* та же первая часть */ }
    if (MX.length !== want.length || bag(MX) !== bag(want)) return false;
    // середина: местами можно менять, но (а) ничего не переходит через nicht, (б) короткие местоимения — раньше остальных (кроме подлежащего),
    // (в) частица (sogar, auch, nur…) — прямо перед той же частью, что в ключе
    const side = (L, c) => { const n = L.findIndex(isN); return n < 0 ? 0 : L.indexOf(c) < n ? -1 : L.indexOf(c) > n ? 1 : 0 };
    const byKey = (L, c) => L.find(z => key(z) === key(c));
    for (const c of MX) { if (isN(c)) continue; const w = byKey(want, c); if (side(MX, c) !== side(want, w)) return false }
    for (let i = 0; i < MX.length; i++) if (pr(MX[i]) && MX.slice(0, i).some(c => !pr(c) && c.r !== "S")) {     // бывшая первая часть ключа — не раньше местоимения
      const wi = MY.findIndex(z => key(z) === key(MX[i])); if (wi < 0 || !MY.slice(0, wi).some(c => !pr(c) && c.r !== "S")) return false }
    // короткие местоимения — в том же порядке, что в ключе, подлежащее-местоимение — первым из них (zieht sie sich, не zieht sich sie)
    const prs = L => L.filter(pr).map(key).join("|"), wantP = want.filter(pr);
    if (prs(MX) !== prs(want) && !(S && pr(S) && prs(MX) === [S].concat(wantP.filter(c => key(c) !== key(S))).map(key).join("|"))) return false;
    if (S && !pr(S)) { const sx = MX.findIndex(c => key(c) === key(S));
      if (sx >= 0) { const sy = MY.findIndex(c => key(c) === key(S));
        if (sy >= 0) { for (let i = 0; i < MX.length; i++) { const c = MX[i]; if (i === sx || !MY.some(z => key(z) === key(c)) || pr(c)) continue;   // местоимение — и до подлежащего («hat es Sabine»)
            const j = MY.findIndex(z => key(z) === key(c)); if ((i < sx) !== (j < sy)) return false } }
        else if (MX.slice(0, sx).some(c => !pr(c))) return false } }
    // бывшая первая часть ключа (Seit zehn Minuten) — после подлежащего (Unter dem Bett sucht mein Bruder seit zehn Minuten …)
    if (v0 && F && key(F) !== key(v0) && S && !pr(S) && key(S) !== key(v0) && key(S) !== key(F)) {
      const kv = MX.findIndex(c => key(c) === key(v0)), ks = MX.findIndex(c => key(c) === key(S)); if (ks >= 0 && kv >= 0 && kv < ks) return false }
    if (MX.length && PART.has(MX[MX.length - 1].w) && !(MY.length && key(MY[MY.length - 1]) === key(MX[MX.length - 1])) && MX.length > 1) return false;
    const foc = L => L.map((c, i) => c.w.split(" ").length === 1 && FOC.has(c.w) ? c.w + ">" + (L[i + 1] ? key(L[i + 1]) : "") : null).filter(Boolean).sort().join("|");
    if (foc(MX) !== foc(want)) return false;
    return true;
  }
  K.topo = topo;
  /* 17.12: запятые на границах придаточных — как в ключе: кусок ключа между запятыми ищется в ответе целиком, по краям ставится запятая */
  function commas(s, ref) {
    const W = x => x.toLowerCase().replace(/[.,!?;:]/g, " ").split(/\s+/).filter(Boolean);
    const w = s.replace(/[.!?]\s*$/, "").replace(/,/g, " ").split(/\s+/).filter(Boolean), lw = w.map(x => W(x)[0] || ""), end = (/[.!?]\s*$/.exec(s) || [""])[0];
    const cut = new Set();
    String(ref).replace(/[.!?]\s*$/, "").split(",").map(W).filter(g => g.length && g.length < lw.length).forEach(g => {
      for (let i = 0; i + g.length <= lw.length; i++) if (g.every((z, k) => lw[i + k] === z)) { if (i > 0) cut.add(i - 1); if (i + g.length < lw.length) cut.add(i + g.length - 1); break }
    });
    return w.map((x, i) => cut.has(i) ? x + "," : x).join(" ") + end;
  }
  K.order = async function (r, P) {
    if (!r || !r.pend) return r;
    const S = r._S, o = r._o, T = r._B.T, M = r._map;
    let good = false, kern = false;
    if (P && P.analyze) try {
      const end = (/[?!]\s*$/.exec(r.best) || ["."])[0].trim();
      let sS = S.map((t, i) => M[i] !== undefined && M[i] >= 0 && !(M[i] === 0 && i > 0) ? T[M[i]].o : M[i] === 0 && i > 0 && /^\p{Lu}/u.test(T[0].o) && !/^\p{Lu}/u.test(t.o) ? T[0].o.toLowerCase() : t.o).join(" ").replace(/^./, c => c.toUpperCase()) + end, sT = T.map(t => t.o).join(" ") + end;
      sS = commas(sS, r.best || sT); sT = commas(sT, r.best || sT);
      const [a, b] = await Promise.all([P.analyze(sS, o.tl), P.analyze(sT, o.tl)]);
      if (a && b && a.ch && b.ch) { kern = true;
        // 17.12: часть, которая по разбору зависит от существительного соседней части (nmod: «einen Paten aus der Oberstufe», «die Schwester meiner Freundin»;
        // сравнение «besser als die Stadt»), склеивается с ней — переставлять их по отдельности нельзя
        const dep = an => { try {
          const p = an.p, W = p.w, T = p.toks, s = an.s; let cur = 0;
          const spans = an.ch.map(c => { const i = s.indexOf(c.t, cur); if (i < 0) return null; cur = i + c.t.length; return [i, cur] });
          if (spans.some(x => !x)) return an.ch;
          const at = W.map(x => { const t = T[x.tok]; return t ? t.a : -1 });
          const blk = W.map((x, k) => spans.findIndex(([a, b]) => at[k] >= a && at[k] < b));
          const out = []; an.ch.forEach((c, ci) => {
            const mine = W.map((x, k) => k).filter(k => blk[k] === ci), root = mine.filter(k => blk[W[k].h - 1] !== ci);
            const prev = out[out.length - 1], pi = prev ? prev._i : -1;
            const first = W[mine[0]], startsOk = first && (first.up === "ADP" || /^(als|wie)$/i.test(first.f) || /^(des|der|eines|einer|meines|meiner|deines|deiner|seines|seiner|ihres|ihrer|unseres|unserer|eures|eurer|dieses|dieser)$/i.test(first.f));
            const glue = startsOk && prev && c.r !== "P" && prev.r !== "P" && !/^[VEKBN]$/.test(c.r) && !/^[VEKBNP]$/.test(prev.r) && root.length === 1 &&
              blk[W[root[0]].h - 1] === pi && /^(nmod|appos|obl|advmod|amod|acl)/.test(W[root[0]].rel) &&
              (/^nmod|^appos|^acl/.test(W[root[0]].rel) || /^(als|wie)\b/i.test(c.t)) && W[W[root[0]].h - 1] && /^(NOUN|PROPN|ADJ|PRON)$/.test(W[W[root[0]].h - 1].up);
            if (glue) { prev.t += " " + c.t; prev._j = ci }
            else out.push(Object.assign({}, c, { _i: ci }));
            if (glue) prev._i = ci;
          });
          return out } catch (e) { return an.ch } };
        a.ch = dep(a); b.ch = dep(b);
        // 24.12: cb — перед частью стоит запятая (граница двух главных: «…, sonst verpasse ich …»)
        const bl = x => x.ch.map((c, i, L) => ({ c, cb: i > 0 && L[i - 1].r === "P" && L[i - 1].t === "," })).filter(z => z.c.r !== "P")
          .map(({ c, cb }) => ({ r: c.r, t: tok(c.t, o.tl).map(z => hc(z.w, o.tl)).join(" "), w: tok(c.t, o.tl).map(z => z.w).join(" "), c: c.c ? 1 : 0, cb: cb ? 1 : 0 }));
        const X = bl(a), Y = bl(b), sk = c => /^[VEKB]$/.test(c.r) || CONJ.has(c.t);
        // 23.12 (de47_U7 2.5: «Es hat Sabine … geschenkt» проходило как «верно»): в «Sabine hat es …», «Kurz vor … hat Sabine es …» разборщик называет es подлежащим,
        // а имя — дополнением. Перед es (S) — одно имя (O): на самом деле наоборот; меняем роли в обеих фразах
        try { const W = (b.p && b.p.w) || [], j = Y.findIndex(c => c.r === "S" && c.w === "es"), vy = Y.findIndex(c => c.r === "V");
          const nn = c => c && c.r === "O" && c.w.split(" ").length === 1 && !PRON1.has(c.w) && W.some(x => x.f && x.f.toLowerCase() === c.w && x.up === "PROPN");
          const k = j < 0 ? -1 : vy === 1 && j === 2 ? 0 : j - 1 > vy ? j - 1 : -1;   // «Sabine hat es …», «… hat Sabine es»; только имя: «Kuchen gibt es» — нет
          if (k >= 0 && (k === 0 || k > vy) && nn(Y[k]) && Y.filter(c => c.r === "S").length === 1) {
            const n = Y[k].t; [X, Y].forEach(L => L.forEach(c => { if (c.r === "O" && c.t === n) c.r = "S"; else if (c.r === "S" && c.w === "es") c.r = "O" })) } } catch (e) { }
        const ques = false;                                                  // 17.12: прежнее правило («каркас на месте, остальное как угодно») больше не нужно
        if (ques && X.length === Y.length && X.every((c, i) => sk(c) === sk(Y[i]) && (!sk(c) || c.t === Y[i].t))) {
          const ms = L => L.filter(c => !sk(c)).map(c => c.t).sort().join("|"); good = ms(X) === ms(Y);
        }
        // 17.12: немецкое повествовательное — по правилам порядка (topo): другие верные порядки — да («Weil …, ruft …», «Den Techniker ruft …»),
        // «nicht kommt der Elektriker …», «Mich ziehe ich …», «… nicht am Montag …» — нет (раньше проходили: каркас на месте, остальное — как угодно)
        let tp = null;
        // разбор, которому нельзя верить: существительное с большой буквы помечено прилагательным («Meine Schwester Geburtstag» как одна часть)
        const shaky = an => an.p && an.p.w.some((x, k) => k > 0 && x.xp === "ADJA" && /^\p{Lu}/u.test(x.f));
        if (!good && !ques && !shaky(a) && !shaky(b)) { tp = topo(X, Y, o.tl, end); good = !!tp }
        if (!good && tp === null) good = o.tl !== "en" && advOnly(r) && advSafe(r, Y);
        // 21.12 (de96_U14 2.5: «Bitte legt eure nassen Handtücher nicht auf meine Liege» — «неверно»): bitte перед немецким наказом — тоже верно.
        // Сравниваем обе фразы без bitte: остальные части — по тем же правилам
        const bt = L => L.filter(t => t.w === "bitte").length, noB = L => L.filter(t => t.w !== "bitte").map(t => t.o).join(" ");
        if (!good && o.tl !== "en" && end !== "?" && S[0].w === "bitte" && bt(S) === 1 && bt(T) === 1 && T[0].w !== "bitte" && Y[0] && Y[0].r === "V") {
          const r1 = K.cmp(noB(S), [noB(T) + end], o), r2 = r1 && r1.pend ? await K.order(r1, P) : r1; good = !!(r2 && r2.res === "ok") }
        if (K.dbg) K.dbg({ sS, sT, X, Y, good, tp });
        kern = "topo";                                                     // при разборщике решают правила порядка; «наречие куда угодно» (advOnly) — только без него
      }
    } catch (e) { good = false; kern = false }
    if (!good && kern !== "topo") good = advOnly(r);              // наречие (schon, auch, heute…) внутри той же части — место свободное; разборщик тут бывает строже, чем нужно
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
