# Свой «мягкий» способ: приглушить верха 4–11 кГц только там, где звучит гласная (согласные не трогаем). python3 dehiss.py IN.wav OUT.wav [цель=-24] [предел=10]
import sys, numpy as np, soundfile as sf
from scipy.signal import stft, istft
from scipy.ndimage import uniform_filter1d, maximum_filter1d
def dehiss(x, sr, goal=-24., cap=10.):
    n = 512; h = 64 if sr <= 24000 else 128; n = n if sr <= 24000 else 1024
    f, t, Z = stft(x, sr, nperseg=n, noverlap=n - h); P = np.abs(Z) ** 2
    H = 10 * np.log10(P[f >= 4000].sum(0) + 1e-10); L = 10 * np.log10(P[(f >= 100) & (f < 2000)].sum(0) + 1e-10); act = np.maximum(H, L).max() - 40
    c = H[(H > L + 3) & (H > act)]
    if len(c) < 10: return x
    want = np.median(c) + goal; g = np.where((L > H + 10) & (L > act), np.clip(want - H, -cap, 0), 0)
    g = uniform_filter1d(maximum_filter1d(g, max(1, int(.012 * sr / h))), max(1, int(.012 * sr / h)))      # рядом с согласной не приглушать, края плавно
    w = np.clip((f - 3000) / 1500, 0, 1)[:, None]; _, y = istft(Z * 10 ** (g[None] * w / 20), sr, nperseg=n, noverlap=n - h); return y[:len(x)].astype(np.float32)
if __name__ == "__main__":
    a, sr = sf.read(sys.argv[1], dtype="float32"); sf.write(sys.argv[2], dehiss(a, sr, *map(float, sys.argv[3:])), sr)
