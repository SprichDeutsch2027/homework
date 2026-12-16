/* Sprich-Kern · «чёрный ящик» урока — в видеоуроке (Sprich Meet) у преподавателя (16.12.2026, по просьбе преподавателя; план «Sprich-Kern на уроках», этап 0).
   Цель — не профиль ученика, а опыт уроков для самой модели: как преподаватель объясняет и исправляет, какие упражнения как идут.
   Пишет на Mac преподавателя (tools/kern_hear/hear.py, 127.0.0.1:9010), никуда больше:
   1) журнал урока — события из рамки урока (play.js → sdBox.ev: что на экране, ответы в пунктах, помощь, 👍/👎, что сказано) → /journal;
   2) речь преподавателя — его микрофон из звонка (S.local), куски по паузам → /tape (расшифровка ночью, когда Mac свободен);
   3) «Итог урока» — после звонка преподаватель за 1–2 минуты голосом говорит, что сработало, что нет → /tape (kind debrief).
   Включено по умолчанию (⚙ «📼 Чёрный ящик урока»), работает, только если «слух» запущен. Ученику ничего не показывается и не отправляется. */
(() => {
  "use strict";
  const API = "http://127.0.0.1:9010";
  const S = () => window.sdMeet || {};
  const LS = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v) } catch (e) { return null } };
  const lang = () => { try { return localStorage.getItem("wr_ui_l") === "ru" ? "ru" : "uk" } catch (e) { return "uk" } };
  const T = {
    ru: { on: "📼 Чёрный ящик урока", hint: "Журнал урока, ваша речь и итог урока — на этот Mac, для обучения Sprich-Kern. Ученику не видно.",
      st: (n, m) => `сегодня: событий ${n}, вашей речи ${m} мин`, off: "слух на этом Mac не запущен — ящик не пишет",
      dTitle: "🎙 Итог урока", dLead: "1–2 минуты голосом: что сработало, что нет, что бы вы поменяли в уроке. Sprich-Kern учится на этом больше всего.",
      rec: "● Записать", stop: "■ Готово", rec2: "Говорите… ", saved: "✓ Итог урока сохранён", fail: "Не удалось сохранить — слух не отвечает", later: "Не сейчас", mic: "Нет доступа к микрофону" },
    uk: { on: "📼 Чорна скринька уроку", hint: "Журнал уроку, ваше мовлення й підсумок уроку — на цей Mac, для навчання Sprich-Kern. Учню не видно.",
      st: (n, m) => `сьогодні: подій ${n}, вашого мовлення ${m} хв`, off: "слух на цьому Mac не запущено — скринька не пише",
      dTitle: "🎙 Підсумок уроку", dLead: "1–2 хвилини голосом: що спрацювало, що ні, що б ви змінили в уроці. Sprich-Kern вчиться на цьому найбільше.",
      rec: "● Записати", stop: "■ Готово", rec2: "Говоріть… ", saved: "✓ Підсумок уроку збережено", fail: "Не вдалося зберегти — слух не відповідає", later: "Не зараз", mic: "Немає доступу до мікрофона" } };
  const t = (k, ...a) => { const v = (T[lang()] || T.uk)[k]; return typeof v === "function" ? v(...a) : v };
  const enabled = () => LS("sd_box") !== "0";
  const B = { ok: false, hAt: 0, q: [], n: 0, flushT: 0, run: false, ac: null, node: null, src: null, track: null, sess: null, live0: 0, pages: new Set(), stats: null };

  const frameWin = () => { const f = document.querySelector("#mt-site"); try { return f && f.contentWindow } catch (e) { return null } };
  function stuKey() {
    try { if (window.sdHear && window.sdHear.key) return window.sdHear.key() } catch (e) { }
    const r = (window.sdMeetRoom && window.sdMeetRoom()) || {}; return String(r.who || r.lb || S().code || "").slice(0, 40);
  }
  const room = () => { const r = (window.sdMeetRoom && window.sdMeetRoom()) || {}; return r.lb || r.code || "" };
  async function health(force) {
    if (!force && Date.now() - B.hAt < 30000) return B.ok; B.hAt = Date.now();
    try { const h = await (await fetch(API + "/health", { cache: "no-store", signal: AbortSignal.timeout(4000) })).json(); B.ok = !!h; B.stats = h && h.box || null } catch (e) { B.ok = false }
    return B.ok;
  }
  const isT = () => S().role === "t";
  const inCall = () => { const s = S(); return isT() && s.live && !s.ended };

  /* ---------- 1. журнал урока ---------- */
  function ev(o) {
    if (!enabled() || !isT() || !B.ok) return;
    if (o && o.page) B.pages.add(o.page);
    B.q.push(o); B.n++; if (B.q.length > 2000) B.q.splice(0, B.q.length - 2000);
    clearTimeout(B.flushT); B.flushT = setTimeout(flush, B.q.length >= 60 ? 50 : 4000);
  }
  async function flush() {
    if (!B.q.length) return; const L = B.q.splice(0, 400);
    try { const r = await fetch(API + "/journal", { method: "POST", body: JSON.stringify({ stu: stuKey(), room: room(), sess: B.sess || "", ev: L }), signal: AbortSignal.timeout(8000) }); if (!r.ok) throw 0 }
    catch (e) { if (B.q.length < 1500) B.q.unshift(...L) }               // «слух» не ответил — попробуем ещё раз со следующими событиями
    if (B.q.length) B.flushT = setTimeout(flush, 5000);
  }
  addEventListener("pagehide", () => { if (!B.q.length) return; try { navigator.sendBeacon && navigator.sendBeacon(API + "/journal", JSON.stringify({ stu: stuKey(), room: room(), sess: B.sess || "", ev: B.q.splice(0) })) } catch (e) { } });

  /* ---------- 2. речь преподавателя: микрофон из звонка → куски по паузам → /tape ---------- */
  const WL = `class K extends AudioWorkletProcessor{process(i){const c=i[0]&&i[0][0];if(c)this.port.postMessage(c.slice(0));return true}}registerProcessor("box-cap",K)`;
  const FR = 320, PRE = 15, END = 45, MAXF = 1500, MINS = 20;          // 20 мс; предзахват 0,3 с; конец куска — 0,9 с тишины; не длиннее 30 с; речи не меньше 0,4 с
  let buf = new Float32Array(0), pre = [], seg = null, quiet = 0, loud = 0, nf = 0.004, segCtx = null, busy = 0;
  function ctxNow() {
    const w = frameWin(); let c = null, pg = ""; try { c = w && w.sdHearCtx ? w.sdHearCtx() : null; pg = w.location.pathname.split("/").slice(-2).join("/") } catch (e) { }
    const o = Object.assign({}, c || {}); delete o.items; delete o.key;  // ключи и пункты — уже в журнале; здесь достаточно, где были
    return Object.assign(o, { stu: stuKey(), room: room(), sess: B.sess || "", page: pg, who: "t", kind: "speech" });
  }
  function frame(f) {
    let e = 0; for (let i = 0; i < f.length; i++) e += f[i] * f[i]; const rms = Math.sqrt(e / f.length);
    const sp = rms > Math.max(0.01, nf * 3.2);
    if (!seg) { nf = nf * 0.995 + Math.min(rms, nf * 4) * 0.005; pre.push(f); if (pre.length > PRE) pre.shift(); loud = sp ? loud + 1 : 0;
      if (loud >= 3) { seg = pre.slice(); pre = []; quiet = 0; segCtx = Object.assign(ctxNow(), { t0: Date.now() - seg.length * 20 }) } return }
    seg.push(f); if (sp) { quiet = 0; seg.voiced = (seg.voiced || 0) + 1 } else quiet++;
    if (quiet >= END || seg.length >= MAXF) { const s_ = seg, c = segCtx; c.t1 = Date.now(); seg = null; loud = 0; if ((s_.voiced || 0) + 3 >= MINS) ship(s_, c) }
  }
  function onSamples(x) { const b = new Float32Array(buf.length + x.length); b.set(buf); b.set(x, buf.length); buf = b; while (buf.length >= FR) { frame(buf.slice(0, FR)); buf = buf.slice(FR) } }
  function pcm16(frames) {
    const n = frames.reduce((a, f) => a + f.length, 0), p = new Int16Array(n); let o = 0;
    frames.forEach(f => { for (let i = 0; i < f.length; i++) { const v = Math.max(-1, Math.min(1, f[i])); p[o++] = v < 0 ? v * 32768 : v * 32767 } }); return p;
  }
  async function ship(frames, c) {
    if (busy >= 4) return; busy++;
    try { const hdr = btoa(unescape(encodeURIComponent(JSON.stringify(c))));
      await fetch(API + "/tape", { method: "POST", body: pcm16(frames).buffer, headers: { "Content-Type": "application/octet-stream", "X-Kern": hdr }, signal: AbortSignal.timeout(20000) }) }
    catch (e) { } finally { busy-- }
  }
  async function capStart(track) {
    try {
      B.ac = new AudioContext({ sampleRate: 16000 });
      await B.ac.audioWorklet.addModule(URL.createObjectURL(new Blob([WL], { type: "text/javascript" })));
      B.src = B.ac.createMediaStreamSource(new MediaStream([track])); B.node = new AudioWorkletNode(B.ac, "box-cap"); B.node.port.onmessage = e => onSamples(e.data);
      const z = B.ac.createGain(); z.gain.value = 0; B.src.connect(B.node); B.node.connect(z); z.connect(B.ac.destination);
      if (B.ac.state !== "running") await B.ac.resume().catch(() => { });
      B.track = track; B.run = true; buf = new Float32Array(0); pre = []; seg = null;
    } catch (e) { capStop() }
  }
  function capStop() {
    if (seg && segCtx && (seg.voiced || 0) + 3 >= MINS) { segCtx.t1 = Date.now(); ship(seg, segCtx) } seg = null;
    B.run = false; try { B.src && B.src.disconnect(); B.node && B.node.disconnect() } catch (e) { } try { B.ac && B.ac.close() } catch (e) { }
    B.ac = B.node = B.src = B.track = null;
  }

  /* ---------- урок начался / кончился ---------- */
  let wasLive = false;
  async function tick() {
    const s = S(), live = inCall();
    if (live && !wasLive) { B.sess = (s.code || "room") + "_" + Date.now().toString(36); B.live0 = Date.now(); B.pages = new Set(); await health(true); if (enabled() && B.ok) ev({ t: Date.now(), ev: "start", room: room(), two: !!s.two }) }
    if (!live && wasLive) { if (enabled() && B.ok) { ev({ t: Date.now(), ev: "end", min: Math.round((Date.now() - B.live0) / 60000) }); flush() } capStop(); if (s.ended && enabled() && B.ok && Date.now() - B.live0 > (+LS("sd_box_min") || 5) * 60000) debrief() }
    wasLive = live;
    if (!live) return;
    const ok = enabled() && await health(), tr = s.local && s.local.getAudioTracks()[0];
    const want = ok && tr && tr.readyState === "live";
    if (want && (!B.run || B.track !== tr)) { capStop(); await capStart(tr) } else if (!want && B.run) capStop();
    if (B.run && B.ac && B.ac.state === "suspended") B.ac.resume().catch(() => { });
    dot();
  }
  setInterval(tick, 2000);
  addEventListener("pointerdown", () => { if (B.ac && B.ac.state === "suspended") B.ac.resume().catch(() => { }) }, true);
  function dot() {                                                        // маленький 📼 в своём окне — только у преподавателя
    const me = document.querySelector(".mt-me"); if (!me) return; let b = me.querySelector(".mt-box");
    const on = inCall() && enabled() && B.ok && B.run;
    if (!on) { if (b) b.remove(); return }
    if (!b) { b = document.createElement("span"); b.className = "mt-box"; b.textContent = "📼"; me.appendChild(b) } b.title = t("on");
  }

  /* ---------- 3. «Итог урока» голосом ---------- */
  function debrief() {
    if (document.querySelector(".mt-debrief")) return;
    const el = document.createElement("div"); el.className = "mt-debrief";
    el.innerHTML = `<b>${t("dTitle")}</b><p>${t("dLead")}</p><div class="mt-db-row"><button type="button" class="mt-db-rec">${t("rec")}</button><button type="button" class="mt-db-no">${t("later")}</button></div><div class="mt-db-st"></div>`;
    document.body.appendChild(el);
    const st = el.querySelector(".mt-db-st"), rb = el.querySelector(".mt-db-rec"); let R = null;
    el.querySelector(".mt-db-no").onclick = () => { if (R) R.stop(true); el.remove() };
    rb.onclick = async () => {
      if (R) return R.stop();
      try { R = await recDebrief(sec => { st.textContent = t("rec2") + Math.floor(sec / 60) + ":" + String(Math.floor(sec % 60)).padStart(2, "0") }) } catch (e) { st.textContent = t("mic"); return }
      rb.textContent = t("stop"); rb.classList.add("on");
      R.done.then(ok => { R = null; rb.remove(); st.textContent = ok ? t("saved") : t("fail"); setTimeout(() => el.remove(), ok ? 2500 : 6000) });
    };
  }
  async function recDebrief(tickFn) {
    const ms = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } });
    const ac = new AudioContext({ sampleRate: 16000 }); await ac.audioWorklet.addModule(URL.createObjectURL(new Blob([WL.replace("box-cap", "box-db")], { type: "text/javascript" })));
    const src = ac.createMediaStreamSource(ms), node = new AudioWorkletNode(ac, "box-db"), z = ac.createGain(); z.gain.value = 0; src.connect(node); node.connect(z); z.connect(ac.destination);
    const F = []; let n = 0; node.port.onmessage = e => { F.push(e.data); n += e.data.length; tickFn(n / 16000); if (n >= 16000 * 150) stop() };
    let res; const done = new Promise(r => res = r); let stopped = false;
    async function stop(cancel) {
      if (stopped) return; stopped = true; try { src.disconnect(); node.disconnect(); ac.close() } catch (e) { } ms.getTracks().forEach(x => x.stop());
      if (cancel || n < 16000 * 2) return res(false);
      const c = { stu: stuKey(), room: room(), sess: B.sess || "", who: "t", kind: "debrief", pages: [...B.pages].slice(0, 12), min: Math.round((Date.now() - B.live0) / 60000), t0: Date.now() - Math.round(n / 16), t1: Date.now() };
      try { const hdr = btoa(unescape(encodeURIComponent(JSON.stringify(c))));
        const r = await fetch(API + "/tape", { method: "POST", body: pcm16(F).buffer, headers: { "Content-Type": "application/octet-stream", "X-Kern": hdr }, signal: AbortSignal.timeout(30000) });
        res(r.ok) } catch (e) { res(false) }
    }
    return { stop, done };
  }

  /* ---------- строка в ⚙ (рядом со «слухом»: hear.js) ---------- */
  function panel() {
    if (!isT()) return ""; const st = B.stats;
    return `<label class="mt-sw"><input type="checkbox" data-box="1"${enabled() ? " checked" : ""}><span>${t("on")}</span></label><span class="mt-kst">${B.ok ? (st ? t("st", st.ev || 0, st.min || 0) : "") : t("off")} · ${t("hint")}</span>`;
  }
  document.addEventListener("change", e => { const x = e.target; if (x && x.matches && x.matches("input[data-box]")) { LS("sd_box", x.checked ? "1" : "0"); if (!x.checked) capStop(); tick() } }, true);
  function hook() {                                                    // hear.js рисует строку «слуха» в ⚙ — добавляем свою следом
    const H = window.sdHear; if (!H || H._box) return !!(H && H._box); const p0 = H.panel; H.panel = function () { return (p0 ? p0.apply(this, arguments) : "") + panel() }; H._box = 1; return true;
  }
  if (!hook()) { const it = setInterval(() => { if (hook()) clearInterval(it) }, 500) }

  const css = document.createElement("style");
  css.textContent = `.mt-box{position:absolute;right:6px;top:6px;z-index:3;font-size:13px;width:22px;height:22px;border-radius:50%;display:grid;place-items:center;background:rgba(255,255,255,.85);box-shadow:0 1px 4px rgba(0,0,0,.25);pointer-events:auto}
.mt-debrief{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:2147483000;width:min(440px,92vw);background:#fff;border-radius:18px;box-shadow:0 10px 40px rgba(20,30,60,.28);padding:16px 18px;font:15px/1.45 "Onest",system-ui,sans-serif;color:#24324F}
.mt-debrief b{font-size:17px}.mt-debrief p{margin:6px 0 12px;color:#4A5672}.mt-db-row{display:flex;gap:10px;flex-wrap:wrap}
.mt-debrief button{border:0;border-radius:12px;padding:10px 16px;font:600 15px "Onest",system-ui,sans-serif;cursor:pointer;background:#EEF1F8;color:#24324F}
.mt-debrief .mt-db-rec{background:#7357F6;color:#fff}.mt-debrief .mt-db-rec.on{background:#D33F49;animation:mtDb 1.2s ease-in-out infinite}@keyframes mtDb{50%{opacity:.75}}
.mt-db-st{margin-top:8px;font-size:13px;color:#6B7790;min-height:1em}`;
  document.head.appendChild(css);

  window.sdBox = { on: () => enabled() && isT() && inCall() && B.ok, ev, flush, debrief, st: () => B };
})();
