#!/usr/bin/env python3
"""passanten.txt → stadt/t/<de|en>/passant.json: с кем можно познакомиться на улице, вопросы ученика, дорога, прощания. Реплики — /tmp/rb/stimmen_pas.json."""
import json,os
R=os.path.dirname(os.path.abspath(__file__))+'/../../';Z={t:{'P':{},'F':{'du':{},'sie':{}},'O':[],'R':{'du':{},'sie':{}},'V':{'du':[],'sie':[]},'W':[],'E':{},'Y':{},'Q':[]} for t in('de','en')};ST=[];c=None
for n,l in enumerate(open(R+'tools/stadt/passanten.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    if l[:2]=='@@': w=l[3:].strip();c={t:Z[t]['P'][w] for t in Z};v='f' if 'female' in w else 'm';[c[t].setdefault('E',[]) for t in c];continue
    if l[0] in 'djn':
        r=l[2:].split('|');Z['de'].setdefault('D',{}).setdefault(l[0],[]).append([r[0],r[2],r[3]]);ST+=[['de',q,r[0]] for q in ('f' if l[0]=='j' else 'fm')];continue
    if l[0] in '1EYQ':
        r=l[2:].split('|');assert len(r)==(4 if l[0]=='Q' else 5),l
        for i,t in enumerate(('de','en')):
            if l[0]=='1': a,b=r[4].split(':');c[t]['E'].append([r[i],r[2],r[3],a,b]);ST.append([t,v,r[i]])
            elif l[0]=='Q': Z[t]['Q'].append([r[i],r[2],r[3]]);ST.append([t,'f',r[i]])
            else:
                x=[r[1+i],r[3],r[4]]
                if l[0]=='E': Z[t]['E'].setdefault(r[0],[]).append(x);ST.append([t,'f',x[0]])
                else: Z[t]['Y'][r[0]]=x;ST+=[[t,q,x[0]] for q in 'fm']
        continue
    k,r=l[0],l[2:].split('|');soll={'@':4,'F':8,'O':5,'R':8,'V':5,'W':4}.get(k,4)
    if len(r)!=soll: raise SystemExit(f'passanten {n}: {len(r)} вместо {soll}: {l[:80]}')
    if k=='@': c={t:{'n':r[1+i],'du':r[3]=='du'} for i,t in enumerate(('de','en'))};v='f' if 'female' in r[0] else 'm';[Z[t]['P'].__setitem__(r[0],c[t]) for t in c]
    elif k in 'GNBLHT':
        for i,t in enumerate(('de','en')): c[t][k]=[r[i],r[2],r[3]];ST.append([t,v,r[i]])
    elif k in 'FR':
        for a,(d,u,q) in {'du':(1,4,5),'sie':(2,6,7)}.items():
            Z['de'][k][a][r[0]]=[r[d],r[u],r[q]];Z['en'][k][a][r[0]]=[r[3],r[u],r[q]]
            for v_ in(('f',) if k=='F' else ('f','m')): ST+=[['de',v_,r[d]],['en',v_,r[3]]]
    elif k=='O':
        d=f'Entschuldigung, wie komme ich {r[1]}?';e=f'Excuse me, how do I get {r[2]}?';Z['de']['O'].append([r[0],d,f'Перепрошую, як пройти {r[3]}?',f'Извините, как пройти {r[4]}?']);Z['en']['O'].append([r[0],e,f'Перепрошую, як пройти {r[3]}?',f'Извините, как пройти {r[4]}?']);ST+=[['de','f',d],['en','f',e]]
    elif k=='V':
        for a,i in(('du',0),('sie',1)): Z['de']['V'][a].append([r[i],r[3],r[4]]);Z['en']['V'][a].append([r[2],r[3],r[4]]);ST+=[['de',v_,r[i]] for v_ in 'fm']+[['en',v_,r[2]] for v_ in 'fm']
    elif k=='W': Z['de']['W'].append([r[0],r[2],r[3]]);Z['en']['W'].append([r[1],r[2],r[3]]);ST+=[['de','f',r[0]],['en','f',r[1]]]
for t in Z: assert all(set('GNBLHT')<=set(p) for p in Z[t]['P'].values());json.dump(Z[t],open(R+f'stadt/t/{t}/passant.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(ST,open('/tmp/rb/stimmen_pas.json','w'),ensure_ascii=False);print('людей',len(Z['de']['P']),'реплик',len(ST))
