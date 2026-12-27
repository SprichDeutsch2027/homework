/* Sprich Deutsch · озвучка слов и предложений вне тренажёра тем (23.12.2026, преподаватель: «проследи, чтоб озвучка слов и предложений была хорошей»).
   window.SiteSay.say(текст, {tl, g, after, rate}) → Promise (конец звука). Порядок:
     1) words/audio/<язык>/ex/<cyrb53>.mp3 — слова пути с артиклем и предложения банка примеров (список — ex.json; tools/voice/exs.py);
     2) записи тем (index.json, женский / мужской голос);  3) записи словаря lex/ — само слово, потом без артикля («der Vertrag» → «Vertrag»);
     4) лучший голос браузера. Раньше «der Vertrag» искали только целиком, не находили и включали голос браузера.
   after: true — дождаться, пока договорит предыдущее (слово → предложение). Тот же текст ещё раз в течение 6 с — медленнее.
   has(tl, текст) — есть ли запись (после ready); voice(tl) — есть ли голос браузера; busy() — сейчас говорит; stop(). */
(function () {
  "use strict";
  if (window.SiteSay) return;
  const BASE = (document.currentScript && document.currentScript.src || "").replace(/say\.js.*$/, ""), A = BASE + "words/audio/", ART = /^(der|die|das|the|to|an?)\s+/i, IX = {}, EX = {}, V5 = {}, RD = {}, miss = new Set();
  const key = s => String(s || "").replace(/<[^>]+>/g, "").replace(/[„“”"«»]/g, "").replace(/\s+/g, " ").trim().toLowerCase();
  function voH(str) { let h1 = 0xdeadbeef, h2 = 0x41c6ce57; for (let i = 0; i < str.length; i++) { const c = str.charCodeAt(i); h1 = Math.imul(h1 ^ c, 2654435761); h2 = Math.imul(h2 ^ c, 1597334677) }
    h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909); h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909); return (4294967296 * (2097151 & h2) + (h1 >>> 0)).toString(36) }
  /* 24.12: записи — в хранилище Cloudflare (tools/audio), адрес — words/audio/host.json {u}; пусто или хранилище молчит — рядом с сайтом, как раньше */
  /* 25.12: копий de/en на сайте больше нет; запасной путь — ветка audio на GitHub (host.json {b}) */
  let HOST = "", HV = "", BK = "", hostBad = 0; const hostP = fetch(A + "host.json").then(r => r.ok ? r.json() : null).then(j => { HOST = j && /^https:\/\//.test(j.u || "") ? j.u.replace(/\/?$/, "/") : ""; HV = j && j.v ? "?v=" + j.v : ""; BK = j && /^https:\/\//.test(j.b || "") ? j.b.replace(/\/?$/, "/") : "" }).catch(() => { });
  const far = u => HOST && hostBad < 3 && u.startsWith(BASE) ? HOST + u.slice(BASE.length) + HV : "", near = u => BK && u.startsWith(BASE) ? BK + u.slice(BASE.length) : u;
  const ready = tl => RD[tl] || (RD[tl] = Promise.all([hostP].concat(["index", "ex", "v5"].map(f => fetch(`${A}${tl}/${f}.json`).then(r => r.ok ? r.json() : null).catch(() => null)))).then(([, i, e, v]) => { IX[tl] = i || {}; EX[tl] = new Set(e || []); V5[tl] = new Set(v || []); if (!i && !e) delete RD[tl] }));
  /* адреса записей по порядку; g — "f" / "m", без него предложения чередуются по тексту */
  function urls(tl, text, g) { const k = key(text), h = voH(k), out = []; if (!k) return out; const id = (IX[tl] || {})[k], w = k.split(" ").length; if ((EX[tl] || new Set()).has(h)) out.push(`${A}${tl}/ex/${h}.mp3`);
    if (id) out.push(`${A}${tl}/${g || (w > 3 && parseInt(h.slice(-1), 36) % 2 ? "m" : "f")}/${id}.mp3`);
    if (w < 4 && k.length < 41 && !/[0-9.!?]/.test(k)) { out.push(`${A}${tl}/lex/${h}.mp3`); const b = k.replace(ART, ""); if (b !== k) { const j = (IX[tl] || {})[b]; if (j) out.push(`${A}${tl}/f/${j}.mp3`); out.push(`${A}${tl}/lex/${voH(b)}.mp3`) } } return out.filter(u => !miss.has(u) && !BAD.includes(u.slice(A.length))) }
  /* 24.12: ученик пометил запись «погано звучить» — на его устройстве берём следующую (запись словаря или голос браузера) */
  const NV = /\/(f|m|lex)\/[^/]+$/;      // папки с новым голосом (v5, 24.12) — без замедления
  let BAD = []; try { BAD = JSON.parse(localStorage.getItem("sd_qc_s") || "[]") || [] } catch (e) { }
  const bad = (tl, text) => { const u = urls(tl, text)[0]; if (!u) return; BAD.push(u.slice(A.length)); BAD = BAD.slice(-400); try { localStorage.setItem("sd_qc_s", JSON.stringify(BAD)) } catch (e) { } };
  const has = (tl, text) => { const k = key(text); return !!((IX[tl] || {})[k] || (EX[tl] && EX[tl].has(voH(k)))) };
  function best(tl) { try { const vs = speechSynthesis.getVoices().filter(v => v.lang.toLowerCase().replace("_", "-").startsWith(tl)); const sc = v => { const n = v.name, l = v.lang.toLowerCase().replace("_", "-"); let s = 0;
      if (/natural|neural|online/i.test(n)) s += 50; if (/premium|enhanced|verbessert|erweitert|siri/i.test(n)) s += 40; if (/google/i.test(n)) s += 30; if (l === (tl === "en" ? "en-us" : "de-de")) s += 8; if (/anna|katja|amala|seraphina|vicky|helena|petra|marlene|samantha|ava|allison|jenny|aria|emma|zira/i.test(n)) s += 6; if (!v.localService) s += 2;
      /* у Apple в каждом языке есть «шуточные» голоса (Eddy, Flo, Oma, Opa, Rocko…) — звучат как робот */
      if (/espeak|compact|kompakt|robot|novelty|whisper|bad news|bells|boing|bubbles|cellos|zarvox|trinoids|jester|organ|superstar|albert|fred|junior|ralph|eddy|flo\b|grandma|grandpa|\boma\b|\bopa\b|reed|rocko|sandy|shelley/i.test(n)) s -= 60; return s }; return vs.sort((a, b) => sc(b) - sc(a))[0] || null } catch (e) { return null } }
  const au = new Audio(); au.preload = "auto"; let tok = 0, cur = null, utt = null, last = "", lastAt = 0, on = 0;
  /* первое нажатие «открывает» звук: Safari разрешает плееру играть позже без нажатия, только если он уже играл */
  const SIL = "data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YQAAAAA=";
  function unlock() { if (on) return; on = 1; try { au.src = SIL; const p = au.play(); p && p.catch(() => { on = 0 }) } catch (e) { on = 0 } try { speechSynthesis.getVoices(); const u = new SpeechSynthesisUtterance(" "); u.volume = 0; speechSynthesis.speak(u) } catch (e) { } }
  function stop() { tok++; try { au.pause() } catch (e) { } try { if (utt) speechSynthesis.cancel() } catch (e) { } utt = null; if (cur) { const c = cur; cur = null; c() } }
  function speak(tl, text, rate, me, end) { try { const u = utt = new SpeechSynthesisUtterance(text), v = best(tl); u.lang = tl === "en" ? "en-US" : "de-DE"; if (v) u.voice = v; u.rate = .9 * rate; let t = setTimeout(end, 1800 + text.length * 130 / rate); u.onend = u.onerror = () => { clearTimeout(t); if (me === tok) { utt = null; end() } };
      /* Chrome глотает фразу, если говорить сразу после cancel() */ speechSynthesis.cancel(); setTimeout(() => { if (me === tok) speechSynthesis.speak(u) }, 60) } catch (e) { end() } }
  function run(text, o, slow) { stop(); const me = tok, tl = o.tl || "de", rate = (o.rate || 1) * (slow ? .72 : 1); return new Promise(res => { let fin = false; const end = () => { if (fin) return; fin = true; if (me === tok) cur = null; res() }; cur = end;
      const L = urls(tl, text, o.g), go = () => { if (me !== tok) return end(); const u = L.shift(); if (!u) return speak(tl, String(text).replace(/\s+/g, " ").trim(), rate, me, end); let ok = false, nx = false, rm = far(u), sw = false; const bad = () => { if (rm && !ok && !nx && me === tok) { rm = ""; sw = true; au.src = near(u); const q = au.play(); q && q.catch(e => { if (me === tok && !ok && e && e.name !== "AbortError") bad() }); return } if (!ok && !nx && me === tok) { nx = true; if (navigator.onLine !== false) miss.add(u); go() } };
        au.onplaying = () => { ok = true; if (rm) hostBad = 0; else if (sw) { sw = false; hostBad++ } }; au.onended = () => { if (me === tok) end() }; au.onerror = bad; au.src = rm || near(u); try { au.preservesPitch = true; const nv = NV.test(u); au.defaultPlaybackRate = au.playbackRate = (nv ? 1 : key(text).split(" ").length > 3 ? .88 : .95) * rate;
          /* записи предложений разной скорости (бывает 25 букв в секунду): быстрые замедляем сильнее, неторопливые не трогаем */
          const len = key(text).length; au.onloadedmetadata = !nv && len > 18 && key(text).split(" ").length > 3 ? () => { if (me === tok && au.duration > .3 && au.duration < 60) au.playbackRate = Math.min(1, Math.max(.74, au.duration / len / .062)) * rate } : null;
          /* 25.12: записи новым голосом (words/audio/<язык>/v5.json, tools/voice/best_apply.py) — на своей скорости: так его принял преподаватель */
          if ((V5[tl] || new Set()).has(u.slice(A.length + tl.length + 1, -4))) { au.defaultPlaybackRate = au.playbackRate = rate; au.onloadedmetadata = null } } catch (e) { }
        const r0 = rm, p = au.play(); p && p.catch(e => { if (me !== tok || ok || r0 !== rm) return; if (e && e.name === "NotAllowedError") { nx = true; L.length = 0; go() } else if (e && e.name !== "AbortError") bad() }) }; go() }) }
  let q = Promise.resolve();
  function say(text, o) { o = o || {}; text = String(text || "").replace(/\s\/[^\/]{2,}\/(?=\s|$).*$/, "").trim(); /* 27.12: транскрипцию не читаем */ if (!text) return Promise.resolve(); if (!on) unlock(); const slow = !o.auto && key(text) === last && Date.now() - lastAt < 6000 && !o.after; last = slow ? "" : key(text); lastAt = Date.now(); const me = ++qn;
    if (o.after && cur) { const w = new Promise(r => { const c = cur; cur = () => { c(); r() }; const t0 = Date.now(), i = setInterval(() => { if (!cur || Date.now() - t0 > 4000) { clearInterval(i); r() } }, 80) }); return q = w.then(() => new Promise(r => setTimeout(r, 160))).then(() => me === qn ? run(text, o, false) : 0) }
    const f = () => me === qn ? run(text, o, slow) : 0; return IX[o.tl || "de"] ? f() : Promise.race([ready(o.tl || "de"), new Promise(r => setTimeout(r, 1500))]).then(f) }
  let qn = 0;
  /* подгрузить записи заранее (следующие задания) */
  const pre = (tl, list) => { const c = navigator.connection; if (c && (c.saveData || /2g/.test(c.effectiveType || ""))) return; (list || []).forEach(s => { const u = has(tl, s) && urls(tl, s)[0]; if (u) fetch(far(u) || near(u)).catch(() => { }) }) };
  try { speechSynthesis.getVoices() } catch (e) { }
  window.SiteSay = { bad, say, stop: () => { qn++; stop() }, ready, has, best, unlock, pre, busy: () => !!cur, voice: tl => !!best(tl), _: { urls, voH, key } };
})();
