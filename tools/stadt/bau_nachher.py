#!/usr/bin/env python3
"""nachher.txt → stadt/t/{de,en}/nachher.json: что говорят после дела на улице (N) и короткие названия дел (K). Реплики для озвучки — /tmp/rb/stimmen_nachher.json."""
import json,os,re
R=os.path.dirname(os.path.abspath(__file__))+'/../../';Z={t:{'N':{},'K':{}} for t in('de','en')};A={t:{a['id']:a for a in json.load(open(R+f'stadt/t/{t}/ablauf.json',encoding='utf8'))['A']} for t in Z};ST=[];F=[];c=None
for n,l in enumerate(open(R+'tools/stadt/nachher.txt',encoding='utf8'),1):
    l=l.strip()
    if not l or l[0]=='#': continue
    k,r=l[0],[x.strip() for x in l[1:].split('|')]
    if k in '@K':
        t,i=r[:2]
        if i not in A.get(t,{}): F.append(f'{n}: нет дела {t} {i}');continue
    if k=='@':
        w=r[2].split(':') if ':' in r[2] else A[t][i]['P'].get(r[2])
        if not w: F.append(f'{n}: нет человека {r[2]} в {i}');continue
        if not os.path.exists(R+f'stadt/p/{w[0]}.glb') and not any(f.startswith(w[0]+'.') for f in os.listdir(R+'stadt/p')): F.append(f'{n}: нет модели {w[0]}')
        if r[3] not in 'hm': F.append(f'{n}: когда {r[3]}')
        c=Z[t]['N'][i]={'p':w,'w':r[3],'l':[]};c.update({'g':int(r[4])} if len(r)>4 else {});ct=t
    elif k=='>':
        if len(r)!=3: F.append(f'{n}: полей {len(r)}');continue
        if re.search('[ыэъё]',r[1],re.I) or re.search('[іїєґ]',r[2],re.I) or re.search('[а-яіїєґ]',r[0],re.I) or re.search(r'\d',r[0]): F.append(f'{n}: язык: {l}')
        if len(r[0].split())>16: F.append(f'{n}: длинно')
        c['l'].append(r);ST.append([ct,'f' if 'female' in c['p'][0] else 'm',r[0]])
    elif k=='K':
        if max(map(len,r[2:]))>25: F.append(f'{n}: длинно {l}')
        Z[t]['K'][i]=r[2:]
    else: F.append(f'{n}: ? {l}')
for t in Z:
    for i,a in A[t].items():
        if max(len(a['t'][1]),len(a['t'][2]))>24 and i not in Z[t]['K']: print(f'! нет короткого названия (K): {t} {i} {a["t"][2]}')
if F: raise SystemExit('\n'.join(F))
for t in Z: json.dump(Z[t],open(R+f'stadt/t/{t}/nachher.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
os.makedirs('/tmp/rb',exist_ok=True);json.dump(ST,open('/tmp/rb/stimmen_nachher.json','w'),ensure_ascii=False);print({t:[len(Z[t]['N']),sum(len(x['l']) for x in Z[t]['N'].values()),len(Z[t]['K'])] for t in Z},'озвучить',len(ST))
