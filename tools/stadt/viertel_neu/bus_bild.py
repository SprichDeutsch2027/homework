# Лист автобуса из трёх снимков (сбоку, спереди, сзади): фон срезан по контуру, арки пустые, левая сторона — без дверей, номера и табло свои. bus_bild.py <папка снимков> <куда.webp> <контур.json>
import sys,json,numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
Q,ZU,KO=sys.argv[1:4];SCH='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def lade(n,kiste):   # фон → ближайший цвет кузова; вернуть картинку и маску
    a=np.asarray(Image.open(f'{Q}/{n}.png').convert('RGB')).astype(int);x0,y0,x1,y1=kiste
    grau=(a.min(-1)>165)&((a.max(-1)-a.min(-1))<9);L,k=nd.label(grau);bg=L==L[300,40]
    bg=nd.binary_dilation(bg,iterations=2);i=nd.distance_transform_edt(bg,return_distances=False,return_indices=True);b=a[i[0],i[1]].astype('uint8');return b[y0:y1,x0:x1],~bg[y0:y1,x0:x1]
def tafel(im,k,t,f):   # янтарное табло
    d=ImageDraw.Draw(im);d.rectangle(k,fill=(9,10,11));h=k[3]-k[1];w=k[2]-k[0];g=Image.new('L',(max(8,w//f),max(6,h//f)));fs=g.height+1
    while fs>5 and ImageDraw.Draw(g).textlength(t,font=ImageFont.truetype(SCH,fs))>g.width-2:fs-=1
    ImageDraw.Draw(g).text((g.width/2,g.height/2),t,font=ImageFont.truetype(SCH,fs),fill=255,anchor='mm');m=np.asarray(g.resize((w,h),Image.NEAREST)).astype(float)/255
    if f>2:
        r=np.ones((h,w));r[::f]=.35;r[:,::f]=.35;m=m*r
    im.paste(Image.new('RGB',(w,h),(255,176,58)),(k[0],k[1]),Image.fromarray((m*255).astype('uint8')))
def nummer(im,k,t):
    w,h=(k[2]-k[0])*4,(k[3]-k[1])*4;p=Image.new('RGB',(w,h),(228,230,232));d=ImageDraw.Draw(p);d.rectangle((0,0,w//13,h),fill=(24,54,140));d.rectangle((0,0,w-1,h-1),outline=(20,20,22),width=4);f=ImageFont.truetype(SCH,int(h*.66));d.text((w*.54,h*.52),t,font=f,fill=(14,14,16),anchor='mm');im.paste(p.resize((w//4,h//4),Image.LANCZOS),(k[0],k[1]))
# бок: x 95…1275, y 262…575 (земля — y 601)
SX,SY,SW,SH=95,262,1180,313
b,m=lade('seite',(SX,SY,SX+SW,SY+SH));re=Image.fromarray(b)
d=ImageDraw.Draw(re);tafel(re,(932-SX,312-SY,1063-SX,334-SY),'10 Stadtpark',1)
# без зеркала: справа от носа — просто кузов
kont=[]
for y in range(SH):
    z=np.where(m[y])[0];kont.append([int(z.min()),int(z.max())] if len(z) else None)
li=re.copy()
for z0,z1 in((538,688),(1091,1237)):li.paste(re.crop((690-SX,288-SY,906-SX,SH)).resize((z1-z0,SY+SH-288),Image.LANCZOS),(z0-SX,288-SY))
li=li.transpose(Image.FLIP_LEFT_RIGHT);tafel(li,(SW-(1063-SX),312-SY,SW-(932-SX),334-SY),'10 Stadtpark',1)
al=np.ones((SH,SW))*255;Y,X=np.mgrid[0:SH,0:SW]
for x in(444,997):al[((X+SX-x)**2+(Y+SY-552)**2<59**2)&(Y+SY>440)]=0
# что горит ночью: салон за стеклом, табло, фары (альфа 200; арки — 0)
def glut(im,a,boxen,test):
    v=np.asarray(im.convert('RGB')).astype(int);m=np.zeros(v.shape[:2],bool)
    for x0,y0,x1,y1 in boxen:m[y0:y1,x0:x1]=True
    m&=test(v[...,0],v[...,1],v[...,2]);m=nd.binary_opening(nd.binary_closing(m,iterations=2),iterations=1);a=a.copy();a[m&(a>0)]=200;return a
hell_=lambda r,g,b:(r>105)&(r>b+8);amb=lambda r,g,b:(r>110)&(r>b+60);rot=lambda r,g,b:(r>175)&(r>g+70);wei=lambda r,g,b:(r>205)&(g>195)
def seiten(im,um):
    bo=[(25,84,975,176),(445,84,592,305),(1000,84,1140,305)];bo=bo[:1] if um else bo;bo=[(SW-c,b,SW-a_,d_) for a_,b,c,d_ in bo] if um else bo
    a=glut(im,al[:,::-1] if um else al,bo,hell_);ta=(SW-(1063-SX),312-SY,SW-(932-SX),334-SY) if um else (932-SX,312-SY,1063-SX,334-SY);a=glut(im,a,[ta],amb);return a
al_r,al_l=seiten(re,0),seiten(li,1)
A=Image.new('RGBA',(1024,1024),(0,0,0,255));H=272
def leg(im,a,x,y,w,h):q=im.convert('RGBA');a is not None and q.putalpha(Image.fromarray(a.astype('uint8')));A.paste(q.resize((w,h),Image.LANCZOS),(x,y))
leg(re,al_r,0,0,1024,H);leg(li,al_l,0,276,1024,H)
f,mf=lade('vorn',(272,440,1106,1390));f=Image.fromarray(f);tafel(f,(412-272,530-440,965-272,645-440),'10 Stadtpark',5);nummer(f,(592-272,1318-440,798-272,1366-440),'ST·BU 10');a_=np.ones((950,834))*255;a_=glut(f,a_,[(140,90,693,205)],amb);a_=glut(f,a_,[(10,700,170,820),(660,700,824,820)],wei);leg(f,a_,0,556,412,468)
h,mh=lade('hinten',(360,130,1015,850));h=Image.fromarray(h);tafel(h,(535-360,232-130,840-360,289-130),'10',4);nummer(h,(606-360,776-130,770-360,814-130),'ST·BU 10');a_=np.ones((720,655))*255;a_=glut(h,a_,[(175,100,480,160)],amb);a_=glut(h,a_,[(0,80,655,150),(0,430,80,620),(585,430,655,620)],rot);leg(h,a_,416,556,424,468)
# колесо; белое поле для крыши, зеркал и днища (цвет — у вершин)
w=Image.open(Q+'/seite.png').convert('RGB').crop((997-52,549-52,997+52,549+52)).resize((160,160),Image.LANCZOS);A.paste(w,(848,560));ImageDraw.Draw(A).rectangle((848,740,1000,900),fill=(255,255,255,255))
A.save(ZU,quality=86,method=6,exact=True);json.dump({'kont':kont,'SX':SX,'SY':SY,'SW':SW,'SH':SH},open(KO,'w'))
print([kont[i] for i in(0,10,20,30,60,90,150,230,300)])
