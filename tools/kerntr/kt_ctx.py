# Sprich-Kern, шаг 7 (сессия 2): значение слова по соседям — какой русский перевод леммы tr2 выбирают, когда в том же предложении есть другая лемма.
#   Handy … laden → заряжать (а не «грузить»), Leinwand … Kino → экран, Band … spielen → группа, Stück … Theater → спектакль.
# Пары предложений — как в kt_lex.py (Tatoeba ×3, TED2020, QED, OpenSubtitles — первые LIM строк; без эталонов tools/sx и живой проверки).
# Кандидаты леммы i: значения из толкования tr2 (и те из words/data/kerntr/<tl>/x*.json, kt_lex.py, что есть в толковании). Считаем только однозначные предложения:
#   в русском ровно один кандидат i → (i, соседняя лемма j, кандидат) += вес.
# Выход: words/data/kerntr/<tl>/cNN.json (номер леммы % 64): {"i": {"j": [русская лемма, совместно], …}} — только где сосед меняет выбор:
#   в этом соседстве кандидат ≠ самому частому вообще, доля ≥ 0,7, совместно ≥ 4, подъём (доля здесь / доля вообще) ≥ 2;
#   кандидат, который переводит другое слово того же предложения (первые 2 варианта соседа), не считается.
#   python3 tools/kerntr/kt_ctx.py de [LIM=2500000]      (≈ 15–25 мин на язык, ≈ 3 ГБ памяти)
import json, os, re, sys, glob, collections, time
import numpy as np
sys.argv += [] if len(sys.argv) > 1 else ["de"]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kt_lex.py")).read().split("cs, cr = collections.Counter()")[0])   # формы, леммы, slem, rlem, pairs()
def gl(g):
    g = re.sub(r"\([^)]*\)|«[^»]*»|\[[^\]]*\]", " ", g or "")
    out = []
    for c in re.split(r"[;,/]", g):
        ws = c.strip().split()
        if len(ws) == 1 and re.fullmatch(r"[А-Яа-яЁё-]+", ws[0]):
            l = rlem(ws[0].lower())
            if l and l not in out: out.append(l)
    return out[:6]
KD = os.path.join(R, "words/data/kerntr", tl)
cand = {}
for f in glob.glob(KD + "/x*.json"):
    for k, v in json.load(open(f)).items():
        i = int(k); c = [x[0].replace("ё", "е") for x in v if x[2]]          # только значения из толкования tr2: сосед выбирает среди словарных значений
        for x in gl(lem[i][1]):
            if x not in c: c.append(x)
        # часть речи: DE — заглавная лемма → существительное, -en / -n → глагол; EN — по первому слову толкования tr2
        src = lem[i][0]
        want = "NOUN" if tl == "de" and src[:1].isupper() else "INFN" if tl == "de" and re.search(r"(en|ern|eln)$", src) else None
        if want: c = [x for x in c if (morph.parse(x)[0].tag.POS or "") == want]
        if len(c) >= 2: cand[i] = c[:10]
print("кандидатов", len(cand), file=sys.stderr)
chunks, buf, wb = [], [], []
tot = collections.Counter()
def flush():
    global buf, wb
    if not buf: return
    k = np.array(buf, dtype=np.int64); w = np.array(wb, dtype=np.int64)
    u, inv = np.unique(k, return_inverse=True); s = np.bincount(inv, weights=w).astype(np.int64)
    chunks.append((u, s)); buf, wb = [], []
def merge():
    global chunks
    k = np.concatenate([c[0] for c in chunks]); w = np.concatenate([c[1] for c in chunks])
    u, inv = np.unique(k, return_inverse=True); s = np.bincount(inv, weights=w).astype(np.int64)
    chunks = [(u, s)]
t0 = time.time(); n = 0
df = collections.Counter()
for s, r, w in pairs():
    S = slem(s)
    if len(S) < 2: continue
    Rl = set(x for x in (rlem(t.lower()) for t in RT.findall(r)) if x)
    if not Rl: continue
    n += 1
    for j in S: df[j] += 1
    top2 = {i: set(cand[i][:2]) for i in S if i in cand}
    for i in S:
        c = cand.get(i)
        if not c: continue
        oth = set().union(*[v for j, v in top2.items() if j != i]) if len(top2) > 1 else set()   # «Student … Universität»: «университет» — перевод соседа, не Student
        f = [j for j, x in enumerate(c) if x in Rl and x not in oth]
        if len(f) != 1: continue
        xi = f[0]; tot[(i, xi)] += w
        for j in S:
            if j != i: buf.append((i << 24) | (j << 4) | xi); wb.append(w)
    if len(buf) > 15_000_000:
        flush()
        if len(chunks) > 6: merge()
        print(n, round(time.time() - t0), "с", sum(len(c[0]) for c in chunks), file=sys.stderr)
flush(); merge()
u, s = chunks[0]
print("пар", n, "ключей", len(u), round(time.time() - t0), "с", file=sys.stderr)
ti = collections.Counter()
for (i, xi), c in tot.items(): ti[i] += c
best = {}
for (i, xi), c in tot.items():
    if i not in best or c > tot[(i, best[i])]: best[i] = xi
I = u >> 24; J = (u >> 4) & 0xFFFFF; X = u & 15
# по (i, j): сумма и лучший
out = collections.defaultdict(dict)
order = np.lexsort((X, J, I))
I, J, X, S2 = I[order], J[order], X[order], s[order]
key = (I << 20) | J
starts = np.flatnonzero(np.r_[True, key[1:] != key[:-1]])
ends = np.r_[starts[1:], len(key)]
kept = 0
# соседи — не служебные: без TOP (80) самых частых лемм и без однокоренной пары (laden / geladen, Laden / laden)
TOP = set(j for j, _ in df.most_common(int(os.environ.get("TOP", "80"))))
low = lambda i: re.sub(r"(en|n|e)$", "", lem[i][0].lower())
for a, b in zip(starts, ends):
    tc = int(S2[a:b].sum())
    if tc < 4: continue
    m = a + int(np.argmax(S2[a:b])); c = int(S2[m]); i = int(I[m]); xi = int(X[m])
    if xi == best.get(i) or c < 4 or c / tc < .7: continue
    lift = (c / tc) / (tot[(i, xi)] / ti[i])
    if lift < 2: continue
    j = int(J[m])
    if j in TOP or low(j)[:4] == low(i)[:4]: continue
    out[i][j] = (cand[i][xi], c)
    kept += 1
D = collections.defaultdict(dict)
for i, d in out.items():
    top = sorted(d.items(), key=lambda t: -t[1][1])[:40]
    D[i % 64][str(i)] = {str(j): [x, c] for j, (x, c) in top}
for b in range(64):
    json.dump(D.get(b, {}), open(os.path.join(KD, "c%02x.json" % b), "w"), ensure_ascii=False, separators=(",", ":"))
print("лемм", len(out), "пар", kept, file=sys.stderr)
