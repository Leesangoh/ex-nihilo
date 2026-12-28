"""wrist drive (yaw XS + two hollow screw motors W). Reads the copy from before this job, writes parts + assembly.
python3 mk8.py mini  -> WORK/cad-wr/project (left forearm only)     python3 mk8.py full -> WORK/cad-5931/project
All new turning parts use the forearm axis as x=0,y=0 and robot heights for z. Horn side = robot front (-y), cables = back (+y)."""
import sys,os,math,shutil
sys.path.insert(0,'WORK/wmotor')
SRC='WORK/cad-5931-before-wrist/project/'; MODE=sys.argv[1] if len(sys.argv)>1 else 'mini'
DST={'mini':'WORK/cad-wr/project/','full':'WORK/cad-5931/project/'}[MODE]
P={}
f=lambda v:f'{round(v,3):g}'
AL='material "7075-T6"\n  color "#8E9399"'; ST='material "4340 steel" (density: 0.00785 g/mm3, modulus: 205000 MPa, yield: 1080 MPa)\n  color "#8C9196"'; TI='material "Ti-6Al-4V" (density: 0.00443 g/mm3)\n  color "#6E7278"'
OF='  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, -1, 0])'
def part(name,title,head,body,frames=OF): P[name+'.part']=f'partdown 2\npart "{title}" {{\n  {head}\n{body.strip(chr(10))}\n{frames}\n}}\n'
class B:
    def __init__(s): s.t=[]; s.n=0
    def note(s,x): s.t.append('  // '+x); return s
    def ex(s,n,z0,z1,expr): s.t.append(f'  sketch {n}_plan on xy({f(z0)}) {{ outline = {expr} }}\n  {n} = extrude({n}_plan, {f(z1-z0)})'); return s
    def cut(s,n,z0,z1,expr): s.t.append(f'  sketch {n}_plan on xy({f(z1)}) {{ outline = {expr} }}\n  {n} = cut({n}_plan, depth: {f(z1-z0)})'); return s
    def exx(s,n,x0,x1,expr): s.t.append(f'  sketch {n}_plan on yz({f(x0)}) {{ outline = {expr} }}\n  {n} = extrude({n}_plan, {f(x1-x0)})'); return s
    def cutx(s,n,x0,x1,expr): s.t.append(f'  sketch {n}_plan on yz({f(x1)}) {{ outline = {expr} }}\n  {n} = cut({n}_plan, depth: {f(x1-x0)})'); return s
    def pl(s,n,o,z,x,L,expr,cut=False):
        pp=lambda v:'['+', '.join(f(i) for i in v)+']'
        if cut: s.t.append(f'  sketch {n}_plan on place(origin: {pp(o)}, z: {pp([-i for i in z])}, x: {pp(x)}) {{ outline = {expr} }}\n  {n} = cut({n}_plan, depth: {f(L)})')
        else: s.t.append(f'  sketch {n}_plan on place(origin: {pp(o)}, z: {pp(z)}, x: {pp(x)}) {{ outline = {expr} }}\n  {n} = extrude({n}_plan, {f(L)})')
        return s
    def raw(s,x): s.t.append(x.strip('\n')); return s
    def __str__(s): return '\n'.join(s.t)
C=lambda r,x=0,y=0:f'circle(r: {f(r)}, center: [{f(x)}, {f(y)}])'
R=lambda x0,x1,y0,y1:f'rect({f(x1-x0)}, {f(y1-y0)}, center: [{f((x0+x1)/2)}, {f((y0+y1)/2)}])'
PG=lambda pts:'polygon(['+', '.join(f'[{f(a)}, {f(b)}]' for a,b in pts)+'])'
mir=lambda pts:[(-a,b) for a,b in pts]
def ring(r,rad,a0,n): return ' + '.join(C(r,rad*math.cos(math.radians(a0+360/n*k)),rad*math.sin(math.radians(a0+360/n*k))) for k in range(n))
two=lambda e:e(1)+' + '+e(-1)
# ------------------------------------------------ numbers
from w_final import K,z0,LR,A_,H_
c=12.7;b=K.b;ZW=770.;PV=ZW+z0                      # pivot of the rod in the piston, all joints at 0
WZ=871.;WL=51.5                                    # motor W bottom face and length
Bm=[(6.3,12.7),(-6.3,12.7),(0,-5.6)]                 # the three long screws
OP=[(7.3,-8.6),(12.6,-9.2),(14.8,-6.7),(14.8,6.7),(10.7,6.7),(10.7,1.7),(7.4,1.3)]   # way of rod and eye
# ------------------------------------------------ ring that carries XS
r=B().note('XS를 아래에서 볼트로 잡고, 아래팔 벽에서 들어오는 나사 6개로 고정되는 고리').ex('ring',926.3,931.8,C(25.7)+' - '+C(15.4))
r.cut('xs_holes',926.3,931.8,ring(1.35,20.9,45,6)).cut('xs_heads',926.3,929.0,ring(2.4,20.9,45,6)).cut('pin_holes',926.3,931.8,ring(1.0,18.7,-30,2))
for k in range(6):
    a=math.radians(60*k); u=(math.cos(a),math.sin(a)); r.pl(f'wall_tap_{k}',(u[0]*25.8,u[1]*25.8,929.05),(-u[0],-u[1],0),(0,0,1),5.8,C(1.25),True)
part('wr_ring','손목 회전 모터 받침 고리',AL+'\n  made by turn then machine',str(r))
# ------------------------------------------------ carrier
wc=lambda rr:two(lambda s:C(rr,s*c))
r=B().note('XS 출력에 볼트로 붙어 함께 도는 틀. 나사 모터 두 개가 양옆에서 들어갑니다')
r.ex('top',922.6,925.8,C(25.3)).ex('hub',925.6,931.8,C(14.3)).ex('floor',866,871,C(25.3))
for s,n in((1,'back'),(-1,'front')): r.ex('post_'+n,870.8,922.8,f'({R(-11.5,11.5,min(s*5.6,s*14.2),max(s*5.6,s*14.2))}) - ({wc(12.75)})')
r.cut('centre',922.6,931.8,C(4.0)).cut('xs_bolts',922.6,931.8,ring(1.35,7.3,30,6)).cut('xs_bolt_heads',922.6,925.4,ring(2.4,7.3,30,6))
r.note('피스톤이 올라오는 구멍과 모터 볼트').cut('piston_way',866,871,wc(6.65)+' + '+two(lambda s:R(s*c-1.75,s*c+1.75,-9.1,0)))
wb=[(s*c+q*7.071,t*7.071) for s in(1,-1) for q in(1,-1) for t in(1,-1)]
r.cut('w_bolts',866,871,' + '.join(C(1.35,*q) for q in wb)).cut('w_heads',866,868.6,' + '.join(C(2.4,*q) for q in wb))
r.cut('long_taps',866,870.5,' + '.join(C(1.25,*q) for q in Bm)).cut('dowels',866,869.5,C(1.5,5.4,7.6)+' + '+C(1.5,-5.4,7.6))
r.cut('cable_way',866,871,R(-8,8,14.6,26)).cut('board_taps',874,874.1,C(.1,0,-30)) if 0 else r.cut('cable_way',866,871,R(-8,8,14.6,26))
r.note('XS 볼트를 조이는 공구 자리').cut('key_room',903,922.6,R(-12,12,-9.9,9.9))
r.note('구동 기판을 잡는 나사 자리')
for z in(877,909): r.pl(f'board_tap_{z}',(0,-14.2,z),(0,1,0),(1,0,0),5,C(.8),True)
part('wr_carrier','손목 도는 틀',AL+'\n  made by machine',str(r))
# ------------------------------------------------ guide housing A
r=B().note('피스톤 두 개를 곧게 안내하는 통. 아래 턱이 베어링 안쪽 고리에 들어갑니다')
r.ex('spigot',821.55,828,C(17.48)).ex('low',826.5,834,C(21.5)).ex('high',861.5,866,C(21.5))
r.ex('mid',833.8,861.7,f'({two(lambda s:C(8.8,s*c))} + {two(lambda s:C(3.4,s*6.3,12.7))} + {R(-9,9,-9,9.5)} + {PG([(-9.7,9),(9.7,9),(9.7,12.7),(-9.7,12.7)])}) & {R(-21.5,21.5,-9,20)}')
r.cut('bores',827.8,866,two(lambda s:C(6.55,s*c))).cut('rod_ways',821.55,828,PG(OP)+' + '+PG(mir(OP)))
r.cut('long_holes',821.55,866,' + '.join(C(1.6,*q) for q in Bm)).cut('dowels',862,866,C(1.5,5.4,7.6)+' + '+C(1.5,-5.4,7.6))
r.note('피스톤의 멈춤 핀이 오르내리는 홈. 피스톤이 돌지 않게 합니다').cut('key_ways',841.6,866,two(lambda s:R(s*c-1.55,s*c+1.55,-22,-4)))
r.note('손 전선이 지나는 길').cut('cable_way',821.55,866,C(3.75,0,10.9)).cut('cable_open',861.5,866,R(-3.75,3.75,10.9,22)).cut('light',821.55,861.7,C(3.2,0,2.2)).cut('cable_mid',833.8,861.7,R(-3.75,3.75,10.9,22))
for s in(1,-1):
    for z in(838.5,858.5): r.pl(f'board_tap_{"a" if s>0 else "b"}_{int(z)}',(s*4.3,-9,z),(0,1,0),(1,0,0),3.5,C(.65),True)
r.cut('pin_b',821.55,825.5,C(1.5,0,-14.2))
part('wr_guide','손목 피스톤 안내 통',AL+'\n  made by machine then "hard anodize"',str(r))
# ------------------------------------------------ piston, screw, keys, pins, rod
r=B().note('나사 모터의 나사봉과 연결봉을 잇는 피스톤. 원점은 연결봉이 도는 점').ex('body',-5.5,13,C(6.5))
r.cut('fork',-5.5,5.9,R(-2.7,2.7,-7,7)).cut('screw_seat',6.9,13,C(2.5))
r.pl('pin_hole',(-7,0,0),(1,0,0),(0,1,0),14,C(2),True).pl('key_hole',(0,-7,9.8),(0,1,0),(1,0,0),11.2,C(1.5),True)
part('wr_piston','손목 피스톤',ST+'\n  made by turn then machine then coat',str(r))
r=B().note('볼 나사 6x1. 돌지 않고 위아래로만 움직입니다. 아래 끝은 피스톤에 꽂혀 핀으로 잠깁니다').ex('thread',13,51.2,C(2.95)).ex('end_',6.9,13.1,C(2.45))
r.pl('key_hole',(0,-3,9.8),(0,1,0),(1,0,0),6,C(1.5),True)
part('w_screw','손목 나사봉 6x1',ST.replace('4340 steel','100Cr6 bearing steel').replace('1080','1700')+'\n  made by grind then heat_treat',str(r))
part('wr_key','피스톤 멈춤 핀',ST+'\n  made by turn',str(B().note('나사봉을 피스톤에 잠그고, 안내 통의 홈에 걸려 회전을 막습니다. 머리 쪽에 위치 자석이 들어 있습니다').pl('pin',(0,-8.7,9.8),(0,1,0),(1,0,0),12.8,C(1.47))))
part('wr_pin4','연결봉 위쪽 핀 4',ST+'\n  made by grind',str(B().pl('pin',(-6.1,0,0),(1,0,0),(0,1,0),12.2,C(1.98))))
def ball(name,title,des,bore,D,w,g):
    e=math.sqrt((D/2)**2-(w/2)**2)
    part(name,title,f'material "304 stainless"\n  color "#B9BEC4"\n  mass {g} g\n  bought\n  designation "{des}"',f'''  sketch half_plan on yz {{ half = path([{f(bore/2)}, {f(-w/2)}], line([{f(e)}, {f(-w/2)}]), arc([{f(e)}, {f(w/2)}], through: [{f(D/2)}, 0]), line([{f(bore/2)}, {f(w/2)}])) }}
  ball = revolve(half_plan, axis: y, at: 0)''','  frame o = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])\n  frame up = place(origin: [0, 0, 0], z: [0, 0, 1], x: [0, -1, 0])')
def ball2(name,title,des,bore,D,w,g):     # axis along x, drawn as a revolve about x
    e=math.sqrt((D/2)**2-(w/2)**2)
    part(name,title,f'material "304 stainless"\n  color "#B9BEC4"\n  mass {g} g\n  bought\n  designation "{des}"',f'''  sketch half_plan on xy {{ half = path([{f(-w/2)}, {f(bore/2)}], line([{f(-w/2)}, {f(e)}]), arc([{f(w/2)}, {f(e)}], through: [0, {f(D/2)}]), line([{f(w/2)}, {f(bore/2)}])) }}
  ball = revolve(half_plan, axis: x, at: 0)''')
ball2('wr_ball7','둥근 베어링 속 공 7','spherical plain bearing ball 4 x 7 x 5, PTFE lined',4,7,5,0.7)
ball2('wr_ball10','둥근 베어링 속 공 10, 구멍 5','spherical plain bearing ball 5 x 10 x 6, PTFE lined',5,10,6,1.9)
# rod: drawn standing, upper eye at (0,0,0), lower eye at (dx,dy,-dz) of the zero pose, seen from the +x side piston
import numpy as np
dlo=np.array([b-c,-A_,-(PV-ZW-H_)]); n=dlo/np.linalg.norm(dlo)
r=B().note('연결봉. 두 눈에 둥근 베어링이 눌려 들어갑니다. 길이 %.1f mm'%LR)
px=np.array([1,0,0])-n*n[0]; px/=np.linalg.norm(px)
r.pl('eye_top',(-1.5,0,0),(1,0,0),(0,1,0),3,C(5.2)).pl('eye_low',(dlo[0]-1.5,dlo[1],dlo[2]),(1,0,0),(0,1,0),3,C(6.3))
r.pl('neck_top',tuple(n*3.9),tuple(n),tuple(px),6.2,R(-1.5,1.5,-3,3)).pl('shank',tuple(n*8.5),tuple(n),tuple(px),LR-8.5-7.6,C(2.2)).pl('neck_low',tuple(n*(LR-9.5)),tuple(n),tuple(px),4.6,R(-1.5,1.5,-3,3))
for nm,o,D in(('cup_top',(0,0,0),7),('cup_low',dlo,10)):
    r.raw(f'  sketch {nm}_plan on place(origin: [{f(o[0])}, {f(o[1])}, {f(o[2])}], z: [0, 0, 1], x: [1, 0, 0]) {{ half = path([0, {f(-D/2)}], arc([0, {f(D/2)}], through: [{f(D/2)}, 0])) }}\n  {nm} = cut({nm}_plan, axis: y, at: 0)')
part('wr_rod','손목 연결봉',ST+'\n  made by machine then heat_treat',str(r))
# ------------------------------------------------ thin bearing 6707
part('ball_35','얇은 볼 베어링 35','material "4340 steel" (density: 0.00785 g/mm3, modulus: 205000 MPa, yield: 1080 MPa)\n  color "#B9BEC4"\n  mass 17 g\n  bought\n  designation "6707, 35 x 44 x 5"',str(B().note('rough: 구름알은 한 덩어리 고리로 그렸습니다').ex('outer',821.5,826.5,C(22)+' - '+C(20.55)).ex('inner',821.5,826.5,C(18.95)+' - '+C(17.5)).ex('balls',822.5,825.5,C(20.6)+' - '+C(18.9))))
# ------------------------------------------------ cuff B with the two arms
old=open(SRC+'wrist_sleeve.part.txt').read(); i=old.index('  let body_s'); j=old.index('  // 손목 공 자리'); skin=old[i:j].replace('[200 + ','[').replace('body_s = [799, 790, 779, 765]','body_s = [799, 790, 779, 765]')
hem=old[old.index('  // 앞뒤는 높고'):old.index('  // 액추에이터 두 개를')].replace('yz(240)','yz(40)')
r=B().note('손목 커프와 손목 앞뒤 축을 잡는 두 팔을 한 덩어리로').raw(skin)
r.cut('room',764,799.5,C(19.4)).raw(hem)
r.ex('neck',796.5,821.45,C(19.6)+' - '+C(16.4)).ex('flange',815.3,821.45,C(19.6)).ex('land',796.5,799,C(21.4)+' - '+C(16.4))
for s,nm in((1,'a'),(-1,'b')):
    x0,x1=(8.3,16) if s>0 else (-16,-8.3); y0,y1=(8.3,12.3) if s>0 else (-12.3,-8.3); w0,w1=(8.3,17.6) if s>0 else (-17.6,-8.3)
    r.exx('arm_'+nm,y0,y1,f'{C(3.6,0,770)} + {PG([(0,766.4),(3.4,766.4),(9.3,775.4),(9.3,781),(1.4,781),(1.4,779.5),(-0.6,775.6),(-3,772)])}')
    r.exx('stem_'+nm,x0,x1,PG([(1.4,779),(9.3,779),(9.3,816),(1.4,816)])).exx('root_'+nm,w0,w1,PG([(1.4,798),(8.2,798),(8.2,816),(1.4,816)]))
r.cut('rod_ways',815.3,821.45,PG(OP)+' + '+PG(mir(OP))).cut('long_holes',815.3,821.45,' + '.join(C(1.6,*q) for q in Bm)).cut('head_way',799,815.3,' + '.join(C(2.85,*q) for q in Bm[:2]))
r.cut('cable_way',815.3,821.45,C(3.75,0,10.9)).cut('pin_a',817.5,821.45,C(1.5,0,-14.2))
r.note('앞뒤 축 핀을 눌러 끼우는 구멍')
r.cutx('axle_a',7.7,16.1,C(2.5,0,770)).cutx('axle_b',-16.1,-7.7,C(2.5,0,770))
FR=[l for l in old.split('\n') if l.startswith('  frame') and 'motor' not in l]
part('wrist_sleeve','손목 커프',TI.replace('#6E7278','#383B3F')+'\n  made by machine then coat',str(r),'\n'.join(FR).replace('[200,','[0,')+'\n'+OF)
# ------------------------------------------------ cross, bushes, axle pins
old=open(SRC+'wrist_ball.part.txt').read(); FR=[l for l in old.split('\n') if l.startswith('  frame')]
r=B().note('손목 앞뒤 축과 좌우 축이 만나는 십자. 네 구멍에 미끄럼 부시가 들어갑니다')
r.exx('along_x',-7.4,7.4,C(4.4,0,770)).pl('along_y',(0,-7.4,770),(0,1,0),(1,0,0),14.8,C(4.7))
r.cutx('bore_x1',4.2,7.4,C(3.5,0,770)).cutx('bore_x2',-7.4,-4.2,C(3.5,0,770)).pl('way_y',(0,-7.5,770),(0,1,0),(1,0,0),15,C(2.6),True)
r.pl('bore_y1',(0,4.2,770),(0,1,0),(1,0,0),3.3,C(3.5),True).pl('bore_y2',(0,-7.5,770),(0,1,0),(1,0,0),3.3,C(3.5),True)
part('wrist_ball','손목 십자축',ST+'\n  made by machine then heat_treat',str(r),'\n'.join(FR).replace('[200,','[0,')+'\n'+OF)
r=B()
r.pl('bx1',(4.25,0,770),(1,0,0),(0,1,0),3.1,C(3.5)+' - '+C(2.5)).pl('bx2',(-7.35,0,770),(1,0,0),(0,1,0),3.1,C(3.5)+' - '+C(2.5)).pl('by1',(0,4.25,770),(0,1,0),(1,0,0),3.1,C(3.5)+' - '+C(2.5)).pl('by2',(0,-7.35,770),(0,1,0),(1,0,0),3.1,C(3.5)+' - '+C(2.5))
part('wr_bush5','미끄럼 부시 5 네 개','material "304 stainless"\n  color "#C9A46A"\n  mass 1.8 g\n  bought\n  designation "PTFE lined plain bush 5 x 7, cut to 3.1 mm, 4 pcs"',str(r))
def flat(o,z,x,L,nm): return r.pl(nm,o,z,x,L,C(2.48))
r=B().note('앞뒤 축 핀 두 개. 바깥은 머리가, 안쪽은 멈춤 고리(DIN 6799-4)가 막아서 빠지지 않습니다')
for s,nm in((1,'a'),(-1,'b')):
    X=lambda a,b:(a,b) if s>0 else (-b,-a)
    r.exx('pin_'+nm,*X(4.3,12.4),C(2.48,0,770)).exx('head_'+nm,*X(12.32,13.2),C(3.5,0,770)).exx('clip_'+nm,*X(7.55,8.15),C(4,0,770))
part('wr_axle_x','손목 앞뒤 축 핀',ST+'\n  made by grind then heat_treat',str(r))
# ------------------------------------------------ hub on the hand (hand axes: z toward the fingers, y = -robot y)
old=open(SRC+'hand_wrist_ball.part.txt').read(); FR=[l for l in old.split('\n') if l.startswith('  frame')]
hx=3.1; hz=-H_; hy=A_; MT=[(11.24,11.24),(-11.24,11.24),(-11.24,-11.24),(11.24,-11.24)]
yz=lambda pts:PG(pts)
r=B().note('손을 손목 십자축에 매다는 받침. 앞쪽 뿔을 연결봉 두 개가 밀고 당깁니다')
r.exx('horn',-hx,hx,C(4.2,hy,hz)+' + '+yz([(7.6,-3.6),(hy,hz-4.2),(hy+4.2,hz),(hy+3.4,3.5),(13.6,7.2),(7.6,7.2)]))
r.pl('ear_front',(0,7.6,0),(0,1,0),(1,0,0),1.8,f'{C(4.5)} + {R(-3.1,3.1,-7.2,0)}').pl('ear_back',(0,-12.4,0),(0,1,0),(1,0,0),4.8,f'{C(4.6)} + {R(-4.6,4.6,-7.2,0)}')
pads=' + '.join(C(3.2,*q) for q in MT)
bars=PG([(-3.1,16.6),(3.1,16.6),(12.4,14.7),(12.4,7.7),(4.6,7.2),(4.6,-7.4),(12.4,-9),(12.4,-14.7),(4,-14.4),(-4,-14.4),(-12.4,-14.7),(-12.4,-9),(-4.6,-7.4),(-4.6,7.2),(-12.4,7.7),(-12.4,14.7)])
r.ex('base_plate',6.9,10.6,bars+' + '+pads)
r.note('십자가 기울 때 지나는 자리').cut('cross_room',5,8.4,R(-9,9,-6,6))
r.note('십자축 핀, 연결봉 핀, 손 나사 자리').pl('axle_front',(0,7.5,0),(0,1,0),(1,0,0),1.9,C(2.5),True).pl('axle_back',(0,-12.5,0),(0,1,0),(1,0,0),5,C(2.5),True).pl('plug_way',(0,-12.5,0),(0,1,0),(1,0,0),1.9,C(2.85),True)
r.cutx('horn_pin',-4,4,C(2.5,hy,hz)).cut('taps',6.9,10.6,' + '.join(C(1.05,*q) for q in MT))
part('hand_wrist_ball','손목 손 쪽 받침',ST.replace('#8C9196','#6E7278')+'\n  made by machine then coat',str(r),'\n'.join(FR)+'\n'+OF)
r=B().note('좌우 축 핀. 뒤에서 끼우고 나사 마개로 막습니다').pl('pin',(0,-10.55,0),(0,1,0),(1,0,0),19.9,C(2.48)).pl('plug',(0,-12.35,0),(0,1,0),(1,0,0),1.75,C(2.8))
part('wr_axle_y','손목 좌우 축 핀',ST+'\n  made by grind then heat_treat',str(r))
r=B().note('연결봉 핀. 양 끝을 멈춤 고리로 막고, 뿔과 공 사이에 고리를 둡니다').exx('pin',-14.4,14.4,C(2.48,hy,hz)).cutx('groove_a',13.2,13.8,C(4,hy,hz)+' - '+C(2,hy,hz)).cutx('groove_b',-13.8,-13.2,C(4,hy,hz)+' - '+C(2,hy,hz))
part('wr_horn_pin','손목 연결봉 핀 5',ST+'\n  made by grind then heat_treat',str(r))
r=B()
for s,nm in((1,'a'),(-1,'b')):
    a,bb=sorted((s*3.15,s*5.25)); r.exx('spacer_'+nm,a,bb,C(2.78,hy,hz)+' - '+C(2.52,hy,hz)); a,bb=sorted((s*11.35,s*13.18)); r.exx('spacer2_'+nm,a,bb,C(2.78,hy,hz)+' - '+C(2.52,hy,hz)); a,bb=sorted((s*13.22,s*13.78)); r.exx('clip_'+nm,a,bb,C(4,hy,hz)+' - '+C(2.02,hy,hz))
part('wr_horn_rings','연결봉 핀 고리',ST.replace('#8C9196','#5C6066')+'\n  mass 0.8 g\n  bought\n  designation "spacer 5 x 5.8 x 2, 4 pcs + E-clip DIN 6799-4, 2 pcs"',str(r))
# ------------------------------------------------ gaiter
r=B().note('손목 주름천. 커프 아랫단과 손 사이를 덮고, 손목이 움직이면 접힙니다')
S=[792,786,778,770,764,759.6]; X=[20.9,21,21.3,21.5,21.4,21.2]; Fy=[22.3,22.8,22.9,22.9,22,21]; By=[21.8,21.4,20.9,20.6,20.8,21]
T=[11.25*k for k in range(33)]
def shell(n,d): return f'''  let {n}_s = [{", ".join(f(v) for v in S)}]
  let {n}_w = [{", ".join(f(v-d) for v in X)}]
  let {n}_f = [{", ".join(f(v-d) for v in Fy)}]
  let {n}_b = [{", ".join(f(v-d) for v in By)}]
  let {n}_t = [{", ".join(f(v) for v in T)}]
  let {n}_curves = plot(i, from: 0, to: 5, count: 6, at: plot(j, from: 0, to: 32, count: 33, at: [{n}_w[i] * cos({n}_t[j] * 1 deg), max(0, sin({n}_t[j] * 1 deg)) * {n}_b[i] + min(0, sin({n}_t[j] * 1 deg)) * {n}_f[i], {n}_s[i]]))'''
r.raw(shell('out',0)+'\n  out = sew([out_curves])').raw(shell('inn',.7).replace(f(S[0])+',','793,').replace(', '+f(S[-1])+']',', 759]')+'\n  inn = cut(sew: [inn_curves])')
r.raw('  // 커프 밑단을 따라 자릅니다\n  sketch hem_plan on yz(240) { outline = path([-50, 830], line([-50, 796.7]), spline([[-23, 789.7], [-11, 778.7], [0, 774.1], [11, 778.7], [23, 789.7], [50, 796.7]]), line([50, 830])) }\n  hem = cut(hem_plan, depth: 480)')
part('wrist_knit','손목 주름천','material "TPU" (density: 0.0012 g/mm3)\n  color "#2B2D30"\n  mass 3 g\n  made by injection_mold then "knit cover"\n  or made by print, material "TPU" (density: 0.0012 g/mm3)',str(r))
# ------------------------------------------------ motor W as one body (inside is in its own design)
r=B().note('why: 속 부품은 손목 모터 설계에 따로 있고, 여기서는 바깥 모양과 무게만 씁니다').ex('can',0,WL,C(12.5)).cut('floor_bore',0,3.5,C(8)).cut('bore',3.4,49,C(3.3))
r.cut('mount',0,3.5,' + '.join(C(1.05,q*7.071,t*7.071) for q in(1,-1) for t in(1,-1))).pl('plug',(2.95,-11,45),(0,0,1),(.966,.259,0),5,R(-3,3,-3.6,0))
import json; WM=json.load(open('WORK/wmotor/mass.json'))['motor_no_screw'] if os.path.exists('WORK/wmotor/mass.json') else 95
part('motor_w','손목 나사 모터 W',f'material "7075-T6"\n  color "#5E6368"\n  mass {WM} g\n  bought\n  designation "손목 나사 모터 W"',str(r))
# ------------------------------------------------ boards
r=B().note('나사 모터 두 개의 구동 회로 기판. 틀의 앞 기둥에 나사 두 개로 붙습니다').pl('pcb',(0,-15.8,872.5),(0,1,0),(1,0,0),1.4,PG([(-15.5,0),(15.5,0),(15.5,-41.5),(-15.5,-41.5)]))
r.pl('parts_front',(0,-18.3,876),(0,1,0),(1,0,0),2.6,' + '.join(R(x-3,x+3,-z-6,-z) for x in(-8,0,8) for z in(5,14,23)))
for z in(877,909): r.pl(f'hole_{z}',(0,-19,z),(0,1,0),(1,0,0),6,C(1.0),True)
part('wr_board','손목 구동 기판','material "FR4 board" (density: 0.0019 g/mm3)\n  color "#2e6b4f"\n  mass 7 g\n  bought\n  designation "2-axis FOC drive board, 31 x 41.5 mm, 100 V parts (to be designed)"',str(r))
r=B().note('피스톤 위치를 읽는 센서 기판. 멈춤 핀이 빠지는 것도 막습니다').pl('pcb',(0,-10.3,834.5),(0,1,0),(1,0,0),1.2,PG([(-16.5,0),(16.5,0),(16.5,-26.5),(-16.5,-26.5)]))
r.pl('chips',(0,-11.4,837),(0,1,0),(1,0,0),1.2,' + '.join(R(s*c-1.5,s*c+1.5,-z-3,-z) for s in(1,-1) for z in(1,10,19)))
for s in(1,-1):
    for z in(838.5,858.5): r.pl(f'hole_{"a" if s>0 else "b"}{int(z)}',(s*4.3,-12,z),(0,1,0),(1,0,0),4,C(.85),True)
part('wr_sense','피스톤 위치 센서 기판','material "FR4 board" (density: 0.0019 g/mm3)\n  color "#2e6b4f"\n  mass 2 g\n  bought\n  designation "linear Hall board, 33 x 26.5 mm (to be designed)"',str(r))
# ------------------------------------------------ fasteners
import itertools
def rod_(r_,o,z,x,items,k): pass
class S_:
    def __init__(s): s.r=B(); s.k=0; s.m=0
    def add(s,o,z,L,d,hd,hh,csk=False):
        """o: seat under the head (or head top for csk), z: direction out of the head"""
        z=np.array(z,float); z/=np.linalg.norm(z); x=np.array([0,0,1.]) if abs(z[2])<.5 else np.array([1.,0,0]); o=np.array(o,float)
        s.r.pl(f'shank_{s.k}',tuple(o-z*L),tuple(z),tuple(x),L+(.05 if hd else 0),C(d/2))
        if hd: s.r.pl(f'head_{s.k}',tuple(o),tuple(z),tuple(x),hh,C(hd/2))
        s.k+=1; s.m+=7.85e-3*math.pi/4*(d*d*L+(hd*hd*hh if hd else 0))
    def done(s,name,title,des): part(name,title,f'material "alloy steel" (density: 0.00785 g/mm3, modulus: 205000 MPa, yield: 1080 MPa)\n  color "#5C6066"\n  mass {round(s.m,1)} g\n  bought\n  designation "{des}"',str(s.r))
pol=lambda rad,a:(rad*math.cos(math.radians(a)),rad*math.sin(math.radians(a)))
s=S_(); [s.add((*pol(20.9,45+60*k),929.0),(0,0,-1),8,2.5,4.5,2.5) for k in range(6)]; [s.add((*pol(18.7,-30+180*k),926.6),(0,0,-1),12,2,0,0) for k in range(2)]
s.done('set_wr_xs','손목 회전 모터 볼트','ISO 4762 M2.5x8 12.9, 6 pcs + pin 2x12, 2 pcs')
s=S_(); [s.add((*pol(30.3,60*k),929.05),(*pol(1,60*k),0),10,3,5.5,2.5) for k in range(6)]; s.done('set_wr_wall','아래팔 벽 나사','ISO 7380 type low head M3x10 10.9, 6 pcs')
s=S_(); [s.add((*pol(7.3,30+60*k),925.4),(0,0,-1),12,2.5,4.5,2.5) for k in range(6)]; [s.add((*q,868.6),(0,0,-1),6,2.5,4.5,2.5) for q in wb]; [s.add((q,7.6,862.1),(0,0,-1),7.3,3,0,0) for q in(5.4,-5.4)]; [s.add((0,-15.8,z),(0,-1,0),6,1.6,3,.9) for z in(877,909)]; [s.add((a*4.3,-10.3,z),(0,-1,0),4.5,1.4,2.4,.8) for a in(1,-1) for z in(838.5,858.5)]
s.done('set_wr_w','손목 도는 틀의 볼트','ISO 4762 M2.5x12 12.9, 6 pcs + M2.5x6 12.9, 8 pcs + pin 3x7, 2 pcs + M1.6x6, 2 pcs + M1.4x4.5, 4 pcs')
s=S_(); [s.add((*q,815.3),(0,0,-1),55,3,5.5,3) for q in Bm]; s.add((0,-14.2,817.6),(0,0,-1),7.8,3,0,0)
s.done('set_wr_long','손목 긴 볼트','ISO 4762 M3x55 12.9, 3 pcs + pin 3x8')
# plugs over the wall screws, flush with the forearm
def skin(a,z=929.05):
    S_=[950,922];W_=[38.27,35.92];F_=[35.6,35.6];B_=[37.47,35.4];X_=[1.0,.73]; k=(950-z)/28; L_=lambda q:q[0]+(q[1]-q[0])*k; c_,s_=math.cos,math.sin
    def P_(t): return X_[0]+(X_[1]-X_[0])*k+(L_(W_)-1.6)*c_(t)*(1+.1*s_(t)**2),(max(0,s_(t))*(L_(B_)-1.6)+min(0,s_(t))*(L_(F_)-1.6))*(1+.1*c_(t)**2)
    t_=min(np.linspace(0,2*math.pi,7201),key=lambda q:abs((math.atan2(*P_(q)[::-1])-a+math.pi)%(2*math.pi)-math.pi)); return math.hypot(*P_(t_))
r=B().note('아래팔 벽 나사 구멍을 겉면과 나란히 막는 마개')
for k in range(6):
    a=math.radians(60*k); u=(math.cos(a),math.sin(a)); R_=skin(a)-.45; h_=min(1.6,R_-32.9); assert h_>.5,(k,R_); r.pl(f'plug_{k}',(u[0]*(R_-h_),u[1]*(R_-h_),929.05),(u[0],u[1],0),(0,0,1),h_,C(2.95))
part('wr_plugs','아래팔 나사 마개','material "TPU" (density: 0.0012 g/mm3)\n  color "#383B3F"\n  made by injection_mold\n  or made by print, material "TPU" (density: 0.0012 g/mm3)',str(r))
# ------------------------------------------------ forearm
fa=open(SRC+'forearm.part.txt').read(); i=fa.index('  // 손목 액추에이터 세 개의 자리'); j=fa.index('  frame elbow_axis = ')
r=B()
D_=lambda e:e
def FC(r_,x=0,y=0): return C(r_,200+x,y)
r.note('손목 구동부가 위에서 들어가는 자리. 위쪽은 도는 틀, 아래쪽은 피스톤 통').cut('drive_room',865.4,987,FC(25.8)).cut('guide_room',827,865.5,FC(22.1)).cut('bearing_room',821.4,827.1,FC(22)).cut('lip',797,821.5,FC(20.4))
r.note('회전 모터의 전선 턱과 손목으로 가는 전선 길').cut('cable_top',936,987,R(192.4,207.6,0,27.4)).cut('cable_run',897,936.1,R(194,206,0,30))
r.note('손목이 돌 때 전선 고리가 구르는 방').cut('loop_room',898,917,FC(28.4))
for k in range(6):
    a=math.radians(60*k); u=(math.cos(a),math.sin(a)); r.pl(f'wall_{k}',(200+u[0]*24,u[1]*24,929.05),(u[0],u[1],0),(0,0,1),20,C(1.6),True).pl(f'wall_head_{k}',(200+u[0]*30.3,u[1]*30.3,929.05),(u[0],u[1],0),(0,0,1),14,C(3),True)
fr=fa[j:]; fr=fr[:fr.index('  frame wrist_bearing')]
fr+='''  frame wrist_drive = place(origin: [200, 0, 0], z: [0, 0, 1], x: [0, -1, 0])
  frame motor = place(origin: [200, 0, 958.8], z: [0, 0, -1], x: [1, 0, 0])
  frame motor_r = place(origin: [200, 0, 958.8], z: [0, 0, -1], x: [-1, 0, 0])
}
'''
P['forearm.part']=(fa[:i]+str(r)+'\n'+fr).replace('made by machine then "knit cover"','made by machine then coat').replace('made by cast then "knit cover"','made by cast then coat').replace('  // 아래팔 천 겉면','  // 아래팔 뼈대. 겉에는 얇은 니트 천을 씌웁니다')
# ------------------------------------------------ assembly
def place(o):   # frame o has x along -y: write the offset in its axes
    return f'offset_a: place(origin: [{f(-o[1])}, {f(o[0])}, {f(o[2])}], z: [0, 0, 1], x: [1, 0, 0])'
def lines(S,k):
    """S side letter, k side index. fixed joints of the drive"""
    side={'l':'left','r':'right'}[S]; mr=lambda x:x
    U=[];J=[]
    def fx(n,a,bn,o=None): J.append(f'  joint {side}_{n} = fixed({a}, {bn}, same_way: true{", "+o if o else ""})')
    fo,cu=f'forearm_{S}.wrist_drive',f'wrist_sleeve_{S}.o'
    fx('wrist_yaw_bearing',fo,f'ball_35[{k}].o'); fx('wrist_xs_ring',fo,f'wr_ring[{k}].o'); fx('wrist_wall_screws',fo,f'set_wr_wall[{k}].o'); fx('wrist_wall_plugs',fo,f'wr_plugs[{k}].o')
    fx('wrist_yaw_motor',f'forearm_{S}.motor'+('_r' if S=='r' else ''),(f'm_xs_{S}.seat' if MODE=='full' else 'm_xs[1].seat'))
    fx('wrist_xs_bolts',fo,f'set_wr_xs[{k}].o')
    for q in('wr_carrier','wr_guide','wr_board','wr_sense','set_wr_w','set_wr_long','wrist_knit'): fx(q,cu,f'{q}[{k}].o')
    for m,sx in enumerate((1,-1)):
        q=2*k+m; fx(f'wrist_motor_{m}',cu,f'motor_w_{"m" if sx<0 else "p"}[{k}].o',place((sx*c,0,WZ)))
        for nm in('wr_piston','w_screw','wr_key','wr_pin4','wr_ball7'): fx(f'{nm}_{m}',cu,f'{nm}[{q}].o',place((sx*c,0,PV)))
        fx(f'wr_rod_{m}',cu,f'wr_rod_{"m" if sx<0 else "p"}[{k}].o',place((sx*c,0,PV)))
        fx(f'wr_ball10_{m}',f'hand_ball_{S}.o',f'wr_ball10[{q}].o',place((sx*b,hy,hz)))
    for q in('wr_bush5','wr_axle_x'): fx(q,f'wrist_ball_{S}.o',f'{q}[{k}].o')
    for q in('wr_axle_y','wr_horn_pin','wr_horn_rings'): fx(q,f'hand_ball_{S}.o',f'{q}[{k}].o')
    return J
def uses(n):
    o=['  // 손목 구동: 회전은 XS, 앞뒤와 좌우는 속 빈 나사 모터 W 두 개가 연결봉으로 밀고 당깁니다']
    for q,m in(('ball_35',1),('wr_ring',1),('wr_carrier',1),('wr_guide',1),('wr_board',1),('wr_sense',1),('set_wr_w',1),('set_wr_xs',1),('set_wr_wall',1),('wr_plugs',1),('set_wr_long',1),('wrist_knit',1),('wr_piston',2),('w_screw',2),('wr_key',2),('wr_pin4',2),('wr_ball7',2),('wr_ball10',2),('wr_bush5',1),('wr_axle_x',1),('wr_axle_y',1),('wr_horn_pin',1),('wr_horn_rings',1)):
        o.append(f'  use {q} = part("{q}.part", copies: {m*n})')
    o+=[f'  use wr_rod_p = part("wr_rod.part", copies: {n})',f'  use wr_rod_m = part("wr_rod.part", copies: {n}, mirror: yz)',f'  use motor_w_p = part("motor_w.part", copies: {n})',f'  use motor_w_m = part("motor_w.part", copies: {n}, mirror: yz)']; return o
sys.path.insert(0,'WORK/cadgen'); import wrloop,re
wrloop.frames(P,f,dlo,b,hy,hz)
def full():
    a=open(SRC+'main.asm.txt').read()
    def r(x,y,k=1):
        nonlocal a; assert a.count(x)==k,(x,a.count(x)); a=a.replace(x,y)
    r('part("motor_xs.part", copies: 7)','part("motor_xs.part")\n  // why: 출력면 볼트 구멍이 지금 돌아가 있는 손목 각도와 맞게 그립니다\n  use m_xs_l = part("motor_xs.part", turn: -74 deg)\n  use m_xs_r = part("motor_xs.part", turn: 74 deg)')
    r('m_xs[0].seat','m_xs.seat',a.count('m_xs[0].seat'))
    a=re.sub(r'  use ball_25 = [^\n]*\n','',a)
    a=re.sub(r'(?:  //[^\n]*\n)?  joint (left|right)_wrist_(yaw_bearing|yaw_motor|pitch_motor|side_motor) = [^\n]*\n','',a)
    assert 'm_xs[3]' not in a and 'ball_25' not in a,[l for l in a.split('\n') if 'm_xs[' in l or 'ball_25' in l]
    k=a.index('  // 무릎을 조금 굽힌 만큼'); a=a[:k]+'\n'.join(uses(2))+'\n'+a[k:]
    J='\n'.join(lines('l',0)+lines('r',1)); J=wrloop.loops(wrloop.loops(J,'l',0),'r',1)
    a=a.rstrip(); assert a.endswith('}'); return a[:-1].rstrip()+'\n  // 손목 구동. 피스톤이 오르내리면 연결봉이 손을 밀고 당깁니다\n'+J+'\n}\n'
if __name__=='__main__':
    os.makedirs(DST,exist_ok=True)
    if MODE=='mini':
        for n in('manifest.txt','motor_xs.part.txt','forearm_plate.part.txt','hand_wrist_frame.part.txt','elbow_lever.part.txt','design.json'): shutil.copy(SRC+n,DST+n)
        open(DST+'main.asm.txt','w').write('partdown 2\nassembly "손목" {\n  use forearm_l = part("forearm.part")\n  use forearm_plate_l = part("forearm_plate.part")\n  use elbow_lever_l = part("elbow_lever.part")\n  use wrist_sleeve_l = part("wrist_sleeve.part")\n  use wrist_ball_l = part("wrist_ball.part")\n  use hand_ball_l = part("hand_wrist_ball.part")\n  use wrist_frame_l = part("hand_wrist_frame.part")\n  use m_xs = part("motor_xs.part", copies: 2)\n'+'\n'.join(uses(1))+'''
  joint cover = fixed(forearm_l.elbow_axis, forearm_plate_l.elbow_axis, same_way: true)
  joint lever = fixed(forearm_l.elbow_axis, elbow_lever_l.elbow_axis, same_way: true)
  joint left_wrist_yaw = revolute(forearm_l.wrist_yaw, wrist_sleeve_l.wrist_yaw, same_way: true, limit: -90..90 deg, at: 0 deg)
  joint left_wrist_pitch = revolute(wrist_sleeve_l.wrist, wrist_ball_l.wrist, same_way: true, limit: -60..60 deg, at: 0 deg)
  joint left_wrist_side = revolute(wrist_ball_l.wrist_side, hand_ball_l.side, same_way: true, limit: -35..35 deg, at: 0 deg)
  joint left_frame = fixed(hand_ball_l.base, wrist_frame_l.base, same_way: true)
'''+wrloop.loops('\n'.join(lines('l',0)))+'\n}\n')
        P['hand_wrist_ball.part']=P['hand_wrist_ball.part'].rstrip()[:-1]+'  frame side = place(origin: [0, 0, 0], z: [0, 1, 0], x: [0, 0, -1])\n}\n'
    if MODE=='full':
        P['main.asm']=full()
        t=open(SRC+'elbow_crank.part.txt').read(); o_='material "4340 steel" (density: 0.00785 g/mm3, modulus: 205000 MPa, yield: 1080 MPa)'; assert o_ in t
        P['elbow_crank.part']=t.replace(o_,'material "18Ni300 maraging steel" (density: 0.008 g/mm3, modulus: 190000 MPa, yield: 1600 MPa)')
        if os.path.exists(DST+'ball_25.part.txt'): os.remove(DST+'ball_25.part.txt')
    for n,t in P.items(): open(DST+n+'.txt','w').write(t)
    print('wrote',len(P),'parts to',DST)
