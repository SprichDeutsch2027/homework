#!/usr/bin/env python3
"""Реплики города без записи → части очереди voice-fix. stimmen.py <worktree ветки озвучки> [в части]: ставит их сразу после части 0, прежние части сдвигает, обновляет fix_run.txt."""
import json,sys,os,glob,re
W=sys.argv[1].rstrip('/');N=int(sys.argv[2]) if len(sys.argv)>2 else 125;R=os.path.dirname(os.path.abspath(__file__))+'/../../';sys.path.insert(0,W+'/tools/voice')
import lex
P=W+'/tools/voice/fix_parts/';alt=[p for p in sorted(glob.glob(P+'part_de_*.json'))];Q=[json.load(open(p)) for p in alt];K=W+'/tools/voice/stadt_keys.json';alt_k=set(json.load(open(K))) if os.path.exists(K) else set();Q=[[x[:6] for x in q if x[0] not in alt_k] for q in Q];Q=[q for q in Q if q]
da={'de':set(),'en':set()}
for tl in da:
    v=json.load(open(R+f'words/audio/{tl}/v5.json'));da[tl]={k.split('/')[-1] for k in (v if isinstance(v,(list,dict)) else [])}
    for p in glob.glob(P+f'part_{tl}_*.json'):
        for x in json.load(open(p)):
            if x[0] not in alt_k: da[tl].add(x[0].split('_')[-1])
ro=re.compile(r'^(an?|the) ',re.I);AK=[]
G={tl:[] for tl in da};seen=set()
for tl,s_,t in json.load(open('/tmp/rb/stimmen.json')):
    h=lex.cyrb53(lex.vkey(t));b=lex.cyrb53(lex.vkey(ro.sub('',t)))
    if h in da[tl] or tl=='en' and b in da[tl] or (tl,h) in seen: continue
    seen.add((tl,h));G[tl].append([f'{tl}_ex_{h}',t,s_,'B1',f'{tl}/ex/{h}.mp3',48])
r=W+'/tools/voice/fix_run.txt';f=open(r).read()
for tl,neu in G.items():
    old=sorted(glob.glob(P+f'part_{tl}_*.json'));Q=[json.load(open(p)) for p in old];Q=[[x for x in q if x[0] not in alt_k] for q in Q];Q=[q for q in Q if q]
    T=[neu[i:i+N] for i in range(0,len(neu),N)];A=Q[:1]+T+Q[1:]
    for p in old: os.remove(p)
    for i,q in enumerate(A): json.dump(q,open(P+f'part_{tl}_{i:03d}.json','w'),ensure_ascii=False)
    AK+=[x[0] for x in neu];f=re.sub(rf'^{tl} \d+ jall',f'{tl} {len(A)} jall',f,flags=re.M);print(tl,'новых реплик',len(neu),'частей',len(T),'всего частей',len(A))
json.dump(AK,open(K,'w'));open(r,'w').write(f)
