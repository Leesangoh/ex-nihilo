import sys
from grid import *
def pg(u,ps): return np.array([abs(np.exp(2j*np.pi*u/p).mean()) for p in ps])
def base(f,s,sub): 
    r=pycolmap.Reconstruction(f'sfm/{s}/{sub}'); 
    for pid,p in list(r.points3D.items()):
        if p.error>1.5 or p.track.length()<4: r.delete_point3D(pid)
    f0=list(r.cameras.values())[0].params[0]; 
    # stretch along the mean optical axis, then settle
    ims=sorted(r.images.values(),key=lambda i:i.name); R0=ims[len(ims)//2].cam_from_world().rotation.matrix(); S=R0.T@np.diag([1,1,f/f0])@R0
    for p in r.points3D.values(): p.xyz=S@p.xyz
    for i in ims: c=S@i.projection_center(); g=i.cam_from_world(); R=g.rotation; i.frame.set_cam_from_world(i.camera_id,pycolmap.Rigid3d(R,-R.matrix()@c))
    cam=list(r.cameras.values())[0]; pr=cam.params; pr[0]=f; cam.params=pr
    o=pycolmap.BundleAdjustmentOptions(); o.refine_focal_length=False; o.refine_principal_point=False; o.refine_extra_params=False; o.print_summary=False; o.ceres.solver_options.max_num_iterations=60
    pycolmap.bundle_adjustment(r,o); return r
if __name__=='__main__':
    s,sub=sys.argv[1:3]
    for f in map(float,sys.argv[3:]):
        r=base(f,s,sub); ims=sorted(r.images.values(),key=lambda i:i.name); C=np.array([i.projection_center() for i in ims]); R0=ims[0].cam_from_world().rotation.matrix(); P=np.array([p.xyz for p in r.points3D.values() if p.track.length()>=5 and p.error<1]); b=np.linalg.norm(C[-1]-C[0]); np.savez(f'fs_{s}_{int(f)}.npz',P=P,C=C,R=np.array([i.cam_from_world().rotation.matrix() for i in ims]))
        print(s,f,'err %.4f'%r.compute_mean_reprojection_error(),len(P),flush=True); d=f'sfm/{s}/k{int(f)}'; import os; os.makedirs(d,exist_ok=True); r.write(d)
