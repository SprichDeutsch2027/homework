# Словарь для «Чтива» (английский): английский Викисловарь (kaikki.org, CC BY-SA) + wordfreq.
#   python3 tools/reader/build_en.py /tmp/dict/en.jsonl → words/data/read/en.json и /tmp/dict/en_pivot.json (en→ru/uk для немецкого)
import json, os, re, sys
from wordfreq import zipf_frequency, top_n_list
TOP = set(top_n_list("en", 100000))
lem, formof, piv = {}, {}, {}
def main_group(trs):            # основное значение — таблица перевода с наибольшим числом языков
    g = {}
    for t in trs: g.setdefault(t.get("sense") or "", []).append(t)
    return max(g.values(), key=len) if g else []
def tr(trs, code, n=2):
    out = []
    for t in trs:
        if (t.get("lang_code") or t.get("code")) == code and t.get("word"):
            w = re.sub(r"\s*\(.*?\)", "", t["word"]).replace("\u0301", "").strip()
            if w and w not in out: out.append(w)
        if len(out) >= n: break
    return out
with open(sys.argv[1]) as f:
    for line in f:
        try: o = json.loads(line)
        except Exception: continue
        w = o.get("word", ""); pos = o.get("pos")
        if not w or pos in ("name", "character", "symbol", "abbrev", "prefix", "suffix"): continue
        senses = o.get("senses") or []
        fo = [x.get("word") for s in senses for x in (s.get("form_of") or []) if x.get("word")]
        if fo and all("form-of" in (s.get("tags") or []) for s in senses if s.get("form_of")):
            formof.setdefault(w.lower(), fo[0])
        trs = o.get("translations") or [t for s in senses for t in (s.get("translations") or [])]
        mg = main_group(trs)
        ru, uk = tr(mg, "ru") or tr(trs, "ru"), tr(mg, "uk") or tr(trs, "uk")
        if (ru or uk) and w.lower() not in piv: piv[w.lower()] = [ru[0] if ru else "", uk[0] if uk else ""]
        if w.lower() not in TOP: continue
        size = len(mg)
        if w in lem and lem[w].get("size", 0) >= size and (lem[w]["ru"] or lem[w]["uk"]): continue
        syn = [x.get("word") for x in (o.get("synonyms") or []) + [y for s in senses for y in (s.get("synonyms") or [])] if x.get("word") and " " not in x.get("word", " ")][:8]
        if not (ru or uk) and w in lem: continue
        old = lem.get(w, {})
        lem[w] = {"ru": ru, "uk": uk, "size": size, "syn": syn or old.get("syn", []),
                  "forms": ([x["form"] for x in (o.get("forms") or []) if x.get("form") and " " not in x["form"]] + old.get("forms", []))[:20]}
FIX = {"do": ("делать", "робити"), "go": ("идти, ехать", "іти, їхати"), "give": ("давать, дать", "давати, дати"), "tell": ("рассказывать, сказать", "розповідати, сказати"),
       "call": ("звать, звонить", "кликати, дзвонити"), "turn": ("поворачивать", "повертати"), "hold": ("держать", "тримати"), "pay": ("платить", "платити"),
       "set": ("ставить, устанавливать", "ставити, встановлювати"), "lead": ("вести", "вести"), "kill": ("убивать", "вбивати"), "mean": ("значить, иметь в виду", "означати, мати на увазі"),
       "change": ("менять, изменение", "змінювати, зміна"), "watch": ("смотреть, наблюдать", "дивитися, спостерігати"), "remain": ("оставаться", "залишатися"),
       "open": ("открывать, открытый", "відчиняти, відкритий"), "love": ("любовь, любить", "любов, любити"), "offer": ("предлагать, предложение", "пропонувати, пропозиція"),
       "help": ("помогать, помощь", "допомагати, допомога"), "start": ("начинать, начало", "починати, початок"), "use": ("использовать", "використовувати"),
       "work": ("работать, работа", "працювати, робота"), "need": ("нуждаться, нужно", "потребувати, треба"), "cut": ("резать", "різати"), "serve": ("служить, подавать", "служити, подавати"),
       "write": ("писать", "писати"), "find": ("находить, найти", "знаходити, знайти"), "make": ("делать, создавать", "робити, створювати"), "think": ("думать", "думати"),
       "speak": ("говорить", "говорити"), "get": ("получать, становиться", "отримувати, ставати"), "keep": ("держать, хранить", "тримати, зберігати"), "move": ("двигать, переезжать", "рухати, переїжджати"),
       "feel": ("чувствовать", "відчувати"), "mean": ("значить", "означати"), "like": ("нравиться, как", "подобатися, як"), "well": ("хорошо", "добре"), "just": ("только, просто", "тільки, просто"),
       "right": ("правый, правильно", "правий, правильно"), "still": ("всё ещё", "досі"), "even": ("даже", "навіть"), "back": ("назад, спина", "назад, спина"), "way": ("путь, способ", "шлях, спосіб"),
       "thing": ("вещь", "річ"), "time": ("время, раз", "час, раз"), "get up": ("вставать", "вставати"), "since": ("с тех пор, так как", "відтоді, оскільки"), "though": ("хотя", "хоча"),
       "however": ("однако", "однак"), "own": ("свой, собственный", "свій, власний"), "kind": ("добрый, вид", "добрий, вид"), "point": ("точка, указывать", "точка, вказувати"),
       "play": ("играть, пьеса", "грати, п'єса"), "show": ("показывать, шоу", "показувати, шоу"), "run": ("бегать, управлять", "бігати, керувати")}
for w, (r_, u_) in FIX.items():
    if w in lem: lem[w]["ru"], lem[w]["uk"] = [r_], [u_]
    else: lem[w] = {"ru": [r_], "uk": [u_], "syn": [], "forms": []}
print("леммы", len(lem), "ссылки", len(formof), "pivot", len(piv))
json.dump(piv, open("/tmp/dict/en_pivot.json", "w"), ensure_ascii=False)
zf = lambda w: zipf_frequency(w, "en")
def level(z): return "A1" if z >= 5.5 else "A2" if z >= 5.0 else "B1" if z >= 4.5 else "B2" if z >= 3.9 else "C1" if z >= 3.3 else "C2"
items = sorted(((w, e, max([zf(w)] + [zf(x) - 0.3 for x in e["forms"] if x.lower().startswith(w.lower()[:3])])) for w, e in lem.items()), key=lambda x: -x[2])
L, F, idx = [], {}, {}
for w, e, z in items:
    if not (e["ru"] or e["uk"]): continue
    simp = next((s for s in e["syn"] if zf(s) >= z + 0.6 and s.lower() != w.lower()), "")
    i = len(L); idx[w] = i; L.append([w, level(z), ", ".join(e["ru"]), ", ".join(e["uk"]), "", simp])
    for f_ in [w.lower()] + [x.lower() for x in e["forms"]]:
        if f_ not in F and (f_ == w.lower() or zf(f_) > 1.0): F[f_] = i
for f_, l in formof.items():
    if f_ not in F and l in idx and zf(f_) > 1.0: F[f_] = idx[l]
json.dump({"L": L, "F": F, "src": "en.wiktionary.org (CC BY-SA) via kaikki.org; wordfreq"}, open("words/data/read/en.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("лемм", len(L), "форм", len(F), "МБ", round(os.path.getsize("words/data/read/en.json")/1e6, 1))
