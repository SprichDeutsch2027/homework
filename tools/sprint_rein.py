#!/usr/bin/env python3
"""30.12: грубоватое «как в кино» оставляем (решение преподавателя), убираем мат, откровенно сексуальное и оскорбления. Убрать из списков тренажёра (words/data/sprint) слова и примеры не для уроков: грубое, сексуальное, насилие. Запускать после каждой пересборки списков."""
import json,glob,os
R=os.path.dirname(os.path.abspath(__file__))+'/../'
WEG=set('vagina|vaginal|masturbation|masturbate|dildo|semen|blowjob|fag|faggot|pedophile|pedophilia|pornography|pornographic|erotica|eroticism|incest|anus|orgy|hentai|genitalia|clitoris|clitoral|twink|der Inspiration Porn'.split('|'))
OHNE=("vagina is a muscular","anal fissures","Faggot commies","aren't all lesbians","Tom was strangled","Heteronormativity")
n=m=0
for f in sorted(glob.glob(R+'words/data/sprint/*.json')):
    s=open(f,encoding='utf8').read();d=json.loads(s)
    if not isinstance(d,dict) or 'w' not in d: continue
    L=[];k=d.get('core',0);a=0
    for i,w in enumerate(d['w']):
        if w[0] in WEG: n+=1;a+=i<k;continue
        if len(w)>6 and any(o in (w[4] or '') for o in OHNE): w[4]=w[5]=w[6]='';m+=1
        L.append(w)
    if len(L)!=len(d['w']) or json.dumps(L)!=json.dumps(json.loads(s)['w']):
        d['w']=L
        if 'core' in d: d['core']=k-a
        json.dump(d,open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));print(os.path.basename(f),len(L))
print('слов убрано',n,'примеров убрано',m)
# примеры словаря (двойной щелчок по слову): убрать предложения с грубым и сексуальным
import re
RX=re.compile(r"\b(blow ?jobs?|fuck\w*|porn\w*|cunts?|penis\w*|vagina\w*|anus|orgasm\w*|masturb\w*|tits|nigg\w*|fags?|faggots?|assholes?|horny|erotic\w*|semen|clitor\w*|dildos?|twinks?|org(?:y|ies)|incest|p(?:e|ä)dophil\w*|genitalia|hentai|huge cock|titten|fick(?:en|t|te)|onanier\w*|arschl\w*)\b",re.I)
e=0
for f in glob.glob(R+'words/data/exs/*/x*.json'):
    d=json.load(open(f,encoding='utf8'));z=0
    if not isinstance(d,dict): continue
    for k in list(d):
        L=d[k]
        if not isinstance(L,list): continue
        N=[x for x in L if not(isinstance(x,list) and x and isinstance(x[0],str) and RX.search(x[0]))]
        if len(N)!=len(L):
            z+=len(L)-len(N)
            if N: d[k]=N
            else: del d[k]
    if z: e+=z;json.dump(d,open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print('примеров словаря убрано',e)
