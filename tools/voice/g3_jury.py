# Sprich-Stimme (24.12, чат): комиссия — выбор дубля голосованием независимых распознавателей, а не одним-двумя.
#   ALLTAKES=1 в g3_synth.py сохраняет все дубли (<модель>_all/<id>__<n>.wav); здесь их слушают
#     Parakeet TDT 0.6b v3 (NVIDIA, CC-BY 4.0, пакет onnx-asr), wav2vec2 по буквам без языковой модели (DE jonatasgrosman, EN facebook lv60; Apache 2.0) и Whisper small;
#   балл = средняя доля неверных букв по трём + штраф за чужую высоту голоса (g3_guard) + 0,10 за вопрос «да / нет» без подъёма; равные — чище звук (DistillMOS, MIT).
#   Whisper large-v3-turbo в комиссию НЕ входит — им проверяется итог (g3_whisper_check.py).
#   python3 tools/voice/g3_jury.py de|en ВЫХОД ПАПКА_all …   → ВЫХОД/<id>.wav, ВЫХОД/jury_<язык>.json; список id → текст берётся из meta_<язык>.json рядом
import glob, json, os, re, shutil, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from g3_guard import shift, FREE, SLOPE, CAP
CTC = {"de": "jonatasgrosman/wav2vec2-large-xlsr-53-german", "en": "facebook/wav2vec2-large-960h-lv60-self"}
# одинаково звучащее пишут по-разному — это не ошибка голоса
SAME = {"en": [("brandle", "brandl"), ("brandall", "brandl"), ("missus", "mrs"), ("lily", "lilli"), ("okay", "ok"), ("amere", "amir"), ("ameer", "amir"), ("kurt", "curt"), ("tomorrow", "tomorrow")],
        "de": [("günther", "günter"), ("hanna ", "hannah "), ("lilly", "lilli"), ("grüss", "grüß"), ("ciao", "tschau"), ("tchau", "tschau"), ("an mir", "amir"), ("am ihr", "amir"), ("am mir", "amir"), ("a mir", "amir")]}

def nm(s, tl):
    s = " " + re.sub(r"\s+", " ", re.sub(r"[^\wäöüß ]", " ", s.lower().replace("’", "'").replace("'", ""))).strip() + " "
    for a, b in SAME[tl]: s = s.replace(a, b)
    return s.replace(" ", "").replace("ss", "ß") if tl == "de" else s.replace(" ", "")

def cer(r, h):
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        p, d[0] = d[0], i
        for j in range(1, len(h) + 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (r[i - 1] != h[j - 1]))
    return d[-1] / max(1, len(r))

class Jury:
    def __init__(self, tl):
        import onnx_asr, torch
        from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
        from faster_whisper import WhisperModel
        self.tl, self.t = tl, torch
        self.pk = onnx_asr.load_model("nemo-parakeet-tdt-0.6b-v3", quantization="int8")
        self.pr = Wav2Vec2Processor.from_pretrained(CTC[tl]); self.w2 = Wav2Vec2ForCTC.from_pretrained(CTC[tl]).eval()
        self.wh = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", "2")))
    def hear(self, a, sr):
        x = resample_poly(np.asarray(a, np.float32), 16000, sr).astype(np.float32); y = np.pad(x, 8000)
        with self.t.inference_mode(): c = self.pr.decode(self.w2(self.pr(y, sampling_rate=16000, return_tensors="pt").input_values).logits[0].argmax(-1))
        s, _ = self.wh.transcribe(x, language=self.tl, beam_size=5, without_timestamps=True)
        return {"pk": self.pk.recognize(y, sample_rate=16000), "w2": c, "wh": " ".join(q.text for q in s).strip()}
    def score(self, text, a, sr, v):
        from g3_synth import needs_rise, final_rise
        h = self.hear(a, sr); r = nm(text, self.tl); c = {k: round(cer(r, nm(z, self.tl)), 3) for k, z in h.items()}
        s = shift(a, sr, self.tl, v); pen = 0.0 if s is None else min(CAP, SLOPE * max(0.0, abs(s) - FREE))
        rise = 0.10 if len(text.split()) > 2 and needs_rise(self.tl, text) and final_rise(a, sr) < 2.0 else 0.0
        return {"score": round(sum(c.values()) / 3 + pen + rise, 4), "cer": c, "ok": sum(x == 0 for x in c.values()), "shift": None if s is None else round(s, 1), "rise": rise, "heard": h}

def main():
    import torch, distillmos
    tl, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); J = Jury(tl); mos = distillmos.ConvTransformerSQAModel().eval(); rep = {}
    def q(a, sr):
        x = resample_poly(np.asarray(a, np.float32), 16000, sr).astype(np.float32); x = x / max(1e-6, np.abs(x).max()) * 0.7
        with torch.no_grad(): return float(mos(torch.tensor(x)[None]))
    C = {}
    for d in sys.argv[3:]:
        d = d.rstrip("/"); meta = {}
        for m in glob.glob(os.path.join(re.sub(r"_all$", "", d), f"meta_{tl}.json")): meta.update(json.load(open(m)))
        for w in sorted(glob.glob(os.path.join(d, "*.wav"))):
            i = re.sub(r"__\d+$", "", os.path.basename(w)[:-4])
            if i in meta and "text" in meta[i]: C.setdefault(i, (meta[i]["text"], meta[i]["voice"], []))[2].append(w)
    for i, (text, v, ws) in C.items():
        R = []
        for w in ws:
            a, sr = sf.read(w, dtype="float32"); R.append(dict(J.score(text, a, sr, v), file=w))
        lo = min(r["score"] for r in R); T = [r for r in R if r["score"] <= lo + 0.005]
        for r in T: a, sr = sf.read(r["file"], dtype="float32"); r["mos"] = round(q(a, sr), 2)
        b = max(T, key=lambda r: r["mos"]); shutil.copy(b["file"], os.path.join(out, i + ".wav")); rep[i] = dict(b, text=text, voice=v, n=len(ws), all=[r["score"] for r in R])
        print(i, "|", text[:50], "|", b["ok"], "из 3 |", b["score"], "| сдвиг", b["shift"], "| mos", b["mos"], "|", sorted(r["score"] for r in R)[:3], "…", max(r["score"] for r in R), "|", b["heard"] if b["ok"] < 3 else "", flush=True)
        json.dump(rep, open(os.path.join(out, f"jury_{tl}.json"), "w"), ensure_ascii=False, indent=0)

if __name__ == "__main__":
    main()
