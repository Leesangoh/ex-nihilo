from plate import *
import plate
for base in ((cp.PX,cp.PY,0.),(cp.PX,cp.PY,-.4)):
    r=f_trial(dict(base=base,pi=0,t0=.5,T=4.,seed=0,path=FP,lead=5.,keep=True)); print(base,{k:v for k,v in r.items() if k!='p'})
    p=r['p']; m=plate._f; d=mujoco.MjData(m); P=rows('plate',0,base,path=FP)[0]
    for k in (25,85,100,120):
        d.qpos[:]=p[k]; mujoco.mj_forward(m,d); i=k-25; print(k,'hand err mm',((d.xpos[m.body('right_wrist_side').id]- (P[i,27:30])).round(3)),'obj',p[k][57:60].round(3),'plan obj',P[i,27:30].round(3),'arm err',np.abs(p[k][[m.jnt_qposadr[m.joint(n).id] for n in BodyRobot().names]][11:18]-P[i,4:11]).max().round(2),'torso z',d.xpos[m.body('waist_pitch').id][2].round(3),P[i,2].round(3))
print('contacts at 100:'); d.qpos[:]=p[100]; mujoco.mj_forward(m,d); print({(m.body(m.geom_bodyid[c.geom1]).name or m.geom(c.geom1).name, m.geom(c.geom1).name, m.body(m.geom_bodyid[c.geom2]).name, m.geom(c.geom2).name) for c in d.contact[:d.ncon]})
import cv2; r=mujoco.Renderer(m,400,500); c=mujoco.MjvCamera(); c.lookat=[-.1,-.15,1.]; c.distance=1.5; c.elevation=-25; c.azimuth=140; T=[]
for k in (25,60,100,140): d.qpos[:]=p[k]; mujoco.mj_forward(m,d); d.mocap_pos[:]=[[.02,-.37-.0,.9]]; r.update_scene(d,c); T.append(r.render()[:,:,::-1].copy())
cv2.imwrite('WORK/dir/pt.jpg',np.hstack(T))
