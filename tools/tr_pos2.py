# Английские слова, которые бывают и существительным, и глаголом (plant, book, water, watch, dance…):
# в словаре перевода words/data/tr2/en/l*.json у такого слова был перевод только одной части речи («plant — растение»).
# Скрипт дописывает перевод второй части речи через « · » после первого значения: «растение · сажать; завод», «смотреть, наблюдать · часы».
#   python3 tools/tr_pos2.py [en_wikt.json] [папка UD]      — запускать ПОСЛЕ tools/tr_build.py (он пересобирает l*.json заново)
# Источники: en_wikt.json из tools/tr_sources.py (переводы ru/uk по значениям и частям речи, en.wiktionary CC BY-SA);
#   сколько раз слово — существительное и сколько — глагол: корпуса UD_English-EWT и UD_English-GUM (git clone --depth 1 … в /tmp/ud).
# Вторую часть речи дописываем, если она встречается в корпусах ≥ 3 раз и это ≥ 4 % употреблений слова (water · поливать — да, table · откладывать — нет).
# Значение — первое, где есть и русский, и украинский перевод (иначе первое с русским; украинское поле тогда не трогаем — языки не смешиваем).
# Повторный запуск ничего не меняет (у слова с « · » перевод уже полный). Слова из tools/tr_fix.py не трогаем.
import json, os, re, sys, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "..", "words", "data", "tr2", "en"); sys.path.insert(0, HERE)
from tr_fix import EN as FIX_EN
EW = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/trsrc/en_wikt.json"))
UD = sys.argv[2] if len(sys.argv) > 2 else "/tmp/ud"
C = collections.defaultdict(collections.Counter)
for f in glob.glob(os.path.join(UD, "UD_English-*", "*.conllu")):
    for l in open(f, encoding="utf-8"):
        p = l.split("\t")
        if len(p) > 4 and p[0].isdigit(): C[p[2].lower()][p[3]] += 1
if not C: sys.exit("нет корпусов UD в " + UD)
VERB_RU = re.compile(r"(ться|чься|тись|ти|[аяеиоуыюё]ть|[ео]чь|^(по|у|за|с|вы|про|на)?(класть|красть|пасть|сесть|есть|честь))$")      # «осторожность», «часть» — не глаголы
FIX = {k.split()[0] for k in FIX_EN} | {v[0] for v in FIX_EN.values()}
items = lambda t: [re.sub(r"\([^)]*\)", "", x).strip().split(" ")[0].lower() for x in re.split(r"[,;]", t or "") if x.strip()]
ADJ = re.compile(r"(ый|[кгхнчщ]ий|ая|яя)$")
ZMIN = 38          # только употребительные слова (zipf ≥ 3,8 — примерно A1–B2): их список ниже проверен вручную
ok = lambda s: s and len(s) <= 24 and len(s.split()) <= 2 and not re.search(r"[A-Za-z()\[\]/]", s)

def ins(t, a):         # вторая часть речи — сразу после первого значения: «растение · сажать; завод» (сайт в коротких местах берёт текст до «;»)
    p = t.split(";", 1); return p[0].strip() + " · " + a + ("; " + p[1].strip() if len(p) > 1 else "")

def pick(word, pos):
    ss = [s for p, S in EW.get(word, []) if p == pos for s in S]
    for need_uk in (True, False):
        for _, ru, uk in ss:
            r = next((x for x in ru if ok(x)), ""); u = next((x for x in uk if ok(x)), "")
            if r and (u or not need_uk): return r, u
    return "", ""

# Проверено вручную 15.12 (список употребительных слов, ZMIN): None — не дописывать (вторая часть речи редкая, другое произношение,
# неверное значение); пара (ru, uk) — свой перевод второй части речи вместо взятого из en.wiktionary.
SKIP = """back house found line shit hold project result figure forward rock fry creep zoom boil ramp coordinate lace surge accord curb stall dispatch dwarf
credit welcome kid bar contract wear catch pop screen square wind pull wake roll reference arm core quarter rain bear border feed stream draft frame shift
mate hide pride finger charity passion dust root desert recall associate hook strip tear swing ease rally pound edit drag con encounter screw deposit
clash compound condition discharge double dry favor outline present trip urge detail feature guide resign speed warrant upgrade twist flesh wrap coin raid spray jam tweet burst strain owe freeze array span bust flavor harvest extract whip construct age file blast""".split()
MAN = {w: None for w in SKIP}
MAN.update({"place": ("класть", "класти"), "care": ("заботиться", "піклуватися"), "call": ("звонок", "дзвінок"), "face": ("сталкиваться", "стикатися"),
  "post": ("публиковать", "публікувати"), "hand": ("передавать", "передавати"), "wait": ("ожидание", "очікування"), "question": ("расспрашивать", "розпитувати"),
  "watch": ("часы", "годинник"), "deal": ("иметь дело", "мати справу"), "form": ("образовывать", "утворювати"), "list": ("перечислять", "перелічувати"),
  "type": ("печатать", "друкувати"), "study": ("изучение", "вивчення"), "cost": ("стоимость", "вартість"), "cut": ("порез", "поріз"),
  "rest": ("отдыхать", "відпочивати"), "lead": ("лидерство", "лідерство"), "film": ("снимать", "знімати"), "view": ("рассматривать", "розглядати"),
  "press": ("пресса", "преса"), "drive": ("поездка", "поїздка"), "step": ("шагать", "крокувати"), "trade": ("торговать", "торгувати"),
  "cover": ("обложка", "обкладинка"), "walk": ("прогулка", "прогулянка"), "bite": ("укус", "укус"), "access": ("получать доступ", "отримувати доступ"),
  "beat": ("ритм", "ритм"), "text": ("писать сообщение", "писати повідомлення"), "hike": ("ходить в поход", "ходити в похід"), "paste": ("вставлять", "вставляти"),
  "bloom": ("цвести", "цвісти"), "focus": ("фокус", "фокус"), "judge": ("судья", "суддя"), "battle": ("сражаться", "битися"), "train": ("тренироваться", "тренуватися"),
  "ship": ("отправлять", "відправляти"), "finish": ("финиш", "фініш"), "shop": ("ходить за покупками", "ходити по магазинах"),
  "interview": ("брать интервью", "брати інтерв'ю"), "worry": ("беспокойство", "турбота"), "score": ("забивать", "забивати"), "target": ("целиться", "цілитися"),
  "waste": ("тратить впустую", "марнувати"), "camp": ("разбивать лагерь", "ставати табором"), "stick": ("приклеивать", "приклеювати"),
  "request": ("запрашивать", "запитувати"), "aid": ("помогать", "допомагати"), "launch": ("запуск", "запуск"), "grant": ("грант", "грант"),
  "load": ("загружать", "завантажувати"), "lock": ("запирать", "замикати"), "graduate": ("оканчивать", "закінчувати"), "reply": ("отвечать", "відповідати"),
  "smell": ("пахнуть", "пахнути"), "capture": ("захватывать", "захоплювати"), "consent": ("соглашаться", "погоджуватися"), "date": ("встречаться", "зустрічатися"),
  "exercise": ("заниматься спортом", "тренуватися"), "fight": ("драться", "битися"), "picture": ("представлять", "уявляти"), "control": ("контроль", "контроль"), "risk": ("рисковать", "ризикувати"), "label": ("наклеивать этикетку", "наклеювати етикетку")})
n = 0; log = []
for f in sorted(glob.glob(os.path.join(D, "l*.json"))):
    L = json.load(open(f, encoding="utf-8")); ch = False
    for k, e in L.items():
        w, ru, uk = e[0], e[1] or "", e[2] or ""
        if not re.fullmatch(r"[a-z]+", w) or w in FIX or " · " in ru or not ru or re.search(r"[A-Za-z]", ru) or (e[3] or 0) < ZMIN: continue
        c = C.get(w); tot = sum(c.values()) if c else 0
        if tot < 5: continue
        it = items(ru); hasV = any(VERB_RU.search(x) for x in it); hasN = any(not VERB_RU.search(x) for x in it)
        if hasV and hasN or any(ADJ.search(x) for x in it): continue        # уже обе части речи; прилагательное (mature — зрелый) — не наш случай
        want = "noun" if hasV else "verb"; cnt = c["NOUN" if want == "noun" else "VERB"]
        if cnt < 3 or cnt / tot < .04: continue
        if w in MAN and MAN[w] is None: continue
        r, u = MAN[w] if w in MAN else pick(w, want)
        if not r or r.lower() in it or (want == "verb") != bool(VERB_RU.search(r.split(" ")[0])): continue
        e[1] = ins(ru, r)
        if u and uk and u.lower() not in items(uk): e[2] = ins(uk, u)
        ch = True; n += 1; log.append(f"{w}: {e[1]} | {e[2]}")
    if ch: json.dump(L, open(f, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("дописана вторая часть речи:", n)
open("/tmp/tr_pos2.log", "w").write("\n".join(log)); print("список — /tmp/tr_pos2.log")
