#!/usr/bin/env python3
"""Слова и примеры тем 101–750, у которых ещё нет записи новым голосом: stimmen_themen.py <worktree очереди> [другие worktree с очередями]. По порядку тем; озвученное и стоящее в очередях пропускает."""
import json,sys,os,glob,re
W=sys.argv[1].rstrip('/');N=125;R=os.path.dirname(os.path.abspath(__file__))+'/../../';sys.path.insert(0,W+'/tools/voice')
import lex
P=W+'/tools/voice/fix_parts/';ro=re.compile(r'^(an?|the) ',re.I);G={'de':[],'en':[]}
for tl,f in(('de','welt/t/{:03d}.json'),('en','stadt/t/en/w{}.json')):
    da={k.split('/')[-1].split('.')[0] for k in json.load(open(R+f'words/audio/{tl}/v5.json'))}
    for w in sys.argv[2:]:
        for p in glob.glob(f'{w}/tools/voice/fix_parts/part_{tl}_*.json'): da|={x[0].split('_')[-1] for x in json.load(open(p))}
    for i in range(101,751):
        for w in json.load(open(R+f.format(i)))['w']:
            for t in dict.fromkeys((w[3],w[0])):
                h=lex.cyrb53(lex.vkey(t));b=lex.cyrb53(lex.vkey(ro.sub('',t)))
                if h in da or tl=='en' and b in da or len(t)>150: continue
                da.add(h);G[tl].append([f'{tl}_ex_{h}',t,'f' if (i+len(t))%2 else 'm',w[9],f'{tl}/ex/{h}.mp3',48])
for p in glob.glob(P+'part_*.json'): os.remove(p)
f='# Темы 101–750: слова и примеры без записи\n'
for tl,L in G.items():
    T=[L[i:i+N] for i in range(0,len(L),N)];f+=f'{tl} {len(T)} jall\n';print(tl,'новых',len(L),'частей',len(T))
    for i,q in enumerate(T): json.dump(q,open(P+f'part_{tl}_{i:03d}.json','w'),ensure_ascii=False)
open(W+'/tools/voice/fix_run.txt','w').write(f)
