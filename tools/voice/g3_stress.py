# Sprich-Stimme, Г3+: проверка ударения в отдельных словах — распознаватель звуков ударения не слышит (23.12, вечер).
#   python3 tools/voice/g3_stress.py OUT [модели через запятую]   → OUT/g3_stress.json + таблица: у скольких слов самый «выделенный» слог = ударный по нашей транскрипции
# Метод (без модели, только Praat): слоги — пики громкости в звонкой речи (как ядра слогов у de Jong & Wempe: провал между пиками ≥ 2 дБ);
#   у каждого слога — «выделенность» = z(громкость пика) + z(длина слога выше −6 дБ от пика) + z(высота в пике) внутри слова.
#   Ударный слог — по нашей транскрипции (words/data/ipa: номер ядра после ˈ). Слово считается, только если число пиков = числу слогов транскрипции.
#   23.12 (проба на 44 + 30 словах): громкость пика одна угадывает ударный слог лучше смеси (клон 34/44 против 23/44; длина и высота мешают) —
#   «ok» = самый громкий слог ударный, «ok_mix» — смесь. На записях сайта (Pocket) ни одна мера не лучше «всегда первый слог» — мера пока грубая.
#   Мера: доля слов, где самый выделенный слог — ударный («совпало»). Сравнивать голоса между собой на одних словах; абсолютное число — грубое
#   (в немецком конец слова часто тише, длинные безударные гласные тоже бывают).
import json, os, re, sys
import numpy as np, soundfile as sf
import parselmouth
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from g2_check import ipa_db
V = "aeiouyɛɔøœæɐəɪʊʏɑɒʌɜɝɚœ"     # гласные МФА (ː, ̯ — часть ядра)

def nuclei(ipa):
    """номер ударного ядра и число ядер: гласные подряд (дифтонг aɪ̯, eɪ…) — одно ядро; слоговой согласный (n̩, l̩, m̩) — ядро; ˈ ˌ . — граница."""
    n, stress, in_v = 0, None, False
    for i, c in enumerate(ipa):
        if c in "ˈˌ.":
            if c == "ˈ": stress = n
            in_v = False; continue
        if c in "ː\u032f\u0303ˑ": continue
        if c == "\u0329": n += 1; in_v = False; continue
        if c in V:
            if not in_v: n += 1
            in_v = True
        else: in_v = False
    return (stress if stress is not None else 0), n

def syllables(a, sr):
    snd = parselmouth.Sound(np.asarray(a, np.float64), sampling_frequency=sr)
    it = snd.to_intensity(minimum_pitch=75, time_step=0.005); I = it.values[0]; t = it.xs()
    pt = snd.to_pitch_ac(time_step=0.005, pitch_floor=70, pitch_ceiling=450); F = pt.selected_array["frequency"]; tf = pt.xs()
    f0 = np.interp(t, tf, F, left=0, right=0); voiced = np.interp(t, tf, (F > 0).astype(float), left=0, right=0) > 0.5
    thr = np.max(I) - 25
    pk = [i for i in range(1, len(I) - 1) if I[i] >= I[i - 1] and I[i] > I[i + 1] and I[i] > thr and voiced[i]]
    keep = []
    for i in pk:      # провал ≥ 2 дБ до предыдущего оставленного пика, иначе — один слог (берём громкий)
        if keep and np.min(I[keep[-1]:i + 1]) > min(I[keep[-1]], I[i]) - 2:
            if I[i] > I[keep[-1]]: keep[-1] = i
            continue
        keep.append(i)
    out = []
    for i in keep:
        lo = i
        while lo > 0 and I[lo] > I[i] - 6: lo -= 1
        hi = i
        while hi < len(I) - 1 and I[hi] > I[i] - 6: hi += 1
        fz = f0[max(0, i - 4):i + 5]; fz = fz[fz > 0]
        out.append({"t": round(float(t[i]), 3), "db": float(I[i]), "len": float(t[hi] - t[lo]), "f0": float(np.median(fz)) if len(fz) else 0.0})
    return out

def prominent(syl):
    def z(x):
        x = np.asarray(x, float); s = x.std(); return (x - x.mean()) / s if s > 1e-9 else x * 0
    f0 = [s["f0"] for s in syl]; f0 = [f if f > 0 else np.mean([g for g in f0 if g > 0] or [1]) for f in f0]
    sc = z([s["db"] for s in syl]) + z([s["len"] for s in syl]) + z(12 * np.log2(np.asarray(f0)))
    return int(np.argmax(sc)), [round(float(x), 2) for x in sc]

def main():
    out = sys.argv[1]; models = sys.argv[2].split(",") if len(sys.argv) > 2 else sorted(d for d in os.listdir(out) if os.path.isdir(os.path.join(out, d)))
    dbs, rows = {}, []
    for m in models:
        for tl in ("de", "en"):
            mp = os.path.join(out, m, f"meta_{tl}.json")
            if not os.path.exists(mp): continue
            db = dbs.get(tl) or ipa_db(tl); dbs[tl] = db
            for iid, it in json.load(open(mp)).items():
                if iid.startswith("_") or not isinstance(it, dict) or len(it["text"].split()) != 1: continue
                v = db.get(it["text"]) or db.get(it["text"].lower())
                if not v: continue
                ipa = v[0] if isinstance(v, list) else v; st, n = nuclei(ipa)
                if n < 2: continue
                f = os.path.join(out, m, iid + ".wav")
                if not os.path.exists(f): continue
                a, sr = sf.read(f, dtype="float32"); a = a if a.ndim == 1 else a.mean(1)
                syl = syllables(a, sr); row = {"model": m, "tl": tl, "id": iid, "text": it["text"], "ipa": ipa, "n": n, "stress": st, "peaks": len(syl)}
                if len(syl) == n:
                    p, sc = prominent(syl); pl = int(np.argmax([x["db"] for x in syl]))
                    row.update({"top": pl, "ok": pl == st, "top_mix": p, "ok_mix": p == st, "score": sc})
                rows.append(row)
    json.dump(rows, open(os.path.join(out, "g3_stress.json"), "w"), ensure_ascii=False, indent=0)
    print("| голос | язык | слов ≥ 2 слогов | слоги посчитаны | ударный выделен сильнее всех |\n|---|---|---|---|---|")
    for m in models:
        for tl in ("de", "en"):
            R = [r for r in rows if r["model"] == m and r["tl"] == tl]
            if not R: continue
            C = [r for r in R if "ok" in r]
            print(f"| {m} | {tl} | {len(R)} | {len(C)} | {sum(r['ok'] for r in C)}/{len(C)} ({100 * sum(r['ok'] for r in C) / max(1, len(C)):.0f} %) |")
    if len(models) == 2:      # на одних словах (оба посчитаны)
        A = {r["id"]: r for r in rows if r["model"] == models[0] and "ok" in r}; B = {r["id"]: r for r in rows if r["model"] == models[1] and "ok" in r}
        both = sorted(set(A) & set(B))
        print(f"на общих словах ({len(both)}): {models[0]} {sum(A[i]['ok'] for i in both)}, {models[1]} {sum(B[i]['ok'] for i in both)}")
        print("ударение не там только у", models[1] + ":", ", ".join(B[i]["text"] for i in both if A[i]["ok"] and not B[i]["ok"]) or "—")
        print("ударение не там только у", models[0] + ":", ", ".join(A[i]["text"] for i in both if B[i]["ok"] and not A[i]["ok"]) or "—")

if __name__ == "__main__":
    main()
