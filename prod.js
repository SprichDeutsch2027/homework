/* 🏮 Честное «вживаю» (27.12.2026). Слово считается активным, когда ученик сам употребил его три раза: в разные дни, в разных предложениях и хотя бы раз вслух.
   window.SdProd: add(r, {now, ctx, voice}) — записать удачное употребление; lamps(r) — 0…3 фонаря; state(r, now, recall) — "no" | "on" | "fade".
   r.pr = [[день, предложение, 1 — вслух], …] (последние 8). Старая отметка r.ac считается одним днём: с неё начинается первый фонарь.
   Без микрофона третий фонарь зажигается за четвёртый день — иначе слово никогда не станет активным. */
(function (root) {
  "use strict";
  const DAY = 864e5, dayN = t => { const d = new Date(t - 144e5); return Math.round(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / DAY) };
  const hash = s => { let h = 5381; for (const c of String(s || "")) h = (h * 33 ^ c.codePointAt(0)) >>> 0; return h.toString(36) };
  const list = r => (r && r.pr && r.pr.length ? r.pr : r && r.ac ? [[dayN(r.ac), "", 0]] : []);
  function add(r, o) { const n = o.now || Date.now(); const L = list(r).slice(), d = dayN(n), h = hash(o.ctx), v = o.voice ? 1 : 0, T = L.filter(x => x[0] === d), same = T.find(x => x[1] === h); r.ac = n;
    /* в день храним не больше двух употреблений — иначе один длинный вечер вытеснит из восьми мест прошлые дни */
    if (same) { if (v) same[2] = 1 } else if (T.length < 2) L.push([d, h, v]); else if (v && !T.some(x => x[2])) L[L.length - 1] = [d, h, v]; r.pr = L.slice(-8); return lamps(r) }
  function lamps(r) { const L = list(r), d = new Set(L.map(x => x[0])).size, c = new Set(L.map(x => x[1])).size, v = L.some(x => x[2]); return !d ? 0 : d >= 3 && c >= 3 && v || d >= 4 && c >= 3 ? 3 : d >= 2 && c >= 2 ? 2 : 1 }
  /* что ещё нужно: "day" — другой день, "ctx" — другое предложение, "voice" — вслух */
  function need(r) { const L = list(r), out = []; if (lamps(r) === 3) return out; if (new Set(L.map(x => x[0])).size < 3) out.push("day"); if (new Set(L.map(x => x[1])).size < 3) out.push("ctx"); if (!L.some(x => x[2])) out.push("voice"); return out }
  const state = (r, now, recall) => lamps(r) < 3 ? "no" : recall === undefined || recall >= .75 ? "on" : "fade";
  const api = { add, lamps, need, state, dayN, hash };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.SdProd = api;
})(typeof window !== "undefined" ? window : globalThis);
