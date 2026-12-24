# Sprich-Stimme, Г3+: наборы вопросов для проверки мелодики (24.12, запуск 09:20) — женский голос.
#   python3 tools/voice/g3_qset.py de OUTDIR [да/нет=30] [выбор=15]   → OUTDIR/<язык>_yq.json (вопросы «да / нет» B1–C1 из банка примеров),
#                                                                     OUTDIR/<язык>_aq.json (вопросы-выбор «A oder B?» из банка и текстов тем)
# Вопрос «да / нет» — голос в конце поднимается; вопрос-выбор — падает (подъём на первом варианте). Классы — needs_rise / ALT из g3_synth.py.
import glob, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.environ.get("WORDS") or os.path.join(HERE, "..", "..", "words")
src = open(os.path.join(HERE, "g3_synth.py")).read(); NS = {"re": re, "os": os}
exec(src[src.index("WQ = "):src.index("def final_rise")], NS)      # needs_rise без тяжёлых зависимостей

def last_q(t):
    q = re.split(r"(?<=[.!?])[„“\"‚‘']*\s+", t.strip())[-1].strip("„“”\"‚‘»« ")
    return re.split(r":\s*", q)[-1].lower()

def main():
    tl, od = sys.argv[1], sys.argv[2]; ny = int(sys.argv[3]) if len(sys.argv) > 3 else 30; na = int(sys.argv[4]) if len(sys.argv) > 4 else 15
    rnd = random.Random(int(os.environ.get("SEED", "2412")))
    lvl = {e[0].lower(): e[1] for e in json.load(open(os.path.join(W, "data", "read", f"{tl}.json")))["L"]}
    yn, alt, seen = [], [], set()
    for f in sorted(glob.glob(os.path.join(W, "data", "exs", tl, "x*.json"))):
        for k, xs in json.load(open(f)).items():
            for x in xs:
                s = re.sub(r"\s+", " ", x[0]).strip().replace(" ?", "?")
                if s in seen or not s.endswith("?") or re.search(r"[\d\"\[\]()/]", s): continue
                if tl == "de" and re.search(r"\b(the|she|he|with|her|his|is|and|you|now|my)\b", s): continue
                seen.add(s); n = len(s.split()); lv = lvl.get(k)
                if not (5 <= n <= 18): continue
                q = last_q(s)
                if re.search(NS["ALT"][tl], q) and not re.search(r", (oder|or)\?$", q) and not re.match(NS["WQ"][tl], q): alt.append(s)
                elif lv in ("B1", "B2", "C1") and NS["needs_rise"](tl, s): yn.append(s)
    T = json.load(open(os.path.join(HERE, f"texts_{tl}.json"))).values()
    alt += [t for t in T if t.endswith("?") and len(t.split()) >= 3 and re.search(NS["ALT"][tl], last_q(t)) and not re.search(r", (oder|or)\?$", last_q(t)) and t not in seen]
    Y = rnd.sample(sorted(set(yn)), min(ny, len(set(yn)))); A = rnd.sample(sorted(set(alt)), min(na, len(set(alt))))
    os.makedirs(od, exist_ok=True)
    json.dump([[f"{tl}_yq{i:02d}", s, "f"] for i, s in enumerate(Y)], open(os.path.join(od, f"{tl}_yq.json"), "w"), ensure_ascii=False, indent=0)
    json.dump([[f"{tl}_aq{i:02d}", s, "f"] for i, s in enumerate(A)], open(os.path.join(od, f"{tl}_aq.json"), "w"), ensure_ascii=False, indent=0)
    print(tl, "да/нет", len(set(yn)), "→", len(Y), "| выбор", len(set(alt)), "→", len(A))

if __name__ == "__main__":
    main()
