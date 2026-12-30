#!/usr/bin/env python3
"""«Мечты»: luxus.txt + luxus_dinge.txt → stadt/t/luxus.json (список) и stadt/t/<de|en>/lx_<ключ>.json (место). Реплики — /tmp/rb/stimmen_lux.json."""
import json,os,re
R=os.path.dirname(os.path.abspath(__file__))+'/../../';P=[];c=None
def f(l,n,z):
    r=l[2:].split('|')
    if len(r)!=n: raise SystemExit(f'luxus {z}: {len(r)} полей вместо {n}: {l[:90]}')
    return r
de=lambda r:[r[0],r[2],r[3]]
en=lambda r:[r[1],r[2],r[3]]
for z,l in enumerate(open(R+'tools/stadt/luxus.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if not l.strip() or l[0]=='#': continue
    k=l[0]
    if k=='@': r=f(l,11,z);c={'r':r,'W':[],'S':[],'H':[],'q':[],'T':[],'D':[]};P.append(c)
    elif k=='B': pass
    elif k in 'IE': c[k]=f(l,4,z)
    elif k=='K': c['K']=f(l,2,z)
    elif k=='W': c['W'].append(f(l,8,z))
    elif k=='S': c['S'].append(f(l,10,z))
    elif k=='H': c['H'].append(f(l,4,z))
    elif k=='?': r=f(l,5,z);c['q'].append([int(r[0])-1,r[1:],[]])
    elif k in '+-': c['q'][-1][2].append([k=='+',f(l,4,z)])
    elif k=='T': c['T'].append([f(l,4,z),[]])
    elif k=='A': c['T'][-1][1].append([f(l,4,z),None])
    elif k=='R': c['T'][-1][1][-1][1]=f(l,4,z)
    else: raise SystemExit(f'luxus {z}: {l[:60]}')
D={x['r'][0]:x for x in P};o=None
for z,l in enumerate(open(R+'tools/stadt/luxus_dinge.txt',encoding='utf8'),1):
    l=l.rstrip('\n')
    if l[:1]=='@': o=D[l[2:].strip()]
    elif l[:1]=='D': o['D'].append(f(l,10,z))
ST=[]
def wort(w,uk,ru,s,suk,sru,lv):   # формат слова темы: [слово,uk,ru,предложение,место,длина,uk,ru,часть речи,уровень,картинка]
    T=[(m.start(),m.group(1)) for m in re.finditer(r'\*([^*]+)\*',s)]
    if not T: raise SystemExit('без звёздочек: '+s)
    rein=s.replace('*','');i=max(range(len(T)),key=lambda i:len(T[i][1]));a=T[i][0]-2*i;n=len(T[i][1]);assert rein[a:a+n]==T[i][1],(s,rein[a:a+n])
    art='n' if re.match(r'(der|die|das|an?|the|some) ',w) else 'v' if re.match(r'to ',w) or (re.search(r'(en|ern|eln|n)$',w) and w[0].islower() and ' ' not in w) else 'p' if ' ' in w else 'a'
    return [w,uk,ru,rein,a,n,suk,sru,art,lv,'']
liste=[]
for x in P:
    k,rub,preis,lv,modell,nde,nen,*nam=x['r'];v='f' if 'female' in modell else 'm'
    assert len(x['W'])==12 and len(x['S'])==8 and len(x['H'])==3 and len(x['q'])==2 and len(x['T'])==2 and 7<=len(x['D'])<=11 and all(len(t[1])==3 and all(a[1] for a in t[1]) for t in x['T']),k
    liste.append([k,rub,int(preis),lv,nam,x['K']])
    for tl,g,i in(('de',de,0),('en',en,1)):
        W=[wort(r[i],r[2],r[3],r[4+i],r[6],r[7],lv) for r in x['W']];S=[[r[2*i],*wort(r[1+2*i],r[4],r[5],r[6+i],r[8],r[9],lv)] for r in x['S']]
        z={'id':'lx_'+k,'tl':tl,'ort':k,'wirt':[modell,(nde,nen)[i]],'guide':['female-adult-08','Mia'],'n':nam[i],'lv':lv,'d':[[r[i],r[2],r[3],float(r[4]),float(r[5]),r[6+i],r[8],r[9]] for r in x['D']],
           'I':g(x['I']),'E':g(x['E']),'W':W,'S':S,'g':{'s':[g(h) for h in x['H']],'q':[[n,g(q),[[1 if ok else 0,*g(a)] for ok,a in A]] for n,q,A in x['q']]},'T':[[g(t),[[g(a),g(b)] for a,b in A]] for t,A in x['T']]}
        json.dump(z,open(R+f'stadt/t/{tl}/lx_{k}.json','w'),ensure_ascii=False,separators=(',',':'))
        ST+=[[tl,'f',z['I'][0]],[tl,v,z['E'][0]]]+[[tl,'f',w[0]] for w in W]+[[tl,v,w[3]] for w in W]+[[tl,'f',s[1]] for s in S]+[[tl,v,s[4]] for s in S]+[[tl,'f',d[0]] for d in z['d']]+[[tl,v,d[5]] for d in z['d']]+[[tl,v,h[0]] for h in z['g']['s']]
        for n,q,A in z['g']['q']: ST+=[[tl,'f',q[0]]]+[[tl,'f',a[1]] for a in A if a[0]]
        for t,A in z['T']: ST+=[[tl,v,t[0]]]+[y for a,b in A for y in([tl,'f',a[0]],[tl,v,b[0]])]
json.dump(liste,open(R+'stadt/t/luxus.json','w'),ensure_ascii=False,separators=(',',':'))
os.makedirs('/tmp/rb',exist_ok=True);json.dump(ST,open('/tmp/rb/stimmen_lux.json','w'),ensure_ascii=False)
print('мест',len(P),'вещей',sum(len(x['D']) for x in P),'слов',sum(len(x['W'])+len(x['S']) for x in P),'реплик',len(ST),len({(a,c) for a,b,c in ST}))
