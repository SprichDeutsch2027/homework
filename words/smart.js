/* Умная проверка ответа без ИИ: не просто «верно/неверно», а что именно не так — артикль, форма слова, окончание,
   умлаут, большая буква, sich, перепутанное слово темы, опечатка (с подсветкой букв).
   Формы слов — words/data/forms_<de|en>.json (собирает tools/smart_build.py из морфологии «Чтива»: Викисловарь, lemminflect).
   Работает в браузере (window.WRSmart) и в node (tools/smart_test.js).
   diag(ответ, эталон, {tl, mode: "word" | "form", forms, lex, L}) → {ok, kind, note}
     mode "word" — ученик пишет само слово (как в словаре); "form" — пропуск в предложении, нужна именно эта форма.
     ok: true — засчитано (может быть с замечанием note), false — нет; note — готовый HTML на языке ученика (L: uk | ru). */
(function (root) {
  "use strict";
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const clean = s => String(s || "").replace(/<[^>]+>/g, "").replace(/[.,!?;:„“”"«»()]/g, " ").replace(/\s+/g, " ").trim();
  const low = s => clean(s).toLowerCase();
  const translit = s => s.replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss");
  const noUml = s => s.replace(/ä/g, "a").replace(/ö/g, "o").replace(/ü/g, "u").replace(/ß/g, "ss");
  const ART = { de: ["der", "die", "das"], en: ["the", "a", "an", "to"] };
  const GEN = { der: 0, die: 1, das: 2 };
  function lev(a, b) {
    const m = a.length, n = b.length, d = Array.from({ length: m + 1 }, (_, i) => [i, ...Array(n).fill(0)]);
    for (let j = 1; j <= n; j++) d[0][j] = j;
    for (let i = 1; i <= m; i++) for (let j = 1; j <= n; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return d;
  }
  const dist = (a, b) => lev(a, b)[a.length][b.length];
  /* эталон с подсветкой букв, которые у ученика другие или пропущены */
  function diffHTML(ans, t) {
    const a = ans.toLowerCase(), b = t.toLowerCase(), d = lev(a, b); let i = a.length, j = b.length; const mark = Array(b.length).fill(false);
    while (i > 0 || j > 0) {
      if (i > 0 && j > 0 && d[i][j] === d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)) { if (a[i - 1] !== b[j - 1]) mark[j - 1] = true; i--; j-- }
      else if (j > 0 && d[i][j] === d[i][j - 1] + 1) { mark[j - 1] = true; j-- }
      else { if (j < b.length) mark[j] = true; else if (j > 0) mark[j - 1] = true; i-- }
    }
    let h = "", on = false;
    for (let k = 0; k < t.length; k++) { if (mark[k] !== on) { h += on ? "</b>" : '<b class="dif">'; on = mark[k] } h += esc(t[k]) }
    return `<span class="de">${h}${on ? "</b>" : ""}</span>`;
  }
  const M = {
    uk: {
      caseN: "Іменники в німецькій пишуться з великої літери: {t}.", uml: "Зараховано. Правильно з умлаутом: {t}.", ss: "Зараховано. Правильно з ß: {t}.",
      umlMiss: "Майже! Тут умлаут: {d}.", needArt: "Зараховано. Вчи разом з артиклем: {t}.", needArtEn: "Зараховано. Повна форма: {t}.",
      art: "Слово правильне, але артикль інший: <b class=\"de\">{a}</b> — {g}.", sich: "Зараховано. Не забувай <b class=\"de\">sich</b>: {t}.",
      lemma: "Зараховано: <b class=\"de\">{a}</b> — це {f} слова {t}. У словнику: {t}.",
      form: "Те саме слово, але інша форма. Тут потрібно {t} — {f}.", formWas: " У відповіді — {f}.",
      adj: "Закінчення прикметника залежить від роду, відмінка й артикля. Тут: {d}.", plural: "Тут потрібна множина: {t}.", singular: "Тут потрібна однина: {t}.",
      typo: "Зараховано, але є описка: {d}.", close: "Майже, перевір літери: {d}.", other: "Це інше слово: <b class=\"de\">{w}</b> — «{tr}».",
      g: ["чоловічий рід", "жіночий рід", "середній рід"],
      tag: { Inf: "початкова форма (інфінітив)", "Präs.1Sg": "форма для ich (теперішній час)", "Präs.2Sg": "форма для du (теперішній час)", "Präs.3Sg": "форма для er/sie/es (теперішній час)",
        "Präs.2Pl": "форма для ihr (теперішній час)", "Präs.Pl": "форма для wir/sie/Sie", Part2: "дієприкметник Partizip II (для Perfekt)", "Prät.1/3Sg": "минулий час Präteritum",
        "Konj2.1/3Sg": "Konjunktiv II", Komp: "вищий ступінь (Komparativ)", Sup: "найвищий ступінь (Superlativ)",
        VBZ: "форма для he/she/it (-s)", VBD: "минулий час (Past Simple)", VBN: "третя форма (Past Participle)", VBG: "форма на -ing", VB: "початкова форма", VBP: "початкова форма",
        NNS: "множина", NN: "однина", JJR: "вищий ступінь", JJS: "найвищий ступінь" }
    },
    ru: {
      caseN: "Существительные в немецком пишутся с большой буквы: {t}.", uml: "Засчитано. Правильно с умлаутом: {t}.", ss: "Засчитано. Правильно с ß: {t}.",
      umlMiss: "Почти! Здесь умлаут: {d}.", needArt: "Засчитано. Учи вместе с артиклем: {t}.", needArtEn: "Засчитано. Полная форма: {t}.",
      art: "Слово верное, но артикль другой: <b class=\"de\">{a}</b> — {g}.", sich: "Засчитано. Не забывай <b class=\"de\">sich</b>: {t}.",
      lemma: "Засчитано: <b class=\"de\">{a}</b> — это {f} слова {t}. В словаре: {t}.",
      form: "То же слово, но другая форма. Здесь нужно {t} — {f}.", formWas: " В ответе — {f}.",
      adj: "Окончание прилагательного зависит от рода, падежа и артикля. Здесь: {d}.", plural: "Здесь нужно множественное число: {t}.", singular: "Здесь нужно единственное число: {t}.",
      typo: "Засчитано, но есть опечатка: {d}.", close: "Почти, проверь буквы: {d}.", other: "Это другое слово: <b class=\"de\">{w}</b> — «{tr}».",
      g: ["мужской род", "женский род", "средний род"],
      tag: { Inf: "начальная форма (инфинитив)", "Präs.1Sg": "форма для ich (настоящее время)", "Präs.2Sg": "форма для du (настоящее время)", "Präs.3Sg": "форма для er/sie/es (настоящее время)",
        "Präs.2Pl": "форма для ihr (настоящее время)", "Präs.Pl": "форма для wir/sie/Sie", Part2: "причастие Partizip II (для Perfekt)", "Prät.1/3Sg": "прошедшее время Präteritum",
        "Konj2.1/3Sg": "Konjunktiv II", Komp: "сравнительная степень (Komparativ)", Sup: "превосходная степень (Superlativ)",
        VBZ: "форма для he/she/it (-s)", VBD: "прошедшее время (Past Simple)", VBN: "третья форма (Past Participle)", VBG: "форма на -ing", VB: "начальная форма", VBP: "начальная форма",
        NNS: "множественное число", NN: "единственное число", JJR: "сравнительная степень", JJS: "превосходная степень" }
    }
  };
  const fill = (s, o) => s.replace(/\{(\w+)\}/g, (m, k) => o[k] != null ? o[k] : "");
  const W = t => `<b class="de">${esc(t)}</b>`;
  const splitArt = (s, tl) => { const p = s.split(" "); return p.length > 1 && (ART[tl] || []).includes(p[0].toLowerCase()) ? [p[0].toLowerCase(), p.slice(1).join(" ")] : ["", s] };
  /* разборы слова по таблице форм: [[лемма, часть речи, метка]] */
  function parses(forms, w) {
    if (!forms || !w) return [];
    const f = forms.f || forms, k = w.toLowerCase(), r = f[k] || [];
    return r.map(x => ({ lemma: x[0], pos: x[1], tag: x[2] }));
  }
  function tagLabel(m, p, tl) {
    if (!p) return "";
    if (p.pos === "N" && tl === "de") return (p.tag & 0xF0) && !(p.tag & 0x0F) ? m.tag.NNS : (p.tag & 0x0F) && !(p.tag & 0xF0) ? m.tag.NN : "";
    const parts = String(p.tag).split("|").map(t => t.replace(/^Konj2\.1\/3Sg$/, "Konj2.1/3Sg"));
    const t = parts.find(x => m.tag[x]) || (p.tag === "Komp/Pos" ? "Komp" : "");
    return m.tag[t] || "";
  }
  const sameLemma = (pa, pb) => pa.some(a => pb.some(b => a.lemma.toLowerCase() === b.lemma.toLowerCase() && a.pos === b.pos));
  /* пара разборов с общей леммой; при выборе — сначала глагол, потом прилагательное, потом существительное (costs: to cost, а не «расходы») */
  const PRI = { V: 0, A: 1, N: 2 };
  function pickPair(pa, pb, want) {
    const pairs = [];
    for (const a of pa) for (const b of pb) if (a.lemma.toLowerCase() === b.lemma.toLowerCase() && a.pos === b.pos) pairs.push([a, b]);
    pairs.sort((x, y) => (x[0].pos === want ? -1 : 0) - (y[0].pos === want ? -1 : 0) || (PRI[x[0].pos] ?? 3) - (PRI[y[0].pos] ?? 3));
    return pairs[0] || [pa[0], pb[0]];
  }

  function diag(answer, target, o) {
    o = o || {}; const tl = o.tl || "de", m = M[o.L] || M.uk, mode = o.mode || "word";
    const A = clean(answer), T = clean(target).replace(/\s*\(.*?\)/g, "");
    if (!A) return { ok: false, kind: "empty", note: "" };
    if (A === T) return { ok: true, kind: "exact", note: "" };
    const a = A.toLowerCase(), t = T.toLowerCase();
    // регистр: в немецком существительные с большой буквы
    if (a === t) {
      const tw = T.split(" "), aw = A.split(" ");
      const noun = tl === "de" && tw.some((w, i) => /^[A-ZÄÖÜ]/.test(w) && aw[i] && !/^[A-ZÄÖÜ]/.test(aw[i]) && !(mode === "word" && i === 0 && ["der", "die", "das"].includes(w.toLowerCase())));
      return { ok: true, kind: "case", note: noun ? fill(m.caseN, { t: W(T) }) : "" };
    }
    // умлауты и ß, написанные как ae/oe/ue/ss
    if (tl === "de" && translit(a) === translit(t)) return { ok: true, kind: "uml", note: fill(/ß/.test(t) && !/[äöü]/.test(t) ? m.ss : m.uml, { t: W(T) }) };
    const [aArt, aBare] = splitArt(A, tl), [tArt, tBare] = splitArt(T, tl);
    const ab = aBare.toLowerCase(), tb = tBare.toLowerCase();
    // артикль
    if (mode === "word" && tArt && ab === tb) {
      if (!aArt) return { ok: true, kind: "needArt", note: fill(tl === "de" ? m.needArt : m.needArtEn, { t: W(T) }) };
      if (tl === "de" && aArt !== tArt) return { ok: false, kind: "article", note: fill(m.art, { a: tArt, g: m.g[GEN[tArt]] }) };
      return { ok: true, kind: "art", note: "" };
    }
    if (mode === "word" && tArt && tl === "de" && translit(ab) === translit(tb)) {
      if (aArt && aArt !== tArt) return { ok: false, kind: "article", note: fill(m.art, { a: tArt, g: m.g[GEN[tArt]] }) };
      return { ok: true, kind: "uml", note: fill(m.uml, { t: W(T) }) };
    }
    // sich
    if (tl === "de" && /^sich /.test(tb) && ab === tb.slice(5)) return { ok: true, kind: "sich", note: fill(m.sich, { t: W(T) }) };
    // умлаут пропущен (a вместо ä)
    if (tl === "de" && noUml(a) === noUml(t) && a !== t) return { ok: false, kind: "umlMiss", note: fill(m.umlMiss, { d: diffHTML(A, T) }) };
    if (tl === "de" && mode === "word" && tArt && noUml(ab) === noUml(tb)) return { ok: false, kind: "umlMiss", note: fill(m.umlMiss, { d: diffHTML(A, T) }) };
    // то же слово, другая форма
    const one = s => s.split(" ").length === 1;
    if (one(ab) && one(tb)) {
      const pa = parses(o.forms, ab), pt = parses(o.forms, tb);
      if (pa.length && pt.length && sameLemma(pa, pt)) {
        const [x, y] = pickPair(pa, pt, /^to /i.test(T) ? "V" : null), fa = tagLabel(m, x, tl);
        let ft = tagLabel(m, y, tl);
        if (mode === "form" && tl === "de" && y.pos === "V" && /(^|\|)Inf(\||$)/.test(y.tag)) ft = m.tag["Präs.Pl"];
        if (mode === "word") return { ok: true, kind: "lemma", note: fill(m.lemma, { a: esc(aBare), f: fa || (o.L === "ru" ? "форма" : "форма"), t: W(T) }) };
        if (y.pos === "A" && tl === "de" && x.tag === y.tag) return { ok: false, kind: "adj", note: fill(m.adj, { d: diffHTML(A, T) }) };
        if (y.pos === "N" && tl === "de" && ft) return { ok: false, kind: "num", note: fill(ft === m.tag.NNS ? m.plural : m.singular, { t: W(T) }) };
        return { ok: false, kind: "form", note: fill(m.form, { t: W(T), f: ft || "" }).replace(" — .", ".") + (fa && fa !== ft ? fill(m.formWas, { f: fa }) : "") };
      }
    }
    // опечатка
    const base = mode === "word" && tArt && !aArt ? tb : t, cmpA = mode === "word" && tArt && !aArt ? ab : a;
    const dd = dist(cmpA, base), tol = base.length > 8 ? 2 : base.length > 4 ? 1 : 0;
    if (dd <= tol && dd > 0) return { ok: true, kind: "typo", note: fill(m.typo, { d: diffHTML(A, mode === "word" && tArt && !aArt ? tBare : T) }) };
    // перепутал со словом темы
    if (o.lex) {
      const x = Object.values(o.lex).find(e => e && e.w && e.tr && clean(e.w).toLowerCase() !== t && (clean(e.w).toLowerCase() === a || splitArt(clean(e.w), tl)[1].toLowerCase() === ab));
      if (x) return { ok: false, kind: "other", note: fill(m.other, { w: esc(clean(x.w)), tr: esc(x.tr[o.L] || x.tr.uk || "") }) };
    }
    if (dd <= Math.max(2, Math.round(base.length * .4))) return { ok: false, kind: "close", note: fill(m.close, { d: diffHTML(A, T) }) };
    return { ok: false, kind: "wrong", note: "" };
  }
  const api = { diag, diffHTML, clean, dist };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.WRSmart = api;
})(typeof window !== "undefined" ? window : this);
