#!/usr/bin/env python3
"""Только новые реплики города — отдельной очередью: stimmen_neu.py <worktree новой ветки> [другие worktree, где реплики уже стоят в очереди…]. Пишет fix_parts заново и fix_run.txt; уже озвученные (v5.json) и стоящие в других очередях пропускает."""
import json,sys,os,glob,re
W=sys.argv[1].rstrip('/');N=125;R=os.path.dirname(os.path.abspath(__file__))+'/../../';sys.path.insert(0,W+'/tools/voice')
import lex
P=W+'/tools/voice/fix_parts/';ro=re.compile(r'^(an?|the) ',re.I);G={'de':[],'en':[]};da={}
for tl in G:
    da[tl]={k.split('/')[-1].split('.')[0] for k in json.load(open(R+f'words/audio/{tl}/v5.json'))}
    for w in sys.argv[2:]:
        for p in glob.glob(f'{w}/tools/voice/fix_parts/part_{tl}_*.json'): da[tl]|={x[0].split('_')[-1] for x in json.load(open(p))}
for tl,s,t in json.load(open('/tmp/rb/stimmen.json')):
    h=lex.cyrb53(lex.vkey(t));b=lex.cyrb53(lex.vkey(ro.sub('',t)))
    if h in da[tl] or tl=='en' and b in da[tl]: continue
    da[tl].add(h);G[tl].append([f'{tl}_ex_{h}',t,s,'B1',f'{tl}/ex/{h}.mp3',48])
for p in glob.glob(P+'part_*.json'): os.remove(p)
f='# Реплики города, новая партия\n'
# сначала — своя жизнь героя и путешествия во времени
VOR=set()
def sammle(x):
    if isinstance(x,str): VOR.add(x)
    elif isinstance(x,dict): [sammle(v) for v in x.values()]
    elif isinstance(x,list): [sammle(v) for v in x]
for f_ in glob.glob(R+'stadt/t/*/leben.json')+glob.glob(R+'stadt/t/*/z[12]*.json'): sammle(json.load(open(f_)))
# важное — первым: дежурные фразы (слышны каждый день), занятия, потом жизнь героя и эпохи, истории тем, разговоры, остальное
def menge(*M):
    global VOR;VOR=set();[sammle(json.load(open(f))) for m in M for f in glob.glob(R+m)];return VOR
I_=json.load(open(R+'stadt/t/index.json'));VOR=set();sammle([I_['fl'],I_['weg']]);RANG=[VOR];RANG+=[menge('stadt/t/*/lx_*.json'),menge('stadt/t/*/extra*.json'),menge('stadt/t/*/leben.json','stadt/t/*/z[12]*.json'),menge('stadt/t/*/gs*.json'),menge('stadt/t/*/rede2.json')]
rang=lambda t:next((i for i,m in enumerate(RANG) if t in m),len(RANG))
for tl in G: G[tl].sort(key=lambda x:rang(x[1]));print(tl,[sum(rang(x[1])==i for x in G[tl]) for i in range(len(RANG)+1)])
for tl,L in G.items():
    T=[L[i:i+N] for i in range(0,len(L),N)][:int(os.environ.get("TEILE","999"))];f+=f'{tl} {len(T)} jall\n' if T else '';print(tl,'новых',len(L),'частей',len(T))
    for i,q in enumerate(T): json.dump(q,open(P+f'part_{tl}_{i:03d}.json','w'),ensure_ascii=False)
open(W+'/tools/voice/fix_run.txt','w').write(f)
