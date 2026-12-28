src=open('oppose.py').read(); exec(src[:src.index('P=[]')])
from scipy.optimize import differential_evolution as DE
P=[rest]
for k in range(4):
    idx=[0,1,2,3,4+3*k,5+3*k,6+3*k]
    def cost(x):
        v=rest.copy(); v[idx]=x
        if k==3: v[11]=min(1.0,.10+.0); 
        q(v); e=np.linalg.norm(d.site(f'tip{k+1}').xpos-d.site('tip0').xpos)*1e3
        return e+max(0,3*(-.2+nrm(0)@nrm(k+1)))+1.2e3*pen(.0003)*3
    r=DE(cost,[tuple(R[j]) for j in idx],seed=1,popsize=14,maxiter=110,tol=1e-6,polish=False); v=rest.copy(); v[idx]=r.x; q(v); P.append(v)
    print(F[k],'cost',round(r.fun,2),'gap',round(1e3*np.linalg.norm(d.site(f'tip{k+1}').xpos-d.site('tip0').xpos),1),'facing',round(float(-nrm(0)@nrm(k+1)),2),'closest',[round(1e3*worst()[0],2),*worst()[1:]],r.x.round(2),flush=True)
np.save('oppose.npy',np.array(P))
