import cv2,sys,json,numpy as np
S=json.load(open('WORK/sync/shots.json')); d,s,ks=sys.argv[1:4]; c=cv2.VideoCapture('WORK/sync/loop.mp4'); T=[]; W=480
for k in map(int,ks.split(',')):
    c.set(1,S[s][0]+k); f=c.read()[1]; o=cv2.imread(f'{d}/{s}_{k:04d}.png')
    if o is None: continue
    r=lambda im:cv2.resize(im,(W,W*9//16),interpolation=cv2.INTER_AREA); q=np.hstack([r(f),r(o)]); cv2.putText(q,str(k),(6,28),0,.9,(0,0,255),2); T.append(q)
if len(T)%2: T.append(T[0]*0)
cv2.imwrite('ov2.jpg',np.vstack([np.hstack(T[i:i+2]) for i in range(0,len(T),2)]),[1,90])
