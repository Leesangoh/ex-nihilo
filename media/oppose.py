import re,numpy as np,mujoco
from scipy.optimize import minimize
src=open('handfk.py').read(); i=src.index('S=lambda'); exec(src[:i])
F=['index','middle','ring','little']; dim=16
R=np.array([m.joint(n).range for n in T]+[m.joint(f'{f}_{a}').range for f in F for a in('abd','mcp','pip')])
rest=np.r_[(1.05,.45,.12,.12),np.concatenate([[(-.1,-.03,.04,.11)[k],.10,.12] for k in range(4)])]
def under(b,a):
    while b>0:
        if b==a: return True
        b=m.body_parentid[b]
    return False
hb=m.body('hand').id; G=[g for g in range(m.ngeom) if under(m.geom_bodyid[g],hb) and (m.geom_contype[g] or m.geom_conaffinity[g])]
grp=lambda g: re.sub(r'\d','',m.body(m.geom_bodyid[g]).name)
PR=[(a,b) for x,a in enumerate(G) for b in G[x+1:] if grp(a)!=grp(b) and 'hand' not in (grp(a),grp(b))]; print(len(G),len(PR)); ft=np.zeros(6)
def pen(lim=.0): return sum(max(0,lim-mujoco.mj_geomDistance(m,d,a,b,.02,ft)) for a,b in PR)
def worst(): return min((mujoco.mj_geomDistance(m,d,a,b,.02,ft),m.body(m.geom_bodyid[a]).name,m.body(m.geom_bodyid[b]).name) for a,b in PR)
def nrm(k): return d.site_xmat[m.site(f'tip{k}').id].reshape(3,3)[:, 2 if k==0 else 0]
P=[]
for k in range(4):
    idx=[0,1,2,3,4+3*k,5+3*k,6+3*k]
    def cost(x,full=True):
        v=rest.copy(); v[idx]=x; q(v); e=d.site(f'tip{k+1}').xpos-d.site('tip0').xpos
        return 4e5*max(0,np.linalg.norm(e)-.0015)**2+.6*(1+nrm(0)@nrm(k+1))+ (2e3*pen(.0005) if full else 0)+.02*((x-rest[idx])**2).sum()
    best=None; rng=np.random.default_rng(k); B=[tuple(R[j]) for j in idx]
    for s in range(14):
        x0=rng.uniform(R[idx,0],R[idx,1]) if s else np.clip(np.r_[1.7,.8,.6,.5,0,.8,.7],R[idx,0],R[idx,1])
        r=minimize(cost,x0,args=(False,),method='L-BFGS-B',bounds=B,options=dict(maxiter=60)); r=minimize(cost,r.x,method='Powell',bounds=B,options=dict(maxiter=6,xtol=1e-3,ftol=1e-4))
        if best is None or r.fun<best.fun: best=r
    v=rest.copy(); v[idx]=best.x; q(v); P.append(v); print(F[k],round(best.fun,3),'gap mm',round(1e3*np.linalg.norm(d.site(f'tip{k+1}').xpos-d.site('tip0').xpos),1),'facing',round(float(-nrm(0)@nrm(k+1)),2),'closest',worst(),best.x.round(2),flush=True)
np.save('oppose.npy',np.array([rest]+P))
