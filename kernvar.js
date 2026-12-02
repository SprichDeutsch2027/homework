/* Sprich-Kern · генератор вариантов (шаг 5 плана «свой языковой движок»; HANDOFF, раздел 31).
   По разбору parse.js (блоки курса + дерево UD + признаки слова) и формам morph.js перестраивает предложение:
     DE: inv (другой порядок), yn / wq (вопрос да-нет / с W-словом), ans (ответ «Ja, …» / «Nein, …»), neg / pos (nicht · kein / без отрицания),
         perf · praet · praes · fut (время), modal, dass / ob / wind (придаточное), denn / deshalb (вместо weil), pass (пассив),
         simple (без второстепенного), sie / du (просьба на «Вы» / на «ты»), impq (просьба вопросом)
     EN: inv, yn, wq, ans, neg, pos, past · pres · perf · fut · cont, modal, think / know (придаточное), pass, simple
   Каждый вариант проверяется обратным разбором (parse.js + kerngr.js): нужная тема есть, подлежащее и дополнения на своих местах, глагол согласован.
     await sdVar.variants(a, tl, env) → [{op, k, s, gr: [темы], why: {ru, uk}}]     (все варианты, прошедшие проверку)
     await sdVar.pick(a, tl, env, n)  → до n разных вариантов для «Варіантів» (k: simple | complex | other)
       a — sdParse.analyze(s, tl); env = {M: sdMorph, load: загрузчик morph, P: sdParse, pload: загрузчик весов parse.js, G: sdGram}
   Без env.M — только перестановки (inv, yn без смены лица, wq, neg с nicht, simple); без env.P — без проверки (не показывать ученику).
   Замер — node tools/kern/var_eval.js. */
(function (root) {
  "use strict";
  const V = {};
  const lo = s => (s || "").toLowerCase();
  const cap = s => s ? s[0].toUpperCase() + s.slice(1) : s;
  const set = s => new Set(s.split(" "));
  const PN = ["fs", "ss", "ts", "fp", "sp", "tp"];
  const nw = (f, x) => Object.assign({ f, o: null }, x || {});          // новое слово
  const cpw = w => Object.assign({}, w);
  const WD = u => u.sub ? u.ws : u.b.ws;                                   // слова единицы
  const NAT = w => /^[A-Z][a-z]+(ish|an|ese|ch|ian|ean|ic)$/.test(w.f) && w.o && /^(ADJ|PROPN)$/.test(w.o.up) || w.o && /^NNPS?$/.test(w.o.xp);

  /* ================= модель: блоки → части предложения ================= */
  function build(a, tl) {
    const p = a.p; if (!p || !a.ch || !p.w.length) return null;
    const head = a.off ? a.s.slice(0, a.off) : "";
    const B = [];
    for (const c of a.ch) {
      if (!c.k) continue;                                                  // имя говорящего «Lena:»
      const ws = [];
      for (const k of c.k) { const wd = p.w.filter(x => x.tok === k); wd.forEach((x, j) => ws.push({ f: x.f, o: x, tok: k, g: wd.length > 1 ? k : -1, tt: p.toks[k].t })) }
      if (ws.length) B.push({ r: c.r, c: !!c.c, ws });
    }
    if (!B.length) return null;
    if (tl === "en") for (let i = 0; i < B.length; i++) { const b = B[i]; if (b.r !== "V") continue;
      const sj = b.ws.findIndex(w => w.o && /^nsubj/.test(w.o.rel)); if (sj < 0) continue;
      const S = { r: "S", c: b.c, ws: b.ws.slice(0, sj + 1) }, Vb = { r: "V", c: b.c, ws: b.ws.slice(sj + 1) }; if (!Vb.ws.length) continue;
      const CL = { "'m": "am", "'re": "are", "'ve": "have", "'ll": "will", "'d": "would" };
      Vb.ws.forEach(w => { const f = lo(w.f).replace(/[’‘]/g, "'"); if (CL[f]) { w.f = CL[f]; w.g = -1 } else if (f === "'s") { w.f = "is"; w.g = -1 } });
      S.ws.forEach(w => { if (w.g >= 0 && Vb.ws.length) w.g = -1 });
      B.splice(i, 1, S, Vb); i++ }
    if (tl === "en") for (const b of B) for (const w of b.ws) if (w.o && /^(VBZ|VBP|MD)$/.test(w.o.xp) && /^['’]/.test(w.f)) { const f = lo(w.f).replace(/’/g, "'"); w.f = { "'m": "am", "'re": "are", "'ve": "have", "'ll": "will", "'d": "would", "'s": "is" }[f] || w.f; w.g = -1 }
    // ненадёжный разбор — не перестраиваем: слабая связь, приложение без запятой, именная группа, разорванная на два блока
    const W = p.w, cont = W.filter(x => x.up !== "PUNCT");
    if (cont.some(x => (x.p != null && x.p < 0.2)) || W.some(x => /^(appos|dep|flat|reparandum)$/.test(x.rel) && !(W[x.h - 1] && (W[x.h - 1].up === "PROPN" || /^(Herr|Frau|Herrn|Doktor|Dr\.|Professor|Prof\.|Onkel|Tante|Mr\.?|Mrs\.?|Ms\.?|Dr)$/.test(W[x.h - 1].f))) && !W.some(y => y.f === "," && y.i < x.i && y.i > Math.min(x.h, x.i)))) return null;
    // предложная группа при существительном (ein Buch | über Sterne) — один блок с ним; блок из одних артиклей — разбор сломан
    for (let i = 1; i < B.length; i++) { const a0 = B[i - 1], b0 = B[i]; if (a0.r === "P" || b0.r === "P" || a0.c !== b0.c || /^[VEKB]$/.test(a0.r) || /^[VEKBW]$/.test(b0.r)) continue;
      const ids = new Set(b0.ws.map(w => w.o && w.o.i)), top = b0.ws.filter(w => w.o && !ids.has(w.o.h)), inA = new Set(a0.ws.map(w => w.o && w.o.i));
      if (top.length === 1 && inA.has(top[0].o.h) && /^(nmod|nmod:poss|acl|appos|amod|nummod)/.test(top[0].o.rel) && a0.ws.some(w => w.o && /^(NOUN|PROPN|PRON|NUM)$/.test(w.o.up))) { a0.ws.push(...b0.ws); B.splice(i, 1); i-- } }
    for (const b of B) if (/^[OS]$/.test(b.r) && b.ws.every(w => w.o && /^(DET|ADJ|NUM)$/.test(w.o.up)) && b.ws.some(w => w.o.up === "DET") && b.ws.length < 3) return null;
    for (const b of B) if (b.r === "T" && b.ws.filter(w => w.o && w.o.up === "NOUN").length >= 2 && !b.ws.some(w => w.o && /^(ADP|CCONJ)$/.test(w.o.up))) return null;   // «den ganzen Morgen Tee» — дополнение попало в блок времени
    if (W.some(x => x.up === "PRON" && /^(PPER|PRP)$/.test(x.xp) && x.rel === "det")) return null;
    for (const b of B) if (b.r !== "B" && b.r !== "P" && b.ws.every(w => w.o && (w.o.up === "ADP" || w.o.up === "PUNCT")) && !(tl === "de" && b.r === "E")) return null;
    if (!B.some(b => b.r === "V" && b.ws.some(w => w.o && (tl === "de" ? /(FIN|IMP)$/ : /^(VBZ|VBP|VBD|MD|VB)$/).test(w.o.xp)))) return null;
    // первое слово: строчная, если это не имя / существительное / I
    const w0 = B[0].ws[0]; let formal = false;
    if (tl === "de") formal = p.w.some((x, i) => i > 0 && x.f === "Sie" && x.up === "PRON") || p.w.some((x, i) => i > 0 && /^(Ihnen|Ihr|Ihre|Ihren|Ihrem|Ihrer|Ihres)$/.test(x.f));
    const w1 = B[0].ws[1] || (B[1] && B[1].ws[0]);
    if (w0 && w0.o && !(tl === "de" ? /^(NOUN|PROPN)$/ : /^(PROPN)$/).test(w0.o.up) && !(tl === "en" && (NAT(w0) || w1 && w1.o && w1.o.up === "PROPN" && w0.o.up === "NOUN")) && !(tl === "en" && w0.f === "I") && !(tl === "de" && w0.f === "Sie" && formal)) {
      const keep = tl === "de" && w0.f === "Sie" && B.some(b => b.r === "V" && !b.c && /en$/.test(b.ws[0].f) && !/^(sind)$/.test(b.ws[0].f) && !(b.ws[0].o && b.ws[0].o.ft && b.ws[0].o.ft.Tense === "Past") && !/te[n]$/.test(b.ws[0].f));
      if (!keep) { w0.f = lo(w0.f); w0.tt = w0.g >= 0 ? lo(w0.tt) : w0.tt; if (w0.g >= 0) B[0].ws.filter(x => x.g === w0.g).forEach(x => x.tt = lo(x.tt)) }
      else formal = true;
    }
    return { tl, p, head, B, formal, s: a.s };
  }
  /* предложение → {pre, V, mid, E, post, end, S} — только одна главная часть, придаточные целиком */
  function clause(m) {
    const B = m.B; let i = 0, j = B.length - 1; const headB = [];
    while (i + 1 < B.length && B[i].r === "X" && !B[i].c && B[i + 1].r === "P" && /^[,:]$/.test(B[i + 1].ws[0].f) && B[i].ws.length <= 3) { headB.push(B[i], B[i + 1]); i += 2 }
    let end = ".";
    if (B[j].r === "P" && /^[.!?]$/.test(B[j].ws[0].f)) { end = B[j].ws[0].f; j--; if (end === "." && j >= 0 && /^\d+$/.test(B[j].ws[B[j].ws.length - 1].f) && m.tl === "de") return null }
    else if (B[j].r === "P") return null;
    const body = B.slice(i, j + 1), U = []; let pc = 0;
    for (let k = 0; k < body.length; k++) {
      const b = body[k]; const hadC = pc; if (b.r !== "P") pc = 0;
      if (b.r === "P") { if (b.ws[0].f !== ",") return null; pc = 1;
        const prevSub = U.length && U[U.length - 1].sub, nextSub = body[k + 1] && body[k + 1].c; if (prevSub) U[U.length - 1].ac = 1;
        if (!prevSub && !nextSub) { if (m.tl === "en" && U.length && !U.some(u => u.r === "V") && body[k + 1] && body[k + 1].r === "S") { U[U.length - 1].comma = 1; continue } return null } continue }
      if (b.c) { const last = U[U.length - 1]; if (last && last.sub && !last.closed && !(b.r === "B" && last.bs.length)) { last.bs.push(b); last.ws.push(...b.ws) } else U.push({ sub: 1, bs: [b], ws: [...b.ws], nopc: m.tl === "en" && !hadC && k > 0 ? 1 : 0 }); continue }
      if (U.length && U[U.length - 1].sub) U[U.length - 1].closed = 1;
      if (b.r === "K") return null;
      U.push({ b, r: b.r });
    }
    U.forEach(u => { if (u.sub) { delete u.closed; u.kind = subKind(u) } });
    const vs = U.filter(u => !u.sub && u.r === "V"); if (vs.length !== 1) return null;
    const vi = U.indexOf(vs[0]), pre = U.slice(0, vi), aft = U.slice(vi + 1);
    if (m.tl === "de") { const lastM = aft.filter(u => !u.sub).pop();
      aft.forEach(u => { if (u.sub || u.r === "E") return; const ws = u.b.ws;
        if (ws.length === 1 && ws[0].o && (ws[0].o.xp === "PTKVZ" || ws[0].o.rel === "compound:prt")) { u.r = "E"; u.b.r = "E" }
        else if (u === lastM && ws.length === 1 && ws[0].o && /^V[VAM](PP|INF)$/.test(ws[0].o.xp) && /^(root|xcomp)$/.test(ws[0].o.rel)) { u.r = "E"; u.b.r = "E" } }) }
    let advV = [], notU = null, vgU = null, bad = 0;
    if (m.tl === "en") {
      let run = true; const adv1 = u => !u.sub && u.b.ws.length === 1 && u.b.ws[0].o && /^(ADV|PART)$/.test(u.b.ws[0].o.up);
      aft.forEach((u, k) => { if (u.sub) { run = false; return } if (u.r === "S" && run) return;
        if (u.r === "E") { if (!run || !u.b.ws.every(w => w.o && /^(VB|VBG|VBN|TO)$/.test(w.o.xp))) { u.r = "M"; u.b.r = "M"; run = false; return }
          const ti = u.b.ws.findIndex(w => w.o && w.o.xp === "TO"); if (ti === u.b.ws.length - 1) bad = 1; if (ti > 0) { const rest = u.b.ws.splice(ti); u.inf = { b: { r: "O", ws: rest }, r: "O" } } return }
        if (run && adv1(u) && aft.slice(k + 1).some(x => !x.sub && x.r === "E" && x.b.ws.every(w => w.o && /^(VB|VBG|VBN|TO)$/.test(w.o.xp)))) { advV.push(u); return }
        if (run && adv1(u) && /^not$/i.test(u.b.ws[0].f)) { advV.push(u); return }
        run = false });
      const si = pre.findIndex(u => !u.sub && u.r === "S");
      if (si >= 0) { const pv = pre.slice(si + 1); if (pv.some(u => !adv1(u))) return null; advV = [...pv, ...advV]; pre.splice(si + 1) }
      if (bad) return null;
      notU = advV.find(u => /^not$/i.test(u.b.ws[0].f)) || null;
      vgU = U.filter(u => u === vs[0] || advV.includes(u) || !u.sub && u.r === "E" && aft.includes(u));
      advV = advV.filter(u => u !== notU);
    }
    let lastE = -1; aft.forEach((u, k) => { if (!u.sub && u.r === "E") lastE = k });
    const E = aft.filter(u => !u.sub && u.r === "E"), mid = [], post = [];
    aft.forEach((u, k) => { if (!u.sub && u.r === "E") { if (u.inf) mid.push(u.inf); return } if (advV.includes(u) || u === notU) return; if (lastE >= 0 && m.tl === "de" ? k > lastE : u.sub && aft.slice(k).every(x => x.sub)) post.push(u); else mid.push(u) });
    if (mid.some(u => u.sub)) return null;                                // придаточное посреди — не трогаем
    const Ss = [...pre, ...mid].filter(u => !u.sub && u.r === "S"); if (Ss.length > 1) return null;
    return { headB, pre, V: vs[0], mid, E, post, end, S: Ss[0] || null, advV, notU, vgU };
  }
  function subKind(u) { const f = lo(u.ws[0].f), w = u.ws[0].o;
    if (/^(dass|ob)$/.test(f)) return f;
    if (/^(weil|wenn|als|obwohl|nachdem|bevor|damit|während|sobald|seitdem|falls|because|although|while|since|until|unless|whereas)$/.test(f)) return "adv";
    const ids = new Set(u.ws.map(x => x.o && x.o.i)), top = u.ws.find(x => x.o && !ids.has(x.o.h) && x.o.up !== "PUNCT");
    if (top && /^(ccomp|csubj|xcomp|obj|nsubj)/.test(top.o.rel) && /^(when|if|where|how|what|why|who|whether|which)$/.test(f)) return "w";   // придаточное-дополнение: I know when…
    if (w && /^(PRELS|PRELAT|WDT)$/.test(w.xp) || w && w.rel === "case" && u.ws[1] && u.ws[1].o && /^(PRELS|WDT|PRELAT)$/.test(u.ws[1].o.xp)) return "rel";
    if (/^(weil|wenn|als|obwohl|nachdem|bevor|damit|während|sobald|seitdem|bis|falls|da|because|when|if|although|after|before|while|since|until|as)$/.test(f)) return "adv";
    if (/^(um|ohne|statt|anstatt)$/.test(f)) return "zu";
    if (/^(wer|was|wann|wo|wie|warum|wohin|woher|welche[rsnm]?|who|what|where|why|how|which)$/.test(f)) return "w";
    if (/^(that)$/.test(f)) return "that";
    return "x" }

  /* ---------- вывод слов ---------- */
  const DE_CON = { "zu dem": "zum", "zu der": "zur", "von dem": "vom", "bei dem": "beim", "in dem": "im", "an dem": "am", "in das": "ins", "an das": "ans" };
  function realize(ws, tl) {
    const out = [];
    for (let i = 0; i < ws.length; i++) {
      const w = ws[i];
      if (w.g >= 0 && w.o) {                                              // стяжение из исходника (zum = zu dem) — если обе части на месте и не менялись
        let k = i; while (k + 1 < ws.length && ws[k + 1].g === w.g && ws[k + 1].o) k++;
        const grp = ws.slice(i, k + 1), all = w.o && grp.length === (w.n || grp.length);
        const same = grp.every(x => x.o && lo(x.f) === lo(x.o.f));
        if (same && grp.length > 1 && all) { out.push(w.tt); i = k; continue }
      }
      if (tl === "de" && w.con && ws[i + 1] && DE_CON[lo(w.f) + " " + lo(ws[i + 1].f)]) { out.push(DE_CON[lo(w.f) + " " + lo(ws[i + 1].f)]); i++; continue }
      out.push(w.f);
    }
    let s = "";
    out.forEach((t, i) => { if (!i) { s = t; return } const prev = out[i - 1];
      if (/^[,.!?;:)»“”]$/.test(t) || /^n't$/i.test(t) || tl === "en" && /^'(s|m|re|ve|d|ll)$/i.test(t) || /^[(„«]$/.test(prev)) s += t; else s += " " + t });
    return s;
  }
  function finish(m, ws, end, lead) {
    ws = ws.filter(Boolean); if (!ws.length) return "";
    if (m.C && m.C.headB.length && !lead) ws = [...m.C.headB.flatMap(b => b.ws), ...ws.map((w, i) => i === 0 && w.o && !(m.tl === "de" ? /^(NOUN|PROPN)$/ : /^(PROPN)$/).test(w.o.up) && w.f !== "I" ? Object.assign(cpw(w), { f: lo(w.f) }) : w)];
    let s = realize(ws, m.tl);
    s = (lead || "") + s;
    s = cap(s) + (end || "");
    return m.head + s;
  }
  // группа стяжения: n — сколько слов в группе
  function markGroups(m) { for (const b of m.B) { const c = {}; b.ws.forEach(w => { if (w.g >= 0) c[w.g] = (c[w.g] || 0) + 1 }); b.ws.forEach(w => { if (w.g >= 0) w.n = c[w.g] }) } }

  /* ================= НЕМЕЦКИЙ ================= */
  const DEP = {
    pers: { ich: "fs", du: "ss", er: "ts", es: "ts", man: "ts", wir: "fp", ihr: "sp", jemand: "ts", niemand: "ts", das: "ts", dies: "ts", alles: "ts", nichts: "ts", wer: "ts", was: "ts" },
    pron2: /^(du|dich|dir|dein\w*|ihr|euch|euer|eur\w*)$/i, pron1: /^(ich|mich|mir|mein\w*|wir|uns|unser\w*)$/i,
    fut: set("morgen übermorgen bald später demnächst nächste nächsten nächstes nächster künftig zukünftig gleich"),
    past: set("gestern vorgestern damals früher neulich vorhin letzte letzten letztes letzter einst kürzlich"),
    prt: set("mal doch ja halt eben eigentlich wohl einfach ruhig bloß denn"),
    deg: set("sehr ziemlich total wirklich echt besonders ganz extrem"),
    nopass: set("haben bekommen kriegen kennen wissen kosten geben mögen möchten enthalten besitzen erhalten wiegen finden lassen heißen brauchen sein werden gehören gefallen tun machen nehmen"),
    motion: set("fahren fliegen laufen schwimmen reiten rennen springen ziehen segeln rudern wandern klettern fallen gehen kommen steigen reisen"),
    modal: set("können müssen wollen sollen dürfen mögen möchten"),
    noTwo: /^(nicht|kein\w*|nie|niemals|niemand|nichts|nirgends|keineswegs)$/i
  };
  const ARTd = { m: { Nom: "der", Acc: "den", Dat: "dem" }, f: { Nom: "die", Acc: "die", Dat: "der" }, n: { Nom: "das", Acc: "das", Dat: "dem" }, pl: { Nom: "die", Acc: "die", Dat: "den" } };
  const ENDein = { m: { Nom: "", Acc: "en", Dat: "em" }, f: { Nom: "e", Acc: "e", Dat: "er" }, n: { Nom: "", Acc: "", Dat: "em" }, pl: { Nom: "e", Acc: "e", Dat: "en" } };
  const ENDdies = { m: { Nom: "er", Acc: "en", Dat: "em" }, f: { Nom: "e", Acc: "e", Dat: "er" }, n: { Nom: "es", Acc: "es", Dat: "em" }, pl: { Nom: "e", Acc: "e", Dat: "en" } };
  const ADJ = { weak: { m: { Nom: "e", Acc: "en", Dat: "en" }, f: { Nom: "e", Acc: "e", Dat: "en" }, n: { Nom: "e", Acc: "e", Dat: "en" }, pl: { Nom: "en", Acc: "en", Dat: "en" } },
    mixed: { m: { Nom: "er", Acc: "en", Dat: "en" }, f: { Nom: "e", Acc: "e", Dat: "en" }, n: { Nom: "es", Acc: "es", Dat: "en" }, pl: { Nom: "en", Acc: "en", Dat: "en" } },
    strong: { m: { Nom: "er", Acc: "en", Dat: "em" }, f: { Nom: "e", Acc: "e", Dat: "er" }, n: { Nom: "es", Acc: "es", Dat: "em" }, pl: { Nom: "e", Acc: "e", Dat: "en" } } };
  const EINS = /^(ein|kein|mein|dein|sein|ihr|unser|euer|eur|Ihr)$/i;
  const PPRO = { Acc: { mich: "ich", dich: "du", ihn: "er", sie: "sie", es: "es", uns: "wir", euch: "ihr", Sie: "Sie" },
    Nom2Dat: { ich: "mir", du: "dir", er: "ihm", es: "ihm", wir: "uns", ihr: "euch", Sie: "Ihnen" }, Nom2Acc: { ich: "mich", du: "dich", er: "ihn", sie: "sie", es: "es", wir: "uns", ihr: "euch", Sie: "Sie" } };
  // ich ↔ du (ответ на вопрос и вопрос из утверждения)
  const SW = { ich: "du", du: "ich", mich: "dich", dich: "mich", mir: "dir", dir: "mir", wir: "ihr", uns: "euch", euch: "uns" };
  const SWF = { Sie: "ich", Ihnen: "mir", mir: "Ihnen", mich: "Sie" };
  const swPoss = (f, formal, to2) => {
    const m = /^(mein|dein|unser|euer|eur|Ihr)(e|en|em|er|es)?$/.exec(f); if (!m) return null;
    let st = m[1], e = m[2] || "";
    if (formal) { if (st === "Ihr") return "mein" + e; if (st === "mein") return "Ihr" + e; return null }
    const T = { mein: "dein", dein: "mein", unser: "eur", eur: "unser", euer: "unser" };
    let n = T[st]; if (!n) return null;
    if (n === "eur" && !e) n = "euer"; if (n === "unser" && st === "eur" && e === "") n = "unser";
    return n + e };

  async function deVerb(m, env, fvw, prefix) {                    // спрягаемая форма → {P (парадигма с приставкой), cells}
    const M = env && env.M, load = env && env.load; if (!M || !load) return null;
    const f = fvw.f, pre = prefix ? lo(prefix) : "";
    let R; try { R = await M.analyze("de", f, load) } catch (e) { return null }
    for (const r of R) { if (r.pos !== "V") continue;
      if (!pre) { if (r.cells.length && !r.sep) return { P: r.para, l: r.l, cells: r.cells, aux: r.aux }; continue }
      const full = pre + r.l; const recs = await M.records("de", full, load); if (!recs) continue;
      for (const rec of recs) { if (rec[0] !== "V") continue; const P = M.expand("de", full, rec); if (!P) continue;
        const cells = Object.keys(P.c).filter(k => typeof P.c[k] === "string" && lo(P.c[k]) === pre + lo(f));
        if (cells.length) return { P, l: full, cells, aux: P.aux } } }
    if (pre) return null;
    const r = R.find(x => x.pos === "V" && x.cells.length); return r ? { P: r.para, l: r.l, cells: r.cells, aux: r.aux } : null;
  }
  async function dePara(env, lemma) { const M = env && env.M, load = env && env.load; if (!M) return null;
    const recs = await M.records("de", lemma, load); const rec = recs && recs.find(r => r[0] === "V"); return rec ? M.expand("de", lemma, rec) : null }
  const splitSep = (P, form) => { const sep = P.sep || ""; if (!form) return null; form = form.trim();
    if (/\s/.test(form)) { const t = form.split(/\s+/); return [t[0], t.slice(1).join(" ")] }
    if (sep && lo(form).startsWith(sep) && form.length > sep.length) return [form.slice(sep.length), sep];
    return [form, ""] };
  const glue = (P, form) => { const s = splitSep(P, form); return s ? s[1] + s[0] : form };

  // лицо подлежащего: кандидаты
  function subjPN(m, C) {
    if (!C.S) return null;
    const ws = WD(C.S), core = ws.filter(w => w.o && w.o.up !== "PUNCT");
    if (core.length === 1 && core[0].o.up === "PRON") { const f = core[0].f;
      if (f === "Sie") return ["tp", "ts"]; if (lo(f) === "sie") return ["ts", "tp"]; const pn = DEP.pers[lo(f)]; return pn ? [pn] : ["ts"] }
    if (core.some(w => /^(und|sowie|and)$/i.test(w.f))) return ["tp"];
    const hn = core.find(w => /^(NOUN|PROPN)$/.test(w.o.up) && /^nsubj/.test(w.o.rel)) || core.filter(w => /^(NOUN|PROPN|PRON|NUM)$/.test(w.o.up)).pop();
    if (!hn) return ["ts", "tp"];
    const nb = hn.o.ft && hn.o.ft.Number; return nb === "Plur" ? ["tp"] : nb === "Sing" ? ["ts"] : ["ts", "tp"];
  }
  // глагольная часть: время и формы
  async function deInfo(m, C, env) {
    const fvw = C.V.b.ws.find(w => w.o && (/(FIN|IMP)$/.test(w.o.xp))) || C.V.b.ws[0];
    const Ew = C.E.flatMap(u => u.b.ws);
    const prefix = Ew.length === 1 && Ew[0].o && (Ew[0].o.xp === "PTKVZ" || Ew[0].o.rel === "compound:prt") ? Ew[0] : null;
    const inf = Ew.filter(w => w.o && /INF$/.test(w.o.xp)), pp = Ew.filter(w => w.o && /PP$/.test(w.o.xp));
    const I = { fvw, Ew, prefix, type: "other" };
    if (Ew.some(w => w.o && w.o.xp === "PTKZU")) return I;
    const f = lo(fvw.f);
    const sc = subjPN(m, C);
    const pick = (cells, tense) => { const ok = PN.filter(pn => cells.includes(tense + "." + pn)); if (sc) { const both = ok.filter(x => sc.includes(x)); return both[0] || null } return ok[0] || null };
    if (fvw.o && (fvw.o.xp === "VVIMP" || /^imp/.test(fvw.o.xp))) I.type = "imp";
    const v = await deVerb(m, env, fvw, prefix && prefix.f);
    if (!v) { I.type = I.type === "imp" ? "imp" : "other"; return I }
    I.v = v;
    if (!Ew.length || prefix) {
      if (DEP.modal.has(v.l) && !Ew.length && !/^(möchte)/.test(f)) { I.type = "other"; return I }
      const pres = pick(v.cells, "pres.indicative"), past = pick(v.cells, "past.indicative");
      const pre0 = C.pre.length === 0 || C.pre.length === 1 && C.pre[0].r === "X" && /^bitte$/i.test(WD(C.pre[0])[0].f);
      if (pre0 && C.end !== "?" && C.S && C.mid[0] === C.S && WD(C.S).length === 1 && WD(C.S)[0].f === "Sie" && v.cells.includes("pres.indicative.tp")) { I.type = "imp"; I.imp = "Sie"; return I }
      if (pre0 && C.end !== "?" && v.cells.some(c => /^imp\./.test(c)) && (!C.S || /^(Sie|du|ihr)$/i.test(WD(C.S)[0].f))) { I.type = "imp"; I.imp = C.S ? (WD(C.S)[0].f === "Sie" ? "Sie" : lo(WD(C.S)[0].f)) : v.cells.includes("imp.p") && !v.cells.includes("imp.s") ? "ihr" : "du"; return I }
      if (pres) { I.type = "pres"; I.pn = pres } else if (past) { I.type = "past"; I.pn = past }
      return I }
    if (Ew.length === 1 && !prefix) {
      const e = Ew[0], aux = /^(haben|sein)$/.test(v.l), mod = DEP.modal.has(v.l) || /^möcht/.test(f), wer = v.l === "werden";
      const tn = v.cells.some(c => /^pres\.indicative/.test(c)) ? "pres.indicative" : v.cells.some(c => /^past\.indicative/.test(c)) ? "past.indicative" : "";
      const pn = tn ? pick(v.cells, tn) : null; if (!pn && !/^möcht/.test(f)) return I;
      if (aux && pp.length) { const mv = await deVerb(m, env, e, null); if (!mv || !mv.cells.includes("pt2")) return I;
        const a = mv.aux || "h"; if (v.l === "sein" && !/s/.test(a) || v.l === "haben" && !/h/.test(a)) return I;
        Object.assign(I, { type: tn === "pres.indicative" ? "perf" : "plq", pn, mv }); return I }
      if (mod && inf.length) { const mv = await deVerb(m, env, e, null); Object.assign(I, { type: "modal", pn: pn || (sc || ["ts"])[0], mv, mtn: tn }); return I }
      if (wer && inf.length && tn === "pres.indicative") { const mv = await deVerb(m, env, e, null); Object.assign(I, { type: "fut", pn, mv }); return I }
      if (wer && pp.length) { const mv = await deVerb(m, env, e, null); Object.assign(I, { type: tn === "pres.indicative" ? "pass" : "passpast", pn, mv }); return I }
    }
    return I;
  }
  const fin = (P, tn, pn) => P && P.c[tn + "." + pn];
  const allWords = C => [...C.pre, C.V, ...(C.advV || []), ...(C.notU ? [C.notU] : []), ...C.mid, ...C.E, ...C.post].flatMap(WD);
  const timeWords = C => [...C.pre, ...C.mid].filter(u => !u.sub && u.r === "T").flatMap(u => u.b.ws.map(w => lo(w.f)));
  const hasFut = C => timeWords(C).some(f => DEP.fut.has(f)) || [...C.pre, ...C.mid].some(u => !u.sub && u.r === "T" && /^in$/i.test(u.b.ws[0].f) && u.b.ws.some(w => /^(Tag|Tagen|Woche|Wochen|Monat|Monaten|Jahr|Jahren|Stunde|Stunden|Minuten)$/.test(w.f)));
  const hasPast = C => timeWords(C).some(f => DEP.past.has(f)) || [...C.pre, ...C.mid].some(u => !u.sub && u.r === "T" && /^vor$/i.test(u.b.ws[0].f));
  const isPron = u => !u.sub && u.b.ws.length === 1 && u.b.ws[0].o && /^(PPER|PRF)$/.test(u.b.ws[0].o.xp);
  // подлежащее после глагола: местоимения-дополнения идут перед подлежащим-существительным (Verschlechterte sich das Wetter)
  const vsOrd = (S, mid) => { const sp = !S.sub && S.b.ws.length === 1 && S.b.ws[0].o && S.b.ws[0].o.up === "PRON"; if (sp) return [S, ...mid];
    let k = 0; while (k < mid.length && isPron(mid[k])) k++; return [...mid.slice(0, k), S, ...mid.slice(k)] };
  const insAfterPron = (mid, u) => { let k = 0; while (k < mid.length && isPron(mid[k])) k++; mid.splice(k, 0, u); return mid };
  const unitW = u => u.sub ? withCommas(u) : u.b.ws;
  function withCommas(u) { return u.ws }
  // слова части: единицы через запятые для придаточных
  function seq(units) { const out = []; units.forEach((u, i) => { if (!u) return; if (Array.isArray(u)) { out.push(...u); return } if (typeof u.f === "string") { out.push(u); return }
      if (u.sub && out.length && out[out.length - 1].f !== "," && !u.nopc) out.push(nw(","));
      out.push(...WD(u));
      if (u.sub && i < units.length - 1 && (u.kind !== "x" || u.ac)) out.push(nw(",")) }); return out.filter((w, i, a) => !(w.f === "," && (i === a.length - 1 || a[i + 1] && a[i + 1].f === ","))) }
  const blockU = (ws, r) => ({ b: { r, ws }, r });
  const vU = (f, extra) => blockU([nw(f, extra)], "V");

  // смена лица во всей главной части (ich ↔ du); null — нельзя
  function swapPerson(m, C, dir) {
    const W = [...C.pre, ...C.mid, ...C.E].flatMap(u => u.sub ? [] : u.b.ws);
    const subW = C.post.concat(C.pre.filter(u => u.sub)).flatMap(u => u.ws);
    if (subW.some(w => DEP.pron1.test(w.f) || DEP.pron2.test(w.f) || /^(Sie|Ihnen|Ihr\w*)$/.test(w.f))) return null;
    const formal = m.formal || W.some(w => w.f === "Sie" && w.o && w.o.up === "PRON" && C.S && WD(C.S).includes(w));
    if (dir === "q" && W.some(w => DEP.pron2.test(w.f) && !(lo(w.f) === "ihr" && w.o && w.o.xp === "PPOSAT") || /^(Sie|Ihnen|Ihr|Ihre|Ihren|Ihrem|Ihrer|Ihres)$/.test(w.f) && w !== W[0])) return null;   // уже есть «ты» / «Вы»
    const rep = new Map();
    for (const w of W) { if (!w.o) continue; const f = w.f, x = w.o.xp;
      if (formal && dir === "a") { if (SWF[f] && !(f === "mir" && false)) rep.set(w, SWF[f]); else { const p = /^(Ihr|mein)/.test(f) && x === "PPOSAT" ? swPoss(f, true) : null; if (p) rep.set(w, p) } continue }
      if (lo(f) === "ihr" && x !== "PPER") { continue }
      if (lo(f) === "uns" || lo(f) === "euch") { if (!C.S || !/^(wir|ihr)$/i.test(WD(C.S)[0].f)) continue }
      if (SW[lo(f)] && (x === "PPER" || x === "PRF")) { if (dir === "q" && DEP.pron2.test(f)) return null; rep.set(w, SW[lo(f)]); continue }
      if (x === "PPOSAT" || x === "PPOSS" || w.o.up === "DET" && /^(mein|dein|unser|euer|eur)(e|en|em|er|es)?$/i.test(f)) { const p = swPoss(f, false); if (p) { if (dir === "q" && /^(dein|eur|euer)/.test(f)) return null; rep.set(w, p) } } }
    return { rep, formal };
  }
  const applyRep = (ws, rep) => ws.map(w => rep.has(w) ? Object.assign(cpw(w), { f: rep.get(w), o: Object.assign({}, w.o, { f: rep.get(w) }), g: -1 }) : w);
  const repU = (u, rep) => u.sub ? u : { b: { r: u.b.r, ws: applyRep(u.b.ws, rep) }, r: u.r };
  const PNswap = { fs: "ss", ss: "fs", fp: "sp", sp: "fp" };

  /* --- спрягаемая форма для нового лица (то же время) --- */
  function reFin(I, pn) {
    if (I.type === "pres" || I.type === "past") { const t = I.type === "pres" ? "pres.indicative" : "past.indicative"; const f = fin(I.v.P, t, pn); return f ? splitSep(I.v.P, f) : null }
    if (/^(perf|plq|modal|fut|pass|passpast)$/.test(I.type)) { if (/^möcht/.test(lo(I.fvw.f))) return [MOECHTE[pn], ""];
      const t = I.v.cells.find(c => /^(pres|past)\.indicative/.test(c)).replace(/\.\w+$/, ""); const f = fin(I.v.P, t, pn); return f ? [f, ""] : null }
    return null;
  }
  const MOECHTE = { fs: "möchte", ss: "möchtest", ts: "möchte", fp: "möchten", sp: "möchtet", tp: "möchten" };

  /* ================= немецкие преобразования ================= */
  async function genDE(m, env) {
    const C = clause(m); if (!C) return []; m.C = C;
    if (C.S && WD(C.S).length === 1 && lo(WD(C.S)[0].f) === "es" && C.mid.some(u => !u.sub && u.b.ws.some(w => w.o && w.o.ft && w.o.ft.Case === "Nom" && /^(NOUN|PROPN|PRON)$/.test(w.o.up)))) return [];   // «Es war kein Laut zu hören» — es только держит место
    const out = [], I = await deInfo(m, C, env), M = env && env.M;
    const q = C.end === "?", stmt = !q && C.pre.length === 1 && C.pre[0].r !== "X" && C.pre[0].r !== "W" && !(C.pre[0].b && /^(was|welch\w*|wie)$/i.test(C.pre[0].b.ws[0].f)) && I.type !== "imp", ynq = q && C.pre.length === 0, wq = q && C.pre.length === 1 && !C.pre[0].sub && C.pre[0].r === "W";
    const imp = I.type === "imp" && !q;
    const neg0 = allWords(C).some(w => DEP.noTwo.test(w.f));
    const ZUW = w => w.o && /^(VVIZU|PTKZU)$/.test(w.o.xp) || /^(ab|an|auf|aus|ein|mit|nach|vor|weg|zurück|her|hin|los|fest|statt|teil|vorbei|weiter|um|durch|über|unter)zu[a-zäöüß]{3,}(en|n)$/.test(lo(w.f));
    const quant = C.S && WD(C.S).some(w => /^(alle|jede[rsnm]?|beide|viele|manche|wenige|einige|mehrere|nur|jemand|niemand|etwas|wer|was)$/i.test(w.f)),
      zuE = [...C.E, ...C.mid].some(u => !u.sub && u.b.ws.some(ZUW)) || I.type === "other" && I.v && /^(versuchen|beginnen|anfangen|aufhören|vergessen|hoffen|planen|scheinen|brauchen|pflegen|vorhaben|beschließen|erlauben|verbieten|bitten|empfehlen|wagen|lassen|helfen|lernen|gehen)$/.test(I.v.l) || /^lass(t)?$/i.test(I.fvw.f);
    const V0 = C.V.b.ws;
    const vRest = I.prefix ? C.E.filter(u => u.b.ws[0] !== I.prefix) : C.E;
    const add = (op, k, ws, end, info) => { const s = finish(m, ws, end, info && info.lead); if (s && s !== m.s) out.push(Object.assign({ op, k, s }, info || {}, { lead: undefined }, info && info.lead ? { body: finish(m, ws, end) } : {})) };
    const Sx = C.S, preS = stmt && C.pre[0] === Sx;
    const midNoS = C.mid.filter(u => u !== Sx);
    // ---------- 1. порядок слов ----------
    if (stmt && I.type !== "imp" && !zuE) {
      if (preS) {
        const cand = ["T", "C", "M", "L"].map(r => C.mid.find(u => !u.sub && u.r === r && !(u.b.ws.length === 1 && DEP.prt.has(lo(u.b.ws[0].f))) && !/^(wie|als|so|nicht|nur|auch|noch|schon|sehr)$/i.test(u.b.ws[0].f))).find(Boolean);
        const advSub = C.post.find(u => u.kind === "adv" && C.post.length === 1);
        if (cand) { const mid = C.mid.filter(u => u !== cand); add("inv", "other", seq([cand, C.V, ...vsOrd(Sx, mid), ...C.E, ...C.post]), C.end, { moved: WD(cand) }) }
        else if (advSub) add("inv", "other", seq([advSub, C.V, ...vsOrd(Sx, C.mid), ...C.E]), C.end, { moved: advSub.ws });
      } else if (Sx && !(WD(Sx).length === 1 && lo(WD(Sx)[0].f) === "es")) {
        const p0 = C.pre[0];
        if (p0.sub && p0.kind === "adv") add("inv", "other", seq([Sx, C.V, ...midNoS, ...C.E, ...C.post, p0]), C.end, { moved: WD(Sx) });
        else if (!p0.sub && p0.r !== "W") add("inv", "other", seq([Sx, C.V, ...insAfterPron(midNoS.slice(), p0), ...C.E, ...C.post]), C.end, { moved: WD(Sx) });
      }
    }
    // ---------- 2. вопросы из утверждения ----------
    const qBase = async () => {          // V + S + … с переходом ich → du, если можно
      if (!Sx) return null;
      let rep = new Map(), V1 = V0, pn = I.pn;
      const sw = M && I.pn && /^(fs|fp)$/.test(I.pn) ? swapPerson(m, C, "q") : null;
      if (sw && sw.rep.size) { const nf = reFin(I, PNswap[I.pn]); if (nf) { rep = sw.rep; V1 = [nw(cap(nf[0]))]; pn = PNswap[I.pn]; if (nf[1] && !I.prefix) return null } }
      if (!rep.size && (/^(fs|fp)$/.test(I.pn || "") || /^(ich|wir)$/i.test(WD(Sx)[0].f) && WD(Sx).length === 1)) return null;          // «Bleibe ich …?» — без смены лица вопрос странный
      return { rep, V1, pn };
    };
    if (stmt && Sx && I.type !== "imp" && !/!/.test(C.end) && !WD(Sx).some(w => /^(alle|viele|jede[rsnm]?|kein\w*|manche|einige|wenige|mehrere|niemand|jemand|nichts|man)$/i.test(w.f))) {
      const qb = await qBase();
      if (qb) {
        const p0 = C.pre[0], subPre = !preS && p0.sub;
        const prtQ = u => u.sub || !(u.b.ws.length === 1 && /^(aber|doch|ja|eben|halt|wohl|mal|eigentlich)$/i.test(u.b.ws[0].f));
        const R = u => repU(u, qb.rep), midQ = (preS || subPre ? C.mid : insAfterPron(midNoS.slice(), p0)).filter(u => u !== Sx).filter(prtQ).map(R);
        const S1 = R(Sx), E1 = C.E.map(R), post = subPre ? [...C.post, p0] : C.post;
        const nT = [...C.pre, ...C.mid].filter(u => !u.sub && u.r === "T").length;
        add("yn", "other", seq([qb.V1, ...vsOrd(S1, midQ), ...E1, ...post]), "?", { fv: qb.V1[0].f });
        // W-вопрос: заменить обстоятельство W-словом
        const pool = (preS ? C.mid : [C.pre[0], ...midNoS]).filter(u => !u.sub);
        for (const u of pool) { const wq = wWord(u); if (!wq || u.r === "T" && nT > 1) continue;
          const mid2 = midQ.filter(x => x.b !== u.b && !(x.b && x.b.ws[0] && u.b.ws.includes(x.b.ws[0].o ? u.b.ws.find(w => w.o === x.b.ws[0].o) : null)));
          const midW = mid2.filter(x => !(x.b && x.b.ws.length && u.b.ws.some(w => x.b.ws.some(y => y.o && y.o === w.o))));
          const V1l = qb.V1.map(w => Object.assign(cpw(w), { f: lo(w.f), g: -1 }));
          add("wq", "other", seq([[nw(wq)], V1l, ...vsOrd(S1, midW), ...E1, ...post]), "?", { wh: wq, fv: V1l[0].f }); break }
      }
    }
    // ---------- 3. ответ на вопрос да / нет ----------
    if (ynq && Sx && I.type !== "imp" && !neg0 && M && !allWords(C).some(w => /^oder$/i.test(w.f))) {
      const sw = swapPerson(m, C, "a");
      if (sw) {
        let V1 = V0, ok = true;
        const subj = WD(Sx);
        if (subj.length === 1 && sw.rep.has(subj[0])) { const npn = sw.formal ? "fs" : PNswap[I.pn]; const nf = npn && reFin(I, npn); if (!nf || nf[1] && !I.prefix) ok = false; else V1 = [nw(nf[0])] }
        if (ok) {
          const R = u => repU(u, sw.rep), mid = C.mid.filter(u => u !== Sx).filter(u => u.sub || !(u.b.ws.length === 1 && /^(denn|mal|bitte|eigentlich)$/i.test(u.b.ws[0].f))).map(R);
          const S1 = R(Sx), E1 = C.E.map(R);
          add("ans", "simple", seq([S1, V1, ...mid, ...E1, ...C.post]), ".", { lead: "Ja, ", yes: 1 });
          const ng = negDE(m, { pre: [S1], V: { b: { r: "V", ws: V1 } }, mid, E: E1, post: C.post, S: S1 }, I);
          if (ng) add("ans", "simple", seq([S1, V1, ...ng.mid, ...ng.E, ...C.post]), ".", { lead: "Nein, ", no: 1, ngw: ng.w });
        }
      }
    }
    // ---------- 4. отрицание ----------
    const bitte = allWords(C).some(w => /^bitte$/i.test(w.f));
    const advSubN = [...C.pre, ...C.post].some(u => u.sub && u.kind === "adv");
    const scope = allWords(C).some(w => /^(auch|noch|schon|sogar|nur|erst|bereits|Rutsch|Appetit|Glückwunsch|Besserung|Gesundheit)$/i.test(w.f));
    if (!neg0 && !quant && !zuE && !scope && !advSubN && (stmt || (ynq || imp) && !bitte)) {
      const ng = negDE(m, C, I);
      if (ng) { const pre = imp || ynq ? [] : C.pre; add("neg", "other", seq([...pre, C.V, ...ng.mid, ...ng.E, ...C.post]), C.end, { ngw: ng.w, kein: ng.kein }) }
    } else if (neg0 && (stmt || q)) {
      const nn = allWords(C).filter(w => DEP.noTwo.test(w.f));
      if (nn.length === 1 && lo(nn[0].f) === "nicht") { const prevW = null;
        const bad = [...C.pre, ...C.mid].some(u => !u.sub && u.b.ws.some((w, i, a) => w === nn[0] && (a[i - 1] && /^(gar|noch|überhaupt|auch)$/i.test(a[i - 1].f) || a[i + 1] && /^(mehr|nur|so|viel|einmal|immer)$/i.test(a[i + 1].f))));
        if (!bad) { const strip = u => u.sub ? u : (u.b.ws.includes(nn[0]) ? (u.b.ws.length === 1 ? null : { b: { r: u.b.r, ws: u.b.ws.filter(w => w !== nn[0]) }, r: u.r }) : u);
          add("pos", "other", seq([...C.pre.map(strip), C.V, ...C.mid.map(strip), ...C.E, ...C.post].filter(Boolean)), C.end, { gone: "nicht" }) } }
    }
    // ---------- 5. время ----------
    const advSub = [...C.pre, ...C.post].some(u => u.sub && (u.kind === "adv" || u.kind === "zu"));
    if (M && (stmt || ynq || wq) && I.pn && !advSub) {
      const order = (V1, E1, mid) => seq(ynq ? [V1, ...mid, ...E1, ...C.post] : [...C.pre, V1, ...mid, ...E1, ...C.post]);
      const mid = C.mid;
      const partPred = /^(sein|werden)$/.test(I.v ? I.v.l : "") && C.mid.some(u => !u.sub && u.b.ws.length === 1 && u.b.ws[0].o && (/^VVPP$/.test(u.b.ws[0].o.xp) || /^ge\w+(t|en)$/.test(u.b.ws[0].f) && u.b.ws[0].o.up !== "NOUN"));
      if ((I.type === "pres" || I.type === "past") && !partPred) {
        const P = I.v.P, l = I.v.l;
        if (!hasFut(C)) {          // → Perfekt
          let aux = /s/.test(P.aux || "h") ? (/h/.test(P.aux) ? null : "sein") : "haben";
          if (!aux) { const acc = mid.some(u => !u.sub && u.r === "O" && u.b.ws.some(w => w.o && /^obj$/.test(w.o.rel))); aux = acc || !DEP.motion.has(l.replace(/^(ab|an|auf|aus|ein|los|weg|zurück|mit|vorbei|hin|her|weiter)/, "")) ? "haben" : "sein" }
          const AP = await dePara(env, aux), af = fin(AP, "pres.indicative", I.pn), pt = P.c.pt2;
          if (af && pt && !DEP.modal.has(l)) add("perf", "other", order([nw(ynq ? cap(af) : af)], [nw(pt)], mid), C.end, { fv: af, pt, aux });
        }
        if (I.type === "pres" && !hasFut(C)) { const f = fin(P, "past.indicative", I.pn); const sp = splitSep(P, f);
          if (sp) add("praet", "other", order([nw(ynq ? cap(sp[0]) : sp[0])], sp[1] ? [nw(sp[1])] : [], mid), C.end, { fv: sp[0] }) }
        if (I.type === "past" && !hasPast(C)) { const f = fin(P, "pres.indicative", I.pn); const sp = splitSep(P, f);
          if (sp) add("praes", "other", order([nw(ynq ? cap(sp[0]) : sp[0])], sp[1] ? [nw(sp[1])] : [], mid), C.end, { fv: sp[0] }) }
        if (I.type === "pres" && !hasPast(C) && l !== "sein") { const WP = await dePara(env, "werden"), wf = fin(WP, "pres.indicative", I.pn);
          if (wf && P.c.inf) add("fut", "other", order([nw(ynq ? cap(wf) : wf)], [nw(P.c.inf)], mid), C.end, { fv: wf, inf: P.c.inf }) }
      }
      if ((I.type === "perf" || I.type === "plq") && I.mv) {
        const P = I.mv.P;
        if (I.type === "perf" && !hasPast(C)) { const f = fin(P, "pres.indicative", I.pn), sp = splitSep(P, f); if (sp) add("praes", "other", order([nw(ynq ? cap(sp[0]) : sp[0])], sp[1] ? [nw(sp[1])] : [], mid), C.end, { fv: sp[0] }) }
        const f = fin(P, "past.indicative", I.pn), sp = splitSep(P, f); if (sp && I.type === "perf") add("praet", "other", order([nw(ynq ? cap(sp[0]) : sp[0])], sp[1] ? [nw(sp[1])] : [], mid), C.end, { fv: sp[0] });
      }
    }
    // ---------- 6. модальный глагол ----------
    if (M && Sx && (stmt || ynq || wq) && I.type === "pres" && !/^(sein|haben|werden|wissen|heißen|kennen|gefallen|gehören|kosten|geben)$/.test(I.v.l) && !DEP.modal.has(I.v.l)) {
      const ml = q ? "können" : /^(fs|fp)$/.test(I.pn) ? "möchten" : "müssen";
      const mf = ml === "möchten" ? MOECHTE[I.pn] : fin(await dePara(env, ml), "pres.indicative", I.pn), inf = I.v.P.c.inf;
      if (mf && inf) { const V1 = nw(ynq ? cap(mf) : mf); add("modal", "complex", seq(ynq ? [[V1], ...C.mid, ...vRest, [nw(inf)], ...C.post] : [...C.pre, [V1], ...C.mid, ...vRest, [nw(inf)], ...C.post]), C.end, { fv: mf, inf, ml }) }
    }
    // ---------- 7. придаточное: dass / ob / W ----------
    if (Sx && I.type !== "imp" && I.type !== "other" && C.post.every(u => u.kind !== "x")) {
      const vf = I.prefix ? [nw(lo(I.prefix.f) + lo(I.fvw.f))] : V0.map(w => Object.assign(cpw(w), { f: w === V0[0] && w.o && !/^(NOUN|PROPN)$/.test(w.o.up) && w.f !== "Sie" ? lo(w.f) : w.f, g: -1 }));
      const Esub = vRest.flatMap(u => u.b.ws);
      const nob = u => u.sub || !(u.b.ws.length === 1 && /^(bitte|denn|mal|aber|doch|ja|eben|halt|wohl|eigentlich)$/i.test(u.b.ws[0].f));
      const body = (preS || ynq ? C.mid.filter(u => u !== Sx) : stmt ? insAfterPron(midNoS.slice(), C.pre[0]) : midNoS).filter(nob);
      const subj = WD(Sx).map(w => Object.assign(cpw(w), { f: w.o && /^(NOUN|PROPN)$/.test(w.o.up) || w.f === "Sie" && m.formal ? w.f : lo(w.f), g: -1, tt: lo(w.tt || "") }));
      const sub = (b0, S1) => seq([[nw(",")], b0, S1, ...body, Esub, vf, ...C.post]);
      if (stmt && !/!/.test(C.end) && C.pre.every(u => !u.sub)) {
        const fr = /^(ich|wir)$/i.test(subj[0].f) && subj.length === 1 ? ["Du", "weißt"] : ["Ich", "glaube"];
        add("dass", "complex", [nw(fr[0]), nw(fr[1]), ...sub([nw("dass")], subj)], ".", { fr: fr.join(" "), vf: vf.map(w => w.f).join(" ") });
      }
      if (ynq) add("ob", "complex", [nw("Ich"), nw("möchte"), nw("wissen"), ...sub([nw("ob")], subj)], ".", { vf: vf.map(w => w.f).join(" ") });
      if (wq) { const W1 = WD(C.pre[0]).map(w => Object.assign(cpw(w), { f: lo(w.f), g: -1 }));
        const two = DEP.pron2.test(subj[0].f) || m.formal; const fr = two ? [nw("Ich"), nw("möchte"), nw("wissen")] : [nw("Weißt"), nw("du")];
        add("wind", "complex", [...fr, ...seq([[nw(",")], W1, subj, ...midNoS.filter(nob), Esub, vf, ...C.post])], two ? "." : "?", { vf: vf.map(w => w.f).join(" ") }) }
    }
    // ---------- 8. weil → denn / deshalb ----------
    const wu = [...C.pre, ...C.post].find(u => u.sub && lo(u.ws[0].f) === "weil");
    if (wu && M && stmt) {
      const mc = await subToMain(m, wu, env);
      if (mc) {
        const rest = C.post.filter(u => u !== wu);
        let main = preS ? [...C.pre, C.V, ...C.mid, ...C.E, ...rest] : C.pre[0] === wu && Sx ? [Sx, C.V, ...midNoS, ...C.E, ...rest] : null;
        if (main) add("denn", "other", [...seq(main), nw(","), nw("denn"), ...mc.ws], ".", { conn: "denn" });
        if (Sx) { const midD = preS ? C.mid : midNoS; add("deshalb", "other", [...mc.ws, nw(","), nw("deshalb"), ...seq([C.V, ...vsOrd(Sx, midD), ...C.E, ...rest])], ".", { conn: "deshalb" }) }
      }
    }
    // ---------- 9. пассив ----------
    if (M && (stmt || ynq) && (I.type === "pres" || I.type === "past") && Sx) { const ps = await passDE(m, C, I, env); if (ps) add("pass", "complex", ps.ws, C.end, ps.info) }
    // ---------- 10. проще ----------
    if (stmt || ynq || wq) { const sm = simpleDE(m, C, I); if (sm) add("simple", "simple", sm.ws, C.end, { gone: sm.gone }) }
    // ---------- 11. просьба ----------
    if (imp && M && I.v) {
      const P = I.v.P, inf = P.c.inf;
      const midI = C.mid.filter(u => u !== Sx);
      if (I.imp === "du" && !Sx) {
        const tp = fin(P, "pres.indicative", "tp"), sp = splitSep(P, tp);
        const rep = new Map(); let ok = true;
        midI.forEach(u => !u.sub && u.b.ws.forEach(w => { if (!w.o) return; if (w.o.xp === "PRF") rep.set(w, "sich"); else if (w.o.xp === "PPOSAT" && /^dein/.test(w.f)) rep.set(w, "Ihr" + w.f.slice(4)); else if (/^(dich|dir|du)$/.test(w.f)) ok = false }));
        if (sp && ok) add("sie", "other", seq([[nw(cap(sp[0]))], [nw("Sie")], ...midI.map(u => repU(u, rep)), ...(sp[1] ? [[nw(sp[1])]] : vRest)]), C.end, { fv: sp[0] });
        if (!neg0 && inf) add("impq", "other", seq([[nw("Kannst")], [nw("du")], ...midI, ...vRest.filter(u => u.b.ws[0] !== I.prefix), [nw(inf)]]), "?", { fv: "Kannst", inf });
      }
      if (I.imp === "Sie" && Sx) {
        const s = P.c["imp.s"], sp = s && splitSep(P, s); const rep = new Map(); let ok = true;
        midI.forEach(u => !u.sub && u.b.ws.forEach(w => { if (!w.o) return; if (w.o.xp === "PRF" && w.f === "sich") rep.set(w, w.o.ft && w.o.ft.Case === "Dat" ? "dir" : "dich"); else if (/^Ihr/.test(w.f) && w.o.xp === "PPOSAT") rep.set(w, "dein" + w.f.slice(3)); else if (w.f === "Ihnen") rep.set(w, "dir"); else if (w.f === "Sie") ok = false }));
        if (sp && ok) add("du", "other", seq([[nw(cap(sp[0]))], ...midI.map(u => repU(u, rep)), ...(sp[1] ? [[nw(sp[1])]] : vRest)]), C.end, { fv: sp[0] });
        if (!neg0 && inf) add("impq", "other", seq([[nw("Können")], [nw("Sie")], ...midI, ...vRest.filter(u => u.b.ws[0] !== I.prefix), [nw(inf)]]), "?", { fv: "Können", inf });
      }
    }
    return out.map(v => Object.assign(v, { I }));
  }
  /* W-слово для блока-обстоятельства */
  function wWord(u) {
    if (u.sub || !u.b) return null; const ws = u.b.ws, f0 = lo(ws[0].f), all = ws.map(w => lo(w.f)), txt = all.join(" ");
    if (ws.some(w => DEP.noTwo.test(w.f))) return null;
    if (u.r === "T") {
      if (/^(noch|schon|gerade|wieder|erst|jetzt|immer|nun|dann|da|sofort|endlich|zuerst|danach)$/.test(txt) || /^(zu|am) ende$/.test(txt)) return null;
      if (f0 === "seit") return "Seit wann"; if (f0 === "bis") return "Bis wann";
      if (/^(oft|manchmal|selten|täglich|nie|immer|meistens|jeden|jede|jedes|einmal|zweimal|dreimal)$/.test(f0) || /mal$/.test(f0) && ws.length === 1) return "Wie oft";
      if (ws[0].o && ws[0].o.up !== "ADP" && ws.some(w => /^(Tag|Tage|Woche|Wochen|Monat|Monate|Jahr|Jahre|Stunde|Stunden|Minute|Minuten)$/.test(w.f)) && !/^(jeden|jede|jedes|nächste|nächsten|letzte|letzten|diese|diesen|dieses)$/.test(f0)) return "Wie lange";
      return "Wann" }
    if (u.r === "L") {
      if (/^(hier|dort|da|oben|unten|draußen|drinnen|zu hause|vorne|hinten|überall|links|rechts)$/.test(txt)) return "Wo";
      if (/^(nach hause|dorthin|hin|heim|hierher|nach links|nach rechts|nach oben|nach unten)$/.test(txt)) return "Wohin";
      if (/^(nach|zu|zum|zur|bis)$/.test(f0)) return "Wohin";
      if (/^(aus|von|vom)$/.test(f0)) return "Woher";
      if (/^(ins|ans|aufs)$/.test(lo(ws[0].tt || "")) || /^(in|an|auf|über|unter|vor|hinter|neben|zwischen)$/.test(f0) && (ws.some(w => w.o && w.o.xp === "ART" && /^(den|das|einen)$/i.test(w.f)) && !ws.some(w => /^(dem|einem|der)$/i.test(w.f)))) return lo(ws[0].tt || "") === "ins" || /^(den|einen)$/i.test((ws[1] || {}).f || "") ? "Wohin" : null;
      if (/^(in|im|an|am|auf|bei|beim|neben|hinter|vor|unter|über|zwischen|gegenüber)$/.test(f0) || /^(im|am|beim)$/.test(lo(ws[0].tt || ""))) return "Wo";
      return null }
    if (u.r === "C") { if (/^(deshalb|deswegen|darum|daher|trotzdem|also)$/.test(txt)) return "Warum"; if (/^(wegen|aus|vor)$/.test(f0)) return "Warum"; return null }
    if (u.r === "M") {
      if (/^mit$/.test(f0) && ws.some(w => /^(Bus|Auto|Zug|Fahrrad|Rad|Taxi|Flugzeug|Bahn|U-Bahn|S-Bahn|Straßenbahn|Schiff|Motorrad|Karte|Kreditkarte|Handy)$/.test(w.f))) return "Womit";
      if (ws.length === 1 && ws[0].o && /^(ADJD|ADJ)$/.test(ws[0].o.xp || ws[0].o.up) && !/^(gern|gerne|lieber|allein|zusammen|selbst|wirklich|sicher|bestimmt|vielleicht|leider|natürlich|auch|nur|sehr|noch|schon|genau|eigentlich|wieder)$/.test(f0)) return "Wie";
      if (ws.length === 1 && /^(schnell|langsam|gut|schlecht|laut|leise|pünktlich|zu fuß)$/.test(f0)) return "Wie";
      if (/^zu fuß$/.test(txt)) return "Wie";
      return null }
    return null;
  }
  /* отрицание: nicht / kein → {mid, E, w} */
  function negDE(m, C, I) {
    const mid = C.mid.slice(), cop = I && I.v && /^(sein|werden|bleiben|heißen)$/.test(I.v.l);
    const head = ws => { const k = ws.findIndex((w, i) => i > 0 && w.o && w.o.up === "ADP"); return k > 0 ? ws.slice(0, k) : ws };
    const NP = u => !u.sub && u.r === "O" && head(u.b.ws).every(w => w.o && /^(DET|ADJ|NOUN|ADV|NUM|PROPN)$/.test(w.o.up)) && head(u.b.ws).some(w => w.o.up === "NOUN");
    for (let k = 0; k < mid.length; k++) { const u = mid[k];
      if (!u.sub && u.r === "O" && u.b.ws.some(w => w.o && w.o.up === "CCONJ")) {          // kleine Straßen und alte Häuser → keine kleinen Straßen und alten Häuser
        const ws = u.b.ws; if (ws.every(w => w.o && /^(ADJ|NOUN|CCONJ)$/.test(w.o.up)) && ws.filter(w => w.o.up === "NOUN").every(w => w.o.ft && w.o.ft.Number === "Plur") && !cop) {
          mid[k] = { b: { r: "O", ws: [nw("keine"), ...ws.map(w => w.o.up === "ADJ" && /e$/.test(w.f) ? Object.assign(cpw(w), { f: w.f + "n", g: -1 }) : w)] }, r: "O" }; return { mid, E: C.E, w: "keine", kein: 1 } }
        if (!ws.some(w => w.o && w.o.up === "DET")) return null }
      if (!NP(u)) continue;
      const ws = head(u.b.ws), d = ws[0];
      if (d.o.xp === "ART" && /^(ein|eine|einen|einem|einer|eines)$/i.test(d.f)) {
        const nws = u.b.ws.map(w => w === d ? Object.assign(cpw(w), { f: "k" + lo(w.f), g: -1 }) : w);
        mid[k] = { b: { r: "O", ws: nws }, r: "O" }; return { mid, E: C.E, w: "k" + lo(d.f), kein: 1 } }
      if (d.o.up === "NUM" && /^(zwei|drei|vier|fünf|sechs|sieben|acht|neun|zehn|elf|zwölf|\d+)$/i.test(d.f) && ws[ws.length - 1].o.up === "NOUN") {
        mid[k] = { b: { r: "O", ws: [nw("keine"), ...u.b.ws] }, r: "O" }; return { mid, E: C.E, w: "keine", kein: 1 } }
      if (d.o.up === "ADJ" || d.o.up === "NOUN") {        // без артикля: Kaffee → keinen Kaffee, neue Bücher → keine neuen Bücher
        const n = ws.find(w => w.o.up === "NOUN"); if (!n || ws.indexOf(n) !== ws.length - 1 || ws.some(w => w.o.up === "NUM" || w.o.up === "ADV") || /^(Platz|Bescheid|Rücksicht|Abschied|Bezug|Halt|Acht|Rad|Ski|Schlange|Gas|Wort|Recht|Pause|Kontakt|Bus|Zug|Auto|Taxi)$/.test(n.f)) return null;
        const ft = n.o.ft || {}, pl = ft.Number === "Plur", g = ft.Gender === "Masc" ? "m" : ft.Gender === "Fem" ? "f" : ft.Gender === "Neut" ? "n" : null;
        const cs = cop ? "Nom" : (ft.Case === "Acc" || n.o.rel === "obj" && !ft.Case ? "Acc" : null); if (!cs || !pl && !g) break;
        const key = pl ? "pl" : g, kw = "kein" + ENDein[key][cs];
        const nws = [nw(kw), ...ws.map(w => w.o.up === "ADJ" && pl && /e$/.test(w.f) ? Object.assign(cpw(w), { f: w.f + "n", g: -1 }) : w), ...u.b.ws.slice(ws.length)];
        mid[k] = { b: { r: "O", ws: nws }, r: "O" }; return { mid, E: C.E, w: kw, kein: 1 } }
      break }
    // nicht: перед предикативом, направлением / местом, предложным дополнением, образом действия; иначе — перед второй частью глагола
    let at = mid.length;
    for (let k = 0; k < mid.length; k++) { const u = mid[k]; if (u.sub) continue; const ws = u.b.ws, w0 = ws[0];
      if (u.r === "S" || isPron(u) || u.r === "X" || u.r === "N") continue;
      if (u.r === "T" && !/^(oft|immer|manchmal|selten|lange|gern|gerne|jeden|jede|jedes|täglich)$/i.test(w0.f)) continue;
      if (ws.length === 1 && /^(lieber|besser|mehr|weniger|meist|meistens|fast|ganz|schon|noch|auch|sogar|wohl|wirklich|bestimmt|sicher|vielleicht|eigentlich|leider|natürlich|doch|ja|mal|eben|halt|dann|also|jetzt|heute|morgen|gestern|deshalb|trotzdem|dort|hier|da)$/i.test(w0.f)) continue;
      if (u.r === "O" && w0.o && /^(ART|PDAT|PPOSAT|PIAT)$/.test(w0.o.xp) && /^(der|die|das|den|dem|des|dies\w*|jede\w*|mein\w*|dein\w*|sein\w*|ihr\w*|unser\w*|eu\w*|Ihr\w*)$/i.test(w0.f) && !cop) continue;
      if (u.r === "O" && w0.o && w0.o.up === "PROPN" && ws.length <= 2 && !cop) continue;
      if (u.r === "O" && w0.o && /^(PDS|PIS|PPER)$/.test(w0.o.xp) && !cop) continue;
      at = k; break }
    while (at > 0 && at < mid.length && !mid[at - 1].sub && !mid[at].sub && mid[at - 1].b.ws.some(w => w.o && /^(NUM|NOUN)$/.test(w.o.up)) && mid[at - 1].b.ws.some(w => w.o && mid[at].b.ws.some(y => y.o && y.o.i === w.o.h)) && !isPron(mid[at - 1])) at--;   // «fünfzig Jahre alt» — мера вместе с прилагательным
    const nU = blockU([nw("nicht")], "N"); mid.splice(at, 0, nU);
    return { mid, E: C.E, w: "nicht" };
  }
  /* придаточное с глаголом в конце → главное (для denn / deshalb) */
  async function subToMain(m, u, env) {
    const bs = u.bs.slice(1); if (!bs.length) return null;
    const vb = bs.filter(b => b.r === "V"); if (vb.length !== 1) return null;
    const S = bs.find(b => b.r === "S"); if (!S) return null;
    const Es = bs.filter(b => b.r === "E"), rest = bs.filter(b => b !== S && b !== vb[0] && !Es.includes(b));
    if (bs.indexOf(vb[0]) !== bs.length - 1) return null;
    let vf = vb[0].ws.map(cpw), sepW = [];
    if (!Es.length) { const v = await deVerb(m, env, vb[0].ws[0], null); if (v && v.P.sep && lo(vb[0].ws[0].f).startsWith(v.P.sep)) { vf = [nw(vb[0].ws[0].f.slice(v.P.sep.length))]; sepW = [nw(v.P.sep)] } }
    const ws = [...S.ws.map(w => Object.assign(cpw(w), { f: w.o && /^(NOUN|PROPN)$/.test(w.o.up) || w.f === "Sie" ? w.f : lo(w.f), g: -1 })), ...vf, ...rest.flatMap(b => b.ws), ...Es.flatMap(b => b.ws), ...sepW];
    return { ws };
  }
  /* именная группа: смена падежа (Acc → Nom, Nom → Dat) */
  async function npCase(ws, to, env) {
    const core = ws.filter(w => w.o); if (!core.length || core.length !== ws.length) return null;
    if (core.length === 1 && core[0].o.up === "PRON") { const f = core[0].f;
      if (to === "Nom") { const r = PPRO.Acc[f] || PPRO.Acc[lo(f)]; return r ? { ws: [nw(r)], pn: DEP.pers[r] || (r === "Sie" ? "tp" : lo(r) === "sie" ? (core[0].o.ft && core[0].o.ft.Number === "Plur" ? "tp" : "ts") : "ts") } : null }
      if (to === "Dat") { if (lo(f) === "man") return { ws: [] }; if (lo(f) === "sie") return { ws: [nw(core[0].o.ft && core[0].o.ft.Number === "Plur" ? "ihnen" : "ihr")] }; const r = PPRO.Nom2Dat[f] || PPRO.Nom2Dat[lo(f)]; return r ? { ws: [nw(r)] } : null }
      return null }
    const n = core.filter(w => /^(NOUN|PROPN)$/.test(w.o.up)).pop(); if (!n || core.indexOf(n) !== core.length - 1 && !(n.o.up === "PROPN")) return null;
    if (core.some(w => /^(ADP|CCONJ|VERB|AUX|PRON|ADV)$/.test(w.o.up) && !(w.o.up === "PRON" && /^(PPOSAT|PDAT|PIAT)$/.test(w.o.xp)))) return null;
    const ft = n.o.ft || {}; let pl = ft.Number === "Plur", g = null;
    const M = env.M; let para = null;
    if (n.o.up === "NOUN" && M) { try { const R = await M.analyze("de", n.f, env.load); const r = R.find(x => x.pos === "N" && x.cells.length); if (r) { para = r.para; g = r.g; const cs = r.cells; if (cs.every(c => /P$/.test(c))) pl = true; else if (cs.every(c => /S$/.test(c))) pl = false } } catch (e) { } }
    if (!g) g = ft.Gender === "Masc" ? "m" : ft.Gender === "Fem" ? "f" : ft.Gender === "Neut" ? "n" : null;
    if (n.o.up === "PROPN" && !g && core.length === 1) return to === "Dat" ? { ws: [...ws], pn: "ts" } : { ws: [...ws], pn: "ts" };
    if (!g && !pl) return null;
    const key = pl ? "pl" : g, from = to === "Nom" ? "Acc" : "Nom";
    let decl = "strong"; const out = [];
    for (const w of core) { const f = w.f, x = w.o.xp;
      if (w === n) { let nf = f; if (para && n.o.up === "NOUN") { const c = para.c[(to === "Dat" ? "dat" : "nom") + (pl ? "P" : "S")]; if (c) nf = c } else if (to === "Dat" && pl && /(e|er|el)$/.test(f)) nf = f + "n"; out.push(nw(nf)); continue }
      if (x === "ART" && /^d/i.test(f)) { out.push(nw(ARTd[key][to])); decl = "weak"; continue }
      if (x === "ART" || x === "PPOSAT" || x === "PIAT" && /^kein/i.test(f)) { const mm = /^(ein|kein|mein|dein|sein|ihr|unser|eur|euer|Ihr)(e|en|em|er|es)?$/i.exec(f); if (!mm) return null;
        let st = mm[1]; if (/^euer$/i.test(st)) st = "eur"; const e = ENDein[key][to]; out.push(nw(st === "eur" && !e ? "euer" : st + e)); decl = pl ? "weak" : "mixed"; continue }
      if (x === "PDAT" || x === "PIAT") { const mm = /^(dies|jed|welch|jen|manch|all)(e|en|em|er|es)$/i.exec(f); if (!mm) return null; out.push(nw(mm[1] + ENDdies[key][to])); decl = "weak"; continue }
      if (w.o.up === "ADJ") { const cur = ADJ[decl][key][from]; if (!f.endsWith(cur)) return null; out.push(nw(f.slice(0, f.length - cur.length) + ADJ[decl][key][to])); continue }
      if (w.o.up === "NUM") { out.push(w); continue }
      return null }
    return { ws: out, pn: pl ? "tp" : "ts" };
  }
  async function passDE(m, C, I, env) {
    const P = I.v.P, l = I.v.l; if (!/h/.test(P.aux || "h") || DEP.nopass.has(l) || DEP.nopass.has(l.replace(/^(an|auf|aus|ein|mit|ab|zu|vor|nach)/, ""))) return null;
    const all = allWords(C); if (all.some(w => w.o && w.o.xp === "PRF")) return null;
    const Os = C.mid.concat(C.pre).filter(u => !u.sub && u.r === "O"); if (Os.length !== 1) return null;
    const O = Os[0], ow = O.b.ws; if (!ow.every(w => w.o)) return null;
    const isAcc = ow.length === 1 ? /^(mich|dich|ihn|uns|euch)$/i.test(ow[0].f) || /^(es|sie|Sie)$/.test(ow[0].f) && ow[0].o.ft && ow[0].o.ft.Case === "Acc" : ow.some(w => w.o.ft && w.o.ft.Case === "Acc" && /^(NOUN|DET)$/.test(w.o.up)) && ow.every(w => !(w.o.ft && w.o.ft.Case && w.o.ft.Case !== "Acc"));
    if (!isAcc || ow.some(w => w.o.rel === "obl" || w.o.up === "ADP")) return null;
    if (ow.some(w => /^kein/i.test(w.f))) return null;
    const sw = WD(C.S); if (sw.length === 1 && /^(ich|du|wir|ihr|Sie|mich|uns)$/.test(sw[0].f)) return null;
    const nO = await npCase(ow, "Nom", env); if (!nO) return null;
    const ag = await npCase(WD(C.S), "Dat", env); if (!ag) return null;
    const WP = await dePara(env, "werden"), tn = I.type === "pres" ? "pres.indicative" : "past.indicative", wf = fin(WP, tn, nO.pn), pt = P.c.pt2; if (!wf || !pt) return null;
    const agent = ag.ws.length ? [nw("von", { con: 1 }), ...ag.ws] : [];
    const q = C.end === "?", preS = C.pre[0] === C.S;
    const midR = C.mid.filter(u => u !== O && u !== C.S);
    const vRest = I.prefix ? [] : C.E;
    const nOu = blockU(nO.ws, "S");
    let ws;
    if (q) ws = seq([[nw(cap(wf))], nOu, ...midR, agent, ...vRest, [nw(pt)], ...C.post]);
    else if (preS || C.pre[0] === O) ws = seq([nOu, [nw(wf)], ...midR, agent, ...vRest, [nw(pt)], ...C.post]);
    else ws = seq([C.pre[0], [nw(wf)], nOu, ...midR, agent, ...vRest, [nw(pt)], ...C.post]);
    return { ws, info: { fv: wf, pt, agent: realize(agent, "de") } };
  }
  function simpleDE(m, C, I) {
    const gone = []; let n0 = allWords(C).length, cop = I && I.v && /^(sein|werden|bleiben)$/.test(I.v.l);
    const safe = u => { const ws = u.b.ws, w0 = ws[0]; if (cop && (/^(M|L)$/.test(u.r) || !C.mid.some(x => !x.sub && x.r === "O"))) return false; return ws.length === 1 && w0.o && /^(ADV|ADJ)$/.test(w0.o.up) || w0.o && w0.o.up === "ADP" || u.r === "T" && ws.some(w => /^(Tag|Woche|Wochenende|Monat|Jahr|Morgen|Abend|Nachmittag|Vormittag|Montag|Dienstag|Mittwoch|Donnerstag|Freitag|Samstag|Sonntag|Uhr|Mal)$/.test(w.f)) };
    const keepU = u => { if (u.sub) { if (u.kind === "adv" || u.kind === "rel") { gone.push(...u.ws.map(w => w.f)); return false } return true }
      if ((/^(T|M|C)$/.test(u.r) && u !== C.pre[0] || /^(T|M|C)$/.test(u.r) && C.pre[0] === u && C.end !== "?") && safe(u)) { if (u.b.ws.some(w => DEP.noTwo.test(w.f))) return true; gone.push(...u.b.ws.map(w => w.f)); return false }
      if (u.b.ws.length === 1 && (u.r === "X" || u.r === "M" || u.r === "T") && (DEP.prt.has(lo(u.b.ws[0].f)) || /^(auch|noch|schon|sogar|erst|nur|jetzt)$/i.test(u.b.ws[0].f))) { gone.push(u.b.ws[0].f); return false }
      return true };
    const trim = u => { if (u.sub || !u.b || u.b.ws.some(w => w.o && w.o.up === "CCONJ") || cop && u.r === "O" || u.b.ws.some(w => /^(Rutsch|Appetit|Reise|Wochenende|Weihnachten|Glückwunsch|Besserung|Fahrt|Flug|Urlaub|Ostern|Feiertage|Neujahr|Geburtstag)$/.test(w.f))) return u; const ws = u.b.ws.filter(w => !(w.o && (w.o.up === "ADJ" && w.o.xp === "ADJA" && !(w.o.ft && /^(Cmp|Sup)$/.test(w.o.ft.Degree)) && !/(ste|sten|ster|stes|stem)$/.test(w.f) && !/^(mein|dein|sein|ihr|unser|eu|Ihr)/i.test(w.f) && u.b.ws.some(y => y.o && /^(DET)$/.test(y.o.up)) && u.b.ws.some(y => y.o && y.o.up === "NOUN" && y.o.i > w.o.i)) || w.o && DEP.deg.has(lo(w.f)) && w.o.up === "ADV" || w.o && DEP.prt.has(lo(w.f)) && w.o.up !== "PRON" && u.b.ws.length > 1));
      if (ws.length !== u.b.ws.length) { gone.push(...u.b.ws.filter(w => !ws.includes(w)).map(w => w.f)); return { b: { r: u.b.r, ws }, r: u.r } } return u };
    let pre = C.pre.filter(keepU).map(trim), mid = C.mid.filter(keepU).map(trim), post = C.post.filter(keepU);
    if (!gone.length) return null;
    const stmt = C.end !== "?" && C.pre.length === 1;
    if (stmt && !pre.length) { if (!C.S) return null; pre = [trim(C.S)]; mid = mid.filter(u => !(u.b && C.S.b && u.b.ws[0] === C.S.b.ws[0])) }
    const ws = seq([...pre, C.V, ...mid, ...C.E, ...post]);
    if (ws.length < 3 || n0 - ws.length < 1) return null;
    return { ws, gone };
  }

  /* ================= АНГЛИЙСКИЙ ================= */
  const ENP = { I: "fs", you: "ss", he: "ts", she: "ts", it: "ts", we: "fp", they: "tp", this: "ts", that: "ts", there: "ts", everyone: "ts", everybody: "ts", someone: "ts", somebody: "ts", nobody: "ts", nothing: "ts", everything: "ts", something: "ts", who: "ts", what: "ts" };
  const EN = {
    be: set("am is are was were"), have: set("have has had"), do: set("do does did"),
    modal: set("can could will would shall should may might must"),
    stat: set("be have like love hate want need know believe understand mean own belong seem prefer remember forget cost contain"),
    fut: set("tomorrow soon later next tonight"), past: set("yesterday ago last then once earlier recently"),
    sw: { I: "you", me: "you", my: "your", mine: "yours", myself: "yourself", we: "you", us: "you", our: "your", ours: "yours", ourselves: "yourselves" },
    swA: { you: "I", your: "my", yours: "mine", yourself: "myself" },
    obj: { me: "I", you: "you", him: "he", her: "she", it: "it", us: "we", them: "they" }, subj: { I: "me", you: "you", he: "him", she: "her", it: "it", we: "us", they: "them" },
    prt: set("just really actually even also too very quite pretty so")
  };
  async function enPara(env, l) { const M = env && env.M, load = env && env.load; if (!M) return null; try { const R = await M.records("en", l, load); const r = R && R.find(x => x[0] === "V"); return r ? M.expand("en", l, r).c : M.enVerb(l) } catch (e) { return M.enVerb(l) } }
  async function enLemma(env, f) { const M = env && env.M, load = env && env.load; if (!M) return null; try { const R = await M.analyze("en", f, load); const r = R.find(x => x.pos === "V" && x.l === lo(f) && x.cells.includes("inf")) || R.find(x => x.pos === "V" && x.cells.length && !(x.cells.length === 1 && x.cells[0] === "pp" && R.some(y => y.pos === "V" && y.l !== x.l))); return r ? { l: r.l, c: r.para.c, cells: r.cells } : null } catch (e) { return null } }
  function enSubjPN(C) { if (!C.S) return null; const ws = WD(C.S).filter(w => w.o && w.o.up !== "PUNCT");
    if (ws.length === 1 && /^there$/i.test(ws[0].f)) { const v = lo(C.V.b.ws[0].f); return /^(are|were|have|do)$/.test(v) ? "tp" : "ts" }
    if (ws.length === 1 && ENP[ws[0].f] || ws.length === 1 && ENP[lo(ws[0].f)]) return ENP[ws[0].f] || ENP[lo(ws[0].f)];
    if (ws.some(w => /^and$/i.test(w.f))) return "tp";
    const hn = ws.filter(w => /^(NOUN|PROPN|PRON|NUM)$/.test(w.o.up)).pop(); if (!hn) return "ts";
    return hn.o.ft && hn.o.ft.Number === "Plur" || /^NNP?S$/.test(hn.o.xp) ? "tp" : "ts" }
  const en3 = pn => pn === "ts";
  const beF = (pn, past) => past ? (pn === "fs" || pn === "ts" ? "was" : "were") : pn === "fs" ? "am" : pn === "ts" ? "is" : "are";
  const NT = { do: "don't", does: "doesn't", did: "didn't", is: "isn't", are: "aren't", was: "wasn't", were: "weren't", have: "haven't", has: "hasn't", had: "hadn't", can: "can't", could: "couldn't", will: "won't", would: "wouldn't", should: "shouldn't", must: "mustn't", might: "might not", may: "may not", am: "am not", shall: "shan't" };
  async function enInfo(m, C, env) {
    const Vw = C.V.b.ws, fv = Vw.find(w => w.o && /^(VBZ|VBP|VBD|MD)$/.test(w.o.xp)) || Vw[0], negW = Vw.find(w => /^(n't|not)$/i.test(w.f));
    const Ew = C.E.flatMap(u => u.b.ws), f = ({ ca: "can", wo: "will", sha: "shall" })[lo(fv.f)] || lo(fv.f), pn = enSubjPN(C);
    const I = { fv, negW, Ew, pn, type: "other" };
    if (!fv.o || !/^(VBZ|VBP|VBD|MD)$/.test(fv.o.xp)) { if (fv.o && fv.o.xp === "VB" && C.pre.length === 0 && !C.S) { I.type = "imp"; I.l = f } return I }
    I.past = fv.o.xp === "VBD";
    if (!EN.be.has(f) && !EN.modal.has(f) && !EN.do.has(f) && !EN.have.has(f) && !Ew.length) { const L0 = await enLemma(env, fv.f); if (L0 && L0.cells.includes("past") && !L0.cells.includes("inf") && !L0.cells.includes("s")) I.past = true }
    if (EN.do.has(f) && Ew.length === 1 && Ew[0].o && Ew[0].o.xp === "VB") { I.type = "do"; I.main = Ew[0]; I.l = lo(Ew[0].f); return I }
    if (EN.modal.has(f) && Ew.length >= 1 && Ew[0].o && Ew[0].o.xp === "VB") { I.type = Ew.length === 1 ? "modal" : "aux"; I.l = lo(Ew[Ew.length - 1].f); I.main = Ew[0]; return I }
    if (EN.be.has(f) && !Ew.length) { I.type = "be"; return I }
    if ((EN.be.has(f) || EN.have.has(f)) && Ew.length) { I.type = "aux"; return I }
    if (EN.modal.has(f) || EN.do.has(f) && !Ew.length) return I;
    if (!Ew.length && !negW) { const L = await enLemma(env, fv.f); I.type = "simple"; I.l = L ? L.l : (fv.o.xp === "VBZ" ? f.replace(/e?s$/, "") : f); I.vc = L && L.c; return I }
    return I;
  }
  async function genEN(m, env) {
    const C = clause(m); if (!C) return []; m.C = C;
    const out = [], I = await enInfo(m, C, env);
    const q = C.end === "?", Sx = C.S, stmt = !q && Sx && C.pre.includes(Sx) && I.type !== "imp";
    const fronts = stmt ? C.pre.filter(u => u !== Sx) : [];
    const disc = fronts.some(u => !u.sub && /^(first|firstly|however|also|in fact|of course|actually|anyway|so|well|sorry|yes|no|besides|still|then|after all|by the way|in any case|in comparison)/i.test(u.b.ws.map(w => w.f).join(" ")));
    const ynq = q && C.pre.length === 0 && Sx, wq = q && C.pre.length === 1 && !C.pre[0].sub && C.pre[0].r === "W" && Sx;
    const notU = C.notU, advW = C.advV.flatMap(u => u.b.ws);
    const negW = I.negW || (notU && notU.b.ws[0]);
    const mid = C.mid.filter(u => u !== Sx);
    const placeV = ws => ws.length >= 2 ? [ws[0], ...advW, ...ws.slice(1)] : [...advW, ...ws];     // наречие частоты: I always go · I don't always go
    const neg0 = !!negW || allWords(C).some(w => /^(never|nobody|nothing|none|nowhere|still|already|also|too|even|only)$/i.test(w.f));
    const add = (op, k, ws, end, info) => { const s = finish(m, ws, end, info && info.lead); if (s && s !== m.s) out.push(Object.assign({ op, k, s }, info || {}, { lead: undefined }, info && info.lead ? { body: finish(m, ws, end) } : {})) };
    const vc = I.l ? await enPara(env, I.l) : null;
    const fr = us => us.length ? [...seq(us), nw(",")] : [];
    const S0 = Sx ? WD(Sx) : [];
    const stmtW = (verb, midX, frontsX) => [...fr(frontsX || fronts), ...seq([Sx, placeV(verb), ...(midX || mid), ...C.post])];
    const ok = /^(simple|be|do|modal|aux)$/.test(I.type);
    const low = ws => ws.map((w, i) => i === 0 && w.f !== "I" && !(w.o && w.o.up === "PROPN") && !NAT(w) ? Object.assign(cpw(w), { f: lo(w.f), tt: lo(w.tt || "") }) : w);
    const Vg = () => C.vgU.flatMap(u => u.b.ws);
    // 1. порядок: обстоятельство времени вперёд (через запятую) или назад
    if (stmt && !disc) {
      const T = mid.find(u => !u.sub && u.r === "T" && u.b.ws.length <= 4 && !/^(already|still|yet|just|again|ever|now|soon|then|too|also)$/i.test(u.b.ws.map(w => w.f).join(" "))), advS = C.post.length === 1 && C.post[0].kind === "adv" ? C.post[0] : null;
      if (!fronts.length && T) add("inv", "other", [...fr([T]), ...seq([Sx, Vg(), ...mid.filter(u => u !== T), ...C.post])], C.end, { moved: WD(T) });
      else if (!fronts.length && advS) add("inv", "other", [...seq([advS]), nw(","), ...seq([Sx, Vg(), ...mid])], C.end, { moved: advS.ws });
      else if (fronts.length === 1 && !fronts[0].sub && fronts[0].r === "T") add("inv", "other", seq([Sx, Vg(), ...mid, fronts[0], ...C.post]), C.end, { moved: WD(fronts[0]) });
      else if (fronts.length === 1 && fronts[0].sub && fronts[0].kind === "adv") add("inv", "other", seq([Sx, Vg(), ...mid, ...C.post, fronts[0]]), C.end, { moved: WD(fronts[0]) });
    }
    // смена лица I → you (вопрос) / you → I (ответ)
    const swap = dir => { const W = [...C.pre, ...C.mid, ...C.E].flatMap(u => u.sub ? [] : u.b.ws), sub = [...C.pre, ...C.post].filter(u => u.sub).flatMap(u => u.ws);
      if (sub.some(w => /^(I|me|my|we|us|our|you|your)$/i.test(w.f))) return null;
      const rep = new Map();
      for (const w of W) { const f = w.f === "I" ? "I" : lo(w.f);
        if (dir === "q") { if (/^(you|your|yours|yourself)$/.test(f)) return null; if (EN.sw[f]) rep.set(w, EN.sw[f]) }
        else { if (EN.swA[f]) rep.set(w, f === "you" && !(S0[0] === w) ? "me" : EN.swA[f]); else if (/^(I|me|my|mine|myself)$/.test(f)) rep.set(w, { I: "you", me: "you", my: "your", mine: "yours", myself: "yourself" }[f]); else if (/^(we|us|our)$/.test(f)) return null } }
      return rep };
    const R = (u, rep) => u.sub ? u : { b: { r: u.b.r, ws: u.b.ws.map(w => rep.has(w) ? Object.assign(cpw(w), { f: rep.get(w), g: -1 }) : w) }, r: u.r };
    const auxFor = (pn, a) => { a = ({ ca: "can", wo: "will", sha: "shall" })[lo(a)] || lo(a); if (EN.be.has(a)) return beF(pn, /^(was|were)$/.test(a)); if (/^(has|have)$/.test(a)) return en3(pn) ? "has" : "have"; if (/^(do|does)$/.test(a)) return en3(pn) ? "does" : "do"; return a };
    // 2. вопросы из утверждения
    if (stmt && !negW && ok && !disc) {
      const rep = swap("q") || new Map(), S1 = R(Sx, rep), first = S0.length === 1 && /^(I|we)$/i.test(S0[0].f); let pn = I.pn; if (S0.length === 1 && rep.has(S0[0])) pn = /^we$/i.test(S0[0].f) ? "sp" : "ss";
      const midQ = mid.map(u => R(u, rep)), back = fronts.filter(u => !u.sub).map(u => R(u, rep));
      let aux, Ev;
      if (I.type === "simple" && vc) { aux = I.past ? "did" : en3(pn) ? "does" : "do"; Ev = [nw(I.l)] }
      else if (I.type === "be") { aux = beF(pn, I.past); Ev = [] }
      else if (I.type !== "simple") { aux = auxFor(pn, I.fv.f); Ev = C.E.map(u => R(u, rep)).flatMap(u => u.b.ws) }
      if (aux && !fronts.some(u => u.sub) && !(first && !rep.size) && !S0.some(w => /^(many|much|all|every|no|some|any|both|each|few|several|most)$/i.test(w.f))) {
        add("yn", "other", seq([[nw(cap(aux))], S1, advW, Ev, ...midQ, ...back, ...C.post]), "?", { aux });
        for (const u of [...fronts, ...mid]) { const wh = wEN(u); if (!wh) continue;
          add("wq", "other", seq([[nw(wh)], [nw(aux)], S1, advW, Ev, ...midQ.filter(x => !(x.b && u.b && x.b.ws.some(y => u.b.ws.some(z => z.o && y.o === z.o)))), ...back.filter(x => x.b !== u.b && !(x.b && u.b && x.b.ws[0] && x.b.ws[0].o === u.b.ws[0].o)), ...C.post]), "?", { wh, aux }); break }
      }
    }
    // 3. ответ на вопрос да / нет
    if (ynq && !neg0 && /^(do|be|modal|aux)$/.test(I.type) && !allWords(C).some(w => /^or$/i.test(w.f))) {
      const rep = swap("a");
      if (rep) { const S1 = R(Sx, rep); let pn = I.pn; if (S0.length === 1 && rep.has(S0[0])) pn = S0[0].f === "I" ? "ss" : "fs";
        const midA = mid.map(u => R(u, rep)).filter(u => u.sub || !(u.b.ws.length === 1 && /^please$/i.test(u.b.ws[0].f)));
        const a = auxFor(pn, I.fv.f), Ea = C.E.map(u => R(u, rep));
        if (I.type === "do") { const vf = vc && (I.past ? vc.past : en3(pn) ? vc.s : I.l);
          if (vf) { add("ans", "simple", seq([S1, placeV([nw(vf)]), ...midA, ...C.post]), ".", { lead: "Yes, ", yes: 1 }); add("ans", "simple", seq([S1, placeV([nw(NT[a]), ...Ea.flatMap(u => u.b.ws)]), ...midA, ...C.post]), ".", { lead: "No, ", no: 1, ngw: NT[a] }) } }
        else { add("ans", "simple", seq([S1, placeV([nw(a), ...Ea.flatMap(u => u.b.ws)]), ...midA, ...C.post]), ".", { lead: "Yes, ", yes: 1 });
          if (NT[a]) add("ans", "simple", seq([S1, placeV([nw(NT[a]), ...Ea.flatMap(u => u.b.ws)]), ...midA, ...C.post]), ".", { lead: "No, ", no: 1, ngw: NT[a] }) } }
    }
    // 4. отрицание / без отрицания
    if (stmt && !neg0 && ok && !S0.some(w => /^(both|all|every|everyone|everybody|everything|each|many|most)$/i.test(w.f))) {
      if (I.type === "simple" && vc) { const aux = I.past ? "didn't" : en3(I.pn) ? "doesn't" : "don't"; add("neg", "other", stmtW([nw(aux), nw(I.l)]), C.end, { ngw: aux }) }
      else if (I.type !== "simple") { const a = ({ ca: "can", wo: "will", sha: "shall" })[lo(I.fv.f)] || lo(I.fv.f), n = NT[a]; if (n) add("neg", "other", stmtW([nw(n), ...C.E.flatMap(u => u.b.ws)]), C.end, { ngw: n }) }
    } else if (stmt && negW && !allWords(C).some(w => /^(never|nobody|nothing|none|nowhere|any|anyone|anybody|anything|anywhere|ever|yet|either|at all)$/i.test(w.f))) {
      if (I.type === "do" && vc) { const vf = I.past ? vc.past : en3(I.pn) ? vc.s : I.l; add("pos", "other", stmtW([nw(vf)]), C.end, { gone: "not" }) }
      else if (/^(be|modal|aux)$/.test(I.type)) { const FIX = { ca: "can", wo: "will", sha: "shall" };
        const Vw = C.V.b.ws.filter(w => w !== negW && !/^n't$/i.test(w.f)).map(w => Object.assign(cpw(w), { f: FIX[lo(w.f)] || w.f, g: -1 }));
        add("pos", "other", stmtW([...Vw, ...C.E.flatMap(u => u.b.ws)]), C.end, { gone: "not" }) }
    }
    // 5. время
    const tw = [...C.pre, ...C.mid].filter(u => !u.sub && u.r === "T").flatMap(u => u.b.ws.map(w => lo(w.f)));
    const fut = tw.some(f => EN.fut.has(f)), past = tw.some(f => EN.past.has(f)), freq = allWords(C).some(w => /^(always|usually|often|sometimes|never|every|rarely|seldom|hardly|nowadays|ever|generally|normally|weekends|mornings|evenings|nights|mondays|tuesdays|wednesdays|thursdays|fridays|saturdays|sundays)$/i.test(w.f));
    const advS = [...C.pre, ...C.post].some(u => u.sub && u.kind !== "rel");
    if (stmt && I.type === "simple" && vc && I.pn && !advS && !allWords(C).some(w => /^born$/i.test(w.f))) {
      if (!I.past && !fut) add("past", "other", stmtW([nw(vc.past)]), C.end, { fv: vc.past });
      if (I.past && !past) add("pres", "other", stmtW([nw(en3(I.pn) ? vc.s : I.l)]), C.end, { fv: en3(I.pn) ? vc.s : I.l });
      if (!fut && !past && !freq && vc.pp && !EN.stat.has(I.l)) add("perf", "other", stmtW([nw(en3(I.pn) ? "has" : "have"), nw(vc.pp)]), C.end, { fv: en3(I.pn) ? "has" : "have", pt: vc.pp });
      if (!past) add("fut", "other", stmtW([nw("will"), nw(I.l)]), C.end, { fv: "will", inf: I.l });
      if (!I.past && !EN.stat.has(I.l) && !past && !freq && vc.ing) add("cont", "other", stmtW([nw(beF(I.pn, false)), nw(vc.ing)]), C.end, { fv: beF(I.pn, false), pt: vc.ing });
    }
    if (stmt && I.type === "be" && !negW && I.pn && !advS && !allWords(C).some(w => /^born$/i.test(w.f))) {
      if (!I.past && !fut) add("past", "other", stmtW([nw(beF(I.pn, true))]), C.end, { fv: beF(I.pn, true) });
      if (I.past && !past) add("pres", "other", stmtW([nw(beF(I.pn, false))]), C.end, { fv: beF(I.pn, false) });
    }
    // 6. модальный
    if (stmt && I.type === "simple" && vc && !I.past && !EN.stat.has(I.l)) { const md = /^(fs|fp)$/.test(I.pn) ? "can" : "should"; add("modal", "complex", stmtW([nw(md), nw(I.l)]), C.end, { fv: md, inf: I.l }) }
    if (ynq && I.type === "do" && !I.past && !negW && !EN.stat.has(I.l)) add("modal", "complex", seq([[nw("Can")], Sx, ...C.E, ...mid, ...C.post]), "?", { fv: "can", inf: I.l });
    // 7. придаточное
    if (stmt && ok && !/!/.test(C.end)) { const frm = S0.length === 1 && /^(I|we)$/i.test(S0[0].f) ? ["You", "know"] : ["I", "think"];
      add("think", "complex", [nw(frm[0]), nw(frm[1]), nw("that"), ...low([...fr(fronts), ...seq([Sx, Vg(), ...mid, ...C.post])])], ".", { fr: frm.join(" ") }) }
    if ((ynq || wq) && ok && !negW) {
      let Vs = null;
      if (I.type === "do" && vc) Vs = [nw(I.past ? vc.past : en3(I.pn) ? vc.s : I.l)];
      else if (I.type !== "do" && I.type !== "simple") Vs = [nw(lo(I.fv.f)), ...C.E.flatMap(u => u.b.ws)];
      if (Vs) { const two = /^you$/i.test(S0[0].f), lead = two ? [nw("I"), nw("want"), nw("to"), nw("know")] : [nw("Do"), nw("you"), nw("know")];
        const W1 = wq ? low(WD(C.pre[0])) : [nw("if")];
        add("know", "complex", [...lead, ...W1, ...low(seq([Sx, placeV(Vs), ...mid, ...C.post]))], two ? "." : "?", {}) }
    }
    // 8. пассив
    if (stmt && I.type === "simple" && vc && vc.pp && !/^(have|get|like|love|want|need|cost|be|let|become|seem|know|go|come|live|weigh|mean|feel)$/.test(I.l)) {
      const Os = mid.filter(u => !u.sub && u.r === "O");
      if (Os.length === 1 && mid.indexOf(Os[0]) === 0 && Os[0].b.ws.every(w => w.o && /^(DET|ADJ|NOUN|PROPN|PRON|NUM)$/.test(w.o.up)) && Os[0].b.ws.some(w => /^(NOUN|PROPN)$/.test(w.o.up) || w.o.up === "PRON" && EN.obj[lo(w.f)])) {
        const ow = Os[0].b.ws, one = ow.length === 1 && ow[0].o.up === "PRON";
        if (!(one && !EN.obj[lo(ow[0].f)]) && !ow.some(w => /^(PRP\$)$/.test(w.o.xp) && /^(my|your|our)$/i.test(w.f) && false)) {
          const nS = one ? [nw(EN.obj[lo(ow[0].f)])] : ow.map(w => Object.assign(cpw(w), { g: -1 }));
          const npn = one ? (ENP[EN.obj[lo(ow[0].f)]] || "ts") : (ow.some(w => w.o.ft && w.o.ft.Number === "Plur" || /^NNP?S$/.test(w.o.xp)) ? "tp" : "ts");
          const pr = S0.length === 1 && S0[0].o && S0[0].o.up === "PRON";
          const agW = pr ? [] : [nw("by"), ...S0.map((w, i) => Object.assign(cpw(w), { f: i === 0 && !(w.o && w.o.up === "PROPN") ? lo(w.f) : w.f, g: -1 }))];
          if (!(pr && /^(it|they|this|that)$/i.test(S0[0].f))) add("pass", "complex", [...fr(fronts), ...seq([blockU(nS, "S"), [nw(beF(npn, I.past))], [nw(vc.pp)], agW, ...mid.filter(u => u !== Os[0]), ...C.post])], C.end, { fv: beF(npn, I.past), pt: vc.pp, agent: agW.length ? realize(agW, "en") : "" });
        } } }
    // 9. проще
    if (stmt || ynq || wq) { const gone = [];
      const keep = u => { if (u.sub) { if (u.kind === "adv" || u.kind === "rel") { gone.push(...u.ws.map(w => w.f)); return false } return true }
        if (/^(T|C)$/.test(u.r) && !(wq && C.pre[0] === u) && !(I.type === "be" && u.b.ws.some(w => w.o && w.o.up === "NUM")) || u.r === "M" && u.b.ws.length === 1 && u.b.ws[0].o && u.b.ws[0].o.up === "ADV" && /ly$/i.test(u.b.ws[0].f)) { gone.push(...u.b.ws.map(w => w.f)); return false }
        if (u.r === "X" && u.b.ws.length === 1 && EN.prt.has(lo(u.b.ws[0].f))) { gone.push(u.b.ws[0].f); return false } return true };
      const hasDet = u => u.b.ws.some(y => y.o && /^(DET)$/.test(y.o.up) || y.o && /^(PRP\$|POS)$/.test(y.o.xp));
      const trim = u => { if (u.sub || !u.b || u.b.ws.some(w => w.o && w.o.up === "CCONJ") || I.type === "be" && u.r === "O") return u; const ws = u.b.ws.filter(w => !(w.o && w.o.xp === "JJ" && hasDet(u) && u.b.ws.some(y => y.o && y.o.up === "NOUN" && y.o.i > w.o.i) || w.o && w.o.up === "ADV" && EN.prt.has(lo(w.f)) && u.b.ws.length > 1));
        if (ws.length !== u.b.ws.length) { gone.push(...u.b.ws.filter(w => !ws.includes(w)).map(w => w.f));
          const ws2 = ws.map((w, i) => /^(a|an)$/i.test(w.f) && ws[i + 1] ? Object.assign(cpw(w), { f: (/^[aeiou]/i.test(ws[i + 1].f) && !/^(uni|use|usu|eu|one|once)/i.test(ws[i + 1].f) || /^(hour|honest|honou?r)/i.test(ws[i + 1].f) ? "an" : "a").replace(/^a/, m => /^A/.test(w.f) ? "A" : "a"), g: -1 }) : w);
          return { b: { r: u.b.r, ws: ws2 }, r: u.r } } return u };
      const fr2 = fronts.filter(keep).map(trim), mid2 = C.mid.filter(keep).map(trim), post2 = C.post.filter(keep);
      const vgS = C.vgU.filter(u => !C.advV.includes(u)).flatMap(u => u.b.ws); if (advW.length) gone.push(...advW.map(w => w.f));
      if (gone.length) { let ws;
        if (stmt) ws = [...fr(fr2), ...seq([trim(Sx), vgS, ...mid2.filter(u => u !== Sx), ...post2])];
        else ws = seq([...C.pre.filter(keep).map(trim), C.V, ...ordQ(mid2), ...post2]);
        if (ws.length >= 3) add("simple", "simple", ws, C.end, { gone }) }
      function ordQ(mid2) { const S1 = mid2.find(u => u === Sx || u.b && Sx && Sx.b && u.b.ws[0] === Sx.b.ws[0]); return [S1, ...C.E, ...mid2.filter(u => u !== S1)].filter(Boolean) }
    }
    return out.map(v => Object.assign(v, { I }));
  }
  function wEN(u) {
    if (u.sub || !u.b) return null; const ws = u.b.ws, txt = ws.map(w => lo(w.f)).join(" "), f0 = lo(ws[0].f);
    if (u.r === "T") { if (/^(now|still|already|just|yet|again|then|soon|ever|never)$/.test(txt) || /^(first|at first|at last|in the end|after all)/.test(txt)) return null;
      if (/^(always|usually|often|sometimes|rarely|seldom|every)$/.test(f0) || /^(once|twice)$/.test(f0)) return "How often";
      if (/^for$/.test(f0)) return "How long"; return "When" }
    if (u.r === "L") { if (/^(home|there|here)$/.test(txt) || /^(to|into|towards)$/.test(f0)) return "Where"; if (/^(in|on|near|under|behind|next|inside|outside)$/.test(f0) || f0 === "at" && /^at (home|school|work|the|my|his|her|our|their|a cafe|a restaurant)/.test(txt)) return "Where"; return null }
    if (u.r === "C") return /^(because|for|due)$/.test(f0) ? "Why" : null;
    if (u.r === "M") { if (/^by$/.test(f0) && ws.some(w => /^(bus|car|train|bike|plane|taxi|boat|subway|tram)$/i.test(w.f))) return "How";
      if (ws.length === 1 && ws[0].o && ws[0].o.up === "ADV" && /ly$/.test(f0)) return "How"; if (/^(well|fast|hard|late|early)$/.test(txt)) return "How"; return null }
    return null }

  /* ================= объяснения ================= */
  const Q = s => "«" + s + "»";
  function explain(v, tl) {
    const de = tl === "de", ru = [], uk = [];
    const say = (r, u) => { ru.push(r); uk.push(u) };
    switch (v.op) {
      case "inv": say(`На первое место вынесено ${Q(v.moved.map(x => x.f).join(" "))}; ${de ? "глагол по-прежнему второй, подлежащее — после него" : "порядок «подлежащее — глагол» не меняется"}.`,
        `На перше місце винесено ${Q(v.moved.map(x => x.f).join(" "))}; ${de ? "дієслово все одно друге, підмет — після нього" : "порядок «підмет — дієслово» не змінюється"}.`); break;
      case "yn": say(de ? `Вопрос «да / нет»: глагол ${Q(v.fv)} — на первом месте.` : `Вопрос «да / нет»: вспомогательный глагол ${Q(v.aux)} — перед подлежащим.`,
        de ? `Питання «так / ні»: дієслово ${Q(v.fv)} — на першому місці.` : `Питання «так / ні»: допоміжне дієслово ${Q(v.aux)} — перед підметом.`); break;
      case "wq": say(de ? `Вопросительное слово ${Q(v.wh)} — первое, глагол ${Q(v.fv)} — второй.` : `Вопросительное слово ${Q(v.wh)}, затем ${Q(v.aux)} и подлежащее.`,
        de ? `Питальне слово ${Q(v.wh)} — перше, дієслово ${Q(v.fv)} — друге.` : `Питальне слово ${Q(v.wh)}, далі ${Q(v.aux)} і підмет.`); break;
      case "ans": say(v.yes ? "Ответ «да»: тот же порядок слов, что в утверждении; «ты» в вопросе → «я» в ответе." : de ? `Ответ «нет»: ${Q(v.ngw)} в отрицании.` : "Ответ «нет»: вспомогательный глагол + n't.",
        v.yes ? "Відповідь «так»: той самий порядок слів, що в ствердженні; «ти» в питанні → «я» у відповіді." : de ? `Відповідь «ні»: ${Q(v.ngw)} у запереченні.` : "Відповідь «ні»: допоміжне дієслово + n't."); break;
      case "neg": if (de && v.kein) say(`${Q(v.ngw)} — отрицание существительного (вместо «ein» или без артикля).`, `${Q(v.ngw)} — заперечення іменника (замість «ein» або без артикля).`);
        else if (de) say("«nicht» стоит перед тем, что отрицаем (место, качество, вторая часть глагола), или в конце.", "«nicht» стоїть перед тим, що заперечуємо (місце, якість, друга частина дієслова), або в кінці.");
        else say(`Отрицание: ${Q(v.ngw)}${/^(don't|doesn't|didn't)$/.test(v.ngw) ? " + глагол в начальной форме" : ""}.`, `Заперечення: ${Q(v.ngw)}${/^(don't|doesn't|didn't)$/.test(v.ngw) ? " + дієслово в початковій формі" : ""}.`); break;
      case "pos": say("То же без отрицания.", "Те саме без заперечення."); break;
      case "perf": say(de ? `Perfekt: ${Q(v.fv)} на 2-м месте, ${Q(v.pt)} — в конце.` : `Present Perfect: ${Q(v.fv)} + ${Q(v.pt)}.`, de ? `Perfekt: ${Q(v.fv)} на 2-му місці, ${Q(v.pt)} — у кінці.` : `Present Perfect: ${Q(v.fv)} + ${Q(v.pt)}.`); break;
      case "praet": say(`Präteritum: одна форма глагола — ${Q(v.fv)}.`, `Präteritum: одна форма дієслова — ${Q(v.fv)}.`); break;
      case "praes": case "pres": say(`Настоящее время: ${Q(v.fv)}.`, `Теперішній час: ${Q(v.fv)}.`); break;
      case "past": say(`Прошедшее время: ${Q(v.fv)}.`, `Минулий час: ${Q(v.fv)}.`); break;
      case "fut": say(de ? `Futur I: ${Q(v.fv)} на 2-м месте, ${Q(v.inf)} — в конце.` : `Будущее время: will + ${Q(v.inf)}.`, de ? `Futur I: ${Q(v.fv)} на 2-му місці, ${Q(v.inf)} — у кінці.` : `Майбутній час: will + ${Q(v.inf)}.`); break;
      case "cont": say(`Present Continuous: ${Q(v.fv)} + ${Q(v.pt)} — действие прямо сейчас.`, `Present Continuous: ${Q(v.fv)} + ${Q(v.pt)} — дія саме зараз.`); break;
      case "modal": say(de ? `Модальный глагол ${Q(v.fv)} — на месте глагола, ${Q(v.inf)} уходит в конец в начальной форме.` : `Модальный глагол ${Q(v.fv)} + ${Q(v.inf)} без «to».`,
        de ? `Модальне дієслово ${Q(v.fv)} — на місці дієслова, ${Q(v.inf)} іде в кінець у початковій формі.` : `Модальне дієслово ${Q(v.fv)} + ${Q(v.inf)} без «to».`); break;
      case "dass": say(`В придаточном с «dass» глагол ${Q(v.vf)} — в самом конце.`, `У підрядному з «dass» дієслово ${Q(v.vf)} — у самому кінці.`); break;
      case "ob": say(`Косвенный вопрос с «ob»: глагол ${Q(v.vf)} — в конце.`, `Непряме питання з «ob»: дієслово ${Q(v.vf)} — у кінці.`); break;
      case "wind": say(`Косвенный вопрос: W-слово в начале придаточного, глагол ${Q(v.vf)} — в конце.`, `Непряме питання: W-слово на початку підрядного, дієслово ${Q(v.vf)} — у кінці.`); break;
      case "think": say("Придаточное после «that»: порядок слов как в обычном утверждении.", "Підрядне після «that»: порядок слів як у звичайному ствердженні."); break;
      case "know": say("Косвенный вопрос: без «do / does / did», подлежащее перед глаголом.", "Непряме питання: без «do / does / did», підмет перед дієсловом."); break;
      case "denn": say("«denn» не меняет порядок слов: после него глагол на 2-м месте (в «weil» — в конце).", "«denn» не змінює порядок слів: після нього дієслово на 2-му місці (у «weil» — у кінці)."); break;
      case "deshalb": say("«deshalb» занимает первое место — глагол сразу после него, подлежащее — за глаголом.", "«deshalb» займає перше місце — дієслово одразу після нього, підмет — за дієсловом."); break;
      case "pass": say(de ? `Пассив: ${Q(v.fv)} + ${Q(v.pt)}${v.agent ? `; кто делает — ${Q(v.agent)}` : ""}.` : `Пассив: ${Q(v.fv)} + ${Q(v.pt)}; кто делает — после «by».`,
        de ? `Пасив: ${Q(v.fv)} + ${Q(v.pt)}${v.agent ? `; хто робить — ${Q(v.agent)}` : ""}.` : `Пасив: ${Q(v.fv)} + ${Q(v.pt)}; хто робить — після «by».`); break;
      case "simple": say(`Без второстепенного: ${Q(v.gone.join(" "))}.`, `Без другорядного: ${Q(v.gone.join(" "))}.`); break;
      case "sie": say(`Вежливая просьба на «Вы»: ${Q(v.fv)} + «Sie».`, `Ввічливе прохання на «Ви»: ${Q(v.fv)} + «Sie».`); break;
      case "du": say(`Просьба на «ты»: ${Q(v.fv)} без подлежащего.`, `Прохання на «ти»: ${Q(v.fv)} без підмета.`); break;
      case "impq": say(`Просьба вопросом: ${Q(v.fv)} … ${Q(v.inf)}?`, `Прохання питанням: ${Q(v.fv)} … ${Q(v.inf)}?`); break;
    }
    return { ru, uk };
  }
  // темы Грамматики, которые показывает вариант
  const GR = { de: { yn: ["fragen"], wq: ["fragen"], neg: ["negation"], pos: [], ans: ["negation"], perf: ["perfekt"], praet: ["praeteritum"], praes: ["praesens"], fut: ["futur"], modal: ["modal"],
      dass: ["weil"], ob: ["indirekt"], wind: ["indirekt"], denn: ["konnektoren"], deshalb: ["konnektoren"], pass: ["passiv"], inv: ["wortstellung"], simple: [], sie: ["imperativ"], du: ["imperativ"], impq: ["modal"] },
    en: { yn: ["questions"], wq: ["questions"], neg: ["do"], pos: [], ans: ["do"], perf: ["presperf"], past: ["past"], pres: ["presentsimple"], fut: ["future"], cont: ["continuous"], modal: ["can"],
      think: ["reported"], know: ["questions"], pass: ["passive"], inv: [], simple: [] } };

  /* ================= проверка обратным разбором ================= */
  async function check(v, a0, m0, tl, env) {
    const P = env.P; if (!P) return { ok: true, nochk: 1 };
    const a1 = await P.analyze(v.body || v.s, tl, env.pload).catch(() => null);
    if (!a1 || !a1.ch || !a1.p) return { ok: false, why: "parse" };
    const ch = a1.ch, nMainV = ch.filter(c => c.r === "V" && !c.c).length, subB = ch.filter(c => c.c).length > 0;
    const expMain = /^(denn|deshalb)$/.test(v.op) ? 2 : 1;
    if (nMainV !== expMain) return { ok: false, why: "V" + nMainV };
    if (/^(dass|ob|wind|think|know)$/.test(v.op) && !subB && !(tl === "en" && v.op === "think")) return { ok: false, why: "sub" };
    // роль существительных: S / O на своих местах
    const roles = a => { const R = {}; const tokW = {}; a.p.w.forEach(x => (tokW[x.tok] = tokW[x.tok] || []).push(x)); for (const c of a.ch) if (c.k) for (const k of c.k) for (const x of tokW[k] || []) if (/^(NOUN|PROPN)$/.test(x.up) && !c.c) R[lo(x.f)] = c.r; return R };
    const r0 = roles(a0), r1 = roles(a1);
    for (const n in r0) { if (!(n in r1)) continue; const x = r0[n], y = r1[n];
      if (v.op === "pass") { if (x === "O" && y !== "S" || x === "S" && y === "S") return { ok: false, why: "role " + n + " " + x + ">" + y }; continue }
      if ((x === "S") !== (y === "S") && !(v.op === "wq" || v.op === "simple")) return { ok: false, why: "role " + n + " " + x + ">" + y } }
    // строй: спрягаемый глагол на месте, вторая часть — в конце (то, что мы поставили, разборщик видит так же)
    const mainV = ch.find(c => c.r === "V" && !c.c), mainE = ch.filter(c => c.r === "E" && !c.c).map(c => lo(c.t));
    const STR = /^(perf|praet|praes|past|pres|fut|cont|modal|pass)$/.test(v.op);
    if (STR) { if (!mainV || v.fv && lo(mainV.t).split(" ")[0] !== lo(v.fv)) return { ok: false, why: "fv" };
      const lastB = ch.filter(c => !c.c && c.r !== "P").pop(), e2 = v.pt || v.inf;
      if (e2 && tl === "de" && !(mainE.some(t => t.split(" ").pop() === lo(e2)) || lastB && /^[EO]$/.test(lastB.r) && lo(lastB.t).split(" ").pop() === lo(e2))) return { ok: false, why: "E" };
      if (e2 && tl === "en" && !ch.some(c => !c.c && /^[VE]$/.test(c.r) && lo(c.t).split(" ").includes(lo(e2)))) return { ok: false, why: "E" } }
    if (v.op === "yn" && (ch.find(c => c.r !== "P" && c.r !== "X") || {}).r !== "V") return { ok: false, why: "yn" };
    if (v.op === "wq" && (ch.find(c => c.r !== "P") || {}).r !== "W") return { ok: false, why: "wq" };
    // тема варианта
    if (env.G && env.G.detect && !STR) {
      const d = await env.G.detect(a1, tl, env).catch(() => null), C = d ? d.C : {};
      const need = { de: { neg: () => C.negation, perf: () => C.perfekt, praet: () => C.praeteritum || C.war_hatte, fut: () => C.futur, modal: () => C.modal, pass: () => C.passiv, yn: () => C.fragen, wq: () => C.fragen, sie: () => C.imperativ, du: () => C.imperativ, pos: () => !C.negation },
        en: { perf: () => C.presperf, past: () => C.past || C.pastirr, fut: () => C.future, cont: () => C.continuous, pass: () => C.passive, pos: () => true } }[tl][v.op];
      if (need && !need()) return { ok: false, why: "topic" };
    }
    // согласование: подлежащее-местоимение ↔ спрягаемый глагол (DE)
    if (tl === "de" && env.M && !/^(ob|wind|dass)$/.test(v.op)) {
      const w = a1.p.w, sj = w.find(x => /^nsubj/.test(x.rel) && x.up === "PRON" && DEP.pers[lo(x.f)] && x.f !== "sie" && x.f !== "Sie"), vb = sj && w[sj.h - 1];
      if (sj && vb) { const fv = [vb, ...w.filter(x => x.h === vb.i && /^aux/.test(x.rel))].find(x => /FIN$/.test(x.xp));
        if (fv) { const R = await env.M.analyze("de", fv.f, env.load).catch(() => []); const pn = DEP.pers[lo(sj.f)];
          if (R.length && R.some(r => r.pos === "V") && !R.some(r => r.pos === "V" && r.cells.some(c => c.endsWith("." + pn)))) return { ok: false, why: "agree" } } }
    }
    return { ok: true, a: a1 };
  }

  /* ================= всё вместе ================= */
  V.variants = async function (a, tl, env) {
    env = env || {};
    const m = build(a, tl); if (!m) return [];
    markGroups(m);
    let vs = [];
    try { vs = tl === "de" ? await genDE(m, env) : await genEN(m, env) } catch (e) { if (env.debug) throw e; vs = [] }
    const seen = new Set([lo(a.s)]), out = [];
    for (const v of vs) { const key = lo(v.s); if (seen.has(key)) continue; seen.add(key);
      const c = await check(v, a, m, tl, env); if (env.debug) v.chk = c.why || "ok"; if (!c.ok && !env.keepBad) continue;
      v.bad = !c.ok; v.why = explain(v, tl); v.gr = (GR[tl][v.op] || []).slice(); delete v.I; delete v.moved; out.push(v) }
    return out;
  };
  const PRI = ["simple", "ans", "yn", "wq", "neg", "pos", "perf", "past", "praet", "modal", "dass", "think", "ob", "wind", "know", "denn", "deshalb", "pass", "inv", "sie", "du", "impq", "praes", "pres", "fut", "cont"];
  V.pick = async function (a, tl, env, n) {
    const vs = await V.variants(a, tl, env); n = n || 5;
    const fam = { yn: "q", wq: "q", ans: "a", neg: "n", pos: "n", perf: "t", past: "t", praet: "t", praes: "t", pres: "t", fut: "t", cont: "t", dass: "s", think: "s", ob: "s", wind: "s", know: "s", denn: "c", deshalb: "c" };
    const used = {}, out = [];
    for (const op of PRI) for (const v of vs) { if (v.op !== op || out.includes(v)) continue; const f = fam[op] || op; if ((used[f] || 0) >= (f === "a" ? 2 : 1)) continue; used[f] = (used[f] || 0) + 1; out.push(v); if (out.length >= n) return out }
    return out;
  };
  V.explain = explain;
  V._why = (a, tl) => { const m = build(a, tl); if (!m) return "build"; markGroups(m); const C = clause(m); return C ? "clause ok: pre " + C.pre.map(u => u.sub ? "SUB" : u.r).join(",") + " mid " + C.mid.map(u => u.sub ? "SUB" : u.r).join(",") + " E " + C.E.length + " post " + C.post.length : "clause" };
  if (typeof module !== "undefined" && module.exports) module.exports = V; else root.sdVar = V;
})(typeof self !== "undefined" ? self : this);
