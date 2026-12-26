# python3 tools/voice/g3_mel_sum.py OUT.json PICK.json — три правила выбора дубля: как сейчас / по мелодике (узнан small, голос ±3 пт, размах ближе к 12,5 у «!» и «?», 10,5 у утверждений) / самый широкий из верных
import json, sys, statistics as S
R = json.load(open(sys.argv[1])); TGT = {"!": 12.5, "?": 12.5, ".": 10.5}
def cls(t): t = t.rstrip(); return "!" if t.endswith("!") else "?" if t.endswith("?") else "."
res = {"default": [], "mel": [], "maxr": []}; pick = {}
for iid, r in R.items():
    c = cls(r["text"]); tg = TGT[c]; ch = r["chosen"]
    ok = [t for t in r["takes"] if t["ok_s"] and t["rng"] is not None and (t["shift"] is None or abs(t["shift"]) <= 3)]
    m = min(ok, key=lambda t: abs(t["rng"] - tg)) if ok else ch
    mx = max(ok, key=lambda t: t["rng"]) if ok else ch
    pick[iid] = m["f"]
    for k, t in (("default", ch), ("mel", m), ("maxr", mx)): res[k].append((c, t, iid))
def summ(L):
    o = {"n": len(L), "turbo_ok": sum(t["ok_t"] for _, t, _ in L), "small_ok": sum(t["ok_s"] for _, t, _ in L),
         "shift_gt3": sum(1 for _, t, _ in L if t["shift"] is not None and abs(t["shift"]) > 3)}
    for c in "!?.":
        x = [t["rng"] for cc, t, _ in L if cc == c and t["rng"] is not None]; o["rng" + c] = round(S.median(x), 1) if x else None
    return o
out = {k: summ(v) for k, v in res.items()}
alls = [t["rng"] for r in R.values() for t in r["takes"] if t["rng"]]
out["takes_rng_min_max"] = [round(min(alls), 1), round(max(alls), 1)]
out["changed"] = sum(1 for k in R if pick[k] != R[k]["chosen"]["f"])
print(json.dumps(out, ensure_ascii=False, indent=1)); json.dump(pick, open(sys.argv[2], "w"), indent=0)
