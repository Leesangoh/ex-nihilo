p=open('parts5.py').read()
i=p.index('# ---------- thigh\n'); j=p.index('# ---------- ankle, foot')
new=r'''# ---------- thigh
from legdrive import K as KD,E_ as ED,pin as DP
KA,KB=math.radians(33),math.radians(55); KC=KD.c; XM=3.0
tkA,tkB=math.tan(KA),math.tan(KB)
xc=lambda z:KD.bot+(KD.top-KD.bot)*(z-460)/195      # centre plane of the rods at height z
DR=41.0                                             # round knee drum on the inner side, holds the rod ends
b=shell('core',LR([764,740,710,680,650,620,585,550,515,485,455,425,395,365]),d=-.6,n=37,cm='허벅지 천 겉면')
_kn=[(round(33*math.sin(math.radians(t)),1),round(460-33*math.cos(math.radians(t)),1)) for t in range(-66,34,6)]
HEM=[(-140,458-140*.36)]+_kn+[(140,458-140*tkB),(140,250),(-140,250)]
BACKP=[(24.5,512),(40,545),(62,574),(110,600),(110,330),(30,400)]
BACK=[(round(33.2*math.sin(math.radians(t)),1),round(460-33.2*math.cos(math.radians(t)),1)) for t in range(24,152,6)]+BACKP
b+=pcut('hem','x',HEM,20,180,'둥근 무릎 끝')+pcut('knee_back','x',BACK,20,180,'무릎 뒤는 접히는 천으로 남깁니다')
b+=pcut('cheek_out','y',[(H+33.4,380),(180,380),(180,472),(H+32.6,472),(H+32.6,454),(H+33.4,452)],-90,90,'정강이 바깥쪽을 비켜 가는 옆면')
b+=bore('drum_room','x','[0, 460]',DR+1.2,20,H-26,'정강이 안쪽 무릎 통이 도는 자리')
b+=bore('motor_pocket','x','[%g, %g]'%KC,61.8,H-14,H+48+XM,'무릎 액추에이터 자리')+bore('motor_nose','x','[%g, %g]'%KC,58.2,H-34,H-13.5)+bore('motor_front','x','[%g, %g]'%KC,53.2,H-42.6,H-33.5)
b+=bore('yaw_pocket','z',f'[{H}, 0]',35.6,727.8,765,'다리 회전 액추에이터 자리')+bore('yaw_seat','z',f'[{H}, 0]',43,746,766,'다리 회전 베어링 바깥 고리 자리')
b+=pcut('rod_way','y',[(xc(662)-6.2,662),(xc(662)+6.2,662),(xc(470)+6.2,470),(xc(470)-6.2,470)],-33,34,'곧은 연결봉 두 개가 오르내리는 길')
b+=bore('lug_room','x','[0, 460]',34.6,H+11.4,H+20.5,'정강이 바깥 판이 도는 자리')+bore('crank_room','x','[%g, %g]'%KC,40.2,KD.top-6.2,H-41.6,'크랭크와 연결봉 머리가 도는 자리')
b+=bore('axle_hole','x','[0, 460]',7.6,H-30,H+30.6,'무릎 축 구멍')+bore('needle_in','x','[0, 460]',14,H-27,H-12.6,'바늘 베어링 자리')+bore('needle_out','x','[0, 460]',14,H-2,H+12)
part('thigh','허벅지',b+bore('pelvis_room','x','[0, 830]',73,30,56.6,'골반 통을 비켜 갑니다')+fz('yaw',[H,0,740])+frame('knee_unit',[H+45.4+XM,*KC],[-1,0,0],[0,-1,0])+fx('crank',[H-41,*KC])+fx('knee_axis',[H,0,460])+fx('bearing_in',[H-19.3,0,460])+fx('bearing_out',[H+4.7,0,460]),AL,G,650,AK,AKA)
b=shell('cloth',LR([570,545,520,500,480,460,440,420,400,380,366]),d=-.9,n=37,cm='무릎 뒤 천')+cyl('drum_cover','x','[0, 460]',DR+2.2,H-44.6,H-26,'안쪽 무릎 통 뒤를 덮는 천')+pcut('hem','x',[(0,458),(-140,458-140*.36),(-140,250),(140,250),(140,458-140*tkB)],20,180)
_bk=[(round(33.5*math.sin(math.radians(t)),1),round(460-33.5*math.cos(math.radians(t)),1)) for t in range(24,152,6)]+[(BACKP[0][0]+.5,BACKP[0][1]+.6),(BACKP[1][0]+.4,BACKP[1][1]+.6),(BACKP[2][0]+.3,BACKP[2][1]+.7),(110,600.7),(110,330),(30,400)]
b+="  // 무릎 뒤쪽만 남깁니다\n  sketch back_plan on yz { outline = polygon("+repr([list(q) for q in _bk])+") }\n  back = cut(back_plan, outside: true)\n"
b+=bore('drum_room','x','[0, 460]',DR+.7,20,H-25.8,'정강이 안쪽 무릎 통 자리')+pcut('rod_way','y',[(xc(560)-6.2,560),(xc(560)+6.2,560),(xc(470)+6.2,470),(xc(470)-6.2,470)],10,33.6)
part('knee_knit','무릎 뒤 천',b+fz('yaw',[H,0,740]),TPU,G,30,'made by injection_mold then "knit cover"',['made by print, material "TPU" (density: 1200 kg/m3)'])
def plate(rowf,zs,t,ti,crease,ridge,n=33):
    ins=[zs[0]+3]+zs[1:-1]+[zs[-1]-3]
    return shell('plate',rowf(zs),d=t,n=n,crease=crease,ridge=ridge,cm='얇은 흰 판의 겉면, 긴 모서리 하나가 빛을 받습니다')+hollow('plate_in',rowf(ins),ti,n=n,crease=crease,ridge=ridge)
b=plate(LR,[909,896,880,860,835,805,770,730,690,650,605,560,515,475,440,400],2.4,-.2,[315],.045)
b+=keep('leaf','y',f'[{H-90}, 380], line([{H-90}, 578]), spline([[{H-54}, 640], [{H-34}, 700], [{H-10}, 770], [{H+10}, 835], [{H+20}, 880], [{H+24}, 911]]), line([{H+90}, 911]), line([{H+90}, 380])','골반 옆으로 뾰족하게 올라가는 잎 모양')
b+=keep('back_line','x','[-110, 388.6], line([0, 460.5]), line([30, 503]), spline([[25, 600], [23, 690], [17, 740], [4, 785], [-6, 835], [-11, 880], [-14, 911]]), spline([[-40, 884], [-65, 836], [-110, 760]])','뒤쪽은 천으로 남깁니다')
part('thigh_plate','허벅지 갑옷판',b+bore('drum_room','x','[0, 460]',DR+1.4,0,H-25,'둥근 무릎 통을 비켜 갑니다')+fz('yaw',[H,0,740]),PA,W,130,SC,SHA)
# knee drive: crank with two pins on the motor, two straight rods, lever with two pins on the shin
ST='"4340 steel" (density: 7850 kg/m3, modulus: 205 GPa, yield: 1080 MPa)'
def twin(fn_c,fn_l,title,d,xf,xl,sgn,tc,tl,bolt_r,bolt_d,bolts,dowel_d,rc,rl,web,m_c,m_l,wall):
    """crank and lever plates with two pins each. xf: motor face, xl: far face of the lever plate; sgn: side of the pins"""
    out={}
    for which,x0,t,r,base,zc in((fn_c,xf,tc,rc,'c',d.c),(fn_l,xl,tl,rl,'a',d.a)):
        a,b_=sorted((x0,x0+sgn*t)); pA,pB=DP(d,0,base),DP(d,1,base); ctr=d.top if base=='c' else d.bot; Bw=10 if d is KD else 9; e=x0+sgn*t
        s="  // "+("액추에이터 출력에 붙는 판, 핀 두 개가 서로 반대편에 있습니다" if base=='c' else "아래쪽 뼈대에 붙는 판, 핀 두 개가 위 크랭크와 나란합니다")+"\n"
        if base=='c': s+=f"  sketch disc_plan on yz({a:g}) {{ disc = circle(r: {r}, center: [{zc[0]:g}, {zc[1]:g}]) }}\n  disc = extrude(disc_plan, {t:g})\n"
        else: s+=f"  sketch disc_plan on yz({a:g}) {{ outline = circle(r: {r}, center: [{zc[0]:g}, {zc[1]:g}]) + polygon({[[round(u,2),round(v,2)] for u,v in web]}, corner: 3) }}\n  disc = extrude(disc_plan, {t:g})\n"
        for n,q in(('a',pA),('b',pB)):
            c=f'[{q[0]:.3f}, {q[1]:.3f}]'; s1=sorted((e-sgn*1,ctr-sgn*(Bw/2))); s2=sorted((e-sgn*1,ctr+sgn*(Bw/2+.5)))
            s+=cyl('foot_'+n,'x',c,d.pin/2+2,*[round(v,2) for v in s1],'핀 뿌리 턱' if n=='a' else None)+cyl('pin_'+n,'x',c,d.pin/2,*[round(v,2) for v in s2],'연결봉 핀' if n=='a' else None)
        out[which]=(s,a,b_,pA,pB,ctr)
    s,a,b_,pA,pB,ctr=out[fn_c]; k=1
    for i_,an in enumerate(bolts):
        t=math.radians(d.pa+an); c=f'[{d.c[0]+bolt_r*math.sin(t):.2f}, {d.c[1]+bolt_r*math.cos(t):.2f}]'; s+=bore(f'bolt_{i_+1}','x',c,bolt_d/2+.2,a-1,b_+1,'출력 볼트 네 개' if i_==0 else None)
    for i_,an in enumerate((45,135,225,315)):
        t=math.radians(d.pa+an); c=f'[{d.c[0]+bolt_r*math.sin(t):.2f}, {d.c[1]+bolt_r*math.cos(t):.2f}]'; s+=bore(f'dowel_{i_+1}','x',c,dowel_d/2,a-1,b_+1,'토크를 받는 맞춤 핀 네 개' if i_==0 else None)
    s+=bore('centre','x',f'[{d.c[0]:g}, {d.c[1]:g}]',wall,a-1,b_+1,'무게를 더는 구멍')
    part(fn_c,title+' 크랭크',s+fx('crank',[xf,*d.c])+fx('pin_top',[d.top,round(pA[0],3),round(pA[1],3)])+fx('pin_top_b',[d.top,round(pB[0],3),round(pB[1],3)]),ST,'#8C9196',m_c,'made by machine then heat_treat',['made by forge then machine then heat_treat'])
    return out[fn_l]+(m_l,)
def rod(fn,title,d,mass):
    A,B_=DP(d,0,'c'),DP(d,0,'a'); ym=(A[0]+B_[0])/2; h=d.t/2; dz=1.0
    # the shank lies on the straight line between the two eye centres
    s=f"""  // 두 눈 중심을 곧게 잇는 연결봉이라 힘이 봉을 따라 똑바로 지나갑니다
  sketch rod_plan on xz({-(ym+d.w/2):.3f}) {{ rod = polygon([[{d.top-h:.2f}, {A[1]:.2f}], [{d.top+h:.2f}, {A[1]:.2f}], [{d.bot+h:.2f}, {B_[1]:.2f}], [{d.bot-h:.2f}, {B_[1]:.2f}]]) }}
  rod = extrude(rod_plan, {d.w:g})
"""
    s+=cyl('top_eye','x',f'[{A[0]:.3f}, {A[1]:.3f}]',d.eye,d.top-h,d.top+h)+cyl('low_eye','x',f'[{B_[0]:.3f}, {B_[1]:.3f}]',d.eye,d.bot-h,d.bot+h)
    br=11 if d is KD else 9.5
    s+=bore('top_seat','x',f'[{A[0]:.3f}, {A[1]:.3f}]',br,d.top-9,d.top+9,'구면 베어링 자리')+bore('low_seat','x',f'[{B_[0]:.3f}, {B_[1]:.3f}]',br,d.bot-9,d.bot+9)
    part(fn,title,s+fx('pin_top',[d.top,round(A[0],3),round(A[1],3)])+fx('pin_low',[d.bot,round(B_[0],3),round(B_[1],3)]),ST,'#8C9196',mass,'made by machine then heat_treat',['made by forge then machine'])
KXL=H-26.5   # far face of the knee lever
s,a_,b2_,pA,pB,ctr,ml=twin('knee_crank','knee_lever','무릎',KD,H-41,KXL,-1,5.6,5.6,29,6,(67.5,112.5,247.5,292.5),5,36.5,33,[(-22,450),(22,450),(23,378),(-23,378)],150,230,16)
LB=[(-14,418),(14,418),(-16,401),(16,401),(-15,385),(15,385)]
for i_,(u,v) in enumerate(LB): s+=bore(f'bolt_{i_+1}','x',f'[{u}, {v}]',3.1,a_-1,b2_+1,'정강이에 조이는 M6 볼트 여섯 개' if i_==0 else None)
part('knee_lever','정강이 무릎 판',s+bore('axle_hole','x','[0, 460]',7.5,a_-1,b2_+1,'무릎 축 구멍')+fx('knee_axis',[H,0,460])+fx('pin_low',[ctr,round(pA[0],3),round(pA[1],3)])+fx('pin_low_b',[ctr,round(pB[0],3),round(pB[1],3)]),ST,'#8C9196',ml,'made by machine then heat_treat',['made by forge then machine then heat_treat'])
rod('knee_rod','무릎 연결봉',KD,150)
part('knee_axle','무릎 축',cyl('axle','x','[0, 460]',7.5,H-32,H+30.4)+fx('knee_axis',[H,0,460]),ST,'#8C9196',85,'made by turn then heat_treat',['made by machine then heat_treat'])
b=cyl('disc','x','[0, 460]',DR,H-45.3,H-43.9,'안쪽 무릎을 덮는 둥근 뚜껑')+"  soft = chamfer(edges(disc.bottom, disc.sides), 1)\n"
part('knee_cap','무릎 안쪽 뚜껑',b+fx('knee_axis',[H,0,460]),PA,G,8,SC,SHA)
def sph(fn,title,di,do,B_i,B_o,des,mass):
    b=f"""  // 안쪽 공과 바깥 고리
  sketch inner_plan on xy({-B_i/2:g}) {{ inner = circle(d: {di+4.2:g}) - circle(d: {di:g}) }}
  inner = extrude(inner_plan, {B_i:g})
  sketch outer_plan on xy({-B_o/2:g}) {{ outer = circle(d: {do:g}) - circle(d: {di+3:g}) }}
  outer = extrude(outer_plan, {B_o:g})
"""
    part(fn,title,b+fz('seat',[0,0,0]),'"52100 steel" (density: 7810 kg/m3)','#8C9196',mass,'bought',extra=f'  designation "{des}"\n  // rough: 안쪽 공과 바깥 고리를 한 덩어리로 그렸습니다\n')
sph('joint_12','구면 베어링 12',12,22,10,7,'spherical plain bearing GE 12, 12 x 22 x 10',17)
sph('joint_10','구면 베어링 10',10,19,9,6,'spherical plain bearing GE 10, 10 x 19 x 9',12)
# ---------- shin
_arc=lambda r,a,b_,n:[(round(r*math.sin(math.radians(t)),2),round(460+r*math.cos(math.radians(t)),2)) for t in np.linspace(a,b_,n)]
b=shell('core',LR([500,478,455,430,400,370,340,308,275,242,208,172,136,104,72]),d=-1.6,n=37,cm='정강이와 종아리 천 겉면')
b+=pcut('hem','x',[(0,456.8),(-140,456.8-140*.36),(-140,560),(140,560),(140,456.8-140*tkB)],20,180,'무릎 천과 만나는 윗단')
b+=cyl('drum','x','[0, 460]',DR,H-43.9,H-26.4,'안쪽 무릎 통, 연결봉 머리를 감쌉니다')+pcut('cap_seat','x',_arc(DR+.3,0,345,24),20,H-43.9,'둥근 뚜껑 자리')
b+=bore('rod_room','x','[0, 460]',39.7,H-60,H-32,'연결봉 머리가 도는 자리')+pcut('rod_open','x',[(0,460)]+_arc(80,-28,148,8),20,H-32,'연결봉이 드나드는 열린 쪽')
b+=bore('lever_disc','x','[0, 460]',33.2,H-32.2,H-26.2,'강철 판 자리')+pcut('lever_web','x',[(-22.2,452),(22.2,452),(23.2,377.8),(-23.2,377.8)],H-32.2,H-26.4)+pcut('lever_face','x',[(-25,440),(25,440),(25,376),(-25,376)],20,H-32.1,'강철 판을 조이는 쪽을 열어 둡니다')
b+=bore('knit_room','x','[0, 460]',36.5,H-26.4,H+22,'허벅지 끝이 도는 자리')+bore('knob_out','x','[0, 460]',33.7,H+20,180)+cyl('lug_l','x','[0, 460]',33.5,H+12,H+19.5,'무릎 축에 걸리는 바깥 판')
b+=f"  sketch web_plan on yz({H+12}) {{ web = polygon([[-20, 440], [20, 440], [26, 400], [-26, 400]]) }}\n  web = extrude(web_plan, 7.5)\n"+bore('axle_hole','x','[0, 460]',7.5,H+11,H+21,'무릎 축 구멍')
for i_,(u,v) in enumerate(LB): b+=bore(f'tap_{i_+1}','x',f'[{u}, {v}]',2.6,H-27,H-13,'강철 판을 잡는 나사 자리' if i_==0 else None)
b+=ball('ankle_room',H,90,28.5,'발목 공 자리','cut')
b+=scut('ankle_hem','x','[-70, 50], line([-70, 104]), spline([[-34, 99], [-16, 86], [0, 80], [16, 86], [34, 99], [70, 104]]), line([70, 50])',20,170,'앞뒤는 높고 옆은 낮은 밑단')
b+=bore('pitch_pocket','z',f'[{H+.5}, 9]',42.2,298.9,363.6,'발목 앞뒤 액추에이터 자리')+bore('roll_pocket','z',f'[{H+.3}, 4]',33.3,240.2,299.2,'발목 좌우 액추에이터 자리')+cab('z',(H+.5,9),40.5,345,363.6)+cab('z',(H+.3,4),32,284,299.2)+bore('rod_way','z',f'[{H}, 2]',9,105,242,'발목으로 내려가는 봉 자리')
b+="  // rough: 이 두 액추에이터에서 발목까지 잇는 봉은 그리지 않았습니다\n"
part('shin','정강이',b+fx('knee_axis',[H,0,460])+fzm('pitch_motor',[H+.5,9,331.3])+fzm('roll_motor',[H+.3,4,269.6])+fx('ankle',[H,0,90]),AL,G,450,AK,AKA)
b=plate(LR,[492,465,435,405,375,345,310,270,230,190,150,112,78],1.7,-1.2,[270],.05)
b+=keep('edge','x','[-110, 383.2], line([0, 454.6]), line([13, 436]), spline([[16, 400], [15, 310], [21, 215], [33, 140], [52, 100]]), line([52, 97]), spline([[33, 98], [16, 85.5], [0, 79.5], [-16, 85.5], [-33, 98], [-70, 104]]), line([-110, 104])','앞과 옆만 덮고 종아리 뒤는 천으로 남깁니다')
part('shin_plate','정강이 갑옷판',b+bore('drum_room','x','[0, 460]',DR+.8,0,H-25,'둥근 무릎 통을 비켜 갑니다')+fx('knee_axis',[H,0,460]),PA,W,110,SC,SHA)
'''
p=p[:i]+new+p[j:]
open('parts5.py','w').write(p)
s=open('body5.py').read()
old=s[s.index('(730,0.5,0,55.5'):s.index('(305,0.6,0,45,41')]
# inner width I and outer width O of the leg, measured from the leg centre
IO=[(730,57,57,67.8,82,.27),(690,61,58,69.3,81.5,.40),(650,61.6,58.8,69.2,80.5,.45),(605,59.6,55.4,64.8,70,.37),(560,54.8,48.6,57.8,58.5,.30),(510,50.2,41.2,49.8,48.5,.22),(460,46.2,38,44,42.5,.12),(420,45.6,39,42.2,43.6,.10),(385,45.5,43.2,41.6,52,.11),(345,46,46.4,41.4,59.5,.13)]
s=s.replace(old,'NEWROWS')
s=s.replace('NEWROWS',''.join('(%g,%g,0,%g,%g,%g,%g),'%(z,(o-i)/2,(o+i)/2,f,b,q) for z,i,o,f,b,q in IO)); open('body5.py','w').write(s)
