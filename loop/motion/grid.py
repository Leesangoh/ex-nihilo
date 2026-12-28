import cv2,sys,json,numpy as np
S=json.load(open('WORK/sync/shots.json'))
def g(shot,ks,box,out,w=950,cols=2,st=100):
    c=cv2.VideoCapture('WORK/sync/loop.mp4'); T=[]; x0,y0,x1,y1=box; s=w/(x1-x0)
    for k in ks:
        c.set(1,S[shot][0]+k); f=c.read()[1]; f=np.clip((f/255.)**.6*255,0,255).astype(np.uint8); f=cv2.resize(f[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
        for v in range((x0//st+1)*st,x1,st): p=int((v-x0)*s); cv2.line(f,(p,0),(p,f.shape[0]),(0,200,255),1); cv2.putText(f,str(v),(p+2,12),0,.42,(0,0,255),1)
        for v in range((y0//st+1)*st,y1,st): p=int((v-y0)*s); cv2.line(f,(0,p),(f.shape[1],p),(0,200,255),1); cv2.putText(f,str(v),(2,p-2),0,.42,(0,0,255),1)
        cv2.putText(f,'k%d'%k,(w-90,30),0,.9,(255,0,255),2); T.append(f)
    while len(T)%cols: T.append(T[0]*0)
    cv2.imwrite(out,np.vstack([np.hstack(T[i:i+cols]) for i in range(0,len(T),cols)]))
if __name__=='__main__': g(sys.argv[1],[int(v) for v in sys.argv[2].split(',')],[int(v) for v in sys.argv[3].split(',')],sys.argv[4])
