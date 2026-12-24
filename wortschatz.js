/* 🎄 «Мій запас слів» (23.12.2026, решение преподавателя: «шкала активного и пассивного запаса, проверка словарного запаса уровня — тщательно и интересно»).
   Две проверки: «розумію» — слово в снежном шаре и 4 перевода; «кажу» — перевод и предложение, слово вписывается по первой букве.
   Уровни подбираются сами: 10 слов уровня + 1 несуществующее («крижане»), по ответам — уровень выше или ниже, пока не видны обе границы.
   Оценка: доля известных слов на каждом уровне × сколько слов в уровне. Угадывание вычитается (неверный выбор = −1/3), мало слов — тянем к гладкой кривой (модель ниже).
   Банк слов — tools/wortschatz/*.txt → words/data/wortschatz. Результат — localStorage sd_voc_<de|en>; вошедшему — облако lx_voc_<язык> (KEY_OK пускает lx_*). */
(function (root) {
  "use strict";
  const LV = ["A1", "A2", "B1", "B2", "C1", "C2"];
  /* сколько слов в уровне. Опора: A1 — 650 слов списка Goethe (половина — активно); B1 2–3 тыс., B2 4 тыс., C1 5–6 тыс., C2 7–9 тыс. — таблица на сайте П. Нейшна */
  const SIZE = [650, 650, 1200, 1500, 2000, 3000], CUM = SIZE.map((_, i) => SIZE.slice(0, i + 1).reduce((a, b) => a + b, 0)), ACT = .5;
  const sig = x => 1 / (1 + Math.exp(-x)), clamp = (x, a, b) => Math.max(a, Math.min(b, x));
  /* d — массив по уровням {k, w, n} или null (не проверяли); g — сколько неверных ответов снимают один верный (0 — без поправки) */
  function est(d, g) {
    const C = d.map(o => o && o.n ? { n: o.n, k: clamp(o.k - (g ? o.w / g : 0), 0, o.n) } : null); if (!C.some(Boolean)) return null;
    let best = [-1e9, 0, 1.6];
    for (let s = 1; s <= 2.6; s += .4) for (let th = -3; th <= 8; th += .05) {
      let L = -((th - 2.5) ** 2) / 60 - ((s - 1.7) ** 2) / 2;
      C.forEach((o, b) => { if (o) { const p = clamp(sig(s * (th - b)), .004, .996); L += o.k * Math.log(p) + (o.n - o.k) * Math.log(1 - p) } });
      if (L > best[0]) best = [L, th, s] }
    const W = 3, p = [], v = [];
    LV.forEach((_, b) => { const m = clamp(sig(best[2] * (best[1] - b)), .002, .995), o = C[b], n = o ? o.n + W : W, q = o ? (o.k + W * m) / n : m; p.push(q); v.push(o ? Math.max(q * (1 - q), .02) / n : Math.max(q * (1 - q), .002) / 8) });
    for (let b = 1; b < 6; b++) if (p[b] > p[b - 1]) { const a = (p[b] + p[b - 1]) / 2; p[b] = p[b - 1] = a }       // выше уровень — не больше доля
    const N = p.reduce((a, q, b) => a + q * SIZE[b], 0), sd = Math.sqrt(v.reduce((a, x, b) => a + x * SIZE[b] ** 2, 0));
    return { p, v, n: Math.round(N), pm: Math.round(1.6 * sd) };
  }
  /* уровень: взят, если слов не меньше 85 % его порога; to — следующий, part — сколько пройдено до него */
  function lvl(n, act) { const k = act ? ACT : 1; let i = -1; CUM.forEach((c, b) => { if (n >= .85 * c * k) i = b });
    const lo = i < 0 ? 0 : CUM[i] * k, hi = i < 5 ? CUM[i + 1] * k : CUM[5] * k; return { i, to: Math.min(5, i + 1), need: i < 5 ? Math.max(0, Math.round(.85 * hi - n)) : 0, part: i < 5 ? clamp((n - .85 * lo) / (.85 * hi - .85 * lo), 0, 1) : 1 } }
  /* какой уровень проверять дальше: пока снизу не «знаю почти всё», сверху — «почти ничего» */
  function next(T, up, dn, max) { const I = LV.map((_, i) => i).filter(i => T[i]); if (I.length >= max) return -1; const lo = I[0], hi = I[I.length - 1];
    if (T[lo] && T[lo].p < up && lo > 0) return lo - 1; if (T[hi].p > dn && hi < 5) return hi + 1; return -1 }
  const API = { LV, SIZE, CUM, ACT, est, lvl, next };
  if (typeof module !== "undefined" && module.exports) { module.exports = API; return }
  root.WS = API;

  document.addEventListener("DOMContentLoaded", () => {
    const LS = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v) } catch (e) { return null } }, jp = (s, d) => { try { const v = JSON.parse(s); return v == null ? d : v } catch (e) { return d } };
    const L1 = () => (window.siteLang ? window.siteLang() : LS("wr_ui_l")) === "ru" ? "ru" : "uk", Q = new URLSearchParams(location.search), $ = id => document.getElementById(id);
    const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches, num = n => String(n).replace(/\B(?=(\d{3})+$)/g, "\u202f"), rnd = n => n < 100 ? Math.round(n / 5) * 5 : Math.round(n / 10) * 10;
    const pl = (n, a, b, c) => { const m = n % 100, k = n % 10; return m > 10 && m < 20 ? c : k === 1 ? a : k > 1 && k < 5 ? b : c };
    const T = {
      uk: { h: "🎄 Мій запас слів", sub: "Скільки слів ти впізнаєш і скільки кажеш без підказки. Лампочки на ялинці — слова, які розумієш, кульки — слова, які можеш сказати.",
        de: "Німецька", en: "Англійська", pas: "Розумію", act: "Кажу", w: ["слово", "слова", "слів"], pm: "± ", empty: "Ялинка ще темна", emptyT: "Пройди перевірку — і побачиш, скільки гілок уже світиться.",
        find: "Знайти мій рівень", again: "Перевірити ще раз", findS: "7–10 хвилин · рівень підбирається сам", vP: l => `Твої слова: ${l}`, vA: l => `у мовленні: ${l}`, vA0: "у мовленні: ще до A1", vP0: "Твої слова: ще до A1",
        needP: (n, l) => `До ${l} на розуміння — ще близько <b>${n}</b>`, needA: (n, l) => `До ${l} у мовленні — ще близько <b>${n}</b>`, days: (n, d) => ` (${n} на день — ${d} ${pl(d, "день", "дні", "днів")})`, top: "Вище вже лише мова дорослих носіїв.",
        noAct: "Частину «Кажу» ще не пройдено.", doAct: "Пройти «Кажу» · 4 хв", chk: "Перевірити один рівень", chkS: "15 слів на розуміння і 8 на мовлення, близько 3 хвилин", tier: l => `Рівень ${l}`, tP: "розумієш", tA: "кажеш", tN: "ще не перевіряли — оцінка за сусідніми рівнями", tG: l => `Перевірити ${l}`, near: "Слова цього рівня",
        plus: (p, a) => `З «Слова-спринт» після перевірки: <b>+${p}</b> розумію, <b>+${a}</b> кажу. Перевір ще раз — і вони засвітяться.`, hist: "Мої перевірки", full: "уся ялинка", what: "Що означають ці числа",
        whatT: `<p><b>Розумію (пасивний запас)</b> — слова, які ти впізнаєш у тексті чи на слух. <b>Кажу (активний)</b> — слова, які можеш згадати й написати без підказки. Другий завжди менший, це нормально.</p><p>Слова для перевірки вибрано випадково з кожного рівня, тож частка знайомих показує, скільки слів рівня ти знаєш загалом. Вгадування віднімається. Перевірка коротка, тому біля числа стоїть похибка.</p><p>Пороги рівнів — орієнтир, а не закон. Для A1 це <a href="https://www.goethe.de/pro/relaunch/prf/ca/A1_SD1_Wortliste_02.pdf" target="_blank" rel="noopener">650 слів списку Goethe-Institut</a>, половина з них — активно. Для B1–C2 — <a href="https://wgtn.ac.nz/lals/resources/paul-nations-resources/vocabulary-lists/vocabulary-cefr-and-word-family-size/vocabulary-and-the-cefr-docx" target="_blank" rel="noopener">таблиця на сторінці Пола Нейшна</a>, складена для англійської. A2 — наша оцінка між ними. Рівень зараховано, коли є 85 % його слів.</p><p>Це рівень слів. Граматику перевіряє <a href="level.html">тест на рівень</a>, а говоріння — викладач.</p>`,
        copy: "Скопіювати для викладача", copied: "Скопійовано ✓", login: "Увійди на сайт — результат збережеться й на інших пристроях.",
        startH: "З якого місця почнемо?", start: [["З нуля", "знаю кілька слів", 0], ["Щось уже знаю", "вчуся кілька місяців", 1], ["Говорю", "розумію звичайну розмову", 2], ["Читаю вільно", "книжки, новини", 3]], startT: "Не знаєш слова — так і скажи. Серед справжніх трапляються крижані слова: їх не існує, і вгадувати не варто.",
        idk: "❄ Не знаю", q1: "Що означає?", q2: "Скажи німецькою", q2e: "Скажи англійською", s1: "Розумію", s2: "Кажу", mid: "Половину пройдено", midT: "Тепер навпаки: бачиш переклад — пишеш слово. Першу літеру вже підказано.", go: "Далі", later: "Іншим разом", pass: "Не пам'ятаю", ph: "слово", art: "лише слово, без артикля",
        end: "Ялинка засвітилася", endL: l => `Рівень ${l}`, okP: l => `Слова ${l} на розуміння — твої.`, noP: (l, p) => `Слова ${l}: розумієш ${p} %. Для рівня треба близько 75 %.`, okA: "І сказати їх можеш.", noA: p => `Сказати поки можеш ${p} %, орієнтир — 40 %.`, miss: "Слова, які варто забрати", missS: "Їх не було, або відповідь була інша", ice: n => `Крижаних слів «впізнано»: ${n}. Таких слів немає, тож частину відповідей пораховано як вгадані.`, bk: n => `🧺 Забрати ${n} у Кошик`, bkOk: "У Кошику ✓", home: "До ялинки", less: l => `Для ${l} їх і не треба знати всі: вони лише показали межу.`, x: "Закрити перевірку", sure: "Перервати перевірку? Відповіді не збережуться.", err: "Не вдалося завантажити слова. Онови сторінку.", here: "ти тут" },
      ru: { h: "🎄 Мой запас слов", sub: "Сколько слов ты узнаёшь и сколько говоришь без подсказки. Лампочки на ёлке — слова, которые понимаешь, шары — слова, которые можешь сказать.",
        de: "Немецкий", en: "Английский", pas: "Понимаю", act: "Говорю", w: ["слово", "слова", "слов"], pm: "± ", empty: "Ёлка ещё тёмная", emptyT: "Пройди проверку — и увидишь, сколько веток уже горит.",
        find: "Найти мой уровень", again: "Проверить ещё раз", findS: "7–10 минут · уровень подбирается сам", vP: l => `Твои слова: ${l}`, vA: l => `в речи: ${l}`, vA0: "в речи: ещё до A1", vP0: "Твои слова: ещё до A1",
        needP: (n, l) => `До ${l} на понимание — ещё около <b>${n}</b>`, needA: (n, l) => `До ${l} в речи — ещё около <b>${n}</b>`, days: (n, d) => ` (${n} в день — ${d} ${pl(d, "день", "дня", "дней")})`, top: "Выше уже только речь взрослых носителей.",
        noAct: "Часть «Говорю» ещё не пройдена.", doAct: "Пройти «Говорю» · 4 мин", chk: "Проверить один уровень", chkS: "15 слов на понимание и 8 на речь, около 3 минут", tier: l => `Уровень ${l}`, tP: "понимаешь", tA: "говоришь", tN: "ещё не проверяли — оценка по соседним уровням", tG: l => `Проверить ${l}`, near: "Слова этого уровня",
        plus: (p, a) => `Из «Слова-спринт» после проверки: <b>+${p}</b> понимаю, <b>+${a}</b> говорю. Проверь ещё раз — и они загорятся.`, hist: "Мои проверки", full: "вся ёлка", what: "Что значат эти числа",
        whatT: `<p><b>Понимаю (пассивный запас)</b> — слова, которые ты узнаёшь в тексте или на слух. <b>Говорю (активный)</b> — слова, которые можешь вспомнить и написать без подсказки. Второй всегда меньше, это нормально.</p><p>Слова для проверки выбраны случайно из каждого уровня, поэтому доля знакомых показывает, сколько слов уровня ты знаешь в целом. Угадывание вычитается. Проверка короткая, поэтому рядом с числом стоит погрешность.</p><p>Пороги уровней — ориентир, а не закон. Для A1 это <a href="https://www.goethe.de/pro/relaunch/prf/ca/A1_SD1_Wortliste_02.pdf" target="_blank" rel="noopener">650 слов списка Goethe-Institut</a>, половина из них — активно. Для B1–C2 — <a href="https://wgtn.ac.nz/lals/resources/paul-nations-resources/vocabulary-lists/vocabulary-cefr-and-word-family-size/vocabulary-and-the-cefr-docx" target="_blank" rel="noopener">таблица на странице Пола Нейшна</a>, составленная для английского. A2 — наша оценка между ними. Уровень засчитан, когда есть 85 % его слов.</p><p>Это уровень слов. Грамматику проверяет <a href="level.html">тест на уровень</a>, а речь — преподаватель.</p>`,
        copy: "Скопировать для преподавателя", copied: "Скопировано ✓", login: "Войди на сайт — результат сохранится и на других устройствах.",
        startH: "С какого места начнём?", start: [["С нуля", "знаю несколько слов", 0], ["Что-то уже знаю", "учусь несколько месяцев", 1], ["Говорю", "понимаю обычный разговор", 2], ["Читаю свободно", "книги, новости", 3]], startT: "Не знаешь слово — так и скажи. Среди настоящих попадаются ледяные слова: их не существует, и угадывать не стоит.",
        idk: "❄ Не знаю", q1: "Что значит?", q2: "Скажи по-немецки", q2e: "Скажи по-английски", s1: "Понимаю", s2: "Говорю", mid: "Половина пройдена", midT: "Теперь наоборот: видишь перевод — пишешь слово. Первая буква уже подсказана.", go: "Дальше", later: "В другой раз", pass: "Не помню", ph: "слово", art: "только слово, без артикля",
        end: "Ёлка зажглась", endL: l => `Уровень ${l}`, okP: l => `Слова ${l} на понимание — твои.`, noP: (l, p) => `Слова ${l}: понимаешь ${p} %. Для уровня нужно около 75 %.`, okA: "И сказать их можешь.", noA: p => `Сказать пока можешь ${p} %, ориентир — 40 %.`, miss: "Слова, которые стоит забрать", missS: "Их не было, или ответ был другой", ice: n => `Ледяных слов «узнано»: ${n}. Таких слов нет, поэтому часть ответов посчитана как угаданные.`, bk: n => `🧺 Забрать ${n} в Корзинку`, bkOk: "В Корзинке ✓", home: "К ёлке", less: l => `Для ${l} и не нужно знать их все: они только показали границу.`, x: "Закрыть проверку", sure: "Прервать проверку? Ответы не сохранятся.", err: "Не удалось загрузить слова. Обнови страницу.", here: "ты здесь" } };
    const t = () => T[L1()];
    let tl = Q.get("tl") || LS("sd_voc_tl") || LS("sd_wd_tl") || "de"; if (!/^(de|en)$/.test(tl)) tl = "de";
    let S, BANK = {}, sel = -1, from = null;
    const blank = () => ({ v: 1, at: 0, P: Array(6).fill(null), A: Array(6).fill(null), used: {}, log: [], base: null });
    const load = () => { S = Object.assign(blank(), jp(LS("sd_voc_" + tl), {})) };
    const save = () => { S.at = Date.now(); LS("sd_voc_" + tl, JSON.stringify(S)); try { if (window.siteAcc && window.siteAcc.get()) window.siteAcc.put("lx_voc_" + tl, S) } catch (e) { } window.dispatchEvent(new Event("sd-voc")) };
    async function pull() { try { const A = window.siteAcc, l = tl; if (!A || !A.get()) return; const d = await A.data(["lx_voc_" + l]), C = d && jp(d["lx_voc_" + l], null); if (l !== tl || run) return;
      if (C && C.v && (C.at || 0) > (S.at || 0)) { S = Object.assign(blank(), C); LS("sd_voc_" + tl, JSON.stringify(S)); draw() } else if (S.at && (!C || (C.at || 0) < S.at)) A.put("lx_voc_" + l, S) } catch (e) { } }
    const bank = async () => BANK[tl] || (BANK[tl] = await fetch(`words/data/wortschatz/${tl}.json?v=1`).then(r => { if (!r.ok) throw 0; return r.json() }));
    /* тренажёр: сколько слов стало известно после проверки (без «уже знал») */
    const wd = () => { const W = (jp(LS("sd_wd_" + tl), {}) || {}).w || {}; let p = 0, a = 0; for (const k in W) { const r = W[k]; if (!r || r.k || !(r.b > 0)) continue; p++; if (!r.p && r.b >= 4) a++ } return { p, a } };
    const now = () => ({ P: est(S.P, 3), A: est(S.A, 0) });
    const lvA = (n, lp) => { const l = lvl(n, 1); return l.i > lp.i ? Object.assign(l, { i: lp.i, cap: 1 }) : l };      // в речи — не выше, чем на понимание
    const cap = (P, A) => { if (P && A) { A.v = A.v.map((x, b) => A.p[b] > P.p[b] ? Math.min(x, P.v[b]) : x); A.p = A.p.map((x, b) => Math.min(x, P.p[b])); A.n = Math.round(A.p.reduce((s, x, b) => s + x * SIZE[b], 0)); A.pm = Math.round(1.6 * Math.sqrt(A.v.reduce((s, x, b) => s + x * SIZE[b] ** 2, 0))) } return A };

    /* ---------- ёлка ---------- */
    const COLS = ["#E5484D", "#F5B83D", "#3D9BE0", "#E8641B", "#C2367F", "#8E7BF2"];
    const TI = [[508, 196], [428, 166], [352, 137], [280, 109], [212, 82], [150, 56]].map(([y, w], i) => ({ y, w, top: y - 118 + i * 6 }));      // низ ветки, полуширина, вершина
    const arc = (x1, y1, x2, y2, sag, u) => [x1 + (x2 - x1) * u, (1 - u) * (1 - u) * y1 + 2 * u * (1 - u) * ((y1 + y2) / 2 + sag * 2) + u * u * y2];
    function tierPath({ y, w, top }) { const n = 7, X = 230; let d = `M${X} ${top}C${X + w * .3} ${top + 46} ${X + w * .62} ${y - 34} ${X + w} ${y - 6}`;
      for (let i = 0; i < n; i++) { const a = X + w - (2 * w * i) / n, b = X + w - (2 * w * (i + 1)) / n, m = (a + b) / 2, dip = 9 + 7 * Math.sin(Math.PI * (i + .5) / n); d += `Q${m} ${y + dip + 9} ${b} ${i === n - 1 ? y - 6 : y + dip * .45 - 5}` }
      return d + `C${X - w * .62} ${y - 34} ${X - w * .3} ${top + 46} ${X} ${top}Z` }
    function tree(P, A, ti) {
      let s = 9; const r = () => (s = s * 16807 % 2147483647) / 2147483647, X = 230; let o = "";
      let stars = ""; for (let i = 0; i < 46; i++) stars += `<circle cx="${(r() * 460).toFixed(0)}" cy="${(r() * 420).toFixed(0)}" r="${(.5 + r() * 1.2).toFixed(1)}" fill="#DCE9FF" opacity="${(.25 + r() * .55).toFixed(2)}"/>`;
      TI.forEach((g, i) => { const p = P ? P[i] : 0, a = A ? A[i] : 0, on = ti === i; let b = "", k = "";
        const yG = g.y - 36 + i * 1.5, wG = g.w * .74, sag = 9 - i * .7, lit = p * 10;
        for (let j = 0; j < 10; j++) { const [x, y] = arc(X - wG, yG, X + wG, yG, sag, (j + .5) / 10), f = clamp(lit - j, 0, 1), R = 4.6 - i * .25;
          b += `<g class="wz-b" style="--d:${(i * 10 + j) * 26}ms">${f > .08 ? `<circle cx="${x.toFixed(1)}" cy="${(y + 4).toFixed(1)}" r="${(R * 3.1).toFixed(1)}" fill="url(#wzG)" opacity="${(.25 + .75 * f).toFixed(2)}"/>` : ""}<circle cx="${x.toFixed(1)}" cy="${(y + 4).toFixed(1)}" r="${R.toFixed(1)}" fill="${f > .08 ? "#FFE9A6" : "#33503F"}" fill-opacity="${f > .08 ? (.45 + .55 * f).toFixed(2) : 1}" stroke="${f > .08 ? "#FFF7DC" : "#5B7A67"}" stroke-width=".9"/></g>` }
        const nB = 5, RB = 12.5 - i * .9, hang = a * nB;
        for (let j = 0; j < nB; j++) { const u = (j + .5) / nB, x = X - g.w * .84 + 2 * g.w * .84 * u, y = g.y + 9 + 5 * Math.sin(Math.PI * u) + RB * .55, f = clamp(hang - j, 0, 1), id = `wzc${i}${j}`;
          k += `<g class="wz-k" style="--d:${(i * 5 + j) * 52 + 300}ms"><path d="M${x.toFixed(1)} ${(y - RB - 7).toFixed(1)}v7" stroke="#C9D6CE" stroke-width="1" opacity=".7"/><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${RB.toFixed(1)}" fill="#0F2A22" fill-opacity=".55" stroke="#8FB3A2" stroke-width="1" stroke-dasharray="${f > .06 ? "none" : "2.4 2.6"}"/>` +
            (f > .06 ? `<clipPath id="${id}"><rect x="${(x - RB).toFixed(1)}" y="${(y + RB - 2 * RB * f).toFixed(1)}" width="${(2 * RB).toFixed(1)}" height="${(2 * RB * f).toFixed(1)}"/></clipPath><circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${RB.toFixed(1)}" fill="${COLS[(i + j) % COLS.length]}" clip-path="url(#${id})"/><ellipse cx="${(x - RB * .35).toFixed(1)}" cy="${(y - RB * .4).toFixed(1)}" rx="${(RB * .28).toFixed(1)}" ry="${(RB * .18).toFixed(1)}" fill="#fff" opacity="${(.25 + .5 * f).toFixed(2)}" transform="rotate(-30 ${x.toFixed(1)} ${y.toFixed(1)})"/>` : "") +
            `<rect x="${(x - 2.6).toFixed(1)}" y="${(y - RB - 2.6).toFixed(1)}" width="5.2" height="3.6" rx="1" fill="#D9B45A" opacity="${f > .06 ? 1 : .4}"/></g>` }
        let need = ""; for (let j = 0; j < 26 - i * 3; j++) { const u = r(), yy = g.top + 34 + (g.y - g.top - 44) * r(), ww = g.w * .8 * ((yy - g.top) / (g.y - g.top)) ** 1.4, x = X - ww + 2 * ww * u; need += `M${x.toFixed(0)} ${yy.toFixed(0)}l${(u < .5 ? -1 : 1) * (4 + r() * 5) | 0} ${5 + r() * 5 | 0}` }
        o += `<g class="wz-t${on ? " on" : ""}" data-t="${i}" tabindex="0" role="button" aria-label="${esc(t().tier(LV[i]))}${P ? `: ${t().tP} ${Math.round(p * 100)} %` : ""}"><path d="${tierPath(g)}" fill="url(#wzF${i % 2})" stroke="${on ? "#F5D98B" : "#0E3527"}" stroke-width="${on ? 2.4 : 1.4}"/><path d="${need}" stroke="#7FC49A" stroke-width="1.2" stroke-linecap="round" opacity=".28" fill="none"/>` +
          `<path d="M${X - g.w + 3} ${g.y - 8}q${g.w * .3} -20 ${g.w * .52} -15M${X + g.w - 3} ${g.y - 8}q${-g.w * .3} -20 ${-g.w * .52} -15" stroke="#EDF5FB" stroke-width="5" stroke-linecap="round" fill="none" opacity=".85"/>` +
          `<path d="M${X - wG} ${yG}Q${X} ${yG + sag * 2} ${X + wG} ${yG}" stroke="#0B241B" stroke-width="1.4" fill="none"/>${b}${k}</g>` });
      const st = P ? clamp((P[5] - .1) / .65, 0, 1) : 0, star = (R, r2) => { let d = ""; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, q = i % 2 ? r2 : R; d += `${i ? "L" : "M"}${(X + Math.cos(a) * q).toFixed(1)} ${(40 + Math.sin(a) * q).toFixed(1)}` } return d + "Z" };
      const tags = TI.map((g, i) => `<g class="wz-tag${ti === i ? " on" : ""}" data-t="${i}"><path d="M${X - g.w - 3} ${g.y - 16}l-9 -11h-30a4 4 0 0 0 -4 4v14a4 4 0 0 0 4 4h30z" transform="translate(-2 0)" fill="${ti === i ? "#F5D98B" : "#E9DCC3"}" stroke="#8C6A4A" stroke-width="1"/><circle cx="${X - g.w - 11}" cy="${g.y - 16}" r="1.8" fill="#8C6A4A"/><text x="${X - g.w - 31}" y="${g.y - 11}" text-anchor="middle" font-size="14" font-weight="800" fill="#4A3524">${LV[i]}</text></g>`).join("");
      return `<svg viewBox="-18 0 496 600" class="wz-tree" aria-hidden="false"><defs><radialGradient id="wzG"><stop offset="0" stop-color="#FFE08A" stop-opacity=".95"/><stop offset=".35" stop-color="#FFC94D" stop-opacity=".45"/><stop offset="1" stop-color="#FFB52E" stop-opacity="0"/></radialGradient><linearGradient id="wzF0" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2F8A5B"/><stop offset="1" stop-color="#155239"/></linearGradient><linearGradient id="wzF1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2A7F54"/><stop offset="1" stop-color="#114631"/></linearGradient><radialGradient id="wzS"><stop offset="0" stop-color="#FFF3C4" stop-opacity=".9"/><stop offset="1" stop-color="#FFD35A" stop-opacity="0"/></radialGradient></defs>` +
        `${stars}<path d="M-18 560q120 -34 250 -26t246 18v50h-496z" fill="#E7F0F8"/><path d="M-18 574q150 -20 260 -10t236 -4v42h-496z" fill="#fff"/><path d="M212 500h36v52q-18 9 -36 0z" fill="#6B4A32"/>${o}` +
        (st > .02 ? `<circle cx="${X}" cy="40" r="44" fill="url(#wzS)" opacity="${st.toFixed(2)}"/>` : "") + `<path d="${star(19, 8.2)}" fill="${st > .02 ? "#FFD35A" : "#47607F"}" stroke="${st > .02 ? "#FFF0B8" : "#8FA8C4"}" stroke-width="1.4" stroke-linejoin="round"/>${tags}</svg>`;
    }

    /* ---------- шкала: все уровни одинаковой ширины, внутри — по числу слов ---------- */
    const pos = (n, k) => { let lo = 0; for (let b = 0; b < 6; b++) { const hi = CUM[b] * k; if (n <= hi) return (b + (n - lo) / (hi - lo)) / 6 * 100; lo = hi } return 100 };
    const bar = (kind, n, k) => `<div class="wz-bar ${kind}"><div class="tr"><i style="width:${pos(n, k).toFixed(1)}%"></i></div><div class="tk">${LV.map((l, b) => `<span class="${n >= .85 * CUM[b] * k ? "ok" : ""}"><b>${l}</b>${num(CUM[b] * k)}</span>`).join("")}</div></div>`;
    const cnt = (el, n) => { if (calm || !el) { if (el) el.textContent = num(n); return } const t0 = performance.now(), D = 1100; (function f(x) { const u = clamp((x - t0) / D, 0, 1); el.textContent = num(rnd(n * (1 - (1 - u) ** 3))); if (u < 1) requestAnimationFrame(f); else el.textContent = num(n) })(t0) };
    const days = need => { const per = need > 400 ? 20 : 10; return t().days(per, Math.ceil(need / per)) };
    function draw(anim) {
      const X = t(), { P, A: A0 } = now(), A = cap(P, A0); document.documentElement.lang = L1(); document.title = X.h.replace(/^\S+\s/, "") + " · Sprich Deutsch"; $("h").textContent = X.h; $("sub").textContent = X.sub;
      $("lang").innerHTML = ["de", "en"].map(k => `<button type="button" data-l="${k}" class="${tl === k ? "on" : ""}" aria-pressed="${tl === k}">${k === "de" ? "🇩🇪" : "🇬🇧"} ${X[k]}</button>`).join("");
      const lp = P && lvl(P.n), la = A && lvA(A.n, lp); if (sel < 0 && P) sel = Math.min(5, lp.to);
      $("tree").innerHTML = tree(P && P.p, A && A.p, sel) + (P ? "" : `<div class="wz-dark"><b>${X.empty}</b><span>${X.emptyT}</span></div>`); $("tree").classList.toggle("go", !!anim && !calm);
      let h = "";
      if (P) {
        const nP = rnd(P.n), nA = A && rnd(A.n);
        h += `<div class="wz-lv"><strong>${lp.i < 0 ? X.vP0 : esc(X.vP(LV[lp.i]))}</strong>${A ? `<span>${la.i < 0 ? X.vA0 : esc(X.vA(LV[la.i]))}</span>` : ""}</div>`;
        h += `<div class="wz-n p"><span class="l"><i class="bulb"></i>${X.pas}</span><b id="nP">${num(nP)}</b><small>${pl(nP, ...X.w)} · ${X.pm}${num(Math.max(20, rnd(P.pm)))}</small></div>${bar("p", P.n, 1)}`;
        if (A) h += `<div class="wz-n a"><span class="l"><i class="ball"></i>${X.act}</span><b id="nA">${num(nA)}</b><small>${pl(nA, ...X.w)} · ${X.pm}${num(Math.max(20, rnd(A.pm)))}</small></div>${bar("a", A.n, ACT)}`;
        else h += `<p class="wz-no">${X.noAct} <button class="lnk" type="button" id="doA">${X.doAct}</button></p>`;
        const nd = []; if (lp.i < 5) nd.push(X.needP(num(rnd(lp.need)), LV[lp.to]) + " " + pl(rnd(lp.need), ...X.w) + days(rnd(lp.need))); else nd.push(X.top); if (A && la.i < 5 && !la.cap) nd.push(X.needA(num(rnd(la.need)), LV[la.to]) + " " + pl(rnd(la.need), ...X.w) + days(rnd(la.need)));
        h += `<ul class="wz-need">${nd.map(x => `<li>${x}</li>`).join("")}</ul>`;
        if (S.base) { const w = wd(), p = Math.max(0, w.p - S.base.p), a = Math.max(0, w.a - S.base.a); if (p || a) h += `<p class="wz-plus">⚡ ${X.plus(p, a)}</p>` }
      } else h += `<div class="wz-lv"><strong>${X.empty}</strong><span>${X.emptyT}</span></div>`;
      h += `<div class="wz-go"><button class="btn main" type="button" id="find">${P ? X.again : X.find}</button><small>${X.findS}</small></div>`;
      $("num").innerHTML = h;
      const i = sel < 0 ? 0 : sel, W = (BANK[tl] || {})[LV[i]] || [];
      $("tier").innerHTML = `<div class="th"><h2>${esc(X.tier(LV[i]))}</h2><div class="chips" role="group" aria-label="${esc(X.chk)}">${LV.map((l, b) => `<button type="button" data-t="${b}" class="${b === i ? "on" : ""}" aria-pressed="${b === i}">${l}${P && P.p[b] >= .75 ? " ✓" : ""}</button>`).join("")}</div></div>` +
        (P ? `<div class="tv"><div><b>${Math.round(P.p[i] * 100)} %</b>${X.tP}</div>${A ? `<div><b>${Math.round(A.p[i] * 100)} %</b>${X.tA}</div>` : ""}</div>${S.P[i] ? "" : `<p class="mut">${X.tN}</p>`}` : "") +
        (W.length ? `<p class="ws"><span>${X.near}:</span> ${W.filter((_, k) => k % 6 === 1).map(x => `<em lang="${tl}">${esc(x[1])}</em>`).join(" ")}</p>` : "") + `<div class="wz-go"><button class="btn" type="button" id="one">${esc(X.tG(LV[i]))}</button><small>${X.chkS}</small></div>`;
      const G = S.log.slice(-8); $("hist").hidden = !G.length; if (G.length) $("hist").innerHTML = `<h2>${X.hist}</h2><ol class="tags">${G.map((g, k) => { const d = new Date(g.t); return `<li style="--c:${COLS[(S.log.length - G.length + k) % COLS.length]}"><time>${d.toLocaleDateString(L1() === "ru" ? "ru-RU" : "uk-UA", { day: "numeric", month: "short" })}</time><b>${num(rnd(g.P))}</b><span>${X.pas.toLowerCase()}</span>${g.A != null ? `<b>${num(rnd(g.A))}</b><span>${X.act.toLowerCase()}</span>` : ""}<small>${g.m === "full" ? X.full : g.m}</small></li>` }).join("")}</ol><div class="row"><button class="btn" type="button" id="copy">${X.copy}</button>${window.siteAcc && !window.siteAcc.get() ? `<small class="mut">${X.login}</small>` : ""}</div>`;
      $("what").innerHTML = `<summary>${X.what}</summary>${X.whatT}`;
      if (anim) { cnt($("nP"), P ? rnd(P.n) : 0); if (A) cnt($("nA"), rnd(A.n)) }
    }
    const copyTxt = () => { const X = t(), { P, A: a0 } = now(), A = cap(P, a0), l = lvl(P.n), z = A && lvA(A.n, l), who = window.siteAcc && window.siteAcc.get(); return `${X.h.replace(/^\S+\s/, "")} · ${X[tl]}${who && who.nick ? " · " + who.nick : ""}\n${X.pas}: ${num(rnd(P.n))} ± ${rnd(P.pm)} (${l.i < 0 ? "< A1" : LV[l.i]})${A ? `\n${X.act}: ${num(rnd(A.n))} ± ${rnd(A.pm)} (${z.i < 0 ? "< A1" : LV[z.i]})` : ""}\n` + LV.map((v, i) => `${v}: ${Math.round(P.p[i] * 100)} %${A ? ` / ${Math.round(A.p[i] * 100)} %` : ""}`).join(" · ") };
    document.addEventListener("click", async e => {
      const b = e.target.closest && e.target.closest("[data-t],[data-l],#find,#one,#doA,#copy"); if (!b || run) return;
      if (b.dataset.l) { tl = b.dataset.l; LS("sd_voc_tl", tl); load(); sel = -1; draw(true); await bank().catch(() => 0); draw(); pull(); return }
      if (b.dataset.t) { sel = +b.dataset.t; const f = b.closest("#tier"); draw(); if (f) { const n = $("tier").querySelector(`[data-t="${sel}"]`); if (n) n.focus() } return }
      if (b.id === "find") return begin("full"); if (b.id === "one") return begin("one", sel < 0 ? 0 : sel); if (b.id === "doA") return begin("act");
      if (b.id === "copy") { try { await navigator.clipboard.writeText(copyTxt()); b.textContent = t().copied } catch (x) { prompt("", copyTxt()) } } });
    document.addEventListener("keydown", e => { if (!run && (e.key === "Enter" || e.key === " ") && e.target.closest && e.target.closest(".wz-t")) { e.preventDefault(); sel = +e.target.closest(".wz-t").dataset.t; draw() } });

    /* ---------- проверка ---------- */
    let run = null; const R = $("run"), st = $("stage");
    const shuf = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [a[i], a[j]] = [a[j], a[i]] } return a };
    const li = () => L1() === "ru" ? 3 : 2;
    /* слова уровня, которых не было дольше всего; в одной проверке слово не повторяется */
    function take(b, n) { const l = LV[b], u = S.used[l] = S.used[l] || {}, W = BANK[tl][l].map((x, i) => ({ x, i, id: l + i, lv: b })).filter(o => !run.seen[o.id]); shuf(W).sort((p, q) => (u[p.i] || 0) - (u[q.i] || 0)); const r = W.slice(0, n); r.forEach(o => { run.seen[o.id] = 1; u[o.i] = Date.now() }); return shuf(r) }
    const toks = s => s.toLowerCase().replace(/\(.*?\)/g, "").split(/[\s,]+/).filter(w => w.length > 3).map(w => w.slice(0, 5));
    const core = w => w.replace(/^(der|die|das|sich) /, ""), far = (a, b) => (BANK[tl].SYN || []).some(q => q.includes(core(a)) && q.includes(core(b)));      // близкие по смыслу — не вариант
    function opts(o) { const L = li(), right = o.ice ? null : o.x[L], bad = new Set(right ? toks(right) : []), pool = [o.lv, o.lv + 1, o.lv - 1].filter(b => LV[b]).flatMap(b => shuf(BANK[tl][LV[b]].slice())).filter(x => x[0] === o.x[0] && x !== o.x && !far(x[1], o.x[1])), out = [];
      if (o.x[0] === "x" || pool.length < 6) pool.push(...shuf(BANK[tl][LV[o.lv]].filter(x => x[0] === (o.x[0] === "x" ? "a" : "x"))));
      for (const x of pool) { if (out.length === (right ? 3 : 4)) break; const k = toks(x[L]); if (k.some(w => bad.has(w)) || x[L] === right || out.includes(x[L])) continue; k.forEach(w => bad.add(w)); out.push(x[L]) }
      const a = shuf(right ? out.concat(right) : out); return { a, ok: right ? a.indexOf(right) : -1 } }
    async function begin(mode, b) {
      try { await bank() } catch (e) { alert(t().err); return }
      run = { mode, b, seen: {}, P: Array(6).fill(null), A: Array(6).fill(null), miss: [], ice: 0, stage: 1, done: 0, tot: mode === "one" ? 24 : 57 }; from = now(); R.hidden = false; document.documentElement.classList.add("wz-on"); window.scrollTo(0, 0); $("rx").setAttribute("aria-label", t().x);
      if (mode === "one") return block(1, b, 15); if (mode === "act") { run.stage = 2; return actStart() }
      if (S.P.some(Boolean)) { const l = lvl(est(S.P, 3).n); return block(1, clamp(l.i, 0, 4), 10) }
      const X = t(); st.innerHTML = `<div class="wz-ask"><h2>${X.startH}</h2><div class="so">${X.start.map(s => `<button type="button" class="btn" data-b="${s[2]}"><b>${s[0]}</b><small>${s[1]}</small></button>`).join("")}</div><p>${X.startT}</p></div>`; prog();
      st.querySelectorAll("[data-b]").forEach(k => k.onclick = () => block(1, +k.dataset.b, 10)); st.querySelector("button").focus({ preventScroll: true }) }
    const prog = () => { const n = 24, k = Math.min(n, Math.round(run.done / Math.max(run.tot, run.done + 1) * n)); $("gar").innerHTML = Array.from({ length: n }, (_, i) => `<i class="${i < k ? "on" : ""}" style="--c:${COLS[i % 6]};--y:${(Math.sin(Math.PI * ((i % 6) + .5) / 6) * 9).toFixed(1)}px"></i>`).join(""); $("rs").textContent = run.stage === 2 ? t().s2 : t().s1 };
    function block(kind, b, n) {
      let W = take(b, n); if (kind === 1) { const ice = shuf(BANK[tl].ICE.filter(x => !run.seen[x[1]]))[0]; if (ice) { run.seen[ice[1]] = 1; W.splice(2 + Math.random() * (W.length - 3) | 0, 0, { x: ice, ice: 1, lv: b }) } }
      const c = { k: 0, w: 0, n, t: Date.now() }; let i = 0;
      const step = () => { if (i >= W.length) return fin(); const o = W[i++]; prog(); kind === 1 ? askP(o, v => { run.done++; if (o.ice) { if (v !== "no") { c.w++; run.ice++ } } else if (v === "ok") c.k++; else { if (v === "bad") c.w++; run.miss.push(o) } step() }) : askA(o, ok => { run.done++; if (ok) c.k++; else run.miss.push(o); step() }) };
      const fin = () => { const D = kind === 1 ? run.P : run.A; c.p = clamp(c.k - (kind === 1 ? c.w / 3 : 0), 0, n) / n; D[b] = c;
        if (run.mode === "one") return kind === 1 ? mid(() => block(2, b, 8)) : finish();
        const nx = kind === 1 ? next(D, .85, .3, 5) : next(D, .8, .25, 4); if (nx >= 0) { run.tot = Math.max(run.tot, run.done + (kind === 1 ? 11 + 24 : 8)); return block(kind, nx, n) }
        if (kind === 1) { run.tot = run.done + 24; return mid(actStart) } finish() };
      step() }
    function actStart() { const P = est(run.P.some(Boolean) ? run.P : S.P, 3).p; let b = 0; P.forEach((p, i) => { if (p >= .75) b = i }); if (run.mode === "act") run.tot = 24; block(2, b, 8) }
    function mid(cb) { run.stage = 2; prog(); const X = t(); st.innerHTML = `<div class="wz-ask"><div class="wz-ball big" style="--c:${COLS[0]}"><span>½</span></div><h2>${X.mid}</h2><p>${X.midT}</p><div class="row c"><button class="btn main" type="button" id="mg">${X.go}</button><button class="btn ghost" type="button" id="ml">${X.later}</button></div></div>`; $("mg").onclick = cb; $("ml").onclick = finish; $("mg").focus({ preventScroll: true }) }
    const once = f => { let d = false; return v => { if (d) return; d = true; f(v) } };
    let flk = ""; for (let i = 0; i < 26; i++) flk += `<i style="left:${(i * 37) % 96 + 2}%;--s:${2 + (i * 7) % 4}px;--t:${3.6 + (i * 13) % 30 / 10}s;--a:-${(i * 11) % 60 / 10}s"></i>`;
    function askP(o, cb) { const X = t(), q = opts(o); st.innerHTML = `<div class="wz-q"><p class="kd">${X.q1}</p><div class="globe"><div class="sn">${flk}<u></u></div><b lang="${tl}" class="${o.x[1].length > 17 ? "s3" : o.x[1].length > 12 ? "s2" : ""}">${esc(o.x[1])}</b></div><div class="ops">${q.a.map((a, i) => `<button type="button" data-i="${i}"><kbd>${i + 1}</kbd><span>${esc(a)}</span></button>`).join("")}</div><button type="button" class="idk" data-i="-1">${X.idk}</button></div>`;
      const an = once(i => { removeEventListener("keydown", ky); const b = st.querySelector(`[data-i="${i}"]`); if (b) b.classList.add("pk"); setTimeout(() => cb(i < 0 ? "no" : i === q.ok ? "ok" : "bad"), calm ? 0 : 170) });
      const ky = e => { if (!run || e.ctrlKey || e.metaKey) return; if (/^[1-4]$/.test(e.key) && q.a[+e.key - 1]) an(+e.key - 1); else if (e.key === "0" || e.key === " ") { e.preventDefault(); an(-1) } }; run.off = () => removeEventListener("keydown", ky); addEventListener("keydown", ky);
      st.querySelectorAll("[data-i]").forEach(b => b.onclick = () => an(+b.dataset.i)) }
    const norm = s => s.toLowerCase().trim().replace(/^(der|die|das|the|a|an|to)\s+/, "").replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss").replace(/[^a-z]/g, ""), dist = (a, b) => { const D = Array.from({ length: a.length + 1 }, (_, i) => [i]); for (let j = 0; j <= b.length; j++) D[0][j] = j; for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++) { D[i][j] = Math.min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) D[i][j] = Math.min(D[i][j], D[i - 2][j - 2] + 1) } return D[a.length][b.length] };
    /* верно: форма из предложения или словарная форма; одна описка — в слове от 6 букв */
    const good = (v, o) => { const a = norm(v); if (!a) return false; return [o.x[4].match(/\[(.+?)\]/)[1], o.x[1]].some(w => { const b = norm(w); return a === b || (b.length >= 6 && dist(a, b) <= 1) }) }; API.good = good;
    function askA(o, cb) { const X = t(), z = o.x[4].split(/\[.+?\]/), f = o.x[4].match(/\[(.+?)\]/)[1]; st.innerHTML = `<form class="wz-q" autocomplete="off"><p class="kd">${tl === "de" ? X.q2 : X.q2e}</p><div class="wz-ball" style="--c:${COLS[run.done % 6]}"><span>${esc(o.x[li()])}</span></div><p class="snt" lang="${tl}">${esc(z[0])}<label><b>${esc(f[0])}</b><input id="ai" lang="${tl}" type="text" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="next" aria-label="${X.ph}" style="width:${Math.max(4, f.length)}ch"></label>${esc(z[1])}</p>${tl === "de" ? `<div class="uml">${["ä", "ö", "ü", "ß"].map(c => `<button type="button" data-c="${c}">${c}</button>`).join("")}</div>` : ""}<div class="row c"><button class="btn main" type="submit">${X.go}</button><button class="btn ghost" type="button" id="np">${X.pass}</button></div></form>`;
      const I = $("ai"), an = once(cb), val = () => { const v = I.value.trim(); return norm(v).startsWith(norm(f)) || norm(v) === norm(o.x[1]) || norm(v)[0] === norm(f[0])[0] && dist(norm(v), norm(f)) <= 1 ? v : f[0] + v }; run.off = null; I.focus({ preventScroll: true });
      st.querySelector("form").onsubmit = e => { e.preventDefault(); if (I.value.trim()) an(good(val(), o)); else I.focus() }; $("np").onclick = () => an(false);
      st.querySelectorAll("[data-c]").forEach(b => { b.onpointerdown = e => e.preventDefault(); b.onclick = () => { const p = I.selectionStart || 0; I.value = I.value.slice(0, p) + b.dataset.c + I.value.slice(I.selectionEnd || p); I.focus(); I.setSelectionRange(p + 1, p + 1) } }) }
    function finish() {
      const X = t(), one = run.mode === "one"; if (run.off) run.off();
      if (run.mode === "full") { S.P = run.P; if (run.A.some(Boolean)) S.A = run.A } else { run.P.forEach((c, i) => { if (c) S.P[i] = c }); run.A.forEach((c, i) => { if (c) S.A[i] = c }) }
      const { P, A: a0 } = now(), A = cap(P, a0); S.base = wd(); S.log.push({ t: Date.now(), m: one ? LV[run.b] : "full", P: P.n, A: A ? A.n : null, lv: LV[lvl(P.n).to] }); S.log = S.log.slice(-40); save();
      const lp = lvl(P.n), la = A && lvA(A.n, lp), bas = one ? run.b : Math.min(5, lp.to), M = run.miss.filter(o => o.lv <= bas).filter((o, i, a) => a.findIndex(x => x.id === o.id) === i).slice(0, 24); let txt = "";
      if (one) { const p = Math.round(run.P[run.b].p * 100), a = run.A[run.b] ? Math.round(run.A[run.b].p * 100) : null; txt = `<h2>${X.endL(LV[run.b])}${p >= 75 ? " ✓" : ""}</h2><p>${p >= 75 ? X.okP(LV[run.b]) : X.noP(LV[run.b], p)}${a == null ? "" : " " + (a >= 40 ? X.okA : X.noA(a))}</p>` }
      else txt = `<h2>${X.end}</h2><p class="big2">${lp.i < 0 ? X.vP0 : X.vP(LV[lp.i])}${A ? ", " + (la.i < 0 ? X.vA0 : X.vA(LV[la.i])) : ""}</p>`;
      run.stage = 2; run.done = run.tot; $("gar").querySelectorAll("i").forEach(x => x.classList.add("on"));
      st.innerHTML = `<div class="wz-end">${txt}<div class="two"><div><b id="eP">0</b><span>${X.pas}</span></div>${A ? `<div class="a"><b id="eA">0</b><span>${X.act}</span></div>` : ""}</div>${run.ice ? `<p class="mut">${X.ice(run.ice)}</p>` : ""}<div class="row c"><button class="btn main" type="button" id="eh">${X.home}</button></div>${M.length ? `<section><h3>${X.miss}</h3><ul>${M.map(o => `<li><b lang="${tl}">${esc(o.x[1])}</b><span>${esc(o.x[li()])}</span><small lang="${tl}">${esc(o.x[4].replace(/[\[\]]/g, ""))}</small></li>`).join("")}</ul><div class="row c"><button class="btn" type="button" id="eb">${X.bk(M.length)}</button></div></section>` : ""}</div>`; R.scrollTo(0, 0);
      cnt($("eP"), rnd(P.n)); if (A) cnt($("eA"), rnd(A.n)); $("eh").onclick = () => close_(true);
      if ($("eb")) $("eb").onclick = async e => { const b = e.currentTarget; b.disabled = true; try { await window.siteBkAuto(M.map(o => ({ w: o.x[1], tl, ex: o.x[4].replace(/[\[\]]/g, ""), tr: { uk: o.x[2], ru: o.x[3] } })), X.h.replace(/^\S+\s/, ""), 24); b.textContent = X.bkOk } catch (x) { b.disabled = false } } }
    function close_(anim) { if (run && run.off) run.off(); run = null; R.hidden = true; document.documentElement.classList.remove("wz-on"); sel = -1; draw(anim); window.scrollTo(0, 0); const f = $("find"); if (f) f.focus({ preventScroll: true }) }
    $("rx").onclick = () => { if (!run) return; if (st.querySelector(".wz-end") || !run.done || confirm(t().sure)) close_(!!st.querySelector(".wz-end")) };
    API._state = () => ({ S, run }); API._draw = draw;

    load(); draw(true); bank().then(() => { if (!run) draw() }).catch(() => { }); setTimeout(pull, 700); addEventListener("sd-acc-data", () => { if (!run) draw() }); addEventListener("sd-lang", () => { if (!run) draw() });
  });
})(typeof window !== "undefined" ? window : globalThis);
