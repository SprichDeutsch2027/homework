# Sprich-Kern, шаг 6б: параллельные предложения ru-uk для словаря лемм и замера → /tmp/ruuk/pairs.tsv (src, part, ru, uk)
#   python3 tools/ruuk/ruuk_corpus.py
# Источники: Tatoeba (прямые связи rus ↔ ukr, /tmp/tato), OPUS OpenSubtitles v2018, TED2020, QED (ru-uk, /tmp/opus/x) — скачать: tools/ruuk/README.md.
# part: test — отложенная часть Tatoeba (каждое 10-е по хешу русского предложения), в словарь не идёт; dev — ещё 10 %; train — остальное и весь OPUS.
import os, re, zlib, collections
T, O, OUT = "/tmp/tato", "/tmp/opus/x", "/tmp/ruuk"
os.makedirs(OUT, exist_ok=True)
CYR_RU, CYR_UK = re.compile(r"[іїєґ]", re.I), re.compile(r"[ыэъё]", re.I)
LAT = re.compile(r"[A-Za-z]")

def ok(ru, uk, maxw=25):
    if not ru or not uk or LAT.search(ru) or LAT.search(uk): return False
    if CYR_RU.search(ru) or CYR_UK.search(uk): return False
    a, b = len(ru.split()), len(uk.split())
    if a > maxw or b > maxw or a == 0 or b == 0: return False
    if max(a, b) > 2 * min(a, b) + 2: return False
    if sorted(re.findall(r"\d+", ru)) != sorted(re.findall(r"\d+", uk)): return False
    return True

def part(ru):
    h = zlib.crc32(ru.lower().encode()) % 10
    return "test" if h == 0 else "dev" if h == 1 else "train"

def main():
    sent = {}
    for lang, f in (("rus", "rus_sentences.tsv"), ("ukr", "ukr_sentences.tsv")):
        for line in open(os.path.join(T, f), encoding="utf-8"):
            p = line.rstrip("\n").split("\t")
            if len(p) == 3: sent[int(p[0])] = (lang, p[2].strip())
    n = collections.Counter(); seen = set()
    with open(os.path.join(OUT, "pairs.tsv"), "w", encoding="utf-8") as w:
        for line in open(os.path.join(T, "links.csv"), encoding="utf-8"):
            a, b = line.split("\t"); a, b = int(a), int(b)
            if a not in sent or b not in sent: continue
            if sent[a][0] != "rus" or sent[b][0] != "ukr": continue
            ru, uk = sent[a][1], sent[b][1]
            if (ru, uk) in seen or not ok(ru, uk): continue
            seen.add((ru, uk)); pt = part(ru); n["tato_" + pt] += 1
            w.write(f"tato\t{pt}\t{ru}\t{uk}\n")
        for c in ("OpenSubtitles", "TED2020", "QED"):
            d = os.path.join(O, c + "_ru-uk")
            fr, fu = open(os.path.join(d, f"{c}.ru-uk.ru"), encoding="utf-8"), open(os.path.join(d, f"{c}.ru-uk.uk"), encoding="utf-8")
            for ru, uk in zip(fr, fu):
                ru, uk = ru.strip().lstrip("-– ").strip(), uk.strip().lstrip("-– ").strip()
                if (ru, uk) in seen or not ok(ru, uk, 30): continue
                seen.add((ru, uk)); n[c] += 1
                w.write(f"{c}\ttrain\t{ru}\t{uk}\n")
    print(dict(n))

if __name__ == "__main__": main()
