from fk import *
from scipy.optimize import least_squares
import math
tipb=[b for b in bodies if b[0]=='middle_tip_shell_l'][0]; TIP=tipb[2][tipb[2][:,2].argmin()]; print('fingertip zero',TIP.round(1))
masses=[(b[1],b[2].mean(0),b[4]/1000) for b in bodies]
AR=['shoulder_pitch','shoulder_roll','shoulder_yaw','elbow','wrist_yaw','wrist_pitch','wrist_side']
def pose(v):
    d,k,w=v[:3]; q={'waist_pitch':w}
    for s,g in(('left',1),('right',-1)):
        q[s+'_ankle_pitch']=-d; q[s+'_knee']=k; q[s+'_hip_pitch']=-(k-d)
        for n,a in zip(AR,v[3:]): q[s+'_'+n]=a*(g if n in('shoulder_roll','shoulder_yaw','wrist_yaw','wrist_side') else 1)
    P=fk(q); foot=pt(P,'left_ankle_pitch',[[H,0,90]])[0]; sh=np.array([0,0,90])-[0,foot[1],foot[2]]
    return q,P,sh
def solve(tx,ty,tz,seed=(10,20,20,-40,5,0,-40,60,0,0)):
    names=['ankle_pitch','knee','waist_pitch']+AR
    lo=[0,0,-20]+[LIM['left_'+n][0] for n in AR]; hi=[40,110,60]+[LIM['left_'+n][1] for n in AR]
    rest=np.array([5,10,5,-20,5,0,-30,60,0,0.])
    def f(v):
        q,P,sh=pose(v); t=pt(P,'left_wrist_side',[TIP])[0]+sh
        com=sum(m*(pt(P,l,[c])[0]) for l,c,m in masses)/sum(m for *_,m in masses)+sh
        back=max(0,com[1]-30)+max(0,-95-com[1])
        return np.concatenate([(t-[tx,ty,tz])*1.0,[back*.5],(np.array(v)-rest)*.012])
    best=None
    for sd in(seed,(25,60,40,-60,8,0,-20,60,0,0),(30,95,50,-50,8,10,-10,60,0,0)):
        r=least_squares(f,np.clip(sd,np.array(lo)+.01,np.array(hi)-.01),bounds=(lo,hi),max_nfev=300)
        if best is None or r.cost<best.cost: best=r
    v=best.x; q,P,sh=pose(v); t=pt(P,'left_wrist_side',[TIP])[0]+sh; com=sum(m*pt(P,l,[c])[0] for l,c,m in masses)/sum(m for *_,m in masses)+sh
    head=pt(P,'neck_yaw',[[0,-90,1500]])[0]+sh
    # gap of forearm, hand to own body
    from scipy.spatial import cKDTree
    A=np.concatenate([pt(P,b[1],b[2][::3]) for b in bodies if b[1] in('left_wrist_side','left_elbow','left_wrist_yaw')]); Bb=np.concatenate([pt(P,b[1],b[2][::3]) for b in bodies if b[1] in('pelvis','waist_yaw','waist_roll','waist_pitch','left_hip_pitch','left_hip_roll','left_hip_yaw','left_knee')])
    g=cKDTree(Bb).query(A)[0].min()
    print(f'target {tx,ty,tz}: miss {np.linalg.norm(t-[tx,ty,tz]):.1f} mm; '+', '.join(f'{n} {a:.0f}' for n,a in zip(names,v))+f'; hip height {830+sh[2]:.0f}, com y {com[1]:.0f}, face y {head[1]:.0f} z {head[2]:.0f}, arm to body gap {g:.0f} mm')
print('sink bottom'); solve(120,-350,725); solve(120,-450,725)
print('counter top'); solve(150,-300,905)
print('dishwasher rack'); solve(120,-350,350); solve(120,-500,350)
