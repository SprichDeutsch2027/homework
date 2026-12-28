#!/usr/bin/env python3
"""«Кристалл» — слово в разных контекстах вместе с правилом (28.12.2026; преподаватель: слова соединены с грамматикой).
Берёт озвученные предложения с переводом, находит в каждом то место, где слово показывает правило (артикль после предлога, конец прилагательного, приставка, Partizip …),
и делает грань: пропуск, 3 настоящие формы, тема Грамматики. python3 tools/krist/facets.py СПИСОК_ЗАПИСЕЙ → words/data/krist/NN.json (64 файла, ключ — слово)."""
import sys, json, glob, re, os
from collections import Counter, defaultdict
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); os.chdir(ROOT)
src = open("tools/welt/stationen.py").read(); G0 = {"__file__": ROOT + "/tools/welt/stationen.py", "__name__": "x"}; exec(src[:src.index("FREMD = []")], G0)
E, heard, sinn, TR = G0["E"], G0["heard"], G0["sinn"], G0["TR"]
F = {k: [x for x in v if x[1] == "N" or x[0][:1].islower()] for k, v in json.load(open(os.environ.get("FORMS", "/tmp/wg/F.json"))).items()}; GR = {x["id"]: x["lv"] for x in json.load(open("words/data/gram/de.json"))}; LV = {"A1": 1, "A2": 2, "B1": 3, "B2": 4, "C1": 5}
S = {}
for k, D in E.items():
    for s, (a, n, u, r, q) in D.items():
        if u and r and len(s) < 95: S.setdefault(s, (u, r))
for p in glob.glob("words/data/tx/de/T*.json"):      # реплики и фразы текстов тем
    def walk(x):
        if isinstance(x, dict):
            t = x.get("s")
            if isinstance(t, str) and x.get("uk") and x.get("ru") and 14 < len(t) < 95 and re.search(r"[.!?]$", t) and len(re.findall(r"[.!?]", t)) == 1: S.setdefault(t, (x["uk"], x["ru"]))
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(json.load(open(p)))
for l in [*open("tools/krist/neu.txt"), *(x_.replace("*", "") for x_ in open("tools/welt/ex_b2.txt"))]:      # новые ситуации для бедных слов
    if l[0] != "#" and l.strip():
        w_, s_, u_, r_ = [x.strip() for x in l.split(" | ")]; S.setdefault(s_, (u_, r_)); E.setdefault(w_.lower(), {}).setdefault(s_, (0, 0, u_, r_, 0))
for l in open("tools/welt/bring.txt"):      # просьбы «Принеси» — тоже ситуации слова
    if l[0] != "#" and l.strip():
        w_, *z_ = l.rstrip("\n").split("|")
        for i_ in (0, 3): S.setdefault(z_[i_], (z_[i_ + 1], z_[i_ + 2])); E.setdefault(w_.lower(), {}).setdefault(z_[i_], (0, 0, z_[i_ + 1], z_[i_ + 2], 0))
for fn_, ix_ in (("platz", ((3, None), (6, None))), ("weg", ((1, 0), (7, 0)))):      # «Поставь на место», «Покажи дорогу»
    for l in open(f"tools/welt/{fn_}.txt"):
        if l[0] == "#" or not l.strip(): continue
        z_ = [x.strip() for x in l.rstrip("\n").split("|")]; MB = dict(tisch="der Tisch", sofa="das Sofa", bett="das Bett", regal="das Regal", schrank="der Schrank", kommode="die Kommode", herd="der Herd", kuehl="der Kühlschrank", tuer="die Tür", betten="das Bett", stuehle="der Stuhl", wand="die Wand")
        for i_, k_ in ix_: S.setdefault(z_[i_], (z_[i_ + 1], z_[i_ + 2])); E.setdefault((z_[0] if fn_ == "weg" else MB[z_[1]]).lower(), {}).setdefault(z_[i_], (0, 0, z_[i_ + 1], z_[i_ + 2], 0))
HE = {s for s in S if heard(s)}; print("предложений", len(S), "озвучено", len(HE))
GA = {}      # выражения сада: слово → [левая часть, глагол, правая, uk, ru, предложение, неверные]
for x in json.load(open("words/data/garten/de.json")):
    for y in x.get("x", []):
        s = y["s"].replace("{", "").replace("}", "")
        if y.get("b") and len(y.get("w", [])) >= 2 and heard(s): GA.setdefault(x["k"], []).append([y["a"], y["b"], y["c"], y["uk"], y["ru"], s, y["w"]])
import spacy
N = spacy.load("de_core_news_md", disable=["ner"]); P = {}
for d in N.pipe(list(S), batch_size=256): P[d.text] = [dict(t=t.text, l=t.lemma_, p=t.pos_, m=t.morph.to_dict(), d=t.dep_, h=t.head.i, i=t.idx, g=t.tag_) for t in d]
AKK = set("durch für gegen ohne um".split()); DAT = set("mit nach bei von zu aus seit gegenüber ab außer".split()); WE = set("in an auf über unter vor hinter neben zwischen".split()); GEN = set("wegen während trotz statt innerhalb außerhalb aufgrund dank anstelle".split())
CON = {"im": ("in", "D"), "am": ("an", "D"), "zum": ("zu", "D"), "zur": ("zu", "D"), "beim": ("bei", "D"), "vom": ("von", "D"), "ins": ("in", "A"), "ans": ("an", "A")}
COPT = {"im": ["ins", "in den"], "ins": ["im", "in den"], "am": ["ans", "an den"], "ans": ["am", "an den"], "zum": ["zur", "zu den"], "zur": ["zum", "zu den"], "beim": ["bei der", "bei den"], "vom": ["von der", "von den"]}
DEF = {"M": "der den dem des", "F": "die die der der", "N": "das das dem des", "P": "die die den der"}; EIN = {"M": ["", "en", "em", "es"], "F": ["e", "e", "er", "er"], "N": ["", "", "em", "es"], "P": ["e", "e", "en", "er"]}; CS = "NADG"; DIES = {"M": "er en em es", "F": "e e er er", "N": "es es em es", "P": "e e en er"}
POSS = r"(ein|kein|mein|dein|sein|ihr|unser|euer|eur)"; GN = {"der": "M", "die": "F", "das": "N"}
SEIN = "gehen kommen fahren fliegen laufen reisen steigen fallen wachsen werden bleiben sein passieren sterben aufstehen einschlafen aufwachen springen schwimmen rennen umziehen einziehen wegziehen treten eintreten zurücktreten auftreten landen starten folgen verschwinden entstehen gelingen begegnen geschehen joggen wandern klettern auftauchen untertauchen ausscheiden beitreten scheitern stürzen sinken rausfliegen umknicken untergehen zusammenbrechen ausbrechen aufwachsen ankommen verreisen platzen explodieren flüchten fliehen eskalieren erscheinen genesen verreisen altern ausrutschen stolpern".split()
PERS = [("habe", "bin", "werde"), ("hast", "bist", "wirst"), ("hat", "ist", "wird"), ("haben", "sind", "werden"), ("habt", "seid", "werdet"), ("hatte", "war", "wurde"), ("hatten", "waren", "wurden")]
MOD = {"können": "modal", "müssen": "modal", "wollen": "modal", "sollen": "modal", "dürfen": "modal", "möchten": "modal", "mögen": "modal"}
PRE = "an auf aus ab ein mit vor zu weg los zurück nach fern statt teil fest um her hin herunter heraus zusammen weiter vorbei bei frei".split()
SUB = {"weil": "weil", "dass": "weil", "obwohl": "weil", "wenn": "wenn_als", "als": "wenn_als", "ob": "indirekt", "damit": "damit_um", "bevor": "weil", "nachdem": "plusquam", "während": "gegensatz", "sodass": "folge", "falls": "weil", "sobald": "weil", "bis": "weil", "indem": "indem", "seit": "weil", "seitdem": "weil", "da": "weil", "solange": "weil"}
SUF = [("ung", "die"), ("heit", "die"), ("keit", "die"), ("schaft", "die"), ("tät", "die"), ("ion", "die"), ("ik", "die"), ("enz", "die"), ("anz", "die"), ("chen", "das"), ("lein", "das"), ("ment", "das"), ("ismus", "der"), ("ling", "der")]
def lem(tok, pos):      # начальные формы по словарю форм сайта
    return {x[0] for x in F.get(tok["t"].lower(), []) if x[1] == pos} | ({tok["l"]} if pos == "V" else set())
NOUN = defaultdict(list); VERB = defaultdict(list); ADJ = defaultdict(list); OTH = defaultdict(list)
for s, T in P.items():
    for i, t in enumerate(T):
        if t["t"][:1].isupper() and (i or t["p"] in ("NOUN", "PROPN")):
            for l in {x[0] for x in F.get(t["t"].lower(), []) if x[1] == "N"} | {t["t"]}: NOUN[l].append((s, i))
        if t["p"] in ("VERB", "AUX"):
            pf = next((y["t"] for y in T if y["d"] == "svp" and y["h"] == i), "")
            for l in lem(t, "V"): VERB[pf + l].append((s, i)); (pf and VERB["-" + l].append((s, i)))
        if t["p"] in ("ADJ", "ADV"):
            for l in {x[0] for x in F.get(t["t"].lower(), []) if x[1] == "A"} | {t["t"].lower()}: ADJ[l].append((s, i))
        OTH[t["t"].lower()].append((s, i))
def sp(t): return [t["i"], len(t["t"])]
def three(ok, L):
    L = [x for x in dict.fromkeys(L) if x and x != ok][:2]; return [ok] + L if len(L) == 2 else None
def det_of(T, i):      # артикль и предлог перед существительным
    j = i - 1; adj = None
    while j >= 0 and (T[j]["p"] in ("ADJ", "NUM") or T[j]["g"] in ("ADJA", "CARD")) : adj = j if T[j]["g"] == "ADJA" else adj; j -= 1
    if j < 0: return None, None, adj
    if T[j]["t"].lower() in CON: return j, j, adj
    if T[j]["p"] == "DET" or T[j]["g"].startswith(("PPOSAT", "PIAT", "PDAT", "ART")): return j, (j - 1 if j and T[j - 1]["p"] == "ADP" else None), adj
    if T[j]["p"] == "ADP": return None, j, adj
    return None, None, adj
cap = lambda x, like: x[:1].upper() + x[1:] if like[:1].isupper() else x
def noun(s, i, w):
    T = P[s]; t = T[i]; o = []; g = GN.get(w.split(" ")[0]); base = w.split(" ", 1)[-1]; f = t["t"]
    if not g: return o
    bits = {b for x in F.get(f.lower(), []) if x[1] == "N" and x[0] == base for b in [x[2]]}; bit = 0
    for b in bits: bit |= b if isinstance(b, int) else 0
    d, p, a = det_of(T, i); num = t["m"].get("Number"); plur = f != base and bool(bit & 240) and not bit & 15 or (f == base and num == "Plur" and bit & 240 and d is not None and T[d]["t"].lower() == "die" and g != "F")
    if f != base and not bit and not f.startswith(base): return o
    gg = "P" if plur else g; pr = T[p]["t"].lower() if p is not None else ""; con = CON.get(pr); prep = con[0] if con else pr; sc = {"Nom": "N", "Acc": "A", "Dat": "D", "Gen": "G"}.get(t["m"].get("Case"), "")
    allow = set("A") if prep in AKK else set("D") if prep in DAT else set("AD") if prep in WE else set("GD") if prep in GEN else set("NADG") if not prep else set()
    dt = T[d]["t"].lower() if d is not None and d != p else ""; m = re.match(POSS + r"(e|en|em|er|es)?$", dt)
    if con: c = con[1]
    elif re.match(r"(dies|jed|welch|jen)(er|e|es|en|em)$", dt): c = [x for x, y in zip(CS, DIES[gg].split()) if dt.endswith(y) and len(dt) - len(y) in (3, 4, 5) and re.match(r"(dies|jed|welch|jen)" + y + "$", dt) and x in allow]; c = c[0] if len(c) == 1 else sc if sc in c else ""
    elif dt in ("der", "die", "das", "den", "dem", "des"): c = [x for x, y in zip(CS, DEF[gg].split()) if y == dt and x in allow]; c = c[0] if len(c) == 1 else sc if sc in c else ""
    elif m:
        st = m.group(1); c = [x for x, y in zip(CS, EIN[gg]) if y == (m.group(2) or "") and x in allow]; c = c[0] if len(c) == 1 else sc if sc in c else ""
    else: c = ""
    if d is not None and c:
        D = T[d]; pre = [T[p]["i"], len(T[p]["t"])] if p is not None and p != d else None
        if con: opt = [pr] + COPT[pr]
        elif dt[:3] in ("die", "jed", "wel", "jen") and dt not in ("die",): r_ = re.match(r"(dies|jed|welch|jen)", dt).group(1); opt = three(dt, [r_ + e for e in DIES[gg].split() + ["em", "en", "er"]])
        elif m: opt = three(dt, [m.group(1) + e for e in (EIN[g if not plur else "P"] + ["en", "em", "e", "er"])])
        else: opt = three(dt, [*DEF[gg].split(), "den", "dem", "der"])
        if gg == "P" and f == base and w.startswith(("der ", "das ")): opt = None      # für die / den Vegetarier — верны оба
        if opt:
            opt = [cap(x, D["t"]) for x in opt]; full = DEF[gg].split()[CS.index(c)] + " " + f
            if prep and prep not in GEN or prep in GEN and c == "G":
                top = "praep_akk" if prep in AKK else "dativ" if prep in DAT else "genitiv" if prep in GEN else "wechselpraep"
                o.append(dict(s=s, h=sp(D), o=opt, g=top, y="prep", v=[prep, c, full], q=pre, z=prep + c + gg))
            elif not prep and not m or m and m.group(1) != "kein":
                if c == "A" and gg == "M" and t["d"] in ("oa", "nk", "cj"): o.append(dict(s=s, h=sp(D), o=opt, g="akkusativ", y="akk", v=[full], z="AM"))
                elif c == "D" and t["d"] == "da": o.append(dict(s=s, h=sp(D), o=opt, g="dativ", y="dat", v=[full], z="D" + gg))
                elif c == "G" and t["d"] == "ag": o.append(dict(s=s, h=sp(D), o=opt, g="genitiv", y="gen", v=[full], z="G" + gg))
                elif c == "N" and gg != "P" and t["d"] == "sb" and not m:
                    q = next(((x, y) for x, y in SUF if base.endswith(x) and y == w[:3] and len(base) > len(x) + 2), None); o.append(dict(s=s, h=sp(D), o=[cap(x, D["t"]) for x in [w[:3]] + [x for x in ("der", "die", "das") if x != w[:3]]], g="wortbildung" if q else "artikel", y="suf" if q else "nom", v=[q[0], q[1]] if q else [w], z="N" + gg))
            if m and m.group(1) == "kein": o.append(dict(s=s, h=sp(D), o=[D["t"], "nicht", cap("nichts", D["t"])], g="negation", y="kein", v=[f], z="K"))
        if a is not None and a == i - 1:
            A = T[a]["t"]; e = re.search(r"(en|er|es|em|e)$", A); std = {("M", "N"): "er", ("F", "N"): "e", ("N", "N"): "es", ("M", "A"): "en", ("F", "A"): "e", ("N", "A"): "es"} if m and m.group(1) != "x" else {}
            want = (std.get((gg, c), "en") if m and not (m.group(2) and gg in "MN" and c in "DG") else {("M", "N"): "e", ("F", "N"): "e", ("N", "N"): "e", ("F", "A"): "e", ("N", "A"): "e"}.get((gg, c), "en")) if gg != "P" else "en"
            if e and e.group(1) == want:
                r = A[:-len(want)]; opt = three(A, [r + x for x in ("e", "en", "er", "es", "em")][:: 1 if want != "e" else 1])
                if opt: o.append(dict(s=s, h=sp(T[a]), o=opt, g="adj_ein" if m else "adj_der", y="adj", v=[D["t"].lower() + " " + A + " " + f], q=sp(D), z="J" + c + gg))
    if plur and f != base and not (i == 0 and f.endswith("n") and len(T) > 1 and (T[1]["t"].endswith("t") or T[1]["t"] in ("war", "kann", "soll", "muss", "darf"))) and not (d is not None and re.search("(des|es)$", T[d]["t"].lower())):
        opt = three(f, [base, f + "n" if not f.endswith(("n", "s")) else "", base + "s" if f.endswith("s") else ""] ) or None
        opt = opt or ([f, base] if f != base else None); o.append(dict(s=s, h=sp(t), o=opt, g="plural", y="pl", v=[w, "die " + (f if w.startswith("die ") and NP.get(base) == base else NP.get(base, f))], z="PL"))
    return o
def fin(T, i): return T[i]["m"].get("VerbForm") == "Fin"
def pre_split(w): 
    for x in sorted(PRE, key=len, reverse=True):
        if w.startswith(x) and len(w) > len(x) + 3 and any(y[1] == "V" for y in F.get(w[len(x):], [])): return x, w[len(x):]
    return "", w
def vform(v, tag): return [k for k in VF.get(v, {}).get(tag, [])]
VF = defaultdict(lambda: defaultdict(list))
for k, L in F.items():
    for x in L:
        if x[1] == "V" and isinstance(x[2], str):
            for y in x[2].split("|"): VF[x[0]][y].append(k)
def zuf(v):      # zu kaufen, но einzukaufen
    x = next(iter(vform(v, "Zu")), "x y"); return "zu " + v if " " in x or x.lower() == "zu" + v.lower() else x
nv = lambda x: x.replace("ä", "a").replace("ie", "e").replace("i", "e")
def verb(s, i, w):
    T = P[s]; t = T[i]; f = t["t"]; o = []; rf = w.startswith("sich "); ws = w.split(" "); base = next((x for x in ws if x.endswith("n") and x not in ("sich", "an", "von", "in", "haben") or x == "haben"), ws[-1]); pf, st = pre_split(base); low = f.lower()
    sv = next((j for j, y in enumerate(T) if y["d"] == "svp" and y["h"] == i), None); tags = {y for x in F.get(low, []) if x[1] == "V" and x[0] in (base, st) for y in str(x[2]).split("|")}
    aux = [j for j, y in enumerate(T) if y["p"] == "AUX" and y["t"].lower() in {z for p in PERS for z in p} and j != i and abs(j - i) < 14]
    if sv is not None and pf and T[sv]["t"].lower() == pf:
        o.append(dict(s=s, h=sp(T[sv]), o=three(T[sv]["t"], [x for x in ("an", "auf", "aus", "ab", "ein", "mit", "zu", "vor") if x != pf and not F.get(x + st)] + ["an", "auf"]), g="trennbar", y="tren", v=[pf + "|" + st, f + " … " + pf], q=sp(t), z="T"))
    pz = (t["g"] == "VVPP" or t["m"].get("VerbForm") == "Part") and any(x[1] == "V" and "Part2" in str(x[2]).split("|") for x in F.get(low, []))
    if pz and aux:
        j = min(aux, key=lambda j: abs(j - i) if T[j]["t"].lower() not in ("sein", "werden") else 99); x = T[j]["t"]; row = next(p for p in PERS if x.lower() in p); wh = row.index(x.lower()); worden = any(y["t"].lower() == "worden" for y in T); modal = any(y["l"] in MOD or y["g"] == "VMFIN" for y in T)
        isS = base in SEIN or st in SEIN and not base.startswith(("be", "ver", "er", "ent", "zer", "miss")) and base not in ("anfahren", "überfahren", "angehen", "umgehen", "übergehen", "ablaufen", "anfallen", "gefallen", "abfliegen") or base in ("ablaufen", "abfliegen")
        if len(aux) == 1 and not modal and not worden:
            if wh == 1 and isS: o.append(dict(s=s, h=sp(T[j]), o=[x, cap(row[0], x), cap(row[2], x)], g="plusquam" if x.lower() in ("war", "waren") else "perfekt", y="perfs", v=[base, ("war " if x.lower() in ("war", "waren") else "ist ") + low], q=sp(t), z="PS"))
            elif wh == 0: o.append(dict(s=s, h=sp(t), o=three(f, [base, next(iter(vform(base, "Prät.1/3Sg")), ""), next(iter(vform(base, "Präs.3Sg")), "")]), g="plusquam" if x.lower() in ("hatte", "hatten") else "perfekt", y="perfh", v=[base, ("hatte " if x.lower() in ("hatte", "hatten") else "hat ") + low], q=sp(T[j]), z="PH"))
            elif wh == 2 and not (i + 1 < len(T) and T[i + 1]["t"] == "sein"): o.append(dict(s=s, h=sp(T[j]), o=[x, cap(row[0], x), cap({"wird": "werden", "werden": "wird", "werde": "wird", "wurde": "wurden", "wurden": "wurde", "wirst": "wird", "werdet": "wird"}[x.lower()], x)], g="passiv", y="pas", v=[low], q=sp(t), z="PA"))
            elif wh == 1 and not isS and base not in ("wohnen", "abbrechen", "brechen", "heilen", "erschrecken", "trocknen", "nachsehen", "verlieren", "vergleichen", "versprechen", "ausschlafen", "liegen", "denken", "fragen", "hochfahren", "stehen", "sitzen", "schlafen", "machen"): o.append(dict(s=s, h=sp(t), o=three(f, [base, next(iter(vform(base, "Präs.3Sg")), "")]), g="passiv2", y="zust", v=[low], q=sp(T[j]), z="PZ"))
        elif modal and any(y["t"].lower() == "werden" for y in T): 
            j = next(k for k, y in enumerate(T) if y["t"].lower() == "werden"); o.append(dict(s=s, h=sp(T[j]), o=["werden", "worden", "wird"], g="passiv2", y="pasm", v=[low], q=sp(t), z="PM"))
    if t["g"] in ("VVINF", "VAINF", "VVIZU") or t["m"].get("VerbForm") == "Inf":
        if t["g"] == "VVIZU" and "zu" in low and low != base or i and T[i - 1]["g"] == "PTKZU":
            h = sp(t) if t["g"] == "VVIZU" else [T[i - 1]["i"], t["i"] + len(f) - T[i - 1]["i"]]; ok = s[h[0]:h[0] + h[1]]; um = any(y["t"].lower() == "um" and y["p"] in ("SCONJ", "ADP") and k < i for k, y in enumerate(T)); ps = any(y["t"].lower() in ("ist", "sind", "war") for y in T) and not um and not any(y["t"] == "," for y in T)
            if not ps: o.append(dict(s=s, h=h, o=three(ok, [base, next(iter(vform(base, "Präs.1Sg")), "") or st, "zu " + st if pf and t["g"] == "VVIZU" else ""]), g="damit_um" if um else "zu_inf", y="umzu" if um else "zu", v=[ok], z="ZU"))
        else:
            m = next((j for j, y in enumerate(T) if y["g"] == "VMFIN" or y["l"] in MOD and y["p"] in ("AUX", "VERB")), None)
            if m is not None and m < i and not (i + 1 < len(T) and T[i + 1]["g"] in ("VVINF", "VAINF", "VMINF") or T[t["h"]]["l"] == "lassen"):
                x = T[m]["t"].lower(); k2 = bool(re.match("könnt|möcht|dürft|müsst|sollt", x)) and "Konj2" in str(F.get(x)); pt = bool(re.match("konnt|musst|wollt|durft|sollt", x)) and not k2; k2 = k2 and not x.startswith("möcht")
                o.append(dict(s=s, h=sp(t), o=three(f, [next(iter(vform(base, "Präs.3Sg")), ""), zuf(base), next(iter(vform(base, "Präs.1Sg")), "")]), g="konj2" if k2 else "war_hatte" if pt and x not in ("musst", "wollt", "sollt") else "modal", y="mod", v=[T[m]["t"], base], q=sp(T[m]), z="MO" + ("2" if k2 else "")))
            j = next((j for j, y in enumerate(T) if y["t"].lower() in ("werde", "wirst", "wird", "werden", "werdet") and y["p"] == "AUX" and j < i), None)
            if j is not None: o.append(dict(s=s, h=sp(t), o=three(f, [next(iter(vform(base, "Part2")), ""), zuf(base)]), g="futur", y="fut", v=[T[j]["t"], base], q=sp(T[j]), z="FU"))
            j = next((j for j, y in enumerate(T) if y["t"].lower() in ("würde", "würdest", "würden", "würdet") and j < i), None)
            if j is not None: o.append(dict(s=s, h=sp(t), o=three(f, [next(iter(vform(base, "Part2")), ""), zuf(base)]), g="konj2", y="wue", v=[T[j]["t"], base], q=sp(T[j]), z="K2"))
    if fin(T, i) and not pz:
        c = next((j for j in range(i - 1, -1, -1) if T[j]["p"] == "SCONJ" and T[j]["t"].lower() in SUB or T[j]["t"] == ","), None); c = c if c is not None and T[c]["t"].lower() in SUB else None
        nx = T[i + 1]["t"] if i + 1 < len(T) else "."
        if c is not None and nx in (",", ".", "!", "?") and i - c >= 2 and T[c + 1]["p"] == "PRON":
            sb = T[c + 1]["t"]; mid = s[T[c + 1]["i"] + len(sb):t["i"]].strip(); a0 = T[c + 1]["i"]; ok = s[a0:t["i"] + len(f)]; fs = pf if pf and low.startswith(pf) and st != base else ""; f1 = f[len(fs):]; en = (" " + mid if mid else "") + (" " + fs if fs else ""); A = [f"{f1} {sb}{en}"]; (mid or fs) and A.insert(0, f"{sb} {f1}{en}")
            o.append(dict(s=s, h=[a0, len(ok)], o=[ok] + A, g=SUB[T[c]["t"].lower()], y="end", v=[T[c]["t"].lower(), f], q=sp(T[c]), z="NS"))
        if t["m"].get("Mood") == "Imp" and i == 0 and "Imp.2Sg" in str(tags) : o.append(dict(s=s, h=sp(t), o=three(f, [cap(x, f) for x in [next(iter(vform(st, "Präs.2Sg")), ""), st, next(iter(vform(st, "Präs.1Sg")), "")]]), g="imperativ", y="imp", v=[base, f], z="IM"))
        p3 = next(iter(vform(st, "Präs.3Sg")), ""); p1 = next(iter(vform(st, "Präs.1Sg")), ""); p2 = next(iter(vform(st, "Präs.2Sg")), "")
        if low in (p3, p2) and p1 and not p3.startswith(re.sub("e$", "", p1)) and re.sub("e?rn$|e?ln$|en$", "", st)[-3:] != "" and nv(p3)[:3] == nv(st)[:3] and re.search("[äi]", p3) and not re.search("(el|er)n$", st) and st not in ("sein", "haben", "werden"): o.append(dict(s=s, h=sp(t), o=three(f, [cap(x, f) for x in ([p1, p2 if low == p3 else p3] if any(y["t"].lower() == "sie" and y["d"] == "sb" for y in T) else [p1, st])]), g="vokalwechsel", y="vok", v=[base, "er " + p3], z="VW"))
        elif t["m"].get("Tense") == "Past" and any(x.startswith("Prät") for x in tags): o.append(dict(s=s, h=sp(t), o=three(f, [cap(x, f) for x in [next(iter(vform(st, "Part2")), ""), next(iter(vform(st, "Prät.1/3Sg" if low.endswith("en") else "Prät.3Pl")), ""), st]]), g="war_hatte" if st in ("sein", "haben") else "praeteritum", y="prt", v=[base, low], z="PT"))
        elif any(x.startswith("Konj2") for x in tags) and not any(x.startswith("Prät") for x in tags): o.append(dict(s=s, h=sp(t), o=three(f, [cap(x, f) for x in [next(iter(vform(st, "Prät.1/3Sg")), ""), p3, st]]), g="konj2", y="k2", v=[base, low], z="K2"))
        elif t["m"].get("Tense") == "Pres":
            sb = next((y["t"] for y in T if y["d"] == "sb" and y["h"] == i), ""); 
            if sb.lower() in ("ich", "du", "er", "sie", "es", "wir", "ihr") and st not in ("sein", "haben", "werden"): o.append(dict(s=s, h=sp(t), o=three(f, [cap(x, f) for x in ([p1, p2] if sb.lower() == "sie" else [p3, p1, st, p2])]), g="praesens", y="prs", v=["sie" if sb.lower() == "sie" and low == p3 else sb if sb == "Sie" else sb.lower(), low], z="PR"))
    if rf:
        j = next((j for j, y in enumerate(T) if y["t"] in ("mich", "mir", "dich", "dir", "sich", "uns", "euch")), None)
        if j is not None: x = T[j]["t"]; o.append(dict(s=s, h=sp(T[j]), o=[x] + {"mich": ["mir", "sich"], "mir": ["mich", "sich"], "dich": ["dir", "sich"], "dir": ["dich", "sich"], "sich": ["ihn", "ihr"], "uns": ["sich", "wir"], "euch": ["sich", "ihr"]}[x], g="reflexiv", y="ref", v=[w, x], q=sp(t), z="RF"))
    pp = next((x for x in ws[1:] if x in WE | AKK | DAT and x != "um" or x in ("um",) and len(ws) > 2), None)
    if pp and ws[-1] == pp or pp and "+" in w:
        j = next((j for j, y in enumerate(T) if y["t"].lower() == pp and y["p"] in ("ADP", "ADV")), None)
        if j is not None: o.append(dict(s=s, h=sp(T[j]), o=[T[j]["t"]] + [cap(x, T[j]["t"]) for x in ("auf", "an", "für", "mit", "über", "von", "um", "zu") if x != pp and x not in VPX.get(base, "").split()][:2], g="verb_praep", y="vp", v=[base, pp], q=sp(t), z="VP"))
    for x in o:
        if x["o"] and x["y"] != "end": x["o"] = [cap(y, x["o"][0]) for y in x["o"]]
    return [x for x in o if x["o"] and len(x["o"]) == 3 and len(set(x["o"])) == 3]
VPX = dict(bewerben="auf um bei", freuen="auf über an", sprechen="mit über von für", reden="mit über von", erzählen="von über", berichten="von über", schreiben="an über mit für", leiden="an unter", kämpfen="für gegen um mit", arbeiten="an für mit über", informieren="über für", diskutieren="mit über", streiten="mit über um", verabreden="mit für", telefonieren="mit über", spielen="mit um für", lachen="über mit", nachdenken="über", träumen="von", denken="an über von", halten="von für an", passen="zu auf", gehören="zu", fragen="nach um", bitten="um für", danken="für", entschuldigen="für bei", interessieren="für an", sorgen="für um", kümmern="um", bestehen="aus auf in", unterhalten="mit über", treffen="mit auf", verstehen="mit von unter", liegen="an auf in", ankommen="auf an in", hängen="an von")
def adj(s, i, w):
    T = P[s]; t = T[i]; f = t["t"]; o = []; low = f.lower(); dg = str([x[2] for x in F.get(low, []) if x[1] == "A" and x[0] == w])
    if "Komp" in dg and low.endswith("er") and (t["m"].get("Degree") == "Cmp" or "Pos" not in dg) and t["g"] != "ADJA" and w not in ("viel",): o.append(dict(s=s, h=sp(t), o=[f, cap(w, f)] + ["am " + next((k for k in SUP.get(w, [])), "").replace("am ", "")], g="komparativ", y="kmp", v=[w, low], z="KO"))
    elif t["g"] == "ADJA" and i + 1 < len(T) and T[i + 1]["p"] == "NOUN":
        m = re.search(r"(en|er|es|em|e)$", f)
        if m and low != w and low[: len(low) - len(m.group(1))] == w or m and w.endswith(("el", "er")) and low != w:
            r = f[:-len(m.group(1))]; d, p, a = det_of(T, i + 1); dt = T[d]["t"].lower() if d is not None else ""; opt = three(f, [r + x for x in ("e", "en", "er", "es")]); e = bool(re.match(POSS, dt)); o.append(dict(s=s, h=sp(t), o=opt, g="partizip" if re.search("end$", w) and any(x[1] == "V" for x in F.get(w[:-1], [])) else "adj_ein" if e else "adj_der", y="adj", v=[((dt + " ") if dt else "") + f + " " + T[i + 1]["t"]], q=sp(T[d]) if d is not None else None, z="J" + t["m"].get("Case", "")[:1] + t["m"].get("Gender", "")[:1]))
    elif low == w and t["g"] == "ADJD" and T[t["h"]]["l"] == "sein": o.append(dict(s=s, h=sp(t), o=[f, re.sub("e$", "", f) + ("es" if f.endswith("e") else "e"), re.sub("e$", "", f) + "en"], g="adj_ein", y="prd", v=[f], q=sp(T[t["h"]]), z="PD"))
    return [x for x in o if x["o"] and len(set(x["o"])) == 3 and all(len(y) > 3 or y != "am " for y in x["o"])]
NP = {}
for k, L in F.items():
    for x in L:
        if x[1] == "N" and isinstance(x[2], int) and x[2] & 16: NP.setdefault(x[0], k[:1].upper() + k[1:])
SUP = defaultdict(list)
for k, L in F.items():
    for x in L:
        if x[1] == "A" and "Sup" in str(x[2]) and k.endswith("sten"): SUP[x[0]].append(k)
def inv(s, w):      # слово в начале — глагол всё равно на втором месте
    T = P[s]
    if len(T) > 3 and T[0]["t"].lower() == w and T[1]["m"].get("VerbForm") == "Fin" and T[2]["p"] == "PRON" and T[2]["d"] == "sb" and s[-1] != "?":
        a = T[1]["i"]; ok = s[a:T[2]["i"] + len(T[2]["t"])]; v, b = T[1]["t"], T[2]["t"]; mid = [y for y in T[3:4] if y["p"] in ("ADV", "PRON", "NOUN", "DET")]
        return [dict(s=s, h=[a, len(ok)], o=[ok, f"{b} {v}"], g="konnektoren" if w in ("deshalb", "trotzdem", "darum", "deswegen", "dann", "außerdem", "sonst") else "wortstellung", y="v2", v=[T[0]["t"], v], z="V2")]
    return []
def word(w):
    o = []; tr = TR.get("=" + w) or TR.get("k" + G0["kk"](w)); U, R_ = (tr[0]["uk"], tr[0]["ru"]) if tr else ("", "")
    b = w.split(" ", 1)[-1] if w[:4] in ("der ", "die ", "das ") else w
    if b != w and " " not in b: L, f = NOUN.get(b, []), noun
    elif b == w and " " not in w and w[:1].islower() and (w.endswith("n") and any(x[1] == "V" and "Inf" in str(x[2]).split("|") for x in F.get(w, [])) or pre_split(w)[0]): L, f = VERB.get(w, []), verb
    elif re.match(r"sich \w+", w) or re.match(r"\w+n (auf|an|für|mit|über|von|nach|um|zu|in|vor|aus|bei|gegen)\b", w): ws = w.split(" "); k = ws[1] if ws[0] == "sich" else ws[0]; pf, st = pre_split(k); L, f = VERB.get(k, []), verb
    elif b == w and " " not in w and w[:1].islower(): L, f = ADJ.get(w, []), adj
    else: L, f = [], None
    seen = set()
    for s, i in L:
        u, r = S[s]
        if (s, i) in seen: continue
        seen.add((s, i))
        if not (s in E.get(w.lower(), {}) or not U or sinn(U, R_, u, r)): continue      # другое значение
        if w.startswith("sich ") and not any(y["t"] in ("mich", "mir", "dich", "dir", "sich", "uns", "euch") for y in P[s]): continue
        try: o += f(s, i, w)
        except (StopIteration, IndexError, KeyError): pass
    if b == w and " " not in w and w[:1].islower():
        for s, i in OTH.get(w, []):
            if i == 0 and (s in E.get(w, {}) or not U or sinn(U, R_, *S[s])): o += inv(s, w)
    return o, len({x[0] for x in L})
GEN_ = {}
for p_ in glob.glob("words/data/topics/T*.json"):
    for w_ in json.load(open(p_))["words"]:
        a_, _, b_ = w_["w"].partition(" ")
        if a_ in GN and b_ and " " not in b_: GEN_.setdefault(b_, a_)
def teil(h):      # первая часть сложного слова настоящая: Haus-, Arbeit-s-, Frau-en-, Fahr(en)-
    h = h.strip("-"); C = [h] + [h[:-len(x)] for x in ("s", "es", "n", "en", "er", "e") if h.endswith(x) and len(h) > len(x) + 2]
    return any(z in GEN_ or z.lower() in F or z.lower() + "en" in F or z + "e" in GEN_ for z in C if len(z) > 2)
def solo(w):
    a, _, b = w.partition(" "); tr = TR.get("=" + w) or TR.get("k" + G0["kk"](w))
    if a not in GN or not b or not tr or "(" in b: return []
    q = next(((x, y) for x, y in SUF if b.endswith(x) and y == a and len(b) > len(x) + 2 and " " not in b), None); L = [a] + [x for x in ("der", "die", "das") if x != a]
    if " " not in b:
        for k in range(3, len(b) - 3):      # самая длинная вторая часть: Haus|tür → die Tür
            t = b[k].upper() + b[k + 1:]; h = b[:k]
            if GEN_.get(t) == a and len(t) > 3 and t not in ('Teller', 'Teig', 'Tand', 'Riese', 'Ecke', 'Rate') and teil(h): return [dict(s=w, h=[0, 3], o=L, g="wortbildung", y="komp", v=[a + " " + t], z="W")]
    return [dict(s=w, h=[0, 3], o=L, g="wortbildung", y="suf", v=list(q), z="W")] if q else []
NV = "machen nehmen geben stellen bringen kommen treffen haben halten ziehen führen".split()
def paar(w):
    ws = w.split(" "); v = ws[-1]; o = []
    if len(ws) < 2 or ws[0] == "sich" or not v[:1].islower() or not any("Inf" in str(x[2]).split("|") and x[1] == "V" for x in F.get(v, [])) or not any(x[:1].isupper() for x in ws[:-1]): return o
    for s in E.get(w.lower(), {}):
        if s not in S: continue
        for t in P[s]:
            tg = [y for x in F.get(t["t"].lower(), []) if x[1] == "V" and x[0] == v for y in str(x[2]).split("|")]
            if not tg: continue
            c = [x for x in dict.fromkeys(next(iter(vform(z, y)), "") for z in NV if z != v and z not in w for y in tg[:1]) if x and " " not in x]; k = sum(map(ord, w)) % max(1, len(c) - 1)
            if len(c) > 2: o.append(dict(s=s, h=sp(t), o=[t["t"], cap(c[k], t["t"]), cap(c[k + 1], t["t"])], g="nvv", y="nvv", v=[w], z="NV" + v))
            break
    return o
def eins(x):      # слово и его причина — в одном предложении: «Es wird dunkel. Wir sollten …» — не Futur
    q = x.get("q")
    if not q or not q[1]: return True
    a, b = sorted([(q[0], q[0] + q[1]), (x["h"][0], x["h"][0] + x["h"][1])]); z = x["s"][a[1]:b[0]]; return not (re.search(r"(?<!\d)[.!?:;]\s|[“”] –", z) or "," in z and x["y"] in ("fut", "mod", "wue"))
def pick(o, lim=6):      # разные правила и разные ситуации; не больше двух граней на тему, предложение — один раз
    o = [x for x in o if eins(x) and not (x["y"] == "pl" and x["s"].startswith(("Reisen inspiriert", "Viele Verbraucher lesen die Etiketten", "Am Hof gilt eine strenge Etikette")))]; o.sort(key=lambda x: (RANK.get(x["y"], 5) + (0 if x["s"] in HE else 1.5), len(x["s"]))); r = []; gs = Counter(); zs = set(); ss = set()
    for rnd in (0, 1):
        for x in o:
            if len(r) >= lim: break
            if x["s"] in ss or x["z"] in zs or gs[x["g"]] > rnd: continue
            r.append(x); ss.add(x["s"]); zs.add(x["z"]); gs[x["g"]] += 1
    return sorted(r, key=lambda x: LV.get(GR.get(x["g"], "A1"), 1))
RANK = dict(nvv=0, prep=1, akk=1, dat=1, gen=1, adj=3, pl=2, nom=4, suf=2, kein=3, tren=0, perfs=1, perfh=2, pas=1, pasm=1, zust=2, umzu=1, zu=1, mod=3, fut=2, wue=2, end=1, imp=3, vok=2, prt=3, k2=2, prs=5, ref=1, vp=0, kmp=1, prd=5, v2=2)
if __name__ == "__main__":
    W = {w["w"] for p in glob.glob("words/data/topics/T*.json") for w in json.load(open(p))["words"]} | {w[0] for f in glob.glob("words/data/sprint/de_*.json") for w in json.load(open(f))["w"]} | {x[0] for f in glob.glob("welt/t/[0-9]*.json") for x in json.load(open(f))["w"]}
    ST = {x[0] for f in glob.glob("welt/t/[0-9]*.json") for x in json.load(open(f))["w"][:8]}; OUT = {}; C = Counter(); GC = Counter(); X = 0; NEED = Counter()
    for w in W:
        o, n = word(w); o += paar(w); r = pick(o); r += solo(w) if len(r) < 3 and not any(x["g"] == "wortbildung" for x in r) else []; ga = GA.get(w, [])[:3]
        if r or ga: OUT[w] = [[x["s"], *S.get(x["s"], ((TR.get("=" + w) or TR.get("k" + G0["kk"](w)) or [{"uk": "", "ru": ""}])[0]["uk"], (TR.get("=" + w) or TR.get("k" + G0["kk"](w)) or [{"uk": "", "ru": ""}])[0]["ru"])), *x["h"], x["o"], x["g"], x["y"], x["v"], x.get("q") or 0] for x in r], ga
        if w in ST: C[min(6, len(r))] += 1; X += bool(ga)
        for x in r: GC[x["g"]] += 1; NEED.update([] if x["s"] in HE or x["y"] in ("suf", "komp") and x["z"] == "W" else [x["s"]])
    H = defaultdict(dict)
    for w, v in OUT.items(): H[sum(map(ord, w.lower())) % 64][w] = v if v[1] else [v[0]]
    os.makedirs("words/data/krist", exist_ok=True)
    for h in range(64): json.dump(H[h], open(f"words/data/krist/{h:02d}.json", "w"), ensure_ascii=False, separators=(",", ":"))
    json.dump({x["id"]: [x["t"], x["lv"], x["uk"], x["ru"], x.get("table") or []] for x in json.load(open("words/data/gram/de.json"))}, open("words/data/krist/gram.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print("слов", len(W), "с гранями", len(OUT), "| станции, первые 8: граней", sorted(C.items()), "выражения", X); print(GC.most_common()); json.dump(NEED.most_common(), open("/tmp/wg/need.json", "w"), ensure_ascii=False); print("ждут записи", len(NEED))
    print(sum(os.path.getsize(f) for f in glob.glob("words/data/krist/*.json")) // 1024, "КБ")
