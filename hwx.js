/* hwx.js — удобства домашнего теста (23.12.2026, просьба преподавателя «максимально удобным, чтобы всё работало»). Подключает site.js на страницах тестов.
   Работает поверх готовых страниц (разметку не меняет), поэтому исправляет сразу все тесты — старые и новые, всех курсов:
   1) ответы 1.1–2.2, 🎧 и запись голоса не пропадают при обновлении или закрытии страницы (localStorage <id>_ans → облачный черновик hwSync; запись — IndexedDB);
   2) «Проверить» с пустыми пропусками не засчитывает их ошибкой: показывает первый пустой, проверить всё равно — отдельной кнопкой;
   3) перед отправкой — список «Что осталось»; вписанное, но не проверенное, проверяется само (раньше уходило «не проверено», и все слова считались ошибками);
   4) ä ö ü ß — закрыты, открывает отдельная кнопка вне текста (немецкие тесты; 30.12);
   5) prog(el) — сколько в упражнении сделано: play.js не ставит «✓» пустым упражнениям.
   6) (24.12) итог теста по пунктам — в облако ученика (ключ lx_sd_hwr): связь «урок → домашка → запомнил ли» для разбора упражнений (tools/kern_hear/link.py);
      в письмо преподавателю добавляется строка «ID: <тест>» — по ней отчёт связывается с уроком (поле hw в lessons.json). Тексты писем ученика в облако не пишутся;
   Семейства: std — homework-test-builder (и MSA); dtz, a2x, epx — свои движки (ответы хранят сами): для них 1 (только запись), 3, 4. Проверка — tools/test/hw_test.py */
(() => {
  if (window.hwx) return;
  const $ = id => document.getElementById(id), QA = (s, r) => [...(r || document).querySelectorAll(s)], txt = e => (e ? e.textContent || "" : "").replace(/\s+/g, " ").trim();
  const page = document.querySelector(".page"), send = $("send") || $("a2-send") || $("ep-send"); if (!page || !send) return;
  const STD = !!document.querySelector("[data-check]") && !!$("v1"), uk = (document.documentElement.lang || "").slice(0, 2) !== "ru";
  const L = uk ? { left: "Що ще залишилось", leftP: "Натисни рядок — перейдеш до завдання.", back: "Повернутися й доробити", anyway: "Надіслати так", empty: n => `порожніх: ${n}`, noans: n => `без відповіді: ${n}`, notext: "немає тексту", norec: "немає запису",
      steps: n => `залишилось кроків: ${n}`, again: d => `Це ДЗ вже надіслано ${d}. Надіслати ще раз?`, chk: n => `Порожніх пропусків: ${n}`, chkGo: "Перевірити так", saved: "Відповіді збережено — можна продовжити", recOk: "Запис готовий і збережений — він надійде викладачу разом з ДЗ.", recSaved: "Запис збережено з минулого разу", ans: "Відповіді", sentAt: d => `✓ Надіслано ${d}`, close: "Закрити" }
    : { left: "Что ещё осталось", leftP: "Нажми строку — перейдёшь к заданию.", back: "Вернуться и доделать", anyway: "Отправить так", empty: n => `пустых: ${n}`, noans: n => `без ответа: ${n}`, notext: "нет текста", norec: "нет записи",
      steps: n => `осталось шагов: ${n}`, again: d => `Это ДЗ уже отправлено ${d}. Отправить ещё раз?`, chk: n => `Пустых пропусков: ${n}`, chkGo: "Проверить так", saved: "Ответы сохранены — можно продолжать", recOk: "Запись готова и сохранена — она придёт преподавателю вместе с ДЗ.", recSaved: "Запись сохранена с прошлого раза", ans: "Ответы", sentAt: d => `✓ Отправлено ${d}`, close: "Закрыть" };
  const ID = (() => { for (const s of document.scripts) { const t = s.textContent; if (!t || t.length < 50) continue; const i = t.search(/(const C=|EPC\s*=)\{/); if (i < 0) continue; const m = t.slice(i).match(/"id":\s*"([^"]+)"/); if (m) return m[1] } return decodeURIComponent(location.pathname.split("/").pop() || "").replace(/\.html$/, "") })();
  const KEY = ID + "_ans", jget = () => { try { return JSON.parse(localStorage.getItem(KEY) || "null") } catch (e) { return null } };
  let A = jget() || {}; A.v = A.v || {}; A.o = A.o || {}; A.c = A.c || {};
  const store = () => { try { const s = JSON.stringify(A); if (s !== localStorage.getItem(KEY)) localStorage.setItem(KEY, s) } catch (e) { } };
  const css = document.createElement("style"); css.textContent = `
.hwx-ur{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:8px 0}.hwx-um{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 10px}.hwx-ur .hwx-um{margin:0}.hwx-um[hidden],.hwx-uk[hidden]{display:none!important}
.hwx-um button,.hwx-uk{font:600 17px/1 system-ui,sans-serif;min-width:38px;height:36px;padding:0 6px;border:1px solid #D9DEEA;border-radius:10px;background:#F6F8FC;color:#26314F;cursor:pointer;touch-action:manipulation}.hwx-uk{font-size:15px;padding:0 12px;color:#5B6680;letter-spacing:.04em}
.hwx-um button:hover,.hwx-uk:hover{background:#E6ECFA}.hwx-uk.on{background:#26314F;border-color:#26314F;color:#fff}
.hwx-uk.rim,.hwx-um.rim button{position:fixed;z-index:960;transform:translate(-50%,-50%);width:40px;min-width:40px;height:40px;padding:0;border-radius:50%;font-size:17px;letter-spacing:0;box-shadow:0 3px 8px -3px rgba(20,35,60,.35)}.hwx-um.rim{display:contents}
@media(pointer:coarse){.hwx-um:not(.rim) button{min-width:46px;height:42px;font-size:20px}.hwx-uk:not(.rim){height:40px}}
.hwx-d{position:fixed;inset:0;z-index:2000;display:grid;place-items:center;padding:16px;background:rgba(24,32,52,.45)}
.hwx-c{width:min(440px,100%);max-height:86vh;overflow:auto;background:#fff;color:#26314F;border-radius:20px;padding:20px;font:500 16px/1.45 system-ui,sans-serif;box-shadow:0 24px 60px rgba(20,28,50,.35)}
.hwx-c h3{margin:0 0 4px;font:700 20px/1.3 system-ui,sans-serif;color:#26314F}.hwx-c p{margin:0 0 10px;color:#5B6680;font-size:15px}
.hwx-r{display:flex;justify-content:space-between;gap:12px;width:100%;text-align:left;font:inherit;border:1px solid #E1E6F0;background:#F8FAFE;color:inherit;border-radius:12px;padding:10px 12px;margin:0 0 6px;cursor:pointer}.hwx-r:hover{border-color:#6B86D6}.hwx-r small{color:#A85A12;white-space:nowrap;font-size:14px}
.hwx-b{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.hwx-b button{flex:1 1 160px;font:600 16px system-ui,sans-serif;border-radius:12px;padding:11px 14px;cursor:pointer;border:1px solid #C9D2E6;background:#fff;color:#26314F}.hwx-b .m{background:#2F6FDB;border-color:#2F6FDB;color:#fff}
.hwx-n{display:inline-flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:8px;margin-left:8px;color:#8A4B00;font-weight:600;font-size:15px}.hwx-n button{font:inherit;font-size:14px;border:1px solid #D9A45B;background:#fff;color:#8A4B00;border-radius:10px;padding:4px 10px;cursor:pointer}
#g1 .hint,#v1 .hint{white-space:nowrap}html.gm-ring .hwx-lst{display:none!important}html.gm-ring #spa:not([hidden]){display:block!important;width:380px!important;margin:4px auto!important}
.why{margin:2px 0 10px 26px;padding:7px 11px;border-left:3px solid #E39A2D;background:#FFF6DF;font-size:15px;line-height:1.45;border-radius:0 8px 8px 0}
html.gm-ring .page .w0{max-width:600px}html.gm-ring .page .w0card{min-height:312px;padding:12px 14px}html.gm-ring .page .wpimg{max-height:150px;margin:2px auto}
html.gm-ring .page .w0opts{flex-direction:row;gap:8px}html.gm-ring .page .w0opts .opt{flex:1 1 0;min-width:0;font-size:16px;padding:8px 6px}html.gm-ring .page .wpb{min-height:48px;padding:7px 6px}
html.gm-ring .page .w0q{margin:4px 0}html.gm-ring .page .wppic{width:auto;max-width:100%;max-height:158px;margin:0 auto}html.gm-ring .page .w0card:has(.wppic):has(.w0q) .task{display:none!important}html.gm-ring .page .w0card:has(.wppic) .w0q{font-size:17px!important}html.gm-ring .page .w0card:has(.w0q) .wppic{max-height:120px}html.gm-ring .page .chips .pair{display:inline;margin-left:5px;font-size:13px}html.gm-ring .page .w0card:has(.wppic):has(.w0q) .chips .opt.bad{display:none}html.gm-ring .page .chips{gap:6px;margin-top:6px}html.gm-ring .page .chips .opt{padding:3px 10px;min-height:30px;font-size:14px}
html.gm-ring .page #wpsent{max-height:58px;overflow:auto}html.gm-ring .page .wpsent{margin:2px 0;font-size:15px}html.gm-ring .page .w0sum{max-height:170px;overflow:auto;columns:2;font-size:14px}html.gm-ring .page .w0card .task{margin:0 0 4px!important}
.hwx-more{font-weight:450;opacity:.8}@media(max-width:959px){.sguide .sg-bub.react{display:none}}
@media(max-width:560px){.wpm{gap:5px!important}.wpb{font:600 12.5px/1.2 system-ui,sans-serif!important;padding:9px 2px!important}.w0card{padding:12px 10px!important;min-height:0!important}}
.inp.hwx-e{border-bottom-color:#E08A1E!important;background:#FFF3DC!important}
.hwx-t{position:fixed;left:50%;bottom:92px;translate:-50% 0;z-index:1500;background:#26314F;color:#fff;border-radius:14px;padding:10px 16px;font:600 15px system-ui,sans-serif;box-shadow:0 10px 30px rgba(20,28,50,.3);max-width:88vw}
@media print{.hwx-um,.hwx-ur,.hwx-uk,.hwx-d,.hwx-t,.hwx-n{display:none!important}}`; document.head.appendChild(css);

  /* ---------- где что лежит ---------- */
  const exOf = el => el && (el.closest(".ex") || el.closest("section,article"));
  const secOf = el => { let r = null; for (const x of QA(".sec", page)) { if (x.compareDocumentPosition(el) & 4) r = x; else break } return r };      // dtz, a2x, epx: раздел — ближайшая полоса «🎧 Hören» выше
  const title = el => { if (!STD) return txt(secOf(el)).slice(0, 60); const ex = exOf(el), h = ex && ex.querySelector("h2,h3"); if (!h) return ""; const n = h.querySelector(".num"), c = h.cloneNode(true); QA(".stars,.num,span,button,svg", c).forEach(x => x.remove()); return [n ? txt(n) : "", txt(c)].filter(Boolean).join(" · ").slice(0, 60) };
  const wc = s => (String(s || "").match(/[\p{L}\p{N}]+/gu) || []).length, vis = e => !!e && !e.hidden;
  const hs = s => { let h = 5381; for (const c of s) h = (h * 33 ^ c.charCodeAt(0)) >>> 0; return h.toString(36) };
  const inpKey = i => { const p = i.closest("p"); if (!p) return ""; const c = p.cloneNode(true); QA(".fix,.why,.hint,.mi-d,.mi-tag,.hwx-n,input,svg", c).forEach(x => x.remove()); return hs(txt(c)) };
  const optKey = o => hs(QA(".opt", o).map(b => txt(b)).sort().join("|") + "|" + (() => { const c = o.previousElementSibling && o.previousElementSibling.cloneNode(true); if (c) QA(".mi-d,.mi-tag", c).forEach(x => x.remove()); return txt(c) })().replace(/^\d+\./, ""));
  const gapsOf = id => QA(`#${id} input.inp`), chkBtn = id => document.querySelector(`.page [data-check="${id}"]`);
  const stdG = STD ? ["v1", "g1"].filter(id => $(id) && chkBtn(id)) : [], stdO = STD ? ["v2", "au", "g2"].filter(id => $(id)) : [];
  const rec = () => $("spa") || $("recout") && ($("recout").querySelector("audio") || $("recout")), recHas = () => { const a = $("spa"); if (a) return !a.hidden && !!a.src; const r = $("recout"); return !!(r && (r.src || r.querySelector("audio[src]"))) };
  const recBtn0 = $("spgo") || $("rec"), recBtn = window.SD_NOMIC ? null : recBtn0;
  /* 25.12: запись голоса убрана (site.js, MIC): план говорения остаётся — потренироваться вслух; сделанная раньше запись не пропадает и уходит с ДЗ */
  if (window.SD_NOMIC && recBtn0) { const b0 = recBtn0.closest(".sprow") || recBtn0, X = [b0, ...(recBtn0.id === "rec" ? [$("rect")] : [$("spok"), $("spmsg"), ...QA("p.hint", exOf(recBtn0))])]; X.forEach(e => { if (e) e.classList.add("hwx-rec") });
    const sp = b0.closest(".ex,.sheet,section") || page, w = document.createTreeWalker(sp, 4); let t; while ((t = w.nextNode())) t.data = t.data.replace(/\s*(Можно прослушать запись и перезаписать|Можна прослухати запис і перезаписати|Запись уйдёт вместе с заданием|Запис піде разом із завданням)\./g, "").replace(/ · запис відповіді| · запись ответа/g, "");
    const n = document.createElement("p"); n.className = "hwx-say"; n.style.cssText = "text-align:center;margin:10px 0 0"; n.textContent = uk ? "🗣️ Потренуйся вголос — розкажеш на уроці. Записувати нічого не треба." : "🗣️ Потренируйся вслух — расскажешь на уроке. Записывать ничего не нужно."; b0.after(n) }

  let quiet = false;
  /* объяснение ошибки: в круге — помощник слева, на телефоне и на листе — строкой под пунктом (пузырь закрывал варианты);
     карточки слов 0.1–0.3 на телефоне — без пузыря (переводы всех вариантов и так видны). Перешёл дальше — прежнее объяснение закрывается само */
  const big = () => innerWidth >= 960 && innerHeight >= 600 && (quiet || document.documentElement.classList.contains("gm-ring")), esc = s => String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");
  const exClose = () => { const x = document.querySelector(".sguide .sg-bub.exp .sg-x"); if (x) x.click() };
  if (STD && window.siteExplain) { const se = window.siteExplain; window.siteExplain = (list, o) => { if (big()) { if (!quiet) se(list, o); return }
    (list || []).forEach(x => { const el = x && x.at && $(x.at); if (!el || !x.why || (el.nextElementSibling && el.nextElementSibling.classList.contains("why"))) return;
      el.insertAdjacentHTML("afterend", `<p class="why">${esc(x.why)}${x.more ? ` <a href="${esc(x.more.href)}" target="_blank" rel="noopener">${esc(x.more.label)} →</a>` : ""}</p>`) });
    const rest = (list || []).filter(x => x && x.why && !x.at && x.who !== "lyuda"); if (rest.length && !quiet) se(rest, o) } }
  if (STD) { document.addEventListener("click", e => { if (!quiet && e.target.closest && e.target.closest("#wpnext,.hwx-r,[data-wpk],[data-wp],[data-ch],.opt,[data-check],#send,.sd-gm-b,.sd-gm-ok,.sd-gm-skip,.sd-gm-prev,.sd-gm-ck")) exClose() }, true);
    document.addEventListener("keydown", e => { if ((e.key === "Enter" || /^[1-9]$/.test(e.key)) && !/INPUT|TEXTAREA/.test((document.activeElement || {}).tagName || "")) exClose() }, true) }

  /* ---------- 1. сохранить / вернуть ответы (std) ---------- */
  window.hwxQuiet = () => quiet;
  function grab() { if (!STD || quiet) return;
    stdG.forEach(id => { gapsOf(id).forEach(i => { const k = i.id; if (i.value.trim()) A.v[k] = [i.value, inpKey(i)]; else delete A.v[k] }); if (chkBtn(id).disabled) A.c[id] = 1 });
    stdO.forEach(id => QA(`#${id} .opts`).forEach((o, n) => { const B = QA(".opt", o); if (!B.length || !B[0].disabled) return; const pick = B.find(b => b.classList.contains("bad")) || B.find(b => b.classList.contains("ok")); if (pick) A.o[id + n] = [txt(pick), optKey(o)] }));
    store() }
  function back() { if (!STD) return; let n = 0; quiet = true;
    try {
      stdG.forEach(id => { let all = true, any = false; gapsOf(id).forEach(i => { const s = A.v[i.id]; if (s && s[1] === inpKey(i)) { if (!i.value) { i.value = s[0]; i.dispatchEvent(new Event("input", { bubbles: true })); n++ } any = true } else if (s) all = false });
        if (A.c[id] && any && all) { const b = chkBtn(id); for (let k = 0; k < 2 && !b.disabled; k++) b.click() } else if (A.c[id] && !all) delete A.c[id] });
      stdO.forEach(id => QA(`#${id} .opts`).forEach((o, k) => { const s = A.o[id + k]; if (!s || s[1] !== optKey(o)) return; const b = QA(".opt", o).find(x => txt(x) === s[0]); if (b && !b.disabled) { b.click(); n++ } }));
    } catch (e) { }
    setTimeout(() => { quiet = false }, 700);
    if (n) toast(L.saved) }
  let gT = 0; const later = () => { clearTimeout(gT); gT = setTimeout(grab, 150) };
  if (STD) { ["input", "click", "pointerup", "keyup"].forEach(ev => page.addEventListener(ev, later)); addEventListener("pagehide", grab, true); document.addEventListener("visibilitychange", () => { if (document.hidden) grab() }) }

  /* ---------- запись голоса: IndexedDB (в облако не идёт) ---------- */
  const DB = () => new Promise((ok, no) => { const r = indexedDB.open("sd_hw", 1); r.onupgradeneeded = () => r.result.createObjectStore("rec"); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error) });
  const db = (m, f) => DB().then(d => new Promise((ok, no) => { const t = d.transaction("rec", m), q = f(t.objectStore("rec")); t.oncomplete = () => { d.close(); ok(q && q.result) }; t.onerror = () => { d.close(); no(t.error) } }));
  let old = null, fresh = false;
  const au = () => $("spa") || ($("recout") && ($("recout").matches("audio") ? $("recout") : $("recout").querySelector("audio")));
  const keepRec = () => { const a = au(); if (!a || !/^blob:/.test(a.src) || a._hwx === a.src) return; a._hwx = a.src; fresh = true; old = null; setTimeout(() => document.dispatchEvent(new Event("hwx:change")), 60);
    fetch(a.src).then(r => r.blob()).then(b => { const s = Math.round(+(txt($("spst") || $("rect")).match(/(\d+):(\d+)/) || []).slice(1).reduce((x, y, i) => x + (i ? +y : +y * 60), 0)) || 0; return db("readwrite", o => o.put({ b, s, at: Date.now() }, ID)) }).catch(() => { }) };
  { const box = $("spa") ? $("spa").parentElement : $("recout") && $("recout").parentElement; if (box) new MutationObserver(keepRec).observe(box, { subtree: true, childList: true, attributes: true, attributeFilter: ["src", "hidden"] }) }
  const recBack = () => window.indexedDB && recBtn0 ? db("readonly", o => o.get(ID)).then(r => { if (!r || !r.b || fresh || Date.now() - r.at > 30 * 864e5) return; old = r;
    const a = $("spa"); if (a) { a._hwx = a.src = URL.createObjectURL(r.b); a.hidden = false; const m = $("spmsg"); if (m) m.textContent = "✓ " + L.recSaved }
    else { const ro = $("recout"); if (ro && !ro.querySelector("audio")) { const e = document.createElement("audio"); e.controls = true; e._hwx = e.src = URL.createObjectURL(r.b); if (ro.matches("audio")) { ro._hwx = ro.src = e.src; ro.hidden = false } else { ro.hidden = false; ro.classList.remove("hidden"); ro.appendChild(e) } } }
    document.dispatchEvent(new Event("hwx:change")) }).catch(() => { }) : Promise.resolve();
  const b64 = b => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(String(r.result).split(",")[1]); r.onerror = no; r.readAsDataURL(b) });
  /* итог по пунктам: только строки «✓ / ✗ / —» и счёт разделов, без писем (<<< … >>>); до 3 попыток на тест, до 60 тестов */
  function keepRes(p) { const r = []; let skip = false; for (const s of String(p.report).split("\n")) { if (s.startsWith("<<<")) skip = true; if (!skip && s.length < 260 && (/^\s*(\d+\.\s*)?[✓✗✎—]/.test(s) || /^\[[^\]]+\]\s*\d+\s*\/\s*\d+/.test(s) || /^[^.!?]{2,60}: \d+\s*\/\s*\d+/.test(s))) r.push(s.trim().slice(0, 160)); if (s.startsWith(">>>")) skip = false }
    let M = {}; try { M = JSON.parse(localStorage.getItem("sd_hwr") || "{}") || {} } catch (e) { } const A = window.siteAcc, a = A && A.get && A.get(), n = a && A.nick ? A.nick() || "" : "";
    if (n && M._n && M._n !== n) M = {}; const put = () => { (M[ID] = M[ID] || []).push({ at: Date.now(), min: p.min || 0, r: r.slice(0, 160) }); M[ID] = M[ID].slice(-3); const K = Object.keys(M).filter(k => k !== "_n").sort((x, y) => M[x][M[x].length - 1].at - M[y][M[y].length - 1].at); K.slice(0, Math.max(0, K.length - 60)).forEach(k => delete M[k]); if (n) M._n = n; try { localStorage.setItem("sd_hwr", JSON.stringify(M)) } catch (e) { } };
    if (!a) return put(); A.data(["lx_sd_hwr"]).then(d => { if (!d) return put(); let c = null; try { c = JSON.parse(d.lx_sd_hwr || "null") } catch (e) { } for (const k in c || {}) if (k !== "_n") M[k] = [...new Map((c[k] || []).concat(M[k] || []).map(x => [x.at, x])).values()].sort((x, y) => x.at - y.at); put(); const o = Object.assign({}, M); delete o._n; A.put("lx_sd_hwr", o) }).catch(put) }
  const of = window.fetch; window.fetch = async function (u, o) {
    try { if (o && typeof o.body === "string" && o.body.includes('"sid"') && o.body.includes('"token"')) { const p = JSON.parse(o.body);
      if (!p.audio && old && !fresh) { const t = (old.b.type.match(/(webm|ogg|mp4)/) || ["", "webm"])[1]; p.audio = await b64(old.b); p.audioMime = old.b.type || "audio/webm"; p.audioName = String(p.mdName || ID).replace(/\.md$/, "") + "." + (t === "mp4" ? "m4a" : t); p.audioSec = old.s;
        const nt = "\n\n🎤 " + (uk ? "Запис у вкладенні" : "Запись во вложении") + (old.s ? ` (${Math.floor(old.s / 60)}:${String(old.s % 60).padStart(2, "0")})` : ""); p.report = String(p.report || "") + nt; o = Object.assign({}, o, { body: JSON.stringify(p) }) }
      if (p.report && !/\nID: /.test(p.report)) { try { keepRes(p) } catch (e) { } try { const m = window.SdBrain && window.SdBrain.onHw(p, ID); if (m) p.report += m } catch (e) { } p.report += "\nID: " + ID; o = Object.assign({}, o, { body: JSON.stringify(p) }) } } } catch (e) { }
    return of.call(this, u, o) };

  /* ---------- что осталось ---------- */
  function parts() {
    const P = [], add = (el, need, have, say) => { if (el && need) P.push({ el, need, have, say: need > have ? say(need - have) : "" }) };
    if (STD) {
      const st = QA("#wpm .wpb"); if (st.length) add($("wpm"), st.length, st.filter(b => b.classList.contains("done")).length, L.steps);
      stdG.forEach(id => { const G = gapsOf(id); add($(id), G.length, chkBtn(id).disabled ? G.length : G.filter(i => i.value.trim()).length, L.empty) });
      stdO.forEach(id => { const O = QA(`#${id} .opts`); add($(id), O.length, O.filter(o => o.querySelector(".opt:disabled")).length, L.noans) });
    } else {
      const by = new Map(), put = (el, k, ok) => { const ex = secOf(el) || page; if (!by.has(ex)) by.set(ex, { el, m: new Map() }); const m = by.get(ex).m; m.set(k, m.get(k) || ok) };
      QA(".ch[data-q]", page).forEach(d => put(d, d.dataset.q, !!d.querySelector("button.on"))); QA(".opts button[data-q]", page).forEach(b => put(b, b.dataset.q, b.classList.contains("on")));
      QA("input.lt,input.in,select.in,textarea.ta", page).forEach(i => put(i, i.dataset.q || i.id, !!i.value.trim()));
      by.forEach(x => add(x.el, x.m.size, [...x.m.values()].filter(Boolean).length, L.noans)) }
    QA("textarea", page).forEach(t => { if (t.readOnly || t.classList.contains("out") || !t.matches(".txt,.wtx,.ans,#brief")) return; add(t, 1, wc(t.value) >= 3 ? 1 : 0, () => L.notext) });
    if (recBtn) add(recBtn, 1, recHas() ? 1 : 0, () => L.norec);
    return P }
  const done = P => P.need <= P.have;
  function prog(ex, els) {                        // для play.js: сделано / нужно в одной карточке; null — считать, как раньше
    if (!ex) return null; if (ex.contains(send)) return { have: send.disabled && /✓/.test(txt($("msg")) + txt(send)) ? 1 : 0, need: 1 };
    const all = (els || [ex]).filter(Boolean), inside = e => all.some(x => x.contains(e)), w = ex.querySelector("#who"); if (w && !all.some(x => x.querySelector(".opts,.ch"))) return { have: w.value.trim() ? 1 : 0, need: 1 };
    const P = parts().filter(p => inside(p.el)); if (!P.length) return null; const id = stdG.find(i => ex.contains($(i)));
    return { have: P.reduce((a, p) => a + p.have, 0) + (w && w.value.trim() ? 1 : 0) + (id && chkBtn(id).disabled ? 1 : 0), need: P.reduce((a, p) => a + p.need, 0) + (w ? 1 : 0) + (id ? 1 : 0) } }
  /* всё вписано, но «Проверить» не нажато — «Дальше» сначала проверяет (true — остаёмся на карточке) */
  function tryCheck(ex) { const id = stdG.find(i => ex && ex.contains($(i))); if (!id) return false; const b = chkBtn(id); if (b.disabled || gapsOf(id).some(i => !i.value.trim())) return false; b.click(); return true }

  /* ---------- перейти к месту (круг, карточки, лист) ---------- */
  function jump(el) { const g = window.__gm, t = el.closest("p,li,.opts,.it") || el; let w = 0;
    if (g && g.groups && g.go) { const i = g.groups.findIndex(x => x && (x.els || [x.el]).some(e => e.contains(el))); if (i >= 0) { g.go(i); w = 750;
      setTimeout(() => { const G = g.groups[i]; if (G && G.cks && g.ck) { const k = G.cks.findIndex(ch => ch.some(u => (Array.isArray(u) ? u : [u]).some(z => z && z.contains && (z.contains(el) || z === t || el.contains(z))))); if (k > 0 || G.ck > 0) g.ck(Math.max(0, k)) } }, w); w += 500 } }
    setTimeout(() => { try { el.scrollIntoView({ block: "center" }) } catch (e) { } if (el.matches("input,textarea,button") && !el.disabled) el.focus({ preventScroll: true }) }, w) }
  function firstOpen(p) { const id = p.el.id; if (stdG.includes(id)) return gapsOf(id).find(i => !i.value.trim()) || p.el; if (stdO.includes(id)) { const o = QA(`#${id} .opts`).find(o => !o.querySelector(".opt:disabled")); return o ? o.querySelector(".opt") : p.el }
    if (!STD && !p.el.matches(".wtx,.ans,#brief") && p.el !== recBtn0) { const sc = secOf(p.el), IN = x => secOf(x) === sc, on = {}; QA(".opts button.on[data-q]", page).forEach(b => on[b.dataset.q] = 1);
      const c = [...QA(".ch[data-q]", page).filter(x => IN(x) && !x.querySelector(".on")).map(x => x.querySelector("button")), ...QA(".opts button[data-q]", page).filter(b => IN(b) && !on[b.dataset.q]), ...QA("input.lt,input.in,select.in,textarea.ta", page).filter(x => IN(x) && !x.value.trim())].filter(Boolean).sort((a, b) => a.compareDocumentPosition(b) & 4 ? -1 : 1); if (c[0]) return c[0] } return p.el }
  function toast(s) { const t = document.createElement("div"); t.className = "hwx-t"; t.setAttribute("role", "status"); t.textContent = s; document.body.appendChild(t); setTimeout(() => t.remove(), 3200) }

  /* длинное задание письма и говорения: в круге видна ситуация, советы («перед отправкой прочитай…») — под ℹ️; на листе — всё, как было */
  if (STD) QA(".ex", page).forEach(ex => { if (!ex.querySelector("textarea:not(.out),#spgo")) return; const t = ex.querySelector(".task"), n = t && t.lastChild; if (!n || n.nodeType !== 3) return;
    const i = n.data.search(/(Перед отправкой прочитай|Перед надсиланням прочитай|Перед відправкою прочитай|В конце проверь|Наприкінці перевір|У кінці перевір|Текст не исправляется|Текст не виправляється|Говори вслух|Говори вголос)/); if (i < 20) return;
    const s = document.createElement("span"); s.className = "hwx-more"; s.textContent = n.data.slice(i); n.data = n.data.slice(0, i); n.after(s) });
  if ($("wps")) new MutationObserver(() => { const w = $("wpsent"); if (w && w.scrollHeight > w.clientHeight) w.scrollTop = w.scrollHeight }).observe($("wps"), { childList: true, subtree: true });      // «Опиши картинку»: новое предложение видно сразу
  if ($("spok") && window.indexedDB) $("spok").textContent = L.recOk;      // раньше: «не сохраняется, если закрыть страницу»
  if ($("spgo")) QA("p.hint", exOf($("spgo"))).forEach(p => { if (!p.id) p.classList.add("hwx-lst") });      // «если запись не работает…» — на листе; в круге была пустая вторая страница

  /* ---------- 2. «Проверить» с пустыми пропусками ---------- */
  document.addEventListener("click", e => {
    const b = e.target.closest && e.target.closest("[data-check]"); if (!b || b.disabled || quiet || b._go || !STD) return; const id = b.dataset.check, E = gapsOf(id).filter(i => !i.value.trim());
    const n0 = b.parentElement.querySelector(".hwx-n"); if (n0) n0.remove(); if (!E.length) return;
    e.stopImmediatePropagation(); e.preventDefault();
    const n = document.createElement("span"); n.className = "hwx-n"; n.innerHTML = `<span></span><button type="button"></button>`; n.firstChild.textContent = L.chk(E.length); n.lastChild.textContent = L.chkGo; b.after(n);
    n.lastChild.onclick = ev => { ev.stopPropagation(); n.remove(); force(id) }; E.forEach(i => { i.classList.add("hwx-e"); i.addEventListener("input", () => { i.classList.remove("hwx-e"); if (n.isConnected) { const k = gapsOf(id).filter(x => !x.value.trim()).length; k ? n.firstChild.textContent = L.chk(k) : n.remove() } }, { once: true }) }); jump(E[0]) }, true);
  function force(id) { const b = chkBtn(id); b._go = 1; for (let k = 0; k < 2 && !b.disabled; k++) b.click(); b._go = 0; gapsOf(id).forEach(i => i.classList.remove("hwx-e")); later() }

  /* ---------- 3. перед отправкой ---------- */
  let go = false; const when = t => { const d = new Date(t), p = n => String(n).padStart(2, "0"); return `${p(d.getDate())}.${p(d.getMonth() + 1)} ${p(d.getHours())}:${p(d.getMinutes())}` };
  send.addEventListener("click", () => { }, false);
  document.addEventListener("click", e => {
    if (!(e.target.closest && e.target.closest("#" + send.id)) || send.disabled || go) return; const w = $("who"); if (w && !w.value.trim()) { if (window.__gm) jump(w); return }
    if (STD) stdG.forEach(id => { if (!chkBtn(id).disabled && gapsOf(id).every(i => i.value.trim())) force(id) });
    const P = parts().filter(p => !done(p)); if (!P.length && !A.sent) return;
    e.stopImmediatePropagation(); e.preventDefault(); ask(P) }, true);
  function ask(P) {
    const eb = document.querySelector(".sd-gm-end .sd-gm-eb"); if (eb) eb.click(); QA(".hwx-d").forEach(x => x.remove());
    const d = document.createElement("div"); d.className = "hwx-d"; d.innerHTML = `<div class="hwx-c" role="dialog" aria-modal="true"><h3></h3><p></p><div class="l"></div><div class="hwx-b"></div></div>`;
    const q = s => d.querySelector(s); q("h3").textContent = P.length ? L.left : L.again(when(A.sent)).split(". ")[0]; q("p").textContent = P.length ? (A.sent ? L.sentAt(when(A.sent)) + " · " : "") + L.leftP : L.again(when(A.sent)).split(". ")[1] || "";
    P.forEach(p => { const b = document.createElement("button"); b.type = "button"; b.className = "hwx-r"; b.innerHTML = "<span></span><small></small>"; b.firstChild.textContent = title(p.el) || L.ans; b.lastChild.textContent = p.say; b.onclick = () => { d.remove(); jump(firstOpen(p)) }; q(".l").appendChild(b) });
    const mk = (t, c, f) => { const b = document.createElement("button"); b.type = "button"; b.className = c; b.textContent = t; b.onclick = f; q(".hwx-b").appendChild(b); return b };
    const m = mk(P.length ? L.back : L.close, "m", () => { d.remove(); if (P.length) jump(firstOpen(P[0])) });
    mk(L.anyway, "", () => { d.remove(); if (STD) stdG.forEach(id => { if (!chkBtn(id).disabled && gapsOf(id).some(i => i.value.trim())) force(id) }); if (window.__gm) jump(send); go = true; setTimeout(() => { send.click(); go = false }, window.__gm ? 900 : 60) });
    d.addEventListener("click", e => { if (e.target === d) d.remove() }); d.addEventListener("keydown", e => { if (e.key === "Escape") d.remove() }); document.body.appendChild(d); m.focus() }
  const msgEl = $("msg") || $("a2-msg") || $("ep-msg");
  if (msgEl) new MutationObserver(() => { if (send.disabled && /✓/.test(txt(msgEl)) && !A._s) { A._s = 1; A.sent = Date.now(); const { _s, ...B } = A; try { localStorage.setItem(KEY, JSON.stringify(B)) } catch (e) { } document.dispatchEvent(new Event("hwx:change")) } }).observe(msgEl, { childList: true, characterData: true, subtree: true });
  if (A.sent && msgEl && !txt(msgEl)) msgEl.textContent = L.sentAt(when(A.sent));

  /* ---------- 4. ä ö ü ß ----------
     30.12, решение преподавателя: «по умолчанию не показывать, отдельной кнопкой за текстом, чтобы не закрывали буквы».
     Буквы закрыты, пока ученик не нажмёт кнопку, и никогда не лежат поверх текста: в круге кнопка и буквы стоят на ободке справа, без круга — своей строкой между строками текста. */
  if (!/^(en|be)\d/i.test(ID) && !/"speech":\s*"en/.test([...document.scripts].map(s => s.textContent.slice(0, 9000)).join(" "))) {
    const LB = "ä ö ü ß", mk = () => { const b = document.createElement("button"); b.type = "button"; b.tabIndex = -1; b.className = "hwx-uk"; b.setAttribute("aria-label", LB); b.setAttribute("aria-expanded", "false"); b.title = LB; return b };
    const bar = document.createElement("div"); bar.className = "hwx-um"; bar.hidden = true; bar.setAttribute("role", "toolbar"); bar.setAttribute("aria-label", LB); bar.innerHTML = ["ä", "ö", "ü", "ß"].map(c => `<button type="button" tabindex="-1">${c}</button>`).join("") + `<button type="button" tabindex="-1" data-up aria-label="Ä Ö Ü">⇧</button>`;
    const rim = mk(); rim.classList.add("rim"); rim.textContent = "ä"; rim.hidden = true; document.body.append(rim, bar);
    let f = null, up = false, open = false; const paint = () => QA("button:not([data-up])", bar).forEach(b => { const c = b.textContent.toLowerCase(); b.textContent = up && c !== "ß" ? c.toUpperCase() : c });
    const ok = e => e && e.matches && !e.readOnly && !e.disabled && e.id !== "who" && !e.closest("#v1") && page.contains(e) && (e.matches("textarea:not(.out)") || e.matches("input") && /^(text|search|)$/.test(e.type) && !e.matches(".lt"));
    const seen = e => !!e && e.isConnected && e.getClientRects().length > 0, fields = r => QA("input,textarea", r || page).filter(ok), ring = () => { const r = window.sdRing; return r && r.on && r.R > 100 ? r : null };
    const wipe = e => { ["left", "top"].forEach(p => e.style.removeProperty(p)) };
    /* круг: дуга ободка справа, между компасом и верхними кнопками; радиус — как у самих кнопок ободка */
    const onRim = r => { QA(".hwx-ur").forEach(x => { if (x.contains(bar)) document.body.appendChild(bar); x.remove() }); if (bar.parentNode !== document.body) document.body.appendChild(bar);
      const has = fields(r.card || page).some(seen); rim.hidden = !has; bar.hidden = !has || !open; bar.classList.add("rim"); if (!has) return;
      const s = [".sd-gm-cmp", ".sd-gm-ok", ".sd-gm-b", ".sd-gm-prev"].map(q => QA(q).find(seen)).find(Boolean), q = s && s.getBoundingClientRect(), R = q ? Math.hypot(q.x + q.width / 2 - r.cx, q.y + q.height / 2 - r.cy) : r.R + 30, st = 46 / R;
      const put = (e, k) => { const t = .19 - st * k; e.style.left = r.cx + R * Math.cos(t) + "px"; e.style.top = r.cy + R * Math.sin(t) + "px" }; put(rim, 0); QA("button", bar).forEach((e, i, a) => put(e, a.length - i)) };
    /* без круга: у текста — строка под окном, у пропусков — под заданием; открытые буквы — строкой под тем предложением, где стоит курсор */
    const rowFor = e => { if (e.matches("textarea")) return e.nextElementSibling && e.nextElementSibling.matches(".hwx-ur") ? e.nextElementSibling : null; const x = e.closest(".ex") || page; return QA(".hwx-ur.q", x).find(y => (y.closest(".ex") || page) === x) || null };
    const line = e => { const t = e.closest("table"); if (t) return t; let h = e.closest("p,li,.q"); if (!h) { h = e; while (h.parentElement && h.parentElement !== page && !h.parentElement.matches(".it,.ex") && /^(inline|contents)/.test(getComputedStyle(h).display)) h = h.parentElement } return h };
    const inFlow = () => { rim.hidden = true; bar.classList.remove("rim"); QA("button", bar).forEach(wipe);
      fields().forEach(e => { if (rowFor(e)) return; const w = document.createElement("div"); w.className = "hwx-ur"; const b = mk(); b.textContent = LB; w.appendChild(b); if (e.matches("textarea")) { e.after(w); return } w.classList.add("q"); line(e).before(w) });
      bar.hidden = !open || !f || !seen(f); if (bar.hidden) { if (bar.parentNode !== document.body) document.body.appendChild(bar) } else if (f.matches("textarea")) { const w = rowFor(f); if (w && bar.parentNode !== w) w.appendChild(bar) } else { const h = line(f); if (h.nextElementSibling !== bar) h.after(bar) } };
    const place = () => { const r = ring(); if (r) onRim(r); else inFlow(); const cur = r ? rim : open && f && seen(f) && (rowFor(f) || {}).firstElementChild; QA(".hwx-uk").forEach(b => { const on = open && b === cur; b.classList.toggle("on", on); b.setAttribute("aria-expanded", String(on)) }) };
    document.addEventListener("focusin", e => { if (!ok(e.target)) return; f = e.target; up = f.matches("textarea") && /(^|[.!?\n]\s*)$/.test(f.value.slice(0, f.selectionStart || 0)); paint(); setTimeout(place, 30) });
    ["pointerdown", "mousedown"].forEach(n => document.addEventListener(n, e => { if (e.target.closest && e.target.closest(".hwx-uk,.hwx-um")) e.preventDefault() }));
    document.addEventListener("click", e => { const k = e.target.closest && e.target.closest(".hwx-uk"); if (k) { open = !k.classList.contains("on"); const w = k.closest(".hwx-ur"), r = ring(), own = w && !w.matches(".q") ? [w.previousElementSibling] : fields(w ? w.closest(".ex") || page : r && r.card || page).filter(seen); if (open && !own.includes(f)) f = own.find(x => !x.value.trim()) || own[0] || null; place(); if (f && open) f.focus({ preventScroll: true }); return }
      const b = e.target.closest && e.target.closest(".hwx-um button"); if (!b || !f || !seen(f)) return; if (b.dataset.up !== undefined) { up = !up; paint(); return } const s = f.selectionStart, t = f.selectionEnd; f.setRangeText(b.textContent, s, t, "end"); f.dispatchEvent(new Event("input", { bubbles: true })); if (up) { up = false; paint() } f.focus({ preventScroll: true }) });
    let pt = 0; const soon = () => { clearTimeout(pt); pt = setTimeout(place, 70) }; page.addEventListener("click", soon); addEventListener("resize", soon); document.addEventListener("gm:ring", soon); addEventListener("load", soon); setTimeout(place, 900) }

  window.hwx = { v: 1, prog, tryCheck, parts, jump, grab, ID };
  back(); recBack();
})();
