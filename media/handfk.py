import mujoco,numpy as np,json
m=mujoco.MjModel.from_xml_path('WORK/ex-nihilo/training/robot/whole.xml'); d=mujoco.MjData(m); J={m.joint(i).name:m.jnt_qposadr[i] for i in range(m.njnt)}; i0=[m.joint(i).name for i in range(m.njnt)].index('index_abd'); T=[m.joint(i).name for i in range(i0-4,i0)]; print({n:m.joint(n).range.round(2).tolist() for n in T})
F=['index','middle','ring','little']
def q(v):                                             # thumb 4, then abd, mcp, pip of four fingers
    mujoco.mj_resetData(m,d); 
    for n,x in zip(T,v[:4]): d.qpos[J[n]]=np.clip(x,*m.joint(n).range)
    for i,f in enumerate(F):
        for j,a in enumerate(('abd','mcp','pip')): d.qpos[J[f'{f}_{a}']]=np.clip(v[4+3*i+j],*m.joint(f'{f}_{a}').range)
        d.qpos[J[f'{f}_dip']]=v[4+3*i+2]*1.08/1.57
    mujoco.mj_kinematics(m,d)
S=lambda th,c,sp=0: np.r_[th,np.concatenate([[(-1.2,-.3,.5,1.3)[i]*sp,1.45*c[i],1.5*c[i]] for i in range(4)])]
op=S((.55,.05,.0,.05),(.04,.04,.04,.04),.12); K=[(0,op),(6,op),(12,S((.55,.05,.0,.05),(.04,.04,.04,1.),.1)),(17,S((.55,.05,0,.05),(.04,.04,1,1),.06)),(22,S((.55,.05,0,.05),(.04,1,1,1),.0)),(27,S((.6,.1,.1,.1),(1,1,1,1),0)),(33,S((1.55,.8,.7,.8),(.92,.92,.92,.92),0)),(38,S((1.55,.8,.7,.8),(.92,.92,.92,.92),0)),(47,op),(54,S((1.62,.62,.42,.5),(.52,.06,.05,.05),.06)),(60,S((1.62,.62,.42,.5),(.52,.06,.05,.05),.06)),(68,op)]
t=np.array([k for k,_ in K]); V=np.array([v for _,v in K]); n=68; out=[]; B=[m.body(i).name for i in range(m.nbody)]; L=['right_wrist_side']+[b for b in B if b in ('hand',) or b[:-1] in F or b in('t0','t1','t2','t3') or b.startswith('thumb')]; print(L)
for k in range(n):
    i=np.searchsorted(t,k,'right')-1; u=(k-t[i])/(t[i+1]-t[i]); u=u*u*(3-2*u); q(V[i]*(1-u)+V[i+1]*u); R0=d.body('right_wrist_side').xmat.reshape(3,3); p0=d.body('right_wrist_side').xpos; out.append([np.c_[R0.T@d.body(b).xmat.reshape(3,3),R0.T@(d.body(b).xpos-p0)] for b in L])
Z=np.load('WORK/film/robot_hand.npz'); key=json.loads(str(Z['keys'])); O={}; M=[]
for i,(l,c,kd) in enumerate(key):
    b=l[3:] if l.startswith('rh_') else l
    if b in L: O[f'v{len(M)}']=Z[f'v{i}']; O[f'f{len(M)}']=Z[f't{i}']; M.append((L.index(b),c,kd,l))
print([(x[3],x[1]) for x in M][:8]); np.savez_compressed('hand_move.npz',P=np.array(out),meta=json.dumps(M),**O)
A=np.concatenate([O[f'v{i}']@out[0][M[i][0]][:,:3].T+out[0][M[i][0]][:,3] for i in range(len(M))]); print(A.min(0).round(3),A.max(0).round(3))
