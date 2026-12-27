import sys,json,os; sys.path.insert(0,"/tmp"); from faces import cv2,np,glob,grid,depth
P={"0p":("6mp06k-fb022539","u6ncyo-f16e7d34"),"1l":("3wn9hy-d286981e","9ljxsu-058d88e9"),"0k":("48obbr-d952af0f","807yia-b722ac1a"),"0l":("pqfvwa-0128e2fc","36500p-783ae7a0"),"1p":("vkmkds-a1347b97","ttg18v-a6585b73")}
for a in sys.argv[1:]: k,x,y=a.split(","); P[k]=(x,y)
F={k:grid(*v) for k,v in P.items()}; A=F["0p"]; O="/home/claude/garden/img/markt/"; f=A.astype(np.float32); bg=np.median(A[:30].reshape(-1,3),0); D=np.sqrt(((f-bg)**2).sum(2)); n,lab,st,_=cv2.connectedComponentsWithStats((D>70).astype(np.uint8)); B=sorted([k for k in range(1,n) if st[k][4]>20000],key=lambda k:st[k][0]); info=[]
W,H=250,640
for i,k in enumerate(B):
    x,y,w,h=[int(v) for v in st[k][:4]]; cx=x+w//2; x0=cx-W//2; y0=y+h-H+8; sl=(slice(y0,y0+H),slice(x0,x0+W)); m=cv2.dilate((lab[sl]==k).astype(np.uint8),np.ones((7,7)))
    c=A[sl].astype(np.float32); d=np.sqrt(((c-bg)**2).sum(2)); fill=np.zeros((H,W),np.uint8); cn,_=cv2.findContours((d>75).astype(np.uint8)*m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(fill,cn,-1,1,-1); inn=cv2.erode(fill,np.ones((7,7))); gg=(c[...,1]-np.maximum(c[...,0],c[...,2])>45)&(inn==1); al=np.maximum(np.clip((d-40)/70,0,1)*m,inn)*(1-cv2.GaussianBlur(gg.astype(np.float32),(3,3),0)); Al=np.maximum(al,.02)[...,None]
    def col(im,edge=True):
        q=np.clip((im[sl].astype(np.float32)-bg*(1-Al))/Al,0,255); hi=np.maximum(q[...,0],q[...,2]); lo=np.minimum(q[...,0],q[...,2]); e=inn==0; q[...,1]=np.where(e,np.minimum(q[...,1],np.where(hi>140,hi*.86,(hi+lo)/2)),q[...,1]); return q
    base=np.dstack([col(A),al*255]).astype(np.uint8); cv2.imwrite(f"{O}m{i}.webp",base,[cv2.IMWRITE_WEBP_QUALITY,86])
    dif=lambda k2:cv2.GaussianBlur(np.abs(F[k2][sl].astype(int)-A[sl].astype(int)).sum(2).astype(np.float32),(5,5),0)
    U=np.zeros((H,W),bool)
    for k2 in F:
        if k2 in("0p","mo"): continue
        q=dif(k2)>40; q[:int(H*.30)]=0; q[int(H*.68):]=0; U|=q
    ys,xs=np.where(cv2.morphologyEx(U.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)))>0); a,b,c_,e_=max(0,xs.min()-4),min(W,xs.max()+5),max(0,ys.min()-6),min(H,ys.max()+5); box=[int(a),int(c_),int(b-a),int(e_-c_)]
    ks=["0l","0k","1p","1l","1k"]; cv2.imwrite(f"{O}m{i}_p.webp",np.hstack([col(F.get(k2,F["1p"]))[c_:e_,a:b] for k2 in ks]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84])
    def tint(q,ex=None,k_="coat"):
        M=q.max(2); mn=q.min(2); s=(M-mn)/np.maximum(M,1); hu=cv2.cvtColor(q.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2HSV_FULL)[...,0].astype(np.float32)/255*360; R=lambda a_,b_,v:np.clip((v-a_)/(b_-a_),0,1); Yy=np.arange(H)[:,None]
        if k_=="hat": o=R(.40,.52,s)*np.maximum(1-R(11,17,hu),R(335,345,hu))*(Yy<H*.33)*(M>25)
        else:
            o=R(.36,.48,s)*R(23,29,hu)*(1-R(52,62,hu))*(Yy>H*.33)*(Yy<H*.90)*(M>30)
            if i==1: Xx=np.arange(W)[None,:]; o=np.where((Yy<H*.50)&((Xx<80)|(Xx>168)),o*R(.66,.76,s),o)
        if k_=="hat": n_,l_,s_,_=cv2.connectedComponentsWithStats((o>.3).astype(np.uint8)); o=o*cv2.dilate((l_==1+int(np.argmax(s_[1:,4]))).astype(np.uint8),np.ones((3,3)))
        if ex is not None: o=o*(1-cv2.GaussianBlur(cv2.dilate(ex.astype(np.uint8),np.ones((3,3))).astype(np.float32),(3,3),0))
        return cv2.GaussianBlur(cv2.morphologyEx(o.astype(np.float32),cv2.MORPH_CLOSE,np.ones((3,3))),(3,3),0)
    def item(k2,ref): z=cv2.morphologyEx((np.abs(F[k2][sl].astype(int)-F[ref][sl].astype(int)).sum(2)>55).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5))); z[:int(H*.36)]=0; z[int(H*.68):]=0; n_,l_,s_,_=cv2.connectedComponentsWithStats(z); return np.isin(l_,[q_ for q_ in range(1,n_) if s_[q_][4]>300])
    bc=col(A); hat=tint(bc,None,"hat"); cv2.imwrite(f"{O}m{i}_k.webp",(np.dstack([hat*0,hat,tint(bc)])*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
    XI={"0l":item("0l","0p"),"0k":item("0k","0p"),"1p":None,"1l":item("1l","1p"),"1k":item("1k","1p")}; cv2.imwrite(f"{O}m{i}_q.webp",(np.hstack([tint(col(F[k2]),XI[k2])[c_:e_,a:b] for k2 in ks])*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86])
    # лицо: закрытые глаза, оправа, рот
    q=dif("0k"); q[:int(H*.16)]=0; q[int(H*.31):]=0; ys,xs=np.where(q>60); ex=[int(np.percentile(xs,1))-5,int(np.percentile(ys,1))-5,int(np.percentile(xs,99))+6,int(np.percentile(ys,99))+6]
    dk=(A[sl].max(2).astype(np.float32)-F["1l"][sl].max(2).astype(np.float32)); dk[:int(H*.15)]=0; dk[int(H*.31):]=0; gm=np.clip((dk-22)/45,0,1); gm=np.maximum(gm,np.clip((np.abs(F["1l"][sl].astype(int)-A[sl].astype(int)).sum(2)-90)/80,0,1)*(np.arange(H)[:,None]<H*.31)*(np.arange(H)[:,None]>H*.15)); nn,l2,s2,_=cv2.connectedComponentsWithStats((gm>.3).astype(np.uint8)); gm=gm*np.isin(l2,[q_ for q_ in range(1,nn) if s2[q_][4]>60]); ys,xs=np.where(gm>.4); gx=[int(np.percentile(xs,.5))-3,int(np.percentile(ys,.5))-3,int(np.percentile(xs,99.5))+4,int(np.percentile(ys,99.5))+4]
    x1,y1,x2,y2=min(ex[0],gx[0]),min(ex[1],gx[1]),max(ex[2],gx[2]),max(ex[3],gx[3]); fb=[x1,y1,x2-x1,y2-y1]
    e0=np.dstack([col(F["0k"])[y1:y2,x1:x2],np.full((y2-y1,x2-x1),255.)]); g0=np.dstack([col(F["1l"])[y1:y2,x1:x2],cv2.GaussianBlur(gm.astype(np.float32),(3,3),0)[y1:y2,x1:x2]*255*1.25]).clip(0,255); cv2.imwrite(f"{O}m{i}_e.webp",np.hstack([e0,g0]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
    mo=[.5,.3,.0,.0]
    if "mo" in F:
        q=dif("mo"); q[:int(H*.22)]=0; q[int(H*.36):]=0; ys,xs=np.where(q>60); mb=[int(np.percentile(xs,1))-6,int(np.percentile(ys,1))-6,int(np.percentile(xs,99))+7,int(np.percentile(ys,99))+7]; cv2.imwrite(f"{O}m{i}_m.webp",col(F["mo"])[mb[1]:mb[3],mb[0]:mb[2]].astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88]); mo=mb
    a_=al[...,None]; dp=depth((np.full((H,W,3),200)*(1-a_)+base[...,:3]*a_).astype(np.uint8)); s=dp[inn==1]; dp=np.clip((dp-np.percentile(s,3))/(np.percentile(s,98)-np.percentile(s,3)),0,1); dp[fill==0]=.2; cv2.imwrite(f"{O}m{i}_d.webp",(cv2.GaussianBlur(dp,(0,0),5)*255).astype(np.uint8)[::2,::2],[cv2.IMWRITE_WEBP_QUALITY,84])
    info.append(dict(b=box,f=fb,m=[mo[0],mo[1],mo[2]-mo[0],mo[3]-mo[1]] if "mo" in F else 0,hy=round(float((y1-14)/H),3),ey=[round((ex[0]+ex[2])/2/W,3),round((ex[1]+ex[3])/2/H,3),round((ex[2]-ex[0])/2/W*1.12,3),round((ex[3]-ex[1])/2/H*1.0,3)])); print(info[-1])
json.dump(info,open("/tmp/men.json","w"))
