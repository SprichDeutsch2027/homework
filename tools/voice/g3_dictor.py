# Sprich-Stimme, Г3+: «как диктор» — темп и паузы готовой озвучки под уровень (A1 / A2 / B1+), по целям prosody_targets.json (дикторы Menschen).
#   python3 tools/voice/g3_dictor.py IN.wav OUT.wav --tl de --level A1 --voice f   → один файл
#   python3 tools/voice/g3_dictor.py --dir DIR --to DIR_D --levels all --level A1      → список одной темы: уровень для всех записей
#   python3 tools/voice/g3_dictor.py --dir OUT/qwen_cl --to OUT/qwen_cl_d --levels g3   → набор пробы (уровни фраз — из g3_set.json; C1/B2 → цель B1)
# С 23.12 (по пробе): темп — постоянный множитель уровня TEMPO (был A1 0,85, A2 0,90; с 24.12 — 1,00): замер по одной фразе слишком шумный
#   (у похожих реплик 3,1 и 6,0 слога/с), а множитель на каждую фразу делает речь рваной. PER_UTT=1 — прежний способ (по замеру).
# Шаги (прежний способ): 1) темп — слоги/с внутри фраз (g3_prosody.analyse) → множитель = цель / замер, в пределах 0,72…1,05; растяжение без изменения высоты
#          (ffmpeg rubberband, формант сохраняется; нет rubberband — atempo); 2) паузы ≥ 0,25 с между фразами — удлиняются до цели уровня (pause_med),
#          короче 0,25 с (запятые, вдохи) — не трогаются. Отдельные слова (одна фраза < 1 с) — без изменений.
import argparse, json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g3_prosody as gp
T = json.load(open(os.path.join(HERE, "prosody_targets.json")))["levels"]
LEVEL = {"A1": "A1", "A2": "A2", "B1": "B1", "B2": "B1", "C1": "B1", "C2": "B1"}
_RB = None
TEMPO = {"A1": float(os.environ.get("TEMPO_A1", "1.0")), "A2": float(os.environ.get("TEMPO_A2", "1.0")), "B1": 1.00}
# 24.12 (отзыв преподавателя о теме 1): растягивание 0,85 слышно как «замедляет специально» и «эхо с искажением, старая кассета». Замер на теме 1 (HNR до → после):
#   EN хуже у 52 из 52 фраз, DE ж 70 из 80, DE м 13 из 13. Растягивание и удлинение пауз — ВЫКЛЮЧЕНЫ (темп 1,0; паузы — только с DICTOR_PAUSES=1).
#   Темп под уровень — только естественный: подбором голоса/образца, не обработкой.
# 23.12 (вечер): замер темпа «пики громкости» (g3_prosody) на растянутой записи почти не меняется (растянутые гласные дают лишние пики) —
#   темп после растяжения считать по тексту: слоги текста / секунды речи. Клон без растяжения ≈ 5,2 слога/с (как B1 у дикторов);
#   0,85 → 4,5; 0,80 → 4,3; 0,75 → 4,0 (дикторы ≈ A1 3,5–3,9, A2 3,8–4,4). Разборчивость при 0,80 и 0,75 на 5 фразах заметно не меняется (мало данных).
#   Проба A1 0,80 / A2 0,85 — TEMPO_A1=0.80 TEMPO_A2=0.85.

def has_rb():
    global _RB
    if _RB is None:
        _RB = "rubberband" in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    return _RB

def stretch(a, sr, k):
    if abs(k - 1) < 0.02: return a
    with tempfile.TemporaryDirectory() as td:
        i, o = os.path.join(td, "i.wav"), os.path.join(td, "o.wav"); sf.write(i, a, sr)
        flt = f"rubberband=tempo={k:.3f}:formant=preserved:pitchq=quality" if has_rb() else f"atempo={k:.3f}"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", i, "-af", flt, "-ar", str(sr), o], check=True)
        b, _ = sf.read(o, dtype="float32")
    return b

def gaps(a, sr):
    """паузы между фразами (≥ 0,25 с): [(начало, конец)] в секундах — по тем же кадрам громкости, что и g3_prosody."""
    import parselmouth
    from scipy.signal import resample_poly
    x = resample_poly(np.asarray(a, np.float64), 16000, sr) if sr != 16000 else np.asarray(a, np.float64)
    I = parselmouth.Sound(x, sampling_frequency=16000).to_intensity(minimum_pitch=70, time_step=0.01); v = I.values[0]; t = I.xs()
    on = v > np.percentile(v, 95) - 25; out, i = [], 0
    idx = np.where(on)[0]
    if not len(idx): return []
    first, last = idx[0], idx[-1]; i = first
    while i <= last:
        if not on[i]:
            j = i
            while j <= last and not on[j]: j += 1
            if (j - i) * 0.01 >= 0.25: out.append((t[i], t[j]))
            i = j
        else: i += 1
    # 23.12: не растягивать паузу перед последним коротким или тихим кусочком (вдох, щелчок после «Morgen!») — иначе он отрывается и звучит как «хвост»
    top = np.percentile(v, 95); end = t[last]
    if out:
        s0, e0 = out[-1]; seg = (t >= e0) & (t <= end)
        if end - e0 < 0.35 or (seg.any() and v[seg].max() < top - 10): out.pop()
    return out

def shape(a, sr, tl, level, voice):
    lv = T[LEVEL.get(level, "A2")]; tgt = lv[voice]["rate"]; pz = lv["pause_med"]
    from scipy.signal import resample_poly
    r = gp.analyse(resample_poly(np.asarray(a, np.float64), 16000, sr) if sr != 16000 else np.asarray(a, np.float64))
    info = {"level": level, "target_rate": tgt, "target_pause": pz}
    if not r or r["speech"] < 1.0:      # 23.12: раньше пропускались и реплики из коротких фраз («Danke, gut. Und Ihnen?») — фразы < 0,6 с analyse() не считает
        info["skip"] = "слово"; return a, info
    rate = sum(p["syl"] for p in r["phrases"]) / sum(p["d"] for p in r["phrases"]) if r["phrases"] else tgt
    k = float(np.clip(tgt / rate, 0.72, 1.05)) if os.environ.get("PER_UTT") else TEMPO[LEVEL.get(level, "A2")]
    b = stretch(np.asarray(a, np.float32), sr, k)
    out, pos, added = [], 0, 0.0
    for s, e in (gaps(b, sr) if os.environ.get("DICTOR_PAUSES") == "1" else []):
        g = e - s
        if g >= pz: continue
        cut = int((s + g / 2) * sr); out += [b[pos:cut], np.zeros(int((pz - g) * sr), np.float32)]; pos = cut; added += pz - g
    out.append(b[pos:]); b = np.concatenate(out)
    # 23.12: растяжение удлиняет паузу перед вдохом/щелчком в конце, и он отрывается («хвост» у 2 из 98 фраз темы 1) — тихий короткий кусочек срезаем
    from lex import tail, cut_tail
    tt = tail(b, sr)
    if tt and tt[1] <= 0.3:
        seg = b[int(tt[0] * sr):]; pk = 20 * np.log10((np.abs(seg).max() + 1e-9) / (np.abs(b).max() + 1e-9))
        if pk < -12: b = np.concatenate([cut_tail(b, sr, tt), np.zeros(int(0.15 * sr), np.float32)]); info["tail_cut"] = round(float(pk), 1)
    info.update({"rate_in": round(rate, 2), "tempo": round(k, 3), "pause_added_s": round(added, 2)}); return b, info

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("inp", nargs="?"); ap.add_argument("out", nargs="?")
    ap.add_argument("--tl"); ap.add_argument("--level", default="A2"); ap.add_argument("--voice", default="f")
    ap.add_argument("--dir"); ap.add_argument("--to"); ap.add_argument("--levels"); a = ap.parse_args()
    if a.dir:
        S = json.load(open(os.path.join(HERE, "g3_set.json"))); os.makedirs(a.to, exist_ok=True)
        for tl in ("de", "en"):
            mp = os.path.join(a.dir, f"meta_{tl}.json")
            if not os.path.exists(mp): continue
            meta = json.load(open(mp)); new = {}
            for k, v in meta.items():
                if k.startswith("_") or "text" not in v: continue
                kind = k.split("_")[1]
                if a.levels == "all":                      # список одной темы (g3_topic.py): один уровень --level для всех записей
                    level = a.level
                else:
                    level = S[tl]["phrases"][int(kind[1:]) - 1][0] if kind[0] == "p" else "A2"
                word = kind[0] == "w" or len(v["text"].split()) <= 2
                x, sr = sf.read(os.path.join(a.dir, k + ".wav"), dtype="float32")
                y, info = (x, {"skip": "слово"}) if word else shape(x, sr, tl, level, v["voice"]); sf.write(os.path.join(a.to, k + ".wav"), y, sr)
                new[k] = {**v, "audio_s": round(len(y) / sr, 2), "dictor": info}
                print(k, info, flush=True)
            json.dump(new, open(os.path.join(a.to, f"meta_{tl}.json"), "w"), ensure_ascii=False, indent=0)
        return
    x, sr = sf.read(a.inp, dtype="float32"); y, info = shape(x, sr, a.tl, a.level, a.voice); sf.write(a.out, y, sr); print(info)

if __name__ == "__main__":
    main()
