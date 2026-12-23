# Sprich-Stimme, Г3+: просодия речи — темп, паузы, мелодика, громкость. Нужна, чтобы новый голос звучал как диктор учебных записей.
#   python3 tools/voice/g3_prosody.py scan DIR OUT.jsonl [--tag-from-path]   → по файлу: фразы (длина, слоги/с, высота голоса и её размах), паузы, громкость
#   python3 tools/voice/g3_prosody.py sum OUT.jsonl [--by tag|tag,sex] [--json T.json] → сводка по группам (медианы) → цели для синтеза
# Записи-эталоны (дикторские диски учебников) сами в хранилище НЕ кладутся и для клона голоса НЕ используются (авторские права и голоса дикторов) —
# в хранилище идут только этот скрипт и сводные числа (prosody_targets.json).
# Метод: звук 16 кГц → Praat (parselmouth): высота голоса (to_pitch_ac 70–450 Гц, шаг 10 мс), громкость кадра (to_intensity).
#   Речь — кадры громче (95-й процентиль − 25 дБ); фраза — речь между паузами ≥ 0,3 с; пауза < 0,3 с — внутри фразы (запятая, вдох).
#   Слоги — пики громкости с провалом ≥ 2 дБ до соседнего пика, только в звонких кадрах (способ de Jong & Wempe 2009) → слоги/с внутри фраз (темп артикуляции).
#   Размах мелодики фразы — p90 − p10 высоты в полутонах; пол голоса — по медиане высоты фразы (≥ 165 Гц — женский).
#   Смена говорящего (диалог) — соседние фразы разного пола; пауза между ними — «пауза между репликами».
#   Громкость — интегральная LUFS (ffmpeg ebur128).
import json, os, re, subprocess, sys
import numpy as np

def load16(f):
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)

def lufs(f):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
    return float(m[-1]) if m else None

def st(f0, ref=100.0): return 12 * np.log2(np.asarray(f0) / ref)

def analyse(a, sr=16000):
    import parselmouth
    if len(a) < sr * 0.5: return None
    snd = parselmouth.Sound(a, sampling_frequency=sr)
    pit = snd.to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=450)
    f0 = pit.selected_array["frequency"]; tp = pit.xs()
    inten = snd.to_intensity(minimum_pitch=70, time_step=0.01); I = inten.values[0]; ti = inten.xs()
    if not len(I): return None
    thr = np.percentile(I, 95) - 25
    on = I > thr
    # отрезки речи; щели < 0,3 с — внутри фразы
    seg, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]: j += 1
            seg.append([ti[i], ti[j - 1] + 0.01]); i = j
        else: i += 1
    if not seg: return None
    short = []; ph = [list(seg[0])]
    for s, e in seg[1:]:
        g = s - ph[-1][1]
        if g < 0.3:
            if g >= 0.1: short.append(g)
            ph[-1][1] = e
        else: ph.append([s, e])
    f0i = np.interp(ti, tp, f0, left=0, right=0)       # высота на сетке громкости
    voiced = f0i > 0
    # слоги: пики громкости с провалом ≥ 2 дБ, звонкие
    pk = [k for k in range(1, len(I) - 1) if I[k] >= I[k - 1] and I[k] > I[k + 1] and I[k] > thr + 5 and voiced[k]]
    syl, last = [], None
    for k in pk:
        if last is None: syl.append(k); last = k; continue
        if I[last:k + 1].min() <= min(I[last], I[k]) - 2: syl.append(k); last = k
        elif I[k] > I[last]: syl[-1] = k; last = k
    syl_t = ti[syl] if syl else np.array([])
    phrases = []
    for s, e in ph:
        d = e - s
        if d < 0.6: continue
        m = (tp >= s) & (tp <= e) & (f0 > 0)
        if m.sum() < 20: continue
        fs = f0[m]; n = int(((syl_t >= s) & (syl_t <= e)).sum())
        phrases.append({"s": round(s, 2), "d": round(d, 2), "syl": n, "rate": round(n / d, 2), "f0": round(float(np.median(fs)), 1),
                        "rng": round(float(np.percentile(st(fs), 90) - np.percentile(st(fs), 10)), 2),
                        "sex": "f" if np.median(fs) >= 165 else "m"})
    pauses = []
    for (s0, e0), (s1, e1) in zip(ph, ph[1:]):
        pauses.append(round(s1 - e0, 2))
    turn = []
    for p0, p1 in zip(phrases, phrases[1:]):
        if p0["sex"] != p1["sex"]: turn.append(round(p1["s"] - (p0["s"] + p0["d"]), 2))
    return {"dur": round(len(a) / sr, 2), "speech": round(sum(e - s for s, e in ph), 2), "phrases": phrases, "pauses": pauses, "short": [round(x, 2) for x in short], "turn": turn}

def scan(d, out, tag_from_path):
    fs = sorted(os.path.join(r, f) for r, _, n in os.walk(d) for f in n if f.lower().endswith((".mp3", ".m4a", ".wav")))
    done = set()
    if os.path.exists(out): done = {json.loads(l)["f"] for l in open(out)}
    with open(out, "a") as fo:
        for i, f in enumerate(fs):
            rel = os.path.relpath(f, d)
            if rel in done: continue
            r = analyse(load16(f))
            if not r: continue
            r.update({"f": rel, "tag": rel.split(os.sep)[0] if tag_from_path else "", "lufs": lufs(f)})
            fo.write(json.dumps(r, ensure_ascii=False) + "\n"); fo.flush()
            if i % 25 == 0: print(i, "/", len(fs), rel, flush=True)

def med(x): return round(float(np.median(x)), 2) if len(x) else None
def pct(x, q): return round(float(np.percentile(x, q)), 2) if len(x) else None

def summarize(rows):
    P = [p for r in rows for p in r["phrases"]]
    out = {"files": len(rows), "hours": round(sum(r["dur"] for r in rows) / 3600, 2), "phrases": len(P)}
    for sx in ("f", "m"):
        Q = [p for p in P if p["sex"] == sx]
        if len(Q) < 5: continue
        out[sx] = {"n": len(Q), "rate": med([p["rate"] for p in Q]), "rate_p25": pct([p["rate"] for p in Q], 25), "rate_p75": pct([p["rate"] for p in Q], 75),
                   "f0": med([p["f0"] for p in Q]), "rng": med([p["rng"] for p in Q]), "phrase_s": med([p["d"] for p in Q])}
    pz = [x for r in rows for x in r["pauses"]]; sh = [x for r in rows for x in r["short"]]; tu = [x for r in rows for x in r["turn"]]
    out.update({"pause_med": med(pz), "pause_p25": pct(pz, 25), "pause_p75": pct(pz, 75), "short_med": med(sh), "short_per_min": round(len(sh) / max(1e-9, sum(r["speech"] for r in rows) / 60), 1),
                "turn_med": med(tu), "turn_p25": pct(tu, 25), "turn_p75": pct(tu, 75), "turn_n": len(tu),
                "speech_share": round(sum(r["speech"] for r in rows) / max(1e-9, sum(r["dur"] for r in rows)), 2),
                "lufs": med([r["lufs"] for r in rows if r.get("lufs") is not None])})
    return out

def main():
    if sys.argv[1] == "scan": scan(sys.argv[2], sys.argv[3], "--tag-from-path" in sys.argv); return
    rows = [json.loads(l) for l in open(sys.argv[2])]
    by = sys.argv[sys.argv.index("--by") + 1] if "--by" in sys.argv else "tag"
    groups = {}
    for r in rows: groups.setdefault(r.get("tag", "") if by == "tag" else "all", []).append(r)
    res = {g: summarize(v) for g, v in sorted(groups.items())}
    if by == "tag" and len(groups) > 1: res["ALL"] = summarize(rows)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    if "--json" in sys.argv: json.dump(res, open(sys.argv[sys.argv.index("--json") + 1], "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
