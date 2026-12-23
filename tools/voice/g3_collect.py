# Sprich-Stimme, Г3+ (24.12): собрать записи нескольких проб Actions в одну папку для сравнения (g3_check.py, g3_whisper_check.py, g3_pair.py).
#   python3 tools/voice/g3_collect.py OUT de judge=51446648550:g3-judge_de_* nodot=51373829493:g3-hold_de_* [--words] [--site]
#     → OUT/<метка>/<id>.wav + meta_<язык>.json (части g3-…_0, _1 … сливаются; --words — только отдельные слова _bw)
#     --site — OUT/site/: нынешние mp3 сайта для тех же записей (из main через raw.githubusercontent.com; как g3_bench.py site, но без копии words/)
# Нужен gh (в Actions — GH_TOKEN = github.token, permissions: actions: read).
import glob, json, os, subprocess, sys, tempfile, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
RAW = "https://raw.githubusercontent.com/SprichDeutsch2027/homework/main/"
REPO = "SprichDeutsch2027/homework"

def main():
    a = sys.argv[1:]; out, tl = a[0], a[1]; words = "--words" in a; site = "--site" in a
    sets = [x for x in a[2:] if "=" in x]; allm = {}
    for s in sets:
        label, _, src = s.partition("="); run, _, pat = src.partition(":")
        tmp = tempfile.mkdtemp()
        subprocess.run(["gh", "run", "download", run, "-R", REPO, "-p", pat, "-D", tmp], check=True)
        od = os.path.join(out, label); os.makedirs(od, exist_ok=True); M = {}
        for mp in sorted(glob.glob(os.path.join(tmp, "*", "qwen_cl", f"meta_{tl}.json"))):
            d = os.path.dirname(mp)
            for k, v in json.load(open(mp)).items():
                if k.startswith("_") or not isinstance(v, dict) or "text" not in v: continue
                if words and "_bw" not in k: continue
                if not os.path.exists(os.path.join(d, k + ".wav")): continue
                os.replace(os.path.join(d, k + ".wav"), os.path.join(od, k + ".wav")); M[k] = v
        json.dump(M, open(os.path.join(od, f"meta_{tl}.json"), "w"), ensure_ascii=False, indent=0); allm.update(M)
        print(label, len(M), "записей", flush=True)
    if site:
        from lex import cyrb53, vkey
        idx = json.load(urllib.request.urlopen(RAW + f"words/audio/{tl}/index.json"))
        od = os.path.join(out, "site"); os.makedirs(od, exist_ok=True); meta = {}
        for iid, v in sorted(allm.items()):
            k = vkey(v["text"]); cand = ([f"words/audio/{tl}/{v['voice']}/{idx[k]}.mp3"] if k in idx else []) + [f"words/audio/{tl}/lex/{cyrb53(k)}.mp3"]
            for rel in cand:
                try: data = urllib.request.urlopen(RAW + rel).read()
                except Exception: continue
                with tempfile.NamedTemporaryFile(suffix=".mp3") as f:
                    f.write(data); f.flush()
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f.name, "-ac", "1", "-ar", "24000", os.path.join(od, iid + ".wav")], check=True)
                meta[iid] = {"text": v["text"], "voice": v["voice"], "audio_s": 0, "file": rel}; break
        json.dump(meta, open(os.path.join(od, f"meta_{tl}.json"), "w"), ensure_ascii=False, indent=0)
        print("site", len(meta), "из", len(allm))

if __name__ == "__main__":
    main()
