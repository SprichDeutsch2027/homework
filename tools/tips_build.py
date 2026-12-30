#!/usr/bin/env python3
"""📋 Таблицы-подсказки на среднем ободке круга (15.12): самые простые таблицы немецкого и английского, A1–A2.
22.12: + темы B1 (на ободке — только на уроках B1 и выше или когда зажглись; tips.js по уровню урока). DE_ROWS / EN_ROWS — строки темы целиком.
Сначала — свои базовые таблицы с переводом (местоимения, артикли, глаголы-«кирпичики», предлоги…),
потом таблицы тем Грамматики уровней A1–A2 из words/data/gram/<язык>.json (их шпаргалки, ссылка «Детальніше» — на тему).
Кириллица в ячейках — только как {ru||uk}. Результат: words/data/tips/<язык>.json —
[{id, lv, ic (значок 1–4 знака), t (заголовок на изучаемом языке), ru, uk, h (строка-шапка или null), rows, g (id темы Грамматики или null)}].
Запуск: python3 tools/tips_build.py"""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRAM = os.path.join(ROOT, "words", "data", "gram")
OUT = os.path.join(ROOT, "words", "data", "tips")

def T(id, lv, ic, t, ru, uk, h, rows, g=None):
    return {"id": id, "lv": lv, "ic": ic, "t": t, "ru": ru, "uk": uk, "h": h, "rows": rows, "g": g}

DE_BASE = [
    T("pron", "A1", "ich", "Personalpronomen", "Личные местоимения", "Особові займенники",
      ["Nom.", "{перевод||переклад}", "Akk.", "Dat."],
      [["ich", "{я||я}", "mich", "mir"], ["du", "{ты||ти}", "dich", "dir"], ["er", "{он||він}", "ihn", "ihm"], ["sie", "{она||вона}", "sie", "ihr"],
       ["es", "{оно||воно}", "es", "ihm"], ["wir", "{мы||ми}", "uns", "uns"], ["ihr", "{вы (все вы)||ви (усі ви)}", "euch", "euch"],
       ["sie", "{они||вони}", "sie", "ihnen"], ["Sie", "{Вы (вежливо)||Ви (ввічливо)}", "Sie", "Ihnen"]], "pronomen"),
    T("art", "A1", "der", "Artikel: der, die, das", "Определённый артикль по падежам", "Означений артикль за відмінками",
      ["", "m", "f", "n", "Pl."],
      [["Nom.", "der", "die", "das", "die"], ["Akk.", "den", "die", "das", "die"], ["Dat.", "dem", "der", "dem", "den (+n)"], ["Gen.", "des (+s)", "der", "des (+s)", "der"]], "artikel"),
    T("ein", "A1", "ein", "ein, kein, mein …", "Неопределённый артикль и kein", "Неозначений артикль і kein",
      ["", "m", "f", "n", "Pl."],
      [["Nom.", "ein", "eine", "ein", "keine"], ["Akk.", "einen", "eine", "ein", "keine"], ["Dat.", "einem", "einer", "einem", "keinen (+n)"],
       ["{так же||так само}", "kein · mein · dein · sein · ihr · unser · euer", "", "", ""]], "akkusativ"),
    T("verbs", "A1", "bin", "sein · haben · werden", "Глаголы sein, haben, werden", "Дієслова sein, haben, werden",
      ["", "sein {(быть)||(бути)}", "haben {(иметь)||(мати)}", "werden {(становиться)||(ставати)}"],
      [["ich", "bin", "habe", "werde"], ["du", "bist", "hast", "wirst"], ["er / sie / es", "ist", "hat", "wird"],
       ["wir", "sind", "haben", "werden"], ["ihr", "seid", "habt", "werdet"], ["sie / Sie", "sind", "haben", "werden"],
       ["{прошедшее||минулий}", "war", "hatte", "wurde"]], "sein"),
    T("modal", "A1", "kann", "Modalverben", "Модальные глаголы", "Модальні дієслова",
      ["", "können", "müssen", "wollen", "dürfen", "sollen", "möchten"],
      [["{значит||означає}", "{могу, умею||можу, вмію}", "{должен||мушу}", "{хочу||хочу}", "{можно||можна}", "{следует||слід}", "{хотел бы||хотів би}"],
       ["ich", "kann", "muss", "will", "darf", "soll", "möchte"], ["du", "kannst", "musst", "willst", "darfst", "sollst", "möchtest"],
       ["er / sie / es", "kann", "muss", "will", "darf", "soll", "möchte"], ["wir", "können", "müssen", "wollen", "dürfen", "sollen", "möchten"],
       ["ihr", "könnt", "müsst", "wollt", "dürft", "sollt", "möchtet"], ["sie / Sie", "können", "müssen", "wollen", "dürfen", "sollen", "möchten"],
       # 22.12 (вечер): «модальный + инфинитив в конце» ×14 в 2 уроках (de13, de80; сам 0) + 22.12 de88 (тема урока modal+weil) — таблица зажглась ×10, а порядка слов в ней не было
       ["{порядок||порядок}", "Heute muss ich den Antrag ausfüllen. ({инфинитив — в конце||інфінітив — у кінці})\n…, weil ich den Schaden melden muss. ({модальный — последним||модальне — останнім})", "", "", "", "", ""]], "modal"),
    T("prep", "A1", "mit", "Präpositionen: Akk. · Dat. · Wechsel · Gen.", "Предлоги и падеж", "Прийменники і відмінок",
      ["", "{предлоги||прийменники}"],
      [["+ Akk.", "durch {через||через} · für {для||для} · gegen {против||проти} · ohne {без||без} · um {вокруг, в (время)||навколо, о (час)}"],
       ["+ Dat.", "aus {из||з} · bei {у, при||у, біля} · mit {с||з} · nach {после, в (город)||після, до (міста)} · seit {с (времени)||з (часу)} · von {от||від} · zu {к||до}"],
       ["wo? + Dat.\nwohin? + Akk.", "in · an · auf · über · unter · vor · hinter · neben · zwischen"],
       # 21.12: на «statt mein Freund» (de14_U12, 3.3) преподаватель открыл эту таблицу, а statt в ней не было; рядом wegen (epd4 2.3), trotz, während
       ["+ Gen.", "statt {вместо||замість} · wegen {из-за||через} · trotz {несмотря на||попри} · während {во время||під час}\nstatt meines Freundes ({разг.||розм.} statt meinem Freund)"],
       ["{слитно||злито}", "im = in dem · ins = in das · am = an dem · zum = zu dem · zur = zu der · vom = von dem · beim = bei dem"]], "wechselpraep"),
    T("tage", "A1", "Mo", "Tage · Monate · Jahreszeiten", "Дни, месяцы, времена года", "Дні, місяці, пори року",
      ["", "{перевод||переклад}"],
      [["Montag · Dienstag · Mittwoch", "{понедельник · вторник · среда||понеділок · вівторок · середа}"],
       ["Donnerstag · Freitag", "{четверг · пятница||четвер · пʼятниця}"], ["Samstag · Sonntag", "{суббота · воскресенье||субота · неділя}"],
       ["Januar · Februar · März · April", "{январь · февраль · март · апрель||січень · лютий · березень · квітень}"],
       ["Mai · Juni · Juli · August", "{май · июнь · июль · август||травень · червень · липень · серпень}"],
       ["September · Oktober · November · Dezember", "{сентябрь · октябрь · ноябрь · декабрь||вересень · жовтень · листопад · грудень}"],
       ["Frühling · Sommer · Herbst · Winter", "{весна · лето · осень · зима||весна · літо · осінь · зима}"],
       ["am Montag · im Mai · im Winter · um 8 Uhr", "{в понедельник · в мае · зимой · в 8 часов||у понеділок · у травні · взимку · о 8-й}"]], "zeit"),
    T("uhr", "A1", "Uhr", "Die Uhrzeit", "Который час", "Котра година",
      ["", "{как сказать||як сказати}"],
      [["8:00", "acht Uhr"], ["8:15", "Viertel nach acht"], ["8:30", "halb neun ({половина девятого||пів на девʼяту})"],
       ["8:45", "Viertel vor neun"], ["8:10 · 8:50", "zehn nach acht · zehn vor neun"], ["20:30", "zwanzig Uhr dreißig ({официально||офіційно})"],
       ["?", "Wie spät ist es? · Um wie viel Uhr?"]], "zeit"),
    T("satz", "A2", "V…V", "Satzklammer: Verb 2 … Ende", "Рамка: глагол 2-м, вторая часть — в конце", "Рамка: дієслово 2-м, друга частина — в кінці",
      ["1", "2", "{середина||середина}", "{конец||кінець}"],
      [["{одно: время, место или подлежащее||одне: час, місце або підмет}", "{глагол — всегда 2-й||дієслово — завжди 2-ге}", "{подлежащее — сразу после глагола; nicht — перед концом||підмет — одразу після дієслова; nicht — перед кінцем}", "{инфинитив, Partizip II, приставка||інфінітив, Partizip II, префікс}"],
       ["Im Probemonat", "kannst", "du alles", "testen."], ["Für den Anschlussflug", "müssen", "wir bis 14 Uhr am Gate", "sein."],
       ["Unsere Nachbarin", "ist", "in einem Jahr größer", "geworden als ihre Mutter."], ["Can", "hat", "ihr die Spülmaschine gestern nicht", "erklärt."],
       ["Heute Abend", "schaltet", "Can den Fernseher", "ein."]], "wortstellung"),
]
DE_GRAM = ["fragen", "praesens", "plural", "akkusativ", "negation", "possessiv", "trennbar", "zeit", "imperativ", "vokalwechsel", "zahlen",
           "dativ", "perfekt", "weil", "reflexiv", "wechselpraep", "war_hatte", "komparativ", "adj_ein", "konnektoren", "wortstellung", "dieser", "hin_her", "indefinit",
           # 22.12: B1 — темы уроков без таблицы (futur, zu_inf, genitiv, wenn_als) и ошибки/объяснения (verb_praep, indirekt, adj_der, relativ)
           "futur", "wenn_als", "zu_inf", "genitiv", "verb_praep", "indirekt", "adj_der", "relativ",
           # 25.12: Konjunktiv II — тема 2 уроков 25.12 без таблицы (de84_U8 A2 «Hochzeit», de94_U15 B1 «Flohmarkt»)
           "konj2",
           # 27.12: Passiv — ключевая грамматика de903_U3_B1 (Interview 3, 13 пунктов), урок шёл 27.12 (AnnTyk), таблицы не было
           "passiv"]
DE_IC = {"fragen": "wer?", "praesens": "-st", "plural": "-en", "akkusativ": "den", "negation": "kein", "possessiv": "mein", "trennbar": "auf|", "zeit": "um",
         "imperativ": "!", "vokalwechsel": "ä", "zahlen": "21", "dativ": "dem", "perfekt": "ge-", "weil": "weil", "reflexiv": "sich", "wechselpraep": "in",
         "war_hatte": "war", "komparativ": "-er", "adj_ein": "gut-", "konnektoren": "denn", "wortstellung": "V2", "dieser": "dies", "hin_her": "hin", "indefinit": "man",
         "futur": "wird", "wenn_als": "als", "zu_inf": "zu", "genitiv": "des", "verb_praep": "auf+", "indirekt": "ob", "adj_der": "-es", "relativ": ",der", "konj2": "wäre", "passiv": "Pass"}

# 18.12: дополнительные строки к шпаргалкам тем Грамматики (по ошибкам на уроках) — дописываются в конец таблицы темы
# 24.12: Partizip II ×13 в 9 уроках A2–B1 (сам 0; dtz6 «reservieren → reserviert», «verpassen → verpasst»; объяснения «Там Perfekt — нужно verpasst», «Perfekt: hat untersucht») —
# в конце пишут инфинитив вместо Partizip; примеры «без ge-» — из уроков
DE_ADD = {"perfekt": [["trennbar", "eingeschaltet, zugenommen, ausgeliehen"], ["{в конце — Partizip, не инфинитив||у кінці — Partizip, не інфінітив}", "Wir haben den Zug verpasst. ({не||не} verpassen)"]],
          # 18.12 (вечер): порядок Dat/Akk ×7 (de91) + Dativ Pl. -n ×3 (de90, de91) — по объяснению преподавателя
          "dativ": [["Pl. + -n", "mit den Zuschauern, den Freunden"],
                    ["{сначала Dat., потом Akk.||спочатку Dat., потім Akk.}", "Can erklärt ihr die Spülmaschine."],
                    # 24.12: es/ihn раньше Dat. и «когда» ×10 в 2 уроках (de47_U7 B1 2.5, сам 0) — по объяснению «местоимение приоритетнее и обстоятельства времени»
                    ["es, ihn, sie {— сразу после глагола и подлежащего||— одразу після дієслова й підмета}", "Can erklärt sie ihr. · Kurz vor Mitternacht hat Sabine es dem Nachbarn geschenkt. · Sie hat es mir gestern erzählt."],
                    # 25.12: подпись «es, ihn, sie — …» короче; Dativ ×20 в 2 уроках (a2_6 A2 2.4 «Tim passt überhaupt nicht die Hose» → «Die Hose passt Tim überhaupt nicht.», 2.8 gehören; сам 1) —
                    # по объяснению «После stehen, passen, gefallen, gehören — Dativ: Blau steht mir nicht.», «Тим — объект (кому?), подлежащее — die Hose»
                    ["passen, stehen, gefallen, gehören", "Die Hose passt Tim nicht. ({кому? — Tim||кому? — Tim}) · Blau steht mir nicht."]],
          # 18.12 (вечер): отделяемая приставка в длинном предложении ×7 (de90, de91, de54)
          "trennbar": [["rausbringen", "Bei uns bringt ihn jeder einmal pro Woche raus."], ["aussehen", "Er sieht fast wie ein Student aus."],
                       ["{приставка — в самый конец||префікс — у самий кінець}", "Ich schaue die Serie weiter."]],
          # 18.12 (вечер): wenig/weniger ×10 (a2_4) + so … wie / als ×3 (de54)
          "komparativ": [["wenig", "weniger", "am wenigsten"], ["{так же, как / чем||так само, як / ніж}", "so groß wie ihre Mutter", "größer als ihre Mutter"]],
          # 20.12: V2 после обстоятельства ×47 в 9 уроках (Starter–B1, сам исправил 2) — по объяснениям преподавателя «начинаем с Am Montag — сразу ist, потом das Wetter»
          # и «если начинаем с es — es gibt; если с другого слова — наоборот, gibt es» (de10_U4, de11_U5 «Links gibt es einen Aufzug»; es regnet ×3 — de10_U4, de10_U7)
          "wortstellung": [["{не с подлежащего||не з підмета}", "Am Montag ist das Wetter schön. ({глагол, сразу за ним подлежащее||дієслово, одразу за ним підмет})"],
                           ["es gibt → gibt es", "Es gibt links einen Aufzug. → Links gibt es einen Aufzug. · Heute regnet es."]],
          # 21.12: глагол в конце ×21 в 5 уроках (de28, de54, de80, de91, de95; сам исправил 0) + косвенный вопрос ×5 (de81_U14) — по объяснению «в придаточном с dass hat уходит в самый конец»
          "weil": [["dass … V", "Ich glaube, dass Frau Lange den Käfig schon sauber gemacht hat."], ["weil … V", "Heute dusche ich nicht, weil die Dusche undicht ist."],
                   # 24.12: косвенный вопрос с модальным ×13 в 3 уроках B1 (de47_U7 2.5 «wem», сам 2) — по объяснению «wem отправляет will в самый конец»
                   ["wem, welche, wo … V", "Keiner weiß, wem Sabine das letzte Päckchen schenken will. ({модальный — последним||модальне — останнім})"]],
          # 19.12: оставляют единственное число, где нужно множественное, ×4 в 4 уроках (de10, de87, de28, Gänge — 16.12) + объяснение «их много — без eine: Jacken»
          "plural": [["{много → без ein||багато → без ein}", "eine Jacke → Jacken · ein Gang → Gänge"],
                     ["Pl. → die", "das Passwort → die Passwörter · das Leckerli → die Leckerlis"]]}
# 22.12 (просьба преподавателя «вноси изменения по всем таблицам, которые считаешь нужным»): дополнения к существующим и к новым темам B1
DE_ADD.update({
    # императив: приставка, sich, bitte/nicht — de96_U14 2.5 («leg doch dich…», «cremt euch ein in der Sonne»), de81_U14 2.5 («am Abend schalt … aus»), de91 «в императиве глагол первым»
    "imperativ": [["{приставка — в конец||префікс — у кінець}", "Schalt das Handy aus! · Laden Sie Ihr Guthaben auf!"],
                  ["sich {— сразу после глагола||— одразу після дієслова}", "Leg dich doch in den Schatten! · Cremt euch ein!"],
                  ["bitte · nicht", "Vergiss deine Badehose bitte nicht!"]],
    # Akkusativ: «eine → einen Schrank» (de12) + объяснение «Schrank мужского рода»
    "akkusativ": [["{после||після} haben, brauchen, es gibt", "Ich brauche einen Schrank. · Es gibt einen Aufzug."]],
    # sich freuen (de87 и др.) — пример с местоимением
    "reflexiv": [["{пример||приклад}", "Ich freue mich. · Ich putze mir die Zähne.", ""],
                 # 26.12: sich в придаточном ×11 в 2 уроках B1 (de82_U15 2.5 «wenn endlich das Handy sich verbindet», сам 0) + объяснение
                 # преподавателя «в придаточном с wenn sich стоит рано: сразу после союза или сразу после подлежащего; endlich — после sich»
                 ["{sich — ближе к началу||sich — ближче до початку}", "Wenn sich das Handy endlich verbindet, … ({или||або} wenn das Handy sich endlich …)", ""]],
    # welcher — правило урока de81_U14, ошибка «Welchen» (2.1)
    "dieser": [["welcher", "welcher", "welche", "welches", "welche"]],
    # B1
    "futur": [["werden … {инфинитив в конце||інфінітив у кінці}", "Ich werde dich morgen anrufen.", ""]],
    "wenn_als": [["als … V, V …", "Als ich 18 war, bin ich nach Wien gezogen.", ""],
                 ["immer wenn", "{каждый раз, когда||щоразу, коли}", "Immer wenn es regnet, bleibe ich zu Hause."]],
    "genitiv": [["{примеры||приклади}", "wegen des Regens · statt meines Freundes · während der Arbeit"]],
    # объяснение преподавателя: «sich freuen auf — тому, что только будет; über — тому, что уже есть/было»
    "verb_praep": [["sich freuen auf + Akk.", "{то, что будет||те, що буде}: Ich freue mich auf den Urlaub."],
                   ["sich freuen über + Akk.", "{то, что есть или было||те, що є або було}: Ich freue mich über das Geschenk."]],
    # косвенный вопрос ×5 (de81_U14 2.5)
    "indirekt": [["{глагол в конце||дієслово в кінці}", "Weißt du, welches Spiel deine Schwester gerade herunterlädt?"],
                 ["{сначала главное||спочатку головне}", "Der Verkäufer erklärt mir, welche Flatrate am günstigsten ist."]],
    # окончания после der: eigenständig → eigenständige (de902), Partizip как прилагательное (epd4 — открывали g-adj_ein)
    "adj_der": [["Pl.", "die guten Leute · mit den guten Leuten", "", ""],
                ["Partizip {как прил.||як прикм.}", "die gestiegenen Preise · in der erwähnten Studie · das gespendete Sofa", "", ""]],
    "relativ": [["{пример||приклад}", "das Sofa, das gespendet wurde · die Preise, die gestiegen sind", "", "", ""],
                ["{глагол в конце||дієслово в кінці}", "Der Mann, dem ich helfe, wohnt hier.", "", "", ""]],
})
# 22.12: таблицы, которые лучше пересобрать целиком (строки шпаргалки темы заменяются)
DE_ROWS = {
    # 27.12: passiv — правило урока de903_U3_B1 (wird/werden, wurde/wurden, muss … werden, von + Dat.) и ошибки 27.12 в 2.5:
    # «musste das Dashboard neu erstellt jedes Quartal werden», «wurde in der Sitzung vom Vorstandsvorsitzenden es gezeigt» (сам 0, исправил преподаватель)
    "passiv": [["Präsens: wird / werden + Partizip II", "Der Bericht wird geprüft. · Die Berichte werden geprüft."],
               ["Präteritum: wurde / wurden", "Die Seite wurde programmiert. · Die Kennzahlen wurden dargestellt."],
               ["Perfekt: ist … worden", "Die Daten sind aufbereitet worden. ({не||не} geworden)"],
               ["{кто делает → von + Dat.||хто робить → von + Dat.}", "Die IT prüft den Antrag. → Der Antrag wird von der IT geprüft."],
               ["{с модальным: в конце Partizip II + werden||з модальним: у кінці Partizip II + werden}", "Das Dashboard musste jedes Quartal neu erstellt werden."],
               ["es, ihn {— сразу после wurde||— одразу після wurde}", "Am Ende wurde es vom Vorstandsvorsitzenden in der Sitzung gezeigt."]],
    # 25.12: konj2 — примеры из уроков 25.12 (de84_U8: hätte gern, Könnten Sie … без nicht, würde Oma gern … tanzen; de94_U15: An Ihrer Stelle würde ich …),
    # ⚠ урока «ich hatte = у меня было, ich hätte gern = я бы хотел»
    "konj2": [["sein", "ich wäre · wir wären"], ["haben", "ich hätte ({не||не} hatte — {было||було})"], ["können", "ich könnte · Könnten Sie …?"],
              ["sollen", "du solltest · Sie sollten"], ["{другие: würde + Inf.||інші: würde + Inf.}", "Wir würden gern nach Island fliegen."],
              ["{вежливо||ввічливо}", "Ich hätte gern ein Stück mit Schokolade. · Könnten Sie bitte etwas Brot bringen? ({без nicht||без nicht})"],
              ["{инфинитив — в конце||інфінітив — у кінці}", "Zum Schluss würde Oma gern mit Opa tanzen. · Könnte ich vorher die Torte probieren?"],
              ["{совет||порада}", "An Ihrer Stelle würde ich … · Du solltest …"]],
    # 24.12: строка «без ge-» — глаголы из уроков (reserviert, verpasst, untersucht)
    "perfekt": [["haben", "gemacht, gekauft, gesehen, gegessen"], ["sein", "gegangen, gefahren, gekommen, geblieben"],
                ["{без ge-||без ge-}", "-ieren: reserviert, telefoniert · be-, ver-, er-, unter-: bezahlt, verpasst, erzählt, untersucht"]],
    # 22.12 (вечер): de29_U8 (B1, тема урока — притяжательные в Akk./Dat., sein или ihr) — таблица зажглась ×12, а в ней были только формы Nom.;
    # ошибки 2.0/2.1/2.12: meinen Bruder, unserer Nachbarin (helfen), seiner Schwiegermutter (danken), von deiner Großtante, ihre, unseren
    "possessiv": [["ich → mein · du → dein", "{мой · твой||мій · твій}"], ["er, es → sein · sie → ihr", "{его · её||його · її}"],
                  ["wir → unser · ihr → euer · sie → ihr · Sie → Ihr", "{наш · ваш · их · Ваш||наш · ваш · їхній · Ваш}"],
                  ["Nom. (m · f · n · Pl.)", "mein Onkel · meine Tante · mein Kind · meine Enkel"],
                  ["Akk.", "meinen Onkel · meine Tante · mein Kind · meine Enkel"],
                  ["Dat. (mit, von, helfen, danken)", "meinem Onkel · meiner Tante · meinem Kind · meinen Enkeln"],
                  ["sein {или||чи} ihr?", "Herr Wolf ruft seine Nichte an. · Frau Koch ruft ihren Neffen an. ({по хозяину: он — sein, она — ihr||за власником: він — sein, вона — ihr})"],
                  ["unser · euer", "unseren Onkel · unserer Tante · eure Eltern ({не||не} euere)"]],
    # вопросы: wohin/wen (a2_1 + объяснения), welcher (de81), wie viel / wie viele, «глагол первым» ×14 в 4 уроках + объяснения «в вопросе ist ставим перед подлежащим», «Gibt es …?»
    "fragen": [["wer? · wen? · wem?", "{кто? · кого? · кому?||хто? · кого? · кому?}"], ["was?", "{что?||що?}"],
               ["wo? · wohin? · woher?", "{где? · куда? · откуда?||де? · куди? · звідки?}"],
               ["wie? · wie viel? · wie viele?", "{как? · сколько? (wie viel Geld, wie viele Äpfel)||як? · скільки? (wie viel Geld, wie viele Äpfel)}"],
               ["wann? · um wie viel Uhr?", "{когда? · во сколько?||коли? · о котрій?}"], ["warum?", "{почему?||чому?}"],
               ["welcher? · welche? · welches?", "{какой? какая? какое? (из этих)||який? яка? яке? (з цих)}"],
               ["{да/нет: глагол первым||так/ні: дієслово першим}", "Hast du Zeit? · Ist es dort kalt? · Gibt es hier einen Aufzug?"]],
    # отрицание: место nicht (de91 + объяснение «nicht — перед erklärt»), keine Betten (de12), doch (объяснение), урок de14_U12 (kein/nicht)
    "negation": [["kein + {сущ.||імен.}", "ein Auto → kein Auto · Zeit → keine Zeit"], ["keinen · keine", "Nimmst du keinen Kassenbon? · Wir brauchen keine Betten."],
                 ["nicht + {глагол, прил.||дієслово, прикм.}", "Ich komme nicht. · Das ist nicht gut."], ["nicht + der, mein …", "Ich brauche den Kassenbon nicht."],
                 # 23.12: место nicht ×15 в 4 уроках (de88_U11, a2_5, de29 …; сам исправил 1) + объяснение «nicht — після об’єкта: коли, потім об’єкт, потім nicht»
                 ["nicht {— после «когда» и «кого», перед концом||— після «коли» й «кого», перед кінцем}", "Ich habe den Vertrag gestern nicht gekündigt. · Der Patient darf nachts nicht telefonieren."],
                 ["doch", "Kommst du nicht? — Doch! ({возражаем на отрицание||заперечуємо заперечення})"]],
    # 23.12: место «когда / где» ×9 в 6 уроках + «место слова» ×27 в 10 уроках (сам исправил 2); строка TeKaMoLo была без пояснения —
    # по объяснению преподавателя (a2_5 2.2): «когда» — ближе всего к первому действию, «где / куда» — ближе всего к концу. Остальные строки — как в теме.
    "wortstellung": [["Verb = 2", "Heute gehe ich ins Kino. · Ich gehe heute ins Kino."],
                     ["{рамка||рамка}", "Ich kann heute nicht kommen. · Ich habe gestern gearbeitet."],
                     ["Verb = 1", "Kommst du morgen? · Komm bitte!"],
                     ["TeKaMoLo: {когда → почему → как → где/куда||коли → чому → як → де/куди}", "Ich fahre morgen wegen der Arbeit mit dem Zug nach Berlin. ({«когда» — сразу после действия, «где/куда» — ближе к концу||«коли» — одразу після дії, «де/куди» — ближче до кінця})"],
                     ["Dat. + Akk.", "Ich gebe dem Kind den Ball. · Ich gebe ihn dem Kind. · Ich gebe ihn ihm."],
                     # 28.12: + «но deshalb, trotzdem, sonst + gehe ich» — V2 после sonst/trotzdem в 3 уроках (см. konnektoren ниже)
                     ["Position 0", "und · aber · oder · denn · sondern + ich gehe ({но||але} deshalb · trotzdem · sonst + gehe ich)"]],
    # 28.12: связки — ошибки порядка после sonst / trotzdem в 3 уроках, у 3 учеников (сам исправил 0): de82_U15 B1 2.5 «sonst zu schwach das Signal ist»,
    # de89_U12 A2 2.5 «sonst verpasse das Konzert ich», de94_U15 B1 2.5 «der Sessel drei Flecken hat»; в таблице не было sonst, примеры были общие
    "konnektoren": [["und, aber, oder, denn, sondern", "…, denn ich bin müde. ({порядок не меняется||порядок не змінюється})"],
                    ["deshalb, trotzdem, sonst, dann {→ сразу глагол||→ одразу дієслово}", "…, deshalb bin ich müde."],
                    ["sonst {— иначе||— інакше}", "Der Router muss ins Wohnzimmer, sonst ist das Signal zu schwach. · Bring mir bitte Geld, sonst verpasse ich das Konzert."],
                    ["trotzdem {— всё равно||— все одно}", "Der Sessel hat drei Flecken, trotzdem nehme ich ihn."],
                    ["weil, dass, obwohl, wenn {→ глагол в конец||→ дієслово в кінець}", "…, weil ich müde bin."]],
    # «ohne zu» читалось как конструкция ohne … zu — переписано
    "zu_inf": [["Lust haben · versuchen", "Ich habe Lust, ins Kino zu gehen."], ["trennbar", "anzurufen · einzukaufen · aufzustehen"],
               ["um … zu", "Ich spare, um ein Auto zu kaufen."], ["{без zu||без zu}", "können, müssen, möchten: Ich kann schwimmen."],
               ["{пример||приклад}", "Ich habe Daten gesammelt, um Entscheidungsgrundlagen zu erstellen."]],
}
EN_ROWS = {
    # 26.12: en15_U7_A1 (тема урока — наречия частоты) — g-freq зажглась ×6 (1.7, 2.1), ошибки 2.1: «am never», «is always», «Do you usually get up»,
    # «always takes», 2.6 «don't never»; в таблице было 6 строк шкалы и одна общая «место» — шкала сжата в 2 строки, место разобрано по случаям
    "freq": [["always · usually · often", "100% · 90% · 70%"], ["sometimes · rarely · never", "50% · 10% · 0%"],
             ["{перед глаголом||перед дієсловом}", "Ben always takes the bus. · I usually skip breakfast."],
             ["{после am / is / are||після am / is / are}", "I am never late. · He is always hungry."],
             ["{вопрос||питання}", "Do you usually get up early? · How often do you shave?"],
             ["never", "I never wear them outside. ({не||не} don't never)"],
             ["a lot · every day · twice a week {— в конце||— в кінці}", "Our puppy barks a lot. · I shave twice a week."]],
    # курс — American English: on the weekend, June 5; без предлога — today, next week
    "time": [["at", "7 o'clock · noon · night"], ["on", "Monday · my birthday · June 5 · the weekend"], ["in", "July · winter · 1999 · the evening"],
             ["{без предлога||без прийменника}", "today · tomorrow · next week · last year · every day"]],
    # артикли зажигаются чаще всех EN (×15) — добавлены a → the и «без артикля»
    "articles": [["a", "a book · a university {(звук ju)||(звук ju)}"], ["an", "an egg · an hour {(h не читается)||(h не читається)}"],
                 ["the", "{известное, единственное||відоме, єдине}: the sun · the door"], ["a → the", "I have a cat. The cat is black."],
                 ["{без артикля||без артикля}", "I love dogs. · Milk is good. · at home · by bus"], ["the + …", "the USA · the Alps · play the piano"]],
}
# 19.12: kittens, treats, lifts — ×3 в 2 уроках (en28, be21) + объяснение «у него два лифта: lifts»
EN_ADD = {"plurals": [["{два и больше → -s||два і більше → -s}", "two lifts · three kittens · some treats"]],
          # 22.12: место наречия частоты (зажигается ×13; «our puppy a lot barks» ×2 + объяснение «сначала действие: barks a lot»)
          # 22.12: «our puppy a lot barks» — строка «a lot» теперь в EN_ROWS["freq"] (26.12)
          "do": [["{короткий ответ||коротка відповідь}", "Yes, I do. · No, she doesn't."], ["{прошлое||минуле}", "Did you …? · I didn't …"]]}

EN_BASE = [
    T("pron", "A1", "I", "Pronouns", "Местоимения", "Займенники",
      ["{кто||хто}", "{перевод||переклад}", "{кого/кому||кого/кому}", "{чей||чий}", "{мой (без сущ.)||мій (без імен.)}"],
      [["I", "{я||я}", "me", "my", "mine"], ["you", "{ты, вы||ти, ви}", "you", "your", "yours"], ["he", "{он||він}", "him", "his", "his"],
       ["she", "{она||вона}", "her", "her", "hers"], ["it", "{оно (вещь)||воно (річ)}", "it", "its", "—"], ["we", "{мы||ми}", "us", "our", "ours"],
       ["they", "{они||вони}", "them", "their", "theirs"]], "pronouns"),
    T("verbs", "A1", "am", "be · have · do", "Глаголы be, have, do", "Дієслова be, have, do",
      ["", "be", "have", "do"],
      [["I", "am", "have", "do"], ["he / she / it", "is", "has", "does"], ["we / you / they", "are", "have", "do"],
       ["{прошедшее||минуле}", "was / were", "had", "did"], ["{3-я форма||3-я форма}", "been", "had", "done"],
       ["{не||не}", "isn't · aren't", "don't have", "don't · doesn't · didn't"]], "tobe"),
    T("tenses", "A2", "V", "Tenses A1–A2", "Времена A1–A2", "Часи A1–A2",
      ["", "{как строится||як будується}", "{пример||приклад}"],
      [["Present Simple", "V / V+s", "She works every day."], ["Present Continuous", "am/is/are + V-ing", "She is working now."],
       ["Past Simple", "V-ed / {2-я форма||2-а форма}", "She worked yesterday."], ["Present Perfect", "have/has + {3-я форма||3-я форма}", "She has already worked."],
       ["Future (will)", "will + V", "She will work tomorrow."], ["be going to", "am/is/are going to + V", "She is going to work."]], "presentsimple"),
    T("irr", "A2", "go", "Irregular verbs", "Неправильные глаголы", "Неправильні дієслова",
      ["V", "Past", "V3", "{перевод||переклад}"],
      [["be", "was / were", "been", "{быть||бути}"], ["go", "went", "gone", "{идти, ехать||йти, їхати}"], ["have", "had", "had", "{иметь||мати}"],
       ["do", "did", "done", "{делать||робити}"], ["make", "made", "made", "{делать, создавать||робити, створювати}"], ["get", "got", "got", "{получать||отримувати}"],
       ["see", "saw", "seen", "{видеть||бачити}"], ["come", "came", "come", "{приходить||приходити}"], ["take", "took", "taken", "{брать||брати}"],
       ["give", "gave", "given", "{давать||давати}"], ["know", "knew", "known", "{знать||знати}"], ["think", "thought", "thought", "{думать||думати}"],
       ["eat", "ate", "eaten", "{есть||їсти}"], ["buy", "bought", "bought", "{покупать||купувати}"], ["write", "wrote", "written", "{писать||писати}"],
       ["say", "said", "said", "{сказать||сказати}"]], "pastirr"),
    T("days", "A1", "Mon", "Days · months · seasons", "Дни, месяцы, времена года", "Дні, місяці, пори року",
      ["", "{перевод||переклад}"],
      [["Monday · Tuesday · Wednesday", "{понедельник · вторник · среда||понеділок · вівторок · середа}"],
       ["Thursday · Friday", "{четверг · пятница||четвер · пʼятниця}"], ["Saturday · Sunday", "{суббота · воскресенье||субота · неділя}"],
       ["January · February · March · April", "{январь · февраль · март · апрель||січень · лютий · березень · квітень}"],
       ["May · June · July · August", "{май · июнь · июль · август||травень · червень · липень · серпень}"],
       ["September · October · November · December", "{сентябрь · октябрь · ноябрь · декабрь||вересень · жовтень · листопад · грудень}"],
       ["spring · summer · autumn · winter", "{весна · лето · осень · зима||весна · літо · осінь · зима}"],
       ["on Monday · in May · in winter · at 8", "{в понедельник · в мае · зимой · в 8||у понеділок · у травні · взимку · о 8-й}"]], "time"),
    T("wh", "A1", "who?", "Question words", "Вопросительные слова", "Питальні слова",
      ["", "{перевод||переклад}"],
      [["who?", "{кто?||хто?}"], ["what?", "{что?||що?}"], ["where?", "{где? куда?||де? куди?}"], ["when?", "{когда?||коли?}"], ["why?", "{почему?||чому?}"],
       ["how?", "{как?||як?}"], ["which?", "{который?||який?}"], ["whose?", "{чей?||чий?}"], ["how much / many?", "{сколько?||скільки?}"],
       ["how old / long / often?", "{сколько лет / как долго / как часто?||скільки років / як довго / як часто?}"]], "questions"),
]
# 19.12: have to / must — правило урока en28_U13 (A2, 3 пункта), ошибки «have to: отрицание» ×2 + объяснение «После so: I do not have to.»
EN_BASE.append(T("must", "A2", "must", "have to · must", "have to и must: нужно, нельзя, не нужно", "have to і must: треба, не можна, не треба",
      ["", "{да||так}", "{нет||ні}", "{вопрос||питання}"],
      [["I / you / we / they", "I have to go.", "I don't have to go.", "Do you have to go?"],
       ["he / she / it", "She has to feed the kitten.", "She doesn't have to go.", "Does she have to go?"],
       ["{вчера — все лица||учора — усі особи}", "We had to wash the dog.", "We didn't have to pay.", "Did you have to wait?"],
       ["must {— надо, правило||— треба, правило}", "You must keep the puppy on a leash.", "", ""],
       ["mustn't {— нельзя||— не можна}", "Pets mustn't eat chocolate.", "", ""],
       ["don't have to {— не нужно||— не треба}", "Cats don't go for walks, so you don't have to buy a leash.", "", ""],
       ["must + V {(без to)||(без to)}", "must go · must keep ({не||не} must to go)", "", ""]], "obligation"))
# 25.12: пробел tipgap «word_order» ×4 (en30_U15 A2 2.5: «I'll if doesn't reply he instead call him» → «If he doesn't reply, I'll call him instead.»,
# «because needs it Grandma» → «because Grandma needs it») — в EN нет темы word_order, таблица с g="word_order" зажигается на этой ошибке
EN_BASE.append(T("order", "A2", "if,", "Word order: if · because", "Порядок слов: if и because", "Порядок слів: if і because", None,
      [["{кто + глагол||хто + дієслово}", "Grandma needs it."],
       ["because", "We can't take the car because Grandma needs it."],
       ["If …, …", "If he doesn't reply, I'll call him instead."],
       ["… if …", "I'll call him instead if he doesn't reply. ({без запятой||без коми})"],
       ["if + Present", "If Kevin runs late, I won't wait outside. ({не||не} if he will …)"],
       ["{вопрос||питання}", "Will you call him if he doesn't reply?"]], "word_order"))
EN_GRAM = ["presentsimple", "do", "articles", "plurals", "can", "thereis", "possess", "continuous", "time", "past", "compare", "future", "quant", "freq", "place",
           "presperf", "adverbs", "make_do", "permission", "too_enough"]
EN_IC = {"presentsimple": "-s", "do": "do?", "articles": "a/an", "plurals": "-es", "can": "can", "thereis": "there", "possess": "'s", "continuous": "-ing", "time": "at",
         "past": "-ed", "compare": "-er", "future": "will", "quant": "some", "freq": "often", "place": "on", "presperf": "has", "adverbs": "-ly", "make_do": "make",
         "permission": "may", "too_enough": "too"}

CYR = re.compile(r"[а-яёіїєґ]", re.I)
def check(items, lang):
    ids = set()
    for x in items:
        assert x["id"] not in ids, x["id"]; ids.add(x["id"])
        assert 1 <= len(x["ic"]) <= 5, x["ic"]
        for row in ([x["h"]] if x["h"] else []) + x["rows"]:
            for c in row:
                bare = re.sub(r"\{[^{}]*\|\|[^{}]*\}", "", c)
                assert not CYR.search(bare), f"{lang} {x['id']}: кириллица без {{ru||uk}}: {c}"
                for m in re.finditer(r"\{([^{}]*)\|\|([^{}]*)\}", c): assert m.group(1).strip() and m.group(2).strip(), c

# 29.12 (преподаватель: «таблицы на среднем ободке должны показывать краткую шпаргалку, а не тексты и примеры»):
# строки ВСЕХ таблиц — в tools/tips_short.txt; списки выше остались только для порядка, уровней, значков, названий и как архив примеров.
# Правишь или добавляешь таблицу — пиши строки в tips_short.txt; без раздела там таблица не собирается.
def short():
    out, cur = {}, None
    for n, ln in enumerate(open(os.path.join(ROOT, "tools", "tips_short.txt"), encoding="utf-8"), 1):
        ln = ln.rstrip("\n")
        if not ln.strip() or ln.startswith("# "): continue
        if ln.startswith("## "): k = tuple(ln[3:].split()); assert k not in out, k; cur = out[k] = {"h": None, "rows": [], "t": None}; continue
        if ln.startswith("t: "): cur["t"] = ln[3:].strip(); continue
        head = ln.startswith("h: "); c = [x.strip() for x in re.split(r"(?:^|\s)\|(?=\s|$)", ln[3:] if head else ln)]
        if head: cur["h"] = c
        else: cur["rows"].append(c)
    for x in out.values():
        w = max(len(r) for r in x["rows"] + ([x["h"]] if x["h"] else [])); x["rows"] = [r + [""] * (w - len(r)) for r in x["rows"]]
    return out
SHORT = short()
def lint(lang, x):                        # шпаргалка, а не текст
    assert len(x["rows"]) <= (16 if x["id"] == "irr" else 10), f"{lang} {x['id']}: строк {len(x['rows'])} — больше 10"
    for r in x["rows"]:
        for c in r:
            for i in (1, 2):
                v = re.sub(r"\{([^{}]*)\|\|([^{}]*)\}", lambda m: m.group(i), c).replace("*", "")
                assert len(v) <= 78, f"{lang} {x['id']}: длинная ячейка ({len(v)}): {v}"
                assert not (re.match(r"[A-ZÄÖÜА-ЯІЇЄ]", v) and re.search(r"(?<!Sg)(?<!Pl)(?<!Dat)(?<!Akk)(?<!Adj)[.!?]$", v) and "…" not in v and " + " not in v and len(re.findall(r"[^\W\d]+", v)) > 4), f"{lang} {x['id']}: предложение-пример: {v}"
            assert c.count("*") % 2 == 0, c

def build(lang, base, order, icons, add=None, over=None):
    gram = {x["id"]: x for x in json.load(open(os.path.join(GRAM, lang + ".json"), encoding="utf-8"))}
    out = list(base)
    for gid in order:
        x = gram.get(gid)
        if not x or x["lv"] not in ("A1", "A2", "B1") or not x.get("table"): print("  нет темы", lang, gid); continue
        rows = [[str(c) for c in r] for r in x["table"]]
        h = None
        if rows and (rows[0][0] == "" or all(re.fullmatch(r"[A-Z][a-z]{0,3}\.|m|f|n|Pl\.|", c) for c in rows[0])): h, rows = rows[0], rows[1:]
        if gid in (over or {}): rows = [list(r) for r in over[gid]]
        rows += (add or {}).get(gid, [])
        out.append(T("g-" + gid, x["lv"], icons.get(gid, gid[:3]), x["t"], x["ru"], x["uk"], h, rows, gid))
    out.sort(key=lambda x: x["lv"])          # сначала A1, потом A2 (порядок внутри уровня сохраняется)
    for x in out:
        k = SHORT.pop((lang, x["id"]), None); assert k, f"нет шпаргалки в tips_short.txt: {lang} {x['id']}"
        x["h"], x["rows"] = k["h"], k["rows"]; x["t"] = k["t"] or x["t"]; lint(lang, x)
    check(out, lang)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, lang + ".json"), "w", encoding="utf-8") as f: json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(f"{lang}: {len(out)} таблиц (A1 {sum(x['lv'] == 'A1' for x in out)}, A2 {sum(x['lv'] == 'A2' for x in out)}, B1 {sum(x['lv'] == 'B1' for x in out)})")

build("de", DE_BASE, DE_GRAM, DE_IC, DE_ADD, DE_ROWS)
build("en", EN_BASE, EN_GRAM, EN_IC, EN_ADD, EN_ROWS)
assert not SHORT, f"лишние разделы в tips_short.txt: {list(SHORT)}"
