import sys,trimesh,numpy as np
m=trimesh.load(sys.argv[1]); p,f=trimesh.sample.sample_surface(m,400000,seed=0); n=m.face_normals[f]
from trimesh.ray.ray_pyembree import RayMeshIntersector as R
r=R(m); loc,ri,_=r.intersects_location(p-n*1e-3,-n,multiple_hits=False); t=np.full(len(p),99.); t[ri]=np.linalg.norm(loc-p[ri],axis=1)
q=p[t<float(sys.argv[2])]; print(len(q),'thin samples of',len(p))
from scipy.cluster.hierarchy import fcluster,linkage
if len(q)>3 and len(q)<20000:
    c=fcluster(linkage(q,'single'),4,'distance')
    for k in sorted(set(c),key=lambda k:-(c==k).sum())[:22]: a=q[c==k]; print(len(a),a.min(0).round(1),a.max(0).round(1),'t',np.percentile(t[t<float(sys.argv[2])][c==k],[5,50]).round(2))
