#!/usr/bin/env python3
"""Горизонт (точка схода линий пола и мебели) и высота камеры (Depth Anything V2 Metric Small, Apache-2.0). hor.py картинка innen|aussen …"""
import sys,cv2,numpy as np
def vp(p):
    g=cv2.imread(p,0);h,w=g.shape;L=cv2.createLineSegmentDetector(1).detect(cv2.GaussianBlur(g,(3,3),0))[0].reshape(-1,4)
    d=L[:,2:]-L[:,:2];l=np.hypot(*d.T);a=np.degrees(np.arctan2(np.abs(d[:,1]),np.abs(d[:,0])));k=(l>35)&(a>8)&(a<72);S=L[k];l=l[k]
    P=np.c_[S[:,:2],np.ones(len(S))];Q=np.c_[S[:,2:],np.ones(len(S))];N=np.cross(P,Q);N/=np.hypot(N[:,0],N[:,1])[:,None]
    M=(S[:,:2]+S[:,2:])/2;D=(S[:,2:]-S[:,:2])/l[:,None];b=(-1,0,0)
    for y in np.arange(.25,.68,.005)*h:
        for x in np.arange(.2,.8,.01)*w:
            v=np.c_[x-M[:,0],y-M[:,1]];r=np.hypot(*v.T);s=np.abs(v[:,0]*D[:,1]-v[:,1]*D[:,0])/r;c=(np.minimum(l,160)*np.exp(-(s/.012)**2)).sum()
            if c>b[0]:b=(c,x/w,y/h)
    return b[1],b[2],b[0]/np.minimum(l,160).sum()
def hoehe(p,innen,hor,fov=52):
    import torch,transformers as t;from PIL import Image
    n='depth-anything/Depth-Anything-V2-Metric-'+('Indoor' if innen else 'Outdoor')+'-Small-hf';im=Image.open(p).convert('RGB')
    pr=t.AutoImageProcessor.from_pretrained(n);m=t.AutoModelForDepthEstimation.from_pretrained(n)
    with torch.no_grad(): z=m(**pr(images=im,return_tensors='pt')).predicted_depth[0].numpy()
    h,w=z.shape;f=.5/np.tan(np.radians(fov/2));v=[]
    for y in np.linspace(.8,.98,12): v.append(np.median(z[int(y*h),int(w*.35):int(w*.65)])*(y-hor)/f)
    return float(np.median(v)),float(np.std(v))
if __name__=='__main__':
    for a in sys.argv[1:]:
        p,k=a.split(':');x,y,q=vp(p);print(p.split('/')[-1],'схождение',round(x,3),round(y,3),'доля',round(q,2),'высота камеры',[round(c,2) for c in hoehe(p,k=='innen',y)],flush=True)
