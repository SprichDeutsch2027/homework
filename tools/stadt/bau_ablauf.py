#!/usr/bin/env python3
# Процессы «Симулятора жизни»: tools/stadt/ablauf/{de,en}_*.txt → stadt/t/{de,en}/ablauf.json. --pruef ФАЙЛ — только проверка. Формат: tools/stadt/ablauf/FORMAT.md
import sys,re,json,glob,os
W=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(W))
BER='amt geld wohnen einkauf essen verkehr gesundheit arbeit familie haushalt freizeit technik notfall leute'.split()
MV='ja nein idle zeig schulter lach1 lach2 lach3 denk staub umseh wart kratz notiz telefon tel wink klatsch traurig nervoes wut aufg geben'.split()+['']
GF='lachen schmunzeln freude wut aerger trauer angst staunen ekel gruebeln stolz muehe gaehnen'.split()+['']
TO='karte piep fehler geld drucker tuer schloss klingel telefon wasser papier motor glas knopf schritte fertig'.split()
def norm(s):
    s=s.lower().replace('ß','ss').replace("'",'').replace('’','').replace('ä','a').replace('ö','o').replace('ü','u').replace('é','e')
    return s.replace('ae','a').replace('oe','o').replace('ue','u')
def tok(s):return re.findall(r'[a-z0-9*]+',norm(s))
def eins(p,T):
    def w(q):
        if q=='*':return True
        a,b=q.startswith('*'),q.endswith('*');k=q.strip('*')
        return any((k in t) if a and b else t.endswith(k) if a else t.startswith(k) if b else t==k for t in T)
    return all(w(q) for q in tok(p))
def trifft(G,s):T=tok(s);return all(any(eins(p,T) for p in g) for g in G)
def gruppen(s):return [[p.strip() for p in g.split(',') if p.strip()] for g in s.split('+') if g.strip()]
def lies(f,tl,ORT,F):
    A=[];m=None;s=None;ziel=None;ort=None
    er=lambda i,t:F.append(f'✗ {os.path.basename(f)}:{i} {t}')
    def drei(i,L):
        L=[x.strip() for x in L]
        if len(L)!=3 or not all(L):er(i,'нужно 3 поля tl|uk|ru: '+'|'.join(L)[:90]);L=(L+['','',''])[:3]
        if re.search(r'[а-яіїєґ]',L[0],re.I):er(i,'кириллица в первом поле')
        if not re.search(r'[а-яіїєґ]',L[1]+L[2],re.I) and re.search('[a-z]{4}',L[0],re.I) and len(L[0].split())>3:er(i,'перевод не кириллицей')
        if re.search('[ыэъё]',L[1],re.I):er(i,'русские буквы в uk: '+L[1][:50])
        if re.search('[іїєґ]',L[2],re.I):er(i,'украинские буквы в ru: '+L[2][:50])
        if re.search(r'\d',L[0]):er(i,'цифры в реплике, пиши словами: '+L[0][:60])
        if re.search(r'[()\[\]]',''.join(L)):er(i,'скобки')
        return L
    def zu():
        if s:
            n=s['nr']
            if not s['m']:er(n,'нет ~')
            if not 2<=len(s['l'])<=4:er(n,f"вариантов = {len(s['l'])}, нужно 2–3")
            if not s['f']:er(n,'нет > на верный ответ')
            if not s['n']:er(n,'нет %')
            for l in s['l']:
                if s['m'] and not trifft(s['m'],l[0]):er(n,'эталон не узнаётся группами ~: '+l[0])
            for x in s['x']:
                if not trifft(x['m'],x['l'][0]):er(n,'x не узнаётся своими группами: '+x['l'][0])
                if s['m'] and trifft(s['m'],x['l'][0]):er(n,'x узнаётся как верный: '+x['l'][0])
                if not x['f']:er(n,'у x нет >')
    for i,z in enumerate(open(f,encoding='utf-8'),1):
        z=z.rstrip('\n').strip()
        if not z or z[0]=='#':continue
        k,r=z[0],z[1:].strip();L=r.split('|')
        if k in'MGORS':zu();s=None
        if k=='M':
            if len(L)!=8:er(i,f'M: полей {len(L)}, нужно 8');continue
            L=[x.strip() for x in L];m=dict(id=L[0],lv=L[1],b=L[2],o=L[3],t=L[4:7],k=[x.strip() for x in L[7].split(',') if x.strip()],P={},S=[]);A.append(m);ort=L[3]
            if L[2] not in BER:er(i,'область '+L[2])
            if L[3] not in ORT:er(i,'нет места '+L[3])
            if L[1] not in('A1','A2','B1','B2','C1'):er(i,'уровень '+L[1])
        elif not m:er(i,'строка до M')
        elif k=='P':
            h=r.split(None,1);q=h[1].split('|') if len(h)>1 else L[1:]
            if '|' in r and re.match(r'^[A-Z]\|',r):q=r.split('|')[1:];h=[r[0]]
            if len(q)!=2:er(i,'P: P A|модель|имя');continue
            m['P'][h[0].strip()[0]]=[q[0].strip(),q[1].strip()]
            if not os.path.exists(f'{R}/stadt/m/{q[0].strip()}.glb') and MOD and q[0].strip() not in MOD:er(i,'нет модели '+q[0])
        elif k=='G':m['S'].append(['g',drei(i,L)])
        elif k=='O':
            ort=r.strip();m['S'].append(['o',ort])
            if ort not in ORT:er(i,'нет места '+ort)
        elif k=='R':
            if len(L)!=5:er(i,'R кто|чувство|tl|uk|ru');continue
            w,g=L[0].strip(),L[1].strip()
            if w not in m['P']:er(i,'нет человека '+w)
            if g not in GF:er(i,'чувство '+g)
            m['S'].append(['r',w,g,drei(i,L[2:])])
        elif k=='S':
            if len(L)!=2:er(i,'S uk|ru')
            s=dict(nr=i,z=[x.strip() for x in L[:2]],m=None,l=[],f=None,n=None,x=[]);ziel=s;m['S'].append(['s',s])
        elif not s:er(i,f'«{k}» вне шага S')
        elif k=='~':s['m']=gruppen(r)
        elif k=='=':s['l'].append(drei(i,L))
        elif k=='i':
            s['i']=r
            if r not in ORT.get(ort,[]):er(i,f'нет вещи «{r}» в {ort}: '+', '.join(ORT.get(ort,[])))
        elif k=='t':
            s['t']=r
            if r not in TO:er(i,'звук '+r)
        elif k=='%':
            s['n']=[x.strip() for x in L]
            if len(L)!=2:er(i,'% uk|ru')
        elif k=='x':
            if len(L)!=4:er(i,'x группы|tl|uk|ru');continue
            ziel=dict(m=gruppen(L[0]),l=drei(i,L[1:]),f=None);s['x'].append(ziel)
        elif k=='>':
            if len(L)!=6:er(i,'> кто|чувство|движение|tl|uk|ru');continue
            w,g,v=[x.strip() for x in L[:3]]
            if w!='-' and w not in m['P']:er(i,'нет человека '+w)
            if g not in GF:er(i,'чувство '+g)
            if v not in MV:er(i,'движение '+v)
            if ziel['f']:er(i,'второй > подряд')
            ziel['f']=[w,g,v,drei(i,L[3:])]
        else:er(i,'неизвестная строка '+z[:40])
    zu();ges={}
    for m in A:
        n=[x[1] for x in m['S'] if x[0]=='s']
        if not 6<=len(n)<=10:er(n[0]['nr'] if n else 0,f"{m['id']}: шагов {len(n)}, нужно 7–9")
        for q in n:
            for l in q['l']:
                k=norm(l[0])
                if k in ges and ges[k]!=m['id']:er(q['nr'],f"фраза повторяется ({ges[k]}): {l[0]}")
                ges[k]=m['id']
            q.pop('nr')
    return A
MOD=set(re.findall(r'\|((?:fe)?male-[a-z0-9-]+|business-[a-z0-9-]+)\|',''.join(open(x,encoding='utf-8').read() for x in glob.glob(W+'/*.txt'))))
def orte(tl):
    O={}
    for f in sorted(glob.glob(f'{R}/stadt/t/{tl}/*.json')):
        d=json.load(open(f))
        if isinstance(d,dict) and isinstance(d.get('d'),list) and d['d'] and isinstance(d['d'][0],list):O.setdefault(d.get('ort') or os.path.basename(f)[:-5],[x[0] for x in d['d']])
    return O
if __name__=='__main__':
    if '--pruef' in sys.argv:
        f=sys.argv[-1];F=[];A=lies(f,os.path.basename(f)[:2],orte(os.path.basename(f)[:2]),F);print('\n'.join(F[:80]));print(f"процессов {len(A)}, шагов {sum(1 for m in A for x in m['S'] if x[0]=='s')}, замечаний {len(F)}");sys.exit()
    for tl in('de','en'):
        F=[];A=[];O=orte(tl)
        for f in sorted(glob.glob(f'{W}/ablauf/{tl}_*.txt')):A+=lies(f,tl,O,F)
        ids=[m['id'] for m in A];d={i for i in ids if ids.count(i)>1}
        if d:print('✗ повтор id',d)
        print(tl,len(A),'процессов',sum(1 for m in A for x in m['S'] if x[0]=='s'),'шагов; замечаний',len(F));print('\n'.join(F[:30]))
        B={}
        if os.path.exists(W+'/ablauf/pov_zu.txt'):
            for z in open(W+'/ablauf/pov_zu.txt',encoding='utf-8'):
                q=[x.strip() for x in z.split('|')]
                if len(q)==4 and q[0]==tl:B[q[1],int(q[2])]=q[3]
        for m in A:
            for k,x in enumerate([x[1] for x in m['S'] if x[0]=='s'],1):
                b=B.pop((m['id'],k),None)
                if b and os.path.exists(f'{R}/stadt/h/{b}.webp'):x['b']=b
        if B:print('! кадр к шагу, которого нет:',list(B)[:5])
        json.dump(dict(A=A),open(f'{R}/stadt/t/{tl}/ablauf.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
