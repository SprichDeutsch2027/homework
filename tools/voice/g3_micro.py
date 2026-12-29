# Sprich-Stimme (29.12, преподаватель: «всевозможные признаки реального живого голоса … в самых мелких деталях»): мелкие признаки голоса — люди и движок на ОДНИХ фразах.
#   python3 g3_micro.py feats ITEMS.json OUT.json    ITEMS — [{id, src, tl, text, who, pair}]      python3 g3_micro.py cmp OUT.json МЕТКА [tl]    пары «человек — движок» того же пола
# Надёжные (не зависят от микрофона): jit — дрожание высоты от периода к периоду, %; shim — то же громкости, дБ; micro — мелкие колебания высоты быстрее 60 мс, пт; creak — доля «скрипа» в последней трети;
#   effort — связь «громче → звонче» (корреляция наклона спектра с громкостью); lift — связь «выше → громче»; decl — спад громкости к концу, дБ/с; clos — глубокие смычки (p t k b d g) на слог; burst — резкость их раскрытия, дБ за 8 мс;
#   npvi — неровность длины соседних звонких кусков; glide — скорость изменения звука (артикуляция). Зависят от микрофона и комнаты, только справочно: hnr, cpps, air — уровень пауз против речи, дБ.
import json, os, re, subprocess, sys
import numpy as np
SR = 24000
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
def feats(x, text):
    import parselmouth; from parselmouth.praat import call
    from scipy.signal import stft
    x = x / (np.abs(x).max() + 1e-9) * .7; s = parselmouth.Sound(x, SR); n = SR // 500; e = 10 * np.log10((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-10); es = np.convolve(e, np.ones(5) / 5, "same"); hi = np.percentile(es, 95)
    P = s.to_pitch_ac(time_step=.005, pitch_floor=65, pitch_ceiling=450); f = P.selected_array["frequency"]; t = P.xs(); v = f > 0; v &= np.interp(t, np.arange(len(es)) * .002, es) > hi - 30
    if v.sum() < 60: return None
    f0 = np.median(f[v]); a, b = t[v][0], t[v][-1]; o = {"f0": f0}; pp = call(s, "To PointProcess (periodic, cc)", max(60, f0 * .55), min(500, f0 * 1.9))
    o["jit"] = 100 * call(pp, "Get jitter (local)", a, b, .0001, .02, 1.3); o["shim"] = call([s, pp], "Get shimmer (local_dB)", a, b, .0001, .02, 1.3, 1.6)
    o["hnr"] = call(s.to_harmonicity_cc(time_step=.01, minimum_pitch=max(60, f0 * .55)), "Get mean", a, b)
    st = np.where(v, 12 * np.log2(np.where(v, f, 1) / f0), np.nan); R = [r for r in np.split(np.arange(len(st)), np.flatnonzero(np.diff(v.astype(int))) + 1) if v[r[0]] and len(r) >= 24]
    q = [st[r] - np.convolve(np.pad(st[r], 6, "edge"), np.ones(13) / 13, "valid") for r in R]; o["micro"] = float(np.sqrt(np.mean(np.concatenate(q) ** 2))) if q else np.nan
    late = t > a + (b - a) * .67; el = np.interp(t, np.arange(len(es)) * .002, es); sp = (el > hi - 25) & (t >= a) & (t <= b + .15); o["creak"] = float((sp & late & ((st < -7) | ~v) & (np.interp(t, np.arange(len(es)) * .002, e) > hi - 22)).sum() / max(1, (sp & late).sum()))
    F, T, Z = stft(x, SR, nperseg=720, noverlap=600); M = np.abs(Z) ** 2; lo = 10 * np.log10(M[(F > 80) & (F < 1000)].sum(0) + 1e-9); up = 10 * np.log10(M[(F >= 1000) & (F < 4000)].sum(0) + 1e-9); L = 10 * np.log10(M.sum(0) + 1e-9); vv = np.interp(T, t, v.astype(float)) > .9
    if vv.sum() > 20: o["effort"] = float(np.corrcoef((up - lo)[vv], L[vv])[0, 1]); o["lift"] = float(np.corrcoef(np.interp(T[vv], t[v], st[v]), L[vv])[0, 1]); o["decl"] = float(np.polyfit(T[vv], L[vv], 1)[0])
    sl = max(1, len(re.findall(r"[aeiouyäöü]+", text.lower()))); w = es[int(a * 500):int(b * 500)]; pk = np.array([w[max(0, i - 60):i + 61].max() for i in range(len(w))]); c = (pk - w) > 18; g = np.flatnonzero(np.diff(np.r_[0, c.astype(int), 0])).reshape(-1, 2); G = [(i, j) for i, j in g if 10 <= j - i <= 75]
    o["clos"] = len(G) / sl; B = [max(es[int(a * 500) + j - 4 + k + 4] - es[int(a * 500) + j - 4 + k] for k in range(14)) for i, j in G if int(a * 500) + j + 16 < len(es)]; o["burst"] = float(np.median(B)) if B else np.nan
    D = np.array([len(r) for r in np.split(np.arange(len(st)), np.flatnonzero(np.diff(v.astype(int))) + 1) if v[r[0]] and len(r) >= 6], float); o["npvi"] = float(100 * np.mean(np.abs(np.diff(D)) / ((D[1:] + D[:-1]) / 2))) if len(D) > 2 else np.nan
    from numpy.fft import irfft; E = np.maximum(np.stack([M[(F >= u) & (F < z)].sum(0) for u, z in zip([100, 300, 510, 770, 1080, 1480, 2000, 2700, 3700, 5300], [300, 510, 770, 1080, 1480, 2000, 2700, 3700, 5300, 7700])]), 1e-9); C = 10 * np.log10(E); C = C - C.mean(0); k = (T > a) & (T < b); o["glide"] = float(np.median(np.sqrt((np.diff(C[:, k], axis=1) ** 2).mean(0))) / .005 / 10)
    qn = es[(np.arange(len(es)) > int(a * 500)) & (np.arange(len(es)) < int(b * 500))]; o["air"] = float(np.percentile(qn, 2) - hi)
    return {k: float(z) for k, z in o.items()}
if __name__ == "__main__":
    if sys.argv[1] == "feats":
        O = json.load(open(sys.argv[3])) if os.path.exists(sys.argv[3]) else {}
        for i in json.load(open(sys.argv[2])):
            if i["id"] in O: continue
            try: r = feats(load(i["src"]), i["text"])
            except Exception as ex: print(i["id"], repr(ex)[:120]); continue
            if r: O[i["id"]] = {**{k: i[k] for k in ("tl", "text", "who", "pair")}, **r}
        json.dump(O, open(sys.argv[3], "w"), ensure_ascii=False); print(len(O))
    else:
        from scipy.stats import wilcoxon
        O = json.load(open(sys.argv[2])); lab = sys.argv[3]; H = {}; res = {}
        for r in O.values():
            if r["who"].startswith("human"): H.setdefault((r["tl"], r["pair"]), r)
        for tl in [z for z in sys.argv[4:] if z != "--all"] or ("de", "en"):
            for g in "fm":
                P = [(H[tl, r["pair"]], r) for r in O.values() if r["tl"] == tl and r["who"] == f"{lab}_{g}" and (tl, r["pair"]) in H]; same = [(h, r) for h, r in P if (h["f0"] > 160) == (g == "f")]; Q = P if "--all" in sys.argv or len(same) < 10 else same
                print(f"\n{tl} {g}: пар {len(Q)}" + ("" if Q is same else " (люди другого пола)"), "чтецы:", sorted({h["who"] for h, _ in Q}))
                for k in ("jit", "shim", "micro", "creak", "effort", "lift", "decl", "clos", "burst", "npvi", "glide", "hnr", "air"):
                    x = np.array([(h[k], r[k]) for h, r in Q if np.isfinite(h[k]) and np.isfinite(r[k])]); 
                    if len(x) < 8: continue
                    W = {w: np.median([r[k] - h[k] for h, r in Q if h["who"] == w and np.isfinite(h[k]) and np.isfinite(r[k])] or [np.nan]) for w in {h["who"] for h, _ in Q}}; sg = np.sign(np.median(x[:, 1] - x[:, 0])); ag = sum(np.sign(z) == sg for z in W.values())
                    p = wilcoxon(x[:, 1] - x[:, 0]).pvalue; lo, up = np.percentile(x[:, 0], [25, 75]); res[f"{tl}_{g}_{k}"] = [round(float(z), 3) for z in (np.median(x[:, 0]), lo, up, np.median(x[:, 1]), p)] + [int(ag), len(W)]
                    print(f"  {k:7s} люди {np.median(x[:, 0]):7.2f} [{lo:.2f}…{up:.2f}]  движок {np.median(x[:, 1]):7.2f}  p {p:.4f}  чтецы согласны {ag}/{len(W)}{'  ◀' if p < .01 and ag == len(W) and not lo <= np.median(x[:, 1]) <= up else ''}")
        json.dump(res, open(sys.argv[2].replace(".json", "_cmp.json"), "w"), indent=0)
