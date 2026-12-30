# Sprich-Stimme (30.12): образец для режима «образец с текстом» из выбранного дубля — g3_ref/<ПАПКА>/ref_<язык>_<f|m>.wav + .txt (текст дубля). Источник и лицензию дописать в g3_ref/README.md.
#   python3 g3_mkref.py ПАПКА язык f|m ДУБЛЬ.wav "текст"      (или ТЕКСТ = путь к design_<КЛЮЧ>.json — тогда берётся его text)
import json, os, sys, numpy as np, soundfile as sf
d, tl, g, w, t = sys.argv[1:6]
if t.endswith(".json"): t = json.load(open(t))["text"]
a, sr = sf.read(w, dtype="float32"); n = sr // 100; e = 20 * np.log10(np.sqrt((a[:len(a) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-6); on = np.flatnonzero(e > e.max() - 40)
a = a[max(0, on[0] - 3) * n:(on[-1] + 6) * n]; os.makedirs(d, exist_ok=True); sf.write(f"{d}/ref_{tl}_{g}.wav", a, sr, subtype="PCM_24"); open(f"{d}/ref_{tl}_{g}.txt", "w").write(t.strip())
print(d, tl, g, round(len(a) / sr, 2), "с", t[:60])
