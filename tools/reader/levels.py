"""Уточняет уровни слов в словарях «Чтива» (words/data/read/{de,en}.json) по спискам CEFR.

Частотность одна слишком строгая к бытовым словам (jeans, furniture, luggage выходили B2–C1),
поэтому уровень берётся из списков, а частотность остаётся только для слов, которых в списках нет.

- de: словарь курса «10 ступеней» (words/data/topics/T*.json, 750 тем): уровень слова (A1…B2-C1),
  для пулов Haupt/Basis/Schrift — уровень темы, но не выше частотного; переводы курса заменяют викисловарные.
- en: CEFR-J Wordlist 1.5 (Tono Laboratory, TUFS) + Octanove Vocabulary Profile C1/C2 (CC BY-SA 4.0),
  github.com/openlanguageprofiles/olp-en-cefrj — копии в tools/reader/lists/.
Запуск из корня репозитория: python3 tools/reader/levels.py  (повторный запуск даёт тот же результат)."""
import csv, glob, json, os, re

LV = ["A1", "A2", "B1", "B2", "C1", "C2"]
lo = lambda a, b: a if LV.index(a) <= LV.index(b) else b
HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = lambda p: os.path.join(HERE, os.path.basename(p).replace(".json", ".freq.json"))       # уровни по частотности — до правок, чтобы правка была повторяемой


def load(p):
    if not os.path.exists(ORIG(p)):
        d = json.load(open(p)); json.dump({r[0]: r[1] for r in d["L"]}, open(ORIG(p), "w"), ensure_ascii=False)
    return json.load(open(p)), json.load(open(ORIG(p)))


def save(p, d):
    json.dump(d, open(p, "w"), ensure_ascii=False, separators=(",", ":"))


# ---------- немецкий: словарь курса ----------
def de():
    p = "words/data/read/de.json"; d, freq = load(p)
    lev, tr = {}, {}
    for f in sorted(glob.glob("words/data/topics/T*.json")):
        t = json.load(open(f)); tn = t["niveau"][:2]
        for w in t["words"]:
            x = re.sub(r"^(der|die|das|sich) ", "", w["w"].strip())
            if " " in x or not re.fullmatch(r"[A-Za-zÄÖÜäöüß-]+", x): continue
            l = w.get("lvl"); l = "B2" if l == "B2-C1" else l if l in LV else None
            if l: lev[x] = lo(lev.get(x, l), l)
            else: lev.setdefault("~" + x, tn); lev["~" + x] = lo(lev["~" + x], tn)
            if w.get("tr") and x not in tr: tr[x] = w["tr"]
    idx = {r[0]: i for i, r in enumerate(d["L"])}
    n_set = n_tr = n_new = 0
    for i, r in enumerate(d["L"]):
        f0 = freq.get(r[0], r[1])
        if r[0] in lev: r[1] = lev[r[0]]
        elif "~" + r[0] in lev: r[1] = lo(f0, lev["~" + r[0]])
        else: r[1] = f0
        n_set += r[1] != f0
        if r[0] in tr: r[2], r[3] = tr[r[0]].get("ru", r[2]), tr[r[0]].get("uk", r[3]); n_tr += 1
    for x, l in lev.items():                         # слов курса нет в словаре — добавляем с переводом курса
        if x.startswith("~") or x in idx or x not in tr: continue
        d["L"].append([x, l, tr[x].get("ru", ""), tr[x].get("uk", ""), "", ""]); d["F"].setdefault(x.lower(), len(d["L"]) - 1); n_new += 1
    # служебные слова: слияния предлогов и местоимения в словаре указывали не туда (am → Allgemeinmedizin, wir → ich)
    FIXDE = {"am": ("am (an dem)", "у, на (дат.)", "у, на"), "im": ("im (in dem)", "в", "в, у"), "nach": ("nach", "после, в (куда)", "після, до (куди)"),
             "zum": ("zum (zu dem)", "к, на", "до, на"), "zur": ("zur (zu der)", "к, на", "до, на"), "vom": ("vom (von dem)", "от, с", "від, з"),
             "beim": ("beim (bei dem)", "у, при", "у, біля"), "ins": ("ins (in das)", "в (куда)", "в, у (куди)"), "ans": ("ans (an das)", "к, на (куда)", "до, на (куди)"),
             "aufs": ("aufs (auf das)", "на (куда)", "на (куди)"), "wegen": ("wegen", "из-за", "через"), "als": ("als", "чем, когда, как", "ніж, коли, як"),
             "er": ("er", "он", "він"), "wir": ("wir", "мы", "ми"), "ihr": ("ihr", "вы, её, ей", "ви, її, їй"), "sie": ("sie", "она, они", "вона, вони"),
             "Sie": ("Sie", "Вы", "Ви"), "uns": ("uns", "нас, нам", "нас, нам"), "euch": ("euch", "вас, вам", "вас, вам"), "sondern": ("sondern", "а, но (а)", "а, але"),
             "oder": ("oder", "или", "або"), "nur": ("nur", "только", "тільки"), "auch": ("auch", "тоже, также", "теж, також"), "kein": ("kein", "никакой, не", "жоден, не"),
             "ihm": ("ihm", "ему", "йому"), "ihn": ("ihn", "его", "його"), "ihnen": ("ihnen", "им", "їм"), "mir": ("mir", "мне", "мені"), "dir": ("dir", "тебе", "тобі"),
             "der": ("der", "артикль (м. р.) / который", "артикль (ч. р.) / який"), "die": ("die", "артикль (ж. р., мн. ч.) / которая", "артикль (ж. р., мн.) / яка"),
             "das": ("das", "артикль (ср. р.) / это", "артикль (с. р.) / це"), "den": ("den", "артикль (вин. м. р. / дат. мн.)", "артикль (знах. ч. р. / дав. мн.)"),
             "dem": ("dem", "артикль (дат. м./ср. р.)", "артикль (дав. ч./с. р.)"), "des": ("des", "артикль (род. м./ср. р.)", "артикль (род. ч./с. р.)"),
             "ein": ("ein", "один, какой-то", "один, якийсь"), "eine": ("eine", "одна, какая-то", "одна, якась"), "einen": ("einen", "один, какого-то", "один, якогось"),
             "einem": ("einem", "одному, какому-то", "одному, якомусь"), "einer": ("einer", "одной, какой-то", "одній, якійсь"), "eines": ("eines", "одного, какого-то", "одного, якогось")}
    for f_, (lem_, r_, u_) in FIXDE.items():
        key = f_.lower(); d["L"].append([lem_, "A1", r_, u_, "", ""]); d["F"][key] = len(d["L"]) - 1
    d["src"] = "de.wiktionary.org (CC BY-SA) via kaikki.org; wordfreq; словарь курса «10 ступеней»"
    save(p, d); print("de: уровень изменён", n_set, "переводов курса", n_tr, "добавлено", n_new)


# ---------- английский: CEFR-J + Octanove ----------
FIX = {  # служебные слова: в Викисловаре первым идёт редкое значение
    "it": ("это, он, она", "це, він, вона"), "of": ("из, о", "з, про"), "a": ("один, какой-то", "один, якийсь"), "an": ("один, какой-то", "один, якийсь"),
    "the": ("этот (артикль)", "цей (артикль)"), "to": ("к, в, до", "до, в"), "in": ("в, внутри", "в, у"), "i": ("я", "я"), "are": ("есть, являются", "є"),
    "is": ("есть, является", "є"), "was": ("был, была", "був, була"), "were": ("были", "були"), "times": ("раз, времена", "рази, часи"),
    "would": ("бы", "б, би"), "now": ("сейчас, теперь", "зараз, тепер"), "down": ("вниз", "вниз, донизу"), "best": ("лучший", "найкращий"),
    "part": ("часть", "частина"), "found": ("нашёл", "знайшов"), "said": ("сказал", "сказав"), "nothing": ("ничего", "нічого"),
    "black": ("чёрный", "чорний"), "friend": ("друг, подруга", "друг, подруга"), "saw": ("увидел", "побачив"), "might": ("мог бы, может", "міг би, може"),
    "free": ("свободный, бесплатный", "вільний, безкоштовний"), "group": ("группа", "група"), "order": ("порядок, заказ", "порядок, замовлення"),
    "party": ("вечеринка, партия", "вечірка, партія"), "hand": ("рука", "рука"), "post": ("пост, почта", "допис, пошта"), "court": ("суд, корт", "суд, корт"),
    "young": ("молодой", "молодий"), "general": ("общий", "загальний"), "special": ("особый", "особливий"), "single": ("одиночный, один", "один, єдиний"),
    "left": ("левый, ушёл", "лівий, пішов"), "face": ("лицо", "обличчя"), "per": ("за, на (каждый)", "за, на (кожен)"), "due": ("из-за, должный", "через, належний"),
    "doing": ("делая", "роблячи"), "used": ("использованный", "використаний"), "being": ("будучи, существо", "будучи, істота"), "over": ("над, через, закончен", "над, через, скінчено"),
    "me": ("меня, мне", "мене, мені"), "too": ("тоже, слишком", "теж, занадто"), "almost": ("почти", "майже"), "ahead": ("вперёд, впереди", "вперед, попереду"), "will": ("будет (будущее время)", "буде (майбутній час)"), "jack": ("домкрат", "домкрат"),
}


def en():
    p = "words/data/read/en.json"; d, freq = load(p)
    lev = {}
    for fn, col in (("cefrj-vocabulary-profile-1.5.csv", "CEFR"), ("octanove-vocabulary-profile-c1c2-1.0.csv", "CEFR")):
        for row in csv.DictReader(open(os.path.join(HERE, "lists", fn), encoding="utf-8-sig")):
            l = (row.get(col) or "").strip()[:2]
            if l not in LV: continue
            for h in row["headword"].split("/"):
                h = h.strip()
                if h: lev[h] = lo(lev.get(h, l), l); lev[h.lower()] = lo(lev.get(h.lower(), l), l)
    # пробелы английского Викисловаря (у cup, area, decision переводы на отдельных страницах): перевод — через немецкий словарь (de: слово → en)
    dd = json.load(open("words/data/read/de.json")); inv = {}
    for r in dd["L"]:
        for e_ in (r[4] or "").split(", ")[:1]:
            e_ = e_.strip().lower()
            if e_ and e_ not in inv and (r[2] or r[3]): inv[e_] = (r[2], r[3])
    pos = {}
    for row in csv.DictReader(open(os.path.join(HERE, "lists", "cefrj-vocabulary-profile-1.5.csv"), encoding="utf-8-sig")):
        for h in row["headword"].split("/"): pos.setdefault(h.strip().lower(), set()).add(row["pos"])
    def forms(w, ps):
        out = set()
        if ps & {"noun", "verb"}: out |= {w[:-1] + "ies"} if re.search(r"[^aeiou]y$", w) else {w + "es"} if re.search(r"(s|x|z|ch|sh)$", w) else {w + "s"}
        if "verb" in ps:
            b = w[:-1] if w.endswith("e") else w[:-1] + "i" if re.search(r"[^aeiou]y$", w) else w
            out |= {b + "ed", (w[:-1] if w.endswith("e") else w) + "ing"}
            if re.search(r"[^aeiou][aeiou][bdgmnprt]$", w) and len(w) <= 5: out |= {w + w[-1] + "ed", w + w[-1] + "ing"}
        return out
    n_add = 0
    for h, l in list(lev.items()):
        k = h.lower()
        if " " in h or k in d["F"] or k not in inv or (h == k and h.capitalize() in lev and h.capitalize() != h): continue
        d["L"].append([h, l, inv[k][0], inv[k][1], "", ""]); i = len(d["L"]) - 1; d["F"][k] = i; n_add += 1
        for f_ in forms(k, pos.get(k, set())): d["F"].setdefault(f_, i)
    for w_, (r_, u_) in FIX.items():
        if w_ not in d["F"]: d["L"].append([w_, lev.get(w_, "A1"), r_, u_, "", ""]); d["F"][w_] = len(d["L"]) - 1; n_add += 1
    # неправильные глаголы: формы → лемма (swept → sweep)
    IRR = """arise arose arisen|awake awoke awoken|bear bore borne|beat beat beaten|become became become|begin began begun|bend bent bent|bet bet bet|bind bound bound|bite bit bitten|bleed bled bled|blow blew blown|break broke broken|breed bred bred|bring brought brought|build built built|burn burnt burnt|burst burst burst|buy bought bought|catch caught caught|choose chose chosen|cling clung clung|come came come|cost cost cost|creep crept crept|cut cut cut|deal dealt dealt|dig dug dug|dive dove dived|draw drew drawn|dream dreamt dreamt|drink drank drunk|drive drove driven|eat ate eaten|fall fell fallen|feed fed fed|feel felt felt|fight fought fought|find found found|flee fled fled|fling flung flung|fly flew flown|forbid forbade forbidden|forget forgot forgotten|forgive forgave forgiven|freeze froze frozen|get got gotten|give gave given|go went gone|grind ground ground|grow grew grown|hang hung hung|hear heard heard|hide hid hidden|hit hit hit|hold held held|hurt hurt hurt|keep kept kept|kneel knelt knelt|know knew known|lay laid laid|lead led led|lean leant leant|leap leapt leapt|learn learnt learnt|leave left left|lend lent lent|let let let|lie lay lain|light lit lit|lose lost lost|make made made|mean meant meant|meet met met|pay paid paid|put put put|quit quit quit|read read read|ride rode ridden|ring rang rung|rise rose risen|run ran run|say said said|see saw seen|seek sought sought|sell sold sold|send sent sent|set set set|shake shook shaken|shed shed shed|shine shone shone|shoot shot shot|show showed shown|shrink shrank shrunk|shut shut shut|sing sang sung|sink sank sunk|sit sat sat|sleep slept slept|slide slid slid|sling slung slung|slit slit slit|smell smelt smelt|speak spoke spoken|speed sped sped|spend spent spent|spill spilt spilt|spin spun spun|spit spat spat|split split split|spread spread spread|spring sprang sprung|stand stood stood|steal stole stolen|stick stuck stuck|sting stung stung|stink stank stunk|stride strode stridden|strike struck struck|string strung strung|strive strove striven|swear swore sworn|sweep swept swept|swell swelled swollen|swim swam swum|swing swung swung|take took taken|teach taught taught|tear tore torn|tell told told|think thought thought|throw threw thrown|tread trod trodden|understand understood understood|wake woke woken|wear wore worn|weave wove woven|weep wept wept|win won won|wind wound wound|wring wrung wrung|write wrote written"""
    n_irr = 0
    for g in IRR.split("|"):
        b_, *fs = g.split()
        if b_ in d["F"]:
            for f_ in fs:
                if f_ not in d["F"]: d["F"][f_] = d["F"][b_]; n_irr += 1
    print("en: добавлено из CEFR-J", n_add, "форм неправильных глаголов", n_irr)
    n = 0
    for r in d["L"]:
        f0 = freq.get(r[0], r[1])
        key = r[0] if r[0] in lev else r[0].lower() if r[0].islower() or r[0].lower() == r[0] else None
        r[1] = lev[key] if key in lev else f0
        n += r[1] != f0
        if r[0] in FIX: r[2], r[3] = FIX[r[0]]
    for w_, (r_, u_) in FIX.items():                    # the → thee, a → of: служебное слово должно указывать на свою статью
        k = d["F"].get(w_)
        if k is not None and d["L"][k][0] != w_:
            j = next((i for i, r in enumerate(d["L"]) if r[0] == w_), None)
            if j is None: d["L"].append([w_, "A1", r_, u_, "", ""]); j = len(d["L"]) - 1
            d["F"][w_] = j
    d["src"] = "en.wiktionary.org (CC BY-SA) via kaikki.org; wordfreq; CEFR-J Wordlist 1.5 (Tono Lab, TUFS); Octanove C1/C2 (CC BY-SA 4.0)"
    save(p, d); print("en: уровень изменён", n, "из", len(d["L"]))


if __name__ == "__main__":
    de(); en()
