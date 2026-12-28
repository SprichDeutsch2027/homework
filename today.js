/* Sprich Deutsch · ☀ «Сьогодні» (24.12.2026) — одна кнопка вместо выбора из семи тренировок. С 27.12.2026 показывает её вход home.js, здесь — только план и шаги.
   Сама собирает день: 1) пора вспомнить (грім) → 2) новые слова: сначала последние уроки, доска, Корзинка, потом путь уровня → 3) 🔥 Кузня: формы (повторить или следующая семья).
   Время — 5, 10, 20 или 30 минут; в плане ещё 🏮 «Фонари» (lp) и ☎ «Разговор» (tk), 💎 «Кристалл» (kr). План дня — S.td = {d: день, m, at, st: [{k, ids | sh, n}]}; сделано — считается по самим словам, поэтому выход посреди дела ничего не теряет.
   Новичок (ни одного слова) сначала выбирает уровень; прошёл «Мій запас» — уровень берётся оттуда. */
(function () {
  "use strict";
  if (window.SdToday) return;
  let C = null, busy = 0; const S = () => C.S();
  const CAP = { 5: { due: 15, neu: 5 }, 10: { due: 30, neu: 10 }, 20: { due: 60, neu: 20 }, 30: { due: 90, neu: 30 } }, mins = () => CAP[S().tm] ? S().tm : 10;
  const fgN = (sh, at) => Object.entries((S().fg || {}).w || {}).filter(([k, r]) => k[0] === sh && (r.t || 0) >= at).length;
  const one = x => /^(lp|tk|kr)$/.test(x.k), dn = (x, at) => one(x) ? x.ok ? 1 : 0 : x.k === "due" ? x.ids.filter(k => !C.isDue(k)).length : x.k === "fg" ? Math.min(x.n, fgN(x.sh, at)) : x.ids.filter(k => C.known(k)).length, tot = x => one(x) ? 1 : x.k === "fg" ? x.n : x.ids.length;
  async function plan(m) { const o = CAP[m], due = C.due().slice(0, o.due), st = []; if (due.length) st.push({ k: "due", ids: due }); const day0 = Math.floor(Date.now() / 864e5); if (C.lampN && C.lampN() > 1 && (m > 5 || day0 % 2)) st.push({ k: "lp" }); const f = await C.fresh(C.per ? Math.min(o.neu, C.per()) : o.neu); if (f.own.length) st.push({ k: "ls", ids: f.own }); if (f.path.length) st.push({ k: "neu", ids: f.path }); if (C.krist && C.tl() === "de" && (m > 5 || day0 % 2)) st.push({ k: "kr" });      // 💎 те же слова в разных ситуациях — с правилом
    if (window.SdForge) { const F = SdForge, d = ["v", "n", "r"].find(k => F.due(k).length), day = Math.floor(Date.now() / 864e5), order = [["v", "n", "r"], ["n", "v", "r"], ["v", "r", "n"], ["r", "v", "n"]][day % 4]; if (d) st.push({ k: "fg", sh: d, rev: 1, n: Math.min(14, F.due(d).length) }); if (!d || m > 9) for (const k of order) { if (k === d) continue; const l = await F.left(k); if (l) { st.push({ k: "fg", sh: k, n: Math.min(l.n, m < 10 ? 3 : l.n) }); break } } }
    /* 🌳 Сад слов: полить, что пора; через день — новое дерево (5 минут — только полив, если нет форм) */
    if (window.SdGarden) { const G = SdGarden, d = G.due().length, day = Math.floor(Date.now() / 864e5); if (d && (m > 5 || !st.some(x => x.k === "fg"))) st.push({ k: "fg", sh: "t", rev: 1, n: Math.min(14, d) }); else if (m > 9 && (m > 10 || day % 2)) { const l = await G.left(); if (l) st.push({ k: "fg", sh: "t", n: Math.min(m > 10 ? 9 : 5, l.n) }) } }
    if (C.talk && st.length && (m > 5 || !(day0 % 2))) st.push({ k: "tk" });      // ☎ день заканчивается разговором
    return { d: C.day(), tl: C.tl(), m, at: Date.now(), st } }
  const live = () => { const p = S().td; return p && p.d === C.day() && p.m === mins() && p.st.length ? p : null };
  /* вход (home.js): новичок без слов — true; info — где мы в плане дня; run — следующий шаг */
  const fresh = () => { if (Object.keys(S().w).length || S().goal.set) return false; const v = C.voc(); if (v && v.lv) { S().goal.set = 1; S().goal.lv = v.lv; C.level(v.lv); return false } return true };
  const info = () => { const P = live(); if (!P) return { i: 0, n: 0 }; const D = P.st.map(x => dn(x, P.at) >= tot(x)), i = D.indexOf(false); return { i: i < 0 ? D.length : i, n: D.length, done: i < 0, on: i > 0 || P.st.some(x => dn(x, P.at)) } };
  async function run() { if (busy) return; busy = 1; try { let P = live(); if (P && info().done) P = S().td = null; if (!P) { await C.ready(); P = await plan(mins()); S().td = P; C.save() } if (!P.st.length) return C.home(); step(P) } finally { busy = 0 } }
  function step(P) { const i = P.st.findIndex(x => dn(x, P.at) < tot(x)); if (i < 0) return C.home(); const x = P.st[i], back = () => C.home(), ok = () => { x.ok = 1; C.save(); C.home() }; if (x.k === "lp") return C.lamps(ok); if (x.k === "kr") return C.krist(ok); if (x.k === "tk") return C.talk(ok);
    if (x.k === "due") return SdGroza.thunder(x.ids.filter(k => C.isDue(k)), { back }); if (x.sh === "t") return SdGarden.start({ rev: x.rev, n: x.n - dn(x, P.at), back }); if (x.k === "fg") return SdForge.start({ k: x.sh, rev: x.rev, n: x.n - dn(x, P.at), back }); return SdGroza.go(x.ids.filter(k => !C.known(k)), back) }
  window.SdToday = { init: x => { C = x }, run, info, fresh, plan, CAP, mins, _: { dn, tot } };
})();
