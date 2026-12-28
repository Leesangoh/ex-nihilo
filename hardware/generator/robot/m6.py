# ---- 4b. ankle: two upright motors, each turns a crank, a short link, a bell crank and a long rod
AX=92.0
def np_(name,title,mat,col,made,note,frames,mass=None):
    P[name+'.part']=f'partdown 2\npart "{title}" {{\n  material {mat}\n  color "{col}"\n'+(f'  mass {mass} g\n' if mass else '')+f'  {made}\n  // {note}\n'+'\n'.join(f'  frame {n} = place(origin: [{", ".join(_f(c) for c in o)}], z: [{", ".join(_f(c) for c in z)}], x: [{", ".join(_f(c) for c in x)}])' for n,o,z,x in frames)+'\n}\n'; return name+'.part'
MS='made by machine then heat_treat'; MA='made by machine then coat'; GR='#8C9196'
X_,Y_,Z_=(1,0,0),(0,1,0),(0,0,1); mY=(0,-1,0); mX=(-1,0,0)
def sphball(name,title,des,D,bore,W,g): 
    h=W/2; ri=math.sqrt((D/2)**2-h*h)
    P[name+'.part']=f'partdown 2\npart "{title}" {{\n  material "304 stainless"\n  color "{GR}"\n  mass {g} g\n  bought\n  designation "{des}"\n  sketch half_plan on xz {{ half = path([{bore/2}, {-h}], line([{_f(ri)}, {-h}]), arc([{_f(ri)}, {h}], through: [{D/2}, 0]), line([{bore/2}, {h}])) }}\n  ball = revolve(half_plan, axis: y, at: 0)\n  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}}\n'
sphball('sph_12w','둥근 베어링 속 공 12 굵은 축','spherical plain bearing ball 8 x 12 x 7.4, PTFE lined',12,8,7.4,4); sphball('sph_14','둥근 베어링 속 공 14','spherical plain bearing 8 x 14 x 7.4, PTFE lined, tilt 11 deg',14,8,7.4,6)
sphball('sph_10','둥근 베어링 속 공 10','spherical plain bearing ball 6 x 10 x 6, PTFE lined',10,6,6,2) if True else sphball('sph_12','둥근 베어링 속 공 12','spherical plain bearing 6 x 12 x 7.4, PTFE lined, tilt 13 deg',12,6,7.4,4)
sphball('sph_13w','둥근 베어링 속 공 13 넓은 것','rod end ball insert 8 x 13 x 9.4, PTFE lined seat, tilt 20 deg',13,8,9.4,5)
HP=370.6; HC=373.2; PV=(-10.0,392.6); LX=111.4; CPX=114.0; MY=15.0
# motors: pitch M up, roll S down
N='shin.part'; t=g(N)
for f in('pitch_pocket','roll_pocket','cable_3','cable_4','rod_way','ankle_room'): t,k_=re.subn(rf'  sketch {f}_plan .*\n  {f} = .*\n','',t); assert k_==1,f
t=t.replace('  // rough: 이 두 액추에이터에서 발목까지 잇는 봉은 그리지 않았습니다\n',''); P[N]=t
r(N,'frame pitch_motor = place(origin: [92.5, 9, 331.3]','frame pitch_motor = place(origin: [92, 15, 326]'); r(N,'frame pitch_motor_r = place(origin: [92.5, 9, 331.3]','frame pitch_motor_r = place(origin: [92, 15, 326]')
r(N,'frame roll_motor = place(origin: [92.3, 4, 269.6], z: [0, 0, 1], x: [-1, 0, 0])','frame roll_motor = place(origin: [92, 9, 264.5], z: [0, 0, -1], x: [1, 0, 0])'); r(N,'frame roll_motor_r = place(origin: [92.3, 4, 269.6], z: [0, 0, 1], x: [1, 0, 0])','frame roll_motor_r = place(origin: [92, 9, 264.5], z: [0, 0, -1], x: [-1, 0, 0])')
r(N,'frame ankle = ','frame bell_p = place(origin: [92, -10, 392.6], z: [1, 0, 0], x: [0, -1, 0])\n  frame bell_r = place(origin: [76, 0, 204], z: [0, -1, 0], x: [0, 0, 1])\n  frame ankle = ')

def calf(t):
    # the back of the calf 1 to 3 mm fuller, so that both motors and their covers fit under one smooth skin
    A={k:eval(re.search(rf'let core_{k} = (\[[^\n]*\])',t).group(1)) for k in 'swfbqx'}
    B={370:58.7,340:62.0,308:61.0,275:54.8,242:47.6,208:36.3}; b=[B.get(z,v) for z,v in zip(A['s'],A['b'])]
    i=A['s'].index(242)+1; u=(242-232)/34
    for k in 'wfqx': A[k].insert(i,round(A[k][i-1]*(1-u)+A[k][i]*u,3))
    b.insert(i,46.0); A['b']=b; A['s'].insert(i,232)
    for k in 'swfbqx': t=re.sub(rf'let core_{k} = \[[^\n]*\]',f'let core_{k} = {A[k]}',t)
    return t.replace('from: 0, to: 14, count: 15','from: 0, to: 15, count: 16')
P[N]=calf(g(N)); base_shin=g(N)
MC,SCN=(92,MY),(92,9); EI,EO=9.6,14.1
def shin_cuts(N):
    cut(N,'below','z','rect(200, 200, center: [92, 0])',30,104,'발목 아래쪽은 귀 두 개만 내려옵니다')
    for s_,x0,x1 in(('l',92-EO,92-EI),('r',92+EI,92+EO)): add3(N,f'ear_{s_}','x','polygon([[-11.5, 124], [-8.8, 90], [8.8, 90], [14, 124]]) + circle(r: 8.8, center: [0, 90])',x0,x1,'발목 앞뒤 축을 잡는 귀 두 개' if s_=='l' else '')
    add3(N,'bulkhead','z','rect(46, 42, center: [92, -2], corner: 8)',108,132,'귀를 잡아 주는 두꺼운 바닥')
    cut(N,'pitch_pocket','z',f'{circ(42.3,MC)} + rect(84.6, 80, center: [92, {MY+40}])',293.6,358,'발목 앞뒤 모터는 종아리 뒤에서 넣어 위쪽 판 밑에 겁니다')
    cut(N,'roll_pocket','z',f'{circ(33.3,SCN)} + rect(66.6, 80, center: [92, 48])',235.5,294)
    cut(N,'pitch_out','z',circ(32.5,MC),355,362); cut(N,'roll_out','z',circ(25.4,SCN),229.5,238)
    cut(N,'crank_room','z',circ(37.5,MC)+' + rect(75, 80, center: [92, 55])',361,374); cut(N,'crank_room_b','z','rect(44, 90, center: [107, 19])',361,382.4,'크랭크와 짧은 링크가 도는 자리')
    cut(N,'bell_room','x','polygon([[-21, 402.8], [-36, 380], [-36, 359.6], [24, 359.6], [24, 384], [0.5, 402.8]])',82.5,122.2,'벨크랭크가 움직이는 자리'); cut(N,'bell_top','x',circ(12.4,PV),82,102); cut(N,'bell_front','x','polygon([[-10, 402], [-14, 422], [-52, 422], [-52, 361], [-16, 361]])',80.6,103.4)
    cut(N,'front_rod_way','x','polygon([[-52, 402], [-52, 100], [-13, 100], [-12, 140], [-16.4, 186], [-20.8, 208], [-22, 214], [-22, 225], [-23, 227], [-22.8, 240], [-22.8, 354], [-26.4, 354.1], [-26.4, 364], [-23.4, 364.1], [-23.4, 402]])',84,100)
    cut(N,'front_rod_shell','x','polygon([[-52, 371], [-52, 143], [-13, 143], [-16.4, 186], [-20.8, 208], [-22, 214], [-22, 225], [-23, 227], [-22.8, 240], [-22.8, 354], [-25, 354.1], [-25, 364], [-23.4, 364.1], [-23.4, 371]])',92,108.4)
    cut(N,'front_rod_shell_b','x','polygon([[-52, 371], [-52, 220], [-22, 220], [-22, 225], [-23, 227], [-22.8, 240], [-22.8, 354], [-25, 354.1], [-25, 364], [-23.4, 364.1], [-23.4, 371]])',75.6,92)
    cut(N,'front_rod_wide','x','polygon([[-52, 402], [-52, 96], [-13, 96], [-12, 140], [-16.4, 186], [-20.8, 208], [-22, 214], [-22, 225], [-23, 227], [-22.8, 240], [-22.8, 354], [-26.4, 354.1], [-26.4, 364], [-23.4, 364.1], [-23.4, 402]])',80.6,103.4,'앞쪽 봉이 오르내리는 길. 위쪽은 흰 판이 덮습니다'); cut(N,'cheek_room','x',circ(29,(0,90)),80.6,103.4); cut(N,'tilt_room','y','polygon([[74, 94], [110, 94], [110, 116], [74, 116]])',-45,-15.5,'발을 앞뒤로 젖히고 옆으로 기울일 때 앞 갈래 자리')
    cut(N,'roll_room','z','polygon([[61.8, -14.5], [66, -20.4], [109, -20.4], [109, 9.6], [103, 13], [61.8, 13]])',216,232.7,'좌우 크랭크와 벨크랭크 자리'); cut(N,'roll_room_low','z','polygon([[61.8, -14.5], [64, -17.8], [84.2, -17.8], [84.2, -7.2], [104, -7.2], [104, 13], [61.8, 13]])',188,216.5); cut(N,'roll_room_mid','z','rect(28, 12, center: [76, -11.6])',203,217)
    cut(N,'roll_rod_way','y','polygon([[86.5, 232], [86.5, 190], [102, 126], [104, 104], [122, 104], [119.5, 125], [110, 200], [108, 232]])',-9.6,9.6,'좌우 봉이 오르내리는 길')
    cut(N,'journal','x',circ(7,(0,90)),70,115,'앞뒤 축 부시 자리')
    cut(N,'pivot_p','x',circ(6,PV),78,140,'벨크랭크 축 자리'); cut(N,'pivot_r','y',circ(4,(76,204)),-26.8,45); csunk(N,'pin_p_screw',[(69.4,PV[0],PV[1])],mX,4.3,8.2,12); cut(N,'plug_r','y',circ(4.25,(76,204)),19.1,45,'축을 막는 나사 M10 자리')
shin_cuts(N); handpar(N); right_hand('shin_r')
# rear cover: the calf skin behind the motors
cut(N,'calf_off','z','rect(200, 100, center: [92, 66])',235.5,358,'종아리 뒤쪽은 떼어 내는 뚜껑'); cut(N,'calf_off_b','z','rect(200, 100, center: [92, 74])',361,382.4)
cut(N,'cover_bridge','z','rect(18.6, 20, center: [92, 67.3])',357,362,'뚜껑 위아래를 잇는 자리'); cut(N,'cover_tongue','z','rect(22.6, 30, center: [92, 47.8])',219.8,236,'뚜껑 혀 자리'); cut(N,'cover_tap','y',circ(1.25,(92,225)),21,34,'뚜껑 나사 M3. 옆은 흰 판 밑으로 끼웁니다')
fz2=(0,0,1)
# screw heads: pitch from above, roll from below
cut(N,'pitch_face','z',circ(43,MC),360.8,364); tapped(N,'pitch_screws','pitch_face.floor',ringp(MC,75.8,6,ang0(0,fz2,(-1,0,0),15,'z'),True),d=4.3,cs=8.4)
SR=ang0(0,(0,0,-1),(1,0,0),15,'z')
add3(N,'roll_lip','z',f'({circ(33.6,SCN)} & rect(61.2, 120, center: [92, 0])) - {circ(25.4,SCN)}',232.7,235.5); cut(N,'lip_front','z','rect(33, 20, center: [92, -33.4])',232.6,235.6); tapped(N,'roll_screws','roll_lip.bottom',ringp(SCN,59.2,6,SR,True),d=3.4,cs=6.4)
mount('left_ankle_pitch','m_m[2]','m',2.8); mount('right_ankle_pitch','m_m[6]','m',2.8); mount('left_ankle_roll','m_s[2]','s',2.8); mount('right_ankle_roll','m_s[5]','s',2.8)
N='calf_cover.part'; P[N]=base_shin.replace('part "정강이"','part "종아리 뒤 뚜껑"').replace('mass 450 g','mass 45 g').replace('material "7075-T6"','material "PA12"',1).replace('  made by machine then "knit cover"\n  or made by cast then "knit cover", material "6061-T6"','  made by print(process: "SLS")')
P[N]=re.sub(r'  frame (?!knee_axis = )[^\n]*\n','',P[N])
cut(N,'front_off','y','rect(300, 600, center: [92, 300])',-80,16.1); cut(N,'front_off_b','y','rect(300, 60, center: [92, 390])',-80,24.3); cut(N,'low_off','z','(rect(300, 300, center: [92, 0]) - rect(22, 100, center: [92, 83]))',215,235.7); cut(N,'low_off_b','z','rect(300, 300, center: [92, 0])',0,220.1); cut(N,'top_off','z','rect(300, 300, center: [92, 0])',382,560)
cut(N,'ridge_low','z','rect(300, 100, center: [92, 83]) - rect(22, 100, center: [92, 83])',215,232.8)
cut(N,'tongue_in','y','rect(300, 33, center: [92, 216.3])',-80,32.9); cut(N,'pitch_pocket','z',circ(40.8,MC),292,349); cut(N,'pitch_rim','z',circ(42.5,MC),348.4,357.8); cut(N,'pitch_cable','z','rect(15, 30, center: [92, 43.9])',339,358); cut(N,'roll_pocket','z',circ(33.8,SCN),230,293); cut(N,'roll_cable','z','rect(15, 26, center: [92, 31.8])',232,250.6)
cut(N,'lip_way','z','rect(300, 300, center: [92, -92.5]) + rect(100, 60, center: [33, 60]) + rect(100, 60, center: [151, 60])',357.8,361.2); cut(N,'crank_room','z',circ(33,MC),361,392)
csunk(N,'hole',[(92,35.6,225)],Y_,3.4,6.4,10); cut(N,'head','y',circ(3.3,(92,225)),35.6,70)
USES.append('  use calf_cover_l = part("calf_cover.part")\n  use calf_cover_r = part("calf_cover.part", mirror: yz)')
for sd in('left','right'): fixj(f'{sd}_calf_cover_fit',f'shin_{sd[0]}.knee_axis',f'calf_cover_{sd[0]}.knee_axis')
# --- pitch crank: carrier plate and a strap around the pin
N=np_('ank_crank_p','발목 앞뒤 크랭크',ST,GR,MS,'발목 앞뒤 모터 출력면에 M4 여섯 개와 핀 네 개로 붙습니다. 핀은 축에서 22 mm, 위아래 두 팔이 잡습니다',[('crank',(92,MY,358),Z_,X_),('pin',(CPX,MY,HC),Z_,X_),('pin_seat',(CPX,MY,372),Z_,X_),('pin_screw',(CPX,MY,358),(0,0,-1),X_)])
cp=(CPX,MY)
add3(N,'plate','z',circ(31.4,MC),358,363); cut(N,'link_way','z','rect(26, 28, center: [116, -10])',359.4,364); add3(N,'arm_low','z',f'({circ(29,MC)} & rect(20, 15, center: [106, {MY+3.5}])) + {circ(7,cp)}',361.6,368.8); add3(N,'arm_top','z',f'({circ(29,MC)} & rect(36, 15, center: [112, {MY+3.5}])) + {circ(7,cp)}',377.4,380.8); add3(N,'arm_back','z',f'({circ(29,MC)} & rect(10, 20, center: [98, {MY+1}]))',363,380.8)
OP=[a for a in OUT8 if a not in(22.5,337.5)]; 
p=pts((92,MY,0),fz2,(-1,0,0),20,[22.5+45*k for k in range(8)],'z'); p=[q for q in p if q[0]<106]
csunk(N,'bolts',[(a,b,363) for a,b in p],(0,0,1),4.3,8.2,6); cut(N,'heads','z',dots(4.4,p),363,384)
cut(N,'pins','z',dots(1.5,pts((92,MY,0),fz2,(-1,0,0),20,[45,135,225,315],'z')),357,361); cut(N,'pin_hole','z',circ(4,cp),363,384); csunk(N,'pin_screw_hole',[(CPX,MY,358)],(0,0,-1),3.4,6.4,8)
OPM=[a for a in OUT8 if abs(((a+180)%360)-180)<150]  # in the motor frame x points to -X
outsetz('set_ank_p','발목 앞뒤 크랭크 볼트','csk',14,5,OPM); outsetz('set_ank_pr','발목 앞뒤 크랭크 볼트 오른쪽','csk',14,5,[180-a for a in OPM])

outframe('ank_crank_p.part','m_out',(92,MY,358),Z_,mX,X_)
# --- the round eyes
def eye(N,id,ax,c,R,w):
    i='xyz'.index(ax); k=[j for j in range(3) if j!=i]; add3(N,id,ax,circ(R,(c[k[0]],c[k[1]])),c[i]-w/2,c[i]+w/2)
def bore(N,id,ax,c,rr,w):
    i='xyz'.index(ax); k=[j for j in range(3) if j!=i]; cut(N,id,ax,circ(rr,(c[k[0]],c[k[1]])),c[i]-w/2,c[i]+w/2)
def sphcut(N,id,c,D): tail(N,f'  sketch {id}_plan on place(origin: [{_f(c[0])}, {_f(c[1])}, {_f(c[2])}], z: [0, 0, 1], x: [1, 0, 0]) {{ half = path([0, {-D/2}], arc([0, {D/2}], through: [{D/2}, 0])) }}\n  {id} = cut({id}_plan, axis: y, at: 0)')
def pin(name,title,d,L,g_=None): np_(name,title,ST,GR,'made by turn then heat_treat','양 끝에 빠짐 방지 고리(DIN 471)를 끼우는 축',[('seat',(0,0,0),Z_,X_)]); add3(name+'.part','pin','z',circ(d/2),-L/2,L/2); [None if name in('pin_8a','pin_12','pin_8d') else cut(name+'.part',f'ring_{i}','z',f'{circ(d)} - {circ(d/2*.93)}',z-.45,z+.45) for i,z in enumerate((-L/2+1.3,L/2-1.3))]
PA,PB=(CPX,MY,HC),(LX,PV[0],HP)
N=np_('ank_link_p','발목 앞뒤 짧은 링크',ST,GR,MS,'크랭크의 도는 힘을 벨크랭크로 넘깁니다. 두 눈에 둥근 베어링을 끼웁니다',[('a',PA,Z_,X_),('b',PB,X_,mY)])
eye(N,'eye_a','z',PA,9.4,5.2); eye(N,'eye_b','x',PB,9.4,5.2); add3(N,'neck_block','z','polygon([[108.2, 5.2], [109.6, 6.8], [118, 6.8], [118, 4.6], [115, 2.4], [115, -2.4], [114, -3.4], [114, -6], [109, -6], [109, -3.4], [110, -1.2], [110, 0.5]])',366.4,376.6); add3(N,'neck_flare','z','polygon([[108.2, 10], [119.8, 10], [118, 6], [109, 6]])',370.6,375.8); add3(N,'neck','z','polygon([[110.2, 8], [117, 8], [113.8, 4], [113.8, -3], [110.2, -3]])',HP-1.2,HP+4.6); sphcut(N,'cup_a',PA,12); sphcut(N,'cup_b',PB,12)
N=np_('ank_bell_p','발목 앞뒤 벨크랭크',ST,GR,MS,'가로 축 둘레로 돌며 짧은 링크의 앞뒤 힘을 긴 봉의 위아래 힘으로 바꿉니다. 두 팔은 22 mm와 24 mm',[('pivot',(92,-10,392.6),X_,mY),('link_pin',PB,X_,mY),('rod_pin',(92,-34,392.6),X_,mY)])
add3(N,'tube','x',circ(9.3,PV),83.9,119.9); down=lambda x0,x1,i:add3(N,f'down_{i}','x',f'{circ(7.1,(PB[1],HP))} + polygon([[-17.1, {HP}], [-2.9, {HP}], [-0.7, 392.6], [-19.3, 392.6]])',x0,x1)
down(102.9,107.4,0); down(115.4,119.9,1)
for i,(x0,x1) in enumerate(((83.9,87.7),(96.3,100.1))): add3(N,f'front_{i}','x',f'{circ(8.3,(-34,392.6))} + polygon([[-34, 384.3], [-10, 383.3], [-10, 401.9], [-34, 400.9]])',x0,x1)
cut(N,'bore','x',circ(7,PV),80,125); cut(N,'bore_l','x',circ(4,(PB[1],HP)),100,125); cut(N,'bore_r','x',circ(5,(-34,392.6)),80,101)
N=np_('ank_rod_p','발목 앞뒤 긴 봉',ST,GR,MS,'벨크랭크에서 발등 앞까지 내려가는 봉. 아래 눈은 좌우 축의 연장선 위에 있어 발을 옆으로 기울여도 당겨지지 않습니다',[('top',(92,-34,392.6),X_,mY),('low',(92,-24,90),X_,mY)])
BL=lambda z:-24-10*(z-90)/302.6
cen=[(392.6,BL(392.6),9),(384,-35.6,8),(375,-36.7,6.5),(335,-36.7,6.5),(326,-36.2,7.6),(300,-35.6,7.4),(278,-35.2,7),(252,-33.7,7),(214,-33.2,6.6),(198,-31.2,7),(170,BL(170)-.8,8.6),(98,BL(98),7.4)]
prof='polygon(['+', '.join(f'[{_f(c-w/2)}, {z}]' for z,c,w in cen)+', '+', '.join(f'[{_f(c+w/2)}, {z}]' for z,c,w in cen[::-1])+'])'
add3(N,'bar','x',prof,89.2,94.8); add3(N,'bar_wide','x',f'round({prof} & rect(200, 65, center: [-30, 141.5]), 3)',82,102); add3(N,'bar_wide_top','x',f'{prof} & rect(200, 36, center: [-30, 362.5])',83.5,100.5)

core=re.search(r'  let core_s = [\s\S]*?  core = sew\(\[core_curves\]\)\n',base_shin).group(0).replace('core_w[i] - 1.6','core_w[i] - 1.9').replace('core_b[i] - 1.6','core_b[i] - 1.9').replace('core_f[i] - 1.6','core_f[i] - 1.9')
t=g(N); k=t.index('  sketch bar_plan'); P[N]=t[:k]+'  // 정강이 앞판 안쪽을 따라 휘어진 넓은 봉. 눌리는 힘에 휘지 않게 넓혔습니다\n'+core+'  sketch zone_plan on yz {{ zone = polygon([[-60, 162], [-60, 352], [-20, 352], [-20, 162]]) }}\n  zone = cut(zone_plan, outside: true)\n  sketch side_plan on xy {{ side = rect(30, 90, center: [92, -50]) }}\n  side = cut(side_plan, outside: true)\n'.replace('{{','{').replace('}}','}')+t[k:]
k=P[N].index('  sketch bar_plan'); rest=P[N][k:]; P[N]=P[N][:k].rstrip()+'\n}\n'
cut(N,'m_rim_room','z',circ(43,(92,9.4)),332,353); cut(N,'m_room','z',circ(41.2,(92,9.4)),276,333); cut(N,'s_rim_room','z',circ(33.6,(92,3.4)),215,261); cut(N,'s_room','z',circ(32.8,(92,3.4)),260,277); cut(N,'flat_room','x','rect(20, 140, center: [-19.1, 283])',70,114); cut(N,'pin_room','z','rect(20, 90, center: [72, -30])',160,236); cut(N,'low_room','x','polygon([[-23.7, 160], [-23.1, 170], [-27.7, 198], [-29.7, 214], [-29.7, 217], [-10, 217], [-10, 160]])',70,114)
P[N]=P[N].rstrip()[:-1]+rest
eye(N,'eye_top','x',(92,-34,392.6),8.6,7.8); eye(N,'eye_low','x',(92,-24,90),9.7,5.6); eye(N,'eye_low_b','x',(92,-24,88.5),9.5,5.6); bore(N,'bush_seat','x',(92,-34,392.6),6,12); sphcut(N,'cup',(92,-24,90),13)
# --- roll
QX=113.0; BX,BZ=76.0,204.0; BE=BX+21.0
N=np_('ank_crank_r','발목 좌우 크랭크',ST,GR,MS,'발목 좌우 모터 출력면에 M3 여섯 개와 핀 두 개로 붙습니다. 핀은 축에서 20 mm',[('crank',(92,9,235.5),Z_,X_),('pin',(92,-11,224),Z_,X_),('cap',(92,-11,217.6),(0,0,-1),X_)])
add3(N,'plate','z',f'{circ(20.5,SCN)} + {circ(7,(92,-11))}',230.5,235.5); add3(N,'stud','z',circ(4,(92,-11)),218.9,231); p=[q for q in pts((92,9,0),(0,0,-1),X_,15.6,OUT8,'z') if q[1]>-3]
csunk(N,'bolts',[(a,b,230.5) for a,b in p],(0,0,-1),3.4,6.4,6); cut(N,'pins','z',dots(1,pts((92,9,0),(0,0,-1),X_,15.6,[45,135,225,315],'z')),233.3,236); cut(N,'tip_low','z','rect(80, 80, center: [92, 9]) - circle(r: 25, center: [92, 9])',232.4,236,'팔 끝은 모터 나사 머리 밑으로 지나갑니다'); cut(N,'keep','z',circ(1.25,(92,-11)),218,228); cut(N,'flat','z','rect(4, 10, center: [97, -11])',218,219.9,'뚜껑이 풀리지 않게 하는 평평한 면')
OR=[a for a in OUT8 if not(45<a<135)]
outsetz('set_ank_r','발목 좌우 크랭크 볼트','csk',12,5,OR,'S'); outframe(N,'m_out',(92,9,235.5),(0,0,-1),X_,mX)
RA_,RB_=(92,-11,224),(76,-11,224)
N=np_('ank_link_r','발목 좌우 짧은 링크',ST,GR,MS,'좌우 크랭크와 벨크랭크를 잇습니다',[('a',RA_,Z_,X_),('b',RB_,mY,Z_)])
eye(N,'eye_a','z',RA_,8.8,5.2); eye(N,'eye_b','y',RB_,7,4.6); add3(N,'neck','z','rect(6, 4.6, center: [82.6, -11])',221.4,226.6); sphcut(N,'cup_a',RA_,14); sphcut(N,'cup_b',RB_,10)
N=np_('ank_bell_r','발목 좌우 벨크랭크',ST,GR,MS,'앞뒤 축 둘레로 돌며 짧은 링크의 옆 힘을 봉의 위아래 힘으로 바꿉니다. 두 팔은 20 mm와 21 mm',[('pivot',(BX,0,BZ),mY,Z_),('link_pin',RB_,mY,Z_),('rod_pin',(BE,0,BZ),mY,Z_)])
add3(N,'tube','y',circ(7.2,(BX,BZ)),-17,6)
for i,(y0,y1) in enumerate(((-17,-14.2),(-7.8,-5))): add3(N,f'up_{i}','y',f'{circ(5.6,(BX,224))} + polygon([[70.4, 224], [81.6, 224], [83, 204], [69, 204]])',y0,y1)
for i,(y0,y1) in enumerate(((-6,-3.2),(3.2,6))): add3(N,f'side_{i}','y',f'{circ(5.6,(BE,BZ))} + polygon([[76, 196.9], [{BE}, 198.4], [{BE}, 209.6], [76, 211.1]])',y0,y1)
cut(N,'bore','y',circ(5,(BX,BZ)),-30,40); cut(N,'bore_l','y',circ(3,(BX,224)),-30,10); cut(N,'bore_r','y',circ(3,(BE,BZ)),-20,15)
N=np_('ank_rod_r','발목 좌우 긴 봉',ST,GR,MS,'벨크랭크에서 발 바깥쪽 공까지 내려가는 봉. 아래 눈은 두 쪽으로 나뉘어 공을 감싸고 조입니다',[('top',(BE,0,BZ),mY,Z_),('low',(QX,0,90),X_,mY)])
eye(N,'eye_top','y',(BE,0,BZ),7,4); eye(N,'eye_low','x',(QX,0,90),7,3.8)
add3(N,'bar','y',f'polygon([[{_f(BE-3.6)}, 200], [{_f(BE+3.6)}, 200], [{_f(QX+1.9)}, 101], [{_f(QX+1.9)}, 94], [{_f(QX-1.9)}, 94], [{_f(QX-4.6)}, 103]])',-2.8,2.8); sphcut(N,'cup_a',(BE,0,BZ),10); sphcut(N,'cup_b',(QX,0,90),10)
# --- cross, foot post, cuff
N='ankle_ball.part'; P[N]=re.sub(r'  // 천으로 감싼 발목 공[\s\S]*?(?=  frame ankle = )','',g(N)).replace('part "발목 공"','part "발목 십자축"').replace('material "1018 steel"','material '+ST).replace('  mass 130 g\n','').replace('  made by machine then coat\n  or made by cast, material "304 stainless"','  '+MS)
P[N]=re.sub(r'  frame (front|back)_bearing = [^\n]*\n','',P[N])
add3(N,'hub','x','rect(13.4, 16, center: [0, 90], corner: 2.4)',92-8.6,92+8.6,'앞뒤 축과 좌우 축이 한가운데서 만나는 십자 축'); add3(N,'pitch_pin','x',circ(6,(0,90)),92-14.3,92+14.3); add3(N,'roll_pin','y',circ(6,(92,90)),-13.1,13.9)
N=np_('ankle_post','발목 기둥',ST,DK,MS,'발바닥 받침에 M5 여섯 개로 붙습니다. 앞뒤 두 귀가 십자축을 잡고, 앞 갈래는 앞뒤 봉을, 옆 팔의 공은 좌우 봉을 받습니다',[('ankle_roll',(92,0,90),mY,Z_),('pitch_pin',(92,-24,90),X_,mY)])
add3(N,'base','z','rect(42, 54, center: [92, -9], corner: 6)',20,26.5); add3(N,'body','z','rect(17, 30, center: [92, 0], corner: 3)',25,74)
for i,(y0,y1) in enumerate(((-13.9,-7.4),(7.4,13.9))): add3(N,f'ear_{i}','y',f'{circ(9.2,(92,90))} + rect(14, 24, center: [92, 78])',y0,y1)
add3(N,'front_arm','x','polygon([[-14, 46], [-26, 62], [-28, 76.5], [-16.5, 76.5], [-10, 74], [-10, 46]])',82.4,101.6)
for i,(x0,x1) in enumerate(((82.4,85.9),(98.1,101.6))): add3(N,f'cheek_{i}','x',f'{circ(7.6,(-24,90))} + polygon([[-31.6, 90], [-28, 76], [-16.2, 74], [-16, 90]])',x0,x1)
add3(N,'side_arm','y','polygon([[92, 48], [116, 56], [122, 63.2], [122, 90], [117.3, 90], [117.3, 82], [110.6, 77], [106, 67], [92, 67]])',-7,7); add3(N,'side_pad','x',f'{circ(7,(0,90))}',117.3,122)
add3(N,'ball_neck','x',circ(3.3,(0,90)),QX,118); tail(N,f'  sketch neck_plan on place(origin: [{QX}, 0, 90], z: [0, 1, 0], x: [1, 0, 0]) {{ half = path([2.9, 0], line([2.9, 3.3]), arc([3.75, 4.5], through: [3.5, 3.62]), line([4.35, 7]), line([4.8, 7]), line([4.8, 0])) }}\n  neck_round = revolve(neck_plan, axis: x, at: 0)'); tail(N,f'  sketch ball_plan on place(origin: [{QX}, 0, 90], z: [0, 0, 1], x: [1, 0, 0]) {{ half = path([0, -4.95], arc([0, 4.95], through: [4.95, 0])) }}\n  ball = revolve(ball_plan, axis: y, at: 0)')
cut(N,'valley','x','polygon([[-7.4, 110], [7.4, 110], [7.4, 80], [5, 76.6], [-5, 76.6], [-7.4, 80]])',80,104)
cut(N,'roll_bore','y',circ(7,(92,90)),-16,16); cut(N,'pin_bore','x',circ(4,(-24,90)),80,104)
FB=[(77,-30),(107,-30),(77,-9),(107,-9),(77,12),(107,12)]; cut(N,'taps','z',dots(2.1,FB),19,27)
np_('ank_cap','발목 좌우 핀 뚜껑',ST,GR,MS,'핀 끝 평평한 면에 끼워 돌지 않습니다',[('seat',(0,0,0),Z_,X_)]); add3('ank_cap.part','disc','z','circle(r: 5.5)',-2.3,0); cut('ank_cap.part','key','z','circle(r: 4.05) & rect(20, 20, center: [-6.95, 0])',-2.3,-1.3); csunk('ank_cap.part','hole',[(0,0,0)],Z_,3.4,6.4,6)
N='foot_frame.part'; t=g(N); i=t.index('  sketch post_plan'); j=t.index('  frame ankle_roll'); P[N]=t[:i]+t[j:]; P[N]=P[N].replace('mass 160 g','mass 95 g')
csunk(N,'post_bolts',[(a,b,14) for a,b in FB],(0,0,-1),5.3,10.4,7)
sset('set_foot','발목 기둥 볼트 6개','ISO 10642 M5x12 12.9, 6 pcs',[('csk',5,12,math.hypot(a-92,b),math.degrees(math.atan2(-b,a-92)),0) for a,b in FB]); outframe('foot_frame.part','bolts',(92,0,14),(0,0,-1),X_)
N='foot.part'; t=g(N); t=re.sub(r'  sketch post_room_plan [^\n]*\n  post_room = [^\n]*\n','',t); P[N]=t
cut(N,'post_base_room','z','rect(44, 56, center: [92, -9])',18,28); cut(N,'post_body_room','z','rect(20.6, 53, center: [92, -9.5])',26,82); cut(N,'side_arm_room','z','polygon([[92, -8.5], [123, -8.5], [123, 8.5], [92, 8.5]])',44,82)
S_=np.array([]); 

CUFF_O,CUFF_I,CUFF_L,CUFF_M="polygon([[119.90, 0.00], [119.66, 4.37], [118.92, 8.62], [117.70, 12.67], [115.99, 16.42], [113.82, 19.79], [111.19, 22.72], [108.14, 25.18], [104.73, 27.14], [101.01, 28.58], [97.08, 29.50], [93.02, 29.89], [88.94, 29.76], [84.93, 29.10], [81.10, 27.92], [77.53, 26.22], [74.29, 24.01], [71.45, 21.31], [69.04, 18.15], [67.09, 14.59], [65.63, 10.68], [64.65, 6.52], [64.16, 2.19], [64.16, -2.54], [64.65, -7.56], [65.63, -12.39], [67.09, -16.92], [69.04, -21.06], [71.45, -24.73], [74.29, -27.86], [77.53, -30.42], [81.10, -32.39], [84.93, -33.76], [88.94, -34.52], [93.02, -34.68], [97.08, -34.22], [101.01, -33.16], [104.73, -31.48], [108.14, -29.21], [111.19, -26.36], [113.82, -22.96], [115.99, -19.05], [117.70, -14.70], [118.92, -10.01], [119.66, -5.07]])","polygon([[118.90, 0.00], [118.67, 4.22], [117.96, 8.34], [116.78, 12.25], [115.13, 15.87], [113.03, 19.13], [110.50, 21.96], [107.56, 24.34], [104.27, 26.23], [100.69, 27.62], [96.90, 28.51], [92.99, 28.89], [89.05, 28.76], [85.19, 28.13], [81.49, 26.99], [78.04, 25.35], [74.92, 23.21], [72.18, 20.60], [69.86, 17.55], [67.99, 14.10], [66.57, 10.32], [65.63, 6.30], [65.16, 2.12], [65.16, -2.47], [65.63, -7.34], [66.57, -12.03], [67.99, -16.44], [69.86, -20.45], [72.18, -24.01], [74.92, -27.06], [78.04, -29.55], [81.49, -31.46], [85.19, -32.79], [89.05, -33.53], [92.99, -33.68], [96.90, -33.23], [100.69, -32.20], [104.27, -30.58], [107.56, -28.37], [110.50, -25.60], [113.03, -22.29], [115.13, -18.50], [116.78, -14.28], [117.96, -9.72], [118.67, -4.92]])","polygon([[118.20, 0.00], [117.97, 4.12], [117.28, 8.13], [116.13, 11.95], [114.53, 15.48], [112.49, 18.66], [110.02, 21.43], [107.16, 23.75], [103.95, 25.60], [100.46, 26.95], [96.77, 27.82], [92.96, 28.19], [89.13, 28.07], [85.36, 27.45], [81.76, 26.34], [78.41, 24.73], [75.37, 22.65], [72.70, 20.10], [70.44, 17.12], [68.61, 13.76], [67.23, 10.07], [66.32, 6.15], [65.86, 2.07], [65.86, -2.42], [66.32, -7.19], [67.23, -11.78], [68.61, -16.09], [70.44, -20.03], [72.70, -23.51], [75.37, -26.49], [78.41, -28.93], [81.76, -30.81], [85.36, -32.11], [89.13, -32.83], [92.96, -32.98], [96.77, -32.54], [100.46, -31.53], [103.95, -29.94], [107.16, -27.78], [110.02, -25.07], [112.49, -21.83], [114.53, -18.11], [116.13, -13.98], [117.28, -9.52], [117.97, -4.82]])","polygon([[117.30, 0.00], [117.08, 3.99], [116.41, 7.87], [115.31, 11.57], [113.76, 14.99], [111.78, 18.07], [109.40, 20.75], [106.63, 22.99], [103.54, 24.78], [100.17, 26.09], [96.61, 26.93], [92.93, 27.29], [89.22, 27.17], [85.59, 26.57], [82.11, 25.50], [78.87, 23.94], [75.94, 21.93], [73.36, 19.46], [71.18, 16.58], [69.41, 13.32], [68.09, 9.75], [67.20, 5.95], [66.75, 2.00], [66.75, -2.35], [67.20, -6.99], [68.09, -11.46], [69.41, -15.66], [71.18, -19.48], [73.36, -22.87], [75.94, -25.77], [78.87, -28.14], [82.11, -29.97], [85.59, -31.23], [89.22, -31.94], [92.93, -32.08], [96.61, -31.66], [100.17, -30.67], [103.54, -29.12], [106.63, -27.02], [109.40, -24.39], [111.78, -21.24], [113.76, -17.62], [115.31, -13.60], [116.41, -9.26], [117.08, -4.69]])"
N='ankle_cuff.part'; P[N]='partdown 2\npart "발목 천" {\n  material "TPU" (density: 0.0012 g/mm3)\n  color "{}"\n  mass 12 g\n  made by print, material "TPU" (density: 0.0012 g/mm3)\n  // 발목 기구를 가리는 얇은 주름 천. 정강이 밑단에 끼웁니다\n  frame knee_axis = place(origin: [92, 0, 460], z: [1, 0, 0], x: [0, -1, 0])\n}\n'.replace('{}',DK).replace('{{','{').replace('}}','}')
P[N]=P[N].replace('{{','{').replace('}}','}'); P[N]=re.sub(r'color "[^"]*"',f'color "{DK}"',P[N])
add3(N,'tube','z',f'{CUFF_O} - {CUFF_I}',72,98); cut(N,'plate_line','x','path([-60, 130], line([-60, 97.7]), line([-33, 97.7]), spline([[-33, 97.7], [-16, 85.2], [0, 79.2], [16, 85.2], [33, 97.7]]), line([60, 97.7]), line([60, 130]))',30,160,'흰 판 아래 테두리에 맞댑니다'); RR_='(rect(80, 60, center: [92, 12]) + rect(12, 40, center: [68, -20]) + rect(12, 40, center: [116, -20]))'; add3(N,'thick','z',f'({CUFF_O} - {CUFF_M}) & {RR_}',84,98); cut(N,'plate_line_2','x','path([-60, 130], line([-60, 97.7]), line([-33, 97.7]), spline([[-33, 97.7], [-16, 85.2], [0, 79.2], [16, 85.2], [33, 97.7]]), line([60, 97.7]), line([60, 130]))',30,160); add3(N,'lip','z',f'({CUFF_L} - {CUFF_M}) & {RR_}',84,104,'흰 판 안쪽에 끼우는 턱'); cut(N,'hem_low','x','path([-60, 40], line([-60, 78]), spline([[-38, 79], [-18, 74.5], [0, 71], [18, 74], [38, 80], [60, 85]]), line([60, 40]))',30,160)
for n_,d_,L_ in(('pin_12',12,52.2),('pin_10',10,20),('pin_8a',8,17.6),('pin_8b',8,20.8),('pin_8c',8,22.8),('pin_8d',8,45.5),('pin_6a',6,15.6)): pin(n_,f'축 {d_}x{L_:g}',d_,L_)
screw('csk_m4x16','접시머리 M4x16','ISO 10642 M4x16 10.9, thread lock',4,16,8,2.3,2.5,True,1.5)
cut('pin_12.part','tap','z',circ(1.68),-27,-14,'한쪽 끝 M4 나사 구멍')
cut('pin_8a.part','tap','z',circ(1.25),-9,-1,'아래 끝 M3 나사 구멍')
for n_ in('pin_8a','pin_12','pin_8d'): P[n_+'.part']=P[n_+'.part'].replace('양끝에','').replace('양 끝에 빠짐 방지 고리(DIN 471)를 끼우는 축','나사로 막아 빠지지 않는 축')
for n_,D_,l_,des in(('grub_10',10,6,'DIN 913 M10x6, thread lock'),): np_(n_,f'막음 나사 M{D_}',ST,DK,'bought\n  designation "'+des+'"','축이 빠지지 않게 막는 나사',[('seat',(0,0,0),Z_,X_)]); add3(n_+'.part','body','z',circ(D_/2-(.75 if D_==14 else .75)),0,l_); cut(n_+'.part','key','z',f'circle(r: {D_*.22:.2f})',l_-4,l_)

# bushes
for n_,a_,b_,L_ in(('bush_12a',6,7,4.5),('bush_12b',6,7,6.6),('bush_10',5,6,7.6),('bush_12t',6,7,12),('bush_8t',4,5,10)):
    P[n_+'.part']=f'partdown 2\npart "미끄럼 부시 {2*a_}" {{\n  material "304 stainless"\n  color "{GR}"\n  mass {round(math.pi*(b_**2-a_**2)*L_*.0045,1)} g\n  bought\n  designation "PTFE lined plain bush {2*a_} x {2*b_} x {L_:g}"\n  sketch ring_plan on xy({-L_/2}) {{ ring = circle(r: {b_}) - circle(r: {a_}) }}\n  ring = extrude(ring_plan, {L_})\n  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}}\n'
t=g(A)
t=re.sub(r'  use ankle_pin = [^\n]*\n','',t); t=re.sub(r'  joint (left|right)_ankle_(pin_fit|front_bearing|back_bearing) = [^\n]*\n','',t); t=t.replace('part("needle_10.part", copies: 8)','part("needle_10.part", copies: 4)'); t=re.sub(r'needle_10\[(\d)\]',lambda m:f'needle_10[{int(m.group(1))-4}]',t); P[A]=t
import os as _os
DEL=['ankle_pin.part']
AT_={'p':-2.5,'r':0}
cnt={}
def many(u): cnt[u]=cnt.get(u,0)+1; return f'{u}[{cnt[u]-1}]'
for sd,s_,mi in(('left','l',''),('right','r',', mirror: yz')):
    sg=1 if s_=='l' else -1
    USES.append('\n'.join(f'  use {u}_{s_} = part("{u}.part"{mi})' for u in('ank_crank_p','ank_link_p','ank_bell_p','ank_rod_p','ank_crank_r','ank_link_r','ank_bell_r','ank_rod_r','ankle_post','ankle_cuff','set_foot')))
    fr='' if s_=='l' else '_r'
    JN.append(f'  // {"왼쪽" if s_=="l" else "오른쪽"} 발목: 모터 크랭크, 짧은 링크, 벨크랭크, 긴 봉이 차례로 움직입니다. 앞뒤는 0.91~1.25, 좌우는 0.96~1.05로 거의 1:1입니다. 짧은 링크의 먼 끝은 그림에서 끝 각도에 최대 3 mm쯤 어긋나 보입니다')
    def rev(j,a,b,fol,ra,at): JN.append(f'  joint {sd}_{j} = revolute({a}, {b}, same_way: true, follows: {sd}_{fol}, ratio: {ra}, at: {_f(at)} deg)')
    rev('ank_crank_p_turn',f'shin_{s_}.crank_p',f'ank_crank_p_{s_}.crank','ankle_pitch',sg,-2.5*sg); rev('ank_link_p_turn',f'ank_crank_p_{s_}.pin',f'ank_link_p_{s_}.a','ankle_pitch',-sg,2.5*sg)
    rev('ank_bell_p_turn',f'shin_{s_}.bell_p',f'ank_bell_p_{s_}.pivot','ankle_pitch',sg,-2.5*sg); rev('ank_rod_p_turn',f'ank_bell_p_{s_}.rod_pin',f'ank_rod_p_{s_}.top','ankle_pitch',-sg,2.5*sg)
    rev('ank_crank_r_turn',f'shin_{s_}.crank_r',f'ank_crank_r_{s_}.crank','ankle_roll',-1,0); rev('ank_link_r_turn',f'ank_crank_r_{s_}.pin',f'ank_link_r_{s_}.a','ankle_roll',1,0)
    rev('ank_bell_r_turn',f'shin_{s_}.bell_r',f'ank_bell_r_{s_}.pivot','ankle_roll',1,0); rev('ank_rod_r_turn',f'ank_bell_r_{s_}.rod_pin',f'ank_rod_r_{s_}.top','ankle_roll',-1,0)
    fixj(f'{sd}_ankle_post_fit',f'foot_{s_}.ankle_roll',f'ankle_post_{s_}.ankle_roll'); fixj(f'{sd}_ankle_cuff_fit',f'shin_{s_}.knee_axis',f'ankle_cuff_{s_}.knee_axis'); fixj(f'{sd}_ankle_post_bolts',f'foot_frame_{s_}.bolts',f'set_foot_{s_}.seat'); MFIT.append((f'set_foot_{s_}',f'ankle_post_{s_}'))
    for u,frm,mt in(('set_ank_p' if s_=='l' else 'set_ank_pr','ank_crank_p','m_m'),('set_ank_r','ank_crank_r','m_s')): fixj(f'{sd}_{u}_bolts',f'{frm}_{s_}.m_out{fr}',many(u)+'.seat')
    F=lambda j,a,u: fixj(f'{sd}_{j}',a,many(u)+'.seat')
    F('ank_ball_1',f'ank_link_p_{s_}.a','sph_12w'); F('ank_ball_2',f'ank_link_p_{s_}.b','sph_12w'); F('ank_ball_3',f'ank_rod_p_{s_}.low','sph_13w'); F('ank_bush_1',f'ank_rod_p_{s_}.top','bush_10')
    F('ank_ball_4',f'ank_link_r_{s_}.a','sph_14'); F('ank_ball_5',f'ank_link_r_{s_}.b','sph_10'); F('ank_ball_6',f'ank_rod_r_{s_}.top','sph_10')
    F('ank_pin_1',f'ank_crank_p_{s_}.pin_seat','pin_8a'); F('ank_pin_1_screw',f'ank_crank_p_{s_}.pin_screw','ank_screw'); F('ank_pin_2',f'ank_bell_p_{s_}.link_pin','pin_8b'); F('ank_pin_3',f'ank_bell_p_{s_}.rod_pin','pin_10'); F('ank_pin_4',f'ankle_post_{s_}.pitch_pin','pin_8c'); F('ank_pin_5',f'ank_bell_r_{s_}.link_pin','pin_6a'); F('ank_pin_6',f'ank_bell_r_{s_}.rod_pin','pin_6a'); F('ank_pin_7',f'shin_{s_}.pin_p','pin_12'); F('ank_pin_8',f'shin_{s_}.pin_r','pin_8d'); F('ank_pin_7_screw',f'shin_{s_}.pin_p_head','csk_m4x16'); F('ank_grub_r',f'shin_{s_}.grub_r','grub_10'); F('ank_roll_cap',f'ank_crank_r_{s_}.cap','ank_cap'); F('ank_roll_keep',f'ank_crank_r_{s_}.cap','ank_screw'); F('calf_screw',f'shin_{s_}.cover_screw','ank_screw')
    for i in(0,1): F(f'ank_bush_ear_{i}',f'shin_{s_}.ear_{i}','bush_12a'); F(f'ank_bush_post_{i}',f'ankle_post_{s_}.eye_{i}','bush_12b'); F(f'ank_bush_bell_{i}',f'ank_bell_p_{s_}.bush_{i}','bush_12t'); F(f'ank_bush_bellr_{i}',f'ank_bell_r_{s_}.bush_{i}','bush_8t')
for u,k in cnt.items():
    body(u,'csk_m3x8' if u=='ank_screw' else u,k)
    if k==1: JN=[x.replace(f' {u}[0].',f' {u}.') for x in JN]
MFIT+=[('ank_screw',x_) for x_ in('ank_crank_r_l','ank_crank_r_r','pin_8a','shin_l','shin_r')]+[('csk_m4x16','pin_12')]+[('set_ank_p','m_m'),('set_ank_pr','m_m'),('set_ank_r','m_s')]
fl=lambda n,q,z:f'  frame {n} = place(origin: [{", ".join(_f(c) for c in q)}], z: [{", ".join(_f(c) for c in z)}], x: [{"0, -1, 0" if abs(z[0]) else "0, 0, 1"}])'
tail('shin.part','\n'.join([fl('pin_p',(104.3,-10,392.6),X_),fl('pin_r',(76,-3.85,204),mY),fl('pin_p_head',(69.4,-10,392.6),mX),fl('grub_r',(76,19.2,204),Y_),fl('cover_screw',(92,35.6,225),Y_),fl('ear_0',(92-11.85,0,90),X_),fl('ear_1',(92+11.85,0,90),X_),'  frame crank_p = place(origin: [92, 15, 358], z: [0, 0, 1], x: [1, 0, 0])','  frame crank_r = place(origin: [92, 9, 235.5], z: [0, 0, 1], x: [1, 0, 0])']))
tail('ankle_post.part','\n'.join([fl('eye_0',(92,-10.8,90),mY),fl('eye_1',(92,10.8,90),mY)])); tail('ank_bell_p.part','\n'.join([fl('bush_0',(90.2,-10,392.6),X_),fl('bush_1',(113.6,-10,392.6),X_)])); tail('ank_bell_r.part','\n'.join([fl('bush_0',(76,-11.9,204),mY),fl('bush_1',(76,0.9,204),mY)]))

cut('shin_plate.part','post_way','x','polygon([[-11.6, 104], [-8.2, 107], [10, 107], [13.9, 103.4], [13.9, 89], [20.7, 76], [-20.7, 76], [-11.6, 92]])',110,124,'발 옆 팔이 지나는 자리'); cut('ankle_cuff.part','post_way','x','polygon([[-11.6, 112], [9.4, 112], [8.4, 94], [31.8, 60], [-31.8, 60], [-11.6, 92]])',110,130)

cut('shin_plate.part','eye_way','x','rect(6, 60, center: [-40.3, 392])',80.6,103.4,'앞쪽 봉 머리 자리')

r('foot.part','[-38, 77], [-18, 71], [0, 68]','[-38, 74.4], [-18, 69.2], [0, 67.6]')

PO,PI,PR="polygon([[123.80, 0.00], [123.52, 4.94], [122.69, 9.75], [121.29, 14.32], [119.35, 18.56], [116.86, 22.37], [113.87, 25.69], [110.39, 28.47], [106.50, 30.68], [102.27, 32.31], [97.79, 33.34], [93.17, 33.79], [88.51, 33.64], [83.94, 32.90], [79.57, 31.57], [75.50, 29.64], [71.81, 27.15], [68.57, 24.09], [65.83, 20.52], [63.61, 16.49], [61.94, 12.07], [60.83, 7.37], [60.27, 2.48], [60.27, -2.83], [60.83, -8.41], [61.94, -13.78], [63.61, -18.83], [65.83, -23.43], [68.57, -27.50], [71.81, -30.99], [75.50, -33.84], [79.57, -36.04], [83.94, -37.56], [88.51, -38.41], [93.17, -38.57], [97.79, -38.07], [102.27, -36.88], [106.50, -35.02], [110.39, -32.50], [113.87, -29.32], [116.86, -25.54], [119.35, -21.19], [121.29, -16.35], [122.69, -11.13], [123.52, -5.63]])","polygon([[122.90, 0.00], [122.63, 4.80], [121.82, 9.49], [120.46, 13.94], [118.57, 18.07], [116.16, 21.77], [113.25, 25.00], [109.87, 27.71], [106.09, 29.86], [101.98, 31.45], [97.63, 32.46], [93.13, 32.89], [88.61, 32.74], [84.17, 32.02], [79.93, 30.72], [75.97, 28.85], [72.38, 26.42], [69.24, 23.45], [66.57, 19.98], [64.42, 16.05], [62.79, 11.75], [61.71, 7.17], [61.17, 2.41], [61.17, -2.76], [61.71, -8.21], [62.79, -13.46], [64.42, -18.39], [66.57, -22.88], [69.24, -26.86], [72.38, -30.27], [75.97, -33.05], [79.93, -35.20], [84.17, -36.68], [88.61, -37.51], [93.13, -37.67], [97.63, -37.18], [101.98, -36.02], [106.09, -34.21], [109.87, -31.74], [113.25, -28.64], [116.16, -24.94], [118.57, -20.69], [120.46, -15.97], [121.82, -10.87], [122.63, -5.50]])","polygon([[121.70, 0.00], [121.44, 4.63], [120.66, 9.14], [119.36, 13.43], [117.54, 17.41], [115.22, 20.98], [112.42, 24.09], [109.18, 26.70], [105.55, 28.77], [101.59, 30.30], [97.41, 31.27], [93.09, 31.69], [88.74, 31.55], [84.48, 30.86], [80.40, 29.60], [76.59, 27.80], [73.15, 25.46], [70.12, 22.60], [67.56, 19.25], [65.49, 15.47], [63.93, 11.32], [62.89, 6.91], [62.36, 2.32], [62.36, -2.67], [62.89, -7.95], [63.93, -13.03], [65.49, -17.80], [67.56, -22.15], [70.12, -26.01], [73.15, -29.30], [76.59, -32.00], [80.40, -34.08], [84.48, -35.52], [88.74, -36.32], [93.09, -36.48], [97.41, -36.00], [101.59, -34.88], [105.55, -33.12], [109.18, -30.73], [112.42, -27.73], [115.22, -24.15], [117.54, -20.04], [119.36, -15.46], [120.66, -10.52], [121.44, -5.33]])"
P['ankle_patch.part']=P['ankle_cuff.part'].split('  sketch tube_plan')[0].replace(DK,'#F0ECE5').replace('발목 천','발목 바깥 천').replace('mass 12 g','mass 2 g').replace('발목 기구를 가리는 얇은 주름 천. 정강이 밑단에 끼웁니다','발 옆 팔이 움직이는 틈을 가리는 천. 흰 판 겉에 2 mm 볼록하게 붙입니다')+'}\n'
N='ankle_patch.part'
OUTL='round(rect(33, 40, center: [1, 90.6]), 12)'; INL='round(rect(30, 40, center: [1, 89.1]), 10.5)'
add3(N,'rim','z',f'({PO} - {PR}) & rect(30, 34, center: [120, 0])',79,110); tail(N,f'  sketch shape_plan on yz {{ shape = {OUTL} }}\n  shape = cut(shape_plan, outside: true)'); 
tail(N,f'  sketch inner_plan on yz(200) {{ inner = {INL} }}\n  inner = cut(inner_plan, depth: 200)') ; add3(N,'cloth_b','z',f'({PO} - {PI}) & rect(30, 34, center: [120, 0])',79,110); tail(N,f'  sketch shape_b_plan on yz {{ shape = {OUTL} }}\n  shape_b = cut(shape_b_plan, outside: true)')
P[N]=P[N].replace("  sketch cloth_plan","  sketch cloth_plan")
USES.append('  use ankle_patch_l = part("ankle_patch.part")\n  use ankle_patch_r = part("ankle_patch.part", mirror: yz)')
for sd in('left','right'): fixj(f'{sd}_ankle_patch_fit',f'shin_{sd[0]}.knee_axis',f'ankle_patch_{sd[0]}.knee_axis')
