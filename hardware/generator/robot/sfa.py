"""safety round, group A: wrist bolts, hip output bolts, foot plate, ball loading slots. Runs once on the 1f2e files (reads cad-5931-before-safety)."""
import re,os
S='WORK/cad-5931-before-safety/project/'; D='WORK/cad-5931/project/'; P={}
def g(n): 
    if n not in P: P[n]=open(S+n+'.part.txt').read()
    return P[n]
def r(n,a,b,k=1): t=g(n); assert t.count(a)==k,(n,a[:60],t.count(a)); P[n]=t.replace(a,b)
def add(n,txt):
    t=g(n).rstrip(); assert t.endswith('}'); P[n]=t[:-1].rstrip()+'\n'+txt.strip('\n')+'\n}\n'
# 7. wrist motor bolts one millimetre shorter
t=g('set_wr_w'); t=t.replace('M2.5x6 12.9, 8 pcs','M2.5x5 12.9, 8 pcs').replace('mass 10.4 g','mass 10.1 g')
for k in range(6,14):
    t=re.sub(rf'(shank_{k}_plan on place\(origin: \[[^,]+, [^,]+, )874\.6',r'\g<1>873.6',t); t=t.replace(f'shank_{k} = extrude(shank_{k}_plan, 6.05)',f'shank_{k} = extrude(shank_{k}_plan, 5.05)')
P['set_wr_w']=t; assert t.count('873.6')==8
# 12. four 4 mm dowels between the hip output bolts carry the torque, the bolts only clamp
import math
pins=[(24*math.cos(math.radians(a)),24*math.sin(math.radians(a))) for a in(36,108,252,324)]
r('set_f_hip','고관절 앞뒤 출력 볼트 6개','고관절 앞뒤 출력 볼트 6개와 핀 4개'); r('set_f_hip','ISO 4762 M5x14 12.9, 6 pcs','ISO 4762 M5x14 12.9, 6 pcs at 9.5 N m + ISO 8734 4x12 pins, 4 pcs'); r('set_f_hip','mass 24.3 g','mass 29.0 g')
i=g('set_f_hip').index('  frame seat'); t=P['set_f_hip']
P['set_f_hip']=t[:i]+'  // 최대 토크 210 N·m는 핀이 받습니다. 볼트는 누르기만 합니다\n  sketch pins_plan on xy(-7) { outline = '+' + '.join(f'circle(r: 1.98, center: [{x:.3f}, {y:.3f}])' for x,y in pins)+' }\n  pins = extrude(pins_plan, 12)\n'+t[i:]
add('hip_link','  // 출력 핀 네 개의 구멍. 모터 쪽 면에서 뚫습니다\n  sketch out_pins_plan on place(origin: [47.1, 0, 830], z: [-1, 0, 0], x: [0, 1, 0]) { outline = '+' + '.join(f'circle(r: 2, center: [{-x:.3f}, {-y:.3f}])' for x,y in pins)+' }\n  out_pins = cut(out_pins_plan, depth: 5.2)')
r('motor_f','  bore = hole(output.top','  link_pins = hole(output.top, at: ring(center: [0, 0], d: 48, count: 5, start: 36 deg + turn), d: 4, depth: 7.4)  // 토크를 받는 핀 자리\n  bore = hole(output.top')
# 5. foot plate: no window, 7.6 mm thick, narrower toward the toes
Z=12.4
r('foot_frame','rect(48, 133, center: [92, -38.5], corner: 12) - rect(20, 44, center: [92, -68], corner: 8)','round(polygon([[68, 25], [116, 25], [116, -42], [107.5, -105], [76.5, -105], [68, -42]]), 7)')
r('foot_frame','on xy(14) {',f'on xy({Z}) {{'); r('foot_frame','extrude(plate_plan, 6)','extrude(plate_plan, 7.6)'); r('foot_frame','  or made by cast, material "6061-T6"\n',''); r('foot_frame','mass 95 g','mass MASS g')
t=P['foot_frame']; t=re.sub(r'(post_bolts_\d_plan on place\(origin: \[\d+, -?\d+, )14\]',rf'\g<1>{Z}]',t).replace('[2.65, -7], [0, -7]','[2.65, -9], [0, -9]').replace('origin: [92, 0, 14]',f'origin: [92, 0, {Z}]'); assert t.count(f'{Z}]')==7; P['foot_frame']=t
r('foot','on xy(20.4) { outline = polygon([[67.5, -105.5]','on xy(20.4) { outline = polygon([[67.5, -105.5]')
t=g('set_foot').replace('M5x12','M5x14').replace('mass 17.3 g','mass 19.2 g').replace('[2.5, -12], [0, -12]','[2.5, -14], [0, -14]'); assert t.count('-14], [0, -14]')==6; P['set_foot']=t
# 6. ball loading slots: ball goes in turned 90 degrees, is turned back, and the pin through it keeps it there
def slot(n,k,o,normal,side,u,wu,wv,dep):
    """o ball centre, normal eye axis 'x|y|z', side +1/-1 open face, u load axis, ball width wu along u, ball size wv along the third axis"""
    ax='xyz'; v=(set(ax)-{normal,u}).pop(); i={a:ax.index(a) for a in ax}
    zdir=[0,0,0]; zdir[i[normal]]=side; xdir=[0,0,0]; xdir[i[u]]=1
    c=list(o); c[i[normal]]+=side*dep
    zc=[-q for q in zdir]
    # cut() goes against the plane's normal
    add(n,f'''  // 공을 90도 돌려 넣는 홈. 힘을 받는 위아래 자리는 깎이지 않습니다
  sketch {k}_slot_plan on place(origin: {c}, z: {zdir}, x: {xdir}) {{ outline = rect({wu+.1:g}, {wv+.06:g}) }}
  {k}_slot = cut({k}_slot_plan, depth: {dep:g})''')
slot('ank_link_p','a',(114,15,373.2),'z',1,'y',7.4,12,2.7); slot('ank_link_p','b',(111.4,-10,370.6),'x',-1,'y',7.4,12,2.7)
slot('ank_link_r','a',(92,-11,224),'z',1,'x',7.4,14,2.7); slot('ank_link_r','b',(76,-11,224),'y',-1,'x',6,10,2.4)
slot('ank_rod_p','low',(92,-24,90),'x',1,'z',9.4,13,2.9); slot('ank_rod_r','top',(97,0,204),'y',-1,'z',6,10,2.1)
slot('wr_rod','top',(0,0,0),'x',1,'z',5,7,1.6); slot('wr_rod','low',(-4.4,-12.951,-73.641),'x',1,'z',6,10,1.6)
C44='material "440C stainless" (density: 0.00775 g/mm3, modulus: 200000 MPa, yield: 1900 MPa)'
for n,des in(('sph_10','6 x 10 x 6'),('sph_12w','8 x 12 x 7.4'),('sph_13w','8 x 13 x 9.4, tilt 20 deg'),('sph_14','8 x 14 x 7.4, tilt 11 deg'),('wr_ball7','4 x 7 x 5'),('wr_ball10','5 x 10 x 6')):
    t=g(n); t=t.replace('material "304 stainless"',C44); t=re.sub(r'designation "[^"]*"',f'designation "loader slot spherical bearing ball {des}, 58 HRC, MoS2 dry film, greased"',t); P[n]=t
P['foot_frame']=P['foot_frame'].replace('mass MASS g','mass 120 g')
for n,t in P.items(): open(D+n+'.part.txt','w').write(t)
print(len(P),'parts')
# second pass: the slot takes a little wall, so the eyes grow by it
r('ank_link_p','eye_a_plan on xy(370.6) { outline = circle(r: 9.4','eye_a_plan on xy(370.6) { outline = circle(r: 9.9'); r('ank_link_p','eye_b_plan on yz(108.8) { outline = circle(r: 9.4','eye_b_plan on yz(108.8) { outline = circle(r: 9.75')
r('ank_rod_p','eye_low_plan on yz(89.2) { outline = circle(r: 9.7','eye_low_plan on yz(89.2) { outline = circle(r: 10.1')
for n in('ank_link_p','ank_rod_p'): open(D+n+'.part.txt','w').write(P[n])

r('wr_rod','eye_low_plan on place(origin: [-5.9, -12.951, -73.641], z: [1, 0, 0], x: [0, 1, 0]) { outline = circle(r: 6.3','eye_low_plan on place(origin: [-5.9, -12.951, -73.641], z: [1, 0, 0], x: [0, 1, 0]) { outline = circle(r: 7')
r('wr_rod','eye_top_plan on place(origin: [-1.5, 0, 0], z: [1, 0, 0], x: [0, 1, 0]) { outline = circle(r: 5.2','eye_top_plan on place(origin: [-1.5, 0, 0], z: [1, 0, 0], x: [0, 1, 0]) { outline = circle(r: 5.4')
open(D+'wr_rod.part.txt','w').write(P['wr_rod'])
