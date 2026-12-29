"""Search a stop motion: on the stop signal the robot lowers itself, then a hardware timer takes the power away. Cost: fastest speed of the top of the chest."""
import mujoco,numpy as np,json,sys,collapse as c
from multiprocessing import Pool
m=c.m; K=('hip_pitch','knee','ankle_pitch'); TS=2.2
P=[(-.15,.3,-.15),(-.6,1.0,-.42),(-1.0,1.6,-.6)]
ai={m.actuator(i).name.replace('_motor',''):i for i in range(m.nu)}; jn=[m.joint(m.actuator_trnid[i,0]).name for i in range(m.nu)]; at=c.at
lo=np.array([m.jnt_range[m.actuator_trnid[i,0]][0] for i in range(m.nu)]); hi=np.array([m.jnt_range[m.actuator_trnid[i,0]][1] for i in range(m.nu)])
col=[jn.index(f'{s}_{k}') for k in K for s in('left','right')]; wp=jn.index('waist_pitch'); sp=[jn.index(f'{s}_shoulder_pitch') for s in('left','right')]
def sim(x,pose,push,after='open',T=4.5,rec=None):
    m.actuator_gainprm[:]=c.g0; m.actuator_biasprm[:]=c.b0; m.dof_damping[:]=c.dd; d=mujoco.MjData(m)
    for s in('left','right'):
        for k,v in zip(K,pose): d.qpos[c.Q[f'{s}_{k}']]=v
        d.qpos[c.Q[f'{s}_shoulder_roll']]=.2 if s=='left' else -.2
    d.qpos[2]=2; mujoco.mj_forward(m,d); fz=[d.geom_xpos[g][2]-abs(d.geom_xmat[g].reshape(3,3)[2])@m.geom_size[g] for g in range(m.ngeom) if 'ankle_roll' in m.body(m.geom_bodyid[g]).name]
    d.qpos[2]-=min(fz)+.001; q0=np.array([d.qpos[p] for _,p in at]); d.qvel[0]=push
    W=x.reshape(4,5); t=np.array([0,.45,.9,1.5,TS]); way=np.repeat(q0[None],5,0)
    for i in range(4):
        for j in range(3): way[i+1,col[2*j]]=way[i+1,col[2*j+1]]=W[i,j]
        way[i+1,wp]=W[i,3]; way[i+1,sp]=W[i,4]
    way=np.clip(way,lo+.02,hi-.02); mx=0; n=int(T/m.opt.timestep); hb=c.hb
    for i in range(n):
        tt=i*m.opt.timestep
        if tt<TS:
            k=min(int(np.searchsorted(t,tt,side='right'))-1,3); u=(tt-t[k])/(t[k+1]-t[k]); u=u*u*(3-2*u); d.ctrl[:]=way[k]*(1-u)+way[k+1]*u
        elif m.actuator_gainprm[0,0]!=0: m.actuator_gainprm[:]=0; m.actuator_biasprm[:]=0
        if tt>=TS and after=='short':
            for _,v,_,(cc,tb) in c.J: m.dof_damping[v]=c.dd[v]+cc/(1+(d.qvel[v]*cc/(2*tb))**2)
        mujoco.mj_step(m,d)
        if i%5==0:
            v6=np.zeros(6); mujoco.mj_objectVelocity(m,d,mujoco.mjtObj.mjOBJ_BODY,hb,v6,0); R=d.xmat[hb].reshape(3,3)@[0,0,.35]; s=np.linalg.norm(v6[3:]+np.cross(v6[:3],R)); mx=max(mx,s)
            if rec is not None: rec.append((tt,s,(d.xpos[hb]+R)[2],d.qpos.copy()))
        if not np.isfinite(d.qpos[2]) or mx>9: return 9.
    return mx
CASES=[(p,q) for p in P for q in(.15,-.15)]
def cost(x):
    r=[sim(x,p,q) for p,q in CASES]; return max(r)+.5*np.mean(r)
if __name__=='__main__':
    rng=np.random.default_rng(0); mu=np.array([[-1.0,1.6,-.6,.1,.0],[-1.5,2.0,-.65,.3,.2],[-1.6,2.05,-.2,.2,.0],[-1.2,2.05,.3,0,0]]).ravel(); sd=np.tile([.3,.2,.3,.2,.5],4); best=(99,mu)
    with Pool(24) as p:
        for g in range(70):
            X=np.vstack([mu,best[1],mu+sd*rng.standard_normal((94,20))]); f=np.array(p.map(cost,X,chunksize=1)); o=np.argsort(f)[:14]
            if f[o[0]]<best[0]: best=(f[o[0]],X[o[0]]); np.save('sit.npy',best[1])
            mu=.3*mu+.7*X[o].mean(0); sd=np.maximum(.4*sd+.6*X[o].std(0),.03); print(g,round(best[0],3),round(f[o[0]],3),flush=True)
