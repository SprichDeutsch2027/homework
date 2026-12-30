/* Sprich Deutsch · хранилище озвучки (Cloudflare Worker «sprich-audio» + R2). 24.12.2026, просьба преподавателя: перенести озвучку, сайт упирался в 1 ГБ GitHub Pages.
   GET /words/audio/de/lex/abc.mp3 → запись из R2. Нет в R2 (или вышла новая версия) — воркер сам берёт её из ветки «audio» хранилища GitHub, кладёт в R2 и отдаёт.
   Поэтому заливать ничего не нужно и никаких ключей нет: новая озвучка = коммит в ветку audio + новое число в words/audio/v.txt той же ветки.
   Привязка: R2 bucket «sprich-audio» → переменная AUDIO. Необязательная переменная SRC — откуда брать (по умолчанию ниже).
   Только чтение и только mp3 из words/audio: чужое через воркер не скачать и ничего не записать. GET / — состояние. */
const SRC = "https://raw.githubusercontent.com/SprichDeutsch2027/homework/audio/";
const OK = /^words\/audio\/(?:de|en|pairs)\/[a-z0-9_\/-]{1,80}\.mp3$/i;
/* 30.12.2026: картинки, модели и звуки города — из ветки «bilder» (в сайт GitHub Pages не публикуется), ключ в R2 — «b/<путь>» */
const BSRC = "https://raw.githubusercontent.com/SprichDeutsch2027/homework/bilder/";
const BOK = /^(?:stadt\/(?:o|w|k|p|v|b|d|f)|words\/img|welt)\/[a-z0-9_.\/-]{1,100}\.(webp|png|jpg|glb|mp3|json|bin)$/i;
const TYP = { webp: "image/webp", png: "image/png", jpg: "image/jpeg", glb: "model/gltf-binary", mp3: "audio/mpeg", json: "application/json", bin: "application/octet-stream" };
const H = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "Range", "Access-Control-Expose-Headers": "Content-Length, Content-Range, ETag", "X-Content-Type-Options": "nosniff" };
let VER = "", VAT = 0, BVER = "", BVAT = 0;
async function bversion(src) { if (BVER && Date.now() - BVAT < 3e5) return BVER; BVAT = Date.now(); try { const r = await fetch(src + "v.txt"); if (r.ok) BVER = (await r.text()).trim().slice(0, 40) || BVER } catch (e) { } return BVER }
/* картинка: в R2 → отдаём; нет или вышла новая версия — берём из ветки bilder */
async function bild(req, env, key, typ) {
  const src = env.BSRC || BSRC, V = await bversion(src), k = "b/" + key; let o = null; try { o = await env.AUDIO.get(k) } catch (e) { }
  if (!o || V && (o.customMetadata || {}).v !== V) {
    let r = null; try { r = await fetch(src + key) } catch (e) { }
    if (r && r.ok) { const b = await r.arrayBuffer(); if (b.byteLength && b.byteLength < 25e6) { await env.AUDIO.put(k, b, { httpMetadata: { contentType: TYP[typ] }, customMetadata: { v: V } }); o = await env.AUDIO.get(k) } }
    else if (!o) return no(r && r.status === 404 ? 404 : 502) }
  if (!o) return no(502);
  const h = new Headers({ ...H, "Content-Type": TYP[typ], "Cache-Control": "public, max-age=2592000, stale-while-revalidate=2592000", ETag: o.httpEtag, "Content-Length": String(o.size) });
  if (req.headers.get("If-None-Match") === o.httpEtag) return new Response(null, { status: 304, headers: h });
  return new Response(req.method === "HEAD" ? null : o.body, { headers: h });
}
/* версия озвучки: одна на всех, спрашиваем GitHub не чаще раза в 5 минут; GitHub молчит — остаётся прежняя */
async function version(src) { if (VER && Date.now() - VAT < 3e5) return VER; VAT = Date.now(); try { const r = await fetch(src + "words/audio/v.txt"); if (r.ok) VER = (await r.text()).trim().slice(0, 40) || VER } catch (e) { } return VER }
const no = (s, t) => new Response(t || "", { status: s, headers: { ...H, "Cache-Control": s === 404 ? "public, max-age=300" : "no-store" } });

export default {
  async fetch(req, env, ctx) {
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: { ...H, "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS", "Access-Control-Max-Age": "86400" } });
    if (req.method !== "GET" && req.method !== "HEAD") return no(405);
    const src = env.SRC || SRC, u = new URL(req.url), key = decodeURIComponent(u.pathname.slice(1));
    if (!key && u.searchParams.has("size")) {      // сколько занято в R2: считаем не чаще раза в сутки (итог лежит там же), спрашивает .github/workflows/site-size.yml
      let c = null; try { const o = await env.AUDIO.get("_size.json"); c = o && await o.json() } catch (e) { }
      if (!c || Date.now() - c.at > 72e6) { let n = 0, b = 0, cur; do { const l = await env.AUDIO.list({ limit: 1000, cursor: cur }); l.objects.forEach(x => { n++; b += x.size }); cur = l.truncated ? l.cursor : "" } while (cur); c = { at: Date.now(), n, bytes: b, gb: Math.round(b / 1e7) / 100 }; await env.AUDIO.put("_size.json", JSON.stringify(c)) }
      return new Response(JSON.stringify(c), { headers: { ...H, "Content-Type": "application/json", "Cache-Control": "no-store" } });
    }
    if (!key) return new Response(JSON.stringify({ ok: true, r2: !!env.AUDIO, v: await version(src) }), { headers: { ...H, "Content-Type": "application/json", "Cache-Control": "no-store" } });
    const bm = BOK.exec(key); if (bm && !key.includes("..")) return bild(req, env, key, bm[1].toLowerCase());
    if (!OK.test(key) || key.includes("..")) return no(404);
    const V = await version(src), rg = /^bytes=(\d*)-(\d*)$/.exec(req.headers.get("Range") || ""), opt = () => rg && (rg[1] || rg[2]) ? { range: rg[1] ? { offset: +rg[1], ...(rg[2] ? { length: +rg[2] - +rg[1] + 1 } : {}) } : { suffix: +rg[2] } } : {};
    let o = null; try { o = await env.AUDIO.get(key, opt()) } catch (e) { o = await env.AUDIO.get(key).catch(() => null) }
    if (!o || V && (o.customMetadata || {}).v !== V) {      // нет записи или она от прошлой версии
      let r = null; try { r = await fetch(src + key) } catch (e) { }
      if (r && r.ok) { const b = await r.arrayBuffer(); if (b.byteLength > 200 && b.byteLength < 5e6) { await env.AUDIO.put(key, b, { httpMetadata: { contentType: "audio/mpeg" }, customMetadata: { v: V } }); try { o = await env.AUDIO.get(key, opt()) } catch (e) { o = await env.AUDIO.get(key) } } }
      else if (!o) return no(r && r.status === 404 ? 404 : 502) }
    if (!o) return no(502);
    const h = new Headers({ ...H, "Content-Type": "audio/mpeg", "Accept-Ranges": "bytes", "Cache-Control": "public, max-age=604800, stale-while-revalidate=2592000", ETag: o.httpEtag });
    if (req.headers.get("If-None-Match") === o.httpEtag) return new Response(null, { status: 304, headers: h });
    const R = o.range, off = R ? ("suffix" in R && R.suffix != null ? Math.max(0, o.size - R.suffix) : R.offset || 0) : 0, len = R ? (R.length != null ? Math.min(R.length, o.size - off) : o.size - off) : o.size, part = rg && len < o.size || rg && rg[1] === "0" && !rg[2];
    h.set("Content-Length", String(rg ? len : o.size)); if (rg) h.set("Content-Range", "bytes " + off + "-" + (off + len - 1) + "/" + o.size);
    return new Response(req.method === "HEAD" ? null : o.body, { status: rg ? 206 : 200, headers: h });
  }
};
