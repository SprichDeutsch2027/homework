#!/usr/bin/env python3
"""Реплики городка: tools/welt/szenen_de.txt → welt/de.json («s» — реплики, «x» — итоги действий). python3 tools/welt/szenen.py"""
import json
D=json.load(open("welt/de.json"));S={};X=D["x"]
for l in open("tools/welt/szenen_de.txt"):
    if l[0]=="#" or not l.strip(): continue
    c,g,d,u,r=[x.strip() for x in l.split(" | ")]
    if c[0]=="=": X[d]=[u,r]
    else: S[c]=[g,d,u,r]
D["s"]=S; json.dump(D,open("welt/de.json","w"),ensure_ascii=False,separators=(",",":")); print(len(S),"реплик",len(X),"итогов")
