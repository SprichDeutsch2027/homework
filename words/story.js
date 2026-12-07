/* Wortreise · сериал-RPG (07.12.2026). Серия = тема. Формат данных — tools/story/FORMAT.md, сборка — tools/story_build.py.
   Маршрут #/s/N; из темы — кнопка «🎬 Серія». Прогресс: P.story = { f: {флаг:1}, d: {N: {e, h, s, at}} }.
   Задания: выбрать слово в пропуске / вписать / собрать реплику — вид по уровню серии; слова идут в интервальное повторение (grade/learnNew). */
(() => {
  const SL = {
    uk: { ep: "Серія", before: "Раніше в серіалі", who: "За кого граєш?", play: "▶ Грати", you: "Ти", next: "Далі", tap: "торкнися рядка — переклад",
      ok: ["Так!", "Ізі!", "Точно!", "Топ!"], bad: "Майже. Правильно:", typo: "Є описка:", give: "Показати", check: "✓", score: (a, b) => `Слова: ${a} з ${b}`,
      again: "🔁 Ще раз — за іншого героя", cards: "🃏 Слова серії карточками", map: "🗺 Усі серії", nextEp: "Що далі?", flash: "💭 Спогад", mute: "Звук",
      endK: { good: "🌟 Хороша кінцівка", funny: "😂 Кумедна кінцівка", bad: "🙈 Невдала кінцівка", mystery: "🔮 Таємниця" }, build: "Збери репліку:", loading: "Завантажую серію…", story: "🎬 Серія" },
    ru: { ep: "Серия", before: "Ранее в сериале", who: "За кого играешь?", play: "▶ Играть", you: "Ты", next: "Дальше", tap: "нажми на строку — перевод",
      ok: ["Да!", "Изи!", "Точно!", "Топ!"], bad: "Почти. Правильно:", typo: "Есть опечатка:", give: "Показать", check: "✓", score: (a, b) => `Слова: ${a} из ${b}`,
      again: "🔁 Ещё раз — за другого героя", cards: "🃏 Слова серии карточками", map: "🗺 Все серии", nextEp: "Что дальше?", flash: "💭 Воспоминание", mute: "Звук",
      endK: { good: "🌟 Хорошая концовка", funny: "😂 Смешная концовка", bad: "🙈 Неудачная концовка", mystery: "🔮 Тайна" }, build: "Собери реплику:", loading: "Загружаю серию…", story: "🎬 Серия" }
  };
  const S_ = () => SL[L] || SL.uk;
  const FAM = {
    igor: { de: "Igor", uk: "Ігор", ru: "Игорь", g: "m", img: "igor" }, irina: { de: "Irina", uk: "Ірина", ru: "Ирина", g: "f", img: "irina" },
    danja: { de: "Danja", uk: "Даня", ru: "Даня", g: "m", img: "danya" }, nika: { de: "Nika", uk: "Ніка", ru: "Ника", g: "f", img: "nika" },
    oma: { de: "Oma Ljuda", uk: "бабуся Люда", ru: "бабушка Люда", g: "f", img: "lyuda" }, opa: { de: "Opa Vitja", uk: "дідусь Вітя", ru: "дедушка Витя", g: "m", img: "vitya" },
    persik: { de: "Persik", uk: "Персик", ru: "Персик", g: "m", emo: "🐱" }, snickers: { de: "Snickers", uk: "Сникерс", ru: "Сникерс", g: "m", emo: "🐶" }
  };
  const TITLE = { albrecht: "Herr Albrecht", haddad: "Dr. Haddad", yilmaz: "Herr Yılmaz", brandl: "Frau Brandl", kuehn: "Herr Kühn", vogel: "Prof. Vogel",
    keller: "Dr. Keller", hartmann: "Dr. Hartmann", heinz: "Opa Heinz", guenter: "Herr Günter", werner: "Meister Werner", rolf: "Rolf" };
  const FEM = new Set("jana lilli selin anna haddad nora keller lisa lea vogel sophie katja petra clara mara brandl yasmin rosa emma ella ida ruth hannah jule vanessa".split(" "));
  const LV = n => ({ A1: 1, A2: 2, B1: 3, B2: 4, C1: 5, C2: 6 })[String(n || "A1").slice(0, 2)] || 1;
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const shuf = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]] } return a };
  const cache = {};
  const dir = () => `${TL === "en" ? "data" : "data"}/story/${TL}/`;
  async function getEp(id) { if (!cache[id]) cache[id] = getJSON(`${dir()}T${String(id).padStart(3, "0")}.json?v=${(window.WR_LAZY || {}).storyData || 1}`); return cache[id] }
  window.storyHas = id => !!(D.storyIds && D.storyIds.has(+id));
  const ST = () => (P.story || (P.story = { f: {}, d: {} }));

  /* ---------- текст: {HERO}, {м|ж}, имена ---------- */
  function fill(s, S, lang) {
    const h = FAM[S.hero] || FAM.danja;
    return String(s || "").replace(/\{HERO\}/g, h[lang] || h.de).replace(/\{([^{}|]*)\|([^{}]*)\}/g, (m, a, b) => h.g === "f" ? b : a);
  }
  const nameOf = (k, S) => k === "ich" || k === S.hero ? S_().you : FAM[k] ? FAM[k][L] : TITLE[k] || (k.charAt(0).toUpperCase() + k.slice(1));
  const sexOf = (k, S) => k === "ich" ? (FAM[S.hero] || {}).g || "m" : FAM[k] ? FAM[k].g : FEM.has(k) ? "f" : "m";
  function ava(k, S) {
    const kk = k === "ich" ? S.hero : k, f = FAM[kk];
    if (f && f.img) return `<img class="sa" src="img/fam/${L}/${f.img}_head.webp" alt="">`;
    if (f && f.emo) return `<span class="sa e">${f.emo}</span>`;
    return `<span class="sa c${(kk.length * 7) % 6}">${esc((TITLE[kk] || kk).replace(/^(Herr|Frau|Dr\.|Prof\.|Opa|Meister) /, "").charAt(0).toUpperCase())}</span>`;
  }
  const ok = (n, S) => !n.if || (n.if[0] === "!" ? !S.f[n.if.slice(1)] : !!S.f[n.if]);

  /* ---------- экран перед серией ---------- */
  async function viewStory(id, heroKey) {
    app().innerHTML = head() + `<p class="mute">${S_().loading}</p>`;
    let ep; try { ep = await getEp(id) } catch (e) { location.hash = "#/t/" + id; return }
    const t = D.byId[id] || {}, d = ST().d[id];
    const heroes = ep.hero.filter(h => FAM[h]);
    app().innerHTML = head() + `<div class="box sintro"><small class="mute">${S_().ep} ${id} · ${esc(t.niveau || ep.niveau)}</small><h1>${esc(ep.name)}</h1>
      ${ep.recap ? `<div class="srecap"><b>${S_().before}:</b> <span lang="de">${esc(ep.recap.de)}</span><div class="tr">${esc(ep.recap[L])}</div></div>` : ""}
      ${d ? `<p class="mute">${S_().endK[d.e] || ""} · ${esc(FAM[d.h] ? FAM[d.h][L] : "")}</p>` : ""}
      <p class="lbl">${S_().who}</p><div class="sheroes">${heroes.map(h => `<button data-h="${h}" class="${h === (heroKey || (d && d.h)) ? "was" : ""}">${ava(h, { hero: h })}<span>${esc(FAM[h][L])}</span></button>`).join("")}</div>
      <div class="srow"><a class="btn ghost" href="#/t/${id}?cards">${S_().cards}</a></div></div>`;
    $$("[data-h]").forEach(b => b.onclick = () => play(ep, b.dataset.h));
    if (heroKey && heroes.includes(heroKey)) play(ep, heroKey);
  }

  /* ---------- проигрыватель ---------- */
  function play(ep, hero) {
    const S = { ep, hero, f: Object.assign({}, ST().f), sc: ep.start, i: 0, ok: 0, n: 0, lv: LV(ep.niveau), forms: [], seen: new Set(), mute: localStorage.getItem("st_mute") === "1" };
    Object.values(ep.sc).forEach(a => a.forEach(n => (n.w || []).forEach(w => S.forms.push(n.de.slice(w[0], w[1])))));
    app().innerHTML = head() + `<div class="splay"><div class="shead"><b>${S_().ep} ${ep.id}</b> · ${esc(ep.name)}<button class="smute" title="${S_().mute}">${S.mute ? "🔇" : "🔊"}</button></div>
      <div class="sfeed" id="sfeed"></div><div class="sact" id="sact"></div></div>`;
    $(".smute").onclick = e => { S.mute = !S.mute; localStorage.setItem("st_mute", S.mute ? "1" : "0"); e.target.textContent = S.mute ? "🔇" : "🔊" };
    S.feed = $("#sfeed"); S.act = $("#sact");
    new MutationObserver(() => { if (S.act.childElementCount) requestAnimationFrame(() => S.act.scrollIntoView({ behavior: "smooth", block: "end" })) }).observe(S.act, { childList: true });
    S.feed.onclick = e => { const b = e.target.closest(".sb"); if (!b) return; if (e.target.closest(".sp")) { say(b.dataset.de, b.dataset.g); return } b.classList.toggle("open") };
    step(S);
  }
  const scrollEnd = S => setTimeout(() => { const el = S.act.childElementCount ? S.act : S.feed.lastElementChild; if (el) el.scrollIntoView({ behavior: "smooth", block: "end" }) }, 30);
  const speak = (S, de, g) => { if (!S.mute) say(de, g) };

  function bubble(S, n, html, cls) {
    const who = n.who || "", me = who === "ich" || who === S.hero, g = who ? sexOf(who, S) : "f";
    const de = fill(n.de, S, "de"), tr = fill(n[L], S, L);
    const d = document.createElement("div");
    d.className = `sb ${who ? (me ? "me" : "they") : "nar"} ${cls || ""} ${S.lv <= 2 ? "open" : ""}`;
    d.dataset.de = strip(de); d.dataset.g = g;
    d.innerHTML = `${who && !me ? ava(who, S) : ""}<div class="sbody">${who ? `<small class="sn">${esc(nameOf(who, S))}</small>` : ""}<div class="sde" lang="de">${html || mark(de, n.w, S)}</div><div class="str">${esc(tr)}</div></div><button class="sp" aria-label="🔊">🔊</button>`;
    S.feed.appendChild(d); scrollEnd(S); return d;
  }
  function mark(de, ws, S, gap) {   // подсветка слов темы; gap — индекс слова-пропуска
    if (!ws || !ws.length) return esc(de);
    let o = "", p = 0;
    ws.forEach((w, i) => { o += esc(de.slice(p, w[0])); o += i === gap ? `<span class="sgap">${"&nbsp;".repeat(Math.max(4, w[1] - w[0]))}</span>` : `<b class="sw" data-k="${esc(w[2])}">${esc(de.slice(w[0], w[1]))}</b>`; p = w[1] });
    return o + esc(de.slice(p));
  }
  function waitTap(S, cb) {
    S.act.innerHTML = `<button class="main big snext">▶</button>`;
    const go = () => { S.act.innerHTML = ""; cb() };
    $(".snext").onclick = go;
  }
  function step(S) {
    const list = S.ep.sc[S.sc] || [];
    if (S.i >= list.length) {   // сцена закончилась — следующая по порядку
      const names = Object.keys(S.ep.sc), k = names.indexOf(S.sc);
      if (k >= 0 && k + 1 < names.length) { S.sc = names[k + 1]; S.i = 0; return step(S) }
      return end(S, { kind: "good", uk: "", ru: "", next: [] });
    }
    const n = list[S.i++];
    if (!ok(n, S)) return step(S);
    if (n.t === "go") { (n.set || []).forEach(f => S.f[f] = 1); (n.unset || []).forEach(f => delete S.f[f]); S.sc = n.to; S.i = 0; return step(S) }
    if (n.t === "pic") {
      const im = new Image(); im.className = "spic"; im.alt = "";
      im.onload = () => { S.feed.appendChild(im); scrollEnd(S) }; im.src = `img/story/T${String(S.ep.id).padStart(3, "0")}/${n.src}.webp`;
      return step(S);
    }
    if (n.t === "n") {
      if (n.task && n.w && n.w.length) return task(S, n);
      bubble(S, n); speak(S, strip(fill(n.de, S, "de")), sexOf(n.who || "", S));
      return waitTap(S, () => step(S));
    }
    if (n.t === "c") return choice(S, n);
    if (n.t === "rev") return review(S, n);
    if (n.t === "end") return end(S, n);
    step(S);
  }

  /* ---------- задание со словом ---------- */
  function kindFor(S, k, words) {
    const s = P.srs[k], fresh = !s, lv = S.lv, nw = words.length;
    if (fresh) return "pick";
    const r = Math.random();
    if (lv <= 1) return r < .65 ? "pick" : r < .85 && nw <= 8 ? "build" : "type";
    if (lv === 2) return r < .4 ? "pick" : r < .6 && nw <= 9 ? "build" : "type";
    return r < .2 ? "pick" : r < .35 && nw <= 10 ? "build" : "type";
  }
  function task(S, n, after) {
    const de = fill(n.de, S, "de"), w = n.w[0], form = de.slice(w[0], w[1]), k = w[2];
    const words = de.split(/\s+/).filter(Boolean);
    const kind = kindFor(S, k, words);
    const b = bubble(S, n, kind === "build" ? `<span class="sgap">…</span>` : mark(de, n.w, S, 0), "task");
    if (kind !== "build" && !P.srs[k]) b.classList.add("open");      // новое слово: перевод строки сразу
    const done = (good, shown) => {
      S.n++; if (good) S.ok++;
      if (P.srs[k]) grade(k, good); else learnNew(k, good);
      save();
      b.querySelector(".sde").innerHTML = mark(de, n.w, S);
      b.classList.add(good ? "good" : "bad", "open");
      speak(S, strip(de), sexOf(n.who || "", S));
      S.act.innerHTML = `<div class="sres ${good ? "ok" : "no"}">${good ? pick(S_().ok) : `${S_().bad} <b lang="de">${esc(shown || form)}</b>`}</div><button class="main big snext">▶</button>`;
      $(".snext").onclick = () => { S.act.innerHTML = ""; (after || (() => step(S)))() };
    };
    if (kind === "pick") {
      const wd = word(k) || {}, img = wd.img;
      let alts = (n.alt || []).slice();
      shuf(S.forms).forEach(f => { if (alts.length < 6 && cmp(f) !== cmp(form) && !alts.some(a => cmp(a) === cmp(f))) alts.push(f) });
      const opts = shuf([form, ...shuf(alts.filter(a => cmp(a) !== cmp(form))).slice(0, 2)]);
      S.act.innerHTML = `${!P.srs[k] && img ? `<img class="swimg" src="${img}" alt="">` : ""}<div class="sopts">${opts.map(o => `<button data-o="${esc(o)}" lang="de">${esc(o)}</button>`).join("")}</div>`;
      let tries = 0;
      $$("[data-o]").forEach(x => x.onclick = () => {
        if (cmp(x.dataset.o) === cmp(form)) { x.classList.add("ok"); return setTimeout(() => done(tries === 0), 250) }
        x.classList.add("bad"); x.disabled = true; tries++;
        if (tries >= 2) setTimeout(() => done(false), 300);
      });
      return;
    }
    if (kind === "type") {
      S.act.innerHTML = `<div class="wrow"><input id="sin" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" lang="de" placeholder="✍️ ${esc((word(k) || {}).tr ? word(k).tr[L] || "" : "")}"><button class="main" id="sok">${S_().check}</button></div>
        <div class="uml">${(TL === "en" ? [] : ["ä", "ö", "ü", "ß"]).map(c => `<button data-u="${c}">${c}</button>`).join("")}<button class="ghost" id="sgive">${S_().give}</button></div>`;
      const inp = $("#sin"); inp.focus({ preventScroll: true }); let tries = 0;
      $$("[data-u]").forEach(x => x.onclick = () => { inp.value += x.dataset.u; inp.focus() });
      const send = () => {
        const v = inp.value.trim(); if (!v) return;
        if (cmp(v) === cmp(form)) return done(tries === 0);
        if (lev(cmp(v), cmp(form)) === 1 && form.length >= 5) { toast(`${S_().typo} ${form}`); return done(tries === 0) }
        tries++; inp.value = ""; inp.classList.add("shake"); setTimeout(() => inp.classList.remove("shake"), 400);
        if (tries >= 2) done(false);
      };
      $("#sok").onclick = send; inp.onkeydown = e => { if (e.key === "Enter") send() }; $("#sgive").onclick = () => done(false);
      return;
    }
    // build: собрать реплику из слов
    const goal = words, tiles = shuf(goal.map((x, i) => ({ x, i })));
    let pos = 0, errs = 0;
    S.act.innerHTML = `<p class="lbl">${S_().build} <span class="mute">${esc(fill(n[L], S, L))}</span></p><div class="sbuild" id="sbd"></div><div class="stiles">${tiles.map(t => `<button data-i="${t.i}" lang="de">${esc(t.x)}</button>`).join("")}</div>`;
    const out = $("#sbd");
    $$("[data-i]").forEach(x => x.onclick = () => {
      if (cmp(x.textContent) === cmp(goal[pos])) {
        out.insertAdjacentHTML("beforeend", `<span lang="de">${esc(goal[pos])}</span> `); x.remove(); pos++;
        if (pos === goal.length) setTimeout(() => done(errs <= 1), 250);
      } else { errs++; x.classList.add("bad"); setTimeout(() => x.classList.remove("bad"), 400); if (errs >= 4) done(false) }
    });
  }
  function lev(a, b) { if (Math.abs(a.length - b.length) > 1) return 2; const m = a.length, n = b.length, d = Array.from({ length: m + 1 }, (_, i) => [i]); for (let j = 1; j <= n; j++) d[0][j] = j; for (let i = 1; i <= m; i++) for (let j = 1; j <= n; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); return d[m][n] }

  /* ---------- выбор ---------- */
  function choice(S, n) {
    const q = { de: n.q.de, uk: n.q.uk, ru: n.q.ru };
    bubble(S, q, null, "ask"); speak(S, strip(fill(q.de, S, "de")), "f");
    const opts = n.opts.filter(o => ok(o, S));
    S.act.innerHTML = `<div class="schoice">${opts.map((o, i) => `<button data-c="${i}"><span lang="de">${esc(fill(o.de, S, "de"))}</span>${S.lv <= 3 ? `<small>${esc(fill(o[L], S, L))}</small>` : ""}</button>`).join("")}</div>`;
    $$("[data-c]").forEach(b => b.onclick = () => {
      const o = opts[+b.dataset.c]; S.act.innerHTML = "";
      bubble(S, { who: "ich", de: o.de, uk: o.uk, ru: o.ru }); speak(S, strip(fill(o.de, S, "de")), sexOf("ich", S));
      (o.set || []).forEach(f => S.f[f] = 1); (o.unset || []).forEach(f => delete S.f[f]);
      S.sc = o.go; S.i = 0; setTimeout(() => step(S), 500);
    });
  }

  /* ---------- воспоминание: слова прошлой серии в её же репликах ---------- */
  async function review(S, n) {
    const head = document.createElement("div"); head.className = "sflash"; head.textContent = `${S_().flash}: ${n[L]}`; S.feed.appendChild(head); scrollEnd(S);
    let lines = [];
    try {
      const old = await getEp(n.topic);
      Object.values(old.sc).forEach(a => a.forEach(x => { if (x.t === "n" && x.task && x.w && !x.if && !/\{HERO\}|\{[^}]*\|/.test(x.de + x[L])) lines.push(x) }));
    } catch (e) { }
    const byK = {}; lines.forEach(x => { const k = x.w[0][2]; (byK[k] = byK[k] || []).push(x) });
    const keys = Object.keys(byK).sort((a, b) => ((P.srs[a] || {}).b || 9) - ((P.srs[b] || {}).b || 9)).slice(0, n.n);
    const queue = keys.map(k => pick(byK[k]));
    const run = () => queue.length ? task(S, queue.shift(), run) : step(S);
    run();
  }

  /* ---------- концовка ---------- */
  function end(S, n) {
    const id = S.ep.id, st = ST();
    st.f = S.f;
    st.d[id] = { e: n.kind, h: S.hero, s: S.n ? Math.round(100 * S.ok / S.n) : 100, at: today() };
    P.t[id] = Object.assign(P.t[id] || {}, { st: "done" });
    if (P.cur <= id) P.cur = Math.min(750, id + 1);
    save(); try { cloudSave() } catch (e) { }
    const nx = (n.next || []).filter(x => D.byId[x.id]);
    S.act.innerHTML = "";
    const card = document.createElement("div"); card.className = "send";
    card.innerHTML = `<div class="sek">${S_().endK[n.kind] || ""}</div><h2>${esc(n[L] || "")}</h2><p>${S_().score(S.ok, S.n)}</p>
      ${nx.length ? `<p class="lbl">${S_().nextEp}</p>${nx.map(x => `<a class="btn main big" href="#/s/${x.id}">${S_().ep} ${x.id}: ${esc(x[L])}</a>`).join("")}` : ""}
      <a class="btn" href="#/s/${id}">${S_().again}</a><a class="btn ghost" href="#/t/${id}?cards">${S_().cards}</a><a class="btn ghost" href="#/map">${S_().map}</a>`;
    S.feed.appendChild(card); scrollEnd(S);
  }

  window.viewStory = viewStory;
  window.storyIntroBtn = id => window.storyHas(id) ? `<a class="btn main big sgo" href="#/s/${id}">${S_().story}</a>` : "";
})();
