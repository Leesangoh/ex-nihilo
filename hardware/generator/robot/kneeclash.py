import sys; sys.path.insert(0,'WORK/cadgen')
from elbclash import *
o=bodies(['thigh_l','shin_l','thigh_plate_l','shin_plate_l','l_*','knee_rod_l','knee_crank_l','m_m*'],'WORK/tmp5931/zero.json'); o={k:m for k,m in o.items() if m.bounds[1][0]>60 and m.bounds[0][0]>0 and m.bounds[0][2]<800}
E0=np.array([92,0,459.3])
rot=lambda P,a,x:(P-E0)@Rx(-np.radians(a)).T+E0
mv=['shin_l','shin_plate_l']+[k for k in o if k.startswith('m_m') and 250<o[k].bounds[0][2]<400]
one(o,rot,mv,['thigh_l','thigh_plate_l']+[k for k in o if k.startswith('l_')],(0,10,30,50,70,90,110),'knee',n=20000)
