#!/usr/bin/env python3
"""Картинка локации → фон 2560 (Real-ESRGAN) + глубина (Depth Anything V2 Small, Apache-2.0) с калибровкой пола.
ort.py ID картинка [горизонт 0..1] [высота камеры, м] [fov] [скамья: доля строк пола]"""
import sys,json,numpy as np,cv2,onnxruntime as o,os
ID,src=sys.argv[1:3];hor=float(sys.argv[3]) if len(sys.argv)>3 and sys.argv[3]!='-' else None;H=float(sys.argv[4]) if len(sys.argv)>4 else 1.6;fov=float(sys.argv[5]) if len(sys.argv)>5 else 52
OUT='/tmp/rb/ort';os.makedirs(OUT,exist_ok=True)
im=cv2.imread(src);h,w=im.shape[:2]
# глубина
s=o.InferenceSession('/tmp/rb/ml/da2s.onnx');dw,dh=1036,14*round(1036*h/w/14)
x=cv2.resize(im,(dw,dh),interpolation=cv2.INTER_CUBIC)[:,:,::-1].astype('f4')/255
x=((x-[.485,.456,.406])/[.229,.224,.225]).astype('f4').transpose(2,0,1)[None]
d=s.run(None,{'pixel_values':x})[0][0]
np.save(f'{OUT}/{ID}.npy',d)
# пол: по средним столбцам снизу — d линейна по строке
def fit(cols):
    R=[]
    for c in cols:
        for a in (.60,.66,.72):
            ys=np.arange(int(dh*a),int(dh*.99));v=d[ys,c];A=np.c_[ys/dh,np.ones(len(ys))];k,_,_,_=np.linalg.lstsq(A,v,rcond=None);e=np.abs(A@k-v).mean()/max(1e-6,v.max()-v.min());R.append((e,k[0],k[1]))
    R.sort();R=R[:max(3,len(R)//4)];return [float(np.median([r[i] for r in R])) for i in range(3)]
e,m,c=fit(range(int(dw*.3),int(dw*.7),12))
t=float(np.percentile(d,1));yh=(t-c)/m
if hor is None: hor=min(.6,max(.38,yh))
t=m*hor+c   # диспаратность бесконечности
f=.5/np.tan(np.radians(fov/2))  # в долях высоты
# пол: Z=H*f/(y-hor) → 1/Z = (y-hor)/(H f);  d-t = m*(y-hor) → 1/Z=(d-t)/(m H f)
inv=np.clip((d-t)/(m*H*f),1/60,1/.6)
print(ID,'ошибка пола',round(e,4),'горизонт по глубине',round(yh,3),'взят',round(hor,3),'Z мин/мед/макс',(1/inv).min().round(2),np.median(1/inv).round(2),(1/inv).max().round(1))
lo,hi=inv.min(),inv.max()
q=((inv-lo)/(hi-lo)*65535).round().astype('u2');q=cv2.resize(q,(512,288),interpolation=cv2.INTER_AREA)
rgb=np.zeros((288,512,3),'u1');rgb[...,2]=q>>8;rgb[...,1]=q&255;cv2.imwrite(f'{OUT}/{ID}.png',rgb)   # R старший, G младший байт
json.dump({'hor':round(hor,4),'H':H,'fov':fov,'lo':float(lo),'hi':float(hi),'asp':round(w/h,4)},open(f'{OUT}/{ID}.json','w'))
# увеличение ×2
if '--klein' not in sys.argv:
    s=o.InferenceSession('/tmp/rb/ml/esr2.onnx');P=64;B=6;st=P-2*B;big=np.zeros((h*2,w*2,3),'f4');src2=cv2.copyMakeBorder(im,B,P,B,P,cv2.BORDER_REFLECT)[:,:,::-1].astype('f4')/255
    for y in range(0,h,st):
        T=[(y,x,src2[y:y+P,x:x+P].transpose(2,0,1)) for x in range(0,w,st)]
        try: R=s.run(None,{'input':np.stack([a[2] for a in T])})[0]
        except Exception: R=np.concatenate([s.run(None,{'input':a[2][None]})[0] for a in T])
        for (yy,xx,_),r in zip(T,R):
            r=r.transpose(1,2,0)[2*B:2*(P-B),2*B:2*(P-B)];H2=min(r.shape[0],h*2-yy*2);W2=min(r.shape[1],w*2-xx*2);big[yy*2:yy*2+H2,xx*2:xx*2+W2]=r[:H2,:W2]
    big=(np.clip(big,0,1)*255).round().astype('u1')[:,:,::-1]
    cv2.imwrite(f'{OUT}/{ID}.webp',cv2.resize(big,(2560,round(2560*h/w)),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,82]);cv2.imwrite(f'{OUT}/{ID}_m.webp',cv2.resize(big,(1440,round(1440*h/w)),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,78])
v=cv2.applyColorMap((np.clip(np.sqrt(1/inv/20),0,1)*255).astype('u1'),cv2.COLORMAP_TURBO);cv2.imwrite(f'{OUT}/{ID}_v.jpg',cv2.resize(v,(640,360)))
