import cv2,numpy as np,glob,os,sys; sys.path.insert(0,"/tmp"); from dep import depth
g=lambda n:cv2.imread(glob.glob(f"/tmp/claude-tool-results/*/*{n}*")[0])
def grid(a,b): return np.hstack([g(a),g(b)])
def cut(frames,names,out,mw=None):
    """frames: [обычный, глаза закрыты, рот открыт]; маска — по обычному, цвет фона убираем из каждого"""
    im=frames[0]; f=im.astype(np.float32); bg=np.median(im[:30].reshape(-1,3),0); D=np.sqrt(((f-bg)**2).sum(2)); n,lab,st,_=cv2.connectedComponentsWithStats((D>60).astype(np.uint8))
    B=[k for k in range(1,n) if st[k][4]>12000]; H=im.shape[0]; rows=sorted(B,key=lambda k:(int((st[k][1]+st[k][3]/2)//(H/(2 if len(B)>5 else 1))),st[k][0])); info={}; os.makedirs(out,exist_ok=True)
    for k,nm in zip(rows,names):
        x,y,w,h,_=st[k]; p=10; x-=p;y-=p+4;w+=2*p;h+=p+8; x=max(0,x);y=max(0,y); m=cv2.dilate((lab[y:y+h,x:x+w]==k).astype(np.uint8),np.ones((5,5))); h,w=m.shape; F=[]
        d0=D[y:y+h,x:x+w]; fill=np.zeros((h,w),np.uint8); cn,_=cv2.findContours((d0>70).astype(np.uint8)*m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(fill,cn,-1,1,-1); inn=cv2.erode(fill,np.ones((7,7))); hole=(d0<40)&(inn==1); al=np.maximum(np.clip((d0-34)/70,0,1)*m,inn*(~cv2.dilate(hole.astype(np.uint8),np.ones((3,3))).astype(bool))); deep=cv2.erode(fill,np.ones((13,13)))==1
        al=cv2.GaussianBlur(al.astype(np.float32),(3,3),0)*(al>0)
        edge2=cv2.erode(fill,np.ones((9,9)))==0; cc=frames[0][y:y+h,x:x+w].astype(np.float32); gg=(d0<115)&(inn==1)&(cc[...,1]-np.maximum(cc[...,0],cc[...,2])>45); al=al*(1-cv2.GaussianBlur(gg.astype(np.float32),(3,3),0))
        for fr in frames:
            c=fr[y:y+h,x:x+w].astype(np.float32); A=np.maximum(al,.02)[...,None]; col=np.clip((c-bg*(1-A))/A,0,255); lim=np.maximum(col[...,2],col[...,0]); lo=np.minimum(col[...,2],col[...,0]); col[...,1]=np.where(deep&(D[y:y+h,x:x+w]>135),col[...,1],np.minimum(col[...,1],np.where(edge2,(lim+lo)/2,lim*.98))); F.append(np.dstack([col,al*255]).astype(np.uint8))
        # где меняются глаза и рот
        def box(i,lo,hi):
            q=cv2.GaussianBlur(np.abs(F[i][...,:3].astype(int)-F[0][...,:3].astype(int)).sum(2).astype(np.float32),(5,5),0)*(cv2.erode(fill,np.ones((15,15)))>0); q[:int(h*lo)]=0; q[int(h*hi):]=0; ys,xs=np.where(q>(80 if (q>80).sum()>150 else 45)); 
            a,b=np.percentile(xs,[2,98]); c_,d_=np.percentile(ys,[4,96]); return [(a+b)/2/w,(c_+d_)/2/h,(b-a)/2/w*1.5,(d_-c_)/2/h*1.75]
        e=box(1,.2,.62); mo=box(2,.32,.8); src=np.full((h,w,3),200,np.uint8); a=al[...,None]; src=(src*(1-a)+F[0][...,:3]*a).astype(np.uint8); dp=depth(src); dp=cv2.GaussianBlur(dp,(0,0),3); s=dp[inn==1]; dp=np.clip((dp-np.percentile(s,3))/(np.percentile(s,98)-np.percentile(s,3)),0,1); dp[fill==0]=dp[fill==1].min()
        dp=cv2.GaussianBlur(dp,(0,0),4)
        cv2.imwrite(f"{out}/{nm}_f.webp",np.hstack(F),[cv2.IMWRITE_WEBP_QUALITY,86]); cv2.imwrite(f"{out}/{nm}_d.webp",cv2.resize((dp*255).astype(np.uint8),(w//2,h//2)),[cv2.IMWRITE_WEBP_QUALITY,85]); info[nm]=dict(w=w,h=h,eyes=[round(float(v),3) for v in e],mouth=[round(float(v),3) for v in mo]); print(nm,info[nm])
    return info
if __name__=="__main__":
    import json
    fr=[grid("g2zu4n-1bbbfd8b","nsj3hw-ce966341"),grid("w9kceu-9fa95004","mmgula-943b1ad3"),grid("skbny3-da3f87cc","2ujg7y-ad8016f4")]
    # совмещение кадров: сдвиг до пикселя
    for i in(1,2):
        s,_=cv2.phaseCorrelate(cv2.cvtColor(fr[0],6).astype(np.float32),cv2.cvtColor(fr[i],6).astype(np.float32)); print("сдвиг",i,[round(v,2) for v in s])
    json.dump(cut(fr,"opa ben rosa mia frau".split(),"/home/claude/garden/img/tafel"),open("/tmp/faces_tafel.json","w"))
