#!/usr/bin/env python3
"""Банк примеров для слов (23.12.2026, преподаватель: «больше разнообразных примеров… есть некорректные переводы»).
   python3 tools/ex_build.py            → words/data/exs/<de|en>/x00…x7f.json   {лемма: [[предложение, начало формы, длина, uk, ru, вид]…≤8]}
Источники по порядку доверия: tools/ex/<язык>_*.txt — написано для слова (вид "a"); авторские тексты сайта: words/src, эталоны tools/sx с вариантами, слова уроков (вид "s");
Tatoeba из words/data/wk — только если перевод сошёлся со словарём tr2 почти по всем словам (вид "t"). Украинский в words/data_lx не берём: он машинный.
Правка примера: добавить строку в tools/ex/*.txt или номер предложения в tools/ex/bad.txt (точный текст — исключить), собрать заново."""
import collections, glob, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from decent import touchy; from ex_multi import parse; from path_build import ausdruck
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CYR = re.compile("[а-яёіїєґ]", re.I); TOK = re.compile(r"[A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+(?:['’-][A-Za-zÄÖÜäöüßÀ-ÖØ-öø-ÿ]+)*"); ART = re.compile(r"^(der|die|das|to|the|an?)\s+", re.I)
def fnv(s):
    h = 0x811c9dc5
    for c in s: h = ((h ^ ord(c)) * 0x01000193) & 0xffffffff
    return h
def ln(s): return "uk" if re.search("[іїєґ]", s, re.I) else "ru" if re.search("[ыэъё]", s, re.I) else "?"
BAD = {l.strip() for l in open("tools/ex/bad.txt", encoding="utf8")} if os.path.exists("tools/ex/bad.txt") else set()
B = {}
def fix(s):                 # латинская i внутри украинского слова; «зміг(ла)» → «зміг»
    s = re.sub(r"(?<=[а-яіїєґА-ЯІЇЄҐ])i|i(?=[а-яіїєґ])", "і", s); return re.sub(r"(?<=[а-яіїєґё])\([а-яіїєґё]{1,4}\)", "", s)
def put(de, uk, ru, kind="s"):
    uk, ru = fix(uk or ""), fix(ru or ""); de = re.sub(r"^\*\s*\w*:?\s*", "", de or "")
    if re.match(r'^[„“"].*[“”"]$', de) and len(re.findall(r'[„“”"]', de)) == 2: de = de[1:-1]; uk, ru = (re.sub(r"^«(.*)»$", r"\1", x.strip()) for x in (uk, ru))      # реплика целиком в кавычках
    de = re.sub(r"\[([^\]=]+)(=[^\]]*)?\]", r"\1", re.sub(r"<[^>]+>", "", de or "")).strip(); uk = re.sub(r"<[^>]+>", "", uk or "").strip(); ru = re.sub(r"<[^>]+>", "", ru or "").strip()
    if de in BAD or CYR.search(de) or re.search(r"[|_/={}?*]\s*\w+:|^[?*]|[|_/={}]|\.\.\.|…", de) or not re.search(r"[.!?][\"“»”]?$", de) or not 3 <= len(de.split()) <= 14 or len(de) > 110: return
    uk, ru = ("" if CYR.search(x) is None or re.search("[|=_{}]", x) else x for x in (uk, ru))
    if ln(uk) == "ru": uk = ""
    if ln(ru) == "uk": ru = ""
    if not uk and not ru: return
    o = B.setdefault(de, {"uk": "", "ru": "", "k": kind}); o["uk"] = o["uk"] or uk; o["ru"] = o["ru"] or ru
# 0) второй перевод, написанный вручную
for f in sorted(glob.glob("tools/ex/tr_*.txt")):
    for l in open(f, encoding="utf8"):
        if l[0] != "#" and l.strip(): put(*[x.strip() for x in l.split(" | ")])
# 1) тексты сайта «de | uk | ru» и «de || укр || рус»
for f in glob.glob("words/src/**/*.txt", recursive=True) + glob.glob("words/src_en/**/*.txt", recursive=True) + glob.glob("words/src/story/**/*", recursive=True):
    if not os.path.isfile(f): continue
    for l in open(f, encoding="utf8", errors="ignore"):
        p = [x.strip() for x in l.split(" || " if " || " in l else " | ")]
        for i in range(len(p) - 2):
            a, b, c = p[i:i + 3]; a = re.sub(r"^(?:HOST:\s*\w+|[A-Z]+:|[EW]\s+\w+$|>|[-•]|\w+:)\s*", "", a).strip()
            if a and not CYR.search(a) and CYR.search(b) and CYR.search(c): put(a, *((b, c) if ln(b) != "ru" and ln(c) != "uk" else (c, b)))
# 2) эталоны и варианты
for tl in ("de", "en"):
    for x in json.load(open(f"tools/sx/sx_{tl}.json")):
        if x.get("skip") or not x.get("s"): continue
        t = x.get("tr") or {}; put(x["s"], t.get("uk"), t.get("ru"))
        for v in x.get("var") or []: put(v["s"], v.get("uk"), v.get("ru"))
# 3) слова уроков (перевод — на языке ученика) и темы уроков (русский)
for f in glob.glob("lessons/*/meta.json"):
    m = json.load(open(f))
    for x in (m.get("words") or []) + (m.get("words2") or []):
        if x.get("ex") and x.get("ext"): put(x["ex"], x["ext"] if m.get("lang") == "uk" else "", x["ext"] if m.get("lang") == "ru" else "")
# 3а) 27.12: предложения уроков с переводом — «Читай далі» и tools/ex/lsn_tr.txt (tools/lsn_ex.py)
for f in glob.glob("lessons/*/read.json"):
    try: lg = json.load(open(f.replace("read.json", "meta.json"))).get("lang") or "uk"
    except Exception: continue
    for p in json.load(open(f))["p"]:
        for x in p["s"]: put(x[0], x[1] if lg == "uk" else "", x[1] if lg == "ru" else "")
for l in open("tools/ex/lsn_tr.txt", encoding="utf8") if os.path.exists("tools/ex/lsn_tr.txt") else []:
    if l[0] != "#" and l.strip() and " | - | " not in l: put(*[x.strip() for x in l.split(" | ")])
def rec(o):
    if isinstance(o, dict):
        e = o.get("ex")
        if isinstance(e, dict) and (e.get("de") or e.get("en")): put(e.get("de") or e.get("en"), "", e.get("ru"))
        for v in o.values(): rec(v)
    elif isinstance(o, list):
        for v in o: rec(v)
for f in glob.glob("words/data_lx*/topics/*.json"): rec(json.load(open(f)))
# «украинское» и «русское» поле иногда перепутаны (урок на другом языке): язык строки без ї/ы решаем по словам, которые встречаются только в одном из языков
VU, VR = collections.Counter(), collections.Counter(); wd = lambda s: re.findall("[а-яіїєґё']{2,}", s.lower().replace("’", "'"))
for o in B.values():
    if ln(o["uk"]) == "uk": VU.update(wd(o["uk"]))
    if ln(o["ru"]) == "ru": VR.update(wd(o["ru"]))
def vote(s): return sum((VU[w] > 0) - (VR[w] > 0) for w in wd(s)) + 3 * bool(re.search("[іїєґ]", s, re.I)) - 3 * bool(re.search("[ыэъё]", s, re.I))
sw = 0
for o in B.values():
    if o["ru"] and vote(o["ru"]) > 0: sw += 1; o["uk"], o["ru"] = o["uk"] or o["ru"], ""
    if o["uk"] and vote(o["uk"]) < 0: sw += 1; o["ru"], o["uk"] = o["ru"] or o["uk"], ""
print("язык перевода исправлен:", sw)
print("авторских предложений:", len(B), "с двумя переводами:", sum(1 for v in B.values() if v["uk"] and v["ru"]))

EN = set("the is are was were i you he she it we they my your his her this that do does did can will would have has a an of to in on at and with for not don't it's i'm there what how".split()); DE = set("der die das ein eine ist sind ich du er sie es wir ihr und nicht mit den dem im am zu auf für hat haben kann muss mein meine wie was wo".split())
KN = {t: set().union(*[json.load(open(f)).keys() for f in glob.glob(f"words/data/tr2/{t}/f*.json")]) for t in ("de", "en")}
LG = {re.sub(r"</?u>", "", w["ex"]["de"]): l for l, d in (("de", "data"), ("en", "data_en")) for f in glob.glob(f"words/{d}/topics/T*.json") for w in json.load(open(f))["words"] if (w.get("ex") or {}).get("de")}
def lang(s):
    if s in LG: return LG[s]
    t = [x.lower() for x in TOK.findall(s)]
    if sum(x in EN for x in t) > sum(x in DE for x in t) + 1: return "en"
    d = sum(x in KN["de"] for x in t) - sum(x in KN["en"] for x in t)
    if abs(d) > 1 and not re.search("[äöüß]", s): return "de" if d > 0 else "en"
    return "de" if re.search("[äöüß]", s) else "en" if sum(x in EN for x in t) > sum(x in DE for x in t) else "de"
stem = lambda s: {x[:4] for x in re.findall("[а-яіїєґ]{3,}", (s or "").lower().replace("ё", "е"))}
for tl in ("de", "en"):
    F, L = {}, {}
    for f in glob.glob(f"words/data/tr2/{tl}/f*.json"): F.update(json.load(open(f)))
    for f in glob.glob(f"words/data/tr2/{tl}/l*.json"): L.update(json.load(open(f)))
    def lem(w, start):
        v = F.get(w.lower().replace("’", "'")); v = [] if v is None else [x for x in v if x >= 0] if isinstance(v, list) else [v]; v = [L[str(x)] for x in v if str(x) in L]
        return v if tl == "en" or start else [e for e in v if e[0][:1].isupper() == w[:1].isupper()]
    IX = collections.defaultdict(list)          # лемма → [предложение, начало, длина, uk, ru, вид]
    def index(s, uk, ru, kind, only=None):
        M = list(TOK.finditer(s)); n = collections.Counter(m.group().lower() for m in M)
        for j, m in enumerate(M):
            if n[m.group().lower()] > 1: continue
            st = j == 0 or bool(re.search(r"[.!?:„“\"»«–]\s*$", s[:m.start()]))
            for l in {e[0].lower() for e in lem(m.group(), st)}:
                if only is None or l == only: IX[l].append([s, m.start(), len(m.group()), uk, ru, kind])
    for s, o in B.items():
        if lang(s) == tl: index(s, o["uk"], o["ru"], "s")
    own = 0; OWN = collections.defaultdict(list)
    for lv, X in ausdruck(tl).items():                  # выражения уровней (24.12.2026)
        for w, _, _, t, a, n, uk, ru in X: own += 1; OWN[ART.sub("", w).lower()].append([t, a, n, uk, ru, "a"]); index(t, uk, ru, "s")
    for f in sorted(glob.glob(f"tools/ex/{tl}_*.txt")):
        for l in open(f, encoding="utf8"):
            if l.startswith("#") or not l.strip(): continue
            if re.search(r"_5\w*\.txt$", f):              # несколько слов в строке — разбор в ex_multi.py
                R = parse(l)[0]; done = set()
                for w, t, a, n, uk, ru, _ in R:
                    own += 1; OWN[ART.sub("", w).lower()].append([t, a, n, uk, ru, "a"])
                    if t not in done: done.add(t); index(t, uk, ru, "s")
                continue
            w, s, uk, ru = [x.strip() for x in l.split(" | ")]; a = s.index("["); z = s.index("]"); t = s.replace("[", "").replace("]", ""); own += 1
            OWN[ART.sub("", w).lower()].append([t, a, z - a - 1, uk, ru, "a"]); 
            if w.lower().startswith("sich ") and " " not in w[5:]: pass
            index(t, uk, ru, "s")
    # Tatoeba: перевод сошёлся со словарём не меньше чем по 70 % знаменательных слов (и само слово — обязательно)
    def agree(s, t):
        T = stem(t); hit = tot = 0
        for j, m in enumerate(TOK.finditer(s)):
            es = [e for e in lem(m.group(), j == 0) if (e[3] if len(e) > 3 else 0) is not None]; g = set().union(*[stem(e[1]) | stem(e[2]) for e in es]) if es else set()
            if len(m.group()) < 4 or not g: continue
            tot += 1; hit += bool(g & T)
        return hit / tot if tot else 0
    tat = 0
    for f in glob.glob(f"words/data/wk/{tl}/*.json"):
        for k, v in json.load(open(f)).items():
            for s, ru, uk in v.get("e") or []:
                if s in B or s in BAD or not 3 <= len(s.split()) <= 11 or not re.search(r"[.!?]$", s) or touchy(s, ru, uk): continue
                uk, ru = fix(uk), fix(ru); uk = uk if uk and ln(uk) != "ru" and agree(s, uk) >= .7 else ""; ru = ru if ru and ln(ru) != "uk" and agree(s, ru) >= .7 else ""
                if uk or ru: tat += 1; index(s, uk, ru, "t", k)
    # отбор: оба перевода, средняя длина, разные начала, вопросы / прошедшее / реплики, не один и тот же герой
    out = {}
    for k in set(IX) | set(OWN):
        C, seen = [], set()
        for e in OWN.get(k, []) + IX.get(k, []):
            n = re.sub(r"\W", "", e[0].lower())
            if n not in seen: seen.add(n); C.append(e)
        P, used = [], collections.Counter()
        def score(e):
            s = e[0]; w = s.split(); x = {"a": 6, "s": 3, "t": 0}[e[5]] + (2 if e[3] and e[4] else 0) - abs(len(w) - 7) * .25 - (2 if re.search(r"\b(Tom|Mary|Maria|Marie)\b", s) else 0)
            x -= 2.2 * used[w[0].lower()] + 1.1 * used[s[-1] if s[-1] in "?!" else "."] + 1.6 * used[s[e[1]:e[1] + e[2]].lower()]
            return x - max([len(set(w) & set(y[0].split())) / len(w) for y in P] or [0]) * 5
        while C and len(P) < 8:
            C.sort(key=score, reverse=True); e = C.pop(0)
            if e[5] == "t" and len(P) >= 5: continue
            P.append(e); s = e[0]; used[s.split()[0].lower()] += 1; used[s[-1] if s[-1] in "?!" else "."] += 1; used[s[e[1]:e[1] + e[2]].lower()] += 1
        out[k] = P
    d = f"words/data/exs/{tl}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); S = collections.defaultdict(dict)
    for k in sorted(out): S[fnv(k) % 128][k] = out[k]
    for i in range(128): json.dump(S.get(i, {}), open(f"{d}/x{i:02x}.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    print(tl, "слов", len(out), "написано для слов", own, "Tatoeba прошло", tat, "КБ", sum(os.path.getsize(p) for p in glob.glob(d + "/*")) // 1024)
    for lv in ("0", "A1", "A2", "B1"):
        c = collections.Counter(min(8, len(out.get(ART.sub("", r[0]).strip().lower(), []))) for r in json.load(open(f"words/data/sprint/{tl}_{lv}.json"))["w"] if " " not in ART.sub("", r[0]).strip()); n = sum(c.values()); print("  ", lv, "слов", n, "· ≥1:", sum(v for k, v in c.items() if k), "· ≥3:", sum(v for k, v in c.items() if k > 2), "· ≥5:", sum(v for k, v in c.items() if k > 4))
# Строка слова пути A1–B1 (её показывают карточки Спринта и станции уровней): EN — пример был из Tatoeba с непроверенным переводом → лучший пример банка с двумя переводами;
# DE — у слова не было примера в теме → пример банка. Слова готовых тем курса со своим примером не трогаем. Предложение, написанное для выражения («get along»), одиночному слову («along») — в последнюю очередь.
def bank(tl): d = {}; [d.update(json.load(open(f, encoding="utf8"))) for f in glob.glob(f"words/data/exs/{tl}/x*.json")]; return d
CT = {re.sub(r"^(to|the|an?)\s+", "", w["w"].lower()) for f in glob.glob("words/data_en/topics/T*.json") for w in json.load(open(f))["words"] if (w.get("ex") or {}).get("de")}; poor = []
OVH = {x[1] for l in open("tools/ex/de_5h.txt", encoding="utf8") if " | " in l for x in parse(l)[0]}      # 24.12: только тому слову, для которого написано
OV = {x[1] for f in ("tools/ex/de_5e.txt", "tools/ex/en_5c.txt") for l in open(f, encoding="utf8") if " | " in l for x in parse(l)[0]}
CE = {re.sub(r"</?u>", "", (w.get("ex") or {}).get("de", "")) for f in glob.glob("words/data/topics/T*.json") for w in json.load(open(f))["words"] if (w.get("ex") or {}).get("uk") and (w.get("ex") or {}).get("ru")}
for tl in ("de", "en"):
    out, ch, AX = bank(tl), 0, {x[3] for X in ausdruck(tl).values() for x in X}
    for lv in ("0", "A1", "A2", "B1"):
        p = f"words/data/sprint/{tl}_{lv}.json"; d = json.load(open(p, encoding="utf8"))
        for r in d["w"]:
            k = ART.sub("", r[0]).strip().lower()
            ov = [e for e in out.get(k, []) if e[0] in OV or e[0] in OVH and e[5] == "a"]            # написано взамен неудачного примера
            if ov and len(r) < 8: ch += r[4] != ov[0][0]; r[4:7] = [ov[0][0], ov[0][3], ov[0][4]]; continue
            if len(r) > 7 or tl == "de" and r[4] in CE or lv == "0" and tl == "en" and r[4] and r[5] and r[6] and not any(e[5] == "a" for e in out.get(k, [])) or tl == "en" and lv != "0" and k in CT: continue
            g = [e for e in out.get(k, []) if e[3] and e[4]] or out.get(k, []); g = sorted(g, key=lambda e: ({"a": 0, "s": 1, "t": 2}[e[5]], e[0] in AX))
            if g and " " not in k and g[0][0] in AX: g.sort(key=lambda e: e[0] in AX); poor += [k] if g[0][0] in AX else []
            if g: ch += r[4] != g[0][0]; r[4:7] = [g[0][0], g[0][3], g[0][4]]
        json.dump(d, open(p, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    up = lambda s: {x[:4] for x in re.findall("[а-яіїєґё]{3,}", s.lower().replace("ё", "е"))}; n2 = {}
    for lv in ("B2", "C1"):                       # 24.12: верхним уровням — только туда, где примера нет, и только в том же значении
        p = f"words/data/sprint/{tl}_{lv}.json"; d = json.load(open(p, encoding="utf8"))
        for r in d["w"]:
            a, b = up(r[1] + " " + r[2]), up(r[5] + " " + r[6])
            if tl == "en" and r[4] and r[4] not in OV and len(r) < 8 and " " not in ART.sub("", r[0]) and (not a & b or r[4] in BAD or re.search("нахер|ублюд|сука |дерьм|жоп", r[6].lower())): r[4:7] = ["", "", ""]; n2["снято " + lv] = n2.get("снято " + lv, 0) + 1      # пример из Tatoeba в другом значении или без перевода
            if r[4] and r[5] and r[6]: continue
            g = [e for e in out.get(ART.sub("", r[0]).strip().lower(), []) if e[3] and e[4] and (e[5] == "a" or up(r[1] + " " + r[2]) & up(e[3] + " " + e[4]))]
            if g: g.sort(key=lambda e: {"a": 0, "s": 1, "t": 2}[e[5]]); r[4:7] = [g[0][0], g[0][3], g[0][4]]; n2[lv] = n2.get(lv, 0) + 1
        json.dump(d, open(p, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
    print(tl, "примеров в строках пути заменено", ch, "· верхние уровни дополнены", n2)
print("слово видно только в чужом выражении:", ", ".join(poor))
