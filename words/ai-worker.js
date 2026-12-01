// «🧠 Пересказать проще»: свой ИИ для предложений, целиком в браузере ученика (текст никуда не уходит).
// Генератор — Gemma 3 1B (instruction-tuned, ONNX q4), пишет простой вариант предложения.
// Критик — paraphrase-multilingual-MiniLM (сходство смысла) + правила: числа, отрицания, имена, ничего из примеров,
// длина; затем edit.js проверяет уровни слов по своему словарю. Не прошло — новый вариант (до 3), иначе предложение остаётся.
import { env, pipeline } from "https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2/dist/transformers.min.js";

env.allowLocalModels = false;
env.useBrowserCache = true;
env.backends.onnx.wasm.wasmPaths = new URL("./lib/tjs/", import.meta.url).href;
env.backends.onnx.wasm.numThreads = 1;

const GEN = "onnx-community/gemma-3-1b-it-ONNX", EMB = "Xenova/paraphrase-multilingual-MiniLM-L12-v2";
const LEVEL = { A1: ["sehr einfaches Deutsch (Niveau A1)", "very simple English (A1 level)"], A2: ["sehr einfaches Deutsch (Niveau A2)", "very simple English (A2 level)"],
  B1: ["einfaches Deutsch (Niveau B1)", "simple English (B1 level)"], B2: ["einfaches Deutsch (Niveau B1)", "simple English (B1 level)"], C1: ["einfaches Deutsch (Niveau B1)", "simple English (B1 level)"] };
const SYS = {
  de: l => `Schreibe den Satz in ${l} um. Regeln: kurze Sätze; häufige Wörter; kein Passiv; gleiche Bedeutung; nichts Neues dazu erfinden; Namen, Zahlen und Verneinungen (nicht, kein) bleiben. Antworte nur mit dem neuen Text.`,
  en: l => `Rewrite the sentence in ${l}. Rules: short sentences; common words; active voice; same meaning; do not add new information; keep names, numbers and negations (not, no). Answer only with the new text.`
};
const SHOT = {
  de: [["Die Bundesregierung hat beschlossen, die Energiepreise vorübergehend zu begrenzen.", "Die Regierung hat entschieden: Die Energiepreise dürfen für eine Zeit nicht weiter steigen."],
       ["Obwohl der Zug erhebliche Verspätung hatte, erreichte Anna den Termin rechtzeitig.", "Der Zug war sehr spät. Aber Anna war pünktlich beim Termin."]],
  en: [["The committee postponed the decision due to insufficient information.", "The group decided later because it did not have enough information."],
       ["Although the train was considerably delayed, Anna arrived at the meeting on time.", "The train was very late. But Anna was at the meeting on time."]]
};
const NEG = { de: /\b(nicht|kein\w*|nie|niemals|nichts|niemand|ohne)\b/i, en: /\b(not|no|never|nothing|nobody|none|without)\b|n[’']t\b/i };
const words = t => (t.toLowerCase().match(/\p{L}{4,}/gu) || []);
// детали из примеров, которые модель иногда переносит в ответ («…wie der Zug so spät kam»)
const SHOTW = { de: new Set(["zug", "anna", "termin", "verspätung", "bundesregierung", "energiepreise", "regierung"]), en: new Set(["train", "anna", "meeting", "committee", "group", "information"]) };
// повторные попытки — с другим указанием, иначе модель часто пишет то же самое
const RETRY = { de: ["", " Benutze zwei kurze Sätze.", " Benutze andere, einfachere Wörter."], en: ["", " Use two short sentences.", " Use other, easier words."] };
const sents = t => t.split(/(?<=[.!?])\s+/).filter(Boolean);
const cos = (a, b) => { let s = 0; for (let i = 0; i < a.length; i++) s += a[i] * b[i]; return s };

let M = null, device = "wasm";
async function hasF16() { try { const a = await navigator.gpu.requestAdapter(); return a && a.features.has("shader-f16") ? "f16" : a ? "gpu" : "" } catch (e) { return "" } }
function load() {
  if (M) return M;
  const seen = {};
  const progress_callback = e => {
    if (e.status === "progress" && e.total) { seen[e.file] = [e.loaded, e.total]; let a = 0, b = 0; for (const k in seen) { a += seen[k][0]; b += seen[k][1] } postMessage({ type: "progress", loaded: a, total: b }) }
  };
  M = (async () => {
    const g = typeof navigator !== "undefined" && navigator.gpu ? await hasF16() : "";
    device = g === "f16" ? "webgpu" : "wasm";            // WebGPU c f16 — q4f16 (≈760 МБ); иначе WASM q4 (≈860 МБ) с нашим графом:
    if (device === "wasm") {                              // узел GatherBlockQuantized WASM не умеет, граф без него — tools/ai/gemma_wasm_patch.py
      const own = new URL("./lib/ai/gemma3-1b-q4-wasm.onnx", import.meta.url).href, f0 = env.fetch;
      env.fetch = (u, init) => /gemma-3-1b-it-ONNX\/resolve\/[^/]+\/onnx\/model_q4\.onnx(\?|$)/.test(String(u)) ? f0(own, init) : f0(u, init);
    }
    const gen = await pipeline("text-generation", GEN, { dtype: device === "webgpu" ? "q4f16" : "q4", device, progress_callback });
    const emb = await pipeline("feature-extraction", EMB, { dtype: "q8", device: "wasm", progress_callback });
    postMessage({ type: "ready", device });
    return { gen, emb };
  })();
  M.catch(e => { M = null; postMessage({ type: "error", msg: String(e && e.message || e) }) });
  return M;
}

const verdicts = {};
async function judge(m, src, cand, tl, keep) {
  const why = [];
  for (const n of src.match(/\d+/g) || []) if (!cand.includes(n)) why.push("num");
  if (NEG[tl].test(src) && !NEG[tl].test(cand)) why.push("neg");
  for (const k of keep || []) if (!cand.includes(k)) why.push("name");
  const sw = new Set(words(src)); if (words(cand).some(w => SHOTW[tl].has(w) && !sw.has(w))) why.push("shot");
  if (cand.length > src.length * 1.7 + 20 || cand.length < 8) why.push("len");
  const cs = sents(cand), e = (await m.emb([src, cand, ...cs], { pooling: "mean", normalize: true })).tolist();
  const sim = cos(e[0], e[1]), mn = Math.min(...cs.map((_, i) => cos(e[0], e[2 + i])));
  if (sim < 0.7) why.push("sim"); if (cs.length > 1 && mn < 0.4) why.push("extra");
  return { sim: +sim.toFixed(3), why };
}

onmessage = async ({ data }) => {
  if (data.type === "load") { load(); return }
  if (data.type === "verdict") { const f = verdicts[data.id + ":" + data.k]; if (f) f(data.ok); return }
  if (data.type !== "rewrite") return;
  const { id, text, tl, target, keep } = data;
  try {
    const m = await load(), lv = (LEVEL[target] || LEVEL.A2)[tl === "de" ? 0 : 1];
    let best = null; const seen = new Set();
    for (let k = 0; k < 3; k++) {
      const msgs = [{ role: "system", content: SYS[tl](lv) + RETRY[tl][k] }, ...SHOT[tl].flatMap(([a, b]) => [{ role: "user", content: a }, { role: "assistant", content: b }]), { role: "user", content: text }];
      const o = await m.gen(msgs, { max_new_tokens: 96, do_sample: false });
      const cand = o[0].generated_text.at(-1).content.trim().replace(/^(here'?s|hier ist)[^:\n]*:\s*/i, "").replace(/^["„«]+|["“»]+$/g, "").replace(/\s+/g, " ");
      if (seen.has(cand)) continue; seen.add(cand);
      const j = await judge(m, text, cand, tl, keep);
      let ok = !j.why.length;
      if (ok) ok = await new Promise(r => { verdicts[id + ":" + k] = r; postMessage({ type: "cand", id, k, cand, sim: j.sim }) });   // уровни слов проверяет edit.js
      delete verdicts[id + ":" + k];
      postMessage({ type: "try", id, k, cand, sim: j.sim, why: ok ? [] : j.why.length ? j.why : ["level"] });
      if (ok && (!best || j.sim > best.sim)) best = { cand, sim: j.sim };
      if (best) break;
    }
    postMessage({ type: "done", id, text: best ? best.cand : null });
  } catch (e) { postMessage({ type: "done", id, text: null, err: String(e && e.message || e) }) }
};
