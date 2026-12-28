import json,sys,math
DST=sys.argv[1]; F=870.
sys.path.insert(0,'WORK/wmotor'); from w_final import A_,H_
hy,hz=A_,-H_
Bm=[(6.3,12.7),(-6.3,12.7),(0,-5.6)]
N=lambda v:[(f'{x:.0f} N' if abs(x)>.5 else 0) for x in v]
mm=lambda p:[(f'{x:.3f} mm' if abs(x)>1e-6 else 0) for x in map(float,p)]
def t(name,title,body,clamps,forces,target=1.5):
    json.dump(dict(title=title,format='5.0',target=target,body='main.asm#'+body,inputs=[],down=[0,0,0],clamps=[dict(name=n,faces=[mm(p) for p in ps]) for n,ps in clamps],forces=[dict(name=n,faces=[mm(p) for p in ps],supports=False,**k) for n,ps,k in forces]),open(f'{DST}/{name}.test.txt','w'),ensure_ascii=False,indent=1)
fo=lambda *v:dict(force=N(v))
hs=lambda z:[(f'볼트 {i+1}',[(*b,z)]) for i,b in enumerate(Bm)]
t('wr_cuff_pitch','손목 커프 앞뒤 최대','wrist_sleeve_l',hs(818.5),[('축 a',[(10.3,0,770)],fo(0,150,-F)),('축 b',[(-10.3,0,770)],fo(0,150,-F))])
fy=11/.0206; 
t('wr_cuff_both','손목 커프 앞뒤+회전 최대','wrist_sleeve_l',hs(818.5),[('축 a',[(10.3,0,770)],fo(0,150+fy,-F)),('축 b',[(-10.3,0,770)],fo(0,150-fy,-F))])
taps=[(f'손 나사 {i+1}',[(x,y,8.7)]) for i,(x,y) in enumerate([(11.24,11.24),(-11.24,11.24),(-11.24,-11.24),(11.24,-11.24)])]
horn=[(0,hy,hz)]; af=[(0,8.5,0)]; ab=[(0,-9.2,0)]
# front ear and horn share the pin line: forces on the hub, hand axes (z down, y front)
for nm,ang in(('p0',9.8),('p60u',65-5),('p60d',-55)):
    a=math.radians(ang); 
    if nm=='p0': d=(0,-math.sin(a),-math.cos(a))
    else: d=(0,-math.sin(a)*(-1),-math.cos(a))
    t('wr_hub_'+nm,'손 받침 앞뒤 최대 '+{'p0':'0도','p60u':'+60도','p60d':'-60도'}[nm],'hand_ball_l',taps,[('연결봉 핀',horn,fo(*[2*F*x for x in d])),('앞 축',af,fo(*[-F*x for x in d])),('뒤 축',ab,fo(*[-F*x for x in d]))])
t('wr_hub_side','손 받침 좌우+회전 최대','hand_ball_l',taps,[('연결봉 핀',horn,dict(force=N((0,0,1)),torque=[0,'14.4 N m',0])),('앞 축',af,fo(11/.0179,0,0)),('뒤 축',ab,fo(-11/.0179,0,0))])
t('wr_cross_both','손목 십자축 최대','wrist_ball_l',[('앞 부시',[(0,-6,770)]),('뒤 부시',[(0,6,770)])],[('축 a',[(5.8,0,770)],fo(0,fy+150,-F)),('축 b',[(-5.8,0,770)],fo(0,150-fy,-F))])
import numpy as np
from w_final import K,z0
dlo=np.array([K.b-12.7,-A_,-(z0-H_)]); n=dlo/np.linalg.norm(dlo)
t('wr_rod_pull','손목 연결봉 870 N 당김','wr_rod_p',[('위 공자리',[(0.5,3.46,0)])],[('아래 공자리',[(dlo[0]+.5,dlo[1]+4.97,dlo[2])],fo(*(F*n)))])
t('wr_rod_push','손목 연결봉 870 N 밀기','wr_rod_p',[('위 공자리',[(0.5,3.46,0)])],[('아래 공자리',[(dlo[0]+.5,dlo[1]+4.97,dlo[2])],fo(*(-F*n)))])
t('wr_piston_870','손목 피스톤 870 N','wr_piston[0]',[('멈춤 핀 앞',[(0,-4.5,9.8)]),('멈춤 핀 뒤',[(0,3.2,9.8)])],[('봉 핀 a',[(4.5,0,0)],fo(0,60,-F/2)),('봉 핀 b',[(-4.5,0,0)],fo(0,60,-F/2))])
wb=[(s*12.7+q*7.071,u*7.071) for s in(1,-1) for q in(1,-1) for u in(1,-1)]
t('wr_carrier_max','손목 도는 틀 최대','wr_carrier',[(f'XS 볼트 {k+1}',[(7.3*math.cos(math.radians(30+60*k)),7.3*math.sin(math.radians(30+60*k)),929)]) for k in range(6)],[(f'모터 볼트 {i+1}',[(*b,870)],fo(0,0,F/4)) for i,b in enumerate(wb)]+[(f'긴 볼트 {i+1}',[(*b,868)],dict(force=N((-11/.0125/3*b[1]/math.hypot(*b),11/.0125/3*b[0]/math.hypot(*b),-2*F/3)))) for i,b in enumerate(Bm)])
tp=[(224,16),(224,-16),(176,16),(176,-16),(189.5,27.2),(205.2,28.3)]
t('wr_forearm_158','아래팔 158 Nm과 회전 11 Nm','forearm_l',[(f'갈래 볼트 {i+1}',[(*p,980)]) for i,p in enumerate(tp)],[('아래 베어링',[(200,22,824)],fo(0,806,0))]+[(f'벽 나사 {k+1}',[(200+28*math.cos(math.radians(60*k)),28*math.sin(math.radians(60*k)),929.05)],fo(-71*math.sin(math.radians(60*k)),71*math.cos(math.radians(60*k)),0)) for k in range(6)])
