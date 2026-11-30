# Таблица форм слов для умной проверки ответов (words/smart.js): все формы слов тем 1..N — из морфологии «Чтива».
#   python3 tools/smart_build.py 5   → words/data/forms_de.json, words/data/forms_en.json
# Формат: {"f": {форма_строчными: [[лемма, часть_речи, метка], …]}}; немецкие существительные — метка-битовая маска падежей
# (младшие 4 бита — ед. число, старшие — мн.), глаголы — Präs.1Sg/2Sg/3Sg/2Pl, Inf, Part2, Prät…; английские — метки Penn (VBZ, NNS…).
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "words")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 5
U = re.compile(r"<u>(.*?)</u>")

def tokens(t): return [x for x in re.split(r"[^\wÄÖÜäöüß'-]+", re.sub(r"<[^>]+>", " ", t)) if x]

for tl, base in (("de", "data"), ("en", "data_en")):
    mo = json.load(open(os.path.join(R, "data", "read", f"morph_{tl}.json")))
    F = mo["f"]
    Ls = json.load(open(os.path.join(R, "data", "read", "de.json")))["L"] if tl == "de" else None
    lem = (lambda x: Ls[x[0]][0]) if tl == "de" else (lambda x: x[0])
    want = set()
    for n in range(1, N + 1):
        p = os.path.join(R, base, "topics", f"T{n:03d}.json")
        if not os.path.exists(p): continue
        for w in json.load(open(p))["words"]:
            toks = tokens(re.sub(r"^(der|die|das|sich|to|the|a|an) ", "", w["w"]))
            for f in ("ex", "me"):
                if isinstance(w.get(f), dict): toks += [y for x in U.findall(w[f].get("de", "")) for y in tokens(x)]
            for tk in toks:
                for x in F.get(tk.lower(), []): want.add(lem(x).lower())
                want.add(tk.lower())
    out = {}
    for form, xs in F.items():
        keep = [[lem(x), x[1], x[2]] for x in xs if lem(x).lower() in want]
        if keep: out[form] = keep
    if tl == "de":   # форма для ihr (в морфологии её нет): основа + t / et
        for form, xs in list(out.items()):
            for l, pos, tag in xs:
                if pos == "V" and "Inf" in str(tag).split("|") and form == l.lower() and form.endswith("en"):
                    st = form[:-2]; f2 = st + ("et" if st[-1:] in "dt" else "t")
                    out.setdefault(f2, [])
                    if [l, "V", "Präs.2Pl"] not in out[f2]: out[f2].append([l, "V", "Präs.2Pl"])
    json.dump({"f": out}, open(os.path.join(R, "data", f"forms_{tl}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    print(tl, "лемм", len(want), "форм", len(out), round(os.path.getsize(os.path.join(R, "data", f"forms_{tl}.json")) / 1024), "КБ")
