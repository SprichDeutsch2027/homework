# Слова с ß в словаре «Чтива» (words/data/read/de.json) и поправки их переводов в словаре нажатий (words/data/tr2/de).
#   python3 tools/ss_add.py [/home/claude/ipa/de_wikt.jsonl]      (файл — из tools/ipa_ex.py: формы слов; без него — только формы из tr2)
# Почему их не было: tools/reader/build_de.py сверял слова со списком wordfreq, а в нём ß записан как ss (исправлено там же 25.12.2026).
# Перевод: tools/ss_fix_de.txt (вручную) → курс («Путь», sprint) → tr2. Старое написание (daß, Fluß) ведёт к новому (dass, Fluss).
# Только дополняет: номера и переводы прежних статей не меняются. Повторный запуск ничего не добавляет.
import glob, json, os, re, sys
from wordfreq import zipf_frequency
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); W = R + "/words/data"
z = lambda w: zipf_frequency(w, "de")
level = lambda x: "A1" if x >= 5.4 else "A2" if x >= 4.9 else "B1" if x >= 4.4 else "B2" if x >= 3.8 else "C1" if x >= 3.2 else "C2"      # как в build_de.py
X = {}
for l in open(R + "/tools/ss_fix_de.txt", encoding="utf8"):
    if l.strip() and not l.startswith("#"): p = [x.strip() for x in l.split(" = ")]; X[p[0]] = p[1:]
def dump(o, f): json.dump(o, open(f, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))

# 1. словарь нажатий: переводы
T2, LL, fixed = {}, {}, 0
for f in glob.glob(W + "/tr2/de/f*.json"): T2.update({k: v for k, v in json.load(open(f, encoding="utf8")).items() if "ß" in k})
used = {i for v in T2.values() for i in (v if isinstance(v, list) else [v])}
for f in glob.glob(W + "/tr2/de/l*.json"):
    o = json.load(open(f, encoding="utf8")); n = 0
    for k, a in o.items():
        if int(k) in used and a[0] in X and a[1:3] != X[a[0]][:2]: a[1:3] = X[a[0]][:2]; n += 1
        LL[int(k)] = a
    if n: dump(o, f); fixed += n
print("tr2: исправлено переводов", fixed)

# 2. словарь «Чтива»
P = {}
for lv in ("0", "A1", "A2", "B1", "B2", "C1"):
    for r in json.load(open(f"{W}/sprint/de_{lv}.json", encoding="utf8"))["w"]:
        w = re.sub(r"^(der|die|das|sich) ", "", re.sub(r"\s*\(.*?\)", "", r[0]).strip())
        if "ß" in w and re.fullmatch(r"[A-Za-zÄÖÜäöüß-]+", w): P.setdefault(w, (r[2], r[1], "A1" if lv == "0" else lv))
d = json.load(open(W + "/read/de.json", encoding="utf8")); L, F = d["L"], d["F"]; n0, f0 = len(L), len(F)
ix = {}
for i, e in enumerate(L): ix.setdefault(e[0], i)
SKIP = {"scheiße", "Weiß", "prußisch", "Altpreußisch", "Rußland", "Meßbarkeit", "Blutfluß", "Fäßchen", "Maße"}
cand = {LL[i][0]: LL[i] for i in used if i in LL and "ß" in LL[i][0] and " " not in LL[i][0]}
for w in list(P) + [w for w in X if w not in ("scheiße",)]: cand.setdefault(w, None)
low = {w for w in list(cand) + list(ix) if w[:1].islower()}
for w in sorted(cand, key=lambda w: (-z(w), w)):
    a = cand[w]
    if w in ix or w in SKIP or w.replace("ß", "ss") in ix or (w[:1].isupper() and w.lower() in low - SKIP): continue
    ru, uk = X[w][:2] if w in X else P[w][:2] if w in P else (a[1], a[2])
    uk = re.sub(r"^≈ |¹", "", uk or "")
    if not (ru or uk): continue
    ix[w] = len(L); L.append([w, X[w][2] if w in X and len(X[w]) > 2 else P[w][2] if w in P else level(z(w)), ru, uk, "", ""])
def put(f, w, own=False):
    if w not in ix: w = w.replace("ß", "ss")
    if w in ix and (f not in F or own): F[f] = ix[w]
over = []
for w, i in ix.items():
    if i < n0 and "ß" not in w: continue
    f = w.lower()
    if f not in F: F[f] = i
    elif i >= n0 and F[f] != i: over.append((f, L[F[f]][0], w)); F[f] = i
for x in ("en", "er", "es", "em"): F.setdefault("äußer" + x, ix["äußere"])
ADJ = {"weiße": "weiß", "weißen": "weiß", "süße": "süß", "außerirdischer": "außerirdisch", "außerirdischen": "außerirdisch"}
for f, v in T2.items():
    if f in F and f not in ADJ or " " in f: continue
    t = [LL[i][0] for i in (v if isinstance(v, list) else [v]) if i in LL]; w = ADJ.get(f)
    if not w:                                             # пара [существительное, другое]: слово, равное форме, иначе — не существительное
        same = [x for x in t if x.lower() == f]; t = [x for x in same if x in ix] or t[::-1]; w = next((x for x in t if x in ix or x.replace("ß", "ss") in ix), None)
    if w: put(f, w, f in ADJ)
wk = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/ipa/de_wikt.jsonl"
if os.path.exists(wk):
    for l in open(wk, encoding="utf8"):
        if "ß" not in l: continue
        o = json.loads(l); w = o["w"]
        if "ß" not in w or " " in w or w.lower() in F: continue
        b = next((x for x in o["fo"] if x in ix), None)
        if b: F[w.lower()] = ix[b]
for f, w in ADJ.items(): F[f] = ix[w]
for f in ("großbritannien", "grossbritannien"):           # было «Morgen»
    if f in F and L[F[f]][0] == "Morgen": del F[f]
dump(d, W + "/read/de.json")
print("Чтиво: слов", n0, "→", len(L), "форм", f0, "→", len(F), "| исправлены формы:", over)
