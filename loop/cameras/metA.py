from grid import *
r,ims,C,R,P=load('A'); Z=np.load('A_metric.npz'); T,sc=Z['T'],Z['sc']; Cm=Z['C'].copy(); f=list(r.cameras.values())[0].params[0]
from gridh import floor0
def ray(i,uv,z):
    d=T@(R[i].T@np.array([(uv[0]-960)/f,(uv[1]-540)/f,1.])); c=Cm[i]+[0,0,floor0]; k=(z-c[2])/d[2]; return c+k*d
