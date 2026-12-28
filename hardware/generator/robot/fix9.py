p=open('parts5.py').read()
def T(x,y,n=1):
    global p
    assert p.count(x)==n,(p.count(x),x[:90]); p=p.replace(x,y)
# rods lean 4 to 5 degrees: crank face steps back under them, caps move out
T("    s+=bore('centre','x',","""    dirs=(0,d.lim[1]) if d is KD else (0,d.lim[0]); tl_=abs(d.top-d.bot)/d.L; face=b_ if sgn>0 else a; g0=(d.t/2 and abs(d.top-face)-d.t/2)-.3; sm=d.r*math.cos(math.radians(27))+rc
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
            pl_=face if sgn>0 else a+dep; s+=("  // 기울어진 연결봉이 스치지 않게 단계로 낮춘 면\\n" if n_==k_==0 else '')+f"  sketch step_{w_}{k_+1}_plan on yz({(face if sgn>0 else face+dep):.3f}) {{ outline = polygon({[[round(u,2),round(v,2)] for u,v in poly]}) - circle(r: {r_:.2f}, center: [{qq[0]:.3f}, {qq[1]:.3f}]) }}\\n  step_{w_}{k_+1} = cut(step_{w_}{k_+1}_plan, depth: {dep:.3f})\\n"
    s+=bore('centre','x',""")
T("DR,H-45.3,H-43.9","DR,H-47.8,H-46.4"); T("DR,H-43.9,H-26.4,","DR,H-46.4,H-26.4,"); T("DR+.3,20,H-43.9,","DR+.3,20,H-46.4,"); T("DR+2.2,H-44.6,H-26,","DR+2.2,H-47,H-26,")
T("DE,228.7,230.1,","DE,230.3,231.6,"); T("DE,212.9,228.7,","DE,212.9,230.3,"); T("DE+.3,228.7,280,","DE+.3,230.3,280,"); T("DE+1.9,212.6,229.6,","DE+1.9,212.6,231,")
T("'팔꿈치',ED,223.6,213.1,1,4.4,5.0,20,4,(67.5,112.5,247.5,292.5),3,31,23.6","'팔꿈치',ED,223.6,213.1,1,4.4,5.0,20,4,(67.5,112.5,247.5,292.5),3,26,23.6")
T("[(y*1.006,z+(.2 if z>988 else -.2)) for y,z in LEV]","[((abs(y)+(-.25 if abs(y)==21.5 else .25))*(1 if y>0 else -1),z+(.2 if z>988 or z==987 else -.2)) for y,z in LEV]")
# ---- upper arm: the white sleeve now runs up to the shoulder cap, so the turning joint hides under the cap edge
i=p.index("_up=_tab("); j=p.index("def ARU(")
p=p[:i]+"""_up=_tab([(1240,202.2,50.1,51.4,52,.05),(1222,201,48.4,49,49.4,.03),(1205,200.3,47.7,47.9,48,.01),(1190,200,47.5,47.5,47.6,0)])
_lo=_tab([(1236,200,45.6,45.6,45.6,0),(1205,200,45.6,45.6,45.6,0),(1184,200,45.6,45.6,45.7,.02),(1167,199.6,45.1,45.6,46.3,.14),(1152,198.8,43,45.5,46.6,.34),(1138,198.3,41.6,45.2,46.8,.46),(1121,198.1,41.1,44.8,46.3,.5),(1100,198.8,40.5,42.4,44.2,.42),(1084,199.6,39.2,38.6,40.6,.3),(1066,200.2,37.2,34.8,36.6,.2),(1050,200.4,35.6,32.9,34.2,.15),(1034,200.2,33,31.6,32.8,.11),(1010,200,30.6,30.4,31.6,.10)])
"""+p[j:]
T("[_lo(min(z,1164)) if","[_lo(min(z,1236)) if")
i=p.index("b=shell('core',ARU([1236,1222"); j=p.index("  // 도는 바깥 고리를 비켜")
p=p[:i]+"b=cyl('core','z','[200, 0]',44.9,1180,1236.4,'회전 액추에이터를 감싸는 둥근 통, 흰 소매가 이 둘레를 돕니다')+cyl('sleeve','z','[200, 0]',35,1168.8,1182,'팔 회전 베어링 안쪽 고리가 앉는 목')+cyl('shoulder_step','z','[200, 0]',39,1178.95,1182)+\""+p[j:]
i=p.index("SLEEVE_EDGE='"); j=p.index("b=cyl('core','z'")
p=p[:i]+"SLEEVE_EDGE='[110, 1236], line([160, 1236]), line([174, 1232]), spline([[200, 1221], [226, 1208], [250, 1199]]), line([262, 1195]), line([262, 1140]), line([110, 1140]), line([110, 1236])'\n"+p[j:]
i=p.index("b=shell('plate',ARU("); j=p.index("b+=pcut('stripe','y',fan(")
p=p[:i]+"""b=shell('plate',ARU([1345.4,1343,1338,1330,1319,1305,1290,1270,1254,1240,1230,1222,1213,1205,1196]),d=1.4,cm='어깨를 덮는 둥근 판, 바깥쪽이 뾰족하게 내려옵니다')+ball('socket',200,1290,54.4,'어깨 공 자리','cut')
b+=bore('sleeve_room','z','[200, 0]',47.6,1150,1234.6,'위팔의 흰 소매가 안에서 도는 자리')+bore('top_seat','z','[200, 0]',44.9,1230,1236.5,'위팔 윗통이 붙는 자리')
"""+p[j:]
i=p.index("b=shell('plate',ARL("); j=p.index("part('elbow_plate'")
p=p[:i]+"""KV2='[130, 1360], line([130, 1238]), line([173, 1238]), spline([[176, 1195], [185, 1150], [199, 1113]]), spline([[214, 1084], [229, 1054], [239, 1029]]), line([270, 1024]), line([270, 1360])'
b=shell('plate',ARL([1233.6,1220,1205,1192,1184,1175,1167,1160,1152,1145,1138,1130,1121,1110,1100,1084,1074,1062,1050,1038,1026]),d=1.4,cm='어깨 끝에서 팔꿈치까지 한 장으로 이어지는 흰 소매')+hollow('plate_in',ARL([1236,1220,1205,1192,1184]),-.2)+hollow('plate_low',ARL([1184.5,1175,1167,1160,1152,1145,1138,1130,1121,1110,1100,1084,1074,1062,1050,1038,1022]),-1,cm=None)
b+=keep('front_view','y',KV2,'안쪽은 천으로 남깁니다')+pcut('front_crease','x',[(y-.6,z) for y,z in CREASE],120,280,'팔을 끝까지 굽힐 때 아래팔이 들어오는 자리')
"""+p[j:]
T("b=shell('core',ARL([1163.4,1152,1138,","b=shell('core',ARL([1168,1160,1152,1145,1138,")
open('parts5.py','w').write(p)
s=open('body5.py').read(); s=s.replace("(510,-4.5,0,45.7,","(510,-4.7,0,45.9,").replace("(460,-4.1,0,42.1,","(460,-4.9,0,42.7,").replace("(420,-3.3,0,42.3,","(420,-3.8,0,42.8,"); open('body5.py','w').write(s)
