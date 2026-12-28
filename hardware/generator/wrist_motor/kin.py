"""wrist rods: two linear drives at (+-c,0), guided along z; lower ends on the hand at (+-b,a,h). axes: x pitch, y side, z up along the forearm; hand hangs down"""
import numpy as np
def Rx(t): c,s=np.cos(t),np.sin(t); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(t): c,s=np.cos(t),np.sin(t); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
class W:
    def __init__(s,c=12.7,b=8.5,a=13.,h=0.,L=76.,y0=0.): s.c,s.b,s.a,s.h,s.L,s.y0=c,b,a,h,L,y0
    def pose(s,p,d):   # pitch, side in deg
        R=Rx(np.radians(p))@Ry(np.radians(d)); P=np.array([[-s.b,s.a,s.h],[s.b,s.a,s.h]])@R.T
        X=np.array([[-s.c,s.y0],[s.c,s.y0]]); z=P[:,2]+np.sqrt(s.L**2-((X-P[:,:2])**2).sum(1)); return R,P,np.c_[X,z]
    def jac(s,p,d):    # dz/dangle (m/rad), numeric
        e=.01; f=lambda p,d:s.pose(p,d)[2][:,2]
        return np.stack([(f(p+e,d)-f(p-e,d)),(f(p,d+e)-f(p,d-e))],1)/np.radians(2*e)/1e3
    def force(s,p,d,T):  # rod end forces along z for joint torque T=(pitch,side)
        return np.linalg.solve(s.jac(p,d).T,T)
ok=lambda p,d:abs(p)+1.2*abs(d)<=62.01
G=[(p,d) for p in range(-60,61,5) for d in range(-35,36,5) if ok(p,d)]
if __name__=='__main__':
    for b,a in((8.5,13),(8.5,14),(9,14)):
        w=W(b=b,a=a); Z=np.array([w.pose(p,d)[2][:,2] for p,d in G]); z0=w.pose(0,0)[2][0,2]
        Fp=max((abs(w.force(p,d,[11,0])).max(),p,d) for p,d in G); Fs=max((abs(w.force(p,d,[0,11])).max(),p,d) for p,d in G); F0=abs(w.force(0,0,[11,0])).max(),abs(w.force(0,0,[0,11])).max()
        sl=max(np.degrees(np.arccos((w.pose(p,d)[2][:,2]-w.pose(p,d)[1][:,2])/w.L)).max() for p,d in G)
        v=max(abs(w.jac(p,d)@np.array([8,0])).max() for p,d in G),max(abs(w.jac(p,d)@np.array([0,8])).max() for p,d in G)
        print(b,a,'stroke %.1f..%.1f'%(Z.min()-z0,Z.max()-z0),'F for 11 Nm: pitch %.0f at %d,%d, side %.0f at %d,%d; middle %.0f %.0f'%(*Fp,*Fs,*F0),'slope %.1f'%sl,'v at 8 rad/s %.3f %.3f'%v)
        for F in(850,): print('  T with',F,'N: pitch at 0,30,45,60:',[round(F/abs(w.force(p,0,[1,0])).max(),1) for p in(-60,-45,-30,0,30,45,60)],'side 0,20,35',[round(F/abs(w.force(0,d,[0,1])).max(),1) for d in(0,20,35)])
