# -*- coding: utf-8 -*-
"""Дополнение к Тренировке (английский): новые грани и исключения, задания к ним (план — claude/ПЛАН_грамматика_грани.md).
PLUS_EN[id] = (новые грани, строки заданий). Формат строк — как в gram_drill_en.py и gram_drill_de_plus.py (g, e, o, k, m, x, d);
грань: число — прежняя грань темы, «+N» — N-я новая грань из этого файла. Подключается в конце gram_drill_en.py (merge)."""

import re

PLUS_EN = {
# ───────────────────────── A1 ─────────────────────────
"tobe": ([
  ("Yes, I am.", "Краткий ответ: Yes, I am / No, she isn't. ⚠ В конце не сокращаем: «Yes, I am», а не «Yes, I'm».", "Коротка відповідь: Yes, I am / No, she isn't. ⚠ У кінці не скорочуємо: «Yes, I am», а не «Yes, I'm»."),
  ("I'm not", "⚠ У I нет формы «amn't»: I am not = I'm not (не «I'm no»).", "⚠ У I немає форми «amn't»: I am not = I'm not (не «I'm no»)."),
  ("I'm 20 · I'm hungry · I'm cold", "⚠ Возраст, голод, холод — через be: I am 20 (не «I have 20»), I'm hungry, I'm cold.", "⚠ Вік, голод, холод — через be: I am 20 (не «I have 20»), I'm hungry, I'm cold."),
  ("Where are you from?", "Вопросительное слово + be + подлежащее: Where are you from? How old is she?", "Питальне слово + be + підмет: Where are you from? How old is she?")], """
g|I ___ very happy today.|am|be|0
g|The weather ___ nice.|is|be|1
g|You ___ late again!|are|be|2
e|Is they at home?|Is|Are|3
k|I from Kyiv.|am|1|0
g|Are you a student? — Yes, I ___.|am|be|+0
g|Is she your sister? — No, she ___.|isn't/is not|be (not)|+0
g|Are they ready? — Yes, they ___.|are|be|+0
e|Are you tired? — Yes, I'm.|I'm|I am|+0
e|Is he Polish? — Yes, he's.|he's|he is|+0
d|Are you from Ukraine?|Yes, I am.;Yes, I'm.;Yes, I do.|0|+0
x|{Какие ответы правильные?||Які відповіді правильні?}|Yes, I am.;Yes, I'm.;No, I'm not.;No, I amn't.;Yes, she is.|0,2,4|+0
g|I ___ not ready yet.|am|be|+1
g|Sorry, I ___ hungry.|am not/'m not|be (not)|+1
e|I amn't at home.|amn't|am not|+1
e|I'm no tired.|no|not|+1
o|I|am not a teacher.|+1
o|I'm|not from here.|+1
g|I ___ 25 years old.|am|be|+2
g|Close the window, please. I ___ cold.|am/'m|be|+2
g|How old ___ your son?|is|be|+2
e|I have 30.|have|am|+2
e|She has hungry.|has|is|+2
d|How old are you?|I'm 30.;I have 30.;I have 30 years.|0|+2
g|Where ___ you from?|are|be|+3
g|What ___ your name?|is|be|+3
g|How ___ your parents?|are|be|+3
g|Who ___ that man?|is|be|+3
o|Where|is the station?|+3
o|How old|are your children?|+3"""),

"presentsimple": ([
  ("plays · buys ↔ studies", "⚠ -y после гласной — просто -s: plays, buys, says; после согласной — -ies: studies, tries.", "⚠ -y після голосної — просто -s: plays, buys, says; після приголосної — -ies: studies, tries."),
  ("The train leaves at 6.", "Present Simple — привычки, факты и расписание: The train leaves at 6. Water boils at 100 degrees.", "Present Simple — звички, факти й розклад: The train leaves at 6. Water boils at 100 degrees."),
  ("everybody works", "⚠ everybody, nobody, my family — как he / she / it (с -s): Everybody likes him; people, the police — как they: The police want …", "⚠ everybody, nobody, my family — як he / she / it (з -s): Everybody likes him; people, the police — як they: The police want …")], """
g|They ___ in a hospital.|work|work|0
g|My dad ___ the news every day.|reads|read|1
g|She ___ her teeth twice a day.|brushes|brush|2
g|Tom ___ his homework after dinner.|does|do|3
e|She gos to bed at ten.|gos|goes|3
g|He ___ tennis on Saturdays.|plays|play|+0
g|She ___ a lot of clothes.|buys|buy|+0
g|My son ___ hard.|studies|study|+0
g|My teacher always ___ hello to everyone.|says|say|+0
e|He plaies the guitar.|plaies|plays|+0
e|She studys medicine.|studys|studies|+0
x|{Какие формы правильные?||Які форми правильні?}|he plays;he plaies;she studies;she studys;he watches;she gos|0,2,4|+0
g|The train ___ at 6:15 every morning.|leaves|leave|+1
g|Water ___ at 100 degrees.|boils|boil|+1
g|The shop ___ at 9 and ___ at 8.|opens … closes|open … close|+1
g|The sun ___ in the east.|rises|rise|+1
d|When does the museum open?|It opens at 10.;It is opening at 10.;It open at 10.|0|+1
o|The bus|leaves at seven o'clock.|+1
g|Everybody ___ him.|likes|like|+2
g|Nobody ___ the answer.|knows|know|+2
g|My family ___ in Lviv.|lives|live|+2
g|People ___ this café.|love|love|+2
e|The police wants to talk to you.|wants|want|+2
e|Everyone have a phone.|have|has|+2"""),

"do": ([
  ("Where do you live?", "Вопрос со словом: W-слово + do / does + подлежащее + глагол: Where do you live? What time does it start?", "Питання зі словом: W-слово + do / does + підмет + дієслово: Where do you live? What time does it start?"),
  ("Who lives here?", "⚠ Вопрос к подлежащему — без do: Who lives here? Who knows the answer? (не «Who does live»).", "⚠ Питання до підмета — без do: Who lives here? Who knows the answer? (не «Who does live»)."),
  ("What do you do?", "do — и обычный глагол «делать»: What do you do? (кем работаешь) I do my homework. She doesn't do sport.", "do — і звичайне дієслово «робити»: What do you do? (ким працюєш) I do my homework. She doesn't do sport.")], """
g|___ they live near you?|Do|do|0
g|___ your father cook?|Does|do|1
g|I ___ understand. Can you repeat?|don't/do not|do (not)|2
g|Do you like jazz? — No, I ___.|don't|do (not)|3
e|Do you speak Polish? — Yes, I am.|am|do|3
k|she speak French?|Does|0|1
d|Do you like coffee?|Yes, I do.;Yes, I like.;Yes, I am.|0|3
g|Where ___ you work?|do|do|+0
g|What time ___ the film start?|does|do|+0
g|How ___ you spell your name?|do|do|+0
e|Where you live?|you|do you|+0
o|What|do you usually have for breakfast?|+0
o|Why|does she always come late?|+0
g|Who ___ next door?|lives|live|+1
g|Who ___ the cooking in your family?|does|do|+1
g|What ___ you happy?|makes|make|+1
e|What does happens next?|does|—|+1
e|Who do knows the answer?|do|—|+1
m|Who lives here?|Who does live here?|1|+1
d|Who wants coffee?|I do!;I does!;I am!|0|+1
g|What do you ___? — I'm a nurse.|do|do|+2
g|I ___ my homework in the evening.|do|do|+2
g|She doesn't ___ any sport.|do|do|+2
g|What does he ___ at the weekend?|do|do|+2
e|What do you make? — I'm a teacher.|make|do|+2
e|I make my homework every day.|make|do|+2"""),

"articles": ([
  ("an hour · a university", "⚠ a / an — по звуку, а не по букве: an hour, an honest man; a university, a European city.", "⚠ a / an — за звуком, а не за літерою: an hour, an honest man; a university, a European city."),
  ("the sun · the internet", "the — то, что одно в мире: the sun, the moon, the sky, the internet, the world.", "the — те, що одне у світі: the sun, the moon, the sky, the internet, the world."),
  ("at home · by bus · in bed", "⚠ Устойчивые сочетания без артикля: at home, at work, to school, by bus, in bed, for breakfast.", "⚠ Сталі сполучення без артикля: at home, at work, to school, by bus, in bed, for breakfast."),
  ("the USA · the Dnipro", "⚠ the — с реками, морями и странами-«союзами» (the USA, the UK); большинство стран и городов — без: Ukraine, Paris.", "⚠ the — з річками, морями та країнами-«союзами» (the USA, the UK); більшість країн і міст — без: Ukraine, Paris."),
  ("a cat … the cat", "Первое упоминание — a, дальше о том же — the: I saw a cat. The cat was black.", "Перша згадка — a, далі про те саме — the: I saw a cat. The cat was black."),
  ("She is a doctor.", "⚠ Профессия — с a (в украинском и немецком — без): She is a doctor. I'm a student.", "⚠ Професія — з a (в українській і німецькій — без): She is a doctor. I'm a student.")], """
g|I bought ___ new phone.|a|a|0
g|She ate ___ apple.|an|a|1
g|Where is ___ bathroom?|the|—|2
e|I love the nature.|the|—|3
g|We waited for ___ hour.|an|a|+0
g|He is ___ honest man.|an|a|+0
g|Lviv is ___ European city.|a|a|+0
g|It was ___ honour to meet you.|an|a|+0
e|She has an uniform.|an|a|+0
e|It takes a hour.|a|an|+0
g|___ sun is very hot today.|The|—|+1
g|I found it on ___ internet.|the|—|+1
g|It's the biggest city in ___ world.|the|—|+1
g|Look at ___ sky!|the|—|+1
e|A moon is beautiful tonight.|A|The|+1
x|{Где нужен the?||Де потрібен the?}|… sun;… Germany;… USA;… breakfast;… internet|0,2,4|+1
e|I'm at the home now.|the|—|+2
e|She goes to work by the bus.|the|—|+2
e|What did you have for the breakfast?|the|—|+2
o|The kids|are already in bed.|+2
o|I|go to school by bike.|+2
m|I'm at home.|I'm at the home.|1|+2
g|___ Dnipro is a long river.|The|—|+3
g|She lives in ___ USA.|the|—|+3
g|We flew to ___ UK.|the|—|+3
e|I live in the Ukraine.|the|—|+3
e|We swam in Black Sea.|in|in the|+3
o|Paris|is the capital of France.|+3
g|I saw a cat. ___ cat was black.|The|—|+4
g|There's ___ man at the door. The man wants to see you.|a|a|+4
g|I bought a book and a pen. ___ book was expensive.|The|—|+4
g|We have ___ dog. The dog is called Rex.|a|a|+4
e|There is a car outside. A car is red.|A|The|+4
g|My father is ___ engineer.|an|a|+5
g|She wants to be ___ doctor.|a|a|+5
g|I'm ___ student.|a|a|+5
e|She is teacher.|is|is a|+5
e|My brother is pilot.|is|is a|+5
d|What does your mother do?|She's a nurse.;She's nurse.;She's the nurse.|0|+5
e|I like the music in general.|the|—|3
e|I'm afraid of the spiders.|the|—|3"""),

"plurals": ([
  ("knife → knives", "⚠ -f / -fe → -ves: knife — knives, wife — wives, leaf — leaves; но roof — roofs, chef — chefs.", "⚠ -f / -fe → -ves: knife — knives, wife — wives, leaf — leaves; але roof — roofs, chef — chefs."),
  ("tomatoes ↔ photos", "⚠ -o: tomatoes, potatoes, heroes (-es); но photos, pianos, radios (-s).", "⚠ -o: tomatoes, potatoes, heroes (-es); але photos, pianos, radios (-s)."),
  ("sheep · fish · deer", "⚠ Не меняются: one sheep — ten sheep, one fish — two fish, one deer — three deer.", "⚠ Не змінюються: one sheep — ten sheep, one fish — two fish, one deer — three deer."),
  ("jeans · glasses", "⚠ Только мн. ч.: jeans, trousers, glasses, scissors — глагол во мн. ч. (My jeans are new); «одни» — a pair of jeans.", "⚠ Лише множина: jeans, trousers, glasses, scissors — дієслово в множині (My jeans are new); «одні» — a pair of jeans."),
  ("advice · information", "⚠ Неисчисляемые (а в укр. — исчисляемые): advice, information, news, furniture, homework — без -s и без a: some advice, a piece of advice.", "⚠ Незлічувані (а в укр. — злічувані): advice, information, news, furniture, homework — без -s і без a: some advice, a piece of advice.")], """
g|one cat — two ___|cats|cat|0
g|one bus — three ___|buses|bus|1
g|one baby — two ___|babies|baby|2
g|one woman — two ___|women|woman|3
e|I brushed my tooths.|tooths|teeth|3
g|one knife — two ___|knives|knife|+0
g|one wife — two ___|wives|wife|+0
g|one leaf — many ___|leaves|leaf|+0
g|one roof — two ___|roofs|roof|+0
e|Put the knifes on the table.|knifes|knives|+0
e|The houses have red rooves.|rooves|roofs|+0
x|{Какие формы правильные?||Які форми правильні?}|knives;roofs;photos;potatos;sheeps;children|0,1,2,5|+0
g|one tomato — three ___|tomatoes|tomato|+1
g|one photo — ten ___|photos|photo|+1
g|one potato — two ___|potatoes|potato|+1
g|one piano — two ___|pianos|piano|+1
e|I took a lot of photoes.|photoes|photos|+1
e|We need some potatos.|potatos|potatoes|+1
g|one sheep — ten ___|sheep|sheep|+2
g|one fish — two ___|fish|fish|+2
g|one deer — three ___|deer|deer|+2
e|The farmer has fifty sheeps.|sheeps|sheep|+2
e|We saw many deers in the forest.|deers|deer|+2
o|There are|five fish in the tank.|+2
g|My jeans ___ too long.|are|be|+3
g|Where ___ my glasses?|are|be|+3
g|I need a new pair ___ trousers.|of|—|+3
g|These scissors ___ sharp.|are|be|+3
e|My trousers is dirty.|is|are|+3
e|I bought a jeans.|a|—|+3
g|Can you give me some ___?|advice|advice|+4
g|The news ___ good today.|is|be|+4
g|We bought new ___ for the flat.|furniture|furniture|+4
g|I have a lot of ___ tonight.|homework|homework|+4
e|She gave me a good advice.|a|—|+4
e|Thanks for the informations.|informations|information|+4
x|{Какие слова неисчисляемые?||Які слова незлічувані?}|advice;information;chair;news;furniture;apple|0,1,3,4|+4
g|one dog — three ___|dogs|dog|0
g|one party — two ___|parties|party|2"""),

"can": ([
  ("could", "could — умел(а) в прошлом: I could swim when I was five. I couldn't sleep last night.", "could — умів (уміла) в минулому: I could swim when I was five. I couldn't sleep last night."),
  ("be able to", "⚠ В других временах can нет — be able to: I will be able to come (не «will can»); I'd like to be able to …", "⚠ В інших часах can немає — be able to: I will be able to come (не «will can»); I'd like to be able to …"),
  ("Could you …?", "Could you …? — вежливее, чем Can you …?: Could you open the window, please?", "Could you …? — ввічливіше, ніж Can you …?: Could you open the window, please?")], """
g|My son ___ read already.|can|can|0
g|Sorry, I ___ come tonight.|can't/cannot|can (not)|1
g|___ I use your phone?|Can/May|can|2
e|She can to cook very well.|to|—|3
g|When I was five, I ___ swim.|could|can|+0
g|I ___ find my keys yesterday.|couldn't/could not|can (not)|+0
g|___ you ride a bike when you were a child?|Could|can|+0
e|Last year I can't speak English.|can't|couldn't|+0
e|She could speaks three languages as a child.|speaks|speak|+0
o|As a child|I couldn't swim.|+0
m|I couldn't sleep last night.|I can't sleep last night.|1|+0
g|I will ___ able to help you tomorrow.|be|be|+1
g|She has never been ___ to dance.|able|able|+1
g|Will you be able ___ come?|to|—|+1
e|I will can come tomorrow.|can|be able to|+1
e|I'd like to can play the piano.|can|be able to|+1
o|I hope|to be able to visit you soon.|+1
g|___ you open the window, please?|Could|can|+2
g|Could you ___ me the salt?|pass|pass|+2
g|___ you tell me the way to the station?|Could/Can|can|+2
e|Could you to help me?|to|—|+2
o|Could|you speak more slowly, please?|+2
d|Could you help me?|Sure, no problem.;Yes, I could.;No, I couldn't help.|0|+2"""),

"thereis": ([
  ("There is a pen and two books.", "⚠ Глагол — по первому слову после него: There is a pen and two books / There are two books and a pen.", "⚠ Дієслово — за першим словом після нього: There is a pen and two books / There are two books and a pen."),
  ("there was · there will be", "В прошлом и будущем: there was / there were, there will be.", "У минулому й майбутньому: there was / there were, there will be."),
  ("How many … are there?", "Вопросы: How many people are there? Is there any …? — Yes, there is.", "Питання: How many people are there? Is there any …? — Yes, there is."),
  ("There is a TV in the room.", "⚠ «В комнате есть …» — There is … in the room (не «In the room is …», не «It is a café»).", "⚠ «У кімнаті є …» — There is … in the room (не «In the room is …», не «It is a café»).")], """
g|___ a big tree in our garden.|There is/There's|there be|0
g|There ___ a lot of people here.|are|be|1
g|Are there ___ eggs?|any|any|2
e|There aren't no chairs.|no|any|3
g|There ___ a sofa and two chairs in the room.|is|be|+0
g|There ___ two chairs and a sofa in the room.|are|be|+0
g|There ___ a lamp and some books on the desk.|is|be|+0
e|There are a bed and a desk in my room.|are|is|+0
e|There is three books and a pen.|is|are|+0
m|There is a cat and two dogs.|There are a cat and two dogs.|1|+0
g|There ___ a cinema here ten years ago.|was|be|+1
g|There ___ many people at the party yesterday.|were|be|+1
g|There ___ be a concert tomorrow.|will|—|+1
e|There was many problems last year.|was|were|+1
e|There will is a meeting at five.|is|be|+1
o|There|were no buses last night.|+1
g|How many students ___ there in your class?|are|be|+2
g|How ___ people are there?|many|—|+2
g|Is there ___ milk left?|any|any|+2
e|How much chairs are there?|much|many|+2
o|How many|rooms are there in your flat?|+2
d|Is there a bank near here?|Yes, there is.;Yes, it is.;Yes, there's.|0|+2
g|___ is a TV in my room.|There|—|+3
g|In my street ___ a small shop.|there is/there's|there be|+3
e|It is a café near my house.|It|There|+3
e|In our city has many parks.|has|there are|+3
o|There is|a TV in the living room.|+3
o|There are|many parks in our city.|+3
g|___ a problem with my phone.|There is/There's|there be|0"""),

"possess": ([
  ("the roof of the house", "⚠ О вещах обычно of: the roof of the house, the end of the film, the name of the street.", "⚠ Про речі зазвичай of: the roof of the house, the end of the film, the name of the street."),
  ("a friend of mine", "a friend of mine / of yours / of Tom's — «один из моих (твоих) друзей».", "a friend of mine / of yours / of Tom's — «один із моїх (твоїх) друзів»."),
  ("children's · men's", "⚠ Мн. ч. без -s — 's: children's, men's, women's (не «childrens'»); на -s — только апостроф: parents'.", "⚠ Множина без -s — 's: children's, men's, women's (не «childrens'»); на -s — лише апостроф: parents'."),
  ("Tom and Anna's car", "Общее — 's у последнего: Tom and Anna's car; у каждого своё — у обоих: Tom's and Anna's cars.", "Спільне — 's в останнього: Tom and Anna's car; у кожного своє — в обох: Tom's and Anna's cars."),
  ("whose ↔ who's", "whose — чей; who's = who is / who has: Whose bag is this? Who's your teacher?", "whose — чий; who's = who is / who has: Whose bag is this? Who's your teacher?")], """
g|___ name is Tom.|His|he|0
g|This is my ___ bike.|brother's|brother|1
g|The ___ room is upstairs.|girls'|girls|2
g|___ raining again.|It's|it is|3
x|{Где апостроф стоит правильно?||Де апостроф стоїть правильно?}|Tom's bike;the childrens' toys;my parents' house;it's tail;the women's team|0,2,4|2
g|I didn't like the end ___ the film.|of|—|+0
g|The roof ___ the house is red.|of|—|+0
g|What's the name ___ this street?|of|—|+0
g|Do you know the price ___ this jacket?|of|—|+0
o|The legs|of the table are short.|+0
o|What's|the title of the book?|+0
g|She's a friend of ___.|mine|I|+1
g|He's a colleague of ___.|ours|we|+1
g|Is Tom a friend of ___?|yours|you|+1
e|He's a friend of me.|me|mine|+1
e|She's a cousin of my.|my|mine|+1
o|Anna is|a friend of mine.|+1
g|This is a ___ toy.|children's|children|+2
g|The ___ team won.|women's|women|+2
g|Where is the ___ toilet?|men's|men|+2
g|My ___ names are Tom and Ben.|sons'|sons|+2
e|This is the childrens' room.|childrens'|children's|+2
e|She buys mens' clothes.|mens'|men's|+2
g|Tom and ___ flat is big. They live together.|Anna's|Anna|+3
g|___ and Anna's cars are both red. They have one car each.|Tom's|Tom|+3
g|This is Max and ___ dog. They got it together.|Lea's|Lea|+3
e|Tom's and Anna's wedding was great.|Tom's|Tom|+3
m|Mum and Dad's house|Mum's and Dad's house|1|+3
o|We went to|Tom and Anna's party.|+3
g|___ bag is this?|Whose|—|+4
g|___ your teacher?|Who's|who is|+4
g|I know a man ___ son plays for Dynamo.|whose|—|+4
e|Who's phone is ringing?|Who's|Whose|+4
e|Whose coming tonight?|Whose|Who's|+4
d|Whose jacket is this?|It's mine.;It's my.;It's me.|0|+4
e|Its a nice day.|Its|It's|3"""),

"continuous": ([
  ("lying · dying · travelling", "⚠ Орфография: lie → lying, die → dying; write → writing; travel → travelling (брит.) / traveling (амер.).", "⚠ Орфографія: lie → lying, die → dying; write → writing; travel → travelling (брит.) / traveling (амер.)."),
  ("this week (temporary)", "Временное: I usually live in Kyiv, but this month I'm staying with my aunt.", "Тимчасове: I usually live in Kyiv, but this month I'm staying with my aunt."),
  ("I think ↔ I'm thinking", "⚠ Глаголы с двумя значениями: I think (считаю) ↔ I'm thinking (обдумываю); I have (имею) ↔ I'm having lunch.", "⚠ Дієслова з двома значеннями: I think (вважаю) ↔ I'm thinking (обмірковую); I have (маю) ↔ I'm having lunch."),
  ("always + -ing", "always + -ing — раздражение: He's always losing his keys! You're always coming late!", "always + -ing — роздратування: He's always losing his keys! You're always coming late!")], """
g|We ___ for the bus right now.|are waiting/'re waiting|wait|0
g|Listen! Someone ___ at the door.|is knocking/'s knocking|knock|1
g|He ___ in the pool.|is swimming/'s swimming|swim|2
g|I ___ this song.|love|love|3
o|I|need your help now.|3
x|{Какие глаголы обычно без -ing?||Які дієслова зазвичай без -ing?}|know;want;run;like;cook;need|0,1,3,5|3
g|The baby ___ on the bed.|is lying/'s lying|lie|+0
g|We ___ around Europe this summer.|are travelling/are traveling/'re travelling/'re traveling|travel|+0
g|She ___ a letter.|is writing/'s writing|write|+0
g|They ___ the house.|are leaving/'re leaving|leave|+0
e|He is lieing on the sofa.|lieing|lying|+0
e|She is writting an email.|writting|writing|+0
g|I usually live in Kyiv, but this month I ___ with my aunt.|am staying/'m staying|stay|+1
g|She ___ at home this week because she's ill.|is working/'s working|work|+1
g|My brother normally drives, but this week he ___ the bus.|is taking/'s taking|take|+1
m|I live in Kyiv.|I'm living in Kyiv.|12|+1
o|This week|I am working from home.|+1
d|Why are you here?|I'm visiting my aunt this week.;I visit my aunt this week.;I'm visit my aunt.|0|+1
g|I ___ you're right.|think|think|+2
g|Be quiet, I ___!|am thinking/'m thinking|think|+2
g|We ___ lunch now. Call later.|are having/'re having|have|+2
g|She ___ two brothers.|has|have|+2
m|I think it's a good idea.|I'm thinking it's a good idea.|1|+2
m|We're having dinner.|We have dinner now.|1|+2
g|He's always ___ his keys!|losing|lose|+3
g|You're always ___ late!|coming|come|+3
g|She ___ always complaining.|is|be|+3
g|They ___ always arguing.|are|be|+3
e|He's always forget my birthday!|forget|forgetting|+3
o|My brother|is always taking my things!|+3"""),

"time": ([
  ("last week · next Monday", "⚠ Без предлога: last, next, this, every + время: I saw him last week (не «in last week»).", "⚠ Без прийменника: last, next, this, every + час: I saw him last week (не «in last week»)."),
  ("at night · at the weekend", "at night, at Christmas; at the weekend (брит.) = on the weekend (амер.).", "at night, at Christmas; at the weekend (брит.) = on the weekend (амер.)."),
  ("in the morning ↔ on Monday morning", "in the morning / in the evening, но on Monday morning, on my birthday — с днём всегда on.", "in the morning / in the evening, але on Monday morning, on my birthday — із днем завжди on."),
  ("in two days", "⚠ «через» — in: in two days, in ten minutes (не «after two days»); within — «в течение».", "⚠ «через» — in: in two days, in ten minutes (не «after two days»); within — «протягом»."),
  ("for · during · while", "for + сколько (for two hours), during + существительное (during the film), while + предложение (while I was eating).", "for + скільки (for two hours), during + іменник (during the film), while + речення (while I was eating).")], """
g|We have lunch ___ noon.|at|—|0
g|I was born ___ a Monday.|on|—|1
g|It's very hot ___ July.|in|—|2
e|See you in Christmas Day!|in|on|1
e|We met on 2019.|on|in|2
e|I saw him in last week.|in|—|+0
e|We go there on every Sunday.|on|—|+0
e|I'll call you at next Monday.|at|—|+0
o|We|are moving next month.|+0
o|I|visit my parents every weekend.|+0
k|I met her week.|last|3|+0
x|{Где предлог не нужен?||Де прийменник не потрібен?}|… last year;… Monday;… next week;… the morning;… every day|0,2,4|+0
g|I sleep badly ___ night.|at|—|+1
g|What are you doing ___ the weekend?|at/on|—|+1
g|I work ___ night.|at|—|+1
g|Shops are closed ___ Christmas.|at|—|+1
e|I can't sleep in night.|in|at|+1
m|See you at the weekend!|See you on the weekend!|12|+1
g|I go jogging ___ the morning.|in|—|+2
g|We have a meeting ___ Monday morning.|on|—|+2
g|What did you do ___ your birthday?|on|—|+2
g|She called ___ the evening.|in|—|+2
e|I'll see you in Friday evening.|in|on|+2
e|He works on the afternoon.|on|in|+2
g|The train leaves ___ ten minutes.|in|—|+3
g|I'll be back ___ two days.|in|—|+3
g|Please reply ___ 24 hours.|within/in|—|+3
e|The film starts after five minutes.|after|in|+3
e|Call me through an hour.|through|in|+3
d|When is the party?|In two days.;After two days.;Through two days.|0|+3
g|I lived there ___ three years.|for|—|+4
g|She fell asleep ___ the film.|during|—|+4
g|He called ___ I was eating.|while|—|+4
g|We talked ___ hours.|for|—|+4
e|I slept during two hours.|during|for|+4
e|My phone rang while the lesson.|while|during|+4"""),

"pronouns": ([
  ("It's me · between you and me", "⚠ После предлога и be — объектная форма: It's me, between you and me, come with us.", "⚠ Після прийменника й be — об'єктна форма: It's me, between you and me, come with us."),
  ("myself · themselves", "Возвратные: myself, yourself, himself, herself, ourselves, themselves; ⚠ не с relax, feel, wash обычно: Relax! (не «relax yourself»).", "Зворотні: myself, yourself, himself, herself, ourselves, themselves; ⚠ не з relax, feel, wash зазвичай: Relax! (не «relax yourself»)."),
  ("each other", "each other — друг друга: They love each other. We help each other.", "each other — один одного: They love each other. We help each other."),
  ("they (one person)", "they / their — и про одного человека, если пол неизвестен: Someone called, but they didn't leave a message.", "they / their — і про одну людину, якщо стать невідома: Someone called, but they didn't leave a message.")], """
g|Tell ___ the truth.|us|we|0
g|Is this pen yours? — No, it isn't ___.|mine|I|1
g|Our car is old, ___ is new.|theirs|they|2
e|This bag is her.|her|hers|2
e|He gave the book to she.|she|her|0
g|Who's there? — It's ___.|me|I|+0
g|This is between you and ___.|me|I|+0
g|This present is for ___.|him|he|+0
g|Can you come with ___?|us|we|+0
e|Between you and I, he's wrong.|I|me|+0
e|Come with we!|we|us|+0
g|I hurt ___ in the kitchen.|myself|I|+1
g|They enjoyed ___ at the party.|themselves|they|+1
g|She made the cake ___.|herself|she|+1
e|Relax yourself!|yourself|—|+1
e|He hurt hisself.|hisself|himself|+1
e|We did it ourself.|ourself|ourselves|+1
x|{Какие формы правильные?||Які форми правильні?}|myself;ourself;themselves;hisself;herself|0,2,4|+1
g|They love each ___.|other|—|+2
g|We help ___ other.|each|—|+2
g|Tom and Anna text ___ every day.|each other|—|+2
e|We have known us for years.|us|each other|+2
e|They talk to each others.|others|other|+2
o|We|see each other every week.|+2
g|Someone left ___ umbrella.|their|they|+3
g|If a student is late, ___ must wait outside.|they|—|+3
g|Somebody called, but ___ didn't leave a message.|they|—|+3
m|Everyone has their own opinion.|Everyone has his own opinion.|12|+3
d|Who called?|I don't know, they didn't say their name.;I don't know, it didn't say its name.;I don't know, them didn't say.|0|+3
g|Is this your coat? — Yes, it's ___.|mine|I|1"""),

# ───────────────────────── A2 ─────────────────────────
"past": ([
  ("stopped ↔ visited", "⚠ Согласную удваиваем, только если слог ударный: stopped, planned, preferred; но visited, opened, happened.", "⚠ Приголосну подвоюємо, лише якщо склад наголошений: stopped, planned, preferred; але visited, opened, happened."),
  ("two days ago", "ago — «назад», после отрезка времени: two days ago (не «before two days»).", "ago — «тому», після відрізку часу: two days ago (не «before two days»)."),
  ("Who called?", "⚠ Вопрос к подлежащему — без did: Who called you? What happened? (не «What did happen»).", "⚠ Питання до підмета — без did: Who called you? What happened? (не «What did happen»).")], """
g|She ___ her room yesterday.|cleaned|clean|0
g|We ___ a taxi.|stopped|stop|1
g|___ he call you?|Did|do|2
g|I ___ go out last night.|didn't/did not|do (not)|3
e|She didn't came.|came|come|3
g|We ___ our trip carefully.|planned|plan|+0
g|I ___ my grandma last week.|visited|visit|+0
g|She ___ the door.|opened|open|+0
g|What ___?|happened|happen|+0
e|We visitted the museum.|visitted|visited|+0
e|They planed a party.|planed|planned|+0
x|{Где форма правильная?||Де форма правильна?}|stopped;visitted;planned;openned;preferred|0,2,4|+0
g|I met him three years ___.|ago|—|+1
g|She left an hour ___.|ago|—|+1
g|How long ___ did you arrive?|ago|—|+1
e|I came here two years before.|before|ago|+1
o|We|moved here two years ago.|+1
o|How long ago|did you start?|+1
g|Who ___ you?|called|call|+2
g|What ___ at the party?|happened|happen|+2
g|Who ___ this cake?|baked|bake|+2
e|Who did called you?|did|—|+2
e|What did happened?|did|—|+2
d|Who cooked dinner?|My dad did.;My dad was.;My dad does.|0|+2
g|We ___ until midnight.|talked|talk|0"""),

"compare": ([
  ("happier ↔ more careful", "⚠ Двусложные: на -y — -ier (happier, busier); остальные чаще с more (more careful, more boring).", "⚠ Двоскладові: на -y — -ier (happier, busier); інші частіше з more (more careful, more boring)."),
  ("further · elder", "⚠ far → farther / further; old → older, а о старших в семье — elder (my elder sister), но не с than.", "⚠ far → farther / further; old → older, а про старших у родині — elder (my elder sister), але не з than."),
  ("less · the least", "less / the least — меньше / меньше всего: less expensive, the least interesting; less time.", "less / the least — менше / найменше: less expensive, the least interesting; less time."),
  ("the sooner, the better", "the + сравн., the + сравн. — «чем …, тем …»: The sooner, the better. The more you practise, the better you get.", "the + вищий ступінь, the + вищий ступінь — «що …, то …»: The sooner, the better. The more you practise, the better you get."),
  ("much bigger · a bit cheaper", "Усилить сравнение: much / a lot / far / a bit + сравн.: much bigger (не «very bigger»).", "Підсилити порівняння: much / a lot / far / a bit + вищий ступінь: much bigger (не «very bigger»)."),
  ("than me · than I am", "than me (разговорно) = than I am (формально); ⚠ не сокращаем в конце: than I am, не «than I'm».", "than me (розмовно) = than I am (формально); ⚠ не скорочуємо в кінці: than I am, не «than I'm».")], """
g|This box is ___ than that one.|heavier|heavy|4
g|She is the ___ student in the class.|smartest|smart|0
g|This is the most ___ book I've read.|interesting|interesting|1
g|My cold is ___ today.|worse|bad|2
e|He's as tall than his dad.|than|as|3
g|She looks ___ today.|happier|happy|+0
g|Be ___ next time!|more careful|careful|+0
g|This film is ___ than the book.|more boring|boring|+0
g|It's the ___ day of the year.|busiest|busy|+0
e|Be carefuller!|carefuller|more careful|+0
e|She is happyer now.|happyer|happier|+0
x|{Какие формы правильные?||Які форми правильні?}|happier;more happy;more careful;carefuller;the busiest;the most busy|0,2,4|+0
g|My ___ sister is a doctor.|elder/older|old|+1
g|How much ___ is it to the station?|further/farther|far|+1
g|Let's not discuss it any ___.|further|far|+1
e|The station is farer than I thought.|farer|further|+1
e|My brother is elder than me.|elder|older|+1
m|my elder brother|my older brother|12|+1
g|This phone is ___ expensive than that one.|less|—|+2
g|He is the ___ patient person I know.|least|—|+2
g|I eat ___ sugar now.|less|—|+2
e|It's the less interesting film.|less|least|+2
e|I have least time than you.|least|less|+2
o|Trains are|less comfortable than planes.|+2
g|The sooner, ___ better.|the|—|+3
g|The more you practise, the ___ you get.|better|good|+3
g|The ___ I wait, the more nervous I get.|longer|long|+3
g|The ___ you read, the more you know.|more|much|+3
e|The more, the best.|best|better|+3
o|The older he gets,|the wiser he becomes.|+3
g|This car is ___ bigger than mine.|much/a lot/far|—|+4
g|It's a ___ cheaper online.|bit|—|+4
g|Today is a lot ___ than yesterday.|warmer|warm|+4
e|This is very better.|very|much|+4
e|She is very taller than me.|very|much|+4
o|Kyiv is|much bigger than Lutsk.|+4
g|She is taller than ___.|me/I am|I|+5
m|He's older than me.|He's older than I am.|12|+5
m|She runs faster than him.|She runs faster than he does.|12|+5
e|He is taller than I'm.|I'm|I am|+5
g|This test is ___ than the last one.|more difficult|difficult|1
g|He's the ___ player in the team.|best|good|2
g|My room is ___ than yours.|bigger|big|4"""),

"pastirr": ([
  ("bought · thought · caught", "Группа -ought / -aught: buy — bought, think — thought, bring — brought, catch — caught, teach — taught.", "Група -ought / -aught: buy — bought, think — thought, bring — brought, catch — caught, teach — taught."),
  ("sang · drank · swam", "Группа i → a: sing — sang, drink — drank, swim — swam, begin — began.", "Група i → a: sing — sang, drink — drank, swim — swam, begin — began."),
  ("cut · put · hit", "⚠ Не меняются: cut, put, hit, let, cost, set — cut — cut — cut.", "⚠ Не змінюються: cut, put, hit, let, cost, set — cut — cut — cut."),
  ("read [red] · lie → lay", "⚠ read в прошлом пишется так же, читается [red]; lie (лежать) — lay, lay (класть) — laid.", "⚠ read у минулому пишеться так само, читається [red]; lie (лежати) — lay, lay (класти) — laid.")], """
g|We ___ to the sea last summer.|drove|drive|0
g|What did you ___ yesterday?|do|do|1
g|She didn't ___ the bus.|catch|catch|2
g|___ you at home last night?|Were|be|3
e|You was right.|was|were|3
g|I ___ a new phone yesterday.|bought|buy|+0
g|She ___ it was a good idea.|thought|think|+0
g|He ___ me some flowers.|brought|bring|+0
g|We ___ the last train.|caught|catch|+0
e|My teacher teached me a lot.|teached|taught|+0
e|I thinked about you.|thinked|thought|+0
g|They ___ a song.|sang|sing|+1
g|He ___ too much coffee.|drank|drink|+1
g|We ___ in the lake.|swam|swim|+1
g|The film ___ at eight.|began|begin|+1
e|She singed beautifully.|singed|sang|+1
e|We swimmed every day.|swimmed|swam|+1
g|I ___ my finger yesterday.|cut|cut|+2
g|She ___ the keys on the table.|put|put|+2
g|The ticket ___ 20 euros.|cost|cost|+2
g|He ___ the ball very hard.|hit|hit|+2
e|The dinner costed a lot.|costed|cost|+2
e|I putted it in my bag.|putted|put|+2
x|{Какие формы прошедшего правильные?||Які форми минулого правильні?}|cut;cutted;taught;teached;swam;bought|0,2,4,5|+2
g|I ___ that book last year.|read|read|+3
g|Yesterday I ___ in bed all day.|lay|lie|+3
g|She ___ the baby on the bed.|laid|lay|+3
e|I readed it twice.|readed|read|+3
e|He layed on the sofa all evening.|layed|lay|+3
d|Did you read the news?|Yes, I read it this morning.;Yes, I readed it this morning.;Yes, I red it.|0|+3
g|We didn't ___ anything at the shop.|buy|buy|2"""),

"future": ([
  ("The train leaves at 6.", "Расписание — Present Simple: The train leaves at 6 tomorrow. The film starts at 8.", "Розклад — Present Simple: The train leaves at 6 tomorrow. The film starts at 8."),
  ("when I get home", "⚠ После when, if, as soon as, before, until — Present, не will: I'll call you when I get home.", "⚠ Після when, if, as soon as, before, until — Present, не will: I'll call you when I get home."),
  ("I'll help · It won't open", "will — обещание, предложение помощи, отказ: I'll help you. I won't tell anyone. The door won't open.", "will — обіцянка, пропозиція допомоги, відмова: I'll help you. I won't tell anyone. The door won't open."),
  ("Shall I …? · Shall we …?", "Shall I …? / Shall we …? — предложить: Shall I open the window? Shall we go?", "Shall I …? / Shall we …? — запропонувати: Shall I open the window? Shall we go?"),
  ("about to · will be doing", "be about to — вот-вот; will be + -ing — будет в процессе: This time tomorrow I'll be flying.", "be about to — ось-ось; will be + -ing — буде в процесі: This time tomorrow I'll be flying.")], """
g|We ___ buy a new car next year. We've saved enough.|are going to/'re going to|go|0
g|The phone is ringing. — I ___ answer it!|will/'ll|will|1
g|Be careful! You ___ fall!|are going to/'re going to|go|2
g|I'm sure you ___ enjoy the film.|will/'ll|will|3
g|We ___ dinner with friends on Friday. It's arranged.|are having/'re having|have|4
g|The train ___ at 6:40 tomorrow.|leaves|leave|+0
g|What time ___ the film start tomorrow?|does|do|+0
g|The shop ___ at 9 on Monday.|opens|open|+0
m|The bus leaves at 8 tomorrow.|The bus is leaving at 8 tomorrow.|12|+0
d|When does the concert start?|It starts at seven.;It will starting at seven.;It starting at seven.|0|+0
o|Our flight|leaves at 10 tomorrow.|+0
g|I'll call you when I ___ home.|get|get|+1
g|Wait here until I ___ back.|come|come|+1
g|Before you ___, close the window.|leave|leave|+1
e|As soon as I will arrive, I'll text you.|will|—|+1
e|I'll tell them when they will arrive.|will|—|+1
m|I'll call you when I get home.|I'll call you when I will get home.|1|+1
o|I'll|phone you when I arrive.|+1
g|Don't worry, I ___ forget.|won't/will not|will (not)|+2
g|This bag is heavy. — I ___ carry it for you.|will/'ll|will|+2
g|The car ___ start. I don't know why.|won't/will not|will (not)|+2
g|I promise I ___ be late.|won't/will not|will (not)|+2
e|I promise I don't tell anyone.|don't|won't|+2
d|I'm cold.|I'll close the window.;I close the window.;I'm closing the window tomorrow.|0|+2
g|___ I open the window?|Shall|—|+3
g|___ we go for a walk?|Shall|—|+3
g|What time shall we ___?|meet|meet|+3
e|Shall I to help you?|to|—|+3
o|Shall|we order pizza tonight?|+3
d|Shall we take a taxi?|Good idea!;Yes, we shall take.;Yes, I shall.|0|+3
g|Hurry up! The film is ___ to start.|about|—|+4
g|This time tomorrow I ___ on a beach.|will be lying/'ll be lying|lie|+4
g|Don't call at 8 — I ___ dinner.|will be having/'ll be having|have|+4
g|The train is about ___ leave.|to|—|+4
e|The shop is about closing.|closing|to close|+4
o|At 10 tomorrow|I will be sitting in a meeting.|+4
g|Look at those clouds! It ___ snow.|is going to|go|2
g|He's driving too fast. He ___ crash!|is going to|go|2
g|I ___ Anna for lunch tomorrow. We booked a table.|am meeting|meet|4"""),

"quant": ([
  ("few ↔ a few", "⚠ few / little — мало (плохо): I have few friends here; a few / a little — немного (хорошо): I have a few friends here.", "⚠ few / little — мало (погано): I have few friends here; a few / a little — трохи (добре): I have a few friends here."),
  ("any = any one", "any в утверждении — «любой»: Take any seat. Call me any time.", "any у ствердженні — «будь-який»: Take any seat. Call me any time."),
  ("no · none", "no + существительное (no money), none — без существительного (None of them came); ⚠ одно отрицание: I don't have any (не «don't have no»).", "no + іменник (no money), none — без іменника (None of them came); ⚠ одне заперечення: I don't have any (не «don't have no»)."),
  ("both · either · neither", "both — оба; either — любой из двух / тоже нет; neither — ни один из двух: Both are good. Neither was right.", "both — обидва; either — будь-який із двох / теж ні; neither — жоден із двох: Both are good. Neither was right."),
  ("too much · too many · enough", "too much / too many — слишком (много); enough перед существительным (enough money) и после прилагательного (old enough).", "too much / too many — забагато; enough перед іменником (enough money) і після прикметника (old enough)."),
  ("a lot of ↔ much", "⚠ В утверждениях — a lot of; much и many — чаще в вопросах и отрицаниях: I have a lot of work (не «much work»).", "⚠ У ствердженнях — a lot of; much і many — частіше в питаннях і запереченнях: I have a lot of work (не «much work»).")], """
g|How ___ brothers do you have?|many|—|0
g|How ___ does it cost?|much|—|1
g|Would you like ___ tea?|some|—|2
g|There's ___ juice left, not much.|a little|—|3
g|She has ___ books.|a lot of/lots of|—|4
e|We have a lot friends.|lot|lot of|4
x|{Что считаем с much?||Що рахуємо з much?}|money;time;apple;water;friend;advice|0,1,3,5|1
g|He's sad. He has ___ friends here.|few|—|+0
g|Don't worry, we have ___ minutes left.|a few|—|+0
g|There is ___ hope now. It's very bad.|little|—|+0
g|I speak ___ Spanish, so I can order food.|a little|—|+0
m|I have a few friends here, so I'm happy.|I have few friends here, so I'm happy.|1|+0
d|Do you speak French?|Yes, a little.;Yes, little.;Yes, a few.|0|+0
g|Take ___ seat you like.|any|—|+1
g|Call me ___ time.|any|—|+1
g|You can buy it in ___ shop.|any|—|+1
m|Any child can do it.|Some child can do it.|1|+1
o|You can|come any day.|+1
d|Which bus can I take?|Any bus. They all go there.;Some bus.;No bus.|0|+1
g|I have ___ money.|no|—|+2
g|___ of my friends came.|None|—|+2
g|There's ___ milk left.|no|—|+2
e|I have none money.|none|no|+2
e|No of them knew the answer.|No|None|+2
e|I don't have no time.|no|any|+2
g|___ my parents are teachers.|Both|—|+3
g|You can take ___ road. They both go to the city.|either|—|+3
g|___ of them was right.|Neither|—|+3
g|I don't like ___ of them.|either|—|+3
e|Both of them was late.|was|were|+3
e|I like the both cars.|the|—|+3
g|There are too ___ people here.|many|—|+4
g|I drank too ___ coffee.|much|—|+4
g|Is there ___ food for everyone?|enough|—|+4
g|He isn't old ___ to drive.|enough|—|+4
e|There is too many noise.|many|much|+4
o|He|isn't old enough to vote.|+4
g|I have ___ free time this week.|a lot of/lots of|—|+5
g|We don't have ___ time.|much|—|+5
m|I have a lot of work today.|I have much work today.|1|+5
m|Do you have much time?|Do you have a lot of time?|12|+5
g|How ___ cups of coffee do you drink a day?|many|—|0
g|There were ___ people at the concert.|a lot of/lots of|—|4"""),

"freq": ([
  ("have never been", "С модальным и сложным временем — после первого вспомогательного: I have never been …, You can always …", "З модальним і складним часом — після першого допоміжного: I have never been …, You can always …"),
  ("Sometimes I … · not «Always I …»", "⚠ sometimes, usually, often можно поставить в начало; always и never — нет.", "⚠ sometimes, usually, often можна поставити на початок; always і never — ні."),
  ("hardly ever · rarely", "hardly ever, rarely, seldom — почти никогда, редко; ⚠ уже отрицание: hardly ever (не «hardly never»).", "hardly ever, rarely, seldom — майже ніколи, рідко; ⚠ уже заперечення: hardly ever (не «hardly never»)."),
  ("once · twice · three times a …", "Сколько раз: once / twice / three times a week (не «two times in week»).", "Скільки разів: once / twice / three times a week (не «two times in week»).")], """
o|She|usually walks to work.|0
o|They|are always happy to help.|1
g|How ___ do you see your sister? — Every week.|often|—|2
e|I never don't eat meat.|don't|—|3
o|I|have never been to Spain.|+0
o|You|can always call me.|+0
o|She|has often helped me.|+0
k|I have seen snow.|never|2|+0
k|You can ask me.|always|2|+0
g|We have ___ met before. — Nice to meet you!|never|—|+0
o|Sometimes|I walk to work.|+1
o|Usually|we eat at home.|+1
m|Sometimes I cook.|Always I cook.|1|+1
m|Often we go to the park.|We often go to the park.|12|+1
k|I walk to work.|sometimes|1|+1|0;4
x|{Какие слова можно поставить в начало?||Які слова можна поставити на початок?}|sometimes;usually;always;often;never|0,1,3|+1
g|He ___ ever calls me. Maybe once a year.|hardly|—|+2
g|We ___ eat out. It's expensive.|rarely/seldom|—|+2
g|I hardly ___ watch TV.|ever|—|+2
e|I hardly never go there.|never|ever|+2
o|I|hardly ever drink coffee.|+2
d|Do you go to the cinema?|Hardly ever.;Hardly never.;Not hardly.|0|+2
g|I go swimming ___ a week.|once|1×|+3
g|We eat out ___ a month.|twice|2×|+3
g|Take this medicine three times ___ day.|a|—|+3
e|I visit her two times in a week.|in|—|+3
e|We meet twice in month.|in|a|+3
d|How often do you go to the gym?|Twice a week.;Two times in week.;Twice week.|0|+3
o|The trains|are often late.|1
g|I ___ drink alcohol, not even at parties.|never|—|3"""),

"place": ([
  ("in the car ↔ on the bus", "⚠ in the car, in a taxi (маленькое, сидим внутри); но on the bus, on the train, on the plane.", "⚠ in the car, in a taxi (мале, сидимо всередині); але on the bus, on the train, on the plane."),
  ("at the corner ↔ in the corner", "at / on the corner — на углу улицы; in the corner — в углу комнаты.", "at / on the corner — на розі вулиці; in the corner — у кутку кімнати."),
  ("in the picture · on page 5 · at the top", "in the picture / photo, on page 5, at the top / bottom of the page.", "in the picture / photo, on page 5, at the top / bottom of the page."),
  ("into · onto · through · across · along", "Движение: into (внутрь), onto (на), through (сквозь), across (через, на другую сторону), along (вдоль).", "Рух: into (всередину), onto (на), through (крізь), across (через, на інший бік), along (уздовж)."),
  ("arrive in · arrive at", "⚠ arrive in + город, страна; arrive at + здание, место; «arrive to» — нет.", "⚠ arrive in + місто, країна; arrive at + будівля, місце; «arrive to» — немає.")], """
g|She's ___ the kitchen.|in|—|0
g|The picture is ___ the wall.|on|—|1
g|We're ___ the airport.|at|—|2
g|The shop is ___ to the bank.|next|—|3
g|I'm ___ the bus now.|on|—|+0
g|She's sitting ___ the car.|in|—|+0
g|We met ___ the plane.|on|—|+0
g|Get ___ the taxi!|in/into|—|+0
e|I read a book in the train.|in|on|+0
e|He is waiting on the car.|on|in|+0
x|{Где правильно on?||Де правильно on?}|… the bus;… the car;… the train;… the plane;… a taxi|0,2,3|+0
g|There's a café ___ the corner of the street.|at/on|—|+1
g|The TV is ___ the corner of the room.|in|—|+1
e|Turn left in the corner.|in|at|+1
e|Put the plant at the corner of the room.|at|in|+1
m|The lamp is in the corner of the room.|The lamp is at the corner of the room.|1|+1
o|The bank is|at the corner of Main Street.|+1
g|Who is that ___ the photo?|in|—|+2
g|Write your name ___ the top of the page.|at|—|+2
g|The answer is ___ page 20.|on|—|+2
g|The signature goes ___ the bottom.|at|—|+2
e|Look at the man on the picture.|on|in|+2
e|Sign in the bottom of the page.|in|at|+2
g|She walked ___ the room.|into|—|+3
g|We drove ___ the tunnel.|through|—|+3
g|He swam ___ the river.|across|—|+3
g|The cat jumped ___ the table.|onto|—|+3
e|We walked trough the park.|trough|through|+3
o|They walked|along the river.|+3
g|We arrived ___ London at 6.|in|—|+4
g|We arrived ___ the hotel at 7.|at|—|+4
g|When did you arrive ___ Ukraine?|in|—|+4
e|We arrived to Kyiv yesterday.|to|in|+4
e|I arrived to the station late.|to|at|+4
d|When did you arrive?|We arrived at the airport at 9.;We arrived to the airport at 9.;We arrived on the airport at 9.|0|+4
g|There's nobody ___ the room.|in|—|0"""),

"presperf": ([
  ("seen · written · taken", "Неправильные V3 нужно знать: see — seen, write — written, take — taken, break — broken.", "Неправильні V3 треба знати: see — seen, write — written, take — taken, break — broken."),
  ("not with «yesterday»", "⚠ С точным временем в прошлом (yesterday, last year, in 2019) — Past Simple: I saw him yesterday.", "⚠ З точним часом у минулому (yesterday, last year, in 2019) — Past Simple: I saw him yesterday."),
  ("this week · today", "Период ещё не закончился — Present Perfect: I've drunk three coffees today. Has it rained this week?", "Період ще не закінчився — Present Perfect: I've drunk three coffees today. Has it rained this week?"),
  ("I've lost my keys!", "Новость и результат сейчас: I've lost my keys! (= ключей сейчас нет). Someone has taken my bike!", "Новина й результат зараз: I've lost my keys! (= ключів зараз немає). Someone has taken my bike!"),
  ("been in · been to", "⚠ been in — находился (I've been in Kyiv for a week); been to — съездил и вернулся; gone to — уехал и ещё там.", "⚠ been in — перебував (I've been in Kyiv for a week); been to — з'їздив і повернувся; gone to — поїхав і ще там.")], """
g|They ___ their homework.|have done/'ve done|do|0
g|She has ___ been to Asia.|never|—|1
g|Have you finished ___?|yet|—|2
g|I've ___ seen him. He left a minute ago.|just|—|3
g|Where's Tom? — He's ___ to work.|gone|go|4
e|She has went home.|went|gone|4
g|I've ___ that film.|seen|see|+0
g|She has ___ a book.|written|write|+0
g|Have you ___ your medicine?|taken|take|+0
g|He has ___ his leg.|broken|break|+0
e|I have wrote three emails.|wrote|written|+0
e|We have took a lot of photos.|took|taken|+0
g|I ___ him yesterday.|saw|see|+1
g|We ___ to Rome in 2019.|went|go|+1
g|They ___ married in 2015.|got|get|+1
m|I saw him yesterday.|I have seen him yesterday.|1|+1
m|She called me last night.|She has called me last night.|1|+1
d|When did you buy this car?|Last year.;I have bought it last year.;Since last year.|0|+1
x|{С какими словами нужен Past Simple?||З якими словами потрібен Past Simple?}|yesterday;ever;last week;in 2010;already;just|0,2,3|+1
g|I ___ three cups of coffee today.|have drunk/'ve drunk|drink|+2
g|Has it rained ___ week?|this|—|+2
g|She ___ a lot this year.|has travelled/has traveled/'s travelled/'s traveled|travel|+2
g|I haven't seen her ___ morning.|this|—|+2
m|I've seen him today.|I saw him today.|12|+2
o|We|have had a busy week.|+2
g|Oh no! I ___ my phone!|have lost/'ve lost|lose|+3
g|Look! Someone ___ the window.|has broken/'s broken|break|+3
g|She ___ her leg, so she can't walk.|has broken/'s broken|break|+3
d|Why can't you come in?|I've lost my key.;I lost my key last year.;I lose my key.|0|+3
o|Somebody|has taken my bike!|+3
g|I've ___ in Kyiv for a week now.|been|be|+4
g|Have you ever ___ to Canada?|been|be|+4
g|She's ___ to the shop. She'll be back soon.|gone|go|+4
m|I've been in London for two days.|I've gone in London for two days.|1|+4
e|They've gone to Spain three times.|gone|been|+4
g|Your parcel has ___ arrived.|just|—|3
o|They|have just left.|3"""),

# ───────────────────────── B1 ─────────────────────────
"pp_past": ([
  ("I have lived here for 5 years", "⚠ «Живу здесь 5 лет» — Present Perfect (в укр. и нем. — настоящее время): I have lived here for 5 years.", "⚠ «Живу тут 5 років» — Present Perfect (в укр. і нім. — теперішній час): I have lived here for 5 years."),
  ("Have you ever …? — Yes, I went …", "Опыт — Present Perfect, подробности (когда, где) — Past Simple: Have you been to Italy? — Yes, I went there in 2019.", "Досвід — Present Perfect, подробиці (коли, де) — Past Simple: Have you been to Italy? — Yes, I went there in 2019."),
  ("Shakespeare wrote", "Человека уже нет или период закончился — Past Simple: Shakespeare wrote many plays. I lived in Odesa for 5 years (уже не живу).", "Людини вже немає або період закінчився — Past Simple: Shakespeare wrote many plays. I lived in Odesa for 5 years (уже не живу).")], """
g|We ___ them last Sunday.|visited|visit|0
g|Have you ___ been to a concert?|ever|—|1
g|When ___ she arrive?|did|do|2
g|They've been married ___ ten years.|for|—|3
g|I ___ here for five years.|have lived/'ve lived|live|+0
g|She ___ him since she was a child.|has known/'s known|know|+0
g|How long ___ you had this car?|have|—|+0
e|I live here since 2018.|live|have lived|+0
e|I know him for ten years.|know|have known|+0
d|How long have you been married?|For ten years.;Since ten years.;Ten years ago.|0|+0
g|Have you ever been to Italy? — Yes, I ___ there in 2019.|went|go|+1
g|Have you ever eaten sushi? — Yes, I ___ it last week.|ate|eat|+1
g|I've met her. We ___ at a party.|met|meet|+1
m|Yes, I went there last year.|Yes, I've gone there last year.|1|+1
o|I've been to Japan.|I went there in 2020.|+1
g|Shakespeare ___ many plays.|wrote|write|+2
g|My grandfather ___ in a factory all his life.|worked|work|+2
g|I ___ in Odesa for five years, then I moved.|lived|live|+2
m|Mozart wrote 600 works.|Mozart has written 600 works.|1|+2
m|I lived in Rome for a year. Now I live in Kyiv.|I have lived in Rome for a year. Now I live in Kyiv.|1|+2
g|When ___ you start learning English?|did|do|2
e|When have you arrived?|have|did|2"""),

"pastcont": ([
  ("It was raining …", "Фон рассказа — Past Continuous: It was raining and people were hurrying home.", "Тло розповіді — Past Continuous: It was raining and people were hurrying home."),
  ("I knew (not «was knowing»)", "⚠ Глаголы состояния и в прошлом без -ing: I knew, I wanted, it belonged (не «was knowing»).", "⚠ Дієслова стану й у минулому без -ing: I knew, I wanted, it belonged (не «was knowing»)."),
  ("I was wondering if …", "Вежливая просьба: I was wondering if you could help me.", "Ввічливе прохання: I was wondering if you could help me.")], """
e|We were play cards.|play|playing|0
g|I was cooking ___ the phone rang.|when|—|1
g|She fell asleep ___ she was reading.|while|—|2
g|While I was cleaning, he ___ the shopping.|was doing|do|3
g|It ___ and the streets were wet.|was raining|rain|+0
g|The sun ___ and birds were singing.|was shining|shine|+0
g|People ___ home after work.|were hurrying|hurry|+0
o|It|was getting dark.|+0
e|It rained and everyone were running.|were|was|+0
d|What was the weather like?|It was snowing all day.;It was snow all day.;It snowing all day.|0|+0
g|I ___ the answer.|knew|know|+1
g|She ___ a new car.|wanted|want|+1
g|This house ___ to my grandma.|belonged|belong|+1
g|He ___ tired.|seemed|seem|+1
m|I knew him well.|I was knowing him well.|1|+1
m|We wanted to leave.|We were wanting to leave.|1|+1
g|I was ___ if you could help me.|wondering|wonder|+2
g|I ___ wondering if you're free tonight.|was|be|+2
g|I was wondering if you ___ come.|could/would|can|+2
e|I was wonder if you could call me.|wonder|wondering|+2
o|I was wondering|if you could help me.|+2
d|I was wondering if I could leave early.|Of course, no problem.;Yes, you were.;No, I wasn't.|0|+2
g|We were having dinner ___ the lights went out.|when|—|1
g|While he was reading, she ___ TV.|was watching|watch|3"""),

"obligation": ([
  ("had to", "В прошлом — had to (у must прошедшего нет): I had to work yesterday. Did you have to wait?", "У минулому — had to (у must минулого немає): I had to work yesterday. Did you have to wait?"),
  ("mustn't ≠ don't have to", "⚠ mustn't — нельзя; don't have to — не нужно, можно не делать (нем. «muss nicht» = don't have to!).", "⚠ mustn't — не можна; don't have to — не треба, можна не робити (нім. «muss nicht» = don't have to!)."),
  ("need to · needn't", "need to — нужно; needn't / don't need to — не нужно: You needn't worry (без to после needn't).", "need to — треба; needn't / don't need to — не треба: You needn't worry (без to після needn't)."),
  ("ought to · had better", "ought to = should; had better ('d better) + глагол без to — лучше бы, иначе будет плохо: You'd better go.", "ought to = should; had better ('d better) + дієслово без to — краще б, інакше буде погано: You'd better go."),
  ("be supposed to", "be supposed to — «должен по правилам / так задумано»: You're supposed to wear a helmet. The train is supposed to arrive at 6.", "be supposed to — «має за правилами / так задумано»: You're supposed to wear a helmet. The train is supposed to arrive at 6.")], """
g|You ___ wear a seatbelt. It's the law.|must/have to|must|0
g|I ___ get up at 6 every day.|have to|have to|1
g|You ___ tell anyone. It's a secret.|mustn't/must not|must (not)|2
g|You ___ come if you don't want to.|don't have to/do not have to|have to (not)|3
g|You ___ eat more vegetables.|should|should|4
e|She have to work today.|have|has|1
g|Yesterday I ___ work late.|had to|have to|+0
g|Did you ___ wait long?|have to|have to|+0
g|We ___ take a taxi because the bus didn't come.|had to|have to|+0
e|I must go to the doctor yesterday.|must|had to|+0
e|She musted leave early.|musted|had to|+0
o|We|had to wait for an hour.|+0
d|You don't have to come.|{Можно не приходить.||Можна не приходити.};{Нельзя приходить.||Не можна приходити.};{Нужно прийти.||Треба прийти.}|0|+1
d|You mustn't come.|{Нельзя приходить.||Не можна приходити.};{Можно не приходить.||Можна не приходити.};{Нужно прийти.||Треба прийти.}|0|+1
m|It's Sunday. You don't have to go to school.|It's Sunday. You mustn't go to school.|1|+1
m|It's a secret. You mustn't tell anyone.|It's a secret. You don't have to tell anyone.|1|+1
g|You ___ to book a table. It's always empty.|don't need/do not need|need (not)|+2
g|You ___ worry. Everything is fine.|needn't/don't need to|need (not)|+2
g|I need ___ buy some milk.|to|—|+2
e|You needn't to come.|to|—|+2
e|She needs buy a new phone.|buy|to buy|+2
o|We|need to talk.|+2
g|You ___ better hurry, or you'll miss the train.|had/'d|have|+3
g|You ought ___ see a doctor.|to|—|+3
g|We'd better ___ now. It's late.|go|go|+3
e|You had better to stay home.|to|—|+3
e|You ought see this film.|see|to see|+3
o|You'd better|take an umbrella.|+3
g|You're ___ to wear a uniform at work.|supposed|suppose|+4
g|The train is supposed ___ arrive at 6.|to|—|+4
g|We ___ supposed to be here at 8.|are/'re|be|+4
e|You are suppose to call first.|suppose|supposed|+4
e|He isn't supposed to smoking here.|smoking|smoke|+4
o|What|am I supposed to do?|+4
g|You ___ be 18 to vote.|must/have to|must|0
g|You ___ use your phone during the exam.|mustn't/must not|must (not)|2
g|It's free. You ___ pay.|don't have to/do not have to|have to (not)|3"""),

"cond1": ([
  ("If you heat ice, it melts.", "Zero conditional — то, что всегда так: If + Present, Present: If you heat ice, it melts.", "Zero conditional — те, що завжди так: If + Present, Present: If you heat ice, it melts."),
  ("If you see him, tell him.", "В главной части может быть просьба / приказ: If you see him, tell him to call me.", "У головній частині може бути прохання / наказ: If you see him, tell him to call me."),
  ("might · can", "В главной — may / might / can: If it rains, we might stay at home. If you finish, you can go.", "У головній — may / might / can: If it rains, we might stay at home. If you finish, you can go."),
  ("in case", "in case — «на случай, если» (заранее): Take an umbrella in case it rains.", "in case — «на випадок, якщо» (заздалегідь): Take an umbrella in case it rains."),
  ("as long as · provided", "as long as / provided (that) — «при условии, что»: You can go as long as you're back by ten.", "as long as / provided (that) — «за умови, що»: You can go as long as you're back by ten.")], """
g|If you ___ hungry, eat something.|are|be|0
g|If it's sunny, we ___ to the beach.|will go/'ll go|go|1
g|I won't go ___ you come with me.|unless|—|2
g|When I ___ to Lviv, I'll visit you.|come/go|come|3
k|I'll call you as I arrive.|soon as|4|3
g|If you heat ice, it ___.|melts|melt|+0
g|If you mix red and white, you ___ pink.|get|get|+0
g|Plants die if they ___ water.|don't get/do not get|get (not)|+0
e|If you heat water, it boil.|boil|boils|+0
o|If you press this button,|the door opens.|+0
m|If I drink coffee at night, I can't sleep.|If I will drink coffee at night, I can't sleep.|1|+0
g|If you see Tom, ___ him to call me.|tell|tell|+1
g|If you're tired, ___ a break.|take|take|+1
g|If you have questions, ___ me.|ask|ask|+1
e|If you will see him, say hello.|will|—|+1
o|If you need help,|call me.|+1
d|What if I get lost?|If you get lost, call me.;If you will get lost, call me.;If you got lost, call me.|0|+1
g|If it rains, we ___ stay at home. Maybe.|might/may|might|+2
g|If you finish early, you ___ go home.|can/may|can|+2
g|If we hurry, we ___ catch the bus.|might/may/can/will|might|+2
e|If she calls, I might to answer.|to|—|+2
e|If you're free, you can coming.|coming|come|+2
o|If you're lucky,|you might see a deer.|+2
g|Take an umbrella ___ it rains.|in case|—|+3
g|I'll write it down in ___ I forget.|case|—|+3
g|Here's my number ___ you need anything.|in case|—|+3
e|Take a jacket in the case it gets cold.|the|—|+3
m|Take water in case you get thirsty.|Take water in case you will get thirsty.|1|+3
g|You can go out ___ long as you're back by ten.|as|—|+4
g|I'll lend you the car ___ you drive carefully.|provided/as long as|—|+4
g|As long as you ___ hard, you'll pass.|work|work|+4
g|Provided ___ it doesn't rain, we'll have a picnic.|that|—|+4
e|As long as you will help, we'll finish.|will|—|+4
o|You can stay|as long as you're quiet.|+4
g|We'll miss the train ___ we leave now.|unless|—|2"""),

"cond2": ([
  ("If she were …", "⚠ were — для всех лиц (If she were here); was — разговорно, но If I were you — только were.", "⚠ were — для всіх осіб (If she were here); was — розмовно, але If I were you — лише were."),
  ("if-clause: comma", "Если if-часть первая — запятая; если вторая — без запятой: I'd buy it if I had money.", "Якщо if-частина перша — кома; якщо друга — без коми: I'd buy it if I had money."),
  ("no would after if", "⚠ would не ставим в if-часть: If I had time (не «If I would have time»), I'd call you.", "⚠ would не ставимо в if-частину: If I had time (не «If I would have time»), I'd call you."),
  ("1st ↔ 2nd conditional", "1-е — реально (If it rains tomorrow, we'll stay); 2-е — маловероятно или нереально сейчас (If I won a million, I'd …).", "1-ше — реально (If it rains tomorrow, we'll stay); 2-ге — малоймовірно або нереально зараз (If I won a million, I'd …).")], """
g|If I ___ his number, I would call him.|knew|know|0
g|She ___ happier if she had more friends.|would be/'d be|be|1
g|If I ___ you, I wouldn't do that.|were|be|2
g|If I had time, I ___ help you.|could/might/would|can|3
k|If I had money, buy a car.|I'd|4|1
g|If she ___ here, she would help us.|were/was|be|+0
g|If it ___ warmer, we'd go swimming.|were/was|be|+0
g|If the weather ___ nicer, we could sit outside.|were/was|be|+0
m|If he were rich, he'd travel.|If he was rich, he'd travel.|12|+0
e|If I be taller, I'd play basketball.|be|were|+0
d|What would you do if you were me?|I'd talk to her.;I'll talk to her.;I talk to her.|0|+0
g|We'd go out ___ it weren't raining.|if|—|+1
o|I would buy that car|if I had enough money.|+1
o|If I had more time,|I would read more.|+1
m|If I had a dog, I would walk every day.|If I had a dog I would walk every day.|1|+1
m|I would help you if I could.|I would help you, if I could.|1|+1
g|If they ___ more, they'd pass.|studied|study|+2
g|What would happen if everyone ___ the same?|thought|think|+2
m|If I had time, I'd call you.|If I would have time, I'd call you.|1|+2
m|If she knew, she would tell us.|If she would know, she would tell us.|1|+2
g|If I ___ a bird, I would fly.|were|be|+3
d|If it rains tomorrow, …|we'll stay at home.;we would stayed at home.;we stayed at home.|0|+3
d|If I won a million, …|I'd buy a house.;I'll bought a house.;I buy a house.|0|+3
m|If I see her tomorrow, I'll tell her.|If I saw her tomorrow, I'd tell her.|12|+3
g|If I ___ you, I would call her.|were|be|2"""),

"passive": ([
  ("is being built", "Пассив в Continuous: is / are / was being + V3: The road is being repaired.", "Пасив у Continuous: is / are / was being + V3: The road is being repaired."),
  ("I was given a book.", "⚠ Два объекта — обычно подлежащее человек: I was given a book (A book was given to me — тоже можно).", "⚠ Два об'єкти — зазвичай підмет людина: I was given a book (A book was given to me — теж можна)."),
  ("got stolen", "get + V3 — разговорный пассив, часто о неприятном: My bike got stolen. They got married.", "get + V3 — розмовний пасив, часто про неприємне: My bike got stolen. They got married."),
  ("It is said that … · He is said to …", "Безличный пассив: It is said that he is rich = He is said to be rich.", "Безособовий пасив: It is said that he is rich = He is said to be rich.")], """
g|These cars ___ in Germany.|are made|make|0
g|The bridge ___ in 1890.|was built|build|1
g|The work ___ by Friday.|will be finished|finish|2
g|The book was translated ___ my teacher.|by|—|3
g|The form must ___ in English.|be completed|complete|4
e|The homework must be do today.|do|done|4
x|{Какие предложения — пассив?||Які речення — пасив?}|The car was washed.;He washed the car.;The window is being cleaned.;My bike got stolen.;She is cleaning.|0,2,3|0
g|The road ___ at the moment.|is being repaired|repair|+0
g|A new school ___ in our street.|is being built|build|+0
g|When I arrived, the room ___.|was being cleaned|clean|+0
e|The house is be painted now.|be|being|+0
e|We are being watch.|watch|watched|+0
o|The patient|is being examined now.|+0
g|I ___ a present yesterday.|was given|give|+1
g|She ___ a job last week.|was offered|offer|+1
g|We ___ the answer.|were told|tell|+1
m|I was given a book.|A book was given to me.|12|+1
e|I was give a prize.|give|given|+1
o|We|were shown the new office.|+1
g|My bike got ___.|stolen|steal|+2
g|He ___ hurt in the match.|got|get|+2
g|They got ___ last year.|married|marry|+2
e|My phone got broke.|broke|broken|+2
m|My car got stolen.|My car was stolen.|12|+2
o|Three people|got injured in the accident.|+2
g|It ___ said that he is very rich.|is|be|+3
g|He is said ___ very rich.|to be|be|+3
g|It is believed ___ the house is haunted.|that|—|+3
e|She is said being the best.|being|to be|+3
e|It is say that the hotel is great.|say|said|+3
o|The painting|is said to be very old.|+3
g|The house ___ sold. Someone else lives there now.|has been|be|2
g|The cake was made ___ my grandma.|by|—|3
g|This medicine must ___ after meals.|be taken|take|4"""),

"relative": ([
  ("My sister, who …,", "⚠ Запятые меняют смысл: My sister who lives in Kyiv (у меня несколько сестёр) ↔ My sister, who lives in Kyiv, … (сестра одна).", "⚠ Коми змінюють зміст: My sister who lives in Kyiv (у мене кілька сестер) ↔ My sister, who lives in Kyiv, … (сестра одна)."),
  ("no «that» after a comma", "⚠ После запятой that нельзя: My car, which is red, … Anna, who …", "⚠ Після коми that не можна: My car, which is red, … Anna, who …"),
  ("the man I talked to", "Предлог в конце (разговорно): the man I talked to = the man to whom I talked (официально).", "Прийменник у кінці (розмовно): the man I talked to = the man to whom I talked (офіційно)."),
  ("…, which annoyed me", "which — о всём предложении (после запятой): He was late, which annoyed me (не «what», не «that»).", "which — про все речення (після коми): He was late, which annoyed me (не «what», не «that»)."),
  ("What I need is …", "what — «то, что»: What I need is coffee. I don't understand what you mean (не «that», не «which»).", "what — «те, що»: What I need is coffee. I don't understand what you mean (не «that», не «which»).")], """
g|The man ___ called you is my dad.|who/that|—|0
g|The phone ___ is on the table is mine.|which/that|—|1
g|Everything ___ he said was true.|that|—|2
g|That's the hospital ___ I was born.|where|—|3
g|The girl ___ dog bit me apologised.|whose|—|4
o|The film|we saw yesterday was great.|5
o|The cake|you made is delicious.|5
o|Is this the book|you were talking about?|5
x|{Где можно that?||Де можна that?}|The book that I read …;My mum, that is a nurse, …;The car that he bought …;Kyiv, that is big, …|0,2|+1
m|My sister, who lives in Kyiv, is a doctor.|My sister who lives in Kyiv is a doctor.|12|+0
o|My father,|who is 70, still works.|+0
o|The Dnipro,|which flows through Kyiv, is very long.|+0
g|Kyiv, ___ is the capital, is beautiful.|which|—|+0
d|My brother, who lives in Lviv, is a doctor. — How many brothers?|One.;More than one.;None.|0|+0
e|My car, that is old, still works.|that|which|+1
e|Anna, that is my neighbour, is very kind.|that|who|+1
m|Our house, which is old, is cold.|Our house, that is old, is cold.|1|+1
g|Paris, ___ I visited last year, is lovely.|which|—|+1
o|This is the man|I talked to.|+2
o|That's the house|I told you about.|+2
g|The friend I went ___ is from Italy.|with|—|+2
g|The man to ___ I spoke was polite.|whom|—|+2
e|The man to who I spoke was polite.|who|whom|+2
e|This is the song I was talking.|talking|talking about|+2
g|He was late, ___ annoyed everyone.|which|—|+3
g|She passed the exam, ___ surprised us all.|which|—|+3
e|It rained all day, what was terrible.|what|which|+3
e|He didn't call, that made me sad.|that|which|+3
o|They won the match,|which nobody expected.|+3
g|___ I need is a holiday.|What|—|+4
g|I don't understand ___ you mean.|what|—|+4
g|Tell me ___ happened.|what|—|+4
e|That I need is a coffee.|That|What|+4
e|I don't know which you want.|which|what|+4
e|Do what that you want.|that|—|+4
g|I lost the ring ___ he gave me.|which/that|—|1
g|Where is the bag ___ was on the chair?|which/that|—|1
g|It's the best film ___ I've ever seen.|that/which|—|2
g|The car ___ I wanted was too expensive.|that/which|—|2
g|The writer ___ books I love lives here.|whose|—|4"""),

"gerund": ([
  ("stop doing ↔ stop to do", "⚠ Смысл меняется: stop / remember / forget / try + -ing ↔ + to: I stopped smoking (бросил) ↔ I stopped to smoke (остановился, чтобы покурить).", "⚠ Зміст змінюється: stop / remember / forget / try + -ing ↔ + to: I stopped smoking (кинув) ↔ I stopped to smoke (зупинився, щоб покурити)."),
  ("like doing = like to do", "like, love, hate, start, begin, prefer — и с -ing, и с to, смысл почти тот же: I like swimming = I like to swim.", "like, love, hate, start, begin, prefer — і з -ing, і з to, зміст майже той самий: I like swimming = I like to swim."),
  ("look forward to doing", "⚠ Здесь to — предлог, поэтому -ing: look forward to seeing you, be used to working, object to paying.", "⚠ Тут to — прийменник, тому -ing: look forward to seeing you, be used to working, object to paying."),
  ("make me laugh · let me go", "make / let + объект + глагол без to: She made me laugh. Let me help you.", "make / let + об'єкт + дієслово без to: She made me laugh. Let me help you."),
  ("It's easy to …", "It is + прилагательное + to …: It's easy to learn = Learning is easy.", "It is + прикметник + to …: It's easy to learn = Learning is easy.")], """
g|He finished ___ his car.|washing|wash|0
g|I'd like ___ a coffee.|to have|have|1
g|She left without ___ goodbye.|saying|say|2
g|___ English is fun.|Learning|learn|3
e|Read books is my hobby.|Read|Reading|3
x|{После каких глаголов -ing?||Після яких дієслів -ing?}|enjoy;want;mind;decide;finish;hope|0,2,4|0
g|I stopped ___ two years ago. I don't smoke now.|smoking|smoke|+0
g|We stopped ___ some photos.|to take|take|+0
g|Remember ___ the door when you leave!|to lock|lock|+0
g|I remember ___ him at the party.|meeting|meet|+0
m|I'll never forget meeting you.|I'll never forget to meet you.|1|+0
d|Did you remember to buy milk?|Oh no, I forgot!;Yes, I remember buying milk once.;No, I stopped to buy.|0|+0
g|I love ___ in the rain.|walking/to walk|walk|+1
g|It started ___.|raining/to rain|rain|+1
g|She hates ___ early.|getting up/to get up|get up|+1
g|We prefer ___ by train.|travelling/traveling/to travel|travel|+1
m|I like swimming.|I like to swim.|12|+1
m|It began to snow.|It began snowing.|12|+1
g|I'm looking forward to ___ you.|seeing|see|+2
g|She's used to ___ hard.|working|work|+2
g|I object to ___ so much.|paying|pay|+2
e|I look forward to hear from you.|hear|hearing|+2
e|We're looking forward to meet you.|meet|meeting|+2
o|I'm|looking forward to seeing you.|+2
g|She made me ___.|laugh|laugh|+3
g|My parents let me ___ out late.|stay|stay|+3
g|Don't make me ___ again!|ask|ask|+3
e|He made me to wait.|to|—|+3
e|Let me to help you.|to|—|+3
o|Let|me think about it.|+3
g|It's easy ___ this app.|to use|use|+4
g|It's important ___ water.|to drink|drink|+4
g|It was nice ___ you.|to meet|meet|+4
e|It's hard learn Chinese.|learn|to learn|+4
m|It's fun to ski.|Skiing is fun.|12|+4
o|It's not easy|to find a good job.|+4"""),

"used_to": ([
  ("would (habit)", "would — тоже повторявшиеся действия в прошлом, но не состояния: We would play outside every day; не «I would have a dog».", "would — теж дії, що повторювалися в минулому, але не стани: We would play outside every day; не «I would have a dog»."),
  ("get used to", "get used to + -ing — привыкать: I'm getting used to living here.", "get used to + -ing — звикати: I'm getting used to living here."),
  ("I usually … (not «I use to»)", "⚠ В настоящем used to нет: I usually get up early (не «I use to get up»).", "⚠ У теперішньому used to немає: I usually get up early (не «I use to get up»).")], """
g|My dad ___ smoke, but he stopped.|used to|use|0
g|___ you use to play football?|Did|do|1
g|I'm not used to ___ so much.|eating|eat|2
e|I didn't used to like fish.|used|use|1
e|She is used to live alone.|live|living|2
x|{Какие предложения правильные?||Які речення правильні?}|I used to live in Lviv.;I use to live in Lviv.;Did you use to smoke?;Did you used to smoke?;I'm used to working late.|0,2,4|1
g|Every summer we ___ swim in the river.|would/used to|would|+0
g|My grandma ___ tell us stories every night.|would/used to|would|+0
m|I used to have a dog.|I would have a dog.|1|+0
m|We would go fishing every Sunday.|We used to go fishing every Sunday.|12|+0
e|When I was a child, I would have long hair.|would|used to|+0
o|As kids,|we would play outside all day.|+0
g|I'm getting used to ___ on the left.|driving|drive|+1
g|You'll soon get used ___ it.|to|—|+1
g|It took me a year to ___ used to the climate.|get|get|+1
e|I can't get used to wake up early.|wake|waking|+1
e|She got use to the noise.|use|used|+1
o|I|am slowly getting used to the cold.|+1
g|I ___ get up at seven every day.|usually|—|+2
m|I usually walk to work.|I use to walk to work.|1|+2
m|She normally finishes at five.|She uses to finish at five.|1|+2
d|What do you do in the mornings?|I usually go jogging.;I use to go jogging.;I used to going jogging.|0|+2
o|I|usually have tea for breakfast.|+2"""),

"phrasal": ([
  ("run out of · look forward to", "Глаголы из трёх частей: run out of, look forward to, get on with — все части обязательны.", "Дієслова з трьох частин: run out of, look forward to, get on with — усі частини обов'язкові."),
  ("take off · pick up", "Многозначность: take off — снять / взлететь; pick up — поднять / забрать / выучить.", "Багатозначність: take off — зняти / злетіти; pick up — підняти / забрати / вивчити."),
  ("up · on · off", "Частица даёт смысл: up — до конца (eat up, fill up), on — продолжать (go on, keep on), off — прочь, сработать (go off).", "Частка дає зміст: up — до кінця (eat up, fill up), on — продовжувати (go on, keep on), off — геть, спрацювати (go off).")], """
g|What time do you get ___?|up|—|0
g|Take your coat ___, please.|off|—|1
o|Can you|turn it down?|2
g|Who looks ___ your kids when you work?|after|—|3
m|Turn it off!|Turn off it!|1|2
m|Can you look after my cat?|Can you look my cat after?|1|3
x|{Где порядок правильный?||Де порядок правильний?}|turn it off;turn off it;pick me up;pick up me;look after her|0,2,4|2
g|We've run out ___ milk.|of|—|+0
g|I'm looking forward ___ the weekend.|to|—|+0
g|How do you get on ___ your colleagues?|with|—|+0
e|We've run out milk.|out|out of|+0
e|I'm looking forward the trip.|forward|forward to|+0
o|We have|run out of sugar.|+0
g|The plane took ___ at 6.|off|—|+1
g|I'll pick you ___ from the station.|up|—|+1
g|She picked ___ Spanish in Spain.|up|—|+1
m|Take off your shoes.|Take your shoes off.|12|+1
m|The plane took off.|The plane took up.|1|+1
d|What time does the plane take off?|At 7:30.;It takes off the coat.;Off at 7:30 takes.|0|+1
g|Eat ___ your vegetables! There are only two left.|up|—|+2
g|Go ___, I'm listening.|on|—|+2
g|Keep ___ trying!|on|—|+2
g|The alarm went ___ at six.|off|—|+2
e|Please go up, tell me more.|up|on|+2
e|The bomb went out.|out|off|+2"""),

"tags": ([
  ("Open it, will you?", "⚠ После повелительного — will you? / can you? / could you?: Close the door, will you?", "⚠ Після наказового — will you? / can you? / could you?: Close the door, will you?"),
  ("Nobody came, did they?", "⚠ nobody, never, nothing — уже отрицание, хвост положительный: You never call, do you? Nobody came, did they?", "⚠ nobody, never, nothing — уже заперечення, хвіст стверджувальний: You never call, do you? Nobody came, did they?"),
  ("There is …, isn't there?", "С there is / there are — хвост с there: There's a lift, isn't there?", "Із there is / there are — хвіст із there: There's a lift, isn't there?")], """
g|It's hot, ___ it?|isn't|—|0
g|She isn't here, ___ she?|is|—|1
g|You live here, ___ you?|don't|—|2
g|Let's eat, ___ we?|shall|—|3
e|I'm right, amn't I?|amn't|aren't|3
d|You're coming tomorrow, aren't you?|Yes, I am.;Yes, I do.;Yes, I come.|0|0
g|Close the door, ___ you?|will/can/would/could|—|+0
g|Pass me the salt, ___ you?|will/can/could/would|—|+0
g|Don't be late, ___ you?|will|—|+0
e|Open the window, do you?|do|will|+0
o|Help me,|will you?|+0
d|Sit down, will you?|Sure.;Yes, I do.;No, I don't sit.|0|+0
g|Nobody called, ___ they?|did|—|+1
g|You never eat meat, ___ you?|do|—|+1
g|Nothing happened, ___ it?|did|—|+1
e|Nobody knows, don't they?|don't|do|+1
e|He never smiles, doesn't he?|doesn't|does|+1
o|Nothing is free,|is it?|+1
g|There's a bank here, ___ there?|isn't|—|+2
g|There aren't any eggs, ___ there?|are|—|+2
g|There was a problem, ___ there?|wasn't|—|+2
e|There is a lift, isn't it?|it|there|+2
e|There weren't many people, was there?|was|were|+2
o|There is a problem,|isn't there?|+2"""),

# ───────────────────────── B2 ─────────────────────────
"reported": ([
  ("She said she lives in Kyiv.", "⚠ Если это правда и сейчас, время можно не сдвигать: She said she lives in Kyiv (= lived — тоже верно).", "⚠ Якщо це правда й зараз, час можна не зсувати: She said she lives in Kyiv (= lived — теж правильно)."),
  ("told me to · asked me not to", "Просьбы и приказы: tell / ask + человек + (not) to: He told me to wait. She asked us not to be late.", "Прохання й накази: tell / ask + людина + (not) to: He told me to wait. She asked us not to be late."),
  ("suggest · offer · refuse · deny", "Глаголы-пересказы: suggested taking, offered to help, refused to pay, advised me to …, denied stealing.", "Дієслова-переказу: suggested taking, offered to help, refused to pay, advised me to …, denied stealing."),
  ("must → had to · might stays", "must → had to (или must); might, could, should, would — не меняются.", "must → had to (або must); might, could, should, would — не змінюються."),
  ("here → there · ago → before", "Слова места и времени: here → there, this → that, today → that day, ago → before.", "Слова місця й часу: here → there, this → that, today → that day, ago → before.")], """
g|“We are hungry.” → They said they ___ hungry.|were|be|0
g|“I can't swim.” → He said he ___ swim.|couldn't/could not|can (not)|1
g|“I'll do it tomorrow.” → She said she would do it the ___ day.|next/following|—|2
g|“Are you OK?” → He asked ___ I was OK.|if/whether|—|3
g|She ___ me a secret.|told|tell|4
o|She asked me|what time it was.|3
g|“I live in Kyiv.” → She said she ___ in Kyiv.|lives/lived|live|+0
g|“The Earth is round.” → He said the Earth ___ round.|is/was|be|+0
m|She said she likes jazz.|She said she liked jazz.|12|+0
m|He told me water boils at 100 degrees.|He told me water boiled at 100 degrees.|12|+0
g|“Wait here!” → He told me ___ here.|to wait|wait|+1
g|“Don't be late!” → She told us ___ late.|not to be|be (not)|+1
g|“Please help me.” → He asked me ___ him.|to help|help|+1
e|She told me don't worry.|don't|not to|+1
e|He asked me close the door.|close|to close|+1
o|The doctor told me|to stay in bed.|+1
g|She suggested ___ a taxi.|taking|take|+2
g|He refused ___ the bill.|to pay|pay|+2
g|My friend advised me ___ the job.|to take|take|+2
g|He denied ___ the money.|stealing|steal|+2
e|He offered helping me.|helping|to help|+2
o|They|offered to drive us home.|+2
g|“You must leave.” → He said I ___ leave.|had to/must|must|+3
g|“I might come.” → She said she ___ come.|might|might|+3
g|“You should rest.” → The doctor said I ___ rest.|should|should|+3
e|He said he mights be late.|mights|might|+3
e|She said she musted go.|musted|had to|+3
g|“I was here yesterday.” → He said he had been ___ the day before.|there|—|+4
g|“I met her two years ago.” → He said he had met her two years ___.|before/earlier|—|+4
g|“I like this house.” → She said she liked ___ house.|that|—|+4
g|“I'm busy today.” → She said she was busy ___ day.|that|—|+4
e|He said he had arrived two days ago.|ago|before|+4
e|She said she would come here the next day.|here|there|+4
g|“We are leaving now.” → They said they were leaving ___.|then|—|2
g|“I'll call you tomorrow.” → He said he would call me the ___ day.|next/following|—|2
g|“I love this city.” → She said she ___ that city.|loved|love|0
e|He told me that he would come and said me his address.|said|told|4"""),

"cond3": ([
  ("Had I known, …", "Без if — had на первом месте: Had I known, I would have come.", "Без if — had на першому місці: Had I known, I would have come."),
  ("no would after if", "⚠ would не в if-части: If I had known (не «If I would have known»), I would have told you.", "⚠ would не в if-частині: If I had known (не «If I would have known»), I would have told you."),
  ("If only I had …", "Сожаление о прошлом: If only I had listened! I wish I hadn't said that.", "Жаль за минулим: If only I had listened! I wish I hadn't said that.")], """
g|If you had asked, I ___ you.|would have told/'d have told|tell|1
g|He ___ won if he had trained more.|might have/could have/would have|—|2
e|If you had come, you would of seen her.|of|have|3
g|If we had known, we'd ___ earlier.|have come|come|3
o|If I had known,|I would have helped.|0
g|___ I known, I would have called you.|Had|have|+0
g|Had she ___ earlier, she would have caught the bus.|left|leave|+0
g|___ we taken a taxi, we wouldn't have been late.|Had|have|+0
o|Had I seen him,|I would have said hello.|+0
e|Have I known, I would have come.|Have|Had|+0
e|Had I knew, I'd have helped.|knew|known|+0
g|If you ___ me, I wouldn't have worried.|had called/'d called|call|+1
g|If it ___ so cold, we would have gone out.|hadn't been/had not been|be (not)|+1
m|If I had known, I would have told you.|If I would have known, I would have told you.|1|+1
m|If she had asked, I'd have helped.|If she would have asked, I'd have helped.|1|+1
g|If only I ___ to you!|had listened/'d listened|listen|+2
g|I wish I ___ that.|hadn't said/had not said|say (not)|+2
g|If only we ___ more time last week!|had had/'d had|have|+2
e|If only I studied harder last year!|studied|had studied|+2
o|If only|I had known the truth.|+2
d|I failed the exam.|If only you had studied more!;If only you studied more yesterday!;If only you would study more yesterday!|0|+2
g|She ___ have helped if you had asked.|could/might/would|—|2
e|I would of called you if I had known.|of|have|3"""),

"ppc": ([
  ("You've been crying.", "Видимый результат недавнего действия: You've been crying (глаза красные). Why are you wet? — I've been running.", "Видимий результат недавньої дії: You've been crying (очі червоні). Why are you wet? — I've been running."),
  ("know · have — no -ing", "⚠ Глаголы состояния — только Present Perfect Simple: I've known her for years (не «been knowing»); I've had this car for 5 years.", "⚠ Дієслова стану — лише Present Perfect Simple: I've known her for years (не «been knowing»); I've had this car for 5 years."),
  ("had been waiting", "Past Perfect Continuous: had been + -ing — длилось до момента в прошлом: I had been waiting for an hour when he came.", "Past Perfect Continuous: had been + -ing — тривало до моменту в минулому: I had been waiting for an hour when he came.")], """
g|She ___ all morning.|has been cooking/'s been cooking|cook|0
g|I've been waiting ___ ten o'clock.|since|—|1
g|How long have you ___ waiting?|been|be|2
g|I've ___ this book for a week, but I haven't finished.|been reading|read|3
m|I've read three books this month.|I've been reading three books this month.|1|3
g|Your eyes are red. Have you ___?|been crying|cry|+0
g|Why are you so tired? — I ___ all day.|have been working/'ve been working|work|+0
g|The ground is wet. It ___.|has been raining/'s been raining|rain|+0
e|You're dirty! What have you been do?|do|doing|+0
o|She|has been painting the kitchen.|+0
d|Why are you out of breath?|I've been running.;I've run since an hour.;I'm running since an hour.|0|+0
g|I ___ her for years.|have known/'ve known|know|+1
g|How long have you ___ this car?|had|have|+1
g|He ___ that song since he was a kid.|has loved/'s loved|love|+1
m|I've known him since 2010.|I've been knowing him since 2010.|1|+1
m|She's had a cold for a week.|She's been having a cold for a week.|1|+1
g|I ___ for an hour when the bus finally came.|had been waiting/'d been waiting|wait|+2
g|She was tired because she ___ all night.|had been studying/'d been studying|study|+2
g|They had been ___ for years before they married.|dating|date|+2
g|How long ___ you been waiting before the doctor called you?|had|—|+2
e|He had being working there for ten years.|being|been|+2
o|We|had been driving for hours.|+2
g|How long ___ she been working here?|has|—|2"""),

"deduction": ([
  ("can't have · might have", "О прошлом: can't have done (точно нет), might / could have done (возможно): He can't have seen us.", "Про минуле: can't have done (точно ні), might / could have done (можливо): He can't have seen us."),
  ("can't, not mustn't", "⚠ mustn't — запрет, а не вывод; «не может быть» — can't: That can't be true!", "⚠ mustn't — заборона, а не висновок; «не може бути» — can't: That can't be true!"),
  ("be bound to · be likely to", "be bound to — наверняка; be likely to — вероятно: He's bound to be late. It's likely to rain.", "be bound to — напевно; be likely to — імовірно: He's bound to be late. It's likely to rain."),
  ("should be ready", "should — ожидание, «по идее должно»: It should be ready by now. He should be home soon.", "should — очікування, «за ідеєю має»: It should be ready by now. He should be home soon.")], """
g|Someone's at the door. It ___ be the postman.|must/might/could/may|—|0
g|She ___ be hungry — she's just eaten.|can't|—|1
g|Take a coat. It ___ get cold.|might/may/could|—|2
g|The street is wet. It must have ___.|rained|rain|3
g|He can't ___ seen us. It was dark.|have|have|+0
g|She might have ___ the bus.|missed|miss|+0
g|They ___ have forgotten. I'm not sure.|might/may/could|—|+0
e|He can't have went home yet.|went|gone|+0
e|She might has called.|has|have|+0
o|You|might have left it at home.|+0
m|He can't be at work — it's Sunday.|He mustn't be at work — it's Sunday.|1|+1
m|That can't be true!|That mustn't be true!|1|+1
e|She mustn't be French — her accent is Spanish.|mustn't|can't|+1
g|It ___ be him. He's in Spain.|can't|—|+1
g|He's bound ___ be late. He always is.|to|—|+2
g|It's likely ___ rain tomorrow.|to|—|+2
g|Prices are ___ to rise.|likely/bound|—|+2
e|She is bound being angry.|being|to be|+2
e|It's likely raining tomorrow.|raining|to rain|+2
o|They|are likely to win.|+2
g|The cake ___ be ready by now. It's been in the oven for an hour.|should|—|+3
g|He left an hour ago, so he ___ be home soon.|should|—|+3
g|The parcel should ___ tomorrow.|arrive|arrive|+3
e|The bus should to arrive soon.|to|—|+3
o|It|should be easy.|+3
d|Is the shop open?|It should be — it's only 6.;It mustn't be.;It shouldn't to be.|0|+3
g|He ___ be serious! That's crazy.|can't|—|1
g|I don't know where she is. She ___ be in the garden.|might/may/could|—|2"""),

"wish": ([
  ("I wish I could …", "⚠ О себе — wish I could (не «would»): I wish I could swim.", "⚠ Про себе — wish I could (не «would»): I wish I could swim."),
  ("I'd rather you …", "I'd rather + другой человек + Past — хочу, чтобы он …: I'd rather you didn't smoke.", "I'd rather + інша людина + Past — хочу, щоб він …: I'd rather you didn't smoke."),
  ("It's time we …", "It's (high) time + Past — давно пора: It's time we went home.", "It's (high) time + Past — давно час: It's time we went home."),
  ("hope ↔ wish", "hope — о реальном (I hope you pass); wish — о нереальном (I wish I were taller).", "hope — про реальне (I hope you pass); wish — про нереальне (I wish I were taller).")], """
g|I wish I ___ a car.|had|have|0
g|I wish we ___ that.|hadn't done/had not done|do (not)|1
g|I wish he ___ call me more often.|would|—|2
g|If only it ___ warmer!|were/was|be|3
g|I wish I ___ speak French.|could|can|+0
g|I wish I ___ come to your party, but I'm busy.|could|can|+0
e|I wish I would play the guitar.|would|could|+0
e|I wish I can fly.|can|could|+0
m|I wish I could help you.|I wish I would help you.|1|+0
o|I wish|I could stay longer.|+0
g|I'd rather you ___ here.|didn't smoke/did not smoke|smoke (not)|+1
g|I'd rather you ___ tomorrow.|came|come|+1
g|She'd rather we ___ the truth.|told|tell|+1
e|I'd rather you don't call so late.|don't|didn't|+1
e|I'd rather you stay.|stay|stayed|+1
o|I'd rather|you didn't tell anyone.|+1
g|It's time we ___ home.|went|go|+2
g|It's high time you ___ a job.|got|get|+2
g|It's time the children ___ to bed.|went|go|+2
e|It's time we leave.|leave|left|+2
e|It's high time you start working.|start|started|+2
o|It's time|we had a break.|+2
g|I ___ you pass the exam!|hope|—|+3
g|I ___ I were younger.|wish|—|+3
g|We ___ the weather will be good tomorrow.|hope|—|+3
e|I wish you get well soon.|wish|hope|+3
e|I hope I were rich.|hope|wish|+3
d|Good luck in your exam!|Thanks, I hope I pass!;Thanks, I wish I pass!;Thanks, I wish I'll pass!|0|+3
g|If only I ___ more time!|had|have|3"""),

"causative": ([
  ("have him fix · get him to fix", "have + человек + глагол ↔ get + человек + to + глагол: I had the mechanic check it = I got him to check it.", "have + людина + дієслово ↔ get + людина + to + дієслово: I had the mechanic check it = I got him to check it."),
  ("had my phone stolen", "⚠ Неприятность, а не услуга: I had my phone stolen — у меня украли телефон.", "⚠ Неприємність, а не послуга: I had my phone stolen — у мене вкрали телефон."),
  ("going to have it fixed", "Во всех временах: I'm going to have it fixed, I've just had it cleaned, I'll have it done.", "У всіх часах: I'm going to have it fixed, I've just had it cleaned, I'll have it done."),
  ("make · let · help", "make / let + человек + глагол без to; help — с to или без: They made me wait. Help me (to) carry this.", "make / let + людина + дієслово без to; help — з to чи без: They made me wait. Help me (to) carry this.")], """
g|I have my car ___ every year.|serviced|service|0
g|We're ___ our house painted next week.|having/getting|have|1
g|You should get that tooth ___.|checked|check|2
g|She had her hair ___ short.|cut|cut|3
g|I had the plumber ___ the pipe.|fix|fix|+0
g|I got my brother ___ me move.|to help|help|+0
g|She had her assistant ___ the tickets.|book|book|+0
e|I got him fix my bike.|fix|to fix|+0
e|I had the mechanic to check the car.|to|—|+0
o|We|got the kids to clean their rooms.|+0
g|He had his wallet ___ on the bus.|stolen|steal|+1
g|They had their flight ___.|cancelled/canceled|cancel|+1
g|She ___ her bag stolen yesterday.|had|have|+1
e|He had his passport steal.|steal|stolen|+1
m|I had my bike stolen.|I had stolen my bike.|1|+1
d|What happened to your car?|I had it damaged in a crash.;I damaged had it.;I had damage it.|0|+1
g|I'm going to have my eyes ___.|tested|test|+2
g|We've just had the kitchen ___.|painted|paint|+2
g|I need to have this dress ___.|cleaned|clean|+2
e|I will have my car wash tomorrow.|wash|washed|+2
o|We|have just had the windows replaced.|+2
o|I'm going to|have my hair cut tomorrow.|+2
g|They made me ___ for an hour.|wait|wait|+3
g|Can you help me ___ this box?|carry/to carry|carry|+3
g|My boss let me ___ home early.|go|go|+3
e|My mum made me to tidy my room.|to|—|+3
e|She let me to use her car.|to|—|+3
o|Don't|make me laugh!|+3
g|I've just had my hair ___.|cut|cut|3"""),

# ───────────────────────── C1 ─────────────────────────
"inversion": ([
  ("Little did I know …", "Rarely / Seldom / Little + вспомогательный + подлежащее: Rarely do we eat out. Little did I know …", "Rarely / Seldom / Little + допоміжне + підмет: Rarely do we eat out. Little did I know …"),
  ("Under no circumstances should you …", "Under no circumstances / On no account / In no way + инверсия: On no account should you tell her.", "Under no circumstances / On no account / In no way + інверсія: On no account should you tell her."),
  ("So tired was he that …", "So + прилагательное + be + подлежащее + that …: So loud was the music that I couldn't sleep.", "So + прикметник + be + підмет + that …: So loud was the music that I couldn't sleep."),
  ("Should you · Were I · Had I", "Условия без if: Should you need help, … Were I you, … Had I known, …", "Умови без if: Should you need help, … Were I you, … Had I known, …"),
  ("He not only sings …", "⚠ Инверсия только когда not only стоит в начале: Not only does he sing … ↔ He not only sings but also dances (без инверсии).", "⚠ Інверсія лише коли not only стоїть на початку: Not only does he sing … ↔ He not only sings but also dances (без інверсії).")], """
g|Never ___ I eaten such good food.|have|—|0
g|Not only ___ he late, but he also forgot the tickets.|was|—|1
g|Hardly ___ I closed my eyes when the alarm rang.|had|—|2
g|Only then ___ I understand.|did|—|3
o|Hardly|had we arrived when it started to rain.|2
g|Little ___ I know what was coming.|did|—|+0
g|Seldom ___ we see such talent.|do|—|+0
g|Rarely ___ she been so happy.|has|—|+0
e|Seldom does he goes out.|goes|go|+0
o|Little|did they know about the plan.|+0
o|Rarely|do we eat out.|+0
g|Under no circumstances ___ you open this door.|should|—|+1
g|On no account ___ you tell her.|must/should|—|+1
g|In no way ___ I responsible for this.|am|—|+1
m|On no account should you go there.|On no account you should go there.|1|+1
m|Under no circumstances will we accept late work.|Under no circumstances we will accept late work.|1|+1
o|Under no circumstances|should you sign this.|+1
g|So tired ___ he that he fell asleep.|was|—|+2
g|So beautiful ___ the view that we stopped.|was|—|+2
g|So much ___ she eat that she felt ill.|did|—|+2
m|So loud was the music that I couldn't sleep.|So loud the music was that I couldn't sleep.|1|+2
o|So difficult was the test|that nobody passed.|+2
g|___ you need help, call me.|Should|—|+3
g|___ I you, I would accept.|Were|be|+3
g|___ I known, I'd have come.|Had|have|+3
e|Should you needed anything, ask.|needed|need|+3
e|Were I to knew, I'd tell you.|knew|know|+3
m|Had we known, we would have helped.|If had we known, we would have helped.|1|+3
g|He not only ___ the house but also painted it.|cleaned|clean|+4
m|He not only sings but also dances.|He not only does sing but also dances.|1|+4
m|Not only does he sing, but he also dances.|Not only he sings, but he also dances.|1|+4
m|She not only cooked dinner but also washed up.|Not only did she cook dinner, but she also washed up.|12|+4
g|Only when I got home ___ I notice the mistake.|did|—|3"""),

"mixed": ([
  ("now ↔ yesterday", "⚠ Слова времени подсказывают тип: now → would + глагол; yesterday, last year → would have + V3.", "⚠ Слова часу підказують тип: now → would + дієслово; yesterday, last year → would have + V3."),
  ("could be · might have been", "С модальными: If I'd studied medicine, I could be a doctor now. If he were careful, he might have avoided it.", "З модальними: If I'd studied medicine, I could be a doctor now. If he were careful, he might have avoided it."),
  ("I wish I had …, then …", "wish + смешанное время: I wish I had studied harder — then I would have a better job now.", "wish + змішаний час: I wish I had studied harder — then I would have a better job now.")], """
g|If I hadn't eaten so much, I ___ OK now.|would feel/'d feel|feel|0
m|If I had won the lottery, I would be rich now.|If I had won the lottery, I would have been rich now.|1|0
g|If she weren't so shy, she ___ to the party yesterday.|would have gone/'d have gone|go|1
d|If I had gone to bed earlier, …|I wouldn't be tired now.;I wouldn't be tired yesterday.;I won't be tired now.|0|+0
d|If I were rich, …|I would have bought that house last year.;I would have bought that house now.;I will buy that house last year.|0|+0
m|If I'd taken the job, I'd be in London now.|If I'd taken the job, I'd be in London last year.|1|+0
g|If we had left earlier, we ___ here now.|would be/'d be|be|+0
g|If I'd studied medicine, I ___ a doctor now.|could be|be|+1
g|If she were more careful, she ___ have avoided the accident.|might/could/would|—|+1
g|If he hadn't lost his job, he ___ be on holiday now.|could/might/would|—|+1
e|If I had practised more, I could played better now.|played|play|+1
o|If you had listened,|you might understand it now.|+1
g|I wish I ___ harder at school. Then I would have a better job now.|had studied/'d studied|study|+2
g|I wish I ___ more patient. Then I wouldn't have shouted yesterday.|were/was|be|+2
g|If only I ___ that car. I'd have money now.|hadn't bought/had not bought|buy (not)|+2
e|I wish I studied more last year, then I'd have a job now.|studied|had studied|+2
o|I wish I had learned to drive,|then I could drive you now.|+2"""),
}


# ───────── типы 02.12 (вторая волна): s — корзины, q — пары, t — перестрой, u — перевод с родного, l — текст с пропусками ─────────
TYPES2_EN = {
"tobe": ([], """
u|{Мне 30 лет.||Мені 30 років.}|I'm 30.;I am 30.;I'm 30 years old.;I am 30 years old.|6
u|{Откуда ты?||Звідки ти?}|Where are you from?|7
q|I=am;he=is;they=are|0
l|Hi! I ___ Olha. This ___ my husband Taras. We ___ from Lviv. ___ you from Ukraine too?|am;is;are;Are|2"""),
"presentsimple": ([], """
s|-s;-es;-ies|play:0;watch:1;study:2;go:1;work:0;try:2;buy:0;fix:1|1
u|{Поезд уходит в шесть.||Потяг відходить о шостій.}|The train leaves at six.;The train leaves at 6.|5
l|My sister ___ (live) in Kyiv. She ___ (work) in a bank and ___ (study) English. She ___ (have) two cats.|lives;works;studies;has|1"""),
"do": ([], """
t|She speaks French.|{Задай вопрос||Постав питання}|Does she speak French?|1
t|They live here.|{Сделай отрицание||Зроби заперечення}|They don't live here.;They do not live here.|2
t|Tom lives here.|{Спроси «кто?»||Запитай «хто?»}|Who lives here?|5
u|{Кем ты работаешь?||Ким ти працюєш?}|What do you do?;What's your job?;What is your job?|6"""),
"articles": ([], """
s|a;an;—|hour:1;university:0;apple:1;home (at …):2;European city:0;honest man:1;breakfast (for …):2|4
u|{Она врач.||Вона лікарка.}|She's a doctor.;She is a doctor.|9
u|{Я дома.||Я вдома.}|I'm at home.;I am at home.|6"""),
"plurals": ([], """
q|knife=knives;sheep=sheep;child=children;tomato=tomatoes;photo=photos;foot=feet|4
s|{исчисляемое||злічуване};{неисчисляемое||незлічуване}|advice:1;chair:0;information:1;news:1;apple:0;furniture:1;suggestion:0|8
u|{Он дал мне хороший совет.||Він дав мені гарну пораду.}|He gave me good advice.;He gave me some good advice.;He gave me a good piece of advice.|8"""),
"can": ([], """
t|I swim well.|{Добавь can||Додай can}|I can swim well.|0
t|I can come.|{Поставь в будущее: tomorrow||Постав у майбутнє: tomorrow}|I will be able to come tomorrow.;I'll be able to come tomorrow.|5
u|{Не могли бы вы открыть окно?||Чи не могли б ви відчинити вікно?}|Could you open the window?;Could you open the window, please?;Could you please open the window?|6"""),
"thereis": ([], """
u|{В комнате есть телевизор.||У кімнаті є телевізор.}|There is a TV in the room.;There's a TV in the room.|7
u|{Сколько человек в твоей семье?||Скільки людей у твоїй родині?}|How many people are there in your family?|6
l|In my flat there ___ a big kitchen. There ___ two bedrooms. There ___ a balcony, but there ___ any garden.|is;are;is;isn't/is not|0"""),
"possess": ([], """
t|the house — the roof|of|the roof of the house|4
u|{Это мой друг (один из моих друзей).||Це мій друг (один із моїх друзів).}|He's a friend of mine.;He is a friend of mine.;This is a friend of mine.|5
q|I=my;you=your;he=his;she=her;we=our;they=their|0"""),
"continuous": ([], """
t|I read a book.|{Сейчас: now||Зараз: now}|I'm reading a book now.;I am reading a book now.;I'm reading a book.;I am reading a book.|0
u|{Посмотри! Идёт дождь.||Подивись! Іде дощ.}|Look! It's raining.;Look! It is raining.|1
s|{бывает с -ing||буває з -ing};{обычно без -ing||зазвичай без -ing}|run:0;know:1;cook:0;like:1;want:1;swim:0|3"""),
"time": ([], """
s|at;on;in|… 6 pm:0;… Monday:1;… May:2;… night:0;… my birthday:1;… 2020:2;… the morning:2|0
u|{Я вернусь через два дня.||Я повернуся через два дні.}|I'll be back in two days.;I will be back in two days.|6
u|{Я видел его на прошлой неделе.||Я бачив його минулого тижня.}|I saw him last week.|3"""),
"pronouns": ([], """
q|I=me;he=him;she=her;we=us;they=them|0
q|my=mine;your=yours;her=hers;our=ours;their=theirs|1
u|{Это между нами.||Це між нами.}|It's between you and me.;This is between you and me.;It is between you and me.|3"""),
"past": ([], """
s|-ed;{удвоение + -ed||подвоєння + -ed};-ied|play:0;stop:1;study:2;visit:0;plan:1;try:2;open:0|4
u|{Я встретил его два года назад.||Я зустрів його два роки тому.}|I met him two years ago.|5
t|She called you.|{Спроси «кто?»||Запитай «хто?»}|Who called you?|6"""),
"compare": ([], """
q|good=better;bad=worse;far=further;little=less;many=more|2
u|{Чем скорее, тем лучше.||Чим швидше, тим краще.}|The sooner, the better.|8
u|{Эта машина намного больше моей.||Ця машина набагато більша за мою.}|This car is much bigger than mine.;This car is a lot bigger than mine.;This car is far bigger than mine.|9"""),
"pastirr": ([], """
q|buy=bought;think=thought;sing=sang;cut=cut;read=read;catch=caught|0
s|-ought / -aught;i → a;{не меняется||не змінюється}|buy:0;sing:1;cut:2;teach:0;drink:1;put:2;bring:0;swim:1|4
l|Yesterday I ___ (go) to town. I ___ (buy) a new jacket and ___ (meet) an old friend. We ___ (drink) coffee together.|went;bought;met;drank|0"""),
"future": ([], """
s|will;going to;Present Simple|{решаю прямо сейчас||вирішую просто зараз}:0;{решил заранее||вирішив заздалегідь}:1;{расписание||розклад}:2;{видно по признакам||видно з ознак}:1;{обещание||обіцянка}:0|0
u|{Я позвоню тебе, когда приду домой.||Я подзвоню тобі, коли прийду додому.}|I'll call you when I get home.;I will call you when I get home.|6
u|{Мне открыть окно?||Мені відчинити вікно?}|Shall I open the window?|8"""),
"quant": ([], """
s|many;much|people:0;money:1;time:1;friends:0;water:1;books:0|0
u|{У меня здесь мало друзей.||У мене тут мало друзів.}|I have few friends here.;I don't have many friends here.;I do not have many friends here.|5
u|{Ни один из них не пришёл.||Жоден із них не прийшов.}|None of them came.|7"""),
"freq": ([], """
t|I drink coffee.|{Добавь never||Додай never}|I never drink coffee.|3
t|I have been to Spain.|{Добавь never||Додай never}|I have never been to Spain.;I've never been to Spain.|4
u|{Я хожу в спортзал два раза в неделю.||Я ходжу в спортзал двічі на тиждень.}|I go to the gym twice a week.|7"""),
"place": ([], """
s|in;on;at|… the car:0;… the bus:1;… the airport:2;… the picture:0;… page 5:1;… the top of the page:2|4
u|{Мы приехали в Лондон в шесть.||Ми приїхали до Лондона о шостій.}|We arrived in London at six.;We arrived in London at 6.|8
u|{Я в автобусе.||Я в автобусі.}|I'm on the bus.;I am on the bus.|4"""),
"presperf": ([], """
q|see=seen;write=written;take=taken;go=gone;break=broken;be=been|5
t|I lose my keys.|{Новость: Present Perfect||Новина: Present Perfect}|I've lost my keys.;I have lost my keys.|8
u|{Ты когда-нибудь был в Лондоне?||Ти колись був у Лондоні?}|Have you ever been to London?|1"""),
"pp_past": ([], """
u|{Я живу здесь пять лет.||Я живу тут п'ять років.}|I have lived here for five years.;I've lived here for five years.;I have been living here for five years.;I've been living here for five years.|4
u|{Я знаю её с детства.||Я знаю її з дитинства.}|I have known her since childhood.;I've known her since childhood.;I've known her since I was a child.;I have known her since I was a child.|4
s|Past Simple;Present Perfect|yesterday:0;ever:1;last year:0;this week:1;in 2010:0;since Monday:1|0"""),
"pastcont": ([], """
t|I sleep. You call.|{Соедини через when, прошлое||З'єднай через when, минуле}|I was sleeping when you called.;When you called, I was sleeping.|1
t|I cook. He sets the table.|{Соедини через while, прошлое||З'єднай через while, минуле}|I was cooking while he was setting the table.;While I was cooking, he was setting the table.|3
u|{Я хотел спросить, не могли бы вы мне помочь.||Я хотів запитати, чи не могли б ви мені допомогти.}|I was wondering if you could help me.|6"""),
"obligation": ([], """
q|mustn't={нельзя||не можна};don't have to={не обязательно||не обов'язково};should={стоит, совет||варто, порада};had to={пришлось||довелося};needn't={не нужно||не треба}|6
u|{Вчера мне пришлось работать допоздна.||Учора мені довелося працювати допізна.}|Yesterday I had to work late.;I had to work late yesterday.|5
u|{Тебе лучше пойти домой.||Тобі краще піти додому.}|You'd better go home.;You had better go home.|8"""),
"cond1": ([], """
t|It rains. We stay at home.|{1-е условное: If …||1-ше умовне: If …}|If it rains, we will stay at home.;If it rains, we'll stay at home.;We will stay at home if it rains.;We'll stay at home if it rains.|1
t|You don't hurry. You'll be late.|unless|Unless you hurry, you'll be late.;Unless you hurry, you will be late.;You'll be late unless you hurry.;You will be late unless you hurry.|2
u|{Возьми зонт на случай, если пойдёт дождь.||Візьми парасольку на випадок, якщо піде дощ.}|Take an umbrella in case it rains.|7"""),
"cond2": ([], """
t|I don't have money. I don't buy a car.|{2-е условное: If …||2-ге умовне: If …}|If I had money, I would buy a car.;If I had money, I'd buy a car.;If I had the money, I would buy a car.;If I had the money, I'd buy a car.|0
u|{На твоём месте я бы извинился.||На твоєму місці я б вибачився.}|If I were you, I would apologise.;If I were you, I'd apologise.;If I were you, I would apologize.;If I were you, I'd apologize.|2
s|{1-е: реально||1-ше: реально};{2-е: нереально||2-ге: нереально}|If it rains tomorrow, …:0;If I won a million, …:1;If I were a bird, …:1;If you hurry, …:0;If I had wings, …:1|7"""),
"passive": ([], """
t|They are building a new school.|{Перестрой в пассив||Перебудуй у пасив}|A new school is being built.|5
t|Someone stole my bike.|{Перестрой в пассив||Перебудуй у пасив}|My bike was stolen.|1
t|People say that he is rich.|He is said …|He is said to be rich.|8
u|{Мне дали книгу.||Мені дали книжку.}|I was given a book.;They gave me a book.|6"""),
"relative": ([], """
t|This is the man. He called you.|who|This is the man who called you.;This is the man that called you.|0
t|This is the town. I grew up here.|where|This is the town where I grew up.|3
t|He was late. It annoyed me.|which|He was late, which annoyed me.|9
u|{То, что мне нужно, — это отпуск.||Те, що мені потрібно, — це відпустка.}|What I need is a holiday.;What I need is a vacation.|10"""),
"gerund": ([], """
s|-ing;to|enjoy:0;want:1;mind:0;decide:1;finish:0;hope:1;avoid:0;plan:1|0
u|{С нетерпением жду встречи с тобой.||З нетерпінням чекаю зустрічі з тобою.}|I'm looking forward to seeing you.;I am looking forward to seeing you.;I look forward to seeing you.|6
u|{Я бросил курить.||Я кинув палити.}|I stopped smoking.;I quit smoking.;I've stopped smoking.;I have stopped smoking.;I gave up smoking.|4"""),
"used_to": ([], """
u|{Раньше я жил в Одессе.||Раніше я жив в Одесі.}|I used to live in Odesa.|0
u|{Я привык рано вставать.||Я звик рано вставати.}|I'm used to getting up early.;I am used to getting up early.|2
u|{Обычно я хожу на работу пешком.||Зазвичай я ходжу на роботу пішки.}|I usually walk to work.|5"""),
"phrasal": ([], """
q|look after={присматривать||доглядати};give up={сдаваться||здаватися};find out={узнать||дізнатися};run out of={закончиться о запасах||закінчитися про запаси};pick up={забрать, подобрать||забрати, підібрати}|0
t|Turn off the TV.|{Замени the TV на it||Заміни the TV на it}|Turn it off.|2"""),
"tags": ([], """
q|It's cold,=isn't it?;You don't smoke,=do you?;She lives here,=doesn't she?;I'm right,=aren't I?;Let's go,=shall we?|0
q|Close the door,=will you?;Nobody came,=did they?;There's a lift,=isn't there?;You never call,=do you?|4"""),
"reported": ([], """
t|"I'm tired," she said.|{Косвенная речь||Непряма мова}|She said she was tired.;She said that she was tired.|0
t|"Wait here!" he said to me.|{Косвенная речь через told||Непряма мова через told}|He told me to wait there.;He told me to wait here.|6
t|"Where do you live?" she asked me.|{Косвенная речь||Непряма мова}|She asked me where I lived.|3"""),
"cond3": ([], """
t|I didn't know. I didn't come.|{3-е условное: If …||3-тє умовне: If …}|If I had known, I would have come.;If I'd known, I'd have come.;If I had known, I'd have come.;If I'd known, I would have come.|0
t|If I had known, I would have come.|{Без if||Без if}|Had I known, I would have come.;Had I known, I'd have come.|4"""),
"ppc": ([], """
u|{Я жду тебя уже час.||Я чекаю на тебе вже годину.}|I've been waiting for you for an hour.;I have been waiting for you for an hour.|0
u|{Как долго ты здесь работаешь?||Як довго ти тут працюєш?}|How long have you been working here?;How long have you worked here?|2"""),
"deduction": ([], """
q|must be={точно, наверняка||точно, напевно};can't be={точно нет||точно ні};might be={может быть||може бути};must have been={наверняка было||напевно було}|0
u|{Этого не может быть!||Цього не може бути!}|That can't be true!;It can't be true!;That can't be!|5"""),
"wish": ([], """
t|I don't have a car.|I wish …|I wish I had a car.|0
t|I didn't go to the party.|I wish …|I wish I had gone to the party.;I wish I'd gone to the party.|1
u|{Жаль, что я не умею плавать.||Шкода, що я не вмію плавати.}|I wish I could swim.|4"""),
"causative": ([], """
t|A hairdresser cut my hair.|have + V3|I had my hair cut.|0
u|{У меня украли телефон.||У мене вкрали телефон.}|I had my phone stolen.;My phone was stolen.;Someone stole my phone.|5"""),
"inversion": ([], """
t|I have never seen such a view.|Never …|Never have I seen such a view.|0
t|If you need help, call me.|Should …|Should you need help, call me.|7
t|You should not open this door under any circumstances.|Under no circumstances …|Under no circumstances should you open this door.|5"""),
"mixed": ([], """
t|I didn't take the job. I'm not rich now.|{Смешанное условное: If …||Змішане умовне: If …}|If I had taken the job, I would be rich now.;If I'd taken the job, I'd be rich now.;If I had taken the job, I'd be rich now.|0
t|I'm not careful. I had an accident yesterday.|{Смешанное условное: If …||Змішане умовне: If …}|If I were careful, I wouldn't have had an accident yesterday.;If I were more careful, I wouldn't have had an accident yesterday.;If I were careful, I would not have had an accident yesterday.;If I was careful, I wouldn't have had an accident yesterday.|1"""),
}


# ───────── таблицы p (02.12): p|заголовок|строка=ответ (варианты через /);…|грань ─────────
TYPES3_EN = {
"tobe": ([], "p|to be · Present|I=am;you=are;he / she / it=is;we=are;they=are|0"),
"presentsimple": ([], "p|he / she / it|work=works;watch=watches;study=studies;play=plays;go=goes;have=has|1"),
"pronouns": ([], "p|Object pronouns|I=me;he=him;she=her;we=us;they=them|0\np|Possessive pronouns|my=mine;your=yours;her=hers;our=ours;their=theirs|1\np|Reflexive pronouns|I=myself;he=himself;she=herself;we=ourselves;they=themselves|4"),
"possess": ([], "p|Possessive adjectives|I=my;you=your;he=his;she=her;it=its;we=our;they=their|0"),
"plurals": ([], "p|Irregular plurals|child=children;man=men;woman=women;foot=feet;tooth=teeth;mouse=mice|3"),
"continuous": ([], "p|-ing form|make=making;run=running;lie=lying;swim=swimming;write=writing;play=playing|2"),
"past": ([], "p|Past Simple: -ed|play=played;stop=stopped;study=studied;live=lived;plan=planned;visit=visited|1"),
"pastirr": ([], "p|Past Simple|go=went;see=saw;buy=bought;take=took;eat=ate;write=wrote;think=thought|0"),
"presperf": ([], "p|Past Participle (V3)|go=gone;see=seen;write=written;take=taken;eat=eaten;break=broken;be=been|5"),
"compare": ([], "p|Comparative · Superlative|good · comp.=better;good · sup.=the best;bad · comp.=worse;bad · sup.=the worst;far · comp.=further/farther;little · comp.=less|2"),
"pastcont": ([], "p|was / were|I=was;you=were;he / she / it=was;we=were;they=were|0"),
"can": ([], "p|can in other tenses|Past=could;Future=will be able to;Present Perfect=have been able to|5"),
"passive": ([], "p|Passive: write|Present Simple=is written;Past Simple=was written;Present Perfect=has been written;Future=will be written;Present Continuous=is being written|0"),
"reported": ([], "p|Reported speech: backshift|am / is=was;will=would;can=could;have done=had done;must=had to|0"),
"tags": ([], "p|Question tags|It's cold, …=isn't it?;She can swim, …=can't she?;They went home, …=didn't they?;You aren't busy, …=are you?;I'm late, …=aren't I?|0"),
}


# Шкала времени (w) и цепочки (f) — 02.12, вечер
TYPES4_EN = {
"ppc": ([], """w|When I arrived, she had been waiting for an hour.|she starts waiting;I arrive|6"""),
"pastcont": ([], """w|I was cooking when the phone rang.|I start cooking;the phone rings|1
w|When the phone rang, I answered it.|the phone rings;I answer it|1
w|When she came in, we were having dinner.|we start dinner;she comes in|1
f|I cook dinner.|Past Continuous=I was cooking dinner.;{Добавь: when the phone rang||Додай: when the phone rang}=I was cooking dinner when the phone rang. / When the phone rang, I was cooking dinner.|1"""),
"used_to": ([], """w|I used to live in Kyiv, but now I live in Berlin.|I live in Kyiv;I live in Berlin|0
f|I play tennis every week.|{Привычка в прошлом: used to||Звичка в минулому: used to}=I used to play tennis every week.;{Отрицание||Заперечення}=I didn't use to play tennis every week.;{Вопрос: Did you …?||Питання: Did you …?}=Did you use to play tennis every week?|1"""),
"presperf": ([], """w|I've just eaten, so I'm not hungry.|I eat;I'm not hungry|3
f|I lose my keys.|Present Perfect=I have lost my keys. / I've lost my keys.;{Добавь just||Додай just}=I have just lost my keys. / I've just lost my keys.;{Вопрос: Have you ever …?||Питання: Have you ever …?}=Have you ever lost your keys?|3"""),
"gerund": ([], """w|He stopped to buy a coffee.|he stops walking;he buys a coffee|4
w|He stopped buying coffee last year.|he buys coffee every day;he stops buying coffee|4"""),
"reported": ([], """w|She said she had lost her keys.|she loses her keys;she tells me about it|0
f|"I can help you," he said.|{Косвенная речь: He said …||Непряма мова: He said …}=He said he could help me. / He said that he could help me.;{Начни: He told me …||Почни: He told me …}=He told me he could help me. / He told me that he could help me.|1
f|"Where do you live?" she asked.|{Косвенный вопрос: She asked me …||Непряме питання: She asked me …}=She asked me where I lived.;{Теперь «Do you live here?»: She asked me …||Тепер «Do you live here?»: She asked me …}=She asked me if I lived there. / She asked me whether I lived there.|3"""),
"past": ([], """f|I watch TV.|{В прошлое: yesterday||У минуле: yesterday}=I watched TV yesterday. / Yesterday I watched TV.;{Отрицание||Заперечення}=I didn't watch TV yesterday. / Yesterday I didn't watch TV.;{Вопрос: Did you …?||Питання: Did you …?}=Did you watch TV yesterday?|3
f|She goes to work by bus.|{В прошлое||У минуле}=She went to work by bus.;{Отрицание||Заперечення}=She didn't go to work by bus.;{Вопрос||Питання}=Did she go to work by bus?|2"""),
"passive": ([], """f|They build a new bridge.|Passive=A new bridge is built.;Past=A new bridge was built.;Present Perfect=A new bridge has been built.;Future (will)=A new bridge will be built.|2
f|Someone stole my bike.|Passive=My bike was stolen.;{Скажи с got||Скажи з got}=My bike got stolen.|7"""),
"cond3": ([], """f|If it rains, I will stay at home.|{2-й тип (маловероятно)||2-й тип (малоймовірно)}=If it rained, I would stay at home. / If it rained, I'd stay at home.;{3-й тип (прошлое)||3-й тип (минуле)}=If it had rained, I would have stayed at home. / If it had rained, I'd have stayed at home.;{Без if: Had …||Без if: Had …}=Had it rained, I would have stayed at home. / Had it rained, I'd have stayed at home.|4"""),
"cond2": ([], """f|I don't have a car, so I can't drive to work.|{Скажи: If I had …||Скажи: If I had …}=If I had a car, I could drive to work. / If I had a car, I would drive to work. / If I had a car, I'd drive to work.;{Дай совет: If I were you, …||Дай пораду: If I were you, …}=If I were you, I'd buy a car. / If I were you, I would buy a car.|3"""),
"relative": ([], """f|This is the woman. She lives next door.|{Соедини через who||З'єднай через who}=This is the woman who lives next door. / This is the woman that lives next door.;{Начни: I know …||Почни: I know …}=I know the woman who lives next door. / I know the woman that lives next door.|0
f|This is the book. I bought it yesterday.|{Соедини без which / that||З'єднай без which / that}=This is the book I bought yesterday.;{Начни: I've lost …||Почни: I've lost …}=I've lost the book I bought yesterday. / I have lost the book I bought yesterday.|5"""),
}


def merge(drill):
    """дописывает грани и задания из PLUS_EN к DRILL_EN; «+N» → номер новой грани"""
    for plus in (PLUS_EN, TYPES2_EN, TYPES3_EN, TYPES4_EN):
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
