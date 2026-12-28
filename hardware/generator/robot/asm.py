import json,math
S=json.load(open('WORK/humanoid/spec.json')); J={j['name']:j for j in S['joints']}
P='WORK/cad-5931/project/'
at=dict(waist_yaw=0,waist_roll=0,waist_pitch=0,neck_yaw=0)
for s,k in(('left',1),('right',-1)):
    J[s+'_knee']['hi_deg']=130; J[s+'_elbow']['lo_deg']=-130
    at.update({s+'_hip_pitch':-6,s+'_hip_roll':0,s+'_hip_yaw':0,s+'_knee':12,s+'_ankle_pitch':-6,s+'_ankle_roll':0,
      s+'_shoulder_pitch':5,s+'_shoulder_roll':6*k,s+'_shoulder_yaw':0,s+'_elbow':-16,s+'_wrist_yaw':-75*k,s+'_wrist_pitch':0})
drop=round(740*(1-math.cos(math.radians(6))),2)
o=['partdown 2','assembly "1.6 m 휴머노이드" {']; A=o.append
for n in 'pelvis waist_collar waist_ball torso head visor light_ring'.split(): A(f'  use {n} = part("{n}.part")')
for n in 'hip_ball hip_cup thigh shin ankle_ball foot shoulder_ball arm_top upper_arm forearm wrist_sleeve hand'.split():
    A(f'  use {n}_l = part("{n}.part")'); A(f'  use {n}_r = part("{n}.part", mirror: yz)')
A('  use big_flat = part("motor_l.part", d: 124, len: 45, copies: 2)'); A('  use big = part("motor_l.part", copies: 2)')
A('  use mid_flat = part("motor_m.part", d: 94, len: 32)'); A('  use mid = part("motor_m.part", copies: 14)'); A('  use small = part("motor_s.part", copies: 9)')
for h in 'lr': A(f'  use finger_{h} = part("finger.part", copies: 5)'); A(f'  use tip_{h} = part("finger_tip.part", copies: 5)')
A('  // 무릎을 조금 굽힌 만큼 골반을 내려 발바닥을 바닥에 맞춥니다')
A(f'  frame floor = place(origin: [0, 0, -{drop}], z: [0, 0, 1], x: [0, -1, 0])'); A('  joint stand = fixed(floor, pelvis.base, same_way: true)')
def rev(name,a,b):
    j=J[name]; A(f"  joint {name} = revolute({a}, {b}, same_way: true, limit: {j['lo_deg']}..{j['hi_deg']} deg, at: {at[name]} deg)")
def fix(n,a,b): A(f'  joint {n} = fixed({a}, {b}, same_way: true)')
rev('waist_yaw','pelvis.waist','waist_collar.waist'); rev('waist_roll','waist_collar.roll','waist_ball.roll'); rev('waist_pitch','waist_ball.pitch','torso.pitch'); rev('neck_yaw','torso.neck','head.neck_axis')
fix('visor_fit','head.face','visor.face_seat'); fix('light_fit','head.face','light_ring.face_seat')
m=dict(big=0,mid=0,small=0,big_flat=0)
def mot(k,n,a): fix(n,a,f'{k}[{m[k]}].seat'); m[k]+=1
fix('waist_yaw_motor','pelvis.waist_motor','mid_flat.seat'); mot('mid','waist_roll_motor','waist_collar.motor'); mot('mid','waist_pitch_motor','torso.pitch_motor'); mot('small','neck_motor','torso.neck_motor')
for s,h in(('left','l'),('right','r')):
    q='' if h=='l' else '_r'
    rev(s+'_hip_pitch',f'pelvis.{s}_hip',f'hip_ball_{h}.hip{q}'); rev(s+'_hip_roll',f'hip_ball_{h}.roll',f'hip_cup_{h}.roll'); rev(s+'_hip_yaw',f'hip_cup_{h}.yaw',f'thigh_{h}.yaw')
    rev(s+'_knee',f'thigh_{h}.knee_axis{q}',f'shin_{h}.knee_axis{q}'); rev(s+'_ankle_pitch',f'shin_{h}.ankle{q}',f'ankle_ball_{h}.ankle{q}'); rev(s+'_ankle_roll',f'ankle_ball_{h}.ankle_roll',f'foot_{h}.ankle_roll')
    rev(s+'_shoulder_pitch',f'torso.{s}_shoulder',f'shoulder_ball_{h}.shoulder{q}'); rev(s+'_shoulder_roll',f'shoulder_ball_{h}.roll',f'arm_top_{h}.roll'); rev(s+'_shoulder_yaw',f'arm_top_{h}.yaw',f'upper_arm_{h}.yaw')
    rev(s+'_elbow',f'upper_arm_{h}.elbow_axis{q}',f'forearm_{h}.elbow_axis{q}'); rev(s+'_wrist_yaw',f'forearm_{h}.wrist_yaw',f'wrist_sleeve_{h}.wrist_yaw'); rev(s+'_wrist_pitch',f'wrist_sleeve_{h}.wrist{q}',f'hand_{h}.wrist{q}')
    mot('big_flat',s+'_hip_pitch_motor',f'pelvis.{s}_motor'); mot('big',s+'_knee_motor',f'thigh_{h}.knee_motor')
    for a,b in(('hip_roll','hip_ball_%s.motor'),('hip_yaw','thigh_%s.yaw_motor'),('ankle_pitch','shin_%s.pitch_motor'),('ankle_roll','shin_%s.roll_motor'),('shoulder_roll','shoulder_ball_%s.motor')): mot('mid',f'{s}_{a}_motor',b%h)
    mot('mid',s+'_shoulder_pitch_motor',f'torso.{s}_motor')
    for a,b in(('shoulder_yaw','arm_top_%s.motor'),('elbow','upper_arm_%s.motor'),('wrist_yaw','forearm_%s.motor'),('wrist_pitch','wrist_sleeve_%s.motor')): mot('small',f'{s}_{a}_motor',b%h)
    A(f'  // {"왼손" if h=="l" else "오른손"} 쥐기: 손가락 전체가 한 동작을 따라 굽습니다')
    G0=20
    A(f'  joint {s}_grip = revolute(hand_{h}.finger0{q}, finger_{h}[0].base, same_way: true, limit: 0..80 deg, at: {G0} deg)')
    for i in(1,2,3): A(f'  joint {s}_finger{i} = revolute(hand_{h}.finger{i}{q}, finger_{h}[{i}].base, same_way: true, follows: {s}_grip, ratio: 1, at: {G0} deg)')
    t=0.4 if h=='l' else -0.4
    A(f'  joint {s}_thumb = revolute(hand_{h}.thumb, finger_{h}[4].base, same_way: true, follows: {s}_grip, ratio: {t}, at: {round(G0*t,2)} deg)')
    for i in range(5):
        r=0.9 if i<4 else (0.7 if h=='l' else -0.7)
        A(f'  joint {s}_tip{i} = revolute(finger_{h}[{i}].tip, tip_{h}[{i}].base, same_way: true, follows: {s}_grip, ratio: {r}, at: {round(G0*r,2)} deg)')
A('}'); open(P+'main.asm.txt','w').write('\n'.join(o)+'\n')
