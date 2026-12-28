from grid import *
import cv2
r,ims,C,R,P=load('A'); base=np.linalg.norm(C[-1]-C[0]); rng=np.random.default_rng(1); v,d,k=ransac(P,-R[0][1],base*.0015)
f=ransac(P[(P@v-d<-.05*base)&(P@v-d>-.075*base)],v,base*.0015); sc=.914/(d-f[1]); print('floor normal vs counter deg',np.degrees(np.arccos(v@f[0])),'scale',sc,'truck m',base*sc)
x=C[-1]-C[0]; x-=x@v*v; x/=np.linalg.norm(x); y=np.cross(v,x); T=np.stack([x,y,v]); Q=((P-C[0])@T.T)*sc; Q[:,2]+=(C[0]@v-f[1])*sc; print('cam h',(C@v-f[1])[[0,-1]]*sc)
m=(Q[:,2]>.82)&(Q[:,2]<1.0)&(Q[:,1]>0)&(Q[:,1]<45); q=Q[m][:,:2]; print(m.sum(),np.percentile(q,[1,99],axis=0))
def pg(u,ps): return np.array([abs(np.exp(2j*np.pi*u/p).mean()) for p in ps])
ps=np.linspace(1.8,4.2,1200); best=[]
for th in np.radians(np.arange(-6,6.01,.1)):
    c,s=np.cos(th),np.sin(th); a=q[:,0]*c+q[:,1]*s; b=-q[:,0]*s+q[:,1]*c; A=pg(a,ps); B=pg(b,ps); best.append((A.max(),ps[A.argmax()],B.max(),ps[B.argmax()],np.degrees(th)))
best=np.array(best); print('across',best[best[:,0].argsort()[::-1][:4]].round(3)); print('depth',best[best[:,2].argsort()[::-1][:4]].round(3))
np.savez('A_metric.npz',Q=Q,T=T,sc=sc,C=((C-C[0])@T.T)*sc)
# top view
im=np.full((1500,1800,3),255,np.uint8)
for a,b,h in Q:
    if -.3<h<2: cv2.circle(im,(int(300+a*40),int(1450-b*32)),1,(0,0,255) if h<.1 else (0,140,0) if .8<h<1 else (200,200,200) if h<.8 else (255,120,0),-1)
for g in range(0,40,5): cv2.putText(im,str(g),(300+g*40,1490),0,.6,(0,0,0),1); cv2.putText(im,str(g),(5,1450-g*32),0,.6,(0,0,0),1)
cv2.imwrite('topA.png',im)
