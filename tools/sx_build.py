# Готовые разборы предложений сайта → words/data/sx/<de|en>/s<00..ff>.json (для инструмента «Структура · Варианты · Тренировка», words/sx.js)
#   python3 tools/sx_build.py
# Источник — tools/sx/sx_<язык>.json: массив объектов по tools/sx/INSTRUCTIONS.md (поля s, lv, tr, ch, why, var, gr, ex или skip).
# Ключ — предложение в нижнем регистре, всё кроме букв, цифр и апострофа → пробел (sxKey в words/sx.js); корзина = fnv1a(ключ) % 256.
# skip: "err" (предложение с намеренной ошибкой из задания) и "frag" (задание с пропуском) хранятся как {"x": …} — разбор не показываем.
# Новые разборы: tools/sx/INSTRUCTIONS.md + tools/sx/validate.py (вход in/<имя>.json → out/<имя>.json), потом дописать в sx_<язык>.json.
import json, os, re, collections, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "words", "data", "sx")
def fnv(s):
    h = 0x811c9dc5; b = s.encode("utf-16-le")
    for i in range(0, len(b), 2): h ^= b[i] | b[i + 1] << 8; h = (h * 0x01000193) & 0xFFFFFFFF
    return h
def key(s): return re.sub(r"\s+", " ", re.sub(r"[^0-9a-zäöüßà-ÿ']+", " ", s.lower().replace("’", "'"))).strip()
for tl in ("de", "en"):
    A = json.load(open(os.path.join(HERE, "sx", f"sx_{tl}.json")))
    B = collections.defaultdict(dict); n = collections.Counter()
    for o in A:
        k = key(o["s"]); rec = {"x": o["skip"]} if "skip" in o else {x: o[x] for x in ("s", "lv", "tr", "ch", "why", "var", "gr", "ex")}
        if k in B[fnv(k) % 256] and "x" in rec: continue
        B[fnv(k) % 256][k] = rec; n["x" if "x" in rec else "ok"] += 1
    d = os.path.join(OUT, tl); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for b in range(256): json.dump(B.get(b, {}), open(os.path.join(d, f"s{b:02x}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    print(tl, dict(n), sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) // 1024, "КБ")
