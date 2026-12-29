import torch,numpy as np,json,os,time
from PIL import Image
from transformers import Sam2Model
M=Sam2Model.from_pretrained("facebook/sam2.1-hiera-base-plus",local_files_only=True).eval();G='/home/claude/garden/stadt/o/';J=json.load(open('/tmp/sam/pkt.json'))
def lauf(im,P):
    x=np.asarray(im.resize((1024,1024),Image.BICUBIC)).astype('f4')/255;x=(x-[.485,.456,.406])/[.229,.224,.225]
    with torch.inference_mode():
        e=M.get_image_embeddings(torch.tensor(x,dtype=torch.float32).permute(2,0,1)[None])
        o=M(image_embeddings=e,input_points=torch.tensor([[[[a*1024,b*1024]] for a,b in P]],dtype=torch.float32),input_labels=torch.ones(1,len(P),1,dtype=torch.long),multimask_output=True)
    return o.pred_masks[0].numpy(),o.iou_scores[0].numpy()
W,H=1280,722
def hoch(m,box):
    x0,y0,x1,y1=box;w,h=x1-x0,y1-y0;a=np.asarray(Image.fromarray(m.astype('f4')).resize((w,h),Image.BICUBIC));r=np.zeros((H,W),bool);r[y0:y1,x0:x1]=a>0;return r
for n,(k,P) in enumerate(J.items()):
    if os.path.exists(f'/tmp/sam/c/{k}.npz') or not os.path.exists(G+k+'.webp'):continue
    t=time.time();im=Image.open(G+k+'.webp').convert('RGB');iw,ih=im.size;m,s=lauf(im,[(u,v) for u,v,_ in P]);K=[[(s[i][j],hoch(m[i][j],(0,0,W,H)),0) for j in range(3)] for i in range(len(P))]
    tw,th=520,430;T={}
    for i,(u,v,_) in enumerate(P):
        x=min([0,380,760],key=lambda x:abs(x+tw/2-u*W));y=min([0,H-th],key=lambda y:abs(y+th/2-v*H));T.setdefault((x,y),[]).append(i)
    for (x,y),L in T.items():
        c=im.crop((round(x/W*iw),round(y/H*ih),round((x+tw)/W*iw),round((y+th)/H*ih)));m,s=lauf(c,[((P[i][0]*W-x)/tw,(P[i][1]*H-y)/th) for i in L])
        for q,i in enumerate(L):
            for j in range(3):
                b=m[q][j]>0;rand=max(b[0].mean() if y>0 else 0,b[-1].mean() if y+th<H else 0,b[:,0].mean() if x>0 else 0,b[:,-1].mean() if x+tw<W else 0);K[i].append((s[q][j],hoch(m[q][j],(x,y,x+tw,y+th)),float(rand)))
    np.savez_compressed(f'/tmp/sam/c/{k}.npz',m=np.packbits(np.array([[c[1] for c in k_] for k_ in K]),axis=-1),s=np.array([[c[0] for c in k_] for k_ in K]),r=np.array([[c[2] for c in k_] for k_ in K]));print(n,k,round(time.time()-t),flush=True)
print('ENDE')
