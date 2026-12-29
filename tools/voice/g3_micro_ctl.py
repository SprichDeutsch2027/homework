# Контроль к g3_micro.py: голос движка в «комнате» чтеца (шум того же уровня + отзвук 0,25 с) — какие отличия объясняются записью, а не голосом. Запускать в папке с items.json и f.json (g3_micro.py feats).
import sys,json,numpy as np
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from g3_micro import load,feats; from scipy.stats import wilcoxon; from scipy.signal import fftconvolve
I={i["id"]:i for i in json.load(open("items.json"))}; O=json.load(open("f.json")); rng=np.random.default_rng(1); R=json.load(open("ctl.json")) if len(sys.argv)>1 else {}
def room(x,air):      # шум комнаты того же уровня, что у чтеца этой фразы + короткий отзвук комнаты (RT60 0,25 с, −14 дБ)
    n=int(.25*24000); h=rng.standard_normal(n)*10**(-3*np.arange(n)/n); h/=np.sqrt((h**2).sum()); y=x+10**(-14/20)*fftconvolve(x,h)[:len(x)]
    w=np.fft.rfft(rng.standard_normal(len(x))); w/=np.maximum(np.fft.rfftfreq(len(x),1/24000),60)**.5; z=np.fft.irfft(w,len(x)); e=(y[:len(y)//48*48].reshape(-1,48)**2).mean(1); hi=np.percentile(np.convolve(e,np.ones(5)/5,"same"),95)
    return y+z/z.std()*np.sqrt(hi*10**(air/10))
if not R:
    for k,i in I.items():
        if not i["who"].startswith("v5"): continue
        h=O.get("h/"+i["pair"]); 
        if not h or k not in O: continue
        r=feats(room(load(i["src"]),h["air"]),i["text"]); 
        if r: R[k]={**r,"tl":i["tl"],"who":i["who"],"pair":i["pair"]}
    json.dump(R,open("ctl.json","w"))
for tl in("de","en"):
    for g in "fm":
        Q=[(O["h/"+r["pair"]],O[k],r) for k,r in R.items() if r["tl"]==tl and r["who"]=="v5_"+g]; print(tl,g,len(Q))
        for q in("jit","shim","micro","creak","effort","lift","decl","clos","burst","glide","hnr","air"):
            x=np.array([(a[q],b[q],c[q]) for a,b,c in Q if np.isfinite([a[q],b[q],c[q]]).all()]); m=np.median(x,0); print(f"   {q:7s} люди {m[0]:7.2f} | движок {m[1]:7.2f} | движок в такой же комнате {m[2]:7.2f} p {wilcoxon(x[:,2]-x[:,0]).pvalue:.4f}")
