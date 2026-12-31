#!/usr/bin/env python3
"""vorfaelle.txt → stadt/t/{de,en}/vorfall.json {V:[{id,p,n,a,k,d,g,r:[чувство,движение,[tl,uk,ru]],A:[{z:[uk,ru],m:монеты,s:[{m:группы,l:[[…]],f:[…]}×2]}]}],N:{потребность:{1:[],2:[],3:[],'+':[],T:[{z,o:[места],m,l}]}}}
Проверка: каждая фраза узнаётся своими группами и раньше неё — ни одна другая реакция. Реплики для озвучки — /tmp/rb/stimmen_vorfall.json."""
import json,os,re,sys
W=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(W));sys.path.insert(0,W)
from bau_ablauf import trifft,norm,GF,eins,tok
NEIN=re.compile('^(Відмов|Немає|Ні,|Сказати, що не|Сказати, що спл|Не втру|Заперечити: не)')
# как в vorfall.js: из подходящих реакций — та, где узнано больше слов; отказ весит больше
def punkte(m,s,x=0):T=tok(s);return 0 if not trifft(m,s) else sum(min(3,sum(eins(p,T) for p in g)) for g in m)+(1.5 if x else 0)
def beste(L,s):
    P=[punkte(m,s,x) for m,x in L];return P.index(max(P)) if max(P) else -1
MV='ja nein idle zeigr umseh hock hust notiz handy foto wink klatsch traurig nervoes wut aufg bitte denk kratz staub schulter schuettel streck kopfh lach1 lach2 jubel tanz1 tanz2 talk2 trink'.split()
DG=['','handschuh','boerse','wagen','hund','tueten','rad','koffer','becher','klemmbrett','hut','paket']
F=[];Z={t:{'V':[],'N':{}} for t in('de','en')};ST=[];tl=v=a=n=t=None
er=lambda i,s:F.append(f'✗ {i}: {s}')
gr=lambda s:[[x.strip() for x in g.split(',') if x.strip()] for g in s.split(' + ')]
def drei(i,L):
    L=[x.strip() for x in L]
    if len(L)!=3 or not all(L):er(i,'нужно tl|uk|ru: '+'|'.join(L)[:70]);return (L+['','',''])[:3]
    if re.search('[а-яіїєґ]',L[0],re.I):er(i,'кириллица в первом поле')
    if re.search('[ыэъё]',L[1],re.I):er(i,'русские буквы в uk: '+L[1][:50])
    if re.search('[іїєґ]',L[2],re.I):er(i,'украинские буквы в ru: '+L[2][:50])
    if re.search(r'\d|[()\[\]]',L[0]):er(i,'цифры или скобки: '+L[0][:50])
    return L
for i,z in enumerate(open(W+'/vorfaelle.txt',encoding='utf8'),1):
    z=z.strip()
    if not z or z[0]=='#':continue
    if z[:2]=='@@':tl=z[3:].strip();v=n=None;continue
    k,L=z[0],z[1:].strip().split('|')
    if k=='V':
        n=None;v=dict(id=L[0],p=L[1],n=L[2],a=L[3],k=L[4],d=L[5],A=[]);Z[tl]['V'].append(v)
        if len(L)!=6 or not os.path.exists(f'{R}/stadt/p/{L[1]}.glb'):er(i,'V: '+z)
        if L[4] not in MV or L[5] not in DG or L[3] not in('kommt','steht'):er(i,'движение/вещь/способ: '+z)
    elif k=='N':v=None;n=Z[tl]['N'][L[0]]={'1':[],'2':[],'3':[],'+':[],'T':[]};t=None
    elif v and k=='G':v['g']=drei(i,L);ST.append([tl,'f',L[0]])
    elif v and k in'R>':
        if len(L)!=5:er(i,'полей не 5: '+z[:60]);continue
        g,b=L[0].strip(),L[1].strip();x=[g,b,drei(i,L[2:])];ST.append([tl,'f' if 'female' in v['p'] else 'm',x[2][0]])
        if g not in GF or b not in MV:er(i,f'чувство/движение {g} {b}')
        if k=='R':v['r']=x
        else:a['s'][-1]['f']=x
    elif v and k=='A':a=dict(z=[L[0].strip(),L[1].strip()],m=int(L[2]),s=[]);a.update({'x':1} if NEIN.match(L[0]) else {});v['A'].append(a)
    elif v and k=='~':a['s'].append(dict(m=gr(z[1:]),l=[],nr=i))
    elif v and k=='=':a['s'][-1]['l'].append(drei(i,L));ST.append([tl,'f',L[0].strip()])
    elif n is not None and k in'123+':n[k].append(drei(i,L));ST.append([tl,'f',L[0].strip()])
    elif n is not None and k=='T':t=dict(z=[L[0],L[1]],o=[x for x in L[2].split(',') if x],l=[]);n['T'].append(t)
    elif n is not None and k=='~':t['m']=gr(z[1:]);t['nr']=i
    elif n is not None and k=='=':t['l'].append(drei(i,L));ST.append([tl,'f',L[0].strip()])
    else:er(i,'не понимаю: '+z[:50])
for q in Z:
    for v in Z[q]['V']:
        if not 3<=len(v['A'])<=4:er(v['id'],'реакций '+str(len(v['A'])))
        for j,a in enumerate(v['A']):
            if len(a['s'])!=2:er(v['id'],a['z'][0]+': обменов '+str(len(a['s'])))
            for h,s in enumerate(a['s']):
                nr=s.pop('nr')
                if not s.get('f') or not s['l']:er(nr,'нет > или =')
                for l in s['l']:
                    if not trifft(s['m'],l[0]):er(nr,f"{q} {v['id']}: не узнаётся: {l[0]}")
                    elif not h:
                        e=v['A'][beste([(b['s'][0]['m'],b.get('x')) for b in v['A']],l[0])]
                        if e is not a:er(nr,f"{q} {v['id']}: «{l[0]}» раньше узнаёт «{e['z'][0]}»")
    for k,n in Z[q]['N'].items():
        for t in n['T']:
            nr=t.pop('nr')
            for l in t['l']:
                if not trifft(t['m'],l[0]):er(nr,f'{q} {k}: не узнаётся: {l[0]}')
                elif n['T'][beste([(b['m'],0) for b in n['T']],l[0])] is not t:er(nr,f'{q} {k}: раньше узнаёт другое: {l[0]}')
    json.dump(Z[q],open(f'{R}/stadt/t/{q}/vorfall.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
    print(q,'событий',len(Z[q]['V']),'реакций',sum(len(v['A']) for v in Z[q]['V']),'мыслей',sum(len(n[x]) for n in Z[q]['N'].values() for x in'123+'))
os.makedirs('/tmp/rb',exist_ok=True);json.dump(ST,open('/tmp/rb/stimmen_vorfall.json','w'),ensure_ascii=False)
print('\n'.join(F));print('замечаний',len(F))
