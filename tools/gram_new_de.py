# -*- coding: utf-8 -*-
"""Грамматика DE: новые темы (план, раздел 5). Темы — как в gram_more.py (T), тренировки — как в gram_drill_de.py.
Подключаются в конце gram_more.py (NEW_DE) и gram_drill_de.py (NEW_DRILL_DE)."""


def T(id, lv, t, ru, uk, cast, lines, table, quiz):
    return dict(id=id, lv=lv, t=t, ru=ru, uk=uk, cast=cast, lines=lines, table=table, quiz=quiz)


NEW_DE = [
 T("zahlen", "A1", "einundzwanzig, der dritte, am 3. Mai", "Числа, порядковые, даты", "Числа, порядкові, дати", ["irina", "danya"],
   [[1, "Как сказать 21?", "Як сказати 21?"],
    [0, "Сначала единицы, потом und и десятки — одним словом.", "Спочатку одиниці, потім und і десятки — одним словом.", "*einundzwanzig*, *siebenundvierzig*, *neunundneunzig*"],
    [0, "Порядковые: до 19 добавляем -te, с 20 — -ste. Исключения: erste, dritte, siebte.", "Порядкові: до 19 додаємо -te, з 20 — -ste. Винятки: erste, dritte, siebte.", "der *zweite*, der *dritte*, der *zwanzigste*"],
    [1, "А годы?", "А роки?"],
    [0, "До 2000 — сотнями: 1990 = neunzehnhundertneunzig. И без in: просто «1990» или «im Jahr 1990».", "До 2000 — сотнями: 1990 = neunzehnhundertneunzig. І без in: просто «1990» або «im Jahr 1990».", "Ich bin *1990* geboren. *Im Jahr 2020* war ich in Wien."]],
   [["21–99", "einundzwanzig · zweiunddreißig · siebenundsechzig"], ["100 · 1000", "(ein)hundert · (ein)tausend · zweihundertfünf"],
    ["1.–19.", "erste · zweite · dritte · vierte · siebte · achte · neunzehnte"], ["20. …", "zwanzigste · einunddreißigste · hundertste"],
    ["{дата||дата}", "Heute ist der 3. Mai. · am 3. Mai · vom 3. bis 5. Mai"], ["{год||рік}", "1990 = neunzehnhundertneunzig · 2025 = zweitausendfünfundzwanzig"],
    ["{цена||ціна}", "3,50 € = drei Euro fünfzig · 1.500 = tausendfünfhundert"]],
   [["45 = ___", ["vierzigfünf", "fünfundvierzig", "fünfvierzig"], 1, "единицы + und + десятки", "одиниці + und + десятки"],
    ["Heute ist der ___ Mai. (3.)", ["dritte", "dreite", "dreiste"], 0, "3. → dritte (исключение)", "3. → dritte (виняток)"],
    ["Ich habe ___ 7. Juni Geburtstag.", ["im", "am", "um"], 1, "дата → am", "дата → am"],
    ["Er ist ___ geboren.", ["in 1995", "1995", "am 1995"], 1, "год без in: 1995 или im Jahr 1995", "рік без in: 1995 або im Jahr 1995"],
    ["Das ist mein ___ Kurs. (20.)", ["zwanzigter", "zwanzigster", "zwanzigte"], 1, "с 20 → -ste: zwanzigster", "з 20 → -ste: zwanzigster"]]),

 T("wortstellung", "A2", "Heute gehe ich … · TeKaMoLo", "Порядок слов в предложении", "Порядок слів у реченні", ["nika", "igor"],
   [[1, "Почему «Heute gehe ich», а не «Heute ich gehe»?", "Чому «Heute gehe ich», а не «Heute ich gehe»?"],
    [0, "Глагол всегда на втором месте. Если первым стоит не подлежащее, подлежащее идёт после глагола.", "Дієслово завжди на другому місці. Якщо першим стоїть не підмет, підмет іде після дієслова.", "*Heute gehe ich* ins Kino. *Am Montag habe ich* Deutsch."],
    [0, "Второй глагол или приставка — в самом конце: это рамка.", "Друге дієслово або префікс — у самому кінці: це рамка.", "Ich *kann* heute nicht *kommen*. Der Zug *fährt* um acht *ab*."],
    [1, "А в каком порядке время, причина, способ и место?", "А в якому порядку час, причина, спосіб і місце?"],
    [0, "Обычно: когда — почему — как — где (TeKaMoLo).", "Зазвичай: коли — чому — як — де (TeKaMoLo).", "Ich fahre *morgen wegen der Arbeit mit dem Zug nach Berlin*."]],
   [["Verb = 2", "Heute gehe ich ins Kino. · Ich gehe heute ins Kino."], ["{рамка||рамка}", "Ich kann heute nicht kommen. · Ich habe gestern gearbeitet."],
    ["Verb = 1", "Kommst du morgen? · Komm bitte!"], ["TeKaMoLo", "morgen · wegen der Arbeit · mit dem Zug · nach Berlin"],
    ["Dat. + Akk.", "Ich gebe dem Kind den Ball. · Ich gebe ihn dem Kind. · Ich gebe ihn ihm."], ["Position 0", "und · aber · oder · denn · sondern + ich gehe"]],
   [["Am Sonntag ___ ins Kino.", ["wir gehen", "gehen wir", "gehen"], 1, "глагол на 2-м месте → gehen wir", "дієслово на 2-му місці → gehen wir"],
    ["Ich fahre ___ nach Wien.", ["mit dem Zug morgen", "morgen mit dem Zug", "nach morgen mit dem Zug"], 1, "сначала когда, потом как", "спочатку коли, потім як"],
    ["Ich gebe ___.", ["ihm es", "es ihm", "es dem"], 1, "два местоимения: Akk. перед Dat. → es ihm", "два займенники: Akk. перед Dat. → es ihm"],
    ["Ich bin müde, ___ ich gehe nicht ins Bett.", ["deshalb", "aber", "dann"], 1, "aber — позиция 0, после него ich gehe", "aber — позиція 0, після нього ich gehe"],
    ["___ du morgen Zeit?", ["Hast", "Du hast", "Haben"], 0, "вопрос без W-слова: глагол на 1-м месте", "питання без W-слова: дієслово на 1-му місці"]]),

 T("dieser", "A2", "dieser, jeder, welcher", "Этот, каждый, какой: dieser, jeder, welcher", "Цей, кожен, який: dieser, jeder, welcher", ["rosa", "amir"],
   [[1, "Как сказать «этот стол», «эта книга»?", "Як сказати «цей стіл», «ця книжка»?"],
    [0, "dieser меняется как der: dieser Tisch, diese Tasche, dieses Buch.", "dieser змінюється як der: dieser Tisch, diese Tasche, dieses Buch.", "*Dieser* Tisch ist neu. Ich nehme *diese* Tasche."],
    [0, "Так же jeder (каждый) и welcher? (какой?).", "Так само jeder (кожен) і welcher? (який?).", "*Jeden* Tag lerne ich. *Welches* Kleid gefällt dir?"],
    [1, "А «каждые дети»?", "А «кожні діти»?"],
    [0, "jeder — только в единственном. Во множественном — alle.", "jeder — тільки в однині. У множині — alle.", "*Jedes* Kind bekommt ein Eis. *Alle* Kinder sind da."]],
   [["", "m", "f", "n", "Pl."], ["Nom.", "dieser", "diese", "dieses", "diese"], ["Akk.", "diesen", "diese", "dieses", "diese"],
    ["Dat.", "diesem", "dieser", "diesem", "diesen"], ["Gen.", "dieses", "dieser", "dieses", "dieser"], ["jeder", "jeder", "jede", "jedes", "alle"]],
   [["___ Mantel ist zu teuer.", ["Diese", "Dieser", "Dieses"], 1, "der Mantel → dieser", "der Mantel → dieser"],
    ["Ich kaufe ___ Pullover.", ["dieser", "diesen", "diesem"], 1, "Akk. m → diesen", "Akk. m → diesen"],
    ["___ Tag gehe ich spazieren.", ["Jeder", "Jeden", "Jedem"], 1, "когда? (Akk.) → jeden Tag", "коли? (Akk.) → jeden Tag"],
    ["___ Bus fährt zum Bahnhof?", ["Welcher", "Welche", "Welches"], 0, "der Bus → welcher", "der Bus → welcher"],
    ["___ Studenten haben die Prüfung bestanden.", ["Jeder", "Jede", "Alle"], 2, "мн. ч. → alle", "множина → alle"]]),

 T("hin_her", "A2", "Komm her! Geh hin! Wo gehst du hin?", "hin и her: куда движение", "hin і her: куди рух", ["vitya", "lyuda"],
   [[1, "Почему «Komm her!», но «Geh hin!»?", "Чому «Komm her!», але «Geh hin!»?"],
    [0, "her — к говорящему, hin — от говорящего.", "her — до того, хто говорить, hin — від того, хто говорить.", "Komm *her*! Geh *hin*!"],
    [0, "Поэтому вопросы: wohin? (куда?) и woher? (откуда?). В разговоре их часто разрывают.", "Тому питання: wohin? (куди?) і woher? (звідки?). У розмові їх часто розривають.", "*Wo* gehst du *hin*? *Wo* kommst du *her*?"],
    [1, "А herein, hinaus?", "А herein, hinaus?"],
    [0, "Это тоже направление: herein — внутрь ко мне, hinaus — наружу от меня. В разговоре просто rein, raus.", "Це теж напрямок: herein — всередину до мене, hinaus — назовні від мене. У розмові просто rein, raus.", "*Herein*! Geh bitte *raus*! Komm *runter*!"]],
   [["her → {к говорящему||до мовця}", "Komm her! · herein · heraus · herauf · herunter"], ["hin → {от говорящего||від мовця}", "Geh hin! · hinein · hinaus · hinauf · hinunter"],
    ["wohin? · woher?", "Wo gehst du hin? · Wo kommst du her?"], ["{разговорно||розмовно}", "rein · raus · rauf · runter · rüber"],
    ["hin und …", "hin und her · hin und zurück · hin und wieder"]],
   [["Komm bitte ___!", ["hin", "her", "hinaus"], 1, "ко мне → her", "до мене → her"],
    ["___ fährst du im Urlaub?", ["Woher", "Wohin", "Wo"], 1, "куда? → wohin", "куди? → wohin"],
    ["Es klopft. — ___!", ["Hinein", "Herein", "Hinaus"], 1, "заходите ко мне → herein", "заходьте до мене → herein"],
    ["Wo kommst du ___?", ["hin", "her", "an"], 1, "откуда → wo … her", "звідки → wo … her"],
    ["Ich bin oben auf dem Turm und rufe: «Komm ___!»", ["herauf", "hinauf", "herunter"], 0, "снизу ко мне наверх → herauf", "знизу до мене нагору → herauf"]]),

 T("lassen", "B1", "Ich lasse das Auto reparieren. Lass mich!", "Глагол lassen", "Дієслово lassen", ["amir", "nika"],
   [[1, "Что значит «Ich lasse mein Auto reparieren»?", "Що означає «Ich lasse mein Auto reparieren»?"],
    [0, "Я не ремонтирую сам — мне ремонтируют. lassen + инфинитив = поручить кому-то.", "Я не ремонтую сам — мені ремонтують. lassen + інфінітив = доручити комусь.", "Ich *lasse* mir die Haare *schneiden*."],
    [0, "Второе значение — разрешать, не мешать.", "Друге значення — дозволяти, не заважати.", "*Lass* mich *schlafen*! Meine Eltern *lassen* mich nicht allein *fahren*."],
    [1, "А в Perfekt?", "А в Perfekt?"],
    [0, "С инфинитивом — два инфинитива: habe … reparieren lassen. Без инфинитива — gelassen.", "З інфінітивом — два інфінітиви: habe … reparieren lassen. Без інфінітива — gelassen.", "Ich *habe* das Auto *reparieren lassen*. Ich *habe* den Schlüssel zu Hause *gelassen*."]],
   [["{поручить||доручити}", "Ich lasse das Auto reparieren."], ["{разрешить||дозволити}", "Lass mich gehen! · Sie lassen uns spielen."],
    ["{оставить||залишити}", "Ich lasse die Jacke hier. · Lass das!"], ["Lass uns …", "Lass uns gehen! = {давай пойдём||ходімо}"],
    ["Perfekt", "habe … machen lassen · habe … gelassen"], ["sich lassen", "Das lässt sich machen. = {это можно сделать||це можна зробити}"],
    ["Präsens", "ich lasse · du lässt · er lässt · ihr lasst"]],
   [["Ich ___ meine Haare schneiden.", ["lasse", "lässt", "lassen"], 0, "ich → lasse", "ich → lasse"],
    ["Er ___ sein Fahrrad reparieren.", ["lasst", "lässt", "lässe"], 1, "er → lässt", "er → lässt"],
    ["Ich habe das Auto waschen ___.", ["gelassen", "lassen", "lässt"], 1, "с инфинитивом → lassen (не gelassen)", "з інфінітивом → lassen (не gelassen)"],
    ["Anna, ___ uns ins Kino gehen!", ["lass", "lasst", "lassen"], 0, "одному человеку → lass uns", "одній людині → lass uns"],
    ["Das Fenster ___ sich nicht öffnen.", ["lasst", "lässt", "lassen"], 1, "es → lässt: его нельзя открыть", "es → lässt: його не можна відкрити"]]),

 T("folge", "B1", "sodass · so …, dass · deshalb", "Следствие: так что, поэтому", "Наслідок: тож, тому", ["danya", "rosa"],
   [[1, "Как сказать «шёл дождь, так что мы остались дома»?", "Як сказати «йшов дощ, тож ми залишилися вдома»?"],
    [0, "sodass — придаточное, глагол в конце.", "sodass — підрядне, дієслово в кінці.", "Es regnete, *sodass* wir zu Hause *blieben*."],
    [0, "Чтобы подчеркнуть «так сильно, что» — so + прилагательное …, dass.", "Щоб підкреслити «так сильно, що» — so + прикметник …, dass.", "Es regnete *so stark, dass* wir zu Hause blieben."],
    [1, "А deshalb?", "А deshalb?"],
    [0, "deshalb, deswegen, daher, darum — наречия: стоят на 1-м месте, сразу за ними глагол.", "deshalb, deswegen, daher, darum — прислівники: стоять на 1-му місці, одразу за ними дієслово.", "Es regnete. *Deshalb blieben* wir zu Hause."]],
   [["sodass / so dass", "…, sodass wir zu Hause blieben. ({глагол в конце||дієслово в кінці})"], ["so + Adj. …, dass", "Er war so müde, dass er sofort einschlief."],
    ["so viel · so ein …, dass", "Es war so ein Lärm, dass ich nichts hörte."], ["deshalb · deswegen · daher · darum", "Deshalb blieben wir zu Hause. ({глагол сразу после||дієслово одразу після})"],
    ["also · folglich", "Er war krank, also kam er nicht."], ["zu …, um … zu", "Er ist zu jung, um Auto zu fahren."]],
   [["Er war krank, ___ er nicht kommen konnte.", ["deshalb", "sodass", "so"], 1, "глагол в конце → sodass", "дієслово в кінці → sodass"],
    ["Der Film war ___ langweilig, dass ich eingeschlafen bin.", ["sodass", "so", "zu"], 1, "so + прилаг. …, dass", "so + прикм. …, dass"],
    ["Ich habe kein Geld. ___ kaufe ich nichts.", ["Sodass", "Deshalb", "Weil"], 1, "дальше глагол на 2-м месте → Deshalb", "далі дієслово на 2-му місці → Deshalb"],
    ["Es war kalt, deshalb ___.", ["wir trugen Jacken", "trugen wir Jacken", "wir Jacken trugen"], 1, "deshalb → сразу глагол", "deshalb → одразу дієслово"],
    ["Der Koffer ist ___ schwer, um ihn allein zu tragen.", ["so", "zu", "sehr"], 1, "zu …, um … zu = слишком …, чтобы", "zu …, um … zu = занадто …, щоб"]]),
]


NEW_DRILL_DE = {
"zahlen": ([
  ("einundzwanzig", "21–99: сначала единицы, потом und и десятки — одним словом.", "21–99: спочатку одиниці, потім und і десятки — одним словом."),
  ("eins · ein Uhr · einund-", "Счёт: eins; перед словом: ein (ein Uhr, ein Euro); в числах: einundzwanzig, hunderteins.", "Лічба: eins; перед словом: ein (ein Uhr, ein Euro); у числах: einundzwanzig, hunderteins."),
  ("sechzehn · siebzig · dreißig", "Особые формы: sechzehn, sechzig (без s), siebzehn, siebzig (без en), dreißig (с ß).", "Особливі форми: sechzehn, sechzig (без s), siebzehn, siebzig (без en), dreißig (з ß)."),
  ("hundert · tausend", "100 = (ein)hundert, 1000 = (ein)tausend; всё число — одно слово: zweihundertdreißig.", "100 = (ein)hundert, 1000 = (ein)tausend; усе число — одне слово: zweihundertdreißig."),
  ("der zweite · der dritte", "Порядковые до 19: -te; особые: erste, dritte, siebte, achte (одно t).", "Порядкові до 19: -te; особливі: erste, dritte, siebte, achte (одне t)."),
  ("der zwanzigste", "С 20: -ste: zwanzigste, einunddreißigste, hundertste.", "З 20: -ste: zwanzigste, einunddreißigste, hundertste."),
  ("der 3. Mai · am 3. Mai", "Дата: Heute ist der dritte Mai; когда? — am dritten Mai. Точка после цифры = порядковое.", "Дата: Heute ist der dritte Mai; коли? — am dritten Mai. Крапка після цифри = порядкове."),
  ("1990 · im Jahr 1990", "Годы до 2000 — сотнями: neunzehnhundert…; без in: «1990» или «im Jahr 1990».", "Роки до 2000 — сотнями: neunzehnhundert…; без in: «1990» або «im Jahr 1990»."),
  ("3,50 € · 1.500", "Цены: 3,50 € = drei Euro fünfzig; запятая — дробь, точка или пробел — тысячи.", "Ціни: 3,50 € = drei Euro fünfzig; кома — дріб, крапка або пробіл — тисячі.")], """
g|Mein Opa ist ___ Jahre alt.|vierundachtzig|84|0
g|Das Buch kostet ___ Euro.|neunundzwanzig|29|0
g|Unsere Lehrerin ist ___ Jahre alt.|dreiundvierzig|43|0
e|Ich bin zwanzigsieben Jahre alt.|zwanzigsieben|siebenundzwanzig|0
o|Meine Mutter|ist zweiundfünfzig Jahre alt.|0
q|25=fünfundzwanzig;52=zweiundfünfzig;38=achtunddreißig;83=dreiundachtzig|0
u|{Мне 34 года.||Мені 34 роки.}|Ich bin vierunddreißig Jahre alt.;Ich bin 34 Jahre alt.;Ich bin vierunddreißig.;Ich bin 34.|0
g|Der Bus Nummer ___ fährt zum Bahnhof.|eins|1|1
g|Es ist ___ Uhr.|ein|1|1
g|In unserer Gruppe sind ___ Leute.|einundzwanzig|21|1
e|Wir haben einsundzwanzig Stühle.|einsundzwanzig|einundzwanzig|1
e|Es ist eins Uhr.|eins|ein|1
x|{Где правильно?||Де правильно?}|einundzwanzig;einsundzwanzig;hunderteins;ein Uhr;eins Uhr;Nummer eins|0,2,3,5|1
m|Es ist eins.|Es ist ein Uhr.|12|1
g|Mein Vater ist ___ Jahre alt.|sechzig|60|2
g|Im Bus sitzen ___ Leute.|siebzehn|17|2
g|Der Monat hat ___ Tage.|dreißig|30|2
e|Wir sind sechszehn Personen.|sechszehn|sechzehn|2
e|Er ist siebenzig Jahre alt.|siebenzig|siebzig|2
s|{правильно||правильно};{ошибка||помилка}|sechzehn:0;sechszehn:1;siebzig:0;siebenzig:1;dreißig:0;dreizig:1|2
g|Das Fahrrad kostet ___ Euro.|dreihundertfünfzig|350|3
g|Die Stadt hat ___ Einwohner.|zwölftausend|12 000|3
g|Das Zimmer kostet ___ Euro im Monat.|vierhundertachtzig|480|3
q|100=hundert;250=zweihundertfünfzig;1000=tausend;101=hunderteins|3
u|{Билет стоит 120 евро.||Квиток коштує 120 євро.}|Das Ticket kostet hundertzwanzig Euro.;Das Ticket kostet einhundertzwanzig Euro.;Die Fahrkarte kostet hundertzwanzig Euro.;Das Ticket kostet 120 Euro.;Die Fahrkarte kostet 120 Euro.|3
m|Das kostet einhundert Euro.|Das kostet hundert Euro.|12|3
d|Wie viel kostet die Jacke?|Hundertneunzig Euro.;Neunzighundert Euro.;Hundert und neunzig Komma Euro.|0|3
g|Heute ist mein ___ Tag im Kurs.|erster|1.|4
g|Wir wohnen im ___ Stock.|dritten|3.|4
g|Das ist ihr ___ Kind.|zweites|2.|4
g|Nimm die ___ Straße links.|siebte|7.|4
e|Er wohnt im dreiten Stock.|dreiten|dritten|4
e|Sie wohnt im achtten Stock.|achtten|achten|4
p|{Порядковые||Порядкові}|1.=erste;2.=zweite;3.=dritte;7.=siebte;8.=achte;20.=zwanzigste|4
g|Morgen feiern wir unseren ___ Hochzeitstag.|zwanzigsten|20.|5
g|Das ist schon das ___ Mal!|hundertste|100.|5
e|Heute ist ihr zwanzigter Geburtstag.|zwanzigter|zwanzigster|5
s|-te;-ste|2.:0;20.:1;3.:0;30.:1;19.:0;100.:1;7.:0;21.:1|5
m|Heute ist der zwanzigte Mai.|Heute ist der zwanzigste Mai.|2|5
g|Heute ist der ___ Oktober.|zweite|2.|6
g|Ich habe am ___ März Geburtstag.|fünften|5.|6
g|Der Kurs beginnt ___ 1. September.|am|—|6
g|Wir sind vom 3. ___ 10. Juli im Urlaub.|bis/bis zum|—|6
e|Ich habe im 3. Mai Geburtstag.|im|am|6
d|Der Wievielte ist heute?|Heute ist der vierte.;Heute ist vier.;Heute ist am vierten.|0|6
d|Wann hast du Geburtstag?|Am zwölften April.;Im zwölften April.;Um zwölf April.|0|6
k|Heute ist 3. Juni.|der|2|6
u|{Мой день рождения 8 марта.||Мій день народження 8 березня.}|Ich habe am achten März Geburtstag.;Ich habe am 8. März Geburtstag.;Mein Geburtstag ist am achten März.;Mein Geburtstag ist am 8. März.|6
l|Ich heiße Marta und bin ___ (25) Jahre alt. Ich habe am ___ (3.) Mai Geburtstag. Ich bin im Jahr ___ (2000) geboren.|fünfundzwanzig;dritten;zweitausend|6
g|Die Mauer ist ___ gefallen.|neunzehnhundertneunundachtzig|1989|7
g|Ich bin ___ Jahr 2010 nach Deutschland gekommen.|im|—|7
e|Wir sind in 2019 umgezogen.|in|—|7
x|{Как можно сказать?||Як можна сказати?}|Ich bin 1990 geboren.;Ich bin im Jahr 1990 geboren.;Ich bin in 1990 geboren.;Ich bin am 1990 geboren.|0,1|7
q|1990=neunzehnhundertneunzig;2008=zweitausendacht;1848=achtzehnhundertachtundvierzig;2024=zweitausendvierundzwanzig|7
m|Er ist 2001 geboren.|Er ist in 2001 geboren.|1|7
g|Der Kaffee kostet 2,40 €: zwei Euro ___.|vierzig|—|8
g|Die Milch kostet 1,20 €: ___ Euro zwanzig.|ein|—|8
e|Das kostet eins Euro neunzig.|eins|ein|8
d|Was kostet das Brot?|Drei Euro zwanzig.;Drei Komma zwanzig Euro.;Zwanzig Euro drei.|0|8
x|{Где написано «полторы тысячи»?||Де написано «півтори тисячі»?}|1.500 €;1500 €;1,500 €;1 500 €|0,1,3|8
u|{Кофе стоит 2,50 евро.||Кава коштує 2,50 євро.}|Der Kaffee kostet zwei Euro fünfzig.;Der Kaffee kostet 2,50 Euro.;Der Kaffee kostet 2,50 €.|8"""),

"wortstellung": ([
  ("Verb auf Platz 2", "Спрягаемый глагол — всегда второй элемент предложения.", "Дієслово з особовим закінченням — завжди другий елемент речення."),
  ("Heute gehe ich", "Если на 1-м месте не подлежащее (время, место, объект), подлежащее стоит сразу после глагола.", "Якщо на 1-му місці не підмет (час, місце, додаток), підмет стоїть одразу після дієслова."),
  ("Satzklammer", "Рамка: модальный глагол, haben/sein — на 2-м месте; инфинитив, Partizip, приставка — в конце.", "Рамка: модальне дієслово, haben/sein — на 2-му місці; інфінітив, Partizip, префікс — у кінці."),
  ("Kommst du?", "Вопрос без W-слова и просьба: глагол на 1-м месте.", "Питання без W-слова і прохання: дієслово на 1-му місці."),
  ("TeKaMoLo", "Обстоятельства обычно: когда (temporal) — почему (kausal) — как (modal) — где/куда (lokal).", "Обставини зазвичай: коли (temporal) — чому (kausal) — як (modal) — де/куди (lokal)."),
  ("dem Kind den Ball · es ihm", "Два дополнения: существительные — Dat. перед Akk.; местоимения — Akk. перед Dat.", "Два додатки: іменники — Dat. перед Akk.; займенники — Akk. перед Dat."),
  ("und · aber · denn = Position 0", "und, aber, oder, denn, sondern не занимают места: после них обычный порядок «ich gehe».", "und, aber, oder, denn, sondern не займають місця: після них звичайний порядок «ich gehe»."),
  ("ihn gestern", "Короткие местоимения стоят как можно раньше — сразу после глагола или подлежащего.", "Короткі займенники стоять якомога раніше — одразу після дієслова або підмета.")], """
o|Ich|lerne seit zwei Jahren Deutsch.|0
k|Meine Schwester in München.|wohnt|2|0
m|Ich jeden Tag arbeite.|Ich arbeite jeden Tag.|2|0
x|{Где глагол на правильном месте?||Де дієслово на правильному місці?}|Wir wohnen in Wien.;In Wien wir wohnen.;In Wien wohnen wir.;Wir in Wien wohnen.|0,2|0
u|{Мой брат работает в банке.||Мій брат працює в банку.}|Mein Bruder arbeitet in einer Bank.;Mein Bruder arbeitet bei einer Bank.|0
g|Heute ___ ___ keine Zeit.|habe … ich|ich, haben|1
g|Morgen ___ ___ zu Hause.|bleiben … wir|wir, bleiben|1
o|Am Montag|habe ich keine Zeit.|1
o|Im Sommer|fahren wir ans Meer.|1
t|Ich habe heute keine Zeit.|{Начни с «Heute»||Почни з «Heute»}|Heute habe ich keine Zeit.|1
t|Wir fahren morgen nach Prag.|{Начни с «Morgen»||Почни з «Morgen»}|Morgen fahren wir nach Prag.|1
m|Heute ich bin müde.|Heute bin ich müde.|2|1
d|Was machst du am Wochenende?|Am Wochenende besuche ich meine Oma.;Am Wochenende ich besuche meine Oma.;Am Wochenende meine Oma ich besuche.|0|1
u|{Вечером я смотрю телевизор.||Увечері я дивлюся телевізор.}|Am Abend sehe ich fern.;Abends sehe ich fern.;Ich sehe am Abend fern.;Ich sehe abends fern.|1
g|Ich ___ heute nicht ___.|kann … kommen|können, kommen|2
o|Ich|kann heute leider nicht kommen.|2|kann leider heute nicht kommen.
o|Wir|haben gestern lange gearbeitet.|2
o|Der Zug|fährt um acht Uhr ab.|2
k|Ich habe gestern einen Film.|gesehen|5|2
k|Steh bitte früh!|auf|3|2
m|Ich muss heute arbeiten.|Ich muss arbeiten heute.|1|2
g|___ ___ Kinder?|Haben … Sie|Sie, haben|3
o|Kommst|du morgen zu uns?|3
t|Du hast heute Zeit.|{Сделай вопрос «да/нет»||Зроби питання «так/ні»}|Hast du heute Zeit?|3
t|Sie sprechen Englisch.|{Сделай вопрос «да/нет»||Зроби питання «так/ні»}|Sprechen Sie Englisch?|3
x|{Где правильный вопрос?||Де правильне питання?}|Hast du Hunger?;Du hast Hunger hast?;Hast Hunger du?;Hat du Hunger?|0|3
d|Kommst du heute Abend?|Ja, ich komme.;Ja, kommst du.;Ja, ich kommst.|0|3
o|Ich fahre|morgen mit dem Zug nach Berlin.|4
o|Wir gehen|heute wegen des Regens nicht in den Park.|4|wegen des Regens heute nicht in den Park.
o|Er kommt|jeden Tag mit dem Fahrrad zur Arbeit.|4
m|Ich fahre mit dem Bus morgen nach Hause.|Ich fahre morgen mit dem Bus nach Hause.|2|4
x|{Какой порядок обычный?||Який порядок звичайний?}|am Abend mit Freunden im Park;im Park am Abend mit Freunden;mit Freunden im Park am Abend|0|4
s|Te (wann?);Ka (warum?);Mo (wie?);Lo (wo? wohin?)|morgen:0;wegen der Arbeit:1;mit dem Auto:2;nach Hamburg:3;am Abend:0;aus Liebe:1;schnell:2;im Büro:3|4
u|{Завтра я еду на поезде в Вену.||Завтра я їду потягом до Відня.}|Morgen fahre ich mit dem Zug nach Wien.;Ich fahre morgen mit dem Zug nach Wien.|4
g|Ich zeige ___ ___.|es … dir|es, du|5
o|Ich gebe|dem Kind den Ball.|5
o|Ich gebe|ihn dem Kind.|5
o|Ich gebe|ihn ihm.|5
o|Kannst du|mir das Buch geben?|5
m|Ich gebe es dir.|Ich gebe dir es.|1|5
x|{Где правильно?||Де правильно?}|Ich zeige es dir.;Ich zeige dir es.;Ich zeige dir das Foto.;Ich zeige es meinem Freund.;Ich zeige meinem Freund es.|0,2,3|5
d|Wo ist mein Schlüssel?|Ich habe ihn dir gegeben.;Ich habe dir ihn gegeben.;Ich habe ihm dich gegeben.|0|5
u|{Я дам тебе это завтра.||Я дам тобі це завтра.}|Ich gebe es dir morgen.;Ich gebe dir das morgen.;Morgen gebe ich es dir.|5
g|Ich trinke Tee, ___ mein Mann trinkt Kaffee.|aber/und|—|6
o|Ich bleibe zu Hause, denn|ich bin krank.|6
o|Er arbeitet nicht, sondern|er schläft.|6
m|Ich lerne Deutsch, denn ich arbeite in Wien.|Ich lerne Deutsch, denn arbeite ich in Wien.|1|6
s|{дальше: ich gehe||далі: ich gehe};{дальше: gehe ich||далі: gehe ich}|und:0;deshalb:1;aber:0;dann:1;denn:0;trotzdem:1;oder:0|6
o|Ich habe|ihn gestern im Park gesehen.|7
m|Kannst du mir morgen helfen?|Kannst du morgen mir helfen?|1|7
k|Ich rufe morgen an.|dich|2|7
k|Hat Peter schon angerufen?|dich|1|7|2
x|{Где естественный порядок?||Де природний порядок?}|Ich sehe dich morgen.;Ich sehe morgen dich.;Ich habe es ihr gestern gesagt.;Ich habe gestern es ihr gesagt.|0,2|7
u|{Мы видели его вчера.||Ми бачили його вчора.}|Wir haben ihn gestern gesehen.;Gestern haben wir ihn gesehen.|7"""),

"dieser": ([
  ("dieser · diese · dieses", "Nom.: окончания как у der/die/das: dieser, diese, dieses; мн. — diese.", "Nom.: закінчення як у der/die/das: dieser, diese, dieses; мн. — diese."),
  ("diesen · diesem", "Akk. m — diesen; Dat. — diesem (m, n), dieser (f), diesen (Pl.).", "Akk. m — diesen; Dat. — diesem (m, n), dieser (f), diesen (Pl.)."),
  ("jeder · jede · jedes", "jeder (каждый) склоняется так же, но только в единственном числе.", "jeder (кожен) відмінюється так само, але тільки в однині."),
  ("jeder ↔ alle", "Во множественном вместо jeder — alle: alle Kinder, alle Leute.", "У множині замість jeder — alle: alle Kinder, alle Leute."),
  ("welcher?", "welcher / welche / welches? — какой именно (из нескольких); окончания как у dieser.", "welcher / welche / welches? — який саме (з кількох); закінчення як у dieser."),
  ("jeden Tag · dieses Jahr", "Время без предлога — Akk.: jeden Tag, diesen Monat, dieses Jahr, diese Woche.", "Час без прийменника — Akk.: jeden Tag, diesen Monat, dieses Jahr, diese Woche."),
  ("manche · solche", "mancher (некоторый), solcher (такой) — окончания как у dieser; разговорно: so ein.", "mancher (деякий), solcher (такий) — закінчення як у dieser; розмовно: so ein.")], """
g|___ Auto gehört meinem Vater.|Dieses|—|0
g|___ Lampe ist kaputt.|Diese|—|0
g|___ Stuhl ist bequem.|Dieser|—|0
e|Dieses Frau ist meine Lehrerin.|Dieses|Diese|0
e|Diese Haus ist sehr alt.|Diese|Dieses|0
s|dieser;diese;dieses|Tisch:0;Tür:1;Fenster:2;Lampe:1;Stuhl:0;Bett:2;Stühle:1|0
g|Ich kenne ___ Mann nicht.|diesen|dies-|1
g|Wir wohnen in ___ Haus.|diesem|dies-|1
g|Gib das Buch ___ Frau!|dieser|dies-|1
g|Mit ___ Leuten spreche ich nicht.|diesen|dies-|1
e|Ich nehme dieser Rock.|dieser|diesen|1
p|dieser · der Mann|Nom.=dieser Mann;Akk.=diesen Mann;Dat.=diesem Mann;Gen.=dieses Mannes|1
d|Welchen Mantel nimmst du?|Diesen hier.;Dieser hier.;Diesem hier.|0|1
g|___ Kind bekommt ein Geschenk.|Jedes|—|2
g|Er hilft ___ Nachbarn.|jedem|jed-|2
g|Wir fragen ___ Frau nach ihrem Namen.|jede|jed-|2
e|Jeder Frau bekommt eine Blume.|Jeder|Jede|2
x|{Где правильно?||Де правильно?}|jeder Mann;jede Frau;jedes Kind;jeder Kinder;jede Leute|0,1,2|2
g|___ Kinder spielen im Garten.|Alle|—|3
e|Jede Leute wissen das.|Jede|Alle|3
m|Jeder Schüler hat ein Buch.|Alle Schüler haben ein Buch.|12|3
t|Jeder Gast bekommt ein Glas Sekt.|{Скажи во множественном (alle)||Скажи в множині (alle)}|Alle Gäste bekommen ein Glas Sekt.|3
u|{Все друзья пришли.||Усі друзі прийшли.}|Alle Freunde sind gekommen.;Alle Freunde kamen.|3
d|Kommen alle Kollegen?|Ja, alle kommen.;Ja, jede kommen.;Ja, jeder kommen.|0|3
g|___ Zug fährt nach Graz?|Welcher|—|4
g|___ Farbe magst du?|Welche|—|4
g|In ___ Stadt wohnst du?|welcher|—|4
g|Mit ___ Bus fährst du?|welchem|—|4
e|Welches Film siehst du?|Welches|Welchen|4
d|Welche Jacke gefällt dir?|Die blaue.;Der blaue.;Das blaue.|0|4
u|{Какую книгу ты читаешь?||Яку книжку ти читаєш?}|Welches Buch liest du?|4
g|Ich gehe ___ Tag joggen.|jeden|jed-|5
g|___ Jahr fahren wir nach Spanien.|Dieses|dies-|5
g|Sie ruft ___ Woche an.|jede|jed-|5
e|Ich lerne jeder Tag Deutsch.|jeder|jeden|5
m|Diesen Sommer fahren wir nach Italien.|In diesem Sommer fahren wir nach Italien.|12|5
x|{Как сказать «на этой неделе»?||Як сказати «цього тижня»?}|diese Woche;in dieser Woche;dieser Woche;an diese Woche|0,1|5
g|___ Leute essen kein Fleisch.|Manche|manch-|6
g|Ich habe noch nie ___ Wetter erlebt.|solches|solch-|6
g|An ___ Tagen bleibe ich lieber zu Hause.|solchen|solch-|6
e|Mancher Kinder haben Angst vor Hunden.|Mancher|Manche|6
m|So ein Wetter mag ich nicht.|Solches Wetter mag ich nicht.|12|6"""),

"hin_her": ([
  ("her = zu mir", "her — движение к говорящему: Komm her! Gib das her!", "her — рух до того, хто говорить: Komm her! Gib das her!"),
  ("hin = weg von mir", "hin — движение от говорящего к цели: Gehst du hin? Wir fahren morgen hin.", "hin — рух від того, хто говорить, до цілі: Gehst du hin? Wir fahren morgen hin."),
  ("wo? · wohin? · woher?", "Где? — wo (без движения); куда? — wohin; откуда? — woher.", "Де? — wo (без руху); куди? — wohin; звідки? — woher."),
  ("Wo gehst du hin?", "В разговоре wohin/woher разрываются: wo в начале, hin/her — в конце.", "У розмові wohin/woher розриваються: wo на початку, hin/her — у кінці."),
  ("herein · hinaus", "herein/hinein (внутрь), heraus/hinaus (наружу): her — к говорящему, hin — от него.", "herein/hinein (всередину), heraus/hinaus (назовні): her — до мовця, hin — від нього."),
  ("herauf · hinunter", "herauf/hinauf (вверх), herunter/hinunter (вниз) — та же логика.", "herauf/hinauf (вгору), herunter/hinunter (вниз) — та сама логіка."),
  ("rein · raus · runter", "В разговоре: rein, raus, rauf, runter, rüber — без различия hin/her.", "У розмові: rein, raus, rauf, runter, rüber — без різниці hin/her."),
  ("hin und her · hin und zurück", "Выражения: hin und her (туда-сюда), hin und zurück (туда и обратно), hin und wieder (иногда).", "Вирази: hin und her (туди-сюди), hin und zurück (туди й назад), hin und wieder (іноді).")], """
g|Komm bitte ___, ich zeige dir was!|her|—|0
g|Gib mir das ___!|her|—|0
m|Komm her!|Komm hin!|1|0
e|Komm schnell hin, ich brauche dich!|hin|her|0
x|{Где движение к говорящему?||Де рух до мовця?}|Komm her!;Geh hin!;Herein!;Hinaus!;Bring es her!|0,2,4|0
g|Das Konzert ist super. Gehst du auch ___?|hin|—|1
g|Morgen ist Markt. Fahren wir ___?|hin|—|1
e|Die Party ist bei Tom. Gehst du her?|her|hin|1
m|Wie komme ich zum Bahnhof? — Ich bringe dich hin.|Wie komme ich zum Bahnhof? — Ich bringe dich her.|1|1
u|{Ты туда пойдёшь?||Ти туди підеш?}|Gehst du hin?;Gehst du dahin?;Gehst du dorthin?|1
g|___ fliegst du im Sommer?|Wohin|—|2
g|___ kommt der Zug?|Woher|—|2
g|___ wohnst du?|Wo|—|2
e|Wo fährst du morgen?|Wo|Wohin|2
e|Wohin kommst du? — Aus der Ukraine.|Wohin|Woher|2
s|wo?;wohin?;woher?|in Wien:0;nach Wien:1;aus Wien:2;im Park:0;in den Park:1;vom Arzt:2;zum Arzt:1|2
q|wo?=im Büro;wohin?=ins Büro;woher?=aus dem Büro|2
o|Wo|gehst du heute Abend hin?|3
o|Wo|kommen Sie her?|3
t|Wohin fährst du?|{Скажи разговорно: Wo … hin?||Скажи розмовно: Wo … hin?}|Wo fährst du hin?|3
t|Woher kommt das Paket?|{Скажи разговорно: Wo … her?||Скажи розмовно: Wo … her?}|Wo kommt das Paket her?|3
k|Wo gehst du?|hin|3|3
g|Es klopft. — ___!|Herein|—|4
g|Komm ___, draußen ist es kalt!|herein/rein|—|4
g|Geh bitte ___, hier ist es zu laut.|hinaus/raus|—|4
e|Ich bin im Garten. Komm hinaus!|hinaus|heraus|4
d|{Ты в комнате, друг стоит у двери.||Ти в кімнаті, друг стоїть біля дверей.}|Komm herein!;Geh hinein!;Komm hinaus!|0|4
g|Ich bin oben. Komm ___!|herauf/rauf|—|5
g|Wir sind unten. Komm ___!|herunter/runter|—|5
g|Er steigt auf den Berg ___.|hinauf/rauf|—|5
e|Ich stehe unten und rufe: «Komm hinunter!»|hinunter|herunter|5
x|{Ты внизу. Что ты кричишь другу наверху?||Ти внизу. Що ти кричиш другові нагорі?}|Komm herunter!;Komm runter!;Komm hinunter!;Komm herauf!|0,1|5
t|Komm herein!|{Скажи разговорно||Скажи розмовно}|Komm rein!|6
t|Geh hinaus!|{Скажи разговорно||Скажи розмовно}|Geh raus!|6
q|herein · hinein=rein;heraus · hinaus=raus;herunter · hinunter=runter;herauf · hinauf=rauf;herüber · hinüber=rüber|6
m|Komm rein!|Geh rein!|12|6
g|Er läuft nervös ___ und her.|hin|—|7
g|Eine Fahrkarte nach Salzburg, hin und ___, bitte.|zurück|—|7
g|Ich gehe nur hin und ___ ins Kino.|wieder|—|7
q|hin und her={туда-сюда||туди-сюди};hin und zurück={туда и обратно||туди й назад};hin und wieder={иногда||іноді}|7
u|{Один билет туда и обратно, пожалуйста.||Один квиток туди й назад, будь ласка.}|Einmal hin und zurück, bitte.;Eine Fahrkarte hin und zurück, bitte.|7"""),

"lassen": ([
  ("lasse · lässt", "Präsens: ich lasse, du lässt, er lässt; ihr lasst.", "Präsens: ich lasse, du lässt, er lässt; ihr lasst."),
  ("reparieren lassen", "Поручить: lassen + инфинитив в конце — кто-то делает это для меня.", "Доручити: lassen + інфінітив у кінці — хтось робить це для мене."),
  ("lass mich", "Разрешить, не мешать: Lass mich schlafen! Sie lassen ihn spielen.", "Дозволити, не заважати: Lass mich schlafen! Sie lassen ihn spielen."),
  ("Ich lasse es hier.", "Оставить (без инфинитива): Ich lasse den Hund zu Hause. Lass das! — прекрати.", "Залишити (без інфінітива): Ich lasse den Hund zu Hause. Lass das! — припини."),
  ("Lass uns …", "Предложение: Lass uns gehen! (одному), Lasst uns gehen! (нескольким).", "Пропозиція: Lass uns gehen! (одному), Lasst uns gehen! (кільком)."),
  ("habe … machen lassen", "Perfekt с инфинитивом: habe … + инфинитив + lassen (два инфинитива).", "Perfekt з інфінітивом: habe … + інфінітив + lassen (два інфінітиви)."),
  ("gelassen", "Perfekt без инфинитива: habe … gelassen.", "Perfekt без інфінітива: habe … gelassen."),
  ("sich … lassen", "Можно / нельзя: Das lässt sich reparieren = это можно отремонтировать.", "Можна / не можна: Das lässt sich reparieren = це можна відремонтувати."),
  ("mir die Haare schneiden lassen", "Для себя — Dativ: Ich lasse mir die Haare schneiden.", "Для себе — Dativ: Ich lasse mir die Haare schneiden.")], """
g|Du ___ immer alles liegen.|lässt|lassen|0
g|Er ___ seine Kinder allein spielen.|lässt|lassen|0
g|Ihr ___ mich nie ausreden!|lasst|lassen|0
e|Sie lasst ihr Auto in der Werkstatt.|lasst|lässt|0
p|lassen · Präsens|ich=lasse;du=lässt;er / sie / es=lässt;wir=lassen;ihr=lasst;sie / Sie=lassen|0
o|Ich|lasse mein Fahrrad reparieren.|1
o|Wir|lassen die Wohnung renovieren.|1
k|Ich lasse meinen Computer.|reparieren|4|1
d|Reparierst du dein Auto selbst?|Nein, ich lasse es reparieren.;Nein, ich lasse es repariert.;Nein, ich lasse reparieren es.|0|1
u|{Я отдам пальто в чистку.||Я віддам пальто в чистку.}|Ich lasse den Mantel reinigen.;Ich lasse meinen Mantel reinigen.|1
x|{Где «поручить сделать» (не сам)?||Де «доручити зробити» (не сам)?}|Ich lasse das Auto waschen.;Ich wasche das Auto.;Sie lässt das Kleid nähen.;Lass mich schlafen!|0,2|1
g|___ mich bitte in Ruhe!|Lass|lassen|2
g|Meine Eltern ___ mich nicht allein reisen.|lassen|lassen|2
o|Der Lehrer|lässt uns heute früher gehen.|2
d|Darf ich heute länger aufbleiben?|Ja, ich lasse dich aufbleiben.;Ja, ich lasse dir aufbleiben.;Ja, ich lasse dich aufzubleiben.|0|2
e|Lass mir bitte schlafen!|mir|mich|2
u|{Оставь меня в покое!||Дай мені спокій!}|Lass mich in Ruhe!|2
g|___ das! Das ist gefährlich.|Lass|lassen|3
g|Wir ___ den Hund heute zu Hause.|lassen|lassen|3
d|Nimmst du den Regenschirm mit?|Nein, ich lasse ihn hier.;Nein, ich lasse hier.;Nein, ich lasse ihm hier.|0|3
u|{Я оставлю ключ у соседки.||Я залишу ключ у сусідки.}|Ich lasse den Schlüssel bei der Nachbarin.|3
m|Lass die Tür offen!|Lass die Tür offenen!|1|3
g|Komm, ___ uns tanzen!|lass|—|4
g|Kinder, ___ uns jetzt anfangen!|lasst|—|4
e|Anna, lasst uns einen Kaffee trinken!|lasst|lass|4
d|Ich habe Hunger.|Lass uns etwas essen!;Lass uns etwas zu essen!;Lassen wir uns essen!|0|4
u|{Давай пойдём домой!||Ходімо додому!}|Lass uns nach Hause gehen!;Lasst uns nach Hause gehen!;Gehen wir nach Hause!|4
g|Ich habe mein Handy reparieren ___.|lassen|—|5
g|Sie hat sich ein Kleid nähen ___.|lassen|—|5
e|Wir haben das Dach reparieren gelassen.|gelassen|lassen|5
t|Ich lasse das Auto waschen.|Perfekt|Ich habe das Auto waschen lassen.|5
t|Er lässt sich die Haare schneiden.|Perfekt|Er hat sich die Haare schneiden lassen.|5
m|Ich habe die Wohnung streichen lassen.|Ich habe die Wohnung streichen gelassen.|1|5
g|Wo hast du den Schlüssel ___?|gelassen|lassen|6
g|Ich habe meine Brille zu Hause ___.|gelassen|lassen|6
e|Er hat seinen Koffer im Zug lassen.|lassen|gelassen|6
x|{Где правильно?||Де правильно?}|Ich habe die Tasche im Auto gelassen.;Ich habe die Tasche im Auto lassen.;Ich habe das Auto reparieren lassen.;Ich habe das Auto reparieren gelassen.|0,2|6
s|lassen;gelassen|Ich habe den Arzt kommen …:0;Ich habe die Jacke hier …:1;Er hat das Fenster offen …:1;Sie hat die Kinder spielen …:0;Wir haben das Licht brennen …:0|6
g|Das Fenster ___ sich nicht öffnen.|lässt|lassen|7
g|Das ___ sich leicht erklären.|lässt|lassen|7
t|Das Problem kann man lösen.|{Скажи с sich lassen||Скажи з sich lassen}|Das Problem lässt sich lösen.|7
t|Diese Tür kann man nicht schließen.|{Скажи с sich lassen||Скажи з sich lassen}|Diese Tür lässt sich nicht schließen.|7
m|Das lässt sich machen.|Das kann man machen.|12|7
g|Ich lasse ___ die Haare schneiden.|mir|ich|8
g|Er lässt ___ einen Anzug nähen.|sich|er|8
e|Ich lasse mich die Haare färben.|mich|mir|8
u|{Я подстригусь в парикмахерской.||Я підстрижуся в перукарні.}|Ich lasse mir die Haare schneiden.;Ich lasse mir beim Friseur die Haare schneiden.|8
o|Sie|lässt sich die Nägel machen.|8"""),

"folge": ([
  ("sodass + Verb am Ende", "sodass вводит придаточное: глагол в конце.", "sodass вводить підрядне: дієслово в кінці."),
  ("so …, dass", "so + прилагательное в главном, dass — в придаточном: подчёркивает степень.", "so + прикметник у головному, dass — у підрядному: підкреслює міру."),
  ("so viele · so ein …, dass", "Также: so viel(e) …, dass; so ein …, dass; solch- …, dass.", "Також: so viel(e) …, dass; so ein …, dass; solch- …, dass."),
  ("deshalb + Verb", "deshalb, deswegen, daher, darum — наречия: на 1-м месте, глагол сразу после.", "deshalb, deswegen, daher, darum — прислівники: на 1-му місці, дієслово одразу після."),
  ("sodass ↔ deshalb", "Смысл тот же, порядок разный: …, sodass er kam / …, deshalb kam er.", "Зміст той самий, порядок різний: …, sodass er kam / …, deshalb kam er."),
  ("zu …, um … zu", "Слишком …, чтобы: zu + прилагательное …, um … zu + инфинитив.", "Занадто …, щоб: zu + прикметник …, um … zu + інфінітив."),
  ("also · folglich", "also (разг.), folglich (книжн.): после них глагол тоже сразу.", "also (розм.), folglich (книжн.): після них дієслово теж одразу."),
  ("weil ↔ deshalb", "weil — причина (глагол в конце), deshalb — следствие. Не перепутай направление!", "weil — причина (дієслово в кінці), deshalb — наслідок. Не переплутай напрямок!")], """
g|Der Bus kam zu spät, ___ ich den Zug verpasst habe.|sodass/so dass|—|0
o|Es schneite stark,|sodass die Schule geschlossen blieb.|0
k|Er hat verschlafen, sodass er zu spät.|kam|7|0
m|Es war laut, sodass ich nicht schlafen konnte.|Es war laut, sodass ich konnte nicht schlafen.|1|0
t|Es regnete. Wir blieben zu Hause.|{Соедини через sodass||З'єднай через sodass}|Es regnete, sodass wir zu Hause blieben.;Es regnete, so dass wir zu Hause blieben.|0
g|Sie war ___ müde, dass sie sofort eingeschlafen ist.|so|—|1
g|Das Essen war so scharf, ___ niemand es essen konnte.|dass|—|1
e|Er sprach so leise, sodass niemand ihn verstand.|sodass|dass|1
m|Es war so heiß, dass wir schwimmen gingen.|Es war heiß, sodass wir schwimmen gingen.|12|1
t|Der Kaffee war heiß. Ich konnte ihn nicht trinken.|{Соедини: so …, dass||З'єднай: so …, dass}|Der Kaffee war so heiß, dass ich ihn nicht trinken konnte.|1
u|{Он говорил так быстро, что мы ничего не поняли.||Він говорив так швидко, що ми нічого не зрозуміли.}|Er hat so schnell gesprochen, dass wir nichts verstanden haben.;Er sprach so schnell, dass wir nichts verstanden.|1
g|Es kamen so ___ Leute, dass der Saal zu klein war.|viele|—|2
g|Er hat so ___ Arbeit, dass er nie Urlaub macht.|viel|—|2
g|Wir hatten so ___ Hunger, dass wir zwei Pizzen bestellt haben.|einen/großen|—|2
e|Es gab so viel Menschen, dass wir nicht reinkamen.|viel|viele|2
x|{Где правильно?||Де правильно?}|Es war so ein Lärm, dass ich nichts hörte.;Es war solch ein Lärm, dass ich nichts hörte.;Es war so Lärm, dass ich nichts hörte.;Es war solcher Lärm, dass ich nichts hörte.|0,1,3|2
g|Ich war krank. ___ bin ich nicht gekommen.|Deshalb/Deswegen/Daher/Darum|—|3
o|Der Zug hatte Verspätung. Deshalb|bin ich zu spät gekommen.|3
o|Sie spricht gut Englisch. Darum|hat sie die Stelle bekommen.|3
m|Ich habe Hunger, deshalb esse ich.|Ich habe Hunger, deshalb ich esse.|1|3
k|Es regnet, deshalb wir zu Hause.|bleiben|3|3
t|Er hatte keine Zeit, sodass er nicht kam.|{Скажи с deshalb||Скажи з deshalb}|Er hatte keine Zeit, deshalb kam er nicht.;Er hatte keine Zeit. Deshalb kam er nicht.|4
t|Es war kalt, deshalb heizten wir.|{Скажи с sodass||Скажи з sodass}|Es war kalt, sodass wir heizten.;Es war kalt, so dass wir heizten.|4
s|{глагол в конце||дієслово в кінці};{глагол сразу после||дієслово одразу після}|sodass:0;deshalb:1;so … dass:0;deswegen:1;daher:1;weil:0|4
d|Warum bist du so nass?|Es hat geregnet, deshalb bin ich nass.;Es hat geregnet, deshalb ich bin nass.;Es hat geregnet, sodass bin ich nass.|0|4
g|Er ist ___ jung, um Auto zu fahren.|zu|—|5
g|Das Wasser ist zu kalt, ___ darin zu schwimmen.|um|—|5
e|Ich bin so müde, um zu arbeiten.|so|zu|5
m|Die Suppe ist zu heiß, um sie zu essen.|Die Suppe ist so heiß, um sie zu essen.|1|5
u|{Он слишком устал, чтобы работать.||Він занадто втомився, щоб працювати.}|Er ist zu müde, um zu arbeiten.|5
g|Er hat nicht geantwortet, ___ weiß ich nichts.|also|—|6
o|Die Firma macht Verluste. Folglich|muss sie Stellen abbauen.|6
m|Es regnet, also nehme ich einen Schirm.|Es regnet, also ich nehme einen Schirm.|1|6
x|{После каких слов сразу идёт глагол?||Після яких слів одразу йде дієслово?}|deshalb;folglich;also;und;sodass;daher|0,1,2,5|6
g|Ich bleibe zu Hause, ___ ich krank bin.|weil|—|7
g|Ich bin krank, ___ bleibe ich zu Hause.|deshalb/deswegen/daher/darum|—|7
m|Ich habe Hunger, weil ich esse.|Ich esse, weil ich Hunger habe.|2|7
d|Warum lernst du Deutsch?|Weil ich in Berlin arbeite.;Deshalb ich arbeite in Berlin.;Sodass ich in Berlin arbeite.|0|7
t|Ich habe kein Auto. Ich fahre mit dem Bus.|{Соедини через weil||З'єднай через weil}|Ich fahre mit dem Bus, weil ich kein Auto habe.;Weil ich kein Auto habe, fahre ich mit dem Bus.|7"""),
}


NEW_DE += [
 T("indem", "B2", "indem · dadurch, dass · ohne dass · statt … zu", "Способ: indem, ohne dass, statt dass", "Спосіб: indem, ohne dass, statt dass", ["igor", "rosa"],
   [[1, "Как сказать «я учу слова, слушая подкасты»?", "Як сказати «я вчу слова, слухаючи подкасти»?"],
    [0, "indem + глагол в конце: отвечает на вопрос «как? каким способом?».", "indem + дієслово в кінці: відповідає на питання «як? яким способом?».", "Ich lerne Wörter, *indem* ich Podcasts *höre*."],
    [0, "То же — dadurch, dass: dadurch стоит в главном предложении.", "Те саме — dadurch, dass: dadurch стоїть у головному реченні.", "Ich lerne Wörter *dadurch, dass* ich Podcasts höre."],
    [1, "А «не говоря ни слова»?", "А «не кажучи ні слова»?"],
    [0, "Если субъект тот же — ohne … zu, если разный — ohne dass. Так же statt … zu / statt dass.", "Якщо суб'єкт той самий — ohne … zu, якщо різний — ohne dass. Так само statt … zu / statt dass.", "Er ging, *ohne* ein Wort *zu sagen*. Er ging, *ohne dass* ich es *merkte*."]],
   [["indem", "Man spart Geld, indem man selbst kocht. ({как?||як?})"], ["dadurch, dass", "Man spart Geld dadurch, dass man selbst kocht."],
    ["durch + Akk.", "durch Training · durch Lesen"], ["ohne … zu · ohne dass", "ohne zu fragen · ohne dass er fragte"],
    ["(an)statt … zu · statt dass", "statt zu arbeiten · statt dass die Firma spart"], ["{не путать||не плутати}", "indem ({способ||спосіб}) ≠ in dem ({в котором||в якому}) ≠ während"]],
   [["Man bleibt gesund, ___ man Sport treibt.", ["indem", "damit", "ohne"], 0, "как? → indem", "як? → indem"],
    ["Er hat das Zimmer verlassen, ohne etwas ___.", ["sagen", "zu sagen", "sagt"], 1, "тот же субъект → ohne … zu", "той самий суб'єкт → ohne … zu"],
    ["Sie half mir, ohne ___ ich sie gebeten hatte.", ["zu", "dass", "indem"], 1, "разные субъекты → ohne dass", "різні суб'єкти → ohne dass"],
    ["Statt ___ lernen, spielt er.", ["zu", "um", "dass"], 0, "тот же субъект → statt … zu", "той самий суб'єкт → statt … zu"],
    ["Wir haben ___ gewonnen, dass wir gut trainiert haben.", ["indem", "dadurch", "damit"], 1, "dadurch …, dass", "dadurch …, dass"]]),

 T("gegensatz", "B2", "während · wohingegen · dagegen · im Gegensatz zu", "Противопоставление: тогда как, зато", "Протиставлення: тоді як, натомість", ["lyuda", "amir"],
   [[1, "«Während» — это же «во время»?", "«Während» — це ж «під час»?"],
    [0, "Да, но ещё и «тогда как»: противопоставление двух фактов. Глагол в конце.", "Так, але ще й «тоді як»: протиставлення двох фактів. Дієслово в кінці.", "Ich trinke Tee, *während* mein Mann Kaffee *trinkt*."],
    [0, "Так же wohingegen — книжно и только для противопоставления.", "Так само wohingegen — книжно і тільки для протиставлення.", "Der Norden ist flach, *wohingegen* der Süden bergig *ist*."],
    [1, "А dagegen, hingegen?", "А dagegen, hingegen?"],
    [0, "Это наречия: если стоят первыми, глагол сразу после. Могут стоять и внутри предложения.", "Це прислівники: якщо стоять першими, дієслово одразу після. Можуть стояти й усередині речення.", "Er liebt Sport. Seine Frau *liest dagegen* lieber. *Dagegen liest* sie gern."]],
   [["während", "Ich arbeite, während du schläfst. ({тогда как / пока||тоді як / поки})"], ["wohingegen", "Er ist laut, wohingegen sie ruhig ist."],
    ["dagegen · hingegen", "Er ist laut. Sie ist dagegen ruhig. · Hingegen ist sie ruhig."], ["im Gegensatz zu + Dat.", "Im Gegensatz zu ihm ist sie ruhig."],
    ["aber · jedoch", "…, aber sie ist ruhig. · Sie ist jedoch ruhig."], ["während + Gen.", "während des Essens = {во время еды||під час їжі}"]],
   [["Mein Bruder ist groß, ___ ich klein bin.", ["während", "trotzdem", "dagegen"], 0, "придаточное, глагол в конце → während", "підрядне, дієслово в кінці → während"],
    ["In Spanien ist es warm. In Norwegen ___ ist es kalt.", ["während", "dagegen", "wohingegen"], 1, "наречие → dagegen", "прислівник → dagegen"],
    ["___ ihrem Bruder spricht sie drei Sprachen.", ["Im Gegensatz zu", "Während", "Dagegen"], 0, "+ Dat. → im Gegensatz zu", "+ Dat. → im Gegensatz zu"],
    ["Das Hotel war schön, das Essen war ___ schlecht.", ["jedoch", "während", "wohingegen"], 0, "jedoch внутри предложения", "jedoch усередині речення"],
    ["___ des Films habe ich geschlafen.", ["Während", "Wohingegen", "Dagegen"], 0, "+ Gen. = во время", "+ Gen. = під час"]]),

 T("es_korrelat", "B2", "Es kommen viele Gäste. Ich finde es gut, dass …", "Слово es: заполнитель и «предвестник»", "Слово es: заповнювач і «провісник»", ["danya", "nika"],
   [[1, "Почему «Es kommen viele Gäste» — kommen во множественном?", "Чому «Es kommen viele Gäste» — kommen у множині?"],
    [0, "es тут только занимает первое место. Настоящее подлежащее — Gäste, глагол согласуется с ним.", "es тут лише займає перше місце. Справжній підмет — Gäste, дієслово узгоджується з ним.", "*Es kommen* viele Gäste. → Viele Gäste *kommen*."],
    [0, "es может «предупреждать» о придаточном: Ich finde es gut, dass …", "es може «попереджати» про підрядне: Ich finde es gut, dass …", "Ich finde *es* toll, *dass* du kommst. *Es* ist wichtig, pünktlich zu sein."],
    [1, "А если придаточное в начале?", "А якщо підрядне на початку?"],
    [0, "Тогда es исчезает.", "Тоді es зникає.", "*Dass* du kommst, finde ich toll. *Pünktlich zu sein* ist wichtig."]],
   [["es + Verb + {подлежащее||підмет}", "Es kommen viele Gäste. → Heute kommen viele Gäste."], ["es gibt + Akk.", "Es gibt einen Park. · Es gab keine Probleme."],
    ["{безличное es||безособове es}", "Es regnet. · Es geht mir gut. · Heute regnet es."], ["es …, dass / zu", "Es ist wichtig, dass … · Ich finde es gut, … zu …"],
    ["{без es||без es}", "Dass du kommst, freut mich. · Mir ist kalt."], ["Passiv ohne Subjekt", "Es wird getanzt. → Heute wird getanzt."]],
   [["Es ___ heute viele Leute.", ["kommt", "kommen", "kam"], 1, "подлежащее Leute → kommen", "підмет Leute → kommen"],
    ["In der Stadt ___ es ein neues Museum.", ["ist", "gibt", "hat"], 1, "есть, имеется → es gibt", "є, існує → es gibt"],
    ["Ich finde ___ schade, dass du gehst.", ["es", "ihn", "sie"], 0, "es предупреждает о dass", "es попереджає про dass"],
    ["Dass er kommt, freut ___.", ["es mich", "mich", "mich es"], 1, "придаточное впереди → без es", "підрядне попереду → без es"],
    ["Heute Abend ___ getanzt.", ["wird es", "wird", "es wird"], 1, "es — только на 1-м месте; здесь оно занято", "es — тільки на 1-му місці; тут воно зайняте"]]),

 T("wortbildung", "B2", "die Wohnung, das Häuschen, trinkbar, die Haustür", "Словообразование: суффиксы и сложные слова", "Словотвір: суфікси і складні слова", ["irina", "igor"],
   [[1, "Как узнать род слова, если не знаешь его?", "Як дізнатися рід слова, якщо не знаєш його?"],
    [0, "Подскажет суффикс: -ung, -heit, -keit, -schaft — всегда die.", "Підкаже суфікс: -ung, -heit, -keit, -schaft — завжди die.", "*die* Wohnung, *die* Freiheit, *die* Möglichkeit, *die* Freundschaft"],
    [0, "-chen и -lein — всегда das, а инфинитив как существительное — тоже das.", "-chen і -lein — завжди das, а інфінітив як іменник — теж das.", "*das* Mädchen, *das* Häuschen, *das* Lesen"],
    [1, "А сложные слова?", "А складні слова?"],
    [0, "Род — по последнему слову. Иногда между частями появляется -s-.", "Рід — за останнім словом. Іноді між частинами з'являється -s-.", "*die* Haus*tür* (die Tür), *das* Arbeit*s*zimmer"]],
   [["die", "-ung · -heit · -keit · -schaft · -ion · -tät"], ["der", "-er ({кто делает||хто робить}) · -ling · -ismus"],
    ["das", "-chen · -lein · -ment · -um · das Lesen"], ["-in", "der Lehrer → die Lehrerin · der Arzt → die Ärztin"],
    ["Adj.", "-bar · -lich · -ig · -los · -voll · un-"], ["{сложное слово||складне слово}", "die Haustür · der Kindergarten · das Arbeitszimmer"]],
   [["___ Meinung", ["der", "die", "das"], 1, "-ung → die", "-ung → die"],
    ["___ Brötchen", ["der", "die", "das"], 2, "-chen → das", "-chen → das"],
    ["___ Zahnbürste", ["der", "die", "das"], 1, "последнее слово: die Bürste", "останнє слово: die Bürste"],
    ["Das Wasser kann man trinken. Es ist ___.", ["trinkbar", "trinklich", "trinkig"], 0, "можно сделать → -bar", "можна зробити → -bar"],
    ["frei → die ___", ["Freiung", "Freiheit", "Freikeit"], 1, "frei → Freiheit", "frei → Freiheit"]]),

 T("nvv", "C1", "eine Entscheidung treffen, zur Verfügung stellen", "Устойчивые пары «существительное + глагол»", "Сталі пари «іменник + дієслово»", ["rosa", "vitya"],
   [[1, "Почему «eine Entscheidung treffen», а не «machen»?", "Чому «eine Entscheidung treffen», а не «machen»?"],
    [0, "Это устойчивые пары: глагол почти пустой, смысл — в существительном. Их учат целиком.", "Це сталі пари: дієслово майже порожнє, зміст — в іменнику. Їх вчать цілком.", "eine Entscheidung *treffen* = entscheiden, eine Frage *stellen* = fragen"],
    [0, "Они типичны для официального стиля.", "Вони типові для офіційного стилю.", "Das Gesetz *tritt* morgen *in Kraft*. Wir *nehmen* das *zur Kenntnis*."],
    [1, "А предлог и артикль можно менять?", "А прийменник і артикль можна змінювати?"],
    [0, "Нет: zur Verfügung, in Frage, zum Ausdruck — форма постоянная.", "Ні: zur Verfügung, in Frage, zum Ausdruck — форма стала.", "Wir *stellen* Ihnen ein Zimmer *zur Verfügung*. Das *kommt* nicht *in Frage*."]],
   [["treffen", "eine Entscheidung · eine Vereinbarung · Maßnahmen"], ["stellen", "eine Frage · einen Antrag · eine Forderung · zur Verfügung"],
    ["nehmen", "Rücksicht auf · Abschied von · Stellung zu · in Anspruch · zur Kenntnis"], ["bringen · kommen", "zum Ausdruck · zur Sprache · in Frage kommen · zum Schluss kommen"],
    ["stellen ↔ stehen", "zur Verfügung stellen → zur Verfügung stehen"], ["üben · leisten · ergreifen", "Kritik üben · Hilfe leisten · Maßnahmen ergreifen"]],
   [["Wir müssen eine Entscheidung ___.", ["machen", "treffen", "geben"], 1, "eine Entscheidung treffen", "eine Entscheidung treffen"],
    ["Darf ich Ihnen eine Frage ___?", ["stellen", "fragen", "machen"], 0, "eine Frage stellen", "eine Frage stellen"],
    ["Bitte nehmen Sie ___ auf die Nachbarn.", ["Rücksicht", "Achtung", "Sorge"], 0, "Rücksicht nehmen auf", "Rücksicht nehmen auf"],
    ["Das Gesetz tritt im Januar in ___.", ["Kraft", "Macht", "Wirkung"], 0, "in Kraft treten", "in Kraft treten"],
    ["Das kommt nicht in ___!", ["Frage", "Rede", "Sache"], 0, "nicht in Frage kommen", "nicht in Frage kommen"]]),

 T("modal_subj", "C1", "Er muss krank sein. Er soll reich sein.", "Модальные глаголы: предположение и чужие слова", "Модальні дієслова: припущення і чужі слова", ["amir", "lyuda"],
   [[1, "«Er muss krank sein» — он обязан болеть?", "«Er muss krank sein» — він мусить хворіти?"],
    [0, "Нет, это вывод говорящего: «он, должно быть, болен». muss — почти уверен.", "Ні, це висновок мовця: «він, мабуть, хворий». muss — майже впевнений.", "Er *muss* krank *sein*, er ist nie zu Hause."],
    [0, "dürfte — вероятно, kann/könnte — возможно, kann nicht — исключено.", "dürfte — імовірно, kann/könnte — можливо, kann nicht — виключено.", "Sie *dürfte* jetzt im Büro *sein*. Das *kann* nicht *stimmen*!"],
    [1, "А soll и will?", "А soll і will?"],
    [0, "soll — так говорят другие; will — так утверждает он сам.", "soll — так кажуть інші; will — так стверджує він сам.", "Er *soll* sehr reich *sein*. Er *will* nichts *gesehen haben*."]],
   [["muss", "{почти наверняка||майже напевно} · Er muss zu Hause sein."], ["dürfte", "{вероятно||імовірно} · Er dürfte zu Hause sein."],
    ["kann · könnte", "{возможно||можливо} · Er könnte zu Hause sein."], ["kann nicht", "{исключено||виключено} · Das kann nicht sein."],
    ["soll", "{говорят||кажуть} · Er soll reich sein."], ["will", "{сам утверждает||сам стверджує} · Er will Arzt sein."],
    ["{прошлое||минуле}", "Er muss krank gewesen sein. · Er soll es gesagt haben."]],
   [["Das Licht ist an. Er ___ zu Hause sein.", ["muss", "soll", "will"], 0, "вывод говорящего, почти уверенно → muss", "висновок мовця, майже впевнено → muss"],
    ["In der Zeitung steht: Der Minister ___ zurücktreten.", ["will", "soll", "muss"], 1, "говорят другие → soll", "кажуть інші → soll"],
    ["Der Zeuge ___ den Täter gesehen haben, aber ich glaube ihm nicht.", ["will", "soll", "muss"], 0, "сам утверждает → will", "сам стверджує → will"],
    ["Das ___ nicht stimmen! Ich war doch dabei.", ["muss", "kann", "soll"], 1, "исключено → kann nicht", "виключено → kann nicht"],
    ["Er muss den Zug ___.", ["verpasst haben", "verpassen haben", "verpasst sein"], 0, "прошлое: Partizip II + haben", "минуле: Partizip II + haben"]]),
]


NEW_DRILL_DE.update({
"indem": ([
  ("indem + Verb am Ende", "indem отвечает на вопрос «как? каким способом?»; глагол в конце.", "indem відповідає на питання «як? яким способом?»; дієслово в кінці."),
  ("dadurch, dass", "dadurch (в главном) …, dass: тот же смысл; подходит и для разных субъектов и событий.", "dadurch (у головному) …, dass: той самий зміст; підходить і для різних суб'єктів та подій."),
  ("indem → durch", "Сжато: durch + Akk.: indem man trainiert → durch Training.", "Стисло: durch + Akk.: indem man trainiert → durch Training."),
  ("ohne … zu", "Не делая чего-то: ohne … zu — только если субъект тот же.", "Не роблячи чогось: ohne … zu — тільки якщо суб'єкт той самий."),
  ("ohne dass", "Если субъекты разные — ohne dass + глагол в конце.", "Якщо суб'єкти різні — ohne dass + дієслово в кінці."),
  ("statt … zu · statt dass", "Вместо того чтобы: (an)statt … zu (тот же субъект), statt dass (разные).", "Замість того щоб: (an)statt … zu (той самий суб'єкт), statt dass (різні)."),
  ("indem ↔ in dem · während", "indem (способ) ≠ in dem (в котором) ≠ während (в то время как).", "indem (спосіб) ≠ in dem (в якому) ≠ während (у той час як)."),
  ("Indem …, + Verb", "Если indem-часть первая, главное начинается с глагола.", "Якщо indem-частина перша, головне починається з дієслова.")], """
g|Man lernt eine Sprache am besten, ___ man viel spricht.|indem|—|0
o|Ich entspanne mich,|indem ich lange spazieren gehe.|0
k|Er hat abgenommen, indem er weniger Zucker.|aß|7|0
m|Sie verdient Geld, indem sie Nachhilfe gibt.|Sie verdient Geld, indem gibt sie Nachhilfe.|1|0
t|Ich höre Podcasts. So lerne ich neue Wörter.|{Соедини через indem||З'єднай через indem}|Ich lerne neue Wörter, indem ich Podcasts höre.|0
u|{Он учит слова, записывая их на карточки.||Він вчить слова, записуючи їх на картки.}|Er lernt Wörter, indem er sie auf Karten schreibt.;Er lernt die Wörter, indem er sie auf Karten schreibt.;Er lernt Wörter dadurch, dass er sie auf Karten schreibt.|0
d|Wie hast du so gut Deutsch gelernt?|Indem ich viel gelesen habe.;Indem ich habe viel gelesen.;Damit ich viel gelesen habe.|0|0
g|Wir haben ___ Zeit gespart, dass wir den Zug genommen haben.|dadurch|—|1
g|Er fiel dadurch auf, ___ er immer laut lachte.|dass|—|1
t|Sie hat die Prüfung bestanden, indem sie jeden Tag gelernt hat.|{Скажи с dadurch, dass||Скажи з dadurch, dass}|Sie hat die Prüfung dadurch bestanden, dass sie jeden Tag gelernt hat.|1
m|Der Unfall entstand dadurch, dass der Fahrer zu schnell fuhr.|Der Unfall entstand, indem der Fahrer zu schnell fuhr.|1|1
e|Das Problem entstand indem, dass niemand informiert wurde.|indem|dadurch|1
t|Man bleibt fit, indem man trainiert.|{Скажи с durch||Скажи з durch}|Man bleibt fit durch Training.;Durch Training bleibt man fit.|2
t|Er hat viel gelernt, indem er gelesen hat.|{Скажи с durch||Скажи з durch}|Er hat durch Lesen viel gelernt.;Durch Lesen hat er viel gelernt.|2
q|indem man übt=durch Üben;indem man spart=durch Sparen;indem man Sport treibt=durch Sport;indem man sich bewegt=durch Bewegung|2
g|___ regelmäßiges Training wurde sie schneller.|Durch|—|2
g|Er ging weg, ohne sich ___ verabschieden.|zu|—|3
g|Sie hat unterschrieben, ___ den Vertrag zu lesen.|ohne|—|3
e|Er kam herein, ohne klopfen.|klopfen|zu klopfen|3
o|Sie nahm das Geld,|ohne zu fragen.|3
u|{Он ушёл, не заплатив.||Він пішов, не заплативши.}|Er ist gegangen, ohne zu bezahlen.;Er ging, ohne zu bezahlen.;Er ist gegangen, ohne zu zahlen.;Er ging, ohne zu zahlen.|3
g|Er hat das Auto genommen, ohne ___ ich es wusste.|dass|—|4
g|Die Kinder spielten weiter, ohne dass jemand sie ___.|störte|stören|4
e|Sie ging, ohne zu ich es merkte.|zu|dass|4
m|Er half mir, ohne dass ich ihn gefragt hatte.|Er half mir, ohne mich ihn zu fragen.|1|4
s|ohne … zu;ohne dass|Er ging (er sagte nichts).:0;Er ging (ich merkte es nicht).:1;Er antwortete (er dachte nicht nach).:0;Wir fuhren los (niemand sah uns).:1;Sie half (sie wartete nicht).:0|4
g|___ zu arbeiten, sieht er fern.|Statt/Anstatt|—|5
g|Statt dass die Firma spart, ___ der Chef ein neues Auto.|kauft|kaufen|5
e|Statt lernen, spielt er Computer.|lernen|zu lernen|5
t|Er schläft. Er sollte arbeiten.|{Соедини: statt … zu||З'єднай: statt … zu}|Statt zu arbeiten, schläft er.;Anstatt zu arbeiten, schläft er.;Er schläft, statt zu arbeiten.;Er schläft, anstatt zu arbeiten.|5
u|{Вместо того чтобы позвонить, он написал сообщение.||Замість того щоб подзвонити, він написав повідомлення.}|Statt anzurufen, hat er eine Nachricht geschrieben.;Anstatt anzurufen, hat er eine Nachricht geschrieben.;Statt anzurufen, schrieb er eine Nachricht.;Er hat eine Nachricht geschrieben, statt anzurufen.|5
m|Anstatt zu warten, ging er nach Hause.|Anstatt warten, ging er nach Hause.|1|5
g|Das ist das Haus, ___ ich geboren bin.|in dem|—|6
g|Er beruhigte das Kind, ___ er ihm ein Lied vorsang.|indem|—|6
x|{Где indem (способ)?||Де indem (спосіб)?}|Er tröstete sie, indem er sie umarmte.;Das Zimmer, in dem ich schlafe, ist klein.;Sie spart, indem sie selbst kocht.;Der Ort, in dem wir wohnen, ist ruhig.|0,2|6
m|Er las die Zeitung, indem er frühstückte.|Er las die Zeitung, während er frühstückte.|2|6
d|Wie hat er das Problem gelöst?|Indem er den Chef angerufen hat.;Während er den Chef angerufen hat.;In dem er den Chef angerufen hat.|0|6
o|Indem man jeden Tag übt,|lernt man schnell.|7
t|Man spart Energie, indem man das Licht ausmacht.|{Начни с Indem||Почни з Indem}|Indem man das Licht ausmacht, spart man Energie.|7
m|Indem er lächelte, beruhigte er die Kunden.|Indem er lächelte, er beruhigte die Kunden.|1|7
k|Indem wir früher losfahren, wir den Stau.|vermeiden|4|7"""),

"gegensatz": ([
  ("während: Gegensatz", "während — «тогда как»: противопоставление; глагол в конце.", "während — «тоді як»: протиставлення; дієслово в кінці."),
  ("während: Zeit", "während — «пока, в то время как» (время). Различай по смыслу.", "während — «поки, у той час як» (час). Розрізняй за змістом."),
  ("wohingegen", "wohingegen — только противопоставление, книжно; обычно во второй части.", "wohingegen — тільки протиставлення, книжно; зазвичай у другій частині."),
  ("dagegen · hingegen", "Наречия: на 1-м месте — глагол сразу после; могут стоять и внутри: Sie ist dagegen ruhig.", "Прислівники: на 1-му місці — дієслово одразу після; можуть стояти й усередині: Sie ist dagegen ruhig."),
  ("im Gegensatz zu + Dat.", "Предлог: im Gegensatz zu + Dativ (im Gegensatz zum Bruder).", "Прийменник: im Gegensatz zu + Dativ (im Gegensatz zum Bruder)."),
  ("aber · jedoch", "aber — позиция 0; jedoch — позиция 0, внутри предложения или на 1-м месте с глаголом сразу.", "aber — позиція 0; jedoch — позиція 0, усередині речення або на 1-му місці з дієсловом одразу."),
  ("während + Gen.", "Предлог während + Genitiv = во время: während des Urlaubs.", "Прийменник während + Genitiv = під час: während des Urlaubs.")], """
g|Ich koche gern, ___ mein Mann lieber abwäscht.|während/wohingegen|—|0
o|Sie mag Katzen,|während ihr Mann Hunde liebt.|0
k|Er spart jeden Cent, während seine Frau gern Geld.|ausgibt|9|0
m|Ich arbeite viel, während er faul ist.|Ich arbeite viel, während er ist faul.|1|0
t|Anna spricht Englisch. Ihr Bruder spricht Französisch.|{Соедини через während||З'єднай через während}|Anna spricht Englisch, während ihr Bruder Französisch spricht.|0
u|{Я люблю горы, тогда как моя сестра любит море.||Я люблю гори, тоді як моя сестра любить море.}|Ich liebe die Berge, während meine Schwester das Meer liebt.;Ich liebe die Berge, wohingegen meine Schwester das Meer liebt.;Ich mag die Berge, während meine Schwester das Meer mag.|0
g|___ ich koche, deckst du den Tisch.|Während|—|1
x|{Где während — «пока» (время)?||Де während — «поки» (час)?}|Während ich dusche, klingelt das Telefon.;Er ist reich, während sie arm ist.;Während wir warteten, begann es zu regnen.;Sie ist ruhig, während er laut ist.|0,2|1
s|{время (пока)||час (поки)};{противопоставление||протиставлення}|Während ich lese, höre ich Musik.:0;Er ist groß, während sie klein ist.:1;Während der Film lief, schlief er ein.:0;Hier regnet es, während es dort sonnig ist.:1|1
m|Während ich koche, ich höre Radio.|Während ich koche, höre ich Radio.|2|1
g|Das Leben in der Stadt ist teuer, ___ es auf dem Land billiger ist.|wohingegen/während|—|2
k|Die Ärzte waren optimistisch, wohingegen die Familie skeptisch.|blieb|8|2
m|Wohingegen er arbeitet, schläft sie.|Er arbeitet, wohingegen sie schläft.|2|2
x|{Что можно поставить вместо während (тогда как)?||Що можна поставити замість während (тоді як)?}|wohingegen;trotzdem;deshalb;obwohl|0|2
g|In Berlin regnete es. In München ___ schien die Sonne.|dagegen/hingegen|—|3
o|Mein Vater ist sehr streng. Meine Mutter|ist dagegen ganz locker.|3
o|Der Test war leicht. Die Prüfung|war hingegen sehr schwer.|3
m|Er trinkt Bier. Dagegen trinkt sie Wein.|Er trinkt Bier. Dagegen sie trinkt Wein.|1|3
t|Tom isst viel Fleisch, während Lisa vegetarisch lebt.|{Скажи с dagegen (два предложения)||Скажи з dagegen (два речення)}|Tom isst viel Fleisch. Lisa lebt dagegen vegetarisch.;Tom isst viel Fleisch. Lisa dagegen lebt vegetarisch.;Tom isst viel Fleisch. Dagegen lebt Lisa vegetarisch.|3
s|{глагол в конце||дієслово в кінці};{глагол сразу после||дієслово одразу після}|während:0;dagegen:1;wohingegen:0;hingegen:1|3
g|Im Gegensatz ___ seiner Schwester ist er sehr sportlich.|zu|—|4
g|Im Gegensatz ___ Vorjahr gab es weniger Unfälle.|zum|—|4
e|Im Gegensatz zu meinen Bruder trinke ich keinen Kaffee.|meinen|meinem|4
t|Er ist sportlich, seine Schwester ist es nicht.|{Скажи с im Gegensatz zu||Скажи з im Gegensatz zu}|Im Gegensatz zu seiner Schwester ist er sportlich.;Er ist im Gegensatz zu seiner Schwester sportlich.|4
u|{В отличие от меня, он любит зиму.||На відміну від мене, він любить зиму.}|Im Gegensatz zu mir liebt er den Winter.;Im Gegensatz zu mir mag er den Winter.|4
g|Das Angebot war gut, ___ wir haben abgelehnt.|aber/doch|—|5
g|Das Angebot war gut. Wir haben es ___ abgelehnt.|jedoch/trotzdem|—|5
o|Das Wetter war schlecht, jedoch|hatten wir viel Spaß.|5|wir hatten viel Spaß.
x|{Где правильно?||Де правильно?}|Er ist reich, aber nicht glücklich.;Er ist reich, jedoch nicht glücklich.;Er ist reich. Er ist jedoch nicht glücklich.;Er ist reich. Jedoch ist er nicht glücklich.;Er ist reich, aber ist er nicht glücklich.|0,1,2,3|5
m|Ich wollte kommen, aber ich hatte keine Zeit.|Ich wollte kommen, aber hatte ich keine Zeit.|1|5
g|___ des Urlaubs habe ich viel gelesen.|Während|—|6
g|Während ___ Fahrt habe ich geschlafen.|der|—|6
e|Während die Pause trinken wir Kaffee.|die|der|6
m|Während des Konzerts schlief er ein.|Während das Konzert lief, schlief er ein.|12|6
q|während des Essens={во время еды||під час їжі};während ich esse={пока я ем||поки я їм};ich esse, während er arbeitet={я ем, а он работает||я їм, а він працює}|6"""),

"es_korrelat": ([
  ("Es kommen viele Gäste.", "es на 1-м месте только как заполнитель; глагол согласуется с настоящим подлежащим.", "es на 1-му місці лише як заповнювач; дієслово узгоджується зі справжнім підметом."),
  ("Heute kommen viele Gäste.", "Если 1-е место занято другим словом, es-заполнитель исчезает.", "Якщо 1-ше місце зайняте іншим словом, es-заповнювач зникає."),
  ("es gibt + Akk.", "Есть, имеется: es gibt + Akkusativ; глагол всегда в ед. числе: Es gibt zwei Parks.", "Є, існує: es gibt + Akkusativ; дієслово завжди в однині: Es gibt zwei Parks."),
  ("es regnet · es geht", "Безличное es — настоящее подлежащее, оно не исчезает: Heute regnet es.", "Безособове es — справжній підмет, воно не зникає: Heute regnet es."),
  ("Ich finde es gut, dass …", "es в главном предупреждает о dass- или zu-части.", "es у головному попереджає про dass- або zu-частину."),
  ("Dass …, finde ich gut.", "Если придаточное стоит первым, es не нужно.", "Якщо підрядне стоїть першим, es не потрібне."),
  ("Es wird getanzt.", "Пассив без подлежащего: es только на 1-м месте; иначе — Hier wird getanzt.", "Пасив без підмета: es тільки на 1-му місці; інакше — Hier wird getanzt."),
  ("Mir ist kalt.", "Mir ist kalt / schlecht / warm — без es; с es только впереди: Es ist mir kalt.", "Mir ist kalt / schlecht / warm — без es; з es тільки попереду: Es ist mir kalt.")], """
g|Es ___ viele Touristen in die Stadt.|kommen|—|0
g|Es ___ noch zwei Stühle.|fehlen|fehlen|0
e|Es kommt heute drei neue Kollegen.|kommt|kommen|0
m|Es fehlen noch zwei Stühle.|Es fehlt noch zwei Stühle.|1|0
x|{Где правильно?||Де правильно?}|Es kamen viele Leute.;Es kam viele Leute.;Es waren alle da.;Es war alle da.|0,2|0
t|Es kommen heute viele Gäste.|{Начни с «Heute»||Почни з «Heute»}|Heute kommen viele Gäste.|1
t|Es fehlen noch drei Schüler.|{Начни с «Noch»||Почни з «Noch»}|Noch fehlen drei Schüler.|1
e|Heute kommen es viele Gäste.|es|—|1
m|Es spielen Kinder im Hof.|Im Hof spielen es Kinder.|1|1
o|Gestern Abend|kamen viele Leute zum Konzert.|1
g|In unserer Straße ___ es zwei Bäckereien.|gibt|geben|2
g|Gibt es hier ___ Supermarkt?|einen|ein|2
e|Es geben hier viele Parks.|geben|gibt|2
e|Es gibt hier ein Supermarkt.|ein|einen|2
d|Gibt es hier ein Café?|Ja, es gibt eins um die Ecke.;Ja, es sind eins um die Ecke.;Ja, es gibt einer um die Ecke.|0|2
u|{В нашем городе есть два кинотеатра.||У нашому місті є два кінотеатри.}|In unserer Stadt gibt es zwei Kinos.;Es gibt zwei Kinos in unserer Stadt.|2
g|Heute regnet ___ schon wieder.|es|—|3
g|Wie geht ___ dir?|es|—|3
k|Heute schneit stark.|es|2|3
k|Gestern hat den ganzen Tag geregnet.|es|2|3
m|Morgen regnet es.|Morgen regnet.|1|3
x|{Где es нельзя убрать?||Де es не можна прибрати?}|Heute regnet es.;Es kommen viele Gäste.;Wie geht es dir?;Es wird hier getanzt.;Es klingelt.|0,2,4|3
g|Ich finde ___ toll, dass du kommst.|es|—|4
g|___ ist wichtig, pünktlich zu sein.|Es|—|4
o|Es ist schön,|dass ihr gekommen seid.|4
t|Dass er gewonnen hat, freut mich.|{Начни с «Es freut mich»||Почни з «Es freut mich»}|Es freut mich, dass er gewonnen hat.|4
u|{Жаль, что ты не можешь прийти.||Шкода, що ти не можеш прийти.}|Es ist schade, dass du nicht kommen kannst.;Ich finde es schade, dass du nicht kommen kannst.;Es tut mir leid, dass du nicht kommen kannst.|4
k|Ich halte für richtig, dass wir warten.|es|2|4
t|Es ist wichtig, dass du kommst.|{Начни с «Dass»||Почни з «Dass»}|Dass du kommst, ist wichtig.|5
t|Ich finde es gut, dass du Sport machst.|{Начни с «Dass»||Почни з «Dass»}|Dass du Sport machst, finde ich gut.|5
e|Dass du hier bist, freut es mich.|es|—|5
m|Pünktlich zu sein ist wichtig.|Pünktlich zu sein ist es wichtig.|1|5
d|Was ist für dich wichtig?|Dass meine Familie gesund ist, ist am wichtigsten.;Dass meine Familie gesund ist, ist es am wichtigsten.;Es dass meine Familie gesund ist.|0|5
g|___ wird hier nicht geraucht.|Es|—|6
g|Am Samstag ___ gefeiert.|wird|werden|6
e|Hier wird es nicht geraucht.|es|—|6
t|Es wird heute lange gearbeitet.|{Начни с «Heute»||Почни з «Heute»}|Heute wird lange gearbeitet.|6
m|Im Sommer wird viel gegrillt.|Im Sommer wird es viel gegrillt.|1|6
g|___ ist kalt. Mach bitte das Fenster zu.|Mir|ich|7
g|Ist ___ schlecht? Du bist so blass.|dir|du|7
m|Mir ist kalt.|Es ist mir kalt.|12|7
x|{Где правильно?||Де правильно?}|Mir ist kalt.;Es ist mir kalt.;Ich bin kalt.;Mich ist kalt.|0,1|7
u|{Мне жарко.||Мені спекотно.}|Mir ist heiß.;Mir ist warm.;Es ist mir heiß.;Es ist mir warm.|7
d|Warum ziehst du die Jacke an?|Mir ist kalt.;Ich bin kalt.;Mich ist kalt.|0|7"""),

"wortbildung": ([
  ("-ung · -heit · -keit = die", "-ung, -heit, -keit, -schaft, -ion, -tät — всегда женский род.", "-ung, -heit, -keit, -schaft, -ion, -tät — завжди жіночий рід."),
  ("-heit ↔ -keit", "-keit — после -ig, -lich, -bar, -sam, -er: Möglichkeit, Sauberkeit; иначе обычно -heit: Freiheit.", "-keit — після -ig, -lich, -bar, -sam, -er: Möglichkeit, Sauberkeit; інакше зазвичай -heit: Freiheit."),
  ("-chen · -lein = das", "Уменьшительные -chen, -lein — das, часто с умлаутом: das Häuschen.", "Зменшувальні -chen, -lein — das, часто з умлаутом: das Häuschen."),
  ("das Lesen", "Инфинитив как существительное — das, с большой буквы: das Schwimmen, beim Kochen.", "Інфінітив як іменник — das, з великої літери: das Schwimmen, beim Kochen."),
  ("der Lehrer · die Lehrerin", "-er — тот, кто делает (der); женщина — -in, часто с умлаутом: die Ärztin.", "-er — той, хто робить (der); жінка — -in, часто з умлаутом: die Ärztin."),
  ("-bar · -los · -voll · un-", "Прилагательные: -bar (можно сделать), -los (без), -voll (полный), un- (не-).", "Прикметники: -bar (можна зробити), -los (без), -voll (повний), un- (не-)."),
  ("die Haustür", "Сложное слово: род и множественное — по последнему слову.", "Складне слово: рід і множина — за останнім словом."),
  ("Arbeitszimmer", "Соединительное -s- после -ung, -heit, -keit, -ion и у Arbeit, Geburt, Liebe: Wohnungstür, Geburtstag.", "Сполучне -s- після -ung, -heit, -keit, -ion і в Arbeit, Geburt, Liebe: Wohnungstür, Geburtstag.")], """
g|___ Zeitung liegt auf dem Tisch.|Die|—|0
g|Wir haben ___ Einladung bekommen.|eine/die|—|0
s|der;die;das|Wohnung:1;Lehrer:0;Mädchen:2;Freiheit:1;Gesellschaft:1;Frühling:0;Häuschen:2;Nation:1|0
e|Der Meinung meines Chefs ist mir wichtig.|Der|Die|0
x|{Какие слова — die?||Які слова — die?}|Bildung;Gesundheit;Lehrling;Universität;Brötchen;Mannschaft|0,1,3,5|0
g|Danke für Ihre ___!|Freundlichkeit|freundlich|1
g|Gibt es eine ___, das zu ändern?|Möglichkeit|möglich|1
e|Die Schönkeit der Natur ist beeindruckend.|Schönkeit|Schönheit|1
e|Seine Ehrlichheit gefällt mir.|Ehrlichheit|Ehrlichkeit|1
s|-heit;-keit|frei:0;möglich:1;gesund:0;freundlich:1;schön:0;ehrlich:1;krank:0;sauber:1|1
g|Wir wohnen in einem kleinen ___.|Häuschen|Haus|2
g|Möchtest du noch ein ___ Kuchen?|Stückchen|Stück|2
e|Die Mädchen dort ist meine Tochter.|Die|Das|2
x|{Где das?||Де das?}|Brötchen;Fräulein;Kätzchen;Lehrerin;Tischlein;Zeitung|0,1,2,4|2
g|___ Lesen macht mir Spaß.|Das|—|3
g|Beim ___ höre ich Musik.|Kochen|kochen|3
e|Schwimmen ist gesund, aber das schwimmen im Winter ist kalt.|schwimmen|Schwimmen|3
t|Wenn ich Auto fahre, höre ich Radio.|{Скажи с «Beim …»||Скажи з «Beim …»}|Beim Autofahren höre ich Radio.;Beim Fahren höre ich Radio.|3
u|{Курение запрещено.||Куріння заборонено.}|Rauchen ist verboten.;Das Rauchen ist verboten.|3
g|Meine Schwester ist ___ von Beruf.|Ärztin|Arzt|4
g|Der ___ fährt den Bus.|Fahrer|fahren|4
g|Sie arbeitet als ___ in einer Schule.|Lehrerin|Lehrer|4
e|Meine Mutter ist Koch in einem Hotel.|Koch|Köchin|4
p|{женская форма||жіноча форма}|der Arzt=die Ärztin;der Koch=die Köchin;der Student=die Studentin;der Franzose=die Französin;der Kollege=die Kollegin|4
g|Das Wasser ist ___. Man kann es trinken.|trinkbar|trinken|5
g|Er hat keine Arbeit, er ist ___.|arbeitslos|Arbeit|5
g|Das geht nicht, das ist ___.|unmöglich|möglich|5
g|Das Essen hat keinen Geschmack, es ist ___.|geschmacklos|Geschmack|5
s|-bar;-los;-voll|ess-:0;hoffnungs-:1;liebe-:2;wasch-:0;arbeits-:1;humor-:2|5
m|Diese Pilze sind essbar.|Diese Pilze sind esslich.|1|5
g|___ Haustür ist offen.|Die|—|6
g|Wo ist ___ Kinderzimmer?|das|—|6
g|Ich brauche ___ neuen Kühlschrank.|einen|—|6
e|Das Hausaufgabe ist schwer.|Das|Die|6
x|{Где die?||Де die?}|Haustür;Kindergarten;Zahnbürste;Arbeitszimmer;Handtasche|0,2,4|6
s|der;die;das|Hausschlüssel:0;Tischlampe:1;Haustier:2;Handschuh:0;Briefmarke:1;Schlafzimmer:2|6
g|Der Schlüssel liegt neben der ___tür.|Wohnungs|Wohnung|7
g|Mein Bruder hat ein eigenes ___zimmer.|Arbeits|Arbeit|7
g|Heute ist mein ___tag!|Geburts|Geburt|7
e|Wo ist die Wohnungtür?|Wohnungtür|Wohnungstür|7
x|{Где правильно?||Де правильно?}|Arbeitszimmer;Arbeitzimmer;Zeitungsartikel;Zeitungartikel;Liebesbrief;Liebebrief|0,2,4|7
m|Heute ist mein Geburtstag.|Heute ist mein Geburttag.|1|7"""),

"nvv": ([
  ("treffen", "eine Entscheidung / eine Wahl / eine Vereinbarung / Maßnahmen treffen.", "eine Entscheidung / eine Wahl / eine Vereinbarung / Maßnahmen treffen."),
  ("stellen", "eine Frage / einen Antrag / eine Forderung / Bedingungen stellen; zur Verfügung stellen.", "eine Frage / einen Antrag / eine Forderung / Bedingungen stellen; zur Verfügung stellen."),
  ("nehmen", "Rücksicht nehmen auf, Abschied nehmen von, Stellung nehmen zu, in Anspruch nehmen, zur Kenntnis nehmen.", "Rücksicht nehmen auf, Abschied nehmen von, Stellung nehmen zu, in Anspruch nehmen, zur Kenntnis nehmen."),
  ("bringen", "zum Ausdruck bringen, zur Sprache bringen, in Ordnung bringen.", "zum Ausdruck bringen, zur Sprache bringen, in Ordnung bringen."),
  ("kommen", "in Frage kommen, zu dem Schluss kommen, ums Leben kommen, zur Sprache kommen.", "in Frage kommen, zu dem Schluss kommen, ums Leben kommen, zur Sprache kommen."),
  ("stellen ↔ stehen", "Кто-то делает ↔ состояние: zur Verfügung stellen ↔ zur Verfügung stehen; zur Diskussion stellen ↔ stehen.", "Хтось робить ↔ стан: zur Verfügung stellen ↔ zur Verfügung stehen; zur Diskussion stellen ↔ stehen."),
  ("eine Entscheidung treffen = entscheiden", "Многие пары = один глагол: Kritik üben = kritisieren, eine Frage stellen = fragen.", "Багато пар = одне дієслово: Kritik üben = kritisieren, eine Frage stellen = fragen."),
  ("zur · in · zum", "Предлог и артикль постоянные: zur Verfügung, in Kraft, zum Ausdruck, in Frage (без артикля).", "Прийменник і артикль сталі: zur Verfügung, in Kraft, zum Ausdruck, in Frage (без артикля)."),
  ("üben · ergreifen · leisten", "Kritik üben, Maßnahmen ergreifen, Hilfe leisten, einen Beitrag leisten.", "Kritik üben, Maßnahmen ergreifen, Hilfe leisten, einen Beitrag leisten.")], """
g|Der Vorstand hat eine wichtige Entscheidung ___.|getroffen|treffen|0
g|Wir müssen schnell Maßnahmen ___.|treffen/ergreifen|—|0
g|Die Firmen haben eine Vereinbarung ___.|getroffen|treffen|0
e|Hast du schon eine Entscheidung gemacht?|gemacht|getroffen|0
u|{Мы должны принять решение.||Ми маємо ухвалити рішення.}|Wir müssen eine Entscheidung treffen.;Wir müssen entscheiden.;Wir müssen uns entscheiden.|0
g|Darf ich Ihnen eine Frage ___?|stellen|—|1
g|Sie hat einen Antrag auf Elterngeld ___.|gestellt|stellen|1
g|Die Gewerkschaft ___ hohe Forderungen.|stellt|stellen|1
e|Ich möchte einen Antrag machen.|machen|stellen|1
x|{Что можно «stellen»?||Що можна «stellen»?}|eine Frage;einen Antrag;eine Entscheidung;Bedingungen;Rücksicht|0,1,3|1
g|Bitte nehmen Sie Rücksicht ___ die anderen Gäste.|auf|—|2
g|Wir haben Abschied ___ unseren Kollegen genommen.|von|—|2
g|Der Minister hat ___ zu den Vorwürfen genommen.|Stellung|—|2
g|Ich möchte Ihre Hilfe nicht zu lange in ___ nehmen.|Anspruch|—|2
q|Rücksicht nehmen=auf + Akk.;Abschied nehmen=von + Dat.;Stellung nehmen=zu + Dat.|2
e|Wir haben die Information zur Kenntnis gemacht.|gemacht|genommen|2
g|In seinem Brief bringt er seine Dankbarkeit zum ___.|Ausdruck|—|3
g|Ich möchte noch ein Problem zur ___ bringen.|Sprache|—|3
g|Kannst du das bis morgen in Ordnung ___?|bringen|—|3
e|Sie brachte das Thema zum Sprache.|zum|zur|3
m|Er brachte seine Freude zum Ausdruck.|Er brachte seine Freude zur Ausdruck.|1|3
g|Diese Wohnung kommt für uns nicht in ___.|Frage|—|4
g|Nach langer Diskussion kamen wir zu dem ___, dass wir warten sollten.|Schluss|—|4
g|Bei dem Unfall sind zwei Menschen ums Leben ___.|gekommen|kommen|4
d|Können Sie am Samstag arbeiten?|Nein, das kommt leider nicht in Frage.;Nein, das kommt leider nicht zur Frage.;Nein, das stellt leider keine Frage.|0|4
u|{Об этом не может быть и речи!||Про це не може бути й мови!}|Das kommt nicht in Frage!;Das kommt nicht infrage!|4
g|Wir stellen Ihnen ein Auto zur ___.|Verfügung|—|5
g|Das Zimmer ___ Ihnen ab Montag zur Verfügung.|steht|stehen|5
g|Diese Frage ___ heute nicht zur Diskussion.|steht|stehen|5
e|Der Vorschlag wird morgen zur Diskussion gestanden.|gestanden|gestellt|5
s|stellen;stehen|Wir … das Thema zur Diskussion.:0;Das Thema … zur Diskussion.:1;Die Firma … Laptops zur Verfügung.:0;Laptops … allen zur Verfügung.:1|5
t|Wir stellen Ihnen einen Parkplatz zur Verfügung.|{Скажи со stehen||Скажи зі stehen}|Ihnen steht ein Parkplatz zur Verfügung.;Ein Parkplatz steht Ihnen zur Verfügung.|5
q|eine Entscheidung treffen=entscheiden;Kritik üben=kritisieren;eine Frage stellen=fragen;Abschied nehmen=sich verabschieden;Hilfe leisten=helfen|6
t|Wir haben uns entschieden.|{Скажи с eine Entscheidung treffen||Скажи з eine Entscheidung treffen}|Wir haben eine Entscheidung getroffen.|6
t|Er kritisiert die Regierung.|{Скажи с Kritik üben||Скажи з Kritik üben}|Er übt Kritik an der Regierung.|6
t|Darf ich etwas fragen?|{Скажи с eine Frage stellen||Скажи з eine Frage stellen}|Darf ich eine Frage stellen?|6
m|Er hat Kritik an dem Plan geübt.|Er hat den Plan kritisiert.|12|6
g|Das neue Gesetz tritt im Mai in ___.|Kraft|—|7
g|Wir stellen Ihnen die Unterlagen ___ Verfügung.|zur|—|7
g|Er bringt seine Meinung deutlich ___ Ausdruck.|zum|—|7
e|Das kommt nicht in die Frage.|die|—|7
e|Das Gesetz tritt morgen in die Kraft.|die|—|7
x|{Где правильно?||Де правильно?}|zur Verfügung stellen;zu der Verfügung stellen;in Frage kommen;in die Frage kommen;zum Ausdruck bringen|0,2,4|7
g|Die Opposition ___ scharfe Kritik an der Regierung.|übt|üben|8
g|Die Regierung hat neue Maßnahmen ___.|ergriffen|ergreifen|8
g|Er hat am Unfallort Erste Hilfe ___.|geleistet|leisten|8
g|Jeder kann einen Beitrag zum Umweltschutz ___.|leisten|—|8
e|Sie machte Kritik an seinem Verhalten.|machte|übte|8
q|Kritik=üben;Maßnahmen=ergreifen;Hilfe=leisten;eine Frage=stellen|8"""),

"modal_subj": ([
  ("muss = sicher", "muss + инфинитив: вывод говорящего, «наверняка, должно быть».", "muss + інфінітив: висновок мовця, «напевно, мабуть»."),
  ("dürfte = wahrscheinlich", "dürfte + инфинитив: «вероятно»; в этом значении только dürfte.", "dürfte + інфінітив: «імовірно»; у цьому значенні тільки dürfte."),
  ("kann · könnte = möglich", "kann / könnte: «возможно»; könnte — осторожнее.", "kann / könnte: «можливо»; könnte — обережніше."),
  ("kann nicht = unmöglich", "kann nicht: «не может быть, исключено».", "kann nicht: «не може бути, виключено»."),
  ("soll = man sagt", "soll: «говорят, по сообщениям» — информация от других.", "soll: «кажуть, за повідомленнями» — інформація від інших."),
  ("will = er behauptet", "will: «он сам утверждает» — говорящий сомневается.", "will: «він сам стверджує» — мовець сумнівається."),
  ("muss … gewesen sein", "Прошлое: модальный + Partizip II + haben/sein: Er muss krank gewesen sein.", "Минуле: модальне + Partizip II + haben/sein: Er muss krank gewesen sein."),
  ("objektiv ↔ subjektiv", "Различай: Er muss arbeiten (обязан) ↔ Er muss krank sein (наверняка); Du sollst kommen (велели) ↔ Er soll reich sein (говорят).", "Розрізняй: Er muss arbeiten (мусить) ↔ Er muss krank sein (напевно); Du sollst kommen (веліли) ↔ Er soll reich sein (кажуть).")], """
g|Alle Fenster sind dunkel. Die Kinder ___ schon schlafen.|müssen|—|0
g|Er hat drei Häuser. Er ___ sehr reich sein.|muss|—|0
t|Ich bin sicher, dass er krank ist.|{Скажи с müssen||Скажи з müssen}|Er muss krank sein.|0
u|{Это, должно быть, её сестра.||Це, мабуть, її сестра.}|Das muss ihre Schwester sein.|0
d|Wo ist Peter? Sein Auto ist weg.|Er muss schon losgefahren sein.;Er muss schon losfahren sein.;Er soll schon losgefahren.|0|0
g|Es ist acht Uhr. Sie ___ jetzt im Büro sein.|dürfte|—|1
g|Das Paket ___ morgen ankommen.|dürfte|—|1
e|Ich schätze, das Konzert darf zwei Stunden dauern.|darf|dürfte|1
t|Wahrscheinlich ist er schon zu Hause.|{Скажи с dürfte||Скажи з dürfte}|Er dürfte schon zu Hause sein.|1
x|{Где «вероятно»?||Де «імовірно»?}|Er dürfte krank sein.;Er darf krank sein.;Das dürfte stimmen.;Das darf stimmen.|0,2|1
g|Ich weiß nicht, wo er ist. Er ___ beim Arzt sein.|könnte/kann|—|2
g|Wer hat angerufen? — Das ___ Anna gewesen sein.|könnte/kann|—|2
t|Vielleicht hat sie den Bus verpasst.|{Скажи с könnte||Скажи з könnte}|Sie könnte den Bus verpasst haben.|2
x|{Где «возможно»?||Де «можливо»?}|Er könnte recht haben.;Er kann recht haben.;Er muss recht haben.;Er soll recht haben.|0,1|2
d|Warum ist der Laden zu?|Es könnte ein Feiertag sein.;Es könnte ein Feiertag gewesen.;Es soll ein Feiertag sein könnte.|0|2
g|Das ___ nicht sein! Ich habe ihn gerade gesehen.|kann|—|3
g|Er ___ es nicht gewesen sein, er war im Urlaub.|kann|—|3
d|{Ты уверен, что это неправда.||Ти впевнений, що це неправда.}|Das kann nicht stimmen!;Das muss nicht stimmen!;Das soll nicht stimmen!|0|3
x|{Где «исключено»?||Де «виключено»?}|Er kann nicht der Täter sein.;Er muss nicht der Täter sein.;Er dürfte nicht der Täter sein.;Das kann nicht wahr sein.|0,3|3
u|{Не может быть, это ошибка!||Не може бути, це помилка!}|Das kann nicht sein, das ist ein Fehler!;Das kann nicht sein, das muss ein Fehler sein!|3
g|Der Film ___ sehr gut sein, sagen alle.|soll|—|4
g|In Bayern ___ es morgen schneien.|soll|—|4
e|Laut Zeitung will der Minister krank sein.|will|soll|4
t|Man sagt, dass das Restaurant sehr teuer ist.|{Скажи с sollen||Скажи з sollen}|Das Restaurant soll sehr teuer sein.|4
u|{Говорят, он живёт в Вене.||Кажуть, він живе у Відні.}|Er soll in Wien wohnen.;Er soll in Wien leben.|4
g|Er ___ den Unfall nicht gesehen haben — das glaube ich nicht.|will|—|5
g|Sie ___ eine berühmte Sängerin sein, aber niemand kennt sie.|will|—|5
e|Er soll Millionär sein, sagt er selbst.|soll|will|5
t|Er behauptet, dass er nichts gewusst hat.|{Скажи с wollen||Скажи з wollen}|Er will nichts gewusst haben.|5
s|soll ({говорят другие||кажуть інші});will ({сам утверждает||сам стверджує})|Laut Polizei … er geflohen sein.:0;Er sagt, er … nichts bemerkt haben.:1;Nach Gerüchten … sie bald heiraten.:0;Sie behauptet, sie … Ärztin sein.:1|5
g|Er muss krank ___ sein.|gewesen|sein|6
g|Sie soll das Geld gestohlen ___.|haben|—|6
g|Er will gestern zu Hause ___ sein.|geblieben|bleiben|6
e|Er muss den Bus verpasst sein.|sein|haben|6
t|Er hat bestimmt den Schlüssel verloren.|{Скажи с müssen||Скажи з müssen}|Er muss den Schlüssel verloren haben.|6
m|Sie muss schon gegangen sein.|Sie muss schon gegangen haben.|1|6
x|{Где правильно?||Де правильно?}|Er soll es gesagt haben.;Er soll es gesagt sein.;Sie dürfte schon angekommen sein.;Sie dürfte schon angekommen haben.|0,2|6
s|{обязан / велели||мусить / веліли};{предположение / слухи||припущення / чутки}|Er muss morgen arbeiten.:0;Er muss krank sein.:1;Du sollst sofort kommen.:0;Er soll sehr reich sein.:1;Ich muss noch einkaufen.:0;Das muss ein Fehler sein.:1|7
d|Warum geht Tom nicht ans Telefon?|Er muss noch schlafen.;Er muss schlafen gehen.;Er muss geschlafen.|0|7
x|{Где — предположение говорящего?||Де — припущення мовця?}|Sie muss sehr müde sein.;Sie muss früh aufstehen.;Das kann nicht stimmen.;Du kannst gehen.;Er dürfte bald kommen.|0,2,4|7
u|{Он должен прийти в восемь (так велел шеф).||Він має прийти о восьмій (так звелів шеф).}|Er soll um acht kommen.;Er soll um acht Uhr kommen.|7"""),
})


# --- вторая партия (02.12, вечер) ---
NEW_DE += [
 T("praep_akk", "A1", "für, ohne, durch, gegen, um, bis, entlang", "Предлоги с Akkusativ", "Прийменники з Akkusativ", ["malysh", "irina"],
   [[1, "После каких предлогов всегда Akkusativ?", "Після яких прийменників завжди Akkusativ?"],
    [0, "Запомни: durch, für, gegen, ohne, um — и ещё bis, entlang.", "Запам'ятай: durch, für, gegen, ohne, um — і ще bis, entlang.", "Das ist *für meinen* Bruder. Wir gehen *durch den* Park."],
    [0, "um — и «вокруг», и время: um acht Uhr. gegen — «против» и «около»: gegen acht.", "um — і «навколо», і час: um acht Uhr. gegen — «проти» і «близько»: gegen acht.", "Wir sitzen *um den* Tisch. Ich komme *gegen* acht."],
    [1, "А «без тебя»?", "А «без тебе»?"],
    [0, "ohne + Akk.: ohne dich. И часто без артикля: ohne Zucker.", "ohne + Akk.: ohne dich. І часто без артикля: ohne Zucker.", "Kaffee *ohne* Milch, bitte. Ich gehe nicht *ohne dich*."]],
   [["durch", "durch den Park · durch die Stadt · durchs Fenster"], ["für", "für meinen Sohn · für dich · für zwei Wochen"],
    ["gegen", "gegen den Baum · gegen acht ({около||близько})"], ["ohne", "ohne dich · ohne Zucker"], ["um", "um den Tisch · um acht Uhr"],
    ["bis", "bis Montag · bis morgen · bis zum Bahnhof"], ["entlang", "den Fluss entlang ({после слова||після слова})"]],
   [["Das Geschenk ist für ___ Vater.", ["mein", "meinen", "meinem"], 1, "für + Akk. → meinen", "für + Akk. → meinen"],
    ["Wir laufen durch ___ Wald.", ["den", "dem", "der"], 0, "durch + Akk. → den", "durch + Akk. → den"],
    ["Ich trinke Tee ohne ___.", ["Zucker", "den Zucker", "dem Zucker"], 0, "ohne + вещество — без артикля", "ohne + речовина — без артикля"],
    ["Der Film beginnt ___ 20 Uhr.", ["am", "um", "im"], 1, "точное время → um", "точний час → um"],
    ["Er fährt gegen ___ Baum.", ["der", "den", "dem"], 1, "gegen + Akk. → den", "gegen + Akk. → den"]]),

 T("indefinit", "A2", "jemand, niemand, man, einer, keiner, welche", "Кто-то, никто, man, один, ни одного", "Хтось, ніхто, man, один, жодного", ["lyuda", "amir"],
   [[1, "Как сказать «кто-то звонит»?", "Як сказати «хтось дзвонить»?"],
    [0, "jemand — кто-то, niemand — никто. Глагол — как у er.", "jemand — хтось, niemand — ніхто. Дієслово — як у er.", "*Jemand* klingelt. *Niemand* weiß es."],
    [0, "man — «люди вообще»: в Akk. — einen, в Dat. — einem.", "man — «люди взагалі»: в Akk. — einen, в Dat. — einem.", "*Man* sagt, … Das macht *einen* müde. Das kann *einem* passieren."],
    [1, "А «у меня есть один», «у меня нет ни одного»?", "А «у мене є один», «у мене немає жодного»?"],
    [0, "einer / eine / eins и keiner / keine / keins — вместо существительного. Во множественном — welche.", "einer / eine / eins і keiner / keine / keins — замість іменника. У множині — welche.", "Hast du einen Stift? — Ja, ich habe *einen*. / Nein, ich habe *keinen*. Ich habe noch *welche*."]],
   [["jemand · niemand", "Nom. jemand · Akk. jemanden · Dat. jemandem"], ["man", "Nom. man · Akk. einen · Dat. einem"],
    ["einer · eine · eins", "Da kommt einer. · Ich habe eins."], ["keiner · keine · keins", "Ich habe keinen. · Keiner kommt."],
    ["welche", "Ich habe noch welche. ({мн. ч.||множина})"], ["irgend-", "irgendwo · irgendwann · irgendwer · irgendwas"],
    ["man ≠ Mann", "man ({люди вообще||люди взагалі}) · der Mann ({мужчина||чоловік})"]],
   [["___ hat mein Fahrrad genommen.", ["Jemand", "Man", "Niemand"], 0, "кто-то → jemand", "хтось → jemand"],
    ["Hast du einen Kuli? — Nein, ich habe ___.", ["keiner", "keinen", "kein"], 1, "der Kuli, Akk. → keinen", "der Kuli, Akk. → keinen"],
    ["In Deutschland trinkt ___ viel Kaffee.", ["jemand", "man", "einer"], 1, "люди вообще → man", "люди взагалі → man"],
    ["Brauchst du Eier? — Nein, ich habe noch ___.", ["welche", "eins", "keiner"], 0, "мн. ч. → welche", "множина → welche"],
    ["Der Lärm macht ___ nervös.", ["man", "einen", "einem"], 1, "man в Akk. → einen", "man в Akk. → einen"]]),

 T("damit_um", "B1", "um … zu · damit · zum Lesen · wozu?", "Цель: um … zu, damit, zum", "Мета: um … zu, damit, zum", ["vitya", "rosa"],
   [[1, "«Чтобы» — это um … zu или damit?", "«Щоб» — це um … zu чи damit?"],
    [0, "Если подлежащее одно — um … zu, инфинитив в конце.", "Якщо підмет один — um … zu, інфінітив у кінці.", "Ich lerne Deutsch, *um* in Wien *zu arbeiten*."],
    [0, "Если подлежащие разные — damit, глагол в конце.", "Якщо підмети різні — damit, дієслово в кінці.", "Ich spreche langsam, *damit* du mich *verstehst*."],
    [1, "А коротко?", "А коротко?"],
    [0, "zum + существительное или für.", "zum + іменник або für.", "Das Messer ist *zum Schneiden*. Ich lerne *für* die Prüfung."]],
   [["um … zu", "{одно подлежащее||один підмет}: Ich spare, um ein Auto zu kaufen."], ["damit", "{разные подлежащие||різні підмети}: Ich spare, damit meine Kinder studieren können."],
    ["um … anzurufen", "{отделяемые||відокремлювані}: um dich anzurufen"], ["zum + Nomen", "zum Lesen · zum Einkaufen"],
    ["für + Akk.", "für die Prüfung · für den Urlaub"], ["Wozu? · Wofür?", "Wozu brauchst du das?"],
    ["damit = {этим||цим}", "Hier ist ein Stift. Damit schreibe ich."]],
   [["Ich lerne viel, ___ die Prüfung zu bestehen.", ["damit", "um", "für"], 1, "одно подлежащее → um … zu", "один підмет → um … zu"],
    ["Ich erkläre es noch einmal, ___ alle es verstehen.", ["um", "damit", "zu"], 1, "разные подлежащие → damit", "різні підмети → damit"],
    ["Er ruft an, um einen Termin ___.", ["machen", "zu machen", "macht"], 1, "um … zu + Inf.", "um … zu + Inf."],
    ["Ich gehe in die Stadt, um ___.", ["einzukaufen", "zu einkaufen", "einkaufen"], 0, "отделяемый: ein-zu-kaufen", "відокремлюваний: ein-zu-kaufen"],
    ["Ich brauche eine Brille ___ Lesen.", ["zum", "zur", "für"], 0, "das Lesen → zum Lesen", "das Lesen → zum Lesen"]]),

 T("passiversatz", "B2", "ist zu machen · lässt sich machen · machbar · man", "Замена пассива", "Заміна пасиву", ["igor", "danya"],
   [[1, "«Das Formular ist auszufüllen» — что это значит?", "«Das Formular ist auszufüllen» — що це означає?"],
    [0, "sein + zu + инфинитив = пассив с müssen или können.", "sein + zu + інфінітив = пасив з müssen або können.", "Das Formular *ist auszufüllen*. = Es *muss ausgefüllt werden*."],
    [0, "«Можно сделать» — sich lassen или прилагательное на -bar.", "«Можна зробити» — sich lassen або прикметник на -bar.", "Das Problem *lässt sich lösen*. = Es *ist lösbar*."],
    [1, "А «мне подарили книгу»?", "А «мені подарували книжку»?"],
    [0, "В разговоре — bekommen + Partizip II.", "У розмові — bekommen + Partizip II.", "Ich *habe* ein Buch *geschenkt bekommen*."]],
   [["sein + zu + Inf.", "Das ist zu erledigen. = muss / kann erledigt werden"], ["sich lassen + Inf.", "Das lässt sich ändern. = kann geändert werden"],
    ["-bar", "machbar · lesbar · essbar · unlösbar"], ["-lich", "verständlich · erhältlich · unvermeidlich"],
    ["man", "Man repariert das Auto. = Das Auto wird repariert."], ["bekommen + PII", "Ich bekomme das Paket geliefert."],
    ["nicht zu + Inf.", "Das ist nicht zu glauben! = {невозможно||неможливо}"]],
   [["Die Rechnung ist bis Freitag zu ___.", ["bezahlt", "bezahlen", "bezahlen werden"], 1, "sein + zu + Inf.", "sein + zu + Inf."],
    ["Das Fenster lässt ___ nicht öffnen.", ["es", "sich", "man"], 1, "sich lassen", "sich lassen"],
    ["Diesen Text kann man gut lesen. Er ist gut ___.", ["lesbar", "leslich", "gelesen"], 0, "можно прочитать → lesbar", "можна прочитати → lesbar"],
    ["Das ist nicht zu ___!", ["glauben", "geglaubt", "glaubt"], 0, "nicht zu + Inf. = невозможно", "nicht zu + Inf. = неможливо"],
    ["Ich habe zum Geburtstag ein Fahrrad geschenkt ___.", ["geworden", "bekommen", "gelassen"], 1, "bekommen + PII", "bekommen + PII"]]),
]


NEW_DRILL_DE.update({
"praep_akk": ([
  ("durch · für · gegen · ohne · um", "Эти пять предлогов всегда с Akkusativ: den, einen, meinen, mich.", "Ці п'ять прийменників завжди з Akkusativ: den, einen, meinen, mich."),
  ("durchs · fürs · ums", "В разговоре сливаются: durch das → durchs, für das → fürs, um das → ums.", "У розмові зливаються: durch das → durchs, für das → fürs, um das → ums."),
  ("um: Ort · Zeit", "um — вокруг (um den Tisch) и точное время (um acht Uhr).", "um — навколо (um den Tisch) і точний час (um acht Uhr)."),
  ("gegen: gegen · ungefähr", "gegen — против, о (gegen die Wand) и «около» о времени (gegen acht).", "gegen — проти, об (gegen die Wand) і «близько» про час (gegen acht)."),
  ("für + Zeit ↔ seit", "für — на срок: für zwei Wochen; seit — с прошлого до сейчас (+ Dat.).", "für — на термін: für zwei Wochen; seit — з минулого дотепер (+ Dat.)."),
  ("ohne Zucker · ohne dich", "ohne часто без артикля: ohne Zucker, ohne Geld; местоимение — Akk.: ohne dich.", "ohne часто без артикля: ohne Zucker, ohne Geld; займенник — Akk.: ohne dich."),
  ("bis · bis zum", "bis + время или город без артикля: bis Montag, bis Wien; с артиклем — bis zum / bis zur.", "bis + час або місто без артикля: bis Montag, bis Wien; з артиклем — bis zum / bis zur."),
  ("den Fluss entlang", "entlang обычно после существительного: den Fluss entlang.", "entlang зазвичай після іменника: den Fluss entlang.")], """
g|Ich kaufe Blumen für ___ Mutter.|meine|mein-|0
g|Das Auto fährt durch ___ Tunnel.|den|—|0
g|Wir sind gegen ___ Plan.|den|—|0
e|Das Geschenk ist für meinem Bruder.|meinem|meinen|0
s|Akk.;Dat.|für:0;mit:1;ohne:0;bei:1;durch:0;von:1;gegen:0;zu:1|0
x|{Где правильно?||Де правильно?}|für dich;für dir;ohne mich;ohne mir;gegen ihn;gegen ihm|0,2,4|0
u|{Это для тебя.||Це для тебе.}|Das ist für dich.|0
g|Er schaut ___ Fenster.|durchs/durch das|—|1
g|Danke ___ Geschenk!|fürs/für das|—|1
q|durch das=durchs;für das=fürs;um das=ums|1
m|Wir laufen ums Haus.|Wir laufen um das Haus.|12|1
g|Der Kurs beginnt ___ neun Uhr.|um|—|2
g|Wir sitzen ___ den Tisch.|um|—|2
g|Die Erde dreht sich um ___ Sonne.|die|—|2
e|Ich komme am acht Uhr.|am|um|2
d|Wann fährt der Zug?|Um 7:15 Uhr.;Am 7:15 Uhr.;Im 7:15 Uhr.|0|2
g|Ich komme so ___ acht, nicht genau um acht.|gegen|—|3
g|Der Ball fliegt gegen ___ Wand.|die|—|3
g|Bist du für oder ___ den Vorschlag?|gegen|—|3
e|Das Auto ist gegen dem Baum gefahren.|dem|den|3
u|{Я против этой идеи.||Я проти цієї ідеї.}|Ich bin gegen diese Idee.|3
g|Wir fahren ___ zwei Wochen nach Spanien.|für|—|4
g|Ich wohne ___ drei Jahren in Wien.|seit|—|4
e|Ich bleibe seit eine Woche in Berlin.|seit|für|4
m|Ich miete das Auto für drei Tage.|Ich miete das Auto seit drei Tage.|1|4
x|{Где правильно?||Де правильно?}|Ich lerne seit einem Jahr Deutsch.;Ich lerne für einem Jahr Deutsch.;Wir fahren für eine Woche weg.;Wir fahren seit eine Woche weg.|0,2|4
g|Ich trinke Kaffee ohne ___.|Milch|die Milch|5
g|Ohne ___ gehe ich nicht!|dich|du|5
g|Er ist ohne ___ Jacke rausgegangen.|seine/eine|—|5
e|Ich gehe nicht ohne dir.|dir|dich|5
u|{Чай без сахара, пожалуйста.||Чай без цукру, будь ласка.}|Tee ohne Zucker, bitte.;Einen Tee ohne Zucker, bitte.|5
g|Ich arbeite heute ___ 18 Uhr.|bis|—|6
g|Gehen Sie bis ___ Ampel und dann links.|zur|—|6
g|Bis ___! Tschüss!|morgen/bald/später|—|6
e|Wir fahren bis den Bahnhof.|den|zum|6
d|Wie lange dauert der Kurs?|Bis Freitag.;Bis den Freitag.;Bis dem Freitag.|0|6
g|Wir gehen den Fluss ___.|entlang|—|7
g|Fahren Sie diese Straße ___.|entlang|—|7
o|Wir spazieren|den Strand entlang.|7
m|Wir gehen den Fluss entlang.|Wir gehen entlang den Fluss.|1|7"""),

"indefinit": ([
  ("jemand · niemand", "jemand — кто-то, niemand — никто; глагол как у er: Jemand ruft an.", "jemand — хтось, niemand — ніхто; дієслово як у er: Jemand ruft an."),
  ("jemanden · niemandem", "Akk. — jemanden, niemanden; Dat. — jemandem, niemandem (в разговоре и без окончания).", "Akk. — jemanden, niemanden; Dat. — jemandem, niemandem (у розмові й без закінчення)."),
  ("man → einen · einem", "man — только Nom.; Akk. — einen, Dat. — einem; глагол как у er.", "man — тільки Nom.; Akk. — einen, Dat. — einem; дієслово як у er."),
  ("einer · eine · eins", "Вместо существительного: einer (m), eine (f), eins (n); Akk. m — einen.", "Замість іменника: einer (m), eine (f), eins (n); Akk. m — einen."),
  ("keiner · keine · keins", "Отрицание: keiner, keine, keins; Akk. m — keinen.", "Заперечення: keiner, keine, keins; Akk. m — keinen."),
  ("welche", "Мн. ч. и неисчисляемое: welche = какие-то, немного: Ich habe noch welche.", "Множина і незлічуване: welche = якісь, трохи: Ich habe noch welche."),
  ("irgendwo · irgendwann", "irgend- = где-нибудь, когда-нибудь: irgendwo, irgendwann, irgendwer, irgendwas.", "irgend- = десь, колись: irgendwo, irgendwann, irgendwer, irgendwas."),
  ("man ≠ Mann", "man (люди вообще) — с маленькой буквы и с одним n; der Mann — мужчина.", "man (люди взагалі) — з малої літери й з одним n; der Mann — чоловік.")], """
g|___ hat an der Tür geklopft.|Jemand|—|0
g|Ich habe gerufen, aber ___ hat geantwortet.|niemand/keiner|—|0
e|Jemand haben meine Tasche genommen.|haben|hat|0
d|Ist hier jemand?|Nein, hier ist niemand.;Nein, hier ist jemand.;Nein, hier sind niemand.|0|0
u|{Никто не знает.||Ніхто не знає.}|Niemand weiß es.;Keiner weiß es.;Niemand weiß das.;Keiner weiß das.|0
g|Kennst du ___ in Berlin?|jemanden/jemand|—|1
g|Ich habe es ___ erzählt.|niemandem/niemand|—|1
g|Er spricht mit ___.|niemandem|niemand|1
e|Ich habe niemanden davon erzählt.|niemanden|niemandem|1
p|jemand|Nom.=jemand;Akk.=jemanden/jemand;Dat.=jemandem/jemand|1
g|Hier darf ___ nicht rauchen.|man|—|2
g|So ein Wetter macht ___ müde.|einen|man|2
g|Das kann ___ passieren.|einem|man|2
e|Das freut man.|man|einen|2
e|Hier sprechen man Deutsch.|sprechen|spricht|2
t|Hier wird nicht geraucht.|{Скажи с man||Скажи з man}|Hier raucht man nicht.;Man raucht hier nicht.|2
g|Hast du einen Regenschirm? — Ja, ich habe ___.|einen|—|3
g|Ich brauche ein Messer. Hast du ___?|eins/eines|—|3
g|Hier ist eine Gabel, aber ich brauche noch ___.|eine|—|3
e|Wo ist hier ein Bus? — Dort kommt einen.|einen|einer|3
s|einer;eine;eins|der Stift:0;die Tasse:1;das Glas:2;der Tisch:0;die Lampe:1;das Buch:2|3
g|Hast du ein Auto? — Nein, ich habe ___.|keins/keines|—|4
g|Hast du einen Bruder? — Nein, ich habe ___.|keinen|—|4
g|___ von uns war schon in Japan.|Keiner|—|4
e|Hast du eine Idee? — Nein, ich habe keinen.|keinen|keine|4
d|Gibt es hier einen Supermarkt?|Nein, hier gibt es keinen.;Nein, hier gibt es keiner.;Nein, hier gibt es kein.|0|4
g|Hast du Kekse? — Ja, ich habe noch ___.|welche|—|5
g|Wir brauchen Milch. — Ich kaufe ___.|welche|—|5
e|Möchtest du Erdbeeren? Ich habe noch eins.|eins|welche|5
x|{Где правильно?||Де правильно?}|Ich habe noch welche.;Ich habe noch eine Äpfel.;Brauchst du welche?;Ich habe keine.|0,2,3|5
g|Ich habe meine Brille ___ liegen lassen.|irgendwo|—|6
g|Lass uns ___ mal zusammen essen.|irgendwann|—|6
g|Hat ___ eine Frage? — Nein? Gut.|irgendwer/jemand|—|6
u|{Мы где-то видели этот фильм.||Ми десь бачили цей фільм.}|Wir haben den Film irgendwo gesehen.;Wir haben diesen Film irgendwo gesehen.;Wir haben den Film schon irgendwo gesehen.;Wir haben diesen Film schon irgendwo gesehen.|6
q|irgendwo={где-то||десь};irgendwann={когда-нибудь||колись};irgendwer={кто-нибудь||хтось};irgendwas={что-нибудь||щось}|6
g|In Österreich isst ___ gern Schnitzel.|man|—|7
g|Der ___ dort ist mein Chef.|Mann|—|7
e|Hier kann Mann gut essen.|Mann|man|7
m|Man sagt, er ist reich.|Mann sagt, er ist reich.|1|7"""),

"damit_um": ([
  ("um … zu", "Одно подлежащее: um … zu + инфинитив в конце.", "Один підмет: um … zu + інфінітив у кінці."),
  ("damit + Verb am Ende", "Разные подлежащие: damit + глагол в конце.", "Різні підмети: damit + дієслово в кінці."),
  ("um anzurufen", "Отделяемые: zu между приставкой и корнем — anzurufen, einzukaufen.", "Відокремлювані: zu між префіксом і коренем — anzurufen, einzukaufen."),
  ("damit ↔ um … zu", "Подлежащее одно — лучше um … zu; разные — только damit.", "Підмет один — краще um … zu; різні — тільки damit."),
  ("zum Lesen · für", "Коротко: zum + существительное (zum Lesen), für + Akk. (für die Prüfung).", "Коротко: zum + іменник (zum Lesen), für + Akk. (für die Prüfung)."),
  ("Wozu? · Wofür?", "Вопрос о цели: Wozu? / Wofür? — ответ um … zu, damit или für.", "Питання про мету: Wozu? / Wofür? — відповідь um … zu, damit або für."),
  ("damit = mit dem", "damit как наречие = «этим, с этим»: Hier ist ein Messer. Damit schneidest du Brot.", "damit як прислівник = «цим, з цим»: Hier ist ein Messer. Damit schneidest du Brot."),
  ("Um … zu …, + Verb", "Если цель впереди — главное начинается с глагола: Um fit zu bleiben, mache ich Sport.", "Якщо мета попереду — головне починається з дієслова: Um fit zu bleiben, mache ich Sport.")], """
g|Ich fahre nach Berlin, ___ meine Freundin zu besuchen.|um|—|0
g|Sie spart Geld, um eine Reise zu ___.|machen|—|0
o|Ich gehe in die Bibliothek,|um ein Buch zu leihen.|0
e|Ich lerne Deutsch, um in Wien arbeiten.|arbeiten|zu arbeiten|0
t|Ich lerne Deutsch. Ich will in Wien studieren.|{Соедини через um … zu||З'єднай через um … zu}|Ich lerne Deutsch, um in Wien zu studieren.|0
u|{Я встаю рано, чтобы успеть на автобус.||Я встаю рано, щоб встигнути на автобус.}|Ich stehe früh auf, um den Bus zu erreichen.;Ich stehe früh auf, um den Bus nicht zu verpassen.;Ich stehe früh auf, um den Bus zu bekommen.;Ich stehe früh auf, damit ich den Bus erreiche.|0
g|Ich spreche langsam, ___ du mich verstehst.|damit|—|1
g|Mach das Fenster zu, damit das Baby nicht ___.|aufwacht|aufwachen|1
o|Ich gebe dir meine Nummer,|damit du mich anrufen kannst.|1
k|Ich schreibe es auf, damit du es nicht.|vergisst|8|1
m|Wir helfen ihr, damit sie schneller fertig ist.|Wir helfen ihr, damit ist sie schneller fertig.|1|1
u|{Говори громче, чтобы все слышали.||Говори голосніше, щоб усі чули.}|Sprich lauter, damit alle dich hören.;Sprich lauter, damit dich alle hören.;Sprich lauter, damit alle es hören.;Sprich lauter, damit es alle hören.;Sprich lauter, damit alle hören.|1
g|Ich gehe in den Supermarkt, um ___.|einzukaufen|einkaufen|2
g|Er nimmt das Handy, um seine Mutter ___.|anzurufen|anrufen|2
e|Ich rufe an, um mich zuanmelden.|zuanmelden|anzumelden|2
p|um … zu|anrufen=um anzurufen;einkaufen=um einzukaufen;aufstehen=um aufzustehen;mitkommen=um mitzukommen|2
g|Ich arbeite viel, ___ meine Kinder studieren können.|damit|—|3
g|Ich arbeite viel, ___ mir ein Haus zu kaufen.|um|—|3
s|um … zu;damit|Ich lerne, … (ich) bestehe die Prüfung.:0;Ich erkläre es, … (du) verstehst es.:1;Er spart, … (er) kauft ein Auto.:0;Sie kocht, … (die Kinder) essen etwas.:1;Wir laufen, … (wir) bleiben fit.:0|3
e|Ich mache das Licht an, um du besser siehst.|um|damit|3
m|Er trainiert, um zu gewinnen.|Er trainiert, damit er gewinnt.|12|3
x|{Где правильно?||Де правильно?}|Ich komme, um dir zu helfen.;Ich komme, damit ich dir helfe.;Ich komme, um du mir hilfst.;Ich komme, damit du mir hilfst.|0,1,3|3
g|Ich brauche eine Brille ___ Lesen.|zum|—|4
g|Wir haben keine Zeit ___ Kochen.|zum|—|4
g|Ich lerne ___ die Prüfung.|für|—|4
e|Das Geld ist zum den Urlaub.|zum|für|4
t|Ich brauche das Messer, um Brot zu schneiden.|{Скажи короче: zum …||Скажи коротше: zum …}|Ich brauche das Messer zum Brotschneiden.;Ich brauche das Messer zum Schneiden.|4
q|um zu lesen=zum Lesen;um einzukaufen=zum Einkaufen;um zu schlafen=zum Schlafen;um zu arbeiten=zum Arbeiten|4
g|___ brauchst du so viel Geld?|Wozu/Wofür|—|5
d|Wozu lernst du Deutsch?|Um in Wien zu arbeiten.;Für in Wien arbeiten.;Damit in Wien arbeiten.|0|5
d|Wofür brauchst du den Laptop?|Für die Arbeit.;Für arbeiten.;Um die Arbeit.|0|5
u|{Зачем тебе это?||Навіщо тобі це?}|Wozu brauchst du das?;Wofür brauchst du das?|5
g|Hier ist ein Löffel. ___ kannst du die Suppe essen.|Damit|—|6
x|{Где damit = «этим, с этим»?||Де damit = «цим, з цим»?}|Ich habe einen Schlüssel. Damit öffne ich die Tür.;Ich spreche laut, damit alle mich hören.;Was machst du damit?;Ich spare, damit wir reisen können.|0,2|6
d|Was machst du mit dem Hammer?|Damit repariere ich den Stuhl.;Damit ich den Stuhl repariere.;Um den Stuhl reparieren.|0|6
m|Ich habe ein Wörterbuch. Damit übersetze ich Texte.|Ich habe ein Wörterbuch. Damit ich übersetze Texte.|1|6
o|Um fit zu bleiben,|mache ich jeden Tag Sport.|7
t|Ich mache Sport, um fit zu bleiben.|{Начни с Um||Почни з Um}|Um fit zu bleiben, mache ich Sport.|7
m|Damit wir pünktlich sind, fahren wir früh los.|Damit wir pünktlich sind, wir fahren früh los.|1|7
k|Um Geld zu sparen, ich zu Fuß.|gehe|4|7"""),

"passiversatz": ([
  ("ist zu machen = muss", "sein + zu + инфинитив = должен быть сделан: Die Miete ist pünktlich zu zahlen.", "sein + zu + інфінітив = має бути зроблено: Die Miete ist pünktlich zu zahlen."),
  ("ist zu machen = kann", "sein + zu + инфинитив = может быть сделан: Das ist leicht zu verstehen. Nicht zu glauben!", "sein + zu + інфінітив = може бути зроблено: Das ist leicht zu verstehen. Nicht zu glauben!"),
  ("lässt sich machen", "sich lassen + инфинитив = можно сделать: Die Tür lässt sich nicht schließen.", "sich lassen + інфінітив = можна зробити: Die Tür lässt sich nicht schließen."),
  ("-bar", "-bar = можно сделать: lösbar, essbar, machbar; un-…-bar — нельзя: unlösbar.", "-bar = можна зробити: lösbar, essbar, machbar; un-…-bar — не можна: unlösbar."),
  ("-lich", "-lich в том же смысле: verständlich, erhältlich, unvermeidlich.", "-lich у тому самому значенні: verständlich, erhältlich, unvermeidlich."),
  ("man", "man + актив вместо пассива: Man baut hier eine Schule.", "man + актив замість пасиву: Man baut hier eine Schule."),
  ("bekommen + Partizip II", "Разговорный пассив получателя: Ich bekomme das Essen geliefert.", "Розмовний пасив отримувача: Ich bekomme das Essen geliefert."),
  ("Passiv → Ersatz", "Перестрой: kann nicht repariert werden → ist nicht zu reparieren / lässt sich nicht reparieren / ist nicht reparierbar.", "Перебудуй: kann nicht repariert werden → ist nicht zu reparieren / lässt sich nicht reparieren / ist nicht reparierbar.")], """
g|Die Miete ist bis zum Ersten zu ___.|zahlen/bezahlen|—|0
g|Der Antrag ist schriftlich ___ stellen.|zu|—|0
g|Die Hausaufgaben sind bis morgen zu ___.|machen|—|0
e|Das Formular ist vollständig auszufüllt.|auszufüllt|auszufüllen|0
t|Das Formular muss unterschrieben werden.|{Скажи с sein + zu||Скажи з sein + zu}|Das Formular ist zu unterschreiben.|0
g|Die Aufgabe ist leicht zu ___.|lösen|—|1
g|Das ist kaum zu ___!|glauben|glauben|1
g|Er ist nicht ___ erreichen.|zu|—|1
m|Die Schrift ist kaum zu lesen.|Die Schrift ist kaum zu gelesen.|1|1
d|Ist der Weg schwer zu finden?|Nein, er ist leicht zu finden.;Nein, er ist leicht zu gefunden.;Nein, er ist leicht finden.|0|1
u|{Это невозможно понять.||Це неможливо зрозуміти.}|Das ist nicht zu verstehen.;Das lässt sich nicht verstehen.;Das ist unverständlich.;Das ist nicht zu begreifen.|1
g|Das Problem lässt ___ leicht lösen.|sich|—|2
g|Der Fleck ___ sich nicht entfernen.|lässt|lassen|2
o|Das|lässt sich nicht ändern.|2
e|Die Tür lässt sich nicht geschlossen.|geschlossen|schließen|2
t|Das kann man leicht erklären.|{Скажи с sich lassen||Скажи з sich lassen}|Das lässt sich leicht erklären.|2
g|Diese Pilze kann man essen. Sie sind ___.|essbar|essen|3
g|Das Problem kann man nicht lösen. Es ist ___.|unlösbar|lösen|3
g|Ist das bis Montag ___?|machbar|machen|3
e|Das Wasser ist nicht trinklich.|trinklich|trinkbar|3
x|{Где «можно сделать»?||Де «можна зробити»?}|machbar;essbar;dankbar;waschbar;sichtbar|0,1,3,4|3
g|Ihre Erklärung war sehr ___.|verständlich|verstehen|4
g|Das Buch ist in jeder Buchhandlung ___.|erhältlich|erhalten|4
g|Ein Streit war ___.|unvermeidlich|vermeiden|4
s|-bar;-lich|ess-:0;verständ-:1;les-:0;erhält-:1;wasch-:0;unvermeid-:1|4
m|Der Text ist verständlich.|Der Text ist verstehbar.|1|4
g|Hier baut ___ eine neue Schule.|man|—|5
t|Das Auto wird repariert.|{Скажи с man||Скажи з man}|Man repariert das Auto.|5
t|Hier wird Deutsch gesprochen.|{Скажи с man||Скажи з man}|Hier spricht man Deutsch.;Man spricht hier Deutsch.|5
e|Man haben das Fenster geöffnet.|haben|hat|5
u|{Здесь не курят.||Тут не курять.}|Hier raucht man nicht.;Man raucht hier nicht.;Hier wird nicht geraucht.|5
g|Ich habe zum Geburtstag ein Buch geschenkt ___.|bekommen|—|6
g|Wir bekommen das Sofa morgen ___.|geliefert|liefern|6
e|Er hat den Schaden ersetzt geworden.|geworden|bekommen|6
t|Mir wurde ein Job angeboten.|{Скажи с bekommen||Скажи з bekommen}|Ich habe einen Job angeboten bekommen.;Ich bekam einen Job angeboten.|6
x|{Где разговорный пассив с bekommen?||Де розмовний пасив з bekommen?}|Ich bekomme die Pizza geliefert.;Ich bekomme eine Pizza.;Sie hat ein Auto geschenkt bekommen.;Er bekommt Hunger.|0,2|6
t|Das Gerät kann nicht repariert werden.|{Скажи с sein + zu||Скажи з sein + zu}|Das Gerät ist nicht zu reparieren.|7
t|Der Fehler kann nicht korrigiert werden.|{Скажи с sich lassen||Скажи з sich lassen}|Der Fehler lässt sich nicht korrigieren.|7
t|Der Text kann gut gelesen werden.|{Скажи с -bar||Скажи з -bar}|Der Text ist gut lesbar.|7
q|kann gemacht werden=ist machbar;muss bezahlt werden=ist zu bezahlen;kann nicht geändert werden=lässt sich nicht ändern;kann gegessen werden=ist essbar|7
x|{Что значит «Das ist nicht zu ändern»?||Що означає «Das ist nicht zu ändern»?}|Das kann nicht geändert werden.;Das lässt sich nicht ändern.;Das muss nicht geändert werden.;Das soll geändert werden.|0,1|7"""),
})


# цепочки (f) для новых тем — 02.12, вечер
for _tid, _src in {
"wortstellung": "f|Ich gehe heute ins Kino.|{Начни с «Heute»||Почни з «Heute»}=Heute gehe ich ins Kino.;{Добавь will||Додай will}=Heute will ich ins Kino gehen.;{Спроси друга: Willst du …?||Запитай друга: Willst du …?}=Willst du heute ins Kino gehen?|2",
"lassen": "f|Ich lasse das Auto reparieren.|Perfekt=Ich habe das Auto reparieren lassen.;{Начни: Ich bin froh, dass …||Почни: Ich bin froh, dass …}=Ich bin froh, dass ich das Auto habe reparieren lassen.|5",
"folge": "f|Es regnete. Wir blieben zu Hause.|{Соедини через deshalb||З'єднай через deshalb}=Es regnete, deshalb blieben wir zu Hause. / Es regnete. Deshalb blieben wir zu Hause.;{Скажи через sodass||Скажи через sodass}=Es regnete, sodass wir zu Hause blieben. / Es regnete, so dass wir zu Hause blieben.;{Добавь «so stark»: so …, dass||Додай «so stark»: so …, dass}=Es regnete so stark, dass wir zu Hause blieben.|4",
"damit_um": "f|Ich lerne Deutsch. Ich will in Wien arbeiten.|{Соедини: um … zu||З'єднай: um … zu}=Ich lerne Deutsch, um in Wien zu arbeiten.;{Начни с Um||Почни з Um}=Um in Wien zu arbeiten, lerne ich Deutsch.|7",
"modal_subj": "f|Er ist bestimmt krank.|{Скажи с muss||Скажи з muss}=Er muss krank sein.;{В прошлое||У минуле}=Er muss krank gewesen sein.|6",
"passiversatz": "f|Das Problem kann gelöst werden.|{Скажи с sich lassen||Скажи з sich lassen}=Das Problem lässt sich lösen.;{Скажи с -bar||Скажи з -bar}=Das Problem ist lösbar.;{Скажи с sein + zu||Скажи з sein + zu}=Das Problem ist zu lösen.|7",
}.items():
    NEW_DRILL_DE[_tid] = (NEW_DRILL_DE[_tid][0], NEW_DRILL_DE[_tid][1].rstrip() + "\n" + _src)
