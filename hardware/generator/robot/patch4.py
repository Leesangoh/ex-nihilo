import re
s=open('gen2_v1.py').read()
def R(a,c):
    global s
    if a not in s: raise SystemExit('MISSING: '+a[:110])
    s=s.replace(a,c)
def block(a,z,txt):
    global s
    if a not in s: raise SystemExit('NOBLOCK '+a)
    i=s.index(a); j=s.find(z,i+5)
    if j<0: raise SystemExit('NOEND '+z)
    s=s[:i]+txt+s[j:]
R("import LEG,ARM,TOR,PEL,HEAD,NECK,FOOT,SOLE","import LEG,ARM,TOR,PEL,HEAD,NECK,FOOT,SOLE,BAND")
# names of the motors
R("'대형 액추에이터 300 Nm'","'무릎 액추에이터'"); R("'납작한 고관절 액추에이터'","'고관절 액추에이터 (설계 전 자리)'"); R("'중형 액추에이터 110 Nm'","'중형 액추에이터 (설계 전 자리)'"); R("'소형 액추에이터 29 Nm'","'소형 액추에이터 (설계 전 자리)'")
block("PZ=[927","# ---------- hip ball, shoulder ball",'''b=shell('hips',PEL.rows([927,914,898,882,866,850,832,810,786,762,735]),n=49,cm='골반과 허벅지 위를 한 번에 덮는 외피')
b+="  soft_top = fillet(edges(hips.near([0, 0, 927]), hips), 3)\\n"
b+=scut('hem','y','[-200, 700], line([-200, 800]), line([-168, 794]), spline([[-120, 781], [-75, 766], [-36, 752], [0, 746], [36, 752], [75, 766], [120, 781], [168, 794]]), line([200, 800]), line([200, 700])',-130,130,'바깥이 높고 안쪽이 낮은 부드러운 밑단')
for side,k in(('l',1),('r',-1)):
    b+=ball(f'dome_{side}',100*k,830,60.8,'다리가 움직이는 자리' if k>0 else None,'cut')
    b+=f"  sketch leg_{side}_1 on xy(735) {{ room = ellipse(131.2, 136.4, center: [{101.1*k}, 0]) }}\\n  sketch leg_{side}_2 on xy(800) {{ room = ellipse(124, 126.4, center: [{100.3*k}, 0]) }}\\n  sketch leg_{side}_3 on xy(832) {{ room = circle(r: 60.3, center: [{100*k}, 0]) }}\\n  leg_{side} = cut(loft: [leg_{side}_1, leg_{side}_2, leg_{side}_3])\\n"
b+=bore('hip_pocket','x','[0, 830]',62.4,-47,47,'고관절 액추에이터 두 개의 자리')+bore('yaw_pocket','z','[0, 0]',47.4,893.5,930,'허리 회전 액추에이터 자리')
b+="  // why: 다리 구멍 둘레는 다리를 들 때 늘어나는 천이고, 가운데 뼈대만 단단합니다\\n"
for s_,k in(('left',1),('right',-1)): b+=frame(f'{s_}_hip',[100*k,0,830],[1,0,0],[0,-1,0])+frame(f'{s_}_motor',[23.7*k,0,830],[k,0,0],[0,-1,0])
b+=fz('waist',[0,0,930])+fz('waist_motor',[0,0,910])+fz('base',[0,0,0])+frame('hip_mark',[100,0,830],[1,0,0],[0,-1,0])+frame('hip_mark_right',[-100,0,830],[1,0,0],[0,-1,0])
part('pelvis','골반',b,PA,W2,725,KN,KNA)

''')
R("joint_ball('shoulder_ball','어깨 공',200,1290,50,146.6,160,16.5,'shoulder',200)","joint_ball('shoulder_ball','어깨 공',200,1290,52,146.6,160,16.5,'shoulder',230,W2)")
R("def joint_ball(fn,t,x,z,r,fa,fb,fr,pit,mass):","def joint_ball(fn,t,x,z,r,fa,fb,fr,pit,mass,col=None):")
R("[0,0,1]),AL,G,mass,MC,MCA)\njoint_ball('hip","[0,0,1]),AL,col or G,mass,MC,MCA)\njoint_ball('hip")
block("# ---------- shoulder cap","# ---------- hip cup","")
block("# ---------- hip cup","def ringpart",'''# ---------- hip cup (hidden inside the pelvis cover)
cr=[[z,100,0]+[round(math.sqrt(57.5**2-(z-830)**2),2)]*3+[0] for z in(886.5,884,878,868,854,838,820,806)]+[[790,100.3,0,49,49,49,0],[766,100.8,0,46.8,46.8,46.8,0],[743,101,0,46.4,46.4,46.4,0]]
b=shell('body',cr,n=33,cm='허벅지를 매다는 고관절 컵')
b+=ball('socket',100,830,52.4,'공이 들어가는 자리','cut')
b+=pcut('mouth','y',fan(100,830,-54,82),-36,36,'골반 쪽 축이 지나가는 안쪽 구멍')
b+=cyl('pin_f','y','[100, 830]',16,-54,-26.6,'앞쪽 축')+cyl('pin_b','y','[100, 830]',16,26.6,54,'뒤쪽 축')
b+=bore('yaw_pocket','z','[101, 0]',40.5,743,769.4,'다리 회전 액추에이터 자리')
b+=fy('roll',[100,0,830])+fz('yaw',[100,0,740])+fz('yaw_motor',[101,0,743.2])
part('hip_cup','고관절 컵',b,AL,G,350,MC,MCA)
''')
R("ringpart('hip_ring','엉덩이 구리 고리',LEG,[868,852,838,822,806,792],'[0, 830]',24,21.6,150,10,fy('roll',[100,0,830]))","ringpart('hip_ring','엉덩이 구리 고리',PEL,[892,876,860,844,828,812],'[0, 850]',21,18.8,140,10,fx('hip_mark',[100,0,830]))")
# thigh
R("LEG.rows([739,720,695,","LEG.rows([842,826,808,786,762,739,718,695,")
R("b+=bore('disc_l','x','[0, 460]',28,131.5,170,'무릎 원판 자리')","b+=bore('core_room','x','[0, 460]',39,73,127,'무릎 속이 들어가는 자리')+bore('disc_l','x','[0, 460]',28,131.5,170,'무릎 원판 자리')")
lines=s.split('\n'); k=[i for i,l in enumerate(lines) if "shell('gap_ring'" in l]
assert len(k)==1
lines[k[0]]="b+=pcut('slant','y',[(20,772),(170,840),(170,900),(20,900)],-90,90,'골반 외피 속으로 들어가는 비스듬한 위 끝')+bore('cup_room','z','[100.6, 0]',51.6,739,815,'고관절 컵 자리')+ball('ball_room',100,830,58.4,None,'cut')+\"  // why: 허벅지 외피 위는 열려 있어 무릎 액추에이터의 열이 골반 밑단으로 나갑니다\\n\""
s='\n'.join(lines)
R("b+=f'  color gap_ring \"{G}\"\\n'+","b+=")
R("def ringpart(fn,t,M,zs,c,r0,r1,xc,mass,fr):","def ringpart(fn,t,M,zs,c,r0,r1,xc,mass,fr):")
# knee, elbow cores
i=s.index("+extra+('  front = cut"); j=s.index("\n",i)
s=s[:i]+"+('  front = cut(above: xz(4))\\n'+cyl('round_core','x','[0, 460]',38,cx-26,cx+26,'틈 뒤를 채우는 둥근 속') if at=='k' else '  rear = cut(below: xz(-4))\\n'+cyl('round_core','x','[0, 1020]',27,cx-19,cx+19,'틈 뒤를 채우는 둥근 속'))+extra+fr"+s[j:]
R("bore('gear_room','z','[100, 0]',34,424,560,'무릎 기어 자리')","bore('gear_room','x','[0, 460]',29,69,84,'무릎 기어 자리')+bore('pinion_room','z','[100, 0]',32.6,475,499)+bore('shaft_room','z','[100, 0]',15,495,560)")
# shin and ankle
R("405,380,350,318,285,250,215,180,145,112,84]","405,380,350,318,285,250,215,180,145,112,72]")
R("ball('ankle_room',100,90,33.4,'발목 공 자리','cut')\nb+=scut('ankle_hem','x','[-70, 60], line([-70, 122]), spline([[-36, 113], [-16, 93], [0, 84], [16, 93], [36, 113], [70, 122]]), line([70, 60])'","ball('ankle_room',100,90,37.4,'발목 공 자리','cut')+bore('rod_way','z','[101, 4]',9,110,250,'발목으로 내려가는 봉 자리')\nb+=scut('ankle_hem','x','[-70, 50], line([-70, 104]), spline([[-40, 98], [-18, 84], [0, 78], [18, 84], [40, 98], [70, 104]]), line([70, 50])'")
R("bore('gear_room','x','[0, 460]',30,69,132,'무릎 기어 자리')+ball('ankle_room'","bore('knit_room','x','[0, 460]',39,73,127,'무릎 속이 도는 자리')+bore('gear_room','x','[0, 460]',29,69,84,'무릎 기어 자리')+ball('ankle_room'")
R("b=ball('knit',100,90,32,'천으로 감싼 발목 공')","b=ball('knit',100,90,36,'천으로 감싼 발목 공')")
R("[(84,50),(116,50),(124,82),(76,82)]","[(82,48),(118,48),(124,80),(76,80)]")
block("from body import lift","# ---------- waist",'''FR=[[r[0],r[1],r[2],r[3],round(r[2]+20,2),r[5],r[6]] for r in FOOT.rows([66,62,54,42,26,8,-12,-32,-54,-78,-102,-124,-143,-156,-164,-167])]
def shoe(cm): return shell('upper',FR,axis='y',n=41,cm=cm)
b=shoe('신발 덮개, 뒤꿈치에서 발끝으로')+scut('below','x','[90, 12.5], line([-120, 12.5]), spline([[-140, 14], [-156, 17.5], [-180, 26]], smooth: start), line([-180, -40]), line([90, -40])',30,170,'밑창과 만나는 선')
b+=ball('ankle_room',100,90,37.4,'발목 공 자리','cut')
b+=scut('collar','x','[-60, 110], line([-60, 80]), spline([[-38, 74], [-18, 66], [0, 62], [18, 66], [38, 74], [60, 80]]), line([60, 110])',30,170,'앞뒤가 높은 신발 목')
b+=\'\'\'  // 발목 공 안으로 들어가는 기둥
  sketch post_plan on xy(46) { post = circle(r: 9, center: [100, 0]) }
  post = extrude(post_plan, 28)
\'\'\'+fy('ankle_roll',[100,0,90])
part('foot','신발',b,PA,W,400,SH,SHA)
b=shoe('신발과 같은 몸을 잘라 옆면이 이어집니다')
b+=scut('above','x','[90, 12.2], line([-120, 12.2]), spline([[-140, 13.7], [-156, 17.2], [-180, 25.7]], smooth: start), line([-180, 140]), line([90, 140])',30,170,'신발 덮개와 만나는 선')
b+=scut('ground','x','[90, 6], spline([[70, 3.5], [52, 0]]), line([-122, 0]), spline([[-145, 3.2], [-180, 15]], smooth: start), line([-180, -60]), line([90, -60])',30,170,'발끝과 뒤꿈치가 살짝 들린 바닥')
b+=fy('ankle_roll',[100,0,90])
part('sole','밑창',b,TPU,G,100,'made by injection_mold',['made by print, material "TPU" (density: 1200 kg/m3)'])

''')
# waist
block("# ---------- waist\n","# ---------- torso",'''# ---------- waist
def hemline(d): return 'line([-140, %g]), spline([%s])'%(1012-d,', '.join('[%g, %g]'%(y,z-d) for y,z in((-90,1010),(-45,1001),(0,990),(45,984),(90,982),(140,982))))
b=ball('liner',0,970,78,'허리를 굽힐 때 가슴 안쪽이 도는 공')
b+="  flat = cut(below: xy(929))\\n"
b+=bore('room','y','[0, 970]',62,-38.5,13.5,'십자축이 움직이는 공간')+bore('motor_pocket','y','[0, 970]',40.4,13,26.4,'중형 액추에이터 자리')
b+=\'\'\'  // 바닥판
  sketch floor_plan on xy(929) { floor = rect(100, 60, corner: 8) }
  floor = extrude(floor_plan, 2.5)
\'\'\'
b+=pcut('slot_l','y',[(20,962),(90,931),(90,1009),(20,978)],-10.5,10.5,'허리 축이 좌우로 움직이는 틈')+pcut('slot_r','y',[(-20,962),(-90,931),(-90,1009),(-20,978)],-10.5,10.5)
b+=fz('waist',[0,0,930])+fy('roll',[0,0,970])+frame('motor',[0,0,970],[0,-1,0],[0,0,1])
part('abdomen','허리 받침',b,PA,G,350,'made by print(process: "SLS")',['made by machine, material "6061-T6"'])
b=shell('band',BAND.rows([1018,1000,980,960,940,928.6]),n=41,cm='배를 감싸는 천')
b+=scut('hem','x','[-140, 1090], '+hemline(1.2)+', line([140, 1090])',-130,130,'가슴 밑단과 만나는 선')
b+=ball('liner_room',0,970,79,'안쪽 공 자리','cut')
b+=pcut('ear_l','y',[(76,955),(83.6,955),(83.6,1060),(76,1060)],-16,16,'가슴에서 내려온 귀 자리')+pcut('ear_r','y',[(-76,955),(-83.6,955),(-83.6,1060),(-76,1060)],-16,16)
b+=fz('waist',[0,0,930])
part('waist_knit','배 천',b,TPU,G,100,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
b=cyl('plate','y','[0, 970]',26,-37.5,-27,'액추에이터 출력에 붙는 판')
b+=\'\'\'  // 양옆으로 뻗은 팔
  sketch bar_plan on xz(27) { bar = rect(112, 18, center: [0, 970], corner: 4) }
  bar = extrude(bar_plan, 10.5)
  sketch arm_plan on xz(-9) { left = rect(11, 18, center: [50.5, 970])
    right = rect(11, 18, center: [-50.5, 970]) }
  arms = extrude(arm_plan, 40)
\'\'\'+cyl('pin_l','x','[0, 970]',9,50,82.6)+cyl('pin_r','x','[0, 970]',9,-82.6,-50)
b+=fy('roll',[0,0,970])+frame('pitch',[0,0,970],[1,0,0],[0,-1,0])
part('waist_cross','허리 십자축',b,'"1018 steel"',G,350,MC,['made by cast, material "304 stainless"'])

''')
# torso
R("[1384,1376,1366,1354,1340,1322,1300,1274,1244,1208,1168,1124,1078,1034,994,950]","[1384,1376,1366,1355,1344,1334,1320,1302,1280,1260,1242,1225,1206,1178,1140,1086,1034,996,955]"); R("n=61,cm='가슴 외피'","n=49,cm='가슴 외피'")
R("ball('ball_room',0,970,89.4,'배가 들어가는 자리','cut')","ball('ball_room',0,970,79.2,'허리 공이 들어가는 자리','cut')")
lines=s.split('\n')
k=[i for i,l in enumerate(lines) if l.startswith("b+=scut('hem','x','[-140, 930]")]; assert len(k)==1
lines[k[0]]="b+=scut('hem','x','[-140, 900], '+hemline(0)+', line([140, 900])',-130,130,'앞이 조금 높은 밑단')"
k=[i for i,l in enumerate(lines) if "side_l = cut(above" in l]; assert len(k)==1,k
k2=[i for i,l in enumerate(lines) if "soft_l = fillet" in l]
new='''b+=\'\'\'  // 등 가운데 바람 나가는 줄
  sketch spine_plan on xz(-70) { line = slot(from: [0, 1062], to: [0, 1262], width: 4) }
  spine = cut(spine_plan, depth: 60)
\'\'\'+f'  color spine "{G}"\\\\n'
b+="  side_l = cut(above: yz(172))\\\\n  side_r = cut(below: yz(-172))\\\\n"
b+=''+ball('dome_l',200,1290,55.6,'팔이 들어가는 자리','cut')+ball('dome_r',-200,1290,55.6,None,'cut')
b+=\'\'\'  // 허리 축을 잡는 귀
  sketch ear_plan on yz(79.6) { ear = slot(from: [0, 970], to: [0, 1034], width: 26) }
  ear_l = extrude(ear_plan, 3.4)
  sketch ear_r_plan on yz(-83) { ear = slot(from: [0, 970], to: [0, 1034], width: 26) }
  ear_r = extrude(ear_r_plan, 3.4)
\'\'\''''.replace('\\\\n','\\n')
for q in sorted(set(k+k2),reverse=True): del lines[q]
lines.insert(k[0],new); s='\n'.join(lines)
R("b+=bore('pitch_pocket','x','[0, 1112]',40.5,-26.3,26.3,'허리 숙임 액추에이터 자리')","b+=bore('pitch_pocket','x','[0, 1112]',40.5,-26.3,26.3,'허리 숙임 액추에이터 자리')+bore('belt_way','z','[0, 0]',14,1030,1090,'벨트가 내려가는 길')")
# arm
R("[1343.6,1341.5,1337,1330,1320,1306,1290,1270,1248,1222,1192,1161]","[1343.6,1341.5,1337,1330,1320,1306,1290,1270,1248,1222,1192,1158,1118,1079]")
R("ball('socket',200,1290,51.2,'어깨 공 자리','cut')","ball('socket',200,1290,52.3,'어깨 공 자리','cut')")
R("part('arm_top','어깨 외피'","""b+='''  // 가슴 쪽 둥근 목이 도는 자리
  sketch notch_plan on xz { room = path([120, 1290], line([120, 1378]), line([148, 1371.5]), line([160, 1361]), line([173.6, 1351.5]), line([173.6, 1290])) - circle(r: 54.5, center: [200, 1290]) }
  notch = cut(notch_plan, axis: x, at: 1290)
'''+bore('elbow_motor_room','z','[200.8, 0]',30,1078,1170,'팔꿈치 액추에이터가 도는 자리')
part('arm_top','어깨와 위팔'""")
R("ARM.rows([1159,1135,1108,1080,1052,1024,996,970]),cm='위팔 외피'","ARM.rows([1077.5,1060,1040,1018,996,970]),cm='팔꿈치 외피'")
R("b+=bore('motor_pocket','z','[200.8, 0]',29.4,1084,1136,'팔꿈치 액추에이터 자리')\n","b+=cyl('stem','z','[200.8, 0]',12,1070,1087,'액추에이터를 잡는 기둥')\n")
R("part('upper_arm','위팔'","part('upper_arm','팔꿈치'")
R("fz('elbow_motor',[200.8,0,1110])","fz('elbow_motor',[200.8,0,1113])")
R("b+=bore('disc_l','x','[0, 1020]',21,225.5,260,'팔꿈치 원판 자리')","b+=bore('core_room','x','[0, 1020]',28,180,220,'팔꿈치 속이 들어가는 자리')+bore('disc_l','x','[0, 1020]',21,225.5,260,'팔꿈치 원판 자리')")
R("[1068,1046,1024,1000,975,950,926,903,881]","[1068,1046,1024,1000,975,950,926,900,874,848,824,801]")
R("b+=bore('yaw_pocket','z','[200.5, 0]',29.4,881,934,'손목 회전 액추에이터 자리')","b+=bore('round_room','x','[0, 1020]',28,180,220,'팔꿈치 속이 도는 자리')+bore('yaw_pocket','z','[200.3, 0]',29.4,827,934,'손목 액추에이터 두 개의 자리')+bore('stem_way','z','[200, 0]',14,800,830)")
R("ARM.rows([879,862,842,822,802,784,768]),cm='손목으로 이어지는 외피'","ARM.rows([799.6,790,779,766]),cm='손목 커프'")
R("b+=bore('pitch_pocket','z','[200, 0]',29.4,828.4,880,'손목 숙임 액추에이터 자리')","b+=cyl('stem','z','[200, 0]',12,793,828,'액추에이터를 잡는 기둥')")
R("part('wrist_sleeve','손목'","part('wrist_sleeve','손목 커프'")
R("[-24, 789], [-11, 775], [0, 769], [11, 775], [24, 789]","[-24, 786], [-11, 774], [0, 769], [11, 774], [24, 786]")
open('gen2.py','w').write(s)
a=open('asm2_v1.py').read()
def Q(x,y):
    global a
    if x not in a: raise SystemExit('ASM MISSING '+x[:80])
    a=a.replace(x,y)
Q("'pelvis abdomen waist_cross","'pelvis abdomen waist_knit waist_cross"); Q("SD='groin hip_ball","SD='hip_ball"); Q("shoulder_ball shoulder_cap arm_top","shoulder_ball arm_top")
Q("fix('groin_l_fit','pelvis.base','groin_l.base'); fix('groin_r_fit','pelvis.base','groin_r.base')","fix('waist_knit_fit','abdomen.waist','waist_knit.waist')")
Q("fix(s+'_hip_ring_fit',f'hip_cup_{h}.roll',f'hip_ring_{h}.roll')","fix(s+'_hip_ring_fit','pelvis.hip_mark'+('' if h=='l' else '_right'),f'hip_ring_{h}.hip_mark{q}')")
Q("fix(s+'_cap_fit',f'shoulder_ball_{h}.shoulder{q}',f'shoulder_cap_{h}.shoulder{q}'); ","")
Q("s+'_shoulder_roll':6*k","s+'_shoulder_roll':5*k")
Q("J['left_hip_pitch']","J['left_shoulder_roll'].update(lo_deg=0,hi_deg=110); J['right_shoulder_roll'].update(lo_deg=-110,hi_deg=0); J['left_ankle_pitch'].update(lo_deg=-40); J['right_ankle_pitch'].update(lo_deg=-40); J['left_hip_pitch']")
open('asm2.py','w').write(a)
