#!/usr/bin/env python3
"""Живая вода: wasser.py место u,v[,u,v…] [-u,v…] … → stadt/o/<место>_w.png (маска воды 640×360) и "wasser":1 в json места. Точки со знаком минус (−u) — не вода."""
import sys,json,os,cv2,torch,numpy as np
from PIL import Image
from transformers import Sam2Model
R=os.path.dirname(os.path.abspath(__file__))+'/../../stadt/o/';M=Sam2Model.from_pretrained("facebook/sam2.1-hiera-base-plus",local_files_only=True).eval()
for a in sys.argv[1:]:
    k,q=a.split('=');P=[[float(c) for c in p.split(',')] for p in q.split('/')];im=Image.open(R+k+'.webp').convert('RGB')
    x=np.asarray(im.resize((1024,1024),Image.BICUBIC)).astype('f4')/255;x=(x-[.485,.456,.406])/[.229,.224,.225]
    with torch.inference_mode():
        o=M(pixel_values=torch.tensor(x,dtype=torch.float32).permute(2,0,1)[None],input_points=torch.tensor([[[[abs(u)*1024,v*1024] for u,v in P]]],dtype=torch.float32),input_labels=torch.tensor([[[0 if u<0 else 1 for u,_ in P]]],dtype=torch.long),multimask_output=True)
    s=o.iou_scores[0,0].numpy();m=o.pred_masks[0,0].numpy();gr=[(q>0).mean() for q in m];i=max(range(3),key=lambda i:s[i]+gr[i]*.6);a=cv2.resize(m[i],(640,360),interpolation=cv2.INTER_CUBIC);b=(a>0).astype('u1');b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((7,7)));n,L,S,_=cv2.connectedComponentsWithStats(b);r=np.zeros_like(b)
    for j in range(1,n):
        if S[j,4]>900:r|=(L==j).astype('u1')
    r=cv2.GaussianBlur(cv2.erode(r,np.ones((3,3))).astype('f4'),(0,0),2.2);cv2.imwrite(R+k+'_w.png',(r*255).astype('u1'));d=json.load(open(R+k+'.json'));d['wasser']=1;json.dump(d,open(R+k+'.json','w'));print(k,s.round(2),[round(float(g),3) for g in gr],i)
    v=np.asarray(im.resize((640,360))).astype('f4');v[...,2]=v[...,2]*(1-r*.5)+255*r*.5;Image.fromarray(v.astype('u1')).save(f'/tmp/w3/out/w_{k}.jpg')
