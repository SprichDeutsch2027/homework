"""Сложное существительное → части: «die Windenergie» = der Wind + die Energie. Обе части — настоящие слова из тем и списков, род последнего слова совпадает с родом целого.
split(w) → [начало как в слове, соединитель, последнее слово с артиклем, uk/ru первой части (или пусто), первая часть с артиклем/глагол, uk, ru последней]"""
import json, glob, re
ART = re.compile(r"^(der|die|das) ([A-ZÄÖÜ][a-zäöüß]+)$"); N = {}; V = {}; ALL = set(); G2 = lambda s: re.sub(r"\{([^|{}]*)\|[^{}]*\}", r"\1", s or "").split(";")[0].split(",")[0].strip()
def feed(w, u, r):
    m = ART.match(w); ALL.add(w.lower())
    if m: N.setdefault(m[2].lower(), []); (m[1], G2(u), G2(r)) in N[m[2].lower()] or N[m[2].lower()].append((m[1], G2(u), G2(r)))
    elif re.fullmatch(r"[a-zäöüß]{4,}n", w): V.setdefault(w, (G2(u), G2(r)))
for f in sorted(glob.glob("words/data/sprint/de_*.json")):
    for w in json.load(open(f)).get("w", []): feed(w[0], w[1], w[2])
for f in sorted(glob.glob("words/data/topics/T*.json")):
    for w in json.load(open(f))["words"]: x = w.get("tr") or {}; feed(w["w"], x.get("uk"), x.get("ru"))
OV = {"bundes": ["s", "der Bund", "союз, федерація", "союз, федерация"], "blut": ["", "das Blut", "кров", "кровь"], "doppel": ["", "doppelt", "подвійний", "двойной"], "wander": ["", "wandern", "ходити в походи", "ходить в походы"], "putz": ["", "putzen", "прибирати", "убирать"], "tipp": ["", "tippen", "друкувати", "печатать"], "halte": ["", "halten", "зупинятися", "останавливаться"], "mess": ["", "messen", "міряти", "измерять"], "studien": ["", "das Studium", "навчання", "учёба"], "koch": ["", "kochen", "варити", "варить"]}      # первая часть, которую список слов угадал бы неверно
BAD = set(l.strip().lower() for l in open("tools/welt/kompo_weg.txt") if l.strip() and l[0] != "#") if glob.glob("tools/welt/kompo_weg.txt") else set()
SUF = re.compile(r"^(ung|heit|keit|schaft|chen|lein|ling|ismus|ion|tät|ei|erin|er|in|ment|enz|anz|tum|nis|ist|ik|ur|age|or)$")
def front(f):
    if f in OV: return OV[f]
    # первая часть: существительное с соединителем или глагол без -en
    for lk in ("", "s", "es", "n", "en", "er", "e", "ens"):
        b = f[:-len(lk)] if lk else f
        if f.endswith(lk) and len(b) >= 3 and b in N and not (lk == "e" and b + "e" in N) and not (lk == "s" and len(b) < 4): z = N[b][0]; return [lk, f"{z[0]} {b.capitalize()}", z[1], z[2]]
    if f + "e" in N and len(f) >= 4: z = N[f + "e"][0]; return ["", f"{z[0]} {(f + 'e').capitalize()}", z[1], z[2]]      # Schule → Schul-, Sprache → Sprach-
    for v in (f + "en", f + "n", f[:-1] + "en" if f.endswith("e") else "#"):
        if v in V and len(f) >= 3: return ["", v, *V[v]]
def split(w):
    m = ART.match(w)
    if not m or len(m[2]) < 8 or w.lower() in BAD: return 0
    x = m[2].lower(); best = None
    for i in range(len(x) - 3, 2, -1):
        t = x[i:]
        if t not in N or SUF.match(t) or len(t) < 3 or len(t) == 3 and t not in ("rad", "tag", "uhr", "amt", "ort", "weg", "bad", "eis", "see", "tee", "tor", "art", "zug", "bus", "hof", "arm", "ohr", "auge", "rat", "tod", "bau", "gas", "öl"): continue
        z = [y for y in N[t] if y[0] == m[1]]
        if not z: continue
        fr = front(x[:i])
        if fr and fr[1] and fr[2] and z[0][1]:
            c = (len(fr[0]) + (0 if fr[1][:4] in ("der ", "die ", "das ") else 1.5), -min(i, len(t)))      # лучше без соединителя и с длинными частями
            if best is None or c < best[0]: best = (c, [m[2][:i], fr[1], fr[2], fr[3], f"{m[1]} {t.capitalize()}", z[0][1], z[0][2]])
    return best[1] if best else 0
