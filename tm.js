/* Sprich-Kern, шаг 6: память переводов (window.sdTM; в Node — require("./tm.js")).
   Пары предложений Tatoeba (CC BY 2.0 FR) и OPUS (OpenSubtitles, TED2020, QED) DE / EN → RU / UK, отобранные под уровень сайта (tools/tm/README.md).
   Данные: <база>/<de|en>/meta.json, p###.json — «дом» предложения по началу (якорь P), s###.json — указатель по концу (якорь S);
   n00..n3f.json — имена и места из записей (Tom → Том, род).
   Поиск: точное совпадение (имена и числа обобщены: «Tom ist müde» = «Lena ist müde») и почти точное — отличие в одном слове
   (замена, лишнее или недостающее слово): по принципу «ящиков» одно изменение оставляет целым начало или конец предложения.
   Перевод почти точного совпадения чинится: имя, число (с согласованием: 2 года / 5 лет), артикль, частица, знаменательное слово
   (перевод — словарь tr2, форма — morph.js: тот же падеж, число, род). Не вышло починить — совпадение не годится.
   Длинное предложение — по частям (запятая, точка с запятой, двоеточие): каждая часть — точно или почти точно.
   env = {load: (tl, файл) → Promise<json>, M: sdMorph, mload: загрузчик morph.js, tr: (слово, tl, предложение) → {lem, tr: {ru, uk}},
          ruuk: (ru) → Promise<uk> — необязательно: украинский по правилам из русского, если в памяти его нет (ruuk.js)} */
(function (root) {
  const T = {};
  const trH = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0 } return h };
  const hex = (n, d) => n.toString(16).padStart(d, "0");
  T.trH = trH;
  /* ключ — как tools/tm/tm_common.py: нижний регистр, ß → ss, ё → е, без апострофа внутри слова, без знаков */
  T.norm = s => String(s).normalize("NFC").toLowerCase().replace(/ß/g, "ss").replace(/ё/g, "е").replace(/[’‘`´]/g, "'")
    .replace(/([\p{L}\p{N}_])'(?=[\p{L}\p{N}_])/gu, "$1").replace(/[^\p{L}\p{N}_\s]/gu, " ").split(/\s+/).filter(Boolean).join(" ");
  const WTOK = /[\p{L}\p{N}]+(?:['’][\p{L}\p{N}]+)*/gu;
  T.words = s => [...String(s).normalize("NFC").matchAll(WTOK)].map(m => ({ w: m[0], i: m.index }));
  const A = n => n <= 2 ? n : n >> 1;                        // длина начала-якоря
  const anchorP = (k, n) => n + "<" + k.slice(0, A(n)).join(" ");
  const anchorS = (k, n) => n + ">" + k.slice(A(n)).join(" ");

  /* ---------- данные ----------
     env.load(tl, "meta" | "n00") → JSON; env.bin(tl, файл, начало, конец) → ArrayBuffer (запрос Range; без начала — весь файл);
     env.gunzip(Uint8Array) → строка (по умолчанию DecompressionStream) */
  const C = {};
  const memo = (k, f) => C[k] || (C[k] = Promise.resolve().then(f).catch(e => { delete C[k]; return null }));
  const meta = (env, tl) => memo(tl + ":meta", () => env.load(tl, "meta"));
  const index = (env, tl) => memo(tl + ":idx", async () => { const b = await env.bin(tl, "idx.bin"); return b ? new Uint32Array(b) : null });
  async function gunzip(env, u8) {
    if (env.gunzip) return env.gunzip(u8);
    const ds = new Blob([u8]).stream().pipeThrough(new DecompressionStream("gzip"));
    return await new Response(ds).text();
  }
  // корзина i (0 … nb − 1 — P, nb … — S)
  const bucket = (env, tl, i) => memo(tl + ":b" + i, async () => {
    const M = await meta(env, tl), I = await index(env, tl); if (!M || !I) return {};
    const a = I[i], b = I[i + 1]; if (b <= a) return {};
    let v = 0; while (v + 1 < M.vs.length && M.vs[v + 1] <= a) v++;
    const buf = await env.bin(tl, M.vol[v], a - M.vs[v], b - M.vs[v]); if (!buf) return {};
    return JSON.parse(await gunzip(env, new Uint8Array(buf)));
  });
  const nameShard = (env, tl, w) => memo(tl + ":n" + w, async () => { const M = await meta(env, tl); if (!M) return null;
    const sh = await memo(tl + ":ns" + (trH(w) % M.nn), () => env.load(tl, "n" + hex(trH(w) % M.nn, 2))); return sh && sh[w] || null });
  T.name = (env, tl, w) => nameShard(env, tl, w);

  /* имена: из n слово с большой буквы, которого нет в словаре (env.tr: name: 1 / null) */
  const STOPCAP = /^(Ich|Du|Er|Sie|Es|Wir|Ihr|I|You|He|She|It|We|They|Mr|Mrs|Ms|Dr|Herr|Frau|OK|Okay)$/;
  async function nameAt(env, tl, w, start, sent) {
    if (/^\p{Lu}/u.test(w) && await nameShard(env, tl, w)) return 2;
    if (!/^\p{Lu}\p{Ll}+$/u.test(w) || STOPCAP.test(w)) return false;
    if (!env.tr) return false;
    const r = await env.tr(w, tl, sent).catch(() => null);
    if (r && r.name) return true;
    if (!r && tl === "de" && !start) return true;
    if (!r && start) { const lo = await env.tr(w.toLowerCase(), tl, sent).catch(() => null); return !lo }
    return false;
  }
  /* артикли в ключе обобщены: der / die / den … → _d, ein / eine / einen … → _e, the / a / an → _a (в переводе их не видно) */
  const ARTG = { de: { der: "_d", die: "_d", das: "_d", den: "_d", dem: "_d", des: "_d", ein: "_e", eine: "_e", einen: "_e", einem: "_e", einer: "_e", eines: "_e" }, en: { the: "_a", a: "_a", an: "_a" } };
  const art = (tl, k) => (ARTG[tl] && ARTG[tl][k]) || k;
  /* предложение → токены ключа: {w (как в тексте), k (норм.), g ("_n", "_0", артикль или k)} */
  T.key = async function (s, tl, env) {
    const W = T.words(s), out = [];
    for (let i = 0; i < W.length; i++) { const w = W[i].w, k = T.norm(w);
      if (!k) continue;
      let g = art(tl, k);
      if (/^\p{N}+$/u.test(w)) g = "_0";
      else { const nm = await nameAt(env, tl, w, i === 0, s); if (nm) { g = "_n"; if (nm !== 2) { out.push({ w, k, g, soft: art(tl, k) }); continue } } }
      out.push({ w, k, g }) }
    return out;
  };

  /* расстояние ≤ 1 между массивами слов: null или {op: "="|"sub"|"ins"|"del", i (позиция в запросе), j (в записи)} */
  function edit1(q, e) {
    const m = q.length, n = e.length;
    if (Math.abs(m - n) > 1) return null;
    let i = 0; while (i < m && i < n && q[i] === e[i]) i++;
    if (i === m && i === n) return { op: "=" };
    if (m === n) { for (let t = i + 1; t < m; t++) if (q[t] !== e[t]) return null; return { op: "sub", i, j: i } }
    if (m === n + 1) { for (let t = i; t < n; t++) if (q[t + 1] !== e[t]) return null; return { op: "ins", i, j: i } }      // в запросе лишнее слово q[i]
    for (let t = i; t < m; t++) if (q[t] !== e[t + 1]) return null; return { op: "del", i, j: i };                           // в записи лишнее слово e[j]
  }

  /* все записи на расстоянии ≤ 1 */
  T.find = async function (s, tl, env, K) {
    K = K || await T.key(s, tl, env);
    const q = K.map(x => x.g), m = q.length; if (!m) return [];
    const M = await meta(env, tl); if (!M || !M.nb) return [];
    const ns = m <= 2 ? [m] : [m - 1, m, m + 1].filter(n => n >= 3 || n === m), P = new Map(), S = new Map();
    for (const n of ns) { const a = A(n);
      if (n === m || a <= Math.min(m, n)) { const ap = n + "<" + q.slice(0, a).join(" "); P.set(ap, trH(ap) % M.nb) }
      if (n >= 3 && n - a <= m) { const as = n + ">" + q.slice(m - (n - a)).join(" "); S.set(as, M.nb + trH(as) % M.ns) } }
    const got = {};
    await Promise.all([...new Set([...P.values(), ...S.values()])].map(async i => { got[i] = await bucket(env, tl, i) }));
    const seen = new Set(), out = [], homes = new Map();
    const take = e => { if (seen.has(e[0] + "\t" + e[1])) return; const ed = edit1(q, e[0].split(" ")); if (ed) { seen.add(e[0] + "\t" + e[1]); out.push({ key: e[0], src: e[1], ru: e[2], uk: e[3], w: e[4], ed }) } };
    for (const [ap, i] of P) for (const e of (got[i][ap] || [])) take(e);
    for (const [as, i] of S) for (const k of (got[i][as] || [])) { const kk = k.split(" ");
      if (!edit1(q, kk)) continue; const ap = anchorP(kk, kk.length); homes.set(ap, trH(ap) % M.nb) }
    await Promise.all([...new Set(homes.values())].filter(i => !got[i]).map(async i => { got[i] = await bucket(env, tl, i) }));
    for (const [ap, i] of homes) for (const e of (got[i][ap] || [])) take(e);
    const rank = x => (x.ed.op === "=" ? 0 : 1);
    out.sort((a, b) => rank(a) - rank(b) || b.w - a.w);
    return out;
  };

  /* ---------- перевод ---------- */
  const CYRW = /[\p{L}'’ʼ-]+/gu;
  const L = { ru: { please: "пожалуйста" }, uk: { please: "будь ласка" } };
  // слова, которые в переводе не видны (артикли) или почти не меняют перевод (частицы)
  const FREE = { de: new Set("der die das den dem des ein eine einen einem einer eines doch mal ja halt eben denn wohl eigentlich gerade einfach".split(" ")),
    en: new Set("the a an just really so well".split(" ")) };
  const ART = { de: new Set("der die das den dem des ein eine einen einem einer eines".split(" ")), en: new Set("the a an".split(" ")) };
  const PLEASE = { de: "bitte", en: "please" };

  /* транслитерация имени, которого нет в names.json */
  const TRL = { ru: [["tsch", "ч"], ["sch", "ш"], ["ch", "х"], ["sh", "ш"], ["ph", "ф"], ["th", "т"], ["ck", "к"], ["qu", "кв"], ["ie", "и"], ["ei", "ай"], ["eu", "ой"], ["äu", "ой"], ["au", "ау"],
      ["ja", "я"], ["ju", "ю"], ["je", "е"], ["jo", "йо"], ["ß", "сс"], ["tz", "ц"], ["x", "кс"], ["z", "ц"], ["ä", "е"], ["ö", "ё"], ["ü", "ю"], ["y", "и"], ["a", "а"], ["b", "б"], ["c", "к"], ["d", "д"],
      ["e", "е"], ["f", "ф"], ["g", "г"], ["h", "х"], ["i", "и"], ["j", "й"], ["k", "к"], ["l", "л"], ["m", "м"], ["n", "н"], ["o", "о"], ["p", "п"], ["r", "р"], ["s", "с"], ["t", "т"], ["u", "у"], ["v", "в"], ["w", "в"]],
    uk: [["tsch", "ч"], ["sch", "ш"], ["ch", "х"], ["sh", "ш"], ["ph", "ф"], ["th", "т"], ["ck", "к"], ["qu", "кв"], ["ie", "і"], ["ei", "ай"], ["eu", "ой"], ["äu", "ой"], ["au", "ау"],
      ["ja", "я"], ["ju", "ю"], ["je", "є"], ["jo", "йо"], ["ß", "сс"], ["tz", "ц"], ["x", "кс"], ["z", "ц"], ["ä", "е"], ["ö", "е"], ["ü", "ю"], ["y", "і"], ["a", "а"], ["b", "б"], ["c", "к"], ["d", "д"],
      ["e", "е"], ["f", "ф"], ["g", "г"], ["h", "г"], ["i", "і"], ["j", "й"], ["k", "к"], ["l", "л"], ["m", "м"], ["n", "н"], ["o", "о"], ["p", "п"], ["r", "р"], ["s", "с"], ["t", "т"], ["u", "у"], ["v", "в"], ["w", "в"]] };
  T.translit = (w, tl) => { const x = w.toLowerCase().replace(/^y(?=[aeiouäöü])/, "j"); let o = "", i = 0;
    while (i < x.length) { const r = TRL[tl].find(([a]) => x.startsWith(a, i)); if (r) { o += r[1]; i += r[0].length } else i++ }
    o = o.replace(/(.)х$/, "$1").replace(/ах(?=[бвгдклмнпрстфц])/g, "а").replace(/ех(?=[бвгдклмнпрстфц])/g, "е").replace(/([аеиоуюяэі])л$/, "$1ль");   // Johann, Lehmann: h после гласной не читается
    return o ? o[0].toUpperCase() + o.slice(1) : w };
  const gGuess = (tl, x) => /[ая]$/.test(x) ? "f" : /[бвгґджзклмнпрстфхцчшщй]$/.test(x) ? "m" : "";

  const cap = s => s ? s[0].toUpperCase() + s.slice(1) : s;
  const low1 = s => s ? s[0].toLowerCase() + s.slice(1) : s;
  const endP = s => (String(s).match(/[.!?…]+["»“”]?$/) || [""])[0];
  function fixEnd(t, s) {          // знак в конце — как у исходного предложения
    const e = endP(s).replace(/["»“”]/g, "");
    if (!e) return t;
    return t.replace(/[.!?…]+(?=["»“”]?$)/, e).replace(/([^.!?…"»“”])$/, "$1" + e);
  }
  // слова перевода: [{w, i}]
  const twords = t => [...String(t).matchAll(CYRW)].map(m => ({ w: m[0], i: m.index }));
  const replAt = (t, x, y) => t.slice(0, x.i) + y + t.slice(x.i + x.w.length);
  const keepCase = (old, nw) => /^\p{Lu}/u.test(old) ? cap(nw) : nw;

  /* разбор слова перевода (лемма + признаки) */
  async function an(env, tl, w) { if (!env.M || !env.mload) return []; try { return await env.M.skAnalyze(tl, w, env.mload) } catch (e) { return [] } }
  async function infl(env, tl, lemma, want) { if (!env.M || !env.mload) return null; try { return await env.M.skInflect(tl, lemma, want, env.mload) } catch (e) { return null } }
  const GR = /^(nomn|gent|datv|accs|ablt|loct|voct|gen2|loc2|sing|plur|masc|femn|neut|1per|2per|3per|past|pres|futr|impr|anim|inan)$/;
  const grams = tag => tag.split(/[ ,]/).filter(g => GR.test(g));

  /* имя в падеже: словарь morph.js, иначе окончания по правилу */
  async function nameForm(env, tl, lemma, g, gr) {
    const want = gr.filter(x => /^(nomn|gent|datv|accs|ablt|loct|voct)$/.test(x));
    const cs = want[0] || "nomn"; if (cs === "nomn") return lemma;
    const f = await infl(env, tl, lemma.toLowerCase(), [cs, "sing"]); if (f) return cap(f);
    const R = { ru: { m: { gent: "а", datv: "у", accs: "а", ablt: "ом", loct: "е" }, fa: { gent: "ы", datv: "е", accs: "у", ablt: "ой", loct: "е" }, fya: { gent: "и", datv: "е", accs: "ю", ablt: "ей", loct: "е" } },
      uk: { m: { gent: "а", datv: "у", accs: "а", ablt: "ом", loct: "і" }, fa: { gent: "и", datv: "і", accs: "у", ablt: "ою", loct: "і" }, fya: { gent: "ї", datv: "ї", accs: "ю", ablt: "єю", loct: "ї" } } }[tl];
    if (/а$/.test(lemma)) { let st = lemma.slice(0, -1), e = R.fa[cs]; if (tl === "ru" && /[гкхжшчщ]$/.test(st) && e === "ы") e = "и"; return st + e }
    if (/я$/.test(lemma)) return lemma.slice(0, -1) + R.fya[cs];
    if (g === "m" && /[бвгґджзклмнпрстфхцчшщ]$/.test(lemma)) return lemma + R.m[cs];
    return lemma;                  // Мэри, Сами — не склоняются
  }

  /* найти в переводе слово-имя для исходного имени: по названию из names.json или по транслитерации (первые 3 буквы) */
  async function findName(env, tl, t, used, nameSrc, na, first) {
    const want = (na && na[tl === "ru" ? 0 : 1]) || T.translit(nameSrc, tl);
    const pre = want.toLowerCase().slice(0, Math.min(3, want.length - 1 || 1));
    const W = twords(t), c = W.filter(x => /^\p{Lu}/u.test(x.w) && !used.has(x.i) && x.w.toLowerCase().startsWith(pre));
    if (c.length) return c[0];
    // запасной путь: единственное слово с большой буквы, не в начале (или в начале, если и в исходном имя первым), не местоимение
    const d = W.filter((x, i) => /^\p{Lu}/u.test(x.w) && !used.has(x.i) && (i > 0 || first) && !/^(Я|Ты|Ти|Он|Він|Она|Вона|Мы|Ми|Вы|Ви|Они|Вони|Это|Це)$/.test(x.w));
    return d.length === 1 ? d[0] : null;
  }

  /* согласование слова рода: прошедшее время, краткие прилагательные, прилагательные в им. п. — сменить род */
  async function regender(env, tl, t, g1, g2) {
    if (!g1 || !g2 || g1 === g2) return t;
    const G = { m: "masc", f: "femn" }; let out = t, shift = 0;
    const TW = twords(t);
    for (let k = 0; k < TW.length; k++) { const x = TW[k];
      const A0 = await an(env, tl, x.w.toLowerCase()); if (!A0.length) continue;
      const a = A0[0]; const gr = new Set(grams(a.tag || "")), pos = a.pos || (a.tag || "").split(/[ ,]/)[0];
      if (!gr.has("sing") && !(pos === "VERB" && gr.has("past"))) continue;
      if (!gr.has(G[g1])) continue;
      let pred = false;                       // полное прилагательное в им. п. как сказуемое («Ліза втомлена»): после него нет существительного
      if (/^(ADJF|PRTF)/.test(a.tag || "") && gr.has("nomn")) { const nx = TW[k + 1]; const B = nx ? await an(env, tl, nx.w.toLowerCase()) : [];
        pred = !B.some(b => /^NOUN/.test(b.tag || "")) }
      if (!(pos === "VERB" && gr.has("past")) && pos !== "ADJS" && pos !== "PRTS" && !pred) continue;
      const want = [...gr].filter(z => z !== G[g1]).concat(G[g2]);
      const f = await infl(env, tl, a.l, want); if (!f) return null;
      const y = keepCase(x.w, f); out = out.slice(0, x.i + shift) + y + out.slice(x.i + shift + x.w.length); shift += y.length - x.w.length }
    return out;
  }

  /* числительное → форма существительного после него (2 года, 5 лет, 21 год) */
  async function numAgree(env, tl, t) {
    const W = twords(t); let out = t, shift = 0;
    const re = /\d+/g; let m;
    while ((m = re.exec(t))) { const n = +m[0], nx = W.find(x => x.i > m.index + m[0].length - 1 && x.i <= m.index + m[0].length + 1); if (!nx) continue;
      const A0 = await an(env, tl, nx.w.toLowerCase()); const a = A0.find(z => /^NOUN/.test(z.tag || "")); if (!a) continue;
      const gr = new Set(grams(a.tag)); if (!(gr.has("nomn") || gr.has("accs") || gr.has("gent"))) continue;     // только «есть / прошло N …»
      const n10 = n % 10, n100 = n % 100;
      const want = n100 >= 11 && n100 <= 14 ? ["gent", "plur"] : n10 === 1 ? [gr.has("gent") ? "gent" : "nomn", "sing"] : n10 >= 2 && n10 <= 4 ? (tl === "uk" ? ["nomn", "plur"] : ["gent", "sing"]) : ["gent", "plur"];
      const f = await infl(env, tl, a.l, want); if (!f) continue;
      const y = keepCase(nx.w, f); out = out.slice(0, nx.i + shift) + y + out.slice(nx.i + shift + nx.w.length); shift += y.length - nx.w.length }
    return out;
  }

  /* имена и числа запроса — в перевод записи */
  async function swapSlots(env, tl, sl, t, qK, e) {
    const eW = T.words(e.src), eSlots = [], qSlots = qK.filter(x => x.g === "_n" || x.g === "_0");
    const ek = e.key.split(" ");
    eW.filter(x => T.norm(x.w)).forEach((x, i) => { if (ek[i] === "_0" || ek[i] === "_n") eSlots.push({ g: ek[i], w: x.w }) });
    if (eSlots.length !== qSlots.length) return null;
    let out = t; const used = new Set();
    for (let i = 0; i < eSlots.length; i++) { const a = eSlots[i], b = qSlots[i];
      if (a.g !== b.g) return null;
      if (a.w === b.w) continue;
      if (a.g === "_0") { const re = new RegExp("(^|\\D)" + a.w + "(?!\\d)"); if (!re.test(out)) return null; out = out.replace(re, "$1" + b.w); continue }
      const na = await nameShard(env, sl, a.w), nb = await nameShard(env, sl, b.w);
      const x = await findName(env, tl, out, used, a.w, na, T.words(e.src)[0] && T.words(e.src)[0].w === a.w); if (!x) return null;
      const lem = nb ? nb[tl === "ru" ? 0 : 1] || T.translit(b.w, tl) : T.translit(b.w, tl);
      const g1 = na ? na[2] : "", g2 = nb ? nb[2] : gGuess(tl, lem);
      // падеж имени в переводе
      let gr = [];
      const lemA = (na && na[tl === "ru" ? 0 : 1]) || x.w;
      if (x.w.toLowerCase() !== lemA.toLowerCase()) {
        const A0 = await an(env, tl, x.w.toLowerCase()), zs = A0.filter(q => /Name|Geox|Surn/.test(q.tag || "") && !q.guess && String(q.l).toLowerCase() === lemA.toLowerCase());
        const prev = (out.slice(0, x.i).match(/([\p{L}]+)\s*$/u) || ["", ""])[1].toLowerCase();
        const GEN = /^(у|от|від|для|без|из|із|з|до|около|возле|біля|после|після|кроме|крім)$/, DAT = /^(к|ко|по)$/;
        if (zs.length) gr = [...new Set(zs.flatMap(z => grams(z.tag || "")))];
        else { const w = x.w.toLowerCase();                 // имени нет в словаре (или оно совпадает с другим словом: Тома — том): падеж по окончанию и предлогу
          gr = g1 === "f" ? (/(ой|ей|ою|єю)$/.test(w) ? ["ablt"] : /[ую]$/.test(w) ? ["accs"] : /[ыиії]$/.test(w) ? (DAT.test(prev) ? ["datv"] : ["gent"]) : /[еі]$/.test(w) ? ["datv"] : [])
            : (/(ом|ем|єм)$/.test(w) ? ["ablt"] : /[ая]$/.test(w) ? (GEN.test(prev) ? ["gent"] : ["accs"]) : /[ую]$/.test(w) ? ["datv"] : /[еі]$/.test(w) ? ["loct"] : []) }
        if (gr.some(g => g === "gent") && gr.some(g => g === "accs") && !GEN.test(prev)) gr = gr.filter(g => g !== "gent");
      } else { const pv = (out.slice(0, x.i).match(/([\p{L}]+)\s*$/u) || ["", ""])[1].toLowerCase();   // несклоняемое (Мэри): падеж по предлогу
        if (/^(у|от|від|для|без|из|із|до)$/.test(pv)) gr = ["gent"]; else if (/^(с|со|з|зі)$/.test(pv)) gr = ["ablt"]; else if (/^(к|ко)$/.test(pv)) gr = ["datv"] }
      const y = await nameForm(env, tl, lem, g2, gr);
      out = replAt(out, x, y); used.add(x.i);
      if (g1 && g2 && g1 !== g2 && eSlots.filter(z => z.g === "_n").length > 1) return null;      // два имени и смена рода — не угадаем согласование
      const subj = !gr.some(g => /^(gent|datv|accs|ablt|loct)$/.test(g));      // род меняем, только если имя — подлежащее
      if (subj && eSlots.filter(z => z.g === "_n").length === 1 && g1 && g2 && g1 !== g2) { out = await regender(env, tl, out, g1, g2); if (out === null) return null } }
    if (qSlots.some(x => x.g === "_0")) out = await numAgree(env, tl, out);
    return out;
  }

  /* перевод слова-источника → варианты начальных форм перевода */
  async function trOf(env, w, sl, tl, sent) {
    if (!env.tr) return [];
    const r = await env.tr(w, sl, sent).catch(() => null); if (!r || !r.tr) return [];
    const txt = String(r.tr[tl] || "").replace(/\([^)]*\)/g, ""); if (!txt || /^≈/.test(txt)) return [];
    return txt.split(/[,;/]/).map(x => x.trim().toLowerCase().replace(/ё/g, "е")).filter(Boolean);
  }

  /* замена одного знаменательного слова: в переводе записи найти перевод старого слова и поставить перевод нового в той же форме */
  async function swapWord(env, tl, sl, t, oldW, newW, eSrc, qS) {
    const lo = oldW.toLowerCase(), ln = newW.toLowerCase();
    if (ART[sl].has(lo) && ART[sl].has(ln)) return t;                         // der → ein: в переводе артиклей нет
    const O = await trOf(env, oldW, sl, tl, eSrc), Nw = await trOf(env, newW, sl, tl, qS);
    if (!O.length || !Nw.length) return null;
    const single = Nw.filter(x => !/\s/.test(x)); if (!single.length) return null;
    const oldSet = new Set(O.flatMap(x => { const p = x.split(/\s+/); return [x, p[0], p[p.length - 1]] }));
    const W = twords(t), hits = [];
    for (const x of W) { const A0 = await an(env, tl, x.w.toLowerCase());
      const z = A0.find(a => oldSet.has(String(a.l).replace(/ё/g, "е"))); if (z) hits.push({ x, a: z }) }
    if (hits.length !== 1) return null;
    const { x, a } = hits[0], gr = grams(a.tag || ""), pos = (a.tag || "").split(/[ ,]/)[0];
    for (const cand of single) {
      const B = await an(env, tl, cand); const b = B.find(z => String(z.l).replace(/ё/g, "е") === cand && (z.tag || "").split(/[ ,]/)[0] === pos) || B.find(z => String(z.l).replace(/ё/g, "е") === cand);
      if (!b) continue;
      const bpos = (b.tag || "").split(/[ ,]/)[0];
      if (bpos !== pos && !(/^(VERB|INFN)$/.test(bpos) && /^(VERB|INFN)$/.test(pos))) continue;
      let want = gr;
      if (pos === "NOUN") want = gr.filter(g => /^(nomn|gent|datv|accs|ablt|loct|sing|plur)$/.test(g));
      if (/^(VERB|INFN)$/.test(pos)) want = gr.filter(g => /^(sing|plur|1per|2per|3per|past|pres|futr|impr|masc|femn|neut)$/.test(g)).concat(pos === "INFN" ? ["INFN"] : []);
      const f = want.length ? await infl(env, tl, b.l, want) : b.l;
      if (!f) continue;
      let out = replAt(t, x, keepCase(x.w, f));
      if (pos === "NOUN") {                                       // род изменился: прилагательное / местоимение перед ним
        const gOld = gr.find(g => /^(masc|femn|neut)$/.test(g)), gNew = grams(b.tag || "").find(g => /^(masc|femn|neut)$/.test(g));
        if (gOld && gNew && gOld !== gNew && gr.includes("sing")) {
          const W2 = twords(out), k = W2.findIndex(y => y.i === x.i); let shift = 0, s2 = out;
          for (let j = k - 1; j >= 0 && j >= k - 2; j--) { const y = W2[j]; const Y = await an(env, tl, y.w.toLowerCase());
            const c = Y.find(z => /^(ADJF|PRTF|NPRO|NUMR)/.test(z.tag || "") && (z.tag || "").includes(gOld)); if (!c) break;
            const w2 = grams(c.tag).filter(g => g !== gOld).concat(gNew); const f2 = await infl(env, tl, c.l, w2); if (!f2) return null;
            s2 = s2.slice(0, y.i) + keepCase(y.w, f2) + s2.slice(y.i + y.w.length) }
          out = s2 }
      }
      return out;
    }
    return null;
  }

  /* лишнее / недостающее слово: «bitte»; частицы и артикли — перевод тот же; наречие — вставить перевод перед глаголом
     (или перед последним словом: «Это удобно» + sehr → «Это очень удобно») / убрать его перевод */
  const ADV = /^(ADVB|PRCL|PRED|COMP)/;
  async function advTr(env, w, sl, tl, sent) {
    const O = await trOf(env, w, sl, tl, sent); const one = O.find(x => !/\s/.test(x)); if (!one) return null;
    const A0 = await an(env, tl, one); return A0.some(a => ADV.test(a.tag || "")) && !A0.some(a => /^(NOUN|VERB|INFN)/.test(a.tag || "") && a.z > 4) ? { O, one } : null;
  }
  async function insDel(env, tl, sl, t, w, op, eSrc, qS) {
    const lo = w.toLowerCase();
    if (lo === PLEASE[sl]) { const p = L[tl].please;
      if (op === "ins") return /[.!?…]$/.test(t) ? t.replace(/([.!?…]+)$/, ", " + p + "$1") : t + ", " + p;
      const re = new RegExp(",?\\s*" + p + ",?", "i"); return re.test(t) ? cap(t.replace(re, "").replace(/^\s+/, "").replace(/\s+([.!?…])/, "$1")) : null }
    if (FREE[sl].has(lo)) return t;
    const a = await advTr(env, w, sl, tl, op === "ins" ? qS : eSrc); if (!a) return null;
    const W = twords(t);
    if (op === "ins") {
      let at = null;
      for (const x of W) { const A0 = await an(env, tl, x.w.toLowerCase()); if (A0.length && /^(VERB|INFN)/.test(A0[0].tag || "")) { at = x; break } }
      if (!at) for (const x of W) { const A0 = await an(env, tl, x.w.toLowerCase()); if (A0.length && /^(ADJS|ADVB|PRED|PRTS)/.test(A0[0].tag || "") && x.w.toLowerCase() !== "не") { at = x; break } }
      if (!at) return null;
      const y = at === W[0] ? cap(a.one) + " " + low1(at.w) : a.one + " " + at.w;
      return t.slice(0, at.i) + y + t.slice(at.i + at.w.length);
    }
    const set = new Set(a.O.flatMap(x => x.split(/\s+/)));
    for (const x of W) { if (!set.has(x.w.toLowerCase().replace(/ё/g, "е"))) continue;
      let out = (t.slice(0, x.i) + t.slice(x.i + x.w.length)).replace(/\s{2,}/g, " ").replace(/\s+([,.!?…])/g, "$1").replace(/^[\s,]+/, "");
      return x.i === 0 ? cap(out) : out }
    return null;
  }
  async function fromEntry(env, tl, sl, s, qK, e) {
    const tgt = e[tl]; if (!tgt) return null;
    let t = await swapSlots(env, tl, sl, tgt, qK, e); if (t === null) return null;
    const ed = e.ed;
    if (ed.op === "sub") { const eW = T.words(e.src).filter(x => T.norm(x.w)); t = await swapWord(env, tl, sl, t, eW[ed.j].w, qK[ed.i].w, e.src, s) }
    else if (ed.op === "ins") t = await insDel(env, tl, sl, t, qK[ed.i].w, "ins", e.src, s);
    else if (ed.op === "del") { const eW = T.words(e.src).filter(x => T.norm(x.w)); t = await insDel(env, tl, sl, t, eW[ed.j].w, "del", e.src, s) }
    if (t === null) return null;
    t = fixEnd(t, s);
    return /^\p{Ll}/u.test(t) ? cap(t) : t;
  }

  /* перевод одного предложения (или части) */
  async function one(s, sl, env, want, opt) {
    let K = await T.key(s, sl, env); if (!K.length) return null;
    let M0 = await T.find(s, sl, env, K);
    if (!M0.length && K.some(x => x.soft)) { K = K.map(x => x.soft ? { w: x.w, k: x.k, g: x.soft } : x); M0 = await T.find(s, sl, env, K) }   // «Deutschland» — не имя
    if (!M0.length) return null;
    const res = { how: null, from: null };
    for (const tl of want) {
      for (const e of M0) { if (e.ed.op !== "=" && (res.how === "exact" || opt.exact)) break;
        const t = await fromEntry(env, tl, sl, s, K, e); if (t === null) continue;
        res[tl] = t; if (!res.how || (res.how === "near" && e.ed.op === "=")) { res.how = e.ed.op === "=" ? "exact" : "near"; res.from = { src: e.src, ru: e.ru, uk: e.uk, op: e.ed.op } }
        break }
    }
    // украинского в памяти нет — перевод русского по правилам (ruuk.js, шаг 6б): env.ruuk(ru) → uk
    if (want.includes("uk") && !res.uk && env.ruuk) {
      let ru = res.ru;
      if (!ru) for (const e of M0) { if (e.ed.op !== "=" && (res.how === "exact" || opt.exact)) break; const t = await fromEntry(env, "ru", sl, s, K, e); if (t === null) continue;
        ru = t; if (!res.how) { res.how = e.ed.op === "=" ? "exact" : "near"; res.from = { src: e.src, ru: e.ru, uk: e.uk, op: e.ed.op } } break }
      if (ru) { const u = await Promise.resolve(env.ruuk(ru)).catch(() => null); if (u) { res.uk = u; res.ukBy = "ruuk" } }
    }
    return res.how ? res : null;
  }

  /* части предложения: запятая, точка с запятой, двоеточие, тире; сочинительный союз внутри (≥ 3 слов с каждой стороны);
     союз в начале части переводим отдельно: «…, aber ich habe keine Zeit» → «…, но» + перевод «Ich habe keine Zeit.» */
  const CONJ = { de: { und: ["и", "і"], aber: ["но", "але"], oder: ["или", "або"], denn: ["ведь", "бо"], sondern: ["а", "а"] },
    en: { and: ["и", "і"], but: ["но", "але"], or: ["или", "або"], because: ["потому что", "бо"], so: ["поэтому", "тому"], when: ["когда", "коли"], if: ["если", "якщо"], that: ["что", "що"] } };
  function parts(s, tl) {
    const P = []; let last = 0; const re = /\s*([,;:–—])\s+/g; let m;
    while ((m = re.exec(s))) { P.push({ t: s.slice(last, m.index), sep: m[1] }); last = m.index + m[0].length }
    P.push({ t: s.slice(last), sep: "" });
    const C = CONJ[tl] || {}, out = [];
    for (const p of P.filter(p => T.norm(p.t))) {
      const ws = p.t.split(/\s+/), cut = ws.findIndex((w, i) => i >= 3 && i <= ws.length - 3 && C[w.toLowerCase()]);
      if (cut > 0) { out.push({ t: ws.slice(0, cut).join(" "), sep: "" }); out.push({ t: ws.slice(cut).join(" "), sep: p.sep }) } else out.push(p) }
    for (const p of out) { const ws = p.t.split(/\s+/), c = ws[0] && C[ws[0].toLowerCase()];
      if (c && ws.length > 2) { p.conj = c; p.t = ws.slice(1).join(" ") } }
    return out;
  }

  /* opt.exact — только точные совпадения (как на сайте: ручная проверка 03.12 — почти точные и по частям пока слишком часто неверны) */
  T.translate = async function (s, sl, env, want, opt) {
    want = want || ["ru", "uk"]; opt = opt || {}; s = String(s).trim();
    const r = await one(s, sl, env, want, opt); if (r && want.every(tl => r[tl])) return r;
    if (opt.exact) return r;
    const P = parts(s, sl);
    if (P.length < 2 && !(P[0] && P[0].conj)) return r;
    const out = { how: "parts", from: [], ru: "", uk: "" };
    for (let i = 0; i < P.length; i++) { const p = P[i], last = i === P.length - 1;
      const t = p.t.replace(/[.!?…]+$/, ""), q = cap(last ? p.t : t + ".");
      const x = await one(q, sl, env, want, opt);
      if (!x || !want.every(tl => x[tl])) return r;
      out.from.push(x.from);
      for (const tl of want) { let y = x[tl]; if (!last) y = y.replace(/[.!?…]+$/, "");
        if ((i || p.conj) && /^\p{Lu}\p{Ll}/u.test(y) && !(await isName(env, tl, y))) y = low1(y);
        if (p.conj) y = p.conj[tl === "ru" ? 0 : 1] + " " + y;
        if (!i) y = cap(y);
        const sep = p.sep === "," || p.sep === ";" || p.sep === ":" ? p.sep : p.sep ? " —" : (last ? "" : (P[i + 1] && P[i + 1].conj ? "" : ","));
        out[tl] += (i ? " " : "") + y + (last ? "" : sep) }
    }
    for (const tl of want) out[tl] = fixEnd(out[tl], s);
    return out;
  };
  async function isName(env, tl, y) { const w = (y.match(CYRW) || [""])[0]; const A0 = await an(env, tl, w.toLowerCase()); return A0.some(a => /Name|Geox|Surn/.test(a.tag || "")) || /^(Я)$/.test(w) }

  T.parts = parts; T.edit1 = edit1; T.A = A; T.anchorP = anchorP; T.anchorS = anchorS;
  if (typeof module !== "undefined" && module.exports) module.exports = T; else root.sdTM = T;
})(typeof window !== "undefined" ? window : globalThis);
