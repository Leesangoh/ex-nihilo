"""for each joint end: wedge room between the moving part at its limit and a fixed part, where a rubber stop can sit"""
from fk7 import *
import sys, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
LK={b[0]:b[1] for b in F.bodies}
HAND=re.compile('index|middle|ring_(root|base|bone|tip)|little|thumb|palm|web|chassis|camera')
STR=re.compile(r'pelvis|hip_ring_.|m_[a-z]+(_.)?(\[\d+\])?|abdomen|waist_c.*|torso|hip_link_.|hip_cup_.|hip_yaw_tube_.|thigh_.|shin_.|l_front_.|l_mid.*|ankle_(ball|post)_.|foot_frame_.|shoulder_(ball|neck|cap)_.|arm_(top|plate|back|cap)_.|upper_arm_.|forearm_.|elbow_(lever|crank)_.|knee_(lever|crank)_.|ank_(crank|bell)_.*|wrist_sleeve_.|wr_carrier.*|wr_guide.*')
def poly(V,T,ax,val,k):
    if V[:,ax].min()>val or V[:,ax].max()<val: return None
    nn=np.zeros(3); nn[ax]=1; o=np.zeros(3); o[ax]=val+1e-4
    s=trimesh.Trimesh(V,T,process=True).section(plane_origin=o,plane_normal=nn)
    if s is None: return None
    ps=[Polygon(np.asarray(d)[:,k]) for d in s.discrete if len(d)>3]; ps=[p.buffer(0) for p in ps]; out=None
    for p in ps: out=p if out is None else out.symmetric_difference(p)
    return out
def run(name,axis,pt,mv,fx,qlim,q0,sg,rr,da=4,dr=3,dp=1.0,soft=True,moves=True):
    """axis index, point on axis, moving body names, fixed names, pose at limit; sg: turn direction that goes past the limit (right-hand about +axis)"""
    k=[i for i in range(3) if i!=axis]; T=pose(qlim); 
    if axis==1: hand=-1   # (x,z) seen from +y is left-handed
    else: hand=1
    def V_(n): R,t=T[n]; return B[n][2]@R.T+t
    mvV={n:V_(n) for n in mv}; fxV={n:V_(n) for n in fx}; lo=min(v[:,axis].min() for v in mvV.values()); hi=max(v[:,axis].max() for v in mvV.values())
    ph=np.radians(np.arange(0,360,dp)); rs=np.arange(rr[0],rr[1]+.1,dr); res=[]
    for a in np.arange(lo+da/2,hi,da):
        pm={n:poly(v,B[n][3],axis,a,k) for n,v in mvV.items()}; pf={n:poly(v,B[n][3],axis,a,k) for n,v in fxV.items()}
        pm={n:p for n,p in pm.items() if p is not None}; pf={n:p for n,p in pf.items() if p is not None}
        if not pm or not pf: continue
        for r_ in rs:
            X_=pt[k[0]]+r_*np.cos(ph); Y_=pt[k[1]]+r_*np.sin(ph); im=np.full(len(ph),'',object); 
            for n,p in pm.items(): im[shapely.contains_xy(p,X_,Y_)]=n
            jf=np.full(len(ph),'',object)
            for n,p in pf.items(): jf[shapely.contains_xy(p,X_,Y_)]=n
            d=int(round(sg*hand)); N=len(ph)
            for i in range(N):
                if im[i] and not im[(i+d)%N] and STR.fullmatch(im[i]):
                    g=1
                    while g<60 and not im[(i+d*g)%N] and not jf[(i+d*g)%N]: g+=1
                    e=(i+d*g)%N
                    if jf[e] and not im[e] and STR.fullmatch(jf[e]):
                        mm_=(g-1)*np.radians(dp)*r_
                        if 5<=mm_<=30: res.append((im[i],jf[e],a,r_,i*dp,mm_))
    from collections import defaultdict
    G=defaultdict(list)
    for x in res: G[(x[0],x[1],round(x[4]/12))].append(x)
    best=sorted(G.items(),key=lambda kv:-sum(x[3] for x in kv[1]))[:4]
    print(f'## {name}')
    for (m_,f_,_),L in best:
        L=np.array([x[2:] for x in L]); print(f'   {m_} -> {f_}: {len(L)*da*dr} mm2, axial {L[:,0].min():.0f}..{L[:,0].max():.0f}, r {L[:,1].min():.0f}..{L[:,1].max():.0f}, angle {L[:,2].min():.0f}..{L[:,2].max():.0f}, gap {L[:,3].min():.0f}..{L[:,3].max():.0f} mm, lever {np.mean(L[:,1]):.0f}')
if __name__=='__main__':
    ok=lambda n:not HAND.match(n) and not SOFT.search(n) and not re.match(r'set_|wire|sph|pin_|needle|bush|ball_|rod_|joint_',n)
    lk=lambda *l:[n for n in B if LK[n] in l and ok(n)]
    want=sys.argv[1:]
    def go(j,rr,fixed,moving=None,axis=None,pt=None,tag='',flip=1,q0={}):
        if want and not any(w in j+tag for w in want): return
        ax=F.J[j][1]; A=int(np.argmax(np.abs(ax))) if axis is None else axis; s0=np.sign(ax[A]) if axis is None else 1
        P=np.array(F.J[j][2] if pt is None else pt,float); m=moving or lk(j)
        for e in(0,1): run(f'{j}{tag} {F.LIM[j][e]:+.0f}',A,P,m,fixed,{**q0,j:F.LIM[j][e]},{},(-1 if e==0 else 1)*s0*flip,rr)
    go('waist_yaw',(20,60),lk('pelvis')); go('waist_roll',(15,60),lk('waist_yaw','pelvis')); go('waist_pitch',(20,110),lk('waist_roll','waist_yaw'))
    go('left_hip_pitch',(25,70),lk('pelvis')); go('left_hip_roll',(20,75),lk('left_hip_pitch','pelvis')); go('left_hip_yaw',(20,70),lk('left_hip_roll','left_hip_pitch'))
    go('left_knee',(20,120),lk('left_hip_yaw')); go('left_ankle_pitch',(12,60),lk('left_knee')); go('left_ankle_roll',(12,60),lk('left_ankle_pitch','left_knee'))
    go('left_shoulder_pitch',(20,60),lk('waist_pitch')); go('left_shoulder_roll',(20,90),lk('left_shoulder_pitch','waist_pitch')); go('left_shoulder_yaw',(15,50),lk('left_shoulder_roll'),q0=dict(left_shoulder_roll=3)); go('left_elbow',(20,90),lk('left_shoulder_yaw'))
