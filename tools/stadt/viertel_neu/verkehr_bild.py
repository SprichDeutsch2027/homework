# Картинки машины: цвет (auto_f) и маска (auto_m: R краска, G стекло, B свет) из hatchback.png (Open Robotics, CC0); номера нарисованы свои, вымышленные. verkehr_bild.py <png> <куда>
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
a=Image.open(sys.argv[1]);A=np.asarray(a).astype(float)/255;Y,X=np.mgrid[0:1024,0:1024];al=A[...,3];g=A[...,:3].mean(-1);rgb=A[...,:3].copy()
def poly(*p):
    m=Image.new('L',(1024,1024));ImageDraw.Draw(m).polygon(p,fill=255);return np.asarray(m)>0
frei=al<.5
seite=frei&(X>228)&(X<362)&(Y>118)&(Y<750);front=frei&(X>325)&(X<524)&(Y>535)&(Y<816)
rot=(rgb[...,0]>rgb[...,1]*1.5)&(rgb[...,0]>.2)&(X>900)&(Y>690)&(Y<890)
rl=poly((912,700),(955,700),(960,775),(1016,790),(1016,815),(980,872),(918,888),(938,828),(925,815));heck=frei&(X>=758)&(X<930)&(Y>690)&(Y<830)&~rl
glas=seite|front|heck
def innen(m,n):return np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MinFilter(n)))>127
# середина кузова (зеркальный шов) — не край стекла
def innen2(m,n,ax):
    w=m.copy();w|=np.roll(m,14,1) if ax else np.roll(m,-14,1);return innen(w,n)&m
sch=innen(seite,9)|innen2(front,13,1)|innen2(heck,11,0)
sch&=~(seite&(g<.42))                                   # стойки между окнами — чёрные
F=rgb.copy();F[glas]=(.018,.018,.02)
v=np.clip((X-240)/110,0,1);w=np.clip((Y-560)/240,0,1);w3=np.clip((Y-700)/125,0,1)
for m,k in((seite&sch,.6+.5*v),(front&sch,.55+.6*w),(heck&sch,.8+.4*(1-w3))):
    for c,q in enumerate((.030,.036,.043)):F[...,c][m]=(q*k)[m]
# в салоне угадываются спинки и подголовники
def weich(m,r):return np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)))/255
im=Image.new('L',(1024,1024));d=ImageDraw.Draw(im)
for y in(300,520):d.rounded_rectangle((258,y,302,y+46),14,fill=255);d.rounded_rectangle((296,y+8,326,y+36),12,fill=255)
d.rounded_rectangle((420,585,475,625),16,fill=255);d.rounded_rectangle((800,745,850,770),10,fill=255)
s=weich(np.asarray(im)>0,3)
for c,q in enumerate((.012,.012,.013)):F[...,c]=np.where(sch,F[...,c]*(1-s)+q*s*.9,F[...,c])
# краска: рисунок света мягче, линии дверей остаются
lack=al>.5;F[lack]=np.clip(.30+.74*g[lack],0,1)[:,None]
for y0,y1 in((452,494),(178,220)):   # ручки дверей: тень и сама ручка
    t=Image.new('L',(1024,1024));ImageDraw.Draw(t).rounded_rectangle((196,y0-3,213,y1+3),7,fill=255);t=weich(np.asarray(t)>0,1.6)[...,None];F=F*(1-t*.38);t=Image.new('L',(1024,1024));ImageDraw.Draw(t).rounded_rectangle((203,y0,210,y1),3,fill=255);t=weich(np.asarray(t)>0,.7)[...,None];F=F*(1-t)+.92*t
# бампер снизу и решётка — тёмный пластик
nr=frei&~glas&~rot&~rl;F[nr]*=.62
kopf=poly((268,850),(300,890),(340,935),(400,955),(400,985),(340,984),(300,950),(270,905))&frei;F[kopf]=np.clip(rgb[kopf]*1.05,0,1);F[rl]=np.where(rot[rl][:,None],rgb[rl]*(.62,.35,.35),rgb[rl])
unter=(X>=522)&(X<760);F[unter]=rgb[unter]*.35
licht=(kopf&(g>.33)&(X>286)&(X<356)&(Y>890))*1.;licht=np.maximum(licht,(rot&rl&(rgb[...,0]>.45))*1.)
M=np.stack([weich(lack,.8),weich(sch,.8),weich(licht>0,1.5)],-1)
# номера: три вымышленных, лежат на боку на месте днища
N=Image.new('RGB',(720,234))
for i,t in enumerate(('ST·UF 10','ST·AD 24','ST·DE 77')):
    p=Image.new('RGB',(720,78),(16,16,18));q=ImageDraw.Draw(p);x1=26+int(78*4.6)*2-26;q.rounded_rectangle((3,3,717,75),9,fill=(226,228,230));q.rounded_rectangle((3,3,44,75),9,fill=(24,54,140));q.rectangle((30,3,44,75),fill=(24,54,140));q.text((24,56),'D',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26),fill=(240,240,240),anchor='mm')
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',70);b=q.textbbox((0,0),t,font=f);z=Image.new('L',(b[2]-b[0]+4,b[3]-b[1]+4));ImageDraw.Draw(z).text((2-b[0],2-b[1]),t,font=f,fill=255);z=z.resize((630,54));p.paste(Image.new('RGB',z.size,(14,14,16)),(66,12),z);N.paste(p,(0,i*78))
N=N.rotate(90,expand=True);B=Image.fromarray((np.clip(F,0,1)*255).astype('uint8'));B.paste(N,(524,150));m=(M*255).astype('uint8');m[150:870,524:758]=0
B.resize((512,512),Image.LANCZOS).save(sys.argv[2]+'/auto_f.webp',quality=90,method=6);Image.fromarray(m).resize((512,512),Image.LANCZOS).save(sys.argv[2]+'/auto_m.webp',lossless=True,method=6)   # без потерь: иначе краска протекает на стекло
