import json, glob, re, sys, collections
import os; R=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); tl=sys.argv[1]
TR={}
for f in glob.glob(f"{R}/words/data/tr2/{tl}/l*.json"): TR.update(json.load(open(f)))
RD=json.load(open(f"{R}/words/data/read/{tl}.json"))["L"]; RL={}
for e in RD:
    if e[1] in ("A1","A2","B1","B2"): RL.setdefault(e[0],e[1])
first=lambda s: re.split(r"[,;]", re.sub(r"\([^)]*\)","",s or ""))[0].strip().lower()
VERB=re.compile(r"(ть|ться|ти|тись|чь|чься)$")
out=[]
for i,v in TR.items():
    lem,ru,uk,z=v[0],v[1],v[2],v[3] if len(v)>3 else 0
    if lem not in RL: continue
    f=first(ru); why=[]
    if re.search(r"\[\[|\]\]|\{\{",ru): why.append("разметка")
    if re.search(r"[A-Za-z]{3,}",ru) and not re.search(r"\(|sich|Bundes|möchte|Sie|on Monday",ru): why.append("латиница")
    if not ru: why.append("пусто")
    elif not uk: why.append("нет uk")
    if tl=="de":
        if lem[:1].isupper() and VERB.search(f) and not re.search(r"(ость|ье|ие|ия)$",f): why.append("сущ→глагол")
        if re.fullmatch(r"[a-zäöüß]+(en|eln|ern)",lem) and z>=30 and f and not VERB.search(f) and not re.search(r"^(sich|быть)",f) and len(f.split())<=3: why.append("глагол→не глагол")
    else:
        pass
    if f and len(re.sub(r"[^а-яё]","",f))<=2 and len(lem)>3: why.append("коротко")
    if why: out.append((z,lem,ru[:60],uk[:40],",".join(why),RL[lem]))
out.sort(key=lambda x:-x[0])
json.dump(out,open(f"/tmp/tr_audit/heur_{tl}.json","w"),ensure_ascii=False)
print(tl,len(out),collections.Counter(w for x in out for w in x[4].split(",")).most_common())
