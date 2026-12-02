# Sprich-Kern · шаг 3: свой разборщик предложений

Что лежит на сайте: `parse.js` (в корне) + `words/data/kern/<de|en>/model.bin` (веса, 8 бит) и `meta.json` (словарь, теги, метки).
Подключение — `sx.js` (`sxKern`): выделенное предложение без готового эталона разбирает Sprich-Kern; если `parse.js` не загрузился — правила `sxRules`.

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
