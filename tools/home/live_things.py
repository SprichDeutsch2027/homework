# города, сани, ёлочки → прозрачные картинки
import sys; sys.path.insert(0,"/tmp"); from faces import cv2,np,glob,grid; import os,json
def cutall(im,names,out,min_,q=84,scale=1.,rowk=300,frames=None,lo_=.12,wd=.62,edge=1):
    os.makedirs(out,exist_ok=True); f=im.astype(np.float32); G=f[...,1]-np.maximum(f[...,0],f[...,2]); bg=np.median(im[:24].reshape(-1,3),0); bgG=bg[1]-max(bg[0],bg[2]); fg=(G<bgG*.45)
    n,lab,st,_=cv2.connectedComponentsWithStats(fg.astype(np.uint8)); B=sorted([k for k in range(1,n) if st[k][4]>min_],key=lambda k:(int(st[k][1]+st[k][3]/2)//rowk,st[k][0])); r={}
    for k,nm in zip(B,names):
        x,y,w,h=[int(v) for v in st[k][:4]]; x-=5;y-=5;w+=10;h+=10; x=max(0,x);y=max(0,y); sl=(slice(y,y+h),slice(x,x+w)); near=cv2.dilate((lab[sl]==k).astype(np.uint8),np.ones((9,9)))
        for t,fr in enumerate([im]+(frames or [])):
            c=fr[sl].astype(np.float32); g=c[...,1]-np.maximum(c[...,0],c[...,2]); al=1-np.clip((g-bgG*lo_)/(bgG*wd),0,1); al*=near if not frames else 1; A=np.maximum(al,.03)[...,None]; col=np.clip((c-bg*(1-A))/A,0,255); lim=np.maximum(col[...,0],col[...,2]); lo=np.minimum(col[...,0],col[...,2]); col[...,1]=np.minimum(col[...,1],np.where(al<(.9 if edge else .75),(lim+lo)/2+2,np.maximum(lim*1.12,lo*1.3) if edge else np.maximum(lim*1.35,lo*1.7)))
            o=np.dstack([col,al*255]).clip(0,255); 
            if scale!=1: p=o.copy(); p[...,:3]*=p[...,3:]/255; p=cv2.resize(p,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA); o=np.dstack([np.where(p[...,3:]>0,p[...,:3]*255/np.maximum(p[...,3:],1),0),p[...,3]]).clip(0,255)
            cv2.imwrite(f"{out}/{nm}{'_'+str(t) if t else ''}.webp",o.astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q])
        r[nm]=dict(x=x,y=y,w=int(o.shape[1]),h=int(o.shape[0]))
    print(r); return r
O="/home/claude/garden/img/"
c=cutall(grid("l8a2ox-9880553a","rawfpe-6376e478"),"de0 de1 de2 en0 en1 en2".split(),O+"post",6000,rowk=377)
s=cutall(grid("lsuyyv-12883563","kwjuyj-5ed9ede8"),["sleigh"],O+"post",20000,frames=[grid("hnppm7-aad5fbd6","dzfvqv-950ffc7c")])
t=cutall(grid("6pz8m4-31005d90","5lm5wa-9aa17473"),"fir0 fir1 fir2 fir3 fir4".split(),O+"garten",5000,rowk=900,lo_=.36,wd=.42,edge=0)
json.dump(dict(c=c,s=s,t=t),open("/tmp/things.json","w"))
S=np.full((760,1500,3),(80,50,40),np.uint8); X=0
def put(p,x,y,k):
    o=cv2.imread(p,-1); o=cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); h,w=o.shape[:2]; z=o[...,3:]/255.; S[y:y+h,x:x+w]=(S[y:y+h,x:x+w]*(1-z)+o[...,:3]*z).astype(np.uint8)
for i,n in enumerate("de0 de1 de2 en0 en1 en2".split()): put(O+f"post/{n}.webp",i*250,5,.62)
put(O+"post/sleigh.webp",0,230,.7); put(O+"post/sleigh_1.webp",740,230,.7)
for i in range(5): put(O+f"garten/fir{i}.webp",i*230,560-0,.42)
cv2.imwrite("/tmp/things.png",S)
