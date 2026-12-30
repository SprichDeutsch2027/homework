import torch,numpy as np,json,os,glob,time
from PIL import Image,ImageFilter
from transformers import Sam2Model,Owlv2Processor,Owlv2ForObjectDetection
M='google/owlv2-base-patch16-ensemble';pr=Owlv2Processor.from_pretrained(M);mo=Owlv2ForObjectDetection.from_pretrained(M).eval()
S=Sam2Model.from_pretrained("facebook/sam2.1-hiera-base-plus",local_files_only=True).eval()
G='/home/claude/garden/stadt/o/';OUT='/tmp/rb/fn2/';os.makedirs(OUT,exist_ok=True);R=json.load(open(OUT+'r.json')) if os.path.exists(OUT+'r.json') else {}
L=sorted(f[len(G):-5] for f in glob.glob(G+'*.json') if os.path.exists(f[:-5]+'_m.webp'))
for k,n in enumerate(L):
    if n in R: continue
    t=time.time();im=Image.open(G+n+'_m.webp').convert('RGB');W,H=im.size
    i=pr(text=[['a photo of a window with daylight','a photo of a glass door','a photo of a skylight','a photo of a sky','a photo of a mirror','a photo of a ceiling','a photo of a picture on the wall','a photo of a screen','a photo of a shower cabin','a photo of a cabinet']],images=im,return_tensors='pt')
    with torch.inference_mode(): o=mo(**i)
    s=max(W,H);r=pr.post_process_grounded_object_detection(o,threshold=.16,target_sizes=torch.tensor([[s,s]]))[0];B=[]
    for sc,l,b in sorted(zip(r['scores'].tolist(),r['labels'].tolist(),r['boxes'].tolist()),reverse=True):
        x0,y0,x1,y1=[max(0,min(1,v/q)) for v,q in zip(b,(W,H,W,H))]
        if x1-x0<.015 or y1-y0<.03: continue
        a=(x1-x0)*(y1-y0)
        if any((lambda ix,iy:ix>0 and iy>0 and ix*iy/min(a,(q[2]-q[0])*(q[3]-q[1]))>.75)(min(x1,q[2])-max(x0,q[0]),min(y1,q[3])-max(y0,q[1])) for q in B): continue
        B.append([x0,y0,x1,y1,l,round(sc,2)])
        if len(B)>13: break
    M_=np.zeros((0,256,256),'u1')
    if B:
        x=np.asarray(im.resize((1024,1024),Image.BICUBIC)).astype('f4')/255;x=(x-[.485,.456,.406])/[.229,.224,.225]
        with torch.inference_mode():
            e=S.get_image_embeddings(torch.tensor(x,dtype=torch.float32).permute(2,0,1)[None]);o=S(image_embeddings=e,input_boxes=torch.tensor([[[q[0]*1024,q[1]*1024,q[2]*1024,q[3]*1024] for q in B]],dtype=torch.float32),multimask_output=False)
        M_=(255/(1+np.exp(-o.pred_masks[0,:,0].numpy()))).astype('u1')
    np.savez_compressed(OUT+n+'.npz',m=M_);R[n]=[[round(v,3) for v in q] for q in B];json.dump(R,open(OUT+'r.json','w'));print(k,len(L),n,len(B),round(time.time()-t),flush=True)
print('ENDE')
