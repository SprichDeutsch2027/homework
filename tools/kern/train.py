#!/usr/bin/env python3
"""Sprich-Kern, шаг 3: обучение своего разборщика предложений на Universal Dependencies.

Сеть (как у Dozat & Manning 2017, но маленькая, чтобы считать в браузере):
  слово → [вектор слова 64 (словарь самых частых, нижний регистр) + среднее векторов начал/концов слова 32 (хеш, 16384 корзины)
           + вид слова 8 (большая буква, цифры, знак, первое в предложении)]
  → BiLSTM 2 слоя × 128 → часть речи UPOS, тег XPOS (STTS / PTB), главное слово (biaffine) и тип связи (biaffine)
  + признаки слова (шаг 4): Case, Number, Gender, Person, Tense, Mood, VerbForm, Degree — по одному маленькому выходу на признак.
  В HDT Konjunktiv размечен как изъявительное (könnte → Mood=Ind|Tense=Pres), поэтому Mood и Tense учим только на GSD (в HDT — «?», не считаем).
Учим на словах UD (zum = zu + dem, don't = do + n't) — токенизатор parse.js режет так же.

  pip install --break-system-packages torch --index-url https://download.pytorch.org/whl/cpu
  git clone --depth 1 https://github.com/UniversalDependencies/UD_German-GSD (UD_German-HDT, UD_English-EWT) в /tmp/ud
  python3 tools/kern/train.py de /tmp/kern/de   (часы: DE ≈ 3 млн слов; EN ≈ 0,2 млн)
  python3 tools/kern/train.py en /tmp/kern/en
Пишет model.pt (лучший по LAS на dev) и meta.json (словари, метки); экспорт в браузер — tools/kern/export.py.
"""
import sys, os, json, time, random, glob, collections
import torch, torch.nn as nn, torch.nn.functional as F

UD = os.environ.get("UD", "/tmp/ud")
SETS = {
    "de": {"train": [f"{UD}/UD_German-GSD/de_gsd-ud-train.conllu"] + sorted(glob.glob(f"{UD}/UD_German-HDT/de_hdt-ud-train-*.conllu")),
           "dev": [f"{UD}/UD_German-GSD/de_gsd-ud-dev.conllu", f"{UD}/UD_German-HDT/de_hdt-ud-dev.conllu"],
           "vocab": 20000},
    "en": {"train": [f"{UD}/UD_English-EWT/en_ewt-ud-train.conllu"], "dev": [f"{UD}/UD_English-EWT/en_ewt-ud-dev.conllu"], "vocab": 15000},
}
HB = 16384           # корзины хеша начал/концов слова
FEATS = ["Case", "Number", "Gender", "Person", "Tense", "Mood", "VerbForm", "Degree"]
NOFEAT = {"UD_German-HDT": ("Mood", "Tense")}      # признаки, которые в этом корпусе размечены не так — не учим
D_W, D_H, D_S, HID, ARC, LAB = 64, 32, 8, 128, 128, 64


def fnv(s):          # тот же хеш, что trH в site.js (FNV-1a, 32 бита, по UTF-16)
    h = 0x811c9dc5
    for ch in s.encode("utf-16-le").decode("utf-16-le"):
        o = ord(ch)
        if o > 0xFFFF:  # суррогатная пара — как в JS
            o -= 0x10000
            for u in (0xD800 + (o >> 10), 0xDC00 + (o & 0x3FF)):
                h ^= u; h = (h * 0x01000193) & 0xFFFFFFFF
            continue
        h ^= o; h = (h * 0x01000193) & 0xFFFFFFFF
    return h


def affixes(w):      # начала 1–3 и концы 1–4 (нижний регистр); то же в parse.js
    w = w.lower()
    out = ["w:" + w] if len(w) <= 3 else []
    for k in (1, 2, 3):
        if len(w) > k: out.append("<" + w[:k])
    for k in (1, 2, 3, 4):
        if len(w) > k: out.append(w[-k:] + ">")
    if not out: out.append("w:" + w)
    return [fnv(x) % HB for x in out]


PUNCT = set(".,;:!?…–—-\"'„“”«»()[]/")


def shape(w, i):     # 0..31; то же в parse.js
    s = 0
    if w[:1].isupper(): s |= 1
    if len(w) > 1 and w.isupper(): s |= 2
    if any(c.isdigit() for c in w): s |= 4
    if all(c in PUNCT for c in w): s |= 8
    if i == 1: s |= 16
    return s


def feats(col, skip):
    d = {}
    if col != "_":
        for kv in col.split("|"):
            k, v = kv.split("=", 1)
            if k in FEATS: d[k] = v
    for k in skip: d[k] = "?"
    return d


def read(paths):
    out = []
    for p in paths:
        sent = []; skip = next((v for k, v in NOFEAT.items() if k in p), ())
        for line in open(p, encoding="utf-8"):
            line = line.rstrip("\n")
            if not line:
                if sent: out.append(sent)
                sent = []
                continue
            if line.startswith("#"): continue
            c = line.split("\t")
            if "-" in c[0] or "." in c[0]: continue
            sent.append((c[1], c[3], c[4], int(c[6]), c[7], c[2], feats(c[5], skip)))
        if sent: out.append(sent)
    return out


# ---------- дополнение данных (DE): вопросы и просьбы, которых мало в газетных корпусах ----------
FIN = ("VVFIN", "VAFIN", "VMFIN")
STRONG = set("geben nehmen essen lesen sehen helfen sprechen treffen vergessen werfen sterben empfehlen brechen messen treten stehlen befehlen werden gelten fressen erschrecken bergen verderben schelten melken quellen schmelzen dreschen flechten".split())
TIMEW = set("heute morgen gestern jetzt bald später früher montag dienstag mittwoch donnerstag freitag samstag sonntag uhr woche jahr monat tag abend wochenende".split())


def rebuild(sent, order, repl=None):
    """order — старые номера (с 1) в новом порядке; repl — {старый номер: (форма, upos, xpos, лемма[, признаки])} замены; удалённые слова не должны иметь зависимых"""
    ni = {o: k for k, o in enumerate(order, 1)}
    out = []
    for o in order:
        f, u, x, h, d, l, ft = sent[o - 1]
        if repl and o in repl:
            r = repl[o]; f, u, x, l = r[:4]
            if len(r) > 4: ft = r[4]
        out.append((f, u, x, ni.get(h, 0) if h else 0, d, l, ft))
    return out


def subtree(sent, i):
    out, st = {i}, [i]
    while st:
        j = st.pop()
        for k, w in enumerate(sent, 1):
            if w[3] == j and k not in out: out.add(k); st.append(k)
    return out


def lowfirst(f, x):
    return f[0].lower() + f[1:] if x in ("PPER", "ART", "PPOSAT", "PDAT", "PIAT", "PDS", "PIS", "PRF") and f != "Sie" or f == "Sie" and x == "PPER" else f


DU = {"ist": "bist", "hat": "hast", "wird": "wirst", "kann": "kannst", "will": "willst", "muss": "musst", "muß": "musst", "soll": "sollst", "darf": "darfst", "mag": "magst",
      "möchte": "möchtest", "war": "warst", "hatte": "hattest", "wurde": "wurdest", "konnte": "konntest", "musste": "musstest", "wollte": "wolltest", "sollte": "solltest",
      "durfte": "durftest", "könnte": "könntest", "müsste": "müsstest", "würde": "würdest", "hätte": "hättest", "wäre": "wärst", "weiß": "weißt", "tut": "tust"}
IHR = {"sind": "seid", "haben": "habt", "werden": "werdet", "können": "könnt", "müssen": "müsst", "wollen": "wollt", "sollen": "sollt", "dürfen": "dürft", "mögen": "mögt",
       "möchten": "möchtet", "waren": "wart", "hatten": "hattet", "wurden": "wurdet", "konnten": "konntet", "mussten": "musstet", "wollten": "wolltet", "sollten": "solltet",
       "könnten": "könntet", "würden": "würdet", "hätten": "hättet", "wären": "wärt", "wissen": "wisst", "tun": "tut"}
REFL = {"sich": None}


def person(sent, fv, subj, rnd):
    """er/sie/es/man + Verb → du + Verb-st;  sie (Plural) + Verb-en → ihr + Verb-t. Только формы, дерево то же."""
    f, u, x, h, d, l, ft = sent[fv - 1]
    sp = sent[subj - 1][0].lower()
    lo = f.lower()
    if sp in ("er", "es", "man") or sp == "sie" and not lo.endswith("en"):
        if lo in DU: nf = DU[lo]
        elif x == "VVFIN" and lo.endswith("t") and len(lo) > 3:
            nf = lo if lo[-2:-1] in ("s", "ß", "z", "x") else lo[:-1] + ("est" if lo.endswith(("dt", "tt")) and not lo.endswith("et") else "st")
        elif x == "VVFIN" and lo.endswith("te"): nf = lo + "st"
        else: return None
        np = "du"
    elif sp == "sie" and lo.endswith("en") or sp == "wir":
        if lo in IHR: nf = IHR[lo]
        elif x == "VVFIN" and lo.endswith("en") and len(lo) > 4:
            st = lo[:-2]; nf = st + ("et" if st[-1:] in "td" or st.endswith(("chn", "ffn", "gn")) else "t")
        else: return None
        np = "ihr"
    else: return None
    if f[0].isupper(): nf = nf[0].upper() + nf[1:]
    sf = sent[subj - 1][0]; np = np[0].upper() + np[1:] if sf[0].isupper() else np
    num = "Sing" if np.lower() == "du" else "Plur"
    out = list(sent)
    out[fv - 1] = (nf, u, x, h, d, l, dict(ft, Person="2", Number=num))
    out[subj - 1] = (np, "PRON", "PPER", sent[subj - 1][3], sent[subj - 1][4], np.lower(), {"Case": "Nom", "Number": num, "Person": "2"})
    for k, w in enumerate(out):                       # sich → dich / euch
        if w[0] == "sich" and w[3] in (fv, sent[fv - 1][3]): out[k] = ("dich" if np.lower() == "du" else "euch",) + w[1:6] + ({"Case": "Acc", "Number": num, "Person": "2"},)
    return out


def augment(sent, rnd):
    n = len(sent)
    if n < 3 or n > 25 or sent[-1][0] != "." : return None
    root = next((k for k, w in enumerate(sent, 1) if w[3] == 0), 0)
    if not root: return None
    kids = lambda i: [k for k, w in enumerate(sent, 1) if w[3] == i]
    fins = [k for k in [root] + kids(root) if sent[k - 1][2] in FIN and (k == root or sent[k - 1][4] in ("aux", "cop", "aux:pass"))]
    if len(fins) != 1: return None
    fv = fins[0]
    subj = [k for k in kids(root) if sent[k - 1][4] in ("nsubj", "nsubj:pass")]
    if len(subj) != 1: return None
    S = subtree(sent, subj[0])
    if sorted(S) != list(range(1, fv)) or any(sent[k - 1][0] in ",;:" for k in S): return None
    rest = [k for k in range(fv + 1, n)]
    if any(sent[k - 1][2] in FIN for k in rest if k != fv): return None
    end = n
    if len(S) == 1 and rnd.random() < 0.55:          # du / ihr — формы, которых нет в газетах
        p2 = person(sent, fv, subj[0], rnd)
        if p2:
            sent = p2
            if rnd.random() < 0.3: return sent       # и повествовательное: Du kannst das machen.
    first = min(S)
    if rnd.random() < 0.4:
        im = imperative(sent, rnd, root, fv, S, rest, end, first)
        if im: return im
    kind = rnd.random() * 0.75
    if kind < 0.45:                              # вопрос «да / нет»: Kannst du … ?
        f, u, x, h, d, l, ft = sent[fv - 1]
        rp = {fv: (f[0].upper() + f[1:], u, x, l), first: (lowfirst(sent[first - 1][0], sent[first - 1][2]),) + tuple(sent[first - 1][i] for i in (1, 2, 5)), end: ("?", "PUNCT", "$.", "?")}
        return rebuild(sent, [fv] + sorted(S) + rest + [end], rp)
    if kind < 0.75:                              # W-вопрос: was / wann / wo + глагол + подлежащее
        cands = []
        for c in kids(root):
            if c in S or c == fv or c > n - 1: continue
            T = subtree(sent, c); w = sent[c - 1]
            if max(T) - min(T) + 1 != len(T) or min(T) < fv: continue
            words = {sent[k - 1][0].lower() for k in T}
            if w[4] == "obj" and w[1] in ("NOUN", "PROPN") and not any(sent[k - 1][1] == "ADP" for k in T): cands.append((c, T, ("was", "PRON", "PWS", "was", {"Case": "Acc", "Number": "Sing"}), "obj"))
            elif w[4] in ("obl", "advmod") and words & TIMEW: cands.append((c, T, ("wann", "ADV", "PWAV", "wann", {}), "advmod"))
            elif w[4] == "obl" and any(sent[k - 1][0].lower() in ("in", "im", "an", "am", "auf", "bei", "beim") and sent[k - 1][1] == "ADP" for k in T): cands.append((c, T, ("wo", "ADV", "PWAV", "wo", {}), "advmod"))
        if not cands: return None
        c, T, wh, rel = rnd.choice(cands)
        if any(sent[k - 1][3] == j for j in T for k in range(1, n + 1) if k not in T): return None
        keep = [k for k in rest if k not in T]
        new = rebuild(sent, [c] + [fv] + sorted(S) + keep + [end],
                      {c: wh, fv: (sent[fv - 1][0][0].lower() + sent[fv - 1][0][1:] if sent[fv - 1][0] != "Ist" else "ist",) + tuple(sent[fv - 1][i] for i in (1, 2, 5)),
                       first: (lowfirst(sent[first - 1][0], sent[first - 1][2]),) + tuple(sent[first - 1][i] for i in (1, 2, 5)), end: ("?", "PUNCT", "$.", "?")})
        new[0] = (new[0][0][0].upper() + new[0][0][1:], new[0][1], new[0][2], new[0][3], rel, new[0][5], new[0][6])
        return new
    return None


def imperative(sent, rnd, root, fv, S, rest, end, first):
    """просьба: Nehmen Sie … ! / Nehmt … ! / Nimm … ! — из «X nimmt / nehmen …» (полный глагол, настоящее время)"""
    f, u, x, h, d, l, ft = sent[fv - 1]
    if fv != root or x != "VVFIN" or any(w[3] == root and w[4].startswith("aux") for w in sent): return None
    prt = [w[0].lower() for w in sent if w[3] == root and w[4] == "compound:prt"]
    base = l.lower()
    if prt and base.startswith(prt[0]): base = base[len(prt[0]):]
    if not base.endswith("en") or len(base) < 4: return None
    stem = base[:-2]
    if f.lower() not in (base, stem + "t", stem + "et", stem + "e"): return None
    k2 = rnd.random(); cap = lambda z: z[0].upper() + z[1:]
    if k2 < 0.35:
        order = [fv, first] + rest + [end]
        rp = {fv: (cap(base), u, "VVFIN", l, {"Mood": "Imp", "VerbForm": "Fin", "Tense": "?", "Person": "?", "Number": "?"}),
              first: ("Sie", "PRON", "PPER", "Sie", {"Case": "Nom", "Person": "?", "Number": "?"}), end: ("!", "PUNCT", "$.", "!")}
        if len(S) != 1: return None
    else:
        if k2 < 0.65: form = stem + ("et" if stem[-1:] in "td" or stem.endswith(("chn", "ffn", "gn", "dm", "tm")) else "t")
        else:
            if base in STRONG or stem.endswith(("chn", "ffn", "gn")): return None
            form = stem + ("e" if stem[-1:] in "td" or stem.endswith(("el", "er")) else "")
        order = [fv] + rest + [end]
        rp = {fv: (cap(form), u, "VVIMP", l, {"Mood": "Imp", "VerbForm": "Fin", "Person": "2", "Number": "Plur" if k2 < 0.65 else "Sing", "Tense": "?"}), end: ("!", "PUNCT", "$.", "!")}
    new = rebuild(sent, order, rp)
    if rnd.random() < 0.4:                       # bitte — сразу после глагола (и после Sie)
        at = 2 if order[1] == first else 1
        new = [(w[0], w[1], w[2], w[3] + 1 if w[3] > at else w[3], w[4], w[5], w[6]) for w in new]
        new.insert(at, ("bitte", "ADV", "ADV", 1, "advmod", "bitte", {}))
    return new


class Net(nn.Module):
    def __init__(s, nw, nu, nx, nl, nf=0):
        super().__init__()
        s.ew = nn.Embedding(nw, D_W); s.eh = nn.EmbeddingBag(HB, D_H, mode="mean"); s.es = nn.Embedding(33, D_S)
        s.lstm = nn.LSTM(D_W + D_H + D_S, HID, num_layers=2, bidirectional=True, batch_first=True, dropout=0.33)
        H2 = 2 * HID
        s.upos = nn.Linear(H2, nu); s.xpos = nn.Linear(H2, nx)
        s.ad = nn.Linear(H2, ARC); s.ah = nn.Linear(H2, ARC); s.Warc = nn.Parameter(torch.zeros(ARC, ARC)); s.barc = nn.Parameter(torch.zeros(ARC))
        s.ld = nn.Linear(H2, LAB); s.lh = nn.Linear(H2, LAB)
        s.Wlab = nn.Parameter(torch.zeros(nl, LAB, LAB)); s.Ulab = nn.Linear(2 * LAB, nl)
        s.drop = nn.Dropout(0.33)
        if nf: s.feat = nn.Linear(H2, nf)          # все признаки одним слоем; значения признака k — свой отрезок

    def forward(s, W, Hf, Ho, S, lens):
        B, T = W.shape
        h = s.eh(Hf, Ho).view(B, T, D_H)
        x = torch.cat([s.ew(W), h, s.es(S)], -1)
        x = s.drop(x)
        pk = nn.utils.rnn.pack_padded_sequence(x, lens, batch_first=True, enforce_sorted=False)
        o, _ = s.lstm(pk)
        o, _ = nn.utils.rnn.pad_packed_sequence(o, batch_first=True, total_length=T)
        o = s.drop(o)
        dep = s.drop(F.relu(s.ad(o))); hd = s.drop(F.relu(s.ah(o)))
        arc = torch.einsum("bid,de,bje->bij", dep, s.Warc, hd) + (hd @ s.barc).unsqueeze(1)    # [b, зависимое, главное]
        ld = s.drop(F.relu(s.ld(o))); lh = s.drop(F.relu(s.lh(o)))
        s.last = o
        return s.upos(o), s.xpos(o), arc, ld, lh

    def labels(s, ld, lh, heads):   # тип связи для заданных главных слов
        hsel = torch.gather(lh, 1, heads.unsqueeze(-1).expand(-1, -1, lh.size(-1)))
        bil = torch.einsum("bid,lde,bie->bil", ld, s.Wlab, hsel)
        return bil + s.Ulab(torch.cat([ld, hsel], -1))


def main():
    tl, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    torch.set_num_threads(int(os.environ.get("THREADS", "2"))); torch.manual_seed(1); random.seed(1)
    cfg = SETS[tl]
    tr, dv = read(cfg["train"]), read(cfg["dev"])
    if os.environ.get("LIMIT"): tr = tr[:int(os.environ["LIMIT"])]
    if tl == "de" and os.environ.get("AUG", "1") == "1":
        rnd = random.Random(7); add = []
        for s in tr:
            if rnd.random() < 0.6:
                a = augment(s, rnd)
                if a: add.append(a)
        print(f"дополнение: +{len(add)} вопросов и просьб, например:", flush=True)
        for a in add[:12]: print("   ", " ".join(w[0] for w in a), flush=True)
        tr += add
    print(f"{tl}: train {len(tr)} предл. / {sum(map(len, tr))} слов, dev {len(dv)}", flush=True)
    cnt = collections.Counter(w[0].lower() for s in tr for w in s)
    words = ["<pad>", "<root>", "<unk>"] + [w for w, c in cnt.most_common(cfg["vocab"]) if c >= 2]
    wid = {w: i for i, w in enumerate(words)}
    U = sorted({w[1] for s in tr for w in s}); X = sorted({w[2] for s in tr for w in s})
    lc = collections.Counter(w[4] for s in tr for w in s)
    labs = sorted(d for d, c in lc.items() if c >= 30 or ":" not in d)
    base = lambda d: d if d in labs else d.split(":")[0] if d.split(":")[0] in labs else "dep"
    if "dep" not in labs: labs.append("dep")
    fc = {k: collections.Counter(w[6].get(k, "_") for s in tr for w in s) for k in FEATS}
    FV = [[k, ["_"] + sorted(v for v, c in fc[k].items() if c >= 30 and v not in ("_", "?"))] for k in FEATS]
    FV = [x for x in FV if len(x[1]) > 1]
    fofs = []; o = 0
    for k, vs in FV: fofs.append(o); o += len(vs)
    NF = o
    fvi = [{v: i for i, v in enumerate(vs)} for k, vs in FV]
    print("признаки:", "; ".join(f"{k} {vs[1:]}" for k, vs in FV), flush=True)
    meta = {"tl": tl, "words": words, "upos": U, "xpos": X, "labels": labs, "HB": HB, "dims": [D_W, D_H, D_S, HID, ARC, LAB], "feats": FV}
    json.dump(meta, open(f"{out}/meta.json", "w"), ensure_ascii=False)
    ui, xi, li = {u: i for i, u in enumerate(U)}, {x: i for i, x in enumerate(X)}, {l: i for i, l in enumerate(labs)}
    affc = {}

    def enc(s, train):
        n = len(s) + 1
        W = [1]; Hf = [[fnv("<root>") % HB]]; S = [32]
        for i, (w, *_r) in enumerate(s, 1):
            k = w.lower(); j = wid.get(k, 2)
            if train and j > 2 and random.random() < 0.25 / (0.25 + cnt[k]): j = 2       # словарный dropout: редкие слова иногда «незнакомые»
            W.append(j)
            if w not in affc: affc[w] = affixes(w)
            Hf.append(affc[w]); S.append(shape(w, i))
        Fe = [[-100] * len(FV)]
        for w in s:
            row = []
            for j, (k, vs) in enumerate(FV):
                v = w[6].get(k, "_")
                row.append(-100 if v == "?" else fvi[j].get(v, -100))
            Fe.append(row)
        return (W, Hf, S, [0] + [ui.get(w[1], 0) for w in s], [0] + [xi.get(w[2], 0) for w in s],
                [0] + [w[3] for w in s], [0] + [li[base(w[4])] for w in s], Fe, n)

    def batch(items):
        T = max(e[-1] for e in items); B = len(items)
        W = torch.zeros(B, T, dtype=torch.long); S = torch.zeros(B, T, dtype=torch.long)
        Up = torch.zeros(B, T, dtype=torch.long); Xp = torch.zeros(B, T, dtype=torch.long)
        Hd = torch.zeros(B, T, dtype=torch.long); Lb = torch.zeros(B, T, dtype=torch.long); M = torch.zeros(B, T, dtype=torch.bool)
        Fe = torch.full((B, T, len(FV)), -100, dtype=torch.long)
        flat, offs = [], []
        for b, (w, hf, s, u, x, h, l, fe, n) in enumerate(items):
            W[b, :n] = torch.tensor(w); S[b, :n] = torch.tensor(s); Up[b, :n] = torch.tensor(u); Xp[b, :n] = torch.tensor(x)
            Hd[b, :n] = torch.tensor(h); Lb[b, :n] = torch.tensor(l); M[b, 1:n] = True; Fe[b, :n] = torch.tensor(fe)
            for t in range(T):
                offs.append(len(flat)); flat.extend(hf[t] if t < n else [0])
        return W, torch.tensor(flat), torch.tensor(offs), S, Up, Xp, Hd, Lb, M, Fe, torch.tensor([e[-1] for e in items])

    def floss(fo, Fe, M):          # средняя ошибка по признакам (неразмеченные — -100, не считаются)
        tot = 0
        for j, (k, vs) in enumerate(FV):
            lg = fo[..., fofs[j]:fofs[j] + len(vs)][M]; y = Fe[..., j][M]
            if (y >= 0).any(): tot = tot + F.cross_entropy(lg, y, ignore_index=-100)
        return tot / len(FV)

    net = Net(len(words), len(U), len(X), len(labs), NF)
    print("параметров:", sum(p.numel() for p in net.parameters()), flush=True)
    opt = torch.optim.Adam(net.parameters(), lr=2e-3, betas=(0.9, 0.9))
    dvb = [batch([enc(s, False) for s in dv[i:i + 128]]) for i in range(0, len(dv), 128)]

    def evaluate():
        net.eval(); n = uas = las = up = xp = 0; fok = [0] * len(FV); fn = [0] * len(FV)
        with torch.no_grad():
            for W, Hf, Ho, S, Up, Xp, Hd, Lb, M, Fe, lens in dvb:
                pu, px, arc, ld, lh = net(W, Hf, Ho, S, lens)
                fo = net.feat(net.last)
                for j, (k, vs) in enumerate(FV):
                    y = Fe[..., j]; ok = M & (y >= 0); pr = fo[..., fofs[j]:fofs[j] + len(vs)].argmax(-1)
                    fn[j] += ok.sum().item(); fok[j] += ((pr == y) & ok).sum().item()
                T = W.size(1); mask = torch.arange(T).unsqueeze(0) < lens.unsqueeze(1)
                arc = arc.masked_fill(~mask.unsqueeze(1), -1e9)
                ph = arc.argmax(-1); pl = net.labels(ld, lh, ph).argmax(-1)
                n += M.sum().item(); uas += ((ph == Hd) & M).sum().item(); las += ((ph == Hd) & (pl == Lb) & M).sum().item()
                up += ((pu.argmax(-1) == Up) & M).sum().item(); xp += ((px.argmax(-1) == Xp) & M).sum().item()
        print("   признаки dev:", " ".join(f"{k} {100 * fok[j] / max(1, fn[j]):.1f}" for j, (k, vs) in enumerate(FV)), flush=True)
        net.train(); return 100 * up / n, 100 * xp / n, 100 * uas / n, 100 * las / n

    EP = int(os.environ.get("EPOCHS", "6" if tl == "de" else "30")); best = -1; step = 0; t0 = time.time()
    FW = float(os.environ.get("FW", "1.5"))      # вес признаков в общей ошибке
    total = EP * ((len(tr) + 31) // 32)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda k: max(0.05, 1 - k / total))
    for ep in range(1, EP + 1):
        idx = sorted(range(len(tr)), key=lambda i: len(tr[i]) + random.random() * 6)
        bs = [idx[i:i + 32] for i in range(0, len(idx), 32)]; random.shuffle(bs)
        tl_sum = 0
        for k, b in enumerate(bs):
            W, Hf, Ho, S, Up, Xp, Hd, Lb, M, Fe, lens = batch([enc(tr[i], True) for i in b])
            pu, px, arc, ld, lh = net(W, Hf, Ho, S, lens)
            T = W.size(1); mask = torch.arange(T).unsqueeze(0) < lens.unsqueeze(1)
            arc = arc.masked_fill(~mask.unsqueeze(1), -1e9)
            lab = net.labels(ld, lh, Hd)
            loss = (F.cross_entropy(pu[M], Up[M]) + F.cross_entropy(px[M], Xp[M]) + F.cross_entropy(arc[M], Hd[M]) + F.cross_entropy(lab[M], Lb[M])
                    + FW * floss(net.feat(net.last), Fe, M))
            opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(net.parameters(), 5.0); opt.step(); sched.step(); step += 1
            tl_sum += loss.item()
            if k % 500 == 0: print(f"  эпоха {ep} шаг {k}/{len(bs)} loss {tl_sum / (k + 1):.3f} · {time.time() - t0:.0f} с", flush=True)
        u, x, ua, la = evaluate()
        print(f"эпоха {ep}: dev UPOS {u:.2f} XPOS {x:.2f} UAS {ua:.2f} LAS {la:.2f} · {time.time() - t0:.0f} с", flush=True)
        if la > best: best = la; torch.save(net.state_dict(), f"{out}/model.pt")
    print("лучший dev LAS", round(best, 2))


if __name__ == "__main__":
    main()
