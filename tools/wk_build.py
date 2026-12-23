# Данные к слову для страницы «Корзинка» (basket.html): уровень, тема, синонимы, антонимы, примеры с переводом.
#   python3 tools/tr_sources.py /tmp/trsrc   — источники (там же синонимы/антонимы и Tatoeba)
#   python3 tools/tr_build.py /tmp/trsrc     — сначала словарь перевода words/data/tr2 (отсюда — леммы и переводы)
#   python3 tools/wk_build.py /tmp/trsrc     → words/data/wk/<de|en>/w<000..3ff>.json
# Ключ — лемма в нижнем регистре, корзина файла = fnv1a(ключ) % 1024 (trH в site.js). Значение:
#   {"v": уровень A1–C2, "t": тема ("01".."25" — линии курса, "" — разное),
#    "s": [[синоним, ru, uk, уровень]…≤4], "a": [[антоним, ru, uk, уровень]…≤3], "e": [[пример, ru, uk]…≤2]}
# Уровень: слова тем курса → словарь Чтива (CEFR-J, частотность) → частотность wordfreq.
# Тема: линия курса, где слово встречается чаще всего (words/data/topics) → смысловое поле WordNet (по английскому переводу) → «разное».
# Синонимы/антонимы: основное значение в de.wiktionary (DE) / WordNet (EN), иначе OpenThesaurus/WordNet из словаря Чтива; только частые и с переводом.
# Примеры: Tatoeba (CC BY 2.0 FR) с переводом на русский/украинский, короткие и простые; иначе — пример из Викисловаря без перевода.
import json, os, re, sys, glob, bz2, gzip, collections, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from decent import touchy
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "..", "words")
S = sys.argv[1] if len(sys.argv) > 1 else "/tmp/trsrc"
from wordfreq import zipf_frequency as zipf
NB = 1024
LV = ["A1", "A2", "B1", "B2", "C1", "C2"]

def fnv(s):
    h = 0x811c9dc5; b = s.encode("utf-16-le")
    for i in range(0, len(b), 2): h ^= b[i] | b[i + 1] << 8; h = (h * 0x01000193) & 0xFFFFFFFF
    return h

# покупки — к линии 07 «Покупки й гроші», а не к теме, где слово чаще встречается в курсе (kaufen — «Kleidung kaufen»)
THEME_FIX = {**{w: "07" for w in "kaufen verkaufen einkaufen Einkauf Einkaufen bezahlen zahlen Preis Angebot Geschäft Laden Kasse Kassenbon Quittung Rabatt teuer billig günstig preiswert kosten Geld Rechnung Kunde Kundin Verkäufer Verkäuferin umtauschen Umtausch".split()},
             **{w: "07" for w in "buy sell shop shopping pay price cheap expensive cost money bill receipt customer discount store".split()}}
LEX2LINE = {"noun.food": "03", "verb.consumption": "03", "noun.body": "04", "verb.body": "04", "noun.feeling": "05", "verb.emotion": "05",
            "noun.possession": "07", "verb.possession": "07", "noun.time": "08", "noun.communication": "15", "verb.communication": "15",
            "noun.animal": "11", "noun.plant": "11", "noun.phenomenon": "12", "verb.weather": "12", "verb.motion": "13",
            "verb.competition": "14", "verb.social": "18"}
try:
    from nltk.corpus import wordnet as wn
except Exception: wn = None

def wn_line(en):         # смысловое поле самого частого значения слова (WordNet)
    if not wn or not en: return ""
    w = re.split(r"[,;(]", en)[0].strip().lower().replace(" ", "_")
    best, bc = None, -1
    for s in wn.synsets(w):
        c = sum(l.count() for l in s.lemmas() if l.name().lower() == w)
        if c > bc: best, bc = s, c
    return LEX2LINE.get(best.lexname(), "") if best else ""

STEM = lambda t: {re.sub(r"[^а-яёіїєґ]", "", x)[:5] for x in re.split(r"[,;()\s]+", (t or "").lower()) if len(x) > 2}

def load_tr(tl):
    F, L = {}, {}
    for f in glob.glob(os.path.join(W, "data", "tr2", tl, "f*.json")): F.update(json.load(open(f)))
    for f in glob.glob(os.path.join(W, "data", "tr2", tl, "l*.json")): L.update({int(k): v for k, v in json.load(open(f)).items()})
    return F, L

def tatoeba(tl):          # {id: текст} целевого языка и переводы ru/uk
    code = {"de": "deu", "en": "eng"}[tl]; T = os.path.join(S, "tatoeba")
    rd = lambda n: (l.rstrip("\n").split("\t") for l in bz2.open(os.path.join(T, n), "rt", encoding="utf-8"))
    src = {int(i): t for i, _, t in rd(f"{code}_sentences.tsv.bz2")}
    tr = {"ru": collections.defaultdict(list), "uk": collections.defaultdict(list)}
    for l3, l2 in (("rus", "ru"), ("ukr", "uk")):
        ids = collections.defaultdict(list)
        for a, b in rd(f"{code}-{l3}_links.tsv.bz2"): ids[int(b)].append(int(a))
        for i, _, t in rd(f"{l3}_sentences.tsv.bz2"):
            for a in ids.get(int(i), []): tr[l2][a].append(t)
    return src, tr

def build(tl):
    F, L = load_tr(tl)
    key2id = {}
    for i, e in L.items():
        k = e[0].lower()
        if " / " in k or " + " in k or k.startswith("fix:"): continue
        if k not in key2id or (e[0][:1].isupper() and tl == "de"): key2id.setdefault(k, i)
    read = json.load(open(os.path.join(W, "data", "read", f"{tl}.json")))
    RL = {e[0]: e for e in read["L"]}
    lex = json.load(open(os.path.join(W, "data", "read", f"lex_{tl}.json")))
    SA = json.load(open(os.path.join(S, "synant.json")))[tl]
    # уровень и тема из курса
    CL, CT = {}, collections.defaultdict(collections.Counter)
    for f in glob.glob(os.path.join(W, "data" if tl == "de" else "data_en", "topics", "T*.json")):
        d = json.load(open(f)); line = d.get("line") or ""
        for w in d.get("words", []):
            k = re.sub(r"^(der|die|das|the|to)\s+", "", (w.get("w") or "").strip())
            if not k or " " in k: continue
            if w.get("lvl") in LV and k not in CL: CL[k] = w["lvl"]
            if line: CT[k][line] += 1
    if tl == "en":                      # английские темы курса — те же номера тем, линия — из немецкой темы
        lines = {json.load(open(f))["id"]: json.load(open(f)).get("line") for f in glob.glob(os.path.join(W, "data", "topics", "T*.json"))}
        for f in glob.glob(os.path.join(W, "data_en", "topics", "T*.json")):
            d = json.load(open(f)); line = lines.get(d.get("id"), "")
            for w in d.get("words", []):
                k = re.sub(r"^(the|to|a|an)\s+", "", (w.get("w") or "").strip())
                if k and " " not in k and line: CT[k][line] += 1
    RU2T = collections.defaultdict(collections.Counter)
    for f in glob.glob(os.path.join(W, "data", "topics", "T*.json")):
        d = json.load(open(f))
        for w in d.get("words", []):
            r = re.split(r"[,;(]", ((w.get("tr") or {}).get("ru") or ""))[0].strip().lower()
            if r and d.get("line"): RU2T[r][d["line"]] += 1
    def ru_line(ru):
        r = re.split(r"[,;(]", ru or "")[0].strip().lower(); c = RU2T.get(r)
        return max(c, key=c.get) if c else ""
    # пороги частотности для уровня — по словарю Чтива
    zs = collections.defaultdict(list)
    for e in read["L"]: zs[e[1]].append(zipf(e[0], tl))
    cut = [sorted(zs[l])[len(zs[l]) // 2] for l in LV[:-1]]
    def lv_of(w):
        if w in CL: return CL[w]
        if w in RL: return RL[w][1]
        z = zipf(w, tl)
        for l, c in zip(LV, cut):
            if z >= c: return l
        return "C2"
    rank = {l: n for n, l in enumerate(LV)}
    def info(w):
        i = key2id.get(w.lower())
        if i is None: return None
        e = L[i]
        if not (e[1] or e[2]) or (e[3] or 0) < 25: return None
        return [e[0], e[1], e[2], lv_of(e[0])]
    # примеры Tatoeba: предложение → леммы
    src, tr = tatoeba(tl); EX = collections.defaultdict(list)
    TOK = re.compile(r"[A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+(?:['’-][A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+)*")
    capm, low = collections.Counter(), collections.Counter()          # английские имена (Bill, Tom): почти всегда с большой буквы
    if tl == "en":
        for s0 in src.values():
            for n, w in enumerate(TOK.findall(s0)):
                if n and w[:1].isupper(): capm[w.lower()] += 1
                elif w[:1].islower(): low[w] += 1
    for sid, s in src.items():
        ru, uk = tr["ru"].get(sid), tr["uk"].get(sid)
        if not (ru or uk): continue
        ws = TOK.findall(s)
        if not 3 <= len(ws) <= 11 or len(s) > 90: continue
        ids, hard = set(), 0
        for n, w in enumerate(ws):
            v = F.get(w.lower())
            if v is None: continue
            if tl == "en" and w[:1].isupper() and w != "I" and (n or capm[w.lower()] >= 3): continue
            if isinstance(v, list): v = v[0] if (w[:1].isupper() and n and tl == "de" and v[0] >= 0) else v[1]
            if v in L:
                ids.add(v); hard = max(hard, rank.get(lv_of(L[v][0]), 5))
        for i in ids: EX[i].append((hard, 0 if uk else 1, abs(len(ws) - 7), s, (ru or [""])[0], (uk or [""])[0]))
    out = collections.defaultdict(dict); n = 0; stat = collections.Counter()
    for i, e in L.items():
        lem = e[0]
        if " + " in lem or not (e[1] or e[2]): continue
        k = lem.lower()
        if key2id.get(k) != i: continue
        v = lv_of(lem)
        t = THEME_FIX.get(lem) or (max(CT[lem], key=CT[lem].get) if CT.get(lem) else "")
        if not t: t = ru_line(e[1])
        if not t and tl == "de" and lem in RL: t = wn_line(RL[lem][4])
        if not t and tl == "en": t = wn_line(lem)
        sa = SA.get(lem) or SA.get(k) or {"s": [], "a": [], "e": []}
        syn = list(sa["s"])
        sy = []; mine = STEM(e[1])
        extra = [x[0] for p in ("NOUN", "VERB", "ADJ", "ADV") for x in lex.get("S", {}).get(f"{lem}|{p}", [])]
        for w in sorted(syn, key=lambda x: -zipf(x, tl)) + [x for x in extra if x not in syn]:
            r = info(w)
            if not r or r[0].lower() == k or r[0] in [x[0] for x in sy] or zipf(r[0], tl) < 2.9: continue
            same = bool(mine & STEM(r[1]))
            if w not in syn and not same: continue                          # запасной тезаурус: только с тем же переводом
            if not same and rank.get(r[3], 5) > rank.get(lv_of(lem), 5) + 2: continue   # редкое разговорное (Kaffee — Blümchen)
            sy.append(r)
            if len(sy) >= 4: break
        an = []; A = sa["a"]
        if tl == "de" and lem[:1].isupper():
            A = A if len(A) == 1 and lem in (SA.get(A[0]) or {}).get("a", []) else []
        for w in sorted(A, key=lambda x: -zipf(x, tl)):
            r = info(w)
            if r and r[0].lower() != k and r[0] not in [x[0] for x in an]: an.append(r)
            if len(an) >= 3: break
        ex = [[c[3], c[4], c[5]] for c in [c for c in sorted(EX.get(i, [])) if not touchy(*c[3:6])][:2]]
        if len(ex) < 2:
            for x in [y for y in sa["e"] if not touchy(y)]:
                if len(ex) >= 2: break
                if x not in [y[0] for y in ex]: ex.append([x, "", ""])
        rec = {"v": v}
        if t: rec["t"] = t
        if sy: rec["s"] = sy
        if an: rec["a"] = an
        if ex: rec["e"] = ex
        out[fnv(k) % NB][k] = rec; n += 1
        stat["тема"] += bool(t); stat["синонимы"] += bool(sy); stat["антонимы"] += bool(an); stat["пример"] += bool(ex)
        stat["пример с переводом"] += any(x[1] or x[2] for x in ex)
    d = os.path.join(W, "data", "wk", tl); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for b in range(NB): json.dump(out.get(b, {}), open(os.path.join(d, f"w{b:03x}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    sz = sum(os.path.getsize(os.path.join(d, x)) for x in os.listdir(d))
    print(tl, "слов", n, {k: f"{100 * v / n:.0f}%" for k, v in stat.items()}, "всего", sz // 1024, "КБ")

if __name__ == "__main__":
    build("de"); build("en")
