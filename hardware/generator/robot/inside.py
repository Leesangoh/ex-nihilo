import sys; from sec import *
from trimesh.proximity import signed_distance
def loc(a,b,f='WORK/tmp5931/b.json',n=60000):
    d=json.load(open(f)); M={x['id'].split('#')[-1]:np.array(x['matrix'],float).reshape(4,4).T for x in d['bodies']}
    o=bodies([a,b],f); P,_=trimesh.sample.sample_surface(o[a],n,seed=1); mu=o[b]; k=np.all((P>mu.bounds[0])&(P<mu.bounds[1]),axis=1); P=P[k]; D=signed_distance(mu,P); s=D>.3; P=P[s]; D=D[s]
    if not len(P): print(a,b,'none'); return
    for nm in(a,b):
        m=M[nm]; Q=(P-m[:3,3])@m[:3,:3]; print(a,b,'in frame of',nm,len(P),'max %.2f'%D.max(),'at',Q[D.argmax()].round(1),'range',Q.min(0).round(1),Q.max(0).round(1))
if __name__=='__main__':
    v=sys.argv[1:]
    for a,b in zip(v[::2],v[1::2]): loc(a,b)
