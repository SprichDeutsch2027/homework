# Sprich-Stimme: проверка ЗВУЧАНИЯ (24.12, по отзыву преподавателя). Распознаватели слушают только до 8 кГц и только «верно ли слово» — глухоту, эхо и медлительность они не видят.
#   python3 tools/voice/g3_sound.py метка=папка …  → по меткам, медианы: верха 8,2–11,5 кГц (дБ от всего; сайт ≈ −24, глухой образец MLS ≈ −60), HNR и CPPS (чистота тона; эхо их снижает),
#   темп (слогов в секунду по тексту), размах мелодики (полутоны). Фразы от 4 слов.
import glob, json, os, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

def measure(p, text, tl):
    import parselmouth
    from parselmouth.praat import call
    from scipy.signal import welch, resample_poly
    import g3_prosody as gp
    from g3_pair import syl
    a, sr = sf.read(p, dtype="float64"); a = a[:, 0] if a.ndim > 1 else a
    f, q = welch(a, sr, nperseg=1024); hi = 10 * np.log10(q[(f >= 8200) & (f < 11500)].sum() / q[f > 100].sum() + 1e-15)
    s = parselmouth.Sound(a, sampling_frequency=sr); h = s.to_harmonicity_cc(time_step=0.01, minimum_pitch=75).values; h = float(np.median(h[h > -100]))
    c = call(call(s, "To PowerCepstrogram", 60, 0.01, 5000, 50), "Get CPPS", False, 0.02, 0.0005, 60, 330, 0.05, "Parabolic", 0.001, 0.05, "Straight", "Robust")
    g = gp.analyse(resample_poly(a, 16000, sr)); r = float(np.median([x["rng"] for x in g["phrases"]])) if g and g["phrases"] else np.nan; z = float(np.median([x["f0"] for x in g["phrases"]])) if g and g["phrases"] else np.nan
    return hi, h, c, syl(text, tl) / (g["speech"] if g else len(a) / sr), r, z

if __name__ == "__main__":
    for arg in sys.argv[1:]:
        lab, d = arg.split("=", 1); R = []
        for mf in glob.glob(os.path.join(d, "**", "meta_*.json"), recursive=True):
            tl = mf[-7:-5]
            for k, v in json.load(open(mf)).items():
                w = os.path.join(os.path.dirname(mf), k + ".wav")
                if k[0] == "_" or "text" not in v or len(v["text"].split()) < 4 or not os.path.exists(w): continue
                R.append(measure(w, v["text"], tl))
        if R:
            m = np.nanmedian(np.array(R), 0); print(f"{lab}: n {len(R)} | верха {m[0]:.0f} дБ | HNR {m[1]:.1f} | CPPS {m[2]:.1f} | темп {m[3]:.1f} сл/с | размах {m[4]:.1f} пт | высота {m[5]:.0f} Гц", flush=True)
