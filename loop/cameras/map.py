import pycolmap,sys,os,shutil,json,numpy as np
s=sys.argv[1]; foc=[float(x) for x in sys.argv[2:]] ; d=f'sfm/{s}'; best=None
import sqlite3,struct
for f in foc:
    db=f'{d}/db_{int(f)}.db'; shutil.copy(d+'/db.db',db); c=sqlite3.connect(db); cid,model,w,h,p,pr=c.execute('select camera_id,model,width,height,params,prior_focal_length from cameras').fetchone()[:6]
    c.execute('update cameras set model=0, params=?, prior_focal_length=1 where camera_id=?',(np.array([f,w/2,h/2]).tobytes(),cid)); c.commit(); c.close()
    o=pycolmap.IncrementalPipelineOptions(); o.ba_refine_focal_length=False; o.ba_refine_extra_params=False; o.multiple_models=False; o.mapper.init_min_tri_angle=float(os.environ.get("TRI","3")); o.mapper.abs_pose_min_num_inliers=20
    out=f'{d}/f{int(f)}'; shutil.rmtree(out,ignore_errors=True); os.makedirs(out)
    m=pycolmap.incremental_mapping(db,f'fr/{s}',out,options=o)
    for i,r in m.items(): print('RESULT',s,int(f),i,r.num_reg_images(),r.num_points3D(),'err %.3f'%r.compute_mean_reprojection_error(),'track %.1f'%r.compute_mean_track_length(),flush=True)
    os.remove(db)
