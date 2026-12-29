import json,sys,numpy as np,collections
from scipy.stats import wilcoxon
R=json.load(open(sys.argv[1])); G=collections.defaultdict(lambda:collections.defaultdict(list))
for k,v in R.items():
    l,i=k.split("|"); G[l][i.split("__")[0]].append(v)
def show(n,D,flt=""):
    K=[k for k in D if flt in k]; V=[x for k in K for x in D[k]]
    if not V: return
    m=lambda q:np.median([x[q] for x in V]); print(f"{n:16s} дублей {len(V):3d} точно {sum(x['wer']==0 for x in V):3d} | хоть один точный {sum(any(x['wer']==0 for x in D[k]) for k in K)}/{len(K)} | f0 {m('f0'):.0f} разброс {np.std([12*np.log2(x['f0']/m('f0')) for x in V if x['f0']]):.1f}пт размах {m('rng'):.1f} темп {m('tempo'):.2f} фронт {m('front'):.1f} грязь {m('hiss'):.1f} голос {m('spk'):.2f} (мин {min(x['spk'] for x in V):.2f})")
for l in G:
    show(l,G[l])
    if l!="t46": show(l+" радость",G[l],"_la"); show(l+" сочувств",G[l],"_lb")
print("ошибки:"); 
for k,v in R.items():
    if v["wer"]>0: print(" ",k,"|",v["text"],"→",v["heard"][:90])
