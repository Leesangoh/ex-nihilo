P='WORK/cad-5931/project/'
W,G,C,K,O='#F1ECE4','#45474A','#B8733A','#121417','#D8CCBC'
def shell(name,c,q=0.12,n=33,cm=None):
    """c: rows of z, x-centre, half width, front, back"""
    m=len(c); L=name+'_'; col=lambda k:'['+', '.join(str(r[k]) for r in c)+']'
    s=f"  // {cm or '단면을 위에서 아래로 이은 외피'}\n  let {L}z = {col(0)}\n  let {L}x = {col(1)}\n  let {L}w = {col(2)}\n  let {L}f = {col(3)}\n  let {L}b = {col(4)}\n"
    s+=f"  let {L}curves = plot(i, from: 0, to: {m-1}, count: {m}, at: plot(t, from: 0, to: 360, count: {n}, at: [{L}x[i] + {L}w[i] * cos(t * 1 deg) * (1 + {q} * sin(t * 1 deg) * sin(t * 1 deg)), (max(0, sin(t * 1 deg)) * {L}b[i] + min(0, sin(t * 1 deg)) * {L}f[i]) * (1 + {q} * cos(t * 1 deg) * cos(t * 1 deg)), {L}z[i]]))\n"
    return s+f"  {name} = sew([{L}curves])\n"
def cyl(name,axis,c,r,a,b,cm=None,hole=0):
    pl={'x':'yz','y':'xz','z':'xy'}[axis]; pos=-b if axis=='y' else a
    h=f" - circle(r: {hole}, center: {c})" if hole else ""
    return (f"  // {cm}\n" if cm else "")+f"  sketch {name}_plan on {pl}({round(pos,3)}) {{ outline = circle(r: {r}, center: {c}){h} }}\n  {name} = extrude({name}_plan, {round(b-a,3)})\n"
def bore(name,axis,c,r,a,b,cm=None):
    pl={'x':'yz','y':'xz','z':'xy'}[axis]; pos=-a if axis=='y' else b
    return (f"  // {cm}\n" if cm else "")+f"  sketch {name}_plan on {pl}({round(pos,3)}) {{ outline = circle(r: {r}, center: {c}) }}\n  {name} = cut({name}_plan, depth: {round(b-a,3)})\n"
def ball(name,x,z,r,cm=None,op='revolve'):
    return (f"  // {cm}\n" if cm else "")+f"  sketch {name}_plan on xz {{ half = path([{x}, {z-r}], arc([{x}, {z+r}], through: [{x+r}, {z}])) }}\n  {name} = {op}({name}_plan, axis: y, at: {x})\n"
def pad(name,x,z,r,w,e,cm=None,op='revolve',ax='x'):
    """soft wheel about X: radius r, half width w, corner e"""
    return (f"  // {cm}\n" if cm else "")+f"  sketch {name}_plan on xz {{ half = path([{x-w}, {z}], line([{x-w}, {z+r-e}]), arc([{x-w+e}, {z+r}], center: [{x-w+e}, {z+r-e}], way: cw), line([{x+w-e}, {z+r}]), arc([{x+w}, {z+r-e}], center: [{x+w-e}, {z+r-e}], way: cw), line([{x+w}, {z}])) }}\n  {name} = {op}({name}_plan, axis: x, at: {z})\n"
def frame(n,o,z,x): return f"  frame {n} = place(origin: {o}, z: {z}, x: {x})\n"
def fx(n,o): return frame(n,o,[1,0,0],[0,-1,0])+frame(n+'_r',o,[-1,0,0],[0,-1,0])
def fy(n,o): return frame(n,o,[0,-1,0],[0,0,1])
def fz(n,o): return frame(n,o,[0,0,1],[0,-1,0])
def part(fn,title,body,mat,color,mass,made,alts=(),extra=''):
    s=f'partdown 2\npart "{title}" {{\n  material {mat}\n  color "{color}"\n  mass {mass} g\n  {made}\n'+''.join(f"  or {a}\n" for a in alts)+extra+body+"}\n"
    open(P+fn+'.part.txt','w').write(s)
AL='"7075-T6"'; PA='"PA12"'
SH='made by injection_mold then "padded knit cover" as "Padded shell"'; SHA=['made by print(process: "SLS"), material "PA12"','made by print, material "ABS"']
MC='made by machine then coat'; MCA=['made by cast, material "6061-T6"']

def motor(fn,title,d,l,mass,bolts):
    b=f'''  param d: length = {d} "지름"
  param len: length = {l} "길이"
  // 몸통
  sketch can_plan on xy(-len / 2) {{ outline = circle(d: d) }}
  can = extrude(can_plan, len - 4)
  // 출력면
  sketch out_plan on can.top {{ outline = circle(d: d - 8) }}
  output = extrude(out_plan, 4)
  soft = fillet(edges(can.bottom, can.sides), 3)
  // 출력면 볼트
  bolts = hole(output.top, at: ring(center: [0, 0], d: d - 22, count: {bolts}), d: 4.5, depth: 5)
  // 구리색 고리
  sketch band_plan on output.top {{ band = circle(d: d - 34) - circle(d: d - 40) }}
  band = cut(band_plan, depth: 1)
  color band "{C}"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
'''
    part(fn,title,b,AL,'#54585D',mass,'bought',extra=f'  designation "{title}"\n')
motor('motor_l','대형 액추에이터 300 Nm',118,58,2500,10)
motor('motor_m','중형 액추에이터 110 Nm',80,52,1350,8)
motor('motor_s','소형 액추에이터 29 Nm',58,50,730,6)

WZ=1004   # waist roll and pitch centre
# master curves -------------------------------------------------
LEG=[(886,100,15,15,15),(876,100,35,35,35),(860,100,49.5,50,50),(830,100,58,59,60),(790,101.5,60.5,62,64),(742,104,58.5,64,65),(700,103.5,60.5,67,67),(650,102.5,61.5,69,66),(600,101,60,69.5,58),(550,100,56.5,68.5,41),(505,100,54,67.5,32),(460,100,53,67,30),(415,100,52.5,64.5,30),(370,100,53,61,39),(325,100,51.5,57,54),(280,100,47.5,52,57.5),(235,100,43,47,52),(190,100,39,42,44),(145,100,36.5,38.5,38),(100,100,36,37,37),(80,100,36,37,37)]
ARM=[(1334,200,36,36,36),(1322,200,47,47,47),(1290,200,57.5,57,57),(1250,200,55.5,55,56),(1205,200,49,50,51),(1160,200,45.5,46,47),(1115,200,44,42,46.5),(1080,200,41.5,30,44),(1050,200,38.5,22,41),(1020,200,37,20,38.5),(990,200,37.5,21,38),(955,200,39,31,38),(920,200,39,38,37.5),(880,200,37,37.5,36),(840,200,34.5,34.5,34),(800,200,29.5,29,29),(775,200,25.5,25,25),(762,200,25,24.5,24.5)]

# ---------- pelvis
b=shell('belly',[(786,0,40,46,44),(812,0,46,62,60),(842,0,47.2,67.5,67),(872,0,47.2,67.5,67),(900,0,51.5,62,62),(925,0,55,56,56)],cm='골반 외피')
b+="  soft_ends = fillet(edges(belly.near([0, 0, 925]), belly), 5)\n"
b+=bore('hip_pocket_l','x','[0, 830]',62.4,1,60,'왼쪽 고관절 액추에이터 자리')+bore('hip_pocket_r','x','[0, 830]',62.4,-60,-1,'오른쪽 고관절 액추에이터 자리')
b+=bore('yaw_pocket','z','[0, 0]',47.4,893.5,926,'허리 회전 액추에이터 자리')
for s,k in(('left',1),('right',-1)): b+=frame(f'{s}_hip',[100*k,0,830],[1,0,0],[0,-1,0])+frame(f'{s}_motor',[24.2*k,0,830],[k,0,0],[0,-1,0])
b+=fz('waist',[0,0,930])+fz('waist_motor',[0,0,910])+fz('base',[0,0,0])
part('pelvis','골반',b,PA,W,1500,SH,SHA)

# ---------- ball joints: hip (link 1) and shoulder (link 1)
def joint_ball(fn,t,x,z,r,fa,fb,fr,pit,mass):
    b=ball('knit',x,z,r,'부드러운 천으로 감싼 공 모양 관절')
    b+=cyl('neck','x',f'[0, {z}]',fr,fa,fb,'안쪽 액추에이터 출력에 붙는 목')
    b+=bore('motor_pocket','y',f'[{x}, {z}]',40.5,-26.3,26.3,'중형 액추에이터 자리')
    b+=bore('pin_hole','y',f'[{x}, {z}]',17,-60,60,'바깥 외피를 잡는 축 구멍')
    b+=f'  color neck "#5A5E63"\n'+fx(pit,[x,0,z])+fy('roll',[x,0,z])+frame('motor',[x,0,z],[0,-1,0],[0,0,1])
    part(fn,t,b,AL,G,mass,MC,MCA)
joint_ball('hip_ball','고관절 공',100,830,51,47.2,62,30,'hip',620)
joint_ball('shoulder_ball','어깨 공',200,1290,51,146.5,160,24,'shoulder',330)

# ---------- hip cup (link 2)
b=shell('body',LEG[:8],cm='엉덩이에서 허벅지로 이어지는 외피')+"  seam = cut(below: xy(741))\n"
b+=ball('socket',100,830,52.6,'공이 들어가는 자리','cut')
b+='''  // 공이 드러나는 안쪽 선
  sketch hem_plan on xz { open = path([116, 900], line([108, 878]), spline([[90, 856], [76, 830], [66, 798], [56, 772]], smooth: start), line([20, 772]), line([20, 900])) }
  hem = cut(hem_plan)
'''
b+=cyl('pin_f','y','[100, 830]',16.2,-58,-26.6,'앞쪽 축')+cyl('pin_b','y','[100, 830]',16.2,26.6,58,'뒤쪽 축')
b+=cyl('ring','x','[0, 830]',27,155,159,'구리색 고리',24)
b+=f'  color ring "{C}"\n  color socket "{G}"\n  color hem "{O}"\n'+fy('roll',[100,0,830])+fz('yaw',[100,0,740])
part('hip_cup','엉덩이 외피',b,PA,W,700,SH,SHA)

# ---------- thigh
b=shell('body',LEG[3:14],cm='허벅지 외피')+"  seam = cut(above: xy(739))\n"
b+='''  // why: 무릎이 130도까지 접히도록 뒤쪽을 비웁니다
  sketch bend_plan on yz { open = polygon([[0, 460], [-130, 487.6], [-130, 330], [170, 330], [170, 824.6]]) }
  bend = cut(bend_plan)
'''
b+=bore('disc_l','x','[0, 460]',37,140,170)+bore('disc_r','x','[0, 460]',37,30,60)
b+=pad('knee_pad',100,460,62.4,47,15,'천으로 감싼 무릎 패드')
b+=bore('motor_pocket','x','[0, 460]',59.3,70.8,129.2,'대형 액추에이터 자리')
b+=bore('yaw_pocket','z','[104, 0]',40.5,682,740,'다리 회전 액추에이터 자리')
b+=f'  color knee_pad "{G}"\n  color bend "{O}"\n'
b+=fz('yaw',[100,0,740])+fz('yaw_motor',[104,0,712])+fx('knee_axis',[100,0,460])+frame('knee_motor',[100,0,460],[1,0,0],[0,-1,0])
part('thigh','허벅지',b,PA,W,1250,SH,SHA)

# ---------- shin
b=shell('body',LEG[9:],cm='정강이 외피')
b+='''  // why: 무릎이 130도까지 접히도록 뒤쪽을 비웁니다
  sketch bend_plan on yz { open = polygon([[0, 460], [-130, 482.9], [-130, 560], [170, 560], [170, 95.4]]) }
  bend = cut(bend_plan)
'''
b+=pad('pad_room',100,460,63.6,48.6,16,'무릎 패드 자리','cut')
b+=ball('ankle_room',100,90,33.6,'발목 공 자리','cut')
b+='''  // 발목 앞뒤는 높고 옆은 낮은 밑단
  sketch hem_plan on yz { low = path([-60, 60], line([-60, 118]), spline([[-34, 110], [0, 86], [34, 110], [60, 118]]), line([60, 60])) }
  hem = cut(hem_plan)
'''
b+=cyl('disc','x','[0, 460]',35.5,147.6,155.6,'무릎 옆 원판')+cyl('disc_in','x','[0, 460]',35.5,44.4,52.4,'무릎 안쪽 원판')
b+="  soft_disc = fillet(edges(disc.right, disc.sides), 2.5)\n  soft_disc_in = fillet(edges(disc_in.left, disc_in.sides), 2.5)\n"
b+=cyl('ring','x','[0, 460]',27,155,156.6,'구리색 고리',24)
b+=bore('pitch_pocket','x','[-4, 326]',40.5,73.8,126.2,'발목 앞뒤 액추에이터 자리')+bore('roll_pocket','x','[1, 240]',40.5,73.8,126.2,'발목 좌우 액추에이터 자리')
b+="  // rough: 이 두 액추에이터에서 발목까지 잇는 벨트와 봉은 그리지 않았습니다\n"
b+=cyl('pin_l','x','[0, 90]',8,132.4,136)+cyl('pin_r','x','[0, 90]',8,64,67.6)
b+=f'  color ring "{C}"\n  color hem "{O}"\n  color bend "{O}"\n'
b+=fx('knee_axis',[100,0,460])+frame('pitch_motor',[100,-4,326],[1,0,0],[0,-1,0])+frame('roll_motor',[100,1,240],[1,0,0],[0,-1,0])+fx('ankle',[100,0,90])
part('shin','정강이',b,PA,W,1150,SH,SHA)

# ---------- ankle ball, foot
b=ball('knit',100,90,32,'천으로 감싼 발목 공')
b+='''  // 발에서 올라온 기둥이 좌우로 움직이는 틈
  sketch slot_plan on xz { slot = polygon([[84, 50], [116, 50], [124, 82], [76, 82]]) }
  slot = cut(slot_plan, depth: 20, both: true)
'''+fx('ankle',[100,0,90])+fy('ankle_roll',[100,0,90])
part('ankle_ball','발목 공',b,'"1018 steel"',G,220,MC,['made by cast, material "304 stainless"'])
b=shell('upper',[(12,100,48,163,64),(24,100,50.5,167,67),(38,100,49.5,155,66),(52,100,45,122,60),(64,100,40,76,52),(74,100,37,44,43)],q=0.2,cm='신발 덮개')
b+="  soft_top = fillet(edges(upper.near([100, -40, 74]), upper), 3)\n"
b+=ball('ankle_room',100,90,33.6,'발목 공 자리','cut')
b+='''  // 바닥에 닿는 고무 밑창
  sketch sole_plan on xy { outline = path([100, -169], arc([150.5, -112], through: [137, -154]), line([147.5, 34]), arc([52.5, 34], through: [100, 69]), line([49.5, -112]), arc([100, -169], through: [63, -154])) }
  sole = extrude(sole_plan, 13)
  soft_sole = fillet(edges(sole.bottom, sole.sides), 3)
  // 발목 공 안으로 들어가는 기둥
  sketch post_plan on xy(50) { post = circle(r: 9, center: [100, 0]) }
  post = extrude(post_plan, 26)
'''
b+=f'  color sole "{G}"\n  color soft_sole "{G}"\n  color post "{G}"\n  color ankle_room "{G}"\n'+fy('ankle_roll',[100,0,90])
part('foot','발',b,PA,W,900,SH,SHA)

# ---------- waist
b=f'''  // 골반 위에서 도는 받침
  sketch collar_plan on xz {{ half = polygon([[0, 928], [51, 928], [54, 938], [52, 947], [0, 947]]) }}
  collar = revolve(collar_plan, axis: y)
'''+ball('ball_room',0,WZ,69.6,'허리 공 자리','cut')
b+=f'''  // 허리 공 안의 액추에이터를 잡는 기둥
  sketch post_plan on xy(928) {{ post = rect(26, 26, corner: 6) }}
  post = extrude(post_plan, {WZ-40.4-928})
'''
b+=fz('waist',[0,0,930])+fy('roll',[0,0,WZ])+frame('motor',[0,0,WZ],[0,-1,0],[0,0,1])
part('waist_collar','허리 받침',b,AL,'#5A5E63',480,MC,MCA)
b=ball('knit',0,WZ,68,'천으로 감싼 허리 공')
b+=bore('motor_pocket','y',f'[0, {WZ}]',40.9,-26.4,26.4,'중형 액추에이터 자리')
b+=f'''  // 받침 기둥이 좌우로 움직이는 틈
  sketch slot_plan on xz {{ slot = polygon([[-14, {WZ}], [14, {WZ}], [64, 940], [40, 926], [-40, 926], [-64, 940]]) }}
  slot = cut(slot_plan, depth: 34, both: true)
'''
b+=fy('roll',[0,0,WZ])+frame('pitch',[0,0,WZ],[1,0,0],[0,-1,0])
part('waist_ball','허리 공',b,'"6061-T6"',G,420,MC,['made by print(process: "SLM"), material "AlSi10Mg" (density: 2670 kg/m3)'])

# ---------- torso
CH=[(980,0,74,73,72),(1010,0,78,77,76),(1050,0,87,84,83),(1100,0,102,93,90),(1150,0,118,100,95),(1200,0,131,103,97),(1250,0,139,100,95),(1290,0,138,91,88),(1320,0,117,79,77),(1346,0,82,64,62),(1366,0,50,47,45)]
b=shell('chest',CH,q=0.14,n=41,cm='가슴 외피')
b+="  soft_high = fillet(edges(chest.near([0, 0, 1366]), chest), 6)\n"
b+=ball('ball_room',0,WZ,69.6,'허리 공 자리','cut')
b+='''  // 앞은 높고 옆과 뒤는 낮은 밑단
  sketch hem_plan on yz { low = path([-130, 940], line([-130, 1066]), spline([[-78, 1052], [-38, 1012], [0, 990], [50, 984], [130, 986]]), line([130, 940])) }
  hem = cut(hem_plan)
'''
for s,k in(('left',1),('right',-1)):
    a,c=((99,160) if k>0 else (-160,-99))
    b+=bore(f'{s}_shoulder_bore','x','[0, 1290]',40.5,a if k>0 else -146.4,146.4 if k>0 else c,'어깨 액추에이터 자리')
b+=bore('neck_pocket','z','[0, 0]',29.6,1318,1368,'목 액추에이터 자리')
b+='''  // rough: 허리 숙임 액추에이터에서 허리 축까지 잇는 벨트는 그리지 않았습니다
  // 등 아래 바람 구멍
  sketch vent_plan on xz(-60) { slots = repeat(slot(from: [-26, 1120], to: [26, 1120], width: 3.2), at: row(from: [0, 0], to: [0, 48], count: 7)) }
  vents = cut(vent_plan, depth: 60)
'''
b+=cyl('pin_l','x',f'[0, {WZ}]',12,68.4,74)+cyl('pin_r','x',f'[0, {WZ}]',12,-74,-68.4)
b+=bore('pitch_pocket','x','[0, 1122]',40.5,-26.3,26.3,'허리 숙임 액추에이터 자리')
b+=f'  color vents "{G}"\n  color hem "{O}"\n'
b+=frame('pitch',[0,0,WZ],[1,0,0],[0,-1,0])+fz('neck',[0,0,1380])+fz('neck_motor',[0,0,1343])+frame('pitch_motor',[0,0,1122],[1,0,0],[0,-1,0])
for s,k in(('left',1),('right',-1)): b+=frame(f'{s}_shoulder',[200*k,0,1290],[1,0,0],[0,-1,0])+frame(f'{s}_motor',[120*k,0,1290],[k,0,0],[0,-1,0])
part('torso','가슴',b,PA,W,9160,SH,SHA,extra='  // why: 외피 2.7 kg에 배터리 4.5 kg, 컴퓨터와 전원부 2.0 kg을 더한 값입니다\n')

# ---------- head
HD=[(1400,8,0,44,46,40),(1424,0,0,56,66,58)]
HD=[(1402,0,44,44,42),(1424,0,56,65,59),(1455,0,67,83,77),(1490,0,73,91,88),(1525,0,72,89,90),(1555,0,62,77,80),(1578,0,45,56,60),(1592,0,24,30,34)]
b=shell('helmet',HD,q=0.08,n=41,cm='머리 외피')
b+="  crown = fill(helmet.near([0, 0, 1592]), bulge: 0.8)\n  soft_low = fillet(edges(helmet.near([0, 0, 1402]), helmet), 8)\n"
b+='''  // 둥근 앞유리가 들어가는 자리
  sketch visor_plan on xz(130) { round_window = circle(r: 60, center: [0, 1497]) }
  visor_seat = cut(visor_plan, depth: 88)
'''
b+=cyl('neck','z','[0, 0]',31,1376,1412,'천으로 감싼 목')
b+=f'  color neck "{G}"\n  color visor_seat "{K}"\n'+fz('neck_axis',[0,0,1380])+fz('face',[0,0,1500])
part('head','머리',b,PA,W,620,SH,SHA)
for fn,t,r0,r1,col,mat,mass,g in(('visor','둥근 앞유리',56.6,0,K,'"Polycarbonate" (density: 1200 kg/m3)',140,0.6),('light_ring','구리색 빛 고리',59.6,57,'#DB9150','"Acrylic" (density: 1180 kg/m3)',20,1.0)):
    b=shell('face',[(z,x,w+g,f+g,k+g) for z,x,w,f,k in HD],q=0.08,n=41,cm='머리와 이어지는 곡면')
    b+=f'''  // 앞쪽 원만 남깁니다
  sketch window_plan on xz(130) {{ outline = circle(r: {r0}, center: [0, 1497]) }}
  window = cut(window_plan, outside: true)
  behind = cut(below: xz(43))
'''
    if r1: b+=f"  sketch hole_plan on xz(130) {{ outline = circle(r: {r1}, center: [0, 1497]) }}\n  inside = cut(hole_plan)\n"
    b+=fz('face_seat',[0,0,1500])
    part(fn,t,b,mat,col,mass,'made by thermoform then coat' if r1==0 else 'made by injection_mold',['made by injection_mold, material "Polycarbonate" (density: 1200 kg/m3)'] if r1==0 else ['made by machine, material "Acrylic" (density: 1180 kg/m3)'])

# ---------- upper arm sleeve (shoulder link 2)
b=shell('body',ARM[:7],cm='어깨에서 팔로 이어지는 외피')+"  seam = cut(below: xy(1161))\n"
b+=ball('socket',200,1290,52.6,'어깨 공 자리','cut')
b+='''  // 어깨 공이 드러나는 위쪽 선
  sketch hem_plan on xz { open = path([270, 1294], spline([[250, 1299], [225, 1310], [200, 1313], [176, 1301], [160, 1276], [148, 1252], [130, 1244]]), line([130, 1370]), line([270, 1370])) }
  hem = cut(hem_plan)
'''
b+=cyl('pin_f','y','[200, 1290]',16.2,-55,-26.6,'앞쪽 축')+cyl('pin_b','y','[200, 1290]',16.2,26.6,55,'뒤쪽 축')
b+=bore('yaw_pocket','z','[200, 0]',29.4,1161,1213,'소형 액추에이터 자리')
b+=f'  color socket "{G}"\n  color hem "{O}"\n'+fy('roll',[200,0,1290])+fz('yaw',[200,0,1160])+fz('motor',[200,0,1187.4])
part('arm_top','어깨 외피',b,PA,W,300,SH,SHA)

# ---------- upper arm
b=shell('body',ARM[3:12],cm='위팔 외피')+"  seam = cut(above: xy(1159))\n"
b+='''  // why: 팔꿈치가 130도까지 접히도록 앞쪽을 비웁니다
  sketch bend_plan on yz { open = polygon([[0, 1020], [80, 1037], [80, 930], [-100, 930], [-100, 1234.5]]) }
  bend = cut(bend_plan)
'''
b+=bore('disc_l','x','[0, 1020]',22,225,250)+bore('disc_r','x','[0, 1020]',22,150,175)
b+=pad('elbow_pad',200,1020,33.4,31.5,9,'천으로 감싼 팔꿈치 패드')
b+=bore('motor_pocket','x','[0, 1020]',29.4,174.8,225.2,'소형 액추에이터 자리')
b+=f'  color elbow_pad "{G}"\n  color bend "{O}"\n'
b+=fz('yaw',[200,0,1160])+fx('elbow_axis',[200,0,1020])+frame('motor',[200,0,1020],[1,0,0],[0,-1,0])
part('upper_arm','위팔',b,PA,W,330,SH,SHA)

# ---------- forearm
b=shell('body',ARM[7:16],cm='아래팔 외피')+"  seam = cut(below: xy(881))\n"
b+='''  // why: 팔꿈치가 130도까지 접히도록 앞쪽을 비웁니다
  sketch bend_plan on yz { open = polygon([[0, 1020], [80, 1032], [80, 1110], [-100, 1110], [-100, 805.5]]) }
  bend = cut(bend_plan)
'''
b+=pad('pad_room',200,1020,34.6,33,10,'팔꿈치 패드 자리','cut')
b+=cyl('disc','x','[0, 1020]',20.8,232,239,'팔꿈치 옆 원판')+cyl('disc_in','x','[0, 1020]',20.8,161,168,'팔꿈치 안쪽 원판')
b+="  soft_disc = fillet(edges(disc.right, disc.sides), 2)\n  soft_disc_in = fillet(edges(disc_in.left, disc_in.sides), 2)\n"
b+=bore('yaw_pocket','z','[200, 0]',29.4,881,933,'소형 액추에이터 자리')
b+=f'  color bend "{O}"\n'+fx('elbow_axis',[200,0,1020])+fz('wrist_yaw',[200,0,880])+fz('motor',[200,0,907.4])
part('forearm','아래팔 위쪽',b,PA,W,300,SH,SHA)
b=shell('body',ARM[10:],cm='손목으로 이어지는 외피')+"  seam = cut(above: xy(879))\n"
b+=ball('wrist_room',200,770,21.6,'손목 공 자리','cut')
b+='''  // 손목 앞뒤는 높고 옆은 낮은 밑단
  sketch hem_plan on yz { low = path([-40, 740], line([-40, 792]), spline([[-22, 786], [0, 767], [22, 786], [40, 792]]), line([40, 740])) }
  hem = cut(hem_plan)
'''
b+=bore('pitch_pocket','x','[0, 838]',29.3,174.6,225.4,'소형 액추에이터 자리')
b+=f'  color hem "{O}"\n'+fz('wrist_yaw',[200,0,880])+fx('wrist',[200,0,770])+frame('motor',[200,0,838],[1,0,0],[0,-1,0])
part('wrist_sleeve','아래팔 아래쪽',b,PA,W,240,SH,SHA)

# ---------- hand: palm faces +Y at zero wrist yaw, thumb on the inner side
b=shell('palm',[(757,200,15,11,11),(742,200,26,13.5,13),(722,200,35.5,15,14),(700,200,40,15,14),(680,200,41.5,14,13),(664,200,41,12,11.5)],q=0.22,cm='손등과 손바닥')
b+="  soft = fillet(edges(palm.near([200, 0, 664]), palm), 4)\n"
b+=ball('wrist_ball',200,770,20.4,'천으로 감싼 손목 공')
b+='''  // 엄지 뿌리
  thumb_base = tube(along: [[178, 5, 730], [160, 13, 715]], d: 23)
  soft_thumb = fillet(edges(thumb_base.end, thumb_base.sides), 6)
  // 잡을 때 미끄러지지 않는 손바닥 패드
  sketch grip_plan on xz(-24) { grip_pad = rect(58, 46, center: [203, 694], corner: 14) }
  grip_pad = offset(palm, by: 0.8, within: grip_plan)
'''.replace("  grip_pad = offset(palm, by: 0.8, within: grip_plan)\n","  grip_pad = extrude(grip_plan, 14)\n").replace("xz(-24)","xz(-15.2)")
b+=f'  color wrist_ball "{G}"\n  color thumb_base "{W}"\n  color grip_pad "{G}"\n'
b+=fx('wrist',[200,0,770])
for i,x in enumerate((168.4,189.5,210.6,231.7)): b+=fx(f'finger{i}',[x,0.5,657])
b+=frame('thumb',[155,16,708],[0.8,0,-0.6],[0,-1,0])
part('hand','손',b,AL,W,330,MC,MCA)
def fing(fn,t,L,d0,d1,mass,tip):
    b=f'''  // 관절에서 손끝 쪽(-Z)으로 뻗습니다
  sketch joint_plan on yz(-{d0/2-1.5}) {{ joint = circle(d: {d0-1}) }}
  joint = extrude(joint_plan, {d0-3})
  soft_joint = fillet(edges(joint.left + joint.right, joint.sides), 2.5)
  sketch top_plan on xy(-4) {{ outline = ellipse({d0}, {d0}) }}
  sketch mid_plan on xy(-{L*0.55:.1f}) {{ outline = ellipse({(d0+d1)/2+0.3}, {(d0+d1)/2+0.3}) }}
  sketch low_plan on xy(-{L-(5 if tip else 0)}) {{ outline = ellipse({d1}, {d1}) }}
  bone = loft([top_plan, mid_plan, low_plan])
'''.replace('ellipse(','ELL(')
    import re
    b=re.sub(r'ELL\(([\d.]+), [\d.]+\)',r'circle(d: \1)',b)
    if tip: b+="  soft_tip = fill(bone.end, bulge: 1)\n"
    b+=f'  color joint "{G}"\n  color soft_joint "{G}"\n'+(f'  color soft_tip "{G}"\n' if tip else '')
    b+="  frame base = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, -1, 0])\n"
    b+=f"  frame tip = place(origin: [0, 0, -{L+d1*0.42:.1f}], z: [1, 0, 0], x: [0, -1, 0])\n"
    part(fn,t,b,AL,W,mass,MC,['made by print(process: "SLM"), material "AlSi10Mg" (density: 2670 kg/m3)'])
fing('finger','손가락 첫 마디',35,18.5,16.5,26,False); fing('finger_tip','손가락 끝 마디',36,16.5,13.5,18,True)
