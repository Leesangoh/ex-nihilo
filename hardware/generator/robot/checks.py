from fk import *
from scipy.spatial import cKDTree
import math,json,itertools
print('drop',DROP,'links',len(set(b[1] for b in bodies)),'mass',sum(b[4] for b in bodies)/1000)
def cloud(pred,n=6000,seed=0):
    import numpy as np
    o=[]
    rng=np.random.default_rng(seed)
    for b in bodies:
        if not pred(b): continue
        V,T=b[2],b[3]; A=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1); k=max(200,int(A.sum()/2/12)); i=rng.choice(len(T),k,p=A/A.sum()); u=rng.random((k,2)); m=u.sum(1)>1; u[m]=1-u[m]
        o.append((b[1],V[T[i,0]]+u[:,:1]*(V[T[i,1]]-V[T[i,0]])+u[:,1:]*(V[T[i,2]]-V[T[i,0]])))
    return o
# 1. hand to leg gap over the walk in Try it
tab=json.load(open('WORK/cad-5931/project/try_it.tab.txt')); outs={o['motor']:o['to'] for o in tab['scenes'][0]['electronics']['outputs'] if 'motor' in o}
env=dict(cos=lambda a:math.cos(math.radians(a)),sin=lambda a:math.sin(math.radians(a)),walk=1,look=0,gaze=0,l1=0,g1=1,breath=0,time=0,go=1,min=min,max=max,abs=abs)
print({k:v[:90] for k,v in outs.items() if 'shoulder' in k or 'elbow' in k or 'wrist' in k})
for s in('left','right'):
    hand=cloud(lambda b:b[1]==s+'_wrist_side'); leg=cloud(lambda b:b[1] in(s+'_hip_yaw',s+'_knee',s+'_hip_roll',s+'_hip_pitch') or b[1]=='pelvis')
    best=[]
    for ph in range(0,360,10):
        q={}
        for m,e in outs.items():
            if m in J:
                try: q[m]=eval(e.replace('^','**'),{},dict(env,ph=ph,phr=(ph+180)%360))
                except Exception as x: q[m]=AT.get(m,0)
        for n in J: q.setdefault(n,AT[n])
        P=fk(q); a=np.concatenate([pt(P,l,v) for l,v in hand]); b=np.concatenate([pt(P,l,v) for l,v in leg]); d,_=cKDTree(b).query(a); best.append((d.min(),ph))
    q={n:AT[n] for n in J}; P=fk(q); a=np.concatenate([pt(P,l,v) for l,v in hand]); b=np.concatenate([pt(P,l,v) for l,v in leg]); d,_=cKDTree(b).query(a)
    print(s,'walk min gap mm, phase',min(best),'max',max(best),'standing',round(d.min(),1))
