META={'stop_waist':('허리 좌우 고무 멈춤','허리를 좌우로 20도 넘게 기울이면 0.5도 뒤에 십자축 팔이 닿습니다. 허리 받침 바닥판에 붙입니다'),
'stop_yaw':('허리 회전 고무 멈춤','허리가 75도를 넘어 돌면 0.5도 뒤에 닿습니다. 골반 기둥의 턱 양옆에 붙입니다'),
'stop_bend':('허리 굽힘 고무 멈춤','허리 크랭크의 돌기가 허용 각도 바로 밖에서 닿습니다. 가슴 뼈대의 두 턱에 붙입니다. 모터의 힘이 연결봉을 거치지 않고 여기서 멈춥니다'),
'stop_hip':('고관절 뒤 고무 멈춤','고관절이 뒤로 25도를 넘으면 0.5도 뒤에 닿습니다. 모터 앞 고리의 턱에 붙입니다. 앞으로 드는 쪽은 자리가 없어 모터 속 멈춤을 씁니다'),
'stop_cup':('고관절 좌우 고무 멈춤','고관절 좌우 각도가 안으로 8도, 밖으로 30도를 넘으면 닿습니다. 고관절 통에 파인 자리에 붙입니다'),
'stop_knee_f':('무릎 펴짐 멈춤','무릎이 0도보다 펴지면 0.5도 뒤에 닿습니다. 자리가 좁아 단단한 75D를 씁니다. 허벅지 뼈대에 파인 자리에 붙입니다'),
'stop_elbow_f':('팔꿈치 펴짐 멈춤','팔꿈치가 0도보다 펴지면 0.5도 뒤에 닿습니다. 자리가 좁아 단단한 75D를 씁니다. 위팔 뼈대에 파인 자리에 붙입니다'),
'stop_knee':('무릎 고무 멈춤','무릎이 120도보다 굽으면 0.5도 뒤에 닿습니다. 허벅지 뼈대에 파인 자리에 붙입니다'),
'stop_elbow':('팔꿈치 고무 멈춤','팔꿈치가 120도보다 굽으면 0.5도 뒤에 닿습니다. 위팔 뼈대에 파인 자리에 붙입니다')}
# 1 허리 좌우 (y축, x z 평면)
wm,wf=lkn('waist_roll'),lkn('waist_yaw','pelvis')
q,_=wedge('waist_roll',1,'low_r','stop_waist','abdomen',wm,wf,[(-23,-7)],BX(-50,962,-38.6,968))
if q: info('waist_roll+','waist_roll',1,q[0],17,9.5,6,46)
q,_=wedge('waist_roll',0,'low_l','stop_waist','abdomen',wm,wf,[(-24,-6)],BX(38,955.4,44.2,966),pocket=BX(37.8,955.3,44.5,960))
cutout('abdomen',1,BX(37.8,955.3,44.5,960),-24.3,-5.7,'low_l_seat',why='고무 멈춤 자리')
if q: info('waist_roll-','waist_roll',0,q[0],18,6,6,41)
# 2 허리 회전
P0=(0,0)
cutout('pelvis',2,ann(P0,37,59,80,100),903,918.5,'yaw_post_root',add=True,why='허리 회전 멈춤 턱')
cutout('pelvis',2,ann(P0,49,59,80,100),903,946,'yaw_post',add=True)
for nm,a in(('r',100),('l',69.0)): emit('stop_yaw',2,ann(P0,49.5,58.5,a+.1,a+11),938,945.5,'yaw_'+nm)
# moving lugs on the abdomen: contact face = post pad edge minus 75.5 deg
for nm,a0,a1 in(('a',111-360+75.5-360+360,0),): pass
la=(69.0-75.5,)  # left pad free face 69 deg: lug face must sit at 69-75.5 at zero for turning +75.5
cutout('abdomen',2,ann(P0,45.5,58,69.0-75.5-11,69.0-75.5),937.6,946,'yaw_lug_a',add=True,why='허리 회전 멈춤 돌기')
cutout('abdomen',2,ann(P0,45.5,58,111+75.5,111+75.5+11),937.6,946,'yaw_lug_b',add=True)
info('waist_yaw','waist_yaw',1,None,7.5,9,10.9*54/57.3,54)
# 3 허리 굽힘 크랭크
Pc=(0,1130); lug=(168,192)   # zero pose, crank frame angle; joint -20: +36.4, joint 60: -90.6
cutout('waist_crank',0,ann(Pc,30,58,*lug),47.2,52,'stop_lug_a',add=True,why='끝 멈춤 돌기. 모터의 힘을 연결봉보다 먼저 여기서 멈춥니다')
cp=192+36.4+.75; cm=168-90.6-1.2   # pad faces (crank degrees; 0.5 joint deg = 1.2 / 0.8 crank deg)
W_=12
for nm,a0,a1,b0,b1 in(('low',cp,cp+W_,cp+W_+.1,cp+W_+18),('up',cm-W_,cm,cm-W_-18,cm-W_-.1)):
    emit('stop_bend',0,ann(Pc,41.5,58,a0,a1),47.2,52.2,'bend_'+nm)
    cutout('torso',0,ann(Pc,41,66,b0,b1),47.1,52.6,'bend_post_'+nm,add=True,why='허리 굽힘 끝 멈춤 턱')
info('waist_pitch-','waist_pitch',0,None,5.6,16,12*49.5/57.3,49.5*2.458); info('waist_pitch+','waist_pitch',1,None,5.6,16,12*49.5/57.3,49.5*1.5)
# 4 고관절 앞뒤: 모터 앞 고리의 턱 두 개
Ph=(0,830); H=['left_hip_pitch','left_hip_roll','left_hip_yaw']
hv=lkn(*H)
Q1,M1,X1,_=pad('left_hip_pitch',1,hv,[],(48.6,56.4),ann(Ph,58,73,50,90),sweep=60,step=1.2)
HP=dict(up=(Q1[0],ann(Ph,58,73,82.5,90)))
for nm,(room,lugz) in HP.items():
    lg=lugz.intersection(room).buffer(-.05); pd=room.difference(lugz.buffer(.05)); pd=max(getattr(pd,'geoms',[pd]),key=lambda g:g.area)
    emit('stop_hip',0,pd,48.6,56.4,'hip_'+nm); HP[nm]=(pd,lg); print('hip',nm,round(pd.area),[round(v,1) for v in pd.bounds],'lug',round(lg.area))
info('hip_pitch+','left_hip_pitch',1,None,7.8,15,11,65)
for s in 'lr':
    n=f'hip_ring_{s}'; Mx=MAT[n]; R_=Mx[:3,:3]; o=Mx[:3,3]-[0,0,F.DROP]; b=[]
    for nm,(tb,x0,h) in dict(base=(ann(Ph,61,73,70,97),0,3.2),rib=(ann(Ph,61.2,73,82.5,92.5),0,4.9)).items():
        Y=np.array(tb.exterior.coords)[:-1]; Lc=np.array([(np.array([0,y,z])-[0,o[1],o[2]])@R_ for y,z in Y])[:,:2]
        b.append(f'  sketch stop_{nm}_plan on xy(0) {{ outline = polygon({pts(Pg(Lc).simplify(.05))}) }}\n  stop_{nm} = extrude(stop_{nm}_plan, {h})\n')
    for nm,(pd,lg) in HP.items():
        Y=np.array(lg.exterior.coords)[:-1]; L=np.array([(np.array([0,y,z])-[0,o[1],o[2]])@R_ for y,z in Y])[:,:2]; g=Pg(L).simplify(.05)
        b.append(f'  sketch stop_{nm}_plan on xy(2.8) {{ outline = polygon({pts(g)}) }}\n  stop_{nm} = extrude(stop_{nm}_plan, 7.9)\n')
    EDIT[n]=['  // 고관절 앞뒤 끝 멈춤 턱\n']+b
# 5 고관절 좌우: 통에 파고 고무를 넣음. 통 기준으로 받침이 거꾸로 돕니다
hl=lkn('left_hip_pitch','pelvis')
def cup(e,name,region,pocket,slab):
    L=F.LIM['left_hip_roll']; F.LIM['left_hip_roll']=(-L[1],-L[0])
    q,M,X,P=pad('left_hip_roll',1-e,hl,lkn('left_hip_roll'),slab,region,pocket=pocket,host='hip_cup_l',step=3); F.LIM['left_hip_roll']=L
    if not q: print('NO ROOM',name); return
    emit('stop_cup',1,q[0],slab[0],slab[1],name); cutout('hip_cup',1,pocket,slab[0]-.3,slab[1]+.3,name+'_seat',why='고무 멈춤 자리'); print(name,round(q[0].area),[round(v,1) for v in q[0].bounds])
    return q[0]

def inv(j,e,name,part,host,hostbody,mv,fx,region,pocket,slab,axis,dx=0,note='고무 멈춤 자리',n=5,step=1.5,cl=CL):
    """pad sits on the moving part: in its frame the other side turns backwards"""
    L=F.LIM[j]; F.LIM[j]=(-L[1],-L[0])
    q,M,X,P=pad(j,1-e,mv,fx,slab,region,pocket=pocket,host=hostbody,step=step,sweep=n,cl=cl); F.LIM[j]=L
    if not q: print('NO ROOM',name); return None
    emit(part,axis,q[0],slab[0],slab[1],name,dx)
    if pocket is not None: cutout(host,axis,pocket,slab[0]-.3,slab[1]+.3,name+'_seat',dx,why=note)
    print(name,round(q[0].area),[round(v,1) for v in q[0].bounds]); return q[0]
hc=lkn('left_hip_roll')
p=Pg([(58,789),(66.5,789),(63,811),(54,811)]); inv('left_hip_roll',0,'cup_in','stop_cup','hip_cup','hip_cup_l',hl,hc,affinity.translate(p,.6,0),p.union(Pg([(50,783.5),(62.5,783.5),(62.5,790),(50,790)])),(-19,7),1,cl=.25)
info('hip_roll-','left_hip_roll',0,None,26,20,5.5,30)
p=Pg([(62,858),(78,858),(88,881),(74,885)]); inv('left_hip_roll',1,'cup_out','stop_cup','hip_cup','hip_cup_l',hl,hc,p,p,(-12,1),1)
info('hip_roll+','left_hip_roll',1,None,13,22,9,46)
# 6 무릎
km,kf=lkn('left_knee'),lkn('left_hip_yaw')
p=Pg([(-41.2,441),(-33.5,441),(-33.5,455),(-41.2,455)]); wedge('left_knee',0,'knee_0','stop_knee_f','thigh_l',km,kf,[(74,103)],p,pocket=p,sweep_=0) if False else None
def host(j,e,name,part,h,hb,mv,fx,slab,region,pocket,dx=0,sweep=6,step=1.2):
    q,M,X,P=pad(j,e,mv,fx,slab,region,pocket=pocket,host=hb,sweep=sweep,step=step)
    if not q: print('NO ROOM',name); return
    emit(part,0,q[0],slab[0],slab[1],name,dx); cutout(h,0,pocket,slab[0]-.3,slab[1]+.3,name+'_seat',dx,why='고무 멈춤 자리'); print(name,round(q[0].area),[round(v,1) for v in q[0].bounds])
host('left_knee',0,'knee_0','stop_knee_f','thigh','thigh_l',km,kf,(74,103),p,p); info('knee-','left_knee',0,None,29,7.5,10,37,grade='75D')
c=np.array([math.sin(math.radians(24.5)),math.cos(math.radians(24.5))]) if False else np.array([25.,55.])/np.hypot(25,55); nn=np.array([-c[1],c[0]])
a,b=np.array([24.7,512.]),np.array([31.7,527.4]); p=Pg([a-nn*6,b-nn*6,b+nn*7,a+nn*7]); host('left_knee',1,'knee_120','stop_knee','thigh','thigh_l',km,kf,(84,97),p,p); info('knee+','left_knee',1,None,13,17,10,66)
# 7 팔꿈치 (부품 좌표는 로봇보다 x가 20 큼)
em,ef=lkn('left_elbow'),lkn('left_shoulder_yaw')
p=Pg([(22.5,991),(30.8,991),(30.8,1006),(22.5,1006)]); host('left_elbow',1,'elbow_0','stop_elbow_f','upper_arm','upper_arm_l',em,ef,(166,184),p,p,dx=20); info('elbow+','left_elbow',1,None,18,8,13,27,grade='75D')
c=np.array([-18.,26.])/np.hypot(18,26); nn=np.array([c[1],-c[0]]); a,b=np.array([-15.5,1063.5]),np.array([-23.5,1075.]); p=Pg([a-nn*7,b-nn*7,b+nn*4.5,a+nn*4.5]); host('left_elbow',0,'elbow_120','stop_elbow','upper_arm','upper_arm_l',em,ef,(170,181),p,p,dx=20); info('elbow-','left_elbow',0,None,11,14,7.5,50)
# 고무가 눌리는 3도 동안 뼈대끼리 닿지 않게 깎음
for h in('hip_cup','hip_yaw_tube'): EDIT.setdefault(h,[]).append("""  // why: 고무 멈춤이 눌리는 1도 동안에도 골반 고리에 닿지 않게 더 깎습니다
  sketch tube_way_1_plan on place(origin: [49.23274, 0.00000, 823.22633], z: [0.98769, 0.00000, 0.15643], x: [0.00000, -1.00000, 0.00000]) { outline = circle(r: 71.2) }
  tube_way_1 = cut(tube_way_1_plan, depth: 60)
""")
cutout('thigh',0,Pg([(12,493.5),(16.0,490),(45.5,556),(38.5,552)]),55,127,'stop_room_a',why='무릎이 끝을 3도 넘어도 정강이가 닿지 않게')
cutout('thigh',0,Pg([(-47,440),(-28,440),(-28,448),(-47,444.5)]),57,127,'stop_room_b',why='무릎이 끝을 3도 넘어도 정강이가 닿지 않게')
cutout('upper_arm',0,Pg([(21,990),(36,990),(36,999.5),(24,1005)]),140,222,'stop_room_a',20,why='팔꿈치가 끝을 3도 넘어도 아래팔이 닿지 않게')
cutout('upper_arm',0,Pg([(-3,1042),(-14,1042),(-46,1090),(-42.5,1094),(-21.5,1079)]),140,222,'stop_room_b',20,why='팔꿈치가 끝을 3도 넘어도 아래팔이 닿지 않게')
for nm,b,y0,y1 in(('a',BX(34.6,957.6,38.2,969.5),-40,-18),('b',BX(34.6,1014.5,38.2,1026.4),-40,-18),('c',BX(-39.5,962,-36.8,970.5),-40,-18),('d',BX(-39.5,1013.5,-36.8,1023),-40,-18),('g',BX(40.5,957.0,47.6,959.6),-40,-4),('e',BX(-56,958.5,-47.7,965.3),-6.2,6.2),('f',BX(-56,1018.7,-47.7,1026),-6.2,6.2)):
    cutout('abdomen',1,b,y0,y1,'stop_room_'+nm,why='허리가 끝을 3도 넘어도 십자축이 닿지 않게' if nm=='a' else '')
cutout('hip_cup',1,BX(58,779,63,785.6),-27,27,'stop_room_a',why='고무가 눌리는 동안 고관절 받침이 닿지 않게')
cutout('thigh',0,Pg([(36.4,541.5),(40.6,541.5),(54,562.5),(50.8,565)]),55,127,'stop_room_c')
cutout('hip_cup',2,BX(56.5,4,59.5,13.4),763,777,'stop_room_g',why='얇게 남는 조각을 없앰')
# 천과 쿠션에 멈춤 자리를 비움
cutout('pelvis_knit',2,BX(-11,38,11,62),900,940,'post_way',why='허리 회전 멈춤 턱이 지나는 자리')
cutout('waist_knit',2,Pg(P0).buffer(1) if False else ann(P0,46.6,60.5,-180,179.99),930,947.5,'stop_way',why='허리 회전 멈춤이 도는 자리')
cutout('pelvis_knit',0,ann(Ph,60,75,67,109),44.5,57.5,'hip_stop_way',why='고관절 멈춤 자리')
cutout('hip_knit',0,ann(Ph,51,70.5,45,107),47.5,57.5,'stop_way',why='고관절 멈춤 자리')
