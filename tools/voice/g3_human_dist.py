# Sprich-Stimme (27.12): «расстояние до человека» — средний сдвиг 9 признаков просодии от медианы живых носителей (в их разбросах), по типу фразы . ? !; люди между собой ≈ 0,75. f_h.json / f_v.json / f_c.json — выход g3_human.py feats (люди / v5 / новый вариант).
import json,numpy as np
from scipy.stats import wilcoxon
A=json.load(open("f_h.json"));B=json.load(open("f_v.json"));C=json.load(open("f_c.json")); V={(r["tl"],r["pair"],r["who"][-1]):r for r in B.values()}; out={}
K="rate rng move start end word_cv final_len fw_db dyn".split()
for tl in("de","en"):
    ty=lambda t:t[-1]; H=[r for r in A.values() if r["tl"]==tl and r["kind"]=="human" and not r["who"].startswith("cre")]
    M={(q,k):(np.median([r["f"][k] for r in H if ty(r["text"])==q and k in r["f"]]),np.std([r["f"][k] for r in H if ty(r["text"])==q and k in r["f"]])) for q in ".?!" for k in K}
    dist=lambda r:np.mean([abs(r["f"][k]-M[(ty(r["text"]),k)][0])/M[(ty(r["text"]),k)][1] for k in K if k in r["f"]])
    print(tl,"люди между собой",round(float(np.median([dist(r) for r in H])),2))
    for g in "fm":
        P=[(dist(V[(tl,r["pair"],g)]),dist(r)) for r in C.values() if r["tl"]==tl and r["who"][-1]==g and (tl,r["pair"],g) in V]; a,b=np.array(P).T
        out[tl+g]=[round(float(np.median(a)),2),round(float(np.median(b)),2),len(P),round(float(wilcoxon(a,b).pvalue),3)]; print(" ",tl,g,"v5",out[tl+g][0],"спокойный",out[tl+g][1],"ближе у",int((b<a).sum()),"из",len(P),"p",out[tl+g][3])
json.dump(out,open("dist.json","w"))
