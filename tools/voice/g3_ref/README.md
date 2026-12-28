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

## v3 (проверен 23.12 вечером — НЕ принят, основной остаётся v2)

Как v2, но DE м — de_th3c. На 5 фразах казался лучше; на 39 свежих словах и 30 фразах (Actions, 3 дубля) выигрыш по высоте (124 против 129 Гц) и размаху (11,2 против 11,8 пт)
в пределах случайности (p = 0,13 и 0,19), а утверждения звучат незаконченно: голос в конце не падает у 5 из 15 (v2 — у 0 из 15, p = 0,002). Таблица — `g3_v3m_summary.md`.

## v4 (кандидат 24.12 — принимается, если Whisper turbo на свежих словах EN не хуже LJSpeech более чем на 1 слово)

Как v2, но EN ж — en_ltts1919 (LibriTTS-R, mythicinfinity/libritts_r, dev.clean, чтец 1919; лицензия CC-BY 4.0 — карточка Hugging Face сверена 24.12).
Причина: на 160 свежих словах EN Whisper small 143 против 137 у LJSpeech, высота 192–198 Гц (LJSpeech 217–234; цель ≈ 200), размах 8,9–9,9 пт (LJSpeech 12,9–13,2; цель ≈ 10).
Подпись по CC-BY 4.0 — как у других образцов LibriTTS-R (страница «О сайте» / титры озвучки при выкладке).

- **v6calm (27.12.2026, проба)** — образцы из записей самого v5 (голоса по описанию, Qwen3-TTS VoiceDesign, Apache 2.0; не копии людей): спокойные фразы, ближайшие по мелодике и ритму к живым носителям. Тексты фраз — Tatoeba (CC BY 2.0 FR). Записи людей как образец не использованы.
- **cast_kid, cast_old (27.12.2026, проба)** — роли диалогов (девочка, подросток, бабушка, пожилой мужчина): голоса по описанию, Qwen3-TTS VoiceDesign (Apache 2.0), не копии людей.
- **v6 (27.12.2026, проба)** — набор: DE ж и EN м — из v6calm, DE м и EN ж — из v5 (по «расстоянию до человека» спокойный образец помог только этим двум голосам).
- **v6b (27.12.2026, проба)** — v6, но мужской DE — m7 (новый спокойный голос по описанию, Qwen3-TTS VoiceDesign, Apache 2.0; не копия человека; `g3_ref/live/m7`).

- `cast_gp1`, `cast_gp2`, `cast_gp3` (28.12) — девочка: образцы `v6/ref_de_f` и `v5/ref_de_f` (синтетические голоса по описанию, Apache 2.0), изменённые Praat «Change gender» (форманты × 1,12 / 1,17 / 1,12, высота 245 / 262 / 250 Гц). Не копия человека.
- `cast_fo4` (бабушка), `cast_mo2` (продавец) — голоса по описанию (Qwen3-TTS VoiceDesign, Apache 2.0), приняты преподавателем на слух 28.12; девочка — `cast_gp1`.
- `v5slow80`, `v5slow70` (28.12, запуск 19:20, проба темпа A1) — образцы v5 DE ж и м (голоса по описанию, Qwen3-TTS VoiceDesign, Apache 2.0), замедленные до 0,80 / 0,70 (ffmpeg rubberband, высота та же); EN — как v5. Замедляется только образец, сама озвучка не растягивается. Не копия человека.
- `v5at80`, `v5at70` (28.12, запуск 19:20) — те же образцы v5 DE, замедленные ffmpeg atempo (по кускам, без фазовых искажений): у образца чистота DNSMOS ж 3,45 → 3,27, м 3,53 → 3,44 (rubberband: 2,75 / 3,35). Не копия человека.
- `v5at60` (DE, atempo 0,60) и `v5at70en` (EN ж и м, atempo 0,70; DE — как v5at70) — продолжение пробы темпа A1 (28.12). Не копия человека.
- `cast_egp1`, `cast_egp3` (28.12) — девочка EN: образец `v5/ref_en_f` (синтетический голос по описанию, Apache 2.0), Praat «Change gender» (форманты × 1,12, высота 245 / 232 Гц). Не копия человека.
