# Sprich-Stimme (28.12, запуск 19:20): темп A1 (критерий 6) — замедленный образец против v5.
#   python3 tools/voice/g3_a1eval.py OUT.json метка=ШАБЛОН_ПАПОК … [--lehrer 3.7]
#   ПАПКИ — артефакты g3-a1_<метка>_de_* (qwen_cl/ — выбранный дубль, qwen_cl_all/ — все дубли).
# Для каждой записи — признаки g3_human.feats (темп без пауз artic, конец фразы, размах), высота, узнано точно (Whisper turbo).
# Итог по метке: медиана artic выбранных дублей и всех дублей, доля верных, высота; по женскому и мужскому голосу отдельно.
import glob, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from g3_human import load, feats
from faster_whisper import WhisperModel
N = {"8": "acht", "2": "zwei", "3": "drei"}
nrm = lambda t: [N.get(w, w) for w in re.sub(r"[^\w ]", " ", t.lower()).split()]
out = sys.argv[1]; R = json.load(open(out)) if os.path.exists(out) else {}
M = WhisperModel(os.environ.get("WHISPER_MODEL", "large-v3-turbo"), device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "2")))
for spec in [a for a in sys.argv[2:] if "=" in a]:
    lab, pat = spec.split("=", 1)
    for d in sorted(glob.glob(pat)):
        meta = json.load(open(f"{d}/qwen_cl/meta_de.json"))
        for iid, m in meta.items():
            if not isinstance(m, dict) or "text" not in m: continue
            fs = [("best", f"{d}/qwen_cl/{iid}.wav")] + [(os.path.basename(f)[:-4].split("__")[1], f) for f in sorted(glob.glob(f"{d}/qwen_cl_all/{iid}__*.wav"))]
            for tk, f in fs:
                key = f"{lab}/{iid}/{tk}"
                if key in R or not os.path.exists(f): continue
                x = load(f); seg, _ = M.transcribe(x, language="de", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
                ws = [w for s in seg for w in s.words]; heard = " ".join(w.word.strip() for w in ws)
                o = feats(x, "de", m["text"], [[w.word.strip(), w.start, w.end] for w in ws]) or {}
                R[key] = {"lab": lab, "id": iid, "take": tk, "v": m["voice"], "text": m["text"], "heard": heard, "ok": nrm(heard) == nrm(m["text"]),
                          **{k: round(float(o[k]), 3) for k in ("artic", "rate", "end", "rng", "f0", "pause_s") if k in o}}
                print(key, R[key]["ok"], R[key].get("artic"), flush=True)
        json.dump(R, open(out, "w"), ensure_ascii=False, indent=0)
labs = sorted({r["lab"] for r in R.values()})
for v in ("f", "m"):
    for lab in labs:
        B = [r for r in R.values() if r["lab"] == lab and r["v"] == v and r["take"] == "best"]
        A = [r for r in R.values() if r["lab"] == lab and r["v"] == v and r["take"] != "best"]
        md = lambda S, k: round(float(np.median([r[k] for r in S if k in r])), 2) if S else None
        print(f"| {v} | {lab} | выбранный: темп {md(B, 'artic')} · верно {sum(r['ok'] for r in B)}/{len(B)} · конец {md(B, 'end')} · высота {md(B, 'f0')} | все дубли: темп {md(A, 'artic')} · верно {sum(r['ok'] for r in A)}/{len(A)} |")
