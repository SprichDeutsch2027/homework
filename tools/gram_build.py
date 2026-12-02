"""Раздел «Грамматика»: темы, которые обсуждают наши персонажи → words/data/gram/{de,en}.json
Тема: id, уровень, заголовок, подзаголовок ru/uk, два персонажа (cast), реплики [кто 0/1, ru, uk, пример*], таблица, 5 заданий.
В примерах *звёздочками* выделяется то, о чём речь. Задание: [фраза с ___, варианты, номер верного, почему ru, почему uk].
Персонажи — спрайты words/img/loc/sp/<имя>_<idle|talk|cheer|oops>.webp: irina, danya, igor, nika, lyuda, vitya, rosa, amir, malysh.
    python3 tools/gram_build.py"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

DE = [
 dict(id="sein", lv="A1", t="sein: ich bin, du bist …", ru="Глагол «быть»", uk="Дієслово «бути»", cast=["irina", "danya"],
  lines=[[1, "Как сказать «я — Даня»? Просто «Ich Danya»?", "Як сказати «я — Даня»? Просто «Ich Danya»?"],
         [0, "Нет, по-немецки глагол нужен всегда: «я есть Даня».", "Ні, німецькою дієслово потрібне завжди: «я є Даня».", "Ich *bin* Danya."],
         [0, "У sein свои формы — их просто запоминаем.", "У sein свої форми — їх просто запам'ятовуємо.", "Du *bist* nett. Er *ist* hier. Wir *sind* Freunde."],
         [1, "А «вы» вежливо?", "А «ви» ввічливо?"],
         [0, "Sie sind — как «они»: с большой буквы.", "Sie sind — як «вони»: з великої літери.", "*Sind* Sie Frau Koch?"]],
  table=[["ich", "bin"], ["du", "bist"], ["er / sie / es", "ist"], ["wir", "sind"], ["ihr", "seid"], ["sie / Sie", "sind"]],
  quiz=[["Ich ___ müde.", ["bin", "bist", "ist"], 0, "ich → bin", "ich → bin"], ["Du ___ mein Freund.", ["sind", "bist", "seid"], 1, "du → bist", "du → bist"],
        ["Wir ___ in Berlin.", ["sind", "ist", "seid"], 0, "wir → sind", "wir → sind"], ["Ihr ___ super!", ["sind", "seid", "bist"], 1, "ihr → seid", "ihr → seid"],
        ["Das ___ Lea.", ["bin", "sind", "ist"], 2, "das (она/это) → ist", "das (вона/це) → ist"]]),
 dict(id="praesens", lv="A1", t="Präsens: ich wohne, du wohnst", ru="Настоящее время: окончания", uk="Теперішній час: закінчення", cast=["rosa", "malysh"],
  lines=[[1, "Почему «ich wohne», а «du wohnst»?", "Чому «ich wohne», а «du wohnst»?"],
         [0, "Берём основу без -en: wohn-. И добавляем окончание по лицу.", "Беремо основу без -en: wohn-. І додаємо закінчення за особою.", "ich wohn*e*, du wohn*st*, er wohn*t*"],
         [0, "Мы, они и Sie — как инфинитив.", "Ми, вони і Sie — як інфінітив.", "wir wohn*en*, sie wohn*en*"],
         [1, "А если основа на -t, как arbeit-?", "А якщо основа на -t, як arbeit-?"],
         [0, "Вставляем -e-, чтобы легче говорить.", "Вставляємо -e-, щоб легше вимовляти.", "du arbeit*est*, er arbeit*et*"]],
  table=[["ich", "-e", "wohne"], ["du", "-st", "wohnst"], ["er/sie/es", "-t", "wohnt"], ["wir", "-en", "wohnen"], ["ihr", "-t", "wohnt"], ["sie/Sie", "-en", "wohnen"]],
  quiz=[["Er ___ in Köln.", ["wohne", "wohnt", "wohnen"], 1, "er → -t", "er → -t"], ["Ich ___ Deutsch.", ["lerne", "lernst", "lernt"], 0, "ich → -e", "ich → -e"],
        ["Du ___ viel.", ["arbeitst", "arbeitest", "arbeiten"], 1, "основа на -t: -est", "основа на -t: -est"],
        ["Wir ___ Tee.", ["trinkt", "trinken", "trinke"], 1, "wir → -en", "wir → -en"], ["Ihr ___ gut.", ["spielt", "spielen", "spielst"], 0, "ihr → -t", "ihr → -t"]]),
 dict(id="fragen", lv="A1", t="W-Fragen & Ja/Nein-Fragen", ru="Как задать вопрос", uk="Як поставити запитання", cast=["igor", "nika"],
  lines=[[1, "Как спросить «Ты живёшь в Берлине?»", "Як запитати «Ти живеш у Берліні?»"],
         [0, "Глагол ставим на первое место — и вопрос готов.", "Дієслово ставимо на перше місце — і питання готове.", "*Wohnst* du in Berlin?"],
         [1, "А с «где», «что», «как»?", "А з «де», «що», «як»?"],
         [0, "Сначала вопросительное слово, сразу за ним — глагол.", "Спочатку питальне слово, одразу за ним — дієслово.", "*Wo* *wohnst* du? *Was* *machst* du?"],
         [0, "Глагол всегда второй, а в вопросе «да/нет» — первый.", "Дієслово завжди друге, а в питанні «так/ні» — перше."]],
  table=[["wer?", "{кто?||хто?}"], ["was?", "{что?||що?}"], ["wo?", "{где?||де?}"], ["woher?", "{откуда?||звідки?}"], ["wie?", "{как?||як?}"], ["wann?", "{когда?||коли?}"]],
  quiz=[["___ du Kaffee? — Ja, gern.", ["Trinkst", "Was trinkst", "Du trinkst"], 0, "вопрос да/нет: глагол первый", "питання так/ні: дієслово перше"],
        ["___ kommst du? — Aus Kyjiw.", ["Wo", "Woher", "Wer"], 1, "откуда → woher", "звідки → woher"], ["___ heißt du? — Lea.", ["Wie", "Was", "Wo"], 0, "как зовут → wie", "як звати → wie"],
        ["Wo ___? ", ["du wohnst", "wohnst du", "wohnen du"], 1, "после W-слова сразу глагол", "після W-слова одразу дієслово"],
        ["___ ist das? — Das ist Finn.", ["Was", "Wer", "Wie"], 1, "о человеке → wer", "про людину → wer"]]),
 dict(id="haben", lv="A1", t="haben: ich habe, du hast", ru="Глагол «иметь»", uk="Дієслово «мати»", cast=["lyuda", "vitya"],
  lines=[[1, "«У меня есть кот» — как это?", "«У мене є кіт» — як це?"],
         [0, "По-немецки «я имею кота»: ich habe.", "Німецькою «я маю кота»: ich habe.", "Ich *habe* eine Katze."],
         [0, "Осторожно: du hast, er hat — без b.", "Обережно: du hast, er hat — без b.", "Du *hast* Zeit. Sie *hat* Hunger."],
         [1, "Hunger — это «голод»? То есть «она имеет голод»?", "Hunger — це «голод»? Тобто «вона має голод»?"],
         [0, "Да! Hunger haben, Durst haben, Zeit haben — так и говорят.", "Так! Hunger haben, Durst haben, Zeit haben — так і кажуть."]],
  table=[["ich", "habe"], ["du", "hast"], ["er/sie/es", "hat"], ["wir", "haben"], ["ihr", "habt"], ["sie/Sie", "haben"]],
  quiz=[["Ich ___ einen Bruder.", ["hat", "habe", "hast"], 1, "ich → habe", "ich → habe"], ["Er ___ keine Zeit.", ["hat", "habt", "haben"], 0, "er → hat", "er → hat"],
        ["___ du Durst?", ["Hat", "Hast", "Habe"], 1, "du → hast", "du → hast"], ["Wir ___ Hunger.", ["haben", "habt", "hat"], 0, "wir → haben", "wir → haben"],
        ["Ihr ___ ein Auto.", ["haben", "habt", "hast"], 1, "ihr → habt", "ihr → habt"]]),
 dict(id="artikel", lv="A1", t="der, die, das · ein, eine", ru="Артикли и род", uk="Артиклі й рід", cast=["irina", "danya"],
  lines=[[1, "Зачем столько артиклей?", "Навіщо стільки артиклів?"],
         [0, "У каждого существительного свой род: der — мужской, die — женский, das — средний.", "У кожного іменника свій рід: der — чоловічий, die — жіночий, das — середній.", "*der* Tisch, *die* Lampe, *das* Buch"],
         [0, "Если предмет новый, «какой-то» — ein или eine.", "Якщо предмет новий, «якийсь» — ein або eine.", "Das ist *ein* Tisch. Das ist *eine* Lampe."],
         [1, "А как узнать род?", "А як дізнатися рід?"],
         [0, "Учи слово сразу с артиклем. Подсказки: -ung, -heit, -keit — die; -chen — das.", "Вчи слово одразу з артиклем. Підказки: -ung, -heit, -keit — die; -chen — das.", "*die* Zeitung, *das* Mädchen"]],
  table=[["m", "der", "ein"], ["f", "die", "eine"], ["n", "das", "ein"], ["Pl.", "die", "—"]],
  quiz=[["___ Zeitung liegt hier.", ["Der", "Die", "Das"], 1, "-ung → die", "-ung → die"], ["Das ist ___ Buch.", ["ein", "eine", "einen"], 0, "das Buch → ein", "das Buch → ein"],
        ["___ Mädchen spielt.", ["Der", "Die", "Das"], 2, "-chen → das", "-chen → das"], ["Das ist ___ Lampe.", ["ein", "eine", "der"], 1, "die Lampe → eine", "die Lampe → eine"],
        ["___ Tisch ist neu.", ["Der", "Die", "Das"], 0, "der Tisch", "der Tisch"]]),
 dict(id="plural", lv="A1", t="Plural: Bücher, Lampen, Autos", ru="Множественное число", uk="Множина", cast=["amir", "malysh"],
  lines=[[1, "Один Buch — два Buchs?", "Один Buch — два Buchs?"],
         [0, "Нет, у немцев несколько типов: -e, -er, -(e)n, -s и с умлаутом.", "Ні, у німців кілька типів: -e, -er, -(e)n, -s і з умлаутом.", "das Buch → die B*ü*ch*er*"],
         [0, "Женские часто получают -n или -en.", "Жіночі часто отримують -n або -en.", "die Lampe → die Lampe*n*, die Zeitung → die Zeitung*en*"],
         [0, "Иностранные слова — просто -s.", "Іноземні слова — просто -s.", "das Auto → die Auto*s*"],
         [1, "А артикль?", "А артикль?"],
         [0, "Во множественном — всегда die.", "У множині — завжди die.", "*die* Tische, *die* Kinder"]],
  table=[["-e", "der Tisch → die Tische"], ["-er (¨)", "das Kind → die Kinder, das Buch → die Bücher"], ["-(e)n", "die Frau → die Frauen"], ["-s", "das Handy → die Handys"], ["¨", "die Mutter → die Mütter"]],
  quiz=[["eine Lampe, zwei ___", ["Lampes", "Lampen", "Lampe"], 1, "die Lampe → -n", "die Lampe → -n"], ["ein Auto, drei ___", ["Autos", "Auten", "Autoe"], 0, "иностранное → -s", "іноземне → -s"],
        ["ein Kind, viele ___", ["Kinds", "Kinden", "Kinder"], 2, "das Kind → -er", "das Kind → -er"], ["___ Bücher sind neu.", ["Der", "Die", "Das"], 1, "мн. ч. → die", "мн. → die"],
        ["ein Tisch, zwei ___", ["Tische", "Tischen", "Tischs"], 0, "der Tisch → -e", "der Tisch → -e"]]),
 dict(id="akkusativ", lv="A1", t="Akkusativ: den, einen", ru="Винительный падеж", uk="Знахідний відмінок", cast=["igor", "nika"],
  lines=[[1, "«Ich kaufe der Tisch» — правильно?", "«Ich kaufe der Tisch» — правильно?"],
         [0, "Почти! Кого? Что? — это Akkusativ. Меняется только мужской род.", "Майже! Кого? Що? — це Akkusativ. Змінюється тільки чоловічий рід.", "Ich kaufe *den* Tisch."],
         [0, "ein → einen, kein → keinen, mein → meinen.", "ein → einen, kein → keinen, mein → meinen.", "Ich habe *einen* Bruder."],
         [1, "А die и das?", "А die і das?"],
         [0, "Остаются как были. Повезло!", "Лишаються як були. Пощастило!", "Ich sehe *die* Katze und *das* Haus."]],
  table=[["m", "der → den", "ein → einen"], ["f", "die", "eine"], ["n", "das", "ein"], ["Pl.", "die", "—"]],
  quiz=[["Ich sehe ___ Mann.", ["der", "den", "dem"], 1, "м. р., кого? → den", "ч. р., кого? → den"], ["Wir haben ___ Hund.", ["ein", "einen", "eine"], 1, "der Hund → einen", "der Hund → einen"],
        ["Sie kauft ___ Lampe.", ["die", "den", "einen"], 0, "ж. р. не меняется", "ж. р. не змінюється"], ["Ich brauche ___ Auto.", ["einen", "ein", "eine"], 1, "ср. р. не меняется", "с. р. не змінюється"],
        ["Er trinkt ___ Kaffee.", ["der", "den", "das"], 1, "der Kaffee → den", "der Kaffee → den"]]),
 dict(id="negation", lv="A1", t="nicht oder kein?", ru="Отрицание", uk="Заперечення", cast=["lyuda", "vitya"],
  lines=[[1, "Когда «nicht», а когда «kein»?", "Коли «nicht», а коли «kein»?"],
         [0, "kein — вместо ein или без артикля: «нет никакого».", "kein — замість ein або без артикля: «немає жодного».", "Ich habe *kein* Auto. Ich habe *keine* Zeit."],
         [0, "nicht — для всего остального: глаголы, прилагательные, имена, der/die/das.", "nicht — для всього іншого: дієслова, прикметники, імена, der/die/das.", "Ich komme *nicht*. Das ist *nicht* gut."],
         [1, "А «это не Лея»?", "А «це не Лея»?"],
         [0, "Имя без артикля — значит nicht.", "Ім'я без артикля — значить nicht.", "Das ist *nicht* Lea."]],
  table=[["ein Auto → kein Auto", "kein"], ["Zeit → keine Zeit", "kein"], ["Ich komme → Ich komme nicht", "nicht"], ["gut → nicht gut", "nicht"]],
  quiz=[["Ich habe ___ Hunger.", ["nicht", "keinen", "kein"], 1, "Hunger без артикля, м. р., Akk → keinen", "Hunger без артикля, ч. р., Akk → keinen"],
        ["Das Wetter ist ___ schön.", ["kein", "nicht", "keine"], 1, "прилагательное → nicht", "прикметник → nicht"], ["Wir haben ___ Kinder.", ["nicht", "keine", "kein"], 1, "мн. ч. → keine", "множина → keine"],
        ["Er arbeitet heute ___.", ["nicht", "kein", "keine"], 0, "глагол → nicht", "дієслово → nicht"], ["Das ist ___ Problem.", ["nicht", "kein", "keine"], 1, "ein Problem → kein", "ein Problem → kein"]]),
 dict(id="possessiv", lv="A1", t="mein, dein, sein, ihr …", ru="Притяжательные слова", uk="Присвійні слова", cast=["rosa", "malysh"],
  lines=[[1, "Как сказать «моя мама»?", "Як сказати «моя мама»?"],
         [0, "mein + окончание как у ein: meine Mutter, mein Vater.", "mein + закінчення як у ein: meine Mutter, mein Vater.", "*Meine* Mutter heißt Rosa."],
         [0, "Его — sein, её — ihr. Смотри, чьё — у кого.", "Його — sein, її — ihr. Дивись, чиє — у кого.", "Das ist Finn und *sein* Hund. Das ist Lea und *ihre* Katze."],
         [1, "А «наш» и «ваш»?", "А «наш» і «ваш»?"],
         [0, "unser, euer, вежливо — Ihr с большой буквы.", "unser, euer, ввічливо — Ihr з великої літери.", "*Unser* Haus. Ist das *Ihr* Koffer?"]],
  table=[["ich", "mein / meine"], ["du", "dein / deine"], ["er, es", "sein / seine"], ["sie", "ihr / ihre"], ["wir", "unser / unsere"], ["ihr", "euer / eure"], ["Sie", "Ihr / Ihre"]],
  quiz=[["Das ist ___ Schwester {(моя)||(моя)}.", ["mein", "meine", "meinen"], 1, "die Schwester → meine", "die Schwester → meine"], ["Finn und ___ Vater.", ["ihr", "sein", "seine"], 1, "у Финна → sein", "у Фінна → sein"],
        ["Lea und ___ Bruder.", ["sein", "ihr", "ihre"], 1, "у Леи, der Bruder → ihr", "у Леї, der Bruder → ihr"], ["Ist das ___ Tasche, Frau Koch?", ["Ihre", "ihre", "deine"], 0, "вежливо → Ihre", "ввічливо → Ihre"],
        ["Wo ist ___ Auto {(наше)||(наше)}?", ["unser", "unsere", "euer"], 0, "das Auto → unser", "das Auto → unser"]]),
 dict(id="modal", lv="A1", t="können, müssen, möchten", ru="Модальные глаголы", uk="Модальні дієслова", cast=["igor", "nika"],
  lines=[[1, "«Я могу плавать» — ich kann schwimmen?", "«Я вмію плавати» — ich kann schwimmen?"],
         [0, "Да! Модальный глагол на втором месте, второй глагол — в конец, в инфинитиве.", "Так! Модальне дієслово на другому місці, друге — в кінець, в інфінітиві.", "Ich *kann* gut *schwimmen*."],
         [0, "ich и er — одинаково и без окончания: ich kann, er kann.", "ich і er — однаково й без закінчення: ich kann, er kann.", "Er *muss* heute *arbeiten*."],
         [1, "А вежливо «я хотел бы»?", "А ввічливо «я хотів би»?"],
         [0, "möchte — самое вежливое «хочу».", "möchte — найввічливіше «хочу».", "Ich *möchte* einen Kaffee *bestellen*."]],
  table=[["können", "ich kann, du kannst, er kann, wir können"], ["müssen", "ich muss, du musst, er muss, wir müssen"], ["möchten", "ich möchte, du möchtest, er möchte, wir möchten"], ["wollen", "ich will, du willst, er will, wir wollen"]],
  quiz=[["Ich ___ heute nicht kommen.", ["kann", "kannst", "können"], 0, "ich → kann", "ich → kann"], ["Du ___ mehr schlafen.", ["muss", "musst", "müssen"], 1, "du → musst", "du → musst"],
        ["Wir möchten ein Eis ___.", ["essen", "essen wir", "isst"], 0, "второй глагол — в конце, инфинитив", "друге дієслово — в кінці, інфінітив"],
        ["Er ___ Gitarre spielen.", ["kannst", "kann", "können"], 1, "er → kann", "er → kann"], ["___ Sie mir helfen?", ["Können", "Kann", "Kannst"], 0, "Sie → können", "Sie → können"]]),
 dict(id="trennbar", lv="A1", t="Trennbare Verben: aufstehen", ru="Отделяемые приставки", uk="Відокремлювані префікси", cast=["lyuda", "vitya"],
  lines=[[1, "Почему «ich stehe um 7 Uhr auf»? Куда делось aufstehen?", "Чому «ich stehe um 7 Uhr auf»? Куди поділося aufstehen?"],
         [0, "Приставка отрывается и улетает в конец предложения.", "Префікс відривається й летить у кінець речення.", "Ich *stehe* um 7 Uhr *auf*."],
         [0, "Ударная приставка — отделяемая: auf-, an-, ein-, aus-, mit-, fern-…", "Наголошений префікс — відокремлюваний: auf-, an-, ein-, aus-, mit-, fern-…", "Er *ruft* seine Mutter *an*. Wir *kaufen* im Supermarkt *ein*."],
         [1, "А с können?", "А з können?"],
         [0, "Тогда глагол целиком в конце — вместе.", "Тоді дієслово цілком у кінці — разом.", "Ich kann morgen nicht *mitkommen*."]],
  table=[["aufstehen", "Ich stehe früh auf."], ["anrufen", "Ich rufe dich an."], ["einkaufen", "Wir kaufen ein."], ["fernsehen", "Er sieht fern."], ["mitkommen", "Kommst du mit?"]],
  quiz=[["Ich ___ um 6 Uhr ___. (aufstehen)", ["stehe … auf", "aufstehe … —", "stehe … an"], 0, "приставка — в конец", "префікс — у кінець"],
        ["___ du mich morgen ___? (anrufen)", ["Rufst … an", "Anrufst … —", "Rufst … auf"], 0, "вопрос: глагол первый, an — в конце", "питання: дієслово перше, an — у кінці"],
        ["Wir möchten heute ___.", ["einkaufen", "kaufen ein", "ein kaufen"], 0, "с модальным — вместе в конце", "з модальним — разом у кінці"],
        ["Er ___ jeden Abend ___.", ["sieht … fern", "fernsieht … —", "sieht … an"], 0, "fernsehen → sieht … fern", "fernsehen → sieht … fern"],
        ["Kommst du ___?", ["mit", "an", "auf"], 0, "mitkommen", "mitkommen"]]),
 dict(id="dativ", lv="A2", t="Dativ: mit dem, bei der, zum", ru="Дательный после mit, bei, zu…", uk="Давальний після mit, bei, zu…", cast=["amir", "malysh"],
  lines=[[1, "«Ich fahre mit der Bus» — так?", "«Ich fahre mit der Bus» — так?"],
         [0, "После mit, bei, zu, nach, von, aus, seit — всегда Dativ.", "Після mit, bei, zu, nach, von, aus, seit — завжди Dativ.", "Ich fahre *mit dem* Bus."],
         [0, "der и das → dem, die → der, во мн. ч. → den + -n.", "der і das → dem, die → der, у множині → den + -n.", "bei *der* Ärztin, mit *den* Kinder*n*"],
         [1, "А zum и zur?", "А zum і zur?"],
         [0, "Это сокращения: zu dem = zum, zu der = zur.", "Це скорочення: zu dem = zum, zu der = zur.", "Ich gehe *zum* Arzt und dann *zur* Post."]],
  table=[["m", "dem / einem"], ["f", "der / einer"], ["n", "dem / einem"], ["Pl.", "den … -n"]],
  quiz=[["Ich fahre mit ___ Zug.", ["der", "dem", "den"], 1, "der Zug → mit dem", "der Zug → mit dem"], ["Sie wohnt bei ___ Oma.", ["der", "die", "dem"], 0, "die Oma → bei der", "die Oma → bei der"],
        ["Ich gehe ___ Bahnhof.", ["zur", "zum", "zu die"], 1, "der Bahnhof → zum", "der Bahnhof → zum"], ["Wir spielen mit den ___.", ["Kinder", "Kindern", "Kinds"], 1, "Dativ мн. ч. → -n", "Dativ мн. → -n"],
        ["Er kommt aus ___ Schweiz.", ["die", "der", "dem"], 1, "die Schweiz → aus der", "die Schweiz → aus der"]]),
 dict(id="perfekt", lv="A2", t="Perfekt: ich habe gemacht, ich bin gefahren", ru="Прошедшее разговорное", uk="Минулий розмовний", cast=["irina", "danya"],
  lines=[[1, "Как сказать, что я вчера играл?", "Як сказати, що я вчора грав?"],
         [0, "haben на втором месте + Partizip II в конце.", "haben на другому місці + Partizip II у кінці.", "Ich *habe* gestern Fußball *gespielt*."],
         [0, "Правильные: ge- + основа + -t. Неправильные часто -en.", "Правильні: ge- + основа + -t. Неправильні часто -en.", "machen → *gemacht*, sehen → *gesehen*"],
         [1, "А когда sein вместо haben?", "А коли sein замість haben?"],
         [0, "Когда движение из точки в точку или изменение: gehen, fahren, kommen, aufstehen.", "Коли рух з точки в точку чи зміна: gehen, fahren, kommen, aufstehen.", "Wir *sind* nach Wien *gefahren*."]],
  table=[["haben", "gemacht, gekauft, gesehen, gegessen"], ["sein", "gegangen, gefahren, gekommen, aufgestanden"], ["{без ge-||без ge-}", "-ieren: studiert; be-/ver-: bezahlt, verstanden"]],
  quiz=[["Ich ___ ein Buch gelesen.", ["habe", "bin", "hat"], 0, "lesen — без движения → haben", "lesen — без руху → haben"], ["Sie ___ nach Hause gegangen.", ["hat", "ist", "haben"], 1, "движение → sein", "рух → sein"],
        ["Wir haben Pizza ___.", ["gegessen", "geessen", "essen"], 0, "essen → gegessen", "essen → gegessen"], ["Er hat Medizin ___.", ["gestudiert", "studiert", "studieren"], 1, "-ieren → без ge-", "-ieren → без ge-"],
        ["Ich bin um 7 Uhr ___.", ["aufgestanden", "geaufstanden", "aufgesteht"], 0, "отделяемая: auf-ge-standen", "відокремлюваний: auf-ge-standen"]]),
 dict(id="zeit", lv="A1", t="am, um, im: Zeit", ru="Предлоги времени", uk="Прийменники часу", cast=["rosa", "malysh"],
  lines=[[1, "Am Montag, um 8 Uhr, im Mai — почему разные?", "Am Montag, um 8 Uhr, im Mai — чому різні?"],
         [0, "um — точное время по часам.", "um — точний час за годинником.", "Der Kurs beginnt *um* 8 Uhr."],
         [0, "am — дни и части дня.", "am — дні й частини дня.", "*am* Montag, *am* Abend, *am* Wochenende"],
         [0, "im — месяцы и времена года.", "im — місяці й пори року.", "*im* Mai, *im* Sommer"],
         [1, "А ночь?", "А ніч?"],
         [0, "Исключение: in der Nacht.", "Виняток: in der Nacht.", "*In der* Nacht schlafe ich."]],
  table=[["um", "8 Uhr, halb drei"], ["am", "Montag, Abend, Wochenende, 3. Mai"], ["im", "Mai, Sommer, Winter"], ["in der", "Nacht"]],
  quiz=[["Wir treffen uns ___ 18 Uhr.", ["am", "um", "im"], 1, "время по часам → um", "час за годинником → um"], ["___ Sonntag schlafe ich lange.", ["Am", "Um", "Im"], 0, "день → am", "день → am"],
        ["Mein Geburtstag ist ___ Juli.", ["am", "im", "um"], 1, "месяц → im", "місяць → im"], ["___ Abend sehe ich fern.", ["Am", "Im", "Um"], 0, "часть дня → am", "частина дня → am"],
        ["___ Winter ist es kalt.", ["Am", "Im", "Um"], 1, "время года → im", "пора року → im"]]),
 dict(id="weil", lv="A2", t="weil, dass: Verb am Ende", ru="Придаточные: глагол в конец", uk="Підрядні: дієслово в кінець", cast=["igor", "nika"],
  lines=[[1, "«Ich bleibe zu Hause, weil ich bin krank» — нормально?", "«Ich bleibe zu Hause, weil ich bin krank» — нормально?"],
         [0, "Почти. После weil и dass глагол уезжает в самый конец.", "Майже. Після weil і dass дієслово їде в самий кінець.", "…, weil ich krank *bin*."],
         [0, "То же с dass, wenn, ob, obwohl.", "Те саме з dass, wenn, ob, obwohl.", "Ich glaube, dass er heute *kommt*."],
         [1, "А если два глагола?", "А якщо два дієслова?"],
         [0, "Спрягаемый — самый последний.", "Відмінюване — найостанніше.", "…, weil ich arbeiten *muss*."]],
  table=[["weil", "{потому что||бо}"], ["dass", "{что||що}"], ["wenn", "{если, когда||якщо, коли}"], ["ob", "{ли||чи}"], ["obwohl", "{хотя||хоча}"]],
  quiz=[["Ich lerne Deutsch, weil ich in Wien ___.", ["arbeite", "arbeite ich", "ich arbeite"], 0, "weil → глагол в конце", "weil → дієслово в кінці"],
        ["Er sagt, dass er keine Zeit ___.", ["hat", "haben", "hat er"], 0, "dass → глагол в конце", "dass → дієслово в кінці"],
        ["…, weil ich früh aufstehen ___.", ["muss", "müssen", "muss ich"], 0, "спрягаемый — последний", "відмінюване — останнє"],
        ["Ich weiß nicht, ___ er kommt.", ["ob", "dass", "weil"], 0, "«ли» → ob", "«чи» → ob"], ["Wir gehen spazieren, ___ es regnet.", ["obwohl", "weil", "ob"], 0, "хотя → obwohl", "хоча → obwohl"]]),
 dict(id="imperativ", lv="A1", t="Imperativ: Komm! Kommt! Kommen Sie!", ru="Повелительное наклонение", uk="Наказовий спосіб", cast=["lyuda", "vitya"],
  lines=[[1, "Как сказать «Иди сюда!»?", "Як сказати «Іди сюди!»?"],
         [0, "Одному другу: форма du без -st и без du.", "Одному другові: форма du без -st і без du.", "du kommst → *Komm*!"],
         [0, "Нескольким друзьям — форма ihr без ihr.", "Кільком друзям — форма ihr без ihr.", "ihr kommt → *Kommt*!"],
         [1, "А вежливо?", "А ввічливо?"],
         [0, "Глагол + Sie. И bitte не помешает!", "Дієслово + Sie. І bitte не завадить!", "*Kommen Sie* bitte herein!"]],
  table=[["du", "Komm! Mach! Lies! (du liest → lies)"], ["ihr", "Kommt! Macht! Lest!"], ["Sie", "Kommen Sie! Machen Sie!"], ["sein", "Sei ruhig! Seid ruhig! Seien Sie ruhig!"]],
  quiz=[["___ das Fenster auf, Finn! (machen)", ["Mach", "Machst", "Machen"], 0, "du → Mach!", "du → Mach!"], ["Kinder, ___ leise! (sein)", ["sei", "seid", "sind"], 1, "ihr → Seid!", "ihr → Seid!"],
        ["___ Sie bitte Platz! (nehmen)", ["Nimm", "Nehmen", "Nehmt"], 1, "вежливо → Nehmen Sie", "ввічливо → Nehmen Sie"], ["Lea, ___ den Text! (lesen)", ["Lies", "Les", "Liest"], 0, "du liest → Lies!", "du liest → Lies!"],
        ["___ ihr mit? (kommen)", ["Kommt", "Komm", "Kommen"], 0, "ihr → Kommt", "ihr → Kommt"]]),
]

EN = [
 dict(id="tobe", lv="A1", t="to be: am, is, are", ru="Глагол «быть»", uk="Дієслово «бути»", cast=["irina", "danya"],
  lines=[[1, "«I Danya» — так можно?", "«I Danya» — так можна?"], [0, "Нет, нужен глагол: am, is или are.", "Ні, потрібне дієслово: am, is або are.", "I *am* Danya."],
         [0, "he, she, it — is; we, you, they — are.", "he, she, it — is; we, you, they — are.", "She *is* a teacher. They *are* friends."],
         [1, "А «я не»?", "А «я не»?"], [0, "Добавь not: I'm not, he isn't, we aren't.", "Додай not: I'm not, he isn't, we aren't.", "I*'m not* tired. It *isn't* cold."]],
  table=[["I", "am ('m)"], ["he / she / it", "is ('s)"], ["we / you / they", "are ('re)"]],
  quiz=[["I ___ from Ukraine.", ["am", "is", "are"], 0, "I → am", "I → am"], ["She ___ my sister.", ["am", "is", "are"], 1, "she → is", "she → is"],
        ["We ___ at home.", ["is", "am", "are"], 2, "we → are", "we → are"], ["___ you OK?", ["Is", "Are", "Am"], 1, "you → are", "you → are"], ["It ___ cold today.", ["isn't", "aren't", "am not"], 0, "it → isn't", "it → isn't"]]),
 dict(id="presentsimple", lv="A1", t="Present Simple: I work, she works", ru="Настоящее простое", uk="Теперішній простий", cast=["rosa", "malysh"],
  lines=[[1, "Почему «she works», а «I work»?", "Чому «she works», а «I work»?"], [0, "С he, she, it добавляем -s. С остальными — без.", "З he, she, it додаємо -s. З іншими — без.", "I *work*. She *works*."],
         [0, "После -s, -sh, -ch, -o — -es; после согласной + y — -ies.", "Після -s, -sh, -ch, -o — -es; після приголосної + y — -ies.", "he watch*es*, she go*es*, it stud*ies*"],
         [1, "Когда это время?", "Коли цей час?"], [0, "Привычки и факты: всегда, обычно, каждый день.", "Звички й факти: завжди, зазвичай, щодня.", "I *usually* *get up* at 7."]],
  table=[["I / you / we / they", "work"], ["he / she / it", "works"], ["-es", "watches, goes, does"], ["-ies", "studies, flies"]],
  quiz=[["He ___ in an office.", ["work", "works", "working"], 1, "he → -s", "he → -s"], ["They ___ tea every day.", ["drink", "drinks", "drinkes"], 0, "they → без -s", "they → без -s"],
        ["She ___ TV in the evening.", ["watchs", "watches", "watch"], 1, "-ch → -es", "-ch → -es"], ["My brother ___ English.", ["studys", "studies", "study"], 1, "согласная + y → -ies", "приголосна + y → -ies"],
        ["I ___ to school by bus.", ["go", "goes", "going"], 0, "I → без -s", "I → без -s"]]),
 dict(id="do", lv="A1", t="Do you…? I don't…", ru="Вопрос и отрицание с do", uk="Питання й заперечення з do", cast=["igor", "nika"],
  lines=[[1, "Как спросить «Ты любишь кофе?»", "Як запитати «Ти любиш каву?»"], [0, "Ставим do впереди: Do you like coffee?", "Ставимо do попереду: Do you like coffee?", "*Do* you *like* coffee?"],
         [0, "С he, she, it — does, а глагол уже без -s!", "З he, she, it — does, а дієслово вже без -s!", "*Does* she *play* tennis?"],
         [1, "А «я не люблю»?", "А «я не люблю»?"], [0, "don't / doesn't + глагол без -s.", "don't / doesn't + дієслово без -s.", "I *don't* like it. He *doesn't* eat meat."]],
  table=[["?", "Do I/you/we/they …? · Does he/she/it …?"], ["−", "I/you/we/they don't … · he/she/it doesn't …"]],
  quiz=[["___ you speak German?", ["Do", "Does", "Are"], 0, "you → do", "you → do"], ["___ he live here?", ["Do", "Does", "Is"], 1, "he → does", "he → does"],
        ["She doesn't ___ coffee.", ["drinks", "drink", "drinking"], 1, "после doesn't — без -s", "після doesn't — без -s"], ["We ___ work on Sundays.", ["don't", "doesn't", "aren't"], 0, "we → don't", "we → don't"],
        ["Does it ___ much?", ["cost", "costs", "costing"], 0, "после does — без -s", "після does — без -s"]]),
 dict(id="articles", lv="A1", t="a, an, the", ru="Артикли", uk="Артиклі", cast=["lyuda", "vitya"],
  lines=[[1, "a или an?", "a чи an?"], [0, "По звуку: перед гласным звуком — an.", "За звуком: перед голосним звуком — an.", "*a* cat, *an* apple, *an* hour"],
         [0, "a/an — «один, какой-то», впервые. the — «тот самый», уже знаем.", "a/an — «один, якийсь», уперше. the — «той самий», уже знаємо.", "I have *a* dog. *The* dog is big."],
         [1, "А «I'm student»?", "А «I'm student»?"], [0, "Профессия — всегда с a/an: I'm a student.", "Професія — завжди з a/an: I'm a student.", "She's *an* engineer."]],
  table=[["a", "a book, a university {(звук ju)||(звук ju)}"], ["an", "an egg, an hour {(h не читается)||(h не читається)}"], ["the", "the sun, the door — {известное||відоме}"]],
  quiz=[["She's ___ doctor.", ["a", "an", "—"], 0, "профессия, согласный звук → a", "професія, приголосний звук → a"], ["I ate ___ orange.", ["a", "an", "the"], 1, "гласный звук → an", "голосний звук → an"],
        ["Close ___ door, please.", ["a", "an", "the"], 2, "известная дверь → the", "відомі двері → the"], ["It takes ___ hour.", ["a", "an", "the"], 1, "h не читается → an", "h не читається → an"],
        ["He goes to ___ university.", ["a", "an", "—"], 0, "звук ju → a", "звук ju → a"]]),
 dict(id="plurals", lv="A1", t="Plurals: cats, boxes, children", ru="Множественное число", uk="Множина", cast=["amir", "malysh"],
  lines=[[1, "Один cat — два cats. А box?", "Один cat — два cats. А box?"], [0, "После -s, -x, -sh, -ch — -es.", "Після -s, -x, -sh, -ch — -es.", "box → box*es*, bus → bus*es*"],
         [0, "Согласная + y → -ies.", "Приголосна + y → -ies.", "city → cit*ies*, baby → bab*ies*"],
         [1, "А «два мужчины»?", "А «два чоловіки»?"], [0, "Есть особые: man → men, child → children, foot → feet.", "Є особливі: man → men, child → children, foot → feet.", "two *men*, three *children*"]],
  table=[["-s", "cats, books"], ["-es", "boxes, buses, watches"], ["-ies", "cities, babies"], ["irregular", "men, women, children, feet, teeth, mice"]],
  quiz=[["one bus, two ___", ["buss", "buses", "busies"], 1, "-s → -es", "-s → -es"], ["one child, three ___", ["childs", "childrens", "children"], 2, "особая форма", "особлива форма"],
        ["one city, many ___", ["citys", "cities", "cityes"], 1, "согласная + y → -ies", "приголосна + y → -ies"], ["one man, two ___", ["men", "mans", "mens"], 0, "man → men", "man → men"],
        ["one book, five ___", ["books", "bookes", "book"], 0, "просто -s", "просто -s"]]),
 dict(id="can", lv="A1", t="can / can't", ru="Умею, могу", uk="Вмію, можу", cast=["igor", "nika"],
  lines=[[1, "«She cans swim»?", "«She cans swim»?"], [0, "can одинаковый для всех, без -s, и после него глагол без to.", "can однаковий для всіх, без -s, і після нього дієслово без to.", "She *can swim*."],
         [0, "Вопрос — can впереди. Нет — can't.", "Питання — can попереду. Ні — can't.", "*Can* you *help* me? I *can't* drive."]],
  table=[["+", "I/he/they can swim"], ["−", "I/he/they can't swim"], ["?", "Can you swim? — Yes, I can."]],
  quiz=[["He ___ play the guitar.", ["can", "cans", "can to"], 0, "can без -s", "can без -s"], ["___ you open the window?", ["Do", "Can", "Are"], 1, "просьба → Can you…?", "прохання → Can you…?"],
        ["I can't ___ now.", ["come", "to come", "coming"], 0, "после can — глагол без to", "після can — дієслово без to"], ["Can she cook? — Yes, she ___.", ["can", "does", "is"], 0, "короткий ответ: she can", "коротка відповідь: she can"],
        ["We ___ hear you, speak louder!", ["can't", "don't can", "not can"], 0, "отрицание → can't", "заперечення → can't"]]),
 dict(id="thereis", lv="A1", t="there is / there are", ru="Есть, находится", uk="Є, знаходиться", cast=["rosa", "malysh"],
  lines=[[1, "Как сказать «в комнате есть стол»?", "Як сказати «у кімнаті є стіл»?"], [0, "There is + один предмет.", "There is + один предмет.", "*There is* a table in the room."],
         [0, "There are + много.", "There are + багато.", "*There are* two chairs."], [1, "А вопрос?", "А питання?"], [0, "Is there…? Are there…?", "Is there…? Are there…?", "*Is there* a bank near here?"]],
  table=[["1", "There is (There's) a…"], ["2+", "There are some/two…"], ["?", "Is there…? Are there…?"], ["−", "There isn't… / There aren't any…"]],
  quiz=[["___ a cat on the sofa.", ["There is", "There are", "It is"], 0, "один → there is", "один → there is"], ["___ three windows.", ["There is", "There are", "They are"], 1, "много → there are", "багато → there are"],
        ["___ a supermarket here?", ["Is there", "Are there", "There is"], 0, "вопрос, один → Is there", "питання, один → Is there"], ["There aren't ___ eggs.", ["some", "any", "a"], 1, "отрицание → any", "заперечення → any"],
        ["___ many people in the park?", ["Is there", "Are there", "There are"], 1, "вопрос, много → Are there", "питання, багато → Are there"]]),
 dict(id="possess", lv="A1", t="my, your, his, her · Tom's", ru="Притяжательные", uk="Присвійні", cast=["lyuda", "vitya"],
  lines=[[1, "Как сказать «его машина»?", "Як сказати «його машина»?"], [0, "his — его, her — её, their — их.", "his — його, her — її, their — їхній.", "This is *his* car. That's *her* bag."],
         [0, "Чьё-то по имени — 's.", "Чиєсь за іменем — 's.", "*Tom's* bike, my *mother's* phone"], [1, "А «it's» и «its»?", "А «it's» і «its»?"],
         [0, "it's = it is; its — «его/её» для предметов и животных.", "it's = it is; its — «його/її» для предметів і тварин.", "The dog wags *its* tail."]],
  table=[["I", "my"], ["you", "your"], ["he", "his"], ["she", "her"], ["it", "its"], ["we", "our"], ["they", "their"]],
  quiz=[["Anna and ___ brother.", ["his", "her", "their"], 1, "у Анны → her", "в Анни → her"], ["Tom and ___ dog.", ["his", "her", "its"], 0, "у Тома → his", "у Тома → his"],
        ["This is ___ bike (Max).", ["Max", "Max's", "Maxs"], 1, "чьё → 's", "чиє → 's"], ["The cat is eating ___ food.", ["it's", "its", "his"], 1, "предмет/животное → its", "предмет/тварина → its"],
        ["We love ___ teacher.", ["our", "their", "us"], 0, "we → our", "we → our"]]),
 dict(id="continuous", lv="A1", t="Present Continuous: I'm working", ru="Сейчас, в процессе", uk="Зараз, у процесі", cast=["irina", "danya"],
  lines=[[1, "«I work now» — так?", "«I work now» — так?"], [0, "Если прямо сейчас — am/is/are + -ing.", "Якщо просто зараз — am/is/are + -ing.", "I*'m working* now."],
         [0, "Привычка — Present Simple, сейчас — Continuous.", "Звичка — Present Simple, зараз — Continuous.", "I usually *walk*, but today I*'m taking* the bus."],
         [1, "А как -ing пишется?", "А як -ing пишеться?"], [0, "make → making, run → running, lie → lying.", "make → making, run → running, lie → lying.", "She *is running*."]],
  table=[["I", "am working"], ["he/she/it", "is working"], ["we/you/they", "are working"], ["{сейчас||зараз}", "now, at the moment, look!"]],
  quiz=[["Look! It ___.", ["rains", "is raining", "raining"], 1, "прямо сейчас → is raining", "просто зараз → is raining"], ["They ___ football at the moment.", ["play", "are playing", "plays"], 1, "at the moment → Continuous", "at the moment → Continuous"],
        ["I usually ___ tea.", ["drink", "am drinking", "drinking"], 0, "привычка → Simple", "звичка → Simple"], ["She is ___ a letter.", ["writeing", "writing", "writting"], 1, "write → writing", "write → writing"],
        ["What ___ you doing?", ["are", "do", "is"], 0, "you → are", "you → are"]]),
 dict(id="past", lv="A2", t="Past Simple: worked, went", ru="Прошедшее простое", uk="Минулий простий", cast=["amir", "malysh"],
  lines=[[1, "Вчера я играл — «I play yesterday»?", "Учора я грав — «I play yesterday»?"], [0, "Правильные глаголы: + -ed.", "Правильні дієслова: + -ed.", "I *played* yesterday."],
         [0, "Неправильные — своя форма, учим: go → went, see → saw.", "Неправильні — своя форма, вчимо: go → went, see → saw.", "We *went* to the cinema."],
         [1, "А вопрос?", "А питання?"], [0, "did + глагол без -ed: Did you go? I didn't go.", "did + дієслово без -ed: Did you go? I didn't go.", "*Did* you *see* it? I *didn't see* it."]],
  table=[["+ -ed", "worked, played, stopped, studied"], ["irregular", "go-went, see-saw, have-had, buy-bought, eat-ate"], ["?", "Did you…?"], ["−", "didn't + verb"]],
  quiz=[["I ___ TV last night.", ["watch", "watched", "watching"], 1, "прошлое → -ed", "минуле → -ed"], ["She ___ to Paris last year.", ["goed", "went", "go"], 1, "go → went", "go → went"],
        ["___ you call him?", ["Did", "Do", "Were"], 0, "вопрос в прошлом → did", "питання в минулому → did"], ["We didn't ___ anything.", ["buy", "bought", "buyed"], 0, "после didn't — начальная форма", "після didn't — початкова форма"],
        ["He ___ a new phone.", ["buyed", "bought", "buy"], 1, "buy → bought", "buy → bought"]]),
 dict(id="time", lv="A1", t="at, on, in — time", ru="Предлоги времени", uk="Прийменники часу", cast=["rosa", "malysh"],
  lines=[[1, "at 5, on Monday, in May — запутаться можно!", "at 5, on Monday, in May — заплутатися можна!"], [0, "at — точное время.", "at — точний час.", "*at* 5 o'clock, *at* night"],
         [0, "on — дни и даты.", "on — дні й дати.", "*on* Monday, *on* 3 May"], [0, "in — месяцы, годы, времена года, части дня.", "in — місяці, роки, пори року, частини дня.", "*in* May, *in* 2025, *in* the morning"]],
  table=[["at", "7 o'clock, noon, night, the weekend (BrE)"], ["on", "Monday, my birthday, 5 June"], ["in", "July, winter, 1999, the evening"]],
  quiz=[["The film starts ___ 8 pm.", ["in", "on", "at"], 2, "время по часам → at", "час за годинником → at"], ["My birthday is ___ June.", ["in", "on", "at"], 0, "месяц → in", "місяць → in"],
        ["See you ___ Friday!", ["in", "on", "at"], 1, "день → on", "день → on"], ["I read ___ the evening.", ["in", "on", "at"], 0, "часть дня → in", "частина дня → in"],
        ["I sleep ___ night.", ["in", "on", "at"], 2, "исключение → at night", "виняток → at night"]]),
 dict(id="compare", lv="A2", t="bigger, the biggest", ru="Сравнение", uk="Порівняння", cast=["igor", "nika"],
  lines=[[1, "Как сказать «выше» и «самый высокий»?", "Як сказати «вищий» і «найвищий»?"], [0, "Короткие слова: -er и the -est.", "Короткі слова: -er і the -est.", "tall → tall*er* → the tall*est*"],
         [0, "Длинные: more и the most.", "Довгі: more і the most.", "*more* interesting, *the most* beautiful"],
         [1, "А «лучше»?", "А «краще»?"], [0, "Особые: good → better → the best, bad → worse → the worst.", "Особливі: good → better → the best, bad → worse → the worst.", "This is *the best* day!"]],
  table=[["short", "cheap → cheaper → the cheapest; big → bigger → the biggest"], ["long", "expensive → more expensive → the most expensive"], ["irregular", "good-better-best, bad-worse-worst, far-further-furthest"]],
  quiz=[["My bag is ___ than yours.", ["big", "bigger", "biggest"], 1, "сравнение → -er", "порівняння → -er"], ["This is ___ book in the shop.", ["the most interesting", "more interesting", "interestinger"], 0, "длинное + самый → the most", "довге + най- → the most"],
        ["Today is ___ than yesterday.", ["gooder", "better", "best"], 1, "good → better", "good → better"], ["Ann is ___ girl in class.", ["the tallest", "taller", "the most tall"], 0, "короткое → the -est", "коротке → the -est"],
        ["It's ___ than I thought.", ["more expensive", "expensiver", "most expensive"], 0, "длинное → more", "довге → more"]]),
]


LV = ["A1", "A2", "B1", "B2", "C1", "C2"]
CYR = re.compile("[А-Яа-яЁёІіЇїЄєҐґ]")


def one_lang_ok(t):
    """В t, таблице, заданиях и вариантах кириллица только внутри {ru||uk}."""
    cells = [t["t"]] + [c for r in t["table"] for c in r] + [q[0] for q in t["quiz"]] + [o for q in t["quiz"] for o in q[1]]
    bad = [c for c in cells if CYR.search(re.sub(r"\{[^{}]*\|\|[^{}]*\}", "", c))]
    assert not bad, (t["id"], bad)


PUNCT = ".,!?;:—–«»„“”\"()"


def tok(w):
    return w.strip(PUNCT)


def drill_cells(d):
    """тексты задания, где кириллица допустима только внутри {ru||uk}"""
    k = d[0]; out = [] if k in ("s", "q", "p") else [d[1]]
    if k in ("m", "k", "t"): out.append(d[2])
    if k in ("x", "d", "w", "u", "l"): out += d[2]
    if k == "s": out += [w[0] for w in d[2]] + d[1]
    if k == "q": out += d[1] + d[2]
    if k == "t": out += d[3]
    if k == "p": out += [c for r in d[2] for c in r] + [d[1]]
    if k == "f": out += [x for c, refs in d[2] for x in [c] + refs]
    return out


def parse_drill(tid, facets, src):
    """строки g|e|o (формат — tools/gram_drill_de.py) → список заданий для words/gram.js"""
    out = []
    for ln in [x for x in src.strip().splitlines() if x.strip()]:
        p = re.split(r"\|(?![^{}]*\})", ln); k = p[0]   # «|» внутри {ru||uk} не делит строку
        if k == "g":
            _, s, ans, hint, f = p
            for alt in ans.split("/"):
                assert s.count("___") == len(alt.split("…")), (tid, ln)
            out.append(["g", s, ans, "" if hint == "—" else hint, int(f)])
        elif k == "e":
            _, s, bad, good, f = p
            assert [tok(w) for w in s.split()].count(bad) == 1, (tid, ln)
            out.append(["e", s, bad, "" if good == "—" else good, int(f)])
        elif k == "o":
            _, pre, rest, f, *alt = p
            assert len(rest.split()) >= 2, (tid, ln)
            alts = alt[0].split(";") if alt else []
            body = lambda x: x.rstrip(".!?").split()
            for a in alts: assert sorted(body(a)) == sorted(body(rest)) and a[-1] == rest[-1], (tid, ln)
            out.append(["o", pre, rest, int(f), alts])
        elif k == "x":   # отметь все верные: x|вопрос|вариант;вариант;…|номера верных через ,|грань
            _, q, opts, good, f = p
            opts = opts.split(";"); good = [int(i) for i in good.split(",")]
            assert len(opts) >= 3 and good and all(0 <= i < len(opts) for i in good) and len(set(opts)) == len(opts), (tid, ln)
            out.append(["x", q, opts, good, int(f)])
        elif k == "m":   # что правильно: m|предложение 1|предложение 2|1, 2, 12 (оба) или 0 (ни одно)|грань
            _, a1, a2, ans, f = p
            assert ans in ("0", "1", "2", "12") and a1 != a2, (tid, ln)
            out.append(["m", a1, a2, ans, int(f)])
        elif k == "k":   # куда вставить: k|предложение без слова|слово|место (номер слова, перед которым)|грань[|другие места через ;]
            _, s0, w, pos, f, *alt = p
            n = len(s0.rstrip(".!?").split()); alts = [int(x) for x in alt[0].split(";")] if alt else []
            assert 0 <= int(pos) <= n and all(0 <= x <= n and x != int(pos) for x in alts) and w.strip(), (tid, ln)
            out.append(["k", s0, w, int(pos), int(f), alts])
        elif k == "d":   # ответ в диалоге: d|реплика|ответ;ответ;ответ|номер верного|грань
            _, line, opts, i, f = p
            opts = opts.split(";"); assert len(opts) >= 2 and 0 <= int(i) < len(opts), (tid, ln)
            out.append(["d", line, opts, int(i), int(f)])
        elif k == "s":   # корзины: s|корзина;корзина;…|слово:номер;слово:номер;…|грань
            _, bs, items, f = p
            bs = bs.split(";"); items = [[w.rsplit(":", 1)[0], int(w.rsplit(":", 1)[1])] for w in items.split(";")]
            assert len(bs) >= 2 and len(items) >= 3 and all(0 <= b < len(bs) for _, b in items) and len({b for _, b in items}) >= 2, (tid, ln)
            out.append(["s", bs, items, 0, int(f)])
        elif k == "q":   # пары: q|левое=правое;левое=правое;…|грань
            _, pairs, f = p
            lr = [x.split("=", 1) for x in pairs.split(";")]
            assert len(lr) >= 3 and all(len(x) == 2 for x in lr) and len({x[1] for x in lr}) == len(lr), (tid, ln)
            out.append(["q", [x[0] for x in lr], [x[1] for x in lr], 0, int(f)])
        elif k == "t":   # перестрой: t|исходное предложение|команда|эталон;эталон|грань
            _, src0, task, refs, f = p
            out.append(["t", src0, task, refs.split(";"), int(f)])
        elif k == "u":   # перевод с родного: u|{ru||uk}|эталон;эталон|грань
            _, l1, refs, f = p
            assert "{" in l1 and "||" in l1, (tid, ln)
            out.append(["u", l1, refs.split(";"), 0, int(f)])
        elif k == "l":   # текст с пропусками: l|текст с ___|ответ;ответ;… (варианты через /)|грань
            _, text, ans, f = p
            ans = ans.split(";"); assert text.count("___") == len(ans) >= 2, (tid, ln)
            out.append(["l", text, ans, 0, int(f)])
        elif k == "p":   # таблица: p|заголовок|строка=ответ (варианты через /);…|грань
            _, title, rows, f = p
            rows = [x.split("=", 1) for x in rows.split(";")]
            assert len(rows) >= 3 and all(len(x) == 2 and x[1] for x in rows), (tid, ln)
            out.append(["p", title, rows, 0, int(f)])
        elif k == "w":   # шкала времени: w|предложение|событие;событие;… (в порядке времени)|грань
            _, s0, ev, f = p
            ev = ev.split(";"); assert 2 <= len(ev) <= 4 and len(set(ev)) == len(ev), (tid, ln)
            out.append(["w", s0, ev, 0, int(f)])
        elif k == "f":   # цепочка: f|исходное|команда=эталон / эталон;команда=эталон|грань
            _, s0, steps, f = p
            st = [x.split("=", 1) for x in re.split(r";(?![^{}]*\})", steps)]
            assert len(st) >= 2 and all(len(x) == 2 and x[1].strip() for x in st), (tid, ln)
            out.append(["f", s0, [[c, [r.strip() for r in refs.split(" / ")]] for c, refs in st], 0, int(f)])
        else:
            raise AssertionError((tid, ln))
        assert 0 <= out[-1][4 if k != "o" else 3] < len(facets), (tid, ln)
    used = {d[4] if d[0] != "o" else d[3] for d in out}
    assert used == set(range(len(facets))), (tid, "грани без заданий", set(range(len(facets))) - used)
    return out


def main():
    from gram_more import DE_MORE, EN_MORE
    from gram_drill_de import DRILL_DE
    from gram_drill_en import DRILL_EN
    for tl, data, drill in (("de", DE + DE_MORE, DRILL_DE), ("en", EN + EN_MORE, DRILL_EN)):
        assert set(drill) == {t["id"] for t in data}, (tl, set(drill) ^ {t["id"] for t in data})
        for t in data:
            facets, src = drill[t["id"]]
            t["facets"] = [list(f) for f in facets]
            t["drill"] = parse_drill(t["id"], facets, src)
            strip = lambda c: re.sub(r"\{[^{}]*\|\|[^{}]*\}", "", c)   # {ru||uk} в вопросах x и d допустимо
            cells = [d[1] for d in t["drill"] if d[0] not in ("s", "q", "p")] + [d[2] for d in t["drill"] if d[0] in ("m", "k", "t")] + [o for d in t["drill"] if d[0] in ("x", "d") for o in d[2]] \
                + [w[0] for d in t["drill"] if d[0] == "s" for w in d[2]] + [c for d in t["drill"] if d[0] == "s" for c in d[1]] + [c for d in t["drill"] if d[0] == "q" for c in d[1] + d[2]] \
                + [r for d in t["drill"] if d[0] == "t" for r in d[3]] + [r for d in t["drill"] if d[0] in ("u", "l") for r in d[2]] + [c for d in t["drill"] if d[0] == "p" for r in d[2] for c in r] + [d[1] for d in t["drill"] if d[0] == "p"] \
                + [e for d in t["drill"] if d[0] == "w" for e in d[2]] + [x for d in t["drill"] if d[0] == "f" for c, refs in d[2] for x in [c] + refs]
            bad = [f[0] for f in facets if CYR.search(f[0])] + [c for c in cells if CYR.search(strip(c))]
            assert not bad, (t["id"], bad)
        ids = [t["id"] for t in data]
        assert len(ids) == len(set(ids)), tl
        for t in data:
            assert len(t["quiz"]) == 5 and all(0 <= q[2] < len(q[1]) for q in t["quiz"]), t["id"]
            assert t["lv"] in LV and len(t["cast"]) == 2, t["id"]
            one_lang_ok(t)
        data = sorted(data, key=lambda t: LV.index(t["lv"]))
        os.makedirs("words/data/gram", exist_ok=True)
        json.dump(data, open(f"words/data/gram/{tl}.json", "w"), ensure_ascii=False, separators=(",", ":"))
        print(tl, len(data), "тем", {l: sum(t["lv"] == l for t in data) for l in LV}, "заданий в тренировках:", sum(len(t["drill"]) for t in data))
        # «Сравни»: похожие правила рядом (tools/gram_vs.py) → words/data/gram/<язык>_vs.json
        from gram_vs import VS
        ids = {t["id"] for t in data}; vs = []
        for v in VS[tl]:
            assert v["id"].startswith("vs-") and v["lv"] in LV and len(v["cast"]) == 2 and set(v["topics"]) <= ids, v["id"]
            facets, src = v.pop("facets"), v.pop("src")
            v["facets"] = [list(f) for f in facets]; v["drill"] = parse_drill(v["id"], facets, src); v["quiz"] = []
            strip = lambda c: re.sub(r"\{[^{}]*\|\|[^{}]*\}", "", c)
            bad = [f[0] for f in facets if CYR.search(f[0])] + [c for d in v["drill"] for c in drill_cells(d) if CYR.search(strip(c))] \
                + [c for r in v["table"] for c in r if CYR.search(strip(c))] + ([v["t"]] if CYR.search(v["t"]) else [])
            assert not bad, (v["id"], bad)
            vs.append(v)
        json.dump(vs, open(f"words/data/gram/{tl}_vs.json", "w"), ensure_ascii=False, separators=(",", ":"))
        print(tl, "сравни:", len(vs), "наборов,", sum(len(v["drill"]) for v in vs), "заданий")


if __name__ == "__main__":
    main()
