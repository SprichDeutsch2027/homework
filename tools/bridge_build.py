#!/usr/bin/env python3
"""⚡ Гроза: «цена слова» — на какие уже знакомые части опирается слово (24.12.2026).
   words/data/groza/<de|en>.json: {ключ: ["c", ключ левой части, связка, ключ правой]           — сложное слово: Lärm + s + Pegel
                                          ["d", ключ основы, "приставка-" | "-суффикс"]          — производное: bewerben → die Bewerbung
                                          ["i", похожесть 0–100]}                                — звучит как в украинском / русском
   Части — только слова пути (0–C2) и не выше уровнем, чем само слово. Немецкое сложное слово: род целого = род последней части (ловит ложные разборы: Urteil ≠ Ur + Teil).
   Цена считается у ученика (groza.js): части уже выучены → слово почти бесплатное."""
import json, re, os, difflib
LV = ["0", "A1", "A2", "B1", "B2", "C1", "C2"]
key = lambda w: re.sub(r"\s+", " ", w.lower()).strip()
ART = re.compile(r"^(der|die|das|to|the|a|an)\s+", re.I)
TR = {**dict(zip("абвгґдезийіїклмнопрстуфьъэ", "abwggdesijiiklmnoprstuf  e")), "е": "e", "є": "je", "ё": "jo", "ж": "sch", "з": "s", "х": "h", "ц": "z", "ч": "tsch", "ш": "sch", "щ": "sch", "ы": "i", "ю": "ju", "я": "ja", "к": "k", "г": "g"}
def lat(s): return "".join(TR.get(c, c) for c in s.lower())
def norm(s):
    s = s.lower().replace("ß", "ss").replace("ä", "e").replace("ö", "o").replace("ü", "u")
    for a, b in (("tion", "zij"), ("sion", "sij"), ("ph", "f"), ("th", "t"), ("ch", "h"), ("ck", "k"), ("qu", "kw"), ("x", "ks"), ("v", "w"), ("y", "i"), ("c", "k"), ("z", "z"), ("tz", "z"), ("ieren", "u"), ("ie", "i"), ("tät", "tet")): s = s.replace(a, b)
    return re.sub(r"(.)\1", r"\1", re.sub(r"[^a-z]", "", s))
CEND = re.compile(r"(uwati|uvati|owat|irowat|iuwati|ist|ati|iti|at|it|nij|nij|ij|a|o|i|e|ja)$")
def sim(w, uk, ru):
    a = re.sub(r"(ieren|ion|en|e|er|isch|iv|al|ell)$", "", norm(w)); best = 0
    if len(norm(w)) < 4: return 0
    for t in re.split(r"[,;/]", re.sub(r"\(.*?\)|≈", "", (uk or "") + ";" + (ru or ""))):
        t = t.strip()
        if not t or " " in t: continue
        n = norm(lat(t)); b = CEND.sub("", n)
        if len(b) < 3 or len(a) < 3 or n[0] != norm(w)[0]: continue
        best = max(best, difflib.SequenceMatcher(None, a, b).ratio(), difflib.SequenceMatcher(None, norm(w), n).ratio())
    return round(best * 100)
NOR = set("ship ant less ally git vial very ment ion able or out ring man-made age ate ted ding ling king tic ton rate ring son hood wise ware ant ado pee ness ism ist lion city let old aldehyde".split()); NOL = set("bra flu the for tele con pro ant sub per par car pan com imp den cat dis was all off tor rat pen her his mis has can".split())
NOB = set("brandy striped factor singlet threshold blasmusik".split())      # похоже, но не родня
SOFT = {"-y", "-er", "-or", "-ed", "-al", "-ive", "-ist", "-ism", "-ion", "-ation", "-ity", "-ance", "-ence", "re-", "in-", "im-", "un-", "over-", "under-", "out-", "co-", "inter-", "pre-", "-less", "-able", "-ing", "-ly"}
st = lambda a, b: {x[:4] for x in re.findall("[а-яіїєґ]{3,}", ((a or "") + " " + (b or "")).lower())}
def build(tl):
    W, G = {}, {}
    for i, lv in enumerate(LV):
        for r in json.load(open(f"words/data/sprint/{tl}_{lv}.json", encoding="utf8"))["w"]:
            k = key(r[0])
            if k in W: continue
            m = re.match(r"(der|die|das)\s+(\S+)$", r[0]); W[k] = (i, r[0], m[1] if m else "", r[1], r[2])
    B = {}                                   # голая форма → ключи
    for k, v in W.items():
        b = ART.sub("", v[1]).lower()
        if " " not in b and not re.search(r"[/(…]", b): B.setdefault(b, []).append(k)
    noun = lambda b: [k for k in B.get(b, []) if W[k][2]]
    out = {}
    for k, (i, w, art, uk, ru) in W.items():
        b = ART.sub("", w).lower()
        if re.search(r"[/(…]", b) or " " in b: continue
        if b in NOB: continue
        got = None
        if tl == "de" and art and len(b) >= 7:
            C = []
            for x in range(3, len(b) - 2):
                R = [q for q in noun(b[x:]) if W[q][2] == art and W[q][0] <= i and q != k]
                if not R: continue
                for ln in ("", "s", "es", "n", "en", "er", "e"):
                    L = b[:x]
                    if ln and not L.endswith(ln): continue
                    L = L[:len(L) - len(ln)] if ln else L
                    if len(L) < 3: continue
                    H = [q for q in B.get(L, []) if W[q][0] <= i] or ([q for q in B.get(L + "en", []) + B.get(L + "n", []) + B.get(L + "e", []) if W[q][0] <= i] if not ln else [])
                    if H: C.append((bool(ln), -min(len(L), len(b) - x), W[H[0]][0] + W[R[0]][0], ["c", H[0], ln, R[0]]))
            if C: got = min(C)[3]
        if not got:
            D = []
            if tl == "de":
                if art == "die":
                    for s, E in (("ung", ("en", "n")), ("heit", ("",)), ("keit", ("",)), ("igkeit", ("",)), ("schaft", ("", "en")), ("in", ("",)), ("erin", ("en", "n"))):
                        if b.endswith(s): D += [(q, "-" + s) for e in E for q in B.get(b[:-len(s)] + e, []) if W[q][2] == "" or s in ("in", "schaft")]
                if art == "der" and b.endswith("er"): D += [(q, "-er") for e in ("en", "n") for q in B.get(b[:-2] + e, []) if not W[q][2]]
                if art == "das" and w.split()[-1][0].isupper(): D += [(q, "das") for q in B.get(b, []) if not W[q][2]]
                if not art:
                    for s in ("lich", "ig", "isch", "los", "bar", "haft", "sam", "voll", "frei"):
                        if b.endswith(s) and len(b) - len(s) >= 3:
                            z = b[:-len(s)]; D += [(q, "-" + s) for e in ("", "e", "en", "n") for q in B.get(z + e, [])] + ([(q, "-" + s) for q in B.get(z[:-1], [])] if z[-1] in "s" else [])
                    for p in ("un", "miss", "über", "unter", "wieder", "zurück", "zusammen", "weiter", "durch", "ein", "aus", "auf", "ab", "an", "bei", "her", "hin", "los", "mit", "nach", "vor", "weg", "zu", "um", "be", "ent", "er", "ge", "ver", "zer", "fest", "fort", "frei", "statt", "teil"):
                        if b.startswith(p) and len(b) - len(p) >= 4: D += [(q, p + "-") for q in B.get(b[len(p):], []) if not W[q][2]]
            else:
                for s, E in (("ness", ("",)), ("ly", ("", "le")), ("ment", ("",)), ("er", ("", "e")), ("or", ("", "e")), ("ful", ("",)), ("less", ("",)), ("ity", ("", "e")), ("ation", ("", "e", "ate")), ("ion", ("", "e")), ("able", ("", "e")), ("al", ("", "e")), ("ive", ("", "e")), ("ship", ("",)), ("hood", ("",)), ("y", ("", "e")), ("ance", ("", "e")), ("ence", ("", "e")), ("ing", ("", "e")), ("ed", ("", "e")), ("ist", ("", "e")), ("ism", ("", "e"))):
                    if b.endswith(s) and len(b) - len(s) >= 3:
                        z = b[:-len(s)]; D += [(q, "-" + s) for e in E for q in B.get(z + e, [])] + ([(q, "-" + s) for q in B.get(z[:-1] + "y", [])] if z[-1] == "i" else []) + ([(q, "-" + s) for q in B.get(z[:-1], [])] if len(z) > 3 and z[-1] == z[-2] else [])
                for p in ("un", "in", "im", "dis", "mis", "re", "over", "under", "out", "non", "inter", "co", "pre", "self-"):
                    if b.startswith(p) and len(b) - len(p) >= 4: D += [(q, p + "-") for q in B.get(b[len(p):], [])]
                for x in range(3, len(b) - 2):
                    if x >= 3 and b[:x] in B and b[x:] in B and len(b) >= 7 and b[x:] not in NOR and b[:x] not in NOL: D.append((B[b[x:]][0], "c:" + B[b[:x]][0]))
            D = [(W[q][0], -len(q), q, a) for q, a in D if q != k and W[q][0] <= i and (tl == "de" and not (a[-1] == "-" and W[q][0] >= 5) or tl == "en" and (a not in SOFT or st(uk, ru) & st(W[q][3], W[q][4])))]
            if D: d = min(D); got = ["c", d[3][2:], "", d[2]] if d[3].startswith("c:") else ["d", d[2], d[3]]
        s = sim(b, uk, ru)
        if got and s >= 74: got.append(s)
        elif s >= 74: got = ["i", s]
        if got: out[k] = got
    return W, out
if __name__ == "__main__":
    os.makedirs("words/data/groza", exist_ok=True); import random; random.seed(5)
    for tl in ("de", "en"):
        W, o = build(tl); json.dump(o, open(f"words/data/groza/{tl}.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
        for i, lv in enumerate(LV):
            K = [k for k in W if W[k][0] == i]; n = {t: sum(o.get(k, [""])[0] == t for k in K) for t in "cdi"}; print(tl, lv, len(K), n, f"{100 * sum(n.values()) / max(1, len(K)):.0f}%")
        for t in "cdi": print(t, random.sample([(k, *o[k][1:]) if t != "i" else (k, W[k][3][:18], o[k][1]) for k in o if o[k][0] == t], 40))
    print(os.path.getsize("words/data/groza/de.json"), os.path.getsize("words/data/groza/en.json"))
