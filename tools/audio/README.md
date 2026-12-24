# Озвучка в хранилище Cloudflare R2 (24.12.2026)

Зачем: опубликованный сайт на GitHub Pages — не больше 1 ГБ, из них озвучка `words/audio` ≈ 380 МБ.

- **Источник** — ветка `audio` этого же хранилища (в сайт не публикуется): `words/audio/<de|en>/<f|m|lex|ex>/*.mp3` и `words/audio/v.txt` (версия).
- **Воркер** `sprich-audio` (`worker.js`) + R2 `sprich-audio` (переменная `AUDIO`): отдаёт запись; нет её или версия другая — сам берёт из ветки `audio`. Ключей и заливки нет.
- **Сайт**: адрес — `words/audio/host.json` `{"u": "https://sprich-audio.….workers.dev/"}`. Пусто — играет файлы рядом с сайтом. Хранилище три раза подряд не ответило — тоже. Откат — очистить `u`.
- **Новая озвучка**: `python3 tools/audio/push.py [--push]` — новые и изменённые mp3 из `words/audio` в ветку `audio` + новая версия. Списки `index.json`, `ex.json` остаются в `main`.
- **Скриптам `tools/voice`** нужны сами файлы: после переезда — `python3 tools/audio/push.py --pull` (кладёт записи из ветки в `words/audio`, git их не видит).
- Проверка: `worker_test.mjs` (движок Cloudflare), `client_test.py chromium|webkit`.

Порядок переезда: 1) воркер и R2; 2) `host.json`; 3) несколько дней играть из хранилища, файлы на сайте остаются запасными; 4) убрать mp3 из `main` (`push.py --drop`), когда закончатся запуски озвучки и `voice-*.yml` пишут в ветку `audio`.
