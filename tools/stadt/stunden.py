#!/usr/bin/env python3
"""Темы 101–750 в городе: где проходит урок (stadt/t/stunde.json {de|en:{тема: место}}) и английские слова тем (stadt/t/en/wNNN.json).
Английские слова — из words/data/sprint/en_*.json (12 тыс. с примерами): к теме — по общему переводу с немецкой темой, потом по миру (код 01–25), остальные — в темы своего уровня, где слов меньше."""
import glob,json,re,collections,os
R=os.path.dirname(os.path.abspath(__file__))+'/../../'
W=json.load(open(R+'welt/t/index.json'));IX=json.load(open(R+'stadt/t/index.json'));INFO={x[0]:x for x in W}
nz=lambda s:re.sub(r'\(.*?\)','',(s or '').lower().replace('ё','е')).strip()
tk=lambda s:{x.strip() for x in re.split(r'[,;/]',nz(s)) if len(x.strip())>2}
DW={x[0]:json.load(open(R+f'welt/t/{x[0]:03d}.json'))['w'] for x in W}
rt=collections.defaultdict(set);ut=collections.defaultdict(set)
for i,L in DW.items():
    for w in L:
        for t in tk(w[2]): rt[t].add(i)
        for t in tk(w[1]): ut[t].add(i)
RG=['A1','A2','A2-B1','B1','B2','C1'];rg=lambda l:{'A1':0,'A2':1,'A2-B1':2,'B1':3,'B2':4,'C1':5,'C2':5}[l]
EN={i:[] for i in INFO};rest=[];gesehen=set()
def form(w,s):
    k=re.sub(r'^(to|a|an|the|some) ','',w.lower());low=s.lower();UN={'be':r"(am|is|are|was|were|been|being|be)"}
    m=re.search(r'\b'+re.escape(k)+r'(s|es|ed|d|ing|er|est|ly)?\b',low)
    if not m and ' ' not in k and len(k)>3: m=re.search(r'\b'+re.escape(k[:-1])+r'\w{0,4}\b',low)
    if not m and ' ' in k:
        a=k.split();m=re.search(r'\b'+re.escape(a[0][:max(3,len(a[0])-1)])+r'\w{0,4} '+re.escape(' '.join(a[1:]))+r'\b',low)
    return (m.start(),m.end()-m.start()) if m else (-1,0)
def art(w): return 'v' if w.startswith('to ') else 'n' if re.match(r'(a|an|the|some) ',w) else 'p' if ' ' in w else 'a'
for L in('A1','A2','B1','B2','C1','C2'):
    for w in json.load(open(R+f'words/data/sprint/en_{L}.json'))['w']:
        k=w[0].lower()
        if k in gesehen: continue
        gesehen.add(k);a,n=form(w[0],w[4]) if w[4] else (-1,0)
        e=[w[0],w[1],w[2],w[4] or w[0],a,n,w[5] or w[1],w[6] or w[2],art(w[0]),L,'']
        s=collections.Counter()
        for t in tk(w[2]):
            for i in rt.get(t,()): s[i]+=1
        for t in tk(w[1]):
            for i in ut.get(t,()): s[i]+=1
        C=[(v+(1 if INFO[i][2]==w[3] else 0)-abs(rg(INFO[i][3])-rg(L))*.35,i) for i,v in s.items() if v>=2]
        rest.append((max(v for v,_ in C) if C else 0,[i for v,i in C if C and v>=max(x for x,_ in C)-.5],w[3],e))
kopf_=lambda w:re.sub(r'^(an?|the|to|some) ','',w.lower());rest.sort(key=lambda x:-x[0]);MAX=34
HAB={i:{q[0].lower() for q in d['w']+d['d']} for i in range(1,101) for d in [json.load(open(R+f'stadt/t/en/{i:03d}.json'))]} # слова, которые уже есть в местах 1–100
ALT=set().union(*HAB.values())
def wohin(K): K=[i for i in K if i>100];return min(K,key=lambda i:len(EN[i])) if K else None
# слова, разложенные по смыслу (en_themen.txt: слово|тема|запасная): сначала своя тема, при переполнении — запасная
TH={}
if os.path.exists(R+'tools/stadt/en_themen.txt'):
    for l in open(R+'tools/stadt/en_themen.txt',encoding='utf8'):
        w,a_,b_=l.rstrip('\n').split('|');TH[w]=(int(a_),int(b_))
if TH:
    V=[e for g,K,code,e in rest if e[0] in TH];VZ=26;V.sort(key=lambda e:0 if e[3]!=e[0] else 1)
    for e in V:
        a_,b_=TH[e[0]];EN[a_ if len(EN[a_])<VZ or len(EN[b_])>=VZ else b_].append(e)
    # темы, где слов меньше 12, забирают свои «запасные» из переполненных
    for i in sorted((i for i in EN if i>100),key=lambda i:len(EN[i])):
        if len(EN[i])>=12: continue
        for e in V:
            a_,b_=TH[e[0]];j=a_ if e in EN[a_] else b_
            if i in(a_,b_) and j!=i and len(EN[j])>16: EN[j].remove(e);EN[i].append(e)
            if len(EN[i])>=12: break
for g,K,code,e in rest:
    if e[0] in TH: continue
    if e[0].lower() in ALT or re.sub(r'^(an?|the) ','',e[0].lower()) in ALT: continue
    if e[9]=='C2' and not K and not code: continue   # редкие слова без темы не берём
    if not code and K: code=INFO[K[0]][2]
    i=wohin([i for i in K if len(EN[i])<MAX]) if K else None
    if i is None and code: i=wohin([x[0] for x in W if x[2]==code and abs(rg(x[3])-rg(e[9]))<=1 and len(EN[x[0]])<MAX])
    if i is None: i=wohin([x[0] for x in W if abs(rg(x[3])-rg(e[9]))<=(1 if rg(e[9])<4 else 0) and len(EN[x[0]])<MAX+20]) or wohin([x[0] for x in W])
    EN[i].append(e)
os.makedirs(R+'stadt/t/en',exist_ok=True)
# слова, которых темам не хватало (en_neu.txt: W тема|слово|uk|ru|предложение|uk|ru|уровень|часть)
if os.path.exists(R+'tools/stadt/en_neu.txt'):
    hat={kopf_(e[0]) for L in EN.values() for e in L};schl=[]
    for l in open(R+'tools/stadt/en_neu.txt',encoding='utf8'):
        r=l[2:].rstrip('\n').split('|');assert len(r)==9,l
        if kopf_(r[1]) in hat: continue
        hat.add(kopf_(r[1]));a,n=form(r[1],r[4]);schl+=[r[1]] if a<0 else [];EN[int(r[0])].append([r[1],r[2],r[3],r[4],a,n,r[5],r[6],r[8],r[7],''])
    if schl: print('форма не найдена:',len(schl),schl[:30])
# свои предложения к словам тем (satz_en.txt / satz_de.txt: тема|слово|предложение с *формой*|uk|ru), верные значения (en_gloss.txt), слова вне уроков (en_weg.txt)
def saetze(f):
    D={}
    if os.path.exists(R+f):
        for l in open(R+f,encoding='utf8'):
            r=l.rstrip('\n').split('|')
            if len(r)!=5 or r[2].count('*')!=2: continue
            a_=r[2].index('*');b_=r[2].index('*',a_+1);D[int(r[0]),r[1]]=[r[2].replace('*',''),a_,b_-a_-1,r[3],r[4]]
    return D
SE=saetze('tools/stadt/satz_en.txt');SD=saetze('tools/stadt/satz_de.txt')
GL={l.split('|')[0]:l.rstrip('\n').split('|')[1:] for l in open(R+'tools/stadt/en_gloss.txt',encoding='utf8') if l[0]!='#' and '|' in l};ENWEG={l.strip() for l in open(R+'tools/stadt/en_weg.txt',encoding='utf8') if l[0]!='#'}
SW_={w:v for (t,w),v in SE.items()}
for i in EN:
    if i<=100: continue
    EN[i]=[e for e in EN[i] if e[0] not in ENWEG]
    for e in EN[i]:
        if e[0] in GL: e[1],e[2]=GL[e[0]]
        q=SE.get((i,e[0])) or SW_.get(e[0])
        if q: e[3:8]=q
        elif e[3]!=e[0] and (e[6]==e[1] or e[7]==e[2]): e[3:8]=[e[0],-1,0,e[1],e[2]]   # нет перевода предложения — без предложения

for i,L in EN.items():
    if i>100: json.dump({'id':i,'w':L},open(R+f'stadt/t/en/w{i}.json','w'),ensure_ascii=False,separators=(',',':'))
# место урока: свой мир, общие слова с вещами места, без повторов подряд
kopf=lambda w:re.sub(r'^(der|die|das|sich|an?|the|to|some) ','',w.lower())
NAH={'21':[100,3,6,16,53,89],'22':[1,17,47,84,83,6],'19':[100,3,86,6,4,17],'20':[86,89,16,50,53],'12':[10,41,76,49,93,24],'11':[28,49,24,93,10],'10':[81,82,31,59,87],'23':[47,97,98,6,29],'05':[49,27,53,20,7],'16':[71,72,17,1],'17':[48,92,72,88],'24':[73,95,35,5,76],'08':[34,78,3,2,77],'04':[20,21,55,56,43]}   # миры, где своих мест мало: родственные места
# свои места (orte101.txt) и их вещи (dinge101.txt)
EX={};EXT={}
for l in open(R+'tools/stadt/orte101.txt',encoding='utf8'):
    if l[0]=='#' or not l.strip(): continue
    o,m,de,en,t=l.rstrip('\n').split('|');EX[o]={'de':[m,de],'en':[m,en],'d':{'de':[],'en':[]}}
    for q in t.split(): assert int(q) not in EXT,(o,q);EXT[int(q)]=o
o=None
if os.path.exists(R+'tools/stadt/dinge101.txt'):
    for l in open(R+'tools/stadt/dinge101.txt',encoding='utf8'):
        if l[0]=='@': o=l[1:].strip();assert o in EX,o
        elif l[0]=='D':
            r=l[2:].rstrip('\n').split('|');assert len(r)==10,l;uv=[float(r[4]),float(r[5])]
            EX[o]['d']['de'].append([r[0],r[2],r[3],*uv,r[6],r[8],r[9]]);EX[o]['d']['en'].append([r[1],r[2],r[3],*uv,r[7],r[8],r[9]])
OUT={}
for tl in('de',):   # место у темы одно на оба языка
    P={}
    for x in IX[tl]:
        if x[0]>100: continue
        d=json.load(open(R+f'stadt/t/{tl}/{x[0]:03d}.json'));P[x[0]]=({kopf(q[0]) for q in d['d']},{kopf(q[0]) for q in d['w']},x[1])
    N=collections.Counter();O=OUT[tl]={};alt=[]
    for x in W:
        i=x[0]
        if i<=100: continue
        if i in EXT: O[i]=EXT[i];alt.append(EXT[i]);continue
        S={kopf(w[0]) for w in (DW[i] if tl=='de' else EN[i])};txt=' '.join(S)+' '+x[1].lower();b=[]
        for p,(d,w,ort) in P.items():
            v=(2.4 if INFO[p][2]==x[2] else 2.1 if p in NAH.get(x[2],()) else 0)+1.1*sum(1 for q in d if q in S or len(q)>4 and q in txt)+.25*len(S&w)-.3*N[p]-(3 if ort in alt[-6:] else 0);b.append((v,-p,p,ort))
        v,_,p,ort=max(b);N[p]+=1;alt.append(ort);O[i]=p
    print(tl,'уроков',len(O),'мест',len(N),'больше всего',N.most_common(3))
# места закреплены (stunde_orte.json): истории написаны от лица именно этих хозяев; удалить файл — пересчитать заново
FEST=R+'tools/stadt/stunde_orte.json'
if os.path.exists(FEST): OUT['de']={int(k):v for k,v in json.load(open(FEST)).items()}
else: json.dump(OUT['de'],open(FEST,'w'),separators=(',',':'))
OUT['en']=OUT['de']
# разговоры тем 201–750 (rede4.txt): голос — как у хозяина места; записи — в общий список реплик
ST=json.load(open('/tmp/rb/stimmen.json')) if os.path.exists('/tmp/rb/stimmen.json') else [];RE={'de':{},'en':{}}
NAM={l.split('|')[0]:l.rstrip('\n').split('|')[1:] for l in open(R+'tools/stadt/namen101.txt',encoding='utf8') if l.strip()}
dat=lambda o:'s'+o if o[0]=='z' and o[1:].isdigit() else o   # эпохи: z1520.json — путешествие во времени (bau.py), урок темы — sz1520.json
for o,e in EX.items():
    for tl in('de','en'):
        json.dump({'id':dat(o),'tl':tl,'ort':o,'wirt':e[tl],'guide':['female-adult-08','Lea' if tl=='de' else 'Leah'] if not 'female' in e[tl][0] else ['male-adult-17','Karim'],'n':NAM.get(o,['',''])[tl=='en'],'lv':'','d':e['d'][tl]},open(R+f'stadt/t/{tl}/{dat(o)}.json','w'),ensure_ascii=False,separators=(',',':'))
        v='f' if 'female' in e[tl][0] else 'm';ST+=[z for x in e['d'][tl] for z in([tl,'f',x[0]],[tl,v,x[5]])]
if os.path.exists(R+'tools/stadt/rede4.txt'):
    for l in open(R+'tools/stadt/rede4.txt',encoding='utf8'):
        if l[0]=='#' or not l.strip(): continue
        k,r=l[0],l[2:].rstrip('\n').split('|')
        if k=='T': i=int(r[0].split()[0]);r=r[1:]
        for tl,f in(('de',lambda r:[r[0],*r[2:4]]),('en',lambda r:r[1:4])):
            q=OUT[tl][i];m=EX[q][tl][0] if isinstance(q,str) else json.load(open(R+f'stadt/t/{tl}/{q:03d}.json'))['wirt'][0];v='f' if 'female' in m else 'm'
            if k=='T': RE[tl][i]={'v':v,'q':f(r),'a':[]}
            elif k=='A': RE[tl][i]['a'].append(f(r))
            else: RE[tl][i]['r']=f(r)
            ST.append([tl,'f' if k=='A' else v,f(r)[0]])
    for tl in RE:
        assert all(len(x['a'])==3 and 'r' in x for x in RE[tl].values());json.dump(RE[tl],open(R+f'stadt/t/{tl}/rede2.json','w'),ensure_ascii=False,separators=(',',':'))
        print(tl,'разговоров 201–750:',len(RE[tl]))
# истории хозяев (gesch101.txt)
if os.path.exists(R+'tools/stadt/gesch101.txt'):
    GE={'de':{},'en':{}};D_=lambda r:[r[0],*r[2:4]];E_=lambda r:r[1:4]
    for l in open(R+'tools/stadt/gesch101.txt',encoding='utf8'):
        if l[0]=='#' or not l.strip(): continue
        if l[0]=='G': i=int(l[2:]);[GE[tl].update({i:{'s':[],'q':[]}}) for tl in GE];continue
        k,r=l[0],l[2:].rstrip('\n').split('|')
        for tl,f in(('de',D_),('en',E_)):
            q=OUT[tl][i];m=EX[q][tl][0] if isinstance(q,str) else json.load(open(R+f'stadt/t/{tl}/{q:03d}.json'))['wirt'][0];v='f' if 'female' in m else 'm';g=GE[tl][i]
            if k=='S': g['s'].append(f(r));ST.append([tl,v,f(r)[0]])
            elif k=='?': g['q'].append([int(r[0])-1,f(r[1:]),[]]);ST.append([tl,v,f(r[1:])[0]])
            else: g['q'][-1][2].append([int(k=='+'),*f(r)])
    for tl in GE:   # по 25 тем в файле: gs4.json — темы 100–124
        for k in range(4,31): json.dump({i:g for i,g in GE[tl].items() if i//25==k},open(R+f'stadt/t/{tl}/gs{k}.json','w'),ensure_ascii=False,separators=(',',':'))
        print(tl,'историй',len(GE[tl]))
if ST: json.dump(ST,open('/tmp/rb/stimmen.json','w'),ensure_ascii=False)
ORTV={x[0]:x[1] for x in IX['de']}
for tl in('de','en'):
    OUT[tl+'_o']={i:(q if isinstance(q,str) else ORTV[q]) for i,q in OUT[tl].items()}
OUT['neu']={}   # район карты → новые места: [место, имя de, en, uk, ru]
for o,t in {o:[i for i,q in EXT.items() if q==o] for o in EX}.items():
    if t and o in NAM and EX[o]['d']['de']: OUT['neu'].setdefault(collections.Counter(INFO[i][2] for i in t).most_common(1)[0][0],[]).append([o,*NAM[o]])
for tl in('de','en'): OUT[tl]={i:dat(q) if isinstance(q,str) else q for i,q in OUT[tl].items()}
json.dump(OUT,open(R+'stadt/t/stunde.json','w'),separators=(',',':'))
n=[len(EN[i]) for i in EN if i>100];print('английских слов в темах 101–750:',sum(n),'на тему',min(n),'–',max(n))
print([ (INFO[i][1],[e[0] for e in EN[i][:12]]) for i in (101,212,345,500)])

# проверка: эпохи не затёрты
for tl in('de','en'):
    for f in glob.glob(R+f'stadt/t/{tl}/z[12]*.json'): z=json.load(open(f));assert z.get('da') and len(z['t'])==3 and len(z['r'])==4 and len(z['d'])>=12,('эпоха испорчена',f)

# немецкие слова тем без предложения (или с негодным): stadt/t/de/satz<тема//25>.json {тема:{слово:[предложение,место,длина,uk,ru]}} — накладывает stunde.js
SPR={}
for f in glob.glob(R+'words/data/sprint/de_*.json'):
    for r in json.load(open(f))['w']:
        if r[4] and r[5] and r[6]: SPR.setdefault(r[0].lower(),r)
def formd(w,s_):
    k=re.sub(r'^(der|die|das|sich) ','',w.lower()).split(' (')[0];low=s_.lower();m=re.search(r'\b'+re.escape(k)+r'\w{0,3}\b',low) or (len(k)>5 and re.search(r'\b'+re.escape(k[:-2])+r'\w{0,4}\b',low))
    return (m.start(),m.end()-m.start()) if m else None
OS={};nz_=0
for i in range(101,751):
    for w in json.load(open(R+f'welt/t/{i:03d}.json'))['w']:
        q=SD.get((i,w[0]))
        if not q and not(w[3] and w[3]!=w[0] and w[4]>=0):
            r=SPR.get(w[0].lower());f=r and formd(w[0],r[4]);q=[r[4],*f,r[5],r[6]] if f else None
        if q: OS.setdefault(i,{})[w[0]]=q;nz_+=1
for k in range(4,31): json.dump({i:v for i,v in OS.items() if i//25==k},open(R+f'stadt/t/de/satz{k}.json','w'),ensure_ascii=False,separators=(',',':'))
print('немецких предложений к словам тем:',nz_)
