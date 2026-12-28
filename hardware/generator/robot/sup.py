import math
p=open('parts5_v1.py').read()
def Q(a,b,n=None):
    global p
    if a not in p: raise SystemExit('MISSING '+a[:140])
    if n and p.count(a)!=n: raise SystemExit(f'{p.count(a)} times '+a[:100])
    p=p.replace(a,b)
Q("[784.2,0,0,140,40,90.2,.42]]","[784.2,0,0,140,40,90.4,.42],[767.4,0,0,139.2,40,88.6,.36]]",1)
Q("[(0,784),(220,784),(220,960),(0,960)],15.6,130,'엉덩이 받침이 도는 자리'","[(0,760),(220,760),(220,960),(0,960)],15.6,130,'엉덩이 받침이 도는 자리'",1)
Q("[(47,784),(220,784),(220,900),(47,900)],15.9","[(47,760),(220,760),(220,900),(47,900)],15.9",1); Q("[(40,784),(120,784),(120,830),(40,830)],15.8","[(40,760),(120,760),(120,830),(40,830)],15.8",1)
Q("part('hip_seat','엉덩이 천',b+","part('hip_seat','엉덩이 천',b+bore('yaw_room','z',f'[{H}, 0]',37,760,788,'다리 회전 액추에이터 자리')+",1)
# ---- waist yaw ring bearing round the motor, z 924 to 932
Q("column = extrude(column_plan, 58)","column = extrude(column_plan, 50)")
Q("bore('yaw_pocket','z','[0, 0]',33.4,892,930,'허리 회전 액추에이터 자리')","cyl('sleeve','z','[0, 0]',35,918,934,'허리 회전 베어링 안쪽 고리가 앉는 목')+bore('yaw_pocket','z','[0, 0]',33.4,892,935,'허리 회전 액추에이터 자리')",1)
Q("(-40.4,930)],-39.4,39.4)","(-40.4,930)],-39.4,39.4)+bore('bearing_room','z','[0, 0]',47.2,921,931)",1)
Q("b+=pcut('slot_l','y',[(20,WZ-8)","b+=cyl('skirt','z','[0, 0]',46.5,922.4,948.9,'허리 회전 베어링 바깥 고리를 감싸는 치마')+bore('bearing_seat','z','[0, 0]',43,920,932)+bore('motor_top','z','[0, 0]',36.5,931,948.1)\nb+=pcut('slot_l','y',[(20,WZ-8)",1)
Q("bore('motor_room','z','[0, 0]',34,928,952,","bore('motor_room','z','[0, 0]',47.2,926,952,",1)
Q("part('abdomen','허리 받침',b+","part('abdomen','허리 받침',b+fz('yaw_bearing',[0,0,928])+fy('roll_bearing',[0,-35,WZ])+",1)
# ---- waist roll ring bearing in front of the motor, y -39 to -31
Q("bore('room','y',f'[0, {WZ}]',56.5,-46,11.5,'십자축이 움직이는 공간')","bore('room','y',f'[0, {WZ}]',56.5,-48,11.5,'십자축이 움직이는 공간')+RING",1)
Q("b=ball('liner',0,WZ,62,","RING=cyl('mount','y',f'[0, {WZ}]',57.5,-24.5,-19,'허리 좌우 액추에이터 앞쪽을 잡는 고리')+cyl('mount_front','y',f'[0, {WZ}]',54,-28,-24)+cyl('bearing_wall','y',f'[0, {WZ}]',47.6,-39,-27,'허리 좌우 베어링을 감싸는 벽')+bore('ring_seat','y',f'[0, {WZ}]',43,-41,-31)+bore('ring_shoulder','y',f'[0, {WZ}]',42.3,-32,-19)+pcut('window_l','y',[(39.6,WZ-27),(62,WZ-33),(62,WZ+33),(39.6,WZ+27)],-41,-18,'십자축 팔이 좌우로 움직이는 창')+pcut('window_r','y',[(-39.6,WZ-27),(-62,WZ-33),(-62,WZ+33),(-39.6,WZ+27)],-41,-18)+pcut('cable_window','y',[(30,WZ-7.8),(50,WZ-7.8),(50,WZ+7.8),(30,WZ+7.8)],-26,-17)\nb=ball('liner',0,WZ,62,",1)
Q("cut(above: xz(45.5))","cut(above: xz(47))",1)
Q("ball('liner_room',0,WZ,66,","ball('liner_room',0,WZ,68.8,",1)
i=p.index("b=f'''  // 액추에이터 출력에 붙는 판과 양옆 팔"); j=p.index("+cyl('pin_l','x',f'[0, {WZ}]',8.5,48,71.5)")
p=p[:i]+"""b=cyl('hub','y',f'[0, {WZ}]',34.9,-39.5,-30.8,'액추에이터 출력에 붙고 베어링 안쪽 고리를 끼우는 원판')+f'''  // 양옆 팔
  sketch bar_plan on xz(39.4) {{ bar = rect(98, 16, center: [0, {WZ}], corner: 4) }}
  bar = extrude(bar_plan, 6)
  sketch arm_plan on xz(-8.5) {{ left = rect(8, 16, center: [48.2, {WZ}])
    right = rect(8, 16, center: [-48.2, {WZ}]) }}
  arms = extrude(arm_plan, 48)
'''"""+p[j:]
Q("floor_plan on xy(949.2)","floor_plan on xy(948.1)",1); Q("extrude(floor_plan, 0.7)","extrude(floor_plan, 0.8)",1)
Q("+bore('link_room','x','[18, 830]',31,46.7,55)\npart('hip_knit'","+bore('link_room','x','[0, 830]',51.5,46.7,55)+pcut('finger_room','y',[(54,808),(80,808),(80,852),(54,852)],-47.5,-31.5)\npart('hip_knit'",1)
Q("part('hip_fill','사타구니 천',b+","part('hip_fill','사타구니 천',b+bore('fill_arm_room','x','[0, 830]',51.5,46,55)+",1)
# ---- hip roll: arm of the hip link reaches in front, needle bearing 15 x 28 x 13
Q("part('hip_link','고관절 뒤 받침',b+","""b+=\"\"\"  // 다리 앞쪽까지 뻗어 좌우 벌림 축의 반대편을 잡는 팔
  sketch arm_plan on yz(47.6) { arm = polygon([[-46, 813], [12.8, 808], [12.8, 852], [-46, 847]]) }
  arm = extrude(arm_plan, 6.4)
\"\"\"+f\"\"\"  sketch finger_plan on xz(33) {{ outline = polygon([[47.6, 813], [{H}, 811.6], [{H}, 848.4], [47.6, 847]]) + circle(r: 18.4, center: [{H}, 830]) }}
  finger = extrude(finger_plan, 13)
\"\"\"+bore('needle_seat','y',f'[{H}, 830]',14,-47,-32,'바늘 베어링 자리')
part('hip_link','고관절 뒤 받침',b+fy('far_bearing',[H,-39.5,830])+""",1)
Q("AL,G,250,MC,MCA)","AL,G,330,MC,MCA)",1)
Q("part('hip_cup','고관절 앞 받침',b+","""b+=pcut('finger_way','y',[(H+9.6,847),(H+9.6-56,879),(38,872),(36,800),(H+2.7,811)],-47.4,-31.6,'반대편을 잡는 팔이 도는 틈')+bore('finger_eye','y',f'[{H}, 830]',19.4,-47.4,-31.6)+bore('pin_hole','y',f'[{H}, 830]',7.5,-70,-20,'반대편 축 구멍')
b+=cyl('yaw_sleeve','z',f'[{H}, 0]',35,744,784.6,'다리 회전 베어링 안쪽 고리가 앉는 목')+bore('sleeve_in','z',f'[{H}, 0]',33.4,743,784.6)
b+=pcut('plate_way_back','z',[(H+20,15),(H+90,15),(H+90,45),(H+20,45)],760,785,None,sub=f' - circle(r: 48.5, center: [{H}, 0])')
part('hip_cup','고관절 앞 받침',b+fy('roll_pin',[H,-40,830])+fz('yaw_bearing',[H,0,750])+""",1)
Q("AL,G,220,MC,MCA)","AL,G,290,MC,MCA)",1)
Q("bore('yaw_pocket','z',f'[{H}, 0]',33.4,728,764,'다리 회전 액추에이터 자리')","bore('yaw_pocket','z',f'[{H}, 0]',35.6,728,765,'다리 회전 액추에이터 자리')+bore('yaw_seat','z',f'[{H}, 0]',43,746,766,'다리 회전 베어링 바깥 고리 자리')",1)
# ---- ankle roll: pin in two needle bearings, metal frame in the shoe
i=p.index("b=ball('knit',H,90,26.6,"); j=p.index("part('ankle_ball'",i)
p=p[:i]+"""b=ball('knit',H,90,26.6,'천으로 감싼 발목 공')+pcut('slot','y',[(H-21,58),(H+21,58),(H+11.2,84),(H-11.2,84)],-9.8,9.8,'발에서 올라온 기둥이 좌우로 움직이는 틈')+bore('eye_room','y',f'[{H}, 90]',10.4,-9.8,9.8)+pcut('slot_low','y',[(H-22,56),(H+22,56),(H+14.8,79.4),(H-14.8,79.4)],-15,15)
b+=bore('pin_way','y',f'[{H}, 90]',7,-22.4,22.4,'바늘 베어링 두 개의 자리')+fy('front_bearing',[H,-16.2,90])+fy('back_bearing',[H,16.2,90])
"""+p[j:]
Q("cyl('post','z',f'[{H}, 0]',8,46,72,'발목 공 안으로 들어가는 기둥')+f'  color post.sides \"{G}\"\\n  color ankle_room \"{G}\"\\n'","pcut('frame_room','z',[(H-24.5,-105.5),(H+24.5,-105.5),(H+24.5,28.5),(H-24.5,28.5)],12,20.4,'금속 받침 자리')+pcut('post_room','z',[(H-9.6,-15.6),(H+9.6,-15.6),(H+9.6,15.6),(H-9.6,15.6)],18,80,'발목 기둥 자리')+f'  color ankle_room \"{G}\"\\n'",1)
Q("PA,W,380,SC,SHA)","PA,W,280,SC,SHA)",1)
Q("b=shoe('신발과 같은 몸을 잘라 옆면이 이어집니다')","""b=f'''  // 발바닥 힘을 발목 축으로 보내는 금속 받침
  sketch plate_plan on xy(14) {{ plate = rect(48, 133, center: [{H}, -38.5], corner: 12) - rect(20, 44, center: [{H}, -68], corner: 8) }}
  plate = extrude(plate_plan, 6)
  sketch post_plan on xy(19) {{ post = rect(16, 28, center: [{H}, 0], corner: 3) }}
  post = extrude(post_plan, 57)
  sketch neck_plan on xy(74) {{ neck = rect(16, 19, center: [{H}, 0], corner: 2) }}
  neck = extrude(neck_plan, 15)
'''+cyl('eye','y',f'[{H}, 90]',9.4,-9.5,9.5)+bore('pin_hole','y',f'[{H}, 90]',5,-12,12)
part('foot_frame','발 받침',b+fy('ankle_roll',[H,0,90]),AL,G,160,MC,MCA)
b=shoe('신발과 같은 몸을 잘라 옆면이 이어집니다')""",1)
# ---- shoulder pitch ring 50 x 66 x 8, motor 10 mm further in
Q("((SX-120.2,SX-50) if k>0 else (50-SX,120.2-SX))","((SX-130.2,SX-66) if k>0 else (66-SX,130.2-SX))",1)
Q("((SX-70,SX-56) if k>0 else (56-SX,70-SX))","((SX-80,SX-66) if k>0 else (66-SX,80-SX)))+(pcut('cable_low','x',[(-7.6,1290),(7.6,1290),(7.6,1244),(-7.6,1244)],66-SX,80-SX) if k<0 else '')+bore(f'{s_}_ring','x','[0, 1290]',33,*((SX-67,SX-56) if k>0 else (56-SX,67-SX)),'어깨 앞뒤 베어링 자리')+bore(f'{s_}_neck_way','x','[0, 1290]',27.5,*((SX-58,SX-20) if k>0 else (20-SX,58-SX)))+frame(f'{s_}_ring_seat',[(SX-61)*k,0,1290],[1,0,0],[0,-1,0]",1)
Q("frame(f'{s_}_motor',[(SX-88)*k,0,1290]","frame(f'{s_}_motor',[(SX-98)*k,0,1290]",1)
Q("cyl('neck','x','[0, 1290]',16.5,144.2,160,","cyl('ring_neck','x','[0, 1290]',25,132.3,143.4,'베어링 안쪽 고리에 끼우는 목')+cyl('neck','x','[0, 1290]',18,143,160,",1)
# ---- shoulder roll far side 30 x 42 x 7
Q("+bore('pin_hole','y','[200, 1290]',15,-60,60,'바깥 외피를 잡는 축 구멍')","+bore('pin_hole','y','[200, 1290]',15.6,-60,60,'바깥 외피를 잡는 축 구멍')+bore('far_seat','y','[200, 1290]',21,32,43,'어깨 벌림 축 반대편 베어링 자리')+fy('far_bearing',[200,39.5,1290])",1)
Q("cyl('pin_b','y','[200, 1290]',14.4,32.6,55,'뒤쪽 축')","cyl('pin_b','y','[200, 1290]',15,32.6,55,'뒤쪽 축, 베어링에 끼웁니다')",1)
Q("part('arm_plate','위팔 갑옷판',b+fy('roll',[200,0,1290]),PA,W,130,SC,SHA)","part('arm_plate','위팔 갑옷판',b+fy('roll',[200,0,1290]),AL,W,260,MC,MCA,extra='  // why: 어깨 벌림 축을 앞뒤로 잡는 판이라 플라스틱 대신 알루미늄을 씁니다. 안쪽 살을 덜어 낸 무게입니다\\n')",1)
Q("AL,W,200,MC,MCA)","AL,W,220,MC,MCA)",1)
# ---- shoulder yaw far side 30 x 42 x 7 under the elbow motor
Q("bore('stem_way','z','[200, 0]',17,1078,1090)","bore('stem_way','z','[200, 0]',16.4,1070,1090)+bore('far_seat','z','[200, 0]',21,1078,1087,'위팔 회전 축 반대편 베어링 자리')+fz('far_bearing',[200,0,1083.5])",1)
Q("cyl('stem','z','[200, 0]',14,1062,1090.6,","cyl('stem','z','[200, 0]',15,1062,1090.6,",1)
# ---- bearings and pins
p=p.rstrip()+"""
# ---------- support bearings (bought), outer form only
def bearing(fn,title,d,D,w,mass,des):
    m=(d+D)/2
    b=f'''  // 바깥 고리와 안쪽 고리
  sketch outer_plan on xy({-w/2:g}) {{ outer = circle(d: {D}) - circle(d: {m+(D-d)*.09:.2f}) }}
  outer = extrude(outer_plan, {w})
  sketch inner_plan on xy({-w/2:g}) {{ inner = circle(d: {m-(D-d)*.09:.2f}) - circle(d: {d}) }}
  inner = extrude(inner_plan, {w})
  sketch rollers_plan on xy({-w/2+1:g}) {{ rollers = circle(d: {m+(D-d)*.1:.2f}) - circle(d: {m-(D-d)*.1:.2f}) }}
  rollers = extrude(rollers_plan, {w-2})
'''
    part(fn,title,b+fz('seat',[0,0,0]),ST,'#8C9196',mass,'bought',extra=f'  designation "{des}"\\n  // rough: 구름알은 한 덩어리 고리로 그렸습니다\\n')
bearing('ring_70','교차 롤러 베어링 70',70,86,8,100,'crossed roller ring 70 x 86 x 8')
bearing('ring_50','교차 롤러 베어링 50',50,66,8,80,'crossed roller ring 50 x 66 x 8')
bearing('needle_15','바늘 베어링 15',15,28,13,34,'NA4902, 15 x 28 x 13')
bearing('ball_30','볼 베어링 30',30,42,7,26,'6806, 30 x 42 x 7')
bearing('needle_10','바늘 베어링 10',10,14,12,6,'HK1012, 10 x 14 x 12')
part('hip_roll_pin','고관절 반대편 축',cyl('pin','z','[0, 0]',7.5,-18,18)+"  soft = chamfer(edges(pin.top, pin.sides), 0.8)\\n"+fz('seat',[0,0,0]),ST,G,50,'made by machine then heat_treat',['made by machine, material "17-4PH stainless"'])
part('ankle_pin','발목 좌우 축',cyl('pin','z','[0, 0]',5,-22.2,22.2)+"  soft = chamfer(edges(pin.top, pin.sides), 0.6)\\n"+fz('seat',[0,0,0]),ST,'#8C9196',27,'made by machine then heat_treat',['made by machine, material "17-4PH stainless"'])
"""

# ==== motors of 24 Dec 09:30: M +4, S +4, XS +4, F +1 mm long
Q("json.load(open('WORK/humanoid/actuators_family.json'))","json.load(open('WORK/cadgen/fam_used.json'))",1)
i=p.index("def motor("); j=p.index("for k,t in(('F',")
p=p[:i]+"""def motor(fn,title,u):
    r=lambda v:round(v,2); L_=u['length']; z0=-L_/2; mf=z0+u['mount_face_z']; mt=u['mounting']; ou=u['output']; o0=ou['bolts'][0]; lp=mt.get('locating_pins'); dw=ou.get('dowels'); cb=u['cable']
    hn=re.match(r'(\\d+) x (M[\\d.]+) on ([\\d.]+)',mt['holes']); flush=u['mount_face_z']==L_
    b=f'''  // 몸통, 실제로 그린 유닛의 바깥 크기와 같습니다
  sketch can_plan on xy({r(z0)}) {{ outline = circle(d: {u['body_d']}) }}
  can = extrude(can_plan, {r(u['mount_face_z']-1)})
  soft = fillet(edges(can.bottom, can.sides), 3)
  // 고정하는 앞 테두리
  sketch rim_plan on xy({r(mf-9)}) {{ outline = circle(d: {u['outer_d']}) }}
  rim = extrude(rim_plan, 9)
'''
    if not flush: b+=f'''  sketch pilot_plan on xy({r(mf)}) {{ outline = circle(d: {mt['pilot_d']}) }}
  pilot = extrude(pilot_plan, {mt['pilot_height']-.2:.2f})
  sketch out_plan on xy({r(mf)}) {{ outline = circle(d: {ou['turning_d']}) }}
  output = extrude(out_plan, {r(L_-u['mount_face_z'])})
'''
    else: b+=f'''  // 도는 출력면과 테두리 사이의 틈
  sketch gap_plan on xy({r(mf)}) {{ outline = circle(d: {ou['turning_d']+1}) - circle(d: {ou['turning_d']}) }}
  gap = cut(gap_plan, depth: 1.2)
'''
    top='output' if not flush else 'rim'
    b+=f"  mount_holes = hole(rim.top, at: ring(center: [0, 0], d: {hn.group(3)}, count: {hn.group(1)}, start: 15 deg), d: {float(hn.group(2)[1:])*.84:.2f}, depth: 7)\\n"
    if lp: b+=f"  mount_pins = hole(rim.top, at: ring(center: [0, 0], d: {lp['circle_d']}, count: 2, start: {lp['at_deg'][0]} deg), d: {lp['d']}, depth: {lp['depth']})  // 위치 핀 자리\\n"
    b+=f"  link_holes = hole({top}.top, at: ring(center: [0, 0], d: {o0['circle_d']}, count: {o0['count']}, start: {o0['start_deg']} deg), d: {float(o0['thread'][1:])*.84:.2f}, depth: {o0['depth']})\\n"
    if dw and dw['circle_d']!=o0['circle_d']: b+=f"  link_pins = hole({top}.top, at: ring(center: [0, 0], d: {dw['circle_d']}, count: {dw['count']}, start: {dw['start_deg']} deg), d: {dw['d']}, depth: {dw['depth']})\\n"
    b+=f'''  bore = hole({top}.top, at: [0, 0], d: {ou['centre_bore_d']}, depth: 12)
  // 전선이 나가는 턱, 실제 유닛의 전선 고정대는 {cb['stands_out_mm']} mm까지 나와서 몸에 맞는 짧은 형이 필요합니다
  sketch cable_plan on xy({r(z0+cb['z'][0])}) {{ outline = rect(13, 14, center: [0, {r(-u['body_d']/2-3.5+7)}]) }}
  cable = extrude(cable_plan, {r(cb['z'][1]-cb['z'][0])})
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
'''
    part(fn,title,b,AL,MT,round(1000*u['mass']),'bought',extra=f'  designation "{title}"\\n  // why: 속 부품은 관절 액추에이터 설계에 따로 있고, 여기서는 바깥 모양과 무게만 씁니다\\n')
"""+p[j:]
def T(a,b,n=1): Q(a,b,n)
# waist
T("33.4,892,935,'허리 회전 액추에이터 자리'","33.4,889.4,935,'허리 회전 액추에이터 자리'"); T("fz('waist_motor',[0,0,921])","fz('waist_motor',[0,0,919])")
T("frame('motor',[0,0,WZ],[0,-1,0],[0,0,1])","frame('motor',[0,1.4,WZ],[0,-1,0],[0,0,1])"); T("bore('motor_pocket','y',f'[0, {WZ}]',42.2,11,32.2,","bore('motor_pocket','y',f'[0, {WZ}]',42.2,11,33.8,"); T("],-26,-17)","],-27,-11)")
# hip
T("cyl('drum','y',f'[{H}, 830]',44,16.8,30,","cyl('drum','y',f'[{H}, 830]',44,13.4,30,"); T("42.2,16.6,28.8,","42.2,13,28.8,"); T("],16.6,30,'전선 턱이 지나가는 홈')","],13,31,'전선 턱이 지나가는 홈')")
T("cyl('flange','x','[18, 830]',30,46.8,54,","cyl('flange','x','[18, 830]',30,47.4,54,")
T("frame('motor',[H,47.2,830]","frame('motor',[H,45.3,830]"); T("frame('motor_r',[H,47.2,830]","frame('motor_r',[H,45.3,830]")
T("(0,960)],15.6,130,'엉덩이 받침이 도는 자리'","(0,960)],12.6,130,'엉덩이 받침이 도는 자리'"); T("cyl('hub','y',f'[{H}, 830]',20,8,16.8,","cyl('hub','y',f'[{H}, 830]',20,8,13.1,")
T("33.4,764,784.6,'다리 회전 액추에이터 자리'","33.4,764,786.6,'다리 회전 액추에이터 자리'"); T("35,744,784.6,","35,744,786.6,"); T("33.4,743,784.6)","33.4,743,786.6)")
T("fzm('yaw_motor',[H,0,757.2])","frame('yaw_motor',[H,0,757.3],[0,0,-1],[-1,0,0])+frame('yaw_motor_r',[H,0,757.3],[0,0,-1],[1,0,0])"); T("35.6,728,765,","35.6,727.8,765,"); T("37,760,788,","37,760,789,")
T("yz(-16.6","yz(-16.6") if False else None
# calf
T("42.2,300,361,'발목 앞뒤","42.2,298.9,363.6,'발목 앞뒤"); T("33.3,244.6,300.2,","33.3,240.2,299.2,"); T("40.5,345,362)","40.5,345,363.6)"); T("32,286,300)","32,284,299.2)"); T("[H+.5,9,330.4]","[H+.5,9,331.3]"); T("[H+.3,4,272]","[H+.3,4,269.6]")
# neck
T("24.8,1316,1368,'목 회전","24.8,1314.8,1369.2,'목 회전"); T("25,1350,1367.6,'목 회전","25,1350,1369.4,'목 회전"); T("23,1354,1366)","23,1354,1369)")
# shoulder, arm
T("'베어링 안쪽 고리에 끼우는 목'","'베어링 안쪽 고리에 끼우는 목'"); T("25,132.3,143.4,","25,134.2,143.4,"); T("((SX-80,SX-66) if k>0 else (66-SX,80-SX))","((SX-85,SX-66) if k>0 else (66-SX,85-SX))"); T("(-7.6,1244)],66-SX,80-SX)","(-7.6,1244)],66-SX,85-SX)")
T("33.6,1088.5,1217,","33.6,1088.5,1218,"); T("'액추에이터를 잡는 기둥'","'액추에이터를 잡는 기둥'"); T("15,1062,1090.6,","15,1062,1088.9,")
T("24.8,822.4,974.5,'손목 액추에이터 세 개의 자리'","24.8,822.4,986.2,'손목 액추에이터 세 개의 자리'"); T("22.8,830,972)","22.8,830,984)"); T("26.5,913,920)","26.5,918.6,925.6)"); T("26.5,863,870)","26.5,864.4,871.4)")
T("fzm('motor',[200,0,948.6])","fzm('motor',[200,0,958.8])"); T("[200,0,898.2]","[200,0,904.6]"); T("[200,0,848]","[200,0,850.4]")
fanp=lambda r,a0,a1,st=5:[(round(-r*math.sin(math.radians(a)),1),round(1020-r*math.cos(math.radians(a)),1)) for a in range(a0,a1+1,st)]
T("b+=bore('lug_room','x','[0, 1020]',22.6","KNOB=33.2\nhem2=lambda z,far:[(-110,z-110*tB)]+[(round(-KNOB*math.sin(math.radians(a)),1),round(1020-KNOB*math.cos(math.radians(a)),1)) for a in range(31,-57,-4)]+[(110,z-110*tA),(110,far),(-110,far)]\nb+=bore('lug_room','x','[0, 1020]',22.6")
T("b=shell('core',AR([1078,1060,1040,1020,1000,980,955,925]),d=-3.2,cm='팔꿈치 천 겉면')+pcut('hem','x',low(1018.4,800),120,280,'팔꿈치 천의 아래 끝')","b=shell('core',AR([1078,1060,1040,1020,1000,980,955,925]),d=-2.4,cm='팔꿈치 천 겉면')")
i=p.index("b+=bore('lug_room','x','[0, 1020]',22.6,186,214"); j=p.index("+cyl('stem','z','[200, 0]',15,1062",i)
p=p[:i]+"b+=pcut('hem','x',hem2(1018.4,800),120,280,'둥근 팔꿈치 끝')+bore('lug_room','x','[0, 1020]',24.8,186,214,'아래팔 판이 도는 자리')+pcut('web_way','x',[(0,1020)]+"+repr(fanp(46,-60,156,6))+",186,214,'팔을 굽힐 때 판이 지나는 길')+pcut('front_crease','x',"+repr(fanp(34,30,156,6)+[(-18.9,1062.4),(-34,1080),(-80,1085),(-80,850),(-36,950)])+",120,280,'팔을 끝까지 굽힐 때 아래팔 윗단이 들어오는 홈')+pcut('cheek_in','y',[(120,955),(171.6,955),(171.6,1026),(120,1026)],-60,60,'아래팔 안쪽을 비켜 가는 옆면')+pcut('cheek_out','y',[(228.4,955),(280,955),(280,1026),(228.4,1026)],-60,60)"+p[j:]
T("+bore('knit_room','x','[0, 1020]',24,184,216,'팔꿈치 판 자리')","+bore('knit_room','x','[0, 1020]',25.4,184,216,'팔꿈치 판 자리')+bore('knob_in','x','[0, 1020]',34,120,186.4,'둥근 팔꿈치 끝이 도는 자리')+bore('knob_out','x','[0, 1020]',34,213.6,280)")
T("web = polygon([[-15, 1006], [15, 1006], [20, 984], [-20, 984]])","web = polygon([[-15, 1000], [15, 1000], [18, 988], [-18, 988]])")
T("cyl('lug','x','[0, 1020]',21.6,188,212","cyl('lug','x','[0, 1020]',23.8,187,213")
T("else r[5]]+r[6:] for r in PR]","else 98]+r[6:] for r in PR]")
T("[770,0,0,141,130,86,.36],[755,0,0,141,130,80,.3]","[767.4,0,0,139.2,130,88.6,.36],[755,0,0,138,130,87,.33]")
T("[-50, 770.5], [-25, 765.2], [0, 763.8], [25, 765.2], [50, 770.5]","[-50, 768], [-25, 767.2], [0, 767], [25, 767.2], [50, 768]")
T("web_plan on yz(188)","web_plan on yz(187)"); T("extrude(web_plan, 24)","extrude(web_plan, 26)")
T("b+=pcut('hem','x',low(1017.2,1110),120,280,'팔꿈치 천과 만나는 윗단')","b+=pcut('hem','x',[(0,1017.2),(-19.6,988),(-26.6,987.4),(-38,969),(-110,860),(-110,1110),(110,1110),(110,1017.2-110*tA)],120,280,'팔꿈치 천과 만나는 윗단')")
T("+pcut('hem','x',low(1016,1110),120,280,'팔꿈치 쪽 윗단')","+pcut('hem','x',low(1016,1110),120,280,'팔꿈치 쪽 윗단')+bore('knob_room','x','[0, 1020]',34,120,228.8,'둥근 팔꿈치 끝이 도는 자리')")
open('parts5.py','w').write(p+'\n')
a=open('asm5_v1.py').read()
a=a.replace("J['waist_roll'].update(lo_deg=-20,hi_deg=20)","J['waist_roll'].update(lo_deg=-20,hi_deg=20); J['waist_yaw'].update(lo_deg=-75,hi_deg=75)",1)
a=a.replace("ankle_ball foot sole","ankle_ball foot foot_frame sole",1)
a=a.replace("for n in('body','cover','mid','front','carrier2','trim'):","for n,c in(('ring_70',4),('ring_50',2),('needle_15',2),('ball_30',4),('needle_10',4),('hip_roll_pin',2),('ankle_pin',2)): A(f'  use {n} = part(\"{n}.part\", copies: {c})')\nfor n in('body','cover','mid','front','carrier2','trim'):",1)
a=a.replace("mot('s','waist_yaw_motor'","fix('waist_yaw_bearing','abdomen.yaw_bearing','ring_70[0].seat'); fix('waist_roll_bearing','abdomen.roll_bearing','ring_70[1].seat')\nmot('s','waist_yaw_motor'",1)
a=a.replace("    fix(s+'_arm_plate_fit'","    fix(s+'_hip_roll_far_bearing',f'hip_link_{h}.far_bearing',f'needle_15[{hi}].seat'); fix(s+'_hip_roll_far_pin',f'hip_cup_{h}.roll_pin',f'hip_roll_pin[{hi}].seat'); fix(s+'_hip_yaw_bearing',f'hip_cup_{h}.yaw_bearing',f'ring_70[{2+hi}].seat'); fix(s+'_foot_frame_fit',f'foot_{h}.ankle_roll',f'foot_frame_{h}.ankle_roll'); fix(s+'_ankle_pin_fit',f'foot_frame_{h}.ankle_roll',f'ankle_pin[{hi}].seat')\n    fix(s+'_ankle_front_bearing',f'ankle_ball_{h}.front_bearing',f'needle_10[{2*hi}].seat'); fix(s+'_ankle_back_bearing',f'ankle_ball_{h}.back_bearing',f'needle_10[{2*hi+1}].seat'); fix(s+'_shoulder_pitch_bearing',f'torso.{s}_ring_seat',f'ring_50[{hi}].seat'); fix(s+'_shoulder_roll_bearing',f'shoulder_ball_{h}.far_bearing',f'ball_30[{2*hi}].seat'); fix(s+'_shoulder_yaw_bearing',f'arm_top_{h}.far_bearing',f'ball_30[{2*hi+1}].seat')\n    fix(s+'_arm_plate_fit'",1)
open('asm5.py','w').write(a)
