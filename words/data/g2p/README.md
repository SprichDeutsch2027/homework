# Модель чтения (буквы → звуки) — Sprich-Stimme, шаг Г1

`<язык>_enc.onnx` (кодировщик: буквы → память) и `<язык>_dec.onnx` (шаг декодировщика: память + звуки до сих пор → вероятности следующего звука),
`<язык>_vocab.json` — буквы и звуки. Маленький трансформер (3+3 слоя, d=256, ~5,6 млн параметров), веса сжаты до int8 (~11 МБ на язык).
Работает в onnxruntime (Python — `tools/g2p_nn/g2p_onnx.py`) и в браузере (onnxruntime-web). Вход: буквы слова в нижнем регистре + знак «с большой буквы»;
выход: звуки в виде `canon` из `tools/ipa_g2p.py` (ударение на гласной), для показа — `display()`.

Обучена нами на открытых данных: немецкий — de.wiktionary.org (CC BY-SA, через kaikki.org), английский — CMUdict (© Carnegie Mellon University, BSD,
см. `../ipa/en/CMUdict-LICENSE.txt`) и американские транскрипции en.wiktionary.org (CC BY-SA). Код и замеры — `tools/g2p_nn/`, описание — HANDOFF.md, раздел 33.
