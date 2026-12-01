# Лёгкий словарь для корзинки слов (site.js): перевод слова без загрузки 6-МБ словаря Чтива.
#   python3 tools/tr_build.py   → words/data/tr/<de|en>/f<00..ff>.json и l<NN>.json
# f<XX>.json — {форма: номер леммы}, XX = fnv1a(форма) % 256 (тот же хеш — trH() в site.js);
# l<NN>.json — {номер: [лемма, ru, uk]}, NN = номер >> 9 (по 512 лемм в файле). Источник — words/data/read/<язык>.json.
# Пересобирать после пересборки словарей Чтива.
import json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "..", "words")

def fnv(s):            # FNV-1a 32 по UTF-16 (как charCodeAt в JS)
    h = 0x811c9dc5; b = s.encode("utf-16-le")
    for i in range(0, len(b), 2):
        h ^= b[i] | b[i + 1] << 8; h = (h * 0x01000193) & 0xFFFFFFFF
    return h

for tl in ("de", "en"):
    d = json.load(open(os.path.join(W, "data", "read", f"{tl}.json")))
    out = os.path.join(W, "data", "tr", tl); shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    ok = {i for i, e in enumerate(d["L"]) if e[2] or e[3] or e[4]}
    F = {}; Lm = {}
    for f, i in d["F"].items():
        if i in ok: F.setdefault(fnv(f) % 256, {})[f] = i
    for i in ok:
        e = d["L"][i]; Lm.setdefault(i >> 9, {})[i] = [e[0], e[2] or e[3] or e[4], e[3] or e[2] or e[4]]
    dump = lambda p, o: json.dump(o, open(os.path.join(out, p), "w"), ensure_ascii=False, separators=(",", ":"))
    for k in range(256): dump(f"f{k:02x}.json", F.get(k, {}))
    for k, v in Lm.items(): dump(f"l{k}.json", v)
    sz = sum(os.path.getsize(os.path.join(out, x)) for x in os.listdir(out))
    print(tl, "форм", sum(len(v) for v in F.values()), "лемм", len(ok), "файлов", len(os.listdir(out)), "всего", sz // 1024, "КБ")
