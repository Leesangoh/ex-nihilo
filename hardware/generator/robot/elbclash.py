import sys; sys.path.insert(0,'WORK/cadgen')
from sec import *
from trimesh.proximity import signed_distance
def one(o,rot,A,Bn,angs,label,only=lambda P:np.ones(len(P),bool),n=14000,tol=.3):
    for a in angs:
        for x in A:
            P,_=trimesh.sample.sample_surface(o[x],n,seed=1); P=P[only(P)]; Q=rot(P,a,x)
            for u in Bn:
                if u==x: continue
                mu=o[u]; b=np.all((Q>mu.bounds[0])&(Q<mu.bounds[1]),axis=1)
                if not b.any(): continue
                d=signed_distance(mu,Q[b]); k=d.argmax()
                if d[k]>tol: print(label,a,x,u,'%.1f'%d[k],'upper frame',Q[b][k].round(1),(d>tol).sum())
Rx=lambda t:np.array([[1,0,0],[0,np.cos(t),np.sin(t)],[0,-np.sin(t),np.cos(t)]])
if __name__=='__main__':
    o=bodies(['upper_arm_l','forearm_l','forearm_plate_l','elbow_plate_l','elbow_knit_l','elbow_crank_l','elbow_rod_l','arm_plate_l','arm_top_l','m_xs*','m_m*','m_s*'],'WORK/tmp5931/zero.json'); o={k:m for k,m in o.items() if m.bounds[1][0]>150 and m.bounds[0][0]>130 and m.bounds[1][2]>940 and m.bounds[0][2]<1231}
    print(list(o))
    E0=np.array([180,0,1019.3]); C=np.array([180,3,1124.3])
    def rot(P,a,x):
        t=np.radians(a)
        if x=='elbow_crank_l': return (P-C)@Rx(t).T+C
        if x=='elbow_rod_l': # translate with lower pin
            p0=np.array([180,7.184,1034.71]); return P+(p0-E0)@Rx(t).T+E0-p0
        return (P-E0)@Rx(t).T+E0
    mv=[k for k in o if k.startswith('fore') or k in('m_xs[1]','elbow_crank_l','elbow_rod_l')]
    st=[k for k in o if k in('upper_arm_l','elbow_plate_l','arm_plate_l','arm_top_l') or k.startswith('m_m')]
    one(o,rot,mv,st,(0,15,30,45,60,75,90,105,120,130),'bend')
    # moving against moving at a few angles handled at rest by the build; rod against forearm:
    def r2(P,a,x):
        Q=rot(P,a,x); return (Q-E0)@Rx(-np.radians(a)).T+E0
    one(o,r2,['elbow_rod_l'],['forearm_l','forearm_plate_l','m_xs[1]'],(0,30,60,90,130),'rod in forearm frame')
    def r3(P,a,x):
        Q=rot(P,a,x); return (Q-C)@Rx(-np.radians(a)).T+C
    one(o,r3,['elbow_rod_l'],['elbow_crank_l'],(0,60,130),'rod on crank')
    draw({k:o[k] for k in o},0,[208,195,180,165,152],'WORK/tmp5931/s1.png',((-60,60),(950,1240)))
