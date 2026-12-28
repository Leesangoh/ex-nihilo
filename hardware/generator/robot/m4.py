# ---- 4a. waist pitch: F across the belly, crank 28.5, rocker 40, one rod
WR,Wr,WL=40.0,28.5,140.465; PH=math.radians(32.9); PS=math.radians(20)
cpin=(Wr*math.cos(PH),1130+Wr*math.sin(PH)); rpin=(WR*math.cos(PS),992+WR*math.sin(PS)); WL=math.hypot(cpin[0]-rpin[0],cpin[1]-rpin[1]); FX=22.5
t=g('motor_f.part'); i=t.index('\n  // ',t.index('designation')); P['motor_f.part']=t[:i]+'\n  param turn = 0 deg in -180..180 deg "출력면이 돌아간 각도"'+t[i:]; r('motor_f.part','count: 10, start: 18 deg','count: 10, start: 18 deg + turn')
N='torso.part'; t=g(N)
for f in('pitch_pocket','cable_17','belt_way'): t,k_=re.subn(rf'  sketch {f}_plan .*\n  {f} = .*\n','',t); assert k_==1,f
t=t.replace('  // rough: 이 액추에이터에서 허리 축까지 잇는 벨트는 그리지 않았습니다\n','').replace('  // 벨트가 내려가는 길\n',''); P[N]=t
r(N,'frame pitch_motor = place(origin: [0, 0, 1130]',f'frame pitch_motor = place(origin: [{FX}, 0, 1130]')
FC=(0,1130); base_torso=g(N)
# door in the back for the pitch motor: a flush plate held by four screws
cut(N,'door_step','y','rect(66.9, 140.4, center: [-26.75, 1130])',66,130,'등 쪽 문이 얹히는 턱'); cut(N,'door_taps','y','repeat(circle(r: 1.25), at: [[-56, 1075], [-56, 1185], [2.5, 1075], [2.5, 1185]])',52,67); tail(N,'  frame waist_door = place(origin: [-26.75, 66, 1130], z: [0, 1, 0], x: [1, 0, 0])')
D='waist_door.part'; P[D]=re.sub(r'  frame [^\n]*\n','',base_torso); P[D]=re.sub(r'part "[^"]*"','part "허리 모터 문"',P[D],count=1); P[D]=re.sub(r'mass \d+ g','mass 110 g',P[D]); P[D]=re.sub(r'material "[^"]*"','material "PA12"',P[D],count=1); P[D]=re.sub(r'  made by machine then weld then "knit cover"\n  or made by cast[^\n]*\n','  made by print(process: "SLS")\n',P[D])
cut(D,'front_off','y','rect(600, 700, center: [0, 1150])',-200,66); cut(D,'left_off','z','rect(200, 400, center: [-160.1, 0])',900,1450); cut(D,'right_off','z','rect(200, 400, center: [106.6, 0])',900,1450); cut(D,'low_off','z','rect(400, 400, center: [0, 0])',900,1060); cut(D,'top_off','z','rect(400, 400, center: [0, 0])',1200,1450)
cut(D,'hollow','y','rect(44, 122, center: [-26.75, 1130], corner: 5)',60,70); cut(D,'hollow_b','y','rect(26, 122, center: [-17.75, 1130], corner: 5)',60,77)
csunk(D,'hole',[(x,69.8,z) for x in(-56,2.5) for z in(1075,1185)],(0,1,0),3.4,6.4,8); cut(D,'heads','y','repeat(circle(r: 3.3), at: [[-56, 1075], [-56, 1185], [2.5, 1075], [2.5, 1185]])',69.8,130)
tail(D,'  frame seat = place(origin: [-26.75, 66, 1130], z: [0, 1, 0], x: [1, 0, 0])')
sset('set_door','문 나사 4개','ISO 10642 M3x8 10.9, 4 pcs',[('csk',3,8,math.hypot(x+26.75,z-1130),math.degrees(math.atan2(-(z-1130),x+26.75)),0) for x,z in((-56,1075),(-56,1185),(2.5,1075),(2.5,1185))]); body('waist_door','waist_door'); body('set_door','set_door'); fixj('waist_door_fit','torso.waist_door','waist_door.seat'); fixj('waist_door_screws','torso.waist_door','set_door.seat',(0,0,3.8)); MFIT.append(('set_door','torso'))
cut(N,'pitch_bore','x',circ(62.3,FC),-52,FX+21.3,'허리 굽힘 모터는 등 쪽 문으로 넣어 왼쪽으로 밀어 끼웁니다'); cut(N,'pitch_door','x','rect(140, 124.6, center: [70, 1130])',-52,FX-24)
cut(N,'pitch_pilot','x',circ(43.5,FC),40,FX+25)
cut(N,'pitch_room','x',f'{circ(62,FC)} + polygon([[-9, 1130], [57, 1130], [57, 988], [16, 988], [-9, 1040]])',FX+24.5,63.4,'크랭크와 연결봉이 움직이는 자리')
tapped(N,'pitch_screws','pitch_room.floor',ringp(FC,111.2,6,ang0(0,(1,0,0),(0,-1,0),15,'x')),d=5.3,cs=10.3)
XO=FX+23.5
tail(N,f'  frame w_crank = place(origin: [{XO}, 0, 1130], z: [1, 0, 0], x: [0, -1, 0])')
N='waist_crank.part'; P[N]=f'partdown 2\npart "허리 크랭크" {{\n  material {ST}\n  color "#8C9196"\n  made by machine then heat_treat\n  // 허리 굽힘 모터 출력면에 M5 여덟 개로 붙는 판. 핀은 축에서 28.5 mm\n  frame crank = place(origin: [{XO}, 0, 1130], z: [1, 0, 0], x: [0, -1, 0])\n  frame pin = place(origin: [57.4, {_f(cpin[0])}, {_f(cpin[1])}], z: [1, 0, 0], x: [0, -1, 0])\n}}\n'
c_=lambda q,r_:circ(r_,q)
add3(N,'disc','x',circ(36,FC),XO,XO+6); add3(N,'lobe','x',f'{circ(33,FC)} + {circ(11.6,cpin)}',XO+.6,XO+6)
def pinx(N,s_,q,x0,x1,foot):
    add3(N,f'foot_{s_}','x',circ(11.2,q),x0,foot); add3(N,f'pin_{s_}','x',circ(8,q),x0,x1); tail(N,f'  neck_{s_} = fillet(edges(foot_{s_}.end, pin_{s_}.sides), 1.6)')
    cut(N,f'lock_{s_}','x',f'{circ(5.55,q)} & rect(11.2, 11.2, center: [{_f(q[0]-5.5+4.55)}, {_f(q[1])}])',x1-1.2,x1,'핀 끝: 뚜껑의 턱이 물리는 홈과 M4 나사 구멍'); cut(N,f'tap_{s_}','x',circ(1.65,q),x1-13,x1)
pinx(N,'a',cpin,XO+5,61.5,53.1)
WA=[32.9+18+36*k for k in range(1,9)]; WB=[(24*math.cos(math.radians(a)),1130+24*math.sin(math.radians(a))) for a in WA]; tapped(N,'bolts','disc.end',WB,d=5.3,cs=10.3)
sset('set_f_waist','허리 크랭크 볼트 8개','ISO 10642 M5x16 12.9, 8 pcs',[('csk',5,16,24,a-180,6) for a in WA])
P['set_f_waist.part']=P['set_f_waist.part'].replace('frame seat','frame seat')
N='waist_rod.part'; P[N]=f'partdown 2\npart "허리 연결봉" {{\n  material {ST}\n  color "#8C9196"\n  made by machine then heat_treat\n  // 크랭크 핀과 허리 십자축의 핀을 곧게 잇는 봉. 두 눈에 PTFE 미끄럼 부시를 끼웁니다\n  frame top = place(origin: [57.4, {_f(cpin[0])}, {_f(cpin[1])}], z: [1, 0, 0], x: [0, -1, 0])\n  frame low = place(origin: [57.4, {_f(rpin[0])}, {_f(rpin[1])}], z: [1, 0, 0], x: [0, -1, 0])\n}}\n'
u_=((rpin[0]-cpin[0])/WL,(rpin[1]-cpin[1])/WL); n_=(-u_[1]*8,u_[0]*8)
add3(N,'bar','x',f'round({circ(14.5,cpin)} + {circ(14.5,rpin)} + polygon([[{_f(cpin[0]+n_[0])}, {_f(cpin[1]+n_[1])}], [{_f(cpin[0]-n_[0])}, {_f(cpin[1]-n_[1])}], [{_f(rpin[0]-n_[0])}, {_f(rpin[1]-n_[1])}], [{_f(rpin[0]+n_[0])}, {_f(rpin[1]+n_[1])}]]), 5)',53.4,61.4); cut(N,'eyes','x',f'{circ(9,cpin)} + {circ(9,rpin)}',50,65)
N='waist_cross.part'
add3(N,'arm_strong','y','rect(8, 26, center: [48.2, 992])',-39.6,8.5,'왼쪽 팔은 허리 굽힘 토크를 받으므로 더 높습니다')
add3(N,'bar_strong','z','polygon([[0, -39.4], [52.2, -39.4], [52.2, -43.5], [44, -49], [34, -50.5], [0, -50.5]])',973,1011)
add3(N,'rocker','x',f'slot(from: [0, 992], to: [{_f(rpin[0])}, {_f(rpin[1])}], width: 28)',44.2,52.2,'연결봉이 미는 팔, 허리 축에서 40 mm')
cut(N,'rocker_front','x','rect(20, 40, center: [-18.5, 992])',52.2,52.3) if False else None
pinx(N,'q',rpin,51,61.5,53.1)
p=pts((0,0,992),fz,fx,20,RA,'y'); cut(N,'bolt_heads_b','y',dots(3.8,p),-52,-33.4)
tail(N,f'  frame rod_pin = place(origin: [57.4, {_f(rpin[0])}, {_f(rpin[1])}], z: [1, 0, 0], x: [0, -1, 0])')
N='abdomen.part'
cut(N,'rocker_way','y','polygon([[40, 984], [34, 955], [34, 950], [66, 952], [66, 1060], [22, 1060], [31, 1012], [40, 1000]])',-12.5,64,'허리 굽힘 연결봉과 팔이 움직이는 자리')
cut(N,'slot_wide','y','polygon([[30, 974], [80, 940], [80, 1044], [30, 1010]])',-10.5,10.5)
cut('waist_knit.part','rod_way','z','(polygon([[89.4, 0.0], [88.9, 8.2], [87.4, 16.4], [85.0, 24.4], [81.7, 32.1], [77.4, 39.4], [72.3, 46.3], [66.4, 52.7], [59.8, 58.6], [52.5, 63.8], [44.7, 68.2], [36.4, 72.0], [27.6, 74.9], [18.6, 77.1], [9.3, 78.4], [0.0, 78.8], [-9.3, 78.4], [-18.6, 77.1], [-27.6, 74.9], [-36.4, 72.0], [-44.7, 68.2], [-52.5, 63.8], [-59.8, 58.6], [-66.4, 52.7], [-72.3, 46.3], [-77.4, 39.4], [-81.7, 32.1], [-85.0, 24.4], [-87.4, 16.4], [-88.9, 8.2], [-89.4, 0.0], [-88.9, -8.0], [-87.4, -15.8], [-85.0, -23.5], [-81.7, -31.0], [-77.4, -38.1], [-72.3, -44.8], [-66.4, -51.0], [-59.8, -56.6], [-52.5, -61.6], [-44.7, -66.0], [-36.4, -69.6], [-27.6, -72.5], [-18.6, -74.5], [-9.3, -75.8], [-0.0, -76.2], [9.3, -75.8], [18.6, -74.5], [27.6, -72.5], [36.4, -69.6], [44.7, -66.0], [52.5, -61.6], [59.8, -56.6], [66.4, -51.0], [72.3, -44.8], [77.4, -38.1], [81.7, -31.0], [85.0, -23.5], [87.4, -15.8], [88.9, -8.0]])) & rect(44, 74, center: [55, 23])',966,1003,'허리 연결봉이 지나는 틈. 겉천은 3 mm 남깁니다'); cut('waist_knit.part','rod_way_b','z','(polygon([[90.0, 0.0], [89.5, 7.5], [88.1, 14.9], [85.6, 22.2], [82.3, 29.2], [78.0, 35.9], [72.8, 42.2], [66.9, 48.0], [60.2, 53.3], [52.9, 58.0], [45.0, 62.1], [36.6, 65.5], [27.8, 68.2], [18.7, 70.2], [9.4, 71.3], [0.0, 71.7], [-9.4, 71.3], [-18.7, 70.2], [-27.8, 68.2], [-36.6, 65.5], [-45.0, 62.1], [-52.9, 58.0], [-60.2, 53.3], [-66.9, 48.0], [-72.8, 42.2], [-78.0, 35.9], [-82.3, 29.2], [-85.6, 22.2], [-88.1, 14.9], [-89.5, 7.5], [-90.0, 0.0], [-89.5, -7.9], [-88.1, -15.7], [-85.6, -23.4], [-82.3, -30.7], [-78.0, -37.8], [-72.8, -44.4], [-66.9, -50.6], [-60.2, -56.2], [-52.9, -61.2], [-45.0, -65.5], [-36.6, -69.1], [-27.8, -71.9], [-18.7, -73.9], [-9.4, -75.2], [-0.0, -75.6], [9.4, -75.2], [18.7, -73.9], [27.8, -71.9], [36.6, -69.1], [45.0, -65.5], [52.9, -61.2], [60.2, -56.2], [66.9, -50.6], [72.8, -44.4], [78.0, -37.8], [82.3, -30.7], [85.6, -23.4], [88.1, -15.7], [89.5, -7.9]])) & rect(44, 134, center: [55, -7])',1003,1038); cut('waist_knit.part','rod_way_c','x','rect(134, 34, center: [-7, 1055])',33,77); cut('waist_knit.part','bar_way','y','rect(60, 82, center: [26, 992])',-55,-36,'십자축 앞쪽이 좌우로 도는 자리'); cut('waist_knit.part','motor_way','x','(circle(r: 120, center: [0, 992]) - circle(r: 76, center: [0, 992])) & rect(260, 100, center: [0, 1086.5])',-4,46,'허리를 숙일 때 굽힘 모터가 지나는 자리')
t=g(A); t=t.replace('use m_f = part("motor_f.part", copies: 3)','use m_f = part("motor_f.part", copies: 2)\n  use m_fw = part("motor_f.part", turn: -3.1 deg)').replace('m_f[0].seat','m_fw.seat'); rf=lambda x:x.replace('m_f[1]','m_f[0]').replace('m_f[2]','m_f[1]'); P[A]=rf(t); JN=[rf(x) for x in JN]
JN+=['  // 허리 굽힘: 모터 크랭크가 연결봉 하나로 허리 십자축의 팔을 밉니다. 실제 비율은 1.40에서 2.46 사이로 변하고, 그림은 곧게 선 자세의 1.53으로 따라 돕니다',
 '  joint waist_crank_turn = revolute(torso.w_crank, waist_crank.crank, same_way: true, follows: waist_pitch, ratio: -1.53, at: 0 deg)',
 '  joint waist_rod_turn = revolute(waist_crank.pin, waist_rod.top, same_way: true, follows: waist_pitch, ratio: 1.57, at: 0 deg)']
for u in('waist_crank','waist_rod'): body(u,u)
body('set_fw','set_f_fix'); body('set_wc','set_f_waist'); body('joint_w','joint_t',2)
fixj('waist_pitch_fix_bolts','m_fw.seat','set_fw.seat',(0,0,24.5)); fixj('waist_crank_bolts','waist_crank.crank','set_wc.seat'); fixj('waist_bush_top','waist_rod.top','joint_w[0].seat'); fixj('waist_bush_low','waist_rod.low','joint_w[1].seat')
P[A]=g(A).replace('use rod_cap_k = part("rod_cap_16.part", copies: 8)','use rod_cap_k = part("rod_cap_16.part", copies: 10)').replace('use rod_screw_k = part("csk_m4x12.part", copies: 8)','use rod_screw_k = part("csk_m4x12.part", copies: 10)')
for i,(a,b) in enumerate((('waist_crank','pin'),('waist_cross','rod_pin'))):
    JN+=[f'  joint waist_rod_cap_{i} = fixed({a}.{b}, rod_cap_k[{8+i}].seat, same_way: true, {off(0,0,4.1,1)})',f'  joint waist_rod_cap_screw_{i} = fixed({a}.{b}, rod_screw_k[{8+i}].seat, same_way: true, {off(0,0,5.4,1)})']; MFIT.append(('rod_screw_k',a))
MFIT+=[('set_fw','m_fw'),('set_wc','m_fw')]
