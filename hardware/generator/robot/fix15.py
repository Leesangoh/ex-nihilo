p=open('parts5.py').read()
def T(x,y,n=1):
    global p
    assert p.count(x)==n,(p.count(x),x[:100]); p=p.replace(x,y)
T("s+=bore('rod_room','x','[0, 1020]',30.2,218.1,240,'연결봉 머리가 지나는 자리')+","s+=pcut('base_low','x',[(-24,989.6),(24,989.6),(24,992),(-24,992)],218.1,240,'연결봉 머리가 지나는 자리')+")
T("d.pin/2+2.3,*[round(v,2) for v in s1]","d.pin/2+(4 if d is KD else 3.5),*[round(v,2) for v in s1]")
T("31.6]","31]",2); T("31.9)","31.3)",2); T("FZ0,FZ1+.4,'강철","FZ0,1003,'강철")
T("[(0,1017.2),(-19.6,988),(-26.6,987.4),(-38,969)","[(0,1017.2),(-7,988),(-26.6,987.4),(-38,969)")
i=p.index("b+=cyl('drum','x','[0, 1020]',DE,210.4"); j=p.index("b+=bore('knit_room','x','[0, 1020]',28.8")
p=p[:i]+p[j:]
i=p.index("b=cyl('disc','x','[0, 1020]',DE,230.8"); j=p.index("part('elbow_cap'")
p=p[:i]+r'''_fo=[(y*1.012,z+(.4 if z>990 else -.6)) for y,z in LEV]
b=cyl('drum','x','[0, 1020]',DE,210.4,232.1,'바깥쪽 팔꿈치를 덮고 연결봉 머리를 감싸는 둥근 통')+"  soft = chamfer(edges(drum.end, drum.sides), 1)\n"+bore('rod_room','x','[0, 1020]',29.9,218.2,230.8,'연결봉 머리가 도는 자리')+bore('fork_disc','x','[0, 1020]',24.2,209,218.3,'강철 갈래의 바깥 판 자리')+pcut('fork_out','x',_fo,209,218.3)+pcut('base_room','x',[(-40,980),(40,980),(40,991.4),(-40,991.4)],209,228.6)+pcut('rod_open','x',ropen(ED,0,0,-120,31,R=60),218.2,230.8,'연결봉이 드나드는 열린 쪽')
'''+p[j:]
T("fx('elbow_axis',[200,0,1020]),PA,G,4,SC,SHA)","fx('elbow_axis',[200,0,1020]),PA,G,10,SC,SHA)")
T("(-45,999)],209.9,280)","(-45,999)],120,280)")
open('parts5.py','w').write(p)
