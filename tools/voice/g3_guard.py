# Sprich-Stimme (24.12, чат 14:23): два сторожа, которых не было у выбора дублей.
# 1) ПОСТОЯНСТВО ГОЛОСА — voice_pen(): распознаватели проверяют «то ли слово», но не «тот ли голос». В теме 1 EN один и тот же мужчина говорил на 98 Гц и через реплику на 241 Гц,
#    женское «hi» — 377 Гц, «thank you» — 142 Гц. Штраф — за медиану высоты дальше FREE полутонов от цели голоса (как PER: 0,04 за полутон сверх FREE, не больше 0,5).
#    Цель — медиана голоса v5 на теме 1 (женские ≈ дикторы 200 Гц, мужские ≈ 122 Гц), не образец: образец DE ж читает выше (257 Гц).
# 2) РОВНАЯ ГРОМКОСТЬ — level(): loudnorm на записях короче 3 с упирается в один громкий пик и оставляет запись тихой («sich verabschieden» −24,6 дБ при норме −18).
#    Здесь: громкость речи (без пауз) → −18 дБ, пики выше −2 дБ — мягкий ограничитель с упреждением 2 мс.
#   python3 tools/voice/g3_guard.py ПАПКА   → разброс высоты и громкости по meta_*.json
import glob, json, os, sys
import numpy as np
TARGET = {"de_f": 200.0, "de_m": 122.0, "en_f": 195.0, "en_m": 122.0}
FREE, SLOPE, CAP = 3.5, 0.04, 0.5

def f0_med(a, sr):
    import parselmouth
    p = parselmouth.Sound(np.asarray(a, np.float64), sampling_frequency=sr).to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=450).selected_array["frequency"]
    p = p[p > 0]; return float(np.median(p)) if len(p) >= 12 else None

def shift(a, sr, tl, v):
    """на сколько полутонов запись выше (+) или ниже (−) своего голоса; None — звонких звуков слишком мало"""
    f = f0_med(a, sr); return None if f is None else 12 * np.log2(f / TARGET[f"{tl}_{v}"])

def voice_pen(a, sr, tl, v):
    s = shift(a, sr, tl, v); return 0.0 if s is None else min(CAP, SLOPE * max(0.0, abs(s) - FREE))

def loud(a, sr):
    n = max(1, int(sr * 0.02)); e = np.sqrt(np.convolve(np.asarray(a, np.float64) ** 2, np.ones(n) / n, "same")); v = e > max(e.max() * 10 ** (-35 / 20), 1e-4)
    return 20 * np.log10(np.sqrt((np.asarray(a, np.float64)[v] ** 2).mean()) + 1e-12)

def limit(x, sr, ceil):
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = np.minimum(1.0, ceil / np.maximum(np.abs(x), 1e-9)); w = 2 * int(sr * 0.002) + 1
    return x * np.minimum(uniform_filter1d(minimum_filter1d(g, w), w), 1.0)

def level(a, sr, target=-18.0, ceil_db=-2.0):
    x = np.asarray(a, np.float64); x = x - x.mean(); c = 10 ** (ceil_db / 20)
    for _ in range(3): x = limit(x * 10 ** ((target - loud(x, sr)) / 20), sr, c)
    return x.astype(np.float32)

if __name__ == "__main__":
    import soundfile as sf
    G = {}
    for m in glob.glob(os.path.join(sys.argv[1], "**", "meta_*.json"), recursive=True):
        tl = m[-7:-5]
        for k, o in json.load(open(m)).items():
            w = os.path.join(os.path.dirname(m), k + ".wav")
            if k[0] == "_" or "text" not in o or not os.path.exists(w): continue
            a, sr = sf.read(w); s = shift(a, sr, tl, o.get("voice", "f"))
            if s is not None: G.setdefault((os.path.basename(os.path.dirname(m)), tl, o.get("voice", "f")), []).append((s, loud(a, sr), o["text"]))
    for k, X in sorted(G.items()):
        s = np.array([x[0] for x in X]); print(*k, f"n {len(X)} | сдвиг {np.median(s):+.1f} пт | разброс {s.std():.1f} пт | дальше 5 пт {int((abs(s) > 5).sum())}", [f"{x[2][:28]} {x[0]:+.0f}" for x in X if abs(x[0]) > 5][:12])
