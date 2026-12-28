import pycolmap,sys,os,numpy as np,json,time
s=sys.argv[1]; d=f'sfm/{s}'; os.makedirs(d,exist_ok=True); db=d+'/db.db'
if os.path.exists(db): os.remove(db)
t=time.time(); o=pycolmap.FeatureExtractionOptions(); o.use_gpu=False; o.sift.max_num_features=5000; o.max_image_size=1920
pycolmap.extract_features(db,f'fr/{s}',camera_mode=pycolmap.CameraMode.SINGLE,reader_options=pycolmap.ImageReaderOptions(camera_model='SIMPLE_RADIAL'),extraction_options=o,device=pycolmap.Device.cpu)
print('feat',time.time()-t,flush=True); p=pycolmap.SequentialPairingOptions(); p.overlap=12; p.quadratic_overlap=True
pycolmap.match_sequential(db,pairing_options=p,device=pycolmap.Device.cpu); print('match',time.time()-t,flush=True)
m=pycolmap.incremental_mapping(db,f'fr/{s}',d)
for i,r in m.items(): print(s,i,r.num_reg_images(),'of',len(os.listdir(f'fr/{s}')),r.num_points3D(),'err',r.compute_mean_reprojection_error(),list(r.cameras.values())[0].params,flush=True)
print('total',time.time()-t)
