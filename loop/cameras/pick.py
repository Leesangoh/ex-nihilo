import numpy as np,cv2
from grid import load
def crop(s,n,x,y,w,h,k,out):
    im=cv2.imread(f'fr/{s}/{n:04d}.jpg')[y:y+h,x:x+w]; im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    for g in range(0,w,20): 
        c=(0,0,255) if (x+g)%100==0 else (0,200,255); cv2.line(im,(int(g*k),0),(int(g*k),int(h*k)),c,1); 
        if g%40==0: cv2.putText(im,str(x+g),(int(g*k)+2,12),0,.42,(255,0,255),1)
    for g in range(0,h,20):
        c=(0,0,255) if (y+g)%100==0 else (0,200,255); cv2.line(im,(0,int(g*k)),(int(w*k),int(g*k)),c,1); cv2.putText(im,str(y+g),(2,int(g*k)+12),0,.42,(255,0,255),1)
    cv2.imwrite(out,im)
