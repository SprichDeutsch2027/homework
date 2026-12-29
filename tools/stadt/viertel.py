#!/usr/bin/env python3
"""Улица, по которой ходят (stadt/viertel.js): картинки Gemini из /tmp/g → stadt/v/. Дома — ровный фасад + рельеф (Depth Anything V2 Small), мостовая и крыша — бесшовные, предметы — вырезаны с зелёного фона.
viertel.py [haus|boden|ding|himmel …] — без слов делает всё"""
import sys,cv2,numpy as np,json,os,onnxruntime as o
R=os.path.dirname(os.path.abspath(__file__))+'/../../stadt/v/';os.makedirs(R,exist_ok=True);G='/tmp/g/';was=set(sys.argv[1:]) or{'haus','boden','ding','himmel'}
esr=o.InferenceSession('/tmp/rb/ml/esr2.onnx');da=o.InferenceSession('/tmp/rb/ml/da2s.onnx')
def gross(im):
    h,w=im.shape[:2];P=64;B=6;st=P-2*B;big=np.zeros((h*2,w*2,3),'f4');q=cv2.copyMakeBorder(im,B,P,B,P,cv2.BORDER_REFLECT)[:,:,::-1].astype('f4')/255
    for y in range(0,h,st):
        for x in range(0,w,st):
            r=esr.run(None,{'input':q[y:y+P,x:x+P].transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[2*B:2*(P-B),2*B:2*(P-B)];hh,ww=min(2*st,2*h-2*y),min(2*st,2*w-2*x);big[2*y:2*y+hh,2*x:2*x+ww]=r[:hh,:ww]
    return (np.clip(big,0,1)[:,:,::-1]*255).astype('u1')
def tief(im,dw=1036):
    h,w=im.shape[:2];dh=14*round(dw*h/w/14);x=cv2.resize(im,(dw,dh),interpolation=cv2.INTER_AREA)[:,:,::-1].astype('f4')/255;x=((x-[.485,.456,.406])/[.229,.224,.225]).astype('f4').transpose(2,0,1)[None];return da.run(None,{'pixel_values':x})[0][0]
def webp(n,im,q=80): cv2.imwrite(R+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])
J=json.load(open(R+'viertel.json')) if os.path.exists(R+'viertel.json') else {}
if 'haus' in was:
    for n in os.environ.get('NUR','a b c d e bh rh').split():
        im=cv2.imread(f'{G}v{n}.png');H,W=im.shape[:2]
        im=im[{'a':6,'b':6,'c':4}.get(n,0):H-{'bh':6,'e':12,'rh':14}.get(n,2),{'rh':22}.get(n,2):W-{'rh':22}.get(n,2)]
        g=gross(im);h,w=g.shape[:2];webp(n,cv2.resize(g,(2048,round(2048*h/w)),interpolation=cv2.INTER_AREA),80);webp(n+'_m',cv2.resize(g,(1200,round(1200*h/w)),interpolation=cv2.INTER_AREA),74)
        d=tief(im);yy,xx=np.mgrid[0:d.shape[0],0:d.shape[1]];A=np.c_[xx.ravel()/d.shape[1],yy.ravel()/d.shape[0],np.ones(d.size)];m=np.ones(d.size,bool)
        for _ in range(4): k=np.linalg.lstsq(A[m],d.ravel()[m],rcond=None)[0];e=d.ravel()-A@k;m=np.abs(e)<np.percentile(np.abs(e),70)
        e=e.reshape(d.shape);s=np.percentile(np.abs(e),97);e=cv2.bilateralFilter((np.clip(e/s,-1.6,1.6)).astype('f4'),7,.25,5);e=cv2.resize(e,(384,216),interpolation=cv2.INTER_AREA);cv2.imwrite(R+n+'_t.png',np.clip(128+e*78,0,255).astype('u1'));J[n]={'asp':round(w/h,4)};print(n,g.shape,'рельеф',round(float(s),3))
if 'boden' in was:
    def naht(im,k=.16):
        h,w=im.shape[:2]
        for ax in(0,1):
            im=np.moveaxis(im,ax,0);n=im.shape[0];b=int(n*k);a=im[:b].astype('f4');z=im[n-b:].astype('f4');t=np.linspace(0,1,b)[:,None,None];t=t*t*(3-2*t);im=np.concatenate([(z*(1-t)+a*t).astype('u1'),im[b:n-b]]);im=np.moveaxis(im,0,ax)
        return im
    for n,src,c in(('stein','vp1',None),('schnee','vp2',None),('dach','vdach',(0,10**6,760,1330))):
        im=cv2.imread(f'{G}{src}.png');im=im[2:-2,2:-2] if not c else im[max(2,c[0]):-2,c[2]:c[3]]
        if n!='dach':  # выровнять свет, чтобы повтор не бросался в глаза
            f=im.astype('f4');m=cv2.GaussianBlur(f,(0,0),110);im=np.clip(f-m*.75+m.mean((0,1))*.75,0,255).astype('u1')
        g=naht(gross(im));webp(n,cv2.resize(g,(1024,1024),interpolation=cv2.INTER_AREA),82)
if 'himmel' in was:
    im=cv2.imread(G+'vsky.png')[2:-2,2:-2];g=cv2.GaussianBlur(gross(im),(0,0),.8);g=g[:,:];b=int(g.shape[1]*.12);t=np.linspace(0,1,b)[None,:,None];g2=np.concatenate([(g[:,-b:]*(1-t)+g[:,:b]*t).astype('u1'),g[:,b:-b]],1);webp('himmel',cv2.resize(g2,(2048,1024),interpolation=cv2.INTER_AREA),84)
if 'ding' in was:
    # имя: лист, x0,y0,x1,y1 (доли), ширина картинки, рельеф 0/1
    L={'laterne':('vs1',0,0,.2,1,256,0),'baum':('vs1',.2,0,.503,1,640,0),'tanne':('vs1',.503,0,.74,1,640,0),'saeule':('vs1',.76,0,1,1,420,0),
       'stand':('vs2',0,0,.5,.5,900,1),'brunnen':('vs2',0,.5,.5,1,800,0),'halt':('vs2',.5,0,1,.52,900,1),'bank':('vs2',.5,.52,1,1,640,1),
       'tram':('vtram',0,.3,1,.7,2048,1),'taxi':('vs3',0,0,.5,.47,1000,1),'mann':('vs3',.1,.5,.4,1,420,0),'rad':('vs3',.5,0,1,.47,800,1),'karre':('vs3',.5,.5,1,1,900,1)}
    for n,(q,x0,y0,x1,y1,bw,rel) in L.items():
        if os.environ.get('NUR') and n not in os.environ['NUR'].split(): continue
        im=cv2.imread(f'{G}{q}.png');H,W=im.shape[:2]
        if n=='taxi':   # эмблемы на колёсах и капоте — долой
            for cx,cy,r in((181,276,9),(541,276,9),(603,205,7)): im[cy-r-3:cy+r+3,cx-r-3:cx+r+3]=cv2.GaussianBlur(im[cy-r-3:cy+r+3,cx-r-3:cx+r+3],(0,0),4)
        c=im[int(y0*H):int(y1*H),int(x0*W):int(x1*W)];g=gross(c);f=g.astype('f4');bg=np.median(f[:8].reshape(-1,3),0);k=f[...,1]-np.maximum(f[...,0],f[...,2]);k0=float(bg[1]-max(bg[0],bg[2]));al=np.clip(1-(k-.08*k0)/(.6*k0),0,1)
        nl,lb,st,_=cv2.connectedComponentsWithStats((al>.4).astype('u1'),connectivity=8);keep=np.zeros(al.shape,'u1')
        for i in range(1,nl):
            if st[i,4]>(60 if n in('baum','tanne') else 160): keep[lb==i]=1
        al*=cv2.dilate(keep,np.ones((5,5),'u1'));mx=np.maximum(f[...,0],f[...,2]);f[...,1]=np.minimum(f[...,1],mx+(0 if n!='tanne' else 6))
        if n=='halt': al=np.where((al>.04)&(al<.8),np.clip(al*.8,.0,.62),al)
        fest=(al>.9).astype('u1');fu=cv2.inpaint(cv2.resize(f.astype('u1'),None,fx=.5,fy=.5),cv2.resize(1-fest,None,fx=.5,fy=.5,interpolation=cv2.INTER_NEAREST),5,cv2.INPAINT_TELEA) if n not in('baum','tanne') else None
        if fu is not None: fu=cv2.resize(fu,(f.shape[1],f.shape[0])).astype('f4');f=np.where((al>.97)[...,None],f,fu*(1-al[...,None])+f*al[...,None])
        ys,xs=np.nonzero(al>.15);ya,yb,xa,xb=ys.min(),ys.max()+1,xs.min(),xs.max()+1;f=f[ya:yb,xa:xb];al=al[ya:yb,xa:xb];h,w=al.shape;s=min(1,bw/w);nw,nh=round(w*s),round(h*s);a=cv2.resize(al,(nw,nh),interpolation=cv2.INTER_AREA)
        if n!='halt': a=np.clip((a-.3)/.5,0,1)
        c4=np.dstack([cv2.resize(f,(nw,nh),interpolation=cv2.INTER_AREA),a*255]).clip(0,255).astype('u1');webp('d_'+n,c4,84);J[n]={'asp':round(w/h,4)}
        if rel:
            B=np.full((h+160,w+160,3),188,'f4');B[80:80+h,80:80+w]=f*al[...,None]+188*(1-al[...,None]);d=tief(B.astype('u1'),1036 if n=='tram' else 700);kx,ky=d.shape[1]/(w+160),d.shape[0]/(h+160);d=d[int(80*ky):int((80+h)*ky),int(80*kx):int((80+w)*kx)];mk=cv2.resize(al,(d.shape[1],d.shape[0]))>.6;lo,hi=np.percentile(d[mk],[2,98]);d=np.clip((d-lo)/(hi-lo),0,1);dd=(d*255).astype('u1');dd=cv2.inpaint(dd,(1-cv2.erode(mk.astype('u1'),np.ones((3,3),'u1'))),5,cv2.INPAINT_TELEA);cv2.imwrite(R+'d_'+n+'_t.png',cv2.resize(cv2.medianBlur(dd,5),(192,max(24,round(192*h/w)))))
        print(n,c4.shape)
A_=json.load(open(R+'viertel.json')) if os.path.exists(R+'viertel.json') else {}
json.dump({**A_,**J},open(R+'viertel.json','w'))
