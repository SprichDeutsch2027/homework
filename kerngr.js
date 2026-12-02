/* Sprich-Kern · грамматика по разбору (шаг 4 плана «свой языковой движок»; HANDOFF, раздел 30).
   По разбору parse.js (дерево UD + признаки слова: падеж, число, время…) и морфологии morph.js находит, какие из тем Грамматики
   (words/data/gram/<de|en>.json: 60 DE + 51 EN на 02.12) работают в предложении, с «доказательствами» (какие слова), выбирает главные 2–4
   и пишет объяснения ru / uk по шаблонам.
     await sdGram.topics(a, tl, env) → {gr: [id…], cand: {id: {w, ev}}, facts, why: {ru: [], uk: []}}
       a — результат sdParse.analyze (s, ch, p); env = {M: sdMorph, load: загрузчик morph (tl, имя) → объект} — без env темы, которым нужны формы
       (смена гласной, отделяемая приставка у инфинитива, n-Deklination), ищутся только по разбору.
   Два слоя: 1) правила находят все темы, которые реально есть в предложении («кандидаты», вес — насколько тема заметна);
   2) отбор: оценка = вес × приоритет темы (таблица PRI ниже настроена по половине dev 995 эталонов — tools/kern/gr_tune.py),
      показываем темы с оценкой выше порога, не больше 4, главная — первая.
   Экзамен — node tools/kern/exam.js kern (строка «темы Грамматики»). */
(function (root) {
  "use strict";
  const G = {};
  const set = s => new Set(s.split(" "));
  const lo = x => (x && x.f || "").toLowerCase();
  /* ================= НЕМЕЦКИЙ: словари ================= */
  const D = {
    datP: set("aus bei mit nach seit von zu gegenüber außer"),
    accP: set("für durch gegen ohne um entlang"),
    wechsel: set("in an auf über unter vor hinter neben zwischen"),
    genP: set("wegen trotz während statt anstatt innerhalb außerhalb aufgrund oberhalb unterhalb"),
    sein: set("bin bist ist sind seid war warst waren wart wäre wärst wären wärt sei seiest seien seiet sein gewesen"),
    haben: set("habe hast hat haben habt hatte hattest hatten hattet hätte hättest hätten hättet gehabt"),
    werden: set("werde wirst wird werden werdet wurde wurdest wurden wurdet würde würdest würden würdet geworden worden"),
    modal: set("kann kannst können könnt konnte konntest konnten konntet könnte könntest könnten könntet muss musst müssen müsst musste musstest mussten musstet müsste müssten will willst wollen wollt wollte wolltest wollten wolltet soll sollst sollen sollt sollte solltest sollten solltet darf darfst dürfen dürft durfte durften dürfte dürften mag magst mögen mögt mochte mochten möchte möchtest möchten möchtet"),
    modPast: set("konnte konntest konnten konntet musste musstest mussten musstet wollte wolltest wollten wolltet durfte durftest durften mochte mochten"),
    k2: set("wäre wärst wären wärt hätte hättest hätten hättet würde würdest würden würdet könnte könntest könnten könntet müsste müsstest müssten dürfte dürften ginge käme gäbe wüsste"),
    k1: set("sei seiest seien seiet habe könne müsse wolle solle dürfe möge werde gebe komme gehe stehe liege wisse"),
    past: set("war warst waren wart hatte hattest hatten hattet"),
    tNoun: set("uhr tag tage tagen woche wochen wochenende monat monate monaten jahr jahre jahren abend abende morgen vormittag nachmittag mittag nacht nächte montag dienstag mittwoch donnerstag freitag samstag sonntag januar februar märz april mai juni juli august september oktober november dezember sommer winter herbst frühling frühjahr minute minuten stunde stunden sekunde sekunden silvester weihnachten ostern feierabend ende anfang moment zeit ferien semester pause mittagspause jahrhundert uhrzeit geburtstag feiertag wochenenden abendessen frühstück mittagessen"),
    tPrep: set("um am an im in vor nach seit bis ab gegen während zwischen"),
    neg: set("nicht"),
    konn: set("denn deshalb deswegen darum daher trotzdem dennoch sonst außerdem also dann danach zuerst später aber oder sondern und"),
    konnStrong: set("denn deshalb deswegen darum daher trotzdem dennoch sonst außerdem"),
    pair: [["sowohl", "als"], ["weder", "noch"], ["entweder", "oder"], ["zwar", "aber"], ["je", "desto"], ["je", "umso"], ["nicht nur", "sondern"]],
    prt: set("mal doch ja eben halt wohl denn eigentlich schon ruhig bloß nur einfach"),
    sep: set("ab an auf aus bei ein fest fort her hin los mit nach vor weg weiter zu zurück zusammen vorbei heim kennen statt teil fern hoch runter raus rein rüber herein heraus hinaus hinein herunter hinauf entgegen nieder um"),
    vp: { warten: "auf", denken: "an", freuen: "auf über", interessieren: "für", sprechen: "über mit von", reden: "über mit von", träumen: "von", teilnehmen: "an", kümmern: "um", gehören: "zu", erinnern: "an", ärgern: "über",
      bitten: "um", fragen: "nach", bewerben: "um bei", verabreden: "mit", achten: "auf", aufpassen: "auf", gewöhnen: "an", beschweren: "über bei", entschuldigen: "für bei", bedanken: "für bei",
      hoffen: "auf", glauben: "an", lachen: "über", nachdenken: "über", diskutieren: "über", informieren: "über", erzählen: "von", berichten: "über von", halten: "von für",
      vorbereiten: "auf", konzentrieren: "auf", verlassen: "auf", freuen_: "", sorgen: "für", danken: "für", passen: "zu", einladen: "zu", gratulieren: "zu", helfen: "bei", suchen: "nach",
      riechen: "nach", schmecken: "nach", abhängen: "von", leiden: "an unter", sterben: "an", beginnen: "mit", anfangen: "mit", aufhören: "mit", telefonieren: "mit", streiten: "über mit",
      kämpfen: "für gegen um", protestieren: "gegen", fürchten: "vor", schützen: "vor", warnen: "vor", verzichten: "auf", reagieren: "auf", antworten: "auf", zweifeln: "an", arbeiten: "an", beschäftigen: "mit",
      treffen: "mit", unterhalten: "über mit", wundern: "über", aufregen: "über", entscheiden: "für gegen", engagieren: "für", sparen: "auf für", stimmen: "für gegen", rechnen: "mit", ankommen: "auf" },
    pronAD: set("mich mir dich dir ihn ihm uns euch ihnen"),
    einW: /^(ein|eine|einen|einem|einer|eines|kein|keine|keinen|keinem|keiner|keines|mein|meine|meinen|meinem|meiner|meines|dein|deine|deinen|deinem|deiner|deines|sein|seine|seinen|seinem|seiner|seines|ihr|ihre|ihren|ihrem|ihrer|ihres|unser|unsere|unseren|unserem|unserer|euer|eure|euren|eurem|eurer|Ihr|Ihre|Ihren|Ihrem|Ihrer)$/i,
    derW: /^(der|die|das|den|dem|des|dieser|diese|dieses|diesen|diesem|jeder|jede|jedes|jeden|jedem|welcher|welche|welches|welchen|welchem|alle|beide)$/i
  };
  const NVV = [[/\bentscheidung(en)?\s+(treffen|trifft|traf|getroffen)|\b(treffen|trifft|traf|getroffen)\b[^.!?]*\bentscheidung/, "eine Entscheidung treffen"], [/\bzur verfügung\b/, "zur Verfügung stellen / stehen"], [/\bin frage\b/, "in Frage kommen / stellen"],
    [/\brücksicht\b/, "Rücksicht nehmen"], [/\bin anspruch\b/, "in Anspruch nehmen"], [/\bzum ausdruck\b/, "zum Ausdruck bringen"], [/\babschied\b/, "Abschied nehmen"], [/\bbescheid\b/, "Bescheid sagen / geben / wissen"],
    [/\bplatz\s+(nehmen|nimmt|nahm|genommen)|\b(nehmen|nimm|nehmt)\s+sie\s+platz/, "Platz nehmen"], [/\bbezug\b/, "Bezug nehmen"], [/\bin kraft\b/, "in Kraft treten"], [/\beinfluss\b/, "Einfluss nehmen"], [/\bkritik\s+(üben|übt)/, "Kritik üben"],
    [/\b(eine|die)\s+frage\s+(stellen|stellt|gestellt)|\b(stellen|stellt|stellte)\b[^.!?]*\bfrage\b/, "eine Frage stellen"], [/\bin ordnung\s+(bringen|gebracht)/, "in Ordnung bringen"], [/\bin gang\b/, "in Gang setzen / kommen"], [/\bzur sprache\b/, "zur Sprache bringen"],
    [/\bmühe\s+geben|\bgibt sich\b[^.!?]*\bmühe|\bgeben sich\b[^.!?]*\bmühe/, "sich Mühe geben"], [/\bden vorzug\b/, "den Vorzug geben"], [/\bunter druck\b/, "unter Druck setzen / stehen"], [/\bzu ende\s+(bringen|gehen|geht)/, "zu Ende bringen / gehen"]];
  /* ================= АНГЛИЙСКИЙ: словари ================= */
  const E = {
    be: set("am is are was were be been being 'm 's 're"),
    have: set("have has had having 've 'd"),
    tNoun: set("morning mornings evening evenings night nights afternoon afternoons day days week weeks weekend weekends month months year years monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december summer winter autumn fall spring o'clock noon midnight christmas holidays birthday time"),
    tPrep: set("at on in"),
    pPrep: set("in on at under next behind between near above below opposite inside outside into onto"),
    quant: set("some any much many lot lots few little enough several plenty"),
    freq: set("always usually often sometimes never rarely seldom normally ever hardly"),
    objPr: set("me him us them"),
    possPr: set("mine yours hers ours theirs"),
    oblig: set("must mustn't should shouldn't ought"),
    rep: set("said told asked explained answered replied promised"),
    neg1: set("never rarely seldom hardly little"),
    irr: set("went saw came took got made had did gave found knew thought told became left felt brought began kept held wrote stood heard let meant set met ran paid sat spoke lay led read grew lost fell sent built understood drew broke spent cut rose drove bought wore chose sang swam ate drank forgot hid hit hurt put shut slept stole taught threw woke won flew fought caught")
  };
  /* ================= общий разбор дерева ================= */
  function tree(a) {
    const p = a.p, w = p.w, n = w.length, kids = Array.from({ length: n + 1 }, () => []);
    w.forEach(x => kids[x.h].push(x.i));
    const W = i => w[i - 1];
    const CL = /^(root|advcl|ccomp|csubj|acl|parataxis|conj|xcomp)/;
    const isHead = i => { const x = W(i); if (x.rel === "root") return true; if (!CL.test(x.rel)) return false;
      return x.up === "VERB" || x.up === "AUX" || kids[i].some(k => /^(cop|nsubj|aux|mark)/.test(W(k).rel)) };
    const head = new Array(n + 1).fill(0);
    for (let i = 1; i <= n; i++) { let j = i, g = 0; while (j && !isHead(j) && g++ < 50) j = W(j).h; head[i] = j || i }
    const sub = c => kids[c].some(k => /^mark/.test(W(k).rel) && W(k).xp !== "PTKZU" && W(k).xp !== "TO") || /^acl/.test(W(c).rel) && kids[c].some(k => /^(PRELS|PRELAT|WDT|WP|WP\$)$/.test(W(k).xp) || kids[k].some(j => /^(PRELS|PRELAT|WDT|WP\$)$/.test(W(j).xp)));
    // блок (из fields) для каждого слова: роль
    const roleOf = new Array(n + 1).fill("");
    const tokW = {}; w.forEach(x => (tokW[x.tok] = tokW[x.tok] || []).push(x.i));
    for (const c of a.ch || []) if (c.k) for (const k of c.k) for (const i of tokW[k] || []) roleOf[i] = c.r;
    const span = (i, stop) => { const out = [i], st = [i]; while (st.length) { const j = st.pop(); for (const k of kids[j]) if (!(stop && stop(k))) { out.push(k); st.push(k) } } return out.sort((x, y) => x - y) };
    const text = ids => ids.map(i => W(i).f).join(" ").replace(/ ([,.!?;:])/g, "$1");
    return { p, w, n, W, kids, head, sub, roleOf, span, text };
  }
  const caseOf = (T, i) => {                 // падеж именной группы: сеть (ft.Case) у слова, иначе у артикля
    const x = T.W(i); if (x.ft && x.ft.Case) return x.ft.Case;
    for (const k of T.kids[i]) { const y = T.W(k); if (/^det/.test(y.rel) && y.ft && y.ft.Case) return y.ft.Case }
    return "";
  };
  /* ================= DE ================= */
  async function detectDE(a, env) {
    const T = tree(a), { w, W, kids, n } = T, C = {}, facts = [];
    const add = (id, wt, ev) => { const c = C[id]; if (!c || wt > c.w) C[id] = { w: wt, ev: ev || (c && c.ev) || {} } };
    const s = a.s.trim(), q = /\?\s*$/.test(s), excl = /!\s*$/.test(s);
    const M = env && env.M, load = env && env.load;
    const mo = async (f, pos) => { if (!M || !load) return null; try { const r = await M.analyze("de", f, load); return r.find(x => x.pos === pos && x.cells.length) || null } catch (e) { return null } };
    const fins = w.filter(x => /(FIN|IMP)$/.test(x.xp) && !/^(ja|nein|oh|ach|danke|bitte|okay|ok|hallo|tschüss|na|nun|hm)$/i.test(x.f));
    const ppOf = i => kids[i].map(W).find(y => y.rel === "case" && y.up === "ADP");
    /* --- просьба: глагол первым (после bitte / обращения), без вопроса; «Erzähl …» сеть иногда считает существительным --- */
    const lead = w.filter(x => x.up !== "PUNCT" && !/^(bitte|und|ja|okay|ok)$/i.test(x.f)).filter(x => T.roleOf[x.i] !== "X" || /^(VERB|AUX)$/.test(x.up) || /(FIN|IMP)$/.test(x.xp))[0];
    if (lead && !q && !T.sub(T.head[lead.i])) {
      const nx = W(lead.i + 1), lf = lo(lead);
      let imp = lead.xp === "VVIMP" || lead.ft && lead.ft.Mood === "Imp";
      if (!imp && /^(VV|VA)FIN$/.test(lead.xp) && nx && lo(nx) === "sie" && /en$/.test(lf) && !D.modal.has(lf)) imp = true;
      if (!imp && M && (lead.up === "NOUN" || /FIN$/.test(lead.xp)) && lead.i <= 3) { const r = await mo(lead.f, "V"); if (r && r.cells.some(c => /^imp/.test(c)) && !(nx && /^(ich|du|er|es|wir|ihr|man)$/i.test(nx.f)) && !(lead.up === "NOUN" && nx && /^(ist|sind|war|hat)$/.test(lo(nx)))) imp = true }
      if (!imp && !fins.length && w.some(x => x.xp === "VVINF" && x.rel === "root") && !w.some(x => /^nsubj/.test(x.rel))) imp = true;   // Die Taste 1 drücken.
      if (imp) { add("imperativ", 3, { v: lead.f, sie: !!(nx && nx.f === "Sie") }); facts.push(["imp", lead.f]); C._imp = { w: 0, ev: { i: lead.i } }
        if (M && lead.up === "NOUN") { const r = await mo(lead.f, "V"); if (r) { const base = r.l.slice((r.sep || "").length).replace(/e?n$/, ""), ts = (r.para.c["pres.indicative.ts"] || "").split(" ")[0], v0 = x => (x.match(/[aeiouäöü]+/g) || []).join(""); if (ts && v0(ts.replace(/e?t$/, "")) !== v0(base)) add("vokalwechsel", 2.5, { v: lead.f, inf: r.l }) } } }
    }
    /* --- глагол: время, вспомогательные, наклонение --- */
    for (const v of fins) {
      if (C._imp && C._imp.ev.i === v.i) { if (M) { const r = await mo(v.f, "V"); if (r) { const base = r.l.slice((r.sep || "").length).replace(/e?n$/, ""), ts = (r.para.c["pres.indicative.ts"] || "").split(" ")[0], v0 = x => (x.match(/[aeiouäöü]+/g) || []).join(""); if (ts && v0(ts.replace(/e?t$/, "")) !== v0(base) && !/^(sein|haben|werden)$/.test(r.l)) add("vokalwechsel", 2.5, { v: v.f, inf: r.l }); if (r.sep) add("trennbar", 3, { v: v.f, inf: r.l }) } } continue }
      const f = lo(v), hd = W(v.h) || v, isAux = /^(aux|cop)/.test(v.rel), sub = T.sub(T.head[v.i]), ft = v.ft || {};
      const hp = isAux ? hd : null, hx = hp ? hp.xp : "";
      const others = isAux ? kids[v.h].map(W).filter(y => /^aux/.test(y.rel) && y !== v) : [];
      if (v.xp === "VVIMP" && !sub) { add("imperativ", 3, { v: v.f }); facts.push(["imp", v.f]); continue }
      if (D.modal.has(f)) {
        const inf = isAux || v.rel === "aux" ? hd : kids[v.i].map(W).find(y => /VINF$/.test(y.xp) && /^(xcomp|aux|obj)/.test(y.rel));
        if (D.modPast.has(f)) add("war_hatte", 2.2, { v: v.f });
        else if (D.k2.has(f) || ft.Mood === "Sub") add("konj2", /^könnt|^dürft/.test(f) && q ? 1.4 : 2, { v: v.f, inf: inf && inf.f });
        add("modal", 3, { v: v.f, inf: inf && inf.f });
        if (inf && kids[inf.i].some(k => W(k).rel === "aux:pass" && /^(werden)$/.test(lo(W(k))))) add("passiv2", 3, { v: v.f });
        facts.push(["modal", v.f, inf ? inf.f : "", !sub && v.i === 1]);
        continue }
      if (D.haben.has(f) || D.sein.has(f)) {
        let pp = hp && /VPP$/.test(hx) ? hp : null, ppV = null;
        if (!pp && hp && /^(VVINF|ADJD|VVFIN)$/.test(hx) && /^(\w*ge\w+(t|en)|\w+iert)$/i.test(hp.f) && M) { ppV = await mo(hp.f, "V"); if (ppV && ppV.cells.includes("pt2")) pp = hp }
        if (pp && D.sein.has(f) && M && !/^(gewesen|geworden|geblieben)$/i.test(pp.f)) {        // sein + Partizip: Perfekt (ist gefahren) или состояние (ist geöffnet, waren gefüllt)?
          ppV = ppV || await mo(pp.f, "V");
          if (ppV && ppV.cells.includes("pt2") && !/s/.test(ppV.aux || "h")) { add("passiv", 1.6, { v: v.f, pp: pp.f, zustand: 1 }); add("sein", 2, { v: v.f }); continue } }
        if (pp && !(v.rel === "cop")) {
          if (others.some(y => lo(y) === "worden")) { add("passiv2", 3, { v: v.f, pp: pp.f }); continue }
          if (D.sein.has(f) && !ppV && M) ppV = await mo(pp.f, "V");
          if (/^(hätte|hättest|hätten|hättet|wäre|wärst|wären|wärt)$/.test(f)) { add("konj2_verg", 3, { v: v.f, pp: pp.f }); facts.push(["perf", v.f, pp.f, !sub && v.i === 1]); continue }
          if (D.past.has(f)) { add("plusquam", 3, { v: v.f, pp: pp.f }); facts.push(["perf", v.f, pp.f, !sub && v.i === 1]); continue }
          const sAux = ppV ? /s/.test(ppV.aux || "") : null;              // с sein образует Perfekt (fahren, gehen) — значит, это Perfekt, а не пассив
          if (D.sein.has(f) && sAux === false || D.sein.has(f) && sAux === null && (v.rel === "aux:pass" || kids[pp.i].some(k => W(k).rel === "obl:agent"))) { add("passiv", 2, { v: v.f, pp: pp.f }); continue }
          add("perfekt", 3, { v: v.f, pp: pp.f, aux: D.sein.has(f) ? "sein" : "haben" }); facts.push(["perf", v.f, pp.f, !sub && v.i === 1]); continue }
        if (D.sein.has(f)) {
          if (/^(sei|seien|seiest)$/.test(f)) add("konj1", 3, { v: v.f });
          else if (D.k2.has(f)) add("konj2", 3, { v: v.f });
          else if (D.past.has(f)) { add("war_hatte", 3, { v: v.f }); add("sein", 1.2, { v: v.f }) }
          else add("sein", 3, { v: v.f });
          if (hp && /VVINF$/.test(hx) && kids[hp.i].some(k => W(k).xp === "PTKZU")) add("zu_inf", 2, {});
          continue }
        if (/^(habe)$/.test(f) && ft.Mood === "Sub") add("konj1", 2, { v: v.f });
        if (D.k2.has(f)) add("konj2", 3, { v: v.f });
        else if (D.past.has(f)) { add("war_hatte", 3, { v: v.f }); add("haben", 1.2, { v: v.f }) }
        else add("haben", 3, { v: v.f });
        continue }
      if (D.werden.has(f)) {
        const inf = hp && /VINF$/.test(hx) ? hp : null, pp = hp && /VPP$/.test(hx) ? hp : null;
        if (pp && v.rel === "aux:pass") { add(others.some(y => /VMFIN|VMINF/.test(y.xp)) ? "passiv2" : "passiv", 3, { v: v.f, pp: pp.f }); facts.push(["pass", v.f, pp.f, !sub && v.i === 1]); continue }
        if (inf && /^würd/.test(f)) { add("konj2", 3, { v: v.f, inf: inf.f }); facts.push(["konj2", v.f, inf.f, !sub && v.i === 1]); continue }
        if (inf) { add("futur", 3, { v: v.f, inf: inf.f }); facts.push(["fut", v.f, inf.f, !sub && v.i === 1]); continue }
        if (/^(wurde|wurdest|wurden|wurdet)$/.test(f)) add("praeteritum", 2, { v: v.f });
        else add("praesens", 1, { v: v.f });
        continue }
      // полный глагол: время и наклонение — по таблицам форм morph.js (сеть почти не видела «ich spreche» и путает его с Präteritum), сеть — запасной вариант
      const r = M ? await mo(v.f, "V") : null, cells = r ? r.cells : [];
      const mPres = cells.some(c => /^pres\.indicative/.test(c)), mPast = cells.some(c => /^past\.indicative/.test(c)), mK1 = cells.some(c => /^pres\.subjunctive-i\.(ts)/.test(c)), mK2 = cells.some(c => /^past\.subjunctive-ii/.test(c));
      if (r && r.sep) add("trennbar", 3, { v: v.f, inf: r.l });
      if (r && (mPres || cells.some(c => /^imp/.test(c)))) {   // смена гласной: du fährst, er isst (эталоны отмечают и «ich fahre»)
        const base = r.l.slice((r.sep || "").length).replace(/e?n$/, ""), ts = (r.para.c["pres.indicative.ts"] || "").split(" ")[0], v0 = x => (x.match(/[aeiouäöü]+/g) || []).join("");
        if (ts && v0(base) && v0(ts.replace(/e?t$/, "")) !== v0(base) && !/^(sein|haben|werden|wissen)$/.test(r.l)) add("vokalwechsel", 2.5, { v: v.f, inf: r.l }) }
      const sj = kids[v.i].map(W).find(y => /^nsubj/.test(y.rel)), sj3 = sj && !/^(ich|du|wir|ihr|sie|Sie)$/.test(sj.f) && (sj.ft ? sj.ft.Number !== "Plur" : true);
      if (mK1 && sj3 && !cells.some(c => /^pres\.indicative\.(ts)$/.test(c))) { add("konj1", 2.5, { v: v.f }); continue }   // er gehöre, sie habe (ich-форма при 3-м лице)
      if (!r && ft.Mood === "Sub" && ft.Tense !== "Past" && /e$/.test(f) && kids[v.i].some(k => /^nsubj/.test(W(k).rel) && !/^(ich|wir|sie)$/i.test(W(k).f))) { add("konj1", 2.5, { v: v.f }); continue }
      if (mK2 && !mPast && !mPres || D.k2.has(f) || !r && ft.Mood === "Sub") { add("konj2", 2.5, { v: v.f }); continue }
      const past = r ? mPast && !mPres : ft.Tense ? ft.Tense === "Past" : /te(st|n|t)?$/.test(f) && !/(arbeite|bitte|warte|teste|rette|achte|leite|richte|antworte|kostet?|weite|heirate)/.test(f);
      if (past) { add("praeteritum", 3, { v: v.f }); continue }
      add("praesens", 2, { v: v.f });
    }
    /* --- части предложения --- */
    if (!fins.length && w.some(x => x.xp === "VVINF") && excl) add("imperativ", 1, {});
    const root = w.find(x => x.rel === "root");
    const mainV = fins.find(x => !T.sub(T.head[x.i])), firstW = w.find(x => x.up !== "PUNCT");
    if (q && mainV) {
      const wh = firstW && /^(PWS|PWAV|PWAT)$/.test(firstW.xp) || firstW && /^(PWS|PWAV|PWAT)$/.test((w[1] || {}).xp || "") && firstW.up === "ADP";
      add("fragen", 3, { wh: wh ? firstW.f : "", v: mainV.f }); facts.push(wh ? ["v2", mainV.f, firstW.f, "W"] : ["q1", mainV.f]) }
    else if (mainV && root && mainV.i > 1 && !facts.some(f => f[0] === "imp")) {
      const fb = (a.ch || []).find(c => c.r !== "P" && c.r !== "K" && c.r !== "X");
      facts.push(["v2", mainV.f, fb ? fb.t : "", fb ? fb.r : ""]) }
    for (const x of w) {
      const l = lo(x);
      if (x.xp === "PTKVZ" || x.rel === "compound:prt") add("trennbar", 3, { v: (W(x.h) || x).f, prt: x.f });
      if (x.xp === "PTKNEG") { add("negation", 3, { w: x.f }); facts.push(["nicht"]) }
      if (/^kein/.test(l) && /^(PIAT|PIS|ART|DET|PRON)$/.test(x.xp + "") || /^kein/.test(l) && x.up === "DET") add("negation", 3, { w: x.f, kein: 1 });
      if (x.xp === "PRF" || x.rel === "expl:pv" || x.up === "PRON" && /^(mich|dich|uns|euch|mir|dir|sich)$/.test(l)) {
        const sj = kids[T.head[x.i]].map(W).find(y => /^nsubj/.test(y.rel)), sl = sj ? lo(sj) : "", hv = W(T.head[x.i]);
        const own = l === "sich" || { mich: "ich", mir: "ich", dich: "du", dir: "du", uns: "wir", euch: "ihr" }[l] === sl || !sj && /^(mich|dich|uns|euch)$/.test(l) && hv && hv.xp === "VVIMP";
        if (own) add("reflexiv", 3, { w: x.f, v: (W(x.h) || x).f });
        else { add("pronomen", 3, { w: x.f, c: /^(mir|dir)$/.test(l) ? "Dat" : "" }); if (/^(mir|dir)$/.test(l)) add("dativ", 1.4, { np: x.f, c: "Dat" }) } }
      if (/^(PPOSAT|PPOSS)$/.test(x.xp) || /^(DET|ADJ|PRON)$/.test(x.up) && /^(mein|dein|unser|euer|eur)(e|en|em|er|es)?$/.test(l) || /^(DET)$/.test(x.up) && /^(sein|ihr)(e|en|em|er|es)?$/.test(l) && /^det/.test(x.rel)) add("possessiv", 2, { w: x.f, np: T.text(T.span(x.h)) });
      if (x.xp === "VVIZU" || x.xp === "PTKZU" && W(x.h) && /INF$/.test(W(x.h).xp) && W(x.h).i > x.i && /(en|ern|eln|n)$/.test(lo(W(x.h)))) add("zu_inf", 3, { w: (W(x.h) || x).f });
      if (x.xp === "KOUI" && /^(um|ohne|statt|anstatt)$/.test(l)) add("zu_inf", 3, { w: x.f });
      if (x.xp === "PRELS" || x.xp === "PRELAT") { let j = x.i - 1; while (j > 0 && !(W(j).up === "NOUN" || W(j).up === "PROPN" || W(j).up === "PRON" && /^(etwas|nichts|alles|das)$/i.test(W(j).f))) j--; add("relativ", 3, { w: x.f, n: j > 0 ? W(j).f : "" }) }
      if (x.xp === "KOUS" || x.up === "SCONJ" && x.rel === "mark") {
        if (/^(wenn|als)$/.test(l)) add("wenn_als", 3, { w: x.f });
        else if (l === "ob") add("indirekt", 3, { w: x.f });
        else { add("weil", 3, { w: x.f }); if (l === "nachdem") add("plusquam", 1, {}) }
        const hv = fins.filter(v => T.head[v.i] === T.head[x.i]).pop();
        facts.push(["sub", x.f, hv ? hv.f : ""]) }
      if (/^(PWS|PWAV|PWAT)$/.test(x.xp) && T.sub(T.head[x.i]) === false && T.W(T.head[x.i]).rel === "ccomp") add("indirekt", 3, { w: x.f });
      if (/^(PWS|PWAV|PWAT)$/.test(x.xp) && x.i > 1 && /^(ccomp|advcl|csubj)/.test(W(T.head[x.i]).rel)) add("indirekt", 3, { w: x.f });
      if (l === "obwohl" || l === "trotzdem") add("konnektoren", 2, { w: x.f });
      if (l === "aber" && x.up === "ADV") add("konnektoren", 2, { w: x.f });
      if ((x.xp === "KON" || x.xp === "ADV" || x.xp === "PROAV" || x.up === "CCONJ") && D.konn.has(l)) {
        const strong = D.konnStrong.has(l) && !(l === "denn" && q && x.xp === "ADV");
        if (strong) add("konnektoren", 3, { w: x.f });
        else if (/^(aber|oder|sondern)$/.test(l) && x.up === "CCONJ") add("konnektoren", 1.2, { w: x.f });
        else if (l === "und" && x.up === "CCONJ" && W(x.h) && (W(x.h).up === "VERB" || W(x.h).up === "AUX" || kids[x.h].some(k => /^(nsubj|cop)/.test(W(k).rel)))) add("konnektoren", 0.8, { w: x.f });
        else if (/^(dann|danach|zuerst|später|also)$/.test(l) && x.i === 1) add("konnektoren", 1, { w: x.f }) }
      if (D.prt.has(l) && x.up !== "CCONJ" && x.i > 1 && !(l === "ja" && x.i <= 2) && !(l === "doch" && x.i <= 2) && !(l === "schon" || l === "nur" || l === "einfach" || l === "eigentlich") || l === "mal" || l === "denn" && q && x.xp === "ADV") add("partikeln", l === "mal" || l === "doch" || l === "denn" || l === "halt" || l === "eben" ? 2 : 0.8, { w: x.f });
      if ((x.xp === "ART" || x.up === "DET") && /^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|eines)$/.test(l)) add("artikel", /^(ein|eine|einen|einem|einer|eines)$/.test(l) ? 1.1 : 1, { w: x.f, np: T.text(T.span(x.h)) });
      if (x.xp === "ADJA" && !/^(mein|dein|sein|ihr|unser|euer|eur|kein|ein)(e|en|em|er|es)?$/.test(lo(x))) {
        const dets = kids[x.h].map(W).filter(y => /^det/.test(y.rel) && y.i < x.i), d = dets.pop();
        const lf = lo(x), part = /^(ge\w{2,}(t|en)|\w{3,}end)(e|er|en|em|es)$/.test(lf) && !/^(gesund|geheim|gerecht|genau|gemütlich|gefährlich|gelb|gern|gesamt|gestrig|geschickt|gewöhnlich|geeignet|getrennt|gestern)/.test(lf) && !/(tend|ausend|abend|jugend|gegend|tugend)e/.test(lf);
        if (part) add("partizip", 2.5, { w: x.f, n: (W(x.h) || x).f });
        if (x.ft && /^(Cmp|Sup)$/.test(x.ft.Degree)) add("komparativ", 2.5, { w: x.f });
        else if (M && /(er|st)(e|en|em|er|es)$/.test(lf)) { const ra = await mo(x.f, "A"); if (ra && ra.cells.some(c => /^(com|sup)\./.test(c)) && !ra.cells.some(c => /^pos\./.test(c))) add("komparativ", 2.5, { w: x.f }) }
        if (d && D.einW.test(d.f)) add("adj_ein", 2.5, { a: x.f, d: d.f, n: (W(x.h) || x).f });
        else if (d && D.derW.test(d.f)) add("adj_der", 2.5, { a: x.f, d: d.f, n: (W(x.h) || x).f });
        else add("adj_none", 2, { a: x.f, n: (W(x.h) || x).f }) }
      if ((x.up === "ADJ" || x.up === "ADV") && x.xp !== "ADJA" && (x.ft && /^(Cmp|Sup)$/.test(x.ft.Degree) || /^(lieber|besser|mehr|weniger|öfter|länger|größer|kleiner|schneller|später|früher|älter|jünger|teurer|billiger|am\s)$/.test(l) || l === "am" && /sten$/.test(lo(W(x.i + 1)))))
        if (!/^(mehr|später|früher)$/.test(l) || w.some(y => lo(y) === "als")) add("komparativ", 2.5, { w: x.f });
      if (l === "als" && W(x.i - 1) && /er$/.test(lo(W(x.i - 1))) && W(x.i - 1).up !== "NOUN") add("komparativ", 3, { w: W(x.i - 1).f + " als" });
      if (l === "am" && W(x.i + 1) && /sten$/.test(lo(W(x.i + 1)))) add("komparativ", 3, { w: "am " + W(x.i + 1).f });
      if (/^(desto|umso)$/.test(l)) add("komparativ", 2, {});
      if (l === "zu" && x.up === "ADV" && W(x.i + 1) && /^(ADJ|ADV)$/.test(W(x.i + 1).up)) add("komparativ", 1, { w: "zu " + W(x.i + 1).f });
      if ((x.up === "NOUN" || x.up === "PROPN") && x.ft && x.ft.Number === "Plur" && x.up === "NOUN") add("plural", 1.5, { w: x.f });
      if (x.xp === "NN" && /ung(en)?$|heit|keit|ion$/.test(l) && ppOf(x.i) && /^(bei|nach|vor|während|wegen|zu|trotz|seit)$/.test(lo(ppOf(x.i)))) add("nominal", 1, { w: x.f });
    }
    { const m = /\bam\s+(\w+sten)\b/i.exec(s) || /\b(so\s+\w+\s+wie)\b/i.exec(s); if (m) add("komparativ", 3, { w: m[0] }) }
    for (const [x1, x2] of D.pair) { const ws = s.toLowerCase(); if (new RegExp(`\\b${x1}\\b[^.!?]*\\b${x2}\\b`).test(ws)) add("zweiteilig", 3, { a: x1, b: x2 }) }
    /* --- падежи, предлоги, местоимения --- */
    for (const x of w) {
      if (!/^(NOUN|PROPN|PRON)$/.test(x.up) || x.xp === "PRF" || /^(PRELS|PRELAT|PWS|PWAV)$/.test(x.xp) && x.rel === "nsubj") continue;
      const l = lo(x), pp = ppOf(x.i), cs = caseOf(T, x.i), np = T.text(T.span(x.i, k => /^(acl|advcl|conj|cc|punct)/.test(W(k).rel)));
      const isT = T.roleOf[x.i] === "T" || D.tNoun.has(l) || kids[x.i].some(k => D.tNoun.has(lo(W(k))));
      if (pp) {
        const pl = lo(pp);
        if (isT && (D.tPrep.has(pl) || /^(nach|vor)$/.test(pl))) { add("zeit", 3, { p: pp.f, np }); if (D.datP.has(pl)) add("dativ", 0.6, { p: pp.f, np }); continue }
        if (D.datP.has(pl)) add("dativ", 3, { p: pp.f, np, c: "Dat" });
        else if (D.accP.has(pl)) add("akkusativ", 2.5, { p: pp.f, np, c: "Akk" });
        else if (D.genP.has(pl)) add("genitiv", cs === "Gen" ? 3 : 2, { p: pp.f, np });
        else if (D.wechsel.has(pl)) { const det = kids[x.i].map(W).find(y => /^det/.test(y.rel)), dl = det ? lo(det) : "";
          const c = cs === "Acc" ? "Akk" : cs === "Dat" ? "Dat" : /^(dem|einem|meinem|deinem|seinem|ihrem|unserem|eurem|diesem|keinem)$/.test(dl) || /(er)$/.test(dl) && !/^(der)$/.test(dl) ? "Dat" : dl === "der" ? "Dat" : /^(den|einen|das|ein|meinen|deinen|seinen|ihren|keinen|die|eine)$/.test(dl) ? "Akk" : ""; add("wechselpraep", 3, { p: pp.f, np, c }); if (c === "Dat") add("dativ", 1.5, { p: pp.f, np, c }); if (c === "Akk") add("akkusativ", 1.2, { p: pp.f, np, c }) }
        // глагол с предлогом
        const hv = W(x.h); if (hv && (hv.up === "VERB" || hv.up === "AUX" || hv.up === "ADJ")) await vpCheck(hv, pp, add, mo);
        if (/^(NOUN|PROPN)$/.test(x.up) && x.ft && x.ft.Case && x.ft.Case !== "Nom" && x.ft.Number !== "Plur") await nDekl(x, add, mo);
        continue }
      if (isT && T.roleOf[x.i] === "T" && /^(obl|obj|nmod)/.test(x.rel) && kids[x.i].some(k => /^(jeden|jede|jedes|nächste[nsm]?|letzte[nsm]?|diese[nsm]?|den|die|das)$/i.test(W(k).f))) { add("zeit", 2, { np });
        if (kids[x.i].some(k => /^(jeden|nächsten|letzten|diesen|den)$/i.test(W(k).f))) add("akkusativ", 1.5, { np, c: "Akk", time: 1 }); continue }
      if (x.up === "PRON" && (x.xp === "PPER" || x.xp === "PRF") && /^(mich|dich|uns|euch|mir|dir)$/.test(l)) continue;
      if (x.up === "PRON" && x.xp === "PPER" && (/^(es|sie|ihn|ihm|ihnen|Ihnen)$/i.test(x.f) && /^(obj|iobj|obl)/.test(x.rel) || D.pronAD.has(l)) && !(/^(sie|es)$/.test(l) && !/^(obj|iobj|obl)/.test(x.rel))) { add("pronomen", 3, { w: x.f, c: cs === "Dat" || /^(mir|dir|ihm|ihnen)$/.test(l) ? "Dat" : "Akk" }); if (cs === "Dat" || /^(mir|dir|ihm|ihnen)$/.test(l)) add("dativ", 1.4, { np: x.f, c: "Dat" }); else add("akkusativ", 1.4, { np: x.f, c: "Akk" }); continue }
      if (x.up === "PRON" && x.xp === "PPER" && l === "ihr" && cs === "Dat") { add("pronomen", 3, { w: x.f, c: "Dat" }); continue }
      if (/^(obj|iobj)/.test(x.rel) || /^(obl|nmod)/.test(x.rel) && cs && cs !== "Nom") {
        if (cs === "Acc" || !cs && x.rel === "obj") add("akkusativ", x.up === "PRON" ? 1.6 : 2.6, { np, c: "Akk" });
        else if (!cs && x.rel === "iobj") add("dativ", 2.6, { np, c: "Dat", iobj: 1 });
        else if (cs === "Dat") add("dativ", 2.6, { np, c: "Dat", iobj: 1 });
        else if (cs === "Gen") add("genitiv", 3, { np });
      }
      if (/^nmod/.test(x.rel) && cs === "Gen" || x.xp === "NE" && /s$/.test(l) && x.rel === "nmod:poss") add("genitiv", 3, { np });
      if (/^(NOUN|PROPN)$/.test(x.up) && x.ft && x.ft.Case && x.ft.Case !== "Nom" && x.ft.Number !== "Plur") await nDekl(x, add, mo);
    }
    /* --- обстоятельство времени (блок T): heute, montags, halb acht, an den Feiertagen --- */
    for (const c of a.ch || []) if (c.r === "T") { const t = c.t.toLowerCase(), freq = /^(oft|immer|nie|manchmal|selten|meistens|wieder|schon|noch|gerade|immer noch|sofort|gleich)$/.test(t);
      add("zeit", freq ? 0.8 : /\b(um|am|im|an|in|vor|nach|seit|bis|ab)\b/.test(t) || /\d|uhr|halb|viertel/.test(t) ? 3 : 2, { np: c.t }) }
    if (w.some(x => x.up === "NOUN" && D.tNoun.has(lo(x)) && T.roleOf[x.i] === "O") && C.sein) add("zeit", 2, {});
    if (/\bwie spät\b/i.test(s)) add("zeit", 3, {});
    if (!C.artikel && w.some(x => x.up === "NOUN" && x.xp === "NN")) add("artikel", 0.6, {});
    for (const c of a.ch || []) if (c.r === "E" && D.sep.has(c.t.toLowerCase())) add("trennbar", 3, { prt: c.t });
    if (/\b(tut|tun|tat)\b.*\bleid\b/i.test(s)) add("trennbar", 2.5, { prt: "leid" });
    /* --- темы, добавленные в банк 02.12 вечером: числа, предлоги с Akk, порядок слов, dieser, hin / her, man / jemand, lassen, следствие, цель, способ,
           противопоставление, es, словообразование, замена пассива, устойчивые пары, модальные глаголы-предположения --- */
    const sl = s.toLowerCase();
    for (const x of w) { const l = lo(x);
      if (x.up === "NUM" || /^(ADJA)$/.test(x.xp) && /^(erst|zweit|dritt|viert|fünft|sechst|siebt|acht|neunt|zehnt|elft|zwölft|zwanzigst|dreißigst|hundertst)(e|en|em|er|es)$/.test(l) || /^\d+\.$/.test(x.f))
        add("zahlen", /^\d+\.$/.test(x.f) || x.xp === "ADJA" ? 2.5 : /^\d+$/.test(x.f) ? 1 : 1.6, { w: x.f });
      if (/^(dieser|diese|dieses|diesen|diesem|jeder|jede|jedes|jeden|jedem|welcher|welche|welches|welchen|welchem)$/.test(l) && !(x.xp === "PIS" && /^welche/.test(l)) && !/^(PRELS|PWS)$/.test(x.xp)) add("dieser", 2.5, { w: x.f });
      if (/^(hin|her|hinein|heraus|herein|hinaus|herunter|hinunter|hinauf|herauf|herüber|hinüber|hierher|dorthin|dahin|daher|woher|wohin|hierhin|irgendwohin|nirgendwohin)$/.test(l) && !(l === "daher" && x.i === 1) || /^(hin|her)(ein|aus|unter|auf|über|um)?\w{3,}$/.test(l) && /^VV/.test(x.xp) && M) add("hin_her", /^(wohin|woher)$/.test(l) ? 1.6 : 2.5, { w: x.f });
      if (/^(jemand|jemanden|jemandem|niemand|niemanden|niemandem|man)$/.test(l) || x.xp === "PIS" && /^(einer|eine|eines|eins|keiner|keine|keines|keins|welche|welcher|welches)$/.test(l)) add("indefinit", l === "man" ? 1.8 : 2.5, { w: x.f });
      if (/^(lasse|lässt|lassen|lasst|ließ|ließen|ließt|gelassen|lass)$/.test(l)) add("lassen", 2.8, { w: x.f });
      if (l === "damit" && (x.xp === "KOUS" || x.rel === "mark")) add("damit_um", 3, { w: "damit" });
      if (l === "wozu") add("damit_um", 2, { w: x.f });
      if (/^(indem|anstatt)$/.test(l) || l === "statt" && x.xp === "KOUI") add("indem", 3, { w: x.f });
      if (/^(wohingegen|dagegen|hingegen)$/.test(l) || l === "während" && (x.xp === "KOUS" || x.rel === "mark")) add("gegensatz", l === "während" ? 1.5 : 2.8, { w: x.f });
      if (lo(x) === "es" && (x.rel === "expl" || x.rel === "expl:pv" && false)) add("es_korrelat", 2.5, { w: x.f });
      if (x.xp === "NN" && /(chen|lein)$/.test(l) && l.length > 6 || /^(ADJD|ADJA)$/.test(x.xp) && /bar(e|en|em|er|es)?$/.test(l) && l.length > 6) add("wortbildung", 1.4, { w: x.f });
      if (/bar(e|en|em|er|es)?$/.test(l) && /^(ADJD|ADJA)$/.test(x.xp) && l.length > 6) add("passiversatz", 1.5, { w: x.f });
    }
    if (/\b(sodass|so dass)\b/.test(sl) || /\bso\s+\w+(\s+\w+)?,\s*dass\b/.test(sl)) add("folge", 3, { w: /\bso\s+\w+/.test(sl) && !/sodass|so dass/.test(sl) ? "so …, dass" : "sodass" });
    else if (w.some(x => /^(deshalb|deswegen|daher|darum|folglich)$/.test(lo(x)) && x.up !== "CCONJ")) add("folge", 1.4, { w: w.find(x => /^(deshalb|deswegen|daher|darum|folglich)$/.test(lo(x))).f });
    if (/\bum\b[^,.!?]*\bzu\s+\w+/.test(sl)) add("damit_um", 2.8, { w: "um … zu" });
    if (/\b(zum|zur)\s+[A-ZÄÖÜ]\w+en\b/.test(s) && /\bzum\s+(lesen|schreiben|essen|trinken|lernen|arbeiten|kochen|schlafen|spielen|mitnehmen|einkaufen|waschen|putzen|reparieren|ausruhen|abnehmen)\b/i.test(s)) add("damit_um", 2, { w: (/\bzum\s+\w+/i.exec(s) || [""])[0] });
    if (/\b(dadurch|ohne|statt|anstatt),?\s+dass\b/.test(sl)) add("indem", 3, { w: (/\b(dadurch|ohne|statt|anstatt),?\s+dass\b/.exec(sl) || [""])[0] });
    if (/\bim gegensatz zu\b/.test(sl)) add("gegensatz", 3, { w: "im Gegensatz zu" });
    if (/^es\s+(kommen|kommt|gibt|geht|gab|war|waren|ist|sind|wird|werden|wurde|wurden|fehlt|fehlen|regnet|schneit)\b/i.test(s) && !/^es\s+(ist|war)\s+\w+,?\s*(dass|zu|wenn|ob)\b/i.test(s) && w[1] && /^nsubj/.test((w.find(x => x.i > 2 && /^nsubj/.test(x.rel)) || {}).rel || "")) add("es_korrelat", 2.5, { w: "es" });
    if (/\b(finde|findet|finden|ist|war|wäre|mag|hasse|liebe|weiß)\s+es\b[^.!?]*,\s*(dass|wenn|ob|zu)\b/i.test(s) || /^es\s+(ist|war|wäre)\s+\w+(\s+\w+)?,?\s+(dass|zu|wenn|ob)\b/i.test(s)) add("es_korrelat", 2.6, { w: "es … dass" });
    if (/\b(ist|sind|war|waren|bleibt|bleiben)\b[^.!?,]*\bzu\s+\w+(en|ern|eln)\b/i.test(s) && !/\bum\b/.test(sl) && w.some(x => x.xp === "PTKZU")) add("passiversatz", 3, { w: "sein + zu" });
    if (/\b(lässt|lassen|ließ)\s+sich\b/i.test(s)) add("passiversatz", 3, { w: "lässt sich" });
    for (const [re, t] of NVV) if (re.test(sl)) { add("nvv", 2.8, { w: t }); break }
    { const mv = w.find(x => /^(muss|müssen|musste|dürfte|dürften|soll|sollen|könnte|könnten|kann|mag)$/.test(lo(x)) && (x.xp === "VMFIN"));
      const inf = mv && w.find(x => x.i > mv.i && /^(sein|haben|gewesen|gehabt)$/.test(lo(x)));
      if (mv && inf && !w.some(x => x.xp === "VVINF" && x.i > mv.i)) add("modal_subj", lo(mv) === "soll" || lo(mv) === "sollen" || /^(gewesen|gehabt)$/.test(lo(inf)) ? 2.8 : 2.2, { v: mv.f, inf: inf.f }) }
    { const fb = (a.ch || []).find(c => c.r !== "P" && c.r !== "X" && c.r !== "K" && !c.c);
      if (fb && /^[TLCMO]$/.test(fb.r) && !q && !C.imperativ) add("wortstellung", 1.6, { w: fb.t, v: (fins.find(x => !T.sub(T.head[x.i])) || {}).f || "" });
      else if (new Set((a.ch || []).filter(c => !c.c && /^[TCML]$/.test(c.r)).map(c => c.r)).size >= 2) add("wortstellung", 1.4, { tekamolo: 1 }) }
    for (const x of w) if (/^(ADP)$/.test(x.up) && /^(für|ohne|durch|gegen|um|bis|entlang)$/.test(lo(x)) && x.rel === "case" && !(lo(x) === "um" && W(x.h) && (W(x.h).up === "NUM" || D.tNoun.has(lo(W(x.h)))))) add("praep_akk", 2.5, { p: x.f, np: T.text(T.span(x.h, k => /^(acl|advcl|conj|cc|punct)/.test(W(k).rel))) });
    /* --- инфинитив / причастие с отделяемой приставкой: Ich muss früh aufstehen. Er hat angerufen. --- */
    if (M) for (const x of w) if (/^VV(INF|PP|IZU)$/.test(x.xp) && !C.trennbar) {
      const l = lo(x), pre = [...D.sep].find(p => l.startsWith(p) && l.length > p.length + 3);
      if (!pre) continue;
      const r = await mo(x.f, "V"); if (r && r.sep) add("trennbar", 2.8, { v: x.f, inf: r.l });
    }
    return { C, facts };
  }
  async function vpCheck(v, pp, add, mo) {
    let l = lo(v); const pl = lo(pp);
    if (v.up !== "ADJ") { const r = await mo(v.f, "V"); if (r) l = r.l.toLowerCase() }
    const base = Object.keys(D.vp).find(k => l === k || l.endsWith(k) && l.length - k.length <= 5);
    if (base && D.vp[base].split(" ").includes(pl)) add("verb_praep", 2.5, { v: v.f, p: pp.f, inf: base });
  }
  async function nDekl(x, add, mo) {
    const l = lo(x); if (!/(en|n)$/.test(l)) return;
    const r = await mo(x.f, "N"); if (!r || r.g !== "m") return;
    const c = r.para.c; if (c.accS && c.nomS && c.accS !== c.nomS && x.f.toLowerCase() === c.accS.toLowerCase()) add("n_dekl", 3, { w: x.f, l: c.nomS });
  }
  /* ================= EN ================= */
  async function detectEN(a) {
    const T = tree(a), { w, W, kids } = T, C = {}, facts = [];
    const add = (id, wt, ev) => { const c = C[id]; if (!c || wt > c.w) C[id] = { w: wt, ev: ev || (c && c.ev) || {} } };
    const s = a.s.trim(), q = /\?\s*$/.test(s), sl = s.toLowerCase(), firstWi = (w.find(x => x.up !== "PUNCT") || {}).i;
    const aux = i => kids[i].map(W).filter(y => /^aux/.test(y.rel));
    const verbs = w.filter(x => x.up === "VERB" || x.up === "AUX" && !/^(aux|cop)/.test(x.rel) || kids[x.i].some(k => W(k).rel === "cop"));
    for (const v of verbs) {
      const A = aux(v.i), al = A.map(lo), cop = kids[v.i].map(W).find(y => y.rel === "cop"), lv = lo(v), fin = [cop, ...A, v].filter(Boolean).find(y => /^(VBZ|VBP|VBD|MD)$/.test(y.xp));
      const sub = T.sub(T.head[v.i]);
      if (cop || (v.up === "AUX" && E.be.has(lv) && !A.length)) {
        const b = cop || v, bl = lo(b);
        const modal = A.find(y => y.xp === "MD");
        if (modal && /^(must|might|may|could|can|can't|cannot)$/.test(lo(modal)) && !(lo(modal) === "can" || lo(modal) === "could") ) add("deduction", 2, { m: modal.f });
        if (modal) { modalTopic(modal, A, add); }
        else if (/^(was|were)$/.test(bl)) { add("tobe", 2.5, { v: b.f }); add("past", 1.5, { v: b.f }) }
        else if (b.xp !== "VB") add("tobe", 3, { v: b.f, w: T.text([b.i]) });          // to be / will be — не тема «am, is, are»
        if (A.some(y => lo(y) === "been") && al.some(x => E.have.has(x))) add("presperf", 2.5, {});
        continue }
      if (v.xp === "VBG" && A.some(y => E.be.has(lo(y)) && !/^been$/.test(lo(y)))) {
        if (al.includes("been")) add("ppc", 3, { v: v.f });
        else if (A.some(y => /^(was|were)$/.test(lo(y)))) add("pastcont", 3, { v: v.f });
        else if (A.some(y => y.xp === "MD" || lo(y) === "will")) add("future", 2, {});
        else if (/^(going)$/.test(lv) && kids[v.i].some(k => W(k).xp === "VB" || W(k).rel === "xcomp")) add("future", 3, { w: "going to" });
        else add("continuous", 3, { v: v.f }) }
      if (v.xp === "VBN" && A.some(y => y.rel === "aux:pass")) { add("passive", 3, { v: v.f }); if (A.some(y => y.xp === "MD")) modalTopic(A.find(y => y.xp === "MD"), A, add) }
      else if (v.xp === "VBN" && A.some(y => E.have.has(lo(y)) && y.rel === "aux")) {
        const h = A.find(y => E.have.has(lo(y)));
        if (/^(had|'d)$/.test(lo(h)) && !A.some(y => y.xp === "MD")) add("past", 1, {});
        else if (A.some(y => y.xp === "MD")) { const m = A.find(y => y.xp === "MD"); if (/^(would|could|should|might|must)$/.test(lo(m))) add(/^(must|might|may|could|can't)$/.test(lo(m)) && !w.some(x => lo(x) === "if") ? "deduction" : "cond3", 2, { m: m.f }) }
        else add("presperf", 3, { v: v.f, aux: h.f }) }
      const md = A.find(y => y.xp === "MD"); if (md && !cop) modalTopic(md, A, add);
      const dop = A.find(y => /^(do|does|did)$/.test(lo(y)));
      if (dop) { add("do", 3, { v: dop.f }); if (lo(dop) === "did") add("pastirr", 2.2, { v: dop.f }); else add("presentsimple", 1.6, { v: v.f }) }
      if (!A.length && /^(VBZ|VBP)$/.test(v.xp) && !E.be.has(lv)) { add("presentsimple", lv === "have" || lv === "has" ? 2.2 : 2.6, { v: v.f }); if (/^(VBZ)$/.test(v.xp)) facts.push(["svo", v.f, ""]) }
      if (!A.length && v.xp === "VBD" && !E.be.has(lv)) { if (/ed$/.test(lv) && !E.irr.has(lv)) add("past", 3, { v: v.f }); else add("pastirr", 3, { v: v.f }) }
      if (!A.length && v.xp === "VB" && !sub && v.rel === "root" && !kids[v.i].some(k => /^nsubj/.test(W(k).rel))) add("presentsimple", 0.6, { v: v.f, imp: 1 });
      if (kids[v.i].some(k => W(k).rel === "compound:prt")) { const pr = kids[v.i].map(W).find(y => y.rel === "compound:prt"); add("phrasal", 3, { v: v.f + " " + pr.f }) }
      const xc = kids[v.i].map(W).find(y => y.rel === "xcomp" && (y.xp === "VBG" || kids[y.i].some(k => W(k).xp === "TO")));
      if (xc && !(lv === "going" && v.xp === "VBG") && !/^(used)$/.test(lv)) add("gerund", 2.5, { v: v.f, x: xc.f, to: xc.xp !== "VBG" });
      if (lv === "used" && xc && kids[xc.i].some(k => W(k).xp === "TO")) add("used_to", 3, {});
      if (E.rep.has(lv) && kids[v.i].some(k => W(k).rel === "ccomp")) add("reported", 2.5, { v: v.f });
      if (/^(have|has|had|get|got|gets)$/.test(lv) && kids[v.i].some(k => W(k).rel === "xcomp" && W(k).xp === "VBN")) add("causative", 3, {});
      if (/^(wish|wishes|wished)$/.test(lv)) add("wish", 3, {});
    }
    for (const x of w) {
      const l = lo(x);
      if (x.rel === "expl" && l === "there") add("thereis", 3, { w: T.text([x.i, x.i + 1]) });
      if (/^(a|an|the)$/.test(l)) add("articles", l === "the" ? 1 : 1.2, { w: x.f, np: x.f + " " + (W(x.h) || x).f });
      if (/^NNPS?$|^NNS$/.test(x.xp) && x.xp !== "NNP") add("plurals", 1.6, { w: x.f });
      if (x.xp === "PRP$" || x.xp === "POS" || x.rel === "nmod:poss" && /'s$/.test(l)) add("possess", 2, { w: x.f });
      if (x.up === "PRON" && (E.objPr.has(l) || l === "her" && x.xp === "PRP" || E.possPr.has(l) || l === "you" && /^(obj|iobj|obl)/.test(x.rel) || l === "it" && /^(obj|iobj)/.test(x.rel))) add("pronouns", l === "you" || l === "it" ? 1 : 2.2, { w: x.f });
      if (E.quant.has(l) && /^(DT|JJ|NN|RB|PDT)$/.test(x.xp) || l === "lot" && lo(W(x.i - 1)) === "a") add("quant", 2.2, { w: x.f });
      if (E.freq.has(l) && x.up === "ADV") add("freq", 2.5, { w: x.f });
      if (/^(JJR|JJS|RBR|RBS)$/.test(x.xp) && !/^(more|less|most|least)$/.test(l) || /^(more|most|less)$/.test(l) && W(x.i + 1) && /^(JJ|RB)/.test(W(x.i + 1).xp) || l === "than" || l === "as" && /^(JJ|RB)/.test((W(x.i + 1) || {}).xp || "") && w.some(y => y.i > x.i + 1 && lo(y) === "as")) add("compare", 3, { w: x.f });
      if (/^(WDT|WP|WP\$|WRB)$/.test(x.xp) && /^acl/.test(W(T.head[x.i]).rel) || x.rel === "acl:relcl" || /^(that|which|who)$/.test(l) && /^(nsubj|obj)/.test(x.rel) && /^acl/.test(W(T.head[x.i]).rel)) add("relative", 3, { w: x.f });
      if ((x.up === "NOUN" || x.up === "PROPN" || x.up === "NUM" || x.up === "PRON") && !/^(PRP|PRP\$)$/.test(x.xp)) {
        const pp = kids[x.i].map(W).find(y => y.rel === "case"), pl = pp ? lo(pp) : "";
        const isT = E.tNoun.has(l) || x.up === "NUM" && /^(at|by|until|from)$/.test(pl) || T.roleOf[x.i] === "T";
        if (pp && E.tPrep.has(pl) && isT) add("time", 3, { p: pp.f, np: T.text(T.span(x.i)) });
        else if (pp && (E.pPrep.has(pl) || pl === "next" || pl === "to" && /^(next)$/.test(lo(W(pp.i - 1))) ) && !isT) add("place", /^(at|in|on)$/.test(pl) ? 2.2 : 3, { p: pp.f, np: T.text(T.span(x.i)) });
        else if (pp && /^(before|after|during|until|since|for|ago)$/.test(pl) && isT) add("time", 1.5, { p: pp.f });
        if (pp && x.xp === "VBG") add("gerund", 2, {}) }
      if (x.xp === "VBG" && /^(csubj|obj|pobj|obl|nsubj)/.test(x.rel)) add("gerund", 2, { x: x.f });
      if (lo(x) === "if" || lo(x) === "unless") {
        const hv = W(x.h), Ah = hv ? aux(hv.i).concat(kids[hv.i].map(W).filter(y => y.rel === "cop")) : [], mainv = hv ? W(hv.h) : null, Am = mainv ? aux(mainv.i) : [];
        const past = hv && (hv.xp === "VBD" || Ah.some(y => /^(was|were|did)$/.test(lo(y)))), pperf = Ah.some(y => lo(y) === "had") && hv.xp === "VBN";
        const wouldHave = Am.some(y => /^(would|could|might)$/.test(lo(y))) && Am.some(y => lo(y) === "have"), would = Am.some(y => /^(would|could|might|'d)$/.test(lo(y)));
        if (pperf && wouldHave) add("cond3", 3, {}); else if (pperf && would) add("mixed", 3, {}); else if (past && wouldHave) add("mixed", 3, {});
        else if (past && would || past && sl.includes("wish")) add("cond2", 3, {}); else add("cond1", 3, {}) }
    }
    if (/^(never|rarely|seldom|hardly|not only|little|no sooner|only then)\b/.test(sl) && w.length > 3 && W(2) && W(3) && (W(2).up === "AUX" || W(3).up === "AUX" && /^(not|only|sooner)$/.test(lo(W(2))))) add("inversion", 3, {});
    if (/,\s*(is|isn't|are|aren't|was|wasn't|do|don't|does|doesn't|did|didn't|can|can't|will|won't|have|haven't|has|hasn't)\s+(i|you|he|she|it|we|they|there)\s*\?$/i.test(s)) add("tags", 3, {});
    if (/\bif only\b/.test(sl)) add("wish", 3, {});
    if (/\bused to\b/.test(sl)) add("used_to", 3, {});
    if (/\b(going to|gonna)\s+\w+/.test(sl) && !/\bgoing to (the|a|an|my|your|school|work|bed|church|london|\w+ing\b)/.test(sl)) add("future", 3, { w: "going to" });
    if (/\b(every day|every week|once a|twice a)\b/.test(sl)) add("freq", 1.5, {});
    if (/\bago\b/.test(sl)) add("past", 1, {});
    if (/\b(ever|already|yet|just|since|for)\b/.test(sl) && C.presperf && (C.past || C.pastirr)) add("pp_past", 2, {});
    /* темы, добавленные в банк 02.12 вечером */
    for (const x of w) { const l = lo(x);
      if (x.xp === "RB" && /ly$/.test(l) && l.length > 4 && !/^(only|early|likely|daily|weekly|family|really|nearly|lonely|friendly|lovely|ugly|silly|holy|jolly|curly|hilly|rarely|usually|actually|probably|finally|exactly|certainly|definitely|especially)$/.test(l) || /^(well|hard|fast)$/.test(l) && x.up === "ADV" && W(x.h) && W(x.h).up === "VERB") add("adverbs", 2.2, { w: x.f });
      if (/^(make|makes|made|making|do|does|did|doing|done)$/.test(l) && x.up === "VERB" && kids[x.i].some(k => W(k).rel === "obj")) add("make_do", 2.5, { v: x.f, o: W(kids[x.i].find(k => W(k).rel === "obj")).f });
      if (l === "too" && W(x.i + 1) && /^(JJ|RB|JJR)$/.test(W(x.i + 1).xp) || l === "enough") add("too_enough", 2.8, { w: l === "too" ? "too " + W(x.i + 1).f : x.f });
      if (l === "such" && W(x.i + 1) && /^(a|an)$/.test(lo(W(x.i + 1))) || l === "so" && W(x.i + 1) && /^(JJ|RB)$/.test(W(x.i + 1).xp) && x.up === "ADV") add("so_such", 2.5, { w: x.f + " " + W(x.i + 1).f });
      if (/^(although|though|despite|however|whereas|nevertheless)$/.test(l)) add("contrast", 3, { w: x.f });
      if (x.up === "VERB" && /^(VBG|VBN)$/.test(x.xp) && x.rel === "advcl" && x.i < x.h && !kids[x.i].some(k => W(k).rel === "mark") && x.i <= 2) add("participle", 3, { w: x.f });
      if (/^(WP|WRB|WDT)$/.test(x.xp) && x.i === (firstWi || 1) && q) add("questions", /^nsubj/.test(x.rel) ? 3 : 2.2, { w: x.f, subj: /^nsubj/.test(x.rel) });
      if (x.xp === "TO" && W(x.h) && W(x.h).rel === "advcl" && W(x.h).xp === "VB" && !kids[x.h].some(k => /^nsubj/.test(W(k).rel))) add("purpose", 2.2, { w: "to " + W(x.h).f });
    }
    if (/\b(in order to|so that|so as to)\b/.test(sl)) add("purpose", 3, { w: (/\b(in order to|so that|so as to)\b/.exec(sl) || [""])[0] });
    if (/\bin spite of\b|\beven though\b/.test(sl)) add("contrast", 3, { w: (/\bin spite of\b|\beven though\b/.exec(sl) || [""])[0] });
    if (/^(can|could|may)\s+(i|we)\b/.test(sl) && q || /\b(allowed to|not allowed)\b/.test(sl)) add("permission", 2.8, { w: (/^(can|could|may)\s+(i|we)\b|allowed to/.exec(sl) || [""])[0] });
    if (/^(so|neither|nor)\s+(do|does|did|am|is|are|was|were|can|could|have|has|had|will|would|should)\s+(i|you|he|she|it|we|they)\b/.test(sl)) add("so_neither", 3, { w: s.split(/\s+/).slice(0, 3).join(" ") });
    if (/\bwill\s+(be\s+\w+ing|have\s+\w+(ed|en|wn|ne|t))\b|'ll\s+(be\s+\w+ing|have\s+\w+(ed|en|wn|ne|t))\b/.test(sl)) add("future_perf", 3, { w: (/\b(will|'ll)\s+(be|have)\s+\w+/.exec(sl) || [""])[0] });
    if (/^it\s+(is|was|'s)\s+[^,]+?\s+(who|that)\b/.test(sl) && !/^it\s+(is|was|'s)\s+(a|an|the)?\s*\w+\s+that\s/.test(sl.replace(/^it\s+(is|was|'s)\s+(tom|mary|\w+ing)\b/, "x")) || /^what\s+\w+(\s+\w+)?\s+(need|want|like|love|hate|mean|said)s?\s+(is|was)\b/.test(sl)) add("cleft", 3, {});
    if (/\b(the|a|this|that|which)\s+(\w+\s+)?ones?\b/.test(sl) && !/\bone (of|day|more|another)\b/.test(sl) || /\b(think|hope|guess|believe|suppose)\s+(so|not)\b/.test(sl) || /\b(can|can't|will|won't|do|don't|did|didn't|have|haven't|is|isn't)\s*[.!?]$/.test(sl) && /,|but|and/.test(sl) || /\b(love|like|want|need)\s+to\s*[.!?]$/.test(sl)) add("ellipsis", 2.5, {});
    if (C.tobe && !C.past) add("presentsimple", 0.8, {});
    if (q && !w.some(x => x.up === "AUX" || x.xp === "MD") && w.some(x => /^(VBZ|VBP|VBD)$/.test(x.xp) && x.up === "VERB")) add("do", 0.7, {});   // Who makes coffee? — вопрос к подлежащему без do
    for (const c of a.ch || []) { const t = c.t.toLowerCase();
      if (c.r === "E" && /^(in|out|up|down|off|on|along|away|back|over|around|together)$/.test(t)) add("phrasal", 3, { prt: c.t });
      if (c.r === "L" && /^(here|there|from\b|to\b|at home|home)/.test(t) && !C.place) add("place", /^(from|to)\b/.test(t) ? 2.5 : 2, { np: c.t });
      if (c.r === "T" && !C.time && !/^(always|usually|often|sometimes|never|now|then|today|already|still|again|soon|first|firstly|next|finally|afterwards|later|lastly|at first|at last)$/.test(t)) add("time", /\b(at|on|in)\b/.test(t) || /morning|evening|night|week|day|o'clock|past|to\b/.test(t) ? 2.5 : 1.2, { np: c.t }) }
    if (/\b(quarter|half) (past|to)\b|\bo'clock\b/.test(sl)) add("time", 3, {});
    if (/\b(no|nobody|nothing|everybody|everyone|everything|somebody|someone|something|anybody|anything|none)\b/.test(sl)) add("quant", 1.5, {});
    if (C.pastirr && /\bdid(n't| not)?\b/.test(sl)) add("past", 1.2, {});
    const mainV = w.find(x => x.rel === "root"), firstW = w.find(x => x.up !== "PUNCT");
    if (q && firstW) { const wh = /^(WP|WRB|WDT|WP\$)$/.test(firstW.xp); const v0 = w.find(x => x.up === "AUX" || x.xp === "MD"); facts.push(["eq", v0 ? v0.f : (mainV || {}).f || "", ""]); if (wh) C._wh = { w: 0, ev: { w: firstW.f } } }
    return { C, facts };
  }
  function modalTopic(m, A, add) {
    const l = lo(m);
    if (/^(can|can't|cannot|could|couldn't|ca)$/.test(l)) add("can", 3, { m: m.f });
    else if (/^(must|mustn't|should|shouldn't|ought)$/.test(l)) add("obligation", 3, { m: m.f });
    else if (/^(will|won't|'ll|wo|shall)$/.test(l)) add("future", 3, { m: m.f });
    else if (/^(would|'d)$/.test(l)) add("cond2", 1.2, { m: m.f });
    else if (/^(may|might)$/.test(l)) add("deduction", 1.5, { m: m.f });
  }
  /* ================= отбор ================= */
  /* Таблица TUNE — две маленькие логистические модели, обученные на половине dev эталонов (tools/kern/gr_tune.py --write):
     «покажем ли тему» — вес темы по силе находки (b:тема:ступень), подавление другой сильной темой (s:тема:другая), число сильных тем (k);
     «главная ли тема» — f:тема:ступень. Показываем темы с вероятностью ≥ порога (th), не больше max; порядок — смесь двух вероятностей (al). */
  const TUNE = /*TUNE{*/{"de":{"b":1.283,"W":{"b:adj_der:2":-0.484,"b:adj_der:3":0.201,"b:adj_ein:2":1.109,"b:adj_ein:3":0.201,"b:akkusativ:1":-0.854,"b:akkusativ:3":0.201,"b:artikel:0":-1.767,"b:artikel:1":-0.033,"b:artikel:2":-0.182,"b:artikel:3":0.201,"b:damit_um:2":-0.182,"b:damit_um:3":0.201,"b:dativ:0":0.564,"b:dativ:1":-0.264,"b:dativ:2":0.028,"b:dativ:3":0.783,"b:dieser:2":-1.102,"b:dieser:3":0.201,"b:es_korrelat:2":-1.051,"b:es_korrelat:3":0.201,"b:folge:1":-0.455,"b:folge:2":-0.182,"b:folge:3":0.201,"b:fragen:2":-0.182,"b:fragen:3":2.091,"b:futur:2":-0.182,"b:futur:3":0.201,"b:gegensatz:2":-0.182,"b:gegensatz:3":0.201,"b:genitiv:2":-0.182,"b:genitiv:3":0.764,"b:haben:1":-0.404,"b:haben:2":-0.182,"b:haben:3":0.979,"b:hin_her:1":-0.789,"b:hin_her:2":-0.325,"b:hin_her:3":0.201,"b:imperativ:2":-0.182,"b:imperativ:3":1.541,"b:indefinit:1":-1.188,"b:indefinit:2":-0.601,"b:indefinit:3":0.201,"b:indem:2":-0.182,"b:indem:3":0.201,"b:indirekt:2":-0.182,"b:indirekt:3":1.207,"b:komparativ:1":-1.744,"b:komparativ:2":0.607,"b:komparativ:3":0.984,"b:konj1:2":-2.102,"b:konj1:3":0.201,"b:konj2:2":-0.388,"b:konj2:3":0.201,"b:konj2_verg:2":-0.182,"b:konj2_verg:3":0.201,"b:konnektoren:0":-1.253,"b:konnektoren:1":0.585,"b:konnektoren:2":0.439,"b:konnektoren:3":0.292,"b:lassen:2":-0.182,"b:lassen:3":0.201,"b:modal:2":-0.182,"b:modal:3":2.041,"b:modal_subj:2":-0.182,"b:modal_subj:3":0.201,"b:n_dekl:2":-0.182,"b:n_dekl:3":-0.333,"b:negation:2":-0.182,"b:negation:3":1.551,"b:nominal:1":-0.611,"b:nominal:2":-0.182,"b:nominal:3":0.201,"b:nvv:2":-0.182,"b:nvv:3":0.201,"b:partikeln:0":0.032,"b:partikeln:2":0.393,"b:partikeln:3":0.201,"b:partizip:2":-0.182,"b:partizip:3":0.201,"b:passiv2:2":-0.182,"b:passiv2:3":0.201,"b:passiv:1":-0.945,"b:passiv:2":-0.672,"b:passiv:3":0.667,"b:passiversatz:2":-0.182,"b:passiversatz:3":0.201,"b:perfekt:2":-0.182,"b:perfekt:3":1.872,"b:plural:1":-0.174,"b:plural:2":-0.182,"b:plural:3":0.201,"b:plusquam:2":-0.182,"b:plusquam:3":0.201,"b:possessiv:2":0.352,"b:possessiv:3":0.201,"b:praep_akk:2":-0.924,"b:praep_akk:3":0.201,"b:praesens:1":-2.025,"b:praesens:2":0.189,"b:praesens:3":0.201,"b:praeteritum:2":-0.182,"b:praeteritum:3":-0.591,"b:pronomen:2":-0.182,"b:pronomen:3":0.788,"b:reflexiv:2":-0.182,"b:reflexiv:3":1.541,"b:relativ:2":-0.182,"b:relativ:3":1.803,"b:sein:1":0.163,"b:sein:2":0.365,"b:sein:3":1.757,"b:trennbar:2":-0.101,"b:trennbar:3":0.365,"b:verb_praep:2":-0.565,"b:verb_praep:3":0.201,"b:vokalwechsel:2":-0.445,"b:vokalwechsel:3":0.201,"b:war_hatte:2":0.504,"b:war_hatte:3":1.292,"b:wechselpraep:2":-0.182,"b:wechselpraep:3":-0.283,"b:weil:2":-0.182,"b:weil:3":1.578,"b:wenn_als:2":-0.182,"b:wenn_als:3":0.771,"b:wortbildung:1":-1.404,"b:wortbildung:2":-0.182,"b:wortbildung:3":0.201,"b:wortstellung:1":-2.98,"b:wortstellung:2":-0.182,"b:wortstellung:3":0.201,"b:zahlen:1":-1.999,"b:zahlen:2":-0.361,"b:zahlen:3":0.201,"b:zeit:0":-2.579,"b:zeit:2":-0.898,"b:zeit:3":2.199,"b:zu_inf:2":-0.182,"b:zu_inf:3":0.201,"b:zweiteilig:2":-0.182,"b:zweiteilig:3":0.201,"k":-1.968,"s:adj_der:akkusativ":-0.405,"s:adj_der:komparativ":-0.161,"s:adj_der:praesens":-1.313,"s:adj_der:sein":0.015,"s:adj_der:wechselpraep":-1.543,"s:adj_der:zeit":0.916,"s:adj_ein:akkusativ":1.599,"s:adj_ein:praesens":0.927,"s:adj_ein:sein":0.921,"s:adj_ein:wechselpraep":0.798,"s:adj_ein:zeit":0.797,"s:akkusativ:adj_der":1.835,"s:akkusativ:adj_ein":1.095,"s:akkusativ:dativ":-1.103,"s:akkusativ:dieser":1.637,"s:akkusativ:fragen":-0.614,"s:akkusativ:haben":0.081,"s:akkusativ:imperativ":0.117,"s:akkusativ:komparativ":-0.235,"s:akkusativ:konj1":0.648,"s:akkusativ:konnektoren":0.61,"s:akkusativ:modal":-1.207,"s:akkusativ:negation":0.057,"s:akkusativ:perfekt":-0.392,"s:akkusativ:possessiv":0.899,"s:akkusativ:praep_akk":1.894,"s:akkusativ:praesens":0.588,"s:akkusativ:pronomen":0.358,"s:akkusativ:sein":-0.955,"s:akkusativ:trennbar":0.063,"s:akkusativ:vokalwechsel":0.721,"s:akkusativ:wechselpraep":-0.185,"s:akkusativ:wenn_als":-0.743,"s:akkusativ:zeit":-0.296,"s:artikel:adj_der":-1.443,"s:artikel:adj_ein":-0.387,"s:artikel:akkusativ":-0.567,"s:artikel:dativ":-0.2,"s:artikel:dieser":1.863,"s:artikel:fragen":-0.698,"s:artikel:haben":0.228,"s:artikel:imperativ":-0.828,"s:artikel:komparativ":-1.364,"s:artikel:konj1":-0.671,"s:artikel:konnektoren":-0.545,"s:artikel:modal":-0.983,"s:artikel:negation":-1.427,"s:artikel:perfekt":-0.289,"s:artikel:possessiv":-0.483,"s:artikel:praep_akk":0.343,"s:artikel:praesens":-0.703,"s:artikel:pronomen":-1.01,"s:artikel:reflexiv":-0.813,"s:artikel:relativ":-0.82,"s:artikel:sein":0.334,"s:artikel:trennbar":-1.26,"s:artikel:verb_praep":-0.234,"s:artikel:vokalwechsel":-0.709,"s:artikel:wechselpraep":-0.886,"s:artikel:wenn_als":-0.157,"s:artikel:zeit":-2.96,"s:dativ:adj_der":0.977,"s:dativ:adj_ein":0.297,"s:dativ:akkusativ":0.027,"s:dativ:dieser":0.023,"s:dativ:fragen":-0.158,"s:dativ:haben":-0.188,"s:dativ:imperativ":-0.763,"s:dativ:komparativ":0.071,"s:dativ:konj1":1.173,"s:dativ:modal":0.296,"s:dativ:negation":0.815,"s:dativ:perfekt":-0.735,"s:dativ:possessiv":1.417,"s:dativ:praesens":0.557,"s:dativ:pronomen":0.854,"s:dativ:reflexiv":-0.14,"s:dativ:sein":0.161,"s:dativ:trennbar":0.298,"s:dativ:verb_praep":0.322,"s:dativ:vokalwechsel":-0.354,"s:dativ:wechselpraep":0.918,"s:dativ:zeit":0.666,"s:dieser:akkusativ":-1.048,"s:dieser:dativ":-0.492,"s:dieser:fragen":-0.815,"s:dieser:praesens":-1.014,"s:dieser:vokalwechsel":-0.23,"s:dieser:wechselpraep":-0.319,"s:dieser:zeit":-0.439,"s:fragen:akkusativ":0.324,"s:fragen:dativ":0.733,"s:fragen:dieser":0.948,"s:fragen:haben":0.561,"s:fragen:komparativ":0.337,"s:fragen:modal":-0.503,"s:fragen:possessiv":0.818,"s:fragen:praep_akk":0.577,"s:fragen:praesens":1.961,"s:fragen:pronomen":-0.518,"s:fragen:sein":0.962,"s:fragen:trennbar":0.643,"s:fragen:vokalwechsel":0.295,"s:fragen:wechselpraep":-0.921,"s:fragen:zeit":1.137,"s:haben:akkusativ":0.998,"s:haben:fragen":-0.399,"s:haben:negation":-0.252,"s:haben:possessiv":0.647,"s:haben:praep_akk":1.331,"s:haben:praesens":-2.19,"s:haben:wechselpraep":-1.81,"s:haben:zeit":1.227,"s:imperativ:akkusativ":0.044,"s:imperativ:dativ":-0.427,"s:imperativ:praesens":1.165,"s:imperativ:vokalwechsel":1.22,"s:indefinit:akkusativ":-0.753,"s:indefinit:praesens":-0.553,"s:komparativ:adj_der":-0.811,"s:komparativ:akkusativ":0.567,"s:komparativ:dativ":0.178,"s:komparativ:fragen":1.213,"s:komparativ:praesens":-0.207,"s:komparativ:sein":1.416,"s:komparativ:zeit":-0.557,"s:konj1:akkusativ":-1.165,"s:konj1:dativ":-0.627,"s:konj1:vokalwechsel":-0.497,"s:konj1:wechselpraep":-0.66,"s:konnektoren:akkusativ":1.031,"s:konnektoren:dativ":0.056,"s:konnektoren:fragen":-1.984,"s:konnektoren:haben":0.156,"s:konnektoren:komparativ":0.048,"s:konnektoren:negation":1.016,"s:konnektoren:praesens":0.882,"s:konnektoren:sein":0.343,"s:konnektoren:wechselpraep":1.384,"s:konnektoren:zeit":-0.498,"s:modal:akkusativ":0.983,"s:modal:dativ":0.596,"s:modal:fragen":0.852,"s:modal:praep_akk":0.381,"s:modal:trennbar":0.541,"s:modal:wechselpraep":0.707,"s:modal:zeit":1.137,"s:negation:akkusativ":1.583,"s:negation:haben":0.697,"s:negation:praesens":0.181,"s:negation:sein":-0.373,"s:negation:zeit":1.369,"s:passiv:sein":-0.945,"s:passiv:wechselpraep":-0.153,"s:perfekt:akkusativ":0.992,"s:perfekt:possessiv":0.737,"s:perfekt:wechselpraep":0.527,"s:perfekt:zeit":0.726,"s:plural:akkusativ":1.158,"s:plural:dativ":-0.909,"s:plural:dieser":-0.65,"s:plural:fragen":0.692,"s:plural:haben":-0.107,"s:plural:konj1":-0.236,"s:plural:negation":-0.644,"s:plural:perfekt":-0.627,"s:plural:possessiv":-0.286,"s:plural:praep_akk":-1.809,"s:plural:praesens":0.658,"s:plural:sein":0.669,"s:plural:trennbar":-0.59,"s:plural:vokalwechsel":0.899,"s:plural:wechselpraep":0.08,"s:plural:zeit":-1.05,"s:possessiv:akkusativ":-0.262,"s:possessiv:dativ":0.208,"s:possessiv:fragen":0.155,"s:possessiv:haben":0.456,"s:possessiv:perfekt":0.534,"s:possessiv:praep_akk":1.24,"s:possessiv:praesens":-0.214,"s:possessiv:pronomen":-0.329,"s:possessiv:sein":1.305,"s:possessiv:vokalwechsel":-1.998,"s:possessiv:wechselpraep":-0.36,"s:possessiv:zeit":-0.592,"s:praep_akk:akkusativ":-1.77,"s:praep_akk:fragen":-0.272,"s:praep_akk:haben":-0.324,"s:praep_akk:modal":-0.243,"s:praep_akk:possessiv":-0.469,"s:praep_akk:praesens":-0.65,"s:praep_akk:zeit":-0.183,"s:praesens:adj_der":-1.237,"s:praesens:adj_ein":-0.982,"s:praesens:akkusativ":0.454,"s:praesens:dativ":-0.079,"s:praesens:dieser":0.245,"s:praesens:fragen":-0.297,"s:praesens:haben":0.223,"s:praesens:imperativ":-1.475,"s:praesens:komparativ":0.363,"s:praesens:konnektoren":-0.769,"s:praesens:negation":-1.084,"s:praesens:possessiv":0.395,"s:praesens:praep_akk":-0.142,"s:praesens:pronomen":-0.878,"s:praesens:sein":-1.096,"s:praesens:trennbar":-0.373,"s:praesens:verb_praep":1.041,"s:praesens:vokalwechsel":-0.823,"s:praesens:wechselpraep":-0.079,"s:praesens:wenn_als":0.237,"s:praesens:zeit":0.96,"s:pronomen:akkusativ":1.387,"s:pronomen:dativ":0.285,"s:pronomen:fragen":0.953,"s:pronomen:possessiv":-0.77,"s:pronomen:praesens":1.141,"s:pronomen:trennbar":-0.017,"s:pronomen:vokalwechsel":-0.059,"s:pronomen:zeit":-1.193,"s:sein:adj_der":0.344,"s:sein:adj_ein":0.597,"s:sein:akkusativ":-0.287,"s:sein:dativ":-0.622,"s:sein:fragen":0.702,"s:sein:komparativ":-3.4,"s:sein:negation":-0.518,"s:sein:possessiv":0.202,"s:sein:praesens":0.033,"s:sein:trennbar":-0.661,"s:sein:wechselpraep":-0.362,"s:sein:zeit":0.579,"s:trennbar:akkusativ":1.337,"s:trennbar:dativ":-0.01,"s:trennbar:fragen":0.2,"s:trennbar:modal":-0.38,"s:trennbar:praesens":-0.095,"s:trennbar:pronomen":2.47,"s:trennbar:sein":-0.911,"s:trennbar:zeit":-0.658,"s:verb_praep:praesens":-0.931,"s:vokalwechsel:akkusativ":-0.24,"s:vokalwechsel:dativ":-1.229,"s:vokalwechsel:dieser":-0.067,"s:vokalwechsel:fragen":2.1,"s:vokalwechsel:imperativ":-0.67,"s:vokalwechsel:konj1":0.825,"s:vokalwechsel:possessiv":1.93,"s:vokalwechsel:praesens":0.959,"s:vokalwechsel:pronomen":-1.107,"s:vokalwechsel:wechselpraep":-1.387,"s:vokalwechsel:zeit":-0.831,"s:wechselpraep:adj_der":0.291,"s:wechselpraep:adj_ein":0.388,"s:wechselpraep:akkusativ":-0.17,"s:wechselpraep:dativ":-0.1,"s:wechselpraep:dieser":-0.948,"s:wechselpraep:fragen":-0.843,"s:wechselpraep:haben":-0.355,"s:wechselpraep:konj1":0.328,"s:wechselpraep:modal":-0.057,"s:wechselpraep:perfekt":-0.669,"s:wechselpraep:possessiv":-0.349,"s:wechselpraep:praesens":0.671,"s:wechselpraep:sein":0.535,"s:wechselpraep:vokalwechsel":0.239,"s:wechselpraep:zeit":-0.595,"s:wenn_als:akkusativ":0.911,"s:wenn_als:praesens":1.106,"s:wenn_als:zeit":0.911,"s:wortbildung:akkusativ":-0.938,"s:wortstellung:adj_der":-0.148,"s:wortstellung:adj_ein":-0.13,"s:wortstellung:akkusativ":-0.472,"s:wortstellung:dativ":-0.429,"s:wortstellung:dieser":-0.045,"s:wortstellung:fragen":-0.203,"s:wortstellung:haben":-0.079,"s:wortstellung:komparativ":-0.095,"s:wortstellung:konj1":-0.285,"s:wortstellung:negation":-0.084,"s:wortstellung:perfekt":-0.174,"s:wortstellung:possessiv":-0.22,"s:wortstellung:praep_akk":-0.09,"s:wortstellung:praesens":-0.897,"s:wortstellung:pronomen":-0.218,"s:wortstellung:sein":-0.812,"s:wortstellung:trennbar":-0.099,"s:wortstellung:vokalwechsel":-0.173,"s:wortstellung:wechselpraep":-0.592,"s:wortstellung:zeit":-0.883,"s:zahlen:akkusativ":-0.802,"s:zahlen:dativ":-0.37,"s:zahlen:possessiv":-0.433,"s:zahlen:praesens":-0.784,"s:zahlen:sein":-0.765,"s:zahlen:wechselpraep":-0.575,"s:zahlen:zeit":-0.783,"s:zeit:adj_der":1.013,"s:zeit:adj_ein":-0.049,"s:zeit:akkusativ":-1.332,"s:zeit:dieser":0.556,"s:zeit:fragen":-0.303,"s:zeit:haben":-0.909,"s:zeit:imperativ":-0.67,"s:zeit:komparativ":0.275,"s:zeit:konj1":0.657,"s:zeit:modal":-1.265,"s:zeit:negation":-1.149,"s:zeit:perfekt":-1.13,"s:zeit:possessiv":0.127,"s:zeit:praep_akk":-1.366,"s:zeit:praesens":-0.06,"s:zeit:pronomen":-1.1,"s:zeit:sein":0.189,"s:zeit:trennbar":0.922,"s:zeit:vokalwechsel":0.605,"s:zeit:wechselpraep":-0.026,"s:zeit:wenn_als":-1.736},"bf":-0.306,"Wf":{"f:adj_der:2":-0.557,"f:adj_der:3":0.13,"f:adj_ein:2":-1.402,"f:adj_ein:3":0.13,"f:akkusativ:1":-0.586,"f:akkusativ:2":-1.216,"f:akkusativ:3":0.13,"f:artikel:0":-1.864,"f:artikel:1":-3.163,"f:artikel:3":0.13,"f:damit_um:3":0.13,"f:dativ:0":-0.307,"f:dativ:1":-0.822,"f:dativ:2":-0.748,"f:dativ:3":-0.072,"f:dieser:3":0.13,"f:es_korrelat:3":0.13,"f:folge:3":0.13,"f:fragen:3":1.734,"f:futur:3":0.13,"f:gegensatz:3":0.13,"f:genitiv:3":0.793,"f:haben:3":-0.027,"f:hin_her:3":0.13,"f:imperativ:3":1.255,"f:indefinit:3":0.13,"f:indem:3":0.13,"f:indirekt:3":0.793,"f:komparativ:1":-0.748,"f:komparativ:2":0.255,"f:komparativ:3":1.791,"f:konj1:3":0.13,"f:konj2:3":0.13,"f:konj2_verg:3":0.13,"f:konnektoren:0":-1.592,"f:konnektoren:1":-0.329,"f:konnektoren:2":-1.592,"f:konnektoren:3":0.793,"f:lassen:3":0.13,"f:modal:3":1.17,"f:modal_subj:3":0.13,"f:n_dekl:3":0.13,"f:negation:3":1.03,"f:nominal:3":0.13,"f:nvv:3":0.13,"f:partikeln:0":0.674,"f:partikeln:2":-1.146,"f:partikeln:3":0.13,"f:partizip:3":0.13,"f:passiv2:3":0.13,"f:passiv:1":0.987,"f:passiv:3":0.793,"f:passiversatz:3":0.13,"f:perfekt:3":1.833,"f:plural:1":-2.423,"f:plural:3":0.13,"f:plusquam:3":0.13,"f:possessiv:2":-2.015,"f:possessiv:3":0.13,"f:praep_akk:3":0.13,"f:praesens:2":-1.037,"f:praesens:3":0.13,"f:praeteritum:3":0.13,"f:pronomen:3":-1.537,"f:reflexiv:3":0.486,"f:relativ:3":1.628,"f:sein:1":-0.748,"f:sein:2":1.231,"f:sein:3":0.829,"f:trennbar:2":-0.748,"f:trennbar:3":0.168,"f:verb_praep:3":0.13,"f:vokalwechsel:2":-0.858,"f:vokalwechsel:3":0.13,"f:war_hatte:2":0.987,"f:war_hatte:3":1.429,"f:wechselpraep:3":-0.058,"f:weil:3":1.169,"f:wenn_als:3":1.102,"f:wortbildung:3":0.13,"f:wortstellung:3":0.13,"f:zahlen:3":0.13,"f:zeit:2":-2.287,"f:zeit:3":-0.02,"f:zu_inf:3":0.13,"f:zweiteilig:3":0.13},"pairs":["adj_der|akkusativ","adj_der|komparativ","adj_der|praesens","adj_der|sein","adj_der|wechselpraep","adj_der|zeit","adj_ein|akkusativ","adj_ein|praesens","adj_ein|sein","adj_ein|wechselpraep","adj_ein|zeit","akkusativ|adj_der","akkusativ|adj_ein","akkusativ|dativ","akkusativ|dieser","akkusativ|fragen","akkusativ|haben","akkusativ|imperativ","akkusativ|komparativ","akkusativ|konj1","akkusativ|konnektoren","akkusativ|modal","akkusativ|negation","akkusativ|perfekt","akkusativ|possessiv","akkusativ|praep_akk","akkusativ|praesens","akkusativ|pronomen","akkusativ|sein","akkusativ|trennbar","akkusativ|vokalwechsel","akkusativ|wechselpraep","akkusativ|wenn_als","akkusativ|zeit","artikel|adj_der","artikel|adj_ein","artikel|akkusativ","artikel|dativ","artikel|dieser","artikel|fragen","artikel|haben","artikel|imperativ","artikel|komparativ","artikel|konj1","artikel|konnektoren","artikel|modal","artikel|negation","artikel|perfekt","artikel|possessiv","artikel|praep_akk","artikel|praesens","artikel|pronomen","artikel|reflexiv","artikel|relativ","artikel|sein","artikel|trennbar","artikel|verb_praep","artikel|vokalwechsel","artikel|wechselpraep","artikel|wenn_als","artikel|zeit","dativ|adj_der","dativ|adj_ein","dativ|akkusativ","dativ|dieser","dativ|fragen","dativ|haben","dativ|imperativ","dativ|komparativ","dativ|konj1","dativ|modal","dativ|negation","dativ|perfekt","dativ|possessiv","dativ|praesens","dativ|pronomen","dativ|reflexiv","dativ|sein","dativ|trennbar","dativ|verb_praep","dativ|vokalwechsel","dativ|wechselpraep","dativ|zeit","dieser|akkusativ","dieser|dativ","dieser|fragen","dieser|praesens","dieser|vokalwechsel","dieser|wechselpraep","dieser|zeit","fragen|akkusativ","fragen|dativ","fragen|dieser","fragen|haben","fragen|komparativ","fragen|modal","fragen|possessiv","fragen|praep_akk","fragen|praesens","fragen|pronomen","fragen|sein","fragen|trennbar","fragen|vokalwechsel","fragen|wechselpraep","fragen|zeit","haben|akkusativ","haben|fragen","haben|negation","haben|possessiv","haben|praep_akk","haben|praesens","haben|wechselpraep","haben|zeit","imperativ|akkusativ","imperativ|dativ","imperativ|praesens","imperativ|vokalwechsel","indefinit|akkusativ","indefinit|praesens","komparativ|adj_der","komparativ|akkusativ","komparativ|dativ","komparativ|fragen","komparativ|praesens","komparativ|sein","komparativ|zeit","konj1|akkusativ","konj1|dativ","konj1|vokalwechsel","konj1|wechselpraep","konnektoren|akkusativ","konnektoren|dativ","konnektoren|fragen","konnektoren|haben","konnektoren|komparativ","konnektoren|negation","konnektoren|praesens","konnektoren|sein","konnektoren|wechselpraep","konnektoren|zeit","modal|akkusativ","modal|dativ","modal|fragen","modal|praep_akk","modal|trennbar","modal|wechselpraep","modal|zeit","negation|akkusativ","negation|haben","negation|praesens","negation|sein","negation|zeit","passiv|sein","passiv|wechselpraep","perfekt|akkusativ","perfekt|possessiv","perfekt|wechselpraep","perfekt|zeit","plural|akkusativ","plural|dativ","plural|dieser","plural|fragen","plural|haben","plural|konj1","plural|negation","plural|perfekt","plural|possessiv","plural|praep_akk","plural|praesens","plural|sein","plural|trennbar","plural|vokalwechsel","plural|wechselpraep","plural|zeit","possessiv|akkusativ","possessiv|dativ","possessiv|fragen","possessiv|haben","possessiv|perfekt","possessiv|praep_akk","possessiv|praesens","possessiv|pronomen","possessiv|sein","possessiv|vokalwechsel","possessiv|wechselpraep","possessiv|zeit","praep_akk|akkusativ","praep_akk|fragen","praep_akk|haben","praep_akk|modal","praep_akk|possessiv","praep_akk|praesens","praep_akk|zeit","praesens|adj_der","praesens|adj_ein","praesens|akkusativ","praesens|dativ","praesens|dieser","praesens|fragen","praesens|haben","praesens|imperativ","praesens|komparativ","praesens|konnektoren","praesens|negation","praesens|possessiv","praesens|praep_akk","praesens|pronomen","praesens|sein","praesens|trennbar","praesens|verb_praep","praesens|vokalwechsel","praesens|wechselpraep","praesens|wenn_als","praesens|zeit","pronomen|akkusativ","pronomen|dativ","pronomen|fragen","pronomen|possessiv","pronomen|praesens","pronomen|trennbar","pronomen|vokalwechsel","pronomen|zeit","sein|adj_der","sein|adj_ein","sein|akkusativ","sein|dativ","sein|fragen","sein|komparativ","sein|negation","sein|possessiv","sein|praesens","sein|trennbar","sein|wechselpraep","sein|zeit","trennbar|akkusativ","trennbar|dativ","trennbar|fragen","trennbar|modal","trennbar|praesens","trennbar|pronomen","trennbar|sein","trennbar|zeit","verb_praep|praesens","vokalwechsel|akkusativ","vokalwechsel|dativ","vokalwechsel|dieser","vokalwechsel|fragen","vokalwechsel|imperativ","vokalwechsel|konj1","vokalwechsel|possessiv","vokalwechsel|praesens","vokalwechsel|pronomen","vokalwechsel|wechselpraep","vokalwechsel|zeit","wechselpraep|adj_der","wechselpraep|adj_ein","wechselpraep|akkusativ","wechselpraep|dativ","wechselpraep|dieser","wechselpraep|fragen","wechselpraep|haben","wechselpraep|konj1","wechselpraep|modal","wechselpraep|perfekt","wechselpraep|possessiv","wechselpraep|praesens","wechselpraep|sein","wechselpraep|vokalwechsel","wechselpraep|zeit","wenn_als|akkusativ","wenn_als|praesens","wenn_als|zeit","wortbildung|akkusativ","wortstellung|adj_der","wortstellung|adj_ein","wortstellung|akkusativ","wortstellung|dativ","wortstellung|dieser","wortstellung|fragen","wortstellung|haben","wortstellung|komparativ","wortstellung|konj1","wortstellung|negation","wortstellung|perfekt","wortstellung|possessiv","wortstellung|praep_akk","wortstellung|praesens","wortstellung|pronomen","wortstellung|sein","wortstellung|trennbar","wortstellung|vokalwechsel","wortstellung|wechselpraep","wortstellung|zeit","zahlen|akkusativ","zahlen|dativ","zahlen|possessiv","zahlen|praesens","zahlen|sein","zahlen|wechselpraep","zahlen|zeit","zeit|adj_der","zeit|adj_ein","zeit|akkusativ","zeit|dativ","zeit|dieser","zeit|fragen","zeit|haben","zeit|imperativ","zeit|komparativ","zeit|konj1","zeit|modal","zeit|negation","zeit|perfekt","zeit|possessiv","zeit|praep_akk","zeit|praesens","zeit|pronomen","zeit|sein","zeit|trennbar","zeit|vokalwechsel","zeit|wechselpraep","zeit|wenn_als"],"th":0.3,"max":4,"al":0.9},"en":{"b":1.198,"W":{"b:adverbs:2":-0.947,"b:adverbs:3":0.098,"b:articles:1":-0.077,"b:articles:2":-0.103,"b:articles:3":0.098,"b:can:2":-0.103,"b:can:3":1.067,"b:causative:2":-0.103,"b:causative:3":0.098,"b:cleft:2":-0.103,"b:cleft:3":0.098,"b:compare:2":-0.103,"b:compare:3":0.499,"b:cond1:2":-0.103,"b:cond1:3":0.098,"b:cond2:2":-0.103,"b:cond2:3":0.098,"b:cond3:2":-0.103,"b:cond3:3":0.098,"b:continuous:2":-0.103,"b:continuous:3":0.353,"b:contrast:2":-0.103,"b:contrast:3":0.098,"b:deduction:2":-0.103,"b:deduction:3":0.098,"b:do:0":0.987,"b:do:2":-0.103,"b:do:3":0.092,"b:ellipsis:2":-0.484,"b:ellipsis:3":0.098,"b:freq:2":0.367,"b:freq:3":0.098,"b:future:2":-0.103,"b:future:3":0.098,"b:future_perf:2":-0.103,"b:future_perf:3":0.098,"b:gerund:2":0.367,"b:gerund:3":0.098,"b:inversion:2":-0.103,"b:inversion:3":0.098,"b:make_do:2":-0.56,"b:make_do:3":0.098,"b:mixed:2":-0.103,"b:mixed:3":0.098,"b:obligation:2":-0.103,"b:obligation:3":0.098,"b:participle:2":-0.103,"b:participle:3":0.098,"b:passive:2":-0.103,"b:passive:3":-0.341,"b:past:1":0.335,"b:past:2":-0.103,"b:past:3":0.098,"b:pastcont:2":-0.103,"b:pastcont:3":0.098,"b:pastirr:2":0.1,"b:pastirr:3":0.243,"b:permission:2":-0.103,"b:permission:3":-0.341,"b:phrasal:2":-0.103,"b:phrasal:3":1.031,"b:place:2":-0.797,"b:place:3":0.193,"b:plurals:1":-0.313,"b:plurals:2":-0.103,"b:plurals:3":0.098,"b:possess:2":0.047,"b:possess:3":0.098,"b:pp_past:2":-0.103,"b:pp_past:3":0.098,"b:ppc:2":-0.103,"b:ppc:3":0.098,"b:presentsimple:0":-1.638,"b:presentsimple:1":0.21,"b:presentsimple:2":1.646,"b:presentsimple:3":0.098,"b:presperf:2":-0.103,"b:presperf:3":0.098,"b:pronouns:1":-0.721,"b:pronouns:2":-0.484,"b:pronouns:3":0.098,"b:purpose:2":-0.544,"b:purpose:3":0.098,"b:quant:1":-0.042,"b:quant:2":-0.209,"b:quant:3":0.098,"b:questions:2":-0.658,"b:questions:3":-0.29,"b:relative:2":-0.103,"b:relative:3":0.098,"b:reported:2":-0.103,"b:reported:3":0.098,"b:so_neither:2":-0.103,"b:so_neither:3":0.098,"b:so_such:2":-0.103,"b:so_such:3":0.098,"b:tags:2":-0.103,"b:tags:3":0.098,"b:thereis:2":-0.103,"b:thereis:3":0.294,"b:time:1":-0.915,"b:time:2":-0.334,"b:time:3":0.752,"b:tobe:2":-0.103,"b:tobe:3":1.601,"b:too_enough:2":-0.103,"b:too_enough:3":-0.206,"b:used_to:2":-0.103,"b:used_to:3":0.098,"b:wish:2":-0.103,"b:wish:3":0.098,"k":-1.772,"s:articles:place":-0.631,"s:articles:possess":0.521,"s:articles:presentsimple":-0.517,"s:articles:time":-0.911,"s:articles:tobe":-0.662,"s:do:presentsimple":0.421,"s:place:possess":-0.169,"s:place:presentsimple":0.486,"s:place:questions":-0.604,"s:place:tobe":1.06,"s:plurals:do":-0.725,"s:plurals:presentsimple":0.037,"s:possess:place":-0.589,"s:possess:presentsimple":-0.169,"s:possess:tobe":0.771,"s:presentsimple:do":-0.42,"s:presentsimple:phrasal":-0.472,"s:presentsimple:place":0.248,"s:presentsimple:possess":-0.304,"s:presentsimple:questions":0.874,"s:presentsimple:time":0.198,"s:presentsimple:tobe":-1.058,"s:questions:place":-0.955,"s:time:presentsimple":0.612,"s:time:tobe":-0.425,"s:tobe:place":0.648,"s:tobe:possess":0.648,"s:tobe:time":-0.387},"bf":-0.122,"Wf":{"f:adverbs:3":0.024,"f:articles:1":-1.123,"f:articles:3":0.024,"f:can:3":1.045,"f:causative:3":0.024,"f:cleft:3":0.024,"f:compare:3":0.053,"f:cond1:3":0.024,"f:cond2:3":0.024,"f:cond3:3":0.024,"f:continuous:3":0.374,"f:contrast:3":0.024,"f:deduction:3":0.024,"f:do:0":-0.835,"f:do:3":1.23,"f:ellipsis:3":0.024,"f:freq:2":0.711,"f:freq:3":0.024,"f:future:3":0.024,"f:future_perf:3":0.024,"f:gerund:2":0.711,"f:gerund:3":0.024,"f:inversion:3":0.024,"f:make_do:3":0.024,"f:mixed:3":0.024,"f:obligation:3":0.024,"f:participle:3":0.024,"f:passive:3":0.024,"f:past:1":-0.369,"f:past:3":0.024,"f:pastcont:3":0.024,"f:pastirr:2":0.417,"f:pastirr:3":0.374,"f:permission:3":0.024,"f:phrasal:3":0.271,"f:place:2":-1.246,"f:place:3":-0.294,"f:plurals:1":-1.331,"f:plurals:3":0.024,"f:possess:2":-0.591,"f:possess:3":0.024,"f:pp_past:3":0.024,"f:ppc:3":0.024,"f:presentsimple:0":-0.994,"f:presentsimple:1":-0.994,"f:presentsimple:2":1.035,"f:presentsimple:3":0.024,"f:presperf:3":0.024,"f:pronouns:3":0.024,"f:purpose:3":0.024,"f:quant:1":-0.835,"f:quant:2":0.417,"f:quant:3":0.024,"f:questions:3":0.024,"f:relative:3":0.024,"f:reported:3":0.024,"f:so_neither:3":0.024,"f:so_such:3":0.024,"f:tags:3":0.024,"f:thereis:3":0.374,"f:time:2":-0.369,"f:time:3":-0.547,"f:tobe:3":1.508,"f:too_enough:3":0.024,"f:used_to:3":0.024,"f:wish:3":0.024},"pairs":["articles|place","articles|possess","articles|presentsimple","articles|time","articles|tobe","do|presentsimple","place|possess","place|presentsimple","place|questions","place|tobe","plurals|do","plurals|presentsimple","possess|place","possess|presentsimple","possess|tobe","presentsimple|do","presentsimple|phrasal","presentsimple|place","presentsimple|possess","presentsimple|questions","presentsimple|time","presentsimple|tobe","questions|place","time|presentsimple","time|tobe","tobe|place","tobe|possess","tobe|time"],"th":0.4,"max":4,"al":0.3}}/*}TUNE*/;
  /* «ядерные» темы (время, залог, наклонение, строй предложения): при уверенной находке показываются всегда — в эталонах A1–A2 они редки,
     модель отбора их недооценивает, а ученику в тексте B1 они важнее артиклей. То же множество — CORE в tools/kern/gr_tune.py. */
  const CORE = { de: set("perfekt praeteritum plusquam passiv passiv2 futur konj1 konj2 konj2_verg zu_inf relativ indirekt wenn_als n_dekl genitiv zweiteilig partizip verb_praep war_hatte lassen damit_um indem gegensatz folge passiversatz modal_subj nvv"),
    en: set("past pastirr presperf pastcont continuous future passive relative cond1 cond2 cond3 mixed reported ppc used_to wish causative inversion tags deduction future_perf participle cleft so_neither contrast permission purpose too_enough so_such") };
  const bucket = w => w < 1 ? 0 : w < 2 ? 1 : w < 2.75 ? 2 : 3;
  const sigm = z => 1 / (1 + Math.exp(-z));
  G.select = (C0, tl) => {
    const U = TUNE[tl], C = {};
    for (const [k, v] of Object.entries(C0)) if (k[0] !== "_") C[k] = v.w;
    if (C.adj_none != null) { if (C.adj_ein == null && C.adj_der == null) C.adj_der = C.adj_none; delete C.adj_none }   // без артикля — тема adj_der («kaltes Wasser»)
    const ids = Object.keys(C); if (!ids.length) return [tl === "de" ? "praesens" : "presentsimple"];
    const pairs = U._p || (U._p = new Set(U.pairs)), strong = ids.filter(o => C[o] >= 2);
    const P = {}, PF = {};
    for (const t of ids) {
      let z = U.b + (U.W[`b:${t}:${bucket(C[t])}`] || 0) + (U.W.k || 0) * strong.filter(o => o !== t).length / 4;
      for (const o of strong) if (o !== t && pairs.has(t + "|" + o)) z += U.W[`s:${t}:${o}`] || 0;
      P[t] = sigm(z); PF[t] = Object.keys(U.Wf).length ? sigm(U.bf + (U.Wf[`f:${t}:${bucket(C[t])}`] || 0)) : 0.5 }
    let keep = ids.sort((a, b) => P[b] - P[a]).filter((t, i) => P[t] >= U.th || i === 0).slice(0, U.max);
    for (const t of ids.filter(t => CORE[tl].has(t) && C[t] >= 2.75).slice(0, U.max)) if (!keep.includes(t)) {    // ядерная тема при уверенной находке — всегда
      const rest = keep.filter(k => !(CORE[tl].has(k) && C[k] >= 2.75));
      if (keep.length >= U.max && rest.length) keep.splice(keep.indexOf(rest[rest.length - 1]), 1);
      if (keep.length < U.max) keep.push(t) }
    return keep.sort((a, b) => (P[b] * (1 - U.al) + PF[b] * U.al) - (P[a] * (1 - U.al) + PF[a] * U.al));
  };
  /* ================= объяснения ru / uk по темам =================
     X[id](ev, cand) → [ru, uk] или null (нечего сказать по этому предложению). «q» — слово в кавычках. */
  const q = x => `«${x}»`;
  const MODM = { kann: ["можно / умею", "можна / вмію"], kannst: ["можешь / умеешь", "можеш / вмієш"], können: ["можно / умеем", "можна / вміємо"], könnt: ["можете", "можете"], muss: ["надо, обязан", "треба, мушу"], musst: ["надо, должен", "треба, мусиш"], müssen: ["надо", "треба"], müsst: ["надо", "треба"],
    will: ["хочу", "хочу"], willst: ["хочешь", "хочеш"], wollen: ["хотим", "хочемо"], wollt: ["хотите", "хочете"], soll: ["следует, велели", "слід, сказали"], sollst: ["следует", "слід"], sollen: ["следует", "слід"], sollt: ["следует", "слід"],
    darf: ["можно, разрешено", "можна, дозволено"], darfst: ["можно, разрешено", "можна, дозволено"], dürfen: ["можно, разрешено", "можна, дозволено"], möchte: ["хотел(а) бы", "хотів (хотіла) б"], möchtest: ["хотел(а) бы", "хотів (хотіла) б"], möchten: ["хотели бы", "хотіли б"],
    mag: ["нравится", "подобається"], magst: ["нравится", "подобається"], mögen: ["нравится", "подобається"] };
  const XDE = {
    sein: e => e.v && [`${q(e.v)} — форма sein («быть»); в немецком этот глагол нельзя пропустить: ich bin, du bist, er ist.`, `${q(e.v)} — форма sein («бути»); у німецькій це дієслово не можна пропустити: ich bin, du bist, er ist.`],
    praesens: e => e.v && [`${q(e.v)} — настоящее время (Präsens): окончание зависит от лица (ich -e, du -st, er/sie/es -t, wir/sie -en).`, `${q(e.v)} — теперішній час (Präsens): закінчення залежить від особи (ich -e, du -st, er/sie/es -t, wir/sie -en).`],
    fragen: e => e.wh ? [`Вопрос с вопросительным словом ${q(e.wh)}: оно стоит первым, глагол ${q(e.v)} — вторым.`, `Питання з питальним словом ${q(e.wh)}: воно стоїть першим, дієслово ${q(e.v)} — другим.`]
      : e.v && [`Вопрос «да / нет»: глагол ${q(e.v)} стоит первым, подлежащее — сразу за ним.`, `Питання «так / ні»: дієслово ${q(e.v)} стоїть першим, підмет — одразу за ним.`],
    haben: e => e.v && [`${q(e.v)} — форма haben («иметь»): ich habe, du hast, er hat; часто там, где по-русски «у меня есть».`, `${q(e.v)} — форма haben («мати»): ich habe, du hast, er hat; часто там, де українською «у мене є».`],
    artikel: e => e.np ? [`${q(e.np)}: артикль показывает род, число и падеж — учите существительное сразу с артиклем.`, `${q(e.np)}: артикль показує рід, число й відмінок — учіть іменник одразу з артиклем.`]
      : [`Существительные в немецком пишутся с большой буквы и обычно стоят с артиклем (der, die, das / ein, eine).`, `Іменники в німецькій пишуться з великої літери й зазвичай мають артикль (der, die, das / ein, eine).`],
    plural: e => e.w && [`${q(e.w)} — множественное число; окончания мн. ч. разные (-e, -en, -er, -s, без окончания), их учат вместе со словом.`, `${q(e.w)} — множина; закінчення множини різні (-e, -en, -er, -s, без закінчення), їх учать разом зі словом.`],
    akkusativ: e => e.time ? [`${q(e.np)} — время без предлога стоит в Akkusativ: den ganzen Tag, jeden Montag.`, `${q(e.np)} — час без прийменника стоїть в Akkusativ: den ganzen Tag, jeden Montag.`]
      : e.p ? [`После ${q(e.p)} всегда винительный падеж (Akkusativ): ${q(e.np)}.`, `Після ${q(e.p)} завжди знахідний відмінок (Akkusativ): ${q(e.np)}.`]
      : e.np && [`${q(e.np)} — прямое дополнение (кого? что?) в винительном падеже: der → den, ein → einen; die, das, eine — без изменений.`, `${q(e.np)} — прямий додаток (кого? що?) у знахідному відмінку: der → den, ein → einen; die, das, eine — без змін.`],
    negation: e => e.kein ? [`${q(e.w)} отрицает существительное (там, где было бы ein или артикля нет).`, `${q(e.w)} заперечує іменник (там, де було б ein або артикля немає).`]
      : [`«nicht» отрицает глагол, прилагательное или всё предложение; стоит перед тем, что отрицает, или в конце.`, `«nicht» заперечує дієслово, прикметник або все речення; стоїть перед тим, що заперечує, або в кінці.`],
    possessiv: e => e.w && [`${q(e.w)} — притяжательное слово; окончание у него как у ein / kein: mein Freund, meine Mutter, meinen Bruder.`, `${q(e.w)} — присвійне слово; закінчення в нього як у ein / kein: mein Freund, meine Mutter, meinen Bruder.`],
    modal: e => e.v && [`${q(e.v)} — модальный глагол${MODM[(e.v || "").toLowerCase()] ? ` («${MODM[e.v.toLowerCase()][0]}»)` : ""}; второй глагол${e.inf ? ` ${q(e.inf)}` : ""} — в инфинитиве, в конце.`, `${q(e.v)} — модальне дієслово${MODM[(e.v || "").toLowerCase()] ? ` («${MODM[e.v.toLowerCase()][1]}»)` : ""}; друге дієслово${e.inf ? ` ${q(e.inf)}` : ""} — в інфінітиві, у кінці.`],
    trennbar: e => e.prt && e.v && e.prt !== e.v ? [`${q(e.v)} … ${q(e.prt)} — глагол с отделяемой приставкой: в предложении приставка уходит в самый конец.`, `${q(e.v)} … ${q(e.prt)} — дієслово з відокремлюваним префіксом: у реченні префікс іде в самий кінець.`]
      : e.inf ? [`${q(e.inf)} — глагол с отделяемой приставкой: в настоящем она уходит в конец, в инфинитиве и Partizip II остаётся при глаголе (aufstehen, aufgestanden).`, `${q(e.inf)} — дієслово з відокремлюваним префіксом: у теперішньому він іде в кінець, в інфінітиві й Partizip II лишається при дієслові (aufstehen, aufgestanden).`]
      : e.prt && [`${q(e.prt)} — отделяемая приставка: стоит в конце предложения.`, `${q(e.prt)} — відокремлюваний префікс: стоїть у кінці речення.`],
    zeit: e => { const t = (e.np || "").toLowerCase();
      if (/^um\b/.test(t)) return [`${q(e.np)}: «um» — с часами (um acht Uhr, um halb neun).`, `${q(e.np)}: «um» — з годинами (um acht Uhr, um halb neun).`];
      if (/^am\b/.test(t)) return [`${q(e.np)}: «am» (= an dem) — с днями недели, датами и частями дня (am Montag, am Abend).`, `${q(e.np)}: «am» (= an dem) — з днями тижня, датами й частинами дня (am Montag, am Abend).`];
      if (/^im\b/.test(t)) return [`${q(e.np)}: «im» (= in dem) — с месяцами и временами года (im Mai, im Winter).`, `${q(e.np)}: «im» (= in dem) — з місяцями й порами року (im Mai, im Winter).`];
      return e.np ? [`${q(e.np)} отвечает на вопрос «когда?» — обстоятельство времени; обычно стоит рано: сразу после глагола или в начале.`, `${q(e.np)} відповідає на питання «коли?» — обставина часу; зазвичай стоїть рано: одразу після дієслова або на початку.`]
        : [`Здесь есть указание времени («когда?»): am + день, um + час, im + месяц.`, `Тут є вказівка часу («коли?»): am + день, um + година, im + місяць.`] },
    imperativ: e => e.v && (e.sie ? [`${q(e.v + " Sie")} — вежливая просьба (повелительное наклонение): глагол первым, за ним Sie.`, `${q(e.v + " Sie")} — ввічливе прохання (наказовий спосіб): дієслово першим, за ним Sie.`]
      : [`${q(e.v)} — повелительное наклонение (просьба, указание): глагол первым; к «ты» — без du и без -st (Komm! Nimm!), к «вы» — Kommt!, вежливо — Kommen Sie!`, `${q(e.v)} — наказовий спосіб (прохання, вказівка): дієслово першим; до «ти» — без du і без -st (Komm! Nimm!), до «ви» — Kommt!, ввічливо — Kommen Sie!`]),
    vokalwechsel: e => e.inf && [`${q(e.inf)}: у этого глагола в формах du и er/sie/es меняется гласная (fahren → du fährst, essen → er isst, sehen → er sieht).`, `${q(e.inf)}: у цього дієслова у формах du та er/sie/es змінюється голосна (fahren → du fährst, essen → er isst, sehen → er sieht).`],
    dativ: e => e.p ? [`После ${q(e.p)} всегда дательный падеж (Dativ): ${q(e.np)} (der → dem, die → der, мн. ч. → den …-n).`, `Після ${q(e.p)} завжди давальний відмінок (Dativ): ${q(e.np)} (der → dem, die → der, множина → den …-n).`]
      : e.np && [`${q(e.np)} — кому? — дательный падеж (Dativ): dem, der, einem, einer; мне — mir, тебе — dir.`, `${q(e.np)} — кому? — давальний відмінок (Dativ): dem, der, einem, einer; мені — mir, тобі — dir.`],
    perfekt: e => e.v && [`Perfekt (разговорное прошедшее): ${q(e.v)} + причастие ${q(e.pp)} в конце; ${e.aux === "sein" ? "с sein — глаголы движения и перемены состояния (gehen, fahren, aufstehen)" : "большинство глаголов образуют его с haben"}.`, `Perfekt (розмовний минулий час): ${q(e.v)} + дієприкметник ${q(e.pp)} у кінці; ${e.aux === "sein" ? "із sein — дієслова руху й зміни стану (gehen, fahren, aufstehen)" : "більшість дієслів утворюють його з haben"}.`],
    weil: e => e.w && [`${q(e.w)} — подчинительный союз: начинает придаточное, спрягаемый глагол уходит в его конец; перед союзом — запятая.`, `${q(e.w)} — підрядний сполучник: починає підрядне речення, відмінюване дієслово йде в його кінець; перед сполучником — кома.`],
    pronomen: e => e.w && [`${q(e.w)} — личное местоимение${e.c === "Dat" ? " в дательном падеже (кому?)" : e.c === "Akk" ? " в винительном падеже (кого?)" : " не в именительном падеже"}: mich / mir, dich / dir, ihn / ihm, uns, euch, Sie / Ihnen.`, `${q(e.w)} — особовий займенник${e.c === "Dat" ? " у давальному відмінку (кому?)" : e.c === "Akk" ? " у знахідному відмінку (кого?)" : " не в називному відмінку"}: mich / mir, dich / dir, ihn / ihm, uns, euch, Sie / Ihnen.`],
    reflexiv: e => e.w && [`${q(e.w)} — возвратное местоимение («себя / -ся»): ich wasche mich, du freust dich, er … sich.`, `${q(e.w)} — зворотний займенник («себе / -ся»): ich wasche mich, du freust dich, er … sich.`],
    wechselpraep: e => e.c === "Dat" ? [`${q(e.np)}: ${q(e.p)} + Dativ — где? (место, без движения).`, `${q(e.np)}: ${q(e.p)} + Dativ — де? (місце, без руху).`]
      : e.c === "Akk" ? [`${q(e.np)}: ${q(e.p)} + Akkusativ — куда? (направление, движение).`, `${q(e.np)}: ${q(e.p)} + Akkusativ — куди? (напрямок, рух).`]
      : e.p && [`${q(e.p)} — предлог места: где? → Dativ, куда? → Akkusativ.`, `${q(e.p)} — прийменник місця: де? → Dativ, куди? → Akkusativ.`],
    war_hatte: e => e.v && [`${q(e.v)} — Präteritum: sein, haben и модальные глаголы в прошлом обычно говорят так (war, hatte, konnte), а не в Perfekt.`, `${q(e.v)} — Präteritum: sein, haben і модальні дієслова в минулому зазвичай кажуть так (war, hatte, konnte), а не в Perfekt.`],
    komparativ: e => [`${e.w ? q(e.w) + " — с" : "С"}равнение: -er + als (schneller als), am …-sten (am schnellsten); gut → besser, gern → lieber, viel → mehr.`, `${e.w ? q(e.w) + " — п" : "П"}орівняння: -er + als (schneller als), am …-sten (am schnellsten); gut → besser, gern → lieber, viel → mehr.`],
    adj_ein: e => e.a && [`${q(e.a)}${e.d ? ` после ${q(e.d)}` : ""}: окончание прилагательного показывает род и падеж (ein guter Tee, eine gute Idee, ein gutes Buch, einen guten Tee).`, `${q(e.a)}${e.d ? ` після ${q(e.d)}` : ""}: закінчення прикметника показує рід і відмінок (ein guter Tee, eine gute Idee, ein gutes Buch, einen guten Tee).`],
    adj_der: e => e.d ? [`${q(e.a)} после ${q(e.d)}: артикль уже показал падеж, поэтому у прилагательного короткое окончание -e или -en.`, `${q(e.a)} після ${q(e.d)}: артикль уже показав відмінок, тому в прикметника коротке закінчення -e або -en.`]
      : e.a && [`${q(e.a)} без артикля: прилагательное берёт окончание артикля (kaltes Wasser, guter Wein, mit kaltem Wasser).`, `${q(e.a)} без артикля: прикметник бере закінчення артикля (kaltes Wasser, guter Wein, mit kaltem Wasser).`],
    konnektoren: e => { const w = (e.w || "").toLowerCase();
      if (/^(und|aber|oder|denn|sondern)$/.test(w)) return [`${q(e.w)} соединяет два предложения и стоит «на нуле»: порядок слов после него обычный, глагол — на 2-м месте.`, `${q(e.w)} з'єднує два речення й стоїть «на нулі»: порядок слів після нього звичайний, дієслово — на 2-му місці.`];
      if (w === "obwohl") return [`«obwohl» («хотя») начинает придаточное: глагол уходит в конец; trotzdem — то же по смыслу, но в главном предложении.`, `«obwohl» («хоча») починає підрядне речення: дієслово йде в кінець; trotzdem — те саме за змістом, але в головному реченні.`];
      return e.w && [`${q(e.w)} — связка на 1-м месте: сразу за ней глагол, подлежащее — после глагола (deshalb suche ich …).`, `${q(e.w)} — зв'язка на 1-му місці: одразу за нею дієслово, підмет — після дієслова (deshalb suche ich …).`] },
    adj_none: () => null,
    wenn_als: e => (e.w || "").toLowerCase() === "als" ? [`«als» — «когда» про один случай в прошлом (Als ich klein war …); глагол — в конце.`, `«als» — «коли» про один випадок у минулому (Als ich klein war …); дієслово — у кінці.`]
      : [`«wenn» — «когда / если»: в настоящем и будущем и о повторяющемся в прошлом; глагол — в конце придаточного.`, `«wenn» — «коли / якщо»: у теперішньому й майбутньому та про повторюване в минулому; дієслово — у кінці підрядного.`],
    indirekt: e => [`Косвенный вопрос${e.w ? ` с ${q(e.w)}` : ""}: это придаточное, глагол уходит в конец (Ich weiß nicht, ob …; Wissen Sie, wo …?).`, `Непряме питання${e.w ? ` з ${q(e.w)}` : ""}: це підрядне речення, дієслово йде в кінець (Ich weiß nicht, ob …; Wissen Sie, wo …?).`],
    relativ: e => e.w && [`${q(e.w)} — относительное местоимение («который»): род и число — как у слова${e.n ? ` ${q(e.n)}` : ""}, падеж — по роли в придаточном; глагол — в конце.`, `${q(e.w)} — відносний займенник («який»): рід і число — як у слова${e.n ? ` ${q(e.n)}` : ""}, відмінок — за роллю в підрядному; дієслово — у кінці.`],
    passiv: e => [`Пассив: werden + причастие${e.pp ? ` ${q(e.pp)}` : ""} — важно действие, а не кто его делает (es wird gemacht — «это делают»).`, `Пасив: werden + дієприкметник${e.pp ? ` ${q(e.pp)}` : ""} — важлива дія, а не хто її робить (es wird gemacht — «це роблять»).`],
    praeteritum: e => e.v && [`${q(e.v)} — Präteritum: прошедшее время для рассказов и письменных текстов (machte, ging, kam).`, `${q(e.v)} — Präteritum: минулий час для розповідей і письмових текстів (machte, ging, kam).`],
    konj2: e => e.v && [`${q(e.v)} — Konjunktiv II («бы»): вежливая просьба, мечта, совет (Könnten Sie …? Ich würde … Ich hätte gern …).`, `${q(e.v)} — Konjunktiv II («би»): ввічливе прохання, мрія, порада (Könnten Sie …? Ich würde … Ich hätte gern …).`],
    zu_inf: e => (e.w || "").toLowerCase() === "um" ? [`«um … zu» — «чтобы»: инфинитив с zu в самом конце.`, `«um … zu» — «щоб»: інфінітив із zu в самому кінці.`]
      : [`Инфинитив с «zu» в конце: после многих глаголов и выражений (Lust haben, versuchen, vergessen, es ist schön …).`, `Інфінітив із «zu» у кінці: після багатьох дієслів і виразів (Lust haben, versuchen, vergessen, es ist schön …).`],
    genitiv: e => e.p ? [`После ${q(e.p)} — родительный падеж (Genitiv): ${q(e.np)}.`, `Після ${q(e.p)} — родовий відмінок (Genitiv): ${q(e.np)}.`]
      : e.np && [`${q(e.np)} — родительный падеж (чей?): des …-(e)s, der …; у имён — -s (Annas Auto).`, `${q(e.np)} — родовий відмінок (чий?): des …-(e)s, der …; в імен — -s (Annas Auto).`],
    verb_praep: e => e.inf && [`${q(e.inf + " " + (e.p || "").toLowerCase())} — глагол с постоянным предлогом; учите их парой (warten auf, denken an).`, `${q(e.inf + " " + (e.p || "").toLowerCase())} — дієслово з постійним прийменником; учіть їх парою (warten auf, denken an).`],
    futur: e => e.v && [`Futur I: ${q(e.v)} + инфинитив${e.inf ? ` ${q(e.inf)}` : ""} в конце — обещание, план, предположение.`, `Futur I: ${q(e.v)} + інфінітив${e.inf ? ` ${q(e.inf)}` : ""} у кінці — обіцянка, план, припущення.`],
    plusquam: e => [`Plusquamperfekt${e.v ? `: ${q(e.v)} + ${q(e.pp)}` : ""} — что случилось ещё раньше другого прошлого (часто с nachdem).`, `Plusquamperfekt${e.v ? `: ${q(e.v)} + ${q(e.pp)}` : ""} — що сталося ще раніше за інше минуле (часто з nachdem).`],
    passiv2: () => [`Пассив с модальным глаголом (muss gemacht werden) или в Perfekt (ist gemacht worden).`, `Пасив із модальним дієсловом (muss gemacht werden) або в Perfekt (ist gemacht worden).`],
    konj2_verg: e => [`Konjunktiv II о прошлом${e.v ? `: ${q(e.v)} + ${q(e.pp)}` : ""} — то, что могло бы случиться, но не случилось.`, `Konjunktiv II про минуле${e.v ? `: ${q(e.v)} + ${q(e.pp)}` : ""} — те, що могло б статися, але не сталося.`],
    zweiteilig: e => e.a && [`Парный союз ${q(e.a + " … " + e.b)}: две части связаны одним смыслом.`, `Парний сполучник ${q(e.a + " … " + e.b)}: дві частини пов'язані одним змістом.`],
    n_dekl: e => e.w && [`${q(e.w)} — слабое склонение (n-Deklination): у ${q(e.l)} во всех падежах, кроме именительного, окончание -(e)n.`, `${q(e.w)} — слабка відміна (n-Deklination): у ${q(e.l)} в усіх відмінках, крім називного, закінчення -(e)n.`],
    konj1: e => e.v && [`${q(e.v)} — Konjunktiv I: так передают чужие слова (косвенная речь в новостях): er sagt, er sei krank.`, `${q(e.v)} — Konjunktiv I: так передають чужі слова (непряма мова в новинах): er sagt, er sei krank.`],
    partizip: e => e.w && [`${q(e.w)} — причастие в роли прилагательного (lachend — «смеющийся», gekauft — «купленный»), окончания — как у прилагательного.`, `${q(e.w)} — дієприкметник у ролі прикметника (lachend — «усміхнений», gekauft — «куплений»), закінчення — як у прикметника.`],
    nominal: e => e.w && [`${q(e.w)} — именной стиль: вместо придаточного — существительное с предлогом (bei Regen = wenn es regnet).`, `${q(e.w)} — іменний стиль: замість підрядного — іменник із прийменником (bei Regen = wenn es regnet).`],
    zahlen: e => e.w && (/\.$|^(erst|zweit|dritt|viert)/i.test(e.w) ? [`${q(e.w)} — порядковое числительное: с точкой в цифрах (der 3. Mai = der dritte Mai), окончания — как у прилагательного.`, `${q(e.w)} — порядковий числівник: із крапкою в цифрах (der 3. Mai = der dritte Mai), закінчення — як у прикметника.`]
      : [`${q(e.w)} — числительное: 21 = einundzwanzig (сначала единицы), даты — am dritten Mai.`, `${q(e.w)} — числівник: 21 = einundzwanzig (спершу одиниці), дати — am dritten Mai.`]),
    praep_akk: e => e.p && [`После ${q(e.p)} всегда Akkusativ: ${q(e.np)} (für, ohne, durch, gegen, um, bis, entlang).`, `Після ${q(e.p)} завжди Akkusativ: ${q(e.np)} (für, ohne, durch, gegen, um, bis, entlang).`],
    wortstellung: e => e.tekamolo ? [`Несколько обстоятельств подряд идут в порядке «когда — почему — как — где» (TeKaMoLo).`, `Кілька обставин поспіль ідуть у порядку «коли — чому — як — де» (TeKaMoLo).`]
      : e.w && [`В начале — ${q(e.w)}, а не подлежащее: глагол${e.v ? ` ${q(e.v)}` : ""} всё равно второй, подлежащее — сразу после него (инверсия).`, `На початку — ${q(e.w)}, а не підмет: дієслово${e.v ? ` ${q(e.v)}` : ""} однаково друге, підмет — одразу після нього (інверсія).`],
    dieser: e => e.w && [`${q(e.w)} — dieser / jeder / welcher склоняются как определённый артикль (dieser — der, diese — die, dieses — das, diesen — den).`, `${q(e.w)} — dieser / jeder / welcher відмінюються як означений артикль (dieser — der, diese — die, dieses — das, diesen — den).`],
    hin_her: e => e.w && [`${q(e.w)}: hin — движение от говорящего («туда»), her — к говорящему («сюда»); Wohin? — куда, Woher? — откуда.`, `${q(e.w)}: hin — рух від мовця («туди»), her — до мовця («сюди»); Wohin? — куди, Woher? — звідки.`],
    indefinit: e => e.w && [`${q(e.w)} — неопределённое местоимение (jemand — кто-то, niemand — никто, man — «люди вообще», einer / keiner — один / ни один).`, `${q(e.w)} — неозначений займенник (jemand — хтось, niemand — ніхто, man — «люди взагалі», einer / keiner — один / жоден).`],
    lassen: e => [`${e.w ? q(e.w) + " — " : ""}lassen + инфинитив: «поручить сделать» (Ich lasse das Auto reparieren) или «разрешить, оставить» (Lass mich!).`, `${e.w ? q(e.w) + " — " : ""}lassen + інфінітив: «доручити зробити» (Ich lasse das Auto reparieren) або «дозволити, залишити» (Lass mich!).`],
    folge: e => /so/.test(e.w || "") && /dass/.test(e.w || "") ? [`${q(e.w)} — следствие: «так (что)…»; после dass глагол в конце.`, `${q(e.w)} — наслідок: «так (що)…»; після dass дієслово в кінці.`]
      : e.w && [`${q(e.w)} — следствие («поэтому»)${/^(deshalb|deswegen|daher|darum|folglich)$/i.test(e.w) ? ": слово на 1-м месте, глагол сразу за ним" : ": придаточное, глагол в конце"}.`, `${q(e.w)} — наслідок («тому»)${/^(deshalb|deswegen|daher|darum|folglich)$/i.test(e.w) ? ": слово на 1-му місці, дієслово одразу за ним" : ": підрядне речення, дієслово в кінці"}.`],
    damit_um: e => (e.w || "") === "damit" ? [`«damit» — «чтобы», когда у частей разные подлежащие (или есть модальный глагол); глагол — в конце.`, `«damit» — «щоб», коли в частинах різні підмети (або є модальне дієслово); дієслово — у кінці.`]
      : /zum|zur/i.test(e.w || "") ? [`${q(e.w)} — цель через существительное: «для чтения» (zum Lesen).`, `${q(e.w)} — мета через іменник: «для читання» (zum Lesen).`]
      : [`«um … zu» — «чтобы», когда подлежащее одно; инфинитив с zu — в конце.`, `«um … zu» — «щоб», коли підмет один; інфінітив із zu — у кінці.`],
    indem: e => [`${e.w ? q(e.w) + " — с" : "С"}пособ: indem — «тем, что / путём», ohne dass / ohne … zu — «не …-я», statt … zu — «вместо того чтобы»; глагол в конце.`, `${e.w ? q(e.w) + " — с" : "С"}посіб: indem — «тим, що / шляхом», ohne dass / ohne … zu — «не …-чи», statt … zu — «замість того щоб»; дієслово в кінці.`],
    gegensatz: e => [`${e.w ? q(e.w) + " — п" : "П"}ротивопоставление: während / wohingegen — «тогда как» (глагол в конце), dagegen — «зато» (на 1-м месте).`, `${e.w ? q(e.w) + " — п" : "П"}ротиставлення: während / wohingegen — «тоді як» (дієслово в кінці), dagegen — «натомість» (на 1-му місці).`],
    es_korrelat: e => /dass/.test(e.w || "") ? [`«es» заранее указывает на придаточное (Ich finde es gut, dass …) — по-русски его не переводят.`, `«es» заздалегідь вказує на підрядне речення (Ich finde es gut, dass …) — українською його не перекладають.`]
      : [`«Es» в начале — только заполнитель 1-го места; настоящее подлежащее стоит после глагола (Es kommen viele Gäste).`, `«Es» на початку — лише заповнювач 1-го місця; справжній підмет стоїть після дієслова (Es kommen viele Gäste).`],
    wortbildung: e => e.w && [`${q(e.w)} — слово с суффиксом: -chen / -lein — уменьшительное (всегда das), -bar — «можно сделать», -ung / -heit / -keit — существительные (die).`, `${q(e.w)} — слово із суфіксом: -chen / -lein — зменшувальне (завжди das), -bar — «можна зробити», -ung / -heit / -keit — іменники (die).`],
    passiversatz: e => [`Замена пассива${e.w ? ` (${q(e.w)})` : ""}: ist zu machen — «нужно / можно сделать», lässt sich machen — «можно сделать», machbar — «выполнимый».`, `Заміна пасиву${e.w ? ` (${q(e.w)})` : ""}: ist zu machen — «треба / можна зробити», lässt sich machen — «можна зробити», machbar — «виконуваний».`],
    nvv: e => e.w && [`${q(e.w)} — устойчивое сочинение «существительное + глагол»: смысл несёт существительное, учите пару целиком.`, `${q(e.w)} — стійке сполучення «іменник + дієслово»: зміст несе іменник, учіть пару цілком.`],
    modal_subj: e => e.v && [`${q(e.v + " … " + (e.inf || "sein"))} — модальный глагол как предположение (muss — «наверняка», dürfte / könnte — «наверное») или чужие слова (soll — «говорят»).`, `${q(e.v + " … " + (e.inf || "sein"))} — модальне дієслово як припущення (muss — «напевно», dürfte / könnte — «мабуть») або чужі слова (soll — «кажуть»).`],
    partikeln: e => e.w && [`${q(e.w)} — модальная частица: смягчает или оживляет фразу (Komm mal! Das ist doch schön!), дословно не переводится.`, `${q(e.w)} — модальна частка: пом'якшує або пожвавлює фразу (Komm mal! Das ist doch schön!), дослівно не перекладається.`]
  };
  const XEN = {
    tobe: e => [`${e.v ? q(e.v) + " — ф" : "Ф"}орма to be («быть»): I am, he/she/it is, we/you/they are; в английском её нельзя пропустить.`, `${e.v ? q(e.v) + " — ф" : "Ф"}орма to be («бути»): I am, he/she/it is, we/you/they are; в англійській її не можна пропустити.`],
    presentsimple: e => e.imp ? [`${q(e.v)} — просьба / указание: глагол в начальной форме, без подлежащего.`, `${q(e.v)} — прохання / вказівка: дієслово в початковій формі, без підмета.`]
      : [`Present Simple${e.v ? ` (${q(e.v)})` : ""}: обычные, регулярные действия и факты; у he / she / it — окончание -s.`, `Present Simple${e.v ? ` (${q(e.v)})` : ""}: звичайні, регулярні дії й факти; у he / she / it — закінчення -s.`],
    do: e => e.v ? [`${q(e.v)} — вспомогательный глагол: с ним строят вопрос и отрицание (Do you …? I don't …); основной глагол — в начальной форме.`, `${q(e.v)} — допоміжне дієслово: з ним будують питання й заперечення (Do you …? I don't …); основне дієслово — у початковій формі.`]
      : [`Вопрос в Present Simple обычно строится с do / does (Do you like …?); с to be, can, кто? (Who …?) — без do.`, `Питання в Present Simple зазвичай будують із do / does (Do you like …?); із to be, can, хто? (Who …?) — без do.`],
    articles: e => [`${e.np ? q(e.np) + ": " : ""}a / an — «какой-то, один из», the — «тот самый, известный»; an — перед гласным звуком.`, `${e.np ? q(e.np) + ": " : ""}a / an — «якийсь, один із», the — «той самий, відомий»; an — перед голосним звуком.`],
    plurals: e => e.w && [`${q(e.w)} — множественное число: обычно -s / -es; есть исключения (children, men, people).`, `${q(e.w)} — множина: зазвичай -s / -es; є винятки (children, men, people).`],
    can: e => [`${e.m ? q(e.m) + " — " : ""}can / can't — «могу, умею / не могу»; после него глагол без to (I can swim).`, `${e.m ? q(e.m) + " — " : ""}can / can't — «можу, вмію / не можу»; після нього дієслово без to (I can swim).`],
    thereis: e => [`${e.w ? q(e.w) + ": " : ""}there is / there are — «есть, находится» (о том, что где-то есть).`, `${e.w ? q(e.w) + ": " : ""}there is / there are — «є, знаходиться» (про те, що десь є).`],
    possess: e => e.w && [`${q(e.w)} — принадлежность: my, your, his, her, our, their или 's (Tom's bag).`, `${q(e.w)} — приналежність: my, your, his, her, our, their або 's (Tom's bag).`],
    continuous: e => [`Present Continuous${e.v ? ` (${q(e.v)})` : ""}: am / is / are + -ing — то, что происходит сейчас.`, `Present Continuous${e.v ? ` (${q(e.v)})` : ""}: am / is / are + -ing — те, що відбувається зараз.`],
    time: e => [`${e.np ? q(e.np) + " — к" : "К"}огда? at + часы (at 7), on + дни и даты (on Monday), in + месяцы, годы, части дня (in the morning).`, `${e.np ? q(e.np) + " — к" : "К"}оли? at + години (at 7), on + дні й дати (on Monday), in + місяці, роки, частини дня (in the morning).`],
    pronouns: e => e.w && [`${q(e.w)} — местоимение в объектной форме или «мой / твой» без существительного: me, him, her, us, them · mine, yours.`, `${q(e.w)} — займенник в об'єктній формі або «мій / твій» без іменника: me, him, her, us, them · mine, yours.`],
    past: e => [`Past Simple${e.v ? ` (${q(e.v)})` : ""}: законченное действие в прошлом; у правильных глаголов -ed.`, `Past Simple${e.v ? ` (${q(e.v)})` : ""}: завершена дія в минулому; у правильних дієслів -ed.`],
    compare: e => [`${e.w ? q(e.w) + " — с" : "С"}равнение: -er / more (bigger, more expensive) + than; the -est / the most.`, `${e.w ? q(e.w) + " — п" : "П"}орівняння: -er / more (bigger, more expensive) + than; the -est / the most.`],
    pastirr: e => [`${e.v ? q(e.v) + " — н" : "Н"}еправильный глагол в прошедшем (go → went, see → saw); в вопросе и отрицании — did + начальная форма.`, `${e.v ? q(e.v) + " — н" : "Н"}еправильне дієслово в минулому (go → went, see → saw); у питанні й запереченні — did + початкова форма.`],
    future: e => [`Будущее: will — решение сейчас, обещание, прогноз; going to — план, намерение.`, `Майбутнє: will — рішення зараз, обіцянка, прогноз; going to — план, намір.`],
    quant: e => [`${e.w ? q(e.w) + " — к" : "К"}оличество: some (в утверждении), any (в вопросе и отрицании), much — неисчисляемые, many — исчисляемые.`, `${e.w ? q(e.w) + " — к" : "К"}ількість: some (у ствердженні), any (у питанні й запереченні), much — незлічувані, many — злічувані.`],
    freq: e => [`${e.w ? q(e.w) + " — к" : "К"}ак часто: наречие частоты стоит перед основным глаголом, но после to be (I often cook; I am always late).`, `${e.w ? q(e.w) + " — я" : "Я"}к часто: прислівник частотності стоїть перед основним дієсловом, але після to be (I often cook; I am always late).`],
    place: e => [`${e.np ? q(e.np) + " — г" : "Г"}де? in — внутри, on — на поверхности, at — в точке (at home, at the station); next to, under, behind.`, `${e.np ? q(e.np) + " — д" : "Д"}е? in — всередині, on — на поверхні, at — у точці (at home, at the station); next to, under, behind.`],
    presperf: e => [`Present Perfect${e.aux ? `: ${q(e.aux)} + ${q(e.v)}` : ""} — опыт или результат к настоящему (ever, already, yet).`, `Present Perfect${e.aux ? `: ${q(e.aux)} + ${q(e.v)}` : ""} — досвід або результат на зараз (ever, already, yet).`],
    pp_past: () => [`Present Perfect — без точного времени, результат сейчас; Past Simple — когда именно (yesterday, ago, in 2020).`, `Present Perfect — без точного часу, результат зараз; Past Simple — коли саме (yesterday, ago, in 2020).`],
    pastcont: e => [`Past Continuous${e.v ? ` (${q(e.v)})` : ""}: was / were + -ing — что происходило в какой-то момент в прошлом (часто с when / while).`, `Past Continuous${e.v ? ` (${q(e.v)})` : ""}: was / were + -ing — що відбувалося в певний момент у минулому (часто з when / while).`],
    obligation: e => [`${e.m ? q(e.m) + ": " : ""}must / have to — «надо, обязан», mustn't — «нельзя», should — «стоит, советую».`, `${e.m ? q(e.m) + ": " : ""}must / have to — «треба, мушу», mustn't — «не можна», should — «варто, раджу».`],
    cond1: () => [`Реальное условие: If + Present Simple, … will + глагол (If it rains, I'll stay home).`, `Реальна умова: If + Present Simple, … will + дієслово (If it rains, I'll stay home).`],
    cond2: () => [`Нереальное условие сейчас: If + Past Simple, … would + глагол (If I had time, I would go).`, `Нереальна умова зараз: If + Past Simple, … would + дієслово (If I had time, I would go).`],
    passive: e => [`Пассив: be + третья форма${e.v ? ` (${q(e.v)})` : ""} — важно действие, а не кто его делает.`, `Пасив: be + третя форма${e.v ? ` (${q(e.v)})` : ""} — важлива дія, а не хто її робить.`],
    relative: e => [`${e.w ? q(e.w) + " — о" : "О"}тносительное слово: who — о людях, which — о вещах, that — о тех и других, where — о месте, whose — «чей».`, `${e.w ? q(e.w) + " — в" : "В"}ідносне слово: who — про людей, which — про речі, that — про тих і тих, where — про місце, whose — «чий».`],
    gerund: e => e.to ? [`После ${e.v ? q(e.v) : "этого глагола"} — to + глагол (want to do, decide to go); после enjoy, finish, mind — -ing.`, `Після ${e.v ? q(e.v) : "цього дієслова"} — to + дієслово (want to do, decide to go); після enjoy, finish, mind — -ing.`]
      : [`${e.x ? q(e.x) + " — ф" : "Ф"}орма на -ing после некоторых глаголов и предлогов (enjoy cooking, good at swimming).`, `${e.x ? q(e.x) + " — ф" : "Ф"}орма на -ing після деяких дієслів і прийменників (enjoy cooking, good at swimming).`],
    used_to: () => [`used to + глагол — «раньше (было так), а теперь нет»; be used to + -ing — «привык к».`, `used to + дієслово — «раніше (було так), а тепер ні»; be used to + -ing — «звик до».`],
    phrasal: e => [`${e.v ? q(e.v) : e.prt ? q(e.prt) : "Фразовый глагол"} — фразовый глагол: глагол + частица меняют смысл (turn off, look after); учите целиком.`, `${e.v ? q(e.v) : e.prt ? q(e.prt) : "Фразове дієслово"} — фразове дієслово: дієслово + частка змінюють зміст (turn off, look after); учіть цілим.`],
    tags: () => [`Вопрос-хвостик (…, isn't it? / …, don't you?): после утверждения — отрицательный хвостик, после отрицания — положительный.`, `Питання-хвостик (…, isn't it? / …, don't you?): після ствердження — заперечний хвостик, після заперечення — стверджувальний.`],
    reported: e => [`Косвенная речь${e.v ? ` после ${q(e.v)}` : ""}: время обычно «сдвигается» в прошлое (He said (that) he was tired).`, `Непряма мова${e.v ? ` після ${q(e.v)}` : ""}: час зазвичай «зсувається» в минуле (He said (that) he was tired).`],
    cond3: () => [`Нереальное условие в прошлом: If + had + 3-я форма, … would have + 3-я форма.`, `Нереальна умова в минулому: If + had + 3-тя форма, … would have + 3-тя форма.`],
    ppc: () => [`Present Perfect Continuous: have / has been + -ing — действие длится до сих пор (for — сколько, since — с какого момента).`, `Present Perfect Continuous: have / has been + -ing — дія триває досі (for — скільки, since — з якого моменту).`],
    deduction: e => [`${e.m ? q(e.m) + " — п" : "П"}редположение: must be — «наверняка», might / may — «возможно», can't be — «не может быть».`, `${e.m ? q(e.m) + " — п" : "П"}рипущення: must be — «напевно», might / may — «можливо», can't be — «не може бути».`],
    wish: () => [`I wish / If only + прошедшее — сожаление о настоящем; + had + 3-я форма — о прошлом.`, `I wish / If only + минулий час — жаль про теперішнє; + had + 3-тя форма — про минуле.`],
    causative: () => [`have / get + что + 3-я форма — «сделать руками мастера» (I had my hair cut).`, `have / get + що + 3-тя форма — «зробити руками майстра» (I had my hair cut).`],
    inversion: () => [`Инверсия для выразительности: после Never, Rarely, Not only … вспомогательный глагол идёт перед подлежащим.`, `Інверсія для виразності: після Never, Rarely, Not only … допоміжне дієслово йде перед підметом.`],
    adverbs: e => e.w && [`${q(e.w)} — наречие (как?): обычно прилагательное + -ly (quick → quickly); исключения: good → well, hard, fast.`, `${q(e.w)} — прислівник (як?): зазвичай прикметник + -ly (quick → quickly); винятки: good → well, hard, fast.`],
    make_do: e => e.v && [`${q(e.v + " " + (e.o || ""))}: make — создавать, готовить (make a cake, make a mistake), do — выполнять работу (do homework, do the dishes).`, `${q(e.v + " " + (e.o || ""))}: make — створювати, готувати (make a cake, make a mistake), do — виконувати роботу (do homework, do the dishes).`],
    permission: e => [`${e.w ? q(e.w) + " — п" : "П"}росьба о разрешении: Can I …? (просто), Could I …? (вежливее), May I …? (официально); be allowed to — «разрешено».`, `${e.w ? q(e.w) + " — п" : "П"}рохання про дозвіл: Can I …? (просто), Could I …? (ввічливіше), May I …? (офіційно); be allowed to — «дозволено».`],
    questions: e => e.subj ? [`Вопрос к подлежащему${e.w ? ` (${q(e.w)})` : ""}: без do / did, глагол как в утверждении (Who called? — Кто звонил?).`, `Питання до підмета${e.w ? ` (${q(e.w)})` : ""}: без do / did, дієслово як у ствердженні (Who called? — Хто дзвонив?).`]
      : [`Вопрос с ${e.w ? q(e.w) : "вопросительным словом"}: вопросительное слово + вспомогательный глагол + подлежащее (What do you want?).`, `Питання з ${e.w ? q(e.w) : "питальним словом"}: питальне слово + допоміжне дієслово + підмет (What do you want?).`],
    too_enough: e => [`${e.w ? q(e.w) + ": " : ""}too + прилагательное — «слишком», прилагательное + enough — «достаточно» (big enough); + to … — «чтобы».`, `${e.w ? q(e.w) + ": " : ""}too + прикметник — «занадто», прикметник + enough — «досить» (big enough); + to … — «щоб».`],
    so_such: e => [`${e.w ? q(e.w) + ": " : ""}so + прилагательное (so nice), such + (a) + прилагательное + существительное (such a nice day); … that — «что».`, `${e.w ? q(e.w) + ": " : ""}so + прикметник (so nice), such + (a) + прикметник + іменник (such a nice day); … that — «що».`],
    purpose: e => [`Цель${e.w ? ` (${q(e.w)})` : ""}: to + глагол — «чтобы» (I came to help), for + существительное (for bread), so that — с другим подлежащим.`, `Мета${e.w ? ` (${q(e.w)})` : ""}: to + дієслово — «щоб» (I came to help), for + іменник (for bread), so that — з іншим підметом.`],
    contrast: e => [`${e.w ? q(e.w) + " — у" : "У"}ступка: although + предложение, despite / in spite of + существительное или -ing, however — «однако» (новое предложение).`, `${e.w ? q(e.w) + " — п" : "П"}оступка: although + речення, despite / in spite of + іменник або -ing, however — «однак» (нове речення).`],
    so_neither: e => [`${e.w ? q(e.w) + " — «" : "«"}я тоже»: So + вспомогательный глагол + подлежащее (So do I); после отрицания — Neither (Neither can I).`, `${e.w ? q(e.w) + " — «" : "«"}я теж»: So + допоміжне дієслово + підмет (So do I); після заперечення — Neither (Neither can I).`],
    future_perf: e => [`${e.w ? q(e.w) + ": " : ""}will be + -ing — процесс в момент будущего, will have + 3-я форма — «уже сделаю к …».`, `${e.w ? q(e.w) + ": " : ""}will be + -ing — процес у момент майбутнього, will have + 3-тя форма — «вже зроблю до …».`],
    participle: e => [`Причастный оборот${e.w ? ` (${q(e.w)})` : ""}: -ing — одновременно / причина, Having + 3-я форма — сначала, 3-я форма — пассив; подлежащее — то же, что в главном.`, `Дієприкметниковий зворот${e.w ? ` (${q(e.w)})` : ""}: -ing — одночасно / причина, Having + 3-тя форма — спершу, 3-тя форма — пасив; підмет — той самий, що в головному.`],
    cleft: () => [`Выделение: It was … who / that … — «именно …», What I need is … — «что мне нужно, так это …».`, `Виділення: It was … who / that … — «саме …», What I need is … — «що мені треба, так це …».`],
    ellipsis: () => [`Замена и пропуск: one / ones вместо существительного, so / not вместо целой фразы (I think so), повтор только вспомогательного глагола (She can, but I can't).`, `Заміна й пропуск: one / ones замість іменника, so / not замість цілої фрази (I think so), повтор лише допоміжного дієслова (She can, but I can't).`],
    mixed: () => [`Смешанное условие: условие о прошлом, результат о настоящем (или наоборот).`, `Змішана умова: умова про минуле, результат про теперішнє (або навпаки).`]
  };
  G.why = (gr, C, facts, tl) => {
    const X = tl === "de" ? XDE : XEN, R = { ru: [], uk: [] };
    for (const id of gr) { const f = X[id], c = C[id === "adj_der" && !C.adj_der ? "adj_none" : id]; if (!f || !c) continue;
      if (id === "dativ" && c.ev && !c.ev.p && gr.includes("pronomen") && C.pronomen && C.pronomen.ev.w === c.ev.np) continue;      // «mir» объяснит pronomen
      const r = f(c.ev || {}, c); if (r && r[0]) { R.ru.push(r[0]); R.uk.push(r[1]) } }
    return R;
  };
  G.detect = async (a, tl, env) => tl === "de" ? detectDE(a, env) : detectEN(a, env);
  G.topics = async (a, tl, env) => {
    const { C, facts } = await G.detect(a, tl, env);
    const gr = G.select(C, tl);
    return { gr, cand: C, facts, why: G.why ? G.why(gr, C, facts, tl, a) : null };
  };
  if (typeof module !== "undefined" && module.exports) module.exports = G; else root.sdGram = G;
})(typeof self !== "undefined" ? self : this);
