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
        g1: "1 клас готовий: усі предмети й теми. Далі буде 2 клас.", gN: "Список тем уже є — сторінки тем готуємо по черзі.",
        tr: "🌐 Переклад", easy: "🙋 Поясни простіше", easier: "🙋 Ще простіше", again: "🔊 Ще раз", next: "Далі →", prev: "← Назад",
        dict: "📒 Словничок теми", check: "Перевіримо себе →", quiz: "Перевірка", score: "Правильно", of: "з", redo: "Ще раз", back: "← До класу",
        nextT: "Наступна тема →", ok: ["Так!", "Супер!", "Молодець!"], no: ["Майже!", "Не зовсім", "Нічого, розберемося"], step: "Крок", tapw: "Торкнись слова — почуєш його" },
  ru: { title: "Школа", sub: "Школьные предметы простым языком — класс за классом", de: "Немецкая школа", en: "Американская школа",
        cls: "класс", soon: "готовим", topics: "тем", base: "Основа", pick: "Выбери класс",
        hi: { de: "Я Ирина. Здесь темы немецкой школы: объясняю простым немецким, а если непонятно — есть «Объясни проще».",
              en: "Я Ирина. Здесь темы американской школы: объясняю простым английским, а если непонятно — есть «Объясни проще»." },
        g1: "1 класс готов: все предметы и темы. Дальше будет 2 класс.", gN: "Список тем уже есть — страницы тем готовим по очереди.",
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
    ${G ? `<p class="mute scnote">${esc(G.subjects.every(x => x.topics.every(t => t.ready)) ? T.g1 : T.gN)}</p><div class="scsubs">${G.subjects.map(s => `<section class="scsub">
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
  const bird = (x, y, c, cls, dl) => `<g class="${cls}" style="--d:${dl}s"><ellipse cx="${x}" cy="${y}" rx="14" ry="11" fill="${c}"/><circle cx="${x + 9}" cy="${y - 8}" r="7" fill="${c}"/><circle cx="${x + 11}" cy="${y - 10}" r="1.8" fill="#1C2238"/><path d="M${x + 15} ${y - 9}l6 2l-6 2z" fill="#F08C00"/><path d="M${x - 6} ${y - 2}q-6 -8 -14 -4q6 6 14 8z" fill="#fff" opacity=".45"/></g>`;
  const dot = (x, y, c, cls, dl) => `<circle class="${cls}" style="--d:${dl}s" cx="${x}" cy="${y}" r="13" fill="${c}"/>`;
  const num = (x, y, t, dl, sz, col) => `<text class="sa-pop" style="--d:${dl}s" x="${x}" y="${y}" text-anchor="middle" font-size="${sz || 18}" font-weight="700" fill="${col || "#1C2238"}">${t}</text>`;
  if (a.k === "objs") {
    const n = a.a + a.b, gap = a.b ? 22 : 0, W = Math.max(300, n * 34 + gap + 30), x0 = (W - (n * 34 + gap)) / 2 + 17, f = /^dot/.test(a.icon || "") ? dot : a.icon === "bird" ? bird : apple;
    let s = "";
    for (let k = 0; k < n; k++) { const sec = k >= a.a, x = x0 + k * 34 + (sec ? gap : 0);
      s += f(x, 52, a.icon === "bird" ? (sec ? "#74c0fc" : "#1971c2") : sec ? (a.icon === "dot2" ? "#1971c2" : a.icon === "dot" ? "#F08C00" : "#e8590c") : (a.icon === "dot2" ? "#e03131" : a.icon === "dot" ? "#1971c2" : "#e03131"), sec ? "sa-in" : "sa-pop", sec ? .5 + (k - a.a) * .25 : k * .12);
      if (a.count) s += num(x, 98, k + 1, 1.2 + k * .45) }
    return svg(W, 110, s);
  }
  if (a.k === "eq") {
    const tok = a.s.split(" "), wd = tok.map(t => t.length * 23 + 22), tot = wd.reduce((p, q) => p + q, 0), W = Math.max(300, tot + 20), eqi = tok.indexOf("=");
    const xs = []; let cx = (W - tot) / 2; wd.forEach(w => { xs.push(cx + w / 2); cx += w });
    let s = tok.map((t, k) => num(xs[k], 62, t, k * .35, 40, /^[+\-−=<>≠]$/.test(t) ? "#DC3F5B" : "#1C2238")).join("");
    if (a.mark) { const L = a.mark, l0 = xs[0] - wd[0] / 2 + 6, l1 = xs[eqi - 1] + wd[eqi - 1] / 2 - 6;
      if (L[0]) s += `<path class="sa-pop" style="--d:${tok.length * .35}s" d="M${l0} 76H${l1}" stroke="#B87500" stroke-width="3" stroke-linecap="round"/>` + num((l0 + l1) / 2, 100, L[0], tok.length * .35, 17, "#B87500");
      if (L[1]) { const xr = xs[tok.length - 1], hw = wd[tok.length - 1] / 2 - 6; s += `<path class="sa-pop" style="--d:${tok.length * .35 + .4}s" d="M${xr - hw} 76H${xr + hw}" stroke="#0E9F78" stroke-width="3" stroke-linecap="round"/>` + num(xr, 100, L[1], tok.length * .35 + .4, 17, "#0E9F78") } }
    return svg(W, 110, s);
  }
  if (a.k === "line") {
    const mx = a.max || 10, mn = a.min || 0, W = 360, x = v => 20 + (v - mn) * (320 / (mx - mn));
    let s = `<path d="M10 70H350" stroke="#1C2238" stroke-width="2.5"/>`;
    const hop = a.hop || 0, end = a.from + hop, sg = hop < 0 ? -1 : 1, mk = a.mark || [];
    for (let v = mn; v <= mx; v++) s += `<path d="M${x(v)} 63v14" stroke="#1C2238" stroke-width="2"/><text x="${x(v)}" y="97" text-anchor="middle" font-size="15" fill="${v === a.from ? "#1971c2" : (hop && v === end) || mk.includes(v) ? (mk.includes(v) ? "#F08C00" : "#2b8a3e") : "#636A82"}" font-weight="${v === a.from || (hop && v === end) || mk.includes(v) ? 700 : 400}">${v}</text>`;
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
      const ic = a.icon === "bird" ? bird : /^dot/.test(a.icon || "") ? dot : apple, cc = a.icon === "bird" ? "#1971c2" : "#e03131";
      s += gone ? `<g class="sa-out" style="--d:${.6 + (k - n + a.b) * .25}s">${ic(x, 52, cc, "", 0)}</g><path class="sa-draw" style="--d:${.6 + (k - n + a.b) * .25}s" d="M${x - 15} 37l30 30" stroke="#1C2238" stroke-width="3" pathLength="1"/>`
        : ic(x, 52, cc, "sa-pop", k * .08);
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
  if (a.k === "tens") {
    const grp = (t, o, x0, d0) => { let g = "", x = x0;
      for (let k = 0; k < t; k++, x += 26) { g += `<g class="sa-pop" style="--d:${d0 + k * .3}s">`; for (let j = 0; j < 10; j++) g += `<rect x="${x}" y="${8 + j * 9}" width="18" height="9" fill="#1971c2" stroke="#fff" stroke-width="1"/>`; g += `</g>` }
      for (let k = 0; k < o; k++) g += `<rect class="sa-pop" style="--d:${d0 + .4 + t * .3 + k * .2}s" x="${x + 6}" y="${89 - k * 12}" width="11" height="11" fill="#F08C00"/>`;
      return g + num(x0 + 30, 116, `${t * 10 + o}`, d0 + 1, 18, "#1C2238") };
    return svg(340, 124, a.t2 === undefined ? grp(a.t, a.o, 130, 0) : grp(a.t, a.o, 40, 0) + `<path d="M170 10v100" stroke="#E2E5EE" stroke-width="2"/>` + grp(a.t2, a.o2, 210, .8));
  }
  if (a.k === "field") {
    const cw = 28, x0 = 22, y0 = 10; let s = "";
    for (let r = 0; r < 2; r++) for (let c = 0; c < 10; c++) { const k = r * 10 + c, cx = x0 + c * cw + (c >= 5 ? 6 : 0), cy = y0 + r * cw;
      s += `<rect x="${cx}" y="${cy}" width="${cw}" height="${cw}" fill="#fff" stroke="#1C2238" stroke-width="1.6"/>`;
      if (k < a.n) s += dot(cx + cw / 2, cy + cw / 2, "#1971c2", "sa-pop", k * .05).replace('r="13"', 'r="9.5"');
      else if (a.fill && k < a.n + a.fill) s += dot(cx + cw / 2, cy + cw / 2, "#F08C00", "sa-in", .8 + (k - a.n) * .3).replace('r="13"', 'r="9.5"');
      else if (a.more && r === 1 && c < a.more && a.n <= 10) s += dot(cx + cw / 2, cy + cw / 2, "#F08C00", "sa-in", 1.6 + c * .3).replace('r="13"', 'r="9.5"') }
    if (a.fill) s += num(x0 + 5 * cw + 3, y0 + 2 * cw + 24, a.more ? `10 + ${a.more} = ${10 + a.more}` : "10", 1.4, 17, "#2b8a3e");
    return svg(330, a.fill ? 100 : 76, s);
  }
  if (a.k === "steps3") {
    const col = ["#1971c2", "#DC3F5B", "#2b8a3e"];
    return svg(340, 90, a.items.map((t, k) => `<g class="sa-pop" style="--d:${k * .5}s"><rect x="${10 + k * 112}" y="16" width="96" height="50" rx="12" fill="#fff" stroke="${col[k]}" stroke-width="3"/>` +
      `<text x="${58 + k * 112}" y="48" text-anchor="middle" font-size="${t.length > 7 ? 14 : 17}" font-weight="700" fill="${col[k]}">${t}</text></g>` + (k < 2 ? `<path d="M${108 + k * 112} 41h12" stroke="#636A82" stroke-width="2.5"/>` : "")).join(""));
  }
  if (a.k === "shapes") {
    const SH = { kreis: (x, y) => `<circle cx="${x}" cy="${y}" r="30"/>`, dreieck: (x, y) => `<path d="M${x} ${y - 32}L${x + 34} ${y + 26}H${x - 34}Z"/>`,
      viereck: (x, y) => `<path d="M${x - 30} ${y - 22}L${x + 26} ${y - 30}L${x + 34} ${y + 26}L${x - 24} ${y + 22}Z"/>`, rechteck: (x, y) => `<rect x="${x - 40}" y="${y - 24}" width="80" height="48"/>`,
      quadrat: (x, y) => `<rect x="${x - 29}" y="${y - 29}" width="58" height="58"/>` };
    const CN = { dreieck: [[0, -32], [34, 26], [-34, 26]], viereck: [[-30, -22], [26, -30], [34, 26], [-24, 22]] };
    const col = ["#1971c2", "#DC3F5B", "#0E9F78", "#B87500", "#7357F6"], n = a.list.length, W = Math.max(200, n * 100);
    return svg(W, 100, a.list.map((k, i) => { const x = W / n * (i + .5), y = 46;
      return `<g class="sa-pop" style="--d:${i * .35}s" fill="${col[i % 5]}33" stroke="${col[i % 5]}" stroke-width="3.5" stroke-linejoin="round">${SH[k](x, y)}</g>` +
        (a.corners && CN[k] ? CN[k].map(([dx, dy], j) => `<circle class="sa-pop" style="--d:${.6 + j * .35}s" cx="${x + dx}" cy="${y + dy}" r="6" fill="#F08C00"/>`).join("") : "") }).join(""));
  }
  if (a.k === "pos") {
    const box = (x, y) => `<rect x="${x}" y="${y}" width="70" height="56" rx="4" fill="#D9A55B" stroke="#8a5a1f" stroke-width="2.5"/><path d="M${x} ${y + 16}h70" stroke="#8a5a1f" stroke-width="2"/>`;
    const ball = (x, y) => `<g class="sa-pop" style="--d:.5s"><circle cx="${x}" cy="${y}" r="16" fill="#DC3F5B"/><path d="M${x - 16} ${y}q16 -10 32 0M${x} ${y - 16}q-8 16 0 32" stroke="#fff" stroke-width="2.5" fill="none"/></g>`;
    const fl = `<path d="M10 112H330" stroke="#636A82" stroke-width="2"/>`;
    if (a.rel === "links") return svg(340, 118, fl + box(150, 56) + ball(118, 96));
    if (a.rel === "rechts") return svg(340, 118, fl + box(120, 56) + ball(222, 96));
    if (a.rel === "oben") return svg(340, 118, fl + box(135, 56) + ball(170, 40));
    if (a.rel === "zwischen") return svg(340, 118, fl + box(70, 56) + box(200, 56) + ball(170, 96));
    if (a.rel === "unten") return svg(340, 118, fl + `<rect x="90" y="30" width="160" height="10" rx="3" fill="#8a5a1f"/><path d="M100 40v72M240 40v72" stroke="#8a5a1f" stroke-width="7"/>` + ball(170, 96));
    if (a.rel === "hand") { const hand = (x, mir, lab, c) => `<g transform="translate(${x} 0) scale(${mir} 1)"><path d="M-22 108V52q0-6 6-6t6 6V36q0-6 6-6t6 6v-4q0-6 6-6t6 6v8q0-6 6-6t6 6v34q0 22-22 34z" fill="#FFD8A8" stroke="#B87500" stroke-width="2"/>` +
        `<path class="${c ? "sa-pop" : ""}" style="--d:.6s" d="M-16 52L-44 40" stroke="#B87500" stroke-width="12" stroke-linecap="round"/><path d="M-16 52L-44 40" stroke="#FFD8A8" stroke-width="8" stroke-linecap="round"/></g>` +
        `<text x="${x}" y="22" text-anchor="middle" font-size="15" font-weight="700" fill="${c ? "#DC3F5B" : "#636A82"}">${lab}</text>`;
      return svg(340, 118, hand(110, -1, "L = links", true) + hand(230, 1, "rechts", false)) }
    return "";
  }
  if (a.k === "pat") {
    const C = { r: "#e03131", b: "#1971c2", y: "#FAB005", g: "#2b8a3e" }, n = a.seq.length, W = Math.max(300, n * 50 + 20), x0 = (W - n * 50) / 2 + 25;
    return svg(W, 90, a.seq.map((c, k) => { const x = x0 + k * 50, y = 44, d = k * .25;
      if (c === "?") return `<g class="sa-pop" style="--d:${d}s"><rect x="${x - 20}" y="${y - 20}" width="40" height="40" rx="10" fill="#FFF3D6" stroke="#F08C00" stroke-width="2.5" stroke-dasharray="5 4"/><text x="${x}" y="${y + 8}" text-anchor="middle" font-size="22" font-weight="700" fill="#F08C00">?</text></g>`;
      const sh = c === "t" ? `<path d="M${x} ${y - 19}L${x + 19} ${y + 15}H${x - 19}Z" fill="#DC3F5B"/>` : c === "c" ? `<circle cx="${x}" cy="${y}" r="18" fill="#1971c2"/>` : `<circle cx="${x}" cy="${y}" r="18" fill="${C[c]}"/>`;
      return `<g class="sa-pop" style="--d:${d}s">${sh}</g>` + (a.group && k % a.group === 0 ? `<rect class="sa-pop" style="--d:${1.5 + k * .2}s" x="${x - 23}" y="${y - 24}" width="${a.group * 50 - 4}" height="48" rx="12" fill="none" stroke="#F08C00" stroke-width="2"/>` : "") }).join(""));
  }
  if (a.k === "sym") {
    const wing = `<path d="M170 50C140 0 92 10 100 46C80 60 96 98 130 84C150 78 162 70 170 62Z" fill="#7357F6"/><circle cx="128" cy="44" r="9" fill="#FAB005"/><circle cx="132" cy="74" r="6" fill="#FAB005"/>`;
    return svg(340, 112, `<g class="sa-pop">${wing}</g><g transform="translate(340 0) scale(-1 1)"><g class="sa-pop" style="--d:.6s">${wing}</g></g><ellipse cx="170" cy="58" rx="5" ry="30" fill="#1C2238"/>` +
      `<path class="sa-draw" style="--d:1.2s" d="M170 4V110" stroke="#DC3F5B" stroke-width="2.5" stroke-dasharray="6 5" pathLength="1"/>`);
  }
  if (a.k === "coins") {
    const one = (v, x, y, d) => { if (typeof v === "string") { const e = +v.slice(1), col = { 5: "#9e9e9e", 10: "#e8590c", 20: "#1971c2" }[e];
        return `<g class="sa-pop" style="--d:${d}s"><rect x="${x - 34}" y="${y - 20}" width="68" height="40" rx="5" fill="${col}22" stroke="${col}" stroke-width="2.5"/><text x="${x}" y="${y + 8}" text-anchor="middle" font-size="18" font-weight="700" fill="${col}">${e} €</text></g>` }
      const r = v >= 100 ? 21 : v >= 10 ? 17 + (v / 50) * 2 : 13 + v, ring = v >= 100, fill = ring ? (v === 100 ? "#ced4da" : "#F2C46B") : v >= 10 ? "#F2C46B" : "#C8763A", core = v === 100 ? "#F2C46B" : "#ced4da";
      return `<g class="sa-pop" style="--d:${d}s"><circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" stroke="#8a6a1f" stroke-width="1.5"/>${ring ? `<circle cx="${x}" cy="${y}" r="${r - 6}" fill="${core}"/>` : ""}` +
        `<text x="${x}" y="${y + 5}" text-anchor="middle" font-size="${v >= 100 ? 13 : 12}" font-weight="700" fill="#1C2238">${v >= 100 ? v / 100 + "€" : v + "ct"}</text></g>` };
    const n = a.list.length, gap = typeof a.list[0] === "string" ? 80 : 46, W = Math.max(300, n * gap + 20), x0 = (W - n * gap) / 2 + gap / 2;
    return svg(W, a.sum ? 104 : 80, a.list.map((v, k) => one(v, x0 + k * gap, 40, k * .2)).join("") + (a.sum ? num(W / 2, 96, "= " + a.sum, n * .2 + .4, 20, "#2b8a3e") : ""));
  }
  if (a.k === "tally") {
    const rows = a.rows, H = 14 + rows.length * 40, mxv = Math.max(...rows.map(r => r[1]));
    let s = rows.map((r, i) => { const y = 14 + i * 40; let t = `<text x="16" y="${y + 22}" font-size="16" font-weight="700" fill="${a.max && r[1] === mxv ? "#DC3F5B" : "#1C2238"}">${r[0]}</text>`;
      for (let k = 0; k < r[1]; k++) { const g = Math.floor(k / 5), j = k % 5, x = 110 + g * 50 + j * 9, d = .3 + i * .3 + k * .15;
        t += j < 4 ? `<path class="sa-draw" style="--d:${d}s" d="M${x} ${y + 4}v24" stroke="#1C2238" stroke-width="2.6" stroke-linecap="round" pathLength="1"/>`
          : `<path class="sa-draw" style="--d:${d}s" d="M${x - 40} ${y + 24}L${x - 1} ${y + 8}" stroke="#DC3F5B" stroke-width="2.6" stroke-linecap="round" pathLength="1"/>` }
      if (a.nums) t += num(310, y + 23, r[1], 1 + i * .3, 18, "#1971c2");
      return t + (i ? `<path d="M10 ${y - 4}H330" stroke="#E2E5EE"/>` : "") }).join("");
    if (a.max) s += `<rect class="sa-pop" style="--d:1.8s" x="8" y="${14 + rows.findIndex(r => r[1] === mxv) * 40 - 4}" width="324" height="36" rx="8" fill="none" stroke="#DC3F5B" stroke-width="2.5"/>`;
    return svg(340, H, s);
  }
  if (a.k === "balance") {
    const lv = a.lv !== undefined ? a.lv : 0, rv = a.rv !== undefined ? a.rv : 0, tilt = lv === rv ? 0 : (lv > rv ? -8 : 8);
    const pan = (x, t, col) => `<path d="M${x - 46} 64h92l-10 16h-72z" fill="${col}33" stroke="${col}" stroke-width="2.5"/><rect x="${x - 34}" y="40" width="68" height="22" rx="6" fill="#fff"/><text x="${x}" y="58" text-anchor="middle" font-size="20" font-weight="700" fill="${col}">${t}</text>`;
    return svg(340, 128, `<path d="M170 34V112M140 116h60" stroke="#636A82" stroke-width="5" stroke-linecap="round"/><g class="sa-tilt" style="--t:${tilt}deg"><path d="M60 34H280" stroke="#636A82" stroke-width="5" stroke-linecap="round"/>` +
      `<path d="M78 34L36 64M78 34L120 64M262 34L220 64M262 34L304 64" stroke="#636A82" stroke-width="1.6"/>${pan(78, a.l, "#1971c2")}${pan(262, a.r, "#F08C00")}</g><circle cx="170" cy="34" r="7" fill="#1C2238"/>` +
      num(170, 22, tilt ? "≠" : "=", 1.2, 24, tilt ? "#DC3F5B" : "#2b8a3e"));
  }
  if (a.k === "chart") {
    const f = a.from, t = a.to, cols = 10, rows = Math.ceil((t - f + 1) / cols), cw = 32, ch = rows > 4 ? 24 : 30, hi = a.hi || [];
    let s = "";
    for (let v = f; v <= t; v++) { const i = v - f, c = i % cols, r = Math.floor(i / cols), x = 10 + c * cw, y = 6 + r * ch, h = hi.indexOf(v);
      s += `<rect x="${x}" y="${y}" width="${cw}" height="${ch}" fill="${h >= 0 ? "#FFF3D6" : "#fff"}" stroke="#E2E5EE"/>` +
        (h >= 0 ? `<rect class="sa-pop" style="--d:${.3 + h * .35}s" x="${x + 1}" y="${y + 1}" width="${cw - 2}" height="${ch - 2}" rx="4" fill="#F2C46B"/>` : "") +
        `<text x="${x + cw / 2}" y="${y + ch / 2 + 5}" text-anchor="middle" font-size="${v >= 100 ? 11 : 13}" font-weight="${h >= 0 ? 700 : 400}" fill="#1C2238">${v}</text>` }
    return svg(340, 12 + rows * ch, s);
  }
  if (a.k === "pv") {
    const T = Math.floor(a.n / 10), O = a.n % 10;
    return svg(340, 120, `<rect x="70" y="10" width="200" height="34" rx="6" fill="#F4F5F9"/><text x="120" y="33" text-anchor="middle" font-size="16" font-weight="700" fill="#1971c2">tens</text><text x="220" y="33" text-anchor="middle" font-size="16" font-weight="700" fill="#F08C00">ones</text>` +
      `<rect x="70" y="44" width="200" height="66" rx="6" fill="#fff" stroke="#E2E5EE" stroke-width="2"/><path d="M170 10v100" stroke="#E2E5EE" stroke-width="2"/>` + num(120, 94, T, .3, 44, "#1971c2") + num(220, 94, O, .7, 44, "#F08C00"));
  }
  if (a.k === "len") {
    const C = ["#e03131", "#1971c2", "#2b8a3e", "#B87500"], u = 30, x0 = 70, rows = a.items.length, H = rows * (a.units ? 54 : 34) + 16;
    let s = a.start ? `<path d="M${x0} 6V${H - 6}" stroke="#DC3F5B" stroke-width="2.5" stroke-dasharray="5 4"/>` : "";
    a.items.forEach(([nm, L, off], i) => { const y = 10 + i * (a.units ? 54 : 34), x = x0 + (off || 0), col = C[i % 4];
      s += `<text x="${x0 - 8}" y="${y + 16}" text-anchor="end" font-size="14" font-weight="700" fill="#1C2238">${nm}</text>` +
        `<g class="sa-in" style="--d:${i * .3}s"><rect x="${x}" y="${y + 4}" width="${L * u}" height="16" rx="8" fill="${col}"/><path d="M${x + L * u} ${y + 4}l12 8l-12 8z" fill="#FFD8A8"/></g>`;
      if (a.units) for (let k = 0; k < L; k++) s += `<rect class="sa-pop" style="--d:${.6 + k * .18}s" x="${x + k * u + 1}" y="${y + 26}" width="${u - 2}" height="12" rx="6" fill="none" stroke="#636A82" stroke-width="2"/>` +
        (k === L - 1 ? num(x + L * u + 22, y + 38, L, .8 + L * .18, 16, "#2b8a3e") : "") });
    return svg(340, H, s);
  }
  if (a.k === "clock") {
    const cx = 170, cy = 60, R = 52, ha = ((a.h % 12) + a.m / 60) * 30 - 90, ma = a.m * 6 - 90, rad = d => d * Math.PI / 180;
    let s = `<circle cx="${cx}" cy="${cy}" r="${R}" fill="#fff" stroke="#1C2238" stroke-width="3.5"/>`;
    for (let k = 1; k <= 12; k++) { const g = rad(k * 30 - 90); s += `<text x="${cx + Math.cos(g) * (R - 13)}" y="${cy + Math.sin(g) * (R - 13) + 5}" text-anchor="middle" font-size="13" font-weight="700" fill="#1C2238">${k}</text>` }
    s += `<path class="sa-pop" style="--d:.3s" d="M${cx} ${cy}L${cx + Math.cos(rad(ha)) * 27} ${cy + Math.sin(rad(ha)) * 27}" stroke="${a.hi === "h" ? "#DC3F5B" : "#1C2238"}" stroke-width="${a.hi === "h" ? 7 : 5.5}" stroke-linecap="round"/>` +
      `<path class="sa-pop" style="--d:.6s" d="M${cx} ${cy}L${cx + Math.cos(rad(ma)) * 42} ${cy + Math.sin(rad(ma)) * 42}" stroke="${a.hi === "m" ? "#DC3F5B" : "#1971c2"}" stroke-width="${a.hi === "m" ? 4.5 : 3.5}" stroke-linecap="round"/><circle cx="${cx}" cy="${cy}" r="4" fill="#1C2238"/>`;
    return svg(340, 120, s + num(290, 66, `${a.h}:${a.m ? a.m : "00"}`, 1, 22, "#B87500"));
  }
  if (a.k === "pic") {
    const ICO = { dog: "🐶", cat: "🐱", fish: "🐟", red: "🔴", blue: "🔵", green: "🟢" };
    return svg(340, 14 + a.rows.length * 40, a.rows.map((r, i) => { const y = 14 + i * 40; let t = `<text x="14" y="${y + 22}" font-size="16" font-weight="700" fill="#1C2238">${r[0]}</text>`;
      for (let k = 0; k < r[1]; k++) t += `<text class="sa-pop" style="--d:${.2 + i * .3 + k * .1}s" x="${92 + k * 28}" y="${y + 24}" font-size="20">${ICO[r[0]] || "⬤"}</text>`;
      return t + (i ? `<path d="M10 ${y - 4}H330" stroke="#E2E5EE"/>` : "") }).join(""));
  }
  if (a.k === "solids") {
    const D = {
      cube: x => `<path d="M${x - 24} 40h40v40h-40z" fill="#74c0fc" stroke="#1971c2" stroke-width="2.5"/><path d="M${x - 24} 40l12-12h40l-12 12zM${x + 16} 40l12-12v40l-12 12z" fill="#a5d8ff" stroke="#1971c2" stroke-width="2.5" stroke-linejoin="round"/>`,
      sphere: x => `<circle cx="${x}" cy="56" r="28" fill="#ffa8a8" stroke="#e03131" stroke-width="2.5"/><ellipse cx="${x}" cy="56" rx="28" ry="9" fill="none" stroke="#e03131" stroke-width="1.5" stroke-dasharray="4 3"/><circle cx="${x - 10}" cy="44" r="6" fill="#fff" opacity=".6"/>`,
      cone: x => `<path d="M${x} 24L${x + 26} 78H${x - 26}Z" fill="#ffe066" stroke="#B87500" stroke-width="2.5" stroke-linejoin="round"/><ellipse cx="${x}" cy="78" rx="26" ry="8" fill="#ffd43b" stroke="#B87500" stroke-width="2.5"/>`,
      cylinder: x => `<path d="M${x - 24} 34v42a24 8 0 0 0 48 0V34" fill="#b2f2bb" stroke="#2b8a3e" stroke-width="2.5"/><ellipse cx="${x}" cy="34" rx="24" ry="8" fill="#d3f9d8" stroke="#2b8a3e" stroke-width="2.5"/>` };
    const n = a.list.length, W = Math.max(220, n * 84);
    return svg(W, 108, a.list.map((k, i) => { const x = W / n * (i + .5); return `<g class="sa-pop" style="--d:${i * .35}s">${D[k](x)}</g><text x="${x}" y="102" text-anchor="middle" font-size="13" font-weight="700" fill="#636A82">${k}</text>` }).join(""));
  }
  if (a.k === "compose") {
    return svg(340, 110, `<path class="sa-pop" d="M40 20v70h70z" fill="#ffc9c9" stroke="#e03131" stroke-width="2.5"/><path class="sa-pop" style="--d:.3s" d="M60 20h70v70z" fill="#a5d8ff" stroke="#1971c2" stroke-width="2.5"/>` +
      num(160, 62, "→", .8, 28, "#636A82") + `<g class="sa-in" style="--d:1.1s"><path d="M200 20v70h70z" fill="#ffc9c9" stroke="#e03131" stroke-width="2.5"/><path d="M200 20h70v70z" fill="#a5d8ff" stroke="#1971c2" stroke-width="2.5"/></g>`);
  }
  if (a.k === "frac") {
    const pie = (cx, n, fill, bad) => { let s = `<circle cx="${cx}" cy="56" r="44" fill="#FFE8A3" stroke="#B87500" stroke-width="3"/>`;
      if (bad) return s + `<path d="M${cx + 16} 13V99" stroke="#B87500" stroke-width="3"/><path class="sa-pop" style="--d:.8s" d="M${cx - 30} 26l60 60M${cx + 30} 26l-60 60" stroke="#DC3F5B" stroke-width="4" opacity=".75"/>`;
      for (let k = 0; k < n; k++) { const a0 = (k * 360 / n - 90) * Math.PI / 180, a1 = ((k + 1) * 360 / n - 90) * Math.PI / 180;
        if (k < (fill || 0)) s += `<path class="sa-pop" style="--d:${.6 + k * .3}s" d="M${cx} 56L${cx + Math.cos(a0) * 44} ${56 + Math.sin(a0) * 44}A44 44 0 0 1 ${cx + Math.cos(a1) * 44} ${56 + Math.sin(a1) * 44}Z" fill="#F08C00"/>`;
        s += `<path class="sa-draw" style="--d:${.2 + k * .2}s" d="M${cx} 56L${cx + Math.cos(a0) * 44} ${56 + Math.sin(a0) * 44}" stroke="#B87500" stroke-width="3" pathLength="1"/>` }
      return s };
    return svg(340, 112, a.n2 ? pie(95, a.n, 1) + pie(245, a.n2, 1) : pie(170, a.n, a.fill, a.bad));
  }
  /* ---- буквы и тексты: HTML вместо SVG ---- */
  const H = (body, cls) => `<div class="sa sah ${cls || ""}">${body}</div>`, E = t => String(t).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const VOW = /[aeiouäöüAEIOUÄÖÜ]/;
  const word = (a, d0) => { const ch = [...a.w], hi = a.hi || [], arcs = a.arcs || [];
    const tile = (c, i) => c === " " ? `<i class="sp"></i>` : `<b class="sa-pop${hi.includes(i) ? " hi" : ""}${a.col && VOW.test(c) ? " v" : ""}" style="--d:${(d0 || 0) + (a.split ? i * .35 : i * .06)}s">${E(c)}</b>`;
    let inner = "";
    if (arcs.length) { let i = 0; arcs.forEach(([s0, e0], k) => { while (i < s0) { inner += tile(ch[i], i); i++ }
        inner += `<span class="arc sa-pop" style="--d:${(d0 || 0) + .6 + k * .45}s">${ch.slice(s0, e0).map((c, j) => tile(c, s0 + j)).join("")}</span>`; i = e0 });
      while (i < ch.length) { inner += tile(ch[i], i); i++ } }
    else inner = ch.map(tile).join("");
    return `<div class="saw${a.split ? " split" : ""}">${a.pic ? `<span class="pic sa-pop" style="--d:${d0 || 0}s">${a.pic}</span>` : ""}<span class="lt">${inner}</span></div>` };
  if (a.k === "word") return H(word(a));
  if (a.k === "words") return H(a.list.map((w, k) => word(w, k * .8)).join(""), "col");
  if (a.k === "tiles") return H(`<div class="satiles">${a.list.map(([l, p, w], k) => `<span class="sa-pop${a.hi === l ? " hi" : ""}" style="--d:${k * .06}s"><b>${E(l)}</b><i>${p}</i><small>${E(w || "")}</small></span>`).join("")}</div>`);
  if (a.k === "pairs") return H(`<div class="sapairs${a.big ? " big" : ""}">${a.list.map(([A, b], k) => `<span class="sa-pop" style="--d:${k * .3}s"><b>${E(A)}</b><b>${E(b)}</b></span>`).join("")}</div>`);
  if (a.k === "blend") { const n = a.parts.length;
    return H(`<div class="sablend"><div class="parts">${a.parts.map((p, k) => `<b class="sa-pop" style="--d:${k * .45}s">${E(p)}</b>`).join(`<i>·</i>`)}</div>` +
      `<div class="arrow sa-pop" style="--d:${n * .45 + .2}s">↓</div><div class="whole sa-pop" style="--d:${n * .45 + .6}s">${a.pic ? `<span class="pic">${a.pic}</span>` : ""}<b>${E(a.w)}</b></div></div>`) }
  if (a.k === "magic") { const t = [...a.to];
    return H(`<div class="samagic"><span class="sa-pop">${E(a.from)}</span><i class="sa-pop" style="--d:.5s">+ e ✨</i><i class="sa-pop" style="--d:.9s">→</i>` +
      `<span class="sa-pop to" style="--d:1.3s">${t.map((c, i) => i === t.length - 1 ? `<u>${c}</u>` : VOW.test(c) ? `<em>${c}</em>` : E(c)).join("")}</span>${a.pic ? `<span class="pic sa-pop" style="--d:1.6s">${a.pic}</span>` : ""}</div>`) }
  if (a.k === "sent") { const ws = a.s.split(" "), last = ws.length - 1, TAG = { n: "noun", v: "verb", a: "adjective" }, mk = a.mark || [];
    return H(`<div class="sasent${a.gaps ? " gaps" : ""}">${ws.map((w, k) => { let h = E(w), m = w.match(/^(.*?)([.?!]?)$/), core = m[1], pun = m[2], tg = a.tags && a.tags[core];
        if (a.first && k === 0) h = `<em class="cap">${E(core[0])}</em>${E(core.slice(1))}${E(pun)}`;
        if (a.end && k === last && pun) h = `${E(core)}<em class="end">${E(pun)}</em>`;
        if (a.first && a.end && k === 0 && k === last) h = `<em class="cap">${E(core[0])}</em>${E(core.slice(1))}<em class="end">${E(pun)}</em>`;
        return `<span class="w sa-pop${mk.includes(core) ? " mk" : ""}${tg ? " t-" + tg : ""}" style="--d:${k * .25}s"><span>${h}</span>${tg ? `<small>${TAG[tg]}</small>` : ""}</span>` }).join(a.gaps ? `<i class="gap sa-pop" style="--d:1s">␣</i>` : " ")}</div>`) }
  if (a.k === "text") { const hi = (a.hi || []).slice().sort((x, y) => y.length - x.length);
    return H(`<div class="satext">${a.lines.map((l, k) => { let h = E(l); hi.forEach(t => { h = h.split(E(t)).join(`\u0001${E(t)}\u0002`) });
        return `<p class="sa-pop" style="--d:${k * .4}s">${h.replace(/\u0001/g, "<mark>").replace(/\u0002/g, "</mark>")}</p>` }).join("")}</div>`) }
  if (a.k === "icons") return H(`<div class="saicons">${a.list.map(([i, t], k) => `<span class="sa-pop" style="--d:${k * .4}s"><i>${i}</i><b>${E(t)}</b></span>`).join("")}</div>`);
  if (a.k === "artcols") return H(`<div class="saart">${Object.entries(a.cols).map(([ar, L], k) => `<div class="c-${ar} sa-pop" style="--d:${k * .4}s"><b>${ar}</b>${L.map(w => `<span>${E(w)}</span>`).join("")}</div>`).join("")}</div>`);
  if (a.k === "seq") return H(`<div class="saseq">${a.list.map(([i, t], k) => `<span class="sa-pop" style="--d:${k * .5}s"><i>${i}</i>${t ? `<b>${E(t)}</b>` : ""}</span>`).join(`<em>→</em>`)}</div>`);
  if (a.k === "week") return H(`<div class="saweek">${a.list.map((d, k) => `<span class="sa-pop${(a.hi || []).includes(d) ? " hi" : ""}" style="--d:${k * .12}s">${E(d)}</span>`).join("")}</div>`);
  if (a.k === "ampel") { const on = a.on;
    const man = (x, y, walk, col) => walk ? `<g fill="${col}"><circle cx="${x}" cy="${y - 14}" r="4"/><path d="M${x - 3} ${y - 9}h6l3 10l5 6l-3 2l-6-6l-2 6l4 8h-4l-4-7l-3 7h-4l4-9l1-7l-4 3l-2-2z"/></g>`
      : `<g fill="${col}"><circle cx="${x}" cy="${y - 14}" r="4"/><path d="M${x - 5} ${y - 9}h10v13h-2v12h-2.5v-12h-1v12H${x - 3}v-12h-2z"/></g>`;
    return svg(340, 130, `<rect x="140" y="6" width="60" height="110" rx="12" fill="#1C2238"/><circle cx="170" cy="36" r="20" fill="${on === "rot" ? "#e03131" : "#4a1a1a"}"/><circle cx="170" cy="86" r="20" fill="${on === "gruen" ? "#2b8a3e" : "#16341f"}"/>` +
      man(170, 46, false, on === "rot" ? "#fff" : "#7a3b3b") + man(168, 96, true, on === "gruen" ? "#fff" : "#2f5f3c") + `<rect x="164" y="116" width="12" height="14" fill="#636A82"/>` +
      num(80, 72, on === "rot" ? "STOP" : "", .4, 20, "#e03131") + num(262, 72, on === "gruen" ? "GO" : "", .4, 20, "#2b8a3e")) }
  if (a.k === "wave") { let s = `<ellipse cx="170" cy="70" rx="60" ry="14" fill="#FFD8A8" stroke="#B87500" stroke-width="3"/><path d="M110 70v34a60 14 0 0 0 120 0V70" fill="#e8590c" stroke="#B87500" stroke-width="3"/>` +
      `<path class="sa-hit" d="M260 20l-50 40" stroke="#8a5a1f" stroke-width="6" stroke-linecap="round"/><circle cx="205" cy="62" r="7" fill="#8a5a1f"/>`;
    for (let k = 0; k < 3; k++) s += `<path class="sa-wave" style="--d:${k * .35}s" d="M${88 - k * 18} ${50 - k * 6}q-10 20 0 40M${252 + k * 18} ${70 - k * 6}q10 20 0 40" stroke="#1971c2" stroke-width="3" fill="none" stroke-linecap="round"/>`;
    if (a.rice) for (let k = 0; k < 6; k++) s += `<ellipse class="sa-jump" style="--d:${k * .13}s" cx="${140 + k * 12}" cy="64" rx="3.5" ry="2" fill="#fff" stroke="#B87500"/>`;
    return svg(340, 124, s) }
  if (a.k === "light") { const on = a.on, m = a.mat;
    let s = `<rect x="0" y="0" width="340" height="120" rx="10" fill="${on ? "#FFF9DB" : "#1C2238"}"/>`;
    s += `<g transform="translate(20 50)"><rect x="0" y="0" width="44" height="20" rx="4" fill="#495057"/><path d="M44 -4h14v28H44z" fill="#868e96"/></g>`;
    const bx = m === "none" ? 250 : 170, beamEnd = m === "wood" || m === "mirror" ? bx : 330;
    if (on) s += `<path class="sa-pop" d="M78 46L${beamEnd} ${m === "none" ? 20 : 30}V${m === "none" ? 100 : 90}L78 74z" fill="#FFE066" opacity=".75"/>`;
    if (m === "clear") s += `<rect x="168" y="26" width="8" height="68" fill="#a5d8ff" stroke="#1971c2" stroke-width="2" opacity=".8"/><text x="172" y="112" text-anchor="middle" font-size="12" fill="#1971c2">glass</text>`;
    if (m === "wax") s += `<rect x="168" y="26" width="8" height="68" fill="#f1f3f5" stroke="#adb5bd" stroke-width="2"/><rect x="176" y="30" width="154" height="60" fill="#fff" opacity=".55"/><text x="172" y="112" text-anchor="middle" font-size="12" fill="#636A82">wax paper</text>`;
    if (m === "wood") s += `<rect x="166" y="24" width="12" height="72" fill="#B87500" stroke="#8a5a1f" stroke-width="2"/><path d="M178 30H330V90H178z" fill="#343a40" opacity=".55"/><text x="172" y="112" text-anchor="middle" font-size="12" fill="#8a5a1f">wood</text><text x="260" y="64" text-anchor="middle" font-size="13" fill="#fff">shadow</text>`;
    if (m === "mirror") s += `<rect x="166" y="24" width="10" height="72" fill="#dee2e6" stroke="#495057" stroke-width="2"/><path class="sa-pop" style="--d:.6s" d="M166 40L90 14V40z" fill="#FFE066" opacity=".7"/><text x="172" y="112" text-anchor="middle" font-size="12" fill="#495057">mirror</text>`;
    if (m === "none") s += `<circle cx="270" cy="60" r="20" fill="${on ? "#e03131" : "#343a40"}"/>`;
    return svg(340, 120, s) }
  if (a.k === "sky") { const day = a.t !== "night";
    let s = `<rect x="0" y="0" width="340" height="120" rx="10" fill="${day ? "#a5d8ff" : "#1C2238"}"/><path d="M0 100h340v20H0z" fill="${day ? "#8ce99a" : "#2b3a2f"}"/>`;
    if (day) s += `<path d="M30 100Q170 -40 310 100" fill="none" stroke="#F08C00" stroke-width="2" stroke-dasharray="5 5"/><circle class="sa-arc" cx="0" cy="0" r="14" fill="#FAB005"/>` + num(36, 114, "morning", .2, 11, "#1C2238") + num(304, 114, "evening", .2, 11, "#1C2238");
    else { s += `<circle cx="250" cy="34" r="16" fill="#FFF3BF"/><circle cx="258" cy="30" r="14" fill="#1C2238"/>`; [[40, 20], [90, 50], [140, 18], [190, 60], [300, 70], [70, 80], [220, 14]].forEach(([x, y], k) => s += `<text class="sa-pop" style="--d:${k * .2}s" x="${x}" y="${y}" font-size="12" fill="#FFE066">★</text>`) }
    return svg(340, 120, s) }
  if (a.k === "plant") { const L = a.labels, hi = a.hi;
    let s = `<path d="M90 92H250" stroke="#8a5a1f" stroke-width="3"/><rect x="90" y="92" width="160" height="34" fill="#c7a17a" opacity=".5"/>` +
      `<path d="M170 92v24M170 102l-12 12M170 104l14 10M170 112l-8 8" stroke="${hi === 3 ? "#e8590c" : "#8a5a1f"}" stroke-width="3" fill="none" stroke-linecap="round"/>` +
      `<path d="M170 92V36" stroke="${hi === 2 ? "#e8590c" : "#2b8a3e"}" stroke-width="5"/><path d="M170 66q-26-10-34 6q20 8 34-6zM170 56q24-12 34 4q-20 10-34-4z" fill="${hi === 1 ? "#e8590c" : "#40c057"}"/>`;
    for (let k = 0; k < 6; k++) s += `<ellipse cx="${170 + Math.cos(k * Math.PI / 3) * 11}" cy="${30 + Math.sin(k * Math.PI / 3) * 11}" rx="8" ry="8" fill="${hi === 0 ? "#e8590c" : "#FAB005"}"/>`;
    s += `<circle cx="170" cy="30" r="7" fill="#B87500"/>`;
    const pos = [[230, 30, 182, 30], [80, 64, 138, 66], [80, 84, 166, 80], [240, 118, 182, 110]];
    L.forEach((t, k) => { const [tx, ty, px, py] = pos[k]; s += `<g class="sa-pop" style="--d:${.4 + k * .4}s"><path d="M${tx + (tx < 170 ? 26 : -26)} ${ty - 4}L${px} ${py}" stroke="#636A82" stroke-width="1.5"/><text x="${tx}" y="${ty}" text-anchor="middle" font-size="14" font-weight="700" fill="${hi === k ? "#e8590c" : "#1C2238"}">${t}</text></g>` });
    return svg(340, 128, s) }
  if (a.k === "water") { let s = `<rect x="70" y="16" width="200" height="100" rx="8" fill="none" stroke="#636A82" stroke-width="3"/><rect x="72" y="36" width="196" height="78" fill="#a5d8ff" opacity=".7"/><path d="M72 36h196" stroke="#1971c2" stroke-width="2"/>`;
    (a.float || []).forEach((e, k) => s += `<text class="sa-bob" style="--d:${k * .3}s" x="${110 + k * 60}" y="42" font-size="30" text-anchor="middle">${e}</text>`);
    (a.sink || []).forEach((e, k) => s += `<text class="sa-sink" style="--d:${.4 + k * .3}s" x="${150 + k * 60}" y="110" font-size="26" text-anchor="middle">${e}</text>`);
    return svg(340, 124, s + num(300, 46, "↑", .8, 18, "#1971c2") + num(300, 108, "↓", .9, 18, "#1C2238")) }
  if (a.k === "map") { let s = `<rect x="10" y="8" width="${a.key ? 220 : 320}" height="110" rx="8" fill="#ebfbee" stroke="#636A82" stroke-width="2"/>` +
      `<path d="M10 70H${a.key ? 230 : 330}" stroke="#adb5bd" stroke-width="10"/><path d="M120 8V118" stroke="#adb5bd" stroke-width="10"/><ellipse cx="60" cy="34" rx="34" ry="16" fill="#74c0fc"/>` +
      `<text x="170" y="44" font-size="24" text-anchor="middle">🏫</text><text x="60" y="104" font-size="22" text-anchor="middle">🌳</text><text x="${a.key ? 190 : 260}" y="104" font-size="22" text-anchor="middle">🏠</text>`;
    if (a.key) s += `<g class="sa-pop" style="--d:.6s"><rect x="240" y="8" width="94" height="110" rx="8" fill="#fff" stroke="#1C2238" stroke-width="2"/><text x="287" y="26" text-anchor="middle" font-size="12" font-weight="700">map key</text>` +
      [["🏫", "school"], ["🌳", "park"], ["🏠", "home"], ["🟦", "water"]].map(([i, t], k) => `<text x="252" y="${48 + k * 20}" font-size="14">${i}</text><text x="272" y="${46 + k * 20}" font-size="12">${t}</text>`).join("") + `</g>`;
    return svg(340, 124, s) }
  if (a.k === "compass") return svg(340, 124, `<circle cx="170" cy="62" r="50" fill="#fff" stroke="#1C2238" stroke-width="3"/><path class="sa-pop" d="M170 18l10 44h-20z" fill="#DC3F5B"/><path d="M170 106l10-44h-20z" fill="#636A82"/>` +
      num(170, 12 + 2, "N", .2, 16, "#DC3F5B") + num(170, 122, "S", .4, 16) + num(234, 67, "E", .6, 16) + num(106, 67, "W", .8, 16));
  if (a.k === "daylight") { const R = [["winter", 3], ["spring", 5], ["summer", 8], ["fall", 5]];
    return svg(340, 128, R.map(([n, v], k) => { const y = 12 + k * 28, on = a.hi === n; return `<text x="70" y="${y + 15}" text-anchor="end" font-size="13" font-weight="700" fill="${on ? "#DC3F5B" : "#1C2238"}">${n}</text>` +
      `<rect x="80" y="${y}" width="240" height="20" rx="10" fill="#1C2238"/><rect class="sa-in" style="--d:${k * .25}s" x="${200 - v * 13}" y="${y}" width="${v * 26}" height="20" rx="10" fill="#FAB005"/>` +
      (on ? `<rect x="78" y="${y - 2}" width="244" height="24" rx="12" fill="none" stroke="#DC3F5B" stroke-width="2.5"/>` : "") }).join("")) }
  if (a.k === "body") { let s = `<circle cx="170" cy="24" r="16" fill="#FFD8A8" stroke="#B87500" stroke-width="2"/><rect x="150" y="42" width="40" height="44" rx="10" fill="#74c0fc"/>` +
      `<path d="M150 50l-26 26M190 50l26 26" stroke="#FFD8A8" stroke-width="9" stroke-linecap="round"/><path d="M160 86v32M180 86v32" stroke="#495057" stroke-width="10" stroke-linecap="round"/>`;
    [["Kopf", 250, 24, 188, 24], ["Arm", 270, 70, 216, 74], ["Bauch", 80, 64, 152, 64], ["Bein", 80, 110, 160, 108]].forEach(([t, tx, ty, px, py], k) =>
      s += `<g class="sa-pop" style="--d:${.3 + k * .35}s"><path d="M${tx + (tx < 170 ? 24 : -26)} ${ty - 4}L${px} ${py}" stroke="#636A82" stroke-width="1.5"/><text x="${tx}" y="${ty}" text-anchor="middle" font-size="14" font-weight="700">${t}</text></g>`);
    return svg(340, 124, s) }
  if (a.k === "flag") { let s = ""; for (let k = 0; k < 13; k++) s += `<rect x="70" y="${10 + k * 8}" width="200" height="8" fill="${k % 2 ? "#fff" : "#B22234"}"/>`;
    s += `<rect x="70" y="10" width="86" height="56" fill="#3C3B6E"/>`;
    for (let r = 0; r < 9; r++) for (let c = 0; c < (r % 2 ? 5 : 6); c++) s += `<circle cx="${77 + c * 14 + (r % 2) * 7}" cy="${15 + r * 6}" r="1.8" fill="#fff"/>`;   // 50 звёзд: 6-5-6-5…
    return svg(340, 118, `<g class="sa-pop">${s}<rect x="70" y="10" width="200" height="104" fill="none" stroke="#adb5bd"/></g>` + num(300, 40, "50 ★", .6, 15, "#3C3B6E") + num(300, 80, "13 ▬", .9, 15, "#B22234")) }
  return "";
}
