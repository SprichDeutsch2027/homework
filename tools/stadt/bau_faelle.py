#!/usr/bin/env python3
"""«Дело недели» и «Жители помнят»: faelle.txt → stadt/t/<de|en>/fall.json; реплики для записи — /tmp/rb/stimmen_fall.json."""
import json,os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../../');Z={t:{'F':[],'K':{},'G':{}} for t in('de','en')};ST=[]
def z(r,n=4): r=[x.strip() for x in r.split('|')];assert len(r)==n,r;return r
for l in open('tools/stadt/faelle.txt',encoding='utf8'):
    l=l.rstrip('\n')
    if not l or l[0]=='#': continue
    k,r=l[0],l[2:]
    for i,t in enumerate(('de','en')):
        A=Z[t];f=A['F'][-1] if A['F'] else None;g=lambda x:[x[i],x[2],x[3]];ruf=lambda s,v:ST.append([t,v,s])
        if k=='F': A['F'].append({'o':r.split('|')[1],'I':[],'q':[],'c':[],'v':[],'g':[]})
        elif k=='T': f['t']=g(z(r))
        elif k=='I': f['I'].append(g(z(r)));ruf(z(r)[i],'f')
        elif k=='Q': f['Q']=g(z(r));ruf(z(r)[i],'f')
        elif k in'+-': f['q'].append([int(k=='+')]+g(z(r)));k=='+' and ruf(z(r)[i],'m')
        elif k=='H': x=z(r,6);f['c'].append({'d':x[i],'h':[x[2+i],x[4],x[5]]});ruf(x[2+i],'f')
        elif k=='C': f['c'][-1]['c']=g(z(r));ruf(z(r)[i],'f')
        elif k=='V': x=z(r,6);f['v'].append({'m':x[0],'o':x[1],'n':x[2+i],'r':[x[4],x[5]],'a':[],'x':[]})
        elif k=='B': f['v'][-1]['b']=g(z(r));ruf(z(r)[i],'m')
        elif k=='A': f['v'][-1]['a'].append(g(z(r)));ruf(z(r)[i],'f' if 'female' in f['v'][-1]['m'] else 'm')
        elif k=='N': f['v'][-1]['y']=g(z(r));ruf(z(r)[i],'m')
        elif k=='X': f['v'][-1]['x'].append(z(r,2)[i])
        elif k=='U':
            if r!='-': f['v'][-1]['u']=g(z(r));ruf(z(r)[i],'f')
        elif k=='L': f['l']=[int(x)-1 for x in r.split('|')]
        elif k=='Z': f['z']=g(z(r));ruf(z(r)[i],'m')
        elif k=='G' and r[1:2]!='|': f['g'].append(g(z(r)));ruf(z(r)[i],'f' if 'female' in f['v'][f['l'][0]]['m'] else 'm')
        elif k=='E': f['e']=g(z(r));ruf(z(r)[i],'f')
        elif k=='K': a,b=r.split('|',1);A['K'][a]=g(z(b));ruf(z(b)[i],'f')
        elif k=='G':
            a,b=r.split('|',1);A['G'].setdefault(a,[]).append(g(z(b)))
            for v in ('fm' if a not in 'JN' else 'm'): ruf(z(b)[i],v)
for t in Z:
    D={}
    for f in Z[t]['F']:
        d=[x[0] for x in json.load(open(f'stadt/t/{t}/{f["o"]}.json'))['d']];assert len(f['I'])==3 and len(f['c'])==3 and len(f['v'])==3 and len(f['g'])==2,f['t']
        for c in f['c']: assert c['d'] in d,(c['d'],d)
        for n,v in enumerate(f['v']): assert len(v['a'])==2 and len(v['x'])==2 and ('u' in v)==(n!=f['l'][0]),v['n']
    json.dump(Z[t],open(f'stadt/t/{t}/fall.json','w'),ensure_ascii=False,separators=(',',':'));print(t,len(Z[t]['F']),os.path.getsize(f'stadt/t/{t}/fall.json')//1024,'К')
json.dump(ST,open('/tmp/rb/stimmen_fall.json','w'),ensure_ascii=False);print(len(ST))
