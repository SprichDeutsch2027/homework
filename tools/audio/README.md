# Озвучка в хранилище Cloudflare R2 (24.12.2026)

Зачем: опубликованный сайт на GitHub Pages — не больше 1 ГБ, из них озвучка `words/audio` ≈ 380 МБ.

- **Источник** — ветка `audio` этого же хранилища (в сайт не публикуется): `words/audio/<de|en>/<f|m|lex|ex>/*.mp3` и `words/audio/v.txt` (версия).
- **Воркер** `sprich-audio` (`worker.js`) + R2 `sprich-audio` (переменная `AUDIO`): отдаёт запись; нет её или версия другая — сам берёт из ветки `audio`. Ключей и заливки нет.
- **Сайт**: адрес — `words/audio/host.json` `{"u": "https://sprich-audio.….workers.dev/"}`. `v` — версия, `b` — запасной путь (ветка `audio` на GitHub). Хранилище не ответило — запись из `b`; три раза подряд — сразу из `b`.
- **Новая озвучка**: `python3 tools/audio/push.py [--push]` — новые и изменённые mp3 из `words/audio` в ветку `audio` + новая версия. Списки `index.json`, `ex.json` остаются в `main`.
- **Скриптам `tools/voice`** нужны сами файлы: после переезда — `python3 tools/audio/push.py --pull` (кладёт записи из ветки в `words/audio`, git их не видит).
- Проверка: `worker_test.mjs` (движок Cloudflare), `client_test.py chromium|webkit`.

**25.12.2026: копий de/en в `main` больше нет** (просьба преподавателя «удаляй копии»; −371 МБ). Правила:
- mp3 `words/audio/<de|en>/<f|m|lex|ex>` в `main` не кладём (`.gitignore`); `index.json`, `ex.json`, `host.json` и `pairs/` остаются в `main`.
- Нужны файлы скриптам — `push.py --pull`. Новые записи: положить в `words/audio/…` → `push.py --push` → дождаться версии у воркера → выложить `host.json`.
- Запасной путь — `host.json` `b`: ветка `audio` прямо с GitHub (raw). Cloudflare молчит → сайт сам берёт оттуда, потом — голос браузера.
- Вернуть копии на сайт: `push.py --pull`, убрать блок «озвучка» из `.gitignore`, `git add -f words/audio`, `host.json` → `{"u":""}`.
