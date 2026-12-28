import sft,math,json,shutil,sys
sys.path.insert(0,'WORK/cadgen')
from fk7 import *
for t in('hip_cup_210','hip_tube_210','waist_crank_300','hip_link_roll','hip_link_pitch'): shutil.copy('WORK/cad-5931/project/'+t+'.test.txt','WORK/sft/')
# waist crank lug: joint loads both directions
r=49.5; F_=4000
def pt(r,a,x): a=math.radians(a); return (x,r*math.cos(a),1130+r*math.sin(a))
sb=json.load(open('WORK/sft/waist_crank_300.test.txt')); print([c['faces'] for c in sb['clamps']][:2])
j=dict(sb); j.pop('madeFor',None); a=192; d=(0,math.sin(math.radians(a)),-math.cos(math.radians(a)))
j.update(title='허리 크랭크 멈춤 돌기 4,000 N',forces=[dict(name='고무 멈춤',faces=[[f'{v:.3f} mm' for v in pt(50,192,49.6)]],force=[f'{F_*v:.0f} N' for v in d],supports=False)])
json.dump(j,open('WORK/sft/waist_crank_stop.test.txt','w'),ensure_ascii=False,indent=1)
# hip ring lug (ring's own axes)
n='hip_ring_l'; M=MAT[n]; o=M[:3,3]-[0,0,F.DROP]; R=M[:3,:3]
def loc(p): return tuple(((np.array(p)-o)@R).tolist())
ang=82.5; p=(52.8,69*math.cos(math.radians(ang)),830+69*math.sin(math.radians(ang))); dv=np.array([0,-math.sin(math.radians(ang)),math.cos(math.radians(ang))])@R
hs=[(57.331,-33.1),(33.1,-57.331),(-33.1,-57.331),(-57.331,-33.1),(-66.2,0),(-57.331,33.1),(-35.081,56.141),(35.081,56.141)]
sft.t('hip_ring_stop','고관절 멈춤 턱 1,600 N',n,[(f'볼트 {i+1}',[(x+2.15,y,.5)]) for i,(x,y) in enumerate(hs)]+[(f'모터 볼트 {i+1}',[(55.6*math.cos(math.radians(15+60*i))+2.65,55.6*math.sin(math.radians(15+60*i)),.3)]) for i in range(6)]+[('모터 앞면',[(48,5,0)],dict(rests=True))],[('고무 멈춤',[loc(p)],tuple((dv*1600).tolist()))])
# waist yaw lug on the abdomen and post on the pelvis
c=math.radians(69-75.5); p=(52*math.cos(c),52*math.sin(c),942); d=(1200*math.sin(c),-1200*math.cos(c),0)
sft.t('abdomen_yaw_stop','허리 회전 돌기 1,200 N','abdomen',[('회전 모터 출력면',[(20,0,946.6)])],[('고무 멈춤',[p],d)])
c=math.radians(80); p=(54*math.cos(c),54*math.sin(c),942); d=(-1200*math.sin(c),1200*math.cos(c),0)
sft.t('pelvis_yaw_stop','골반 허리 회전 턱 1,200 N','pelvis',[('왼쪽 고리면',[(44.9,63.3,830)]),('오른쪽 고리면',[(-44.9,63.3,830)])],[('고무 멈춤',[p],d)])
