p=open('parts5.py').read()
def T(x,y,n=1):
    global p
    assert p.count(x)==n,(p.count(x),x[:100]); p=p.replace(x,y)
# ---- knee: 9 mm lever plate
T("KXL=H-26.5 ","KXL=H-23.1 "); T("KD,H-41,KXL,-1,5.6,5.6,29","KD,H-41,KXL,-1,5.6,9.0,29")
T("DR+1.2,20,H-26,'정강이","DR+1.2,20,H-22.6,'정강이"); T("'무릎 축 구멍')+bore('needle_in','x','[0, 460]',14,H-27,H-12.6,","'무릎 축 구멍')+bore('needle_in','x','[0, 460]',14,H-23,H-9.4,"); T("[H-19.3,0,460]","[H-16.1,0,460]")
T("DR+2.2,H-47,H-26,","DR+2.2,H-47,H-22.8,"); T("DR+.7,20,H-25.8,","DR+.7,20,H-22.4,"); T("(60,360),(-10,360)],20,H-25.8)","(60,360),(-10,360)],20,H-22.4)")
T("DR,H-46.4,H-26.4,","DR,H-46.4,H-22.9,"); T("33.2,H-32.2,H-26.2,","33.2,H-32.2,H-22.8,"); T("(-23.2,377.8)],H-32.2,H-26.4)","(-23.2,377.8)],H-32.2,H-23)"); T("36.5,H-26.4,H+22,","36.5,H-22.9,H+22,")
T("2.6,H-27,H-13,","2.6,H-24,H-10,"); T("DR+1.4,0,H-25,","DR+1.4,0,H-22,"); T("DR+.8,0,H-25,","DR+.8,0,H-22,")
# ---- elbow: one steel fork, two plates on a base, screwed on top of the forearm
T("KNOB","KNOB",p.count("KNOB")); T("_kr=lambda t:KF+(33.2-KF)*","_kr=lambda t:KF+(28-KF)*")
T("24.8,179.4,186.8,'아래팔","24.8,176.9,184.3,'아래팔"); T("WEB,179.4,186.8,","WEB,176.9,184.3,"); T("WEB,212.6,280)","WEB,210.1,280)"); T("DE+1.2,212.6,280,","DE+1.2,210.1,280,")
T("5.2,186,213,'팔꿈치 축 구멍')+bore('needle_a','x','[0, 1020]',7,186,199.2,'바늘 베어링 자리')+bore('needle_b','x','[0, 1020]',7,200.2,213.4)","5.2,184,211,'팔꿈치 축 구멍')+bore('needle_a','x','[0, 1020]',7,184,196.7,'바늘 베어링 자리')+bore('needle_b','x','[0, 1020]',7,197.7,210.6)")
T("fx('bearing_in',[193,0,1020])+fx('bearing_out',[206.4,0,1020])","fx('bearing_in',[190.5,0,1020])+fx('bearing_out',[203.9,0,1020])")
T("DE+1.9,212.6,231.5,","DE+1.9,210.1,231.5,"); T("24.9,179.2,187)+pcut('web_way','x',WR,179.2,187)","24.9,176.7,184.5)+pcut('web_way','x',WR,176.7,184.5)") if "b+=bore('lug_room','x','[0, 1020]',24.9,179.2,187)+pcut('web_way','x',WR,179.2,187)" in p else T("bore('lug_room','x','[0, 1020]',24.9,179.2,187)+pcut('web_way','x',WR,179.2,187)","bore('lug_room','x','[0, 1020]',24.9,176.7,184.5)+pcut('web_way','x',WR,176.7,184.5)")
T("WR,212.3,218.4)","WR,209.9,218.4)"); T("DE+.5,212.4,280)","DE+.5,209.9,280)"); T("(-45,999)],212.4,280)","(-45,999)],209.9,280)"); T(",120,179.3)+bore('lug_room'",",120,176.8)+bore('lug_room'")
i=p.index("LEV=[(-23,1010)"); j=p.index("rod('elbow_rod',")
p=p[:i]+r'''LEV=[(-22.5,1010),(22.5,1010),(27,993),(27,987),(-25.4,987),(-25.4,993)]
s,a_,b2_,pA,pB,ctr,ml=twin('elbow_crank','elbow_lever','팔꿈치',ED,223.6,210.6,1,4.4,7.5,20,4,(67.5,112.5,247.5,292.5),3,26,23.8,LEV,75,250,8)
FZ0,FZ1=986.4,991.0
EB_=[(224,16),(224,-16),(176,16),(176,-16),(189.5,27.2),(203.5,27.8)]
s+=f"  sketch inner_plan on yz(177.5) {{ outline = circle(r: 23.8, center: [0, 1020]) + polygon({[[u,v] for u,v in LEV]}, corner: 3) }}\n  inner = extrude(inner_plan, 6.3)\n  // 두 판을 잇고 아래팔 위에 얹히는 바닥판\n  sketch base_plan on xy({FZ0}) {{ outline = polygon([[172, -19], [177.5, -25.4], [222.5, -25.4], [228.2, -19], [228.2, 19], [219, 28.5], [212, 31.6], [184, 31.6], [177, 28.5], [172, 19]], corner: 3) }}\n  base = extrude(base_plan, {FZ1-FZ0:g})\n"
s+=bore('rod_room','x','[0, 1020]',30.2,218.1,240,'연결봉 머리가 지나는 자리')+bore('cheek_room','x','[0, 1020]',28.6,165,177.5)
s+="  // 바닥판과 옆 판이 만나는 안쪽을 둥글립니다\n  root_c = fillet(edges(base.end, disc.start), 2)\n  root_d = fillet(edges(base.end, inner.end), 2)\n"
for i_,(u,v) in enumerate(EB_): s+=bore(f'bolt_{i_+1}','z',f'[{u}, {v}]',2.1,980,1000,'아래팔에 조이는 M4 볼트 여섯 개' if i_==0 else None)
part('elbow_lever','팔꿈치 강철 갈래',s+bore('axle_hole','x','[0, 1020]',5,170,b2_+1,'팔꿈치 축 구멍')+fx('elbow_axis',[200,0,1020])+fx('pin_low',[ctr,round(pA[0],3),round(pA[1],3)])+fx('pin_low_b',[ctr,round(pB[0],3),round(pB[1],3)]),ST,'#8C9196',ml,'made by machine then heat_treat',['made by forge then machine then heat_treat'])
'''+p[j:]
T("5,180.2,218)+fx('elbow_axis'","5,177.7,218)+fx('elbow_axis'")
i=p.index("b+=cyl('drum','x','[0, 1020]',DE,212.9"); j=p.index("b+=bore('motor_pocket','z','[200, 0]',24.8,822.4,986.2")
p=p[:i]+r'''b+=cyl('drum','x','[0, 1020]',DE,210.4,230.8,'바깥쪽 팔꿈치 통, 연결봉 머리를 감쌉니다')+bore('cap_seat','x','[0, 1020]',DE+.3,230.8,280,'둥근 뚜껑 자리')
b+=bore('knit_room','x','[0, 1020]',28.8,120,210.4,'위팔 끝이 도는 자리')+bore('fork_disc','x','[0, 1020]',24.2,209,219,'강철 갈래의 바깥 판 자리')+pcut('fork_out','x',[(y*1.012,z+(.4 if z>990 else -.6)) for y,z in LEV],210.4,218.3)+pcut('fork_in','x',[(y*1.012,z+(.4 if z>990 else -.6)) for y,z in LEV],177.3,184)
b+=pcut('fork_seat','z',[(171.7,-19.2),(177.3,-25.7),(222.7,-25.7),(228.5,-19.2),(228.5,19.2),(219.2,28.8),(212.1,31.9),(183.9,31.9),(176.8,28.8),(171.7,19.2)],FZ0,FZ1+.4,'강철 갈래의 바닥판이 얹히는 자리')
b+=bore('rod_room','x','[0, 1020]',29.9,218,280,'연결봉 머리가 도는 자리')+pcut('rod_open','x',ropen(ED,0,0,-120,31,R=60),218,280,'연결봉이 드나드는 열린 쪽')
for i_,(u,v) in enumerate(EB_): b+=bore(f'tap_{i_+1}','z',f'[{u}, {v}]',1.7,972,988,'강철 갈래를 잡는 나사 자리' if i_==0 else None)
'''+p[j:]
T("34.8,120,212.4,'둥근","30,120,210.2,'둥근"); T("DE+.8,212,280,'둥근 팔꿈치 통을","DE+.8,210,280,'둥근 팔꿈치 통을"); T("DE+1.6,212,280,","DE+1.6,209.8,280,")
open('parts5.py','w').write(p)
t=open('mktests.py').read(); i=t.index("levert('elbow_lever_158'"); t=t[:i]+"levert('elbow_lever_158','팔꿈치 갈래 158 N·m',E_,'main.asm#elbow_lever_l',158,1.3,'elbow_lever',[[u,v,988.5] for u,v in((224,16),(224,-16),(176,16),(176,-16),(189.5,27.2),(203.5,27.8))])\n"
t=t.replace("[[92-29.3,u,v] for u,v","[[92-27.5,u,v] for u,v")
open('mktests.py','w').write(t)
