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
# сцены A2 сразу на двух языках (themen_a2.txt): разворачиваем в de и en
A2=[];d=e=None
for n,l in enumerate(open(R+'tools/stadt/themen_a2.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');soll={'@':7,'?':4,'>':4,'H':4,'+':4,'Z':4,'-':3,'~':3,'D':10,'A':5}[k]
    if len(r)!=soll: raise SystemExit(f'a2 {n}: {len(r)} полей вместо {soll}: {l[:90]}')
    if k=='@':
        g,w=r[3].split(':'),r[4].split(':')
        d={'id':int(r[0]),'tl':'de','ort':r[1],'weg':r[2],'guide':g,'wirt':w,'talk':[],'d':[],'a':[]};e={**d,'tl':'en','guide':[g[0],r[5]],'wirt':[w[0],r[6]],'talk':[],'d':[],'a':[]};A2+=[d,e]
    elif k in '?>Z': q={'?':'ein','>':'da','Z':'ende'}[k];d[q]=[r[0],*r[2:]];e[q]=r[1:]
    elif k=='H': d['talk'].append([[r[0],*r[2:]],[]]);e['talk'].append([r[1:],[]])
    elif k=='+': d['talk'][-1][1].append([1,r[0],*r[2:]]);e['talk'][-1][1].append([1,*r[1:]])
    elif k in '-~': (d if k=='-' else e)['talk'][-1][1].append([0,r[0],'','',*r[1:]])
    elif k=='D': u,v=float(r[4]),float(r[5]);d['d'].append([r[0],r[2],r[3],u,v,r[6],r[8],r[9]]);e['d'].append([r[1],r[2],r[3],u,v,*r[7:]])
    elif k=='A': d['a'].append([r[4],[r[0],r[2],r[3]]]);e['a'].append([[x[0] for x in d['d']].index(r[4]),r[1:4]])
for x in A2:
    for h,a in x['talk']:
        if len(a)!=3: raise SystemExit(f"a2 {x['id']} {x['tl']}: вариантов {len(a)}: {h[0]}")
    if len(x['talk'])!=4 or len(x['a'])!=5: raise SystemExit(f"a2 {x['id']}: разговор {len(x['talk'])}, просьб {len(x['a'])}")
X+=[x for x in A2 if x['tl']=='de']
# английские сцены: тот же номер, место и координаты — из немецкой сцены (themen_en.txt)
DE={c['id']:c for c in X if c['tl']=='de'};NAME={t['id']:t['name'] for t in json.load(open(R+'words/data_en/meta.json'))['topics']};EN=[];c=None
# слова английской темы: уроки сайта (data_lx_en) + предметы сцены; формат — как у немецких станций
NAME.update({int(k):v for k,v in (x.split('=') for x in '''76=Utilities & electricity
77=Daycare & playground
78=School: types & grades
79=Train: delays & rebooking
80=At the airport
81=Phone: plans & settings
82=Wi-Fi & computer at home
83=Relationships: dating, engaged, married
84=Weddings & big celebrations
85=Vacation rentals & camping
86=City trips & museums
87=First day at work & colleagues
88=Insurance: health & liability
89=Movies, theater & concerts
90=TV & streaming
91=Shared apartments & chores
92=House rules & quiet hours
93=Farmers' market & organic food
94=Flea markets & thrift stores
95=Repairs at home
96=Swimming pool & lake
97=Holidays: Easter, carnival & more
98=Birthdays & parties
99=Drugstore & personal care
100=Library & reading'''.split('\n'))})
LXE={}
import glob
for f in glob.glob(R+'words/data_lx_en/topics/T*.json'):
    t=json.load(open(f));LXE.setdefault(t['id'],[]).extend(t['words'])
def WEN(c):
    W=[];S=set()
    def add(w,uk,ru,s,suk,sru,lv):
        k=re.sub(r'^(an?|the|to) ','',w.lower());m=re.search(r'(?<!\w)'+re.escape(k)+r'\w{0,3}(?!\w)',s,re.I)
        if k in S or not(uk and ru and suk and sru) or not m or len(s)>90: return
        S.add(k);W.append([w,uk,ru,s,m.start(),m.end()-m.start(),suk,sru,'v' if w.startswith('to ') else 'n' if re.match('an? ',w) else 'x',lv,''])
    for d in c['d']: add(d[0],d[1],d[2],d[5],d[6],d[7],c['lv'])
    for x in LXE.get(c['id'],[]): add(x['w'],(x.get('tr') or {}).get('uk'),(x.get('tr') or {}).get('ru'),re.sub('<[^>]+>','',(x.get('ex') or {}).get('en','')),(x.get('ex') or {}).get('uk'),(x.get('ex') or {}).get('ru'),x.get('lvl') or c['lv'])
    return W
STOFF=set("grass soup shampoo tape paper ketchup mayonnaise falafel garlic oil wine water coffee juice tea water milk cheese meat bread butter jam fruit fabric chess rain fog snow hay smoke wood honey pasta garlic hairspray armor bunting punch paint snow pet food tape sunscreen gum chocolate popcorn candy hot chocolate mulled wine fall heating toothpaste soap medicine".split())|{'bubble wrap','cough syrup','hot chocolate','mulled wine','pet food'}
def art_en(w):
    b=re.sub(r'^the ','',w)
    if b=='sky': return 'the sky'
    if b in STOFF or b in ('fish','string lights','stairs') or (b.endswith('s') and not b.endswith('ss') and b not in ('bus','thermos')): return b if b!='fish' else 'a fish'
    return ('an ' if re.match(r'[aeiouAE]|hour',b) and not re.match(r'uni|eu',b) else 'a ')+b
def feld(r,o,n): return r if len(r)==3 else [r[0],*o[1:3]] if len(r)==1 else (_ for _ in ()).throw(SystemExit(f'en {n}: полей {len(r)}: {r}'))
for n,l in enumerate(open(R+'tools/stadt/themen_en.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|')
    if k=='@':
        o=DE[int(r[0])];c={'id':o['id'],'tl':'en','ort':o['ort'],'weg':o['weg'],'guide':[o['guide'][0],r[1]],'wirt':[o['wirt'][0],r[2]],'talk':[],'d':[],'a':[],'o':o};EN.append(c)
    elif k in '?>Z': q={'?':'ein','>':'da','Z':'ende'}[k];c[q]=feld(r,o[q],n)
    elif k=='H': c['talk'].append([feld(r,o['talk'][len(c['talk'])][0],n),[]])
    elif k=='+': i=len(c['talk'])-1;c['talk'][-1][1].append([1]+feld(r,[x for x in o['talk'][i][1] if x[0]][0][1:],n))
    elif k=='-':
        i=len(c['talk'])-1;w=[x for x in o['talk'][i][1] if not x[0]];j=sum(1 for x in c['talk'][i][1] if not x[0])
        if len(r)!=3: raise SystemExit(f'en {n}: {l}')
        c['talk'][-1][1].append([0,r[0],'','',r[1],r[2]])
    elif k=='D':
        x=o['d'][len(c['d'])];c['d'].append([art_en(r[0]),*x[1:5],*feld(r[1:],x[5:],n)])
    elif k=='A':
        x=o['a'][len(c['a'])];i=[d[0] for d in o['d']].index(x[0]);c['a'].append([i,feld(r,x[1],n)])
for c in EN:
    o=c.pop('o')
    for q in('talk','d','a'):
        if len(c[q])!=len(o[q]): raise SystemExit(f"en {c['id']} {q}: {len(c[q])} вместо {len(o[q])}")
    for h,a in c['talk']:
        if len(a)!=3: raise SystemExit(f"en {c['id']}: вариантов {len(a)}: {h[0]}")
    c['a']=[[c['d'][i][0],t] for i,t in c['a']]
for x in A2:
    if x['tl']=='en':
        for q in x['d']: q[0]=art_en(q[0])
        x['a']=[[x['d'][i][0],t] for i,t in x['a']];EN.append(x)
X+=EN
for c in X:
    D={d[0] for d in c['d']}
    for w,_ in c['a']: assert w in D,(c['id'],w)
    for h,a in c['talk']: assert sum(x[0] for x in a)==1,(c['id'],h)
    if c['tl']=='de':
        t=json.load(open(R+f"welt/t/{c['id']:03d}.json"));c['n'],c['l'],c['lv'],c['w']=t['n'],t['l'],t['lv'],t['w']
    else:
        t=json.load(open(R+f"welt/t/{c['id']:03d}.json"));c['l'],c['lv'],c['n']=t['l'],t['lv'],NAME[c['id']];c['w']=WEN(c)
    p=R+f"stadt/t/{c['tl']}/{c['id']:03d}.json";os.makedirs(os.path.dirname(p),exist_ok=True);json.dump(c,open(p,'w'),ensure_ascii=False,separators=(',',':'))
T=[]
for c in X:
    v={'f':'f','m':'m'};s=lambda i:'f' if 'female' in i else 'm'
    T+= [[c['tl'],s(c['guide'][0]),c['ein'][0]],[c['tl'],s(c['guide'][0]),c['da'][0]],[c['tl'],s(c['wirt'][0]),c['ende'][0]]]+[[c['tl'],s(c['wirt'][0]),h[0]] for h,_ in c['talk']]+[[c['tl'],'f',x[1]] for _,a in c['talk'] for x in a if x[0]]+[[c['tl'],'f',d[5]] for d in c['d']]+[[c['tl'],s(c['wirt'][0]),a[1][0]] for a in c['a']]+[['en','f',d[0]] for d in c['d'] if c['tl']=='en']
json.dump(T,open('/tmp/rb/stimmen.json','w'),ensure_ascii=False);da=lambda c:os.path.exists(R+'stadt/o/'+c['ort']+'.json') and all(os.path.exists(R+f'stadt/p/{x[0]}.glb') for x in (c['guide'],c['wirt']))
print('ещё без картинки или людей:',*[f"{c['id']}{c['tl']}:{c['ort']}" for c in X if not da(c)]);X2=X;X=[c for c in X if da(c)]
json.dump({'de':[[c['id'],c['ort'],c['weg'],c['guide'],c['ein']] for c in X if c['tl']=='de'],'en':[[c['id'],c['ort'],c['weg'],c['guide'],c['ein'],len(c['w'])] for c in X if c['tl']=='en']},open(R+'stadt/t/index_.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(X),'из',len(X2),'тем; реплик для записи',len(T))

# ── поручения и товары
import cv2
A=[];c=None
for n,l in enumerate(open(R+'tools/stadt/auftraege.txt',encoding='utf8').read().split('\n')+open(R+'tools/stadt/auftraege_en.txt',encoding='utf8').read().split('\n'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');P=lambda x:x.split(':')
    def need(a):
        if len(r)!=a: raise SystemExit(f'auftraege {n}: {len(r)} полей вместо {a}: {l[:80]}')
    if k=='!': need(5);c={'id':int(r[0]),'bild':r[1],'titel':r[2:4],'lohn':int(r[4]),'halt':[]};A.append(c)
    elif k=='G': need(1);c['guide']=P(r[0])
    elif k=='?': need(3);c['ein']=r
    elif k=='S': need(2);h={'ort':r[0],'wer':P(r[1]),'s':[]};c['halt'].append(h)
    elif k=='>': need(3);h['da']=r
    elif k=='Z': need(3);h['ende']=r
    elif k=='F': need(6);h['s'].append(['F',r[:3],r[3],float(r[4]),float(r[5])])
    elif k=='N': need(1);h['s'].append(['N',r[0]])
    elif k=='H': need(3);h['s'].append(['H',r,[]])
    elif k in '+-': need(3 if k=='+' else 5);h['s'][-1][2].append([int(k=='+')]+r)
    elif k=='K': need(5);h['s'].append(['K',r[0],int(r[1]),r[2:]])
    elif k=='W': need(4);h['s'].append(['W',r[:3],r[3]])
# auftraege2.txt: поручения и встречи сразу на двух языках
BILD=[];WEGW={l:{'f':[],'m':[],'M':[]} for l in('de','en')};TA=[];d=e=xx=None
BRIEF={'de':[],'en':[]}
for n,l in enumerate(open(R+'tools/stadt/auftraege2.txt',encoding='utf8').read().split('\n')+open(R+'tools/stadt/geschichte.txt',encoding='utf8').read().split('\n')+open(R+'tools/stadt/quests.txt',encoding='utf8').read().split('\n'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');soll={'J':[1],'E':[5],'X':[2],'L':[1],'R':[1],'Q':[4],'O':[9],'T':[5],'!':[5],'G':[2],'S':[1,3],'Y':[4],'?':[4],'>':[4],'H':[4],'Z':[4],'P':[4],'+':[4],'-':[3],'~':[3],'F':[5,7],'N':[1],'W':[5],'K':[6],'B':[2],'V':[5],'U':[5],'M':[4]}[k]
    if len(r) not in soll: raise SystemExit(f'auftraege2 {n}: {len(r)} полей: {l[:80]}')
    D_=lambda r:[r[0],*r[2:4]];E_=lambda r:r[1:4]
    if k=='B': BILD.append(r)
    elif k=='U':
        for tl in WEGW: WEGW[tl].setdefault(r[0]+'2',[]).append(D_(r[1:]) if tl=='de' else E_(r[1:]))
    elif k=='V': WEGW['de'][r[0]].append(D_(r[1:]));WEGW['en'][r[0]].append(E_(r[1:]))
    elif k=='M': WEGW['de']['M'].append(D_(r));WEGW['en']['M'].append(E_(r))
    elif k=='!': i=int(r[0]);d,e=[{'tl':'en' if q else 'de','id':i+q,'bild':r[1],'titel':r[2:4],'lohn':int(r[4]),'halt':[]} for q in(0,100)];A+=[d,e]
    elif k=='G': g=r[0].split(':');d['guide']=g;e['guide']=[g[0],r[1]]
    elif k=='?': d['ein']=D_(r);e['ein']=E_(r)
    elif k=='Y': d['art']=e['art']=r
    elif k=='S':
        if len(r)==1: z1=next(c for c in X2 if c['tl']=='de' and c['ort']==r[0]);r=[r[0],':'.join(z1['wirt']),next(c for c in X2 if c['tl']=='en' and c['id']==z1['id'])['wirt'][1]]
        g=r[1].split(':');hd,he={'ort':r[0],'wer':g,'s':[]},{'ort':r[0],'wer':[g[0],r[2]],'s':[]};d['halt'].append(hd);e['halt'].append(he)
    elif k in '>Z': q={'>':'da','Z':'ende'}[k];hd[q]=D_(r);he[q]=E_(r)
    elif k=='H': hd['s'].append(['H',D_(r),[]]);he['s'].append(['H',E_(r),[]])
    elif k=='+': hd['s'][-1][2].append([1,*D_(r)]);he['s'][-1][2].append([1,*E_(r)])
    elif k in '-~': (hd if k=='-' else he)['s'][-1][2].append([0,r[0],'','',*r[1:]])
    elif k=='F':
        u,v=map(float,r[5:7]) if len(r)>5 else next(x[3:5] for c in X2 if c['tl']=='de' and c['ort']==hd['ort'] for x in c['d'] if x[0]==r[4])
        hd['s'].append(['F',D_(r),r[4],u,v]);he['s'].append(['F',E_(r),r[4],u,v])
    elif k=='N': hd['s'].append(['N',r[0]]);he['s'].append(['N',r[0]])
    elif k=='W': hd['s'].append(['W',D_(r),r[4]]);he['s'].append(['W',E_(r),r[4]])
    elif k=='K': hd['s'].append(['K',r[0],int(r[1]),D_(r[2:])]);he['s'].append(['K',r[0],int(r[1]),E_(r[2:])])
    elif k=='P': hd['s'].append(['P',D_(r)]);he['s'].append(['P',E_(r)])
    elif k=='J': d['nach']=e['nach']=[int(q) for q in r[0].split(',') if q.strip()]
    elif k=='X': xx=r
    elif k=='E': hd['s'].append(['E',D_(r[1:]),r[0]]);he['s'].append(['E',E_(r[1:]),r[0]])
    elif k=='L':
        for h_ in(hd,he): h_['s'].append(['L',int(r[0]) if r[0].strip() else 0,xx])
        xx=None
    elif k=='R': hd['s'].append(['R']);he['s'].append(['R'])
    elif k=='Q': hd['s'].append(['Q',D_(r),[]]);he['s'].append(['Q',E_(r),[]])
    elif k=='O': hd['s'][-1][2].append([r[0],D_(r[1:5]),D_(r[5:])]);he['s'][-1][2].append([r[0],E_(r[1:5]),E_(r[5:])])
    elif k=='T':
        for tl,t in(('de',r[1]),('en',r[2])): BRIEF[tl].append({'k':int(r[0]),'t':[[q[1:-1].split('=')[0],q[1:-1].split('=')[1]] if q[0]=='[' else q for q in re.split(r'(\[[^\]]+\])',t) if q],'uk':r[3],'ru':r[4]})
for a in A:
    for h in a['halt']:
        assert h.get('da') and h.get('ende'),(a['id'],h['ort'])
        for q in h['s']: assert q[0]!='H' or (len(q[2])==3 and len({z[1] for z in q[2]})==3),(a['id'],q[1])
# разговоры в пути и на улице
PL={'de':{'w':{},'f':[],'m':[]},'en':{'w':{},'f':[],'m':[]}};PT=[];z_=None
for n,l in enumerate(open(R+'tools/stadt/gespraeche.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|')
    if k=='=': z_=r[0].strip();continue
    if len(r)!=(3 if k in '-~' else 4): raise SystemExit(f'gespraeche {n}: {len(r)} полей: {l[:80]}')
    if k=='H':
        x_={tl:[f(r),[],None] for tl,f in(('de',D_),('en',E_))}
        for tl in PL: (PL[tl][z_] if z_ in 'fm' else PL[tl]['w'].setdefault(z_,[])).append(x_[tl])
        g_=z_ if z_ in 'fm' else None;PT.append((z_,x_))
    elif k=='+': x_['de'][1].append([1,*D_(r)]);x_['en'][1].append([1,*E_(r)])
    elif k in '-~': x_['de' if k=='-' else 'en'][1].append([0,r[0],'','',*r[1:]])
    elif k=='R': x_['de'][2]=D_(r);x_['en'][2]=E_(r)
for z_,x_ in PT:
    for tl in x_: assert x_[tl][2] and len(x_[tl][1])==3 and len({q[1] for q in x_[tl][1]})==3 and sum(q[0] for q in x_[tl][1])==1,(z_,x_[tl][0])
for tl in PL: json.dump(PL[tl],open(R+f'stadt/t/{tl}/plausch.json','w'),ensure_ascii=False,separators=(',',':'))
os.makedirs(R+'stadt/w',exist_ok=True);DD={(c['id'],d[0]):(c['ort'],d) for c in X2 if c['tl']=='de' for d in c['d']}
def schnitt(name,ort,u,v,b):
    im=cv2.imread(R+f'stadt/o/{ort}.webp');H,W=im.shape[:2];q=int(b*W);x,y=int(u*W),int(v*H);x=min(max(x,q),W-q);y=min(max(y,q),H-q);cv2.imwrite(R+f'stadt/w/{name}.webp',cv2.resize(im[y-q:y+q,x-q:x+q],(220,220),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,80])
U_=R+'stadt/o/umriss/'
def halb(ort,u,v):   # рамка вещи по её контуру (umriss.py): середина и полуширина
    try:
        m=cv2.imread(U_+ort+'.png',cv2.IMREAD_UNCHANGED);m=m[...,0] if m.ndim>2 else m;P=json.load(open(U_+'i.json'))[ort];i=min(range(len(P)),key=lambda i:abs(P[i][0]-u)+abs(P[i][1]-v))
        if abs(P[i][0]-u)+abs(P[i][1]-v)>.02: return u,v,.05
        ys,xs=(m==i+1).nonzero();H,W=m.shape;x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();return (x0+x1)/2/W,(y0+y1)/2/H,min(.2,max(.026,max(x1-x0,y1-y0)/2/W*1.18))
    except Exception: return u,v,.05
name=lambda w:re.sub(r'[^a-z]','',w.split(' ',1)[1].lower().replace('ä','ae').replace('ö','oe').replace('ü','ue').replace('ß','ss'))
WA=[];ENW={(c['id'],DE[c['id']]['d'][i][0]):e[0] for c in X2 if c['tl']=='en' for i,e in enumerate(c['d'])}
json.dump({**{t['id']:t['name'] for t in json.load(open(R+'words/data_en/meta.json'))['topics']},**{i+101:l.strip() for i,l in enumerate(open(R+'tools/stadt/namen_en.txt',encoding='utf8'))}},open(R+'stadt/t/en/namen.json','w'),ensure_ascii=False,separators=(',',':'))
for l in open(R+'tools/stadt/waren.txt',encoding='utf8'):
    if l[0]=='#' or not l.strip(): continue
    r=l.rstrip('\n').split('|');o,d=DD[(int(r[0]),r[1])];schnitt(name(r[1]),o,d[3],d[4],float(r[3]));WA.append([int(r[0]),r[1],d[1],d[2],int(r[2]),name(r[1]),r[4] if len(r)>4 else '',ENW[(int(r[0]),r[1])]])
for r in BILD: t,w=r[0].split(':');o,d=DD[(int(t),w)];schnitt(name(w),o,d[3],d[4],float(r[1]))
for a in A:
    if a['bild']: t,w=a['bild'].split(':');o,d=DD[(int(t),w)];os.path.exists(R+f'stadt/w/{name(w)}.webp') or schnitt(name(w),o,d[3],d[4],.045);a['bild']=name(w)
    for h_,x in [(h['ort'],x) for h in a['halt'] for s in h['s'] if s[0] in 'NKWF' for x in [s[2] if s[0] in 'FW' else s[1]]]:
        if not os.path.exists(R+f'stadt/w/{name(x)}.webp'):   # вырезать по контуру: сначала из этого места, иначе из любого
            K=[(o,d) for (i,w),(o,d) in DD.items() if w==x];K.sort(key=lambda k:k[0]!=h_)
            if K: schnitt(name(x),K[0][0],*halb(K[0][0],K[0][1][3],K[0][1][4]));print('вырезано',x,K[0][0])
            else: print('нет картинки вещи',x)
    tl=a.pop('tl',None) or('en' if a['id']>100 else 'de');a['dinge']={x:[name(x),*next(d[1:3] for (i,w),(o,d) in DD.items() if w==x)] for x in {s[2] if s[0] in 'FW' else s[1] for h in a['halt'] for s in h['s'] if s[0] in 'FWNK'}}
    if tl=='en':
        en=lambda x:next(e for (i,w),e in ENW.items() if w==x);a['dinge']={en(x):[*y,x] for x,y in a['dinge'].items()}
        for h in a['halt']:
            for q in h['s']:
                if q[0] in 'FW': q[2]=en(q[2])
                elif q[0] in 'KN': q[1]=en(q[1])
    json.dump(a,open(R+f"stadt/t/{tl}/{'g' if a['id']>200 else 'a'}{a['id']%100:02d}.json",'w'),ensure_ascii=False,separators=(',',':'));v=lambda i:'f' if 'female' in i else 'm'
    T+=([[tl,v(a['guide'][0]),a['ein'][0]]] if 'guide' in a else [])+[[tl,v(h['wer'][0]),t] for h in a['halt'] for t in [h['da'][0],h['ende'][0]]+[s[1][0] for s in h['s'] if s[0] in 'HFWPQE']+[o[2][0] for s in h['s'] if s[0]=='Q' for o in s[2]]+[s[3][0] for s in h['s'] if s[0]=='K']]+[[tl,'f',q[1]] for h in a['halt'] for s in h['s'] if s[0]=='H' for q in s[2] if q[0]]+[[tl,'f',o[1][0]] for h in a['halt'] for s in h['s'] if s[0]=='Q' for o in s[2]]
I=json.load(open(R+'stadt/t/index_.json'));I['auf']=[[a['id'],a['titel'],a['bild'],[h['ort'] for h in a['halt']],a['guide'],a['ein'],a['lohn'],a.get('art')] for a in A if a['id']<50];I['auf_en']=[[a['id'],a['titel'],a['bild'],[h['ort'] for h in a['halt']],a['guide'],a['ein'],a['lohn'],a.get('art')] for a in A if 100<a['id']<150];I['ueb']=[[a['id'],a['halt'][0]['ort']] for a in A if 50<a['id']<100];I['weg']=WEGW;I['gesch']=[[a['id'],a['titel'],a['halt'][0 if a['halt'][-1]['ort']=='zimmer' else -1]['ort'],a['nach']] for a in A if 200<a['id']<300];I['waren']=WA;json.dump(I,open(R+'stadt/t/index_.json','w'),ensure_ascii=False,separators=(',',':'))
for tl in WEGW: T+=[[tl,q[0] if q!='M' else 'f',x[0]] for q,L in WEGW[tl].items() for x in L]
AK=lambda w:'den'+w[3:] if w[:4]=='der ' else w
T+=[z for x in WA if x[4]<=20 for z in(['de','f',f'Danke für {AK(x[1])}!'],['en','f',f'Wow, {x[7]}!'])]
json.dump({tl:{c['id']:[d[0] for d in c['d']] for c in X if c['tl']==tl} for tl in('de','en')},open(R+'stadt/t/dw.json','w'),ensure_ascii=False,separators=(',',':'))
# письмо
for tl,L in BRIEF.items():
    for kap,(v_,b_) in {1:(1,6),2:(7,12),3:(13,20),4:(21,30),5:(31,40),6:(41,50),7:(51,62),8:(63,75)}.items():
        wo={}
        for c in sorted((c for c in X2 if c['tl']==tl and v_<=c['id']<=b_),key=lambda c:-c['id']):
            for q in c['d']: wo[q[0]]=[c['id'],q[1],q[2]]
        for x in L:
            if x['k']==kap: x['t']=[q if isinstance(q,str) else [*q,*wo[q[1]]] for q in x['t']]
    json.dump(L,open(R+f'stadt/t/{tl}/brief.json','w'),ensure_ascii=False,separators=(',',':'));T+=[[tl,'f',''.join(q if isinstance(q,str) else q[0] for q in x['t'])] for x in L]
# разговоры и короткие реплики: голос говорящего
GU={tl:{x[0]:'f' if 'female' in x[3][0] else 'm' for x in json.load(open(R+'stadt/t/index_.json'))[tl]} for tl in('de','en')}
T+=[z for z_,x_ in PT for tl in x_ for g in [z_ if z_ in 'fm' else GU[tl][int(z_)]] for z in([tl,g,x_[tl][0][0]],[tl,'f',next(q[1] for q in x_[tl][1] if q[0])],[tl,g,x_[tl][2][0]])]
FL={'de':{},'en':{}}
for l in open(R+'tools/stadt/floskeln.txt',encoding='utf8'):
    if l[0]=='#' or not l.strip(): continue
    k,*r=l.rstrip('\n').split('|');assert len(r)==4,l
    for tl,x in(('de',D_(r)),('en',E_(r))): FL[tl].setdefault(k[:-2]+k[-1],[]).append(x);T.append([tl,k[-1],x[0]])
I=json.load(open(R+'stadt/t/index_.json'));I['fl']=FL;json.dump(I,open(R+'stadt/t/index_.json','w'),ensure_ascii=False,separators=(',',':'))
# комната ученика (zimmer.txt)
ZD,ZO,ZV,ZM={},{},[],{'de':{},'en':{}}
for n,l in enumerate(open(R+'tools/stadt/zimmer.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');assert len(r)=={'D':9,'O':13,'V':3,'M':5}[k],(n,len(r),l[:60])
    if k=='D': ZD[r[0]]=r
    elif k=='O': ZO[r[0]]=r
    elif k=='V': ZV.append(r)
    else:
        for tl,x in(('de',D_(r[1:])),('en',E_(r[1:]))): ZM[tl].setdefault(r[0],[]).append(x);T.append([tl,'f',x[0]])
AR=lambda w,f:{'a':{'der':'den','die':'die','das':'das'},'d':{'der':'dem','die':'der','das':'dem'}}[f][w[:3]]+w[3:]
DP={'die Stiefel':'den Stiefeln','die Bücher':'den Büchern'};DA=lambda w:DP.get(w) or AR(w,'d')
FD=lambda w:{'der':'der','die':'dem','das':'der'}[w[:3]]+w[3:] if w not in DP else 'den'+w[3:]      # ошибка в роде
PR={'neben':('neben','next to','біля','возле',('next','next of')),'vor':('vor','in front of','перед','перед',('in front','before of')),'hinter':('hinter','behind','за','за',('behind of','back of')),'auf':('auf','on','на','на',('in','to'))}
INS={'kerze':('свічкою','свечой'),'sessel':('кріслом','креслом'),'radio':('радіо','радио'),'lampe':('лампою','лампой')};LOK={'sessel':('кріслі','кресле'),'stuhl':('стільці','стуле'),'buecher':('книжках','книгах')}
def ziel(q,x):
    """→ {rel, z, hin/wo/ошибки на обоих языках}"""
    if ':' not in x:
        o=ZO[x];return {'r':o[1].split(':')[0],'z':o[1].split(':')[1],'de':[o[2],o[3],o[4],o[5]],'en':[o[6],o[6],o[7],o[8]],'uk':[o[9],o[10]],'ru':[o[11],o[12]]}
    r,z=x.split(':');w=ZD[z];p=PR[r];uk=(p[2]+' '+(w[5] if r=='auf' else w[6] if r=='neben' else INS[z][0]));ru=(p[3]+' '+(w[7] if r=='auf' else w[8] if r=='neben' else INS[z][1]))
    return {'r':r,'z':z,'de':[f"{p[0]} {AR(w[1],'a') if not w[3] else w[1]}",f"{p[0]} {DA(w[1])}",f"{p[0]} {AR(w[1],'a') if not w[3] else w[1]}",f"{p[0]} {FD(w[1])}"],'en':[f"{p[1]} the {w[4]}"]*2+[f"{q_} the {w[4]}" for q_ in p[4]],'uk':[uk,'на '+LOK[z][0] if r=='auf' else uk],'ru':[ru,'на '+LOK[z][1] if r=='auf' else ru]}
VB={'s':('Stell','steht','stehen','Постав','Поставь','стоїть','стоит','стоять','стоят'),'l':('Leg','liegt','liegen','Поклади','Положи','лежить','лежит','лежать','лежат'),'z':('Setz','sitzt','sitzen','Посади','Посади','сидить','сидит','сидять','сидят')}
gr=lambda s:s[0].upper()+s[1:]
def bitte(n,x,frage):
    w,v,z=ZD[n],VB[ZD[n][2]],ziel(n,x);ak=AR(w[1],'a') if not w[3] else w[1];o={}
    for tl in('de','en'):
        if tl=='de': c=f"{v[0]} {ak} {z['de'][0]}!";fr=f"Wo {v[2] if w[3] else v[1]} {w[1]} jetzt?";A=[[1,gr(z['de'][1])+'.'],[0,gr(z['de'][2])+'.','де? → '+z['de'][1],'где? → '+z['de'][1]],[0,gr(z['de'][3])+'.','→ '+z['de'][1],'→ '+z['de'][1]]];S=[[1,c],[0,f"{v[0]} {ak} {z['de'][1]}!",'куди? → '+z['de'][0],'куда? → '+z['de'][0]],[0,f"{v[0]} {w[1] if w[1]!=ak else DA(w[1])} {z['de'][0]}!",'кого/що? → '+ak,'кого/что? → '+ak]]
        else: c=f"Put the {w[4]} {z['en'][0]}!";fr=f"Where {'are' if w[3] else 'is'} the {w[4]} now?";A=[[1,gr(z['en'][0])+'.'],*[[0,gr(q)+'.','→ '+z['en'][0],'→ '+z['en'][0]] for q in z['en'][2:]]];S=[[1,c],[0,f"Put {w[4]} {z['en'][0]}!",f'the {w[4]}',f'the {w[4]}'],[0,f"Put the {w[4]} {z['en'][2]}!",'→ '+z['en'][0],'→ '+z['en'][0]]]
        ub=[f"{v[3]} {w[5]} {z['uk'][0]}!",f"{v[4]} {w[7]} {z['ru'][0]}!"];o[tl]={'n':n,'r':z['r'],'z':z['z'],'t':[c,*ub]}
        if frage: o[tl]['f']=[fr,'Де це тепер?','Где это теперь?'];o[tl]['a']=[[q[0],q[1],gr(z['uk'][1])+'.' if q[0] else '',gr(z['ru'][1])+'.' if q[0] else '',*q[2:]] for q in A]
        o[tl]['s']=[[q[0],q[1],ub[0] if q[0] else '',ub[1] if q[0] else '',*q[2:]] for q in S]
    return o
DJ={j['n']:j for j in json.load(open(R+'stadt/d/dinge.json'))};ZI={tl:{'m':ZM[tl],'w':{n:[r[1] if tl=='de' else ('' if r[3] else 'an ' if r[4][0] in 'aeiou' else 'a ')+r[4],DJ[n]['uk'],DJ[n]['ru']] for n,r in ZD.items()},'v':[]} for tl in('de','en')}
for neu,bi,ich in ZV:
    B1=[bitte(*x.rstrip('*').split('>'),x.endswith('*')) for x in bi.split(';')];I1=bitte(*ich.split('>'),False)
    for tl in ZI:
        for q in B1+[I1]:
            for L_ in(q[tl]['s'],q[tl].get('a') or [[0,1],[0,2]]): assert len({z[1] for z in L_})==len(L_),(tl,L_)
        ZI[tl]['v'].append({'neu':neu.split(','),'b':[{k:v for k,v in q[tl].items() if k!='s'} for q in B1],'i':{k:v for k,v in I1[tl].items() if k!='t'}});T+=[[tl,'f',q[tl]['t'][0]] for q in B1]+[[tl,'f',q[tl]['f'][0]] for q in B1 if 'f' in q[tl]]+[[tl,'f',q[tl]['a'][0][1]] for q in B1 if 'a' in q[tl]]+[[tl,'f',I1[tl]['s'][0][1]]]
for tl in ZI: json.dump(ZI[tl],open(R+f'stadt/t/{tl}/zimmer.json','w'),ensure_ascii=False,separators=(',',':'))
# улица: что говорят о вещах по дороге (strasse.txt)
SR={'de':{},'en':{}};n_=v_=None
for n,l in enumerate(open(R+'tools/stadt/strasse.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');assert len(r)=={'=':2,'H':4,'+':4,'-':3,'~':3}[k],(n,l)
    if k=='=':
        n_,v_=r
        for tl in SR: SR[tl][n_]=[v_,None,[]]
    elif k=='H':
        for tl,x in(('de',D_(r)),('en',E_(r))): SR[tl][n_][1]=x;T.append([tl,v_,x[0]])
    elif k=='+': SR['de'][n_][2].append([1,*D_(r)]);SR['en'][n_][2].append([1,*E_(r)]);T+=[['de','f',r[0]],['en','f',r[1]]]
    else: SR['de' if k=='-' else 'en'][n_][2].append([0,r[0],'','',*r[1:]])
for tl in SR:
    assert all(len(x[2])==3 for x in SR[tl].values());json.dump(SR[tl],open(R+f'stadt/t/{tl}/strasse.json','w'),ensure_ascii=False,separators=(',',':'))
q=open(R+'stadt/viertel.js',encoding='utf8').read();q=q[q.index('export const WORT='):];q=q[:q.index('};')]
for w in re.findall(r"\w+:\['([^\n]*?)',[\d.]+\]",q):
    f=w.split("','");T+=[['de','f',f[0]],['en','f',f[1]],['de','f',f[4]],['en','f',f[5]]]
# сюжет места: хозяин рассказывает о вещах, потом ученик помогает (rundgang.txt)
RG={};c=None
for n,l in enumerate(open(R+'tools/stadt/rundgang.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');assert len(r)=={'@':3,'G':4,'Z':5,'F':5,'E':4}[k],(n,l[:70])
    if k=='@': c=int(r[0]);RG[c]={'c':r[1:],'G':None,'z':[],'f':[],'E':None}
    elif k in 'GE': RG[c][k]=r
    else: RG[c][k.lower()].append([[d[0] for d in DE[c]['d']].index(r[0]),r[1:]])
for c,x in RG.items():
    assert len(x['z'])==5 and len(x['f'])==3 and x['G'] and x['E'],c;v='f' if 'female' in DE[c]['wirt'][0] else 'm'
    for tl,f in(('de',D_),('en',E_)):
        p=R+f'stadt/t/{tl}/{c:03d}.json';j=json.load(open(p));j['g']={'c':x['c'],'G':f(x['G']),'z':[[i,f(q)] for i,q in x['z']],'f':[[i,f(q)] for i,q in x['f']],'E':f(x['E'])};json.dump(j,open(p,'w'),ensure_ascii=False,separators=(',',':'));T+=[[tl,v,q[0]] for q in[j['g']['G'],j['g']['E'],*[q[1] for q in j['g']['z']+j['g']['f']]]]
# «Das ist ein Hut.» — так житель называет вещь, на которую показали по ошибке (dasIst в stadt.js)
# дела на улице (freizeit.txt)
FZ={tl:{'s':{},'k':[],'m':[],'w':[]} for tl in('de','en')}
for n,l in enumerate(open(R+'tools/stadt/freizeit.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');assert len(r)=={'S':5,'K':13,'M':6,'W':4,'X':4,'+':2,'-':2}[k],(n,len(r),l[:80])
    if k=='S':
        kk,v=r[0].split()
        for tl,x in(('de',D_(r[1:])),('en',E_(r[1:]))): FZ[tl]['s'][kk+v]=x;T.append([tl,v,x[0]])
    elif k=='K':
        FZ['de']['k'].append({'n':r[0],'t':D_(r[1:5]),'a':[[1,r[5],r[11],r[12]],[0,r[7],'','','де? → '+r[5].rstrip('.'),'где? → '+r[5].rstrip('.')],[0,r[8],'','','хибний артикль: '+r[5].rstrip('.'),'неверный артикль: '+r[5].rstrip('.')]]})
        FZ['en']['k'].append({'n':r[0],'t':E_(r[1:5]),'a':[[1,r[6],r[11],r[12]],[0,r[9],'','',r[6].rstrip('.').lower(),r[6].rstrip('.').lower()],[0,r[10],'','',r[6].rstrip('.').lower(),r[6].rstrip('.').lower()]]});T+=[['de','m',r[1]],['en','m',r[2]],['de','f',r[5]],['en','f',r[6]]]
    elif k=='M':
        w=next(w for w in WA if w[1]==r[0]);art,_,nn=r[0].partition(' ');pl=nn=='Stiefel';en=w[7];eb=re.sub(r'^an? ','',en)
        ih={'der':'Ihr','das':'Ihr','die':'Ihre'}[art];fa='Ihr' if ih=='Ihre' else 'Ihre'
        for tl,x in(('de',D_(r[2:])),('en',E_(r[2:]))): T.append([tl,r[1],x[0]])
        d1=f"Hier {'sind' if pl else 'ist'} {ih} {nn}!";d2=[f"Hier {'sind' if pl else 'ist'} {fa} {nn}!",f"Hier {'ist' if pl else 'sind'} {ih} {nn}!"];e1=f"Here {'are' if pl else 'is'} your {eb}!";e2=[f"Here {'is' if pl else 'are'} your {eb}!",f"Here {'are' if pl else 'is'} you {eb}!"]
        FZ['de']['m'].append([w[5],r[1],D_(r[2:]),[[1,d1,'',''],[0,d2[0],'','',f'{r[0]} → {ih}',f'{r[0]} → {ih}'],[0,d2[1],'','',('багато → sind' if pl else 'одна річ → ist'),('много → sind' if pl else 'одна вещь → ist')]],w[4],r[0]])
        FZ['en']['m'].append([w[5],r[1],E_(r[2:]),[[1,e1,'',''],[0,e2[0],'','',('багато → are' if pl else 'одна річ → is'),('много → are' if pl else 'одна вещь → is')],[0,e2[1],'','','твій, ваш → your','твой, ваш → your']],w[4],en]);T+=[['de','f',d1],['en','f',e1]]
    elif k=='W':
        for tl,x in(('de',D_(r)),('en',E_(r))): FZ[tl]['w'].append({'w':x,'a':[]});T.append([tl,'f',x[0]])
    elif k=='X':
        for tl,x in(('de',D_(r)),('en',E_(r))): FZ[tl]['w'][-1]['x']=x;T.append([tl,'f',x[0]])
    else:
        for i,tl in enumerate(('de','en')): FZ[tl]['w'][-1]['a'].append([int(k=='+'),r[i]])
ZW={'de':{6:'sechs',8:'acht',9:'neun',10:'zehn',15:'fünfzehn',20:'zwanzig',25:'fünfundzwanzig',28:'achtundzwanzig',30:'dreißig',35:'fünfunddreißig',40:'vierzig',50:'fünfzig'},'en':{6:'six',8:'eight',9:'nine',10:'ten',15:'fifteen',20:'twenty',25:'twenty-five',28:'twenty-eight',30:'thirty',35:'thirty-five',40:'forty',50:'fifty'}}
for tl in FZ:
    for m in FZ[tl]['m']:
        z=ZW[tl][m[4]];q=[[1,f'Das kostet {z} Euro.','',''],[0,f'Das kosten {z} Euro.','','','das → kostet','das → kostet'],[0,f'Das kostet {z} Euros.','','','Euro — без -s','Euro — без -s']] if tl=='de' else [[1,f"That's {z} euros.",'',''],[0,f"That's {z} euro.",'','',f'{z} → euros',f'{z} → euros'],[0,f'That are {z} euros.','','',"that → that's","that → that's"]]
        m.append(q);T.append([tl,'f',q[0][1]])
    assert all(len(w['a'])==3 and 'x' in w for w in FZ[tl]['w']);json.dump(FZ[tl],open(R+f'stadt/t/{tl}/freizeit.json','w'),ensure_ascii=False,separators=(',',':'))
# второй слой: действия (taten.txt)
E2={'de':{},'en':{}};c=None
for n,l in enumerate(open(R+'tools/stadt/taten.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');soll={'@':1,'E':5,'?':5,'+':4,'-':3,'~':3}[k]
    if len(r)!=soll: raise SystemExit(f'taten {n}: {len(r)} полей: {l[:80]}')
    if k=='@': c=int(r[0]);E2['de'][c]=[];E2['en'][c]=[]
    elif k=='E':
        i=[d[0] for d in DE[c]['d']].index(r[4])
        for tl,j in(('de',0),('en',1)):
            w=r[j].split('_');assert len(w)==2,l;E2[tl][c].append({'w':[' '.join(w),r[2],r[3]],'t':w,'d':i,'s':None,'a':[]})
    elif k=='?':
        for tl in E2: E2[tl][c][-1]['s']=[r[0],*r[2:4]] if tl=='de' else r[1:4];E2[tl][c][-1]['x']=[int(q)-1 for q in r[4]];assert len(E2[tl][c])-1 not in E2[tl][c][-1]['x'],(c,l)
    elif k=='+': E2['de'][c][-1]['a'].append([1,r[0],*r[2:]]);E2['en'][c][-1]['a'].append([1,*r[1:]])
    else: E2['de' if k=='-' else 'en'][c][-1]['a'].append([0,r[0],'','',*r[1:]])
for tl in E2:
    for c,L in E2[tl].items():
        assert len(L) in(4,5) and all(x['s'] and len(x['a'])==3 and len({q[1] for q in x['a']})==3 for x in L),(tl,c)
        json.dump(L,open(R+f'stadt/t/{tl}/e{c:03d}.json','w'),ensure_ascii=False,separators=(',',':'))
        v='f' if 'female' in DE[c]['wirt'][0] else 'm'
        T+=[z for x in L for z in([tl,v,x['s'][0]],[tl,'f',x['w'][0]],[tl,'f',x['a'][0][1]])]
I=json.load(open(R+'stadt/t/index_.json'));I['e2']=sorted(E2['de']);json.dump(I,open(R+'stadt/t/index_.json','w'),ensure_ascii=False,separators=(',',':'))
# разговоры на любую тему списка (rede*.txt)
RD={tl:{'t':{},'s':{}} for tl in('de','en')};q_=None
for fn in('rede1','rede2','rede3'):
    for n,l in enumerate(open(R+f'tools/stadt/{fn}.txt',encoding='utf8'),1):
        l=l.rstrip('\n')
        if not l.strip() or l[0]=='#': continue
        k,r=l[0],l[2:].split('|')
        if k=='A':
            assert len(r)==4,(fn,n,l)
            for tl,f in(('de',D_),('en',E_)): RD[tl]['t'][q_]['a'].append(f(r));T.append([tl,'f',f(r)[0]])
        else:
            assert len(r)==5,(fn,n,l);a,v=r[0].split()
            for tl,f in(('de',D_),('en',E_)):
                if k=='T': RD[tl]['t'][a]={'v':v,'q':f(r[1:]),'a':[]};q_=a
                else: RD[tl]['s'].setdefault(a+v,[]).append(f(r[1:]))
                T.append([tl,v,f(r[1:])[0]])
for tl in RD:
    assert len(RD[tl]['t'])==200 and all(len(x['a'])==3 for x in RD[tl]['t'].values()),[k for k,x in RD[tl]['t'].items() if len(x['a'])!=3]
    json.dump(RD[tl],open(R+f'stadt/t/{tl}/rede.json','w'),ensure_ascii=False,separators=(',',':'))
I=json.load(open(R+'stadt/t/index_.json'))
for tl in RD:
    for v in 'fm': I['weg'][tl][v+'1']=[x for x in RD[tl]['s']['g'+v] if '?' not in x[0]]   # первый визит на урок
json.dump(I,open(R+'stadt/t/index_.json','w'),ensure_ascii=False,separators=(',',':'))
# своя жизнь героя (leben1–4.txt)
LB={tl:{'g':{},'w':{}} for tl in('de','en')}
for fn in('leben1','leben2','leben3','leben4','leben5'):
    g_=None;auf_={}
    for n,l in enumerate(open(R+f'tools/stadt/{fn}.txt',encoding='utf8'),1):
        l=l.rstrip('\n')
        if not l.strip() or l[0]=='#': continue
        k,r=l[0],l[2:].split('|')
        if k=='B':
            g_='/'.join(r[:2])
            for tl,z in(('de',3),('en',4)):
                LB[tl]['g'][g_]={'t':[]}
                if len(r)>2: assert len(r)==9,(fn,n,len(r));LB[tl]['g'][g_].update(b=int(r[2]),n=r[z],u=[r[5],r[6]],o=[int(x) for x in r[7].split(',')],th=[int(x) for x in r[8].split(',')])
        elif k=='W':
            assert len(r)==6,(fn,n)
            for tl,z in(('de',2),('en',3)): LB[tl]['w'].setdefault(r[0],{})[r[1]]=[r[z],r[4],r[5]]
        elif k=='T':
            assert len(r)==5,(fn,n,l);v,_,o=r[0].partition('@')
            for tl,f in(('de',D_),('en',E_)):
                q=f(r[1:]);auf_[tl]=q[0]!='-'
                if auf_[tl]: x={'v':v,'q':q,'a':[]};(x.update(o=int(o)) if o else 0);LB[tl]['g'][g_]['t'].append(x);T.append([tl,v,q[0]])
        else:
            assert k=='A' and len(r)==4,(fn,n,l)
            for tl,f in(('de',D_),('en',E_)):
                q=f(r);assert (q[0]!='-')==auf_[tl],(fn,n,l)
                if auf_[tl]: LB[tl]['g'][g_]['t'][-1]['a'].append(q);T.append([tl,'f',q[0]])
# вечерний рассказ о дне (leben6.txt)
for tl in LB: LB[tl].update(r={},z={},d={})
for n,l in enumerate(open(R+'tools/stadt/leben6.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');assert len(r)==5 and k in'RZD',(n,l)
    for tl,f in(('de',D_),('en',E_)): LB[tl][k.lower()][r[0]]=f(r[1:]);T.append([tl,r[0] if k!='D' else 'f',f(r[1:])[0]])
# покупка без записки (leben7.txt)
KF={tl:{'s':{},'v':[],'k':[]} for tl in LB};kd_={}
for n,l in enumerate(open(R+'tools/stadt/leben7.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#' or l=='V': continue
    k,r=l[0],l[2:].split('|');assert len(r)=={'S':5,'K':6,'-':3,'~':3}.get(k,4),(n,l)
    for tl,f in(('de',D_),('en',E_)):
        if k=='S': KF[tl]['s'][r[0]]=f(r[1:]);T.append([tl,'f',f(r[1:])[0]])
        elif k=='+': KF[tl]['v'].append([1,*f(r)]);T.append([tl,'f',f(r)[0]])
        elif k==('-' if tl=='de' else '~'): KF[tl]['v'].append([0,r[0],'','',r[1],r[2]])
        elif k=='K':
            if r[0] not in kd_: kd_[r[0]]=[x[0] for x in json.load(open(R+f'stadt/t/de/{int(r[0]):03d}.json'))['d']]
            zd=[x[0] for x in json.load(open(R+f'stadt/t/{tl}/{int(r[0]):03d}.json'))['d']];KF[tl]['k'].append({'o':int(r[0]),'d':[zd[kd_[r[0]].index(w)] for w in r[1].split(';')],'t':f(r[2:]),'a':[]});T.append([tl,'f',f(r[2:])[0]])
        elif k=='Q': KF[tl]['k'][-1]['q']=f(r);T.append([tl,'f',f(r)[0]])
        elif k=='A': KF[tl]['k'][-1]['a'].append(f(r));T.append([tl,'f',f(r)[0]])
for tl in LB: assert len(KF[tl]['v'])==3 and all(len(x['a'])==3 for x in KF[tl]['k']);LB[tl]['kauf']=KF[tl]
# «передай» (leben8.txt)
NA={tl:[] for tl in LB}
for n,l in enumerate(open(R+'tools/stadt/leben8.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');assert len(r)=={'M':9,'Q':4,'+':4,'-':3,'~':3,'*':2,'Z':4}[k],(n,l)
    for tl,f in(('de',D_),('en',E_)):
        if k=='M':
            md,nd=r[2].split(':');NA[tl].append({'v':r[0],'wer':r[1],'an':[md,nd if tl=='de' else r[3]],'o':int(r[4]),'t':f(r[5:]),'q':[]});T.append([tl,r[0],f(r[5:])[0]]);v2='f' if 'female' in md else 'm'
        elif k=='Q': NA[tl][-1]['q'].append({'t':f(r),'a':[]});T.append([tl,v2,f(r)[0]])
        elif k=='+': NA[tl][-1]['q'][-1]['a'].append([1,*f(r)]);T.append([tl,'f',f(r)[0]])
        elif k==('-' if tl=='de' else '~'): NA[tl][-1]['q'][-1]['a'].append([0,r[0],r[1],r[2]])
        elif k=='*': NA[tl][-1]['q'][-1]['a'].append([2,r[0] if tl=='de' else r[1]])
        elif k=='Z': NA[tl][-1]['z']=f(r);T.append([tl,v2,f(r)[0]])
for tl in LB: assert all(len(q['a'])==3 for m in NA[tl] for q in m['q']);LB[tl]['nach']=NA[tl]
for tl in LB:
    assert all(len(x['a'])==3 for g in LB[tl]['g'].values() for x in g['t']),tl
    json.dump(LB[tl],open(R+f'stadt/t/{tl}/leben.json','w'),ensure_ascii=False,separators=(',',':'))
# путешествия во времени (zeiten1–3.txt) → stadt/t/<язык>/z<год>.json, список — I['zeit']
ZT=[];z_=None
for fn in('zeiten1','zeiten2','zeiten3'):
    for n,l in enumerate(open(R+f'tools/stadt/{fn}.txt',encoding='utf8'),1):
        l=l.rstrip('\n')
        if not l.strip() or l[0]=='#': continue
        k,r=l[0],l[2:].split('|');soll={'@':11,'G':4,'D':10,'T':5,'A':4,'R':5,'Z':4}[k];assert len(r)==soll,(fn,n,len(r))
        if k=='@':
            v='f' if 'female' in r[3] or 'child' in r[3] else 'm';z_={tl:{'jahr':int(r[0]),'ort':r[1],'preis':int(r[2]),'wirt':[r[3],r[4+i]],'v':v,'lv':r[6],'n':[r[7+i],r[9],r[10]],'d':[],'t':[],'r':[]} for i,tl in enumerate(('de','en'))};ZT.append(z_);continue
        for i,(tl,f) in enumerate((('de',D_),('en',E_))):
            z=z_[tl]
            if k in 'GZ': z['da' if k=='G' else 'ende']=f(r);T.append([tl,z['v'],f(r)[0]])
            elif k=='D':
                w=r[0] if tl=='de' else art_en(r[1]);z['d'].append([w,r[2],r[3],float(r[4]),float(r[5]),r[6+i],r[8],r[9]]);T+=[[tl,z['v'],r[6+i]],[tl,'f',w]]
            elif k=='T': vv,*q=r;z['t'].append({'v':vv,'q':f(q),'a':[]});T.append([tl,z['v'],f(q)[0]])
            elif k=='A': z['t'][-1]['a'].append(f(r));T.append([tl,'f',f(r)[0]])
            else: j=[d[0] for d in z_['de']['d']].index(r[4]);z['r'].append([*f(r[:4]),j]);T.append([tl,z['v'],f(r[:4])[0]])
for z_ in ZT:
    for tl in z_:
        z=z_[tl];assert len(z['t'])==3 and len(z['r'])==4 and 12<=len(z['d'])<=14 and all(len(t['a'])==3 for t in z['t']),(tl,z['jahr'],len(z['d']))
        json.dump(z,open(R+f"stadt/t/{tl}/z{z['jahr']}.json",'w'),ensure_ascii=False,separators=(',',':'))
I=json.load(open(R+'stadt/t/index_.json'));I['zeit']={tl:[[z[tl]['jahr'],z[tl]['ort'],z[tl]['preis'],z[tl]['n'],z[tl]['lv'],z[tl]['wirt']] for z in ZT if os.path.exists(R+f"stadt/o/{z[tl]['ort']}.json")] for tl in('de','en')};json.dump(I,open(R+'stadt/t/index_.json','w'),ensure_ascii=False,separators=(',',':'))
# занятия, где слово меняет происходящее (spiele.txt)
SP={tl:{'s':{},'p':[],'o':[],'c':{}} for tl in('de','en')}
for n,l in enumerate(open(R+'tools/stadt/spiele.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');assert len(r)=={'S':5,'P':16,'O':11,'C':13}[k],(n,len(r),l[:70])
    for tl,z in(('de',0),('en',1)):
        F=lambda a:[r[a+z],r[a+2],r[a+3]]
        if k=='S': kk,v=r[0].split();SP[tl]['s'][kk+v]=F(1);T.append([tl,v,F(1)[0]])
        elif k=='P': SP[tl]['p'].append({'m':r[0],'g':r[1],'t':F(2),'x':F(6),'f':[r[10],r[11],r[12]] if not z else [r[13],r[14],r[15]]});T+=[[tl,'f',F(2)[0]],[tl,'f',F(6)[0]]]
        elif k=='O': SP[tl]['o'].append({'n':r[0],'t':F(1),'f':r[5:8] if not z else r[8:11]});T.append([tl,'f',F(1)[0]])
        else:
            d=[r[1],r[4],r[5]] if not z else r[3:6];e=[r[2],r[4],r[5]] if not z else r[3:6]
            SP[tl]['c'][r[0]]={'du':d,'Sie':e,'f':[r[6],r[8],r[9]] if not z else r[10:13],'fs':[r[7],r[8],r[9]] if not z else r[10:13]};T+=[[tl,'f',d[0]],[tl,'f',e[0]]]
for tl in SP: json.dump(SP[tl],open(R+f'stadt/t/{tl}/spiele.json','w'),ensure_ascii=False,separators=(',',':'))
# торг у прилавка и гости дома (extra.txt) → stadt/t/<язык>/extra.json; картинки вещей x_….webp вырезаем из места
XT={tl:{'b':[],'g':[]} for tl in('de','en')};x_=None
for n,l in enumerate(open(R+'tools/stadt/extra.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');assert len(r)=={'B':8,'G':5,'S':5,'+':4,'-':3,'~':3,'!':5,'X':4,'Z':4}[k],('extra',n,len(r),l[:70])
    if k in 'BG':
        md,nd=r[6 if k=='B' else 1].split(':');v2='f' if 'female' in md else 'm';x_={}
        if k=='B':
            wb,_,hw=r[5].partition(':');i=next((i for i,d in enumerate(DE[int(r[0])]['d']) if d[0]==r[1]),-1)
            if hw: o,d=DD[(int(r[0]),r[1])];schnitt(wb,o,d[3],d[4],float(hw))
            assert os.path.exists(R+f'stadt/w/{wb}.webp'),wb
        for j,tl in enumerate(('de','en')):
            x_[tl]={'o':int(r[0]),'wer':[md,nd if tl=='de' else r[7 if k=='B' else 2]],'s':[]}
            if k=='B': x_[tl].update(n=r[1],w=[r[1] if tl=="de" else art_en(r[2]),r[3],r[4]],bild=wb,p=0);(x_[tl].update(d=[r[1] if tl=="de" else art_en(r[2]),r[3],r[4],*DE[int(r[0])]['d'][i][3:5],r[1+j],'','']) if hw else 0);XT[tl]['b'].append(x_[tl])
            else: x_[tl]['t']=[r[3],r[4]];XT[tl]['g'].append(x_[tl])
        continue
    for tl,f in(('de',D_),('en',E_)):
        z=x_[tl]
        if k=='S':
            z['s'].append({'t':f(r[1:]),'a':[]});T.append([tl,v2,f(r[1:])[0]])
            if 'p' in z:
                if len(z['s'])==1: z['p']=int(r[0])
                else: z['s'][-1]['p']=int(r[0])
        elif k=='+': z['s'][-1]['a'].append([1,*f(r)]);T.append([tl,'f',f(r)[0]])
        elif k==('-' if tl=='de' else '~'): z['s'][-1]['a'].append([0,r[0],'','',r[1],r[2]])
        elif k=='!': z['s'][-1]['a'].append([2,*f(r[1:]),*([int(r[0])] if 'p' in z else [])]);T.append([tl,'f',f(r[1:])[0]])
        elif k=='X': z['s'][-1]['x']=f(r);T.append([tl,v2,f(r)[0]])
        elif k=='Z': z['z']=f(r);T.append([tl,v2,f(r)[0]])
for tl in XT:
    for z in XT[tl]['b']+XT[tl]['g']: assert z.get('z') and len(z['s'])==(4 if 'p' in z else 5) and all(sorted(a[0] for a in s['a'])==[0,1,2] and len({a[1] for a in s['a']})==3 and 'x' in s for s in z['s']) and ('p' not in z or z['p']+sum(s.get('p',0) for s in z['s'])>0),(tl,z['wer'])
    json.dump(XT[tl],open(R+f'stadt/t/{tl}/extra.json','w'),ensure_ascii=False,separators=(',',':'))
# «Поправь Бена» и «Звонок» (extra2.txt) → stadt/t/<язык>/extra2.json
XT2={tl:{'p':{},'b':[],'a':[]} for tl in('de','en')};x_=None
def fehl_(tl,r,s,n):
    m=re.fullmatch(r'(.*?)\[([^\]]+)\](.*)',r[0]);assert m,('extra2',n,r[0]);v,k,h=m.groups();k=k.split('=');f=k[0].split(' ');i=next((i for i,w in enumerate(f) if w[0]=='*'),0)
    assert len(k)==4 and len(set(k))==4 and (len(f)==1 or '*' in k[0]) and v+k[1]+h==s,('extra2',n,v+k[1]+h,s);return {'v':v,'f':k[0].replace('*',''),'i':i,'o':k[1:],'h':h,'y':r[1],'g':[r[2:4],r[4:6]]}
for n,l in enumerate(open(R+'tools/stadt/extra2.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|')
    if k in 'BA': art_=k;md,nd=r[1].split(':');v2='f' if 'female' in md else 'm';assert os.path.exists(R+f'stadt/p/{md}.glb'),md
    soll={'P':5,'B':5,'A':len(r) if len(r) in(8,9) else 8,'E':4,'S':4 if art_=='B' else 5,'+':4,'-':6 if art_=='B' else 3,'~':6 if art_=='B' else 3,'!':5,'X':4,'R':4,'Z':4,'N':7}[k] if k!='P' else 5
    assert len(r)==soll,('extra2',n,len(r),l[:70])
    if k in 'BA':
        x_={}
        for tl in XT2: x_[tl]={'o':int(r[0].split(':')[0]),'th':int(r[0].split(':')[-1]),'wer':[md,nd if tl=='de' else r[2]],'s':[]};XT2[tl][k.lower()].append(x_[tl]);x_[tl].update({'n':r[3:5]} if k=='B' else {'r':r[3:5],'n':r[5:7],'lv':r[7],'q':[],**({'u':1} if len(r)>8 else {})})
        if k=='A': assert os.path.exists(R+f'stadt/w/p-{md}.webp'),md
        continue
    for tl,f in(('de',D_),('en',E_)):
        if k=='P': XT2[tl]['p'][r[0]]=f(r[1:]);T.append([tl,'m',f(r[1:])[0]]);continue
        z=x_[tl]
        if k in 'ERZ': z[k.lower()]=f(r);T.append([tl,'m' if k=='E' or k=='Z' and art_=='B' else v2,f(r)[0]])
        elif k=='S' and art_=='B': z['s'].append({'t':f(r)});T.append([tl,'m',f(r)[0]])
        elif k=='S': z['s'].append({'t':f(r[1:]),'a':[]});T.append([tl,v2,f(r[1:])[0]])
        elif k in '-~':
            if k!=('-' if tl=='de' else '~'): continue
            if art_=='B': z['s'][-1].update(fehl_(tl,r,z['s'][-1]['t'][0],n))
            else: z['s'][-1]['a'].append([0,r[0],'','',r[1],r[2]])
        elif k=='+': z['s'][-1]['a'].append([1,*f(r)]);T.append([tl,'f',f(r)[0]])
        elif k=='!': z['s'][-1]['a'].append([2,*f(r[1:])]);T.append([tl,'f',f(r[1:])[0]])
        elif k=='X': z['s'][-1]['x']=f(r);T.append([tl,v2,f(r)[0]])
        elif k=='N': j=0 if tl=='de' else 1;z['q'].append([r[0],[r[1+j],r[3+j],r[5+j]]])
for tl in XT2:
    assert len(XT2[tl]['p'])==3 and all('e' in z and 'r' in z and 'z' in z and len(z['s'])==3 and all('o' in s for s in z['s']) for z in XT2[tl]['b']),tl
    for z in XT2[tl]['a']: assert z.get('z') and len(z['s'])==4 and len(z['q'])==3 and all(sorted(a[0] for a in s['a'])==[0,1,2] and len({a[1] for a in s['a']})==3 and 'x' in s for s in z['s']) and all(len(set(q[1]))==3 for q in z['q']),(tl,z['wer'])
    json.dump(XT2[tl],open(R+f'stadt/t/{tl}/extra2.json','w'),ensure_ascii=False,separators=(',',':'))
# «Веди меня» и «Опиши прохожего» (extra3.txt) → stadt/t/<язык>/extra3.json
X3={tl:{'f':{'o':{},'w':{},'u':{},'r':[]},'b':{'l':{},'c':[],'d':[],'n':{},'k':{},'m':{},'g':[]}} for tl in('de','en')};s3={};bei3=[];o3={}
def T3(tl,v,t):
    for w in(('f','m') if v=='b' else (v,)): T.append([tl,w,t])
def nie3(np,k): return {'de':(f'Dann ist es nicht {np[0]}.',f'Und {np[0]} auch nicht.'),'en':(f"Then it's not {np[1]}.",f"And it's not {np[1]} either."),'uk':(f'Тоді це не {np[2]}.',f'І {np[2]} теж не підходить.'),'ru':(f'Тогда это не {np[3]}.',f'И {np[3]} тоже не подходит.')}[k]
for n,l in enumerate(open(R+'tools/stadt/extra3.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');soll={'O':(6,9),'W':(5,),'U':(6,13),'R':(7,),'I':(4,),'S':(1,),'+':(4,),'=':(5,),'-':(3,),'~':(3,),'Z':(4,),'V':(10,),'L':(5,),'C':(4,),'D':(4,),'N':(7,11),'K':(5,),'M':(9,),'G':(3,)}[k];assert len(r) in soll,('extra3',n,len(r),l[:80])
    for tl,z in(('de',0),('en',1)):
        F3=lambda a:[a[z],a[2],a[3]];XF,XB=X3[tl]['f'],X3[tl]['b']
        if k=='O': XF['o'][r[0]]=[*map(float,r[1:5]),F3(r[5:]) if len(r)>6 else 0]
        elif k=='W': XF['w'][r[0]]=F3(r[1:]);T3(tl,'b',r[1+z])
        elif k=='U':
            a=[r[1],r[2]] if not z else [r[3],r[3]];XF['u'][r[0]]={'t':[[x,r[4],r[5]] for x in a],**({'e':[[x,*(r[8:10] if not z else r[11:13])] for x in (r[6:8] if not z else [r[10]]*2)]} if len(r)>6 else {})}
            for x in dict.fromkeys(a): T3(tl,'f',x)
        elif k=='R':
            if not z: assert r[3] in('du','Sie')
            von,di=r[0].split(':');m3,nd=r[1].split(':');s3[tl]={'v':von,'g':di,'wer':[m3,nd if not z else r[2]],'sie':int(r[3]=='Sie'),'n':r[4:6],'s':[],'st':'f' if 'female' in m3 else 'm'};XF['r'].append(s3[tl])
        elif k in 'IZ': s3[tl][k.lower()]=F3(r);T3(tl,s3[tl]['st'],r[z])
        elif k=='S': p3,di=r[0].split(':');s3[tl]['s'].append({'p':p3,'g':di,'k':[]})
        elif k=='+': s3[tl]['s'][-1]['j']=F3(r);T3(tl,'f',r[z])
        elif k=='=':
            assert (r[0] in XF['o'] and XF['o'][r[0]][4]),('куда?',n,r[0]);s3[tl]['s'][-1]['k'].append([r[0],F3(r[1:])]);T3(tl,'f',r[1+z]);T3(tl,s3[tl]['st'],XF['o'][r[0]][4][0])
        elif k==('-' if not z else '~'): s3[tl]['s'][-1]['e']=r
        elif k=='V': b3=[x.strip() for x in r[z].split(' / ')];s3[tl]['v2']={'b':b3,'t':[' '.join(b3),r[2],r[3]],'x':r[4:7] if not z else r[7:10]};T3(tl,'f',' '.join(b3))
        elif k=='L': XB['l'][r[0]]=F3(r[1:]);T3(tl,'f',r[1+z])
        elif k in 'CD': XB[k.lower()].append(F3(r));T3(tl,'f' if k=='C' else 'b',r[z])
        elif k=='N':
            XB['n'][r[0]]={'k':r[1].split(','),'h':r[2],'n':[[[nie3(q,x)[i] for x in(tl,'uk','ru')] for i in(0,1)] for q in(r[3:7],r[7:]) if q]}
            for q in XB['n'][r[0]]['n']:
                for a in q: T3(tl,'f',a[0])
        elif k=='K': XB['k'][r[0]]=F3(r[1:])
        elif k=='M':
            t=r[1+z];i,j=t.index('['),t.index(']');o_=t[i+1:j].split('/');assert len(o_)==3 and len(set(o_))==3,(n,t);XB['m'][r[0]]={'a':t[:i],'b':t[j+1:],'o':o_,'t':[t[:i]+o_[0]+t[j+1:],r[3],r[4]],'w':r[5:7] if not z else r[7:9]};T3(tl,'f',t[:i]+o_[0]+t[j+1:])
        elif k=='G': XB['g'].append([r[0].split(','),r[1].split(','),r[2]])
for tl in X3:
    XF,XB=X3[tl]['f'],X3[tl]['b']
    for a in XF['r']:
        assert a.get('i') and a.get('z') and a.get('v2') and 3<=len(a['s'])<=4 and a['v'] in XF['o'],a['wer']
        for s in a['s']: assert s['p'] in XF['o'] and len(s['k'])==2 and 'j' in s and len({s['j'][0],s['e'][0],*(x[1][0] for x in s['k'])})==4,(tl,s)
    for L3,Z3,k3 in XB['g']:
        assert len(L3)==5 and set(Z3)<=set(L3)
        for p in L3: assert p in XB['n'] and os.path.exists(R+f'stadt/p/{p}.glb'),p
        for p in Z3:
            g3='f' if 'female' in p else 'm';assert k3 in XB['n'][p]['k'],(p,k3)
            for v3 in 'ab': assert f'{k3} {g3} {v3}' in XB['m'] and f"{XB['n'][p]['h']} {g3} {v3}" in XB['m'],(p,k3,v3)
    json.dump(X3[tl],open(R+f'stadt/t/{tl}/extra3.json','w'),ensure_ascii=False,separators=(',',':'))
# «Скажи городу» и «Фотоохота» (extra4.txt) → stadt/t/<язык>/extra4.json
X4={tl:{'a':[],'f':[],'l':{}} for tl in('de','en')};a4={};s4={};art4='';th4={};WE4={'laterne','tanne','baum','saeule','brunnen','mann','stand','halt','bank','taxi','rad','karre','rh','bh','baeck','buch','tor','tuer'}
import glob as g4
for f4 in sorted(g4.glob(R+'stadt/t/de/[0-9][0-9][0-9].json')):
    z4=json.load(open(f4,encoding='utf8'));e4=f4.replace('/de/','/en/')
    if z4.get('ort') and z4.get('d') and z4['ort'] not in th4 and os.path.exists(e4): th4[z4['ort']]=(z4['d'],{tuple(d[3:5]):d for d in json.load(open(e4,encoding='utf8'))['d']})
def ding4(ort,n,nr):   # вещь места на обоих языках
    d=next((d for d in th4[ort][0] if d[0]==n),None);assert d,('extra4: нет вещи',nr,ort,n);return {'de':d[:8],'en':th4[ort][1][tuple(d[3:5])][:8]}
def wert4(k,v):
    z=lambda x:float(x)
    if k in('pp','fl'): return [[z(x) for x in p.split(',')] for p in v.split('/')]
    if k in('c','farbe','n','klang','bei') and not re.fullmatch(r'\d+',v): return v
    p=[z(x) for x in v.split(',')];return p if len(p)>1 else p[0]
def luecke4(t,u,r,w,n):
    m=re.fullmatch(r'(.*?)\[([^\]]+)\](.*)',t);assert m,('extra4',n,t);o=m[2].split('/');assert len(o)==3 and len(set(o))==3,(n,t);return {'a':m[1],'b':m[3],'o':o,'t':[m[1]+o[0]+m[3],u,r],'w':w}
def kraft4(t): return [[k,float(v)] for k,v in(x.split(':') for x in t.split(','))]
for n,l in enumerate(open(R+'tools/stadt/extra4.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|')
    if k in 'AF': art4=k
    soll={'A':(8,),'O':(5,),'I':(4,),'S':(1,2),'B':(4,),'+':(5,),'=':(5,),'!':(4,),'<':(9,),'-':(3,),'~':(3,),'Q':(4,),'E':(9,),'V':(10,),'Z':(4,),'F':(2,),'N':(2,),'C':(9,),'R':(4,),'L':(5,)}[k];assert len(r) in soll,('extra4',n,len(r),l[:90])
    for tl,z in(('de',0),('en',1)):
        F4=lambda a:[a[z],a[2],a[3]];A=a4.get(tl);S=s4.get(tl);wer='f' if art4=='F' else None if k=='A' else A['x'] if A else 'f'
        if k=='A':
            md,nd=r[2].split(':');assert os.path.exists(R+f'stadt/p/{md}.glb'),md
            A=a4[tl]={'lv':r[0],'ort':r[1],'w':[md,nd if not z else r[3]],'t':r[4+z],'n':'' if r[6]=='-' else r[6].split(';')[0],'v':float((r[6].split(';')+['0'])[1]),'f':int(r[7]),'o':{},'s':[],'e':[],'x':'f' if 'female' in md else 'm'};X4[tl]['a'].append(A)
        elif k=='F': o4,_,v=r[1].partition(':');A=a4[tl]={'lv':r[0],'ort':o4,'s':[],**({'von':[float(x) for x in v.split(',')]} if v else {'d':[(d if not z else th4[o4][1][tuple(d[3:5])])[:8] for d in th4[o4][0] if tuple(d[3:5]) in th4[o4][1]]})};X4[tl]['f'].append(A)
        elif k=='O':
            q={a:wert4(a,b) for a,b in(x.split('=',1) for x in r[4].split(';') if x)};d=None
            if r[1][0]=='=':
                w,*p=r[1][1:].split('@');w=w.split('/');p=[[float(x) for x in y.split(',')] for y in p]
                d=[w[z],w[2],w[3],*(p[0][:2] if len(p)==1 else [0,0]),*([p[0],[p[1][0],0,p[1][1]]] if len(p)>1 else [''])]
            elif r[1]!='-': d=ding4(A['ort'],r[1],n)[tl]
            if 'bei' in q: q['cam']=d[3:5];q['bei']=ding4(A['ort'],q['bei'],n)['de'][3:5]
            A['o'][r[0]]=[d,r[2],float(r[3]),q]
        elif k in 'IQZ': A[k.lower()]=F4(r);T.append([tl,wer,r[z]])
        elif k=='S':
            S=s4[tl]={} if art4=='F' else {'k':r[0],'k0':int(len(r)>1)};A['s'].append(S)
            if art4=='F':
                L4=r[0].split(',')
                if 'von' in A: assert set(L4)<=WE4,(n,L4);S['d']=L4
                else: S['d']=[ding4(A['ort'],x,n)[tl][0] for x in L4]
                S['c']={}
            else: assert r[0] in A['o'],(n,r[0])
        elif k=='B': S['b']=F4(r);T.append([tl,wer,r[z]])
        elif k=='+': S['jx']=kraft4(r[0]);S['j']=F4(r[1:]);T.append([tl,'f',r[1+z]])
        elif k=='=': S['fx']=kraft4(r[0]);S['f']=F4(r[1:]);T.append([tl,'f',r[1+z]])
        elif k=='!': S['r']=F4(r);T.append([tl,wer,r[z]])
        elif k=='<': S['ux']=kraft4(r[0]);S['u']=luecke4(r[1+z],r[3],r[4],r[5:7] if not z else r[7:9],n);T.append([tl,'f',S['u']['t'][0]])
        elif k==('-' if not z else '~'): S['e']=r
        elif k=='E': assert r[0] in A['o'];A['e'].append({'k':r[0],**luecke4(r[1+z],r[3],r[4],r[5:7] if not z else r[7:9],n)});T.append([tl,'f',A['e'][-1]['t'][0]])
        elif k=='V': b4=[x.strip() for x in r[z].split(' / ')];A['v2']={'b':b4,'t':[' '.join(b4),r[2],r[3]],'x':r[4:7] if not z else r[7:10]};T.append([tl,'f',' '.join(b4)])
        elif k=='N': S['n']=r
        elif k=='C': key='*' if r[0]=='*' else r[0] if 'von' in A else ding4(A['ort'],r[0],n)[tl][0];S['c'][key]=luecke4(r[1+z],r[3],r[4],r[5:7] if not z else r[7:9],n);T.append([tl,'f',S['c'][key]['t'][0]])
        elif k=='R': S['r']=F4(r);T.append([tl,'f',r[z]])
        elif k=='L': X4[tl]['l'][r[0]]=F4(r[1:]);T.append([tl,'f',r[1+z]])
for tl in X4:
    for A in X4[tl]['a']:
        assert A['ort']=='gasse' or A['ort'] in th4,A['ort'];assert len(A['s'])==4 and len(A['e'])==2 and all(x in A for x in('i','q','z','v2')),(tl,A['t'])
        Z4={k:v[2] for k,v in A['o'].items()}   # пройти сценарий: каждый шаг что-то меняет, после исправления мир снова как надо
        for s in A['s']:
            assert all(x in s for x in('b','j','f','r','u','e')) and len({s['j'][0],s['f'][0],s['e'][0]})==3,(tl,s)
            for x in(s['jx'],s['fx'],s['ux']): assert all(k in Z4 for k,_ in x),(A['t'],x)
            assert any(Z4[k]!=v for k,v in s['jx']) and any(Z4[k]!=v for k,v in s['fx']),(tl,A['t'],'ничего не меняется',s['j'][0],s['f'][0])
            Z4.update(dict(s['jx']))
    for A in X4[tl]['f']: assert len(A['s'])==3 and A.get('i') and all(s.get('b') and s.get('n') and s.get('r') and ('*' in s['c'] or set(s['d'])<=set(s['c'])) for s in A['s']),(tl,A['ort'])
    json.dump(X4[tl],open(R+f'stadt/t/{tl}/extra4.json','w'),ensure_ascii=False,separators=(',',':'))
# «Моя правда» и «Два соседа спорят» (extra6.txt) → stadt/t/<язык>/extra6.json
X6={tl:{'w':{'g':[],'mo':[],'y':{},'j':[],'v':[]},'n':[]} for tl in('de','en')};w6={};q6={};n6={}
G6=lambda m:'f' if 'female' in m or 'child' in m else 'm'
def T6(tl,v,t):
    for w in(('f','m') if v=='b' else (v,)): T.append([tl,w,t])
def H6(h): a=h.split('~');return [a[0],a[-1]]                       # подсказка: одна на оба языка или uk~ru
def L6(t):                                                          # «mit [meiner/meine/meinen] Familie» → верно целиком, начало, конец, варианты
    if '[' not in t: return {'t':t}
    i,j=t.index('['),t.index(']');o=t[i+1:j].split('/');assert len(o)==3 and len(set(o))==3,t
    return {'t':t[:i]+o[0]+t[j+1:],'a':t[:i],'b':t[j+1:],'o':o}
DU6={'de':[(r'\bmein(e[rnms]?|)\b',r'dein\1'),(r'\bmich\b','dich'),(r'\bmir\b','dir')],'en':[(r'\bmy\b','your'),(r'\bme\b','you')]}
def D6(tl,t):
    for a,b in DU6[tl]: t=re.sub(a,b,t)
    return t
for n,l in enumerate(open(R+'tools/stadt/extra6.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k,r=l[0],l[2:].split('|');soll={'M':(6,),'Y':(5,),'J':(8,),'V':(3,),'@':(4,),'E':(4,),'?':(6,),'S':(4,6),'R':(4,),'D':(1,),'.':(8,),'r':(4,),'!':(4,),'N':(7,),'A':(4,),'B':(4,),'P':(8,),'Q':(8,),'p':(4,),'q':(4,),'W':(6,),'L':(6,),'K':(6,),'X':(5,),'T':(5,),'Z':(2,4)}[k];assert len(r) in soll,('extra6',n,len(r),l[:80])
    for tl,z in(('de',0),('en',1)):
        F6=lambda a:[a[z],a[2],a[3]];W6,N6=X6[tl]['w'],X6[tl]['n']
        if k=='M': W6['mo'].append([r[z],*r[2:]])
        elif k=='Y': W6['y'][r[0]]=F6(r[1:]);('{' in r[1+z]) or T6(tl,'b',r[1+z])
        elif k=='J': W6['j'].append({'t':[r[0+3*z],r[6],r[7]],'f':r[1+3*z],'h':H6(r[2+3*z])});T6(tl,'f',r[3*z])
        elif k=='V': W6['v'].append({'t':r[0],'f':r[1],'h':H6(r[2])})
        elif k=='@':
            m,*nm=r[1].split(':');m2,*n2=r[3].split(':');w6[tl]={'ort':r[0],'wer':[m,nm[z],nm[2],nm[3]],'ort2':r[2],'wer2':[m2,n2[z],n2[2],n2[3]],'q':[]};W6['g'].append(w6[tl])
        elif k=='Z' and len(r)==2: n6[tl]['l'][-1]['z']=r
        elif k in 'EZ': w6[tl][k.lower()]=F6(r);T6(tl,G6(w6[tl]['wer'][0]),r[z])
        elif k=='?': q6[tl]={'k':r[0],'lv':r[1],'f':F6(r[2:]),'o':[],'re':[]};w6[tl]['q'].append(q6[tl]);T6(tl,G6(w6[tl]['wer'][0]),r[2+z])
        elif k=='S': q6[tl]['s']=F6(r);q6[tl]['sl']=H6(r[4+z]) if len(r)>4 and r[4+z] else 0
        elif k=='R': q6[tl]['r']=F6(r)
        elif k=='D': q6[tl]['d']=r[0]
        elif k=='.':
            c=L6(r[2+z]);assert ('o' in c)==bool(r[6+z]) and ('o' in c or '[' in q6[tl]['s'][0]),('подсказка',tl,n)
            q6[tl]['o'].append({'p':r[0],'g':int(r[1]),**c,'u':[r[4],r[5]],**({'h':H6(r[6+z])} if 'o' in c else {})})
        elif k=='r': q6[tl]['o'][-1]['r']=F6(r)
        elif k=='!': q6[tl]['re'].append(F6(r));T6(tl,G6(w6[tl]['wer'][0]),r[z])
        elif k=='N':
            wer=[[(a:=x.split(':'))[0],a[1+z],a[3],a[4]] for x in r[3:5]];n6[tl]={'k':r[0],'lv':r[1],'ort':r[2],'wer':wer,'n':r[5+z],'P':[],'Q':[],'l':[]};N6.append(n6[tl])
        elif k in 'AB': n6[tl][k.lower()]=F6(r);T6(tl,G6(n6[tl]['wer'][k=='B'][0]),r[z])
        elif k in 'PQ': n6[tl][k].append([F6(r[:4]),F6(r[4:])]);T6(tl,'f',r[z]);T6(tl,G6(n6[tl]['wer'][k=='Q'][0]),r[4+z])
        elif k in 'pq': n6[tl][k]=[r[2*z],H6(r[1+2*z])]
        elif k in 'WK':
            c={**L6(r[z]),'u':r[2:4],'h':H6(r[4+z])};T6(tl,'f',c['t'])
            if k=='W': n6[tl]['w']=c
            else: n6[tl]['l'][-1]['s']=c
        elif k=='L': assert r[5] in('A','B');n6[tl]['l'].append({'p':r[0],'n':F6(r[1:5]),'an':int(r[5]=='B'),'x':[],'t':[]})
        elif k in 'XT': n6[tl]['l'][-1][k.lower()].append([int(r[0]=='B'),*F6(r[1:])]);T6(tl,G6(n6[tl]['wer'][r[0]=='B'][0]),r[1+z])
# порядковые числа: am ersten … am einunddreißigsten / first … thirty-first
OD6=['ersten','zweiten','dritten','vierten','fünften','sechsten','siebten','achten','neunten','zehnten','elften','zwölften',*[x+'zehnten' for x in('drei','vier','fünf','sech','sieb','acht','neun')],'zwanzigsten',*[x+'undzwanzigsten' for x in('ein','zwei','drei','vier','fünf','sechs','sieben','acht','neun')],'dreißigsten','einunddreißigsten']
OE6='first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth'.split();CE6='one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
OE6+=['twenty-'+x for x in OE6[:9]]+['thirtieth','thirty-first'];CE6+=['twenty-'+x for x in CE6[:9]]+['thirty','thirty-one']
X6['de']['w']['zahl'],X6['en']['w']['zahl']=[OD6],[OE6,CE6];assert all(len(x)==31 for x in(OD6,OE6,CE6))
for tl in X6:
    W6,N6=X6[tl]['w'],X6[tl]['n'];KE6=set();assert len(W6['g'])==10 and len(W6['mo'])==12 and len(N6)==10
    for x in W6['zahl'][0]: T6(tl,'f','am '+x if tl=='de' else x)
    for m in W6['mo']: T6(tl,'f',m[0] if tl=='de' else 'on '+m[0])
    klein=lambda t:t if tl=='en' and t[:2] in('I ',"I'") else t[0].lower()+t[1:]
    for g in W6['g']:
        assert g.get('e') and g.get('z') and len(g['q'])==3
        for q in g['q']:
            assert q['k'] not in KE6 and q.get('s') and q.get('r') and q.get('d') and q['re'];KE6.add(q['k'])
            for t in q['s']+q['r']: assert t.count('{}')==1,t
            v=G6(g['wer2'][0]);ja=W6['y']['stimmt'][0].replace('{N}',g['wer'][1])
            if q['k']=='geb':
                for i,m in enumerate(W6['mo']):
                    f=('im ' if tl=='de' else 'in ')+m[0];T6(tl,v,ja.replace('{}',q['r'][0].replace('{}',f)));T6(tl,'f',f'Nein, ich habe gesagt, dass ich {f} Geburtstag habe.' if tl=='de' else f"{W6['v'][i%3]['t']} my birthday is {f}.")
                continue
            assert len(q['o'])==4 and len({o['u'][0] for o in q['o']})==4 and {o['g'] for o in q['o']}<=set(range(1,len(q['re'])+1)),(q['k'])
            for i,o in enumerate(q['o']):
                p6=('w/'+o['p'][2:].split('#')[0]+'.webp') if o['p'][0]=='w' else 'o/'+o['p'][2:].split('#')[0]+'_k.webp';assert os.path.exists(R+'stadt/'+p6),('картинка',p6)
                s6=L6(q['s'][0]);voll=s6['t'].replace('{}',o['t']);o.setdefault('r',[D6(tl,o['t']),*o['u']])
                T6(tl,'f',voll);T6(tl,v,ja.replace('{}',q['r'][0].replace('{}',o['r'][0])))
                T6(tl,'f',f"Nein, ich habe gesagt, dass {q['d'].replace('{}',o['t'])}." if tl=='de' else f"{W6['v'][i%3]['t']} {klein(voll)}")
    for a in N6:
        assert all(x in a for x in('a','b','p','q','w')) and len(a['P'])==len(a['Q'])==2 and len(a['l'])==3,a['k']
        for x in a['l']: assert len(x['x'])==2 and len(x['t'])==2 and 'z' in x and 's' in x and x['x'][0][0]==x['an'],(a['k'],x['n'])
        for m,*_ in a['wer']: assert os.path.exists(R+f'stadt/p/{m}.glb'),m
    json.dump(X6[tl],open(R+f'stadt/t/{tl}/extra6.json','w'),ensure_ascii=False,separators=(',',':'))
# «Договорись» и «Трамвай живёт» (extra5.txt) → stadt/t/<язык>/extra5.json
X5={tl:{'t':[],'tg':{},'r':[],'k':{},'y':{},'rg':{}} for tl in('de','en')};T5=[]
def t5(tl,v,t):
    if [tl,v,t] not in T5: T5.append([tl,v,t])
def g5(m): return 'f' if 'female' in m else 'm'
TAG5={'de':['Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag'],'en':['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']};KT5='Mo Di Mi Do Fr Sa So'.split()
def uhr5(tl,h):
    Z=['zwölf','eins','zwei','drei','vier','fünf','sechs','sieben','acht','neun','zehn','elf'] if tl=='de' else ['twelve','one','two','three','four','five','six','seven','eight','nine','ten','eleven'];i=int(h)%12;halb=h%1
    return (Z[i] if not halb else 'halb '+Z[(i+1)%12]) if tl=='de' else Z[i]+(' thirty' if halb else '')
def sag5(tl,s,d,h): return s.replace('{T}',TAG5[tl][d]).replace('{Z}',uhr5(tl,h))
def zu5(p,d,h): return any(a==d and x<=h<y for c in p['c'] for a,x,y in c['b'])
def zeit5(s): return [[KT5.index(q.split(' ')[0]),*map(float,q.split(' ')[1].split('-'))] for q in s.split(';')]
def fe5(r): return [[r[i],r[i+1],r[i+2]] for i in range(0,len(r),3)]
sek5=None
for n,l in enumerate(open(R+'tools/stadt/extra5.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip(): continue
    if l[0]=='#':
        if l.startswith('# ── '): sek5='t' if 'Договорись' in l else 'r'
        continue
    k,r=l[0],l[2:].split('|');soll={'t':{'D':11,'P':3,'E':4,'C':9,'N':5,'J':4,'V':16,'W':10,'M':5,'Z':4,'G':5,'R':16},'r':{'F':8,'I':6,'H':6,'A':4,'X':5,'U':6,'E':4,'T':4,'+':4,'=':8,'-':3,'~':3,'D':4,'Q':16,'Z':6,'K':5,'Y':5,'S':5}}[sek5][k];assert len(r)==soll,('extra5',n,k,len(r),soll,l[:80])
    for tl,z in(('de',0),('en',1)):
        L5=lambda a:[a[z],a[2],a[3]];Y5=X5[tl];s5=Y5['t' if sek5=='t' else 'r'];c5=s5[-1] if s5 else None
        if sek5=='t':
            if k=='D': v5,b5=r[7].split('/')[0].split('-');s5.append({'lv':r[0],'n':L5(r[1:5]),'o':r[5],'d':[KT5.index(x) for x in r[6].split(',')],'v':int(v5),'b':int(b5),'s':int(r[7].split('/')[1])/60,'w':{} if r[8]=='-' else {KT5.index(x.split(':')[0]):x.split(':')[1] for x in r[8].split(',')},'dg':'' if r[9]=='-' else r[9],'kd':[] if r[10]=='-' else r[10].split(','),'p':[],'m':[]})
            elif k=='P': m5,nd=r[0].split(':');c5['p'].append({'w':[m5,nd if not z else r[1]],'o':r[2],'c':[]})
            elif k=='E': c5['p'][-1]['e']=L5(r);t5(tl,g5(c5['p'][-1]['w'][0]),r[z])
            elif k=='C': p5=c5['p'][-1];p5['c'].append({'b':zeit5(r[0]),'t':L5(r[1:5]),'r':L5(r[5:9])});[t5(tl,g5(p5['w'][0]),x) for x in(r[1+z],r[5+z])]
            elif k=='N': p5=c5['p'][-1];p5['c'].append({'b':zeit5(r[0]),'n':1,'r':L5(r[1:5])});t5(tl,g5(p5['w'][0]),r[1+z])
            elif k=='J': c5['p'][-1]['j']=L5(r);t5(tl,g5(c5['p'][-1]['w'][0]),r[z])
            elif k in 'VR': q5={'t':L5(r[:4]),'e':fe5(r[4:10] if not z else r[10:16])};c5.__setitem__('V',q5) if k=='V' else Y5['tg'].__setitem__('R',q5)
            elif k=='W': c5['W']={'t':L5(r[:4]),'e':fe5(r[4:7] if not z else r[7:10])}
            elif k=='M': i5='ab'.index(r[0]);c5['m'].append([i5,L5(r[1:])]);t5(tl,g5(c5['p'][i5]['w'][0]),r[1+z])
            elif k=='Z': c5['z']=L5(r);t5(tl,g5(c5['p'][0]['w'][0]),r[z])
            elif k=='G': Y5['tg'][r[0]]=L5(r[1:]);t5(tl,r[0][-1],r[1+z])
        else:
            if k=='F': s5.append({'lv':r[0],'ln':[r[1],r[2+z],r[4+z],[[x.split('>')[0],x.split('>')[1+z]] for x in r[7].split(';')]],'o':r[6],'h':[]});e5=None
            elif k=='I': m5,nd=r[0].split(':');c5['i']=[[m5,nd if not z else r[1]],L5(r[2:])];t5(tl,g5(m5),r[2+z])
            elif k=='H': c5['h'].append({'k':r[0][0],**({'x':1} if '!' in r[0] else {}),**({'w':1} if '*' in r[0] else {}),'o':r[1],'n':L5(r[2:]),**({'e':Y5['_e']} if Y5.get('_e') else {})});Y5['_e']=None
            elif k=='A': c5['h'][-1]['a']=L5(r);t5(tl,'f',r[z])
            elif k=='X': c5['h'][-1]['p']=[r[0],L5(r[1:])];t5(tl,g5(r[0]),r[1+z])
            elif k=='U': c5['h'][-1]['u']=[r[0],r[1+z],r[3+z],[[x.split('>')[0],x.split('>')[1+z]] for x in r[5].split(';')]]
            elif k=='E': m5,nd=r[1].split(':');Y5['_e']={'k':r[0],'w':[m5,nd if not z else r[2]],**({} if r[3]=='-' else {'d':r[3]})}
            elif k=='T': Y5['_e']['t']=L5(r);t5(tl,g5(Y5['_e']['w'][0]),r[z])
            elif k=='+': Y5['_e']['j']=L5(r);t5(tl,'f',r[z])
            elif k=='=': Y5['_e']['g']=L5(r[:4]);Y5['_e']['r']=L5(r[4:]);t5(tl,'f',r[z]);t5(tl,g5(Y5['_e']['w'][0]),r[4+z])
            elif k==('-' if not z else '~'): Y5['_e']['f']=r
            elif k=='D': Y5['_e']['s']=L5(r);t5(tl,g5(Y5['_e']['w'][0]),r[z])
            elif k=='Q': c5['q']={'t':L5(r[:4]),'e':fe5(r[4:10] if not z else r[10:16])};t5(tl,'f',r[z])
            elif k=='Z': m5,nd=r[0].split(':');c5['z']=[[m5,nd if not z else r[1]],L5(r[2:])];t5(tl,g5(m5),r[2+z])
            elif k in 'KY': Y5[k.lower()][r[0]]=L5(r[1:]);t5(tl,'f',r[1+z])
            elif k=='S': Y5['rg'][r[0]]=L5(r[1:]);t5(tl,r[0][-1],r[1+z])
for tl in X5:
    Y5=X5[tl];Y5.pop('_e',None);R5=set()
    for i5,D5 in enumerate(Y5['t']):
        A5,B5=D5['p'];S5=[(d,D5['v']+j*D5['s']) for d in D5['d'] for j in range(int((D5['b']-D5['v'])/D5['s']))];frei=[x for x in S5 if not zu5(A5,*x) and not zu5(B5,*x)];assert frei and len(D5['p'])==2 and D5['V'] and D5['W'] and D5['z'] and len(D5['m'])>1,(tl,D5['n'],frei)
        for q5 in D5['p']: assert q5['e'] and q5['j'] and os.path.exists(R+f"stadt/p/{q5['w'][0]}.glb") and os.path.exists(R+f"stadt/o/{q5['o']}.json"),q5['w']
        if tl=='de': print('  встреча',i5,D5['lv'],D5['n'][0],[f'{KT5[d]} {h:g}' for d,h in frei])
        # фразы ученика: предложить можно любую клетку; передать — то, на что согласился второй, и соседнее время по ошибке
        for x in S5: t5(tl,'f',sag5(tl,D5['V']['t'][0],*x))
        for d,h in S5:
            if zu5(B5,d,h): continue
            t5(tl,'f',sag5(tl,D5['W']['t'][0],d,h));R5.add(h)
            for g in(1,-1):
                if D5['v']<=h+g<D5['b']: t5(tl,'f',sag5(tl,D5['W']['t'][0],d,h+g))
    for h in sorted(R5): t5(tl,'f',sag5(tl,Y5['tg']['R']['t'][0],0,h))
    for i5,D5 in enumerate(Y5['r']):
        H5=D5['h'];assert H5[-1]['k']=='a' and all(x['k'] in 'wau' and x['a'] and x['p'] and ('u' in x)==(x['k']=='u') and os.path.exists(R+f"stadt/o/{x['o']}.json") and os.path.exists(R+f"stadt/p/{x['p'][0]}.glb") for x in H5) and D5['q'] and D5['z'],(tl,i5)
        for x in H5:
            if 'e' in x: assert all(q in x['e'] for q in 'tjgrfs') and os.path.exists(R+f"stadt/p/{x['e']['w'][0]}.glb"),(tl,i5,x['e'])
    json.dump(Y5,open(R+f'stadt/t/{tl}/extra5.json','w'),ensure_ascii=False,separators=(',',':'))
T+=T5;print('extra5: реплик',len(T5))
# фразы у кассы: верные из KARTE_ в stadt.js
q=open(R+'stadt/stadt.js',encoding='utf8').read();i=q.index('const KARTE_=');k=q.index('KARTE_E=',i);e=q.index('kl_=',k)
T+=[[l,'f',m] for l,z in(('de',q[i:k]),('en',q[k:e])) for m in re.findall(r"\w+:\[\['([^']+)'",z)]
json.dump(T,open('/tmp/rb/stimmen.json','w'),ensure_ascii=False);print('поручений',len(A),'товаров',len(WA),'реплик всего',len(T))
os.replace(R+'stadt/t/index_.json',R+'stadt/t/index.json')
