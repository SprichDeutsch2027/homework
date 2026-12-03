/* «Школа»: школьные предметы и темы по классам — немецкая школа (объяснения простым немецким) и американская (простым английским),
   подсказки и «Объясни проще» — на родном языке ученика (укр/рус). Читатель — ребёнок.
   Этап 1 (3.12.2026): карта 1 класса (data/school/map.json: класс → предмет → темы), страницы тем готовятся.
   Основа: KMK-Bildungsstandards (Deutsch, Mathematik), Perspektivrahmen Sachunterricht (GDSU); Common Core (Math, ELA), NGSS (Science).
   Маршруты: #/school, #/school/<de|en>, #/school/<de|en>/<класс>. Работает без профиля. План — claude/ПЛАН_Школа.md в проекте. */
const SCX = {
  uk: { title: "Школа", sub: "Шкільні предмети простою мовою — клас за класом", de: "Німецька школа", en: "Американська школа",
        cls: "клас", soon: "готуємо", topics: "тем", base: "Основа", pick: "Обери клас",
        hi: { de: "Я Ірина. Тут теми німецької школи: пояснюю простою німецькою, а коли незрозуміло — є «Поясни простіше».",
              en: "Я Ірина. Тут теми американської школи: пояснюю простою англійською, а коли незрозуміло — є «Поясни простіше»." },
        g1: "Почнемо з 1 класу — сторінки тем готуємо по черзі. Інші класи з'являться згодом.",
        tr: "🌐 Переклад", easy: "🙋 Поясни простіше", easier: "🙋 Ще простіше", again: "🔊 Ще раз", next: "Далі →", prev: "← Назад",
        dict: "📒 Словничок теми", check: "Перевіримо себе →", quiz: "Перевірка", score: "Правильно", of: "з", redo: "Ще раз", back: "← До класу",
        nextT: "Наступна тема →", ok: ["Так!", "Супер!", "Молодець!"], no: ["Майже!", "Не зовсім", "Нічого, розберемося"], step: "Крок", tapw: "Торкнись слова — почуєш його" },
  ru: { title: "Школа", sub: "Школьные предметы простым языком — класс за классом", de: "Немецкая школа", en: "Американская школа",
        cls: "класс", soon: "готовим", topics: "тем", base: "Основа", pick: "Выбери класс",
        hi: { de: "Я Ирина. Здесь темы немецкой школы: объясняю простым немецким, а если непонятно — есть «Объясни проще».",
              en: "Я Ирина. Здесь темы американской школы: объясняю простым английским, а если непонятно — есть «Объясни проще»." },
        g1: "Начнём с 1 класса — страницы тем готовим по очереди. Другие классы появятся позже.",
        tr: "🌐 Перевод", easy: "🙋 Объясни проще", easier: "🙋 Ещё проще", again: "🔊 Ещё раз", next: "Дальше →", prev: "← Назад",
        dict: "📒 Словарик темы", check: "Проверим себя →", quiz: "Проверка", score: "Правильно", of: "из", redo: "Ещё раз", back: "← К классу",
        nextT: "Следующая тема →", ok: ["Да!", "Супер!", "Молодец!"], no: ["Почти!", "Не совсем", "Ничего, разберёмся"], step: "Шаг", tapw: "Тапни слово — услышишь его" } };
const SC = { map: null };
const scT = () => SCX[grL()] || SCX.uk;
const scTL = () => { try { return localStorage.getItem("school_tl") === "en" ? "en" : "de" } catch (e) { return "de" } };
async function scMap() { if (!SC.map) SC.map = await fetch("data/school/map.json", { cache: "no-cache" }).then(r => r.json()).catch(() => ({})); return SC.map }

const scBest = tl => { try { return JSON.parse(localStorage.getItem("school_done_" + tl) || "{}") } catch (e) { return {} } };
async function viewSchool(parts) {
  if (parts[4]) return viewSchoolTopic(parts[1], +parts[2], parts[3], parts[4]);
  const T = scT(), lg = grL(), M = await scMap();
  let tl = parts[1] === "en" || parts[1] === "de" ? parts[1] : scTL(); try { localStorage.setItem("school_tl", tl) } catch (e) { }
  const S = M[tl] || { grades: [], max: 12 }, have = S.grades.map(x => x.g), g = +(parts[2] || have[0] || 1), G = S.grades.find(x => x.g === g);
  const best = scBest(tl);
  const grades = Array.from({ length: S.max || 12 }, (_, i) => i + 1);
  app().innerHTML = grHead() + `<div class="gram school"><div class="grhd"><div><h1>${T.title}</h1><p class="mute">${T.sub}</p></div></div>
    <div class="scsw" role="tablist">${["de", "en"].map(k => `<a role="tab" class="tog ${tl === k ? "on" : ""}" href="#/school/${k}" aria-selected="${tl === k}">${k === "de" ? "🇩🇪" : "🇺🇸"} ${T[k]}</a>`).join("")}</div>
    <div class="grstage small scstage"><div class="grbubble l" id="scb">${esc(T.hi[tl])}</div>
      <img class="grwho l" id="scw" src="${grSP("irina", "talk")}" alt=""><img class="grwho r" src="${grSP(tl === "de" ? "danya" : "rosa", "idle")}" alt=""></div>
    <h3 class="grlv">${T.pick}</h3>
    <nav class="scgr">${grades.map(n => have.includes(n) ? `<a class="scg ${n === g ? "on" : ""}" href="#/school/${tl}/${n}"><b>${n}</b><small>${T.cls}</small></a>`
      : `<span class="scg off" title="${T.soon}"><b>${n}</b><small>${T.cls}</small></span>`).join("")}</nav>
    ${G ? `<p class="mute scnote">${esc(T.g1)}</p><div class="scsubs">${G.subjects.map(s => `<section class="scsub">
      <h2><span class="scico">${s.ico}</span><span><b>${esc(s.t)}</b><small>${esc(s[lg] || s.uk)} · ${s.topics.length} ${T.topics}</small></span></h2>
      <ol class="sctops">${s.topics.map(t => t.ready ? `<li class="ready"><a href="#/school/${tl}/${g}/${s.id}/${t.id}"><span><b>${esc(t.t)}</b><small>${esc(t[lg] || t.uk)}</small></span>${best[`${g}/${s.id}/${t.id}`] ? `<i class="scok">✓ ${best[`${g}/${s.id}/${t.id}`].join("/")}</i>` : `<i class="scgo">→</i>`}</a></li>`
        : `<li><span><b>${esc(t.t)}</b><small>${esc(t[lg] || t.uk)}</small></span><i class="scsoon">${T.soon}</i></li>`).join("")}</ol>
      <p class="scsrc">${T.base}: ${esc(s.src)}</p></section>`).join("")}</div>` : ""}</div>`;
  const w = $("#scw"); setTimeout(() => { if (w && w.isConnected) w.src = grSP("irina", "idle") }, 2600);
}

/* ================= Страница темы =================
   Данные — data/school/<de|en>/<класс>/<предмет>/<тема>.json:
   steps: [{say (простой немецкий / английский), tr {ru,uk}, easy [{ru,uk} — «Объясни проще», {ru,uk} — «Ещё проще»], anim {k:…}, who 0|1}],
   words: [[слово, ru, uk]], quiz: [{q, opts, ok, why {ru,uk}, anim?}]. Персонажи — cast [учитель, ученик].
   Озвучка — grSpeak (записи нейроголосов, если есть; иначе голос браузера). */
async function viewSchoolTopic(tl, g, sid, tid) {
  const T = scT(), lg = grL(), M = await scMap();
  const S = (M[tl] || { grades: [] }).grades.find(x => x.g === g), sub = S && S.subjects.find(x => x.id === sid);
  const d = await fetch(`data/school/${tl}/${g}/${sid}/${tid}.json`, { cache: "no-cache" }).then(r => r.ok ? r.json() : null).catch(() => null);
  if (!d || !sub) { location.hash = `#/school/${tl}/${g}`; return }
  if (typeof voLoad === "function") voLoad(tl);
  const [A, B] = d.cast || ["irina", "danya"], N = d.steps.length, back = `#/school/${tl}/${g}`;
  app().innerHTML = grHead() + `<div class="gram school sctopic"><div class="rdhead"><a href="${back}" class="chip">←</a><b class="rdt">${esc(d.t)}</b><span class="lvb">${sub.ico} ${g}</span></div>
    <p class="mute sctsub">${esc(d[lg] || d.uk)}</p>
    <div class="scdots" id="scd">${d.steps.map((_, i) => `<i data-i="${i}"></i>`).join("")}<i class="q">✓</i></div>
    <div class="grstage small scstage"><div class="grbubble l" id="scb"></div>
      <img class="grwho l" id="wa" src="${grSP(A, "idle")}" alt=""><img class="grwho r" id="wb" src="${grSP(B, "idle")}" alt=""></div>
    <div class="scanim" id="sca" aria-hidden="true"></div>
    <div class="row sctools" id="sct"></div><div class="schelp" id="sch" hidden></div><div id="scq"></div></div>`;
  const wa = $("#wa"), wb = $("#wb"), bub = $("#scb"), help = $("#sch");
  const who = n => n ? B : A, pose = (n, st) => { (n ? wb : wa).src = grSP(who(n), st); (n ? wa : wb).src = grSP(who(1 - n), "idle") };
  const say = (txt, n) => grSpeak(txt, tl, .85, who(n || 0));
  const dots = i => $$("#scd i").forEach((e, k) => { e.classList.toggle("on", k === i); e.classList.toggle("done", k < i) });
  const showHelp = (txt, ico) => { help.hidden = false; help.innerHTML = `<img src="${grSP(A, "talk")}" alt=""><p>${ico ? ico + " " : ""}${esc(txt)}</p>`; help.style.animation = "none"; help.offsetHeight; help.style.animation = "" };
  let i = 0;
  const step = () => {
    const st = d.steps[i], n = st.who || 0; dots(i); help.hidden = true; $("#scq").innerHTML = "";
    pose(n, "talk"); bub.className = "grbubble " + (n ? "r" : "l"); bub.textContent = st.say; bub.style.animation = "none"; bub.offsetHeight; bub.style.animation = "";
    $("#sca").innerHTML = scAnim(st.anim);
    say(st.say, n); setTimeout(() => { if (wa.isConnected) pose(n, "idle") }, 2500);
    let lvl = 0;
    $("#sct").innerHTML = `<button class="ghost" id="bsay">${T.again}</button><button class="ghost" id="btr">${T.tr}</button><button class="ghost" id="beasy">${T.easy}</button>
      <span class="sp"></span>${i ? `<button class="ghost" id="bprev">${T.prev}</button>` : ""}<button class="main" id="bnext">${i < N - 1 ? T.next : T.dict}</button>`;
    $("#bsay").onclick = () => { $("#sca").innerHTML = scAnim(st.anim); say(st.say, n) };
    $("#btr").onclick = () => showHelp(st.tr[lg] || st.tr.uk, "🌐");
    $("#beasy").onclick = () => { const e = st.easy[Math.min(lvl, st.easy.length - 1)]; showHelp(e[lg] || e.uk, "🙋"); $("#sca").innerHTML = scAnim(st.anim);
      lvl++; $("#beasy").textContent = lvl < st.easy.length ? T.easier : T.easy; if (lvl >= st.easy.length) lvl = 0; pose(0, "talk") };
    if ($("#bprev")) $("#bprev").onclick = () => { i--; step() };
    $("#bnext").onclick = () => { if (i < N - 1) { i++; step() } else words() };
  };
  const words = () => {
    dots(N); help.hidden = true; $("#sca").innerHTML = ""; pose(1, "wup"); bub.className = "grbubble r"; bub.textContent = T.dict;
    $("#sct").innerHTML = "";
    $("#scq").innerHTML = `<p class="mute small">${T.tapw}</p><div class="scwords">${d.words.map(w => `<button class="scw" data-w="${esc(w[0])}"><b>${esc(w[0])}</b><small>${esc(lg === "ru" ? w[1] : w[2])}</small></button>`).join("")}</div>
      <div class="row scgo"><button class="ghost" id="bprev">${T.prev}</button><button class="main big" id="bq">${T.check}</button></div>`;
    $$(".scw").forEach(b => b.onclick = () => say(b.dataset.w));
    $("#bprev").onclick = () => { i = N - 1; step() };
    $("#bq").onclick = () => quiz(0, 0);
  };
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const quiz = (q, sc) => {
    if (q >= d.quiz.length) return finish(sc);
    const it = d.quiz[q], o = shuffle(it.opts.map((t, k) => [t, k]));
    dots(N); help.hidden = true; pose(1, "idle"); bub.className = "grbubble r"; bub.textContent = `${T.quiz} ${q + 1} / ${d.quiz.length}`;
    $("#sca").innerHTML = it.anim ? scAnim(it.anim) : ""; $("#sct").innerHTML = "";
    $("#scq").innerHTML = `<div class="grq scqq">${esc(it.q)} <button class="say" id="qsay">🔊</button></div><div class="gropts">${o.map(([t, k]) => `<button class="gro scbig" data-k="${k}">${esc(t)}</button>`).join("")}</div>`;
    say(it.q, 1); $("#qsay").onclick = () => say(it.q, 1);
    $$("#scq .gro").forEach(b => b.onclick = () => { const good = +b.dataset.k === it.ok;
      $$("#scq .gro").forEach(z => { z.disabled = true; if (+z.dataset.k === it.ok) z.classList.add("ok") }); if (!good) b.classList.add("no");
      pose(good ? 0 : 1, good ? "cheer" : "oops"); bub.textContent = good ? pick(T.ok) : pick(T.no);
      showHelp(it.why[lg] || it.why.uk, good ? "✓" : "🙋");
      $("#scq").insertAdjacentHTML("beforeend", `<div class="row scgo"><button class="main" id="qn">${T.next}</button></div>`); $("#qn").onclick = () => quiz(q + 1, sc + (good ? 1 : 0)) });
  };
  const finish = sc => {
    const key = `${g}/${sid}/${tid}`, b = scBest(tl); if (!b[key] || sc >= b[key][0]) { b[key] = [sc, d.quiz.length]; try { localStorage.setItem("school_done_" + tl, JSON.stringify(b)) } catch (e) { } }
    $$("#scd i").forEach(e => e.classList.add("done")); help.hidden = true; $("#sca").innerHTML = "";
    pose(0, "cheer"); wb.src = grSP(B, sc >= d.quiz.length - 1 ? "cheer" : "idle"); bub.className = "grbubble l"; bub.textContent = `${T.score}: ${sc} ${T.of} ${d.quiz.length}${sc === d.quiz.length ? " 🎉" : ""}`;
    const ready = sub.topics.filter(t => t.ready), nx = ready[ready.findIndex(t => t.id === tid) + 1];
    $("#scq").innerHTML = `<div class="row scgo"><button class="ghost" id="qr">${T.redo}</button><a class="btn ghost" href="${back}">${T.back}</a>${nx ? `<a class="main btn" href="#/school/${tl}/${g}/${sid}/${nx.id}">${T.nextT}</a>` : ""}</div>`;
    $("#qr").onclick = () => viewSchoolTopic(tl, g, sid, tid);
  };
  step();
}

/* ---- анимации шагов: SVG с CSS-анимацией (sa-*) ---- */
function scAnim(a) {
  if (!a) return "";
  const svg = (w, h, body) => `<svg viewBox="0 0 ${w} ${h}" class="sa">${body}</svg>`;
  const apple = (x, y, c, cls, dl) => `<g class="${cls}" style="--d:${dl}s"><circle cx="${x}" cy="${y}" r="14" fill="${c}"/><path d="M${x} ${y - 13}q1-6 5-8" stroke="#6b4a2b" stroke-width="2" fill="none"/><ellipse cx="${x + 6}" cy="${y - 17}" rx="5" ry="2.6" fill="#2b8a3e" transform="rotate(-25 ${x + 6} ${y - 17})"/><circle cx="${x - 5}" cy="${y - 4}" r="3.5" fill="#fff" opacity=".35"/></g>`;
  const dot = (x, y, c, cls, dl) => `<circle class="${cls}" style="--d:${dl}s" cx="${x}" cy="${y}" r="13" fill="${c}"/>`;
  const num = (x, y, t, dl, sz, col) => `<text class="sa-pop" style="--d:${dl}s" x="${x}" y="${y}" text-anchor="middle" font-size="${sz || 18}" font-weight="700" fill="${col || "#1C2238"}">${t}</text>`;
  if (a.k === "objs") {
    const n = a.a + a.b, gap = a.b ? 22 : 0, W = Math.max(300, n * 34 + gap + 30), x0 = (W - (n * 34 + gap)) / 2 + 17, f = /^dot/.test(a.icon || "") ? dot : apple;
    let s = "";
    for (let k = 0; k < n; k++) { const sec = k >= a.a, x = x0 + k * 34 + (sec ? gap : 0);
      s += f(x, 52, sec ? (a.icon === "dot2" ? "#1971c2" : a.icon === "dot" ? "#F08C00" : "#e8590c") : (a.icon === "dot2" ? "#e03131" : a.icon === "dot" ? "#1971c2" : "#e03131"), sec ? "sa-in" : "sa-pop", sec ? .5 + (k - a.a) * .25 : k * .12);
      if (a.count) s += num(x, 98, k + 1, 1.2 + k * .45) }
    return svg(W, 110, s);
  }
  if (a.k === "eq") {
    const tok = a.s.split(" "), W = Math.max(300, tok.length * 46), x0 = (W - tok.length * 46) / 2 + 23, eqi = tok.indexOf("=");
    let s = tok.map((t, k) => num(x0 + k * 46, 62, t, k * .35, 40, /[+\-=]/.test(t) ? "#DC3F5B" : "#1C2238")).join("");
    if (a.mark) { const L = a.mark;
      if (L[0]) s += `<path class="sa-pop" style="--d:${tok.length * .35}s" d="M${x0 - 16} 76h${(eqi - 1) * 46 + 32}" stroke="#B87500" stroke-width="3" stroke-linecap="round"/>` + num(x0 + (eqi - 1) * 23, 100, L[0], tok.length * .35, 17, "#B87500");
      if (L[1]) { const xr = x0 + (tok.length - 1) * 46; s += `<path class="sa-pop" style="--d:${tok.length * .35 + .4}s" d="M${xr - 16} 76h32" stroke="#0E9F78" stroke-width="3" stroke-linecap="round"/>` + num(xr, 100, L[1], tok.length * .35 + .4, 17, "#0E9F78") } }
    return svg(W, 110, s);
  }
  if (a.k === "line") {
    const mx = a.max || 10, W = 360, x = v => 20 + v * (320 / mx);
    let s = `<path d="M10 70H350" stroke="#1C2238" stroke-width="2.5"/>`;
    const hop = a.hop || 0, end = a.from + hop, sg = hop < 0 ? -1 : 1, mk = a.mark || [];
    for (let v = 0; v <= mx; v++) s += `<path d="M${x(v)} 63v14" stroke="#1C2238" stroke-width="2"/><text x="${x(v)}" y="97" text-anchor="middle" font-size="15" fill="${v === a.from ? "#1971c2" : (hop && v === end) || mk.includes(v) ? (mk.includes(v) ? "#F08C00" : "#2b8a3e") : "#636A82"}" font-weight="${v === a.from || (hop && v === end) || mk.includes(v) ? 700 : 400}">${v}</text>`;
    s += `<circle cx="${x(a.from)}" cy="70" r="7" fill="#1971c2"/>`;
    mk.forEach((v, k) => { s += `<circle class="sa-pop" style="--d:${.5 + k * .4}s" cx="${x(v)}" cy="70" r="7" fill="#F08C00"/>` });
    for (let k = 0; k < Math.abs(hop); k++) { const x1 = x(a.from + sg * k), x2 = x(a.from + sg * (k + 1));
      s += `<path class="sa-draw" style="--d:${.4 + k * .6}s" d="M${x1} 64Q${(x1 + x2) / 2} ${28} ${x2} 64" stroke="#F08C00" stroke-width="3" fill="none" stroke-linecap="round" pathLength="1"/>` + num((x1 + x2) / 2, 36, sg > 0 ? "+1" : "−1", .5 + k * .6, 13, "#F08C00") }
    if (hop) s += `<circle class="sa-pop" style="--d:${.4 + Math.abs(hop) * .6}s" cx="${x(end)}" cy="70" r="8" fill="#2b8a3e"/>`;
    return svg(W, 110, s);
  }
  if (a.k === "frame") {
    const cw = 34, x0 = 30, y0 = 14; let s = "", k = 0;
    for (let r = 0; r < 2; r++) for (let c = 0; c < 5; c++, k++) {
      const cx = x0 + c * cw, cy = y0 + r * cw, ghost = a.ghost && k >= a.n && k < a.n + a.ghost;
      s += `<rect x="${cx}" y="${cy}" width="${cw}" height="${cw}" fill="${ghost ? "#FFF3D6" : "#fff"}" stroke="${ghost ? "#F08C00" : "#1C2238"}" stroke-width="${ghost ? 2.5 : 2}" ${ghost ? 'stroke-dasharray="5 4"' : ""}/>`;
      if (k < a.n) s += dot(cx + cw / 2, cy + cw / 2, "#1971c2", "sa-pop", k * .08).replace('r="13"', 'r="11"');
      else if (a.fill && k < a.n + a.fill) s += dot(cx + cw / 2, cy + cw / 2, "#F08C00", "sa-in", .8 + (k - a.n) * .3).replace('r="13"', 'r="11"');
    }
    if (a.out) for (let j = 0; j < a.out; j++) s += dot(x0 + 5 * cw + 30 + j * 28, y0 + cw, "#F08C00", "sa-in", 1.6 + j * .3).replace('r="13"', 'r="11"');
    if (a.fill) s += num(x0 + 2.5 * cw, y0 + 2 * cw + 26, "10", 1.4, 18, "#2b8a3e") + (a.out ? num(x0 + 5 * cw + 30 + (a.out - 1) * 14, y0 + 2 * cw + 26, "+ " + a.out, 1.9, 18, "#F08C00") : "");
    return svg(360, 110, s);
  }
  if (a.k === "bond") {
    const c = (x, y, t, col, dl) => `<g class="sa-pop" style="--d:${dl}s"><circle cx="${x}" cy="${y}" r="22" fill="#fff" stroke="${col}" stroke-width="3"/><text x="${x}" y="${y + 8}" text-anchor="middle" font-size="22" font-weight="700" fill="${col}">${t}</text></g>`;
    return svg(300, 130, `<path class="sa-pop" style="--d:.3s" d="M150 46L95 88M150 46l55 42" stroke="#636A82" stroke-width="2.5"/>` + c(150, 28, a.n, "#1C2238", 0) + c(95, 100, a.a, "#F08C00", .6) + c(205, 100, a.b, "#1971c2", .9));
  }
  if (a.k === "swap") {
    return svg(320, 110, num(90, 48, `${a.a} + ${a.b}`, 0, 30) + num(230, 48, `${a.b} + ${a.a}`, .9, 30) +
      `<path class="sa-draw" style="--d:.4s" d="M70 62Q90 88 112 62" stroke="#F08C00" stroke-width="2.5" fill="none" pathLength="1" marker-end="url(#sa-ar)"/>` +
      `<defs><marker id="sa-ar" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#F08C00"/></marker></defs>` +
      num(160, 48, "=", .6, 30, "#DC3F5B") + num(160, 98, `= ${a.a + a.b}`, 1.4, 22, "#2b8a3e"));
  }
  if (a.k === "digit") {
    let s = num(90, 82, a.n, 0, 72, "#1C2238") + (a.w ? num(90, 104, a.w, .3, 16, "#B87500") : "");
    if (!a.n) s += `<ellipse class="sa-pop" style="--d:.5s" cx="240" cy="62" rx="62" ry="18" fill="#fff" stroke="#636A82" stroke-width="2.5"/>`;
    for (let k = 0; k < a.n; k++) s += dot(190 + (k % 5) * 26, 44 + Math.floor(k / 5) * 30, "#1971c2", "sa-pop", .4 + k * .2).replace('r="13"', 'r="11"');
    return svg(340, 112, s);
  }
  if (a.k === "cmp") {
    const col = (n, x0, c, d0) => { let s = ""; for (let k = 0; k < n; k++) s += dot(x0 + (k % 2) * 28, 18 + Math.floor(k / 2) * 26, c, "sa-pop", d0 + k * .1).replace('r="13"', 'r="11"'); return s };
    const H = 18 + Math.ceil(Math.max(a.a, a.b) / 2) * 26 + 34;
    let s = col(a.a, 70, "#1971c2", 0) + col(a.b, 250, "#F08C00", .4) + num(84, H - 6, a.a, .8, 24) + num(264, H - 6, a.b, .9, 24);
    if (a.sign && !a.croc) s += num(174, H / 2 + 12, a.sign, 1.3, 48, "#DC3F5B");
    if (a.croc) {          // пасть крокодила открыта к большему числу
      const op = a.sign === "<" ? 1 : -1, tx = 174 - op * 26, ox = 174 + op * 30, cy = H / 2 - 6;
      let t = ""; for (let k = 1; k <= 3; k++) { const f = k / 4, xu = tx + (ox - tx) * f, yu = cy - 26 * f, yl = cy + 26 * f;
        t += `<path d="M${xu - 4} ${yu + 1}l4 7l4 -7z" fill="#fff"/><path d="M${xu - 4} ${yl - 1}l4 -7l4 7z" fill="#fff"/>` }
      s += `<g class="sa-pop" style="--d:1.3s"><path d="M${ox} ${cy - 28}L${tx} ${cy}L${ox} ${cy + 28}" fill="none" stroke="#2b8a3e" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>${t}` +
        `<circle cx="${tx + op * 12}" cy="${cy - 18}" r="6" fill="#fff" stroke="#2b8a3e" stroke-width="2"/><circle cx="${tx + op * 13}" cy="${cy - 18}" r="2.5" fill="#1C2238"/></g>` }
    return svg(350, H, s);
  }
  if (a.k === "house") {
    const rows = a.rows || [], W = 240, H = 70 + Math.max(1, rows.length) * 34 + 6;
    let s = `<path class="sa-pop" d="M60 64L120 14L180 64Z" fill="#FBF1D9" stroke="#B87500" stroke-width="3" stroke-linejoin="round"/>` + num(120, 54, a.n, .2, 26, "#B87500");
    s += `<rect x="62" y="64" width="116" height="${Math.max(1, rows.length) * 34}" fill="#fff" stroke="#B87500" stroke-width="3"/><path d="M120 64v${Math.max(1, rows.length) * 34}" stroke="#B87500" stroke-width="2"/>`;
    rows.forEach((r, k) => { const y = 64 + k * 34; if (k) s += `<path d="M62 ${y}h116" stroke="#B87500" stroke-width="2"/>`;
      s += num(91, y + 25, r[0], .6 + k * .5, 22, "#1971c2") + num(149, y + 25, r[1], .8 + k * .5, 22, r[1] === "?" ? "#DC3F5B" : "#F08C00") });
    return svg(W, H, s);
  }
  if (a.k === "take") {
    const n = a.a, W = Math.max(300, n * 34 + 30), x0 = (W - n * 34) / 2 + 17; let s = "";
    for (let k = 0; k < n; k++) { const x = x0 + k * 34, gone = k >= n - a.b;
      s += gone ? `<g class="sa-out" style="--d:${.6 + (k - n + a.b) * .25}s">${apple(x, 52, "#e03131", "", 0)}</g><path class="sa-draw" style="--d:${.6 + (k - n + a.b) * .25}s" d="M${x - 15} 37l30 30" stroke="#1C2238" stroke-width="3" pathLength="1"/>`
        : apple(x, 52, "#e03131", "sa-pop", k * .08);
      if (a.count && !gone) s += num(x, 98, k + 1, 1.6 + k * .4) }
    return svg(W, 110, s);
  }
  if (a.k === "rev") {
    const c = a.a + a.b, L = a.fam ? [`${a.a} + ${a.b} = ${c}`, `${a.b} + ${a.a} = ${c}`, `${c} − ${a.b} = ${a.a}`, `${c} − ${a.a} = ${a.b}`] : [`${a.a} + ${a.b} = ${c}`, `${c} − ${a.b} = ${a.a}`];
    let s = L.map((t, k) => num(a.fam ? 90 + (k % 2) * 160 : 170, a.fam ? 36 + Math.floor(k / 2) * 46 : 36 + k * 56, t, k * .7, 26, k >= L.length / 2 ? "#e8590c" : "#1971c2")).join("");
    if (!a.fam) s += `<path class="sa-draw" style="--d:.5s" d="M262 30q34 26 0 52" stroke="#F08C00" stroke-width="3" fill="none" pathLength="1" marker-end="url(#sa-ar2)"/><defs><marker id="sa-ar2" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#F08C00"/></marker></defs>`;
    return svg(340, a.fam ? 110 : 112, s);
  }
  if (a.k === "half") {
    const h = Math.ceil(a.n / 2), W = 340; let s = `<path class="sa-draw" style="--d:.6s" d="M170 8V102" stroke="${a.mirror ? "#0B8FD0" : "#DC3F5B"}" stroke-width="${a.mirror ? 6 : 3}" ${a.mirror ? "" : 'stroke-dasharray="6 5"'} pathLength="1"/>`;
    for (let k = 0; k < a.n; k++) { const left = k < h, j = left ? k : k - h, x = left ? 150 - (j % 3) * 30 : 190 + (j % 3) * 30, y = 30 + Math.floor(j / 3) * 30;
      s += dot(x, y, left ? "#1971c2" : (a.mirror ? "#74c0fc" : "#F08C00"), left ? "sa-pop" : "sa-in", left ? k * .1 : 1 + j * .15).replace('r="13"', 'r="11"') }
    s += num(105, 104, h, 1.8, 18, "#1971c2") + num(235, 104, a.n - h, 1.9, 18, a.mirror ? "#0B8FD0" : "#F08C00");
    return svg(W, 112, s);
  }
  return "";
}
