# Словарь перевода для корзинки слов (site.js, двойной клик по слову): words/data/tr2/<de|en>/
#   python3 tools/tr_sources.py /tmp/trsrc   — один раз: скачать и ужать источники (см. шапку того файла)
#   python3 tools/tr_build.py [/tmp/trsrc]   — собрать словарь
# f<000..3ff>.json — {форма: номер леммы} или {форма: [номер существительного, номер другого слова]} (Essen / essen, Leben / leben);
#   корзина файла = fnv1a(форма) % 1024 (тот же хеш — trH() в site.js);
# l<N>.json — {номер: [лемма, ru, uk]}, N = номер >> 9 (по 512 лемм в файле).
# Перевод леммы — по порядку: tools/tr_fix.py (служебные слова, вручную) → слова тем тренажёра (курс) → словарь Чтива
#   (если часть речи перевода совпадает) → ru.wiktionary → de.wiktionary → WikDict. Украинский: те же источники,
#   иначе — пословно из выбранного русского (Apertium rus-ukr + пары из en.wiktionary). Языки не смешиваются:
#   нет украинского — поле пустое (сайт показывает только начальную форму).
# Формы: словарь Чтива + формы и «форма слова …» de.wiktionary + таблицы лемм spaCy; ß-слова (heißt, Grüße, größer) — отсюда.
import json, os, re, sys, glob, gzip, shutil, sqlite3, collections
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "..", "words"); sys.path.insert(0, HERE)
S = sys.argv[1] if len(sys.argv) > 1 else "/tmp/trsrc"
from tr_fix import DE as FIX_DE, EN as FIX_EN
from wordfreq import zipf_frequency as zipf
NB = 1024

def fnv(s):            # FNV-1a 32 по UTF-16 (как charCodeAt в JS)
    h = 0x811c9dc5; b = s.encode("utf-16-le")
    for i in range(0, len(b), 2):
        h ^= b[i] | b[i + 1] << 8; h = (h * 0x01000193) & 0xFFFFFFFF
    return h

R2U = json.load(open(os.path.join(S, "ru2uk.json")))
RUW = json.load(open(os.path.join(S, "ru_wikt.json")))
VERB_RU = re.compile(r"(ть|ться|ти|тись|чь|чься|сти|стись)$")
VERB_UK = re.compile(r"(ти|тися|тись|чи|чися)$")
LAB = re.compile(r"^(?:(?:[а-яё]{1,9}\.(?:-[а-яё]{1,9}\.)?|ед\. ч\.|мн\. ч\.|во мн\. ч\.|обычно|только|тж\.|тк\.)[,\s]*)+")

def first(s): return re.split(r"[,;]", re.sub(r"\([^)]*\)", "", s or ""))[0].strip().lower()

def cleanG(g):         # толкование ru.wiktionary → короткий перевод: без помет, скобок, «напр.»
    g = re.sub(r"\([^()]*\)", "", g); g = re.sub(r"\([^()]*\)", "", g)
    g = re.sub(r"\bнапр\..*$", "", g); g = LAB.sub("", g.strip())
    g = g.split(";")[0]; it = [x.strip(" .:—-") for x in g.split(",")]
    it = [x for x in it if x and len(x) <= 40 and not re.search(r"[A-Za-zÄÖÜäöüß]", x)]
    return ", ".join(it[:3])

def fromRuw(word, want=None):
    ents = RUW.get(word) or []
    if want: ents = sorted(ents, key=lambda e: e[0] != want)
    for pos, gl in ents:
        a = cleanG(gl[0]) if gl else ""
        if not a: continue
        b = cleanG(gl[1]) if len(gl) > 1 else ""
        b = b.split(",")[0].strip() if b else ""
        return a + (f"; {b}" if b and b not in a else "")
    return ""

def ruScore(t, pos=None):   # насколько обычное слово перевода (частота по-русски), с поправкой на часть речи
    w = re.findall(r"[а-яё]+", first(t)); z = sum(zipf(x, "ru") for x in w) / len(w) if w else 0
    if pos == "verb" and not VERB_RU.search(first(t)): z -= 2
    return z - .3 * max(0, len(w) - 2)

def best_ru(C, pos=None):
    return max(C, key=lambda c: ruScore(c, pos)) if C else ""

def toUk(ru):          # русский перевод → украинский пословно; скобки (пояснения) не переносим
    out = []
    for grp in ru.split(";"):
        g = []
        for x in re.sub(r"\([^)]*\)", "", grp).split(","):
            x = x.strip()
            if not x: continue
            v = R2U.get(x) or R2U.get(x.lower())
            if not v and x.endswith("ся"): v = R2U.get(x[:-2]); v = v + "ся" if v else None
            if v and v not in g: g.append(v)
        if g: out.append(", ".join(g[:3]))
    return "; ".join(out[:2])

def joinTr(lst, n=3):
    seen = []
    for x in lst:
        x = x.strip()
        if x and x.lower() not in [s.lower() for s in seen]: seen.append(x)
    return ", ".join(seen[:n])

def wikdict(tl):
    p = os.path.join(S, f"{tl}-ru.sqlite3")
    if not os.path.exists(p): return lambda w: ""
    c = sqlite3.connect(p)
    def f(w):
        r = c.execute("select trans_list from simple_translation where written_rep=? order by max_score desc limit 1", (w,)).fetchone()
        return joinTr(r[0].split(" | "), 3) if r else ""
    return f

def course(tl):        # слова тем тренажёра: ключ → (ru, uk)
    C = collections.defaultdict(lambda: [[], []])
    for f in glob.glob(os.path.join(W, "data" if tl == "de" else "data_en", "topics", "T*.json")):
        for w in json.load(open(f)).get("words", []):
            tr = w.get("tr") or {}; k = re.sub(r"^(der|die|das|the|to)\s+", "", (w.get("w") or "").strip())
            if not k or " " in k or not tr.get("ru") or not tr.get("uk"): continue
            if tr["ru"] not in C[k][0]: C[k][0].append(tr["ru"]); C[k][1].append(tr["uk"])
    return {k: ("; ".join(v[0][:2]), "; ".join(v[1][:2])) for k, v in C.items()}

def lookups(tl):
    p = os.path.join(S, "lookups", f"{tl}_lemma_lookup.json.gz")
    return json.load(gzip.open(p)) if os.path.exists(p) else {}

def emit(tl, lem, forms, alt):
    out = os.path.join(W, "data", "tr2", tl); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    F = collections.defaultdict(dict)
    for f, i in forms.items():
        a = alt.get(f); v = a if isinstance(a, list) else [a, i] if a is not None and a != i else i
        F[fnv(f) % NB][f] = v
    Lm = collections.defaultdict(dict); acc = re.compile("[\u0301\u0300]")
    for i, e in enumerate(lem): Lm[i >> 9][i] = [e[0], acc.sub("", e[1] or ""), acc.sub("", e[2] or ""), round(zipf(e[0].split(" / ")[0], tl) * 10)]
    if tl == "de":            # 25.12.2026: слова с ß — переводы, проверенные вручную (tools/ss_fix_de.txt; «Чтиво» — tools/ss_add.py)
        fx = {p[0]: p[1:3] for p in ([x.strip() for x in l.split(" = ")] for l in open(os.path.join(HERE, "ss_fix_de.txt"), encoding="utf8") if l.strip() and not l.startswith("#"))}
        for m in Lm.values():
            for v in m.values():
                if v[0] in fx: v[1:3] = fx[v[0]]
        from tr_freq_fix import apply                  # частые слова: tools/tr_freq_fix_de.txt
        FF = {k: v for m in F.values() for k, v in m.items()}; LF = {i: v for m in Lm.values() for i, v in m.items()}; apply(LF, FF)
        F.clear(); Lm.clear()
        for k, v in FF.items(): F[fnv(k) % NB][k] = v
        for i, v in LF.items(): Lm[i >> 9][i] = v
    dump = lambda p, o: json.dump(o, open(os.path.join(out, p), "w"), ensure_ascii=False, separators=(",", ":"))
    for k in range(NB): dump(f"f{k:03x}.json", F.get(k, {}))
    for k, v in Lm.items(): dump(f"l{k}.json", v)
    sz = sum(os.path.getsize(os.path.join(out, x)) for x in os.listdir(out))
    noru = sum(1 for e in lem if not e[1]); nouk = sum(1 for e in lem if not e[2])
    print(tl, "форм", len(forms), "двойных", len(alt), "лемм", len(lem), f"(без ru {noru}, без uk {nouk})", "файлов", len(os.listdir(out)), "всего", sz // 1024, "КБ")

class Lex:
    def __init__(s): s.L = []; s.ix = {}; s.forms = {}; s.prio = {}; s.alt = {}; s.cand = collections.defaultdict(dict)
    def add(s, lemma, ru, uk, key=None):
        k = key or lemma
        if k in s.ix: return s.ix[k]
        s.ix[k] = len(s.L); s.L.append([lemma, ru, uk]); return s.ix[k]
    def form(s, f, i, p):              # p: меньше — важнее
        f = f.lower().replace("’", "'")
        if not f or " " in f: return
        if f not in s.forms or p < s.prio[f]: s.forms[f] = i; s.prio[f] = p
        if p <= 5 and (i not in s.cand[f] or p < s.cand[f][i]): s.cand[f][i] = p
    def split(s, isverb=lambda w: False):   # у формы есть и существительное (лемма с большой буквы), и другое слово → [сущ., другое]
        for f, c in s.cand.items():        # причастие (gefragt): ещё и глагол → [сущ. или -1, прилагательное, глагол]
            N = sorted((p, i) for i, p in c.items() if s.L[i][0][:1].isupper() and (len(f) > 3 or s.L[i][0].lower() == f))
            O = sorted((p, i) for i, p in c.items() if not s.L[i][0][:1].isupper())
            V = sorted((p, i) for i, p in c.items() if re.fullmatch(r"[a-zäöüß]+(en|ern|eln)", s.L[i][0]) and s.L[i][0] != f)
            A = [(p, i) for p, i in O if s.L[i][0] == f and not isverb(f)]
            if A and V and re.match(r".+(t|en)$", f): s.alt[f] = [N[0][1] if N else -1, A[0][1], V[0][1]]; s.forms[f] = A[0][1]
            elif N and O: s.alt[f] = N[0][1]; s.forms[f] = O[0][1]

def build_de():
    d = json.load(open(os.path.join(W, "data", "read", "de.json"))); RL, RF = d["L"], d["F"]
    CRS = course("de"); WD = wikdict("de")
    E = collections.defaultdict(list); FO = collections.defaultdict(set)
    for line in open(os.path.join(S, "de_wikt.jsonl")):
        o = json.loads(line); w = o["w"]
        if not w: continue
        if o["fo"]:
            for l in o["fo"]:
                if l: FO[w].add(l)
        if o["p"] in ("name", "abbrev", "phrase", "proverb", "character", "symbol", "suffix", "prefix", "affix", "infix", "contraction"): continue
        if o["ru"] or o["uk"] or (not o["fo"] and w in RUW["de"]): E[w].append(o)
    X = Lex()
    def pos_of(w): return (E.get(w) or [{}])[0].get("p")
    def pick(lemma, rd=None):
        cr = CRS.get(lemma)
        ents = E.get(lemma, []); pos = ents[0]["p"] if ents else None
        want = {"verb": "verb", "noun": "noun", "adj": "adj", "adv": "adv"}.get(pos)
        ru = uk = ""
        if cr: ru, uk = cr
        if not ru and rd and rd[2]:
            r = rd[2]; f = first(r)
            bad = (pos == "verb" and not VERB_RU.search(f)) or (lemma[:1].isupper() and VERB_RU.search(f) and pos == "noun")
            if not bad: ru, uk = r, rd[3] or ""
        if not ru:
            C = [fromRuw(lemma, want)]
            for o in ents:
                if o["ru"]: C.append(joinTr([t[1] for t in o["ru"] if t[0].startswith("1")] or [t[1] for t in o["ru"]], 3)); break
            C.append(WD(lemma)); ru = best_ru([c for c in C if c], pos)
        if not uk:
            for o in ents:
                if o["uk"]: uk = joinTr([t[1] for t in o["uk"] if t[0].startswith("1")] or [t[1] for t in o["uk"]], 3); break
        if uk and ru and rd and rd[3] == uk and first(ru) != first(rd[2] or ""):
            uk = ""                                      # украинский Чтива — к другому значению
        if not uk and rd and rd[3] and (not rd[2] or first(rd[2]) == first(ru)): uk = rd[3]
        if lemma[:1].isupper() and pos != "verb":                       # существительное, а перевод — глагол
            if VERB_RU.search(first(ru)):
                C = [fromRuw(lemma, "noun")] + [joinTr([t[1] for t in o["ru"]], 3) for o in ents if o["ru"]] + [WD(lemma)]
                C = [c for c in C if c and not VERB_RU.search(first(c))]; ru = best_ru(C) if C else ru
            if VERB_UK.search(first(uk)): uk = ""
        if pos == "verb" and re.fullmatch(r"[a-zäöüß]+(en|ern|eln)", lemma) and uk and not VERB_UK.search(first(uk)) and VERB_RU.search(first(ru)):
            uk = toUk(ru) or uk
        if not uk: uk = toUk(ru)
        if uk and not re.search(r"[іїєґ]", uk) and re.search(r"[ыэъё]", uk): uk = ""   # русский в украинском поле
        if ru and re.search(r"[іїєґ]", ru): ru = ""
        return ru, uk
    # 1. ручные служебные слова; если ключ — сама лемма словаря Чтива, правим перевод всей леммы (soll, sollst… → sollen)
    RLX = {e[0] for e in RL}; FIXL = {}
    for keys, (lem, ru, uk) in FIX_DE.items():
        ks = keys.split("#")[0].split()
        if lem in RLX and lem.lower() in ks: FIXL[lem] = (ru, uk, ks); continue
        i = X.add(lem, ru, uk, key="fix:" + keys)
        for k in ks: X.form(k, i, 0)
    # 2. словарь Чтива
    rid = {}
    for j, e in enumerate(RL):
        ru, uk = FIXL[e[0]][:2] if e[0] in FIXL else pick(e[0], e)
        if not (ru or uk): continue
        rid[j] = X.add(e[0], ru, uk)
        X.form(e[0], rid[j], 0 if e[0] in FIXL else 1)
        if e[0] in FIXL:
            for k in FIXL[e[0]][2]: X.form(k, rid[j], 0)
    for f, j in RF.items():
        if j in rid: X.form(f, rid[j], 3)
    # 3. de.wiktionary: леммы, которых нет в Чтиве (частые), и их формы
    for w, ents in E.items():
        if w in X.ix: i = X.ix[w]
        else:
            if max([zipf(w, "de")] + [zipf(f, "de") for o in ents for f in o["f"][:12]]) < 1.8: continue
            ru, uk = pick(w)
            if not ru and not uk: continue
            i = X.add(w, ru, uk); X.form(w, i, 1)
        for o in ents:
            for f in o["f"]: X.form(f, i, 4)
    for f, ls in FO.items():
        for l in ls:
            if l in X.ix: X.form(f, X.ix[l], 5); break
    for f, l in lookups("de").items():
        if l in X.ix: X.form(f, X.ix[l], 6)
    X.split(lambda w: any(o["p"] == "verb" for o in E.get(w, [])))
    emit("de", X.L, X.forms, X.alt)

def build_en():
    d = json.load(open(os.path.join(W, "data", "read", "en.json"))); RL, RF = d["L"], d["F"]
    EW = json.load(open(os.path.join(S, "en_wikt.json"))); WD = wikdict("en"); CRS = course("en")
    X = Lex()
    def fromEW(w):
        ru = uk = ""
        for pos, ss in EW.get(w, []):
            for s, R, U in ss:
                if R and not ru: ru = joinTr(R, 3)
                if U and not uk: uk = joinTr(U, 3)
            if ru and uk: break
        return ru, uk
    def pick(w, rd=None):
        cr = CRS.get(w); ru = uk = ""
        if cr: ru, uk = cr
        if not ru and rd and rd[2]: ru, uk = rd[2], rd[3] or ""
        er, eu = fromEW(w)
        if not ru: ru = fromRuw_en(w) or er or WD(w)
        if not uk: uk = eu if eu and (not er or first(er) == first(ru)) else ""
        if not uk: uk = toUk(ru) or eu
        if uk and not re.search(r"[іїєґ]", uk) and re.search(r"[ыэъё]", uk): uk = ""
        if ru and re.search(r"[іїєґ]", ru): ru = ""
        return ru, uk
    def fromRuw_en(w):
        for pos, gl in RUW["en"].get(w, []):
            a = cleanG(gl[0]) if gl else ""
            if a: return a
        return ""
    for keys, (lem, ru, uk) in FIX_EN.items():
        i = X.add(lem, ru, uk, key="fix:" + keys)
        for k in keys.split(): X.form(k, i, 0)
    rid = {}
    for j, e in enumerate(RL):
        ru, uk = pick(e[0], e)
        if ru or uk: rid[j] = X.add(e[0], ru, uk); X.form(e[0], rid[j], 1)
    for f, j in RF.items():
        if j in rid: X.form(f, rid[j], 3)
    for w in EW:
        if w in X.ix or " " in w or zipf(w, "en") < 2.5: continue
        ru, uk = pick(w)
        if ru or uk: i = X.add(w, ru, uk); X.form(w, i, 1)
    LV = {e[0]: e[1] for e in RL}
    for f, l in lookups("en").items():
        if l not in X.ix or f == l: continue
        if f in X.ix and X.forms.get(f) == X.ix[f] and X.prio.get(f, 9) > 0:      # форма — сама лемма (drove «гурт») и форма глагола (drive)
            a, b = X.L[X.ix[f]], X.L[X.ix[l]]
            if LV.get(f, "C2") in ("A1", "A2", "B1"):
                i = X.add(f"{f} / {l}", f"{a[1]}; ({l}) {first(b[1]) or b[1]}", f"{a[2]}; ({l}) {first(b[2]) or b[2]}" if a[2] and b[2] else a[2] or b[2], key="both:" + f)
                X.form(f, i, 0)
            else: X.form(f, X.ix[l], 0)
        else: X.form(f, X.ix[l], 2)
    # g) фразовые глаголы en.wiktionary: give up, look after…
    PART = {"up", "out", "off", "on", "in", "down", "back", "away", "over", "around", "through", "after", "into", "along", "about", "forward", "apart"}
    for w, ents in EW.items():
        ws = w.split(" ")
        if len(ws) != 2 or ws[1] not in PART or not any(p == "verb" for p, _ in ents): continue
        ru, uk = fromEW(w)
        if not ru: continue
        if not uk: uk = toUk(ru)
        i = X.add(w, ru, uk); X.forms[w] = i; X.prio[w] = 1
    X.split()
    emit("en", X.L, X.forms, X.alt)

if __name__ == "__main__":
    build_de(); build_en()
