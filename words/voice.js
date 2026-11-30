/* Озвучка: готовые записи нейросетевых голосов — words/audio/<de|en>/<f|m>/<id>.mp3, словарь фраз — audio/<язык>/index.json
   (собирает tools/voice/build.py). Голос выбирается по полу говорящего: f — женский, m — мужской; слова без говорящего — женским.
   Если записи нет (например, свой текст в «Чтиве»), говорит голос браузера, как раньше. */
const VO = { idx: {}, a: null, tok: 0, rate: .92 };            /* .92 — чуть медленнее живой речи, как было у голоса браузера (.9) */
const voKey = s => String(s || "").replace(/<[^>]+>/g, "").replace(/[„“”"«»]/g, "").replace(/\s+/g, " ").trim().toLowerCase();
function voLoad(tl) {
  if (!tl || tl in VO.idx) return; VO.idx[tl] = null;
  fetch(`audio/${tl}/index.json`, { cache: "no-cache" }).then(r => r.ok ? r.json() : {}).catch(() => ({})).then(j => { VO.idx[tl] = j || {} });
}
function voStop() { VO.tok++; if (VO.a) { try { VO.a.pause() } catch (e) { } VO.a = null } }
function shush() { voStop(); try { speechSynthesis.cancel() } catch (e) { } }
/* играет запись фразы; true — запись есть (onend будет вызван в конце), false — записи нет, пусть говорит браузер */
function voPlay(text, tl, g, rate, onend, fb) {
  voLoad(tl); const ix = VO.idx[tl]; if (!ix) return false;
  const id = ix[voKey(text)]; if (!id) return false;
  shush(); const tok = VO.tok, a = new Audio(`audio/${tl}/${g === "m" ? "m" : "f"}/${id}.mp3`); VO.a = a;
  try { a.preservesPitch = true; a.playbackRate = (rate || 1) * VO.rate } catch (e) { }
  let done = false; const fin = () => { if (done) return; done = true; if (tok === VO.tok) { VO.a = null; if (onend) onend() } };
  a.onended = fin; a.onerror = fin; const p = a.play();
  /* браузер не дал играть без нажатия (бывает на iPhone) — пусть говорит его собственный голос */
  if (p && p.catch) p.catch(e => { if (fb && e && e.name === "NotAllowedError" && !done) { done = true; if (tok === VO.tok) VO.a = null; fb() } else fin() });
  return true;
}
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
