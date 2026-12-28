#!/usr/bin/env python3
"""tools/welt/bahn_szenen.txt + bahn_szenen2.txt (вторые разговоры, ключ «01a2») → welt/bahn_sz.json: {"01a": [голос, имя, [[житель, uk, ru], [[верно?, de, uk, ru], …], …]]}. python3 tools/welt/bahn_szenen.py"""
import json
D={}
def rows(L):
    R=[]
    for x in L:
        k,*t=[y.strip() for y in x.split(" | ")]; assert len(t)==3 and k in "A+-",x
        if k=="A": R.append([t,[]])
        else: R[-1][1].append([int(k=="+")]+t)
    return R
def blk(f): return [b.strip().split("\n") for b in open("tools/welt/"+f).read().split("\n## ")[1:]]
for L in blk("bahn_szenen.txt"): l,lv,g,n=L[0].split(" ",3);D[l+lv]=[g,n,rows(L[1:])]
for L in blk("bahn_szenen2.txt"): k=L[0].strip();D[k+"2"]=D[k][:2]+[rows(L[1:])]
json.dump(D,open("welt/bahn_sz.json","w"),ensure_ascii=False,separators=(",",":"));print(len(D),"сцен")
