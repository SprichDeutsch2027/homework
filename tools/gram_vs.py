# -*- coding: utf-8 -*-
"""Грамматика: «Сравни» — похожие правила рядом (контрастные тесты между темами).
Собирает tools/gram_build.py в words/data/gram/<язык>_vs.json; в приложении — #/gram/vs-<id> (gram.js, viewGramVs).
Набор: id (vs-…), уровень, заголовок (без кириллицы), ru, uk, герои, связанные темы, шпаргалка (таблица, {ru||uk}), грани, задания (формат tools/gram_drill_de.py)."""


def V(id, lv, t, ru, uk, cast, topics, table, facets, src):
    return dict(id=id, lv=lv, t=t, ru=ru, uk=uk, cast=cast, topics=topics, table=table, facets=facets, src=src)


VS_DE = [
 V("vs-wenn", "B1", "wenn · als · wann · ob", "Когда, если, ли: wenn, als, wann, ob", "Коли, якщо, чи: wenn, als, wann, ob", ["lyuda", "igor"], ["wenn_als", "indirekt"],
   [["als", "{один раз или период в прошлом||один раз або період у минулому}: Als ich Kind war, …"],
    ["wenn", "{каждый раз · сейчас и в будущем · условие||щоразу · зараз і в майбутньому · умова}: Immer wenn …, Wenn du kommst, …"],
    ["wann", "{вопрос о времени, и в косвенном вопросе||питання про час, і в непрямому питанні}: Wann kommst du? Ich weiß nicht, wann …"],
    ["ob", "{«ли» — вопрос да / нет внутри предложения||«чи» — питання так / ні всередині речення}: Ich weiß nicht, ob …"]],
   [("als: einmal, Vergangenheit", "als — одно событие или один период в прошлом: Als ich zehn war, …", "als — одна подія або один період у минулому: Als ich zehn war, …"),
    ("wenn: immer · Zukunft", "wenn — каждый раз (и в прошлом!) или сейчас / в будущем: Immer wenn …, Wenn ich komme, …", "wenn — щоразу (і в минулому!) або зараз / у майбутньому: Immer wenn …, Wenn ich komme, …"),
    ("wenn: Bedingung", "wenn = если: Wenn es regnet, bleibe ich zu Hause.", "wenn = якщо: Wenn es regnet, bleibe ich zu Hause."),
    ("wann: Frage", "wann — вопрос о времени, и прямой, и косвенный: Weißt du, wann der Zug fährt?", "wann — питання про час, і пряме, і непряме: Weißt du, wann der Zug fährt?"),
    ("ob: ja oder nein", "ob = ли: Ich weiß nicht, ob er kommt. (не wenn!)", "ob = чи: Ich weiß nicht, ob er kommt. (не wenn!)")], """
g|___ ich ein Kind war, wohnten wir in Kyjiw.|Als|—|0
g|___ ich gestern nach Hause kam, war niemand da.|Als|—|0
g|Immer ___ ich Oma besuchte, backte sie Kuchen.|wenn|—|1
g|___ ich nächstes Jahr in Berlin bin, besuche ich dich.|Wenn|—|1
g|___ du Zeit hast, ruf mich an!|Wenn|—|2
g|___ hast du Geburtstag?|Wann|—|3
g|Ich weiß nicht, ___ der Film beginnt.|wann|—|3
g|Ich weiß nicht, ___ er heute kommt.|ob|—|4
g|Kannst du mir sagen, ___ das stimmt?|ob|—|4
e|Wenn ich 2015 nach Wien zog, sprach ich kein Deutsch.|Wenn|Als|0
e|Als ich Zeit habe, helfe ich dir.|Als|Wenn|1
e|Weißt du, wenn der Bus kommt? — Um acht.|wenn|wann|3
e|Ich frage mich, wenn er die Wahrheit sagt.|wenn|ob|4
s|als;wenn;wann;ob|… ich klein war (einmal, früher):0;… ich Zeit habe (immer):1;… beginnt der Kurs? (Frage):2;… er kommt? (ja oder nein):3;… es regnet (Bedingung):1;… wir uns kennengelernt haben (einmal):0|0
x|{Где правильно?||Де правильно?}|Als ich jung war, …;Wenn ich jung war, …;Immer wenn es regnete, …;Immer als es regnete, …;Ich weiß nicht, ob …;Ich weiß nicht, wenn …|0,2,4|1
d|Kommt Anna heute?|Ich weiß nicht, ob sie kommt.;Ich weiß nicht, wenn sie kommt.;Ich weiß nicht, als sie kommt.|0|4
d|Wann hast du Deutsch gelernt?|Als ich in Wien gewohnt habe.;Wenn ich in Wien gewohnt habe.;Wann ich in Wien gewohnt habe.|0|0
d|Wann rufst du mich an?|Wenn ich zu Hause bin.;Als ich zu Hause bin.;Ob ich zu Hause bin.|0|1
m|Jedes Mal, wenn er kam, brachte er Blumen.|Jedes Mal, als er kam, brachte er Blumen.|1|1
m|Wenn das Wetter gut ist, gehen wir schwimmen.|Ob das Wetter gut ist, gehen wir schwimmen.|1|2
u|{Я не знаю, придёт ли он.||Я не знаю, чи прийде він.}|Ich weiß nicht, ob er kommt.|4
u|{Когда мы были в Берлине, шёл дождь.||Коли ми були в Берліні, йшов дощ.}|Als wir in Berlin waren, regnete es.;Als wir in Berlin waren, hat es geregnet.|0
u|{Если будет дождь, мы останемся дома.||Якщо буде дощ, ми залишимося вдома.}|Wenn es regnet, bleiben wir zu Hause.|2
l|___ ich klein war, wohnten wir auf dem Land. Immer ___ es Sommer wurde, fuhren wir an den See. Heute weiß ich nicht mehr, ___ wir zum letzten Mal dort waren, und ich weiß nicht, ___ das Haus noch steht.|Als;wenn;wann;ob|0"""),

 V("vs-kasus", "A2", "Akkusativ oder Dativ?", "Akkusativ или Dativ?", "Akkusativ чи Dativ?", ["irina", "vitya"], ["akkusativ", "dativ", "wechselpraep", "praep_akk"],
   [["Akk.", "für · ohne · durch · gegen · um"], ["Dat.", "mit · bei · zu · von · aus · nach · seit"],
    ["wo? → Dat. · wohin? → Akk.", "in · an · auf · über · unter · vor · hinter · neben · zwischen"],
    ["{глаголы + Dat.||дієслова + Dat.}", "helfen · danken · gefallen · gehören · antworten"], ["{глаголы + Akk.||дієслова + Akk.}", "sehen · brauchen · fragen · besuchen · anrufen"]],
   [("für · ohne → Akk.", "für, ohne, durch, gegen, um — всегда Akkusativ.", "für, ohne, durch, gegen, um — завжди Akkusativ."),
    ("mit · bei → Dat.", "mit, bei, zu, von, aus, nach, seit — всегда Dativ.", "mit, bei, zu, von, aus, nach, seit — завжди Dativ."),
    ("wo? → Dat.", "Предлог места + где? → Dativ: im Park, auf dem Tisch.", "Прийменник місця + де? → Dativ: im Park, auf dem Tisch."),
    ("wohin? → Akk.", "Предлог места + куда? → Akkusativ: in den Park, auf den Tisch.", "Прийменник місця + куди? → Akkusativ: in den Park, auf den Tisch."),
    ("helfen · danken → Dat.", "Глаголы с Dativ: helfen, danken, gefallen, gehören, antworten.", "Дієслова з Dativ: helfen, danken, gefallen, gehören, antworten."),
    ("fragen · anrufen → Akk.", "⚠ fragen, anrufen, besuchen — с Akkusativ: Ich frage den Lehrer. Ich rufe dich an.", "⚠ fragen, anrufen, besuchen — з Akkusativ: Ich frage den Lehrer. Ich rufe dich an.")], """
g|Das Geschenk ist für ___ Vater.|meinen|mein-|0
g|Ohne ___ Hilfe schaffe ich das nicht.|deine|dein-|0
g|Ich fahre mit ___ Bus.|dem|—|1
g|Wir wohnen bei ___ Eltern.|meinen|mein-|1
g|Das Buch liegt auf ___ Tisch.|dem|—|2
g|Die Kinder spielen hinter ___ Haus.|dem|—|2
g|Ich lege das Buch auf ___ Tisch.|den|—|3
g|Wir gehen in ___ Park.|den|—|3
g|Kannst du ___ helfen?|mir|ich|4
g|Der Film gefällt ___ nicht.|mir|ich|4
g|Ich frage ___ Lehrer.|den|—|5
g|Ich rufe ___ morgen an.|dich|du|5
e|Wir fahren mit unseren Auto.|unseren|unserem|1
e|Er hängt das Bild an der Wand.|der|die|3
e|Ich danke dich für alles.|dich|dir|4
e|Ich habe meiner Mutter gefragt.|meiner|meine|5
s|Akk.;Dat.|für:0;mit:1;ohne:0;aus:1;gegen:0;seit:1;um:0;bei:1|0
s|Dat. (wo?);Akk. (wohin?)|Ich bin … Büro.:0;Ich gehe … Büro.:1;Das Bild hängt … Wand.:0;Ich stelle die Vase … Tisch.:1;Die Katze liegt … Sofa.:0|2
x|{Какие глаголы с Dativ?||Які дієслова з Dativ?}|helfen;fragen;danken;besuchen;gefallen;anrufen|0,2,4|4
m|Ich besuche meinen Opa.|Ich besuche meinem Opa.|1|5
d|Wo ist das Handy?|Auf dem Tisch.;Auf den Tisch.;Auf der Tisch.|0|2
d|Wohin hast du den Schlüssel gelegt?|In die Schublade.;In der Schublade.;In dem Schublade.|0|3
u|{Я помогаю брату.||Я допомагаю братові.}|Ich helfe meinem Bruder.;Ich helfe dem Bruder.|4
u|{Спроси учителя!||Запитай учителя!}|Frag den Lehrer!;Frag deinen Lehrer!;Frag die Lehrerin!;Frag deine Lehrerin!|5
p|Akk. oder Dat.?|für (der Mann)=den Mann;mit (der Mann)=dem Mann;ohne (die Frau)=die Frau;bei (die Frau)=der Frau;gegen (das Kind)=das Kind;zu (das Kind)=dem Kind|0"""),

 V("vs-zeiten", "B1", "Perfekt oder Präteritum?", "Perfekt или Präteritum?", "Perfekt чи Präteritum?", ["rosa", "danya"], ["perfekt", "praeteritum", "war_hatte", "plusquam"],
   [["{разговор, письмо другу||розмова, лист другові}", "Perfekt: Ich habe gestern Pizza gegessen."], ["{книга, новости, сказка||книжка, новини, казка}", "Präteritum: Er öffnete die Tür und ging hinaus."],
    ["sein · haben · Modalverben", "{и в разговоре — Präteritum||і в розмові — Präteritum}: war, hatte, konnte, musste"],
    ["{ещё раньше||ще раніше}", "Plusquamperfekt: hatte gegessen, war gefahren"]],
   [("gesprochen: Perfekt", "В разговоре о прошлом — Perfekt: Ich habe … gemacht.", "У розмові про минуле — Perfekt: Ich habe … gemacht."),
    ("geschrieben: Präteritum", "В книгах, новостях, сказках — Präteritum: Es war einmal …", "У книжках, новинах, казках — Präteritum: Es war einmal …"),
    ("war · hatte · konnte", "sein, haben и модальные и в разговоре обычно в Präteritum.", "sein, haben і модальні й у розмові зазвичай у Präteritum."),
    ("Plusquamperfekt", "Что было ещё раньше другого прошлого — hatte / war + Partizip II.", "Що було ще раніше за інше минуле — hatte / war + Partizip II.")], """
g|Was ___ du gestern ___? — Ich habe gelesen.|hast … gemacht|machen|0
g|Wir ___ am Wochenende an den See ___.|sind … gefahren|fahren|0
g|Gestern ___ ich keine Zeit.|hatte|haben|2
g|Ich ___ gestern krank, deshalb bin ich zu Hause geblieben.|war|sein|2
g|Ich ___ leider nicht kommen, ich musste arbeiten.|konnte|können|2
g|Es ___ einmal ein König, der drei Töchter hatte.|war|sein|1
g|Am Montag ___ der Minister nach Brüssel.|reiste|reisen|1
g|Bevor wir ins Kino gingen, ___ wir schon gegessen.|hatten|haben|3
e|Gestern habe ich keine Zeit gehatt.|gehatt|gehabt|0
m|Ich habe gestern keine Zeit gehabt.|Ich hatte gestern keine Zeit.|12|2
x|{Что звучит естественно в разговоре?||Що звучить природно в розмові?}|Ich hatte keine Zeit.;Ich habe gestern einen Film gesehen.;Ich sah gestern einen Film.;Ich musste lange arbeiten.|0,1,3|0
s|{разговор: Perfekt||розмова: Perfekt};{текст, новости: Präteritum||текст, новини: Präteritum}|Hast du schon gegessen?:0;Der König starb im Jahr 1888.:1;Ich habe dich gestern angerufen.:0;Die Polizei fand das Auto im Wald.:1;Wir sind nach Rom geflogen.:0|0
t|Ich esse ein Eis.|{Расскажи другу: вчера (Perfekt)||Розкажи другові: учора (Perfekt)}|Ich habe gestern ein Eis gegessen.;Gestern habe ich ein Eis gegessen.|0
t|Der Prinz kommt zum Schloss.|{Как в сказке: Präteritum||Як у казці: Präteritum}|Der Prinz kam zum Schloss.|1
t|Ich bin müde.|{Вчера, как в разговоре||Учора, як у розмові}|Ich war gestern müde.;Gestern war ich müde.|2
w|Als ich ankam, hatten die anderen schon gegessen.|die anderen essen;ich komme an|3
w|Nachdem der Film begonnen hatte, kamen wir ins Kino.|der Film beginnt;wir kommen ins Kino|3
d|Wie war dein Wochenende?|Super! Wir sind an den See gefahren.;Super! Wir haben an den See gefahren.;Super! Wir sind an den See gefahrt.|0|0
u|{Вчера мы были дома.||Учора ми були вдома.}|Gestern waren wir zu Hause.;Wir waren gestern zu Hause.|2
l|Gestern ___ (sein) ich sehr müde. Ich ___ (haben) viel Arbeit und ___ (können) nicht früher gehen. Am Abend habe ich nur noch ___ (fernsehen).|war;hatte;konnte;ferngesehen|2"""),

 V("vs-grund", "B1", "weil · denn · deshalb · obwohl · trotzdem", "Причина, следствие, уступка: weil, denn, deshalb, obwohl, trotzdem", "Причина, наслідок, допуст: weil, denn, deshalb, obwohl, trotzdem", ["vitya", "nika"], ["weil", "konnektoren", "folge"],
   [["weil · da · obwohl", "…, weil ich krank bin. ({глагол в конце||дієслово в кінці})"], ["denn · aber · und", "…, denn ich bin krank. ({позиция 0||позиція 0})"],
    ["deshalb · trotzdem", "…, deshalb bleibe ich zu Hause. ({глагол сразу||дієслово одразу})"], ["{причина||причина}", "weil · da · denn"],
    ["{следствие||наслідок}", "deshalb · deswegen · darum · also"], ["{вопреки||всупереч}", "obwohl · trotzdem · aber"]],
   [("weil · da: Verb am Ende", "Причина в придаточном: weil / da … глагол в конце.", "Причина в підрядному: weil / da … дієслово в кінці."),
    ("denn: Position 0", "Причина в главном: denn + обычный порядок слов.", "Причина в головному: denn + звичайний порядок слів."),
    ("deshalb: Folge, Verb sofort", "Следствие: deshalb / deswegen / darum + сразу глагол.", "Наслідок: deshalb / deswegen / darum + одразу дієслово."),
    ("obwohl: Verb am Ende", "Вопреки, придаточное: obwohl … глагол в конце.", "Всупереч, підрядне: obwohl … дієслово в кінці."),
    ("trotzdem: Verb sofort", "Вопреки, наречие: trotzdem + сразу глагол.", "Всупереч, прислівник: trotzdem + одразу дієслово."),
    ("Grund ↔ Folge", "Не перепутай направление: weil — причина, deshalb — следствие; obwohl / trotzdem — вопреки.", "Не переплутай напрямок: weil — причина, deshalb — наслідок; obwohl / trotzdem — всупереч.")], """
g|Ich bleibe zu Hause, ___ ich krank bin.|weil/da|—|0
g|Ich bleibe zu Hause, ___ ich bin krank.|denn|—|1
g|Ich bin krank, ___ bleibe ich zu Hause.|deshalb/deswegen/darum|—|2
g|Ich gehe spazieren, ___ es regnet.|obwohl|—|3
g|Es regnet, ___ gehe ich spazieren.|trotzdem|—|4
o|Er lernt viel, weil|er die Prüfung bestehen will.|0
o|Er lernt viel, denn|er will die Prüfung bestehen.|1
o|Sie ist müde, trotzdem|arbeitet sie weiter.|4
m|Ich komme nicht, weil ich keine Zeit habe.|Ich komme nicht, weil ich habe keine Zeit.|1|0
m|Ich komme nicht, denn ich habe keine Zeit.|Ich komme nicht, denn habe ich keine Zeit.|1|1
m|Es ist kalt, trotzdem gehen wir baden.|Es ist kalt, trotzdem wir gehen baden.|1|4
e|Ich bin müde, obwohl gehe ich ins Bett.|obwohl|deshalb|5
e|Er hat kein Geld, weil kauft er nichts.|weil|deshalb|5
e|Sie ist krank, deshalb geht sie zur Arbeit.|deshalb|trotzdem|5
s|{глагол в конце||дієслово в кінці};{глагол сразу||дієслово одразу};{обычный порядок||звичайний порядок}|weil:0;deshalb:1;denn:2;obwohl:0;trotzdem:1;aber:2;darum:1;da:0|0
t|Ich habe Hunger. Ich esse ein Brot.|{Соедини через deshalb||З'єднай через deshalb}|Ich habe Hunger, deshalb esse ich ein Brot.;Ich habe Hunger. Deshalb esse ich ein Brot.|2
t|Ich habe Hunger. Ich esse nichts.|{Соедини через obwohl||З'єднай через obwohl}|Ich esse nichts, obwohl ich Hunger habe.;Obwohl ich Hunger habe, esse ich nichts.|3
u|{Идёт дождь, поэтому мы дома.||Іде дощ, тому ми вдома.}|Es regnet, deshalb sind wir zu Hause.;Es regnet, deshalb bleiben wir zu Hause.;Es regnet. Deshalb sind wir zu Hause.;Es regnet, darum sind wir zu Hause.|2
t|Ich esse ein Brot, weil ich Hunger habe.|{Скажи с denn||Скажи з denn}|Ich esse ein Brot, denn ich habe Hunger.|1
d|Warum lernst du Deutsch?|Weil ich in Deutschland arbeite.;Denn ich arbeite in Deutschland.;Deshalb arbeite ich in Deutschland.|0|0
u|{Хотя он устал, он работает.||Хоча він утомився, він працює.}|Obwohl er müde ist, arbeitet er.;Er arbeitet, obwohl er müde ist.|3
u|{Он устал, но всё равно работает.||Він утомився, але все одно працює.}|Er ist müde, trotzdem arbeitet er.;Er ist müde. Trotzdem arbeitet er.;Er ist müde, aber er arbeitet trotzdem.|4"""),

 V("vs-adj", "B1", "der gute · ein guter · guter", "Окончания прилагательных: после der, после ein, без артикля", "Закінчення прикметників: після der, після ein, без артикля", ["amir", "lyuda"], ["adj_der", "adj_ein"],
   [["der / dieser + Adj.", "Nom. -e ({и Akk. f, n||і Akk. f, n}) · {остальное||решта} -en: der gute Wein, den guten Wein"],
    ["ein / mein / kein + Adj.", "{где у ein нет окончания, сигнал на прилагательном||де в ein немає закінчення, сигнал на прикметнику}: ein guter Wein, ein gutes Bier"],
    ["{без артикля||без артикля}", "{окончание как у der||закінчення як у der}: guter Wein, gutes Bier, kalte Milch"], ["Dat. · Gen.", "{почти всегда||майже завжди} -en: mit dem / einem guten Freund"]],
   [("der gute · das gute", "После der / die / das в Nom. (и die / das в Akk.) — -e.", "Після der / die / das у Nom. (і die / das в Akk.) — -e."),
    ("den guten · dem guten", "После der-слова в остальных случаях и во мн. ч. — -en.", "Після der-слова в решті випадків і в множині — -en."),
    ("ein guter · ein gutes", "После ein без окончания сигнал рода — на прилагательном: ein guter Mann, ein gutes Kind.", "Після ein без закінчення сигнал роду — на прикметнику: ein guter Mann, ein gutes Kind."),
    ("einen guten · einem guten", "После einen, einem, einer, meinen … — -en.", "Після einen, einem, einer, meinen … — -en."),
    ("guter Wein · kaltes Wasser", "Без артикля прилагательное берёт окончание артикля: guter Wein (der), kaltes Wasser (das).", "Без артикля прикметник бере закінчення артикля: guter Wein (der), kaltes Wasser (das).")], """
g|Der ___ Mann ist mein Nachbar.|alte|alt|0
g|Das ___ Auto gehört mir.|neue|neu|0
g|Ich kaufe den ___ Pullover.|warmen|warm|1
g|Mit dem ___ Zug fahren wir nach Hause.|letzten|letzt-|1
g|Ein ___ Mann wohnt neben mir.|alter|alt|2
g|Das ist ein ___ Auto.|neues|neu|2
g|Ich kaufe einen ___ Pullover.|warmen|warm|3
g|Mit meinem ___ Freund gehe ich ins Kino.|besten|best-|3
g|Ich trinke gern ___ Kaffee.|schwarzen|schwarz|4
g|___ Wasser ist gesund.|Kaltes|kalt|4
g|Bei ___ Wetter bleibe ich zu Hause.|schlechtem|schlecht|4
e|Das kleines Kind schläft.|kleines|kleine|0
e|Er ist ein guten Lehrer.|guten|guter|2
e|Wir wohnen in einem große Haus.|große|großen|3
e|Ich esse gern frische Brot.|frische|frisches|4
p|gut + Wein (der)|der … Wein=gute;ein … Wein=guter;… Wein ({без артикля||без артикля})=guter;den … Wein (Akk.)=guten;einen … Wein (Akk.)=guten|2
p|neu + Auto (das)|das … Auto=neue;ein … Auto=neues;… Auto ({без артикля||без артикля})=neues;mit dem … Auto=neuen;mit einem … Auto=neuen|1
s|-e;-er;-es;-en|der … Mann:0;ein … Mann:1;ein … Kind:2;den … Mann:3;mit dem … Kind:3;das … Kind:0;… Wasser:2|0
x|{Где правильно?||Де правильно?}|ein netter Mann;ein nette Mann;der nette Mann;der netter Mann;mit einem netten Mann|0,2,4|2
d|Was möchtest du trinken?|Ein kaltes Bier, bitte.;Ein kalte Bier, bitte.;Ein kalter Bier, bitte.|0|2
u|{У меня новая машина.||У мене нова машина.}|Ich habe ein neues Auto.;Ich habe einen neuen Wagen.|2"""),

 V("vs-zu", "B1", "Infinitiv mit zu oder ohne zu?", "Инфинитив: с zu или без?", "Інфінітив: із zu чи без?", ["igor", "rosa"], ["zu_inf", "modal", "damit_um", "lassen"],
   [["{без zu||без zu}", "können · müssen · wollen · dürfen · sollen · möchten · werden · lassen · sehen · hören · gehen · bleiben"],
    ["{с zu||з zu}", "versuchen · vergessen · anfangen · aufhören · Lust haben · Es ist wichtig, …"], ["um · ohne · statt", "{всегда с zu||завжди з zu}"],
    ["anrufen → anzurufen", "{zu внутри отделяемых||zu всередині відокремлюваних}"], ["brauchen", "nicht brauchen + zu: Du brauchst nicht zu kommen."]],
   [("Modalverb ohne zu", "После модальных, möchte и werden — инфинитив без zu.", "Після модальних, möchte і werden — інфінітив без zu."),
    ("lassen · sehen · gehen ohne zu", "lassen, sehen, hören, gehen, bleiben, lernen + инфинитив без zu.", "lassen, sehen, hören, gehen, bleiben, lernen + інфінітив без zu."),
    ("versuchen · vergessen + zu", "Большинство других глаголов и выражений — с zu: Ich versuche zu schlafen.", "Більшість інших дієслів і виразів — із zu: Ich versuche zu schlafen."),
    ("um … zu · ohne … zu", "um, ohne, statt — всегда с zu.", "um, ohne, statt — завжди із zu."),
    ("anzurufen", "Отделяемые: zu между приставкой и глаголом: anzurufen.", "Відокремлювані: zu між префіксом і дієсловом: anzurufen."),
    ("brauchen nicht zu", "nicht brauchen + zu = не нужно.", "nicht brauchen + zu = не треба.")], """
e|Ich muss heute zu arbeiten.|zu|—|0
e|Er möchte zu schlafen.|zu|—|0
e|Wir gehen heute Abend zu tanzen.|zu|—|1
e|Ich lasse mein Auto zu reparieren.|zu|—|1
e|Ich versuche, dich verstehen.|verstehen|zu verstehen|2
e|Ich habe vergessen, die Tür abschließen.|abschließen|abzuschließen|4
e|Du brauchst nicht kommen.|kommen|zu kommen|5
g|Es ist wichtig, pünktlich ___ sein.|zu|—|2
g|Ich habe keine Lust, heute ___ kochen.|zu|—|2
g|Hast du vergessen, mich ___?|anzurufen|anrufen|4
g|Er ging, ohne Tschüss ___ sagen.|zu|—|3
g|Ich spare, um ein Auto ___ kaufen.|zu|—|3
e|Ich lerne Deutsch, um in Wien arbeiten.|arbeiten|zu arbeiten|3
g|Du brauchst heute nicht ___ arbeiten.|zu|—|5
s|{без zu||без zu};{с zu||з zu}|Ich kann … schwimmen.:0;Ich versuche, … schwimmen.:1;Ich höre ihn … singen.:0;Ich habe Lust, … tanzen.:1;Wir gehen … einkaufen.:0;Es ist schön, … reisen.:1;Er will … schlafen.:0|0
m|Ich höre die Kinder singen.|Ich höre die Kinder zu singen.|1|1
m|Er fängt an zu lachen.|Er fängt an lachen.|1|2
x|{После каких глаголов инфинитив без zu?||Після яких дієслів інфінітив без zu?}|können;versuchen;lassen;vergessen;sehen;anfangen;möchten|0,2,4,6|1
k|Ich habe keine Zeit, das Buch lesen.|zu|6|2
p|zu + Infinitiv|anrufen=anzurufen;einkaufen=einzukaufen;mitkommen=mitzukommen;aufräumen=aufzuräumen;verstehen=zu verstehen|4
u|{Мне не нужно рано вставать.||Мені не треба рано вставати.}|Ich brauche nicht früh aufzustehen.;Ich muss nicht früh aufstehen.|5
u|{Я пытаюсь понять.||Я намагаюся зрозуміти.}|Ich versuche zu verstehen.;Ich versuche, es zu verstehen.|2
d|Kommst du mit ins Kino?|Ich kann leider nicht mitkommen.;Ich kann leider nicht mitzukommen.;Ich kann leider nicht zu mitkommen.|0|0"""),
]


VS_EN = [
 V("vs-past-pp", "A2", "Past Simple or Present Perfect?", "Past Simple или Present Perfect?", "Past Simple чи Present Perfect?", ["danya", "irina"], ["past", "presperf", "pp_past"],
   [["Past Simple", "{закончено, есть время в прошлом||завершено, є час у минулому}: yesterday · last week · in 2019 · ago · When …?"],
    ["Present Perfect", "{результат сейчас, опыт, не закончено||результат зараз, досвід, не завершено}: ever · never · just · already · yet · this week · since · for"],
    ["{ловушка||пастка}", "I have lived here for 5 years ({живу до сих пор||живу досі}) · I lived there for 5 years ({уже нет||вже ні})"],
    ["When …? · What time …?", "{всегда Past Simple||завжди Past Simple}: When did you arrive?"]],
   [("yesterday · ago → Past", "Есть законченное время в прошлом — Past Simple.", "Є завершений час у минулому — Past Simple."),
    ("ever · just · yet → Present Perfect", "Опыт, результат сейчас, just / already / yet — Present Perfect.", "Досвід, результат зараз, just / already / yet — Present Perfect."),
    ("for · since → Present Perfect", "Длится до сих пор — Present Perfect: I have worked here for three years.", "Триває досі — Present Perfect: I have worked here for three years."),
    ("When …? → Past", "Вопрос When …? / What time …? — Past Simple.", "Питання When …? / What time …? — Past Simple."),
    ("this week ↔ last week", "Период не закончен (today, this week) — Present Perfect; закончен (yesterday, last week) — Past.", "Період не завершено (today, this week) — Present Perfect; завершено (yesterday, last week) — Past."),
    ("Have you ever …? — Yes, I went …", "Опыт — Present Perfect, а подробности (когда, где) — уже Past Simple.", "Досвід — Present Perfect, а подробиці (коли, де) — уже Past Simple.")], """
g|I ___ to London last year.|went|go|0
g|We ___ that film two weeks ago.|saw|see|0
g|I ___ never ___ to London.|have … been|be|1
g|She ___ her keys. She can't get in.|has lost|lose|1
g|We ___ here since 2020.|have lived/'ve lived|live|2
g|When ___ you ___ your job?|did … start|start|3
g|It's 11 am. I ___ three emails this morning.|have written/'ve written|write|4
g|I ___ three emails yesterday.|wrote|write|4
x|{Где правильно?||Де правильно?}|I've had three lessons today.;I've had three lessons last week.;I had three lessons last week.|0,2|4
e|I have bought this car in 2019.|have|—|0
e|When have you put it there?|have|did|3
e|I live here for five years.|live|have lived|2
m|Have you ever been to Italy? — Yes, I went there in 2018.|Have you ever been to Italy? — Yes, I have been there in 2018.|1|5
m|I've lived in Kyiv for ten years, and I still live there.|I lived in Kyiv for ten years, and I still live there.|1|2
s|Past Simple;Present Perfect|yesterday:0;ever:1;last week:0;just:1;in 2010:0;already:1;two days ago:0;since Monday:1|0
x|{Где правильно?||Де правильно?}|I saw that film last week.;I've seen that film last week.;I've seen that film twice.;When did you see it?;When have you seen it?|0,2,3|0
d|Have you finished the report?|Yes, I finished it an hour ago.;Yes, I have finished it an hour ago.;Yes, I finish it an hour ago.|0|5
t|I lose my phone.|{Результат сейчас: Present Perfect||Результат зараз: Present Perfect}|I have lost my phone.;I've lost my phone.|1
t|I lose my phone.|{Вчера: Past Simple||Учора: Past Simple}|I lost my phone yesterday.;Yesterday I lost my phone.|0
u|{Я работаю здесь с 2019 года.||Я працюю тут з 2019 року.}|I have worked here since 2019.;I've worked here since 2019.;I have been working here since 2019.;I've been working here since 2019.|2
u|{Когда вы приехали?||Коли ви приїхали?}|When did you arrive?;When did you come?|3
l|— ___ (you / ever / be) to Paris? — Yes, I ___ (go) there last summer. It ___ (be) great!|Have you ever been;went;was|5"""),

 V("vs-future", "A2", "will · going to · I'm meeting", "Будущее: will, going to, Present Continuous", "Майбутнє: will, going to, Present Continuous", ["nika", "vitya"], ["future"],
   [["will", "{решение сейчас, обещание, мнение||рішення зараз, обіцянка, думка}: I'll help you. I think it will rain."],
    ["going to", "{план; видно по признакам||план; видно з ознак}: I'm going to buy a car. Look at the clouds — it's going to rain."],
    ["Present Continuous", "{договорились, время известно||домовилися, час відомий}: I'm meeting Tom at 6."], ["Present Simple", "{расписание||розклад}: The train leaves at 7."]],
   [("will: decision now", "Решаю прямо сейчас — will: I'll take this one.", "Вирішую просто зараз — will: I'll take this one."),
    ("will: promise · offer", "Обещание, предложение помочь — will: I'll call you.", "Обіцянка, пропозиція допомогти — will: I'll call you."),
    ("going to: plan", "Решил заранее — going to.", "Вирішив заздалегідь — going to."),
    ("going to: I can see it", "Прогноз по признакам, которые видно, — going to.", "Прогноз за ознаками, які видно, — going to."),
    ("I think … will", "Мнение, прогноз без признаков — will (I think, probably).", "Думка, прогноз без ознак — will (I think, probably)."),
    ("I'm meeting … at 6", "Договорённость с людьми, время и место — Present Continuous.", "Домовленість із людьми, час і місце — Present Continuous."),
    ("The train leaves at 7", "Расписание — Present Simple.", "Розклад — Present Simple.")], """
g|The phone is ringing. — OK, ___ answer it.|I'll/I will|—|0
g|Which one do you want? — ___ take the blue one.|I'll/I will|—|0
g|Don't worry, I ___ tell anyone.|won't|—|1
g|___ visit my grandma next weekend. I decided last week.|I'm going to/I am going to|—|2
g|Look at those clouds! ___ rain.|It's going to/It is going to|—|3
g|I think Anna ___ win the competition.|will|—|4
g|___ the dentist at 4 tomorrow — I booked it.|I'm seeing/I am seeing|see|5
d|Look at that man on the ladder!|He's going to fall!;He falls!;He'll falling!|0|3
x|{Мнение о будущем без признаков: где will к месту?||Думка про майбутнє без ознак: де will доречне?}|I think prices will go up.;I'm sure you'll like it.;Look! The glass will fall!;I'll meet Tom at 6, we agreed yesterday.|0,1|4
g|The film ___ at 8:15.|starts|start|6
e|Watch out! You will fall!|will|are going to|3
m|What are you doing tonight? — I'm meeting Tom.|What are you doing tonight? — I will meet Tom.|1|5
s|will;going to;Present Continuous|{решение прямо сейчас||рішення просто зараз}:0;{план||план}:1;{видно по тучам||видно з хмар}:1;{встреча в 6, договорились||зустріч о 6, домовилися}:2;{обещание||обіцянка}:0;I think …:0|0
d|I'm hungry.|I'll make you a sandwich.;I'm making you a sandwich tomorrow.;I make you a sandwich.|0|1
d|Why are you buying paint?|I'm going to paint my room.;I paint my room.;I'll painting my room.|0|2
x|{Где правильно?||Де правильно?}|The bus leaves at 9.;I'm meeting Sara on Friday.;I think it'll be sunny tomorrow.;Look! He'll fall!|0,1,2|6
u|{Я тебе помогу!||Я тобі допоможу!}|I'll help you!;I will help you!|1
u|{Мы собираемся купить дом.||Ми збираємося купити будинок.}|We're going to buy a house.;We are going to buy a house.|2
t|I plan to learn Spanish.|{Скажи с going to||Скажи з going to}|I'm going to learn Spanish.;I am going to learn Spanish.|2
t|I have a meeting with Tom at 6.|{Скажи с Present Continuous||Скажи з Present Continuous}|I'm meeting Tom at 6.;I am meeting Tom at 6.|5
g|Probably it ___ be cold tomorrow.|will|—|4
g|Our flight ___ at 7:30 tomorrow morning.|leaves|leave|6"""),

 V("vs-ing-to", "B1", "-ing or to?", "-ing или to?", "-ing чи to?", ["rosa", "igor"], ["gerund", "purpose"],
   [["+ -ing", "enjoy · finish · avoid · mind · keep · suggest · can't stand"], ["+ to", "want · decide · hope · plan · promise · agree · refuse · need"],
    ["{предлог + -ing||прийменник + -ing}", "interested in learning · good at cooking · before leaving"], ["{оба, смысл тот же||обидва, зміст той самий}", "like · love · hate · start · begin"],
    ["{оба, смысл разный||обидва, зміст різний}", "stop · remember · forget · try"], ["look forward to · be used to", "+ -ing ({to — предлог||to — прийменник})"]],
   [("enjoy doing", "После enjoy, finish, avoid, mind, keep, suggest — -ing.", "Після enjoy, finish, avoid, mind, keep, suggest — -ing."),
    ("want to do", "После want, decide, hope, plan, promise, agree, refuse — to + глагол.", "Після want, decide, hope, plan, promise, agree, refuse — to + дієслово."),
    ("in learning · before leaving", "После предлога — всегда -ing.", "Після прийменника — завжди -ing."),
    ("like doing = like to do", "like, love, hate, start, begin — можно и так, и так.", "like, love, hate, start, begin — можна і так, і так."),
    ("stop · remember · try", "Разный смысл: stop smoking — бросить, stop to smoke — остановиться, чтобы покурить; remember doing — помнить, remember to do — не забыть.", "Різний зміст: stop smoking — кинути, stop to smoke — зупинитися, щоб покурити; remember doing — пам'ятати, remember to do — не забути."),
    ("look forward to doing", "Здесь to — предлог: look forward to seeing, be used to getting up.", "Тут to — прийменник: look forward to seeing, be used to getting up.")], """
g|I enjoy ___ in the rain.|walking|walk|0
g|Would you mind ___ the window?|opening/closing|open|0
g|She decided ___ a new job.|to find/to look for|find|1
g|We hope ___ you soon.|to see|see|1
g|He's good at ___.|cooking|cook|2
g|I'm interested in ___ Japanese.|learning|learn|2
g|Remember ___ the door when you leave!|to lock|lock|4
g|I remember ___ this film as a child.|watching/seeing|watch|4
g|I look forward to ___ from you.|hearing|hear|5
e|I want going home.|going|to go|1
e|They agreed meeting at six.|meeting|to meet|1
e|Thank you for help me.|help|helping|2
e|I'm used to get up early.|get|getting|5
s|-ing;to|enjoy:0;want:1;finish:0;decide:1;avoid:0;hope:1;mind:0;promise:1|0
m|I like swimming.|I like to swim.|12|3
m|It started raining.|It started to rain.|12|3
x|{Где оба варианта верны?||Де обидва варіанти правильні?}|I love cooking. / I love to cook.;I enjoy cooking. / I enjoy to cook.;She began crying. / She began to cry.;I want going. / I want to go.|0,2|3
d|{Он бросил курить.||Він кинув курити.}|He stopped smoking.;He stopped to smoke.;He stopped smoke.|0|4
d|{Не забудь позвонить маме!||Не забудь подзвонити мамі!}|Remember to call Mom!;Remember calling Mom!;Remember call Mom!|0|4
x|{Где правильно?||Де правильно?}|I can't stand waiting.;I can't stand to waiting.;She refused to help.;She refused helping.;He kept talking.|0,2,4|0
u|{Я с нетерпением жду встречи с тобой.||Я з нетерпінням чекаю на зустріч із тобою.}|I'm looking forward to seeing you.;I look forward to seeing you.;I am looking forward to seeing you.;I'm looking forward to meeting you.|5
u|{Мы решили остаться.||Ми вирішили залишитися.}|We decided to stay.|1"""),

 V("vs-cond", "B2", "If: 1st · 2nd · 3rd · mixed", "Условные предложения: 0, 1, 2, 3, смешанные", "Умовні речення: 0, 1, 2, 3, змішані", ["amir", "nika"], ["cond1", "cond2", "cond3", "mixed"],
   [["0", "If you heat ice, it melts. ({всегда||завжди})"], ["1", "If it rains, I'll stay home. ({реально||реально})"],
    ["2", "If I had time, I would help. ({нереально сейчас||нереально зараз})"], ["3", "If I had known, I would have helped. ({нереально в прошлом||нереально в минулому})"],
    ["mixed", "If I had studied, I would be a doctor now."]],
   [("0: always", "Всегда так (факт): if + Present, Present.", "Завжди так (факт): if + Present, Present."),
    ("1: real future", "Реально в будущем: if + Present, will.", "Реально в майбутньому: if + Present, will."),
    ("2: unreal now", "Нереально или маловероятно сейчас: if + Past, would.", "Нереально або малоймовірно зараз: if + Past, would."),
    ("3: unreal past", "Нереально в прошлом: if + had V3, would have V3.", "Нереально в минулому: if + had V3, would have V3."),
    ("mixed: past → now", "Условие в прошлом, результат сейчас: if + had V3, would + глагол.", "Умова в минулому, результат зараз: if + had V3, would + дієслово."),
    ("no will / would after if", "После if не ставят will / would.", "Після if не ставлять will / would.")], """
g|If you heat water to 100°C, it ___.|boils|boil|0
g|If it ___ tomorrow, we'll stay at home.|rains|rain|1
g|If I ___ rich, I would travel the world.|were/was|be|2
g|If I ___ more time, I'd learn Chinese.|had|have|2
g|If I had known, I ___ you.|would have told/'d have told|tell|3
g|If you ___ harder, you would have passed.|had studied|study|3
g|If she had taken the job, she ___ in London now.|would live/would be living|live|4
m|If I knew, I'd tell you.|If I would know, I'd tell you.|1|5
m|If it rains, we'll stay inside.|If it will rain, we'll stay inside.|1|5
x|{Где правильно?||Де правильно?}|If I see him, I'll tell him.;If I will see him, I'll tell him.;If I had money, I'd buy it.;If I would have money, I'd buy it.|0,2|5
t|I didn't sleep last night, so I'm tired now.|{Смешанный: If I had …||Змішаний: If I had …}|If I had slept last night, I wouldn't be tired now.;If I'd slept last night, I wouldn't be tired now.;If I had slept last night, I would not be tired now.|4
s|1st;2nd;3rd|If it rains, I'll …:0;If I had a car, I'd …:1;If I had known, I'd have …:2;If you call, I'll …:0;If I were you, I'd …:1;If we had left earlier, we'd have …:2|1
d|{Ты не знал, что у друга день рождения, и не поздравил.||Ти не знав, що в друга день народження, і не привітав.}|If I had known, I would have called you.;If I knew, I would call you.;If I know, I will call you.|0|3
d|Will you come to the party?|If I finish work early, I'll come.;If I would finish work early, I'll come.;If I finished work early, I'll come.|0|1
x|{Где правильно?||Де правильно?}|If I were you, I'd go.;If I was you, I'd go.;If I would be you, I'd go.;If I am you, I'd go.|0,1|2
t|I don't have a car, so I take the bus.|{2-й тип: If I had …||2-й тип: If I had …}|If I had a car, I wouldn't take the bus.;If I had a car, I would not take the bus.|2
t|I didn't study, so I failed.|{3-й тип: If I had …||3-й тип: If I had …}|If I had studied, I wouldn't have failed.;If I had studied, I would not have failed.;If I'd studied, I wouldn't have failed.|3
t|I didn't take the medicine, so I'm ill now.|{Смешанный: If I had …, I wouldn't be …||Змішаний: If I had …, I wouldn't be …}|If I had taken the medicine, I wouldn't be ill now.;If I'd taken the medicine, I wouldn't be ill now.;If I had taken the medicine, I would not be ill now.|4
u|{Если бы у нас было время, мы бы помогли.||Якби в нас був час, ми б допомогли.}|If we had time, we would help.;If we had time, we'd help.;If we had more time, we would help.;If we had more time, we'd help.|2
g|If you mix red and white, you ___ pink.|get|—|0
x|{Где «всегда так» (0-й тип)?||Де «завжди так» (0-й тип)?}|If you press this button, the light goes on.;If you press this button, the light will go on.;Water freezes if it gets below 0°C.;If I pressed it, the light would go on.|0,2|0
u|{Если ты позвонишь, я приду.||Якщо ти подзвониш, я прийду.}|If you call, I'll come.;If you call me, I'll come.;If you call, I will come.;If you call me, I will come.|1"""),

 V("vs-modals", "B1", "must · have to · mustn't · don't have to · should", "Надо, нельзя, не нужно, стоит", "Треба, не можна, не треба, варто", ["lyuda", "igor"], ["obligation", "permission"],
   [["must", "{сам считаю нужным, правило||сам вважаю за потрібне, правило}: I must call Mom."], ["have to", "{так сложилось, внешняя причина||так склалося, зовнішня причина}: I have to work on Saturday."],
    ["mustn't", "{нельзя||не можна}: You mustn't smoke here."], ["don't have to", "{не нужно, но можно||не треба, але можна}: You don't have to come."],
    ["should", "{совет||порада}: You should see a doctor."], ["had to · will have to", "{прошлое и будущее||минуле і майбутнє}"]],
   [("must ↔ have to", "must — сам решил или правило; have to — обстоятельства.", "must — сам вирішив або правило; have to — обставини."),
    ("mustn't = not allowed", "mustn't — запрещено.", "mustn't — заборонено."),
    ("don't have to = not necessary", "don't have to — не нужно (но можно). ⚠ Не путай с mustn't!", "don't have to — не треба (але можна). ⚠ Не плутай із mustn't!"),
    ("should = advice", "should — совет, «стоило бы».", "should — порада, «варто було б»."),
    ("had to", "Прошлое: had to (у must нет прошедшего).", "Минуле: had to (у must немає минулого)."),
    ("will have to", "Будущее: will have to (не «will must»).", "Майбутнє: will have to (не «will must»).")], """
g|My boss says I ___ wear a suit to work.|have to|—|0
g|You ___ smoke in the hospital.|mustn't|—|1
g|It's Sunday, so I ___ get up early.|don't have to|—|2
g|You look tired. You ___ go to bed.|should|—|3
g|Yesterday I ___ work late.|had to|—|4
g|Next year you ___ pay for parking.|will have to/'ll have to|—|5
e|She have to work on Saturdays.|have|has|0
e|You should to see a doctor.|to|—|3
e|Yesterday I must stay at home.|must|had to|4
e|Will we must wear a uniform?|must|have to|5
d|{Табличка: «Курить запрещено».||Табличка: «Курити заборонено».}|You mustn't smoke here.;You don't have to smoke here.;You shouldn't to smoke here.|0|1
d|{Завтра выходной.||Завтра вихідний.}|I don't have to go to work.;I mustn't go to work.;I haven't to go to work.|0|2
s|mustn't;don't have to|{запрещено||заборонено}:0;{не нужно||не треба}:1;No smoking!:0;{если хочешь — можешь||якщо хочеш — можеш}:1;Do not enter!:0|1
x|{Что значит «You don't have to pay»?||Що означає «You don't have to pay»?}|It's free.;It's not necessary to pay.;Paying is forbidden.;You mustn't pay.|0,1|2
q|mustn't={нельзя||не можна};don't have to={не нужно||не треба};should={стоит, совет||варто, порада};have to={приходится||доводиться}|0
u|{Тебе не нужно приходить.||Тобі не треба приходити.}|You don't have to come.;You do not have to come.;You needn't come.|2
u|{Тебе стоит больше спать.||Тобі варто більше спати.}|You should sleep more.;You should get more sleep.|3
t|It's necessary for me to finish today.|{Скажи с have to||Скажи з have to}|I have to finish today.|0
m|I must remember to call Mom.|I have to remember to call Mom.|12|0
t|I have to work late today.|{Вчера||Учора}|I had to work late yesterday.;Yesterday I had to work late.|4
t|You must wear a helmet.|{В будущем: will||У майбутньому: will}|You will have to wear a helmet.;You'll have to wear a helmet.|5"""),

 V("vs-past-cont", "B1", "Past Simple · Past Continuous", "Past Simple или Past Continuous?", "Past Simple чи Past Continuous?", ["malysh", "irina"], ["past", "pastcont"],
   [["Past Simple", "{законченное действие, цепочка событий||завершена дія, ланцюжок подій}: I got up, had breakfast and left."],
    ["Past Continuous", "{процесс в момент прошлого, фон||процес у момент минулого, фон}: At 8 I was having breakfast."],
    ["was …ing when + Past", "{процесс прерван||процес перервано}: I was cooking when the phone rang."], ["while + Past Continuous", "While I was cooking, he was reading."],
    ["know · like · want", "{без -ing||без -ing}: I knew him."]],
   [("chain → Past Simple", "Одно за другим — Past Simple.", "Одне за одним — Past Simple."),
    ("background → Past Continuous", "Процесс, фон в момент прошлого — Past Continuous.", "Процес, фон у момент минулого — Past Continuous."),
    ("was …ing when …", "Длинное действие прервано коротким: was …ing, when + Past Simple.", "Довгу дію перервала коротка: was …ing, when + Past Simple."),
    ("while …ing", "while + Past Continuous: два процесса одновременно.", "while + Past Continuous: два процеси одночасно."),
    ("knew, not «was knowing»", "Глаголы состояния без -ing: know, like, want, need, believe.", "Дієслова стану без -ing: know, like, want, need, believe.")], """
g|He ___ up, ___ dressed and left.|got … got|get|0
g|When I got home, I ___ a shower.|took/had|take|0
g|At 9 pm yesterday we ___ dinner.|were having|have|1
g|I ___ TV when you called.|was watching|watch|2
g|While she ___, I cleaned the kitchen.|was sleeping|sleep|3
g|I ___ him very well.|knew|know|4
e|When the phone rang, I cooked dinner.|cooked|was cooking|2
e|It rained when we left the house.|rained|was raining|1
m|I knew the answer.|I was knowing the answer.|1|4
w|When I arrived, they were having lunch.|they start lunch;I arrive|2
w|When I arrived, they had lunch.|I arrive;they have lunch|0
s|Past Simple;Past Continuous|{одно за другим||одне за одним}:0;{фон, процесс||фон, процес}:1;{длинное прерванное действие||довга перервана дія}:1;{короткое событие, которое прервало||коротка подія, що перервала}:0;know · want · like:0|0
d|What were you doing at 10 last night?|I was sleeping.;I slept at 10 last night all the time.;I was sleep.|0|1
t|I walk home. I see an accident.|{Соедини: While I …, I …||З'єднай: While I …, I …}|While I was walking home, I saw an accident.;I saw an accident while I was walking home.|3
u|{Когда мы пришли, они смотрели фильм.||Коли ми прийшли, вони дивилися фільм.}|When we arrived, they were watching a film.;When we came, they were watching a film.;When we arrived, they were watching a movie.;When we came, they were watching a movie.|2
l|It ___ (rain) and the wind ___ (blow). Suddenly someone ___ (knock) at the door.|was raining;was blowing;knocked|1
x|{Где правильно?||Де правильно?}|I wanted a coffee.;I was wanting a coffee.;While I was reading, she was cooking.;While I read, she was cooking every day.|0,2|4
t|She reads. Her phone rings.|{Соедини: She was … when …||З'єднай: She was … when …}|She was reading when her phone rang.|2
u|{Пока мама готовила, дети играли.||Поки мама готувала, діти гралися.}|While Mom was cooking, the kids were playing.;While Mom was cooking, the children were playing.;While my mom was cooking, the kids were playing.;While my mom was cooking, the children were playing.|3"""),
]


VS = {"de": VS_DE, "en": VS_EN}
