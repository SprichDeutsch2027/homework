# Озвучка: собрать все фразы, которые тренажёр произносит вслух, для тем 1..N обоих языков.
#   python3 tools/voice/collect.py 5      → tools/voice/texts_<de|en>.json  ({ключ: текст})
# Ключ совпадает с voKey() в words/voice.js: без тегов и кавычек, пробелы схлопнуты, нижний регистр.
# Источники: слова (w), примеры ex/me (оба варианта {м|ж}), фраза ведущего (host), каналы и диван темы 1, тексты тем (data/tx).
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "words")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 5

def key(s): return re.sub(r"\s+", " ", re.sub(r"[„“”\"«»]", "", re.sub(r"<[^>]+>", "", s))).strip().lower()
def clean(s): return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()
def variants(s):
    if not re.search(r"\{[^}|]*\|[^}]*\}", s): return [s]
    return [re.sub(r"\{([^}|]*)\|([^}]*)\}", lambda m: m.group(1 + k), s) for k in (0, 1)]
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
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"texts_{tl}.json")
    json.dump(T, open(out, "w"), ensure_ascii=False, indent=0)
    print(tl, len(T), "фраз,", sum(len(v) for v in T.values()), "символов")
