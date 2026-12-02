# Источники словаря перевода для корзинки (tools/tr_build.py). Скачивает и ужимает в папку (по умолчанию /tmp/trsrc):
#   de_wikt.jsonl  — немецкие статьи de.wiktionary (kaikki.org, CC BY-SA): слово, часть речи, формы, «форма слова X», переводы ru/uk
#   ru_wikt.json   — немецкие и английские статьи ru.wiktionary: толкования по-русски (часто лучше переводов de.wiktionary)
#   en_wikt.json   — английские статьи en.wiktionary: переводы ru/uk по значениям
#   ru2uk.json     — русское слово → украинское: Apertium rus-ukr (GPL, только пары слов) + совпадения значений в en.wiktionary
#   de-ru.sqlite3, en-ru.sqlite3 — WikDict (CC BY-SA), запасной русский перевод
#   lookups/       — таблицы лемм spaCy (spacy-lookups-data, MIT): форма → лемма
#   synant.json    — синонимы/антонимы основного значения и короткие примеры (de.wiktionary; en.wiktionary + WordNet) — для tools/wk_build.py
#   tatoeba/       — предложения Tatoeba (CC BY 2.0 FR) de/en с переводами ru/uk — примеры для tools/wk_build.py
#   python3 tools/tr_sources.py [папка]      (~1,3 ГБ скачивания, ~3 мин разбора)
import gzip, json, os, re, sys, collections, unicodedata, subprocess, zipfile, glob
S = sys.argv[1] if len(sys.argv) > 1 else "/tmp/trsrc"; os.makedirs(S, exist_ok=True)
URL = {"dewikt.jsonl.gz": "https://kaikki.org/dewiktionary/raw-wiktextract-data.jsonl.gz",
       "ruwikt.jsonl.gz": "https://kaikki.org/ruwiktionary/raw-wiktextract-data.jsonl.gz",
       "en_kaikki.jsonl.gz": "https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl.gz",
       "de-ru.sqlite3": "https://download.wikdict.com/dictionaries/sqlite/2/de-ru.sqlite3",
       "en-ru.sqlite3": "https://download.wikdict.com/dictionaries/sqlite/2/en-ru.sqlite3",
       "rus-ukr.dix": "https://raw.githubusercontent.com/apertium/apertium-rus-ukr/master/apertium-rus-ukr.rus-ukr.dix"}
for f, u in URL.items():
    p = os.path.join(S, f)
    if not os.path.exists(p): print("скачиваю", f); subprocess.run(["curl", "-sL", "-m", "3000", "-o", p, u], check=True)
if not glob.glob(os.path.join(S, "lookups", "*")):
    subprocess.run([sys.executable, "-m", "pip", "download", "spacy-lookups-data==1.0.5", "--no-deps", "-q", "-d", S], check=True)
    z = zipfile.ZipFile(glob.glob(os.path.join(S, "spacy_lookups_data-*.whl"))[0]); os.makedirs(os.path.join(S, "lookups"), exist_ok=True)
    for n in ("de_lemma_lookup.json.gz", "en_lemma_lookup.json.gz"):
        open(os.path.join(S, "lookups", n), "wb").write(z.read("spacy_lookups_data/data/" + n))
clean = lambda s: unicodedata.normalize("NFC", "".join(c for c in unicodedata.normalize("NFD", s) if c not in "́̀")).strip()

# 1. de.wiktionary — только немецкие статьи
out = open(os.path.join(S, "de_wikt.jsonl"), "w"); n = 0
for line in gzip.open(os.path.join(S, "dewikt.jsonl.gz"), "rt"):
    if '"de"' not in line: continue
    try: o = json.loads(line)
    except Exception: continue
    if o.get("lang_code") != "de": continue
    tr = {"ru": [], "uk": []}
    for t in o.get("translations") or []:
        if t.get("lang_code") in tr and t.get("word"): tr[t["lang_code"]].append([t.get("sense_index") or "", clean(t["word"])])
    fo = [f.get("word") for s in o.get("senses") or [] for f in s.get("form_of") or []]
    out.write(json.dumps({"w": o.get("word"), "p": o.get("pos"), "ru": tr["ru"], "uk": tr["uk"],
        "f": sorted({f["form"] for f in o.get("forms") or [] if f.get("form") and " " not in f["form"].strip()}), "fo": fo,
        "g": [(s.get("glosses") or [""])[0] for s in (o.get("senses") or [])[:3]]}, ensure_ascii=False) + "\n"); n += 1
print("de.wiktionary:", n)

# 2. ru.wiktionary — толкования немецких и английских слов по-русски
R = {"de": collections.defaultdict(list), "en": collections.defaultdict(list)}
for line in gzip.open(os.path.join(S, "ruwikt.jsonl.gz"), "rt"):
    try: o = json.loads(line)
    except Exception: continue
    lc = o.get("lang_code")
    if lc not in R: continue
    gl = [(s.get("glosses") or [""])[0] for s in (o.get("senses") or [])[:4]]
    gl = [clean(g) for g in gl if g]
    if gl: R[lc][o["word"]].append([o.get("pos"), gl])
json.dump(R, open(os.path.join(S, "ru_wikt.json"), "w"), ensure_ascii=False); print("ru.wiktionary:", len(R["de"]), len(R["en"]))

# 3. en.wiktionary — переводы ru/uk по значениям; заодно пары ru ↔ uk из одного значения
en = {}; co = collections.defaultdict(collections.Counter)
for line in gzip.open(os.path.join(S, "en_kaikki.jsonl.gz"), "rt"):
    o = json.loads(line); w = o.get("word"); pos = o.get("pos")
    if not w or pos in ("name", "proverb", "symbol", "character"): continue
    trs = list(o.get("translations") or []) + [x for s in o.get("senses") or [] for x in s.get("translations") or []]
    by = {}; order = []
    for t in trs:
        lc = t.get("code") or t.get("lang_code")
        if lc in ("ru", "uk") and t.get("word"):
            s = t.get("sense") or ""
            if s not in by: by[s] = {"ru": [], "uk": []}; order.append(s)
            v = clean(t["word"])
            if v not in by[s][lc]: by[s][lc].append(v)
    if not order: continue
    for s in order:
        Rr, U = by[s]["ru"][:4], by[s]["uk"][:4]
        for a in Rr:
            for b in U: co[a][b] += 1 / (len(Rr) * len(U))
    en.setdefault(w, []).append([pos, [[s, by[s]["ru"][:4], by[s]["uk"][:4]] for s in order[:8]]])
json.dump(en, open(os.path.join(S, "en_wikt.json"), "w"), ensure_ascii=False); print("en.wiktionary:", len(en))

# 4. ru → uk: Apertium (надёжнее) + en.wiktionary
dix = open(os.path.join(S, "rus-ukr.dix"), encoding="utf-8").read(); ap = {}
for m in re.finditer(r"<p>\s*<l>(.*?)</l>\s*<r>(.*?)</r>\s*</p>", dix, re.S):
    l = re.sub(r"<[^>]+>", "", m.group(1).replace("<b/>", " ")).strip(); r = re.sub(r"<[^>]+>", "", m.group(2).replace("<b/>", " ")).strip()
    if l and r and l not in ap: ap[l] = r
r2u = {a: c.most_common(1)[0][0] for a, c in co.items()}
r2u.update(ap)
json.dump(r2u, open(os.path.join(S, "ru2uk.json"), "w"), ensure_ascii=False); print("ru→uk:", len(r2u), "(Apertium", len(ap), ")")

# 5. синонимы, антонимы, примеры
out = {"de": {}, "en": {}}
def short(t): return t and 3 <= len(t.split()) <= 14 and len(t) <= 110 and not re.search(r"[\[\]{}|<>]|\bhttp", t)
s1 = lambda x: re.split(r"[,\-–—]", str(x.get("sense_index") or "1").replace(" ", ""))[0] in ("1", "")
for line in gzip.open(os.path.join(S, "dewikt.jsonl.gz"), "rt"):
    if '"de"' not in line: continue
    try: o = json.loads(line)
    except Exception: continue
    if o.get("lang_code") != "de" or not o.get("word") or o.get("pos") in ("name", "abbrev", "phrase", "proverb"): continue
    syn = [s["word"] for s in o.get("synonyms") or [] if s.get("word") and " " not in s["word"] and s1(s)][:8]
    ant = [s["word"] for s in o.get("antonyms") or [] if s.get("word") and " " not in s["word"] and s1(s)][:6]
    ex = [e["text"] for s in (o.get("senses") or [])[:2] for e in s.get("examples") or [] if not e.get("ref") and short(e.get("text"))][:3]
    if syn or ant or ex:
        r = out["de"].setdefault(o["word"], {"s": [], "a": [], "e": []})
        for k, v in (("s", syn), ("a", ant), ("e", ex)):
            for x in v:
                if x not in r[k] and x != o["word"]: r[k].append(x)
try:
    from nltk.corpus import wordnet as wn          # WordNet: curl …/nltk_data/gh-pages/packages/corpora/wordnet.zip → ~/nltk_data/corpora
    wn.synsets("dog")
except Exception: wn = None
for line in gzip.open(os.path.join(S, "en_kaikki.jsonl.gz"), "rt"):
    o = json.loads(line); w = o.get("word")
    if not w or " " in w or o.get("pos") in ("name", "symbol", "character"): continue
    ex = [e["text"] for s in (o.get("senses") or [])[:2] for e in s.get("examples") or [] if e.get("type") != "quotation" and not e.get("ref") and short(e.get("text"))][:3]
    if ex:
        r = out["en"].setdefault(w, {"s": [], "a": [], "e": []})
        for x in ex:
            if x not in r["e"]: r["e"].append(x)
for w in (set(list(out["en"].keys()) + [l for l in wn.all_lemma_names() if "_" not in l and l.isalpha()]) if wn else []):
    ss = wn.synsets(w)
    if not ss: continue
    cnt = {}
    for s in ss:
        for l in s.lemmas():
            if l.name().lower() == w.lower(): cnt[s.pos().replace("s", "a")] = cnt.get(s.pos().replace("s", "a"), 0) + l.count() + .1
    mp = max(cnt, key=cnt.get) if cnt else ss[0].pos()
    ss = [s for s in ss if s.pos().replace("s", "a") == mp]
    syn, ant = [], []
    for s in ss[:1]:
        for l in s.lemmas():
            n = l.name()
            if "_" not in n and n.lower() != w.lower() and n not in syn: syn.append(n)
            for a in l.antonyms():
                if l.name().lower() == w.lower() and "_" not in a.name() and a.name() not in ant: ant.append(a.name())
    if syn or ant:
        r = out["en"].setdefault(w, {"s": [], "a": [], "e": []}); r["s"] = syn[:8]; r["a"] = ant[:6]
json.dump(out, open(os.path.join(S, "synant.json"), "w"), ensure_ascii=False)
print("синонимы/антонимы:", {k: len(v) for k, v in out.items()})

# 6. Tatoeba
T = os.path.join(S, "tatoeba"); os.makedirs(T, exist_ok=True)
for f in ("deu/deu_sentences", "eng/eng_sentences", "rus/rus_sentences", "ukr/ukr_sentences", "deu/deu-rus_links", "deu/deu-ukr_links", "eng/eng-rus_links", "eng/eng-ukr_links"):
    p = os.path.join(T, os.path.basename(f) + ".tsv.bz2")
    if not os.path.exists(p): subprocess.run(["curl", "-sL", "-m", "1200", "-o", p, f"https://downloads.tatoeba.org/exports/per_language/{f}.tsv.bz2"], check=True)
print("Tatoeba: готово")
