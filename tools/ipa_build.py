# Sprich-Stimme, Г0: база транскрипций для слов сайта.
#   python3 tools/ipa_build.py [/home/claude/ipa]     (после tools/ipa_ex.py; ~3 мин)
# Источники по порядку: de.wiktionary (немецкий) / en.wiktionary, американское произношение (английский) → немецкие статьи en.wiktionary /
#   CMUdict (американский, BSD) → наши правила (tools/ipa_g2p.py: разложение на известные слова, сокращения по буквам)
#   → обученная модель чтения (Г1, words/data/g2p/*.onnx, tools/g2p_nn) вместо правил чтения букв; без файлов модели — правила, как в Г0.
# Пишет:
#   words/data/ipa/<de|en>/pXX.json — слово (как в словаре сайта, с регистром) → IPA для показа. Значение:
#       "ˈbaːnˌhoːf"                — из Викисловаря (скобки не храним);
#       "~ˈkʊndn̩ˌnʊmɐ"              — посчитано правилами (знак ~ в начале);
#       ["moˈdɛʁn", "ˈmoːdɐn"]       — омограф: первое — для этого слова словаря (по переводу), дальше — другие чтения;
#     корзина: XX = trH(слово) % 256 (как в morph.js), шестнадцатеричная.
#   tools/voice/ipa_risk_<язык>.json — рискованные слова (омографы, чужие звуки, трудное ударение) с пометкой, есть ли запись голоса.
#   /home/claude/ipa/<язык>_lex.json — полный словарь (для замеров tools/ipa_test.py).
import json, os, re, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "voice"))
from ipa_g2p import canon, canon_cmp, display, G2P, DeRules, is_vowel
W = os.path.join(HERE, "..", "words")
WD = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/ipa"

BAD_DE = ("austria", "österreich", "swiss", "schweiz", "bavar", "bair", "regional", "north", "süd", "nord", "spontan", "umgangs", "rare",
          "plural", "subjunctive", "indicative", "englisch", "russisch", "chinesisch", "spanisch", "französisch", "italienisch", "dialekt",
          "hessisch", "westmittel", "selten", "veraltet", "schwäb", "sächs", "germany")
GOOD_EN = ("general-american", "us")
BAD_EN = ("received-pronunciation", "uk", "australia", "new-zealand", "scotland", "canada", "india", "ireland", "wales", "british",
          "northern-england", "south", "dialect", "non-rhotic", "obsolete", "rare", "nyc", "singapore", "philippines", "jamaica", "africa",
          "northumbria", "east", "west", "cockney", "estuary", "pirate", "hk", "malaysia")

def trH(s):            # = M.trH в morph.js (FNV-1a по кодам UTF-16)
    h = 0x811c9dc5; b = s.encode("utf-16-le")
    for i in range(0, len(b), 2):
        h ^= b[i] | b[i + 1] << 8; h = (h * 0x01000193) & 0xFFFFFFFF
    return h

def pick_de(I):
    ok = [i for i, t in I if not any(b in " ".join(t).lower() for b in BAD_DE)]
    main = [i for i, t in I if not t] or ok
    return (main[0] if main else None), ok

def pick_en(I):
    us = [i for i, t in I if any(g == x.lower() for x in t for g in GOOD_EN)]
    plain = [i for i, t in I if not t]
    uk = [i for i, t in I if any(x.lower() in ("received-pronunciation", "uk", "british") for x in t)]
    ok = us or plain
    return (ok[0] if ok else None), ok, (uk[0] if uk else None)

def load_wikt(tl):
    D = collections.defaultdict(list)
    for l in open(os.path.join(WD, f"{tl}_wikt.jsonl")):
        o = json.loads(l)
        if not o["i"]: continue
        if tl == "de": main, ok = pick_de(o["i"]); uk = None
        else: main, ok, uk = pick_en(o["i"])
        if not main and not uk: continue
        D[o["w"]].append({"p": o["p"], "m": main, "ok": ok, "uk": uk, "ru": o["ru"], "g": o["g"], "fo": o["fo"], "au": o["au"]})
    return D

ARPA = {"AA": "ɑ", "AE": "æ", "AH": "ʌ", "AO": "ɔ", "AW": "aʊ", "AY": "aɪ", "EH": "ɛ", "ER": "ɝ", "EY": "eɪ", "IH": "ɪ", "IY": "i",
        "OW": "oʊ", "OY": "ɔɪ", "UH": "ʊ", "UW": "u", "B": "b", "CH": "tʃ", "D": "d", "DH": "ð", "F": "f", "G": "ɡ", "HH": "h", "JH": "dʒ",
        "K": "k", "L": "l", "M": "m", "N": "n", "NG": "ŋ", "P": "p", "R": "ɹ", "S": "s", "SH": "ʃ", "T": "t", "TH": "θ", "V": "v", "W": "w",
        "Y": "j", "Z": "z", "ZH": "ʒ"}

def cmu_seq(P):
    seq = []
    for p in P:
        st = p[-1] if p[-1] in "012" else ""; b = ARPA[p.rstrip("012")]
        if b == "ʌ" and st == "0": b = "ə"
        if b == "ɝ" and st == "0": b = "ɚ"
        mark = "ˈ" if st == "1" else ("ˌ" if st == "2" else "")
        seq.append(mark + b)
    return seq

def load_cmu():
    import glob
    f = glob.glob("/tmp/cmu/x/cmudict/data/cmudict.dict")
    if not f:
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "download", "cmudict==1.1.3", "--no-deps", "-q", "-d", "/tmp/cmu"], check=True)
        import zipfile; zipfile.ZipFile(glob.glob("/tmp/cmu/cmudict-*.whl")[0]).extractall("/tmp/cmu/x")
        f = glob.glob("/tmp/cmu/x/cmudict/data/cmudict.dict")
    C = {}
    for l in open(f[0], encoding="latin-1"):
        l = l.split("#")[0].split()
        if not l: continue
        w = l[0].split("(")[0]
        if w in C:
            CMU_V.setdefault(w, [C[w]]).append(display("en", cmu_seq(l[1:]))); continue
        C[w] = display("en", cmu_seq(l[1:]))
    return C

def tokens_ok(seq):
    return all(t for t in seq)

def ru_match(entry, ru, uk):
    import unicodedata
    entry = dict(entry, ru=[unicodedata.normalize("NFC", "".join(c for c in unicodedata.normalize("NFD", t) if c not in "\u0301\u0300")) for t in entry["ru"]])
    q = set(re.findall(r"[а-яёіїєґ']{3,}", (ru + " " + uk).lower()))
    t = set(re.findall(r"[а-яёіїєґ']{3,}", " ".join(entry["ru"]).lower() + " " + entry["g"].lower()))
    return len(q & t)

FOREIGN_DE = re.compile(r"[ʒθðɹwæʌɑɒ]|d͡?ʒ|̃|ɔː|ɜ")

def main():
    for tl in (os.environ.get("TL") or "de,en").split(","):        # TL=de — только немецкий
        d = json.load(open(os.path.join(W, "data", "read", f"{tl}.json")))
        A = load_wikt(tl)
        if tl == "de":
            B = collections.defaultdict(list)
            for l in open(os.path.join(WD, "de_en.jsonl")):
                o = json.loads(l)
                if not o["i"]: continue
                ok = [i for i, t in o["i"] if not any(x.lower() in ("austria", "switzerland", "southern-germany", "bavaria") for x in t)]
                if ok: B[o["w"]].append(ok[0])
            CMU = {}
        else:
            CMU = load_cmu()
        lemmas = [(e[0].split(" (")[0], e) for e in d["L"]]
        forms = list(d["F"].keys())
        inread = {e[0].split(" (")[0] for e in d["L"]} | set(forms); site, more = extra_words(tl, A); extra = sorted((site | more) - inread); forms += extra; extra = set(extra)
        # 1) словарь «слово → чтения» из Викисловаря (для всех слов, нужен и правилам как база частей)
        base = {}
        for w, E in A.items():
            m = next((x["m"] for x in E if x["m"] and x["p"] not in ("name", "abbrev", "phrase")), None) or next((x["m"] for x in E if x["m"]), None)
            if m: base[w] = m
        if tl == "en":
            for w in [w for w in base if w.lower() in CMU]: del base[w]
            base.update(CMU)
        g2p = G2P(tl, base)
        NN = load_nn(tl); nn_cache = {}
        if NN:     # модель чтения (Г1): все слова без Викисловаря/CMUdict — одним пакетом
            need = [w for w, e in lemmas + [(f, None) for f in forms] if w and len(w) <= 40 and not re.search(r"[!?.,;:()\[\]\d]", w)
                    and not any(k in A for k in (w, w.lower(), w[:1].upper() + w[1:])) and w.lower() not in CMU]
            need = sorted(set(need)); nn_cache = dict(zip(need, NN.words(need)))
            print(tl, "модель чтения: слов без словаря", len(need))
        out = {}; src = collections.Counter(); srcL = collections.Counter(); risk = []
        lvl = {}
        for w, e in lemmas: lvl.setdefault(w, e[1])
        def readings(w):
            for k in (w, w.lower(), w[:1].upper() + w[1:]):
                if k in A: return k, A[k]
            return None, None
        recorded = recorded_keys(tl)
        # KEEP_DICT=1 — словарные транскрипции как в уже выложенной базе (words/data/ipa): новые веса модели меняют только посчитанные (~),
        # а обновление дампа Викисловаря (другое ударение, новые статьи) — отдельным шагом. Слово, у которого в выложенной базе или сейчас
        # словарная транскрипция и они разные, берётся из выложенной базы.
        prev, kept = {}, collections.Counter()
        if os.environ.get("KEEP_DICT") in ("1", "2"):      # 2 — не меняются и посчитанные: только новые слова
            pd = os.path.join(W, "data", "ipa", tl)
            for f in os.listdir(pd) if os.path.isdir(pd) else []:
                if f.startswith("p") and f.endswith(".json"): prev.update(json.load(open(os.path.join(pd, f))))
        for w, e in lemmas + [(f, None) for f in forms]:
            if not w or w in out or len(w) > 40: continue
            if re.search(r"\d", w) and tl == "de": continue
            if re.search(r"[!?.,;:()\[\]]", w): continue
            k, E = readings(w)
            vals = []
            if tl == "en" and w.lower() in CMU and not re.fullmatch(r"[A-Z]{2,}", w):
                # английский: основа — CMUdict (единый американский стандарт, отдельное слово — полная форма);
                # у омографов чтения и порядок — по Викисловарю (часть речи и перевод), но в записи CMUdict
                V = [CMU[w.lower()]] + CMU_V.get(w.lower(), [])[1:]
                order = []
                if E:
                    cand = [(x, x["m"], tuple(canon_cmp(tl, x["m"]))) for x in E if x["m"]]
                    if e is not None: cand.sort(key=lambda z: (-ru_match(z[0], e[2], e[3]), z[0]["p"] in ("name", "abbrev")))
                    for x, m, c in cand:
                        for v in V:
                            if canon_cmp(tl, v) == list(c) and v not in order:
                                if order and x["p"] in ("name", "abbrev", "symbol", "letter", "prefix", "suffix", "intj"): continue
                                order.append(v)
                if not order: order = [V[0]]
                vals = [clean(v) for v in order]; how = "cmu"
            elif E:
                cand = []
                for x in E:
                    m = x["m"]
                    if not m: continue
                    c = tuple(canon_cmp(tl, m))
                    if not c: continue
                    cand.append((x, m, c))
                if cand:
                    if e is not None and len({c for _, _, c in cand}) > 1:
                        cand.sort(key=lambda z: (-ru_match(z[0], e[2], e[3]), z[0]["p"] in ("name", "abbrev"), (z[0]["p"] == "noun") != w[:1].isupper()))
                    else:
                        cand.sort(key=lambda z: (z[0]["p"] in ("name", "abbrev"), (z[0]["p"] == "noun") != w[:1].isupper()))
                    if w in extra and any(x["p"] == "name" and "Vorname" in x["g"] for x, _, _ in cand): cand = [z for z in cand if z[0]["p"] == "name"]      # Anna — имя, а не монета
                    seen = set()
                    for x, m, c in cand:
                        if c in seen: continue
                        if seen and not real_alt(tl, w, x, m, CMU): continue
                        seen.add(c); vals.append(clean(m))
                    how = "wikt"
            if not vals and tl == "de":
                for kk in (w, w.lower(), w[:1].upper() + w[1:]):
                    if kk in B: vals = [clean(B[kk][0])]; how = "wikt_en"; break
            if not vals:
                ipa, how = g2p.word(w)
                over = NN_OVER_COMP[tl] is True or (NN_OVER_COMP[tl] == "lemmas" and e is not None)
                if NN and (not ipa or how == "rules" or (how == "comp" and over)):
                    p = nn_cache.get(w) or NN.words([w])[0]
                    if p: ipa, how = display(tl, p), "nn"
                if not ipa: src["нет"] += 1; (srcL.update(["нет " + e[1]]) if e else None); continue
                vals = ["~" + clean(ipa)]
            if w in extra and w not in prev and vals[0].startswith("~") and w not in MORE_DE and not ("ß" in w and w in site): src["доп.: нет в Викисловаре"] += 1; continue      # лишнее не выдумываем
            if w in prev:
                pv = prev[w] if isinstance(prev[w], list) else [prev[w]]
                if pv != vals and (os.environ["KEEP_DICT"] == "2" or not pv[0].startswith("~") or not vals[0].startswith("~")):
                    kept["словарная" if not pv[0].startswith("~") else "посчитанная"] += 1
                    how = ("wikt" if how in ("nn", "rules", "comp", "lex", "spell") else how) if not pv[0].startswith("~") else "nn"
                    vals = pv
            src[how] += 1
            if e is not None: srcL[how + " " + e[1]] += 1
            out[w] = vals[0] if len(vals) == 1 else vals
            # риск
            if e is not None:
                r = []
                if len(vals) > 1: r.append("омограф")
                main = vals[0].lstrip("~")
                if tl == "de" and FOREIGN_DE.search(main): r.append("чужие звуки")
                if tl == "de" and how in ("wikt", "wikt_en") and stress_odd(w, main, g2p): r.append("ударение")
                if how not in ("wikt", "wikt_en", "cmu"): r.append("модель" if how == "nn" else "правила")
                if r:
                    risk.append({"w": w, "lv": e[1], "ipa": vals, "r": r, "rec": w.lower() in recorded})
        # запись
        od = os.path.join(W, "data", "ipa", tl); os.makedirs(od, exist_ok=True)
        for f in os.listdir(od):
            if (f.startswith("p") and f.endswith(".json")) or f == "risk.json": os.remove(os.path.join(od, f))
        sh = collections.defaultdict(dict)
        for w, v in out.items(): sh[trH(w) % 256][w] = v
        for h, m in sh.items():
            json.dump(m, open(os.path.join(od, "p%02x.json" % h), "w"), ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        risk.sort(key=lambda r: (["A1", "A2", "B1", "B2", "C1", "C2"].index(r["lv"]) if r["lv"] in ["A1", "A2", "B1", "B2", "C1", "C2"] else 9, r["w"]))
        json.dump(risk, open(os.path.join(HERE, "voice", f"ipa_risk_{tl}.json"), "w"), ensure_ascii=False, indent=0)
        json.dump({"base": base, "out": out}, open(os.path.join(WD, f"{tl}_lex.json"), "w"), ensure_ascii=False)
        sz = sum(os.path.getsize(os.path.join(od, f)) for f in os.listdir(od) if f.startswith("p"))
        print(tl, "слов:", len(out), "источники:", dict(src), "размер %.1f МБ" % (sz / 1e6))
        if prev: print("  KEEP_DICT: оставлено как в выложенной базе:", dict(kept))
        for lv in ["A1", "A2", "B1", "B2", "C1", "C2"]:
            print("  ", lv, {k.split()[0]: v for k, v in srcL.items() if k.endswith(lv)})
        rc = collections.Counter(x for r in risk for x in r["r"]); rr = collections.Counter(x for r in risk if r["rec"] for x in r["r"])
        print("  риск:", dict(rc), "из них с записью голоса:", dict(rr))

OLD_DE = set("daß Kompromiß veranlaßt Verdruß Abschluß Alkoholmißbrauch mußt Fluß ißt Rußland heißst heißsten Eiweißshake ßten ßer ßig".split())      # старое написание, обрывки, промахи модели
MORE_DE = {"zurecht"}        # нет в Викисловаре с транскрипцией, а на уроках говорят

def extra_words(tl, A):
    """25.12: слова сайта, которых нет в словаре «Чтива» (read/de.json — в нём почти нет слов с ß: schließen, Spaß, außer…): «Путь» (sprint),
    примеры (exs), темы, немецкие уроки (lessons/de*) и все слова с ß из Викисловаря вместе с формами. Слова без ß берутся, только если транскрипция есть в Викисловаре."""
    import glob
    if tl != "de": return set(), set()
    S = set(); tok = re.compile(r"[A-Za-zÄÖÜäöüß]+(?:-[A-Za-zÄÖÜäöüß]+)*")
    def add(s): S.update(t for t in tok.findall(s) if len(t) > 1)
    for f in glob.glob(os.path.join(W, "data", "sprint", f"{tl}_*.json")):
        for r in json.load(open(f))["w"]: add(re.sub(r"\(.*?\)", "", r[0])); add(r[4] or "")
    for f in glob.glob(os.path.join(W, "data", "exs", tl, "*.json")):
        for E in json.load(open(f)).values(): [add(e[0]) for e in E]
    for k in json.load(open(os.path.join(W, "audio", tl, "index.json"))): add(k)
    for f in glob.glob(os.path.join(HERE, "..", "lessons", "de*", "**", "*.html"), recursive=True):
        h = open(f, encoding="utf8", errors="ignore").read(); h = re.sub(r"(?s)<(script|style)\b.*?</\1>|data:[\w/+;=,.-]+", " ", h); add(re.sub(r"<[^>]+>", " ", h))
    S = {w for w in S if "ß" in w or any(x in A for x in (w, w.lower(), w[:1].upper() + w[1:]))}
    # форма из начала предложения («Schließen») — как в Викисловаре
    S = {w if w in A or w.lower() not in A else w.lower() for w in S}
    return (S | MORE_DE) - OLD_DE, {w for w in A if "ß" in w and tok.fullmatch(w)}

def real_alt(tl, w, x, m, CMU):
    """второе чтение — настоящий омограф, а не чужой язык/шутка/вариант записи."""
    if x["p"] in ("name", "abbrev", "symbol", "character", "letter", "prefix", "suffix", "intj"): return False
    if tl == "de": return not FOREIGN_DE.search(m)
    v = CMU_V.get(w.lower())
    if not v: return False
    c = canon_cmp("en", m)
    return any(canon_cmp("en", y) == c for y in v)

CMU_V = {}

# модель чтения (Г1, tools/g2p_nn): words/data/g2p/<язык>_enc.onnx и _dec.onnx; нет файлов или NO_NN=1 — как в Г0 (правила)
# True — модель и вместо разложения на части; "lemmas" — только у слов словаря, формы (основа известна) — разложением. Выбор по замерам 03.12:
# DE — модель на разложимых словах 92,7 % против 83,8 %, на формах 92,5 % против 90,7 %; EN — на словах 64,1 % против 56,5 %, на формах 75 % против 81,5 %.
NN_OVER_COMP = {"de": True, "en": "lemmas"}
def load_nn(tl):
    if os.environ.get("NO_NN") == "1": return None
    sys.path.insert(0, os.path.join(HERE, "g2p_nn"))
    try:
        from g2p_onnx import NnG2P
        return NnG2P(tl, os.environ.get("G2P_DIR") or os.path.join(W, "data", "g2p"))
    except Exception as ex:
        print(tl, "модель чтения не загружена:", ex); return None

def clean(s):
    s = re.sub(r"^[\[/]|[\]/]$", "", s.strip())
    return s.replace("͡", "")

UNSTR = ("be", "ge", "er", "ver", "zer", "ent", "emp", "miss")
def stress_odd(w, ipa, g2p):
    """главное ударение не на первом слоге и это не объясняется безударной приставкой (be-, ge-, ver-…) — так бывает у заимствований."""
    if " " in w or "-" in w: return False
    vs = [t for t in canon("de", ipa) if is_vowel(t)]
    a = next((i for i, t in enumerate(vs) if t.startswith("ˈ")), None)
    if a is None or a == 0 or len(vs) < 2: return False
    lw = w.lower()
    if a == 1 and any(lw.startswith(p) and len(lw) > len(p) + 2 for p in UNSTR): return False
    return True

def recorded_keys(tl):
    """слова, у которых уже есть запись голоса: записи тем (index.json) и словаря (lex/<cyrb53>.mp3)."""
    from lex import cyrb53, vkey
    have = set(json.load(open(os.path.join(W, "audio", tl, "index.json"))).keys())
    lexd = os.path.join(W, "audio", tl, "lex"); files = set(os.listdir(lexd)) if os.path.isdir(lexd) else set()
    d = json.load(open(os.path.join(W, "data", "read", f"{tl}.json")))
    for e in d["L"]:
        k = vkey(e[0])
        if cyrb53(k) + ".mp3" in files: have.add(k)
    return have

if __name__ == "__main__":
    main()
