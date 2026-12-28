#!/usr/bin/env python3
"""Предметы на картинке локации по английским словам (OWLv2, Apache-2.0). finde.py картинка выход.json слово=english …"""
import sys,json,torch,cv2,numpy as np
from PIL import Image
from transformers import Owlv2Processor,Owlv2ForObjectDetection
M='google/owlv2-base-patch16-ensemble';pr=Owlv2Processor.from_pretrained(M);mo=Owlv2ForObjectDetection.from_pretrained(M)
def lauf(p,out,L,thr=.12):
    im=Image.open(p).convert('RGB');W,H=im.size;K=[k for k,_ in L];T=[['a photo of '+e for _,e in L]];R={}
    # целиком и три участка крупнее: мелкие предметы
    for (x0,y0,x1,y1) in [(0,0,W,H),(0,0,W*.42,H),(W*.29,0,W*.71,H),(W*.58,0,W,H)]:
        c=im.crop((int(x0),int(y0),int(x1),int(y1)));i=pr(text=T,images=c,return_tensors='pt')
        with torch.no_grad(): o=mo(**i)
        s=max(c.size);r=pr.post_process_grounded_object_detection(o,threshold=thr,target_sizes=torch.tensor([[s,s]]))[0]
        for sc,l,b in zip(r['scores'],r['labels'],r['boxes']):
            b=b.tolist();b=[(b[0]+x0)/W,(b[1]+y0)/H,(b[2]+x0)/W,(b[3]+y0)/H];R.setdefault(K[l],[]).append([round(float(sc),2)]+[round(max(0,min(1,v)),3) for v in b])
    for k in R: R[k]=sorted(R[k],reverse=True)[:3]
    json.dump(R,open(out,'w'),ensure_ascii=False);a=cv2.imread(p)
    for k,v in R.items():
        s,x,y,X,Y=v[0];cv2.rectangle(a,(int(x*W),int(y*H)),(int(X*W),int(Y*H)),(0,200,255),2);cv2.putText(a,f'{k} {s}',(int(x*W)+3,int(y*H)+16),0,.5,(0,0,255),2)
    cv2.imwrite(out.replace('.json','.jpg'),a);print(p.split('/')[-1],{k:v[0][0] for k,v in R.items()},'нет:',[k for k in K if k not in R],flush=True)
if __name__=='__main__':
    for a in open(sys.argv[1]).read().strip().split('\n'):
        p,o,*L=a.split('|');lauf(p,o,[x.split('=') for x in L])
