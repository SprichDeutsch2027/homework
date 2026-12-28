# Sprich-Stimme, Г4 (28.12, решение преподавателя: «можно учить движок на открытых наборах записей настоящих людей»): живые фразы многих чтецов → учебный набор для g3_ft.py (MODE=sft).
#   python3 tools/voice/g3_people.py build OUT.json WORKDIR de m|f|all [N]     только GitHub Actions; записи людей в хранилище и артефакты не кладутся — наружу выходят веса и сводка
# Источник DE: CML-TTS (Oliveira и др. 2023, SLR146; CC BY 4.0; чтение LibriVox, 24 кГц, тексты с пунктуацией) — https://huggingface.co/datasets/ylacombe/cml-tts. HUI-Audio-Corpus (CC0) был бы ещё чище (44 кГц), но его сервер 28.12 не отвечал.
# Голос сайта не копирует чтецов: образец каждой фразы — другая фраза того же человека, поэтому надстройка учит манере, а тембр берётся из образца (в синтезе — наш g3_ref/v6).
import collections, glob, io, json, os, random, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SRC = {"de": ("ylacombe/cml-tts", ("german/dev-", "german/test-"), "german/train-", "text"),
       "en": ("mythicinfinity/libritts_r", ("data/dev.clean/", "data/test.clean/"), "data/train.clean.100/", "text_normalized")}      # EN: LibriTTS-R (Koizumi и др. 2023, SLR141; CC BY 4.0; 24 кГц) — https://huggingface.co/datasets/mythicinfinity/libritts_r
PER, CAND, MINSPK = 14, 36, int(os.environ.get("MINSPK", 30))      # фраз на чтеца в наборе; кандидатов на чтеца; сколько чтецов нужно

def f0med(x):
    import parselmouth
    f = parselmouth.Sound(x.astype(float), 24000).to_pitch_ac(time_step=.02, pitch_floor=65, pitch_ceiling=400).selected_array["frequency"]; f = f[f > 0]; return float(np.median(f)) if len(f) > 20 else 0

def build(out, wd, tl, g, n="450"):
    import pyarrow.parquet as pq, soundfile as sf
    from huggingface_hub import HfApi, hf_hub_download
    random.seed(28); os.makedirs(wd, exist_ok=True); (REPO, EV, TR, TX) = SRC[tl]; A = HfApi().list_repo_files(REPO, repo_type="dataset")
    tr = sorted(f for f in A if f.startswith(TR)); random.shuffle(tr); files = sorted(f for f in A if f.startswith(EV)) + tr[:int(os.environ.get("SHARDS", 40))]
    S, F0 = collections.defaultdict(list), {}
    good = lambda k: g == "all" or (F0[k] < 150 if g == "m" else F0[k] >= 165)
    for nf, f in enumerate(files):
        ok = [k for k in S if len(S[k]) >= 12 and k in F0 and good(k)]
        if len(ok) >= MINSPK: break
        p = hf_hub_download(REPO, f, repo_type="dataset", local_dir=os.path.join(wd, "dl")); pf = pq.ParquetFile(p)
        for rg in range(pf.num_row_groups):
            m = pf.read_row_group(rg, columns=[c for c in (TX, "duration", "speaker_id", "levenshtein") if c in pf.schema_arrow.names]).to_pylist()
            for z in m: z["text"] = (z[TX] or "").strip(); z.setdefault("duration", 4); z.setdefault("levenshtein", 1)      # нет поля — длину проверим по звуку
            keep = [i for i, r in enumerate(m) if 1.8 <= r["duration"] <= 9 and (r["levenshtein"] or 0) >= .9 and len(S[r["speaker_id"]]) < CAND and 3 <= len(r["text"].split()) <= 20 and re.fullmatch(r"[A-ZÄÖÜ][A-Za-zÄÖÜäöüß ,:;’'-]+[.?!]", r["text"].strip())]
            if not keep: continue
            au = pf.read_row_group(rg, columns=["audio"]).column("audio")
            for i in keep:
                r = m[i]; k = r["speaker_id"]
                if len(S[k]) >= CAND: continue
                x, sr = sf.read(io.BytesIO(au[i].as_py()["bytes"]), dtype="float32"); x = x if x.ndim == 1 else x.mean(1)
                if sr != 24000 or not 1.8 <= len(x) / sr <= 9 or np.abs(x).max() < .02: continue
                w = os.path.join(wd, f"{k}_{len(S[k]):03d}.wav"); sf.write(w, x, sr); S[k].append((w, r["text"].strip(), r["duration"]))
                if k not in F0 and len(S[k]) == 3: F0[k] = float(np.median([f0med(sf.read(z[0], dtype="float32")[0]) for z in S[k]]))
        os.remove(p); print(nf + 1, "из", len(files), f, "чтецов", len(S), "нужных", len([k for k in S if len(S[k]) >= 12 and k in F0 and good(k)]), flush=True)
    K = [k for k in S if len(S[k]) >= 8 and k in F0 and good(k)]; I = [{"id": os.path.basename(w)[:-4], "tl": tl, "text": t, "src": w, "who": str(k)} for k in K for w, t, _ in S[k]]
    print("чтецов", len(K), "кандидатов", len(I), "высота", sorted(round(F0[k]) for k in K), flush=True)
    json.dump(I, open(os.path.join(wd, "items.json"), "w"), ensure_ascii=False); subprocess.run([sys.executable, os.path.join(HERE, "g3_human.py"), "feats", os.path.join(wd, "items.json"), os.path.join(wd, "feats.json")], check=True, stdout=subprocess.DEVNULL)
    from g3_hsel import dist, NORMS; from g3_whisper_check import norm, wer; from g3_mos import score
    N, R, src, C = json.load(open(NORMS))[tl], json.load(open(os.path.join(wd, "feats.json"))), {i["id"]: i for i in I}, collections.defaultdict(list)
    st = collections.Counter()
    for i, r in R.items():
        st["всего"] += 1; f = r["f"]
        if wer(norm(r["text"]), norm(r["heard"])) > .1: st["слова"] += 1; continue
        try: q = score(src[i]["src"]); q = float((list(q.values()) if isinstance(q, dict) else list(q))[2])
        except Exception: q = 0
        if q < 2.8: st["шум"] += 1; continue
        C[src[i]["who"]].append((dist(f, r["text"], N), i, q, f))
    D = []
    for k, L in C.items():
        refs = [i for _, i, q, f in sorted(L, key=lambda z: -z[2]) if 2.8 <= f["dur"] <= 8.5][:4]
        if len(L) < 4 or len(refs) < 2: st["мало у чтеца"] += len(L); continue
        for d, i, q, f in sorted(L, key=lambda z: z[0])[:PER]:
            if d > 1.0 or f["end"] < -7.5 and src[i]["text"][-1] == ".": st["не живое"] += 1; continue      # далеко от живой речи Tatoeba или «роняет» конец
            ref = random.choice([z for z in refs if z != i]); D.append({"more": [], "id": i, "tl": tl, "g": g if g != "all" else "m", "spk": k, "text": src[i]["text"], "said": src[i]["text"], "good": src[i]["src"], "bad": None, "ref": src[ref]["src"], "ref_text": src[ref]["text"], "d": [round(d, 3)], "end": f["end"], "rate": f["rate"], "mos": round(q, 2)})
    random.shuffle(D); D = D[:int(n)]; json.dump(D, open(out, "w"), ensure_ascii=False, indent=0); md = lambda q: round(float(np.median([x[q] for x in D])), 2)
    print("НАБОР", len(D), "фраз, чтецов", len({x["spk"] for x in D}), "| отсев", dict(st), "| расстояние", round(float(np.median([x["d"][0] for x in D])), 2), "конец", md("end"), "темп", md("rate"), "чистота", md("mos"), "| знаки", dict(collections.Counter(x["text"][-1] for x in D)), flush=True)

if __name__ == "__main__": globals()[sys.argv[1]](*sys.argv[2:])
