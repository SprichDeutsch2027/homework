#!/usr/bin/env python3
"""Темы 101–750 в городе: где проходит урок (stadt/t/stunde.json {de|en:{тема: место}}) и английские слова тем (stadt/t/en/wNNN.json).
Английские слова — из words/data/sprint/en_*.json (12 тыс. с примерами): к теме — по общему переводу с немецкой темой, потом по миру (код 01–25), остальные — в темы своего уровня, где слов меньше."""
import json,re,collections,os
R=os.path.dirname(os.path.abspath(__file__))+'/../../'
W=json.load(open(R+'welt/t/index.json'));IX=json.load(open(R+'stadt/t/index.json'));INFO={x[0]:x for x in W}
nz=lambda s:re.sub(r'\(.*?\)','',(s or '').lower().replace('ё','е')).strip()
tk=lambda s:{x.strip() for x in re.split(r'[,;/]',nz(s)) if len(x.strip())>2}
DW={x[0]:json.load(open(R+f'welt/t/{x[0]:03d}.json'))['w'] for x in W}
rt=collections.defaultdict(set);ut=collections.defaultdict(set)
for i,L in DW.items():
    for w in L:
        for t in tk(w[2]): rt[t].add(i)
        for t in tk(w[1]): ut[t].add(i)
RG=['A1','A2','A2-B1','B1','B2','C1'];rg=lambda l:{'A1':0,'A2':1,'A2-B1':2,'B1':3,'B2':4,'C1':5,'C2':5}[l]
EN={i:[] for i in INFO};rest=[];gesehen=set()
def form(w,s):
    k=re.sub(r'^(to|a|an|the|some) ','',w.lower());low=s.lower();UN={'be':r"(am|is|are|was|were|been|being|be)"}
    m=re.search(r'\b'+re.escape(k)+r'(s|es|ed|d|ing|er|est|ly)?\b',low)
    if not m and ' ' not in k and len(k)>3: m=re.search(r'\b'+re.escape(k[:-1])+r'\w{0,4}\b',low)
    if not m and ' ' in k:
        a=k.split();m=re.search(r'\b'+re.escape(a[0][:max(3,len(a[0])-1)])+r'\w{0,4} '+re.escape(' '.join(a[1:]))+r'\b',low)
    return (m.start(),m.end()-m.start()) if m else (-1,0)
def art(w): return 'v' if w.startswith('to ') else 'n' if re.match(r'(a|an|the|some) ',w) else 'p' if ' ' in w else 'a'
for L in('A1','A2','B1','B2','C1','C2'):
    for w in json.load(open(R+f'words/data/sprint/en_{L}.json'))['w']:
        k=w[0].lower()
        if k in gesehen: continue
        gesehen.add(k);a,n=form(w[0],w[4]) if w[4] else (-1,0)
        e=[w[0],w[1],w[2],w[4] or w[0],a,n,w[5] or w[1],w[6] or w[2],art(w[0]),L,'']
        s=collections.Counter()
        for t in tk(w[2]):
            for i in rt.get(t,()): s[i]+=1
        for t in tk(w[1]):
            for i in ut.get(t,()): s[i]+=1
        C=[(v+(1 if INFO[i][2]==w[3] else 0)-abs(rg(INFO[i][3])-rg(L))*.35,i) for i,v in s.items() if v>=2]
        rest.append((max(v for v,_ in C) if C else 0,[i for v,i in C if C and v>=max(x for x,_ in C)-.5],w[3],e))
rest.sort(key=lambda x:-x[0]);MAX=34
HAB={i:{q[0].lower() for q in d['w']+d['d']} for i in range(1,101) for d in [json.load(open(R+f'stadt/t/en/{i:03d}.json'))]} # слова, которые уже есть в местах 1–100
ALT=set().union(*HAB.values())
def wohin(K): K=[i for i in K if i>100];return min(K,key=lambda i:len(EN[i])) if K else None
for g,K,code,e in rest:
    if e[0].lower() in ALT or re.sub(r'^(an?|the) ','',e[0].lower()) in ALT: continue
    if e[9]=='C2' and not K and not code: continue   # редкие слова без темы не берём
    if not code and K: code=INFO[K[0]][2]
    i=wohin([i for i in K if len(EN[i])<MAX]) if K else None
    if i is None and code: i=wohin([x[0] for x in W if x[2]==code and abs(rg(x[3])-rg(e[9]))<=1 and len(EN[x[0]])<MAX])
    if i is None: i=wohin([x[0] for x in W if abs(rg(x[3])-rg(e[9]))<=(1 if rg(e[9])<4 else 0) and len(EN[x[0]])<MAX+20]) or wohin([x[0] for x in W])
    EN[i].append(e)
os.makedirs(R+'stadt/t/en',exist_ok=True)
for i,L in EN.items():
    if i>100: json.dump({'id':i,'w':L},open(R+f'stadt/t/en/w{i}.json','w'),ensure_ascii=False,separators=(',',':'))
# место урока: свой мир, общие слова с вещами места, без повторов подряд
kopf=lambda w:re.sub(r'^(der|die|das|sich|an?|the|to|some) ','',w.lower())
NAH={'21':[100,3,6,16,53,89],'22':[1,17,47,84,83,6],'19':[100,3,86,6,4,17],'20':[86,89,16,50,53],'12':[10,41,76,49,93,24],'11':[28,49,24,93,10],'10':[81,82,31,59,87],'23':[47,97,98,6,29],'05':[49,27,53,20,7],'16':[71,72,17,1],'17':[48,92,72,88],'24':[73,95,35,5,76],'08':[34,78,3,2,77],'04':[20,21,55,56,43]}   # миры, где своих мест мало: родственные места
OUT={}
for tl in('de','en'):
    P={}
    for x in IX[tl]:
        if x[0]>100: continue
        d=json.load(open(R+f'stadt/t/{tl}/{x[0]:03d}.json'));P[x[0]]=({kopf(q[0]) for q in d['d']},{kopf(q[0]) for q in d['w']},x[1])
    N=collections.Counter();O=OUT[tl]={};alt=[]
    for x in W:
        i=x[0]
        if i<=100: continue
        S={kopf(w[0]) for w in (DW[i] if tl=='de' else EN[i])};txt=' '.join(S)+' '+x[1].lower();b=[]
        for p,(d,w,ort) in P.items():
            v=(2.4 if INFO[p][2]==x[2] else 2.1 if p in NAH.get(x[2],()) else 0)+1.1*sum(1 for q in d if q in S or len(q)>4 and q in txt)+.25*len(S&w)-.3*N[p]-(3 if ort in alt[-6:] else 0);b.append((v,-p,p,ort))
        v,_,p,ort=max(b);N[p]+=1;alt.append(ort);O[i]=p
    print(tl,'уроков',len(O),'мест',len(N),'больше всего',N.most_common(3))
json.dump(OUT,open(R+'stadt/t/stunde.json','w'),separators=(',',':'))
n=[len(EN[i]) for i in EN if i>100];print('английских слов в темах 101–750:',sum(n),'на тему',min(n),'–',max(n))
print([ (INFO[i][1],[e[0] for e in EN[i][:12]]) for i in (101,212,345,500)])
