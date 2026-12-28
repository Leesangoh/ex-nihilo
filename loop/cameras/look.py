import cv2,sys,json,numpy as np
s,a,b,n,x,y,w,h=sys.argv[1],*map(int,sys.argv[2:9]); k=json.load(open('shots.json'))[s][0]; c=cv2.VideoCapture('loop.mp4'); T=[]
for f in np.linspace(a,b,n).astype(int):
    c.set(1,k+f); im=c.read()[1][y:y+h,x:x+w]; im=cv2.resize(im,(470,470*h//w),interpolation=cv2.INTER_AREA); im[:26,:70]=0; cv2.putText(im,str(f),(5,20),0,.65,(0,255,255),2); T.append(im)
R=[np.hstack(T[i:i+4]) for i in range(0,n,4)]; cv2.imwrite('look.jpg',np.vstack(R))
