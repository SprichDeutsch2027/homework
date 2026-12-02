# -*- coding: utf-8 -*-
"""Грамматика EN: новые темы (план, раздел 5). Темы — как в gram_more.py (T), тренировки — как в gram_drill_en.py.
Подключаются в конце gram_more.py (NEW_EN) и gram_drill_en.py (NEW_DRILL_EN)."""


def T(id, lv, t, ru, uk, cast, lines, table, quiz):
    return dict(id=id, lv=lv, t=t, ru=ru, uk=uk, cast=cast, lines=lines, table=table, quiz=quiz)


NEW_EN = [
 T("adverbs", "A2", "quick → quickly, good → well", "Наречия: quickly, well, hard", "Прислівники: quickly, well, hard", ["danya", "irina"],
   [[1, "«He drives careful» — так можно?", "«He drives careful» — так можна?"],
    [0, "Нет: как он водит? — наречие: прилагательное + -ly.", "Ні: як він водить? — прислівник: прикметник + -ly.", "He drives *carefully*. She speaks *slowly*."],
    [0, "Исключения: good → well, а fast, hard, late, early не меняются.", "Винятки: good → well, а fast, hard, late, early не змінюються.", "She sings *well*. He works *hard*. The train came *late*."],
    [1, "А после be, look, feel?", "А після be, look, feel?"],
    [0, "После них — прилагательное: это описание человека или вещи, а не действия.", "Після них — прикметник: це опис людини чи речі, а не дії.", "You look *happy*. The soup smells *good*. I feel *tired*."]],
   [["+ -ly", "quick → quickly · careful → carefully · real → really"], ["-y → -ily", "easy → easily · happy → happily"],
    ["-le → -ly · -ic → -ically", "gentle → gently · basic → basically"], ["{особые||особливі}", "good → well · fast → fast · hard → hard · late → late"],
    ["hardly · lately", "hardly = {почти не||майже не} · lately = {в последнее время||останнім часом}"], ["be · look · feel + Adj.", "She looks tired. · It sounds great."]],
   [["He speaks English very ___.", ["good", "well", "goodly"], 1, "как? → well", "як? → well"],
    ["Please drive ___.", ["careful", "carefully", "carefuly"], 1, "как? → carefully", "як? → carefully"],
    ["She works very ___.", ["hard", "hardly", "hardy"], 0, "hard не меняется; hardly = почти не", "hard не змінюється; hardly = майже не"],
    ["You look ___ today!", ["beautifully", "beautiful", "beauty"], 1, "look + прилагательное", "look + прикметник"],
    ["I can ___ hear you.", ["hard", "hardly", "hardy"], 1, "почти не → hardly", "майже не → hardly"]]),

 T("make_do", "A2", "make a cake · do homework", "make или do?", "make чи do?", ["lyuda", "vitya"],
   [[1, "«Do a cake» или «make a cake»?", "«Do a cake» чи «make a cake»?"],
    [0, "make — создать что-то новое: торт, чай, шум, план.", "make — створити щось нове: торт, чай, шум, план.", "*make* a cake, *make* tea, *make* a noise"],
    [0, "do — выполнить действие, работу, обязанность.", "do — виконати дію, роботу, обов'язок.", "*do* homework, *do* the dishes, *do* sport"],
    [1, "А «make a mistake»?", "А «make a mistake»?"],
    [0, "Есть устойчивые пары — их просто запоминают.", "Є сталі пари — їх просто запам'ятовують.", "*make* a mistake, *make* a decision, *do* me a favor, *do* your best"]],
   [["make", "a cake · tea · dinner · a mess · a noise · a phone call · a plan"], ["make + …", "a mistake · a decision · a choice · an effort · progress · money · friends"],
    ["do", "homework · the dishes · the laundry · housework · sport · yoga"], ["do + …", "a favor · your best · business · damage · good · harm"],
    ["do something", "What are you doing? · Do something!"], ["make sb do", "It makes me laugh. · She made him wait."]],
   [["Can you ___ me a favor?", ["make", "do", "give"], 1, "do a favor", "do a favor"],
    ["I always ___ mistakes in spelling.", ["do", "make", "have"], 1, "make a mistake", "make a mistake"],
    ["Who ___ the dishes yesterday?", ["made", "did", "cooked"], 1, "do the dishes", "do the dishes"],
    ["Let's ___ a cake for her birthday.", ["make", "do", "cook"], 0, "создать → make", "створити → make"],
    ["She ___ a lot of money last year.", ["did", "made", "took"], 1, "make money", "make money"]]),

 T("permission", "A2", "Can I …? Could I …? May I …? be allowed to", "Разрешение: can, could, may", "Дозвіл: can, could, may", ["nika", "amir"],
   [[1, "Как вежливо спросить разрешения?", "Як ввічливо попросити дозволу?"],
    [0, "Can I …? — просто, Could I …? — вежливее, May I …? — очень вежливо.", "Can I …? — просто, Could I …? — ввічливіше, May I …? — дуже ввічливо.", "*Can I* open the window? *Could I* use your phone? *May I* come in?"],
    [0, "Отвечаем can, не could.", "Відповідаємо can, не could.", "— Could I sit here? — Yes, of course you *can*."],
    [1, "А в прошлом или будущем?", "А в минулому чи майбутньому?"],
    [0, "be allowed to: was allowed to, will be allowed to. Запрет — can't, mustn't, not allowed.", "be allowed to: was allowed to, will be allowed to. Заборона — can't, mustn't, not allowed.", "We *weren't allowed to* use phones. You *can't* park here."]],
   [["{просьба||прохання}", "Can I …? · Could I …? · May I …?"], ["{ответ||відповідь}", "Yes, you can. · Sure. · No, I'm afraid you can't."],
    ["{разрешено||дозволено}", "You can … · You're allowed to … · You may …"], ["{запрещено||заборонено}", "You can't … · You mustn't … · You aren't allowed to …"],
    ["{прошлое||минуле}", "could · was allowed to · wasn't allowed to"], ["{будущее||майбутнє}", "will be allowed to"],
    ["Do you mind if …?", "Do you mind if I open the window? — No, go ahead."]],
   [["___ I use your pen?", ["May", "Must", "Will"], 0, "просьба о разрешении → May I", "прохання про дозвіл → May I"],
    ["— Could I leave early? — Yes, you ___.", ["could", "can", "may to"], 1, "ответ — can", "відповідь — can"],
    ["Last year we ___ wear jeans to school.", ["weren't allowed to", "didn't allowed", "can't"], 0, "прошлое → weren't allowed to", "минуле → weren't allowed to"],
    ["Next year you'll ___ drive.", ["can", "be allowed to", "may"], 1, "после will → be allowed to", "після will → be allowed to"],
    ["Do you mind if I ___ here?", ["sit", "sat", "to sit"], 0, "Do you mind if I + Present", "Do you mind if I + Present"]]),

 T("so_such", "B1", "so nice · such a nice day · so … that", "so и such: так, такой", "so і such: так, такий", ["rosa", "igor"],
   [[1, "«So nice day» или «such a nice day»?", "«So nice day» чи «such a nice day»?"],
    [0, "so — перед прилагательным без существительного; such — перед существительным.", "so — перед прикметником без іменника; such — перед іменником.", "It's *so* nice. It's *such* a nice day."],
    [0, "such a + единственное число, such + множественное или неисчисляемое.", "such a + однина, such + множина або незлічуване.", "*such a* good film, *such* good films, *such* nice weather"],
    [1, "А «так много»?", "А «так багато»?"],
    [0, "so much / so many, а для результата — so / such … that.", "so much / so many, а для результату — so / such … that.", "I have *so many* friends. It was *so* cold *that* we stayed in."]],
   [["so + Adj. / Adv.", "so nice · so quickly · It was so cold."], ["such a + Adj. + {сущ.||ім.}", "such a nice day · such an old car"],
    ["such + {мн. / неисч.||мн. / незлічув.}", "such nice people · such good weather"], ["so much · so many", "so much money · so many people"],
    ["so / such … that", "It was so hot that … · It was such a hot day that …"], ["{ошибки||помилки}", "so a nice day ✗ · such nice ✗"]],
   [["It's ___ a beautiful city!", ["so", "such", "very"], 1, "перед a + сущ. → such", "перед a + ім. → such"],
    ["The film was ___ boring.", ["so", "such", "such a"], 0, "прилагательное без сущ. → so", "прикметник без ім. → so"],
    ["They are ___ nice people.", ["so", "such", "such a"], 1, "мн. ч. → such без a", "множина → such без a"],
    ["There were ___ many people at the party.", ["so", "such", "such a"], 0, "many → so many", "many → so many"],
    ["It was ___ cold that we stayed at home.", ["such", "so", "such a"], 1, "so + прил. … that", "so + прикм. … that"]]),

 T("purpose", "B1", "to buy · for bread · so that you can", "Цель: to, for, so that", "Мета: to, for, so that", ["vitya", "nika"],
   [[1, "Как сказать «я пошёл в магазин, чтобы купить хлеб»?", "Як сказати «я пішов у магазин, щоб купити хліб»?"],
    [0, "Просто to + глагол. «For buy» — ошибка.", "Просто to + дієслово. «For buy» — помилка.", "I went to the shop *to buy* bread."],
    [0, "for + существительное: «за чем?»", "for + іменник: «по що?»", "I went to the shop *for* bread. This knife is *for* cutting bread."],
    [1, "А если цель — для другого человека?", "А якщо мета — для іншої людини?"],
    [0, "so that + подлежащее + can / could / will / would.", "so that + підмет + can / could / will / would.", "I'll speak slowly *so that* you *can* understand."]],
   [["to + verb", "I came to see you."], ["in order to · so as to", "in order to save time ({официальнее||офіційніше})"],
    ["so as not to", "I left early so as not to be late."], ["for + noun", "for bread · for a walk · What for?"],
    ["for + -ing", "{назначение вещи||призначення речі}: a knife for cutting"], ["so that + can / could", "so that you can understand · so that he could find it"]],
   [["I'm saving money ___ a new car.", ["to buy", "for buy", "for buying"], 0, "цель-действие → to + глагол", "мета-дія → to + дієслово"],
    ["We went out ___ a walk.", ["to", "for", "so that"], 1, "for + сущ.", "for + ім."],
    ["Write it down ___ you don't forget.", ["to", "so that", "for"], 1, "часть с подлежащим → so that", "частина з підметом → so that"],
    ["He whispered ___ wake the baby.", ["not to", "so as not to", "for not"], 1, "чтобы не → so as not to", "щоб не → so as not to"],
    ["This brush is ___ cleaning shoes.", ["to", "for", "in order"], 1, "назначение предмета → for + -ing", "призначення предмета → for + -ing"]]),

 T("contrast", "B1", "although · despite · in spite of · however", "Уступка: although, despite, however", "Допуст: although, despite, however", ["amir", "lyuda"],
   [[1, "«Despite it was raining» — так можно?", "«Despite it was raining» — так можна?"],
    [0, "Нет. although / even though + подлежащее и глагол.", "Ні. although / even though + підмет і дієслово.", "*Although it was raining*, we went out."],
    [0, "despite / in spite of + существительное или -ing.", "despite / in spite of + іменник або -ing.", "*Despite the rain*, we went out. *In spite of feeling* tired, she worked."],
    [1, "А however?", "А however?"],
    [0, "however — новое предложение, после него запятая.", "however — нове речення, після нього кома.", "It was raining. *However*, we went out."]],
   [["although · even though + S + V", "Although it was cold, … · Even though I was tired, …"], ["though", "{в конце — разговорно||у кінці — розмовно}: It was cold, though."],
    ["despite + noun / -ing", "despite the rain · despite being tired"], ["in spite of + noun / -ing", "in spite of the rain · in spite of being tired"],
    ["despite the fact that", "despite the fact that it rained"], ["However, …", "It rained. However, we went out."]],
   [["___ the rain, we played football.", ["Although", "Despite", "However"], 1, "+ сущ. → despite", "+ ім. → despite"],
    ["___ it was late, he kept working.", ["Although", "Despite", "In spite of"], 0, "+ подлежащее + глагол → although", "+ підмет + дієслово → although"],
    ["In spite ___ the traffic, we arrived on time.", ["at", "of", "that"], 1, "in spite of", "in spite of"],
    ["She passed the exam despite ___ ill.", ["she was", "being", "be"], 1, "despite + -ing", "despite + -ing"],
    ["The hotel was nice. ___, the food was terrible.", ["Although", "However", "Despite"], 1, "новое предложение → However,", "нове речення → However,"]]),

 T("so_neither", "B1", "So do I. Neither can I.", "Я тоже: So do I, Neither do I", "Я теж: So do I, Neither do I", ["malysh", "danya"],
   [[1, "Как сказать «я тоже» коротко?", "Як сказати «я теж» коротко?"],
    [0, "Согласие с утверждением: So + вспомогательный глагол + I.", "Згода зі ствердженням: So + допоміжне дієслово + I.", "— I like pizza. — *So do I*. — I'm tired. — *So am I*."],
    [0, "С отрицанием: Neither (Nor) + вспомогательный + I.", "Із запереченням: Neither (Nor) + допоміжне + I.", "— I can't swim. — *Neither can I*."],
    [1, "А если я не согласен?", "А якщо я не згоден?"],
    [0, "Тогда просто подлежащее + вспомогательный глагол.", "Тоді просто підмет + допоміжне дієслово.", "— I like jazz. — Oh, *I don't*. — I don't smoke. — *I do*."]],
   [["{я тоже (+)||я теж (+)}", "So am I · So do I · So did I · So can I · So have I"], ["{я тоже не (−)||я теж ні (−)}", "Neither am I · Neither do I · Nor can I · Neither have I"],
    ["{какой глагол||яке дієслово}", "am → am · like → do · liked → did · can → can · will → will"], ["{разговорно||розмовно}", "Me too. · Me neither."],
    ["{не согласен||не згоден}", "I do. · I don't. · I can. · I'm not."], ["{порядок||порядок}", "So do I ✓ · So I do ✗"]],
   [["— I love chocolate. — ___.", ["So I do", "So do I", "Neither do I"], 1, "So + do + I", "So + do + I"],
    ["— I can't drive. — ___.", ["Neither can I", "So can't I", "Neither I can"], 0, "с отрицанием → Neither can I", "із запереченням → Neither can I"],
    ["— I went to bed late. — So ___ I.", ["was", "did", "went"], 1, "Past Simple → did", "Past Simple → did"],
    ["— I've never been to Paris. — ___ have I.", ["So", "Neither", "Either"], 1, "never = отрицание → Neither", "never = заперечення → Neither"],
    ["— I'm hungry. — So ___ I.", ["do", "am", "is"], 1, "be → am", "be → am"]]),

 T("future_perf", "B2", "I'll be flying · I'll have finished", "Будущее: will be doing, will have done", "Майбутнє: will be doing, will have done", ["igor", "rosa"],
   [[1, "Как сказать «завтра в 8 я буду лететь в самолёте»?", "Як сказати «завтра о 8 я летітиму в літаку»?"],
    [0, "Процесс в момент будущего — will be + -ing.", "Процес у момент майбутнього — will be + -ing.", "This time tomorrow I'*ll be flying* to Rome."],
    [0, "А «к восьми я уже закончу» — will have + 3-я форма.", "А «до восьмої я вже закінчу» — will have + 3-тя форма.", "By eight I'*ll have finished*."],
    [1, "А «к лету я буду учить английский уже год»?", "А «до літа я вчитиму англійську вже рік»?"],
    [0, "will have been + -ing — длительность до момента в будущем.", "will have been + -ing — тривалість до моменту в майбутньому.", "By summer I'*ll have been learning* English for a year."]],
   [["will be + -ing", "{в процессе в момент будущего||у процесі в момент майбутнього}: at 8 tomorrow"], ["will have + V3", "{закончено к моменту||завершено до моменту}: by Friday"],
    ["will have been + -ing", "{длится до момента||триває до моменту}: for two years by …"], ["by the time + Present", "by the time you arrive ({не will||не will})"],
    ["Will you be …ing?", "{вежливый вопрос о планах||ввічливе питання про плани}"], ["by ≠ until", "by Monday ({не позже||не пізніше}) · until Monday ({до||до})"]],
   [["Don't call at 9 — I'll ___ dinner.", ["have", "be having", "have had"], 1, "процесс в момент → will be + -ing", "процес у момент → will be + -ing"],
    ["By 2030 they ___ the new bridge.", ["will build", "will have built", "will be build"], 1, "к моменту → will have + V3", "до моменту → will have + V3"],
    ["By the time you ___, I'll have cooked dinner.", ["will arrive", "arrive", "arrived"], 1, "после by the time → Present", "після by the time → Present"],
    ["Next month I'll have been ___ here for ten years.", ["work", "working", "worked"], 1, "will have been + -ing", "will have been + -ing"],
    ["___ you be using the car tonight?", ["Will", "Do", "Are"], 0, "вежливый вопрос → Will you be …ing", "ввічливе питання → Will you be …ing"]]),

 T("participle", "C1", "Feeling tired, … · Having finished, … · Built in 1900, …", "Причастные обороты", "Дієприкметникові звороти", ["nika", "vitya"],
   [[1, "Что значит «Feeling tired, she went to bed»?", "Що означає «Feeling tired, she went to bed»?"],
    [0, "Это сокращение: Because she felt tired, … -ing — действие того же подлежащего.", "Це скорочення: Because she felt tired, … -ing — дія того самого підмета.", "*Feeling tired*, she went to bed. *Walking home*, I met Tom."],
    [0, "Если сначала одно, потом другое — Having + 3-я форма.", "Якщо спочатку одне, потім інше — Having + 3-тя форма.", "*Having finished* the report, he went home."],
    [1, "А пассив?", "А пасив?"],
    [0, "3-я форма без being. Главное — подлежащее одно и то же!", "3-тя форма без being. Головне — підмет той самий!", "*Built* in 1900, the house needs repairs. *Asked* about it, he smiled."]],
   [["-ing", "Feeling ill, he stayed home. (= because / when / while)"], ["Having + V3", "Having eaten, we left. ({сначала||спочатку})"],
    ["V3 ({пассив||пасив})", "Made in Italy, the shoes are expensive."], ["Not + -ing", "Not knowing the way, we got lost."],
    ["while / after / before + -ing", "While driving … · After leaving …"], ["{ошибка||помилка}", "Walking home, the rain started. ✗"]],
   [["___ the door, she saw a stranger.", ["Opening", "Opened", "Having opening"], 0, "одновременно → -ing", "одночасно → -ing"],
    ["___ his homework, he went out.", ["Finishing", "Having finished", "Finished"], 1, "сначала одно, потом другое → Having + V3", "спочатку одне, потім інше → Having + V3"],
    ["___ in 1889, the tower is a symbol of Paris.", ["Building", "Built", "Having built"], 1, "пассив → V3", "пасив → V3"],
    ["___ what to say, I kept quiet.", ["Not knowing", "Knowing not", "Don't knowing"], 0, "отрицание → Not + -ing", "заперечення → Not + -ing"],
    ["While ___ to work, I listen to podcasts.", ["drive", "driving", "driven"], 1, "while + -ing", "while + -ing"]]),

 T("cleft", "C1", "It was Tom who … · What I need is …", "Выделение: It was … who, What I need is …", "Виділення: It was … who, What I need is …", ["lyuda", "amir"],
   [[1, "Как подчеркнуть: «именно Том разбил окно»?", "Як підкреслити: «саме Том розбив вікно»?"],
    [0, "It + be + выделенное + who / that + остальное.", "It + be + виділене + who / that + решта.", "*It was Tom who* broke the window."],
    [0, "Можно выделить любую часть: время, место, предмет.", "Можна виділити будь-яку частину: час, місце, предмет.", "*It was in 2010 that* we met. *It's* the price *that* worries me."],
    [1, "А «мне нужен просто отдых»?", "А «мені потрібен просто відпочинок»?"],
    [0, "What + подлежащее + глагол + is: «вот что».", "What + підмет + дієслово + is: «ось що».", "*What I need is* a holiday. *All I want is* some sleep."]],
   [["It is / was … who / that", "It was Anna who called. · It's the noise that I hate."], ["What … is / was", "What I need is a rest. · What happened was …"],
    ["What … do is + verb", "What you should do is call him."], ["All … is", "All I want is peace."],
    ["The reason / place / thing …", "The reason I left is … · The place where we met …"], ["do / did + verb", "I did tell you! · I do like it."]],
   [["It was Maria ___ found the keys.", ["who", "what", "which"], 0, "человек → who (или that)", "людина → who (або that)"],
    ["___ I need is a cup of coffee.", ["That", "What", "Which"], 1, "What … is", "What … is"],
    ["It was in Rome ___ they got married.", ["where", "that", "what"], 1, "It was … that", "It was … that"],
    ["All I want ___ to sleep.", ["are", "is", "do"], 1, "All I want is", "All I want is"],
    ["I ___ lock the door, I'm sure!", ["did", "do did", "was"], 0, "усиление → did + глагол", "підсилення → did + дієслово"]]),
]


NEW_DRILL_EN = {
"adverbs": ([
  ("-ly", "Как? — наречие: прилагательное + -ly: slow → slowly, careful → carefully.", "Як? — прислівник: прикметник + -ly: slow → slowly, careful → carefully."),
  ("easily · gently · basically", "Правописание: -y → -ily, -le → -ly, -ic → -ically, true → truly.", "Правопис: -y → -ily, -le → -ly, -ic → -ically, true → truly."),
  ("good → well", "good — прилагательное, well — наречие: a good singer — she sings well.", "good — прикметник, well — прислівник: a good singer — she sings well."),
  ("fast · hard · late · early", "Не меняются: fast, hard, late, early. «fastly» не бывает.", "Не змінюються: fast, hard, late, early. «fastly» не буває."),
  ("hardly · lately", "hardly = почти не, lately = в последнее время — совсем другой смысл!", "hardly = майже не, lately = останнім часом — зовсім інший зміст!"),
  ("look happy · smell good", "После be, look (выглядеть), feel, seem, sound, smell, taste, get — прилагательное; look at (смотреть) — наречие.", "Після be, look (виглядати), feel, seem, sound, smell, taste, get — прикметник; look at (дивитися) — прислівник."),
  ("friendly · lovely", "friendly, lovely, lonely, ugly — прилагательные; наречия от них нет: in a friendly way.", "friendly, lovely, lonely, ugly — прикметники; прислівника від них немає: in a friendly way."),
  ("really good · fast enough", "Наречие перед прилагательным: really good, extremely fast; enough — после: old enough.", "Прислівник перед прикметником: really good, extremely fast; enough — після: old enough.")], """
g|He answered the question ___.|quickly|quick|0
g|Please speak ___, I don't understand.|slowly|slow|0
g|She closed the door ___.|quietly|quiet|0
e|He drives very careful.|careful|carefully|0
x|{Где правильно?||Де правильно?}|She sings beautifully.;She sings beautiful.;He spoke angrily.;He spoke angry.|0,2|0
t|He is a very careful driver.|{Скажи с drives||Скажи з drives}|He drives very carefully.|0
u|{Он говорит очень тихо.||Він говорить дуже тихо.}|He speaks very quietly.;He talks very quietly.|0
g|I passed the test ___.|easily|easy|1
g|The baby smiled ___.|happily|happy|1
g|Hold the cat ___.|gently|gentle|1
e|We won the game easyly.|easyly|easily|1
s|-ly;-ily;-ically|slow:0;easy:1;basic:2;bad:0;lucky:1;automatic:2;angry:1|1
p|{наречие||прислівник}|quick=quickly;happy=happily;gentle=gently;basic=basically;true=truly|1
g|She is a ___ cook.|good|—|2
g|She cooks very ___.|well|good|2
g|Did you sleep ___?|well|good|2
e|He plays the guitar very good.|good|well|2
m|You speak English well.|You speak English good.|1|2
d|How did the interview go?|It went well.;It went good.;It went goodly.|0|2
g|He drives too ___.|fast|fast|3
g|She worked ___ all week.|hard|hard|3
g|The bus came ___ again.|late|late|3
e|He runs very fastly.|fastly|fast|3
e|I got up earlily.|earlily|early|3
x|{Где правильно?||Де правильно?}|He runs fast.;He runs fastly.;She arrived late.;She arrived lately.;They work hard.|0,2,4|3
g|I'm so tired, I can ___ keep my eyes open.|hardly|hard|4
g|Have you seen any good films ___?|lately|late|4
e|She tried hardly but failed.|hardly|hard|4
e|He came home lately last night.|lately|late|4
q|hard={усердно||старанно};hardly={почти не||майже не};late={поздно||пізно};lately={в последнее время||останнім часом}|4
d|{Он почти не работает.||Він майже не працює.}|He hardly works.;He works hard.;He works hardly.|0|4
g|You look ___. Are you OK?|tired|tired|5
g|This soup tastes ___.|delicious|delicious|5
g|Your idea sounds ___.|great/good|—|5
e|She looks beautifully in that dress.|beautifully|beautiful|5
e|The cake smells wonderfully.|wonderfully|wonderful|5
m|He looked angry.|He looked angrily at me.|12|5
u|{Ты выглядишь усталым.||Ти виглядаєш втомленим.}|You look tired.|5
g|She smiled at me in a ___ way.|friendly|friend|6
e|He smiled at me friendlily.|friendlily|in a friendly way|6
x|{Какие слова — прилагательные, хоть и на -ly?||Які слова — прикметники, хоч і на -ly?}|friendly;lovely;quickly;lonely;slowly;ugly|0,1,3,5|6
m|What a lovely day!|She sings lovely.|1|6
g|The test was ___ easy.|really|real|7
g|He didn't run fast ___ to catch the bus.|enough|—|7
o|She speaks|English extremely well.|7
e|It was real good.|real|really|7
k|You aren't old to drive.|enough|3|7"""),

"make_do": ([
  ("make = create", "make — создать, приготовить: make a cake, make tea, make a dress.", "make — створити, приготувати: make a cake, make tea, make a dress."),
  ("make a mistake · a decision", "make + mistake, decision, choice, plan, effort, money, friends, noise, a phone call.", "make + mistake, decision, choice, plan, effort, money, friends, noise, a phone call."),
  ("do = activity · work", "do — работа, задача, занятие: do homework, do sport, do yoga.", "do — робота, завдання, заняття: do homework, do sport, do yoga."),
  ("do the dishes · make the bed", "Домашние дела: do the dishes, the laundry, the cleaning, housework — но make the bed!", "Хатні справи: do the dishes, the laundry, the cleaning, housework — але make the bed!"),
  ("do a favor · do your best", "do + a favor, your best, business, damage, good, harm.", "do + a favor, your best, business, damage, good, harm."),
  ("do something · What do you do?", "С something, nothing, anything, what — do: What are you doing?", "З something, nothing, anything, what — do: What are you doing?"),
  ("make me laugh", "make + человек + глагол без to: It makes me laugh.", "make + людина + дієслово без to: It makes me laugh.")], """
g|I'll ___ some coffee. Do you want some?|make|—|0
g|She ___ a beautiful dress for her daughter.|made|make|0
g|Mom is ___ dinner in the kitchen.|making|make|0
e|Let's do a sandwich for lunch.|do|make|0
u|{Я приготовлю чай.||Я зроблю чай.}|I'll make tea.;I'll make some tea.;I will make tea.;I will make some tea.|0
g|Don't worry, everybody ___ mistakes.|makes|make|1
g|We have to ___ a decision today.|make|—|1
g|Please don't ___ so much noise!|make|—|1
e|I did a big mistake.|did|made|1
x|{Что идёт с make?||Що йде з make?}|a mistake;homework;a decision;money;the dishes;friends|0,2,3,5|1
s|make;do|a mistake:0;homework:1;a decision:0;sport:1;a noise:0;the shopping:1;a phone call:0;an exercise:1|1
g|Have you ___ your homework?|done|do|2
g|I ___ yoga every morning.|do|—|2
g|What sport do you ___?|do/play|—|2
e|I make my homework after school.|make|do|2
d|What are you doing tonight?|I'm doing my homework.;I'm making my homework.;I make my homework.|0|2
g|Who's going to ___ the dishes?|do|—|3
g|I ___ the laundry on Saturdays.|do|—|3
g|Please ___ your bed before school.|make|—|3
e|Can you do the bed, please?|do|make|3
m|I need to do the cleaning.|I need to make the cleaning.|1|3
s|make;do|the bed:0;the dishes:1;the laundry:1;the ironing:1;dinner:0;the shopping:1;a mess:0|3
g|Could you ___ me a favor?|do|—|4
g|Don't worry, just ___ your best.|do|—|4
g|The storm ___ a lot of damage.|did|do|4
e|Can you make me a favor?|make|do|4
u|{Сделай всё, что можешь!||Зроби все, що можеш!}|Do your best!|4
g|What are you ___? — Nothing.|doing|do|5
g|We have to ___ something about this problem.|do|—|5
g|What do you ___? — I'm a nurse.|do|—|5
e|Don't just stand there, make something!|make|do|5
d|What do you do?|I'm a teacher.;I'm teaching now.;I do a teacher.|0|5
g|This film always makes me ___.|cry|crying|6
g|The teacher made us ___ the test again.|write/take/do|—|6
e|He made me to wait for an hour.|to|—|6
m|She made him laugh.|She made him to laugh.|1|6
u|{Эта песня делает нас счастливыми.||Ця пісня робить нас щасливими.}|This song makes us happy.|6
t|I laughed because of his joke.|{Скажи: His joke made …||Скажи: His joke made …}|His joke made me laugh.|6"""),

"permission": ([
  ("Can I …?", "Can I …? — обычная просьба о разрешении.", "Can I …? — звичайне прохання про дозвіл."),
  ("Could I …? · May I …?", "Could I …? — вежливее; May I …? — очень вежливо, официально.", "Could I …? — ввічливіше; May I …? — дуже ввічливо, офіційно."),
  ("Yes, you can.", "Отвечаем can / can't (не could): Yes, you can. No, you can't.", "Відповідаємо can / can't (не could): Yes, you can. No, you can't."),
  ("can't · mustn't · not allowed", "Запрет: can't, mustn't, aren't allowed to.", "Заборона: can't, mustn't, aren't allowed to."),
  ("be allowed to", "be allowed to — разрешено правилом: Are we allowed to …?", "be allowed to — дозволено правилом: Are we allowed to …?"),
  ("could · was allowed to", "Прошлое: could (вообще), was / wasn't allowed to.", "Минуле: could (загалом), was / wasn't allowed to."),
  ("will be allowed to", "Будущее и после других глаголов: will be allowed to (не «will can»).", "Майбутнє і після інших дієслів: will be allowed to (не «will can»)."),
  ("Do you mind if I …?", "Do you mind if I …? — «No» значит «можно»: No, not at all. / Go ahead.", "Do you mind if I …? — «No» означає «можна»: No, not at all. / Go ahead.")], """
g|___ I open the window? It's hot.|Can/Could/May|—|0
g|Mom, ___ I go to the park?|can/may|—|0
o|Can|I have some water, please?|0
e|Can I to come in?|to|—|0
u|{Можно мне взять твою ручку?||Можна мені взяти твою ручку?}|Can I take your pen?;Can I borrow your pen?;Could I borrow your pen?;May I borrow your pen?;Can I use your pen?;Could I take your pen?;May I take your pen?;Could I use your pen?;May I use your pen?|0
g|Excuse me, ___ I come in?|may|very polite|1
g|___ I ask you a question, please?|Could/May|polite|1
d|{Ты на собеседовании и хочешь сесть.||Ти на співбесіді й хочеш сісти.}|May I sit down?;Can I sitting down?;I may sit down?|0|1
m|May I use your phone?|May I to use your phone?|1|1
x|{Где вежливая просьба?||Де ввічливе прохання?}|Could I use your phone?;May I use your phone?;Could I using your phone?;May I to use your phone?|0,1|1
g|— Could I borrow your car? — Yes, of course you ___.|can|—|2
g|— Can I go out tonight? — No, you ___.|can't|—|2
e|— Could I sit here? — Yes, you could.|could|can|2
d|Can I take a photo here?|Sure, you can.;Sure, you could.;Sure, you can to.|0|2
g|You ___ smoke here. It's a hospital.|can't/mustn't|—|3
g|Students ___ allowed to use phones in class.|aren't|—|3
e|You can't to park here.|to|—|3
x|{Где запрет?||Де заборона?}|You can't park here.;You mustn't park here.;You don't have to park here.;You aren't allowed to park here.|0,1,3|3
u|{Здесь нельзя курить.||Тут не можна курити.}|You can't smoke here.;You mustn't smoke here.;You aren't allowed to smoke here.;You are not allowed to smoke here.;Smoking isn't allowed here.|3
g|Are we ___ to use a dictionary in the test?|allowed|allow|4
g|You're not allowed ___ eat in the library.|to|—|4
e|Are we allow to bring food?|allow|allowed|4
o|Are|we allowed to take photos?|4
t|You can't take photos here.|{Скажи с allowed||Скажи з allowed}|You aren't allowed to take photos here.;You're not allowed to take photos here.;You are not allowed to take photos here.|4
g|When I was a child, I ___ stay up late on Fridays.|could/was allowed to|—|5
g|Yesterday I ___ allowed to leave work early.|was|—|5
e|When I was young, I can stay out late.|can|could|5
x|{Где правильно?||Де правильно?}|We weren't allowed to talk.;We didn't allowed to talk.;We couldn't talk in class.;We wasn't allowed to talk.|0,2|5
g|Next year you will ___ to vote.|be allowed|—|6
g|I hope I'll ___ allowed to go to the party.|be|—|6
e|Next year we will can travel.|can|be allowed to|6
t|You can drive when you are 18.|{Скажи с will be allowed to||Скажи з will be allowed to}|You will be allowed to drive when you are 18.;You'll be allowed to drive when you're 18.;You'll be allowed to drive when you are 18.;You will be allowed to drive when you're 18.|6
m|I'd like to be allowed to choose.|I'd like to can choose.|1|6
g|Do you mind ___ I open the window?|if|—|7
g|Do you mind if I ___ your phone?|use|—|7
d|Do you mind if I sit here?|No, not at all.;Yes, sit down.;Yes, I don't mind.|0|7
e|Do you mind if I used your car?|used|use|7
u|{Ничего, если я закрою окно?||Нічого, якщо я зачиню вікно?}|Do you mind if I close the window?|7"""),

"so_such": ([
  ("so + adjective", "so + прилагательное или наречие (без существительного): so tired, so fast.", "so + прикметник або прислівник (без іменника): so tired, so fast."),
  ("such a + noun", "such a / an + (прилагательное) + существительное в ед. ч.: such a nice day.", "such a / an + (прикметник) + іменник в однині: such a nice day."),
  ("such + plural / uncountable", "Множественное и неисчисляемое — без a: such nice people, such good weather.", "Множина і незлічуване — без a: such nice people, such good weather."),
  ("so much · so many", "so much + неисчисляемое, so many + мн. ч.; such a lot of — тоже «так много».", "so much + незлічуване, so many + множина; such a lot of — теж «так багато»."),
  ("so … that · such … that", "Результат: so + прилагательное + that …; such (a) + существительное + that ….", "Результат: so + прикметник + that …; such (a) + іменник + that …."),
  ("so ↔ such", "Один смысл, два способа: The day is so nice = It's such a nice day.", "Один зміст, два способи: The day is so nice = It's such a nice day.")], """
g|I'm ___ tired. I need to sleep.|so|—|0
g|Why are you driving ___ fast?|so|—|0
e|The weather is such nice today.|such|so|0
m|You're so kind!|You're such kind!|1|0
u|{Здесь так шумно!||Тут так гамірно!}|It's so noisy here!;It is so noisy here!|0
g|It was ___ a long day.|such|—|1
g|She has such ___ amazing voice!|an|—|1
g|He is ___ good teacher.|such a|—|1
e|It's so a beautiful house!|so|such|1
k|You're such good friend!|a|2|1
u|{Это такая хорошая идея!||Це така гарна ідея!}|It's such a good idea!;That's such a good idea!;It is such a good idea!;That is such a good idea!|1
g|They're ___ lovely children.|such|—|2
g|We had ___ terrible weather on holiday.|such|—|2
e|They are such a nice people.|a|—|2
x|{Где правильно?||Де правильно?}|such good weather;such a good weather;such nice shoes;such a nice shoes;such a nice shoe|0,2,4|2
s|such a;such|day:0;people:1;car:0;weather:1;ideas:1;idea:0;advice:1|2
g|There are ___ many cars in the city.|so|—|3
g|I've never seen ___ much snow!|so|—|3
g|We had ___ a lot of fun!|such|—|3
e|I have so much friends.|much|many|3
e|Don't eat such many sweets!|such|so|3
m|There was so much traffic.|There was so many traffic.|1|3
g|The coffee was so hot ___ I couldn't drink it.|that|—|4
g|It was ___ a funny film that we laughed all the time.|such|—|4
g|He spoke ___ quickly that nobody understood.|so|—|4
o|It was such a nice day|that we went to the beach.|4
t|It was very cold. We stayed at home.|{Соедини: so … that||З'єднай: so … that}|It was so cold that we stayed at home.;It was so cold we stayed at home.|4
d|Why didn't you sleep?|The music was so loud that I couldn't sleep.;The music was such loud that I couldn't sleep.;The music was so loud as I couldn't sleep.|0|4
t|The day is so nice.|{Скажи с such||Скажи з such}|It's such a nice day.;It is such a nice day.|5
t|The people here are so friendly.|{Скажи с such||Скажи з such}|They're such friendly people.;They are such friendly people.|5
t|It was such a boring film.|{Скажи с so||Скажи з so}|The film was so boring.|5
x|{Где правильно?||Де правильно?}|It's such a hot day.;It's so hot day.;The day is so hot.;It's such hot day.|0,2|5"""),

"purpose": ([
  ("to + verb", "Цель — to + глагол: I came to help. «for help» — если это действие, нельзя.", "Мета — to + дієслово: I came to help. «for help» — якщо це дія, не можна."),
  ("in order to · so as to", "Официальнее: in order to, so as to.", "Офіційніше: in order to, so as to."),
  ("so as not to", "Отрицание: so as not to, in order not to.", "Заперечення: so as not to, in order not to."),
  ("for + noun", "for + существительное: go out for a pizza, What for?", "for + іменник: go out for a pizza, What for?"),
  ("for + -ing", "Назначение предмета: a knife for cutting bread.", "Призначення предмета: a knife for cutting bread."),
  ("so that + can / could", "so that + подлежащее + can / will (сейчас), could / would (прошлое).", "so that + підмет + can / will (зараз), could / would (минуле)."),
  ("so that ↔ to", "Если подлежащее другое — только so that: I gave him a map so that he could find it.", "Якщо підмет інший — тільки so that: I gave him a map so that he could find it.")], """
g|I went to the bank ___ get some money.|to|—|0
g|She called me ___ say thank you.|to|—|0
e|I came here for learn English.|for|to|0
m|I'm learning English to get a better job.|I'm learning English for getting a better job.|1|0
d|Why did you go to the post office?|To send a parcel.;For send a parcel.;For to send a parcel.|0|0
u|{Мы пришли, чтобы помочь.||Ми прийшли, щоб допомогти.}|We came to help.;We've come to help.;We have come to help.|0
g|We left early in ___ to catch the train.|order|—|1
g|He works two jobs ___ as to pay his rent.|so|—|1
o|In order to save money,|we cook at home.|1
t|We took a taxi to save time.|{Скажи с in order to||Скажи з in order to}|We took a taxi in order to save time.|1
x|{Где правильно?||Де правильно?}|in order to win;in order win;so as to win;so as win;to win|0,2,4|1
g|I walked quietly so as ___ to wake anyone.|not|—|2
g|Take a map in order not ___ get lost.|to|—|2
e|Speak quietly so as not wake the baby.|wake|to wake|2
k|I'll set an alarm so as to oversleep.|not|6|2
u|{Запиши это, чтобы не забыть.||Запиши це, щоб не забути.}|Write it down so as not to forget.;Write it down so as not to forget it.;Write it down so that you don't forget.;Write it down so that you don't forget it.;Write it down so you don't forget.;Write it down in order not to forget.|2
g|Let's go out ___ a pizza.|for|—|3
g|— I need a hammer. — What ___?|for|—|3
e|Let's stop at the café to a coffee.|to|for|3
s|to;for|a walk:1;buy bread:0;a drink:1;see a doctor:0;lunch:1;relax:0|3
g|This machine is ___ making coffee.|for|—|4
g|Scissors are for ___ paper.|cutting|cut|4
e|This knife is for cut bread.|cut|cutting|4
m|This app is for learning words.|This app is for learn words.|1|4
x|{Где назначение предмета (for + -ing)?||Де призначення предмета (for + -ing)?}|a bag for carrying books;a cloth for cleaning glasses;I went out for buying milk;a pan for frying eggs|0,1,3|4
g|Speak louder so that everyone ___ hear you.|can|—|5
g|I gave him my number so that he ___ call me.|could|can|5
g|Turn off the TV so that the kids ___ sleep.|can|—|5
o|I'll repeat it|so that you can remember it.|5
e|She saved money so that she can buy a car last year.|can|could|5
t|I'll write it down. Then I won't forget it.|{Соедини через so that||З'єднай через so that}|I'll write it down so that I won't forget it.;I'll write it down so that I don't forget it.;I'll write it down so I won't forget it.;I'll write it down so I don't forget it.|5
g|I'll leave the key under the mat ___ you can get in.|so that|—|6
e|I opened the window to the room could get some air.|to|so that|6
m|I'll explain it again so that you understand.|I'll explain it again to you understand.|1|6
s|to;so that|I called him … invite him.:0;I called him … he could come.:1;We hurried … catch the bus.:0;We hurried … the kids wouldn't wait.:1|6
u|{Мы дали ему карту, чтобы он не заблудился.||Ми дали йому карту, щоб він не заблукав.}|We gave him a map so that he wouldn't get lost.;We gave him a map so he wouldn't get lost.;We gave him a map so that he didn't get lost.|6"""),

"contrast": ([
  ("although + clause", "although / even though + подлежащее + глагол.", "although / even though + підмет + дієслово."),
  ("even though · though", "even though — сильнее; though — можно в конце разговорной фразы.", "even though — сильніше; though — можна в кінці розмовної фрази."),
  ("despite + noun", "despite + существительное — без of!", "despite + іменник — без of!"),
  ("in spite of", "in spite of + существительное — с of.", "in spite of + іменник — з of."),
  ("despite being · despite the fact that", "despite / in spite of + -ing; или despite the fact that + предложение.", "despite / in spite of + -ing; або despite the fact that + речення."),
  ("However, …", "however — в начале нового предложения с запятой или в середине: The food, however, was bad.", "however — на початку нового речення з комою або в середині: The food, however, was bad."),
  ("although ↔ but", "although и but вместе не ставятся: Although it rained, we went (без but).", "although і but разом не ставляться: Although it rained, we went (без but).")], """
g|___ he's rich, he isn't happy.|Although/Even though/Though|—|0
o|Although it was cold,|we went swimming.|0
e|Despite it was cold, we went swimming.|Despite|Although|0
t|It was late. We went for a walk.|{Соедини через although||З'єднай через although}|Although it was late, we went for a walk.;We went for a walk although it was late.;We went for a walk, although it was late.|0
u|{Хотя было поздно, мы продолжили.||Хоча було пізно, ми продовжили.}|Although it was late, we continued.;Although it was late, we carried on.;Even though it was late, we continued.;Even though it was late, we carried on.;Although it was late, we kept going.|0
g|___ though I was tired, I couldn't sleep.|Even|—|1
g|It was a good film. A bit long, ___.|though|—|1
e|Even although she studied a lot, she failed.|although|though|1
m|Even though it was raining, we had fun.|Even it was raining, we had fun.|1|1
x|{Где правильно?||Де правильно?}|even though it rained;even although it rained;although it rained;it rained, though;though it rained|0,2,3,4|1
g|___ the bad weather, the plane took off.|Despite/In spite of|—|2
e|Despite of the noise, I fell asleep.|of|—|2
k|We enjoyed the trip despite rain.|the|5|2
m|Despite the traffic, we were on time.|Despite of the traffic, we were on time.|1|2
s|although;despite|… the rain:1;… it was raining:0;… her age:1;… she was old:0;… the problems:1;… we had problems:0|2
g|In ___ of the price, I bought it.|spite|—|3
g|In spite ___ his injury, he finished the race.|of|—|3
e|In spite the cold, we had a picnic.|spite|spite of|3
o|In spite of the noise,|the baby slept well.|3
u|{Несмотря на дождь, мы пошли гулять.||Попри дощ, ми пішли гуляти.}|Despite the rain, we went for a walk.;In spite of the rain, we went for a walk.;Despite the rain, we went out.;In spite of the rain, we went out.|3
g|Despite ___ tired, she went to the gym.|being|be|4
g|In spite of ___ hard, he failed the test.|studying|study|4
g|Despite the fact ___ it was expensive, we bought it.|that|—|4
e|Despite be ill, he went to work.|be|being|4
t|Although she was nervous, she gave a great speech.|{Скажи с despite + -ing||Скажи з despite + -ing}|Despite being nervous, she gave a great speech.;In spite of being nervous, she gave a great speech.|4
t|Although it was cold, we went out.|{Скажи с despite the fact that||Скажи з despite the fact that}|Despite the fact that it was cold, we went out.;In spite of the fact that it was cold, we went out.|4
g|The plan was good. ___, it didn't work.|However|—|5
g|The food, ___, was terrible.|however|—|5
m|It was expensive. However, I bought it.|It was expensive, however I bought it.|1|5
o|It was cold. However,|we went to the beach.|5
d|How was the hotel?|It was nice. However, it was far from the beach.;It was nice. Despite, it was far from the beach.;It was nice. Although, it was far from the beach.|0|5
e|Although it was raining, but we played tennis.|but|—|6
e|Although he is young, but he is very wise.|but|—|6
m|Although I called, she didn't answer.|Although I called, but she didn't answer.|1|6
t|I called her, but she didn't answer.|{Скажи с although||Скажи з although}|Although I called her, she didn't answer.|6
x|{Где правильно?||Де правильно?}|Although it was late, we stayed.;Although it was late, but we stayed.;It was late, but we stayed.;But it was late, although we stayed.|0,2|6"""),

"so_neither": ([
  ("So do I", "Согласие с «+»: So + do / does / did + подлежащее.", "Згода з «+»: So + do / does / did + підмет."),
  ("So am I · So can I", "Если во фразе be, can, will, have (Perfect) — повторяем его: So am I, So can I, So have I.", "Якщо у фразі be, can, will, have (Perfect) — повторюємо його: So am I, So can I, So have I."),
  ("So did I · So was I", "Время — как в исходной фразе: liked → So did I; was → So was I.", "Час — як у вихідній фразі: liked → So did I; was → So was I."),
  ("Neither do I", "Согласие с «−»: Neither / Nor + вспомогательный + подлежащее (без not!).", "Згода з «−»: Neither / Nor + допоміжне + підмет (без not!)."),
  ("never → Neither", "never, hardly, nobody — тоже отрицание: — I've never seen it. — Neither have I.", "never, hardly, nobody — теж заперечення: — I've never seen it. — Neither have I."),
  ("So does she", "Не только I: So does my sister. Neither can Tom. …, and so is her sister.", "Не тільки I: So does my sister. Neither can Tom. …, and so is her sister."),
  ("I do · I don't", "Несогласие: подлежащее + вспомогательный: — I like it. — I don't.", "Незгода: підмет + допоміжне: — I like it. — I don't."),
  ("Me too · Me neither", "Разговорно: Me too (= So do I), Me neither (= Neither do I).", "Розмовно: Me too (= So do I), Me neither (= Neither do I).")], """
g|— I like coffee. — So ___ I.|do|—|0
g|— I want to go home. — So ___ I.|do|—|0
m|— I love dogs. — So do I.|— I love dogs. — So I do.|1|0
o|— I live in a flat. —|So do I.|0
d|I enjoy cooking.|So do I.;So am I.;Neither do I.|0|0
g|— I'm cold. — So ___ I.|am|—|1
g|— I can speak French. — So ___ I.|can|—|1
g|— I'll be there at six. — So ___ I.|will|—|1
g|— I've finished. — So ___ I.|have|—|1
e|— I'm tired. — So do I.|do|am|1
s|So am I;So do I;So can I|I'm hungry.:0;I like tea.:1;I can swim.:2;I'm late.:0;I work here.:1;I can cook.:2|1
g|— I went to the concert. — So ___ I.|did|—|2
g|— I was at home all day. — So ___ I.|was|—|2
e|— I saw that film. — So was I.|was|did|2
x|{Что подходит к «I had a great weekend»?||Що підходить до «I had a great weekend»?}|So did I.;So had I.;So do I.;Me too.|0,3|2
d|I passed the exam!|So did I!;So passed I!;So do I!|0|2
g|— I don't eat meat. — Neither ___ I.|do|—|3
g|— I can't swim. — ___ can I.|Neither/Nor|—|3
g|— I wasn't at the party. — Neither ___ I.|was|—|3
e|— We don't have a car. — Neither doesn't my brother.|doesn't|does|3
m|— I didn't sleep well. — Neither did I.|— I didn't sleep well. — So didn't I.|1|3
u|{— Я не люблю пауков. — Я тоже.||— Я не люблю павуків. — Я теж.}|Neither do I.;Nor do I.;Me neither.|3
g|— I've never been to Japan. — ___ have I.|Neither/Nor|—|4
g|— I hardly ever watch TV. — Neither ___ I.|do|—|4
e|— I never drink coffee. — So do I.|So|Neither|4
x|{Что подходит к «I've never tried sushi»?||Що підходить до «I've never tried sushi»?}|Neither have I.;So have I.;Me neither.;Neither I have.|0,2|4
g|— Tom plays chess. — So ___ Anna.|does|—|5
g|— My parents don't drive. — Neither ___ mine.|do|—|5
e|— Lisa can sing. — So can Mark sings.|sings|—|5
t|Anna is a doctor, and her sister is a doctor too.|{Скажи: …, and so …||Скажи: …, and so …}|Anna is a doctor, and so is her sister.|5
o|Anna lives in Kyiv, and|so does her brother.|5
g|— I like horror films. — Really? I ___. They scare me.|don't|—|6
g|— I don't like jazz. — Oh, I ___! It's great.|do|—|6
d|I'm not tired.|I am. I need a break.;So am I.;Neither am I not.|0|6
x|{Ты НЕ согласен с «I love winter».||Ти НЕ згоден з «I love winter».}|I don't.;So do I.;I do not.;Neither do I.|0,2|6
g|— I'm so hungry! — Me ___.|too|—|7
g|— I don't understand this. — Me ___.|neither|—|7
e|— I don't like it. — Me too.|too|neither|7
q|So do I.=Me too.;Neither do I.=Me neither.;I don't.={а я нет||а я ні}|7"""),

"future_perf": ([
  ("will be doing", "Процесс в определённый момент будущего: at 8 tomorrow, this time next week.", "Процес у певний момент майбутнього: at 8 tomorrow, this time next week."),
  ("will have done", "Будет закончено к моменту в будущем: by Friday, by then.", "Буде завершено до моменту в майбутньому: by Friday, by then."),
  ("will have been doing", "Длительность до момента в будущем: for ten years by June.", "Тривалість до моменту в майбутньому: for ten years by June."),
  ("by the time + Present", "После by the time, when, before, after, until — настоящее время, не will.", "Після by the time, when, before, after, until — теперішній час, не will."),
  ("Will you be using …?", "Will you be …ing? — вежливый вопрос о чужих планах.", "Will you be …ing? — ввічливе питання про чужі плани."),
  ("by ↔ until", "by — не позже чем (результат); until — до момента (действие длится).", "by — не пізніше ніж (результат); until — до моменту (дія триває)."),
  ("won't have done", "Отрицание и вопрос: won't have finished, Will you have finished …?", "Заперечення і питання: won't have finished, Will you have finished …?")], """
g|This time next week I'll ___ on a beach.|be lying|lie|0
g|At 10 tomorrow we'll be ___ an exam.|writing/taking|—|0
g|Don't phone at 8 — we'll be ___ dinner.|having|have|0
e|This time tomorrow I'll fly to London.|fly|be flying|0
o|At midnight|we'll be dancing in the street.|0
u|{Завтра в шесть я буду работать.||Завтра о шостій я працюватиму.}|I'll be working at six tomorrow.;I will be working at six tomorrow.;Tomorrow at six I'll be working.;At six tomorrow I'll be working.|0
g|By Friday I'll ___ the report.|have finished|finish|1
g|By 2030 scientists will have ___ a cure.|found|find|1
g|Come at nine. We'll have ___ dinner by then.|finished/had|finish|1
e|By next year I will finish my studies.|finish|have finished|1
t|I'll finish the book before Sunday.|{Скажи с by Sunday и will have||Скажи з by Sunday і will have}|I'll have finished the book by Sunday.;I will have finished the book by Sunday.;By Sunday I'll have finished the book.|1
g|In June I'll have been ___ here for five years.|living|live|2
g|By eight o'clock she'll have ___ studying for ten hours.|been|be|2
e|By May I'll have been work here for a year.|work|working|2
o|Next month|I'll have been teaching for twenty years.|2
u|{К лету я буду учить немецкий уже два года.||До літа я вчитиму німецьку вже два роки.}|By summer I'll have been learning German for two years.;By the summer I'll have been learning German for two years.;By summer I will have been learning German for two years.|2
g|By the time you ___ home, I'll have cleaned the kitchen.|get|—|3
g|I'll call you when I ___ finished.|have|—|3
e|By the time they will come back, we'll have left.|will|—|3
m|By the time he arrives, we'll have eaten.|By the time he will arrive, we'll have eaten.|1|3
x|{Где правильно?||Де правильно?}|when I get home;when I will get home;by the time you arrive;by the time you'll arrive;after we have eaten|0,2,4|3
g|___ you be using your laptop this evening?|Will|—|4
g|Will you be ___ the car tomorrow? I need it.|using/needing|use|4
d|{Хочешь вежливо узнать, будет ли друг дома вечером.||Хочеш ввічливо дізнатися, чи буде друг удома ввечері.}|Will you be staying at home tonight?;Do you stay at home tonight?;Will you staying at home tonight?|0|4
t|Are you going to the shop later?|{Спроси вежливо: Will you be …ing?||Запитай ввічливо: Will you be …ing?}|Will you be going to the shop later?|4
g|Please send the form ___ Monday.|by|—|5
g|I'll be at the office ___ 6 pm, then I'll go home.|until/till|—|5
e|You have to finish the project until Friday.|until|by|5
s|by;until|finish … Friday:0;wait … Friday:1;pay … the 5th:0;stay … Sunday:1;arrive … noon:0|5
g|I'm afraid I ___ have finished by tomorrow.|won't|—|6
g|___ you have finished by five?|Will|—|6
o|Will|you have read the book by Monday?|6
m|They won't have arrived yet.|They won't have arrive yet.|1|6
u|{К пятнице мы не закончим.||До п'ятниці ми не закінчимо.}|We won't have finished by Friday.;We will not have finished by Friday.;By Friday we won't have finished.|6"""),

"participle": ([
  ("-ing = because / when", "-ing-оборот = because / when / as с тем же подлежащим: Feeling tired, she left.", "-ing-зворот = because / when / as з тим самим підметом: Feeling tired, she left."),
  ("Having done", "Сначала одно, потом другое: Having + V3: Having paid, we left.", "Спочатку одне, потім інше: Having + V3: Having paid, we left."),
  ("Built in 1900, …", "Пассивный смысл — V3: Written in English, the book … (= which was written).", "Пасивний зміст — V3: Written in English, the book … (= which was written)."),
  ("Not knowing …", "Отрицание: Not + -ing / Not having + V3 (not — впереди).", "Заперечення: Not + -ing / Not having + V3 (not — попереду)."),
  ("while driving · after leaving", "С союзами: while, when, after, before, since + -ing.", "Зі сполучниками: while, when, after, before, since + -ing."),
  ("same subject!", "Подлежащее оборота = подлежащее главного; иначе ошибка («висящий» оборот).", "Підмет звороту = підмет головного; інакше помилка («висячий» зворот)."),
  ("the man sitting there", "Вместо who / which: the woman sitting there (= who is sitting), a letter written in 1900.", "Замість who / which: the woman sitting there (= who is sitting), a letter written in 1900.")], """
g|___ hungry, I made a sandwich.|Feeling/Being|feel|0
g|___ along the beach, we found a bottle.|Walking|walk|0
t|Because he was tired, he went to bed early.|{Сократи: -ing||Скороти: -ing}|Being tired, he went to bed early.;Feeling tired, he went to bed early.|0
o|Seeing the police,|the thief ran away.|0
u|{Услышав шум, она проснулась.||Почувши шум, вона прокинулася.}|Hearing the noise, she woke up.;Having heard the noise, she woke up.|0
g|___ finished dinner, we watched a film.|Having|—|1
g|Having ___ the email, she called her boss.|read|read|1
e|Having finish the test, he left the room.|finish|finished|1
t|After I had paid the bill, I left.|{Сократи: Having …||Скороти: Having …}|Having paid the bill, I left.|1
m|Having lost my keys, I couldn't get in.|Having losing my keys, I couldn't get in.|1|1
g|___ in 1850, the house is very old.|Built|build|2
g|___ in English, the book is hard for me.|Written|write|2
g|___ by the noise, the baby started crying.|Frightened|frighten|2
e|Making in China, these toys are cheap.|Making|Made|2
x|{Где пассивный смысл (V3)?||Де пасивний зміст (V3)?}|Painted in 1503, the picture is famous.;Painting the wall, he fell.;Shocked by the news, she cried.;Opening the box, I smiled.|0,2|2
g|___ knowing the answer, I said nothing.|Not|—|3
g|Not ___ been told about the change, we arrived late.|having|have|3
m|Not having a car, we walked.|Having not a car, we walked.|1|3
t|Because I didn't know her number, I couldn't call.|{Сократи: Not …||Скороти: Not …}|Not knowing her number, I couldn't call.|3
d|Why didn't you answer?|Not knowing who it was, I didn't pick up.;Knowing not who it was, I didn't pick up.;Don't knowing who it was, I didn't pick up.|0|3
g|While ___ dinner, I burned my finger.|cooking|cook|4
g|After ___ the film, we went for a drink.|seeing/watching|see|4
g|Before ___ the house, check the windows.|leaving|leave|4
e|Since move to London, she has made many friends.|move|moving|4
o|While waiting for the bus,|I read the news.|4
u|{Перед тем как уйти, выключи свет.||Перш ніж піти, вимкни світло.}|Before leaving, turn off the light.;Turn off the light before leaving.;Turn off the light before you leave.;Before you leave, turn off the light.|4
x|{Где правильно (то же подлежащее)?||Де правильно (той самий підмет)?}|Walking home, I saw a fox.;Walking home, the rain started.;Arriving late, we missed the start.;Having eaten, the plates were cleared.|0,2|5
m|Driving to work, I saw an accident.|Driving to work, an accident happened.|1|5
m|Being a doctor, she knows a lot about health.|Being a doctor, health is important to her.|1|5
d|{Какое предложение верное?||Яке речення правильне?}|Looking out of the window, I saw snow.;Looking out of the window, snow was falling.;Looked out of the window, I saw snow.|0|5
s|{правильно||правильно};{ошибка||помилка}|Tired, I went to bed.:0;Opening the door, a dog ran in.:1;Having finished, we left.:0;Reading the letter, tears filled her eyes.:1|5
g|Who's the man ___ next to Anna?|sitting|sit|6
g|I got a letter ___ by my grandfather.|written|write|6
g|Passengers ___ to Rome should go to gate 5.|traveling/travelling|travel|6
t|The girl who is talking to Tom is my sister.|{Сократи: -ing||Скороти: -ing}|The girl talking to Tom is my sister.|6
t|The cars which are made in Germany are expensive.|{Сократи: V3||Скороти: V3}|The cars made in Germany are expensive.|6
e|The woman standed at the door is my aunt.|standed|standing|6"""),

"cleft": ([
  ("It was Tom who …", "It + be + человек + who / that + остальное.", "It + be + людина + who / that + решта."),
  ("It was in 2010 that …", "Время, место, предмет — It + be + … + that (не where / when).", "Час, місце, предмет — It + be + … + that (не where / when)."),
  ("What I need is …", "What + подлежащее + глагол + is / was + выделенное.", "What + підмет + дієслово + is / was + виділене."),
  ("What you should do is …", "Выделяем действие: What … do is / was (to) + глагол: What I did was call the police.", "Виділяємо дію: What … do is / was (to) + дієслово: What I did was call the police."),
  ("All I want is …", "All … is = только, всего лишь: All I need is love. (не «All what»)", "All … is = тільки, лише: All I need is love. (не «All what»)"),
  ("The reason why … is …", "The thing / reason / place / person … is …: The reason I came is to help.", "The thing / reason / place / person … is …: The reason I came is to help."),
  ("I do like it", "Усиление: do / does / did + инфинитив: I did call you!", "Підсилення: do / does / did + інфінітив: I did call you!"),
  ("It's the kids who make …", "Глагол после who согласуется с выделенным: It's my sisters who live …", "Дієслово після who узгоджується з виділеним: It's my sisters who live …")], """
g|It was my brother ___ told me the news.|who/that|—|0
g|It ___ Shakespeare who wrote Hamlet.|was|—|0
t|Tom broke the window.|{Выдели Tom: It was …||Виділи Tom: It was …}|It was Tom who broke the window.;It was Tom that broke the window.|0
e|It was Anna which called you.|which|who|0
o|It was my grandmother|who taught me to cook.|0
u|{Именно Олег мне помог.||Саме Олег мені допоміг.}|It was Oleh who helped me.;It was Oleg who helped me.;It was Oleh that helped me.;It was Oleg that helped me.|0
g|It was in 2015 ___ we moved to Berlin.|that|—|1
g|It's the price ___ worries me.|that|—|1
e|It was in Paris where they met.|where|that|1
t|We met in Kyiv.|{Выдели место: It was in …||Виділи місце: It was in …}|It was in Kyiv that we met.|1
x|{Где правильно?||Де правильно?}|It was on Monday that I saw her.;It was on Monday when I saw her that.;It's the noise that annoys me.;It's the noise what annoys me.|0,2|1
g|___ I need is a long holiday.|What|—|2
g|What he said ___ completely wrong.|was|—|2
g|What I don't understand ___ why she left.|is|—|2
e|That I like about her is her smile.|That|What|2
t|I need a coffee.|{Выдели: What I need …||Виділи: What I need …}|What I need is a coffee.|2
m|What surprised me was his age.|What surprised me were his age.|1|2
g|What you should do ___ call her.|is|—|3
g|What I did ___ phone the police.|was|—|3
o|What we need to do|is find a solution.|3
t|You should talk to your boss.|{Выдели: What you should do …||Виділи: What you should do …}|What you should do is talk to your boss.;What you should do is to talk to your boss.|3
u|{Что мы сделали — так это позвонили маме.||Що ми зробили — то це подзвонили мамі.}|What we did was call Mom.;What we did was call our mom.;What we did was to call our mom.;What we did was call our mum.;What we did was call Mum.|3
g|All I want ___ a quiet evening.|is|—|4
g|___ I did was ask a question!|All|—|4
e|All what I need is some sleep.|what|—|4
u|{Всё, что мне нужно, — это ты.||Усе, що мені потрібно, — це ти.}|All I need is you.|4
d|Do you want anything for your birthday?|All I want is a day off.;All I want are a day off.;All what I want is a day off.|0|4
g|The reason ___ I called is to say sorry.|why/that|—|5
g|The place ___ we met is now a café.|where|—|5
g|The thing I like most ___ the quiet.|is|—|5
o|The reason I'm late|is that I missed the bus.|5
x|{Где правильно?||Де правильно?}|The person I trust most is my sister.;The person who I trust most is my sister.;The person what I trust most is my sister.;The person I trust most are my sister.|0,1|5
g|I ___ lock the door — I remember it!|did|—|6
g|She ___ look tired today.|does|—|6
e|I did called you, but you didn't answer.|called|call|6
m|I do like your new haircut!|I do likes your new haircut!|1|6
t|I told you about it!|{Усиль: did||Підсиль: did}|I did tell you about it!|6
g|It's the children who ___ the most noise.|make|—|7
g|It ___ my parents who paid for the trip.|was|—|7
e|It's my sisters who lives in Canada.|lives|live|7
e|It's the neighbors who is always shouting.|is|are|7
m|It was the students who were late.|It was the students who was late.|1|7"""),
}


# --- вторая партия (02.12, вечер) ---
NEW_EN += [
 T("questions", "A2", "Who called? · Who did you call? · How many …?", "Вопросы: вопросительные слова, вопрос к подлежащему", "Питання: питальні слова, питання до підмета", ["danya", "nika"],
   [[1, "Почему «Who called you?» без did?", "Чому «Who called you?» без did?"],
    [0, "Если who / what — подлежащее (кто сделал?), do / did не нужен.", "Якщо who / what — підмет (хто зробив?), do / did не потрібен.", "*Who called* you? *What happened*?"],
    [0, "Если спрашиваем «кого? что?» — нужен do / did.", "Якщо питаємо «кого? що?» — потрібен do / did.", "*Who did you call*? *What did she say*?"],
    [1, "А куда ставить предлог?", "А куди ставити прийменник?"],
    [0, "В разговоре — в конец.", "У розмові — в кінець.", "*Who* are you talking *to*? *What* are you looking *at*?"]],
   [["{кто сделал?||хто зробив?}", "Who lives here? · What happened?"], ["{кого? что?||кого? що?}", "Who did you see? · What do you want?"],
    ["which ↔ what", "Which color? ({из немногих||з кількох}) · What music?"], ["How …?", "How much · How many · How long · How often · How far"],
    ["{предлог в конце||прийменник у кінці}", "Who are you waiting for? · Where are you from?"], ["What … like?", "What's she like? · What does she like?"],
    ["{косвенный вопрос||непряме питання}", "Can you tell me where the station is?"]],
   [["Who ___ the window?", ["did break", "broke", "does break"], 1, "who — подлежащее → без did", "who — підмет → без did"],
    ["What ___ you buy yesterday?", ["did", "do", "was"], 0, "что купил? → did you buy", "що купив? → did you buy"],
    ["___ milk do you need?", ["How many", "How much", "How long"], 1, "неисчисляемое → How much", "незлічуване → How much"],
    ["Who are you talking ___?", ["for", "to", "on"], 1, "talk to → предлог в конце", "talk to → прийменник у кінці"],
    ["Can you tell me where the bank ___?", ["is", "is it", "does"], 0, "косвенный вопрос: прямой порядок", "непряме питання: прямий порядок"]]),

 T("too_enough", "A2", "too big · not big enough · too tired to …", "too и enough: слишком, достаточно", "too і enough: занадто, достатньо", ["vitya", "rosa"],
   [[1, "«This coat is too big» — это плохо?", "«This coat is too big» — це погано?"],
    [0, "Да: too — «слишком», больше, чем нужно. very — просто «очень».", "Так: too — «занадто», більше, ніж треба. very — просто «дуже».", "It's *very* big — nice! It's *too* big — I can't wear it."],
    [0, "enough — после прилагательного, но перед существительным.", "enough — після прикметника, але перед іменником.", "Are you *old enough*? We don't have *enough money*."],
    [1, "А «слишком устал, чтобы…»?", "А «занадто втомився, щоб…»?"],
    [0, "too + прилагательное + to + глагол; для кого — for.", "too + прикметник + to + дієслово; для кого — for.", "I'm *too tired to* go out. It's *too hot for me*."]],
   [["too + Adj.", "too big · too late · too expensive"], ["too much · too many", "too much sugar · too many people"],
    ["Adj. + enough", "big enough · fast enough"], ["enough + noun", "enough time · enough chairs"],
    ["not … enough", "It isn't warm enough."], ["too … to · enough to", "too young to drive · old enough to vote"], ["… for me", "too hot for me · too heavy for me to carry"]],
   [["I can't buy it. It's ___ expensive.", ["very", "too", "enough"], 1, "больше, чем можно → too", "більше, ніж можна → too"],
    ["He isn't ___ to drive.", ["enough old", "old enough", "too old"], 1, "Adj. + enough", "Adj. + enough"],
    ["We don't have ___ chairs.", ["enough", "too", "enough of"], 0, "enough + сущ.", "enough + ім."],
    ["There are ___ people here. Let's go.", ["too much", "too many", "enough"], 1, "people — исчисл. → too many", "people — злічув. → too many"],
    ["The box is too heavy ___ me to carry.", ["to", "for", "of"], 1, "too … for me to …", "too … for me to …"]]),

 T("ellipsis", "C1", "the blue one · I think so · She can, but I can't · I'd love to", "Замены и пропуски: one, so, not, can, to", "Заміни й пропуски: one, so, not, can, to", ["irina", "igor"],
   [[1, "Как не повторять одно и то же слово?", "Як не повторювати те саме слово?"],
    [0, "Существительное заменяем на one / ones.", "Іменник замінюємо на one / ones.", "I don't like the red shirt. I prefer the blue *one*."],
    [0, "Целое предложение — so (да) или not (нет).", "Ціле речення — so (так) або not (ні).", "Is it going to rain? — I *think so*. / I *hope not*."],
    [1, "А глагол?", "А дієслово?"],
    [0, "Оставляем только вспомогательный глагол или to.", "Залишаємо тільки допоміжне дієслово або to.", "I can't swim, but my sister *can*. — Do you want to come? — I'd love *to*."]],
   [["one · ones", "the blue one · the new ones · this one"], ["so · not", "I think so. · I hope not. · I'm afraid not."],
    ["{вспомогательный||допоміжне}", "She can, but I can't. · He has, but I haven't."], ["to", "I'd love to. · I don't want to."],
    ["do · so does", "He promised to call, and he did. · So does she."], ["if so · if not", "Are you free? If so, call me."],
    ["{без начала (разг.)||без початку (розм.)}", "Seen Tom? · Sounds good. · Don't know."]],
   [["I don't like this bag. Can I see the black ___?", ["one", "it", "ones"], 0, "ед. ч. → one", "однина → one"],
    ["Will it rain tomorrow? — I hope ___.", ["no", "not", "don't"], 1, "I hope not", "I hope not"],
    ["I can't play the piano, but my brother ___.", ["can", "plays", "does"], 0, "повторяем только can", "повторюємо тільки can"],
    ["Do you want to dance? — I'd love ___.", ["it", "to", "so"], 1, "I'd love to", "I'd love to"],
    ["Is he coming? — I think ___.", ["so", "it", "yes"], 0, "I think so", "I think so"]]),
]


NEW_DRILL_EN.update({
"questions": ([
  ("Who called?", "Вопрос к подлежащему: who / what + глагол без do / did.", "Питання до підмета: who / what + дієслово без do / did."),
  ("Who did you call?", "Вопрос «кого? что?»: who / what + do / did + подлежащее + глагол.", "Питання «кого? що?»: who / what + do / did + підмет + дієслово."),
  ("which ↔ what", "which — выбор из немногих; what — вообще: Which bus, the 7 or the 9? What music?", "which — вибір із кількох; what — загалом: Which bus, the 7 or the 9? What music?"),
  ("How much · How many · How often", "How much (неисч.), How many (исч.), How long, How often, How far, How old.", "How much (незлічув.), How many (злічув.), How long, How often, How far, How old."),
  ("Who are you waiting for?", "Предлог — в конце вопроса: Where are you from? What is it for?", "Прийменник — у кінці питання: Where are you from? What is it for?"),
  ("What … like?", "What is he like? — какой он; What does he like? — что любит; What does he look like? — как выглядит.", "What is he like? — який він; What does he like? — що любить; What does he look like? — як виглядає."),
  ("whose ↔ who's", "Чей? — Whose + существительное: Whose bag is this? ≠ Who's = Who is.", "Чий? — Whose + іменник: Whose bag is this? ≠ Who's = Who is."),
  ("Do you know where it is?", "Косвенный вопрос: прямой порядок, без do: Do you know where he lives?", "Непряме питання: прямий порядок, без do: Do you know where he lives?")], """
g|Who ___ you? — Anna called me.|called|call|0
g|What ___? — Nothing, everything is fine.|happened|happen|0
g|Who ___ in this house?|lives|live|0
e|Who did ate my sandwich?|did|—|0
x|{Где правильно?||Де правильно?}|Who wants coffee?;Who does wants coffee?;What happened?;What did happened?;Who lives here?|0,2,4|0
t|Tom called Anna.|{Спроси о подлежащем: Who …?||Спитай про підмет: Who …?}|Who called Anna?|0
g|Who ___ you meet at the party?|did|—|1
g|What ___ she say?|did|—|1
o|What|did you buy?|1
k|What you want for dinner?|do|1|1
d|I saw someone in the garden.|Who did you see?;Who saw you?;Who did you saw?|0|1
t|She bought a car.|{Спроси о том, что купила: What …?||Спитай про те, що купила: What …?}|What did she buy?|1
g|There are three cakes. ___ one do you want?|Which|—|2
g|___ kind of music do you like?|What/Which|—|2
x|{Выбор из немногих: где лучше which?||Вибір із кількох: де краще which?}|Which one do you want, red or blue?;What one do you want, red or blue?;Which way is shorter, left or right?;What way is shorter, left or right?|0,2|2
d|We have tea or coffee.|Which would you like?;Whose would you like?;Who would you like?|0|2
g|How ___ brothers do you have?|many|—|3
g|How ___ does it cost?|much|—|3
g|How ___ do you go to the gym? — Twice a week.|often|—|3
g|How ___ is it to the station? — About 2 km.|far|—|3
e|How much people came?|much|many|3
q|How long?=two hours;How often?=every day;How far?=five miles;How old?=thirty|3
g|Who are you waiting ___?|for|—|4
g|Where are you ___? — I'm from Ukraine.|from|—|4
g|What are you looking ___?|at|—|4
o|Who|are you talking to?|4
u|{О чём ты думаешь?||Про що ти думаєш?}|What are you thinking about?|4
g|What's your new boss ___? — She's very friendly.|like|—|5
g|What does your brother ___ like? — He's tall with dark hair.|look|—|5
d|What's the weather like?|It's sunny and warm.;I like sunny weather.;It likes the sun.|0|5
d|What does Anna like?|She likes jazz and books.;She's very kind.;She looks like her mom.|0|5
s|What is he like?;What does he like?;What does he look like?|He's funny and kind.:0;He likes football.:1;He's tall and slim.:2;He's a bit shy.:0;He loves pizza.:1;He has curly hair.:2|5
g|___ phone is this? — It's mine.|Whose|—|6
g|___ coming to the party? — Tom and Anna.|Who's|—|6
e|Who's bag is this?|Who's|Whose|6
m|Whose keys are these?|Who's keys are these?|1|6
g|Do you know where she ___?|lives|live|7
g|Can you tell me what time it ___?|is|—|7
t|Where is the station?|{Начни: Can you tell me …||Почни: Can you tell me …}|Can you tell me where the station is?|7
t|What time does the shop open?|{Начни: Do you know …||Почни: Do you know …}|Do you know what time the shop opens?|7
m|I wonder where they went.|I wonder where did they go.|1|7
o|Do you know|where the nearest bank is?|7"""),

"too_enough": ([
  ("too + adjective", "too = слишком (это проблема): too hot, too late.", "too = занадто (це проблема): too hot, too late."),
  ("too ↔ very", "very — просто «очень» (может быть хорошо); too — больше, чем нужно.", "very — просто «дуже» (може бути добре); too — більше, ніж треба."),
  ("too much · too many", "too much + неисчисляемое, too many + мн. ч.", "too much + незлічуване, too many + множина."),
  ("old enough", "enough после прилагательного или наречия: old enough, fast enough.", "enough після прикметника або прислівника: old enough, fast enough."),
  ("enough money", "enough перед существительным: enough money, enough time.", "enough перед іменником: enough money, enough time."),
  ("too … to · enough to", "Результат: too + прил. + to + глагол; прил. + enough + to.", "Результат: too + прикм. + to + дієслово; прикм. + enough + to."),
  ("for me · for him to", "Для кого: too hot for me; too heavy for me to carry.", "Для кого: too hot for me; too heavy for me to carry."),
  ("not … enough = too …", "Перефраз: not big enough = too small; not warm enough = too cold.", "Перефраз: not big enough = too small; not warm enough = too cold.")], """
g|I can't drink it, it's ___ hot.|too|—|0
g|We can't go in. It's ___ late.|too|—|0
e|These shoes are very small for me. I can't wear them.|very|too|0
u|{Это слишком дорого.||Це занадто дорого.}|It's too expensive.;It is too expensive.;That's too expensive.;That is too expensive.|0
d|Do you want this jacket?|No, it's too big.;No, it's big enough.;No, it's very big enough.|0|0
g|Your house is ___ beautiful! I love it.|very/so|—|1
g|This music is ___ loud. Please turn it down.|too|—|1
m|The cake is very sweet — I love it!|The cake is too sweet — I love it!|1|1
s|very;too|It's … nice, thank you!:0;It's … small, I can't wear it.:1;She's … kind.:0;It's … far, we can't walk.:1;The film was … good.:0|1
g|You eat too ___ sugar.|much|—|2
g|There are too ___ cars in the city.|many|—|2
e|I have too much problems.|much|many|2
x|{Где правильно?||Де правильно?}|too much money;too many money;too many mistakes;too much mistakes;too much noise|0,2,4|2
g|Is the water warm ___ for swimming?|enough|—|3
g|You aren't running fast ___.|enough|—|3
o|She is|old enough to drive.|3
k|He isn't tall to play basketball.|enough|3|3
m|Is the room big enough?|Is the room enough big?|1|3
k|There isn't milk for everyone.|enough|2|4
m|I don't have enough money.|I don't have money enough.|1|4
u|{У нас недостаточно времени.||У нас недостатньо часу.}|We don't have enough time.;We haven't got enough time.;We do not have enough time.|4
x|{Где правильно?||Де правильно?}|enough eggs;eggs enough;enough time;good enough;enough good|0,2,3|4
g|He's too young ___ drive.|to|—|5
g|She's old enough ___ vote.|to|—|5
t|He is very tired. He can't work.|{Соедини: too … to||З'єднай: too … to}|He is too tired to work.;He's too tired to work.|5
t|She is 18. She can vote.|{Соедини: old enough to||З'єднай: old enough to}|She is old enough to vote.;She's old enough to vote.|5
e|It's too cold for swim.|for|to|5
g|This box is too heavy ___ me.|for|—|6
g|The book is too difficult for him ___ read.|to|—|6
o|The test was|too hard for me.|6
u|{Для меня тут слишком жарко.||Для мене тут занадто спекотно.}|It's too hot for me here.;It's too hot here for me.;It is too hot for me here.|6
t|The room isn't big enough.|{Скажи с too||Скажи з too}|The room is too small.;The room's too small.|7
t|The coffee is too cold.|{Скажи с not … enough||Скажи з not … enough}|The coffee isn't hot enough.;The coffee is not hot enough.;The coffee isn't warm enough.|7
q|not big enough=too small;not old enough=too young;not warm enough=too cold;not fast enough=too slow|7
x|{Что значит «He isn't tall enough»?||Що означає «He isn't tall enough»?}|He's too short.;He's very short.;He's too tall.;He's not tall enough.|0,3|7"""),

"ellipsis": ([
  ("the blue one", "one / ones вместо исчисляемого существительного: the red one, the new ones.", "one / ones замість злічуваного іменника: the red one, the new ones."),
  ("I think so · I hope not", "so / not вместо целого предложения после think, hope, guess, suppose, be afraid.", "so / not замість цілого речення після think, hope, guess, suppose, be afraid."),
  ("I don't think so", "С think обычно I don't think so; но I hope not, I'm afraid not (не «I don't hope so»).", "З think зазвичай I don't think so; але I hope not, I'm afraid not (не «I don't hope so»)."),
  ("She can, but I can't", "Повторяем только вспомогательный или модальный: He has finished, but I haven't.", "Повторюємо тільки допоміжне або модальне: He has finished, but I haven't."),
  ("I'd love to", "Вместо инфинитива — только to: I'd like to, I don't want to, I tried to.", "Замість інфінітива — тільки to: I'd like to, I don't want to, I tried to."),
  ("and so does he · and he did", "do / does / did заменяет глагол: She likes jazz, and so does he; I said I'd call, and I did.", "do / does / did замінює дієслово: She likes jazz, and so does he; I said I'd call, and I did."),
  ("if so · if not", "if so — если да, if not — если нет.", "if so — якщо так, if not — якщо ні."),
  ("Seen Tom? · Sounds good.", "Разговорный пропуск начала: (Have you) Seen Tom? (It) Sounds good. (I) Don't know.", "Розмовний пропуск початку: (Have you) Seen Tom? (It) Sounds good. (I) Don't know.")], """
g|These shoes are too small. Do you have bigger ___?|ones|—|0
g|Which cake do you want? — The chocolate ___.|one|—|0
g|My phone is old. I need a new ___.|one|—|0
e|I don't like these glasses. I prefer the other one.|one|ones|0
x|{Где правильно?||Де правильно?}|I like the green one.;I like the green ones shirt.;Give me the small ones.;I want a big one.|0,2,3|0
u|{Возьми красную чашку, а не синюю.||Візьми червону чашку, а не синю.}|Take the red cup, not the blue one.;Take the red one, not the blue one.|0
g|Is the shop open on Sunday? — I think ___.|so|—|1
g|Will it be expensive? — I hope ___.|not|—|1
g|Can you come tomorrow? — I'm afraid ___.|not|—|1
e|Is she at home? — I think yes.|yes|so|1
d|Are we late?|I hope not.;I hope no.;I don't hope.|0|1
g|Is it true? — I don't think ___.|so|—|2
m|Will they come? — I don't think so.|Will they come? — I think not.|12|2
m|Will it rain? — I hope not.|Will it rain? — I don't hope so.|1|2
x|{Где правильно?||Де правильно?}|I don't think so.;I hope not.;I don't hope so.;I'm afraid not.;I'm not afraid so.|0,1,3|2
d|Is the museum open on Monday?|I don't think so.;I don't think.;I think not so.|0|2
g|I can't drive, but my wife ___.|can|—|3
g|Tom has finished, but I ___.|haven't|—|3
g|She doesn't like coffee, but I ___.|do|—|3
e|I'm not tired, but she does.|does|is|3
o|I wasn't at the party, but|my brother was.|3
u|{Я не умею плавать, а он умеет.||Я не вмію плавати, а він вміє.}|I can't swim, but he can.;I can't swim but he can.|3
g|Do you want to come with us? — I'd love ___!|to|—|4
g|You can stay if you want ___.|to|—|4
e|Why didn't you call? — I tried it, but you were busy.|it|to|4
d|Would you like to join us?|Yes, I'd love to.;Yes, I'd love.;Yes, I'd love it to.|0|4
m|I didn't want to, but I had to.|I didn't want, but I had.|1|4
g|Anna speaks French, and so ___ her sister.|does|—|5
g|He said he would help, and he ___.|did|—|5
g|I love this song. — So ___ I!|do|—|5
e|She promised to come, and she came so.|came|did|5
t|She plays tennis, and her brother plays tennis too.|{Скажи: …, and so …||Скажи: …, and so …}|She plays tennis, and so does her brother.|5
g|Are you free tonight? If ___, let's go out.|so|—|6
g|Do you have a ticket? If ___, you must buy one.|not|—|6
m|Maybe it will rain. If so, we'll stay at home.|Maybe it will rain. If yes, we'll stay at home.|1|6
q|if so={если да||якщо так};if not={если нет||якщо ні};I'm afraid not={боюсь, что нет||боюся, що ні};I guess so={наверное, да||мабуть, так}|6
t|Have you seen Tom?|{Скажи разговорно, без начала||Скажи розмовно, без початку}|Seen Tom?|7
t|It sounds good.|{Скажи разговорно, без начала||Скажи розмовно, без початку}|Sounds good.|7
x|{Что можно написать другу в чате?||Що можна написати другові в чаті?}|Sounds great!;Don't know.;Seen my keys?;Is sounds good.|0,1,2|7
d|Want some coffee?|Yes, please.;Yes, I want please.;Yes, wants.|0|7"""),
})


# шкала времени (w) и цепочки (f) для новых тем — 02.12, вечер
for _tid, _src in {
"future_perf": "w|By the time you get home, I'll have cooked dinner.|I cook dinner;you get home|3\nf|I finish the report.|{Скажи с by Friday и will have||Скажи з by Friday і will have}=I will have finished the report by Friday. / I'll have finished the report by Friday. / By Friday I'll have finished the report. / By Friday I will have finished the report.;{Отрицание||Заперечення}=I won't have finished the report by Friday. / I will not have finished the report by Friday. / By Friday I won't have finished the report. / By Friday I will not have finished the report.|6",
"participle": "w|Having finished his homework, he went out.|he finishes his homework;he goes out|1\nw|After eating, we washed the dishes.|we eat;we wash the dishes|4",
"contrast": "f|It was raining. We went out.|{Соедини: Although …||З'єднай: Although …}=Although it was raining, we went out. / We went out although it was raining. / We went out, although it was raining.;{Скажи с despite||Скажи з despite}=Despite the rain, we went out. / We went out despite the rain.;{Скажи с However||Скажи з However}=It was raining. However, we went out.|0",
"questions": "f|Anna called Tom.|{Спроси о подлежащем: Who …?||Спитай про підмет: Who …?}=Who called Tom?;{Спроси о дополнении: Who did …?||Спитай про додаток: Who did …?}=Who did Anna call?;{Начни: Do you know …||Почни: Do you know …}=Do you know who Anna called?|1",
"so_such": "f|The film was very boring.|{Скажи с so||Скажи з so}=The film was so boring.;{Скажи с such||Скажи з such}=It was such a boring film.;{Добавь: … that I fell asleep||Додай: … that I fell asleep}=It was such a boring film that I fell asleep.|5",
"cleft": "f|Tom broke the window yesterday.|{Выдели Tom||Виділи Tom}=It was Tom who broke the window yesterday. / It was Tom that broke the window yesterday.;{Выдели yesterday||Виділи yesterday}=It was yesterday that Tom broke the window.|1",
}.items():
    NEW_DRILL_EN[_tid] = (NEW_DRILL_EN[_tid][0], NEW_DRILL_EN[_tid][1].rstrip() + "\n" + _src)
