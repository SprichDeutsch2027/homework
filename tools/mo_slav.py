# Sprich-Kern · морфология русского и украинского (этап 1 плана «носитель языка», вторая половина шага 2 плана движка).
# Источник — словари pymorphy3: OpenCorpora (ru) и VESUM / LanguageTool (uk), все леммы и все формы.
#   pip install --break-system-packages pymorphy3 pymorphy3-dicts-ru pymorphy3-dicts-uk wordfreq
#   python3 tools/mo_slav.py ru   и   python3 tools/mo_slav.py uk      → words/data/mo/<ru|uk>/
# Что пишет (формат читает morph.js, раздел «РУССКИЙ И УКРАИНСКИЙ»):
#   s000..s1ff.json — основа (нормализована: нижний регистр, ё→е, ’→') → парадигма × 20 + частотность (zipf × 2, 0–19),
#                    или [это число, основа с ё], или список таких; корзина = trH(основа) % 512
#   p00..p3f.json   — парадигмы (номер % 64): номер → [[окончание, номер тега, номер приставки], …], первая клетка — лемма
#   meta.json       — теги (строки OpenCorpora), приставки парадигм, множество окончаний (для разбора), длина самого длинного окончания
#   guess.json      — догадка для незнакомого слова: конец формы (2–5 букв) → [парадигма, клетка, доля]
import sys, os, json, math, collections
import pymorphy3, wordfreq

lang = sys.argv[1]
UD = [a for a in sys.argv[2:] if a.endswith(".conllu")]          # обучающие части UD: неизменяемые слова, которых нет в словаре
args = [a for a in sys.argv[2:] if not a.endswith(".conllu")]
out = args[0] if args else os.path.join(os.path.dirname(__file__), "..", "words", "data", "mo", lang)
os.makedirs(out, exist_ok=True)
NS, NP = 512, 64

def N(s): return s.lower().replace("ё", "е").replace("’", "'").replace("ʼ", "'").replace("‘", "'")
def trH(s):                                     # тот же хэш, что M.trH в morph.js (FNV-1a по кодам UTF-16)
    h = 0x811c9dc5
    for ch in s:
        c = ord(ch)
        units = [c] if c < 0x10000 else [0xD800 + ((c - 0x10000) >> 10), 0xDC00 + ((c - 0x10000) & 0x3FF)]
        for u in units: h ^= u; h = (h * 0x01000193) & 0xFFFFFFFF
    return h

m = pymorphy3.MorphAnalyzer(lang=lang); d = m.dictionary
P, S, PR = d.paradigms, d.suffixes, list(d.paradigm_prefixes)
TAGS = [str(t) for t in d.gramtab]
fq = wordfreq.get_frequency_dict(lang, wordlist="best")

# 1) лексемы: (основа, парадигма) → частотность слова = zipf суммы частот всех его форм
#    (сумма, а не максимум: у омонимов общая начальная форма, а различают их остальные формы — писать «пишет» и писать «писает»)
def freq(w):
    if "-" in w: return 10 ** wordfreq.zipf_frequency(w, lang) / 1e9 if wordfreq.zipf_frequency(w, lang) else 0.0   # «из-за»: wordfreq делит по дефису
    return fq.get(N(w) if lang == "ru" else w, 0) or fq.get(w, 0)
fsum = collections.defaultdict(float)
for word, (pid, idx) in d.words.iteritems():
    p = P[pid]; n = len(p) // 3
    stem = word[len(PR[p[2 * n + idx]]): len(word) - len(S[p[idx]])]
    fsum[(stem, pid)] += freq(word)
lex = {k: (math.log10(f * 1e9) if f > 0 else 0.0) for k, f in fsum.items()}
del fsum
print(lang, "лексем", len(lex), "парадигм", len(P))

def lemma_of(stem, pid): p = P[pid]; n = len(p) // 3; return PR[p[2 * n]] + stem + S[p[0]]

# 2) украинские деепричастия — отдельные лексемы в VESUM; привязываем к глаголу (читаючи → читати, продавши → продати), как в UD
link = {}
if lang == "uk":
    def verb_of(form, need):
        for pa in m.parse(form):
            t = pa.tag
            if t.POS in ("VERB", "INFN") and all(g in t for g in need) and pa.methods_stack[0][0].__class__.__name__ == "DictionaryAnalyzer": return pa.normal_form
        return None
    for (stem, pid) in lex:
        if not TAGS[P[pid][len(P[pid]) // 3]].startswith("GRND"): continue
        g = lemma_of(stem, pid); refl = g.endswith("сь"); b = g[:-2] if refl else g; v = None
        if b.endswith("чи"): v = verb_of(b[:-2] + "ть" + ("ся" if refl else ""), {"plur", "3per"})
        elif b.endswith("ши"): v = verb_of(b[:-2] + ("ся" if refl else ""), {"masc", "past"})
        if v and v != g: link[(stem, pid)] = v
    print("деепричастий привязано к глаголу:", len(link))

# 3) какие лексемы берём: всё, что встречается в живых текстах (wordfreq), служебные слова, и слова из переводов сайта (tr2, wk, sx);
#    украинские деепричастия, привязанные к глаголу, не храним — morph.js строит их по правилу (читають → читаючи, продав → продавши)
import glob, re
R = os.path.join(os.path.dirname(__file__), "..")
site = set()
for f in glob.glob(os.path.join(R, "words/data/tr2/*/l*.json")) + glob.glob(os.path.join(R, "words/data/wk/*/w*.json")) + glob.glob(os.path.join(R, "words/data/sx/*/s*.json")):
    site.update(N(w) for w in re.findall(r"[а-яёіїєґ'’ʼ-]+", open(f, encoding="utf-8").read().lower()))
site_forms = {N(f) for f in site}
OPEN = ("NOUN", "ADJF", "ADJS", "VERB", "INFN", "PRTF", "PRTS", "GRND", "ADVB", "COMP")
keep = {}
for (stem, pid), z in lex.items():
    if (stem, pid) in link: continue
    t0 = TAGS[P[pid][len(P[pid]) // 3]]
    if z > 0 or not t0.startswith(OPEN): keep[(stem, pid)] = z; continue
    p = P[pid]; n = len(p) // 3
    if any(N(PR[p[2 * n + i]] + stem + S[p[i]]) in site_forms for i in range(n)): keep[(stem, pid)] = z
print("берём лексем", len(keep), "из", len(lex))
shards = [dict() for _ in range(NS)]
for (stem, pid), z in keep.items():
    k = N(stem); v = pid * 20 + min(19, round(z * 2))     # частотность шагом 0,5 zipf
    shards[trH(k) % NS].setdefault(k, []).append([v, stem] if stem != k else v)
for i, sh in enumerate(shards):
    for k in sh:
        sh[k].sort(key=lambda r: -((r[0] if isinstance(r, list) else r) % 20))
        if len(sh[k]) == 1: sh[k] = sh[k][0]
    json.dump(sh, open(os.path.join(out, "s%03x.json" % i), "w"), ensure_ascii=False, separators=(",", ":"))
used = {pid for (_, pid) in keep}

# 4) догадка для незнакомых слов: конец формы → самая частая (парадигма, клетка) среди открытых классов
OPEN = ("NOUN", "ADJF", "ADJS", "VERB", "INFN", "PRTF", "PRTS", "GRND", "ADVB", "COMP")
cnt = collections.defaultdict(collections.Counter)
for (stem, pid), z in lex.items():
    p = P[pid]; n = len(p) // 3
    t0 = TAGS[p[n]]
    if not t0.startswith(OPEN) or any(x in t0 for x in ("Name", "Surn", "Patr", "Geox", "Orgn", "Abbr", "Init")) or len(stem) < 2: continue
    w = 1                                           # незнакомые слова обычно редкие: считаем словами, не частотой
    for i in range(n):
        f = N(PR[p[2 * n + i]] + stem + S[p[i]])
        for L in range(2, 6):
            if len(f) > L: cnt[f[-L:]][(pid, i)] += w
G = {}
for e, c in sorted(cnt.items(), key=lambda x: len(x[0])):
    (best, bw), tot = c.most_common(1)[0], sum(c.values())
    if tot < (5 if len(e) < 4 else 120): continue
    par = G.get(e[1:]) if len(e) > 2 else None
    if par and par[0] == best[0] and par[1] == best[1]: continue      # то же, что у более короткого конца
    G[e] = [best[0], best[1], round(bw / tot, 2)]
json.dump(G, open(os.path.join(out, "guess.json"), "w"), ensure_ascii=False, separators=(",", ":"))

# 5) парадигмы (только нужные: лексемы и догадка)
used |= {g[0] for g in G.values()}
pp = [dict() for _ in range(NP)]
for pid, p in enumerate(P):
    if pid not in used: continue
    n = len(p) // 3
    pp[pid % NP][pid] = [[S[p[i]], p[n + i]] + ([p[2 * n + i]] if p[2 * n + i] else []) for i in range(n)]
for i, sh in enumerate(pp):
    json.dump(sh, open(os.path.join(out, "p%02x.json" % i), "w"), ensure_ascii=False, separators=(",", ":"))

# 6) неизменяемые слова из обучающих текстов UD, которых словарь не знает (укр.: ще, вже, теж, можна)
UDT = {"ADV": "ADVB", "PART": "PRCL", "CCONJ": "CONJ", "SCONJ": "CONJ", "ADP": "PREP", "INTJ": "INTJ"}
ext = collections.Counter()
for fn in UD:
    for line in open(fn, encoding="utf-8"):
        c = line.split("\t")
        if len(c) < 4 or not c[0].isdigit() or c[3] not in UDT: continue
        w = N(c[1])
        if N(c[2]) == w and re.fullmatch(r"[а-яёіїєґ'-]+", w): ext[(w, UDT[c[3]])] += 1
EXT = {}
for (w, t), n in ext.items():
    if n < 2 or any(p.tag.POS and str(p.tag).split(",")[0].split()[0] == t for p in m.parse(w) if p.methods_stack[0][0].__class__.__name__ == "DictionaryAnalyzer"): continue
    EXT[w] = EXT[w] + "|" + t if w in EXT else t
for w, t in {"uk": {"немає": "PRED", "нема": "PRED", "ось": "PRCL", "отже": "CONJ"}, "ru": {}}[lang].items():   # нет в словаре VESUM-2022
    if t not in EXT.get(w, "").split("|"): EXT[w] = EXT[w] + "|" + t if w in EXT else t
print("неизменяемых слов из UD и ручного списка:", len(EXT))

# 7) meta: теги, приставки, окончания
suf = sorted({N(s) for s in S}); maxs = max(len(s) for s in suf)
json.dump({"tags": TAGS, "pre": PR, "ext": EXT, "suf": "|".join(suf), "maxs": maxs, "ns": NS, "np": NP,
           "src": "pymorphy3-dicts-" + lang + " " + d.meta.get("source_revision", d.meta.get("compiled_at", ""))},
          open(os.path.join(out, "meta.json"), "w"), ensure_ascii=False, separators=(",", ":"))

# 8) выборка для проверки (node tools/mo_test_slav.js): таблицы словаря, незнакомые слова, деепричастия → /tmp/mo_check_<язык>.json
import random
random.seed(1)
def forms_of(stem, pid): p = P[pid]; n = len(p) // 3; return [[PR[p[2 * n + i]] + stem + S[p[i]], TAGS[p[n + i]]] for i in range(n)]
kk = random.sample(sorted(keep), 3000)
drop = [k for k in lex if k not in keep and k not in link and TAGS[P[k[1]][len(P[k[1]]) // 3]].startswith(OPEN)
        and not any(x in TAGS[P[k[1]][len(P[k[1]]) // 3]] for x in ("Name", "Surn", "Patr", "Geox", "Orgn", "Abbr", "Init"))]
oov = []
for k in random.sample(sorted(drop), min(3000, len(drop))):
    f, t = random.choice(forms_of(*k)); oov.append([f, lemma_of(*k), t])
json.dump({"tables": [[lemma_of(*k), forms_of(*k)] for k in kk], "oov": oov,
           "grnd": [[v, lemma_of(*k)] for k, v in sorted(link.items())]},
          open("/tmp/mo_check_%s.json" % lang, "w"), ensure_ascii=False)

tot = sum(os.path.getsize(os.path.join(out, f)) for f in os.listdir(out))
print("записано в", out, "— файлов", len(os.listdir(out)), "размер %.1f МБ" % (tot / 1e6), "; догадка:", len(G), "концов")
