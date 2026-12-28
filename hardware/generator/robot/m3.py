# ---- 3. bolted motor mounts. helpers first
_n=[0]
def _f(v): return f'{round(v,3):g}'
def _pl(ax,v): return {'x':f'yz({_f(v)})','y':f'xz({_f(-v)})','z':f'xy({_f(v)})'}[ax]
def solid(n,id,ax,shape,a0,a1,op,note=''):
    """prism of a sketch from a0 to a1 along a world axis. op cut or add"""
    lo,hi=min(a0,a1),max(a0,a1); start={('cut','x'):hi,('cut','z'):hi,('cut','y'):lo,('add','x'):lo,('add','z'):lo,('add','y'):hi}[(op,ax)]
    tail(n,(f'  // {note}\n' if note else '')+f'  sketch {id}_plan on {_pl(ax,start)} {{ outline = {shape} }}\n  {id} = '+(f'cut({id}_plan, depth: {_f(hi-lo)})' if op=='cut' else f'extrude({id}_plan, {_f(hi-lo)})'))
def cut(n,id,ax,shape,a0,a1,note=''): solid(n,id,ax,shape,a0,a1,'cut',note)
def add3(n,id,ax,shape,a0,a1,note=''): solid(n,id,ax,shape,a0,a1,'add',note)
def circ(r,c=(0,0)): return f'circle(r: {_f(r)}, center: [{_f(c[0])}, {_f(c[1])}])'
def dots(r,pts): return f'repeat(circle(r: {_f(r)}), at: [{", ".join(f"[{_f(a)}, {_f(b)}]" for a,b in pts)}])'
def tapped(n,id,face,pts,d=None,cs=None,thread=None,depth=None):
    """points in world plane coordinates. faces that look along minus z, minus x or plus y have their own sketch frame: flip"""
    side=face.split('.')[1]; ax=re.search(rf"  sketch {face.split('.')[0]}_plan on (\w+)",g(n)); ax=ax and ax.group(1)
    fl=(lambda a,b:(a,-b)) if side=='bottom' else (lambda a,b:(-a,b)) if side=='start' else (lambda a,b:(a,b))
    if isinstance(pts,dict):
        c=fl(*pts['c']); a0=pts['a0']; hs=1
        if side=='bottom': a0,hs=-a0,-1
        elif side=='start': a0,hs=180-a0,-1
        p=f'ring(center: [{_f(c[0])}, {_f(c[1])}], d: {_f(pts["d"])}, count: {pts["k"]}, start: {_f(a0)} deg'+(f' {"+" if hs>0 else "-"} hand * 30 deg' if pts['hand'] else '')+')'
    else: p='['+', '.join(f'[{_f(a)}, {_f(b)}]' for a,b in (fl(*q) for q in pts))+']'
    tail(n,f'  {id} = hole({face}, at: {p}'+(f', d: {d}' if d else '')+(f', countersink_d: {cs}' if cs else '')+(f', thread: "{thread}"' if thread else '')+(f', depth: {_f(depth)}' if depth else '')+')')
def ringp(c,d,k,a0,hand=False): return dict(c=c,d=d,k=k,a0=a0,hand=hand)
import numpy as np
V3=lambda *a:np.array(a,float)
def pts(o,z,x,r,angs,ax):
    """world points of a bolt circle in a motor frame, as sketch coordinates of the plane normal to ax"""
    o,z,x=map(lambda v:np.array(v,float),(o,z,x)); y=np.cross(z,x); q=[o+r*(np.cos(np.radians(a))*x+np.sin(np.radians(a))*y) for a in angs]
    i={'x':(1,2),'y':(0,2),'z':(0,1)}[ax]; return [(round(p[i[0]],3),round(p[i[1]],3)) for p in q]
def ang0(o,z,x,a,ax):
    """plane angle of a bolt that sits at angle a in the motor frame"""
    (p,),i=pts((0,0,0),z,x,1,[a],ax),0; return round(math.degrees(math.atan2(p[1],p[0])),1)
def handpar(n,why='오른쪽은 같은 모터를 쓰므로 나사 자리만 30도 돌립니다'):
    t=g(n); i=t.index('\n  // ',t.index('made by')) if '\n  // ' in t[t.index('made by'):] else None; P[n]=t[:i]+f'\n  // why: {why}\n  param hand: count = 0 in 0..1 "왼쪽 0, 오른쪽 1"'+t[i:]
def right_hand(use_): t=g(A); m=re.search(rf'use {use_} = part\("([\w.]+)", mirror: (\w+)\)',t); assert m,use_; P[A]=t.replace(m.group(0),m.group(0)[:-1]+', hand: 1)')
def sset(name,title,des,items):
    """bolt set as one bought item, z = motor axis, all heads face +z. items: (kind,d,L,r,angle,z0). z0 = head top for csk, head seat for cap; pins: z0 = top"""
    o=[];m=0
    for i,(k,d,L,rr,a,z0) in enumerate(items):
        c,s_=math.cos(math.radians(a)),math.sin(math.radians(a))
        if k=='csk':
            hd,hh={2.5:(4.7,1.5),3:(6,1.7),4:(8,2.3),5:(10,2.8)}[d]; pr=[[0,0],[hd/2,0],[hd/2,-.15],[d/2,-hh],[d/2,-L],[0,-L]]
        elif k=='cap': hd,hh={2.5:(4.5,2.5),3:(5.5,3),4:(7,4),5:(8.5,5),6:(10,6)}[d]; pr=[[0,hh],[hd/2,hh],[hd/2,0],[d/2,0],[d/2,-L],[0,-L]]
        elif k=='low': hd,hh={3:(5.5,2),4:(7,2.8),6:(10,4)}[d]; pr=[[0,hh],[hd/2,hh],[hd/2,0],[d/2,0],[d/2,-L],[0,-L]]
        else: pr=[[0,0],[d/2,0],[d/2,-L],[0,-L]]
        poly='['+', '.join(f'[{_f(x)}, {_f(y)}]' for x,y in pr)+']'
        o.append(f'  sketch half_{i}_plan on place(origin: [{_f(rr*c)}, {_f(rr*s_)}, {_f(z0)}], z: [{s_:.6f}, {-c:.6f}, 0], x: [{c:.6f}, {s_:.6f}, 0]) {{ half = polygon({poly}) }}\n  one_{i} = revolve(half_{i}_plan, axis: y, at: 0)')
        A_=math.pi/4*d*d*L+(0 if k=='pin' else math.pi/4*hd*hd*hh*(.6 if k=='csk' else .85)); m+=A_*.00785
    P[name+'.part']=f'partdown 2\npart "{title}" {{\n  material "alloy steel" (density: 0.00785 g/mm3, modulus: 205000 MPa, yield: 1080 MPa)\n  color "#5C6066"\n  mass {round(m,1)} g\n  bought\n  designation "{des}"\n'+'\n'.join(o)+'\n  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n'
USES=[]; JN=[]; MFIT=[('set_yaw_out','m_s'),('set_waist_out','m_m')]
def body(u,file,copies=1,mirror=None,hand=0): USES.append(f'  use {u} = part("{file}.part"'+(f', mirror: {mirror}' if mirror else '')+(', hand: 1' if hand else '')+(f', copies: {copies}' if copies>1 else '')+')')
def fixj(j,a,b,off_=None): JN.append(f'  joint {j} = fixed({a}, {b}, same_way: true'+(f', offset_a: place(origin: [{_f(off_[0])}, {_f(off_[1])}, {_f(off_[2])}], z: [0, 0, 1], x: [1, 0, 0])' if off_ else '')+')')
def newpart(name,title,mat,col,mass,made,body_,frames,note='',par=''):
    P[name+'.part']=f'partdown 2\npart "{title}" {{\n  material {mat}\n  color "{col}"\n'+(f'  mass {mass} g\n' if mass else '')+f'  {made}\n'+par+(f'  // {note}\n' if note else '')+frames+'}\n'
    if body_: body_()
def outframe(link,name,o,z,x,xr=None):
    v=lambda q:'['+', '.join(_f(c) for c in q)+']'
    tail(link,f'  frame {name} = place(origin: {v(o)}, z: {v(z)}, x: {v(x)})'+(f'\n  frame {name}_r = place(origin: {v(o)}, z: {v(z)}, x: {v(xr)})' if xr is not None else ''))
def swept(n,id,poses,rad=71.2,x1=48.7,note=''):
    """room for the pelvis tube at the inner end of the hip range: the tube as the moved part sees it"""
    for i,(ro,ya) in enumerate(poses):
        # part -> world: Rroll(about -y through hip centre) Ryaw(about z through (92,0)); invert for the tube axis
        a=math.radians(ro); c,s_=math.cos(a),math.sin(a); K=np.array([[0,-0.,0]]*3); ax=np.array([0,-1.,0]); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); Rr=np.eye(3)+s_*K+(1-c)*K@K
        b=math.radians(ya); Ry=np.array([[math.cos(b),-math.sin(b),0],[math.sin(b),math.cos(b),0],[0,0,1]]); h=np.array([92,0,830.])
        o=np.array([x1,0,830.]); p=Ry.T@(Rr.T@(o-h)); p=p+h; z_=Ry.T@Rr.T@np.array([1.,0,0]); x_=Ry.T@Rr.T@np.array([0,-1.,0])
        v=lambda q:'['+', '.join(f'{c_:.5f}' for c_ in q)+']'
        tail(n,(f'  // {note}\n' if note and i==0 else '')+f'  sketch {id}_{i}_plan on place(origin: {v(p)}, z: {v(z_)}, x: {v(x_)}) {{ outline = circle(r: {rad}) }}\n  {id}_{i} = cut({id}_{i}_plan, depth: 60)')
def csunk(n,id,P3,out,d,cs,L):
    """countersunk through holes anywhere: P3 = head-top points, out = direction that the heads face"""
    out=np.array(out,float); u=np.array([1.,0,0]) if abs(out[0])<.9 else np.array([0,1.,0]); w=np.cross(u,out)
    v=lambda q:'['+', '.join(_f(c) for c in q)+']'
    for i,p in enumerate(P3): tail(n,f'  sketch {id}_{i}_plan on place(origin: {v(p)}, z: {v(w)}, x: {v(u)}) {{ half = polygon([[0, 0.2], [{_f(cs/2+.1)}, 0.2], [{_f(cs/2)}, 0], [{_f(d/2)}, {_f(-(cs-d)/2)}], [{_f(d/2)}, {_f(-L)}], [0, {_f(-L)}]]) }}\n  {id}_{i} = cut({id}_{i}_plan, axis: y, at: 0)')
AL='"7075-T6"'; ST='"4340 steel" (density: 0.00785 g/mm3, modulus: 205000 MPa, yield: 1080 MPa)'; DK='#383B3F'
# motors: pins and full bolt depth as in the motor's own design
r('motor_m.part','d: 3.36, depth: 7)','d: 3.36, depth: 9)'); tail('motor_m.part','  link_pins = hole(rim.top, at: ring(center: [0, 0], d: 40, count: 4, start: 45 deg), d: 3, depth: 6.2)  // 토크를 받는 핀 자리')
r('motor_s.part','d: 2.52, depth: 5.2)','d: 2.52, depth: 7.4)'); tail('motor_s.part','  link_pins = hole(rim.top, at: ring(center: [0, 0], d: 31.2, count: 2, start: 45 deg, step: 180 deg), d: 2, depth: 6)  // 토크를 받는 핀 자리')
r('motor_xs.part','d: 2.10, depth: 5.0)','d: 2.10, depth: 6.8)'); r('motor_f.part','d: 4.20, depth: 10)','d: 4.20, depth: 12.2)')
Z=(0,0,1); 
# common bolt sets
FIX=[15+60*k for k in range(6)]; OUT8=[22.5+45*k for k in range(8)]
sset('set_m_fix','M 고정 나사 6개','ISO 10642 M4x10 12.9, 6 pcs',[('csk',4,10,37.9,a,0) for a in FIX])
sset('set_s_fix','S 고정 나사 6개','ISO 10642 M3x8 10.9, 6 pcs',[('csk',3,8,29.6,a,0) for a in FIX])
sset('set_x_fix','XS 고정 나사 6개','ISO 10642 M2.5x8 10.9, 6 pcs',[('csk',2.5,8,20.9,a,0) for a in FIX])
def outset(name,title,kind,L,angs,m='M'):
    d,rr,pd,pL,pa,des={'M':(4,20,3,9,[45,135,225,315],'M4'),'S':(3,15.6,2,8,[45,225],'M3')}[m]
    sset(name,title,f'{"ISO 4762" if kind=="cap" else "ISO 10642"} {des}x{L} 12.9, {len(angs)} pcs + ISO 8734 {pd}x{pL} pins, {len(pa)} pcs',[(kind,d,L,rr,a,0) for a in angs]+[('pin',pd,pL,rr,a,None) for a in pa])
def outsetz(name,title,kind,L,t,angs,m='M'):
    """t = thickness between head and motor face. origin of the set is the motor's output face"""
    d,rr,pd,pL,pa,des={'M':(4,20,3,9,[45,135,225,315],'M4'),'S':(3,15.6,2,8,[45,225],'M3')}[m]
    sset(name,title,f'{"ISO 4762" if kind=="cap" else "ISO 10642"} {des}x{L} 12.9, {len(angs)} pcs + ISO 8734 {pd}x{pL} pins, {len(pa)} pcs',[(kind,d,L,rr,a,t) for a in angs]+[('pin',pd,pL,rr,a,{'M':3.2,'S':2.2}[m]) for a in pa])
# ---- waist yaw: S in the pelvis, output to the belly frame
N='pelvis.part'
r(N,'origin: [0, 0, 919], z','origin: [0, 0, 917.6], z'); r(N,'sleeve = extrude(sleeve_plan, 16)','sleeve = extrude(sleeve_plan, 30.6)'); r(N,'sketch yaw_pocket_plan on xy(935)','sketch yaw_pocket_plan on xy(946.6)'); r(N,'yaw_pocket = cut(yaw_pocket_plan, depth: 45.6)','yaw_pocket = cut(yaw_pocket_plan, depth: 60)')
add3(N,'ring_step','z',f'{circ(38.5)} - {circ(34.5)}',919,924,'허리 회전 베어링 안쪽 고리가 앉는 턱')
cut(N,'yaw_out_way','z',circ(25.4),945,950,'허리 회전 모터: 아래에서 밀어 올려 이 턱에 닿게 하고 위에서 M3 나사 여섯 개로 조입니다')
cut(N,'yaw_cable','z','rect(16.6, 15.2, center: [-28.1, 0])',886,941.6)
tapped(N,'yaw_screws','sleeve.top',ringp((0,0),59.2,6,ang0(0,Z,(0,-1,0),15,'z')),d=3.4,cs=6.4)
N='abdomen.part'
t=g(N)
for a,b in (('  // 허리 좌우 액추에이터 자리\n','  // 바닥판'),('  // 바닥판\n','  front = cut')):
    i=t.index(a); j=t.index(b,i+5); t=t[:i]+t[j:]
for f in ('ring_shoulder','cable_window'): t=re.sub(rf'  sketch {f}_plan .*\n  {f} = .*\n','',t)
P[N]=t
r(N,'sketch motor_top_plan on xy(948.1)','sketch motor_top_plan on xy(949.2)'); r(N,'motor_top = cut(motor_top_plan, depth: 17.1)','motor_top = cut(motor_top_plan, depth: 18.2)')
r(N,'origin: [0, 1.4, 992]','origin: [0, 4.6, 992]')
add3(N,'floor','z',f'{circ(46.5)} & rect(94, 70, center: [0, 11])',949.2,958,'허리 회전 모터의 힘을 받는 바닥판')
add3(N,'yaw_boss','z',circ(24.2),946.6,956,'회전 모터 출력면에 닿는 둥근 턱')
cut(N,'roll_pocket','y',circ(42.4,(0,992)),-27.4,64,'허리 좌우 모터 자리. 뒤에서 밀어 넣어 앞쪽 고리에 닿게 합니다')
cut(N,'roll_cable','y','rect(20, 15.6, center: [38.6, 992])',-19.5,64)
cut(N,'roll_out_way','y',circ(32.4,(0,992)),-31.5,-27)
cut(N,'roll_lip','y',circ(40.8,(0,992)),-31.5,-30.2)
fz,fx=(0,-1,0),(0,0,1); tapped(N,'roll_screws','roll_lip.floor',ringp((0,992),75.8,6,ang0(0,fz,fx,15,'y')),d=4.3,cs=8.4)
p=pts((0,0,0),Z,(0,-1,0),15.6,OUT8,'z'); cut(N,'yaw_heads','z',dots(3.4,p),949.6,956); tapped(N,'yaw_bolts','yaw_heads.floor',p,d=3.4,cs=6.4)
cut(N,'yaw_pins','z',dots(1,pts((0,0,0),Z,(0,-1,0),15.6,[45,225],'z')),946,948.8)
N='waist_cross.part'
add3(N,'out_boss','y',circ(31.4,(0,992)),-31,-27.4,'좌우 모터 출력면에 닿는 턱')
RA=[22.5,157.5,202.5,337.5]; p=pts((0,0,992),fz,fx,20,RA,'y'); cut(N,'bolt_heads','y',dots(3.8,p),-46,-33.4,'출력 볼트 네 개와 맞춤 핀 네 개'); cut(N,'bolt_holes','y',dots(2.15,p),-34,-27); cut(N,'pin_holes','y',dots(1.5,pts((0,0,992),fz,fx,20,[45,135,225,315],'y')),-30.8,-27)
outsetz('set_s_yaw','허리 회전 출력 볼트','csk',10,3.0,OUT8,'S'); outsetz('set_m_waist','허리 좌우 출력 볼트','cap',16,6,RA)
t=g('abdomen.part'); assert t.count('39.6, ')==4; P['abdomen.part']=t.replace('[39.6, 965]','[37.4, 959]').replace('[39.6, 1019]','[37.4, 1025]').replace('[-39.6, 965]','[-38.4, 963]').replace('[-39.6, 1019]','[-38.4, 1021]')
# joints: sets sit on the motors
MF={'m':32,'s':29,'x':27}
FSETS={'m':[],'s':[],'x':[]}
def mount(j,motor,kind,lip): FSETS[kind].append((j,motor,lip))
mount('waist_yaw','m_s[0]','s',2.0); mount('waist_roll','m_m[0]','m',2.8)
outframe('waist_cross.part','m_out',(0,-27.4,992),(0,-1,0),(0,0,1)); fixj('waist_roll_out_bolts','waist_cross.m_out','set_waist_out.seat'); body('set_waist_out','set_m_waist'); body('set_yaw_out','set_s_yaw'); fixj('waist_yaw_out_bolts','abdomen.waist_out','set_yaw_out.seat'); tail('abdomen.part','  frame waist_out = place(origin: [0, 0, 946.6], z: [0, 0, 1], x: [0, -1, 0])')
# ---- hip pitch: F in the pelvis tube, front ring
N='pelvis.part'
r(N,'sketch housing_plan on yz(-47.4)','sketch housing_plan on yz(-44.9)'); r(N,'housing = extrude(housing_plan, 94.8)','housing = extrude(housing_plan, 89.8)')
LUG=[30,60,120,150,180,210,238,302]  # degrees from the front, up is 90
lug=[(-66.2*math.cos(math.radians(a)),830+66.2*math.sin(math.radians(a))) for a in LUG]
for s_,a0,a1 in(('l',28,44.9),('r',-44.9,-28)):
    add3(N,f'ring_boss_{s_}','x',dots(4.6,lug),a0,a1,'고관절 모터의 앞 고리를 잡는 턱 여덟 개' if s_=='l' else '')
cut(N,'hip_bore','x',circ(62.2,(0,830)),-46,46)
tapped(N,'ring_taps_l','ring_boss_l.end',lug,thread='M4',depth=10); tapped(N,'ring_taps_r','ring_boss_r.start',lug,thread='M4',depth=10)
for s_,a0,a1 in(('l',27.5,48),('r',-48,-27.5)): cut('pelvis_knit.part',f'ring_room_{s_}','x',dots(5.2,lug),a0,a1,'모터 앞 고리의 귀가 들어가는 자리')
def hipring(name,title,o,z,x):
    """ring in its motor frame: z 0 = motor rim face"""
    o,z,x=map(lambda v:np.array(v,float),(o,z,x)); y=np.cross(z,x); L_=[((np.array([0,a,b-830.])@x),(np.array([0,a,b-830.])@y)) for a,b in lug]
    P[name+'.part']=f'partdown 2\npart "{title}" {{\n  material {AL}\n  color "{DK}"\n  made by machine then coat\n  // 모터 앞면에 M5 여섯 개로 먼저 조이고, 모터째 골반 통에 밀어 넣어 M4 여덟 개로 잠급니다\n  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}}\n'
    N=name+'.part'; add3(N,'ring','z',f'{circ(64.2)} + {dots(4.2,L_)} - {circ(43.4)}',0,3.2)
    tapped(N,'motor_holes','ring.top',ringp((0,0),111.2,6,15),d=5.3,cs=10.3); tapped(N,'ring_holes','ring.top',L_,d=4.3,cs=8.4)
    return L_
Ll=hipring('hip_ring_l','고관절 모터 앞 고리 왼쪽',(23.6,0,830),(1,0,0),(0,-1,0)); Lr=hipring('hip_ring_r','고관절 모터 앞 고리 오른쪽',(-23.6,0,830),(-1,0,0),(0,-1,0))
sset('set_f_fix','F 고정 나사 6개','ISO 10642 M5x10 10.9, 6 pcs',[('csk',5,10,55.6,a,0) for a in FIX])
for s_,L_ in(('l',Ll),('r',Lr)): sset(f'set_ring_{s_}','앞 고리 나사 8개','ISO 10642 M4x12 10.9, 8 pcs',[('csk',4,12,math.hypot(*q),math.degrees(math.atan2(q[1],q[0])),0) for q in L_])
OUTF=[18+36*k for k in range(10) if k not in(3,4,5,6)]
sset('set_f_hip','고관절 앞뒤 출력 볼트 6개','ISO 4762 M5x14 12.9, 6 pcs',[('cap',5,14,24,a,3.5) for a in OUTF])
body('hip_ring_l','hip_ring_l'); body('hip_ring_r','hip_ring_r'); body('set_ring_l','set_ring_l'); body('set_ring_r','set_ring_r'); body('set_ff','set_f_fix',2); body('set_fh','set_f_hip',2)
for i,(sd,s_,m_) in enumerate((('left','l','m_f[1]'),('right','r','m_f[2]'))):
    fixj(f'{sd}_hip_ring_fit',f'{m_}.seat',f'hip_ring_{s_}.seat',(0,0,21.3)); fixj(f'{sd}_hip_motor_bolts',f'{m_}.seat',f'set_ff[{i}].seat',(0,0,24.5)); fixj(f'{sd}_hip_ring_bolts',f'{m_}.seat',f'set_ring_{s_}.seat',(0,0,24.5))
    fixj(f'{sd}_hip_out_bolts',f'hip_link_{s_}.f_out',f'set_fh[{i}].seat')
MFIT+=[('set_ff','m_f'),('set_fh','m_f'),('set_ring_l','pelvis'),('set_ring_r','pelvis')]
# ---- hip link
N='hip_link.part'; handpar(N); right_hand('hip_link_r')
t=g(N); i=t.index('  sketch drum_back_plan'); j=t.index('  inner = cut(below'); t=t[:i]+t[j:]; P[N]=t
r(N,'drum = extrude(drum_plan, 16.6)','drum = extrude(drum_plan, 19.7)'); r(N,'sketch drum_plan on xz(-30) { outline = circle(r: 44,','sketch drum_plan on xz(-30) { outline = circle(r: 43.3,')
r(N,'sketch motor_pocket_plan on xz(-13) { outline = circle(r: 42.2','sketch motor_pocket_plan on xz(-13.3) { outline = circle(r: 42.3'); r(N,'motor_pocket = cut(motor_pocket_plan, depth: 15.8)','motor_pocket = cut(motor_pocket_plan, depth: 70)')
r(N,'  sketch motor_back_plan on xz(-16.6) { outline = circle(r: 40.6, center: [92, 830]) }\n  motor_back = cut(motor_back_plan, depth: 60.8)\n','')
hz,hx=(1,0,0),(0,-1,0); hc=(92,0,830); C3=(0,830)
add3(N,'out_plate','x',circ(36.2,C3),47.1,52.4,'앞뒤 모터 출력면에 닿는 판')
def sector(c,R,a0,a1): return 'polygon(['+', '.join(f'[{_f(x)}, {_f(z)}]' for x,z in [c]+[(c[0]+R*math.cos(math.radians(a)),c[1]+R*math.sin(math.radians(a))) for a in np.linspace(a0,a1,int((a1-a0)/6)+2)])+'])'
RCN=(92,830)
RG=f"{circ(43.3,RCN)} + {sector(RCN,44.4,140,248)} + {sector(RCN,44.4,314,345)} + {sector(RCN,46.2,-24,40)} + {sector(RCN,50,38,142)}"
add3(N,'ring_big','y',RG,13.3,46,'좌우 모터를 감싸는 고리. 엉덩이 쿠션 속에 숨습니다')
add3(N,'ring_front','y',f"{circ(43.3,RCN)} + {sector(RCN,44.4,-25,248)}",10.3,14)
add3(N,'ring_rear','y',circ(49.5,RCN),44.5,60,'모터 몸통 뒤쪽을 받치는 고리')
add3(N,'block_up','y','polygon([[48.6, 846], [72, 860], [84, 879], [84, 886], [58, 886], [48.6, 878]])',13.3,60,'앞뒤 모터 판과 고리를 잇는 위쪽 살')
add3(N,'block_low','y','polygon([[48.6, 818], [57, 806], [56, 795], [48.6, 795]])',-6,46,'아래쪽 살'); add3(N,'block_low_b','y','polygon([[48.6, 818], [60, 800], [66, 786], [48.6, 786]])',44.5,60)
add3(N,'plate_big','x',f'{circ(46,(0,830))} & rect(66, 100, center: [11, 830])',48.6,54)
cut(N,'ring_way','x',f'{circ(90,C3)} - {circ(36.6,C3)}',30,48.6,'골반에 붙은 모터 앞 고리를 비켜 갑니다')
cut(N,'f_out_way','x',circ(36.8,C3),30,47.1); cut(N,'cable_b','y','rect(15.2, 20, center: [92, 865.4])',13.3,60)
cut(N,'rim_bore','y',circ(42.05,(92,830)),13.3,85); cut(N,'motor_bore','y',circ(42.3,(92,830)),22.4,85,'좌우 모터는 뒤에서 넣어 이 턱에 닿게 합니다')
cut(N,'out_way','y',circ(32.6,(92,830)),9,14)
p=pts((0,0,830),hz,hx,24,OUTF,'x'); cut(N,'out_heads','x',dots(4.6,p),50.6,58,'출력 볼트 여섯 개의 머리 자리'); cut(N,'out_bolts','x',dots(2.65,p),46,51)
rz,rx=(0,-1,0),(-1,0,0); tapped(N,'roll_screws','drum.end',ringp((92,830),75.8,6,ang0(0,rz,rx,15,'y'),True),d=4.3,cs=8.4)
tail(N,'  frame f_out = place(origin: [47.1, 0, 830], z: [1, 0, 0], x: [0, -1, 0])')
BA6=[25,65,115,155,215,325]; bq=[(92+46*math.cos(math.radians(a)),830+46*math.sin(math.radians(a))) for a in BA6]
cut(N,'band_taps','y',dots(1.25,bq),50,61,'뒤 지지 고리 M3 나사 구멍')
N='hip_band.part'; P[N]=f'partdown 2\npart "고관절 모터 뒤 지지 고리" {{\n  material {AL}\n  color "{DK}"\n  made by turn then machine\n  // 모터를 넣은 뒤 몸통과 통 사이에 끼웁니다. 앞뒤 두 곳에서 모터를 잡아 기우는 힘을 받습니다\n  frame roll = place(origin: [92, 0, 830], z: [0, -1, 0], x: [0, 0, 1])\n}}\n'
add3(N,'sleeve','y',circ(42.25,RCN),46,60.2); add3(N,'flange','y',circ(49,RCN),60.05,62.5); cut(N,'can_bore','y',circ(40.35,RCN),40,70); cut(N,'cable','y','rect(15.2, 20, center: [92, 875])',40,70); cut(N,'side','x','rect(200, 200, center: [50, 830])',20,48.7)
csunk(N,'holes',[(a,62.5,b) for a,b in bq],(0,1,0),3.4,6.4,4)
tail(N,'  frame screws = place(origin: [92, 62.5, 830], z: [0, 1, 0], x: [1, 0, 0])')
sset('set_band','뒤 지지 고리 나사 6개','ISO 10642 M3x10 10.9, 6 pcs',[('csk',3,10,46,-a,0) for a in BA6])
USES.append('  use hip_band_l = part("hip_band.part")\n  use hip_band_r = part("hip_band.part", mirror: yz)\n  use set_band_l = part("set_band.part")\n  use set_band_r = part("set_band.part", mirror: yz)')
for sd in('left','right'): fixj(f'{sd}_hip_band_fit',f'hip_link_{sd[0]}.roll',f'hip_band_{sd[0]}.roll'); fixj(f'{sd}_hip_band_screws',f'hip_band_{sd[0]}.screws',f'set_band_{sd[0]}.seat'); MFIT.append((f'set_band_{sd[0]}',f'hip_link_{sd[0]}'))
N='hip_link.part'
mount('left_hip_roll','m_m[1]','m',3.0); mount('right_hip_roll','m_m[6]','m',3.0)
# ---- hip cup: output of the roll motor, and the yaw motor in its own tube
N='hip_cup.part'
t=g(N)
for f in ('yaw_pocket','yaw_sleeve','sleeve_in'): t=re.sub(rf'  sketch {f}_plan .*\n  {f} = .*\n','',t)
P[N]=t
r(N,'finger_way = cut(finger_way_plan, depth: 15.8)','finger_way = cut(finger_way_plan, depth: 18.4)'); r(N,'finger_eye = cut(finger_eye_plan, depth: 15.8)','finger_eye = cut(finger_eye_plan, depth: 18.4)')
cut(N,'lip_room','y',f'{circ(45,(92,830))} - {circ(31.2,(92,830))}',9.8,14,'좌우 모터를 잡는 고리를 비켜 갑니다')
add3(N,'out_boss','y',circ(31.2,(92,830)),8,13.3,'좌우 모터 출력면에 닿는 턱')
RC=[67.5,112.5,157.5,202.5,247.5,292.5]; p=pts((92,0,830),rz,rx,20,RC,'y'); cut(N,'bolt_heads','y',dots(3.8,p),-62,7.3,'출력 볼트 여섯 개와 맞춤 핀 네 개'); cut(N,'bolt_holes','y',dots(2.15,p),7,14); cut(N,'pin_holes','y',dots(1.5,pts((92,0,830),rz,rx,20,[45,135,225,315],'y')),9.9,14)
YC=(92,0); keep=' & rect(80, 90, center: [100, 0])'
add3(N,'tube_socket','z',f'({circ(42.5,YC)} - {circ(34,YC)}){keep}',764,785,'다리 회전 통이 끼워지는 고리')
cut(N,'tube_bore','z',circ(35.1,YC),760,786.8,'다리 회전 통 자리')
YA=[-130,-62,-25,15,55,95,135]; q=[(92+38.8*math.cos(math.radians(a)),38.8*math.sin(math.radians(a))) for a in YA]
tapped(N,'tube_taps','tube_socket.bottom',q,thread='M4',depth=10)
cut('hip_seat.part','socket_room','z',circ(44,YC),750,791,'다리 회전 통을 잡는 고리 자리')
outsetz('set_m_hip_l','고관절 좌우 출력 볼트 왼쪽','cap',16,6,RC); outsetz('set_m_hip_r','고관절 좌우 출력 볼트 오른쪽','cap',16,6,[180-a for a in RC]); body('set_mh_l','set_m_hip_l'); body('set_mh_r','set_m_hip_r')
for i,(sd,m_) in enumerate((('left','m_m[1]'),('right','m_m[6]'))): fixj(f'{sd}_hip_roll_out_bolts',f'hip_cup_{sd[0]}.m_out'+('' if sd=='left' else '_r'),f'set_mh_{sd[0]}.seat')
outframe('hip_cup.part','m_out',(92,13.3,830),(0,-1,0),(-1,0,0),(1,0,0))
MFIT+=[('set_mh_l','m_m'),('set_mh_r','m_m')]
for n_ in('hip_fill.part','hip_knit.part','hip_seat.part'): cut(n_,'motor_ring_room','x',circ(70.8,(0,830)),44,48.7,'골반 모터 앞 고리 자리')
cut('hip_fill.part','crumb','x','rect(12, 30, center: [9.5, 775])',47,51.5); cut('hip_fill.part','tube_room','z',circ(43.6,(92,0)),750,787,'다리 회전 통 자리')
for n_ in('hip_knit.part','hip_seat.part'): cut(n_,'roll_ring_room','y',circ(44.6,(92,830)),9.7,31,'고관절 좌우 모터 앞 고리 자리')
N='hip_yaw_tube.part'
P[N]=f'partdown 2\npart "다리 회전 모터 통" {{\n  material {AL}\n  color "{DK}"\n  made by machine then coat\n  // 다리 회전 모터를 위에서 넣고 아래 턱에 M3 여섯 개로 조인 다음, 통째로 고관절 받침에 M4 일곱 개로 답니다. 베어링 안쪽 고리도 이 통에 끼웁니다\n  frame yaw = place(origin: [92, 0, 740], z: [0, 0, 1], x: [0, -1, 0])\n}}\n'
handpar(N); 
add3(N,'tube','z',circ(35,YC),726.1,784); add3(N,'flange','z',f'{circ(42.4,YC)}{keep}',757,763.9); add3(N,'ring_step','z',circ(38.3,YC),754,758)
cut(N,'bore','z',circ(33.4,YC),728.3,790); cut(N,'out_way','z',circ(25.4,YC),725,729)
cut(N,'cable','z','rect(15.2, 16.4, center: [92, -28.2])',733,790,'전선 턱이 지나가는 홈')
sz,sx=(0,0,-1),(-1,0,0); tapped(N,'motor_screws','tube.bottom',ringp(YC,59.2,6,ang0(0,sz,sx,15,'z'),True),d=3.4,cs=6.4)
cut(N,'bolt_heads','z',dots(3.7,q),753,760.6); cut(N,'bolt_holes','z',dots(2.15,q),760,765)
q0=[(a-92,b) for a,b in q]; sset('set_tube','회전 통 볼트 7개','ISO 4762 M4x12 12.9, 7 pcs',[('cap',4,12,math.hypot(*c),math.degrees(math.atan2(c[1],c[0])),0) for c in q0])
# set head seat faces down: mirror angles for a set that is turned over about its x axis
sset('set_tube','회전 통 볼트 7개','ISO 4762 M4x12 12.9, 7 pcs',[('cap',4,12,math.hypot(*c),-math.degrees(math.atan2(c[1],c[0])),0) for c in q0])
tail(N,'  frame bolts = place(origin: [92, 0, 760.6], z: [0, 0, -1], x: [1, 0, 0])')
USES.append('  use hip_yaw_tube_l = part("hip_yaw_tube.part")\n  use hip_yaw_tube_r = part("hip_yaw_tube.part", mirror: yz, hand: 1)\n  use set_tube_l = part("set_tube.part")\n  use set_tube_r = part("set_tube.part", mirror: yz)')
for sd,s_ in(('left','l'),('right','r')): fixj(f'{sd}_hip_yaw_tube_fit',f'hip_cup_{s_}.yaw',f'hip_yaw_tube_{s_}.yaw'); fixj(f'{sd}_hip_yaw_tube_bolts',f'hip_yaw_tube_{s_}.bolts',f'set_tube_{s_}.seat'); MFIT.append((f'set_tube_{s_}',f'hip_cup_{s_}'))
swept('hip_yaw_tube.part','tube_way',[(-8,0)])
mount('left_hip_yaw','m_s[1]','s',2.2); mount('right_hip_yaw','m_s[4]','s',2.2)
# ---- thigh: output of the yaw motor, knee motor lugs
swept('hip_cup.part','tube_way',[(-8,0)],note='다리를 안으로 모을 때 골반 통을 비켜 갑니다')
N='thigh.part'
swept(N,'tube_way',[(-8,y) for y in(-30,-15,0,13,25)],note='다리를 안으로 모으고 돌릴 때 골반 통을 비켜 갑니다')
r(N,'sketch yaw_pocket_plan on xy(765)','sketch yaw_pocket_plan on xy(765)'); r(N,'yaw_pocket = cut(yaw_pocket_plan, depth: 37.2)','yaw_pocket = cut(yaw_pocket_plan, depth: 39.5)')
add3(N,'yaw_boss','z',circ(24.2,YC),720,728.3,'다리 회전 모터 출력면에 닿는 턱')
p=pts((92,0,0),sz,sx,15.6,OUT8,'z'); cut(N,'yaw_heads','z',dots(2.95,p),690,725.3,'출력 볼트 여덟 개. 무릎 모터를 넣기 전에 아래에서 조입니다'); cut(N,'yaw_bolts','z',dots(1.65,p),725,729); cut(N,'yaw_pins','z',dots(1,pts((92,0,0),sz,sx,15.6,[45,135,225,315],'z')),726,729)
outsetz('set_s_hip','다리 회전 출력 볼트','cap',10,3.0,OUT8,'S'); body('set_sh','set_s_hip',2)
for i,(sd,m_) in enumerate((('left','m_s[1]'),('right','m_s[4]'))): fixj(f'{sd}_hip_yaw_out_bolts',f'thigh_{sd[0]}.m_out'+('' if sd=='left' else '_r'),f'set_sh[{i}].seat')
outframe('thigh.part','m_out',(92,0,728.3),(0,0,-1),(-1,0,0),(1,0,0))
MFIT+=[('set_sh','m_s')]
r(N,'motor_pocket = cut(motor_pocket_plan, depth: 65.0)','motor_pocket = cut(motor_pocket_plan, depth: 61.6)'); r(N,'sketch motor_nose_plan on yz(78.5) { outline = circle(r: 58.2','sketch motor_nose_plan on yz(81.5) { outline = circle(r: 57.8'); r(N,'motor_nose = cut(motor_nose_plan, depth: 20.5)','motor_nose = cut(motor_nose_plan, depth: 23.5)')
kz,kx=(-1,0,0),(0,-1,0); p=pts((0,3,655),kz,kx,63,[60*k for k in range(6)],'x')
ears='+'.join(f'slot(from: [{_f(3+50*math.cos(math.radians(60*k)))}, {_f(655+50*math.sin(math.radians(60*k)))}], to: [{_f(3+63*math.cos(math.radians(60*k)))}, {_f(655+63*math.sin(math.radians(60*k)))}], width: 22.8, end_width: 14.8)' for k in range(6))+'+circle(r: 62.9, center: [3, 655])+rect(20.8, 9.4, center: [3, 714.2])+rect(20.8, 9.4, center: [3, 595.8])'
cut(N,'motor_ears','x',ears.replace('+',' + '),81.4,86.9,'무릎 모터 앞통의 고정 귀 여섯 개가 앉는 자리'); cut(N,'ear_keys','x',dots(5.4,p),86,230,'볼트 머리와 렌치가 들어가는 길')
cut(N,'ear_taps','x',dots(2.1,p),67,81.6,'M5 나사 구멍')
r('l_front.part','circle(r: 61.6)','circle(r: 70.2)'); r('l_front.part','  // why: 허벅지에 들어가도록 고정 귀를 깎았습니다. 고정은 앞통 둘레 나사로 다시 정해야 합니다\n','  // 허벅지 앞쪽 살을 남기려고 귀 끝만 살짝 다듬었습니다. M5 여섯 개로 허벅지에 조입니다\n')
sset('set_l_fix','무릎 모터 고정 볼트 6개','ISO 4762 M5x16 12.9, 6 pcs',[('cap',5,16,63,60*k,0) for k in range(6)])
for sd,s_ in(('left','l'),('right','r')): pass
tail(N,'  frame knee_bolts = place(origin: [86.4, 3.0, 655.0], z: [1, 0, 0], x: [0, -1, 0])')
USES.append('  use set_lf_l = part("set_l_fix.part")\n  use set_lf_r = part("set_l_fix.part", mirror: yz)')
for sd,s_ in(('left','l'),('right','r')): fixj(f'{sd}_knee_motor_bolts',f'thigh_{s_}.knee_bolts',f'set_lf_{s_}.seat'); MFIT.append((f'set_lf_{s_}',f'thigh_{s_}'))
# ---- shoulder pitch: M in the chest
N='torso.part'; t=g(N)
for f in ('left_bore','cable_14','right_bore','cable_15','cable_low','left_ring','right_ring'): t,k_=re.subn(rf'  sketch {f}_plan .*\n  {f} = .*\n','',t); assert k_==1,f
P[N]=t
r(N,'origin: [82, 0, 1290]','origin: [79, 0, 1290]'); r(N,'origin: [-82, 0, 1290]','origin: [-79, 0, 1290]')
cut(N,'shoulder_bore','x',circ(42.3,C2:=(0,1290)),-111,111,'어깨 앞뒤 모터 두 개는 등 쪽 문으로 넣어 바깥으로 밀어 끼웁니다')
cut(N,'back_door','x','rect(140, 84.6, center: [70, 1290])',-47.2,47.2,'등판을 떼면 열리는 문. 모터 끝과 전선에 손이 닿습니다')
cut(N,'cable_14','x','polygon([[-7.6, 1290], [7.6, 1290], [7.6, 1335.2], [-7.6, 1335.2]])',40,102); cut(N,'cable_15','x','polygon([[-7.6, 1290], [7.6, 1290], [7.6, 1244.8], [-7.6, 1244.8]])',-102,-40)
SP=[]
for s_,k,o_ in(('left',1,79),('right',-1,-79)):
    cut(N,f'{s_}_out_way','x',circ(32.5,C2),110*k,112.5*k); cut(N,f'{s_}_ring_step','x',circ(30.6,C2),112*k,115.5*k); cut(N,f'{s_}_ring','x',circ(33,C2),115*k,124*k,'어깨 앞뒤 베어링 자리')
    p=pts((0,0,1290),(k,0,0),(0,-1,0),37.9,FIX,'x'); cut(N,f'{s_}_bolt_heads','x',dots(3.8,p),116*k,150*k,'모터를 잡는 M4 여섯 개. 팔을 달기 전에 바깥에서 조입니다'); cut(N,f'{s_}_bolts','x',dots(2.2,p),110*k,117*k)
sset('set_m_fix5','M 고정 볼트 6개','ISO 4762 M4x12 12.9, 6 pcs',[('cap',4,12,37.9,a,5) for a in FIX]); body('set_mc','set_m_fix5',2)
fixj('left_shoulder_pitch_fix_bolts','m_m[5].seat','set_mc[0].seat',(0,0,32)); fixj('right_shoulder_pitch_fix_bolts','m_m[10].seat','set_mc[1].seat',(0,0,32)); MFIT.append(('set_mc','m_m'))
N='shoulder_ball.part'; handpar(N); right_hand('shoulder_ball_r')
t=re.sub(r'  sketch ring_neck_plan .*\n  ring_neck = .*\n','',g(N)); P[N]=t
r(N,'sketch neck_plan on yz(143)','sketch neck_plan on yz(143.4)'); r(N,'neck = extrude(neck_plan, 17)','neck = extrude(neck_plan, 16.6)')
t=g(N)
for f in ('motor_pocket','cable_10','pin_hole','far_seat'): t,k_=re.subn(rf'  sketch {f}_plan .*\n  {f} = .*\n','',t); assert k_==1,f
P[N]=t; r(N,'  // 어깨 좌우 액추에이터 자리\n  // 전선 턱이 지나가는 홈\n  // 바깥 외피를 잡는 축 구멍\n  // 어깨 벌림 축 반대편 베어링 자리\n','')
r(N,'frame motor = place(origin: [200, 0, 1290]','frame motor = place(origin: [200, 2.5, 1290]'); r(N,'frame motor_r = place(origin: [200, 0, 1290]','frame motor_r = place(origin: [200, 2.5, 1290]')
SC=(200,1290); base_ball=g(N)
cut(N,'motor_bore','y',circ(42.3,SC),-29.5,60,'어깨 좌우 모터는 뒤에서 넣어 앞 턱에 닿게 합니다'); cut(N,'out_way','y',circ(32.5,SC),-34,-29); cut(N,'front_flat','y',circ(60,SC),-60,-32.5,'앞쪽은 팔 쪽 판이 들어와 도는 자리')
cut(N,'back_off','y',f'{circ(60,SC)} & rect(110, 130, center: [215.2, 1290])',20,60,'뒤 뚜껑이 붙는 자리')
cut(N,'cable','y','rect(26, 15.2, center: [232.4, 1290])',-21,21)
mz=(0,-1,0); a_=ang0(0,mz,(0,0,1),15,'y'); tapped(N,'motor_screws','front_flat.floor',ringp(SC,75.8,6,a_,True),d=4.3,cs=8.4)
CA=[30,90,150,210,270,330]; cp=[(200+45.2*math.cos(math.radians(a)),1290+45.2*math.sin(math.radians(a))) for a in CA if 200+45.2*math.cos(math.radians(a))>162+4]
cut(N,'cap_taps','y',dots(1.25,cp),8,20.5,'뒤 뚜껑 M3 나사 구멍')
add3(N,'tongue','x','rect(28.8, 10, center: [0, 1290])',139.6,144,'토크를 받는 턱. 목 판의 홈에 꼭 맞습니다')
NB=[(a,1290+b) for a in(-8,8) for b in(-9.2,9.2)]
cut(N,'neck_heads','x',dots(4.6,NB),149.4,170,'목 판에 조이는 M5 네 개. 어깨 좌우 모터를 넣기 전에 공 안에서 조입니다'); cut(N,'neck_bolts','x',dots(2.7,NB),139,150)
outframe(N,'p_out',(149.4,0,1290),(1,0,0),(0,-1,0),(0,-1,0))
N='shoulder_neck.part'; P[N]=f'partdown 2\npart "어깨 목 판" {{\n  material {ST}\n  color "#8C9196"\n  made by turn then machine then heat_treat\n  // 모터 출력면에 M4 여덟 개와 핀 네 개로 붙고, 베어링 안쪽 고리를 끼웁니다. 어깨 공은 이 판에 답니다\n  frame shoulder = place(origin: [200, 0, 1290], z: [1, 0, 0], x: [0, -1, 0])\n  frame out = place(origin: [131, 0, 1290], z: [1, 0, 0], x: [0, -1, 0])\n}}\n'
add3(N,'disc','x',circ(25,C2),131,143.2); p=pts((0,0,1290),(1,0,0),(0,-1,0),20,OUT8,'x'); cut(N,'heads','x',dots(3.7,p),137,150); cut(N,'bolts','x',dots(2.15,p),130,138); cut(N,'pins','x',dots(1.5,pts((0,0,1290),(1,0,0),(0,-1,0),20,[45,135,225,315],'x')),130.5,134.4)
cut(N,'groove','x','rect(29, 10.05, center: [0, 1290])',139.4,145,'공의 턱이 물리는 홈'); cut(N,'taps','x',dots(2.1,NB),131.5,145)
outsetz('set_m_neck','어깨 앞뒤 출력 볼트','cap',16,6,OUT8); body('set_mn','set_m_neck',2)
sset('set_neck5','어깨 목 볼트 4개','ISO 4762 M5x16 12.9, 4 pcs',[('cap',5,16,math.hypot(a,b-1290),math.degrees(math.atan2(-(b-1290),-a)),0) for a,b in NB]); body('set_n5','set_neck5',2)
USES.append('  use shoulder_neck_l = part("shoulder_neck.part")\n  use shoulder_neck_r = part("shoulder_neck.part", mirror: yz)')
for i,sd in enumerate(('left','right')): fixj(f'{sd}_shoulder_neck_fit',f'shoulder_ball_{sd[0]}.shoulder',f'shoulder_neck_{sd[0]}.shoulder'); fixj(f'{sd}_shoulder_pitch_out_bolts',f'shoulder_neck_{sd[0]}.out',f'set_mn[{i}].seat'); fixj(f'{sd}_shoulder_neck_bolts',f'shoulder_ball_{sd[0]}.p_out',f'set_n5[{i}].seat'); MFIT.append(('set_n5',f'shoulder_neck_{sd[0]}'))
MFIT.append(('set_mn','m_m')); mount('left_shoulder_roll','m_m[3]','m',3.0); mount('right_shoulder_roll','m_m[8]','m',3.0)
# rear cap of the ball
N='shoulder_cap.part'; P[N]=base_ball.replace('part "어깨 공"','part "어깨 공 뒤 뚜껑"').replace('mass 220 g','mass 45 g')
P[N]=re.sub(r'  // why: 오른쪽은.*\n  param hand.*\n','',P[N]); P[N]=re.sub(r'  sketch (ring_neck|neck)_plan .*\n  \1 = .*\n','',P[N])
cut(N,'front_off','y',circ(60,SC),-60,20.1); cut(N,'side_off','y','rect(100, 130, center: [110.4, 1290])',-60,60); cut(N,'motor_room','y',circ(41,SC),19,34.8); cut(N,'far_seat','y',circ(21,SC),34,43,'벌림 축 뒤쪽 베어링 자리'); cut(N,'pin_way','y',circ(16,SC),42,60)
cut(N,'cap_heads','y',dots(3.1,cp),22.6,60); csunk(N,'cap_holes',[(a,22.6,b) for a,b in cp],(0,1,0),3.4,6.4,4)
sset('set_cap','뒤 뚜껑 나사','ISO 10642 M3x12 10.9, '+str(len(cp))+' pcs',[('csk',3,12,45.2,a,0) for a in CA if 200+45.2*math.cos(math.radians(a))>166])
tail(N,'  frame screws = place(origin: [200, 22.6, 1290], z: [0, 1, 0], x: [1, 0, 0])')
P['set_cap.part']=re.sub(r'mass','mass',P['set_cap.part'])
USES.append('  use shoulder_cap_l = part("shoulder_cap.part")\n  use shoulder_cap_r = part("shoulder_cap.part", mirror: yz)\n  use set_cap_l = part("set_cap.part")\n  use set_cap_r = part("set_cap.part", mirror: yz)')
for sd in('left','right'): fixj(f'{sd}_shoulder_cap_fit',f'shoulder_ball_{sd[0]}.roll',f'shoulder_cap_{sd[0]}.roll'); fixj(f'{sd}_shoulder_cap_screws',f'shoulder_cap_{sd[0]}.screws',f'set_cap_{sd[0]}.seat'); MFIT.append((f'set_cap_{sd[0]}',f'shoulder_ball_{sd[0]}'))
# ---- arm yoke: front half on the roll motor, back half on the far bearing
N='arm_plate.part'; t=g(N)
i=t.index('  // 앞쪽 축'); j=t.index('  frame roll'); t=t[:i]+t[j:]; P[N]=t; base_plate=t
FA=[-35,-65,-95,-118]; BA=[35,65,112]
fp=[(200+40*math.cos(math.radians(a)),40*math.sin(math.radians(a))) for a in FA]; bp=[(200+40*math.cos(math.radians(a)),40*math.sin(math.radians(a))) for a in BA]
P[N]=t.replace('part "어깨 갑옷판"','part "어깨 갑옷판 앞쪽"').replace('mass 200 g','mass 130 g')
cut(N,'half','y','rect(400, 500, center: [200, 1250])',-0.05,90,'왼쪽 옆선에서 앞뒤 두 장으로 나눕니다. 그래야 어깨 공을 감쌀 수 있습니다')
R_=54.6; y0=33.1; tail(N,f'  // 좌우 모터 출력면에서 바깥 판까지 힘을 보내는 속 살\n  sketch hub_fill_plan on xy(1290) {{ half = path([200, {-y0}], line([{_f(200+math.sqrt(R_**2-y0**2))}, {-y0}]), arc([200, {-R_}], through: [{_f(200+R_*math.sin(math.radians(26)))}, {_f(-R_*math.cos(math.radians(26)))}])) }}\n  hub_fill = revolve(hub_fill_plan, axis: y, at: 200)')
add3(N,'out_boss','y',circ(31.3,SC),-36,-29.5,'모터 출력면에 닿는 턱')
cut(N,'front_hole','y',circ(28.3,SC),-70,-35.5,'앞 뚜껑을 빼면 출력 볼트 여덟 개가 보입니다')
p=pts((200,0,1290),(0,-1,0),(0,0,1),20,OUT8,'y'); cut(N,'out_bolts','y',dots(2.15,p),-36,-29); cut(N,'out_pins','y',dots(1.5,pts((200,0,1290),(0,-1,0),(0,0,1),20,[45,135,225,315],'y')),-32.9,-29)
cut(N,'base_taps','z',dots(1.65,fp),1236,1247,'위팔 윗부분에 조이는 M4 나사 구멍')
outframe(N,'m_out',(200,-29.5,1290),(0,-1,0),(0,0,1),(0,0,-1))
outsetz('set_m_arm','어깨 좌우 출력 볼트','cap',16,6,OUT8); body('set_ma','set_m_arm',2)
for i,sd in enumerate(('left','right')): fixj(f'{sd}_shoulder_roll_out_bolts',f'arm_plate_{sd[0]}.m_out'+('' if i==0 else '_r'),f'set_ma[{i}].seat')
MFIT.append(('set_ma','m_m'))
N='arm_plate_back.part'; P[N]=base_plate.replace('part "어깨 갑옷판"','part "어깨 갑옷판 뒤쪽"').replace('mass 200 g','mass 80 g')
cut(N,'half','y','rect(400, 500, center: [200, 1250])',-90,0.05)
add3(N,'pin_b','y',circ(15,SC),36,55,'뒤쪽 축, 베어링에 끼웁니다'); cut(N,'pin_hollow','y',circ(10,SC),34,50); cut(N,'base_taps','z',dots(1.65,bp),1236,1247)
N='shoulder_front_cap.part'; P[N]=base_plate.replace('part "어깨 갑옷판"','part "어깨 앞 뚜껑"').replace('mass 200 g','mass 6 g').replace('material "7075-T6"','material "PA12"',1).replace('  made by machine then coat\n  or made by cast, material "6061-T6"','  made by print(process: "SLS")')
cut(N,'half','y','rect(400, 500, center: [200, 1250])',-52,90); cut(N,'round','y',f'rect(300, 400, center: [200, 1290]) - {circ(28.1,SC)}',-90,0,'어깨판 앞 구멍에 끼우는 둥근 뚜껑. 겉면은 판과 이어집니다')
add3(N,'skirt','y',f'{circ(28.1,SC)} - {circ(26.3,SC)}',-53.5,-46)
USES.append('  use arm_back_l = part("arm_plate_back.part")\n  use arm_back_r = part("arm_plate_back.part", mirror: yz)\n  use arm_cap_l = part("shoulder_front_cap.part")\n  use arm_cap_r = part("shoulder_front_cap.part", mirror: yz)\n  use set_yoke_l = part("set_yoke.part")\n  use set_yoke_r = part("set_yoke.part", mirror: yz)')
sset('set_yoke','위팔 윗부분 볼트 7개','ISO 4762 M4x20 12.9, 7 pcs',[('cap',4,20,40,-a,0) for a in FA+BA])
for sd in('left','right'):
    s_=sd[0]; fixj(f'{sd}_arm_back_fit',f'arm_top_{s_}.roll',f'arm_back_{s_}.roll'); fixj(f'{sd}_arm_cap_fit',f'arm_top_{s_}.roll',f'arm_cap_{s_}.roll'); fixj(f'{sd}_yoke_bolts',f'arm_top_{s_}.yoke',f'set_yoke_{s_}.seat'); MFIT+=[(f'set_yoke_{s_}',f'arm_plate_{s_}'),(f'set_yoke_{s_}',f'arm_back_{s_}')]
N='arm_top.part'; handpar(N); right_hand('arm_top_r')
r(N,'sketch yaw_pocket_plan on xy(1231)','sketch yaw_pocket_plan on xy(1240)'); r(N,'yaw_pocket = cut(yaw_pocket_plan, depth: 58.6)','yaw_pocket = cut(yaw_pocket_plan, depth: 67.6)')
r(N,'sketch cable_11_plan on xy(1228)','sketch cable_11_plan on xy(1240)'); r(N,'cable_11 = cut(cable_11_plan, depth: 49.1)','cable_11 = cut(cable_11_plan, depth: 61.1)')
cut(N,'yoke_heads','z',dots(3.8,fp+bp),1160,1226.5,'어깨판 앞뒤를 잡는 M4 일곱 개. 베어링을 끼우기 전에 아래에서 조입니다'); cut(N,'yoke_bolts','z',dots(2.15,fp+bp),1226,1240)
tapped(N,'yaw_screws','sleeve.bottom',ringp((200,0),59.2,6,ang0(0,(0,0,-1),(1,0,0),15,'z'),True),d=3.4,cs=6.4)
tail(N,'  frame yoke = place(origin: [200, 0, 1226.5], z: [0, 0, -1], x: [1, 0, 0])')
mount('left_shoulder_yaw','m_s[3]','s',3.7); mount('right_shoulder_yaw','m_s[6]','s',3.7)
N='upper_arm.part'
p=pts((200,0,0),(0,0,-1),(1,0,0),15.6,OUT8,'z'); cut(N,'yaw_heads','z',dots(2.95,p),1140,1169.5,'팔 회전 출력 볼트 여덟 개. 팔꿈치 모터를 넣기 전에 아래에서 조입니다'); cut(N,'yaw_bolts','z',dots(1.65,p),1169,1173); cut(N,'yaw_pins','z',dots(1,pts((200,0,0),(0,0,-1),(1,0,0),15.6,[45,135,225,315],'z')),1170.2,1173)
outframe(N,'s_out',(200,0,1172.4),(0,0,-1),(1,0,0),(-1,0,0)); body('set_sa','set_s_hip',2)
for i,sd in enumerate(('left','right')): fixj(f'{sd}_shoulder_yaw_out_bolts',f'upper_arm_{sd[0]}.s_out'+('' if i==0 else '_r'),f'set_sa[{i}].seat')
MFIT.append(('set_sa','m_s'))
# ---- elbow: M goes in from the inner side of the arm
N='motor_m.part'; t=g(N); i=t.index('\n  // ',t.index('designation')); P[N]=t[:i]+'\n  param turn = 0 deg in -180..180 deg "출력면이 돌아간 각도"'+t[i:]
r(N,'count: 8, start: 22.5 deg','count: 8, start: 22.5 deg + turn'); r(N,'count: 4, start: 45 deg','count: 4, start: 45 deg + turn')
N='upper_arm.part'; base_ua=re.sub(r'  sketch yaw_(heads|bolts|pins)_plan .*\n  yaw_\1 = .*\n|  frame s_out.*\n','',g(N)); handpar(N); right_hand('upper_arm_r')
EC=(1.0,1121.0)
r(N,'cable_way = cut(cable_way_plan, depth: 56.2)','cable_way = cut(cable_way_plan, depth: 76)')
cut(N,'motor_bore','x',circ(42.4,EC),140,223.5,'팔꿈치 모터는 팔 안쪽에서 넣어 바깥쪽 턱에 닿게 합니다')
el,er=(0,-.70710678,.70710678),(0,.70710678,-.70710678); a_=ang0(0,(1,0,0),el,15,'x')
P_=[(EC[0]+37.9*math.cos(math.radians(a_+30*k)),EC[1]+37.9*math.sin(math.radians(a_+30*k))) for k in range(12)]
cut(N,'motor_heads','x',dots(4.3,P_),226.5,242,'모터 고정 나사 머리와 렌치 자리. 왼팔과 오른팔이 서로 다른 여섯 자리를 씁니다')
tapped(N,'motor_screws','motor_heads.floor',ringp(EC,75.8,6,a_,True),d=4.3,cs=8.4)
for s_,om in(('l',(135,)),('r',(15,75))):
    sset(f'set_eb_{s_}','팔꿈치 모터 고정 나사',f'ISO 10642 M4x10 12.9, {6-len(om)} pcs',[('csk',4,10,37.9,a,0) for a in FIX if a not in om]); body(f'set_eb_{s_}',f'set_eb_{s_}'); fixj(('left' if s_=='l' else 'right')+'_elbow_fix_bolts',f'm_m{s_}.seat',f'set_eb_{s_}.seat',(0,0,35)); MFIT.append((f'set_eb_{s_}',f'm_m{s_}'))
TAB=[(-8,1166.4),(10,1166.4)]
cut(N,'cover_seat','x','rect(28.4, 12.2, center: [1, 1164])',150,160.2,'모터 뚜껑의 귀 자리'); cut(N,'cover_taps','x',dots(1.25,TAB),160,169)
N='elbow_motor_cover.part'; P[N]=base_ua.replace('part "위팔 아랫부분"','part "팔꿈치 모터 뚜껑"').replace('mass 260 g','mass 12 g').replace('material "7075-T6"','material "PA12"',1).replace('  made by machine then "knit cover"\n  or made by cast then "knit cover", material "6061-T6"','  made by print(process: "SLS")')
cut(N,'body_off','x','rect(400, 400, center: [0, 1120])',166,400); cut(N,'round','x',f'rect(300, 400, center: [0, 1120]) - {circ(42.1,EC)}',100,170,'팔 안쪽 둥근 면. 모터를 넣는 구멍을 막습니다'); cut(N,'can_room','x',circ(40.8,EC),159.2,170)
add3(N,'tabs','x','rect(28, 14, center: [1, 1162.8])',158,160.1); cut(N,'can_room_b','x',circ(41,EC),159.2,170); csunk(N,'tab_holes',[(158,a,b) for a,b in TAB],(-1,0,0),3.4,6.4,4)
sset('set_ecov','모터 뚜껑 나사 2개','ISO 10642 M3x8 10.9, 2 pcs',[('csk',3,8,math.hypot(a-1,b-1121),math.degrees(math.atan2(b-1121,-(a-1))),0) for a,b in TAB])
tail(N,'  frame screws = place(origin: [158, 1, 1121], z: [-1, 0, 0], x: [0, -1, 0])')
USES.append('  use elbow_cover_l = part("elbow_motor_cover.part")\n  use elbow_cover_r = part("elbow_motor_cover.part", mirror: yz)\n  use set_ecov_l = part("set_ecov.part")\n  use set_ecov_r = part("set_ecov.part", mirror: xz)\n  use m_ml = part("motor_m.part", turn: 14.4 deg)\n  use m_mr = part("motor_m.part", turn: 75.6 deg)')
for sd in('left','right'): s_=sd[0]; fixj(f'{sd}_elbow_cover_fit',f'upper_arm_{s_}.elbow_axis',f'elbow_cover_{s_}.elbow_axis'); fixj(f'{sd}_elbow_cover_screws',f'elbow_cover_{s_}.screws',f'set_ecov_{s_}.seat'); MFIT.append((f'set_ecov_{s_}',f'upper_arm_{s_}'))
# the two elbow motors leave the row of eleven
t=g(A); t=t.replace('use m_m = part("motor_m.part", copies: 11)','use m_m = part("motor_m.part", copies: 9)').replace('m_m[4].seat','m_ml.seat').replace('m_m[9].seat','m_mr.seat'); 
REN={5:4,6:5,7:6,8:7,10:8}
ren=lambda t:re.sub(r'm_m\[(\d+)\]',lambda m:f'm_m[{REN.get(int(m.group(1)),int(m.group(1)))}]',t)
P[A]=ren(t); JN=[ren(x) for x in JN]; FSETS['m']=[(a,ren(b),c) for a,b,c in FSETS['m']]; 
# crank bolts: only where the rods never pass
for n_ in('elbow_crank.part','knee_crank.part'):
    for k in(3,4): t=g(n_); t,c=re.subn(rf'  sketch bolt_{k}_plan .*\n  bolt_{k} = .*\n','',t); assert c==1; P[n_]=t
    r(n_,'  // 출력 볼트 네 개','  // why: 연결봉이 지나가지 않는 쪽에만 볼트 두 개를 둡니다. 토크는 맞춤 핀이 받습니다\n  // 출력 볼트 두 개')
N='elbow_crank.part'
for k in(1,2,3):
    t=g(N); t=re.sub(rf'(sketch dowel_{k}_plan [^\n]*circle\(r: )2\.0',r'\g<1>1.5',t); t=t.replace(f'dowel_{k}_plan on yz(226.6)',f'dowel_{k}_plan on yz({227.05 if k==3 else 227.6})').replace(f'dowel_{k} = cut(dowel_{k}_plan, depth: 3.0)',f'dowel_{k} = cut(dowel_{k}_plan, depth: {3.45 if k==3 else 4.0})'); P[N]=t
outframe(N,'out',(223.5,1,1121),(1,0,0),el)
def crankset(name,sg): sset(name,'팔꿈치 크랭크 볼트 2개와 핀 3개','ISO 4762 M4x14 12.9, 2 pcs + ISO 8734 3x9 pins, 3 pcs',[('cap',4,14,20,sg*36.9,4.5),('cap',4,14,20,sg*351.9,4.5)]+[('pin',3,L_,20,sg*a,t_) for a,L_,t_ in((59.4,10,3.9),(149.4,8,2.2),(329.4,9,3.2))])
crankset('set_ecrank_l',1); crankset('set_ecrank_r',-1); body('set_ec_l','set_ecrank_l'); body('set_ec_r','set_ecrank_r')
fixj('left_elbow_crank_bolts','elbow_crank_l.out','set_ec_l.seat'); fixj('right_elbow_crank_bolts','elbow_crank_r.out','set_ec_r.seat'); MFIT+=[('set_ec_l','m_ml'),('set_ec_r','m_mr')]
# knee crank bolts, and the output hub of the knee motor turned to meet them
N='l_carrier2.part'; r(N,'dowels = hole(hub.top, at: ring(center: [0, 0], d: 58, count: 4)','dowels = hole(hub.top, at: ring(center: [0, 0], d: 58, count: 4, start: 15.9 deg)'); r(N,'count: 8, start: 22.5 deg), thread: "M6"','count: 8, start: 38.4 deg), thread: "M6"')
r(N,'  // 무릎 아래쪽 링크가 붙는 출력 허브','  // why: 허브의 구멍을 멈춤 돌기에서 15.9도 돌려, 크랭크를 끼우면 멈춤이 무릎 0~120도 바로 밖에 옵니다\n  // 무릎 아래쪽 링크가 붙는 출력 허브')
N='knee_crank.part'; outframe(N,'out',(50.9,3,655),(-1,0,0),(0,-1,0))
sset('set_kcrank','무릎 크랭크 볼트 2개와 핀 4개','ISO 4762 M6x14 12.9, 2 pcs + ISO 8734 5x10 pins, 4 pcs',[('cap',6,14,29,128.4,5.5),('cap',6,14,29,173.4,5.5)]+[('pin',5,10,29,15.9+90*k,3.3 if k in(1,2) else 2.6) for k in range(4)])
USES.append('  use set_kc_l = part("set_kcrank.part")\n  use set_kc_r = part("set_kcrank.part", mirror: yz)')
for sd in('left','right'): fixj(f'{sd}_knee_crank_bolts',f'knee_crank_{sd[0]}.out',f'set_kc_{sd[0]}.seat'); MFIT.append((f'set_kc_{sd[0]}',f'l_carrier_{sd[0]}'))
# ---- neck: XS in a flanged can, post to the head
N='torso.part'
NA=[20,65,115,160,205,250,290,335]; q=[(34*math.cos(math.radians(a)),34*math.sin(math.radians(a))) for a in NA]
cut(N,'neck_taps','z',dots(1.65,q),1340,1352.1,'목 모터 통을 잡는 M4 나사 구멍')
N='neck_can.part'; P[N]=f'partdown 2\npart "목 모터 통" {{\n  material {AL}\n  color "{DK}"\n  made by turn then machine then coat\n  // 목 모터를 아래에서 끼워 위 턱에 M2.5 여섯 개로 조이고, 통째로 가슴 위에 M4 여덟 개로 답니다\n  frame neck = place(origin: [0, 0, 1380], z: [0, 0, 1], x: [0, -1, 0])\n}}\n'
add3(N,'can','z',circ(27.2),1352,1371.3); add3(N,'flange','z',circ(38.5),1352.1,1356); cut(N,'bore','z',circ(24.6),1350,1369); cut(N,'out_way','z',circ(15),1368,1372)
cut(N,'cable','z','rect(15.2, 14, center: [0, 24])',1350,1365.8); tapped(N,'motor_screws','can.top',ringp((0,0),41.8,6,ang0(0,Z,(-1,0,0),15,'z')),d=2.8,cs=5.2)
cut(N,'bolt_holes','z',dots(2.15,q),1350,1358)
r('torso.part','origin: [0, 0, 1342]','origin: [0, 0, 1342]',2)
sset('set_can','목 통 볼트 8개','ISO 4762 M4x12 10.9, 8 pcs',[('cap',4,12,34,a,0) for a in NA]); body('neck_can','neck_can'); body('set_can','set_can'); fixj('neck_can_fit','torso.neck','neck_can.neck'); JN.append('  joint neck_can_bolts = fixed(torso.neck, set_can.seat, same_way: true, offset_a: place(origin: [0, 0, -24], z: [0, 0, 1], x: [0, 1, 0]))'); MFIT.append(('set_can','torso'))
mount('neck_yaw','m_xs[0]','x',2.3)
cut('neck.part','can_room','z',f'{circ(28)}',1340,1372.5); cut('neck.part','flange_room','z',circ(39.5),1340,1361,'목 모터 통과 볼트 자리'); cut('neck.part','post_room','z',circ(17.5),1365,1480,'머리 기둥이 도는 자리'); cut('neck.part','top_room','z',circ(60),1461.5,1480)
N='neck_hub.part'; P[N]=f'partdown 2\npart "목 출력 꼭지" {{\n  material {ST}\n  color "#8C9196"\n  made by turn then machine\n  // 목 모터 출력면에 M2.5 여섯 개로 붙습니다. 머리 기둥이 위에서 씌워지고 가로 볼트 두 개가 둘을 묶습니다\n  frame neck_axis = place(origin: [0, 0, 1380], z: [0, 0, 1], x: [0, -1, 0])\n}}\n'
add3(N,'disc','z',circ(13.9),1369,1373); add3(N,'stub','z',circ(10),1372,1396); cut(N,'cable_way','z',circ(4.2),1368,1400)
hp=[(7.3*math.cos(math.radians(60*k+30)),7.3*math.sin(math.radians(60*k+30))) for k in range(6)]; cut(N,'heads','z',dots(2.5,hp),1371.4,1400,'볼트 머리 자리'); cut(N,'holes','z',dots(1.4,hp),1368,1372)
for i,z_ in enumerate((1381,1390)): cut(N,f'cross_{i}','x',circ(1.65,(0,z_)),-20,20)
N='neck_post.part'; P[N]=f'partdown 2\npart "머리 기둥" {{\n  material {AL}\n  color "{DK}"\n  made by turn then machine then coat\n  // 머리 바닥에 M4 여섯 개로 먼저 달고, 머리째 목 출력 꼭지에 씌웁니다\n  frame neck_axis = place(origin: [0, 0, 1380], z: [0, 0, 1], x: [0, -1, 0])\n}}\n'
add3(N,'tube','z',circ(15),1373.4,1470); add3(N,'top','z',circ(40),1467,1471.9); cut(N,'socket','z',circ(10.05),1370,1398); cut(N,'hollow','z',circ(11.5),1400,1475)
hq=[(33*math.cos(math.radians(60*k+30)),33*math.sin(math.radians(60*k+30))) for k in range(6)]; cut(N,'top_holes','z',dots(2.2,hq),1465,1475); cut('head_b.part','post_taps','z',dots(1.65,hq),1471,1484,'머리 기둥을 잡는 M4 나사 구멍')
for i,z_ in enumerate((1381,1390)): cut(N,f'cross_{i}','x',circ(2.1,(0,z_)),-20,20)
sset('set_nout','목 출력 나사 6개','ISO 4762 M2.5x8 12.9, 6 pcs',[('cap',2.5,8,7.3,60*k,0) for k in range(6)])
sset('set_ntop','머리 기둥 볼트 6개','ISO 4762 M4x14 10.9, 6 pcs',[('cap',4,14,33,60*k,0) for k in range(6)])
P['set_ncross.part']='partdown 2\npart "목 가로 볼트 2개" {\n  material "alloy steel" (density: 0.00785 g/mm3, modulus: 205000 MPa, yield: 1080 MPa)\n  color "#5C6066"\n  mass 5 g\n  bought\n  designation "ISO 4762 M4x25 10.9 with lock nut, 2 pcs"\n  sketch a_plan on yz(-14.8) { outline = circle(r: 2, center: [0, 1381]) + circle(r: 2, center: [0, 1390]) }\n  a = extrude(a_plan, 29.6)\n  frame neck_axis = place(origin: [0, 0, 1380], z: [0, 0, 1], x: [0, -1, 0])\n}\n'
for u in('neck_hub','neck_post','set_nout','set_ntop','set_ncross'): body(u,u)
fixj('neck_hub_fit','head.neck_axis','neck_hub.neck_axis'); fixj('neck_post_fit','head.neck_axis','neck_post.neck_axis'); fixj('neck_cross_bolts','head.neck_axis','set_ncross.neck_axis')
fixj('neck_out_bolts','head.neck_axis','set_nout.seat',(0,0,-8.6)); JN.append('  joint neck_top_bolts = fixed(head.neck_axis, set_ntop.seat, same_way: true, offset_a: place(origin: [0, 0, 87], z: [0, 0, 1], x: [1, 0, 0]))'); P['set_ntop.part']=P['set_ntop.part'].replace('frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])','frame seat = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])')
MFIT+=[('set_nout','m_xs'),('set_ntop','head'),('set_ncross','neck_hub')]
r('motor_xs.part','count: 6, start: 30 deg), d: 2.10','count: 6, start: 30 deg + turn), d: 2.10'); t=g('motor_xs.part'); i=t.index('\n  // ',t.index('designation')); P['motor_xs.part']=t[:i]+'\n  param turn = 0 deg in -180..180 deg "출력면이 돌아간 각도"'+t[i:]
# ---- plugs that keep the outside as it was
def plugs(name,src,use_,joint,title,ax,shape,a0,a1,mass):
    """soft plugs: the original outside surface, only where the wrench holes come out"""
    t=open(SRC+src+'.txt').read(); t=re.sub(r'part "[^"]*"',f'part "{title}"',t,1); t=re.sub(r'  material [^\n]*\n','  material "TPU" (density: 0.0012 g/mm3)\n',t,1); t=re.sub(r'  mass [^\n]*\n',f'  mass {mass} g\n',t,1)
    i=t.index('  made by'); j=t.index('  //',i); t=t[:i]+'  made by print, material "TPU" (density: 0.0012 g/mm3)\n'+t[j:]; N=name+'.part'; P[N]=t
    lo,hi={'x':(-20,220),'y':(-150,150),'z':(0,1500)}[ax]
    if a0>lo: cut(N,'keep_a',ax,'rect(1200, 1200, center: [92, 700])',lo,a0)
    if a1<hi: cut(N,'keep_b',ax,'rect(1200, 1200, center: [92, 700])',a1,hi)
    cut(N,'keep_round',ax,f'rect(1200, 1200, center: [92, 700]) - {shape}',max(a0,lo)-1,min(a1,hi)+1,'렌치 구멍을 막는 부드러운 마개')
    USES.append(f'  use {use_}_l = part("{name}.part")\n  use {use_}_r = part("{name}.part", mirror: yz)')
    for sd in('left','right'): fixj(f'{sd}_{use_}_fit',f'{joint[0]}_{sd[0]}.{joint[1]}',f'{use_}_{sd[0]}.{joint[1]}')
p=pts((0,3,655),kz,kx,63,[60*k for k in range(6)],'x'); plugs('thigh_plugs','thigh.part','thigh_plugs',('thigh','yaw'),'허벅지 렌치 구멍 마개','x',dots(5.3,p),100,220,3)
p=pts((92,0,830),rz,rx,20,RC,'y'); plugs('hip_plugs','hip_cup.part','hip_plugs',('hip_cup','roll'),'고관절 렌치 구멍 마개','y',dots(3.7,p),-150,-50,2)
