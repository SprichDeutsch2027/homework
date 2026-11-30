Сторонние библиотеки для проверки произношения (pron.js / pron-worker.js):
- Hugging Face Transformers.js 4.3.2, Apache-2.0 (LICENSE-transformers.txt) — грузится с cdn.jsdelivr.net (pron-worker.js)
- ort-wasm-simd-threaded.asyncify.* — ONNX Runtime Web 1.31 (Microsoft), MIT
Модель распознавания: onnx-community/whisper-base (OpenAI Whisper, MIT), грузится с huggingface.co и хранится в кэше браузера.
