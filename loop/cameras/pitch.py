from grid import *; from fscan import pg
import sys
def two(P,v,up0,s):
    pass
def anal(s,f):
    Z=np.load(f'fs_{s}_{f}.npz'); P,C,R=Z['P'],Z['C'],Z['R']; b=np.linalg.norm(C[-1]-C[0])
    if s=='A':
        v,d,k=ransac(P,-R[0][1],b*.0015,n=2500); q=P[(P@v-d<-.05*b)&(P@v-d>-.08*b)]; v2,d2,k2=ransac(q,v,b*.0015,n=1500); H=d-d2
        x=C[-1]-C[0]
    else:
        # roof first, then the counters
        vr,dr,k=ransac(P,-R[0][1],b*.004,n=2500); h=P@vr; lo=P[h<(C@vr)[0]-.02*b]; v,d,k=ransac(lo,vr,b*.0012,cosm=.998,n=3000); H=None
        x=np.cross(vr,C[-1]-C[0]); hh=lo@v-d; Hh,e=np.histogram(hh/b,bins=np.arange(-.04,.02,.0008)); print('   heights',[(round(a,4),int(n)) for a,n in zip(e,Hh) if n>45], 'roof above counter',(dr-d)/b,'cos',v@vr)
    x=x-x@v*v; x/=np.linalg.norm(x); y=np.cross(v,x); m=abs(P@v-d)<.004*b; q=np.c_[P[m]@x,P[m]@y]; q-=q.mean(0); u=H if H else b*.0133
    ps=np.linspace(1.8,4.4,1500)*u/.914; bx=(0,);by=(0,)
    for th in np.radians(np.arange(-4,4.01,.1)):
        c,sn=np.cos(th),np.sin(th); a=pg(q[:,0]*c+q[:,1]*sn,ps); g=pg(-q[:,0]*sn+q[:,1]*c,ps); 
        if a.max()>bx[0]: bx=(a.max(),ps[a.argmax()]/u*.914,np.degrees(th))
        if g.max()>by[0]: by=(g.max(),ps[g.argmax()]/u*.914,np.degrees(th))
    print(s,f,'H/base',u/b,'along camera-x pitch',np.round(bx,3),'depth pitch',np.round(by,3),'cam above counter',((C@v-d)/u*.914)[[0,-1]].round(2),'path m',b/u*.914)
for f in (1250,1350,1500): anal('A',f)
for f in (1180,1280): anal('E',f)
