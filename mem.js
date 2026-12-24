/* Sprich Deutsch · 🌌 Память (24.12.2026, преподаватель: «углубись максимально глубоко в психологию памяти… примени для наилучших результатов в тренажёрах»).
   Общий мозг тренажёров слов: когда какое слово вернуть именно этому ученику. До этого были 8 ступеней, одинаковых для всех слов и всех людей.
   Почему так: личный график сильнее одинакового — +10 % на экзамене через месяц (Lindsey 2014, школа, 179 учеников); график по верности и скорости ответа — меньше забытого за неделю
   (Mettler 2016); три лучших метода «Memrise Prize» (3803 человека) — все с личным графиком и вспоминанием (Potts, McDaniel и др.). Ночь между двумя вспоминаниями не хуже полных суток,
   а второй раз в тот же день почти ничего не добавил (Bell 2014) — поэтому новое слово возвращается утром.
   Модель — открытая FSRS-6 (MIT, github.com/open-spaced-repetition), её средние числа по журналам Anki; сверено с py-fsrs 6.3.4 — tools/test/mem_test.js.
   Слово (S.w[k]): s — устойчивость, дней (через столько вспомнится с вероятностью 90 %); d — трудность 1…10; lt — последнее вспоминание; b и due — как раньше, их читают остальные страницы.
   Ученик (S): mf — во сколько раз его память держит дольше (> 1) или короче модели; ml — журнал для этого [прошло / s × 100, вспомнил 0|1]; sp — его обычная скорость по видам заданий.
   Небо памяти (#mem на sprint.html): каждое слово — звезда, яркость — вероятность вспомнить; ползунок показывает небо через N дней. */
(function (root) {
  "use strict";
  const W = [0.212, 1.2931, 2.3065, 8.2956, 6.4133, 0.8334, 3.0194, 0.001, 1.8722, 0.1666, 0.796, 1.4835, 0.0614, 0.2629, 1.6483, 0.6014, 1.8729, 0.5425, 0.0912, 0.0658, 0.1542];
  const DAY = 864e5, DEC = W[20], F = Math.pow(.9, -1 / DEC) - 1, KEEP = .9, E = Math.exp, P = Math.pow, cl = (x, a, b) => Math.max(a, Math.min(b, x)), r2 = x => Math.round(x * 100) / 100;
  const BOX = [0, 10, 60, 300, 1440, 4320, 10080, 30240, 86400];
  /* сутки кончаются в 4 утра: занимался в час ночи — это ещё вчера, и между занятиями есть сон */
  const dayN = t => { const d = new Date(t - 144e5); return Math.round(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / DAY) };
  const morning = (t, n) => { const d = new Date(t - 144e5); d.setDate(d.getDate() + n); d.setHours(4, 0, 0, 0); return d.getTime() };

  const Rt = (days, s) => P(1 + F * Math.max(0, days) / Math.max(.001, s), -DEC);
  const d0 = g => W[4] - E(W[5] * (g - 1)) + 1, cd = d => cl(d, 1, 10), cs = s => cl(s, .001, 3650);
  const nextD = (d, g) => { const a = d + (10 - d) * (-W[6] * (g - 3)) / 9; return cd(W[7] * d0(4) + (1 - W[7]) * a) };
  function nextS(s, d, R, g) { if (g === 1) return cs(Math.min(W[11] * P(d, -W[12]) * (P(s + 1, W[13]) - 1) * E((1 - R) * W[14]), s / E(W[17] * W[18]))); return cs(s * (1 + E(W[8]) * (11 - d) * P(s, -W[9]) * (E((1 - R) * W[10]) - 1) * (g === 2 ? W[15] : 1) * (g === 4 ? W[16] : 1))) }
  function shortS(s, g) { let k = E(W[17] * (g - 3 + W[18])) * P(s, -W[19]); if (g > 1) k = Math.max(1, k); return cs(s * k) }

  /* слово, которое училось по старым ступеням: устойчивость — срок, который ему назначили */
  function get(r, now) { if (r.s) return { s: r.s, d: r.d || 5, lt: r.lt || r.t || now }; if (!(r.b > 0)) return null; const lt = Math.min(now, r.lt || r.t || now), iv = Math.max((r.due - lt) / DAY, (BOX[r.b] || 10) / 1440), n = (r.ok || 0) + (r.bad || 0); return { s: cl(iv, .2, 120), d: cd(2.1 + 6 * (n ? (r.bad || 0) / n : .3)), lt } }
  const mf = S => cl(S && S.mf || 1, .35, 2.8);
  const recall = (S, r, t, now) => { const m = get(r, now || Date.now()); return m ? Rt((t - m.lt) / DAY, m.s * mf(S)) : 0 };
  const ivl = (S, s) => { const p = S && S.keep || KEEP; return s * mf(S) / F * (P(p, -1 / DEC) - 1) };
  const boxOf = n => n < .6 ? 2 : n < 1.5 ? 4 : n < 5 ? 5 : n < 14 ? 6 : n < 45 ? 7 : 8;

  /* что будет со словом после оценки g (1 — не вспомнил, 2 — с трудом, 3 — вспомнил, 4 — сразу); ничего не меняет.
     o.choice — выбирал из готовых ответов: часть верных угадана, поэтому слово крепнет на 60 % от обычного (наша осторожность, не из модели) */
  function peek(S, r, g, now, o) {
    now = now || Date.now(); const m = get(r, now); let s, d, R = 1, el = 0;
    if (!m) { s = W[g - 1]; d = cd(d0(g)) } else { el = dayN(now) - dayN(m.lt); if (el < 1) { s = shortS(m.s, g) } else { R = Rt(el, m.s * mf(S)); s = nextS(m.s, m.d, R, g); if (o && o.choice && g > 1) s = m.s + (s - m.s) * .6 } d = nextD(m.d, g) }
    let n = ivl(S, s); if (!m || el < 1 && !(r.n > 0)) n = g === 4 ? Math.min(3, n) : 1;                 // первый возврат — после ночи
    n = g === 1 ? 1 : Math.max(1, n);
    if (m && el >= 1) n = Math.min(n, Math.max(3, el * ((S && S.ml || []).length >= 40 ? 5 : 3)));         // пока ученика не знаем, срок растёт не больше чем втрое
    if (n >= 3) n *= 1 + ((now % 97) / 97 - .5) * .12; n = Math.max(1, Math.min(365, Math.round(n)));
    const g0 = S && S.goal && S.goal.date; if (g0) { const left = dayN(new Date(g0 + "T12:00:00").getTime()) - dayN(now); if (left > 3 && n >= left) n = Math.max(1, left - 2) }       // к экзамену слово успевает вернуться
    return { s: r2(s) || .01, d: r2(d), n, due: morning(now, n), R, el, was: m }
  }
  function review(S, r, g, now, days, o) {
    now = now || Date.now(); const x = peek(S, r, g, now, o); if (x.was && x.el >= 1 && S) { const L = S.ml = S.ml || []; L.push([Math.min(3000, Math.round(x.el / x.was.s * 100)), g > 1 ? 1 : 0]); if (L.length > 400) L.splice(0, L.length - 400); if (L.length >= 40 && L.length % 10 === 0) tune(S) }
    r.s = x.s; r.d = x.d; r.lt = r.t = now; if (x.el >= 1 || !x.was) r.n = (r.n || 0) + 1; const n = days || x.n; r.due = days && days < 1 ? now + days * DAY : morning(now, Math.round(n)); r.b = boxOf(n); return x
  }
  /* личный множитель: при каком растяжении кривой ответы ученика вероятнее всего; мало ответов — держимся единицы */
  function tune(S) { let best = -1e9, bm = 1; for (let i = -20; i <= 20; i++) { const m = E(i * .05); let l = -P(Math.log(m) / .5, 2) / 2; S.ml.forEach(([x, ok]) => { const p = cl(Rt(x / 100 / m, 1), .02, .985); l += Math.log(ok ? p : 1 - p) }); if (l > best) { best = l; bm = m } } S.mf = r2(bm) }

  /* оценка по скорости: сравниваем ученика с ним самим; выбор из готовых ответов легче, чем вспомнить, поэтому «сразу» за него не ставим */
  function grade(S, kind, ok, ms, o) {
    o = o || {}; if (!ok) return 1; if (o.help) return 2; if (!(ms > 200) || ms > 9e4) return 3; const M = S.sp = S.sp || {}, L = Math.log(ms / Math.max(1, o.len || 1)), m = M[kind] || (M[kind] = [r2(L), 0]), z = L - m[0], n = m[1];
    m[1] = Math.min(999, n + 1); m[0] = Math.round((m[0] + (n < 12 ? z / (n + 1) : cl(z, -.6, .6) * .08)) * 1000) / 1000; if (n < 8) return 3; return z > .8 ? 2 : z < -.55 && !o.choice ? 4 : 3
  }
  /* когда пришло больше, чем успеть: сначала те, что вот-вот погаснут, а не давно забытые (так выбирал слова Lindsey 2014) */
  const order = (S, L, now) => { now = now || Date.now(); return L.map(([k, r]) => [k, r, Math.abs(recall(S, r, now, now) - .85)]).sort((a, b) => a[2] - b[2]).map(x => [x[0], x[1]]) };

  /* ---------- кривая: что вспоминание сделало со словом ---------- */
  const TX = { uk: { was: "пауза була", now: "тепер можна", d: n => n < 1 ? "менше дня" : `${n} ${pl(n, "день", "дні", "днів")}`, cv: "Скільки слово живе в пам'яті" }, ru: { was: "пауза была", now: "теперь можно", d: n => n < 1 ? "меньше дня" : `${n} ${pl(n, "день", "дня", "дней")}`, cv: "Сколько слово живёт в памяти" } };
  function pl(n, a, b, c) { const m = n % 10, h = n % 100; return m === 1 && h !== 11 ? a : m >= 2 && m <= 4 && (h < 10 || h >= 20) ? b : c }
  function curve(S, x, ru) {
    if (!x.was || x.el < 1) return ""; const T = TX[ru ? "ru" : "uk"], f = mf(S), a = x.el, b = x.n, t0 = x.el, t1 = Math.max(t0 * .8, Math.min(b, t0 * 4)), X = t => 6 + 288 * t / (t0 + t1), Y = p => 10 + 58 * (1 - p) / .3, path = (s, o, len, c) => { let q = ""; for (let i = 0; i <= 16; i++) { const t = len * i / 16; q += `${i ? "L" : "M"}${X(o + t).toFixed(1)} ${Math.min(68, Y(Rt(t, s))).toFixed(1)}` } return `<path d="${q}" pathLength="1" class="${c}"/>` };
    return `<figure class="mcv" aria-label="${T.cv}: ${T.was} ${T.d(a)}, ${T.now} ${T.d(b)}"><svg viewBox="0 0 300 74" aria-hidden="true"><path d="M6 69H294" class="ax"/>${path(x.was.s * f, 0, t0, "o")}${path(x.was.s * f, 0, t0 + t1, "g")}${path(x.s * f, t0, t1, "n")}<path d="M${X(t0).toFixed(1)} ${Math.min(68, Y(x.R)).toFixed(1)}V10" pathLength="1" class="u"/><circle cx="${X(t0).toFixed(1)}" cy="10" r="4.5"/></svg><figcaption><span>${T.was} ${T.d(a)}</span><b>${T.now} ${T.d(b)}</b></figcaption></figure>`
  }

  const api = { W, DAY, KEEP, R: Rt, get, recall, peek, review, tune, grade, order, curve, dayN, morning, boxOf, mf, _: { nextS, nextD, shortS, d0, ivl } };
  if (typeof module !== "undefined" && module.exports) { module.exports = api; return }
  root.SdMem = api;

  /* ---------- 🌌 небо памяти ---------- */
  const SK = {
    uk: { h: "Небо пам'яті", p: "Кожна зірка — твоє слово. Яскрава: згадаєш одразу. Тьмяна: ось-ось погасне.", now: "Зараз згадаєш", of: (a, b) => `≈ ${a} з ${b}`, at: n => n ? `Якщо не повторювати, через ${TX.uk.d(n)} згадаєш` : "Зараз згадаєш", go: n => `Запалити ${n} ${pl(n, "зірку", "зірки", "зірок")}`, all: "Сьогодні все горить", sl: "Подивитися в майбутнє", tap: "Торкнись зірки: побачиш слово.", more: p => `Твоя пам'ять тримає слова довше за середню: ×${p}. Тому Гроза питає рідше.`, less: p => `Тобі слова треба бачити трохи частіше за середнє (×${p}). Гроза вже це врахувала.`, sure: "згадаєш" },
    ru: { h: "Небо памяти", p: "Каждая звезда — твоё слово. Яркая: вспомнишь сразу. Тусклая: вот-вот погаснет.", now: "Сейчас вспомнишь", of: (a, b) => `≈ ${a} из ${b}`, at: n => n ? `Если не повторять, через ${TX.ru.d(n)} вспомнишь` : "Сейчас вспомнишь", go: n => `Зажечь ${n} ${pl(n, "звезду", "звезды", "звёзд")}`, all: "Сегодня всё горит", sl: "Посмотреть в будущее", tap: "Коснись звезды: увидишь слово.", more: p => `Твоя память держит слова дольше средней: ×${p}. Поэтому Гроза спрашивает реже.`, less: p => `Тебе слова нужно видеть чуть чаще среднего (×${p}). Гроза это уже учла.`, sure: "вспомнишь" }
  };
  const CSS = `.memc{padding:0;overflow:hidden;border:0;color:#fff;background:linear-gradient(180deg,#0A1230,#1E2F63 58%,#5C5488);position:relative}.memc canvas{display:block;width:100%;height:270px;touch-action:pan-y;cursor:pointer}.memc .hd{position:absolute;left:22px;right:22px;top:18px;pointer-events:none}.memc h2{font:700 clamp(23px,4.6vw,32px)/1.05 'Unbounded','Onest',sans-serif;letter-spacing:-.04em;margin:0 0 6px;color:#fff}.memc .hd p{margin:0;color:#CBD6F2;max-width:46ch;font-size:15.5px;text-shadow:0 1px 6px #0A1230}
.memc .ft{padding:14px 22px 20px;background:rgba(7,12,32,.5)}.memc .rw{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center}.memc .num{flex:1 1 240px;line-height:1.3;color:#D8E1F6}.memc .num b{display:block;font:700 25px/1.15 'Unbounded','Onest',sans-serif;letter-spacing:-.035em;color:#fff}.memc .btn{background:#F5C451;border-color:#F5C451;color:#1C2238;box-shadow:none}.memc .ok{font-weight:600;color:#9FF0D8}.memc label{display:block;margin:12px 0 0;font-weight:600;font-size:15px;color:#CBD6F2}.memc input[type=range]{-webkit-appearance:none;appearance:none;width:100%;height:34px;margin:2px 0 0;background:none;cursor:pointer}.memc input::-webkit-slider-runnable-track{height:8px;border-radius:8px;background:linear-gradient(90deg,#F5C451,#6E7FB8 60%,#323F70)}.memc input::-moz-range-track{height:8px;border-radius:8px;background:linear-gradient(90deg,#F5C451,#6E7FB8 60%,#323F70)}.memc input::-webkit-slider-thumb{-webkit-appearance:none;width:28px;height:28px;margin-top:-10px;border-radius:50%;background:#fff;border:0;box-shadow:0 2px 8px rgba(0,0,0,.4)}.memc input::-moz-range-thumb{width:28px;height:28px;border-radius:50%;background:#fff;border:0}.memc input:focus-visible{outline:3px solid #F5C451;outline-offset:2px;border-radius:12px}.memc .me{margin:12px 0 0;color:#CBD6F2;font-size:15px}
.memc .tip{position:absolute;transform:translate(-50%,-100%);background:#fff;color:#1C2238;border-radius:14px;padding:7px 13px;font-weight:700;line-height:1.25;text-align:center;pointer-events:none;max-width:230px;box-shadow:0 6px 20px rgba(0,0,0,.35);overflow-wrap:anywhere}.memc .tip small{display:block;font-weight:400;font-size:14px;color:#4A5370}.memc .tip[hidden]{display:none}
.mcv{margin:10px 0 0}.mcv svg{display:block;width:100%;max-width:420px;height:auto;margin:0 auto;overflow:visible}.mcv path{fill:none;stroke-width:3;stroke-linecap:round}.mcv .ax{stroke:rgba(255,255,255,.22);stroke-width:1.5}.mcv .o{stroke:#F08A7C}.mcv .g{stroke:rgba(255,255,255,.28);stroke-width:2;stroke-dasharray:.012 .02}.mcv .n{stroke:#7BE0C3;stroke-width:4}.mcv .u{stroke:#F5C451}.mcv circle{fill:#F5C451}.mcv .o,.mcv .u,.mcv .n{stroke-dasharray:1;stroke-dashoffset:1;animation:mcv .45s ease-out forwards}.mcv .u{animation-delay:.45s;animation-duration:.2s}.mcv .n{animation-delay:.65s;animation-duration:.7s}.mcv circle{opacity:0;animation:mcf .2s .6s forwards}@keyframes mcv{to{stroke-dashoffset:0}}@keyframes mcf{to{opacity:1}}.mcv figcaption{display:flex;justify-content:center;gap:16px;font-size:15px;color:#C3CEE8}.mcv figcaption b{color:#7BE0C3}@media(prefers-reduced-motion:reduce){.mcv *{animation:none!important;stroke-dashoffset:0!important;opacity:1!important}}`;
  const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0 };
  let C = null, box = null, A = [], ahead = 0, raf = 0, sel = null, seen = false, io = null;
  function sky(ctx) {
    C = ctx; box = document.getElementById("mem"); if (!box) return; if (!document.getElementById("memcss")) { const s = document.createElement("style"); s.id = "memcss"; s.textContent = CSS; document.head.append(s) }
    const S = C.S(), T = SK[C.ru() ? "ru" : "uk"], now = Date.now(); A = Object.entries(S.w).filter(([, r]) => r.b > 0).map(([k, r]) => { const h = hash(k); return { k, r, x: (h % 9973) / 9973, y: (Math.floor(h / 9973) % 9967) / 9967, z: (h >>> 5) % 100 / 100 } });
    box.hidden = A.length < 5; if (box.hidden) { stop(); return } ahead = 0; sel = null; const due = C.due().length, m = mf(S);
    box.innerHTML = `<canvas aria-hidden="true"></canvas><div class="tip" hidden></div><div class="hd"><h2>🌌 ${T.h}</h2><p>${T.p}</p></div><div class="ft"><div class="rw"><div class="num" aria-live="polite"><span></span><b></b></div>${due ? `<button class="btn" type="button">✨ ${T.go(due)}</button>` : `<span class="ok">✨ ${T.all}</span>`}</div><label>${T.sl}<input type="range" min="0" max="30" step="1" value="0"></label>${(S.ml || []).length >= 40 && Math.abs(m - 1) >= .12 ? `<p class="me">${(m > 1 ? T.more : T.less)(String(m).replace(".", ","))}</p>` : ""}</div>`;
    const cv = box.querySelector("canvas"), rg = box.querySelector("input"), b = box.querySelector(".btn"); if (b) b.onclick = () => C.go();
    rg.oninput = () => { ahead = +rg.value; tip(null); num(); draw(performance.now()) }; cv.onclick = e => { const q = cv.getBoundingClientRect(), w = q.width, h = q.height, x = e.clientX - q.left, y = e.clientY - q.top; let best = null, bd = 30; A.forEach(o => { const [px, py] = pos(o, w, h), d = Math.hypot(px - x, py - y); if (d < bd) { bd = d; best = o } }); tip(best); if (best && C.play) { const o = C.info(best.k); if (o) C.play(o.w) } };
    const H = box.querySelector(".hd").offsetHeight; if (H) { top = 18 + H + 14; cv.style.height = Math.max(270, top + 190) + "px" } num(); if (!io && root.IntersectionObserver) io = new IntersectionObserver(L => { seen = L[L.length - 1].isIntersecting; if (seen) loop() }); if (io) { io.disconnect(); io.observe(box) } draw(performance.now()) }
  let top = 92; const pos = (o, w, h) => [12 + o.x * (w - 24), top + o.y * (h - top - 24)];
  const Rof = o => recall(C.S(), o.r, Date.now() + ahead * DAY);
  function num() { const T = SK[C.ru() ? "ru" : "uk"], n = Math.round(A.reduce((a, o) => a + Rof(o), 0)), e = box.querySelector(".num"); e.firstChild.textContent = T.at(ahead); e.lastChild.textContent = T.of(n, A.length) }
  function tip(o) { sel = o; const e = box.querySelector(".tip"); if (!o) { e.hidden = true; return } const T = SK[C.ru() ? "ru" : "uk"], cv = box.querySelector("canvas"), [x, y] = pos(o, cv.clientWidth, cv.clientHeight), i = C.info(o.k) || {}; e.innerHTML = `<span lang="${C.tl()}"></span><small></small>`; e.firstChild.textContent = i.w || o.k; e.lastChild.textContent = `${i.w && C.tr(i) ? C.tr(i).split(/[;]/)[0] + " · " : ""}${T.sure}: ${Math.round(Rof(o) * 100)} %`; e.hidden = false; const hw = e.offsetWidth / 2 + 8; e.style.left = cl(x, hw, cv.clientWidth - hw) + "px"; e.style.top = Math.max(e.offsetHeight + 6, y - 12) + "px"; draw(performance.now()) }
  function draw(ts) {
    const cv = box && box.querySelector("canvas"); if (!cv || !cv.clientWidth) return; const w = cv.clientWidth, h = cv.clientHeight, dp = Math.min(2, devicePixelRatio || 1); if (cv.width !== Math.round(w * dp) || cv.height !== Math.round(h * dp)) { cv.width = Math.round(w * dp); cv.height = Math.round(h * dp) } const g = cv.getContext("2d"); g.setTransform(dp, 0, 0, dp, 0, 0); g.clearRect(0, 0, w, h);
    g.fillStyle = "#E9EEFB"; g.globalAlpha = .16; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 12) g.lineTo(x, h - 15 - 9 * Math.sin(x / 83) - 6 * Math.sin(x / 37 + 1)); g.lineTo(w, h); g.fill();
    const calm = matchMedia("(prefers-reduced-motion:reduce)").matches, big = cl(Math.sqrt(w * (h - top) / A.length) / 21, .42, 1.35);
    A.forEach((o, i) => { const p = Rof(o), v = P(cl((p - .5) / .47, 0, 1), 1.7), [x, y] = pos(o, w, h), tw = calm || v < .3 ? 1 : .82 + .18 * Math.sin(ts / 700 + i * 2.4), rad = (.9 + 1.9 * v + o.z * .5) * big, long = (o.r.s || 0) >= 30; if (v > .55 && big > .6) { g.globalAlpha = .16 * v * tw; g.fillStyle = long ? "#F5C451" : "#BFD0FF"; g.beginPath(); g.arc(x, y, rad * 3.2, 0, 7); g.fill() } g.globalAlpha = (.14 + .86 * v) * tw; g.fillStyle = v < .3 ? "#8FA0CC" : long ? "#FFDf8E" : "#fff"; g.beginPath(); g.arc(x, y, rad, 0, 7); g.fill(); if (v > .75 && o.z > (big < .7 ? .92 : .75)) { g.lineWidth = .8; g.strokeStyle = g.fillStyle; g.globalAlpha *= .6; g.beginPath(); g.moveTo(x - rad * 4, y); g.lineTo(x + rad * 4, y); g.moveTo(x, y - rad * 4); g.lineTo(x, y + rad * 4); g.stroke() } if (o === sel) { g.globalAlpha = 1; g.strokeStyle = "#F5C451"; g.lineWidth = 2; g.beginPath(); g.arc(x, y, 10, 0, 7); g.stroke() } }); g.globalAlpha = 1 }
  let last = 0; function loop() { if (raf || matchMedia("(prefers-reduced-motion:reduce)").matches) return; const f = ts => { if (!seen || !box || box.hidden || document.hidden) { raf = 0; return } raf = requestAnimationFrame(f); if (ts - last < (A.length > 900 ? 120 : 60)) return; last = ts; draw(ts) }; raf = requestAnimationFrame(f) }
  function stop() { seen = false }
  if (root.document) { addEventListener("resize", () => { if (box && !box.hidden && C) { tip(null); draw(performance.now()) } }); document.addEventListener("visibilitychange", () => { if (!document.hidden && seen) loop() }) }
  api.sky = sky; api._.stars = () => A.length;
  api.css = () => { if (!document.getElementById("memcss")) { const s = document.createElement("style"); s.id = "memcss"; s.textContent = CSS; document.head.append(s) } };
})(typeof window !== "undefined" ? window : globalThis);
