"""buildable version: takes the files of the look version (cad-5931-before-mounts) and writes the changed parts and assembly. Run: python3 mk7.py [step]"""
import re,os,shutil,sys
SRC='WORK/cad-5931-before-mounts/project/'; DST='WORK/cad-5931/project/'
P={}
def g(n):
    if n not in P: P[n]=open(SRC+n+'.txt').read()
    return P[n]
def r(n,a,b,k=1):
    t=g(n); assert t.count(a)==k,(n,t.count(a),a[:90]); P[n]=t.replace(a,b)
def add(n,s,before='  frame '):
    """new features go in front of the first frame line"""
    t=g(n); i=t.index(before); P[n]=t[:i]+s.strip('\n')+'\n'+t[i:]
def tail(n,s):
    t=g(n).rstrip(); assert t.endswith('}'); P[n]=t[:-1].rstrip()+'\n'+s.strip('\n')+'\n}\n'
A='main.asm'
def use(s): r(A,'  // 무릎을 조금 굽힌 만큼',s.strip('\n')+'\n  // 무릎을 조금 굽힌 만큼')
def join(s): tail(A,s)
def write():
    for n,t in P.items(): open(DST+n+'.txt','w').write(t)
    print('wrote',sorted(P))
# ---- 1. knee gearbox: the stops of the right side are the mirror image
r(A,'  use l_front = part("l_front.part", copies: 2)','  // why: 앞통과 출력 캐리어에 회전 멈춤이 있어서 오른쪽은 거울상이어야 무릎이 0~120도로 굽습니다\n  use l_front_l = part("l_front.part")\n  use l_front_r = part("l_front.part", mirror: yz)')
r(A,'  use l_carrier2 = part("l_carrier2.part", copies: 2)','  use l_carrier_l = part("l_carrier2.part")\n  use l_carrier_r = part("l_carrier2.part", mirror: yz)')
r(A,'l_front[0].o','l_front_l.o'); r(A,'l_front[1].o','l_front_r.o'); r(A,'l_carrier2[0].o','l_carrier_l.o'); r(A,'l_carrier2[1].o','l_carrier_r.o')
STEP=float(sys.argv[1]) if len(sys.argv)>1 else 99

# ---- 2. rods held on their pins: end cap with a keyed hub in the pin, one countersunk screw
def cap(name,title,R,hr,flat,t,hub,sr,ch):
    P[name+".part"]=f"""partdown 2
part "{title}" {{
  material "4340 steel" (density: 0.00785 g/mm3, modulus: 205000 MPa, yield: 1080 MPa)
  color "#8C9196"
  made by turn then machine then coat
  // 연결봉 눈과 부시가 핀에서 빠지지 않게 끝을 막는 뚜껑. 봉에 닿는 면은 PTFE로 코팅합니다
  sketch disc_plan on xy(0) {{ outline = circle(r: {R}) }}
  disc = extrude(disc_plan, {t})
  // why: 한쪽이 평평한 턱이 핀 끝 홈에 물려서, 봉이 돌며 문질러도 뚜껑과 나사가 같이 풀리지 않습니다
  sketch hub_plan on xy(-{hub}) {{ outline = circle(r: {hr}) & rect({2*hr}, {2*hr}, center: [{-hr+flat}, 0]) }}
  hub = extrude(hub_plan, {hub+0.2})
  hole_a = hole(disc.top, at: [0, 0], d: {sr}, countersink_d: {ch})
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}
"""
cap('rod_cap_16','무릎 핀 뚜껑',11.5,5.5,4.5,1.3,1.2,4.3,8.6)
cap('rod_cap_12','팔꿈치 핀 뚜껑',8.4,4,3.3,1.3,0.8,3.2,6.4)
import math
def hexa(af): return [[round(af/math.sqrt(3)*math.cos(math.radians(60*k)),3),round(af/math.sqrt(3)*math.sin(math.radians(60*k)),3)] for k in range(6)]
def screw(name,title,des,d,L,hd,hh,sock,csk,g,h0=0):
    """head top at z 0, thread goes to -z"""
    if csk: prof=f'[[0, 0], [{hd/2}, 0], [{hd/2}, -0.2], [{d/2}, {-hh}], [{d/2}, {-L}], [0, {-L}]]'
    else: prof=f'[[0, {hh}], [{hd/2}, {hh}], [{hd/2}, 0], [{d/2}, 0], [{d/2}, {-L}], [0, {-L}]]'
    top=0 if csk else hh
    P[name+".part"]=f"""partdown 2
part "{title}" {{
  material "alloy steel" (density: 0.00785 g/mm3, modulus: 205000 MPa, yield: 940 MPa)
  color "#5C6066"
  mass {g} g
  bought
  designation "{des}"
  sketch half_plan on xz {{ half = polygon({prof}) }}
  body = revolve(half_plan, axis: y, at: 0)
  sketch key_plan on xy({top}) {{ key = polygon({hexa(sock)}) }}
  key = cut(key_plan, depth: {round(hh*.5,2)})
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}
"""
screw('csk_m4x12','접시머리 M4x12','ISO 10642 M4x12 10.9, thread lock',4,12,8,2.3,2.5,True,1.2)
screw('csk_m3x8','접시머리 M3x8','ISO 10642 M3x8 10.9, thread lock',3,8,6,1.7,2,True,0.5)

def pinend(n,s,cy,cz,out,rr,x0,L,cut_,hub,hr,flat,tap,dep):
    """pin end (plane x0 for a pin that points to -x, x0+L for +x) shortened by cut_, keyed recess, tapped hole"""
    old=f'sketch pin_{s}_plan on yz({x0}) {{ outline = circle(r: {rr}, center: [{cy}, {cz}]) }}\n  pin_{s} = extrude(pin_{s}_plan, {L})'
    X=round(x0+cut_,3) if out<0 else x0; new=old.replace(f'yz({x0})',f'yz({X})').replace(f', {L})',f', {round(L-cut_,3)})'); r(n,old,new)
    face='start' if out<0 else 'end'; e=X if out<0 else round(x0+L-cut_,3)
    add(n,f"""  // 핀 끝: 뚜껑의 턱이 물리는 홈과 {tap} 나사 구멍
  sketch lock_{s}_plan on yz({round(e+hub,3) if out<0 else e}) {{ outline = circle(r: {hr+.05}, center: [{cy}, {cz}]) & rect({2*hr+.2}, {2*hr+.2}, center: [{round(cy-hr+flat+.05,3)}, {cz}]) }}
  lock_{s} = cut(lock_{s}_plan, depth: {hub})
  lock_tap_{s} = hole(pin_{s}.{face}, at: [{-cy if out<0 else cy}, {cz}], thread: "{tap}", depth: {dep})""")
for s,(cy,cz) in {'a':('-8.922','676.404'),'b':('14.922','633.596')}.items(): pinend('knee_crank.part',s,float(cy),float(cz),-1,'8.0',34.5,11.9,1.3,1.2,5.5,4.5,'M4',13)
for s,(cy,cz) in {'a':('-11.922','481.404'),'b':('11.922','438.596')}.items(): pinend('knee_lever.part',s,float(cy),float(cz),-1,'7.5',49.0,11.9,1.3,1.2,5.5,4.5,'M4',13)
for s,(cy,cz) in {'a':('-7.645','1106.362'),'b':('9.645','1135.638')}.items(): pinend('elbow_crank.part',s,float(cy),float(cz),1,'6.0',227.0,10.6,1.3,0.8,4,3.3,'M3',9)
for s,(cy,cz) in {'a':('-8.645','1005.362'),'b':('8.645','1034.638')}.items(): pinend('elbow_lever.part',s,float(cy),float(cz),1,'6.0',217.1,10.9,1.3,0.8,4,3.3,'M3',9)
use('  // 연결봉이 핀에서 빠지지 않게 막는 뚜껑과 나사\n  use rod_cap_k = part("rod_cap_16.part", copies: 8)\n  use rod_cap_e = part("rod_cap_12.part", copies: 8)\n  use rod_screw_k = part("csk_m4x12.part", copies: 8)\n  use rod_screw_e = part("csk_m3x8.part", copies: 8)')
def off(x,y,z,zz=1,xx=(-1,0,0)): return f'offset_a: place(origin: [{x:g}, {y:g}, {z:g}], z: [0, 0, {zz}], x: [{xx[0]}, {xx[1]}, {xx[2]}])'
J_=[]
for S,side in(('l','left'),('r','right')):
    k0=0 if S=='l' else 4
    for i,(p,f) in enumerate((('crank','pin_top'),('crank','pin_top_b'),('lever','pin_low'),('lever','pin_low_b'))):
        # knee: free end is toward the body middle (-z of the pin frame). cap outer face -5.5, elbow: free end +z, outer face +5
        for w,base,zc,zz,z1 in(('knee','k',-4.2,-1,-5.5),('elbow','e',3.7,1,5.0)):
            J_.append(f'  joint {side}_{w}_cap_{i} = fixed({w}_{p}_{S}.{f}, rod_cap_{base}[{k0+i}].seat, same_way: true, {off(0,0,zc,zz)})')
            J_.append(f'  joint {side}_{w}_cap_screw_{i} = fixed({w}_{p}_{S}.{f}, rod_screw_{base}[{k0+i}].seat, same_way: true, {off(0,0,z1,zz)})')
join('  // 연결봉 뚜껑과 나사: 봉과 부시를 핀에 끼운 다음 막습니다\n'+'\n'.join(J_))
FIT=[]
for w,b in(('knee','k'),('elbow','e')):
    for p in('crank','lever'):
        for S in'lr': FIT.append((f'rod_screw_{b}',f'{w}_{p}_{S}'))
def fits():
    join('  // 나사산이 물린 곳\n'+'\n'.join(f'  fit thread_{i} = threaded({a}, {b})' for i,(a,b) in enumerate(FIT)))
exec(open('WORK/cadgen/m3.py').read()); exec(open('WORK/cadgen/m4.py').read()); exec(open('WORK/cadgen/m5.py').read()); DEL=[]
if not os.environ.get('NOANK'): exec(open('WORK/cadgen/m6.py').read())
exec(open('WORK/cadgen/m3b.py').read())
# weights: parts that are load-carrying and stress tested as drawn now weigh what the drawing weighs; the shin has new rooms and bosses
for n in('hip_cup','hip_link','shoulder_ball','shoulder_cap','arm_plate','arm_plate_back','arm_top','waist_cross','abdomen'): P[n+'.part'],k_=re.subn(r'^  mass [\d.]+ g\n','',P[n+'.part'],count=1,flags=re.M); assert k_==1,n
P['shin.part']=P['shin.part'].replace('mass 450 g','mass 900 g'); P['calf_cover.part']=P['calf_cover.part'].replace('mass 45 g','mass 87 g')
fits(); write()
for n in DEL: os.path.exists(DST+n+'.txt') and os.remove(DST+n+'.txt')
