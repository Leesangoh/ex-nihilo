import cv2,sys,numpy as np
s,f=sys.argv[1],int(sys.argv[2]); import json
a=json.load(open('shots.json'))[s][0]; c=cv2.VideoCapture('loop.mp4'); c.set(cv2.CAP_PROP_POS_FRAMES,a+f); r=c.read()[1]; o=cv2.imread(f'v4/out/{s}_{f:04d}.jpg'); h=cv2.cvtColor(o,cv2.COLOR_BGR2HSV).astype(np.float32); h[...,1]*=.55; o=cv2.cvtColor(h.clip(0,255).astype(np.uint8),cv2.COLOR_HSV2BGR)
W=950; k=lambda im: cv2.resize(im,(W,W*9//16),interpolation=cv2.INTER_AREA if im.shape[1]>W else cv2.INTER_CUBIC); cv2.imwrite(f's_{s}{f}.jpg',np.hstack([k(r),k(o)]))
