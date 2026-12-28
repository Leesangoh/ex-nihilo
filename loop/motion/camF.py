"""camera of shot F solved again: bench edges read in five pictures, steady truck with a slow pan"""
import sys; sys.path[:0]=['WORK/pose']
from fit import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
FRc,BR,FL,BL,DL_,DR=(-.02,-.82,.9),(.62,-.82,.9),(-.02,.82,.9),(.62,.82,.9),(0,-.06,.86),(0,-.66,.86)
OB=[(60,4,8,FRc,1437,992),(60,4,8,BR,1513,937),(60,4,8,FL,-5,984),(60,4,8,BL,125,930),(60,5,8,FRc,1716,797),(60,5,8,BR,1765,763),(60,6,8,FRc,1900,668),(60,4,8,DL_,803,1026),(60,5,8,DL_,1217,824),(60,6,8,DL_,1478,692),(60,6,7,DR,337,694),
 (0,4,8,BL,607,928),(0,4,8,DL_,1308,1042),(0,5,8,DL_,1620,832),(0,6,8,DL_,1822,699),(30,4,8,FRc,1691,991),(30,4,8,BR,1756,937),(30,5,8,DL_,1410,824),(30,6,8,DL_,1646,690),
 (95,4,8,FRc,1114,1002),(95,4,8,BR,1207,952),(95,5,8,FRc,1451,808),(95,5,8,BR,1510,776),(95,6,8,DL_,1258,702),(124,4,8,FRc,845,1013),(124,4,8,BR,950,962),(124,5,8,FRc,1226,822),(124,5,8,BR,1291,787),(124,5,8,DL_,740,848),(124,6,8,DL_,1066,717),(124,6,8,FRc,1475,690),(124,6,8,BR,1520,670),(124,7,8,FRc,1650,607),(124,7,8,BR,1683,592)]
P=np.array([np.r_[slot(r,n),0]+p for _,r,n,p,_,_ in OB]); uv=np.array([o[4:] for o in OB],float); K=np.array([o[0] for o in OB]); c=C['cams']['F']; R0=np.array(c['R'][60]); c0=np.array(c['c'][60])
def cams(v,k): t=(np.asarray(k)-60)/60.; return Ro.from_rotvec(np.outer(t,v[7:10])+np.outer(t**2,v[13:16]))*Ro.from_rotvec(v[:3])*Ro.from_matrix(R0), v[3:6]+np.outer(t,v[10:13]), np.exp(v[6])
def pj(v): R,p,f=cams(v,K); q=np.einsum('nij,nj->ni',R.as_matrix(),P-p); return np.c_[960+f*q[:,0]/q[:,2],540+f*q[:,1]/q[:,2]]
F=lambda v:np.r_[(pj(v)-uv).ravel(),v[13:16]*2000,v[10]*30,v[12]*60]
best=min((least_squares(F,np.r_[0,0,0,c0+[dx,-.6,.2],np.log(f0),0,0,0,0,-.42,0,0,0,0],x_scale=[.02]*3+[.5,.5,.2,.1]+[.01]*3+[.1]*3+[.003]*3,loss='soft_l1',f_scale=6,max_nfev=4000) for dx in (-2,0) for f0 in (9500,11500)),key=lambda s:s.cost); v=best.x; e=pj(v)-uv
print('f',round(np.exp(v[6])),'cam from bench 4,8',(v[3:6]-np.r_[slot(4,8),0]).round(2),'move/s',(v[10:13]*24/60).round(3),'px error median',np.median(np.abs(e)).round(1)); [print(o[:3],[round(x) for x in o[4:]],e_.round(0)) for o,e_ in zip(OB,e) if np.abs(e_).max()>12]
R,p,f=cams(v,np.arange(128)); np.savez('WORK/dir/camF.npz',R=R.as_matrix(),c=p,f=f)
