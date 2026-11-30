// Распознавание речи для проверки произношения — целиком в браузере ученика (Whisper base, ONNX, WASM).
// Модель грузится один раз с huggingface.co и остаётся в кэше браузера; запись никуда не отправляется.
// Transformers.js — с jsDelivr (точная версия; в репозиторий не кладём: GitHub принимает строки минифицированного файла за ключи API),
// файлы WASM — свои, words/lib/tjs/.
import { env, AutoProcessor, AutoTokenizer, WhisperForConditionalGeneration, Tensor } from "https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2/dist/transformers.min.js";

const ID = "onnx-community/whisper-base";
env.allowLocalModels = false;
env.useBrowserCache = true;
env.backends.onnx.wasm.wasmPaths = new URL("./lib/tjs/", import.meta.url).href;
env.backends.onnx.wasm.numThreads = 1;

let M = null;
function load() {
  if (M) return M;
  const seen = {};
  const progress_callback = e => {
    if (e.status === "progress" && e.total) {
      seen[e.file] = [e.loaded, e.total];
      let a = 0, b = 0; for (const k in seen) { a += seen[k][0]; b += seen[k][1] }
      postMessage({ type: "progress", loaded: a, total: b });
    }
  };
  M = (async () => {
    const processor = await AutoProcessor.from_pretrained(ID, { progress_callback });
    const tokenizer = await AutoTokenizer.from_pretrained(ID, { progress_callback });
    const model = await WhisperForConditionalGeneration.from_pretrained(ID, {
      dtype: { encoder_model: "q8", decoder_model_merged: "q8" }, device: "wasm", progress_callback });
    // generate() иначе выбрасывает готовый encoder_outputs и считает кодировщик второй раз
    if (!model.forward_params.includes("encoder_outputs")) model.forward_params = [...model.forward_params, "encoder_outputs"];
    postMessage({ type: "ready" });
    return { processor, tokenizer, model };
  })();
  M.catch(e => { M = null; postMessage({ type: "error", msg: String(e && e.message || e) }) });
  return M;
}

// вероятность каждого слова эталона, если бы его прочитала модель («насколько это похоже на правильное слово»)
async function forced(m, enc, lang, chunks) {
  const { tokenizer, model } = m;
  const pre = tokenizer.convert_tokens_to_ids(["<|startoftranscript|>", `<|${lang}|>`, "<|transcribe|>", "<|notimestamps|>"]);
  const ids = [], own = [];
  chunks.forEach((c, k) => tokenizer.encode(" " + c, { add_special_tokens: false }).forEach(t => {
    ids.push(t); own.push(/[\p{L}\p{N}]/u.test(tokenizer.decode([t])) ? k : -1) }));
  const dec = [...pre, ...ids];
  const o = await model({ encoder_outputs: enc, decoder_input_ids: new Tensor("int64", BigInt64Array.from(dec.map(BigInt)), [1, dec.length]) });
  const V = o.logits.dims[2], d = o.logits.data, lp = chunks.map(() => [0, 0]);
  for (let k = pre.length - 1; k < dec.length - 1; k++) {
    const w = own[k - pre.length + 1]; if (w < 0) continue;
    let mx = -Infinity; for (let v = 0; v < V; v++) if (d[k * V + v] > mx) mx = d[k * V + v];
    let s = 0; for (let v = 0; v < V; v++) s += Math.exp(d[k * V + v] - mx);
    lp[w][0] += d[k * V + dec[k + 1]] - mx - Math.log(s); lp[w][1]++;
  }
  return lp.map(([a, n]) => n ? a : -99);   // сумма log-вероятностей токенов слова
}

onmessage = async ({ data }) => {
  if (data.type === "load") { load(); return }
  if (data.type !== "run") return;
  try {
    const m = await load(), { processor, tokenizer, model } = m, T = [performance.now()];
    const inputs = await processor(data.audio);
    const mi = await model._prepare_encoder_decoder_kwargs_for_generation({
      inputs_tensor: inputs.input_features, model_inputs: { ...inputs }, model_input_name: "input_features", generation_config: model.generation_config });
    T.push(performance.now());
    const out = await model.generate({ ...mi, language: data.lang, task: "transcribe", max_new_tokens: 96 });
    const hyp = tokenizer.batch_decode(out, { skip_special_tokens: true })[0].trim();
    T.push(performance.now());
    // эталон как есть и с другой первой буквой (Whisper пишет начало фразы с большой) — берём лучший вариант для всех проверок
    const ch = data.chunks, enc = mi.encoder_outputs;
    let base = ch, tot = await forced(m, enc, data.lang, ch);
    if (ch.length) {
      const c = ch[0], f = c[0] === c[0].toUpperCase() ? c[0].toLowerCase() + c.slice(1) : c[0].toUpperCase() + c.slice(1);
      if (f !== c) { const alt = [f, ...ch.slice(1)], t2 = await forced(m, enc, data.lang, alt); if (t2[0] > tot[0]) { base = alt; tot = t2 } }
    }
    // типичные ошибки (pünktlich → punktlich, think → sink): насколько запись больше похожа на ошибку, чем на эталон
    const vt = [];
    for (const [k, w] of data.vars || []) {
      const ww = k === 0 && base[0] !== ch[0] ? (base[0][0] === base[0][0].toUpperCase() ? w[0].toUpperCase() : w[0].toLowerCase()) + w.slice(1) : w;
      const s = await forced(m, enc, data.lang, base.map((c, j) => j === k ? ww : c)); vt.push(+(s[k] - tot[k]).toFixed(2)) }
    T.push(performance.now());
    postMessage({ type: "res", id: data.id, hyp, tot: tot.map(x => +x.toFixed(2)), vt, ms: T.slice(1).map((t, i) => Math.round(t - T[i])) });
  } catch (e) { postMessage({ type: "res", id: data.id, err: String(e && e.message || e) }) }
};
