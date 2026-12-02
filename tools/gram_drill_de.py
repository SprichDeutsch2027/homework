# -*- coding: utf-8 -*-
"""Большой тест «Тренировка» к темам Грамматики (немецкий). Подключает tools/gram_build.py.
Грани правила: (название, правило ru, правило uk) — показываются после ошибки и в итогах по граням.
Задания, по строке:
  g|предложение с ___|ответ (варианты через /, два пропуска — «часть … часть»)|начальная форма-подсказка или —|грань
  e|предложение с одной ошибкой|неверное слово|верное (— = лишнее слово)|грань
  o|начало (дано)|остальное по порядку|грань[|другие верные порядки через ;]"""

DRILL_DE = {
"sein": ([
  ("ich bin · du bist · er ist", "Единственное число: ich bin, du bist, er/sie/es ist.", "Однина: ich bin, du bist, er/sie/es ist."),
  ("wir sind · ihr seid · sie sind", "Множественное: wir sind, ihr seid, sie sind.", "Множина: wir sind, ihr seid, sie sind."),
  ("Sie sind", "Вежливое Sie — как «они»: Sie sind.", "Ввічливе Sie — як «вони»: Sie sind.")], """
g|Ich ___ Lehrerin.|bin|sein|0
g|Wo ___ du?|bist|sein|0
g|Das Wetter ___ heute schön.|ist|sein|0
g|Wir ___ aus der Ukraine.|sind|sein|1
g|Ihr ___ sehr nett.|seid|sein|1
g|___ Sie Herr Weber?|Sind|sein|2
e|Ihr sind meine Freunde.|sind|seid|1
e|Du ist mein Bruder.|ist|bist|0
e|Meine Eltern ist zu Hause.|ist|sind|1
o|Ich|bin heute müde.|0
o|Sind|Sie Frau Koch?|2
o|Meine Kinder|sind in der Schule.|1"""),

"praesens": ([
  ("-e · -st · -t", "ich -e, du -st, er/sie/es -t.", "ich -e, du -st, er/sie/es -t."),
  ("wir -en · ihr -t", "wir и sie/Sie -en, ihr -t.", "wir і sie/Sie -en, ihr -t."),
  ("-est · -et", "Основа на -t/-d: du arbeitest, er arbeitet.", "Основа на -t/-d: du arbeitest, er arbeitet."),
  ("du heißt", "Основа на -s, -ß, -z: у du только -t (du heißt, du tanzt).", "Основа на -s, -ß, -z: у du лише -t (du heißt, du tanzt).")], """
g|Ich ___ in Kyjiw.|wohne|wohnen|0
g|Was ___ du heute?|machst|machen|0
g|Anna ___ Deutsch.|lernt|lernen|0
g|Wir ___ heute zusammen.|kochen|kochen|1
g|Ihr ___ sehr schön.|singt|singen|1
g|Er ___ bei Siemens.|arbeitet|arbeiten|2
g|Wie ___ du?|heißt|heißen|3
e|Du arbeitst zu viel.|arbeitst|arbeitest|2
e|Wir spielt Fußball.|spielt|spielen|1
e|Wie heißst du?|heißst|heißt|3
o|Am Abend|spielen wir Karten.|1
o|Meine Schwester|wartet auf den Bus.|2
o|Was|kaufst du heute?|0"""),

"fragen": ([
  ("W-Frage", "W-слово, потом глагол, потом подлежащее: Wo wohnst du?", "W-слово, потім дієслово, потім підмет: Wo wohnst du?"),
  ("Ja/Nein-Frage", "Вопрос «да/нет»: глагол на первом месте: Hast du Zeit?", "Питання «так/ні»: дієслово на першому місці: Hast du Zeit?"),
  ("wo · woher · wohin", "wo — где, woher — откуда, wohin — куда; wer — кто.", "wo — де, woher — звідки, wohin — куди; wer — хто.")], """
g|___ wohnst du? — In Berlin.|Wo|—|2
g|___ kommst du? — Aus Polen.|Woher|—|2
g|___ fährst du? — Nach Wien.|Wohin|—|2
g|___ ist das? — Das ist mein Bruder.|Wer|—|2
g|___ kostet das? — 5 Euro.|Wie viel/Was|—|0
g|___ du Kinder? — Ja, zwei.|Hast|haben|1
e|Woher wohnst du?|Woher|Wo|2
e|Wohin kommst du? — Aus Spanien.|Wohin|Woher|2
e|Was heißt du?|Was|Wie|0
o|Wann|beginnt der Kurs?|0
o|Kommst|du heute mit?|1
o|Was|machst du am Wochenende?|0"""),

"haben": ([
  ("ich habe · du hast · er hat", "ich habe, du hast, er/sie/es hat.", "ich habe, du hast, er/sie/es hat."),
  ("wir haben · ihr habt", "wir haben, ihr habt, sie/Sie haben.", "wir haben, ihr habt, sie/Sie haben."),
  ("haben + Akk.", "После haben — Akkusativ: einen Bruder, eine Schwester, ein Kind.", "Після haben — Akkusativ: einen Bruder, eine Schwester, ein Kind.")], """
g|Ich ___ eine Frage.|habe|haben|0
g|___ du Zeit?|Hast|haben|0
g|Max ___ keinen Hunger.|hat|haben|0
g|Wir ___ zwei Katzen.|haben|haben|1
g|___ ihr Fahrräder?|Habt|haben|1
g|Ich habe ___ Bruder.|einen|ein|2
e|Er habt ein Auto.|habt|hat|0
e|Du hat schöne Augen.|hat|hast|0
e|Ich habe ein Schwester.|ein|eine|2
o|Heute|habe ich keine Zeit.|0
o|Meine Eltern|haben einen Garten.|1
o|Hast|du einen Stift?|0"""),

"artikel": ([
  ("der · die · das", "Род учим вместе со словом: der Tisch, die Lampe, das Bett.", "Рід вчимо разом зі словом: der Tisch, die Lampe, das Bett."),
  ("-ung · -heit · -keit → die", "Слова на -ung, -heit, -keit, -ion — всегда die.", "Слова на -ung, -heit, -keit, -ion — завжди die."),
  ("-chen · -lein → das", "Уменьшительные на -chen, -lein — всегда das: das Mädchen.", "Зменшувальні на -chen, -lein — завжди das: das Mädchen."),
  ("ein · eine", "ein — m и n, eine — f; во множественном ein нет.", "ein — m і n, eine — f; у множині ein немає.")], """
g|___ Zeitung liegt auf dem Tisch.|Die|—|1
g|___ Mädchen heißt Lea.|Das|—|2
g|___ Hund ist süß.|Der|—|0
g|Das ist ___ Lampe.|eine|ein|3
g|Das ist ___ Tisch.|ein|ein|3
g|___ Wohnung ist groß.|Die|—|1
e|Der Brötchen ist frisch.|Der|Das|2
e|Das ist eine Buch.|eine|ein|3
e|Das Freiheit ist wichtig.|Das|Die|1
o|Die|Rechnung ist sehr hoch.|1
o|Hier|ist eine Apotheke.|3
o|Das Kind|hat einen Hund.|0"""),

"plural": ([
  ("-e / ¨e", "Многие m: -e, иногда с умлаутом: Tische, Stühle.", "Багато m: -e, іноді з умлаутом: Tische, Stühle."),
  ("-(e)n", "Почти все f: -(e)n: Lampen, Frauen.", "Майже всі f: -(e)n: Lampen, Frauen."),
  ("-er / ¨er", "Многие n: -er с умлаутом: Kinder, Bücher.", "Багато n: -er з умлаутом: Kinder, Bücher."),
  ("-s", "Иностранные и слова на гласную: Autos, Hotels.", "Іншомовні й слова на голосну: Autos, Hotels."),
  ("Pl. → die", "Во множественном числе артикль всегда die.", "У множині артикль завжди die.")], """
g|ein Buch — zwei ___|Bücher|Buch|2
g|eine Lampe — drei ___|Lampen|Lampe|1
g|ein Auto — viele ___|Autos|Auto|3
g|ein Tisch — zwei ___|Tische|Tisch|0
g|eine Frau — zwei ___|Frauen|Frau|1
g|___ Kinder spielen im Park.|Die|—|4
e|Ich habe zwei Kind.|Kind|Kinder|2
e|Das Autos sind neu.|Das|Die|4
e|Wir haben drei Hunds.|Hunds|Hunde|0
o|Die Stühle|sind sehr alt.|0
o|Im Regal|stehen viele Bücher.|2
o|Hier|gibt es zwei Hotels.|3"""),

"akkusativ": ([
  ("der → den", "Кого? что? (Akkusativ): der меняется на den.", "Кого? що? (Akkusativ): der змінюється на den."),
  ("ein → einen", "ein (m) → einen.", "ein (m) → einen."),
  ("die · das · Pl.", "die, das и множественное в Akkusativ не меняются.", "die, das і множина в Akkusativ не змінюються."),
  ("es gibt + Akk.", "После es gibt — Akkusativ: Es gibt einen Park.", "Після es gibt — Akkusativ: Es gibt einen Park.")], """
g|Ich kaufe ___ Computer.|einen|ein|1
g|Siehst du ___ Mann dort?|den|der|0
g|Wir brauchen ___ Lampe.|eine|ein|2
g|Hier gibt es ___ Supermarkt.|einen|ein|3
g|Ich nehme ___ Salat.|den|der|0
g|Er liest ___ Buch.|das|—|2
e|Ich habe ein Bruder.|ein|einen|1
e|Ich sehe der Bus.|der|den|0
e|Es gibt ein Park hier.|ein|einen|3
o|Ich|suche einen Parkplatz.|1
o|Kennst|du den Lehrer?|0
o|Im Zentrum|gibt es einen Markt.|3"""),

"negation": ([
  ("kein", "kein — перед существительным с ein или без артикля.", "kein — перед іменником з ein або без артикля."),
  ("nicht + Adj. / der", "nicht — перед прилагательным, наречием, словом с der/die/das или mein.", "nicht — перед прикметником, прислівником, словом з der/die/das або mein."),
  ("nicht am Ende", "Отрицание всего действия — nicht в конце.", "Заперечення всієї дії — nicht у кінці."),
  ("keinen", "kein склоняется как ein: Akk. m — keinen.", "kein відмінюється як ein: Akk. m — keinen.")], """
g|Ich habe ___ Auto.|kein|—|0
g|Das ist ___ gut.|nicht|—|1
g|Er hat ___ Zeit.|keine|—|0
g|Ich trinke ___ Kaffee.|keinen|—|3
g|Ich verstehe das ___.|nicht|—|2
g|Das ist ___ mein Handy.|nicht|—|1
e|Ich habe nicht Geld.|nicht|kein|0
e|Das ist kein schön.|kein|nicht|1
e|Ich habe kein Hund.|kein|keinen|3
o|Heute|regnet es nicht.|2
o|Wir|haben keine Kinder.|0
o|Leider|kann ich nicht kommen.|2"""),

"possessiv": ([
  ("mein · dein · sein · ihr", "mein, dein, sein (er/es), ihr (sie), unser, euer, ihr/Ihr.", "mein, dein, sein (er/es), ihr (sie), unser, euer, ihr/Ihr."),
  ("-e: meine", "Для f и множественного — окончание -e: meine Schwester, unsere Kinder.", "Для f і множини — закінчення -e: meine Schwester, unsere Kinder."),
  ("sein ↔ ihr", "У него — sein, у неё — ihr.", "У нього — sein, у неї — ihr."),
  ("Akk.: meinen", "Akk. m: meinen, seinen, ihren …", "Akk. m: meinen, seinen, ihren …")], """
g|Ich habe eine Schwester. ___ Schwester heißt Ana.|Meine|mein|1
g|Tom hat ein Auto. ___ Auto ist rot.|Sein|sein|2
g|Lisa hat einen Hund. ___ Hund heißt Max.|Ihr|ihr|2
g|Wir haben Kinder. ___ Kinder sind klein.|Unsere|unser|1
g|Ich suche ___ Schlüssel.|meinen|mein|3
g|Habt ihr ___ Tickets?|eure|euer|1
e|Anna liebt sein Mann.|sein|ihren|2
e|Das ist mein Tasche.|mein|meine|1
e|Ich rufe mein Vater an.|mein|meinen|3
o|Wo|ist dein Handy?|0
o|Herr Koch,|ist das Ihr Koffer?|0
o|Mein Bruder|liebt seine Arbeit.|2"""),

"modal": ([
  ("Modalverb … Infinitiv", "Модальный глагол на 2-м месте, второй глагол — в конце, без zu.", "Модальне дієслово на 2-му місці, друге дієслово — в кінці, без zu."),
  ("ich kann · er muss", "У ich и er/sie/es — без окончания: ich kann, er muss.", "У ich і er/sie/es — без закінчення: ich kann, er muss."),
  ("möchte", "möchte — вежливое «хочу»: Ich möchte einen Tee.", "möchte — ввічливе «хочу»: Ich möchte einen Tee."),
  ("dürfen", "dürfen — можно (разрешение); nicht dürfen — нельзя.", "dürfen — можна (дозвіл); nicht dürfen — не можна.")], """
g|Ich ___ gut schwimmen.|kann|können|1
g|Er ___ heute arbeiten.|muss|müssen|1
g|___ du mir helfen?|Kannst|können|0
g|Ich ___ einen Kaffee, bitte.|möchte|möchten|2
g|Hier ___ man nicht rauchen.|darf|dürfen|3
g|Wir ___ morgen früh aufstehen.|müssen|müssen|0
e|Er kannt Deutsch sprechen.|kannt|kann|1
e|Ich muss heute arbeite.|arbeite|arbeiten|0
e|Ich möchtest ein Wasser.|möchtest|möchte|2
o|Morgen|muss ich zum Arzt gehen.|0
o|Kannst|du heute kommen?|0
o|Hier|darf man nicht parken.|3"""),

"trennbar": ([
  ("Präfix am Ende", "Приставка уходит в конец: Ich stehe um 7 auf.", "Префікс іде в кінець: Ich stehe um 7 auf."),
  ("Modalverb + aufstehen", "С модальным глаголом — слитно в конце: Ich muss aufstehen.", "З модальним дієсловом — разом у кінці: Ich muss aufstehen."),
  ("be- · ver- · er-", "Приставки be-, ver-, er-, ent- не отделяются: Ich verstehe.", "Префікси be-, ver-, er-, ent- не відокремлюються: Ich verstehe.")], """
g|Ich ___ um 7 Uhr ___.|stehe … auf|aufstehen|0
g|Wann ___ der Zug ___?|kommt … an|ankommen|0
g|Ich ___ dich morgen ___.|rufe … an|anrufen|0
g|Ich muss morgen früh ___.|aufstehen|aufstehen|1
g|Er ___ seine Freunde ___.|lädt … ein|einladen|0
g|Ich ___ das Wort nicht.|verstehe|verstehen|2
g|Kannst du heute ___?|mitkommen|mitkommen|1
e|Ich muss morgen anfange.|anfange|anfangen|1
e|Der Film fängt um acht auf.|auf|an|0
e|Ich bezahle die Rechnung be.|be|—|2
o|Der Zug|fährt um 9 Uhr ab.|0
o|Morgen|rufe ich dich an.|0
o|Ich|möchte heute einkaufen.|1"""),

"zeit": ([
  ("um + Uhrzeit", "Время по часам — um: um 9 Uhr.", "Час за годинником — um: um 9 Uhr."),
  ("am + Tag", "Дни и части дня — am: am Montag, am Abend (но in der Nacht).", "Дні й частини дня — am: am Montag, am Abend (але in der Nacht)."),
  ("im + Monat", "Месяцы и времена года — im: im Mai, im Sommer.", "Місяці й пори року — im: im Mai, im Sommer."),
  ("in der Nacht", "Исключение: in der Nacht; год — без предлога: 2026.", "Виняток: in der Nacht; рік — без прийменника: 2026.")], """
g|Der Kurs beginnt ___ 9 Uhr.|um|—|0
g|___ Montag habe ich frei.|Am|—|1
g|___ Sommer fahren wir ans Meer.|Im|—|2
g|Wir treffen uns ___ Abend.|am|—|1
g|Mein Geburtstag ist ___ Mai.|im|—|2
g|___ der Nacht schlafe ich.|In|—|3
e|Ich komme im Freitag.|im|am|1
e|Der Film beginnt am 20 Uhr.|am|um|0
e|Am Winter ist es kalt.|Am|Im|2
o|Am Wochenende|schlafe ich lange.|1
o|Im Juli|haben wir Urlaub.|2
o|Um halb acht|frühstücke ich.|0"""),

"imperativ": ([
  ("du: Komm!", "du: основа без -st и без du: Komm! Mach!", "du: основа без -st і без du: Komm! Mach!"),
  ("ihr: Kommt!", "ihr: форма как в Präsens, без ihr: Kommt!", "ihr: форма як у Präsens, без ihr: Kommt!"),
  ("Sie: Kommen Sie!", "Вежливо: глагол + Sie: Kommen Sie!", "Ввічливо: дієслово + Sie: Kommen Sie!"),
  ("Nimm! Lies! Sei!", "e → i/ie остаётся в du: Nimm! Lies! sein → Sei!", "e → i/ie лишається в du: Nimm! Lies! sein → Sei!")], """
g|Anna, ___ bitte das Fenster!|öffne|öffnen|0
g|Anna, ___ bitte leiser!|sprich|sprechen|3
g|Kinder, ___ eure Zimmer auf!|räumt|aufräumen|1
g|Herr Bauer, ___ Sie bitte Platz!|nehmen|nehmen|2
g|Max, ___ nicht so laut!|sei|sein|3
g|Leute, ___ mal her!|kommt|kommen|1
e|Tom, lest das Buch!|lest|lies|3
e|Frau Roth, warte Sie bitte!|warte|warten|2
e|Paul, nehm dein Handy!|nehm|nimm|3
o|Bitte|ruf mich morgen an!|0
o|Kinder,|macht bitte die Tür zu!|1|macht die Tür bitte zu!
o|Frau Müller,|kommen Sie bitte herein!|2"""),

"vokalwechsel": ([
  ("a → ä", "fahren, schlafen, tragen: du fährst, er schläft.", "fahren, schlafen, tragen: du fährst, er schläft."),
  ("e → i", "essen, sprechen, helfen, nehmen: du isst, er spricht, er nimmt.", "essen, sprechen, helfen, nehmen: du isst, er spricht, er nimmt."),
  ("e → ie", "lesen, sehen: du liest, er sieht.", "lesen, sehen: du liest, er sieht."),
  ("wir · ihr", "Только du и er/sie/es! wir fahren, ihr fahrt — без замены.", "Лише du та er/sie/es! wir fahren, ihr fahrt — без заміни.")], """
g|Er ___ gern Rad.|fährt|fahren|0
g|Was ___ du zum Frühstück?|isst|essen|1
g|Meine Oma ___ jeden Abend.|liest|lesen|2
g|Das Baby ___ noch.|schläft|schlafen|0
g|___ du den Bus dort?|Siehst|sehen|2
g|Wir ___ morgen nach Berlin.|fahren|fahren|3
g|Er ___ mir oft.|hilft|helfen|1
e|Du sprechst sehr schnell.|sprechst|sprichst|1
e|Ihr fährt zu schnell.|fährt|fahrt|3
e|Er nehmt den Bus.|nehmt|nimmt|1
o|Mein Vater|trägt eine Brille.|0
o|Was|liest du gerade?|2
o|Morgen|gibt er eine Party.|1"""),

"dativ": ([
  ("mit · bei · zu · von · aus · nach · seit", "После этих предлогов всегда Dativ.", "Після цих прийменників завжди Dativ."),
  ("dem · der · den …-n", "Dativ: m/n — dem, f — der, Pl. — den + -n.", "Dativ: m/n — dem, f — der, Pl. — den + -n."),
  ("zum · zur · beim · vom", "zu dem = zum, zu der = zur, bei dem = beim, von dem = vom.", "zu dem = zum, zu der = zur, bei dem = beim, von dem = vom."),
  ("helfen · danken · gehören", "Эти глаголы требуют Dativ: Das gehört dem Lehrer.", "Ці дієслова вимагають Dativ: Das gehört dem Lehrer.")], """
g|Ich fahre mit ___ Bus.|dem|der|1
g|Sie wohnt bei ___ Eltern.|ihren|ihr|1
g|Ich gehe ___ Arzt.|zum|zu|2
g|Wir fahren ___ Bahnhof.|zum|zu|2
g|Ich gehe ___ Post.|zur|zu|2
g|Er kommt gerade von ___ Arbeit.|der|die|1
g|Das Buch gehört ___ Lehrer.|dem|der|3
e|Ich fahre mit der Zug.|der|dem|1
e|Ich komme aus die Ukraine.|die|der|0
e|Ich danke dich.|dich|dir|3
o|Nach der Arbeit|gehe ich zum Sport.|2
o|Seit einem Monat|wohne ich in Graz.|0
o|Ich|fahre mit dem Fahrrad zur Uni.|2|fahre zur Uni mit dem Fahrrad."""),

"perfekt": ([
  ("haben + Partizip II", "Большинство глаголов: haben + Partizip II в конце.", "Більшість дієслів: haben + Partizip II у кінці."),
  ("sein + Partizip II", "Движение и изменение (gehen, fahren, aufstehen) — sein.", "Рух і зміна (gehen, fahren, aufstehen) — sein."),
  ("ge-…-t / ge-…-en", "Слабые: ge-…-t (gekauft), сильные: ge-…-en (gelesen).", "Слабкі: ge-…-t (gekauft), сильні: ge-…-en (gelesen)."),
  ("ohne ge-", "-ieren и be-, ver-, er- — без ge-: studiert, bezahlt.", "-ieren і be-, ver-, er- — без ge-: studiert, bezahlt."),
  ("auf-ge-standen", "Отделяемые: ge- между приставкой и корнем: aufgestanden.", "Відокремлювані: ge- між префіксом і коренем: aufgestanden.")], """
g|Ich ___ gestern Pizza gegessen.|habe|haben|0
g|Wir ___ nach Wien gefahren.|sind|sein|1
g|Er hat das Auto ___.|gekauft|kaufen|2
g|Hast du das Buch ___?|gelesen|lesen|2
g|Sie hat in Kyjiw ___.|studiert|studieren|3
g|Ich bin um 6 Uhr ___.|aufgestanden|aufstehen|4
g|Wann ___ du nach Hause gekommen?|bist|sein|1
e|Ich habe nach Hause gegangen.|habe|bin|1
e|Er hat die Rechnung gebezahlt.|gebezahlt|bezahlt|3
e|Wir haben ein Taxi geruft.|geruft|gerufen|2
o|Gestern|habe ich lange gearbeitet.|0
o|Am Wochenende|sind wir ins Kino gegangen.|1
o|Hast|du schon gefrühstückt?|0"""),

"weil": ([
  ("Verb am Ende", "В придаточном (weil, dass, wenn, ob, obwohl) глагол — в конце.", "У підрядному (weil, dass, wenn, ob, obwohl) дієслово — в кінці."),
  ("weil · dass · ob · obwohl", "weil — потому что, dass — что, ob — ли, obwohl — хотя, wenn — если.", "weil — бо, dass — що, ob — чи, obwohl — хоча, wenn — якщо."),
  ("Nebensatz vorne", "Придаточное впереди → в главном сразу глагол: Wenn …, komme ich.", "Підрядне попереду → у головному одразу дієслово: Wenn …, komme ich."),
  ("kann … kommen kann", "С модальным: модальный глагол — самый последний: … dass du kochen kannst.", "З модальним: модальне дієслово — останнє: … dass du kochen kannst.")], """
g|Ich bleibe zu Hause, weil ich krank ___.|bin|sein|0
g|Ich glaube, dass er heute ___.|kommt|kommen|0
g|___ es regnet, nehme ich einen Schirm.|Wenn|—|1
g|Er arbeitet, ___ er krank ist.|obwohl|—|1
g|Ich weiß, dass du gut kochen ___.|kannst|können|3
g|Wenn ich Zeit habe, ___ ich dich.|besuche|besuchen|2
e|Ich komme nicht, obwohl ich krank bin.|obwohl|weil|1
e|Ich hoffe, weil du bald kommst.|weil|dass|1
e|Ich frage, dass er Zeit hat.|dass|ob|1
o|Ich lerne Deutsch,|weil ich in Wien arbeite.|0
o|Ich weiß nicht,|ob er heute kommt.|0
o|Wenn ich Zeit habe,|gehe ich ins Kino.|2"""),

"pronomen": ([
  ("Akk.", "Кого? — mich, dich, ihn, sie, es, uns, euch, sie/Sie.", "Кого? — mich, dich, ihn, sie, es, uns, euch, sie/Sie."),
  ("Dat.", "Кому? — mir, dir, ihm, ihr, uns, euch, ihnen/Ihnen.", "Кому? — mir, dir, ihm, ihr, uns, euch, ihnen/Ihnen."),
  ("helfen · gefallen + Dat.", "helfen, danken, gefallen, gehören, schmecken — с Dativ.", "helfen, danken, gefallen, gehören, schmecken — з Dativ."),
  ("mit + Dat. · für + Akk.", "После предлога падеж задаёт предлог: mit dir, für dich, auf dich.", "Після прийменника відмінок задає прийменник: mit dir, für dich, auf dich.")], """
g|Ich rufe ___ morgen an.|dich|du|0
g|Kannst du ___ helfen?|mir|ich|2
g|Wo ist Max? Ich sehe ___ nicht.|ihn|er|0
g|Der Film gefällt ___.|uns|wir|2
g|Ich komme mit ___.|dir|du|3
g|Das Geschenk ist für ___.|euch|ihr|3
g|Lisa hat Geburtstag. Ich schenke ___ ein Buch.|ihr|sie|1
e|Ich helfe dich.|dich|dir|2
e|Das gehört mich.|mich|mir|2
e|Ich warte auf dir.|dir|dich|3
o|Ich|danke Ihnen sehr.|2
o|Kannst|du mir das zeigen?|1
o|Wir|besuchen euch am Sonntag.|0"""),

"reflexiv": ([
  ("mich · dich · sich", "Akk.: mich, dich, sich, uns, euch, sich.", "Akk.: mich, dich, sich, uns, euch, sich."),
  ("mir die Hände", "Если есть ещё предмет — mir, dir: Ich wasche mir die Hände.", "Якщо є ще предмет — mir, dir: Ich wasche mir die Hände."),
  ("sich freuen · sich treffen", "Глаголы с sich учим целиком: sich freuen, sich setzen, sich interessieren.", "Дієслова з sich вчимо цілком: sich freuen, sich setzen, sich interessieren.")], """
g|Ich freue ___ sehr.|mich|sich|0
g|Wir treffen ___ um 6.|uns|sich|0
g|Kinder, wascht ___ die Hände!|euch|sich|1
g|Ich kämme ___ die Haare.|mir|sich|1
g|Er interessiert ___ für Kunst.|sich|—|2
g|Setzen Sie ___ bitte!|sich|—|2
e|Ich wasche sich jeden Morgen.|sich|mich|0
e|Du putzt dich die Zähne.|dich|dir|1
e|Wir freuen sich auf die Ferien.|sich|uns|0
o|Am Abend|ziehe ich mich um.|0
o|Morgen|treffen wir uns im Park.|0
o|Ich|interessiere mich für Musik.|2"""),

"wechselpraep": ([
  ("Wo? + Dat.", "Где? (место) — Dativ: auf dem Tisch.", "Де? (місце) — Dativ: auf dem Tisch."),
  ("Wohin? + Akk.", "Куда? (движение) — Akkusativ: auf den Tisch.", "Куди? (рух) — Akkusativ: auf den Tisch."),
  ("liegen ↔ legen", "liegen, stehen, sitzen — где?; legen, stellen, setzen — куда?", "liegen, stehen, sitzen — де?; legen, stellen, setzen — куди?"),
  ("im · ins · am · ans", "in dem = im, in das = ins, an dem = am, an das = ans.", "in dem = im, in das = ins, an dem = am, an das = ans.")], """
g|Das Bild hängt an ___ Wand.|der|die|0
g|Ich hänge das Bild an ___ Wand.|die|die|1
g|Die Kinder spielen ___ Garten.|im|in|3
g|Wir gehen heute ___ Theater.|ins|in|3
g|Das Buch ___ auf dem Tisch.|liegt|liegen|2
g|Ich ___ die Flasche in den Kühlschrank.|stelle|stellen|2
g|Die Katze springt auf ___ Sofa.|das|das|1
e|Ich lege das Handy auf dem Tisch.|dem|den|1
e|Er sitzt auf den Stuhl.|den|dem|0
e|Das Glas legt auf dem Tisch.|legt|steht|2
o|Am Wochenende|fahren wir in die Berge.|1
o|Der Schlüssel|liegt unter dem Teppich.|0
o|Stell|die Vase auf den Tisch!|2"""),

"war_hatte": ([
  ("war", "sein: ich war, du warst, er war, wir waren, ihr wart.", "sein: ich war, du warst, er war, wir waren, ihr wart."),
  ("hatte", "haben: ich hatte, du hattest, er hatte, wir hatten.", "haben: ich hatte, du hattest, er hatte, wir hatten."),
  ("konnte · musste", "Модальные в прошлом без умлаута: konnte, musste, durfte, wollte.", "Модальні в минулому без умлаута: konnte, musste, durfte, wollte.")], """
g|Gestern ___ ich krank.|war|sein|0
g|Wo ___ ihr am Wochenende?|wart|sein|0
g|Wir ___ ein Problem.|hatten|haben|1
g|___ du Angst?|Hattest|haben|1
g|Ich ___ gestern lange arbeiten.|musste|müssen|2
g|Als Kind ___ er nicht schwimmen.|konnte|können|2
e|Ich hattet keine Zeit.|hattet|hatte|1
e|Wir müssten gestern früh aufstehen.|müssten|mussten|2
e|Du war nicht da.|war|warst|0
o|Letztes Jahr|waren wir in Italien.|0
o|Leider|hatte ich keine Zeit.|1
o|Gestern|wollte ich dich anrufen.|2"""),

"komparativ": ([
  ("-er + als", "Сравнение: -er + als: schneller als.", "Порівняння: -er + als: schneller als."),
  ("am …-sten", "Превосходная: am …-sten или der …-ste.", "Найвищий ступінь: am …-sten або der …-ste."),
  ("alt → älter", "Короткие слова часто с умлаутом: alt — älter, kalt — kälter.", "Короткі слова часто з умлаутом: alt — älter, kalt — kälter."),
  ("gut · viel · gern", "Особые: gut — besser, viel — mehr, gern — lieber.", "Особливі: gut — besser, viel — mehr, gern — lieber."),
  ("so … wie", "Равенство: so … wie, без -er.", "Рівність: so … wie, без -er.")], """
g|Mein Bruder ist ___ als ich.|älter|alt|2
g|Der Zug ist schneller ___ der Bus.|als|—|0
g|Ich esse ___ Fisch als Fleisch.|lieber|gern|3
g|Im Dezember ist es ___ kältesten.|am|—|1
g|Heute geht es mir ___ als gestern.|besser|gut|3
g|Anna ist so groß ___ Paul.|wie|—|4
g|Das ist der ___ Berg in Deutschland.|höchste|hoch|1
e|Berlin ist größer wie Hamburg.|wie|als|0
e|Er spricht guter als ich.|guter|besser|3
e|Sie ist so alt als ich.|als|wie|4
o|Im Winter|sind die Tage kürzer.|2
o|Mit dem Zug|ist man schneller als mit dem Bus.|0
o|Am liebsten|trinke ich Tee.|3"""),

"adj_ein": ([
  ("ein guter (m)", "После ein в Nom. m прилагательное берёт -er.", "Після ein у Nom. m прикметник бере -er."),
  ("ein gutes (n)", "После ein для n (Nom./Akk.) — -es.", "Після ein для n (Nom./Akk.) — -es."),
  ("eine gute (f)", "После eine — -e.", "Після eine — -e."),
  ("einen guten", "Akk. m: einen …-en.", "Akk. m: einen …-en."),
  ("Dat. · Pl. → -en", "В Dativ и после keine/meine во множественном — -en.", "У Dativ і після keine/meine в множині — -en.")], """
g|Das ist ein schön___ Tag.|er|—|0
g|Wir haben ein groß___ Haus.|es|—|1
g|Sie trägt eine rot___ Jacke.|e|—|2
g|Ich suche einen gut___ Job.|en|—|3
g|Er wohnt in einer klein___ Wohnung.|en|—|4
g|Ich habe keine neu___ Ideen.|en|—|4
g|Mein alt___ Freund kommt heute.|er|—|0
e|Das ist ein guter Buch.|guter|gutes|1
e|Ich habe einen neue Laptop.|neue|neuen|3
e|Wir fahren mit einem altem Auto.|altem|alten|4
o|Heute|ist ein schöner Tag.|0
o|Ich|brauche einen neuen Laptop.|3
o|Sie|wohnt in einer kleinen Stadt.|4"""),

"konnektoren": ([
  ("und · aber · denn", "und, aber, oder, denn, sondern — порядок слов обычный.", "und, aber, oder, denn, sondern — порядок слів звичайний."),
  ("deshalb · trotzdem · dann", "deshalb, trotzdem, dann стоят на 1-м месте → глагол сразу после.", "deshalb, trotzdem, dann стоять на 1-му місці → дієслово одразу після."),
  ("weil · obwohl", "weil, obwohl — глагол в конец.", "weil, obwohl — дієслово в кінець."),
  ("nicht …, sondern", "После отрицания «а» — sondern, не aber.", "Після заперечення «а» — sondern, не aber.")], """
g|Ich bin müde, ___ ich habe schlecht geschlafen.|denn|—|0
g|Es ist kalt, ___ ziehe ich eine Jacke an.|deshalb|—|1
g|Er ist krank, ___ geht er zur Arbeit.|trotzdem|—|1
g|Das ist nicht Tee, ___ Kaffee.|sondern|—|3
g|Ich komme nicht, ___ ich keine Zeit habe.|weil|—|2
g|Zuerst kaufe ich ein, ___ koche ich.|dann|—|1
e|Ich habe Hunger, trotzdem esse ich etwas.|trotzdem|deshalb|1
e|Er wohnt nicht in Wien, aber in Graz.|aber|sondern|3
e|Ich bin satt, denn esse ich nichts mehr.|denn|deshalb|0
o|Es regnet,|deshalb bleiben wir zu Hause.|1
o|Ich gehe nicht mit,|denn ich bin müde.|0
o|Er hat wenig Geld,|trotzdem kauft er ein Auto.|1"""),

"adj_der": ([
  ("der neue", "После der/die/das в Nominativ — -e.", "Після der/die/das у Nominativ — -e."),
  ("den neuen", "Akk. m: den …-en; Akk. f и n — как Nom.: die neue, das neue.", "Akk. m: den …-en; Akk. f і n — як Nom.: die neue, das neue."),
  ("Dat. · Gen. · Pl. → -en", "Dativ, Genitiv и множественное — всегда -en.", "Dativ, Genitiv і множина — завжди -en."),
  ("kaltes Wasser", "Без артикля прилагательное берёт окончание артикля: kaltes (das), heißen (den).", "Без артикля прикметник бере закінчення артикля: kaltes (das), heißen (den).")], """
g|Der neu___ Kollege ist nett.|e|—|0
g|Ich nehme den rot___ Pullover.|en|—|1
g|Wir wohnen in dem alt___ Haus.|en|—|2
g|Die klein___ Kinder schlafen.|en|—|2
g|Ich trinke gern heiß___ Tee.|en|—|3
g|Frisch___ Brot schmeckt gut.|es|—|3
g|Das schön___ Wetter gefällt mir.|e|—|0
e|Ich kenne den neue Lehrer.|neue|neuen|1
e|Die alte Häuser sind teuer.|alte|alten|2
e|Ich trinke kalte Wasser.|kalte|kaltes|3
o|Wie findest du|die neue Wohnung?|0
o|Ich|fahre mit dem roten Bus.|2
o|Er|trinkt gern schwarzen Kaffee.|3"""),

"wenn_als": ([
  ("als", "Один раз или один период в прошлом — als.", "Один раз або один період у минулому — als."),
  ("immer wenn", "Повторялось в прошлом («каждый раз, когда») — wenn.", "Повторювалося в минулому («щоразу, коли») — wenn."),
  ("wenn (jetzt, später)", "Настоящее и будущее — всегда wenn.", "Теперішнє й майбутнє — завжди wenn."),
  ("wann?", "wann — только вопрос «когда?», прямой или косвенный.", "wann — лише питання «коли?», пряме чи непряме.")], """
g|___ ich 10 Jahre alt war, bekam ich ein Fahrrad.|Als|—|0
g|___ ich nach Hause komme, rufe ich dich an.|Wenn|—|2
g|Ich weiß nicht, ___ der Kurs beginnt.|wann|—|3
g|Immer ___ es regnete, blieben wir zu Hause.|wenn|—|1
g|___ wir uns kennenlernten, war ich Studentin.|Als|—|0
g|___ kommst du zurück?|Wann|—|3
e|Wenn ich jung war, wohnte ich in Odesa.|Wenn|Als|0
e|Als ich Zeit habe, lese ich.|Als|Wenn|2
e|Ich frage ihn, wenn er Geburtstag hat.|wenn|wann|3
o|Als ich klein war,|hatte ich einen Hund.|0
o|Wenn ich müde bin,|trinke ich Kaffee.|2
o|Weißt du,|wann der Film beginnt?|3"""),

"indirekt": ([
  ("wo … ist", "Косвенный вопрос — придаточное: W-слово … глагол в конце.", "Непряме питання — підрядне: W-слово … дієслово в кінці."),
  ("ob", "Вопрос «да/нет» → ob («ли»).", "Питання «так/ні» → ob («чи»)."),
  ("Können Sie mir sagen …?", "Вежливое начало: Können Sie mir sagen, … / Wissen Sie, …", "Ввічливий початок: Können Sie mir sagen, … / Wissen Sie, …"),
  ("… abfährt", "Отделяемый глагол в конце пишется слитно: wann der Zug abfährt.", "Відокремлюване дієслово в кінці пишеться разом: wann der Zug abfährt.")], """
g|Weißt du, wo der Bahnhof ___?|ist|sein|0
g|Ich frage mich, ___ sie mich liebt.|ob|—|1
g|Können Sie mir sagen, wann der Laden ___?|aufmacht|aufmachen|3
g|Wissen Sie, ___ das Ticket kostet?|wie viel/was|—|0
g|Ich weiß nicht, ___ er Zeit hat.|ob|—|1
g|Darf ich fragen, woher Sie ___?|kommen|kommen|2
e|Können Sie mir sagen, wenn der Bus fährt?|wenn|wann|0
e|Sie fragt, dass ich Zeit habe.|dass|ob|1
e|Wissen Sie, was die Post ist?|was|wo|0
o|Wissen Sie,|wo die Apotheke ist?|2
o|Ich weiß nicht,|ob ich morgen kommen kann.|1
o|Können Sie mir sagen,|wann der Zug abfährt?|3"""),

"relativ": ([
  ("der · die · das", "Nominativ: der, die, das, die — как артикль.", "Nominativ: der, die, das, die — як артикль."),
  ("den", "Akk. m — den (кого? что?).", "Akk. m — den (кого? що?)."),
  ("dem · der · denen", "Dativ: dem, der, dem; Pl. — denen.", "Dativ: dem, der, dem; Pl. — denen."),
  ("in dem · mit der", "Предлог стоит перед местоимением.", "Прийменник стоїть перед займенником."),
  ("dessen · deren", "«Чей»: dessen (m, n), deren (f, Pl.).", "«Чий»: dessen (m, n), deren (f, Pl.).")], """
g|Das ist die Frau, ___ neben mir wohnt.|die|—|0
g|Der Mann, ___ ich angerufen habe, ist Arzt.|den|—|1
g|Das Kind, ___ ich helfe, ist sieben.|dem|—|2
g|Die Stadt, in ___ ich lebe, ist klein.|der|—|3
g|Die Leute, mit ___ ich arbeite, sind nett.|denen|—|3
g|Das ist der Nachbar, ___ Hund immer bellt.|dessen|—|4
e|Ich mag den Film, der du empfohlen hast.|der|den|1
e|Die Kollegin, den ich gefragt habe, ist neu.|den|die|1
e|Das sind die Kinder, den ich helfe.|den|denen|2
o|Das ist das Café,|in dem wir uns getroffen haben.|3
o|Der Bus,|der hier hält, fährt zum Bahnhof.|0
o|Wie heißt das Buch,|das du gerade liest?|1"""),

"passiv": ([
  ("wird + Partizip II", "Passiv: werden на 2-м месте + Partizip II в конце.", "Passiv: werden на 2-му місці + Partizip II у кінці."),
  ("wurde", "Прошлое: wurde / wurden.", "Минуле: wurde / wurden."),
  ("von + Dat.", "Кем? — von + Dativ.", "Ким? — von + Dativ."),
  ("werden (Pl.)", "Множественное: werden / wurden.", "Множина: werden / wurden.")], """
g|Das Auto ___ jetzt repariert.|wird|werden|0
g|Die Kirche ___ im 14. Jahrhundert gebaut.|wurde|werden|1
g|Das Essen wird ___ meinem Vater gekocht.|von|—|2
g|Die Briefe ___ morgen verschickt.|werden|werden|3
g|Hier wird viel ___.|gelacht|lachen|0
g|Die Fenster ___ gestern geputzt.|wurden|werden|3
e|Das Haus wird gebaute.|gebaute|gebaut|0
e|Der Brief wurde mit meiner Schwester geschrieben.|mit|von|2
e|Die Kinder wird abgeholt.|wird|werden|3
o|In Österreich|wird Deutsch gesprochen.|0
o|Das Museum|wurde 1900 eröffnet.|1
o|Der Kuchen|wird von Oma gebacken.|2"""),

"praeteritum": ([
  ("-te", "Слабые глаголы: основа + -te: machte, wohnte.", "Слабкі дієслова: основа + -te: machte, wohnte."),
  ("ging · kam · las", "Сильные меняют корень: gehen — ging, lesen — las.", "Сильні змінюють корінь: gehen — ging, lesen — las."),
  ("dachte · brachte · wusste", "Смешанные: и корень меняется, и -te: dachte, brachte, wusste.", "Змішані: і корінь змінюється, і -te: dachte, brachte, wusste."),
  ("ich / er = ", "ich и er/sie/es одинаковые, wir/sie — -en.", "ich і er/sie/es однакові, wir/sie — -en.")], """
g|Er ___ lange in Paris.|wohnte|wohnen|0
g|Plötzlich ___ das Telefon.|klingelte|klingeln|0
g|Wir ___ den ganzen Tag am Strand.|lagen|liegen|1
g|Sie ___ einen Brief.|schrieb|schreiben|1
g|Ich ___ nicht, was ich sagen sollte.|wusste|wissen|2
g|Er ___ mir Blumen.|brachte|bringen|2
g|Die Kinder ___ im Garten.|spielten|spielen|3
e|Gestern gehte ich ins Kino.|gehte|ging|1
e|Er denkte an seine Mutter.|denkte|dachte|2
e|Wir kauften das Buch und lasten es.|lasten|lasen|1
o|Am nächsten Morgen|fuhr er nach Hause.|1
o|Plötzlich|stand ein Mann vor der Tür.|1
o|Damals|wohnten wir in einem kleinen Dorf.|3"""),

"konj2": ([
  ("würde + Inf.", "Большинство глаголов: würde + инфинитив в конце.", "Більшість дієслів: würde + інфінітив у кінці."),
  ("wäre · hätte", "sein → wäre, haben → hätte; Ich hätte gern … — вежливая просьба.", "sein → wäre, haben → hätte; Ich hätte gern … — ввічливе прохання."),
  ("könnte · sollte", "Könnten Sie …? — вежливо; du solltest — совет.", "Könnten Sie …? — ввічливо; du solltest — порада."),
  ("wenn … hätte, würde …", "Нереальное условие: в обеих частях Konjunktiv II.", "Нереальна умова: в обох частинах Konjunktiv II.")], """
g|Wenn ich Zeit ___, würde ich kommen.|hätte|haben|3
g|___ Sie mir bitte helfen?|Könnten/Würden|können|2
g|Ich ___ gern Pilot.|wäre|sein|1
g|An deiner Stelle ___ ich den Job nehmen.|würde|werden|0
g|Du ___ weniger arbeiten.|solltest|sollen|2
g|Wenn das Wetter besser ___, gingen wir schwimmen.|wäre|sein|3
e|Wenn ich reich wäre, werde ich reisen.|werde|würde|3
e|Ich hatte gern ein Wasser.|hatte|hätte|1
e|Kannst Sie mir sagen, wie spät es ist?|Kannst|Könnten|2
o|Wenn ich du wäre,|würde ich zum Arzt gehen.|3
o|Ich|hätte gern einen Tee.|1
o|Könnten|Sie bitte das Fenster schließen?|2"""),

"zu_inf": ([
  ("… zu machen", "После Lust haben, versuchen, vergessen, es ist wichtig … — zu + инфинитив.", "Після Lust haben, versuchen, vergessen, es ist wichtig … — zu + інфінітив."),
  ("anzurufen", "Отделяемый глагол: zu внутри — anzurufen, aufzustehen.", "Відокремлюване дієслово: zu всередині — anzurufen, aufzustehen."),
  ("kann … ohne zu", "После модальных глаголов zu нет.", "Після модальних дієслів zu немає."),
  ("um … zu", "Цель «чтобы» (тот же человек) — um … zu.", "Мета «щоб» (та сама людина) — um … zu.")], """
g|Ich habe keine Lust, ins Kino ___.|zu gehen|gehen|0
g|Vergiss nicht, die Oma ___.|anzurufen|anrufen|1
g|Ich kann heute nicht ___.|kommen|kommen|2
g|Er spart, ___ ein Auto zu kaufen.|um|—|3
g|Es ist wichtig, viel Wasser ___.|zu trinken|trinken|0
g|Wir haben vor, früh ___.|aufzustehen|aufstehen|1
g|Ich fahre nach Berlin, um meine Freunde ___.|zu besuchen|besuchen|3
e|Ich muss heute zu arbeiten.|zu|—|2
e|Ich versuche, pünktlich kommen.|kommen|zu kommen|0
e|Ich lerne Deutsch, für in Wien zu studieren.|für|um|3
o|Ich habe vergessen,|das Licht auszumachen.|1
o|Er geht früh ins Bett,|um fit zu sein.|3
o|Es macht Spaß,|mit dir zu tanzen.|0"""),

"genitiv": ([
  ("des …-(e)s", "m и n: des + -(e)s у слова: des Chefs, des Kindes.", "m і n: des + -(e)s у слова: des Chefs, des Kindes."),
  ("der (f, Pl.)", "f и множественное: der, слово без окончания.", "f і множина: der, слово без закінчення."),
  ("wegen · trotz · während", "После wegen, trotz, während, statt — Genitiv.", "Після wegen, trotz, während, statt — Genitiv."),
  ("Annas", "Имя + s без апострофа: Annas Bruder.", "Ім'я + s без апострофа: Annas Bruder.")], """
g|Das ist das Auto ___ Chefs.|des|—|0
g|Die Farbe ___ Tasche ist schön.|der|—|1
g|___ des Regens bleiben wir hier.|Wegen|—|2
g|___ der Pause trinken wir Kaffee.|Während|—|2
g|Das ist ___ Handy.|Toms|Tom|3
g|Das Ende des ___ war traurig.|Films|Film|0
e|Das ist die Tasche des Frau.|des|der|1
e|Das Zimmer der Kindes ist groß.|der|des|0
e|Das ist Lisa's Hund.|Lisa's|Lisas|3
o|Trotz des Regens|spielen die Kinder draußen.|2
o|Das ist|das Haus meiner Großeltern.|1
o|Während des Films|hat er geschlafen.|2"""),

"verb_praep": ([
  ("warten auf", "У глагола свой предлог и падеж — учим вместе: warten auf + Akk.", "У дієслова свій прийменник і відмінок — вчимо разом: warten auf + Akk."),
  ("worauf? woran?", "Вопрос о вещи: wo(r) + предлог: Worauf wartest du?", "Питання про річ: wo(r) + прийменник: Worauf wartest du?"),
  ("darauf · daran", "Ответ без повтора: da(r) + предлог: Ich warte darauf.", "Відповідь без повтору: da(r) + прийменник: Ich warte darauf."),
  ("auf wen? an wen?", "О человеке: предлог + wen/wem: Auf wen wartest du?", "Про людину: прийменник + wen/wem: Auf wen wartest du?")], """
g|Ich warte ___ den Bus.|auf|—|0
g|Wir sprechen ___ das Wetter.|über|—|0
g|___ interessierst du dich? — Für Sport.|Wofür|—|1
g|Denkst du an die Prüfung? — Ja, ich denke ___.|daran|—|2
g|___ wartest du? — Auf meine Freundin.|Auf wen|—|3
g|Sie hat Angst ___ Spinnen.|vor|—|0
e|Ich freue mich für den Urlaub.|für|auf|0
e|Worauf wartest du? — Auf meinen Bruder.|Worauf|Auf wen|3
e|Erinnerst du dich an den Urlaub? — Ja, ich erinnere mich darüber.|darüber|daran|2
o|Ich|freue mich auf das Wochenende.|0
o|Worüber|sprecht ihr gerade?|1
o|Er|denkt oft an seine Kindheit.|0"""),

"futur": ([
  ("werden + Inf.", "Futur I: werden на 2-м месте, инфинитив в конце.", "Futur I: werden на 2-му місці, інфінітив у кінці."),
  ("Präsens + morgen", "Чаще будущее — Präsens + слово времени: Morgen fahre ich.", "Частіше майбутнє — Präsens + слово часу: Morgen fahre ich."),
  ("Versprechen · Prognose", "Futur I — обещания и прогнозы: Ich werde dich anrufen.", "Futur I — обіцянки й прогнози: Ich werde dich anrufen."),
  ("wird wohl", "werden + wohl — предположение о настоящем.", "werden + wohl — припущення про теперішнє.")], """
g|Ich ___ dich morgen anrufen.|werde|werden|0
g|___ du mich besuchen?|Wirst|werden|0
g|Morgen ___ wir nach Prag.|fahren|fahren|1
g|Es wird morgen ___.|regnen|regnen|2
g|Sie ist nicht da. Sie ___ wohl krank sein.|wird|werden|3
g|Ihr ___ das schaffen!|werdet|werden|2
e|Ich werde morgen arbeite.|arbeite|arbeiten|0
e|Er wurde nächstes Jahr heiraten.|wurde|wird|0
e|Du wird das nie vergessen.|wird|wirst|2
o|Nächstes Jahr|werde ich Spanisch lernen.|0
o|Ich verspreche dir,|ich werde pünktlich sein.|2
o|Er antwortet nicht,|er wird wohl schlafen.|3"""),

"plusquam": ([
  ("hatte + Partizip II", "Plusquamperfekt: hatte + Partizip II — раньше другого события в прошлом.", "Plusquamperfekt: hatte + Partizip II — раніше за іншу подію в минулому."),
  ("war + Partizip II", "Движение и изменение — war: war gegangen.", "Рух і зміна — war: war gegangen."),
  ("nachdem", "nachdem + Plusquamperfekt, главное — Präteritum.", "nachdem + Plusquamperfekt, головне — Präteritum."),
  ("als · bevor", "als … schon + Plusq.; bevor — обычно Präteritum.", "als … schon + Plusq.; bevor — зазвичай Präteritum.")], """
g|Als ich ankam, ___ der Film schon begonnen.|hatte|haben|0
g|Er ___ schon gegangen, als ich kam.|war|sein|1
g|Nachdem sie gegessen ___, ging sie spazieren.|hatte|haben|2
g|Ich hatte den Schlüssel ___.|vergessen|vergessen|0
g|Nachdem wir angekommen ___, riefen wir an.|waren|sein|2
g|Bevor er ins Bett ging, ___ er geduscht.|hatte|haben|3
e|Nachdem ich gefrühstückt habe, ging ich los.|habe|hatte|2
e|Sie hatte schon nach Hause gefahren.|hatte|war|1
e|Als ich kam, war er schon gegessen.|war|hatte|0
o|Nachdem er die Arbeit beendet hatte,|ging er nach Hause.|2
o|Als wir am Bahnhof ankamen,|war der Zug schon abgefahren.|1
o|Ich|hatte das Buch schon gelesen.|0"""),

"passiv2": ([
  ("muss gemacht werden", "С модальным: модальный + Partizip II + werden в конце.", "З модальним: модальне + Partizip II + werden у кінці."),
  ("ist gemacht worden", "Perfekt Passiv: sein + Partizip II + worden (не geworden).", "Perfekt Passiv: sein + Partizip II + worden (не geworden)."),
  ("ist geschlossen", "Zustandspassiv (результат): sein + Partizip II.", "Zustandspassiv (результат): sein + Partizip II."),
  ("musste … werden", "Прошлое с модальным: musste/konnte + Partizip II + werden.", "Минуле з модальним: musste/konnte + Partizip II + werden.")], """
g|Das Formular muss heute ___ werden.|ausgefüllt|ausfüllen|0
g|Der Brief ist gestern geschickt ___.|worden|werden|1
g|Das Restaurant ___ sonntags geschlossen.|ist|sein|2
g|Die Wohnung musste renoviert ___.|werden|werden|3
g|Hier darf nicht ___ werden.|fotografiert|fotografieren|0
g|Die Diebe ___ gefasst worden.|sind|sein|1
e|Das Auto ist repariert geworden.|geworden|worden|1
e|Die Rechnung muss bezahlt worden.|worden|werden|0
e|Die Kinder haben abgeholt worden.|haben|sind|1
o|Das Paket|ist schon abgeholt worden.|1
o|Der Müll|muss heute rausgebracht werden.|0
o|Die Tür|ist schon geöffnet.|2"""),

"konj2_verg": ([
  ("hätte + Partizip II", "Нереальное прошлое: hätte + Partizip II.", "Нереальне минуле: hätte + Partizip II."),
  ("wäre + Partizip II", "Движение и изменение — wäre: wäre gekommen.", "Рух і зміна — wäre: wäre gekommen."),
  ("hätte … machen sollen", "С модальным: hätte + 2 инфинитива: hätte anrufen sollen.", "З модальним: hätte + 2 інфінітиви: hätte anrufen sollen."),
  ("wenn … gewusst hätte", "Условие и результат в прошлом — обе части hätte/wäre.", "Умова й результат у минулому — обидві частини hätte/wäre.")], """
g|Wenn ich das gewusst ___, hätte ich dir geholfen.|hätte|haben|3
g|Wir ___ gern gekommen.|wären|sein|1
g|Du hättest mich anrufen ___.|sollen|sollen|2
g|Ich ___ fast den Zug verpasst.|hätte|haben|0
g|Wenn er früher losgefahren ___, wäre er pünktlich gewesen.|wäre|sein|3
g|Das hätte ich nie ___.|gedacht|denken|0
e|Ich hätte gern länger geblieben.|hätte|wäre|1
e|Wenn du gefragt hättest, würde ich dir geholfen.|würde|hätte|3
e|Du hättest mehr lernen gesollt.|gesollt|sollen|2
o|Ich|hätte dich fast nicht erkannt.|0
o|Wenn ich Zeit gehabt hätte,|wäre ich mitgekommen.|3
o|An deiner Stelle|hätte ich nichts gesagt.|0"""),

"zweiteilig": ([
  ("sowohl … als auch", "«И …, и …» — sowohl … als auch.", "«І …, і …» — sowohl … als auch."),
  ("weder … noch", "«Ни …, ни …» — weder … noch, без nicht.", "«Ні …, ні …» — weder … noch, без nicht."),
  ("entweder … oder", "«Либо …, либо …» — entweder … oder.", "«Або …, або …» — entweder … oder."),
  ("nicht nur … sondern auch", "«Не только …, но и …» — sondern, не aber.", "«Не тільки …, а й …» — sondern, не aber."),
  ("je … desto", "je + глагол в конце, desto + сразу глагол.", "je + дієслово в кінці, desto + одразу дієслово."),
  ("zwar … aber", "«Хотя и …, но …» — zwar … aber.", "«Хоча й …, але …» — zwar … aber.")], """
g|Sie spricht sowohl Polnisch ___ Deutsch.|als auch|—|0
g|Ich habe weder Hunger ___ Durst.|noch|—|1
g|___ du rufst an, oder du schreibst.|Entweder|—|2
g|Er ist nicht nur Arzt, ___ auch Musiker.|sondern|—|3
g|Je älter er wird, ___ ruhiger wird er.|desto/umso|—|4
g|Das Hotel ist ___ teuer, aber sehr schön.|zwar|—|5
e|Ich trinke weder Kaffee oder Tee.|oder|noch|1
e|Er spricht nicht nur Englisch, aber auch Spanisch.|aber|sondern|3
e|Entweder kommst du mit, noch du bleibst hier.|noch|oder|2
o|Je früher wir losfahren,|desto schneller sind wir da.|4
o|Ich mag|sowohl Hunde als auch Katzen.|0
o|Er hat|weder Zeit noch Geld.|1"""),

"n_dekl": ([
  ("der Kollege → den Kollegen", "m на -e (люди, животные): кроме Nom. везде -n.", "m на -e (люди, тварини): крім Nom. скрізь -n."),
  ("-ent · -ant · -ist", "Иностранные на -ent, -ant, -ist: den Studenten, dem Touristen.", "Іншомовні на -ent, -ant, -ist: den Studenten, dem Touristen."),
  ("Herr · Mensch · Nachbar", "Особые: den Herrn, den Menschen, den Nachbarn.", "Особливі: den Herrn, den Menschen, den Nachbarn."),
  ("Nom. ohne -n", "В Nominativ окончания нет: der Student.", "У Nominativ закінчення немає: der Student.")], """
g|Ich frage den ___.|Kollegen|Kollege|0
g|Der Professor hilft dem ___.|Studenten|Student|1
g|Ich kenne ___ Meier.|Herrn|Herr|2
g|Wir sprechen mit dem ___.|Nachbarn|Nachbar|2
g|Der ___ wohnt in Berlin.|Journalist|Journalist|3
g|Hast du den ___ gesehen?|Jungen|Junge|0
e|Ich habe den Präsident gesehen.|Präsident|Präsidenten|1
e|Das ist das Auto des Kollege.|Kollege|Kollegen|0
e|Der Touristen fragt nach dem Weg.|Touristen|Tourist|3
o|Die Polizei|sucht einen Zeugen.|0
o|Ich|schreibe dem Kunden eine E-Mail.|0
o|Kennst du|den Herrn mit dem Hut?|2"""),

"konj1": ([
  ("sei", "sein → er sei, sie seien.", "sein → er sei, sie seien."),
  ("habe", "haben → er habe.", "haben → er habe."),
  ("komme · könne", "Основа + -e: er komme, er könne, er wisse.", "Основа + -e: er komme, er könne, er wisse."),
  ("→ Konjunktiv II", "Если форма совпадает с обычной (sie haben) — берём Konjunktiv II: sie hätten.", "Якщо форма збігається зі звичайною (sie haben) — беремо Konjunktiv II: sie hätten."),
  ("sei gegangen", "Прошлое: habe/sei + Partizip II.", "Минуле: habe/sei + Partizip II.")], """
g|Er sagt, er ___ müde.|sei|sein|0
g|Sie erzählt, sie ___ keine Zeit.|habe|haben|1
g|Der Chef meint, man ___ das schneller machen.|könne|können|2
g|Die Kunden sagen, sie ___ zufrieden.|seien|sein|0
g|Er behauptet, er ___ den Brief nie bekommen.|habe|haben|4
g|Die Studenten sagen, sie ___ keine Lust.|hätten|haben|3
g|Laut Zeugen ___ der Täter nach Norden geflohen.|sei|sein|4
e|Sie sagt, sie seie müde.|seie|sei|0
e|Der Minister erklärte, er habe nicht zurückgetreten.|habe|sei|4
e|Er meint, er könnt das nicht.|könnt|könne|2
o|Der Sprecher sagte,|die Lage sei unter Kontrolle.|0
o|Sie behauptet,|sie habe nichts gesehen.|1
o|Er erklärte,|er komme später.|2"""),

"partizip": ([
  ("Partizip I: -end", "Действие идёт сейчас: das schlafende Baby.", "Дія триває зараз: das schlafende Baby."),
  ("Partizip II", "Действие завершено, часто пассив: das gekaufte Buch.", "Дія завершена, часто пасив: das gekaufte Buch."),
  ("Endungen", "Окончания — как у прилагательных: ein bellender Hund.", "Закінчення — як у прикметників: ein bellender Hund."),
  ("erweitert", "Расширенное определение: всё между артиклем и словом — пояснения.", "Розширене означення: усе між артиклем і словом — пояснення.")], """
g|Das ___ Baby braucht Ruhe.|schlafende|schlafen|0
g|Wir essen die frisch ___ Brötchen.|gebackenen|backen|1
g|Die ___ Preise machen Sorgen.|steigenden|steigen|0
g|Ich suche meinen ___ Schlüssel.|verlorenen|verlieren|1
g|Ein ___ Hund beißt nicht.|bellender|bellen|2
g|die im Jahr 2000 ___ Brücke|gebaute|bauen|3
e|Das gewaschende Auto steht draußen.|gewaschende|gewaschene|1
e|Die lachene Frau ist meine Tante.|lachene|lachende|0
e|Mit dem reparierte Fahrrad fahre ich zur Arbeit.|reparierte|reparierten|2
o|Ich lese gerade|ein spannendes Buch.|0
o|Wir sprechen über|das gestern gesehene Spiel.|3
o|Die|seit Jahren geplante Reise beginnt morgen.|3"""),

"nominal": ([
  ("wenn → bei", "wenn/falls → bei + Dativ: bei Regen.", "wenn/falls → bei + Dativ: bei Regen."),
  ("nachdem → nach · bevor → vor", "nachdem → nach, bevor → vor + Dativ.", "nachdem → nach, bevor → vor + Dativ."),
  ("weil → wegen · obwohl → trotz", "weil → wegen, obwohl → trotz + Genitiv.", "weil → wegen, obwohl → trotz + Genitiv."),
  ("während + Gen.", "während (пока) → während + Genitiv.", "während (поки) → während + Genitiv."),
  ("Verb → Nomen", "Глагол → существительное: ankommen → die Ankunft, abreisen → die Abreise.", "Дієслово → іменник: ankommen → die Ankunft, abreisen → die Abreise.")], """
g|Wenn es Nebel gibt → ___ Nebel|bei|—|0
g|Nachdem er gegessen hatte → nach dem ___|Essen|essen|4
g|Bevor wir abreisen → vor unserer ___|Abreise|abreisen|4
g|Weil sie krank war → ___ ihrer Krankheit|wegen|—|2
g|Obwohl es kalt war → trotz der ___|Kälte|kalt|4
g|Während wir essen → ___ des Essens|während|—|3
e|Wegen der Regen bleiben wir hier.|der|des|2
e|Bei schlechte Wetter fahren wir nicht.|schlechte|schlechtem|0
e|Trotz die Probleme haben wir es geschafft.|die|der|2
o|Bei Regen|fällt das Training aus.|0
o|Nach dem Essen|gehen wir spazieren.|1
o|Wegen der Bauarbeiten|ist die Straße gesperrt.|2"""),

"partikeln": ([
  ("mal", "mal смягчает просьбу: Kannst du mal …?", "mal пом'якшує прохання: Kannst du mal …?"),
  ("doch", "doch в просьбе — «ну же»: Komm doch vorbei!", "doch у проханні — «ну ж бо»: Komm doch vorbei!"),
  ("ja", "ja — удивление или «ведь»: Das ist ja toll!", "ja — здивування або «адже»: Das ist ja toll!"),
  ("eben · halt", "eben/halt — «так уж есть».", "eben/halt — «так уже є»."),
  ("denn", "denn в вопросе — интерес, удивление: Was machst du denn hier?", "denn у питанні — інтерес, здивування: Was machst du denn hier?"),
  ("Doch!", "«Да» на отрицательный вопрос — Doch!", "«Так» на заперечне питання — Doch!")], """
g|Komm ___ mal vorbei!|doch|—|1
g|Kannst du ___ kurz helfen?|mal|—|0
g|Das ist ___ toll!|ja|—|2
g|Wo warst du ___ so lange?|denn|—|4
g|Kommst du nicht mit? — ___, ich komme!|Doch|—|5
g|So ist das ___. Man kann nichts machen.|eben/halt|—|3
e|Hast du keinen Hunger? — Ja, ich habe Hunger.|Ja|Doch|5
e|Was machst du doch hier?|doch|denn|4
e|Gib mir ja mal das Salz!|ja|doch|1
o|Ruf|mich doch mal an!|1
o|Was|machst du denn hier?|4
o|Das|ist ja eine Überraschung!|2"""),
}

# новые грани и исключения (A1 — с 02.12.2026): tools/gram_drill_de_plus.py
from gram_drill_de_plus import merge as _merge_plus
_merge_plus(DRILL_DE)
# новые темы (план, раздел 5): tools/gram_new_de.py
from gram_new_de import NEW_DRILL_DE
DRILL_DE.update(NEW_DRILL_DE)
