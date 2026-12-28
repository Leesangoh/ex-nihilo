import cv2,json,numpy as np,sys
import types,torch
tv=types.ModuleType('torchvision'); tv.__version__='0.29.2'; tv.ops=types.ModuleType('torchvision.ops')
def nms(b,s,t):
    o=torch.argsort(s,descending=True); keep=[]; a=(b[:,2]-b[:,0])*(b[:,3]-b[:,1])
    while len(o):
        i=o[0]; keep.append(i); o=o[1:]
        if not len(o): break
        w=(torch.minimum(b[i,2:],b[o,2:])-torch.maximum(b[i,:2],b[o,:2])).clamp(min=0); n=w[:,0]*w[:,1]; o=o[n/(a[i]+a[o]-n)<=t]
    return torch.stack(keep) if keep else torch.zeros(0,dtype=torch.long)
tv.ops.nms=nms; sys.modules['torchvision']=tv; sys.modules['torchvision.ops']=tv.ops
from ultralytics import YOLO
m=YOLO('yolo11x-pose.pt'); S=json.load(open('WORK/sync/shots.json')); c=cv2.VideoCapture('WORK/sync/loop.mp4')
for s in sys.argv[1]:
    a,b=S[s]; c.set(1,a); out={}
    for k in range(b-a):
        im=c.read()[1]
        if k%2 and k!=b-a-1: continue
        r=m(im,imgsz=1280,conf=.2,iou=.75,verbose=False)[0]; out[k]=[dict(box=x.tolist(),conf=float(cf),k=kp.tolist()) for x,cf,kp in zip(r.boxes.xyxy.numpy().round(1),r.boxes.conf.numpy(),r.keypoints.data.numpy().round(2))]
    json.dump(out,open(f'det_{s}.json','w')); print(s,len(out),flush=True)
