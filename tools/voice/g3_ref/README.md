# Образцы голоса для клона (Г3, Qwen3-TTS Base / Chatterbox)

| файл | голос | источник и лицензия |
|---|---|---|
| ref_de_m.wav | мужской DE | Thorsten-Voice, Thorsten Müller — датасет TV-24kHz-Neutral (Hugging Face Thorsten-Voice/TV-24kHz-Neutral), CC-BY 4.0 |
| ref_en_f.wav | женский EN | LJSpeech (keithito; копия MikhailT/lj-speech) — общественное достояние |
| ref_de_f.wav | женский DE | нынешний голос сайта: Pocket TTS (Kyutai, CC-BY 4.0), голос alba |
| ref_en_m.wav | мужской EN | нынешний голос сайта: Pocket TTS (Kyutai, CC-BY 4.0), голос michael |

Рядом — .txt с текстом образца (нужен Qwen3 для клона). 24 кГц моно. Подпись Thorsten-Voice и Kyutai — на сайте, если голос пойдёт в работу.

## Кандидаты (cand/, подбор 23.12 по просодии дикторов Menschen: женский ≈ 200 Гц, мужской ≈ 120 Гц, размах ≈ 10 полутонов)

| папка | новый образец | источник и лицензия |
|---|---|---|
| de_mls5934, de_mls3862, de_mls8325, de_mls1593 | женский DE | Multilingual LibriSpeech (facebook/multilingual_librispeech, mls_german dev; чтецы LibriVox), CC-BY 4.0 |
| en_ltts3752a, en_ltts3752b | мужской EN | LibriTTS-R (mythicinfinity/libritts_r, dev.clean, чтец 3752), CC-BY 4.0 |
| de_alba, en_michael | нынешние образцы (для сравнения) | Pocket TTS (Kyutai), CC-BY 4.0 |

Второй голос в каждой папке — прежний (DE м — Thorsten-Voice, EN ж — LJSpeech).
| de_mlsc* | женский DE, обрезан по концу предложения | те же записи MLS (CC-BY 4.0); текст — транскрипт MLS с регистром и пунктуацией по Whisper (23.12) |
| de_th2, de_th2s85 | мужской DE, два предложения с паузой (s85 — замедлен до 0,85) | Thorsten-Voice TV-24kHz-Neutral, CC-BY 4.0 |

## v2 (выбор 23.12 по g3_eval.py: произношение + близость к дикторам Menschen)

DE ж — de_mlsc8325 (MLS, CC-BY 4.0), DE м — de_th2 (Thorsten-Voice, CC-BY 4.0), EN ж — LJSpeech (общественное достояние), EN м — en_ltts3752a (LibriTTS-R, CC-BY 4.0).
| en_ltts5895, en_ltts6313, en_ltts1919 | женский EN (кандидаты вместо LJSpeech) | LibriTTS-R (mythicinfinity/libritts_r, dev.clean), CC-BY 4.0 |
| de_th3a, de_th3b, de_th3c | мужской DE, два спокойных предложения (≈ 120 Гц, размах ≈ 10 пт, медленнее прежнего образца) | Thorsten-Voice TV-24kHz-Neutral (Hugging Face Thorsten-Voice/TV-24kHz-Neutral, shard 3, микрофон good_rodePodcaster), CC-BY 4.0 (карточка сверена 23.12); 44,1 → 24 кГц |

## v3 (кандидат 23.12, вечер; ещё не основной)

Как v2, но DE м — de_th3c («Ein Telefongespräch über Nähe, Inszenierung und Intimität. Im Verlauf des ersten Heftes ging es immer mehr zur Sache.»).
Проба 5 мужских фраз (1 дубль, среда Claude): высота 121 Гц (v2 128; цель 122), размах 10,7 пт (v2 11,5; цель ≈ 10), «до диктора» A2 2,55 (v2 4,71);
произношение на уровне шума (PER 0,056 против 0,045 — один звук на 5 фраз; Whisper WER 0,018 = 0,018). Подтвердить на Actions с TAKES=3 и словами — потом сделать основным.
