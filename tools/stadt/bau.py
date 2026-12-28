#!/usr/bin/env python3
"""tools/stadt/themen.txt → stadt/t/<язык>/<NNN>.json (сцены) + stadt/t/index.json. Формат — в шапке каждой темы: @ N|язык|место|путь|провожатый:имя|хозяин:имя."""
import json,os,re
R=os.path.dirname(os.path.abspath(__file__))+'/../../';X=[];c=None
for n,l in enumerate(open(R+'tools/stadt/themen.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip(): continue
    k,r=l[0],l[2:].split('|')
    def need(a,*b):
        if len(r) not in (a,*b): raise SystemExit(f'строка {n}: {len(r)} полей вместо {a}: {l[:90]}')
    if k=='@': need(6);g,w=r[4].split(':'),r[5].split(':');c={'id':int(r[0]),'tl':r[1],'ort':r[2],'weg':r[3],'guide':g,'wirt':w,'talk':[],'d':[],'a':[]};X.append(c)
    elif k=='?': need(3);c['ein']=r
    elif k=='>': need(3);c['da']=r
    elif k=='Z': need(3);c['ende']=r
    elif k=='H': need(3);c['talk'].append([r,[]])
    elif k=='+': need(3);c['talk'][-1][1].append([1]+r)
    elif k=='-': need(5);c['talk'][-1][1].append([0]+r)
    elif k=='D': need(8);c['d'].append([r[0],r[1],r[2],float(r[3]),float(r[4]),*r[5:]])
    elif k=='A': need(4);c['a'].append([r[3],r[:3]])
for c in X:
    D={d[0] for d in c['d']}
    for w,_ in c['a']: assert w in D,(c['id'],w)
    for h,a in c['talk']: assert sum(x[0] for x in a)==1,(c['id'],h)
    if c['tl']=='de':
        t=json.load(open(R+f"welt/t/{c['id']:03d}.json"));c['n'],c['l'],c['lv'],c['w']=t['n'],t['l'],t['lv'],t['w']
    else:
        t=json.load(open(R+f"welt/t/{c['id']:03d}.json"));c['l'],c['lv'],c['n'],c['w']=t['l'],t['lv'],'Fruit & Vegetables at the Market',[]
    p=R+f"stadt/t/{c['tl']}/{c['id']:03d}.json";os.makedirs(os.path.dirname(p),exist_ok=True);json.dump(c,open(p,'w'),ensure_ascii=False,separators=(',',':'))
T=[]
for c in X:
    v={'f':'f','m':'m'};s=lambda i:'f' if 'female' in i else 'm'
    T+= [[c['tl'],s(c['guide'][0]),c['ein'][0]],[c['tl'],s(c['guide'][0]),c['da'][0]],[c['tl'],s(c['wirt'][0]),c['ende'][0]]]+[[c['tl'],s(c['wirt'][0]),h[0]] for h,_ in c['talk']]+[[c['tl'],'f',x[1]] for _,a in c['talk'] for x in a if x[0]]+[[c['tl'],'f',d[5]] for d in c['d']]+[[c['tl'],s(c['wirt'][0]),a[1][0]] for a in c['a']]
json.dump(T,open('/tmp/rb/stimmen.json','w'),ensure_ascii=False);da=lambda c:os.path.exists(R+'stadt/o/'+c['ort']+'.json') and all(os.path.exists(R+f'stadt/p/{x[0]}.glb') for x in (c['guide'],c['wirt']))
print('ещё без картинки или людей:',*[f"{c['id']}{c['tl']}:{c['ort']}" for c in X if not da(c)]);X2=X;X=[c for c in X if da(c)]
json.dump({'de':[[c['id'],c['ort'],c['weg'],c['guide'],c['ein']] for c in X if c['tl']=='de'],'en':[[c['id'],c['ort'],c['weg'],c['guide'],c['ein']] for c in X if c['tl']=='en']},open(R+'stadt/t/index.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(X),'из',len(X2),'тем; реплик для записи',len(T))
