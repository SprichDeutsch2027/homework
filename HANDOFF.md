# Lern Wörter! / Learn Words + Чтиво — передача проекта

Состояние на 30.11.2026. Всё рабочее лежит в GitHub `SprichDeutsch2027/homework` (ветка `main`, GitHub Pages).
Этот файл — всё, что нужно новому чату, чтобы продолжить (прежде всего — собирать новые темы тренажёра).

## 1. Что где

- Сайт: https://sprichdeutsch2027.github.io/homework/ — хаб: **Lern Wörter! · Learn Words** (`/words/`), **📖 Чтиво** (`/words/#/read`), **Домашні завдання**.
- Тренажёр — `words/` (SPA): `app.js` (движок, сцены, режимы), `read.js` (Чтиво: распознавание фото, уровни),
  `edit.js` (Чтиво: редактор, разбор частей речи, выражения, учебные инструменты), `check.js`, `app.css`, `index.html` (версии `?v=` — поднимать при изменениях).
- Немецкие данные: `words/data/` (750 тем `topics/T###.json`); английские: `words/data_en/` (готовы темы 1–3), тексты — `words/src_en/s02_00N.txt`.
- Перед каждым `push`: `git pull --rebase` (тот же репозиторий использует навык ДЗ). Коммиты — с подписью Co-Authored-By / Claude-Session.
- Правила преподавателя: имя ученика не в адресе страницы; сырые файлы курса не публиковать; тексты дальше темы 31 — только по команде;
  чужих персонажей (Dandy's World и т. п.) не рисовать; минимализм, «анимация вместо текста», подписи 1–2 слова.

## 2. Готовые темы (немецкий и английский одинаково)

| тема | рисунки мелками | локация (3D) | подсказки | жесты | английская |
|---|---|---|---|---|---|
| 1 | `img/T001` | `img/loc/T001` | `data/hint/T001.json` | есть | `data_en/topics/T001.json` |
| 2 | `img/T002` (68) | класс господина Йылмаза `img/loc/T002` | есть | есть | 46 слов |
| 3 Buchstabieren & Nummern / Spelling & numbers | `img/T003` (58) | класс-секретариат `img/loc/T003` | есть | 19 новых (`tools/art3d/gest3.py`) | 51 слово |
| 4 Zahlen, Alter & Preise / Numbers, age & prices | `img/T004` (63, `tools/art/t004.py`: Лиза и Макс) | блошиный рынок `img/loc/T004` (`loc4.py`) | есть | 25 новых (`gest4.py`, `intro4.py`) | 61 слово |

Следующая — **тема 5 «Wochentage & Uhrzeit»** (герои Яна, Том, Лилли, Бен; 74 слова).

## 3. Как собрать новую тему N (порядок, проверенный на теме 3)

1. **Рисунки**: скопировать `tools/art/t003.py` → `tNNN.py`: сцены `@sc("slug", "бумага")` + словарь `KEYS` (немецкое слово → slug).
   Помощники — `tools/art/kid.py` (person, bubble, phone, txt…), персонажи темы 2–3 — `from t002 import yilmaz, lea, finn…`.
   `cd tools/art && python3 render.py tNNN outN` → **посмотреть контактные листы** `outN/sheet_*.png`, поправить,
   `python3 export.py tNNN outN ../../words/img/TNNN && python3 export_svg.py tNNN ../../words/img/TNNN`.
   Привязать: `python3 tools/attach_img.py N` (из корня; печатает слова без рисунка). Папки `tools/art/out*` не коммитить.
2. **Подсказки и жесты**: скопировать `tools/hints_T003.py` → `hints_T00N.py` (`H` — «когда так говорят» без перевода, ru+uk; `GEST` — жест к слову),
   `python3 tools/hints_T00N.py` → `data/hint/T00N.json`, `data/hint/index.json`, дописывает `data/gesture.json`.
   Если нужны новые жесты — как в `tools/art3d/gest4.py` (`NEW`, `G`, `icon2`; цепочка gestures → gest3 → gest4, новый модуль импортирует предыдущий).
   Нужны два набора клипов: без табличек `python3 gest4.py ../../words/img/fam/g noplates` (их показывают карточки упражнений и подсказка)
   и «знакомство» `python3 intro4.py ../../words/img/fam/i [1/2 2/2]` (значки жеста рисуются и в нём), затем `_b.webp` = первый кадр `_t.webp`.
   Клипы `fam/<ru|uk>/g_*.webp` приложение больше не использует — не рисовать. Проверка, что у всех жестов есть клип в `g/`:
   `python3 gest_fill_g.py ../../words/img/fam/g` (дорисует недостающие; в теме 4 так дорисованы жесты тем 2–3, которых там не было).
   Шрифт Caveat для значков: ttf в `~/.fonts` из `words/fonts/caveat-*-700-normal.woff2` (fontTools + brotli).
3. **Локация**: как `tools/art3d/loc4.py` (зал + предметы темы; `still` — один кадр для проверки) → `python3 loc4.py ../../words/img/loc/T00N` (~15 мин),
   копирует `data/loc/T002.json` → `T00N.json`; дописать N в `data/loc/index.json`. Нужен `pip install numba`. Можно и без рендера: `T00N.json` с `"asset": 2` (взять готовые картинки темы 2).
4. **Английская тема**: `words/src_en/s02_00N.txt` (формат как `s02_003.txt`: @, NAME, SCENE, HOST, 25 строк E, строки W),
   соответствие английских слов немецким рисункам — `EN_DE[N]` в `tools/build_en.py` (slug файла: «sich-…» сохраняется), затем `python3 tools/build_en.py`;
   подсказки и жесты — как `tools/hints_en_T003.py`. Английские темы должны совпадать с немецкими.
5. **Проверка**: `python3 -m http.server 8765` из корня, Playwright + `/usr/bin/google-chrome --no-sandbox`;
   профиль создаётся прямо в странице: `newProfile('t','ru','de'); useProfile(p); P.hero='lea'; P.t={1:{st:'done'},2:{st:'done'}}; save(); location.hash='#/t/N'`.
   Смотреть, что нет 404 в логе сервера и что жесты/рисунки грузятся.
6. Поднять `?v=` в `words/index.html`, если менялись js/css; commit → `git pull --rebase` → `push`.

## 4. «Чтиво» (готово, менять не обязательно)

Цвет у каждого уровня A1–C2; «Слова по уровням» (перевод по части речи + синонимы любого уровня); подстрочник; чтение вслух;
«По предложениям» (проще / дословно / выражения / трудные места); «Знаю»; слово, выражение, выделенная фраза → в тренажёр;
редактор: упрощение до A1–C1 с согласованием, выражения с разрывом (turn … off, nimmt … in Kauf), пассив → актив, разбить, орфография, было/стало, .txt/.docx.
Данные: `words/data/read/` — `de|en.json` (словарь), `tag_*` (разбор частей речи), `morph_*`, `simp_*`, `lex_*`, `words/data/spell/` (Hunspell).
Сборка данных — `tools/reader/` (`build_de/en.py`, `levels.py`, `tagger.py`, `morph.py`, `lex.py`, `simplify.py`); проверка — `node tools/reader/test_edit.js` (112 проверок).
**Внимание:** исходники для пересборки словарей лежали во временной папке и в новом чате их не будет — нужно скачать заново
(kaikki.org: de-extract + англ. Викисловарь → `/tmp/dict`, OpenThesaurus → `/tmp/thes`, UD_English-EWT / UD_German-GSD / UD_German-HDT → `/tmp/ud`,
WordNet в `~/nltk_data`, `pip install lemminflect wordfreq nltk`). Для сборки тем тренажёра всё это не нужно.

## 5. Облако (прогресс по нику)

Адрес скрипта Google и ключ — в HANDOFF.md проекта Claude (в публичное хранилище не кладём). Code.gs v7.
Профиль в браузере: `localStorage` по нику и языку; документы Чтива — `wr_docs_<ник>_<язык>` (только на устройстве).

## 6. Открытые задачи

1. Темы 5, 6, 7… (оба языка) — по разделу 3.
2. Тексты тем 32+ — по команде преподавателя.
3. Чтиво: синхронизация документов между устройствами (пока только в браузере).
4. Тема 733: запятая внутри слова пула ломает разбор (файл тем).
