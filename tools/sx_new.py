# Новые предложения страницы (урока, теста) без готового разбора → пакет для разбора tools/sx/in/<имя>.json.
#   python3 tools/sx_new.py --name de90_U8 [--tl de] страница.html [ещё.html …]
# Пакет разбирают в сессии урока (навык урока, шаг «Разбор предложений для сайта») по tools/sx/INSTRUCTIONS.md:
#   in/<имя>.json → out/<имя>.json → python3 tools/sx/validate.py tools/sx/out/<имя>.json → python3 tools/sx_merge.py tools/sx/out/<имя>.json
# Поля ввода (пропуски заданий) становятся «___», такие предложения не берём: их разбор подсказал бы ответ.
import argparse, json, os, re, sys
from html.parser import HTMLParser
HERE = os.path.dirname(os.path.abspath(__file__))
BLOCK = {"p", "div", "li", "td", "th", "br", "h1", "h2", "h3", "h4", "h5", "label", "section", "article", "tr", "option", "button", "summary", "dt", "dd"}
class P(HTMLParser):
    def __init__(s): super().__init__(); s.t = []; s.skip = 0
    def handle_starttag(s, tag, a):
        if tag in ("script", "style", "svg", "noscript", "head", "template"): s.skip += 1
        if tag in BLOCK: s.t.append("\n")
        if tag in ("input", "select", "textarea"): s.t.append(" ___ ")
    def handle_endtag(s, tag):
        if tag in ("script", "style", "svg", "noscript", "head", "template"): s.skip = max(0, s.skip - 1)
        if tag in BLOCK: s.t.append("\n")
    def handle_data(s, d):
        if not s.skip: s.t.append(d)
CYR = re.compile(r"[Ѐ-ӿ]")
def key(s): return re.sub(r"\s+", " ", re.sub(r"[^0-9a-zäöüßà-ÿ']+", " ", s.lower().replace("’", "'"))).strip()
def clean(s):
    s = re.sub(r"\s+", " ", s).strip(); s = re.sub(r"^[^A-Za-zÄÖÜäöüß„“\"(¿¡_]+", "", s)
    s = re.sub(r"^[a-e][.)]\s*", "", s); s = re.sub(r"^[A-D]:\s*", "", s); return s.strip()
def ok(s):
    w = re.findall(r"[A-Za-zÄÖÜäöüß']+", s)
    return 3 <= len(w) <= 28 and not CYR.search(s) and re.search(r"[.!?]$", s) and re.match(r"[A-ZÄÖÜ„\"]", s) \
        and not re.search(r"_{2,}|\[|\]|…|\.\.\.|→|=|\||/|\([a-zäöüß]+\)|\(\d\)", s)
def sentences(path):
    p = P(); p.feed(open(path, encoding="utf-8").read()); out = []
    for line in "".join(p.t).split("\n"):
        for s in re.split(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ„\"])", line):
            s = clean(s)
            if ok(s): out.append(s)
    return out
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--name", required=True); a.add_argument("--tl"); a.add_argument("pages", nargs="+"); x = a.parse_args()
    tl = x.tl or ("en" if re.match(r"en", x.name) else "de")
    have = {key(o["s"]) for o in json.load(open(os.path.join(HERE, "sx", f"sx_{tl}.json"), encoding="utf-8"))}
    new, seen = [], set()
    for pg in x.pages:
        for s in sentences(pg):
            k = key(s)
            if k in have or k in seen: continue
            seen.add(k); new.append({"id": f"{x.name}_{len(new)}", "s": s, "src": os.path.basename(pg)})
    os.makedirs(os.path.join(HERE, "sx", "in"), exist_ok=True); os.makedirs(os.path.join(HERE, "sx", "out"), exist_ok=True)
    if not new: print("Разбор предложений: новых нет"); sys.exit(0)
    f = os.path.join(HERE, "sx", "in", f"{x.name}.json"); json.dump({"tl": tl, "items": new}, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Разбор предложений: {len(new)} новых → {os.path.relpath(f)} — разобрать по tools/sx/INSTRUCTIONS.md в tools/sx/out/{x.name}.json, затем python3 tools/sx_merge.py tools/sx/out/{x.name}.json")
