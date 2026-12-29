# Список пар для g3_micro.py: записи людей h/<audio>.mp3 (https://tatoeba.org/audio/download/<audio>, не чаще 6 разом; только измерять, в хранилище не класть) и артефакты run 52116995253 g3-hum_* в v5/<язык>_<n>.
import json,glob,re,os
L={x['audio']:x for x in json.load(open('tools/voice/g3_human_tatoeba.json'))}; I=[]; seen=set()
for m in sorted(glob.glob('v5/*/qwen_cl/meta_*.json')):
    tl=m[-7:-5]; d=os.path.dirname(m)
    for k,v in json.load(open(m)).items():
        r=re.match(r'^[a-z]+_[a-z]+?(\d+)([mf])$',k)
        if not r or r[1] not in L or not os.path.exists(f'{d}/{k}.wav'): continue
        h=f'h/{r[1]}.mp3'
        if not os.path.exists(h) or os.path.getsize(h)<3000: continue
        I.append(dict(id='v5/'+k,src=f'{d}/{k}.wav',tl=tl,text=v['text'],who='v5_'+r[2],pair=r[1]))
        if r[1] not in seen: seen.add(r[1]); I.append(dict(id='h/'+r[1],src=h,tl=tl,text=v['text'],who='human_'+L[r[1]]['author'],pair=r[1]))
json.dump(I,open('items.json','w'),ensure_ascii=False); from collections import Counter; print(Counter((i['tl'],i['who']) for i in I))
