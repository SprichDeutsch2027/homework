# Sprich-Kern, шаг 6б: словарь лемм RU → UK → /tmp/ruuk/dict.json {ru_лемма: [uk1, uk2?]} или {ru_лемма: {ЧАСТЬ_РЕЧИ: [uk…], …}}
#   python3 tools/ruuk/ruuk_dict.py      (после ruuk_align.py; Apertium — git clone --depth 1 https://github.com/apertium/apertium-rus-ukr /tmp/apertium-rus-ukr)
# Источники и вес: выравнивание корпусов (/tmp/ruuk/align.json — главное), Apertium rus-ukr (.dix, GPL), пары ru / uk словаря сайта tr2,
# для слов без пары — «родственное слово» по правилам написания (информация → інформація, дом → дім), если оно есть в словаре VESUM с той же частью речи.
# Леммы ru — все, что встречаются в данных (выравнивание, Apertium, tr2) и 60 тыс. частых слов (wordfreq).
import re, json, glob, os, collections, itertools, pymorphy3
from wordfreq import top_n_list, zipf_frequency as zipf
P, H = "/tmp/ruuk", os.path.dirname(os.path.abspath(__file__))
W = os.path.join(H, "..", "..", "words")
RU, UK = pymorphy3.MorphAnalyzer(lang="ru"), pymorphy3.MorphAnalyzer(lang="uk")
def norm(s): return s.lower().replace("ё", "е").replace("’", "'").replace("ʼ", "'")
GRP = {"NOUN": "N", "ADJF": "A", "ADJS": "A", "COMP": "A", "VERB": "V", "INFN": "V", "PRTF": "V", "PRTS": "V", "GRND": "V", "ADVB": "D", "PRED": "D", "NUMR": "M", "NPRO": "P"}
def grp(pos): return GRP.get(pos or "", "X")

_ru = {}
def ru_lemmas(w):      # {лемма: группа части речи} для русского слова (все разборы)
    if w not in _ru:
        d = {}
        for p in RU.parse(w):
            l = norm(p.normal_form); g = grp(p.tag.POS)
            if l not in d: d[l] = set()
            d[l].add(g)
        _ru[w] = d
    return _ru[w]
_uk = {}
def uk_lemma_groups(w):  # группы частей речи, в которых w — начальная форма украинского слова из словаря
    if w not in _uk:
        g = set()
        for p in UK.parse(w):
            if norm(p.normal_form) == w and "UNKN" not in p.tag and p.score > 0 and UK.word_is_known(w): g.add(grp(p.tag.POS))
        _uk[w] = g
    return _uk[w]

def uk_gender(u): return {str(p.tag.gender) for p in UK.parse(u) if p.tag.POS == "NOUN" and norm(p.normal_form) == u}

def compat(rg, ug):
    if rg == "A": return bool(ug & set("AVP"))     # причастие, местоимённое прилагательное (который → який: NPRO в VESUM)
    if rg in "NV": return rg in ug
    return bool(ug)

def apertium():
    out = collections.defaultdict(list)
    x = open("/tmp/apertium-rus-ukr/apertium-rus-ukr.rus-ukr.dix", encoding="utf-8").read()
    for m in re.finditer(r'<e(?: r="(\w+)")?[^>]*>\s*<p>\s*<l>([^<]*)((?:<s n="[^"]*"/>)*)</l>\s*<r>([^<]*)((?:<s n="[^"]*"/>)*)</r>', x):
        if m.group(1) == "RL": continue
        l, r = norm(m.group(2).replace("<b/>", " ")), norm(m.group(4).replace("<b/>", " "))
        if l and r and r not in out[l]: out[l].append(r)
    return out

def tr2():
    out = collections.defaultdict(collections.Counter)
    for f in glob.glob(os.path.join(W, "data/tr2/*/l*.json")):
        for v in json.load(open(f, encoding="utf-8")).values():
            if len(v) < 3 or not v[1] or not v[2]: continue
            a = [norm(t.strip()) for t in re.split(r"[,;]", re.sub(r"\([^)]*\)", "", v[1])) if t.strip()]
            b = [norm(t.strip()) for t in re.split(r"[,;]", re.sub(r"\([^)]*\)", "", v[2])) if t.strip()]
            if len(a) == len(b) or len(a) == 1 or len(b) == 1:
                for i, r in enumerate(a):
                    u = b[min(i, len(b) - 1)]
                    if len(r.split()) == 1 and len(u.split()) == 1: out[r][u] += 1
    return out

# родственное слово: правила написания RU → UK (несколько вариантов, проверка по словарю)
END = [("ский", ["ський"]), ("цкий", ["цький"]), ("ться", ["тися"]), ("ть", ["ти"]), ("чь", ["чи"]), ("ый", ["ий"]), ("ий", ["ій", "ий"]), ("ой", ["ий"]), ("ция", ["ція"]), ("ия", ["ія"]), ("ье", ["'я", "я"]),
       ("ость", ["ість"]), ("ение", ["ення"]), ("ание", ["ання"]), ("ие", ["ія", "я"]), ("ство", ["ство"]), ("изм", ["изм"]), ("ия", ["ія"])]
def cognates(r):
    base, ends = r, [""]
    for e, rep in END:
        if r.endswith(e): base, ends = r[:-len(e)], rep; break
    alts = []
    for ch in base:
        alts.append({"ы": ["и"], "и": ["і", "и"], "э": ["е"], "е": ["е", "є"], "ъ": ["'"], "ё": ["ьо", "е"], }.get(ch, [ch]))
    if re.search(r"о[бвгджзклмнпрстфхцчшщ]$", base): alts[-2] = ["о", "і"]          # дом → дім, стол → стіл (только последний закрытый слог)
    out = []
    for combo in itertools.islice(itertools.product(*alts), 64):
        b = "".join(combo)
        for e in ends: out.append(b + e)
    return out

NB = 64
def fnv(s):            # FNV-1a 32 по UTF-16 (как в ruuk.js)
    h = 0x811c9dc5; b = s.encode("utf-16-le")
    for i in range(0, len(b), 2):
        h ^= b[i] | b[i + 1] << 8; h = (h * 0x01000193) & 0xFFFFFFFF
    return h

# служебные и самые частые слова — вручную (выравнивание путает их: весь → завершувати, потому → том)
FIX = {}
for line in """который який|какой який|такой такий|свой свій|мой мій|твой твій|наш наш|ваш ваш|сам сам|весь весь|этот цей|тот той|это це|что що|чтобы щоб|кто хто
где де|куда куди|откуда звідки|когда коли|тогда тоді|почему чому|зачем навіщо|как як|так так|сколько скільки|столько стільки|много багато|мало мало|немного трохи
очень дуже|только лише|уже вже|еще ще|тоже теж|также також|даже навіть|всегда завжди|никогда ніколи|иногда іноді|часто часто|сейчас зараз|теперь тепер
сегодня сьогодні|вчера вчора|завтра завтра|здесь тут|там там|туда туди|сюда сюди|домой додому|дома вдома|если якщо|хотя хоча|или або|и і|а а|но але|не не|ни ні
ничто ніщо|никто ніхто|нигде ніде|никуда нікуди|кто-то хтось|что-то щось|где-то десь|когда-то колись|какой-то якийсь|кто-нибудь хто-небудь|что-нибудь що-небудь
можно можна|нельзя не можна|нужно треба|надо треба|необходимо необхідно|должный повинний|хорошо добре|плохо погано|спасибо дякую|пожалуйста будь ласка
здравствуйте добрий день|здравствуй привіт|привет привіт|потому тому|поэтому тому|итак отже|ведь адже|вот ось|вон он|уж вже|лишь лише|почти майже|вдруг раптом
один один|два два|три три|четыре чотири|пять п'ять|шесть шість|семь сім|восемь вісім|девять дев'ять|десять десять|сто сто|тысяча тисяча|оба обидва|первый перший|второй другий
быть бути|мочь могти|хотеть хотіти|знать знати|говорить говорити|сказать сказати|делать робити|сделать зробити|работать працювати|работа робота|жить жити|видеть бачити
смотреть дивитися|ждать чекати|искать шукати|нравиться подобатися|понравиться сподобатися|понимать розуміти|понять зрозуміти|помнить пам'ятати|забыть забути|думать думати
идти йти|пойти піти|ехать їхати|поехать поїхати|ходить ходити|брать брати|взять взяти|дать дати|давать давати|купить купити|спать спати|спрашивать питати|спросить запитати
человек людина|ребенок дитина|год рік|время час|неделя тиждень|вопрос питання|язык мова|город місто|дом будинок|семья родина|отец батько|мать мати|дочь дочка|муж чоловік
жена дружина|мужчина чоловік|женщина жінка|девушка дівчина|мальчик хлопчик|девочка дівчинка|врач лікар|еда їжа|деньги гроші|место місце|страна країна|жизнь життя|мир світ
друг друг|подруга подруга|час година|минута хвилина|утро ранок|вечер вечір|ночь ніч|день день|сегодняшний сьогоднішній|вчерашний вчорашній|завтрашний завтрашній
красивый гарний|большой великий|маленький маленький|новый новий|старый старий|хороший хороший|плохой поганий|последний останній|каждый кожний|другой інший|любой будь-який
пока поки|после після|около біля|кроме крім|вместо замість|среди серед|вокруг навколо|против проти|через через|между між|перед перед|над над|под під|для для|без без|до до
у у|в в|на на|за за|из з|от від|с з|со з|к до|ко до|о про|об про|обо про|по по|при при|про про|из-за через|благодаря завдяки|мимо повз|сквозь крізь|насчет щодо
же ж|бы б|ли чи|да так|нет ні|ну ну|разве хіба|неужели невже|вообще взагалі|конечно звичайно|наверное мабуть|кажется здається|например наприклад|вместе разом|сразу одразу
опять знову|снова знову|скоро скоро|рано рано|поздно пізно|потом потім|сначала спочатку|уже вже|раньше раніше|позже пізніше|быстро швидко|медленно повільно|правда правда|есть їсти|съесть з'їсти|поесть поїсти|деньга гроші|часы годинник|рассказать розказати|любимый улюблений|смочь змогти|цветок квітка|помощь допомога|приложение застосунок|кстати до речі|электричество електрика|адрес адреса|сыр сир|стоить коштувати|ничто ніщо|ничего нічого|прежде перш|бывать бувати""".replace("\n", "|").split("|"):
    a, b = line.strip().split(" ", 1); FIX[a] = [b]

def main():
    AL = json.load(open(f"{P}/align.json", encoding="utf-8")); AP = apertium(); TR = tr2()
    print("выравнивание", len(AL), "apertium", len(AP), "tr2", len(TR))
    lem = set(AL) | set(AP) | set(TR)
    for line in open(f"{P}/ru_lemmas.txt", encoding="utf-8"): lem.add(line.split("\t")[0])      # все леммы морфологии сайта (ruuk_lemmas.js)
    for w in top_n_list("ru", 60000):
        if re.fullmatch(r"[а-яё-]+", w): lem |= set(ru_lemmas(norm(w)))
    out, how = {}, collections.Counter()
    for r in sorted(lem):
        if not re.fullmatch(r"[а-я][а-я'-]*", r): continue
        gs = set()
        for p in RU.parse(r):
            if norm(p.normal_form) == r: gs.add(grp(p.tag.POS))
        if not gs: continue
        if r in FIX: out[r] = FIX[r]; how["вручную"] += 1; continue
        al = dict((u, n) for u, n in AL.get(r, []))
        rgen = {str(p.tag.gender) for p in RU.parse(r) if p.tag.POS == "NOUN" and norm(p.normal_form) == r}
        tot = sum(al.values()) or 1
        res = {}
        for g in sorted(gs):
            cand = collections.Counter()
            for u, n in al.items(): cand[u] += n / tot
            for i, u in enumerate(AP.get(r, [])): cand[u] += 0.35 if i == 0 else 0.15
            for u, n in TR.get(r, {}).items(): cand[u] += min(0.25, 0.08 * n)
            ok = [(s + (0.3 * max(cand.values()) if g == "N" and rgen & uk_gender(u) else 0), u) for u, s in cand.items() if " " not in u and compat(g, uk_lemma_groups(u))]
            ok += [(s * 0.5, u) for u, s in cand.items() if " " in u and s >= 0.3]       # «будь ласка», «тому що» — целиком
            if ok:
                ok.sort(key=lambda x: (-x[0], x[1])); best = [u for s, u in ok[:2] if s >= 0.12 * ok[0][0]]
                res[g] = best; how["корпус/словарь"] += 1; continue
            for c in cognates(r):
                if c != r and compat(g, uk_lemma_groups(c)): res[g] = [c]; how["родственное"] += 1; break
            else:
                if compat(g, uk_lemma_groups(r)): res[g] = [r]; how["то же слово"] += 1
        if not res: continue
        vals = list(res.values())
        out[r] = vals[0] if all(v == vals[0] for v in vals) else res
    # у слов с несколькими частями речи: «шумные» разборы (ли → лі, по → пі как существительное) — вон, если есть перевод из корпуса для другой части речи
    for r, v in list(out.items()):
        if isinstance(v, dict) and "X" in v:
            for g in list(v):
                if g != "X" and v[g] and v[g][0] in cognates(r) + [r]: del v[g]
            if len(v) == 1: out[r] = list(v.values())[0]
    json.dump(out, open(f"{P}/dict.json", "w", encoding="utf-8"), ensure_ascii=False)
    # на сайт: корзины по fnv1a(лемма) % 64 → words/data/ruuk/dXX.json
    D = os.path.join(W, "data", "ruuk"); os.makedirs(D, exist_ok=True)
    B = [{} for _ in range(NB)]
    for r, v in out.items(): B[fnv(r) % NB][r] = v
    for i, b in enumerate(B): json.dump(b, open(os.path.join(D, f"d{i:02x}.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    print("лемм", len(out), dict(how))

if __name__ == "__main__": main()
