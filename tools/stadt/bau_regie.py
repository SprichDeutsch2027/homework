#!/usr/bin/env python3
"""«Режиссёр»: regie.txt → stadt/t/<de|en>/regie.json; реплики — /tmp/rb/stimmen_regie.json. er/sie: в английском his → her."""
import json,os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../../');Z={t:{'W':[],'S':[],'K':{}} for t in('de','en')};ST=[];KL={f[2:-4] for f in os.listdir('stadt/b') if f[0]=='m'}&{f[2:-4] for f in os.listdir('stadt/b') if f[0]=='f'}
for nr,l in enumerate(open('tools/stadt/regie.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l or l[0]=='#': continue
    q=[x.strip() for x in l[2:].split('|')];k=l[0]
    for i,t in enumerate(('de','en')):
        A=Z[t]
        if k=='W':
            assert len(q)==13,(nr,len(q));assert q[0].strip('>') in KL,(nr,q[0]);o=3+3*i;A['W'].append({'c':q[0],'g':q[1],'lv':q[2],'w':[q[o],q[9],q[10]],'b':[q[o+1],q[9],q[10]],'s':q[o+2],'u':[q[11],q[12]]});ST+=[[t,'f',q[o]],[t,'m',q[o+1]]]
            for p in ('Er','Sie') if t=='de' else ('He','She'): ST.append([t,'f',satz:=f'{p} {q[o+2]}.' if p!='She' else f'She {q[o+2]}.'.replace(' his ',' her ')])
        elif k=='S': assert len(q)==5;A['S'].append({'k':q[0],'t':[q[1+i],q[3],q[4]],'L':[]})
        elif k=='L': assert len(q)==5,nr;A['S'][-1]['L'].append([q[0],[q[1+i],q[3],q[4]]]);ST.append([t,'f',q[1+i]])
        elif k=='K': assert len(q)==5,nr;A['K'][q[0]]=[q[1+i],q[3],q[4]];ST.append([t,'f',q[1+i]])
for t in Z: json.dump(Z[t],open(f'stadt/t/{t}/regie.json','w'),ensure_ascii=False,separators=(',',':'));print(t,'слов',len(Z[t]['W']),'шкал',len(Z[t]['S']))
U=[];S=set()
for x in ST:
    if (x[0],x[2]) not in S: S.add((x[0],x[2]));U.append(x)
json.dump(U,open('/tmp/rb/stimmen_regie.json','w'),ensure_ascii=False);print('реплик',len(U))
