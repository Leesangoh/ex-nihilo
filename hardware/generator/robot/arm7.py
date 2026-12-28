import re
p=open('parts5.py').read()
def T(x,y,n=1):
    global p
    assert p.count(x)==n,(p.count(x),x[:90]); p=p.replace(x,y)
# leg fixes: seat of the knee cap, hidden screws, exact opening for the rods
T("+pcut('cap_seat','x',_arc(DR+.3,0,345,24),20,H-43.9,'둥근 뚜껑 자리')","+bore('cap_seat','x','[0, 460]',DR+.3,20,H-43.9,'둥근 뚜껑 자리')")
T("+pcut('lever_face','x',[(-25,440),(25,440),(25,376),(-25,376)],20,H-32.1,'강철 판을 조이는 쪽을 열어 둡니다')","")
T("b+=bore(f'tap_{i_+1}','x',f'[{u}, {v}]',2.6,H-27,H-13,'강철 판을 잡는 나사 자리' if i_==0 else None)","b+=bore(f'tap_{i_+1}','x',f'[{u}, {v}]',2.6,H-27,H-13,'강철 판을 잡는 나사 자리' if i_==0 else None)+bore(f'reach_{i_+1}','x',f'[{u}, {v}]',5.4,20,H-32.1,'나사를 넣는 구멍, 흰 판과 천 아래에 숨습니다' if i_==0 else None)")
T("pcut('rod_open','x',[(0,460)]+_arc(80,-28,148,8),20,H-32,'연결봉이 드나드는 열린 쪽')","pcut('rod_open','x',ropen(KD,1,0,120,-28),20,H-32,'연결봉이 드나드는 열린 쪽')")
T("def sph(fn,","""def ropen(d,which,q0,q1,a0,R=80,gap=.9):
    "opening in the lower part for a rod: from angle a0 round to the lower edge of the rod at the end q1 of the bend"
    zc=d.a; P0=DP(d,which,'a'); s_=1 if q1>0 else -1; a1=d.a0+q1; u=(math.sin(math.radians(a1)),math.cos(math.radians(a1))); n=(math.sin(math.radians(a1+90*s_)),math.cos(math.radians(a1+90*s_))); w=d.w/2+gap
    fan_=[(zc[0]+R*math.sin(math.radians(t)),zc[1]+R*math.cos(math.radians(t))) for t in np.linspace(a0,a1,7)]
    return [zc]+fan_+[(P0[0]+u[0]*R+n[0]*w,P0[1]+u[1]*R+n[1]*w),(P0[0]+n[0]*w,P0[1]+n[1]*w)]
def sph(fn,""")
i=p.index("# ---- elbow drive: M motor"); j=p.index("b=shell('body',AR([799,790,779,765])")
new=r'''# ---- elbow drive: M motor across the upper arm, crank with two pins, two straight rods, 1:1
from scipy.interpolate import PchipInterpolator as _P
EMX=191.5; EMY,EMZ=ED.c      # motor centre
def _tab(rows):
    r=sorted(rows); z=[q[0] for q in r]; f=[_P(z,[q[k] for q in r]) for k in range(1,6)]; return lambda zz:[round(zz,2),round(float(f[0](zz)),2),0]+[round(float(g(zz)),2) for g in f[1:]]
_up=_tab([(1240,202.2,50.1,51.7,52.5,.05),(1222,201.7,48.6,49.4,50.2,.05),(1205,201,47.3,47.5,48,.03),(1181,200,46.2,46.2,46.2,0),(1158,200,46.2,46.2,46.2,0)])
_lo=_tab([(1164,200,44.2,44.2,44.2,0),(1152,198.6,42.4,44.8,46.4,.3),(1138,198.2,41.4,45.2,47,.46),(1121,198.1,41.1,45,46.6,.5),(1100,198.8,40.5,42.4,44.2,.42),(1084,199.6,39.2,38.6,40.6,.3),(1066,200.2,37.2,34.8,36.6,.2),(1050,200.4,35.6,32.9,34.2,.15),(1034,200.2,33,31.6,32.8,.11),(1010,200,30.6,30.4,31.6,.10)])
def ARU(zs): return [_up(z) if z<1240 else AR([z,z-1])[0] for z in zs]
def ARL(zs): return [_lo(min(z,1164)) if z>1010 else AR([z,z-1])[0] for z in zs]
def AF(zs):
    o=[]
    for z in zs:
        r=list(AR([z,z-1])[0]); 
        if z<1015: r[4]=min(r[4],35.6)
        o.append(r)
    return o
def rotf(q,a,g=0):
    "point of the forearm (relative to the elbow axis) after bending by a degrees, moved out by g"
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return (q[0]*c+q[1]*s,1020+q[1]*c-q[0]*s+g)
DE=30.0; KF=26.0
_ar=lambda r,a,b_,n:[(round(-r*math.sin(math.radians(t)),2),round(1020-r*math.cos(math.radians(t)),2)) for t in np.linspace(a,b_,n)]   # t from down toward the front
FH=[(0,-2.8),(-19.6,-32),(-26.6,-32.6),(-38,-51),(-110,-160)]          # upper edge of the forearm in front
FF=[(-26.6,-32.6),(-37.6,-51),(-41.6,-72),(-40.6,-85),(-38,-100),(-36,-120)]    # its front surface with plate
_cr=[tuple(round(v,2) for v in rotf((y-1.2,z+(1.0 if i_==0 else 0)),125)) for i_,(y,z) in enumerate(FF)]
CREASE=_ar(KF+.6,30,166,18)+_cr+[(-110,1125),(-110,850),(-36,950)]
WEB=[(0,1020)]+_ar(46,-60,172,33)
SLEEVE_EDGE='[125, 1186], line([125, 1179.6]), line([172, 1179.4]), spline([[203, 1176], [228, 1169.4], [250, 1163]]), line([262, 1159.6]), line([262, 1140]), line([110, 1140]), line([110, 1186])'
b=shell('core',ARU([1236,1222,1205,1192,1181,1180]),d=-1.4,cm='위팔 윗부분 천 겉면')+cyl('sleeve','z','[200, 0]',35,1168.8,1182,'팔 회전 베어링 안쪽 고리가 앉는 목')+"  // 도는 바깥 고리를 비켜 갑니다\n  sketch relief_plan on xy(1180.7) { outline = circle(r: 50, center: [200, 0]) - circle(r: 39.2, center: [200, 0]) }\n  relief = cut(relief_plan, depth: 2)\n"
b+=ball('socket',200,1290,54.4,'어깨 공 자리','cut')+NOTCH+bore('yaw_pocket','z','[200, 0]',33.4,1172.4,1231,'팔 회전 액추에이터 자리')+cab('z',(200,0),32,1180.7,1228)+bore('output_way','z','[200, 0]',25,1168,1173,'도는 출력면이 지나는 구멍')
part('arm_top','위팔 윗부분',b+fy('roll',[200,0,1290])+fz('yaw',[200,0,1160])+frame('motor',[200,0,1201.5],[0,0,-1],[1,0,0])+frame('motor_r',[200,0,1201.5],[0,0,-1],[-1,0,0]),AL,G,130,AK,AKA)
KV='[130, 1360], line([130, 1240]), line([174, 1231]), spline([[179, 1195], [184, 1150], [193, 1106]]), spline([[206, 1086], [220, 1067], [233, 1048], [243, 1030]]), line([270, 1030]), line([270, 1360])'
b=shell('plate',ARU([1345.4,1343,1338,1330,1319,1305,1290,1270,1250,1238,1222,1205,1192,1181,1170,1159]),d=1.4,cm='어깨를 덮고 위팔 위로 소매처럼 내려오는 흰 판')+ball('socket',200,1290,54.4,'어깨 공 자리','cut')
b+=hollow('plate_in',ARU([1238,1222,1205,1192,1182]),-1)+bore('sleeve_room','z','[200, 0]',46,1150,1181.9,'아래쪽 위팔이 안에서 도는 둥근 자리')
b+=pcut('stripe','y',fan(200,1290,-30,130),-18.5,18.5,'어깨 축이 지나가는 줄')+bore('stripe_end','x','[0, 1331]',18.5,205,262,'둥근 줄 끝')+NOTCH
b+=keep('front_view','y',KV,'안쪽은 천으로 남깁니다')+scut('sleeve_edge','y',SLEEVE_EDGE,-80,80,'바깥쪽이 더 내려오는 소매 끝')
b+=cyl('pin_f','y','[200, 1290]',14.4,-55,-32.6,'앞쪽 축')+cyl('pin_b','y','[200, 1290]',15,32.6,55,'뒤쪽 축, 베어링에 끼웁니다')
part('arm_plate','어깨 갑옷판',b+fy('roll',[200,0,1290]),AL,W,200,MC,MCA,extra='  // why: 어깨 벌림 축을 앞뒤로 잡는 판이라 플라스틱 대신 알루미늄을 씁니다. 안쪽 살을 덜어 낸 무게입니다\n')
b=shell('plate',ARL([1164,1152,1138,1121,1110,1100,1084,1074,1062,1050,1038,1026]),d=1.4,cm='팔꿈치로 이어지는 흰 판')+hollow('plate_in',ARL([1168,1164,1152,1138,1121,1110,1100,1084,1074,1062,1050,1038,1022]),-1)
b+=bore('collar_room','z','[200, 0]',44.6,1161.4,1170)+cyl('collar','z','[200, 0]',45.6,1160,1179.2,'어깨 판 아래로 들어가는 얇은 목',hole=44.6)
b+=keep('front_view','y',KV,'안쪽은 천으로 남깁니다')+pcut('front_crease','x',[(y-.6,z) for y,z in CREASE],120,280,'팔을 끝까지 굽힐 때 아래팔이 들어오는 자리')
part('elbow_plate','위팔 갑옷판',b+scut('back_edge','x','[70, 1112], line([42, 1099]), spline([[26, 1086], [17, 1070], [12, 1056], [9.5, 1040]]), line([9.5, 1015]), line([70, 1015])',120,280,'뒤쪽 끝을 뾰족하게 모읍니다')+bore('drum_room','x','[0, 1020]',DE+1.6,212,280,'둥근 팔꿈치 통을 비켜 갑니다')+fz('yaw',[200,0,1160]),PA,W,75,SC,SHA)
EA,EB=math.radians(33),math.radians(57.5); tA,tB=math.tan(EA),math.tan(EB)
low=lambda z,far:[(0,z),(-110,z-110*tB),(-110,far),(110,far),(110,z-110*tA)]
_kr=lambda t:KF+(33.2-KF)*min(1,max(0,(15-t)/30))      # round end, smaller in front so that the cloth covers it
hem2=lambda z,far:[(-110,z-110*tB)]+[(round(-_kr(t)*math.sin(math.radians(t)),1),round(1020-_kr(t)*math.cos(math.radians(t)),1)) for t in range(31,-57,-4)]+[(110,z-110*tA),(110,far),(-110,far)]
xe=lambda z:ED.bot+(ED.top-ED.bot)*(z-1020)/101       # centre plane of the rods at height z
b=shell('core',ARL([1163.4,1152,1138,1121,1110,1100,1084,1074,1062,1050,1038,1026,1005,980,955,925]),d=-1.4,cm='위팔 아랫부분 천 겉면')+cyl('collar','z','[200, 0]',44.5,1162,1179.8,'팔 회전 베어링 바깥 고리를 감싸는 목')
b+=bore('ring_seat','z','[200, 0]',43,1171.7,1182,'베어링 자리')+bore('ring_step','z','[200, 0]',38.9,1168.3,1174)+cyl('output_boss','z','[200, 0]',24,1165,1172.4,'회전 액추에이터 출력에 붙는 턱')
b+=pcut('hem','x',hem2(1018.4,800),120,280,'둥근 팔꿈치 끝')+bore('lug_room','x','[0, 1020]',24.8,179.4,186.8,'아래팔 안쪽 판이 도는 자리')
b+=pcut('web_way','x',WEB,179.4,186.8,'팔을 굽힐 때 안쪽 판이 지나는 길')+pcut('web_way_out','x',WEB,212.6,280)+bore('drum_room','x','[0, 1020]',DE+1.2,212.6,280,'아래팔 바깥쪽 팔꿈치 통이 도는 자리')+pcut('front_crease','x',CREASE,120,280,'팔을 끝까지 굽힐 때 아래팔 윗단이 들어오는 자리')
b+=pcut('cheek_in','y',[(120,955),(171.6,955),(171.6,1026),(120,1026)],-60,60,'아래팔 안쪽을 비켜 가는 옆면')
b+=bore('elbow_pocket','x',f'[{EMY}, {EMZ}]',40.9,EMX-32.2,EMX+23,'팔꿈치 액추에이터 자리')+bore('elbow_rim','x',f'[{EMY}, {EMZ}]',42.4,EMX+22.6,EMX+32.2)+bore('crank_room','x',f'[{EMY}, {EMZ}]',32.4,EMX+32,238.3,'크랭크와 연결봉 머리가 도는 자리')
_q=lambda u,v:(EMY+(u+v)*.7071,EMZ+(u-v)*.7071)
b+=pcut('cable_way','x',[_q(20,-7.6),_q(44.6,-7.6),_q(44.6,7.6),_q(20,7.6)],EMX-32.2,EMX+24,'전선 턱이 지나가는 홈')
RODE=lambda z0,z1:[(xe(z0)-4.6,z0),(xe(z0)+4.6,z0),(xe(z1)+4.6,z1),(xe(z1)-4.6,z1)]
b+=pcut('rod_way','y',RODE(1124,1030),-20.8,22,'곧은 연결봉 두 개가 오르내리는 길')+bore('axle_hole','x','[0, 1020]',5.2,186,213,'팔꿈치 축 구멍')+bore('needle_a','x','[0, 1020]',7,186,199.2,'바늘 베어링 자리')+bore('needle_b','x','[0, 1020]',7,200.2,213.4)
part('upper_arm','위팔 아랫부분',b+fz('yaw',[200,0,1160])+fz('yaw_bearing',[200,0,1175.8])+frame('elbow_motor',[EMX,EMY,EMZ],[1,0,0],[0,-.7071,.7071])+frame('elbow_motor_r',[EMX,EMY,EMZ],[1,0,0],[0,.7071,-.7071])+fx('crank',[EMX+32,EMY,EMZ])+fx('elbow_axis',[200,0,1020])+fx('bearing_in',[193,0,1020])+fx('bearing_out',[206.4,0,1020]),AL,G,260,AK,AKA)
# soft front of the elbow: fills the whole fold between upper arm and forearm
def ARC(zs):
    o=[]
    for z in zs:
        r=list(ARL([z])[0]) if z>1012 else list(AF([z])[0]); 
        if z<1020: r[2]=round(-(1020-z)*math.tan(math.radians(13)),2)
        o.append(r)
    return o
_low=[rotf(q,15,1.0) for q in((-22,-32.4),(-26.6,-32.6),(-38,-51),(-60,-85))]
CLOTH=[(round(y,2),round(z,2)) for y,z in _ar(KF+.9,26,164,20)+[(y-.35,z-.35) for y,z in _cr]+[(-110,1124),(-110,980)]+_low[::-1]]
b=shell('cloth',ARC([1124,1112,1100,1088,1076,1064,1050,1036,1022,1010,996,984,972]),d=-1.5,cm='팔꿈치 안쪽 천')+cyl('drum_cover','x','[0, 1020]',DE+1.9,212.6,229.6,'바깥쪽 팔꿈치 통 앞을 덮는 천')+keep('crook','x',', '.join([f'[{CLOTH[0][0]}, {CLOTH[0][1]}]']+[f'line([{y}, {z}])' for y,z in CLOTH[1:]]),'위팔과 아래팔 사이의 접히는 자리를 채웁니다')
b+=bore('lug_room','x','[0, 1020]',24.9,179.2,187)+pcut('web_way','x',[(0,1020)]+_ar(48,-20,48,8),179.2,187)+pcut('web_way_out','x',[(0,1020)]+_ar(48,-20,48,8),212.4,280)+bore('drum_room','x','[0, 1020]',DE+.5,212.4,280)+pcut('rod_way','y',RODE(1124,1030),-20.8,22)
part('elbow_knit','팔꿈치 안쪽 천',b+fz('yaw',[200,0,1160]),TPU,G,14,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
# crank, lever and rods
LEV=[(-23,1010),(23,1010),(27,990),(30,983),(30,961),(19.6,961),(19.6,987),(-19.6,987),(-19.6,961),(-30,961),(-30,977),(-25.4,988)]
s,a_,b2_,pA,pB,ctr,ml=twin('elbow_crank','elbow_lever','팔꿈치',ED,223.6,213.1,1,4.4,5.0,20,4,(67.5,112.5,247.5,292.5),3,31,23.6,LEV,75,95,8)
EB_=[(-25,981),(-25,967),(25,981),(25,967)]
for i_,(u,v) in enumerate(EB_): s+=bore(f'bolt_{i_+1}','x',f'[{u}, {v}]',2.1,a_-1,b2_+1,'아래팔에 조이는 M4 볼트 네 개' if i_==0 else None)
part('elbow_lever','아래팔 팔꿈치 판',s+bore('axle_hole','x','[0, 1020]',5,a_-1,b2_+1,'팔꿈치 축 구멍')+fx('elbow_axis',[200,0,1020])+fx('pin_low',[ctr,round(pA[0],3),round(pA[1],3)])+fx('pin_low_b',[ctr,round(pB[0],3),round(pB[1],3)]),ST,'#8C9196',ml,'made by machine then heat_treat',['made by forge then machine then heat_treat'])
rod('elbow_rod','팔꿈치 연결봉',ED,55)
part('elbow_axle','팔꿈치 축',cyl('axle','x','[0, 1020]',5,180.2,218)+fx('elbow_axis',[200,0,1020]),ST,'#8C9196',23,'made by turn then heat_treat',['made by machine then heat_treat'])
b=cyl('disc','x','[0, 1020]',DE,228.7,230.1,'바깥쪽 팔꿈치를 덮는 둥근 뚜껑')+"  soft = chamfer(edges(disc.top, disc.sides), 1)\n"
part('elbow_cap','팔꿈치 바깥 뚜껑',b+fx('elbow_axis',[200,0,1020]),PA,G,4,SC,SHA)
b=shell('core',AF([1062,1042,1020,998,975,950,922,894,866,838,815,800]),d=-1.6,cm='아래팔 천 겉면')
b+=pcut('hem','x',[(0,1017.2),(-19.6,988),(-26.6,987.4),(-38,969),(-110,860),(-110,1110),(110,1110),(110,1017.2-110*tA)],120,280,'팔꿈치 천과 만나는 윗단')
b+=cyl('drum','x','[0, 1020]',DE,212.9,228.7,'바깥쪽 팔꿈치 통, 연결봉 머리를 감쌉니다')+bore('cap_seat','x','[0, 1020]',DE+.3,228.7,280,'둥근 뚜껑 자리')
b+=bore('knit_room','x','[0, 1020]',34,186.4,212.9,'위팔 끝이 도는 자리')+bore('knob_in','x','[0, 1020]',34,120,179.6,'둥근 팔꿈치 끝이 도는 자리')
b+=cyl('lug','x','[0, 1020]',23.8,180,186.3,'팔꿈치 축에 걸리는 안쪽 판')+"  sketch web_plan on yz(180) { web = polygon([[-23, 1010], [23, 1010], [27, 984], [-25.4, 984]]) }\n  web = extrude(web_plan, 6.3)\n"
b+=bore('rod_room','x','[0, 1020]',28.9,218,280,'연결봉 머리가 도는 자리')+pcut('rod_open','x',ropen(ED,0,0,-125,28,R=60),218,280,'연결봉이 드나드는 열린 쪽')
b+=bore('lever_disc','x','[0, 1020]',23.8,212.9,218.3,'강철 판 자리')+pcut('lever_web','x',[(y*1.006,z+(.2 if z>988 else -.2)) for y,z in LEV],212.9,218.3)+bore('axle_hole','x','[0, 1020]',5,179,187,'팔꿈치 축 구멍')
for i_,(u,v) in enumerate(EB_): b+=bore(f'tap_{i_+1}','x',f'[{u}, {v}]',1.7,205,214,'강철 판을 잡는 나사 자리' if i_==0 else None)+bore(f'reach_{i_+1}','x',f'[{u}, {v}]',3.8,218,250,'나사를 넣는 구멍' if i_==0 else None)
b+=bore('motor_pocket','z','[200, 0]',24.8,822.4,986.2,'손목 액추에이터 세 개의 자리')+cab('z',(200,0),22.8,830,984)+bore('stem_way','z','[200, 0]',14,798,826)+bore('bearing_seat','z','[200, 0]',18.5,805.9,824,'손목 회전을 받치는 볼 베어링 자리')+bore('cable_ring_a','z','[200, 0]',26.5,918.6,925.6)+bore('cable_ring_b','z','[200, 0]',26.5,864.4,871.4)
part('forearm','아래팔',b+fx('elbow_axis',[200,0,1020])+fz('wrist_yaw',[200,0,880])+fz('wrist_bearing',[200,0,809.5])+fzm('motor',[200,0,958.8]),AL,G,170,AK,AKA)
b=plate(AF,[1060,1040,1018,995,970,942,912,880,850,822,801],1.5,-1.2,[335],.035)
b+=keep('front_view','y','[187, 1070], line([184, 1010]), spline([[180.5, 975], [181, 940], [185.5, 890], [192, 845], [199, 802]]), line([270, 802]), line([270, 1070])','안쪽은 천으로 남깁니다')+pcut('hem','x',low(1016,1110),120,280,'팔꿈치 쪽 윗단')+bore('knob_room','x','[0, 1020]',34.8,120,212.4,'둥근 팔꿈치 끝이 도는 자리')+bore('drum_room','x','[0, 1020]',DE+.8,212,280,'둥근 팔꿈치 통을 비켜 갑니다')+pcut('rod_open','x',ropen(ED,0,0,-125,28,R=60),218,280)
part('forearm_plate','아래팔 갑옷판',b+fx('elbow_axis',[200,0,1020]),PA,W,70,SC,SHA)
'''
p=p[:i]+new+p[j:]
T("b+=cyl('stem','z','[200, 0]',12,793,822.8,","b+=cyl('stem','z','[200, 0]',12.5,793,822.8,")
T("bearing('needle_10',","bearing('ball_25','볼 베어링 25',25,37,7,22,'6805, 25 x 37 x 7')\nbearing('needle_10',")
open('parts5.py','w').write(p)
a=open('asm5.py').read()
def R(x,y,n=1):
    global a
    assert a.count(x)==n,(a.count(x),x[:80]); a=a.replace(x,y)
R("lo_deg=0,hi_deg=110)","lo_deg=0,hi_deg=120)"); R("lo_deg=-130,hi_deg=0)","lo_deg=-125,hi_deg=0)")
R("knee_crank knee_rod shin","knee_crank knee_lever knee_axle knee_cap shin"); R("elbow_crank elbow_rod forearm","elbow_crank elbow_lever elbow_axle elbow_cap forearm")
R("('ring_70',4)","('ring_70',6)"); R("('needle_15',2)","('needle_15',6)"); R("('needle_10',4)","('needle_10',8),('ball_25',2),('joint_12',8),('joint_10',8)")
R("for n,c in(('f',3)","for n in('knee_rod','elbow_rod'):\n    A(f'  use {n}_l = part(\"{n}.part\", copies: 2)'); A(f'  use {n}_r = part(\"{n}.part\", mirror: yz, copies: 2)')\nfor n,c in(('f',3)")
i=a.index("    A(f'  // {\"왼쪽\" if h==\"l\" else \"오른쪽\"} 팔꿈치:"); j=a.index("    mot('f',s+'_hip_pitch_motor'")
a=a[:i]+r'''    side_='왼쪽' if h=='l' else '오른쪽'
    for jn,up,lo,no,ea in(('elbow',f'upper_arm_{h}',f'forearm_{h}','위팔에 가로로 누운 액추에이터',EL0),('knee',f'thigh_{h}',f'shin_{h}','허벅지 액추에이터',2*HP)):
        A(f'  // {side_} {"팔꿈치" if jn=="elbow" else "무릎"}: {no}의 크랭크가 곧은 연결봉 두 개로 아래쪽 판을 1:1로 돌립니다. 한 봉이 밀 때 다른 봉이 당깁니다')
        A(f'  joint {s}_{jn}_crank_turn = revolute({up}.crank{q}, {jn}_crank_{h}.crank{q}, same_way: true, follows: {s}_{jn}, ratio: 1, at: {ea} deg)')
        fix(f'{s}_{jn}_lever_fit',f'{lo}.{jn}_axis{q}',f'{jn}_lever_{h}.{jn}_axis{q}'); fix(f'{s}_{jn}_axle_fit',f'{lo}.{jn}_axis{q}',f'{jn}_axle_{h}.{jn}_axis{q}'); fix(f'{s}_{jn}_cap_fit',f'{lo}.{jn}_axis{q}',f'{jn}_cap_{h}.{jn}_axis{q}')
        bn,bj,bi=('needle_10','joint_10',4) if jn=='elbow' else ('needle_15','joint_12',2)
        for k_,e in enumerate(('','_b')):
            A(f'  joint {s}_{jn}_rod{e}_turn = revolute({jn}_crank_{h}.pin_top{e}{q}, {jn}_rod_{h}[{k_}].pin_top{q}, same_way: true, follows: {s}_{jn}, ratio: -1, at: {-ea} deg)')
            fix(f'{s}_{jn}_top_joint{e}',f'{jn}_rod_{h}[{k_}].pin_top{q}',f'{bj}[{4*hi+2*k_}].seat'); fix(f'{s}_{jn}_low_joint{e}',f'{jn}_rod_{h}[{k_}].pin_low{q}',f'{bj}[{4*hi+2*k_+1}].seat')
        for k_,e in enumerate(('in','out')): fix(f'{s}_{jn}_bearing_{e}',f'{up}.bearing_{e}{q}',f'{bn}[{bi+2*hi+k_}].seat')
    fix(s+'_arm_yaw_bearing',f'upper_arm_{h}.yaw_bearing',f'ring_70[{4+hi}].seat'); fix(s+'_wrist_yaw_bearing',f'forearm_{h}.wrist_bearing',f'ball_25[{hi}].seat')
'''+a[j:]
open('asm5.py','w').write(a)
