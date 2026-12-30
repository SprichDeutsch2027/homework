/* ⏱ Подсказка времени на ободке (25.12.2026, решение преподавателя: «урок ровно на час»; видит ТОЛЬКО преподаватель в видеоуроке).
   Подключает play.js (paceOn), когда страница урока открыта у преподавателя внутри meet.html; у ученика файл не загружается вовсе.
   Что делает: часы урока (meet.js, sdMeetClock) + обычное время каждого упражнения (pace.json, tools/kern_hear/pace.py) →
   что успеть и что пропустить, до какой минуты закончить каждую часть. Сама ничего не пропускает и не листает.
   Порядок важности — CORE (главное: слова, правило, говорение) и REST (запас, от нужного к необязательному). Прогноз пересчитывается
   каждые 5 с: темп этого урока (f) — сколько ушло на пройденное против обычного. Ошибка прогноза на Части 2 + 3 — в среднем ≈ 6 мин (29 уроков).
   Кнопка: серая — всё помещается; жёлтая «+N» — если делать всё, не хватит N минут; красная — не помещается уже и главное.
   Показывается только на частях урока с номерами 1.x / 2.x / 3.x и только для курсов из CORE (ЕПД, RSA, MSA — нет: мало данных или другой урок).
   Проверка: node tools/test/pace_test.js · python3 tools/test/meet_pace_audit.py */
(function () {
  "use strict";
  const STD_ = { core: "📌 2.1 2.5 1.1 1.5 1.9 3.3 1.3 2.4 2.3 3.2 3.1 3.4", rest: "П 1.7 1.8 2.12 2.13 1.2 2.8 1.6 2.6 3.5 2.0 2.2 3.6 3.7 3.9 3.13 3.10 3.8 1.4 2.9 2.7 2.10 3.11 1.11 1.10" };
  const CORE = { de: STD_, deS: STD_, en: STD_, enS: STD_, be: STD_,
    a: { core: "📌 2.1 2.2 1.1 1.5 3.1 3.2 3.3 2.4 1.3 3.5 1.9", rest: "П 1.2 2.5 3.4 1.6 2.8 3.7 2.3 3.6 2.0 2.6 1.4 2.7 2.9 2.10 1.11 1.10" },
    dtz: { core: "📌 2.1 2.4 1.1 1.5 3.1 3.2 3.3 1.2 2.5", rest: "П 1.3 2.2 3.5 3.6 2.6 1.6 3.4 3.7 1.7 2.3 1.4 2.8 2.9 2.7 2.10" } };
  /* 26.12 (преподаватель: «Исправить», по первым 6 урокам): 1.9 «Слово про меня» — главное (там ученик говорит больше всего), но не дольше 6 минут: потом строка «пора дальше»;
     1.10 и 1.11 — первые на пропуск: остаются, только если больше ничего пропускать не надо */
  /* 27.12 (пакет недельной перепроверки): 🎧 урока (1.7 / 1.8, 2.12 / 2.13) — первыми в запасе, сразу после П: раньше стояли в конце и ⏱ советовал пропускать их первыми (сделаны в 5 из 75 случаев) */
  const LIM = { "1.9": 6 }, LAST = ["1.10", "1.11"], SAME = { "3.21": "3.1" };
  const fam = slug => { const a = (String(slug).match(/^[a-z]+/) || [""])[0]; return a + (/_Starter_/.test(slug) ? "S" : "") };
  const END = 1;                                                       // минута на прощание и домашку
  const isEx = n => /^(П|📌|[1-3]\.\d{1,2})$/.test(n);

  /* ---------- расчёт (без страницы — его же проверяет pace_test.js) ----------
     X — упражнения урока по порядку [{n, part, name, spent (мин), cur}], pos — где мы; left — сколько минут осталось; was — что советовали успеть в прошлый раз */
  function plan(o) {
    const P = CORE[o.fam], D = o.data || {}, F = (D.fam || {})[o.fam] || {}, A = D.all || {}; if (!P) return null;
    const core = P.core.split(" "), ord = core.concat(P.rest.split(" ")), usual = n => Math.min(LIM[n] || 99, F[n] || A[n] || F[SAME[n]] || A[SAME[n]] || 3), rk = n => { if (/^[1-3]\.2[1-9]$/.test(n)) return core.length - .5; const i = ord.indexOf(n); return i < 0 ? 99 : i };      /* 25.12: x.21… — перенос из прошлого урока (tools/next_lesson.py): сразу после главного, иначе он снова останется непройденным */
    let a = 0, e = 0; o.X.forEach((x, i) => { if (i !== o.pos && x.spent >= .5) { a += Math.min(x.spent, 1.5 * usual(x.n)); e += usual(x.n) } });
    const f = Math.max(.7, Math.min(1.3, (a + 15) / (e + 15)));      // 26.12: одно затянувшееся упражнение темп не раздувает (было «+78»); проверено на 29 уроках: ошибка 5,7 мин
    /* впереди — всё после текущего, чего ещё не открывали (меньше полминуты); текущее — остаток его обычного времени */
    const Q = o.X.map((x, i) => ({ x, i })).filter(q => q.i >= o.pos && (q.i === o.pos || q.x.spent < .5)).map(q => {
      const now = q.i === o.pos, t = usual(q.x.n) * f; return { n: q.x.n, name: q.x.name, part: q.x.part, i: q.i, now, busy: now && q.x.spent >= .5, core: core.includes(q.x.n), usual: usual(q.x.n), spent: q.x.spent, t: now ? Math.max(q.x.spent >= .5 ? .5 : 0, t - q.x.spent) : t } });
    const need = Q.reduce((s, q) => s + q.t, 0), av = o.left - END, was = new Set(o.was || []), keep = new Set(); let sum = 0;
    Q.filter(q => q.busy).forEach(q => { keep.add(q); sum += q.t });
    Q.filter(q => !q.busy).sort((p, q) => rk(p.n) - rk(q.n)).forEach((q, i, S) => { if (LAST.includes(q.n) && S.some(z => !keep.has(z) && !LAST.includes(z.n))) return; if (sum + q.t <= av + (was.has(q.n) ? 2 : 0)) { keep.add(q); sum += q.t } });      // 2 мин запаса — чтобы список не прыгал
    const parts = {}; let t = 0; Q.forEach(q => { if (keep.has(q)) t += q.t; (parts[q.part] = parts[q.part] || { keep: [], skip: [], end: 0 })[keep.has(q) ? "keep" : "skip"].push(q); parts[q.part].end = t });
    const skip = Q.filter(q => !keep.has(q)), over = Math.round(need - av);
    return { f, need, left: o.left, over, st: !skip.length ? "ok" : skip.some(q => q.core) ? "bad" : "warn", keep: Q.filter(q => keep.has(q)), skip, parts, cur: Q.find(q => q.now) || null };
  }
  if (typeof window === "undefined") { module.exports = { plan, fam, CORE, LIM, LAST, isEx }; return }

  const X = () => window.__gm && window.__gm.std, M = () => { try { return window.parent !== window && window.parent.sdMeetClock || null } catch (e) { return null } };
  const isT = () => { try { return window.parent.sdMeet.role === "t" } catch (e) { return false } };
  const SLUG = (location.pathname.match(/\/lessons\/([^/]+)\//) || [])[1] || "", PART = +((location.pathname.match(/\/part(\d)\.html$/) || [])[1] || 0), FAM = fam(SLUG);
  if (!isT() || !SLUG || !PART || !CORE[FAM] || window.SdPace) return;
  const BASE = ((document.currentScript && document.currentScript.src) || "").replace(/pace\.js(\?.*)?$/, "") || "/homework/";
  const uk = () => { try { return localStorage.getItem("wr_ui_l") !== "ru" } catch (e) { return true } };
  const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const T = () => uk() ? { b: "Час уроку (бачиш лише ти)", left: m => `Залишилось ${m} хв`, ok: "Усе, що попереду, встигаємо.", warn: n => `Якщо робити все — не вистачить ≈ ${n} хв.`, bad: "Усе головне вже не вміщується.", part: (p, m) => `Частина ${p} — до ${m}-ї хвилини`, partL: p => `Частина ${p}`, skip: "Пропустити:", keep: "Встигнути:",
      slow: (n, a, b) => `${n} триває ${a} хв, зазвичай ${b}.`, foot: n => `За середнім часом ${n} ваших уроків; похибка — кілька хвилин.`, toast: (n, k) => `⏱ ${n} можна пропустити — щоб устигнути ${k}`, lim: (n, m, k) => `⏱ ${n} триває вже ${m} хв — час іти далі${k ? ", щоб устигнути " + k : ""}`, over: "Час уроку минув", wait: "Підказка з'явиться, коли піде час уроку." }
    : { b: "Время урока (видишь только ты)", left: m => `Осталось ${m} мин`, ok: "Всё, что впереди, успеваем.", warn: n => `Если делать всё — не хватит ≈ ${n} мин.`, bad: "Всё главное уже не помещается.", part: (p, m) => `Часть ${p} — до ${m}-й минуты`, partL: p => `Часть ${p}`, skip: "Пропустить:", keep: "Успеть:",
      slow: (n, a, b) => `${n} идёт ${a} мин, обычно ${b}.`, foot: n => `По среднему времени ${n} ваших уроков; ошибка — несколько минут.`, toast: (n, k) => `⏱ ${n} можно пропустить — чтобы успеть ${k}`, lim: (n, m, k) => `⏱ ${n} идёт уже ${m} мин — пора дальше${k ? ", чтобы успеть " + k : ""}`, over: "Время урока вышло", wait: "Подсказка появится, когда пойдёт время урока." };

  let data = null, other = {}, R = null, last = 0, told = new Set(), lastEx = "", ld = {};
  fetch(BASE + "pace.json").then(r => r.ok ? r.json() : null).then(j => { data = j; tick() }).catch(() => { });
  /* состав других частей урока: номера упражнений — из их страниц (только текст страницы, скрипты не запускаются) */
  [1, 2, 3].filter(p => p !== PART).forEach(p => { fetch(`part${p}.html`).then(r => r.ok ? r.text() : "").then(h => {
    const d = new DOMParser().parseFromString(h.replace(/(src|href|srcset)="data:[^"]*"/g, "").replace(/<(script|style)\b[\s\S]*?<\/\1>/gi, ""), "text/html"), A = [];
    d.querySelectorAll(".page>.rule,.page>.ex").forEach(x => { if (x.classList.contains("lx-ghost")) return; const n = x.classList.contains("rule") ? "📌" : ((x.querySelector("h2 .num") || {}).textContent || "").trim(); if (isEx(n)) A.push({ n, part: p, name: nameOf(x) }) });
    other[p] = A; tick() }).catch(() => { other[p] = [] }) });
  function nameOf(x) { const h = x.querySelector("h2"); return h ? [...h.childNodes].filter(n => n.nodeType === 3).map(n => n.data).join(" ").replace(/\s+/g, " ").trim() : "" }
  const KEY = c => "sd_pace_" + c.id;                                  // сколько минут шло каждое упражнение этого урока — на вкладку, до следующего урока
  function load(c) { if (ld.id === c.id && ld.les === SLUG) return ld; let o = null; try { o = JSON.parse(sessionStorage.getItem(KEY(c))) } catch (e) { } ld = o && o.les === SLUG ? o : { les: SLUG, s: {}, k: [] }; ld.id = c.id; return ld }
  function save(c) { try { sessionStorage.setItem(KEY(c), JSON.stringify(ld)) } catch (e) { } }

  function tick() {
    const x = X(), clk = M(), c = clk && clk.get(); if (!x || !data || !isT()) return; const now = Date.now(), g = x.G[x.cur()]; if (!g) return;
    if (!c || !c.id || !c.ms) { R = null; return paint() }
    const L = load(c); if (last && clk.air() && isEx(g.num)) { const k = PART + "|" + g.num; L.s[k] = (L.s[k] || 0) + Math.min(now - last, 90e3) / 6e4 } last = now;
    const mine = x.G.map((q, i) => ({ n: q.num, part: PART, name: q.name, gi: i })).filter(q => isEx(q.n)), all = [1, 2, 3].flatMap(p => p === PART ? mine : other[p] || []);
    let pos = all.findIndex(q => q.gi === x.cur()); if (pos < 0) pos = all.findIndex(q => q.part === PART && q.gi > x.cur()); if (pos < 0) return;
    all.forEach(q => { q.spent = L.s[q.part + "|" + q.n] || 0 });
    R = plan({ fam: FAM, data, X: all, pos, left: (c.lm * 6e4 - c.ms) / 6e4, was: L.k }); if (R) { R.ms = c.ms; R.lm = c.lm; L.k = R.keep.map(q => q.n) } save(c); paint();
    if (R && LIM[g.num] && R.left > END && (L.s[PART + "|" + g.num] || 0) >= LIM[g.num] && !L.d) { L.d = 1; save(c); toast(T().lim(g.num, LIM[g.num], best())) }
    if (R && g.num !== lastEx && Object.keys(other).length === 2) { lastEx = g.num; note(g.num, c) }
  }
  const best = () => R.keep.filter(q => q.core && !q.now).slice(-3).map(q => q.n).join(", ");
  /* открыли упражнение, которое лучше пропустить, — короткая строка внизу (один раз на упражнение); что посоветовали — в журнал урока */
  function note(n, c) {
    const s = R.skip.find(q => q.now); try { window.parent.sdBox && window.parent.sdBox.on() && window.parent.sdBox.ev({ t: Date.now(), page: location.pathname.split("/").slice(-2).join("/"), ev: "pace", ex: n, left: Math.round(R.left), over: R.over, st: R.st, skip: R.skip.map(q => q.n).slice(0, 20) }) } catch (e) { }
    if (!s || c.ms < 3 * 6e4 || R.over < 3 || R.left <= END || told.has(n)) return; told.add(n);
    const k = best(); if (k) toast(T().toast(n, k));
  }
  function toast(s) { let t = document.querySelector(".sd-pace-t"); if (!t) { t = document.createElement("div"); t.className = "sd-pace-t"; t.setAttribute("role", "status"); document.body.appendChild(t) }
    t.textContent = s; { const w = t.offsetWidth, h = t.offsetHeight, V = vids(), x = (innerWidth - w) / 2; t.style.top = ([18, innerHeight - h - 18, innerHeight - h - 90].find(y => !hit(x, y, w, h, V)) || 18) + "px" }
    t.classList.add("on"); clearTimeout(t._t); t._t = setTimeout(() => t.classList.remove("on"), 7000) }

  const badge = () => R && R.st !== "ok" && R.over > 0 ? "+" + R.over : "";
  function paint() { document.querySelectorAll("[data-pace]").forEach(b => { const st = R ? R.st : "", v = badge(); if (b.dataset.pace !== st) b.dataset.pace = st; if ((b.dataset.pv || "") !== v) b.dataset.pv = v }) }
  function html() {
    const t = T(); if (!R) return `<b class="sd-gm-pt">⏱</b><p>${t.wait}</p>`;
    const el = R.ms / 6e4, ch = (q, s) => `<span class="sd-pc${s ? " s" : ""}${q.now ? " n" : ""}" title="${esc(q.name)} · ≈ ${Math.max(1, Math.round(q.usual))}">${esc(q.n)}</span>`, c = R.cur;
    if (R.left <= 0) return `<b class="sd-gm-pt">⏱ ${t.over}</b>`;
    let h = `<b class="sd-gm-pt">⏱ ${t.left(Math.ceil(R.left))}</b><p>${R.st === "ok" ? t.ok : R.st === "bad" ? t.bad : t.warn(Math.max(1, R.over))}${c && c.spent > c.usual * 1.6 && c.spent > c.usual + 1.5 ? " " + t.slow(esc(c.n), Math.round(c.spent), Math.max(1, Math.round(c.usual))) : ""}</p>`;
    Object.keys(R.parts).sort().forEach(p => { const z = R.parts[p]; h += `<div class="sd-pp"><i>${z.keep.length ? t.part(p, Math.min(R.lm, Math.round(el + z.end))) : t.partL(p)}</i>${z.keep.length ? `<div>${t.keep} ${z.keep.map(q => ch(q)).join("")}</div>` : ""}${z.skip.length ? `<div class="k">${t.skip} ${z.skip.map(q => ch(q, 1)).join("")}</div>` : ""}</div>` });
    return h + `<small class="sd-pf">${t.foot(Object.values(data.n || {}).reduce((a, b) => a + b, 0))}</small>`;
  }
  /* окна видео лежат поверх страницы урока — окошко и строку ставим туда, где они их не закрывают */
  function vids() { try { const f = window.frameElement.getBoundingClientRect(); return [...window.parent.document.querySelectorAll(".mt-dock .mt-me,.mt-dock .mt-them,.mt-dock .mt-rem,.mt-dock video")].map(e => e.getBoundingClientRect()).filter(r => r.width > 40 && r.height > 30).map(r => ({ l: r.left - f.left, t: r.top - f.top, r: r.right - f.left, b: r.bottom - f.top })) } catch (e) { return [] } }
  const hit = (x, y, w, h, V) => V.reduce((m, v) => Math.max(m, Math.max(0, Math.min(x + w, v.r) - Math.max(x, v.l)) * Math.max(0, Math.min(y + h, v.b) - Math.max(y, v.t))), 0);
  function place(rb) {
    const el = document.querySelector(".sd-gm-pop"); if (!el || el.hidden || (window.sdRing || {}).flat) return;      /* 30.12: между полосами место ставит play.js popDock */ const w = el.offsetWidth, h = el.offsetHeight, V = vids(), b = rb.getBoundingClientRect(), W = innerWidth, H = innerHeight;
    const y = v => Math.max(10, Math.min(H - h - 10, v)), y0 = y(b.top - 20), low = V.length ? Math.max(...V.map(v => v.b)) + 10 : y0, C = [[b.right + 12, y0], [W - w - 10, y0], [W - w - 10, y(b.bottom + 12)], [b.left - w - 12, y0], [b.left - w - 12, y(low)], [W - w - 10, y(low)], [10, y0], [10, y(low)]].filter(c => c[0] >= 0 && c[0] + w <= W);
    const best = C.map((c, i) => ({ c, k: hit(c[0], c[1], w, h, V) * 10 + hit(c[0], c[1], w, h, [{ l: b.left, t: b.top, r: b.right, b: b.bottom }]) * 100 + i })).sort((p, q) => p.k - q.k)[0]; if (best) { el.style.left = best.c[0] + "px"; el.style.top = best.c[1] + "px" }
  }
  const css = document.createElement("style"); css.textContent = `[data-pace="warn"].sd-gm-rb,[data-pace="warn"] em{background:linear-gradient(#FFF6DC,#FBE3A4)!important;border-color:#D9A72E!important}[data-pace="bad"].sd-gm-rb,[data-pace="bad"] em{background:linear-gradient(#FFE9E6,#F7C3BC)!important;border-color:#CC5A4B!important}
[data-pace][data-pv]:not([data-pv=""])::after{content:attr(data-pv);position:absolute;right:-7px;top:-7px;min-width:20px;padding:3px 4px;border-radius:10px;background:#34507A;color:#fff;font:600 11px/1 "Onest",system-ui,sans-serif;text-align:center}.sds-t[data-pace]{position:relative}.sds-t[data-pace][data-pv]::after{right:8px;top:12px}
.sd-pp{margin:9px 0 0}.sd-pp i{font-style:normal;font-weight:600;display:block;margin:0 0 3px}.sd-pp .k{color:#6B7684;margin-top:3px}.sd-pc{display:inline-block;margin:2px 3px 2px 0;padding:2px 7px;border-radius:9px;background:#E6F3EC;color:#1D5B4B;font-weight:600;font-size:14px}.sd-pc.s{background:#EFF2F6;color:#6B7684;text-decoration:line-through}.sd-pc.n{box-shadow:0 0 0 2px #7357F6}.sd-pf{display:block;margin-top:10px;color:#6B7684;font-size:12.5px}
.sd-pace-t{position:fixed;left:50%;top:18px;translate:-50% -12px;z-index:1201;max-width:min(520px,92vw);padding:9px 16px;border-radius:14px;background:rgba(28,34,56,.92);color:#fff;font:14px/1.4 "Onest",system-ui,sans-serif;opacity:0;pointer-events:none;transition:opacity .25s,translate .25s}.sd-pace-t.on{opacity:1;translate:-50% 0}`; document.head.appendChild(css);
  setInterval(tick, 5000);
  window.SdPace = { tool: popShow => ({ ico: "⏱", t: T().b, pace: R ? R.st : "", pv: badge(), fn: rb => { tick(); popShow(rb, html(), 300); place(rb) } }), tick, st: () => R, _ld: () => ld, on: () => isT() };
  document.dispatchEvent(new CustomEvent("sd:pace"));
})();
