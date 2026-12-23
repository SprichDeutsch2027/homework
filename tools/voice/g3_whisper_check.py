# Sprich-Stimme, Г3+: независимая проверка (не тем распознавателем, которым выбираются дубли) — Whisper small слушает запись и пишет текст.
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
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2); res = {}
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
                if "_w" in k or "_bw" in k: W.append(int(" ".join(norm(h)) == " ".join(norm(r))))
                else: P.append(wer(norm(r), norm(h)))
            res[(md, tl)] = (sum(W), len(W), float(np.mean(P)))
            print(f"| {md} | {tl} | слова узнаны точно {sum(W)}/{len(W)} | WER фраз {np.mean(P):.3f} |", flush=True)

if __name__ == "__main__":
    main()
