#!/usr/bin/env python3
"""tools/welt/bahn_szenen.txt → welt/bahn_sz.json: {"01a": [голос, имя, [[житель, uk, ru], [[верно?, de, uk, ru], …], …]]}. python3 tools/welt/bahn_szenen.py"""
import json
D={}
for blk in open("tools/welt/bahn_szenen.txt").read().split("\n## ")[1:]:
    L=blk.strip().split("\n");l,lv,g,n=L[0].split(" ",3);R=[]
    for x in L[1:]:
        k,*t=[y.strip() for y in x.split(" | ")]
        if k=="A": R.append([t,[]])
        else: R[-1][1].append([int(k=="+")]+t)
    D[l+lv]=[g,n,R]
json.dump(D,open("welt/bahn_sz.json","w"),ensure_ascii=False,separators=(",",":"));print(len(D),"сцен")
