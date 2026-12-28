from world import *
def P3(X,R,c,f): p=(X-c)@R.T; return np.c_[960+f*p[:,0]/p[:,2],540+f*p[:,1]/p[:,2]]
def lsq(F,x0,xs,fs=3): return least_squares(F,x0,loss='soft_l1',f_scale=fs,x_scale=xs,max_nfev=800)
# --- B: steady truck with a slow pan
B90=lambda k:[((0,k,1,0),(485,836)),((0,k,0,0),(435,785))]; B228=lambda k:[((0,k,0,0),(1377,793)),((0,k-1,1,1),(342,856))]
SG={76:(930,495),153:(825,381),204:(759,315)}; best=None
for k1 in (1,2):
  for k2 in (3,4,5):
   for r in (18,19,20,21):
    for n in range(8,15):
        o=org(r,n); T=np.array([[-2.8,-18.77,5.0]]); Lg=np.array([[-2.8,-25.38,5.0]])
        def F(p):
            e=[]
            for t,L in ((0,B0),(90,B90(k1)),(228,B228(k2))):
                R=Ro.from_rotvec(p[:3]).as_matrix()@Ro.from_rotvec([0,0,p[4]*t]).as_matrix(); e.append((P3(np.array([world(k+(H,),G) for k,_ in L]),R,p[5:8]+t*p[8:11],np.exp(p[3]))-np.array([u for _,u in L])).ravel())
            for t,(a,b) in SG.items():
                R=Ro.from_rotvec(p[:3]).as_matrix()@Ro.from_rotvec([0,0,p[4]*t]).as_matrix(); f=np.exp(p[3]); c=p[5:8]+t*p[8:11]+o; e.append(np.array([P3(T,R,c,f)[0,0]-a,P3(Lg,R,c,f)[0,0]-b])/4)
            return np.r_[np.concatenate(e),p[8]*8000,p[10]*8000]
        s=lsq(F,np.r_[look(-1.41,.015).as_rotvec(),np.log(5200),0,5.3,-.6,1.26,0,(k1*2.4)/90,0],np.r_[.02,.02,.02,.1,1e-4,.5,.5,.1,.002,.005,.002])
        if best is None or s.cost<best[0]: best=(s.cost,r,n,s.x,F(s.x),k1,k2)
c_,r,n,p,e,k1,k2=best; print('B',c_,r,n,k1,k2,'f',np.exp(p[3]),'v',p[8:11]*23.976,'pan deg/s',np.degrees(p[4])*23.976,'\n',e.round(1)); N=232; put('B',org(r,n),p[5:8]+np.arange(N)[:,None]*p[8:11],np.array([Ro.from_rotvec(p[:3]).as_matrix()@Ro.from_rotvec([0,0,p[4]*t]).as_matrix() for t in range(N)]),np.exp(p[3]))
# --- F: steady truck
F1=F126
def lv(yaw,pit): return look(yaw,pit).as_matrix()
fb=None
for ff in (8000,9500,11000,12500,14000):
  for y0 in (.12,.22,.32):
    def F(p): return np.r_[np.concatenate([(P3(np.array([world(k+(H,),G) for k,_ in L]),lv(p[0]+p[6]*t,p[1]+p[7]*t),p[2:5]+t*np.array([0,p[5],0]),ff)-np.array([u for _,u in L])).ravel() for t,L in ((0,F64),(62,F1))]),p[6]*2e4,(p[4]-1.72)*60]
    q=lsq(F,[np.pi/2-y0*.6,.034,-11.9,-1,1.72,-.02,0,0],[.05,.02,.5,.5,.2,.005,1e-4,1e-4],3)
    if fb is None or q.cost<fb[0]: fb=(q.cost,ff,q.x,F(q.x))
c_,ff,p,e=fb; print('F',c_,ff,p.round(4).tolist(),e.round(0).tolist()); tt=np.arange(128)-64; put('F',org(4,8),p[2:5]+tt[:,None]*np.array([0,p[5],0]),np.array([lv(p[0]+p[6]*t,p[1]+p[7]*t) for t in tt]),ff)
# --- G: locked off, C: ends on the same spot; the red bowl gives the way there
import cv2
g=pnp('G',[Gp],0,.05,[[0,-1.5,1.4]],[4700]); f=np.exp(g[3]); put('G',org(18,13),np.repeat(g[None,4:7],153,0),np.repeat(Ro.from_rotvec(g[:3]).as_matrix()[None],153,0),f)
cap=cv2.VideoCapture('loop.mp4'); a,b=shots['C']; cap.set(cv2.CAP_PROP_POS_FRAMES,a); bw=[]
for i in range(b-a):
    im=cap.read()[1].astype(np.int32); m=((im[:,:,2]-im[:,:,1]>45)&(im[:,:,2]>60)).astype(np.uint8); m[:500]=0; n_,lab,st,ce=cv2.connectedComponentsWithStats(m); k=1+st[1:,4].argmax(); bw.append((st[k,0]+st[k,2]/2,st[k,1],st[k,2]))
bw=np.array(bw); print('bowl x,top,width',bw[::20].round(0).tolist()); np.save('bowl.npy',bw)
def FC(L,q,f,extra=None):
    uv=np.array([u for _,u in L],float); X=np.array([world(k+(H,),G) for k,_ in L]); return lsq(lambda p:np.r_[(P3(X,Ro.from_rotvec(p[:3]).as_matrix(),p[3:6],f)-uv).ravel()],q,[.05,.05,.05,.5,.5,.2])
def FCy(L,q,f):
    uv=np.array([u for _,u in L],float); X=np.array([world(k+(H,),G) for k,_ in L]); y=q1.x[4]+1.22; r=lsq(lambda p:np.r_[(P3(X,Ro.from_rotvec(p[:3]).as_matrix(),np.array([p[3],y,p[5]]),f)-uv).ravel(),(p[4]-y)*100],q,[.05,.05,.05,.5,.5,.2]); print('C0 err',r.fun.round(1)); r.x[4]=y; return r
f=4700.; C0[:]=[x for x in C0 if x[0]!=(0,2,0,1)]; q1=FC(C240,np.r_[g[:3],g[4],g[5]-2.528,g[6]],f); q0=FCy(C0,np.r_[look(-.08,.04).as_rotvec(),.32,-2.5,1.36],f); print('C240',q1.cost,q1.x.round(3),'C0',q0.cost,q0.x.round(3)); np.savez('C.npz',q0=q0.x,q1=q1.x,f=f)
# C: position and pan follow the bowl's size and place between the two solved pictures
w=np.convolve(np.pad(bw[:,2],12,mode='edge'),np.hanning(25)/np.hanning(25).sum(),'valid'); d=1/w; u=(d-d[0])/(d[240]-d[0]); c=q0.x[3:]+u[:,None]*(q1.x[3:]-q0.x[3:]); Rs=[]
A0=Ro.from_rotvec(q0.x[:3]); D_=(Ro.from_rotvec(q1.x[:3])*A0.inv()).as_rotvec(); bx=np.convolve(np.pad(bw[:,0],12,mode='edge'),np.hanning(25)/np.hanning(25).sum(),'valid'); pb=None
def bowlx(R,c,P): return P3(P[None],R,c,f)[0,0]
Pb=least_squares(lambda P:[bowlx(A0.as_matrix(),c[0],np.array([P[0],P[1],1.0]))-bx[0],bowlx((Ro.from_rotvec(D_)*A0).as_matrix(),c[240],np.array([P[0],P[1],1.0]))-bx[240]],[.3,.6]).x; print('bowl at',Pb)
for i in range(len(bw)):
    v=least_squares(lambda v:[bowlx((Ro.from_rotvec(D_*u[i]+np.array([0,v[0],0]))*A0).as_matrix(),c[i],np.array([Pb[0],Pb[1],1.0]))-bx[i]],[0.],x_scale=.01).x[0]; Rs.append((Ro.from_rotvec(D_*u[i]+np.array([0,v,0]))*A0).as_matrix())
put('C',org(18,13),c,np.array(Rs),f); print(u[::30].round(2))
json.dump(dict(cams=OUT,obj=OBJ),open('cams_all.json','w'))
