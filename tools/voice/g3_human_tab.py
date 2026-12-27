import json,csv,numpy as np
from scipy.stats import wilcoxon
S="/tmp/claude-0/-home-claude-homework/24c05e0b-77a1-5210-ae5e-9d5006b818fb/scratchpad/"
A=json.load(open("f_h.json"));B=json.load(open("f_v.json")); sp={"edb"+x["speaker"]:x["gender"][0] for x in csv.DictReader(open(S+"emo/edb/emodb_2.0/db.speaker.csv"))}; sp.update({"cre"+d["ActorID"]:d["Sex"][0].lower() for d in csv.DictReader(open(S+"emo/dem.csv"))})
V={(r["tl"],r["pair"],r["who"][-1]):r["f"] for r in B.values()}; out={}
for tl in("de","en"):
  for name,sel in(("люди Tatoeba",lambda r:not r["who"].startswith(("edb","cre"))),("актёры",lambda r:r["who"].startswith(("edb","cre")) and r["kind"]=="human"),("актёры: радость",lambda r:r["kind"]=="happy")):
    H=[r for r in A.values() if r["tl"]==tl and sel(r)]; print("==",tl,name,len(H)); 
    for k in "rate artic pauses pause_s rng sd move start end slope dyn word_cv reduce final_len focus fw_db".split():
        P=[(r["who"],r["f"][k],V[(tl,r["pair"],sp.get(r["who"],"m"))][k]) for r in H if k in r["f"] and k in V.get((tl,r["pair"],sp.get(r["who"],"m")),{})]
        h=np.array([p[1] for p in P]);v=np.array([p[2] for p in P]);d=v-h; W=[np.median([p[2]-p[1] for p in P if p[0]==w]) for w in {p[0] for p in P}]; s=np.sign(np.median(d)) or 1
        # p — по чтецам, а не по фразам: чтецов мало
        print(f"{k:10s} люди {np.median(h):7.2f} [{np.percentile(h,25):6.2f}…{np.percentile(h,75):6.2f}]  v5 {np.median(v):7.2f}  разница {np.median(d):+6.2f}  эффект {d.mean()/h.std():+.2f}  чтецов в ту же сторону {sum(np.sign(w)==s for w in W)}/{len(W)}")
        out[f"{tl}|{name}|{k}"]=[round(float(x),3) for x in(np.median(h),np.median(v),np.median(d),d.mean()/h.std())]+[int(sum(np.sign(w)==s for w in W)),len(W),len(P)]
json.dump(out,open("tab.json","w"),ensure_ascii=False,indent=0)
