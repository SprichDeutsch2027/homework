# Sprich-Kern · шаги 3–5: свой разборщик предложений, темы Грамматики по разбору, варианты

Что лежит на сайте: `parse.js` (в корне) + `words/data/kern/<de|en>/model.bin` (веса, 8 бит) и `meta.json` (словарь, теги, метки).
Подключение — `sx.js` (`sxKern`): выделенное предложение без готового эталона разбирает Sprich-Kern; если `parse.js` не загрузился — правила `sxRules`.
Темы Грамматики и объяснения ru / uk — `kerngr.js` (шаг 4, ниже).

## Как пересобрать

```bash
pip install --break-system-packages torch --index-url https://download.pytorch.org/whl/cpu
mkdir -p /tmp/ud && cd /tmp/ud
git clone --depth 1 https://github.com/UniversalDependencies/UD_German-GSD
git clone --depth 1 https://github.com/UniversalDependencies/UD_German-HDT
git clone --depth 1 https://github.com/UniversalDependencies/UD_English-EWT
cd -   # корень хранилища
THREADS=2 EPOCHS=5  python3 tools/kern/train.py de /tmp/kern/de    # ≈ 45 мин на 2 ядрах (3,2 млн слов + дополнения)
THREADS=1 EPOCHS=30 python3 tools/kern/train.py en /tmp/kern/en    # ≈ 25 мин
python3 tools/kern/export.py /tmp/kern/de words/data/kern/de
python3 tools/kern/export.py /tmp/kern/en words/data/kern/en
```

`train.py` для немецкого сам дополняет данные: вопросы «да / нет» (глагол вперёд), W-вопросы (дополнение → was / wann / wo),
просьбы (Sie / ihr / du, иногда с bitte) и формы du / ihr (kann → kannst, können → könnt) — в газетных корпусах их почти нет.
Дерево при перестановке остаётся верным. `AUG=0` — без дополнений.

## Проверка

- `node tools/kern/ud_eval.js de /tmp/ud/UD_German-GSD/de_gsd-ud-test.conllu /tmp/ud/UD_German-HDT/de_hdt-ud-test.conllu` — UPOS, XPOS, UAS, LAS того, что работает в браузере.
- `node tools/kern/exam.js kern [--tl de] [--part dev|test] [--bad 20]` — экзамен на 995 эталонах (`tools/sx/sx_<язык>.json`):
  роль слова, блоки (границы + роль, F1), предложение целиком, темы Грамматики. `rules` вместо `kern` — нынешние правила `sx.js`.
  Эталоны делятся пополам по хешу предложения: на `dev` настраивали правила полей, `test` — отложенная половина.
- `KERN=/tmp/kern/web …` — взять веса из другой папки (проверка новой модели до замены).

## Как устроено

1. **Токены** (`sdParse.tokenize`): как в UD — zum → zu dem, im → in dem; don't → do n't, I'm → I 'm, wheel-chair → wheel - chair.
2. **Сеть** (`train.py`, `parse.js → run`): слово → вектор слова (20 тыс. / 15 тыс. частых) + среднее векторов начал и концов слова (хеш, 16 384 корзины)
   + вид слова → BiLSTM 2 слоя × 128 → UPOS, XPOS (STTS / PTB), главное слово (biaffine), тип связи (biaffine).
   Дерево — алгоритм Чу — Лю — Эдмондса, у корня одно слово.
3. **Поля** (`sdParse.fields`): части предложения (главное, придаточное с союзом / относительным словом — `c: 1`, сочинённое),
   в каждой — V (спрягаемый глагол; в придаточном — последний), E (инфинитив, Partizip II, приставка, zu, to + глагол),
   блок на каждое зависимое глагола со своим поддеревом; роль — по связи (nsubj → S, obj → O, mark → B…) и словарям `LX`
   (когда / почему / как / где / прочее). Поправки под эталоны: sein + Partizip (Zustandspassiv) → O, падеж местоимения (mich, uns — не S),
   «Wo ist der Eingang?» — имя = подлежащее, предложная группа после имени — отдельный блок (кроме von), слово степени + прилагательное — один блок,
   обращение «Finn, …» и скобки — X.

## Шаг 4: признаки слова и темы Грамматики

- **Признаки слова** — новый выход сети (`train.py`): Case, Number, Gender, Person, Tense, Mood, VerbForm, Degree (как в UD), по маленькому слою на признак.
  В HDT Konjunktiv размечен как изъявительное (könnte → Mood=Ind|Tense=Pres), поэтому Mood и Tense сеть учит только на GSD (`NOFEAT`).
  Дополненные предложения (du / ihr, просьбы) получают свои признаки (Person=2, Mood=Imp). В `parse.js` — `w.ft = {Case: "Dat", …}`.
  `FW` — вес признаков в общей ошибке (1,5). Точность признаков печатается после каждой эпохи; на тестах UD — `ud_eval.js` (строка «признаки»).
- **`kerngr.js`** (`window.sdGram`, в Node — `require`): `await sdGram.topics(a, tl, {M: sdMorph, load})` → `{gr, cand, facts, why}`.
  1) **Правила** — по дереву, признакам и `morph.js` находят все темы, которые есть в предложении, с «доказательствами» (предлог, группа, глагол…)
     и силой находки 0–3 (`detectDE`, `detectEN`). `morph.js` нужен для смены гласной (fahren → fährt; эталоны берут и «ich fahre»), отделяемой приставки
     у инфинитива и причастия, n-Deklination и просьбы, которую сеть приняла за существительное («Erzähl …»).
  2) **Отбор** — таблица `TUNE` (между `/*TUNE{*/ … /*}TUNE*/`): две маленькие логистические модели, обученные **только на dev** половине эталонов:
     «покажем ли тему» (сила находки + какая другая сильная тема её подавляет + сколько сильных тем) и «главная ли тема». Пересчёт:
     ```bash
     node tools/kern/gr_cands.js /tmp/kern/gr_cands.json          # кандидаты для 995 эталонов (≈ 15 с)
     python3 tools/kern/gr_tune.py /tmp/kern/gr_cands.json --write # перекрёстная проверка на dev, запись TUNE в kerngr.js
     ```
     Печатает честную оценку (перекрёстная проверка внутри dev) и «подгонку» (на всём dev).
  3) **Объяснения** — `XDE`, `XEN`: на каждую тему 1–3 шаблона ru / uk со словами из предложения («После «mit» всегда дательный падеж: «mit dem Bus»»).
     В «Структуре» (`sx.js → whyAll`): 2–3 строки о порядке слов (`why`), дальше — по темам, всего до 6.
- **«Ядерные» темы** (`CORE` — одинаково в `kerngr.js` и `gr_tune.py`): время, залог, наклонение, строй предложения; при силе ≥ 2,75 показываются всегда.
- Экзамен тем — `node tools/kern/exam.js kern --part dev` (строка «темы Грамматики»); `--part test` смотреть один раз в конце шага.
  Итог 02.12 (HANDOFF 30): test — DE 75,8 %, EN 79,2 % (было 44 / 62 %); живая проверка 75 предложений Tatoeba — верны 98 % (DE) / 90 % (EN) показанных тем.

## Шаг 5: генератор вариантов (`kernvar.js`)

- `await sdVar.variants(a, tl, env)` — все варианты, прошедшие проверку обратным разбором; `await sdVar.pick(a, tl, env, 5)` — для «Варіантів» (разные семейства:
  проще, ответ, вопрос, отрицание, время, придаточное / модальный / пассив, порядок слов). `env = {M: sdMorph, load: загрузчик morph, P: sdParse, pload, G: sdGram}`;
  в Node `pload` — загрузчик весов из `run.js`. Без `env.P` проверки нет — такие варианты ученику не показывать.
- Как устроено: `build` (блоки → слова со стяжениями; ненадёжный разбор — отказ) → `clause` (одна главная часть: Vorfeld, глагол, Mittelfeld, вторая часть глагола,
  придаточные целиком; в английском — наречия при глаголе и «not» отдельно) → `genDE` / `genEN` (преобразования; формы — `morph.js`, падеж именной группы — `npCase`)
  → `check` (обратный разбор) → `explain` (строка ru / uk).
- Проверка и замер:
  ```bash
  node tools/kern/var_eval.js try "Am Wochenende fahre ich nach Berlin." de   # все варианты одного предложения, ✗ — с причиной отказа проверки
  node tools/kern/var_eval.js demo                                            # контрольные предложения DE / EN
  node tools/kern/var_eval.js run 150 --seed 1 --out /tmp/kern/run.json       # Tatoeba A1–B1 не из эталонов (--src sx — предложения сайта): покрытие, проход проверки
  node tools/kern/var_eval.js sample /tmp/kern/run.json 100 --seed 7          # случайные 100 показанных вариантов для ручной оценки (→ …_sample.json, поле ok: 1 / 0)
  node tools/kern/var_eval.js score tools/kern/var_judged.json                # итог ручной оценки
  ```
  Каждую новую выборку брать с новым `--seed` (и пулом, и выборкой): на старых выборках правила уже подогнаны.
  Итог 02.12 (HANDOFF 31): 4 выборки по 100 — 94 / 92 / 91 / 93, всего 92,5 % «можно показать» (DE 91,0 %, EN 94,2 %).
