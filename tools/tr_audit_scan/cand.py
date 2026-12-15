import json, glob, re, collections, sys
import os; R=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); tl=sys.argv[1]
TR={}
for f in glob.glob(f"{R}/words/data/tr2/{tl}/l*.json"): TR.update(json.load(open(f)))
art=re.compile(r"^(der|die|das|the|a|an|to|sich)\s+",re.I)
TD = R+("/words/data/topics/" if tl=="de" else "/words/data_en/topics/")
CUR=collections.defaultdict(list)
for f in sorted(glob.glob(TD+"T*.json")):
    for w in json.load(open(f)).get("words",[]):
        if not w.get("tr") or w.get("lvl","") not in ("A1","A2","B1","B2"): continue
        if w.get("first") and w.get("first")!=int(re.sub(r"\D","",f.split("/")[-1])): continue   # повтор слова — берём из первой темы
        k=art.sub("",art.sub("",w["w"])).split(",")[0].strip()
        CUR[k].append((w["tr"].get("ru",""),w["tr"].get("uk",""),w["lvl"],w.get("pos","")))
toks=lambda s: {x[:5] for x in re.findall(r"[а-яёіїєґ]{3,}",s.lower())}
by=collections.defaultdict(list)
for i,v in TR.items(): by[v[0]].append((i,v))
out=[]
for lem, L in by.items():
    if lem not in CUR: continue
    c=CUR[lem][0]
    for i,v in L:
        if not v[1]: out.append([lem,i,v[3],v[1],v[2],c[0],c[1],c[2],"empty"]); continue
        if not (toks(v[1]) & toks(c[0])): out.append([lem,i,v[3],v[1],v[2],c[0],c[1],c[2],""])
out.sort(key=lambda x:-x[2])
json.dump(out,open(f"/tmp/tr_audit/cand_{tl}.json","w"),ensure_ascii=False)
print(tl,len(out))
