"""Wiring list of the robot: length from the joint positions, wire size from the current, voltage drop at the largest current, weight, fuse."""
import mujoco,numpy as np,json,csv,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..',''); m=mujoco.MjModel.from_xml_path(R+'training/robot/whole.xml'); d=mujoco.MjData(m); d.qpos[2]=1; mujoco.mj_forward(m,d)
A={j['name']:j.get('actuator') for j in json.load(open(R+'hardware/robot/cad_links.json'))['joints']}; P={m.joint(i).name:d.xanchor[i].copy() for i in range(m.njnt) if m.jnt_type[i]==3}
PK=dict(L=95,F=36,M=26.3,S=11.8,XS=2.5,W=3.); CO=dict(L=30,F=12.8,M=8.6,S=3.9,XS=.9,W=1.2)      # bus current A: largest, continuous (largest x continuous motor current / largest motor current)
AWG={10:(5.26,55,68),12:(3.31,41,45),14:(2.08,32,29),16:(1.31,22,19),18:(.82,16,12),20:(.52,11,8),22:(.33,7,5.5)}                            # copper mm2, A for silicone wire 200 C in a bundle, g per m
RUN={'KNEE_L':(['left_knee'],40),'LEG_L':(['left_hip_pitch','left_hip_roll','left_hip_yaw','left_ankle_pitch','left_ankle_roll'],40),'WAIST':(['waist_yaw','waist_roll','waist_pitch'],40),'ARM_L':(['left_shoulder_pitch','left_shoulder_roll','left_shoulder_yaw','left_elbow','left_wrist_yaw','left_wrist_pitch','left_wrist_side'],40),'NECK':(['neck_yaw'],5)}
RUN.update({k.replace('_L','_R'):([j.replace('left','right') for j in v[0]],v[1]) for k,v in list(RUN.items()) if k.endswith('_L')})
box=d.xanchor[m.joint('waist_pitch').id]+np.array([0,0,.22]); mid={'LEG_L':'left_hip_yaw','LEG_R':'right_hip_yaw'}; rows=[]; w=0
THIN=('hip_yaw','ankle_pitch','ankle_roll','waist_roll','waist_yaw','shoulder_yaw','elbow','wrist_yaw','wrist_pitch','wrist_side')      # from here on 16 AWG behind a 20 A fuse in the cable (Littelfuse MINI 58 V, 0997020), put where the wire gets thinner
via=lambda b:[box,P['waist_pitch'],P['waist_yaw']] if b.split('_')[0] in('KNEE','LEG') else [box]
for b,(js,f) in RUN.items():
    pts=via(b); chain=[]
    if b.startswith('KNEE'): s=js[0].split('_')[0]; pts=pts+[P[s+'_hip_pitch'],P[s+'_hip_yaw']]
    L0=sum(np.linalg.norm(q-p) for p,q in zip(pts[:-1],pts[1:])); prev=pts[-1]; cross=len(pts)-1
    order=sorted(js,key=lambda j:0) if b!='WAIST' else ['waist_pitch','waist_roll','waist_yaw']
    for i,j in enumerate(order):
        leg=np.linalg.norm(P[j]-prev)+(L0 if i==0 else 0); n=(cross if i==0 else 1); L=leg*1.15+.06*n+.05; rest=order[i:]; co=sum(CO[A[q]] for q in rest); pk=max(PK[A[q]] for q in rest)+sum(CO[A[q]] for q in rest if q!=max(rest,key=lambda q:PK[A[q]]))
        thin=j.replace('left_','').replace('right_','') in THIN; f_=20 if thin else f; g=max(a for a,v in AWG.items() if v[1]>=max(co*1.25,f_*1.02)); mm,_,gm=AWG[g]; dv=2*L*.0175*1.3/mm*pk; rows.append([b,'power box' if i==0 else order[i-1],j,A[j],round(L*1000),g,round(co,1),round(pk,1),round(dv,2),f_]); w+=2*L*gm+L*14; prev=P[j]
        if j=='left_wrist_side' or j=='right_wrist_side': hp=j.split('_')[0]
for s in('left','right'):
    L=np.linalg.norm(P[s+'_shoulder_pitch']-box)+np.linalg.norm(P[s+'_elbow']-P[s+'_shoulder_pitch'])+np.linalg.norm(P[s+'_wrist_side']-P[s+'_elbow'])+.08; L=L*1.15+.06*6; mm,_,gm=AWG[16]; rows.append(['HAND 18 V','power box',s+' hand','16 motors',round(L*1000),16,4,10,round(2*L*.0175*1.3/mm*10,2),10]); w+=2*L*gm+L*14
rows+=[['BRAKE','power box','brake resistors 2 x 1.5 ohm, 50 W','',300,16,1,19,.1,10],['KEY','battery lug +','key switch, then KEYED on the supply board','',400,22,.1,.5,0,2]]
with open('harness.csv','w',newline='') as h: c=csv.writer(h); c.writerow(['branch','from','to','motor','length mm','AWG, two wires','continuous A','largest A','voltage drop at largest A','fuse A']); c.writerows(rows)
print(*rows,sep='\n'); print('weight kg',round(w/1000,2),'total m of pairs',round(sum(r[4] for r in rows)/1000,1))
bus={'CAN1 left leg, waist':[r for r in rows if r[0] in('KNEE_L','LEG_L','WAIST')],'CAN2 right leg, neck, power box':[r for r in rows if r[0] in('KNEE_R','LEG_R','NECK')],'CAN3 left arm and hand':[r for r in rows if r[0]=='ARM_L'],'CAN4 right arm and hand':[r for r in rows if r[0]=='ARM_R']}
for k,v in bus.items():
    n=len(v)+(4 if 'hand' in k else 0)+('power' in k); fr=lambda by:(30+25)/1e6+(by*8+32+20)*1.15/5e6; t=np.ceil(n/8)*fr(64)+n*fr(16); print(f'{k}: {n} nodes, {t*1e6:.0f} us per round, {min(1000,int(.7/t))} Hz at 70 % load')
