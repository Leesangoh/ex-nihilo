import pycolmap,numpy as np,sys,cv2
s,f=sys.argv[1],int(sys.argv[2]); r=pycolmap.Reconstruction(f'sfm/{s}/f{f}/0'); ims=sorted(r.images.values(),key=lambda i:i.name)
R0=ims[0].cam_from_world().rotation.matrix(); C=np.array([i.projection_center() for i in ims]); P=np.array([p.xyz for p in r.points3D.values() if p.track.length()>=4 and p.error<1]); P=(P-C[0])@R0.T
np.save(f'sfm/{s}_{f}.npy',P); print(P.shape,np.percentile(P,[2,25,50,75,98],axis=0).round(2))
