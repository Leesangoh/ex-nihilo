import json,math
A={ # peak, continuous Nm, max speed rad/s, mass kg, armature guess (rotor inertia*N^2), design targets, NOT measured
 "L":dict(peak=300,cont=90,vmax=14,mass=2.5,status="new design target"),
 "M":dict(peak=110,cont=35,vmax=13,mass=1.35,status="Kraft motor with 30:1 steel gearbox, estimate"),
 "S":dict(peak=29.4,cont=10,vmax=40,mass=0.73,status="Kraft actuator, 29.4 Nm tested, continuous is a guess")}
J=[]
def j(n,a,ax,pos,lo,hi):J.append(dict(name=n,act=a,axis=ax,pos_m=pos,lo_deg=lo,hi_deg=hi))
# frame: x forward, y left, z up, origin on floor between feet, standing straight
j("waist_yaw","M","z",[0,0,.93],-120,120);j("waist_roll","M","x",[0,0,.97],-30,30);j("waist_pitch","M","y",[0,0,.97],-20,60)
j("neck_yaw","S","z",[0,0,1.38],-70,70)
for s,k in(("left",1),("right",-1)):
  m=lambda lo,hi:(lo,hi) if k==1 else (-hi,-lo)
  j(s+"_hip_pitch","L","y",[0,.10*k,.83],-120,30);j(s+"_hip_roll","M","x",[0,.10*k,.83],*m(-20,45));j(s+"_hip_yaw","M","z",[0,.10*k,.74],*m(-40,60))
  j(s+"_knee","L","y",[0,.10*k,.46],0,140);j(s+"_ankle_pitch","M","y",[0,.10*k,.09],-50,35);j(s+"_ankle_roll","M","x",[0,.10*k,.09],-20,20)
  j(s+"_shoulder_pitch","M","y",[0,.20*k,1.29],-180,60);j(s+"_shoulder_roll","M","x",[0,.20*k,1.29],*m(-10,150));j(s+"_shoulder_yaw","S","z",[0,.20*k,1.16],-90,90)
  j(s+"_elbow","S","y",[0,.20*k,1.02],-140,0);j(s+"_wrist_yaw","S","z",[0,.20*k,.88],-90,90);j(s+"_wrist_pitch","S","y",[0,.20*k,.77],-60,60)
n={t:sum(x["act"]==t for x in J) for t in A}
am=sum(n[t]*A[t]["mass"] for t in A)
spec=dict(height_m=1.60,mass_kg=55,dof=len(J),frame="x forward, y left, z up, floor origin",joint_counts=n,actuator_mass_kg=round(am,2),
 other_mass_kg=dict(battery=4.5,computer_power=2.0,hands=1.2,structure_covers=round(55-am-7.7,2)),battery="48 V, about 1 kWh",foot_m=[.23,.10],actuators=A,joints=J)
json.dump(spec,open("WORK/humanoid/spec.json","w"),indent=1)
print(len(J),n,round(am,2),spec["other_mass_kg"])
