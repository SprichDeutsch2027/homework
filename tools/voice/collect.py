# Озвучка: собрать все фразы, которые тренажёр произносит вслух, для тем 1..N обоих языков.
#   python3 tools/voice/collect.py 5      → tools/voice/texts_<de|en>.json  ({ключ: текст})
# Ключ совпадает с voKey() в words/voice.js: без тегов и кавычек, пробелы схлопнуты, нижний регистр.
# Источники: слова (w), примеры ex/me (оба варианта {м|ж}), фраза ведущего (host), каналы и диван темы 1, тексты тем (data/tx) с вопросами и заданиями,
# Грамматика (data/gram: примеры и фразы заданий).
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "words")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 5

def key(s): return re.sub(r"\s+", " ", re.sub(r"[„“”\"«»]", "", re.sub(r"<[^>]+>", "", s))).strip().lower()
def clean(s): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()
def variants(s):
    if not re.search(r"\{[^}|]*\|[^}]*\}", s): return [s]
    return [re.sub(r"\{([^}|]*)\|([^}]*)\}", lambda m: m.group(1 + k), s) for k in (0, 1)]
def full(s, ans):
    """фраза задания с верным ответом, как её произносит Грамматика (gram.js grFull): «stehe … auf» заполняет оба пропуска, «(aufstehen)» убирается"""
    parts = [p.strip() for p in ans.split("…")] if s.count("___") > 1 else [ans]
    for p in parts: s = s.replace("___", "" if p == "—" else p, 1)
    s = re.sub(r"\{[^{}]*\|\|[^{}]*\}", "", s)          # подсказка {ru||uk}
    s = re.sub(r"\([^)]*\)", "", s).replace("«", "").replace("»", "")
    s = re.sub(r"\s*→\s*", ". ", s)
    s = re.sub(r"\s+([.,!?])", r"\1", re.sub(r"\s+", " ", s))
    return re.sub(r"([.!?])\.", r"\1", s).strip()
PUNCT = ".,!?;:—–«»„“”\"()"
def drill_say(d):
    """фраза задания Тренировки с верным ответом — как gdSay() в words/gram.js"""
    if d[0] == "g":
        s = d[1]
        for p in [x.strip() for x in d[2].split("/")[0].split("…")]: s = s.replace("___", p, 1)
        return re.sub(r"\s*→\s*", ". ", s)
    if d[0] == "e":
        out = []
        for w in d[1].split():
            if w.strip(PUNCT) == d[2]:
                if d[3]: out.append(w.replace(d[2], d[3], 1))
                else:                                   # лишнее слово: его знак — предыдущему слову (как gdSay)
                    tail = w[w.index(d[2]) + len(d[2]):]
                    if tail and out: out[-1] += tail
            else: out.append(w)
        return " ".join(out)
    if d[0] == "o": return d[1] + " " + d[2]
    if d[0] == "k":
        b = re.sub(r"[.!?]+$", "", d[1]).split(); e = (re.search(r"[.!?]+$", d[1]) or [""])[0]
        b.insert(d[3], d[2]); return " ".join(b) + e
    if d[0] == "m": return {"1": d[1], "2": d[2], "12": d[1] + " " + d[2]}.get(d[3], "")
    if d[0] == "d": return re.sub(r"\{[^{}]*\|\|[^{}]*\}", "", d[1] + " " + d[2][d[3]]).strip()
    if d[0] == "t": return d[3][0]
    if d[0] == "u": return d[2][0]
    if d[0] == "l":
        s = re.sub(r"___\s*\([^()]*\)", "___", d[1])      # подсказка в скобках после пропуска не звучит
        for a in d[2]: s = s.replace("___", a.split("/")[0], 1)
        return s
    if d[0] == "w": return d[1]
    if d[0] == "f": return d[2][-1][1][0]                  # цепочка: последний шаг
    return ""                                    # x, s, q — без озвучки
def des(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "de" and isinstance(v, str): out.append(v)
            else: des(v, out)
    elif isinstance(o, list):
        for v in o: des(v, out)

for tl, base in (("de", "data"), ("en", "data_en")):
    T = {}
    def add(s):
        for v in variants(s):
            c = clean(v); k = key(c)
            if k and k not in T: T[k] = c
    for n in range(1, N + 1):
        p = os.path.join(R, base, "topics", f"T{n:03d}.json")
        if not os.path.exists(p): continue
        t = json.load(open(p))
        if t.get("host", {}).get("de"): add(t["host"]["de"])
        for w in t["words"]:
            if w.get("first", n) != n: continue
            add(w["w"])
            for f in ("ex", "me", "kn"):
                if isinstance(w.get(f), dict) and w[f].get("de"): add(w[f]["de"])
        for sub in ("kanal", "divan"):
            q = os.path.join(R, base, sub, f"T{n:03d}.json")
            if os.path.exists(q): L = []; des(json.load(open(q)), L); [add(s) for s in L]
        q = os.path.join(R, "data", "tx", tl, f"T{n:03d}.json")
        if os.path.exists(q):
            for x in json.load(open(q))["texts"]:
                for ln in x.get("lines", []):
                    if ln.get("s"): add(ln["s"])
                    for a, b, *_ in ln.get("m", []): add(ln["s"][a:a + b])          # слова текста, которые звучат по тапу и в тесте
                for st in x.get("q", []): add(st[0])                                 # вопросы по тексту
                for st in x.get("gq", []): add(full(st[0], st[1][st[2]]))   # грамматика текста: фраза с верным ответом
    # Грамматика (words/data/gram): примеры в репликах героев и фразы заданий с верным ответом
    g = os.path.join(R, "data", "gram", f"{tl}.json")
    if os.path.exists(g):
        for t in json.load(open(g)):
            for ln in t.get("lines", []):
                if len(ln) > 3 and ln[3]: add(ln[3].replace("*", ""))
            for st in t.get("quiz", []): add(full(st[0], st[1][st[2]]))
            for d in t.get("drill", []): add(drill_say(d))                  # Тренировка: фраза с верным ответом (как gdSay в gram.js)
    g = os.path.join(R, "data", "gram", f"{tl}_vs.json")                   # «Сравни» (tools/gram_vs.py)
    if os.path.exists(g):
        for v in json.load(open(g)):
            for d in v.get("drill", []): add(drill_say(d))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"texts_{tl}.json")
    json.dump(T, open(out, "w"), ensure_ascii=False, indent=0)
    print(tl, len(T), "фраз,", sum(len(v) for v in T.values()), "символов")
