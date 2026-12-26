# Sprich-Stimme, живость (26.12, вечер): проба «контекст диалога» — A (как сейчас) против C (предыдущая реплика тем же голосом в образце, CTX=1).
#   python3 tools/voice/g3_ctx_sum.py A.json DIR_A C.json DIR_C OUT.json   (A.json / C.json — выход g3_mel.py: все дубли, Whisper small + turbo, размах, сдвиг голоса)
# Меры по выбранному дублю: узнано точно (turbo, small), голос дальше 3 пт от своей цели, размах мелодики по типу реплики,
#   конец утверждения (падение ≥ 1 пт — final_rise ≤ −1), подъём в вопросах «да / нет» (≥ 2 пт), темп (букв в секунду звука), + те же меры по всем дублям (сдвигает ли контекст сам голос, а не только выбор).
import json, sys, os, statistics as S
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from g3_synth import final_rise, needs_rise

def cls(t):
    t = t.rstrip(" ”“\"’"); return "!" if t.endswith("!") else "?" if t.endswith("?") else "."

def fr(path):
    a, sr = sf.read(path, dtype="float32")
    if a.ndim > 1: a = a.mean(1)
    return final_rise(a, sr)

def summ(R, d):
    o = {"n": 0, "turbo_ok": 0, "small_ok": 0, "shift_gt3": 0, "fall_stmt": [0, 0], "rise_yn": [0, 0], "cps": [], "rng": {"!": [], "?": [], ".": []},
         "all_rng": {"!": [], "?": [], ".": []}, "all_shift_gt3": [0, 0], "all_turbo_ok": [0, 0]}
    per = {}
    for iid, r in R.items():
        c, ch, t = cls(r["text"]), r["chosen"], r["text"]
        o["n"] += 1; o["turbo_ok"] += ch["ok_t"]; o["small_ok"] += ch["ok_s"]
        o["shift_gt3"] += ch["shift"] is not None and abs(ch["shift"]) > 3
        if ch["rng"] is not None: o["rng"][c].append(ch["rng"])
        o["cps"].append(len(t) / max(ch["dur"], 0.3))
        f = fr(os.path.join(d, ch["f"]))
        if c == ".": o["fall_stmt"][0] += f <= -1; o["fall_stmt"][1] += 1
        if c == "?" and needs_rise("en", t): o["rise_yn"][0] += f >= 2; o["rise_yn"][1] += 1
        for tk in r["takes"]:
            if tk["rng"] is not None: o["all_rng"][c].append(tk["rng"])
            o["all_shift_gt3"][0] += tk["shift"] is not None and abs(tk["shift"]) > 3; o["all_shift_gt3"][1] += 1
            o["all_turbo_ok"][0] += tk["ok_t"]; o["all_turbo_ok"][1] += 1
        per[iid] = {"ok_t": ch["ok_t"], "rng": ch["rng"], "fr": round(f, 1), "shift": ch["shift"], "turbo": ch["turbo"]}
    med = lambda x: round(S.median(x), 1) if x else None
    o["cps"] = round(S.median(o["cps"]), 1)
    o["rng"] = {k: med(v) for k, v in o["rng"].items()}; o["all_rng"] = {k: med(v) for k, v in o["all_rng"].items()}
    return o, per

if __name__ == "__main__":
    A, dA, C, dC, out = sys.argv[1:6]
    RA, RC = json.load(open(A)), json.load(open(C))
    ks = sorted(set(RA) & set(RC))
    oa, pa = summ({k: RA[k] for k in ks}, dA); oc, pc = summ({k: RC[k] for k in ks}, dC)
    diff = [k for k in ks if pa[k]["ok_t"] != pc[k]["ok_t"]]
    res = {"A": oa, "C": oc, "turbo_differs": {k: [RA[k]["text"], pa[k]["turbo"], pc[k]["turbo"]] for k in diff}}
    print(json.dumps({"A": oa, "C": oc, "n_differs": len(diff)}, ensure_ascii=False, indent=1))
    json.dump({**res, "per": {k: [pa[k], pc[k]] for k in ks}}, open(out, "w"), ensure_ascii=False, indent=0)
