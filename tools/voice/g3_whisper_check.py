# Sprich-Stimme, Г3+: независимая проверка (не тем распознавателем, которым выбираются дубли) — Whisper small слушает запись и пишет текст.
#   слова — id вида _w…, _bw…, _t<N>w… (слова темы); по записям — OUT/g3_whisper.json
#   python3 tools/voice/g3_whisper_check.py OUT [модели через запятую]   → доля слов, узнанных точно, и WER фраз по моделям (OUT/<модель>/meta_*.json)
import json, os, re, sys, difflib
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
norm = lambda s: re.sub(r"[^\wäöüß' ]", " ", s.lower()).split()

def wer(r, h):
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        p, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (r[i - 1] != h[j - 1]))
    return d[len(h)] / max(1, len(r))

def main():
    out = sys.argv[1]; models = sys.argv[2].split(",") if len(sys.argv) > 2 else sorted(os.listdir(out))
    m = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "2"))); res = {}; rows = []   # 24.12: WHISPER_MODEL=large-v3-turbo — оценка дублей, выбранных Whisper small (JUDGE2)
    for md in models:
        for tl in ("de", "en"):
            mp = os.path.join(out, md, f"meta_{tl}.json")
            if not os.path.exists(mp): continue
            meta = json.load(open(mp)); W, P = [], []
            for k, v in meta.items():
                if k.startswith("_") or "text" not in v: continue
                a, sr = sf.read(os.path.join(out, md, k + ".wav"), dtype="float32")
                a = resample_poly(a, 16000, sr).astype(np.float32) if sr != 16000 else a
                segs, _ = m.transcribe(a, language=tl, beam_size=5, without_timestamps=True, vad_filter=False,
                                       initial_prompt=None)
                h = " ".join(s.text for s in segs); r = v["text"]
                if re.search(r"_(b|t\d+)?w\d", k): W.append(int(" ".join(norm(h)) == " ".join(norm(r)))); rows.append({"model": md, "id": k, "text": r, "heard": h.strip(), "ok": W[-1]})
                else: P.append(wer(norm(r), norm(h))); rows.append({"model": md, "id": k, "text": r, "heard": h.strip(), "wer": round(P[-1], 3)})
            res[(md, tl)] = (sum(W), len(W), float(np.mean(P)))
            print(f"| {md} | {tl} | слова узнаны точно {sum(W)}/{len(W)} | WER фраз {np.mean(P):.3f} |", flush=True)
    json.dump(rows, open(os.path.join(out, "g3_whisper" + ("" if os.environ.get("WHISPER_MODEL", "small") == "small" else "_" + os.environ["WHISPER_MODEL"]) + ".json"), "w"), ensure_ascii=False, indent=0)      # 23.12: по записям — для разбора расхождений

if __name__ == "__main__":
    main()
