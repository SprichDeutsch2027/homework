# Sprich-Stimme, Г3+: набор одной темы сайта для сравнения «было / стало» (решение 3 преподавателя: замена голоса — после его «да» на одной теме).
#   python3 tools/voice/g3_topic.py de 1 OUT.json   → [[id, текст, f|m, уровень], …]: строки текстов темы (голос — по полу героя, как gsex() в words/app.js),
#                                                       слова темы (first == тема) и их примеры (женский голос, как voSex по умолчанию)
# «Было» — нынешние mp3 сайта для тех же ключей: g3_bench.py site OUT.json DIR.
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "..", "..", "words")
# 24.12: женские роли — тот же список, что на сайте (FEM в words/story.js); раньше здесь были 4 имени, и Frau Brandl говорила мужским голосом
FEM = set("anna brandl clara ella emma haddad hannah ida irina jana jule katja keller lea lilli lisa lyuda mara nika nora petra rosa ruth selin sophie vanessa vogel yasmin sofia gisela maya".split())
# 24.12 (14:35): пол роли — ещё и по обращению в поле who текста («Frau Koch», «Oma Gisela», «Mrs Koch»): Sofia, Frau Koch, Gisela, Maya попадали в мужские
FEMT = re.compile(r"^(Frau|Oma|Mama|Tante|Mrs|Ms|Miss|Grandma|Mom|Aunt|\w+in$)", re.I)
def female(w, who): return w in FEM or bool(FEMT.match((who or {}).get(w, "")))

def main():
    tl, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    base = "data" if tl == "de" else "data_en"
    t = json.load(open(os.path.join(W, base, "topics", f"T{n:03d}.json"))); lv = t.get("level", "A1")
    items, seen = [], set()
    def add(kind, s, v):
        s = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip(); k = s.lower()
        if not s or k in seen: return
        seen.add(k); items.append([f"{tl}_t{n}{kind}{len(items):03d}", s, v, lv])
    q = os.path.join(W, "data", "tx", tl, f"T{n:03d}.json")
    if os.path.exists(q):
        for x in json.load(open(q))["texts"]:
            for ln in x.get("lines", []):
                if ln.get("s"): add("x", ln["s"], "f" if female(ln.get("w"), x.get("who")) else "m")
    for w in t["words"]:
        if w.get("first", n) != n: continue
        add("w", w["w"], "f")
        if isinstance(w.get("ex"), dict) and w["ex"].get("de"):
            add("e", re.sub(r"\{([^}|]*)\|[^}]*\}", r"\1", w["ex"]["de"]), "f")
    json.dump(items, open(out, "w"), ensure_ascii=False, indent=0)
    from collections import Counter
    print(tl, "тема", n, lv, len(items), Counter(i[0].split("_t")[1][len(str(n))] for i in items))

if __name__ == "__main__":
    main()
