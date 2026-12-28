"""stress tests of the safety round. python3 sft.py  writes the new test files"""
import json,sys
D='WORK/sft/'; SRC='WORK/cad-5931/project/'
mm=lambda p:[f'{x:.3f} mm' for x in p]; N=lambda v:[f'{x:.0f} N' for x in v]
def t(name,title,body,clamps,forces,target=1.5):
    C=[]
    for c in clamps: e=dict(name=c[0],faces=[mm(p) for p in c[1]]); e.update(c[2] if len(c)>2 else {}); C.append(e)
    F=[]
    for f in forces: e=dict(name=f[0],faces=[mm(p) for p in f[1]],force=N(f[2]),supports=False); e.update(f[3] if len(f)>3 else {}); F.append(e)
    json.dump(dict(title=title,format='5.159',target=target,body='main.asm#'+body,inputs=[],down=[0,0,0],clamps=C,forces=F),open(D+name+'.test.txt','w'),ensure_ascii=False,indent=1)
def like(old,new,title,scale=-1):
    """same faces and clamps as a saved test, force times scale"""
    j=json.load(open(SRC+old+'.test.txt')); j.pop('madeFor',None); j['title']=title
    for f in j['forces']: f['force']=[(f'{float(v.split()[0])*scale:.1f} N' if isinstance(v,str) else v*scale) for v in f['force']]
    json.dump(j,open(D+new+'.test.txt','w'),ensure_ascii=False,indent=1)
if __name__=='__main__':
    F=158/.150
    bolts=[(f'볼트 {i+1}',[(x+3.9,y,13.7)]) for i,(x,y) in enumerate([(77,-30),(107,-30),(77,-9),(107,-9),(77,12),(107,12)])]
    t('foot_frame_158','발 받침 158 N·m 발끝','foot_frame_l',bolts+[('기둥 밑면',[(92,-20,20)],dict(rests=True,between=dict(y=['-36 mm','18 mm'])))],[('발끝',[(92,-105,16)],(0,0,F),dict(through=mm((92,-150,0))))])
    like('ank_link_p_158','ank_link_p_push','발목 앞뒤 짧은 링크 7.2 kN 밀기'); like('ank_link_r_48','ank_link_r_push','발목 좌우 짧은 링크 2.4 kN 밀기'); like('ank_rod_p_7000','ank_rod_p_push','발목 앞뒤 긴 봉 7 kN 밀기'); like('ank_rod_r_48','ank_rod_r_push','발목 좌우 긴 봉 2.3 kN 밀기')
    import numpy as np; dl=np.array([-4.4,-12.951,-73.641]); n=dl/np.linalg.norm(dl)
    for a,k in(('pull',1),('push',-1)): t('wr_rod_'+a,'손목 연결봉 870 N '+('당김' if k>0 else '밀기'),'wr_rod_p[0]',[('위 공자리',[(-.8,2.41,2.41)])],[('아래 공자리',[(dl[0]-.8,dl[1]+3.49,dl[2]+3.49)],tuple(870*k*n))])
