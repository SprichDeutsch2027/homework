/* «Чтиво»: свой текст (вставить или сфотографировать) → уровни слов A1–C2, перевод одним словом, проще синоним,
   подсветка трудных слов и фраз, слова — в «Свой вокабуляр» тренажёра. Без ИИ: словари Викисловаря + частотность (data/read/*.json).
   Тексты хранятся на этом устройстве: localStorage wr_docs_<ник>_<язык>. */
const RD = {
  ru: { title: "Чтиво", add: "Новый текст", paste: "Вставь текст", photo: "📷 Фото", ok: "Разобрать", save: "Сохранить", hard: "Сложное", phrases: "Тяжёлые фразы", simp: "Проще",
        addAll: "Сложные → в тренажёр", added: "в тренажёре", toTrain: "＋ В тренажёр", easier: "проще", noTr: "нет в словаре", part: "часть слова",
        empty: "Пока пусто. Вставь кусок книги или статьи.", del: "Удалить текст?", reading: "Читаю фото…", prep: "Выравниваю страницу…", check: "Проверь текст и поправь, если что-то не так ✍️", own: "Свой вокабуляр", words: "слов", mine: "по силам",
        load: "Загружаю словарь…", lvl: { A1: "A1", A2: "A2", B1: "B1", B2: "B2", C1: "C1", C2: "C2+", x: "?" } },
  uk: { title: "Чтиво", add: "Новий текст", paste: "Встав текст", photo: "📷 Фото", ok: "Розібрати", save: "Зберегти", hard: "Складне", phrases: "Важкі фрази", simp: "Простіше",
        addAll: "Складні → у тренажер", added: "у тренажері", toTrain: "＋ У тренажер", easier: "простіше", noTr: "немає в словнику", part: "частина слова",
        empty: "Поки порожньо. Встав шматок книжки чи статті.", del: "Видалити текст?", reading: "Читаю фото…", prep: "Вирівнюю сторінку…", check: "Перевір текст і виправ, якщо щось не так ✍️", own: "Свій вокабуляр", words: "слів", mine: "під силу",
        load: "Завантажую словник…", lvl: { A1: "A1", A2: "A2", B1: "B1", B2: "B2", C1: "C1", C2: "C2+", x: "?" } } };
const RT = () => RD[L] || RD.uk;
const LVN = ["A1", "A2", "B1", "B2", "C1", "C2"];
const userCefr = () => ["A1", "A1", "A2", "A2", "B1", "B1", "B2", "B2", "C1", "C1"][lvl() - 1] || "A1";
const docKey = () => `wr_docs_${P.name}_${P.tl || "de"}`;
const docsLoad = () => { try { return JSON.parse(localStorage.getItem(docKey()) || "[]") } catch (e) { return [] } };
const docsSave = ds => { try { localStorage.setItem(docKey(), JSON.stringify(ds)) } catch (e) { toast("localStorage: " + e.message) } };
async function rdDict() {
  D.rd = D.rd || {}; const tl = P.tl || "de";
  if (!D.rd[tl]) D.rd[tl] = getJSON(`data/read/${tl}.json`).catch(() => ({ L: [], F: {} }));
  return D.rd[tl];
}
function rdLook(dict, raw) {        // форма → [лемма, уровень, ru, uk, en, проще]; немецкие сложные слова — по самой длинной знакомой части
  const w = raw.toLowerCase().replace(/’/g, "'"); let i = dict.F[w];
  if (i !== undefined) return { e: dict.L[i] };
  const cw = w.replace(/'(s|d|ll|re|ve|m)$/, ""); if (cw !== w && dict.F[cw] !== undefined) return { e: dict.L[dict.F[cw]] };      // Jack's → Jack, he'd → he
  if (w.includes("-")) {               // sea-breeze, real-estate: по самой трудной части
    const ps = w.split("-").filter(Boolean).map(x => dict.F[x]).filter(x => x !== undefined).map(x => dict.L[x]);
    if (ps.length) return { e: ps.sort((a, b) => LVN.indexOf(b[1]) - LVN.indexOf(a[1]))[0], part: ps.length > 1 };
  }
  if ((P.tl || "de") === "en" && w.length > 4) {      // en: regularity → regular, uncontrolled → controlled, seacoast → sea + coast
    const get = x => dict.F[x] !== undefined ? dict.L[dict.F[x]] : null, harder = e => [e[0], LVN[Math.min(5, LVN.indexOf(e[1]) + 1)], ...e.slice(2)];
    for (const [re, to] of [[/ies$/, "y"], [/ied$/, "y"], [/(.)\1(ed|ing)$/, "$1"], [/(ed|ing)$/, "e"], [/(ed|ing|es|s)$/, ""]]) { if (re.test(w)) { const e = get(w.replace(re, to)); if (e) return { e } } }
    for (const [re, to] of [[/ity$/, ""], [/ness$/, ""], [/less$/, ""], [/fully$/, ""], [/ly$/, ""], [/ily$/, "y"], [/ful$/, ""], [/ment$/, ""], [/^un/, ""], [/^re/, ""], [/^dis/, ""], [/^over/, ""], [/^under/, ""], [/^out/, ""]]) {
      if (re.test(w)) { const b = w.replace(re, to), e = get(b) || get(b.replace(/(ed|s)$/, "")); if (e && b.length >= 3) return { e: harder(e), part: true } } }
    for (let k = 3; k <= w.length - 3; k++) { const a = get(w.slice(0, k)), b = get(w.slice(k)); if (a && b) return { e: harder(LVN.indexOf(a[1]) > LVN.indexOf(b[1]) ? a : b), part: true } }
  }
  if ((P.tl || "de") === "de" && w.length > 7) for (let k = 3; k <= w.length - 4; k++) { const j = dict.F[w.slice(k)]; if (j !== undefined) return { e: dict.L[j], part: true } }
  return { e: null };
}
const tokenize = text => text.split(/([A-Za-zÄÖÜäöüßÀ-ÿ’'-]+)/);
function rdAnalyse(dict, text) {     // имена и названия (Jack, Los Angeles) не считаем и не подсвечиваем
  const toks = tokenize(text), out = [], cnt = { A1: 0, A2: 0, B1: 0, B2: 0, C1: 0, C2: 0, x: 0 }, en = (P.tl || "de") === "en";
  let start = true; const names = new Set();
  for (let n = 0; n < toks.length; n++) {
    const t = toks[n]; if (!t) continue;
    if (n % 2 === 0) { out.push({ s: t }); if (/[.!?…:;]|\n\s*\n/.test(t)) start = true; continue }
    const c = t.replace(/^[-'’]+|[-'’]+$/g, ""), r = rdLook(dict, c), cap = /^[A-ZÄÖÜ][a-zäöüß]/.test(c);
    let name = false;
    if (cap && !r.e) name = true;                                                    // нет в словаре и с большой буквы
    else if (en && cap && !start && c !== "I" && r.e && (r.e[0] === r.e[0].toLowerCase() || /C1|C2/.test(r.e[1]))) name = true;   // Jack, Rodeo, Arcadia посреди фразы
    start = false;
    if (name) { names.add(c.replace(/['’]s$/, "")); out.push({ s: t, lv: "" }); continue }
    if (!r.e && c.length <= 2) { out.push({ s: t, lv: "" }); continue }            // огрызки букв
    const lv = r.e ? r.e[1] : "x"; cnt[lv]++;
    out.push({ s: t, e: r.e, part: r.part, lv, c });
  }
  out.forEach(o => { if (o.lv && o.c && names.has(o.c.replace(/['’]s$/, ""))) { cnt[o.lv]--; o.lv = ""; o.e = undefined } });   // «Jack» в начале фразы — тоже имя
  return { out, cnt };
}
const above = (lv, me) => lv === "x" ? false : LVN.indexOf(lv) > LVN.indexOf(me);

/* ---------- фото → текст: выравнивание листа и чистка (всё в браузере) ----------
   1) серое → чёрно-белое по местной яркости (тень и неровный свет не мешают);
   2) убираем всё, что касается краёв кадра (стол, ткань, соседняя страница), и большие пятна;
   3) обрезаем до блока текста; 4) выпрямляем изогнутые строки (лист в книге выгнут):
      полосы по ширине сдвигаются по вертикали так, чтобы строки совпали; 5) Tesseract;
   6) выбрасываем слова, в которых он не уверен и которых нет в словаре; склеиваем переносы. */
function rdBinarize(g, W, H) {
  const r = Math.max(8, Math.round(25*W/2400)), W1 = W + 1, I = new Uint32Array(W1*(H + 1)), b = new Uint8Array(W*H);
  for (let y = 0; y < H; y++) { let row = 0; for (let x = 0; x < W; x++) { row += g[y*W + x]; I[(y + 1)*W1 + x + 1] = I[y*W1 + x + 1] + row } }
  for (let y = 0; y < H; y++) { const y0 = Math.max(0, y - r), y1 = Math.min(H, y + r + 1);
    for (let x = 0; x < W; x++) { const x0 = Math.max(0, x - r), x1 = Math.min(W, x + r + 1);
      const m = (I[y1*W1 + x1] - I[y0*W1 + x1] - I[y1*W1 + x0] + I[y0*W1 + x0])/((y1 - y0)*(x1 - x0)); b[y*W + x] = g[y*W + x] < m*0.88 ? 1 : 0 } }
  // пятна, касающиеся края, и огромные пятна — прочь
  const lab = new Int32Array(W*H), q = new Int32Array(W*H); let n = 0;
  for (let s = 0; s < W*H; s++) { if (!b[s] || lab[s]) continue; n++; let h = 0, t = 0, edge = false; q[t++] = s; lab[s] = n;
    while (h < t) { const p = q[h++], x = p % W, y = (p - x)/W; if (x === 0 || y === 0 || x === W - 1 || y === H - 1) edge = true;
      if (x > 0 && b[p - 1] && !lab[p - 1]) { lab[p - 1] = n; q[t++] = p - 1 } if (x < W - 1 && b[p + 1] && !lab[p + 1]) { lab[p + 1] = n; q[t++] = p + 1 }
      if (y > 0 && b[p - W] && !lab[p - W]) { lab[p - W] = n; q[t++] = p - W } if (y < H - 1 && b[p + W] && !lab[p + W]) { lab[p + W] = n; q[t++] = p + W } }
    if (edge || t > W*H*0.01) for (let k = 0; k < t; k++) b[q[k]] = 0 }
  // блок текста: самая длинная полоса столбцов с чернилами, по строкам — от первой до последней
  const box = (a, k) => { const o = new Float32Array(a.length); let s = 0; for (let i = 0; i < a.length + k; i++) { if (i < a.length) s += a[i]; if (i - 2*k - 1 >= 0) s -= a[i - 2*k - 1]; const j = i - k; if (j >= 0 && j < a.length) o[j] = s/(2*k + 1) } return o };
  const cp = new Float32Array(W); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) cp[x] += b[y*W + x];
  const cs = box(cp, Math.round(12*W/2400)); let x0 = 0, x1 = W, best = 0, st = -1;
  for (let x = 0; x <= W; x++) { const on = x < W && cs[x] > H*0.004; if (on && st < 0) st = x; if (!on && st >= 0) { if (x - st > best) { best = x - st; x0 = st; x1 = x } st = -1 } }
  const rp = new Float32Array(H); for (let y = 0; y < H; y++) for (let x = x0; x < x1; x++) rp[y] += b[y*W + x];
  const rs = box(rp, Math.round(30*W/2400)); let y0 = 0, y1 = H; while (y0 < H && rs[y0] <= (x1 - x0)*0.002) y0++; while (y1 > y0 && rs[y1 - 1] <= (x1 - x0)*0.002) y1--;
  const m = Math.round(20*W/2400); x0 = Math.max(0, x0 - m); x1 = Math.min(W, x1 + m); y0 = Math.max(0, y0 - m); y1 = Math.min(H, y1 + m);
  const w = x1 - x0, h = y1 - y0; if (w < 50 || h < 50) return { b, W, H };
  const c = new Uint8Array(w*h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) c[y*w + x] = b[(y + y0)*W + x + x0];
  return rdDewarp(c, w, h);
}
function rdDewarp(b, W, H) {
  const sc = W/1600, n = 16, sw = Math.floor(W/n), R = Math.round(18*sc), step = Math.max(20, Math.round(60*sc)), win = Math.round(150*sc);
  if (sw < 10) return { b, W, H };
  const prof = []; for (let i = 0; i < n; i++) { const p = new Float32Array(H); for (let y = 0; y < H; y++) { let s = 0; for (let x = i*sw; x < (i + 1)*sw; x++) s += b[y*W + x]; p[y] = s } prof.push(p) }
  const ys = []; for (let y = 0; y < H; y += step) ys.push(y);
  const D = ys.map(() => new Float32Array(n)), mid = n >> 1;
  const shift = (A, B, y0, y1) => { let bc = -Infinity, bd = 0;
    for (let d = -R; d <= R; d++) { const a0 = Math.max(y0, -d), a1 = Math.min(y1, H - d); if (a1 - a0 < 50) continue;
      let ma = 0, mb = 0; for (let y = a0; y < a1; y++) { ma += A[y]; mb += B[y + d] } ma /= a1 - a0; mb /= a1 - a0;
      let cc = 0; for (let y = a0; y < a1; y++) cc += (A[y] - ma)*(B[y + d] - mb); if (cc > bc) { bc = cc; bd = d } } return bd };
  ys.forEach((y, j) => { const y0 = Math.max(0, y - win), y1 = Math.min(H, y + win);
    for (let i = mid; i < n - 1; i++) D[j][i + 1] = D[j][i] + shift(prof[i], prof[i + 1], y0, y1);
    for (let i = mid; i > 0; i--) D[j][i - 1] = D[j][i] + shift(prof[i], prof[i - 1], y0, y1) });
  // сглаживание: медиана по 5 вдоль высоты, потом среднее 3×3
  const M = ys.map((_, j) => Float32Array.from({ length: n }, (_, i) => { const v = []; for (let k = j - 2; k <= j + 2; k++) if (k >= 0 && k < ys.length) v.push(D[k][i]); v.sort((a, b) => a - b); return v[v.length >> 1] }));
  const S = ys.map((_, j) => Float32Array.from({ length: n }, (_, i) => { let s = 0, c = 0; for (let a = j - 1; a <= j + 1; a++) for (let e = i - 1; e <= i + 1; e++) if (a >= 0 && a < ys.length && e >= 0 && e < n) { s += M[a][e]; c++ } return s/c }));
  const o = new Uint8Array(W*H);
  for (let y = 0; y < H; y++) { const fy = Math.min(ys.length - 1, y/step), j0 = Math.floor(fy), j1 = Math.min(ys.length - 1, j0 + 1), ty = fy - j0;
    for (let x = 0; x < W; x++) { const fx = Math.max(0, Math.min(n - 1, (x - sw/2)/sw)), i0 = Math.floor(fx), i1 = Math.min(n - 1, i0 + 1), tx = fx - i0;
      const d = (S[j0][i0]*(1 - tx) + S[j0][i1]*tx)*(1 - ty) + (S[j1][i0]*(1 - tx) + S[j1][i1]*tx)*ty, sy = y + d, k0 = Math.floor(sy), t = sy - k0;
      const v = (k0 >= 0 && k0 < H ? b[k0*W + x] : 0)*(1 - t) + (k0 + 1 >= 0 && k0 + 1 < H ? b[(k0 + 1)*W + x] : 0)*t; o[y*W + x] = v >= 0.5 ? 1 : 0 } }
  return { b: o, W, H };
}
function rdOcrText(data, dict) {       // абзацы → строки → слова; в сомнительных словах и строках-мусоре не нуждаемся
  const LT = "A-Za-zÄÖÜäöüß", core = w => w.replace(new RegExp(`^[^${LT}]+|[^${LT}]+$`, "g"), "");
  const known = w => { const c = core(w); return c.length >= 2 && !!rdLook(dict, c).e };
  const paras = data.paragraphs || (data.blocks || []).flatMap(b => b.paragraphs || []);
  const hs = paras.flatMap(p => (p.lines || []).flatMap(l => (l.words || []).map(w => w.bbox ? w.bbox.y1 - w.bbox.y0 : 0))).filter(Boolean).sort((a, b) => a - b), mh = hs[hs.length >> 1] || 0;
  const out = [], clean = new RegExp(`^["“„(]?[${LT}’'-]{2,}[.,;:!?”"»)]*$`);
  paras.forEach(p => { let txt = "", cap = "";
    const flush = () => { if (cap && /^[a-zäöüß]/.test(txt)) txt = cap + txt; cap = ""; if (txt.trim()) out.push(txt.trim()); txt = "" };
    (p.lines || []).forEach(l => { let ws = (l.words || []).filter(w => w.text.trim());
      // буквица (большая первая буква главы): убираем со строки, потом приставим к первому слову
      ws = ws.filter(w => { const big = /^[A-ZÄÖÜ]$/.test(w.text) && w.bbox && mh && w.bbox.y1 - w.bbox.y0 > 2.2*mh; if (big && !cap) cap = w.text; return !big });
      const cf = ws.map(w => w.confidence).sort((a, b) => a - b), good = cf[cf.length >> 1] >= 85;   // строка в целом прочитана уверенно
      const keep = ws.filter(w => new RegExp(`[${LT}]`).test(w.text) ? (w.confidence >= 70 || (good && clean.test(w.text)) || (w.confidence >= 35 && known(w.text)) || (w.confidence >= 50 && /^[A-ZÄÖÜ][a-zäöüß]/.test(core(w.text)))) : w.confidence >= 80).map(w => w.text);
      if (!keep.length || keep.length < ws.length*0.5 || !keep.some(w => new RegExp(`[${LT}]`).test(w))) return;
      const s = keep.join(" "), head = keep.filter(w => core(w).length > 1).every(w => core(w) === core(w).toUpperCase()) && keep.some(w => core(w).length > 1);
      if (head) { flush(); out.push(s); return }                     // заголовок капсом — отдельной строкой
      if (!txt) txt = s; else if (new RegExp(`[${LT}]-$`).test(txt) && /^[a-zäöüß]/.test(s)) txt = txt.slice(0, -1) + s; else txt += " " + s });
    flush() });
  // абзац, разорванный посреди фразы (To the | right was…), — склеиваем
  const res = []; out.forEach(t => { const prev = res[res.length - 1];
    const up = x => x === x.toUpperCase();
    if (prev && ((!/[.!?…:"”»]$/.test(prev) && /^[a-zäöüß]/.test(t) && !up(prev)) || (up(prev) && up(t)))) res[res.length - 1] = prev + " " + t; else res.push(t) });
  return res.join("\n\n");
}
async function rdPhoto(file, onp) {
  const T = RT(), tl = P.tl || "de", dict = await rdDict();
  const bmp = await createImageBitmap(file), s = Math.min(3, 2400/bmp.width), W = Math.round(bmp.width*s), H = Math.round(bmp.height*s);
  const cv = document.createElement("canvas"); cv.width = W; cv.height = H; const cx = cv.getContext("2d"); cx.drawImage(bmp, 0, 0, W, H);
  const px = cx.getImageData(0, 0, W, H).data, g = new Uint8Array(W*H); for (let i = 0; i < W*H; i++) g[i] = (px[4*i]*299 + px[4*i + 1]*587 + px[4*i + 2]*114)/1000;
  onp(T.prep); await new Promise(r => setTimeout(r, 30));
  const r = rdBinarize(g, W, H), oc = document.createElement("canvas"); oc.width = r.W; oc.height = r.H;
  const od = oc.getContext("2d").createImageData(r.W, r.H); for (let i = 0; i < r.W*r.H; i++) { const v = r.b[i] ? 0 : 255; od.data[4*i] = od.data[4*i + 1] = od.data[4*i + 2] = v; od.data[4*i + 3] = 255 }
  oc.getContext("2d").putImageData(od, 0, 0);
  if (!window.Tesseract) await new Promise((ok, no) => { const sc = document.createElement("script"); sc.src = "https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js"; sc.onload = ok; sc.onerror = no; document.head.appendChild(sc) });
  const wk = await Tesseract.createWorker(tl === "en" ? "eng" : "deu", 1, { logger: m => { if (m.status === "recognizing text") onp(`${T.reading} ${Math.round(m.progress*100)}%`) } });
  try { const { data } = await wk.recognize(oc); return rdOcrText(data, dict) || data.text } finally { wk.terminate() }
}
/* ---------- список текстов ---------- */
function viewRead(parts) {
  if (parts[1] === "new") return viewReadNew();
  if (parts[1] && parts[2] === "edit") return viewEdit(parts[1]);
  if (parts[1] && parts[2] === "words") return viewWords(parts[1], parts[3]);
  if (parts[1] && parts[2] === "sent") return viewSent(parts[1], parts[3]);
  if (parts[1]) return viewDoc(parts[1]);
  const T = RT(), ds = docsLoad();
  app().innerHTML = head() + `<h1>${T.title}</h1>
    <a class="btn main big" href="#/read/new">＋ ${T.add}</a>
    ${(P.own || []).length ? `<a class="btn" style="margin-top:10px" href="#/own">⭐ ${T.own} (${P.own.length})</a>` : ""}
    <div class="docs">${ds.length ? ds.map(d => `<a class="doc" href="#/read/${d.id}"><b>${esc(d.title)}</b><small class="mute">${new Date(d.at).toLocaleDateString()} · ${d.n || 0} ${T.words}${d.easy != null ? ` · ${d.easy}% ${T.mine}` : ""}</small></a>`).join("") : `<p class="mute">${T.empty}</p>`}</div>
    <p class="mute src">Wiktionary (CC BY-SA 4.0) · kaikki.org · wordfreq · CEFR-J Wordlist 1.5 (Tono Lab, TUFS) · Octanove C1/C2 (CC BY-SA 4.0) · WordNet 3.0 (Princeton) · OpenThesaurus (LGPL) · lemminflect</p>`;
}
function viewReadNew() {
  const T = RT();
  app().innerHTML = head() + `<h1>${T.add}</h1><textarea id="rt" rows="10" placeholder="${T.paste}" lang="${P.tl || "de"}"></textarea>
    <div class="row" style="margin-top:10px"><label class="btn" for="rf">${T.photo}</label><input type="file" id="rf" accept="image/*" capture="environment" hidden>
    <span style="flex:1"></span><button class="main big" id="rok">${T.ok}</button></div><p class="mute" id="rmsg"></p>`;
  $("#rf").onchange = async e => {
    const f = e.target.files[0]; if (!f) return; const msg = $("#rmsg"); msg.textContent = T.reading;
    try {
      const txt = await rdPhoto(f, t => msg.textContent = t);
      const ta = $("#rt"); ta.value = (ta.value ? ta.value + "\n\n" : "") + txt; msg.textContent = T.check; e.target.value = "";
    } catch (err) { msg.textContent = "⚠️ " + (err && err.message || err) }
  };
  $("#rok").onclick = () => {
    const text = $("#rt").value.trim(); if (!text) return;
    const ds = docsLoad(), id = Date.now().toString(36), title = text.split(/\s+/).slice(0, 6).join(" ") + (text.split(/\s+/).length > 6 ? "…" : "");
    ds.unshift({ id, title, text, at: Date.now() }); docsSave(ds); location.hash = "#/read/" + id;
  };
}
/* ---------- разбор текста ---------- */
async function viewDoc(id) {
  const T = RT(), E = ET(), ds = docsLoad(), d = ds.find(x => x.id === id); if (!d) { location.hash = "#/read"; return }
  app().innerHTML = head() + `<p class="mute">${T.load}</p>`;
  const tl = P.tl || "de", dict = await rdDict(), [tag, morph, simp, lex] = await edLoad(tl), me = userCefr();
  const ctx = edCtx(d.text, { dict, tag, morph, simp, lex }), toks = ctx.toks, an = ctx.an, known = edKnown(), isKn = a => a && a.e && known.has(a.e[0]);
  const cnt = { A1: 0, A2: 0, B1: 0, B2: 0, C1: 0, C2: 0, x: 0 }; let kn = 0; an.forEach(a => { if (a && a.lv && a.lv in cnt) { cnt[a.lv]++; if (isKn(a) && above(a.lv, me)) kn++ } });
  const all = Object.values(cnt).reduce((a, b) => a + b, 0) || 1, easy = Math.round((LVN.filter(l => !above(l, me)).reduce((a, l) => a + cnt[l], 0) + kn)*100/all);
  if (d.n !== all || d.easy !== easy) { d.n = all; d.easy = easy; docsSave(ds) }
  // тяжёлые фразы: предложения, где больше всего слов выше уровня
  const heavy = new Set(), rate = ctx.sents.map(s => { const w = s.filter(i => an[i] && an[i].lv); return w.length >= 4 ? w.filter(i => above(an[i].lv, me)).length/w.length : 0 });
  const thr = rate.slice().sort((a, b) => b - a)[Math.floor(rate.length*0.25)] || 1;
  ctx.sents.forEach((s, k) => { if (rate[k] >= Math.max(thr, 0.25) && rate[k] > 0) for (let i = s[0]; i <= s[s.length - 1]; i++) heavy.add(i) });
  const own = new Set((P.own || []).map(o => o.lemma)), mwOf = {}; ctx.mwe.forEach((m, k) => m.idx.forEach(i => mwOf[i] = k));
  // «Проще»: безопасные замены редактора (разбор частей речи, согласование, самопроверка)
  const r = simp ? edSimplify(ctx, me) : { fix: {} }, rep = new Set(Object.keys(r.fix).filter(i => i % 2 && r.fix[i] !== "").map(Number));
  const disp = toks.map((t, i) => i in r.fix ? r.fix[i] : t); Object.keys(r.fix).forEach(i => { if (r.fix[i] === "" && i > 0) disp[i - 1] = disp[i - 1].replace(/\s+$/, "") });
  const view = d.view || "all", gloss = !!d.gloss;
  const render = sm => toks.map((t, i) => { const tx = sm ? disp[i] : t;
    if (i % 2 === 0) return `<span class="${heavy.has(i) ? "hv" : ""}">${esc(tx).replace(/\n/g, "<br>")}</span>`;
    const a = an[i] || {}, cls = ["rw"]; if (a.lv) cls.push("lv-" + a.lv); if (a.lv && above(a.lv, me)) cls.push("up"); if (isKn(a)) cls.push("kn");
    if (a.e && own.has(a.e[0])) cls.push("mine"); if (heavy.has(i)) cls.push("hv"); if (sm && rep.has(i)) cls.push("sw"); if (i in mwOf) cls.push("mw");
    const sp = `<span class="${cls.join(" ")}" data-i="${i}"${sm && rep.has(i) ? ` title="${esc(t)}"` : ""}>${esc(tx)}</span>`;
    return gloss && !sm ? edRuby(ctx, i, sp, me, known) : sp }).join("");
  const bar = [...LVN, "x"].map(l => cnt[l] ? `<i class="lv-${l}" style="flex:${cnt[l]}" title="${T.lvl[l]} · ${cnt[l]}"></i>` : "").join("");
  const VW = { all: E.allLv, hard: "✨ " + T.hard, off: E.noColor };
  app().innerHTML = head() + `<div class="rdhead"><a href="#/read" class="chip">←</a><b class="rdt" contenteditable="true" id="dt">${esc(d.title)}</b><button class="ghost" id="ddel">🗑</button></div>
    <div class="row rdtabs"><span class="tog on">${E.tab1}</span><a class="tog" href="#/read/${id}/edit">${E.tab2}</a><a class="tog" href="#/read/${id}/words">${E.words}</a></div>
    <div class="lvbar">${bar}</div><div class="lvleg">${[...LVN, "x"].map(l => cnt[l] ? `<a class="lv-${l}" href="#/read/${id}/words/${l}">${T.lvl[l]} ${cnt[l]}</a>` : "").join("")}${ctx.mwe.length ? `<a class="mwchip" href="#/read/${id}/words/X">${E.expr} ${ctx.mwe.length}</a>` : ""}<b>${easy}% ${T.mine}</b></div>
    <div class="row rdtools"><button class="tog on" id="tg1">${VW[view]}</button><button class="tog ${gloss ? "on" : ""}" id="tg4">${E.gloss}</button><button class="tog" id="tg2">🔥 ${T.phrases}</button>${rep.size ? `<button class="tog" id="tg3">🪄 ${T.simp} · ${rep.size}</button><button class="ghost" id="cpy" hidden>📋</button>` : ""}</div>
    <div class="row rdtools"><button class="ghost" id="tg5">${E.aloud}</button><a class="ghost btn" href="#/read/${id}/sent/${d.pos || 0}">${E.bySent}</a><span style="flex:1"></span><button class="ghost" id="addall">${T.addAll}</button>${(P.own || []).length ? `<a class="main btn" href="#/own">${E.learn}</a>` : ""}</div>
    <div class="rdtext v-${view} ${gloss ? "gl" : ""}" id="rtx">${render(false)}</div><p class="mute small">${E.hint}</p><div class="wpop" id="wpop"></div>`;
  $("#dt").onblur = () => { d.title = $("#dt").textContent.trim() || d.title; docsSave(ds) };
  $("#ddel").onclick = () => { if (confirm(T.del)) { docsSave(ds.filter(x => x.id !== id)); location.hash = "#/read" } };
  $("#tg1").onclick = () => { const nx = { all: "hard", hard: "off", off: "all" }[d.view || "all"]; d.view = nx; docsSave(ds); $("#rtx").className = "rdtext v-" + nx; $("#tg1").textContent = VW[nx] };
  $("#tg2").onclick = () => { $("#tg2").classList.toggle("on"); $("#rtx").classList.toggle("heavy") };
  $("#tg4").onclick = () => { d.gloss = !d.gloss; docsSave(ds); viewDoc(id) };
  $("#tg5").onclick = () => edAloud(ctx, $("#rtx"), 0, $("#tg5"));
  if ($("#tg3")) $("#tg3").onclick = () => { const on = $("#tg3").classList.toggle("on"); $("#rtx").innerHTML = render(on); $("#cpy").hidden = !on };
  if ($("#cpy")) $("#cpy").onclick = () => { navigator.clipboard && navigator.clipboard.writeText(disp.join("")).then(() => toast("📋 ✓")) };
  const sentenceOf = i => { const s = ctx.sents.find(s => s.includes(i)) || [i]; return toks.slice(s[0], s[s.length - 1] + 2).join("").trim().slice(0, 160) };
  const addWord = i => { const a = an[i]; return a && a.e ? ownAdd(a.e, sentenceOf(i)) : false };
  $("#addall").onclick = () => { let n = 0; toks.forEach((t, i) => { const a = an[i]; if (i % 2 && a && a.lv && above(a.lv, me) && !isKn(a) && a.e && (a.e[2] || a.e[3]) && n < 40 && addWord(i)) n++ }); toast(`＋${n} · ${T.own}`); viewDoc(id) };
  edCardBind(ctx, $("#rtx"), $("#wpop"), own, () => viewDoc(id));
}
/* ---------- «Свой вокабуляр» ---------- */
const CEFR2LV = { A1: "A1", A2: "A2", B1: "B1", B2: "B2-C1", C1: "B2-C1", C2: "B2-C1" };
function ownAdd(e, sentence) {
  const [lem, lv, ru, uk, en] = e; P.own = P.own || [];
  if (P.own.some(o => o.lemma === lem)) return false;
  P.own.push({ lemma: lem, lv, tr: { ru: ru || uk || en, uk: uk || ru || en }, ex: sentence || "", at: Date.now() }); save(); cloudSave(); ownHydrate(); return true;
}
function ownHydrate() {          // свои слова → в общий словарь тренажёра; картинка — от самого похожего нарисованного слова
  if (!P || !P.own) return;
  const pool = Object.values(D.lex).filter(x => x.img && x.t > 0);
  P.own.forEach((o, n) => {
    if (o.need) { delete o.k; return }              // ещё без перевода — ждёт в «Моих словах»
    const same = Object.values(D.lex).find(x => x.t > 0 && cmp(x.w).replace(/^(der|die|das|the|to) /, "") === cmp(o.lemma));
    const k = same ? same.k : "own:" + o.lemma; o.k = k;
    if (same) return;
    const mine = new Set(trParts(o.tr[L])), pic = pool.find(x => trParts(x.tr[L]).some(p => mine.has(p)));
    D.lex[k] = { k, w: o.lemma, tr: o.tr, lvl: CEFR2LV[o.lv] || "B1", t: 0, first: 0, n: n, img: pic ? pic.img : "img/own.webp", ex: { de: o.ex || "", uk: "", ru: "" }, me: { de: "", uk: "", ru: "" } };
  });
}
async function viewOwn(only) {        // only = "pick": только слова, собранные двойным тапом
  const list = () => (P.own || []).filter(o => !o.need && (!only || o.pick));
  if (!list().length) { location.hash = only ? "#/own/pick" : "#/read"; return }
  app().innerHTML = head() + `<p class="mute">…</p>`;
  await topic(1).catch(() => null); ownHydrate();
  if (D.locs && D.locs[1] && !D.locs[0]) D.locs[0] = Object.assign({}, D.locs[1], { asset: 1 });
  const words = list().map(o => Object.assign({}, word(o.k), { n: P.own.indexOf(o), first: 0 }));
  const t = { id: 0, name: only ? PKT().title : RT().own, niveau: "A1.1", stufe: 1, line: 0, words, sets: { course: { core: [], chest: [] } }, cast: [] };
  const E = { t, dk: "course", res: [], xp: 0, t0: Date.now(), introUsed: false, newOk: {} };
  intro(E);
}
/* ---------- 🧺 «Мои слова»: собранные двойным кликом/тапом на любой странице сайта (корзинка в site.js → localStorage wr_inbox) ---------- */
const PKD = {
  uk: { title: "Мої слова", how: "Двічі клацни чи торкнись будь-якого слова на сайті — в уроці, тексті, тесті — воно ляже в кошик унизу сторінки. «✓ У тренажер» — і воно тут.",
        need: "Немає в словнику — впиши переклад:", tr: "переклад", save: "Зберегти", learn: "Вчити", empty: "Поки порожньо.", del: "Прибрати", added: n => `🧺 ＋${n} у «Мої слова»` },
  ru: { title: "Мои слова", how: "Дважды кликни или тапни любое слово на сайте — в уроке, тексте, тесте — оно ляжет в корзинку внизу страницы. «✓ В тренажёр» — и оно здесь.",
        need: "Нет в словаре — впиши перевод:", tr: "перевод", save: "Сохранить", learn: "Учить", empty: "Пока пусто.", del: "Убрать", added: n => `🧺 ＋${n} в «Мои слова»` } };
const PKT = () => PKD[L] || PKD.uk;
const inboxGet = () => { try { return JSON.parse(localStorage.getItem("wr_inbox") || "[]") || [] } catch (e) { return [] } };
const inboxHas = tl => inboxGet().some(x => (x.tl || "de") === tl);
const pickCount = () => (P.own || []).filter(o => o.pick).length;
async function inboxImport() {       // входящие слова своего языка → P.own (pick); начальная форма и перевод — из словаря Чтива
  if (!P) return null;
  const tl = P.tl || "de", box = inboxGet(), mine = box.filter(x => (x.tl || "de") === tl);
  if (!mine.length) return null;
  try { localStorage.setItem("wr_inbox", JSON.stringify(box.filter(x => (x.tl || "de") !== tl))) } catch (e) { }   // сразу забираем — второй раз не импортируется
  const dict = await rdDict(); let n = 0, need = 0; P.own = P.own || [];
  mine.forEach(x => {
    const r = rdLook(dict, x.w), e = r.e && !r.part && (r.e[2] || r.e[3]) ? r.e : null, lem = e ? e[0] : x.w;
    const has = P.own.find(o => o.lemma === lem || (!e && o.lemma.toLowerCase() === lem.toLowerCase()));
    if (has) { if (!has.pick) { has.pick = 1; n++ } return }
    if (e) { P.own.push({ lemma: lem, lv: e[1], tr: { ru: e[2] || e[3] || e[4], uk: e[3] || e[2] || e[4] }, ex: x.ex || "", at: Date.now(), pick: 1, src: "pick" }); n++ }
    else if (x.tr && (x.tr.ru || x.tr.uk)) { P.own.push({ lemma: x.w, lv: "B1", tr: { ru: x.tr.ru || x.tr.uk, uk: x.tr.uk || x.tr.ru }, ex: x.ex || "", at: Date.now(), pick: 1, src: "pick" }); n++ }   // 17.12: перевод пришёл с пометкой урока
    else { P.own.push({ lemma: lem, lv: "B1", tr: { ru: "", uk: "" }, ex: x.ex || "", at: Date.now(), pick: 1, src: "pick", need: 1,
      hint: r.e ? { ru: r.e[2] || r.e[4], uk: r.e[3] || r.e[4] } : null }); need++ }
  });
  save(); cloudSave(); ownHydrate();
  return { n, need };
}
function viewPick() {
  const S = PKT(), own = P.own || [], need = own.filter(o => o.pick && o.need), ready = own.filter(o => o.pick && !o.need);
  app().innerHTML = head() + `<h1>🧺 ${S.title}</h1><p class="mute">${S.how}</p>
   ${need.length ? `<div class="box pkneed"><h3>${S.need}</h3>${need.map(o => { const i = own.indexOf(o);
      return `<div class="row"><b class="de" lang="${P.tl || "de"}">${esc(o.lemma)}</b><input type="text" data-i="${i}" autocomplete="off" placeholder="${esc(o.hint && o.hint[L] ? "≈ " + o.hint[L] : S.tr)}"><button class="ghost" data-del="${i}" title="${S.del}">✕</button></div>` }).join("")}
      <button class="main" id="pksave">${S.save}</button></div>` : ""}
   ${ready.length ? `<a class="btn main huge" href="#/own/pick/go"><span class="ico">▶</span><span><b>${S.learn}</b><small>${ready.length}</small></span></a>
      <div class="pklist">${ready.map(o => { const i = own.indexOf(o); return `<span class="pkchip"><b class="de" lang="${P.tl || "de"}">${esc(o.lemma)}</b><span class="mute">${esc(o.tr[L] || "")}</span><button class="ghost" data-del="${i}" title="${S.del}" aria-label="${S.del}">✕</button></span>` }).join("")}</div>`
      : need.length ? "" : `<p class="mute">${S.empty}</p>`}
   ${(need.length || ready.length) && window.siteWordsExport ? `<div class="row pkexp"><button class="ghost" id="pkcopy">📋 ${siteWordsExport.L().copy}</button><button class="ghost" id="pkdl">⬇️ ${siteWordsExport.L().pdf}</button><button class="ghost" id="pkpdf">🖨 ${siteWordsExport.L().prn}</button></div>` : ""}`;
  const rows = () => need.concat(ready).map(o => ({ w: o.lemma, tr: o.tr[L] || "", ex: o.ex || "", tl: P.tl || "de" }));
  if ($("#pkcopy")) $("#pkcopy").onclick = async () => toast(await siteWordsExport.copy(siteWordsExport.text(S.title, rows())) ? siteWordsExport.L().copied : siteWordsExport.L().noCopy);
  if ($("#pkpdf")) $("#pkpdf").onclick = () => siteWordsExport.print(S.title, rows());
  if ($("#pkdl")) $("#pkdl").onclick = async () => { const e = siteWordsExport.L(), b = $("#pkdl"); b.disabled = true; toast(e.making);
    try { await siteWordsExport.pdf(S.title, rows()); toast(e.saved) } catch (x) { toast(e.noPdf) } b.disabled = false };
  $$("[data-del]").forEach(b => b.onclick = () => { const o = own[+b.dataset.del]; if (!o) return;
    if (o.src === "pick") own.splice(+b.dataset.del, 1); else o.pick = 0;      // слово из Чтива остаётся в «Своём вокабуляре»
    save(); cloudSave(); ownHydrate(); viewPick() });
  if ($("#pksave")) $("#pksave").onclick = () => { $$(".pkneed input").forEach(inp => { const v = inp.value.trim(), o = own[+inp.dataset.i];
      if (v && o) { o.tr = { ru: v, uk: v }; delete o.need; delete o.hint } });
    save(); cloudSave(); ownHydrate(); viewPick() };
  $$(".pkneed input").forEach(inp => inp.onkeydown = e => { if (e.key === "Enter") $("#pksave").click() });
}
