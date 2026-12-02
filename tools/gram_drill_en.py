# -*- coding: utf-8 -*-
"""Большой тест «Тренировка» к темам Грамматики (английский). Формат — как в gram_drill_de.py."""

DRILL_EN = {
"tobe": ([
  ("I am", "I — am.", "I — am."),
  ("he / she / it is", "he, she, it и одна вещь — is.", "he, she, it і одна річ — is."),
  ("you / we / they are", "you, we, they и множественное — are.", "you, we, they і множина — are."),
  ("Are you …? · isn't", "Вопрос: be впереди; отрицание: isn't, aren't, I'm not.", "Питання: be попереду; заперечення: isn't, aren't, I'm not.")], """
g|I ___ a student.|am|be|0
g|My sister ___ a nurse.|is|be|1
g|We ___ from Ukraine.|are|be|2
g|___ you tired?|Are|be|3
g|The shops ___ open today. It's Sunday.|aren't/are not|be (not)|3
g|It ___ cold today.|is|be|1
e|They is my friends.|is|are|2
e|I is happy.|is|am|0
e|She are a teacher.|are|is|1
o|My parents|are at home.|2
o|Is|your brother a doctor?|3
o|I|am not hungry.|0"""),

"presentsimple": ([
  ("I / you / we / they work", "I, you, we, they — глагол без изменений.", "I, you, we, they — дієслово без змін."),
  ("he / she / it works", "he, she, it — глагол + -s.", "he, she, it — дієслово + -s."),
  ("-es · -ies", "После s, x, ch, sh, o — -es (watches, goes); согласная + y → -ies (studies).", "Після s, x, ch, sh, o — -es (watches, goes); приголосна + y → -ies (studies)."),
  ("has · does", "Особые: have → has, do → does, go → goes.", "Особливі: have → has, do → does, go → goes.")], """
g|She ___ in a bank.|works|work|1
g|I ___ coffee every morning.|drink|drink|0
g|He ___ TV in the evening.|watches|watch|2
g|My brother ___ two cats.|has|have|3
g|Anna ___ English at university.|studies|study|2
g|The bus ___ at 8.|leaves|leave|1
g|We ___ to the gym on Mondays.|go|go|0
e|He go to school by bus.|go|goes|3
e|She haves a big family.|haves|has|3
e|They plays football.|plays|play|0
o|My mother|cooks dinner every day.|1
o|We|live in a small town.|0
o|Tom|watches films at night.|2"""),

"do": ([
  ("Do you …?", "Вопрос с I, you, we, they — Do.", "Питання з I, you, we, they — Do."),
  ("Does he …?", "С he, she, it — Does, а глагол без -s.", "З he, she, it — Does, а дієслово без -s."),
  ("don't · doesn't", "Отрицание: don't / doesn't + глагол без -s.", "Заперечення: don't / doesn't + дієслово без -s."),
  ("Yes, I do.", "Короткий ответ: Yes, I do. / No, she doesn't.", "Коротка відповідь: Yes, I do. / No, she doesn't.")], """
g|___ you like pizza?|Do|do|0
g|___ she speak French?|Does|do|1
g|He ___ eat meat.|doesn't/does not|do (not)|2
g|We ___ have a car.|don't/do not|do (not)|2
g|Does he work here? — Yes, he ___.|does|do|3
g|Where ___ your parents live?|do|do|0
e|Does she likes tea?|likes|like|1
e|He don't know the answer.|don't|doesn't|2
e|Do your sister play the piano?|Do|Does|1
o|Do|you speak English?|0
o|She|doesn't drink coffee.|2
o|Where|does your brother work?|1"""),

"articles": ([
  ("a + consonant sound", "a — перед согласным звуком: a book, a university (ju).", "a — перед приголосним звуком: a book, a university (ju)."),
  ("an + vowel sound", "an — перед гласным звуком: an apple, an hour (h не читается).", "an — перед голосним звуком: an apple, an hour (h не читається)."),
  ("the", "the — известное, единственное: the sun, the door (эта).", "the — відоме, єдине: the sun, the door (ці двері)."),
  ("no article", "Вообще о множественном и неисчисляемом — без артикля: Dogs are friendly.", "Загалом про множину й незлічуване — без артикля: Dogs are friendly.")], """
g|I have ___ idea!|an|a|1
g|She is ___ doctor.|a|a|0
g|Can you close ___ door, please?|the|—|2
g|___ moon is bright tonight.|The|—|2
g|The film is ___ hour long.|an|a|1
g|He studies at ___ university in Kyiv.|a|a|0
e|I saw an horse.|an|a|0
e|She is a honest person.|a|an|1
e|The dogs are friendly animals.|The|—|3
o|I|need an umbrella.|1
o|Can you|pass me the salt?|2
o|She|has a new job.|0"""),

"plurals": ([
  ("-s", "Обычно + -s: cats, keys.", "Зазвичай + -s: cats, keys."),
  ("-es", "После s, x, ch, sh — -es: boxes, watches.", "Після s, x, ch, sh — -es: boxes, watches."),
  ("-ies", "Согласная + y → -ies: city — cities (но key — keys).", "Приголосна + y → -ies: city — cities (але key — keys)."),
  ("men · children · feet", "Особые: man — men, child — children, foot — feet, person — people.", "Особливі: man — men, child — children, foot — feet, person — people.")], """
g|one box — two ___|boxes|box|1
g|one city — many ___|cities|city|2
g|one child — three ___|children|child|3
g|one key — two ___|keys|key|0
g|one foot — two ___|feet|foot|3
g|one dish — four ___|dishes|dish|1
e|I have two sister.|sister|sisters|0
e|The babys are sleeping.|babys|babies|2
e|Three mans are waiting.|mans|men|3
o|There are|five people in my family.|3
o|The|children are in the garden.|3
o|I|bought two watches.|1"""),

"can": ([
  ("can + verb", "can + глагол без to.", "can + дієслово без to."),
  ("can't", "Отрицание: can't / cannot.", "Заперечення: can't / cannot."),
  ("Can I …? Can you …?", "Просьба и разрешение: Can you help me? Can I go?", "Прохання й дозвіл: Can you help me? Can I go?"),
  ("he can", "can одинаковый для всех: he can (без -s), а глагол после — без -s.", "can однаковий для всіх: he can (без -s), а дієслово після — без -s.")], """
g|I ___ swim very well.|can|can|0
g|She ___ drive. She has no licence.|can't/cannot|can (not)|1
g|___ I open the window?|Can|can|2
g|He can ___ three languages.|speak|speak|3
g|___ you help me, please?|Can|can|2
g|Fish ___ walk.|can't/cannot|can (not)|1
e|She cans play the guitar.|cans|can|3
e|I can to swim.|to|—|0
e|He can speaks English.|speaks|speak|3
o|Can|you call me later?|2
o|My grandmother|can't use a computer.|1
o|We|can meet at six.|0"""),

"thereis": ([
  ("there is", "Одна вещь — there is.", "Одна річ — there is."),
  ("there are", "Много — there are.", "Багато — there are."),
  ("Is there …? Are there any …?", "Вопрос: Is there …? / Are there any …?", "Питання: Is there …? / Are there any …?"),
  ("there isn't any", "Отрицание: there isn't / there aren't + any.", "Заперечення: there isn't / there aren't + any.")], """
g|___ a park near my house.|There is/There's|there be|0
g|___ three bedrooms in the flat.|There are|there be|1
g|___ there a bank here?|Is|be|2
g|Are there ___ shops nearby?|any|any|2
g|There ___ any milk in the fridge.|isn't/is not|be (not)|3
g|There ___ two cats on the sofa.|are|be|1
e|There are a dog in the garden.|are|is|0
e|There is many cars in the street.|is|are|1
e|There isn't some bread.|some|any|3
o|Is there|a pharmacy near here?|2
o|There are|two chairs in the kitchen.|1
o|There|isn't any sugar.|3"""),

"possess": ([
  ("my · his · her · their", "my, your, his, her, its, our, their — перед существительным.", "my, your, his, her, its, our, their — перед іменником."),
  ("Tom's", "Чей у человека — 's: Tom's car.", "Чий у людини — 's: Tom's car."),
  ("parents'", "Множественное на -s — только апостроф: my parents' house.", "Множина на -s — лише апостроф: my parents' house."),
  ("its ≠ it's", "its — «его/её» (вещи), it's = it is.", "its — «його/її» (речі), it's = it is.")], """
g|This is ___ car.|my|I|0
g|Lisa loves ___ dog.|her|she|0
g|That's ___ bike.|Tom's|Tom|1
g|My ___ house is big.|parents'|parents|2
g|The dog is eating ___ food.|its|it|3
g|We love ___ new flat.|our|we|0
e|This is Anna book.|Anna|Anna's|1
e|The cat is licking it's paw.|it's|its|3
e|They sold they car.|they|their|0
o|What's|your phone number?|0
o|This is|my sister's room.|1
o|The|students' bags are here.|2"""),

"continuous": ([
  ("am / is / are + -ing", "Present Continuous: am/is/are + -ing.", "Present Continuous: am/is/are + -ing."),
  ("now · Look!", "Сейчас, в этот момент: now, at the moment, Look! Listen!", "Зараз, у цей момент: now, at the moment, Look! Listen!"),
  ("making · running", "Правописание: make → making, run → running, sit → sitting.", "Правопис: make → making, run → running, sit → sitting."),
  ("know · like", "Глаголы состояния (know, like, want) обычно без -ing.", "Дієслова стану (know, like, want) зазвичай без -ing.")], """
g|Look! It ___.|is raining/'s raining|rain|0
g|I ___ dinner at the moment.|am cooking/'m cooking|cook|1
g|They ___ in the park now.|are running/'re running|run|2
g|She ___ a cake.|is making/'s making|make|2
g|I ___ the answer.|know|know|3
g|What ___ you doing?|are|be|0
e|She is siting on the sofa.|siting|sitting|2
e|We is watching TV.|is|are|0
e|Listen! The baby cry.|cry|is crying|1
o|Look,|the children are playing outside.|0
o|What|are you reading now?|1
o|At the moment|she is working from home.|1"""),

"time": ([
  ("at", "at + время по часам, at night, at the weekend.", "at + час за годинником, at night, at the weekend."),
  ("on", "on + дни и даты: on Monday, on May 5th.", "on + дні й дати: on Monday, on May 5th."),
  ("in", "in + месяцы, годы, времена года, in the morning.", "in + місяці, роки, пори року, in the morning.")], """
g|The meeting is ___ 3 o'clock.|at|—|0
g|I was born ___ 1995.|in|—|2
g|See you ___ Friday!|on|—|1
g|We go skiing ___ winter.|in|—|2
g|My birthday is ___ May 5th.|on|—|1
g|I read ___ night.|at|—|0
e|I get up early at the morning.|at|in|2
e|The party is in Saturday.|in|on|1
e|She arrives on 6 pm.|on|at|0
o|In the evening|I usually read.|2
o|On Sundays|we visit my grandma.|1
o|At the weekend|I sleep a lot.|0"""),

"pronouns": ([
  ("me · him · her · us · them", "После глагола и предлога — me, him, her, it, us, them.", "Після дієслова й прийменника — me, him, her, it, us, them."),
  ("my → mine", "Без существительного: mine, а не my.", "Без іменника: mine, а не my."),
  ("hers · ours · theirs", "Без существительного: yours, his, hers, ours, theirs.", "Без іменника: yours, his, hers, ours, theirs.")], """
g|Please call ___.|me|I|0
g|I like Tom. I see ___ every day.|him|he|0
g|Where are the keys? I can't find ___.|them|they|0
g|Is this your bag? — Yes, it's ___.|mine|I|1
g|This isn't my pen. It's ___.|hers|she|2
g|The house is ___.|ours|we|2
e|Give it to I.|I|me|0
e|This book is my.|my|mine|1
e|Those seats are their.|their|theirs|2
o|Can you|help me with this?|0
o|Is|this coffee yours?|2
o|I|told them the news.|0"""),

"past": ([
  ("-ed", "Правильные глаголы: + -ed: worked, played.", "Правильні дієслова: + -ed: worked, played."),
  ("stopped · studied · lived", "Правописание: stop → stopped, study → studied, live → lived.", "Правопис: stop → stopped, study → studied, live → lived."),
  ("Did you …?", "Вопрос: Did + глагол без -ed.", "Питання: Did + дієслово без -ed."),
  ("didn't + verb", "Отрицание: didn't + глагол без -ed.", "Заперечення: didn't + дієслово без -ed.")], """
g|We ___ football yesterday.|played|play|0
g|She ___ the car.|stopped|stop|1
g|I ___ hard last year.|studied|study|1
g|___ you call her?|Did|do|2
g|He ___ like the film.|didn't/did not|do (not)|3
g|They ___ in Lviv in 2020.|lived|live|1
e|I didn't liked it.|liked|like|3
e|Did she watched the film?|watched|watch|2
e|He stoped the car.|stoped|stopped|1
o|Last night|I watched a good film.|0
o|Did|you finish your work?|2
o|We|didn't wait for them.|3"""),

"compare": ([
  ("-er · the -est", "Короткие: cheap — cheaper — the cheapest.", "Короткі: cheap — cheaper — the cheapest."),
  ("more · the most", "Длинные: more expensive — the most expensive.", "Довгі: more expensive — the most expensive."),
  ("better · worse", "Особые: good — better — best, bad — worse — worst.", "Особливі: good — better — best, bad — worse — worst."),
  ("than · as … as", "Сравнение — than; равенство — as … as.", "Порівняння — than; рівність — as … as."),
  ("bigger · easier", "Правописание: big → bigger, easy → easier.", "Правопис: big → bigger, easy → easier.")], """
g|My car is ___ than yours.|faster|fast|0
g|This is the ___ film ever.|worst|bad|2
g|English is ___ than Chinese.|easier|easy|4
g|This hotel is ___ than that one.|more expensive|expensive|1
g|Tom is as tall ___ Mike.|as|—|3
g|Today is ___ than yesterday.|hotter|hot|4
e|She is taller then her sister.|then|than|3
e|This is the goodest pizza.|goodest|best|2
e|My bag is more heavier than yours.|more|—|0
o|The Nile is|the longest river in Africa.|0
o|Cats are|more independent than dogs.|1
o|My English is|not as good as yours.|3"""),

"pastirr": ([
  ("went · saw · bought", "Неправильные глаголы: своя форма прошедшего — учим.", "Неправильні дієслова: своя форма минулого — вчимо."),
  ("did + verb", "В вопросе: did + начальная форма (Did you go?).", "У питанні: did + початкова форма (Did you go?)."),
  ("didn't + verb", "В отрицании: didn't + начальная форма.", "У запереченні: didn't + початкова форма."),
  ("was · were", "be: I/he/she/it was, you/we/they were.", "be: I/he/she/it was, you/we/they were.")], """
g|Yesterday I ___ to the cinema.|went|go|0
g|She ___ a new dress.|bought|buy|0
g|We ___ a lot of photos.|took|take|0
g|Where did you ___ the keys?|find|find|1
g|I didn't ___ him at the party.|see|see|2
g|They ___ very tired.|were|be|3
e|We buyed some bread.|buyed|bought|0
e|Did you saw the news?|saw|see|1
e|She were at home.|were|was|3
o|What|did you eat for lunch?|1
o|I|didn't go to work yesterday.|2
o|We|had a great time.|0"""),

"future": ([
  ("going to: plan", "Уже решённый план — be going to.", "Уже вирішений план — be going to."),
  ("will: now", "Решение в момент речи, обещание, отказ — will / won't.", "Рішення в момент мовлення, обіцянка, відмова — will / won't."),
  ("going to: evidence", "Видно по признакам сейчас — going to: Look, it's going to rain.", "Видно за ознаками зараз — going to: Look, it's going to rain."),
  ("I think … will", "Мнение, прогноз — I think … will.", "Думка, прогноз — I think … will."),
  ("I'm meeting …", "Договорённость со временем — Present Continuous.", "Домовленість із часом — Present Continuous.")], """
g|I've already decided: I ___ Spanish next year.|am going to learn/'m going to learn|learn|0
g|It's hot in here. — I ___ the window.|'ll open/will open|open|1
g|Look at the sky! It ___.|is going to rain/'s going to rain|rain|2
g|I think she ___ the exam.|will pass/'ll pass|pass|3
g|I ___ my dentist at 4 tomorrow. It's in my diary.|am seeing/'m seeing|see|4
g|Don't worry, I ___ anyone.|won't tell/will not tell|tell (not)|1
e|I will visiting my aunt.|visiting|visit|1
e|She is going visit us.|going|going to|0
e|I think it rains tomorrow.|rains|will rain|3
o|Next summer|we are going to travel to Japan.|0
o|I think|you will like this book.|3
o|What|are you doing tonight?|4"""),

"quant": ([
  ("many", "Исчисляемое (apples, people) — many.", "Злічуване (apples, people) — many."),
  ("much", "Неисчисляемое (water, money, time) — much.", "Незлічуване (water, money, time) — much."),
  ("some / any", "some — утверждение и предложение; any — вопрос и отрицание.", "some — ствердження й пропозиція; any — питання й заперечення."),
  ("a few / a little", "Немного: a few + исчисляемое, a little + неисчисляемое.", "Трохи: a few + злічуване, a little + незлічуване."),
  ("a lot of", "a lot of — для обоих, особенно в утверждении.", "a lot of — для обох, особливо у ствердженні.")], """
g|How ___ eggs do we need?|many|—|0
g|I don't have ___ time.|much|—|1
g|Is there ___ coffee left?|any|—|2
g|Can I have ___ water, please?|some|—|2
g|I have ___ friends in London, not many.|a few|—|3
g|Add ___ salt, not much.|a little|—|3
e|How much people came?|much|many|0
e|I don't have some money.|some|any|2
e|There are a little apples.|little|few|3
o|We|have a lot of homework.|4
o|How much|sugar do you take?|1
o|There are|a few cafés near here.|3"""),

"freq": ([
  ("always + verb", "Наречие частоты — перед смысловым глаголом: I always get up …", "Прислівник частоти — перед смисловим дієсловом: I always get up …"),
  ("be + always", "Но после be: She is always late.", "Але після be: She is always late."),
  ("How often? · twice a week", "How often …? — once / twice / three times a week.", "How often …? — once / twice / three times a week."),
  ("never", "never уже отрицание: не добавляем don't.", "never уже заперечення: не додаємо don't.")], """
g|___ do you go swimming? — Twice a week.|How often|—|2
g|I go to the gym three times ___ week.|a|—|2
g|I see my grandparents ___ a month.|once|—|2
g|She is ___ late. She is never on time.|always|—|1
g|He ___ eats meat. He's a vegetarian.|never|—|3
g|I ___ drink coffee: maybe once a year.|rarely/seldom/hardly ever|—|0
e|She doesn't never cook.|never|ever|3
e|We sometime watch films.|sometime|sometimes|0
e|How much do you visit your parents?|much|often|2
o|I|always drink tea in the morning.|0
o|He|is often tired after work.|1
o|We|never eat fast food.|0"""),

"place": ([
  ("in", "in — внутри: in the box, in the fridge, in London.", "in — всередині: in the box, in the fridge, in London."),
  ("on", "on — на поверхности; улица: on the wall, on Oak Street.", "on — на поверхні; вулиця: on the wall, on Oak Street."),
  ("at", "at — в точке: at the bus stop, at home, at work.", "at — у точці: at the bus stop, at home, at work."),
  ("next to · between · under", "next to, between, opposite, under, behind — без of.", "next to, between, opposite, under, behind — без of.")], """
g|The milk is ___ the fridge.|in|—|0
g|There's a clock ___ the wall.|on|—|1
g|I'll meet you ___ the bus stop.|at|—|2
g|The bank is ___ the café and the pharmacy.|between|—|3
g|She lives ___ Oak Street.|on|—|1
g|The cat is hiding ___ the bed.|under|—|3
e|My keys are on my pocket.|on|in|0
e|I'm in home now.|in|at|2
e|The school is opposite of the park.|of|—|3
o|The post office is|next to the bank.|3
o|There is a lamp|on the table.|1
o|We are waiting|at the station.|2"""),

"presperf": ([
  ("have / has + V3", "Present Perfect: have/has + третья форма (done, seen).", "Present Perfect: have/has + третя форма (done, seen)."),
  ("ever · never", "Опыт в жизни: Have you ever …? I've never …", "Досвід у житті: Have you ever …? I've never …"),
  ("already · yet", "already — «уже» (+), yet — в вопросе и отрицании, в конце.", "already — «вже» (+), yet — у питанні й запереченні, в кінці."),
  ("just", "just — только что: I've just finished.", "just — щойно: I've just finished."),
  ("been ≠ gone", "been — был и вернулся; gone — ушёл и ещё там.", "been — був і повернувся; gone — пішов і ще там.")], """
g|I ___ never ___ to Japan.|have … been/'ve … been|be|1
g|She ___ her keys.|has lost/'s lost|lose|0
g|___ you ever ___ sushi?|Have … eaten/Have … tried|eat|1
g|I haven't finished ___.|yet|—|2
g|We've ___ had lunch, thanks.|already/just|—|2
g|He isn't here. He has ___ to the shop.|gone|go|4
e|I have saw this film.|saw|seen|0
e|She have finished her work.|have|has|0
e|Have you ever went to Paris?|went|been|4
o|I|have just finished my homework.|3
o|Have|you ever been to London?|1
o|She|hasn't called me yet.|2"""),

"pp_past": ([
  ("Past Simple: yesterday", "Есть законченное время (yesterday, ago, in 2019) — Past Simple.", "Є завершений час (yesterday, ago, in 2019) — Past Simple."),
  ("Present Perfect: ever, this week", "Время не важно или период не закончен — Present Perfect.", "Час не важливий або період не завершився — Present Perfect."),
  ("When …? → Past", "Вопрос When …? — Past Simple.", "Питання When …? — Past Simple."),
  ("since · for", "since / for до сейчас — Present Perfect.", "since / for до тепер — Present Perfect.")], """
g|I ___ him two days ago.|saw|see|0
g|I ___ him this week.|have seen/'ve seen|see|1
g|When ___ you move here?|did|do|2
g|She ___ here since 2019.|has worked/'s worked|work|3
g|We ___ to Rome last summer.|went|go|0
g|I ___ this book three times.|have read/'ve read|read|1
e|I have bought this car in 2020.|have|—|0
e|I know her since 2015.|know|have known|3
e|I've lived here for 2010.|for|since|3
o|I|have never seen snow.|1
o|We|moved to Kyiv five years ago.|0
o|How long|have you known each other?|3"""),

"pastcont": ([
  ("was / were + -ing", "Past Continuous: was/were + -ing.", "Past Continuous: was/were + -ing."),
  ("… when …", "Длинное действие — Continuous, короткое (when) — Past Simple.", "Тривала дія — Continuous, коротка (when) — Past Simple."),
  ("while", "while + длинное действие.", "while + тривала дія."),
  ("while … while", "Два длинных одновременно — оба Continuous.", "Дві тривалі одночасно — обидві Continuous.")], """
g|I ___ when you called.|was sleeping|sleep|1
g|They ___ TV at 9 pm yesterday.|were watching|watch|0
g|While we were walking, it ___ to rain.|started|start|2
g|She ___ dinner while he was setting the table.|was cooking|cook|3
g|What ___ you doing at midnight?|were|be|0
g|He broke his leg while he ___.|was skiing|ski|2
e|I was read a book.|read|reading|0
e|They was playing chess.|was|were|0
e|While she was sleep, I cleaned the flat.|sleep|sleeping|2
o|I|was having a shower when you called.|1
o|While I was working,|my kids were playing.|3
o|What|were you doing at 8?|0"""),

"obligation": ([
  ("must", "must — «нужно» по моему мнению.", "must — «треба» на мою думку."),
  ("have to", "have to — нужно по правилам, обстоятельствам; в прошлом — had to.", "have to — треба за правилами, обставинами; у минулому — had to."),
  ("mustn't", "mustn't — нельзя, запрещено.", "mustn't — не можна, заборонено."),
  ("don't have to", "don't have to — не обязательно.", "don't have to — не обов'язково."),
  ("should", "should — совет, без to.", "should — порада, без to.")], """
g|You ___ smoke here. It's not allowed.|mustn't/must not|must (not)|2
g|Tomorrow is a holiday. I ___ work.|don't have to/do not have to|have to (not)|3
g|She ___ wear a uniform at school.|has to|have to|1
g|You look ill. You ___ see a doctor.|should|should|4
g|I ___ remember to call my mum!|must|must|0
g|Did you ___ work late yesterday?|have to|have to|1
e|He musts go now.|musts|must|0
e|You should to rest.|to|—|4
e|I had to went home.|went|go|1
o|We|don't have to get up early tomorrow.|3
o|You|mustn't park here.|2
o|I think|you should talk to her.|4"""),

"cond1": ([
  ("if + Present", "После if — Present Simple, не will.", "Після if — Present Simple, не will."),
  ("will", "Результат — will + глагол.", "Результат — will + дієслово."),
  ("unless", "unless = if not; само уже отрицание.", "unless = if not; саме вже заперечення."),
  ("when · as soon as", "when, as soon as, before, after + Present Simple.", "when, as soon as, before, after + Present Simple.")], """
g|If it ___ tomorrow, we'll stay at home.|rains|rain|0
g|If you study, you ___ the exam.|will pass/'ll pass|pass|1
g|I'll call you as soon as I ___.|arrive|arrive|3
g|___ you hurry, you'll miss the bus.|Unless|—|2
g|If she ___ late, I'll start without her.|is|be|0
g|We ___ a picnic if it's sunny.|will have/'ll have|have|1
e|If I see him, I tell him.|tell|will tell|1
e|I'll text you when I will get home.|will|—|3
e|Unless you don't hurry, you'll be late.|don't|—|2
o|If you heat water,|it boils.|0
o|If I have time,|I will help you.|1
o|I'll|call you when I get home.|3"""),

"cond2": ([
  ("if + Past Simple", "Нереальное сейчас: if + Past Simple.", "Нереальне зараз: if + Past Simple."),
  ("would + verb", "Результат: would + глагол.", "Результат: would + дієслово."),
  ("If I were you", "Совет: If I were you, I'd …", "Порада: If I were you, I'd …"),
  ("could · might", "could / might вместо would — «мог бы», «может быть».", "could / might замість would — «міг би», «можливо».")], """
g|If I ___ more money, I'd buy a house.|had|have|0
g|If she lived here, she ___ every day.|would swim/'d swim|swim|1
g|If I ___ you, I'd apologise.|were|be|2
g|What would you do if you ___ a million?|won|win|0
g|If we had a car, we ___ visit you more often.|could/would|can|3
g|If he spoke English, he ___ that job.|could get/would get/might get|get|3
e|If I had wings, I will fly.|will|would|1
e|If she knows the answer, she would tell us.|knows|knew|0
e|If I had a car, I can drive you.|can|could|3
o|If I were you,|I would take the job.|2
o|What|would you do if you lost your phone?|1
o|If I lived by the sea,|I would swim every day.|0"""),

"passive": ([
  ("is / are + V3", "Present: is/are + третья форма.", "Present: is/are + третя форма."),
  ("was / were + V3", "Past: was/were + третья форма.", "Past: was/were + третя форма."),
  ("will be · has been", "Время показывает be: will be done, has been done.", "Час показує be: will be done, has been done."),
  ("by", "Кем — by.", "Ким — by."),
  ("must be done", "Модальный + be + третья форма.", "Модальне + be + третя форма.")], """
g|English ___ all over the world.|is spoken|speak|0
g|The Mona Lisa ___ by Leonardo.|was painted|paint|1
g|The results ___ tomorrow.|will be published|publish|2
g|This book was written ___ my aunt.|by|—|3
g|The rooms must ___ every day.|be cleaned|clean|4
g|Two people ___ in the accident.|were hurt/were injured|hurt|1
e|The car was repair yesterday.|repair|repaired|1
e|The letters is sent every morning.|is|are|0
e|The song was sung from a child.|from|by|3
o|The window|was broken last night.|1
o|This house|was built in 1920.|1
o|The parcel|will be delivered tomorrow.|2"""),

"relative": ([
  ("who", "Люди — who (или that).", "Люди — who (або that)."),
  ("which", "Вещи — which (или that).", "Речі — which (або that)."),
  ("that", "that — и для людей, и для вещей.", "that — і для людей, і для речей."),
  ("where", "Место — where.", "Місце — where."),
  ("whose", "«Чей» — whose (не who's).", "«Чий» — whose (не who's)."),
  ("— (omitted)", "Если это дополнение («кого, что»), who/that можно опустить.", "Якщо це додаток («кого, що»), who/that можна опустити.")], """
g|The woman ___ lives next door is a nurse.|who/that|—|0
g|The laptop ___ I bought is great.|which/that|—|1
g|This is the town ___ I grew up.|where|—|3
g|He's the boy ___ mother is a pilot.|whose|—|4
g|The film ___ we watched was boring.|that/which|—|2
g|I have a friend ___ speaks five languages.|who/that|—|0
e|The man which called you is my boss.|which|who|0
e|This is the restaurant which we met.|which|where|3
e|She's the girl who's bike was stolen.|who's|whose|4
o|The book|you gave me is great.|5
o|That's the café|where we met.|3
o|I know a man|who can fix your car.|0"""),

"gerund": ([
  ("enjoy doing", "После enjoy, finish, mind, avoid, keep — -ing.", "Після enjoy, finish, mind, avoid, keep — -ing."),
  ("want to do", "После want, decide, hope, plan, need — to + глагол.", "Після want, decide, hope, plan, need — to + дієслово."),
  ("at · for · in + -ing", "После предлога — всегда -ing.", "Після прийменника — завжди -ing."),
  ("Swimming is …", "-ing как подлежащее: Swimming is fun.", "-ing як підмет: Swimming is fun.")], """
g|I enjoy ___ to music.|listening|listen|0
g|She decided ___ a new car.|to buy|buy|1
g|Thanks for ___ me.|helping|help|2
g|___ is good for your health.|Swimming|swim|3
g|Would you mind ___ the door?|closing|close|0
g|I'm interested in ___ Japanese.|learning|learn|2
e|I want going home.|going|to go|1
e|I'm good at cook.|cook|cooking|2
e|We hope seeing you soon.|seeing|to see|1
o|I|don't mind waiting.|0
o|She|is afraid of flying.|2
o|Smoking|is bad for you.|3"""),

"used_to": ([
  ("used to + verb", "used to — раньше было (привычка, состояние), а теперь нет.", "used to — раніше було (звичка, стан), а тепер ні."),
  ("didn't use to · Did … use to", "В вопросе и отрицании — use to (без d).", "У питанні й запереченні — use to (без d)."),
  ("be used to + -ing", "be used to + -ing — привык.", "be used to + -ing — звик.")], """
g|I ___ play the piano as a child.|used to|use|0
g|Did you ___ have long hair?|use to|use|1
g|She didn't ___ like coffee.|use to|use|1
g|I'm used to ___ up early.|getting|get|2
g|There ___ be a cinema here.|used to|use|0
g|He isn't used to ___ on the left.|driving|drive|2
e|I use to live in Odesa.|use|used|0
e|Did she used to work here?|used|use|1
e|I'm used to work at night.|work|working|2
o|We|used to go camping every summer.|0
o|I|didn't use to eat vegetables.|1
o|She|is used to living alone.|2"""),

"phrasal": ([
  ("meaning", "Фразовый глагол = новое значение, учим целиком: give up — бросить.", "Фразове дієслово = нове значення, вчимо цілком: give up — кинути."),
  ("turn the TV off", "Разделяемые: предмет можно поставить в середину или после.", "Розділювані: предмет можна поставити в середину або після."),
  ("turn it off", "Местоимение — только в середину: turn it off.", "Займенник — лише в середину: turn it off."),
  ("look after", "Неразделяемые: look after, run into, get on — предмет после.", "Нерозділювані: look after, run into, get on — предмет після.")], """
g|Please turn ___ the TV. I want to sleep.|off|—|0
g|Can you look ___ my cat this weekend?|after|—|3
g|I need to find ___ what time the train leaves.|out|—|0
g|It's cold. Put your jacket ___.|on|—|1
g|Don't give ___! You're nearly there.|up|—|0
g|This music is loud. Can you turn ___ down?|it|—|2
e|Please take of your shoes.|of|off|1
e|I'm looking forward for the holidays.|for|to|0
e|She looks before her little brother.|before|after|3
o|Please|turn the lights off.|1|turn off the lights.
o|Can you|pick me up at six?|2
o|I|ran into an old friend yesterday.|3"""),

"tags": ([
  ("+ … isn't it?", "Утверждение → отрицательный хвостик.", "Ствердження → заперечний хвостик."),
  ("– … is it?", "Отрицание → положительный хвостик.", "Заперечення → стверджувальний хвостик."),
  ("do · does · did", "Нет вспомогательного глагола — do/does/did.", "Немає допоміжного дієслова — do/does/did."),
  ("aren't I? · shall we?", "Особые: I'm …, aren't I? Let's …, shall we?", "Особливі: I'm …, aren't I? Let's …, shall we?")], """
g|It's a nice day, ___ it?|isn't|—|0
g|You don't like fish, ___ you?|do|—|1
g|She lives in Kyiv, ___ she?|doesn't|—|2
g|They went home, ___ they?|didn't|—|2
g|I'm late, ___ I?|aren't|—|3
g|Let's go, ___ we?|shall|—|3
e|He's a doctor, is he?|is|isn't|0
e|You weren't at home, wasn't you?|wasn't|were|1
e|You like tea, aren't you?|aren't|don't|2
o|It's cold today,|isn't it?|0
o|You've met Tom,|haven't you?|0
o|She didn't call,|did she?|1"""),

"reported": ([
  ("am → was", "После said время сдвигается назад: am/is → was, Present → Past.", "Після said час зсувається назад: am/is → was, Present → Past."),
  ("will → would · can → could", "will → would, can → could.", "will → would, can → could."),
  ("tomorrow → the next day", "Меняются слова времени и места: tomorrow → the next day, here → there.", "Змінюються слова часу й місця: tomorrow → the next day, here → there."),
  ("asked if · asked where I lived", "Вопрос: порядок как в утверждении, без do; да/нет — if/whether.", "Питання: порядок як у ствердженні, без do; так/ні — if/whether."),
  ("say ≠ tell", "tell + кому (told me), say — без «кому» (said that).", "tell + кому (told me), say — без «кому» (said that).")], """
g|“I'm tired.” → She said she ___ tired.|was|be|0
g|“I will help you.” → He said he ___ help me.|would|will|1
g|“Do you like jazz?” → She asked ___ I liked jazz.|if/whether|—|3
g|“Where do you live?” → He asked where I ___.|lived|live|3
g|“I can drive.” → She said she ___ drive.|could|can|1
g|“I'm leaving tomorrow.” → He said he was leaving the ___ day.|next/following|—|2
e|She said me that she was busy.|said|told|4
e|He told that he was busy.|told|said|4
e|She said she will call me.|will|would|1
o|She told me|that she was hungry.|0
o|He asked me|where I lived.|3
o|They said|they would come later.|1"""),

"cond3": ([
  ("if + had + V3", "Нереальное прошлое: if + had + третья форма.", "Нереальне минуле: if + had + третя форма."),
  ("would have + V3", "Результат: would have + третья форма.", "Результат: would have + третя форма."),
  ("could have · might have", "could have / might have — мог бы, может быть.", "could have / might have — міг би, можливо."),
  ("I'd have ≠ of", "Сокращение: I'd have = I would have; пишется have, не of.", "Скорочення: I'd have = I would have; пишеться have, не of.")], """
g|If I ___ earlier, I would have caught the train.|had left/'d left|leave|0
g|If she had asked me, I ___ her.|would have helped/'d have helped|help|1
g|We ___ won if we had played better.|might have/could have/would have|—|2
g|If you ___ me, I would have come.|had told/'d told|tell|0
g|He would have passed if he ___ harder.|had studied/'d studied|study|0
g|If it hadn't rained, we ___ to the beach.|would have gone/'d have gone|go|1
e|If I had knew, I'd have told you.|knew|known|0
e|If she had called, I would answered.|answered|have answered|1
e|If we had left earlier, we would of arrived on time.|of|have|3
o|If I had seen you,|I would have said hello.|1
o|If she had studied,|she might have passed.|2
o|I would have called you|if I had had your number.|0"""),

"ppc": ([
  ("have been + -ing", "Present Perfect Continuous: have/has been + -ing.", "Present Perfect Continuous: have/has been + -ing."),
  ("for · since", "for — сколько времени, since — с какого момента.", "for — скільки часу, since — з якого моменту."),
  ("How long …?", "How long have you been …? — как долго.", "How long have you been …? — як довго."),
  ("written ≠ been writing", "Сколько сделано, результат — Simple; процесс — Continuous.", "Скільки зроблено, результат — Simple; процес — Continuous.")], """
g|I ___ for two hours.|have been waiting/'ve been waiting|wait|0
g|She has been working here ___ 2020.|since|—|1
g|We've been living in Lviv ___ five years.|for|—|1
g|How long ___ you been learning English?|have|—|2
g|I've ___ three letters today.|written|write|3
g|You look tired. ___ you been running?|Have|—|0
e|He has been play tennis all day.|play|playing|0
e|I've been studying since three hours.|since|for|1
e|They has been working hard.|has|have|0
o|It|has been raining all day.|0
o|How long|have you been living here?|2
o|I|have read three books this month.|3"""),

"deduction": ([
  ("must", "Уверен, что да — must.", "Упевнений, що так — must."),
  ("can't", "Уверен, что нет — can't (не mustn't).", "Упевнений, що ні — can't (не mustn't)."),
  ("might · may · could", "Возможно — might, may, could.", "Можливо — might, may, could."),
  ("must have done", "О прошлом: модальный + have + третья форма.", "Про минуле: модальне + have + третя форма.")], """
g|The lights are on. They ___ be at home.|must|—|0
g|That ___ be Tom — he's in Paris.|can't|—|1
g|I'm not sure. She ___ be at work.|might/may/could|—|2
g|He's late. He ___ have missed the bus.|must/might/may|—|3
g|She can't have ___ the message. She didn't reply.|seen/read/got|see|3
g|You've been driving all day. You ___ be tired.|must|—|0
e|He can't be at home — I saw him there a minute ago.|can't|must|0
e|She mustn't be French — her name is Olha Petrenko.|mustn't|can't|1
e|They must have forget the meeting.|forget|forgotten|3
o|It|might rain later.|2
o|You|must be very proud.|0
o|She|can't have finished already.|3"""),

"wish": ([
  ("wish + Past", "О настоящем: I wish + Past Simple (I were, I had).", "Про теперішнє: I wish + Past Simple (I were, I had)."),
  ("wish + had done", "О прошлом: I wish + Past Perfect.", "Про минуле: I wish + Past Perfect."),
  ("wish + would", "Раздражает чужое поведение: I wish you would …", "Дратує чужа поведінка: I wish you would …"),
  ("If only", "If only — то же, только сильнее.", "If only — те саме, лише сильніше.")], """
g|I wish I ___ taller.|were/was|be|0
g|I wish I ___ more money.|had|have|0
g|I wish I ___ to her yesterday.|had spoken/'d spoken|speak|1
g|I wish you ___ stop complaining!|would|—|2
g|If only I ___ the answer!|knew|know|3
g|She wishes she ___ that dress.|hadn't bought/had not bought|buy (not)|1
e|I wish I have a dog.|have|had|0
e|I wish I went to the party last night.|went|had gone|1
e|I wish it will stop raining.|will|would|2
o|I wish|I lived near the sea.|0
o|If only|I had listened to you.|3
o|I wish|you would call more often.|2"""),

"causative": ([
  ("have it done", "Сделал мастер: have + предмет + третья форма.", "Зробив майстер: have + предмет + третя форма."),
  ("had · am having", "Время показывает have: had, am having, will have.", "Час показує have: had, am having, will have."),
  ("get it done", "Разговорно — get вместо have.", "Розмовно — get замість have."),
  ("cut (V3)", "В конце — третья форма: cut, done, repaired.", "У кінці — третя форма: cut, done, repaired.")], """
g|I'm having my hair ___ tomorrow.|cut|cut|3
g|She ___ her car washed last week.|had|have|1
g|You should get your eyes ___.|tested/checked|test|2
g|We are going to ___ the kitchen painted.|have/get|have|1
g|Where do you have your clothes ___?|cleaned|clean|0
g|I need to get my phone ___.|repaired/fixed|repair|2
e|I had my hair cutted.|cutted|cut|3
e|She is having her nails do.|do|done|0
e|We got the roof repair.|repair|repaired|2
o|I|had my passport photo taken.|0
o|They|are having a new kitchen fitted.|1
o|You should|get your car serviced.|2"""),

"inversion": ([
  ("Never have I …", "После Never, Rarely, Seldom в начале — порядок как в вопросе.", "Після Never, Rarely, Seldom на початку — порядок як у питанні."),
  ("Not only did …", "Not only + вспомогательный + подлежащее, but … also.", "Not only + допоміжне + підмет, but … also."),
  ("Hardly … when · No sooner … than", "Hardly had … when; No sooner had … than.", "Hardly had … when; No sooner had … than."),
  ("Only when … did I", "Only when / Only after — инверсия во второй части.", "Only when / Only after — інверсія в другій частині.")], """
g|Never ___ I seen such a view.|have|—|0
g|Rarely ___ he complain.|does|—|0
g|Not only ___ she sing, but she also dances.|does|—|1
g|No sooner had I arrived ___ it started to rain.|than|—|2
g|Hardly had we sat down ___ the phone rang.|when|—|2
g|Only after the meeting ___ I realise my mistake.|did|—|3
e|Rarely do she eat out.|do|does|0
e|No sooner had she left when he arrived.|when|than|2
e|Not only did he lied, but he also cheated.|lied|lie|1
o|Never|have I felt so happy.|0
o|Not only|did she win, but she also broke the record.|1
o|Only when the film ended|did I understand it.|3"""),

"mixed": ([
  ("past → now", "Условие в прошлом, результат сейчас: if + had done, would do.", "Умова в минулому, результат зараз: if + had done, would do."),
  ("now → past", "Условие сейчас (черта), результат в прошлом: if + did/were, would have done.", "Умова зараз (риса), результат у минулому: if + did/were, would have done.")], """
g|If I had taken the job, I ___ rich now.|would be/'d be|be|0
g|If she ___ the train, she'd be here now.|hadn't missed/had not missed|miss (not)|0
g|If he were more careful, he ___ the accident.|wouldn't have had/would not have had|have (not)|1
g|If I ___ French, I would have understood the film.|spoke|speak|1
g|If we hadn't got lost, we ___ at the hotel now.|would be/'d be|be|0
g|If I weren't afraid of flying, I ___ to Australia last year.|would have gone/'d have gone|go|1
e|If she had saved money, she will have a car now.|will|would|0
e|If I am you, I would have taken that job.|am|were|1
e|If they had left earlier, they would be here yesterday.|yesterday|now|0
o|If I had listened to you,|I wouldn't be in trouble now.|0
o|If he were braver,|he would have asked her out.|1
o|If you weren't so busy,|you would have come with us.|1"""),
}

# новые грани и исключения (02.12.2026): tools/gram_drill_en_plus.py
from gram_drill_en_plus import merge as _merge_plus
_merge_plus(DRILL_EN)
# новые темы (план, раздел 5): tools/gram_new_en.py
from gram_new_en import NEW_DRILL_EN
DRILL_EN.update(NEW_DRILL_EN)
