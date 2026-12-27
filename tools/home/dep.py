import cv2,numpy as np,sys,onnxruntime as ort
def depth(im):
    s=ort.InferenceSession("/tmp/dep/depth_anything_vits14.onnx"); i=s.get_inputs()[0]; x=cv2.resize(im,(518,518))[...,::-1].astype(np.float32)/255; x=(x-[.485,.456,.406])/[.229,.224,.225]; d=s.run(None,{i.name:x.transpose(2,0,1)[None].astype(np.float32)})[0].squeeze(); d=(d-d.min())/(d.max()-d.min()); return cv2.resize(d.astype(np.float32),im.shape[1::-1],interpolation=cv2.INTER_CUBIC).clip(0,1)
