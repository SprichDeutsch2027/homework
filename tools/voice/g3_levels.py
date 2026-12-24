# Sprich-Stimme, Г3+: набор фраз разных уровней (A2–C1) из банка примеров сайта (words/data/exs/<язык>/x*.json) — проверить, что судья Whisper у фраз
# (JUDGE2=phrases) не вредит длинным предложениям, и что междометия в начале («Oh!», «Ach», «Well») не теряются.
#   python3 tools/voice/g3_levels.py de OUT.json [на_уровень=10] [междометий=8]   → [[id, текст, f|m, уровень], …]; SEED — другой набор
import glob, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.environ.get("WORDS") or os.path.join(HERE, "..", "..", "words")   # данные сайта — из main (WORDS=…/words)
INTJ = {"de": r"^(Oh|Ach|Ah|Na|Hm+|Tja|Aha|Oje|Au|Pfui|Mensch)\b[,!.]?",
        "en": r"^(Oh|Ah|Well|Hmm+|Wow|Oops|Ugh|Alas|Gosh|Hey)\b[,!.]?"}

def main():
    tl, out = sys.argv[1], sys.argv[2]
    per = int(sys.argv[3]) if len(sys.argv) > 3 else 10; nint = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    rnd = random.Random(int(os.environ.get("SEED", "2412")))
    lvl = {e[0].lower(): e[1] for e in json.load(open(os.path.join(W, "data", "read", f"{tl}.json")))["L"]}
    by, intj, seen = {}, [], set()
    for f in sorted(glob.glob(os.path.join(W, "data", "exs", tl, "x*.json"))):
        for k, xs in json.load(open(f)).items():
            for x in xs:
                s = re.sub(r"\s+", " ", x[0]).strip()
                if s in seen or not re.search(r"[.!?]$", s) or re.search(r"[\d\"\[\]()/]", s): continue
                if tl == "de" and re.search(r"\b(the|she|he|with|her|his|is|and|you|now|my)\b", s): continue   # в банке DE попадаются английские фразы
                seen.add(s); n = len(s.split())
                if re.match(INTJ[tl], s) and 4 <= n <= 16: intj.append((s, lvl.get(k, "?")))
                lv = lvl.get(k)
                if lv in ("A2", "B1", "B2", "C1") and 7 <= n <= 22: by.setdefault(lv, []).append(s)
    items = []
    for lv in ("A2", "B1", "B2", "C1"):
        for s in rnd.sample(sorted(by[lv]), per):
            items.append([f"{tl}_lv{len(items):03d}", s, "f" if len(items) % 2 else "m", lv])
    for s, lv in rnd.sample(sorted(intj), min(nint, len(intj))):
        items.append([f"{tl}_lv{len(items):03d}i", s, "f" if len(items) % 2 else "m", lv])
    json.dump(items, open(out, "w"), ensure_ascii=False, indent=0)
    print(tl, len(items), {lv: len(v) for lv, v in by.items()}, "междометий в банке", len(intj), "→", out)

if __name__ == "__main__":
    main()
