# старшие герои сюжета из моделей Rocketbox: седые волосы и лёгкие морщины в текстуре, другой цвет одежды. alt.py источник новое_имя оттенок_одежды(0–1 или -) [седина .0–1]
import json,struct,io,sys,colorsys,numpy as np
from PIL import Image,ImageFilter,ImageDraw
R='/home/claude/garden/stadt/p/'
src,neu,ton,grau=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]) if len(sys.argv)>4 else .9
ALT=sys.argv[5] if len(sys.argv)>5 else None   # готовая старая модель: одежда берётся из неё без перекраски
b=open(R+src+'.glb','rb').read();l=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+l]);bi=b[20+l+8:]
def lade(i):
    v=j['bufferViews'][j['images'][i]['bufferView']];o=v.get('byteOffset',0);return Image.open(io.BytesIO(bi[o:o+v['byteLength']]))
def haar(a,m):
    L=a.mean(2);bl=np.asarray(Image.fromarray(L.clip(0,255).astype('u1')).filter(ImageFilter.GaussianBlur(9)),float)
    s=(L-bl)*1.5+np.clip(bl*.9+112,0,205);g=np.stack([s*1.0,s*.985,s*.965],2);m=m[...,None]*grau;return a*(1-m)+g*m
def kopf(gross):
    im=gross.convert('RGB').resize((1024,1024));a=np.asarray(im,float);h,w,_=a.shape;L=a.mean(2);y,x=np.mgrid[0:h,0:w]
    m=(L<104).astype(float);m[(x>385*w/1024)&(x<640*w/1024)&(y>215*h/1024)&(y<460*h/1024)]=0   # глаза, ноздри, рот
    m[(x<365*w/1024)&(y>600*h/1024)]=0                                                          # зубы, глаз
    m[(y>470*h/1024)&(y<620*h/1024)&(x>120)&(x<900)]=0
    if 'female' not in src: m[y>470*h/1024]=0
    m=np.asarray(Image.fromarray((m*255).astype("u1")).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3)),float)/255
    m=np.asarray(Image.fromarray((m*255).astype('u1')).resize(gross.size,Image.BICUBIC),float)/255;a=np.asarray(gross.convert('RGB'),float);h,w,_=a.shape;a=haar(a,m)
    # морщины: лоб, уголки глаз, носогубные складки
    f=Image.new('L',(1024,1024),0);d=ImageDraw.Draw(f);cx=500
    for i,yy in enumerate((178,200,222)): d.arc([cx-95+i*6,yy-10,cx+95-i*6,yy+26],200,340,fill=120,width=2)
    for s in(-1,1):
        for k in(-14,0,13): d.line([cx+s*112,288+k*.4,cx+s*136,286+k*1.3],fill=130,width=2)
        d.line([cx+s*32,356,cx+s*52,384,cx+s*56,414],fill=170,width=4,joint='curve');d.line([cx+s*44,436,cx+s*50,462],fill=120,width=3)
        d.arc([cx+s*70-32,276,cx+s*70+32,318],25,155,fill=150,width=3)
    f=np.asarray(f.filter(ImageFilter.GaussianBlur(2.2)).resize((w,h)),float)[...,None]/255*.55
    return Image.fromarray((a*(1-f)+a*np.array([.62,.5,.45])*f).clip(0,255).astype('u1'))
def opaz(im):
    a=np.asarray(im.convert('RGBA'),float).copy();a[...,:3]=haar(a[...,:3],np.ones(a.shape[:2]));return Image.fromarray(a.clip(0,255).astype('u1'))
def koerper(im):
    if ton=='-': return None
    a=np.asarray(im.convert('RGB'),float);L=a.mean(2);S=a.max(2)-a.min(2);haut=(a[...,0]>a[...,2]*1.35)&(L>120);m=np.asarray(Image.fromarray(((~haut)*255).astype('u1')).filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.GaussianBlur(2)),float)[...,None]/255
    c=np.array(colorsys.hsv_to_rgb(float(ton),.42,1))*255;n=L[...,None]/255*c*1.5+8;return Image.fromarray((a*(1-m)+n*m).clip(0,255).astype('u1'))
E_={};AB={}
if ALT:
    b2=open(ALT,'rb').read();l2=struct.unpack('<I',b2[12:16])[0];j2=json.loads(b2[20:20+l2]);z2=b2[20+l2+8:]
    for q in j2['images']:
        v=j2['bufferViews'][q['bufferView']];o=v.get('byteOffset',0);AB[q['name']]=z2[o:o+v['byteLength']]
for i,im in enumerate(j['images']):
    n=im['name'];q=kopf(lade(i)) if 'head_color' in n else opaz(lade(i)) if 'opacity_color' in n else koerper(lade(i)) if 'body_color' in n else None
    if 'body_color' in n and n in AB: E_[im['bufferView']]=AB[n];continue
    if q:
        o=io.BytesIO();q.save(o,'WEBP',quality=84);E_[im['bufferView']]=o.getvalue()
aus=b'';
for i,v in enumerate(j['bufferViews']):
    ext=v.get('extensions',{}).get('EXT_meshopt_compression');t=ext or v
    if t.get('buffer',0)!=0: continue
    o=t.get('byteOffset',0);d=E_.get(i) or bi[o:o+t['byteLength']];aus+=b'\0'*(-len(aus)%8);t['byteOffset']=len(aus);t['byteLength']=len(d);aus+=d
j['buffers'][0]['byteLength']=len(aus);js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);aus+=b'\0'*(-len(aus)%4)
open(R+neu+'.glb','wb').write(struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(aus))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(aus),b'BIN\0')+aus);print(neu,len(js)+len(aus))
