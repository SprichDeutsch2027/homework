import json, glob, re, collections, sys
import os; R=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
tl=sys.argv[1]
TD = R+("/words/data/topics/" if tl=="de" else "/words/data_en/topics/")
CUR=collections.defaultdict(list); LV={}
art=re.compile(r"^(der|die|das|the|a|an|to|sich)\s+",re.I)
for f in glob.glob(TD+"T*.json"):
    d=json.load(open(f))
    for w in d.get("words",[]):
        if not w.get("tr"): continue
        k=art.sub("",art.sub("",w["w"])).split(",")[0].strip().lower()
        CUR[k].append((w["tr"].get("ru",""),w["tr"].get("uk",""),w.get("lvl","")))
        LV.setdefault(k,w.get("lvl",""))
for f in glob.glob(R+"/lessons/*/meta.json"):
    m=json.load(open(f))
    for x in m.get("words2",[]):
        k=art.sub("",art.sub("",x["w"])).split(",")[0].strip().lower(); CUR[k].append((x.get("ru",""),x.get("uk",""),"L"))
res=json.load(open(f"/tmp/tr_audit/res_{tl}.json"))
toks=lambda s: set(re.findall(r"[а-яёіїєґ]{3,}",s.lower()))
stem=lambda w: w[:5]
def overlap(a,b):
    A={stem(x) for x in toks(a)}; B={stem(x) for x in toks(b)}
    return bool(A&B)
flags=[]
for w,n,s,lem,ru,uk,part,name in res:
    if name or part: continue
    k=art.sub("",lem or "").lower().strip()
    why=[]
    if k in CUR and ru:
        if not any(overlap(ru,c[0]) for c in CUR[k]): why.append("CUR≠: "+" | ".join(sorted({c[0] for c in CUR[k]}))[:80])
    if ru and (re.search(r"[A-Za-z]",ru) and not re.search(r"\(=|Sie|Ihnen|on Monday",ru)): why.append("латиница")
    if ru and len(re.sub(r"[^а-яё]","",ru.lower()))<=2 and w.lower() not in ("ich","du","er","es","wir","und","i","a","in"): why.append("коротко")
    if ru and not uk: why.append("нет uk")
    if not ru: why.append("нет перевода")
    if lem and w[0].islower() and lem[0].isupper() and lem.lower()!=w.lower() and not s.startswith(w): why.append("лемма с большой")
    if lem and w[0].isupper() and lem[0].islower() and not s.startswith(w) and tl=="de": why.append("сущ→не сущ")
    if why: flags.append([w,n,lem,ru,uk,"; ".join(why),s[:90]])
json.dump(flags,open(f"/tmp/tr_audit/flags_{tl}.json","w"),ensure_ascii=False)
c=collections.Counter(x.split(":")[0] for f in flags for x in f[5].split("; "))
print(tl,len(res),len(flags),c.most_common())
