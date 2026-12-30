import sys,re,collections,json
F=0;a,b=int(sys.argv[2]),int(sys.argv[3]);D={};t=None;S=collections.Counter();TH={int(l.split(' | ')[0]):l for l in open('/tmp/ag/themen2.txt')}
def stamm(w): w=re.sub(r'^(der|die|das|sich|an?|the|to|some) ','',w.strip());w=re.split(r'[ (/]',w)[-1] if len(w.split())>1 else w;return w.lower()[:max(4,len(w)-3)]
for n,l in enumerate(open(sys.argv[1],encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    if l[0]=='G': t=int(l[2:]);D[t]=['',[],[]];continue
    r=l[2:].split('|')
    if l[0] not in 'S?+-' or len(r)!=(5 if l[0]=='?' else 4) or l[0]=='?' and r[0] not in '123' or any(not x.strip() for x in r): print(n,'формат',l[:80]);F+=1;continue
    D[t][0]+=l[0]
    if l[0]=='S':
        D[t][1].append(r[0]);D[t][2].append(r[1]);S[' '.join(r[0].split()[:3])]+=len(D[t][1])==1
        if max(len(r[0]),len(r[1]))>150: print(n,'длинно',max(len(r[0]),len(r[1])));F+=1
for i in range(a,b+1):
    if i not in D or D[i][0]!='SSS?+--?+--': print('тема',i,D.get(i,['нет'])[0]);F+=1;continue
    L=TH[i].rstrip().split(' | ')
    for k,p in((1,4),(2,5)):
        w=[stamm(x) for x in L[p][4:].split(';')];s=' '.join(D[i][k]).lower();c=sum(x in s for x in w)
        if c<3: print('тема',i,'мало слов темы',['','DE','EN'][k],c);F+=1
for k,v in S.items():
    if v>4: print('часто начинается:',k,v);F+=1
print('замечаний',F)
