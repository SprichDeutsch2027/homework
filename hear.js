/* Sprich-Kern · Слух — в видеоуроке (Sprich Meet) у преподавателя (15.12.2026, по просьбе преподавателя).
   Включается в ⚙ («🧠 Sprich-Kern слушает ученика») отдельно для каждого ученика; по умолчанию выключено. Ученику ничего не показывается
   (преподаватель предупреждает устно). Работает, только если на этом Mac запущен «слух» (tools/kern_hear/hear.py, 127.0.0.1:9010).
   Звук ученика (тот, что приходит в звонке) → 16 кГц → паузы делят его на фразы (VAD по громкости с подстройкой под шум) → «слух» распознаёт
   (Whisper на Mac, бесплатно, звук никуда не уходит) → урок в рамке (play.js, window.sdHearRes) сверяет фразу с ключом пункта,
   вписывает верное и отмечает «✓ сказано» у обоих → оценка возвращается в дневник «слуха». Что было на экране, когда ученик заговорил,
   берётся из window.sdHearCtx (упражнение, пункты, ключи). Поправки «слуха», которые выучил вечерний разбор, — /model (hear_model.json).
   v6 (15.12, «слух учится сам»): к фразе прикладываются слова урока (siteLkInfo — начальные формы, не ключ) — Whisper получает их подсказкой;
   конец фразы — после паузы, которую выучил «слух» для этого ученика (model.stu.end_ms: тем, кого урок часто режет на обрывки, — дольше).
   v10 (18.12, решение преподавателя — на уроке подтормаживало): нарезка фраз — в звуковом потоке (AudioWorklet), а не в основном потоке страницы;
   «слух» v20 на уроке только записывает (h.mode "rec") — ответа с текстом нет, на уроке ничего не вписывается; всё распознаётся ночью. */
(() => {
  "use strict";
  const API = "http://127.0.0.1:9010";
  const S = () => window.sdMeet || {};
  const LS = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v) } catch (e) { return null } };
  const lang = () => { try { return localStorage.getItem("wr_ui_l") === "ru" ? "ru" : "uk" } catch (e) { return "uk" } };
  const T = {
    ru: { on: "🧠 Sprich-Kern слушает ученика", rev: "Спорные моменты →", ok: n => `слух на этом Mac работает · сегодня ${n} мин`, rec: (m, n) => `слух записывает (распознаёт ночью, Mac на уроке не грузится) · сегодня ${m} мин речи учеников, фраз ${n}`, no: "слух на этом Mac не запущен — установите «Sprich-Kern Слух»",
      load: "слух загружает модель…", perm: "браузер не пускает к слуху на этом Mac — разрешите «доступ к локальной сети» для сайта", hint: "Только для этого ученика. Ему ничего не показывается." },
    uk: { on: "🧠 Sprich-Kern слухає учня", rev: "Спірні моменти →", ok: n => `слух на цьому Mac працює · сьогодні ${n} хв`, rec: (m, n) => `слух записує (розпізнає вночі, Mac на уроці не вантажиться) · сьогодні ${m} хв мовлення учнів, фраз ${n}`, no: "слух на цьому Mac не запущено — встановіть «Sprich-Kern Слух»",
      load: "слух завантажує модель…", perm: "браузер не пускає до слуху на цьому Mac — дозвольте «доступ до локальної мережі» для сайту", hint: "Лише для цього учня. Йому нічого не показується." } };
  const t = (k, ...a) => { const v = (T[lang()] || T.uk)[k]; return typeof v === "function" ? v(...a) : v };
  const H = { run: false, ac: null, node: null, src: null, track: null, end: 0, health: null, hAt: 0, err: "", model: null, mAt: 0, speaking: false, sent: 0, busy: 0 };

  const frameWin = () => { const f = document.querySelector("#mt-site"); try { return f && f.contentWindow } catch (e) { return null } };
  function stuKey() {
    let who = ""; try { const m = JSON.parse(sessionStorage.getItem("sd_mn_mskey") || "null"); who = (m && m.who) || "" } catch (e) { }
    const r = (window.sdMeetRoom && window.sdMeetRoom()) || {}; return String(who || r.who || r.lb || S().code || "").slice(0, 40);
  }
  const enabled = () => { const k = stuKey(); return !!k && LS("sd_hear_" + k) !== "0" };      // 🧠 включён у всех по умолчанию (16.12; 18.12 преподаватель подтвердил: «слух включи обязательно»); выключить — в ⚙ для этого ученика

  async function health(force) {
    if (!force && Date.now() - H.hAt < 30000) return H.health;
    H.hAt = Date.now();
    try { const r = await fetch(API + "/health", { cache: "no-store", signal: AbortSignal.timeout(4000) }); H.health = await r.json(); H.err = "" }
    catch (e) { H.health = null; H.err = /Failed|NetworkError|Load failed/i.test(String(e)) ? "no" : "no" }
    return H.health;
  }
  async function model() {
    if (H.model && Date.now() - H.mAt < 10 * 60e3) return H.model; H.mAt = Date.now();
    try { H.model = await (await fetch(API + "/model", { cache: "no-store", signal: AbortSignal.timeout(4000) })).json() } catch (e) { H.model = H.model || {} }
    return H.model;
  }
  /* поправки «слуха» (выучены вечером по вашим исправлениям): «слышит X — на самом деле Y» — сначала этого ученика, потом общие */
  function fixText(text, l, stu) {
    const M = H.model || {}, A = [].concat(((M.stu || {})[stu] || {}).asr || [], ((M.asr || {})[l]) || []);
    let s = " " + text + " ";
    A.forEach(p => { if (!p || !p[0] || p[0] === p[1]) return; const re = new RegExp("(^|[\\s.,!?;:«»\"„“])" + p[0].replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "(?=$|[\\s.,!?;:«»\"„“])", "giu"); s = s.replace(re, "$1" + p[1]) });
    return s.trim();
  }

  /* ---------- захват звука ученика: всё в звуковом потоке (AudioWorklet) — кадры 20 мс, шум, паузы → готовая фраза (18.12, v10) ----------
     Раньше каждые 8 мс (128 отсчётов) кусок звука шёл в основной поток страницы и там склеивался и резался — это мешало видео и уроку.
     Теперь основной поток получает только «начал говорить» и готовую фразу (Int16, без копирования). Общий код — window.sdVadSrc (его берёт и box.js). */
  const VAD = n => `class V extends AudioWorkletProcessor{constructor(o){super();const p=(o&&o.processorOptions)||{};this.PRE=p.pre||15;this.END=p.end||36;this.MAXF=p.maxf||750;this.MINS=p.mins||18;this.THR=p.thr||0.008;
this.b=new Float32Array(320);this.bn=0;this.pre=[];this.seg=null;this.q=0;this.loud=0;this.v=0;this.nf=0.004;this.port.onmessage=e=>{const d=e.data||{};if(d.end)this.END=d.end;if(d.flush)this.close()}}
frame(f){let e=0;for(let i=0;i<320;i++)e+=f[i]*f[i];const r=Math.sqrt(e/320),sp=r>Math.max(this.THR,this.nf*3.2);
if(!this.seg){this.nf=this.nf*0.995+Math.min(r,this.nf*4)*0.005;this.pre.push(f);if(this.pre.length>this.PRE)this.pre.shift();this.loud=sp?this.loud+1:0;
if(this.loud>=3){this.seg=this.pre;this.pre=[];this.q=0;this.v=0;this.port.postMessage({t:"start",n:this.seg.length})}return}
this.seg.push(f);if(sp){this.q=0;this.v++}else this.q++;if(this.q>=this.END||this.seg.length>=this.MAXF)this.close()}
close(){const s=this.seg;if(!s)return;this.seg=null;this.loud=0;if(this.v+3<this.MINS){this.port.postMessage({t:"drop"});return}
const p=new Int16Array(s.length*320);let o=0;for(const f of s)for(let i=0;i<320;i++){const x=f[i]<-1?-1:f[i]>1?1:f[i];p[o++]=x<0?x*32768:x*32767}
this.port.postMessage({t:"seg",pcm:p.buffer,voiced:this.v,n:s.length},[p.buffer])}
process(i){const c=i[0]&&i[0][0];if(!c)return true;let k=0;while(k<c.length){const m=Math.min(320-this.bn,c.length-k);this.b.set(c.subarray(k,k+m),this.bn);this.bn+=m;k+=m;if(this.bn===320){this.frame(this.b);this.b=new Float32Array(320);this.bn=0}}return true}}
registerProcessor(${JSON.stringify(n)},V)`;
  window.sdVadSrc = VAD;
  const PRE = 15, END = 36, MAXF = 750, MINS = 18;        // 20 мс; предзахват 0,3 с; конец фразы — 0,72 с тишины; не длиннее 15 с; речи не меньше 0,36 с
  let segCtx = null;
  const endF = () => { const ms = +((((H.model || {}).stu || {})[stuKey()] || {}).end_ms) || 720; return Math.max(END, Math.min(70, Math.round(ms / 20))) };
  /* слова урока (из рамки сайта) — подсказка Whisper; берутся один раз на страницу */
  const VOC = { page: "", list: [], busy: false };
  function vocab() {
    const w = frameWin(); if (!w || !w.siteLkInfo || VOC.busy) return; let pg = ""; try { pg = w.location.pathname } catch (e) { return }
    if (pg === VOC.page) return; VOC.busy = true;
    Promise.resolve(w.siteLkInfo()).then(I => { VOC.page = pg; VOC.list = I && I.list ? I.list.map(x => { try { return w.siteLkShow ? w.siteLkShow(x.w) : x.w } catch (e) { return x.w } }).filter(Boolean).map(String).slice(0, 40) : [] })
      .catch(() => { }).finally(() => { VOC.busy = false });
  }
  function onVad(d) {
    if (!d) return;
    if (d.t === "start") { H.speaking = true; segCtx = Object.assign(ctxNow(), { t0: Date.now() - d.n * 20 }); badge(); return }
    H.speaking = false; badge(); const c = segCtx; segCtx = null;
    if (d.t === "seg" && c) { c.t1 = Date.now(); ship(new Int16Array(d.pcm), c) }
  }
  /* что на экране (play.js sdHearCtx: пункты, ключи, текст страницы) — не чаще раза в 2 с: его спрашивают в начале каждой фразы и ученика, и преподавателя */
  const CX = { at: 0, pg: "", v: null };
  function pageCtx() {
    const w = frameWin(); let pg = ""; try { pg = w.location.pathname } catch (e) { }
    if (CX.v && pg === CX.pg && Date.now() - CX.at < 2000) return CX.v;
    let c = null; try { c = w && w.sdHearCtx ? w.sdHearCtx() : null } catch (e) { }
    CX.at = Date.now(); CX.pg = pg; CX.v = c; return c;
  }
  window.sdHearCtxCached = pageCtx;
  function ctxNow() {
    const w = frameWin(); const c = pageCtx();
    const r = (window.sdMeetRoom && window.sdMeetRoom()) || {}; vocab();
    let pg = ""; try { pg = w.location.pathname } catch (e) { }
    return Object.assign({ stu: stuKey(), room: r.lb || r.code || "", l: "de" }, c || {}, VOC.page && VOC.page === pg && VOC.list.length ? { words: VOC.list } : {});
  }
  const rec = () => !!(H.health && H.health.mode === "rec");     // «слух» v20: на уроке только запись — распознаёт ночь
  async function ship(pcm, c) {
    if (H.busy >= 3) return;                                       // «слух» не успевает — фразу пропускаем, урок важнее
    H.busy++; H.sent++;
    try {
      const hdr = btoa(unescape(encodeURIComponent(JSON.stringify(c))));
      const r = await (await fetch(API + "/hear", { method: "POST", body: pcm.buffer, headers: { "Content-Type": "application/octet-stream", "X-Kern": hdr }, signal: AbortSignal.timeout(rec() ? 10000 : 45000) })).json();
      if (!r || !r.ok || !r.text || !r.id || r.rec) return;      // запись без текста — дальше ничего на уроке не делаем
      await model(); r.fixed = fixText(r.text, c.l, c.stu); r.sus = (((H.model || {}).stu || {})[c.stu] || {}).sus || [];
      const w = frameWin(); let v = null; try { v = w && w.sdHearRes ? w.sdHearRes(r, c) : null } catch (e) { }
      if (v && v.v) fetch(API + "/verdict", { method: "POST", body: JSON.stringify(Object.assign({ id: r.id }, v)) }).catch(() => { });
    } catch (e) { } finally { H.busy-- }
  }
  async function start(track) {
    try {
      H.ac = new AudioContext({ sampleRate: 16000, latencyHint: "playback" });
      await H.ac.audioWorklet.addModule(URL.createObjectURL(new Blob([VAD("kern-vad")], { type: "text/javascript" })));
      H.src = H.ac.createMediaStreamSource(new MediaStream([track]));
      H.end = endF(); H.node = new AudioWorkletNode(H.ac, "kern-vad", { processorOptions: { pre: PRE, end: H.end, maxf: MAXF, mins: MINS, thr: 0.008 } });
      H.node.port.onmessage = e => onVad(e.data);
      const z = H.ac.createGain(); z.gain.value = 0; H.src.connect(H.node); H.node.connect(z); z.connect(H.ac.destination);     // узел должен быть в цепочке до выхода — иначе браузер его не крутит
      if (H.ac.state !== "running") await H.ac.resume().catch(() => { });
      H.track = track; H.run = true; segCtx = null; badge();
      if (!rec()) fetch(API + "/warm", { method: "POST", body: "{}" }).catch(() => { });        // живой режим: «слух» грузит модель заранее
    } catch (e) { stop(); H.err = "cap" }
  }
  function stop() {
    H.run = false; H.speaking = false; segCtx = null;
    try { H.src && H.src.disconnect(); H.node && H.node.disconnect() } catch (e) { }
    try { H.ac && H.ac.close() } catch (e) { }
    H.ac = H.node = H.src = H.track = null; badge();
  }
  async function tick() {
    const s = S(), rs = s.role === "t" && s.live && !s.ended && s.call && s.call.remoteStream, tr = rs && rs.getAudioTracks()[0];
    const want = !!(tr && tr.readyState === "live" && enabled());
    if (want) { const h = await health(); if (!h || !h.ready) { if (H.run) stop(); badge(); return } await model() }
    if (want && (!H.run || H.track !== tr)) { stop(); await start(tr) }
    else if (!want && H.run) stop();
    if (H.run && H.ac && H.ac.state === "suspended") H.ac.resume().catch(() => { });
    if (H.run) { vocab(); const e = endF(); if (H.node && e !== H.end) { H.end = e; H.node.port.postMessage({ end: e }) } }
    badge();
  }
  setInterval(tick, 2000);
  addEventListener("pointerdown", () => { if (H.ac && H.ac.state === "suspended") H.ac.resume().catch(() => { }) }, true);

  /* значок в окне ученика — только у преподавателя */
  function badge() {
    const rem = document.querySelector(".mt-rem"); if (!rem) return; let b = rem.querySelector(".mt-kern");
    const on = enabled() && S().role === "t";
    if (!on) { if (b) b.remove(); return }
    if (!b) { b = document.createElement("span"); b.className = "mt-kern"; b.textContent = "🧠"; rem.appendChild(b) }
    b.classList.toggle("run", H.run); b.classList.toggle("talk", H.run && H.speaking); b.classList.toggle("err", !H.run);
    b.title = H.run ? t("on") : (H.health && !H.health.ready ? t("load") : t("no"));
  }
  const css = document.createElement("style");
  css.textContent = `.mt-kern{position:absolute;left:6px;top:6px;z-index:3;width:24px;height:24px;border-radius:50%;display:grid;place-items:center;font-size:13px;background:rgba(255,255,255,.85);box-shadow:0 1px 4px rgba(0,0,0,.25);pointer-events:auto;cursor:default}
.mt-kern.err{filter:grayscale(1);opacity:.6}.mt-kern.run{box-shadow:0 0 0 2px rgba(115,87,246,.55)}
.mt-kern.talk{animation:mtKern 1s ease-in-out infinite}@keyframes mtKern{50%{box-shadow:0 0 0 5px rgba(115,87,246,.25)}}
.mt-kst{display:block;font-size:12px;color:#6B7790;margin:2px 0 4px}.mt-kst a{color:#7357F6}`;
  document.head.appendChild(css);

  /* строка в ⚙ (meet.js вызывает sdHear.panel() и sdHear.set()) */
  window.sdHear = {
    panel() {
      if (S().role !== "t") return "";
      return `<label class="mt-dvc"><input type="checkbox" data-d="hear"${enabled() ? " checked" : ""}> ${t("on")}</label><small class="mt-kst" data-kst>${t("hint")}</small>`;
    },
    async set(on) { const k = stuKey(); if (k) LS("sd_hear_" + k, on ? "1" : "0"); await tick(); this.status() },
    async status() {
      const e = document.querySelector("[data-kst]"); if (!e) return; const h = await health(true);
      e.innerHTML = (h ? (h.mode === "rec" ? t("rec", h.today.min, h.today.n || 0) : h.ready ? t("ok", h.today.min) : t("load")) : t("no")) + (h ? ` · <a href="${API}/kern" target="_blank" rel="noopener">${t("rev")}</a>` : "") + `<br>${t("hint")}`;
    },
    /* 💭 наводящие слова при говорении (play.js hnAsk): маленькая языковая модель на этом Mac (hear.py /hint). Не зависит от переключателя 🧠:
       сюда приходит только текст, который распознал 📖 у ученика. «Слуха» нет — тихо null, остаются подсказки по правилам. */
    async hint(p) {
      return null;                                                     // 18.12 (решение преподавателя): подсказки ИИ выключены — остаются подсказки по правилам и ключу
      const h = await health(); if (!h) return null;
      try { return await (await fetch(API + "/hint", { method: "POST", body: JSON.stringify(p), signal: AbortSignal.timeout(20000) })).json() } catch (e) { return null }
    },
    /* 15.12 (вечер, 5): 📖 у ученика (распознавание браузера) — что он расслышал, в дневник «слуха» рядом с Whisper (только при включённом 🧠):
       вечером train.py сравнивает и учит поправки для 📖. И обратно: выученные поправки 📖 этого ученика (play.js отправляет их ученику) */
    rdLog(o) {
      if (!H.run || !enabled() || !o || !o.text) return; const r = (window.sdMeetRoom && window.sdMeetRoom()) || {};
      fetch(API + "/rdlog", { method: "POST", body: JSON.stringify({ stu: stuKey(), room: r.lb || r.code || "", l: "de", ex: o.ex || "", text: o.text, c: o.c || 0, at: o.at || Date.now() }) }).catch(() => { });
    },
    async rdMap() {
      const h = await health(); if (!h) return null; const M = await model(), st = ((M.stu || {})[stuKey()] || {}).rd || [], gl = ((M.rd || {}).de) || [];
      const seen = new Set(), out = []; st.concat(gl).forEach(p => { if (p && p[0] && p[1] && p[0] !== p[1] && !seen.has(p[0])) { seen.add(p[0]); out.push([p[0], p[1]]) } });
      return out.slice(0, 80);
    },
    /* 15.12 (вечер, 6): подсказки 💭 — что показано и что ученик потом сказал сам (дневник: data/<день>/<ученик>.hint), выученное вечером и итог за 7 дней */
    hintLog(o) {
      if (!o || !o.w) return; health().then(h => { if (!h) return; const r = (window.sdMeetRoom && window.sdMeetRoom()) || {};
        fetch(API + "/hintlog", { method: "POST", body: JSON.stringify(Object.assign({ stu: stuKey(), room: r.lb || r.code || "", at: Date.now() }, o)) }).catch(() => { }) });
    },
    async hintGood(task) { const h = await health(); if (!h) return []; const M = await model(); return ((M.hints || {})[task] || []).concat(M.hint_good || []).slice(0, 14) },
    async hintStat() { const h = await health(); if (!h) return null; const M = await model(); return (M.hint_stat || {})["7d"] || null },
    /* run — «🧠 слушает и вписывает сам» (play.js: тогда 📖 у ученика только указатель). В режиме записи (v20) 🧠 ничего не вписывает —
       run: false, и 📖, если преподаватель её включит, работает сама, как до 16.12; идёт ли запись — rec */
    st: () => Object.assign({}, H, { run: H.run && !rec(), rec: H.run && rec() }), key: stuKey, tick
  };
})();
