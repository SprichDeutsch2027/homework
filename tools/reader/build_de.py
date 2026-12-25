# Словарь для «Чтива» (немецкий): немецкий Викисловарь (kaikki.org, CC BY-SA) + частотность wordfreq.
#   python3 tools/reader/build_de.py /tmp/dict/de.jsonl.gz → words/data/read/de.json
# Формат: {"L": [[лемма, уровень, ru, uk, en, синоним], …], "F": {форма_в_нижнем_регистре: индекс_леммы, …}}
import gzip, json, os, re, sys
from wordfreq import zipf_frequency, top_n_list
src = sys.argv[1]
TOP = set(top_n_list("de", 120000))        # здесь ß записан как ss: сравнивать только так (25.12.2026: из-за этого пропали все слова с ß; дополнение — tools/ss_add.py)
ss = lambda w: w.lower().replace("ß", "ss")
lem = {}            # лемма → {pos, ru, uk, en, syn, forms}
formof = {}         # форма → лемма
def first(trs, code, n=2):
    out = []
    for t in trs:
        if t.get("lang_code") == code and t.get("word"):
            w = re.sub(r"\s*\(.*?\)", "", t["word"]).replace("\u0301", "").strip()
            if w and w not in out: out.append(w)
        if len(out) >= n: break
    return out
with gzip.open(src, "rt") as f:
    for line in f:
        if '"lang_code": "de"' not in line: continue
        o = json.loads(line); w = o.get("word", "")
        if not w or " " in w and len(w.split()) > 3: continue
        if "form-of" in (o.get("tags") or []) or any("form-of" in (s.get("tags") or []) for s in o.get("senses", [])):
            for s in o.get("senses", []):
                for fo in s.get("form_of", []) or []:
                    if fo.get("word"): formof.setdefault(w.lower(), fo["word"])
            continue
        if o.get("pos") in ("name", "abbrev", "character", "symbol"): continue
        if ss(w) not in TOP and w not in TOP: continue
        trs = o.get("translations") or []
        t1 = [t for t in trs if str(t.get("sense_index", "")).startswith("1")]
        trs = t1 + [t for t in trs if t not in t1]
        e = lem.get(w)
        if e and (e["ru"] or e["uk"]): continue
        syn = [s["word"] for s in (o.get("synonyms") or []) if s.get("word") and " " not in s["word"]][:8]
        lem[w] = {"pos": o.get("pos"), "ru": first(trs, "ru"), "uk": first(trs, "uk"), "en": first(trs, "en", 1), "syn": syn,
                  "forms": [x["form"] for x in (o.get("forms") or []) if x.get("form") and " " not in x["form"]][:40]}
print("леммы", len(lem), "формы-ссылки", len(formof))
def zf(w): return zipf_frequency(w, "de")
# частотность леммы: максимум по её формам
L, F = [], {}
def level(z):
    return "A1" if z >= 5.4 else "A2" if z >= 4.9 else "B1" if z >= 4.4 else "B2" if z >= 3.8 else "C1" if z >= 3.2 else "C2"
items = []
for w, e in lem.items():
    forms = set([w.lower()] + [x.lower() for x in e["forms"]])
    stem = w.lower()[:4]
    z = max([zf(w)] + [zf(x) - 0.3 for x in e["forms"][:40] if x.lower().startswith(stem)])
    items.append((w, e, forms, z))
items.sort(key=lambda x: -x[3])
idx = {}
PIV = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else {}
for w, e, forms, z in items:
    if e["en"] and (not e["ru"] or not e["uk"]):          # нет перевода — через английский (en→ru/uk из английского Викисловаря)
        pv = PIV.get(e["en"][0].lower())
        if pv:
            if not e["ru"] and pv[0]: e["ru"] = [pv[0].replace("\u0301", "")]
            if not e["uk"] and pv[1]: e["uk"] = [pv[1].replace("\u0301", "")]
    if not (e["ru"] or e["uk"] or e["en"]): continue
    # синоним проще: чаще встречается и уровень ниже
    simp = ""
    for s in e["syn"]:
        if zf(s) >= z + 0.6 and s.lower() != w.lower(): simp = s; break
    i = len(L); idx[w] = i
    L.append([w, level(z), ", ".join(e["ru"]), ", ".join(e["uk"]), ", ".join(e["en"]), simp])
    for f_ in forms:
        if f_ not in F and (f_ == w.lower() or zf(f_) > 1.6): F[f_] = i
for f_, l in formof.items():
    if f_ not in F and l in idx: F[f_] = idx[l]
os.makedirs("words/data/read", exist_ok=True)
json.dump({"L": L, "F": F, "src": "de.wiktionary.org (CC BY-SA) via kaikki.org; wordfreq"}, open("words/data/read/de.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("в словаре лемм", len(L), "форм", len(F), "МБ", round(os.path.getsize("words/data/read/de.json")/1e6, 1))
