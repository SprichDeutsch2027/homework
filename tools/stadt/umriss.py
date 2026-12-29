"""Контуры предметов → stadt/o/umriss/<место>.png (номер предмета в точке) + i.json (место → [[u,v],…] в том же порядке).
Кандидаты (/tmp/sam/c/<место>.npz) считает tools/stadt/umriss_sam.py (SAM 2.1). Поправки — umriss.txt: место|предмет|+1 (крупнее), -1 (мельче), r.03 (круг), k0–5 (кандидат)."""
import json,os,sys,re,numpy as np
from PIL import Image,ImageDraw
R=os.path.dirname(os.path.abspath(__file__))+'/../../';J=json.load(open('/tmp/sam/pkt.json'));O=R+'stadt/o/umriss/';os.makedirs(O,exist_ok=True)
X={}
for l in open(R+'tools/stadt/umriss.txt',encoding='utf8') if os.path.exists(R+'tools/stadt/umriss.txt') else []:
    l=l.strip()
    if l and l[0]!='#': a,b,c=l.split('|');X[(a,b)]=c
W,H=1280,722;I=json.load(open(O+'i.json')) if os.path.exists(O+'i.json') else {}
def sauber(m,u,v):
    import cv2
    n,L,S,_=cv2.connectedComponentsWithStats(m.astype('u1'),connectivity=8)
    if n<=2:return m
    x,y=min(W-1,int(u*W)),min(H-1,int(v*H));k=L[y,x]
    r=np.zeros_like(m)
    g=max(S[1:,4]) if n>1 else 0
    for i in range(1,n):
        if i==k or S[i,4]>.12*g:r|=L==i
    return r
def glatt(m):
    import cv2
    a=m.astype('u1')*255;r=max(2,min(7,int(np.sqrt(m.sum())/14)));e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1));a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,e)
    c,h=cv2.findContours(a,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);A=m.sum()
    for q,g in zip(c,h[0] if h is not None else []):
        if g[3]>=0 and cv2.contourArea(q)<.06*A:cv2.drawContours(a,[q],-1,255,-1)
    return cv2.GaussianBlur(a,(0,0),max(1,r*.45))>127
for k in sys.argv[1:] or list(J):
    f=f'/tmp/sam/c/{k}.npz'
    if not os.path.exists(f):continue
    z=np.load(f);M=np.unpackbits(z['m'],axis=-1)[...,:W].astype(bool);S,Q=z['s'],z['r'];P=J[k];E=[]
    for i,(u,v,n) in enumerate(P):
        A=M[i].mean((1,2));ok=[j for j in range(6) if A[j]>.00012 and A[j]<.13 and Q[i][j]<.22 and M[i][j][max(0,int(v*H)-6):int(v*H)+7,max(0,int(u*W)-6):int(u*W)+7].any()]
        w=lambda j:S[i][j]+.17*np.clip(np.log2(A[j]/.003),-4,2.6)-(.12 if j<3 and A[j]<.004 else 0)-(max(0,A[j]-.07)*9)
        ok.sort(key=lambda j:A[j]);b=max(ok,key=w) if ok else None;x=X.get((k,n))
        if x and x[0] in '+-' and b is not None:
            q=[b]
            for j in (ok[ok.index(b)+1:] if x[0]=='+' else ok[:ok.index(b)][::-1]):
                if (A[j]>A[q[-1]]*1.3 if x[0]=='+' else A[j]<A[q[-1]]/1.3):q.append(j)
            b=q[min(len(q)-1,abs(int(x)))]
        if x and x[0]=='k':b=int(x[1])
        if b is None or (x and x[0]=='r'):
            r=float(x[1:]) if x and x[0]=='r' else .022;im=Image.new('1',(W,H));ImageDraw.Draw(im).ellipse([u*W-r*W,v*H-r*W,u*W+r*W,v*H+r*W],fill=1);m=np.asarray(im)
        else:m=sauber(M[i][b],u,v)
        E.append((m.mean(),i+1,glatt(m)))
    a=np.zeros((H,W),'u1')
    for _,i,m in sorted(E,key=lambda e:-e[0]):a[m]=i
    Image.fromarray(a).save(O+k+'.png',optimize=True);I[k]=[[u,v] for u,v,_ in P]
    if len(sys.argv)<40:
        im=Image.open(R+f'stadt/o/{k}.webp').convert('RGB').resize((W,H));c=np.asarray(im).astype('f4')*.55;d=ImageDraw.Draw(im)
        for i in range(1,len(P)+1):
            m=a==i;C=np.array([(255,60,60),(60,255,60),(90,130,255),(255,255,60),(255,60,255),(60,255,255),(255,150,40),(170,90,255),(120,255,160),(255,120,160),(200,200,255),(255,220,160),(100,200,120),(255,255,255),(200,120,60)][(i-1)%15]);c[m]=c[m]*.75+C*.5
        im=Image.fromarray(np.clip(c,0,255).astype('u1'));d=ImageDraw.Draw(im)
        for i,(u,v,n) in enumerate(P):d.text((u*W+4,v*H-6),f'{i+1} {n[4:16] if n[:3] in("der","die","das") else n[:12]}',fill='white',stroke_width=2,stroke_fill='black')
        im.save(f'/tmp/sam/v_{k}.jpg',quality=80)
json.dump(I,open(O+'i.json','w'),separators=(',',':'));print(len(I),sum(os.path.getsize(O+f) for f in os.listdir(O))//1024,'K')
