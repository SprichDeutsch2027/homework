# Sprich-Stimme, Г3: проверка озвучек пробы (g3_synth.py) распознавателем звуков Г2 — ошибки в словах и «хвосты».
#   python3 tools/voice/g3_check.py OUT [--threads 2]   → OUT/g3_report.json + итог по моделям на экран (и OUT/g3_summary.md)
# Слова: эталон — наша транскрипция (words/data/ipa; у омографов — ближайший вариант), иначе espeak-ng; мера — PER, как в g2_check.py.
# Фразы и реплики диалога: эталон — espeak-ng по тексту (как в g2_phrase_tails.py), PER по «грубым» звукам.
#   Эталон espeak сам ошибается (Souterrain…), но одинаково для всех моделей — сравнение моделей между собой честное.
# Порог «ошибка в слове» — 95-й процентиль калибровки Г2: DE 0,50, EN 0,60. Хвост — tail() (звук после паузы ≥ 0,2 с в конце), у фраз — только если
#   распознаватель без последнего куска совпадает с текстом не хуже (как в g2_phrase_tails.py).
import argparse, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "tools"))
from g2_check import Rec, load16, tail, score, lev, ipa_db
from g2_phrase_tails import ref_ipa, seq, Z

THR = {"de": 0.50, "en": 0.60}
MODELS = ["pocket", "qwen_cv", "qwen_cl", "cb", "site"]   # site — нынешние mp3 сайта для тех же слов (g3_bench.py site)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--threads", type=int); ap.add_argument("--model")
    a = ap.parse_args()
    rec = Rec(a.model, a.threads); rows = []; dbs = {}
    global MODELS
    MODELS = MODELS + sorted(d for d in os.listdir(a.out) if d not in MODELS and os.path.isdir(os.path.join(a.out, d)) and any(f.startswith("meta_") for f in os.listdir(os.path.join(a.out, d))))
    for m in MODELS:
        for tl in ("de", "en"):
            mp = os.path.join(a.out, m, f"meta_{tl}.json")
            if not os.path.exists(mp): continue
            meta = json.load(open(mp)); db = dbs.get(tl) or ipa_db(tl); dbs[tl] = db
            for iid, it in meta.items():
                if iid.startswith("_") or "error" in it: continue
                wav = load16(os.path.join(a.out, m, iid + ".wav")); heard = rec.phones(np.concatenate([wav, Z]))
                kind = "w" if re.match(r"(b?w|t\d+w)", iid.split("_")[1]) else "p"   # слово (w, bw, слова темы t<N>w — 24.12) / фраза и реплика
                row = {"model": m, "tl": tl, "id": iid, "text": it["text"], "voice": it["voice"], "dur": round(len(wav) / 16000, 2),
                       "synth_s": it.get("synth_s"), "heard": heard}
                t = tail(wav)
                if kind == "w":
                    v = db.get(it["text"]) or db.get(it["text"].lower())
                    ipas = ([x for x in v] if isinstance(v, list) else [v]) if v else [ref_ipa(tl, it["text"]).replace(" ", "")]
                    (per, e, best, ref), h = score(tl, [str(x) for x in ipas], heard)
                    row.update({"ref": best, "per": per, "src": "база" if v else "espeak"})
                    if t:
                        hh = rec.phones(np.concatenate([wav[:int(t[0] * 16000)], Z])); (p2, *_), _ = score(tl, [str(x) for x in ipas], hh)
                        row["tail"] = {"cut": t[0], "len": t[1], "per_head": p2, "extra": p2 < per or len(hh.split()) < len(heard.split())}
                else:
                    ref = ref_ipa(tl, it["text"]); r = seq(tl, ref); hf = seq(tl, heard.replace(" ", ""))
                    e = lev(r, hf); row.update({"ref": ref, "per": round(e / max(1, len(r)), 3), "src": "espeak"})
                    if t:
                        hh = rec.phones(np.concatenate([wav[:int(t[0] * 16000)], Z])); eh = lev(r, seq(tl, hh.replace(" ", "")))
                        row["tail"] = {"cut": t[0], "len": t[1], "err_head": eh, "extra": eh <= e}
                row["bad"] = bool(kind == "w" and row["per"] > THR[tl])
                row["has_tail"] = bool(row.get("tail", {}).get("extra"))
                rows.append(row); print(m, iid, row["per"], "хвост" if row["has_tail"] else "", flush=True)
    json.dump(rows, open(os.path.join(a.out, "g3_report.json"), "w"), ensure_ascii=False, indent=0)
    lines = ["| модель | язык | слова: средний PER | слова выше порога | фразы+диалог: средний PER | хвосты | синтез, с на 1 с звука |", "|---|---|---|---|---|---|---|"]
    for m in MODELS:
        for tl in ("de", "en"):
            R = [r for r in rows if r["model"] == m and r["tl"] == tl]
            if not R: continue
            W_ = [r for r in R if re.match(r"(b?w|t\d+w)", r["id"].split("_")[1])]; P = [r for r in R if r not in W_]
            sp = [r["synth_s"] / r["dur"] for r in R if r.get("synth_s") and r["dur"]]
            lines.append(f"| {m} | {tl} | {np.mean([r['per'] for r in W_]):.3f} | {sum(r['bad'] for r in W_)}/{len(W_)} | {np.mean([r['per'] for r in P]):.3f} | "
                         f"{sum(r['has_tail'] for r in R)}/{len(R)} | {np.median(sp):.1f} |")
    s = "\n".join(lines); print(s); open(os.path.join(a.out, "g3_summary.md"), "w").write(s + "\n")

if __name__ == "__main__":
    main()
