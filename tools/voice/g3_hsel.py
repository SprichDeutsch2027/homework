# Sprich-Stimme (27.12, вечер): выбор дубля по «расстоянию до человека» (п. 11–13 «Критериев живого голоса»: мягкий конец фразы, мелодика без перебора, ритм).
#   python3 tools/voice/g3_hsel.py norms H.json [H2.json …] → tools/voice/g3_human_norms.json — медиана и разброс 9 признаков живых чтецов по языку и типу фразы (. ? !); только числа
#   python3 tools/voice/g3_hsel.py sel OUT.json F1.json [F2.json …]   F — выход g3_human.py feats по g3_human_items.py (все дубли + выбранный, поле take)
#       Для каждой записи: «как сейчас» (take=best — выбор судей) и «по человеку» — из дублей, которые Whisper услышал не хуже лучшего, тот, что ближе к людям
#       по признакам выбора (SEL). Проверка — и по остальным признакам (REST), которых выбор не видел.
import json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
K = "rate rng move start end word_cv final_len fw_db dyn".split()          # как в g3_human_dist.py
SEL = "rng move end word_cv final_len".split(); REST = [k for k in K if k not in SEL]
NORMS = os.path.join(HERE, "g3_human_norms.json")
ty = lambda t: t.strip()[-1] if t.strip() and t.strip()[-1] in ".?!" else "."

def dist(f, text, N, keys=K):
    n = N[ty(text)]; v = [abs(f[k] - n[k][0]) / n[k][1] for k in keys if k in f and k in n and n[k][1] > 0]
    return float(np.mean(v)) if v else np.nan

def norms(files):
    H = {}
    for fn in files: H.update({k: r for k, r in json.load(open(fn)).items() if r.get("kind") == "human"})
    out = {}
    for tl in ("de", "en"):
        R = [r for r in H.values() if r["tl"] == tl]; out[tl] = {}
        for q in ".?!":
            S = [r for r in R if ty(r["text"]) == q]
            out[tl][q] = {k: [round(float(np.median(x)), 3), round(float(np.std(x)), 3), len(x)] for k in K for x in [[r["f"][k] for r in S if k in r["f"]]] if len(x) >= 5}
        out[tl]["_n"] = len(R); out[tl]["_who"] = sorted({r["who"] for r in R})
    out["_src"] = "Tatoeba (CC BY 4.0 / CC BY-SA 4.0; список g3_human_tatoeba.json), признаки g3_human.py, Whisper small; записи людей в хранилище не кладутся"
    json.dump(out, open(NORMS, "w"), ensure_ascii=False, indent=1); print({tl: out[tl]["_n"] for tl in ("de", "en")})
    for tl in ("de", "en"): print(tl, "люди между собой", round(float(np.median([dist(r["f"], r["text"], out[tl]) for r in H.values() if r["tl"] == tl])), 2))

def sel(out, files):
    from g3_whisper_check import norm, wer
    Nall = json.load(open(NORMS)); F = {}
    for fn in files: F.update(json.load(open(fn)))
    G = {}
    for k, r in F.items():
        lab, rec = k.split("/", 1); rec = rec.split("__")[0]; G.setdefault((lab, r["tl"], rec), []).append({**r, "id": k, "take": "best" if "__" not in k else k.rsplit("__", 1)[1], "w": wer(norm(r["text"]), norm(r.get("heard", "")))})
    res = {}; rows = []
    for (lab, tl, rec), T in sorted(G.items()):
        N = Nall[tl]; b = [t for t in T if t["take"] == "best"]; tk = [t for t in T if t["take"] != "best"]
        if not b or len(tk) < 2: continue
        b = b[0]; w0 = min(t["w"] for t in tk); ok = [t for t in tk if t["w"] <= w0 + 1e-9]
        s = min(ok, key=lambda t: dist(t["f"], t["text"], N, SEL))
        g = rec[-1]; key = f"{lab}|{tl}|{g}"; res.setdefault(key, []).append(1)
        rows.append({"set": lab, "tl": tl, "g": g, "id": rec, "text": b["text"], "n": len(tk),
                     "d_best": round(dist(b["f"], b["text"], N), 3), "d_sel": round(dist(s["f"], s["text"], N), 3),
                     "d_rand": round(float(np.nanmean([dist(t["f"], t["text"], N) for t in tk])), 3),
                     "r_best": round(dist(b["f"], b["text"], N, REST), 3), "r_sel": round(dist(s["f"], s["text"], N, REST), 3),
                     "end_best": b["f"].get("end"), "end_sel": s["f"].get("end"), "move_best": b["f"].get("move"), "move_sel": s["f"].get("move"),
                     "w_best": round(b["w"], 3), "w_sel": round(s["w"], 3), "take": s["take"]})
    from scipy.stats import wilcoxon
    summ = {}
    for key in sorted(res):
        lab, tl, g = key.split("|"); R = [r for r in rows if r["set"] == lab and r["tl"] == tl and r["g"] == g]
        a = np.array([r["d_best"] for r in R]); c = np.array([r["d_sel"] for r in R]); ra = np.array([r["r_best"] for r in R]); rc = np.array([r["r_sel"] for r in R])
        m = ~(np.isnan(a) | np.isnan(c)); hm = lambda x: round(float(np.nanmedian(x)), 2)
        summ[key] = {"n": len(R), "dist_best": hm(a), "dist_sel": hm(c), "dist_rand": hm([r["d_rand"] for r in R]), "closer": int((c[m] < a[m]).sum()), "p": round(float(wilcoxon(a[m], c[m]).pvalue), 4) if (a[m] != c[m]).any() else 1.0,
                     "rest_best": hm(ra), "rest_sel": hm(rc), "end_best": hm([r["end_best"] for r in R if r["end_best"] is not None]), "end_sel": hm([r["end_sel"] for r in R if r["end_sel"] is not None]),
                     "move_best": hm([r["move_best"] for r in R if r["move_best"] is not None]), "move_sel": hm([r["move_sel"] for r in R if r["move_sel"] is not None]),
                     "words_ok_best": sum(r["w_best"] == 0 for r in R), "words_ok_sel": sum(r["w_sel"] == 0 for r in R)}
        print(key, summ[key], flush=True)
    json.dump({"summary": summ, "rows": rows, "sel": SEL, "rest": REST}, open(out, "w"), ensure_ascii=False, indent=0)

if __name__ == "__main__":
    (norms if sys.argv[1] == "norms" else lambda a: sel(a[0], a[1:]))(sys.argv[2:])

def pick(cands, tl, text, wh):
    """27.12 (вечер): HUMAN=1 в g3_synth.take_batch — из годных дублей фразы [(a, sr), …] номер того, что ближе к живым чтецам по SEL (g3_human_norms.json).
    wh — Whisper (faster_whisper) судьи: слова со временем нужны признакам ритма. Проба Actions 52144769081 (дубли Tatoeba): расстояние DE ж 0,99 → 0,80, м 1,07 → 0,90,
    EN ж 0,85 → 0,76, м 1,25 → 1,07; слова не хуже; признаки, которых выбор не видит, — без изменений."""
    from scipy.signal import resample_poly
    import g3_human
    if not hasattr(pick, "N"): pick.N = json.load(open(NORMS))
    best, bi = None, 0
    for i, (a, sr) in enumerate(cands):
        x = resample_poly(np.asarray(a, np.float32), 16000, sr).astype(np.float32) if sr != 16000 else np.asarray(a, np.float32)
        g, _ = wh.transcribe(x, language=tl, beam_size=1, word_timestamps=True, condition_on_previous_text=False)
        w = [[q.word.strip(), q.start, q.end] for s in g for q in s.words]
        try: f = g3_human.feats(x, tl, text, w)
        except Exception: f = None
        d = dist(f, text, pick.N[tl], SEL) if f else np.nan
        if d == d and (best is None or d < best): best, bi = d, i
    pick.last = best
    return bi
