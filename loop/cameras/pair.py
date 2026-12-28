"""python pair.py DIR S k,k,k [x0,y0,x1,y1] : film | ours, big"""
import cv2,sys,json,numpy as np
S=json.load(open('WORK/sync/shots.json')); d,s,ks=sys.argv[1:4]; c=cv2.VideoCapture('WORK/sync/loop.mp4'); T=[]; box=[int(v) for v in sys.argv[4].split(',')] if len(sys.argv)>4 else [0,0,1920,1080]; W=int(sys.argv[5]) if len(sys.argv)>5 else 800
for k in map(int,ks.split(',')):
    c.set(1,S[s][0]+k); f=c.read()[1]; o=cv2.resize(cv2.imread(f'WORK/sync/{d}/{s}_{k:04d}.png'),(1920,1080),interpolation=cv2.INTER_CUBIC); x0,y0,x1,y1=box; r=lambda im:cv2.resize(im[y0:y1,x0:x1],(W,int(W*(y1-y0)/(x1-x0))),interpolation=cv2.INTER_AREA); q=np.hstack([r(f),r(o)]); cv2.putText(q,str(k),(8,34),0,1,(0,0,255),2); T.append(q)
cv2.imwrite('WORK/sync/pair.jpg',np.vstack(T),[1,88])
