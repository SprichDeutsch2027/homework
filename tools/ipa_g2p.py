# Sprich-Stimme, Г0: общие функции транскрипций + правила чтения (слово без транскрипции → IPA).
#   canon(tl, ipa)  → список звуков в едином виде (ударение — знак перед ударной гласной: "ˈaː"), для сравнения и для будущей модели голоса
#   G2P(tl, lex)    → объект с .word(w) → (ipa для показа, способ: "lex" | "comp" | "rules" | "spell")
# Немецкий: 1) разложение на известные слова и части (составные слова, приставки, соединительные -s-/-n-/-e-, окончания)
#           2) правила чтения букв (долгота, ch/sch/sp/st, оглушение на конце, -er/-en/-el, ударение по приставкам и суффиксам).
# Английский: разложение (составные слова, -s/-ed/-ing/-er/-ly…, приставки) и чтение сокращений по буквам; правил чтения букв нет —
#           английская орфография слишком неправильная, для этого будет своя маленькая обученная модель (позже).
import re, unicodedata

COMB = "̀-ͯ"
TOK = re.compile(r"[ˈˌ]|.[" + COMB + r"ːˑʰ]*")
VOW = set("aeiouyɛɪɔʊʏœøəɐæɑɒʌɜɝɚɨʉɵɘɤɯ")

def _tok(s):
    return [t for t in TOK.findall(s) if t.strip()]

def is_vowel(t):
    b = t.lstrip("ˈˌ")
    return bool(b) and b[0] in VOW and "̯" not in b

def clean_raw(s):
    s = unicodedata.normalize("NFD", s)
    s = re.sub(r"[\[\]/{}]", "", s)
    s = s.replace("͡", "").replace("͜", "").replace("ˑ", "")
    return s.strip()

def canon(tl, s, drop_secondary=False):
    """IPA Викисловаря/наших правил → список звуков; ударение переносится на ударную гласную."""
    s = clean_raw(s)
    if tl == "en":
        s = s.replace("(ː)", "").replace("(", "").replace(")", "")   # необязательные звуки /ˈdɛfɪˈnɪʃ(ə)nz/ → со звуком
    else:
        s = s.replace("(", "").replace(")", "")
    s = re.sub(r"[.‿\-|‖↗↘↑↓,;…⁀¦₍₎ꜜ˥˦˧˨˩0-9²⁵⁴¹]", " " if tl == "de" else "", s)
    out, pend = [], ""
    for w in s.split():
        for t in _tok(w):
            if t in "ˈˌ": pend = "" if (drop_secondary and t == "ˌ") else t; continue
            t = unicodedata.normalize("NFC", t)
            t = MAP[tl](t)
            if not t: continue
            for u in t.split():
                if pend and is_vowel(u): u = pend + u; pend = ""
                out.append(u)
    return out

def _de(t):
    t = t.replace("ʰ", "").replace("̥", "").replace("̊", "")       # ɡ̊ z̥ → ɡ z
    t = t.replace("ɐ̯", "ɐ").replace("ɔɪ", "ɔɪ")
    t = {"g": "ɡ", "r": "ʁ", "ʀ": "ʁ", "ʁ̩": "ɐ", "ŋ̍": "ŋ̩", "ʔ": "", "ɫ": "l", "ɾ": "ʁ", "ɹ": "ʁ"}.get(t, t)
    return t

def _en(t):
    t = "".join(c for c in unicodedata.normalize("NFD", t) if not ("\u0300" <= c <= "\u036f") or c == "\u0329")   # все диакритики, кроме слоговости
    t = t.replace("ʰ", "").replace("̯", "").replace("ː", "").replace("̚", "").replace("̃", "")
    t = t.replace("̪", "").replace("̥", "").replace("̞", "").replace("̝", "")
    t = {"r": "ɹ", "ɾ": "t", "ɫ": "l", "ɫ̩": "l̩", "ʍ": "w", "g": "ɡ", "ɜ": "ɝ", "ʔ": "", "ä": "a", "ᵻ": "ɪ", "ᵿ": "ʊ",
         "ɹ̩": "ɚ", "ɐ": "ə", "ɒ": "ɑ", "ɵ": "o", "ɘ": "ə", "ɨ": "ɪ", "ʉ": "u", "ɘ": "ə"}.get(t, t)
    return t

MAP = {"de": _de, "en": _en}

def en_glides(seq):
    out = []
    for i, t in enumerate(seq):
        b = t.lstrip("ˈˌ"); nxt = seq[i + 1] if i + 1 < len(seq) else ""
        if out and b in ("j", "w") and is_vowel(out[-1]) and not is_vowel(nxt) and out[-1].lstrip("ˈˌ") in ("a", "e", "o", "ɔ", "ɑ"):
            out.append("ɪ" if b == "j" else "ʊ"); continue
        out.append(t)
    return out

def join_en_r(seq):
    """английский: ɝ ɹ / ə ɹ → ɝ / ɚ, чтобы /ɜɹ/ и /ɝ/ совпадали."""
    out = []
    for t in seq:
        b = t.lstrip("ˈˌ")
        if t == "ɹ" and out and out[-1].lstrip("ˈˌ") in ("ɝ", "ə", "ɚ"):
            p = out[-1]; st = p[:len(p) - len(p.lstrip("ˈˌ"))]
            if p.lstrip("ˈˌ") == "ə": out[-1] = st + ("ɝ" if st else "ɚ")
            continue
        out.append(t)
    return out

def canon_cmp(tl, s, drop_secondary=True, relaxed=True):
    """для сравнения: без побочного ударения; relaxed — равноценные варианты одинаковы
    (n̩ = ən, l̩ = əl, m̩ = əm, ŋ̍ = ən, ɐ̯ = ʁ после гласной, долгота безударных гласных не важна)."""
    c = canon(tl, s, drop_secondary)
    if tl == "de" and relaxed:
        r = []
        for t in c:
            b = t.lstrip("ˈˌ"); st = t[:len(t) - len(b)]
            if b in ("n\u0329", "l\u0329", "m\u0329", "ŋ\u0329"): r += ["ə", {"n\u0329": "n", "l\u0329": "l", "m\u0329": "m", "ŋ\u0329": "n"}[b]]; continue
            if b == "ɐ\u032f": r.append("ʁ"); continue
            if not st and is_vowel(t) and b.endswith("ː") and b not in ("ɑ̃ː",): r.append(b[:-1]); continue
            r.append(t)
        c = r
    if tl == "en":
        if relaxed:      # слоговые согласные = ə + согласная (abstraction -ʃən = -ʃn̩), как у DE
            r = []
            for t in c:
                b = t.lstrip("ˈˌ")
                if b in ("n̩", "l̩", "m̩"): r += ["ə", b[0]]
                else: r.append(t)
            c = r
        c = join_en_r(en_glides(c))
        c = ["ɚ" if t == "ɝ" else ("ˈɝ" if t == "ˈɚ" else t) for t in c]
    # односложное слово: знак ударения ничего не меняет
    groups, prev = 0, False
    for t in c:
        v = is_vowel(t)
        if v and not prev: groups += 1
        prev = v
    if groups == 1: c = [t.lstrip("ˈˌ") for t in c]
    if tl == "en":
        c = ["ɚ" if t == "ɝ" else t for t in c]
        r = []
        for t in c:      # ɛɚ = ɛɹ, ɪɚ = ɪɹ; oɹ = ɔɹ
            if t == "ɚ" and r and is_vowel(r[-1]): t = "ɹ"
            if t == "ɹ" and r and r[-1].lstrip("ˈˌ") == "o": r[-1] = r[-1][:len(r[-1]) - 1] + "ɔ"
            r.append(t)
        c = r
    return c

# ---------- показ: ударение перед слогом ----------
ONS = {"de": {"pʁ", "bʁ", "tʁ", "dʁ", "kʁ", "ɡʁ", "fʁ", "ʃʁ", "pl", "bl", "kl", "ɡl", "fl", "ʃl", "ʃm", "ʃn", "ʃv", "kv", "ts", "pf", "tsv",
              "ʃp", "ʃt", "ʃpʁ", "ʃtʁ", "ʃpl", "kn", "tsi̯", "si̯", "zi̯", "ʁi̯", "li̯", "ni̯", "ɡi̯", "ki̯", "pi̯", "di̯", "ti̯", "bi̯", "vi̯", "mi̯", "ʒi̯", "ɡn", "ps", "tʃ", "dʒ", "pfl", "pfʁ", "ʃk", "sk", "sp", "st", "skʁ", "ʃkʁ", "tsʁ", "vʁ", "dʁ"},
       "en": {"pɹ", "bɹ", "tɹ", "dɹ", "kɹ", "ɡɹ", "fɹ", "θɹ", "ʃɹ", "pl", "bl", "kl", "ɡl", "fl", "sl", "sp", "st", "sk", "sm", "sn", "sw",
              "spɹ", "stɹ", "skɹ", "spl", "skw", "kw", "tw", "dw", "pj", "bj", "kj", "fj", "mj", "hj", "tʃ", "dʒ", "θw", "ɡw"}}

def display(tl, seq):
    """список звуков (ударение на гласной) → строка IPA в стиле Викисловаря (ударение перед слогом)."""
    toks = list(seq); res = []
    i = 0; out = []
    for k, t in enumerate(toks):
        if t[0] in "ˈˌ":
            mark, v = t[0], t[1:]
            # найти начало слога: согласные перед гласной, максимум допустимое начало
            j = len(out)
            cons = []
            while j > 0 and not is_vowel(out[j - 1]) and out[j - 1] not in ("ˈ", "ˌ") and not out[j - 1].endswith("̩"):
                cons.insert(0, out[j - 1]); j -= 1
            take = 0
            for n in range(len(cons), 0, -1):
                cl = "".join(cons[-n:])
                if cons[-n] in ("ɐ̯", "ŋ") or cons[-n].endswith("\u032f") and n == len(cons) and False: continue
                if (n == 1 and cl not in ("ɐ̯", "ŋ")) or cl in ONS[tl]: take = n; break
            if j == 0: take = len(cons)
            pos = len(out) - take
            out.insert(pos, mark); out.append(v)
        else:
            out.append(t)
    return "[" + "".join(out) + "]"

# ---------- немецкие правила ----------
DE_PREF_UNSTR = ["zer", "ver", "ent", "emp", "be", "ge", "er"]
DE_SUF_STRESS = [("ieren", 2), ("ierung", 2), ("ität", 2), ("tion", 1), ("sion", 1), ("ei", 1), ("eur", 1), ("euse", 2), ("ös", 1),
                 ("ant", 1), ("anz", 1), ("ent", 1), ("enz", 1), ("ist", 1), ("istin", 2), ("ismus", 2), ("ur", 1), ("at", 1),
                 ("al", 1), ("ell", 1), ("ett", 1), ("ie", 1), ("ik", 1), ("iv", 1), ("on", 1), ("är", 1), ("ade", 2), ("age", 2),
                 ("ine", 2), ("ose", 2), ("ote", 2), ("ane", 2), ("ine", 2)]

class DeRules:
    VLONG = {"a": "aː", "e": "eː", "i": "iː", "o": "oː", "u": "uː", "ä": "ɛː", "ö": "øː", "ü": "yː", "y": "yː"}
    VSHORT = {"a": "a", "e": "ɛ", "i": "ɪ", "o": "ɔ", "u": "ʊ", "ä": "ɛ", "ö": "œ", "ü": "ʏ", "y": "ʏ"}
    VTENSE = {"a": "a", "e": "e", "i": "i", "o": "o", "u": "u", "ä": "ɛ", "ö": "ø", "ü": "y", "y": "y"}
    DEVOICE = {"b": "p", "d": "t", "ɡ": "k", "v": "f", "z": "s", "ʒ": "ʃ"}

    def graphemes(self, w):
        """слово → [(графема, тип)]; тип V (гласная), C (согласная)."""
        G = []; i = 0; n = len(w)
        while i < n:
            for g in ("tsch", "sch", "chs", "aa", "ee", "oo", "ie", "ei", "ai", "ey", "ay", "eu", "äu", "au", "ch", "ck", "tz", "pf", "ph",
                      "th", "qu", "ng", "nk", "dt", "ss", "ß"):
                if w.startswith(g, i):
                    if g == "ie" and i + 2 < n and w[i + 2] in "aeiouäöü" and False: pass
                    G.append(g); i += len(g); break
            else:
                G.append(w[i]); i += 1
        return G

    def word(self, w, pref_ok=True):
        w = w.lower()
        if pref_ok:
            for p in DE_PREF_UNSTR:
                rest = w[len(p):]
                if w.startswith(p) and len(rest) >= 3 and sum(c in "aeiouäöü" for c in rest) >= 1 and rest[0] not in "h" \
                        and not (p in ("be", "ge") and rest[0] in "iue") and not (p == "er" and rest[0] == "e"):
                    return DE_AFF_PRE[p] + self.word(rest, False)
        G = self.graphemes(w)
        isV = lambda g: g[0] in "aeiouäöüy" and g not in ("y",) or g == "y"
        # приставка без ударения
        pre = ""
        # слоги: индексы гласных графем
        vidx = [k for k, g in enumerate(G) if g[0] in "aeiouäöüy"]
        if not vidx: return [p for k, g in enumerate(G) for p in self.cons(g, k, G, w)]
        # ударение
        stress_v = None
        for suf, back in DE_SUF_STRESS:
            if w.endswith(suf) and len(w) > len(suf) + 2:
                # back: сколько гласных графем от конца до ударной (включая её)
                cnt = 0
                for k in range(len(vidx) - 1, -1, -1):
                    cnt += 1
                    if cnt == back: stress_v = vidx[k]; break
                break
        if stress_v is None:
            if pre:
                pg = len(self.graphemes(pre))
                cand = [k for k in vidx if k >= pg]
                stress_v = cand[0] if cand else vidx[0]
            else:
                stress_v = vidx[0]
        out = []
        n = len(G)
        for k, g in enumerate(G):
            nxt = G[k + 1] if k + 1 < n else ""
            nn = G[k + 2] if k + 2 < n else ""
            prv = G[k - 1] if k > 0 else ""
            st = (k == stress_v)
            if g == "t" and nxt == "i" and nn in ("on", "o") or (g == "t" and nxt == "io"):
                out += ["t", "s"]; continue
            if g[0] in "aeiouäöüy":
                ph = self.vowel(g, k, G, st, vidx, stress_v)
                if st: ph = "ˈ" + ph
                out.append(ph)
                continue
            out.extend(self.cons(g, k, G, w))
        # -er, -en, -el, -em в конце без ударения
        out = self.endings(out, G)
        out = self.final_devoice(out)
        return out

    def vowel(self, g, k, G, st, vidx, stress_v=0):
        n = len(G)
        nxt = G[k + 1] if k + 1 < n else ""
        if g in ("ei", "ai", "ey", "ay"): return "aɪ̯"
        if g in ("eu", "äu"): return "ɔɪ̯"
        if g == "au": return "aʊ̯"
        if g in ("aa", "ee", "oo"): return g[0] + "ː"
        if g == "ie":
            if k == len(G) - 1 and not st and k > 0 and G[k-1] in ("l", "n", "r") and len(vidx) > 2: return "i̯ə"
            return "iː"
        # -ion: i перед ударной o — неслоговая
        if g == "i" and k + 1 < n and G[k + 1] == "o" and k + 1 == stress_v: return "i̯"
        # одиночная гласная
        if not st and g == "e" and (k > stress_v or k == len(G) - 1): return "ə"
        if nxt == "h" and (k + 2 >= n or G[k + 2][0] not in "aeiouäöü"): return self.VLONG[g] if st else self.VTENSE[g]
        if nxt == "h": return self.VLONG[g] if st else self.VTENSE[g]
        # сколько согласных графем дальше до гласной / конца
        j = k + 1; cons = []
        while j < n and G[j][0] not in "aeiouäöüy": cons.append(G[j]); j += 1
        end = (j >= n)
        dbl = any(c in ("ck", "tz", "ss", "ng", "nk", "sch", "ch", "pf", "chs", "dt", "tsch") for c in cons[:1]) or len(cons) >= 2 or \
              any(c == "x" or c == "z" for c in cons[:1])
        if cons and cons[0] == "ß": dbl = False
        if not st:
            return self.VTENSE[g] if (not cons or not dbl) and not end else self.VSHORT[g]
        if not cons: return self.VLONG[g]
        if dbl: return self.VSHORT[g]
        if end and len(vidx) > 1: return self.VLONG[g]
        if end:   # закрытый слог одной согласной в конце: чаще краткий у служебных, долгий у знаменательных — берём долгий, если согласная b d g s
            return self.VLONG[g] if cons[0] in ("b", "d", "g", "s", "ß", "l", "r", "n", "m") and len(G) <= 4 else self.VSHORT[g]
        return self.VLONG[g]

    def cons(self, g, k, G, w):
        n = len(G)
        nxt = G[k + 1] if k + 1 < n else ""
        prv = G[k - 1] if k > 0 else ""
        V = lambda x: bool(x) and x[0] in "aeiouäöüy"
        if g == "tsch": return ["t", "ʃ"]
        if g == "sch": return ["ʃ"]
        if g == "chs": return ["k", "s"]
        if g == "ch":
            if k == 0: return ["k"] if nxt and nxt[0] in "aoulr" else (["ʃ"] if nxt in ("e",) else ["ç"])
            return ["x"] if prv in ("a", "o", "u", "au", "aa", "oo") else ["ç"]
        if g == "ck": return ["k"]
        if g == "tz": return ["t", "s"]
        if g == "z": return ["t", "s"]
        if g == "pf": return ["p", "f"]
        if g == "ph": return ["f"]
        if g == "th": return ["t"]
        if g == "qu": return ["k", "v"]
        if g == "x": return ["k", "s"]
        if g in ("ß", "ss"): return ["s"]
        if g == "ng": return ["ŋ"]
        if g == "nk": return ["ŋ", "k"]
        if g == "dt": return ["t"]
        if g == "v": return ["v"] if V(nxt) and k > 0 else ["f"]
        if g == "w": return ["v"]
        if g == "j": return ["j"]
        if g == "y": return ["j"]
        if g == "c": return ["t", "s"] if nxt and nxt[0] in "eiäy" else ["k"]
        if g == "g": return ["ɡ"]
        if g == "h":
            return ["h"] if (k == 0 or not V(prv)) and V(nxt) else ([] if V(prv) else ["h"])
        if g == "s":
            if (k == 0) and nxt in ("p", "t"): return ["ʃ"]
            if V(nxt) and (k == 0 or V(prv) or prv in ("l", "n", "r", "m")): return ["z"]
            return ["s"]
        if g == "r":
            if V(nxt): return ["ʁ"]
            # после гласной
            if V(prv):
                return ["ɐ̯"] if (k + 1 >= n or prv in ("aa", "ee", "oo", "ie") or (nxt == "" )) else ["ʁ"]
            return ["ʁ"]
        if k > 0 and g == prv: return []     # двойная согласная
        return [g]

    def endings(self, out, G):
        # безударные -er/-en/-el/-em/-ern/-ert в конце
        s = out
        def base(t): return t.lstrip("ˈˌ")
        if len(s) >= 3 and base(s[-2]) == "ə" and not s[-2].startswith("ˈ"):
            last = s[-1]
            if last in ("ʁ", "ɐ̯"): s = s[:-2] + ["ɐ"]
            elif last == "n" and s[-3] in ("t", "d", "s", "z", "f", "v", "ʃ", "ç", "x", "k", "ɡ", "p", "b", "ts"): s = s[:-2] + ["n̩"]
            elif last == "l" and not is_vowel(s[-3]): s = s[:-2] + ["l̩"]
        if len(s) >= 4 and base(s[-3]) == "ə" and s[-2] in ("ʁ", "ɐ̯") and s[-1] in ("n", "t", "s"):
            s = s[:-3] + ["ɐ", s[-1]]
        return s

    def final_devoice(self, out):
        s = list(out)
        for i in range(len(s)):
            t = s[i]
            if t in self.DEVOICE:
                nxt = s[i + 1] if i + 1 < len(s) else None
                if nxt is None or (not is_vowel(nxt) and nxt not in ("l", "ʁ", "j", "n", "m", "i̯") and not nxt.endswith("̩")):
                    s[i] = self.DEVOICE[t]
        # -ig на конце → ɪç
        if len(s) >= 2 and s[-1] == "k" and s[-2].lstrip("ˈˌ") == "ɪ": s[-1] = "ç"
        return s

DE_LINK = {"": [], "s": ["s"], "es": ["ə", "s"], "n": ["n"], "en": ["ə", "n"], "e": ["ə"], "er": ["ɐ"], "ens": ["ə", "n", "s"]}
DE_END = {"": [], "ere": ["ə", "ʁ", "ə"], "eren": ["ə", "ʁ", "ə", "n"], "erer": ["ə", "ʁ", "ɐ"], "erem": ["ə", "ʁ", "ə", "m"],
          "eres": ["ə", "ʁ", "ə", "s"], "end": ["ə", "n", "t"], "ende": ["ə", "n", "d", "ə"], "enden": ["ə", "n", "d", "ə", "n"],
          "ender": ["ə", "n", "d", "ɐ"], "endes": ["ə", "n", "d", "ə", "s"], "endem": ["ə", "n", "d", "ə", "m"], "e": ["ə"], "en": ["ə", "n"], "n": ["n"], "er": ["ɐ"], "es": ["ə", "s"], "s": ["s"], "em": ["ə", "m"], "ern": ["ɐ", "n"],
          "st": ["s", "t"], "t": ["t"], "te": ["t", "ə"], "ten": ["t", "ə", "n"], "et": ["ə", "t"], "est": ["ə", "s", "t"], "ste": ["s", "t", "ə"],
          "sten": ["s", "t", "ə", "n"], "ste": ["s", "t", "ə"], "stes": ["s", "t", "ə", "s"], "ster": ["s", "t", "ɐ"], "stem": ["s", "t", "ə", "m"]}
DE_AFF_PRE = {"be": ["b", "ə"], "ge": ["ɡ", "ə"], "ver": ["f", "ɛ", "ɐ̯"], "zer": ["t", "s", "ɛ", "ɐ̯"], "ent": ["ɛ", "n", "t"], "emp": ["ɛ", "m", "p"],
              "er": ["ɛ", "ɐ̯"], "un": ["ˈʊ", "n"], "ur": ["ˈuː", "ɐ̯"], "miss": ["m", "ɪ", "s"]}
DE_SUFFIX = {"ung": ["ʊ", "ŋ"], "ungen": ["ʊ", "ŋ", "ə", "n"], "heit": ["h", "aɪ̯", "t"], "keit": ["k", "aɪ̯", "t"], "heiten": ["h", "aɪ̯", "t", "n̩"],
             "keiten": ["k", "aɪ̯", "t", "n̩"], "lich": ["l", "ɪ", "ç"], "isch": ["ɪ", "ʃ"], "bar": ["b", "aː", "ɐ̯"], "schaft": ["ʃ", "a", "f", "t"],
             "schaften": ["ʃ", "a", "f", "t", "n̩"], "chen": ["ç", "ə", "n"], "lein": ["l", "aɪ̯", "n"], "ig": ["ɪ", "ç"], "in": ["ɪ", "n"],
             "innen": ["ɪ", "n", "ə", "n"], "nis": ["n", "ɪ", "s"], "nisse": ["n", "ɪ", "s", "ə"], "los": ["l", "oː", "s"], "sam": ["z", "aː", "m"],
             "haft": ["h", "a", "f", "t"], "er": ["ɐ"], "erin": ["ə", "ʁ", "ɪ", "n"], "ling": ["l", "ɪ", "ŋ"], "tum": ["t", "uː", "m"]}
DE_SHORT_OK = {"an", "ab", "um", "zu", "ein", "aus", "auf", "mit", "bei", "vor", "nach", "weg", "hin", "her", "los", "rad", "tor", "ohr", "ei",
               "see", "tee", "eis", "uhr", "zug", "bus", "bau", "tag", "weg", "amt", "ort", "art", "bad", "rat", "tat", "ruf", "mut", "not", "hof",
               "raum", "satz", "zeit", "haus", "land", "fall"}

def _strip_stress(seq, keep_primary):
    out = []
    for t in seq:
        if t.startswith("ˈ"):
            out.append(t if keep_primary else "ˌ" + t[1:])
        else: out.append(t)
    return out

class G2P:
    _LOW = {}
    def __init__(self, tl, lex, exclude=None):
        """lex: слово → IPA (строка для показа). exclude(слово) → True, если это слово нельзя брать частью (для замера)."""
        self.tl = tl; self.lex = lex; self.ex = exclude or (lambda w: False)
        key = (tl, id(lex), len(lex))
        if key not in G2P._LOW:
            low = {}
            for w, ipa in lex.items():
                low.setdefault(w.lower(), []).append((w, ipa))
            G2P._LOW[key] = low
        self.low = G2P._LOW[key]
        self.rules = DeRules() if tl == "de" else None
        self.cache = {}

    def known(self, w, noun=None):
        L = self.low.get(w)
        if not L: return None
        c = [x for x in L if not self.ex(x[0])]
        if not c: return None
        if noun is not None and len(c) > 1:
            c.sort(key=lambda x: (x[0][0].isupper() != noun))
        return canon(self.tl, c[0][1])

    def word(self, w):
        k = self.known(w.lower())
        if k: return display(self.tl, k), "lex"
        if re.fullmatch(r"[A-ZÄÖÜ]{2,6}", w) or (self.tl == "en" and re.fullmatch(r"[A-Z][A-Z0-9]{1,5}", w)):
            return display(self.tl, self.spell(w)), "spell"
        r = self.decomp(w)
        if r: return display(self.tl, r), "comp"
        if self.tl == "de":
            return display(self.tl, self.rules.word(w)), "rules"
        return None, "none"

    def spell(self, w):
        L = LETTERS[self.tl]; out = []
        for i, ch in enumerate(w.lower()):
            ph = L.get(ch)
            if not ph: continue
            seq = canon(self.tl, ph)
            if i < len(w) - 1: seq = _strip_stress(seq, False)
            out += seq
        return out

    # --- разложение ---
    def decomp(self, w):
        lw = w.lower(); noun = w[:1].isupper()
        if lw in self.cache: return self.cache[lw]
        best = self._dp(lw, noun)
        self.cache[lw] = best
        return best

    def _dp(self, s, noun):
        tl = self.tl; n = len(s)
        # best[i] = (стоимость, части) для s[:i]
        INF = (99, None)
        best = [INF] * (n + 1); best[0] = (0, [])
        for i in range(n):
            if best[i][1] is None: continue
            cost0, parts = best[i]
            # приставки (только в начале)
            if tl == "de" and i == 0:
                for p, ph in DE_AFF_PRE.items():
                    if s.startswith(p): self._put(best, len(p), cost0 + 0.6, parts + [("pre", p, ph)])
            if tl == "en" and i == 0:
                for p, ph in EN_PRE.items():
                    if s.startswith(p): self._put(best, len(p), cost0 + 0.6, parts + [("pre", p, canon("en", ph))])
            if tl == "en" and any(p[0] == "w" for p in parts) and not EN_COMPOUNDS: continue
            if tl == "en" and sum(1 for p in parts if p[0] == "w") >= 2: continue
            for j in range(min(n, i + 24), i + 1, -1):
                seg = s[i:j]
                if tl == "en":
                    self._en_morph(best, s, i, j, cost0, parts)
                if len(seg) < 3 and not (tl == "de" and seg in DE_SHORT_OK) and not (tl == "en" and seg in EN_SHORT_OK): continue
                if tl == "en" and len(seg) < 4 and seg not in EN_SHORT_OK: continue
                if tl == "en" and i > 0 and parts and parts[-1][0] == "w" and len(s) - j > 0 and False: continue
                if i == 0 and j == n: continue           # само слово — не разложение
                k = self.known(seg, noun if i == 0 else None)
                if not k: continue
                c = cost0 + 1 + (0.3 if len(seg) <= 3 else 0)
                self._put(best, j, c, parts + [("w", seg, k)])
                # соединительный элемент / окончание после известного слова
                links = DE_LINK if tl == "de" else {"": []}
                for lk, lph in links.items():
                    if lk and s.startswith(lk, j) and j + len(lk) < n:
                        self._put(best, j + len(lk), c + 0.4, parts + [("w", seg, k), ("link", lk, lph)])
                ends = DE_END if tl == "de" else EN_END
                for e, eph in ends.items():
                    if e and s.endswith(e) and j + len(e) == n:
                        self._put(best, n, c + 0.5, parts + [("w", seg, k), ("end", e, eph)])
                if tl == "de":
                    for sf, sph in DE_SUFFIX.items():
                        if s.startswith(sf, j):
                            jj = j + len(sf)
                            self._put(best, jj, c + 0.5, parts + [("w", seg, k), ("suf", sf, sph)])
                            for e, eph in DE_END.items():
                                if e and s.endswith(e) and jj + len(e) == n:
                                    self._put(best, n, c + 0.9, parts + [("w", seg, k), ("suf", sf, sph), ("end", e, eph)])
                else:
                    for sf, sph in EN_SUF.items():
                        if s.startswith(sf, j):
                            jj = j + len(sf)
                            self._put(best, jj, c + 0.5, parts + [("w", seg, k), ("suf", sf, canon("en", sph))])
        if best[n][1] is None: return None
        return self.join(best[n][1])

    def _en_morph(self, best, s, i, j, cost0, parts):
        """happier = happy + ier, making = make + ing, stopped = stop + p + ed."""
        n = len(s); seg = s[i:j]
        if j >= n or len(seg) < 2: return
        rest = s[j:]
        for e, eph in EN_I_END.items():
            if rest == e and seg + "y" != s:
                k = self.known(seg + "y")
                if k: self._put(best, n, cost0 + 1.4, parts + [("w", seg + "y", k), ("end", e, eph)])
        for e, eph in EN_E_END.items():
            if rest == e and seg + "e" != s:
                k = self.known(seg + "e")
                if k: self._put(best, n, cost0 + 1.4, parts + [("w", seg + "e", k), ("end", e, eph)])
            if rest == seg[-1] + e and len(seg) >= 3 and seg[-1] in "bdgklmnprtvz":   # stop + p + ed
                k = self.known(seg)
                if k: self._put(best, n, cost0 + 1.4, parts + [("w", seg, k), ("end", e, eph)])

    @staticmethod
    def _put(best, j, c, parts):
        if c < best[j][0]: best[j] = (c, parts)

    def join(self, parts):
        tl = self.tl; out = []; first_w = True; spelled = []
        for kind, txt, ph in parts:
            ph = list(ph)
            if kind == "w":
                if not any(t[0] in "ˈˌ" for t in ph):          # односложные слова Викисловарь пишет без знака ударения
                    for q, t in enumerate(ph):
                        if is_vowel(t): ph[q] = "ˈ" + t; break
                if not first_w: ph = _strip_stress(ph, False)
                first_w = False
                out_start = len(out)
                if out and tl == "de": out = self._revoice(out, spelled, ph)
                out += ph
            elif kind == "pre":
                out += ph
            else:   # link / end / suf
                ph = self._fit_end(out, spelled, txt, ph)
                out += ph
            spelled.append(txt)
        # если ударения нет (только приставки) — первое ударение-ˌ делаем главным
        if not any(t.startswith("ˈ") for t in out):
            for i, t in enumerate(out):
                if t.startswith("ˌ"): out[i] = "ˈ" + t[1:]; break
        # приставка un-/ur- забирает главное ударение
        if parts and parts[0][0] == "pre" and parts[0][1] in ("un", "ur") and tl == "de":
            seen = False
            for i, t in enumerate(out):
                if t.startswith("ˈ"):
                    if seen: out[i] = "ˌ" + t[1:]
                    seen = True
        return out

    def _revoice(self, out, spelled, nxt):
        """Hund + e → [hʊndə]: оглушённая на конце основы снова звонкая перед гласной."""
        if not nxt or not is_vowel(nxt[0]) or not spelled: return out
        last = spelled[-1][-1:]; t = out[-1]
        pairs = {("d", "t"): "d", ("b", "p"): "b", ("g", "k"): "ɡ", ("s", "s"): "z", ("v", "f"): "v"}
        if (last, t) in pairs and not spelled[-1].endswith(("ss", "ts")): out = out[:-1] + [pairs[(last, t)]]
        elif last == "g" and t == "ç" and spelled[-1].endswith("ig"): out = out[:-1] + ["ɡ"]
        return out

    def _fit_end(self, out, spelled, txt, ph):
        tl = self.tl
        if tl == "de":
            if ph and is_vowel(ph[0]) and out:
                out[:] = self._revoice(out, spelled, ph)
                last = out[-1].lstrip("ˈˌ")
                if last == "ɐ" and spelled and spelled[-1].endswith("er"): out[-1:] = ["ə", "ʁ"]
                elif last == "ɐ̯": out[-1] = "ʁ"
            # основа на -e + окончание -n/-en: Bote + n
            if out and out[-1].lstrip("ˈˌ") == "ə" and ph and ph[0].lstrip("ˈˌ") == "ə": ph = ph[1:]
            if ph == ["ə", "n"] and out and out[-1] in ("t", "d", "s", "z", "f", "v", "ʃ", "ç", "x", "k", "ɡ", "p", "b"): ph = ["n̩"]
            if ph == ["ɐ"] and out and out[-1].lstrip("ˈˌ") == "ə": out.pop()
            return ph
        # английский: -s, -ed — по последнему звуку
        last = out[-1].lstrip("ˈˌ") if out else ""
        if txt in ("s", "es"):
            if last in ("s", "z", "ʃ", "ʒ") or (len(out) > 1 and out[-2:] in (["t", "ʃ"], ["d", "ʒ"])): return ["ɪ", "z"]
            return ["s"] if last in ("p", "t", "k", "f", "θ") else ["z"]
        if txt in ("ed", "d"):
            if last in ("t", "d"): return ["ɪ", "d"]
            return ["t"] if last in ("p", "k", "f", "θ", "s", "ʃ") or out[-2:] == ["t", "ʃ"] else ["d"]
        return ph

LETTERS = {
    "de": dict(zip("abcdefghijklmnopqrstuvwxyzäöü", ["ˈaː", "ˈbeː", "ˈtseː", "ˈdeː", "ˈeː", "ˈɛf", "ˈɡeː", "ˈhaː", "ˈiː", "ˈjɔt", "ˈkaː",
               "ˈɛl", "ˈɛm", "ˈɛn", "ˈoː", "ˈpeː", "ˈkuː", "ˈɛɐ̯", "ˈɛs", "ˈteː", "ˈuː", "ˈfaʊ̯", "ˈveː", "ˈɪks", "ˈʏpsilɔn", "ˈtsɛt",
               "ˈɛː", "ˈøː", "ˈyː"])),
    "en": dict(zip("abcdefghijklmnopqrstuvwxyz0123456789", ["ˈeɪ", "ˈbi", "ˈsi", "ˈdi", "ˈi", "ˈɛf", "ˈdʒi", "ˈeɪtʃ", "ˈaɪ", "ˈdʒeɪ", "ˈkeɪ",
               "ˈɛl", "ˈɛm", "ˈɛn", "ˈoʊ", "ˈpi", "ˈkju", "ˈɑɹ", "ˈɛs", "ˈti", "ˈju", "ˈvi", "ˈdʌbəlju", "ˈɛks", "ˈwaɪ", "ˈzi",
               "ˈzɪɹoʊ", "ˈwʌn", "ˈtu", "ˈθɹi", "ˈfɔɹ", "ˈfaɪv", "ˈsɪks", "ˈsɛvən", "ˈeɪt", "ˈnaɪn"]))}
EN_PRE = {"un": "ˌʌn", "re": "ˌɹi", "pre": "ˌpɹi", "non": "ˌnɑn", "over": "ˌoʊvɚ", "under": "ˌʌndɚ", "mis": "ˌmɪs", "dis": "ˌdɪs",
          "sub": "ˌsʌb", "super": "ˌsupɚ", "inter": "ˌɪntɚ", "out": "ˌaʊt", "anti": "ˌænti", "self": "ˌsɛlf", "multi": "ˌmʌlti", "co": "ˌkoʊ"}
EN_END = {"s": ["z"], "es": ["ɪ", "z"], "ed": ["d"], "d": ["d"], "ing": ["ɪ", "ŋ"], "ings": ["ɪ", "ŋ", "z"], "er": ["ɚ"], "ers": ["ɚ", "z"],
          "est": ["ɪ", "s", "t"], "ly": ["l", "i"], "ally": ["l", "i"], "y": ["i"], "ness": ["n", "ə", "s"]}
EN_I_END = {"ies": ["z"], "ied": ["d"], "ier": ["ɚ"], "iest": ["ɪ", "s", "t"], "ily": ["ə", "l", "i"], "iness": ["n", "ə", "s"]}   # happy → happier
EN_E_END = {"ing": ["ɪ", "ŋ"], "ed": ["d"], "er": ["ɚ"], "est": ["ɪ", "s", "t"], "ers": ["ɚ", "z"], "ings": ["ɪ", "ŋ", "z"]}
EN_SUF = {"ness": "nəs", "less": "ləs", "ful": "fəl", "ment": "mənt", "ship": "ʃɪp", "hood": "hʊd", "able": "əbəl", "ism": "ɪzəm",
          "ist": "ɪst", "er": "ɚ", "ing": "ɪŋ", "ly": "li", "ward": "wɚd", "wise": "waɪz", "like": "laɪk", "dom": "dəm"}
EN_COMPOUNDS = False      # составные английские слова: на скрытых словах верно лишь ~45 % — выключено до обученной модели
EN_SHORT_OK = {"up", "in", "on", "an", "at", "go", "do", "be", "by", "to", "ox", "pi", "ax", "us", "it"}
