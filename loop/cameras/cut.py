# exact robot shots: frame numbers in the 23.976 fps film
import cv2, os, json, numpy as np
F=24000/1001; cuts=[0.0417083,9.88487,19.5612,23.1898,33.3667,42.9179,62.1454,67.4841,73.8655]
k=[round(c*F) for c in cuts]; S=dict(A=(k[0],k[1]),B=(k[1],k[2]),C=(k[3],k[4]),D=(k[4],k[5]),E=(k[5],k[6]),F=(k[6],k[7]),G=(k[7],k[8]))
step=dict(A=4,B=3,C=4,D=4,E=6,F=2,G=4); json.dump(S,open('shots.json','w')); print(S,sum(b-a for a,b in S.values()))
cap=cv2.VideoCapture('loop.mp4'); n=0
for s in S: os.makedirs(f'fr/{s}',exist_ok=True)
while n<k[8]:
    ok,im=cap.read()
    if not ok: break
    for s,(a,b) in S.items():
        if a<=n<b and ((n-a)%step[s]==0 or n==b-1): cv2.imwrite(f'fr/{s}/{n-a:04d}.jpg',im,[1,95])
    n+=1
