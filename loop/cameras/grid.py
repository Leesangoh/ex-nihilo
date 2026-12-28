import pycolmap,numpy as np
rng=np.random.default_rng(0)
def load(s):
    r=pycolmap.Reconstruction(f'sfm/{s}/ba'); ims=sorted(r.images.values(),key=lambda i:i.name); R0=ims[0].cam_from_world().rotation.matrix(); C=np.array([i.projection_center() for i in ims]); R=np.array([i.cam_from_world().rotation.matrix() for i in ims])
    P=np.array([p.xyz for p in r.points3D.values() if p.track.length()>=4 and p.error<1]); return r,ims,C,R,P
def ransac(P,up0,th,cosm=.8,n=4000):
    best=(0,)
    for _ in range(n):
        a,b,c=P[rng.integers(len(P),size=3)]; v=np.cross(b-a,c-a); L=np.linalg.norm(v)
        if L<1e-9: continue
        v/=L; v=v if v@up0>0 else -v
        if v@up0<cosm: continue
        k=(abs((P-a)@v)<th).sum()
        if k>best[0]: best=(k,v,a@v)
    k,v,d=best
    for _ in range(5):
        m=abs(P@v-d)<th; q=P[m]; c=q.mean(0); w=np.linalg.svd(q-c,full_matrices=False)[2][2]; v=w if w@v>0 else -w; d=c@v
    return v,d,(abs(P@v-d)<th).sum()
if __name__=='__main__':
    for s in 'ADE':
        r,ims,C,R,P=load(s); up0=-R[0][1]; base=np.linalg.norm(C[-1]-C[0]); th=base*.002
        v,d,k=ransac(P,up0,th); h=P@v; ch=C@v
        H,e=np.histogram(h-d,bins=np.arange(-.25,.25,.0025)*base); top=np.argsort(-H)[:14]
        print(s,'f',list(r.cameras.values())[0].params[0].round(),'n',len(P),'main plane',k,'cam above plane /base',((ch-d)/base)[[0,-1]].round(3),'peaks',sorted([(round(e[i]/base,4),int(H[i])) for i in top]))
