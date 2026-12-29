#!/usr/bin/env python3
"""Предметы, которые можно брать и ставить: листы 4×2 на зелёном фоне (Gemini) → stadt/d/dinge.webp (атлас RGBA 6×4 по 384), dinge_t.webp (рельеф), dinge.json.
dinge.py лист1.png лист2.png лист3.png — порядок предметов в L. Поля: имя, de, en, uk, ru, ширина м, глубина м, где середина опоры (доля высоты снизу), вес 1–3, куда можно (t — стол, полка, подоконник, кровать; b — пол), язык en мн.ч."""
import sys,cv2,numpy as np,json,os,onnxruntime as o
R=os.path.dirname(os.path.abspath(__file__))+'/../../stadt/d/'
L=[l.split('|') for l in '''lampe|die Lampe|the lamp|лампа|лампа|.27|.17|.05|2|tb
tasse|die Tasse|the cup|чашка|чашка|.2|.17|.24|1|tb
buch|das Buch|the book|книга|книга|.28|.2|.34|1|tb
wecker|der Wecker|the alarm clock|будильник|будильник|.18|.09|.05|1|tb
teddy|der Teddybär|the teddy bear|ведмедик|медвежонок|.32|.24|.12|1|tb
vase|die Vase|the vase|ваза|ваза|.19|.17|.08|1|tb
kamera|die Kamera|the camera|фотоапарат|фотоаппарат|.2|.1|.06|1|tb
foto|das Foto|the photo|фото|фото|.2|.12|.07|1|tb
teekanne|die Teekanne|the teapot|чайник для заварки|заварочный чайник|.29|.16|.08|1|tb
radio|das Radio|the radio|радіо|радио|.34|.19|.12|2|tb
kerze|die Kerze|the candle|свічка|свеча|.19|.15|.12|1|tb
hut|der Hut|the hat|капелюх|шляпа|.32|.28|.3|1|tb
geschenk|das Geschenk|the present|подарунок|подарок|.27|.26|.2|1|tb
rucksack|der Rucksack|the backpack|рюкзак|рюкзак|.4|.24|.08|2|tb
katze|die Katze|the cat|кішка|кошка|.33|.3|.09|2|tb
gitarre|die Gitarre|the guitar|гітара|гитара|.4|.24|.05|2|b
sessel|der Sessel|the armchair|крісло|кресло|.86|.72|.17|3|b
stuhl|der Stuhl|the chair|стілець|стул|.5|.46|.16|3|b
stehlampe|die Stehlampe|the floor lamp|торшер|торшер|.46|.3|.03|3|b
koffer|der Koffer|the suitcase|валіза|чемодан|.62|.24|.09|2|tb
stiefel|die Stiefel|the boots|чоботи|сапоги|.42|.3|.16|1|b
kissen|das Kissen|the pillow|подушка|подушка|.44|.2|.07|1|tb
korb|der Korb|the basket|кошик|корзина|.28|.24|.2|1|tb
buecher|die Bücher|the books|книжки|книги|.3|.22|.28|2|tb'''.split('\n')]
Z=384;S=6;esr=o.InferenceSession('/tmp/rb/ml/esr2.onnx');da=o.InferenceSession('/tmp/rb/ml/da2s.onnx')
def gross(im):
    h,w=im.shape[:2];P=64;B=6;st=P-2*B;big=np.zeros((h*2,w*2,3),'f4');q=cv2.copyMakeBorder(im,B,P,B,P,cv2.BORDER_REFLECT)[:,:,::-1].astype('f4')/255
    for y in range(0,h,st):
        for x in range(0,w,st):
            r=esr.run(None,{'input':q[y:y+P,x:x+P].transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[2*B:2*(P-B),2*B:2*(P-B)];hh,ww=min(2*st,2*h-2*y),min(2*st,2*w-2*x);big[2*y:2*y+hh,2*x:2*x+ww]=r[:hh,:ww]
    return (np.clip(big,0,1)[:,:,::-1]*255).astype('u1')
A=np.zeros((Z*4,Z*S,4),'u1');D=np.zeros((Z,Z*S//4),'u1');J=[]
for i,(n,*r) in enumerate(L):
    im=cv2.imread(sys.argv[1+i//8]);H,W=im.shape[:2];k=i%8;y0,x0=(k//4)*H//2,(k%4)*W//4;c=im[y0:y0+H//2,x0:x0+W//4].copy()
    # предмет может выйти за свою клетку: берём с запасом и оставляем только связную часть с центром в клетке
    m=40;ya,yb,xa,xb=max(0,y0-m),min(H,y0+H//2+m),max(0,x0-m),min(W,x0+W//4+m);c=im[ya:yb,xa:xb];f=c.astype('f4')
    bg=np.median(im[:12].reshape(-1,3),0);g=f[...,1]-np.maximum(f[...,0],f[...,2]);g0=float(bg[1]-max(bg[0],bg[2]));al=np.clip(1-(g-.06*g0)/(.62*g0),0,1)
    if n=='vase': al[:530-ya]=0      # сухие цветы на зелёном не вырезаются чисто — оставляем саму вазу
    # тени на фоне нет, но край темнее: чуть сжать
    mk=(al>.5).astype('u1');nl,lb,st,ce=cv2.connectedComponentsWithStats(mk,connectivity=8);keep=np.zeros_like(mk)
    big=max(range(1,nl),key=lambda q:st[q,4]*(1 if abs(ce[q][0]+xa-(x0+W/8))<W/8 and abs(ce[q][1]+ya-(y0+H/4))<H/4 else 0))
    bx=st[big]
    for q in range(1,nl):
        s=st[q]
        if q==big or(s[4]>3 and s[0]>=bx[0]-30 and s[0]+s[2]<=bx[0]+bx[2]+30 and s[1]>=bx[1]-60 and s[1]+s[3]<=bx[1]+bx[3]+6 and abs(ce[q][0]+xa-(x0+W/8))<W/8 and abs(ce[q][1]+ya-(y0+H/4))<H/4+10): keep[lb==q]=1
    al*=cv2.dilate(keep,np.ones((5,5),'u1'));ys,xs=np.nonzero(al>.12);ya2,yb2,xa2,xb2=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    # зелёный отсвет долой
    mx=np.maximum(f[...,0],f[...,2]);f[...,1]=np.where(f[...,1]>mx,mx,f[...,1])
    # цвет под краем — из предмета, чтобы не было каймы
    hart=cv2.erode((al>.93).astype('u1'),np.ones((3,3),'u1'));fu=cv2.inpaint(f.astype('u1'),(1-hart)*(cv2.dilate(hart,np.ones((13,13),'u1'))),4,cv2.INPAINT_TELEA);f=np.where(hart[...,None]>0,f,fu)
    c=f[ya2:yb2,xa2:xb2].astype('u1');a=al[ya2:yb2,xa2:xb2];h,w=c.shape[:2]
    G=gross(c);G[...,1]=np.minimum(G[...,1],np.maximum(G[...,0],G[...,2]));a2=cv2.resize(a,(w*2,h*2),interpolation=cv2.INTER_CUBIC);a2=np.clip((a2-.42)/.5,0,1)
    k_=min((Z-12)/(2*w),(Z-12)/(2*h),1);nw,nh=round(2*w*k_),round(2*h*k_);G=cv2.resize(G,(nw,nh),interpolation=cv2.INTER_AREA);a2=cv2.resize(a2,(nw,nh),interpolation=cv2.INTER_AREA)
    # рельеф предмета
    B=np.full((nh+80,nw+80,3),188,'f4');B[40:40+nh,40:40+nw]=G*a2[...,None]+188*(1-a2[...,None]);x=cv2.resize(B[:,:,::-1]/255,(518,518),interpolation=cv2.INTER_AREA);x=((x-[.485,.456,.406])/[.229,.224,.225]).astype('f4').transpose(2,0,1)[None];d=da.run(None,{'pixel_values':x})[0][0];d=cv2.resize(d,(nw+80,nh+80))[40:40+nh,40:40+nw]
    ma=a2>.9;lo,hi=np.percentile(d[ma],[4,98]);d=np.clip((d-lo)/(hi-lo+1e-6),0,1);d[a2<.5]=0;dd=cv2.inpaint((d*255).astype('u1'),(a2<.6).astype('u1'),5,cv2.INPAINT_TELEA) if nw>8 else d
    dd=cv2.GaussianBlur(dd,(0,0),3)
    cx,cy=(i%S)*Z,(i//S)*Z;ox,oy=cx+(Z-nw)//2,cy+Z-6-nh;A[oy:oy+nh,ox:ox+nw,:3]=G;A[oy:oy+nh,ox:ox+nw,3]=(a2*255).astype('u1')
    # цвет вокруг — чтобы уменьшенные уровни не темнели по краю
    ce_=A[cy:cy+Z,cx:cx+Z];m0=(ce_[...,3]<8).astype('u1');ce_[...,:3]=cv2.inpaint(ce_[...,:3].copy(),m0*cv2.dilate(1-m0,np.ones((9,9),'u1')),3,cv2.INPAINT_TELEA)
    t=np.zeros((Z,Z),'u1');t[oy-cy:oy-cy+nh,ox-cx:ox-cx+nw]=dd;D[(i//S)*Z//4:(i//S+1)*Z//4,(i%S)*Z//4:(i%S+1)*Z//4]=cv2.resize(t,(Z//4,Z//4),interpolation=cv2.INTER_AREA)
    J.append({'n':n,'de':r[0],'en':r[1],'uk':r[2],'ru':r[3],'b':float(r[4]),'h':round(float(r[4])*nh/nw,3),'t':float(r[5]),'fu':float(r[6]),'g':int(r[7]),'wo':r[8],'uv':[round(ox/(Z*S),5),round(oy/(Z*4),5),round(nw/(Z*S),5),round(nh/(Z*4),5)]});print(n,(nw,nh),J[-1]['h'])
cv2.imwrite(R+'dinge.webp',A,[cv2.IMWRITE_WEBP_QUALITY,90]);cv2.imwrite(R+'dinge_t.png',D);json.dump(J,open(R+'dinge.json','w'),ensure_ascii=False,separators=(',',':'))
