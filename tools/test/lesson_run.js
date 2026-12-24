/* Прогон урока в оболочке (18.12, tools/test/lesson_run.py): решает каждое упражнение части ответом из ключа — так, как это сделал бы ученик
   (слово из рамки → пропуск, ответ в пропуск, кирпичики по порядку, выбор варианта) — и смотрит, засчитывает ли оболочка (play.js: window.__gm.t).
   Вызывается из Playwright: await page.evaluate(LESSON_RUN_JS + "; return lrGroup(i)") → { num, res: [{lv, it, msg}], done, skip }.
   lv: "err" — ученик ответит верно, а оболочка не засчитает (или ответить нельзя); "warn" — подозрительно; "info" — что не проверено. */
async function lrGroup(gi) {
  const GM = window.__gm, T = GM && GM.t, g = GM && GM.groups[gi]; const out = []; const R = (lv, it, msg) => out.push({ lv, it, msg });
  if (!g || !T) return { num: g ? g.num : "?", res: [{ lv: "err", it: "", msg: "оболочка не дала функций проверки (play.js без __gm.t)" }] };
  const E = window.siteLX && window.siteLX.ex(g.num);
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const txt = e => (e ? e.textContent || "" : "").replace(/\s+/g, " ").trim();
  const norm = s => String(s || "").toLowerCase().normalize("NFC").replace(/ß/g, "ss").replace(/[«»"„“”'’`´]/g, "").replace(/[.,!?;:…]+/g, " ").replace(/\s+/g, " ").trim();
  const vis = e => !!(e && e.getClientRects().length && getComputedStyle(e).visibility !== "hidden");
  const itemNo = el => { const p = el.closest("p,li"); const n = p && p.querySelector(".n"); return n ? txt(n).replace(/\.$/, "") : "" };
  GM.go(gi); await sleep(900);
  if (!E) { if (g.el.querySelector(".gap,.ia-build,.ia-slot")) R("warn", "", "в ключе урока нет этого упражнения — онлайн-проверки не будет"); return { num: g.num, res: out, skip: 1 } }
  if (E.m === "open" || E.m === "text") return { num: g.num, res: out, skip: 1 };       // «связный текст» — один образец на весь текст
  const nck = g.cks ? g.cks.length : 1, done = new Set(); let tried = 0;
  const bankChips = () => { const b = g.el.querySelector(".box.ia-bank") || document.querySelector(".sd-fx .ia-bank, .sd-fx-bank .ia-bank, .sd-fx-bank");
    return b ? [...b.querySelectorAll(".ia-chip")] : [] };
  const hasBank = bankChips().length > 0, allBank = bankChips().map(c => txt(c));
  const allGaps = [...g.el.querySelectorAll(".gap.ia-w")];
  for (let k = 0; k < nck; k++) {
    if (k) { GM.ck(k); await sleep(650) }
    // ---- пропуски ----
    for (const gap of allGaps) {
      const gid = allGaps.indexOf(gap); if (done.has("g" + gid) || !vis(gap)) continue; done.add("g" + gid); tried++;
      const it = itemNo(gap) || "пропуск " + (gid + 1), ent = T.keyEntry(g, gap);
      if (!ent) { R("warn", it, "у пропуска нет строки ключа — проверки не будет (число пропусков ≠ числу ответов?)"); continue }
      const key = String(ent.a || "").split(/\s+\/\s+/)[0].trim(); if (!key || /…|\.\.\./.test(key)) continue;
      const alts = [ent.a].concat(ent.alt || []).map(String);
      const c = T.gapCtx(gap), short = norm(key).split(" ").length <= 3;
      const dupe = k_ => { const A = norm(k_).split(" "), nr = c ? [...c.near] : [], gone = A.filter(x => nr.includes(x));
        if (!gone.length || gone.length === A.length) return false;
        const cue = /→|=>|->/.test(txt(gap.closest("p,li")));          // «du / Milch → ___» — слова-подсказки и должны быть в ответе
        const ctx = ((cue ? "" : c.pre.slice(-3).join(" ")) + " | " + c.post.slice(0, 3).join(" ")).replace(/[^a-zäöüß| ]/g, "");
        return gone.length >= 2 && ctx.includes(gone.join(" ")) };      // «sich gut» + «sich gut verstehen»: повтор фразы из 2+ слов прямо у пропуска
      if (short) alts.slice(1).forEach(a => { const tr = T.ctxTrim(a, c); if (dupe(a) && norm(tr) !== norm(key)) R("warn", it, `вариант ключа «${a}» повторяет слова, которые уже стоят в предложении рядом с пропуском`) });
      if (short && dupe(key)) R("err", it, `ответ «${key}» повторяет слова, которые уже стоят в предложении рядом с пропуском — в предложении будет дважды`);
      if (hasBank) {
        const chips = bankChips().filter(ch => !ch.classList.contains("ia-used"));
        const ch = chips.find(x => norm(txt(x)) === norm(key)) || chips.find(x => alts.some(a => T.sameWord(txt(x), a, c)));
        if (!ch) { R("err", it, `в рамке нет слова, из которого получается ответ «${key}» (рамка: ${allBank.join(" · ")})`); continue }
        ch.click(); await sleep(60); gap.click(); let st = "";
        for (let w = 0; w < 24; w++) { await sleep(150); st = T.fxState(g, gap); if (st === "ok" && !gap._fx) break }      // слово летит, потом «перепечатывается» в форму
        const now = txt(gap);
        await sleep(1100);                                              // 22.12: слой страницы дорисовывал в пропуске метку «1.2» (общий класс fx-k) — появлялась через ~1 с
        const extra = [...gap.querySelectorAll("*")].map(x => getComputedStyle(x, "::after").content).find(x => /^"[^"]*[\p{L}\d]/u.test(x || ""));
        if (extra) R("warn", it, `в пропуске после слова видна лишняя метка ${extra} — класс слоя страницы совпал с классом оболочки (play.js)`);
        if (st !== "ok") R("err", it, `слово рамки «${txt(ch)}» встаёт как «${now}», а ответ «${key}» — оболочка не засчитает (${st || "пусто"})`);
      } else {
        gap.focus(); gap.textContent = key; gap.dispatchEvent(new Event("input", { bubbles: true })); gap.blur(); await sleep(250);
        const st = T.fxState(g, gap);
        if (st !== "ok" && st !== "fill") R("err", it, `ответ из ключа «${key}» не засчитан (${st || "пусто"})`);
        for (const a of alts.slice(1)) { if (!a || /…|\.\.\./.test(a)) continue;
          gap.focus(); gap.textContent = a; gap.dispatchEvent(new Event("input", { bubbles: true })); gap.blur(); await sleep(150);
          const s2 = T.fxState(g, gap); if (s2 !== "ok" && s2 !== "fill") R("warn", it, `вариант из ключа «${a}» не засчитан (${s2 || "пусто"})`) }
        gap.focus(); gap.textContent = key; gap.dispatchEvent(new Event("input", { bubbles: true })); gap.blur(); await sleep(100);
      }
    }
    // ---- кирпичики: собрать предложение ----
    for (const b of [...g.el.querySelectorAll(".ia-build")]) {
      const id = "b" + [...g.el.querySelectorAll(".ia-build")].indexOf(b); if (done.has(id) || !vis(b)) continue; done.add(id); tried++;
      const it = b.closest("p,li") || b.parentNode, no = itemNo(b) || id; let K = T.itemKey(g, it); const po = [...it.querySelectorAll(".ia-pick .ia-opt")].map(txt);
      if (K && po.length) K = K.flatMap(k => k.split(/\s+\/\s+/)).flatMap(k => po.filter(o => k.trim().toLowerCase().startsWith(o.toLowerCase() + " ")).map(o => k.trim().slice(o.length + 1)));     // 23.12: вопросительное слово — кнопками, остальное — кирпичиками
      if (!K || !K.length) { R("warn", no, "у пункта «собери» нет ответа в ключе"); continue }
      const X = s_ => T.enX ? T.enX(s_) : s_;            // английские сокращения: don't = do not
      const parts0 = [...it.querySelectorAll(".ia-parts .ia-chip:not(.ia-used)")], P0 = parts0.map(x => norm(X(txt(x))).split(" ").filter(Boolean));
      const parts = parts0.filter((x, j) => P0[j].length), P = P0.filter(x => x.length), punct = parts0.filter((x, j) => !P0[j].length);   // знак («?») — последним
      const tokAll = P.flat();
      let order = null, used = null;
      for (const key of K) { const W = norm(X(key)).split(" ").filter(Boolean); if (W.length !== tokAll.length) continue;
        const use = P.map(() => false), seq = [];
        const dfs = pos => { if (pos === W.length) return use.every(Boolean);
          for (let j = 0; j < P.length; j++) { if (use[j]) continue; const p = P[j];
            if (p.every((t, q) => W[pos + q] === t)) { use[j] = true; seq.push(j); if (dfs(pos + p.length)) return true; use[j] = false; seq.pop() } } return false };
        if (dfs(0) && use.every(Boolean)) { order = seq.slice(); used = key; break } }
      if (!order) {
        const W = norm(X(K[0])).split(" ").filter(Boolean), cnt = a => a.reduce((m, x) => (m[x] = (m[x] || 0) + 1, m), {}), A = cnt(tokAll), B = cnt(W);
        const extra = Object.keys(A).filter(x => A[x] > (B[x] || 0)), miss = Object.keys(B).filter(x => B[x] > (A[x] || 0));
        R("err", no, `из кирпичиков нельзя собрать ответ «${K[0]}»` + (extra.length ? ` · лишнее: ${extra.join(", ")}` : "") + (miss.length ? ` · не хватает: ${miss.join(", ")}` : "") + ` (кирпичики: ${parts0.map(txt).join(" | ")})`);
        continue }
      for (const ch of order.map(j => parts[j]).concat(punct)) { const fresh = [...it.querySelectorAll(".ia-parts .ia-chip:not(.ia-used)")].find(x => x.dataset.k === ch.dataset.k) || ch; fresh.click(); await sleep(40) }
      let st = ""; for (let w = 0; w < 25; w++) { await sleep(150); st = T.bkState(g, it, b); if (st !== "chk" && st !== "part") break }
      if (st !== "ok") R("err", no, `собрано ровно как в ключе («${used}»), а оболочка ставит «${st || "пусто"}»`);
    }
    // ---- выбор варианта (слоты) ----
    for (const it of [...g.el.querySelectorAll("p,li")].filter(p => p.querySelector(".ia-slot"))) {
      const id = "s" + [...g.el.querySelectorAll("p,li")].indexOf(it); if (done.has(id) || !vis(it)) continue; done.add(id); tried++;
      const K = T.itemKey(g, it), no = itemNo(it) || id; if (!K) { R("warn", no, "у пункта с выбором нет ответа в ключе"); continue }
      const slotK = k => { const m = String(k).trim().match(/^([①-⑳❶-❿])(?:\s|$)/); return m ? m[1] : String(k).trim() };
      const sl = [...it.querySelectorAll(".ia-slot")], hit = sl.find(s => K.some(k => norm(k) === norm(s.dataset.lab || txt(s)) || slotK(k) === (s.dataset.lab || txt(s)).trim()));
      if (!hit) { R("err", no, `среди вариантов нет ответа ключа «${K[0]}» (варианты: ${sl.map(s => s.dataset.lab || txt(s)).join(" | ")})`); continue }
      hit.click(); await sleep(250); const st = T.fxItem(g, it); if (st !== "ok" && st !== "seen") R("err", no, `выбран ответ ключа «${K[0]}», а оболочка ставит «${st || "пусто"}»`);
    }
  }
  // ---- 🎧 лото по записям (24.12): шаги есть, только если ключ — дословно тексты клеток; верная клетка засчитывается ----
  if (g.el.querySelector("table.loto") && g.el.querySelector(".it>p .au-b") && T.ltPlan) { const L = T.ltPlan(g);
    if (!L) R("warn", "", "лото по записям: ключ не совпал с текстами клеток (или нет лишних клеток) — упражнение будет одним листом, а не по одной записи");
    else if (g.cks) for (let k = 0; k < L.U.length; k++) { GM.ck(k); await sleep(500); const td = T.ltPlan(g).cells[L.ans[k]]; if (!td.classList.contains("ia-on")) td.click(); await sleep(400);
      const st = T.fxItem(g, T.ltPlan(g).U[k]); if (st !== "ok") R("err", String(k + 1), `клетка из ключа «${txt(td)}» не засчитана (${st || "пусто"})`) } }
  // ---- рамка: лишние слова ----
  if (hasBank) {
    const left = bankChips().filter(c => !c.classList.contains("ia-used")).map(txt), task = txt(g.el.querySelector(".task"));
    const NUM = { "одно": 1, "одне": 1, "один": 1, "one": 1, "два": 2, "две": 2, "дві": 2, "two": 2, "три": 3, "three": 3, "четыре": 4, "чотири": 4, "four": 4 };
    const m = task.toLowerCase().match(/(\d|одно|одне|один|one|два|две|дві|two|три|three|четыре|чотири|four)\s+(?:слов\S*|word\S*|лишн\S*|зайв\S*|extra)/);
    const said = m ? (NUM[m[1]] || +m[1]) : null;
    if (said != null && left.length !== said && tried) R("warn", "рамка", `в задании «лишних: ${said}», а после верных ответов в рамке осталось ${left.length}: ${left.join(" · ") || "—"}`);
    if (said == null && left.length && tried && !/(лишн|зайв|extra|not need|не нуж|не потр)/i.test(task)) R("warn", "рамка", `после верных ответов в рамке остались слова: ${left.join(" · ")}, а в задании о лишних словах не сказано`);
  }
  // ---- выбор (23.12): понимает ли сайт ключ пункта — иначе верный вариант не загорится зелёным ----
  if (E.m !== "open") g.el.querySelectorAll(".it>p").forEach(p => { const pk = p.querySelectorAll(".ia-pick"); if (pk.length !== 1 || !p.querySelector(".n") || p.classList.contains("sd-pk")) return;
    const O = [...pk[0].querySelectorAll(".ia-opt")].map(txt), abc = O.every(o => /^[a-h][.)]\s/i.test(o)); if (O.every(o => /^\d$/.test(o)) || !(abc || /^[12]\./.test(g.num))) return;
    R(abc ? "err" : "warn", itemNo(p), `выбор: по ключу не понять, какой вариант верный (${O.length} вар.) — зелёного / красного не будет`) });
  // ---- пары (23.12): ответ не стоит прямо напротив своего начала; левые части не длиннее ≈ 45 знаков (иначе в видеоуроке по 2 пары на странице) ----
  const MT = g.el.querySelector(".match");
  if (MT && MT.querySelector(":scope>.cb,:scope>.cb1")) {
    const all = E.a.map(x => String(x.a || "")).join(", ").toLowerCase(), key = {}; for (const m of all.matchAll(/(?:^|[\s,;])(\d{1,2})\s*[-–—:.)]?\s*([a-z])(?![a-zа-яäöüß])/g)) key[m[1]] = key[m[1]] || m[2];
    if (Object.keys(key).length < 2) E.a.forEach((x, i) => { const m = String(x.a || "").trim().toLowerCase().match(/^([a-z])[.)]?$/); if (m) key[i + 1] = m[1] });
    const C = [...MT.children].filter(x => x.tagName === "DIV" && !x.matches(".lx-lines,.sd-gm-thr")), nn = c => txt(c.querySelector(".n")).replace(/[.)]/g, "").toLowerCase();
    for (let k = 0; k < nck; k++) { GM.ck && nck > 1 && GM.ck(k); await sleep(500); const L = [], Q = [];
      for (let i = 0; i + 2 < C.length; i += 3) { if (vis(C[i]) && txt(C[i])) L.push([nn(C[i]), C[i].getBoundingClientRect()]); if (vis(C[i + 2])) { const r = C[i + 2].getBoundingClientRect(); Q.push([nn(C[i + 2]), (r.top + r.bottom) / 2]) } }
      const opp = L.filter(([n, r]) => Q.some(([q, y]) => q === key[n] && y > r.top - 4 && y < r.bottom + 4)).map(l => l[0]);
      if (opp.length) R(nck > 1 ? "err" : "warn", opp.join(", "), `пары: ответ стоит прямо напротив начала (страница ${k + 1} из ${nck})`) }
    const long = []; for (let i = 0; i + 2 < C.length; i += 3) { const c = C[i].cloneNode(true); c.querySelectorAll(".n,.emo").forEach(x => x.remove()); const t = txt(c); if (t.length > 45) long.push(nn(C[i]) + " (" + t.length + ")") }
    if (long.length) R("warn", "", `пары: длинные начала — ${long.join(", ")} знаков; в видеоуроке будет по 2 пары на странице, сократите до ≈ 24–45`);
  }
  const other = g.el.querySelectorAll(".sd-pk,.match,.ia-pick").length;
  if (!tried && other) R("info", "", "тип упражнения прогон пока не решает сам (выбор / пары) — только раскладка");
  return { num: g.num, res: out, tried };
}
