from plate import *
import plate
r=f_trial(dict(base=(cp.PX,cp.PY,0.),pi=0,t0=.5,T=4.,seed=0,path=FP,lead=5.,keep=True)); p=r['p']; m=plate._f; print('base xy',p[::25,:2].round(2).tolist()); print([ (m.geom(g).name,m.geom_pos[g].round(2).tolist(),m.geom_size[g].round(2).tolist()) for g in range(m.ngeom) if m.geom_bodyid[g]==0])
