#!/usr/bin/env python3
"""Английский вариант словарного тренажёра → words/data_en/.

  words/src_en/s*.txt   темы: NAME, SCENE_UK/RU, HOST, E <герой> (25 строк), W <слово> (11–12 полей, 11-е — уровень)
  words/data/meta.json  порядок 750 тем (ступень, нивó, линия) — общий с немецким курсом
Пишет data_en/meta.json, topics/T###.json, stufen.json, index.json. Каналы и диван — tools/build_kanal.py en.
Запуск: python3 tools/build_en.py
"""
import glob, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "words")
OUT = os.path.join(ROOT, "data_en")
DE_META = json.load(open(os.path.join(ROOT, "data", "meta.json")))["topics"]
HEROES = json.load(open(os.path.join(ROOT, "data", "heroes.json")))
HK = [h["key"] for h in HEROES["heroes"]]

# названия тем ступени 1 по-английски (остальные пока — названия немецкого курса, темы помечены «скоро»)
EN_NAMES = """Hello & Goodbye: greetings and farewells|My name is …: name, origin & language|Spelling & saying numbers|Numbers, age & prices up to 100|Days of the week & time|My family|At the café: ordering drinks|Colors & things around me|Months, seasons & birthday|Today's weather|My apartment: rooms|Furniture & furnishings|At the supermarket: aisles & products|Checkout, bottle deposit & receipt|Morning routine & daily schedule|Hobbies at home & outside|Places in town|Asking the way & directions|Clothes & sizes|Body parts & aches|At the family doctor|Bus & tram: ticket and ride|By train: station & platform|Fruit & vegetables at the market|Bread, cheese & sausage: breakfast|Free time: planning the weekend|After work & relaxing|Pets|Relatives & family party|Friends & making plans|Phone calls & texts|Writing an email & a short message|Post office: letter & parcel|In the language class|Jobs & workplace|Working hours & breaks|Bank account & card|Cooking: simple recipes|Eating out: restaurant basics|Cleaning & laundry|Sorting the trash|Neighbors & the hallway|Sports & exercise|By bike in the city|Vacation: where are we going?|At the hotel|Christmas & New Year's Eve|Emergency: calling for help|Feelings & mood|Photos & memories|Apartment hunting: reading ads|Apartment viewing & application|Character & personality|Describing appearance|Doctor's appointment & reception|Pharmacy & medicine cabinet|Bank: transfers & online banking|Cash, tips & splitting the bill|WhatsApp & group chat|Calling companies: hotline & voicemail|Buying clothes: fitting room & exchange|Shoes & accessories|At the gym|Soccer & club life|Job ads & applications|Job interview|Ordering online & returns|Parcel lockers & parcels at the neighbor's|Snack bars & street food|Cooking for guests|Town hall: registration & appointment|Official letters & forms|Bike: repair & workshop|Car: gas station & parking|Organizing a move""".split("|")
assert len(EN_NAMES) == 75

# рисунки мелками немецкой темы 1, подходящие по смыслу
# тема 2 (и дальше): английское слово → (рисунок немецкой темы, ключ немецкого слова — для подсказок и жестов)
EN_DE = {2: {"my name is": ("heissen", "heißen"), "name": ("name", "name"), "first name": ("vorname", "vorname"), "to be from": ("kommen-aus", "kommen aus"),
 "to live in": ("wohnen-in", "wohnen in"), "to speak": ("sprechen", "sprechen"), "language": ("sprache", "sprache"), "german": ("deutsch", "deutsch"), "english": ("englisch", "englisch"),
 "a little": ("ein-bisschen", "ein bisschen"), "country": ("land", "land"), "city": ("stadt", "stadt"), "to introduce yourself": ("sich-vorstellen", "vorstellen"),
 "to learn": ("lernen", "lernen"), "to understand": ("verstehen", "verstehen"), "to be born": ("geboren-sein", "geboren sein"), "to meet": ("kennenlernen", "kennenlernen"),
 "to be new here": ("neu-hier-sein", "neu hier sein"), "nice to meet you": ("freut-mich", "freut mich"), "what's your name?": ("wie-heisst-du", "wie heißt du?"),
 "where are you from?": ("woher-kommst-du", "woher kommst du?"), "surname": ("nachname", "nachname"), "hometown": ("heimat", "heimat"), "capital": ("hauptstadt", "hauptstadt"),
 "to translate": ("uebersetzen", "übersetzen"), "translation": ("uebersetzung", "übersetzung"), "vocabulary": ("wortschatz", "wortschatz"), "to practise": ("ueben", "üben"),
 "to improve": ("verbessern", "verbessern"), "bilingual": ("zweisprachig", "zweisprachig"), "mother tongue": ("muttersprache", "muttersprache"),
 "foreign language": ("fremdsprache", "fremdsprache"), "fluently": ("fliessend", "fließend"), "accent": ("akzent", "akzent"), "nickname": ("spitzname", "spitzname"),
 "nationality": ("staatsangehoerigkeit", "staatsangehörigkeit"), "to grow up": ("aufwachsen", "aufwachsen"), "to come from": ("stammen-aus", "stammen aus"),
 "dialect": ("dialekt", "dialekt"), "to make yourself understood": ("sich-verstaendigen", "verständigen"), "roots": ("wurzeln", "wurzeln"),
 "maiden name": ("maedchenname", "mädchenname"), "without an accent": ("akzentfrei", "akzentfrei"), "to feel at home": ("sich-heimisch-fuehlen", "heimisch fühlen"),
 "multilingual": ("mehrsprachig", "mehrsprachig"), "tongue twister": ("zungenbrecher", "zungenbrecher")},
 3: {"to spell": ("buchstabieren", "buchstabieren"), "letter": ("buchstabe", "buchstabe"), "to repeat": ("wiederholen", "wiederholen"), "again": ("noch-einmal", "noch einmal"),
 "slowly": ("langsam", "langsam"), "number": ("nummer", "nummer"), "phone number": ("telefonnummer", "telefonnummer"), "email address": ("e-mail-adresse", "e-mail-adresse"),
 "right": ("richtig", "richtig"), "wrong": ("falsch", "falsch"), "to write": ("schreiben", "schreiben"), "alphabet": ("alphabet", "alphabet"),
 "how do you spell that?": ("wie-schreibt-man-das", "wie schreibt man das?"), "is that right?": ("stimmt-das-so", "stimmt das so?"), "area code": ("vorwahl", "vorwahl"),
 "zip code": ("postleitzahl", "postleitzahl"), "cell phone number": ("handynummer", "handynummer"), "dot": ("punkt", "punkt"), "at sign": ("at-zeichen", "at-zeichen"),
 "to write down": ("aufschreiben", "aufschreiben"), "to note down": ("notieren", "notieren"), "clearly": ("deutlich", "deutlich"), "to confirm": ("bestaetigen", "bestätigen"),
 "hyphen": ("bindestrich", "bindestrich"), "capital letter": ("grossbuchstabe", "großbuchstabe"), "small letter": ("kleingeschrieben", "kleingeschrieben"),
 "customer number": ("kundennummer", "kundennummer"), "capital or small?": ("gross-oder-klein", "groß oder klein?"), "to dictate": ("diktieren", "diktieren"),
 "to ask again": ("nachfragen", "nachfragen"), "a as in alpha": ("a-wie-anton", "a wie anton"), "underscore": ("unterstrich", "unterstrich"), "double": ("doppelt", "doppelt"),
 "space": ("leerzeichen", "leerzeichen"), "to misspell": ("sich-verschreiben", "verschreiben"), "spelling": ("schreibweise", "schreibweise"), "legible": ("leserlich", "leserlich"),
 "unclear": ("undeutlich", "undeutlich"), "understandable": ("verstaendlich", "verständlich"), "digit": ("ziffer", "ziffer"), "extension": ("durchwahl", "durchwahl"),
 "to read out": ("ablesen", "ablesen"), "slash": ("schraegstrich", "schrägstrich"), "to mishear": ("sich-verhoeren", "verhören"), "typo": ("tippfehler", "tippfehler"),
 "transposed digits": ("zahlendreher", "zahlendreher"), "special character": ("sonderzeichen", "sonderzeichen"), "error-free": ("fehlerfrei", "fehlerfrei"),
 "to clarify the spelling": ("schreibweise-klaeren", "schreibweise klären"), "as one word": ("zusammenschreiben", "zusammenschreiben"), "separately": ("getrennt-geschrieben", "getrennt geschrieben")},
 4: {"to cost": ("kosten", "kosten"), "price": ("preis", "preis"), "euro": ("euro", "euro"), "cent": ("cent", "cent"), "expensive": ("teuer", "teuer"),
 "cheap": ("billig", "billig"), "age": ("alter", "alter"), "year": ("jahr", "jahr"), "a lot": ("viel", "viel"), "not much": ("wenig", "wenig"),
 "money": ("geld", "geld"), "old": ("alt", "alt"), "how much is it?": ("was-kostet-das", "was kostet das?"), "how old are you?": ("wie-alt-bist-du", "wie alt bist du?"),
 "that comes to": ("das-macht-zusammen", "macht zusammen"), "offer": ("angebot", "angebot"), "almost": ("fast", "fast"), "each": ("pro-stueck", "pro stück"),
 "per person": ("pro-person", "pro person"), "bill": ("geldschein", "geldschein"), "free": ("kostenlos", "kostenlos"), "to calculate": ("rechnen", "rechnen"),
 "to spend": ("ausgeben", "ausgeben"), "to save": ("sparen", "sparen"), "to compare": ("vergleichen", "vergleichen"), "to count": ("zaehlen", "zählen"),
 "about": ("ungefaehr", "ungefähr"), "in total": ("insgesamt", "insgesamt"), "coin": ("muenze", "münze"), "half": ("haelfte", "hälfte"), "discount": ("rabatt", "rabatt"),
 "reasonable": ("guenstig", "günstig"), "in her mid-thirties": ("mitte-dreissig", "mitte dreißig"), "to estimate": ("schaetzen", "schätzen"), "tight": ("knapp", "knapp"),
 "to haggle": ("handeln", "handeln"), "amount": ("betrag", "betrag"), "sum": ("summe", "summe"), "third": ("drittel", "drittel"), "average": ("durchschnitt", "durchschnitt"),
 "decade": ("jahrzehnt", "jahrzehnt"), "change": ("wechselgeld", "wechselgeld"), "loose change": ("kleingeld", "kleingeld"), "twice as much": ("doppelte", "doppelte"),
 "to round up": ("aufrunden", "aufrunden"), "to round down": ("abrunden", "abrunden"), "underage": ("minderjaehrig", "minderjährig"), "to convert": ("umrechnen", "umrechnen"),
 "affordable": ("erschwinglich", "erschwinglich"), "bargain": ("schnaeppchen", "schnäppchen"), "on average": ("im-schnitt", "im schnitt"), "age limit": ("altersgrenze", "altersgrenze"),
 "price range": ("preisspanne", "preisspanne"), "value for money": ("preis-leistungs-verhaeltnis", "preis-leistungs-verhältnis"), "vintage": ("jahrgang", "jahrgang"),
 "overpriced": ("ueberteuert", "überteuert"), "dirt cheap": ("spottbillig", "spottbillig"), "double-digit": ("zweistellig", "zweistellig"),
 "to miscalculate": ("sich-verrechnen", "verrechnen"), "unit price": ("stueckpreis", "stückpreis"), "of legal age": ("volljaehrig", "volljährig")},
 5: {"monday": ("montag", "montag"), "tuesday": ("dienstag", "dienstag"), "wednesday": ("mittwoch", "mittwoch"), "thursday": ("donnerstag", "donnerstag"), "friday": ("freitag", "freitag"), "saturday": ("samstag", "samstag"), "sunday": ("sonntag", "sonntag"), "week": ("woche", "woche"), "weekend": ("wochenende", "wochenende"), "clock": ("uhr", "uhr"), "time": ("uhrzeit", "uhrzeit"), "hour": ("stunde", "stunde"), "minute": ("minute", "minute"), "half past": ("halb", "halb"), "quarter to": ("viertel-vor", "viertel vor"), "quarter past": ("viertel-nach", "viertel nach"), "just before": ("kurz-vor", "kurz vor"), "today": ("heute", "heute"), "yesterday": ("gestern", "gestern"), "morning": ("vormittag", "vormittag"), "noon": ("mittag", "mittag"), "afternoon": ("nachmittag", "nachmittag"), "appointment": ("termin", "termin"), "on time": ("puenktlich", "pünktlich"), "too late": ("zu-spaet", "zu spät"), "to take": ("dauern", "dauern"), "to have time": ("zeit-haben", "zeit haben"), "second": ("sekunde", "sekunde"), "quarter": ("viertel", "viertel"), "at eight sharp": ("punkt-acht", "punkt acht"), "what time is it?": ("wie-spaet-ist-es", "wie spät ist es?"), "at what time?": ("um-wie-viel-uhr", "um wie viel uhr?"), "does that work for you?": ("passt-dir-das", "passt dir das?"), "the day after tomorrow": ("uebermorgen", "übermorgen"), "in the evening": ("abends", "abends"), "to postpone": ("verschieben", "verschieben"), "workday": ("werktag", "werktag"), "midnight": ("mitternacht", "mitternacht"), "to take place": ("stattfinden", "stattfinden"), "calendar": ("kalender", "kalender"), "daily": ("taeglich", "täglich"), "the day before yesterday": ("vorgestern", "vorgestern"), "during the day": ("tagsueber", "tagsüber"), "to the minute": ("auf-die-minute", "auf die minute"), "during the week": ("unter-der-woche", "unter der woche"), "daylight saving time": ("sommerzeit", "sommerzeit"), "to make plans": ("sich-verabreden", "verabreden"), "time zone": ("zeitzone", "zeitzone"), "standard time": ("winterzeit", "winterzeit"), "weekly": ("woechentlich", "wöchentlich"), "in time": ("rechtzeitig", "rechtzeitig"), "point in time": ("zeitpunkt", "zeitpunkt"), "hourly": ("stuendlich", "stündlich"), "plans": ("verabredung", "verabredung"), "on weekdays": ("werktags", "werktags"), "quarter of an hour": ("viertelstunde", "viertelstunde"), "at the latest": ("spaetestens", "spätestens"), "regularly": ("regelmaessig", "regelmäßig"), "to be late": ("sich-verspaeten", "verspäten"), "to schedule": ("einplanen", "einplanen"), "business hours": ("oeffnungszeiten", "öffnungszeiten"), "clock change": ("zeitumstellung", "zeitumstellung"), "time difference": ("zeitunterschied", "zeitunterschied"), "time of day": ("tageszeit", "tageszeit"), "calendar week": ("kalenderwoche", "kalenderwoche"), "every half hour": ("halbstuendlich", "halbstündlich"), "at the earliest": ("fruehestens", "frühestens"), "to reschedule": ("den-termin-verlegen", "den termin verlegen"), "toward evening": ("gegen-abend", "gegen abend"), "to change the clocks": ("uhr-umstellen", "uhr umstellen"), "to move up": ("vorverlegen", "vorverlegen"), "every fifteen minutes": ("im-viertelstundentakt", "im viertelstundentakt")},
 6: {"family": ("familie", "familie"), "parents": ("eltern", "eltern"), "father": ("vater", "vater"), "mother": ("mutter", "mutter"), "brother": ("bruder", "bruder"), "sister": ("schwester", "schwester"), "siblings": ("geschwister", "geschwister"), "child": ("kind", "kind"), "son": ("sohn", "sohn"), "daughter": ("tochter", "tochter"), "man": ("mann", "mann"), "woman": ("frau", "frau"), "married": ("verheiratet", "verheiratet"), "single": ("ledig", "ledig"), "to get married": ("heiraten", "heiraten"), "husband": ("ehemann", "ehemann"), "wife": ("ehefrau", "ehefrau"), "boyfriend": ("partner", "partner"), "girlfriend": ("partnerin", "partnerin"), "baby": ("baby", "baby"), "to work as": ("arbeiten-als", "arbeiten als"), "job": ("von-beruf-sein", "von beruf sein"), "to study": ("studieren", "studieren"), "to live with your parents": ("bei-den-eltern-wohnen", "bei den eltern wohnen"), "marital status": ("familienstand", "familienstand"), "divorced": ("geschieden", "geschieden"), "younger": ("juenger", "jünger"), "only child": ("einzelkind", "einzelkind"), "housework": ("haushalt", "haushalt"), "grandson": ("enkel", "enkel"), "granddaughter": ("enkelin", "enkelin"), "cousin": ("cousin", "cousin"), "aunt": ("tante", None), "to get along": ("sich-gut-verstehen", "gut verstehen"), "uncle": ("onkel", "onkel"), "twin": ("zwilling", "zwilling"), "engaged": ("verlobt", "verlobt"), "grown-up": ("erwachsen", "erwachsen"), "older": ("aelter", "älter"), "to be retired": ("in-rente-sein", "in rente sein"), "to be separated": ("getrennt-leben", "getrennt leben"), "half-sister": ("halbschwester", "halbschwester"), "to take care of": ("sich-kuemmern-um", "kümmern um"), "to bring up": ("erziehen", "erziehen"), "half-brother": ("halbbruder", "halbbruder"), "childless": ("kinderlos", "kinderlos"), "to expect a baby": ("nachwuchs", "nachwuchs"), "in-laws": ("schwiegereltern", "schwiegereltern"), "brother-in-law": ("schwager", "schwager"), "nephew": ("neffe", "neffe"), "niece": ("nichte", "nichte"), "to live together": ("zusammenleben", "zusammenleben"), "single parent": ("alleinerziehend", "alleinerziehend"), "widowed": ("verwitwet", "verwitwet"), "stepfather": ("stiefvater", "stiefvater"), "blended family": ("patchworkfamilie", "patchworkfamilie"), "stepmother": ("stiefmutter", "stiefmutter"), "foster family": ("pflegefamilie", "pflegefamilie"), "family member": ("familienmitglied", "familienmitglied"), "partner": ("lebensgefaehrte", "lebensgefährte"), "custody": ("sorgerecht", "sorgerecht"), "to raise": ("grossziehen", "großziehen"), "to live under one roof": ("unter-einem-dach-wohnen", "unter einem dach wohnen"), "close": ("eng-verbunden", "eng verbunden"), "sister-in-law": ("schwaegerin", "schwägerin"), "to look alike": ("sich-aehnlich-sehen", "ähnlich sehen"), "on bad terms": ("zerstritten", "zerstritten"), "relatives": ("verwandtschaft", "verwandtschaft"), "to take after": ("nach-jemandem-kommen", "nach jemandem kommen"), "the baby of the family": ("nesthaekchen", "nesthäkchen"), "godchild": ("patenkind", "patenkind"), "do you have any brothers or sisters?": ("hast-du-geschwister", "hast du geschwister?"), "do you have kids?": ("hast-du-kinder", "hast du kinder?")}}
IMG = { "hi": "hallo-zusammen", "to introduce": "hand-geben","hello": "hallo", "goodbye": "auf-wiedersehen", "bye": "tschuess", "good morning": "guten-morgen", "good afternoon": "guten-tag",
       "good evening": "guten-abend", "good night": "gute-nacht", "how are you?": "wie-gehts", "i'm fine": "mir-gehts-gut", "and you?": "und-dir",
       "thank you": "danke", "please": "bitte", "see you tomorrow": "bis-morgen", "see you later": "bis-spaeter", "nice to meet you": "haendedruck",
       "see you soon": "bis-bald", "have a nice day": "schoenen-tag-noch", "have a nice weekend": "schoenes-wochenende", "neighbor": "nachbar",
       "to greet": "gruessen", "to wave": "winken", "to hug": "umarmen", "to shake hands": "hand-geben", "polite": "hoeflich", "friendly": "freundlich",
       "not bad": "es-geht-so", "long time no see": "lange-nicht-gesehen", "take care": "machs-gut", "mrs.": "anrede", "formal": "formell",
       "informal": "locker", "rude": "unhoeflich", "small talk": "smalltalk", "to say goodbye": "sich-verabschieden", "to thank": "sich-bedanken",
       "farewell": "abschied", "to nod": "zunicken", "to get in touch": "sich-melden", "to strike up a conversation": "ins-gespraech-kommen",
       "a set phrase": "floskel", "etiquette": "etikette", "distant": "distanziert", "to drop by": "sich-blicken-lassen", "curt": "kurz-angebunden"}

def key(w): return re.sub(r"\s+", " ", w.strip().lower())

errs = []
def parse(f):
    T, cur = {}, None
    for no, line in enumerate(open(f, encoding="utf-8"), 1):
        line = line.rstrip("\n"); where = f"{os.path.basename(f)}:{no}"
        if not line or line.startswith("#"): continue
        if line.startswith("@ "):
            cur = {"id": int(line[2:]), "entry": {}, "words": [], "scene": {}, "f": os.path.basename(f)}; T[cur["id"]] = cur; continue
        if line.startswith("NAME:"): cur["name"] = line[5:].strip(); continue
        m = re.match(r"SCENE_(UK|RU):\s*(.*)", line)
        if m: cur["scene"][m.group(1).lower()] = m.group(2); continue
        if line.startswith("HOST:"):
            p = [x.strip() for x in line[5:].split(" | ")]; cur["host"] = {"who": p[0], "de": p[1], "uk": p[2], "ru": p[3]}; continue
        if line.startswith("E "):
            p = [x.strip() for x in line[2:].split(" | ")]; cur["entry"][p[0]] = {"uk": p[1], "ru": p[2]}; continue
        if line.startswith("W "):
            p = [x.strip() for x in line[2:].split(" | ")]
            if len(p) not in (11, 12): errs.append(f"{where}: нужно 11–12 полей, а их {len(p)}"); continue
            w = {"w": p[0], "k": key(p[0]), "pos": p[1], "tr": {"uk": p[2], "ru": p[3]},
                 "ex": {"de": p[4], "uk": p[5], "ru": p[6]}, "me": {"de": p[7], "uk": p[8], "ru": p[9]}, "lvl": p[10], "where": where}
            if len(p) == 12: w["def"] = p[11]
            for k in ("ex", "me"):
                if "<u>" not in w[k]["de"]: errs.append(f"{where}: в {k} нет <u>…</u>")
                if "<u>" in w[k]["uk"] + w[k]["ru"]: errs.append(f"{where}: <u> в переводе {k}")
            if re.search(r"\{[^}]*\|", w["ex"]["uk"] + w["ex"]["ru"]): errs.append(f"{where}: {{м|ж}} в примере сцены")
            if w["lvl"] not in ("A1", "A2", "B1", "B2"): errs.append(f"{where}: уровень '{w['lvl']}'")
            cur["words"].append(w); continue
        errs.append(f"{where}: непонятная строка")
    return T

SRC = {}
for f in sorted(glob.glob(os.path.join(ROOT, "src_en", "s*.txt"))): SRC.update(parse(f))

os.makedirs(os.path.join(OUT, "topics"), exist_ok=True)
meta, index = [], {}
for t in DE_META:
    tid = t["id"]; src = SRC.get(tid)
    name = (src or {}).get("name") or (EN_NAMES[tid-1] if tid <= 75 else t["name"])
    meta.append({"id": tid, "name": name, "stufe": t["stufe"], "niveau": t["niveau"], "line": t["line"], "ready": bool(src),
                 "n": 0 if not src else sum(1 for w in src["words"] if w["lvl"] == "A1")})
    if not src: continue
    if set(src["entry"]) != set(HK): errs.append(f"{src['f']}: входы героев: нет {sorted(set(HK)-set(src['entry']))}, лишние {sorted(set(src['entry'])-set(HK))}")
    for l in ("uk", "ru"):
        if l not in src["scene"]: errs.append(f"{src['f']}: нет SCENE_{l.upper()}")
    W = src["words"]; lv = lambda *ls: [i for i, w in enumerate(W) if w["lvl"] in ls]
    a1, a2, b1, b2 = lv("A1"), lv("A2"), lv("B1"), lv("B2")
    sets = {"easy": {"core": a1[:10], "chest": []},
            "course": {"core": a1, "chest": a2},
            "hard": {"core": a2[:12], "chest": [], "quick": a1},
            "harder": {"core": (a2 + b1)[:20], "chest": (a2 + b1)[20:] + b2, "quick": (a1 + a2)[:21]}}
    words = []
    for i, w in enumerate(W):
        item = {"n": i, "w": w["w"], "k": w["k"], "lvl": w["lvl"], "first": tid, "pos": w["pos"], "tr": w["tr"], "ex": w["ex"], "me": w["me"]}
        if "def" in w: item["def"] = w["def"]
        im = (IMG if tid == 1 else EN_DE.get(tid, {})).get(w["k"]); im = im[0] if isinstance(im, tuple) else im
        if im and os.path.exists(os.path.join(ROOT, "img", f"T{tid:03d}", f"a_{im}.webp")): item["img"] = f"img/T{tid:03d}/a_{im}.webp"
        words.append(item); index[w["k"]] = tid
    de_t = json.load(open(os.path.join(ROOT, "data", "topics", f"T{tid:03d}.json")))
    out = {"id": tid, "name": meta[-1]["name"], "stufe": t["stufe"], "niveau": t["niveau"], "level": de_t.get("level"), "line": t["line"],
           "context": "", "cast": de_t.get("cast", []), "ready": True, "down": [], "deferred": b1 + b2,
           "scene": src["scene"], "host": src["host"], "entry": src["entry"], "sets": sets, "words": words}
    json.dump(out, open(os.path.join(OUT, "topics", f"T{tid:03d}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    print(f"T{tid:03d}: {len(words)} слов (A1 {len(a1)}, A2 {len(a2)}, B1 {len(b1)}, B2 {len(b2)})")

json.dump({"topics": meta}, open(os.path.join(OUT, "meta.json"), "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(index, open(os.path.join(OUT, "index.json"), "w"), ensure_ascii=False, separators=(",", ":"))
st = json.load(open(os.path.join(ROOT, "data", "stufen.json")))
st["names"]["l12de"] = {"uk": "Як це англійською?", "ru": "Как это по-английски?"}
st["names"]["def2de"] = {"uk": "Яке слово за тлумаченням (англійською)?", "ru": "Какое слово по толкованию (по-английски)?"}
json.dump(st, open(os.path.join(OUT, "stufen.json"), "w"), ensure_ascii=False, separators=(",", ":"))
for e in errs: print("ОШИБКА", e)
print(f"тем: {len(meta)} · с текстами: {len(SRC)} · ошибок: {len(errs)}")
sys.exit(1 if errs else 0)
