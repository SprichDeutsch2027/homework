# Sprich-Stimme (24.12): помехи и искажения — DNSMOS P.835 (Microsoft, пакет speechmos; только оценка, в озвучку не входит).
#   python3 tools/voice/g3_mos.py метка=папка …  → медианы: речь (sig), фон (bak), общее (ovrl), p808 (1–5, выше — лучше). Записи от 1 с.
# Меры обучены на оценках слушателей (в основном английская речь): годятся для сравнения голосов на ОДНИХ И ТЕХ ЖЕ записях; живость интонации они прямо не меряют.
import glob, os, sys
import numpy as np, soundfile as sf

def score(p):
    from scipy.signal import resample_poly
    from speechmos import dnsmos
    a, sr = sf.read(p, dtype="float64"); a = a[:, 0] if a.ndim > 1 else a
    if len(a) < sr: return None
    x = resample_poly(a, 16000, sr); x = x / max(1e-9, np.abs(x).max()) * 0.7
    r = dnsmos.run(x.astype(np.float32), 16000); return [r["sig_mos"], r["bak_mos"], r["ovrl_mos"], r["p808_mos"]]

if __name__ == "__main__":
    for arg in sys.argv[1:]:
        lab, d = arg.split("=", 1); R = [s for s in map(score, sorted(glob.glob(os.path.join(d, "**", "??_*.wav"), recursive=True))) if s]
        if R: m = np.median(np.array(R), 0); print(f"{lab}: n {len(R)} | речь {m[0]:.2f} | фон {m[1]:.2f} | общее {m[2]:.2f} | p808 {m[3]:.2f}", flush=True)
