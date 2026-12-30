#!/usr/bin/env python3
"""Ночь в комнатах: маски окон (/tmp/rb/fn2/ID.npz + r.json, строит fenster_nacht.py: OWLv2 + SAM2) → stadt/v/nacht.webp + nacht.json {o:{место:[номер, 1 — под открытым небом]}}.
Рамки: 0 окно, 1 стеклянная дверь, 2 световой люк, 3 небо; 4 зеркало, 5 потолок, 6 картина, 7 экран, 8 душ, 9 шкаф — мешают."""
import glob,os,json,re,sys,cv2,numpy as np
from PIL import Image
AUS=set('baustelle biergarten camping dachterrasse eisbahn flohmarkt fluss1 fluss2 fluss fussballplatz gasse gedenkpark hafen haltestelle hof kreuzung markt muell nordsee park platz recyclinghof safari schiff schloss schrebergarten see segeljacht skihotel stadion suedsee tankstelle ufer unfall wald weinberg windpark zoo cabrio bauernhof bruecke land berghuette bahnhof fasching gewaechshaus wetter paketshop zeche forsthaus kreuzgang'.split())
OHNE=set('brueckenacht raketenstart raumstation karte zug abteil tram taxi imbiss aquariumhalle'.split());W,H,K=192,108,15
HELL=dict(x.split(':') for x in 'flughafen:.62 gate:.62 fitness:.6 hallenbad:.55 druckerei:.42 autofabrik:.4 fotostudio:.55 boerse:.2'.split())   # большие стеклянные стены: всё очень светлое выше этой доли высоты
LICHT=set('atelier bibliothek boerse autofabrik plenarsaal werkstatt umkleide hallenbad druckerei makerspace oldtimer'.split())   # только здесь световые люки настоящие, в остальных — потолочные лампы
WEG={}   # место: номера рамок, которые убрать
D='/tmp/rb/fn2/';R=os.path.dirname(os.path.abspath(__file__))+'/../../stadt/';J=json.load(open(D+'r.json'))
if os.path.exists(R+'../tools/stadt/nacht.txt'):
    for l in open(R+'../tools/stadt/nacht.txt'):
        a=l.split()
        if a: WEG[a[0]]=a[1:]
def maske(n):
    B=J[n];M=np.load(D+n+'.npz')['m'].astype('f4')/255;im=np.asarray(Image.open(R+f'o/{n}_m.webp').convert('RGB').resize((256,256))).astype('f4')/255;l=im@np.array([.3,.6,.1],'f4');sat=im.max(2)-im.min(2);hell=((l>.78)&(sat<.16)).astype('f4');Y=np.arange(256)[:,None]/256;m=np.zeros((256,256),'f4');w=WEG.get(n,[]);nur=[int(x[1:]) for x in w if x[0]=='+'];ohne=[int(x) for x in w if x[0] not in '+#@'];RE=[[float(v) for v in x[1:].split(',')] for x in w if x[0]=='#']
    for i,b in enumerate(B):
        if i in ohne: continue
        a=M[i]>.5
        if a.sum()<20: continue
        if i not in nur:
            if b[4]>2 or b[5]<(.2 if b[4]==0 else .26) or l[a].mean()<.42 or a.mean()>.45: continue
            if any(c[4]>3 and c[5]>b[5]*.8 and (a&(M[j]>.5)).sum()>.6*a.sum() for j,c in enumerate(B)): continue
            if b[4]==2 and (b[5]<.35 or n not in LICHT): continue
        m=np.maximum(m,M[i]);x0,y0,x1,y1=[int(v*256) for v in b[:4]];m[y0:y1,x0:x1]=np.maximum(m[y0:y1,x0:x1],hell[y0:y1,x0:x1]) if l[a].mean()<.97 else m[y0:y1,x0:x1]
    for x0,y0,x1,y1 in RE: q=np.s_[int(y0*256):int(y1*256),int(x0*256):int(x1*256)];m[q]=np.maximum(m[q],(l[q]>.3).astype('f4'))
    for x in w:
        if x[0]=='@': cv2.fillPoly(m,[np.array([[float(v)*256 for v in q.split(',')] for q in x[1:].split(';')]).round().astype(int)],1.)
    if n in HELL: m=np.maximum(m,cv2.morphologyEx(hell*(Y<float(HELL[n])),cv2.MORPH_OPEN,np.ones((3,3))))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7)));c,_=cv2.findContours((m>.5).astype('u1'),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);f=np.zeros((256,256),'u1');cv2.drawContours(f,[q for q in c if cv2.contourArea(q)>25],-1,1,-1);return cv2.GaussianBlur(f.astype('f4'),(3,3),0)
if __name__=='__main__':
    L=[n for n in sorted(J) if not re.match(r'z\d',n) and n not in OHNE];A=Image.new('L',(W*K,H*-(-len(L)//K)));O={}
    for i,n in enumerate(L): A.paste(Image.fromarray((maske(n)*255).astype('u1')).resize((W,H),Image.BICUBIC),((i%K)*W,i//K*H));O[n]=[i,int(n in AUS)]
    A.save(R+'v/nacht.webp',quality=60);json.dump({'w':W,'h':H,'k':K,'o':O},open(R+'v/nacht.json','w'),separators=(',',':'));print(len(L),os.path.getsize(R+'v/nacht.webp')//1024,'K')
