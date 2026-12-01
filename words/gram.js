/* «Грамматика»: типичные темы обсуждают наши персонажи (спрайты из анимаций тренажёра), потом — 5 быстрых заданий.
   Данные — data/gram/{de,en}.json (собирает tools/gram_build.py). Маршруты: #/gram, #/gram/<id>.
   Работает и без профиля: язык темы — немецкий/английский переключателем. */
const GRX = {
  uk: { title: "Граматика", sub: "Наші герої пояснюють — ти перевіряєш себе", next: "Далі", check: "Перевіримо? →", again: "Ще раз", back: "← До тем", nextT: "Наступна тема →",
        ok: ["Так!", "Точно!", "Супер!", "Є!"], no: ["Ой…", "Майже!", "Не зовсім"], score: "Правильно", of: "з", done: "✓", table: "Шпаргалка", lv: "рівень", tap: "торкнись, щоб далі" },
  ru: { title: "Грамматика", sub: "Наши герои объясняют — ты проверяешь себя", next: "Дальше", check: "Проверим? →", again: "Ещё раз", back: "← К темам", nextT: "Следующая тема →",
        ok: ["Да!", "Точно!", "Супер!", "Есть!"], no: ["Ой…", "Почти!", "Не совсем"], score: "Правильно", of: "из", done: "✓", table: "Шпаргалка", lv: "уровень", tap: "тапни, чтобы дальше" } };
const GR = { data: {}, tl: null };
const grL = () => (typeof P !== "undefined" && P && P.l1) || (localStorage.getItem("wr_ui_l") === "ru" ? "ru" : "uk");
const grT = () => GRX[grL()] || GRX.uk;
const grTL = () => GR.tl || (typeof P !== "undefined" && P && P.tl) || localStorage.getItem("wr_cur_tl") || "de";
const grSP = (who, st) => `img/loc/sp/${who}_${who === "malysh" ? ({ talk: "hold", oops: "idle", wup: "cheer" }[st] || st) : st}.webp`;
const grMark = s => esc(s).replace(/\*([^*]+)\*/g, "<mark>$1</mark>");
const grDone = () => { try { return JSON.parse(localStorage.getItem("gram_done_" + grTL()) || "{}") } catch (e) { return {} } };
async function grLoad(tl) { if (typeof voLoad === "function") voLoad(tl); if (!GR.data[tl]) GR.data[tl] = await fetch(`data/gram/${tl}.json`, { cache: "no-cache" }).then(r => r.json()).catch(() => []); return GR.data[tl] }
/* озвучка: сначала запись нейросетевым голосом (voice.js, по полу персонажа), если её нет — голос браузера */
const GR_SEX = { irina: "f", nika: "f", lyuda: "f", rosa: "f", danya: "m", igor: "m", vitya: "m", amir: "m", malysh: "m" };
function grSpeak(text, tl, rate, who) {
  const t = String(text || "").replace(/\*/g, "");
  if (who !== "-" && typeof voPlay === "function" && voPlay(t, tl, GR_SEX[who] || "f", (rate || .9) < .8 ? .85 : 1, null, () => grSpeak(text, tl, rate, "-"))) return;
  if (!window.speechSynthesis) return;
  try { speechSynthesis.cancel(); const v = voBest(tl);
    const u = new SpeechSynthesisUtterance(text.replace(/\*/g, "")); u.lang = tl === "en" ? "en-US" : "de-DE"; if (v) u.voice = v; u.rate = rate || .9; speechSynthesis.speak(u) } catch (e) { }
}
/* фраза задания с верным ответом: «stehe … auf» заполняет оба пропуска, подсказка «(aufstehen)» не читается (как tools/voice/collect.py full) */
function grFull(s, ans) {
  const parts = (s.match(/___/g) || []).length > 1 ? ans.split("…").map(x => x.trim()) : [ans];
  parts.forEach(p => { s = s.replace("___", p === "—" ? "" : p) });
  return s.replace(/\s*\([^)]*\)\s*$/, "").replace(/\s+/g, " ").replace(/\s+([.,!?])/g, "$1").trim();
}
function grHead() { return typeof head === "function" && typeof P !== "undefined" && P ? head() : "" }

async function viewGram(parts) {
  if (parts[1]) return viewGramTopic(parts[1]);
  const T = grT(), tl = grTL(), data = await grLoad(tl), done = grDone();
  const lv = [...new Set(data.map(t => t.lv))];
  app().innerHTML = grHead() + `<div class="gram">
    <div class="grhd"><div><h1>${T.title}</h1><p class="mute">${T.sub}</p></div>
      <div class="grlang"><button class="tog ${tl === "de" ? "on" : ""}" data-tl="de">🇩🇪</button><button class="tog ${tl === "en" ? "on" : ""}" data-tl="en">🇬🇧</button></div></div>
    ${lv.map(l => `<h3 class="grlv">${l}</h3><div class="grlist">${data.filter(t => t.lv === l).map(t => `<a class="grcard" href="#/gram/${t.id}">
      <span class="grfaces"><img src="${grSP(t.cast[0], "idle")}" alt=""><img src="${grSP(t.cast[1], "idle")}" alt=""></span>
      <b>${esc(t.t)}</b><small>${esc(t[grL()] || t.uk)}</small>${done[t.id] !== undefined ? `<i class="grok">${T.done} ${done[t.id]}/5</i>` : ""}</a>`).join("")}</div>`).join("")}</div>`;
  $$("[data-tl]").forEach(b => b.onclick = () => { GR.tl = b.dataset.tl; viewGram(["gram"]) });
}

async function viewGramTopic(id) {
  const T = grT(), tl = grTL(), data = await grLoad(tl), k = data.findIndex(t => t.id === id), t = data[k];
  if (!t) { location.hash = "#/gram"; return }
  const lg = grL(), [A, B] = t.cast;
  app().innerHTML = grHead() + `<div class="gram grtopic"><div class="rdhead"><a href="#/gram" class="chip">←</a><b class="rdt">${esc(t.t)}</b><span class="lvb">${t.lv}</span></div>
    <div class="grstage"><div class="grbubble" id="gb"></div>
      <img class="grwho l" id="wa" src="${grSP(A, "idle")}" alt=""><img class="grwho r" id="wb" src="${grSP(B, "idle")}" alt=""></div>
    <div id="gx"></div><p class="mute small grtap" id="gtap">${T.tap}</p><div id="gq"></div></div>`;
  const who = n => n ? B : A, im = n => $(n ? "#wb" : "#wa");
  const pose = (n, st) => { im(n).src = grSP(who(n), st); im(1 - n).src = grSP(who(1 - n), "idle") };
  let i = 0;
  const show = () => {
    if (i >= t.lines.length) return table();
    const [n, ru, uk, ex] = t.lines[i]; pose(n, "talk");
    const gb = $("#gb"); gb.className = "grbubble " + (n ? "r" : "l"); gb.innerHTML = esc(lg === "ru" ? ru : uk); gb.style.animation = "none"; gb.offsetHeight; gb.style.animation = "";
    $("#gx").innerHTML = ex ? `<div class="grex"><span>${grMark(ex)}</span><button class="say" id="gsay">🔊</button></div>` : "";
    if (ex) { grSpeak(ex, tl, .9, who(n)); $("#gsay").onclick = e => { e.stopPropagation(); grSpeak(ex, tl, .75, who(n)) } }
    i++;
  };
  const table = () => {
    pose(0, "wup"); $("#gb").className = "grbubble l"; $("#gb").innerHTML = "📋 " + T.table; $("#gtap").remove();
    $("#gx").innerHTML = `<table class="grtab">${t.table.map(r => `<tr>${r.map(c => `<td>${esc(c)}</td>`).join("")}</tr>`).join("")}</table><button class="main big" id="gch">${T.check}</button>`;
    $(".grstage").onclick = null; $("#gch").onclick = () => quiz(0, 0);
  };
  const quiz = (q, sc) => {
    if (q >= t.quiz.length) return finish(sc);
    const [s, opts, ok, wr, wu] = t.quiz[q];
    pose(1, "idle"); $("#gb").className = "grbubble r"; $("#gb").innerHTML = `${q + 1} / ${t.quiz.length}`;
    $("#gx").innerHTML = ""; $("#gq").innerHTML = `<div class="grq">${esc(s).replace("___", "<u>&nbsp;?&nbsp;</u>")}</div><div class="gropts">${opts.map((o, n) => `<button class="gro" data-n="${n}">${esc(o)}</button>`).join("")}</div><p class="grwhy" id="gw"></p>`;
    $$(".gro").forEach(b => b.onclick = () => {
      const n = +b.dataset.n, good = n === ok; $$(".gro").forEach(x => { x.disabled = true; if (+x.dataset.n === ok) x.classList.add("ok") }); if (!good) b.classList.add("no");
      pose(good ? 0 : 1, good ? "cheer" : "oops"); const pick = a => a[Math.floor(Math.random()*a.length)];
      $("#gb").className = "grbubble " + (good ? "l" : "r"); $("#gb").innerHTML = (good ? pick(T.ok) : pick(T.no));
      $("#gw").innerHTML = `${esc(lg === "ru" ? wr : wu)}`; grSpeak(grFull(s, opts[ok]), tl, .9, A);
      $("#gq").insertAdjacentHTML("beforeend", `<button class="main" id="gn">${T.next} →</button>`); $("#gn").onclick = () => quiz(q + 1, sc + (good ? 1 : 0));
    });
  };
  const finish = sc => {
    const d = grDone(); d[t.id] = Math.max(sc, d[t.id] || 0); try { localStorage.setItem("gram_done_" + tl, JSON.stringify(d)) } catch (e) { }
    pose(0, "cheer"); im(1).src = grSP(B, sc >= 4 ? "cheer" : "idle");
    $("#gb").className = "grbubble l"; $("#gb").innerHTML = `${T.score}: ${sc} ${T.of} ${t.quiz.length}${sc === 5 ? " 🎉" : ""}`;
    const nx = data[k + 1];
    $("#gq").innerHTML = `<div class="row"><button class="ghost" id="gr">${T.again}</button><a class="btn ghost" href="#/gram">${T.back}</a>${nx ? `<a class="main btn" href="#/gram/${nx.id}">${T.nextT}</a>` : ""}</div>`;
    $("#gr").onclick = () => viewGramTopic(id);
  };
  $(".grstage").onclick = show; $("#gtap").onclick = show; show();
}

/* «Гёте»: раздел готовится — персонаж объясняет, что здесь будет и чем заняться сейчас */
function viewGoethe() {
  const lg = grL(), ru = lg === "ru";
  const lv = [["A1", "Start Deutsch 1", ru ? "Hören, Lesen, Schreiben (формуляр и e-mail), Sprechen (о себе, вопросы, просьбы)" : "Hören, Lesen, Schreiben (формуляр і e-mail), Sprechen (про себе, запитання, прохання)"],
              ["A2", "Goethe-Zertifikat A2", ru ? "4 части Lesen и Hören, SMS и e-mail, разговор в паре" : "4 частини Lesen і Hören, SMS і e-mail, розмова в парі"],
              ["B1", "Goethe-Zertifikat B1", ru ? "модули отдельно: блог, статьи, форум, презентация" : "модулі окремо: блог, статті, форум, презентація"],
              ["B2", "Goethe-Zertifikat B2", ru ? "мнения, репортаж, доклад и дискуссия" : "думки, репортаж, доповідь і дискусія"],
              ["C1", "Goethe-Zertifikat C1", ru ? "научно-популярные тексты, подкаст, доклад 5 минут" : "науково-популярні тексти, подкаст, доповідь 5 хвилин"]];
  app().innerHTML = grHead() + `<div class="gram"><div class="grhd"><div><h1>Goethe</h1><p class="mute">${ru ? "Подготовка к экзаменам A1–C1 по темам курса" : "Підготовка до іспитів A1–C1 за темами курсу"}</p></div></div>
    <div class="grstage small"><div class="grbubble l">${ru ? "Я Игорь. Скоро здесь будут тренировки: каждая — по пройденным темам и с их грамматикой. Пока готовим — вот что пригодится уже сейчас." : "Я Ігор. Незабаром тут будуть тренування: кожне — за пройденими темами і з їхньою граматикою. Поки готуємо — ось що знадобиться вже зараз."}</div>
      <img class="grwho l" src="img/loc/sp/igor_talk.webp" alt=""><img class="grwho r" src="img/loc/sp/nika_idle.webp" alt=""></div>
    <div id="gdtz"></div>
    <div class="row" style="margin:10px 0 16px"><a class="main btn" href="#/gram">📐 ${ru ? "Грамматика" : "Граматика"}</a><a class="btn ghost" href="#/read">📖 ${ru ? "Чтиво" : "Чтиво"}</a><a class="btn ghost" href="#/">🧭 ${ru ? "Тренажёр" : "Тренажер"}</a></div>
    ${lv.map(([l, n, d]) => `<div class="wl"><div class="wlh"><span class="lvb">${l}</span> <b>${n}</b><span style="flex:1"></span><small class="mute">${ru ? "скоро" : "незабаром"}</small></div><div class="mute small">${d}</div></div>`).join("")}</div>`;
  goetheLessons(ru);
}

/* «Гёте»: уроки курса DTZ B1 (и другие экзаменационные) — из lessons.json (sec: "goethe"; кладёт tools/lesson_publish.py) */
function goetheLessons(ru) {
  const box = document.getElementById("gdtz"); if (!box) return;
  fetch("../lessons.json", { cache: "no-cache" }).then(r => r.ok ? r.json() : []).then(ls => {
    ls = ls.filter(l => l.sec === "goethe" || /^dtz/i.test(l.slug || "")); if (!ls.length || !document.body.contains(box)) return;
    const T = ru ? { h: "DTZ B1 — уроки подготовки", s: "Lesen, Hören, Schreiben и Sprechen в формате экзамена", p: "Часть", hw: "Домашка" }
                 : { h: "DTZ B1 — уроки підготовки", s: "Lesen, Hören, Schreiben і Sprechen у форматі іспиту", p: "Частина", hw: "Домашка" };
    const chip = "display:inline-block;padding:4px 12px;margin:4px 6px 0 0;border:1.5px solid var(--acc);border-radius:14px;color:var(--acc);text-decoration:none;font-weight:600;font-size:14px;background:#fff";
    box.innerHTML = `<div style="margin:12px 0 4px"><b style="font-size:19px">🎯 ${T.h}</b><div class="mute small">${T.s}</div></div>` + ls.map(l => {
      const u = "../lessons/" + encodeURIComponent(l.slug) + "/";
      return `<div style="background:#fff;border:1px solid #E2E5EE;border-left:6px solid var(--acc);border-radius:14px;padding:10px 14px;margin:8px 0">
        <a href="${u}" style="color:inherit;text-decoration:none"><b>${esc(l.title)}</b><div class="mute small">${esc([l.stufe, l.date_h].filter(Boolean).join(" · "))}</div></a>
        <div>${[1, 2, 3].filter(k => l["part" + k]).map(k => `<a style="${chip}" href="${u}part${k}.html">${T.p} ${k}</a>`).join("")}${l.hw ? `<a style="${chip};background:var(--acc);color:#fff" href="${esc(l.hw)}">${T.hw}</a>` : ""}</div></div>`;
    }).join("");
    const b = document.querySelector(".grstage .grbubble");
    if (b) b.textContent = ru ? "Я Игорь. Здесь уроки подготовки к экзамену DTZ B1: каждый — с Lesen, Hören, Schreiben и Sprechen в формате экзамена и домашним тестом. Тренировки Goethe A1–C1 — скоро."
                              : "Я Ігор. Тут уроки підготовки до іспиту DTZ B1: кожен — з Lesen, Hören, Schreiben і Sprechen у форматі іспиту та домашнім тестом. Тренування Goethe A1–C1 — незабаром.";
  }).catch(() => { });
}
