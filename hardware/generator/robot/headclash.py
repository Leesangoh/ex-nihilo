import sys; sys.path.insert(0,'WORK/cadgen'); import look,json,base64,numpy as np,trimesh
B=look.B; d=json.load(open('WORK/h6/b.json')); M_={}
for b in d['bodies']:
    n=b['id'].split('#')[-1]; s=d['shapes'][b['shape']]; V=B(s['positions'],'<f4').reshape(-1,3).astype(float); T=B(s['indices'],'<u4').reshape(-1,3).astype(int); M=np.array(b['matrix'],float).reshape(4,4).T; V=V@M[:3,:3].T+M[:3,3]
    if np.linalg.det(M[:3,:3])<0: T=T[:,::-1]
    m=trimesh.Trimesh(V,T,process=True); M_[n]=m; 
    if n.startswith(('head','neck')): print(n,m.bounds.round(1).tolist(),'watertight',m.is_watertight,round(m.volume/1000,1),'cm3')
H=[n for n in M_ if n.startswith('head')]; S=[n for n in M_ if not n.startswith('head')]
for a in(0,20,40,60,70,-70):
    R=trimesh.transformations.rotation_matrix(np.radians(a),[0,0,1],[0,0,0]); o=[]
    for h in H:
        Q,_=trimesh.sample.sample_surface(M_[h],12000,seed=1); Q=trimesh.transform_points(Q,R)
        for s in S:
            m=M_[s]; bb=np.all((Q>m.bounds[0]-4)&(Q<m.bounds[1]+4),axis=1)
            if bb.any(): o.append((round(float(trimesh.proximity.signed_distance(m,Q[bb]).max()),2),h,s))
    print(a,sorted(o)[-3:])
for a in('head_camera[0]','head_camera[1]'):
    for b in('head','head_glass'):
        Q,_=trimesh.sample.sample_surface(M_[a],4000,seed=1); print(a,b,round(float(trimesh.proximity.signed_distance(M_[b],Q).max()),2))
