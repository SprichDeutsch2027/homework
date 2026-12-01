«🧠 Пересказать» в Чтиве (words/ai-worker.js) — свой ИИ для предложений, работает в браузере ученика.
- Генератор: Gemma 3 1B instruction-tuned (Google), ONNX onnx-community/gemma-3-1b-it-ONNX, грузится с huggingface.co.
  Gemma is provided under and subject to the Gemma Terms of Use found at ai.google.dev/gemma/terms.
  WebGPU с f16 — model_q4f16; иначе WASM — model_q4 с графом gemma3-1b-q4-wasm.onnx (этот файл; веса те же, с huggingface.co):
  узел GatherBlockQuantized заменён обычными операциями ONNX — tools/ai/gemma_wasm_patch.py (логиты совпадают с исходной моделью).
- Критик смысла: paraphrase-multilingual-MiniLM-L12-v2 (sentence-transformers, Apache-2.0), Xenova/… ONNX q8.
