import sys; sys.path.insert(0,'WORK/cadgen')
from sec import *
from legdrive import K,E_
from trimesh.proximity import signed_distance
import math
F='WORK/tmp5931/zero.json'; dz=-.7
def Rx(t): c,s=math.cos(t),math.sin(t); return np.array([[1,0,0],[0,c,-s],[0,s,c]])   # +t: y->z
def run(which,angs,tol=.3,n=16000):
    if which=='knee':
        d=K; ox=0; nm=['thigh_l','shin_l','thigh_plate_l','shin_plate_l','knee_*','l_*','joint_k*','joint_t*','needle_15*','m_m*','m_s*']; lo=['shin_l','shin_plate_l','knee_lever_l','knee_axle_l','knee_cap_l']; lim=(20,170,250,730)
    else:
        d=E_; ox=-20; nm=['upper_arm_l','forearm_l','forearm_plate_l','elbow_*','joint_e*','needle_10*','m_m*','m_xs*','m_s*','arm_plate_l','ring_70*']; lo=['forearm_l','forearm_plate_l','elbow_lever_l','elbow_axle_l','elbow_cap_l']; lim=(120,260,820,1290)
    o=bodies(nm,F); o={k:m for k,m in o.items() if m.bounds[0][0]>lim[0] and 'knit' not in k and (not k.startswith(('m_','l_','joint','needle','ring')) or lim[2]<m.bounds.mean(0)[2]<lim[3])}; o={k:m for k,m in o.items() if m.bounds[0][0]>0}
    A0=np.array([0,d.a[0],d.a[1]+dz]); C0=np.array([0,d.c[0],d.c[1]+dz])
    grp={}
    for k,m in o.items():
        c=m.bounds.mean(0)
        if k in lo or (which=='knee' and k.startswith(('m_m','m_s')) and c[2]<420) or (k.startswith('m_xs')): grp[k]='low'
        elif 'crank' in k or k.startswith('l_carrier'): grp[k]='crank'
        elif 'rod' in k: grp[k]='rodA' if abs(c[1]-(d.a[0]+d.c[0])/2-(d.r*math.sin(math.radians(d.pa))))<6 else 'rodB'
        elif k.startswith('joint_'):
            top=c[2]>(d.a[1]+d.c[1])/2; b=d.c if top else d.a; s=(c[1]-b[0])*math.sin(math.radians(d.pa))+(c[2]-dz-b[1])*math.cos(math.radians(d.pa)); grp[k]='rodA' if s>0 else 'rodB'
        else: grp[k]='up'
    print(which,{g:[k for k in grp if grp[k]==g] for g in('up','low','crank','rodA','rodB')})
    def pose(P,g,q):   # place in the upper frame at joint angle q
        t=math.radians(q)     # knee +q: up -> front (-y): y'=-sin
        R=Rx(t)
        if g=='up': return P
        if g=='low': return (P-A0)@R.T+A0
        if g=='crank': return (P-C0)@R.T+C0
        a=math.radians(d.pa if g=='rodA' else d.pb); v0=np.array([0,math.sin(a),math.cos(a)])*d.r; return P+R@v0-v0
    def back(P,g,q):
        t=math.radians(q); R=Rx(t)
        if g=='up': return P
        if g=='low': return (P-A0)@R+A0
        if g=='crank': return (P-C0)@R+C0
        a=math.radians(d.pa if g=='rodA' else d.pb); v0=np.array([0,math.sin(a),math.cos(a)])*d.r; return P-(R@v0-v0)
    S={k:trimesh.sample.sample_surface(m,n,seed=1)[0] for k,m in o.items()}
    worst={}
    for q in angs:
        for k in o:
            Q=pose(S[k],grp[k],q)
            for u,mu in o.items():
                if u==k or grp[u]==grp[k]: continue
                if {k[:5],u[:5]}=={'joint'} : pass
                B=back(Q,grp[u],q); b=np.all((B>mu.bounds[0])&(B<mu.bounds[1]),axis=1)
                if not b.any(): continue
                D=signed_distance(mu,B[b]); i=D.argmax()
                if D[i]>tol:
                    key=tuple(sorted((k,u)))
                    if key not in worst or worst[key][0]<D[i]: worst[key]=(round(float(D[i]),2),q,Q[b][i].round(1).tolist(),int((D>tol).sum()))
    for k,v in sorted(worst.items(),key=lambda x:-x[1][0]): print(' ',k,v)
if __name__=='__main__':
    if 'knee' in sys.argv or len(sys.argv)==1: run('knee',(0,10,30,50,60,80,100,110,120))
    if 'elbow' in sys.argv or len(sys.argv)==1: run('elbow',(0,-15,-40,-60,-80,-100,-110,-120))
