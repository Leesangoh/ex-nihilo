import cv2,json,numpy as np,subprocess
J=json.load(open('cams_all.json')); S=json.load(open('shots.json')); PX,PY=J['obj']['PX'],J['obj']['PY']; K=.9/.914; L,W=1.565*K,.721*K
B=[]
for r in range(24):
    for n in range(17):
        x,y=r*PX,-n*PY; c=lambda a,b,z:(x+a*W,y+b*L,z); T=[c(0,0,.9),c(1,0,.9),c(1,1,.9),c(0,1,.9)]; G=[(p[0],p[1],0) for p in T]; B+=[(T[i],T[(i+1)%4]) for i in range(4)]+[(T[i],G[i]) for i in range(4)]
B=np.array(B); cap=cv2.VideoCapture('loop.mp4'); order='ABCDEFG'; out=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 960x540 -r 24000/1001 -i - -c:v libx264 -crf 20 -pix_fmt yuv420p wire.mp4'.split(),stdin=subprocess.PIPE); FAR=dict(A=30,B=30,C=16,D=22,E=30,F=26,G=16)
for s in order:
    a,b=S[s]; cap.set(cv2.CAP_PROP_POS_FRAMES,a); cam=J['cams'][s]; f=cam['f']/2; k1=cam['k1']
    for i in range(b-a):
        im=cv2.resize(cap.read()[1],(960,540),interpolation=cv2.INTER_AREA); R=np.array(cam['R'][i]); c=np.array(cam['c'][i]); p=(B.reshape(-1,3)-c)@R.T; p=p.reshape(-1,2,3)
        for u,v in p:
            if max(u[2],v[2])<.3 or min(u[2],v[2])>FAR[s]: continue
            if u[2]<.3: u=v+(u-v)*(v[2]-.3)/(v[2]-u[2])
            if v[2]<.3: v=u+(v-u)*(u[2]-.3)/(u[2]-v[2])
            q=[]
            for w in (u,v): x,y=w[0]/w[2],w[1]/w[2]; d=1+k1*min(x*x+y*y,1.); q.append((480+f*x*d,270+f*y*d))
            q=np.clip(np.array(q),-3000,3000); cv2.line(im,tuple((q[0]*8).astype(int).tolist()),tuple((q[1]*8).astype(int).tolist()),(0,220,255),1,cv2.LINE_AA,3)
        out.stdin.write(im.tobytes())
out.stdin.close(); out.wait()
