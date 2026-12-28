from kin import *
import json
d=mujoco.MjData(M_); d.qpos[:]=M_.qpos0; set_hand(d,fing(1.15,.5,.2,.3,.28,.42,.05,.06)); mujoco.mj_kinematics(M_,d); W=M_.body('right_wrist_side').id; R=d.xmat[W].reshape(3,3); O={}
for f in FL[1:]: b=M_.body(f).id; T=np.eye(4); T[:3,:3]=R.T@d.xmat[b].reshape(3,3); T[:3,3]=R.T@(d.xpos[b]-d.xpos[W]); O['rh_'+f]=T.tolist()
old=json.load(open('WORK/sync/v4/cup_motion.json'))['rest']; print(set(old)-set(O)); print(np.array(old['rh_t0']).round(2),'\n',np.array(O['rh_t0']).round(2)); json.dump(O,open('WORK/sync/v4/hand_rest.json','w'))
