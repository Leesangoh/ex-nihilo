# runs after sup.py: rewrites the arm for an M elbow motor lying across the upper arm, opens the back of the knee
import re
p=open('parts5.py').read(); a=open('asm5.py').read()
i=p.index("b=shell('core',AR([1236,"); j=p.index("b=shell('body',AR([799,790")
arm=r'''
# ---- elbow drive: M motor across the upper arm, crank and rod 1:1 (parallelogram)
from scipy.interpolate import PchipInterpolator as _P
EMX,EMY,EMZ=194.0,3.0,1125.0      # motor centre
RE=17.0; PH=math.radians(205); epy,epz=-RE*math.sin(PH),-RE*math.cos(PH)   # crank angle with the arm straight
_n=[(1230,202.8,48.4,50,51.5,.06),(1205,202.4,44.7,46,48,.08),(1182,201.3,42.8,45.2,49,.22),(1152,198.6,41.4,45.8,52,.45),(1125,197.8,41,46,52.6,.52),(1100,198.2,40.8,44.4,50,.42),(1084,199.4,39.6,40,45.4,.28),(1066,201.5,36.7,33.4,37.4,.16),(1050,202.3,34.8,30,33.6,.12),(1030,200.7,30.9,28.9,31.6,.10),(1010,199.9,31.7,30.7,32.6,.10)]
_z=[r[0] for r in _n][::-1]; _f=[_P(_z,[r[k] for r in _n][::-1]) for k in range(1,6)]
def AR2(zs):
    o=[]
    for z in zs:
        if 1012<z<1225: v=[float(f(z)) for f in _f]; o.append([z,round(v[0],2),0]+[round(x,2) for x in v[1:]])
        else: o+=AR([z,z-1])[:1]
    return o
def AF(zs):
    o=[]
    for z in zs:
        r=list(AR([z,z-1])[0]); 
        if z<1015: r[4]=min(r[4],35.6)
        o.append(r)
    return o
CREASE=[(round(-34*math.sin(math.radians(t)),1),round(1020-34*math.cos(math.radians(t)),1)) for t in range(30,171,7)]+[(-8.1,1063.4),(-12.3,1075.4),(-21.5,1089.5),(-45,1107.7),(-80,1137),(-80,850),(-36,950)]
WEB=[(0,1020)]+[(round(-46*math.sin(math.radians(t)),1),round(1020-46*math.cos(math.radians(t)),1)) for t in range(-60,172,7)]
b=shell('core',AR2([1236,1220,1205,1190,1178,1169]),d=-1.4,cm='위팔 윗부분 천 겉면')+ball('socket',200,1290,54.4,'어깨 공 자리','cut')+NOTCH+bore('yaw_pocket','z','[200, 0]',33.6,1172.4,1231,'팔 회전 액추에이터 자리')+cab('z',(200,0),32,1172.4,1228)+bore('output_way','z','[200, 0]',25,1168,1173,'도는 출력면이 지나는 구멍')
part('arm_top','위팔 윗부분',b+fy('roll',[200,0,1290])+fz('yaw',[200,0,1160])+frame('motor',[200,0,1201.5],[0,0,-1],[1,0,0])+frame('motor_r',[200,0,1201.5],[0,0,-1],[-1,0,0]),AL,G,120,AK,AKA)
KV='[130, 1360], line([130, 1240]), line([174, 1231]), spline([[179, 1195], [184, 1150], [193, 1106]]), spline([[206, 1086], [220, 1067], [233, 1048], [243, 1030]]), line([270, 1030]), line([270, 1360])'
b=shell('plate',AR2([1345.4,1343,1338,1330,1319,1305,1290,1270,1248,1222,1205,1190,1178,1169.2]),d=1.4,cm='어깨를 덮는 흰 판')+ball('socket',200,1290,54.4,'어깨 공 자리','cut')
b+=hollow('plate_in',AR2([1238,1222,1205,1190,1178,1166]),-1)
b+=pcut('stripe','y',fan(200,1290,-30,130),-18.5,18.5,'어깨 축이 지나가는 줄')+bore('stripe_end','x','[0, 1331]',18.5,205,262,'둥근 줄 끝')+NOTCH
b+=keep('front_view','y',KV,'안쪽은 천으로 남깁니다')
b+=cyl('pin_f','y','[200, 1290]',14.4,-55,-32.6,'앞쪽 축')+cyl('pin_b','y','[200, 1290]',15,32.6,55,'뒤쪽 축, 베어링에 끼웁니다')
part('arm_plate','어깨 갑옷판',b+fy('roll',[200,0,1290]),AL,W,200,MC,MCA,extra='  // why: 어깨 벌림 축을 앞뒤로 잡는 판이라 플라스틱 대신 알루미늄을 씁니다. 안쪽 살을 덜어 낸 무게입니다\n')
b=shell('plate',AR2([1168,1155,1140,1125,1110,1098,1086,1074,1062,1050,1038,1026]),d=1.4,cm='팔꿈치로 이어지는 흰 판')+hollow('plate_in',AR2([1172,1155,1140,1125,1110,1098,1086,1074,1062,1050,1038,1022]),-1)
b+=keep('front_view','y',KV,'안쪽은 천으로 남깁니다')+scut('front_crease','x','[-80, 1137], line([-46, 1109]), spline([[-31, 1097], [-18, 1085], [-9, 1068], [-1, 1048], [9, 1022]]), line([-80, 1015])',120,280,'팔을 끝까지 굽힐 때 아래팔이 들어오는 자리')
part('elbow_plate','위팔 갑옷판',b+pcut('rod_room','y',[(222,1040),(235.3,1043),(235.3,1096),(222,1096)],-4,27,'연결봉이 지나는 안쪽 자리')+scut('back_edge','x','[70, 1112], line([42, 1099]), spline([[26, 1086], [17, 1070], [12, 1052], [9.5, 1030]]), line([9.5, 1015]), line([70, 1015])',120,280,'뒤쪽 끝을 뾰족하게 모읍니다')+fz('yaw',[200,0,1160]),PA,W,75,SC,SHA)
EA,EB=math.radians(33),math.radians(57.5); tA,tB=math.tan(EA),math.tan(EB)
low=lambda z,far:[(0,z),(-110,z-110*tB),(-110,far),(110,far),(110,z-110*tA)]
KNOB=33.2
hem2=lambda z,far:[(-110,z-110*tB)]+[(round(-KNOB*math.sin(math.radians(t)),1),round(1020-KNOB*math.cos(math.radians(t)),1)) for t in range(31,-57,-4)]+[(110,z-110*tA),(110,far),(-110,far)]
b=shell('core',AR2([1168,1155,1140,1125,1110,1098,1086,1074,1062,1050,1038,1026,1005,980,955,925]),d=-1.4,cm='위팔 아랫부분 천 겉면')+pcut('hem','x',hem2(1018.4,800),120,280,'둥근 팔꿈치 끝')+bore('lug_room','x','[0, 1020]',24.8,186,214,'아래팔 판이 도는 자리')
b+=pcut('web_way','x',WEB,186,214,'팔을 굽힐 때 판이 지나는 길')+pcut('front_crease','x',CREASE,120,280,'팔을 끝까지 굽힐 때 아래팔 윗단이 들어오는 자리')
b+=pcut('cheek_in','y',[(120,955),(171.6,955),(171.6,1026),(120,1026)],-60,60,'아래팔 안쪽을 비켜 가는 옆면')+pcut('cheek_out','y',[(228.4,955),(280,955),(280,1026),(228.4,1026)],-60,60)
b+=bore('elbow_pocket','x',f'[{EMY}, {EMZ}]',40.9,EMX-32.4,EMX+23,'팔꿈치 액추에이터 자리')+bore('elbow_rim','x',f'[{EMY}, {EMZ}]',42.4,EMX+22.6,EMX+32.2)+bore('crank_room','x',f'[{EMY}, {EMZ}]',32.6,EMX+32,280,'크랭크가 도는 자리')
_q=lambda u,v:(EMY+(u+v)*.7071,EMZ+(u-v)*.7071)
b+=pcut('cable_way','x',[_q(20,-7.6),_q(44.6,-7.6),_q(44.6,7.6),_q(20,7.6)],EMX-32.4,EMX+24,'전선 턱이 지나가는 홈')
# rod way: drawn front view, swept by the rod between arm straight and fully bent
b+=pcut('rod_way','y',[(213.2,994),(219.4,994),(219.4,1023),(236.4,1047),(236.4,1160),(229.6,1160),(229.6,1083),(213.2,1059)],-1.5,26.2,'연결봉이 오르내리는 길')
part('upper_arm','위팔 아랫부분',b+fz('yaw',[200,0,1160])+frame('elbow_motor',[EMX,EMY,EMZ],[1,0,0],[0,-.7071,.7071])+frame('elbow_motor_r',[EMX,EMY,EMZ],[1,0,0],[0,.7071,-.7071])+fx('crank',[EMX+32,EMY,EMZ])+fx('elbow_axis',[200,0,1020]),AL,G,250,AK,AKA)
# soft front of the elbow
b=shell('cloth',AR2([1114,1104,1094,1084,1074,1062,1050,1038,1024]),d=-1.8,cm='팔꿈치 안쪽 천')+keep('crook','x','[-14.2, 1052.4], line([-9.4, 1063.4]), line([-13.8, 1075]), line([-22.6, 1089.2]), line([-45, 1108.2]), line([-80, 1137]), line([-80, 1040]), line([-27.8, 1040]), line([-23, 1045.8]), line([-14.2, 1052.4])','아래팔이 들어올 때 접히는 자리')
part('elbow_knit','팔꿈치 안쪽 천',b+pcut('lug_way','x',WEB,185.6,214.4)+fz('yaw',[200,0,1160]),TPU,G,10,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
# crank and rod
b=f"""  // 팔꿈치 액추에이터 출력에 붙는 크랭크
  sketch disc_plan on yz({EMX+32.3:g}) {{ disc = circle(r: 25.5, center: [{EMY:g}, {EMZ:g}]) }}
  arm_disc = extrude(disc_plan, 3.5)
"""+cyl('pin','x',f'[{EMY+epy:.2f}, {EMZ+epz:.2f}]',5,EMX+35,EMX+41.1,'연결봉 핀')
part('elbow_crank','팔꿈치 크랭크',b+fx('crank',[EMX+32,EMY,EMZ])+fx('pin_top',[EMX+38.6,round(EMY+epy,3),round(EMZ+epz,3)]),'"4340 steel" (density: 7850 kg/m3)','#34373B',62,'made by machine then heat_treat',['made by forge then machine then heat_treat'])
zt_,zb_=EMZ+epz,1020+epz; ym=epy+EMY/2
b=f"""  // 옆에서 가운데로 한 번 꺾이는 연결봉
  sketch rod_plan on xz({-(ym+5):.2f}) {{ rod = polygon([[230.1, {zt_:.2f}], [234.8, {zt_:.2f}], [234.8, {zb_+45:.2f}], [218.6, {zb_+21:.2f}], [218.6, {zb_:.2f}], [213.6, {zb_:.2f}], [213.6, {zb_+23:.2f}], [230.1, {zb_+47:.2f}]]) }}
  rod = extrude(rod_plan, 10)
"""+cyl('top_eye','x',f'[{EMY+epy:.2f}, {zt_:.2f}]',8,230.1,234.8)+cyl('low_eye','x',f'[{epy:.2f}, {zb_:.2f}]',8,213.6,218.6)+bore('top_hole','x',f'[{EMY+epy:.2f}, {zt_:.2f}]',5.1,228,238)+bore('low_hole','x',f'[{epy:.2f}, {zb_:.2f}]',5.1,210,222)
part('elbow_rod','팔꿈치 연결봉',b+fx('pin_top',[EMX+38.6,round(EMY+epy,3),round(EMZ+epz,3)]),'"4340 steel" (density: 7850 kg/m3)','#34373B',48,'made by machine then heat_treat',['made by forge then machine'])
b=shell('core',AF([1062,1042,1020,998,975,950,922,894,866,838,815,800]),d=-1.6,cm='아래팔 천 겉면')
b+=pcut('hem','x',[(0,1017.2),(-19.6,988),(-26.6,987.4),(-38,969),(-110,860),(-110,1110),(110,1110),(110,1017.2-110*tA)],120,280,'팔꿈치 천과 만나는 윗단')+bore('knit_room','x','[0, 1020]',25.4,184,216,'팔꿈치 판 자리')+bore('knob_in','x','[0, 1020]',34,120,186.4,'둥근 팔꿈치 끝이 도는 자리')+bore('knob_out','x','[0, 1020]',34,213.6,280)
b+=cyl('lug','x','[0, 1020]',23.8,187,213,'팔꿈치 축에 걸리는 판')+"  sketch web_plan on yz(187) { web = polygon([[-15, 1000], [15, 1000], [18, 988], [-18, 988]]) }\n  web = extrude(web_plan, 26)\n"+cyl('rod_pin','x',f'[{epy:.2f}, {1020+epz:.2f}]',5,212,218.9,'연결봉 핀')
b+=bore('motor_pocket','z','[200, 0]',24.8,822.4,986.2,'손목 액추에이터 세 개의 자리')+cab('z',(200,0),22.8,830,984)+bore('stem_way','z','[200, 0]',14,798,826)+bore('cable_ring_a','z','[200, 0]',26.5,918.6,925.6)+bore('cable_ring_b','z','[200, 0]',26.5,864.4,871.4)
part('forearm','아래팔',b+fx('elbow_axis',[200,0,1020])+fz('wrist_yaw',[200,0,880])+fzm('motor',[200,0,958.8]),AL,G,170,AK,AKA)
b=plate(AF,[1060,1040,1018,995,970,942,912,880,850,822,801],1.5,-1.2,[335],.035)
b+=keep('front_view','y','[187, 1070], line([184, 1010]), spline([[180.5, 975], [181, 940], [185.5, 890], [192, 845], [199, 802]]), line([270, 802]), line([270, 1070])','안쪽은 천으로 남깁니다')+pcut('hem','x',low(1016,1110),120,280,'팔꿈치 쪽 윗단')+bore('knob_room','x','[0, 1020]',34.8,120,228.8,'둥근 팔꿈치 끝이 도는 자리')
part('forearm_plate','아래팔 갑옷판',b+fx('elbow_axis',[200,0,1020]),PA,W,70,SC,SHA)
'''
p=p[:i]+arm.lstrip('\n')+p[j:]
def T(x,y,n=1):
    global p
    assert p.count(x)==n,(p.count(x),x[:80]); p=p.replace(x,y)
# ---- knee: round thigh end, soft back
T("b+=pcut('hem','x',[(0,458),(-140,458-140*.36),(-140,250),(140,250),(140,458-140*tkB)],20,180,'무릎 천의 아래 끝')",
"""_kn=[(round(33*math.sin(math.radians(t)),1),round(460-33*math.cos(math.radians(t)),1)) for t in range(-66,34,6)]
HEM=[(-140,458-140*.36)]+_kn+[(140,458-140*tkB),(140,250),(-140,250)]
BACK=[(round(33.2*math.sin(math.radians(t)),1),round(460-33.2*math.cos(math.radians(t)),1)) for t in range(24,152,6)]+[(24,508),(40,532),(110,560),(110,330),(30,400)]
b+=pcut('hem','x',HEM,20,180,'둥근 무릎 끝')+pcut('knee_back','x',BACK,20,180,'무릎 뒤는 접히는 천으로 남깁니다')
b+=pcut('cheek_in','y',[(20,380),(H-33.4,380),(H-33.4,452),(H-32.6,454),(H-32.6,472),(20,472)],-90,90,'정강이 안쪽을 비켜 가는 옆면')+pcut('cheek_out','y',[(H+33.4,380),(180,380),(180,472),(H+32.6,472),(H+32.6,454),(H+33.4,452)],-90,90)""")
T("def plate(rowf,zs,t,ti,crease,ridge,n=33):","""b=shell('cloth',LR([570,545,520,500,480,460,440,420,400,380,366]),d=-.9,n=37,cm='무릎 뒤 천')+pcut('hem','x',[(0,458),(-140,458-140*.36),(-140,250),(140,250),(140,458-140*tkB)],20,180)
_bk=[(round(33.5*math.sin(math.radians(t)),1),round(460-33.5*math.cos(math.radians(t)),1)) for t in range(24,152,6)]+[(24.6,508.6),(40.4,532.6),(110,560.6),(110,330),(30,400)]
b+="  // 무릎 뒤쪽만 남깁니다\\n  sketch back_plan on yz { outline = polygon("+repr([list(q) for q in _bk])+") }\\n  back = cut(back_plan, outside: true)\\n"
part('knee_knit','무릎 뒤 천',b+fz('yaw',[H,0,740]),TPU,G,30,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
def plate(rowf,zs,t,ti,crease,ridge,n=33):""")
T("b+=bore('knit_room','x','[0, 460]',36.5,H-22,H+22,'무릎 판 자리')","b+=bore('knit_room','x','[0, 460]',36.5,H-22,H+22,'무릎 판 자리')+bore('knob_in','x','[0, 460]',33.7,20,H-20,'둥근 무릎 끝이 도는 자리')+bore('knob_out','x','[0, 460]',33.7,H+20,180)")
T("'[-50, 740], line([-50, 794]), spline([[-23, 786], [-11, 774], [0, 769], [11, 774], [23, 786], [50, 794]]), line([50, 740])'","'[-50, 740], line([-50, 797]), spline([[-23, 790], [-11, 779], [0, 774.4], [11, 779], [23, 790], [50, 797]]), line([50, 740])'")
T("[(H-22,56),(H+22,56),(H+14.8,79.4),(H-14.8,79.4)]","[(H-22,56),(H+22,56),(H+14.4,81),(H-14.4,81)]")
T("(H+11.2,84),(H-11.2,84)]","(H+11.4,87),(H-11.4,87)]")
open('parts5.py','w').write(p)
# ---- assembly
def R(x,y,n=1):
    global a
    assert a.count(x)==n,(a.count(x),x[:80]); a=a.replace(x,y)
R("('ball_30',4)","('ball_30',2)"); R("ball_30[{2*hi}]","ball_30[{hi}]"); R("; fix(s+'_shoulder_yaw_bearing',f'arm_top_{h}.far_bearing',f'ball_30[{2*hi+1}].seat')","")
R("arm_plate upper_arm forearm","arm_plate elbow_plate upper_arm elbow_knit elbow_crank elbow_rod forearm"); R("thigh_plate knee_crank","thigh_plate knee_knit knee_crank")
R("('m',9),('s',9)","('m',11),('s',7)")
R("lo_deg=-115,hi_deg=0)","lo_deg=-130,hi_deg=0)")
R("('shoulder_yaw','arm_top_%s.motor'),('elbow','upper_arm_%s.elbow_motor')","('shoulder_yaw','arm_top_%s.motor')")
R("('shoulder_roll','shoulder_ball_%s.motor')","('shoulder_roll','shoulder_ball_%s.motor'),('elbow','upper_arm_%s.elbow_motor')")
R("    A(f'  // {\"왼쪽\" if h==\"l\" else \"오른쪽\"} 무릎:","""    fix(s+'_elbow_plate_fit',f'upper_arm_{h}.yaw',f'elbow_plate_{h}.yaw'); fix(s+'_elbow_knit_fit',f'upper_arm_{h}.yaw',f'elbow_knit_{h}.yaw'); fix(s+'_knee_knit_fit',f'thigh_{h}.yaw',f'knee_knit_{h}.yaw')
    A(f'  // {"왼쪽" if h=="l" else "오른쪽"} 팔꿈치: 위팔에 가로로 누운 액추에이터가 크랭크와 연결봉으로 아래팔을 1:1로 돌립니다')
    A(f'  joint {s}_elbow_crank_turn = revolute(upper_arm_{h}.crank{q}, elbow_crank_{h}.crank{q}, same_way: true, follows: {s}_elbow, ratio: 1, at: {EL0} deg)')
    A(f'  joint {s}_elbow_rod_turn = revolute(elbow_crank_{h}.pin_top{q}, elbow_rod_{h}.pin_top{q}, same_way: true, follows: {s}_elbow, ratio: -1, at: {-EL0} deg)')
    A(f'  // {"왼쪽" if h=="l" else "오른쪽"} 무릎:""")
R("o=['partdown 2'","EL0=at['left_elbow']\no=['partdown 2'")
# ---- new hand: thumb muscle is drawn the right way round now, relaxed thumb close to the palm
R("""{mi if n!="thumb_muscle" else (", mirror: xz" if h=="l" else "")}""","{mi}")
R("limit: 50..110 deg, at: 52 deg","limit: 40..112 deg, at: {TT} deg"); R("limit: 20..70 deg, at: 26 deg","limit: 20..70 deg, at: {TL} deg")
R("G0=16;","G0=16; TT,TL=41,52;")
R("ratio: 0.6, at: {round(G0*.6,2)}","ratio: 0.35, at: {round(G0*.35,2)}"); R("ratio: 0.7, at: {round(G0*.7,2)}","ratio: 0.35, at: {round(G0*.35,2)}")
R("limit: 0..74 deg","limit: 0..70 deg"); R("{'lo_deg':-35,'hi_deg':25} if k>0 else {'lo_deg':-25,'hi_deg':35}","{'lo_deg':-30,'hi_deg':25} if k>0 else {'lo_deg':-25,'hi_deg':30}")
open('asm5.py','w').write(a)
