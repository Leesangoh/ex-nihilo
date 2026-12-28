src=open('oppose.py').read(); exec(src[:src.index('P=[]')])
from scipy.optimize import differential_evolution as DE
P=np.load('oppose.npy'); idx=list(range(10)); g3=[g for g in G if m.body(m.geom_bodyid[g]).name=='t3']; gi=[[g for g in G if m.body(m.geom_bodyid[g]).name==f+'3'] for f in('index','middle')]
def near(k): return min(mujoco.mj_geomDistance(m,d,a,b,.06,ft) for a in g3 for b in gi[k])
def cost(x):
    v=rest.copy(); v[idx]=x; q(v); a=near(0)*1e3; b=near(1)*1e3; e=sum(np.linalg.norm(d.site(f'tip{k}').xpos-d.site('tip0').xpos) for k in(1,2))*1e3
    return 2*(max(0,a-.4)+max(0,b-.4))+.5*e+3.6e3*pen(.0003)+max(0,3*(-.2+nrm(0)@(nrm(1)+nrm(2))/2))
r=DE(cost,[tuple(R[j]) for j in idx],seed=2,popsize=12,maxiter=220,polish=False); v=rest.copy(); v[idx]=r.x; q(v); print('tripod',r.fun.round(2),near(0)*1e3,near(1)*1e3,worst(),r.x.round(2))
tri=v; pi=P[1]; pm=P[2]
def away(p):                                                             # same shape, a little open
    w=p.copy(); w[:4]=.6*w[:4]+.4*rest[:4]; w[5::3]=.6*w[5::3]+.4*rest[5::3]; return w
fist=np.r_[(.7,.35,.05,.05),np.tile([0,1.45,1.5],4)]; fl=np.r_[(1.5,.8,.7,.8),np.tile([0,1.30,1.42],4)]
two=np.r_[(1.55,.8,.7,.8),[-.12,.03,.03],[.10,.03,.03],[0,1.3,1.45],[0,1.3,1.45]]
K=[(0,rest),(4,rest),(9,away(pi)),(14,pi),(19,pi),(23,away(pi)),(28,away(pm)),(33,pm),(38,pm),(42,away(pm)),(47,away(tri)),(52,tri),(58,tri),(63,away(tri)),(71,rest)]
s=open('handfk.py').read(); j=s.index('t=np.array([k for k'); s=s[j:].replace('n=68','n=71').replace("'hand_move.npz'","'hand_pinch.npz'"); exec(s)
w=1
for o in range(n):
    i=np.searchsorted(t,o,'right')-1; u=(o-t[i])/(t[i+1]-t[i]); u=u*u*(3-2*u); q(V[i]*(1-u)+V[i+1]*u); w=min(w,worst()[0])
print('smallest gap in the whole motion, mm',w*1e3)
