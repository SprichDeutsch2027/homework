#!/usr/bin/env python3
# tools/stadt/dingtun.txt → stadt/t/dingtun.json; печатает вещи мест, которые попали в запасной вид
import json,re,glob,os,sys
W=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(W));K=[];F=[]
KY=re.compile('[а-яіїєґё]',re.I)
for i,z in enumerate(open(W+'/dingtun.txt',encoding='utf-8'),1):
    z=z.strip()
    if not z or z[0]=='#':continue
    L=[x.strip() for x in z[1:].split('|')]
    if z[0]=='K':a,b,c=[x.strip() for x in re.split(r'(?:^|\s)\|(?:\s|$)',z[1:].strip()+' ',maxsplit=2)];K.append(dict(id=a,de=[x for x in b.split('|') if x],en=[x for x in c.split('|') if x],a=[]))
    elif z[0]=='=':
        if len(L)!=9:F.append(f'{i}: полей {len(L)}');continue
        n,mv,la,d,e,u,r,rd,re_=L;q=[x.strip() for x in rd.split('~')]
        if len(q)!=3:F.append(f'{i}: ответ de');continue
        if mv not in('auf','wackel','nah','licht','aus','dreh','heb','tipp','still','tief'):F.append(f'{i}: движение {mv}')
        if KY.search(d+e+q[0]+re_):F.append(f'{i}: кириллица')
        if re.search('[ыэъё]',u+q[1],re.I) or re.search('[іїєґ]',r+q[2],re.I):F.append(f'{i}: буквы uk/ru')
        if re.search(r'\d',d+e+q[0]+re_):F.append(f'{i}: цифры')
        K[-1]['a'].append([n,mv,la,d,e,u,r,q[0],re_,q[1],q[2]])
json.dump(K,open(R+'/stadt/t/dingtun.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
def art(w,tl):
    w=re.sub(r'^(der|die|das|ein|eine) |^(a|an|the|some|two|three) ','',w.strip(),flags=re.I).lower();b=(0,'sonst')
    for k in K:
        for s in k[tl]:
            if any(v==s.lstrip('=') or v.endswith(' '+s) or (tl=='de' and len(s)>3 and s[0]!='=' and v.endswith(s)) for v in((w,) if tl=='de' or not w.endswith('s') else (w,w[:-1]))):
                if len(s)>b[0]:b=(len(s),k['id'])
    return b[1]
print('\n'.join(F),len(K),'видов',sum(len(k['a']) for k in K),'действий')
for tl in('de','en'):
    A={}
    for f in glob.glob(f'{R}/stadt/t/{tl}/*.json'):
        try:d=json.load(open(f))
        except Exception:continue
        if isinstance(d,dict) and isinstance(d.get('d'),list):
            for x in d['d']:
                if isinstance(x,list) and isinstance(x[0],str):A[x[0]]=A.get(x[0],0)+1
    r=[w for w in A if art(w,tl)=='sonst'];print(tl,'вещей',len(A),'без вида',len(r))
    if '-v' in sys.argv:print(', '.join(sorted(r,key=lambda w:-A[w])))
