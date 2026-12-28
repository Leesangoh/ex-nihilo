"""for joints with no natural contact: thin ring shaped rooms about the joint axis that are free of moving parts, with a long arc free of fixed parts"""
from gapfind import *
def occ(ns,axis,P,az,rs,ph,T):
    k=[i for i in range(3) if i!=axis]; O=np.zeros((len(az),len(rs),len(ph)),bool); W=np.full((len(az),len(rs),len(ph)),'',object)
    for n in ns:
        R,t=T[n]; V=B[n][2]@R.T+t
        for ia,a in enumerate(az):
            p=poly(V,B[n][3],axis,a,k)
            if p is None: continue
            for ir,r_ in enumerate(rs):
                m=shapely.contains_xy(p,P[k[0]]+r_*np.cos(ph),P[k[1]]+r_*np.sin(ph)); O[ia,ir]|=m; W[ia,ir][m]=n
    return O,W
def ring(name,axis,P,mv,fx,rng,ar,rr,da=2,dr=3,dp=3,need=14):
    az=np.arange(*ar,da)+da/2; rs=np.arange(*rr,dr); ph=np.radians(np.arange(0,360,dp)); T=pose({})
    M,WM=occ(mv,axis,P,az,rs,ph,T); S,WS=occ(fx,axis,P,az,rs,ph,T); N=len(ph); print(f'## {name} range {rng}')
    for ia in range(len(az)):
        L=[]
        for ir in range(len(rs)):
            s=S[ia,ir]; m=M[ia,ir]
            def arc(o):
                if not o.any(): return 360,0
                q=np.r_[o,o]; b=0;c=0;st=0
                for i,v in enumerate(q):
                    c=0 if v else c+1
                    if c>b: b=c; st=i-c+1
                return min(b*dp,360),(st%N)*dp
            L.append(f'{rs[ir]:.0f}:{arc(s)[0]}/{arc(m)[0]}')
        print(f'  a{az[ia]:.0f} (fixed-free/moving-free arc) '+' '.join(L))
if __name__=='__main__':
    ok=lambda n:not HAND.match(n) and not SOFT.search(n)
    lk=lambda *l:[n for n in B if LK[n] in l and ok(n)]
    ring('hip_pitch',0,(92,0,830),lk('left_hip_pitch','left_hip_roll','left_hip_yaw'),lk('pelvis'),140,(44,60),(26,72))
    ring('hip_yaw',2,(92,0,740),lk('left_hip_yaw'),lk('left_hip_roll','left_hip_pitch'),55,(690,764),(20,66),da=6)
    ring('waist_yaw',2,(0,0,930),lk('waist_yaw','waist_roll'),lk('pelvis'),150,(915,950),(20,62),da=3)
    ring('shoulder_pitch',0,(180,0,1290),lk('left_shoulder_pitch','left_shoulder_roll'),lk('waist_pitch'),240,(110,160),(20,56),da=4)
    ring('shoulder_yaw',2,(180,0,1160),lk('left_shoulder_yaw'),lk('left_shoulder_roll'),180,(1130,1200),(15,48),da=5)
