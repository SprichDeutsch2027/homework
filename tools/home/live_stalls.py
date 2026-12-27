import cv2,numpy as np,glob,os,json
g=lambda n:cv2.imread(glob.glob(f"/tmp/claude-tool-results/*/*{n}*")[0]); grid=lambda a,b:np.hstack([g(a),g(b)])
F=grid("74ca82-a42d37e4","rm2ld4-219e7444"); E=grid("22t9lm-437556fd","mhnrf0-7f93edbc"); O="/home/claude/garden/img/markt/"; os.makedirs(O,exist_ok=True)
s,_=cv2.phaseCorrelate(cv2.cvtColor(F,6).astype(np.float32),cv2.cvtColor(E,6).astype(np.float32)); print("сдвиг",s)
f=E.astype(np.float32); bg=np.median(E[:30].reshape(-1,3),0); D=np.sqrt(((f-bg)**2).sum(2)); n,lab,st,_=cv2.connectedComponentsWithStats((D>70).astype(np.uint8)); B=sorted([k for k in range(1,n) if st[k][4]>15000],key=lambda k:(st[k][1]//300,st[k][0])); print([tuple(int(v) for v in st[k]) for k in B])
def alpha(im,sl,m):
    c=im[sl].astype(np.float32); d=np.sqrt(((c-bg)**2).sum(2)); green=np.clip((c[...,1]-np.maximum(c[...,0],c[...,2])-25)/70,0,1); al=np.clip((d-40)/70,0,1)*m*(1-green*(d<170)); A=np.maximum(al,.02)[...,None]; col=np.clip((c-bg*(1-A))/A,0,255); col[...,1]=np.minimum(col[...,1],np.maximum(col[...,0],col[...,2])*1.0+3); return np.dstack([col,al*255])
info={}
for k,nm in zip(B,"haus karus topf turm post tree".split()):
    x,y,w,h=[int(v) for v in st[k][:4]]; p=6; x-=p;y-=p;w+=2*p;h+=2*p; sl=(slice(max(0,y),y+h),slice(max(0,x),x+w)); m=cv2.dilate((lab[sl]==k).astype(np.uint8),np.ones((7,7))); o=alpha(E,sl,m); cv2.imwrite(O+nm+".webp",o.astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84]); info[nm]=dict(w=o.shape[1],h=o.shape[0])
    if nm=="tree": continue
    # предмет на прилавке: разница двух кадров
    df=np.abs(F[sl].astype(int)-E[sl].astype(int)).sum(2).astype(np.float32); hh=df.shape[0]; df[:int(hh*.30)]=0; df[int(hh*.80):]=0; q=(cv2.GaussianBlur(df,(5,5),0)>(26 if nm!="karus" else 24)).astype(np.uint8); q=cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((9,9))); nn,l2,s2,_=cv2.connectedComponentsWithStats(q); keep=np.isin(l2,[i for i in range(1,nn) if s2[i][4]>420]).astype(np.uint8); cn,_=cv2.findContours(keep,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); fill=np.zeros_like(keep); cv2.drawContours(fill,cn,-1,1,-1)
    ys,xs=np.where(fill); x0,x1,y0,y1=max(0,xs.min()-3),xs.max()+4,max(0,ys.min()-3),ys.max()+4; a=cv2.GaussianBlur(cv2.erode(fill,np.ones((2,2))).astype(np.float32),(3,3),0)[y0:y1,x0:x1]; c=F[sl][y0:y1,x0:x1].astype(np.float32); cv2.imwrite(O+nm+"_o.webp",np.dstack([c,a*255]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86]); info[nm].update(ox=int(x0),oy=int(y0),ow=int(x1-x0),oh=int(y1-y0)); print(nm,info[nm])
json.dump(info,open("/tmp/stalls.json","w"))
S=np.full((330,300*6,3),(70,40,60),np.uint8)
for i,nm in enumerate("haus karus topf turm post tree".split()):
    o=cv2.imread(O+nm+".webp",-1); h,w=o.shape[:2]; z=o[...,3:]/255.; k=min(1,320/h); o=cv2.resize(o,None,fx=k,fy=k); h,w=o.shape[:2]; w=min(w,298); o=o[:,:w]; z=o[...,3:]/255.; S[:h,i*300:i*300+w]=(S[:h,i*300:i*300+w]*(1-z)+o[...,:3]*z).astype(np.uint8)
    if nm!="tree":
        q=cv2.imread(O+nm+"_o.webp",-1); q=cv2.resize(q,None,fx=.6,fy=.6); h,w=q.shape[:2]; z=q[...,3:]/255.; S[-h:,i*300:i*300+w]=(S[-h:,i*300:i*300+w]*0+q[...,:3]*z+np.array([200,120,200])*(1-z)).astype(np.uint8)
cv2.imwrite("/tmp/stalls.png",S)
