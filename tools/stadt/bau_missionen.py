#!/usr/bin/env python3
"""«Миссии»: missionen.txt → stadt/t/<de|en>/mission.json; реплики для записи — /tmp/rb/stimmen_mission.json. Формат — в начале missionen.txt."""
import json,os,re
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../../');Z={t:[] for t in('de','en')};ST=[];KL=set(f[2:-4] for f in os.listdir('stadt/b') if f[0]=='m')&set(f[2:-4] for f in os.listdir('stadt/b') if f[0]=='f')
GEF=set(re.findall(r'(\w+):PAAR',open('stadt/buehne.js',encoding='utf8').read()));NG={'froh','frage','sorge','alarm','stolz'};FX={'dunkel','rot','beben','hell','kalt','warm','traum','konfetti',''}
def z(r,n=4,m=None):
    q=[x.strip() for x in r.split('|')];assert len(q)==n or m and len(q)==m,(nr,len(q),r[:120]);return q
def ruf(v,q):
    for i,t in enumerate(('de','en')): ST.append([t,v,q[i]])
for nr,l in enumerate(open('tools/stadt/missionen.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l or l[0]=='#': continue
    k,r=l[0],l[2:]
    if k=='M':
        q=z(r,9);assert q[1] in 'ZS';assert os.path.exists(f'stadt/o/{q[4]}_k.webp') or os.path.exists(f'/tmp/g/{q[4]}.png'),(nr,q[4])
        for i,t in enumerate(('de','en')): Z[t].append({'id':q[0],'s':q[1],'lv':q[2],'th':[int(x) for x in q[3].split()],'o':q[4],'t':[q[5+i],q[7],q[8]],'P':{},'A':[]})
        ort=q[4];continue
    if k=='P': q=z(r);[Z[t][-1]['P'].update({q[0]:[q[1],q[2+i]]}) for i,t in enumerate(('de','en'))];assert os.path.exists(f'stadt/p/{q[1]}.glb'),q;continue
    sx=lambda c:'f' if c=='N' or 'female' in Z['de'][-1]['P'][c][0] or 'child' in Z['de'][-1]['P'][c][0] else 'm'
    for i,t in enumerate(('de','en')):
        A=Z[t][-1]['A'];g=lambda q:[q[i],q[2],q[3]];erst=i==0
        if k=='O': A.append(['o',r]);ort=r
        elif k=='X': assert r in FX,nr;A.append(['x',r])
        elif k=='R':
            q=z(r,6);q[1]={'nervoes':'angst'}.get(q[1],q[1]);assert q[1] in (NG if q[0]=='N' else GEF|{'ruhig'}),(nr,q[1]);A.append(['r',q[0],q[1],g(q[2:])]);erst and ruf(sx(q[0]),q[2:]);wer=q[0]
        elif k=='W': A.append(['w',[]])
        elif k=='A': A[-1][1].append({'e':g(z(r))});erst and ruf('f',z(r))
        elif k=='L': A[-1][1][-1]['l']=g(z(r));erst and ruf('m',z(r))
        elif k=='C':
            q=(r.split('|')+['',''])[:3];p=q[2] or wer;assert (q[0] in NG if p=='N' else q[0] in KL|{'weg'}) and q[1] in FX,(nr,q);A[-1][1][-1].update({'c':q[0],'k':q[1],'p':p});rk=p
        elif k=='K': A[-1][1][-1]['r']=g(z(r));erst and ruf(sx(rk),z(r))
        elif k=='Q': A[-1][1][-1]['q']=g(z(r));erst and ruf('f',z(r))
        elif k=='F':
            d=json.load(open(f'stadt/t/de/{ort}.json'))['d'];e=json.load(open(f'stadt/t/en/{ort}.json'))['d'];j=[x[0] for x in d].index(r);A.append(['f',(d if t=='de' else e)[j][0]])
        elif k in 'fg': A[-1].append(g(z(r)));erst and ruf(sx(wer),z(r))
        elif k=='N': q=z(r,6);A.append(['n',q[0],g(q[2:]),q[1],None,[],None,None]);erst and ruf(sx(q[0]),q[2:])
        elif k=='I': A[-1][7]=g(z(r));erst and ruf('f',z(r))
        elif k=='n': A[-1][4]=g(z(r));erst and ruf('f',z(r))
        elif k=='+': A[-1][5].insert(0,g(z(r)));erst and ruf('m',z(r))
        elif k=='-': A[-1][5].append([z(r,2)[i],'',''])
        elif k=='!': A[-1][6]=g(z(r));erst and ruf('f',z(r))
        elif k=='B': q=z(r,5);A.append(['b',q[0],g(q[1:])]);erst and ruf('m',q[1:])
        elif k=='Z': q=z(r,5);A.append(['z',q[0],g(q[1:]),[]]);erst and ruf(sx(q[0]),q[1:])
        elif k=='z': A[-1][3].append(g(z(r)));erst and ruf('f',z(r))
        else: raise SystemExit((nr,l))
for t in Z:
    n=0
    for m in Z[t]:
        for a in m['A']:
            if a[0]=='w': assert len(a[1])==3 and all(set(x)=={'e','l','c','k','p','r','q'} for x in a[1]),(m['id'],a);n+=3
            if a[0]=='n': assert None not in a and len(a[5])==3,(m['id'],a);n+=1
            if a[0]=='f': assert len(a)==4
            if a[0]=='b': k=len(a[2][0].split());assert 3<=k<=10,(m['id'],a[2][0],k)
    W=[x['e'][0] for m in Z[t] for a in m['A'] if a[0]=='w' for x in a[1]]+[a[7][0] for m in Z[t] for a in m['A'] if a[0]=='n'];print(t,'миссий',len(Z[t]),'выражений',len(set(W)),'повторы',{w for w in W if W.count(w)>1})
    json.dump({'M':Z[t]},open(f'stadt/t/{t}/mission.json','w'),ensure_ascii=False,separators=(',',':'));print(os.path.getsize(f'stadt/t/{t}/mission.json')//1024,'К')
U=[];S=set()
for x in ST:
    if (x[0],x[2]) not in S: S.add((x[0],x[2]));U.append(x)
json.dump(U,open('/tmp/rb/stimmen_mission.json','w'),ensure_ascii=False);print('реплик',len(U))
