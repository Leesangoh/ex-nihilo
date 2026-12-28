import os,glob,math,sys
sys.path.insert(0,'WORK/cadgen')
from body5 import LEG,ARM,TOR,NECK,HX,SX
from body import HEAD,FOOT
import numpy as np
P='WORK/cad-5931/project/'
for f in glob.glob(P+'*.part.txt'): os.remove(f)
W,W2,G,C,K,MT='#F3EFE8','#ECE6DC','#3F4246','#BC7A40','#0E1013','#5E6368'
def tslist(n,cr):
    t=[round(x,2) for x in np.linspace(0,360,n)]
    for c in cr:
        k=min(range(len(t)),key=lambda q:abs(t[q]-c)); t[k]=c; t.insert(k,c)
    return t
def curves(L,rows,d,axis='z',n=33,crease=(),ridge=0.0,wd=55):
    """sections (s,cx,cy,w,f,b,q); d offsets, crease = angles that get a sharp long edge"""
    m=len(rows); g=lambda v:f'{round(v,2):g}'; col=lambda k,e=0:'['+', '.join(g(r[k]+e) for r in rows)+']'
    ts=tslist(n,crease); s=f"  let {L}s = {col(0)}\n  let {L}w = {col(3)}\n  let {L}f = {col(4)}\n  let {L}b = {col(5)}\n  let {L}q = {col(6)}\n  let {L}t = [{', '.join(g(t) for t in ts)}]\n"
    gr=f" + {d}" if d>0 else (f" - {-d}" if d<0 else "")
    cx=g(rows[0][1]); cy='' if not any(r[2] for r in rows) else f"{L}y[i] + "
    if len(set(r[1] for r in rows))>1: s+=f"  let {L}x = {col(1)}\n"; cx=f"{L}x[i]"
    if cy: s+=f"  let {L}y = {col(2)}\n"
    k=''
    if crease and ridge:
        tent=[max([0]+[1-min(abs(t-c),360-abs(t-c))/wd for c in crease]) for t in ts]
        s+=f"  let {L}k = [{', '.join(f'{1+ridge*v:.4g}' for v in tent)}]\n"; k=f" * {L}k[j]"
    c,sn=f"cos({L}t[j] * 1 deg)",f"sin({L}t[j] * 1 deg)"
    X=f"{cx} + ({L}w[i]{gr}) * {c} * (1 + {L}q[i] * {sn} * {sn}){k}"; Y=f"{cy}(max(0, {sn}) * ({L}b[i]{gr}) + min(0, {sn}) * ({L}f[i]{gr})) * (1 + {L}q[i] * {c} * {c}){k}"
    pt=f"[{X}, {Y}, {L}s[i]]" if axis=='z' else f"[{X}, {L}s[i], {Y}]"
    return s+f"  let {L}curves = plot(i, from: 0, to: {m-1}, count: {m}, at: plot(j, from: 0, to: {len(ts)-1}, count: {len(ts)}, at: {pt}))\n"
def shell(name,rows,d=0,axis='z',n=33,cm=None,crease=(),ridge=0.0):
    return f"  // {cm or '단면을 차례로 이은 겉면'}\n"+curves(name+'_',rows,d,axis,n,crease,ridge)+f"  {name} = sew([{name}_curves])\n"
def hollow(name,rows,d,n=33,crease=(),ridge=0.0,cm='안쪽을 비워 얇은 판으로 만듭니다'):
    return f"  // {cm}\n"+curves(name+'_',rows,d,'z',n,crease,ridge)+f"  {name} = cut(sew: [{name}_curves])\n"
def keep(name,axis,path,cm=None):
    pl={'x':'yz','y':'xz','z':'xy'}[axis]
    return cl(cm)+f"  sketch {name}_plan on {pl} {{ outline = path({path}) }}\n  {name} = cut({name}_plan, outside: true)\n"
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

import json,re
H=HX
def LR(zs):
    o=[]
    for z in zs:
        r=LEG.at(z); o.append([z,round(H+r[0],2)]+r[1:])
    return o
AR=ARM.rows; TR=TOR.rows
W,G='#F0ECE5','#383B3F'
SC='made by injection_mold then coat'; KN='made by injection_mold then "knit cover"'
AK='made by machine then "knit cover"'; AKA=['made by cast then "knit cover", material "6061-T6"']
def keep_loft(name,rows,cm): return f'  // {cm}\n'+curves(name+'_',rows,0,'z',41)+f'  {name} = cut(sew: [{name}_curves], outside: true)\n'
# ---------- motors
FAM=json.load(open('WORK/cadgen/fam_used.json'))['units_list']
def motor(fn,title,u):
    r=lambda v:round(v,2); L_=u['length']; z0=-L_/2; mf=z0+u['mount_face_z']; mt=u['mounting']; ou=u['output']; o0=ou['bolts'][0]; lp=mt.get('locating_pins'); dw=ou.get('dowels'); cb=u['cable']
    hn=re.match(r'(\d+) x (M[\d.]+) on ([\d.]+)',mt['holes']); flush=u['mount_face_z']==L_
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
    b+=f"  mount_holes = hole(rim.top, at: ring(center: [0, 0], d: {hn.group(3)}, count: {hn.group(1)}, start: 15 deg), d: {float(hn.group(2)[1:])*.84:.2f}, depth: 7)\n"
    if lp: b+=f"  mount_pins = hole(rim.top, at: ring(center: [0, 0], d: {lp['circle_d']}, count: 2, start: {lp['at_deg'][0]} deg), d: {lp['d']}, depth: {lp['depth']})  // 위치 핀 자리\n"
    b+=f"  link_holes = hole({top}.top, at: ring(center: [0, 0], d: {o0['circle_d']}, count: {o0['count']}, start: {o0['start_deg']} deg), d: {float(o0['thread'][1:])*.84:.2f}, depth: {o0['depth']})\n"
    if dw and dw['circle_d']!=o0['circle_d']: b+=f"  link_pins = hole({top}.top, at: ring(center: [0, 0], d: {dw['circle_d']}, count: {dw['count']}, start: {dw['start_deg']} deg), d: {dw['d']}, depth: {dw['depth']})\n"
    b+=f'''  bore = hole({top}.top, at: [0, 0], d: {ou['centre_bore_d']}, depth: 12)
  // 전선이 나가는 턱, 실제 유닛의 전선 고정대는 {cb['stands_out_mm']} mm까지 나와서 몸에 맞는 짧은 형이 필요합니다
  sketch cable_plan on xy({r(z0+cb['z'][0])}) {{ outline = rect(13, 14, center: [0, {r(-u['body_d']/2-3.5+7)}]) }}
  cable = extrude(cable_plan, {r(cb['z'][1]-cb['z'][0])})
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
'''
    part(fn,title,b,AL,MT,round(1000*u['mass']),'bought',extra=f'  designation "{title}"\n  // why: 속 부품은 관절 액추에이터 설계에 따로 있고, 여기서는 바깥 모양과 무게만 씁니다\n')
for k,t in(('F','허리와 고관절 액추에이터 F'),('M','관절 액추에이터 M'),('S','관절 액추에이터 S'),('XS','손목과 목 액추에이터 XS')): motor('motor_'+k.lower(),t,FAM[k])
WZ=992; FZ=1130; SD=SX-28
def fzm(n,o): return frame(n,o,[0,0,1],[-1,0,0])+frame(n+'_r',o,[0,0,1],[1,0,0])   # motor seat, cable toward the back
_c=[0]
def cab(axis,c,r,a,b):
    """slot for the cable block: up (+Z) for X motors, +X for Y motors, back (+Y) for Z motors"""
    _c[0]+=1; u,v=c; e=r+4.6
    pts=[(u-7.6,v),(u+7.6,v),(u+7.6,v+e),(u-7.6,v+e)] if axis!='y' else [(u,v-7.6),(u,v+7.6),(u+e,v+7.6),(u+e,v-7.6)]
    return pcut(f'cable_{_c[0]}',axis,pts,a,b,'전선 턱이 지나가는 홈')
# ---------- pelvis: dark core between the legs
SEAT=[[928,0,0,101,40,83.2,.09],[912,0,0,104.5,40,84.4,.10],[898,0,0,112,40,86,.17],[886,0,0,121.5,40,88.2,.29],[874,0,0,130.5,40,90.6,.4],[860,0,0,137,40,92.8,.48],[845,0,0,140.4,40,93.8,.5],[830,0,0,141.5,40,94,.5],[812,0,0,141.5,40,93.4,.49],[797,0,0,141,40,92,.46],[784.2,0,0,140,40,90.4,.42],[767.4,0,0,139.2,40,88.6,.36]]
PV=[928,912,895,876,855,832,810,790,772]
PR=TR(PV)+[[757,0,0,86,42,52,.05]]
PR[-2][3]=112; PR[-3][3]=123; PR[-2][4]=48; PR[-2][5]=60
b=cyl('housing','x','[0, 830]',64.4,-47.4,47.4,'고관절 앞뒤 액추에이터 두 개를 감싸는 통')
b+="""  // 허리로 올라가는 기둥
  sketch column_plan on xy(870) { column = rect(80, 78, corner: 14) }
  column = extrude(column_plan, 50)
"""
b+=bore('hip_pocket','x','[0, 830]',62.2,-48,48,'고관절 앞뒤 액추에이터 두 개의 자리')+cyl('sleeve','z','[0, 0]',35,918,934,'허리 회전 베어링 안쪽 고리가 앉는 목')+bore('yaw_pocket','z','[0, 0]',33.4,889.4,935,'허리 회전 액추에이터 자리')+cab('x',(0,830),58.5,-46.8,46.8)
for s_,k in(('left',1),('right',-1)): b+=frame(f'{s_}_hip',[H*k,0,830],[1,0,0],[0,-1,0])+frame(f'{s_}_motor',[23.6*k,0,830],[k,0,0],[0,-1,0])
LOWLINE='[-140, 700], line([-140, 812]), spline([[-104, 800], [-74, 783], [-50, 768], [-25, 767.2], [0, 767], [25, 767.2], [50, 768], [74, 783], [104, 800], [140, 812]]), line([140, 700])'
part('pelvis','골반',b+fz('waist',[0,0,930])+fz('waist_motor',[0,0,919])+fz('base',[0,0,0]),AL,G,620,MC,MCA)
PB=[r[:5]+[max(r[5],85)+14 if r[0]>786 else 98]+r[6:] for r in PR]
b=shell('cloth',PB,n=41,cm='배에서 다리 사이로 이어지는 천')+"  left_side = cut(above: yz(47.4))\n  right_side = cut(below: yz(-47.4))\n"
b+=keep_loft('seat_line',[[930.5]+SEAT[0][1:4]+[130]+SEAT[0][5:]]+[r[:4]+[130]+r[5:] for r in SEAT[1:]]+[[767.4,0,0,139.2,130,88.6,.36],[755,0,0,138,130,87,.33]],'양쪽 엉덩이와 한 면으로 이어지는 뒷면')
b+=bore('housing_room','x','[0, 830]',64.8,-60,60,'골반 통 자리')+pcut('column_room','y',[(-40.4,860),(40.4,860),(40.4,930),(-40.4,930)],-39.4,39.4)+bore('bearing_room','z','[0, 0]',47.2,921,931)+scut('low_line','y',LOWLINE,-120,120,'다리 사이를 둥글게 마무리합니다')
part('pelvis_knit','골반 천',b+fz('base',[0,0,0]),TPU,G,80,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
# ---------- hip link 1: carries the roll motor behind the joint
b=cyl('drum','y',f'[{H}, 830]',44,13.4,30,'좌우로 벌리는 액추에이터를 감싸는 통')+cyl('drum_back','y',f'[{H}, 830]',42.2,28,79.4)
b+="  soft = fillet(edges(drum_back.back, drum_back.sides), 4)\n  inner = cut(below: yz(47.6))\n"
b+=cyl('flange','x','[18, 830]',30,47.4,54,'고관절 앞뒤 액추에이터 출력에 붙는 판')+bore('motor_pocket','y',f'[{H}, 830]',42.2,13,28.8,'고관절 좌우 액추에이터 자리')+bore('motor_back','y',f'[{H}, 830]',40.6,16.6,77.4)+pcut('cable_up','y',[(H-7.6,830),(H+7.6,830),(H+7.6,874.8),(H-7.6,874.8)],13,31,'전선 턱이 지나가는 홈')
b+="""  // 다리 앞쪽까지 뻗어 좌우 벌림 축의 반대편을 잡는 팔
  sketch arm_plan on yz(47.6) { arm = polygon([[-46, 813], [12.8, 808], [12.8, 852], [-46, 847]]) }
  arm = extrude(arm_plan, 6.4)
"""+f"""  sketch finger_plan on xz(33) {{ outline = polygon([[47.6, 813], [{H}, 811.6], [{H}, 848.4], [47.6, 847]]) + circle(r: 18.4, center: [{H}, 830]) }}
  finger = extrude(finger_plan, 13)
"""+bore('needle_seat','y',f'[{H}, 830]',14,-47,-32,'바늘 베어링 자리')
part('hip_link','고관절 뒤 받침',b+fy('far_bearing',[H,-39.5,830])+fx('hip',[H,0,830])+fy('roll',[H,0,830])+frame('motor',[H,45.3,830],[0,-1,0],[-1,0,0])+frame('motor_r',[H,45.3,830],[0,-1,0],[1,0,0]),AL,G,330,MC,MCA)
b=shell('seat',SEAT[2:],n=49,cm='양쪽 엉덩이를 하나로 잇는 편평한 천')+"  front = cut(above: xz(-16.6))\n  inner = cut(below: yz(47.6))\n"
b+=pcut('side_ease','z',[(136.6,10),(142,52),(170,52),(170,10)],770,905,'옆에서 앞쪽과 매끈하게 만납니다')
b+=pcut('cable_room','y',[(H-8.5,830),(H+8.5,830),(H+8.5,876),(H-8.5,876)],16,31)+bore('link_room','x','[18, 830]',31,47,55)+bore('drum_room','y',f'[{H}, 830]',44.3,16,30.4,'좌우 액추에이터 통 자리')+bore('drum_back_room','y',f'[{H}, 830]',42.4,16,75.4)+bore('drum_end_room','y',f'[{H}, 830]',38.6,16,79.7)
part('hip_seat','엉덩이 천',b+bore('yaw_room','z',f'[{H}, 0]',37,760,789,'다리 회전 액추에이터 자리')+fx('hip',[H,0,830]),TPU,G,40,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
# soft knit that closes the space between pelvis and thigh
b=shell('cloth',PR,d=0,n=41,cm='골반과 이어지는 겉면')
b+="  above = cut(above: xy(928))\n  inner = cut(below: yz(47.5))\n"+hollow('leg_room',LR([905,890,876,862,846,828,808,785,760]),-.6,cm='허벅지가 들어가는 자리')
b+=scut('low_line','y',LOWLINE,-120,120)+pcut('seat_room','y',[(47,760),(220,760),(220,900),(47,900)],15.9,130,'엉덩이 천이 있는 자리')+bore('link_room','x','[0, 830]',51.5,46.7,55)+pcut('finger_room','y',[(54,808),(80,808),(80,852),(54,852)],-47.5,-31.5)
part('hip_knit','고관절 천',b+fz('base',[0,0,0]),TPU,G,40,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
b=shell('fill',LR([822,806,790,777,764.2]),d=-.8,cm='허벅지 안쪽 위를 메우는 천')
b+=keep('spot','y','[47.6, 764.2], line([51.6, 764.2]), line([64.6, 786]), line([57.6, 818]), line([47.6, 818])','골반 옆 좁은 자리만 남깁니다')+pcut('seat_room','y',[(40,760),(120,760),(120,830),(40,830)],15.8,130)+bore('link_room','x','[18, 830]',31,46.7,60)
part('hip_fill','사타구니 천',b+bore('fill_arm_room','x','[0, 830]',51.5,46,55)+fz('base',[0,0,0]),TPU,G,8,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
# ---------- hip link 2
b=shell('body',LR([893,882,868,850,830,810,790,764]),d=-4.8,cm='허벅지 맨 위 겉면')
b+=pcut('rear','y',[(0,760),(220,760),(220,960),(0,960)],12.6,130,'엉덩이 받침이 도는 자리')
b+=pcut('mouth','y',[(H-6,960),(H-6,893),(H-17,872),(H-31,848),(H-34,826),(H-27,786),(52,764),(10,764),(10,960)],-90,90,'골반 액추에이터를 비켜 갑니다')
b+=cyl('hub','y',f'[{H}, 830]',20,8,13.1,'좌우 액추에이터 출력에 붙는 축')+bore('yaw_pocket','z',f'[{H}, 0]',33.4,764,786.6,'다리 회전 액추에이터 자리')+cab('z',(H,0),32,764,781)
b+=pcut('finger_way','y',[(H+9.6,847),(H+9.6-56,879),(38,872),(36,800),(H+2.7,811)],-47.4,-31.6,'반대편을 잡는 팔이 도는 틈')+bore('finger_eye','y',f'[{H}, 830]',19.4,-47.4,-31.6)+bore('pin_hole','y',f'[{H}, 830]',7.5,-70,-20,'반대편 축 구멍')
b+=cyl('yaw_sleeve','z',f'[{H}, 0]',35,744,786.6,'다리 회전 베어링 안쪽 고리가 앉는 목')+bore('sleeve_in','z',f'[{H}, 0]',33.4,743,786.6)
b+=pcut('plate_way_back','z',[(H+20,15),(H+90,15),(H+90,45),(H+20,45)],760,785,None,sub=f' - circle(r: 48.5, center: [{H}, 0])')
part('hip_cup','고관절 앞 받침',b+fy('roll_pin',[H,-40,830])+fz('yaw_bearing',[H,0,750])+pcut('plate_way','z',[(H-4,-90),(H+90,-90),(H+90,16),(H-4,16)],760,822,'다리를 돌릴 때 갑옷판이 지나가는 자리',sub=f' - circle(r: 50, center: [{H}, 0])')+pcut('plate_way_up','z',[(H+13,-90),(H+90,-90),(H+90,16),(H+13,16)],821,856,None,sub=f' - circle(r: 48, center: [{H}, 0])')+bore('pelvis_room','x','[0, 830]',70.5,40,56.6,'골반 통을 비켜 갑니다')+fy('roll',[H,0,830])+fz('yaw',[H,0,740])+frame('yaw_motor',[H,0,757.3],[0,0,-1],[-1,0,0])+frame('yaw_motor_r',[H,0,757.3],[0,0,-1],[1,0,0]),AL,G,290,MC,MCA)
# ---------- thigh
from legdrive import K as KD,E_ as ED,pin as DP
KA,KB=math.radians(33),math.radians(55); KC=KD.c; XM=3.0
tkA,tkB=math.tan(KA),math.tan(KB)
xc=lambda z:KD.bot+(KD.top-KD.bot)*(z-460)/195      # centre plane of the rods at height z
DR=41.0                                             # round knee drum on the inner side, holds the rod ends
b=shell('core',LR([764,740,710,680,650,620,585,550,515,485,455,425,395,365]),d=-.6,n=37,cm='허벅지 천 겉면')
_kn=[(round(33*math.sin(math.radians(t)),1),round(460-33*math.cos(math.radians(t)),1)) for t in range(-66,34,6)]
HEM=[(-140,458-140*.36)]+_kn+[(140,458-140*tkB),(140,250),(-140,250)]
BACKP=[(13.2,492.6),(22.5,514),(39,547),(61,576),(110,602),(110,330),(30,400)]
BACK=[(round(33.2*math.sin(math.radians(t)),1),round(460-33.2*math.cos(math.radians(t)),1)) for t in range(24,152,6)]+BACKP
b+=pcut('hem','x',HEM,20,180,'둥근 무릎 끝')+pcut('knee_back','x',BACK,20,180,'무릎 뒤는 접히는 천으로 남깁니다')
b+=pcut('cheek_out','y',[(H+33.4,380),(180,380),(180,487),(H+32.6,487),(H+32.6,454),(H+33.4,452)],-90,90,'정강이 바깥쪽을 비켜 가는 옆면')
b+=bore('drum_room','x','[0, 460]',DR+1.2,20,H-22.6,'정강이 안쪽 무릎 통이 도는 자리')
b+=bore('motor_pocket','x','[%g, %g]'%KC,61.8,H-14,H+48+XM,'무릎 액추에이터 자리')+bore('motor_nose','x','[%g, %g]'%KC,58.2,H-34,H-13.5)+bore('motor_front','x','[%g, %g]'%KC,53.2,H-42.6,H-33.5)
b+=bore('yaw_pocket','z',f'[{H}, 0]',35.6,727.8,765,'다리 회전 액추에이터 자리')+bore('yaw_seat','z',f'[{H}, 0]',43,746,766,'다리 회전 베어링 바깥 고리 자리')
b+=pcut('rod_way','y',[(xc(662)-7,662),(xc(662)+6.2,662),(xc(470)+6.2,470),(xc(470)-6.4,470)],-33,34,'곧은 연결봉 두 개가 오르내리는 길')
b+=bore('lug_room','x','[0, 460]',34.6,H+11.4,H+20.5,'정강이 바깥 판이 도는 자리')+bore('crank_room','x','[%g, %g]'%KC,40.2,KD.top-6.2,H-41.6,'크랭크와 연결봉 머리가 도는 자리')
b+=bore('axle_hole','x','[0, 460]',7.6,H-30,H+30.6,'무릎 축 구멍')+bore('needle_in','x','[0, 460]',14,H-23,H-9.4,'바늘 베어링 자리')+bore('needle_out','x','[0, 460]',14,H-2,H+12)
part('thigh','허벅지',b+bore('pelvis_room','x','[0, 830]',73,30,56.6,'골반 통을 비켜 갑니다')+fz('yaw',[H,0,740])+frame('knee_unit',[H+45.4+XM,*KC],[-1,0,0],[0,-1,0])+fx('crank',[H-41,*KC])+fx('knee_axis',[H,0,460])+fx('bearing_in',[H-16.1,0,460])+fx('bearing_out',[H+4.7,0,460]),AL,G,650,AK,AKA)
b=shell('cloth',LR([570,545,520,500,480,460,440,420,400,380,366]),d=-.9,n=37,cm='무릎 뒤 천')+cyl('drum_cover','x','[0, 460]',DR+2.2,H-47,H-22.8,'안쪽 무릎 통 뒤를 덮는 천')+pcut('hem','x',[(0,458),(-140,458-140*.36),(-140,250),(140,250),(140,285),(48.4,400.5),(10,449)],20,180)+pcut('lug_way','x',[(10,437),(30,437),(38,390),(10,390)],H+11.6,H+20)+pcut('lever_way','x',[(-10,434),(60,434),(60,360),(-10,360)],20,H-22.4)
_bk=[(round(33.5*math.sin(math.radians(t)),1),round(460-33.5*math.cos(math.radians(t)),1)) for t in range(24,152,6)]+[(a_+.45,b_+.5) for a_,b_ in BACKP[:4]]+[(110,602.7),(110,330),(30,400)]
b+="  // 무릎 뒤쪽만 남깁니다\n  sketch back_plan on yz { outline = polygon("+repr([list(q) for q in _bk])+") }\n  back = cut(back_plan, outside: true)\n"
b+=bore('drum_room','x','[0, 460]',DR+.7,20,H-22.4,'정강이 안쪽 무릎 통 자리')+pcut('rod_way','y',[(xc(560)-6.2,560),(xc(560)+6.2,560),(xc(470)+6.2,470),(xc(470)-6.2,470)],10,33.6)
part('knee_knit','무릎 뒤 천',b+fz('yaw',[H,0,740]),TPU,G,30,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
def plate(rowf,zs,t,ti,crease,ridge,n=33):
    ins=[zs[0]+3]+zs[1:-1]+[zs[-1]-3]
    return shell('plate',rowf(zs),d=t,n=n,crease=crease,ridge=ridge,cm='얇은 흰 판의 겉면, 긴 모서리 하나가 빛을 받습니다')+hollow('plate_in',rowf(ins),ti,n=n,crease=crease,ridge=ridge)
b=plate(LR,[909,896,880,860,835,805,770,730,690,650,605,560,515,475,440,400],2.4,-.2,[315],.045)
b+=keep('leaf','y',f'[{H-90}, 380], line([{H-90}, 578]), spline([[{H-54}, 640], [{H-34}, 700], [{H-10}, 770], [{H+10}, 835], [{H+20}, 880], [{H+24}, 911]]), line([{H+90}, 911]), line([{H+90}, 380])','골반 옆으로 뾰족하게 올라가는 잎 모양')
b+=keep('back_line','x','[-110, 388.6], line([-1.6, 460.5]), line([27.6, 503]), spline([[25, 600], [23, 690], [17, 740], [4, 785], [-6, 835], [-11, 880], [-14, 911]]), spline([[-40, 884], [-65, 836], [-110, 760]])','뒤쪽은 천으로 남깁니다')
part('thigh_plate','허벅지 갑옷판',b+bore('drum_room','x','[0, 460]',DR+1.4,0,H-22,'둥근 무릎 통을 비켜 갑니다')+fz('yaw',[H,0,740]),PA,W,130,SC,SHA)
# knee drive: crank with two pins on the motor, two straight rods, lever with two pins on the shin
ST='"4340 steel" (density: 7850 kg/m3, modulus: 205 GPa, yield: 1080 MPa)'
def twin(fn_c,fn_l,title,d,xf,xl,sgn,tc,tl,bolt_r,bolt_d,bolts,dowel_d,rc,rl,web,m_c,m_l,wall):
    """crank and lever plates with two pins each. xf: motor face, xl: far face of the lever plate; sgn: side of the pins"""
    out={}
    for which,x0,t,r,base,zc in((fn_c,xf,tc,rc,'c',d.c),(fn_l,xl,tl,rl,'a',d.a)):
        a,b_=sorted((x0,x0+sgn*t)); pA,pB=DP(d,0,base),DP(d,1,base); ctr=d.top if base=='c' else d.bot; Bw=10 if d is KD else 9; e=x0+sgn*t; pn=d.pt if base=='c' else d.pin
        s="  // "+("액추에이터 출력에 붙는 판, 핀 두 개가 서로 반대편에 있습니다" if base=='c' else "아래쪽 뼈대에 붙는 판, 핀 두 개가 위 크랭크와 나란합니다")+"\n"
        if base=='c': s+=f"  sketch disc_plan on yz({a:g}) {{ disc = circle(r: {r}, center: [{zc[0]:g}, {zc[1]:g}]) }}\n  disc = extrude(disc_plan, {t:g})\n"
        if base=='c':
            rb,db=(21.7,5.5) if d is KD else (14.7,5); s+=cyl('boss','x',f'[{zc[0]:g}, {zc[1]:g}]',rb,*((xf-1,xf+db) if sgn<0 else (xf-db,xf+1)),'모터 출력 가운데 홈에 들어가 중심을 맞추고 판을 두껍게 하는 턱')
        else: s+=f"  sketch disc_plan on yz({a:g}) {{ outline = circle(r: {r}, center: [{zc[0]:g}, {zc[1]:g}]) + polygon({[[round(u,2),round(v,2)] for u,v in web]}, corner: 3) }}\n  disc = extrude(disc_plan, {t:g})\n"
        for n,q in(('a',pA),('b',pB)):
            c=f'[{q[0]:.3f}, {q[1]:.3f}]'; s1=sorted((e-sgn*1,ctr-sgn*(d.t/2+(.3 if d is KD else .15)))); s2=sorted((e-sgn*1,ctr+sgn*(Bw/2+.5)))
            s+=cyl('foot_'+n,'x',c,(11.2 if d is KD else 8.4),*[round(v,2) for v in s1],'핀 뿌리 턱' if n=='a' else None)+cyl('pin_'+n,'x',c,pn/2,*[round(v,2) for v in s2],'연결봉 핀' if n=='a' else None)
        fc_='start' if sgn<0 else 'end'; s+=f"  // 핀 뿌리를 둥글려 응력이 몰리지 않게 합니다\n  root_a = fillet(edges(disc.{fc_}, foot_a.sides), {1 if d is KD else .9})\n  root_b = fillet(edges(disc.{fc_}, foot_b.sides), {1 if d is KD else .9})\n  neck_a = fillet(edges(foot_a.{fc_}, pin_a.sides), {1.8 if d is KD else 1.4})\n  neck_b = fillet(edges(foot_b.{fc_}, pin_b.sides), {1.8 if d is KD else 1.4})\n"
        out[which]=(s,a,b_,pA,pB,ctr)
    s,a,b_,pA,pB,ctr=out[fn_c]; k=1
    for i_,an in enumerate(bolts):
        t=math.radians(d.pa+an); c=f'[{d.c[0]+bolt_r*math.sin(t):.2f}, {d.c[1]+bolt_r*math.cos(t):.2f}]'; s+=bore(f'bolt_{i_+1}','x',c,bolt_d/2+.2,a-1,b_+1,'출력 볼트 네 개' if i_==0 else None)
    for i_,an in enumerate((45,135,225,315) if d is KD else (45,135,315)):
        t=math.radians(d.pa+an); c=f'[{d.c[0]+bolt_r*math.sin(t):.2f}, {d.c[1]+bolt_r*math.cos(t):.2f}]'; dl=3.6 if d is KD else 3.0; s+=bore(f'dowel_{i_+1}','x',c,dowel_d/2,*((xf-dl,xf) if sgn<0 else (xf,xf+dl)),'토크를 받는 맞춤 핀, 모터 쪽에서만 막힌 구멍' if i_==0 else None)
    dirs=(0,d.lim[1]) if d is KD else (0,d.lim[0]); tl_=abs(d.top-d.bot)/d.L; face=b_ if sgn>0 else a; g0=(abs(d.top-face)-d.t/2)-(.3 if d is KD else .19); sm=d.r*math.cos(math.radians(27))+rc
    st=g0/tl_; lv=[]
    while st<sm: nx=min(sm,st+(sm-g0/tl_)/3+.01); lv.append((st,nx*tl_-g0)); st=nx
    for n_,(w_,qq) in enumerate((('a',pA),('b',pB))):
        s0=1 if dirs[1]>0 else -1; dr=lambda q:math.radians(d.a0+180-0+q)      # direction of the rod seen from the turning crank
        u0,u1=dr(0),dr(dirs[1]); w2=d.w/2+1; P_=[]
        for t_,sg in((u0,-s0),(u1,s0)):
            n__=(math.sin(t_+sg*math.pi/2),math.cos(t_+sg*math.pi/2)); P_.append(((qq[0]+n__[0]*w2,qq[1]+n__[1]*w2),(qq[0]+n__[0]*w2+math.sin(t_)*70,qq[1]+n__[1]*w2+math.cos(t_)*70)))
        mid=[(qq[0]+75*math.sin(u0+(u1-u0)*k_/5),qq[1]+75*math.cos(u0+(u1-u0)*k_/5)) for k_ in range(1,5)]
        poly=[P_[0][0],P_[0][1]]+mid+[P_[1][1],P_[1][0]]
        for k_,(r_,dep) in enumerate(lv):
            pl_=face if sgn>0 else a+dep; s+=("  // 기울어진 연결봉이 스치지 않게 단계로 낮춘 면\n" if n_==k_==0 else '')+f"  sketch step_{w_}{k_+1}_plan on yz({(face if sgn>0 else face+dep):.3f}) {{ outline = polygon({[[round(u,2),round(v,2)] for u,v in poly]}) - circle(r: {r_:.2f}, center: [{qq[0]:.3f}, {qq[1]:.3f}]) }}\n  step_{w_}{k_+1} = cut(step_{w_}{k_+1}_plan, depth: {dep:.3f})\n"
    part(fn_c,title+' 크랭크',s+fx('crank',[xf,*d.c])+fx('pin_top',[d.top,round(pA[0],3),round(pA[1],3)])+fx('pin_top_b',[d.top,round(pB[0],3),round(pB[1],3)]),ST,'#8C9196',m_c,'made by machine then heat_treat',['made by forge then machine then heat_treat'])
    return out[fn_l]+(m_l,)
def rod(fn,title,d,mass):
    A,B_=DP(d,0,'c'),DP(d,0,'a'); h=d.t/2; hw=d.w/2; e=d.eye; k=(d.top-d.bot)/(A[1]-B_[1]); c=lambda z:d.bot+(z-B_[1])*k
    dy=(A[0]-B_[0])/(A[1]-B_[1]); y=lambda z:B_[0]+(z-B_[1])*dy; za,zb=A[1],B_[1]
    side=lambda s_:[(d.bot+s_*h,zb-e-2),(d.bot+s_*h,zb+e),(c(zb+e+12)+s_*h,zb+e+12),(c(za-e-12)+s_*h,za-e-12),(d.top+s_*h,za-e),(d.top+s_*h,za+e+3)]
    pts=side(1)+side(-1)[::-1]
    s=f"""  // 두 눈 중심을 곧게 잇는 연결봉이라 힘이 봉을 따라 똑바로 지나갑니다
  sketch rod_plan on yz({min(d.top,d.bot)-h-3:.2f}) {{ shape = round(circle(r: {d.et}, center: [{A[0]:.3f}, {za:.3f}]) + circle(r: {e}, center: [{B_[0]:.3f}, {zb:.3f}]) + polygon([[{y(za)-hw:.3f}, {za:.3f}], [{y(za)+hw:.3f}, {za:.3f}], [{y(zb)+hw:.3f}, {zb:.3f}], [{y(zb)-hw:.3f}, {zb:.3f}]]), {5 if d is KD else 3}) }}
  rod = extrude(rod_plan, {abs(d.top-d.bot)+d.t+6:.2f})
  sketch lean_plan on xz {{ lean = polygon({[[round(u,3),round(v,3)] for u,v in pts]}) }}
  lean = cut(lean_plan, outside: true)
"""
    br=d.pin/2+1; bt=d.pt/2+1
    s+=bore('top_seat','x',f'[{A[0]:.3f}, {A[1]:.3f}]',bt,d.top-9,d.top+9,'미끄럼 부시 자리')+bore('low_seat','x',f'[{B_[0]:.3f}, {B_[1]:.3f}]',br,d.bot-9,d.bot+9)
    part(fn,title,s+fx('pin_top',[d.top,round(A[0],3),round(A[1],3)])+fx('pin_low',[d.bot,round(B_[0],3),round(B_[1],3)]),ST,'#8C9196',mass,'made by machine then heat_treat',['made by forge then machine'])
KXL=H-23.1   # far face of the knee lever
s,a_,b2_,pA,pB,ctr,ml=twin('knee_crank','knee_lever','무릎',KD,H-41,KXL,-1,5.6,9.0,29,6,(67.5,112.5,247.5,292.5),5,36.5,33,[(-22,450),(22,450),(23,378),(-23,378)],150,230,12)
LB=[(-17,418),(5,418),(-18,401),(6,401),(-17,385),(7,385)]
for i_,(u,v) in enumerate(LB): s+=bore(f'bolt_{i_+1}','x',f'[{u}, {v}]',3.1,a_-1,b2_+1,'정강이에 조이는 M6 볼트 여섯 개' if i_==0 else None)
part('knee_lever','정강이 무릎 판',s+bore('axle_hole','x','[0, 460]',7.5,a_-1,b2_+1,'무릎 축 구멍')+fx('knee_axis',[H,0,460])+fx('pin_low',[ctr,round(pA[0],3),round(pA[1],3)])+fx('pin_low_b',[ctr,round(pB[0],3),round(pB[1],3)]),ST,'#8C9196',ml,'made by machine then heat_treat',['made by forge then machine then heat_treat'])
rod('knee_rod','무릎 연결봉',KD,150)
part('knee_axle','무릎 축',cyl('axle','x','[0, 460]',7.5,H-32,H+30.4)+fx('knee_axis',[H,0,460]),ST,'#8C9196',85,'made by turn then heat_treat',['made by machine then heat_treat'])
b=cyl('disc','x','[0, 460]',DR,H-47.8,H-46.4,'안쪽 무릎을 덮는 둥근 뚜껑')+"  soft = chamfer(edges(disc.start, disc.sides), 1)\n"
part('knee_cap','무릎 안쪽 뚜껑',b+fx('knee_axis',[H,0,460]),PA,G,8,SC,SHA)
def ropen(d,which,q0,q1,a0,R=80,gap=1.8):
    "opening in the lower part for a rod: from angle a0 round to the lower edge of the rod at the end q1 of the bend"
    zc=d.a; P0=DP(d,which,'a'); s_=1 if q1>0 else -1; a1=d.a0+q1; u=(math.sin(math.radians(a1)),math.cos(math.radians(a1))); n=(math.sin(math.radians(a1+90*s_)),math.cos(math.radians(a1+90*s_))); w=d.w/2+gap
    fan_=[(zc[0]+R*math.sin(math.radians(t)),zc[1]+R*math.cos(math.radians(t))) for t in np.linspace(a0,a1,7)]
    return [zc]+fan_+[(P0[0]+u[0]*R+n[0]*w,P0[1]+u[1]*R+n[1]*w),(P0[0]+n[0]*w,P0[1]+n[1]*w)]
def bush(fn,title,di,w,des,mass):
    c=1.6 if di>12 else 1.3; r=di/2
    b=f"""  // 핀 뿌리의 둥근 자리를 피해 안쪽 양 끝을 깎았습니다
  sketch half_plan on xz {{ half = polygon([[{r:g}, {-w/2+c:g}], [{r+.8:g}, {-w/2:g}], [{r+1:g}, {-w/2:g}], [{r+1:g}, {w/2:g}], [{r+.8:g}, {w/2:g}], [{r:g}, {w/2-c:g}]]) }}
  ring = revolve(half_plan, axis: y, at: 0)
"""
    part(fn,title,b+fz('seat',[0,0,0]),'"304 stainless"','#8C9196',mass,'bought',extra=f'  designation "{des}"\n  // why: 봉이 도는 각이 작고 느려서, 눈의 살을 두껍게 남기는 얇은 부시를 씁니다\n')
bush('joint_k','미끄럼 부시 15',15,8,'PTFE lined plain bush 15 x 17 x 8',3.2)
bush('joint_t','미끄럼 부시 16',16,8,'PTFE lined plain bush 16 x 18 x 8',3.4)
bush('joint_e','미끄럼 부시 12',12,7,'PTFE lined plain bush 12 x 14 x 7',2.3)
# ---------- shin
_arc=lambda r,a,b_,n:[(round(r*math.sin(math.radians(t)),2),round(460+r*math.cos(math.radians(t)),2)) for t in np.linspace(a,b_,n)]
b=shell('core',LR([500,478,455,430,400,370,340,308,275,242,208,172,136,104,72]),d=-1.6,n=37,cm='정강이와 종아리 천 겉면')
b+=pcut('hem','x',[(0,456.8),(-140,456.8-140*.36),(-140,560),(140,560),(140,456.8-140*tkB)],20,180,'무릎 천과 만나는 윗단')
b+=cyl('drum','x','[0, 460]',DR,H-46.4,H-22.9,'안쪽 무릎 통, 연결봉 머리를 감쌉니다')+bore('cap_seat','x','[0, 460]',DR+.3,20,H-46.4,'둥근 뚜껑 자리')
b+=bore('rod_room','x','[0, 460]',39.7,H-60,H-32,'연결봉 머리가 도는 자리')+pcut('rod_open','x',ropen(KD,1,0,120,-28),20,H-32,'연결봉이 드나드는 열린 쪽')
b+=bore('lever_disc','x','[0, 460]',33.2,H-32.2,H-22.8,'강철 판 자리')+bore('foot_room','x','[0, 460]',35.8,H-32.2,H-30.9)+pcut('lever_web','x',[(-22.2,452),(22.2,452),(23.2,377.8),(-23.2,377.8)],H-32.2,H-23)
b+=bore('knit_room','x','[0, 460]',36.5,H-22.9,H+22,'허벅지 끝이 도는 자리')+bore('knob_out','x','[0, 460]',33.7,H+20,180)+cyl('lug_l','x','[0, 460]',33.5,H+12,H+19.5,'무릎 축에 걸리는 바깥 판')
b+=f"  sketch web_plan on yz({H+12}) {{ web = polygon([[-20, 440], [20, 440], [26, 400], [-26, 400]]) }}\n  web = extrude(web_plan, 7.5)\n"+bore('axle_hole','x','[0, 460]',7.5,H+11,H+21,'무릎 축 구멍')
for i_,(u,v) in enumerate(LB): b+=bore(f'tap_{i_+1}','x',f'[{u}, {v}]',2.6,H-24,H-10,'강철 판을 잡는 나사 자리' if i_==0 else None)+bore(f'reach_{i_+1}','x',f'[{u}, {v}]',5.4,20,H-32.1,'나사를 넣는 구멍, 흰 판과 천 아래에 숨습니다' if i_==0 else None)
b+=ball('ankle_room',H,90,28.5,'발목 공 자리','cut')
b+=scut('ankle_hem','x','[-70, 50], line([-70, 104]), spline([[-34, 99], [-16, 86], [0, 80], [16, 86], [34, 99], [70, 104]]), line([70, 50])',20,170,'앞뒤는 높고 옆은 낮은 밑단')
b+=bore('pitch_pocket','z',f'[{H+.5}, 9]',42.2,298.9,363.6,'발목 앞뒤 액추에이터 자리')+bore('roll_pocket','z',f'[{H+.3}, 4]',33.3,240.2,299.2,'발목 좌우 액추에이터 자리')+cab('z',(H+.5,9),40.5,345,363.6)+cab('z',(H+.3,4),32,284,299.2)+bore('rod_way','z',f'[{H}, 2]',9,105,242,'발목으로 내려가는 봉 자리')
b+="  // rough: 이 두 액추에이터에서 발목까지 잇는 봉은 그리지 않았습니다\n"
part('shin','정강이',b+fx('knee_axis',[H,0,460])+fzm('pitch_motor',[H+.5,9,331.3])+fzm('roll_motor',[H+.3,4,269.6])+fx('ankle',[H,0,90]),AL,G,450,AK,AKA)
b=plate(LR,[492,465,435,405,375,345,310,270,230,190,150,112,78],1.7,-1.2,[270],.05)
b+=keep('edge','x','[-110, 383.2], line([0, 454.6]), line([13, 436]), spline([[16, 400], [15, 310], [21, 215], [33, 140], [52, 100]]), line([52, 97]), spline([[33, 98], [16, 85.5], [0, 79.5], [-16, 85.5], [-33, 98], [-70, 104]]), line([-110, 104])','앞과 옆만 덮고 종아리 뒤는 천으로 남깁니다')
part('shin_plate','정강이 갑옷판',b+bore('drum_room','x','[0, 460]',DR+.8,0,H-22,'둥근 무릎 통을 비켜 갑니다')+bore('knob_room','x','[0, 460]',34,H+18,H+33.4,'허벅지 끝이 도는 자리')+fx('knee_axis',[H,0,460]),PA,W,110,SC,SHA)
# ---------- ankle, foot
b=ball('knit',H,90,26.6,'천으로 감싼 발목 공')+pcut('slot','y',[(H-21,58),(H+21,58),(H+11.4,87),(H-11.4,87)],-9.8,9.8,'발에서 올라온 기둥이 좌우로 움직이는 틈')+bore('eye_room','y',f'[{H}, 90]',10.4,-9.8,9.8)+pcut('slot_low','y',[(H-22,56),(H+22,56),(H+14.4,81),(H-14.4,81)],-15,15)
b+=bore('pin_way','y',f'[{H}, 90]',7,-22.4,22.4,'바늘 베어링 두 개의 자리')+fy('front_bearing',[H,-16.2,90])+fy('back_bearing',[H,16.2,90])
part('ankle_ball','발목 공',b+fx('ankle',[H,0,90])+fy('ankle_roll',[H,0,90]),'"1018 steel"',G,130,MC,['made by cast, material "304 stainless"'])
FR=[[r[0],round(r[1]-100+H,2),r[2],round(r[3]*.93,2),round(r[2]+20,2),round(r[5]*(.92 if r[0]>-45 else 1),2),r[6]] for r in FOOT.rows([66,62,54,42,26,8,-12,-32,-54,-78,-102,-124,-143,-156,-164,-167])]
shoe=lambda cm: shell('upper',FR,axis='y',n=37,cm=cm)
b=shoe('신발 덮개, 뒤꿈치에서 발끝으로')+scut('below','x','[90, 12.5], line([-120, 12.5]), spline([[-140, 14], [-156, 17.5], [-180, 26]], smooth: start), line([-180, -40]), line([90, -40])',20,170,'밑창과 만나는 선')
b+=ball('ankle_room',H,90,28.5,'발목 공 자리','cut')+scut('collar','x','[-60, 110], line([-60, 80]), spline([[-38, 77], [-18, 71], [0, 68], [18, 71], [38, 77], [60, 82]]), line([60, 110])',20,170,'앞뒤가 높은 신발 목')
part('foot','신발',b+pcut('frame_room','z',[(H-24.5,-105.5),(H+24.5,-105.5),(H+24.5,28.5),(H-24.5,28.5)],12,20.4,'금속 받침 자리')+pcut('post_room','z',[(H-9.6,-15.6),(H+9.6,-15.6),(H+9.6,15.6),(H-9.6,15.6)],18,80,'발목 기둥 자리')+f'  color ankle_room "{G}"\n'+fy('ankle_roll',[H,0,90]),PA,W,280,SC,SHA)
b=f'''  // 발바닥 힘을 발목 축으로 보내는 금속 받침
  sketch plate_plan on xy(14) {{ plate = rect(48, 133, center: [{H}, -38.5], corner: 12) - rect(20, 44, center: [{H}, -68], corner: 8) }}
  plate = extrude(plate_plan, 6)
  sketch post_plan on xy(19) {{ post = rect(16, 28, center: [{H}, 0], corner: 3) }}
  post = extrude(post_plan, 57)
  sketch neck_plan on xy(74) {{ neck = rect(16, 19, center: [{H}, 0], corner: 2) }}
  neck = extrude(neck_plan, 15)
'''+cyl('eye','y',f'[{H}, 90]',9.4,-9.5,9.5)+bore('pin_hole','y',f'[{H}, 90]',5,-12,12)
part('foot_frame','발 받침',b+fy('ankle_roll',[H,0,90]),AL,G,160,MC,MCA)
b=shoe('신발과 같은 몸을 잘라 옆면이 이어집니다')+scut('above','x','[90, 12.2], line([-120, 12.2]), spline([[-140, 13.7], [-156, 17.2], [-180, 25.7]], smooth: start), line([-180, 140]), line([90, 140])',20,170,'신발 덮개와 만나는 선')
b+=scut('ground','x','[90, 6], spline([[70, 3.5], [52, 0]]), line([-122, 0]), spline([[-145, 3.2], [-180, 15]], smooth: start), line([-180, -60]), line([90, -60])',20,170,'발끝과 뒤꿈치가 살짝 들린 바닥')
part('sole','밑창',b+fy('ankle_roll',[H,0,90]),TPU,G,100,'made by injection_mold',['made by print, material "TPU" (density: 1200 kg/m3)'])
# ---------- waist
RING=cyl('mount','y',f'[0, {WZ}]',57.5,-24.5,-19,'허리 좌우 액추에이터 앞쪽을 잡는 고리')+cyl('mount_front','y',f'[0, {WZ}]',54,-28,-24)+cyl('bearing_wall','y',f'[0, {WZ}]',47.6,-39,-27,'허리 좌우 베어링을 감싸는 벽')+bore('ring_seat','y',f'[0, {WZ}]',43,-41,-31)+bore('ring_shoulder','y',f'[0, {WZ}]',42.3,-32,-19)+pcut('window_l','y',[(39.6,WZ-27),(62,WZ-33),(62,WZ+33),(39.6,WZ+27)],-41,-18,'십자축 팔이 좌우로 움직이는 창')+pcut('window_r','y',[(-39.6,WZ-27),(-62,WZ-33),(-62,WZ+33),(-39.6,WZ+27)],-41,-18)+pcut('cable_window','y',[(30,WZ-7.8),(50,WZ-7.8),(50,WZ+7.8),(30,WZ+7.8)],-27,-11)
b=ball('liner',0,WZ,62,'허리를 굽힐 때 가슴 안쪽이 도는 공')+"  flat = cut(below: xy(949.2))\n"
b+=bore('room','y',f'[0, {WZ}]',56.5,-48,11.5,'십자축이 움직이는 공간')+RING+bore('motor_pocket','y',f'[0, {WZ}]',42.2,11,33.8,'허리 좌우 액추에이터 자리')
b+="  // 바닥판\n  sketch floor_plan on xy(948.1) { floor = rect(70, 40, corner: 6) }\n  floor = extrude(floor_plan, 0.8)\n  front = cut(above: xz(47))\n"
b+=cyl('skirt','z','[0, 0]',46.5,922.4,948.9,'허리 회전 베어링 바깥 고리를 감싸는 치마')+bore('bearing_seat','z','[0, 0]',43,920,932)+bore('motor_top','z','[0, 0]',36.5,931,948.1)
b+=pcut('slot_l','y',[(20,WZ-8),(80,WZ-48),(80,WZ+48),(20,WZ+8)],-10.5,10.5,'허리 축이 좌우로 움직이는 틈')+pcut('slot_r','y',[(-20,WZ-8),(-80,WZ-48),(-80,WZ+48),(-20,WZ+8)],-10.5,10.5)
part('abdomen','허리 받침',b+fz('yaw_bearing',[0,0,928])+fy('roll_bearing',[0,-35,WZ])+fz('waist',[0,0,930])+fy('roll',[0,0,WZ])+frame('motor',[0,1.4,WZ],[0,-1,0],[0,0,1]),AL,G,350,MC,MCA)
b=shell('band',TR([1063,1040,1015,990,965,945,928]),n=41,cm='배를 감싸는 천')+ball('liner_room',0,WZ,68.8,'안쪽 공 자리','cut')+bore('motor_room','z','[0, 0]',47.2,926,952,'허리 회전 액추에이터 자리')
b+=pcut('ear_l','y',[(60,WZ-15),(72.5,WZ-15),(72.5,1070),(60,1070)],-16,16,'가슴에서 내려온 귀 자리')+pcut('ear_r','y',[(-60,WZ-15),(-72.5,WZ-15),(-72.5,1070),(-60,1070)],-16,16)
part('waist_knit','배 천',b+fz('waist',[0,0,930]),TPU,G,120,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
b=cyl('hub','y',f'[0, {WZ}]',34.9,-39.5,-30.8,'액추에이터 출력에 붙고 베어링 안쪽 고리를 끼우는 원판')+f'''  // 양옆 팔
  sketch bar_plan on xz(39.4) {{ bar = rect(98, 16, center: [0, {WZ}], corner: 4) }}
  bar = extrude(bar_plan, 6)
  sketch arm_plan on xz(-8.5) {{ left = rect(8, 16, center: [48.2, {WZ}])
    right = rect(8, 16, center: [-48.2, {WZ}]) }}
  arms = extrude(arm_plan, 48)
'''+cyl('pin_l','x',f'[0, {WZ}]',8.5,48,71.5)+cyl('pin_r','x',f'[0, {WZ}]',8.5,-71.5,-48)
part('waist_cross','허리 십자축',b+fy('roll',[0,0,WZ])+frame('pitch',[0,0,WZ],[1,0,0],[0,-1,0]),ST,G,350,'made by machine then heat_treat',['made by cast, material "304 stainless"'])
# ---------- torso
CZ=[1378,1370,1361,1352,1343,1334,1320,1302,1282,1262,1244,1226,1204,1172,1135,1095,1063]
b=shell('core',TR(CZ),d=0,n=49,cm='가슴과 갈비뼈 쪽 천 겉면')
b+=f"  side_l = cut(above: yz({SD}))\n  side_r = cut(below: yz(-{SD}))\n"+ball('dome_l',SX,1290,57.8,'팔이 들어가는 자리','cut')+ball('dome_r',-SX,1290,57.8,None,'cut')+ball('ball_room',0,WZ,63,'허리 공이 들어가는 자리','cut')
for s_,k in(('left',1),('right',-1)): b+=bore(f'{s_}_bore','x','[0, 1290]',42.2,*((SX-130.2,SX-66) if k>0 else (66-SX,130.2-SX)),'어깨 앞뒤 액추에이터 자리')+cab('x',(0,1290),40.5,*((SX-85,SX-66) if k>0 else (66-SX,85-SX)))+(pcut('cable_low','x',[(-7.6,1290),(7.6,1290),(7.6,1244),(-7.6,1244)],66-SX,85-SX) if k<0 else '')+bore(f'{s_}_ring','x','[0, 1290]',33,*((SX-67,SX-56) if k>0 else (56-SX,67-SX)),'어깨 앞뒤 베어링 자리')+bore(f'{s_}_neck_way','x','[0, 1290]',27.5,*((SX-58,SX-20) if k>0 else (20-SX,58-SX)))+frame(f'{s_}_ring_seat',[(SX-61)*k,0,1290],[1,0,0],[0,-1,0])
b+=scut('neck_slope','x','[-140, 1420], line([-140, 1346]), spline([[-62, 1357], [-30, 1363], [0, 1370], [40, 1377], [140, 1381]]), line([140, 1420])',-160,160,'앞이 낮은 목둘레')+bore('collar','z','[0, 0]',45,1352,1390,'목이 올라오는 자리')+bore('neck_pocket','z','[0, 0]',24.8,1314.8,1369.2,'목 회전 액추에이터 자리')+cab('z',(0,0),23,1354,1369)
b+=bore('pitch_pocket','x',f'[0, {FZ}]',62.2,-25.3,25.3,'허리 굽힘 액추에이터 자리')+cab('x',(0,FZ),58.5,5,25)+bore('belt_way','z','[0, 0]',12,1040,1075,'벨트가 내려가는 길')+"  // rough: 이 액추에이터에서 허리 축까지 잇는 벨트는 그리지 않았습니다\n"
b+=f"  // 허리 축을 잡는 귀\n  sketch ear_plan on yz(63.6) {{ ear = slot(from: [0, {WZ}], to: [0, 1080], width: 25) }}\n  ear_l = extrude(ear_plan, 7.6)\n  sketch ear_r_plan on yz(-71.2) {{ ear = slot(from: [0, {WZ}], to: [0, 1080], width: 25) }}\n  ear_r = extrude(ear_r_plan, 7.6)\n"+bore('pin_hole','x',f'[0, {WZ}]',8.7,-73,73,'허리 축 구멍')
b+=frame('pitch',[0,0,WZ],[1,0,0],[0,-1,0])+fz('neck',[0,0,1380])+fzm('neck_motor',[0,0,1342])+frame('pitch_motor',[0,0,FZ],[1,0,0],[0,-1,0])
for s_,k in(('left',1),('right',-1)): b+=frame(f'{s_}_shoulder',[SX*k,0,1290],[1,0,0],[0,-1,0])+frame(f'{s_}_motor',[(SX-98)*k,0,1290],[k,0,0],[0,-1,0])
part('torso','가슴',b,AL,G,7800,'made by machine then weld then "knit cover"',AKA,extra='  // why: 뼈대와 천 1.3 kg에 배터리 4.5 kg, 컴퓨터와 전원부 2.0 kg을 더한 값입니다\n')
PZ=[1374,1366,1357,1349,1341,1332,1318,1300,1280,1261,1244,1226,1204,1172,1135,1100,1070]
def chest(t,ti): return shell('plate',TR(PZ),d=t,n=49,cm='얇은 흰 판의 겉면')+hollow('plate_in',TR([1377.5]+PZ[1:-1]+[1066]),ti,n=49)+f"  side = cut(above: yz({SD-.1}))\n  other = cut(below: yz(-{SD-.1}))\n"
NV="  sketch neck_plan on xz(200) { v = polygon([[-70, 1392], [-46, 1364], [0, 1350], [46, 1364], [70, 1392]]) }\n  neck_line = cut(neck_plan, depth: 200)\n"
b=chest(1.9,.2)+keep('front_view','y','[-80, 1086], spline([[-62, 1097], [-32, 1112], [0, 1117], [32, 1112], [62, 1097], [80, 1086]]), spline([[90, 1108], [106, 1152], [117, 1197], [130.5, 1230]]), spline([[88, 1266], [57, 1310], [35, 1361]]), line([35, 1395]), line([-35, 1395]), line([-35, 1361]), spline([[-57, 1310], [-88, 1266], [-130.5, 1230]]), spline([[-117, 1197], [-106, 1152], [-90, 1108], [-80, 1086]])','V자 가슴판, 아래는 활처럼 들립니다')
b+=NV+bore('neck_hole','z','[0, 0]',47.5,1340,1400)
part('chest_front','가슴판',b+"  half = cut(below: xz(0))\n"+frame('pitch',[0,0,WZ],[1,0,0],[0,-1,0]),PA,W,110,SC,SHA)
part('chest_back','등판',b+"  half = cut(above: xz(0))\n"+frame('pitch',[0,0,WZ],[1,0,0],[0,-1,0]),PA,W,100,SC,SHA)
b=chest(3.2,.2)+keep('front_view','y','[35.6, 1395], line([35.6, 1361.4]), spline([[57.6, 1310.6], [88.5, 1266.8], [130.8, 1230.8]]), line([134, 1236]), spline([[142, 1246], [152, 1256.5]]), line([152, 1395])','쇄골에서 옆구리로 흐르는 선 위쪽')
part('chest_wing','어깨판',b+NV+bore('neck_hole','z','[0, 0]',47.5,1340,1400)+ball('dome',SX,1290,57.8,'팔이 들어가는 자리','cut')+fx('pitch',[0,0,WZ]),PA,W,80,SC,SHA)
# ---------- neck
b=shell('knit',NECK.rows([1353,1367,1380,1395,1412,1430,1448]),cm='앞으로 살짝 기운 목')
part('neck','목',b+bore('motor_room','z','[0, 0]',25,1350,1369.4,'목 회전 액추에이터 자리')+cab('z',(0,0),23,1352,1366)+fz('neck',[0,0,1380]),TPU,G,80,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
b=shell('line',NECK.rows([1383,1382.2,1381.4]),d=.5,cm='가는 구리선')+hollow('line_in',NECK.rows([1385,1382.2,1379.5]),-1)
part('neck_line','목 구리선',b+fz('neck',[0,0,1380]),'"C110 copper" (density: 8900 kg/m3)',C,3,'made by form',['made by print(process: "SLM"), material "C18150 copper" (density: 8890 kg/m3)'])
# ---------- shoulder, arm (drawn at X 200, the joint puts them at X 180)
b=ball('knit',200,1290,53.8,'공 모양 어깨 관절')+cyl('ring_neck','x','[0, 1290]',25,134.2,143.4,'베어링 안쪽 고리에 끼우는 목')+cyl('neck','x','[0, 1290]',18,143,160,'어깨 앞뒤 액추에이터 출력에 붙는 목')
b+=bore('motor_pocket','y','[200, 1290]',42.2,-32.2,32.2,'어깨 좌우 액추에이터 자리')+cab('y',(200,1290),40.5,-28,-14)+bore('pin_hole','y','[200, 1290]',15.6,-60,60,'바깥 외피를 잡는 축 구멍')+bore('far_seat','y','[200, 1290]',21,32,43,'어깨 벌림 축 반대편 베어링 자리')+fy('far_bearing',[200,39.5,1290])
part('shoulder_ball','어깨 공',b+fx('shoulder',[200,0,1290])+fy('roll',[200,0,1290])+frame('motor',[200,0,1290],[0,-1,0],[0,0,1])+frame('motor_r',[200,0,1290],[0,-1,0],[0,0,-1]),AL,W,220,MC,MCA)
NOTCH='''  // 가슴 옆이 도는 자리
  sketch notch_plan on xz { room = path([120, 1290], line([120, 1380]), line([148, 1373]), line([160, 1363]), line([174, 1353.5]), line([174, 1290])) - circle(r: 56.6, center: [200, 1290]) }
  notch = cut(notch_plan, axis: x, at: 1290)
'''
# ---- elbow drive: M motor across the upper arm, crank with two pins, two straight rods, 1:1
from scipy.interpolate import PchipInterpolator as _P
EMX=191.5; EMY,EMZ=ED.c      # motor centre
def _tab(rows):
    r=sorted(rows); z=[q[0] for q in r]; f=[_P(z,[q[k] for q in r]) for k in range(1,6)]; return lambda zz:[round(zz,2),round(float(f[0](zz)),2),0]+[round(float(g(zz)),2) for g in f[1:]]
_a=lambda z:tuple([z]+[AR([z,z-1])[0][k] for k in(1,3,4,5,6)])
_up=_tab([_a(1262),_a(1256),_a(1250),(1240,201.9,50.6,51.9,52.4,.035),(1228,201.4,49.4,50.3,50.7,.03),(1216,200.7,48.4,48.9,49.1,.02),(1205,200.2,47.9,48.1,48.2,.01),(1194,200,47.6,47.7,47.8,0)])
_lo=_tab([(1236,200,45.6,45.6,45.6,0),(1205,200,45.6,45.6,45.6,0),(1190,200,45.4,45.6,45.8,.04),(1175,200,44.9,45.6,46,.12),(1160,199.8,44.2,45.6,46.3,.24),(1145,199.2,42.8,45.5,46.6,.36),(1130,198.4,41.6,45.3,46.8,.43),(1121,198.2,41.1,45.1,46.8,.44),(1100,198.8,40.5,42.6,44.4,.39),(1084,199.6,39.4,38.8,40.8,.37),(1066,200.2,38,35.2,36.9,.37),(1050,200.4,36.6,33.2,34.6,.36),(1034,200.2,33.6,31.8,32.8,.17),(1010,200,30.6,30.4,31.6,.10)])
def ARU(zs): return [_up(z) if z<1254 else AR([z,z-1])[0] for z in zs]
def ARL(zs): return [_lo(min(z,1236)) if z>1010 else AR([z,z-1])[0] for z in zs]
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
DE=31.0; KF=26.0
_ar=lambda r,a,b_,n:[(round(-r*math.sin(math.radians(t)),2),round(1020-r*math.cos(math.radians(t)),2)) for t in np.linspace(a,b_,n)]   # t from down toward the front
FH=[(0,-2.8),(-19.6,-32),(-26.6,-32.6),(-38,-51),(-110,-160)]          # upper edge of the forearm in front
FF=[(-26.6,-32.6),(-37.6,-51),(-41.6,-72),(-40.6,-85),(-38,-100),(-36,-120)]    # its front surface with plate
_cr=[tuple(round(v,2) for v in rotf((y-1.2,z+(1.0 if i_==0 else 0)),121)) for i_,(y,z) in enumerate(FF)]
CREASE=_ar(KF+.6,30,166,18)+_cr+[(-110,1125),(-110,850),(-36,950)]
WEB=[(0,1020)]+_ar(46,-78,190,38)
SLEEVE_EDGE='[110, 1236], line([160, 1236]), line([174, 1232]), spline([[200, 1221], [226, 1208], [250, 1199]]), line([262, 1195]), line([262, 1140]), line([110, 1140]), line([110, 1236])'
b=cyl('core','z','[200, 0]',44.9,1180,1236.4,'회전 액추에이터를 감싸는 둥근 통, 흰 소매가 이 둘레를 돕니다')+cyl('sleeve','z','[200, 0]',35,1168.8,1182,'팔 회전 베어링 안쪽 고리가 앉는 목')+cyl('shoulder_step','z','[200, 0]',39,1178.95,1182)+"  // 도는 바깥 고리를 비켜 갑니다\n  sketch relief_plan on xy(1180.7) { outline = circle(r: 50, center: [200, 0]) - circle(r: 39.2, center: [200, 0]) }\n  relief = cut(relief_plan, depth: 2)\n"
b+=ball('socket',200,1290,54.4,'어깨 공 자리','cut')+NOTCH+bore('yaw_pocket','z','[200, 0]',33.4,1172.4,1231,'팔 회전 액추에이터 자리')+cab('z',(200,0),32,1178.9,1228)+bore('output_way','z','[200, 0]',25,1168,1173,'도는 출력면이 지나는 구멍')
part('arm_top','위팔 윗부분',b+fy('roll',[200,0,1290])+fz('yaw',[200,0,1160])+frame('motor',[200,0,1201.5],[0,0,-1],[1,0,0])+frame('motor_r',[200,0,1201.5],[0,0,-1],[-1,0,0]),AL,G,130,AK,AKA)
KV='[130, 1360], line([130, 1240]), line([174, 1231]), spline([[179, 1195], [184, 1150], [193, 1106]]), spline([[206, 1086], [220, 1067], [233, 1048], [243, 1030]]), line([270, 1030]), line([270, 1360])'
b=shell('plate',ARU([1345.4,1343,1338,1330,1319,1305,1290,1270,1254,1240,1230,1222,1213,1205,1196]),d=1.4,cm='어깨를 덮는 둥근 판, 바깥쪽이 뾰족하게 내려옵니다')+ball('socket',200,1290,54.4,'어깨 공 자리','cut')
b+=bore('sleeve_room','z','[200, 0]',47.6,1150,1234.6,'위팔의 흰 소매가 안에서 도는 자리')+bore('top_seat','z','[200, 0]',44.9,1230,1236.5,'위팔 윗통이 붙는 자리')
b+=pcut('stripe','y',fan(200,1290,-30,130),-18.5,18.5,'어깨 축이 지나가는 줄')+bore('stripe_end','x','[0, 1331]',18.5,205,262,'둥근 줄 끝')+NOTCH
b+=keep('front_view','y',KV,'안쪽은 천으로 남깁니다')+scut('sleeve_edge','y',SLEEVE_EDGE,-80,80,'바깥쪽이 더 내려오는 소매 끝')
b+=cyl('pin_f','y','[200, 1290]',14.4,-55,-32.6,'앞쪽 축')+cyl('pin_b','y','[200, 1290]',15,32.6,55,'뒤쪽 축, 베어링에 끼웁니다')
part('arm_plate','어깨 갑옷판',b+fy('roll',[200,0,1290]),AL,W,200,MC,MCA,extra='  // why: 어깨 벌림 축을 앞뒤로 잡는 판이라 플라스틱 대신 알루미늄을 씁니다. 안쪽 살을 덜어 낸 무게입니다\n')
KV2='[130, 1360], line([130, 1238]), line([173, 1238]), spline([[176, 1195], [185, 1150], [199, 1113]]), spline([[214, 1084], [229, 1054], [239, 1029]]), line([270, 1024]), line([270, 1360])'
b=shell('plate',ARL([1233.6,1220,1205,1192,1184,1175,1167,1160,1152,1145,1138,1130,1121,1110,1100,1084,1074,1062,1050,1038,1026]),d=1.4,cm='어깨 끝에서 팔꿈치까지 한 장으로 이어지는 흰 소매')+hollow('plate_low',ARL([1190,1175,1167,1160,1152,1145,1138,1130,1121,1110,1100,1084,1074,1062,1050,1038,1022]),-1)+bore('turn_room','z','[200, 0]',45.4,1178.9,1240,'위팔 윗통 둘레를 도는 자리')+bore('collar_room','z','[200, 0]',44.6,1161.4,1180)
b+=keep('front_view','y',KV2,'안쪽은 천으로 남깁니다')+pcut('front_crease','x',[(y-.6,z) for y,z in CREASE],120,280,'팔을 끝까지 굽힐 때 아래팔이 들어오는 자리')
part('elbow_plate','위팔 갑옷판',b+scut('back_edge','x','[70, 1112], line([42, 1099]), spline([[26, 1086], [17, 1070], [12, 1056], [9.5, 1040]]), line([9.5, 1015]), line([70, 1015])',120,280,'뒤쪽 끝을 뾰족하게 모읍니다')+bore('drum_room','x','[0, 1020]',DE+1.6,209.8,280,'둥근 팔꿈치 통을 비켜 갑니다')+fz('yaw',[200,0,1160]),PA,W,75,SC,SHA)
EA,EB=math.radians(33),math.radians(57.5); tA,tB=math.tan(EA),math.tan(EB)
low=lambda z,far:[(0,z),(-110,z-110*tB),(-110,far),(110,far),(110,z-110*tA)]
_kr=lambda t:KF+(28-KF)*min(1,max(0,(15-t)/30))      # round end, smaller in front so that the cloth covers it
hem2=lambda z,far:[(-110,z-110*tB)]+[(round(-_kr(t)*math.sin(math.radians(t)),1),round(1020-_kr(t)*math.cos(math.radians(t)),1)) for t in range(31,-57,-4)]+[(110,z-110*tA),(110,far),(-110,far)]
xe=lambda z:ED.bot+(ED.top-ED.bot)*(z-1020)/101       # centre plane of the rods at height z
b=shell('core',ARL([1168,1160,1152,1145,1138,1121,1110,1100,1084,1074,1062,1050,1038,1026,1005,980,955,925]),d=-1.4,cm='위팔 아랫부분 천 겉면')+cyl('collar','z','[200, 0]',44.5,1162,1178.8,'팔 회전 베어링 바깥 고리를 감싸는 목')
b+=cyl('motor_cover','x',f'[{EMY}, {EMZ}]',42.2,157.9,175,'액추에이터 뒤쪽을 덮는 둥근 면')+"  motor_cover_edge = fillet(edges(motor_cover.start, motor_cover.sides), 2.5)\n"
b+=bore('ring_seat','z','[200, 0]',43,1170.8,1182,'베어링 자리')+bore('ring_step','z','[200, 0]',38.9,1168.3,1174)+cyl('output_boss','z','[200, 0]',24,1165,1172.4,'회전 액추에이터 출력에 붙는 턱')
b+=pcut('hem','x',hem2(1018.4,800),120,280,'둥근 팔꿈치 끝')+bore('lug_room','x','[0, 1020]',24.8,176.9,184.3,'아래팔 안쪽 판이 도는 자리')
b+=pcut('web_way','x',WEB,176.9,184.3,'팔을 굽힐 때 안쪽 판이 지나는 길')+pcut('web_way_out','x',WEB,210.1,280)+bore('drum_room','x','[0, 1020]',DE+1.2,210.1,280,'아래팔 바깥쪽 팔꿈치 통이 도는 자리')+pcut('front_crease','x',CREASE,120,280,'팔을 끝까지 굽힐 때 아래팔 윗단이 들어오는 자리')
b+=pcut('cheek_in','y',[(120,955),(171.6,955),(171.6,1026),(120,1026)],-60,60,'아래팔 안쪽을 비켜 가는 옆면')
b+=bore('elbow_pocket','x',f'[{EMY}, {EMZ}]',40.9,EMX-32.2,EMX+23,'팔꿈치 액추에이터 자리')+bore('elbow_rim','x',f'[{EMY}, {EMZ}]',42.4,EMX+22.6,EMX+32.2)+bore('crank_room','x',f'[{EMY}, {EMZ}]',32.4,EMX+32,238.3,'크랭크와 연결봉 머리가 도는 자리')
_q=lambda u,v:(EMY+(u+v)*.7071,EMZ+(u-v)*.7071)
b+=pcut('cable_way','x',[_q(20,-7.6),_q(44.6,-7.6),_q(44.6,7.6),_q(20,7.6)],EMX-32.2,EMX+24,'전선 턱이 지나가는 홈')
RODE=lambda z0,z1:[(xe(z0)-5.6,z0),(xe(z0)+5.6,z0),(xe(z1)+5.6,z1),(xe(z1)-5.6,z1)]
b+=pcut('rod_way','y',RODE(1124,1030),-22.6,23.4,'곧은 연결봉 두 개가 오르내리는 길')+bore('axle_hole','x','[0, 1020]',5.2,184,211,'팔꿈치 축 구멍')+bore('needle_a','x','[0, 1020]',7,184,196.7,'바늘 베어링 자리')+bore('needle_b','x','[0, 1020]',7,197.7,210.6)
part('upper_arm','위팔 아랫부분',b+fz('yaw',[200,0,1160])+fz('yaw_bearing',[200,0,1174.9])+frame('elbow_motor',[EMX,EMY,EMZ],[1,0,0],[0,-.7071,.7071])+frame('elbow_motor_r',[EMX,EMY,EMZ],[1,0,0],[0,.7071,-.7071])+fx('crank',[EMX+32,EMY,EMZ])+fx('elbow_axis',[200,0,1020])+fx('bearing_in',[190.5,0,1020])+fx('bearing_out',[203.9,0,1020]),AL,G,260,AK,AKA)
# soft front of the elbow: fills the whole fold between upper arm and forearm
def ARC(zs):
    o=[]
    for z in zs:
        r=list(ARL([z])[0]) if z>1012 else list(AF([z])[0]); 
        if 985<z<1097: k_=math.sin(math.pi*(z-985)/112)**.5; o_=r[1]+r[3]; i_=r[1]-r[3]; o_+=k_*max(0,233.9-o_); r[1],r[3]=round((o_+i_)/2,2),round((o_-i_)/2,2); r[6]=round(max(r[6],.2+k_*.24),3); r[4]=round(max(r[4],r[4]+k_*(33-r[4])),2)
        if z<1020: r[2]=round(-(1020-z)*math.tan(math.radians(13)),2)
        o.append(r)
    return o
_low=[rotf(q,15,1.0) for q in((-22,-32.4),(-26.6,-32.6),(-38,-51),(-60,-85))]
CLOTH=[(round(y,2),round(z,2)) for y,z in _ar(KF+.9,26,164,20)+[(y-.35,z-.35) for y,z in _cr]+[(-110,1124),(-110,980)]+_low[::-1]]
WR=[rotf(q,13) for q in((0,0),(-24.4,-8.5),(-27.2,-33),(-31,-40),(-31,-64),(8,-64))]
b=shell('cloth',ARC([1124,1112,1100,1088,1076,1064,1050,1036,1022,1010,996,984,972]),d=-1.5,cm='팔꿈치 안쪽 천')+cyl('drum_cover','x','[0, 1020]',DE+1.9,210.1,231.5,'바깥쪽 팔꿈치 통 앞을 덮는 천')+keep('crook','x',', '.join([f'[{CLOTH[0][0]}, {CLOTH[0][1]}]']+[f'line([{y}, {z}])' for y,z in CLOTH[1:]]),'위팔과 아래팔 사이의 접히는 자리를 채웁니다')
b+=pcut('inner_end','x',[(-60,960),(10,960),(10,1008),(-60,1008)],120,176.8)+bore('lug_room','x','[0, 1020]',24.9,176.7,184.5)+pcut('web_way','x',WR,176.7,184.5)+pcut('web_way_out','x',WR,209.9,218.4)+bore('drum_room','x','[0, 1020]',DE+.5,209.9,280)+pcut('low_out','x',[(-45,975),(4,975),(4,999),(-45,999)],120,280)+pcut('rod_way','y',RODE(1124,1030),-21.6,22.4)
part('elbow_knit','팔꿈치 안쪽 천',b+fz('yaw',[200,0,1160]),TPU,G,14,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
# crank, lever and rods
LEV=[(-22.5,1010),(22.5,1010),(27,993),(27,987),(-25.4,987),(-25.4,993)]
s,a_,b2_,pA,pB,ctr,ml=twin('elbow_crank','elbow_lever','팔꿈치',ED,223.6,210.6,1,4.4,7.5,20,4,(67.5,112.5,247.5,292.5),4,26,23.8,LEV,75,250,8)
FZ0,FZ1=986.4,991.0
EB_=[(224,16),(224,-16),(176,16),(176,-16),(189.5,27.2),(203.5,27.8)]
s+=f"  sketch inner_plan on yz(177.5) {{ outline = circle(r: 23.8, center: [0, 1020]) + polygon({[[u,v] for u,v in LEV]}, corner: 3) }}\n  inner = extrude(inner_plan, 6.3)\n  // 두 판을 잇고 아래팔 위에 얹히는 바닥판\n  sketch base_plan on xy({FZ0}) {{ outline = polygon([[172, -19], [177.5, -25.4], [222.5, -25.4], [228.2, -19], [228.2, 19], [219, 28.5], [212, 31], [184, 31], [177, 28.5], [172, 19]], corner: 3) }}\n  base = extrude(base_plan, {FZ1-FZ0:g})\n"
s+=pcut('base_low','x',[(-24,989.6),(24,989.6),(24,992),(-24,992)],218.1,240,'연결봉 머리가 지나는 자리')+bore('cheek_room','x','[0, 1020]',28.6,165,177.5)
s+="  // 바닥판과 옆 판이 만나는 안쪽을 둥글립니다\n  root_c = fillet(edges(base.end, disc.start), 2)\n  root_d = fillet(edges(base.end, inner.end), 2)\n"
for i_,(u,v) in enumerate(EB_): s+=bore(f'bolt_{i_+1}','z',f'[{u}, {v}]',2.1,980,1000,'아래팔에 조이는 M4 볼트 여섯 개' if i_==0 else None)
part('elbow_lever','팔꿈치 강철 갈래',s+bore('axle_hole','x','[0, 1020]',5,170,b2_+1,'팔꿈치 축 구멍')+fx('elbow_axis',[200,0,1020])+fx('pin_low',[ctr,round(pA[0],3),round(pA[1],3)])+fx('pin_low_b',[ctr,round(pB[0],3),round(pB[1],3)]),ST,'#383B3F',ml,'made by machine then heat_treat',['made by forge then machine then heat_treat'])
rod('elbow_rod','팔꿈치 연결봉',ED,55)
part('elbow_axle','팔꿈치 축',cyl('axle','x','[0, 1020]',5,177.7,218)+fx('elbow_axis',[200,0,1020]),ST,'#8C9196',23,'made by turn then heat_treat',['made by machine then heat_treat'])
_fo=[(y*1.012,z+(.4 if z>990 else -.6)) for y,z in LEV]
b=cyl('drum','x','[0, 1020]',DE,210.4,232.1,'바깥쪽 팔꿈치를 덮고 연결봉 머리를 감싸는 둥근 통')+"  soft = chamfer(edges(drum.end, drum.sides), 1)\n"+bore('rod_room','x','[0, 1020]',29.9,218.2,230.8,'연결봉 머리가 도는 자리')+bore('fork_disc','x','[0, 1020]',24.2,209,218.3,'강철 갈래의 바깥 판 자리')+bore('foot_room','x','[0, 1020]',26.6,216.9,218.3)+pcut('fork_out','x',_fo,209,218.3)+pcut('base_room','x',[(-40,980),(40,980),(40,991.4),(-40,991.4)],209,228.6)+pcut('rod_open','x',ropen(ED,0,0,-120,31,R=60),218.2,230.8,'연결봉이 드나드는 열린 쪽')
part('elbow_cap','팔꿈치 바깥 뚜껑',b+fx('elbow_axis',[200,0,1020]),PA,G,10,SC,SHA)
b=shell('core',AF([1062,1042,1020,998,975,950,922,894,866,838,815,800]),d=-1.6,cm='아래팔 천 겉면')
b+=pcut('hem','x',[(0,1017.2),(-7,988),(-26.6,987.4),(-38,969),(-110,860),(-110,1110),(110,1110),(110,1017.2-110*tA)],120,280,'팔꿈치 천과 만나는 윗단')
b+=bore('drum_room','x','[0, 1020]',DE+.4,210.2,280)+bore('knit_room','x','[0, 1020]',28.8,120,210.4,'위팔 끝이 도는 자리')+bore('fork_disc','x','[0, 1020]',24.2,209,219,'강철 갈래의 바깥 판 자리')+pcut('fork_out','x',[(y*1.012,z+(.4 if z>990 else -.6)) for y,z in LEV],210.4,218.3)+pcut('fork_in','x',[(y*1.012,z+(.4 if z>990 else -.6)) for y,z in LEV],177.3,184)
b+=pcut('fork_seat','z',[(171.7,-19.2),(177.3,-25.7),(222.7,-25.7),(228.5,-19.2),(228.5,19.2),(219.2,28.8),(212.1,31.3),(183.9,31.3),(176.8,28.8),(171.7,19.2)],FZ0,1003,'강철 갈래의 바닥판이 얹히는 자리')
b+=bore('rod_room','x','[0, 1020]',29.9,218,280,'연결봉 머리가 도는 자리')+pcut('rod_open','x',ropen(ED,0,0,-120,31,R=60),218,280,'연결봉이 드나드는 열린 쪽')
for i_,(u,v) in enumerate(EB_): b+=bore(f'tap_{i_+1}','z',f'[{u}, {v}]',1.7,972,988,'강철 갈래를 잡는 나사 자리' if i_==0 else None)
b+=bore('motor_pocket','z','[200, 0]',24.8,822.4,986.2,'손목 액추에이터 세 개의 자리')+cab('z',(200,0),22.8,830,984)+bore('stem_way','z','[200, 0]',14,798,826)+bore('bearing_seat','z','[200, 0]',18.5,805.9,824,'손목 회전을 받치는 볼 베어링 자리')+bore('cable_ring_a','z','[200, 0]',26.5,918.6,925.6)+bore('cable_ring_b','z','[200, 0]',26.5,864.4,871.4)
part('forearm','아래팔',b+fx('elbow_axis',[200,0,1020])+fz('wrist_yaw',[200,0,880])+fz('wrist_bearing',[200,0,809.5])+fzm('motor',[200,0,958.8]),AL,G,170,AK,AKA)
b=plate(AF,[1060,1040,1018,995,970,942,912,880,850,822,801],1.5,-1.2,[335],.035)
b+=keep('front_view','y','[187, 1070], line([184, 1010]), spline([[180.5, 975], [181, 940], [185.5, 890], [192, 845], [199, 802]]), line([270, 802]), line([270, 1070])','안쪽은 천으로 남깁니다')+pcut('hem','x',low(1016,1110),120,280,'팔꿈치 쪽 윗단')+bore('knob_room','x','[0, 1020]',30,120,210.2,'둥근 팔꿈치 끝이 도는 자리')+bore('drum_room','x','[0, 1020]',DE+.8,210,280,'둥근 팔꿈치 통을 비켜 갑니다')+pcut('rod_open','x',ropen(ED,0,0,-120,31,R=60),218,280)
part('forearm_plate','아래팔 갑옷판',b+fx('elbow_axis',[200,0,1020]),PA,W,70,SC,SHA)
b=shell('body',AR([799,790,779,765]),d=-.8,cm='손목 커프')+ball('wrist_room',200,770,20.9,'손목 공 자리','cut')
b+=scut('wrist_hem','x','[-50, 740], line([-50, 797]), spline([[-23, 790], [-11, 779], [0, 774.4], [11, 779], [23, 790], [50, 797]]), line([50, 740])',160,240,'앞뒤는 높고 옆은 낮은 밑단')
b+=cyl('stem','z','[200, 0]',12.5,793,822.8,'액추에이터 두 개를 잡는 기둥')+"  // rough: 손목 두 축까지 잇는 봉은 그리지 않았습니다\n"
part('wrist_sleeve','손목 커프',b+fz('wrist_yaw',[200,0,880])+fx('wrist',[200,0,770])+fzm('pitch_motor',[200,0,904.6])+fzm('side_motor',[200,0,850.4]),AL,G,50,MC,MCA)
part('wrist_ball','손목 십자축',ball('core',200,770,10.4,'손 쪽 공 안에서 손목 두 축이 만나는 자리')+'  // rough: 두 축의 베어링과 연결봉은 그리지 않았습니다\n'+fx('wrist',[200,0,770])+fy('wrist_side',[200,0,770]),AL,G,40,MC,MCA)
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
    part(fn,title,b+fz('seat',[0,0,0]),ST,'#8C9196',mass,'bought',extra=f'  designation "{des}"\n  // rough: 구름알은 한 덩어리 고리로 그렸습니다\n')
bearing('ring_70','교차 롤러 베어링 70',70,86,8,100,'crossed roller ring 70 x 86 x 8')
bearing('ring_50','교차 롤러 베어링 50',50,66,8,80,'crossed roller ring 50 x 66 x 8')
bearing('needle_15','바늘 베어링 15',15,28,13,34,'NA4902, 15 x 28 x 13')
bearing('ball_30','볼 베어링 30',30,42,7,26,'6806, 30 x 42 x 7')
bearing('ball_25','볼 베어링 25',25,37,7,22,'6805, 25 x 37 x 7')
bearing('needle_10','바늘 베어링 10',10,14,12,6,'HK1012, 10 x 14 x 12')
part('hip_roll_pin','고관절 반대편 축',cyl('pin','z','[0, 0]',7.5,-18,18)+"  soft = chamfer(edges(pin.top, pin.sides), 0.8)\n"+fz('seat',[0,0,0]),ST,G,50,'made by machine then heat_treat',['made by machine, material "17-4PH stainless"'])
part('ankle_pin','발목 좌우 축',cyl('pin','z','[0, 0]',5,-22.2,22.2)+"  soft = chamfer(edges(pin.top, pin.sides), 0.6)\n"+fz('seat',[0,0,0]),ST,'#8C9196',27,'made by machine then heat_treat',['made by machine, material "17-4PH stainless"'])


# ---------- head (earlier file, waits for the face study)
W='#F3EFE8'

import shutil
for a,b_ in(('head_v2','head_b'),('glass_v2','head_b_glass'),('blade_v2','head_b_blade'),('camera','head_b_camera')): shutil.copy('WORK/cad-4410/project/'+a+'.part.txt',P+b_+'.part.txt')

LT={'body':'무릎 유닛 몸통','cover':'무릎 유닛 뒤 덮개','mid':'무릎 유닛 가운데 판','front':'무릎 유닛 앞통','carrier2':'무릎 유닛 출력판','trim':'무릎 유닛 앞 고리'}
for n in LT:
    t=open('WORK/cad-c298/project/'+n+'.part.txt').read().split(chr(10))
    k=min(i for i,l in enumerate(t) if l.strip().startswith('frame '))
    if n in('body','front','mid','cover'): t.insert(k,'  // why: 허벅지에 들어가도록 고정 귀를 깎았습니다. 고정은 앞통 둘레 나사로 다시 정해야 합니다'+chr(10)+'  sketch slim_plan on xy(-20) { outline = circle(r: '+('61.2' if n=='cover' else '61.6')+') }'+chr(10)+'  slim = cut(slim_plan, outside: true)')
    open(P+'l_'+n+'.part.txt','w').write(chr(10).join(t))

# ---------- hand: outer pieces of the hand design
HP='WORK/cadgen/hand_src/'
HN='chassis wrist_ball wrist_frame palm_shell palm_pad web camera camera_ring root_index root_middle root_ring root_little base_shell_a base_shell_b base_shell_c mid_frame_a mid_frame_b mid_frame_c mid_shell_a mid_shell_b mid_shell_c tip_frame tip_shell tip_pad thumb_post thumb_muscle thumb_gear thumb_base thumb_mid_frame thumb_mid_shell thumb_tip_frame thumb_tip_shell thumb_tip_pad'.split()
X180={'knuckle_l':[('tip','tip_m')],'knuckle_r':[('tip','tip_m')],'thumb_mid_frame':[('tip','tip_m')],'thumb_base':[('tip','tip_m')]}
for n in HN:
    t=open(HP+n+'.part.txt').read().rstrip()
    assert t.endswith('}')
    add=''
    if n=='chassis':
        add="  // 손목 옆굽힘 축과 이어지는 기준\n  frame wrist_side = place(origin: [0, 0, 0], z: [0, 1, 0], x: [0, 0, -1])\n"
        t=re.sub(r'\n  mass [^\n]*','',t); t=t.replace('\n  color ','\n  mass 575 g\n  color ',1)
    # mirrored copies turn the other way, so the right hand uses a flipped frame
    for ln in t.split('\n'):
        q=re.match(r'\s*frame (\w+) = place\(origin: (\[[^\]]*\]), z: \[([^\]]*)\], x: (\[[^\]]*\])\)',ln)
        if q and q.group(1) in('tip','base','thumb_post','motor') or (q and n=='chassis' and q.group(1)=='thumb_post'):
            z=[-float(v) for v in q.group(3).split(',')]
            add+=f"  frame {q.group(1)}_flip = place(origin: {q.group(2)}, z: [{', '.join(f'{v:g}' for v in z)}], x: {q.group(4)})\n"
    open(P+'hand_'+n+'.part.txt','w').write(t[:-1]+add+'}\n')
