import re
p=open('links.py').read()
def T(x,y,n=1):
    global p
    assert p.count(x)==n,(p.count(x),x[:90]); p=p.replace(x,y)
T("knee axle in two plates of the shin; the motor is joined by crank and rod, so it sees no tilting load","15 mm knee axle, two needle bearings 15x28x13, steel plate and shin lug on both sides. The motor drives through a crank and two straight rods on opposite sides, so with an even share it sees almost no side pull; with a 60 to 40 share about 4.9 kN side pull at 300 Nm, and the tilting load the L unit allows is not given")
i=p.index("'shoulder_yaw':(50,38,"); j=p.index("'wrist_pitch':(8,11")
p=p[:i]+"""'shoulder_yaw':(50,None,'ring bearing, 70 mm bore, round the motor output carries it; motor only turns'),
'elbow':(None,None,'10 mm elbow axle, two needle bearings 10x14x12, steel fork on both sides. The motor drives through a crank and two straight rods on opposite sides; with a 60 to 40 share about 3.7 kN side pull at 158 Nm'),'wrist_yaw':(22,None,'ball bearing 25x37x7 at the lower end of the forearm, 122 mm from the motor bearing; the pair takes the tilting load as about 180 N on each, so the motor bearing no longer carries it alone'),"""+p[j:]
i=p.index("        if base=='elbow': d['drive']"); j=p.index("        out['joints'].append(d)")
p=p[:i]+"""        if base in STRUCT: d['drive'],d['structure_limit_Nm']=STRUCT[base]
        if base in('wrist_pitch','wrist_side'): d['combined_limit']='abs(wrist_pitch deg) + 1.2 * abs(wrist_side deg) <= 62'
"""+p[j:]
T("names=['pelvis']+list(J)","""import os
from legdrive import K as _K,E_ as _E,sinth,force
def sf(n):
    f='WORK/cad-5931/project/'+n+'.stress.txt'
    return float(json.load(open(f)).get('safety') or 0) if os.path.exists(f) else None
SFS=json.load(open('WORK/cadgen/sf.json')) if os.path.exists('WORK/cadgen/sf.json') else {}
def _st(d,T,w,txt,rng):
    n=max(w,key=lambda k:-w[k]); s=w[n]
    return (txt,dict(at_factor_2=round(min(T,T*s/2),0),at_factor_1p3=round(min(T,T*s/1.3),0),weakest_part=n,factor_at_motor_peak=round(s,2),basis='calculated stress in the drawn parts, 4340 steel at 1080 MPa yield, worst bend angle, one rod taking 60 % of the couple. Not measured. Steady load, no fatigue figure',joint_torque_per_motor_torque='1.0 at every angle (two parallel cranks), friction not counted',rod_force_N_per_Nm={str(q):round(force(d,1,q),1) for q in rng}))
STRUCT={}
if SFS: STRUCT=dict(knee=_st(_K,300,SFS['knee'],'L unit in the thigh, crank and two straight rods 24.5 mm from the axis on opposite sides, 1:1',(0,30,60,90,120)),elbow=_st(_E,158,SFS['elbow'],'M motor across the upper arm, crank and two straight rods 17 mm from the axis on opposite sides, 1:1',(0,-30,-60,-90,-120)))
names=['pelvis']+list(J)""")
T("out['joints']+=HL","out['joints']+=HL\nout['combined_limits']=[dict(joints=[s+'_wrist_pitch',s+'_wrist_side'],rule='abs(pitch_deg) + 1.2 * abs(side_deg) <= 62',why='the hand meets the wrist cuff beyond it; 1.8 mm or more is left inside it') for s in('left','right')]")
open('links.py','w').write(p)
