#!/usr/bin/env python3
# Намерения на улице: tools/stadt/wille.txt → stadt/t/{de,en}/wille.json (формат — в начале wille.txt). --pruef — только проверка: каждая фраза должна привести именно к своему намерению.
import sys,re,json,os
W=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(W));sys.path.insert(0,W)
from bau_ablauf import norm,trifft,gruppen,MV,GF
KY=re.compile('[а-яіїєґё]',re.I);TAT='vor zurueck seite zu blick dreh kopf um nick schuettel tief auf sitz huepf steh fx fund handy karte wurf taler zahl tram geh ort heim rede fern pov laut nimm leg mark unmark rieseln'.split()
A={};O=[];D={'de':[],'en':[]};S={'de':{},'en':{}};F=[];tl=None;w=None
def er(i,t):F.append(f'✗ {i}: {t}')
def drei(i,L):
    L=[x.strip() for x in L]
    if len(L)!=3 or not all(L):er(i,'нужно tl|uk|ru: '+'|'.join(L)[:80]);return(L+['','',''])[:3]
    if KY.search(L[0]):er(i,'кириллица в tl')
    if re.search('[ыэъё]',L[1],re.I):er(i,'русские буквы в uk: '+L[1])
    if re.search('[іїєґ]',L[2],re.I):er(i,'украинские буквы в ru: '+L[2])
    if re.search(r'\d',L[0]):er(i,'цифры: '+L[0])
    return L
Z=[(i+n,z.strip()) for n,d in((0,'wille.txt'),(10000,'wille2.txt')) for i,z in enumerate(open(f'{W}/{d}',encoding='utf-8'),1)]   # строки wille2.txt — с 10000
def tun(i,L):
    for t in L:
        if t.split(':')[0] not in TAT:er(i,'действие '+t)
        if t[:4]=='pov:' and not os.path.exists(f'{R}/stadt/h/{t[4:]}.webp'):er(i,'нет снимка '+t)
def bed(i,b):
    for t in b.split():
        if not re.fullmatch('(steh|sitz|hock)(/(steh|sitz|hock))*|leer|hand:[a-z]+|!?f:[a-z]+',t):er(i,'условие '+t)
    return b
for i,z in Z:   # сначала все A, потом замены B
    k,_,r=z.partition(' ');L=[x.strip() for x in r.split('|')]+['']*4
    if k=='A':
        if L[0] in A:er(i,'A дважды: '+L[0])
        A[L[0]]=dict(th=L[1],a=L[2].split(),h=L[3],b=bed(i,L[4]));tun(i,A[L[0]]['a'])
for i,z in Z:
    k,_,r=z.partition(' ');L=[x.strip() for x in r.split('|')]+['']*4
    if k=='B':
        if L[0] not in A:er(i,'B без A: '+L[0]);continue
        A[L[0]].update(a=L[1].split(),h=L[2] or A[L[0]]['h'],b=bed(i,L[3]));tun(i,A[L[0]]['a'])
for i,z in Z:
    if not z or z[0]=='#':continue
    k,_,r=z.partition(' ');L=[x.strip() for x in r.split('|')]
    if k=='TL':tl=r.strip()
    elif k in 'AB':pass
    elif k=='O':O.append(L) if len(L)==7 else er(i,'O: 7 полей, а тут %d'%len(L))
    elif k=='S':S[tl][L[0]]=(S[tl].get(L[0]) or [])+[drei(i,L[1:]) if len(L)==4 else L[1:]]
    elif k=='W':
        if L[0] not in A:er(i,'нет A для '+L[0])
        if any(x['id']==L[0] for x in D[tl]):er(i,'W дважды: '+L[0])
        a=A.get(L[0],dict(th='',a=[],h='',b=''));w=dict(id=L[0],k=L[1],th=a['th'],a=a['a'],h=a['h'],b=a['b'],m=[],l=[],r=None,n=None,z=i);D[tl].append(w)
    elif k=='~':w['m']=gruppen(r)
    elif k=='=':w['l'].append(drei(i,L) if len(L)>1 else L)
    elif k=='>':
        if len(L)!=6:er(i,'> 6 полей');continue
        if L[0] not in('-','P','M'):er(i,'кто '+L[0])
        if L[1] not in GF:er(i,'чувство '+L[1])
        if L[2] not in MV:er(i,'движение '+L[2])
        w['r']=[L[0],L[1],L[2],drei(i,L[3:])]
    elif k=='?':
        x=next((x for x in D[tl] if x['id']==L[0]),None)
        if not x or len(L)!=8:er(i,'? 8 полей и готовое намерение');continue
        x['r2']=[bed(i,L[1]),L[2],L[3],L[4],drei(i,L[5:])]
    elif k=='%':
        w['n']=L
        if len(L)!=2:er(i,'% uk|ru')
    else:er(i,'строка '+z[:40])
def wert(G,s):return sum(3+max([0]+[len(re.sub('[* ]','',p)) for p in g if trifft([[p]],s)]) for g in G)
GEHT=[l for l in open(R+'/stadt/wille.js',encoding='utf-8') if l.startswith('const GEHT')][0]
GE={t:re.findall(r"'([^']+)'",re.search(t+r":\[(.*?)\]",GEHT).group(1)) for t in('de','en')}
for t in D:
    P=[[p.strip() for p in x[1 if t=='de' else 2].split(',')] for x in O]
    for w in D[t]:
        if not w['r'] or not w['n'] or not w['l'] or not w['m']:er(w['z'],w['id']+': не всё заполнено');continue
        for l in w['l']:
            if not trifft(w['m'],l[0]):er(w['z'],f"{t} {w['id']}: не узнаётся «{l[0]}»");continue
            n=wert(w['m'],l[0]);x=max(((wert(v['m'],l[0]),v['id']) for v in D[t] if v is not w and v['m'] and trifft(v['m'],l[0])),default=(0,''))
            if x[0]>=n:er(w['z'],f"{t} {w['id']}: «{l[0]}» перехватывает {x[1]} ({x[0]}≥{n})")
            for q,o in zip(P,O):
                if trifft([q],l[0]) and trifft([GE[t]],l[0]) and wert([q],l[0])+4>n:er(w['z'],f"{t} {w['id']}: «{l[0]}» перехватывает место {o[0]}")
    f=set(A)-{w['id'] for w in D[t]}
    if f:print(t,'нет текста для:',' '.join(sorted(f)))
print('\n'.join(F[:90]));print({t:len(D[t]) for t in D},'мест',len(O),'замечаний',len(F))
if '--pruef' not in sys.argv:
    for t in D:
        e=t=='en';o=[dict(o=x[0],m=[p.strip() for p in x[1+e].split(',')],p=[x[3+e],x[5],x[6]]) for x in O]
        W_=[{k:v for k,v in w.items() if k!='z'} for w in D[t]];s={k:(v if k in('gut','fremd') else v[0]) for k,v in S[t].items()}
        json.dump(dict(W=W_,O=o,S=s),open(f'{R}/stadt/t/{t}/wille.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
