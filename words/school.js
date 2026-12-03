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
        g1: "Почнемо з 1 класу — сторінки тем уже готуємо. Інші класи з'являться згодом." },
  ru: { title: "Школа", sub: "Школьные предметы простым языком — класс за классом", de: "Немецкая школа", en: "Американская школа",
        cls: "класс", soon: "готовим", topics: "тем", base: "Основа", pick: "Выбери класс",
        hi: { de: "Я Ирина. Здесь темы немецкой школы: объясняю простым немецким, а если непонятно — есть «Объясни проще».",
              en: "Я Ирина. Здесь темы американской школы: объясняю простым английским, а если непонятно — есть «Объясни проще»." },
        g1: "Начнём с 1 класса — страницы тем уже готовим. Другие классы появятся позже." } };
const SC = { map: null };
const scT = () => SCX[grL()] || SCX.uk;
const scTL = () => { try { return localStorage.getItem("school_tl") === "en" ? "en" : "de" } catch (e) { return "de" } };
async function scMap() { if (!SC.map) SC.map = await fetch("data/school/map.json", { cache: "no-cache" }).then(r => r.json()).catch(() => ({})); return SC.map }

async function viewSchool(parts) {
  const T = scT(), lg = grL(), M = await scMap();
  let tl = parts[1] === "en" || parts[1] === "de" ? parts[1] : scTL(); try { localStorage.setItem("school_tl", tl) } catch (e) { }
  const S = M[tl] || { grades: [], max: 12 }, have = S.grades.map(x => x.g), g = +(parts[2] || have[0] || 1), G = S.grades.find(x => x.g === g);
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
      <ol class="sctops">${s.topics.map(t => `<li><span><b>${esc(t.t)}</b><small>${esc(t[lg] || t.uk)}</small></span><i class="scsoon">${T.soon}</i></li>`).join("")}</ol>
      <p class="scsrc">${T.base}: ${esc(s.src)}</p></section>`).join("")}</div>` : ""}</div>`;
  const w = $("#scw"); setTimeout(() => { if (w && w.isConnected) w.src = grSP("irina", "idle") }, 2600);
}
