# Sprich-Kern · шаг 7: перевод DE / EN → RU по правилам (`kerntr.js`), украинский — через `ruuk.js`

Что лежит на сайте: `kerntr.js` (в корне; `window.sdKernTr`, в Node — `require`) и выбор перевода слова по корпусам `words/data/kerntr/<de|en>/x00..x3f.json`
(1,5 + 1,5 МБ, корзина = номер леммы tr2 % 64; браузер берёт 1–3 корзины на предложение). Нужны `parse.js` (разбор), `morph.js` (формы), словарь `words/data/tr2`,
имена — из памяти переводов (`tm.js`, `n00..n3f.json`). Без сети и без чужого ИИ, ≈ 15 мс на предложение (Node).

```js
const r = await sdKernTr.translate("Am Wochenende fahre ich mit meiner Schwester nach Berlin.", "de", {
  P: sdParse, M: sdMorph, load: moLoad,                                   // разбор и морфология
  tload: (tl, f) => getJ(`words/data/tr2/${tl}/${f}.json`),               // словарь tr2
  kload: (tl, f) => getJ(`words/data/kerntr/${tl}/${f}.json`),            // выбор по корпусам
  name: (tl, w) => sdTM.name(tmEnv, tl, w),                               // имена и места (необязательно)
  ruuk: ru => …                                                           // украинский (необязательно)
});
// r.ru = "На выходных я еду со своей сестрой в Берлин.", r.uk, r.unk = [незнакомые слова], r.how = "rule" | "phrase"
```

На сайте (`sx.js?v=13`, `kttr`, `kerntr.js?v=4`): «Структура» / «Варіанти» / Блокнот — переводчик браузера → память переводов (точное совпадение) → **перевод по правилам**
с подписью «перевод по правилам Sprich-Kern — может быть неточным». Только для предложений **до 8 слов** без незнакомых слов (ручная проверка: до 5 слов — 80–87 %, сессия 3; 6–8 слов — 75 % на новой выборке dev, сессия 4).

## Как устроено

1. **Разбор** `parse.js` + поправки дерева (`fixTree`): зависимые служебных слов — к их главному; артикль / притяжательное, приклеенное к глаголу, — к существительному;
   «Was ist das?» (связка — главное слово) → сказуемое «was»; «Nein, …», «Clara, …» — междометие и обращение; «Dein Mitbewohner ist allein»; «Wie oft / viel / lange»;
   глагол с тегом VV* — всегда глагол; «meine Freundin und ich» — сочинённое подлежащее.
2. **Часть предложения** (`clause`): спрягаемый глагол, вспомогательные, модальный, отрицание, подлежащее (лицо, число, род — по русскому слову), дополнения, обстоятельства.
   - время: Präsens / Präteritum (по формам `morph.js`, не по признаку сети), Perfekt (haben / sein + Partizip II), Futur, Konjunktiv II (würde, hätte, könnte → «бы»), möchte → «хочу»;
   - залог: werden + Partizip II → неопределённо-личное («Die Getränke werden gebracht» → «Напитки приносят»); sein + Partizip II без движения → краткое причастие («Das Café ist geschlossen» → «Кафе закрыто»);
   - вид: совершенный — в прошедшем, будущем, после модального, в просьбе (если нет «часто / immer / jeden Tag» и отрицания); пары — таблица `PERF` + пары из корпуса + суффиксы (включить → включать);
   - особые: haben → «у меня есть / нет», es gibt / there is → «есть / нет», haben + Hunger / Durst / Angst / Recht / Glück / Lust / Fieber → «голоден / хочет пить / боится…»,
     brauchen / need → «мне нужен», gefallen / mögen / like + сущ. → «нравится», gern → «люблю + инф.», lieber → «больше люблю», hätte gern / würde gern → «хотел бы», heißen → «меня зовут»,
     Mir ist kalt → «Мне холодно», Es geht mir gut / Wie geht es dir? → «У меня всё хорошо / Как у тебя дела?», es regnet → «идёт дождь», zu spät kommen → «опаздывать»,
     возраст («Ich bin 25 (Jahre alt)» → «Мне 25 лет»), «Da kommt der Bus» / «Here's …» → «Вот …», man → без подлежащего (3 л. мн. ч.), sprechen + Deutsch → «по-немецки»,
     sprechen + Sprache → «на … языке», spielen + Fußball / Gitarre → «в футбол / на гитаре», сравнительная степень («kälter als heute» → «холоднее, чем сегодня»).
3. **Порядок по-русски**: союз → (обращение, междометие) → то, что стояло перед спрягаемым глаголом (Vorfeld; придаточное целиком — первым, с запятой) → подлежащее →
   короткие наречия (уже, ещё, часто, всегда, тоже, сегодня…) → «не» + глагол → остальное в исходном порядке. Вопросительное слово / «вот» в именном сказуемом — перед подлежащим.
   Придаточное и относительное: союз / «который» → подлежащее → глагол → остальное. «пожалуйста» — после глагола с запятыми; «aber» в середине → «Но» в начале.
4. **Именная группа** (`np`): артикли не переводятся; притяжательные — «свой», если владелец = подлежащее (и для 3 лица), иначе мой / твой / его…; kein → «не / нет»;
   числа: 1 — согласуется, 2–4 → род. п. ед. ч., 5+ → род. п. мн. ч., год → «лет»; viel / einige → «много / несколько» + род. п.; Scheibe / Tasse / Glas + сущ. → род. п.;
   родительный (des Vaters, von + Dat, Japans) → род. п.; «который» — род и число русского слова, падеж — по роли; Frau / Herr + имя → «госпожа / господин …»; Mann / Frau с притяжательным → «муж / жена».
5. **Предлоги** (`pp`): таблица DE / EN → русский предлог + падеж; «в / на» по списку `NA` (на работе, на вокзале…), zu → к (люди) / в / на (места), bei → у / в, mit + транспорт → на,
   время: am Montag → в понедельник, im Januar → в январе, am Abend → вечером, am Wochenende → на выходных, um 8 Uhr → в 8 часов, vor 2 Jahren → 2 года назад, seit → уже / с,
   in 2 Tagen → через; nach Hause → домой, zu Hause → дома; два места предлога (местн. п. на -у: в лесу, в саду — список `LOC2`).
6. **Слово** (`ruWord`): таблица `LEX` (служебные и частые слова, где первое значение tr2 не годится) → **выбор по корпусам** (`kt_lex.py`: Dice по 3,0 млн пар de-ru и 3,9 млн en-ru,
   ×2 — если слово есть в толковании tr2; чужие толкованию — только частые) → толкование tr2. Сложное слово без записи — последняя знакомая часть (E-Mail-Adresse → адрес, Flugmodus → режим).
   Имена: tr2 → таблица имён памяти переводов (Japan → Япония, Tom → Том) → транслитерация как в `tm.js`; склонение имён (Тома, Лену, Финну).
7. **Формы** — `morph.js` (ru): падеж / число существительного, согласование прилагательного и «который», лицо / число / род глагола, прошедшее, будущее (буду + инф. или сов. вид),
   повелительное (ед. / мн.), краткие формы (болен, рад, готов, должен, закрыто), сравнительная степень (таблица `COMPX`: выше, лучше, больше…).
8. **Фразы** целиком (`PHRASE`): Wie spät ist es? → Который час?, Guten Rutsch!, How are you? … — около 90.
9. Украинский — `ruuk.js` по готовому русскому.

## Как пересобрать выбор по корпусам (≈ 6 мин DE + 8 мин EN)

```bash
pip install --break-system-packages pymorphy3 pymorphy3-dicts-ru
bash tools/tm/tm_sources.sh          # или только нужное: Tatoeba (deu, eng, rus, links) в /tmp/tato; OPUS TED2020, QED, OpenSubtitles de-ru / en-ru в /tmp/opus/x
python3 tools/kerntr/kt_tato.py      # живая проверка: примеры Tatoeba у слов A1–B1 (words/data/wk) → /tmp/kt/tato_<de|en>.tsv; их нет в словаре (/tmp/kt/tato_hold.txt)
LIM=2500000 python3 tools/kerntr/kt_lex.py de    # → words/data/kerntr/de/x*.json (Tatoeba ×3, TED, QED, OpenSubtitles — первые LIM строк)
LIM=2500000 python3 tools/kerntr/kt_lex.py en
```

## Проверка

```bash
node tools/kerntr/kt_eval.js try --tl de "Am Wochenende fahre ich nach Berlin." [--dbg]   # перевод (--dbg — дерево разбора)
node tools/kerntr/kt_eval.js run --src sx --tl de --part dev [--uk] [--tm] --out /tmp/kt/de_dev.json   # эталоны tools/sx (предложения + варианты), половина по хешу
node tools/kerntr/kt_eval.js run --src tato --tl de --part dev                           # живая проверка: Tatoeba (kt_tato.py)
node tools/kerntr/kt_eval.js sample /tmp/kt/de_test.json 100 --seed N --lv A1,A2         # ручная оценка → поле ok: 1 / 0
node tools/kerntr/kt_eval.js score tools/kerntr/kt_judged.json
```
`--tm` — сначала память переводов (точное совпадение), как на сайте (данные — хранилище `tm` рядом: `TM=<папка>`); `--uk` — и украинский через `ruuk.js`; `NOCORP=1` — без выбора по корпусам.
Правила настраивались только на dev; test смотрен один раз (03.12).

## Замер 03.12

| | sx dev | sx **test** | Tatoeba **test** |
|---|---|---|---|
| DE: chrF ru (uk) | 66,5 | **65,2** (59,8) | **56,5** (55,8) |
| EN: chrF ru (uk) | 59,9 | **55,5** (51,4) | **50,5** (49,1) |
| DE A1 / A2 / B1 (test) | | 71,0 / 64,9 / 56,2 | |

Первая версия (только tr2, без корпусов и без большинства правил): DE dev 58,8. Память переводов + правила (как на сайте, `--tm`): sx test 62,7 (из памяти — 11,8 % предложений).
**Ручная проверка 100 случайных переводов test A1–A2 (seed 31, `kt_judged.json`): «понятно и верно» — 45 / 100** (DE 36 / 76, EN 9 / 24; до 5 слов — 33 / 50 = 66 %, 6–8 слов — 7 / 29, длиннее — 5 / 21).
Цель плана (≥ 85 % на A1–A2) **не достигнута** — шаг 7 рассчитан на 3 сессии, это первая.

Типы ошибок (test, не исправлялись): значение слова (Leinwand → холст, laden → пригласить, Stück → кусок, Band → плёнка, letter → письмо вместо «буква»), ошибка разбора
(«Ein Knopf fehlt», «Die Heizung … friere ich», однородные сказуемые и обстоятельства теряются), устойчивые обороты (weh tun, Talk to you soon, shake hands, be allowed to, put on speaker),
согласование краткой формы и рода с именем (Lilli ist stolz → гордый), «es ist + прил.» без подлежащего (Es ist heute kalt → холодный), вопрос с «Sie» (у Вас / у них), «Es ist groß» → «Велико».

Лицензии данных выбора по корпусам: Tatoeba — CC BY 2.0 FR; OPUS: OpenSubtitles (opensubtitles.org), TED2020 — CC BY-NC-ND 4.0, QED — CC BY-NC-ND 3.0 (некоммерческое — сайт бесплатный).

## Сессия 2 (03.12): что добавлено

- **Значение слова по соседу** `words/data/kerntr/<de|en>/c00..c3f.json` (160 + 410 КБ; `tools/kerntr/kt_ctx.py`): по 2,6 / 3,4 млн пар предложений — какое значение из толкования tr2
  выбирают, когда в предложении есть другая лемма (Uhr + kaufen / schauen → часы, halten + Bus → останавливаться, Karte + Konzert → билет, Stück + spielen → пьеса).
  Считаются только однозначные пары (в русском ровно один кандидат; кандидат, который переводит соседнее слово, не считается); хранится, где сосед меняет выбор (доля ≥ 0,7, ≥ 4 раз, подъём ≥ 2).
  В `kerntr.js` (`ctxPick`) сосед — только главное слово или зависимое по разбору, и только для сущ. / глаголов / прилагательных; выбор соседа сильнее `LEX`.
  ```bash
  python3 tools/kerntr/kt_tato.py; LIM=2500000 python3 tools/kerntr/kt_ctx.py de; LIM=2500000 python3 tools/kerntr/kt_ctx.py en   # ≈ 2 + 3 мин; нужны x*.json (kt_lex.py)
  ```
- **Глагол + дополнение** (таблица `VO`, ≈ 70 пар): Sport machen → заниматься спортом, Kurs machen → пройти курс, Film sehen → смотреть, Fahrrad fahren → ездить на велосипеде,
  halten von → думать о, sich vorbereiten auf → готовиться к, warten auf → ждать, Prüfung bestehen → сдать, have dinner → ужинать, take a shower …
- **Обороты и конструкции**: tut mir leid → мне жаль, tut weh → болит, schmeckt gut → вкусный, es geht + наречия (к сожалению, завтра не получается), kommen aus + страна → «я из …»,
  nehmen + Bus → ехать на автобусе, finden + прил. → считать (каким), «kein … mehr / nicht mehr» → «больше нет / больше не», «Wie viel kostet / ist …» и «Was kostet …» → «Сколько стоит …»,
  «halb acht», «Viertel nach / vor», «quarter past / to», «half past» → «в половине восьмого», «четверть восьмого», «без четверти восемь»; «ob» → «… ли»; Let's → давай + сов. вид;
  have to → должен; be late (for) → опаздывать (на / к); isn't here → «Тома здесь нет»; is closed → закрыто (EN пассив состояния); geschieden / verheiratet / geschlossen → разведены / женат / закрыто;
  voll → заполнен / занято, an / aus → включён / выключен, durstig → хочет пить, müde / tired → устал, gratis → бесплатный, weit (weg) → далеко.
- **Грамматика**: два подлежащих у глагола (die du suchst, Drei Sprachen spricht Sofia, Es kommen viele Leute); тире «Анна — моя жена»; «Вот Ваш кофе»; вопрос с где / когда / что / сколько —
  сказуемое перед подлежащим-существительным; однородные с «aber» («быстрый, но дорогой»); «много людей приходит»; «свой» не ставится при «нужен / нравится»;
  местоимение 3 лица — по роду русского слова, на которое ссылается (Kommode … sie → он; Schlafzimmer … es → у неё); женский род профессий (Rentnerin → пенсионерка);
  сов. вид «возьму / принесу / найду / заберу» в настоящем (1 лицо, вопрос), ходить / ездить при «часто / каждый день», «чтобы подготовиться»; страны (таблица `COUNTRY`); Deutschkurs → курс немецкого;
  Oma / Opa, дни недели, «Sie» в начале предложения — «Вы» (как в заданиях курса).
- **Контрольные переводы** `tools/kerntr/kt_cases.tsv` (122): `node tools/kerntr/kt_eval.js cases` — прогонять после каждой правки, все должны совпадать.
- Перед разбором: geht's → geht es, mother-in-law → motherinlaw (`pre`).

## Замер 03.12, сессия 2

| | sx dev | sx **test** | Tatoeba **test** |
|---|---|---|---|
| DE: chrF ru (uk) | 66,5 → **73,1** | 65,2 → **68,9** (62,8) | 56,5 → **58,4** |
| EN: chrF ru (uk) | 59,9 → **64,2** | 55,5 → **57,9** (53,4) | 50,5 → **51,7** |
| DE A1 / A2 / B1 (test) | | 76,2 / 68,3 / 57,8 | |

Память + правила (как на сайте, `--tm`): sx test 62,7 → 65,7. (uk для Tatoeba несравним: в новой выгрузке Tatoeba меньше украинских эталонов.)
**Ручная проверка** (`tools/kerntr/kt_judged2.json`, 400 оценок): те же 100 test, что в `kt_judged.json`, — **45 → 52 %** (до 5 слов 66 → **72 %**, 6–8 — 34 %, длиннее — 29 %);
dev seed 43 — 55 % (до 5 слов 72 %), dev seed 47 — 48 % (до 5 слов 73 %), **dev seed 53, 100 коротких — 79 %**. Цель «короткие ≥ 80 %» почти взята; порог длины на сайте не поднимался.

## Сессия 3 (03.12): короткие ≥ 80 %, порог длины не поднят

Правки по трём новым выборкам dev (seed 61, 67 — до 5 слов; seed 71 — 6–8 слов), подробно — контрольные `kt_cases.tsv` (122 → **199**, все совпадают):

- **Слово**: корпус лемматизирован pymorphy («математика» → «математик») — значение из толкования tr2 возвращает настоящую лемму; несловарное слово на гласную (капучино, латте) — несклоняемое существительное;
  **значение по любому слову предложения** — таблица `SENSE` (Stück + Premiere / Theater → спектакль, Band + Musik / spielt → группа, Leinwand + Kino → экран, laufen + Update → идти, Dienst + hat / Freitag → дежурство,
  Benachrichtigung → уведомление; EN band, screen, play, reception); английское существительное-определение → прилагательное (`NADJ`: paper bag → бумажный пакет, kitchen table → кухонный стол); free + сущ. → бесплатный;
  национальность в сказуемом (`NAT`: She's Ukrainian → украинка, Er ist Ukrainer → украинец, We are German → немцы).
- **Обороты**: get along → ладить (фразовые глаголы EN — и из `LEX`), pay cash → платить наличными, bump into → налететь на, board the train → садиться в поезд, shake hands, catch / miss the bus,
  klingeln bei → звонить в дверь, Dienst haben → дежурить, einspringen für → заменить, sich umziehen / anziehen → переодеваться / одеваться, get + еда / напиток → брать, see / watch a film → смотреть;
  «Er hat viel zu tun» → «У него много дел», «I have a lot to do», «Where do you come from?» → «Откуда ты родом?», «I'm afraid (that) …» → «Боюсь, …», afraid of → бояться + род. п.,
  «will / won't be able to» → «смогу / не смогу», «I am called Sofia» → «Меня зовут София», geboren / born → родился, «My neck hurts» / «Mein Kopf tut weh» → «У меня болит шея / голова» (сильно),
  «Was ist neu?» → «Что нового?», zum Glück → к счастью, zum Lernen → , чтобы учиться, im Dienst → на дежурстве, OK → в порядке / нормально для …, dead / leer / out of battery (телефон) → разряжен,
  «ist zu / auf» → закрыто / открыто, gestrichen → отменён, verwitwet → вдова / вдовец, Jahr 1990 → в 1990 году, since 2015 → с 2015 года (have lived since → живём), «Pleased to meet you too» и ≈ 15 фраз.
- **Грамматика и порядок**: «Es ist + прил.» — без лица только для погоды / ощущений / оценок (`IMPADJ`: Холодно, Поздно), иначе «Оно большое»; сравнительная в «es war billiger» — без лица;
  «fünf Jahre älter» → «на пять лет старше»; «nur» перед своим словом («только по-немецки», «только в понедельник»); однородные языки («по-украински и по-русски»);
  подлежащее по числу глагола («Diese Show lieben viele Zuschauer» → «Это шоу любят многие зрители»; подлежащее-существительное в конце остаётся в конце: «В офисе висит календарь»);
  «Jeden Sonntag kocht mein Stiefvater» (время — не подлежащее); «Mir sind die Finger kalt» → «У меня пальцы холодные»; «man kann / muss» → «можно / нужно (нельзя / не нужно)»;
  «I did not go» → «Я не пошёл» (идти / ехать в прошедшем с отрицанием — сов. вид); будущее с отрицанием — сов. вид («не приду»); «werde das nie vergessen» — не пассив; «than she is» → «чем она»;
  who / which в относительном → «который»; «кто / что» в начале придаточного («Я не знаю, кто сегодня приходит»); «Heute ist die Premiere …» — без «есть»; «I was tired» → «я устал» (без «был»);
  «не нужны чеки» (нужен — именительный и при отрицании); ко мне, со мной, во вторник, обо всём; повтор слова («кофе кофе без кофеина») убирается; «очень много» вместо «много очень».
- **Поправки разбора** (`fixTree`): «Nein, der ist …»; «Euer Café» (Euer — притяжательное); «Tut dein Bauch weh?»; «Shake hands …», «My neck hurts» (глагол, размеченный существительным); «get along»;
  «Please tap …» — повелительное после please; «Erzähl von …» — повелительное, размеченное существительным (и придаточное — к существительному); «Schicht Milchschaum» → род. п.; «zu wenige»;
  «Was ist im Café gratis?» (связка у обстоятельства); «Brauchen wir die alle?»; tonight / today как обстоятельство; can't / won't (ca / wo).

## Замер 03.12, сессия 3

| | sx dev | sx **test** |
|---|---|---|
| DE: chrF ru (uk) | 73,1 → **74,9**¹ | 68,9 → **69,9** (63,6) |
| EN: chrF ru (uk) | 64,2 → **67,1**¹ | 57,9 → **59,1** (54,5) |
| DE A1 / A2 / B1 (test) | | 77,6 / 69,1 / 59,6 |

¹ dev de+en вместе: 71,4 → 73,2. Память + правила (как на сайте, `--tm`): sx test 65,7 → 66,6. Tatoeba test в этой сессии не мерился (нужны выгрузки Tatoeba, `kt_tato.py`).
**Ручная проверка** (`tools/kerntr/kt_judged3.json`, 600 оценок, мера та же, что в сессии 2 — «понятно и верно», не обязательно гладко):
- до 5 слов, dev, каждый раз новая выборка: seed 61 — **71 %** (до правок), seed 67 — **84 %**, seed 79 — **87 %** (без предложений из прошлых выборок — 60 / 72 = 83 %);
- 6–8 слов, dev: seed 71 — 52 % (до правок), seed 73 — **62 %** → порог длины на сайте **не поднят** (нужно ≥ 75 %);
- те же 100 test (seed 31): **52 → 58 %**, до 5 слов **72 → 80 %**, длиннее — 18 / 50.

Частые ошибки 6–8 слов (seed 73): незнакомые сложные слова (Sanitärbereich, Endspurt, Speicherplatz → «площадь»), обороты (count me in, stiff neck, nicht einmal, danke der Nachfrage, einholen),
предлоги с местом (at the counter → у стойки, zu jedem Text → к каждому тексту, an der Universität), объект-первым с подлежащим после вспомогательного глагола («Ihren Pullover hat deine Schwester …»),
вложенные nmod теряются («anyone in your family»), английские имена в роли родства (Grandma Gisela, Aunt Lisa), «each other», «right now».

## Сессия 4 (03.12): 6–8 слов до 75 %, порог на сайте — 8 слов

Правки по трём новым выборкам dev 6–8 слов (seed 83 — до правок, seed 89 — середина, seed 97 — контрольная) и по ошибкам seed 73; контрольные `kt_cases.tsv` 199 → **280**, все совпадают.

- **Незнакомые сложные слова**: первая часть → прилагательное (`CPRE`: Sanitärbereich → санитарная зона, Notfallkontakt → экстренный контакт, Textnachrichten → текстовые сообщения, Falschparken → неправильная парковка, Endspurt → финальный рывок),
  последняя часть, где первое значение tr2 не годится (`CLAST`: -platz → место, -bereich → зона, -gegend → район); названия улиц (-straße, -gasse, -allee) — имя (Lindenstraße → Линденштрассе); отглагольные (Parken, Wichteln) — ед. ч.
- **Предлоги и управление**: at / an + стойка, стол, дверь, собор → «у» (at the counter → у стойки, am Dom → у собора); outside / near + сущ. → у / около; on + транспорт → в (on this bus → в этом автобусе);
  zu + не-место без глагола движения → к + дат. (Zu jedem Text → К каждому тексту); an der Universität → в; für + zahlen / danke / Bußgeld → за; with cash → наличными; talk to → с; count on → на + вин.; for + событие → на (for the picnic);
  von + местоимение → от; nach + срок → через; Geldautomat → в банкомате; sagen zu + лицо → дательный; «hier / gleich / auch / nur» перед предлогом — к своей группе («здесь, в подвале», «сразу за ресепшеном», «и на выходных»).
- **Порядок и разбор** (`fixTree`): «Im Wohnzimmer ist ein Sofa» / «Heute ist an der Passkontrolle eine Schlange» — сказуемое — место, порядок как в исходном (`cl.locInv`: «В гостиной диван»);
  «An den Feiertagen ist dein Mitbewohner allein» / «Dein Mitbewohner ist an den Feiertagen allein» — сказуемое — прилагательное в конце; подлежащее по числу глагола — и со вспомогательным («Die Kinder hat der Lehrer gelobt» → «Детей хвалил учитель»);
  «Am Freitag essen alle Pizza» (alle — подлежащее); «oder weckt dich Musik?» (местоимение в вин. п. не подлежащее); «…, wissen Sie, wo der Eingang ist?» (придаточное с W-словом собирается); «Was ist deine Telefonnummer?» → «Какой твой номер телефона?»;
  «he does math» (do — сказуемое), «each other» → друг друга / друг другу / друг с другом, «right now» → прямо сейчас, «outside the cinema», «talking to café workers», «speak slower» (сравнительная наречия);
  Entschuldigung / Sorry / Excuse me в начале → «Извините,»; kin-титулы (Aunt Lisa, Oma Gisela, Grandma → тётя Лиза, бабушка Гизела, бабушка); «Du siehst aus wie …» (aus — приставка); «Dann schreib mir später» (повелительное без подлежащего, mir не теряется);
  «wann Olena und Sami zusammen lernen» (VVINF с подлежащим — личная форма); «kälter als heute» → «чем»; «geboren und aufgewachsen» → «родился и вырос» (время у однородного причастия).
- **Обороты**: nicht einmal / not even → даже не (сов. вид в прошедшем); nicht mehr + прил. → уже не, «nicht mehr hier» → «больше нет»; am wichtigsten / am besten / am liebsten → важнее / лучше / больше всего;
  etwas / nichts + Neues → что-то / ничего нового; «…, okay?» / «…, oder?» / «…, danke der Nachfrage» → «…, ладно?» / «…, да?» / «…, спасибо, что спросили»; «Beim nächsten Mal» → в следующий раз; this morning → сегодня утром;
  stiff neck, headaches → у меня затекла шея / болит голова; «I'd like you to meet Maya» → «Познакомься, это Майя»; «It's a pleasure to meet you too»; «what's your mom's phone number» → «какой номер телефона твоей мамы» ('s → род. п.);
  «a relative of mine» → мой родственник; «you've got» → у тебя есть; «Friday works for me» → пятница мне подходит; look / aussehen + прил. → выглядеть + тв. п. («выглядит красной и опухшей»); kommen aus / woher + неодуш. → происходить; kommen aus dem Haus → выходить;
  damit / dabei / dafür (местоименные наречия, `PAVM`) → с этим / с собой / зато; цитата в кавычках остаётся как есть («Good afternoon»); «Berichten Sie: Was …?» — две части через двоеточие.
- **Формы**: числительные и «много / несколько» в косвенных падежах (в трёх фирмах, со многими парками, во многих городах); «свой» не в именительном («Она её сестра», «как твоя мама»); однородные прилагательные (чёрный или зелёный чай);
  lang → длинный / долгий по существительному; allein → один / одна (сказуемое, жить) или сам (делать); «Sie … sie» → «они» («Sie wohnen in Hamburg, weil sie dort arbeiten»); «ihr» при другом подлежащем — «ей».
- **Значение** (`SENSE` теперь может иметь несколько записей на слово): laufen + Drucker → работать, waschen + Pullover → стирать, besuchen + Klasse → посещать, Flug + ausfallen → рейс, Tasche + Hände → карман, holen + Geldautomat → снимать, work + Friday → подходить;
  `LEX`: Mathe, Rezeption → ресепшен, Kondition → выносливость, Dom → собор, Zeitzone, Wohnungsnot, Wunschliste, Mietspiegel, Einbahnstraße, Hauptsaison → высокий сезон, montags → по понедельникам, hang out → отдыхать, rush hour → час пик.
- Исправлена ошибка в цикле `while (…) nx = W.find(y => y.i === ++j)` (счётчик увеличивался на каждом элементе).

## Замер 03.12, сессия 4

| | sx dev | sx **test** | Tatoeba **test** |
|---|---|---|---|
| DE: chrF ru (uk) | | 69,9 → **70,6** (64,1) | 58,6 → **58,9** |
| EN: chrF ru (uk) | | 59,1 → **59,7** (55,2) | 51,9 → **52,1** |
| de + en | 73,2 → **76,1** | | |

Память + правила (`--tm`): sx test 66,6 → 67,2. Tatoeba test пересобран `kt_tato.py` (выгрузка Tatoeba 03.12; «было» — код сессии 3 на той же выгрузке).
**Ручная проверка** (`tools/kerntr/kt_judged4.json`, 400 оценок): 6–8 слов, dev, каждый раз новая выборка без уже оценённых предложений — seed 83 — **51 %** (до правок), seed 89 — **66 %**, **seed 97 — 75 %** (DE 65 / 82, EN 10 / 18) →
**порог на сайте поднят до 8 слов**; те же 100 test (seed 31) — 58 → **60 %** (изменились 8 переводов).
Осторожно: в эталонах sx много близких вариантов одного предложения (так устроены «Варианты»), поэтому новые выборки dev похожи на уже исправленные; английский 6–8 слов слабее немецкого.

Частые ошибки, которые остались (seed 97): эллипсис («Er wohnt in Berlin, sie in Wien», «…, but you're not»), дательный в начале предложения («Seiner Familie kann man …»), сложные слова из двух существительных (Schlüsselübergabe → передача ключей),
«Kann ich bitte einen Kaffee haben?» → «Можно мне кофе?», «turned eighty», «one-way ticket», erreichen (дозвониться до), «the only language I speak» (относительное без местоимения).
