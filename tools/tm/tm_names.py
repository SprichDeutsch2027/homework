#!/usr/bin/env python3
"""Шаг 6: имена и места из параллельных пар — «Tom» → «Том» / «Том», род (m / f).

Берёт пулы /tmp/tm/pool_<de|en>_<ru|uk>.tsv (tm_agg.py). Имя — слово с большой буквы, которого нет в словаре форм сайта (words/data/read),
а в переводе есть слово с большой буквы, похожее по согласным (Tom ~ Том, Maria ~ Мария, Wien ~ Вена — нет: такие пары берём, если встретились ≥ 3 раз).
Пишет /tmp/tm/names.json: {"de": {"Tom": ["Том", "Том", "m"], …}, "en": {…}}.
"""
import json, os, re, sys, collections
import pymorphy3, difflib
R = os.path.join(os.path.dirname(__file__), "..", "..")
TM = os.environ.get("TMDIR", "/tmp/tm")
F = {l: json.load(open(os.path.join(R, f"words/data/read/{l}.json")))["F"] for l in ("de", "en")}
MA = {"ru": pymorphy3.MorphAnalyzer(lang="ru"), "uk": pymorphy3.MorphAnalyzer(lang="uk")}

LAT = [("tsch", "C"), ("sch", "S"), ("ch", "K"), ("sh", "S"), ("ph", "F"), ("th", "T"), ("ck", "K"), ("qu", "KF"), ("ß", "S"), ("x", "KS"), ("tz", "S"),
       ("c", "K"), ("k", "K"), ("g", "K"), ("q", "K"), ("s", "S"), ("z", "S"), ("t", "T"), ("d", "T"), ("p", "P"), ("b", "P"), ("f", "F"), ("v", "F"), ("w", "F"),
       ("m", "M"), ("n", "N"), ("l", "L"), ("r", "R"), ("j", "J"), ("h", "")]
CYR = {"т": "T", "д": "T", "п": "P", "б": "P", "ф": "F", "в": "F", "м": "M", "н": "N", "л": "L", "р": "R", "к": "K", "г": "K", "ґ": "K", "х": "K",
       "с": "S", "з": "S", "ц": "S", "ш": "S", "ж": "S", "щ": "S", "ч": "C", "й": "J"}
def skel_lat(w):
    w = w.lower(); out = ""; i = 0
    while i < len(w):
        for a, b in LAT:
            if w.startswith(a, i): out += b; i += len(a); break
        else: i += 1
    return re.sub(r"(.)\1+", r"\1", out.replace("C", "S"))
def skel_cyr(w):
    w = w.lower()
    s = ("J" if w[:1] in "яюєїе" else "") + "".join(CYR.get(c, "") for c in w)
    return re.sub(r"(.)\1+", r"\1", s.replace("C", "S"))
def similar(a, b):       # латиница a, кириллица b (b — начальная форма)
    y = skel_cyr(b)
    if not y: return False
    al = a.lower(); alts = {al}
    if "j" in al: alts.add(al.replace("j", "dsch"))          # John — Джон
    if al.startswith("w"): alts.add(al[1:])                  # Will — Уилл
    if al.startswith("h"): alts.add("k" + al[1:])            # Hans — Ганс
    for v in alts:
        x = skel_lat(v)
        if x and y.startswith(x[:min(len(x), 3)]): return True
    return False

TOK = re.compile(r"[A-Za-zÄÖÜäöüß]+|[А-Яа-яЁёІіЇїЄєҐґ'’]+")
def gender(tl, w):
    if re.search(r"[бвгґджзклмнпрстфхцчшщй]$", w): return "m"
    if re.search(r"[ая]$", w) and not re.search(r"(Никита|Илья|Микита|Ілля|Миша|Саша|Женя)$", w): return "f"
    for p in MA[tl].parse(w):
        t = str(p.tag)
        if re.search(r"Name|Geox|Surn|name|geo|surname", t):
            if "masc" in t: return "m"
            if "femn" in t: return "f"
    if re.search(r"[ая]$", w): return "f"
    if re.search(r"[бвгґджзклмнпрстфхцчшщй]$", w): return "m"
    return ""
def lemma(tl, w):
    ps = [p for p in MA[tl].parse(w) if "NOUN" in str(p.tag)]
    if not ps or any(p.normal_form == w.lower() for p in ps): return w
    return ps[0].normal_form.capitalize()

cnt = {l: collections.defaultdict(collections.Counter) for l in ("de", "en")}
seen = {l: collections.Counter() for l in ("de", "en")}
def scan(sl, tl, s, t, w):
    ws = TOK.findall(s)
    cand = [x for i, x in enumerate(ws) if x[0].isupper() and len(x) >= 2 and x.isalpha() and not x.isupper()
            and (x.lower() not in F[sl] or (i > 0 and x != "I"))]
    if not cand: return
    tws = TOK.findall(t)
    tw = [x for i, x in enumerate(tws) if x[0].isupper() and (i > 0 or not x.lower() in COMMON[tl])]
    for c in cand:
        known = c.lower() in F[sl]
        seen[sl][c] += w
        m = [x for x in tw if similar(c, x) and (not known or tws.index(x) > 0)]
        if len(m) == 1: cnt[sl][c][(tl, m[0])] += w
COMMON = {"ru": set("я ты он она оно мы вы они это что как где кто когда почему да нет не все всё так там тут здесь вот ну".split()),
          "uk": set("я ти він вона воно ми ви вони це що як де хто коли чому так ні не все там тут ось ну".split())}
import pickle
CACHE = os.path.join(TM, "names_cnt.pkl")
if os.path.exists(CACHE) and not os.environ.get("RESCAN"):
    cnt, seen = pickle.load(open(CACHE, "rb"))
else:
    for sl in ("de", "en"):
        for tl in ("ru", "uk"):
            p = os.path.join(TM, f"pool_{sl}_{tl}.tsv")
            for line in open(p, encoding="utf8"):
                k, s, t, w, ag, nv = line.rstrip("\n").split("\t")
                scan(sl, tl, s, t, float(w))
    pickle.dump((dict(cnt), dict(seen)), open(CACHE, "wb"))
    cnt = {l: collections.defaultdict(collections.Counter, v) for l, v in cnt.items()}
# эталоны сайта (tools/sx): имена героев курса — с большим весом
for sl in ("de", "en"):
    for x in json.load(open(os.path.join(R, f"tools/sx/sx_{sl}.json"))):
        if "skip" in x or "tr" not in x: continue
        for tl in ("ru", "uk"):
            if x["tr"].get(tl): scan(sl, tl, x["s"], x["tr"][tl], 20.0)
TRL = {"ru": [("tsch", "ч"), ("sch", "ш"), ("ch", "х"), ("sh", "ш"), ("ph", "ф"), ("th", "т"), ("ck", "к"), ("qu", "кв"), ("ie", "и"), ("ei", "ай"), ("eu", "ой"), ("äu", "ой"), ("au", "ау"),
      ("ja", "я"), ("ju", "ю"), ("je", "е"), ("jo", "йо"), ("ß", "сс"), ("tz", "ц"), ("x", "кс"), ("z", "ц"), ("ä", "е"), ("ö", "ё"), ("ü", "ю"), ("y", "и"), ("a", "а"), ("b", "б"), ("c", "к"), ("d", "д"),
      ("e", "е"), ("f", "ф"), ("g", "г"), ("h", "х"), ("i", "и"), ("j", "й"), ("k", "к"), ("l", "л"), ("m", "м"), ("n", "н"), ("o", "о"), ("p", "п"), ("r", "р"), ("s", "с"), ("t", "т"), ("u", "у"), ("v", "в"), ("w", "в")]}
TRL["uk"] = [(a, {"и": "і", "е": "є", "ё": "е", "х": "г"}.get(b, b) if a in ("ie", "y", "i", "je", "ö", "h") else b) for a, b in TRL["ru"]]
def translit(w, tl):       # = T.translit в tm.js
    x = w.lower(); o = ""; i = 0
    x = re.sub(r"^y(?=[aeiouäöü])", "j", x)       # Yasmin — Ясмин
    while i < len(x):
        for a, b in TRL[tl]:
            if x.startswith(a, i): o += b; i += len(a); break
        else: i += 1
    o = re.sub(r"(.)х$", r"\1", o); o = re.sub(r"([ае])х(?=[бвгдклмнпрстфц])", r"\1", o); o = re.sub(r"([аеиоуюяэі])л$", r"\1ль", o)   # Paul — Пауль
    return o[:1].upper() + o[1:] if o else w
NOMC = {}
def nomf(tl, x):
    k = (tl, x)
    if k not in NOMC:
        r = x
        for p in MA[tl].parse(x):
            t = str(p.tag)
            if "NOUN" in t and p.normal_form[:3] == x.lower()[:3] and ("nomn" not in t or re.search(r"Name|Geox|Surn", t)):
                r = p.normal_form.capitalize() if "nomn" not in t else x; break
            if "NOUN" in t and "nomn" in t and p.normal_form == x.lower(): break
        NOMC[k] = r
    return NOMC[k]
def uk_from_ru(x):
    return x.replace("и", "і").replace("ы", "и").replace("э", "е").replace("Э", "Е").replace("ё", "ьо").replace("ъ", "") if x else ""
out = {}
for sl in ("de", "en"):
    D = {}
    for name, C in cnt[sl].items():
        tot = sum(C.values())
        if tot < 3: continue
        if tot < 0.3 * seen[sl][name]: continue        # редко переводится похожим словом — не имя
        known = name.lower() in F[sl]
        if known and tot < 0.6 * seen[sl][name]: continue
        res = []
        for tl in ("ru", "uk"):
            Lc = collections.Counter()
            for (t, x), v in C.items():
                if t == tl: Lc[x] += v
            if not Lc: res.append(""); continue
            tr = translit(name, tl)
            sim = lambda a: difflib.SequenceMatcher(None, a.lower(), tr.lower()).ratio()
            for x in list(Lc):                       # Берлине → Берлин, если «Берлин» тоже встречается и ближе к имени
                y = nomf(tl, x)
                if y != x and y in Lc and sim(y) >= sim(x): Lc[y] += Lc.pop(x)
            top = Lc.most_common(1)[0][1]
            best, v = max(((x, c) for x, c in Lc.items() if c >= 0.2 * top), key=lambda xc: xc[1] * (1 + difflib.SequenceMatcher(None, xc[0].lower(), tr.lower()).ratio()))
            res.append(best if v >= 0.2 * sum(Lc.values()) else "")
        if not res[0] and not res[1]: continue
        if not res[1]: res[1] = uk_from_ru(res[0])
        g = gender("ru", res[0]) if res[0] else gender("uk", res[1])
        D[name] = [res[0], res[1], g]
    out[sl] = D
    print(sl, len(D), file=sys.stderr)
# герои курса (words/data/heroes.json) — если их нет в корпусах
H = json.load(open(os.path.join(R, "words/data/heroes.json")))["heroes"]
for h in H:
    nm = h["key"].capitalize()
    for sl in ("de", "en"):
        if nm not in out[sl] or sl == "de": out[sl][nm] = [translit(nm, "ru"), translit(nm, "uk"), h.get("g", "")]   # герои — немцы: Paul — Пауль
        else: out[sl][nm][2] = h.get("g", out[sl][nm][2])
os.makedirs(TM, exist_ok=True)
json.dump(out, open(os.path.join(TM, "names.json"), "w"), ensure_ascii=False, separators=(",", ":"))
