/* glog.js — журнал игр тренажёра слов (24.12.2026, преподаватель: «анализ того, как используется тренажёр: какие игры работают лучше, какие интереснее, что изменить»).
   Подключает sprint.html до thaw.js, levels.js и groza.js. Ученик ничего не видит; ничего в играх не меняется.
   Что пишет: какая игра, какое слово, с первого раза или нет, сколько секунд, подсказка, выбрал ли игру сам; начало и конец занятия (прошёл до конца или вышел, на какой игре).
   Зачем: tools/kern_hear/link.py сравнивает игры — в какой слово потом чаще вспоминают (следующая встреча через день и больше), где бросают, что выбирают сами.
   Где лежит: localStorage sd_gl = {v, nick, L}; у вошедшего — облако lx_sd_gl. Без входа — только на устройстве.
   Строка L: [минуты с 1.1.2026, язык, режим, игра, слово, верно с первого раза 1|0, десятые доли секунды, ошибок, пометки]
     режим: gz гроза · gr грім (повторение) · th розморозка · xm праздник · run|passive|revise забег · blitz · st|exam проверка уровня · fg Кузня (игры f_hit, f_vowel … forge.js; в поле слова — v:|n:|r:форма); новые игры Розморозки — foto, fire
     игра с «#» — событие занятия: #go начало (в поле ошибок — сколько слов), #done дошёл до конца, #quit вышел (в поле слова — последняя игра); время — всё занятие
     пометки: h подсказка · c игру выбрал сам · s пропустил · r повторная попытка в том же занятии · iN прошло N дней с прошлого повторения слова */
(() => {
  "use strict";
  if (window.SdGl) return;
  const KEY = "sd_gl", CK = "lx_sd_gl", MAX = 4000, T0 = Date.UTC(2026, 0, 1), GAP = 45000;
  const jp = s => { try { return JSON.parse(s) } catch (e) { return null } }, A = () => { const a = window.siteAcc; return a && a.get && a.get() ? a : null }, nick = () => { const a = A(); return a && a.nick && a.nick() || "" };
  const read = () => { let o = null; try { o = jp(localStorage.getItem(KEY)) } catch (e) { } return o && Array.isArray(o.L) ? o : { v: 1, nick: "", L: [] } };
  const write = o => { try { localStorage.setItem(KEY, JSON.stringify(o)) } catch (e) { } };
  let ses = null, aft = null, pulled = "", busy = null, tm = 0, last = 0;
  /* на одном устройстве вошёл другой ученик — чужой журнал не смешиваем */
  const mine = () => { const o = read(), n = nick(); if (n && o.nick && o.nick !== n) return { v: 1, nick: n, L: [] }; if (n) o.nick = n; return o };
  const merge = (a, b) => { const S = new Set(), out = []; a.concat(b).forEach(x => { const k = JSON.stringify(x); if (!S.has(k)) { S.add(k); out.push(x) } }); return out.sort((x, y) => x[0] - y[0]).slice(-MAX) };
  /* сначала забрать облако (другое устройство), потом писать — иначе затёрли бы */
  function pull() { const a = A(), n = nick(); if (!a) return Promise.resolve(false); if (pulled === n) return Promise.resolve(true); return busy = busy || a.data([CK]).then(d => { busy = null; if (!d) return false; const c = jp(d[CK]), o = mine(); if (c && Array.isArray(c.L)) { o.L = merge(c.L, o.L); write(o) } pulled = n; return true }).catch(() => { busy = null; return false }) }
  function push(now) { clearTimeout(tm); tm = 0; const go = () => { last = Date.now(); pull().then(ok => { const a = A(); if (ok && a) { const o = mine(); if (o.L.length) a.put(CK, { v: 1, L: o.L }) } }) }; const w = now ? 0 : Math.max(0, GAP - (Date.now() - last)); w ? tm = setTimeout(go, w) : go() }
  const mn = () => Math.floor((Date.now() - T0) / 6e4);
  function add(row, now) { try { const o = mine(); o.L.push(row); if (o.L.length > MAX) o.L.splice(0, o.L.length - MAX); write(o); if (A()) push(now) } catch (e) { } }
  window.SdGl = {
    /* начало занятия: режим, язык, сколько слов */
    start(mode, tl, n) { if (ses) this.stop(); aft = null; ses = { mode, tl, t: Date.now(), g: "" }; add([mn(), tl, mode, "#go", "", 1, 0, n || 0, ""]) },
    /* один ответ: g игра, k слово, ok с первого раза, ms, x {e ошибок, h, c, s, r, i} */
    ev(g, k, ok, ms, x) { const s = ses || aft; if (!s) return; x = x || {}; s.g = g; add([mn(), s.tl, s.mode, g, String(k || "").slice(0, 60), ok ? 1 : 0, Math.min(6000, Math.round((ms || 0) / 100)), x.e || 0, (x.h ? "h" : "") + (x.c ? "c" : "") + (x.s ? "s" : "") + (x.r ? "r" : "") + (x.i >= 0 ? "i" + x.i : "")]) },
    done() { const s = ses; this.stop("#done"); aft = s },          // после финиша ещё можно сыграть дополнительную игру — её тоже пишем
    stop(how) { aft = null; if (!ses) return; const s = ses; ses = null; add([mn(), s.tl, s.mode, how || "#quit", s.g, how ? 1 : 0, Math.min(99999, Math.round((Date.now() - s.t) / 100)), 0, ""], true) },
    /* сколько дней прошло с прошлого повторения слова (запись тренажёра r: lt или t) */
    days: r => { const x = r && (r.lt || r.t); return x ? Math.max(0, Math.round((Date.now() - x) / 864e5)) : -1 },
    _: { read, pull, push, merge, ses: () => ses }
  };
  addEventListener("pagehide", () => { if (ses) { const s = ses; ses = null; const o = mine(); o.L.push([mn(), s.tl, s.mode, "#quit", s.g, 0, Math.min(99999, Math.round((Date.now() - s.t) / 100)), 0, "p"]); write(o) } });
  document.addEventListener("visibilitychange", () => { if (document.hidden && A() && tm) push(true) });
  /* прошлое занятие закрыли вместе со страницей — дошлём при следующем заходе */
  setTimeout(() => { if (A() && read().L.length) push(true) }, 6000);
})();
