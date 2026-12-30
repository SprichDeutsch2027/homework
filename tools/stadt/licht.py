#!/usr/bin/env python3
"""Свет людей под фото: licht.py ID… — /tmp/rb/ort/ID.{json,png,webp} → stadt/o + sonne [x,y,z,цвет] по самым светлым местам картинки."""
import sys,json,cv2,numpy as np,shutil,os
R=os.path.dirname(os.path.abspath(__file__))+'/../../stadt/o/'
SCHNEE=set('markt eisbahn kreuzung platz haltestelle weihnacht brueckenacht schloss camping hof zoo recyclinghof'.split())
for ID in sys.argv[1:]:
    d=json.load(open(f'/tmp/rb/ort/{ID}.json'));im=cv2.resize(cv2.imread(f'/tmp/rb/ort/{ID}.webp'),(160,90),interpolation=cv2.INTER_AREA).astype('f4')/255
    L=im@np.array([.07,.72,.21],'f4');t=L[:60];m=t>=np.quantile(t,.93);u=np.nonzero(m)[1].mean()/160;c=im[:60][m].mean(0);c=c/c.max();c=.55+.45*c;f='#%02x%02x%02x'%tuple(int(x*255) for x in c[::-1])
    x=round(float(np.clip((u-.5)*9,-3,3)),1);x=x if abs(x)>.8 else (1.2 if x>=0 else -1.2);d['sonne']=[x,5,2.2,f]
    if ID in SCHNEE: d['schnee']=1
    if os.path.exists(R+ID+'_w.png'): d['wasser']=1
    cv2.imwrite(R+ID+'_k.webp',cv2.resize(cv2.imread(f'/tmp/rb/ort/{ID}_m.webp'),(280,158),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,76]);json.dump(d,open(R+ID+'.json','w'));[shutil.copy(f'/tmp/rb/ort/{ID}{s}',R+ID+s) for s in ('.png','.webp','_m.webp')];print(ID,round(u,2),d['sonne'],round(float(L.mean()),2))
