#!/usr/bin/env python3
"""22.12.2026: слова женского рода на -in, у которых перевод совпал с мужским (Nachbarin «сусід»). Частые — вручную, остальным — пометка «(жінка)» / «(женщина)».
Старое значение дописывается в words/data/tr2/de/old.json (site.js: bkRepair). Запуск после tools/tr_course_fix.py: python3 tools/tr_fem_fix.py [--write]"""
import json, glob, re, sys
FIX = {k: tuple(v.split("|")) for k, v in {
 "Nachbarin": "сусідка|соседка", "Kundin": "клієнтка, покупчиня|клиентка, покупательница", "Verkäuferin": "продавчиня|продавщица", "Leiterin": "керівниця|руководительница", "Tänzerin": "танцівниця|танцовщица", "Sekretärin": "секретарка|секретарша",
 "Politikerin": "політикиня|политик (женщина)", "Kanzlerin": "канцлерка|канцлер (женщина)", "Bundeskanzlerin": "федеральна канцлерка|федеральный канцлер (женщина)", "Kandidatin": "кандидатка|кандидатка", "Sklavin": "рабиня|рабыня", "Polizistin": "поліціянтка|полицейская",
 "Gemahlin": "дружина|супруга", "Bürgermeisterin": "мерка, бургомістерка|мэр (женщина)", "Assistentin": "асистентка, помічниця|ассистентка, помощница", "Anwältin": "адвокатка|адвокат (женщина)", "Trainerin": "тренерка|тренер (женщина)", "Siegerin": "переможниця|победительница",
 "Professorin": "професорка|профессор (женщина)", "Fürstin": "княгиня|княгиня", "Weltmeisterin": "чемпіонка світу|чемпионка мира", "Therapeutin": "терапевтка|терапевт (женщина)", "Botschafterin": "посолка|посол (женщина)", "Beraterin": "консультантка, радниця|консультант (женщина)",
 "Rentnerin": "пенсіонерка|пенсионерка", "Pianistin": "піаністка|пианистка", "Musikerin": "музикантка|музыкантша", "Managerin": "менеджерка|менеджер (женщина)", "Feministin": "феміністка|феминистка", "Designerin": "дизайнерка|дизайнер (женщина)", "Aktivistin": "активістка|активистка",
 "Tierärztin": "ветеринарка|ветеринар (женщина)", "Seniorin": "літня жінка|пожилая женщина", "Senatorin": "сенаторка|сенатор (женщина)", "Eigentümerin": "власниця|владелица", "Bäuerin": "селянка, фермерка|крестьянка", "Agentin": "агентка|агент (женщина)", "Vorgängerin": "попередниця|предшественница",
 "Schulleiterin": "директорка школи|директор школы (женщина)", "Premierministerin": "прем'єр-міністерка|премьер-министр (женщина)", "Leserin": "читачка|читательница", "Gegnerin": "противниця, суперниця|противница, соперница", "Ärztin": "лікарка|врач (женщина)", "Zahnärztin": "стоматологиня|зубной врач (женщина)",
 "Chefin": "начальниця|начальница", "Köchin": "кухарка|повар (женщина)", "Kellnerin": "офіціантка|официантка", "Schülerin": "учениця, школярка|ученица, школьница", "Studentin": "студентка|студентка", "Autorin": "авторка|автор (женщина)", "Fahrerin": "водійка|водитель (женщина)", "Besucherin": "відвідувачка|посетительница",
 "Teilnehmerin": "учасниця|участница", "Zuschauerin": "глядачка|зрительница", "Vermieterin": "орендодавиця|арендодательница", "Mieterin": "орендарка, квартирантка|квартирантка", "Partnerin": "партнерка|партнёрша", "Mitarbeiterin": "співробітниця|сотрудница", "Künstlerin": "художниця, мисткиня|художница",
 "Journalistin": "журналістка|журналистка", "Friseurin": "перукарка|парикмахерша", "Bäckerin": "пекарка|пекарь (женщина)", "Ingenieurin": "інженерка|инженер (женщина)", "Architektin": "архітекторка|архитектор (женщина)", "Chirurgin": "хірургиня|хирург (женщина)"}.items()}
files = {f: json.load(open(f, encoding="utf8")) for f in glob.glob("words/data/tr2/de/l*.json")}; D = {e[0]: e for d in files.values() for e in d.values()}
one = lambda s: [x.strip() for x in re.split("[,;]", re.sub(r"\([^)]*\)", "", (s or "").replace("≈", ""))) if x.strip()][:1]
def masc(w):
    b = w[:-2]
    for c in (b, b + "e", re.sub("ä([^ä]*)$", r"a\1", b), re.sub("Ä", "A", b), re.sub("ö([^ö]*)$", r"o\1", b), re.sub("ü([^ü]*)$", r"u\1", b)):
        if c in D and c != w: return D[c]
old = json.load(open("words/data/tr2/de/old.json", encoding="utf8")); a = b = 0
FEM = re.compile(r"(ка|ця|ня|ша|ла|жінка|женщина|щица|ница|иса|есса)\b")
for w, e in D.items():
    o = [e[2], e[1]]
    if w in FIX: e[2], e[1] = FIX[w]; a += o != [e[2], e[1]]
    elif re.match(r"^[A-ZÄÖÜ].{2,}in$", w) and masc(w):
        m = masc(w)
        for i, tag in ((2, "жінка"), (1, "женщина")):
            x = one(e[i])
            if x and x == one(m[i]) and not FEM.search(e[i]): e[i] = f"{e[i]} ({tag})"
        b += o != [e[2], e[1]]
    if o != [e[2], e[1]] and o[0]: old.setdefault(w, o)
print("вручную:", a, "· с пометкой:", b)
if "--write" in sys.argv:
    for f, d in files.items(): json.dump(d, open(f, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    json.dump(old, open("words/data/tr2/de/old.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
