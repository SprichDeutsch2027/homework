# Sprich-Kern, шаг 7: живая проверка — примеры Tatoeba у слов A1–B1 из words/data/wk (не эталоны) → /tmp/kt/tato_<de|en>.tsv: часть (dev / test по хешу), исходное, ru, uk.
# Эти предложения не идут в словарь kt_lex.py (список /tmp/kt/tato_hold.txt).
import json, os, glob, sys
R = os.path.join(os.path.dirname(__file__), "..", "..")
def fnv(s):
    h = 0x811c9dc5
    for ch in s.encode("utf-16-le")[::2] if False else s:
        h ^= ord(ch); h = (h * 0x01000193) & 0xffffffff
    return h
hold = open("/tmp/kt/tato_hold.txt", "w")
for tl in ("de", "en"):
    out, seen = [], set()
    for f in sorted(glob.glob(os.path.join(R, "words/data/wk", tl, "w*.json"))):
        d = json.load(open(f))
        for k, v in d.items():
            if v.get("v") not in ("A1", "A2", "B1"): continue
            for e in v.get("e", []):
                s, ru = e[0], e[1] if len(e) > 1 else ""
                uk = e[2] if len(e) > 2 else ""
                if not ru or s in seen or len(s.split()) > 10 or len(s.split()) < 2: continue
                seen.add(s); out.append((s, ru, uk))
    with open(f"/tmp/kt/tato_{tl}.tsv", "w") as o:
        for s, ru, uk in out:
            o.write(("test" if fnv(s) % 2 else "dev") + "\t" + s + "\t" + ru + "\t" + uk + "\n"); hold.write(tl + "\t" + s + "\n")
    print(tl, len(out))
