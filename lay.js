/* 📐 Контролёр раскладки (25.12.2026, просьба преподавателя: «инструмент, который контролирует, как компоненты упражнения отображаются у ученика в круге и у меня»).
   Работает на КАЖДОМ экране (загружает play.js). Когда упражнение открылось и анимации закончились, измеряет видимые части — текст, пропуски, кирпичики, линейку,
   варианты, картинки — и ищет: hit — части налезли друг на друга; out — вышло за круг; vid — попало под окна видео; btn — под кнопками ободка; cut — обрезано краем экрана.
   Нашёл — чинит сам, по шагам (play.js, __gm.lay.heal): вписать заново → окна видео на ступень меньше → шрифт на ступень меньше → … ; самые маленькие окна — только здесь, «по сильной необходимости».
   В видеоуроке экран ученика шлёт преподавателю схему (gm {lay}); у преподавателя на ободке 📐: схема своего экрана и экрана ученика, что не так, что исправлено,
   и кнопки для экрана ученика (вписать заново, окна меньше / больше). Текстов упражнения в схеме нет — только прямоугольники.
   Проверка урока до занятия: python3 tools/test/layout_audit.py <урок> [--webkit] — тот же window.SdLay.scan() на размерах экранов учеников. */
(function () {
  "use strict"; if (window.SdLay) return;
  const A = () => window.__gm && window.__gm.lay, QA = (s, r) => [...(r || document).querySelectorAll(s)], role = () => { try { return window.parent !== window && window.parent.sdMeet && window.parent.sdMeet.role || "" } catch (e) { return "" } };
  const uk = () => { try { return document.documentElement.lang ? document.documentElement.lang.slice(0, 2) !== "ru" : localStorage.getItem("wr_ui_l") !== "ru" } catch (e) { return true } };
  const SKIP = "svg,script,style,.sd-gm-thr,.lx-lines,.ia-ghost,.fx-win,.sd-gm-hv,.dc-layer,.mi-ice,.dr,[hidden],.hwx-n";
  const BOX = ".ia-chip,.ia-build,.ia-opt,.gap.ia-w,.ia-slot,.fx-prev,.fx-scn,.fx-3d,img,input,textarea,button,.sd-gm-fc,.ia-ml,.ia-mr,.mi-pic,table.loto td";
  const zm = e => e.currentCSSZoom || (window.sdRing && window.sdRing.on && e.closest(".page") ? +window.sdRing.z || 1 : 1);      // 30.12: Safari не знает currentCSSZoom — размер в 📐 был занижен
  const vis = e => { if (!e.getClientRects().length) return false; for (let x = e; x && x !== document.body; x = x.parentElement) { const c = getComputedStyle(x); if (c.visibility === "hidden" || +c.opacity < .06) return false } return true };

  /* видимые части текущего упражнения: рамки (BOX) и строки текста вне их */
  function parts(card) {
    const w = QA(".mi-st.ring .mi-b")[0], root = w || card, P = []; if (!root) return P;
    const S = root.querySelectorAll("*"), bank = !w && QA(".sd-fx-bank .ia-chip").filter(c => !c.classList.contains("ia-used"));
    for (const e of [...S, ...(bank || [])]) { if (e.closest(SKIP) || (e.parentElement && e.parentElement.closest(".fx-3d,.sd-gm-fc")) || !vis(e)) continue;
      if (!(window.sdRing || {}).on && e.closest(".gm-bkt .ia-bank,.gm-hwt .box.bank")) continue;      // 29.12: без круга рамка слов прилипает к низу экрана поверх текста — так задумано
      if (e.matches(BOX)) { let r = e.getBoundingClientRect();
        if (e.matches(".sd-fx-bank .ia-chip")) { const cx = (r.left + r.right) / 2, cy = (r.top + r.bottom) / 2, z = zm(e), w = e.offsetWidth * z / 2 - 2, h = e.offsetHeight * z / 2 - 2; r = { left: cx - w, right: cx + w, top: cy - h, bottom: cy + h, width: 2 * w, height: 2 * h } }      // слово наклонено по дуге: берём саму плашку, а не рамку вокруг неё
        if (r.width > 4 && r.height > 4) P.push({ e, k: e.matches(".ia-chip") ? "chip" : e.matches(".ia-build") ? "build" : e.matches("img,.mi-pic,.fx-3d,.sd-gm-fc") ? "img" : e.matches(".gap.ia-w,.ia-slot,input,textarea") ? "gap" : "box", l: r.left, t: r.top, r: r.right, b: r.bottom, f: parseFloat(getComputedStyle(e).fontSize) * zm(e) }); continue }
      const own = e.closest(BOX); if (own && root.contains(own)) continue;
      for (const n of e.childNodes) { if (n.nodeType !== 3 || !/[\p{L}\d]/u.test(n.data)) continue; const g = document.createRange(); g.selectNodeContents(n); const f = parseFloat(getComputedStyle(e).fontSize) * zm(e);
        for (const r of g.getClientRects()) if (r.width > 4 && r.height > 4) { const c = Math.max(0, (r.height - f * 1.05) / 2); P.push({ e, k: "text", l: r.left, t: r.top + c, r: r.right, b: r.bottom - c, f }) } } }
    return P }

  const settled = card => { if (document.hidden || !card || document.querySelector(".ia-ghost,.ia-drag") || A().busy()) return false;
    try { return !card.getAnimations({ subtree: true }).some(a => { const t = a.effect && a.effect.getComputedTiming(); return t && isFinite(t.endTime) && a.playState === "running" && t.endTime - (a.currentTime || 0) > 60 && t.endTime < 6000 }) } catch (e) { return true } };

  function scan() {
    const a = A(), R = window.sdRing, card = a && a.card(); if (!card) return null; const P = parts(card), bad = new Map(), mark = (p, c) => { bad.set(p, (bad.get(p) || new Set()).add(c)) }, on = !!(R && R.on && !R.flat), flat = !!(R && R.on && R.flat);
    for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) { const x = P[i], y = P[j]; if (x.e === y.e || x.e.contains(y.e) || y.e.contains(x.e)) continue; if (x.k === "text" && y.k === "text") { if (Math.min(x.r, y.r) - Math.max(x.l, y.l) > 6 && Math.min(x.b, y.b) - Math.max(x.t, y.t) > Math.min(x.f, y.f) * .35) { mark(x, "hit"); mark(y, "hit") } continue }
      const w = Math.min(x.r, y.r) - Math.max(x.l, y.l), h = Math.min(x.b, y.b) - Math.max(x.t, y.t); if (w > 4 && h > 4) { mark(x, "hit"); mark(y, "hit") } }
    if (on) { const m = 2, inn = (x, y) => ((x - R.cx) / ((R.Rx || R.R) - m)) ** 2 + ((y - R.cy) / (R.R - m)) ** 2 <= 1.004, V = a.vid();
      const B = QA(".sd-gm-rimb button,.sd-gm-nav .sd-gm-b").filter(b => b.getClientRects().length).map(b => b.getBoundingClientRect());
      P.forEach(p => { if (!(inn(p.l, p.t) && inn(p.r, p.t) && inn(p.l, p.b) && inn(p.r, p.b))) mark(p, "out");
        if (V && p.t < V.b - 3 && p.b > V.t + 3 && p.r > V.l + 3 && p.l < V.r - 3) mark(p, "vid");
        if (B.some(b => Math.min(p.r, b.right) - Math.max(p.l, b.left) > 5 && Math.min(p.b, b.bottom) - Math.max(p.t, b.top) > 5)) mark(p, "btn") }) }
    else P.forEach(p => { if (p.l < (flat ? R.x0 : 0) - 4 || p.r > (flat ? R.x1 : innerWidth) + 4) mark(p, "cut") });
    const T = P.filter(p => p.k !== "img" && p.f && !p.e.closest(".who,.fx-prev b,.n")), c = {}; bad.forEach(s => s.forEach(x => c[x] = (c[x] || 0) + 1));
    return { P, bad, c, fs: T.length ? Math.round(Math.min(...T.map(p => p.f)) * 10) / 10 : 0, on } }

  /* ---------- чинить ---------- */
  const GR = new Set(); let H = {}, last = null, sig = "", fixed = [], T0 = 0, K0 = "";
  const keyOf = () => { const a = A(); return a.num() + "|" + a.page() + "|" + innerWidth + "x" + innerHeight };
  function tick() {
    const a = A(); if (!a || !a.on() || !a.card() || !settled(a.card())) return; const k = keyOf(); if (k !== K0) { K0 = k; delete H[k] }      // пришли на пункт — считаем заново
    const h = H[k] || (H[k] = { n: 0, ok: 0 }), s = scan(); if (!s) return; const n = Object.values(s.c).reduce((x, y) => x + y, 0);
    if (!n) { if (h.n && !h.ok) { h.ok = 1; fixed.push(a.num()); fixed = fixed.slice(-12) } h.miss = 0 }
    else if (h.gr === 1 && a.ungrow) { if ((h.miss = (h.miss || 0) + 1) >= 2) { h.gr = 2; GR.add(k); h.miss = 0; T0 = Date.now(); a.ungrow() } }      // 30.12: крупнее — а через секунду что-то налезло: вернуть и на этом пункте больше не пробовать
    else if (s.on && Date.now() - T0 > 700) { h.miss = (h.miss || 0) + 1; if (h.miss >= (h.n ? 3 : 2) && h.how === "font" && n >= h.b) { h.n = 9; h.how = ""; h.miss = 0; T0 = Date.now(); if (a.undo) a.undo() }      // 25.12: шрифт уменьшили, а ошибок не меньше — дело не в шрифте: вернуть и больше не мельчить
      else if (h.miss >= (h.n ? 3 : 2) && h.n < 7) { h.b = n; h.n++; h.ok = 0; h.miss = 0; T0 = Date.now(); h.how = a.heal(h.n, s.c) } }      // два замера подряд — не случайный кадр
    /* 30.12: всё на месте, а шрифт мелкий — попробовать вернуть крупный (через 2 спокойных замера, потом ещё раз через ≈ 7 с) */
    if (n || !s.on || !a.small || GR.has(k) || (h.gn || 0) > 2 || !a.small()) h.cl = 0;
    else { h.cl = (h.cl || 0) + 1; if ((h.cl === 2 || h.cl === 9) && a.grow(() => { const q = scan(); return !!q && !Object.keys(q.c).length })) { h.gr = 1; h.gn = (h.gn || 0) + 1; h.cl = h.miss = 0; T0 = Date.now(); sig = "" } }
    const R = window.sdRing || {}, d = pack(s, h); last = d; const g = JSON.stringify(d); if (g !== sig) { sig = g; share(); paint() } }
  /* схема: координаты — от центра круга в долях радиуса (без круга — в долях экрана) */
  function pack(s, h) { const R = window.sdRing || {}, on = s.on, a = A(), nx = x => on ? (x - R.cx) / R.R : x / innerWidth, ny = y => on ? (y - R.cy) / R.R : y / innerHeight, q = v => Math.round(v * 1000) / 1000, V = on && a.vid();
    return { n: a.num(), p: a.page(), w: innerWidth, h: innerHeight, dp: Math.round((window.devicePixelRatio || 1) * 100), on: on ? 1 : 0, fs: s.fs, c: s.c, f: h.n || 0, ok: h.ok || 0, fx: [...new Set(fixed)], v: V ? [q(nx(V.l)), q(ny(V.t)), q(nx(V.r)), q(ny(V.b))] : 0, B: s.P.slice(0, 60).map(p => [p.k[0], q(nx(p.l)), q(ny(p.t)), q(nx(p.r)), q(ny(p.b)), s.bad.has(p) ? 1 : 0]) } }
  const send = o => { try { document.dispatchEvent(new CustomEvent("gm:send", { detail: { lay: o } })) } catch (e) { } };
  let shT = 0; const share = () => { if (role() !== "s" && role() !== "g" || !last) return; clearTimeout(shT); shT = setTimeout(() => send(last), 350) };

  /* ---------- преподаватель: 📐 на ободке ---------- */
  let peer = null, at = 0;
  document.addEventListener("gm:recv", e => { const m = e.detail && e.detail.lay; if (!m || typeof m !== "object") return;
    if (role() === "t") { if (m.B) { peer = m; at = Date.now(); paint() } return }
    if (m.q) { sig = ""; return tick() }
    if (["fit", "less", "more"].includes(m.go) && A()) { H = {}; GR.clear(); A().cmd(m.go); setTimeout(() => { sig = ""; tick() }, 900) } });
  const L = () => uk() ? { b: "Як вправа виглядає в учня (бачиш лише ти)", me: "У тебе", st: "В учня", none: "Екран учня ще не відповів", ok: "Усе на місці", fx: "Виправлено автоматично", font: "найдрібніший шрифт", other: n => `учень зараз в іншій вправі: ${n}`, noring: "без круга (телефон або мале вікно)", was: a => `За урок підправлено: ${a}`, go: { fit: "Вписати заново", less: "Менші вікна відео", more: "Більші вікна відео" }, gol: "На екрані учня:", e: { hit: "частини накладаються", out: "виходить за круг", vid: "під вікнами відео", btn: "під кнопками", cut: "обрізано краєм" } }
    : { b: "Как упражнение выглядит у ученика (видишь только ты)", me: "У тебя", st: "У ученика", none: "Экран ученика ещё не ответил", ok: "Всё на месте", fx: "Исправлено автоматически", font: "самый мелкий шрифт", other: n => `ученик сейчас в другом упражнении: ${n}`, noring: "без круга (телефон или маленькое окно)", was: a => `За урок подправлено: ${a}`, go: { fit: "Вписать заново", less: "Окна видео меньше", more: "Окна видео больше" }, gol: "На экране ученика:", e: { hit: "части налезли друг на друга", out: "выходит за круг", vid: "под окнами видео", btn: "под кнопками", cut: "обрезано краем" } };
  const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])), num = (v, a, b) => Math.max(a, Math.min(b, +v || 0));
  const probs = d => Object.keys(d && d.c || {}).filter(k => d.c[k]), stOf = d => !d ? "" : probs(d).length ? "bad" : d.f && d.ok ? "fix" : "ok";
  function svg(d) { if (!d) return `<svg viewBox="-1.1 -1.1 2.2 2.2"><circle r="1" fill="#F4F7FA" stroke="#C6D2DF" stroke-width=".02" stroke-dasharray=".06 .05"/></svg>`;
    const C = { t: "#8FA3BC", c: "#F0B347", b: "#D9C08A", g: "#7C6BE0", i: "#8CC3A5" }, on = d.on, r = b => { const [k, x0, y0, x1, y1, bad] = b, x = num(x0, -2, 2), y = num(y0, -2, 2), w = num(x1 - x0, 0, 4), h = num(y1 - y0, 0, 4); return `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx=".02" fill="${bad ? "#E5533D" : C[k] || "#8FA3BC"}" fill-opacity="${bad ? .75 : k === "b" ? .3 : .6}"/>` };
    const k = on ? 1 : num(d.h / d.w, .3, 2.4);
    return on ? `<svg viewBox="-1.1 -1.1 2.2 2.2"><circle r="1" fill="#FCFDFF" stroke="#AEBFD2" stroke-width=".05"/>${d.v ? `<rect x="${num(d.v[0], -2, 2)}" y="${num(d.v[1], -2, 2)}" width="${num(d.v[2] - d.v[0], 0, 4)}" height="${num(d.v[3] - d.v[1], 0, 4)}" rx=".04" fill="#5B6878"/>` : ""}${d.B.map(r).join("")}</svg>`
      : `<svg viewBox="0 0 1 1" preserveAspectRatio="none" style="aspect-ratio:${(1 / k).toFixed(3)}"><rect width="1" height="1" fill="#FCFDFF" stroke="#AEBFD2" stroke-width=".02"/>${d.B.map(r).join("")}</svg>` }
  function side(t, d) { const l = L(), p = probs(d); return `<div class="ly-c"><b>${t}</b>${svg(d)}${d ? `<small>${num(d.w, 0, 9999)} × ${num(d.h, 0, 9999)}${d.dp && d.dp !== 100 ? ` · ${num(d.dp, 0, 900)} %` : ""}</small><small>${l.font}: ${Math.round(num(d.fs, 0, 99))} px</small><p class="${p.length ? "bad" : d.f && d.ok ? "fix" : "ok"}">${p.length ? p.map(x => esc(l.e[x] || "")).join(", ") : d.f && d.ok ? "✓ " + l.fx : "✓ " + l.ok}</p>${d.on ? "" : `<small>${l.noring}</small>`}` : `<p>${l.none}</p>`}</div>` }
  const html = () => { const l = L(), same = !peer || !last || peer.n === last.n, fx = peer && Array.isArray(peer.fx) ? peer.fx.filter(x => /^[\dП📌.]{1,6}$/u.test(x)) : []; return `<div class="ly"><b class="ly-h">${l.b}</b><div class="ly-r">${side(l.me, last)}${side(l.st, peer)}</div>${same ? "" : `<p class="ly-n">${l.other(esc(String(peer.n).slice(0, 6)))}</p>`}${fx.length ? `<p class="ly-n">${l.was(esc(fx.join(", ")))}</p>` : ""}<div class="ly-b"><span>${l.gol}</span>${["fit", "less", "more"].map(k => `<button type="button" data-ly="${k}"${peer ? "" : " disabled"}>${l.go[k]}</button>`).join("")}</div></div>` };
  /* карточка — не под окнами видео (они поверх страницы): ниже них, а если там тесно — справа */
  function under() { const p = document.querySelector(".sd-gm-pop"), V = A() && A().vid(); if (!p || p.hidden || !p.querySelector(".ly") || !V) return; const r = p.getBoundingClientRect(); if (r.top >= V.b || r.left >= V.r || r.right <= V.l) return;
    if (V.b + 8 + r.height <= innerHeight - 8) p.style.top = Math.round(p.offsetTop + V.b + 8 - r.top) + "px"; else if (V.r + 10 + r.width <= innerWidth - 8) p.style.left = Math.round(p.offsetLeft + V.r + 10 - r.left) + "px"; else p.style.top = Math.round(p.offsetTop + innerHeight - 8 - r.height - r.top) + "px" }
  function paint() { const st = peer ? stOf(peer) : ""; QA("[data-lay]").forEach(b => { if (b.dataset.lay !== st) b.dataset.lay = st }); const p = document.querySelector(".sd-gm-pop .ly"); if (p) { const t = document.createElement("div"); t.innerHTML = html(); const n = t.firstChild; if (p.innerHTML !== n.innerHTML) p.innerHTML = n.innerHTML } }
  document.addEventListener("click", e => { const b = e.target.closest && e.target.closest("[data-ly]"); if (!b || role() !== "t") return; e.stopPropagation(); send({ go: b.dataset.ly }) }, true);
  const css = document.createElement("style"); css.textContent = `.ly{min-width:300px}.ly-h{display:block;margin:0 0 10px;font-size:15px}.ly-r{display:grid;grid-template-columns:1fr 1fr;gap:14px}.ly-c{text-align:center;font-size:14px}.ly-c>b{display:block;margin-bottom:5px}.ly-c svg{display:block;width:100%;max-height:150px;margin:0 auto 6px}.ly-c small{display:block;color:#5A6B80;font-size:12.5px;line-height:1.4}.ly-c p{margin:5px 0 0;font-size:13.5px;line-height:1.35;color:#1F7A55}.ly-c p.bad{color:#B8402E;font-weight:600}.ly-c p.fix{color:#8A6100}.ly-n{margin:9px 0 0;font-size:13px;color:#5A6B80}
.ly-b{display:flex;flex-wrap:wrap;gap:7px;align-items:center;margin-top:12px;font-size:13px}.ly-b span{width:100%;color:#5A6B80}.ly-b button{border:1px solid #C3D0DE;border-radius:12px;background:#fff;padding:6px 11px;font:600 13px/1.2 inherit;font-family:inherit;color:#2F4763;cursor:pointer}.ly-b button:hover{background:#EEF4FA}.ly-b button:disabled{opacity:.45}
[data-lay="bad"].sd-gm-rb{background:linear-gradient(#FFE9E6,#F7C3BC)!important;border-color:#CC5A4B!important}[data-lay="fix"].sd-gm-rb{background:linear-gradient(#FFF6DC,#FBE3A4)!important;border-color:#D9A72E!important}`; document.head.appendChild(css);

  window.SdLay = { v: 3, scan, tick, state: () => ({ last, peer }), tool: show => ({ ico: "📐", t: L().b, lay: peer ? stOf(peer) : "", fn: b => { if (!peer) send({ q: 1 }); show(b, html(), 430); setTimeout(() => under(), 30) } }) };
  setInterval(() => { try { tick() } catch (e) { if (window.console) console.warn("lay", e) } }, 900);
  document.addEventListener("gm:link", () => { sig = ""; if (role() === "t") send({ q: 1 }) });
  if (role() === "t") { let k = 0; const it = setInterval(() => { if (peer || ++k > 20) return clearInterval(it); send({ q: 1 }) }, 3000) }
  document.dispatchEvent(new CustomEvent("sd:pace"));
})();
