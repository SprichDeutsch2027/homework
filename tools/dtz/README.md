# DTZ B1 — скрипты навыка dtz-b1-lesson-builder

Курс подготовки к Deutsch-Test für Zuwanderer (DTZ, A2–B1) по промту `prompt_dtz_b1_v1.1.txt` (в проекте Claude «экзамен Гете В1»).

- `dtz.py` — строка плана урока (KURSPLAN промта), темы из файла лексики, метки словаря Goethe B1, баланс букв ответов, ключи, оценка по строке ответов.
- `render_dtz.py` — страницы урока (рабочий лист: ответы, проверка, оценка говорения, «Сохранить результаты урока») и домашний тест (отправка на Google-скрипт навыка homework-test-builder).
- `tts_dtz.py` — озвучка Hören голосами тренажёра (Pocket TTS: alba, juergen) с проверкой текстов до и записей после.
- `check_dtz.py` — проверка JSON частей и теста (формат DTZ по Modellsatz, ответы, объёмы, словарь B1, путь слов).

Словарь Goethe-Zertifikat B1 сюда не кладётся (авторское право Goethe-Institut / ÖSD): `dtz.py wortliste` строит его из PDF проекта на время сессии.
