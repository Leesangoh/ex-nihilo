from elbclash import *
o=bodies(['wrist_sleeve_l','wrist_ball_l','hand_ball_l','palm_shell_l','thumb_post_l','thumb_muscle_l','thumb_gear_l','thumb_base_l','wrist_frame_l','chassis_l','palm_pad_l','web_l','m_xs*','forearm_l','forearm_plate_l'],'WORK/tmp5931/zero.json'); o={k:m for k,m in o.items() if not k.startswith('m_xs') or (m.bounds[0][0]>130 and m.bounds[0][2]<900)}
print(list(o)); W=np.array([180,0,769.3])
Ry=lambda t:np.array([[np.cos(t),0,np.sin(t)],[0,1,0],[-np.sin(t),0,np.cos(t)]])
st=['wrist_sleeve_l','forearm_l']; mv=[k for k in o if k not in st+['forearm_plate_l','wrist_ball_l','hand_ball_l'] and not k.startswith('m_xs')]
from scipy.spatial import cKDTree
S,_=trimesh.sample.sample_surface(o['wrist_sleeve_l'],60000,seed=1); T=cKDTree(S)
P={k:trimesh.sample.sample_surface(o[k],12000,seed=2)[0] for k in mv}
for p in(-60,-40,-20,0,20,40,60):
    row=[]
    for s in(-35,-20,0,20,35):
        R=Rx(np.radians(p))@Ry(np.radians(s)); best=(99,'')
        for k in mv:
            Q=(P[k]-W)@R.T+W; d,_i=T.query(Q); i=d.argmin(); v=d[i]
            near=Q[d<4]
            if len(near):
                sd=signed_distance(o['wrist_sleeve_l'],near); 
                if sd.max()>0: v=-sd.max()
            if v<best[0]: best=(v,k)
        row.append('%5.1f %-10s'%(best[0],best[1][:10]))
    print(p,row)
