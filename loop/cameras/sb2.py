import cv2,sys,json,numpy as np
S=json.load(open('shots.json')); c=cv2.VideoCapture('loop.mp4'); R=[]
for x in sys.argv[2:]:
    s,f=x.split(':'); f=int(f); c.set(1,S[s][0]+f); r=c.read()[1]; o=cv2.imread(f'v4/{sys.argv[1]}/{s}_{f:04d}.jpg'); h=cv2.cvtColor(o,cv2.COLOR_BGR2HSV).astype(np.float32); h[...,1]*=.55; o=cv2.cvtColor(h.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2BGR); k=lambda im:cv2.resize(im,(900,506),interpolation=cv2.INTER_AREA if im.shape[1]>900 else cv2.INTER_CUBIC); R.append(np.hstack([k(r),k(o)]))
cv2.imwrite('sb.jpg',np.vstack(R),[1,88])
