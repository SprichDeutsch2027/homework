/* Sprich Deutsch · свой языковой сервер (Cloudflare Worker). Разбирает предложения, которых нет в готовых разборах сайта.
   Сайт (sx.js) шлёт POST {type: "sx", s: "<предложение>", tl: "de"|"en"} — ответ в том же формате, что words/data/sx (tools/sx/INSTRUCTIONS.md):
   {s, lv, tr:{ru,uk}, ch:[{t,r,c?}], why:{ru:[],uk:[]}, var:[{k,s,ru,uk}], gr:[id темы], ex:[…]}.
   Каждое предложение разбирается один раз — дальше ответ из кэша (KV) мгновенно и бесплатно.
   Модель: если задан секрет ANTHROPIC_API_KEY — Claude (по умолчанию claude-haiku-5-5, переменная CLAUDE_MODEL);
   иначе — бесплатная модель Cloudflare Workers AI (переменная CF_MODEL — одна или несколько через запятую, по умолчанию
   @cf/mistralai/mistral-small-3.1-24b-instruct, запасная @cf/openai/gpt-oss-120b; вторая попытка и снятая модель — следующая).
   Проверка модели преподавателем: POST {type:"sx", s, tl, key:<FLAG_KEY>, model:"@cf/…"} — без кэша и лимита.
   Лимит новых разборов — DAILY_LIMIT в сутки на адрес (по умолчанию 200); из кэша — без лимита. Развернуть — tools/api/README.md.
   Пометки «⚑ неверно» (POST {type: "flag", s, tl, part, note}) копятся в KV (flag:…), список — GET ?flags=<FLAG_KEY> (переменная FLAG_KEY);
   по ним правим правила и эталоны движка (ПЛАН_свой_языковой_движок, шаг 0). Флаг NO_AI=1 — не спрашивать модель вовсе (только кэш). */
const GRAM = {
  de: "sein praesens fragen haben artikel plural akkusativ negation possessiv modal trennbar zeit imperativ vokalwechsel dativ perfekt weil pronomen reflexiv wechselpraep war_hatte komparativ adj_ein konnektoren adj_der wenn_als indirekt relativ passiv praeteritum konj2 zu_inf genitiv verb_praep futur plusquam passiv2 konj2_verg zweiteilig n_dekl konj1 partizip nominal partikeln",
  en: "tobe presentsimple do articles plurals can thereis possess continuous time pronouns past compare pastirr future quant freq place presperf pp_past pastcont obligation cond1 cond2 passive relative gerund used_to phrasal tags reported cond3 ppc deduction wish causative inversion mixed" };
const PROMPT = (tl) => `Ты — преподаватель ${tl === "de" ? "немецкого" : "английского (американский вариант)"} для взрослых, чей родной язык украинский или русский.
Ученик выделил предложение. Верни ТОЛЬКО JSON-объект без пояснений:
{"lv":"B1","tr":{"ru":"перевод","uk":"переклад"},
 "ch":[{"t":"блок слов","r":"роль"},…],
 "why":{"ru":["2–4 пункта: почему слова стоят в таком порядке"],"uk":["те же пункты по-украински"]},
 "var":[{"k":"simple|complex|other","s":"вариант на ${tl === "de" ? "немецком" : "английском"}","ru":"перевод","uk":"переклад"}],
 "gr":["id тем грамматики"],
 "ex":[{"t":"gap","q":"новое предложение с ___","a":"ответ","ru":"перевод","uk":"переклад"},
       {"t":"pick","q":"… ___ …","o":["вариант","вариант","вариант"],"a":0,"ru":"правило коротко","uk":"правило коротко"},
       {"t":"order","w":["перемешанные","блоки","нового предложения"],"a":"правильное предложение","ru":"перевод","uk":"переклад"}]}
Правила: ch — блоки (члены предложения), вместе дают ровно исходный текст; пунктуация — отдельные блоки с r "P".
Роли: K связка (und/aber/and/but), W вопросительное слово, S подлежащее, V спрягаемый (вспомогательный) глагол, E вторая часть глагола
(инфинитив, причастие, отделяемая приставка; в англ. — основной глагол после вспомогательного), O дополнение, T когда, C почему, M как, L где/куда,
N nicht/not, B подчинительный союз или относительное местоимение, X прочее, P пунктуация; блоки придаточного — с "c":1.
why — конкретно про это предложение (место глагола, рамка, глагол в конце придаточного, инверсия, TeKaMoLo, nicht; в англ. — SVO, do-support).
var — 2–3 правильных естественных варианта того же смысла: simple (проще), complex (сложнее), other (иначе).
gr — 1–4 id только из списка: ${GRAM[tl]}.
ex — 3–4 упражнения на ту же грамматику с НОВЫМИ предложениями; обязательно order и gap или pick.
lv — ОДИН уровень: A1, A2, B1, B2 или C1. Знаки препинания — отдельные блоки, точка в конце тоже.
ru — только русский, uk — только украинский. Если это не предложение (обрывок) — верни {"skip":"frag"}.`;

const CORS = origin => ({ "Access-Control-Allow-Origin": origin || "*", "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type", "Vary": "Origin" });
const key = s => s.toLowerCase().replace(/’/g, "'").replace(/[^0-9a-zäöüßà-ÿ']+/g, " ").replace(/\s+/g, " ").trim();
async function sha(s) { const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)); return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("").slice(0, 32) }

function check(o, s, tl) {                // проверяет и чинит мелочи: уровень, точка в конце, темы, упражнения
  if (!o || typeof o !== "object") return "не объект";
  if (o.skip) return "";
  for (const k of ["tr", "ch", "why", "var"]) if (!o[k]) return "нет " + k;
  if (!Array.isArray(o.ch) || !o.ch.every(c => c && typeof c.t === "string" && c.t.trim())) return "блоки";
  const words = x => x.replace(/[.,!?;:…"„“”«»()–—-]+/g, " ").replace(/\s+/g, " ").trim().toLowerCase();
  if (words(o.ch.map(c => c.t).join(" ")) !== words(s)) return "блоки не складываются";
  const end = (s.trim().match(/[.!?…]+$/) || [""])[0], last = o.ch[o.ch.length - 1].t.trim();
  if (end && last !== end) o.ch.push({ t: end, r: "P" });
  o.ch.forEach(c => { if (/^[.,!?;:…]+$/.test(c.t.trim())) c.r = "P" });
  if (typeof o.tr.ru !== "string" || typeof o.tr.uk !== "string") return "нет перевода";
  if (/[іїєґ]/i.test(o.tr.ru) || /[ыэъё]/i.test(o.tr.uk)) return "языки перепутаны";
  const L = String(o.lv || "").toUpperCase().match(/[ABC][12]/g) || [], ord = ["A1", "A2", "B1", "B2", "C1", "C2"];
  if (L.length === 1 || (L.length === 2 && ord.indexOf(L[1]) - ord.indexOf(L[0]) === 1)) o.lv = L[L.length - 1]; else delete o.lv;
  const ok = GRAM[tl].split(" ");
  o.gr = (Array.isArray(o.gr) ? o.gr : []).flatMap(g => String(g).split(/[\s,]+/)).filter((g, i, a) => ok.includes(g) && a.indexOf(g) === i).slice(0, 4);
  o.var = (Array.isArray(o.var) ? o.var : []).filter(v => v && v.s && v.s.trim() !== s.trim()).slice(0, 3);
  o.ex = (Array.isArray(o.ex) ? o.ex : []).filter(x => x && (x.t === "gap" ? x.q && /_{2,}/.test(x.q) && x.a : x.t === "pick" ? x.q && Array.isArray(x.o) && x.o.length > 1 && x.o[x.a] != null : x.t === "order" ? Array.isArray(x.w) && x.a : false));
  if (o.why && !Array.isArray(o.why.ru)) return "нет why";
  return "";
}
async function ask(env, tl, s, model) {
  const sys = PROMPT(tl), user = `Предложение (${tl}): ${s}`;
  if (env.ANTHROPIC_API_KEY) {
    const r = await fetch("https://api.anthropic.com/v1/messages", { method: "POST",
      headers: { "x-api-key": env.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json" },
      body: JSON.stringify({ model: env.CLAUDE_MODEL || "claude-haiku-5-5", max_tokens: 2500, system: sys, messages: [{ role: "user", content: user }] }) });
    if (!r.ok) throw new Error("claude " + r.status);
    const j = await r.json(); return (j.content || []).map(c => c.text || "").join("");
  }
  const list = (model || env.CF_MODEL || MODELS).split(",").map(x => x.trim()).filter(Boolean);
  let err = "";
  for (const m of list) {
    try {
      const j = await env.AI.run(m, { messages: [{ role: "system", content: sys }, { role: "user", content: user }], max_tokens: 3500 });
      const r = j && (j.response ?? (j.choices && j.choices[0] && j.choices[0].message && j.choices[0].message.content) ?? j.output_text);
      if (r) return typeof r === "string" ? r : JSON.stringify(r);
      err = m + ": пустой ответ";
    } catch (e) { err = String(e.message || e) }
  }
  throw new Error(err || "нет модели");
}
const MODELS = "@cf/mistralai/mistral-small-3.1-24b-instruct,@cf/openai/gpt-oss-120b";
const parse = txt => { const a = txt.indexOf("{"), b = txt.lastIndexOf("}"); return a >= 0 && b > a ? JSON.parse(txt.slice(a, b + 1)) : null };

export default {
  async fetch(req, env) {
    const origin = req.headers.get("Origin") || "", allow = (env.ALLOW_ORIGIN || "https://sprichdeutsch2027.github.io").split(",");
    const H = CORS(allow.includes(origin) ? origin : allow[0]);
    if (req.method === "OPTIONS") return new Response(null, { headers: H });
    if (req.method === "GET") {
      const u = new URL(req.url), k = u.searchParams.get("flags");
      if (k && env.FLAG_KEY && k === env.FLAG_KEY && env.SXCACHE) {
        const L = await env.SXCACHE.list({ prefix: "flag:", limit: 1000 }), out = [];
        for (const x of L.keys) out.push(JSON.parse(await env.SXCACHE.get(x.name) || "{}"));
        return new Response(JSON.stringify(out, null, 1), { headers: { ...H, "content-type": "application/json; charset=utf-8" } });
      }
      return new Response("Sprich Deutsch API", { headers: H });
    }
    if (req.method !== "POST") return new Response("Sprich Deutsch API", { headers: H });
    let q; try { q = JSON.parse(await req.text()) } catch (e) { return new Response('{"error":"json"}', { status: 400, headers: H }) }
    const s = String(q.s || "").trim().slice(0, 300), tl = q.tl === "en" ? "en" : "de";
    if (q.type === "flag") {                         // ⚑ «неверно» от ученика или преподавателя
      if (!env.SXCACHE || !s) return new Response('{"ok":false}', { headers: H });
      const at = new Date().toISOString(), id = "flag:" + at + ":" + (await sha(s + Math.random())).slice(0, 6);
      await env.SXCACHE.put(id, JSON.stringify({ at, s, tl, part: String(q.part || "").slice(0, 20), note: String(q.note || "").slice(0, 500), src: String(q.src || "").slice(0, 200) }));
      return new Response('{"ok":true}', { headers: { ...H, "content-type": "application/json" } });
    }
    if (q.type !== "sx" || s.split(/\s+/).length < 2) return new Response('{"error":"запрос"}', { status: 400, headers: H });
    const admin = q.key && env.FLAG_KEY && q.key === env.FLAG_KEY && q.model;   // проба модели преподавателем
    if (admin) {
      const t0 = Date.now(); let x = null, why = "", raw = "";
      try { raw = await ask(env, tl, s, String(q.model)); x = parse(raw); why = check(x, s, tl) } catch (e) { why = String(e.message || e) }
      return new Response(JSON.stringify({ model: q.model, ms: Date.now() - t0, ok: !why, why, o: x, raw: x ? undefined : raw.slice(0, 1500) }), { headers: { ...H, "content-type": "application/json; charset=utf-8" } });
    }
    const id = "sx:" + tl + ":" + await sha(key(s));
    const hit = env.SXCACHE && await env.SXCACHE.get(id);
    if (hit) return new Response(hit, { headers: { ...H, "content-type": "application/json; charset=utf-8", "x-cache": "hit" } });
    // лимит новых разборов на адрес в сутки
    const ip = req.headers.get("CF-Connecting-IP") || "?", day = new Date().toISOString().slice(0, 10), lk = `lim:${day}:${ip}`;
    const used = +(env.SXCACHE ? await env.SXCACHE.get(lk) || 0 : 0);
    if (used >= +(env.DAILY_LIMIT || 200)) return new Response('{"error":"лимит"}', { status: 429, headers: H });
    if (env.SXCACHE) await env.SXCACHE.put(lk, String(used + 1), { expirationTtl: 90000 });
    if (env.NO_AI === "1") return new Response('{"error":"выключено"}', { status: 503, headers: H });
    let o = null, why = "";
    for (let n = 0; n < 2 && !o; n++) {                 // вторая попытка — если первая не прошла проверку
      try { const M = (env.CF_MODEL || MODELS).split(","); const t = await ask(env, tl, s, M.slice(n % M.length).join(",")); const x = parse(t); why = check(x, s, tl); if (!why) o = x } catch (e) { why = String(e.message || e) }
    }
    if (!o) return new Response(JSON.stringify({ error: why || "нет ответа" }), { status: 502, headers: H });
    o.s = s; const body = JSON.stringify(o);
    if (env.SXCACHE) await env.SXCACHE.put(id, body);
    return new Response(body, { headers: { ...H, "content-type": "application/json; charset=utf-8", "x-cache": "miss" } });
  } };
