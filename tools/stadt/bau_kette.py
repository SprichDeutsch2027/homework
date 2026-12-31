#!/usr/bin/env python3
# kette_{de,en}.txt → stadt/t/{de,en}/kette.json {K:[{id,t:[uk,ru],S:[{m:[…],c:[[места],[…]],V:[…как в vorfall.json, x,z, r2, A.zt],G:[…как в unter.json]}],z:[заголовок,[абзацы]]}]}. Каждая фраза ученика должна узнаваться своей реакцией.
import json,os,re,sys
W=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(os.path.dirname(W));sys.path.insert(0,W)
from bau_ablauf import trifft,GF,eins,tok
MV='ja nein idle zeig zeigr umseh hock hust notiz handy telefon foto wink klatsch traurig nervoes wut aufg bitte denk kratz staub schulter schuettel streck kopfh lach1 lach2 lach3 jubel tanz1 tanz2 talk2 trink'.split()
F=[];er=lambda i,s:F.append(f'✗ {i}: {s}')
gr=lambda s:[[x.strip() for x in g.split(',') if x.strip()] for g in s.split(' + ')]
def punkte(m,s):T=tok(s);return 0 if not trifft(m,s) else sum(min(3,sum(eins(p,T) for p in g)) for g in m)
def drei(i,L,zahl=0):
    L=[x.strip() for x in L]
    if len(L)!=3 or not all(L):er(i,'нужно tl|uk|ru: '+'|'.join(L)[:70]);return(L+['','',''])[:3]
    if re.search('[а-яіїєґ]',L[0],re.I):er(i,'кириллица')
    if re.search('[ыэъё]',L[1],re.I):er(i,'uk: '+L[1][:60])
    if re.search('[іїєґ]',L[2],re.I):er(i,'ru: '+L[2][:60])
    if not zahl and re.search(r'\d',''.join(L)):er(i,'цифры')
    return L
def lies(tl):
    Z=[];k=s=v=a=g=e=None
    for i,z in enumerate(open(f'{W}/kette_{tl}.txt',encoding='utf8'),1):
        i=f'{tl}:{i}';z=z.strip()
        if not z or z[0]=='#':continue
        c,r=z[0],z[1:].strip();L=r.split('|')
        if c=='K':k=dict(id=L[0],t=L[1:3],S=[],z=[None,[]]);Z.append(k);v=g=None
        elif c=='S':s=dict(m=None,c=None,V=[],G=[]);k['S'].append(s);v=g=None
        elif c=='M':s['m']=drei(i,L)
        elif c=='C':s['c']=[L[0].split(','),drei(i,L[1:])]
        elif c=='Z':k['z'][0]=drei(i,L)
        elif c=='z':k['z'][1].append(drei(i,L))
        elif c=='V':
            g=None;x,q=map(float,L[3].split(','));v=dict(id=L[0],p=L[1],n=L[2],a='steht',k=L[4],d='',x=x,z=q,A=[]);s['V'].append(v)
            if L[4] not in MV or not os.path.exists(f'{R}/stadt/p/{L[1]}.glb'):er(i,'V '+z)
        elif c=='U':v=None;g=dict(id=f"k_{k['id']}{len(k['S'])}",s=L[0],z=[],E=[],o=[]);s['G'].append(g);e=None
        elif g and (c in'ab' or c=='0'):
            ziel=g['o'] if c=='0' else e['r'] if e else g['z']
            if c=='0':c,r=r[0],r[1:].strip();L=r.split('|');e=None
            if len(L)!=5 or L[0].strip() not in GF or L[1].strip() not in MV:er(i,'реплика '+z[:50]);continue
            ziel.append([c,L[0].strip(),L[1].strip(),drei(i,L[2:])])
        elif g and c=='?':e=dict(m=[x.strip() for x in r.split(',') if x.strip()],l=None,r=[],e=None);g['E'].append(e)
        elif g and c=='=':e['l']=drei(i,L)
        elif g and c=='!':e['e']=drei(i,L)
        elif v and c=='G':v['g']=drei(i,L)
        elif v and c in'Rr>':
            if len(L)!=5 or L[0].strip() not in GF or L[1].strip() not in MV:er(i,'реплика '+z[:60]);continue
            x=[L[0].strip(),L[1].strip(),drei(i,L[2:])]
            if c=='R':v['r']=x
            elif c=='r':v['r2']=x
            else:a['s'][-1]['f']=x
        elif v and c=='A':a=dict(z=L[:2],m=int(L[2]),s=[]);v['A'].append(a)
        elif v and c=='~':a['s'].append(dict(m=gr(r),l=[]))
        elif v and c=='=':a['s'][-1]['l'].append(drei(i,L))
        elif v and c=='*':a['zt']=drei(i,L,1)
        else:er(i,'не понимаю: '+z[:50])
    for k in Z:
        for s in k['S']:
            if not s['m']:er(k['id'],'нет сообщения')
            for v in s['V']:
                if not 2<=len(v['A'])<=4:er(v['id'],'реакций '+str(len(v['A'])))
                for j,a in enumerate(v['A']):
                    if len(a['s'])!=2 or 'zt' not in a:er(v['id'],a['z'][0]+': обмены или газета')
                    for h,x in enumerate(a['s']):
                        for l in x['l']:
                            if not trifft(x['m'],l[0]):er(tl+' '+v['id'],'не узнаётся: '+l[0])
                            elif not h:
                                P=[punkte(b['s'][0]['m'],l[0]) for b in v['A']]
                                if P.index(max(P))!=j or P.count(max(P))>1:er(tl+' '+v['id'],f'«{l[0]}» {P}, нужно {j}')
            for g in s['G']:
                for j,x in enumerate(g['E']):
                    P=[sum(trifft([[p]],x['l'][0]) for p in y['m']) for y in g['E']]
                    if P[j]<1 or P.count(max(P))>1 or P[j]!=max(P):er(g['id'],f"{tl} «{x['l'][0]}» {P}")
    return Z
for tl in('de','en'):
    Z=lies(tl);json.dump(dict(K=Z),open(f'{R}/stadt/t/{tl}/kette.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));print(tl,[(k['id'],len(k['S']),sum(len(s['V']) for s in k['S'])) for k in Z])
print('\n'.join(F));print('замечаний',len(F))
