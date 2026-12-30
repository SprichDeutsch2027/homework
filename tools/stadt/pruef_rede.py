import sys,re,collections
f=0;L=[l.rstrip('\n') for l in open(sys.argv[1],encoding='utf8') if l.strip() and l[0]!='#'];a,b=int(sys.argv[2]),int(sys.argv[3]);t=None;D={};S=collections.Counter();sagt=collections.Counter()
for n,l in enumerate(L,1):
    r=l[2:].split('|');soll=5 if l[0]=='T' else 4
    if l[0] not in 'TAR' or len(r)!=soll or any(not x.strip() for x in r): print(n,'формат',l[:80]);f+=1;continue
    if l[0]=='T':
        m=re.match(r'(\d+) x$',r[0])
        if not m: print(n,'T номер x',l[:40]);f+=1;continue
        t=int(m[1]);D[t]='';S[' '.join(r[1].split()[:3])]+=1;r=r[1:]
    else:
        D[t]+=l[0]
        if l[0]=='R': S['R '+' '.join(r[0].split()[:2])]+=1
    if len(r[0].split())>24: print(n,'длинно',r[0]);f+=1
    if re.search(r'\((ла|а|на|в)\)',l): print(n,'род');f+=1
    if re.search(r'\b(Sie|Ihnen)\b',r[0]) and re.search(r'(?<=[a-zäöüß,] )(Ihnen)\b',r[0]): print(n,'Sie',r[0]);f+=1
    sagt[r[0]]+=1
for i in range(a,b+1):
    if D.get(i)!='AAAR': print('тема',i,D.get(i));f+=1
for k,v in S.items():
    if v>(b-a)//8+1: print('часто начинается:',k,v);f+=1
for k,v in sagt.items():
    if v>1: print('повтор',k);f+=1
print('замечаний',f)
