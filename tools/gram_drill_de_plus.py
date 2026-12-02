# -*- coding: utf-8 -*-
"""Дополнение к Тренировке (немецкий): новые грани и исключения, задания к ним (план — claude/ПЛАН_грамматика_грани.md).
PLUS_DE[id] = (новые грани, строки заданий). Формат строк — как в gram_drill_de.py; грань: число — прежняя грань темы,
«+N» — N-я новая грань из этого файла. Подключается в конце gram_drill_de.py (merge)."""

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
o|Wie lange|wohnst du schon hier?|+4|wohnst du hier schon?"""),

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
e|Wir haben heute zwei Thema.|Thema|Themen|+5"""),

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
e|Wen wohnt hier?|Wen|Wer|+4"""),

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
o|Das|ist überhaupt nicht schwer.|+6"""),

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
o|Wir|verkaufen unser Auto.|+5"""),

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
e|Er mögt keinen Fisch.|mögt|mag|+4"""),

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
o|Wir|treffen uns gegen acht.|+6"""),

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


def merge(drill):
    """дописывает грани и задания из PLUS_DE к DRILL_DE; «+N» → номер новой грани"""
    for tid, (facets, src) in PLUS_DE.items():
        old_f, old_s = drill[tid]
        n = len(old_f)
        lines = []
        for ln in src.strip().splitlines():
            p = ln.split("|")
            k = 3 if p[0] == "o" else 4
            if p[k].startswith("+"):
                p[k] = str(n + int(p[k][1:]))
            lines.append("|".join(p))
        drill[tid] = (list(old_f) + list(facets), old_s.rstrip() + "\n" + "\n".join(lines))
