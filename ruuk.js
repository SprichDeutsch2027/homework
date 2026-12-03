/* Sprich-Kern, шаг 6б: перевод RU → UK по правилам (без сети и без чужого ИИ). В браузере — window.sdRuUk, в Node — require.
   await sdRuUk.translate("У меня нет времени.", env) → {uk: "У мене немає часу.", unk: [незнакомые слова]}
   env = {load(tl, f) — морфология morph.js (words/data/mo/<ru|uk>/f.json), dload(f) — словарь лемм (words/data/ruuk/f.json), M — sdMorph}
   Как работает: слово → разборы morph.js (ru) → выбор разбора по контексту (управление предлога, согласование прилагательного с существительным)
   → лемма по словарю RU → UK (выравнивание корпусов + Apertium + tr2, tools/ruuk/) → та же форма по-украински (morph.js uk);
   сверху — правила: к + дат. → до + род., о + предл. → про + вин., 2–4 + род. ед. → наз. мн. (два стола → два столи), род украинского существительного
   для прилагательных и прошедшего времени (эта неделя → цей тиждень), в 5 часов → о п'ятій годині, ли → чи, у / в, і / й, з / зі, после предлога — нього, неї;
   устойчивые обороты (потому что → тому що, меня зовут → мене звати). */
(function (root) {
  const K = {};
  const fnv = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0 } return h >>> 0 };
  const hex = (n, w) => n.toString(16).padStart(w, "0");
  const NB = 64, DC = {}, AC = new Map(), IC = new Map();
  const N = s => s.toLowerCase().replace(/ё/g, "е").replace(/[’ʼ‘`´]/g, "'");
  async function dict(l, env) { const b = fnv(l) % NB; if (!DC[b]) DC[b] = Promise.resolve(env.dload("d" + hex(b, 2))).then(x => x || {}); const d = await DC[b]; return Object.prototype.hasOwnProperty.call(d, l) ? d[l] : null }
  async function analyze(w, env) { const k = N(w); if (!AC.has(k)) AC.set(k, env.M.skAnalyze("ru", k, env.load)); return AC.get(k) }
  async function inflect(l, want, env) { const k = l + "|" + want.join(" "); if (!IC.has(k)) IC.set(k, env.M.skInflect("uk", l, want.join(" "), env.load)); return IC.get(k) }
  const ukA = new Map();
  async function ukGender(l, env) { if (!ukA.has(l)) ukA.set(l, env.M.skAnalyze("uk", l, env.load).then(a => { const n = a.find(x => x.pos === "NOUN" && N(x.l) === l); return n ? ["masc", "femn", "neut"].find(g => n.gr.has(g)) || null : null })); return ukA.get(l) }

  // ---------- устойчивые обороты (нижний регистр, ё → е) ----------
  const PHR = Object.entries({
    "потому что": "тому що", "так как": "оскільки", "несмотря на": "незважаючи на", "в течение": "протягом", "до сих пор": "досі", "все равно": "все одно",
    "на самом деле": "насправді", "может быть": "можливо", "как дела": "як справи", "меня зовут": "мене звати", "тебя зовут": "тебе звати", "его зовут": "його звати",
    "ее зовут": "її звати", "вас зовут": "вас звати", "их зовут": "їх звати", "доброе утро": "доброго ранку", "добрый вечер": "добрий вечір", "спокойной ночи": "на добраніч",
    "с днем рождения": "з днем народження", "не за что": "нема за що", "до свидания": "до побачення", "всего хорошего": "всього найкращого", "по-моему": "як на мене",
    "по-русски": "російською", "по-немецки": "німецькою", "по-английски": "англійською", "по-украински": "українською", "по-французски": "французькою", "по-испански": "іспанською",
    "то есть": "тобто", "кроме того": "крім того", "после того как": "після того як", "для того чтобы": "для того щоб", "в том числе": "зокрема", "прежде всего": "насамперед",
    "в общем": "загалом", "в конце концов": "зрештою", "во-первых": "по-перше", "во-вторых": "по-друге", "в-третьих": "по-третє", "который час": "котра година",
    "так что": "тож", "лучше всего": "найкраще", "больше всего": "найбільше", "как раз": "якраз", "как будто": "ніби", "все время": "весь час", "в последнее время": "останнім часом",
    "на следующей неделе": "наступного тижня", "на этой неделе": "цього тижня", "на прошлой неделе": "минулого тижня", "в этом году": "цього року", "в прошлом году": "торік",
    "в следующем году": "наступного року", "каждый день": "щодня", "с удовольствием": "із задоволенням", "к сожалению": "на жаль", "по крайней мере": "принаймні",
    "ни в коем случае": "у жодному разі", "в любом случае": "у будь-якому разі", "в первую очередь": "насамперед", "на всякий случай": "про всяк випадок",
    "еще раз": "ще раз", "сколько стоит": "скільки коштує", "сколько стоят": "скільки коштують", "добро пожаловать": "ласкаво просимо",
    "извините пожалуйста": "вибачте, будь ласка", "будьте добры": "будьте ласкаві", "будь добр": "будь ласкавий", "не так ли": "чи не так", "что-то вроде": "щось на зразок", "то же самое": "те саме", "одно и то же": "одне й те саме", "тот же": "той самий", "та же": "та сама", "те же": "ті самі",
    "прежде чем": "перш ніж", "перед тем как": "перед тим як", "по утрам": "вранці", "по вечерам": "увечері", "по выходным": "на вихідних", "по ошибке": "помилково",
    "половина десятого": "пів на десяту", "во время": "під час", "только что": "щойно", "к счастью": "на щастя", "этим утром": "цього ранку", "этим вечером": "цього вечора",
    "сегодня утром": "сьогодні вранці", "сегодня вечером": "сьогодні ввечері", "вчера вечером": "вчора ввечері", "завтра утром": "завтра вранці", "так же": "так само", "как можно скорее": "якнайшвидше",
    "в основном": "здебільшого", "в итоге": "у підсумку", "по-прежнему": "як і раніше", "в гостях": "у гостях", "в гости": "у гості", "на улице": "на вулиці", "в порядке": "гаразд", "все в порядке": "все гаразд", "сейчас же": "негайно", "все еще": "досі", "дед мороз": "Дід Мороз",
  }).map(([a, b]) => [a.split(" "), b]).sort((x, y) => y[0].length - x[0].length);

  // ---------- предлоги: какие падежи ждут (ru) и замена управления (ru падеж → uk падеж) ----------
  const GOV = { "в": ["loct", "loc2", "accs"], "во": ["loct", "loc2", "accs"], "на": ["loct", "loc2", "accs"], "к": ["datv"], "ко": ["datv"], "о": ["loct", "accs"], "об": ["loct", "accs"], "обо": ["loct"],
    "из": ["gent", "gen2"], "от": ["gent", "gen2"], "до": ["gent"], "для": ["gent"], "без": ["gent", "gen2"], "у": ["gent"], "около": ["gent"], "после": ["gent"], "кроме": ["gent"], "вместо": ["gent"],
    "среди": ["gent"], "вокруг": ["gent"], "против": ["gent"], "из-за": ["gent"], "мимо": ["gent"], "возле": ["gent"], "с": ["ablt", "gent", "gen2"], "со": ["ablt", "gent"], "по": ["datv", "loct", "accs"],
    "за": ["ablt", "accs"], "под": ["ablt", "accs"], "над": ["ablt"], "перед": ["ablt"], "между": ["ablt"], "через": ["accs"], "про": ["accs"], "сквозь": ["accs"], "при": ["loct"], "благодаря": ["datv"],
    "напротив": ["gent"], "внутри": ["gent"], "вдоль": ["gent"], "насчет": ["gent"], "ради": ["gent"], "согласно": ["datv"] };
  const SHIFT = { "к|datv": "gent", "ко|datv": "gent", "о|loct": "accs", "об|loct": "accs", "обо|loct": "accs", "по|datv": "loct", "из-за|gent": "accs", "мимо|gent": "accs", "согласно|datv": "ablt", "насчет|gent": "gent" };
  const PREPOUT = { "согласно": "згідно з", "насчет": "щодо" };
  const CASES = ["nomn", "gent", "gen2", "datv", "accs", "acc2", "ablt", "loct", "loc2", "voct"], CMAP = { gen2: "gent", gen1: "gent", loc2: "loct", loc1: "loct", acc2: "accs" };
  const caseOf = a => { const c = CASES.find(c => a.gr.has(c)); return c ? (CMAP[c] || c) : null };
  const numOf = a => a.gr.has("plur") ? "plur" : a.gr.has("sing") ? "sing" : null;
  const genOf = a => ["masc", "femn", "neut"].find(g => a.gr.has(g)) || null;
  const isNoun = a => a.pos === "NOUN" || (a.pos === "NPRO" && !a.gr.has("Apro"));
  const isAgr = a => a.pos === "ADJF" || a.pos === "PRTF" || (a.pos === "NUMR" && /^(один|два|оба|полтора)$/.test(N(a.l)));
  const agree = (adj, n) => { const c1 = caseOf(adj), c2 = caseOf(n); if (c1 !== c2) return false; const a1 = numOf(adj), a2 = numOf(n); if (a1 && a2 && a1 !== a2) return false;
    if (a2 === "sing" && genOf(adj) && genOf(n) && genOf(adj) !== genOf(n) && !n.gr.has("Ms-f")) return false; return true };
  const ORD = ["", "першій", "другій", "третій", "четвертій", "п'ятій", "шостій", "сьомій", "восьмій", "дев'ятій", "десятій", "одинадцятій", "дванадцятій"];
  const NUMW = { "один": 1, "два": 2, "три": 3, "четыре": 4, "пять": 5, "шесть": 6, "семь": 7, "восемь": 8, "девять": 9, "десять": 10, "одиннадцать": 11, "двенадцать": 12 };
  const VOW = /^[аеиіоуaeiou]/i, VOWE = /[аеєиіїоуюяaeiou]$/i;
  const MODAL = /^(предпочитать|хотеться|захотеться|нравиться|можно|хочется|хочу|хочешь|хочет|хотим|хотите|хотят|хотел|хотела|хотели|могу|можешь|может|можем|можете|могут|хотеть|мочь|захотеть|смочь|нужно|надо|можно|нельзя|должный|быть|начать|начинать|любить|пойти|идти|хотеться|сесть|садиться|давать|дать|пора)$/;
  const FORM = { "должен": "повинен", "должна": "повинна", "должно": "повинно", "должны": "повинні", "рад": "радий", "рада": "рада", "рады": "раді",
    "нужен": "потрібен", "нужна": "потрібна", "нужны": "потрібні", "здравствуйте": "добрий день", "спасибо": "дякую", "пожалуйста": "будь ласка", "извините": "вибачте", "простите": "вибачте",
    "привет": "привіт", "пока": "бувай", "ага": "ага", "ок": "гаразд", "ладно": "гаразд", "давайте": "давайте", "давай": "давай", "хотя": "хоча", "ничего": "нічого", "дома": "вдома", "замужем": "заміжня", "лет": "років", "потом": "потім", "рядом": "поруч", "утром": "вранці", "вечером": "увечері", "днем": "удень", "ночью": "уночі",
    "летом": "влітку", "зимой": "взимку", "весной": "навесні", "осенью": "восени", "больно": "боляче", "цветы": "квіти", "цветов": "квітів", "цветами": "квітами", "цветах": "квітах", "женат": "одружений", "женаты": "одружені" };
  const COMP = { "лучше": "краще", "хуже": "гірше", "больше": "більше", "меньше": "менше", "старше": "старше", "младше": "молодше", "дороже": "дорожче", "дешевле": "дешевше",
    "выше": "вище", "ниже": "нижче", "дальше": "далі", "ближе": "ближче", "раньше": "раніше", "позже": "пізніше", "позднее": "пізніше", "легче": "легше", "проще": "простіше", "чаще": "частіше",
    "реже": "рідше", "тише": "тихіше", "громче": "голосніше", "короче": "коротше", "длиннее": "довше", "моложе": "молодше", "крепче": "міцніше", "уже": "вже", "шире": "ширше", "жарче": "спекотніше",
    "тоньше": "тонше", "толще": "товще", "глубже": "глибше", "слаще": "солодше", "богаче": "багатше", "беднее": "бідніше", "строже": "суворіше", "мягче": "м'якше", "лучший": "кращий", "худший": "гірший" };
  const NAMES = new Set("том мэри джон сами лейла вера роза надежда любовь лев макс ева лена яна бен кен тим ник билл боб джим джек лиза анна мария пауль лукас лилли финн".split(" "));
  const MOTION = /(идти|йти|ехать|езжать|ходить|лететь|летать|бежать|бегать|вести|водить|везти|возить|нести|носить|опаздывать|опоздать|попасть|попадать|вернуться|возвращаться|отправиться|отправляться|переехать|переезжать|поступить|поступать|пригласить|приглашать|звать|спешить|торопиться|прибыть|прибывать|отвезти|отвозить|прилететь|приехать)$/;
  const TIMEW = /^(понедельник|вторник|среда|четверг|пятница|суббота|воскресенье|день|утро|вечер|ночь|время|раз|минута|час|секунда|неделя|момент|выходные|выходной|год|месяц|субботу|праздник)$/;
  const LANG = /^(немецкий|английский|русский|украинский|французский|испанский|итальянский|польский|китайский|японский|турецкий|арабский|португальский|голландский|шведский|чешский|греческий|латинский|иностранный|родной)$/;
  const UV = { "вже": "уже", "все": "усе", "всі": "усі", "всього": "усього", "всіх": "усіх", "всім": "усім", "вдома": "удома", "вчора": "учора", "вранці": "уранці", "ввечері": "увечері", "вночі": "уночі", "весь": "увесь", "вся": "уся" };
  const POSS = { "его": "його", "ее": "її", "их": "їх" };
  const NFORM = { "його": "нього", "її": "неї", "їх": "них", "йому": "ньому", "їй": "ній", "їм": "ним", "ним": "ним", "ними": "ними" };

  function wantOf(a, o) {        // признаки ru → признаки для morph.js uk
    const g = a.gr, w = [];
    const c = o.case || caseOf(a); const nm = o.num || numOf(a);
    if (a.pos === "INFN") return ["INFN"];
    if (a.pos === "GRND") return ["GRND", g.has("past") ? "past" : "pres"];
    if (c && a.pos !== "VERB") w.push(c);
    if (nm) w.push(nm);
    const gen = o.gen || genOf(a);
    if (gen && nm !== "plur" && (a.pos !== "NOUN")) w.push(gen);
    for (const x of ["1per", "2per", "3per", "past", "pres", "futr", "impr", "Supr"]) if (g.has(x) && !(a.pos === "NPRO" && /per$/.test(x))) w.push(x);
    if (g.has("impr") && !g.has("1per") && !g.has("2per")) w.push(g.has("incl") ? "1per" : "2per");
    if (c === "accs" && a.pos === "NOUN") w.push(g.has("anim") ? "anim" : "inan");
    if (c === "accs" && (a.pos === "ADJF" || a.pos === "PRTF" || a.pos === "NUMR")) { const an = o.anim || (g.has("anim") ? "anim" : g.has("inan") ? "inan" : null); if (an) w.push(an) }
    return w;
  }
  async function ukLemmas(a, env) {
    const l = N(a.l); let e = await dict(l, env);
    if (!e && a.part) e = null;
    if (!e) return null;
    if (Array.isArray(e)) return e;
    const grp = { NOUN: "N", ADJF: "A", ADJS: "A", COMP: "A", VERB: "V", INFN: "V", PRTF: "V", PRTS: "V", GRND: "V", ADVB: "D", PRED: "D", NUMR: "M", NPRO: "P" }[a.pos] || "X";
    return e[grp] || e.X || Object.values(e)[0];
  }
  const translitName = w => translit(w.replace(/ь([иеяю])/g, (m, v) => "і" + ({ и: "ї", е: "є", я: "я", ю: "ю" })[v]).replace(/и/g, "і").replace(/И/g, "І").replace(/ий$/, "ій"));
  const translit = w => w.replace(/ы/g, "и").replace(/Ы/g, "И").replace(/э/g, "е").replace(/Э/g, "Е").replace(/ъ/g, "'").replace(/ё/g, "ьо").replace(/Ё/g, "Йо");

  // причастие по-украински: украинский глагол → кандидаты (написати → написаний, купити → куплений, відкрити → відкритий), проверка по словарю VESUM
  const PC = new Map();
  async function ukParticiple(v, env, actv) {
    const k = v + "|" + (actv ? 1 : 0); if (PC.has(k)) return PC.get(k);
    const C = [];
    if (actv) { const p3 = await inflect(v, ["3per", "plur", "pres"], env); if (p3) C.push(p3.replace(/ться$/, "чийся").replace(/ть$/, "чий")) }
    else { const b = v.replace(/с[яь]$/, "");
      let m;
      if ((m = b.match(/^(.*)([ая])ти$/))) C.push(m[1] + m[2] + "ний", m[1] + m[2] + "тий");
      if ((m = b.match(/^(.*)(ну|у|о|ер|и|і)ти$/))) C.push(m[1] + m[2] + "тий");
      if ((m = b.match(/^(.*?)(зд|ст|[дтзсбпвмф])?(и|і)ти$/))) { const alt = { "зд": "ждж", "ст": "щ", "д": "дж", "т": "ч", "з": "ж", "с": "ш", "б": "бл", "п": "пл", "в": "вл", "м": "мл", "ф": "фл" };
        C.push(m[1] + (m[2] ? alt[m[2]] : "") + "ений", m[1] + (m[2] || "") + "ений") }
      if ((m = b.match(/^(.*)нути$/))) C.push(m[1] + "нений", m[1] + "нутий") }
    let res = null;
    for (const c of C) { const A = await env.M.skAnalyze("uk", c, env.load); if (A.some(a => a.pos === "ADJF" && N(a.l) === c && !a.guess)) { res = c; break } }
    PC.set(k, res); return res;
  }
  // окончания прилагательного по правилу (для родственных слов, которых нет в словаре VESUM): твердая (-ий) и мягкая (-ій) группа
  const AE = { h: { masc: { nomn: "ий", gent: "ого", datv: "ому", accs: "ий", ablt: "им", loct: "ому" }, femn: { nomn: "а", gent: "ої", datv: "ій", accs: "у", ablt: "ою", loct: "ій" },
      neut: { nomn: "е", gent: "ого", datv: "ому", accs: "е", ablt: "им", loct: "ому" }, plur: { nomn: "і", gent: "их", datv: "им", accs: "і", ablt: "ими", loct: "их" } },
    s: { masc: { nomn: "ій", gent: "ього", datv: "ьому", accs: "ій", ablt: "ім", loct: "ьому" }, femn: { nomn: "я", gent: "ьої", datv: "ій", accs: "ю", ablt: "ьою", loct: "ій" },
      neut: { nomn: "є", gent: "ього", datv: "ьому", accs: "є", ablt: "ім", loct: "ьому" }, plur: { nomn: "і", gent: "іх", datv: "ім", accs: "і", ablt: "іми", loct: "іх" } } };
  const adjForm = (l, w) => { const t = /ій$/.test(l) ? "s" : "h", st = l.slice(0, -2), c = w.find(g => AE.h.masc[g]) || "nomn";
    const k = w.includes("plur") ? "plur" : w.find(g => /^(masc|femn|neut)$/.test(g)) || "masc"; let e = AE[t][k][c];
    if (c === "accs" && (k === "masc" || k === "plur") && w.includes("anim")) e = AE[t][k].gent; return st + e };
  const toAdv = l => /(ий)$/.test(l) ? l.replace(/ий$/, "о") : /ій$/.test(l) ? l.replace(/ій$/, "ьо") : null;

  K.translate = async function (ru, env) {
    env = Object.assign({ M: root.sdMorph }, env);
    const T = []; const re = /([А-Яа-яЁёІіЇїЄєҐґ]+(?:[-'’ʼ][А-Яа-яЁёІіЇїЄєҐґ]+)*)|(\d+(?:[.,:]\d+)*)|(\s+)|([\s\S])/g; let m;
    while ((m = re.exec(ru))) T.push(m[1] ? { t: m[1], k: "w" } : m[2] ? { t: m[2], k: "n" } : m[3] ? { t: m[3], k: "s" } : { t: m[4], k: "p" });
    const W = T.filter(x => x.k !== "s");
    W.forEach((x, i) => { x.i = i; x.lw = N(x.t); x.cap = x.k === "w" ? (x.t === x.t.toUpperCase() && x.t.length > 1 ? "U" : x.t[0] !== x.t[0].toLowerCase() ? "T" : "") : "" });
    const first = W.findIndex(x => x.k === "w");
    const unk = [];
    // 1. обороты
    for (let i = 0; i < W.length; i++) { if (W[i].k !== "w") continue;
      for (const [ws, out] of PHR) { if (i + ws.length > W.length) continue; let ok = true; for (let j = 0; j < ws.length; j++) if (W[i + j].k !== "w" || W[i + j].lw !== ws[j]) { ok = false; break }
        if (!ok) continue; W[i].out = out; W[i].fixed = 1; for (let j = 1; j < ws.length; j++) { W[i + j].out = ""; W[i + j].fixed = 1; W[i + j].gone = 1 } i += ws.length - 1; break } }
    // 2. разборы
    for (const x of W) if (x.k === "w" && !x.fixed) { const A = await analyze(x.t, env); const seen = new Set(); x.A = A.filter(a => { const k = a.l + "|" + a.tag; if (seen.has(k)) return false; seen.add(k); return true });
      if (x.A.some(a => !/Infr|Arch|Erro|Dist|Slng/.test(a.tag))) x.A = x.A.filter(a => !/Infr|Arch|Erro|Dist|Slng/.test(a.tag)) }
    // 3. выбор разбора: управление предлога, согласование, числительные
    const want = new Array(W.length).fill(null).map(() => ({}));
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (!x.A || !x.A.length) continue;
      const prep = x.A.some(a => a.pos === "PREP") && GOV[x.lw];
      if (prep) { x.pick = x.A.find(a => a.pos === "PREP"); x.prep = x.lw;
        for (let j = i + 1; j < W.length && j <= i + 4; j++) { const y = W[j]; if (y.k === "n") continue; if (!y.A) break; const ok = y.A.filter(a => GOV[x.lw].includes(caseOf(a)) || a.pos === "ADVB" && j === i + 1);
          if (!ok.length) break; y.gov = x.lw; y.A = ok.concat(y.A.filter(a => !ok.includes(a)).map(a => Object.assign({}, a, { bad: 1 }))); if (ok.some(isNoun) && !ok.some(isAgr)) break } } }
    // управление по-украински: к + дат. → до + род., о + предл. → про + вин., по + дат. → по + місц.
    const applyShift = () => { for (let j = 0; j < W.length; j++) { const y = W[j]; if (!y.gov || !y.pick) continue; const c = caseOf(y.pick), t = SHIFT[y.gov + "|" + c]; if (t && !want[j].case) want[j].case = t } };
    // существительное → согласованные слова перед ним
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (!x.A || x.pick) continue;
      const nouns = x.A.filter(a => isNoun(a) && !a.bad); if (!nouns.length) continue;
      const nx = W[i + 1]; if (nx && nx.A && x.A.some(a => isAgr(a) && nx.A.some(b => isNoun(b) && agree(a, b)))) continue;     // «новых ложек»: прилагательное, а не «новое»
      // есть ли согласованные слова слева
      let j = i - 1; const left = []; while (j >= 0 && W[j].A && !W[j].pick && W[j].A.some(a => isAgr(a) && !a.bad)) { left.unshift(W[j]); j-- }
      let best = null, bs = -1;
      for (const n of nouns) { let s = (n.z || 0) / 10 + (x.A.indexOf(n) === 0 ? .02 : 0) + (!x.gov && caseOf(n) === "nomn" ? .08 : 0); for (const y of left) if (y.A.some(a => isAgr(a) && agree(a, n))) s += 1; if (s > bs) { bs = s; best = n } }
      if (!left.length && x.A.some(a => !isNoun(a) && !a.bad && a.pos !== "ADJS" && a.pos !== "PRTS" && ((a.z || 0) > (best.z || 0) + .4 || N(a.l) === "быть" && (a.z || 0) >= (best.z || 0)))) continue;     // частое другое слово (что, это, так, были…)
      if ((caseOf(best) === "nomn" || caseOf(best) === "gent" && best.gr.has("anim")) && !x.gov && !W.slice(Math.max(0, i - 3), i).some(y => y.lw === "не" || y.lw === "нет")) { const pv = W[i - 1 - left.length]; const ac = x.A.find(a => a.l === best.l && caseOf(a) === "accs" && numOf(a) === numOf(best));
        if (ac && pv && pv.A && pv.A.length && /^(VERB|INFN)$/.test(pv.A[0].pos) && pv.A[0].gr.has("tran") && N(pv.A[0].l) !== "быть") { best = ac; for (const y of left) { const a2 = y.A.find(a => isAgr(a) && agree(a, best)); if (a2) y.A = [a2].concat(y.A) } } }
      if (!left.length && !x.gov && !["nomn", "accs"].includes(caseOf(best)) && x.A.some(a => a.pos === "ADJF" && (a.z || 0) >= (best.z || 0) - .3)) continue;   // «Ресторан дорогой»
      x.pick = best; for (const y of left) { const a = y.A.find(a => isAgr(a) && agree(a, best)); if (a) { y.pick = a; y.head = i } } }
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (x.k !== "w" || x.cap !== "T" || x.fixed) continue;
      if (NAMES.has(x.lw)) { x.name = 1; x.pick = (x.A || []).find(isNoun) || (x.A || [])[0]; continue }
      if (!x.A || !x.A.length || i === first || x.pick && x.pick.pos === "PREP") continue;
      const pr = x.A.find(a => a.gr.has("Geox")); if (pr) { x.pick = pr; continue }
      const nm = x.A.find(a => a.gr.has("Name") || a.gr.has("Surn") || a.gr.has("Patr"));
      if (nm || x.A.every(a => a.guess)) { x.name = 1; x.pick = nm || x.A.find(isNoun) || x.A[0] } }
    { const x = W[first]; if (x && x.A && x.cap === "T") { const nm = x.A.find(a => a.gr.has("Name") || a.gr.has("Surn")), cm = x.A.find(a => !a.gr.has("Name") && !a.gr.has("Surn") && !a.gr.has("Patr"));
      if (nm && (!cm || (nm.z || 0) >= (cm.z || 0) && cm.pos === "NOUN")) { x.name = 1; x.pick = nm } } }
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (!x.A || x.pick) continue; const A = x.A.filter(a => !a.bad); const C = A.length ? A : x.A;
      // местоимённое «это / его / все» без существительного справа — не прилагательное
      let p = C[0];
      if (p && p.pos === "NOUN") { const o = C.find(a => a.pos !== "NOUN" && ((a.z || 0) > (p.z || 0) + .4 || N(a.l) === "быть")); if (o) p = o }      // были ≠ быль
      if (p && p.pos === "VERB" && p.gr.has("2per") && p.gr.has("plur") && !p.gr.has("impr")) { const im = C.find(a => a.gr.has("impr"));
        if (im && !W.some(y => y.lw === "вы") && (i === first || /!/.test(ru) || W.some(y => y.lw === "пожалуйста"))) p = im }
      if (p && (p.gr.has("Apro") || p.pos === "ADJF" && p.gr.has("Fixd")) && C.some(a => /^(NPRO|PRCL|ADVB|CONJ|PRED)$/.test(a.pos))) p = C.find(a => /^(NPRO|PRCL|ADVB|CONJ|PRED)$/.test(a.pos));
      if (p && (p.pos === "ADJS" || p.pos === "ADJF") && C.some(a => a.pos === "ADVB") && !(W[i + 1] && W[i + 1].A && W[i + 1].A.some(isNoun))) { if (p.pos === "ADJS" || p.gr.has("neut")) p = C.find(a => a.pos === "ADVB") }
      if (p && p.pos === "ADJF" && C.some(a => a.pos === "ADJF" && caseOf(a) === "ablt")) { const prev = W[i - 1]; if (prev && prev.pick && /^(быть|стать|становиться|казаться|являться|оказаться|остаться|оставаться)$/.test(N(prev.pick.l))) p = C.find(a => a.pos === "ADJF" && caseOf(a) === "ablt") }
      if (p && p.pos === "ADJF" && !x.gov && caseOf(p) !== "nomn" && caseOf(p) !== "ablt" && C.some(a => a.pos === "ADJF" && caseOf(a) === "nomn") && !(W[i + 1] && W[i + 1].A && W[i + 1].A.some(isNoun))) p = C.find(a => a.pos === "ADJF" && caseOf(a) === "nomn");
      if (x.lw === "есть") { const near = W.slice(Math.max(0, i - 3), i + 4).filter(y => y !== x && y.k === "w" && y.lw !== "не");
        p = near.some(y => MODAL.test(y.pick ? N(y.pick.l) : y.lw) || MODAL.test(y.lw)) ? C.find(a => a.pos === "INFN") || p : C.find(a => a.pos === "VERB") || p }
      if (x.lw === "все" && p && (p.gr.has("neut") || p.pos === "PRCL")) { const nx = W[i + 1]; if (nx && nx.A && nx.A.some(a => /^(VERB)$/.test(a.pos) && a.gr.has("plur")) && !nx.A.some(a => a.pos === "VERB" && a.gr.has("sing") && !a.gr.has("impr"))) p = C.find(a => a.gr.has("plur") && caseOf(a) === "nomn") || p }
      if (x.lw === "это" && i === first) { const nx = W[i + 1], n2 = W[i + 2]; if (nx && nx.A && nx.A.some(isNoun) && (!n2 || n2.k === "p")) p = C.find(a => a.pos === "NPRO" || a.pos === "PRCL") || p }
      x.pick = p }
    { const x = W[first]; if (x && x.lw === "это" && x.head != null) { const h = W[x.head], n2 = W[x.head + 1]; if (x.head === first + 1 && (!n2 || n2.k === "p" && /[.!?]/.test(n2.t))) { x.head = null; x.pick = x.A.find(a => a.pos === "NPRO" || a.pos === "PRCL") || x.pick } } }
    applyShift();
    // многие зрители → багато глядачів
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (!x.pick || N(x.pick.l) !== "многий" || x.head == null || !["nomn", "accs"].includes(caseOf(x.pick))) continue;
      x.out = "багато"; x.fixed = 1; want[x.head].case = "gent"; want[x.head].num = "plur"; for (let j = i + 1; j < x.head; j++) if (W[j].head === x.head) { want[j].case = "gent"; want[j].num = "plur" } }
    // несклоняемые (кофе, кино, метро): падеж по соседу — после существительного род. п., после глагола вин. п.
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (!x.pick || x.pick.pos !== "NOUN" || !x.pick.gr.has("Fixd") || x.gov || want[i].case) continue; const pv = W[i - 1];
      if (pv && pv.pick && pv.pick.pos === "NOUN") want[i].case = "gent"; else if (pv && pv.pick && /^(VERB|INFN)$/.test(pv.pick.pos) && N(pv.pick.l) !== "быть") want[i].case = "accs" }
    // «учить немецкий» (язык опущен): прилагательное-язык без существительного → женский род (мова)
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (!x.pick || x.pick.pos !== "ADJF" || x.head != null || !LANG.test(N(x.pick.l)) || numOf(x.pick) === "plur") continue;
      const nx = W[i + 1]; if (nx && nx.A && nx.A.some(isNoun)) continue; want[i].gen = "femn";
      const pv = W[i - 1]; if (!x.gov && pv && pv.pick && /^(VERB|INFN)$/.test(pv.pick.pos) && !/^(быть|стать|являться)$/.test(N(pv.pick.l))) want[i].case = "accs";
      if (caseOf(x.pick) === "accs" || want[i].case === "accs") want[i].anim = "inan" }
    // 4. род украинского существительного, числительные 2–4, «в N часов»
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (!x.pick || !isNoun(x.pick) || x.pick.pos !== "NOUN") continue;
      x.uk = await ukLemmas(x.pick, env); if (!x.uk) continue; x.ukGen = await ukGender(x.uk[0], env) }
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (x.head == null) continue; const h = W[x.head]; if (h.ukGen && numOf(h.pick) !== "plur") want[i].gen = h.ukGen;
      if (h.pick) want[i].anim = h.pick.gr.has("anim") ? "anim" : "inan" }
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (!x.pick || x.pick.pos !== "NOUN" || !x.pick.gr.has("Pltm") || !x.uk || /[иі]$/.test(x.uk[0])) continue; want[i].num = "sing";
      for (let j = 0; j < W.length; j++) if (W[j].head === i) { want[j].num = "sing"; want[j].gen = x.ukGen } }
    // 2–4 + род. ед. → наз. мн.
    for (let i = 0; i < W.length; i++) { const x = W[i];
      const v = x.k === "n" ? (/^\d+$/.test(x.t) ? +x.t : null) : x.pick && x.pick.pos === "NUMR" ? NUMW[N(x.pick.l)] : null; if (v == null) continue;
      const d = v % 10, t = v % 100; if (!(d >= 2 && d <= 4 && !(t >= 12 && t <= 14))) continue;
      if (x.pick && !["nomn", "accs"].includes(caseOf(x.pick))) continue;
      for (let j = i + 1; j < W.length && j <= i + 3; j++) { const y = W[j]; if (!y.pick) break; const c = caseOf(y.pick);
        if (c === "gent" && (isNoun(y.pick) || isAgr(y.pick))) { want[j].case = "nomn"; want[j].num = "plur"; if (isNoun(y.pick)) { if (x.k === "w") want[i].gen2 = y.ukGen; break } } else break } }
    // прошедшее время и краткие формы: род подлежащего по-украински
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (!x.pick || x.pick.pos !== "NOUN" || caseOf(x.pick) !== "nomn" || numOf(x.pick) !== "sing" || !x.ukGen) continue;
      const rg = genOf(x.pick); if (!rg || rg === x.ukGen) continue;
      for (let j = Math.max(0, i - 4); j < W.length && j <= i + 5; j++) { const y = W[j]; if (y.k === "p" && /[.!?;]/.test(y.t)) break; if (j === i || !y.pick) continue;
        if ((y.pick.pos === "VERB" && y.pick.gr.has("past") || y.pick.pos === "ADJS" || y.pick.pos === "PRTS" || (y.pick.pos === "ADJF" || y.pick.pos === "PRTF") && y.head == null) && genOf(y.pick) === rg && numOf(y.pick) !== "plur") want[j].gen = x.ukGen } }
    // который → який: род украинского существительного, к которому относится (о человеке, которому → про людину, якій)
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (!x.pick || N(x.pick.l) !== "который" || numOf(x.pick) === "plur") continue;
      let j = i - 1; while (j >= 0 && W[j].k === "p") j--; if (j >= 0 && W[j].isPrep === undefined && W[j].pick && W[j].pick.pos === "PREP") j--;
      for (let k = j; k >= 0 && k >= j - 3; k--) { const h = W[k]; if (h.pick && h.pick.pos === "NOUN") { if (h.ukGen && genOf(h.pick) === genOf(x.pick) && h.ukGen !== genOf(x.pick)) want[i].gen = h.ukGen; break } } }
    // сравнение: старше меня → старший за мене; чем → ніж
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (!x.pick || x.pick.pos !== "COMP") continue; const y = W[i + 1];
      if (y && y.pick && (isNoun(y.pick)) && caseOf(y.pick) === "gent") { want[i + 1].case = "accs"; y.pre = "за" }
      for (let j = i + 1; j < W.length && j <= i + 4; j++) if (W[j].lw === "чем") { W[j].out = "ніж"; W[j].fixed = 1; break } }
    // 5. перевод слов
    for (let i = 0; i < W.length; i++) { const x = W[i]; if (x.k !== "w" || x.fixed) continue;
      let a = x.pick; const lw = x.lw;
      { const m = lw.match(/^по-([а-я]+)(ски|цки)$/); if (m) { const e = await dict(m[1] + (m[2] === "ски" ? "ский" : "цкий"), env); const u = e && (Array.isArray(e) ? e[0] : Object.values(e)[0][0]);
        if (u && /ький$/.test(u)) { x.out = u.replace(/ький$/, "ькою"); continue } } }
      if (lw === "о" && W[i + 1] && W[i + 1].k === "p" && /[,!]/.test(W[i + 1].t)) { x.out = "о"; continue }
      if (lw === "то" && W[i - 1] && W[i - 1].k === "p" && W[i - 1].t === "," && W.some(y => y.lw === "если")) { x.out = "то"; continue }
      if (/-/.test(x.t) && (!a || a.guess || a.part)) { const ps = await Promise.all(x.t.split("-").map(p => K.translate(p, env))); x.out = ps.map(r => r.uk).join("-"); continue }
      if (FORM[lw] && !(lw === "пока" && W[i + 1] && W[i + 1].k === "w") && !(lw === "дома" && W[i - 1] && (W[i - 1].isPrep || W[i - 1].k === "n" || W[i - 1].pick && (W[i - 1].pick.pos === "NUMR" || W[i - 1].pick.pos === "ADJF" && W[i - 1].head === i)))) { x.out = FORM[lw]; continue }
      if (!a) { x.out = translit(x.t); if (!(x.cap === "T" && i !== first)) { unk.push(x.t); x.unk = 1 } continue }
      if (x.name) { x.out = translitName(x.t); continue }
      if (a.pos === "PREP" && x.prep) { x.out = PREPOUT[x.prep] || ((await ukLemmas(a, env)) || [lw])[0]; x.isPrep = 1;
        // в N часов → о N-й годині
        const n1 = W[i + 1], n2 = W[i + 2];
        if ((lw === "в" || lw === "во") && n1 && n2 && n2.k === "w" && /^час(а|ов)?$/.test(n2.lw)) { const v = n1.k === "n" ? +n1.t : n1.k === "w" ? NUMW[n1.lw] : null;
          if (v && v <= 24) { x.out = "о"; n1.out = n1.k === "n" ? n1.t + "-й" : ORD[v] || n1.t; n1.fixed = 1; n2.out = "годині"; n2.fixed = 1; i += 2; continue } }
        if ((lw === "в" || lw === "во") && n1 && n1.k === "n" && /:/.test(n1.t)) x.out = "о";
        if (lw === "на" && n1 && n1.pick && n1.pick.pos === "ADJF" && LANG.test(N(n1.pick.l)) && caseOf(n1.pick) === "loct") { const e = await dict(N(n1.pick.l), env); const u = e && (Array.isArray(e) ? e[0] : Object.values(e)[0][0]);
          if (u && /ий$/.test(u)) { x.out = ""; x.gone = 1; n1.out = u.replace(/ий$/, "ою"); n1.fixed = 1; if (n2 && /^язык/.test(n2.lw)) { n2.out = "мовою"; n2.fixed = 1; i += 2 } else i += 1; continue } }
        if ((lw === "в" || lw === "во") && W.some(y => y.pick && /^(VERB|INFN)$/.test(y.pick.pos) && MOTION.test(N(y.pick.l)))) { let h = null, js = [];
          for (let j = i + 1; j < W.length && j <= i + 4; j++) { const y = W[j]; if (!y.pick) break; js.push(j); if (isNoun(y.pick)) { h = y; break } }
          if (h && caseOf(h.pick) === "accs" && h.pick.pos === "NOUN" && h.pick.gr.has("inan") && !TIMEW.test(N(h.pick.l))) { x.out = "до"; for (const j of js) want[j].case = "gent"; continue } }
        if (lw === "у") { let h = null; for (let j = i + 1; j < W.length && j <= i + 4; j++) if (W[j].pick && isNoun(W[j].pick)) { h = W[j]; break }
          if (h && h.pick.pos === "NOUN" && h.pick.gr.has("inan") && !h.name && !W.some(y => /^(нет|есть|был|была|было|были|будет)$/.test(y.lw))) x.out = "біля" }
        if (lw === "в" && W[i + 1] && W[i + 1].k === "w" && W[i + 1].lw === "час") { x.out = "о"; W[i + 1].out = "першій"; W[i + 1].fixed = 1; W[i + 1].extra = " годині" }
        continue }
      if (lw === "нет" && !a.gr.has("Fixd")) { const nx = W[i + 1], pv = W[i - 1]; const clauseStart = !pv || pv.k === "p" && /[,.!?;:—–-]/.test(pv.t) || pv.lw === "а" || pv.lw === "но";
        x.out = clauseStart && !(nx && nx.k === "w") ? "ні" : "немає"; continue }
      if (POSS[lw] && a.gr.has("Fixd")) { x.out = POSS[lw]; continue }
      if (lw === "ли") { // ли → чи в начало
        let j = i - 1; while (j > 0 && W[j - 1].k === "w" && W[j - 1].lw === "не") j--;
        if (j >= 0 && W[j].k === "w") { x.out = ""; x.gone = 1; W[j].pre = "чи" } else x.out = "чи"; continue }
      if (lw === "или" && /\?\s*$/.test(ru)) { x.out = "чи"; continue }
      if (lw === "же" || lw === "ж") { x.particle = "ж"; x.out = "ж"; continue }
      if (lw === "бы" || lw === "б") { x.particle = "б"; x.out = "б"; continue }
      let L = (x.uk || await ukLemmas(a, env));
      const al = N(a.l);
      if (al === "говорить" || al === "сказать" && false) { const nx = W[i + 1], pv = W[i - 1];
        if (nx && (nx.lw && /^по-/.test(nx.lw) || nx.lw === "на" && W[i + 2] && LANG.test(N((W[i + 2].pick || {}).l || "")))) L = ["розмовляти"];
        else if (pv && pv.k === "p" && /[—–«»"“”-]/.test(pv.t) || nx && nx.k === "p" && nx.t === "," && W[i + 2] && W[i + 2].lw === "что" || nx && nx.lw === "что") L = ["казати"] }
      if ((al === "стоить" || al === "стоять") && /^(стоит|стоило|стоят)$/.test(lw)) { const nx = W[i + 1];
        const nn = nx && nx.lw === "бы" ? W[i + 2] : nx;
        if (nn && nn.A && nn.A.some(b => b.pos === "INFN")) { x.out = lw === "стоило" ? "варто було" : "варто"; continue }
        if (W.some(y => /^(сколько|ничего|дорого|дешево|евро|цент|центов|рубль|рублей|гривна|гривен|долларов|доллар|денег)$/.test(y.lw) || y.k === "n")) L = ["коштувати"] }
      if (lw === "назад" && W[i - 1] && W[i - 1].pick && W[i - 1].pick.pos === "NOUN") { x.out = "тому"; continue }
      if (!L && !x.name) for (const b of x.A || []) { if (b === a) continue; const L2 = await ukLemmas(b, env); if (L2) { L = L2; x.pick = b; break } }
      if (!L) { const prop = a.gr.has("Name") || a.gr.has("Surn") || a.gr.has("Geox") || a.gr.has("Patr") || x.cap === "T" && i !== first;
        x.out = translit(x.t); if (!prop) { unk.push(x.t); x.unk = 1 } continue }
      if (x.pick !== a) { a = x.pick }
      const w = wantOf(a, want[i]);
      if (want[i].gen2 && /^(два|оба)$/.test(N(a.l))) { if (want[i].gen2 === "femn") w.push("femn") }
      let out = null;
      for (const l of L) { if (/ /.test(l)) { out = l; break }
        if (["ADVB", "PRED", "CONJ", "PRCL", "INTJ", "PREP"].includes(a.pos)) { out = l; break }
        if (a.pos === "COMP") { out = COMP[lw] || (/(ший|щий)$/.test(l) ? l.replace(/ший$/, "ше").replace(/щий$/, "ще") : /е[ей]$/.test(lw) && /[иі]й$/.test(l) ? l.replace(/[иі]й$/, "іше") : null); if (out) break; continue }
        if (w.includes("loct") && a.pos === "NOUN") { const all = await env.M.skInflect("uk", l, w.join(" "), env.load, true); if (all && all.length) { out = all.find(f => /[іїи]$/.test(f) && !/(ові|еві|єві)$/.test(f)) || all[0]; break } }
        if (a.pos === "ADJS" && a.gr.has("neut") && a.gr.has("sing")) { out = toAdv(l); if (out) break }
        if (a.pos === "PRTF" || a.pos === "PRTS") { const pt = await ukParticiple(l, env, a.gr.has("actv")); if (!pt) continue;
          if (a.pos === "PRTS" && a.gr.has("neut") && a.gr.has("sing")) { out = pt.replace(/ий$/, "о"); break }
          const w2 = w.filter(g => !/per$|past|pres|futr/.test(g)); if (a.pos === "PRTS") w2.unshift("nomn");
          out = await inflect(pt, w2, env) || pt; break }
        if (w.includes("loct") && /^(ADJF|PRTF|NUMR)$/.test(a.pos) && !w.includes("plur")) { const all = await env.M.skInflect("uk", l, w.join(" "), env.load, true); if (all && all.length) { out = all.find(f => /ому$/.test(f)) || all[0]; break } }
        if (w.includes("nomn") && w.includes("plur") && a.pos === "NOUN") { const all = await env.M.skInflect("uk", l, w.join(" "), env.load, true); if (all && all.length > 1) { const gs = await env.M.skInflect("uk", l, "gent sing", env.load, true) || []; out = all.find(f => !gs.includes(f)) || all[0]; break } }
        out = await inflect(l, w, env);
        if (!out && w.includes("anim")) out = await inflect(l, w.filter(g => g !== "anim"), env);
        if (!out) out = await inflect(l, w.filter(g => !/^(masc|femn|neut|anim|inan)$/.test(g)), env);
        if (!out && w.includes("sing")) out = await inflect(l, w.filter(g => !/^(masc|femn|neut|anim|inan)$/.test(g)).map(g => g === "sing" ? "plur" : g), env);
        if (!out && /(ий|ій)$/.test(l) && /^(ADJF|PRTF)$/.test(a.pos)) out = adjForm(l, w);
        if (!out && a.pos === "ADJS") out = await inflect(l, ["nomn"].concat(w.filter(g => /^(sing|plur|masc|femn|neut)$/.test(g))), env);
        if (out) break }
      if (!out) { if (a.pos === "PRTF" || a.pos === "PRTS") { out = translit(x.t); unk.push(x.t); x.unk = 1 } else out = L[0] }
      if (/^(два|обидва)$/.test(out) && (want[i].gen2 === "femn" || genOf(a) === "femn" && !want[i].gen2)) out = out.replace(/два$/, "дві");
      x.out = out; if (x.prevPrep) {} }
    // 6. после предлога: нього, неї; благозвучие у / в, і / й, з / зі; ж / же, б / би
    const OW = W.filter(x => !x.gone && x.out !== "");
    for (let k = 0; k < OW.length; k++) { const x = OW[k], pv = OW[k - 1], nx = OW[k + 1];
      if (pv && pv.isPrep && NFORM[x.out]) x.out = NFORM[x.out] }
    const lastCh = x => (x.pre ? x.pre + " " : "") + (x.out || "");
    for (let k = 0; k < OW.length; k++) { const x = OW[k], pv = OW[k - 1], nx = OW[k + 1]; const pvw = pv && pv.k === "w" ? pv.out : "", nxw = nx && nx.k === "w" ? (nx.pre || nx.out) : "";
      if (x.isPrep && (x.out === "в" || x.out === "у")) {
        if (!nxw) continue;
        const nV = VOW.test(nxw), pV = pvw && VOWE.test(pvw), start = !pvw;
        x.out = start ? (nV ? "в" : "у") : !pV ? "у" : nV ? "в" : (!/^(в|ф|льв|св|тв|хв|зв)/i.test(nxw) ? "в" : "у") }
      if (x.lw === "и" && x.out === "і" && pvw && nxw && VOWE.test(pvw) && VOW.test(nxw)) x.out = "й";
      if (x.isPrep && x.out === "з" && nxw && (/^[зсшщжчц][^аеєиіїоуюя]/i.test(nxw) || /^мн/i.test(nxw))) x.out = "зі";
      else if (x.isPrep && x.out === "з" && nxw && /^[зсцчшщж][аеєиіїоуюя]/i.test(nxw)) x.out = "із";
      if (x.k === "w" && !x.isPrep && x.out) { const lo = x.out.toLowerCase(), u = UV[lo]; if (u && pvw && !VOWE.test(pvw) && !/[.!?]/.test((OW[k - 1] || {}).t || "")) x.out = x.out[0] === x.out[0].toUpperCase() ? u[0].toUpperCase() + u.slice(1) : u }
      if (x.particle === "ж") x.out = pvw && !VOWE.test(pvw) ? "же" : "ж";
      if (x.particle === "б") x.out = pvw && !VOWE.test(pvw) ? "би" : "б" }
    // 7. сборка: регистр, пробелы
    const cap = s => s ? s[0].toUpperCase() + s.slice(1) : s;
    let firstOut = true, out = "";
    for (const t of T) {
      if (t.k === "s") { out += t.t; continue }
      const x = t; if (x.gone || x.out === "") { out = out.replace(/[ \t]+$/, ""); continue }
      let s = (x.pre ? x.pre + " " : "") + (x.out != null ? x.out : x.t) + (x.extra || "");
      if (x.k === "w") { if (x.cap === "U") s = s.toUpperCase(); else if (x.cap === "T" && !(x === W[first] && x.pre)) s = x === W[first] ? s : cap(s);
        if (firstOut) { s = (W[first] && W[first].cap) ? cap(s) : s; firstOut = false } }
      else if (x.k === "n") firstOut = false;
      out += s }
    out = out.replace(/ +([,.!?;:])/g, "$1").replace(/  +/g, " ");
    return { uk: out, unk };
  };
  K.clear = () => { AC.clear(); IC.clear(); ukA.clear() };
  if (typeof module !== "undefined" && module.exports) module.exports = K; else root.sdRuUk = K;
})(typeof window !== "undefined" ? window : globalThis);
