from fk import *
import trimesh
from trimesh.proximity import signed_distance
def grp(l): return [b for b in bodies if b[1]==l and not b[0].startswith(('hip_fill','hip_knit','pelvis_knit'))]
def test(q,A,Bn):
    P=fk(q); best=[]
    for a in A:
        for x in grp(a):
            S=trimesh.sample.sample_surface(trimesh.Trimesh(x[2],x[3],process=True),5000,seed=1)[0]; Q=pt(P,a,S)
            for b in Bn:
                R,t=P[b]; U=(Q-t)@R
                for y in grp(b):
                    lo,hi=y[2].min(0)-3,y[2].max(0)+3; k=np.all((U>lo)&(U<hi),axis=1)
                    if k.any(): d=signed_distance(M[y[0]],U[k]); best.append((round(float(d.max()),1),x[0],y[0]))
    return sorted(best,reverse=True)[:3]
M={b[0]:trimesh.Trimesh(b[2],b[3],process=True) for b in bodies}
L=lambda s:[s+'_'+n for n in('hip_yaw','knee','ankle_pitch','ankle_roll')]
k0=dict(left_knee=28,left_hip_pitch=-14,left_ankle_pitch=-14)
for th in(0,5,8,10,12,15,18):
    st=dict(k0,left_hip_roll=-th,left_ankle_roll=th)   # stance leg turned in
    for name,r in(('other leg hangs beside, parallel',dict(right_hip_roll=-th,right_ankle_roll=th,right_knee=28,right_hip_pitch=-14,right_ankle_pitch=-14)),('other leg straight down from hip',dict(right_knee=28,right_hip_pitch=-14,right_ankle_pitch=-14)),('other leg lifted, knee 60',dict(right_knee=60,right_hip_pitch=-35,right_ankle_pitch=-20)),('both turned in',dict(right_hip_roll=th,right_ankle_roll=-th,right_knee=28,right_hip_pitch=-14,right_ankle_pitch=-14))):
        print(th,name,'legs:',test(dict(st,**r),L('left'),L('right')))
    print(th,'own hip:',test(st,['left_hip_roll','left_hip_yaw'],['pelvis','left_hip_pitch','waist_yaw']))
