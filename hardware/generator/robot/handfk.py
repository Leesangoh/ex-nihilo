import sys,json; sys.path.insert(0,'WORK/cadgen')
from sec import *
from trimesh.proximity import signed_distance
from scipy.spatial import cKDTree
HJ=json.load(open('WORK/humanoid/hand/hand_joints.json')); JJ={j['name']:j for j in HJ['joints']}
def qR(q):
    w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def ax(a,t):
    a=np.array(a,float); a/=np.linalg.norm(a); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); t=np.radians(t); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def fk(q):
    T={'palm':np.eye(4)}
    for j in HJ['joints']:
        M=np.eye(4); M[:3,:3]=qR(j['quat_wxyz_at_zero'])@ax(j['axis_in_child'],q.get(j['name'],0)); M[:3,3]=j['origin_in_parent_mm']; T[j['child']]=T[j['parent']]@M
    return T
RAT=dict(index=1,middle=None)
def pose(g,turn,lift,R0=1.0,tb=.6,te=.7,sw=None):
    q={}
    for f in('index','middle','ring','little'):
        r=R0 if f!='index' else 1; q[f+'_bend']=g*r; q[f+'_curl']=g*r*1.08; q[f+'_end']=g*r*.65
        q[f+'_swing']=0
    q.update(thumb_turn=turn,thumb_lift=lift,thumb_bend=g*tb,thumb_end=g*te); return q
LK={'thumb_root':['thumb_post_l','thumb_muscle_l'],'thumb_proximal':['thumb_base_l','thumb_gear_l'],'thumb_middle':['thumb_mid_frame_l','thumb_mid_shell_l'],'thumb_distal':['thumb_tip_frame_l','thumb_tip_shell_l','thumb_tip_pad_l'],'palm':['palm_shell_l','palm_pad_l','chassis_l','web_l']}
for f in('index','middle','ring','little'):
    LK.update({f+'_knuckle':[f+'_root_l'],f+'_proximal':[f+'_base_l'],f+'_middle':[f+'_bone_l',f+'_mid_l'],f+'_distal':[f+'_tip_l',f+'_tip_shell_l',f+'_tip_pad_l']})
