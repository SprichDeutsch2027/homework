#!/usr/bin/env python3
"""«Тон»: tonfall.txt → stadt/t/<de|en>/tonfall.json; реплики для озвучки — /tmp/rb/stimmen_tonfall.json. Формат — в шапке tonfall.txt. --pruef — только проверка."""
import json,os,re,sys
W=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(W));sys.path.insert(0,W)
from bau_ablauf import trifft,gruppen,norm,GF
B={f[:-4] for f in os.listdir(R+'/stadt/b')};BEW={f[2:] for f in B if f[0]=='m'}&{f[2:] for f in B if f[0]=='f'}|{'schimpf'}
MOD={f[:-4] for f in os.listdir(R+'/stadt/p') if f.endswith('.glb')};ORT={f[:-5] for f in os.listdir(R+'/stadt/o') if f.endswith('.json')}
F=[];Z={'de':[],'en':[]};ST=[];tl=n=t=z=h=None
# слова, которых в игре быть не должно (мат и унижение людей)
TABU=re.compile(r'\b(scheiß\w*|scheiss\w*|arsch\w*|fick\w*|fuck\w*|shit\w*|bitch\w*|asshole\w*|bastard\w*|idiot\w*|hure\w*|wichs\w*|spast\w*|behindert\w*|retard\w*|cripple\w*|ass)\b',re.I)
SICHER=re.compile('нікого не образить|тут важко помилитися|підходить майже завжди|майже завжди підходить|із усмішкою звучить');NIE=re.compile('(краще )?ніде')
ROD=re.compile(r'\b(я (забув|хотів|мав|був|не хотів|думав|сказав)|я (забыл|хотел|был|не хотел|думал|сказал|рад|готов|должен))\b',re.I)
def er(i,x):F.append(f'✗ {i}: {x}')
def drei(i,L,ich=0,mann=0):
    L=[x.strip() for x in L]
    if len(L)!=3 or not all(L):er(i,'нужно tl|uk|ru: '+'|'.join(L)[:80]);L=(L+['','',''])[:3]
    if re.search('[а-яіїєґ]',L[0],re.I):er(i,'кириллица в первом поле')
    if re.search('[ыэъё]',L[1],re.I):er(i,'русское в uk: '+L[1])
    if re.search('[іїєґ]',L[2],re.I):er(i,'украинское в ru: '+L[2])
    if re.search('[a-zäöü]{3}',L[1]+L[2],re.I) and not re.search('Whining|wine',L[1]):er(i,'латиница в переводе: '+L[1]+' / '+L[2])
    if re.search(r'\d',L[0]):er(i,'цифры: '+L[0])
    if TABU.search(L[0]):er(i,'нельзя: '+L[0])
    if ich and (m:=ROD.search(L[1]+' '+L[2])):er(i,'род ученика: '+m[0])
    if len(L[0].split())>15:er(i,'длинно: '+L[0])
    return L
def zwei(i,L,mx=12):
    L=[x.strip() for x in L]
    if len(L)!=2:er(i,'нужно uk|ru: '+'|'.join(L)[:80]);L=(L+['',''])[:2]
    if re.search('[ыэъё]',L[0],re.I):er(i,'русское в uk: '+L[0])
    if re.search('[іїєґ]',L[1],re.I):er(i,'украинское в ru: '+L[1])
    for x in L:
        if len([w for w in x.split() if re.search(r'\w',w)])>mx:er(i,f'больше {mx} слов: '+x)
    return L
def tat(i,L,wer):
    if len(L)!=5:er(i,'нужно чувство|движение|tl|uk|ru');L=(L+['']*5)[:5]
    g,b=L[0].strip(),L[1].strip();c,_,x=b.partition('+')
    if g not in GF:er(i,'чувство '+g)
    if c not in BEW:er(i,'движение '+c)
    if x not in('','weg','raus','zettel','nah'):er(i,'эффект '+x)
    d=drei(i,L[2:]);ST.append([tl,'f' if 'female' in n['P'][wer][0] else 'm',d[0]]);return[g,c,x,d]
def zu(i):
    if t:
        if len(t['f'])!=4 or any(len(f)!=4 for f in t['f']):er(i,'мысль неполная: '+t['n'][1])
        if not t.get('m') or not t.get('s'):er(i,'нет ~ или S: '+t['n'][1]);return
        for f in t['f']:
            if not trifft(t['m'],f[1][0]):er(i,'фраза не узнаётся: '+f[1][0])
        s=t['s']
        if s['p']!=t['p']:
            if not s.get('g') or not s.get('h'):er(i,'другой человек, а g/h нет: '+t['n'][1])
            if 1 not in s['ok'] and not s.get('s') and 4 not in s['ok']:er(i,'нужна строка s: '+t['n'][1])
for i,l in enumerate(open(W+'/tonfall.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#':continue
    k,q=l[0],l[2:].split('|')
    if k in'LNTH':zu(i);t=None if k!='T' else t
    if k in'LNT':h=None
    if k=='L':tl=q[0].strip();n=None
    elif k=='N':
        if len(q)!=6:er(i,'N: 6 полей');continue
        n={'id':q[0],'o':q[1],'lv':q[2],'t':drei(i,q[3:]),'P':{},'T':[],'H':[]};Z[tl].append(n)
        if q[1] not in ORT:er(i,'нет места '+q[1])
    elif k=='P':
        n['P'][q[0]]=[q[1],q[2]]
        if q[1] not in MOD:er(i,'нет модели '+q[1])
    elif k=='T':
        x=zwei(i,q[:2],4);t={'n':['']+x,'p':q[2].strip(),'f':[]};n['T'].append(t)
        if t['p'] not in n['P']:er(i,'нет человека '+t['p'])
    elif k=='r':t['r']=[q[0],drei(i,q[1:])];ST.append([tl,'f' if 'female' in n['P'][t['p']][0] else 'm',q[1]]);(q[0] in GF) or er(i,'чувство '+q[0])
    elif k in'1234':
        if len(t['f'])!=int(k)-1:er(i,'порядок тонов')
        t['f'].append([int(q[0]),drei(i,q[1:],1)]);ST.append([tl,'f',q[1]])
        if len(q[1].split())>13:er(i,'фраза ученика длинная: '+q[1])
    elif k=='>':
        if h:h['a'][-1].append(tat(i,q,h['p']))
        else:t['f'][-1].append(tat(i,q,t['p']))
    elif k=='+':
        if len(q)!=4:er(i,'+ уместно uk|ru|нельзя uk|ru');continue
        a,b=zwei(i,q[:2]),zwei(i,q[2:])
        # «никого не обидит» — не запрет: идёт к «где можно»; «нигде…» — не «можно», а запрет
        if SICHER.match(b[0]):a=[a[j]+', '+b[j] if ':' not in a[j] and '«' not in a[j] else a[j] for j in(0,1)];b=None
        elif NIE.match(a[0]):b,a=a,None
        t['f'][-1].append([a,b])
    elif k=='~':t['m']=gruppen(l[2:])
    elif k=='S':
        t['s']={'p':q[0].strip(),'ok':[int(x) for x in q[1].split(',')],'z':zwei(i,q[2:])}
        if t['s']['p'] not in n['P']:er(i,'нет человека '+q[0])
    elif k in'ghsm' and t:t['s'][k]=tat(i,q,t['s']['p'])
    elif k=='H':
        h={'p':q[0].strip(),'k':int(q[1]),'r':tat(i,q[2:],q[0].strip()),'a':[]};n['H'].append(h)
    elif k=='=':h['n']=zwei(i,q)
    elif k=='a':h['a'].append([int(q[0]),drei(i,q[1:],1)]);ST.append([tl,'f',q[1]])
    else:er(i,'строка '+l[:40])
zu(i)
for a in Z:
    ids=[x['id'] for x in Z[a]];S={}
    if len(set(ids))<len(ids):er(a,'повтор id')
    for x in Z[a]:
        for y in x['H']:
            if len(y['a'])!=3 or sum(b[0] for b in y['a'])!=1 or any(len(b)!=3 for b in y['a']):er(a+' '+x['id'],'H: три ответа, один достойный')
        for y in x['T']:
            for f in y['f']:
                k=norm(f[1][0]);k in S and er(a,'повтор фразы: '+f[1][0]);S[k]=1
    print(a,'сцен',len(Z[a]),'мыслей',sum(len(x['T']) for x in Z[a]),'фраз',len(S),'обратных',sum(len(x['H']) for x in Z[a]))
print('замечаний',len(F));print('\n'.join(F[:70]))
if '--pruef' not in sys.argv:
    for a in Z:json.dump({'N':Z[a]},open(f'{R}/stadt/t/{a}/tonfall.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
    U=[];S=set()
    for x in ST:
        if (x[0],x[2]) not in S:S.add((x[0],x[2]));U.append(x)
    if os.path.isdir('/tmp/rb'):json.dump(U,open('/tmp/rb/stimmen_tonfall.json','w'),ensure_ascii=False)
    print('реплик',len(U))
