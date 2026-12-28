#!/usr/bin/env python3
"""Быстрое увеличение (realesr-general-x4v3, BSD): gross.py ID… → stadt/o ID.webp 2560 и ID_m.webp 1440."""
import sys,os,cv2,numpy as np,onnxruntime as o,time
S=o.InferenceSession('/tmp/rb/ml/g4.onnx');OUT='/tmp/rb/ort'
for ID in sys.argv[1:]:
    t=time.time();im=cv2.imread(f'/tmp/g/{ID}.png');h,w=im.shape[:2];P=128;B=8;st=P-2*B
    src=cv2.copyMakeBorder(im,B,P,B,P,cv2.BORDER_REFLECT)[:,:,::-1].astype('f4')/255;big=np.zeros((h*4,w*4,3),'u1')
    for y in range(0,h,st):
        for x in range(0,w,st):
            r=S.run(None,{'image':src[y:y+P,x:x+P].transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[4*B:4*(P-B),4*B:4*(P-B)]
            H=min(r.shape[0],h*4-y*4);W=min(r.shape[1],w*4-x*4);big[y*4:y*4+H,x*4:x*4+W]=(np.clip(r[:H,:W],0,1)*255).round()
    big=big[:,:,::-1]
    for s,W,q in(('',2560,82),('_m',1440,78)): cv2.imwrite(f'{OUT}/{ID}{s}.webp',cv2.addWeighted(cv2.resize(big,(W,round(W*h/w)),interpolation=cv2.INTER_AREA),.8,cv2.resize(im,(W,round(W*h/w)),interpolation=cv2.INTER_CUBIC),.2,0),[cv2.IMWRITE_WEBP_QUALITY,q])
    print(ID,round(time.time()-t),'с',os.path.getsize(f'{OUT}/{ID}.webp')//1024,'K',flush=True)
