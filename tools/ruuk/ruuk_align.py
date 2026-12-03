# Sprich-Kern, шаг 6б: выравнивание лемм в параллельных предложениях ru-uk → /tmp/ruuk/align.json {ru_лемма: [[uk_лемма, связей], …], …}
#   python3 tools/ruuk/ruuk_align.py            (≈ 10 мин; берёт только part=train из /tmp/ruuk/pairs.tsv)
# Леммы — pymorphy3 (те же словари OpenCorpora / VESUM, что у morph.js). Связи: Dice по совместной встречаемости в паре предложений,
# затем «конкурентное связывание» в каждой паре (сначала самые сильные пары, каждое слово — одна связь), похожее написание — небольшой бонус.
import re, json, sys, collections, numpy as np, pymorphy3
P = "/tmp/ruuk"
W = re.compile(r"[а-яёіїєґ]+(?:['’ʼ-][а-яёіїєґ]+)*", re.I)
RU, UK = pymorphy3.MorphAnalyzer(lang="ru"), pymorphy3.MorphAnalyzer(lang="uk")

def norm(s): return s.lower().replace("ё", "е").replace("’", "'").replace("ʼ", "'")
_c = {}
def lem(m, w, tl):
    k = (tl, w)
    if k not in _c:
        p = m.parse(w)[0]; _c[k] = norm(p.normal_form)
    return _c[k]

TR = str.maketrans({"и": "і", "ы": "и", "э": "е", "ё": "е", "ъ": "'"})
def sk(r): return r.translate(TR)[:3]          # грубый «украинский скелет» начала слова для бонуса похожести

def main():
    ids = {"ru": {}, "uk": {}}; names = {"ru": [], "uk": []}
    def gid(tl, x):
        d = ids[tl]
        if x not in d: d[x] = len(d); names[tl].append(x)
        return d[x]
    S = []
    for line in open(f"{P}/pairs.tsv", encoding="utf-8"):
        src, pt, ru, uk = line.rstrip("\n").split("\t")
        if pt != "train": continue
        a = sorted({gid("ru", lem(RU, norm(w), "ru")) for w in W.findall(ru)})
        b = sorted({gid("uk", lem(UK, norm(w), "uk")) for w in W.findall(uk)})
        if a and b and len(a) <= 20 and len(b) <= 20: S.append((np.array(a, np.int64), np.array(b, np.int64), 6 if src == "tato" else 1))
    print("пар", len(S), "лемм ru", len(names["ru"]), "uk", len(names["uk"]), file=sys.stderr)
    VU = len(names["uk"]) + 1
    cr = np.zeros(len(names["ru"])); cu = np.zeros(len(names["uk"]))
    keys, cnts = [], []
    CH = 40000
    for i in range(0, len(S), CH):
        K, C = [], []
        for a, b, wt in S[i:i + CH]:
            cr[a] += wt; cu[b] += wt
            K.append((a[:, None] * VU + b[None, :]).ravel()); C.append(np.full(len(a) * len(b), wt, np.float32))
        K = np.concatenate(K); C = np.concatenate(C)
        u, inv = np.unique(K, return_inverse=True); keys.append(u); cnts.append(np.bincount(inv, weights=C))
    K = np.concatenate(keys); C = np.concatenate(cnts)
    u, inv = np.unique(K, return_inverse=True); C = np.bincount(inv, weights=C); K = u
    print("уникальных пар лемм", len(K), file=sys.stderr)
    skr = [sk(x) for x in names["ru"]]; sku = [x[:3] for x in names["uk"]]
    L = collections.defaultdict(collections.Counter)
    for a, b, wt in S:
        k = (a[:, None] * VU + b[None, :]).ravel(); j = np.searchsorted(K, k); c = C[j]
        ra = np.repeat(a, len(b)); ub = np.tile(b, len(a))
        d = 2 * c / (cr[ra] + cu[ub])
        order = np.argsort(-d); usedr, usedu = set(), set()
        for o in order:
            r, uu = int(ra[o]), int(ub[o]); sc = d[o] + (0.1 if skr[r] == sku[uu] else 0)
            if sc < 0.02: break
            if r in usedr or uu in usedu: continue
            usedr.add(r); usedu.add(uu); L[r][uu] += wt
    out = {}
    for r, cc in L.items():
        tot = sum(cc.values()); top = [[names["uk"][u], n] for u, n in cc.most_common(4) if n >= 2 and n >= 0.05 * tot]
        if top: out[names["ru"][r]] = top
    json.dump(out, open(f"{P}/align.json", "w"), ensure_ascii=False)
    print("лемм ru со связями", len(out), file=sys.stderr)

if __name__ == "__main__": main()
