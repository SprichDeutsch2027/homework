# Sprich-Stimme (30.12, отзыв: «английские голоса как будто с лёгким акцентом, неамериканским»): акцент английской речи — модель CommonAccent (Jzuluaga/accent-id-commonaccent_ecapa, MIT, сверено 30.12; 16 акцентов английского).
#   python3 g3_accent.py OUT.json ФАЙЛ_ИЛИ_ПАПКА…     → для каждой записи: самый вероятный акцент и вероятность «us» (американский)
import glob, json, os, sys, torch, numpy as np
from speechbrain.inference.classifiers import EncoderClassifier
import soundfile as sf
from scipy.signal import resample_poly
M = EncoderClassifier.from_hparams(source="Jzuluaga/accent-id-commonaccent_ecapa", savedir=os.path.expanduser("~/.cache/sb_accent"), run_opts={"device": "cpu"})
labs = M.hparams.label_encoder.decode_ndim(list(range(len(M.hparams.label_encoder.ind2lab))))
O = sys.argv[1]; R = json.load(open(O)) if os.path.exists(O) else {}
F = [f for a in sys.argv[2:] for f in (sorted(glob.glob(a + "/*.wav")) if os.path.isdir(a) else [a])]
for f in F:
    if f in R: continue
    x, sr = sf.read(f, dtype="float32"); x = x if x.ndim == 1 else x.mean(1); x = resample_poly(x, 16000, sr).astype("float32")
    out = M.classify_batch(torch.tensor(x)[None]); z = out[0][0].numpy().astype("float64")
    p = np.exp(30 * (z - z.max())); p = p / p.sum(); i = int(p.argmax())      # выход — косинусы (AAM), масштаб 30
    R[f] = dict(cos_us=round(float(z[labs.index("us")]), 3), top=labs[i], p_top=round(float(p[i]), 3), p_us=round(float(p[labs.index("us")]), 3), p_canada=round(float(p[labs.index("canada")]), 3) if "canada" in labs else None)
    json.dump(R, open(O, "w"), indent=0)
print(json.dumps({"/".join(k.split("/")[-2:]): v for k, v in list(R.items())[-len(F):]}, ensure_ascii=False, indent=0)[:3000])
