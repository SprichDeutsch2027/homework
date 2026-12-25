/* ▭ Стандартный вид урока и домашнего теста — без круга (24.12, просьба преподавателя: запасной, более привычный интерфейс).
   Посередине — одно упражнение листом, обычным шрифтом; слева — упражнения части и таблицы A1; справа — инструменты упражнения и таблицы A2 и выше;
   внизу — ‹ Пропустить · Дальше; окна видеоурока — всегда вверху посередине (meet.js, sdStdOn → полоса sdRingTop).
   Включают ▭ на внешнем ободке круга (sd_std = 1, site.js stdSet); сам включается, если окно слишком низкое или узкое для круга.
   Упражнения, проверка, синхронизация, пометки — те же, что в круге (play.js): здесь только раскладка. */
(function () {
  "use strict";
  if (window.sdStdUI || !window.__gm) return;
  const R = document.documentElement, IN_MEET = (() => { try { return window.parent !== window && /\/meet\.html$/.test(window.parent.location.pathname) } catch (e) { return false } })();
  const esc = s => String(s == null ? "" : s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const lang = () => { try { return window.siteLang() === "ru" ? "ru" : "uk" } catch (e) { return R.lang === "ru" ? "ru" : "uk" } };
  const TX = { uk: { ex: "Вправи", tools: "Інструменти", tab: "Таблиці A1", tab2: "Таблиці A2 +", part: "Частина", hw: "Домашній тест", page: "Сторінка уроку", mark: "Помітки й дошка", cab: "Блокнот", list: "Уся частина одним аркушем" },
    ru: { ex: "Упражнения", tools: "Инструменты", tab: "Таблицы A1", tab2: "Таблицы A2 +", part: "Часть", hw: "Домашний тест", page: "Страница урока", mark: "Пометки и доска", cab: "Блокнот", list: "Вся часть одним листом" } };
  const st = document.createElement("style"); st.id = "sd-std-css"; st.textContent = `@media screen{
html.sd-stdl{--sds-w:clamp(196px,calc((100vw - 916px)/2),300px);--sds-top:64px}
html.sd-stdl body{overflow-x:hidden}
html.sd-stdl .sds{position:fixed;z-index:830;top:calc(var(--sds-top) + 10px);bottom:14px;width:var(--sds-w);box-sizing:border-box;overflow-y:auto;overscroll-behavior:contain;padding:12px;border-radius:18px;
 background:rgba(255,255,255,.86);border:1px solid rgba(150,170,195,.45);box-shadow:0 10px 26px -18px rgba(27,42,68,.6);color:#22344C;font:15px/1.35 "Onest",system-ui,sans-serif;scrollbar-width:thin}
.sds-l{left:14px}.sds-r{right:14px}
.sds h4{margin:14px 4px 6px;font:650 12.5px/1.2 "Onest",system-ui,sans-serif;color:#5B6B82}.sds h4:first-child{margin-top:2px}
.sds-ttl{display:block;margin:0 4px 2px;font:650 16px/1.3 "Onest",system-ui,sans-serif;color:#22344C;text-decoration:none}a.sds-ttl:hover{text-decoration:underline}
.sds-pt{display:flex;flex-wrap:wrap;gap:6px;margin:8px 2px 2px}.sds-pt a,.sds-pt span{min-width:34px;height:34px;padding:0 10px;box-sizing:border-box;border-radius:10px;display:inline-flex;align-items:center;justify-content:center;font-weight:650;font-size:14.5px;text-decoration:none;color:#2C4566;background:#EEF3F8;border:1px solid #D5DEE9}
.sds-pt .on{background:#34507A;border-color:#34507A;color:#fff}.sds-pt a:hover{border-color:#34507A}
.sds-e{width:100%;min-height:36px;display:grid;grid-template-columns:38px 1fr 18px;align-items:center;gap:4px;padding:5px 6px;margin:0 0 1px;border:0;border-radius:10px;background:none;color:inherit;font:inherit;font-size:14.5px;text-align:left;cursor:pointer}
.sds-e b{font-weight:650;color:#34507A}.sds-e span{overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;line-height:1.25}.sds-e i{font-style:normal;color:#1F7A5C;font-weight:700}
.sds-e:hover{background:#EEF3F8}.sds-e.on{background:#34507A;color:#fff}.sds-e.on b,.sds-e.on i{color:#fff}
.sds-t{width:100%;min-height:40px;display:flex;align-items:center;gap:10px;padding:6px 8px;margin:0 0 2px;border:0;border-radius:10px;background:none;color:inherit;font:inherit;font-size:14.5px;text-align:left;cursor:pointer}
.sds-t em{flex:none;width:30px;height:30px;border-radius:9px;display:grid;place-items:center;background:#EEF3F8;font-style:normal;font-size:16px}
.sds-t:hover{background:#EEF3F8}.sds-t:hover em{background:#fff}.sds-t.on em{background:#34507A;color:#fff}.sds-t:disabled{opacity:.45;cursor:default}
.sds button:focus-visible,.sds a:focus-visible{outline:2px solid #34507A;outline-offset:1px}
.sds .sd-tp{position:static;width:auto;height:auto;z-index:auto;display:flex;flex-wrap:wrap;gap:6px;padding:2px}
.sds .sd-tp-b{position:relative;transform:none;width:auto;min-width:36px;height:34px;padding:0 9px;border-radius:10px;font-size:13px;letter-spacing:0;box-shadow:none;background:#fff}
.sds .sd-tp-b[hidden]{display:none}
.sds .sd-tp-b:hover,.sds .sd-tp-b:focus-visible{transform:none;border-color:#34507A}.sds .sd-tp-b.in{animation:none}
.sds .sd-tp-b.k2{background:#FFE3A6}.sds .sd-tp-b.k3{background:#FFC2C2}.sds .sd-tp-b.on{background:#34507A}
.sds .sd-tp-b.k2p,.sds .sd-tp-b.k2,.sds .sd-tp-b.k3{animation:sdsHot 1.1s ease-in-out 3}@keyframes sdsHot{50%{box-shadow:0 0 0 5px rgba(255,180,50,.45)}}

/* верх (меню и окна видео) стоит на месте: лист при прокрутке уходит под него, а не под сами окна */
.sds-cov{position:fixed;left:0;right:0;top:0;height:calc(var(--sds-top) + var(--sds-v,0px));z-index:820;pointer-events:none;background:var(--sd-scene) center bottom/cover no-repeat fixed,#E4EEF6}
/* лист упражнения */
html.sd-stdl .page{width:min(840px,calc(100vw - 2*var(--sds-w) - 104px))!important;max-width:none!important;margin:0 auto!important;padding:calc(var(--sds-top) + var(--sds-v,0px) + 10px) 0 120px!important;background:none!important;position:relative;z-index:1;box-shadow:none!important;border:0!important;overflow:visible!important;min-height:0!important;font-family:"Onest",system-ui,sans-serif!important}
html.sd-stdl .page>.chap,html.sd-stdl .page>.subt,html.sd-stdl .page>.foot,html.sd-stdl .page>.lnav,html.sd-stdl .dc-layer,html.sd-stdl .dc-ground,html.sd-stdl .lk-fr,html.sd-stdl .lk-tape,html.sd-stdl .lk-stkrow,html.sd-stdl .lk-stks,html.sd-stdl .sguide,html.sd-stdl .srm-l,html.sd-stdl .srm-r,html.sd-stdl .page>.goal{display:none!important}
html.sd-stdl .sguide.open:has(.sg-bub.exp){display:flex!important}
html.sd-stdl .sd-gm-head{margin:0 4px 10px!important;display:flex;align-items:center;gap:10px;font:600 14px/1.3 "Onest",system-ui,sans-serif!important;color:#4A5B72}
html.sd-stdl .sd-gm-head span{font:inherit!important;background:none!important;border:0!important;box-shadow:none!important;color:inherit!important;padding:0!important;transform:none!important}
html.sd-stdl .sd-gm-head .sd-gm-pos{margin-left:auto}
html.sd-stdl .page>.gm-card{background:#fff!important;border:1px solid rgba(150,170,195,.4)!important;border-radius:20px!important;box-shadow:0 18px 40px -28px rgba(27,42,68,.6)!important;padding:24px 30px 28px!important;margin:0!important;transform:none!important;font-size:18.5px;line-height:1.6;color:#1C2A40}
html.sd-stdl .page>.gm-card :is(p,li,td,th,.it,.task,.reading,.box,button,input,textarea,.gap){font-family:"Onest",system-ui,sans-serif}
html.sd-stdl .gm-card h2{font:650 22px/1.3 "Onest",system-ui,sans-serif!important;color:#22344C!important;letter-spacing:0!important}
html.sd-stdl .gm-card .task{font-size:16.5px!important;line-height:1.5!important;font-weight:500!important;color:#4A5B72!important;margin:4px 0 18px!important}
html.sd-stdl .gm-card :is(.it,.reading p,.match p,li){font-size:18.5px!important;line-height:1.65!important}
html.sd-stdl .gm-card h2 button,html.sd-stdl .gm-card .sd-gm-dmic,html.sd-stdl .gm-card .sd-va-b{display:none!important}
html.sd-stdl .gm-card .gap.l{display:block;width:min(100%,600px)!important;min-height:44px;box-sizing:border-box;margin:6px 0 4px;padding:7px 12px!important;line-height:1.5}
html.sd-stdl .gm-card .gap.ia-w{font-size:18px}
html.sd-stdl .page>.gm-card:has(>.side:empty),html.sd-stdl .page>.gm-card:not(:has(>.side)){grid-template-columns:minmax(0,1fr)!important}html.sd-stdl .gm-card>.side:empty{display:none}
html.sd-stdl .gm-card>.side:not(:empty){font-size:15px}
html.sd-stdl .gm-card .ia-seg:has(.ia-opt:nth-of-type(3)),html.sd-stdl .gm-card [class~=au-w]~.ia-seg{display:flex;flex-direction:column;align-items:stretch;gap:6px;width:min(100%,560px);margin:8px 0 12px 28px;background:none!important;border:0!important;box-shadow:none!important;padding:0!important}
html.sd-stdl .gm-card .ia-seg:has(.ia-opt:nth-of-type(3)) .ia-opt,html.sd-stdl .gm-card [class~=au-w]~.ia-seg .ia-opt{display:block;width:100%;text-align:left;padding:9px 14px!important;border-radius:12px!important;background:#F1F5FA;border:1px solid #D5DEE9!important;white-space:normal}
html.sd-stdl .gm-card .ia-seg:has(.ia-opt:nth-of-type(3))>i,html.sd-stdl .gm-card [class~=au-w]~.ia-seg>i{display:none}
html.sd-stdl .gm-card .box{transform:none!important;background:#F1F5FA!important;border:1px solid #D5DEE9!important;border-radius:14px!important;box-shadow:none!important}
html.sd-stdl .gm-card .box::before,html.sd-stdl .gm-card .reading::before{display:none!important}
html.sd-stdl .gm-card .reading{background:#F8FAFC!important;border:1px solid #E1E8F0!important;border-radius:14px!important;padding:18px 22px!important;box-shadow:none!important}
html.sd-stdl .gm-card img{max-height:46vh;width:auto;max-width:100%;margin-left:auto;margin-right:auto;transform:none!important}
html.sd-stdl .page>.pic{text-align:center;margin:0 0 14px!important}html.sd-stdl .page>.pic img{max-height:36vh;width:auto;max-width:100%;border-radius:16px}
/* нижняя панель — под листом, посередине */
html.sd-stdl .sd-gm-bar{left:50%!important;right:auto!important;transform:translateX(-50%)!important;bottom:16px!important;width:max-content;background:rgba(255,255,255,.96)!important;border:1px solid rgba(150,170,195,.5)!important;border-radius:16px!important;box-shadow:0 14px 34px -16px rgba(27,42,68,.6)!important;padding:8px!important;gap:8px!important}
html.sd-stdl .sd-gm-bar>button{font-family:"Onest",system-ui,sans-serif!important;border-radius:12px!important;min-height:44px}
html.sd-stdl .sd-gm-bar>.sd-gm-cmp,html.sd-stdl .sd-gm-bar>.sd-gm-memob{display:none!important}
html.sd-stdl .sd-gm-bar>.sd-gm-prev{width:52px!important;font-size:24px!important;background:#EEF3F8!important;border:1px solid #D5DEE9!important;color:#2C4566!important}
html.sd-stdl .sd-gm-bar>.sd-gm-skip{padding:0 16px!important;color:#4A5B72!important}
html.sd-stdl .sd-gm-bar>.sd-gm-ok{padding:0 24px!important;font-size:17px!important}
html.sd-stdl .sd-gm-pop{z-index:955}
}
@media print{.sds,.sds-cov{display:none!important}}`;
  document.head.appendChild(st);

  const L = document.createElement("aside"), Rr = document.createElement("aside"); L.className = "sds sds-l"; Rr.className = "sds sds-r"; L.dataset.nobk = Rr.dataset.nobk = "1";
  L.innerHTML = `<div class="sds-h"></div><div class="sds-n"></div><h4 class="sds-t1"></h4><div class="sds-tl"></div>`;
  Rr.innerHTML = `<h4 class="sds-th"></h4><div class="sds-tt"></div><h4 class="sds-t2"></h4><div class="sds-tr"></div>`;
  const cov = document.createElement("div"); cov.className = "sds-cov"; cov.setAttribute("aria-hidden", "true");
  let on = false, parts = null, kid = false;
  const X = () => window.__gm.std;

  /* части урока и домашний тест — из lessons.json (один раз) */
  async function loadParts() {
    if (parts) return parts; parts = []; const m = location.pathname.match(/\/lessons\/([^/]+)\/part(\d)\.html$/); if (!m) return parts;
    const base = location.pathname.replace(/lessons\/.*$/, "");
    const J = await fetch(base + "lessons.json").then(r => r.ok ? r.json() : []).catch(() => []), l = (Array.isArray(J) ? J : []).find(x => x.slug === decodeURIComponent(m[1]));
    for (let i = 1; i <= 3; i++) if ((l && l["part" + i]) || i === +m[2]) parts.push({ t: String(i), href: `part${i}.html`, on: i === +m[2] });
    if (l && l.hw) parts.push({ t: "🏠", ti: "hw", href: base + l.hw }); if (on) head(); return parts;
  }
  function head() {
    const x = X(), t = TX[lang()], home = x.navHome && x.navHome.getAttribute("href"), nm = x.title || document.title;
    L.querySelector(".sds-h").innerHTML = (home ? `<a class="sds-ttl" href="${esc(home)}" title="${esc(t.page)}">${esc(nm)}</a>` : `<b class="sds-ttl">${esc(nm)}</b>`) +
      (parts && parts.length > 1 ? `<div class="sds-pt">${parts.map(p => p.on ? `<span class="on" title="${esc(t.part)} ${p.t}">${p.t}</span>` : `<a href="${esc(p.href)}" title="${esc(p.ti ? t.hw : t.part + " " + p.t)}">${p.t}</a>`).join("")}</div>` : "");
  }
  function nav() {
    const x = X(), c = x.cur(); let sec = null, h = "";
    x.G.forEach((g, i) => { const s = (x.hwt && !g.secT ? "" : x.sec(g) || g.secT) || TX[lang()].ex; if (s !== sec) { sec = s; h += `<h4>${esc(s)}</h4>` }
      h += `<button type="button" class="sds-e${i === c ? " on" : ""}" data-k="${i}"${i === c ? ' aria-current="true"' : ""} title="${esc(g.name)}"><b>${esc(g.kind === "memo" ? "📌" : g.num || i + 1)}</b><span>${esc(g.name)}</span><i>${x.S.done[i] ? "✓" : ""}</i></button>` });
    const n = L.querySelector(".sds-n"); if (n._h !== h) { n._h = h; n.innerHTML = h; const e = n.querySelector(".on"); if (e && L.scrollHeight > L.clientHeight) { const r = e.getBoundingClientRect(), q = L.getBoundingClientRect(); if (r.top < q.top || r.bottom > q.bottom) L.scrollTop += r.top - q.top - 80 } }
  }
  L.addEventListener("click", e => { const b = e.target.closest(".sds-e"); if (b) { const k = +b.dataset.k, c = X().cur(); if (k !== c) X().go(k, k > c ? 1 : -1) } });
  function band() { const v = IN_MEET && +window.sdRingTop > 0 ? Math.max(0, +window.sdRingTop - 64) : 0; R.style.setProperty("--sds-v", v + "px") }
  document.addEventListener("mt:top", () => { if (on) band() });

  function draw() {
    const t = TX[lang()];
    if (!on) { on = true; R.classList.add("sd-stdl"); kid = R.classList.contains("sd-lkid"); R.classList.remove("sd-lkid"); document.body.append(L, Rr, cov); head(); loadParts();
      window.sdStdGeo = { std: { l: L.querySelector(".sds-tl"), r: Rr.querySelector(".sds-tr") } }; try { window.sdTipsLay(window.sdStdGeo) } catch (e) { }
      if (IN_MEET) try { window.parent.sdMeetSize && window.parent.sdMeetSize() } catch (e) { } window.scrollTo(0, 0) }
    L.querySelector(".sds-t1").textContent = t.tab; Rr.querySelector(".sds-t2").textContent = t.tab2; Rr.querySelector(".sds-th").textContent = t.tools;
    R.classList.remove("sd-lkid"); nav(); band();
  }
  function off() {
    if (!on) return; on = false; R.classList.remove("sd-stdl"); if (kid) R.classList.add("sd-lkid"); L.remove(); Rr.remove(); cov.remove(); R.style.removeProperty("--sds-v");
    window.sdStdGeo = null; try { window.sdTipsLay(window.sdOrbGeo || null) } catch (e) { }
  }
  /* инструменты упражнения (play.js rimSync) + пометки, блокнот, весь лист */
  function tools(T) {
    if (!on) return; const t = TX[lang()], A = T.slice();
    if (window.siteMN && window.siteMN.menu && document.querySelector(".sb-mn")) A.push({ ico: "📌", t: t.mark, fn: b => window.siteMN.menu(b) });
    if (window.siteCab) A.push({ ico: "✏️", t: t.cab, fn: () => window.siteCab.padPin() });
    A.push({ ico: "📄", t: t.list, fn: () => X().sheet() });
    const box = Rr.querySelector(".sds-tt"); box.innerHTML = "";
    A.forEach(o => { const b = document.createElement("button"); b.type = "button"; b.className = "sds-t" + (o.on ? " on" : ""); b.title = o.t; b.disabled = !!o.dis; if ("pace" in o) { b.dataset.pace = o.pace; b.dataset.pv = o.pv } b.innerHTML = `<em aria-hidden="true"></em><span></span>`;
      b.firstChild.textContent = o.ico; b.lastChild.textContent = o.t; b.onclick = e => { e.stopPropagation(); o.fn(b) }; box.appendChild(b) });
  }
  document.addEventListener("ia:change", () => { if (on) nav() });
  new MutationObserver(() => { if (on) nav() }).observe(document.querySelector(".page"), { subtree: false, childList: true });
  window.sdStdUI = { draw, off, tools, on: () => on };
})();
