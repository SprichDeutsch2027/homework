#!/usr/bin/env python3
# Телефон героя: tools/stadt/handy.txt → stadt/t/{de,en}/handy.json. Формат — в начале handy.txt. Узнавание — те же группы, что в ablauf (trifft/norm из bau_ablauf.py), плюс группа «-…»: этих слов быть не должно.
import re,json,os,sys
from bau_ablauf import trifft,norm,gruppen,R,W
TYP='chat gruppe sprach brief anzeige spam'.split();ST='gut ok kalt'.split();F=[]
er=lambda i,t:F.append(f'✗ {i}: {t}')
# «er»-формы об ученике или к ученику: прошедшее время после я/ти/ты и краткие прилагательные
GES=re.compile(r"(?:^|[\s«„(])(?:я|ти|ты)\s+(?:[^\s?!.,]+\s+){0,2}?[^\s?!.,]+(?:в|вся|ла|лася|лась|л|лся)(?=[\s?!.,…]|$)|\b(?:повинен|повинна|должен|должна|згоден|згодна|согласен|согласна|готовий|готова|готов|рад|рада|радий|впевнен\w*|уверен\w?|сам|сама)\b",re.I)
DU=re.compile(r"(?:^|[\s«„(])(?:ти|ты)\s+(?:[^\s?!.,]+\s+){0,2}?[^\s?!.,]+(?:в|вся|ла|лася|лась|л|лся)(?=[\s?!.,…]|$)",re.I)
def drei(i,L,ich=2):
    L=[x.strip() for x in L]
    if len(L)!=3 or not all(L):er(i,'нужно tl|uk|ru: '+'|'.join(L)[:80]);L=(L+['']*3)[:3]
    if re.search('[а-яіїєґ]',L[0],re.I):er(i,'кириллица в tl: '+L[0][:60])
    if re.search('[ыэъё]',L[1],re.I):er(i,'ru-буквы в uk: '+L[1][:60])
    if re.search('[іїєґ]',L[2],re.I):er(i,'uk-буквы в ru: '+L[2][:60])
    for x in L[1:]:
        if (GES if ich==1 else DU).search(x):er(i,'род ученика? '+x[:90])
    return L
D={};tl=None;h=a=None
for i,z in enumerate(open(W+'/handy.txt',encoding='utf-8'),1):
    z=z.strip()
    if not z or z[0]=='#':continue
    if z[0]=='@':tl=z[1:];D[tl]=dict(K={},B=[],E={},U={},H=[]);continue
    k,r=z[0],z[1:].strip();L=[x.strip() for x in r.split('|')];d=D[tl]
    if k=='K':
        if len(L)!=5:er(i,'K key|Name|uk|ru|farbe');continue
        d['K'][L[0]]=[L[1],L[2],L[3],int(L[4])]
    elif k=='B':d['B'].append([int(L[0]),float(L[1]),*drei(i,L[2:])])
    elif k=='E':d['E'].setdefault(L[0],[]).append(drei(i,L[1:]))
    elif k=='U':d['U'][L[0]]=drei(i,L[1:])
    elif k=='H':
        if len(L) not in(7,8):er(i,f'H: полей {len(L)}');continue
        h=dict(id=L[0],lv=L[1],y=L[2],k=L[3],t=drei(i,L[4:7]),N=[],I=[]);a=None
        if len(L)>7:h['w']=L[7]
        if L[2] not in TYP:er(i,'тип '+L[2])
        if L[3] not in d['K']:er(i,'нет K '+L[3])
        if L[0] in[x['id'] for x in d['H']]:er(i,'повтор id '+L[0])
        d['H'].append(h)
    elif k=='N':
        m=re.match(r'^([^|@]{2,20})@(.+)$',r);n=drei(i,(m[2] if m else r).split('|'));h['N'].append(n+([m[1]] if m else []))
    elif k=='I':
        a=dict(z=L[:2],s=L[2] if len(L)>2 else 'ok',m=[],o=[],l=[],nr=i);h['I'].append(a)
        if a['s'] not in ST or len(L)!=3:er(i,'I uk|ru|gut/ok/kalt')
    elif k=='~':
        for g in r.split(' + '):
            g=g.strip()
            if g[0]=='-':a['o']+=[x.strip() for x in g[1:].split(',')]
            else:a['m']+=gruppen(g)
    elif k=='=':a['l'].append(drei(i,L,1))
    elif k=='%':
        a['n']=L
        if len(L)!=2:er(i,'% uk|ru')
    elif k=='€':a['g']=[float(L[0]),*drei(i,L[1:])]
    elif k=='>':a['r']=drei(i,L)
    elif k=='+':
        m=re.match(r'^([^|@]{2,20})@(.+)$','|'.join(L[1:]));a.setdefault('f',[int(L[0])]+drei(i,(m[2].split('|') if m else L[1:]))+([m[1]] if m else []))
    else:er(i,'строка '+z[:50])
ja=lambda a,s:trifft(a['m'],s) and not(a.get('o') and trifft([a['o']],s))
for tl,d in D.items():
    for h in d['H']:
        if len(h['I'])!=3:er(h['id'],f"намерений {len(h['I'])}")
        if not h['N']:er(h['id'],'нет N')
        for j,a in enumerate(h['I']):
            i=a.pop('nr')
            for q in('m','l','n','f'):
                if not a.get(q):er(i,h['id']+' нет '+q)
            for l in a['l']:
                if not ja(a,l[0]):er(i,'не узнаётся: '+l[0])
                for b in h['I']:
                    if b is not a and ja(b,l[0]):er(i,f"узнаётся и как «{b['z'][0]}»: {l[0]}")
                if len(l[0].split())>14:er(i,f'длинно ({len(l[0].split())}): '+l[0])
            if not a['o']:a.pop('o')
    os.makedirs(f'{R}/stadt/t/{tl}',exist_ok=True)
    json.dump(d,open(f'{R}/stadt/t/{tl}/handy.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    lv={}
    for h in d['H']:lv[h['lv']]=lv.get(h['lv'],0)+1
    print(tl,len(d['H']),'цепочек',lv,{y:sum(h['y']==y for h in d['H']) for y in TYP})
print('\n'.join(F[:70]));print('замечаний',len(F))
if '--hoer' in sys.argv:
    for tl,d in D.items():
        for h in d['H']:
            for t in [n[0] for n in h['N']] if h['y']=='sprach' else []:print(tl,t)
            for a in h['I']:print(tl,a['l'][0][0])
