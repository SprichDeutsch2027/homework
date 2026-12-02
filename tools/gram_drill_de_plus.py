# -*- coding: utf-8 -*-
"""Дополнение к Тренировке (немецкий): новые грани и исключения, задания к ним (план — claude/ПЛАН_грамматика_грани.md).
Новые типы (TYPES_DE): k|предложение без слова|слово|место (номер слова, перед которым)|грань[|другие места через ;]
  m|предложение 1|предложение 2|1, 2, 12 (оба) или 0 (ни одно)|грань · x|вопрос|вариант;…|номера верных через ,|грань · d|реплика|ответ;ответ;…|номер верного|грань
PLUS_DE[id] = (новые грани, строки заданий). Формат строк — как в gram_drill_de.py; грань: число — прежняя грань темы,
«+N» — N-я новая грань из этого файла. Подключается в конце gram_drill_de.py (merge)."""

import re

PLUS_DE = {
# ───────────────────────── A1 ─────────────────────────
"sein": ([
  ("nicht · Bist du …?", "Отрицание — nicht после sein; в вопросе sein на первом месте: Bist du müde?", "Заперечення — nicht після sein; у питанні sein на першому місці: Bist du müde?"),
  ("Ich bin Lehrerin.", "Профессия и национальность после sein — без артикля: Ich bin Ärztin. Er ist Student.", "Професія й національність після sein — без артикля: Ich bin Ärztin. Er ist Student."),
  ("sein + Nominativ", "⚠ После sein — Nominativ, не Akkusativ: Das ist ein Tisch, er ist der Chef (не einen, не den).", "⚠ Після sein — Nominativ, не Akkusativ: Das ist ein Tisch, er ist der Chef (не einen, не den)."),
  ("Mir ist kalt.", "⚠ «Мне холодно / плохо» — Mir ist kalt, Mir ist schlecht. «Ich bin kalt» значит «я холодный человек».", "⚠ «Мені холодно / погано» — Mir ist kalt, Mir ist schlecht. «Ich bin kalt» означає «я холодна людина»."),
  ("Es ist acht Uhr.", "Время и погода — с es: Es ist acht Uhr. Es ist kalt. Без es нельзя.", "Час і погода — з es: Es ist acht Uhr. Es ist kalt. Без es не можна.")], """
g|Ich ___ 30 Jahre alt.|bin|sein|0
g|Ihr ___ zu spät!|seid|sein|1
g|Die Kinder ___ müde.|sind|sein|1
g|Frau Koch, ___ Sie aus Wien?|sind|sein|2
e|Herr Braun, bist Sie verheiratet?|bist|sind|2
g|___ du krank?|Bist|sein|+0
g|___ ihr fertig?|Seid|sein|+0
g|___ das dein Auto?|Ist|sein|+0
e|Bist ihr müde?|Bist|Seid|+0
o|Bist|du heute zu Hause?|+0
o|Ich|bin nicht verheiratet.|+0
g|Mein Mann ___ Koch von Beruf.|ist|sein|+1
g|Wir ___ Studenten.|sind|sein|+1
e|Ich bin eine Ärztin.|eine|—|+1
e|Er ist ein Student.|ein|—|+1
o|Meine Schwester|ist Krankenschwester.|+1
o|Ich|bin Ingenieur von Beruf.|+1|bin von Beruf Ingenieur.
g|Das ist ___ Lehrer von Anna.|der|der|+2
g|Das ist ___ Hund.|ein|ein|+2
e|Das ist einen Tisch.|einen|ein|+2
e|Er ist den Chef.|den|der|+2
e|Das ist meinen Bruder.|meinen|mein|+2
o|Das|ist mein Vater.|+2
g|___ ist kalt. Mach bitte das Fenster zu!|Mir|ich|+3
g|Ist ___ warm, Anna?|dir|du|+3
g|___ ist schlecht. Ich gehe nach Hause.|Mir|ich|+3
e|Ich ist kalt, wo ist meine Jacke?|Ich|Mir|+3
e|Ist du heiß? Trink doch Wasser!|du|dir|+3
o|Heute|ist mir sehr kalt.|+3
g|___ ist acht Uhr.|Es|—|+4
g|Wie spät ___ es?|ist|sein|+4
g|Heute ___ es sehr warm.|ist|sein|+4
e|Heute ist sehr kalt.|ist|ist es|+4
e|Es sind zehn Uhr.|sind|ist|+4
o|Draußen|ist es sehr kalt.|+4"""),

"praesens": ([
  ("-eln · -ern", "Глаголы на -eln/-ern: ich sammle, ich wand(e)re; wir/sie — только -n: wir sammeln, wir wandern.", "Дієслова на -eln/-ern: ich sammle, ich wand(e)re; wir/sie — лише -n: wir sammeln, wir wandern."),
  ("er hält · er rät", "⚠ Если у er меняется гласная, -et не добавляем: er hält, er rät (не «hältet»).", "⚠ Якщо в er змінюється голосна, -et не додаємо: er hält, er rät (не «hältet»)."),
  ("wissen · tun", "⚠ wissen: ich weiß, du weißt, er weiß (без -t), wir wissen. tun: ich tue, wir tun.", "⚠ wissen: ich weiß, du weißt, er weiß (без -t), wir wissen. tun: ich tue, wir tun."),
  ("Morgen fahre ich …", "Настоящее время — и для будущего, если есть слово времени: Morgen fahre ich nach Wien.", "Теперішній час — і для майбутнього, якщо є слово часу: Morgen fahre ich nach Wien."),
  ("seit + Präsens", "«Уже два года живу» — тоже настоящее: Ich wohne seit zwei Jahren hier.", "«Уже два роки живу» — теж теперішній: Ich wohne seit zwei Jahren hier.")], """
g|Du ___ heute sehr gut.|tanzt|tanzen|3
g|Es ___ schon wieder.|regnet|regnen|2
g|___ du das Fenster?|Öffnest|öffnen|2
g|Ihr ___ zu viel.|arbeitet|arbeiten|2
g|Woher ___ ihr?|kommt|kommen|1
e|Meine Freunde wohnt in Graz.|wohnt|wohnen|1
g|Ich ___ Briefmarken.|sammle|sammeln|+0
g|Am Wochenende ___ ich gern.|wandere/wandre|wandern|+0
g|Wir ___ oft in den Bergen.|wandern|wandern|+0
g|Warum ___ du?|lächelst|lächeln|+0
e|Wir sammlen Fotos.|sammlen|sammeln|+0
e|Ich wanderen gern.|wanderen|wandere|+0
g|Der Bus ___ hier.|hält|halten|+1
g|Was ___ der Arzt?|rät|raten|+1
g|Sie ___ ein Baby im Arm.|hält|halten|+1
g|Was ___ du mir?|rätst|raten|+1
e|Der Zug hältet in Köln.|hältet|hält|+1
e|Wo haltet der Bus?|haltet|hält|+1
g|Ich ___ es nicht.|weiß|wissen|+2
g|___ du, wo Anna wohnt?|Weißt|wissen|+2
g|Er ___ alles.|weiß|wissen|+2
g|Was ___ wir jetzt?|tun|tun|+2
e|Er weißt die Antwort.|weißt|weiß|+2
e|Ich weiße das nicht.|weiße|weiß|+2
g|Morgen ___ ich nach Wien.|fahre|fahren|+3
g|Nächste Woche ___ wir Urlaub.|haben|haben|+3
g|Bald ___ der Kurs.|beginnt|beginnen|+3
g|Heute Abend ___ ich Pizza.|koche|kochen|+3
o|Morgen|besuche ich meine Oma.|+3
o|Am Samstag|spielen wir Fußball.|+3
g|Ich ___ seit zwei Jahren in Wien.|wohne|wohnen|+4
g|Wir ___ seit 2020 Deutsch.|lernen|lernen|+4
g|Er ___ seit einem Monat hier.|arbeitet|arbeiten|+4
o|Ich|lerne seit einem Jahr Deutsch.|+4|lerne Deutsch seit einem Jahr.
o|Seit Mai|wohnen wir in Berlin.|+4
o|Wie lange|wohnst du schon hier?|+4|wohnst du hier schon?
g|Wie ___ dein Hund?|heißt|heißen|3"""),

"fragen": ([
  ("mit wem · womit", "Вопрос с предлогом: о людях — предлог + wem/wen (Mit wem?), о вещах — wo(r)- + предлог (Womit? Worauf?).", "Питання з прийменником: про людей — прийменник + wem/wen (Mit wem?), про речі — wo(r)- + прийменник (Womit? Worauf?)."),
  ("welcher · welche · welches", "welch- — «который из»: окончания как у der: Welcher Bus? Welche Farbe? Welches Kleid? Akk.: Welchen Film?", "welch- — «який саме»: закінчення як у der: Welcher Bus? Welche Farbe? Welches Kleid? Akk.: Welchen Film?"),
  ("was für ein", "Was für ein …? — «какой (по виду)»: Was für ein Auto? — Ein kleines. Без ein — с неисчисляемыми: Was für Musik?", "Was für ein …? — «який (на вигляд)»: Was für ein Auto? — Ein kleines. Без ein — з незлічуваними: Was für Musik?"),
  ("wie alt · wie lange · wie oft", "Wie + слово: wie alt (сколько лет), wie lange (как долго), wie oft (как часто), wie spät (который час).", "Wie + слово: wie alt (скільки років), wie lange (як довго), wie oft (як часто), wie spät (котра година)."),
  ("Doch!", "⚠ На вопрос с nicht/kein «да» — это Doch!: Kommst du nicht? — Doch! (Ja здесь неверно).", "⚠ На питання з nicht/kein «так» — це Doch!: Kommst du nicht? — Doch! (Ja тут неправильно).")], """
g|___ heißt du?|Wie|—|0
g|___ machst du heute?|Was|—|0
g|___ Sie Deutsch?|Sprechen|sprechen|1
e|Wohnst Anna in Berlin?|Wohnst|Wohnt|1
o|Wo|arbeitet deine Mutter?|0
g|Mit ___ gehst du ins Kino?|wem|wer|+0
g|Für ___ ist das Geschenk?|wen|wer|+0
g|___ fährst du zur Arbeit? — Mit dem Bus.|Womit|—|+0
g|___ wartest du? — Auf den Bus.|Worauf|—|+0
e|Mit wer sprichst du?|wer|wem|+0
e|Für wem kaufst du das?|wem|wen|+0
g|___ Bus fährt zum Bahnhof?|Welcher|welch-|+1
g|___ Farbe hat dein Auto?|Welche|welch-|+1
g|___ Kleid nimmst du?|Welches|welch-|+1
g|___ Film siehst du heute?|Welchen|welch-|+1
e|Welches Tasche gefällt dir?|Welches|Welche|+1
e|Welcher Film möchtest du sehen?|Welcher|Welchen|+1
g|Was für ___ Auto hast du?|ein|ein|+2
g|Was für ___ Hund ist das?|ein|ein|+2
g|Was ___ Musik hörst du gern?|für|—|+2
g|Was für ___ Wohnung suchst du?|eine|ein|+2
e|Was für einen Hund ist das?|einen|ein|+2
o|Was für|ein Handy hast du?|+2
g|Wie ___ bist du? — 25.|alt|—|+3
g|Wie ___ dauert der Film? — Zwei Stunden.|lange|—|+3
g|Wie ___ gehst du ins Kino? — Einmal pro Woche.|oft|—|+3
g|Wie ___ ist es? — Zehn Uhr.|spät|—|+3
e|Wie viel alt ist dein Sohn?|viel|—|+3
e|Wie lange ist dein Bruder? — 30 Jahre.|lange|alt|+3
g|Hast du keine Zeit? — ___, ich habe Zeit.|Doch|—|+4
g|Kommst du nicht? — ___, ich komme.|Doch|—|+4
g|Kommst du nicht? — ___, ich komme nicht.|Nein|—|+4
g|Kommst du mit? — ___, gern.|Ja|—|+4
e|Bist du nicht müde? — Ja, ich bin sehr müde.|Ja|Doch|+4
e|Hast du kein Auto? — Ja, ich habe ein Auto.|Ja|Doch|+4"""),

"haben": ([
  ("Hunger · Durst · Zeit haben", "Hunger, Durst, Zeit, Angst, Lust haben — без артикля: Ich habe Hunger (= мне хочется есть).", "Hunger, Durst, Zeit, Angst, Lust haben — без артикля: Ich habe Hunger (= я голодний / голодна)."),
  ("keine Zeit", "⚠ Отрицание с haben — kein: Ich habe keine Zeit, keinen Hunger (не nicht).", "⚠ Заперечення з haben — kein: Ich habe keine Zeit, keinen Hunger (не nicht)."),
  ("Hast du …? · Haben Sie …?", "Вопрос: haben на первом месте: Hast du …? Habt ihr …? Haben Sie …?", "Питання: haben на першому місці: Hast du …? Habt ihr …? Haben Sie …?"),
  ("Ich habe Fieber.", "«У меня есть / у меня болит / у нас выходной» — через haben: Ich habe Fieber. Wir haben frei.", "«У мене є / у мене болить / у нас вихідний» — через haben: Ich habe Fieber. Wir haben frei.")], """
g|Er ___ ein Fahrrad.|hat|haben|0
g|Frau Lang, ___ Sie Kinder?|haben|haben|1
e|Wir habt keine Zeit.|habt|haben|1
g|Hast du ___ Kuli?|einen|ein|2
e|Er hat ein Hund.|ein|einen|2
g|Ich habe ___. Gibt es etwas zu essen?|Hunger|—|+0
g|Hast du ___? Hier ist Wasser.|Durst|—|+0
g|Mein Sohn hat ___ vor Hunden.|Angst|—|+0
e|Ich habe einen Hunger.|einen|—|+0
e|Ich bin Durst.|bin|habe|+0
o|Hast|du Hunger?|+0
g|Ich habe ___ Zeit.|keine|kein|+1
g|Er hat ___ Hunger.|keinen|kein|+1
g|Wir haben ___ Auto.|kein|kein|+1
e|Ich habe nicht Zeit.|nicht|keine|+1
e|Sie hat kein Bruder.|kein|keinen|+1
o|Heute|habe ich keine Lust.|+1
g|___ du ein Handy?|Hast|haben|+2
g|___ ihr heute Zeit?|Habt|haben|+2
g|___ Sie einen Termin?|Haben|haben|+2
e|Hat du Fieber?|Hat|Hast|+2
o|Hast|du einen Bruder?|+2
o|Haben|Sie ein Zimmer frei?|+2
g|Ich ___ Kopfschmerzen.|habe|haben|+3
g|Mein Kind ___ Fieber.|hat|haben|+3
g|Morgen ___ wir frei.|haben|haben|+3
o|Meine Tochter|hat heute Geburtstag.|+3
o|Am Montag|haben wir Deutschunterricht.|+3
o|Ich|habe eine Idee.|+3"""),

"artikel": ([
  ("der Montag · der Mai", "der — дни, месяцы, времена года, стороны света: der Montag, der Mai, der Sommer, der Norden.", "der — дні, місяці, пори року, сторони світу: der Montag, der Mai, der Sommer, der Norden."),
  ("die Eins · die Rose", "die — цифры и большинство цветов: die Eins, die Zwei, die Rose, die Tulpe.", "die — цифри й більшість квітів: die Eins, die Zwei, die Rose, die Tulpe."),
  ("das Essen · das Gold · das Kino", "das — глагол как существительное (das Essen, das Schwimmen), металлы (das Gold), das Hotel, das Kino, das Café.", "das — дієслово як іменник (das Essen, das Schwimmen), метали (das Gold), das Hotel, das Kino, das Café."),
  ("-ling · -or · -ig · -ismus → der", "Суффиксы der: -ling, -or, -ig, -ismus: der Frühling, der Motor, der Honig, der Tourismus.", "Суфікси der: -ling, -or, -ig, -ismus: der Frühling, der Motor, der Honig, der Tourismus."),
  ("-ion · -tät · -ik · -ei · -schaft → die", "Суффиксы die: -ion, -tät, -ik, -ei, -schaft, -ur: die Station, die Musik, die Bäckerei, die Natur.", "Суфікси die: -ion, -tät, -ik, -ei, -schaft, -ur: die Station, die Musik, die Bäckerei, die Natur."),
  ("-um · -ment · -ma → das", "Суффиксы das: -um, -ment, -ma: das Zentrum, das Dokument, das Thema.", "Суфікси das: -um, -ment, -ma: das Zentrum, das Dokument, das Thema."),
  ("die Haustür", "Сложное слово — род последней части: das Haus + die Tür = die Haustür.", "Складне слово — рід останньої частини: das Haus + die Tür = die Haustür."),
  ("der Junge · der Käse · das Auge", "⚠ На -e обычно die, но: der Junge, der Name, der Käse, das Auge, das Ende.", "⚠ На -e зазвичай die, але: der Junge, der Name, der Käse, das Auge, das Ende."),
  ("der See ↔ die See", "⚠ Другой род — другое слово: der See (озеро) / die See (море: die Nordsee); der Leiter (руководитель) / die Leiter (лестница).", "⚠ Інший рід — інше слово: der See (озеро) / die See (море: die Nordsee); der Leiter (керівник) / die Leiter (драбина)."),
  ("das Messer · die Sonne", "⚠ Род не совпадает с русским: das Mädchen, das Messer (нож), die Sonne (солнце), die Milch, der Löffel (ложка).", "⚠ Рід не збігається з українським: das Mädchen, das Messer (ніж), die Sonne (сонце), die Milch, der Löffel (ложка)."),
  ("Ich trinke Wasser.", "Без артикля — неисчисляемое «сколько-то»: Ich trinke Wasser, wir brauchen Butter, hast du Geld?", "Без артикля — незлічуване «скільки-небудь»: Ich trinke Wasser, wir brauchen Butter, hast du Geld?"),
  ("die Ukraine · die Schweiz", "⚠ Страны обычно без артикля (Deutschland, Polen), но: die Ukraine, die Schweiz, die Türkei, die USA — aus der Ukraine.", "⚠ Країни зазвичай без артикля (Deutschland, Polen), але: die Ukraine, die Schweiz, die Türkei, die USA — aus der Ukraine.")], """
g|___ Fenster ist offen.|Das|—|0
g|___ Tasche ist neu.|Die|—|0
g|___ Krankheit ist nicht gefährlich.|Die|—|1
e|Der Meinung ist wichtig.|Der|Die|1
g|___ Häuschen ist klein.|Das|—|2
e|Der Kätzchen schläft.|Der|Das|2
g|Ich habe ___ Idee.|eine|ein|3
e|Das ist ein Wohnung.|ein|eine|3
g|___ Montag ist mein Lieblingstag.|Der|—|+0
g|___ Sommer ist warm.|Der|—|+0
g|___ Mai ist schön.|Der|—|+0
g|___ Norden ist kalt.|Der|—|+0
e|Die Winter ist lang.|Die|Der|+0
e|Das Freitag ist super.|Das|Der|+0
g|___ Eins ist meine Glückszahl.|Die|—|+1
g|___ Rose ist rot.|Die|—|+1
g|___ Tulpe ist gelb.|Die|—|+1
g|Ich habe ___ Zwei in Mathe.|eine|ein|+1
e|Der Sieben ist eine Zahl.|Der|Die|+1
e|Das Rose ist schön.|Das|Die|+1
g|___ Essen ist fertig.|Das|—|+2
g|___ Schwimmen macht Spaß.|Das|—|+2
g|___ Gold ist teuer.|Das|—|+2
g|___ Kino ist neu.|Das|—|+2
e|Der Hotel ist sehr gut.|Der|Das|+2
e|Die Lesen ist mein Hobby.|Die|Das|+2
g|___ Frühling kommt bald.|Der|—|+3
g|___ Motor ist kaputt.|Der|—|+3
g|___ Honig ist süß.|Der|—|+3
g|___ Tourismus ist wichtig für die Stadt.|Der|—|+3
e|Das Lehrling ist jung.|Das|Der|+3
e|Die Doktor kommt gleich.|Die|Der|+3
g|___ Musik ist laut.|Die|—|+4
g|___ Universität ist alt.|Die|—|+4
g|___ Bäckerei ist an der Ecke.|Die|—|+4
g|___ Freundschaft ist wichtig.|Die|—|+4
e|Der Station ist geschlossen.|Der|Die|+4
e|Das Natur ist hier schön.|Das|Die|+4
g|___ Zentrum ist schön.|Das|—|+5
g|___ Dokument ist wichtig.|Das|—|+5
g|___ Thema ist interessant.|Das|—|+5
g|___ Museum ist heute geschlossen.|Das|—|+5
e|Der Datum ist falsch.|Der|Das|+5
e|Die Klima ist mild.|Die|Das|+5
g|___ Haustür ist offen.|Die|das Haus + die Tür|+6
g|___ Kinderzimmer ist klein.|Das|die Kinder + das Zimmer|+6
g|___ Bahnhof ist dort.|Der|die Bahn + der Hof|+6
g|___ Schreibtisch ist neu.|Der|schreiben + der Tisch|+6
e|Der Kaffeetasse ist leer.|Der|Die|+6
e|Das Tischlampe ist kaputt.|Das|Die|+6
g|___ Junge spielt Fußball.|Der|—|+7
g|___ Käse ist lecker.|Der|—|+7
g|___ Auge tut weh.|Das|—|+7
g|___ Ende ist gut.|Das|—|+7
e|Die Name ist schön.|Die|Der|+7
e|Die Junge heißt Tom.|Die|Der|+7
g|___ See in den Bergen ist klein.|Der|—|+8
g|Wir fahren an ___ Nordsee.|die|—|+8
g|Ich brauche ___ Leiter, das Fenster ist hoch.|eine|ein|+8
g|Herr Kim ist ___ Leiter von unserer Schule.|der|—|+8
e|Die Bodensee liegt im Süden.|Die|Der|+8
e|Der Ostsee ist kalt.|Der|Die|+8
g|___ Messer liegt auf dem Tisch.|Das|—|+9
g|___ Sonne scheint.|Die|—|+9
g|___ Löffel ist schmutzig.|Der|—|+9
g|___ Milch ist kalt.|Die|—|+9
e|Der Messer ist scharf.|Der|Das|+9
e|Das Sonne ist heiß.|Das|Die|+9
e|Hast du ein Geld?|ein|—|+10
e|Wir brauchen eine Butter.|eine|—|+10
e|Anna isst gern einen Reis.|einen|—|+10
o|Ich|trinke morgens Kaffee.|+10|trinke Kaffee morgens.
o|Wir|brauchen Milch und Brot.|+10|brauchen Brot und Milch.
o|Hast|du Geld dabei?|+10
g|Ich komme aus ___ Ukraine.|der|die|+11
g|Er wohnt in ___ Schweiz.|der|die|+11
g|Wir fahren in ___ Türkei.|die|die|+11
e|Ich komme aus Ukraine.|aus|aus der|+11
e|Ich wohne in der Deutschland.|der|—|+11
o|Meine Freundin|kommt aus der Schweiz.|+11"""),

"plural": ([
  ("die Eltern · die Leute", "⚠ Только множественное: die Eltern, die Leute, die Ferien, die Geschwister — глагол во мн. ч.: Die Leute sind nett.", "⚠ Лише множина: die Eltern, die Leute, die Ferien, die Geschwister — дієслово в множині: Die Leute sind nett."),
  ("das Obst · die Milch", "⚠ Только единственное: das Obst, das Gemüse, die Milch, das Geld; считаем так: zwei Liter Milch, drei Stück Obst.", "⚠ Лише однина: das Obst, das Gemüse, die Milch, das Geld; рахуємо так: zwei Liter Milch, drei Stück Obst."),
  ("Banken ↔ Bänke", "⚠ Два множественных — два значения: die Bank → Banken (банки) / Bänke (скамейки); das Wort → Wörter.", "⚠ Дві множини — два значення: die Bank → Banken (банки) / Bänke (лавки); das Wort → Wörter."),
  ("-in → -innen", "Женщины на -in: -nen: die Lehrerin → die Lehrerinnen (двойное n).", "Жінки на -in: -nen: die Lehrerin → die Lehrerinnen (подвійне n)."),
  ("der Lehrer → die Lehrer", "m и n на -er, -el, -en — без окончания, иногда с умлаутом: die Lehrer, die Zimmer, die Väter, die Mäntel.", "m і n на -er, -el, -en — без закінчення, іноді з умлаутом: die Lehrer, die Zimmer, die Väter, die Mäntel."),
  ("Museum → Museen", "⚠ Иностранные: das Museum → die Museen, das Thema → die Themen, das Zentrum → die Zentren, das Visum → die Visa.", "⚠ Іншомовні: das Museum → die Museen, das Thema → die Themen, das Zentrum → die Zentren, das Visum → die Visa.")], """
g|ein Stuhl — zwei ___|Stühle|Stuhl|0
g|eine Stadt — viele ___|Städte|Stadt|0
g|eine Tasche — zwei ___|Taschen|Tasche|1
g|ein Haus — zwei ___|Häuser|Haus|2
g|ein Handy — zwei ___|Handys|Handy|3
e|Der Bücher sind teuer.|Der|Die|4
g|Meine Eltern ___ in Kyjiw.|wohnen|wohnen|+0
g|Die Leute ___ sehr nett.|sind|sein|+0
g|Die Ferien ___ im Juli.|beginnen|beginnen|+0
g|Hast du ___? — Ja, einen Bruder.|Geschwister|—|+0
e|Die Leute ist freundlich.|ist|sind|+0
e|Die Ferien ist zu kurz.|ist|sind|+0
g|Das Gemüse ___ frisch.|ist|sein|+1
g|Das Obst ___ sehr gut.|schmeckt|schmecken|+1
g|Ich kaufe zwei ___ Milch.|Liter|—|+1
e|Ich kaufe zwei Obste.|Obste|Stück Obst|+1
e|Wir brauchen drei Milchs.|Milchs|Liter Milch|+1
e|Ich habe nicht genug Gelder.|Gelder|Geld|+1
g|Im Park stehen viele ___. Wir sitzen und lesen.|Bänke|Bank|+2
g|Die ___ sind heute geschlossen. Ich bekomme kein Geld.|Banken|Bank|+2
g|Das Kind kennt schon viele ___.|Wörter|Wort|+2
e|Im Park sind viele Banken. Wir sitzen dort.|Banken|Bänke|+2
e|Ich gehe zu zwei Bänken und hole Geld.|Bänken|Banken|+2
o|Im Park|stehen zwei Bänke.|+2
g|eine Lehrerin — zwei ___|Lehrerinnen|Lehrerin|+3
g|eine Ärztin — drei ___|Ärztinnen|Ärztin|+3
g|eine Freundin — viele ___|Freundinnen|Freundin|+3
e|Meine Freundins kommen heute.|Freundins|Freundinnen|+3
e|Die Studentinen sind hier.|Studentinen|Studentinnen|+3
o|Die Verkäuferinnen|sind sehr freundlich.|+3
g|ein Lehrer — zwei ___|Lehrer|Lehrer|+4
g|ein Zimmer — drei ___|Zimmer|Zimmer|+4
g|ein Vater — zwei ___|Väter|Vater|+4
g|ein Mantel — zwei ___|Mäntel|Mantel|+4
e|Wir haben zwei Zimmern.|Zimmern|Zimmer|+4
e|Die Lehrers sind nett.|Lehrers|Lehrer|+4
g|ein Museum — viele ___|Museen|Museum|+5
g|ein Thema — zwei ___|Themen|Thema|+5
g|ein Visum — zwei ___|Visa/Visen|Visum|+5
g|ein Zentrum — viele ___|Zentren|Zentrum|+5
e|In Berlin gibt es viele Museums.|Museums|Museen|+5
e|Wir haben heute zwei Thema.|Thema|Themen|+5
g|eine Wohnung — zwei ___|Wohnungen|Wohnung|1
g|ein Hotel — drei ___|Hotels|Hotel|3
e|Das Kinder spielen im Garten.|Das|Die|4"""),

"akkusativ": ([
  ("für · ohne · durch · gegen · um", "Предлоги всегда с Akk: für, ohne, durch, gegen, um: für den Vater, ohne einen Schirm, um den See.", "Прийменники завжди з Akk: für, ohne, durch, gegen, um: für den Vater, ohne einen Schirm, um den See."),
  ("jeden Tag · nächsten Montag", "Время без предлога — в Akk: jeden Tag, nächsten Montag, diesen Sommer, den ganzen Tag.", "Час без прийменника — в Akk: jeden Tag, nächsten Montag, diesen Sommer, den ganzen Tag."),
  ("sein + Nominativ", "⚠ После sein, werden, heißen — не Akk, а Nominativ: Das ist ein Computer (не einen).", "⚠ Після sein, werden, heißen — не Akk, а Nominativ: Das ist ein Computer (не einen)."),
  ("den Kollegen · den Herrn", "⚠ Некоторые m в Akk получают -n: den Kollegen, den Jungen, den Studenten, den Nachbarn, Herrn Müller.", "⚠ Деякі m в Akk отримують -n: den Kollegen, den Jungen, den Studenten, den Nachbarn, Herrn Müller."),
  ("Wen? · Was?", "Вопрос к Akk: Wen? (кого), Was? (что); Wer? — кто (Nominativ).", "Питання до Akk: Wen? (кого), Was? (що); Wer? — хто (Nominativ).")], """
g|Ich brauche ___ Kuli.|einen|ein|1
g|Ich habe ___ Bruder und eine Schwester. Mein Bruder heißt Tom.|einen|ein|1
g|Wir sehen ___ Film.|den|der|0
g|Ich kaufe ___ Blumen.|die|—|2
e|Ich esse der Apfel.|der|den|0
e|Es gibt kein Kühlschrank.|kein|keinen|3
g|Das Geschenk ist für ___ Vater.|den|der|+0
g|Ich gehe ohne ___ Schirm.|einen|ein|+0
g|Wir gehen durch ___ Park.|den|der|+0
g|Er spielt gegen ___ Bruder.|seinen|sein|+0
e|Ich habe ein Geschenk für der Lehrer.|der|den|+0
e|Wir laufen um der See.|der|den|+0
g|Ich lerne ___ Tag Deutsch.|jeden|jeder|+1
g|___ Montag habe ich einen Termin.|Nächsten|nächster|+1
g|Sie arbeitet ___ ganzen Tag.|den|der|+1
g|Wir fahren ___ Sommer nach Italien.|diesen|dieser|+1
e|Ich gehe jeder Tag joggen.|jeder|jeden|+1
e|Nächster Monat fahre ich weg.|Nächster|Nächsten|+1
g|Das ist ___ Computer.|ein|ein|+2
g|Er ist ___ Freund von Max.|ein|ein|+2
g|Wer ist ___ Mann dort?|der|der|+2
g|Das ist ___ Kühlschrank.|ein|ein|+2
e|Das ist einen Apfel.|einen|ein|+2
e|Er ist den Lehrer von Anna.|den|der|+2
g|Ich frage den ___.|Kollegen|Kollege|+3
g|Kennst du den ___ dort?|Jungen|Junge|+3
g|Ich sehe einen ___.|Studenten|Student|+3
g|Ich rufe ___ Müller an.|Herrn|Herr|+3
e|Ich besuche meinen Nachbar.|Nachbar|Nachbarn|+3
e|Wir fragen den Polizist.|Polizist|Polizisten|+3
g|___ besuchst du? — Meine Oma.|Wen|—|+4
g|___ kaufst du? — Einen Tisch.|Was|—|+4
g|___ kommt heute? — Mein Bruder.|Wer|—|+4
g|___ siehst du? — Den Lehrer.|Wen|—|+4
e|Wer liebst du?|Wer|Wen|+4
e|Wen wohnt hier?|Wen|Wer|+4
g|Ich kaufe ___ Tasche.|die|—|2"""),

"negation": ([
  ("nicht mehr · kein … mehr", "«Больше не»: nicht mehr, kein … mehr: Ich rauche nicht mehr. Wir haben kein Brot mehr.", "«Більше не»: nicht mehr, kein … mehr: Ich rauche nicht mehr. Wir haben kein Brot mehr."),
  ("noch nicht · noch kein", "«Ещё не»: noch nicht, noch kein: Er ist noch nicht da. Ich habe noch kein Ticket.", "«Ще не»: noch nicht, noch kein: Er ist noch nicht da. Ich habe noch kein Ticket."),
  ("nichts · niemand · nie", "⚠ nichts, niemand, nie — уже отрицание; второго nicht не нужно: Ich sehe nichts (не «nicht nichts»).", "⚠ nichts, niemand, nie — уже заперечення; другого nicht не треба: Ich sehe nichts (не «nicht nichts»)."),
  ("nicht ins Kino", "nicht стоит перед местом / направлением и перед второй частью сказуемого: Ich gehe nicht ins Kino. Er kommt nicht mit.", "nicht стоїть перед місцем / напрямком і перед другою частиною присудка: Ich gehe nicht ins Kino. Er kommt nicht mit."),
  ("nicht …, sondern", "«Не …, а …» — sondern (не aber): nicht Tee, sondern Kaffee; kein Hund, sondern eine Katze.", "«Не …, а …» — sondern (не aber): nicht Tee, sondern Kaffee; kein Hund, sondern eine Katze."),
  ("kein Geld · keine Milch", "⚠ kein — и для неисчисляемого без артикля: Ich habe kein Geld. Er isst kein Fleisch.", "⚠ kein — і для незлічуваного без артикля: Ich habe kein Geld. Er isst kein Fleisch."),
  ("gar nicht · gar kein", "Усиление: gar nicht, gar kein, überhaupt nicht — «совсем не».", "Підсилення: gar nicht, gar kein, überhaupt nicht — «зовсім не».")], """
g|Wir haben ___ Hunger.|keinen|—|3
g|Das ist ___ teuer.|nicht|—|1
g|Ich komme heute ___.|nicht|—|2
e|Das ist kein mein Buch.|kein|nicht|1
o|Ich|kenne den Mann nicht.|2
g|Ich rauche nicht ___.|mehr|—|+0
g|Wir haben ___ Brot mehr.|kein|—|+0
g|Er wohnt ___ mehr hier.|nicht|—|+0
g|Ich habe keine Zeit ___.|mehr|—|+0
e|Wir haben nicht Brot mehr.|nicht|kein|+0
o|Sie|arbeitet nicht mehr hier.|+0|arbeitet hier nicht mehr.
g|Der Bus ist ___ nicht da.|noch|—|+1
g|Ich habe noch ___ Ticket.|kein|—|+1
g|Er hat noch ___ Freundin.|keine|—|+1
g|Ich bin ___ nicht fertig.|noch|—|+1
e|Ich habe noch nicht Kinder.|nicht|keine|+1
o|Anna|ist noch nicht da.|+1
g|Ich verstehe ___. Kannst du das wiederholen?|nichts|—|+2
g|___ ist zu Hause. Das Haus ist leer.|Niemand|—|+2
g|Er kommt ___ pünktlich. Immer zu spät!|nie|—|+2
g|Hier wohnt ___.|niemand|—|+2
e|Ich sehe nicht nichts.|nicht|—|+2
e|Niemand kommt nicht.|nicht|—|+2
g|Ich gehe heute ___ ins Kino.|nicht|—|+3
o|Wir|fahren nicht nach Berlin.|+3
o|Er|wohnt nicht in Wien.|+3
o|Heute|gehe ich nicht ins Kino.|+3
o|Mein Bruder|kommt nicht mit.|+3
o|Ich|kann heute nicht kommen.|+3
g|Das ist nicht Tee, ___ Kaffee.|sondern|—|+4
g|Ich komme nicht heute, ___ morgen.|sondern|—|+4
g|Er ist ___ Arzt, sondern Lehrer.|kein/nicht|—|+4
g|Ich trinke ___ Wein, sondern Wasser.|keinen|—|+4
e|Ich wohne nicht in Wien, aber in Graz.|aber|sondern|+4
e|Das ist kein Hund, aber eine Katze.|aber|sondern|+4
g|Ich habe ___ Geld.|kein|—|+5
g|Wir haben ___ Milch.|keine|—|+5
g|Er trinkt ___ Alkohol.|keinen|—|+5
g|Es gibt heute ___ Wasser.|kein|—|+5
e|Ich habe nicht Zucker.|nicht|keinen|+5
e|Er isst nicht Fleisch.|nicht|kein|+5
g|Das ist ___ nicht teuer! Nur 2 Euro.|gar|—|+6
g|Ich habe ___ keine Zeit.|gar|—|+6
g|Ich verstehe das ___ nicht.|überhaupt/gar|—|+6
g|Das Essen schmeckt mir gar ___.|nicht|—|+6
o|Ich|habe gar keine Lust.|+6
o|Das|ist überhaupt nicht schwer.|+6
g|Er hat ___ Bruder.|keinen|—|3"""),

"possessiv": ([
  ("unser · euer · Ihr", "Все лица: mein, dein, sein, ihr, unser, euer, ihr (их), Ihr (Ваш): Unser Hund, euer Haus, Ihr Auto.", "Усі особи: mein, dein, sein, ihr, unser, euer, ihr (їхній), Ihr (Ваш): Unser Hund, euer Haus, Ihr Auto."),
  ("euer → eure", "⚠ euer с окончанием теряет e: eure Kinder, euren Sohn (не «euere»).", "⚠ euer із закінченням втрачає e: eure Kinder, euren Sohn (не «euere»)."),
  ("Ihr ↔ ihr", "⚠ Ihr (Ваш) — с большой буквы; ihr — её / их: Frau Lang, ist das Ihr Auto? — Anna sucht ihr Handy.", "⚠ Ihr (Ваш) — з великої літери; ihr — її / їхній: Frau Lang, ist das Ihr Auto? — Anna sucht ihr Handy."),
  ("mit meinem · mit meiner", "Dativ: mit meinem Bruder (m, n), mit meiner Mutter (f), mit meinen Eltern (мн. ч.).", "Dativ: mit meinem Bruder (m, n), mit meiner Mutter (f), mit meinen Eltern (множина)."),
  ("Das ist meins.", "Без существительного: Das ist meiner (m), meine (f), meins (n); deiner, unseres …", "Без іменника: Das ist meiner (m), meine (f), meins (n); deiner, unseres …"),
  ("ich → mein · er → sein", "⚠ Русское «свой» — по лицу: ich nehme meine Tasche, Anna nimmt ihre Tasche, wir lieben unsere Kinder.", "⚠ Українське «свій» — за особою: ich nehme meine Tasche, Anna nimmt ihre Tasche, wir lieben unsere Kinder.")], """
g|Das ist ___ Bruder.|mein|mein|0
g|Wo ist ___ Tasche, Max?|deine|dein|1
g|Paul liebt ___ Frau.|seine|sein|2
g|Hast du ___ Schlüssel?|deinen/deine|dein|3
e|Sie besucht ihr Vater.|ihr|ihren|3
g|Wir haben einen Hund. ___ Hund heißt Rex.|Unser|unser|+0
g|Ihr habt ein Haus. Ist ___ Haus groß?|euer|euer|+0
g|Die Kinder suchen ___ Ball.|ihren|ihr|+0
g|Frau Lang, ist das ___ Auto?|Ihr|Ihr|+0
e|Das ist unsere Garten.|unsere|unser|+0
o|Wo|ist euer Lehrer?|+0
g|Wo sind ___ Eltern?|eure|euer|+1
g|Ist das ___ Katze?|eure|euer|+1
g|Ich kenne ___ Sohn.|euren|euer|+1
g|Wie heißt ___ Tochter?|eure|euer|+1
e|Wo ist euere Wohnung?|euere|eure|+1
e|Ich mag eueren Hund.|eueren|euren|+1
g|Herr Kim, ist das ___ Koffer?|Ihr|Ihr|+2
g|Anna sucht ___ Handy.|ihr|ihr|+2
g|Frau Wolf, wie ist ___ Adresse?|Ihre|Ihr|+2
g|Die Kinder und ___ Lehrerin gehen ins Museum.|ihre|ihr|+2
e|Frau Berg, ist das ihr Mantel?|ihr|Ihr|+2
e|Lisa ruft Ihre Mutter an.|Ihre|ihre|+2
g|Ich wohne bei ___ Eltern.|meinen|mein|+3
g|Er spielt mit ___ Sohn.|seinem|sein|+3
g|Ich fahre mit ___ Freundin.|meiner|mein|+3
g|Sie spricht mit ___ Bruder.|ihrem|ihr|+3
e|Ich gehe mit mein Hund spazieren.|mein|meinem|+3
e|Er wohnt bei seine Oma.|seine|seiner|+3
g|Ist das dein Kuli? — Ja, das ist ___.|meiner|mein|+4
g|Ist das deine Tasche? — Ja, das ist ___.|meine|mein|+4
g|Ist das dein Handy? — Nein, das ist nicht ___.|meins/meines|mein|+4
g|Wessen Auto ist das? — Es ist ___.|unseres/unsers|unser|+4
e|Ist das dein Buch? — Ja, das ist mein.|mein|meins|+4
e|Das ist nicht deine Jacke, das ist meiner.|meiner|meine|+4
g|Ich nehme ___ Tasche und gehe.|meine|mein|+5
g|Anna nimmt ___ Tasche und geht.|ihre|ihr|+5
g|Wir lieben ___ Kinder.|unsere|unser|+5
g|Du vergisst immer ___ Schlüssel.|deinen/deine|dein|+5
o|Max|besucht seine Oma.|+5
o|Wir|verkaufen unser Auto.|+5
g|Wo wohnt ___ Bruder, Anna?|dein|dein|0"""),

"modal": ([
  ("wollen ↔ möchte", "wollen — твёрдо хочу (Ich will Pilot werden!); möchte — вежливо (Ich möchte einen Tee).", "wollen — твердо хочу (Ich will Pilot werden!); möchte — ввічливо (Ich möchte einen Tee)."),
  ("sollen", "sollen — кто-то сказал или советует: Der Arzt sagt, ich soll viel trinken. Was soll ich tun?", "sollen — хтось сказав або радить: Der Arzt sagt, ich soll viel trinken. Was soll ich tun?"),
  ("muss nicht ↔ darf nicht", "⚠ nicht müssen — «не нужно»; nicht dürfen — «нельзя»: Du musst nicht kommen ≠ Du darfst nicht kommen.", "⚠ nicht müssen — «не треба»; nicht dürfen — «не можна»: Du musst nicht kommen ≠ Du darfst nicht kommen."),
  ("Ich kann Deutsch.", "⚠ Модальный глагол бывает без второго глагола: Ich kann Deutsch. Ich muss nach Hause. Ich möchte einen Kaffee.", "⚠ Модальне дієслово буває без другого дієслова: Ich kann Deutsch. Ich muss nach Hause. Ich möchte einen Kaffee."),
  ("mögen ↔ möchte", "mögen — любить, нравиться (Ich mag Pizza); möchte — хотел(а) бы (Ich möchte eine Pizza).", "mögen — любити, подобатися (Ich mag Pizza); möchte — хотів (хотіла) б (Ich möchte eine Pizza).")], """
g|Du ___ sehr gut kochen.|kannst|können|1
g|Ihr ___ hier warten.|müsst|müssen|1
g|Was ___ Sie trinken?|möchten|möchten|2
e|Darfst ich hier sitzen?|Darfst|Darf|3
o|Wir|müssen jetzt gehen.|0
g|Ich ___ Pilot werden! Das ist mein Traum.|will|wollen|+0
g|Was ___ du am Wochenende machen?|willst|wollen|+0
g|___ Sie noch etwas? — Ja, eine Cola, bitte.|Möchten|möchten|+0
g|Er ___ nicht mitkommen. Er hat keine Lust.|will|wollen|+0
e|Ich wille ein Eis.|wille|will|+0
e|Er willt nach Hause.|willt|will|+0
g|Der Arzt sagt, ich ___ viel trinken.|soll|sollen|+1
g|Was ___ ich tun?|soll|sollen|+1
g|Die Lehrerin sagt, wir ___ das Buch lesen.|sollen|sollen|+1
g|Du ___ deine Mutter anrufen. Sie wartet.|sollst|sollen|+1
e|Er sollt heute zu Hause bleiben.|sollt|soll|+1
o|Meine Mutter|sagt, ich soll früh schlafen.|+1
g|Morgen ist Sonntag. Ich ___ nicht arbeiten.|muss|müssen|+2
g|Hier ist Rauchen verboten. Man ___ nicht rauchen.|darf|dürfen|+2
g|Das Essen ist kostenlos. Du ___ nicht bezahlen.|musst|müssen|+2
g|Im Museum ___ man nicht fotografieren.|darf|dürfen|+2
e|Es sind Ferien. Die Kinder dürfen nicht früh aufstehen.|dürfen|müssen|+2
e|Das ist verboten! Du musst hier nicht parken.|musst|darfst|+2
g|Ich ___ ein bisschen Deutsch.|kann|können|+3
g|Es ist spät, ich ___ nach Hause.|muss|müssen|+3
g|Ich ___ ein Eis, bitte.|möchte|möchten|+3
e|Er kann gut Englisch können.|können|—|+3
o|Ich|muss jetzt nach Hause.|+3
o|Kannst|du Englisch?|+3
g|Ich ___ Pizza. Sie ist mein Lieblingsessen.|mag|mögen|+4
g|___ du Katzen?|Magst|mögen|+4
g|Ich ___ eine Pizza bestellen.|möchte|möchten|+4
g|Wir ___ unsere Lehrerin.|mögen|mögen|+4
e|Ich möchte Hunde, sie sind so lieb.|möchte|mag|+4
e|Er mögt keinen Fisch.|mögt|mag|+4
g|___ Sie einen Kaffee?|Möchten|möchten|2
g|___ ich das Fenster öffnen?|Darf|dürfen|3"""),

"trennbar": ([
  ("…, weil ich aufstehe", "В придаточном (weil, dass, wann) приставка остаётся с глаголом в конце: …, weil ich früh aufstehe.", "У підрядному (weil, dass, wann) префікс лишається з дієсловом у кінці: …, weil ich früh aufstehe."),
  ("angerufen · eingekauft", "В Perfekt ge- встаёт между приставкой и глаголом: angerufen, eingekauft, aufgestanden.", "У Perfekt ge- стає між префіксом і дієсловом: angerufen, eingekauft, aufgestanden."),
  ("Steh auf!", "В Imperativ приставка тоже в конце: Steh auf! Mach die Tür zu! Ruf mich an!", "В Imperativ префікс теж у кінці: Steh auf! Mach die Tür zu! Ruf mich an!"),
  ("an · auf · aus · ab · mit · zurück", "Частые отделяемые приставки и их смысл: an (fängt an), auf (macht auf), aus (macht aus), ab (fährt ab), mit (kommt mit), zurück (kommt zurück).", "Часті відокремлювані префікси та їхній зміст: an (fängt an), auf (macht auf), aus (macht aus), ab (fährt ab), mit (kommt mit), zurück (kommt zurück)."),
  ("Kommst du mit?", "Вопрос: глагол на первом месте или после W-слова, приставка — в конце: Kommst du mit? Wann fängt der Film an?", "Питання: дієслово на першому місці або після W-слова, префікс — у кінці: Kommst du mit? Wann fängt der Film an?")], """
g|Ich ___ im Supermarkt ___.|kaufe … ein|einkaufen|0
g|Wir ___ heute Abend ___.|sehen … fern|fernsehen|0
g|Ich will heute ___.|fernsehen|fernsehen|1
g|Wir ___ Oma am Sonntag.|besuchen|besuchen|2
e|Ich verkaufe mein Auto ver.|ver|—|2
g|Ich bin müde, weil ich früh ___.|aufstehe|aufstehen|+0
g|Ich weiß, dass der Film um acht ___.|anfängt|anfangen|+0
g|Er sagt, dass er heute ___.|mitkommt|mitkommen|+0
o|Ich bin müde,|weil ich früh aufstehe.|+0
o|Er sagt,|dass er heute mitkommt.|+0
o|Ich weiß nicht,|wann der Film anfängt.|+0
g|Ich habe dich gestern ___.|angerufen|anrufen|+1
g|Wir haben im Supermarkt ___.|eingekauft|einkaufen|+1
g|Der Zug ist pünktlich ___.|angekommen|ankommen|+1
g|Wann bist du heute ___?|aufgestanden|aufstehen|+1
e|Ich habe gestern geanrufen.|geanrufen|angerufen|+1
e|Wir haben schon geeinkauft.|geeinkauft|eingekauft|+1
g|Max, ___ bitte ___! Es ist 7 Uhr.|steh … auf/stehe … auf|aufstehen|+2
g|___ die Tür ___, bitte!|Mach … zu/Mache … zu|zumachen|+2
g|___ mich morgen ___!|Ruf … an/Rufe … an|anrufen|+2
g|Kinder, ___ bitte ___!|kommt … mit|mitkommen|+2
o|Bitte|mach das Fenster auf!|+2
o|Mach|bitte das Licht aus!|+2|das Licht bitte aus!
g|Der Film ___ um 20 Uhr ___.|fängt … an|anfangen|+3
g|Wann ___ du ___?|kommst … zurück|zurückkommen|+3
g|Ich ___ das Licht ___.|mache … aus|ausmachen|+3
g|Der Bus ___ gleich ___.|fährt … ab|abfahren|+3
e|Ich mache das Fenster an.|an|auf|+3
e|Der Zug kommt um 10 Uhr auf.|auf|an|+3
g|___ du heute ___?|Kommst … mit|mitkommen|+4
g|Wann ___ der Kurs ___?|fängt … an|anfangen|+4
g|___ du mich heute Abend ___?|Rufst … an|anrufen|+4
o|Wann|kommst du zurück?|+4
o|Stehst|du morgen früh auf?|+4
o|Wo|steigen wir aus?|+4"""),

"zeit": ([
  ("halb acht = 7:30", "⚠ halb + СЛЕДУЮЩИЙ час: halb acht = 7:30 (половина до восьми), halb eins = 12:30.", "⚠ halb + НАСТУПНА година: halb acht = 7:30 (пів на восьму), halb eins = 12:30."),
  ("Viertel nach · Viertel vor", "nach — после, vor — до: 7:15 Viertel nach sieben, 7:45 Viertel vor acht, 9:10 zehn nach neun.", "nach — після, vor — до: 7:15 Viertel nach sieben, 7:45 Viertel vor acht, 9:10 zehn nach neun."),
  ("19:45 Uhr", "Официально (вокзал, радио, запись к врачу): 0–24 часа и минуты числом: neunzehn Uhr fünfundvierzig; без halb и Viertel.", "Офіційно (вокзал, радіо, запис до лікаря): 0–24 години й хвилини числом: neunzehn Uhr fünfundvierzig; без halb і Viertel."),
  ("am dritten Mai", "Дата — порядковое число: der dritte Mai, am dritten Mai; 1–19: -te (erste, dritte, siebte), с 20: -ste (zwanzigste).", "Дата — порядкове число: der dritte Mai, am dritten Mai; 1–19: -te (erste, dritte, siebte), з 20: -ste (zwanzigste)."),
  ("seit · vor · ab · bis", "seit — с того времени и до сих пор; vor — назад; ab — начиная с; bis — до: seit drei Jahren, vor zwei Tagen, ab Montag, bis 18 Uhr.", "seit — відтоді й досі; vor — тому; ab — починаючи з; bis — до: seit drei Jahren, vor zwei Tagen, ab Montag, bis 18 Uhr."),
  ("von … bis", "От и до: von Montag bis Freitag, von 9 bis 12 Uhr (не «zu»).", "Від і до: von Montag bis Freitag, von 9 bis 12 Uhr (не «zu»)."),
  ("gegen acht", "«Около»: gegen acht, um acht herum (не «gegen um»).", "«Близько»: gegen acht, um acht herum (не «gegen um»).")], """
g|Ich stehe ___ 7 Uhr auf.|um|—|0
g|___ Wochenende fahren wir weg.|Am|—|1
g|___ Januar ist es kalt.|Im|—|2
e|Ich bin in 1995 geboren.|in|—|3
e|Am Nacht schlafe ich.|Am|In der|3
g|7:30 — Es ist halb ___.|acht|—|+0
g|10:30 — Es ist halb ___.|elf|—|+0
g|12:30 — Es ist ___ eins.|halb|—|+0
g|Der Kurs beginnt um halb neun, also um ___ Uhr dreißig.|acht|—|+0
e|Es ist 6:30, also halb sechs.|sechs|sieben|+0
e|Der Film beginnt um 8:30, also um halb acht.|acht|neun|+0
g|7:15 — Es ist Viertel ___ sieben.|nach|—|+1
g|7:45 — Es ist Viertel ___ acht.|vor|—|+1
g|9:10 — Es ist zehn ___ neun.|nach|—|+1
g|5:55 — Es ist fünf ___ sechs.|vor|—|+1
e|8:15 — Es ist Viertel vor acht.|vor|nach|+1
e|2:50 — Es ist zehn nach drei.|nach|vor|+1
g|21:15 — Der Zug fährt um ___ Uhr fünfzehn.|einundzwanzig|—|+2
g|18:30 — Der Laden schließt um achtzehn Uhr ___.|dreißig|—|+2
g|20:00 — Die Nachrichten beginnen um ___ Uhr.|zwanzig|—|+2
g|13:05 — Das Treffen ist um dreizehn Uhr ___.|fünf|—|+2
e|17:30 — Der Bus kommt um siebzehn Uhr halb.|halb|dreißig|+2
e|16:20 — Er kommt um sechzehn Uhr zwanzig Minuten.|Minuten|—|+2
g|Heute ist der ___ Mai.|dritte|3.|+3
g|Mein Geburtstag ist am ___ Juni.|ersten|1.|+3
g|Wir fahren am ___ Juli.|siebten|7.|+3
g|Weihnachten ist am ___ Dezember.|fünfundzwanzigsten|25.|+3
e|Heute ist der dreite April.|dreite|dritte|+3
e|Das Fest ist am zwanzigten März.|zwanzigten|zwanzigsten|+3
g|Ich wohne ___ drei Jahren in Wien.|seit|—|+4
g|Ich war ___ zwei Tagen beim Arzt.|vor|—|+4
g|___ Montag ist der Laden geöffnet.|Ab|—|+4
g|Ich warte ___ 18 Uhr.|bis|—|+4
e|Ich lerne Deutsch vor zwei Jahren.|vor|seit|+4
e|Er wohnt hier vor einem Jahr.|vor|seit|+4
g|Ich arbeite ___ Montag bis Freitag.|von|—|+5
g|Der Kurs ist von 9 ___ 12 Uhr.|bis|—|+5
g|___ 8 bis 10 Uhr habe ich Zeit.|Von|—|+5
o|Die Praxis|ist von 8 bis 12 Uhr geöffnet.|+5
e|Ich arbeite von 9 Uhr zu 17 Uhr.|zu|bis|+5
e|Der Laden ist von Montag zu Samstag offen.|zu|bis|+5
g|Ich komme ___ acht, vielleicht etwas später.|gegen|—|+6
g|Wir essen um zwölf ___.|herum|—|+6
g|Er kommt so ___ neun Uhr.|gegen|—|+6
e|Ich bin gegen um acht da.|um|—|+6
o|Ich|komme gegen sieben Uhr.|+6
o|Wir|treffen uns gegen acht.|+6
e|Am Nacht ist es dunkel.|Am|In der|3"""),

"imperativ": ([
  ("Fahr! Schlaf!", "⚠ a → ä в Imperativ НЕ переходит: du fährst, но Fahr! du schläfst, но Schlaf! du läufst, но Lauf!", "⚠ a → ä в Imperativ НЕ переходить: du fährst, але Fahr! du schläfst, але Schlaf! du läufst, але Lauf!"),
  ("Warte! Arbeite!", "Основа на -t, -d, -chn, -ffn — с -e: Warte! Arbeite! Antworte! Öffne!", "Основа на -t, -d, -chn, -ffn — з -e: Warte! Arbeite! Antworte! Öffne!"),
  ("Sei! Seid! Seien Sie!", "⚠ sein — особые формы: Sei leise! Seid leise! Seien Sie leise!", "⚠ sein — особливі форми: Sei leise! Seid leise! Seien Sie leise!"),
  ("Gehen wir! · Lass uns …", "«Давай(те)»: глагол + wir (Gehen wir!) или Lass / Lasst uns … + инфинитив.", "«Давай(те)»: дієслово + wir (Gehen wir!) або Lass / Lasst uns … + інфінітив."),
  ("Komm doch mal!", "Смягчить просьбу: bitte, doch, mal: Komm doch mal her! Ruf mich mal an!", "Пом'якшити прохання: bitte, doch, mal: Komm doch mal her! Ruf mich mal an!"),
  ("Bitte nicht rauchen!", "Инфинитив как указание — на табличках, в рецептах, объявлениях: Bitte nicht rauchen! Einsteigen!", "Інфінітив як вказівка — на табличках, у рецептах, оголошеннях: Bitte nicht rauchen! Einsteigen!"),
  ("Beeil dich! Setzen Sie sich!", "Возвратные: Beeil dich! Beeilt euch! Setzen Sie sich! (без du / ihr).", "Зворотні: Beeil dich! Beeilt euch! Setzen Sie sich! (без du / ihr).")], """
g|Paul, ___ mir bitte!|hilf|helfen|3
g|___ Sie bitte langsam!|Sprechen|sprechen|2
g|Tom, ___ das Buch!|lies|lesen|3
g|Kinder, ___ die Hausaufgaben!|macht|machen|1
g|Lisa, ___ mich an!|ruf/rufe|anrufen|0
e|Kommst bitte!|Kommst|Komm|0
g|Tom, ___ bitte langsam!|fahr/fahre|fahren|+0
g|___ gut, Lina!|Schlaf/Schlafe|schlafen|+0
g|___ schnell, der Bus kommt!|Lauf/Laufe|laufen|+0
g|Max, ___ deine Tasche!|trag/trage|tragen|+0
e|Fähr nicht so schnell!|Fähr|Fahr|+0
e|Schläf jetzt, es ist spät!|Schläf|Schlaf|+0
g|Bitte ___ einen Moment!|warte|warten|+1
g|___ nicht so viel!|Arbeite|arbeiten|+1
g|Bitte ___ mir!|antworte|antworten|+1
g|Bitte ___ das Paket!|öffne|öffnen|+1
e|Arbeit nicht so lange!|Arbeit|Arbeite|+1
e|Bitte antwort mir schnell!|antwort|antworte|+1
g|Kinder, ___ bitte leise!|seid|sein|+2
g|Herr Kunz, ___ Sie bitte pünktlich!|seien|sein|+2
g|___ nicht traurig, Anna!|Sei|sein|+2
g|Leute, ___ vorsichtig!|seid|sein|+2
e|Bist leise, Tom!|Bist|Sei|+2
e|Frau Lang, sind Sie bitte pünktlich!|sind|seien|+2
g|Es ist spät. ___ wir nach Hause!|Gehen|gehen|+3
g|___ wir eine Pause!|Machen|machen|+3
g|Lass ___ gehen!|uns|wir|+3
g|___ uns ins Kino gehen!|Lass/Lasst|lassen|+3
e|Lass wir gehen!|wir|uns|+3
o|Fahren|wir mit dem Bus!|+3
g|Komm ___ mal her!|doch|—|+4
g|Ruf mich ___ an!|mal|—|+4
g|Setz dich ___!|doch|—|+4
g|___ helfen Sie mir!|Bitte|—|+4
o|Komm|doch mal vorbei!|+4
o|Sag|mal, wie geht's?|+4
g|Bitte nicht ___!|rauchen|rauchen|+5
g|Alle ___! Der Zug fährt ab.|einsteigen|einsteigen|+5
g|Bitte Abstand ___!|halten|halten|+5
g|Zwiebeln klein ___.|schneiden|schneiden|+5
e|Bitte nicht rauch!|rauch|rauchen|+5
o|Bitte|nicht stören!|+5
g|___ dich! Der Bus kommt.|Beeil|beeilen|+6
g|Herr Kim, ___ Sie sich bitte!|setzen|setzen|+6
g|___ dich warm an!|Zieh|anziehen|+6
g|Kinder, ___ euch die Hände!|wascht|waschen|+6
e|Beeil du dich!|du|—|+6
e|Setzen Sie dich bitte!|dich|sich|+6"""),

"vokalwechsel": ([
  ("au → äu", "au → äu у du и er: laufen → du läufst, er läuft.", "au → äu у du та er: laufen → du läufst, er läuft."),
  ("nehmen → nimmt", "⚠ nehmen: du nimmst, er nimmt — меняется и гласная, и согласная (ich nehme, wir nehmen).", "⚠ nehmen: du nimmst, er nimmt — змінюється і голосна, і приголосна (ich nehme, wir nehmen)."),
  ("werden → wird · halten → hält", "⚠ werden: du wirst, er wird; halten: er hält; treten: er tritt — без -et.", "⚠ werden: du wirst, er wird; halten: er hält; treten: er tritt — без -et."),
  ("gehen · stehen · kommen", "⚠ gehen, stehen, kommen, bezahlen — без смены гласной: er geht, er steht, er kommt.", "⚠ gehen, stehen, kommen, bezahlen — без зміни голосної: er geht, er steht, er kommt."),
  ("ich fahre · ich esse", "⚠ У ich смены нет никогда: ich fahre, ich esse, ich lese, ich nehme.", "⚠ У ich зміни немає ніколи: ich fahre, ich esse, ich lese, ich nehme."),
  ("Nimm! Lies! · Fahr!", "Imperativ du: e → i / ie остаётся (Nimm! Gib! Lies!), a → ä — нет (Fahr!).", "Imperativ du: e → i / ie лишається (Nimm! Gib! Lies!), a → ä — ні (Fahr!).")], """
g|Du ___ zu viel.|isst|essen|1
g|Er ___ jeden Abend fern.|sieht|fernsehen|2
g|Ihr ___ sehr gut Deutsch.|sprecht|sprechen|3
g|Mein Sohn ___ einen Rucksack.|trägt|tragen|0
e|Wir sieht einen Film.|sieht|sehen|3
g|Er ___ jeden Morgen 5 km.|läuft|laufen|+0
g|___ du schnell?|Läufst|laufen|+0
g|Wir ___ zusammen.|laufen|laufen|+0
g|Was ___ heute im Kino?|läuft|laufen|+0
e|Mein Hund lauft schnell.|lauft|läuft|+0
e|Du laufst zu langsam.|laufst|läufst|+0
g|Du ___ den Bus, ich ___ das Taxi.|nimmst … nehme|nehmen|+1
g|Er ___ immer Zucker.|nimmt|nehmen|+1
g|Welchen Kuchen ___ du?|nimmst|nehmen|+1
g|Wir ___ die Suppe.|nehmen|nehmen|+1
e|Sie nihmt das Rad.|nihmt|nimmt|+1
e|Ich nimme einen Tee.|nimme|nehme|+1
g|Er ___ Arzt.|wird|werden|+2
g|Du ___ bald 18.|wirst|werden|+2
g|Der Bus ___ an der Haltestelle.|hält|halten|+2
g|Er ___ auf die Bremse.|tritt|treten|+2
e|Es werdet kalt.|werdet|wird|+2
e|Er wirdt Lehrer.|wirdt|wird|+2
g|Er ___ zur Schule.|geht|gehen|+3
g|Wo ___ dein Auto?|steht|stehen|+3
g|Sie ___ aus Polen.|kommt|kommen|+3
g|Er ___ die Rechnung.|bezahlt|bezahlen|+3
e|Er gieht nach Hause.|gieht|geht|+3
e|Das Auto stäht dort.|stäht|steht|+3
g|Ich ___ gern Pizza.|esse|essen|+4
g|Ich ___ ein Buch.|lese|lesen|+4
g|Ich ___ mit dem Zug.|fahre|fahren|+4
g|Ich ___ Deutsch und Englisch.|spreche|sprechen|+4
e|Ich fähre nach Kyjiw.|fähre|fahre|+4
e|Ich lies gern Krimis.|lies|lese|+4
g|___ das Buch, Anna!|Nimm|nehmen|+5
g|___ mir bitte das Salz!|Gib|geben|+5
g|___ den Text, Tom!|Lies|lesen|+5
g|___ nicht so schnell!|Fahr/Fahre|fahren|+5
e|Nehm doch ein Stück Kuchen!|Nehm|Nimm|+5
e|Gebe mir das Buch!|Gebe|Gib|+5"""),
}


# ───────────────────────── A2 ─────────────────────────
PLUS_DE.update({
"dativ": ([
  ("antworten · gratulieren · schmecken · passen", "Ещё глаголы с Dativ: antworten, gratulieren, schmecken, passen, fehlen, glauben, folgen: Ich glaube dir.", "Ще дієслова з Dativ: antworten, gratulieren, schmecken, passen, fehlen, glauben, folgen: Ich glaube dir."),
  ("den Kindern · den Autos", "⚠ Dativ мн. ч. — существительное тоже получает -n: den Kindern, den Freunden; кроме -s и -n: den Autos, den Frauen.", "⚠ Dativ множини — іменник теж отримує -n: den Kindern, den Freunden; крім -s і -n: den Autos, den Frauen."),
  ("dem Kind das Buch · es ihm", "Порядок: сначала Dat., потом Akk. (Ich gebe dem Kind das Buch); местоимение Akk. — вперёд: Ich gebe es ihm.", "Порядок: спершу Dat., потім Akk. (Ich gebe dem Kind das Buch); займенник Akk. — уперед: Ich gebe es ihm."),
  ("nach Hause ↔ zu Hause", "⚠ nach Hause — домой (куда?), zu Hause — дома (где?).", "⚠ nach Hause — додому (куди?), zu Hause — вдома (де?)."),
  ("nach Wien · in die Schweiz · zu Anna", "⚠ Куда: nach + город / страна без артикля; in die / in den + страна с артиклем; zu + человек или учреждение.", "⚠ Куди: nach + місто / країна без артикля; in die / in den + країна з артиклем; zu + людина чи установа."),
  ("aus ↔ von", "⚠ aus — изнутри и откуда родом (aus der Tasche, aus Polen); von — от человека, с поверхности (von meiner Mutter, vom Tisch).", "⚠ aus — зсередини й звідки родом (aus der Tasche, aus Polen); von — від людини, з поверхні (von meiner Mutter, vom Tisch)."),
  ("gegenüber · außer · ab", "Тоже с Dativ: gegenüber (часто после слова: dem Bahnhof gegenüber), außer (кроме), ab (с: ab dem 1. Mai).", "Теж із Dativ: gegenüber (часто після слова: dem Bahnhof gegenüber), außer (крім), ab (з: ab dem 1. Mai)."),
  ("Es tut mir leid · Wie geht es dir?", "Устойчивые с Dativ: Es tut mir leid. Wie geht es dir / Ihnen? Ist dir kalt?", "Сталі вирази з Dativ: Es tut mir leid. Wie geht es dir / Ihnen? Ist dir kalt?")], """
g|Wir fahren ___ dem Auto.|mit|—|0
e|Seit ein Jahr lerne ich Deutsch.|ein|einem|0
g|Ich spreche mit ___ Kollegin.|der|die|1
e|Sie spielt mit das Kind.|das|dem|1
g|Ich komme gerade ___ Arzt.|vom|von|2
g|Er ist ___ Friseur.|beim|bei|2
e|Wir gehen zum Party.|zum|zur|2
g|Die Tasche gehört ___ Frau dort.|der|die|3
e|Hilf den Mann!|den|dem|3
g|Bitte antworte ___!|mir|ich|+0
g|Wir gratulieren ___ zum Geburtstag.|dir|du|+0
g|Schmeckt ___ die Suppe?|dir|du|+0
g|Die Hose passt ___ nicht.|mir|ich|+0
e|Ich glaube dich nicht.|dich|dir|+0
e|Du fehlst mich sehr.|mich|mir|+0
g|Ich spiele mit den ___.|Kindern|Kinder|+1
g|Er hilft seinen ___.|Freunden|Freunde|+1
g|Wir fahren mit den ___.|Autos|Autos|+1
g|Ich spreche mit den ___.|Frauen|Frauen|+1
e|Sie spielt mit ihren Hunde.|Hunde|Hunden|+1
e|Ich wohne bei meinen Eltern und Geschwister.|Geschwister|Geschwistern|+1
g|Kannst du ___ das Salz geben?|mir|ich|+2
o|Ich|gebe dem Kind das Buch.|+2
o|Ich|gebe es dem Kind.|+2
o|Ich|gebe es ihm.|+2
o|Er|zeigt mir die Stadt.|+2
o|Er|zeigt sie mir.|+2
g|Ich gehe jetzt ___ Hause.|nach|—|+3
g|Heute Abend bin ich ___ Hause.|zu|—|+3
g|Kommst du heute früh ___ Hause?|nach|—|+3
g|Ich arbeite oft ___ Hause.|zu|—|+3
e|Ich fahre jetzt zu Hause.|zu|nach|+3
e|Bist du heute Abend nach Hause?|nach|zu|+3
g|Wir fliegen ___ Spanien.|nach|—|+4
g|Ich fahre ___ Schweiz.|in die|—|+4
g|Ich gehe heute ___ Anna.|zu|—|+4
g|Morgen fahre ich ___ Berlin.|nach|—|+4
e|Ich fahre nach meiner Oma.|nach|zu|+4
e|Wir fahren nach die Türkei.|nach|in|+4
g|Er kommt ___ Polen.|aus|—|+5
g|Das Geschenk ist ___ meiner Mutter.|von|—|+5
g|Nimm die Tasse ___ Tisch!|vom|von|+5
g|Sie nimmt das Handy ___ der Tasche.|aus|—|+5
e|Ich habe eine E-Mail aus meinem Chef.|aus|von|+5
e|Er kommt von der Ukraine.|von|aus|+5
g|Die Apotheke ist dem Bahnhof ___.|gegenüber|—|+6
g|Alle kommen ___ Paul.|außer|—|+6
g|___ dem 1. Mai ist das Café offen.|Ab|—|+6
g|Gegenüber ___ Kino ist ein Park.|dem|das|+6
e|Alle außer mich haben Zeit.|mich|mir|+6
e|Gegenüber die Schule wohnt mein Freund.|die|der|+6
g|Es tut ___ leid.|mir|ich|+7
g|Wie geht es ___, Frau Lang?|Ihnen|Sie|+7
g|Wie geht es ___, Tom?|dir|du|+7
g|Ist ___ kalt, Kinder?|euch|ihr|+7
e|Es tut mich leid.|mich|mir|+7
e|Wie geht es du?|du|dir|+7"""),

"perfekt": ([
  ("gebracht · gedacht · gewusst", "⚠ Смешанные: ge-…-t, но корень меняется: bringen → gebracht, denken → gedacht, wissen → gewusst, kennen → gekannt.", "⚠ Змішані: ge-…-t, але корінь змінюється: bringen → gebracht, denken → gedacht, wissen → gewusst, kennen → gekannt."),
  ("bleiben · passieren · werden → sein", "⚠ С sein и без движения: bleiben, sein, werden, passieren, begegnen: Ich bin zu Hause geblieben. Was ist passiert?", "⚠ Із sein і без руху: bleiben, sein, werden, passieren, begegnen: Ich bin zu Hause geblieben. Was ist passiert?"),
  ("habe das Auto gefahren", "⚠ fahren с объектом (Akk.) — haben: Ich habe das Auto gefahren; без объекта — sein: Ich bin nach Wien gefahren.", "⚠ fahren з об'єктом (Akk.) — haben: Ich habe das Auto gefahren; без об'єкта — sein: Ich bin nach Wien gefahren."),
  ("habe arbeiten müssen", "Модальный глагол с инфинитивом в Perfekt — два инфинитива: Ich habe arbeiten müssen (не «gemusst»). В речи чаще: ich musste arbeiten.", "Модальне дієслово з інфінітивом у Perfekt — два інфінітиви: Ich habe arbeiten müssen (не «gemusst»). У мові частіше: ich musste arbeiten."),
  ("…, weil ich … gesehen habe", "В придаточном haben / sein — в самом конце: …, weil ich ihn gesehen habe; …, dass er gekommen ist.", "У підрядному haben / sein — у самому кінці: …, weil ich ihn gesehen habe; …, dass er gekommen ist."),
  ("bin gewesen · habe gehabt", "sein → ich bin gewesen, haben → ich habe gehabt (в речи чаще ich war, ich hatte).", "sein → ich bin gewesen, haben → ich habe gehabt (у мові частіше ich war, ich hatte).")], """
g|Wir ___ lange Deutsch gelernt.|haben|haben|0
e|Ich bin gestern ein Buch gelesen.|bin|habe|0
g|Der Zug ___ pünktlich angekommen.|ist|sein|1
e|Wir haben nach Berlin geflogen.|haben|sind|1
g|Was hast du am Wochenende ___?|gemacht|machen|2
g|Ich habe dich lange nicht ___.|gesehen|sehen|2
e|Ich habe Brot gekaufen.|gekaufen|gekauft|2
g|Wir haben gestern lange ___.|telefoniert|telefonieren|3
e|Ich habe das Wort nicht geverstanden.|geverstanden|verstanden|3
g|Hast du schon ___?|eingekauft|einkaufen|4
e|Er hat mich angeruft.|angeruft|angerufen|4
g|Ich habe dir Blumen ___.|gebracht|bringen|+0
g|Ich habe oft an dich ___.|gedacht|denken|+0
g|Das habe ich nicht ___.|gewusst|wissen|+0
g|Wir haben ihn gut ___.|gekannt|kennen|+0
e|Er hat den Kuchen gebringt.|gebringt|gebracht|+0
e|Ich habe das nicht gewisst.|gewisst|gewusst|+0
g|Ich ___ gestern zu Hause geblieben.|bin|sein|+1
g|Was ___ passiert?|ist|sein|+1
g|Er ___ Lehrer geworden.|ist|sein|+1
g|Ich ___ ihm im Park begegnet.|bin|sein|+1
e|Was hat passiert?|hat|ist|+1
e|Wir haben lange im Café geblieben.|haben|sind|+1
g|Ich ___ das Auto in die Garage gefahren.|habe|haben|+2
g|Wir ___ mit dem Auto nach Prag gefahren.|sind|sein|+2
g|Er ___ seinen Sohn zur Schule gefahren.|hat|haben|+2
g|Ich ___ gestern viel Rad gefahren.|bin|sein|+2
e|Mein Vater ist früher einen Bus gefahren.|ist|hat|+2
e|Ich habe mit dem Zug nach Köln gefahren.|habe|bin|+2
g|Ich habe gestern lange arbeiten ___.|müssen|müssen|+3
g|Er hat nicht kommen ___.|können|können|+3
g|Wir haben nicht so lange bleiben ___.|wollen|wollen|+3
e|Ich habe arbeiten gemusst.|gemusst|müssen|+3
e|Sie hat nicht schlafen gekonnt.|gekonnt|können|+3
o|Ich|habe gestern lange warten müssen.|+3
g|Ich bin müde, weil ich schlecht geschlafen ___.|habe|haben|+4
g|Ich weiß, dass er schon gekommen ___.|ist|sein|+4
g|Sie fragt, ob ich das Buch gelesen ___.|habe|haben|+4
o|Ich bin froh,|dass du mich angerufen hast.|+4
o|Er ist müde,|weil er lange gearbeitet hat.|+4
o|Ich weiß nicht,|wo ich meinen Schlüssel gelassen habe.|+4
g|Wo ___ du gestern gewesen?|bist|sein|+5
g|Ich habe keine Zeit ___.|gehabt|haben|+5
g|Wir sind letztes Jahr in Rom ___.|gewesen|sein|+5
g|Hast du Glück ___?|gehabt|haben|+5
e|Ich habe krank gewesen.|habe|bin|+5
e|Er ist viel Arbeit gehabt.|ist|hat|+5
g|Wir haben gestern lange ___.|ferngesehen|fernsehen|4"""),

"weil": ([
  ("Ich glaube, dass …", "dass — после глаголов мнения и знания: glauben, denken, hoffen, wissen, finden: Ich hoffe, dass du kommst.", "dass — після дієслів думки й знання: glauben, denken, hoffen, wissen, finden: Ich hoffe, dass du kommst."),
  ("…, weil er angerufen hat", "⚠ В конце придаточного — всё сказуемое: отделяемый глагол слитно (…, weil ich früh aufstehe), Perfekt — Partizip + haben/sein.", "⚠ У кінці підрядного — весь присудок: відокремлюване дієслово разом (…, weil ich früh aufstehe), Perfekt — Partizip + haben/sein."),
  ("bevor · bis · seit", "Союзы времени: bevor — прежде чем, bis — пока не / до тех пор, seit — с тех пор как. Глагол — в конец.", "Сполучники часу: bevor — перш ніж, bis — поки не / доти, seit — відтоді як. Дієслово — в кінець."),
  ("wenn ↔ ob", "⚠ «ли» — ob (Ich weiß nicht, ob er kommt); «если» — wenn (Wenn du Zeit hast, …).", "⚠ «чи» — ob (Ich weiß nicht, ob er kommt); «якщо» — wenn (Wenn du Zeit hast, …)."),
  ("damit", "damit — «чтобы», когда у частей разные подлежащие: Ich spreche langsam, damit du mich verstehst.", "damit — «щоб», коли в частинах різні підмети: Ich spreche langsam, damit du mich verstehst.")], """
g|Er sagt, dass er keine Zeit ___.|hat|haben|0
g|Ich lerne viel, weil ich die Prüfung bestehen ___.|will|wollen|3
e|Er isst viel, weil er keinen Hunger hat.|weil|obwohl|1
o|Weil ich krank bin,|bleibe ich heute zu Hause.|2
o|Obwohl es kalt ist,|gehen wir schwimmen.|2
o|Ich weiß,|dass du gut Deutsch sprechen kannst.|3|dass du Deutsch gut sprechen kannst.
g|Ich hoffe, ___ du bald kommst.|dass|—|+0
g|Ich finde, ___ das Essen gut schmeckt.|dass|—|+0
g|Wir wissen, ___ Deutsch nicht leicht ist.|dass|—|+0
e|Ich denke, ob er recht hat.|ob|dass|+0
e|Ich glaube, weil sie Ärztin ist.|weil|dass|+0
o|Ich hoffe,|dass es morgen nicht regnet.|+0
g|Ich bin müde, weil ich jeden Tag früh ___.|aufstehe|aufstehen|+1
g|Er ist glücklich, weil seine Freundin ___.|angerufen hat|anrufen|+1
g|Ich weiß nicht, wann der Zug ___.|ankommt|ankommen|+1
g|Sag mir, wenn du ___.|zurückkommst|zurückkommen|+1
o|Sie ist froh,|weil sie die Prüfung bestanden hat.|+1
o|Ich rufe dich an,|wenn ich in Wien ankomme.|+1
g|___ ich frühstücke, dusche ich.|Bevor|—|+2
g|Warte hier, ___ ich zurückkomme.|bis|—|+2
g|___ ich in Wien wohne, lerne ich Deutsch.|Seit|—|+2
g|Ich putze die Zähne, ___ ich ins Bett gehe.|bevor|—|+2
e|Wir warten, seit der Bus kommt.|seit|bis|+2
o|Bevor ich esse,|wasche ich mir die Hände.|+2
g|Ich weiß nicht, ___ er heute kommt.|ob|—|+3
g|___ du Hunger hast, iss etwas!|Wenn|—|+3
g|Kannst du mir sagen, ___ der Laden offen ist?|ob|—|+3
g|Ich komme, ___ ich Zeit habe.|wenn|—|+3
e|Ich frage ihn, wenn er mitkommt.|wenn|ob|+3
e|Ob es regnet, bleibe ich zu Hause.|Ob|Wenn|+3
g|Ich spreche langsam, ___ du mich verstehst.|damit|—|+4
g|Er gibt ihr Geld, ___ sie ein Ticket kauft.|damit|—|+4
g|Mach das Fenster zu, damit es nicht so kalt ___.|ist|sein|+4
o|Ich schreibe die Adresse auf,|damit ich sie nicht vergesse.|+4
e|Wir fahren früh los, dass wir pünktlich sind.|dass|damit|+4
e|Ich erkläre es noch einmal, damit du es verstehen.|verstehen|verstehst|+4
g|Ich glaube, dass er heute nicht kommen ___.|kann|können|3"""),

"pronomen": ([
  ("Ich gebe es dir.", "Два местоимения: сначала Akk., потом Dat.: Ich gebe es dir. Er zeigt sie mir.", "Два займенники: спершу Akk., потім Dat.: Ich gebe es dir. Er zeigt sie mir."),
  ("es regnet · es gibt", "⚠ es без смысла «оно»: Es regnet. Es gibt … Wie geht es dir? Es ist spät. Без es нельзя.", "⚠ es без значення «воно»: Es regnet. Es gibt … Wie geht es dir? Es ist spät. Без es не можна."),
  ("jemand · niemand · etwas · nichts", "Неопределённые: jemand (кто-то), niemand (никто), etwas (что-то), nichts (ничего); с niemand / nichts второго nicht нет.", "Неозначені: jemand (хтось), niemand (ніхто), etwas (щось), nichts (нічого); з niemand / nichts другого nicht немає."),
  ("einen · keinen · welche", "Вместо существительного: Hast du einen Stift? — Ja, ich habe einen / Nein, keinen. Ein Auto? — Keins. Äpfel? — Ja, es gibt welche.", "Замість іменника: Hast du einen Stift? — Ja, ich habe einen / Nein, keinen. Ein Auto? — Keins. Äpfel? — Ja, es gibt welche."),
  ("Der ist nett!", "В разговоре вместо er / sie / es — der / die / das, особенно в начале: Kennst du Tom? — Ja, der ist nett. Den kenne ich.", "У розмові замість er / sie / es — der / die / das, особливо на початку: Kennst du Tom? — Ja, der ist nett. Den kenne ich."),
  ("ihn · ihm · ihr · ihnen · Ihnen", "⚠ Похожие формы: ihn — его (Akk.), ihm — ему, ihr — ей, ihnen — им, Ihnen — Вам.", "⚠ Схожі форми: ihn — його (Akk.), ihm — йому, ihr — їй, ihnen — їм, Ihnen — Вам.")], """
g|Ich liebe ___.|dich|du|0
e|Ich kenne er nicht.|er|ihn|0
g|Ich schreibe ___ eine E-Mail.|ihm|er|1
e|Gib mich bitte das Salz!|mich|mir|1
g|Das Essen schmeckt ___ sehr gut.|mir|ich|2
e|Gefällt dich das Kleid?|dich|dir|2
g|Ich warte auf ___.|dich|du|3
e|Er fährt ohne mir.|mir|mich|3
g|Wo ist mein Buch? Gib ___ ___ bitte!|es … mir|—|+0
g|Das Foto? Ich schicke ___ dir.|es|es|+0
g|Die Fotos? Ich zeige ___ dir morgen.|sie|sie|+0
o|Ich|gebe es dir morgen.|+0
o|Kannst|du es mir zeigen?|+0
o|Er|schenkt ihn ihr.|+0
g|___ regnet schon den ganzen Tag.|Es|—|+1
g|Im Park gibt ___ einen See.|es|—|+1
g|Wie geht ___ dir?|es|—|+1
g|Heute ist ___ sehr windig.|es|—|+1
e|Er regnet heute.|Er|Es|+1
e|Hier gibt sie viele Cafés.|sie|es|+1
g|Ist ___ da? — Nein, niemand.|jemand|—|+2
g|Ich habe ___ für dich. Ein Geschenk!|etwas|—|+2
g|Ich weiß ___. Ich bin neu hier.|nichts|—|+2
g|___ hat angerufen. Ich weiß nicht, wer.|Jemand|—|+2
e|Niemand nicht weiß das.|nicht|—|+2
o|Hast|du etwas gehört?|+2
g|Hast du einen Stift? — Ja, ich habe ___.|einen|—|+3
g|Hast du ein Auto? — Nein, ich habe ___.|keins/keines|—|+3
g|Brauchst du eine Tüte? — Nein, ich habe schon ___.|eine|—|+3
g|Gibt es noch Äpfel? — Ja, es gibt noch ___.|welche|—|+3
e|Hast du einen Schirm? — Nein, ich habe kein.|kein|keinen|+3
e|Haben wir noch Eier? — Ja, wir haben noch sie.|sie|welche|+3
g|Kennst du Tom? — Ja, ___ ist sehr nett.|der|—|+4
g|Wie findest du die Jacke? — ___ ist super!|Die|—|+4
g|Siehst du das Haus? ___ gehört meinem Onkel.|Das|—|+4
g|Kennst du Lisa? — Ja, ___ kenne ich gut.|die|—|+4
e|Kennst du den Film? — Ja, das ist toll.|das|der|+4
o|Der Kuchen?|Den habe ich selbst gemacht.|+4
g|Ich sehe Paul und gebe ___ das Buch.|ihm|er|+5
g|Ich sehe Paul und rufe ___.|ihn|er|+5
g|Ich sehe Anna und helfe ___.|ihr|sie|+5
g|Die Kinder warten. Ich bringe ___ Wasser.|ihnen|sie|+5
e|Ich danke ihn für die Hilfe.|ihn|ihm|+5
e|Frau Kim, ich gebe ihnen meine Nummer.|ihnen|Ihnen|+5"""),

"reflexiv": ([
  ("sich beeilen · sich erholen", "Только с sich: sich beeilen, sich erholen, sich erkälten, sich verlieben, sich bedanken — без sich нельзя.", "Лише з sich: sich beeilen, sich erholen, sich erkälten, sich verlieben, sich bedanken — без sich не можна."),
  ("mich waschen ↔ das Auto waschen", "Если действие на другого — sich не нужен: Ich wasche mich ↔ Ich wasche das Auto. Ich ziehe mich an ↔ Ich ziehe das Kind an.", "Якщо дія на іншого — sich не треба: Ich wasche mich ↔ Ich wasche das Auto. Ich ziehe mich an ↔ Ich ziehe das Kind an."),
  ("mich vorstellen ↔ mir vorstellen", "⚠ sich vorstellen: Ich stelle mich vor — представляюсь; Ich stelle mir das vor — представляю себе.", "⚠ sich vorstellen: Ich stelle mich vor — представляюся; Ich stelle mir das vor — уявляю собі."),
  ("Freust du dich?", "Место sich: в вопросе — после du / Sie (Freust du dich?); в придаточном — после союза или подлежащего: …, weil sich alle freuen.", "Місце sich: у питанні — після du / Sie (Freust du dich?); у підрядному — після сполучника або підмета: …, weil sich alle freuen."),
  ("wir treffen uns", "Друг друга: wir treffen uns, ihr kennt euch, sie lieben sich.", "Один одного: wir treffen uns, ihr kennt euch, sie lieben sich."),
  ("für mich · bei sich", "⚠ «себя / с собой» после предлога: für mich, für dich; у er / sie / Sie — sich: Er hat kein Geld bei sich (не «bei ihm»).", "⚠ «себе / із собою» після прийменника: für mich, für dich; у er / sie / Sie — sich: Er hat kein Geld bei sich (не «bei ihm»).")], """
g|Du ärgerst ___ zu viel.|dich|sich|0
e|Ich setze sich neben dich.|sich|mich|0
g|Ich putze ___ die Zähne.|mir|sich|1
e|Wasch dich die Hände!|dich|dir|1
g|Ich interessiere mich ___ Sport.|für|—|2
e|Ich freue mich über die Ferien nächste Woche.|über|auf|2
g|Wir müssen ___ beeilen.|uns|sich|+0
g|Hast du ___ im Urlaub gut erholt?|dich|sich|+0
g|Ich habe ___ erkältet.|mich|sich|+0
g|Er hat ___ in Anna verliebt.|sich|—|+0
e|Ich beeile heute.|beeile|beeile mich|+0
e|Sie hat erkältet.|erkältet|sich erkältet|+0
g|Ich wasche ___ jeden Morgen.|mich|sich|+1
g|Am Samstag wasche ich ___ Auto.|das|—|+1
e|Ich wasche mich das Auto.|mich|—|+1
e|Sie kämmt sich ihre Tochter.|sich|—|+1
o|Morgens|ziehe ich mich schnell an.|+1
o|Ich|ziehe meinen Sohn an.|+1
g|Darf ich ___ vorstellen? Ich heiße Ana.|mich|sich|+2
g|Ich kann ___ das nicht vorstellen!|mir|sich|+2
g|Stell ___ vor: Ich habe im Lotto gewonnen!|dir|sich|+2
g|Bitte stellen Sie ___ kurz vor.|sich|—|+2
e|Ich stelle mich ein Haus am Meer vor.|mich|mir|+2
e|Darf ich mir vorstellen? Mein Name ist Kim.|mir|mich|+2
g|Interessiert ___ dein Bruder für Musik?|sich|—|+3
g|Warum ärgerst du ___?|dich|sich|+3
o|Freust|du dich auf den Urlaub?|+3
o|Ich bin froh,|weil sich alle gut verstehen.|+3|weil alle sich gut verstehen.
o|Wann|treffen wir uns?|+3
o|Hast|du dich schon angemeldet?|+3
g|Wir kennen ___ seit zehn Jahren.|uns|sich|+4
g|Tom und Lisa lieben ___.|sich|—|+4
g|Kennt ihr ___ schon?|euch|sich|+4
g|Wo treffen wir ___ morgen?|uns|sich|+4
e|Wir sehen sich morgen!|sich|uns|+4
e|Ihr versteht sich gut.|sich|euch|+4
g|Das Geschenk ist für ___.|mich|ich|+5
g|Er denkt nur an ___.|sich|—|+5
g|Hast du Geld bei ___?|dir|du|+5
g|Sie hat keinen Schirm bei ___.|sich|—|+5
e|Er hat sein Handy nicht bei ihm.|ihm|sich|+5
e|Ich kaufe das für sich.|sich|mich|+5"""),

"wechselpraep": ([
  ("stellen ↔ stehen · setzen ↔ sitzen · hängen", "Пары: stellen / legen / setzen / hängen (куда? + Akk.) ↔ stehen / liegen / sitzen / hängen (где? + Dat.).", "Пари: stellen / legen / setzen / hängen (куди? + Akk.) ↔ stehen / liegen / sitzen / hängen (де? + Dat.)."),
  ("an ↔ auf", "⚠ an — у вертикали или края (an der Wand, am Fenster, an der Tür); auf — сверху на горизонтали (auf dem Tisch).", "⚠ an — біля вертикалі чи краю (an der Wand, am Fenster, an der Tür); auf — зверху на горизонталі (auf dem Tisch)."),
  ("zum Arzt ↔ ins Kino", "⚠ Внутрь — in + Akk. (ins Kino, in die Küche); к человеку и учреждению — zu + Dat. (zum Arzt, zum Bahnhof).", "⚠ Усередину — in + Akk. (ins Kino, in die Küche); до людини й установи — zu + Dat. (zum Arzt, zum Bahnhof)."),
  ("am Montag · vor einem Jahr", "⚠ Время — всегда Dativ: am Montag, in einer Woche, vor einem Jahr, im Mai.", "⚠ Час — завжди Dativ: am Montag, in einer Woche, vor einem Jahr, im Mai."),
  ("ankommen in + Dat.", "⚠ ankommen, bleiben — вопрос «где?», хотя похоже на движение: Ich komme in der Stadt an. Er bleibt in der Wohnung.", "⚠ ankommen, bleiben — питання «де?», хоч схоже на рух: Ich komme in der Stadt an. Er bleibt in der Wohnung."),
  ("über · unter · vor · hinter · neben · zwischen", "Все девять: an, auf, in, über, unter, vor, hinter, neben, zwischen — где? Dat., куда? Akk.", "Усі дев'ять: an, auf, in, über, unter, vor, hinter, neben, zwischen — де? Dat., куди? Akk.")], """
g|Mein Handy liegt auf ___ Bett.|dem|das|0
e|Wir wohnen in die Stadt.|die|der|0
g|Leg das Buch auf ___ Tisch!|den|der|1
e|Ich gehe in der Küche.|der|die|1
g|Ich ___ das Kind ins Bett.|lege|legen|2
e|Der Teller stellt auf dem Tisch.|stellt|steht|2
g|Wir fahren ___ Meer.|ans|an|3
e|Ich arbeite ins Büro.|ins|im|3
g|Ich ___ die Lampe auf den Tisch.|stelle|stellen|+0
g|Die Lampe ___ auf dem Tisch.|steht|stehen|+0
g|Das Kind ___ auf dem Stuhl.|sitzt|sitzen|+0
g|Ich ___ das Kind auf den Stuhl.|setze|setzen|+0
g|Ich ___ den Mantel an die Tür.|hänge|hängen|+0
e|Der Mantel hängt an die Tür.|die|der|+0
g|Das Bild hängt ___ der Wand.|an|—|+1
g|Die Tasse steht ___ dem Tisch.|auf|—|+1
g|Ich warte ___ der Tür.|an|—|+1
g|Wir sitzen ___ Fenster.|am|—|+1
e|Der Kalender hängt auf der Wand.|auf|an|+1
e|Ich lege den Teller an den Tisch.|an|auf|+1
g|Ich gehe heute ___ Arzt.|zum|zu|+2
g|Wir gehen heute Abend ___ Kino.|ins|in|+2
g|Sie fährt ___ Bahnhof.|zum|zu|+2
g|Ich gehe ___ Küche.|in die|—|+2
e|Ich gehe ins Arzt.|ins|zum|+2
e|Wir gehen zum Wohnzimmer.|zum|ins|+2
g|Ich komme ___ Montag.|am|an|+3
g|Wir sehen uns in ___ Woche.|einer|eine|+3
g|Ich war vor ___ Jahr in Paris.|einem|ein|+3
g|Er kommt in zwei ___ zurück.|Tagen|Tage|+3
e|In eine Stunde beginnt der Film.|eine|einer|+3
e|Vor ein Monat habe ich ihn gesehen.|ein|einem|+3
g|Wann kommst du in ___ Stadt an?|der|die|+4
g|Wir bleiben noch eine Woche in ___ Wohnung.|der|die|+4
g|Wir sind gestern in ___ Hauptstadt angekommen.|der|die|+4
e|Ich komme um 10 Uhr in die Schule an.|die|der|+4
e|Er bleibt heute ins Bett.|ins|im|+4
o|Wir|kommen morgen in Wien an.|+4
g|Die Lampe hängt ___ dem Tisch.|über|—|+5
g|Die Katze schläft ___ dem Bett.|unter|—|+5
g|Das Auto steht ___ dem Haus.|vor/hinter/neben|—|+5
g|Die Bank ist ___ der Post und dem Café.|zwischen|—|+5
e|Ich stelle den Stuhl neben dem Tisch.|dem|den|+5
e|Der Hund liegt hinter das Sofa.|das|dem|+5"""),

"war_hatte": ([
  ("es gab · wurde", "es gab — было, имелось (Präteritum от es gibt); wurde — стал(о): Früher gab es hier ein Kino. Es wurde kalt.", "es gab — було, був (Präteritum від es gibt); wurde — став (стало): Früher gab es hier ein Kino. Es wurde kalt."),
  ("ich war = er war", "⚠ У ich и er / sie / es одна форма: ich war — er war, ich hatte — er hatte; du warst, du hattest.", "⚠ У ich та er / sie / es одна форма: ich war — er war, ich hatte — er hatte; du warst, du hattest."),
  ("durfte · mochte · wollte · sollte", "⚠ Модальные в прошлом — без умлаута: durfte, mochte, konnte, musste; dürfte и möchte — это другие формы.", "⚠ Модальні в минулому — без умлауту: durfte, mochte, konnte, musste; dürfte і möchte — це інші форми.")], """
g|Das Wetter ___ gestern schön.|war|sein|0
g|___ du schon in Berlin?|Warst|sein|0
e|Wir wart im Kino.|wart|waren|0
g|Ihr ___ viel Glück!|hattet|haben|1
e|Wir hatte keine Zeit.|hatte|hatten|1
g|Ich ___ nicht kommen, ich war krank.|konnte|können|2
e|Er kann gestern nicht kommen.|kann|konnte|2
g|Früher ___ es hier ein Kino.|gab|geben|+0
g|Gestern ___ es viel Schnee.|gab|geben|+0
g|Es ___ dunkel.|wurde|werden|+0
g|Er ___ krank und blieb zu Hause.|wurde|werden|+0
e|Es gebte kein Brot mehr.|gebte|gab|+0
e|Es wurdet kalt.|wurdet|wurde|+0
g|Ich ___ gestern in der Stadt.|war|sein|+1
g|Mein Bruder ___ gestern auch in der Stadt.|war|sein|+1
g|Ich ___ keinen Hunger.|hatte|haben|+1
g|Du ___ müde.|warst|sein|+1
e|Ich ware gestern zu Hause.|ware|war|+1
e|Er hattet Kopfschmerzen.|hattet|hatte|+1
g|Als Kind ___ ich keine Süßigkeiten essen.|durfte|dürfen|+2
g|Ich ___ früher keinen Fisch.|mochte|mögen|+2
g|Wir ___ ins Kino gehen, aber es regnete.|wollten|wollen|+2
g|Du ___ doch anrufen!|solltest|sollen|+2
e|Als Kind dürfte ich nicht lange fernsehen.|dürfte|durfte|+2
e|Früher möchte ich keine Tomaten.|möchte|mochte|+2"""),

"komparativ": ([
  ("klar · froh · laut — ohne Umlaut", "⚠ Умлаут только у части коротких: alt, jung, groß, kurz, lang, warm, kalt, stark, arm; без умлаута: klar, froh, laut, schlank, voll.", "⚠ Умлаут лише в частини коротких: alt, jung, groß, kurz, lang, warm, kalt, stark, arm; без умлауту: klar, froh, laut, schlank, voll."),
  ("am ältesten · am kürzesten", "⚠ -esten после -t, -d, -s, -ß, -z, -sch: am ältesten, am kürzesten, am heißesten; но am größten.", "⚠ -esten після -t, -d, -s, -ß, -z, -sch: am ältesten, am kürzesten, am heißesten; але am größten."),
  ("hoch → höher · nah → am nächsten", "⚠ hoch → höher, am höchsten (c пропадает); nah → näher, am nächsten (появляется c).", "⚠ hoch → höher, am höchsten (c зникає); nah → näher, am nächsten (з'являється c)."),
  ("teuer → teurer · dunkel → dunkler", "⚠ На -er / -el e выпадает: teuer → teurer, dunkel → dunkler.", "⚠ На -er / -el e випадає: teuer → teurer, dunkel → dunkler."),
  ("ein größeres Haus · der schnellste Zug", "Перед существительным сравнительная и превосходная получают ещё окончание: ein größeres Haus, der schnellste Zug.", "Перед іменником вищий і найвищий ступені отримують ще закінчення: ein größeres Haus, der schnellste Zug."),
  ("immer besser · viel besser", "immer + сравн. — всё (лучше, дороже): immer besser; viel / noch + сравн. — намного / ещё: viel schneller.", "immer + вищий ступінь — дедалі (краще, дорожче): immer besser; viel / noch + вищий ступінь — набагато / ще: viel schneller.")], """
g|Mein Auto ist kleiner ___ dein Auto.|als|—|0
g|Dieses Buch ist ___ als das andere.|interessanter|interessant|0
g|Wer läuft am ___?|schnellsten|schnell|1
g|Im Sommer sind die Tage ___.|länger|lang|2
e|Meine Schwester ist junger als ich.|junger|jünger|2
g|Ich trinke ___ Kaffee als Tee.|mehr|viel|3
e|Ich spiele gerner Tennis.|gerner|lieber|3
g|Er ist nicht so alt ___ du.|wie|—|4
e|Mein Zimmer ist so groß als deins.|als|wie|4
g|Heute ist es ___ als gestern.|lauter|laut|+0
g|Jetzt ist alles ___.|klarer|klar|+0
g|Mein Sohn ist ___ als meine Tochter.|jünger|jung|+0
g|Im Januar ist es ___ als im März.|kälter|kalt|+0
e|Heute bin ich fröher als gestern.|fröher|froher|+0
e|Er ist stärker und größer, aber nicht schlänker.|schlänker|schlanker|+0
g|Paul ist am ___.|ältesten|alt|+1
g|Dieser Weg ist am ___.|kürzesten|kurz|+1
g|Im August ist es am ___.|heißesten|heiß|+1
g|Berlin ist am ___.|größten|groß|+1
e|Mein Opa ist am ältsten.|ältsten|ältesten|+1
e|Dieser Turm ist am größesten.|größesten|größten|+1
g|Der Berg ist ___ als der Turm.|höher|hoch|+2
g|Der Bahnhof ist ___ als der Flughafen.|näher|nah|+2
g|Die ___ Haltestelle ist dort.|nächste|nah|+2
g|Die Zugspitze ist am ___.|höchsten|hoch|+2
e|Dieses Haus ist hocher.|hocher|höher|+2
e|Wo ist die nahste Apotheke?|nahste|nächste|+2
g|Das Hotel ist ___ als die Pension.|teurer|teuer|+3
g|Im Winter sind die Abende ___.|dunkler|dunkel|+3
g|Mein Auto war ___ als deins.|teurer|teuer|+3
g|Diese Farbe ist ___.|dunkler|dunkel|+3
e|Die Wohnung ist teuerer als das Haus.|teuerer|teurer|+3
e|Heute ist der Himmel dunkeler.|dunkeler|dunkler|+3
g|Wir brauchen eine größer___ Wohnung.|e|—|+4
g|Ich möchte ein billiger___ Zimmer.|es|—|+4
g|Das ist der schnellst___ Zug.|e|—|+4
g|Hast du einen besser___ Vorschlag?|en|—|+4
e|Wir suchen ein größer Haus.|größer|größeres|+4
e|Er ist der älteste Kind.|der|das|+4
g|Die Preise werden immer ___.|höher|hoch|+5
g|Dein Deutsch wird immer ___.|besser|gut|+5
g|Der Zug ist ___ schneller als der Bus.|viel|—|+5
g|Heute ist es ___ kälter als gestern.|noch|—|+5
e|Es wird immer kalter.|kalter|kälter|+5
o|Mein Deutsch|wird immer besser.|+5
g|Der Juli ist der ___ Monat.|wärmste|warm|1"""),

"adj_ein": ([
  ("mein neuer · kein gutes", "После kein, mein, dein, sein … — те же окончания, что после ein: mein neuer Job, kein gutes Wetter.", "Після kein, mein, dein, sein … — ті самі закінчення, що після ein: mein neuer Job, kein gutes Wetter."),
  ("gute Freunde ↔ meine guten Freunde", "Мн. ч. без артикля — -e (gute Freunde); после meine, keine, deine — -en (meine guten Freunde).", "Множина без артикля — -e (gute Freunde); після meine, keine, deine — -en (meine guten Freunde)."),
  ("ein dunkles · ein teures · ein hoher", "⚠ dunkel, teuer теряют e: ein dunkles Zimmer, ein teures Auto; hoch → hoh-: ein hoher Berg.", "⚠ dunkel, teuer втрачають e: ein dunkles Zimmer, ein teures Auto; hoch → hoh-: ein hoher Berg."),
  ("lila · rosa · super · Berliner", "⚠ Не склоняются: lila, rosa, super, prima, а также -er от городов: ein lila Kleid, der Berliner Bahnhof.", "⚠ Не відмінюються: lila, rosa, super, prima, а також -er від міст: ein lila Kleid, der Berliner Bahnhof."),
  ("ein kleines, altes Haus", "Несколько прилагательных подряд — одинаковые окончания: ein kleines, altes Haus; in einem kleinen, alten Haus.", "Кілька прикметників поспіль — однакові закінчення: ein kleines, altes Haus; in einem kleinen, alten Haus."),
  ("eines guten Freundes", "Genitiv: eines guten Freundes, einer guten Freundin, meines neuen Lehrers — всегда -en.", "Genitiv: eines guten Freundes, einer guten Freundin, meines neuen Lehrers — завжди -en.")], """
g|Da kommt ein nett___ Mann.|er|—|0
e|Das ist ein schöne Garten.|schöne|schöner|0
g|Sie hat ein süß___ Baby.|es|—|1
e|Ich esse ein großer Brot.|großer|großes|1
g|Ich brauche eine groß___ Tasche.|e|—|2
e|Sie hat eine neuen Wohnung.|neuen|neue|2
g|Ich habe einen klein___ Hund.|en|—|3
e|Er sucht einen billiger Computer.|billiger|billigen|3
g|Ich wohne mit einem nett___ Mann zusammen.|en|—|4
e|Ich habe keine gute Noten.|gute|guten|4
g|Das ist mein neu___ Job.|er|—|+0
g|Heute ist kein gut___ Wetter.|es|—|+0
g|Wo ist dein neu___ Handy?|es|—|+0
g|Ich mag deine neu___ Brille.|e|—|+0
e|Mein alte Freund kommt heute.|alte|alter|+0
e|Das ist kein guten Film.|guten|guter|+0
g|Ich habe gut___ Freunde.|e|—|+1
g|Ich habe keine gut___ Freunde hier.|en|—|+1
g|Hier gibt es billig___ Wohnungen.|e|—|+1
g|Meine klein___ Kinder schlafen schon.|en|—|+1
e|Sie hat schönen Augen.|schönen|schöne|+1
e|Das sind meine beste Freunde.|beste|besten|+1
g|Das ist ein ___ Zimmer.|dunkles|dunkel|+2
g|Er fährt ein ___ Auto.|teures|teuer|+2
g|Das ist ein ___ Berg.|hoher|hoch|+2
g|Sie trägt eine ___ Jacke.|dunkle|dunkel|+2
e|Das ist ein hocher Turm.|hocher|hoher|+2
e|Wir wohnen in einer teueren Stadt.|teueren|teuren|+2
g|Sie trägt ein ___ Kleid.|lila|lila|+3
g|Wir besuchen den ___ Dom.|Kölner|Köln|+3
g|Das ist eine ___ Idee!|super|super|+3
g|Ich kaufe eine ___ Bluse.|rosa|rosa|+3
e|Er hat ein lilanes Hemd.|lilanes|lila|+3
e|Das ist der Wienere Kaffee.|Wienere|Wiener|+3
g|Wir wohnen in einem klein___, alt___ Haus.|en … en|—|+4
g|Das ist ein schön___, groß___ Garten.|er … er|—|+4
g|Ich kaufe eine warm___, weich___ Jacke.|e … e|—|+4
g|Er hat einen neu___, schnell___ Computer.|en … en|—|+4
e|Sie wohnt in einer großen, helle Wohnung.|helle|hellen|+4
e|Das ist ein kleines, altem Auto.|altem|altes|+4
g|Das ist das Auto eines gut___ Freundes.|en|—|+5
g|Die Wohnung einer jung___ Frau ist frei.|en|—|+5
g|Der Name meines neu___ Lehrers ist Kunz.|en|—|+5
g|Das ist das Haus meiner alt___ Tante.|en|—|+5
e|Das ist das Fahrrad eines gutes Freundes.|gutes|guten|+5
e|Das Zimmer meiner kleine Tochter ist rosa.|kleine|kleinen|+5
g|Das ist eine gut___ Idee.|e|—|2"""),

"konnektoren": ([
  ("denn ↔ weil", "⚠ Одно значение — разный порядок: …, denn ich bin müde (порядок обычный) / …, weil ich müde bin (глагол в конце).", "⚠ Одне значення — різний порядок: …, denn ich bin müde (звичайний порядок) / …, weil ich müde bin (дієслово в кінці)."),
  ("sonst · also", "sonst — иначе; also — значит, итак; на 1-м месте, глагол сразу после: Beeil dich, sonst kommst du zu spät.", "sonst — інакше; also — отже, тож; на 1-му місці, дієслово одразу після: Beeil dich, sonst kommst du zu spät."),
  ("außerdem · danach", "außerdem — кроме того; danach / dann — после этого; тоже на 1-м месте: Danach gehen wir spazieren.", "außerdem — крім того; danach / dann — після цього; теж на 1-му місці: Danach gehen wir spazieren."),
  ("Ich stehe auf und dusche.", "После und, aber, oder одно и то же подлежащее можно не повторять: Ich stehe auf und dusche.", "Після und, aber, oder той самий підмет можна не повторювати: Ich stehe auf und dusche."),
  ("deshalb ↔ trotzdem", "⚠ deshalb — поэтому (так и ожидали); trotzdem — всё равно (вопреки): Es regnet, deshalb bleiben wir / trotzdem gehen wir.", "⚠ deshalb — тому (як і очікували); trotzdem — все одно (всупереч): Es regnet, deshalb bleiben wir / trotzdem gehen wir.")], """
g|Möchtest du Tee ___ Kaffee?|oder|—|0
g|Das Essen ist gut, ___ teuer.|aber|—|0
o|Der Bus kommt nicht,|deshalb nehmen wir ein Taxi.|1
g|Er geht zur Arbeit, ___ er krank ist.|obwohl|—|2
o|Ich trinke Kaffee,|weil ich müde bin.|2
g|Ich trinke keinen Kaffee, ___ Tee.|sondern|—|3
e|Sie ist nicht meine Schwester, aber meine Cousine.|aber|sondern|3
g|Ich gehe nach Hause, ___ ich bin müde.|denn|—|+0
g|Ich gehe nach Hause, ___ ich müde bin.|weil|—|+0
g|Er lernt Deutsch, ___ er will in Wien arbeiten.|denn|—|+0
g|Er lernt Deutsch, ___ er in Wien arbeiten will.|weil|—|+0
e|Ich bleibe zu Hause, denn ich krank bin.|denn|weil|+0
e|Wir essen jetzt, weil wir haben Hunger.|weil|denn|+0
g|Beeil dich, ___ kommst du zu spät!|sonst|—|+1
g|Es ist erst 10 Uhr, ___ haben wir noch Zeit.|also|—|+1
g|Nimm einen Schirm, ___ wirst du nass.|sonst|—|+1
g|Du hast Fieber, ___ bleibst du heute im Bett.|also|—|+1
e|Zieh eine Jacke an, also wird dir kalt.|also|sonst|+1
o|Iss etwas,|sonst hast du später Hunger.|+1
g|Die Wohnung ist schön. ___ ist sie billig.|Außerdem|—|+2
g|Wir essen zuerst. ___ gehen wir spazieren.|Danach/Dann|—|+2
g|Er spricht Englisch. ___ lernt er Deutsch.|Außerdem|—|+2
g|Ich kaufe Brot, ___ gehe ich zur Post.|danach/dann|—|+2
o|Zuerst dusche ich,|danach frühstücke ich.|+2
o|Das Hotel ist zentral.|Außerdem ist es nicht teuer.|+2
g|Ich stehe um 7 auf ___ frühstücke.|und|—|+3
g|Er kocht ___ räumt danach auf.|und|—|+3
g|Wir kaufen ein ___ kochen zusammen.|und|—|+3
o|Ich|stehe auf und dusche.|+3
o|Er|kommt nach Hause und kocht.|+3
o|Wir|gehen ins Kino oder bleiben zu Hause.|+3|bleiben zu Hause oder gehen ins Kino.
g|Es regnet, ___ bleiben wir zu Hause.|deshalb|—|+4
g|Es regnet, ___ gehen wir spazieren.|trotzdem|—|+4
g|Ich habe Hunger, ___ esse ich ein Brot.|deshalb|—|+4
g|Ich habe keinen Hunger, ___ esse ich ein Stück Kuchen.|trotzdem|—|+4
e|Das Wetter ist schlecht, deshalb machen wir ein Picknick.|deshalb|trotzdem|+4
e|Er ist sehr müde, trotzdem geht er früh ins Bett.|trotzdem|deshalb|+4
g|Wir gehen spazieren, ___ es regnet.|obwohl|—|2"""),
})


# ───────────────────────── B1 ─────────────────────────
PLUS_DE.update({
"adj_der": ([
  ("dieser · jeder · welcher · alle", "После dieser, jeder, welcher, alle, beide — окончания как после der: dieser neue Film, alle guten Freunde.", "Після dieser, jeder, welcher, alle, beide — закінчення як після der: dieser neue Film, alle guten Freunde."),
  ("drei kleine Kinder · viele gute", "После чисел и viele, einige, mehrere, wenige — как без артикля: drei kleine Kinder, viele gute Ideen.", "Після чисел і viele, einige, mehrere, wenige — як без артикля: drei kleine Kinder, viele gute Ideen."),
  ("trotz schlechten Wetters", "⚠ Genitiv без артикля (m, n): прилагательное -en, существительное -(e)s: trotz schlechten Wetters, wegen starken Regens; f — -er: trotz großer Hitze.", "⚠ Genitiv без артикля (m, n): прикметник -en, іменник -(e)s: trotz schlechten Wetters, wegen starken Regens; f — -er: trotz großer Hitze."),
  ("der Deutsche · ein Deutscher", "Прилагательное как существительное склоняется как прилагательное: der Deutsche — ein Deutscher, die Bekannten — mein Bekannter.", "Прикметник як іменник відмінюється як прикметник: der Deutsche — ein Deutscher, die Bekannten — mein Bekannter."),
  ("etwas Neues · alles Gute", "После etwas, nichts, viel, wenig — с большой буквы и -es: etwas Neues, nichts Gutes; после alles — -e: alles Gute.", "Після etwas, nichts, viel, wenig — з великої літери й -es: etwas Neues, nichts Gutes; після alles — -e: alles Gute."),
  ("das reparierte Auto · ein lachendes Kind", "Причастие перед существительным — как прилагательное: das reparierte Auto, ein lachendes Kind, einen gebrauchten Wagen.", "Дієприкметник перед іменником — як прикметник: das reparierte Auto, ein lachendes Kind, einen gebrauchten Wagen.")], """
g|Die neu___ Lehrerin heißt Frau Kunz.|e|—|0
g|Kennst du das neu___ Café?|e|—|1
g|Ich spreche mit der nett___ Verkäuferin.|en|—|2
e|Mit dem neue Auto fahren wir nach Italien.|neue|neuen|2
g|Ich esse gern frisch___ Obst.|es|—|3
g|Dieser alt___ Mann ist mein Opa.|e|—|+0
g|Jedes klein___ Kind kennt das.|e|—|+0
g|Welchen neu___ Film hast du gesehen?|en|—|+0
g|Alle neu___ Kollegen sind nett.|en|—|+0
e|Alle neue Mitarbeiter bekommen ein Handy.|neue|neuen|+0
e|Mit diesem kaputte Fahrrad fahre ich nicht.|kaputte|kaputten|+0
g|Ich habe drei klein___ Kinder.|e|—|+1
g|Es gibt viele gut___ Restaurants hier.|e|—|+1
g|Einige neu___ Kollegen kommen aus Polen.|e|—|+1
g|Mit zwei gut___ Freunden fahre ich weg.|en|—|+1
e|Ich habe viele neuen Ideen.|neuen|neue|+1
e|Wir haben zwei großen Hunde.|großen|große|+1
g|Trotz schlecht___ Wetters gehen wir spazieren.|en|—|+2
g|Wegen stark___ Regens fällt das Spiel aus.|en|—|+2
g|Wegen dicht___ Nebels gibt es Verspätungen.|en|—|+2
g|Trotz groß___ Hitze arbeiten sie weiter.|er|—|+2
e|Trotz schlechtes Wetters fahren wir los.|schlechtes|schlechten|+2
e|Wegen starkem Regens bleiben wir zu Hause.|starkem|starken|+2
g|Mein Nachbar ist ein Deutsch___.|er|—|+3
g|Der Deutsch___ dort ist mein Kollege.|e|—|+3
g|Ich treffe heute einen Bekannt___.|en|—|+3
g|Alle Erwachsen___ müssen bezahlen.|en|—|+3
e|Er ist ein Deutsche.|Deutsche|Deutscher|+3
e|Die Kranke liegen im Bett.|Kranke|Kranken|+3
g|Gibt es etwas ___?|Neues|neu|+4
g|Ich wünsche dir alles ___!|Gute|gut|+4
g|Heute gibt es nichts ___ im Fernsehen.|Interessantes|interessant|+4
g|Im Urlaub habe ich viel ___ gesehen.|Schönes|schön|+4
e|Ich möchte etwas neues lernen.|neues|Neues|+4
e|Das ist nichts Besonderen.|Besonderen|Besonderes|+4
g|Das repariert___ Auto steht vor dem Haus.|e|—|+5
g|Ein lachend___ Kind ist schön.|es|—|+5
g|Ich esse gern gekocht___ Eier.|e|—|+5
g|Wo ist der bestellt___ Kuchen?|e|—|+5
e|Ich kaufe einen gebrauchte Wagen.|gebrauchte|gebrauchten|+5
e|Das ist eine spannend Geschichte.|spannend|spannende|+5
g|Siehst du den groß___ Mann dort?|en|—|1"""),

"wenn_als": ([
  ("falls", "falls — «если вдруг» (может и не случиться): Falls es regnet, bleiben wir zu Hause. Вместо falls можно wenn.", "falls — «якщо раптом» (може й не статися): Falls es regnet, bleiben wir zu Hause. Замість falls можна wenn."),
  ("wenn: Bedingung · Zeit", "⚠ wenn значит и «если», и «когда» (в настоящем и будущем): Wenn ich in Wien bin, besuche ich dich.", "⚠ wenn означає і «якщо», і «коли» (у теперішньому й майбутньому): Wenn ich in Wien bin, besuche ich dich."),
  ("sobald · solange · während · bis", "sobald — как только, solange — пока (всё это время), während — в то время как, bis — пока не / до тех пор.", "sobald — щойно, solange — поки (увесь цей час), während — тоді як, bis — поки не / доти.")], """
g|___ ich gestern nach Hause kam, war niemand da.|Als|—|0
e|Jedes Mal, als ich ihn besuchte, kochte er.|als|wenn|1
g|Ich sage dir Bescheid, ___ ich fertig bin.|wenn|—|2
g|Weißt du, ___ der Zug kommt?|wann|—|3
g|___ du Fragen hast, ruf mich an.|Falls/Wenn|—|+0
g|Nimm einen Schirm mit, ___ es regnet.|falls/wenn|—|+0
g|___ der Zug Verspätung hat, nehme ich ein Taxi.|Falls/Wenn|—|+0
o|Falls ich keine Zeit habe,|schreibe ich dir.|+0
e|Ich weiß nicht, falls er kommt.|falls|ob|+0
e|Falls ich klein war, wohnten wir in Lwiw.|Falls|Als|+0
g|___ ich morgen frei habe, gehe ich schwimmen.|Wenn|—|+1
g|___ du willst, helfe ich dir.|Wenn|—|+1
g|Ich rufe an, ___ ich angekommen bin.|wenn|—|+1
o|Wenn das Wetter gut ist,|machen wir ein Picknick.|+1
e|Als du willst, können wir gehen.|Als|Wenn|+1
e|Wann ich Zeit habe, lese ich.|Wann|Wenn|+1
g|___ ich zu Hause bin, rufe ich dich an.|Sobald|—|+2
g|___ du Fieber hast, bleibst du im Bett.|Solange|—|+2
g|___ ich koche, deckt er den Tisch.|Während|—|+2
g|Wir warten, ___ der Regen aufhört.|bis|—|+2
e|Ich warte hier, während du zurückkommst.|während|bis|+2
e|Sobald ich arbeite, höre ich immer Musik.|Sobald|Während|+2
g|Immer ___ ich Oma besuchte, backte sie Kuchen.|wenn|—|1
g|Jedes Mal, ___ er kam, brachte er Blumen mit.|wenn|—|1"""),

"indirekt": ([
  ("wer kommt · was passiert ist", "Если W-слово — подлежащее, после него сразу всё остальное, глагол — в конце: Ich weiß nicht, wer kommt; was passiert ist.", "Якщо W-слово — підмет, після нього одразу все інше, дієслово — в кінці: Ich weiß nicht, wer kommt; was passiert ist."),
  ("…, ob er kommen kann", "В конце сначала инфинитив или Partizip, последним — модальный или haben / sein: ob er kommen kann, wo er gewesen ist.", "У кінці спершу інфінітив або Partizip, останнім — модальне або haben / sein: ob er kommen kann, wo er gewesen ist."),
  ("Ich frage mich, … · Es ist unklar, …", "Косвенный вопрос бывает и после других слов: Ich frage mich, … Es ist unklar, … Ich habe vergessen, …", "Непряме питання буває й після інших слів: Ich frage mich, … Es ist unklar, … Ich habe vergessen, …"),
  ("mit wem · wofür", "С предлогом: о людях — предлог + wem / wen, о вещах — wo(r)- + предлог: Ich weiß nicht, mit wem er spricht / wofür er das braucht.", "З прийменником: про людей — прийменник + wem / wen, про речі — wo(r)- + прийменник: Ich weiß nicht, mit wem er spricht / wofür er das braucht.")], """
g|Ich weiß nicht, wie er ___.|heißt|heißen|0
o|Weißt du,|wo Anna wohnt?|0
g|Er fragt, ___ wir Hunger haben.|ob|—|1
o|Wissen Sie,|wann die Bank öffnet?|2
g|Weißt du, wann der Film ___?|anfängt|anfangen|3
g|Weißt du, ___ heute kommt?|wer|—|+0
g|Ich weiß nicht, ___ passiert ist.|was|—|+0
g|Kannst du mir sagen, wer das ___?|ist|sein|+0
g|Ich frage mich, ___ das gemacht hat.|wer|—|+0
o|Niemand weiß,|wer das Fenster geöffnet hat.|+0
o|Er erzählt,|was im Urlaub passiert ist.|+0
g|Ich weiß nicht, ob ich morgen kommen ___.|kann|können|+1
g|Weißt du, wo er gestern gewesen ___?|ist|sein|+1
g|Sie fragt, wann wir angekommen ___.|sind|sein|+1
g|Er fragt, ob er hier rauchen ___.|darf|dürfen|+1
o|Ich weiß nicht,|wann ich ihn anrufen soll.|+1
o|Weißt du,|ob er schon gegessen hat?|+1
g|Ich frage ___, ob das richtig ist.|mich|—|+2
g|Es ist noch nicht klar, ___ das Konzert stattfindet.|ob|—|+2
g|Ich habe vergessen, ___ der Kurs beginnt.|wann|—|+2
o|Es ist unklar,|wer das bezahlt.|+2
o|Ich habe vergessen,|wie der Mann heißt.|+2
e|Ich frage mich, dass er das weiß.|dass|ob|+2
g|Ich weiß nicht, mit ___ sie tanzt.|wem|—|+3
g|Weißt du, ___ er das Geld braucht?|wofür|—|+3
g|Sag mir, auf ___ du wartest.|wen|—|+3
g|Ich weiß nicht, ___ er sich interessiert.|wofür|—|+3
e|Ich weiß nicht, mit wer er spricht.|wer|wem|+3
e|Er fragt, für wem das Geschenk ist.|wem|wen|+3
g|Könnten Sie mir sagen, wo ich das Ticket ___?|kaufe/kaufen kann|kaufen|2
g|Weißt du, wann du morgen ___?|aufstehst|aufstehen|3"""),

"relativ": ([
  ("alles, was · das Beste, was", "⚠ После alles, nichts, etwas, vieles и das + превосходная — was: Das ist alles, was ich weiß. Das Beste, was …", "⚠ Після alles, nichts, etwas, vieles і das + найвищий ступінь — was: Das ist alles, was ich weiß. Das Beste, was …"),
  ("die Stadt, wo …", "Для места можно wo вместо in dem / in der: die Stadt, wo ich wohne = die Stadt, in der ich wohne.", "Для місця можна wo замість in dem / in der: die Stadt, wo ich wohne = die Stadt, in der ich wohne."),
  ("Wer …, (der) …", "«Кто …, тот …»: Wer Hunger hat, (der) kann essen. Если падежи разные, второе слово обязательно: Wem das nicht gefällt, der kann gehen.", "«Хто …, той …»: Wer Hunger hat, (der) kann essen. Якщо відмінки різні, друге слово обов'язкове: Wem das nicht gefällt, der kann gehen."),
  ("…, was · …, worüber", "Если относится ко всему предложению — was или wo(r)- + предлог: Er kommt nicht, was ich schade finde. Sie hat gewonnen, worüber ich mich freue.", "Якщо стосується всього речення — was або wo(r)- + прийменник: Er kommt nicht, was ich schade finde. Sie hat gewonnen, worüber ich mich freue."),
  ("…gesehen, der hier wohnt", "⚠ Придаточное часто стоит после второй части сказуемого: Ich habe den Mann gesehen, der hier wohnt.", "⚠ Підрядне часто стоїть після другої частини присудка: Ich habe den Mann gesehen, der hier wohnt."),
  ("der Mann, dem ich helfe", "⚠ Два вопроса: род и число — от слова перед запятой; падеж — от глагола в придаточном (helfen → Dat.): die Kollegin, der ich helfe.", "⚠ Два питання: рід і число — від слова перед комою; відмінок — від дієслова в підрядному (helfen → Dat.): die Kollegin, der ich helfe.")], """
g|Der Zug, ___ jetzt kommt, fährt nach Wien.|der|—|0
g|Das Auto, ___ ich gekauft habe, ist rot.|das|—|1
e|Die Frau, der ich gesehen habe, ist Ärztin.|der|die|1
g|Das sind die Freunde, ___ ich vertraue.|denen|—|2
g|Die Frau, ___ Sohn in meiner Klasse ist, ist Ärztin.|deren|—|4
g|Das ist alles, ___ ich weiß.|was|—|+0
g|Es gibt nichts, ___ ich nicht esse.|was|—|+0
g|Das ist das Beste, ___ ich je gegessen habe.|was|—|+0
g|Gibt es etwas, ___ ich für dich tun kann?|was|—|+0
e|Alles, das du sagst, ist richtig.|das|was|+0
e|Nichts, das er sagt, ist wahr.|das|was|+0
g|Das ist die Stadt, ___ ich geboren bin.|wo/in der|—|+1
g|Das Restaurant, ___ wir gegessen haben, war teuer.|wo/in dem|—|+1
g|Ich kenne ein Café, ___ man gut frühstücken kann.|wo/in dem|—|+1
o|Das ist das Haus,|wo ich als Kind gewohnt habe.|+1
e|Das ist das Hotel, was wir geschlafen haben.|was|wo|+1
e|Wien ist die Stadt, wohin ich lebe.|wohin|wo|+1
g|___ Hunger hat, kann essen.|Wer|—|+2
g|Wer viel lernt, ___ weiß viel.|der|—|+2
g|___ nicht arbeitet, soll auch nicht essen.|Wer|—|+2
o|Wer Fragen hat,|kann mich anrufen.|+2
e|Der zu spät kommt, muss draußen warten.|Der|Wer|+2
e|Wen das nicht gefällt, der kann gehen.|Wen|Wem|+2
g|Er hat angerufen, ___ mich sehr freut.|was|—|+3
g|Sie hat den Job bekommen, ___ sie sich sehr freut.|worüber|—|+3
g|Er hilft mir immer, ___ ich ihm dankbar bin.|wofür|—|+3
o|Er war krank,|was ich nicht wusste.|+3
e|Er kommt nicht, das ich schade finde.|das|was|+3
e|Sie hat die Prüfung bestanden, darüber ich mich freue.|darüber|worüber|+3
g|Ich habe den Schlüssel verloren, ___ du mir gegeben hast.|den|—|+4
g|Wir haben ein Hotel gebucht, ___ direkt am Meer liegt.|das|—|+4
o|Ich habe|den Film gesehen, den du empfohlen hast.|+4
o|Wir haben|eine Wohnung gefunden, die nicht teuer ist.|+4
o|Er hat|mir ein Buch geschenkt, das ich schon kenne.|+4
o|Kannst|du mir die Frau zeigen, die hier arbeitet?|+4
g|Die Kollegin, ___ ich oft helfe, ist neu.|der|—|+5
g|Der Kollege, ___ mir oft hilft, ist nett.|der|—|+5
g|Die Kinder, ___ wir das Buch schenken, freuen sich.|denen|—|+5
g|Das Mädchen, ___ du kennst, heißt Lina.|das|—|+5
e|Der Lehrer, der ich danke, ist sehr gut.|der|dem|+5
e|Die Frau, die das Auto gehört, ist nicht hier.|die|der|+5
g|Wo ist das Buch, ___ auf dem Tisch lag?|das|—|0
g|Das ist der Mann, ___ ich das Geld gegeben habe.|dem|—|2
g|Das ist die Firma, für ___ ich arbeite.|die|—|3
g|Das ist der Kollege, ___ Frau Ärztin ist.|dessen|—|4
e|Das sind die Nachbarn, dessen Kinder so laut sind.|dessen|deren|4"""),

"passiv": ([
  ("Hier wird getanzt.", "Пассив без подлежащего: Hier wird nicht geraucht. Es wird getanzt (es — только на 1-м месте).", "Пасив без підмета: Hier wird nicht geraucht. Es wird getanzt (es — лише на 1-му місці)."),
  ("Mir wurde geholfen.", "⚠ Dativ в пассиве остаётся Dativ: Man hilft mir → Mir wird geholfen (не «Ich werde geholfen»).", "⚠ Dativ у пасиві лишається Dativ: Man hilft mir → Mir wird geholfen (не «Ich werde geholfen»)."),
  ("von ↔ durch", "von — кто сделал (человек, организация); durch — через что: средство или причина: Das Haus wurde durch einen Sturm beschädigt.", "von — хто зробив (людина, організація); durch — через що: засіб або причина: Das Haus wurde durch einen Sturm beschädigt."),
  ("man", "Вместо пассива часто man: Man spricht hier Deutsch = Hier wird Deutsch gesprochen.", "Замість пасиву часто man: Man spricht hier Deutsch = Hier wird Deutsch gesprochen."),
  ("…, dass es gebaut wird", "В придаточном werden — в самом конце: …, dass das Haus gebaut wird; …, weil er eingeladen wurde.", "У підрядному werden — у самому кінці: …, dass das Haus gebaut wird; …, weil er eingeladen wurde.")], """
g|Der Brief ___ morgen geschickt.|wird|werden|0
g|Das Fenster ___ gestern repariert.|wurde|werden|1
e|Das Bild wurde von die Künstlerin gemalt.|die|der|2
e|Die Häuser wird renoviert.|wird|werden|3
g|Hier ___ nicht geraucht.|wird|werden|+0
g|Am Sonntag wird nicht ___.|gearbeitet|arbeiten|+0
g|___ wird viel gelacht.|Es|—|+0
g|Bei uns ___ viel gesungen.|wird|werden|+0
o|In der Küche|wird gekocht.|+0
e|Hier werden nicht geparkt.|werden|wird|+0
g|___ wurde schnell geholfen.|Mir|ich|+1
g|Dem Kind wird ein Buch ___.|geschenkt|schenken|+1
g|___ wurde gesagt, dass der Kurs ausfällt.|Uns|wir|+1
e|Ich wurde von meinem Nachbarn geholfen.|Ich|Mir|+1
e|Er wurde zum Geburtstag gratuliert.|Er|Ihm|+1
o|Den Gästen|wird Kaffee angeboten.|+1
g|Das Haus wurde ___ einen Sturm beschädigt.|durch|—|+2
g|Der Brief wurde ___ meiner Chefin geschrieben.|von|—|+2
g|Die Nachricht wurde ___ das Radio bekannt.|durch|—|+2
g|Der Dieb wurde ___ der Polizei gefasst.|von|—|+2
e|Die Straße wurde von ein Erdbeben zerstört.|von|durch|+2
e|Das Lied wurde durch Anna gesungen.|durch|von|+2
g|Hier spricht ___ Deutsch.|man|—|+3
g|Man ___ das Haus im Jahr 1900.|baute|bauen|+3
g|In Österreich ___ man Deutsch.|spricht|sprechen|+3
o|Hier|spricht man Englisch.|+3
o|Das Wort|schreibt man mit h.|+3
o|Wie|sagt man das auf Deutsch?|+3
g|Ich weiß, dass das Paket morgen geliefert ___.|wird|werden|+4
g|Der Zug hat Verspätung, weil die Strecke repariert ___.|wird|werden|+4
g|Er ist froh, weil er eingeladen ___.|wurde|werden|+4
g|Weißt du, wann die Post geöffnet ___?|wird|werden|+4
o|Ich habe gehört,|dass die Schule renoviert wird.|+4
o|Wir wissen nicht,|wann das Ergebnis veröffentlicht wird.|+4
g|Die Fotos ___ letztes Jahr gemacht.|wurden|werden|1"""),

"praeteritum": ([
  ("arbeitete · wartete", "⚠ Основа на -t, -d, -chn, -ffn — -ete: arbeitete, wartete, redete, öffnete, rechnete.", "⚠ Основа на -t, -d, -chn, -ffn — -ete: arbeitete, wartete, redete, öffnete, rechnete."),
  ("kannte · rannte · brannte", "⚠ Смешанные на -nnen: kennen → kannte, nennen → nannte, rennen → rannte, brennen → brannte.", "⚠ Змішані на -nnen: kennen → kannte, nennen → nannte, rennen → rannte, brennen → brannte."),
  ("fand · blieb · flog · schlief · sprach", "Сильные глаголы — группами: finden — fand, trinken — trank; bleiben — blieb, schreiben — schrieb; fliegen — flog; schlafen — schlief; sprechen — sprach.", "Сильні дієслова — групами: finden — fand, trinken — trank; bleiben — blieb, schreiben — schrieb; fliegen — flog; schlafen — schlief; sprechen — sprach."),
  ("du gingst · ihr gingt", "Окончания: ich ging, du gingst, er ging, wir gingen, ihr gingt, sie gingen (у ich и er — без окончания).", "Закінчення: ich ging, du gingst, er ging, wir gingen, ihr gingt, sie gingen (у ich і er — без закінчення)."),
  ("stand … auf · kam … an", "Отделяемые в Präteritum — приставка в конце: Er stand um 6 Uhr auf. Der Zug kam pünktlich an.", "Відокремлювані в Präteritum — префікс у кінці: Er stand um 6 Uhr auf. Der Zug kam pünktlich an.")], """
g|Wir ___ die ganze Nacht.|tanzten|tanzen|0
g|Er ___ einen Kaffee.|trank|trinken|1
e|Ich bringte dir ein Geschenk.|bringte|brachte|2
g|Ich ___ gestern einen langen Brief.|schrieb|schreiben|3
g|Er ___ lange bei Siemens.|arbeitete|arbeiten|+0
g|Wir ___ eine Stunde auf den Bus.|warteten|warten|+0
g|Sie ___ das Fenster.|öffnete|öffnen|+0
g|Es ___ den ganzen Tag.|regnete|regnen|+0
e|Ich wartte auf dich.|wartte|wartete|+0
e|Er arbeitte viel.|arbeitte|arbeitete|+0
g|Ich ___ ihn schon lange.|kannte|kennen|+1
g|Er ___ schnell zum Bus.|rannte|rennen|+1
g|Im Kamin ___ ein Feuer.|brannte|brennen|+1
g|Sie ___ ihren Sohn Max.|nannten|nennen|+1
e|Wir kennten uns aus der Schule.|kennten|kannten|+1
e|Das Haus brennte die ganze Nacht.|brennte|brannte|+1
g|Ich ___ meinen Schlüssel nicht.|fand|finden|+2
g|Wir ___ zwei Wochen in Spanien.|blieben|bleiben|+2
g|Das Flugzeug ___ nach Rom.|flog|fliegen|+2
g|Das Baby ___ die ganze Nacht.|schlief|schlafen|+2
g|Er ___ sehr leise.|sprach|sprechen|+2
e|Sie schreibte ihm eine Karte.|schreibte|schrieb|+2
g|Wann ___ du nach Hause?|gingst|gehen|+3
g|Ihr ___ zu spät.|kamt|kommen|+3
g|Du ___ immer so schön.|sangst|singen|+3
g|Wir ___ den Bus.|nahmen|nehmen|+3
e|Du kamest zu spät.|kamest|kamst|+3
e|Ihr gingen nach Hause.|gingen|gingt|+3
g|Er ___ um 6 Uhr ___.|stand … auf|aufstehen|+4
g|Der Zug ___ pünktlich ___.|kam … an|ankommen|+4
g|Sie ___ mich gestern ___.|rief … an|anrufen|+4
g|Wir ___ im Supermarkt ___.|kauften … ein|einkaufen|+4
o|Am Morgen|stand er früh auf.|+4
o|Der Film|fing um acht Uhr an.|+4
g|Wir ___ gestern lange. (spielen)|spielten|spielen|0
e|Ich kamte spät nach Hause.|kamte|kam|3"""),

"konj2": ([
  ("käme · ginge · wüsste · gäbe", "⚠ Некоторые сильные формы живут и в речи: käme, ginge, wüsste, gäbe, bräuchte, ließe, bliebe: Ich wüsste gern …", "⚠ Деякі сильні форми живуть і в мові: käme, ginge, wüsste, gäbe, bräuchte, ließe, bliebe: Ich wüsste gern …"),
  ("Wenn ich doch …! · Ich wünschte, …", "Нереальное желание: Wenn ich doch mehr Zeit hätte! Ich wünschte, ich wäre am Meer.", "Нереальне бажання: Wenn ich doch mehr Zeit hätte! Ich wünschte, ich wäre am Meer."),
  ("als ob + Konj. II", "«Как будто»: Er tut, als ob er krank wäre = als wäre er krank (без ob — глагол сразу после als).", "«Ніби»: Er tut, als ob er krank wäre = als wäre er krank (без ob — дієслово одразу після als)."),
  ("Hätte ich Zeit, …", "Условие без wenn — глагол на первом месте: Hätte ich Zeit, würde ich kommen.", "Умова без wenn — дієслово на першому місці: Hätte ich Zeit, würde ich kommen."),
  ("wäre · hätte · könnte, nicht würde", "⚠ С sein, haben и модальными würde обычно не берут: wäre, hätte, könnte, müsste (не «würde sein»).", "⚠ Із sein, haben і модальними würde зазвичай не беруть: wäre, hätte, könnte, müsste (не «würde sein»).")], """
g|Ich ___ dir gern helfen.|würde|werden|0
g|Wenn ich du ___, würde ich das nicht machen.|wäre|sein|3
e|Ich habe gern einen Kaffee, bitte.|habe|hätte|1
e|Du solltst mehr schlafen.|solltst|solltest|2
g|Ich ___ gern, wie spät es ist.|wüsste|wissen|+0
g|Wenn es kein Internet ___, was würdest du machen?|gäbe|geben|+0
g|Ohne dich ___ es mir schlecht.|ginge|gehen|+0
g|Ich ___ mehr Zeit.|bräuchte|brauchen|+0
e|Wenn ich das wisste, würde ich es dir sagen.|wisste|wüsste|+0
e|Wenn er käm, wäre ich froh.|käm|käme|+0
g|Wenn ich doch nur mehr Zeit ___!|hätte|haben|+1
g|Ich wünschte, ich ___ am Meer.|wäre|sein|+1
g|Wenn es doch nur nicht so kalt ___!|wäre|sein|+1
g|Ich wünschte, du ___ hier.|wärst|sein|+1
e|Wenn ich doch reich bin!|bin|wäre|+1
e|Ich wünschte, ich habe ein Auto.|habe|hätte|+1
g|Er tut, als ob er nichts ___.|wüsste|wissen|+2
g|Sie sieht aus, als ob sie müde ___.|wäre|sein|+2
g|Du sprichst, als ___ du Deutscher wärst.|ob|—|+2
g|Er tut so, als ___ er der Chef.|wäre|sein|+2
e|Es sieht aus, als ob es gleich regnen würdet.|würdet|würde|+2
o|Er sieht aus,|als ob er nicht geschlafen hätte.|+2
g|___ ich Zeit, würde ich kommen.|Hätte|haben|+3
g|___ das Wetter besser, könnten wir grillen.|Wäre|sein|+3
g|Hätte ich Geld, ___ ich ein Haus kaufen.|würde|werden|+3
g|___ er mehr gelernt, hätte er die Prüfung bestanden.|Hätte|haben|+3
o|Wäre ich reich,|würde ich viel reisen.|+3
o|Hätten wir ein Auto,|könnten wir ans Meer fahren.|+3
g|Das ___ schön!|wäre|sein|+4
g|___ Sie kurz Zeit für mich?|Hätten|haben|+4
g|Wir ___ das schaffen.|könnten|können|+4
g|Ich ___ jetzt eigentlich gehen.|müsste|müssen|+4
g|Es ___ besser, wenn du früher kommen würdest.|wäre|sein|+4
g|Er ___ gern mehr Freizeit.|hätte|haben|+4
g|Was ___ du an meiner Stelle machen?|würdest|werden|0
e|Ich würde gern mit dir tanzen gehe.|gehe|gehen|0"""),

"zu_inf": ([
  ("gehen · lassen · sehen · hören + Inf.", "⚠ Без zu и после gehen, lassen, sehen, hören, bleiben, lernen: Ich gehe schwimmen. Ich lasse das Auto reparieren.", "⚠ Без zu і після gehen, lassen, sehen, hören, bleiben, lernen: Ich gehe schwimmen. Ich lasse das Auto reparieren."),
  ("ohne … zu · statt … zu", "ohne … zu — не делая; statt … zu — вместо того чтобы: Er geht, ohne Tschüss zu sagen.", "ohne … zu — не роблячи; statt … zu — замість того щоб: Er geht, ohne Tschüss zu sagen."),
  ("um … zu ↔ damit", "⚠ um … zu — подлежащее то же; damit — подлежащее другое: Ich spare, um zu reisen / damit meine Tochter studieren kann.", "⚠ um … zu — підмет той самий; damit — підмет інший: Ich spare, um zu reisen / damit meine Tochter studieren kann."),
  ("gesehen zu haben", "Действие раньше: Partizip + zu haben / zu sein: Ich bin froh, dich gesehen zu haben; …, pünktlich angekommen zu sein.", "Дія раніше: Partizip + zu haben / zu sein: Ich bin froh, dich gesehen zu haben; …, pünktlich angekommen zu sein."),
  ("hat … zu tun · ist … zu machen", "haben + zu — должен (Ich habe viel zu tun); sein + zu — нужно / можно (Das ist leicht zu verstehen).", "haben + zu — мусить (Ich habe viel zu tun); sein + zu — треба / можна (Das ist leicht zu verstehen)."),
  ("brauchst nicht zu kommen", "⚠ brauchen + nicht / nur + zu = не нужно / нужно только: Du brauchst nicht zu kommen. Sie brauchen nur zu unterschreiben.", "⚠ brauchen + nicht / nur + zu = не треба / треба лише: Du brauchst nicht zu kommen. Sie brauchen nur zu unterschreiben.")], """
g|Ich hoffe, dich bald ___.|zu sehen|sehen|0
g|Es ist schwer, früh ___.|aufzustehen|aufstehen|1
e|Ich möchte zu schlafen.|zu|—|2
g|Ich lerne Deutsch, ___ in Wien zu arbeiten.|um|—|3
g|Ich gehe heute ___.|schwimmen|schwimmen|+0
g|Ich lasse mein Auto ___.|reparieren|reparieren|+0
g|Ich höre ihn ___.|singen|singen|+0
g|Wir bleiben noch ein bisschen ___.|sitzen|sitzen|+0
e|Ich gehe heute zu einkaufen.|zu|—|+0
e|Ich sehe die Kinder zu spielen.|zu|—|+0
g|Er geht, ___ Tschüss zu sagen.|ohne|—|+1
g|___ zu lernen, spielt er Computer.|Statt/Anstatt|—|+1
g|Sie nimmt das Taxi, statt mit dem Bus ___.|zu fahren|fahren|+1
g|Er unterschreibt, ohne den Vertrag ___.|zu lesen|lesen|+1
o|Sie ging,|ohne ein Wort zu sagen.|+1
e|Statt arbeiten, schläft er.|arbeiten|zu arbeiten|+1
g|Ich spare Geld, ___ ein Auto zu kaufen.|um|—|+2
g|Ich spare Geld, ___ meine Tochter studieren kann.|damit|—|+2
g|Er spricht laut, ___ alle ihn hören.|damit|—|+2
g|Wir fahren früh los, ___ pünktlich zu sein.|um|—|+2
e|Ich gebe dir Geld, um du ein Ticket kaufst.|um|damit|+2
e|Er lernt viel, damit die Prüfung zu bestehen.|damit|um|+2
g|Ich bin froh, dich ___ zu haben.|gesehen|sehen|+3
g|Er behauptet, nichts gewusst zu ___.|haben|haben|+3
g|Sie freut sich, in Wien gewesen zu ___.|sein|sein|+3
g|Ich bin froh, pünktlich angekommen zu ___.|sein|sein|+3
e|Ich erinnere mich, ihn schon gesehen zu sein.|sein|haben|+3
e|Er ist stolz, die Prüfung bestanden zu sein.|sein|haben|+3
g|Ich habe heute viel ___ tun.|zu|—|+4
g|Das ist leicht zu ___.|verstehen|verstehen|+4
g|Die Rechnung ist bis Freitag zu ___.|bezahlen|bezahlen|+4
g|Du ___ nichts zu befürchten.|hast|haben|+4
e|Der Text ist schwer verstehen.|verstehen|zu verstehen|+4
o|Ich|habe noch viel zu lernen.|+4
g|Du brauchst nicht ___ kommen.|zu|—|+5
g|Sie brauchen nur hier ___.|zu unterschreiben|unterschreiben|+5
g|Wir ___ heute nicht zu arbeiten.|brauchen|brauchen|+5
g|Du brauchst keine Angst ___.|zu haben|haben|+5
e|Du brauchst nicht kommen.|kommen|zu kommen|+5
e|Ihr müsst nicht zu warten.|zu|—|+5
g|Wir müssen jetzt ___.|gehen|gehen|2"""),

"genitiv": ([
  ("des Mannes ↔ des Lehrers", "⚠ -es — у односложных и на -s, -ß, -z, -sch (des Mannes, des Hauses); -s — у многосложных (des Lehrers, des Computers).", "⚠ -es — в односкладових і на -s, -ß, -z, -sch (des Mannes, des Hauses); -s — у багатоскладових (des Lehrers, des Computers)."),
  ("des Kollegen · des Namens", "⚠ n-Deklination — -en без -s: des Kollegen, des Herrn, des Studenten; но der Name → des Namens.", "⚠ n-Deklination — -en без -s: des Kollegen, des Herrn, des Studenten; але der Name → des Namens."),
  ("Max' · Hans'", "⚠ Имена на -s, -ß, -x, -z — только апостроф: Hans' Auto, Max' Schwester; остальные — -s без апострофа: Annas.", "⚠ Імена на -s, -ß, -x, -z — лише апостроф: Hans' Auto, Max' Schwester; решта — -s без апострофа: Annas."),
  ("von meinem Bruder", "В разговоре вместо Genitiv часто von + Dativ: das Auto von meinem Bruder; и во мн. ч. без артикля: die Preise von Wohnungen.", "У розмові замість Genitiv часто von + Dativ: das Auto von meinem Bruder; і в множині без артикля: die Preise von Wohnungen."),
  ("innerhalb · außerhalb · aufgrund · statt · anhand", "Тоже с Genitiv: innerhalb, außerhalb, aufgrund, statt, anhand: innerhalb eines Monats (laut — с Gen. или Dat.).", "Теж із Genitiv: innerhalb, außerhalb, aufgrund, statt, anhand: innerhalb eines Monats (laut — з Gen. або Dat.).")], """
g|Der Name des ___ ist Max.|Hundes/Hunds|Hund|0
g|Die Wohnung ___ Eltern ist groß.|meiner|mein|1
g|___ des schlechten Wetters fahren wir los.|Trotz|—|2
g|Das ist ___ Fahrrad.|Peters|Peter|3
g|Das Auto des ___ ist neu.|Mannes|Mann|+0
g|Das Dach des ___ ist rot.|Hauses|Haus|+0
g|Das Buch des ___ ist interessant.|Lehrers|Lehrer|+0
g|Der Preis des ___ ist hoch.|Computers|Computer|+0
e|Die Farbe des Hauss gefällt mir.|Hauss|Hauses|+0
e|Das ist das Zimmer des Lehreres.|Lehreres|Lehrers|+0
g|Das ist das Büro des ___.|Kollegen|Kollege|+1
g|Die Tasche des ___ ist weg.|Studenten|Student|+1
g|Das ist der Hut des alten ___.|Herrn|Herr|+1
g|Die Bedeutung des ___ ist unklar.|Namens|Name|+1
e|Das ist das Auto des Nachbars.|Nachbars|Nachbarn|+1
e|Das ist der Hund des Polizists.|Polizists|Polizisten|+1
g|Das ist ___ Schwester.|Max'|Max|+2
g|___ Auto ist kaputt.|Hans'|Hans|+2
g|___ Freundin heißt Lena.|Moritz'|Moritz|+2
g|___ Mann ist Arzt.|Annas|Anna|+2
e|Das ist Max's Zimmer.|Max's|Max'|+2
e|Hanss Hund ist süß.|Hanss|Hans'|+2
g|Das ist das Auto ___ meinem Bruder.|von|—|+3
g|Das ist die Wohnung von ___ Eltern.|meinen|mein|+3
g|Die Preise ___ Wohnungen steigen.|von|—|+3
o|Das ist|das Handy von meiner Schwester.|+3
e|Das ist die Tasche von meine Mutter.|meine|meiner|+3
e|Das ist der Hund von meinen Nachbar.|Nachbar|Nachbarn|+3
g|___ eines Monats müssen Sie bezahlen.|Innerhalb|—|+4
g|Wir wohnen ___ der Stadt.|außerhalb|—|+4
g|___ des Fotos hat die Polizei ihn erkannt.|Anhand|—|+4
g|___ eines Fehlers wurde das System gestoppt.|Aufgrund|—|+4
g|___ eines Kaffees trinke ich Tee.|Statt|—|+4
e|Außerhalb die Stadt ist es ruhig.|die|der|+4
e|Das ist Marias's Auto.|Marias's|Marias|3"""),

"verb_praep": ([
  ("auf + Akk. · von + Dat. · vor + Dat.", "Падеж учим вместе с предлогом: warten auf + Akk., sich erinnern an + Akk., träumen von + Dat., Angst haben vor + Dat., teilnehmen an + Dat.", "Відмінок учимо разом із прийменником: warten auf + Akk., sich erinnern an + Akk., träumen von + Dat., Angst haben vor + Dat., teilnehmen an + Dat."),
  ("sich freuen auf ↔ über", "⚠ sich freuen auf — на то, что будет; sich freuen über — тому, что уже есть: Ich freue mich auf den Urlaub / über das Geschenk.", "⚠ sich freuen auf — на те, що буде; sich freuen über — з того, що вже є: Ich freue mich auf den Urlaub / über das Geschenk."),
  ("darauf, dass … · daran, … zu", "da(r)- часто указывает вперёд — на придаточное или инфинитив: Ich freue mich darauf, dich zu sehen. Denk daran, dass …", "da(r)- часто вказує вперед — на підрядне або інфінітив: Ich freue mich darauf, dich zu sehen. Denk daran, dass …"),
  ("denken an · sich interessieren für · bitten um", "⚠ Предлог не как в родном языке: denken an (думать о), sich interessieren für (интересоваться чем), bitten um (просить), fragen nach (спрашивать о), sich kümmern um, teilnehmen an.", "⚠ Прийменник не як у рідній мові: denken an (думати про), sich interessieren für (цікавитися чим), bitten um (просити), fragen nach (питати про), sich kümmern um, teilnehmen an.")], """
g|Ich denke oft ___ dich.|an|—|0
g|___ denkst du? — An den Urlaub.|Woran|—|1
g|Freust du dich auf das Fest? — Ja, ich freue mich ___.|darauf|—|2
g|___ denkst du? — An meine Mutter.|An wen|—|3
g|Ich träume von ___ Reise nach Japan.|der|die|+0
g|Hast du Angst vor ___ Prüfung?|der|die|+0
g|Ich erinnere mich gern an ___ Sommer.|den|der|+0
g|Er nimmt an ___ Konferenz teil.|der|die|+0
e|Ich warte auf dem Bus.|dem|den|+0
e|Sie hat Angst vor den Hund.|den|dem|+0
g|Nächste Woche fahren wir weg. Ich freue mich ___ die Reise.|auf|—|+1
g|Danke für das Geschenk! Ich freue mich sehr ___.|darüber|—|+1
g|Sie freut sich ___ ihr neues Auto. Sie hat es gestern gekauft.|über|—|+1
g|Die Kinder freuen sich ___ Weihnachten. Bald ist es so weit!|auf|—|+1
e|Ich freue mich auf deinen Brief. Er kam gestern.|auf|über|+1
e|Morgen kommt Oma. Wir freuen uns über ihren Besuch.|über|auf|+1
g|Ich freue mich ___, dich zu sehen.|darauf|—|+2
g|Denk ___, die Tür abzuschließen!|daran|—|+2
g|Wir warten ___, dass der Regen aufhört.|darauf|—|+2
g|Er hat Angst ___, allein zu sein.|davor|—|+2
o|Ich erinnere dich daran,|dass wir morgen einen Termin haben.|+2
e|Ich freue mich daran, dass du gekommen bist.|daran|darüber|+2
g|Ich interessiere mich ___ Kunst.|für|—|+3
g|Darf ich Sie ___ Hilfe bitten?|um|—|+3
g|Er fragt ___ dem Weg.|nach|—|+3
g|Wer kümmert sich ___ die Kinder?|um|—|+3
e|Ich denke oft über dich.|über|an|+3
e|Er nimmt im Kurs teil.|im|am|+3
g|___ wartest du? — Auf den Bus.|Worauf|—|1
g|Hast du an das Geschenk gedacht? — Ja, ich habe ___ gedacht.|daran|—|2
g|Mit ___ sprichst du? — Mit meinem Chef.|wem|—|3"""),

"futur": ([
  ("werden: Vollverb · Futur · Passiv", "⚠ Три werden: + существительное / прилагательное — стать (Er wird Arzt); + инфинитив — будущее (Er wird kommen); + Partizip II — пассив (Er wird gefragt).", "⚠ Три werden: + іменник / прикметник — стати (Er wird Arzt); + інфінітив — майбутнє (Er wird kommen); + Partizip II — пасив (Er wird gefragt)."),
  ("wird … gemacht haben", "Futur II — к моменту в будущем будет сделано: Bis Montag werde ich das Buch gelesen haben; с sein-глаголами — sein: wird angekommen sein.", "Futur II — до моменту в майбутньому буде зроблено: Bis Montag werde ich das Buch gelesen haben; із sein-дієсловами — sein: wird angekommen sein."),
  ("wird … vergessen haben", "Futur II — и догадка о прошлом: Er wird den Termin vergessen haben (наверное, забыл).", "Futur II — і здогадка про минуле: Er wird den Termin vergessen haben (мабуть, забув)."),
  ("wird kommen müssen", "С модальным: werden … + инфинитив + модальный: Er wird länger arbeiten müssen.", "З модальним: werden … + інфінітив + модальне: Er wird länger arbeiten müssen."),
  ("…, dass er kommen wird", "В придаточном werden — в самом конце: Ich glaube, dass es morgen regnen wird.", "У підрядному werden — у самому кінці: Ich glaube, dass es morgen regnen wird.")], """
g|Wir ___ dich nie vergessen.|werden|werden|2
g|Er ___ morgen sicher kommen.|wird|werden|0
e|Morgen werde ich ins Kino gehe.|gehe|gehen|0
g|Im Herbst ___ es früh dunkel.|wird|werden|+0
g|Das Haus ___ gerade renoviert.|wird|werden|+0
g|Er wird dich morgen ___.|anrufen|anrufen|+0
g|Er wird oft ___.|gefragt|fragen|+0
e|Er wird morgen gearbeitet.|gearbeitet|arbeiten|+0
e|Ich wurde Lehrerin, wenn ich groß bin.|wurde|werde|+0
g|Bis Freitag werde ich den Bericht geschrieben ___.|haben|haben|+1
g|Bis morgen wird er ___ sein.|angekommen|ankommen|+1
g|In zwei Jahren ___ ich das Studium beendet haben.|werde|werden|+1
o|Bis Sonntag|werde ich alles erledigt haben.|+1
e|Bis 10 Uhr werde ich fertig gegessen sein.|sein|haben|+1
e|Bis Juni wird sie nach Berlin gezogen haben.|haben|sein|+1
g|Er ist nicht da. Er wird den Termin vergessen ___.|haben|haben|+2
g|Sie ist müde. Sie wird schlecht geschlafen ___.|haben|haben|+2
g|Der Zug ist weg. Er wird schon abgefahren ___.|sein|sein|+2
g|Wo ist Tom? — Er ___ wohl nach Hause gegangen sein.|wird|werden|+2
o|Die Straße ist nass,|es wird geregnet haben.|+2
e|Er wird das Fenster offen gelassen sein.|sein|haben|+2
g|Du wirst länger warten ___.|müssen|müssen|+3
g|Wir werden das bald machen ___.|können|können|+3
g|Er ___ morgen früh aufstehen müssen.|wird|werden|+3
o|Ich|werde morgen arbeiten müssen.|+3
e|Sie wird nicht kommen könnt.|könnt|können|+3
e|Ihr werdet mehr lernen muss.|muss|müssen|+3
g|Ich glaube, dass es morgen regnen ___.|wird|werden|+4
g|Ich hoffe, dass du mich nicht vergessen ___.|wirst|werden|+4
g|Sie sagt, dass sie pünktlich sein ___.|wird|werden|+4
g|Weißt du, ob es morgen schneien ___?|wird|werden|+4
o|Ich bin sicher,|dass er die Prüfung bestehen wird.|+4
o|Wir wissen nicht,|wann der Zug ankommen wird.|+4
g|Nächste Woche ___ ich nach Hause.|fliege|fliegen|1
g|Am Samstag ___ wir unsere Freunde.|besuchen|besuchen|1
o|Morgen|rufe ich dich an.|1
g|Er antwortet nicht. Er ___ wohl beschäftigt sein.|wird|werden|3
e|Das Licht ist aus. Sie werde wohl schlafen.|werde|werden|3"""),
})


# ───────────────────────── B2 ─────────────────────────
PLUS_DE.update({
"plusquam": ([
  ("nachdem + Perfekt → Präsens", "Пара времён с nachdem: Perfekt → в главном Präsens (Nachdem ich gegessen habe, gehe ich); Plusquamperfekt → Präteritum (Nachdem ich gegessen hatte, ging ich).", "Пара часів із nachdem: Perfekt → у головному Präsens (Nachdem ich gegessen habe, gehe ich); Plusquamperfekt → Präteritum (Nachdem ich gegessen hatte, ging ich)."),
  ("bevor ≠ nachdem", "⚠ В придаточном с bevor время не сдвигаем: Bevor er ging, rief er an. Bevor ich schlafe, lese ich.", "⚠ У підрядному з bevor час не зсуваємо: Bevor er ging, rief er an. Bevor ich schlafe, lese ich."),
  ("hatte … arbeiten müssen", "С модальным: hatte + инфинитив + модальный в инфинитиве: Er hatte lange warten müssen.", "З модальним: hatte + інфінітив + модальне в інфінітиві: Er hatte lange warten müssen."),
  ("war gebaut worden", "Plusquamperfekt пассива: war + Partizip II + worden: Das Haus war schon 1900 gebaut worden.", "Plusquamperfekt пасиву: war + Partizip II + worden: Das Haus war schon 1900 gebaut worden."),
  ("sobald · kaum dass", "sobald / kaum dass + Plusquamperfekt — «как только / едва»: Sobald er angekommen war, rief er an.", "sobald / kaum dass + Plusquamperfekt — «щойно / ледве»: Sobald er angekommen war, rief er an.")], """
g|Er ___ das Buch schon gelesen.|hatte|haben|0
g|Als wir ankamen, ___ die Gäste schon gegangen.|waren|sein|1
g|Als ich nach Hause kam, ___ meine Frau schon gekocht.|hatte|haben|3
e|Als ich ankam, ist der Zug schon abgefahren.|ist|war|3
g|Nachdem ich gegessen ___, putze ich mir die Zähne.|habe|haben|+0
g|Nachdem er nach Hause gekommen ___, kocht er immer.|ist|sein|+0
g|Nachdem wir den Film gesehen haben, ___ wir darüber.|sprechen|sprechen|+0
e|Nachdem ich gefrühstückt hatte, gehe ich zur Arbeit.|hatte|habe|+0
e|Nachdem sie angekommen ist, rief sie an.|ist|war|+0
o|Nachdem ich die Hausaufgaben gemacht habe,|sehe ich fern.|+0
g|Bevor er ging, ___ er mich ___.|rief … an|anrufen|+1
g|Bevor wir losfuhren, ___ wir noch einen Kaffee.|tranken|trinken|+1
g|Bevor ich schlafen gehe, ___ ich noch ein bisschen.|lese|lesen|+1
g|Ich rief ihn an, bevor ich ___.|losfuhr|losfahren|+1
o|Bevor ich ins Bett gehe,|putze ich mir die Zähne.|+1
o|Bevor wir abfuhren,|tankten wir das Auto voll.|+1
g|Er hatte lange warten ___.|müssen|müssen|+2
g|Ich ___ nicht kommen können, weil ich krank war.|hatte|haben|+2
g|Sie hatte das nicht machen ___.|wollen|wollen|+2
e|Wir hatten früh aufstehen gemusst.|gemusst|müssen|+2
o|Er|hatte die Arbeit nicht beenden können.|+2
o|Ich|hatte ihn schon lange sehen wollen.|+2
g|Das Haus ___ schon 1900 gebaut worden.|war|sein|+3
g|Als ich kam, war die Tür schon geöffnet ___.|worden|werden|+3
g|Die Briefe waren schon verschickt ___.|worden|werden|+3
e|Das Auto war schon repariert geworden.|geworden|worden|+3
e|Die Gäste hatten schon begrüßt worden.|hatten|waren|+3
o|Der Dieb|war schon verhaftet worden.|+3
g|___ er angekommen war, rief er mich an.|Sobald/Kaum dass|—|+4
g|Kaum ___ sie zu Hause war, klingelte das Telefon.|dass|—|+4
g|Sobald wir gegessen ___, gingen wir los.|hatten|haben|+4
g|Sobald der Regen aufgehört ___, gingen wir raus.|hatte|haben|+4
e|Sobald er die Nachricht gelesen hat, rief er an.|hat|hatte|+4
o|Sobald die Gäste gegangen waren,|räumten wir auf.|+4
g|Als die Polizei kam, ___ der Dieb schon geflohen.|war|sein|3"""),

"passiv2": ([
  ("hat gemacht werden müssen", "Perfekt пассива с модальным: hat + Partizip II + werden + модальный: Das Haus hat renoviert werden müssen.", "Perfekt пасиву з модальним: hat + Partizip II + werden + модальне: Das Haus hat renoviert werden müssen."),
  ("…, dass es gemacht werden muss", "⚠ В придаточном модальный — последним (…, dass es gemacht werden muss); hätte — перед всей группой (…, dass es hätte gemacht werden müssen).", "⚠ У підрядному модальне — останнім (…, dass es gemacht werden muss); hätte — перед усією групою (…, dass es hätte gemacht werden müssen)."),
  ("war geschlossen", "Zustandspassiv в прошлом: war + Partizip II — состояние, а не действие: Die Tür war geschlossen.", "Zustandspassiv у минулому: war + Partizip II — стан, а не дія: Die Tür war geschlossen."),
  ("würde gebaut · wäre gebaut worden", "Konjunktiv II пассива: würde + Partizip II (сейчас), wäre + Partizip II + worden (прошлое).", "Konjunktiv II пасиву: würde + Partizip II (зараз), wäre + Partizip II + worden (минуле)."),
  ("ist zu machen · lässt sich machen · -bar", "Замены пассива: ist zu + инфинитив, lässt sich + инфинитив, прилагательное на -bar: Das ist zu schaffen = lässt sich schaffen = ist schaffbar.", "Замінники пасиву: ist zu + інфінітив, lässt sich + інфінітив, прикметник на -bar: Das ist zu schaffen = lässt sich schaffen = ist schaffbar."),
  ("worden ↔ geworden", "⚠ geworden — «стал» (Er ist Arzt geworden); worden — только в пассиве (Er ist gefragt worden).", "⚠ geworden — «став» (Er ist Arzt geworden); worden — лише в пасиві (Er ist gefragt worden).")], """
g|Der Termin muss verschoben ___.|werden|werden|0
g|Das Problem ist schon gelöst ___.|worden|werden|1
g|Die Fenster ___ jetzt sauber geputzt.|sind|sein|2
g|Das Paket konnte nicht zugestellt ___.|werden|werden|3
e|Die Arbeit musste schnell gemacht worden.|worden|werden|3
g|Das Auto hat repariert werden ___.|müssen|müssen|+0
g|Die Wohnung ___ gestrichen werden müssen.|hat|haben|+0
g|Das hat nicht geändert ___ können.|werden|werden|+0
e|Der Termin hat verschoben werden gemusst.|gemusst|müssen|+0
e|Das Formular ist ausgefüllt werden müssen.|ist|hat|+0
o|Der Flug|hat abgesagt werden müssen.|+0
g|Ich weiß, dass das Formular heute ausgefüllt werden ___.|muss|müssen|+1
g|Er sagt, dass das Haus renoviert werden ___.|soll|sollen|+1
g|Es ist klar, dass die Regeln geändert werden ___.|müssen|müssen|+1
o|Ich glaube,|dass das Problem schnell gelöst werden kann.|+1
o|Er sagt,|dass der Brief morgen geschickt werden muss.|+1
o|Es ist schade,|dass das nicht hätte verhindert werden können.|+1
g|Gestern ___ das Museum geschlossen.|war|sein|+2
g|Als ich kam, ___ alle Fenster geöffnet.|waren|sein|+2
g|Das Essen war schon ___.|gekocht|kochen|+2
g|Die Straße ___ letzte Woche wegen Bauarbeiten gesperrt.|war|sein|+2
e|Die Tür wurde schon den ganzen Tag geschlossen.|wurde|war|+2
o|Als wir ankamen,|war das Hotel schon ausgebucht.|+2
g|Wenn das Haus renoviert ___, wäre es schöner.|würde|werden|+3
g|Das Problem ___ längst gelöst worden, wenn wir Geld gehabt hätten.|wäre|sein|+3
g|Ohne Hilfe wäre er nicht gerettet ___.|worden|werden|+3
g|Es wäre gut, wenn mehr gebaut ___.|würde|werden|+3
e|Das Haus würde schon letztes Jahr gebaut worden.|würde|wäre|+3
e|Ohne den Arzt wäre sie nicht gerettet geworden.|geworden|worden|+3
g|Die Aufgabe ist leicht ___ lösen.|zu|—|+4
g|Das Fenster lässt ___ nicht öffnen.|sich|—|+4
g|Das Wasser ist ___.|trinkbar|trinken|+4
g|Das Problem lässt sich leicht ___.|lösen|lösen|+4
e|Die Rechnung ist sofort bezahlen.|bezahlen|zu bezahlen|+4
e|Das lässt sich nicht zu ändern.|zu|—|+4
g|Er ist letztes Jahr Vater ___.|geworden|werden|+5
g|Das Haus ist 1990 gebaut ___.|worden|werden|+5
g|Es ist plötzlich kalt ___.|geworden|werden|+5
g|Wir sind nicht gefragt ___.|worden|werden|+5
e|Sie ist Ärztin worden.|worden|geworden|+5
e|Der Fehler ist schnell gefunden geworden.|geworden|worden|+5
g|Die Bank ___ heute geschlossen.|ist|sein|2
g|Der Fehler konnte schnell gefunden ___.|werden|werden|3"""),

"konj2_verg": ([
  ("hätte … können · müssen · sollen", "hätte … können — была возможность; hätte … müssen — было нужно; hätte … sollen — упрёк или совет задним числом.", "hätte … können — була можливість; hätte … müssen — було треба; hätte … sollen — докір або порада заднім числом."),
  ("…, dass er hätte kommen müssen", "⚠ В придаточном hätte стоит ПЕРЕД двумя инфинитивами: …, dass er hätte kommen müssen.", "⚠ У підрядному hätte стоїть ПЕРЕД двома інфінітивами: …, dass er hätte kommen müssen."),
  ("Wenn … gestern …, wäre ich jetzt …", "Смешанное время: условие в прошлом, результат сейчас: Wenn ich gestern früher geschlafen hätte, wäre ich jetzt nicht müde.", "Змішаний час: умова в минулому, результат зараз: Wenn ich gestern früher geschlafen hätte, wäre ich jetzt nicht müde."),
  ("Ich wäre fast gefallen.", "fast / beinahe + Konjunktiv II прошлого — «чуть не»: Ich wäre fast gefallen. Er hätte beinahe den Zug verpasst.", "fast / beinahe + Konjunktiv II минулого — «мало не»: Ich wäre fast gefallen. Er hätte beinahe den Zug verpasst."),
  ("Hätte ich das gewusst, …", "Без wenn — hätte / wäre на первом месте: Hätte ich das gewusst, wäre ich gekommen.", "Без wenn — hätte / wäre на першому місці: Hätte ich das gewusst, wäre ich gekommen."),
  ("als hätte er nichts gehört", "«Как будто это было»: als ob + hätte / wäre + Partizip II или als hätte er …: Er tut, als hätte er nichts gehört.", "«Ніби це було»: als ob + hätte / wäre + Partizip II або als hätte er …: Er tut, als hätte er nichts gehört.")], """
g|Wenn ich früher aufgestanden ___, hätte ich den Bus erreicht.|wäre|sein|3
g|Ich hätte dir gern ___.|geholfen|helfen|0
g|Er ___ fast gestorben.|wäre|sein|1
g|Ihr hättet früher kommen ___.|müssen/sollen|müssen|2
g|Du ___ mich fragen können!|hättest|haben|+0
g|Wir hätten den früheren Zug nehmen ___. Jetzt sind wir zu spät.|sollen/müssen|sollen|+0
g|Er hätte das Problem lösen ___, aber er wollte nicht.|können|können|+0
g|Das hätte ich wissen ___!|müssen|müssen|+0
e|Du hättest mir helfen gekonnt.|gekonnt|können|+0
e|Sie hätte zum Arzt gehen gemusst.|gemusst|müssen|+0
g|Ich weiß, dass ich mehr ___ lernen sollen.|hätte|haben|+1
g|Schade, dass wir nicht hätten bleiben ___.|können|können|+1
o|Ich glaube,|dass er hätte anrufen sollen.|+1
o|Es ist schade,|dass du nicht hättest kommen können.|+1
o|Er sagt,|dass er früher hätte losfahren müssen.|+1
g|Wenn ich gestern nicht so viel gegessen ___, ginge es mir jetzt besser.|hätte|haben|+2
g|Wenn du Medizin studiert hättest, ___ du jetzt Ärztin.|wärst|sein|+2
g|Wenn ich das Ticket gekauft hätte, ___ ich jetzt in Paris.|wäre|sein|+2
e|Wenn ich gestern früh geschlafen hätte, wäre ich jetzt nicht müde gewesen.|gewesen|—|+2
e|Wenn er den Job angenommen hätte, hätte er jetzt mehr Geld gehabt.|gehabt|—|+2
o|Wenn ich besser aufgepasst hätte,|wüsste ich jetzt die Antwort.|+2
g|Ich ___ fast gefallen.|wäre|sein|+3
g|Wir hätten beinahe den Flug ___.|verpasst|verpassen|+3
g|Er ___ fast eingeschlafen.|wäre|sein|+3
e|Sie hätte beinahe gestorben.|hätte|wäre|+3
e|Ich hätte fast meinen Geburtstag vergesst.|vergesst|vergessen|+3
o|Das Kind|wäre beinahe ins Wasser gefallen.|+3
g|___ ich das gewusst, hätte ich dich angerufen.|Hätte|haben|+4
g|___ er pünktlich gewesen, hätten wir den Zug erreicht.|Wäre|sein|+4
g|Hättest du gefragt, ___ ich dir geholfen.|hätte|haben|+4
g|Wären wir zu Hause geblieben, ___ das nicht passiert.|wäre|sein|+4
o|Wäre ich früher losgefahren,|wäre ich pünktlich gewesen.|+4
o|Hätten wir mehr Zeit gehabt,|hätten wir das Museum besucht.|+4
g|Er tut, als ob er nichts gehört ___.|hätte|haben|+5
g|Sie sieht aus, als ___ sie die ganze Nacht nicht geschlafen.|hätte|haben|+5
g|Er spricht, als ob er schon überall gewesen ___.|wäre|sein|+5
g|Es sieht aus, als hätte es ___.|geregnet|regnen|+5
e|Sie tut, als ob sie mich nie gesehen wäre.|wäre|hätte|+5
e|Er tut, als ob er schon gegangen hätte.|hätte|wäre|+5
g|Wenn du mitgekommen ___, hätten wir mehr Spaß gehabt.|wärst|sein|1
g|Wir hätten früher losfahren ___.|sollen/müssen|sollen|2"""),

"zweiteilig": ([
  ("sowohl … als auch → Plural", "⚠ Глагол: sowohl … als auch — мн. ч. (Sowohl Anna als auch Tom sind krank); entweder … oder, weder … noch — по ближайшему подлежащему.", "⚠ Дієслово: sowohl … als auch — множина (Sowohl Anna als auch Tom sind krank); entweder … oder, weder … noch — за найближчим підметом."),
  ("Entweder kommst du … · Weder hat er …", "Порядок: после entweder — глагол сразу или обычный порядок (Entweder kommst du / Entweder du kommst); weder … noch в начале — инверсия в обеих частях.", "Порядок: після entweder — дієслово одразу або звичайний порядок (Entweder kommst du / Entweder du kommst); weder … noch на початку — інверсія в обох частинах."),
  ("einerseits … andererseits", "«С одной стороны … с другой» — обе части на 1-м месте, глагол сразу после: Einerseits ist es teuer, andererseits ist es schön.", "«З одного боку … з іншого» — обидві частини на 1-му місці, дієслово одразу після: Einerseits ist es teuer, andererseits ist es schön."),
  ("mal … mal", "«То …, то …»: Mal regnet es, mal scheint die Sonne (книжн.: bald … bald).", "«То …, то …»: Mal regnet es, mal scheint die Sonne (книжн.: bald … bald)."),
  ("Zwar …, aber · … ist zwar …", "zwar — после глагола (Das Hotel ist zwar teuer, aber …) или на 1-м месте с инверсией (Zwar ist das Hotel teuer, aber …).", "zwar — після дієслова (Das Hotel ist zwar teuer, aber …) або на 1-му місці з інверсією (Zwar ist das Hotel teuer, aber …).")], """
g|Ich habe sowohl Zeit ___ Lust.|als auch|—|0
g|Wir fahren entweder mit dem Zug ___ mit dem Auto.|oder|—|2
g|Sie ist nicht nur klug, ___ auch nett.|sondern|—|3
e|Je mehr ich lerne, je besser verstehe ich.|je|desto|4
e|Die Wohnung ist zwar klein, sondern gemütlich.|sondern|aber|5
o|Die Wohnung|ist zwar klein, aber gemütlich.|5
g|Sowohl mein Bruder als auch meine Schwester ___ in Wien.|wohnen|wohnen|+0
g|Weder er noch seine Frau ___ Deutsch.|spricht/sprechen|sprechen|+0
g|Entweder du oder dein Bruder ___ mir helfen.|muss|müssen|+0
g|Sowohl Anna als auch Tom ___ krank.|sind|sein|+0
e|Sowohl der Chef als auch die Kollegen ist zufrieden.|ist|sind|+0
e|Sowohl Paul als auch Lisa kommt heute.|kommt|kommen|+0
g|Weder ___ sie Zeit, noch hat sie Lust.|hat|haben|+1
g|Entweder ___ wir heute, oder wir fahren nie.|fahren|fahren|+1
g|Weder hat er gegessen, noch ___ er getrunken.|hat|haben|+1
o|Entweder|kommst du mit, oder du bleibst hier.|+1|du kommst mit, oder du bleibst hier.
o|Weder|hat er angerufen, noch hat er geschrieben.|+1
o|Ich|habe weder Zeit noch Lust.|+1
g|___ ist die Wohnung groß, andererseits ist sie teuer.|Einerseits|—|+2
g|Einerseits möchte ich reisen, ___ habe ich kein Geld.|andererseits|—|+2
g|Einerseits ___ ich gern in der Stadt, andererseits liebe ich die Natur.|wohne|wohnen|+2
g|Einerseits ist das Auto schnell, andererseits ___ es viel Benzin.|braucht|brauchen|+2
g|Einerseits freue ich mich, ___ bin ich traurig.|andererseits|—|+2
o|Einerseits ist das Leben hier teuer,|andererseits verdient man gut.|+2
g|___ ist er fröhlich, mal ist er traurig.|Mal|—|+3
g|Mal regnet es, ___ scheint die Sonne.|mal|—|+3
g|Mal ___ er Tee, mal Kaffee.|trinkt|trinken|+3
o|Mal arbeitet sie zu Hause,|mal im Büro.|+3
e|Mal kommt er pünktlich, oft kommt er zu spät.|oft|mal|+3
e|Mal ist es warm, dann mal ist es kalt.|dann|—|+3
g|Zwar ___ er viel, aber er verdient wenig.|arbeitet|arbeiten|+4
g|Er hat ___ wenig Zeit, aber er hilft immer.|zwar|—|+4
g|Zwar ___ ich müde, aber ich komme mit.|bin|sein|+4
o|Zwar|ist das Hotel teuer, aber sehr schön.|+4
o|Das Hotel|ist zwar teuer, aber sehr schön.|+4
e|Das ist zwar richtig, sondern nicht ganz.|sondern|aber|+4
g|___ im Sommer als auch im Winter ist es hier schön.|Sowohl|—|0
g|Er hat ___ angerufen noch geschrieben.|weder|—|1
g|Du kannst entweder Tee ___ Kaffee haben.|oder|—|2
e|Sie singt nicht nur, aber tanzt auch.|aber|sondern|3
g|Je länger ich warte, ___ nervöser werde ich.|desto/umso|—|4
g|Der Film war zwar lang, ___ spannend.|aber|—|5"""),

"n_dekl": ([
  ("des Namens · des Gedankens", "⚠ der Name, Gedanke, Buchstabe, Glaube, Wille, Friede: Akk. и Dat. — -n, Gen. — -ns: den Namen, des Namens.", "⚠ der Name, Gedanke, Buchstabe, Glaube, Wille, Friede: Akk. і Dat. — -n, Gen. — -ns: den Namen, des Namens."),
  ("das Herz → des Herzens", "⚠ das Herz: des Herzens, dem Herzen, но Akk. das Herz; мн. ч. die Herzen.", "⚠ das Herz: des Herzens, dem Herzen, але Akk. das Herz; множина die Herzen."),
  ("Herrn ↔ Herren", "⚠ Herr: в ед. ч. -n (den Herrn, Herrn Weber), во мн. ч. -en (die Herren): Sehr geehrte Damen und Herren.", "⚠ Herr: в однині -n (den Herrn, Herrn Weber), у множині -en (die Herren): Sehr geehrte Damen und Herren."),
  ("der Franzose · ein Deutscher", "Национальности на -e — n-Deklination: den Franzosen, dem Polen, mit einem Griechen; ⚠ der Deutsche — как прилагательное: ein Deutscher.", "Національності на -e — n-Deklination: den Franzosen, dem Polen, mit einem Griechen; ⚠ der Deutsche — як прикметник: ein Deutscher."),
  ("-oge · -at · -graf · -soph", "Тоже n-Deklination: der Psychologe, Kandidat, Soldat, Fotograf, Philosoph, Automat → den Fotografen, dem Soldaten.", "Теж n-Deklination: der Psychologe, Kandidat, Soldat, Fotograf, Philosoph, Automat → den Fotografen, dem Soldaten."),
  ("der Bär · der Löwe · der Affe", "Животные: der Bär, Löwe, Affe, Hase → den Bären, dem Löwen, mit dem Affen.", "Тварини: der Bär, Löwe, Affe, Hase → den Bären, dem Löwen, mit dem Affen.")], """
g|Ich spreche mit dem ___.|Polizisten|Polizist|1
g|Der ___ hat das Wort.|Präsident|Präsident|3
e|Ein Kunden hat angerufen.|Kunden|Kunde|3
e|Wir helfen dem Mensch.|Mensch|Menschen|2
g|Ich kenne die Bedeutung des ___ nicht.|Namens|Name|+0
g|Wie schreibt man den ___ „ß“?|Buchstaben|Buchstabe|+0
g|Ich habe deinen ___ vergessen.|Namen|Name|+0
g|Er hatte einen guten ___.|Gedanken|Gedanke|+0
e|Ich weiß den Name nicht.|Name|Namen|+0
e|Das ist die Bedeutung des Namen.|Namen|Namens|+0
g|Er hat Probleme mit dem ___.|Herzen|Herz|+1
g|Die Arbeit des ___ ist wichtig.|Herzens|Herz|+1
g|Ich danke dir von ganzem ___.|Herzen|Herz|+1
g|Sie hat ein gutes ___.|Herz|Herz|+1
e|Er hat ein schwaches Herzen.|Herzen|Herz|+1
e|Das kommt von ganzem Herz.|Herz|Herzen|+1
g|Sehr geehrte Damen und ___!|Herren|Herr|+2
g|Ich habe mit ___ Kunz gesprochen.|Herrn|Herr|+2
g|Die ___ dort sind meine Kollegen.|Herren|Herr|+2
g|Das ist das Büro von ___ Weber.|Herrn|Herr|+2
e|Sehr geehrter Herren Müller,|Herren|Herr|+2
e|Ich frage den Herren am Eingang.|Herren|Herrn|+2
g|Ich habe einen ___ kennengelernt.|Franzosen|Franzose|+3
g|Er arbeitet mit einem ___ zusammen.|Polen|Pole|+3
g|Sie ist mit einem ___ verheiratet.|Griechen|Grieche|+3
g|Mein Mann ist ein ___.|Deutscher|Deutsche|+3
e|Ich spreche mit dem Franzose.|Franzose|Franzosen|+3
e|Er ist ein Deutschen.|Deutschen|Deutscher|+3
g|Wir brauchen einen ___.|Fotografen|Fotograf|+4
g|Ich wähle diesen ___.|Kandidaten|Kandidat|+4
g|Der Brief ist für den ___.|Psychologen|Psychologe|+4
g|Das Geld steckt im ___.|Automaten|Automat|+4
e|Er spricht mit einem Soldat.|Soldat|Soldaten|+4
e|Wir kennen den Fotograf gut.|Fotograf|Fotografen|+4
g|Im Zoo sehen wir einen ___.|Löwen|Löwe|+5
g|Die Kinder füttern den ___.|Affen|Affe|+5
g|Er hat Angst vor dem ___.|Bären|Bär|+5
g|Wir haben einen ___ im Garten gesehen.|Hasen|Hase|+5
e|Das Kind spielt mit dem Affe.|Affe|Affen|+5
e|Im Wald lebt ein Bären.|Bären|Bär|+5
g|Wir zeigen dem ___ die Stadt.|Touristen|Tourist|1"""),
})

# ───────────────────────── C1 ─────────────────────────
PLUS_DE.update({
"konj1": ([
  ("er werde kommen", "Будущее в косвенной речи: werde + инфинитив (Er sagt, er werde kommen); если совпадает с Indikativ (sie werden) — würden.", "Майбутнє в непрямій мові: werde + інфінітив (Er sagt, er werde kommen); якщо збігається з Indikativ (sie werden) — würden."),
  ("ob er komme · wann er komme", "Косвенный вопрос: ob / W-слово + Konjunktiv I в конце: Er fragt, ob sie Zeit habe.", "Непряме питання: ob / W-слово + Konjunktiv I у кінці: Er fragt, ob sie Zeit habe."),
  ("er solle · er möge", "Просьба и приказ в косвенной речи: solle (должен), möge (вежливо): Er sagte, ich solle warten.", "Прохання й наказ у непрямій мові: solle (має), möge (ввічливо): Er sagte, ich solle warten."),
  ("ich sei · du seist · wir seien", "⚠ sein — свои формы во всех лицах: ich sei, du sei(e)st, er sei, wir seien, ihr seiet, sie seien (у ich и er без -e).", "⚠ sein — свої форми в усіх особах: ich sei, du sei(e)st, er sei, wir seien, ihr seiet, sie seien (у ich і er без -e)."),
  ("Es lebe … · Man nehme …", "Застывшие формы: Es lebe die Freiheit! Man nehme 200 g Mehl (рецепт). Gott sei Dank!", "Сталі форми: Es lebe die Freiheit! Man nehme 200 g Mehl (рецепт). Gott sei Dank!")], """
g|Er sagt, er ___ heute frei.|habe|haben|1
g|Die Eltern sagen, sie ___ kein Geld.|hätten|haben|3
g|Er sagt, er ___ das nicht.|wisse|wissen|2
g|Er sagt, er ___ morgen kommen.|werde|werden|+0
g|Die Firma erklärt, sie ___ die Preise senken.|werde|werden|+0
g|Die Politiker sagen, sie ___ das Problem lösen.|würden|werden|+0
g|Sie sagt, sie werde bald ___.|anrufen|anrufen|+0
e|Der Minister sagte, er werdet nicht zurücktreten.|werdet|werde|+0
e|Die Kunden sagen, sie werden wiederkommen.|werden|würden|+0
g|Er fragt, ob ich Zeit ___.|habe|haben|+1
g|Sie fragte, wann der Zug ___.|komme|kommen|+1
g|Man fragte ihn, warum er so spät ___.|sei|sein|+1
o|Der Journalist fragte,|ob der Minister zurücktreten werde.|+1
o|Sie wollte wissen,|wo er gewesen sei.|+1
e|Er fragte, ob sie verheiratet seie.|seie|sei|+1
g|Der Arzt sagt, ich ___ mehr schlafen.|solle|sollen|+2
g|Sie bat ihn, er ___ bitte leiser sprechen.|möge|mögen|+2
g|Der Chef sagt, wir ___ pünktlich sein.|sollten|sollen|+2
g|Er sagte, man ___ ihn nicht stören.|solle|sollen|+2
e|Der Lehrer sagt, er solltet warten.|solltet|solle|+2
o|Die Ärztin meint,|ich solle weniger arbeiten.|+2
g|Ich sagte, ich ___ krank.|sei|sein|+3
g|Er meint, du ___ zu jung dafür.|seist/seiest|sein|+3
g|Sie sagen, wir ___ zu spät gekommen.|seien|sein|+3
g|Man sagt, ihr ___ die Besten.|seiet|sein|+3
e|Er sagt, wir sein zu laut.|sein|seien|+3
e|Sie sagt, ich seie zu streng.|seie|sei|+3
g|Es ___ die Freiheit!|lebe|leben|+4
g|Man ___ 200 g Mehl und zwei Eier.|nehme|nehmen|+4
g|Gott ___ Dank!|sei|sein|+4
g|Man ___ nur an die Kosten!|denke|denken|+4
e|Man nimmt 3 Eier, dann rühre man gut um.|nimmt|nehme|+4
e|Es lebt das Geburtstagskind!|lebt|lebe|+4
g|Er sagt, er ___ das Buch schon gelesen.|habe|haben|1
g|Die Kinder sagen, sie ___ Hunger.|hätten|haben|3
e|Die Nachbarn sagen, sie haben nichts gehört.|haben|hätten|3
g|Sie sagt, sie ___ gestern im Kino gewesen.|sei|sein|4"""),

"partizip": ([
  ("die zu lösende Aufgabe", "zu + Partizip I = «который нужно / можно сделать»: die zu lösende Aufgabe = die Aufgabe, die gelöst werden muss.", "zu + Partizip I = «який треба / можна зробити»: die zu lösende Aufgabe = die Aufgabe, die gelöst werden muss."),
  ("der angekommene Zug ↔ das reparierte Auto", "⚠ Partizip II от sein-глаголов — актив (der angekommene Zug = поезд, который прибыл); от остальных — пассив (das reparierte Auto = которое отремонтировали).", "⚠ Partizip II від sein-дієслів — актив (der angekommene Zug = потяг, що прибув); від інших — пасив (das reparierte Auto = яке відремонтували)."),
  ("das von mir gekaufte Buch", "Определение ↔ придаточное: das Buch, das ich gekauft habe = das von mir gekaufte Buch; die Kinder, die spielen = die spielenden Kinder.", "Означення ↔ підрядне: das Buch, das ich gekauft habe = das von mir gekaufte Buch; die Kinder, die spielen = die spielenden Kinder."),
  ("In Berlin angekommen, …", "Причастный оборот: In Berlin angekommen, rief er an (= Als er angekommen war, …); подлежащее то же, что в главном.", "Дієприкметниковий зворот: In Berlin angekommen, rief er an (= Als er angekommen war, …); підмет той самий, що в головному."),
  ("Lachend kam sie herein.", "Причастие как наречие — без окончания: Lachend kam sie herein. Er hörte gespannt zu.", "Дієприкметник як прислівник — без закінчення: Lachend kam sie herein. Er hörte gespannt zu."),
  ("der Reisende · die Angestellten", "Причастие как существительное — склоняется как прилагательное: der Reisende, ein Reisender, die Angestellten, eine Angestellte.", "Дієприкметник як іменник — відмінюється як прикметник: der Reisende, ein Reisender, die Angestellten, eine Angestellte.")], """
g|Wir sahen einen ___ Mann.|lachenden|lachen|2
g|der von allen ___ Film|geliebte|lieben|3
g|Das ist die zu ___ Aufgabe.|lösende|lösen|+0
g|Die bis morgen zu ___ Rechnung liegt auf dem Tisch.|bezahlende|bezahlen|+0
g|Das ist ein nicht zu ___ Problem.|unterschätzendes|unterschätzen|+0
g|Die zu ___ Texte sind kurz.|lesenden|lesen|+0
e|Die zu lösene Aufgabe ist schwer.|lösene|lösende|+0
e|Das ist ein schnell zu erledigende Aufgabe.|ein|eine|+0
g|Der gerade ___ Zug kommt aus Wien.|angekommene|ankommen|+1
g|Die ___ Gäste sitzen schon im Saal.|eingetroffenen|eintreffen|+1
g|Das ___ Fenster ist wieder ganz.|reparierte|reparieren|+1
g|Das ___ Kind schläft jetzt tief.|eingeschlafene|einschlafen|+1
e|Der angekommende Bus ist voll.|angekommende|angekommene|+1
e|Die gestiegende Preise ärgern alle.|gestiegende|gestiegenen|+1
g|die Frau, die dort sitzt = die dort ___ Frau|sitzende|sitzen|+2
g|der Brief, der gestern geschrieben wurde = der gestern ___ Brief|geschriebene|schreiben|+2
g|das Auto, das ich gekauft habe = das von mir ___ Auto|gekaufte|kaufen|+2
g|die Kinder, die im Garten spielen = die im Garten ___ Kinder|spielenden|spielen|+2
o|Das ist|der von meinem Vater gebaute Tisch.|+2
o|Wir wohnen in|einem 1900 gebauten Haus.|+2
g|In Wien ___, suchte sie ein Hotel.|angekommen|ankommen|+3
g|Von der Arbeit ___, legte er sich hin.|erschöpft|erschöpfen|+3
g|Laut ___, kam sie ins Zimmer.|singend|singen|+3
o|Zu Hause angekommen,|machte er das Licht an.|+3
o|Vom Lärm geweckt,|stand sie auf.|+3
e|Im Hotel angekommend, duschte ich.|angekommend|angekommen|+3
g|___ kam sie ins Zimmer.|Lachend|lachen|+4
g|Er hörte ___ zu.|gespannt|spannen|+4
g|Die Kinder liefen ___ nach Hause.|singend|singen|+4
g|Sie sah mich ___ an.|überrascht|überraschen|+4
e|Lachende ging er nach Hause.|Lachende|Lachend|+4
e|Sie hörte mir interessierte zu.|interessierte|interessiert|+4
g|Alle ___ müssen aussteigen.|Reisenden|reisen|+5
g|Er ist ein ___ bei der Bank.|Angestellter|anstellen|+5
g|Die ___ wurden ins Krankenhaus gebracht.|Verletzten|verletzen|+5
g|Die ___ in unserer Firma sind sehr nett.|Angestellten|anstellen|+5
e|Sie ist eine Angestellter.|Angestellter|Angestellte|+5
e|Die Reisende warten auf den Zug.|Reisende|Reisenden|+5
g|Das ___ Auto ist schon verkauft.|gestohlene|stehlen|1
g|Wir sprechen mit dem ___ Kind.|weinenden|weinen|2"""),

"nominal": ([
  ("ankommen → die Ankunft", "⚠ Существительное не всегда из инфинитива: ankommen → die Ankunft, abfahren → die Abfahrt, wachsen → das Wachstum, entscheiden → die Entscheidung.", "⚠ Іменник не завжди з інфінітива: ankommen → die Ankunft, abfahren → die Abfahrt, wachsen → das Wachstum, entscheiden → die Entscheidung."),
  ("die Untersuchung des Patienten durch den Arzt", "Подлежащее и объект → Genitiv; кто делает (если есть объект) → durch + Akk.: Der Arzt untersucht den Patienten → die Untersuchung des Patienten durch den Arzt.", "Підмет і об'єкт → Genitiv; хто робить (якщо є об'єкт) → durch + Akk.: Der Arzt untersucht den Patienten → die Untersuchung des Patienten durch den Arzt."),
  ("indem → durch · um … zu → zu", "indem → durch + Akk.; damit / um … zu → zu + Dat. (zur Planung); falls → im Falle + Gen.; bis → bis zu.", "indem → durch + Akk.; damit / um … zu → zu + Dat. (zur Planung); falls → im Falle + Gen.; bis → bis zu."),
  ("bei Regen → wenn es regnet", "Обратно — из номинального стиля в глагольный: bei Regen → wenn es regnet; nach dem Essen → nachdem wir gegessen haben.", "Навпаки — з номінального стилю в дієслівний: bei Regen → wenn es regnet; nach dem Essen → nachdem wir gegessen haben."),
  ("zur Verfügung stellen · in Frage kommen", "Функциональные глаголы — устойчивые пары: zur Verfügung stellen, in Frage kommen, eine Entscheidung treffen, Kritik üben, in Kraft treten.", "Функціональні дієслова — сталі пари: zur Verfügung stellen, in Frage kommen, eine Entscheidung treffen, Kritik üben, in Kraft treten.")], """
g|Wenn man Fragen hat → ___ Fragen|bei|—|0
g|Bevor der Film beginnt → ___ Beginn des Films|vor|—|1
g|Während er studierte → während ___ Studiums|seines|sein|3
g|Wann der Zug ankommt → die ___ des Zuges|Ankunft|ankommen|+0
g|Wann der Bus abfährt → die ___ des Busses|Abfahrt|abfahren|+0
g|Wie die Firma wächst → das ___ der Firma|Wachstum|wachsen|+0
g|Was er entschieden hat → seine ___|Entscheidung|entscheiden|+0
e|Nach der Ankommen des Zuges rief er an.|Ankommen|Ankunft|+0
e|Die Entscheiden ist gefallen.|Entscheiden|Entscheidung|+0
g|Der Zug kommt an → die Ankunft ___ Zuges|des|—|+1
g|Die Stadt baut eine Schule → der Bau ___ Schule durch die Stadt|der|—|+1
g|Der Arzt untersucht den Patienten → die Untersuchung des Patienten ___ den Arzt|durch|—|+1
g|Die Preise steigen → der Anstieg ___ Preise|der|—|+1
e|die Reparatur das Autos|das|des|+1
e|die Untersuchung des Patienten von den Arzt|von|durch|+1
g|Er lernt, indem er viel liest → durch viel ___|Lesen|lesen|+2
g|Wir treffen uns, um das Projekt zu planen → ___ Planung des Projekts|zur|zu|+2
g|Falls es brennt → im ___ eines Brandes|Falle/Fall|Fall|+2
g|Bis er zurückkommt → bis ___ seiner Rückkehr|zu|—|+2
e|Durch dem Lesen lernt man viel.|dem|das|+2
o|Zur Vorbereitung|lesen wir den Text.|+2
g|Bei Regen → ___ es regnet|wenn|—|+3
g|Nach dem Essen → nachdem wir gegessen ___|haben|haben|+3
g|Trotz der Kälte → ___ es kalt ist|obwohl|—|+3
g|Wegen Krankheit → weil er krank ___|ist|sein|+3
g|Vor der Abreise → ___ wir abreisen|bevor|—|+3
e|Bei Nebel → als es neblig ist|als|wenn|+3
g|Die Firma stellt uns einen Raum zur ___.|Verfügung|—|+4
g|Wir müssen eine Entscheidung ___.|treffen|—|+4
g|Das Gesetz tritt morgen in ___.|Kraft|—|+4
g|Diese Lösung kommt nicht in ___.|Frage|—|+4
e|Er macht eine schnelle Entscheidung.|macht|trifft|+4
e|Sie gibt scharfe Kritik am Plan.|gibt|übt|+4
g|Nachdem er angekommen war → ___ seiner Ankunft|nach|—|1
g|Während sie Urlaub machten → während ___ Urlaubs|ihres|ihr|3
g|Wenn man spricht → beim ___|Sprechen|sprechen|4
g|Bevor er abreist → ___ seiner Abreise|vor|—|1
g|Während der Fahrt → während wir ___|fahren|fahren|3"""),

"partikeln": ([
  ("Das ist aber schön!", "aber в восклицании — удивление: Das ist aber schön! Du bist aber groß geworden!", "aber у вигуку — здивування: Das ist aber schön! Du bist aber groß geworden!"),
  ("eigentlich", "eigentlich в вопросе — «а вообще, кстати» (Wie heißt du eigentlich?); в утверждении — «вообще-то» (Eigentlich habe ich keine Zeit).", "eigentlich у питанні — «а взагалі, до речі» (Wie heißt du eigentlich?); у ствердженні — «взагалі-то» (Eigentlich habe ich keine Zeit)."),
  ("schon · wohl", "schon — успокоить (Das wird schon klappen); wohl — предположение (Er ist wohl krank).", "schon — заспокоїти (Das wird schon klappen); wohl — припущення (Er ist wohl krank)."),
  ("bloß · nur", "bloß / nur — предупреждение (Mach bloß keinen Fehler!) и сильное желание (Wenn ich nur Zeit hätte!).", "bloß / nur — застереження (Mach bloß keinen Fehler!) і сильне бажання (Wenn ich nur Zeit hätte!)."),
  ("etwa", "etwa в вопросе — подозрение, ждём «нет»: Hast du etwa mein Handy genommen?", "etwa в питанні — підозра, чекаємо «ні»: Hast du etwa mein Handy genommen?"),
  ("ruhig", "ruhig в просьбе — «смело, не стесняйся»: Frag ruhig! Du kannst ruhig hierbleiben.", "ruhig у проханні — «сміливо, не соромся»: Frag ruhig! Du kannst ruhig hierbleiben.")], """
g|Zeig ___ her!|mal|—|0
g|Du bist ___ ganz nass!|ja|—|2
g|Der Bus ist weg. Dann nehmen wir ___ ein Taxi.|eben/halt|—|3
g|Wie heißt du ___?|denn|—|4
g|Das stimmt nicht! — ___, das stimmt!|Doch|—|5
o|Setz|dich doch!|1
g|Das ist ___ ein schönes Kleid!|aber|—|+0
g|Du bist ___ groß geworden!|aber|—|+0
g|Heute ist es ___ kalt!|aber|—|+0
o|Das|ging aber schnell!|+0
o|Du|hast aber viele Bücher!|+0
e|Das Essen schmeckt denn gut!|denn|aber|+0
g|Wie alt bist du ___?|eigentlich|—|+1
g|___ wollte ich heute zu Hause bleiben.|Eigentlich|—|+1
g|Was machst du ___ beruflich?|eigentlich|—|+1
o|Woher|kommst du eigentlich?|+1
o|Eigentlich|habe ich keine Lust.|+1
e|Wer ist das ja eigentlich?|ja|—|+1
g|Keine Sorge, das wird ___ klappen.|schon|—|+2
g|Er ist nicht da, er ist ___ krank.|wohl|—|+2
g|Du schaffst das ___!|schon|—|+2
g|Sie hat ___ den Bus verpasst.|wohl|—|+2
o|Das|wird schon gut gehen.|+2
e|Keine Angst, das wird denn klappen.|denn|schon|+2
g|Fass das ___ nicht an! Es ist heiß!|bloß/nur|—|+3
g|Wenn ich ___ mehr Geld hätte!|nur/bloß|—|+3
g|Was hast du ___ gemacht?!|bloß/nur|—|+3
g|Komm ___ nicht zu spät!|bloß/nur|—|+3
o|Wenn er|doch nur anrufen würde!|+3
o|Sei|bloß vorsichtig!|+3
g|Hast du ___ mein Handy genommen?|etwa|—|+4
g|Bist du ___ krank?|etwa|—|+4
g|Willst du ___ schon gehen?|etwa|—|+4
o|Hast|du etwa alles aufgegessen?|+4
e|Hast du mal meinen Kuchen gegessen?!|mal|etwa|+4
e|Glaubst du ja, ich lüge?|ja|etwa|+4
g|Frag ___, wenn du etwas nicht verstehst!|ruhig|—|+5
g|Du kannst ___ hier schlafen.|ruhig|—|+5
g|Nimm dir ___ noch ein Stück!|ruhig|—|+5
o|Komm|ruhig rein!|+5
o|Sie können|ruhig Deutsch mit mir sprechen.|+5
e|Setz dich etwa hin!|etwa|ruhig|+5
g|Hör ___ zu!|mal|—|0
e|Kannst du doch mal kurz warten?|doch|—|0
g|Du bist ___ schon da!|ja|—|2
g|Ich kann ___ nicht besser singen. So bin ich.|eben/halt|—|3
g|Du warst nicht da! — ___, ich war da!|Doch|—|5
g|Das ist ___ so. Daran kann man nichts ändern.|eben/halt|—|3
g|Kannst du mir ___ das Salz geben?|mal|—|0"""),
})


# ───────── новые типы заданий (02.12): k — куда вставить, m — что правильно, x — отметь все, d — ответ в диалоге ─────────
# номера граней — общие (после PLUS_DE); «+N» — новая грань из этого блока
TYPES_DE = {
"sein": ([], """
d|Ist dir kalt?|Ja, mir ist kalt.;Ja, ich bin kalt.;Ja, mich ist kalt.|0|6
m|Das ist ein Tisch.|Das ist einen Tisch.|1|5
k|Ich bin heute müde.|nicht|3|3
k|Heute ist sehr kalt.|es|2|7"""),
"praesens": ([], """
x|{Где у du только -t, без -st?||Де в du лише -t, без -st?}|du heißt;du tanzt;du sitzt;du spielst;du liest;du kommst|0,1,2,4|3
m|Er hält den Bus an.|Er hältet den Bus an.|1|5
m|Ich wohne seit zwei Jahren hier.|Ich habe seit zwei Jahren hier gewohnt.|1|8
d|Was machst du morgen?|Morgen fahre ich nach Wien.;Morgen fuhr ich nach Wien.;Morgen bin ich nach Wien gefahren.|0|7
x|{Какие формы правильные?||Які форми правильні?}|ich sammle;ich sammel;wir sammeln;wir sammlen;ich wandere|0,2,4|4"""),
"fragen": ([], """
d|Kommst du nicht mit?|Doch, ich komme mit.;Ja, ich komme mit.;Nein, ich komme mit.|0|7
d|Hast du keinen Hunger?|Doch, großen Hunger!;Ja, großen Hunger!;Nicht, ich habe Hunger.|0|7
m|Woher kommst du?|Wo kommst du her?|12|2
m|Mit wem sprichst du?|Mit wer sprichst du?|1|3
x|{Какие вопросы правильные?||Які питання правильні?}|Wo wohnst du?;Wo du wohnst?;Wohnst du hier?;Du wohnst hier?;Was machst du?|0,2,3,4|1"""),
"haben": ([], """
d|Hast du kein Auto?|Doch, ich habe ein Auto.;Ja, ich habe ein Auto.;Doch, ich habe kein Auto.|0|5
m|Ich habe Hunger.|Ich habe einen Hunger.|1|3
m|Ich habe keine Zeit.|Ich habe nicht Zeit.|1|4
x|{Что говорят с haben?||Що кажуть із haben?}|Hunger;Durst;Angst;kalt;Fieber;müde|0,1,2,4|3"""),
"artikel": ([], """
x|{Какие слова — die?||Які слова — die?}|Zeitung;Mädchen;Freiheit;Station;Zentrum;Musik|0,2,3,5|8
x|{Какие слова — der?||Які слова — der?}|Montag;Frühling;Motor;Datum;Sommer;Lampe|0,1,2,4|4
x|{Какие слова — das?||Які слова — das?}|Kino;Essen;Thema;Universität;Gold;Junge|0,1,2,4|6
m|Die Haustür ist offen.|Das Haustür ist offen.|1|10
d|Woher kommst du?|Aus der Ukraine.;Aus Ukraine.;Aus die Ukraine.|0|15"""),
"plural": ([], """
x|{Какие слова бывают только во множественном?||Які слова бувають лише в множині?}|Eltern;Leute;Ferien;Kinder;Geschwister;Bücher|0,1,2,4|5
x|{У каких слов нет множественного?||Які слова не мають множини?}|Obst;Milch;Geld;Apfel;Gemüse;Tasche|0,1,2,4|6
m|Im Park stehen viele Bänke.|Im Park stehen viele Banken.|1|7
m|Ich habe zwei Lehrerinnen.|Ich habe zwei Lehrerinen.|1|8
d|Hast du Geschwister?|Ja, einen Bruder.;Ja, eine Geschwister.;Ja, ein Geschwister.|0|5"""),
"akkusativ": ([], """
x|{После каких предлогов всегда Akkusativ?||Після яких прийменників завжди Akkusativ?}|für;ohne;mit;durch;gegen;bei;um|0,1,3,4,6|4
m|Ich habe einen Bruder.|Ich habe ein Bruder.|1|1
m|Ich frage den Kollegen.|Ich frage den Kollege.|1|7
d|Wen besuchst du heute?|Meinen Opa.;Mein Opa.;Meinem Opa.|0|8
k|Ich lerne Tag Deutsch.|jeden|2|5"""),
"negation": ([], """
k|Ich gehe heute ins Kino.|nicht|3|7
k|Ich kenne den Mann.|nicht|4|2
k|Das ist teuer.|nicht|2|1
k|Er kann heute kommen.|nicht|3|7
k|Ich rauche mehr.|nicht|2|4
k|Sie kommt mit.|nicht|2|7
m|Ich habe kein Geld.|Ich habe nicht Geld.|1|9
d|Trinkst du Kaffee?|Nein, ich trinke keinen Kaffee.;Nein, ich trinke nicht Kaffee.;Nein, ich trinke kein Kaffee.|0|3"""),
"possessiv": ([], """
m|Frau Lang, ist das Ihr Koffer?|Frau Lang, ist das ihr Koffer?|1|6
m|Wo sind eure Kinder?|Wo sind euere Kinder?|1|5
d|Ist das dein Handy?|Ja, das ist meins.;Ja, das ist mein.;Ja, das ist meine.|0|8
d|Anna, wo ist deine Tasche?|Ich habe meine Tasche zu Hause.;Ich habe ihre Tasche zu Hause.;Ich habe seine Tasche zu Hause.|0|9"""),
"modal": ([], """
d|Du musst nicht kommen.|{Не нужно приходить.||Не треба приходити.};{Нельзя приходить.||Не можна приходити.};{Нужно прийти.||Треба прийти.}|0|6
d|Hier darf man nicht rauchen.|{Здесь нельзя курить.||Тут не можна курити.};{Здесь не обязательно курить.||Тут не обов'язково курити.};{Здесь можно курить.||Тут можна курити.}|0|6
m|Ich kann Deutsch.|Ich kann Deutsch sprechen.|12|7
m|Ich mag Pizza.|Ich möchte eine Pizza.|12|8
x|{Какие формы правильные?||Які форми правильні?}|ich kann;ich kanne;er muss;er musst;du willst;ich will|0,2,4,5|1"""),
"trennbar": ([], """
k|Ich stehe um 7 Uhr.|auf|5|0
k|Wann kommt der Zug?|an|4|0
k|Rufst du mich morgen?|an|4|7
x|{У каких глаголов приставка отделяется?||У яких дієслів префікс відокремлюється?}|anrufen;verstehen;aufstehen;besuchen;einkaufen;erzählen|0,2,4|2
m|Ich habe dich angerufen.|Ich habe dich geanrufen.|1|4"""),
"zeit": ([], """
d|Wie spät ist es? 7:30.|Es ist halb acht.;Es ist halb sieben.;Es ist acht Uhr dreißig.|0|4
d|Wann hast du Geburtstag?|Am dritten Mai.;Im dritten Mai.;Um dritten Mai.|0|7
x|{Где нужен am?||Де потрібен am?}|… Montag;… Morgen;… Mai;… Wochenende;… Nacht;… 9 Uhr|0,1,3|1
m|Ich bin 1995 geboren.|Ich bin in 1995 geboren.|1|3
m|7:45 — Es ist Viertel vor acht.|7:45 — Es ist Viertel nach acht.|1|5"""),
"imperativ": ([], """
m|Fahr nicht so schnell!|Fähr nicht so schnell!|1|4
m|Sei leise!|Bist leise!|1|6
x|{Какие формы правильные?||Які форми правильні?}|Nimm!;Nehm!;Lies!;Les!;Gib!;Warte!|0,2,4,5|3
d|Es ist schon spät.|Gehen wir nach Hause!;Geh wir nach Hause!;Gehst wir nach Hause!|0|7
k|Beeil!|dich|1|10"""),
"vokalwechsel": ([], """
x|{Где гласная меняется у du и er?||Де голосна змінюється в du та er?}|fahren;gehen;lesen;kommen;nehmen;laufen|0,2,4,5|0
m|Er nimmt den Bus.|Er nehmt den Bus.|1|5
m|Ich fahre nach Hause.|Ich fähre nach Hause.|1|8
m|Ihr fahrt zu schnell.|Ihr fährt zu schnell.|1|3"""),
"dativ": ([], """
x|{После каких предлогов всегда Dativ?||Після яких прийменників завжди Dativ?}|mit;für;bei;nach;ohne;von;aus|0,2,3,5,6|0
x|{Какие глаголы требуют Dativ?||Які дієслова вимагають Dativ?}|helfen;sehen;danken;gefallen;besuchen;antworten|0,2,3,5|4
m|Ich gehe nach Hause.|Ich gehe zu Hause.|1|7
m|Ich gebe es ihm.|Ich gebe ihm es.|1|6
d|Wohin fährst du?|Zu meiner Oma.;Nach meiner Oma.;Bei meiner Oma.|0|8"""),
"perfekt": ([
  ("ist gestanden (Süden)", "В Австрии, Швейцарии и на юге Германии stehen, sitzen, liegen — с sein: Ich bin gestanden. Оба варианта правильные.", "В Австрії, Швейцарії та на півдні Німеччини stehen, sitzen, liegen — із sein: Ich bin gestanden. Обидва варіанти правильні.")], """
x|{Какие глаголы образуют Perfekt с sein?||Які дієслова утворюють Perfekt із sein?}|gehen;bleiben;kaufen;passieren;lesen;werden|0,1,3,5|6
x|{Где правильно без ge-?||Де правильно без ge-?}|studiert;bezahlt;gekauft;verstanden;telefoniert;gemacht|0,1,3,4|3
m|Ich habe das Auto gefahren.|Ich bin das Auto gefahren.|1|7
m|Ich bin nach Wien gefahren.|Ich habe nach Wien gefahren.|1|7
m|Ich bin gestern lange gestanden.|Ich habe gestern lange gestanden.|12|+0
m|Er ist den ganzen Tag gelegen.|Er hat den ganzen Tag gelegen.|12|+0
m|Wir sind im Café gesessen.|Wir haben im Café gesessen.|12|+0"""),
"weil": ([
  ("weil + Hauptsatz (gesprochen)", "⚠ В разговоре слышно «weil ich habe keine Zeit», но в письме и на экзамене — только «weil ich keine Zeit habe». С denn — обычный порядок.", "⚠ У розмові чути «weil ich habe keine Zeit», але в письмі й на іспиті — лише «weil ich keine Zeit habe». Із denn — звичайний порядок.")], """
m|Ich komme nicht, weil ich keine Zeit habe.|Ich komme nicht, weil ich habe keine Zeit.|1|+0
m|Er bleibt zu Hause, weil er krank ist.|Er bleibt zu Hause, weil er ist krank.|1|+0
m|Ich lerne Deutsch, denn ich arbeite in Wien.|Ich lerne Deutsch, weil ich in Wien arbeite.|12|+0
k|Ich weiß, dass er kommen.|kann|5|3
k|Ich glaube, dass er heute.|kommt|5|0
d|Warum lernst du Deutsch?|Weil ich in Wien arbeite.;Weil ich arbeite in Wien.;Dass ich in Wien arbeite.|0|0"""),
"pronomen": ([], """
m|Ich gebe es dir.|Ich gebe dir es.|1|4
d|Hast du einen Stift?|Ja, ich habe einen.;Ja, ich habe ihn.;Ja, ich habe es.|0|7
x|{Какие формы бывают Dativ?||Які форми бувають Dativ?}|mir;mich;ihm;ihn;ihr;uns|0,2,4,5|1
k|Regnet heute?|es|1|5
d|Kennst du Tom?|Ja, der ist nett.;Ja, den ist nett.;Ja, dem ist nett.|0|8"""),
"reflexiv": ([], """
k|Ich freue auf den Urlaub.|mich|2|2
k|Freust du auf den Urlaub?|dich|2|6
k|Ich bin froh, weil alle gut verstehen.|sich|4|6|5
m|Darf ich mich vorstellen?|Darf ich mir vorstellen?|1|5
m|Ich wasche mir die Hände.|Ich wasche mich die Hände.|1|1
x|{Какие глаголы всегда с sich?||Які дієслова завжди з sich?}|sich beeilen;sich erholen;sich waschen;sich erkälten;sich anziehen|0,1,3|3"""),
"wechselpraep": ([], """
x|{Ответ на вопрос «Wo?»||Відповідь на питання «Wo?»}|im Garten;in den Garten;auf dem Tisch;auf den Tisch;an der Wand|0,2,4|0
m|Ich lege das Buch auf den Tisch.|Ich lege das Buch auf dem Tisch.|1|1
m|Das Bild hängt an der Wand.|Das Bild hängt auf der Wand.|1|5
d|Wo ist mein Handy?|Es liegt auf dem Tisch.;Es legt auf dem Tisch.;Es liegt auf den Tisch.|0|2
m|Ich komme in der Stadt an.|Ich komme in die Stadt an.|1|8"""),
"war_hatte": ([
  ("war ↔ bin gewesen", "В разговоре у sein, haben и модальных обычно Präteritum (Ich war krank); Perfekt (Ich bin krank gewesen) тоже правильный.", "У розмові в sein, haben і модальних зазвичай Präteritum (Ich war krank); Perfekt (Ich bin krank gewesen) теж правильний.")], """
m|Als Kind durfte ich nicht lange fernsehen.|Als Kind dürfte ich nicht lange fernsehen.|1|5
m|Ich war gestern krank.|Ich bin gestern krank gewesen.|12|+0
m|Ich hatte keine Zeit.|Ich habe keine Zeit gehabt.|12|+0
m|Ich konnte nicht kommen.|Ich habe nicht kommen können.|12|+0
d|Wo warst du gestern?|Ich war zu Hause.;Ich wurde zu Hause.;Ich hatte zu Hause.|0|0
x|{Какие формы от sein правильные?||Які форми від sein правильні?}|ich war;ich ware;er war;du warst;wir warten;ihr wart|0,2,3,5|4"""),
"komparativ": ([], """
x|{Какие слова получают умлаут?||Які слова отримують умлаут?}|alt;klar;jung;laut;kurz;froh|0,2,4|5
m|Berlin ist größer als Hamburg.|Berlin ist größer wie Hamburg.|1|0
m|Er ist so alt wie ich.|Er ist so alt als ich.|1|4
d|Was trinkst du lieber, Tee oder Kaffee?|Lieber Tee.;Gerner Tee.;Mehr gern Tee.|0|3"""),
"adj_ein": ([], """
x|{Какие формы правильные?||Які форми правильні?}|ein lila Kleid;ein lilanes Kleid;ein hoher Berg;ein hocher Berg;ein teures Auto|0,2,4|8
m|Wir wohnen in einem kleinen, alten Haus.|Wir wohnen in einem kleinen, altem Haus.|1|9
m|Ich habe gute Freunde.|Ich habe guten Freunde.|1|6
d|Was für ein Auto hast du?|Ein kleines.;Ein kleiner.;Ein klein.|0|1"""),
"konnektoren": ([], """
k|Es regnet, bleiben wir zu Hause.|deshalb|2|1
m|Ich bleibe zu Hause, denn ich bin krank.|Ich bleibe zu Hause, denn ich krank bin.|1|4
m|Er ist nicht hier, sondern in Wien.|Er ist nicht hier, aber in Wien.|1|3
x|{После каких слов глагол стоит сразу?||Після яких слів дієслово стоїть одразу?}|deshalb;und;trotzdem;denn;dann;aber|0,2,4|1"""),
"adj_der": ([], """
x|{Какие формы правильные?||Які форми правильні?}|alle neuen Kollegen;alle neue Kollegen;viele neue Ideen;viele neuen Ideen;drei kleine Kinder|0,2,4|5
m|Gibt es etwas Neues?|Gibt es etwas neues?|1|8
m|Er ist ein Deutscher.|Er ist ein Deutsche.|1|7
d|Gibt es etwas Neues?|Nein, nichts Besonderes.;Nein, nichts Besonderen.;Nein, nichts besonderes.|0|8"""),
"wenn_als": ([], """
d|Wann hast du Deutsch gelernt?|Als ich in Wien wohnte.;Wenn ich in Wien wohnte.;Wann ich in Wien wohnte.|0|0
m|Immer wenn ich Zeit hatte, las ich.|Immer als ich Zeit hatte, las ich.|1|1
m|Ich weiß nicht, wann er kommt.|Ich weiß nicht, wenn er kommt.|1|3
x|{Где нужен als?||Де потрібен als?}|… ich klein war, …;… ich morgen komme, …;… wir 2010 in Rom waren, …;… es regnet, …|0,2|0"""),
"indirekt": ([
  ("Punkt oder Fragezeichen", "⚠ Знак — по главному предложению: Ich weiß nicht, wo er wohnt. (точка) / Wissen Sie, wo er wohnt? (вопрос).", "⚠ Знак — за головним реченням: Ich weiß nicht, wo er wohnt. (крапка) / Wissen Sie, wo er wohnt? (питання).")], """
m|Ich weiß nicht, wo er wohnt.|Ich weiß nicht, wo er wohnt?|1|+0
m|Wissen Sie, wann der Zug kommt?|Wissen Sie, wann der Zug kommt.|1|+0
m|Ich frage mich, ob das stimmt.|Ich frage mich, ob das stimmt?|1|+0
m|Kannst du mir sagen, wo die Post ist?|Kannst du mir sagen, wo ist die Post?|1|0
k|Weißt du, wo Anna?|wohnt|4|0"""),
"relativ": ([], """
x|{Где нужно was?||Де потрібне was?}|Das ist alles, … ich weiß.;Das Buch, … ich lese, ist gut.;Das ist das Beste, … ich kenne.;Es gibt nichts, … ich will.|0,2,3|5
m|Das ist die Stadt, wo ich wohne.|Das ist die Stadt, in der ich wohne.|12|6
m|Ich habe den Mann gesehen, der hier wohnt.|Ich habe den Mann, der hier wohnt, gesehen.|12|9
d|Wer ist das?|Der Mann, dem ich geholfen habe.;Der Mann, den ich geholfen habe.;Der Mann, der ich geholfen habe.|0|10"""),
"passiv": ([], """
m|Mir wurde geholfen.|Ich wurde geholfen.|1|5
m|Das Haus wurde durch einen Sturm zerstört.|Das Haus wurde von einem Sturm zerstört.|12|6
x|{Какие предложения — пассив?||Які речення — пасив?}|Das Haus wird gebaut.;Er wird Arzt.;Hier wird getanzt.;Es wird kalt.;Der Brief wurde geschrieben.|0,2,4|0
k|Ich weiß, dass das Haus gebaut.|wird|6|8"""),
"praeteritum": ([
  ("Präteritum ↔ Perfekt", "Письменный рассказ — Präteritum, разговор — чаще Perfekt; sein, haben и модальные — и в разговоре Präteritum. Обе формы грамматически верны.", "Письмова розповідь — Präteritum, розмова — частіше Perfekt; sein, haben і модальні — і в розмові Präteritum. Обидві форми граматично правильні.")], """
m|Gestern ging ich ins Kino.|Gestern bin ich ins Kino gegangen.|12|+0
m|Wir kauften ein Auto.|Wir haben ein Auto gekauft.|12|+0
d|Was hast du gestern gemacht?|Ich habe ein Buch gelesen.;Ich lese ein Buch.;Ich werde ein Buch lesen.|0|+0
x|{Какие формы правильные?||Які форми правильні?}|ich ging;ich gingte;er kam;er kommte;wir lasen;sie dachte|0,2,4,5|1
m|Er arbeitete viel.|Er arbeitte viel.|1|4
k|Er stand um 6 Uhr.|auf|5|8"""),
"konj2": ([], """
m|Ich hätte gern einen Kaffee.|Ich würde gern einen Kaffee haben.|12|8
d|Was würdest du an meiner Stelle machen?|Ich würde zum Arzt gehen.;Ich werde zum Arzt gehen.;Ich wurde zum Arzt gehen.|0|0
x|{Какие формы — Konjunktiv II?||Які форми — Konjunktiv II?}|wäre;war;hätte;hatte;käme;wüsste|0,2,4,5|4
m|Er tut, als ob er krank wäre.|Er tut, als wäre er krank.|12|6"""),
"zu_inf": ([], """
x|{После каких глаголов инфинитив без zu?||Після яких дієслів інфінітив без zu?}|können;versuchen;gehen;vergessen;lassen;hören|0,2,4,5|4
m|Ich spare, damit meine Tochter studieren kann.|Ich spare, um meine Tochter studieren zu können.|1|6
k|Ich habe keine Lust, ins Kino gehen.|zu|6|0
m|Du brauchst nicht zu kommen.|Du brauchst nicht kommen.|1|9"""),
"genitiv": ([], """
m|Das ist Max' Auto.|Das ist Max's Auto.|1|6
m|Das ist das Auto meines Bruders.|Das ist das Auto von meinem Bruder.|12|7
x|{Какие формы правильные?||Які форми правильні?}|des Hauses;des Hauss;des Lehrers;des Lehreres;des Namens;des Kollegens|0,2,4|4
d|Wessen Tasche ist das?|Das ist Annas Tasche.;Das ist Anna's Tasche.;Das ist Annas' Tasche.|0|3"""),
"verb_praep": ([], """
d|Worauf freust du dich?|Auf die Ferien.;Über die Ferien.;An die Ferien.|0|5
m|Ich denke an dich.|Ich denke über dich.|1|7
x|{Какие пары правильные?||Які пари правильні?}|warten auf;denken an;sich interessieren für;Angst haben von;bitten um;träumen über|0,1,2,4|7
d|Wartest du auf Anna?|Ja, ich warte auf sie.;Ja, ich warte darauf.;Ja, ich warte auf es.|0|3"""),
"futur": ([], """
x|{Где werden — будущее время?||Де werden — майбутній час?}|Er wird kommen.;Er wird Arzt.;Er wird gefragt.;Es wird regnen.;Es wird dunkel.|0,3|4
d|Wo ist Tom? Er ist nicht gekommen.|Er wird es vergessen haben.;Er wird es vergessen.;Er wurde es vergessen.|0|6
k|Ich glaube, dass es morgen regnen.|wird|6|8
m|Morgen fahre ich nach Wien.|Morgen werde ich nach Wien fahren.|12|1"""),
"plusquam": ([], """
m|Nachdem ich gegessen hatte, ging ich.|Nachdem ich gegessen habe, ging ich.|1|2
m|Bevor er ging, rief er an.|Bevor er gegangen war, rief er an.|1|5
d|War der Zug noch da?|Nein, er war schon abgefahren.;Nein, er hatte schon abgefahren.;Nein, er ist schon abgefahren gewesen.|0|1"""),
"passiv2": ([], """
m|Er ist Arzt geworden.|Er ist Arzt worden.|1|9
m|Das Haus ist gebaut worden.|Das Haus ist gebaut geworden.|1|9
x|{Что значит «можно / нужно сделать»?||Що означає «можна / треба зробити»?}|Das ist zu schaffen.;Das lässt sich schaffen.;Das ist schaffbar.;Das hat geschafft.|0,1,2|8
k|Ich glaube, dass es gemacht muss.|werden|5|5"""),
"konj2_verg": ([], """
k|Es ist schade, dass er nicht kommen können.|hätte|6|5
m|Ich wäre fast gefallen.|Ich hätte fast gefallen.|1|7
d|Warum bist du so müde?|Hätte ich früher geschlafen, wäre ich jetzt fit.;Hätte ich früher geschlafen, hätte ich jetzt fit.;Wäre ich früher geschlafen, wäre ich jetzt fit.|0|6"""),
"zweiteilig": ([], """
m|Sowohl Anna als auch Tom sind krank.|Sowohl Anna als auch Tom ist krank.|1|6
m|Entweder kommst du mit, oder du bleibst hier.|Entweder du kommst mit, oder du bleibst hier.|12|7
x|{Какие пары союзов правильные?||Які пари сполучників правильні?}|weder … noch;entweder … noch;sowohl … als auch;nicht nur … sondern auch;nicht nur … aber auch|0,2,3|1"""),
"n_dekl": ([], """
x|{Какие слова — n-Deklination?||Які слова — n-Deklination?}|der Kollege;der Lehrer;der Student;der Löwe;der Tisch;der Fotograf|0,2,3,5|0
m|Sehr geehrte Damen und Herren!|Sehr geehrte Damen und Herrn!|1|6
m|Er ist ein Deutscher.|Er ist ein Deutsche.|1|7"""),
"konj1": ([], """
m|Er sagt, er sei krank.|Er sagt, er seie krank.|1|8
x|{Какие формы — Konjunktiv I?||Які форми — Konjunktiv I?}|er sei;er ist;er habe;er komme;er kommt;er könne|0,2,3,5|2"""),
"partizip": ([], """
m|Der angekommene Zug ist voll.|Der angekommende Zug ist voll.|1|5
m|Die zu lösende Aufgabe ist schwer.|Die zu lösene Aufgabe ist schwer.|1|4
x|{Какие формы — Partizip I?||Які форми — Partizip I?}|lachend;gelacht;schlafend;spielend;gespielt|0,2,3|0"""),
"nominal": ([], """
x|{Какие существительные правильные?||Які іменники правильні?}|die Ankunft;das Ankommen;die Abfahrt;die Entscheidung;die Entscheiden|0,1,2,3|5
m|Wir müssen eine Entscheidung treffen.|Wir müssen eine Entscheidung machen.|1|9
m|Bei Regen bleiben wir zu Hause.|Wenn es regnet, bleiben wir zu Hause.|12|8"""),
"partikeln": ([], """
d|Hast du etwa mein Handy genommen?|Nein, natürlich nicht!;Ja, gern!;Doch, gern!|0|10
d|Darf ich das Fenster aufmachen?|Ja, mach ruhig auf!;Ja, mach etwa auf!;Ja, mach eigentlich auf!|0|11
k|Komm mal vorbei!|doch|1|1
k|Wie heißt du?|eigentlich|3|7"""),
}


# ───────── типы 02.12 (вторая волна): s — корзины, q — пары, t — перестрой, u — перевод с родного, l — текст с пропусками ─────────
TYPES2_DE = {
"sein": ([], """
u|{Мне холодно.||Мені холодно.}|Mir ist kalt.|6
u|{Я учительница.||Я вчителька.}|Ich bin Lehrerin.|4
q|ich=bin;du=bist;er=ist;wir=sind;ihr=seid|0
l|Hallo! Ich ___ Ana. Das ___ mein Bruder Tom. Wir ___ aus Kyjiw. ___ ihr auch aus der Ukraine?|bin;ist;sind;Seid|1"""),
"praesens": ([], """
l|Ich ___ (heißen) Olha und ___ (wohnen) in Wien. Mein Mann ___ (arbeiten) bei einer Bank. Wir ___ (lernen) seit einem Jahr Deutsch.|heiße;wohne;arbeitet;lernen|2
u|{Я живу здесь уже два года.||Я живу тут уже два роки.}|Ich wohne seit zwei Jahren hier.;Ich wohne schon seit zwei Jahren hier.;Ich wohne hier seit zwei Jahren.;Ich wohne hier schon seit zwei Jahren.|8
u|{Завтра я еду в Вену.||Завтра я їду до Відня.}|Morgen fahre ich nach Wien.;Ich fahre morgen nach Wien.|7"""),
"fragen": ([], """
t|Du wohnst in Berlin.|{Задай вопрос «да/нет»||Постав питання «так/ні»}|Wohnst du in Berlin?|1
t|Er kommt aus Polen.|{Спроси, откуда он||Запитай, звідки він}|Woher kommt er?|2
q|Wo?=In Berlin.;Woher?=Aus Polen.;Wohin?=Nach Wien.;Wann?=Um acht.|2
u|{С кем ты идёшь в кино?||З ким ти йдеш у кіно?}|Mit wem gehst du ins Kino?|3"""),
"haben": ([], """
u|{У меня нет времени.||У мене немає часу.}|Ich habe keine Zeit.|4
u|{Я голоден.||Я голодний.}|Ich habe Hunger.|3
q|ich=habe;du=hast;er=hat;ihr=habt|0
l|___ du Kinder? — Ja, ich ___ zwei Söhne. Und ihr? ___ ihr Kinder? — Nein, wir ___ keine Kinder.|Hast;habe;Habt;haben|5"""),
"artikel": ([], """
s|der;die;das|Zeitung:1;Mädchen:2;Frühling:0;Zentrum:2;Freiheit:1;Motor:0;Musik:1;Thema:2|0
s|der;die;das|Montag:0;Rose:1;Essen:2;Sommer:0;Eins:1;Gold:2|4
u|{Я из Украины.||Я з України.}|Ich komme aus der Ukraine.;Ich bin aus der Ukraine.|15"""),
"plural": ([], """
s|-e / ¨e;-(e)n;-er / ¨er;-s|Tisch:0;Lampe:1;Kind:2;Auto:3;Stuhl:0;Frau:1;Buch:2;Hotel:3|0
q|das Museum=die Museen;das Thema=die Themen;die Lehrerin=die Lehrerinnen;der Lehrer=die Lehrer;das Handy=die Handys|10
u|{Мои родители живут в Киеве.||Мої батьки живуть у Києві.}|Meine Eltern wohnen in Kyjiw.;Meine Eltern leben in Kyjiw.;Meine Eltern wohnen in Kiew.;Meine Eltern leben in Kiew.|5"""),
"akkusativ": ([], """
s|den;der|Ich sehe … Mann.:0;… Mann ist hier.:1;Das ist … Mann.:1;Ich frage … Mann.:0;Wer ist … Mann?:1|6
u|{У меня есть брат.||У мене є брат.}|Ich habe einen Bruder.|1
u|{Каждый день я учу немецкий.||Щодня я вчу німецьку.}|Ich lerne jeden Tag Deutsch.;Jeden Tag lerne ich Deutsch.|5"""),
"negation": ([], """
s|nicht;kein|… Geld:1;… teuer:0;… Auto:1;… heute:0;… Zeit:1;… mein Buch:0|0
u|{Я больше не курю.||Я більше не палю.}|Ich rauche nicht mehr.|4
u|{У меня ещё нет билета.||У мене ще немає квитка.}|Ich habe noch kein Ticket.;Ich habe noch keine Fahrkarte.|5
t|Ich habe Zeit.|{Сделай отрицание||Зроби заперечення}|Ich habe keine Zeit.|0
t|Ich gehe heute ins Kino.|{Сделай отрицание||Зроби заперечення}|Ich gehe heute nicht ins Kino.|7"""),
"possessiv": ([], """
q|ich=mein;du=dein;er=sein;{sie (она)||sie (вона)}=ihr;wir=unser;ihr=euer|0
u|{Анна берёт свою сумку.||Анна бере свою сумку.}|Anna nimmt ihre Tasche.|9
u|{Это не моя куртка, моя — синяя.||Це не моя куртка, моя — синя.}|Das ist nicht meine Jacke, meine ist blau.|8"""),
"modal": ([], """
q|können=kann;müssen=muss;dürfen=darf;wollen=will;sollen=soll;mögen=mag|1
u|{Тебе не нужно приходить.||Тобі не треба приходити.}|Du musst nicht kommen.;Du brauchst nicht zu kommen.|6
u|{Здесь нельзя курить.||Тут не можна курити.}|Hier darf man nicht rauchen.;Man darf hier nicht rauchen.|6
t|Ich schwimme gut.|{Добавь können||Додай können}|Ich kann gut schwimmen.|0"""),
"trennbar": ([], """
t|aufstehen: ich, um 7 Uhr|{Составь предложение||Склади речення}|Ich stehe um 7 Uhr auf.;Um 7 Uhr stehe ich auf.|0
t|Ich rufe dich an.|{Добавь muss||Додай muss}|Ich muss dich anrufen.|1
t|Ich rufe dich an.|{Поставь в Perfekt||Постав у Perfekt}|Ich habe dich angerufen.|4
s|{отделяется||відокремлюється};{не отделяется||не відокремлюється}|anrufen:0;verstehen:1;einkaufen:0;besuchen:1;aufstehen:0;erklären:1|2"""),
"zeit": ([], """
q|7:30=halb acht;7:15=Viertel nach sieben;7:45=Viertel vor acht;8:10=zehn nach acht;8:50=zehn vor neun|4
s|um;am;im|… 9 Uhr:0;… Montag:1;… Mai:2;… Abend:1;… Sommer:2;… halb acht:0|0
u|{Я работаю с понедельника по пятницу.||Я працюю з понеділка по п'ятницю.}|Ich arbeite von Montag bis Freitag.|9"""),
"imperativ": ([], """
q|du (nehmen)=Nimm!;du (fahren)=Fahr!;ihr (kommen)=Kommt!;Sie (warten)=Warten Sie!;du (sein)=Sei!|3
t|Du machst die Tür zu.|{Сделай просьбу (du)||Зроби прохання (du)}|Mach die Tür zu!;Mach bitte die Tür zu!;Mach die Tür bitte zu!;Bitte mach die Tür zu!|0
u|{Давай пойдём домой!||Ходімо додому!}|Gehen wir nach Hause!;Lass uns nach Hause gehen!|7"""),
"vokalwechsel": ([], """
q|fahren=er fährt;sehen=er sieht;nehmen=er nimmt;laufen=er läuft;essen=er isst;gehen=er geht|0
s|{меняется||змінюється};{не меняется||не змінюється}|fahren:0;kommen:1;lesen:0;gehen:1;helfen:0;machen:1|0"""),
"dativ": ([], """
s|Dativ;Akkusativ|mit:0;für:1;bei:0;ohne:1;von:0;durch:1;aus:0;gegen:1|0
u|{Я иду домой.||Я йду додому.}|Ich gehe nach Hause.|7
u|{Мне не нравится этот фильм.||Мені не подобається цей фільм.}|Der Film gefällt mir nicht.;Mir gefällt der Film nicht.;Dieser Film gefällt mir nicht.|3
l|Ich fahre ___ dem Bus ___ Arbeit. Nach der Arbeit gehe ich ___ Hause. Am Wochenende bin ich ___ Hause.|mit;zur;nach;zu|0"""),
"perfekt": ([], """
s|haben;sein|kaufen:0;gehen:1;lesen:0;bleiben:1;fahren (nach Wien):1;arbeiten:0;passieren:1;essen:0|1
t|Ich kaufe Brot.|{Поставь в Perfekt||Постав у Perfekt}|Ich habe Brot gekauft.|0
t|Wir fahren nach Wien.|{Поставь в Perfekt||Постав у Perfekt}|Wir sind nach Wien gefahren.|1
t|Er steht um 6 Uhr auf.|{Поставь в Perfekt||Постав у Perfekt}|Er ist um 6 Uhr aufgestanden.|4
l|Gestern ___ ich früh aufgestanden. Dann ___ ich gefrühstückt und ___ zur Arbeit gefahren. Am Abend ___ ich ein Buch gelesen.|bin;habe;bin;habe|1"""),
"weil": ([], """
t|Ich bleibe zu Hause. Ich bin krank.|{Соедини через weil||З'єднай через weil}|Ich bleibe zu Hause, weil ich krank bin.|0
t|Ich lerne Deutsch. Ich will in Wien arbeiten.|{Соедини через weil||З'єднай через weil}|Ich lerne Deutsch, weil ich in Wien arbeiten will.|3
t|Er kommt heute. Ich glaube es.|Ich glaube, dass …|Ich glaube, dass er heute kommt.|4
u|{Я не знаю, придёт ли он.||Я не знаю, чи прийде він.}|Ich weiß nicht, ob er kommt.|7"""),
"pronomen": ([], """
q|ich=mir;du=dir;er=ihm;sie=ihr;wir=uns;Sie=Ihnen|1
u|{Я дам это тебе завтра.||Я дам це тобі завтра.}|Ich gebe es dir morgen.|4
t|Ich gebe dem Kind das Buch.|{Замени оба слова местоимениями||Заміни обидва слова займенниками}|Ich gebe es ihm.|4"""),
"reflexiv": ([], """
q|ich=mich;du=dich;er=sich;wir=uns;ihr=euch|0
u|{Я мою руки.||Я мию руки.}|Ich wasche mir die Hände.|1
u|{Мы встречаемся в восемь.||Ми зустрічаємося о восьмій.}|Wir treffen uns um acht.;Wir treffen uns um acht Uhr.;Um acht treffen wir uns.|7"""),
"wechselpraep": ([], """
s|Wo? (Dat.);Wohin? (Akk.)|im Garten:0;in den Garten:1;auf dem Tisch:0;an die Wand:1;am Fenster:0;ins Kino:1|0
q|stellen=stehen;legen=liegen;setzen=sitzen;hängen (Akk.)=hängen (Dat.)|4
u|{Книга лежит на столе.||Книжка лежить на столі.}|Das Buch liegt auf dem Tisch.|2"""),
"war_hatte": ([], """
q|ich bin=ich war;ich habe=ich hatte;ich kann=ich konnte;ich muss=ich musste;es gibt=es gab|0
u|{Вчера я был болен.||Вчора я був хворий.}|Gestern war ich krank.;Ich war gestern krank.|0
t|Ich habe keine Zeit.|{Поставь в Präteritum||Постав у Präteritum}|Ich hatte keine Zeit.|1"""),
"komparativ": ([], """
q|gut=besser;viel=mehr;gern=lieber;hoch=höher;nah=näher|3
u|{Берлин больше Гамбурга.||Берлін більший за Гамбург.}|Berlin ist größer als Hamburg.|0
u|{Он такой же высокий, как я.||Він такий самий високий, як я.}|Er ist so groß wie ich.|4"""),
"adj_ein": ([], """
l|Ich habe ein___ neu___ Wohnung. Sie hat einen groß___ Balkon und ein schön___ Bad.|e;e;en;es|2
u|{У меня есть маленькая собака.||У мене є маленький собака.}|Ich habe einen kleinen Hund.|3"""),
"konnektoren": ([], """
t|Es regnet. Wir bleiben zu Hause.|{Соедини через deshalb||З'єднай через deshalb}|Es regnet, deshalb bleiben wir zu Hause.;Es regnet. Deshalb bleiben wir zu Hause.|1
t|Ich gehe ins Bett. Ich bin müde.|{Соедини через denn||З'єднай через denn}|Ich gehe ins Bett, denn ich bin müde.|4
s|{позиция 0||позиція 0};{позиция 1: глагол сразу||позиція 1: дієслово одразу};{глагол в конец||дієслово в кінець}|und:0;deshalb:1;weil:2;denn:0;trotzdem:1;obwohl:2;aber:0;dann:1|0"""),
"adj_der": ([], """
l|Der neu___ Kollege kommt aus Graz. Ich habe den neu___ Kollegen gestern getroffen. Mit dem neu___ Kollegen gehe ich essen. Die neu___ Kollegen sind nett.|e;en;en;en|2
u|{Есть что-нибудь новое?||Є щось нове?}|Gibt es etwas Neues?|8"""),
"wenn_als": ([], """
s|als;wenn|… ich ein Kind war, …:0;… ich morgen komme, …:1;… es regnet, …:1;… wir 2010 heirateten, …:0;Immer … ich Zeit hatte, …:1|0
u|{Когда я был маленьким, я жил в Одессе.||Коли я був малим, я жив в Одесі.}|Als ich klein war, wohnte ich in Odesa.;Als ich klein war, habe ich in Odesa gewohnt.;Als ich ein Kind war, wohnte ich in Odesa.;Als ich klein war, lebte ich in Odesa.|0"""),
"indirekt": ([], """
t|Wo wohnt er?|Ich weiß nicht, …|Ich weiß nicht, wo er wohnt.|0
t|Kommt sie morgen?|Weißt du, …|Weißt du, ob sie morgen kommt?|1
t|Wann fährt der Zug ab?|Können Sie mir sagen, …|Können Sie mir sagen, wann der Zug abfährt?|3"""),
"relativ": ([], """
t|Das ist der Mann. Ich habe ihn gestern gesehen.|{Соедини через относительное местоимение||З'єднай через відносний займенник}|Das ist der Mann, den ich gestern gesehen habe.|1
t|Das ist die Frau. Ich helfe ihr.|{Соедини через относительное местоимение||З'єднай через відносний займенник}|Das ist die Frau, der ich helfe.|10
q|der Mann (Nom.)=der;der Mann (Akk.)=den;der Mann (Dat.)=dem;die Leute (Dat.)=denen;der Mann (Gen.)=dessen|0"""),
"passiv": ([], """
t|Man repariert das Auto.|{Перестрой в пассив||Перебудуй у пасив}|Das Auto wird repariert.|0
t|Man baute das Haus 1900.|{Перестрой в пассив||Перебудуй у пасив}|Das Haus wurde 1900 gebaut.;Das Haus wurde im Jahr 1900 gebaut.|1
t|Man hilft mir.|{Перестрой в пассив||Перебудуй у пасив}|Mir wird geholfen.|5
u|{Здесь не курят.||Тут не палять.}|Hier wird nicht geraucht.;Hier raucht man nicht.;Man raucht hier nicht.|4"""),
"praeteritum": ([], """
q|gehen=ging;kommen=kam;lesen=las;denken=dachte;wissen=wusste;arbeiten=arbeitete|1
l|Es ___ (sein) einmal ein König. Er ___ (haben) drei Töchter. Eines Tages ___ (kommen) ein Prinz und ___ (fragen) nach der jüngsten Tochter.|war;hatte;kam;fragte|1"""),
"konj2": ([], """
t|Ich habe keine Zeit. Ich komme nicht.|{Нереальное условие: Wenn …||Нереальна умова: Wenn …}|Wenn ich Zeit hätte, würde ich kommen.;Wenn ich Zeit hätte, käme ich.|3
u|{Не могли бы вы мне помочь?||Чи не могли б ви мені допомогти?}|Könnten Sie mir helfen?;Könnten Sie mir bitte helfen?;Würden Sie mir helfen?;Würden Sie mir bitte helfen?|2
u|{На твоём месте я бы пошёл к врачу.||На твоєму місці я б пішов до лікаря.}|An deiner Stelle würde ich zum Arzt gehen.;Ich würde an deiner Stelle zum Arzt gehen.|0"""),
"zu_inf": ([], """
t|Ich spare Geld. Ich will ein Auto kaufen.|{Соедини через um … zu||З'єднай через um … zu}|Ich spare Geld, um ein Auto zu kaufen.|3
t|Ich gehe ins Kino.|Ich habe keine Lust, …|Ich habe keine Lust, ins Kino zu gehen.|0
u|{Тебе не нужно приходить.||Тобі не треба приходити.}|Du brauchst nicht zu kommen.;Du musst nicht kommen.|9"""),
"genitiv": ([], """
t|das Auto von meinem Bruder|Genitiv|das Auto meines Bruders|7
t|die Tasche von der Frau|Genitiv|die Tasche der Frau|1
q|der Mann=des Mannes;der Lehrer=des Lehrers;der Kollege=des Kollegen;der Name=des Namens;das Haus=des Hauses|4"""),
"verb_praep": ([], """
q|warten=auf;denken=an;sich interessieren=für;Angst haben=vor;bitten=um;träumen=von|7
u|{Я думаю о тебе.||Я думаю про тебе.}|Ich denke an dich.|7
u|{Я жду выходных с радостью.||Я з радістю чекаю на вихідні.}|Ich freue mich auf das Wochenende.;Ich freue mich aufs Wochenende.|5"""),
"futur": ([], """
t|Ich rufe dich morgen an.|Futur I|Ich werde dich morgen anrufen.|0
t|Er hat den Termin vergessen.|{Предположение, Futur II||Припущення, Futur II}|Er wird den Termin vergessen haben.;Er wird den Termin wohl vergessen haben.|6"""),
"plusquam": ([], """
t|Ich esse. Dann gehe ich.|{Nachdem …, Präteritum||Nachdem …, Präteritum}|Nachdem ich gegessen hatte, ging ich.|2
l|Als ich am Bahnhof ankam, ___ der Zug schon abgefahren. Ich ___ meine Uhr zu Hause vergessen und ___ nicht auf die Zeit geachtet.|war;hatte;hatte|1"""),
"passiv2": ([], """
t|Man muss das Formular ausfüllen.|{Перестрой в пассив||Перебудуй у пасив}|Das Formular muss ausgefüllt werden.|0
t|Man hat das Auto repariert.|{Пассив в Perfekt||Пасив у Perfekt}|Das Auto ist repariert worden.|1
u|{Это легко понять.||Це легко зрозуміти.}|Das ist leicht zu verstehen.;Das lässt sich leicht verstehen.|8"""),
"konj2_verg": ([], """
t|Ich wusste es nicht. Ich habe nicht geholfen.|{Нереальное прошлое: Wenn …||Нереальне минуле: Wenn …}|Wenn ich es gewusst hätte, hätte ich geholfen.;Hätte ich es gewusst, hätte ich geholfen.|3
u|{Ты должен был позвонить!||Ти мав зателефонувати!}|Du hättest anrufen sollen!|2
u|{Я чуть не упал.||Я мало не впав.}|Ich wäre fast gefallen.;Ich wäre beinahe gefallen.|7"""),
"zweiteilig": ([], """
q|sowohl=als auch;weder=noch;entweder=oder;nicht nur=sondern auch;je=desto;zwar=aber|0
t|Ich habe keine Zeit. Ich habe kein Geld.|weder … noch|Ich habe weder Zeit noch Geld.|1"""),
"n_dekl": ([], """
s|n-Deklination;{обычное склонение||звичайна відміна}|der Kollege:0;der Tisch:1;der Student:0;der Lehrer:1;der Junge:0;der Hund:1;der Polizist:0|0
u|{Я знаю господина Мюллера.||Я знаю пана Мюллера.}|Ich kenne Herrn Müller.|6"""),
"konj1": ([], """
t|Er sagt: „Ich bin krank.“|{Косвенная речь||Непряма мова}|Er sagt, er sei krank.|0
t|Sie sagt: „Ich habe keine Zeit.“|{Косвенная речь||Непряма мова}|Sie sagt, sie habe keine Zeit.|1
t|Er sagt: „Ich komme morgen.“|{Косвенная речь||Непряма мова}|Er sagt, er komme morgen.|2"""),
"partizip": ([], """
t|das Kind, das schläft|Partizip I|das schlafende Kind|0
t|das Buch, das ich gekauft habe|Partizip II|das von mir gekaufte Buch;das gekaufte Buch|6"""),
"nominal": ([], """
t|Wenn es regnet, …|Nominalstil|Bei Regen …|0
t|Nachdem wir gegessen hatten, …|Nominalstil|Nach dem Essen …|1
t|Weil er krank war, …|Nominalstil|Wegen seiner Krankheit …|2
q|ankommen=die Ankunft;abfahren=die Abfahrt;entscheiden=die Entscheidung;wachsen=das Wachstum;beginnen=der Beginn|5"""),
"partikeln": ([], """
q|mal={смягчает просьбу||пом'якшує прохання};doch={«ну же»||«ну ж бо»};etwa={подозрение||підозра};ruhig={«смело»||«сміливо»};eigentlich={«а вообще»||«а взагалі»}|0
u|{Позвони мне как-нибудь!||Зателефонуй мені якось!}|Ruf mich mal an!;Ruf mich doch mal an!|0"""),
}


# ───────── таблицы p (02.12): p|заголовок|строка=ответ (варианты через /);…|грань ─────────
TYPES3_DE = {
"sein": ([], "p|sein · Präsens|ich=bin;du=bist;er / sie / es=ist;wir=sind;ihr=seid;sie / Sie=sind|0"),
"haben": ([], "p|haben · Präsens|ich=habe;du=hast;er / sie / es=hat;wir=haben;ihr=habt;sie / Sie=haben|0"),
"praesens": ([], "p|arbeiten · Präsens|ich=arbeite;du=arbeitest;er / sie / es=arbeitet;wir=arbeiten;ihr=arbeitet;sie / Sie=arbeiten|2"),
"vokalwechsel": ([], "p|fahren · Präsens|ich=fahre;du=fährst;er / sie / es=fährt;wir=fahren;ihr=fahrt;sie / Sie=fahren|0\np|nehmen · Präsens|ich=nehme;du=nimmst;er / sie / es=nimmt;wir=nehmen;ihr=nehmt|5"),
"modal": ([], "p|können · Präsens|ich=kann;du=kannst;er / sie / es=kann;wir=können;ihr=könnt;sie / Sie=können|1\np|müssen · Präsens|ich=muss;du=musst;er / sie / es=muss;wir=müssen;ihr=müsst|1"),
"possessiv": ([], "p|mein · Nominativ|der Bruder=mein Bruder;die Schwester=meine Schwester;das Kind=mein Kind;die Eltern=meine Eltern|1"),
"akkusativ": ([], "p|Akkusativ|der Mann=den Mann;die Frau=die Frau;das Kind=das Kind;ein Mann=einen Mann;eine Frau=eine Frau;ein Kind=ein Kind|0"),
"dativ": ([], "p|Dativ|der Mann=dem Mann;die Frau=der Frau;das Kind=dem Kind;die Kinder=den Kindern|1"),
"pronomen": ([], "p|Personalpronomen|ich · Akk.=mich;ich · Dat.=mir;du · Akk.=dich;du · Dat.=dir;er · Akk.=ihn;er · Dat.=ihm;sie · Dat.=ihr|0"),
"reflexiv": ([], "p|sich freuen|ich freue=mich;du freust=dich;er freut=sich;wir freuen=uns;ihr freut=euch|0"),
"war_hatte": ([], "p|sein · Präteritum|ich=war;du=warst;er / sie / es=war;wir=waren;ihr=wart|0\np|können · Präteritum|ich=konnte;du=konntest;er / sie / es=konnte;wir=konnten|2"),
"perfekt": ([], "p|Partizip II|machen=gemacht;gehen=gegangen;kaufen=gekauft;lesen=gelesen;studieren=studiert;aufstehen=aufgestanden;bringen=gebracht|2"),
"praeteritum": ([], "p|Präteritum · er / sie / es|gehen=ging;kommen=kam;sehen=sah;finden=fand;schreiben=schrieb;denken=dachte;arbeiten=arbeitete|1"),
"komparativ": ([], "p|Komparativ · Superlativ|gut · Komp.=besser;gut · Sup.=am besten;viel · Komp.=mehr;alt · Komp.=älter;hoch · Komp.=höher;nah · Sup.=am nächsten|3"),
"adj_ein": ([], "p|gut nach ein / mein · Nominativ|ein … Mann=guter;eine … Frau=gute;ein … Kind=gutes;meine … Kinder=guten|0"),
"adj_der": ([], "p|neu nach der / die / das|der … Mann · Nom.=neue;den … Mann · Akk.=neuen;der … Frau · Dat.=neuen;das … Kind · Nom.=neue;den … Kindern · Dat.=neuen|2"),
"imperativ": ([], "p|Imperativ|kommen · du=Komm!;kommen · ihr=Kommt!;kommen · Sie=Kommen Sie!;sein · du=Sei!;nehmen · du=Nimm!|0"),
"futur": ([], "p|werden · Präsens|ich=werde;du=wirst;er / sie / es=wird;wir=werden;ihr=werdet|0"),
"relativ": ([], "p|Relativpronomen|m · Nom.=der;m · Akk.=den;m · Dat.=dem;f · Dat.=der;n · Gen.=dessen;Pl. · Dat.=denen|0"),
"genitiv": ([], "p|Genitiv|der Mann=des Mannes;die Frau=der Frau;das Kind=des Kindes;der Kollege=des Kollegen;die Kinder=der Kinder|0"),
"konj2": ([], "p|Konjunktiv II · ich|sein=wäre;haben=hätte;können=könnte;wissen=wüsste;kommen=käme/würde kommen|1"),
"konj1": ([], "p|Konjunktiv I · er / sie / es|sein=sei;haben=habe;kommen=komme;können=könne;wissen=wisse;werden=werde|0"),
"n_dekl": ([], "p|der Kollege|Nom.=der Kollege;Akk.=den Kollegen;Dat.=dem Kollegen;Gen.=des Kollegen|0"),
}


# Шкала времени (w) и цепочки (f) — 02.12, вечер. w|предложение|события по порядку времени|грань; f|исходное|команда=эталон / эталон;…|грань
TYPES4_DE = {
"plusquam": ([], """w|Er ging spazieren, nachdem er gegessen hatte.|er isst;er geht spazieren|2
w|Als ich am Bahnhof ankam, war der Zug schon abgefahren.|der Zug fährt ab;ich komme am Bahnhof an|3
w|Bevor wir ins Kino gingen, hatten wir Pizza gegessen.|wir essen Pizza;wir gehen ins Kino|5
w|Sobald sie die Nachricht gelesen hatte, rief sie mich an.|sie liest die Nachricht;sie ruft mich an|8
w|Ich feiere, nachdem ich die Prüfung bestanden habe.|ich bestehe die Prüfung;ich feiere|4
f|Ich esse. Dann gehe ich spazieren.|{Соедини: Nachdem ich gegessen habe, …||З'єднай: Nachdem ich gegessen habe, …}=Nachdem ich gegessen habe, gehe ich spazieren.;{Всё в прошлое: Nachdem ich gegessen hatte, …||Усе в минуле: Nachdem ich gegessen hatte, …}=Nachdem ich gegessen hatte, ging ich spazieren.|4"""),
"futur": ([], """w|Wenn du kommst, werde ich schon gekocht haben.|ich koche;du kommst|5
w|Bis Freitag wird er die Arbeit beendet haben.|er beendet die Arbeit;es ist Freitag|5
f|Ich mache es morgen.|Futur I=Ich werde es morgen machen. / Morgen werde ich es machen.;{Добавь müssen||Додай müssen}=Ich werde es morgen machen müssen. / Morgen werde ich es machen müssen.|7"""),
"wenn_als": ([], """w|Als ich nach Hause kam, schlief mein Sohn schon.|mein Sohn schläft ein;ich komme nach Hause|0
w|Als das Telefon klingelte, stand ich auf.|das Telefon klingelt;ich stehe auf|0"""),
"weil": ([], """w|Bevor du gehst, mach bitte das Licht aus.|du machst das Licht aus;du gehst|6
w|Seit ich in Wien wohne, spreche ich jeden Tag Deutsch.|ich ziehe nach Wien;ich spreche jeden Tag Deutsch|6
f|Ich bin krank. Ich bleibe zu Hause.|{Соедини через weil||З'єднай через weil}=Ich bleibe zu Hause, weil ich krank bin.;{Начни с Weil||Почни з Weil}=Weil ich krank bin, bleibe ich zu Hause.;{Скажи через deshalb||Скажи через deshalb}=Ich bin krank, deshalb bleibe ich zu Hause. / Ich bin krank. Deshalb bleibe ich zu Hause.|2"""),
"nominal": ([], """w|Nach dem Essen machen wir einen Spaziergang.|wir essen;wir machen einen Spaziergang|1
w|Vor der Abfahrt kaufen wir Wasser.|wir kaufen Wasser;der Zug fährt ab|1"""),
"zu_inf": ([], """w|Ich bin froh, dich gesehen zu haben.|ich sehe dich;ich bin froh|7"""),
"konj2_verg": ([], """w|Wenn ich gestern nicht so lange gefeiert hätte, wäre ich jetzt nicht so müde.|ich feiere lange (gestern);ich bin müde (jetzt)|6
f|Wenn ich Zeit hätte, würde ich kommen.|{В прошлое||У минуле}=Wenn ich Zeit gehabt hätte, wäre ich gekommen.;{Без wenn||Без wenn}=Hätte ich Zeit gehabt, wäre ich gekommen.|8"""),
"perfekt": ([], """w|Ich bin müde, weil ich schlecht geschlafen habe.|ich schlafe schlecht;ich bin müde|9
f|Ich kaufe ein Buch.|Perfekt=Ich habe ein Buch gekauft.;{Начни с «Gestern»||Почни з «Gestern»}=Gestern habe ich ein Buch gekauft.;{Начни: Ich bin froh, weil …||Почни: Ich bin froh, weil …}=Ich bin froh, weil ich gestern ein Buch gekauft habe.|9
f|Wir fahren nach Wien.|Perfekt=Wir sind nach Wien gefahren.;{Начни с «Letztes Jahr»||Почни з «Letztes Jahr»}=Letztes Jahr sind wir nach Wien gefahren.;{Добавь müssen||Додай müssen}=Letztes Jahr haben wir nach Wien fahren müssen.|8"""),
"praeteritum": ([], """f|Ich gehe nach Hause.|Präteritum=Ich ging nach Hause.;{Скажи про er||Скажи про er}=Er ging nach Hause.;{Скажи про wir||Скажи про wir}=Wir gingen nach Hause.|1
f|Ich denke an dich.|Präteritum=Ich dachte an dich.;{Скажи про du||Скажи про du}=Du dachtest an mich.|2"""),
"trennbar": ([], """f|Ich stehe um sechs auf.|{Добавь muss||Додай muss}=Ich muss um sechs aufstehen.;{Начни с «Morgen»||Почни з «Morgen»}=Morgen muss ich um sechs aufstehen.;{Начни: Ich gehe früh schlafen, weil …||Почни: Ich gehe früh schlafen, weil …}=Ich gehe früh schlafen, weil ich morgen um sechs aufstehen muss.|1"""),
"modal": ([], """f|Ich arbeite heute.|{Добавь müssen||Додай müssen}=Ich muss heute arbeiten.;{Отрицание: «не нужно»||Заперечення: «не треба»}=Ich muss heute nicht arbeiten.;{Скажи то же с brauchen … zu||Скажи те саме з brauchen … zu}=Ich brauche heute nicht zu arbeiten.|6"""),
"passiv": ([], """f|Man baut hier ein Haus.|Passiv=Hier wird ein Haus gebaut. / Ein Haus wird hier gebaut.;Präteritum=Hier wurde ein Haus gebaut. / Ein Haus wurde hier gebaut.;{Начни: Ich weiß, dass …||Почни: Ich weiß, dass …}=Ich weiß, dass hier ein Haus gebaut wurde.|8
f|Der Arzt untersucht den Patienten.|Passiv=Der Patient wird vom Arzt untersucht. / Der Patient wird von dem Arzt untersucht.;Präteritum=Der Patient wurde vom Arzt untersucht. / Der Patient wurde von dem Arzt untersucht.;{Без «vom Arzt»||Без «vom Arzt»}=Der Patient wurde untersucht.|2"""),
"indirekt": ([], """f|Wo wohnt er?|{Начни: Weißt du, …||Почни: Weißt du, …}=Weißt du, wo er wohnt?;{Начни: Ich weiß nicht, …||Почни: Ich weiß nicht, …}=Ich weiß nicht, wo er wohnt.|8
f|Kommt sie morgen?|{Начни: Weißt du, …||Почни: Weißt du, …}=Weißt du, ob sie morgen kommt?;{Добавь können||Додай können}=Weißt du, ob sie morgen kommen kann?|5"""),
"konj2": ([], """f|Ich habe Zeit. Ich komme.|{Соедини: Wenn …, …||З'єднай: Wenn …, …}=Wenn ich Zeit habe, komme ich.;Konjunktiv II=Wenn ich Zeit hätte, würde ich kommen. / Wenn ich Zeit hätte, käme ich.;{Без wenn||Без wenn}=Hätte ich Zeit, würde ich kommen. / Hätte ich Zeit, käme ich.|7"""),
"relativ": ([], """f|Das ist der Mann. Er wohnt hier.|{Соедини через der||З'єднай через der}=Das ist der Mann, der hier wohnt.;{Начни: Ich kenne den Mann …||Почни: Ich kenne den Mann …}=Ich kenne den Mann, der hier wohnt.;{Начни: Ich helfe dem Mann …||Почни: Ich helfe dem Mann …}=Ich helfe dem Mann, der hier wohnt.|0
f|Das ist die Frau. Ich habe ihr geholfen.|{Соедини||З'єднай}=Das ist die Frau, der ich geholfen habe.;{Сделай вопрос: Kennst du …?||Зроби питання: Kennst du …?}=Kennst du die Frau, der ich geholfen habe?|2"""),
"negation": ([], """f|Ich habe Zeit.|{Отрицание||Заперечення}=Ich habe keine Zeit.;{«ещё нет»||«ще немає»}=Ich habe noch keine Zeit.;{«больше нет»||«більше немає»}=Ich habe keine Zeit mehr.|5"""),
}


def merge(drill):
    """дописывает грани и задания из PLUS_DE, затем TYPES_DE к DRILL_DE; «+N» → номер новой грани"""
    for plus in (PLUS_DE, TYPES_DE, TYPES2_DE, TYPES3_DE, TYPES4_DE):
        for tid, (facets, src) in plus.items():
            old_f, old_s = drill[tid]
            n = len(old_f)
            lines = []
            for ln in src.strip().splitlines():
                p = re.split(r"\|(?![^{}]*\})", ln)   # «|» внутри {ru||uk} не делит строку
                k = {"o": 3, "s": 3, "l": 3, "u": 3, "p": 3, "w": 3, "f": 3, "q": 2}.get(p[0], 4)   # где в строке номер грани
                if p[k].startswith("+"):
                    p[k] = str(n + int(p[k][1:]))
                lines.append("|".join(p))
            drill[tid] = (list(old_f) + list(facets), old_s.rstrip() + "\n" + "\n".join(lines))
