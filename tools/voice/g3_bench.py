# Sprich-Stimme, Г3+: замер скорости и качества клона Qwen3-TTS на случайных словах и фразах сайта — чтобы оценить перезапись словаря и тем.
#   python3 tools/voice/g3_bench.py list de 40 8 OUT.json   → 40 случайных слов A1–B2 словаря + 8 фраз тем (texts_de.json) → [[id, текст, f|m], …]
#   python3 tools/voice/g3_bench.py site LIST.json DIR       → DIR/site/: нынешние mp3 сайта для тех же слов и фраз (wav 24 кГц + meta) — для g3_check.py «было → стало»
#   python3 tools/voice/g3_bench.py summary DIR             → итог: секунды синтеза на слово / на фразу, повторы из-за хвоста, обрезки, оценка всей перезаписи
# Озвучка — g3_synth.py qwen_cl <язык> OUT --list OUT.json (так работает .github/workflows/voice-g3.yml в ветке voice-check).
import glob, json, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "..", "..", "words")
SIZE = {"de": {"lex": 9038, "f": 2446, "m": 2446}, "en": {"lex": 7597, "f": 2096, "m": 2096}}   # записей сейчас на сайте (HANDOFF 21.12–22.12)

def make(tl, nw, np_, out):
    rnd = random.Random(int(os.environ.get("SEED", "2312")))      # другой SEED — свежие слова (не те, на которых подбирали образцы)
    L = json.load(open(os.path.join(W, "data", "read", f"{tl}.json")))["L"]
    words = sorted({e[0] for e in L if e[1] in ("A1", "A2", "B1", "B2") and (e[2] or e[3]) and re.fullmatch(r"[^\d\s]{2,30}", e[0])})
    T = json.load(open(os.path.join(HERE, f"texts_{tl}.json")))
    phr = sorted({v for v in T.values() if len(v.split()) >= 5})
    items = [[f"{tl}_bw{i:03d}", w, "f" if i % 2 else "m"] for i, w in enumerate(rnd.sample(words, nw))]
    items += [[f"{tl}_bp{i:02d}", t, "f" if i % 2 else "m"] for i, t in enumerate(rnd.sample(phr, np_))]
    json.dump(items, open(out, "w"), ensure_ascii=False, indent=0); print(tl, len(items), "→", out)

def summary(d):
    rows = []
    for mp in glob.glob(os.path.join(d, "**", "meta_*.json"), recursive=True):
        tl = os.path.basename(mp)[5:7]; m = json.load(open(mp))
        W_ = [v for k, v in m.items() if "_bw" in k and "synth_s" in v]; P = [v for k, v in m.items() if "_bp" in k and "synth_s" in v]
        if not W_: continue
        sw = sum(v["synth_s"] for v in W_) / len(W_); sp = sum(v["synth_s"] for v in P) / max(1, len(P))
        rt = sum(v["synth_s"] for v in W_ + P) / max(1e-9, sum(v["audio_s"] for v in W_ + P))
        rep = sum(v.get("tries", 1) > 1 for v in W_ + P); cut = sum("cut" in v for v in W_ + P)
        s = SIZE[tl]; hours = (s["lex"] * sw + (s["f"] + s["m"]) * sp) / 3600
        rows.append(f"| {tl} | {len(W_)} | {sw:.1f} | {len(P)} | {sp:.1f} | {rt:.1f} | {rep} | {cut} | {hours:.0f} ч | {hours / 20:.1f} ч |")
    head = ["| язык | слов | с на слово | фраз | с на фразу | с синтеза на 1 с звука | повторов из-за хвоста | обрезано | вся перезапись на 1 машине | на 20 машинах |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    print("\n".join(head + sorted(rows)))

def site(lst, d):
    """нынешние записи сайта: слова — words/audio/<язык>/lex/<cyrb53>.mp3 (или f/m тем), фразы — f/m тем по index.json."""
    import subprocess
    sys.path.insert(0, HERE)
    from lex import cyrb53, vkey
    items = json.load(open(lst)); tl = items[0][0][:2]
    idx = json.load(open(os.path.join(W, "audio", tl, "index.json")))
    od = os.path.join(d, "site"); os.makedirs(od, exist_ok=True); meta = {}
    for it in items:
        iid, text, v = it[:3]; k = vkey(text); cand = [os.path.join(W, "audio", tl, v, idx[k] + ".mp3")] if k in idx else []
        cand.append(os.path.join(W, "audio", tl, "lex", cyrb53(k) + ".mp3"))
        f = next((c for c in cand if os.path.exists(c)), None)
        if not f: continue
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-ac", "1", "-ar", "24000", os.path.join(od, iid + ".wav")], check=True)
        meta[iid] = {"text": text, "voice": v, "audio_s": 0, "file": os.path.relpath(f, os.path.join(W, ".."))}
    mp = os.path.join(od, f"meta_{tl}.json"); old = json.load(open(mp)) if os.path.exists(mp) else {}
    old.update(meta); json.dump(old, open(mp, "w"), ensure_ascii=False, indent=0); print(tl, "записей сайта:", len(meta), "из", len(items))

if __name__ == "__main__":
    if sys.argv[1] == "site": site(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "list": make(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    else: summary(sys.argv[2])
