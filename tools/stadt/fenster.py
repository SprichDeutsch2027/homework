import cv2,numpy as np
im=cv2.imread('/tmp/g/tram.png');h,w=im.shape[:2];v=im.max(2).astype(int);hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
P=[[(0,2),(20,2),(192,78),(194,158),(0,86)],[(0,128),(194,186),(192,440),(0,482)],[(254,120),(362,170),(362,222),(254,184)],[(252,196),(360,232),(358,352),(300,392),(248,398)],
   [(977,168),(1086,120),(1088,178),(977,222)],[(977,232),(1088,190),(1090,398),(980,392)],[(1148,70),(1340,8),(1340,96),(1150,152)],[(1146,176),(1340,118),(1340,474),(1160,430),(1148,400)]]
m=np.zeros((h,w),'u1')
for p in P:
    a=np.zeros((h,w),'u1');cv2.fillPoly(a,[np.array(p)],255);b=((v>62)&~((hsv[...,0]>16)&(hsv[...,0]<34)&(hsv[...,1]>110)&(hsv[...,2]>110))).astype('u1')*255&a
    b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((13,13),'u1'))&a
    y=((hsv[...,0]>16)&(hsv[...,0]<34)&(hsv[...,1]>110)&(hsv[...,2]>90)).astype('u1')*255;b[cv2.dilate(y,np.ones((3,3),'u1'))>0]=0
    b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((5,5),'u1'));m|=b
m=cv2.GaussianBlur(m,(3,3),0);cv2.imwrite('/tmp/rb/ort/tram_maske.png',cv2.resize(m,(1280,721)))
o=im.copy();o[m>128]=(0,0,255);cv2.imwrite('/tmp/rb/ort/tram_mv.jpg',cv2.addWeighted(im,.5,o,.5,0))
