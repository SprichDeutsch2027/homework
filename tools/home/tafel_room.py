import sys,glob; sys.path.insert(0,"/tmp"); import cv2,numpy as np; from dep import depth
g=lambda n:cv2.imread(glob.glob(f"/tmp/claude-tool-results/*/*{n}*")[0]); im=np.hstack([g("z1ike1-a78cac77"),g("539h9c-7145e82b")]); cv2.imwrite("/tmp/room.png",im); d=depth(im); np.save("/tmp/room_d.npy",d)
print(im.shape,[round(float(d[y,670]),2) for y in(300,480,540,560,600,680)],[round(float(d[y,x]),2) for y,x in((500,317),(480,440),(520,880),(500,1020))]); cv2.imwrite("/tmp/room_d.png",np.hstack([im,cv2.applyColorMap((d*255).astype(np.uint8),2)])[::2,::2])
H,W=im.shape[:2]; m=np.full((H,W),cv2.GC_BGD,np.uint8); m[558:]=cv2.GC_FGD; band=slice(440,558); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); m[500:558,140:1200]=cv2.GC_PR_BGD
hh=hsv[...,0];ss=hsv[...,1];vv=hsv[...,2]
green=((hh>28)&(hh<95)&(ss>45)&(vv>30)); white=(ss<75)&(vv>120); red=((hh<8)|(hh>172))&(ss>140)&(vv>90)
sel=np.zeros((H,W),bool); sel[525:558,300:1040]=(green|red|white)[525:558,300:1040]; sel[545:558,160:1180]|=white[545:558,160:1180]; m[sel]=cv2.GC_PR_FGD
C=[(317,472,526,582),(543,489,540,586),(785,470,520,584),(1021,476,526,582)]
for cx,y0,y1,y2 in C: m[y0+2:y1,cx-4:cx+5]=cv2.GC_FGD; m[y0-16:y2,cx-20:cx+21][m[y0-16:y2,cx-20:cx+21]==cv2.GC_BGD]=cv2.GC_PR_BGD; m[y1:558,cx-5:cx+6]=cv2.GC_FGD
cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); M=((m==1)|(m==3)).astype(np.uint8)
M[:552,1050:]=0; M[:552,:300]=0; M[470:586,1016:1027]=1; M[526:586,1008:1035]|=((im[526:586,1008:1035].max(2)>95)).astype(np.uint8)
M[470:528,738:778]=0
# стаканы: полупрозрачный прямоугольный контур не ловим — берём их эллипсами
G=[(268,520,588),(359,508,560),(457,522,592),(607,508,556),(739,522,592),(865,508,556),(999,522,590),(1044,508,560)]
for cx,y0,y2 in G: cv2.ellipse(M,(cx,(y0+y0+34)//2),(17,20),0,0,360,2,-1)
A=np.where(M==1,1.,np.where(M==2,.55,0.)).astype(np.float32); A=cv2.GaussianBlur(A,(3,3),0); A[562:]=1
np.save("/tmp/room_a.npy",A)
Y0=190; Y1=Y0+533
out=im[Y0:Y1].astype(np.float32); gs="opa ben rosa mia frau".split(); X=[258,463,670,878,1085]
for i,n in enumerate(gs):
    o=cv2.imread(f"/home/claude/garden/img/tafel/{n}.webp",-1); k=.9; o=cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); h,w=o.shape[:2]; x=X[i]-w//2; y=606-Y0-h; z=o[...,3:]/255.; out[y:y+h,x:x+w]=out[y:y+h,x:x+w]*(1-z)+o[...,:3]*z
FL=[(317,264,287),(543,280,301),(787,260,281),(1021,266,288)]; fm=np.zeros((H,W),np.uint8)      # пламя свечей: вынуто из картинки, живое рисует puppet.js
for cx,y0,y1 in FL: cv2.ellipse(fm,(cx,Y0+(y0+y1)//2),(12,(y1-y0)//2+7),0,0,360,255,-1); cv2.rectangle(fm,(cx-8,Y0+y1+1),(cx+8,Y0+y1+20),0,-1)
rm=cv2.inpaint(im,fm,7,cv2.INPAINT_TELEA); al=A.copy(); al[fm>0]=0; al[:Y0+258]=0
fr=np.dstack([im[Y0:Y1],(al[Y0:Y1]*255).astype(np.uint8)]); cv2.imwrite("/home/claude/garden/img/tafel/table.webp",fr[250:],[cv2.IMWRITE_WEBP_QUALITY,84]); cv2.imwrite("/home/claude/garden/img/tafel/room.webp",rm[Y0:Y1],[cv2.IMWRITE_WEBP_QUALITY,82]); cv2.imwrite("/tmp/tb.png",np.where(al[Y0:Y1,:,None]>.5,im[Y0:Y1],(90,160,60)).astype(np.uint8))
a=A[Y0:Y1,:,None]; out=out*(1-a)+im[Y0:Y1]*a; cv2.imwrite("/tmp/room_c.png",out.astype(np.uint8))
