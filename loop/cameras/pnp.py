import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
H=.914
def world(k,G):        # k=(i,j,a,b,z): bench i across, j along; a: 0 robot side,1 back; b: 0 dishwasher end,1 sink end
    i,j,a,b,z=k; PX,PY,L,W=G; return np.array([i*PX+a*W,j*PY+b*L,z])
def proj(X,rv,c,f): p=Ro.from_rotvec(rv).apply(X-c); return np.c_[960+f*p[:,0]/p[:,2],540+f*p[:,1]/p[:,2]]
def look(yaw,pitch): # camera rotation world->cam, yaw 0 looks +y, + to the right (+x)
    fw=np.array([np.sin(yaw)*np.cos(pitch),np.cos(yaw)*np.cos(pitch),-np.sin(pitch)]); r=np.array([np.cos(yaw),-np.sin(yaw),0]); d=np.cross(fw,r); return Ro.from_matrix(np.stack([r,d,fw]))
