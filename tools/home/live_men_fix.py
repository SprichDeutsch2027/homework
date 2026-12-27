import cv2,numpy as np,re,json
O="img/markt/"; I=json.load(open("/tmp/men.json"))
for i,f in enumerate(I):
    x,y,W,H=f["b"]; p=cv2.imread(f"{O}m{i}_p.webp",-1); t=max(0,int(640*.335)-y)
    if t: # верх шарфа с фонарём был снят с человека в очках: берём лицо без оправы
        a=p[:t,3*W:4*W].astype(float); b=p[:t,2*W:3*W].astype(float); w=np.ones((t,1,1)); w[-6:,0,0]=np.linspace(1,0,6)[:t][-6:]; p[:t,3*W:4*W]=(b*w+a*(1-w)).astype(np.uint8)
        cv2.imwrite(f"{O}m{i}_p.webp",p,[cv2.IMWRITE_WEBP_QUALITY,88])
    k=cv2.imread(f"{O}m{i}_k.webp",-1); al=cv2.imread(f"{O}m{i}.webp",-1)[...,3]
    e=(cv2.erode(al,np.ones((3,3)))<250)
    for c,n in((1,7),(2,5)):
        d=cv2.dilate(k[...,c],np.ones((n,n)))
        oth=k[...,3-c]<40
        k[...,c]=np.where(e&oth,np.maximum(k[...,c],d),k[...,c])
    cv2.imwrite(f"{O}m{i}_k.webp",k,[cv2.IMWRITE_WEBP_QUALITY,90]); print(i,t)
