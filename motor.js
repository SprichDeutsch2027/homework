/* motor.js — 🎬 таймер говорения (30.12.2026, просьба преподавателя: «чтоб на будущее плюс на всех проектах был таймер для заданий по говорению — кнопка вот как здесь, можно сделать её поменьше»).
   Подключает site.js на частях уроков всех курсов. В круге кнопка стоит на нижней дуге ободка (содержимое упражнения не сжимается), без круга (телефон, ▭, экзаменационные листы) — под заданием.
   Нажал — пошло время, кольцо убывает до ориентира; ещё раз — стоп и результат в секундах; третье нажатие — заново. Ориентир не обрывает речь: счёт идёт дальше, стоп сам — через минуту после него.
   Где стоит: курсы de / en / be, Часть 3 — 3.1–3.4, 3.6–3.13, 3.21, 3.22, 4.x (не перевод; у 3.15 своя кнопка, mind.js); DTZ, Goethe A2, ЕПД — Sprechen Teil / Aufgabe, Gespräch, Präsentation, Vortrag.
   Разметка сильнее правила: <div class="ex" data-motor="90"> — поставить с ориентиром 90 с, data-motor="0" — не ставить.
   Состояние: localStorage sd_mot:<урок>:<часть> = {"3.3|0": секунды}. Вместе (видеоурок): gm:send / gm:recv {mot: {k, on, s}} — секунды, а не время часов: часы у двух компьютеров разные. */
(function () {
  const M = /\/lessons\/([^/]+)\/(part\d)/.exec(decodeURIComponent(location.pathname)); if (!M || window.SdMotor || !document.querySelector(".page")) return;
  const slug = M[1], part = M[2], KEY = "sd_mot:" + slug + ":" + part, st = /_Starter_/i.test(slug), hi = /_(B2|C1)_/i.test(slug), RM = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const ru = () => (document.documentElement.lang || "uk").slice(0, 2) === "ru", T = () => ru() ? { act: "Мотор!", cut: "Стоп", sec: "с", go: "Мотор! Говори — время пошло", stop: "Стоп", again: n => `${n} с. Ещё раз` } : { act: "Мотор!", cut: "Стоп", sec: "с", go: "Мотор! Говори — час пішов", stop: "Стоп", again: n => `${n} с. Ще раз` };
  let D = {}; try { D = JSON.parse(localStorage.getItem(KEY)) || {} } catch (e) { }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(D)) } catch (e) { } };
  const num = ex => { const n = ex.querySelector("h2 .num"); return n ? n.textContent.trim() : "" }, ttl = ex => { const h = ex.querySelector("h2"); return h ? h.textContent.replace(/\s+/g, " ") : "" };

  /* сколько говорить (с); 0 — это не говорение */
  function goal(ex) {
    if (ex.dataset.motor != null) return Math.max(0, Math.min(600, +ex.dataset.motor || 0));
    if (ex.querySelector(".fx-takes")) return 0; const n = num(ex), t = ttl(ex); if (/перевод|переклад|H[öo]ren|Schreiben|Lesen/i.test(t)) return 0;
    if (/^(de|en|be)\d/i.test(slug)) { if (part !== "part3" || !/^(3\.([1-4]|[6-9]|1[0-3]|2[12])|4\.\d)$/.test(n)) return 0;
      const b = n === "3.1" || n === "3.21" ? 20 : n === "3.2" ? 60 : n === "3.3" ? 30 : n === "3.4" ? 45 : hi ? 90 : 60; return st ? { 20: 15, 30: 20, 45: 30, 60: 40 }[b] || b : b }
    if (/Pr[äa]sentation|Vortrag/.test(t)) return 180; if (/Gespräch/.test(t)) return 90; if (/Sprechen\b.*(Teil|Aufgabe)/.test(t)) return /^a2_/.test(slug) ? 60 : 90; return 0 }

  const css = document.createElement("style"); css.textContent = `.sd-mot{all:unset;box-sizing:border-box;position:relative;display:inline-grid;place-items:center;align-content:center;flex:none;width:var(--mz,60px);height:var(--mz,60px);border-radius:50%;background:radial-gradient(circle at 38% 32%,#FF8F7D,#D7263D 68%);color:#fff;font:700 calc(var(--mz,60px)*.165)/1.15 Onest,Inter,system-ui,sans-serif;text-align:center;cursor:pointer;box-shadow:0 8px 18px -8px #D7263D;transition:scale .15s;-webkit-tap-highlight-color:transparent;touch-action:manipulation;user-select:none}
.sd-mot:hover{scale:1.05}.sd-mot:focus-visible{outline:3px solid #1F3F70;outline-offset:6px}.sd-mot i{font-style:normal;font-size:1.75em;line-height:1.1}.sd-mot b{font-size:1.9em;line-height:1;font-variant-numeric:tabular-nums}
.sd-mot svg{position:absolute;inset:calc(var(--mz,60px)*-.085);width:calc(100% + var(--mz,60px)*.17);height:calc(100% + var(--mz,60px)*.17);transform:rotate(-90deg);pointer-events:none}.sd-mot circle{fill:none;stroke-width:6;stroke:#E3EBF4}.sd-mot circle+circle{stroke:#F5B83D;stroke-linecap:round;stroke-dasharray:352;stroke-dashoffset:var(--o,352);transition:stroke-dashoffset .3s linear}.sd-mot.full circle+circle{stroke:#3FAE6B;stroke-dashoffset:0}
.sd-mot.done{background:#fff;color:#B31D32;box-shadow:inset 0 0 0 2px #E88794,0 8px 18px -10px rgba(28,50,90,.6)}.sd-mot.ring{position:fixed;z-index:851;translate:-50% -50%}
.sd-mot-in{display:flex;align-items:center;gap:14px;margin:12px 0 14px 8px}.gm-ring .sd-mot-in{display:none!important}@media print{.sd-mot,.sd-mot-in{display:none!important}}`
    + (RM ? "" : `.sd-mot.on{animation:sdMot 1.5s ease-in-out infinite}@keyframes sdMot{50%{box-shadow:0 0 0 9px rgba(215,38,61,.14)}}`); document.head.appendChild(css);

  let run = null, iv = 0;                                                     // run = {k, t0, g}: идёт один таймер
  const W = [];                                                               // {ex, n, g, box, bt: кнопка без круга}
  const gm = () => window.__gm, ck = ex => { const g = gm(), x = g && g.groups && g.groups.find(y => y.el === ex); return x && x.cks ? x.ck || 0 : 0 };
  const flat = () => !!(window.sdRing && window.sdRing.flat && window.sdRing.on), key = (w, ring) => w.n + "|" + (ring || flat() ? ck(w.ex) : 0), mk = c => { const b = document.createElement("button"); b.type = "button"; b.className = "sd-mot" + (c ? " " + c : ""); return b };
  const R_ = mk("ring"); let cur = null, sig = "";
  function face(b, k, g) { const t = T(), on = run && run.k === k, d = D[k], s = on ? Math.max(0, Math.floor((Date.now() - run.t0) / 1000)) : 0, q = on ? "o" : d ? "d" + d : "-";
    if (b._q !== k + q) { b._q = k + q; b.classList.toggle("on", !!on); b.classList.toggle("done", !on && !!d); const l = on ? t.stop : d ? t.again(d) : t.go; b.title = l; b.setAttribute("aria-label", l);
      b.innerHTML = `<svg viewBox="0 0 122 122" aria-hidden="true"><circle cx="61" cy="61" r="56"/><circle cx="61" cy="61" r="56"/></svg>` + (on ? `<b>0</b><span>${t.cut}</span>` : d ? `<b>${d}</b><span>↺ ${t.sec}</span>` : `<i>🎬</i><span>${t.act}</span>`) }
    if (on) b.querySelector("b").textContent = s; b.classList.toggle("full", on ? s >= g : !!d && d >= g); b.style.setProperty("--o", on ? Math.max(0, 352 * (1 - s / g)).toFixed(0) : d ? Math.max(0, 352 * (1 - d / g)).toFixed(0) : 352) }
  const send = (k, on, s) => { try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { mot: { k, on: on ? 1 : 0, s: s || 0 } } })) } catch (e) { } };
  const secs = () => Math.max(1, Math.round((Date.now() - run.t0) / 1000));
  function stop(quiet) { if (!run) return; const k = run.k, s = secs(); D[k] = s; run = null; clearInterval(iv); save(); if (!quiet) send(k, 0, s); paint() }
  function start(k, g, s, quiet) { if (run) stop(true); run = { k, g, t0: Date.now() - (s || 0) * 1000 }; clearInterval(iv); iv = setInterval(() => { if (run && Date.now() - run.t0 > (run.g + 60) * 1000) return stop(); paint() }, 300); if (!quiet) send(k, 1, 0); paint() }
  const tap = (k, g) => { if (run && run.k === k) stop(); else start(k, g) };
  R_.addEventListener("click", e => { e.preventDefault(); e.stopPropagation(); if (cur) tap(key(cur, true), cur.g) });

  /* место на ободке: нижняя дуга между ‹ и «Дальше»; если там лампочки страниц или кнопка — первое свободное место рядом */
  function spot(R, z) { const G = 57.2958, band = (R.Ro || R.R + 70) - R.R, at = d => [R.cx + Math.sin(d / G) * ((R.Rx || R.R) + band / 2), R.cy - Math.cos(d / G) * (R.R + band / 2)];
    const B = [...document.querySelectorAll("body button,body a[href]")].filter(b => b !== R_ && !b.closest(".ex,.mi-st")).map(b => b.getBoundingClientRect()).filter(r => r.width && r.height && r.width < 220 && r.bottom > R.cy);
    const free = (x, y) => y + z / 2 < innerHeight + 2 && B.every(r => { const dx = Math.max(r.left - x, 0, x - r.right), dy = Math.max(r.top - y, 0, y - r.bottom); return Math.hypot(dx, dy) > z / 2 + 7 });
    for (const d of [180, 190, 170, 197, 163, 202, 158, 226, 232, 238, 244]) { const [x, y] = at(d); if (free(x, y)) return [x, y] } return null }
  function paint() { const R = window.sdRing, ring = !!(R && R.on && R.R && !R.flat); cur = ring ? W.find(w => w.ex === R.card) || null : null;
    if (run && ring && (!cur || key(cur, true) !== run.k)) return stop(true), paint();                                                      // ушёл с пункта — время остановилось
    if (run && flat()) { const w = W.find(x => run.k.startsWith(x.n + "|")); if (w && (window.sdRing.card !== w.ex || key(w, true) !== run.k)) return stop(true), paint() }      // 30.12: полосы — кнопка под заданием, время своё у каждого пункта
    W.forEach(w => { if (ring) { if (w.box && w.box.isConnected) w.box.remove(); return }
      if (!w.box) { w.box = document.createElement("div"); w.box.className = "sd-mot-in"; w.bt = mk(); w.bt.style.setProperty("--mz", "58px"); w.box.appendChild(w.bt); w.bt.addEventListener("click", e => { e.preventDefault(); tap(key(w, false), w.g) }) }
      if (!w.box.isConnected) { const t = w.ex.querySelector(".task"), h = w.ex.querySelector("h2"); (t || h).after(w.box) } face(w.bt, key(w, false), w.g) });
    if (!cur) { if (R_.isConnected) R_.remove(); sig = ""; return }
    const band = (R.Ro || R.R + 70) - R.R, z = Math.round(Math.max(48, Math.min(64, band - 12))), q = [cur.n, ck(cur.ex), R.cx, R.cy, R.R, R.Rx, innerHeight, z].map(x => typeof x === "number" ? Math.round(x) : x).join();
    if (!R_.isConnected) { document.body.appendChild(R_); sig = "" }
    if (sig !== q) { sig = q; place(R, z); clearTimeout(paint.t); paint.t = setTimeout(() => { const r = window.sdRing; if (cur && r && r.on) place(r, z) }, 700) } face(R_, key(cur, true), cur.g) }
  function place(R, z) { R_.style.setProperty("--mz", z + "px"); const p = spot(R, z); R_.style.visibility = p ? "" : "hidden"; if (p) { R_.style.left = p[0].toFixed(1) + "px"; R_.style.top = p[1].toFixed(1) + "px" } }

  function find() { document.querySelectorAll(".page .ex").forEach(ex => { if (ex._mot) return; const g = goal(ex); if (!g) return; ex._mot = 1; W.push({ ex, n: num(ex) || "x" + W.length, g }) }); if (W.length) paint() }
  document.addEventListener("gm:recv", e => { const m = e.detail && e.detail.mot; if (!m || typeof m !== "object") return;
    if (m.ask) { if (run) send(run.k, 1, secs()); else Object.keys(D).slice(-12).forEach(k => send(k, 0, D[k])); return }
    const k = String(m.k || "").slice(0, 20), w = W.find(x => k.startsWith(x.n + "|")), s = Math.max(0, Math.min(900, Math.round(+m.s) || 0)); if (!w) return;
    if (m.on) start(k, w.g, s, true); else { if (run && run.k === k) { run = null; clearInterval(iv) } if (s) { D[k] = s; save() } paint() } });
  document.addEventListener("gm:link", e => { if (e.detail && e.detail.role === "t") try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { mot: { ask: 1 } } })) } catch (x) { } });
  ["gm:ring", "ia:ready"].forEach(x => document.addEventListener(x, () => setTimeout(find, 60))); addEventListener("resize", () => setTimeout(() => { sig = ""; paint() }, 260));
  let last = ""; setInterval(() => { if (document.hidden || !W.length) return; const R = window.sdRing || {}, q = [!!R.on, R.card ? num(R.card) : "", R.card ? ck(R.card) : 0, R.cx, R.R].join(); if (q !== last) { last = q; paint() } }, 400);
  window.SdMotor = { goal, find, W, at: () => cur && key(cur, true), st: () => run && { k: run.k, s: secs() } };
  if (document.readyState === "complete") setTimeout(find, 300); else addEventListener("load", () => setTimeout(find, 300)); setTimeout(find, 2500);
})();
