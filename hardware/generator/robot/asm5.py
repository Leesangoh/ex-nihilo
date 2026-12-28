import json,math
S=json.load(open('WORK/humanoid/spec.json')); J={j['name']:dict(j) for j in S['joints']}
P='WORK/cad-5931/project/'
J['waist_roll'].update(lo_deg=-20,hi_deg=20); J['waist_yaw'].update(lo_deg=-75,hi_deg=75)
at=dict(waist_yaw=0,waist_roll=0,waist_pitch=0,neck_yaw=0); HP=2.5
for s,k in(('left',1),('right',-1)):
    J[s+'_knee'].update(lo_deg=0,hi_deg=120); J[s+'_elbow'].update(lo_deg=-120,hi_deg=0); J[s+'_ankle_pitch'].update(lo_deg=-40,hi_deg=35); J[s+'_hip_pitch'].update(lo_deg=-115)
    J[s+'_shoulder_roll'].update({'lo_deg':3,'hi_deg':110} if k>0 else {'lo_deg':-110,'hi_deg':-3})
    J[s+'_hip_roll'].update({'lo_deg':-8,'hi_deg':30} if k>0 else {'lo_deg':-30,'hi_deg':8}); J[s+'_hip_yaw'].update({'lo_deg':-30,'hi_deg':25} if k>0 else {'lo_deg':-25,'hi_deg':30}); J[s+'_hip_pitch'].update(hi_deg=25)
    at.update({s+'_hip_pitch':-HP,s+'_hip_roll':0,s+'_hip_yaw':0,s+'_knee':2*HP,s+'_ankle_pitch':-HP,s+'_ankle_roll':0,
      s+'_shoulder_pitch':3,s+'_shoulder_roll':6*k,s+'_shoulder_yaw':0,s+'_elbow':-13,s+'_wrist_yaw':74*k,s+'_wrist_pitch':0,s+'_wrist_side':0})
drop=round(740*(1-math.cos(math.radians(HP))),2)
EL0=at['left_elbow']
o=['partdown 2','assembly "1.6 m 휴머노이드" {']; A=o.append
for n in 'pelvis pelvis_knit abdomen waist_knit waist_cross torso chest_front chest_back neck neck_line'.split(): A(f'  use {n} = part("{n}.part")')
A('  // 머리: 목 관절 하나로만 붙어 있어 통째로 바꿀 수 있습니다')
A('  use head = part("head_b.part")'); A('  use head_glass = part("head_b_glass.part")'); A('  use head_camera = part("head_b_camera.part", copies: 2)'); A('  use head_blade_l = part("head_b_blade.part", mirror: yz)'); A('  use head_blade_r = part("head_b_blade.part")')
SDS='hip_fill hip_knit hip_seat hip_link hip_cup thigh thigh_plate knee_knit knee_crank knee_lever knee_axle knee_cap shin shin_plate ankle_ball foot foot_frame sole chest_wing shoulder_ball arm_top arm_plate elbow_plate upper_arm elbow_knit elbow_crank elbow_lever elbow_axle elbow_cap forearm forearm_plate wrist_sleeve wrist_ball'.split()
for n in SDS: A(f'  use {n}_l = part("{n}.part")'); A(f'  use {n}_r = part("{n}.part", mirror: yz)')
for n in('knee_rod','elbow_rod'):
    A(f'  use {n}_l = part("{n}.part", copies: 2)'); A(f'  use {n}_r = part("{n}.part", mirror: yz, copies: 2)')
for n,c in(('f',3),('m',11),('s',7),('xs',7)): A(f'  use m_{n} = part("motor_{n}.part", copies: {c})')
for n,c in(('ring_70',6),('ring_50',2),('needle_15',6),('ball_30',2),('needle_10',8),('ball_25',2),('joint_k',4),('joint_t',4),('joint_e',8),('hip_roll_pin',2),('ankle_pin',2)): A(f'  use {n} = part("{n}.part", copies: {c})')
for n in('body','cover','mid','front','carrier2','trim'): A(f'  use l_{n} = part("l_{n}.part", copies: 2)')
HU='chassis wrist_frame palm_shell palm_pad web camera camera_ring thumb_post thumb_muscle thumb_gear thumb_base thumb_mid_frame thumb_mid_shell thumb_tip_frame thumb_tip_shell thumb_tip_pad'.split()
FG=[('index','r','a'),('middle','r','b'),('ring','l','a'),('little','l','c')]
for h in 'lr':
    mi='' if h=='l' else ', mirror: yz'
    for n in HU: A(f'  use {n}_{h} = part("hand_{n}.part"{mi})')
    A(f'  use hand_ball_{h} = part("hand_wrist_ball.part"{mi})')
    for f,k,v in FG:
        for x,fl in(('root','root_'+f),('base','base_shell_'+v),('bone','mid_frame_'+v),('mid','mid_shell_'+v),('tip','tip_frame'),('tip_shell','tip_shell'),('tip_pad','tip_pad')): A(f'  use {f}_{x}_{h} = part("hand_{fl}.part"{mi})')
A('  // 무릎을 조금 굽힌 만큼 골반을 내려 발바닥을 바닥에 맞춥니다')
A(f'  frame floor = place(origin: [0, 0, -{drop}], z: [0, 0, 1], x: [0, -1, 0])'); A('  joint stand = fixed(floor, pelvis.base, same_way: true)')
def rev(name,a,b): j=J[name]; A(f"  joint {name} = revolute({a}, {b}, same_way: true, limit: {j['lo_deg']}..{j['hi_deg']} deg, at: {at[name]} deg)")
def fix(n,a,b): A(f'  joint {n} = fixed({a}, {b}, same_way: true)')
rev('waist_yaw','pelvis.waist','abdomen.waist'); rev('waist_roll','abdomen.roll','waist_cross.roll'); rev('waist_pitch','waist_cross.pitch','torso.pitch'); rev('neck_yaw','torso.neck','head.neck_axis')
fix('pelvis_knit_fit','pelvis.base','pelvis_knit.base'); fix('waist_knit_fit','abdomen.waist','waist_knit.waist'); fix('chest_front_fit','torso.pitch','chest_front.pitch'); fix('chest_back_fit','torso.pitch','chest_back.pitch'); fix('neck_fit','torso.neck','neck.neck'); fix('neck_line_fit','torso.neck','neck_line.neck'); fix('head_glass_fit','head.neck_axis','head_glass.neck_axis'); fix('head_blade_r_fit','head.neck_axis','head_blade_r.neck_axis'); fix('head_blade_l_fit','head.neck_axis','head_blade_l.neck_axis')
for i,y in((0,-30),(1,30)): A(f'  joint head_camera_fit_{i} = fixed(head.neck_axis, head_camera[{i}].seat, same_way: true, offset_a: place(origin: [64, {y}, 132], z: [0, 0, 1], x: [1, 0, 0]))')
m={}
def mot(k,n,a): i=m.get(k,0); m[k]=i+1; fix(n,a,f'm_{k}[{i}].seat')
fix('waist_yaw_bearing','abdomen.yaw_bearing','ring_70[0].seat'); fix('waist_roll_bearing','abdomen.roll_bearing','ring_70[1].seat')
mot('s','waist_yaw_motor','pelvis.waist_motor'); mot('m','waist_roll_motor','abdomen.motor'); mot('f','waist_pitch_motor','torso.pitch_motor'); mot('xs','neck_motor','torso.neck_motor')
for hi,(s,h) in enumerate((('left','l'),('right','r'))):
    q='' if h=='l' else '_r'
    rev(s+'_hip_pitch',f'pelvis.{s}_hip',f'hip_link_{h}.hip{q}'); rev(s+'_hip_roll',f'hip_link_{h}.roll',f'hip_cup_{h}.roll'); rev(s+'_hip_yaw',f'hip_cup_{h}.yaw',f'thigh_{h}.yaw')
    rev(s+'_knee',f'thigh_{h}.knee_axis{q}',f'shin_{h}.knee_axis{q}'); rev(s+'_ankle_pitch',f'shin_{h}.ankle{q}',f'ankle_ball_{h}.ankle{q}'); rev(s+'_ankle_roll',f'ankle_ball_{h}.ankle_roll',f'foot_{h}.ankle_roll')
    rev(s+'_shoulder_pitch',f'torso.{s}_shoulder',f'shoulder_ball_{h}.shoulder{q}'); rev(s+'_shoulder_roll',f'shoulder_ball_{h}.roll',f'arm_top_{h}.roll'); rev(s+'_shoulder_yaw',f'arm_top_{h}.yaw',f'upper_arm_{h}.yaw')
    rev(s+'_elbow',f'upper_arm_{h}.elbow_axis{q}',f'forearm_{h}.elbow_axis{q}'); rev(s+'_wrist_yaw',f'forearm_{h}.wrist_yaw',f'wrist_sleeve_{h}.wrist_yaw'); rev(s+'_wrist_pitch',f'wrist_sleeve_{h}.wrist{q}',f'wrist_ball_{h}.wrist{q}'); rev(s+'_wrist_side',f'wrist_ball_{h}.wrist_side',f'chassis_{h}.wrist_side')
    fix(s+'_hip_fill_fit','pelvis.base',f'hip_fill_{h}.base'); fix(s+'_hip_knit_fit','pelvis.base',f'hip_knit_{h}.base'); fix(s+'_hip_seat_fit',f'hip_link_{h}.hip{q}',f'hip_seat_{h}.hip{q}'); fix(s+'_chest_wing_fit','torso.pitch',f'chest_wing_{h}.pitch{q}')
    fix(s+'_thigh_plate_fit',f'thigh_{h}.yaw',f'thigh_plate_{h}.yaw'); fix(s+'_shin_plate_fit',f'shin_{h}.knee_axis{q}',f'shin_plate_{h}.knee_axis{q}'); fix(s+'_sole_fit',f'foot_{h}.ankle_roll',f'sole_{h}.ankle_roll')
    fix(s+'_hip_roll_far_bearing',f'hip_link_{h}.far_bearing',f'needle_15[{hi}].seat'); fix(s+'_hip_roll_far_pin',f'hip_cup_{h}.roll_pin',f'hip_roll_pin[{hi}].seat'); fix(s+'_hip_yaw_bearing',f'hip_cup_{h}.yaw_bearing',f'ring_70[{2+hi}].seat'); fix(s+'_foot_frame_fit',f'foot_{h}.ankle_roll',f'foot_frame_{h}.ankle_roll'); fix(s+'_ankle_pin_fit',f'foot_frame_{h}.ankle_roll',f'ankle_pin[{hi}].seat')
    fix(s+'_ankle_front_bearing',f'ankle_ball_{h}.front_bearing',f'needle_10[{2*hi}].seat'); fix(s+'_ankle_back_bearing',f'ankle_ball_{h}.back_bearing',f'needle_10[{2*hi+1}].seat'); fix(s+'_shoulder_pitch_bearing',f'torso.{s}_ring_seat',f'ring_50[{hi}].seat'); fix(s+'_shoulder_roll_bearing',f'shoulder_ball_{h}.far_bearing',f'ball_30[{hi}].seat')
    fix(s+'_arm_plate_fit',f'arm_top_{h}.roll',f'arm_plate_{h}.roll'); fix(s+'_forearm_plate_fit',f'forearm_{h}.elbow_axis{q}',f'forearm_plate_{h}.elbow_axis{q}')
    fix(s+'_elbow_plate_fit',f'upper_arm_{h}.yaw',f'elbow_plate_{h}.yaw'); fix(s+'_elbow_knit_fit',f'upper_arm_{h}.yaw',f'elbow_knit_{h}.yaw'); fix(s+'_knee_knit_fit',f'thigh_{h}.yaw',f'knee_knit_{h}.yaw')
    side_='왼쪽' if h=='l' else '오른쪽'
    for jn,up,lo,no,ea in(('elbow',f'upper_arm_{h}',f'forearm_{h}','위팔에 가로로 누운 액추에이터',EL0),('knee',f'thigh_{h}',f'shin_{h}','허벅지 액추에이터',2*HP)):
        A(f'  // {side_} {"팔꿈치" if jn=="elbow" else "무릎"}: {no}의 크랭크가 곧은 연결봉 두 개로 아래쪽 판을 1:1로 돌립니다. 한 봉이 밀 때 다른 봉이 당깁니다')
        A(f'  joint {s}_{jn}_crank_turn = revolute({up}.crank{q}, {jn}_crank_{h}.crank{q}, same_way: true, follows: {s}_{jn}, ratio: 1, at: {ea} deg)')
        fix(f'{s}_{jn}_lever_fit',f'{lo}.{jn}_axis{q}',f'{jn}_lever_{h}.{jn}_axis{q}'); fix(f'{s}_{jn}_axle_fit',f'{lo}.{jn}_axis{q}',f'{jn}_axle_{h}.{jn}_axis{q}'); fix(f'{s}_{jn}_cap_fit',f'{lo}.{jn}_axis{q}',f'{jn}_cap_{h}.{jn}_axis{q}')
        bn,bj,bi=('needle_10','joint_e',4) if jn=='elbow' else ('needle_15','joint_k',2)
        for k_,e in enumerate(('','_b')):
            A(f'  joint {s}_{jn}_rod{e}_turn = revolute({jn}_crank_{h}.pin_top{e}{q}, {jn}_rod_{h}[{k_}].pin_top{q}, same_way: true, follows: {s}_{jn}, ratio: -1, at: {-ea} deg)')
            T_,L_=(f'{bj}[{4*hi+2*k_}]',f'{bj}[{4*hi+2*k_+1}]') if jn=='elbow' else (f'joint_t[{2*hi+k_}]',f'joint_k[{2*hi+k_}]'); fix(f'{s}_{jn}_top_joint{e}',f'{jn}_rod_{h}[{k_}].pin_top{q}',T_+'.seat'); fix(f'{s}_{jn}_low_joint{e}',f'{jn}_rod_{h}[{k_}].pin_low{q}',L_+'.seat')
        for k_,e in enumerate(('in','out')): fix(f'{s}_{jn}_bearing_{e}',f'{up}.bearing_{e}{q}',f'{bn}[{bi+2*hi+k_}].seat')
    fix(s+'_arm_yaw_bearing',f'upper_arm_{h}.yaw_bearing',f'ring_70[{4+hi}].seat'); fix(s+'_wrist_yaw_bearing',f'forearm_{h}.wrist_bearing',f'ball_25[{hi}].seat')
    mot('f',s+'_hip_pitch_motor',f'pelvis.{s}_motor'); 
    for n in('body','cover','mid','front','trim'): fix(f'{s}_knee_unit_{n}',f'thigh_{h}.knee_unit',f'l_{n}[{hi}].o')
    A(f'  joint {s}_knee_unit_turn = revolute(thigh_{h}.knee_unit, l_carrier2[{hi}].o, same_way: true, follows: {s}_knee, ratio: {-1 if h=="l" else 1}, at: {(-1 if h=="l" else 1)*2*HP} deg)')
    for a,b in(('hip_roll','hip_link_%s.motor'),('ankle_pitch','shin_%s.pitch_motor'),('shoulder_roll','shoulder_ball_%s.motor'),('elbow','upper_arm_%s.elbow_motor')): mot('m',f'{s}_{a}_motor',b%h+q)
    mot('m',s+'_shoulder_pitch_motor',f'torso.{s}_motor')
    for a,b in(('hip_yaw','hip_cup_%s.yaw_motor'),('ankle_roll','shin_%s.roll_motor'),('shoulder_yaw','arm_top_%s.motor')): mot('s',f'{s}_{a}_motor',b%h+q)
    for a,b in(('wrist_yaw','forearm_%s.motor'),('wrist_pitch','wrist_sleeve_%s.pitch_motor'),('wrist_side','wrist_sleeve_%s.side_motor')): mot('xs',f'{s}_{a}_motor',b%h+q)
    A(f'  // {"왼손" if h=="l" else "오른손"}: 네 손가락은 쥐기 하나를 따라 굽고, 엄지는 따로 돌립니다'); G0=16; TT,TL=41,52; F='' if h=='l' else '_flip'
    fix(f'{s}_hand_ball_seat',f'chassis_{h}.base',f'hand_ball_{h}.base')
    for n in 'wrist_frame palm_shell palm_pad web'.split(): fix(f'{s}_{n}_seat',f'chassis_{h}.base',f'{n}_{h}.base')
    fix(s+'_camera_seat',f'chassis_{h}.camera',f'camera_{h}.seat'); fix(s+'_camera_ring_seat',f'chassis_{h}.ring_seat',f'camera_ring_{h}.seat')
    for f,k,v in FG:
        R0={'index':.9,'middle':1,'ring':1.08,'little':1.15}[f]
        fix(f'{s}_{f}_swing',f'chassis_{h}.{f}_swing',f'{f}_root_{h}.swing')
        if f=='index': A(f'  joint {s}_grip = revolute({f}_root_{h}.tip{F}, {f}_base_{h}.base{F}, same_way: true, limit: 0..70 deg, at: {G0} deg)')
        else: A(f'  joint {s}_{f}_bend = revolute({f}_root_{h}.tip{F}, {f}_base_{h}.base{F}, same_way: true, follows: {s}_grip, ratio: {R0}, at: {round(G0*R0,2)} deg)')
        A(f'  joint {s}_{f}_curl = revolute({f}_base_{h}.tip{F}, {f}_bone_{h}.base{F}, same_way: true, follows: {s}_grip, ratio: {round(R0*1.08,3)}, at: {round(G0*R0*1.08,2)} deg)')
        A(f'  joint {s}_{f}_end = revolute({f}_bone_{h}.tip{F}, {f}_tip_{h}.base{F}, same_way: true, follows: {s}_grip, ratio: {round(R0*.65,3)}, at: {round(G0*R0*.65,2)} deg)')
        fix(f'{s}_{f}_mid_seat',f'{f}_bone_{h}.base',f'{f}_mid_{h}.base')
        for x in('tip_shell','tip_pad'): fix(f'{s}_{f}_{x}_seat',f'{f}_tip_{h}.base',f'{f}_{x}_{h}.base')
    A(f'  joint {s}_thumb_turn = revolute(chassis_{h}.thumb_post{F}, thumb_post_{h}.base{F}, same_way: true, limit: 40..112 deg, at: {TT} deg)')
    A(f'  joint {s}_thumb_lift = revolute(thumb_post_{h}.tip{F}, thumb_base_{h}.base{F}, same_way: true, limit: 20..70 deg, at: {TL} deg)')
    A(f'  joint {s}_thumb_bend = revolute(thumb_base_{h}.tip{F}, thumb_mid_frame_{h}.base{F}, same_way: true, follows: {s}_grip, ratio: 0.35, at: {round(G0*.35,2)} deg)')
    A(f'  joint {s}_thumb_end = revolute(thumb_mid_frame_{h}.tip{F}, thumb_tip_frame_{h}.base{F}, same_way: true, follows: {s}_grip, ratio: 0.35, at: {round(G0*.35,2)} deg)')
    fix(s+'_thumb_muscle_seat',f'thumb_post_{h}.base',f'thumb_muscle_{h}.base'); fix(s+'_thumb_gear_seat',f'thumb_base_{h}.gear',f'thumb_gear_{h}.base'); fix(s+'_thumb_mid_seat',f'thumb_mid_frame_{h}.base',f'thumb_mid_shell_{h}.base')
    for x in('tip_shell','tip_pad'): fix(f'{s}_thumb_{x}_seat',f'thumb_tip_frame_{h}.base',f'thumb_{x}_{h}.base')
A('}'); open(P+'main.asm.txt','w').write('\n'.join(o)+'\n'); print(m)
