# Чувства, шаг 2: v5 против образцов настроения на диалогах начитки. python3 emo_eval.py ROOT REFDIR OUT.json
import json, os, re, sys, glob
import numpy as np, soundfile as sf, parselmouth, torch
from faster_whisper import WhisperModel
from scipy.signal import resample_poly
from speechbrain.inference.speaker import EncoderClassifier
root, refd, outp = sys.argv[1:4]
norm = lambda s: re.sub(r"[^\wäöüß ]", " ", s.lower()).split()
syl = lambda s: len(re.findall(r"[aeiouäöüy]+", s.lower()))
W = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=2)
E = EncoderClassifier.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb", savedir=os.path.expanduser("~/.cache/sb_ecapa"), run_opts={"device": "cpu"})
def emb(a, sr):
    b = resample_poly(a, 16000, sr).astype(np.float32); v = E.encode_batch(torch.tensor(b)[None]).squeeze().numpy(); return v / np.linalg.norm(v)
REF = {g: emb(*sf.read(f"{refd}/ref_de_{g}.wav", dtype="float32")) for g in "fm"}
def feat(f, text, g):
    a, sr = sf.read(f, dtype="float32"); snd = parselmouth.Sound(a.astype(np.float64), sr)
    p = snd.to_pitch(time_step=.01, pitch_floor=60, pitch_ceiling=450).selected_array["frequency"]; pv = p[p > 0]
    ii = snd.to_intensity(time_step=.01).values[0]; span = max(.3, float((ii > ii.max() - 25).sum()) * .01)      # время речи без пауз
    st = 12 * np.log2(pv / np.median(pv)); end = float(np.median(st[-12:]) - np.median(st)) if len(st) > 20 else 0.
    segs, _ = W.transcribe(resample_poly(a, 16000, sr).astype(np.float32), language="de", beam_size=5, without_timestamps=True); h = " ".join(s.text for s in segs).strip()
    return dict(tempo=syl(text) / max(span, .3), f0=float(np.median(pv)), rng=float(np.percentile(st, 95) - np.percentile(st, 5)), end=end, ok=norm(h) == norm(text), heard=h, spk=float(emb(a, sr) @ REF[g]))
R = {}
for d in sorted(glob.glob(f"{root}/emo2_*")):
    name = os.path.basename(d); g = name[-1]; meta = json.load(open(f"{d}/qwen_cl/meta_de.json"))
    for k, v in meta.items():
        if k.startswith("_"): continue
        R[f"{name}|{k}"] = dict(feat(f"{d}/qwen_cl/{k}.wav", v["text"], g), text=v["text"]); print(name, k, {q: round(R[f"{name}|{k}"][q], 2) for q in ("tempo", "f0", "rng", "end", "spk")}, R[f"{name}|{k}"]["ok"], flush=True)
json.dump(R, open(outp, "w"), ensure_ascii=False, indent=1)
