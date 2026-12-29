# Sprich-Stimme (29.12): чёткость согласных без эталона. python3 g3_cons.py метка=папка_или_шаблон …   (сравнивать только одни и те же фразы)
#   фронт — как резко вступают согласные (подъём верхов 4–10 кГц за 8 мс, 95-й перцентиль, дБ; больше — чётче);
#   грязь — верха 4–10 кГц в гласных против согласных (дБ; ниже — чище: шипит только там, где надо); верх — 8–11,5 кГц против 4–8 в согласных (дБ);
#   DNSMOS: речь / фон / общее (1–5)
import glob, os, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly, butter, sosfiltfilt
def load(p):
    a, sr = sf.read(p, dtype="float64"); a = a if a.ndim == 1 else a.mean(1); g = np.gcd(24000, sr); return resample_poly(a, 24000 // g, sr // g)
def env(x, lo, hi, n=48): y = sosfiltfilt(butter(4, [lo, hi], "band", fs=24000, output="sos"), x); m = len(y) // n * n; return 10 * np.log10((y[:m].reshape(-1, n) ** 2).mean(1) + 1e-10)      # шаг 2 мс
def cons(x):
    x = x / (np.sqrt((x ** 2).mean()) + 1e-9) * .1; H, L, T = env(x, 4000, 10000), env(x, 100, 2000), env(x, 8000, 11500); S = lambda v: np.convolve(v, np.ones(5) / 5, "same")
    h, l = S(H), S(L); act = np.maximum(h, l) > np.maximum(h, l).max() - 35; fr, vo = act & (h > l + 3), act & (l > h + 15) & (l > l.max() - 15)
    r = H[4:] - H[:-4]; r = r[H[4:] > np.percentile(H[act], 60)]; M = env(x, 4000, 8000)
    return [np.percentile(r, 95), np.median(H[vo]) - np.median(H[fr]) if fr.sum() > 10 and vo.any() else np.nan, np.median(T[fr] - M[fr]) if fr.sum() > 10 else np.nan]
def mos(x):
    from speechmos import dnsmos
    y = resample_poly(x, 2, 3); y = (y / np.abs(y).max() * .7).astype(np.float32)
    if len(y) < 16000: return [np.nan] * 3
    r = dnsmos.run(y, 16000); return [r["sig_mos"], r["bak_mos"], r["ovrl_mos"]]
if __name__ == "__main__":
    for a in sys.argv[1:]:
        k, d = a.split("=", 1); F = sorted(glob.glob(os.path.join(d, "*.wav")) + glob.glob(os.path.join(d, "*.mp3")) if os.path.isdir(d) else glob.glob(d)); R = np.array([cons(x) + mos(x) for x in map(load, F)])
        m = np.nanmedian(R, 0); print(f"{k:14s} n {len(F):3d} | фронт {m[0]:5.1f} | грязь {m[1]:6.1f} | верх {m[2]:6.1f} | речь {m[3]:.2f} фон {m[4]:.2f} общее {m[5]:.2f}", flush=True)
