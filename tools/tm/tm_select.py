#!/usr/bin/env python3
"""Шаг 6: отбор памяти переводов из пулов (tm_agg.py) → /tmp/tm/sel_<de|en>.tsv: ключ, исходное, ru, uk, вес, уровень, оценка.

- перевод ru / uk: прямой (пул sl→ru, sl→uk), иначе через английский (de → en → ru / uk) и ru → uk (пул ru→uk);
- уровень предложения — самый высокий уровень его слов по словарю сайта (words/data/read), имена и числа не считаются;
- оценка перевода по словарю tr2: доля знаменательных слов, чей перевод нашёлся среди начальных форм перевода (pymorphy3);
- имена (/tmp/tm/names.json, tm_names.py) в ключе → «_n», числа → «_0».
Отбор (по замеру на эталонах, см. README): уровень ≤ LEVEL (B1) и длина ≤ MAXLEN (7 слов); из Tatoeba (вес ≥ 6) — до TATOLEN (12) слов.
Пулы отсортированы по ключу (LC_ALL=C) — сливаем их потоком, в память берём только то, что нужно для перевода через en / ru.
LEVEL=B1 MAXLEN=7 TATOLEN=12 python3 tools/tm/tm_select.py
"""
import json, os, re, sys, collections
import pymorphy3
R = os.path.join(os.path.dirname(__file__), "..", "..")
TM = os.environ.get("TMDIR", "/tmp/tm")
LV = {"A1": 1, "A2": 2, "B1": 3, "B2": 4, "C1": 5, "C2": 6}
LEVEL = LV[os.environ.get("LEVEL", "B1")]; MAXLEN = int(os.environ.get("MAXLEN", "7")); TATOLEN = int(os.environ.get("TATOLEN", "12"))
NAMES = json.load(open(os.path.join(TM, "names.json")))
MA = {"ru": pymorphy3.MorphAnalyzer(lang="ru"), "uk": pymorphy3.MorphAnalyzer(lang="uk")}
sys.path.insert(0, os.path.dirname(__file__))
from tm_common import norm, gen_key

def load_read(l):
    d = json.load(open(os.path.join(R, f"words/data/read/{l}.json")))
    return d["F"], d["L"]

def trH(s):
    h = 0x811c9dc5; b = s.encode("utf-16-le")
    for i in range(0, len(b), 2): h ^= b[i] | b[i + 1] << 8; h = (h * 0x01000193) & 0xFFFFFFFF
    return h
TRC = {}
def tr_entry(l, form):
    f = form.lower(); D = os.path.join(R, "words/data/tr2", l)
    fn = f"f{trH(f) % 1024:03x}"
    if (l, fn) not in TRC: TRC[(l, fn)] = json.load(open(os.path.join(D, fn + ".json")))
    v = TRC[(l, fn)].get(f)
    if v is None: return None
    if isinstance(v, list): v = v[0] if v[0] >= 0 else v[1]
    ln = f"l{v >> 9}"
    if (l, ln) not in TRC: TRC[(l, ln)] = json.load(open(os.path.join(D, ln + ".json")))
    e = TRC[(l, ln)]
    return e.get(str(v)) if isinstance(e, dict) else (e[v] if v < len(e) else None)

LEMC = {}
def lemmas(tl, word):
    k = (tl, word)
    if k not in LEMC: LEMC[k] = {p.normal_form for p in MA[tl].parse(word)[:3]}
    return LEMC[k]
TRW = {}
def tr_words(sl, tl, w):
    k = (sl, tl, w.lower())
    if k not in TRW:
        e = tr_entry(sl, w); out = set()
        if e:
            txt = e[1] if tl == "ru" else e[2]
            for part in re.split(r"[,;/]", re.sub(r"\([^)]*\)", "", txt or "")):
                ws = part.strip().lower().replace("ё", "е").split()
                if ws: out.add(ws[0]); out.add(ws[-1])
        TRW[k] = out
    return TRW[k]
STOP = {"de": set("der die das den dem des ein eine einen einem einer eines und oder aber ich du er sie es wir ihr man mich dich sich mir dir uns euch ihm ihn ihnen ist bin bist sind seid war waren hat habe hast haben hatte nicht zu in an auf mit von für bei aus nach um so ja nein doch mal denn noch schon auch nur sehr wie was wer wo da dann hier jetzt".split()),
        "en": set("the a an and or but i you he she it we they me him her us them my your his its our their is am are was were be been have has had do does did not to in on at with of for from by as so yes no very what who where there here now then this that".split())}
WRD = re.compile(r"[A-Za-zÄÖÜäöüß]+")
CW = re.compile(r"[А-Яа-яЁёІіЇїЄєҐґ'’]+")
def score(sl, tl, s, t):
    tl_lem = set()
    for w in CW.findall(t): tl_lem |= lemmas(tl, w.lower().replace("’", "'"))
    hit = tot = 0
    for w in WRD.findall(s):
        if w.lower() in STOP[sl]: continue
        T = tr_words(sl, tl, w)
        if not T: continue
        tot += 1
        if T & tl_lem or any(any(x.startswith(y[:max(4, len(y) - 2)]) for x in tl_lem) for y in T if len(y) >= 5): hit += 1
    return hit, tot


def rows(sl, tl):
    p = os.path.join(TM, f"pool_{sl}_{tl}.tsv")
    if not os.path.exists(p): return
    for line in open(p, encoding="utf8"):
        k, s, t, w, ag, nv = line.rstrip("\n").split("\t")
        yield k, (s, t, float(w))
def merged(sl, tls):
    """слияние отсортированных пулов: (ключ, {tl: (исходное, перевод, вес)})"""
    import heapq
    its = [(lambda t: ((k, t, v) for k, v in rows(sl, t)))(tl) for tl in tls]
    cur, acc = None, {}
    for k, tl, v in heapq.merge(*its, key=lambda x: x[0].encode("utf8")):
        if k != cur:
            if cur is not None: yield cur, acc
            cur, acc = k, {}
        acc[tl] = v
    if cur is not None: yield cur, acc
def load_need(sl, tl, need):
    D = {}
    if not need: return D
    for k, v in rows(sl, tl):
        if k in need: D[k] = v
    return D

for sl in ("de", "en"):
    F, L = load_read(sl)
    names = NAMES.get(sl, {})
    def level(s):
        top = 0
        for x in WRD.findall(s):
            if x in names: continue
            i = F.get(x.lower().replace("ß", "ss"), F.get(x.lower()))
            if i is None: return 9
            top = max(top, LV.get(L[i][1], 6))
        return top
    tls = ("ru", "uk", "en") if sl == "de" else ("ru", "uk")
    mpath = os.path.join(TM, f"m_{sl}.tsv"); mf = open(mpath, "w", encoding="utf8")
    need_en, n = set(), collections.Counter()
    for k, acc in merged(sl, tls):
        n["ключей"] += 1
        nw = len(k.split()); w = sum(v[2] for v in acc.values())
        if nw > TATOLEN or (nw > MAXLEN and w < 6): continue
        src = (acc.get("ru") or acc.get("uk") or acc.get("en"))[0]
        lv = level(src)
        if lv > LEVEL: continue
        ru, uk, en = (acc.get(x, ("", "", 0)) for x in ("ru", "uk", "en"))
        if not ru[1] and not uk[1] and not en[1]: continue
        if en[1] and (not ru[1] or not uk[1]): need_en.add(norm(en[1]))
        mf.write("\t".join([k, src, ru[1], uk[1], en[1], f"{ru[2]:g}", f"{uk[2]:g}", f"{en[2]:g}", str(lv)]) + "\n")
        n["отобрано"] += 1
    mf.close()
    print(sl, dict(n), "нужно en:", len(need_en), file=sys.stderr, flush=True)
    ENRU = load_need("en", "ru", need_en); ENUK = load_need("en", "uk", need_en)
    need_ru = set()
    for line in open(mpath, encoding="utf8"):
        k, src, ru, uk, en = line.split("\t")[:5]
        if not ru and en and norm(en) in ENRU: ru = ENRU[norm(en)][1]
        if ru and not uk: need_ru.add(norm(ru))
    RUUK = load_need("ru", "uk", need_ru)
    print(sl, "en→ru", len(ENRU), "en→uk", len(ENUK), "ru→uk", len(RUUK), file=sys.stderr, flush=True)
    out = open(os.path.join(TM, f"sel_{sl}.tsv"), "w", encoding="utf8"); n = collections.Counter()
    for line in open(mpath, encoding="utf8"):
        k, src, ru, uk, en, wr, wu, we, lv = line.rstrip("\n").split("\t")
        d_ru, d_uk = bool(ru), bool(uk)
        ek = norm(en) if en else None
        if not ru and ek in ENRU: ru = ENRU[ek][1]
        if not uk and ek in ENUK: uk = ENUK[ek][1]
        if not uk and ru and norm(ru) in RUUK: uk = RUUK[norm(ru)][1]; n["uk←ru"] += 1
        if not ru and not uk: continue
        n["ru прямой" if d_ru else ("ru через en" if ru else "ru нет")] += 1
        n["uk прямой" if d_uk else ("uk есть" if uk else "uk нет")] += 1
        w = float(wr) + float(wu) + (0 if d_ru or d_uk else float(we) / 2)
        h1, t1 = score(sl, "ru", src, ru) if ru else (0, 0)
        h2, t2 = score(sl, "uk", src, uk) if uk else (0, 0)
        g = gen_key(src, sl, names)
        out.write(f"{g}\t{src}\t{ru}\t{uk}\t{w:g}\t{lv}\t{h1}/{t1}\t{h2}/{t2}\t{int(d_ru)}{int(d_uk)}\n")
    out.close()
    print(sl, dict(n), file=sys.stderr, flush=True)
