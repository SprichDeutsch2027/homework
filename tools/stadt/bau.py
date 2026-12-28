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
# английские сцены: тот же номер, место и координаты — из немецкой сцены (themen_en.txt)
DE={c['id']:c for c in X if c['tl']=='de'};NAME={t['id']:t['name'] for t in json.load(open(R+'words/data_en/meta.json'))['topics']};EN=[];c=None
# слова английской темы: уроки сайта (data_lx_en) + предметы сцены; формат — как у немецких станций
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
STOFF=set("coffee juice tea water milk cheese meat bread butter jam fruit fabric chess rain fog snow hay smoke wood pet food tape sunscreen gum chocolate popcorn candy hot chocolate mulled wine fall heating toothpaste soap medicine".split())|{'hot chocolate','mulled wine','pet food'}
def art_en(w):
    b=re.sub(r'^the ','',w)
    if b=='sky': return 'the sky'
    if b in STOFF or b in ('fish','string lights','stairs') or (b.endswith('s') and not b.endswith('ss') and b not in ('bus','thermos')): return b if b!='fish' else 'a fish'
    return ('an ' if re.match(r'[aeiouA]|hour',b) and not re.match(r'uni|eu',b) else 'a ')+b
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
json.dump({'de':[[c['id'],c['ort'],c['weg'],c['guide'],c['ein']] for c in X if c['tl']=='de'],'en':[[c['id'],c['ort'],c['weg'],c['guide'],c['ein'],len(c['w'])] for c in X if c['tl']=='en']},open(R+'stadt/t/index.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(X),'из',len(X2),'тем; реплик для записи',len(T))

# ── поручения и товары
import cv2
A=[];c=None
for n,l in enumerate(open(R+'tools/stadt/auftraege.txt',encoding='utf8'),1):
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
os.makedirs(R+'stadt/w',exist_ok=True);DD={(c['id'],d[0]):(c['ort'],d) for c in X2 if c['tl']=='de' for d in c['d']}
def schnitt(name,ort,u,v,b):
    im=cv2.imread(R+f'stadt/o/{ort}.webp');H,W=im.shape[:2];q=int(b*W);x,y=int(u*W),int(v*H);x=min(max(x,q),W-q);y=min(max(y,q),H-q);cv2.imwrite(R+f'stadt/w/{name}.webp',cv2.resize(im[y-q:y+q,x-q:x+q],(220,220),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,80])
name=lambda w:re.sub(r'[^a-z]','',w.split(' ',1)[1].lower().replace('ä','ae').replace('ö','oe').replace('ü','ue').replace('ß','ss'))
WA=[];ENW={(c['id'],DE[c['id']]['d'][i][0]):e[0] for c in X2 if c['tl']=='en' for i,e in enumerate(c['d'])}
json.dump({t['id']:t['name'] for t in json.load(open(R+'words/data_en/meta.json'))['topics']},open(R+'stadt/t/en/namen.json','w'),ensure_ascii=False,separators=(',',':'))
for l in open(R+'tools/stadt/waren.txt',encoding='utf8'):
    if l[0]=='#' or not l.strip(): continue
    r=l.rstrip('\n').split('|');o,d=DD[(int(r[0]),r[1])];schnitt(name(r[1]),o,d[3],d[4],float(r[3]));WA.append([int(r[0]),r[1],d[1],d[2],int(r[2]),name(r[1]),r[4] if len(r)>4 else '',ENW[(int(r[0]),r[1])]])
for a in A:
    t,w=a['bild'].split(':');o,d=DD[(int(t),w)];schnitt(name(w),o,d[3],d[4],.036);a['bild']=name(w)
    for x in [x for h in a['halt'] for s in h['s'] if s[0] in 'NKWF' for x in [s[2] if s[0] in 'FW' else s[1]]]:
        if not os.path.exists(R+f'stadt/w/{name(x)}.webp'): print('нет картинки вещи',x)
    a['dinge']={x:[name(x),*next(d[1:3] for (i,w),(o,d) in DD.items() if w==x)] for x in {s[2] if s[0] in 'FW' else s[1] for h in a['halt'] for s in h['s'] if s[0]!='H'}}
    json.dump(a,open(R+f"stadt/t/de/a{a['id']:02d}.json",'w'),ensure_ascii=False,separators=(',',':'));v=lambda i:'f' if 'female' in i else 'm'
    T+=[['de',v(a['guide'][0]),a['ein'][0]]]+[['de',v(h['wer'][0]),t] for h in a['halt'] for t in [h['da'][0],h['ende'][0]]+[s[1][0] for s in h['s'] if s[0] in 'HFW']+[s[3][0] for s in h['s'] if s[0]=='K']]+[['de','f',q[1]] for h in a['halt'] for s in h['s'] if s[0]=='H' for q in s[2] if q[0]]
I=json.load(open(R+'stadt/t/index.json'));I['auf']=[[a['id'],a['titel'],a['bild'],[h['ort'] for h in a['halt']],a['guide'],a['ein'],a['lohn']] for a in A];I['waren']=WA;json.dump(I,open(R+'stadt/t/index.json','w'),ensure_ascii=False,separators=(',',':'))
# фразы у кассы: верные из KARTE_ в stadt.js
q=open(R+'stadt/stadt.js',encoding='utf8').read();i=q.index('const KARTE_=');k=q.index('KARTE_E=',i);e=q.index('kl_=',k)
T+=[[l,'f',m] for l,z in(('de',q[i:k]),('en',q[k:e])) for m in re.findall(r"\w+:\[\['([^']+)'",z)]
json.dump(T,open('/tmp/rb/stimmen.json','w'),ensure_ascii=False);print('поручений',len(A),'товаров',len(WA),'реплик всего',len(T))
