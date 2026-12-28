# ---------- 2. waist: one cloth line from chest to pelvis. The chest cloth ends in a slanted hem (front high, back low) over a belly with a domed top
Q=.1
TW=TR([z for z in CZ if z>1063])+[[1063,0,0,102.6,83.9,84.4,Q],[1042,0,0,99.4,83.2,85.6,Q],[1024,0,0,97.8,82.9,86.2,Q],[1004,0,0,96.8,82.8,86.2,Q]]
DOME=[[1014,0,0,94.4,80,82.4,Q],[1030,0,0,95.4,80.2,78,Q],[1040,0,0,89.5,76.2,69.8,Q],[1049,0,0,77,67.5,60,.09],[1056,0,0,62,54,48,.07],[1061,0,0,42,37,32,.05],[1063.6,0,0,20,18,15,.02]]
CAV=[[996,0,0,95.4,81.6,84.2,Q]]+[[z+1.8,0,0,w+1.7,f+1.7,b_+1.9,q_] for z,_,_,w,f,b_,q_ in DOME]
b=shell('core',TW,d=0,n=49,cm='가슴과 갈비뼈에서 허리까지 내려오는 천 겉면')
b+=f"  side_l = cut(above: yz({SD}))\n  side_r = cut(below: yz(-{SD}))\n"+ball('dome_l',SX,1290,57.8,'팔이 들어가는 자리','cut')+ball('dome_r',-SX,1290,57.8,None,'cut')
b+=hollow('belly_room',CAV,0,n=41,cm='둥근 배 위쪽이 들어가 도는 자리')+scut('hem','x','[-130, 1038.5], line([-84, 1038.5]), spline([[-40, 1034], [0, 1027], [40, 1019.5], [86, 1013.5]]), line([130, 1012]), line([130, 960]), line([-130, 960])',-160,160,'앞이 높고 뒤가 낮은 옷단, 허리를 굽히면 배 위로 미끄러집니다')
_i=open('WORK/cadgen/gen5.py').read(); _a=_i.index("for s_,k in(('left',1),('right',-1)): b+=bore(f'{s_}_bore'"); _z=_i.index("PZ=[1374"); 
def _run(src):
    src=src.replace("density: 1200 kg/m3","density: 0.0012 g/mm3"); exec(src,globals())
_run(_i[_a:_z])
WK=[[922.8,0,0,95.2,81,86.4,Q],[934,0,0,93.2,80.4,84.6,Q],[950,0,0,91.8,80,83,Q],[970,0,0,91.6,79.4,82,Q],[992,0,0,92.4,79.2,81.8,Q]]+DOME
b=shell('band',WK,n=41,cm='배를 감싸는 천, 위쪽은 가슴 안으로 둥글게 들어갑니다')+ball('liner_room',0,WZ,68.8,'안쪽 공 자리','cut')+bore('motor_room','z','[0, 0]',47.2,920,952,'허리 회전 액추에이터 자리')+bore('collar_room','z','[0, 0]',77.6,920,936,'골반 목이 들어와 도는 자리')
_e=[(0,WZ)]+[(-120*math.cos(math.radians(a)),WZ+120*math.sin(math.radians(a))) for a in(38,55,75,95,115,140)]
for s_,k in(('l',1),('r',-1)): b+=pcut('ear_'+s_,'x',_e,*sorted((62.4*k,72.6*k)),'가슴에서 내려온 귀가 앞뒤로 도는 자리' if k>0 else None)+bore('ear_end_'+s_,'x',f'[0, {WZ}]',14,*sorted((62.4*k,72.6*k)))
part('waist_knit','배 천',b+fz('waist',[0,0,930]),TPU,G,150,KNM,KNO)
LOWB=lambda R,ph:[(round(float(R*math.cos(math.radians(a))),2),round(float(830-R*math.sin(math.radians(a))),2)) for a in np.linspace(ph,48,10)]+[(50,750),(130,750),(130,round(float(830-R*math.sin(math.radians(ph))),2))]   # rounds the lower back edge about the hip axis
# pelvis top follows the slimmer waist; a round collar runs up inside the belly cloth
SEAT[:3]=[[923.0,0,0,96.6,40,86.6,.1],[911,0,0,101.6,40,86.8,.12],[898,0,0,110.6,40,87.2,.18]]
PR[:3]=[[923.0,0,0,95.6,81,86.6,.1],[911,0,0,100.4,80,86.8,.1],[895,0,0,107.6,77.4,87.2,.1]]
_a=_i.index("PB=[r[:5]"); _z=_i.index("# ---------- hip link 1"); _s=_i[_a:_z].replace('yz(47.4)','yz(47.9)').replace('yz(-47.4)','yz(-47.9)').replace("[[930.5]+SEAT[0][1:4]","[[924.5]+SEAT[0][1:4]").replace("part('pelvis_knit'","b+=pcut('low_back','x',LOWB(97.5,16),-60,60,'뒤 아래 모서리를 둥글립니다')+cyl('collar','z','[0, 0]',76,922.3,934.5,'배 천 안으로 올라가는 둥근 목')+bore('collar_room','z','[0, 0]',47.2,915,936)\npart('pelvis_knit'"); assert 'collar' in _s and '[[924.5]' in _s
_run(_s)
def hipring(ph,R,xc,x0=47.3,t=2.4,w=24,dr=27):
    c,sn=math.cos(math.radians(ph)),math.sin(math.radians(ph)); a=np.linspace(0,np.pi/2,11)
    o=[(x,R) for x in np.linspace(x0,xc-w,7)[:-1]]+[(xc-w+w*math.sin(q),R-dr+dr*math.cos(q)) for q in a]; i=[(xc-t-w+w*math.sin(q),R-t-dr+dr*math.cos(q)) for q in a[::-1]]+[(x,R-t) for x in np.linspace(xc-t-w,x0,7)[1:]]
    p=[o[0]]+o+[o[-1]]+[i[0]]+i+[i[-1],o[0]]
    return [[round(float(x),2),round(float(r*c),2),round(float(830+r*sn),2)] for x,r in p]
HIPS=[(-46,89.6,111),(-32,90.2,115),(-16,90.4,117.5),(0,90.4,118),(12,90.4,116.5),(24,90.4,112.5),(36,90.4,106.5),(48,90.3,101.5),(60,90.1,99),(74,90,99.5),(88,89.8,100),(102,89.6,99)]
_a=_i.index("b=shell('cloth',PR,d=0"); _z=_i.index("b=shell('fill'"); _s=_i[_a:_z]
_x="b+=cl('다리를 들어도 골반 옆이 드러나지 않게 고관절 축 둘레를 도는 천, 엉덩이 천이 그 위로 미끄러집니다')+'  let wrap_curves = ['+', '.join('['+', '.join(str(q) for q in hipring(*h))+']' for h in HIPS)+']\\n  wrap = sew([wrap_curves])\\n'\n"
_run(_s.replace("part('hip_knit'",_x+"part('hip_knit'").replace(TPU+",G,40",TPU+",G,60").replace("TPU,G,40","TPU,G,60"))
_a=_i.index("b=shell('seat',SEAT[2:]"); _z=_i.index("# soft knit that closes"); _s=_i[_a:_z]
for o,n in (("SEAT[2:]","SEAT[2:-1]+[[765.8]+SEAT[-1][1:]]"),("xz(-16.6)","xz(-13.4)"),("44.3,16,30.4","44.3,13,30.4"),("42.4,16,75.4","42.4,13,75.4"),("38.6,16,79.7","38.6,13,79.7"),("part('hip_seat'","b+=pcut('low_back','x',LOWB(97.5,16),40,170,'뒤 아래 모서리를 고관절 축 둘레로 둥글립니다')\npart('hip_seat'")): assert o in _s,o; _s=_s.replace(o,n)
_run(_s)

_a=_i.index("b=shell('fill'"); _z=_i.index("# ---------- hip link 2"); _s=_i[_a:_z]; assert '15.8,130)' in _s; _run(_s.replace('15.8,130)','13.2,130)'))
# ---------- 3. elbow: a smooth ivory cap level with the sleeves in place of the flat dark drum, fuller upper sleeve behind it, cloth over the front gap
b="""  // 위팔 소매와 아래팔 판 사이를 매끈하게 잇는 둥근 뚜껑. 팔꿈치 축 둘레로 둥글어서 굽혀도 모양이 그대로입니다
  sketch dome_plan on xz { half = path([210.4, 1020], line([210.4, 1051]), line([229.5, 1051]), spline([[233.8, 1048.6], [236.4, 1042.5], [237.9, 1032], [238.4, 1020]])) }
  drum = revolve(dome_plan, axis: x, at: 1020)
"""+bore('rod_room','x','[0, 1020]',29.4,218.2,230.8,'연결봉 머리가 도는 자리')+bore('dome_room','x','[0, 1020]',24.5,230,234.8,'가볍게 비운 속')+bore('fork_disc','x','[0, 1020]',24.2,209,218.3,'강철 갈래의 바깥 판 자리')+bore('foot_room','x','[0, 1020]',26.6,216.9,218.3)+pcut('fork_out','x',_fo,209,218.3)+pcut('base_room','x',[(-40,980),(40,980),(40,991.4),(-40,991.4)],209,228.6)+pcut('rod_open','x',ropen(ED,0,0,-120,31,R=60),218.2,230.8,'연결봉이 드나드는 열린 쪽')
part('elbow_cap','팔꿈치 바깥 뚜껑',b+fx('elbow_axis',[200,0,1020]),PA,W,16,SC,SHA)
KV2=KV2.replace('spline([[214, 1084], [229, 1054], [239, 1029]])','spline([[212, 1084], [222, 1054], [228, 1027]])').replace('[270, 1024]','[270, 1024]')
_a=_i.index("b=shell('plate',ARL([1233.6"); _z=_i.index("EA,EB=math.radians(33)"); _s=_i[_a:_z]; _o="[70, 1112], line([42, 1099]), spline([[26, 1086], [17, 1070], [12, 1056], [9.5, 1040]]), line([9.5, 1015]), line([70, 1015])"; assert _o in _s
_run(_s.replace(_o,"[70, 1072], line([50, 1068]), spline([[41, 1056], [36.5, 1044], [34.4, 1032]]), line([34, 1015]), line([70, 1015])").replace('뒤쪽 끝을 뾰족하게 모읍니다','뒤쪽 끝을 둥글게 모아 팔꿈치 뚜껑을 감쌉니다'))
# cloth inside the elbow now reaches down to the forearm edge, so no slot shows when the arm hangs
_a=_i.index("_low=[rotf(q,15,1.0)"); _z=_i.index("# crank, lever and rods"); _s=_i[_a:_z]
for o,n in (("rotf(q,15,1.0)","rotf(q,1.5,.5)"),("[(-45,975),(4,975),(4,999),(-45,999)]","[(-45,975),(4,975),(4,991.6),(-45,991.6)]"),("b+=pcut('inner_end','x',[(-60,960),(10,960),(10,1008),(-60,1008)],120,176.8)","b+=pcut('inner_end','x',[(-60,960),(10,960),(10,991.6),(-60,991.6)],120,176.8)+'  tail = cut(below: xy(985.5))\\n'+pcut('web_rest_in','x',[(-29,960),(29,960),(29,994),(24,1012),(-24,1012),(-29,994)],176.7,184.5)+pcut('web_rest_out','x',[(-29,960),(29,960),(29,994),(24,1012),(-24,1012),(-29,994)],209.9,218.4)+pcut('boss_rest','x',[(-17,960),(29,960),(29,1001),(-17,1001)],218.3,231.6)")):
    assert o in _s,o; _s=_s.replace(o,n)
_run(_s)
# ---------- 5. feet: the sole stands out a little like a welt
_a=_i.index("b=shoe('신발과 같은 몸을"); _z=_i.index("# ---------- waist"); _s=_i[_a:_z]
for o,n in (("b=shoe('신발과 같은 몸을 잘라 옆면이 이어집니다')","b=shell('upper',FR,d=1.3,axis='y',n=37,cm='신발보다 조금 넓게 나온 밑창')"),): assert o in _s,o; _s=_s.replace(o,n)
_run(_s)
