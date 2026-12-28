import json,re,sys
sys.path.insert(0,"/home/claude/garden/tools/voice");from lex import cyrb53,vkey
R="/home/claude/garden/";A=json.load(open("/tmp/w3/A.json"))
# слово: пример из готовых записей (по началу) или новый «немецкий | uk | ru»
E={}
for l in """der Weihnachtsbaum=Am Weihnachtsbaum leuchten viele Lichter.|На ялинці сяє багато вогників.|На ёлке сияет много огоньков.
der Stern=Ganz oben auf dem Baum ist ein Stern.|На самому вершечку дерева зірка.|На самой верхушке ёлки звезда.
der Schnee=Überall liegt Schnee.|Усюди лежить сніг.|Повсюду лежит снег.
der Schneemann=Der Schneemann hat eine Karotte als Nase.|У сніговика ніс із моркви.|У снеговика нос из морковки.
die Bank=Auf der Bank liegt Schnee.|На лавці лежить сніг.|На скамейке лежит снег.
die Laterne=Am Abend brennt die Laterne.|Увечері горить ліхтар.|Вечером горит фонарь.
die Straße=
die Kirche=
die Tür=
das Fenster=
das Dach=Auf dem Dach liegt viel Schnee.|На даху багато снігу.|На крыше много снега.
der Brunnen=Der Brunnen ist sehr alt.|Колодязь дуже старий.|Колодец очень старый.
der Markt=
das Haus=Das Haus hat ein rotes Dach.|У будинку червоний дах.|У дома красная крыша.
das Taxi=Das Taxi wartet an der Straße.|Таксі чекає біля дороги.|Такси ждёт у дороги.
das Auto=Das Auto steht vor dem Haus.|Машина стоїть перед будинком.|Машина стоит перед домом.
die Ampel=
das Geschäft=Das Geschäft ist heute zu.|Магазин сьогодні зачинений.|Магазин сегодня закрыт.
das Café=
der Baum=Der Baum ist sehr hoch.|Дерево дуже високе.|Дерево очень высокое.
das Fass=Das Fass ist voll.|Бочка повна.|Бочка полная.
der Sack=Im Sack sind zehn Kilo Kartoffeln.|У мішку десять кілограмів картоплі.|В мешке десять килограммов картошки.
die Kiste=In der Kiste ist Gemüse.|У ящику овочі.|В ящике овощи.
das Holz=Mit dem Holz machen wir Feuer.|Цими дровами ми розпалимо вогонь.|Этими дровами мы разожжём огонь.
das Geschenk=Das Geschenk ist für dich.|Цей подарунок для тебе.|Этот подарок для тебя.
der Mond=Der Mond ist heute sehr hell.|Місяць сьогодні дуже яскравий.|Луна сегодня очень яркая.
die Zwiebel=Bei Zwiebeln muss ich immer weinen.|Від цибулі я завжди плачу.|От лука я всегда плачу.
die Karotte=Die Karotten sind ganz frisch.|Морква зовсім свіжа.|Морковь совсем свежая.
die Kartoffel=Ein Kilo Kartoffeln, bitte.|Кілограм картоплі, будь ласка.|Килограмм картошки, пожалуйста.
die Tomate=
der Käse=
das Brötchen=
der Salat=
der Schinken=
der Tisch=
der Stuhl=
die Speisekarte=Die Speisekarte, bitte!|Меню, будь ласка!|Меню, пожалуйста!
der Teller=Der Teller ist leer.|Тарілка порожня.|Тарелка пустая.
die Suppe=Die Suppe ist noch heiß.|Суп ще гарячий.|Суп ещё горячий.
der Burger=Der Burger schmeckt richtig gut.|Бургер справді смачний.|Бургер правда вкусный.
der Kellner=Der Kellner bringt das Essen.|Офіціант приносить їжу.|Официант приносит еду.
die Küche=
der Herd=Der Herd ist noch an.|Плита ще ввімкнена.|Плита ещё включена.
der Topf=Der Topf ist heiß, Vorsicht!|Каструля гаряча, обережно!|Кастрюля горячая, осторожно!
die Pfanne=Die Eier sind in der Pfanne.|Яйця на сковороді.|Яйца на сковороде.
der Kühlschrank=Die Milch steht im Kühlschrank.|Молоко стоїть у холодильнику.|Молоко стоит в холодильнике.
der Ofen=Im Ofen ist ein Kuchen.|У духовці пиріг.|В духовке пирог.
das Messer=
der Schrank=
die Spüle=Das Geschirr steht in der Spüle.|Посуд стоїть у мийці.|Посуда стоит в раковине.
der Senf=Der Senf ist mir zu scharf.|Гірчиця для мене загостра.|Горчица для меня слишком острая.
der Ketchup=Ich hätte gern etwas Ketchup.|Мені, будь ласка, трохи кетчупу.|Мне, пожалуйста, немного кетчупа.
das Geschirr=
das Sofa=
der Sessel=
das Kissen=
die Lampe=
der Teppich=
das Bild=
das Buch=
das Regal=
das Bett=
der Kaktus=Der Kaktus braucht wenig Wasser.|Кактусу треба мало води.|Кактусу нужно мало воды.
die Kommode=In der Kommode sind meine Pullover.
das Foto=
die Wand=
der Boden=
die Rechnung=""".split("\n"):
    w,e=l.split("=",1);E[w]=e
PICK={"die Straße":"Die Straße ist lang.","die Kirche":"Die Kirche hat einen hohen Turm.","die Tür":"Die Tür ist offen.","das Fenster":"Ich öffne das Fenster.","der Markt":"Auf dem Markt kaufe ich Obst.","die Ampel":"Die Ampel ist rot, wir warten.","das Café":"An der Ecke ist ein Café.","die Tomate":"Die Tomate ist reif.","der Käse":"Zweihundert Gramm Käse, bitte.","das Brötchen":"Zwei Brötchen, bitte!","der Salat":"Der Salat ist grün.","der Schinken":"Ich esse keinen Schinken.","der Tisch":"Haben Sie einen Tisch frei?","der Stuhl":"Der Stuhl ist aus Holz.","die Küche":"Ich koche gern in der Küche.","das Messer":"Das Messer ist scharf.","der Schrank":"Der Schrank ist schwer.","das Geschirr":"Das Geschirr ist schmutzig.","das Sofa":"Das Sofa ist so bequem!","der Sessel":"Der Sessel ist sehr bequem.","das Kissen":"Das Kissen ist weich.","die Lampe":"Die Lampe ist hell.","der Teppich":"Ein großer Teppich macht das Zimmer wärmer.","das Bild":"Das Bild hängt über dem Sofa.","das Buch":"Selin legt das Buch auf den Tisch.","das Regal":"Das Regal ist voller Bücher.","das Bett":"Das Bett ist groß.","die Kommode":"In der Kommode sind meine Pullover.","das Foto":"Können Sie ein Foto von uns machen?","die Wand":"Die Wand im Flur ist weiß.","der Boden":"Der Boden ist aus Holz.","die Rechnung":"Marco bringt die Rechnung."}
C={re.sub("</?u>","",k):v for k,v in A.items()}
TR={l.split("|")[0]:l.strip().split("|")[1:] for l in open(R+"tools/welt/dinge.txt")}
D={}
for w,e in E.items():
    if "|" in e: x=e.split("|")
    else: s=PICK[w];x=[s,*C[s]]
    D[w]=[*TR[w],*[re.sub("</?u>","",t) for t in x]]
# итоги действий и фонари
X="""Die Lampe ist an.|Лампа увімкнена.|Лампа включена.
Das Fenster ist zu.|Вікно зачинене.|Окно закрыто.
Der Topf steht auf dem Herd.|Каструля стоїть на плиті.|Кастрюля стоит на плите.
Der Käse liegt im Kühlschrank.|Сир лежить у холодильнику.|Сыр лежит в холодильнике.
Der Teller steht auf dem Tisch.|Тарілка стоїть на столі.|Тарелка стоит на столе.
Das Kissen liegt auf dem Sofa.|Подушка лежить на дивані.|Подушка лежит на диване.
Ich habe eine Karotte.|У мене є морква.|У меня есть морковь.
Ich habe eine Zwiebel.|У мене є цибуля.|У меня есть лук.""".split("\n")
L=[["Zweihundert Gramm Käse, bitte.","Gramm","Liter","Stunden"],["Mach bitte die Tür zu, es zieht!","zieht","sitzt","kocht"],["Die Ampel ist rot, wir warten.","warten","kochen","schlafen"],["Im Zimmer hat das Bett gut Platz.","Platz","Zeit","Angst"],["Bei Frost lasse ich das Auto stehen.","Frost","Freitag","Frühstück"],["Ich friere, mach bitte das Fenster zu!","friere","schwimme","verkaufe"],["Am Himmel ist eine dunkle Wolke.","Wolke","Mond","Stern"],["Selin legt das Buch auf den Tisch.","legt","liegt","steht"]]
LA=[[*l,*[re.sub("</?u>","",t) for t in C[l[0]]]] for l in L]
S={}
for l in open(R+"tools/welt/szenen_de.txt"):
    if l[0]!="#": c,g,t,u,r=[x.strip() for x in l.split(" | ")];S[c]=[g,t,u,r]
out={"d":D,"x":{x.split("|")[0]:x.split("|")[1:] for x in X},"l":LA,"s":S}
json.dump(out,open(R+"welt/de.json","w"),ensure_ascii=False,separators=(",",":"))
ex=set(json.load(open(R+"words/audio/de/ex.json")));ix=json.load(open(R+"words/audio/de/index.json"));V5=set(json.load(open(R+"words/audio/de/v5.json")))
T={}
for w,v in D.items(): T[w]="f";T[v[2]]="f"
for x in out["x"]: T[x]="f"
for l in LA: T[l[0]]="f"
Q=[];U={}
B={v[1] for v in S.values()}
for t in T:
    h=cyrb53(vkey(t))
    if t in B: continue
    if h in ex and "ex/"+h in V5: U[t]="ex/"+h
    elif t=="der Herd" or not(h in ex or vkey(t) in ix): Q.append([f"de_ex_{h}",t,"f","A1",f"de/ex/{h}.mp3",48])
    elif h in ex: U[t]="ex/"+h
    else: U[t]="f/"+ix[vkey(t)]
print(len(D),"слов; готово",len(U),"записать",len(Q));print([q[1] for q in Q])
json.dump(Q,open("/tmp/w3/q2.json","w"),ensure_ascii=False,separators=(",",":"));json.dump(U,open("/tmp/w3/have.json","w"),ensure_ascii=False)
