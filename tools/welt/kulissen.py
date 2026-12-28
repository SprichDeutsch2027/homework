#!/usr/bin/env python3
"""Дальний план мест: снимки Gemini (папка с PNG 1341×754) → img/welt/k_*.webp и welt/kulissen.js. python3 tools/welt/kulissen.py ПАПКА"""
import sys,os,json
from PIL import Image
# n — ночь/вечер (мигают огни), b — доля высоты под землёй
N={"alpen":(0,.13),"stadt":(0,.2),"netz":(1,.14),"abend":(.8,.06),"stern":(1,.05),"burg":(1,.08),"markt":(1,.12),"reise":(0,.17),"wind":(0,.1),"sport":(0,.06),"kultur":(1,.07),"hafen":(.4,.1),"uni":(0,.1),"dorf":(.5,.13),"siedlung":(0,.17),"hof":(0,.15),"klinik":(0,.2),"bank":(.6,.19),"wald":(0,.17),"medien":(1,.17),"rathaus":(1,.18),"gericht":(0,.22),"park":(1,.18),"buch":(1,.17),"kloster":(.2,.12),"boulevard":(1,.12)}
os.makedirs("img/welt",exist_ok=True); K={}
hx=lambda c:"#%02X%02X%02X"%tuple(int(round(v)) for v in c)
def avg(im,box): return im.crop(box).resize((1,1),Image.BOX).getpixel((0,0))
for n,(d,b) in N.items():
    f=f"{sys.argv[1]}/{n}.png"
    if not os.path.exists(f): print("нет",n); continue
    im=Image.open(f).convert("RGB"); w,h=im.size; im.save(f"img/welt/k_{n}.webp",quality=82,method=6)
    K[n]=dict(h=round(h/w,4),b=b,n=d,top=hx(avg(im,(0,0,w,int(h*.05)))),mid=hx(avg(im,(0,int(h*.24),w,int(h*.3)))),low=hx(avg(im,(0,int(h*(1-b)-12),w,int(h*(1-b)+12)))),g=hx(avg(im,(0,int(h*.95),w,h)))); print(n,os.path.getsize(f"img/welt/k_{n}.webp")//1024,"КБ",K[n])
open("welt/kulissen.js","w").write("export const KUL = "+json.dumps(K,separators=(",",":"))+";\n")
