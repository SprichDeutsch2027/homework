#!/usr/bin/env python3
"""👯 Похожие слова — в разные дни (24.12.2026). Слова одного ряда (стул, стол, шкаф, полка …) и пары, которые путают (leihen / verleihen), введённые в один день, мешают друг другу: память хранит их рядом и подставляет соседа.
Правило: в коллаже из 15 слов — не больше 3 слов одного ряда и ни одной путающей пары. Остальные слова ряда — второй ярус, «Читай далі» или другой урок.
Тема сама — список («Farben», «Wochentage», «Körperteile»)? Ряд остаётся, но в упражнениях слова ряда не стоят подряд и не бывают вариантами одного пункта, пока каждое не встретилось в своём предложении.

  python3 tools/lexicon/reihe_check.py keys1.md [--tl de|en] [--theme "…"]        или --words "der Stuhl, der Tisch, …"
Подсказка, не запрет: код выхода всегда 0."""
import argparse, os, re, sys
F = {"de": {
 "мебель": "Stuhl Tisch Schrank Regal Sofa Sessel Bett Kommode Lampe Teppich Spiegel Hocker Couch Schreibtisch Nachttisch", "посуда": "Teller Tasse Glas Gabel Löffel Messer Topf Pfanne Schüssel Kanne Becher Flasche",
 "комнаты": "Küche Bad Badezimmer Schlafzimmer Wohnzimmer Kinderzimmer Flur Balkon Keller Arbeitszimmer Esszimmer Dachboden", "одежда": "Hose Jacke Hemd Pullover Kleid Rock Mantel Schuh Schuhe Bluse T-Shirt Socke Socken Mütze Schal Handschuh Handschuhe Gürtel Anzug Jeans Stiefel",
 "фрукты": "Apfel Birne Banane Orange Traube Kirsche Erdbeere Zitrone Pflaume Pfirsich Himbeere Ananas", "овощи": "Tomate Gurke Kartoffel Zwiebel Karotte Möhre Paprika Salat Kohl Knoblauch Pilz Brokkoli Spinat",
 "напитки": "Wasser Saft Tee Kaffee Milch Bier Wein Limonade Kakao", "семья": "Mutter Vater Bruder Schwester Sohn Tochter Tante Onkel Oma Opa Großmutter Großvater Cousin Cousine Enkel Enkelin Neffe Nichte",
 "тело": "Kopf Hals Arm Bein Hand Fuß Knie Bauch Rücken Schulter Finger Zeh Auge Ohr Nase Mund Zahn Haar Haare Ellbogen", "цвета": "rot blau grün gelb schwarz weiß braun grau rosa lila orange violett", "дни недели": "Montag Dienstag Mittwoch Donnerstag Freitag Samstag Sonntag",
 "месяцы": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember", "транспорт": "Bus Bahn Zug Auto Fahrrad U-Bahn S-Bahn Straßenbahn Taxi Flugzeug Schiff Roller Motorrad LKW", "животные": "Hund Katze Pferd Kuh Schwein Vogel Fisch Maus Hase Schaf Huhn Ente Bär Wolf Fuchs",
 "погода": "Regen Schnee Sonne Wind Wolke Nebel Gewitter Sturm Hagel Frost", "профессии": "Arzt Ärztin Lehrer Lehrerin Koch Köchin Verkäufer Verkäuferin Ingenieur Kellner Kellnerin Friseur Friseurin Mechaniker Polizist Krankenschwester Pfleger Bäcker Anwalt Architekt",
 "чувства": "traurig glücklich wütend müde nervös stolz enttäuscht überrascht ängstlich froh zufrieden eifersüchtig neidisch besorgt gelangweilt", "характер": "nett freundlich fleißig faul mutig schüchtern höflich ehrlich geduldig ungeduldig zuverlässig neugierig hilfsbereit ordentlich großzügig geizig",
 "техника": "Computer Laptop Drucker Bildschirm Tastatur Maus Tablet Handy Smartphone Fernseher Kopfhörer Lautsprecher Kamera", "бытовые приборы": "Waschmaschine Spülmaschine Kühlschrank Staubsauger Herd Ofen Backofen Mikrowelle Bügeleisen Toaster Wasserkocher Föhn", "спорт": "Fußball Tennis Volleyball Basketball Handball Schwimmen Joggen Skifahren Yoga Boxen Reiten Radfahren",
 "инструменты музыки": "Gitarre Klavier Geige Flöte Trompete Schlagzeug Cello", "школьные вещи": "Heft Stift Bleistift Kugelschreiber Radiergummi Lineal Buch Ordner Schere Kleber Rucksack", "магазины": "Bäckerei Apotheke Supermarkt Metzgerei Drogerie Buchhandlung Kiosk Kaufhaus"},
 "en": {
 "мебель": "chair table wardrobe shelf sofa couch armchair bed drawer lamp rug mirror desk stool dresser nightstand", "посуда": "plate cup glass fork spoon knife pot pan bowl mug bottle saucer", "комнаты": "kitchen bathroom bedroom hallway balcony basement attic garage",
 "одежда": "pants jacket shirt sweater dress skirt coat shoes blouse sock socks hat scarf gloves belt suit jeans boots", "фрукты": "apple pear banana orange grape cherry strawberry lemon plum peach raspberry pineapple", "овощи": "tomato cucumber potato onion carrot pepper lettuce cabbage garlic mushroom broccoli spinach",
 "напитки": "water juice tea coffee milk beer wine lemonade soda", "семья": "mother father brother sister son daughter aunt uncle grandmother grandfather cousin nephew niece grandson granddaughter", "тело": "head neck arm leg hand foot knee stomach back shoulder finger toe eye ear nose mouth tooth hair elbow",
 "цвета": "red blue green yellow black white brown gray grey pink purple orange", "дни недели": "monday tuesday wednesday thursday friday saturday sunday", "месяцы": "january february march april may june july august september october november december", "транспорт": "bus train car bike bicycle subway tram taxi plane ship scooter motorcycle truck",
 "животные": "dog cat horse cow pig bird fish mouse rabbit sheep chicken duck bear wolf fox", "погода": "rain snow sun wind cloud fog storm thunderstorm hail frost", "профессии": "doctor teacher cook chef engineer waiter waitress hairdresser mechanic nurse baker lawyer architect plumber electrician",
 "чувства": "sad happy angry tired nervous proud disappointed surprised scared excited jealous worried bored anxious", "характер": "nice friendly lazy brave shy polite honest patient impatient reliable curious helpful generous stubborn", "техника": "computer laptop printer screen keyboard mouse tablet phone smartphone tv headphones speaker camera",
 "бытовые приборы": "washer dryer dishwasher refrigerator fridge vacuum stove oven microwave iron toaster kettle", "спорт": "soccer football tennis volleyball basketball swimming jogging skiing yoga boxing cycling", "школьные вещи": "notebook pen pencil eraser ruler book folder scissors glue backpack", "магазины": "bakery pharmacy supermarket drugstore bookstore mall"}}
P = {"de": "leihen/verleihen ausleihen/verleihen kennen/wissen kennen/können bringen/holen mitbringen/mitnehmen lehren/lernen fragen/bitten bekommen/werden scheinen/leuchten vergessen/verlassen kündigen/entlassen steigen/sinken mieten/vermieten kaufen/verkaufen stellen/stehen legen/liegen setzen/sitzen hängen/stecken Miete/Mieter Vermieter/Mieter Rechnung/Quittung Vorteil/Nachteil Abfahrt/Ankunft Eingang/Ausgang Erfahrung/Erlebnis Gehalt/Inhalt Termin/Verabredung Beruf/Berufung arbeitslos/arbeitsfrei anziehen/umziehen anziehen/ausziehen umziehen/ausziehen einsteigen/aussteigen selten/seltsam früher/früh billig/günstig schwer/schwierig verschieden/verschreiben",
     "en": "lend/borrow bring/take teach/learn say/tell affect/effect lose/loose rise/raise lie/lay remember/remind advice/advise principal/principle desert/dessert quite/quiet rent/lease job/career salary/wage fun/funny sensible/sensitive economic/economical historic/historical arrive/leave accept/except personal/personnel ensure/insure hire/fire invoice/receipt customer/client"}
LIST = re.compile(r"(?i)farben|wochentag|monate|jahreszeit|körper|familie|möbel|kleidung|obst|gemüse|tiere|zahlen|berufe|wetter|gefühl|charakter|colou?rs|days|months|seasons|body|family|furniture|clothes|clothing|fruit|vegetable|animals|numbers|jobs|weather|feelings|personality|zimmer|wohnung|rooms|getränke|drinks|haustier|pets|geschirr")
core = lambda w: re.sub(r"(?i)^(der|die|das|sich|ein|eine|the|a|an|to) ", "", re.sub(r"\s*(/[^/]*/|\([^)]*\))|,.*$", "", w)).strip().lower()


def check(words, tl="de", theme=""):
    W = {core(w): re.sub(r"\s*(/[^/]*/|\([^)]*\))", "", w).strip() for w in words if core(w)}; out = []; ls = bool(LIST.search(theme or ""))
    for n, s in F.get(tl, F["de"]).items():
        S = set(s.lower().split()); hit = [v for k, v in W.items() if k in S or (tl == "de" and n in ("мебель", "комнаты") and any(k.endswith(x) and len(x) > 4 for x in map(str.lower, S)))]
        if len(hit) > 3: out.append(f"ряд «{n}» — {len(hit)} слов: {', '.join(hit)}" + (" · тема-список: в упражнениях не ставь их подряд и вариантами одного пункта" if ls else " · оставь 3, остальные — второй ярус, «Читай далі» или другой урок"))
    for p in P.get(tl, "").split():
        a, b = p.lower().split("/")
        if a in W and b in W: out.append(f"путают: {W[a]} / {W[b]} · одно — сегодня, второе — через урок, когда первое уже держится")
    return out


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("file", nargs="?"); a.add_argument("--tl", default="de"); a.add_argument("--theme", default=""); a.add_argument("--words"); x = a.parse_args()
    if x.words: L = [w.strip() for w in re.split(r"[,;\n]", x.words)]
    else:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from lesson_publish import keys_words; L = [w["w"] for w in keys_words(x.file)]
    R = check(L, x.tl, x.theme); print("Похожие слова: " + ("рядов и путающих пар нет" if not R else "")); [print("  ⚠", r) for r in R]
