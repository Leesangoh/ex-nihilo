import os,glob,math,sys
sys.path.insert(0,'WORK/cadgen')
from body import LEG,ARM,TOR,PEL,HEAD,NECK,FOOT,SOLE,BAND
import numpy as np
P='WORK/cad-5931/project/'
for f in glob.glob(P+'*.part.txt'): os.remove(f)
W,W2,G,C,K,MT='#F3EFE8','#ECE6DC','#3F4246','#BC7A40','#0E1013','#5E6368'
def shell(name,rows,d=0,axis='z',n=41,cm=None):
    """rows (s,cx,cy,w,f,b,q); d grows (+) or shrinks (-) the section"""
    m=len(rows); L=name+'_'; col=lambda k,e=0:'['+', '.join(f'{round(r[k]+e,2):g}' for r in rows)+']'
    s=f"  // {cm or '단면을 차례로 이은 외피'}\n  let {L}s = {col(0)}\n  let {L}w = {col(3)}\n  let {L}f = {col(4)}\n  let {L}b = {col(5)}\n  let {L}q = {col(6)}\n"
    if d: s+=f"  param {L}grow: length = {d} \"겉면에서 띄운 거리\"\n"; g=f" + {L}grow"
    else: g=""
    if len(set(r[1] for r in rows))>1: s+=f"  let {L}x = {col(1)}\n"; cx=f"{L}x[i]"
    else: cx=f"{rows[0][1]:g}"
    if len(set(r[2] for r in rows))>1: s+=f"  let {L}y = {col(2)}\n"; cy=f"{L}y[i] + "
    else: cy='' if rows[0][2]==0 else f"{rows[0][2]:g} + "
    c,sn="cos(t * 1 deg)","sin(t * 1 deg)"
    X=f"{cx} + ({L}w[i]{g}) * {c} * (1 + {L}q[i] * {sn} * {sn})"
    Y=f"{cy}(max(0, {sn}) * ({L}b[i]{g}) + min(0, {sn}) * ({L}f[i]{g})) * (1 + {L}q[i] * {c} * {c})"
    pt=f"[{X}, {Y}, {L}s[i]]" if axis=='z' else f"[{X}, {L}s[i], {Y}]"
    s+=f"  let {L}curves = plot(i, from: 0, to: {m-1}, count: {m}, at: plot(t, from: 0, to: 360, count: {n}, at: {pt}))\n"
    return s+f"  {name} = sew([{L}curves])\n"
def cl(cm): return f"  // {cm}\n" if cm else ""
def cyl(name,axis,c,r,a,b,cm=None,hole=0):
    pl={'x':'yz','y':'xz','z':'xy'}[axis]; pos=-b if axis=='y' else a
    h=f" - circle(r: {hole}, center: {c})" if hole else ""
    return cl(cm)+f"  sketch {name}_plan on {pl}({round(pos,3)}) {{ outline = circle(r: {r}, center: {c}){h} }}\n  {name} = extrude({name}_plan, {round(b-a,3)})\n"
def bore(name,axis,c,r,a,b,cm=None):
    pl={'x':'yz','y':'xz','z':'xy'}[axis]; pos=-a if axis=='y' else b
    return cl(cm)+f"  sketch {name}_plan on {pl}({round(pos,3)}) {{ outline = circle(r: {r}, center: {c}) }}\n  {name} = cut({name}_plan, depth: {round(b-a,3)})\n"
def pcut(name,axis,pts,a,b,cm=None,corner=0,sub=''):
    pl={'x':'yz','y':'xz','z':'xy'}[axis]; pos=-a if axis=='y' else b
    k=f", corner: {corner}" if corner else ""
    return cl(cm)+f"  sketch {name}_plan on {pl}({round(pos,3)}) {{ outline = polygon({[[round(u,2),round(v,2)] for u,v in pts]}{k}){sub} }}\n  {name} = cut({name}_plan, depth: {round(b-a,3)})\n"
def scut(name,axis,path,a,b,cm=None):
    pl={'x':'yz','y':'xz','z':'xy'}[axis]; pos=-a if axis=='y' else b
    return cl(cm)+f"  sketch {name}_plan on {pl}({round(pos,3)}) {{ outline = path({path}) }}\n  {name} = cut({name}_plan, depth: {round(b-a,3)})\n"
def ball(name,x,z,r,cm=None,op='revolve'):
    return cl(cm)+f"  sketch {name}_plan on xz {{ half = path([{x}, {z-r}], arc([{x}, {z+r}], through: [{x+r}, {z}])) }}\n  {name} = {op}({name}_plan, axis: y, at: {x})\n"
def outside(name,axis,c,r,pos,cm=None):
    pl={'x':'yz','y':'xz'}[axis]
    return cl(cm)+f"  sketch {name}_plan on {pl}({pos}) {{ outline = circle(r: {r}, center: {c}) }}\n  {name} = cut({name}_plan, outside: true)\n"
def frame(n,o,z,x): return f"  frame {n} = place(origin: {o}, z: {z}, x: {x})\n"
def fx(n,o): return frame(n,o,[1,0,0],[0,-1,0])+frame(n+'_r',o,[-1,0,0],[0,-1,0])
def fy(n,o): return frame(n,o,[0,-1,0],[0,0,1])
def fz(n,o): return frame(n,o,[0,0,1],[0,-1,0])
def fan(cx,cz,a0,a1,R=90,ap=0):
    """sector, angle measured up from the inner (-X) side"""
    k=max(2,int(abs(a1-a0)/30)+1); return [(cx,cz)]+[(cx-R*math.cos(math.radians(a)),cz+R*math.sin(math.radians(a))) for a in np.linspace(a0,a1,k)]
def part(fn,title,body,mat,color,mass,made,alts=(),extra=''):
    s=f'partdown 2\npart "{title}" {{\n  material {mat}\n  color "{color}"\n  mass {mass} g\n  {made}\n'+''.join(f"  or {a}\n" for a in alts)+extra+body+"}\n"
    open(P+fn+'.part.txt','w').write(s)
AL='"7075-T6"'; PA='"PA12"'
SH='made by injection_mold then coat'; SHA=['made by print(process: "SLS"), material "PA12"','made by print, material "ABS"']
KN='made by injection_mold then "knit cover"'; KNA=SHA
MC='made by machine then coat'; MCA=['made by cast, material "6061-T6"']
TPU='"TPU" (density: 1200 kg/m3)'
CU='made by turn then coat'
L=np.linspace
# ---------- motors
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
  bolts = hole(output.top, at: ring(center: [0, 0], d: d - 22, count: {bolts}), d: 4.5, depth: 5)
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
'''
    part(fn,title,b,AL,MT,mass,'bought',extra=f'  designation "{title}"\n')
motor('motor_l','무릎 액추에이터',122,92,2690,12)
motor('motor_hip','고관절 액추에이터 (설계 전 자리)',124,45,2690,12)
motor('motor_m','중형 액추에이터 (설계 전 자리)',80,52,1350,8)
motor('motor_s','소형 액추에이터 (설계 전 자리)',58,50,730,6)

# ---------- pelvis
b=shell('hips',PEL.rows([927,914,898,882,866,850,832,810,786,762,735]),n=49,cm='골반과 허벅지 위를 한 번에 덮는 외피')
b+="  soft_top = fillet(edges(hips.near([0, 0, 927]), hips), 3)\n"
b+=scut('hem','y','[-200, 700], line([-200, 800]), line([-168, 794]), spline([[-120, 781], [-75, 766], [-36, 752], [0, 746], [36, 752], [75, 766], [120, 781], [168, 794]]), line([200, 800]), line([200, 700])',-130,130,'바깥이 높고 안쪽이 낮은 부드러운 밑단')
for side,k in(('l',1),('r',-1)):
    b+=ball(f'dome_{side}',100*k,830,60.8,'다리가 움직이는 자리' if k>0 else None,'cut')
    b+=f"  sketch leg_{side}_1 on xy(735) {{ room = ellipse(131.2, 136.4, center: [{101.1*k}, 0]) }}\n  sketch leg_{side}_2 on xy(800) {{ room = ellipse(124, 126.4, center: [{100.3*k}, 0]) }}\n  sketch leg_{side}_3 on xy(832) {{ room = circle(r: 60.3, center: [{100*k}, 0]) }}\n  leg_{side} = cut(loft: [leg_{side}_1, leg_{side}_2, leg_{side}_3])\n"
b+=bore('hip_pocket','x','[0, 830]',62.4,-47,47,'고관절 액추에이터 두 개의 자리')+bore('yaw_pocket','z','[0, 0]',47.4,893.5,930,'허리 회전 액추에이터 자리')
b+="  // why: 다리 구멍 둘레는 다리를 들 때 늘어나는 천이고, 가운데 뼈대만 단단합니다\n"
for s_,k in(('left',1),('right',-1)): b+=frame(f'{s_}_hip',[100*k,0,830],[1,0,0],[0,-1,0])+frame(f'{s_}_motor',[23.7*k,0,830],[k,0,0],[0,-1,0])
b+=fz('waist',[0,0,930])+fz('waist_motor',[0,0,910])+fz('base',[0,0,0])+frame('hip_mark',[100,0,830],[1,0,0],[0,-1,0])+frame('hip_mark_right',[-100,0,830],[1,0,0],[0,-1,0])
part('pelvis','골반',b,PA,W2,725,KN,KNA)

# ---------- hip ball, shoulder ball
def joint_ball(fn,t,x,z,r,fa,fb,fr,pit,mass,col=None):
    b=ball('knit',x,z,r,'공 모양 관절')+cyl('neck','x',f'[0, {z}]',fr,fa,fb,'안쪽 액추에이터 출력에 붙는 목')
    b+=bore('motor_pocket','y',f'[{x}, {z}]',40.5,-26.3,26.3,'중형 액추에이터 자리')+bore('pin_hole','y',f'[{x}, {z}]',17,-60,60,'바깥 외피를 잡는 축 구멍')
    part(fn,t,b+fx(pit,[x,0,z])+fy('roll',[x,0,z])+frame('motor',[x,0,z],[0,-1,0],[0,0,1]),AL,col or G,mass,MC,MCA)
joint_ball('hip_ball','고관절 공',100,830,51,46.6,62,24,'hip',380)
joint_ball('shoulder_ball','어깨 공',200,1290,52,146.6,160,16.5,'shoulder',230,W2)

# ---------- hip cup (hidden inside the pelvis cover)
cr=[[z,100,0]+[round(math.sqrt(57.5**2-(z-830)**2),2)]*3+[0] for z in(886.5,884,878,868,854,838,820,806)]+[[790,100.3,0,49,49,49,0],[766,100.8,0,46.8,46.8,46.8,0],[743,101,0,46.4,46.4,46.4,0]]
b=shell('body',cr,n=33,cm='허벅지를 매다는 고관절 컵')
b+=ball('socket',100,830,52.4,'공이 들어가는 자리','cut')
b+=pcut('mouth','y',fan(100,830,-54,82),-36,36,'골반 쪽 축이 지나가는 안쪽 구멍')
b+=cyl('pin_f','y','[100, 830]',16,-54,-26.6,'앞쪽 축')+cyl('pin_b','y','[100, 830]',16,26.6,54,'뒤쪽 축')
b+=bore('yaw_pocket','z','[101, 0]',40.5,743,769.4,'다리 회전 액추에이터 자리')
b+=fy('roll',[100,0,830])+fz('yaw',[100,0,740])+fz('yaw_motor',[101,0,743.2])
part('hip_cup','고관절 컵',b,AL,G,350,MC,MCA)
def ringpart(fn,t,M,zs,c,r0,r1,xc,mass,fr):
    b=shell('skin',M.rows(zs),d=0.5,cm='외피보다 살짝 큰 면')+outside('disc','x',c,r0,xc+100,'바깥쪽 원만 남깁니다')
    b+=f"  outer_half = cut(below: yz({xc}))\n"+bore('middle','x',c,r1,xc-5,xc+60)
    part(fn,t,b+fr,'"C110 copper" (density: 8900 kg/m3)',C,mass,'made by stamp then coat',['made by print(process: "SLM"), material "C18150 copper" (density: 8890 kg/m3)'])
ringpart('hip_ring','엉덩이 구리 고리',PEL,[892,876,860,844,828,812],'[0, 850]',21,18.8,140,10,fx('hip_mark',[100,0,830]))

# ---------- thigh
KA,KB=math.radians(33),math.radians(55)
def hem(cy,z0,up,a,b_,front=-1,far=170):
    """boundary through the axis: opening side at -a (front, going down), closing side at b_"""
tf=[(0,460),(-140,460-140*math.tan(KA)),(-140,280),(140,280),(140,460+140*math.tan(KB))]
b=shell('body',LEG.rows([842,826,808,786,762,739,718,695,668,640,612,582,550,518,486,458,430,400,372]),cm='허벅지 외피')
b+=pcut('hem','x',tf,20,180,'무릎 앞은 덮고 뒤는 비운 밑단')
b+=bore('core_room','x','[0, 460]',39,73,127,'무릎 속이 들어가는 자리')+bore('disc_l','x','[0, 460]',28,131.5,170,'무릎 원판 자리')+bore('disc_r','x','[0, 460]',28,30,68.5)
b+=bore('motor_pocket','z','[101, 0]',61.4,618,717.2,'대형 액추에이터 자리')+bore('yaw_pocket','z','[101, 0]',40.5,717.2,740,'다리 회전 액추에이터 자리')
b+=bore('shaft_room','z','[100, 0]',26,440,619,'무릎으로 내려가는 구동축 자리')
b+=pcut('slant','y',[(20,772),(170,840),(170,900),(20,900)],-90,90,'골반 외피 속으로 들어가는 비스듬한 위 끝')+bore('cup_room','z','[100.6, 0]',51.6,739,815,'고관절 컵 자리')+ball('ball_room',100,830,58.4,None,'cut')+"  // why: 허벅지 외피 위는 열려 있어 무릎 액추에이터의 열이 골반 밑단으로 나갑니다\n"
b+=fz('yaw',[100,0,740])+fz('knee_motor',[101,0,666.6])+fz('spin',[100,0,560])+fx('knee_axis',[100,0,460])
part('thigh','허벅지',b,PA,W2,550,KN,KNA)
# knit core of the knee: between both hems
def core(fn,t,M,zs,cx,cz,upper,lower,rd,hw,extra,fr,mass,at):
    b=shell('knit',M.rows(zs),d=-1.6,cm='무릎과 같은 윤곽에서 조금 안쪽' if at=='k' else '팔꿈치와 같은 윤곽에서 조금 안쪽')
    b+=pcut('top_hem','x',upper,cx-90,cx+90,'위쪽 외피와 만나는 선')+pcut('low_hem','x',lower,cx-90,cx+90,'아래쪽 외피와 만나는 선')
    b+=bore('disc_l','x',f'[0, {cz}]',rd,cx+hw,cx+90,'옆 원판 자리')+bore('disc_r','x',f'[0, {cz}]',rd,cx-90,cx-hw)+('  front = cut(above: xz(4))\n'+cyl('round_core','x','[0, 460]',38,cx-26,cx+26,'틈 뒤를 채우는 둥근 속') if at=='k' else '  rear = cut(below: xz(-4))\n'+cyl('round_core','x','[0, 1020]',27,cx-19,cx+19,'틈 뒤를 채우는 둥근 속'))+extra+fr
    part(fn,t,b,TPU,G,mass,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
cu=[(0,461.2),(-140,461.2-140*math.tan(KA)),(-140,700),(140,700),(140,461.2+140*math.tan(KB))]
cu=[(0,458.8+0),(-140,458.8-140*math.tan(KA)),(-140,700),(138.6,700),(138.6,458.8+140*math.tan(KB)-0)]
shf=460-1.5
sl=[(0,457),(-140,457-140*math.tan(KA)),(-140,260),(140,260),(140,457-140*math.tan(KB))]
cl2=[(0,458),(-140,458-140*math.tan(KA)),(-140,250),(140,250),(140,458-140*math.tan(KB))]
core('knee_knit','무릎 천',LEG,[545,520,495,470,445,420,395,370],100,460,cu,cl2,28.6,30.5,bore('gear_room','x','[0, 460]',29,69,84,'무릎 기어 자리')+bore('pinion_room','z','[100, 0]',32.6,475,499)+bore('shaft_room','z','[100, 0]',15,495,560),fx('knee_axis',[100,0,460]),150,'k')

# ---------- knee drive: shaft + bevel gear pair (no teeth drawn)
b='''  // rough: 톱니는 그리지 않은 원뿔입니다. 바깥 지름 64 mm, 모듈 4, 16개씩을 생각했습니다
  sketch cone_plan on xz { half = polygon([[100, 477], [117, 477], [132, 492], [130, 497], [100, 497]]) }
  cone = revolve(cone_plan, axis: y, at: 100)
  sketch shaft_plan on xy(490) { outline = circle(d: 28, center: [100, 0]) - circle(d: 16, center: [100, 0]) }
  shaft = extrude(shaft_plan, 130)
'''+fz('spin',[100,0,560])
part('knee_shaft','무릎 구동축과 기어',b,'"4340 steel" (density: 7850 kg/m3)','#8C9196',650,'made by turn then mill then heat_treat',['made by forge then turn then heat_treat, material "8620 steel" (density: 7850 kg/m3)'])
b='''  // rough: 톱니는 그리지 않았습니다
  sketch cone_plan on xz { half = polygon([[71.5, 460], [83, 460], [83, 477], [68, 492], [63, 490], [63, 460]]) }
  cone = revolve(cone_plan, axis: x, at: 460)
'''+fx('knee_axis',[100,0,460])
b=b.replace("[[71.5, 460], [83, 460], [83, 477], [68, 492], [63, 490], [63, 460]]","[[69.2, 460], [82.4, 460], [82.4, 476.6], [71.5, 487.5], [69.2, 487]]")
part('knee_gear','무릎 기어',b,'"4340 steel" (density: 7850 kg/m3)','#8C9196',450,'made by turn then mill then heat_treat',['made by forge then turn then heat_treat, material "8620 steel" (density: 7850 kg/m3)'])

# ---------- shin
b=shell('body',LEG.rows([530,505,480,455,430,405,380,350,318,285,250,215,180,145,112,72]),cm='정강이 외피')
b+=pcut('hem','x',[(0,457),(-140,457-140*math.tan(KA)),(-140,560),(140,560),(140,457-140*math.tan(KB))],20,180,'무릎 아래 윗단',sub=' - circle(r: 27, center: [0, 460])')
b+=bore('core_room','x','[0, 460]',46,69,131,'무릎 천이 도는 자리').replace("circle(r: 46, center: [0, 460])","polygon([[0, 457], [-140, 366.1], [-140, 560], [140, 560], [140, 257.1]])")
b+=bore('knit_room','x','[0, 460]',39,73,127,'무릎 속이 도는 자리')+bore('gear_room','x','[0, 460]',29,69,84,'무릎 기어 자리')+ball('ankle_room',100,90,37.4,'발목 공 자리','cut')+bore('rod_way','z','[101, 4]',9,110,250,'발목으로 내려가는 봉 자리')
b+=scut('ankle_hem','x','[-70, 50], line([-70, 104]), spline([[-40, 98], [-18, 84], [0, 78], [18, 84], [40, 98], [70, 104]]), line([70, 50])',40,160,'앞뒤는 높고 옆은 낮은 밑단')
b+=bore('pitch_pocket','z','[101, 4]',40.4,303,356,'발목 앞뒤 액추에이터 자리')+bore('roll_pocket','z','[101, 4]',40.4,249,303.1,'발목 좌우 액추에이터 자리')
b+="  // rough: 이 두 액추에이터에서 발목까지 잇는 봉은 그리지 않았습니다\n"
b+=fx('knee_axis',[100,0,460])+fz('pitch_motor',[101,4,329.6])+fz('roll_motor',[101,4,276])+fx('ankle',[100,0,90])
part('shin','정강이',b,PA,W2,500,KN,KNA)
ringpart('knee_ring','무릎 구리 고리',LEG,[500,485,470,455,440,420],'[0, 460]',23,20.8,131.5,10,fx('knee_axis',[100,0,460]))

# ---------- ankle ball, foot
b=ball('knit',100,90,36,'천으로 감싼 발목 공')
b+=pcut('slot','y',[(82,48),(118,48),(124,80),(76,80)],-20,20,'발에서 올라온 기둥이 좌우로 움직이는 틈')+fx('ankle',[100,0,90])+fy('ankle_roll',[100,0,90])
part('ankle_ball','발목 공',b,'"1018 steel"',G,150,MC,['made by cast, material "304 stainless"'])
FR=[[r[0],r[1],r[2],r[3],round(r[2]+20,2),r[5],r[6]] for r in FOOT.rows([66,62,54,42,26,8,-12,-32,-54,-78,-102,-124,-143,-156,-164,-167])]
def shoe(cm): return shell('upper',FR,axis='y',n=41,cm=cm)
b=shoe('신발 덮개, 뒤꿈치에서 발끝으로')+scut('below','x','[90, 12.5], line([-120, 12.5]), spline([[-140, 14], [-156, 17.5], [-180, 26]], smooth: start), line([-180, -40]), line([90, -40])',30,170,'밑창과 만나는 선')
b+=ball('ankle_room',100,90,37.4,'발목 공 자리','cut')
b+=scut('collar','x','[-60, 110], line([-60, 80]), spline([[-38, 74], [-18, 66], [0, 62], [18, 66], [38, 74], [60, 80]]), line([60, 110])',30,170,'앞뒤가 높은 신발 목')
b+='''  // 발목 공 안으로 들어가는 기둥
  sketch post_plan on xy(46) { post = circle(r: 9, center: [100, 0]) }
  post = extrude(post_plan, 28)
'''+fy('ankle_roll',[100,0,90])
part('foot','신발',b,PA,W,400,SH,SHA)
b=shoe('신발과 같은 몸을 잘라 옆면이 이어집니다')
b+=scut('above','x','[90, 12.2], line([-120, 12.2]), spline([[-140, 13.7], [-156, 17.2], [-180, 25.7]], smooth: start), line([-180, 140]), line([90, 140])',30,170,'신발 덮개와 만나는 선')
b+=scut('ground','x','[90, 6], spline([[70, 3.5], [52, 0]]), line([-122, 0]), spline([[-145, 3.2], [-180, 15]], smooth: start), line([-180, -60]), line([90, -60])',30,170,'발끝과 뒤꿈치가 살짝 들린 바닥')
b+=fy('ankle_roll',[100,0,90])
part('sole','밑창',b,TPU,G,100,'made by injection_mold',['made by print, material "TPU" (density: 1200 kg/m3)'])

# ---------- waist
def hemline(d): return 'line([-140, %g]), spline([%s])'%(1012-d,', '.join('[%g, %g]'%(y,z-d) for y,z in((-90,1010),(-45,1001),(0,990),(45,984),(90,982),(140,982))))
b=ball('liner',0,970,78,'허리를 굽힐 때 가슴 안쪽이 도는 공')
b+="  flat = cut(below: xy(929))\n"
b+=bore('room','y','[0, 970]',62,-38.5,13.5,'십자축이 움직이는 공간')+bore('motor_pocket','y','[0, 970]',40.4,13,26.4,'중형 액추에이터 자리')
b+='''  // 바닥판
  sketch floor_plan on xy(929) { floor = rect(100, 60, corner: 8) }
  floor = extrude(floor_plan, 2.5)
'''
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
b+='''  // 양옆으로 뻗은 팔
  sketch bar_plan on xz(27) { bar = rect(112, 18, center: [0, 970], corner: 4) }
  bar = extrude(bar_plan, 10.5)
  sketch arm_plan on xz(-9) { left = rect(11, 18, center: [50.5, 970])
    right = rect(11, 18, center: [-50.5, 970]) }
  arms = extrude(arm_plan, 40)
'''+cyl('pin_l','x','[0, 970]',9,50,82.6)+cyl('pin_r','x','[0, 970]',9,-82.6,-50)
b+=fy('roll',[0,0,970])+frame('pitch',[0,0,970],[1,0,0],[0,-1,0])
part('waist_cross','허리 십자축',b,'"1018 steel"',G,350,MC,['made by cast, material "304 stainless"'])

# ---------- torso
b=shell('chest',TOR.rows([1384,1376,1366,1355,1344,1334,1320,1302,1280,1260,1242,1225,1206,1178,1140,1086,1034,996,955]),n=49,cm='가슴 외피')
b+=ball('ball_room',0,970,79.2,'허리 공이 들어가는 자리','cut')
b+=scut('hem','x','[-140, 900], '+hemline(0)+', line([140, 900])',-130,130,'앞이 조금 높은 밑단')
b+='''  // 등 가운데 바람 나가는 줄
  sketch spine_plan on xz(-70) { line = slot(from: [0, 1062], to: [0, 1262], width: 4) }
  spine = cut(spine_plan, depth: 60)
'''+f'  color spine "{G}"\n'
b+="  side_l = cut(above: yz(172))\n  side_r = cut(below: yz(-172))\n"
b+=''+ball('dome_l',200,1290,55.6,'팔이 들어가는 자리','cut')+ball('dome_r',-200,1290,55.6,None,'cut')
b+='''  // 허리 축을 잡는 귀
  sketch ear_plan on yz(79.6) { ear = slot(from: [0, 970], to: [0, 1034], width: 26) }
  ear_l = extrude(ear_plan, 3.4)
  sketch ear_r_plan on yz(-83) { ear = slot(from: [0, 970], to: [0, 1034], width: 26) }
  ear_r = extrude(ear_r_plan, 3.4)
'''
for s,k in(('left',1),('right',-1)): b+=bore(f'{s}_bore','x','[0, 1290]',40.5,*((93.8,146.5) if k>0 else (-146.5,-93.8)),'어깨 액추에이터 자리')
b+=bore('collar','z','[0, 0]',53,1366,1386,'목이 올라오는 자리')+bore('neck_pocket','z','[0, 0]',29.4,1316,1367,'목 회전 액추에이터 자리')
b+=bore('pitch_pocket','x','[0, 1112]',40.5,-26.3,26.3,'허리 숙임 액추에이터 자리')+bore('belt_way','z','[0, 0]',14,1030,1090,'벨트가 내려가는 길')+"  // rough: 이 액추에이터에서 허리 축까지 잇는 벨트는 그리지 않았습니다\n"
b+=frame('pitch',[0,0,970],[1,0,0],[0,-1,0])+fz('neck',[0,0,1380])+fz('neck_motor',[0,0,1341])+frame('pitch_motor',[0,0,1112],[1,0,0],[0,-1,0])
for s,k in(('left',1),('right',-1)): b+=frame(f'{s}_shoulder',[200*k,0,1290],[1,0,0],[0,-1,0])+frame(f'{s}_motor',[120*k,0,1290],[k,0,0],[0,-1,0])
part('torso','가슴',b,PA,W,8000,SH,SHA,extra='  // why: 외피 1.5 kg에 배터리 4.5 kg, 컴퓨터와 전원부 2.0 kg을 더한 값입니다\n')

# ---------- neck, head
b=shell('knit',NECK.rows([1368,1382,1398,1416,1436]),cm='천으로 감싼 목')+fz('neck',[0,0,1380])
part('neck','목',b,TPU,G,100,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
HZ=[1400,1408,1420,1438,1462,1490,1516,1540,1560,1577,1589,1596,1600]
b=shell('helmet',HEAD.rows(HZ),n=49,cm='머리 외피')
b+="  crown = fill(helmet.near([0, 0, 1600]))\n"
b+=scut('jaw','x','[-120, 1380], line([-120, 1406]), spline([[-84, 1405], [-40, 1408], [10, 1419], [55, 1433], [100, 1440]]), line([100, 1380])',-100,100,'턱에서 뒷목으로 올라가는 선')
b+=bore('neck_room','z','[0, -2]',51,1390,1439,'목이 들어가는 자리')
VC=1500; VR=52
b+='''  // 앞유리가 들어가는 자리
  sketch visor_plan on xz(130) { round_window = circle(r: %g, center: [0, %g]) }
  visor_seat = cut(visor_plan, depth: 90)
'''%(VR+3.2,VC)
b+=fz('neck_axis',[0,0,1380])+fz('face',[0,0,1500])
part('head','머리',b,PA,W,450,SH,SHA)
for fn,t,r0,r1,col,mat,mass,g in(('visor','앞유리',VR,0,K,'"Polycarbonate" (density: 1200 kg/m3)',100,-0.8),('light_ring','구리색 빛 고리',VR+2.6,VR+.6,'#D08A4E','"Acrylic" (density: 1180 kg/m3)',20,-0.4)):
    b=shell('face',HEAD.rows([1425,1438,1462,1490,1516,1540,1560,1572]),d=g,n=49,cm='머리와 이어지는 곡면')
    b+=outside('window','y',f'[0, {VC}]',r0,130,'앞쪽 원만 남깁니다')+"  behind = cut(below: xz(41))\n"
    if r1: b+=f"  sketch hole_plan on xz(130) {{ outline = circle(r: {r1}, center: [0, {VC}]) }}\n  inside = cut(hole_plan)\n"
    part(fn,t,b+fz('face_seat',[0,0,1500]),mat,col,mass,'made by thermoform then coat' if r1==0 else 'made by injection_mold',['made by injection_mold, material "Polycarbonate" (density: 1200 kg/m3)'] if r1==0 else ['made by machine, material "Acrylic" (density: 1180 kg/m3)'])

# ---------- arm
b=shell('body',ARM.rows([1343.6,1341.5,1337,1330,1320,1306,1290,1270,1248,1222,1192,1158,1118,1079]),cm='어깨에서 팔로 이어지는 외피')
b+=ball('socket',200,1290,52.3,'어깨 공 자리','cut')
b+=pcut('stripe','y',fan(200,1290,-32,136),-18.5,18.5,'어깨 축이 지나가는 줄')+bore('stripe_end','x','[0, 1328]',18.5,205,260,'둥근 줄 끝')
b+=cyl('pin_f','y','[200, 1290]',16.2,-50.4,-26.6,'앞쪽 축')+cyl('pin_b','y','[200, 1290]',16.2,26.6,50.4,'뒤쪽 축')
b+=bore('yaw_pocket','z','[201.5, 0]',29.4,1161,1213,'팔 회전 액추에이터 자리')
b+=fy('roll',[200,0,1290])+fz('yaw',[200,0,1160])+fz('motor',[201.5,0,1187.2])
b+='''  // 가슴 쪽 둥근 목이 도는 자리
  sketch notch_plan on xz { room = path([120, 1290], line([120, 1378]), line([148, 1371.5]), line([160, 1361]), line([173.6, 1351.5]), line([173.6, 1290])) - circle(r: 54.5, center: [200, 1290]) }
  notch = cut(notch_plan, axis: x, at: 1290)
'''+bore('elbow_motor_room','z','[200.8, 0]',30,1078,1170,'팔꿈치 액추에이터가 도는 자리')
part('arm_top','어깨와 위팔',b,PA,W2,150,KN,KNA)
EA,EB=math.radians(33),math.radians(57.5); tA,tB=math.tan(EA),math.tan(EB)
def eh(z,far,side):  # closing side is the front (-y); back covers the elbow
    return [(0,z),(-110,z+110*tB),(-110,far),(110,far),(110,z-110*tA)] if side=='upper' else [(0,z),(-110,z-110*tB),(-110,far),(110,far),(110,z-110*tA)]
b=shell('body',ARM.rows([1077.5,1060,1040,1018,996,970]),cm='팔꿈치 외피')
b+=pcut('hem','x',eh(1020,860,'upper'),120,280,'팔꿈치 뒤는 덮고 앞은 비운 밑단')
b+=bore('core_room','x','[0, 1020]',28,180,220,'팔꿈치 속이 들어가는 자리')+bore('disc_l','x','[0, 1020]',21,225.5,260,'팔꿈치 원판 자리')+bore('disc_r','x','[0, 1020]',21,140,174.5)
b+=cyl('stem','z','[200.8, 0]',12,1070,1087,'액추에이터를 잡는 기둥')
b+="  // rough: 이 액추에이터에서 팔꿈치 축까지 잇는 작은 기어는 그리지 않았습니다\n"
b+=fz('yaw',[200,0,1160])+fz('elbow_motor',[200.8,0,1113])+fx('elbow_axis',[200,0,1020])
part('upper_arm','팔꿈치',b,PA,W2,150,KN,KNA)
core('elbow_knit','팔꿈치 천',ARM,[1084,1062,1040,1018,996,974,954],200,1020,eh(1018.8,1200,'upper'),eh(1018,800,"low"),21.6,24.5,'',fx('elbow_axis',[200,0,1020]),50,'e')
b=shell('body',ARM.rows([1068,1046,1024,1000,975,950,926,900,874,848,824,801]),cm='아래팔 외피')
pl=eh(1017,1110,'low'); pls='polygon('+str([[round(u,1),round(v,1)] for u,v in pl])+')'
b+=pcut('hem','x',pl,120,280,'팔꿈치 아래 윗단',sub=' - circle(r: 20, center: [0, 1020])')
b+=bore('core_room','x','[0, 1020]',40,175,225,'팔꿈치 천이 도는 자리').replace("circle(r: 40, center: [0, 1020])",pls)
b+=bore('round_room','x','[0, 1020]',28,180,220,'팔꿈치 속이 도는 자리')+bore('yaw_pocket','z','[200.3, 0]',29.4,827,934,'손목 액추에이터 두 개의 자리')+bore('stem_way','z','[200, 0]',14,800,830)
b+=fx('elbow_axis',[200,0,1020])+fz('wrist_yaw',[200,0,880])+fz('motor',[200.5,0,908])
part('forearm','아래팔',b,PA,W2,120,KN,KNA)
b=shell('body',ARM.rows([799.6,790,779,766]),cm='손목 커프')
b+=ball('wrist_room',200,770,21.6,'손목 공 자리','cut')
b+=scut('wrist_hem','x','[-50, 740], line([-50, 796]), spline([[-24, 786], [-11, 774], [0, 769], [11, 774], [24, 786], [50, 796]]), line([50, 740])',160,240,'앞뒤는 높고 옆은 낮은 밑단')
b+=cyl('stem','z','[200, 0]',12,793,828,'액추에이터를 잡는 기둥')
b+=fz('wrist_yaw',[200,0,880])+fx('wrist',[200,0,770])+fz('motor',[200,0,853.6])
part('wrist_sleeve','손목 커프',b,PA,W2,80,KN,KNA)

# ---------- hand: palm faces +Y at zero wrist yaw, thumb on the inner side
b=shell('palm',[(756,199,0,17,11,11,.05),(742,199,0,24,13,13.5,.1),(724,199,0,32,14.5,16,.16),(704,199.5,0,37,14.8,16,.2),(684,200,0,38.8,13.8,14,.22),(666,200,0,38,11.5,11.5,.2)],n=49,cm='손등과 손바닥')
b+="  soft = fillet(edges(palm.near([200, 0, 666]), palm), 4)\n"
b+=ball('wrist_room',200,770,20.6,'손목 공 자리','cut')
b+='''  // 엄지 뿌리
  thumb_base = tube(along: spline([[186, 3, 742], [173, 9, 728], [162, 15, 711]]), d: 22)
'''
b+=ball('thumb_ball',160.5,707,9.5)
b=b.replace("half = path([160.5, 697.5]","half = path([160.5, 697.5]")
b+=fx('wrist',[200,0,770])
FX=(170.8,190.4,209.8,228.6); FZ=(660,657,659,663)
for i,x in enumerate(FX): b+=fx(f'finger{i}',[x,0.5,FZ[i]])
b+=frame('thumb',[156,17.5,699.5],[0.85,0,-0.53],[0,-1,0])+frame('thumb_r',[156,17.5,699.5],[-0.85,0,0.53],[0,-1,0])
i=b.index("  // cap") if "  // cap" in b else None
# thumb ball sits off the xz plane: drop it, the tube end is rounded instead
j=b.index("  sketch thumb_ball_plan"); k=b.index("  frame wrist"); b=b[:j]+"  soft_thumb = fillet(edges(thumb_base.end, thumb_base.sides), 9)\n"+b[k:]
part('hand','손',b,AL,W,350,MC,MCA)
part('wrist_ball','손목 공',ball('knit',200,770,20.4,'천으로 감싼 손목 공')+fx('wrist',[200,0,770]),AL,G,20,MC,MCA)
def fing(fn,t,tip):
    b='''  param len: length = %d "마디 길이"
  param d0: length = %g "뿌리 지름"
  param d1: length = %g "끝 지름"
  // 관절을 감싸는 부드러운 겉면
  sketch joint_plan on xz { half = path([0, -d0 / 2 + 0.4], arc([0, d0 / 2 - 0.4], through: [d0 / 2 - 0.4, 0])) }
  knuckle = revolve(joint_plan, axis: y)
'''%((30,15,12.5) if tip else (40,16.5,15))
    if tip: b+='''  // 끝 마디
  sketch bone_plan on xz { half = path([0, 0], line([d0 / 2 - 0.4, 0]), line([d1 / 2, -len + d1 / 2]), arc([0, -len], center: [0, -len + d1 / 2], way: cw), line([0, 0])) }
'''
    else: b+='''  // 첫 마디
  sketch bone_plan on xz { half = path([0, 0], line([d0 / 2 - 0.4, 0]), line([d1 / 2 + 0.3, -len + 1]), line([0, -len + 1]), line([0, 0])) }
'''
    b+="  bone = revolve(bone_plan, axis: y)\n"
    if not tip: b+='''  // 다음 관절이 구르는 오목한 자리
  sketch room_plan on xz { half = path([0, -len - d1 / 2 - 0.2], arc([0, -len + d1 / 2 + 0.2], through: [d1 / 2 + 0.2, -len])) }
  room = cut(room_plan, axis: y)
'''
    b+="  frame base = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, -1, 0])\n"
    if not tip: b+="  frame tip = place(origin: [0, 0, -len], z: [1, 0, 0], x: [0, -1, 0])\n"
    part(fn,t,b,AL,W,18 if tip else 28,MC,['made by print(process: "SLM"), material "AlSi10Mg" (density: 2670 kg/m3)'])
fing('finger','손가락 첫 마디',False); fing('finger_tip','손가락 끝 마디',True)
b='''  param len: length = 30 "마디 길이"
  param d1: length = 12.5 "끝 지름"
  // 손끝을 감싸는 부드러운 골무
  sketch cap_plan on xz { half = path([0, -len - 0.8], arc([d1 / 2 + 0.8, -len + d1 / 2], center: [0, -len + d1 / 2], way: ccw), line([d1 / 2 + 1, -len + 14]), line([d1 / 2 + 0.2, -len + 14]), line([d1 / 2, -len + d1 / 2]), arc([0, -len], center: [0, -len + d1 / 2], way: cw)) }
  cap = revolve(cap_plan, axis: y)
  frame base = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, -1, 0])
'''
part('finger_pad','손끝 패드',b,'"Silicone" (density: 1150 kg/m3)',G,2,'made by mold',['made by print, material "TPU" (density: 1200 kg/m3)'])
