/* ⭕ Ободок круга (13.12): общий рисунок для уроков в круге (play.js) и страниц сайта в круге (Архив и др., site.js).
   SDR.art(Rx, R, O2x, O2y, band) → [неподвижный слой (внешний полупрозрачный круг, три грани ободка, бумага, иней), безель (деления, блик)].
   Классы и id (sd-gm-…) — те же, что у play.js: стили поворота делений (.sd-gm-bz) и блика (.sd-gm-gl) — в play.js и site.css. */
(function () {
  "use strict";
  if (window.SDR) return;
  let BAND = 78;
  let rnS = 7; const rn = () => (rnS = rnS * 16807 % 2147483647) / 2147483647;
  const ellD = (cx, cy, a, b) => `M${(cx - a).toFixed(1)} ${cy.toFixed(1)}a${a.toFixed(1)} ${b.toFixed(1)} 0 1 0 ${(2 * a).toFixed(1)} 0a${a.toFixed(1)} ${b.toFixed(1)} 0 1 0 ${(-2 * a).toFixed(1)} 0Z`;
  /* 13.12: ободок из трёх граней — внутренний скос (в тени), широкая лицевая грань, внешний скос (на свету); между гранями — мягкие тёмные переходы и светлая кромка */
  const FAC = [0, .17, .79, 1];
  /* профиль поперёк ободка (0 — у бумаги, 1 — снаружи): светлота граней и тёмные «долины» между ними; свет сверху — отдельным слоем */
  function facProf(k) {
    const sm = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t) };
    let L;
    if (k < FAC[1]) L = .44 + .42 * sm(0, FAC[1] * .8, k);                                   // внутренний скос: из тени к свету
    else if (k < FAC[2]) { const t = (k - FAC[1]) / (FAC[2] - FAC[1]); L = .80 + .14 * Math.sin(Math.PI * Math.min(1, t * 1.15)) - .10 * t }   // лицевая грань: чуть выпуклая
    else { const t = (k - FAC[2]) / (FAC[3] - FAC[2]); L = .99 - .42 * sm(.08, 1, t) }      // внешний скос: блик у кромки, к краю — в тень
    const g = Math.min(...[FAC[1], FAC[2]].map(f => Math.abs(k - f))), dip = Math.exp(-((g * BAND / 3.4) ** 2)) * .40;      // тёмный переход между гранями
    L = Math.max(0, L - dip);
    const mix = (a, b) => Math.round(a + (b - a) * L);
    return `rgb(${mix(70, 250)},${mix(90, 252)},${mix(122, 255)})`;
  }
  function facets(c, d, Rx, R) {
    const n = Math.round(BAND / 2), w = BAND / n; let s = "";
    for (let i = 0; i < n; i++) { const k = (i + .5) / n; s += `<path d="${ellD(c, d, Rx + BAND * k, R + BAND * k)}" fill="none" stroke="${facProf(k)}" stroke-width="${(w + .7).toFixed(2)}"/>` }
    s += `<path d="${ellD(c, d, Rx + BAND / 2, R + BAND / 2)}" fill="none" stroke="url(#sd-gm-lt)" stroke-width="${BAND}"/>`;      // свет сверху, тень снизу
    [FAC[1], FAC[2]].forEach(k => { s += `<path d="${ellD(c, d, Rx + BAND * k + 1.4, R + BAND * k + 1.4)}" fill="none" stroke="#FFFFFF" stroke-opacity=".55" stroke-width=".9"/>` });
    return s;
  }
  /* 13.12: второй, внешний ободок (меню сайта иконками, инструменты, доп. сведения) — отделён от основного утопленным желобом.
     15.12: между ними — средний ободок с таблицами-подсказками (tips.js): ti…to; меню сайта ушло на самый внешний (ri…ro) — по краям экрана его верх и низ уходят за экран, круг не сплющивается */
  const orb = (R, band) => { const g2 = Math.round(band * .16), tb = Math.round(Math.max(32, band * .46)), b2 = Math.round(Math.max(48, band * .72)), ti = R + band + g2, to = ti + tb, ri = to + g2;
    return { g2, b2, tb, ti, to, tm: ti + tb / 2, ri, ro: ri + b2, rm: ri + b2 / 2 } };
  function ringBand(E, r0, w, tint) {          // одна «лента» ободка: чуть выпуклая лицевая грань, свет сверху, светлая кромка внутри и тёмная снаружи
    const n = Math.max(8, Math.round(w / 2)), ww = w / n; let s = "";
    for (let i = 0; i < n; i++) { const k = (i + .5) / n, L = Math.min(1, .80 + .15 * Math.sin(Math.PI * k) - .06 * k), m = (a, b) => Math.round(a + (b - a) * L);
      s += `<path d="${E(r0 + w * k)}" fill="none" stroke="rgb(${m(tint[0], 250)},${m(tint[1], 252)},${m(tint[2], 255)})" stroke-width="${(ww + .7).toFixed(2)}"/>` }
    s += `<path d="${E(r0 + w / 2)}" fill="none" stroke="url(#sd-gm-lt)" stroke-width="${w}"/>`;
    s += `<path d="${E(r0 + 1)}" fill="none" stroke="#FFFFFF" stroke-opacity=".65" stroke-width="1"/><path d="${E(r0 + w - .6)}" fill="none" stroke="#6F84A0" stroke-opacity=".55" stroke-width="1.2"/>`;
    return s;
  }
  function orbArt(c, d, Rx, R) {
    const o = orb(R, BAND), dx = Rx - R, E = r => ellD(c, d, r + dx, r); let s = "";
    s += `<path d="${E(o.ro)}${E(R + BAND)}" fill="#D9E2EC" fill-rule="evenodd" filter="url(#sd-gm-sh)"/>`;
    [R + BAND + o.g2 / 2, o.to + o.g2 / 2].forEach(r => {          // желоба между ободками
      s += `<path d="${E(r)}" fill="none" stroke="#5D7290" stroke-opacity=".5" stroke-width="${o.g2 + 3}"/>`;
      s += `<path d="${E(r)}" fill="none" stroke="#22324D" stroke-opacity=".35" stroke-width="${o.g2 * .6}" filter="url(#sd-gm-gr2)"/>` });
    s += ringBand(E, o.ti, o.tb, [92, 112, 140]);                                        // средний ободок — таблицы-подсказки
    s += `<path d="${E(o.tm)}" fill="none" stroke="#5D7290" stroke-opacity=".08" stroke-width="${(o.tb * .5).toFixed(1)}" stroke-dasharray=".9 4.6"/>`;
    s += ringBand(E, o.ri, o.b2, [86, 104, 134]);                                         // внешний — меню сайта
    return s;
  }
  /* 15.12: насечки и метки каждого ободка — отдельным слоем, который поворачивается (SDR.turn) и остаётся там, где остановился.
     Насечки неровные (как шкала на кольце объектива) и 2–3 «камешка»-метки — по ним видно, на сколько ободок повернулся. */
  function ticks(c, d, r0, w, step, a0, a1, b0, b1, longEvery, irr) {
    let p = "", q = "";
    for (let i = 0, n = Math.round(360 / step); i < n; i++) {
      const L = i % longEvery === 0 || (irr && irr.includes(i)), A = i * step / 57.2958, s = Math.sin(A), co = -Math.cos(A);
      const r1 = r0 + w * (L ? b0 : a0), r2 = r0 + w * (L ? b1 : a1), seg = `M${(c + s * r1).toFixed(1)} ${(d + co * r1).toFixed(1)}L${(c + s * r2).toFixed(1)} ${(d + co * r2).toFixed(1)}`;
      if (L) q += seg; else p += seg }
    return [p, q];
  }
  function gem(c, d, r, deg, col, sz) {
    const A = deg / 57.2958, x = c + Math.sin(A) * r, y = d - Math.cos(A) * r;
    return `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${sz}" fill="${col}" stroke="#FFFFFF" stroke-width="1.2" stroke-opacity=".9"/>` +
      `<circle cx="${(x - sz * .3).toFixed(1)}" cy="${(y - sz * .35).toFixed(1)}" r="${(sz * .38).toFixed(1)}" fill="#FFFFFF" fill-opacity=".75"/>`;
  }
  function texArt(which, c, d, R) {            // which: n — ободок урока, m — средний (таблицы), x — внешний (разделы)
    const o = orb(R, BAND); let s = "", p, q;
    if (which === "m") {
      [p, q] = ticks(c, d, o.ti, o.tb, 3, .34, .66, .16, .84, 10, [4, 17, 23, 47, 61, 73, 88, 101, 109]);
      s += `<path d="${p}" stroke="#4E6585" stroke-opacity=".26" stroke-width="1.1"/><path d="${q}" stroke="#3E5677" stroke-opacity=".42" stroke-width="1.5"/>`;
      s += `<path d="${q}" stroke="#FFFFFF" stroke-opacity=".55" stroke-width=".8" transform="translate(.9 .9)"/>`;
      [8, 128, 248].forEach(a => { s += gem(c, d, o.tm, a, "#E3A33A", Math.max(2.6, o.tb * .11)) });
    } else if (which === "x") {
      [p, q] = ticks(c, d, o.ri, o.b2, 2.5, .40, .60, .24, .76, 12, [5, 19, 31, 50, 67, 83, 98, 115, 133]);
      s += `<path d="${p}" stroke="#4E6585" stroke-opacity=".22" stroke-width="1"/><path d="${q}" stroke="#3E5677" stroke-opacity=".36" stroke-width="1.6"/>`;
      s += `<path d="${q}" stroke="#FFFFFF" stroke-opacity=".5" stroke-width=".8" transform="translate(.9 .9)"/>`;
      [52, 172, 292].forEach(a => { s += gem(c, d, o.rm, a, "#3FA7B5", Math.max(2.8, o.b2 * .07)) });
    } else {
      [p, q] = ticks(c, d, R, BAND, 6, .58, .70, .52, .78, 5, [3, 11, 22, 37, 44, 52]);
      s += `<path d="${q}" stroke="#4E6585" stroke-opacity=".30" stroke-width="1.4"/><path d="${q}" stroke="#FFFFFF" stroke-opacity=".6" stroke-width=".8" transform="translate(.8 .8)"/>`;
      [100, 260].forEach(a => { s += gem(c, d, R + BAND * .62, a, "#D9625E", Math.max(2.8, BAND * .042)) });
    }
    return `<g fill="none" stroke-linecap="round">${s}</g>`;
  }
  function art(Rx, R, O2x, O2y, band) {
    BAND = band || BAND;   // неподвижное: полупрозрачный внешний круг, ободок со светом и тенью, бумага, иней; безель — отдельно (сдвиг штрихов = поворот)
    rnS = 7; const W_ = 2 * O2x + 40, H_ = 2 * O2y + 40, c = W_ / 2, d = H_ / 2, Ox = Rx + BAND, Oy = R + BAND;
    let ice = "";
    const crystal = (x, y, s, rot_) => { let p = ""; for (let k = 0; k < 6; k++) { const a = rot_ + k * Math.PI / 3, ex = x + Math.cos(a) * s, ey = y + Math.sin(a) * s;
        p += `M${x.toFixed(1)} ${y.toFixed(1)}L${ex.toFixed(1)} ${ey.toFixed(1)}`;
        const mx = x + Math.cos(a) * s * .55, my = y + Math.sin(a) * s * .55, b1 = a + .7, b2 = a - .7;
        p += `M${mx.toFixed(1)} ${my.toFixed(1)}l${(Math.cos(b1) * s * .32).toFixed(1)} ${(Math.sin(b1) * s * .32).toFixed(1)}M${mx.toFixed(1)} ${my.toFixed(1)}l${(Math.cos(b2) * s * .32).toFixed(1)} ${(Math.sin(b2) * s * .32).toFixed(1)}` }
      return `<path d="${p}"/>` };
    for (let i = 0; i < 64; i++) { const t = rn() * 6.2832, inner = i % 3 === 0, ax = inner ? Rx + 2 + rn() * 7 : Ox - 3 - rn() * 9, ay = inner ? R + 2 + rn() * 7 : Oy - 3 - rn() * 9;
      ice += crystal(c + Math.sin(t) * ax, d - Math.cos(t) * ay, 3 + rn() * (inner ? 4 : 7), rn() * 6) }
    const SV = cls => `<svg class="sd-l${cls ? " " + cls : ""}" width="${W_}" height="${H_}" viewBox="0 0 ${W_} ${H_}">`;
    const round = Math.abs(Rx - R) < 1, NR = round ? " sd-l-n sd-l-r" : "";      // 15.12: ровный круг — насечки и метки ободков поворачиваются (SDR.turn)
    /* 14.12: четыре слоя вместо одного рисунка — внешний ободок (sd-l-o), основной ободок (sd-l-i), бумага, иней (sd-l-i):
       при переходах ободки слегка поворачиваются и «дышат» в разные стороны, как кольца объектива, который наводит резкость (SDR.lens) */
    const base = `${SV("sd-l-o")}<defs>
      <radialGradient id="sd-gm-pp" cx="50%" cy="45%" r="55%"><stop offset="0" stop-color="#FCFDFF"/><stop offset=".82" stop-color="#F6F9FC"/><stop offset="1" stop-color="#E9EFF6"/></radialGradient>
      <radialGradient id="sd-gm-bd" cx="50%" cy="50%" r="50%"><stop offset="${(R / Oy).toFixed(3)}" stop-color="#C9D5E2"/><stop offset="${((R + BAND * .4) / Oy).toFixed(3)}" stop-color="#DFE7F0"/><stop offset="1" stop-color="#A9BACD"/></radialGradient>
      <linearGradient id="sd-gm-lt" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".38"/><stop offset=".45" stop-color="#FFFFFF" stop-opacity="0"/><stop offset=".62" stop-color="#1E2F4C" stop-opacity="0"/><stop offset="1" stop-color="#1E2F4C" stop-opacity=".22"/></linearGradient>
      <linearGradient id="sd-gm-hl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".75"/><stop offset=".5" stop-color="#FFFFFF" stop-opacity="0"/><stop offset="1" stop-color="#5B708C" stop-opacity=".25"/></linearGradient>
      <filter id="sd-gm-sh" x="-10%" y="-10%" width="120%" height="120%"><feDropShadow dx="0" dy="16" stdDeviation="16" flood-color="#1B2A44" flood-opacity=".30"/></filter>
      <filter id="sd-gm-in" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="5"/></filter>
      <filter id="sd-gm-fr" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="1.35" numOctaves="3" seed="9"/>
        <feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 8 -4.3"/></filter>
      <mask id="sd-gm-fm" maskUnits="userSpaceOnUse" x="0" y="0" width="${W_}" height="${H_}"><g fill="none" stroke="#fff" filter="url(#sd-gm-in)">
        <path d="${ellD(c, d, Ox - 6, Oy - 6)}" stroke-width="16"/><path d="${ellD(c, d, Rx + 5, R + 5)}" stroke-width="12"/></g></mask>
      <filter id="sd-gm-gr2" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="2.2"/></filter><clipPath id="sd-gm-pc"><path d="${ellD(c, d, Rx, R)}"/></clipPath></defs>
      <path d="${ellD(c, d, O2x, O2y)}${ellD(c, d, Ox + 2, Oy + 2)}" fill="#FFFFFF" fill-opacity=".2" fill-rule="evenodd"/>
      <path d="${ellD(c, d, O2x, O2y)}" fill="none" stroke="#FFFFFF" stroke-opacity=".55" stroke-width="1.2"/>
      ${orbArt(c, d, Rx, R)}</svg>${round ? `${SV("sd-l-o sd-l-m sd-l-r")}${texArt("m", c, d, R)}</svg>${SV("sd-l-o sd-l-x sd-l-r")}${texArt("x", c, d, R)}</svg>` : ""}${SV("sd-l-i")}
      <path d="${ellD(c, d, Ox, Oy)}" fill="url(#sd-gm-bd)" filter="url(#sd-gm-sh)"/>
      ${facets(c, d, Rx, R)}
      <path d="${ellD(c, d, Ox - .5, Oy - .5)}" fill="none" stroke="url(#sd-gm-hl)" stroke-width="2"/>
      <path d="${ellD(c, d, Rx + 1.5, R + 1.5)}" fill="none" stroke="#6F84A0" stroke-opacity=".75" stroke-width="1.4"/></svg>${SV("")}
      <path d="${ellD(c, d, Rx, R)}" fill="url(#sd-gm-pp)"/>
      <g clip-path="url(#sd-gm-pc)"><path d="${ellD(c, d, Rx + 3, R + 3)}" fill="none" stroke="#3E5677" stroke-opacity=".16" stroke-width="10" filter="url(#sd-gm-in)"/></g>
      <rect width="${W_}" height="${H_}" filter="url(#sd-gm-fr)" mask="url(#sd-gm-fm)" opacity=".6"/></svg>${SV("sd-l-i" + NR)}
      <g fill="none" stroke="#FFFFFF" stroke-width=".9" stroke-linecap="round" opacity=".85">${ice}</g>${round ? texArt("n", c, d, R) : ""}</svg>`;
    const bz = `${SV("sd-l-i" + NR)}<g fill="none">
      <path class="sd-gm-bz" d="${ellD(c, d, Rx + BAND * .25, R + BAND * .25)}" stroke="#5D7390" stroke-opacity=".42" stroke-width="5" stroke-dasharray="1.2 9.5"/>
      <path class="sd-gm-bz sd-gm-bz2" d="${ellD(c, d, Rx + BAND * .25, R + BAND * .25)}" stroke="#4E6585" stroke-opacity=".5" stroke-width="8" stroke-dasharray="1.6 105.3"/>
      <path class="sd-gm-bz" d="${ellD(c, d, Rx + BAND * .9, R + BAND * .9)}" stroke="#FFFFFF" stroke-opacity=".75" stroke-width="2.4" stroke-dasharray="0 21" stroke-linecap="round"/>
      <path class="sd-gm-gl" d="${ellD(c, d, Rx + BAND * .48, R + BAND * .48)}" stroke="#FFFFFF" stroke-width="${(BAND * .56).toFixed(1)}" stroke-linecap="round" pathLength="1000" stroke-dasharray="70 930" filter="url(#sd-gm-glf)"/></g>
      <defs><filter id="sd-gm-glf" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="7"/></filter></defs></svg>`;
    return [base, bz];
  }
  const bandFor = H => Math.round(Math.max(64, Math.min(80, H * .085)));
  /* 14.12: «объектив наводит резкость» — на переход страницы, верный ответ, смену упражнения: внутренний ободок с делениями и инеем
     поворачивается и чуть «дышит» в одну сторону, внешний — в другую. Слои — отдельные svg (sd-l-i / sd-l-o), движение — transform (без перерисовки) */
  (function () { if (document.getElementById("sd-lens-css")) return; const st = document.createElement("style"); st.id = "sd-lens-css";
    st.textContent = `.sd-l{position:absolute;left:0;top:0;display:block;transform-origin:50% 50%}
.sd-l+.sd-l{pointer-events:none}
html.sd-lens .sd-l-i{animation:sd-lens-i .95s cubic-bezier(.3,.62,.25,1)}
html.sd-lens .sd-l-o{animation:sd-lens-o .95s cubic-bezier(.3,.62,.25,1)}
html.sd-lens2 .sd-l-i{animation:sd-lens-i2 .95s cubic-bezier(.3,.62,.25,1)}
html.sd-lens2 .sd-l-o{animation:sd-lens-o2 .95s cubic-bezier(.3,.62,.25,1)}
@keyframes sd-lens-i{0%{transform:none}28%{transform:scale(1.008)}60%{transform:scale(.997)}82%{transform:scale(1.001)}100%{transform:none}}
@keyframes sd-lens-o{0%{transform:none}28%{transform:scale(.995)}60%{transform:scale(1.003)}100%{transform:none}}
@keyframes sd-lens-i2{0%{transform:none}28%{transform:scale(.993)}60%{transform:scale(1.004)}100%{transform:none}}
@keyframes sd-lens-o2{0%{transform:none}28%{transform:scale(1.005)}60%{transform:scale(.998)}100%{transform:none}}
.sd-l-n{rotate:var(--sdr-n,0deg)}.sd-l-m{rotate:var(--sdr-m,0deg)}.sd-l-x{rotate:var(--sdr-x,0deg)}
.sd-l-r{transition:rotate 1.25s cubic-bezier(.2,1.25,.35,1)}
html.sd-r-fast .sd-l-r{transition-duration:.7s}
@media (prefers-reduced-motion:reduce){.sd-l-r{transition:none}}
@media (prefers-reduced-motion:reduce){html.sd-lens .sd-l,html.sd-lens2 .sd-l{animation:none}}`;
    (document.head || document.documentElement).appendChild(st) })();
  let lensT = 0, lensD = 1;
  function lens(dir) {          // dir < 0 — назад: кольца крутятся в обратные стороны
    const R_ = document.documentElement, k = (dir == null ? (lensD = -lensD) : dir) < 0 ? "sd-lens2" : "sd-lens";
    R_.classList.remove("sd-lens", "sd-lens2"); void R_.offsetWidth; R_.classList.add(k); clearTimeout(lensT); lensT = setTimeout(() => R_.classList.remove(k), 1000);
  }
  /* 15.12 (просьба преподавателя): ободки поворачиваются на переходы и на ответы — каждый по-своему (по часовой «+» / против «−»),
     заметно, но не сильно, и остаются там, где остановились (угол помнится и между страницами — localStorage sd_rr).
     Какие два (или все три) ободка двигаются и куда — зависит от события и от вида упражнения: [ободок урока n, средний m, внешний x], градусы. */
  const TURN = {
    ok:    { gap: [14, -8, 0], pick: [12, 0, -6], match: [0, 10, -7], scene: [-14, 9, 0], cards: [0, -10, 6], text: [10, 0, -5], list: [9, -6, 0], def: [12, -7, 0] },
    bad:   { gap: [-5, 0, 4], pick: [0, -5, 4], match: [-5, 4, 0], scene: [5, 0, -4], cards: [4, -4, 0], text: [-4, 4, 0], list: [-4, 0, 3], def: [-5, 0, 4] },
    next:  { gap: [24, -14, 0], pick: [22, 0, -12], match: [0, -16, 10], scene: [-22, 0, 12], cards: [20, 12, 0], text: [18, -10, 6], list: [16, 0, -9], def: [24, -14, 9] },
    prev:  { def: [-20, 12, -7] },
    page:  { gap: [7, 0, -4], pick: [0, 6, -4], match: [6, -4, 0], scene: [-6, 4, 0], cards: [0, -6, 4], list: [7, 0, -4], def: [7, 0, -4] },
    pageb: { def: [-7, 0, 4] },
    done:  { def: [36, -20, 12] }
  };
  const RR = (() => { try { const o = JSON.parse(localStorage.getItem("sd_rr") || "{}"); return { n: (+o.n || 0) % 360, m: (+o.m || 0) % 360, x: (+o.x || 0) % 360 } } catch (e) { return { n: 0, m: 0, x: 0 } } })();
  const RMQ = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)");
  function rrPaint() { const s = document.documentElement.style; s.setProperty("--sdr-n", RR.n.toFixed(1) + "deg"); s.setProperty("--sdr-m", RR.m.toFixed(1) + "deg"); s.setProperty("--sdr-x", RR.x.toFixed(1) + "deg") }
  rrPaint();
  let rrT = 0, rrAt = 0;
  function turn(ev, kind) {
    if (RMQ && RMQ.matches) return; const T = TURN[ev]; if (!T) return; const D = T[kind] || T.def; if (!D) return;
    const now = Date.now(), fast = now - rrAt < 600; rrAt = now;          // частые события (быстрые ответы подряд) — короче и мягче, чтобы не «разматывало»
    const k = fast ? .6 : 1; RR.n += D[0] * k; RR.m += D[1] * k; RR.x += D[2] * k;
    document.documentElement.classList.toggle("sd-r-fast", fast); rrPaint();
    clearTimeout(rrT); rrT = setTimeout(() => { try { localStorage.setItem("sd_rr", JSON.stringify({ n: +(RR.n % 360).toFixed(1), m: +(RR.m % 360).toFixed(1), x: +(RR.x % 360).toFixed(1) })) } catch (e) { } }, 400);
  }
  window.SDR = { art, ellD, bandFor, orb, lens, turn, rr: () => Object.assign({}, RR) };
})();
