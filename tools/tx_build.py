# -*- coding: utf-8 -*-
"""Сборка раздела «Тексты»: tools/tx_texts.py → words/data/tx/{de,en}/T###.json + index.json.
Запуск из корня: python3 tools/tx_build.py
- слова темы ({…}) находятся в файле темы (и в предыдущих темах) — в текст кладётся всё, что нужно для подсказки: слово, перевод, рисунок, пример;
- остальные слова получают короткий перевод из словаря Чтива (words/data/read/<язык>.json) или из GL ниже;
- печатает слова без перевода — допиши их в GL и запусти ещё раз."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from tx_texts import DE, EN

ROOT = os.path.join(os.path.dirname(__file__), "..", "words")
SRC = {"de": "data", "en": "data_en"}
GRAM = {tl: {t["id"]: t for t in json.load(open(os.path.join(ROOT, f"data/gram/{tl}.json")))} for tl in ("de", "en")}

# короткие переводы служебных и частых слов: форма → (лемма, ru, uk)
GL = {
 "de": {
  "der": ("der", "артикль м. р.", "артикль ч. р."), "die": ("die", "артикль ж. р. / мн. ч.", "артикль ж. р. / мн."), "das": ("das", "это; артикль ср. р.", "це; артикль сер. р."),
  "dem": ("der", "артикль (дат. п.)", "артикль (дав. в.)"), "den": ("der", "артикль (вин. п.)", "артикль (знах. в.)"),
  "ein": ("ein", "один, какой-то", "один, якийсь"), "eine": ("ein", "одна, какая-то", "одна, якась"), "einen": ("ein", "один (вин. п.)", "один (знах. в.)"),
  "ich": ("ich", "я", "я"), "du": ("du", "ты", "ти"), "er": ("er", "он", "він"), "sie": ("sie", "она; они", "вона; вони"), "es": ("es", "оно; это", "воно; це"),
  "wir": ("wir", "мы", "ми"), "ihr": ("ihr", "вы (на «ты»)", "ви (на «ти»)"), "ihnen": ("Sie", "Вам", "Вам"), "mir": ("ich", "мне", "мені"), "dir": ("du", "тебе", "тобі"),
  "und": ("und", "и", "і"), "aber": ("aber", "но", "але"), "auch": ("auch", "тоже", "теж"), "nur": ("nur", "только", "лише"), "noch": ("noch", "ещё", "ще"),
  "hier": ("hier", "здесь, вот", "тут, ось"), "da": ("da", "там, вот", "там, ось"), "dort": ("dort", "там", "там"), "jetzt": ("jetzt", "сейчас", "зараз"),
  "ja": ("ja", "да", "так"), "nein": ("nein", "нет", "ні"), "zu": ("zu", "к; слишком", "до; занадто"), "mit": ("mit", "с", "з"), "von": ("von", "от; у (чей)", "від; у (чий)"),
  "aus": ("aus", "из", "з"), "in": ("in", "в", "в"), "im": ("in dem", "в (= in dem)", "в (= in dem)"), "am": ("an dem", "в (день); у", "у (день); біля"),
  "um": ("um", "в (час)", "о (годині)"), "für": ("für", "для; за", "для; за"), "auf": ("auf", "на", "на"), "zum": ("zu dem", "к (= zu dem)", "до (= zu dem)"),
  "bin": ("sein", "(я) есть", "(я) є"), "ist": ("sein", "есть (он, она)", "є (він, вона)"), "sind": ("sein", "есть (мы, они)", "є (ми, вони)"),
  "habe": ("haben", "(я) имею", "(я) маю"), "hat": ("haben", "имеет, у него есть", "має, у нього є"), "hast": ("haben", "(ты) имеешь", "(ти) маєш"), "haben": ("haben", "иметь", "мати"),
  "sagt": ("sagen", "говорит", "каже"), "sagen": ("sagen", "говорить, сказать", "казати, сказати"), "sagst": ("sagen", "(ты) говоришь", "(ти) кажеш"),
  "kommt": ("kommen", "приходит", "приходить"), "kommen": ("kommen", "приходить", "приходити"), "gibt": ("geben", "даёт", "дає"),
  "müde": ("müde", "усталый", "утомлений"), "kaffee": ("der Kaffee", "кофе", "кава"), "frau": ("die Frau", "госпожа; женщина", "пані; жінка"), "herr": ("der Herr", "господин", "пан"),
  "geht": ("gehen", "идёт; (о делах) обстоят", "іде; (про справи) йдуть"), "es geht": ("", "", ""), "gut": ("gut", "хорошо", "добре"),
  "alles": ("alles", "всё", "усе"), "klar": ("klar", "ясно", "ясно"), "wie": ("wie", "как", "як"), "wo": ("wo", "где", "де"), "was": ("was", "что", "що"), "wer": ("wer", "кто", "хто"),
  "welche": ("welcher", "какие", "які"), "heute": ("heute", "сегодня", "сьогодні"), "morgen": ("morgen", "завтра", "завтра"), "erster": ("erster", "первый", "перший"), "tag": ("der Tag", "день", "день"),
  "viele": ("viel", "много", "багато"), "leute": ("die Leute", "люди", "люди"), "mann": ("der Mann", "мужчина", "чоловік"), "lacht": ("lachen", "смеётся", "сміється"),
  "neun": ("neun", "девять", "дев’ять"), "winkt": ("winken", "машет рукой", "махає рукою"), "zusammen": ("zusammen", "вместе; (всем)", "разом; (усім)"), "froh": ("froh", "рад", "радий"),
  "oh": ("oh", "о!", "о!"), "bis": ("bis", "до", "до"),
  "wir haben": ("", "", ""), "neue": ("neu", "новая", "нова"), "schülerin": ("die Schülerin", "ученица", "учениця"), "bin": ("sein", "(я) есть", "(я) є"),
  "ukraine": ("die Ukraine", "Украина", "Україна"), "ukrainisch": ("Ukrainisch", "украинский язык", "українська мова"), "cool": ("cool", "круто", "круто"),
  "bitte": ("bitte", "пожалуйста", "будь ласка"), "langsam": ("langsam", "медленно", "повільно"), "sprecht": ("sprechen", "говорите!", "говоріть!"), "schon": ("schon", "уже", "вже"), "viel": ("viel", "много", "багато"),
  "neu": ("neu", "новый", "новий"), "ihre": ("ihr", "её", "її"), "ihrer": ("ihr", "её (дат. п.)", "її (дав. в.)"), "mutter": ("die Mutter", "мама, мать", "мама, мати"), "drei": ("drei", "три", "три"),
  "schwer": ("schwer", "трудный", "важкий"), "jeden": ("jeder", "каждый", "кожен"), "fragt": ("fragen", "спрашивает", "питає"), "heißt": ("heißen", "называется; значит", "називається; означає"),
  "freund": ("der Freund", "друг", "друг"), "freunde": ("der Freund", "друзья", "друзі"), "zwei": ("zwei", "два", "два"), "der stadt": ("", "", ""),
  "name": ("der Name", "имя, фамилия", "ім’я, прізвище"), "schreibt": ("schreiben", "пишет", "пише"), "man": ("man", "(безличное) «пишут, говорят»", "(безособове) «пишуть, кажуть»"),
  "sprich": ("sprechen", "говори!", "говори!"), "stimmt": ("stimmen", "верно", "правильно"), "so": ("so", "так", "так"), "deiner": ("dein", "твоей", "твоєї"), "mama": ("die Mama", "мама", "мама"),
  "null": ("null", "ноль", "нуль"), "eins": ("eins", "один", "один"), "sieben": ("sieben", "семь", "сім"), "vier": ("vier", "четыре", "чотири"), "fünf": ("fünf", "пять", "п’ять"),
  "okay": ("okay", "ладно", "гаразд"), "notiere": ("notieren", "записываю", "записую"),
  "neue": ("neu", "новая", "нова"), "berg": ("", "(фамилия)", "(прізвище)"), "kino": ("", "(название)", "(назва)"), "at": ("", "«собачка» @", "«равлик» @"), "de": ("", "(домен .de)", "(домен .de)"),
  "e-mail": ("die E-Mail", "электронное письмо", "електронний лист"), "nicht": ("nicht", "не", "не"), "adresse": ("die Adresse", "адрес", "адреса"), "berk": ("", "(ошибка)", "(помилка)"),
  "immer": ("immer", "всегда", "завжди"),
  "schau": ("schauen", "смотри!", "дивись!"), "mal": ("mal", "(смягчает просьбу)", "(пом’якшує прохання)"), "lampe": ("die Lampe", "лампа", "лампа"), "zwanzig": ("zwanzig", "двадцать", "двадцять"),
  "zwölf": ("zwölf", "двенадцать", "дванадцять"), "fünfzig": ("fünfzig", "пятьдесят", "п’ятдесят"), "fünfzehn": ("fünfzehn", "пятнадцать", "п’ятнадцять"), "zehn": ("zehn", "десять", "десять"),
  "hm": ("", "хм", "хм"), "gutes": ("gut", "хорошее", "гарна"), "kein": ("kein", "никакой, нет", "жодний, немає"), "mehr": ("mehr", "больше", "більше"), "verkäufer": ("der Verkäufer", "продавец", "продавець"),
  "student": ("der Student", "студент", "студент"), "zweiundzwanzig": ("zweiundzwanzig", "двадцать два", "двадцять два"), "samstag": ("der Samstag", "суббота", "субота"),
  "gehen": ("gehen", "идут (gehen — идти)", "ідуть (gehen — іти)"), "flohmarkt": ("der Flohmarkt", "блошиный рынок", "блошиний ринок"), "buch": ("das Buch", "книга", "книжка"), "tasse": ("die Tasse", "чашка", "чашка"),
  "kauft": ("kaufen", "покупает", "купує"), "stuhl": ("der Stuhl", "стул", "стілець"), "acht": ("acht", "восемь", "вісім"), "sein": ("sein", "его", "його"), "genau": ("genau", "ровно, точно", "рівно, точно"),
  "dann": ("dann", "тогда", "тоді"), "fahre": ("fahren", "(я) еду, везу", "(я) їду, везу"), "fährst": ("fahren", "(ты) едешь, везёшь", "(ти) їдеш, везеш"), "arbeite": ("arbeiten", "(я) работаю", "(я) працюю"),
  "schwimmen": ("das Schwimmen", "плавание", "плавання"), "abendessen": ("das Abendessen", "ужин", "вечеря"), "es": ("es", "оно; это", "воно; це"),
  "vierzehn": ("vierzehn", "четырнадцать", "чотирнадцять"), "seine": ("sein", "его", "його"), "voll": ("voll", "полный", "повний"), "fußball": ("der Fußball", "футбол", "футбол"),
  "lernt": ("lernen", "учит", "вчить"), "mathe": ("die Mathe", "математика", "математика"), "oma": ("die Oma", "бабушка", "бабуся"), "essen": ("essen", "едят (essen — есть, кушать)", "їдять (essen — їсти)"), "alle": ("alle", "все", "всі"),
  "pizza": ("die Pizza", "пицца", "піца"), "toll": ("toll", "здорово", "чудово"), "schläft": ("schlafen", "спит", "спить"), "lange": ("lange", "долго", "довго"),
  "wecker": ("der Wecker", "будильник", "будильник"), "na": ("na", "ну", "ну"), "ah": ("ah", "а!", "а!"), "deutsch": ("Deutsch", "немецкий (язык)", "німецька (мова)"), "heiße": ("heißen", "меня зовут", "мене звати"),
 },
 "en": {
  "the": ("the", "артикль (тот самый)", "артикль (той самий)"), "a": ("a", "артикль (один, какой-то)", "артикль (один, якийсь)"), "an": ("an", "артикль перед гласным", "артикль перед голосним"),
  "i": ("I", "я", "я"), "you": ("you", "ты, вы", "ти, ви"), "he": ("he", "он", "він"), "she": ("she", "она", "вона"), "it": ("it", "оно; это", "воно; це"), "we": ("we", "мы", "ми"), "they": ("they", "они", "вони"),
  "am": ("be", "(я) есть", "(я) є"), "is": ("be", "есть (он, она)", "є (він, вона)"), "are": ("be", "есть (мы, вы, они)", "є (ми, ви, вони)"),
  "and": ("and", "и", "і"), "but": ("but", "но", "але"), "too": ("too", "тоже; слишком", "теж; занадто"), "only": ("only", "только", "лише"), "here": ("here", "здесь, вот", "тут, ось"),
  "this": ("this", "это", "це"), "that": ("that", "то, это", "те, це"), "that's": ("that is", "это (= that is)", "це (= that is)"), "it's": ("it is", "это (= it is)", "це (= it is)"), "she's": ("she is", "она (= she is)", "вона (= she is)"),
  "what's": ("what is", "что / какой (= what is)", "що / який (= what is)"), "i'm": ("I am", "я (= I am)", "я (= I am)"),
  "oh": ("oh", "о!", "о!"), "some": ("some", "немного", "трохи"), "coffee": ("coffee", "кофе", "кава"), "from": ("from", "из", "з"), "to": ("to", "к; в", "до; в"), "not": ("not", "не", "не"),
  "tired": ("tired", "усталый", "утомлений"), "meet": ("meet", "знакомиться", "знайомитися"), "nice": ("nice", "приятно", "приємно"), "we": ("we", "мы", "ми"), "say": ("say", "говорим (say — говорить)", "кажемо (say — казати)"),
  "ok": ("OK", "ладно", "гаразд"), "got": ("get", "понял (got it)", "зрозумів (got it)"), "today": ("today", "сегодня", "сьогодні"), "first": ("first", "первый", "перший"), "day": ("day", "день", "день"),
  "at": ("at", "в, на", "в, на"), "english": ("English", "английский", "англійський"), "corner": ("corner", "уголок", "куточок"), "in": ("in", "в", "в"), "morning": ("morning", "утро", "ранок"),
  "says": ("say", "говорит", "каже"), "with": ("with", "с", "з"), "many": ("many", "много", "багато"), "people": ("people", "люди", "люди"), "come": ("come", "приходят (come — приходить)", "приходять (come — приходити)"),
  "man": ("man", "мужчина", "чоловік"), "laughs": ("laugh", "смеётся", "сміється"), "comes": ("come", "приходит", "приходить"), "evening": ("evening", "вечер", "вечір"), "nine": ("nine", "девять", "дев’ять"),
  "everyone": ("everyone", "все, всем", "всі, усім"), "happy": ("happy", "радостный", "радий"), "his": ("his", "его", "його"), "her": ("her", "её", "її"),
  "everybody": ("everybody", "все", "всі"), "have": ("have", "иметь", "мати"), "new": ("new", "новый", "новий"), "student": ("student", "ученик, студент", "учень, студент"),
  "ukraine": ("Ukraine", "Украина", "Україна"), "where": ("where", "где", "де"), "do": ("do", "(вспомогательный глагол)", "(допоміжне дієслово)"), "live": ("live", "жить", "жити"), "now": ("now", "сейчас", "зараз"),
  "what": ("what", "что, какой", "що, який"), "ukrainian": ("Ukrainian", "украинский", "українська"), "cool": ("cool", "круто", "круто"), "please": ("please", "пожалуйста", "будь ласка"),
  "speak": ("speak", "говорите! (speak — говорить)", "говоріть! (speak — говорити)"), "slowly": ("slowly", "медленно", "повільно"), "lot": ("a lot", "много", "багато"), "already": ("already", "уже", "вже"),
  "mom": ("mom", "мама", "мама"), "three": ("three", "три", "три"), "still": ("still", "ещё, всё ещё", "ще, досі"), "hard": ("hard", "трудный", "важкий"), "every": ("every", "каждый", "кожен"),
  "asks": ("ask", "спрашивает", "питає"), "does": ("do", "(вспомогательный: он/она)", "(допоміжне: він/вона)"), "friend": ("friend", "друг", "друг"), "mean": ("mean", "значить", "означати"),
  "has": ("have", "имеет, у него есть", "має, у нього є"), "two": ("two", "два", "два"), "friends": ("friend", "друзья", "друзі"), "your": ("your", "твой, ваш", "твій, ваш"),
  "sorry": ("sorry", "извините", "вибачте"), "can": ("can", "можешь, может", "можеш, може"), "two dots": ("", "", ""), "dots": ("dot", "точки", "крапки"), "yes": ("yes", "да", "так"),
  "one": ("one", "один", "один"), "seven": ("seven", "семь", "сім"), "four": ("four", "четыре", "чотири"), "five": ("five", "пять", "п’ять"), "no": ("no", "нет", "ні"),
  "all": ("all", "всё", "все"), "down": ("down", "(write down — записать)", "(write down — записати)"), "tells": ("tell", "говорит, сообщает", "каже, повідомляє"),
  "berg": ("", "(фамилия)", "(прізвище)"), "kino": ("", "(название)", "(назва)"), "de": ("", "(домен .de)", "(домен .de)"), "email": ("email", "электронное письмо", "електронний лист"),
  "doesn't": ("does not", "не (он/она/оно)", "не (він/вона/воно)"), "don't": ("do not", "не (я, ты, мы, они)", "не (я, ти, ми, вони)"), "address": ("address", "адрес", "адреса"), "berk": ("", "(ошибка)", "(помилка)"),
  "everything": ("everything", "всё", "усе"), "always": ("always", "всегда", "завжди"),
  "look": ("look", "смотри!", "дивись!"), "lamp": ("lamp", "лампа", "лампа"), "twenty": ("twenty", "двадцать", "двадцять"), "twelve": ("twelve", "двенадцать", "дванадцять"),
  "fifty": ("fifty", "пятьдесят", "п’ятдесят"), "fifteen": ("fifteen", "пятнадцать", "п’ятнадцять"), "ten": ("ten", "десять", "десять"), "hmm": ("", "хм", "хм"), "good": ("good", "хороший", "гарний"),
  "any": ("any", "никаких (в отрицании)", "жодних (у запереченні)"), "work": ("work", "работать", "працювати"), "seller": ("seller", "продавец", "продавець"),
  "twenty-two": ("twenty-two", "двадцать два", "двадцять два"), "never": ("never", "никогда", "ніколи"), "of": ("of", "(a lot of — много)", "(a lot of — багато)"), "on": ("on", "в (день); на", "у (день); на"),
  "saturday": ("Saturday", "суббота", "субота"), "go": ("go", "идут (go — идти)", "ідуть (go — іти)"), "flea": ("flea", "блоха (flea market — барахолка)", "блоха (flea market — барахолка)"), "market": ("market", "рынок", "ринок"),
  "there": ("there", "там", "там"), "book": ("book", "книга", "книжка"), "cup": ("cup", "чашка", "чашка"), "buys": ("buy", "покупает", "купує"), "chair": ("chair", "стул", "стілець"), "for": ("for", "за; для", "за; для"),
  "eight": ("eight", "восемь", "вісім"), "exactly": ("exactly", "ровно, точно", "рівно, точно"), "tomorrow": ("tomorrow", "завтра", "завтра"),
  "tom": ("", "", ""), "has swimming": ("", "", ""), "swimming": ("swimming", "плавание", "плавання"), "until": ("until", "до", "до"), "then": ("then", "тогда", "тоді"), "take": ("take", "везти, отвозить", "везти, відвозити"),
  "home": ("home", "домой", "додому"), "dinner": ("dinner", "ужин", "вечеря"), "fourteen": ("fourteen", "четырнадцать", "чотирнадцять"), "full": ("full", "полный", "повний"),
  "soccer": ("soccer", "футбол", "футбол"), "math": ("math", "математика", "математика"), "grandma": ("grandma", "бабушка", "бабуся"), "family": ("family", "семья", "родина"), "pizza": ("pizza", "пицца", "піца"),
  "great": ("great", "здорово", "чудово"), "sleeps": ("sleep", "спит", "спить"), "late": ("late", "поздно, долго", "пізно, довго"), "alarm": ("alarm", "тревога (alarm clock — будильник)", "тривога (alarm clock — будильник)"),
  "clock": ("clock", "часы", "годинник"), "well": ("well", "ну", "ну"), "very": ("very", "очень", "дуже"), "work_": ("", "", ""), "takes": ("take", "везёт", "везе"), "who": ("who", "кто", "хто"),
  "learns": ("learn", "учит", "вчить"), "hi": ("hi", "привет", "привіт"), "german": ("German", "немецкий (язык)", "німецька (мова)"), "ah": ("ah", "а!", "а!"), "dot": ("dot", "точка", "крапка"), "practices": ("practice", "занимается, тренируется", "займається, тренується"), "goes": ("go", "идёт", "іде"), "does math": ("", "", ""), "it all": ("", "", ""),
 },
}
NAMES = {"Rosa", "Amir", "Brandl", "Klaus", "Treffpunkt", "Nord", "Amirs", "Lea", "Finn", "Sofia", "Sofias", "Kyjiw", "Kyiv", "Lindenbrück", "Yılmaz", "Koch", "Schröder", "Max", "Lisa", "Jana", "Tom",
         "Lilli", "Ben", "Bens", "Maya", "Canada", "Mrs", "Druh", "S", "C", "H", "R", "Ö", "D", "E", "G", "K", "O", "finn", "Amir's", "Sofia's", "Ben's", "Mr", "Gisela", "Stefan", "Hamburg"}

def strip(w, tl):
    w = w.lower().strip()
    w = re.sub(r"^(der|die|das|the|to|a|an|sich) ", "", w)
    return re.sub(r"[?!.]+$", "", w).strip()

def load_topics(tl, upto):
    ts = {}
    for i in range(1, upto + 1):
        p = os.path.join(ROOT, SRC[tl], "topics", f"T{i:03d}.json")
        if os.path.exists(p): ts[i] = json.load(open(p))
    return ts

def find_word(tl, ts, tid, target):
    n = strip(target, tl)
    for i in [tid] + list(range(tid - 1, 0, -1)):
        for w in ts.get(i, {}).get("words", []):
            if not w.get("tr") or w.get("first") != i: continue
            if strip(w["w"], tl) == n or w["k"] == n or strip(w["k"], tl) == n: return i, w
    return None, None

def gloss_tbl(tl):
    d = json.load(open(os.path.join(ROOT, f"data/read/{tl}.json")))
    return d

TOK = re.compile(r"[A-Za-zÄÖÜäöüßÀ-ÿı’'-]+")

def build(tl, BOOK):
    out_dir = os.path.join(ROOT, "data", "tx", tl); os.makedirs(out_dir, exist_ok=True)
    ts = load_topics(tl, max(BOOK))
    rd = gloss_tbl(tl); miss = set(); index = []
    for tid, texts in sorted(BOOK.items()):
        T = ts[tid]; res = []
        for tx in texts:
            W = {}; lines = []; used_g = set()
            for who, raw, ru, uk in tx["lines"]:
                plain, marks, pos = "", [], 0
                for m in re.finditer(r"\{([^{}]+)\}|\[([^\[\]]+)\]", raw):
                    plain += raw[pos:m.start()]; pos = m.end()
                    body = m.group(1) or m.group(2); g = ""
                    if "~" in body: body, g = body.split("~", 1)
                    if g and g not in GRAM[tl]: raise SystemExit(f"{tl} {tx['id']}: нет темы грамматики «{g}»")
                    if g: used_g.add(g)
                    k = ""
                    if m.group(1):
                        form, lem = (body.split("=", 1) + [None])[:2]
                        i, w = find_word(tl, ts, tid, lem or form)
                        if not w: raise SystemExit(f"{tl} {tx['id']}: слово «{lem or form}» не найдено в темах ≤ {tid}")
                        k = w["k"]
                        if k not in W:
                            ex = w.get("ex") or {}
                            W[k] = {"w": re.sub(r"^to ", "", w["w"]) if tl == "en" else w["w"], "tr": w["tr"], "t": i, "lvl": w.get("lvl", ""), "pos": w.get("pos", ""),
                                    "img": w.get("img", ""), "ex": {"s": ex.get("de", ""), "ru": ex.get("ru", ""), "uk": ex.get("uk", "")}}
                        body = form
                    marks.append([len(plain), len(body), k, g]); plain += body
                plain += raw[pos:]
                if "{" in plain or "[" in plain: raise SystemExit(f"незакрытая разметка: {raw}")
                lines.append({"w": who, "s": plain, "m": marks, "ru": ru, "uk": uk})
            # подсказки к остальным словам
            G = {}
            for ln in lines:
                taken = [(a, a + b) for a, b, *_ in ln["m"]]
                for m in TOK.finditer(ln["s"]):
                    if any(a <= m.start() < b for a, b in taken): continue
                    t = m.group(0).strip("-'’"); lo = t.lower().replace("’", "'")
                    if not t or t in NAMES or len(t) < 2 and t.lower() not in ("a", "i"): continue
                    if lo in G: continue
                    # 4-е поле: 1 — перевод относится к самому слову (можно добавить в тренажёр), 0 — это перевод формы (говорит, (я) есть)
                    o = GL[tl].get(lo)
                    if o:
                        if o[1]: G[lo] = [o[0] or "", o[1], o[2], int(bool(o[0]) and strip(o[0], tl) == lo and "(" not in o[1])]
                        continue
                    j = rd["F"].get(lo)
                    if j is not None:
                        e = rd["L"][j]; ru1, uk1 = e[2] or e[3] or e[4], e[3] or e[2] or e[4]
                        if ru1: G[lo] = [e[0], ru1, uk1, 1]; continue
                    miss.add(f"{tl}:{lo}")
            gx = {g: list(v) for g, v in tx.get("gx", {}).items()}
            for g in used_g:
                if g not in gx: raise SystemExit(f"{tl} {tx['id']}: нет объяснения gx для «{g}»")
            q = [[s, o, ok, r, u] for s, o, ok, r, u in tx["q"]]
            gq = [[s, o, ok, r, u] for s, o, ok, r, u in tx["gq"]]
            for s, o, ok, *_ in q + gq:
                assert o is None or 0 <= ok < len(o), (tx["id"], s)
            gt = {g: GRAM[tl][g]["t"] for g in gx}
            res.append({"id": tx["id"], "kind": tx["kind"], "t": tx["t"], "ru": tx["ru"], "uk": tx["uk"], "lv": T.get("level", "A1"), "who": tx["who"],
                        "lines": lines, "W": W, "G": G, "gx": gx, "gt": gt, "q": q, "gq": gq})
        json.dump({"id": tid, "name": T["name"], "texts": res}, open(os.path.join(out_dir, f"T{tid:03d}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
        index.append({"id": tid, "name": T["name"], "texts": [{"id": r["id"], "kind": r["kind"], "t": r["t"], "ru": r["ru"], "uk": r["uk"], "n": len(r["W"])} for r in res]})
    json.dump(index, open(os.path.join(out_dir, "index.json"), "w"), ensure_ascii=False, indent=0)
    return miss

if __name__ == "__main__":
    miss = build("de", DE) | build("en", EN)
    if miss: print("без перевода:", " ".join(sorted(miss)))
    print("ok")
