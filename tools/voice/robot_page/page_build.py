import json,os,sys,subprocess,random,csv,re,numpy as np
S="/tmp/claude-0/-home-claude-homework/24c05e0b-77a1-5210-ae5e-9d5006b818fb/scratchpad/"; V="/home/claude/vc/tools/voice/"; H="/home/claude/homework"
sys.path.insert(0,V); from g3_topic import female
out=S+"robot/"; os.makedirs(out+"a",exist_ok=True); r=random.Random(5)
def blob(rel,dst): open(dst,"wb").write(subprocess.run(["git","-C",H,"show","349bc0b55:words/audio/"+rel],capture_output=True,check=True).stdout)
E={t:json.load(open(V+f"g3_ex_texts_{t}.json")) for t in("de","en")}
ours=[("de",h) for h in "txpf72j28v 7ymy12samd 23gjh2h7ugs 1fa24lgnd4w ygdb9qgpbq 8tdlg7w486".split()]+[("en",h) for h in "5c11pl9vjy 1gzjm33ajbu 15s79mq8dki jg76qv9vd1 xud5rwz0qm r8zgc0crqm".split()]
C=[]; os.makedirs(S+"src",exist_ok=True)
for tl,h in ours: f=S+f"src/o_{h}.mp3"; blob(f"{tl}/ex/{h}.mp3",f); C.append(dict(tl=tl,text=E[tl][h][0],src=f,kind="v5",ref=f"{tl}/ex/{h}",g=E[tl][h][1]))
Q={x[2]:x for x in json.load(open(S+"tat/q.json"))}
for a in "694888 745513 34736 946485 961993 1099988".split(): x=Q[a]; C.append(dict(tl="de" if x[3] in("MisterTrouser","Yeti") else "en",text=x[1],src=S+f"tat/h/{a}.mp3",kind="human",ref=f"Tatoeba {a} {x[3]} {x[4]}"))
# женские: EmoDB (актриса, самые естественные), CREMA-D
T={"a02":"Das will sie am Mittwoch abgeben.","a07":"In sieben Stunden wird es soweit sein.","b09":"Ich will das eben wegbringen und dann mit Karl was trinken gehen.","a04":"Heute Abend könnte ich es ihm sagen."}
sp={x["speaker"]:x["gender"] for x in csv.DictReader(open(S+"emo/edb/emodb_2.0/db.speaker.csv"))}; em={x["file"]:x for x in csv.DictReader(open(S+"emo/edb/emodb_2.0/db.emotion.csv"))}
F=[x for x in csv.DictReader(open(S+"emo/edb/emodb_2.0/db.files.csv")) if sp[x["speaker"]]=="female" and em.get(x["file"],{}).get("emotion") in("neutral","happiness")]
used=set()
for s in("a02","a07","b09"):
    k=sorted([x for x in F if x["transcription"]==s and x["speaker"] not in used and em[x["file"]]["emotion"]==("happiness" if s=="b09" else "neutral")],key=lambda x:-float(em[x["file"]]["emotion.naturalness"] or 0))[0]; used.add(k["speaker"])
    C.append(dict(tl="de",text=T[s],src=S+"emo/edb/emodb_2.0/"+k["file"],kind="human",ref="EmoDB "+k["file"]))
D={d["ActorID"]:d for d in csv.DictReader(open(S+"emo/dem.csv"))}; A=sorted({f[:4] for f in os.listdir(S+"emo/cre") if D[f[:4]]["Sex"]=="Female"}); r.shuffle(A)
for a,(c,e,t) in zip(A,[("ITH","NEU","I think I have a doctor's appointment."),("DFA","HAP","Don't forget a jacket."),("MTI","NEU","Maybe tomorrow it will be cold.")]): C.append(dict(tl="en",text=t,src=S+f"emo/cre/{a}_{c}_{e}_XX.wav",kind="human",ref=f"CREMA-D {a}_{c}_{e}"))
r.shuffle(C); rn=np.random.default_rng(1)
def load(f,sr): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32).copy()
def trim(x,sr):
    n=sr//100; db=10*np.log10((x[:len(x)//n*n].reshape(-1,n)**2).mean(1)+1e-10); k=np.where(db>np.percentile(db,95)-32)[0]; return x[max(0,k[0]*n-sr//12):min(len(x),k[-1]*n+sr//6)]
for i,c in enumerate(C):
    x=trim(load(c["src"],16000),16000); act=np.abs(x)>np.abs(x).max()*.05; x*=10**(-21/20)/np.sqrt((x[act]**2).mean()); x*=min(1,.95/np.abs(x).max())
    w=np.cumsum(rn.normal(size=len(x)+9600)); w-=np.convolve(w,np.ones(400)/400,"same"); w=w/w.std()*10**(-56/20)     # один и тот же тихий фон у всех
    k=int(.03*16000); x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k); y=w.copy(); y[4800:4800+len(x)]+=x
    c["id"]=f"c{i+1:02d}"; subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar","16000","-ac","1","-i","-","-ar","24000","-b:a","64k",out+f"a/{c['id']}.mp3"],input=y.astype(np.float32).tobytes(),check=True); c["dur"]=round(len(x)/16000,2)
L=[]
for tl,n in(("de",5),("de",6),("en",5)):
    X=[x for x in json.load(open(f"{H}/words/data/tx/{tl}/T{n:03d}.json"))["texts"] if x["kind"]=="dlg"][0]; ix=json.load(open(f"{H}/words/audio/{tl}/index.json")); R=[]
    for j,l in enumerate(X["lines"]):
        k=re.sub(r"\s+"," ",re.sub(r"[„“”\"«»]","",l["s"])).strip().lower(); g="f" if female(l["w"],X.get("who")) else "m"; i=f"{tl}{n}_{j:02d}"; blob(f"{tl}/{g}/{ix[k]}.mp3",out+f"a/{i}.mp3"); R.append([i,(X.get("who") or {}).get(l["w"],l["w"].title()),l["s"]])
    L.append({"tl":tl,"t":X.get("t"),"l":R})
json.dump(C,open(S+"robot_key.json","w"),ensure_ascii=False,indent=0); json.dump({"c":[[c["id"],c["tl"],c["text"]] for c in C],"d":L},open(S+"robot_data.json","w"),ensure_ascii=False)
for c in C: print(c["id"],c["tl"],c["kind"],c["dur"],c["text"],"|",c["ref"])
