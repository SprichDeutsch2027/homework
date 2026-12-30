/* ❄ Иней урока (25.12.2026, преподаватель): «от количества ошибок на внутреннем ободке вокруг видеоокон и упражнений нарастает иней — чем больше
   ошибок, тем больше инея и сосулек»; «чем больше незнакомых слов на самом крайнем ободке, тем заснеженнее он становится».
   • Внутренний круг (бумага, sdRing.R): уровень = число ошибок за урок сегодня. Ошибку сообщает play.js oops() → событие «sd:oops» {k}.
     Счёт — на весь урок (все части), на день: localStorage sd_rime {k: "<урок>|<день>", n}. В видеоуроке счёт ведёт ученик, у преподавателя — тот же
     (gm {rm: {n}} → {rmq: 1} — запрос); без видео — свой.
   • Верный ответ (play.js rimeOk → «sd:good» {k}) — иней тает: два верных снимают одну ошибку, с сосулек падают капли; солнце справа вверху светлее и желтее
     (верный +1, ошибка −2). Преподаватель, 25.12: «если потом правильные ответы, то иней пропадает и сосульки тают, и солнышко светлее и желтее».
   • Внешний полупрозрачный круг (SDR.orb.ro … sdRing.Ro2): уровень = сколько надписей лежит на ободке (mn.js icDraw → событие «mn:rim» {n}).
   • Без круга (телефон, стандартный вид): снег сверху на карточке упражнения, сосульки — под ней.
   Рисунок — один canvas на круг, перерисовывается только когда уровень или размер меняется (рост ≈ 1,8 с); между изменениями ничего не считается,
   искры — по одной раз в 2,6 с. Всё под текстом и кнопками (z-index 0, pointer-events none). prefers-reduced-motion — без роста и искр. Печать — нет. */
(function () {
  "use strict";
  if (window.sdRime || !document.querySelector(".page")) return;
  const RM = !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches), PI2 = Math.PI * 2, DEG = Math.PI / 180;
  const css = document.createElement("style"); css.id = "sd-rime-css";
  css.textContent = `.sd-rime{position:fixed;left:0;top:0;pointer-events:none;z-index:0}.sd-rime :is(canvas,img){position:absolute;left:0;top:0;display:block;max-width:none}
.sd-rime.rect{position:absolute;z-index:3}.sd-rime.rect.flat{position:fixed;z-index:1}
.sd-rime i{position:absolute;width:var(--z,12px);height:var(--z,12px);margin:calc(var(--z,12px)/-2);opacity:0;background:radial-gradient(circle,#fff 0 20%,rgba(255,255,255,0) 62%);transform:scale(.4);transition:opacity .5s ease,transform .5s ease}.sd-rime i.on{opacity:.95;transform:scale(1) rotate(28deg)}
.sd-rime i::after{content:"";position:absolute;inset:-30%;background:#fff;clip-path:polygon(50% 0,54% 46%,100% 50%,54% 54%,50% 100%,46% 54%,0 50%,46% 46%)}
.sd-rime b{position:absolute;width:5px;height:7px;margin:0 -2.5px;border-radius:50% 50% 50% 50%/62% 62% 38% 38%;background:linear-gradient(160deg,#fff,#A9D3F2 60%,#7DB6E2);box-shadow:0 0 3px rgba(90,150,200,.5);animation:sdDrop 1.25s cubic-bezier(.5,0,.9,.6) var(--d,0s) both}
@keyframes sdDrop{0%{opacity:0;transform:scale(.3)}22%{opacity:1;transform:none}85%{opacity:.9}100%{opacity:0;transform:translateY(var(--f,120px)) scale(.8,1.25)}}
.sd-sun{position:fixed;z-index:-1;left:94.5vw;top:11vh;width:0;height:0;pointer-events:none}
html.gm-ring .sd-sun{z-index:0}.sd-sun i{position:absolute;border-radius:50%;opacity:0;transition:opacity 2.4s ease}
.sd-sun .h{width:120vmax;height:120vmax;margin:-60vmax;background:radial-gradient(circle,rgba(255,228,140,.85) 0,rgba(255,236,170,.55) 14%,rgba(255,243,205,.34) 32%,rgba(255,248,225,0) 62%)}
.sd-sun .p{width:17vmin;height:17vmin;margin:-8.5vmin;background:radial-gradient(circle,#fff 0 24%,rgba(255,250,236,.75) 34%,rgba(255,246,222,0) 70%)}
.sd-sun .y{width:19vmin;height:19vmin;margin:-9.5vmin;background:radial-gradient(circle,#FFFDE8 0,#FFF0A3 20%,#FFD94F 34%,rgba(255,205,70,.55) 42%,rgba(255,210,90,0) 70%)}
@media print{.sd-rime,.sd-sun{display:none!important}}@media (prefers-reduced-motion:reduce){.sd-rime i,.sd-rime b{display:none}}`;
  document.head.appendChild(css);

  /* ---------- число ошибок ---------- */
  const LES = location.pathname.split("/").filter(Boolean).slice(-2).join("/").replace(/\/part\d+\.html$/, ""), day = () => { const d = new Date(); return d.getFullYear() + "-" + (d.getMonth() + 1) + "-" + d.getDate() };
  const key = () => LES + "|" + day();
  let N = 0, U = 0, W = 0, seen = new Set(), auth = false;           // seen — какие ошибки уже посчитаны (перезагрузка и ответ, пришедший второй раз, не прибавляют); auth — у преподавателя: счёт пришёл от ученика
  const hash = s => { let h = 5381; for (let i = 0; i < s.length; i++) h = (h * 33 ^ s.charCodeAt(i)) >>> 0; return h.toString(36) };
  const load = () => { try { const o = JSON.parse(localStorage.getItem("sd_rime") || "null"); if (!o || o.k !== key()) return 0; (o.s || []).forEach(x => seen.add(x)); U = Math.max(0, Math.min(400, +o.u || 0)); return Math.max(0, Math.min(999, +o.n || 0)) } catch (e) { return 0 } };
  const save = () => { try { localStorage.setItem("sd_rime", JSON.stringify({ k: key(), n: N, u: U, s: [...seen].slice(-900) })) } catch (e) { } };
  const role = () => { try { return window.siteMN && window.siteMN.role ? window.siteMN.role() : "s" } catch (e) { return "s" } };
  const inMeet = () => { try { return window.parent !== window && /meet\.html$/.test(window.parent.location.pathname) } catch (e) { return false } };
  const tell = d => { try { document.dispatchEvent(new CustomEvent("gm:send", { detail: d })) } catch (e) { } };
  const rmMsg = () => ({ rm: { n: N, u: U } }), mineCnt = () => !(inMeet() && role() === "t" && auth);      // в видеоуроке считает страница ученика (ответы общие) — счёт придёт от неё
  const kept = () => { if (!inMeet() || role() !== "t") save(); if (inMeet() && role() !== "t") tell(rmMsg()); go() };
  N = inMeet() ? 0 : load();
  setTimeout(() => { if (inMeet()) { if (role() === "t") tell({ rmq: 1 }); else { { const n0 = N; N = Math.max(n0, load()) } tell(rmMsg()); go() } } }, 1500);
  document.addEventListener("sd:oops", e => {
    const k = hash(String(e.detail && e.detail.k || "")); if (seen.has(k)) return; seen.add(k);
    if (!mineCnt()) return; N++; U = Math.max(0, U - 2); kept() });
  document.addEventListener("sd:good", e => {
    const k = hash("+" + String(e.detail && e.detail.k || "")); if (seen.has(k)) return; seen.add(k);
    if (!mineCnt()) return; if (N > 0) { N = Math.max(0, N - .5); melt() } U = Math.min(400, U + 1); kept() });
  document.addEventListener("gm:recv", e => { const m = e.detail || {};
    if (m.rmq && role() !== "t") tell(rmMsg());
    if (m.rm && typeof m.rm.n === "number" && role() === "t") { const n = Math.max(0, Math.min(999, +m.rm.n || 0)), u = Math.max(0, Math.min(400, +m.rm.u || 0)); auth = true; if (n < N) melt(); if (n !== N || u !== U) { N = n; U = u; go() } } });
  document.addEventListener("gm:link", () => { if (role() === "t") tell({ rmq: 1 }); else tell(rmMsg()) });
  document.addEventListener("mn:rim", e => { const n = e.detail && e.detail.n | 0; if (n !== W) { W = n; go() } });

  /* уровни 0…1: первая ошибка уже видна, дальше растёт всё медленнее и не закрывает упражнение */
  const lvE = n => n <= 0 ? 0 : 1 - Math.exp(-(n + .6) / 11), lvW = n => n <= 0 ? 0 : 1 - Math.exp(-(n + .4) / 7), lvU = u => u <= 0 ? 0 : 1 - Math.exp(-u / 16);

  /* ---------- кисти ---------- */
  const rnd = s => () => (s = s * 16807 % 2147483647) / 2147483647, cl = (x, a, b) => x < a ? a : x > b ? b : x, sm = t => { t = cl(t, 0, 1); return t * t * (3 - 2 * t) };
  const blob = (() => { const c = document.createElement("canvas"); c.width = c.height = 96; const x = c.getContext("2d"), g = x.createRadialGradient(48, 48, 0, 48, 48, 48);
    g.addColorStop(0, "rgba(168,206,238,.85)"); g.addColorStop(.45, "rgba(182,214,241,.42)"); g.addColorStop(1, "rgba(200,226,246,0)"); x.fillStyle = g; x.fillRect(0, 0, 96, 96); return c })();
  /* веточка инея: стебель с боковыми иглами */
  function fern(p, x, y, a, len, bend, r) {
    let px = x, py = y, ang = a; const n = Math.max(4, Math.round(len / 5)); p.moveTo(x, y);
    const L = []; for (let i = 1; i <= n; i++) { ang += bend / n; px += Math.cos(ang) * len / n; py += Math.sin(ang) * len / n; p.lineTo(px, py); L.push([px, py, ang, i / n]) }
    L.forEach(([qx, qy, qa, t], i) => { if (i === n - 1) return; const l = len * .36 * (1 - t * .82) * (.75 + r() * .5);
      for (const s of [-1, 1]) { const b = qa + s * (.82 + r() * .2), ex = qx + Math.cos(b) * l, ey = qy + Math.sin(b) * l; p.moveTo(qx, qy); p.lineTo(ex, ey);
        if (l > 7) { const mx = qx + Math.cos(b) * l * .5, my = qy + Math.sin(b) * l * .5; p.moveTo(mx, my); p.lineTo(mx + Math.cos(b - s * .8) * l * .3, my + Math.sin(b - s * .8) * l * .3) } } });
  }
  function flake(p, x, y, s, rot) { for (let k = 0; k < 6; k++) { const a = rot + k * Math.PI / 3, c = Math.cos(a), d = Math.sin(a); p.moveTo(x, y); p.lineTo(x + c * s, y + d * s);
    for (const b of [a + .75, a - .75]) { p.moveTo(x + c * s * .55, y + d * s * .55); p.lineTo(x + c * s * .55 + Math.cos(b) * s * .34, y + d * s * .55 + Math.sin(b) * s * .34) } } }
  function icicle(c, x, y, w, len, k) {
    if (len < 3) return; const wob = k * w * .22, g = c.createLinearGradient(0, y, 0, y + len);
    g.addColorStop(0, "rgba(246,251,255,.96)"); g.addColorStop(.35, "rgba(190,219,243,.9)"); g.addColorStop(.75, "rgba(160,200,235,.82)"); g.addColorStop(1, "rgba(226,243,255,.95)");
    c.beginPath(); c.moveTo(x - w / 2, y); c.bezierCurveTo(x - w * .42, y + len * .28, x - w * .2 + wob, y + len * .55, x + wob * .4, y + len);
    c.bezierCurveTo(x + w * .16 + wob, y + len * .6, x + w * .42, y + len * .3, x + w / 2, y); c.closePath(); c.fillStyle = g; c.fill();
    c.strokeStyle = "rgba(84,136,186,.6)"; c.lineWidth = .8; c.stroke();
    c.beginPath(); c.moveTo(x - w * .16, y + len * .06); c.quadraticCurveTo(x - w * .14, y + len * .4, x + wob * .3, y + len * .78); c.strokeStyle = "rgba(255,255,255,.95)"; c.lineWidth = Math.max(.9, w * .16); c.lineCap = "round"; c.stroke();
  }
  const inks = (c, p, a) => { c.lineCap = "round"; c.lineJoin = "round"; c.save(); c.translate(.7, .9); c.strokeStyle = `rgba(74,128,182,${(.42 * a).toFixed(3)})`; c.lineWidth = 1.2; c.stroke(p); c.restore(); c.strokeStyle = `rgba(255,255,255,${(.96 * a).toFixed(3)})`; c.lineWidth = 1.05; c.stroke(p) };
  /* снег, лежащий на дуге: от кривой радиуса (a, b) толщиной h(θ) внутрь (sgn −1) или наружу (+1) */
  function drift(c, cx, cy, a, b, t0, t1, h, sgn) {
    const st = 1.5, up = [], lo = []; for (let t = t0; t <= t1 + .01; t += st) { const s = Math.sin(t * DEG), k = -Math.cos(t * DEG), q = Math.max(0, h(t)); lo.push([cx + a * s, cy + b * k]); up.push([cx + (a + sgn * q) * s, cy + (b + sgn * q) * k]) }
    c.beginPath(); lo.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); for (let i = up.length - 1; i >= 0; i--) c.lineTo(up[i][0], up[i][1]); c.closePath();
    c.save(); c.shadowColor = "rgba(58,100,150,.45)"; c.shadowBlur = 5; c.shadowOffsetY = 1.5; c.fillStyle = "rgba(247,251,255,.97)"; c.fill(); c.restore();
    c.beginPath(); up.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.strokeStyle = "rgba(255,255,255,1)"; c.lineWidth = 1.4; c.stroke();
    c.beginPath(); lo.forEach((p, i) => i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1])); c.strokeStyle = "rgba(120,164,206,.5)"; c.lineWidth = 2.2; c.stroke();
  }
  const bump = (t, s) => .62 + .2 * Math.sin(t * .19 + s) + .12 * Math.sin(t * .47 + s * 2.1) + .08 * Math.sin(t * 1.13 + s * .7);
  const ell = (c, cx, cy, a, b) => { c.moveTo(cx + a, cy); c.ellipse(cx, cy, a, b, 0, 0, PI2) };

  /* ---------- внутренний круг: иней от ошибок ---------- */
  function drawIn(c, g, L) {
    const { cx, cy, R, Rx } = g; if (L <= .001) return; const r = rnd(4711), T = R * (.035 + .15 * L), at = th => [cx + Rx * Math.sin(th * DEG), cy - R * Math.cos(th * DEG)];
    c.save(); c.beginPath(); ell(c, cx, cy, Rx, R); c.clip();
    c.globalAlpha = cl(.25 + L * .85, 0, 1);
    for (let i = 0; i < 96; i++) { const th = i * 3.75 + r() * 2, q = T * (.7 + r() * .95), [x, y] = at(th); c.drawImage(blob, x - q, y - q, 2 * q, 2 * q) }
    c.globalAlpha = 1;
    { const p1 = new Path2D(), p2 = new Path2D(); let i = 0;
      for (; i < 150; i++) { const u = i * .61803 % 1, th = u * 360 + r() * 3, lim = i / 150 * .92, len0 = .55 + r() * .75, tilt = (r() - .5) * 1.1, bend = (r() - .5) * .9, rr = rnd(1 + Math.floor(r() * 1e6)); if (L <= lim) continue;
        const gk = .4 + .6 * sm((L - lim) / .28), len = T * 1.15 * len0 * gk, [x, y] = at(th); fern(i % 3 ? p1 : p2, x, y, Math.atan2(cy - y, cx - x) + tilt, len, bend, rr) }
      inks(c, p2, .72); inks(c, p1, 1) }
    /* снег внизу круга */
    if (L > .12) { const k = sm((L - .12) / .88), sp = 26 + 40 * k; drift(c, cx, cy, Rx + 1, R + 1, 180 - sp, 180 + sp, t => { const e = 1 - Math.pow(Math.abs(t - 180) / sp, 2); return R * .085 * k * Math.sqrt(Math.max(0, e)) * bump(t, 1.3) }, -1) }
    /* сосульки — с верхней дуги: сверху посередине (там слова с доски и окна видео) короткие, по бокам длиннее */
    { const q = rnd(977), I = [];
      for (let i = 0; i < 46; i++) { const u = i * .7548776 % 1, th = -96 + u * 192 + (q() - .5) * 4, lim = i / 46 * .85, z = .45 + q() * .55, k = q() * 2 - 1, wd = .8 + q() * .5; if (L <= lim) continue;
        const a = Math.abs(th), pr = a < 26 ? .22 : a < 62 ? .22 + .78 * sm((a - 26) / 34) : a < 80 ? 1 - .45 * sm((a - 62) / 18) : .55 - .3 * sm((a - 80) / 16);
        const len = R * .27 * (.35 + .75 * L) * z * pr * sm((L - lim) / .22 + .25), [x, y] = at(th); I.push([x, y - 3, cl(len * .24, 4.5, 14) * wd, len + 3, k]) }
      I.sort((a, b) => a[1] - b[1]).forEach(x => icicle(c, ...x));
      if (L > .05) drift(c, cx, cy, Rx + 1, R + 1, -84, 84, t => R * .022 * (.4 + L) * Math.sqrt(Math.max(0, 1 - Math.pow(t / 84, 2))) * bump(t, 4.2) * sm(L / .3), -1) }
    c.restore();
    /* край самой бумаги прихвачен инеем */
    c.beginPath(); ell(c, cx, cy, Rx - .5, R - .5); c.strokeStyle = `rgba(255,255,255,${(.35 + .6 * L).toFixed(2)})`; c.lineWidth = 1.2 + 2.4 * L; c.stroke();
  }
  /* ---------- внешний круг: снег от слов ---------- */
  function drawOut(c, g, S) {
    const { cx, cy, ro, dx, O2, O2x } = g; if (S <= .001) return; const r = rnd(8111), rox = ro + dx, bw = O2 - ro; if (bw < 24) return;
    c.save(); c.beginPath(); ell(c, cx, cy, O2x, O2); ell(c, cx, cy, rox, ro); c.clip("evenodd");
    { const gr = c.createRadialGradient(cx, cy, ro, cx, cy, O2); gr.addColorStop(0, `rgba(214,232,248,${(.12 + .62 * S).toFixed(2)})`); gr.addColorStop(.5, `rgba(240,247,253,${(.06 + .5 * S).toFixed(2)})`); gr.addColorStop(1, `rgba(206,227,246,${(.12 + .62 * S).toFixed(2)})`); c.fillStyle = gr; c.fillRect(0, 0, g.w, g.h) }
    c.globalAlpha = .8 * S; for (let i = 0; i < 120; i++) { const th = i * 3 + r() * 2, out = i % 2, a = out ? O2x : rox, b = out ? O2 : ro, q = bw * (.22 + r() * .3) * (.5 + .6 * S); const x = cx + a * Math.sin(th * DEG), y = cy - b * Math.cos(th * DEG); c.drawImage(blob, x - q, y - q, 2 * q, 2 * q) }
    c.globalAlpha = 1;
    { const p = new Path2D();
      for (let i = 0; i < 170; i++) { const u = i * .61803 % 1, th = u * 360 + r() * 2, lim = i / 170 * .9, out = r() > .42, z = .5 + r() * .7, tl = (r() - .5) * 1.2, bd = (r() - .5) * .9, rr = rnd(1 + Math.floor(r() * 1e6)); if (S <= lim) continue;
        const a = out ? O2x : rox, b = out ? O2 : ro, x = cx + a * Math.sin(th * DEG), y = cy - b * Math.cos(th * DEG); if (x < -40 || x > g.w + 40 || y < -40 || y > g.h + 40) continue;
        fern(p, x, y, Math.atan2(cy - y, cx - x) + (out ? 0 : Math.PI) + tl, bw * .34 * z * (.45 + .55 * sm((S - lim) / .3)), bd, rr) }
      for (let i = 0; i < 70; i++) { const u = i * .7548776 % 1, th = u * 360, lim = i / 70, k = .16 + r() * .68, s = 3 + r() * 6, ro_ = r() * 3; if (S <= lim) continue; const x = cx + (rox + (O2x - rox) * k) * Math.sin(th * DEG), y = cy - (ro + bw * k) * Math.cos(th * DEG); flake(p, x, y, s, ro_) }
      inks(c, p, .55 + .45 * S) }
    /* сосульки: с внешнего края — вверху, с меню — внизу */
    { const q = rnd(31337), I = [];
      for (let i = 0; i < 64; i++) { const u = i * .7548776 % 1, sd = i % 2 ? 1 : -1, low = u > .5, th = (low ? 100 + (u - .5) * 100 : 28 + u * 100) * sd, lim = .1 + i / 64 * .8, z = .4 + q() * .6, k = q() * 2 - 1; if (S <= lim) continue;
        const a = low ? rox : O2x, b = low ? ro : O2, len = bw * .36 * z * (.4 + .6 * S) * sm((S - lim) / .2 + .2); I.push([cx + a * Math.sin(th * DEG), cy - b * Math.cos(th * DEG) - 2, cl(len * .24, 3, 9), len + 2, k]) }
      I.forEach(x => icicle(c, ...x)) }
    /* сугробы: на верхней стороне меню и на дне внешнего круга */
    const H = bw * .30 * S;
    drift(c, cx, cy, rox - 1, ro - 1, -86, 86, t => H * Math.pow(Math.max(0, Math.cos(t * DEG)), .55) * bump(t, .4), 1);
    drift(c, cx, cy, O2x + 1, O2 + 1, 96, 264, t => H * 1.1 * Math.pow(Math.max(0, -Math.cos(t * DEG)), .5) * bump(t, 2.6), -1);
    c.restore();
    c.beginPath(); ell(c, cx, cy, O2x, O2); c.strokeStyle = `rgba(255,255,255,${(.5 + .5 * S).toFixed(2)})`; c.lineWidth = 1.2 + 3 * S; c.stroke();
  }
  /* ---------- без круга: снег на карточке упражнения и сосульки под ней ---------- */
  function drawRect(c, g, L) {
    if (L <= .001) return; const { x, y, w, h } = g, r = rnd(515), q = rnd(616);
    const I = Math.round(w / 13); for (let i = 0; i < I; i++) { const u = i * .61803 % 1, lim = i / I * .85, z = .3 + r() * .7, k = r() * 2 - 1; if (L <= lim) continue; const len = 30 * z * (.35 + .65 * L) * sm((L - lim) / .2 + .25); icicle(c, x + 16 + u * (w - 32), y + h - 2, cl(len * .26, 3, 8), len + 2, k) }
    const top = t => (3 + 13 * L) * bump(t, 1.1) * Math.sqrt(sm(t / 30)) * Math.sqrt(sm((w - t) / 30)); c.beginPath(); c.moveTo(x + 6, y + 2); for (let t = 6; t <= w - 6; t += 5) c.lineTo(x + t, y - top(t)); c.lineTo(x + w - 6, y + 2); c.closePath();
    c.save(); c.shadowColor = "rgba(58,100,150,.4)"; c.shadowBlur = 5; c.shadowOffsetY = 1; c.fillStyle = "rgba(248,252,255,.98)"; c.fill(); c.restore();
    if (h < 40) return; const p = new Path2D(); for (let i = 0; i < 26; i++) { const lim = i / 26, s = i % 2, z = .5 + q() * .7, yy = q(), rr = rnd(1 + Math.floor(q() * 1e6)), b = (q() - .5) * .8; if (L <= lim) continue; fern(p, s ? x + w - 1 : x + 1, y + 10 + yy * (h - 20), (s ? Math.PI : 0) + b, 17 * z * (.5 + .5 * L), b, rr) } inks(c, p, 1);
  }

  /* ---------- слои и рост ---------- */
  function layer(cls) {
    const el = document.createElement("div"); el.className = "sd-rime " + cls; el.setAttribute("aria-hidden", "true"); const cv = document.createElement("canvas"); el.appendChild(cv);
    return { el, cv, L: 0, to: 0, sig: "", g: null, from: 0, t0: 0, k: "" };
  }
  const A = layer("in"), B = layer("out"), C = layer("rect"); let raf = 0;
  const ring = () => { const r = window.sdRing; return r && r.on && !r.flat && r.R > 90 ? r : null };
  function geo() {
    const r = ring(); if (!r) return null; const R = r.R, Rx = r.Rx || R, band = Math.max(40, (r.Ro || R + 78) - R), o = window.SDR && window.SDR.orb ? window.SDR.orb(R, band) : { ro: R + band + 116 }, w = innerWidth, h = innerHeight;
    return { inn: { cx: r.cx - (r.cx - Rx - 4), cy: r.cy - (r.cy - R - 4), R, Rx, w: 2 * Rx + 8, h: 2 * R + 8, x: r.cx - Rx - 4, y: r.cy - R - 4 },
      out: r.Ro2 ? { cx: r.cx, cy: r.cy, ro: o.ro + 1, dx: Rx - R, O2: r.Ro2, O2x: r.Ro2x || r.Ro2, w, h, x: 0, y: 0 } : null };
  }
  function cardGeo() {
    { const r = window.sdRing; if (r && r.on && r.flat) { const w = r.x1 - r.x0; return { x: r.x0, y: r.y0 - 40, w, h: 150, flat: 1, card: { x: 0, y: 40, w, h: 1 } } } }      // 30.12: снег и сосульки — на верхней кромке стекла (под окнами видео), под текстом
    const g = window.__gm && window.__gm.groups, e = document.querySelector(".page .gm-show") || (g && g[0] && g[0].el); if (!e || !e.getClientRects().length) return null;
    const r = e.getBoundingClientRect(); if (r.width < 120 || r.height < 60) return null; const P = 40, x0 = Math.max(0, r.left + scrollX - P), x1 = Math.min(document.documentElement.clientWidth + scrollX, r.right + scrollX + P);      // не шире экрана — иначе у телефона появится прокрутка вбок
    return { x: x0, y: r.top + scrollY - P, w: x1 - x0, h: r.height + 2 * P, card: { x: r.left + scrollX - x0, y: P, w: r.width, h: r.height } };
  }
  function paint(l, g, fn, arg) {
    const d = Math.min(window.devicePixelRatio || 1, 2), W_ = Math.round(g.w * d), H_ = Math.round(g.h * d), c = l.cv.getContext("2d");
    if (l.cv.width !== W_ || l.cv.height !== H_) { l.cv.width = W_; l.cv.height = H_; l.cv.style.width = g.w + "px"; l.cv.style.height = g.h + "px" }
    drop(l); l.sq = ""; l.el.style.left = g.x + "px"; l.el.style.top = g.y + "px"; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, g.w, g.h); fn(c, arg || g, l.L);
  }
  /* сосульки тают: 3–5 капель с тех мест, где они висят (по бокам от окон видео), падают и пропадают */
  function melt() {
    if (RM || document.hidden || !A.el.isConnected || !A.g || !(A.L > .04)) return; const g = A.g, n = 3 + Math.floor(Math.random() * 3);
    for (let i = 0; i < n; i++) { const th = (i % 2 ? 1 : -1) * (40 + Math.random() * 34), y0 = g.cy - g.R * Math.cos(th * DEG) + g.R * .2 * A.L * (.6 + Math.random() * .5), e = document.createElement("b");
      e.style.cssText = `left:${(g.cx + g.Rx * Math.sin(th * DEG)).toFixed(0)}px;top:${y0.toFixed(0)}px;--f:${(g.R * (.28 + Math.random() * .25)).toFixed(0)}px;--d:${(i * .28).toFixed(2)}s`; A.el.appendChild(e); setTimeout(() => e.remove(), 1400 + i * 280) }
  }
  /* солнце в небе справа вверху (под кругом, над лесом): сначала бледное, с верными ответами — светлее и желтее */
  let sun = null, sunL = -1;
  function sunny() {
    { const r = sun && document.querySelector("body>.sd-gm-o"); if (r && (r.compareDocumentPosition(sun) & 4)) r.before(sun) }      // в круге фон рисует body — солнце над ним (z 0), но раньше круга в разметке
    const L = lvU(U); if (Math.abs(L - sunL) < .004) return; if (!sun && L <= 0) return; const first = !sun;
    if (first) { sun = document.createElement("div"); sun.className = "sd-sun"; sun.setAttribute("aria-hidden", "true"); sun.innerHTML = '<i class="h"></i><i class="p"></i><i class="y"></i>'; document.body.prepend(sun); void sun.offsetWidth }
    sunL = L; const [h, p, y] = sun.children; h.style.opacity = (L * .8).toFixed(3); p.style.opacity = L > 0 ? Math.min(1, .35 + L * .9).toFixed(3) : "0"; y.style.opacity = sm((L - .12) / .7).toFixed(3);
  }
  /* рост закончен — холст заменяем готовой картинкой: canvas поверх снегопада круга браузер собирает заново каждый кадр (+13 % ядра без видеокарты), картинку — нет */
  function still(l, g) {
    const sg = l.sig; l.cv.toBlob(b => { if (!b || l.sig !== sg) return; const u = URL.createObjectURL(b), m = new Image(); m.alt = ""; m.style.width = g.w + "px"; m.style.height = g.h + "px";
      m.onload = () => { if (l.sig !== sg) { URL.revokeObjectURL(u); return } drop(l); l.im = m; l.iu = u; l.cv.after(m); l.cv.style.display = "none" }; m.src = u });
  }
  function drop(l) { l.cv.style.display = ""; if (l.im) { l.im.remove(); URL.revokeObjectURL(l.iu); l.im = null } }
  if (!RM) setInterval(() => { if (document.hidden) return; const S_ = document.querySelectorAll(".sd-rime i"); if (!S_.length) return; const e = S_[Math.floor(Math.random() * S_.length)]; e.classList.add("on"); setTimeout(() => e.classList.remove("on"), 700) }, 2600);      // по одной искре
  function spark(l, pts) {                                   // искры: до 5 на слой
    if (RM) return; const have = l.el.querySelectorAll("i"); if (l.k === pts.map(p => p.map(Math.round)).join()) return; l.k = pts.map(p => p.map(Math.round)).join(); have.forEach(x => x.remove());
    pts.forEach(([x, y, z], i) => { const e = document.createElement("i"); e.style.cssText = `left:${x.toFixed(0)}px;top:${y.toFixed(0)}px;--z:${z}px`; l.el.appendChild(e) });
  }
  function put(l, g, to, fn, arg, host, now, pts) {
    if (!g || (to <= .001 && l.L <= .001)) { if (l.el.isConnected) l.el.remove(); l.sig = ""; if (!g) return false; l.L = l.to = to; return false }
    l.g = g; if (!l.el.isConnected) { host(l.el); l.sig = "" }
    if (to !== l.to) { l.from = l.L; l.to = to; l.t0 = now }
    const u = RM ? 1 : cl((now - l.t0) / 1800, 0, 1), L = l.from + (l.to - l.from) * (1 - Math.pow(1 - u, 3)); l.L = u >= 1 ? l.to : L;
    const sig = [g.x, g.y, g.w, g.h, g.R, g.ro, g.O2].map(v => Math.round((v || 0) * 2)).join() + "|" + l.L.toFixed(4) + "|" + (window.devicePixelRatio || 1);
    if (sig !== l.sig) { l.sig = sig; paint(l, g, fn, arg) }
    if (u >= 1 && !l.im && l.sq !== sig) { l.sq = sig; still(l, g) }
    if (u >= 1) spark(l, pts()); return u < 1;
  }
  const inRing = el => { const r = document.querySelector("body>.sd-gm-o") || document.querySelector(".sd-gm-o"); if (r && r.parentNode) r.after(el); else document.body.appendChild(el) };
  let lastF = 0;
  function frame(now) {
    raf = 0; if (document.hidden) return; sunny(); if (now - lastF < 38) { raf = requestAnimationFrame(frame); return } lastF = now;
    const G = geo(), a = lvE(N), b = lvW(W); let more = false;
    if (G) {
      more = put(A, G.inn, a, drawIn, null, inRing, now, () => { const n = Math.round(1 + 4 * a), o = []; for (let i = 0; i < n; i++) { const th = (i * 137.5 + 40) % 360, k = 1 - (.02 + (i % 3) * .035); o.push([G.inn.cx + G.inn.Rx * k * Math.sin(th * DEG), G.inn.cy - G.inn.R * k * Math.cos(th * DEG), 9 + i % 3 * 4]) } return o }) || more;
      more = put(B, G.out, b, drawOut, null, inRing, now, () => { const n = Math.round(1 + 4 * b), o = [], g = G.out; for (let i = 0; i < n; i++) { const th = (i % 2 ? 1 : -1) * (48 + i * 37 % 84), k = .2 + i % 4 * .2; o.push([g.cx + (g.ro + g.dx + (g.O2x - g.ro - g.dx) * k) * Math.sin(th * DEG), g.cy - (g.ro + (g.O2 - g.ro) * k) * Math.cos(th * DEG), 10 + i % 3 * 4]) } return o }) || more;
      put(C, null, 0);
    } else { put(A, null, 0); put(B, null, 0); const g = a > 0 ? cardGeo() : null; more = put(C, g, a, (c, x, L) => drawRect(c, g.card, L), null, el => { document.body.appendChild(el) }, now, () => []) || more; C.el.classList.toggle("flat", !!(g && g.flat)) }
    if (more) raf = requestAnimationFrame(frame);
  }
  function go() { if (!raf) raf = requestAnimationFrame(frame) }
  ["gm:ring", "gm:go"].forEach(e => document.addEventListener(e, () => setTimeout(go, 30))); addEventListener("resize", () => setTimeout(go, 160)); document.addEventListener("visibilitychange", go);
  setInterval(() => { if (!document.hidden && (N || W || U || A.L || B.L || C.L)) go() }, 900);      // круг сменил размер, карточка — высоту: перерисовка только если что-то изменилось (sig)
  if (window.__mnRim) W = window.__mnRim; go();
  window.sdRime = { set: (n, w, u) => { if (n != null) N = n; if (w != null) W = w; if (u != null) U = u; go() }, st: () => ({ n: N, u: U, sun: +Math.max(0, sunL).toFixed(3), w: W, in: +A.L.toFixed(3), out: +B.L.toFixed(3), card: +C.L.toFixed(3), auth }) };      // set — для проверки (tools/test/rime_test.py)
})();
