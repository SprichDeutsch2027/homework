# Движения Rocketbox → welt/l/b/<имя>.bin: заголовок JSON (кости, кадры, fps, скорость) + int16 кватернионы; петля сшита
import sys,json,struct,numpy as np;sys.path.insert(0,'/tmp/rb');import glb_lesen as c,os
os.makedirs('/tmp/wb/out/b',exist_ok=True)
def q_at(t,v,T):
    if len(v)<3: return np.repeat(v[:1],len(T),0)
    i=np.clip(np.searchsorted(t,T,side='right')-1,0,len(t)-2);f=((T-t[i])/(t[i+1]-t[i]))[:,None].clip(0,1);a,b=v[i],v[i+1]
    if v.shape[1]==4: b=np.where((a*b).sum(1,keepdims=True)<0,-b,b)
    r=a*(1-f)+b*f
    return r/np.linalg.norm(r,axis=1,keepdims=True) if v.shape[1]==4 else r
def pack(src,out,fps=15,t0=0,dur=None,loop=True):
    j,A=c.an(src);face=('Eye','Caninus','Cheek','eyebrow','Masseter','Mouth','lip','Lip','Tongue','Jaw','Nose','Nub','Foot steps','Footsteps','Motion','Expose')
    B=[n for (n,p) in A if p=='rotation' and n.startswith('Bip01') and not any(f in n for f in face)]
    end=max(v[0][-1] for v in A.values());s0=min(v[0][0] for v in A.values());dur=min(dur or 99,end-s0-t0)
    X=0.5 if loop and dur>4 else 0; dur-=X if dur+X>end-s0-t0 else 0
    n=max(2,round(dur*fps));T=s0+t0+np.arange(n)/fps
    if not loop or X==0: T=s0+t0+np.arange(n)*dur/n
    def get(k):
        t,v=A[k];r=q_at(t,v,T)
        if X:   # последние X секунд перетекают в кадры перед началом… конец смешан с продолжением до начала
            m=round(X*fps);e=q_at(t,v,np.minimum(T[-1]+1/fps+np.arange(m)/fps,end));w=((np.arange(m)+.5)/m)[:,None];h=r[:m].copy()
            if v.shape[1]==4: e=np.where((e*h).sum(1,keepdims=True)<0,-e,e)
            g=e*(1-w)+h*w
            r[:m]=g/np.linalg.norm(g,axis=1,keepdims=True) if v.shape[1]==4 else g
        return r
    P=get(('Bip01','translation')).astype(float)
    g0=0.
    if 'walk' in out or 'run' in out:   # путь вынуть: остаётся шаг на месте и скорость
        v=A[('Bip01','translation')];D=v[1][-1]-v[1][0];g0=float(np.hypot(D[0],D[2])/(v[0][-1]-v[0][0]));z=np.arange(n)/fps*D[2]/(v[0][-1]-v[0][0]);P[:,2]=P[:,2]-P[0,2]-z;P[:,0]-=P[0,0]
    Q=np.concatenate([get((b,'rotation'))[:,None] for b in B],1)
    head=json.dumps({'b':[b.replace('Bip01','').strip() for b in B],'n':n,'v':round(g0,3),'d':round(float(n/fps if X or loop is False else dur),4),'p':np.round(P,4).tolist()},separators=(',',':')).encode();head+=b' '*((4-len(head)%4)%4)
    open(f'/tmp/wb/out/b/{out}.bin','wb').write(struct.pack('<I',len(head))+head+np.round(Q*32767).astype('<i2').tobytes());print(out,n,round(g0,2),round(dur,2),os.path.getsize(f'/tmp/wb/out/b/{out}.bin')//1024,'K')
if __name__=='__main__':
    for a in sys.argv[1:]:
        s,o,*r=a.split('=');pack(s,o,*[eval(x) for x in r])
