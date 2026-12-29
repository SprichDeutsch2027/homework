# Sprich-Stimme (29.12): живость по мелким признакам (g3_micro.py, А1–А5).
#   vivid(x, sr) — А1 «громче → звонче»: на громких местах верха (1–4 кГц и выше) чуть сильнее, на тихих чуть мягче (как у человека от силы голоса); согласные и паузы не трогает.
#   score(r, sex) — расстояние дубля до живых чтецов по А1–А5 (меньше — ближе); нормы — люди Tatoeba DE, 95 фраз (median, половина межквартильного размаха).
import numpy as np
NORM = {"effort": (.21, .20), "lift": (.21, .19), "glide": (28.2, 1.9), "jit": (2.41, .41), "creak": (.16, .11), "shim": (1.12, .13)}
def score(r, sex):
    s = 0.
    for k, side in (("effort", -1), ("lift", 1), ("glide", -1)) + ((("jit", 1), ("creak", 1)) if sex == "m" else (("creak", 1),)):      # side: плохо только в эту сторону
        m, d = NORM[k]; s += min(4., max(0., side * (r[k] - m) / d)) ** 2 if np.isfinite(r[k]) else 1.
    return float(np.sqrt(s))
def vivid(x, sr, k=.22, cap=4.):
    import parselmouth
    from scipy.signal import stft, istft
    from scipy.ndimage import gaussian_filter1d
    x = np.asarray(x, float); n, h = (1024, 256) if sr > 30000 else (720, 180); f, t, Z = stft(x, sr, nperseg=n, noverlap=n - h); L = 10 * np.log10((np.abs(Z) ** 2).sum(0) + 1e-10)
    P = parselmouth.Sound(x, sr).to_pitch_ac(time_step=.005, pitch_floor=65, pitch_ceiling=450); v = np.interp(t, P.xs(), (P.selected_array["frequency"] > 0).astype(float)); on = (v > .8) & (L > L.max() - 30)
    if on.sum() < 10: return x.astype(np.float32)
    g = np.where(on, np.clip(k * (gaussian_filter1d(L, 2) - np.median(L[on])), -cap, cap), 0.); g = gaussian_filter1d(g, .015 * sr / h)      # края плавно, ≈ 15 мс
    w = np.interp(np.log2(np.maximum(f, 1)), np.log2([700, 1400, 5000, 8000]), [0, 1, 1, .5])[:, None]; _, y = istft(Z * 10 ** (g[None] * w / 20), sr, nperseg=n, noverlap=n - h); return y[:len(x)].astype(np.float32)
