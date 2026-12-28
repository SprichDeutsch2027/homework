/* Озвучка: готовые записи нейросетевых голосов — words/audio/<de|en>/<f|m>/<id>.mp3, словарь фраз — audio/<язык>/index.json
   (собирает tools/voice/build.py). Голос выбирается по полу говорящего: f — женский, m — мужской; слова без говорящего — женским.
   Слова словаря A1–B2 — audio/<язык>/lex/<хеш>.mp3 (tools/voice/lex.py). Если записи нет, говорит лучший из голосов браузера (voBest). */
const VO = { idx: {}, a: null, tok: 0, rate: .92 };            /* .92 — чуть медленнее живой речи, как было у голоса браузера (.9) */
const voKey = s => String(s || "").replace(/<[^>]+>/g, "").replace(/[„“”"«»]/g, "").replace(/\s+/g, " ").trim().toLowerCase();
/* 24.12: записи — в хранилище Cloudflare (tools/audio); адрес — audio/host.json {u}, пусто или молчит — рядом с сайтом */
/* 25.12: копий de/en на сайте больше нет; запасной путь — ветка audio на GitHub (host.json {b}) */
VO.host = ""; VO.bk = ""; VO.hostBad = 0; VO.v5 = {}; fetch("audio/host.json").then(r => r.ok ? r.json() : null).then(j => { if (j && /^https:\/\//.test(j.u || "")) { VO.host = j.u.replace(/\/?$/, "/") + "words/"; VO.hv = j.v ? "?v=" + j.v : ""; if (/^https:\/\//.test(j.b || "")) VO.bk = j.b.replace(/\/?$/, "/") + "words/" } }).catch(() => { });
function voLoad(tl) {
  if (!tl || tl in VO.idx) return; VO.idx[tl] = null; fetch(`audio/${tl}/v5.json`).then(r => r.ok ? r.json() : []).then(j => { VO.v5[tl] = new Set(j) }).catch(() => { });      // новый голос — без замедления
  fetch(`audio/${tl}/index.json`).then(r => r.ok ? r.json() : {}).catch(() => ({})).then(j => { VO.idx[tl] = j || {} });
}
function voStop() { VO.tok++; if (VO.a) { try { VO.a.pause() } catch (e) { } VO.a = null } }
function shush() { voStop(); try { speechSynthesis.cancel() } catch (e) { } }
/* хеш ключа → имя файла записи словаря (audio/<язык>/lex/<хеш>.mp3; тот же cyrb53 — в tools/voice/lex.py) */
function voH(str) {
  let h1 = 0xdeadbeef, h2 = 0x41c6ce57;
  for (let i = 0; i < str.length; i++) { const c = str.charCodeAt(i); h1 = Math.imul(h1 ^ c, 2654435761); h2 = Math.imul(h2 ^ c, 1597334677) }
  h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507) ^ Math.imul(h2 ^ (h2 >>> 13), 3266489909);
  h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507) ^ Math.imul(h1 ^ (h1 >>> 13), 3266489909);
  return (4294967296 * (2097151 & h2) + (h1 >>> 0)).toString(36);
}
VO.nv = /\/(f|m|lex)\/[^/]+$/;     // папки с новым голосом (v5, 24.12): играют на своей скорости — преподаватель принял их без замедления
VO.miss = new Set();          // слова, для которых записи словаря нет (не спрашиваем сервер второй раз)
/* играет запись фразы; true — запись есть (onend будет вызван в конце), false — записи нет, пусть говорит браузер.
   Сначала записи тем (index.json, голос по полу), потом — записи слов словаря A1–B2 (audio/<язык>/lex/, женский голос):
   так нормально звучат и «Мои слова» из корзинки, и слова Чтива. Нет файла — fb() (голос браузера). */
function voPlay(text, tl, g, rate, onend, fb) {
  voLoad(tl); const ix = VO.idx[tl]; if (!ix) return false;
  const k = voKey(text), id = ix[k];
  let url = id ? `audio/${tl}/${g === "m" ? "m" : "f"}/${id}.mp3` : null, lex = false;
  if (!url) { if (!k || k.length > 40 || k.split(" ").length > 3 || /[0-9]/.test(k) || VO.miss.has(tl + k)) return false;
    url = `audio/${tl}/lex/${voH(k)}.mp3`; lex = true }
  shush(); let far = VO.host && VO.hostBad < 3 ? VO.host + url + (VO.hv || "") : ""; const tok = VO.tok, loc = VO.bk + url, a = VO.el || new Audio(); a.src = far || loc; VO.a = a;      // VO.el — один плеер на весь диалог (28.12): iPhone не даёт запускать новый без нажатия
  try { a.preservesPitch = true; a.playbackRate = (rate || 1) * (VO.nv.test(url) ? 1 : VO.rate); if ((VO.v5[tl] || new Set()).has(url.slice(7 + tl.length, -4))) a.playbackRate = rate || 1 } catch (e) { }
  let done = false, started = false, sw = false; const fin = () => { if (done) return; done = true; if (tok === VO.tok) { VO.a = null; if (onend) onend() } };
  a.onplaying = () => { started = true; if (far) VO.hostBad = 0; else if (sw) { sw = false; VO.hostBad++ } };
  const near = () => { if (!far || started || done || tok !== VO.tok) return false; far = ""; sw = true; const pr = a.playbackRate; a.src = loc; try { a.playbackRate = pr } catch (e) { } const q = a.play(); if (q && q.catch) q.catch(e => { if (e && e.name !== "AbortError" && !lex && !a.error) fin() }); return true };
  a.onended = fin;
  /* без сети (приложение офлайн, §64) запись не скачать — говорит голос браузера, а не тишина */
  a.onerror = () => { if (near()) return; if ((lex || navigator.onLine === false) && !started) { if (lex) { VO.miss.add(tl + k) } if (!done && tok === VO.tok) { done = true; VO.a = null; if (fb) fb(); else if (onend) onend() } } else fin() };
  const f0 = far, p = a.play();
  /* браузер не дал играть без нажатия (бывает на iPhone) — пусть говорит его собственный голос */
  if (p && p.catch) p.catch(e => { if (f0 && (f0 !== far || e && e.name !== "NotAllowedError")) return; if (fb && e && e.name === "NotAllowedError" && !done) { done = true; if (tok === VO.tok) VO.a = null; fb() } else if (!lex) fin() });
  return true;
}
/* загрузить запись фразы заранее, чтобы сеть не растягивала паузу перед следующей репликой диалога (28.12) */
function voPre(text, tl, g) {
  const id = VO.idx[tl] && VO.idx[tl][voKey(text)]; if (!id || !VO.host || VO.hostBad >= 3) return;
  try { fetch(`${VO.host}audio/${tl}/${g === "m" ? "m" : "f"}/${id}.mp3${VO.hv || ""}`, { mode: "no-cors" }).catch(() => { }) } catch (e) { }
}
/* голос браузера, когда записи нет: самый живой из установленных (Natural/Neural/Online у Edge, Enhanced/Premium у Apple, Google у Chrome),
   а не первый попавшийся — первым часто стоит «роботский» компактный голос */
function voBest(tl) {
  try {
    const vs = speechSynthesis.getVoices().filter(v => v.lang.toLowerCase().replace("_", "-").startsWith(tl === "en" ? "en" : "de"));
    if (!vs.length) return null;
    const sc = v => { const n = v.name, l = v.lang.toLowerCase().replace("_", "-"); let s = 0;
      if (/natural|neural|online/i.test(n)) s += 50;
      if (/premium|enhanced|verbessert|erweitert|siri/i.test(n)) s += 40;
      if (/google/i.test(n)) s += 30;
      if (/espeak|compact|kompakt|robot|novelty|whisper|bad news|bells|boing|bubbles|cellos|zarvox|trinoids|jester|organ|superstar|albert|fred|junior|ralph/i.test(n)) s -= 60;
      if (tl === "en" ? l === "en-us" : l === "de-de") s += 8;
      if (/female|anna|katja|amala|seraphina|vicky|helena|petra|marlene|samantha|ava|allison|jenny|aria|emma|zira/i.test(n)) s += 3;
      if (!v.localService) s += 2;
      return s };
    return vs.sort((a, b) => sc(b) - sc(a))[0];
  } catch (e) { return null }
}
try { speechSynthesis.getVoices(); speechSynthesis.onvoiceschanged = () => { } } catch (e) { }   // Chrome отдаёт список голосов не сразу
/* пол говорящего по ключу героя или персонажа семьи */
function voSex(who) {
  try {
    if (typeof FG === "object" && FG[who]) return FG[who];
    const h = (D.heroes.heroes || []).find(x => x.key === who); if (h && h.g) return h.g;
    const c = D.heroes.chars && D.heroes.chars[who]; if (c && c.g) return c.g;
    if (typeof gsex === "function") { const g = gsex(who); if (g === "f" || g === "m") return g }
  } catch (e) { }
  return "f";
}
