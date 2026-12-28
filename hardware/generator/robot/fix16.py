p=open('parts5.py').read()
def T(x,y,n=1):
    global p
    assert p.count(x)==n,(p.count(x),x[:100]); p=p.replace(x,y)
T("+bore('fork_disc','x','[0, 1020]',24.2,209,218.3,'강철 갈래의 바깥 판 자리')+pcut('fork_out','x',_fo","+bore('fork_disc','x','[0, 1020]',24.2,209,218.3,'강철 갈래의 바깥 판 자리')+bore('foot_room','x','[0, 1020]',26,216.9,218.3)+pcut('fork_out','x',_fo")
T("b+=bore('lever_disc','x','[0, 460]',33.2,H-32.2,H-22.8,'강철 판 자리')","b+=bore('lever_disc','x','[0, 460]',33.2,H-32.2,H-22.8,'강철 판 자리')+bore('foot_room','x','[0, 460]',35,H-32.2,H-30.9)")
T("b+=bore('knit_room','x','[0, 1020]',28.8,120,210.4,","b+=bore('drum_room','x','[0, 1020]',DE+.4,210.2,280)+bore('knit_room','x','[0, 1020]',28.8,120,210.4,")
T("if 985<z<1062: k_=math.sin(math.pi*(z-985)/77)**.6;","if 985<z<1097: k_=math.sin(math.pi*(z-985)/112)**.5;"); T("r[6]=round(r[6]+k_*.2,3)","r[6]=round(max(r[6],.2+k_*.24),3)")
T("(1084,199.6,39.4,38.8,40.8,.3),(1066,200.2,37.8,34.9,36.7,.25),(1050,200.4,36.3,32.9,34.2,.22)","(1084,199.6,39.4,38.8,40.8,.37),(1066,200.2,38,35.2,36.9,.37),(1050,200.4,36.6,33.2,34.6,.36)")
T("ST,'#8C9196',ml,'made by machine then heat_treat',['made by forge then machine then heat_treat'])\nrod('elbow_rod'","ST,'#383B3F',ml,'made by machine then heat_treat',['made by forge then machine then heat_treat'])\nrod('elbow_rod'")
T("RODE(1124,1030),-22.6,23.4)","RODE(1124,1030),-21.6,22.4)")
open('parts5.py','w').write(p)
