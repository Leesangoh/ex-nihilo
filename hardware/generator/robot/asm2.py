import json,math
S=json.load(open('WORK/humanoid/spec.json')); J={j['name']:j for j in S['joints']}; J['waist_roll'].update(lo_deg=-20,hi_deg=20); J['left_shoulder_roll'].update(lo_deg=0,hi_deg=110); J['right_shoulder_roll'].update(lo_deg=-110,hi_deg=0); J['left_ankle_pitch'].update(lo_deg=-40); J['right_ankle_pitch'].update(lo_deg=-40); J['left_hip_pitch'].update(lo_deg=-115); J['right_hip_pitch'].update(lo_deg=-115)
P='WORK/cad-5931/project/'
at=dict(waist_yaw=0,waist_roll=0,waist_pitch=0,neck_yaw=0); H=2.5
for s,k in(('left',1),('right',-1)):
    J[s+'_knee']['hi_deg']=110; J[s+'_elbow']['lo_deg']=-115
    at.update({s+'_hip_pitch':-H,s+'_hip_roll':0,s+'_hip_yaw':0,s+'_knee':2*H,s+'_ankle_pitch':-H,s+'_ankle_roll':0,
      s+'_shoulder_pitch':3,s+'_shoulder_roll':5*k,s+'_shoulder_yaw':0,s+'_elbow':-13,s+'_wrist_yaw':74*k,s+'_wrist_pitch':0})
drop=round(740*(1-math.cos(math.radians(H))),2)
o=['partdown 2','assembly "1.6 m 휴머노이드" {']; A=o.append
for n in 'pelvis abdomen waist_knit waist_cross torso neck head visor light_ring'.split(): A(f'  use {n} = part("{n}.part")')
SD='hip_ball hip_cup hip_ring thigh knee_knit knee_shaft knee_gear shin knee_ring ankle_ball foot sole shoulder_ball arm_top upper_arm elbow_knit forearm wrist_sleeve wrist_ball hand'.split()
for n in SD:
    A(f'  use {n}_l = part("{n}.part")'); A(f'  use {n}_r = part("{n}.part", mirror: yz)')
A('  use hip_motor = part("motor_hip.part", copies: 2)'); A('  use big = part("motor_l.part", copies: 2)')
A('  use mid_flat = part("motor_m.part", d: 94, len: 32)'); A('  use mid = part("motor_m.part", copies: 14)'); A('  use small = part("motor_s.part", copies: 9)')
FL=[('index',40,31,16.5,15,12.6),('middle',44,34,16.8,15.2,12.8),('ring',41,32,16.4,14.8,12.4),('little',33,26,15,13.6,11.4),('thumb',34,29,18.5,17,14)]
for n,a,b,d0,d1,d2 in FL:
    A(f'  use {n} = part("finger.part", len: {a}, d0: {d0}, d1: {d1}, copies: 2)'); A(f'  use {n}_tip = part("finger_tip.part", len: {b}, d0: {d1}, d1: {d2}, copies: 2)'); A(f'  use {n}_pad = part("finger_pad.part", len: {b}, d1: {d2}, copies: 2)')
A('  // 무릎을 조금 굽힌 만큼 골반을 내려 발바닥을 바닥에 맞춥니다')
A(f'  frame floor = place(origin: [0, 0, -{drop}], z: [0, 0, 1], x: [0, -1, 0])'); A('  joint stand = fixed(floor, pelvis.base, same_way: true)')
def rev(name,a,b):
    j=J[name]; A(f"  joint {name} = revolute({a}, {b}, same_way: true, limit: {j['lo_deg']}..{j['hi_deg']} deg, at: {at[name]} deg)")
def fix(n,a,b): A(f'  joint {n} = fixed({a}, {b}, same_way: true)')
fix('waist_knit_fit','abdomen.waist','waist_knit.waist')
rev('waist_yaw','pelvis.waist','abdomen.waist'); rev('waist_roll','abdomen.roll','waist_cross.roll'); rev('waist_pitch','waist_cross.pitch','torso.pitch'); rev('neck_yaw','torso.neck','head.neck_axis')
fix('neck_fit','torso.neck','neck.neck'); fix('visor_fit','head.face','visor.face_seat'); fix('light_fit','head.face','light_ring.face_seat')
m=dict(big=0,mid=0,small=0,hip_motor=0)
def mot(k,n,a): fix(n,a,f'{k}[{m[k]}].seat'); m[k]+=1
fix('waist_yaw_motor','pelvis.waist_motor','mid_flat.seat'); mot('mid','waist_roll_motor','abdomen.motor'); mot('mid','waist_pitch_motor','torso.pitch_motor'); mot('small','neck_motor','torso.neck_motor')
for hi,(s,h) in enumerate((('left','l'),('right','r'))):
    q='' if h=='l' else '_r'
    rev(s+'_hip_pitch',f'pelvis.{s}_hip',f'hip_ball_{h}.hip{q}'); rev(s+'_hip_roll',f'hip_ball_{h}.roll',f'hip_cup_{h}.roll'); rev(s+'_hip_yaw',f'hip_cup_{h}.yaw',f'thigh_{h}.yaw')
    rev(s+'_knee',f'thigh_{h}.knee_axis{q}',f'shin_{h}.knee_axis{q}'); rev(s+'_ankle_pitch',f'shin_{h}.ankle{q}',f'ankle_ball_{h}.ankle{q}'); rev(s+'_ankle_roll',f'ankle_ball_{h}.ankle_roll',f'foot_{h}.ankle_roll')
    rev(s+'_shoulder_pitch',f'torso.{s}_shoulder',f'shoulder_ball_{h}.shoulder{q}'); rev(s+'_shoulder_roll',f'shoulder_ball_{h}.roll',f'arm_top_{h}.roll'); rev(s+'_shoulder_yaw',f'arm_top_{h}.yaw',f'upper_arm_{h}.yaw')
    rev(s+'_elbow',f'upper_arm_{h}.elbow_axis{q}',f'forearm_{h}.elbow_axis{q}'); rev(s+'_wrist_yaw',f'forearm_{h}.wrist_yaw',f'wrist_sleeve_{h}.wrist_yaw'); rev(s+'_wrist_pitch',f'wrist_sleeve_{h}.wrist{q}',f'hand_{h}.wrist{q}')
    fix(s+'_hip_ring_fit','pelvis.hip_mark'+('' if h=='l' else '_right'),f'hip_ring_{h}.hip_mark{q}'); fix(s+'_knee_knit_fit',f'thigh_{h}.knee_axis{q}',f'knee_knit_{h}.knee_axis{q}'); fix(s+'_knee_ring_fit',f'shin_{h}.knee_axis{q}',f'knee_ring_{h}.knee_axis{q}')
    fix(s+'_knee_gear_fit',f'shin_{h}.knee_axis{q}',f'knee_gear_{h}.knee_axis{q}')
    A(f'  joint {s}_knee_shaft_turn = revolute(thigh_{h}.spin, knee_shaft_{h}.spin, same_way: true, follows: {s}_knee, ratio: {1 if h=="l" else -1}, at: {2*H if h=="l" else -2*H} deg)')
    fix(s+'_sole_fit',f'foot_{h}.ankle_roll',f'sole_{h}.ankle_roll'); fix(s+'_elbow_knit_fit',f'upper_arm_{h}.elbow_axis{q}',f'elbow_knit_{h}.elbow_axis{q}')
    fix(s+'_wrist_ball_fit',f'hand_{h}.wrist{q}',f'wrist_ball_{h}.wrist{q}')
    mot('hip_motor',s+'_hip_pitch_motor',f'pelvis.{s}_motor'); mot('big',s+'_knee_motor',f'thigh_{h}.knee_motor')
    for a,b in(('hip_roll','hip_ball_%s.motor'),('hip_yaw','hip_cup_%s.yaw_motor'),('ankle_pitch','shin_%s.pitch_motor'),('ankle_roll','shin_%s.roll_motor'),('shoulder_roll','shoulder_ball_%s.motor')): mot('mid',f'{s}_{a}_motor',b%h)
    mot('mid',s+'_shoulder_pitch_motor',f'torso.{s}_motor')
    for a,b in(('shoulder_yaw','arm_top_%s.motor'),('elbow','upper_arm_%s.elbow_motor'),('wrist_yaw','forearm_%s.motor'),('wrist_pitch','wrist_sleeve_%s.motor')): mot('small',f'{s}_{a}_motor',b%h)
    A(f'  // {"왼손" if h=="l" else "오른손"} 쥐기: 손가락 전체가 한 동작을 따라 굽습니다')
    G0=9
    A(f'  joint {s}_grip = revolute(hand_{h}.finger0{q}, index[{hi}].base, same_way: true, limit: 0..80 deg, at: {G0} deg)')
    for i in(1,2,3): A(f'  joint {s}_{FL[i][0]} = revolute(hand_{h}.finger{i}{q}, {FL[i][0]}[{hi}].base, same_way: true, follows: {s}_grip, ratio: 1, at: {G0} deg)')
    t=0.4
    A(f'  joint {s}_thumb = revolute(hand_{h}.thumb{q}, thumb[{hi}].base, same_way: true, follows: {s}_grip, ratio: {t}, at: {round(G0*t,2)} deg)')
    for i in range(5):
        n=FL[i][0]; r=0.9 if i<4 else 0.7
        A(f'  joint {s}_{n}_tip = revolute({n}[{hi}].tip, {n}_tip[{hi}].base, same_way: true, follows: {s}_grip, ratio: {r}, at: {round(G0*r,2)} deg)')
        fix(f'{s}_{n}_pad_fit',f'{n}_tip[{hi}].base',f'{n}_pad[{hi}].base')
A('}'); open(P+'main.asm.txt','w').write('\n'.join(o)+'\n')
