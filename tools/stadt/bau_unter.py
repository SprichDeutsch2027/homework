#!/usr/bin/env python3
# unter.txt → stadt/t/{de,en}/unter.json {G:[{id,s,z:[[кто,чувство,движение,[tl,uk,ru]]],E:[{m,l,r:[…],e:[tl,uk,ru]}],o:[…]}]}; каждая фраза ученика должна узнаваться своим вмешательством
import json,os,re,sys
W=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(W));sys.path.insert(0,W)
from bau_ablauf import trifft,GF
MV='ja nein idle zeig schulter lach1 lach2 lach3 denk staub umseh wart kratz notiz telefon wink klatsch traurig nervoes wut aufg bitte jubel kopfh'.split()
F=[];Z={'de':[],'en':[]};tl=g=e=None;er=lambda i,s:F.append(f'✗ {i}: {s}')
def drei(i,L):
    L=[x.strip() for x in L]
    if len(L)!=3 or not all(L):er(i,'нужно tl|uk|ru');return(L+['','',''])[:3]
    if re.search('[а-яіїєґ]',L[0],re.I):er(i,'кириллица')
    if re.search('[ыэъё]',L[1],re.I):er(i,'uk: '+L[1])
    if re.search('[іїєґ]',L[2],re.I):er(i,'ru: '+L[2])
    if re.search(r'\d|\(',''.join(L)):er(i,'цифры или скобки')
    return L
for i,z in enumerate(open(W+'/unter.txt',encoding='utf-8'),1):
    z=z.strip()
    if not z or z[0]=='#':continue
    if z[:2]=='@@':tl=z[3:].strip();continue
    k,r=z[0],z[1:].strip();L=r.split('|')
    if k=='G':g=dict(id=L[0],s=L[1],z=[],E=[],o=[]);Z[tl].append(g);e=None
    elif k in'ab0':
        ziel=g['o'] if k=='0' else e['r'] if e else g['z']
        if k=='0':k,r=r[0],r[1:].strip();L=r.split('|');e=None
        if len(L)!=5:er(i,'полей не 5');continue
        if L[0].strip() not in GF or L[1].strip() not in MV:er(i,f'чувство/движение {L[:2]}')
        ziel.append([k,L[0].strip(),L[1].strip(),drei(i,L[2:])])
    elif k=='?':e=dict(m=[x.strip() for x in r.split(',') if x.strip()],l=None,r=[],e=None,z=i);g['E'].append(e)
    elif k=='=':e['l']=drei(i,L)
    elif k=='!':e['e']=drei(i,L)
    else:er(i,z[:40])
pkt=lambda m,s:sum(trifft([[p]],s) for p in m)
for t in Z:
    for g in Z[t]:
        if len(g['z'])<4 or len(g['E'])!=3 or not g['o']:er(g['id'],t+' не всё заполнено')
        for j,x in enumerate(g['E']):
            if not x['l'] or not x['e'] or len(x['r'])<2:er(x['z'],'нет = ! или ответов');continue
            P=[pkt(y['m'],x['l'][0]) for y in g['E']]
            if P[j]<1 or P[j]<=max(P[:j]+P[j+1:]):er(x['z'],f"{t} {g['id']}: «{x['l'][0]}» {P}")
        for x in g['E']:x.pop('z')
print('\n'.join(F));print({t:len(Z[t]) for t in Z},'замечаний',len(F))
for t in Z:json.dump({'G':Z[t]},open(f'{R}/stadt/t/{t}/unter.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
