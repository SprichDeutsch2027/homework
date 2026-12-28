#!/usr/bin/env python3
"""Окна транспорта: светлое ровное небо за стеклом → маска (там видна движущаяся лента). fenster2.py"""
import cv2,numpy as np,os,sys
R=os.path.dirname(os.path.abspath(__file__))+'/../../stadt/o/'
for n in('zug','schiff','taxi'):
    im=cv2.imread(f'/tmp/g/{n}.png');h,w=im.shape[:2];hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);b=((hsv[...,2]>206)&(hsv[...,1]<26)).astype('u1')*255;b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((5,5),'u1'));b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((7,7),'u1'));m=np.zeros((h,w),'u1')
    k,L,S,_=cv2.connectedComponentsWithStats(b)
    for i in range(1,k):
        x,y,bw,bh,a=S[i]
        if a<250: continue
        cx,cy=(x+bw/2)/w,(y+bh/2)/h
        if n=='zug' and ((.36<cx<.64 and cy<.34) or cy<.12 and .3<cx<.7): continue
        if n!='zug' and .4<cx<.6 or n=='taxi' and .33<cx<.67: continue
        if cy>.555 and bh/h<.12: continue
        if n=='zug' and cy>.5 and bh/h<.12: continue
        m[L==i]=255
    if n in('schiff','taxi'):   # вперёд смотрят другие окна: вставить спокойный дальний вид
        f=np.zeros((h,w),'u1');x0,x1,y0,y1=(.39,.62,.3,.46) if n=='schiff' else (.3,.7,.28,.52)
        for i in range(1,k):
            x,y,bw,bh,a=S[i];cx,cy=(x+bw/2)/w,(y+bh/2)/h
            if a>250 and x0<cx<x1 and y0<cy<y1 and not m[L==i].any(): f[L==i]=255
        f=cv2.dilate(f,np.ones((3,3),'u1'));X,Y,W_,H_=cv2.boundingRect(f);v=cv2.imread('/tmp/g/'+('ufer' if n=='schiff' else 'gasse')+'.png')
        if v is None: v=cv2.imread(R+('ufer' if n=='schiff' else 'gasse')+'.webp')
        vh,vw=v.shape[:2];ch=int(vw*.62*H_/W_);v=v[int(vh*.24):int(vh*.24)+ch,int(vw*.19):int(vw*.81)];v=cv2.GaussianBlur(cv2.resize(v,(W_,H_),interpolation=cv2.INTER_AREA),(3,3),0);v=cv2.addWeighted(v,.8,np.full_like(v,235),.2,0)
        q=cv2.GaussianBlur(f,(3,3),0)[Y:Y+H_,X:X+W_,None]/255.;im[Y:Y+H_,X:X+W_]=(im[Y:Y+H_,X:X+W_]*(1-q)+v*q).astype('u1');cv2.imwrite(f'/tmp/w3/out/{n}_neu.png',im)
    m=cv2.dilate(m,np.ones((3,3),'u1'));m=cv2.GaussianBlur(m,(3,3),0);cv2.imwrite(R+n+'_maske.png',cv2.resize(m,(1280,round(1280*h/w))));o=im.copy();o[m>128]=(0,0,255);cv2.imwrite(f'/tmp/w3/out/mk_{n}.jpg',cv2.resize(o,(670,378)))
