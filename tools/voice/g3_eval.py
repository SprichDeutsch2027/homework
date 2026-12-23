# Sprich-Stimme, Г3+: оценка кандидатов голоса — произношение (g3_report.json от g3_check.py) + близость просодии к дикторам (prosody_targets.json).
#   python3 tools/voice/g3_eval.py OUT [--level A2]   → таблица: кандидат, ошибки в словах, PER фраз, темп, высота, размах, паузы, «расстояние до диктора», итог
# Расстояние до диктора (меньше — лучше): |темп − цель| / 0,5 + |высота − цель| / 25 Гц + |размах − цель| / 2 полутона + |пауза − цель| / 0,3 с.
# Итог = ошибки в словах × 1 + PER фраз × 20 + расстояние (подобрано так, что одна ошибка в слове ≈ 0,05 PER ≈ одна «единица» просодии).
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import g3_prosody as gp
T = json.load(open(os.path.join(HERE, "prosody_targets.json")))["levels"]

def main():
    out = sys.argv[1]; lvl = sys.argv[sys.argv.index("--level") + 1] if "--level" in sys.argv else "A2"
    R = json.load(open(os.path.join(out, "g3_report.json"))); res = []
    for m in sorted({r["model"] for r in R}):
        for tl in ("de", "en"):
            rr = [r for r in R if r["model"] == m and r["tl"] == tl]
            if not rr: continue
            W = [r for r in rr if r["id"].split("_")[1].lstrip("b")[0] == "w"]; P = [r for r in rr if r not in W]
            vs = {r["voice"] for r in P}; v = max(vs, key=lambda x: sum(r["voice"] == x for r in P))
            ph, pz = [], []
            for r in P:
                if r["voice"] != v: continue
                a = gp.analyse(gp.load16(os.path.join(out, m, r["id"] + ".wav")))
                if a: ph += a["phrases"]; pz += a["pauses"]
            if not ph: continue
            rate = sum(p["syl"] for p in ph) / sum(p["d"] for p in ph); f0 = float(np.median([p["f0"] for p in ph])); rng = float(np.median([p["rng"] for p in ph]))
            pause = float(np.median(pz)) if pz else 0.0
            t = T[lvl]; tv = t[v]
            dist = abs(rate - tv["rate"]) / 0.5 + abs(f0 - tv["f0"]) / 25 + abs(rng - tv["rng"]) / 2 + abs(pause - t["pause_med"]) / 0.3
            bad = sum(r["bad"] for r in W); per = float(np.mean([r["per"] for r in P])) if P else 0
            res.append((m, tl, v, bad, len(W), per, rate, f0, rng, pause, dist, bad + per * 20 + dist, sum(r["has_tail"] for r in rr)))
    print(f"цель {lvl}: " + "; ".join(f"{v}: темп {T[lvl][v]['rate']}, высота {T[lvl][v]['f0']}, размах {T[lvl][v]['rng']}" for v in ("f", "m")) + f"; пауза {T[lvl]['pause_med']}")
    print("| кандидат | язык | голос | ошибки в словах | PER фраз | темп | высота, Гц | размах, пт | пауза, с | до диктора | хвосты | итог (меньше — лучше) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for x in sorted(res, key=lambda x: (x[1], x[2], x[11])):
        print(f"| {x[0]} | {x[1]} | {x[2]} | {x[3]}/{x[4]} | {x[5]:.3f} | {x[6]:.2f} | {x[7]:.0f} | {x[8]:.1f} | {x[9]:.2f} | {x[10]:.2f} | {x[12]} | **{x[11]:.2f}** |")

if __name__ == "__main__":
    main()
